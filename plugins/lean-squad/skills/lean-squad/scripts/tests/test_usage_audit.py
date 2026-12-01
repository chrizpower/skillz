"""Check family membership, cutoff accounting and incomplete evidence with local fixtures."""

import json
from pathlib import Path
from unittest.mock import patch
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).parents[1]))
from usage_audit import audit

START = '2026-01-01T12:00:00Z'
END = '2026-01-01T13:00:00Z'


def row(kind, payload, time=START):
    return dict(timestamp=time, type=kind, payload=payload)


def usage(amount):
    return dict(input_tokens=amount, output_tokens=2, cached_input_tokens=1,
                reasoning_output_tokens=1)


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def log(self, name, rows, compressed=False, **meta):
        data = ''.join(json.dumps(record) + '\n' for record in
                       [row('session_meta', dict(id=name, **meta)), *rows]).encode()
        path = self.folder / (name + '.jsonl')
        if compressed:
            try:
                from compression import zstd
                data = zstd.compress(data)
            except ImportError:
                if not shutil.which('zstd'):
                    self.skipTest('Zstandard support unavailable')
                data = subprocess.check_output(['zstd', '-c'], input=data)
            path = path.with_suffix('.jsonl.zst')
        path.write_bytes(data)

    def test_family_cutoff_and_reconciliation(self):
        first = dict(response_id='a', usage=usage(8))
        self.log('parent', [row('token_usage_record', first),
                            row('compacted', dict(metadata=first)),
                            row('event_msg', dict(type='collab_agent_spawn_end', new_agent_id='child')),
                            row('event_msg', dict(type='token_count', info=dict(total_token_usage=usage(8))))],
                 compressed=True)
        self.log('child', [row('event_msg', dict(type='token_usage_record', response_id='a',
                                                 usage=usage(18)), END)])
        self.log('observer', [row('token_count', dict(info=dict(total_token_usage=usage(100))))],
                 forked_from_id='parent')
        output = subprocess.check_output([sys.executable, '-B', str(Path(__file__).parents[1] / 'usage_audit.py'),
                                          '--root', 'parent', '--directory', str(self.folder), '--cutoff', START])
        report = json.loads(output)
        self.assertEqual(report['issues'], [])
        self.assertEqual(set(report['threads']), {'parent', 'child'})
        self.assertEqual(report['full_observed']['total_tokens'], 30)
        self.assertEqual(report['through_cutoff_observed']['total_tokens'], 10)
        self.assertFalse(any(report['threads']['parent']['unexplained_counter_difference'].values()))

    def test_fork_offset_requires_matching_delta(self):
        final = {key: value + usage(8)[key] for key, value in usage(100).items()}
        def snapshot(counts, stamp):
            return row('token_count', dict(info=dict(total_token_usage=counts)), stamp)
        self.log('fork', [snapshot(usage(100), START),
                          row('token_usage_record', dict(response_id='x', usage=usage(8)), END),
                          snapshot(final, END)], forked_from_id='origin')
        report = audit('fork', [self.folder], None)
        self.assertEqual(report['issues'], [])
        self.assertEqual(report['threads']['fork']['inherited_start']['total_tokens'], 102)
        self.assertEqual(report['full_observed']['total_tokens'], 10)

    def spawn(self, call, output):
        return [row('response_item', dict(type='function_call', name='spawn_agent', call_id=call)),
                row('response_item', dict(type='function_call_output', call_id=call, output=output))]

    def test_all_roots_resolves_named_dispatch_and_counts_fork_once(self):
        first = dict(response_id='a', usage=usage(7), thread_id='parent')
        self.log('parent', [*self.spawn('1', json.dumps(dict(task_name='/root/task'))),
                            *self.spawn('2', 'aborted before dispatch'),
                            row('token_usage_record', first),
                            row('compacted', dict(latest_token_usage_record=first))])
        source = dict(subagent=dict(thread_spawn=dict(parent_thread_id='parent', agent_path='/root/task')))
        self.log('worker', [row('token_usage_record', dict(response_id='a', usage=usage(9)), END)],
                 source=source)
        self.log('fork', [row('compacted', dict(latest_token_usage_record=first)),
                          row('token_usage_record', dict(response_id='b', usage=usage(11)), END)],
                 forked_from_id='parent')
        result = subprocess.check_output([sys.executable, '-B', str(Path(__file__).parents[1] / 'usage_audit.py'),
                                          '--all-roots', '--directory', str(self.folder), '--cutoff', START])
        report = json.loads(result)
        self.assertEqual(set(report['families']), {'parent', 'fork'})
        family = report['families']['parent']
        self.assertEqual(family['issues'], [])
        self.assertEqual(family['threads']['parent']['aborted_dispatches'], 1)
        self.assertEqual(family['threads']['parent']['compaction_usage']['input_tokens'], 7)
        self.assertEqual(set(family['threads']), {'parent', 'worker'})
        self.assertEqual(report['full_observed']['total_tokens'], 33)
        self.assertEqual(report['through_cutoff_observed']['total_tokens'], 9)

    def test_missing_and_ambiguous_acknowledgments(self):
        self.log('parent', [*self.spawn('1', dict(task_name='unknown')),
                            *self.spawn('2', dict(task_name='shared')),
                            *self.spawn('3', dict(agent_id='missing-id'))])
        for child in ('worker1', 'worker2'):
            self.log(child, [], source=dict(subagent=dict(thread_spawn=dict(
                parent_thread_id='parent', agent_path='shared'))))
        issues = audit('parent', [self.folder], None)['issues']
        self.assertIn('parent: ambiguous child for task shared', issues)
        self.assertIn('parent: missing child for task unknown', issues)
        self.assertIn('missing-id: missing rollout', issues)

    def test_libzstd_reads_multiple_blocks_and_rejects_truncation(self):
        from zstd_lines import lines
        self.log('large', [row('response_item', dict(text='a' * 600000))], compressed=True)
        path = self.folder / 'large.jsonl.zst'
        try:
            decoded = list(lines(path))
        except OSError as error:
            if str(error) == 'Zstandard support unavailable':
                self.skipTest(str(error))
            raise
        self.assertEqual(len(json.loads(decoded[1])['payload']['text']), 600000)
        path.write_bytes(path.read_bytes()[:-1])
        with self.assertRaises(OSError):
            list(lines(path))

    def test_missing_library_has_explicit_diagnostic(self):
        from zstd_lines import lines
        with patch('zstd_lines.c.CDLL', side_effect=OSError), self.assertRaisesRegex(
                OSError, 'Zstandard support unavailable'):
            list(lines(self.folder / 'missing.zst'))

    def test_compaction_difference_requires_all_fields_to_match(self):
        plain = dict(response_id='a', usage=usage(10))
        compact = dict(response_id='b', usage=usage(5))
        self.log('lead', [row('token_usage_record', plain), row('compacted', dict(latest_token_usage_record=compact)),
                          row('token_count', dict(info=dict(total_token_usage=usage(10))))])
        report = audit('lead', [self.folder], None)
        self.assertEqual(report['issues'], [])
        self.assertTrue(report['threads']['lead']['snapshot_difference_matches_compaction'])
        self.assertEqual(report['full_observed']['total_tokens'], 19)

    def test_conflicts_and_corrupt_archive(self):
        self.log('parent', [row('token_usage_record', dict(response_id='a', usage=usage(8))),
                            row('compacted', dict(latest_token_usage_record=dict(response_id='a', usage=usage(12))))])
        (self.folder / 'bad.jsonl.zst').write_bytes(b'broken archive')
        report = audit('parent', [self.folder], None)
        self.assertEqual(report['threads']['parent']['conflicting_responses'], ['a'])
        self.assertFalse(report['full_observed'])
        self.assertTrue(any('bad.jsonl.zst' in issue for issue in report['archive_issues']))

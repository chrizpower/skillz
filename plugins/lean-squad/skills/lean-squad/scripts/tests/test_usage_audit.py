"""Check family membership, cutoff accounting and incomplete evidence with local fixtures."""

import json
from pathlib import Path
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

    def test_conflicts_and_corrupt_archive(self):
        self.log('parent', [row('token_usage_record', dict(response_id='a', usage=usage(n)))
                            for n in (8, 12)])
        (self.folder / 'bad.jsonl.zst').write_bytes(b'broken archive')
        report = audit('parent', [self.folder], None)
        self.assertEqual(report['threads']['parent']['conflicting_responses'], ['a'])
        self.assertFalse(report['full_observed'])
        self.assertTrue(any('bad.jsonl.zst' in issue for issue in report['issues']))

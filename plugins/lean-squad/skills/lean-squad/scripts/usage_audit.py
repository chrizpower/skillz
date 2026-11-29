#!/usr/bin/env python3
"""Summarize recorded responses for one spawn family in supplied rollout directories."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
import os
from pathlib import Path

from rollout_stream import rollout_stream


def instant(value):
    stamp = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if stamp.utcoffset() is None:
        raise ValueError('timestamp requires an offset')
    return stamp.astimezone(timezone.utc)


def tokens(usage):
    counts = {}
    for key in ('input_tokens', 'cached_input_tokens', 'output_tokens', 'reasoning_output_tokens'):
        value = usage.get(key)
        if type(value) is not int or value < 0:
            raise ValueError('missing or invalid ' + key)
        counts[key] = value
    total = counts['input_tokens'] + counts['output_tokens']
    if (usage.get('total_tokens', total) != total
            or counts['cached_input_tokens'] > counts['input_tokens']
            or counts['reasoning_output_tokens'] > counts['output_tokens']):
        raise ValueError('inconsistent token counts')
    return dict(counts, total_tokens=total)


def index_logs(directories, issues):
    files = defaultdict(set)
    children = defaultdict(set)

    def walk_error(error):
        issues.add(str(error))

    for directory in directories:
        for base, _, names in os.walk(directory, onerror=walk_error):
            for name in names:
                if not name.endswith(('.jsonl', '.jsonl.zst')):
                    continue
                path = Path(base, name)
                try:
                    with rollout_stream(path, header_only=True) as stream:
                        row = json.loads(next(stream))
                        meta = row['payload']
                        thread = meta['id']
                        if row['type'] != 'session_meta' or not isinstance(thread, str):
                            raise ValueError('unsupported session header')
                        files[thread].add(path)
                        source = meta.get('source')
                        if isinstance(source, dict) and isinstance(source.get('subagent'), dict):
                            spawn = source['subagent'].get('thread_spawn', {})
                            if spawn.get('parent_thread_id'):
                                children[spawn['parent_thread_id']].add(thread)
                except (OSError, UnicodeError, StopIteration, ValueError, TypeError, KeyError, AttributeError) as error:
                    issues.add(f'{path}: {error}' if isinstance(error, OSError)
                               else f'{path}: unsupported or unreadable header')

    return files, children


def scan_thread(thread, paths, children, issues, cutoff, through):
    records = {}
    conflicts = set()
    snapshots = []
    fork = False
    turn_snapshots = defaultdict(list)
    spawn_calls = set()
    for path in sorted(paths):
        number = 0
        model = 'unknown'
        try:
            with rollout_stream(path) as stream:
                for number, line in enumerate(stream, 1):
                    row = json.loads(line)
                    p = row['payload']
                    kind = p.get('type') if row['type'] == 'event_msg' else row['type']
                    if kind == 'session_meta':
                        if p.get('id') != thread:
                            raise ValueError('mixed session identities')
                        fork = fork or bool(p.get('forked_from_id'))
                    if kind == 'turn_context':
                        model = p.get('model') or 'unknown'
                    elif kind == 'response_item' and p.get('type') == 'function_call':
                        if p.get('name') in ('spawn_agent', 'collaboration.spawn_agent'):
                            spawn_calls.add(p['call_id'])
                    elif kind == 'response_item' and p.get('type') == 'function_call_output':
                        if p.get('call_id') in spawn_calls:
                            result = p['output']
                            if isinstance(result, str):
                                try:
                                    result = json.loads(result)
                                except ValueError:
                                    issues.add(f'{thread}: unsupported spawn result')
                                    continue
                            if result.get('agent_id'):
                                children.add(result['agent_id'])
                            elif not result.get('error'):
                                issues.add(f'{thread}: unresolved spawn result')
                    elif kind == 'collab_agent_spawn_end' and p.get('new_agent_id'):
                        children.add(p['new_agent_id'])
                    elif kind == 'token_count':
                        info = p.get('info') or {}
                        if info.get('total_token_usage'):
                            snapshots.append((instant(row['timestamp']), tokens(info['total_token_usage'])))
                        if info.get('turn_token_usage'):
                            turn_snapshots[p.get('turn_id')].append(
                                (instant(row['timestamp']), tokens(info['turn_token_usage'])))
                    elif kind in ('compacted', 'token_usage_record'):
                        if kind == 'compacted':
                            p = p.get('metadata') or p
                            p = p.get('token_usage_record') or p
                        if (p.get('thread_id') or p.get('session_id') or thread) != thread:
                            continue
                        response = p.get('response_id')
                        if not isinstance(response, str) or not response.strip() or not p.get('usage'):
                            issues.add(f'{thread}: unidentified {kind}')
                            continue
                        counts = tokens(p['usage'])
                        stamp = instant(row['timestamp'])
                        if response in records:
                            old_stamp, old_counts, _, _ = records[response]
                            if counts != old_counts:
                                conflicts.add(response)
                            if old_stamp <= stamp:
                                continue
                        records[response] = stamp, counts, p.get('model') or model, p.get('turn_id')
        except (OSError, UnicodeError, AttributeError, TypeError, KeyError, ValueError) as error:
            issues.add(f'{path} near line {number}: incomplete scan ({type(error).__name__})')
    subtotal = Counter()
    models = defaultdict(Counter)
    turn_counts = defaultdict(Counter)
    for response, (stamp, counts, model, turn) in records.items():
        if response in conflicts:
            continue
        subtotal.update(counts)
        models[model].update(counts)
        turn_counts[turn].update(counts)
        if cutoff and stamp <= cutoff:
            through.update(counts)
    if conflicts or not records:
        issues.add(f'{thread}: conflicting or missing response usage')
    for turn, counters in turn_snapshots.items():
        if not turn or max(counters, key=lambda item: item[0])[1] != turn_counts[turn]:
            issues.add(f'{thread}: unreconciled turn counter')
    inherited = None
    difference = None
    if snapshots:
        difference = Counter(max(snapshots, key=lambda item: item[0])[1])
        difference.subtract(subtotal)
        if fork and records and len(snapshots) > 1:
            first_time, baseline = min(snapshots, key=lambda item: item[0])
            if first_time < min(record[0] for record in records.values()) and difference == baseline:
                inherited = baseline
                difference.subtract(baseline)
        if any(difference.values()):
            issues.add(f'{thread}: unexplained cumulative difference (check inherited offset or missing usage)')
    return subtotal, dict(models=dict(models), conflicting_responses=sorted(conflicts),
                          inherited_start=inherited, unexplained_counter_difference=difference)


def audit(root, directories, cutoff):
    issues = set()
    files, children = index_logs(directories, issues)
    pending = [root]
    visited = set()
    reports = {}
    full, through = Counter(), Counter()
    while pending:
        thread = pending.pop()
        if thread in visited:
            continue
        visited.add(thread)
        if not files[thread]:
            pending.extend(children[thread] - visited)
            issues.add(f'{thread}: missing rollout')
            continue
        subtotal, reports[thread] = scan_thread(thread, files[thread], children[thread],
                                                issues, cutoff, through)
        pending.extend(children[thread] - visited)
        full.update(subtotal)
    return dict(root=root, discovered=len(visited), found=len(reports), threads=reports,
                full_observed=full, inclusive_cutoff_utc=cutoff.isoformat() if cutoff else None,
                through_cutoff_observed=through if cutoff else None, issues=sorted(issues))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, help='Exact root thread ID')
    parser.add_argument('--directory', action='append', required=True, type=Path)
    parser.add_argument('--cutoff', type=instant)
    args = parser.parse_args()
    report = audit(args.root, args.directory, args.cutoff)
    print(json.dumps(report, indent=2))
    return 2 if report['issues'] else 0


if __name__ == '__main__':
    raise SystemExit(main())

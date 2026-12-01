#!/usr/bin/env python3
"""Summarize recorded responses for spawn families in supplied rollout directories."""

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
    names_by_parent = defaultdict(set)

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
                                parent = spawn['parent_thread_id']
                                children[parent].add(thread)
                                name = spawn.get('agent_path') or meta.get('agent_path') or spawn.get('task_name')
                                if name:
                                    names_by_parent[parent, name].add(thread)
                except (OSError, UnicodeError, StopIteration, ValueError, TypeError, KeyError, AttributeError) as error:
                    issues.add(f'{path}: {error}' if isinstance(error, OSError)
                               else f'{path}: unsupported or unreadable header')

    return files, children, names_by_parent


def spawn_result(output, thread, names, children, issues, aborted, call):
    if isinstance(output, list):
        output = '\n'.join(item.get('text', '') for item in output if isinstance(item, dict))
    if output == 'aborted before dispatch':
        aborted.add(call)
        return
    if isinstance(output, str):
        try:
            output = json.loads(output)
        except ValueError:
            output = {}
    if not isinstance(output, dict):
        output = {}
    if output.get('agent_id'):
        children.add(output['agent_id'])
    elif output.get('task_name'):
        name = output['task_name']
        matches = names.get((thread, name), set())
        if len(matches) == 1:
            children.update(matches)
        else:
            reason = 'ambiguous' if matches else 'missing'
            issues.add(f'{thread}: {reason} child for task {name}')
    elif not output.get('error'):
        issues.add(f'{thread}: unresolved spawn result')


def scan_thread(thread, paths, children, names, issues, cutoff, through):
    records = {}
    conflicts = set()
    snapshots = []
    fork = False
    turn_snapshots = defaultdict(list)
    spawn_calls = set()
    aborted = set()
    compacted = set()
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
                            spawn_result(p['output'], thread, names, children, issues, aborted, p['call_id'])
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
                            metadata = p.get('metadata') or p
                            p = p.get('latest_token_usage_record') or metadata.get('token_usage_record') or metadata
                        if (p.get('thread_id') or p.get('session_id') or thread) != thread:
                            continue
                        response = p.get('response_id')
                        if not isinstance(response, str) or not response.strip() or not p.get('usage'):
                            issues.add(f'{thread}: unidentified {kind}')
                            continue
                        counts = tokens(p['usage'])
                        stamp = instant(row['timestamp'])
                        if kind == 'compacted':
                            compacted.add(response)
                        if response in records:
                            old_stamp, old_counts, _, _ = records[response]
                            if counts != old_counts:
                                conflicts.add(response)
                            if old_stamp <= stamp:
                                continue
                        records[response] = stamp, counts, p.get('model') or model, p.get('turn_id')
        except (OSError, UnicodeError, AttributeError, TypeError, KeyError, ValueError) as error:
            reason = str(error) if isinstance(error, OSError) else type(error).__name__
            issues.add(f'{path} near line {number}: incomplete scan ({reason})')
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
    compaction_tokens = Counter()
    for key in compacted - conflicts:
        compaction_tokens.update(records[key][1])
    matches_compaction = False
    if snapshots:
        difference = Counter(max(snapshots, key=lambda item: item[0])[1])
        difference.subtract(subtotal)
        if fork and records and len(snapshots) > 1:
            first_time, baseline = min(snapshots, key=lambda item: item[0])
            if first_time < min(record[0] for record in records.values()) and difference == baseline:
                inherited = baseline
                difference.subtract(baseline)
        if compaction_tokens and difference == Counter({k: -v for k, v in compaction_tokens.items()}):
            matches_compaction = True
            difference.update(compaction_tokens)
        if any(difference.values()):
            issues.add(f'{thread}: unexplained cumulative difference (check inherited offset or missing usage)')
    return subtotal, dict(responses=len(records) - len(conflicts), aborted_dispatches=len(aborted),
                          compaction_usage=compaction_tokens, snapshot_difference_matches_compaction=matches_compaction,
                          models=dict(models), conflicting_responses=sorted(conflicts),
                          inherited_start=inherited, unexplained_counter_difference=difference)


def audit(root, directories, cutoff):
    archive_issues = set()
    files, children, names = index_logs(directories, archive_issues)
    scanned = {}

    def scan(thread):
        if thread not in scanned:
            issues = set()
            through = Counter()
            total, report = scan_thread(thread, files[thread], children[thread], names,
                                        issues, cutoff, through)
            scanned[thread] = total, through, report, issues
        return scanned[thread]

    def family(start):
        visited = set()
        pending = [start]
        reports = {}
        full, through = Counter(), Counter()
        issues = set()
        while pending:
            thread = pending.pop()
            if thread in visited:
                continue
            visited.add(thread)
            if files.get(thread):
                counts, window, reports[thread], gaps = scan(thread)
                issues.update(gaps)
                full.update(counts)
                through.update(window)
            else:
                issues.add(f'{thread}: missing rollout')
            pending.extend(children[thread] - visited)
        return dict(root=start, discovered=len(visited), found=len(reports), threads=reports,
                    full_observed=full, inclusive_cutoff_utc=cutoff.isoformat() if cutoff else None,
                    through_cutoff_observed=through if cutoff else None, issues=sorted(issues))

    if root is not None:
        report = family(root)
        report['archive_issues'] = sorted(archive_issues)
        return report

    for thread in files:
        scan(thread)
    members = {child for group in children.values() for child in group}
    roots = (set(files) | set(children)) - members
    families = {root: family(root) for root in sorted(roots)}
    memberships = Counter(thread for report in families.values() for thread in report['threads'])
    issues = [f'{thread}: belongs to {memberships[thread]} root families' for thread in files
              if memberships[thread] != 1]
    full, through = Counter(), Counter()
    for counts, window, _, _ in scanned.values():
        full.update(counts)
        through.update(window)
    return dict(families=families, threads=len(scanned), full_observed=full,
                inclusive_cutoff_utc=cutoff.isoformat() if cutoff else None,
                through_cutoff_observed=through if cutoff else None, issues=issues,
                archive_issues=sorted(archive_issues))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--root', help='Exact root thread ID')
    group.add_argument('--all-roots', action='store_true', help='Audit all indexed families')
    parser.add_argument('--directory', action='append', required=True, type=Path)
    parser.add_argument('--cutoff', type=instant)
    args = parser.parse_args()
    report = audit(args.root, args.directory, args.cutoff)
    print(json.dumps(report, indent=2))
    incomplete = report['issues'] or report['archive_issues'] or any(
        family['issues'] for family in report.get('families', {}).values())
    return 2 if incomplete else 0


if __name__ == '__main__':
    raise SystemExit(main())

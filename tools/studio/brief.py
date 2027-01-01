"""A compact queue and review summary. Never starts or modifies a worker.

    python tools/studio/brief.py
    python tools/studio/brief.py bonn ghent
    python tools/studio/brief.py --next 3 --timeout 1800
    python tools/studio/brief.py --follow

--next counts new completions, stops early on a new failure, exits 2 on timeout.
--follow prints only new results after the initial summary, until interrupted.
Optional IDs limit the review list and the events, not the queue totals.
"""
import argparse
from datetime import datetime
import sys
import time

from common import ROOT, STAGE, STUDIO, shown, snapshot
from record import get_many
from review_io import latest, queue_view, report_path, status


def elapsed(seconds):
    seconds = max(0, round(seconds))
    if seconds >= 3600:
        return f'{seconds//3600}h{seconds//60%60:02}m'
    return f'{seconds//60}m{seconds%60:02}s'


def concise(message, limit=160):
    text = ' '.join(str(message or 'Check the bake log').split())
    return text if len(text) <= limit else '…'+text[1-limit:]


def log_for(site, row):
    if row.get('log'):
        return row['log']
    logs = ROOT/'build/queue/logs'
    paths = [p for p in logs.glob(site+'-*.log') if p.stat().st_mtime >= (row.get('started') or 0)-1]
    if paths:
        return shown(max(paths, key=lambda p: p.stat().st_mtime)).as_posix()
    report = STUDIO/f'reports/{site}.txt'
    return shown(report if report.is_file() else logs).as_posix()


def triage(site, row=None, detailed=False):
    if row and not row.get('ok'):
        return f"{site} FAILED  {concise(row.get('problem'))}  {log_for(site, row)}"
    result = latest(site, STAGE)
    if not result or row and result['checked'] < (row.get('started') or 0):
        return f'{site}  screen needed'
    groups = list(dict.fromkeys(f['check'] for f in result['findings'] if f['severity'] != 'note'))
    name = result['verdict'] if result['level'] == 'full' else result['level']+' only'
    line = f"{site}  {name}" + (' · '+', '.join(groups) if groups else '')
    if result.get('previous'):
        line += f"  {(result['bytes']-result['previous'])/1e3:+.0f} kB"
    if detailed or result['verdict'] == 'fail':
        path = shown(report_path(site, STAGE)).as_posix()
        line += '  '+path
        for issue in result['findings'][:3]:
            line += '\n    '+issue['check']+'  '+issue['detail'][:130]
    return line


def eta(q, items, now):
    if (not q.get('throughput') or q.get('paused') or q.get('hold') or q.get('full')
            or not q.get('worker') or not q.get('average')):
        return
    if q['pending']:
        start = items[q['pending'][-1]].get('starts')
    elif q.get('running'):
        start = q['running']['started']
    else:
        return
    end = (start or 0)+q['average']
    if end > now:
        return f"~{datetime.fromtimestamp(end):%a %H:%M} ({elapsed(end-now)})"


def summary(data, done, ids=(), limit=5):
    q, now = data['queue'], data['now']
    items = {s['id']: s for s in data['scenes']}
    finished = {r['id']: r for r in sorted(done, key=lambda r: r['finished'])}
    current = q.get('running') or {}
    waiting = q['pending']
    headline = [f"{len(waiting)} queued", f"{len(q['encoding'])} finishing"]
    if q['paused']:
        headline.append('paused')
    elif q['worker'] is False:
        headline.append('worker stopped' if waiting else 'idle')
    if q['full']:
        headline.append('low disk space')
    if q.get('hold'):
        headline.append(q['hold'])
    if q.get('throughput') and (current or q['encoding']):
        headline.append(f"{q['throughput']:.1f}/h recent")
    finish = eta(q, items, now)
    if finish:
        headline.append('finish '+finish)
    yield ' · '.join(headline)
    activity = q['activity']
    for site in [*([current['id']] if current else []), *q['encoding']]:
        job = activity.get(site, {})
        start = job.get('started') or current.get('started') or now
        task = ' · '.join(v for v in (job.get('processor'), job.get('label') or current.get('stage')) if v)
        yield f"  {site}  {task}  {elapsed(now-start)}  {log_for(site, job)}"
    if waiting:
        next_up = ', '.join(waiting[:limit])+(' …' if len(waiting) > limit else '')
        prep = q.get('preparing') or activity.get(current.get('id'), {}).get('preparing') or {}
        detail = ''
        if prep.get('id') in waiting:
            pair = prep.get('camera') == 'both' or q.get('portraitReady')
            detail = f" · {prep['id']} "+('both views prepared' if pair else f"preparing {prep.get('camera', 'geometry')}")
        elif q.get('prepared'):
            detail = f" · {q['prepared'][0]} "+('both views prepared' if q.get('portraitReady') else 'wide prepared')
        yield f"Next  {next_up} · {len(q.get('scripts', []))} scripts"+detail
    m = q.get('machine') or {}
    resources = []
    if 'gpu' in m:
        resources.append(f"GPU {m['gpu']}%")
    if 'memory' in m and 'vram' in m:
        resources.append(f"VRAM {m['memory']/1024:.1f}/{m['vram']/1024:.1f} GiB")
    if 'cpu' in m:
        resources.append(f"CPU {m['cpu']}%")
    if 'free' in m:
        resources.append(f"RAM {m['free']/1024:.1f} GiB free")
    resources.append(f"Disk {q['free']/1024**3:.1f} GiB free")
    yield ' · '.join(resources)
    review = [s for s in items.values() if s['state'] in ('failed', 'review')]
    review.sort(key=lambda s: (s['state'] != 'failed', -(s['updated'] or 0)))
    failed = sum(s['state'] == 'failed' for s in review)
    yield f"{len(review)-failed} for review · {failed} failed"
    records = get_many(ids) if ids else {}
    for site in ids or [s['id'] for s in review[:limit]]:
        item = items[site]
        row = finished.get(site)
        if item['state'] == 'failed' and (not row or row.get('ok')):
            row = item.get('result')
        if item['state'] in ('waiting', 'rendering', 'encoding'):
            state = item['state']
            if site in waiting:
                state += ' #'+str(waiting.index(site)+1)
            yield f'  {site}  {state}'
        elif item['state'] == 'live' and not latest(site, STAGE):
            yield f'  {site}  live'
        else:
            yield '  '+triage(site, row, bool(ids))
        for field, description in records.get(site, {}).items():
            yield f'    {field:<9} {description}'
    for error in data.get('problems', []):
        yield '  '+concise(error)


def key(result):
    return result['id'], result['finished']


def events(rows, seen, ids):
    """Each attempt has its own identity. A new log path for an old attempt is not an event."""
    for row in sorted(rows, key=lambda r: r['finished']):
        token = key(row)
        if token not in seen:
            seen.add(token)
            if not ids or row['id'] in ids:
                yield row


def changes(deadline):
    """Watch atomic replacements on both platforms, with a standard-library fallback."""
    paths = [ROOT/name for name in (status.QUEUE, status.BATCH)]
    folder = paths[0].parent
    try:
        from watchfiles import watch
    except ImportError:
        watch = None
    def stamp():
        result = []
        for path in paths:
            try:
                result.append(path.stat().st_mtime_ns)
            except FileNotFoundError:
                result.append(0)
        return tuple(result)
    previous = None
    if watch and folder.is_dir():
        try:
            for changed in watch(folder, recursive=False, yield_on_timeout=True, rust_timeout=500,
                                 debounce=150, step=50):
                # A worker may finish between printing the summary and attaching
                # the watcher. Reconcile on its first tick, even if it is quiet.
                new = stamp()
                if changed or new != previous:
                    previous = new
                    yield
                if time.monotonic() >= deadline:
                    return
        except (OSError, RuntimeError):
            pass
    while time.monotonic() < deadline:
        new = stamp()
        if new != previous:
            yield
            previous = new
        time.sleep(min(2, max(0., deadline-time.monotonic())))


def follow(seen, ids, count, timeout):
    deadline = time.monotonic()+timeout if timeout else float('inf')
    received = 0
    for _ in changes(deadline):
        data, _, _ = queue_view()
        for row in events(data.get('done', ()), seen, ids):
            site = row['id']
            line = triage(site, row)
            if row['ok']:
                line = 'done  '+line+'  '+log_for(site, row)
            print(time.strftime('%H:%M:%S'), line, flush=True)
            received += 1
            if count and not row['ok']:
                return 1
            if count and received >= count:
                return 0
    print(f'Timed out after {received} matching results.', file=sys.stderr)
    return 2


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('ids', nargs='*', metavar='ID')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--follow', action='store_true')
    mode.add_argument('--next', type=int, metavar='COUNT')
    parser.add_argument('--limit', type=int, default=5)
    parser.add_argument('--timeout', type=float, help='seconds')
    args = parser.parse_args()
    if args.limit < 1 or args.next is not None and args.next < 1 or args.timeout is not None and args.timeout <= 0:
        parser.error('use positive counts and timeouts')
    if args.timeout and not (args.follow or args.next):
        parser.error('--timeout requires --next or --follow')
    done = queue_view()[0].get('done', [])
    data = snapshot()
    if set(args.ids)-{s['id'] for s in data['scenes']}:
        parser.error('unknown scene ID')
    print(*summary(data, done, args.ids, args.limit), sep='\n', flush=True)
    if args.follow or args.next:
        try:
            return follow({key(r) for r in done}, args.ids, args.next, args.timeout)
        except KeyboardInterrupt:
            return 130
    return 0


if __name__ == '__main__':
    sys.exit(main())

"""One round of looking at new bakes: wait for them, check them and lay them out on a few sheets.

    python tools/studio/round.py 4 90               wait for four bakes, or 90 minutes after the first one
    python tools/studio/round.py --now              only what is finished already
    python tools/studio/round.py --sheets bonn ghent    these, without waiting
    python tools/studio/round.py --mark             take everything finished so far as seen

Runs accept.py on every bake that nobody has looked at and prints a line per scene: its size and how far model and painting
are apart. Below stands only what is not ok, the full reports are in build/studio/reports. Then look at the sheets, three
scenes on each boards-N.jpg and all of them on tabs.jpg, and publish with release.py. A failed bake ends the waiting at
once. A bake counts as seen when it was shown once or when the app has the same files.
"""
import argparse
import json
import re
import time

from common import STAGE, STUDIO, busy, out, queue, results, unpublished, version
from accept import report
import boards
import tabs

SEEN = STUDIO/'seen.json'


def name(row):
    return f"{row['id']}@{row['finished']:.0f}"


def fresh(settled):
    """The last bakes that nobody has seen. A scene that waits in the queue again is left for its next turn."""
    data = queue()
    again = {*data['pending'], *busy(data)}
    rows = [row for row in results(data).values() if name(row) not in settled and row['id'] not in again]
    new = [row for row in rows if not row['ok'] or unpublished(row['id'])]
    settled.update(name(row) for row in rows if row not in new)
    return new


def mark(rows):
    seen = json.loads(SEEN.read_text()) if SEEN.is_file() else []
    out('seen.json').write_text(json.dumps(sorted({*seen, *map(name, rows)})))


def wait(several, patience):
    settled, first = set(json.loads(SEEN.read_text()) if SEEN.is_file() else ()), None
    while True:
        rows = fresh(settled)
        if rows and first is None:
            first = time.time()
        if rows and (len(rows) >= several or not all(row['ok'] for row in rows) or time.time()-first > patience*60) or not patience:
            return rows
        time.sleep(3)


def show(site, minutes=None):
    """The short form of a report: one line, and whatever is not ok."""
    text = report(site, version(site, STAGE if minutes else None))
    size, apart = re.search(r'-> ([\d.]+ MB)', text), [float(v) for v in re.findall(r'(?:portrait|landscape) ([\d.]+)/', text)]
    print(f'{site}:', size[1] if size else 'no board', f'model against painting {min(apart):.1f} to {max(apart):.1f}' if apart else '',
          f'{minutes} min of baking' if minutes else '', flush=True)
    for line in text.splitlines()[1:]:
        if not re.search(r'\bok$|-> [\d.]+ MB|^  model  +[\d,]+ tri|portrait [\d./]+ +landscape [\d./]+$', line):
            print('  '+line, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('several', nargs='?', type=int, default=6)
    parser.add_argument('patience', nargs='?', type=float, default=90, help='minutes after the first bake')
    parser.add_argument('--now', action='store_true')
    parser.add_argument('--mark', action='store_true')
    parser.add_argument('--sheets', nargs='+', metavar='ID')
    args = parser.parse_args()
    if args.sheets:
        rows = [dict(id=site, ok=True, minutes=None) for site in args.sheets]
    else:
        rows = wait(args.several, 0 if args.now or args.mark else args.patience)
        if args.mark or not rows:
            mark(rows)
            return print(len(rows), 'marked as seen' if args.mark else 'new bakes')
    for row in rows:
        if row['ok']:
            show(row['id'], row['minutes'])
        else:
            print(f"{row['id']}: FAILED {(row['problem'] or '')[-500:]}", flush=True)
    sites = [row['id'] for row in rows if row['ok'] and (STUDIO/f"reports/{row['id']}.jpg").is_file()]
    if sites:
        for path, group in boards.draw(sites):
            print(path, *group)
        print(tabs.draw(sites), *sites)
    if not args.sheets:
        mark(rows)


if __name__ == '__main__':
    main()

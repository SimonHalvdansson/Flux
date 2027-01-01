"""Read or update the short artistic handoff for one or more scenes.

    python tools/studio/record.py krakow klaipeda
    python tools/studio/record.py krakow --weakness "Gap below the cornice" --next "Look at the north aisle"
    python tools/studio/record.py --open

Each ID has one line in docs/scenes/records.jsonl. Use an empty string to clear a
field. Changes default to the existing studio note, so it only needs writing once.
Nothing here approves a warning, queues a job or changes the studio status.
"""
import argparse
import json

from common import ROOT, STUDIO, scenes
from review_io import read_json, replace_text
from render_memory import turn

FILE = ROOT/'docs/scenes/records.jsonl'
FIELDS = 'intent', 'changes', 'weakness', 'next'


def records():
    data = {}
    if not FILE.exists():
        return data
    for number, line in enumerate(FILE.read_text(encoding='utf8').splitlines(), 1):
        item = json.loads(line)
        if (not isinstance(item, dict) or not item.get('id') or item['id'] in data
                or set(item)-{'id', *FIELDS} or not all(isinstance(v, str) for v in item.values())):
            raise ValueError(f'Check {FILE.name} line {number}')
        data[item['id']] = item
    return data


def get_many(sites):
    data = records()
    notes = read_json(ROOT/'viewer/progress.json', {}).get('scenes', {})
    result = {}
    for key in sites:
        row = dict(data.get(key, {}))
        if change := notes.get(key, {}).get('note'):
            row.setdefault('changes', change)
        result[key] = {f:row[f] for f in FIELDS if row.get(f)}
    return result


def update(site, values):
    STUDIO.mkdir(parents=True, exist_ok=True)
    with turn(STUDIO/'.records.lock'):
        data = records()
        row = data.setdefault(site, {'id':site})
        for field, value in values.items():
            if field not in FIELDS:
                raise ValueError(field)
            value = ' '.join(value.split())
            if value:
                row[field] = value
            else:
                row.pop(field, None)
        if len(row) == 1:
            data.pop(site)
        lines = [json.dumps({'id':key, **{f:data[key][f] for f in FIELDS if f in data[key]}},
                            ensure_ascii=False, separators=(',', ':')) for key in sorted(data)]
        replace_text(FILE, ''.join(line+'\n' for line in lines))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='*', metavar='ID')
    for field in FIELDS:
        parser.add_argument('--'+field)
    parser.add_argument('--open', action='store_true', help='only records with weaknesses or next steps')
    args = parser.parse_args()
    edits = {key:getattr(args, key) for key in FIELDS if getattr(args, key) is not None}
    if edits and (len(args.sites) != 1 or args.open):
        parser.error('edit one scene at a time')
    if not args.sites and not args.open:
        parser.error('give a scene ID or --open')
    if set(args.sites)-set(scenes()):
        parser.error('unknown scene ID')
    if edits:
        update(args.sites[0], edits)
    for site, info in get_many(args.sites or records()).items():
        if args.open and not any(key in info for key in ('weakness', 'next')):
            continue
        print(site)
        for key in FIELDS:
            if key in info or not args.open:
                print(f"  {key:<9} {info.get(key, '—')}")


if __name__ == '__main__':
    main()

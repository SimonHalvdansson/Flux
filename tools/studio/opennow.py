"""Write down which scenes wait for a bake or a check, for a reader who does not have the studio running.

    python tools/studio/opennow.py                      the section "Open work" of docs/scenes/README.md
    python tools/studio/opennow.py docs/other.md        another document

Replaces what stands between <!-- open:start --> and <!-- open:end --> with a table from the bake queue and prints it. Run it
after every release. The queue is not in git, so on another checkout it is empty. The script stops there instead of forgetting
the scenes that the document lists.
"""
from datetime import datetime
import json
import os
from pathlib import Path
import re
import sys

from common import ROOT, busy, explain, published, queue, results, scenes, snapshot

START, END = '<!-- open:start -->\n', '<!-- open:end -->'


def called():
    towns = json.loads((ROOT/'viewer/roadmap.json').read_text())['cities']
    return {**{site: scene['name'] for site, scene in scenes().items()}, **{town['scene']: town['city'] for town in towns if town.get('scene')}}


def unseen(old):
    """Scenes in the table of the document that this queue has never had."""
    data, sites = queue(), {name: site for site, name in called().items()}
    listed = {sites.get(name) for row in re.findall(r'^\| \d+ \| [^|]+ \| ([^|]+) \|', old, re.M) for name in row.split(', ')}
    return sorted(listed-{None, *data['pending'], *busy(data), *results(data)})


def table():
    data, live, states = queue(), published(), {scene['id']: scene['state'] for scene in snapshot()['scenes']}
    lit = {*data['surfaces'], *([data['running']['id']] if data['running'] and data['running'].get('light') else [])}
    waiting = list(dict.fromkeys([*busy(data), *data['pending']]))
    names = called()
    rows = []
    for ids, what, why in (
            ([site for site, state in states.items() if state == 'review'], 'Baked, not yet looked at', 'Check with `round.py` and publish with `release.py`'),
            ([site for site, state in states.items() if state == 'failed'], 'The bake failed', 'The reason is in `build/queue/logs`'),
            ([site for site in waiting if site not in live], 'New city, full bake', 'The script is finished, the city is not in the app yet'),
            ([site for site in waiting if site in live and site not in lit], 'Redrawn, full bake', 'The script is finished, the app shows the older picture'),
            ([site for site in waiting if site in live and site in lit], 'Sharper 3D model, model only', 'The picture stays as it is')):
        if ids:
            rows.append(f'| {len(ids)} | {what} | {", ".join(names.get(site, site) for site in ids)} | {why} |')
    stamp = f'{datetime.now():%-d %B, %H:%M}'
    if not rows:
        return f'Nothing waits for a bake or a check ({stamp}).'
    return '\n'.join([f'State of the bake queue on {stamp}. The [status page](http://127.0.0.1:8765/status) shows the present one.', '',
                      '| Scenes | What | Which | Why |', '| --- | --- | --- | --- |', *rows, '',
                      'What is in the app already works in its older version. To leave a scene out, run `python tools/scene_queue.py remove ID`. '
                      'Its script, sun and tree rows are the new ones, so a later bake picks everything up.'])


def main(path):
    text = path.read_text()
    if START not in text or END not in text:
        sys.exit(f'{path} has no place for the table: {START.strip()} and {END}')
    before, rest = text.split(START, 1)
    old, after = rest.split(END, 1)
    if lost := unseen(old):
        sys.exit(f'Nothing was written. {path} lists scenes that this queue has never had: {" ".join(lost)}\n'
                 'Put them into the queue first (tools/scene_queue.py add, with --surfaces for the model alone), or take them out of the table.')
    body = table()
    new = path.with_suffix('.new')
    new.write_text(before+START+body+'\n'+END+after)
    os.replace(new, path)
    print(body)


if __name__ == '__main__':
    explain(__doc__)
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT/'docs/scenes/README.md')

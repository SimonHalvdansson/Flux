"""Every check of a finished drawing before it is baked, and its previews on one sheet.

    python tools/preview_scene.py bonn --phases evening day night      first, for the pictures
    python tools/studio/review.py bonn [ID ...]

Runs preview_scene.py --check and --overlaps, predicts the size of the phone's model (modelsize.py) and looks for folded
faces (folded.py). For a draft it also stores the depth cuts between the rows of trees (--rows) in viewer/drafts/ID.json.
Prints the lines that count and ends in "OK" or in "NOT OK" with each reason. Folded faces are told, but do not count.
Then look at sheets/check-ID.jpg: frame and phone in the evening, phone at night, frame by day, and the middle of the
evening picture large. finish.py does the same and then puts the scene into the bake queue.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import re
import sys

from PIL import Image

from common import HERE, PREVIEWS, STUDIO, build, explain, run, save
from scene_cache import DRAFTS
import look

VERDICTS = 'LANDMARK', 'DEPTH', 'CARD', 'COVER', 'SMOKE', 'WATER'
MOST_LAMPS = 90
MOST_PIXELS = 250  # of two faces in one plane that may stay


def store_rows(site, said):
    """Put the suggested rows of trees into the draft, and return what changed."""
    found = re.search(r'LANDMARK rows (\[.*\])', said)
    if not found:
        return None
    path = DRAFTS/f'{site}.json'
    draft = json.loads(path.read_text())
    before, draft['rows'] = draft.get('rows') or [], json.loads(found[1])
    path.write_text(json.dumps(draft, indent=1, ensure_ascii=False)+'\n')
    return f'rows of trees {len(before)} -> {len(draft["rows"])}'


def check(site):
    """Lines about the scene, and the reasons against a bake."""
    draft = (DRAFTS/f'{site}.json').is_file()
    with ThreadPoolExecutor(5) as pool:
        rows = pool.submit(run, 'tools/preview_scene.py', site, '--rows') if draft else None
        said, planes = (pool.submit(run, 'tools/preview_scene.py', site, option) for option in ('--check', '--overlaps'))
        size, folds = (pool.submit(build, HERE/f'{name}.py', site, mark)
                       for name, mark in (('modelsize', 'MODEL'), ('folded', 'FOLDED')))
    said, planes, size, folds = said.result(), planes.result().stdout.splitlines(), size.result()[-1], folds.result()
    lines, bad = [], []
    if rows:
        lines.append(store_rows(site, rows.result().stdout) or 'no rows of trees')
    marks = [line for line in said.stdout.splitlines() if line.startswith((*VERDICTS, 'SUN', 'TRIANGLES', 'LAMPS', 'Error', 'Traceback'))]
    verdicts = [line for line in marks if line.startswith(VERDICTS)]
    # A sun that is hidden at dawn is only told.
    bad += [line for line in verdicts if not re.search(r'\bok\b', line)]+[line for line in marks if line.startswith('SUN evening') and 'HIDDEN' in line]
    lines += [line[:200] for line in marks if not line.startswith('LANDMARK') or line in bad]
    lamps = re.search(r'LAMPS (\d+)', said.stdout)
    if said.returncode or not marks:
        bad.append('--check failed: '+(said.stdout+said.stderr)[-600:])
    if lamps and int(lamps[1]) > MOST_LAMPS:
        bad.append(f'more than {MOST_LAMPS} lamps')
    planes = [line for line in planes if line.startswith('SPECKS')] or ['SPECKS no answer']
    lines += [line[:200] for i, line in enumerate(planes) if not i or int(line.split()[1]) >= MOST_PIXELS]
    if not re.search(r'\bok$', planes[0]):
        bad.append(planes[0])
    lines += [size, *folds[:4]]
    if not re.search(r'\bok\b', size):
        bad.append(size)
    if draft:
        draft = json.loads((DRAFTS/f'{site}.json').read_text())
        lines.append(f"sun_x {draft['sky']['sun_x']}, depth {draft['sky']['depth']}, water {draft['catalog'].get('water', False)}, "
                     f"{len(draft.get('landmarks') or [])} points for the framing test")
    return lines, bad


def sheet(site):
    look.draw(site)
    strip, front = Image.open(STUDIO/f'sheets/look-{site}.jpg'), Image.open(PREVIEWS/f'{site}-full-evening.jpg').convert('RGB')
    front = front.crop((0, round(front.height*.3), front.width, round(front.height*.8)))
    strip, front = (image.resize((1500, round(image.height*1500/image.width)), Image.Resampling.LANCZOS) for image in (strip, front))
    both = Image.new('RGB', (1500, strip.height+front.height))
    both.paste(strip, (0, 0))
    both.paste(front, (0, strip.height))
    return save(both, 'sheets', f'check-{site}.jpg')


def review(site):
    lines, bad = check(site)
    try:
        lines.append(str(sheet(site)))
    except OSError:
        bad.append(f'no previews: python tools/preview_scene.py {site} --phases evening day night')
    return '\n'.join([f'== {site}', *lines, *(f'NOT OK: {reason[:600]}' for reason in bad), *([] if bad else ['OK'])]), not bad


if __name__ == '__main__':
    explain(__doc__, 1)
    with ThreadPoolExecutor(2) as pool:
        good = True
        for text, fine in pool.map(review, sys.argv[1:]):
            print(text, flush=True)
            good &= fine
    sys.exit(not good)

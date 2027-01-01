"""Places and small helpers that the scripts in this folder share.

Everything is found from where this file lies, so a checkout can be anywhere. What the scripts write goes to
build/studio, which git ignores: sheets/ has pictures to look at, reports/ one report and one board per scene.
Blender loads this file too, so nothing that its Python lacks is imported at the top.
"""
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from contextvars import ContextVar
from functools import partial
import argparse
import filecmp
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(ROOT/'tools') not in sys.path:
    sys.path.insert(1, str(ROOT/'tools'))
from scene_paths import art, pack_of

# New bakes wait here until somebody has looked at them. The folder is laid out like the repository.
STAGE = ROOT/'build/iteration/stage'
STUDIO = ROOT/'build/studio'
# What a bake leaves behind: lossless paintings with the saved scene, and the passes of the model.
RENDERS = ROOT/'build/mobile'
PASSES = ROOT/'build/models'
PREVIEWS = ROOT/'build/previews'
LIGHTS = 'day', 'evening', 'night', 'dawn', 'dusk'
_review_folder = ContextVar('review_folder', default=None)


@contextmanager
def review_output(folder):
    """Keep comparison reports separate without moving the cached phone rasteriser."""
    token = _review_folder.set(folder)
    try:
        yield
    finally:
        _review_folder.reset(token)


def out(*parts):
    """A file below build/studio. Its folder is made if necessary."""
    folder = _review_folder.get() if parts and parts[0] in ('sheets', 'reports') else None
    path = (folder or STUDIO).joinpath(*parts)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def shown(path):
    return path.relative_to(ROOT) if path.is_relative_to(ROOT) else path


def explain(about, least=0):
    """Print what a script is for and stop, if somebody asks for that or gives it too few words."""
    asked = '-h' in sys.argv or '--help' in sys.argv
    if asked or len(sys.argv) <= least:
        print(about, file=sys.stdout if asked else sys.stderr)
        sys.exit(not asked)


# Scenes

def scenes():
    """Every scene in the app and every draft by its id, as the catalog describes it."""
    from scene_cache import catalog
    return {scene['id']: scene for scene in catalog()}


def published():
    from scene_cache import catalog
    return [scene['id'] for scene in catalog(unfinished=False)]


def files(folder):
    """The files of one scene, relative to its folder. Alpine shares its folder with other scenes, so only the places count
    where a scene keeps something. Tables of turbines belong to the script and not to a bake."""
    return {f.relative_to(folder) for part in ('', 'live', 'wide', 'wide/live') for f in (folder/part).glob('*')
            if f.is_file() and f.suffix != '.csv' and not f.name.startswith('.')}


def weight(folder):
    return sum((folder/name).stat().st_size for name in files(folder))


def same(one, other):
    """Do both files exist and hold the same bytes?"""
    return one.is_file() and other.is_file() and filecmp.cmp(one, other, shallow=False)


def unpublished(site):
    """Has the stage a painting or a model that is not in the app?"""
    new, old = art(site, STAGE), art(site)
    return (new/'live/mesh.bin').is_file() and not all(same(new/name, old/name) for name in ('day.avif', 'live/mesh.bin', 'live/day.avif'))


def versions(parser):
    """Options of the scripts that look at a finished model: which copy of it."""
    which = parser.add_mutually_exclusive_group()
    which.add_argument('--stage', dest='base', action='store_const', const=STAGE, help='the bake on the stage')
    which.add_argument('--app', dest='base', action='store_const', const=ROOT, help='the published version')
    which.add_argument('--base', type=Path, metavar='FOLDER', help='another folder laid out like the repository')


def version(site, base=None):
    """The copy to look at: the one that was asked for, else the bake on the stage, else the published version."""
    if base:
        return base
    if (art(site, STAGE)/'live/mesh.bin').is_file():
        return STAGE
    if not (art(site)/'live/mesh.bin').is_file():
        sys.exit(f'{site} has no model, neither on the stage nor in the app')
    print(f'{site} is not on the stage, this is the published version', file=sys.stderr)
    return ROOT


def spot(x, y):
    """A place in the painting of a city, given in fractions, the way the other scripts take it: tall:x:y or wide:x:y."""
    x, y = x*2304, y*2438
    return f'tall:{(x-579)/1146:.3f}:{y/2438:.3f}' if 579 <= x <= 1725 else f'wide:{x/2304:.3f}:{(y-381)/1676:.3f}'


# The queue

def queue():
    """What the bake queue is doing and has done."""
    from scene_queue import state
    with state(write=False) as data:
        return data


def busy(data):
    """Scenes whose files the queue is writing at this moment."""
    return {data['running']['id'], *data['encoding']} if data['running'] else set(data['encoding'])


def results(data):
    """The last result of every scene that was baked."""
    return {row['id']: row for row in data['done']}


def began(data):
    """When the first bake of this queue started. Older files are not its own."""
    return min((row['started'] for row in data['done']), default=time.time())


def snapshot():
    """What the status page of the studio shows. The studio need not be running."""
    sys.path.insert(1, str(ROOT/'viewer'))
    import status
    return status.snapshot()


# Other programs

def run(script, *words):
    """Run one of our scripts, given from the root of the repository, with this Python."""
    return subprocess.run([sys.executable, script, *map(str, words)], cwd=ROOT, capture_output=True, text=True)


def build(script, site, mark, *words):
    """Build a scene in Blender without rendering it, a few seconds, and run a script on it there.

    Returns the lines that the script printed with its mark at the beginning, or what went wrong.
    """
    done = subprocess.run(['blender', '-b', '--factory-startup', '--python-exit-code', '1',
                           '-P', 'tools/hillside.py' if site == 'alpine' else 'tools/landscapes.py', '-P', str(script),
                           '--', '1150', '12', site, 'review', *map(str, words)], cwd=ROOT, capture_output=True, text=True)
    if done.returncode:
        return [f'{site} failed: '+(done.stdout[-600:]+done.stderr[-900:]).replace('\n', ' / ')]
    return [line for line in done.stdout.splitlines() if line.startswith(mark)] or [f'{site}: nothing found']


def word(name, usual=None):
    """In Blender: the value of a word NAME=VALUE that build() was given."""
    return next((w[len(name)+1:] for w in sys.argv if w.startswith(name+'=')), usual)


def each(work, jobs, at_once=4):
    """The answers of work(job) in the order of the jobs, several worked on at once."""
    if len(jobs) < 2:
        yield from map(work, jobs)
        return
    with ProcessPoolExecutor(min(at_once, len(jobs))) as pool:
        yield from pool.map(work, jobs)


# Checks of a finished model. look(site, base) returns lines of text, and a line that needs no attention ends in "ok".

def attempt(look, job):
    site, base = job
    try:
        return look(site, base)
    except Exception as error:
        return [f'{type(error).__name__}: {error}'[:300]]


def check(look, about, at_once=4):
    """The command line of a check: ID ... [--app | --stage | --base FOLDER], every published scene without IDs."""
    parser = argparse.ArgumentParser(description=about, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='*', metavar='ID')
    versions(parser)
    args = parser.parse_args()
    if not args.sites:
        args.base = args.base or ROOT
    jobs = [(site, version(site, args.base)) for site in args.sites or published()]
    for (site, _), lines in zip(jobs, each(partial(attempt, look), jobs, at_once)):
        for line in lines:
            print(f'{site}: {line}', flush=True)


# Sheets

def label(image, text):
    from PIL import ImageDraw, ImageFont
    ImageDraw.Draw(image).text((6, 4), text, font=ImageFont.load_default(15), fill='white', stroke_width=2, stroke_fill='black')
    return image


def cut(image, x, y, reach):
    """The square around a pixel, moved inside where it would leave the picture."""
    x, y = min(max(int(x), reach), image.width-reach), min(max(int(y), reach), image.height-reach)
    return image.crop((x-reach, y-reach, x+reach, y+reach))


def grid(cells, columns, gap=4, back='white'):
    from PIL import Image
    columns = min(columns, len(cells))
    w, h = max(cell.width for cell in cells)+gap, max(cell.height for cell in cells)+gap
    sheet = Image.new('RGB', (columns*w-gap, -(-len(cells)//columns)*h-gap), back)
    for i, cell in enumerate(cells):
        sheet.paste(cell, (i % columns*w, i//columns*h))
    return sheet


def save(sheet, *parts):
    """Write a sheet below build/studio and return its name."""
    path = out(*parts)
    sheet.save(path, quality=88)
    return shown(path)

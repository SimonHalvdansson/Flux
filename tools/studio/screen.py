"""Flag exceptions in a bake. A clear screen is still waiting for artistic review.

    python tools/studio/screen.py --stage bonn ghent
    python tools/studio/screen.py --app --assets all
    python tools/studio/screen.py --app --against build/studio/before/harbour bonn

The normal pass reuses a current full acceptance check. --fresh repeats it.
--assets checks the delivery without Blender, a C++ compiler or the saved renders.
Reports are separate for app, stage and saved copies. Exit 1 means a broken
delivery or check, 2 means the requested check could not run. --strict also
exits 1 for review flags. Neither command publishes anything.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import struct
import sys
import time
import zlib

import numpy as np
from PIL import Image

from common import LIGHTS, ROOT, STAGE, STUDIO, art, files, pack_of, published, scenes, shown, versions, weight
from model_layers import TWO_SETS
from model_streams import HEADER
from phone import read_mesh
from review_io import latest, location, queue_view, replace_text, report_path, stamps, writing

GRID = struct.Struct('<4sHH8f')
VIEWS = ('portrait', 'landscape')


def required(scene):
    """Share the city paintings and all but the separately baked atlases."""
    site, city = scene['id'], scene.get('collection') == 'Cities'
    for wide in (False, True):
        folder = Path('wide' if wide else '')
        yield folder/'villa.mesh'
        if city or scene.get('water'):
            yield folder/('motion.mask' if city else 'water.mask')
        if not city or not wide:
            for light in LIGHTS:
                yield folder/(light+'.avif')
        if not wide or site in TWO_SETS:
            yield folder/'live/mesh.bin'
            for light in LIGHTS:
                yield folder/'live'/(light+'.avif')
        if not city and site != 'offshore':
            yield folder/'canopy.mesh'
            yield folder/'canopy.alpha'
            for light in LIGHTS:
                yield folder/f'wind_{light}.webp'
        if not wide and scene.get('vehicle'):
            yield folder/'actor.path'
            for light in LIGHTS:
                yield folder/f'actor_{light}.webp'


def camera(folder, wide, city):
    raw = (folder/'villa.mesh').read_bytes()
    magic, x, y, span, rise, focal, *pose = GRID.unpack_from(raw)
    if (magic != b'FLX4' or (x, y) != ((216, 156) if wide else (112, 232))
            or len(raw) != GRID.size+2*(x+1)*(y+1)):
        raise ValueError('wrong depth grid or orientation')
    ratio = (1.375 if city else 1.125) if wide else .47
    if (not np.isfinite([span, rise, focal, *pose]).all() or min(span, rise, focal) <= 0
            or abs(span/rise-ratio) > .001 or abs(math.hypot(*pose[-2:])-1) > .001):
        raise ValueError('invalid camera or aspect ratio')
    depth = np.frombuffer(raw, '<u2', offset=GRID.size).reshape(y+1, x+1) & 32767
    if not depth.min() or depth.max() > 25000 or np.all(depth == 25000):
        raise ValueError('empty or invalid depth grid')
    # Locate the first solid part of each column. Ignore a solitary spire
    # when measuring the skyline. Keep bottom coverage as a separate check.
    top = np.argmax(np.vstack((depth < 25000, np.ones(x+1, bool))), axis=0)
    return dict(focal=round(focal, 3), pose=[round(n, 5) for n in pose],
                skyline=round(float(np.median(top))/y, 3),
                bare=round(float(np.mean(depth[-1] == 25000)), 3))


def model_info(path):
    with path.open('rb') as stream:
        magic, _, total, count, width, height, top, *_ = HEADER.unpack(stream.read(HEADER.size))
    return dict(format=magic.decode('ascii'), triangles=total//3, vertices=count, atlas=[width, height])


def check_size(path, expected):
    with Image.open(path) as image:
        if image.size != tuple(expected):
            raise ValueError(f'{path.name} is {image.width}x{image.height}, expected {expected[0]}x{expected[1]}')


def inspect_assets(scene, base, reference, add):
    site, city = scene['id'], scene.get('collection') == 'Cities'
    folder = art(site, base)
    paths = files(folder)
    valid = {p for p in paths if (folder/p).stat().st_size}
    missing = sorted(set(required(scene))-valid)
    if missing:
        add('fail', 'missing assets', ', '.join(p.as_posix() for p in missing))
    thumb = base/'viewer/thumbnails'/(site+'.webp')
    try:
        check_size(thumb, (500, 686))
    except (OSError, ValueError) as exc:
        add('fail', 'thumbnail', str(exc))
    if base == ROOT and pack_of(site):
        from scene_paths import preview
        for night in (False, True):
            path = preview(site, night)
            if not path.is_file() or not path.stat().st_size:
                add('fail', 'preview', str(shown(path)))
    size = weight(folder)
    prior = art(site, reference) if reference else None
    previous = weight(prior) if prior and (prior/'live/mesh.bin').is_file() else None
    info = dict(bytes=size, previous=previous, views={})
    if previous and size-previous > max(64000, previous*.03):
        add('review', 'size', f'+{(size-previous)/1000:.0f} kB ({100*(size/previous-1):.1f}%)')
    if missing:
        return info
    for wide, label in enumerate(VIEWS):
        view = folder/'wide' if wide else folder
        try:
            frame = camera(view, wide, city)
            live = view/'live' if wide and site in TWO_SETS else folder/'live'
            frame.update(model_info(live/'mesh.bin'))
            info['views'][label] = frame
            if frame['bare'] > .005:
                add('review', 'clipping', f"{label} bottom is {frame['bare']:.1%} sky")
            if not wide or site in TWO_SETS:
                read_mesh(site, bool(wide), base)
                if frame['triangles'] > 400000:
                    add('fail', 'geometry', f"{label} exceeds 400,000 triangles")
                for light in LIGHTS:
                    check_size(live/(light+'.avif'), frame['atlas'])
            if not city or not wide:
                size = (2304, 2438) if city else (1728, 1536) if wide else (1222, 2600)
                for light in LIGHTS:
                    check_size(view/(light+'.avif'), size)
            if city or scene.get('water'):
                mask = zlib.decompress((view/('motion.mask' if city else 'water.mask')).read_bytes())
                channels = 3 if city and (scene.get('vehicle') or site == 'paris') else 2 if city or site == 'hydro' else 1
                if len(mask) != 480*1024*channels or (scene.get('water') and 255 not in mask[::channels]):
                    raise ValueError('invalid motion or water mask')
            if not city and site != 'offshore':
                canopy = (view/'canopy.mesh').read_bytes()
                u, v = struct.unpack_from('<HH', canopy)
                if len(canopy) != 4+2*(u+1)*(v+1):
                    raise ValueError('invalid canopy grid')
        except (OSError, ValueError, struct.error, zlib.error) as exc:
            add('fail', 'geometry or texture', f'{label} {exc}')
            continue
        if previous:
            old = prior/'wide' if wide else prior
            try:
                before = camera(old, wide, city)
                if abs(frame['skyline']-before['skyline']) > .055 or abs(frame['focal']/before['focal']-1) > .05:
                    add('review', 'framing', f"{label} skyline {before['skyline']:.1%} → {frame['skyline']:.1%}, "
                        f"lens {before['focal']:g} → {frame['focal']:g}")
                if not wide or site in TWO_SETS:
                    n = model_info(old/'live/mesh.bin')['triangles']
                    if n and abs(frame['triangles']/n-1) > .2:
                        add('review', 'geometry', f"{label} {n:,} → {frame['triangles']:,} triangles")
            except (OSError, ValueError, struct.error) as exc:
                add('review', 'reference', f'{label} {exc}')
    if city and len(info['views']) == 2:
        a, b = info['views'].values()
        if not np.allclose([a['focal'], *a['pose']], [b['focal'], *b['pose']], atol=.003):
            add('review', 'variant', 'city cameras have different viewpoints')
    return info



def sample(live, flat, kinds):
    """Keep only small samples in memory. The board already draws the full frames."""
    def down(image):
        return np.asarray(image.convert('L').resize((64, 64), Image.Resampling.BOX), np.int16)
    return down(live), down(flat), int(np.count_nonzero(kinds == 999)), kinds.size


def lighting(samples, add):
    """Compare lights within each camera, and residuals between the two cameras."""
    levels = {}
    for label, frames in samples.items():
        levels[label] = {}
        for name in LIGHTS:
            model, painted, empty, area = frames[name]
            levels[label][name] = [round(float(im.mean()), 2) for im in (model, painted)]
            if empty > .001*area:
                add('review', 'clipping', f'{label} {empty/area:.1%} undrawn pixels')
            for role, pixels in [('model', model), ('painting', painted)]:
                if pixels.std() < 1.5 or pixels.mean() < 1 or pixels.mean() > 254:
                    add('fail', 'lighting', f'{label} {name} {role} is nearly uniform')
            if abs(float((model-painted).mean())) > 10:
                add('review', 'lighting', f'{label} {name} brightness differs by over 10 levels')
        for i, name in enumerate(LIGHTS):
            for other in LIGHTS[:i]:
                distance = [float(np.abs(a-b).mean()) for a, b in zip(frames[name][:2], frames[other][:2])]
                if min(distance) < .5:
                    add('fail' if {name, other} == {'day', 'night'} else 'review',
                        'lighting', f'{label} {other} and {name} look identical in '
                        + ('model' if distance[0] < .5 else 'painting'))
        if levels[label]['day'][0]-levels[label]['night'][0] < 18:
            add('review', 'lighting', f'{label} daylight is unusually close to night')
    for name in LIGHTS:
        # Landscape can include more sky or water. Compare the deviation of
        # each view from *its own* painting, not their absolute brightness.
        a, b = [np.abs(samples[key][name][0]-samples[key][name][1]).mean() for key in VIEWS]
        if max(a, b) > 6 and abs(a-b) > 3:
            add('review', 'variant', f'{name} model/painting difference {a:.1f} portrait, {b:.1f} landscape')
    return levels


def classify(lines, add):
    """Preserve the local checks and their crop coordinates. Small specks stay in the detail report."""
    for line in lines:
        words = line.strip().split(maxsplit=1)
        if len(words) != 2 or words[0][0].isdigit():
            continue
        name, detail = words
        if re.search(r'(?:\w*(?:Error|Exception)|SystemExit):', detail):
            add('fail', name, detail)
        elif name in LIGHTS:
            if detail.endswith('look'):
                add('review', 'painting', f'{name} {detail[:-4].strip()}')
        elif name == 'model' or re.search(r'\bok$', detail) and 'gaps ' not in detail:
            continue
        elif name == 'water':
            add('fail', name, detail)
        else:
            numbers = re.findall(r'(\d+)(?: px| at )', detail)
            largest = max(map(int, numbers), default=0)
            limit = {'holes': 50, 'holesea': 40, 'darkgap': 500, 'missing': 300, 'patchgap': 100}.get(name)
            tiny = limit and largest and largest < limit and 'empty ' not in detail
            add('note' if tiny else 'review', name, detail)


def assess(site, base, reference, level, lines=(), samples=None):
    findings = []

    def add(severity, name, detail):
        entry = dict(severity=severity, check=name, detail=detail)
        if entry not in findings:
            findings.append(entry)

    data = inspect_assets(scenes()[site], base, reference, add)
    classify(lines, add)
    if samples:
        data['lights'] = lighting(samples, add)
    elif level != 'assets' and not any(f['severity'] == 'fail' for f in findings):
        add('fail', 'board', 'could not measure both views in all five lights')
    order = {'fail': 0, 'review': 1, 'note': 2}
    findings.sort(key=lambda f: order[f['severity']])
    verdict = next((f['severity'] for f in findings if f['severity'] != 'note'), 'clear')
    return dict(id=site, source=location(base), reference=location(reference) if reference else None,
                baseline=stamps(site, reference) if reference else None,
                level=level, checked=time.time(), verdict=verdict, findings=findings, **data)


def record(result, base, before):
    site = result['id']
    if before != stamps(site, base):
        raise RuntimeError(f'{site} changed during screening, repeat after the bake')
    result['files'] = before
    path = report_path(site, base)
    # A quick inventory must not erase more complete evidence for the same files.
    if result['level'] != 'full' and result['verdict'] != 'fail' and latest(site, base, full=True):
        return
    replace_text(path, json.dumps(result, ensure_ascii=False, indent=1, allow_nan=False)+'\n')


def short(result):
    seen = []
    for f in result['findings']:
        if f['severity'] != 'note' and f['check'] not in seen:
            seen.append(f['check'])
    return ', '.join(seen) or result['verdict']



def evaluate_site(site, base, *, reference=None, level='full', fresh=False):
    """Never fall back to the published version when the staged files are incomplete."""
    base = base.resolve()
    if reference is None and base != ROOT:
        reference = ROOT
    if reference is not None:
        reference = reference.resolve()
    if level == 'assets':
        before = stamps(site, base)
        result = assess(site, base, reference, level)
        record(result, base, before)
        return result
    if not fresh:
        saved = latest(site, base, full=True)
        if (saved and saved.get('reference') == (location(reference) if reference else None)
                and saved.get('baseline') == (stamps(site, reference) if reference else None)):
            return saved
    from accept import evaluate
    folder = None if base == STAGE and level == 'full' else report_path(site, base).parent
    return evaluate(site, base, level == 'quick', reference=reference, folder=folder)[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='+', metavar='ID')
    versions(parser)
    parser.add_argument('--against', type=Path, help='a saved copy of the earlier assets')
    parser.add_argument('--fresh', action='store_true', help='ignore a current full report')
    parser.add_argument('--strict', action='store_true')
    how = parser.add_mutually_exclusive_group()
    how.add_argument('--assets', action='store_true')
    how.add_argument('--quick', action='store_true', help='screen the board and skip the slower local probes')
    args = parser.parse_args()
    known = scenes()
    items = published() if args.sites == ['all'] else list(dict.fromkeys(args.sites))
    if any(s not in known for s in items):
        parser.error('use catalog IDs or all')
    if args.against and not args.against.is_dir():
        parser.error('the earlier folder does not exist')
    counts = Counter()
    for site in items:
        base = args.base or (STAGE if args.sites != ['all'] and files(art(site, STAGE)) else ROOT)
        if base.resolve() == STAGE and site in writing(queue_view()[0]):
            print(site, 'busy, skipping until the writer finishes')
            counts['busy'] += 1
            continue
        try:
            level = 'assets' if args.assets else 'quick' if args.quick else 'full'
            result = evaluate_site(site, base, reference=args.against, level=level, fresh=args.fresh)
            counts[result['verdict']] += 1
            if result['verdict'] != 'clear' or len(items) <= 6:
                print(site, result['verdict'], short(result) if result['verdict'] != 'clear' else '',
                      shown(report_path(site, base.resolve())), flush=True)
                if result['verdict'] == 'fail':
                    print(' ', result['findings'][0]['detail'][:200])
        except (RuntimeError, OSError, ValueError) as error:
            print(site, 'incomplete', str(error)[:200], file=sys.stderr)
            counts['incomplete'] += 1
    print(' '.join(f'{count} {key}' for key, count in counts.items()))
    if counts['busy'] or counts['incomplete']:
        return 2
    return int(bool(counts['fail'] or (args.strict and counts['review'])))


if __name__ == '__main__':
    sys.exit(main())

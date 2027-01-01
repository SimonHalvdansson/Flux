"""Compare a finished bake with its painting and run every check on it, before it is published.

    python tools/studio/accept.py bonn ghent        the bake on the stage, else the published version (--app)
    python tools/studio/accept.py --quick bonn      board and numbers only, a few seconds

Writes the board build/studio/reports/ID.jpg (boards.py says what is where) and the report ID.txt beside it. How to read it:
    6.74 -> 6.97 MB    size of the published version and of this one
    model              its triangles (400,000 are the limit) and the size of the texture
    day, evening ...   how far model and painting are apart on the phone and in landscape, in levels of 255: the mean, and
                       what 99 % of the picture stay below. Cities reach about 2/14. "look" marks more than 6.5/42
    black              spots that are black in the model and light in the painting, by day
    water              the model, the catalog entry and the motion masks must agree
Then come the other checks under the name of their script. A line that needs no attention ends in ok. The places can be
handed to blackcrop.py and zoomin.py as they are.
"""
import argparse
from functools import partial
import importlib

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

from common import LIGHTS, ROOT, STAGE, art, each, label, out, review_output, save, scenes, version, versions, weight
import lasttab
from phone import painting, read_mesh, skin, view
from review_io import replace_text, stamps
from screen import VIEWS, assess, record, sample

CHECKS = 'edgetest', 'leaffold', 'holesea', 'holes', 'missing', 'darkgap', 'patchgap', 'veils', 'blackwhy'


def difference(a, b):
    """Mean and 99th percentile of the difference in colour, after a blur that hides jagged edges."""
    size = a.width//6, a.height//6
    a, b = (np.asarray(image.resize(size, Image.Resampling.BOX), np.int16) for image in (a, b))
    gap = np.abs(a-b).mean(2)
    return gap.mean(), np.percentile(gap, 99)


def black(live, flat):
    """Spots that are black in the model and light in the painting. A face that lies hidden under a patch of ground or
    inside another part bakes black, and shows when the phone's model lacks the patch."""
    light = np.asarray(flat.filter(ImageFilter.MinFilter(5))).max(2)
    dark = (np.asarray(live).max(2) < 12) & (light > 60)
    marks, n = ndimage.label(dark, np.ones((3, 3)))
    sizes = np.bincount(marks.ravel())[1:]
    for i in np.argsort(-sizes)[:3]:
        if sizes[i] >= 100:
            y, x = ndimage.center_of_mass(dark, marks, i+1)
            yield int(sizes[i]), x/live.width, y/live.height


def board(site, base):
    """Return the board's lines and compact samples for regression screening."""
    scene, current = scenes()[site], art(site)
    before, after = (weight(folder)/1e6 if folder.is_dir() else 0 for folder in (current, art(site, base)))
    meshes = [read_mesh(site, wide, base) for wide in (False, True)]
    lines = [f'{before:.2f} -> {after:.2f} MB ({(after-before)*1e3:+.0f} kB)',
             f'model    {len(meshes[0].index)//3:,} triangles, texture {meshes[0].width}x{meshes[0].height}']
    w, h, W, H = 270, 575, 450, 328
    sheet = Image.new('RGB', (w*7, h+H*2+20), '#181b1e')

    def put(image, x, y, size, text):
        sheet.paste(label(image.resize(size, Image.Resampling.LANCZOS), text), (x, y))
    dark = []
    samples = {label: {} for label in VIEWS}
    for i, light in enumerate(LIGHTS):
        gaps = []
        for mesh in meshes:
            texture = skin(mesh, light)
            colours, _, kinds, _ = view(mesh, light, 1500, texture=texture, layers_too=True)
            live, flat = Image.fromarray(colours), painting(scene, mesh.wide, light, base)
            small = flat.resize(live.size, Image.Resampling.LANCZOS)
            samples[VIEWS[mesh.wide]][light] = sample(live, small, kinds)
            gaps.append(difference(small, live))
            if light == 'day':
                dark += [f'{size} at {site}:{"wide" if mesh.wide else "tall"}:{x:.3f}:{y:.3f}' for size, x, y in black(live, small)]
            if not mesh.wide:
                put(live, w*i, 0, (w, h), f'model {light}')
                if light in ('evening', 'day'):
                    put(flat, w*(5 if light == 'evening' else 6), 0, (w, h), f'painted {light}')
            elif light != 'dusk':
                x = (W+22)*('day', 'evening', 'night', 'dawn').index(light)
                put(live, x, h+10, (W, H), f'landscape {light}')
                far = view(mesh, light, 1500, 2, (1 if i % 2 else -1, 1 if i in (0, 1, 3) else -1), texture)
                put(far, x, h+H+20, (W, H), f'far tab {light}')
        odd = any(mean > 6.5 or most > 42 for mean, most in gaps)
        lines.append(f'{light:8} portrait {gaps[0][0]:.1f}/{gaps[0][1]:.0f}  landscape {gaps[1][0]:.1f}/{gaps[1][1]:.0f}{"  look" if odd else ""}')
    lines.append('black    '+(', '.join(dark) or 'ok'))
    # The Android tests want the same answer from the model, the masks and the catalog entry.
    wet = any(((kind >= 512) & (kind <= 767)).any() for kind in (mesh.kind[mesh.index] for mesh in meshes))
    lines.append('water    '+('ok' if wet == bool(scene.get('water')) else
                             f'the model has {"some" if wet else "none"}, the catalog says otherwise: set "water" and hasWater, then masks.py {site}'))
    save(sheet, 'reports', f'{site}.jpg')
    return lines, samples


def inspect(job):
    """One part of the report, in a process of its own."""
    name, site, base, folder = job
    with review_output(folder):
        return check(name, site, base)


def check(name, site, base):
    try:
        if name == 'board':
            return board(site, base)
        if name == 'lasttab':
            lasttab.draw((site, base))
            return []
        look = importlib.import_module(name).look
        if name == 'blackwhy':
            # Its smaller spots, and faces seen from the back, hardly ever show on a phone.
            look = partial(look, least=120, reasons=('plane', 'void'))
        return [f'{name:8} {line}' for line in look(site, base)]
    except (Exception, SystemExit) as error:
        lines = [f'{name:8} {type(error).__name__}: {error}'[:300]]
        return (lines, {}) if name == 'board' else lines


def evaluate(site, base, quick=False, *, reference=None, folder=None):
    """One pass serves the existing text report, the board and the machine-readable verdict."""
    before = stamps(site, base)
    names = ('board', 'lasttab', *(() if quick else CHECKS))
    parts = each(inspect, [(name, site, base, folder) for name in names], 5)
    lines, samples = next(parts)
    for part in parts:
        lines.extend(part)
    where = {STAGE: 'on the stage', ROOT: 'published'}.get(base, base)
    text = '\n'.join([f'{site}: {where}', *('  '+line for line in lines)])+'\n'
    if reference is None and base != ROOT:
        reference = ROOT
    result = assess(site, base, reference, 'quick' if quick else 'full', lines, samples)
    with review_output(folder):
        report_file = out('reports', f'{site}.txt')
        result['report'] = str(report_file.relative_to(ROOT).as_posix())
        record(result, base, before)
        replace_text(report_file, text)
    return text, result


def report(site, base, quick=False):
    text, _ = evaluate(site, base, quick)
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='+', metavar='ID')
    parser.add_argument('--quick', action='store_true', help='board and numbers without the other checks')
    versions(parser)
    args = parser.parse_args()
    for site in args.sites:
        print(report(site, version(site, args.base), args.quick), flush=True)


if __name__ == '__main__':
    main()

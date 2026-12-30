"""Sharp things in the sky of a painting that do not reach the ground, such as a mast whose foot ends in the air.

    python tools/studio/floating.py bonn            its lossless painting at night
    python tools/studio/floating.py --light day     every scene that has one
    python tools/studio/floating.py --last bonn     the model on the last tab instead (landscape view)

Looks between the time card and the horizon. A line gives the number of things, then place (fractions of the picture) and
size in pixels, tallest first. sheets/floating.jpg shows them. Birds, aircraft, balloons and kites are found too, so the
sheet decides.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

from common import LIGHTS, RENDERS, each, grid, label, save, version, versions
from phone import read_mesh, view

Image.MAX_IMAGE_PIXELS = None
WIDTH, HEIGHT, WIDE = 3456, 3657, 2514  # of the lossless painting, and the height of a landscape view of the same width


def picture(site, light, base):
    """The painting, or the model of a version on its last tab."""
    if base:
        return view(read_mesh(site, True, base), light, WIDTH, 2)
    path = RENDERS/site/f'hill_{light}.png'
    return Image.open(path).convert('RGB') if path.is_file() else None


def look(job):
    site, light, base = job
    image = picture(*job)
    if image is None:
        return None
    w, h = image.size
    top, low = (0, int(.6*h)) if base else (int(.285*h), int(.47*h))
    grey = ndimage.gaussian_filter(np.asarray(image.crop((0, top, w, low)), np.float32).mean(2), 1.)
    edges = np.abs(grey-ndimage.gaussian_filter(grey, 7)) > 5
    # Follow the colour of the sky downwards in strips. A strip ends at its horizon.
    strip, high = 96, grey.shape[0]
    sky = np.zeros(grey.shape, bool)
    for x in range(0, w, strip):
        part = grey[:, x:x+strip]
        tone, lost = np.median(part[:4]), 0
        for y in range(high):
            near = np.abs(part[y]-tone) < 5
            if near.mean() > .25:
                tone, lost = np.median(part[y][near]), 0
                sky[y, x:x+strip] = np.abs(part[y]-tone) < 6
            else:
                lost += 1
                if lost > 10:
                    break
    marks, _ = ndimage.label(ndimage.binary_closing(edges, np.ones((7, 7))), np.ones((3, 3)))
    found = []
    for rows, columns in ndimage.find_objects(marks):
        y0, y1, x0, x1 = rows.start, rows.stop, columns.start, columns.stop
        if y1-y0 < 34 or y1+18 > high or x1-x0 > 700:
            continue
        left, right = max(0, x0-22), min(w, x1+22)
        sides = [side.mean() for side in (sky[y0:y1, left:max(1, x0-7)], sky[y0:y1, min(w-1, x1+7):right]) if side.size]
        if sky[y1+5:y1+17, left:right].mean() > .96 and min(sides, default=1.) > .96:
            found.append((x0, y0+top, x1, y1+top))
    return sorted(found, key=lambda box: box[1]-box[3])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='*', metavar='ID')
    parser.add_argument('--light', choices=LIGHTS, default='night')
    parser.add_argument('--last', action='store_true', help='the model on the last tab')
    versions(parser)
    args = parser.parse_args()
    sites = args.sites or sorted(f.parent.name for f in RENDERS.glob(f'*/hill_{args.light}.png'))
    jobs = [(site, args.light, version(site, args.base) if args.last else None) for site in sites]
    cells, bare, height = [], [], WIDE if args.last else HEIGHT
    for job, found in zip(jobs, each(look, jobs, 3)):
        site = job[0]
        if found is None:
            bare.append(site)
        elif found:
            print(f'{site}: {len(found)},', ' '.join(f'{(x0+x1)/2/WIDTH:.3f},{y1/height:.3f}({x1-x0}x{y1-y0})' for x0, y0, x1, y1 in found[:7]), flush=True)
            image = picture(*job)
            for x0, y0, x1, y1 in found[:4]:
                x, y, r = (x0+x1)//2, (y0+y1)/2, max(150, (y1-y0)*.9)
                near = image.crop((int(x-r), int(y-r*.8), int(x+r), int(y+r*1.3))).resize((190, 200), Image.Resampling.LANCZOS)
                cells.append(label(near, f'{site} {x/WIDTH:.2f}'))
        elif args.sites:
            print(f'{site}: ok')
    if bare:
        print('without a painting:', *bare)
    if cells:
        print(save(grid(cells, 8), 'sheets', 'floating.jpg'))


if __name__ == '__main__':
    main()

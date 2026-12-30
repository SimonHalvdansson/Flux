"""Patches where the model of a city shows something else than its painting, by day on the first tab.

    python tools/studio/missing.py bonn             the bake on the stage, else the published version (--app)
    python tools/studio/missing.py --from 0 bonn    small differences too

A pane that the baker dropped lets the town behind it shine through, and holes.py only finds that where the sky stands
there. Leaves, water, halos and the borders between bright and dark things do not count. A line ends in ok (under 1000
pixels of the painting, 3456 pixels wide) or gives the pixels in the six largest patches, and for four of them the size,
the place and the mean colours of painting and model. sheets/missing-ID.jpg shows three, painting on the left.
Known and harmless: ribs of tiled roofs, glossy slates, foam, flags, moving trains, black lines that only the painting has.
"""
import argparse
from functools import partial

import numpy as np
from PIL import Image
from scipy import ndimage

from common import attempt, each, grid, label, save, scenes, spot, version, versions
from holes import WIDTH, compare
import model_layers as layers

SOLID = [0, layers.SKY, layers.PAVING, layers.TERRAIN]


def look(site, base, least=1000, step=2):
    if scenes()[site].get('collection') != 'Cities':
        return []
    model, paint, colours = compare(site, base)
    some = np.zeros(model.face.shape, bool)
    some[::step, ::step] = True
    kind = np.where(model.face >= 0, model.tags[model.face], 999)
    y, x = np.nonzero((model.leaf < 0) & (model.face >= 0) & model.frame & np.isin(kind, SOLID) & some)
    h, w = (-(-n//step) for n in model.face.shape)
    live, seen = np.zeros((h, w, 3), np.float32), np.zeros((h, w), bool)
    live[y//step, x//step], seen[y//step, x//step] = colours(y, x), True
    flat = paint[::step, ::step].astype(np.float32)
    # Means over 5 x 5 samples of what counts, so that thin bars and shifts by a pixel cancel out.
    share = ndimage.uniform_filter(seen.astype(np.float32), 5)
    mean = [np.stack([ndimage.uniform_filter(np.where(seen, picture[..., k], 0), 5) for k in range(3)], 2)/np.maximum(share, .01)[..., None]
            for picture in (flat, live)]
    marks, n = ndimage.label(np.where(share > .6, abs(mean[0]-mean[1]).max(2), 0) > 26)
    sizes = np.bincount(marks.ravel(), minlength=n+1)*step*step*(WIDTH/model.face.shape[1])**2
    sizes[0] = 0
    boxes = ndimage.find_objects(marks)
    rows = []
    for i in np.argsort(-sizes)[:6]:
        if sizes[i] < 500:
            break
        box = boxes[i-1]
        at = marks[box] == i
        cy, cx = ndimage.center_of_mass(at)
        rows.append((int(sizes[i]), cx+box[1].start, cy+box[0].start,
                     *(picture[box][at].mean(0).round().astype(int).tolist() for picture in (flat, live))))
    total = sum(row[0] for row in rows)
    if not rows or total < least:
        return ['ok']
    cells = []
    for size, cx, cy, *_ in rows[:3]:
        r = 90
        cx, cy = min(max(int(cx), r), w-r), min(max(int(cy), r), h-r)
        for picture in (flat, np.where(seen[..., None], live, flat*.5)):
            cells.append(Image.fromarray(picture[cy-r:cy+r, cx-r:cx+r].clip(0, 255).astype(np.uint8)))
        label(cells[-2], f'{size} px')
    save(grid(cells, 6), 'sheets', f'missing-{site}.jpg')
    return [f'{total} px, '+', '.join(f'{size} at {site}:{spot(cx/w, cy/h)} painting {a} model {b}' for size, cx, cy, a, b in rows[:4])]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='+', metavar='ID')
    parser.add_argument('--from', dest='least', type=int, default=1000, metavar='PIXELS')
    versions(parser)
    args = parser.parse_args()
    jobs = [(site, version(site, args.base)) for site in args.sites]
    for (site, _), lines in zip(jobs, each(partial(attempt, partial(look, least=args.least)), jobs, 2)):
        for line in lines:
            print(f'{site}: {line}', flush=True)

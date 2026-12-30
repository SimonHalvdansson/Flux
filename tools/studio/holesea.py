"""Sky, or nothing at all, below the first row of water or ground: the surface ends too early there or has a gap.

    python tools/studio/holesea.py bonn             the bake on the stage, else the published version (--app)

Looks at the first and the last tab with the phone level and tilted, in both frames, 16 views in all. A line ends in ok or
gives the bare pixels of the worst view (1300 pixels along its longer side), the largest spot with its size and place
(fractions of the view), the tab, the tilt, and how many views have one.
"""
import numpy as np
from scipy import ndimage

from common import check
from phone import read_mesh, skin, view
import model_layers as layers

POSES = (2, (0, 0)), (2, (-1, -1)), (2, (1, 1)), (2, (-1, 1)), (2, (1, -1)), (0, (0, 0)), (0, (-1, -1)), (0, (1, -1))
GROUND = [layers.WATER, layers.TERRAIN, layers.PAVING, layers.GLASS]


def look(site, base):
    found = []
    for wide in (True, False):
        mesh = read_mesh(site, wide, base)
        texture = skin(mesh, 'day')
        for tab, tilt in POSES:
            kinds = view(mesh, 'day', 1300, tab, tilt, texture, layers_too=True)[2].astype(int)
            ground = (kinds >= 512) & (kinds <= 767) | np.isin(kinds, GROUND)
            bare = np.maximum.accumulate(ground, axis=0) & np.isin(kinds, (layers.SKY, 999))
            marks, n = ndimage.label(bare)
            if not n:
                continue
            sizes = np.bincount(marks.ravel())
            sizes[0] = 0
            k = int(sizes.argmax())
            if sizes[k] < 12:
                continue
            y, x = np.nonzero(marks == k)
            h, w = kinds.shape
            found.append((int(bare.sum()), int(sizes[k]), f'{np.ptp(x)+1}x{np.ptp(y)+1}',
                          f'{"wide" if wide else "tall"} {x.mean()/w:.3f},{y.mean()/h:.3f}', tab+1, tilt))
    if not found:
        return ['ok']
    total, size, box, at, tab, tilt = max(found)
    return [f'{total} px bare, largest {size} ({box}) at {at}, tab {tab}, tilt {tilt}, in {len(found)} of 16 views']


if __name__ == '__main__':
    check(look, __doc__)

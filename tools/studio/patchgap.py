"""Places where a finished model shows something else than its painting, by daylight and below the skyline.

    python tools/studio/patchgap.py bonn            the bake on the stage, else the published version (--app)

Both are blurred, so thin lines and the edges of leaves drop out. A line ends in ok or names a place for blackcrop.py with
its size (pixels of a view 2200 pixels along its longer side) and the colours of model and painting. missing.py looks
closer, but only at cities.
"""
import numpy as np
from PIL import ImageFilter
from scipy import ndimage

from common import check, scenes
from phone import pair


def look(site, base):
    found = []
    for wide in (False, True):
        live, flat = pair(site, scenes()[site], wide, 'day', 2200, base)
        a, b = (np.asarray(image.filter(ImageFilter.BoxBlur(9))).astype(int) for image in (live, flat))
        gap = np.abs(a-b).max(2)
        gap[:int(len(a)*.36)] = 0
        marks, n = ndimage.label(gap > 46)
        sizes = np.bincount(marks.ravel())
        sizes[0] = 0
        for k in np.argsort(-sizes)[:6]:
            if sizes[k] < 500:
                break
            y, x = np.nonzero(marks == k)
            i = np.argmax(gap[y, x])
            y, x = y[i], x[i]
            found.append((int(sizes[k]), f'{site}:{"wide" if wide else "tall"}:{x/live.width:.3f}:{y/live.height:.3f}',
                          f'model {a[y, x].tolist()}, painting {b[y, x].tolist()}'))
    return [f'{size} px at {at}, {colours}' for size, at, colours in sorted(found, reverse=True)] or ['ok']


if __name__ == '__main__':
    check(look, __doc__)

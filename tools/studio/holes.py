"""Sky that shows through a gap in the model of a city where its painting has a wall, by day on the first tab.

    python tools/studio/holes.py bonn               the bake on the stage, else the published version (--app)

A gap is a small island of sky (under 4000 pixels of the painting, 3456 pixels wide) with another colour than the painting.
A line ends in ok or gives the pixels in all gaps and the places of the largest ones, then spots at the edge of the open
sky ("rim", often antennas and twigs that only the painting has) and pixels where nothing is drawn at all ("empty").
sheets/holes-ID.jpg shows the largest of them, painting on the left. A dozen pixels between two gables do no harm.
"""
import struct

import numpy as np
from PIL import Image
from scipy import ndimage

from common import RENDERS, ROOT, art, check, cut, grid, label, same, save, scenes, spot, STAGE
import match_painting
import model_layers as layers

WIDTH = 3456  # pixels of a lossless painting. Without it the published one stands in, and areas are scaled up.


class Shown(match_painting.Match):
    """Which place of the texture each pixel of the painting shows. The steps are left out that only the packer needs."""
    def owners(self):
        pass

    def texels(self, *_):
        pass

    def firm_pixels(self):
        return ()

    leaf_pixels = firm_pixels


def painted(site, base):
    """The painting by day that belongs to a version of the scene, lossless if it is still there."""
    render = RENDERS/site/'hill_day.png'
    published, staged = art(site)/'day.avif', art(site, STAGE)/'day.avif'
    # A bake that was not published yet has replaced the render of the version in the app.
    if not render.is_file() or base == ROOT and staged.is_file() and not same(staged, published):
        render = art(site, base)/'day.avif'
    return np.asarray(Image.open(render).convert('RGB'))


def compare(site, base):
    """The model as seen in the painting, the painting and a function for the colours the model has at some pixels."""
    folder = art(site, base)
    view = folder/'villa.mesh'
    _, _, _, _, _, focal, *eye, c, s = struct.unpack_from('<4sHH8f', (view if view.is_file() else art(site)/'villa.mesh').read_bytes())
    texture, paint = np.asarray(Image.open(folder/'live/day.avif').convert('RGB')), painted(site, base)
    model = Shown(*match_painting.read(folder/'live'), dict(focal=focal, eye=eye, cosine=c, sine=s), texture, paint, sky=True)

    def colours(y, x, some=400_000):
        found = np.zeros((len(y), 3), np.float32)
        for i in range(0, len(y), some):
            part = slice(i, i+some)
            face = model.face[y[part], x[part]]
            q, u, v = (a+gx*(x[part]+.5)+gy*(y[part]+.5) for a, gx, gy in (model.plane(face, k) for k in (3, 4, 5)))
            cell, share = model.around(u/q, v/q)
            found[part] = np.einsum('nk,nkc->nc', share, texture.reshape(-1, 3)[cell].astype(np.float32))
        return found
    return model, paint, colours


def look(site, base):
    if scenes()[site].get('collection') != 'Cities':
        return []
    model, paint, colours = compare(site, base)
    h, w = model.face.shape
    unit = (WIDTH/w)**2
    sky = (model.leaf < 0) & (model.face >= 0) & (model.tags[model.face] == layers.SKY) & model.frame
    empty = int(((model.face < 0) & (model.leaf < 0) & model.frame).sum()*unit)
    y, x = np.nonzero(sky)
    baked = np.zeros((h, w, 3), np.float32)
    baked[y, x] = colours(y, x)
    apart = np.zeros((h, w), np.float32)
    apart[y, x] = abs(paint[y, x].astype(np.float32)-baked[y, x]).max(axis=1)
    marks, n = ndimage.label(sky)
    sizes = np.bincount(marks.ravel())
    small = sizes*unit < 4000
    small[0] = False
    island = small[marks] & (apart > 40)
    wrong = np.bincount(marks[island], minlength=n+1)*unit
    largest = [i for i in np.argsort(-wrong)[:6] if wrong[i] >= 12]
    gaps = [(int(wrong[i]), cx, cy) for i, (cy, cx) in zip(largest, ndimage.center_of_mass(island, marks, largest))] if largest else []
    # At the rim of the open sky only compact spots count, away from what is painted on the card.
    marks, n = ndimage.label(~small[marks] & sky & (apart > 60), np.ones((3, 3)))
    sizes = np.bincount(marks.ravel())[1:]*unit
    largest = [i for i in np.argsort(-sizes)[:4] if sizes[i] >= 25]
    rim = [(int(sizes[i]), cx, cy) for i, (cy, cx) in zip(largest, ndimage.center_of_mass(marks > 0, marks, [i+1 for i in largest]))] if largest else []

    def told(spots):
        return ', '.join(f'{size} at {site}:{spot(cx/w, cy/h)}' for size, cx, cy in spots)
    cells = []
    for size, cx, cy in gaps[:2]+rim[:1]:
        for image in (paint, np.where(sky[..., None], baked, paint*.6).astype(np.uint8)):
            cells.append(cut(Image.fromarray(image), cx, cy, 48).resize((240, 240)))
        label(cells[-2], f'{size} px')
    words = []
    if gaps:
        words.append(f'gaps {wrong[wrong >= 12].sum():.0f} px, {told(gaps)}')
    if empty:
        words.append(f'empty {empty} px')
    if cells:
        save(grid(cells, 6), 'sheets', f'holes-{site}.jpg')
    return ['; '.join(words+([f'rim {told(rim)}'] if rim else [])+([] if words else ['ok']))]


if __name__ == '__main__':
    check(look, __doc__, at_once=2)

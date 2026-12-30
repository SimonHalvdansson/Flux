"""Tree cards that fold over or stretch between the first and the last tab, by the rule of checkFoliage in the Android tests.

    python tools/studio/leaffold.py bonn            the bake on the stage, else the published version (--app)

A card may grow to 1.6 times its size in the picture or shrink to half. A line ends in ok or gives the number of cards that
do not, and where the first of them stands in the landscape view. The packer stays between .58 and 1.5 (Patch.settle in
pack_models.py), so packing the scene again usually helps.
"""
import numpy as np

from common import check
from phone import pose, read_mesh
import model_layers as layers


def project(mesh, tab, tilt):
    _, _, focal, *eye, _, _ = mesh.camera
    (a, b, g, j), move = pose(mesh, tab, tilt)
    x, y, z = (mesh.points-eye-move).T
    forward = y*a-x*b
    near = 1/np.maximum(.05, forward*g-z*j)
    return np.stack(((x*a+y*b)*focal*near, -(forward*j+z*g)*focal*near), 1)


def area(p):
    return (p[:,1,0]-p[:,0,0])*(p[:,2,1]-p[:,0,1])-(p[:,1,1]-p[:,0,1])*(p[:,2,0]-p[:,0,0])


def folds(mesh):
    """Where the cards are that change too much, as fractions of the picture."""
    cards = mesh.index[mesh.solid:].reshape(-1, 3)
    cards = cards[mesh.kind[cards[:,0]] == layers.FOLIAGE]
    first = project(mesh, 0, (0, 0))
    before, after = area(first[cards]), area(project(mesh, 2, (-1, -1))[cards])
    big = abs(before) >= .02
    ratio = after[big]/before[big]
    return first[cards][big][(ratio < .5) | (ratio > 1.6)].mean(1)/mesh.camera[:2]+.5


def look(site, base):
    at = folds(read_mesh(site, True, base))
    return [f'{len(at)} folded, the first at wide {at[0,0]:.3f},{at[0,1]:.3f}' if len(at) else 'ok']


if __name__ == '__main__':
    check(look, __doc__)

"""Where the painted distance turns dark as it comes out from behind the houses on the last tab.

    python tools/studio/darkgap.py bonn             the bake on the stage, else the published version (--app)

The sky card carries on behind the houses, and the part that only the other tabs show can be darker than the rest. A line
ends in ok or gives the dark pixels in a view 1152 pixels wide and the share of the width they are spread over. A few
percent are the feet of trees and towers. From about 20 % on look at the last tab (lasttab.py).
"""
import numpy as np

from common import check
from phone import read_mesh, view
import model_layers as layers


def look(site, base):
    colours, _, kinds, _ = view(read_mesh(site, True, base), 'day', 1152, 2, (1, -1), layers_too=True)
    sky, light = kinds == layers.SKY, colours.astype(float) @ [.3, .6, .1]
    # Compare with the card 14 pixels higher in the same column.
    above, both = np.zeros_like(light), sky.copy()
    above[14:] = light[:-14]
    both[14:] &= sky[:-14]
    both[:14] = False
    dark = both & (light < .62*above) & (light < 100)
    share = dark.any(axis=0).mean()
    return ['ok' if share < .005 else f'{dark.sum()} px dark over {share:.0%} of the width']


if __name__ == '__main__':
    check(look, __doc__)

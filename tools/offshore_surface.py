"""Reflected sunlight on the offshore wind and oil field seas."""

import numpy as np
from PIL import Image


def pack_sun(sun, flat, atlas, extent):
    """Put the sun's reflection in the unused corner beside the sky.

    Tower reflections move with their pilings. The long streak of sunlight
    has to follow the much more distant sun, even when it passes a tower.
    """
    # The suns at -7.65 m and -8.18 m share one band in both shaders.
    # The two passes include the full width of the band, plus overscan.
    scale = sun.width / extent
    left,right = (round(sun.width*.5 + x*scale) for x in (-14.65,-.65))
    top = round(sun.height*.5 - 6*scale)
    box = (left,top,right,sun.height)
    bright = np.asarray(sun.crop(box))
    assert bright[:,:,3].max() == 255 and flat.size == sun.size
    base = np.asarray(flat.crop(box),np.float32)[:,:,:3]
    # Encode as a screen blend. This preserves saturated colours on
    # the yellow landings when their reflections cross the sun path.
    gain = np.maximum(0.,bright[:,:,:3]-base) / np.maximum(1.,255.-base)
    gain[bright[:,:,3] < 128] = 0.
    if gain.max() < .04:
        raise ValueError('Missing sunlight in reflected sea pass')
    fade = np.clip((1-np.abs(np.linspace(-1,1,right-left)))*4,0,1)
    band = Image.fromarray(np.rint(gain*fade[None,:,None]*255).astype(np.uint8))
    w,h = 600,744
    corner = atlas[-h-8:,-w-8:]
    assert not corner.any(), 'No free corner for the sun path'
    corner[4:-4,4:-4] = np.asarray(band.resize((w,h),Image.Resampling.LANCZOS))

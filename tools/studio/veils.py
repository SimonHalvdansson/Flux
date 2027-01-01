"""Is white smoke and spray as dense in the finished model as in the painting?

    python tools/studio/veils.py bonn               the bake on the stage, else the published version (--app)

The painting mixes light, the phone mixes colours, so white smoke before something darker looks too thin on the phone unless
VEILS in tools/pack_models.py gives it more weight. The line says how much thin smoke there is, how far the present
weight misses the painting in all five lights (levels of 255) and which weight would fit best. It ends in ok or in
"NOT ok": put that weight into VEILS and pack the scene again with packstage.sh. Scenes without smoke get no line. Needs
the passes and the lossless paintings of the last bake.
"""
import json

import numpy as np
from PIL import Image

from common import LIGHTS, PASSES, RENDERS, check
from phone import read_mesh, skin, view
import model_layers as layers

WEIGHTS = np.array([.5, .7, 1., 1.4, 2., 2.6, 3.3, 4., 5., 6.5])


def look(site, base):
    from pack_models import VEILS
    source = PASSES/site
    if not (source/'steam_day.png').is_file():
        return []
    mesh = read_mesh(site, False, base)
    span, rise, focal, *eye, c, s = mesh.camera
    scale = json.loads((source/'view.json').read_text())['resolution']
    alpha = np.asarray(Image.open(source/'steam_day.png').getchannel('A'))
    m, n = alpha.shape
    ys, xs = np.nonzero(alpha > 12)
    if not len(xs):
        return []
    # Take the cards of the smoke out of the model: small triangles inside its outline.
    x, d, z = (mesh.points-eye).T
    k = focal/(d*c-z*s)
    triangles = mesh.index.reshape(-1, 3)
    tx, ty = (x*k)[triangles], (-(d*s+z*c)*k)[triangles]
    area = abs((tx[:,1]-tx[:,0])*(ty[:,2]-ty[:,0])-(tx[:,2]-tx[:,0])*(ty[:,1]-ty[:,0]))
    left, top = (xs.min()-n/2)/scale-1, (ys.min()-m/2)/scale-1
    right, low = (xs.max()-n/2)/scale+1, (ys.max()-m/2)/scale+1
    card = ((tx.min(1) > left) & (tx.max(1) < right) & (ty.min(1) > top) & (ty.max(1) < low) & (area > .3)
            & (np.arange(len(triangles)) >= mesh.solid//3) & np.isin(mesh.kind[triangles[:,0]], (layers.FOLIAGE, layers.STEAM)))
    if not card.any():
        return []
    triangles = triangles.copy()
    triangles[card] = triangles[card][:,:1]
    bare = mesh._replace(index=triangles.reshape(-1))
    loss, share = np.zeros((5, len(WEIGHTS))), 0.
    for i, light in enumerate(LIGHTS):
        paint = Image.open(RENDERS/site/f'hill_{light}.png').convert('RGB')
        # Some energy scenes put the vapour in the moving foreground.
        # Comparing against the bare background rewards invisible steam.
        foreground = RENDERS/site/f'wind_{light}.png'
        if foreground.is_file():
            with Image.open(foreground) as moving:
                paint.paste(moving, mask=moving.getchannel('A'))
        ground = np.asarray(view(bare, light, 1800, texture=skin(mesh, light))).astype(np.float32)
        h, w = ground.shape[:2]
        f, g = paint.height/h, scale*rise/h
        middle = paint.width/2
        goal = np.asarray(paint.resize((w, h), Image.Resampling.LANCZOS, box=(middle-w/2*f, 0, middle+w/2*f, paint.height))).astype(np.float32)
        smoke = np.asarray(Image.open(source/f'steam_{light}.png').resize(
            (w, h), Image.Resampling.BICUBIC, box=(n/2-w/2*g, m/2-h/2*g, n/2+w/2*g, m/2+h/2*g))).astype(np.float32)
        a = smoke[..., 3]/255
        thin = (a > .08) & (a < .92)
        share = thin.sum()*(rise/h)**2
        if thin.sum() < 150:
            return []
        a, white, behind, goal = a[thin][:,None], smoke[thin][:,:3], ground[thin], goal[thin]
        miss = np.array([np.abs(behind+(q*a/(1+(q-1)*a))*(white-behind)-goal).mean(1) for q in WEIGHTS])
        # Things in front of the smoke and leaves at its edge would only blur the result.
        clear = miss.min(0) < np.quantile(miss.min(0), .8)
        loss[i] = miss[:,clear].mean(1)
    loss = loss.mean(0)
    now, best = VEILS.get(site, 1.), float(WEIGHTS[loss.argmin()])
    off = float(np.interp(np.log(now), np.log(WEIGHTS), loss))
    fine = off-loss.min() < 4 or share < .6
    return [f'{share:.1f} m2 of thin smoke, weight {now:g} misses the painting by {off:.1f} levels, {best:g} by {loss.min():.1f}, '
            +('ok' if fine else f'NOT ok: {site}={best:g} in VEILS')]


if __name__ == '__main__':
    check(look, __doc__)

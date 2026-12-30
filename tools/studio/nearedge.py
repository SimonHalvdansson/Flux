"""Stretch ground and water of a finished bake that end too soon below the picture, without baking again.

    python tools/studio/nearedge.py bonn            to 1.07 heights of the frame
    python tools/studio/nearedge.py bonn 1.1
    sh tools/studio/packstage.sh bonn               then pack it again

For a scene that edgetest.py finds bare at its lower edge. Only what lies below 1.004 is stretched, which no painting shows, in
the meshes and in the pictures of build/models/ID. Prints where the edge was and how far each mesh moved. If the bake itself
ends before that place, the ground in the script has to run on further.
"""
import json
import sys

import numpy as np
from PIL import Image

from common import PASSES, explain, shown

TALL = 48.28  # metres of the phone's frame


def main(site, reach=1.07):
    folder = PASSES/site
    if not (folder/'view.json').is_file():
        sys.exit(f'{site}: no passes in {shown(folder)}. Bake them again: python tools/scene_queue.py add {site} --surfaces')
    view = json.loads((folder/'view.json').read_text())
    eye, c, s, scale = np.array(view['eye']), view['cosine'], view['sine'], view['resolution']
    middle, focal = view['rise']*scale/2, view['focal']*scale

    def row(share):
        """Row of the bake for a height in the frame, 0 at the top and 1 at the lower edge."""
        return middle+(share-.5)*TALL*scale

    def rows(points):
        x, d, z = (points[:,:3].astype(float)-eye).T
        return middle-(d*s+z*c)*focal/np.maximum(d*c-z*s, .01)
    start, end = row(1.004), row(reach)
    if end >= 2*middle-4:
        sys.exit(f'The bake ends at {.5+middle/TALL/scale:.3f}')
    meshes = {name: np.load(folder/f'{name}.npy') for name in ('land', 'water') if (folder/f'{name}.npy').is_file()}
    edge = max(rows(points).max() for points in meshes.values())
    print(f'the edge is at {.5+(edge-middle)/TALL/scale:.4f}, wanted {reach}')
    grow = (end-start)/(edge-start)
    if grow <= 1:
        return print('nothing to do')
    for name, mesh in meshes.items():
        points = mesh[:,:3].astype(float)-eye
        y = rows(mesh)
        below = y > start
        # Keep the height above the ground, and move each point along it until it lands on its new row.
        slope = (start+(y[below]-start)*grow-middle)/focal
        x, d, z = points[below].T
        nearer = z*(slope*s-c)/(s+slope*c)
        points[below] = np.stack((x*(nearer*c-z*s)/np.maximum(d*c-z*s, .01), nearer, z), 1)
        before, mesh[:,:3] = mesh[:,1].min(), points+eye
        np.save(folder/f'{name}.npy', mesh)
        print(f'{name}: {below.sum()} corners, the nearest from {before:.2f} to {mesh[:,1].min():.2f}')
        for path in sorted(folder.glob(f'{name}_*.png')):
            old = np.asarray(Image.open(path)).astype(np.float32)
            new = old.copy()
            into = np.arange(int(start)+1, len(old))
            source = np.minimum(start+(into-start)/grow, edge-1.5)
            first = np.floor(source).astype(int)
            share = (source-first)[:,None,None]
            new[into] = old[first]*(1-share)+old[np.minimum(first+1, len(old)-1)]*share
            Image.fromarray(np.clip(np.round(new), 0, 255).astype(np.uint8)).save(path)


if __name__ == '__main__':
    explain(__doc__, 1)
    main(sys.argv[1], *map(float, sys.argv[2:3]))

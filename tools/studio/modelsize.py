"""How many triangles the phone's model of a scene will have, without baking it.

    python tools/studio/modelsize.py bonn ghent

Counts water, ground, panels and paving exactly as the bake writes them. Of the buildings about a third of the triangles
survive, plants and lights count as 16,000. The packer stops above 400,000. A line gives the total, "ok", "near the limit"
(from 330,000) or "TOO HEAVY", and the parts. Builds the scene, half a minute.
"""
from pathlib import Path
import sys
try:
    import bpy
except ImportError:
    bpy = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import build, explain

LIMIT = 400_000


def predict(site):
    return build(__file__, site, 'MODEL')[-1]


def in_blender():
    import tempfile
    from types import SimpleNamespace
    import bake_models
    site = bpy.context.scene.get('landscape') or 'alpine'
    with tempfile.TemporaryDirectory() as folder:
        view = bake_models.View(SimpleNamespace(out=Path(folder), proof=False, mesh_only=True))
        groups = bake_models.group_objects(view)
        parts = {}
        for layer in ('water', 'land', 'panels', 'paving', 'rapids'):
            surfaces = [bake_models.surface(ob, view, layer) for ob in groups.get(layer, []) if ob.data.polygons]
            if count := sum(len(surface)//3 for surface in surfaces if surface is not None):
                parts[layer] = count
        parts['buildings'] = round(sum(len(ob.data.loop_triangles) for ob in groups['architecture'])/3)
    total = 16_000+sum(parts.values())
    print('MODEL', site, 'about', total, 'TOO HEAVY' if total > LIMIT else 'near the limit' if total > 330_000 else 'ok', parts, flush=True)


if __name__ == '__main__':
    if bpy:
        in_blender()
    else:
        explain(__doc__, 1)
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(3) as pool:
            for line in pool.map(predict, sys.argv[1:]):
                print(line, flush=True)

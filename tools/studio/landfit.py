"""Is open ground named so that the baker takes it for ground?

    python tools/studio/landfit.py bonn

The names in LAND in tools/model_layers.py are ground. A longer name such as "Field • meadow" counts as a building and takes
texture away from the houses. The last line of a scene must be "LAND []". Otherwise it lists the objects to rename, and
the line after it says how the texture would be laid out then: compare its pixels per metre with the lines above.
Builds the scene, about a minute.
"""
from pathlib import Path
import sys
try:
    import bpy
except ImportError:
    bpy = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import build, explain


def in_blender():
    import re
    import tempfile
    from types import SimpleNamespace
    import bake_models
    import model_layers
    import surface_charts
    usual = model_layers.layer

    def base(ob):
        return re.sub(r'\.\d{3,}$', '', ob.name)

    def generous(site, ob):
        kind, name = usual(site, ob), base(ob)
        return 'land' if kind == 'architecture' and ' • ' in name and name.split(' • ')[0] in model_layers.LAND else kind
    for name, rule in (('as it is', usual), ('all of it as ground', generous)):
        model_layers.layer = rule
        with tempfile.TemporaryDirectory() as folder:
            view = bake_models.View(SimpleNamespace(out=Path(folder), proof=False, mesh_only=True))
            groups = bake_models.group_objects(view)
            if rule is generous:
                names = sorted({base(ob) for ob in bpy.data.objects if ob.type == 'MESH' and usual(view.site, ob) != generous(view.site, ob)})
                print('LAND', names, flush=True)
                if not names:
                    break
            faces, *_, size, _ = surface_charts.visible(groups['architecture'], view)
            print('LAND', name, len(faces), 'faces', end=': ', flush=True)
            surface_charts.layout(size, view)


if __name__ == '__main__':
    if bpy:
        in_blender()
    else:
        explain(__doc__, 1)
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(3) as pool:
            for site, lines in zip(sys.argv[1:], pool.map(lambda site: build(__file__, site, ('LAND', 'Islands')), sys.argv[1:])):
                print(site, *lines, sep='\n  ', flush=True)

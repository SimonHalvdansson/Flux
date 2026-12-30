"""Does a change to a shared module alter scenes that are drawn already?

    cp tools/backdrop.py build/studio/backdrop-old.py           before the change
    python tools/studio/fingerprint.py build/studio/backdrop-old.py bonn ghent
    python tools/studio/fingerprint.py --module city_kit build/studio/city_kit-old.py bonn

Builds each scene twice, with the old copy and with the present module, and compares every vertex, face and lamp. A line says
"identical", "DIFFERENT" with both sums, or "FAILED" if one of the two cannot be built. A different scene looks different
after its next bake, and its model can no longer be baked alone.
"""
import argparse
from pathlib import Path
import subprocess
import sys
try:
    import bpy
except ImportError:
    bpy = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, word


def build(job):
    site, module, old = job
    # Loaded twice: first to put the old module in the place of the new one, then to look at what was built.
    done = subprocess.run(['blender', '-b', '--factory-startup', '--python-exit-code', '1', '-P', __file__, '-P', 'tools/landscapes.py', '-P', __file__,
                           '--', '1150', '12', site, 'review', f'module={module}', f'old={old}'], cwd=ROOT, capture_output=True, text=True)
    lines = [line for line in done.stdout.splitlines() if line.startswith('SUM')]
    return lines[-1] if lines else 'failed: '+(done.stdout[-300:]+done.stderr[-500:]).replace('\n', ' / ')


def replace_module():
    import importlib.util

    class Old:
        @staticmethod
        def find_spec(name, path=None, target=None):
            return importlib.util.spec_from_file_location(name, word('old')) if name == word('module') else None
    if word('old'):
        sys.meta_path.insert(0, Old)


def measure():
    import hashlib
    import numpy as np
    total, corners = hashlib.sha1(), 0
    for ob in sorted(bpy.data.objects, key=lambda ob: ob.name):
        total.update(ob.name.encode()+np.round(np.array(ob.matrix_world), 5).tobytes())
        if ob.type == 'MESH':
            points, loops = np.empty(len(ob.data.vertices)*3, np.float32), np.empty(len(ob.data.loops), np.int32)
            ob.data.vertices.foreach_get('co', points)
            ob.data.loops.foreach_get('vertex_index', loops)
            total.update(np.round(points, 5).tobytes()+loops.tobytes())
            corners += len(loops)
        elif ob.type == 'LIGHT':
            total.update(repr((round(ob.data.energy, 3), tuple(round(c, 4) for c in ob.data.color))).encode())
    print('SUM', total.hexdigest()[:16], corners, 'corners')


def main():
    from concurrent.futures import ThreadPoolExecutor
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('old', type=Path, help='the module as it was')
    parser.add_argument('sites', nargs='+', metavar='ID')
    parser.add_argument('--module', default='backdrop')
    args = parser.parse_args()
    if not args.old.is_file():
        parser.error(f'{args.old} is missing')
    with ThreadPoolExecutor(3) as pool:
        sums = list(pool.map(build, [(site, args.module, old) for site in args.sites for old in (args.old.resolve(), '')]))
    for site, before, after in zip(args.sites, sums[::2], sums[1::2]):
        whole = before.startswith('SUM') and after.startswith('SUM')
        print(f'{site}: identical, {before[4:]}' if whole and before == after else
              f'{site}: {"DIFFERENT" if whole else "FAILED"}\n  {before}\n  {after}', flush=True)


if __name__ == '__main__':
    if not bpy:
        main()
    elif bpy.context.scene.get('landscape'):
        measure()
    else:
        replace_module()

"""Can the 3D model of a published city be baked alone, without its paintings?

    python tools/studio/rebuild.py bonn ghent

That needs the lossless paintings in build/mobile/ID, which only a full bake makes, and the saved scene ID.blend beside them, which
tidy.py may have removed. Builds the scene from the script again, about a minute each, renders nothing, and compares the relief of the picture with the one in the app. "yes" keeps the saved
scene: queue it with tools/scene_queue.py add ID --surfaces. "no" means that the script or a shared module has changed since,
so only a full bake keeps painting and model together. The queue does the same by itself when the turn of a scene comes; this
tells beforehand.
"""
import sys

from common import RENDERS, art, explain, shown
import scene_queue


def main(site):
    if not (RENDERS/site/'hill_day.png').is_file():
        return 'no, the lossless paintings are missing, it needs a full bake'
    saved = RENDERS/site/f'{site}.blend'
    if saved.is_file():
        return f'yes, {shown(saved)} is there'
    scene_queue.LOGS.mkdir(parents=True, exist_ok=True)
    if scene_queue.restore(site, art(site)):
        return 'yes, the saved scene is back'
    return f'no, it needs a full bake ({shown(scene_queue.LOGS)}/{site}-restore.log)'


if __name__ == '__main__':
    explain(__doc__, 1)
    for site in sys.argv[1:]:
        print(f'{site}: {main(site)}', flush=True)

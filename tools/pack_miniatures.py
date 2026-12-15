"""Encode the Blender output for Flux. Run with Python and Pillow after render_miniatures.py."""
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[1]
directory = root / 'app' / 'src' / 'main' / 'res' / 'drawable-nodpi'
for name in ('oven', 'washer', 'car'):
    with Image.open(root / 'build' / 'miniatures' / f'{name}.png') as render:
        render.thumbnail((192, 192), Image.Resampling.LANCZOS)
        render.save(directory / f'planner_{name}.webp', quality=92, method=6)


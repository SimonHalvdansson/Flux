"""Where points of a scene land on the phone.

    python tools/studio/spot.py bonn 3.2,14.5,4.1 -6,80,12

A point is x, d, z in metres: to the right, away from the camera, up. where.py finds the top of an object. Prints the
fractions from the left and from the top for a tall and for a wider phone, on the first tab. A point for the framing test has
to be ok on both, which is .03 to .97 across and .323 to .607 down. Builds the scene once, a few seconds.
"""
import sys

from common import PREVIEWS, explain, run
from preview_scene import phone


def main(site, points):
    done = run('tools/preview_scene.py', site, '--check')
    log = PREVIEWS/f'{site}.log'
    line = next((line for line in log.read_text(errors='replace').splitlines() if line.startswith('CAMERA')), None) if log.is_file() else None
    if done.returncode or not line:
        sys.exit(done.stdout[-1500:]+done.stderr[-1500:])
    focal, *eye, cosine, sine, bias = map(float, line.split()[1:])
    for point in points:
        for aspect in (810/1818, 720/1280):
            u, v = phone(aspect, bias, focal, eye, cosine, sine)(*map(float, point.split(',')))
            print(f'{point} on {aspect:.2f}: {u:.3f}, {v:.3f}', 'ok' if .03 <= u <= .97 and .323 <= v <= .607 else 'OUTSIDE')


if __name__ == '__main__':
    explain(__doc__, 2)
    main(sys.argv[1], sys.argv[2:])

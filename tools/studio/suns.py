"""Where the low sun of several scenes stands on the phone.

    python tools/studio/suns.py bonn ghent delft

Runs preview_scene.py --check, three scenes at once, and prints its SUN lines on one line per scene: the evening, then dawn.
"HIDDEN" stands behind something, "BEHIND THE CARDS" behind the price and the time. If there is a free place, the line ends
in the values of sun_x and sun_z to try: in the draft, or with skyrow.py for a scene in the app. Verdicts of the same check
that are not ok follow below.
"""
from concurrent.futures import ThreadPoolExecutor
import re
import sys

from common import explain, run

VERDICTS = r'(LANDMARK|DEPTH|CARD|COVER|SMOKE|WATER|Error|Traceback)'


def look(site):
    done = run('tools/preview_scene.py', site, '--check')
    lines = [line.strip() for line in (done.stdout+done.stderr).splitlines()]
    return ([line[4:] for line in lines if line.startswith('SUN')],
            [line[:160] for line in lines if re.match(VERDICTS, line) and not re.search(r'\bok\b', line)])


if __name__ == '__main__':
    explain(__doc__, 1)
    with ThreadPoolExecutor(3) as pool:
        for site, (suns, bad) in zip(sys.argv[1:], pool.map(look, sys.argv[1:])):
            print(f'{site}:', ' | '.join(suns), *(f'\n    {line}' for line in bad), flush=True)

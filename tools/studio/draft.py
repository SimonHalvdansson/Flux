"""Starts the drafts of new cities.

    python tools/studio/draft.py <<'END'
    bonn|Bonn|Minster above the Rhine|-8.5|1
    END

One line per city: ID, name, description, sun_x, and 1 if the picture has water. sun_x is where the evening sun stands: left
(negative) or, if the camera looks between 90 and 270 degrees, right. Writes viewer/drafts/ID.json with the usual framing and
a sky that is a variation of the usual one, and prints the seed of its clouds. All values are only a start. An existing draft
is left alone.
"""
import json
from random import Random
import re
import sys

from common import ROOT, explain
from scene_cache import DRAFTS, drafts


def draft(line, seed):
    site, name, text, sun, water = line.split('|')
    random = Random(seed)

    def tone(*ranges):
        return ''.join(f'{random.randint(a, b):02x}' for a, b in ranges)
    return site, dict(
        catalog=dict(id=site, name=name, description=text, collection='Cities', portraitBias=-.18, landscapeBias=.118,
                     landscapeShift=-.044, perspectiveDistance=190, **({'water': True} if water == '1' else {})),
        sky=dict(seed=seed, sun_z=round(random.uniform(11.3, 13.), 3), sun_x=float(sun),
                 tint=tone((126, 136), (164, 174), (212, 222)),
                 evening=[tone((108, 138), (160, 176), (222, 243)), tone((255, 255), (182, 199), (130, 146)),
                          tone((250, 255), (136, 154), (106, 136)), random.randint(17, 21), round(random.uniform(.6, .75), 3)],
                 night=[tone((14, 26), (44, 54), (92, 108)), tone((75, 86), (80, 94), (128, 142)), tone((152, 168), (102, 116), (114, 126))],
                 depth=1.44))


def main():
    seeds = [int(seed) for seed in re.findall(r'Sky\((\d+),', (ROOT/'tools/city_skies.py').read_text())]
    seed = max([*seeds, *(draft['sky']['seed'] for draft in drafts().values())])
    for line in filter(None, map(str.strip, sys.stdin)):
        site, values = draft(line, seed+4)
        path = DRAFTS/f'{site}.json'
        if path.exists():
            print(site, 'exists')
            continue
        seed += 4
        path.write_text(json.dumps(values, indent=1, ensure_ascii=False)+'\n')
        print(site, seed)


if __name__ == '__main__':
    explain(__doc__)
    if sys.stdin.isatty():
        sys.exit(__doc__)
    main()

"""Sort the bake queue so that what shows the most comes first.

    python tools/studio/mix.py          new cities first, then redrawn scenes
    python tools/studio/mix.py 3        three redrawn scenes behind every new city
    python tools/studio/mix.py --dry    only show the order

Models that repair a painting on the stage always go to the front, because the painting waits for them. Models that are only
lit again go to the end, they change the least. Within each kind the order stays. Prints the new order: * is a new
city, + a model alone.
"""
import argparse

from common import STAGE, art, same
from scene_cache import drafts
import scene_queue


def order(data, each_new=0):
    new = set(drafts())
    lit = [site for site in data['pending'] if site in data['surfaces']]
    repairs = [site for site in lit if (art(site, STAGE)/'day.avif').is_file() and not same(art(site, STAGE)/'day.avif', art(site)/'day.avif')]
    fresh = [site for site in data['pending'] if site not in lit and site in new]
    again = [site for site in data['pending'] if site not in lit and site not in new]
    mixed = []
    while each_new and fresh and again:
        mixed += [fresh.pop(0), *again[:each_new]]
        again = again[each_new:]
    return repairs+mixed+fresh+again+[site for site in lit if site not in repairs]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('each_new', nargs='?', type=int, default=0, metavar='N')
    parser.add_argument('--dry', action='store_true')
    args = parser.parse_args()
    with scene_queue.state(write=not args.dry) as data:
        data['pending'] = order(data, args.each_new)
    new = set(drafts())
    print(len(data['pending']), *(site+('+' if site in data['surfaces'] else '*' if site in new else '') for site in data['pending']))

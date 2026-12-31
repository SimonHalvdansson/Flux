"""Put a finished drawing into the bake queue and mark it ready on the status page.

    python tools/studio/enqueue.py bonn "New bridge and a market"
    python tools/studio/enqueue.py bonn "New city" --after ghent

The scene gets a full bake, paintings and model. A new city goes behind the other new ones, a scene from the app behind them
too, unless --after names a scene that waits already. Prints the order of the queue. mix.py sorts it by its usual rule. For
a bake of the model alone use tools/scene_queue.py add ID --surfaces.
"""
import argparse

from common import scenes
from scene_cache import drafts
import scene_queue


def enqueue(site, text, after=None):
    new = set(drafts())
    with scene_queue.state() as data:
        waiting = [other for other in data['pending'] if other != site]
        if after in waiting:
            at = waiting.index(after)+1
        else:
            at = max((i+1 for i, other in enumerate(waiting) if other in new), default=min(1, len(waiting)))
        data['pending'] = [*waiting[:at], site, *waiting[at:]]
        data['surfaces'] = [other for other in data['surfaces'] if other != site]
    scene_queue.note('ready', [site], text)
    return data['pending']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('site', metavar='ID')
    parser.add_argument('text', help='what the status page says about it')
    parser.add_argument('--after', metavar='ID')
    args = parser.parse_args()
    if args.site not in scenes():
        parser.error(f'unknown scene {args.site}')
    print(*enqueue(args.site, args.text, args.after))
    scene_queue.unattended()

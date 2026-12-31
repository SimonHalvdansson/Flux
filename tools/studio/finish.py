"""Check finished drawings and put the good ones into the bake queue.

    python tools/studio/finish.py bonn [ID ...]
    python tools/studio/finish.py bonn --text "New bridge and a market"

Runs review.py first. If all is ok, the scene goes into the queue behind the other new cities, is marked ready on the
status page with the text, and the queue is sorted (mix.py). Look at sheets/check-ID.jpg before its bake begins:
tools/scene_queue.py remove ID takes the scene out again.
"""
import argparse
import sys

from enqueue import enqueue
from mix import order
from review import review
from scene_cache import drafts
import scene_queue


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sites', nargs='+', metavar='ID')
    parser.add_argument('--text')
    args = parser.parse_args()
    good = True
    for site in args.sites:
        text, fine = review(site)
        print(text, flush=True)
        good &= fine
        if fine:
            enqueue(site, args.text or ('New city' if site in drafts() else 'Redrawn')+', waiting for its bake')
            with scene_queue.state() as data:
                data['pending'] = order(data)
            print('queued:', *data['pending'], flush=True)
            scene_queue.unattended()
    sys.exit(not good)


if __name__ == '__main__':
    main()

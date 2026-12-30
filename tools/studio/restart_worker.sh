#!/bin/sh
# Restart the worker of the bake queue between two bakes, so that it picks up a change in tools/scene_queue.py.
#
#     python tools/scene_queue.py pause
#     sh tools/studio/restart_worker.sh
#     python tools/scene_queue.py resume
#
# Waits until the running bake is finished and packed, which can take a quarter of an hour, stops the old worker and starts a
# new one in the background. Its output goes on in build/queue/worker.log. Prints the numbers of both processes. The packers
# start afresh for every scene anyway, so a change in them needs no restart.
case $1 in -h|--help) sed -n '2,/^[^#]/s/^# \{0,1\}//p' "$0"; exit ;; esac
cd "$(dirname "$0")/../.." || exit 1
ask() { python -c "import sys; sys.path.insert(0, 'tools/studio'); from common import queue; data = queue(); $1"; }
ask "sys.exit(not data['paused'])" || { echo 'Pause the queue first: python tools/scene_queue.py pause'; exit 1; }
old=$(ask "print(data['worker'] or '')")
until ask "sys.exit(bool(data['running'] or data['encoding']))"; do sleep 3; done
if [ -n "$old" ] && ps -o command= -p "$old" | grep -q 'scene_queue.py run'; then kill "$old"; sleep 2; fi
nohup python -u tools/scene_queue.py run >> build/queue/worker.log 2>&1 &
sleep 2
echo "worker $old -> $(ask "print(data['worker'])") at $(date +%H:%M:%S)"

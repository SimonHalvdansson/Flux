#!/bin/sh
# Pack the 3D model of a finished bake again with the present packer. The bake stays as it is, about a minute a scene.
#
#     sh tools/studio/packstage.sh bonn ghent
#
# For a change in tools/pack_models.py (VEILS, TWO_LEVELS and so on), after nearedge.py and after bake_models.py --only behind.
# Needs the passes in build/models/ID, which tidy.py removes once a scene is published. The result goes to the stage; a scene
# that is not there is copied from the app first. Prints a line per scene: the scale of the texture, the triangles and what
# the packer recovered. The whole output is in build/studio/reports/ID-pack.txt. Then look at it with accept.py.
case ${1:---help} in -h|--help) sed -n '2,/^[^#]/s/^# \{0,1\}//p' "$0"; exit ;; esac
cd "$(dirname "$0")/../.." || exit 1
mkdir -p build/studio/reports
failed=0
for site in "$@"; do
  staged=build/iteration/stage/app/src/main/assets/hillside/$site
  log=build/studio/reports/$site-pack.txt
  if [ ! -f "build/models/$site/view.json" ]; then
    echo "$site: FAILED, no passes in build/models/$site. Bake them again: python tools/scene_queue.py add $site --surfaces"
    failed=1
    continue
  fi
  if [ ! -d "$staged" ]; then
    source=$(python tools/scene_paths.py "$site")
    # The files of alpine lie beside the folders of the others.
    if [ "$site" = alpine ] || [ ! -d "$source" ]; then
      echo "$site: FAILED, neither on the stage nor a published scene with a folder of its own"
      failed=1
      continue
    fi
    mkdir -p "$(dirname "$staged")"
    cp -R "$source" "$staged"
  fi
  if python tools/pack_models.py "$site" --destination build/iteration/stage > "$log" 2>&1; then
    echo "$site: $(grep -h 'scale' "$log" | sed 's/Counter.*//') $(grep -h 'opaque\|recovered' "$log" | tr '\n' ' ')"
  else
    echo "$site: FAILED, $(tail -1 "$log")"
    failed=1
  fi
done
exit $failed

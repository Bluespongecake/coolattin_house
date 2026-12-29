#!/bin/zsh
# Rebuild the whole model from the floorplan PDFs into the model/ folder. Usage: source/build.sh
# Heavy intermediates live outside iCloud, in ~/Library/Caches/coollattin-build. First run downloads its tools.
setopt err_exit pipe_fail null_glob
export HERE="${0:A:h}" ; MODEL="${HERE:h}"; export PLANS="${MODEL:h}/floorplans"
W=~/Library/Caches/coollattin-build; BL=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p $W/work $W/out/comparisons $W/log $W/ren $W/viewer $W/npm
for d in work tex geo cmp; do rsync -a "$HERE/$d/" $W/$d/; done; rsync -a "$MODEL/viewer/" $W/viewer/
cp "$HERE/package.json" "$HERE/package-lock.json" $W/npm/; cd $W
[[ -x venv/bin/python ]] || uv venv -q --python 3.12 venv
VIRTUAL_ENV=$W/venv uv pip install -q -r "$HERE/requirements.txt"
[[ -d npm/node_modules/three ]] || (cd npm && npm ci --silent)
py=$W/venv/bin/python
run() { local n=$1; shift; echo "  $n"; "$@" > log/$n.log 2>&1 || { echo "FAILED: $n"; tail -15 log/$n.log; return 1; } }
blend() { run $1 $BL -b --python-exit-code 1 -P work/$1.py }
all() { local p; for p in $@; do wait $p; done }   # stop if any parallel step failed
echo "Plans"
P=(); for i in 1 2 3; do run extract$i $py work/extract.py $i & P+=($!); done; all $P
P=(); for i in 1 2 3; do run plan$i $py work/plan.py $i & P+=($!); done; run mktex $py work/mktex.py & P+=($!); all $P
echo "Model";      run model $py work/model.py; run land $py work/land.py
run pnp $py work/pnp.py; run data $py work/data.py; cp out/{land.json,ground.jpg,mask.png,mask2.png} viewer/assets/
echo "Geometry and light"; P=(); run step $py work/step.py & P+=($!)
(blend build && blend bake && blend pack) & P+=($!); all $P
grep -q "invalid 0" log/step.log || { echo "FAILED: STEP has invalid solids"; exit 1; }
echo "Viewer";     cd npm
npx gltf-transform optimize ../out/house_raw.glb ../viewer/assets/house.glb --compress meshopt --texture-compress webp --texture-size 1024 --join false --flatten false --instance false --palette false --simplify false --prune-attributes false > ../log/gltf.log 2>&1
NODE_PATH=$PWD/node_modules npx esbuild ../viewer/src/main.js --bundle --minify --format=iife --outfile=../viewer/app.min.js --log-level=error; cd ..
H="document.getElementById('photo').style.visibility='hidden';"
P=(); run shots1 node work/shot.mjs "$H app.startCmp('SOUTH')" c_SOUTH "app.startCmp('EAST')" c_EAST "app.startCmp('NORTH')" c_NORTH & P+=($!)
run shots2 node work/shot.mjs "$H app.startCmp('WEST')" c_WEST "app.startCmp('V42')" c_V42 "app.startCmp('V62')" c_V62 & P+=($!); all $P
run cmp $py work/cmp.py
echo "Copying into $MODEL"
cp out/Coollattin.blend out/Coollattin.step out/room_schedule.csv "$MODEL/"; cp out/comparisons/*.jpg "$MODEL/comparisons/"; rsync -a viewer/ "$MODEL/viewer/"
grep solids log/step.log; tail -1 log/data.log; echo "Done"

#!/bin/zsh
# model -> Blender build -> bake -> pack -> viewer -> checker. SPP=768 for the final build
cd ${0:A:h}/..; export SPP=${SPP:-128}; B=/Applications/Blender.app/Contents/MacOS/Blender; mkdir -p log out tex
for t in joinery:j_mirror library:j_lib_W wash:j_wash; do [ -f tex/${t#*:}_diff.jpg ] || venv/bin/python work/mktex_${t%:*}.py > log/mktex_${t%:*}.log 2>&1 || echo "no source photographs: ${t%:*} tiles that need them are left out, build.py puts plain colour"; done
venv/bin/python work/model.py > log/model.log 2>&1 || { tail -5 log/model.log; exit 1; }
venv/bin/python work/land.py > log/land.log 2>&1 && cp out/{land.json,ground.jpg,mask.png,mask2.png} viewer/assets/ || { echo FAILED land; tail -5 log/land.log; exit 1; }   # the ground follows the model's floors
# positions in 16 bits (.4 mm): at the usual 14 a whole floor's mesh moved by 1.5 mm, and thin plates on a face flickered through it
for n in build bake pack; do $B -b --python-exit-code 1 -P work/$n.py > log/$n.log 2>&1 || { echo FAILED $n; grep -A14 Traceback log/$n.log; exit 1; }; done
(cd npm && { npx gltf-transform optimize ../out/house_raw.glb ../out/house_opt.glb --compress false --texture-compress webp --texture-size 1024 --join false --flatten false --instance false --palette false --simplify false --prune-attributes false && npx gltf-transform meshopt ../out/house_opt.glb ../viewer/assets/house.glb --quantize-position 16; } > ../log/gltf.log 2>&1 || { echo FAILED gltf; tail -5 ../log/gltf.log; exit 1; }; NODE_PATH=$PWD/node_modules npx esbuild ../viewer/src/main.js --bundle --minify --format=iife --outfile=../viewer/app.min.js --log-level=error) || exit 1
venv/bin/python work/estate.py > log/estate.log 2>&1 || { echo FAILED estate; tail -5 log/estate.log; exit 1; }   # river, roads, front gate, title lines
venv/bin/python work/data.py | tail -1; venv/bin/python work/unsure.py; ls -la viewer/assets/house.glb | awk '{print $5/1e6" MB"}'

#!/bin/sh
# bundle scenes.js -> work/fx/web/b.js (opentype from npm instead of the CDN)
cd "$(dirname "$0")/../../work/fx/web" || exit 1
sed -i "s#https://cdn.jsdelivr.net/npm/opentype.js@1.3.4/+esm#opentype.js#" node_modules/three/examples/jsm/loaders/TTFLoader.js
NODE_PATH=$PWD/node_modules node_modules/.bin/esbuild ../../../scripts/fx/scenes.js --bundle --format=esm --outfile=b.js --log-level=error

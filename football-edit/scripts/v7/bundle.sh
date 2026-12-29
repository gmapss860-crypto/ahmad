#!/bin/sh
cd "$(dirname "$0")/../../work/fx/web" || exit 1
NODE_PATH=$PWD/node_modules node_modules/.bin/esbuild ../../../scripts/v7/fx.js --bundle --format=esm --outfile=b7.js --log-level=error

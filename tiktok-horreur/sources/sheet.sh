#!/bin/bash
# sheet.sh out.png a b pas [cols] [largeur] : planche-contact depuis la page
cd "$(dirname "$0")/.."; rm -rf prev/$$; L=$(seq -s, $2 $4 $3); timeout 200 node src/render.js prev/$$ "$L" && ffmpeg -v error -y -pattern_type glob -i "prev/$$/*.jpg" -vf "scale=${6:-300}:-1,tile=${5:-7}x3" -frames:v 1 $1

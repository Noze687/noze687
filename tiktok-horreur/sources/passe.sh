#!/bin/bash
# passe.sh N : passe complète sur final.mp4
cd "$(dirname "$0")/.."; sha256sum final.mp4 > passe$1.log; ./venv/bin/python src/check.py >> passe$1.log 2>&1
./venv/bin/python -W ignore src/asr.py final.mp4 passe$1.json >> passe$1.log 2>&1; ./venv/bin/python src/verdict.py passe$1.json asr_s.json >> passe$1.log 2>&1
rm -rf pl$1; mkdir pl$1; ffmpeg -v error -y ${2:+-ss $2} -i final.mp4 -vf "fps=1:start_time=0:round=near,scale=285:-1,tile=7x4" pl$1/%d.png; touch fin$1

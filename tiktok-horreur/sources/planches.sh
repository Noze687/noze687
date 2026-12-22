#!/bin/bash
# planches-contact de final.mp4 : 1 image/s, 28 par planche (codes temps = n° de seconde)
rm -rf pl; mkdir pl; ffmpeg -v error -y -i final.mp4 -vf "fps=1:start_time=0:round=near,scale=285:-1,drawtext=text='%{n}':x=6:y=6:fontsize=22:fontcolor=yellow,tile=7x4" pl/%d.png; ls pl

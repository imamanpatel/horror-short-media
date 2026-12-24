#!/bin/bash
F=/home/claude/b3d/frames3; R=/home/claude/horror-short-media; cd $R
push(){ git add -A tools series/voicenote3 renders covers; git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "$1" && git push -q origin HEAD; }
push "Voice Note Part 3: script, voices, 3D shots code"
while pgrep -f render3d.py >/dev/null; do sleep 60; done
HS_SAVED=1 HS_SCORE_VOL=0 python3 tools/voicenote3_3d.py $F /tmp/vn3_3d.mp4 > /tmp/asm3.log 2>&1 && cp /tmp/vn3_3d.mp4 renders/voicenote_p3_3d.mp4 && HS_SAVED=1 python3 tools/voicenote3_3d.py $F --cover covers/voicenote_p3_3d.jpg >> /tmp/asm3.log 2>&1
push "Voice Note Part 3 in 3D: reel and cover"; echo FINISHED >> /tmp/asm3.log

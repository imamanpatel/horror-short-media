#!/bin/bash
# Back up finished shots while the render runs, then assemble the reel and push it. Resume later: unpack series/voicenote2/shots3d/*.tar into a frames dir and rerun render3d.py on it.
F=/home/claude/b3d/frames; R=/home/claude/horror-short-media; B=$R/series/voicenote2/shots3d; mkdir -p $B; cd $R
push(){ git add -A tools series/voicenote2 renders covers PLAYBOOK.md; git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "$1" && git push -q origin HEAD; }
save(){ for d in $F/*; do n=$(basename $d); [ -f $B/$n.tar ] && continue; if [ "$1" = all ] || grep -q "DONE $n " /home/claude/b3d/log*.txt; then mkdir -p /tmp/bk/$n; python3 - $d /tmp/bk/$n <<'P'
import cv2,sys,os,shutil
for f in os.listdir(sys.argv[1]):
    p=sys.argv[1]+'/'+f
    if f.endswith('.png') : cv2.imwrite(sys.argv[2]+'/'+f[:-4]+'.jpg',cv2.imread(p),[1,95])
    else: shutil.copy(p,sys.argv[2])
P
tar cf $B/$n.tar -C /tmp/bk $n; fi; done; }
while pgrep -f render3d.py >/dev/null; do save; push "Voice Note P2 3D: rendered shots so far"; sleep 200; done
save; HS_SAVED=1 HS_SCORE_VOL=0 python3 tools/voicenote2_3d.py $F /tmp/vn2_3d.mp4 > /tmp/asm.log 2>&1 && cp /tmp/vn2_3d.mp4 renders/voicenote_p2_3d.mp4 && HS_SAVED=1 python3 tools/voicenote2_3d.py $F --cover covers/voicenote_p2_3d.jpg
python3 tools/voicenote2_3d.py $F --stills /tmp/final.jpg 13.2 15.7 16.9 19 21.5 26 28.9 32.5 34.6 37.4 38.7 41 45 46.9 47.3 47.7 50 54 >> /tmp/asm.log 2>&1
push "Voice Note Part 2 in 3D: reel and cover"; echo FINISHED >> /tmp/asm.log

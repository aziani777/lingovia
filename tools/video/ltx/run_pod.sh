cd /workspace/in && tar xf au.tar && for f in au/*.mp3; do k=$(basename $f .mp3); ffmpeg -y -loglevel error -i $f -ac 2 -ar 48000 ${k}_long.wav; done; ls *_long.wav | wc -l
while ! grep -aq INSTALL_DONE /workspace/install.log; do sleep 5; done
cd /workspace/LTX-2; . .venv/bin/activate
S2=0.909375,0.421875,0.0 MODE=defer COMPILE=1 VAR=loop SUF=_long python /workspace/make_clips.py > /workspace/make.log 2>&1
python /workspace/cut.py > /workspace/cut.log 2>&1
cd /workspace/cut && tar cf /workspace/cut.tar . && echo ALL_DONE > /workspace/all.done

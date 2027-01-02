cd /workspace/in && tar xf au.tar && python3 - <<'P'
import json,subprocess
CL=json.load(open('/workspace/in/clips.json'))
for k,c in CL.items():
    t=c['frames']/25; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'/workspace/in/au/{k}.mp3','-af',f'apad=whole_dur={t}','-t',str(t),'-ac','2','-ar','48000',f'/workspace/in/{k}_long.wav'],check=True)
P
while ! grep -aq INSTALL_DONE /workspace/install.log; do sleep 5; done
cd /workspace/LTX-2; . .venv/bin/activate; uv pip install -q opencv-python-headless numpy > /dev/null 2>&1
export S2=0.909375,0.421875,0.0 SUF=_long VAR=guide A2V=3 MODE=__MODE__ __EXTRA__
ONLY=/workspace/in/list.json python /workspace/make_clips.py > /workspace/make.log 2>&1
python /workspace/cutqc2.py /workspace/in/list.json > /workspace/qc2.log 2>&1
for T in "7 0.7" "123 0.4"; do set -- $T
  [ "$(cat /workspace/in/bad.json)" = "[]" ] && break
  cp /workspace/in/bad.json /workspace/in/fix_$1.json
  SEED=$1 GS=$2 ONLY=/workspace/in/fix_$1.json python /workspace/make_clips.py > /workspace/fix_$1.log 2>&1
  python /workspace/cutqc2.py /workspace/in/fix_$1.json >> /workspace/qc2.log 2>&1
done
cd /workspace/cut && tar cf /workspace/cut.tar . && echo ALL_DONE > /workspace/all.done

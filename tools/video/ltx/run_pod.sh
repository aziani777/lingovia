cd /workspace/in && tar xf au.tar && python3 - <<'P'
import json,subprocess
for k in json.load(open('/workspace/in/list.json')): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'/workspace/in/au/{k}.mp3','-ac','2','-ar','48000',f'/workspace/in/{k}_long.wav'],check=True)
P
while ! grep -aq INSTALL_DONE /workspace/install.log; do sleep 5; done
cd /workspace/LTX-2; . .venv/bin/activate; uv pip install -q opencv-python-headless numpy > /dev/null 2>&1
export S2=0.909375,0.421875,0.0 VAR=loop SUF=_long MODE=__MODE__ __EXTRA__
ONLY=/workspace/in/list.json python /workspace/make_clips.py > /workspace/make.log 2>&1
python /workspace/cutqc.py /workspace/in/list.json > /workspace/qc2.log 2>&1
for F in 121 145; do
  [ "$(cat /workspace/in/bad.json)" = "[]" ] && break
  cp /workspace/in/bad.json /workspace/in/fix_$F.json
  python3 - $F <<'P'
import json,subprocess,sys
F=int(sys.argv[1]); CL=json.load(open('/workspace/in/clips.json'))
for k in json.load(open(f'/workspace/in/fix_{F}.json')):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'/workspace/in/au/{k}.mp3','-af',f'apad=whole_dur={F/25}','-t',str(F/25),'-ac','2','-ar','48000',f'/workspace/in/{k}_long.wav'],check=True)
    CL[k]['frames']=CL[k]['frames_long']=F
json.dump(CL,open('/workspace/in/clips.json','w'))
P
  SEED=$F ONLY=/workspace/in/fix_$F.json python /workspace/make_clips.py > /workspace/fix_$F.log 2>&1
  python /workspace/cutqc.py /workspace/in/fix_$F.json >> /workspace/qc2.log 2>&1
done
cd /workspace/cut && tar cf /workspace/cut.tar . && echo ALL_DONE > /workspace/all.done

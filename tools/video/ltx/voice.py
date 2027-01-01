import json,base64,subprocess,math,re,os,time
from concurrent.futures import ThreadPoolExecutor
M=json.load(open('manifest.json')); C=M['clips']; os.makedirs('au',exist_ok=True)
def tts(i):
    out=f'au/{i}.raw.mp3'
    if not os.path.exists(out):
        body=json.dumps({'text':C[i]['say'],'voiceId':'swift-mint-5103__youssef_fr_clone_lingovia','modelId':'inworld-tts-2','audioConfig':{'audioEncoding':'MP3','speakingRate':0.99}})
        for t in range(5):
            r=subprocess.run(['curl','-s','-m','90','https://api.inworld.ai/tts/v1/voice','-H','Authorization: Basic x','-H','Content-Type: application/json','-d',body],capture_output=True)
            try: a=json.loads(r.stdout).get('audioContent')
            except Exception: a=None
            if a: open(out,'wb').write(base64.b64decode(a)); break
            time.sleep(2*(t+1))
        else: return i,None
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',out],capture_output=True,text=True).stdout)
    sd=subprocess.run(['ffmpeg','-i',out,'-af','silencedetect=n=-38dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([0-9.]+)',sd)]; en=[float(x) for x in re.findall(r'silence_end: ([0-9.]+)',sd)]
    a=en[0] if st and st[0]<0.05 and en else 0.0; b=st[-1] if st and (len(en)<len(st) or en[-1]>=d-0.05) and st[-1]>a else d
    sp=b-a; fr=max(97,math.ceil(((0.5+sp+1.0)*25-1)/8)*8+1); tot=fr/25
    subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',f'{a:.3f}','-t',f'{sp:.3f}','-i',out,'-af',f'adelay=500:all=1,apad=whole_dur={tot}','-t',str(tot),'-ac','1','-ar','48000','-b:a','64k',f'au/{i}.mp3'],check=True)
    return i,{'frames_long':fr,'frames':fr,'speech':round(sp,2)}
with ThreadPoolExecutor(6) as ex: res=list(ex.map(tts,list(C)))
bad=[i for i,r in res if r is None]; CL={i:r for i,r in res if r}
json.dump(CL,open('clips.json','w')); print('ok',len(CL),'rates',bad[:5]); print('parole totale %.1f min | video a calculer %.1f min | clips de plus de 97 images: %d'%(sum(c['speech'] for c in CL.values())/60,sum(c['frames'] for c in CL.values())/25/60,sum(c['frames']>97 for c in CL.values())))

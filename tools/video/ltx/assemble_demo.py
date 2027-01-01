import subprocess,numpy as np,json,wave
from PIL import Image,ImageDraw,ImageFont
CL=json.load(open('clips.json')); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22); XF=3; SR=48000
def vid(f):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,768,576,3)
def aud(f):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(raw,np.int16).astype(np.float32)
V={k:vid(f'fin/f_{k}.mp4') for k in CL}; A={k:aud(f'fin/f_{k}.mp4') for k in CL}
REST=V['n_t1'][0]   # the pauses use the model's own first frame, so the colours match the clips exactly
def band(txt,col):
    im=Image.new('RGB',(576,46),(0,0,0)); d=ImageDraw.Draw(im); w=d.textlength(txt,font=F); d.text(((576-w)/2,11),txt,fill=col,font=F); return np.asarray(im)
def seq(T):
    return ['n_in',('p',0.4),'n_t1',f'{T}_1','n_go',('p',1.6),'n_ok','n_t2',f'{T}_2','n_go',('p',1.6),'n_ok','n_t3',f'{T}_3',('p',0.5),'n_t4',f'{T}_4',('p',0.7),'n_quiz','n_q1',('p',1.8),f'{T}_2','n_ok','n_q2',('p',1.8),f'{T}_4','n_ok',('p',0.4),'n_scene',('p',0.3),f'{T}_5',('p',1.0)]
for T,name in (('en','anglais'),('es','espagnol')):
    frames=[]; audio=[]
    for x in seq(T):
        if isinstance(x,tuple): n=int(x[1]*25); fr=np.repeat(REST[None],n,0); au=np.zeros(int(n/25*SR),np.float32); b=band('PAUSE (eleve)',(255,230,0))
        else:
            st,en=CL[x]['cut']; fr=V[x][st:en+1]; au=A[x][int(st/25*SR):int((en+1)/25*SR)]; au=np.pad(au,(0,max(0,int(len(fr)/25*SR)-len(au))))[:int(len(fr)/25*SR)]
            b=band('FRANCAIS  clip partage',(255,255,255)) if x.startswith('n_') else band(name.upper()+'  clip de la langue apprise',(124,252,154))
        fr=fr.copy(); fr[:,:46]=(fr[:,:46]*0.35+b*1.0).clip(0,255).astype(np.uint8)
        if frames:   # 3-frame dissolve at each junction, taken from the silent edges, so there is no pop
            prev=frames[-1]
            for i in range(XF):
                w=(i+1)/(XF+1); prev[len(prev)-XF+i]=(prev[len(prev)-XF+i]*(1-w)+fr[i]*w).astype(np.uint8)
            fr=fr[XF:]; au=au[int(XF/25*SR):]
        frames.append(fr); audio.append(au)
    Vv=np.concatenate(frames); Aa=np.concatenate(audio)
    w=wave.open('tmp.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(Aa.clip(-32768,32767).astype(np.int16).tobytes()); w.close()
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','576x768','-r','25','-i','-','-i','tmp.wav','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-shortest',f'../resultats/demo_youssef_v2_francais_vers_{name}.mp4'],stdin=subprocess.PIPE)
    p.stdin.write(Vv.tobytes()); p.stdin.close(); p.wait(); print(name,len(Vv)/25,'s')

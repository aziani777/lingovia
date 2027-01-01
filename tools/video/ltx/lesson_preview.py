import subprocess,numpy as np,json,wave,sys
from PIL import Image,ImageDraw,ImageFont
M=json.load(open('manifest.json')); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20); XF=3; SR=48000
th=int(sys.argv[1]); li=int(sys.argv[2]); out=sys.argv[3]
sc=json.load(open(f'th{th}/script.json')); L=sc['lessons'][li]; ids=M['themes'][str(th)]
def vid(k):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f'cut/{k}.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,768,576,3)
def aud(k):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f'cut/{k}.mp4','-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(raw,np.int16).astype(np.float32)
def band(txt,col):
    im=Image.new('RGB',(576,44),(0,0,0)); d=ImageDraw.Draw(im); w=d.textlength(txt,font=F); d.text(((576-w)/2,11),txt,fill=col,font=F); return np.asarray(im)
seq=[]
say=lambda key: seq.extend(ids[key]); pause=lambda s: seq.append(('p',s))
if L['kind'] in ('words','phrases'):
    say('g_in_words' if L['kind']=='words' else 'g_in_phrases'); pause(0.3)
    for i,x in enumerate(L['items']):
        say(x['teach']); say(f'g_go{i%4+1}'); pause(1.6); say(f'g_ok{i%6+1}')
    say('g_in_quiz'); pause(0.3)
    for i,x in enumerate(L['quiz']):
        say(x['q']); pause(1.8); say(f'g_ok{(i+3)%6+1}')
    say('g_out1')
else:
    say('g_in_scene'); say(L['intro']); say('g_in_go')
    for x in L['run1']: say(x['clip']); pause(2.0)
    say('g_out2')
REST=None; frames=[]; audio=[]
first=[k for k in seq if not isinstance(k,tuple)][0]; REST=vid(first)[0]
for x in seq:
    if isinstance(x,tuple): n=int(x[1]*25); fr=np.repeat(REST[None],n,0); au=np.zeros(int(n/25*SR),np.float32); b=band("PAUSE  l'eleve repond",(255,230,0))
    else:
        fr=vid(x); au=aud(x); n=int(len(fr)/25*SR); au=np.pad(au,(0,max(0,n-len(au))))[:n]
        b=band('FRANCAIS  clip partage',(255,255,255)) if x.startswith('n_') else band('ANGLAIS  clip de la langue apprise',(124,252,154))
    fr=fr.copy(); fr[:,:44]=(fr[:,:44]*0.35+b).clip(0,255).astype(np.uint8)
    if frames:
        prev=frames[-1]
        for i in range(XF):
            w=(i+1)/(XF+1); prev[len(prev)-XF+i]=(prev[len(prev)-XF+i]*(1-w)+fr[i]*w).astype(np.uint8)
        fr=fr[XF:]; au=au[int(XF/25*SR):]
    frames.append(fr); audio.append(au)
V=np.concatenate(frames); A=np.concatenate(audio)
w=wave.open('tmp.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(A.clip(-32768,32767).astype(np.int16).tobytes()); w.close()
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','576x768','-r','25','-i','-','-i','tmp.wav','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-shortest',out],stdin=subprocess.PIPE)
p.stdin.write(V.tobytes()); p.stdin.close(); p.wait(); print(out,round(len(V)/25,1),'s',len([k for k in seq if not isinstance(k,tuple)]),'clips', sc['title'],'/',L['title'])

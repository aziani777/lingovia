import subprocess,numpy as np,json,cv2,sys,glob,os
def frames(f):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf','scale=288:384','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,384,288)
# at half size: eyes+nose template x 105..185, y 85..135 ; mouth box x 118..182, y 143..183
def openness(f):
    a=frames(f); t=a[0][85:135,105:185]; rest=a[0][143:183,118:182].astype(float); out=[]
    for fr in a:
        y0,y1,x0,x1=55,165,75,215; r=cv2.matchTemplate(fr[y0:y1,x0:x1],t,cv2.TM_CCOEFF_NORMED); _,_,_,loc=cv2.minMaxLoc(r); dx=loc[0]+x0-105; dy=loc[1]+y0-85
        ys,xs=143+dy,118+dx
        if ys<0 or xs<0 or ys+40>384 or xs+64>288: out.append(0); continue
        out.append(np.abs(fr[ys:ys+40,xs:xs+64].astype(float)-rest).mean())
    return np.array(out)
if __name__=='__main__':
    # calibration on the demo: first version (mouth frozen on 19 of 21) against the corrected one
    CLd=json.load(open('../demo/clips.json'))
    for tag,pat,lead in (('demo 1 (figee)','../demo/v/%s.mp4',0.2),('demo 2 (corrigee)','../demo/fin/f_%s.mp4',0.5)):
        v=[]
        for k,m in CLd.items():
            o=openness(pat%k); s0=int(lead*25); s1=int((lead+m['speech'])*25); v.append(o[s0:s1+2].max())
        print(tag,'ouverture max pendant la parole, par clip:',sorted(np.round(v,1)))

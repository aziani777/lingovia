import sys,json,re,hashlib,pathlib,collections,io,contextlib
root=pathlib.Path('/home/user/lingovia'); sys.path.insert(0,str(root/'tools'))
import scripted
uniq={}; themes={}; first={}
def add(kind,say,text,lv):
    i=kind+'_'+hashlib.md5(say.encode()).hexdigest()[:10]
    uniq.setdefault(i,{'say':say,'text':text,'side':kind}); first.setdefault(i,lv); return i
for lv in ['A0','A1','A2','B1','B2','C1','C2']:
    nth=len(json.loads((root/'course'/'fr-en'/f'{lv}.json').read_text())['themes'])
    for n in range(1,nth+1):
        out=pathlib.Path(f'th/{lv}-{n}')
        with contextlib.redirect_stdout(io.StringIO()): scripted.main('fr-en',lv,str(n),'youssef',str(out))
        clips=json.load(open(out/'clips.json')); m={}
        for k,c in clips.items():
            say=c['say']; parts=re.findall(r'<lang lang="([a-z]{2}-[A-Z]{2})">(.*?)</lang>',say)
            if k.startswith('t_') and len(parts)>=2: m[k]=[add('n' if lg=='fr-FR' else 'x',f'<lang lang="{lg}">{tx}</lang>',tx,lv) for lg,tx in parts]
            elif k.startswith(('s1_','s2_')): m[k]=[add('x',say,c['text'],lv)]
            else: m[k]=[add('n',say,c['text'],lv)]
        themes[f'{lv}-{n}']=m
for i in uniq: uniq[i]['level']=first[i]
json.dump({'clips':uniq,'themes':themes},open('manifest.json','w'),ensure_ascii=False)
c=collections.Counter((v['level'],v['side']) for v in uniq.values()); print(len(uniq),'clips uniques'); [print(k,v) for k,v in sorted(c.items())]
print('caracteres',sum(len(v['text']) for v in uniq.values()))

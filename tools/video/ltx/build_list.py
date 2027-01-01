import sys,json,re,hashlib,subprocess,pathlib,collections
root=pathlib.Path('/home/user/lingovia'); sys.path.insert(0,str(root/'tools'))
import scripted
FR,EN=scripted.FR,scripted.EN
uniq={}; themes={}
def add(kind,say,text):
    i=kind+'_'+hashlib.md5(say.encode()).hexdigest()[:10]
    uniq.setdefault(i,{'say':say,'text':text,'side':kind}); return i
for n in range(1,9):
    out=pathlib.Path(f'th{n}'); scripted.main('fr-en','A0',str(n),'youssef',str(out)); clips=json.load(open(out/'clips.json')); m={}
    for k,c in clips.items():
        say=c['say']; parts=re.findall(r'<lang lang="([a-z]{2}-[A-Z]{2})">(.*?)</lang>',say)
        if k.startswith('t_') and len(parts)>=2:      # "Pour dire X, on dit" (learner's language) + the sentence (language learnt) [+ "Puis ton prénom."]
            ids=[]
            for lg,tx in parts: ids.append(add('n' if lg=='fr-FR' else 'x', f'<lang lang="{lg}">{tx}</lang>', tx))
            m[k]=ids
        elif k.startswith(('s1_','s2_')): m[k]=[add('x',say,c['text'])]
        else: m[k]=[add('n',say,c['text'])]
    themes[n]=m
json.dump({'clips':uniq,'themes':themes},open('manifest.json','w'),ensure_ascii=False)
c=collections.Counter(v['side'] for v in uniq.values()); tot=sum(len(m) for m in themes.values())
print('clips des lecons:',tot,'| clips uniques a filmer:',len(uniq),dict(c),'| caracteres:',sum(len(v['text']) for v in uniq.values()))

# asr.py fichier.wav sortie.json [modele] : retranscrit chaque scène séparément (aucun indice de texte donné)
import sys,json,re,difflib,numpy as np,whisper,subprocess,torch
sys.path.insert(0,'src')
from script import *
torch.set_num_threads(4)
NUM={'0':'zéro','1':'un','2':'deux','3':'trois','4':'quatre','11':'onze','12':'douze','3h12':'trois heures douze','3h11':'trois heures onze'}
def norm(s):
    s=s.lower().replace('’',"'").replace('œ','oe');s=re.sub(r'(\d+)\s*(?:h|:|heures?)\s*(\d+)',lambda m:NUM.get(str(int(m[1])),m[1])+' heures '+NUM.get(m[2],m[2]),s);s=re.sub(r'\d+',lambda m:NUM.get(m[0],m[0]),s)
    return re.findall(r"[a-zàâäéèêëîïôöùûüç]+'?",s)
def load(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar','16000','-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
def run(path,out,model='large-v3-turbo',scenes=None):
    TL=json.load(open('timeline.json'));x=None if path=='scenes' else load(path);BO=json.load(open('scenes/bornes.json'))
    m=whisper.load_model(model,download_root='wm');R=[]
    for s in TL['scenes']:
        if scenes and s['n'] not in scenes:continue
        a=max(0,s['voice0']-.35);b=s['voice1']+.35;
        z=0 if x is not None else BO[s['n']-1][0]/30;X=x if x is not None else load(f"scenes/scene_{s['n']:02d}.mp4");r=m.transcribe(X[max(0,int((a-z)*16000)):int((b-z)*16000)],language='fr',word_timestamps=True,condition_on_previous_text=False,temperature=0)
        W=[]
        for g in r['segments']:
            for w in g['words']:W.append((w['word'],w['start']+a,w['end']+a))
        ref=norm(ORIG[s['n']]);hyp=norm(r['text']);d=[(o,ref[i:j],hyp[k:l]) for o,i,j,k,l in difflib.SequenceMatcher(None,ref,hyp,autojunk=False).get_opcodes() if o!='equal']
        # décalage : alignement caractère par caractère des mots Whisper sur les mots attendus
        L=lambda q:''.join(norm(q)).replace("'",'')
        rc='';rs={}
        for w in s['words']:rs[len(rc)]=w;rc+=L(w['w'])
        hc='';hs={}
        for q in W:hs[len(hc)]=q[1];hc+=L(q[0])
        mp={}
        for o,i,j,k,l in difflib.SequenceMatcher(None,rc,hc,autojunk=False).get_opcodes():
            if o=='equal':mp.update({i+z:k+z for z in range(j-i)})
        pos=list(rs);off=[]
        for c in [c for c in TL['subs'] if c['scene']==s['n']]:
            # 1er mot du sous-titre ; s'il suit une pause, Whisper colle son début au silence -> on compare le 2e mot
            i=c['i0'];w=s['words'];pause=i==0 or w[i]['a']-w[i-1]['b']>.10
            i2=i+1 if pause and i+1<c['i1'] else i
            h=hs.get(mp.get(pos[i2]));off.append((c['text'],None if h is None else round(float(w[i2]['a']-h),3)))
        R.append(dict(n=s['n'],text=r['text'].strip(),diff=d,off=off));print(s['n'],'OK ' if not d else 'DIFF',r['text'].strip() if d else '',d or '',' max décalage',max([abs(o[1]) for o in off if o[1] is not None] or [9]),[o for o in off if o[1] is None or abs(o[1])>.2] or '',flush=True)
    json.dump(R,open(out,'w'),ensure_ascii=False,indent=1);return R
if __name__=='__main__':run(sys.argv[1],sys.argv[2],*(sys.argv[3:4]))

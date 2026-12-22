# Contrôles automatiques. python check.py  -> rapport (lit final.mp4, scenes/, prev/meta/meta.json)
import json,re,subprocess,sys,numpy as np
sys.path.insert(0,'src');from script import *
T=json.load(open('timeline.json'));M=json.load(open('prev/meta/meta.json'));bad=[]
def ok(n,c,d=''):
    print(('OK    ' if c else 'ÉCHEC ')+n,d);
    if not c:bad.append(n)
def sh(c):r=subprocess.run(c,shell=True,capture_output=True,text=True);return r.stdout+r.stderr
def tech(f,n0):
    j=json.loads(sh(f'ffprobe -v error -count_frames -show_streams -show_format -of json {f}'));v=[s for s in j['streams'] if s['codec_type']=='video'][0];a=[s for s in j['streams'] if s['codec_type']=='audio'][0]
    ok(f+' format',(v['width'],v['height'],v['r_frame_rate'],v['codec_name'],a['codec_name'],v['pix_fmt'])==(1080,1920,'30/1','h264','aac','yuv420p') and int(v['nb_read_frames'])==n0,f"{v['width']}x{v['height']} {v['r_frame_rate']} {v['codec_name']}+{a['codec_name']} {float(j['format']['duration']):.2f}s {v['nb_read_frames']} images")
    return float(j['format']['duration'])
B=json.load(open('scenes/bornes.json'))
for i,(a,b) in enumerate(B):tech(f'scenes/scene_{i+1:02d}.mp4',b-a)
d=tech('final.mp4',T['frames']);ok('durée 2:00-3:00',120<=d<=180,'%.2f'%d)
e=sh('ffmpeg -hide_banner -i final.mp4 -af ebur128=peak=true -f null - | tail');I=re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1];pk=re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1];ok('pas de saturation (crête vraie < -0,5 dBTP)',float(pk)<-.5,f'{pk} dBTP, {I} LUFS')
raw=np.frombuffer(subprocess.run('ffmpeg -v error -i final.mp4 -ar 48000 -f f32le -',shell=True,capture_output=True).stdout,np.float32).reshape(-1,2);mxs=np.abs(raw).max();raw=raw.mean(1)
ok('aucun échantillon écrêté',mxs<.95,'max %.3f'%mxs)
S=T['scenes'];E=T['ev']
sil=[(float(a),float(b)) for a,b in re.findall(r'silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)',sh('ffmpeg -hide_banner -i final.mp4 -af silencedetect=n=-55dB:d=0.4 -f null -'))]
exp=[(S[7]['voice1'],E['bell']),(E['trois'],E['count4']),(E['part2']+1,E['end'])]
ok('silences seulement là où prévu',all(any(a>=x-.4 and b<=y+.2 for x,y in exp) for a,b in sil),str([(round(a,2),round(b,2)) for a,b in sil]))
w11=S[10]['words'];f=lambda q:[w for w in w11 if w['w'].startswith(q)][0]
g=lambda x,y:y-x;u,dd,tr=f('Un.'),f('Deux'),f('Trois');ix=lambda w:w11.index(w)
P={'avant 9':S[8]['voice0']-S[7]['voice1'],'après 9 (jusqu\'à la sonnette)':E['bell']-S[8]['voice1'],'après Un':w11[ix(u)+1]['a']-u['b'],'avant Deux':dd['a']-w11[ix(dd)-1]['b'],'après Deux':w11[ix(dd)+1]['a']-dd['b'],'avant Trois':tr['a']-w11[ix(tr)-1]['b']}
ok('silences de voix 1-2 s',all(.95<=v<=2.05 for v in P.values()),str({k:round(v,2) for k,v in P.items()}))
r=np.array([np.sqrt((raw[i:i+19200]**2).mean()) for i in range(0,len(raw)-19200,4800)]);k=r.argmax()/10;ok('sursaut le plus fort = sonnette',abs(k-E['bell'])<1.2,'max à %.1f s, sonnette %.1f s, %.1f dB au-dessus du 2e pic'%(k,E['bell'],20*np.log10(r.max()/max(r[j] for j in range(len(r)) if abs(j/10-E['bell'])>3.5))))
b=sh('ffmpeg -hide_banner -i final.mp4 -vf freezedetect=n=0.0005:d=1.2,blackdetect=d=0.5:pix_th=0.02 -an -f null -');print('      gels',re.findall(r'freeze_start: ([\d.]+)',b),'noirs',[x for x in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)',b)])
L=[(a,z) for a,z in M['info']['shots'] if z>a+1e-6];mx=max(L,key=lambda q:q[1]-q[0]);ok('changement visuel toutes les 5 s max',mx[1]-mx[0]<=5.0,f'{len(L)} plans, plus long {mx[1]-mx[0]:.2f}s à {mx[0]:.1f}s')
# textes : marges et chevauchements
seen={};out=[];ov=[]
for m in M['M']:
    sb=[]
    if m['sub']:
        n=len(m['sub']);k=0
        for q in reversed(m['lg']):
            sb.append(q);k+=len(q['s'])+1
            if k>=n:break
        for q in sb:
            if q['x0']<150-1 or q['x1']>930+1 or q['y0']<250 or q['y1']>1520:out.append((round(m['T'],2),q['s']))
    for q in m['lg']:
        seen.setdefault(q['s'],[m['T'],m['T']])[1]=m['T']
        if q not in sb and q['y1']>250 and q['y0']<1520 and (q['x0']<54 or q['x1']>1026):out.append((round(m['T'],2),q['s'],round(q['x0']),round(q['x1'])))
    A=m['lg']
    for i in range(len(A)):
        for j in range(i):
            p,q=A[i],A[j]
            if min(p['x1'],q['x1'])-max(p['x0'],q['x0'])>4 and min(p['y1'],q['y1'])-max(p['y0'],q['y0'])>6 and p['s']!=q['s']:ov.append((round(m['T'],2),p['s'],q['s']))
ok('texte dans les marges',not out,str(out[:6]));ok('aucun chevauchement de texte',not ov,str([ov[0],ov[-1],len(ov)] if ov else ''))
# sous-titres = narration
j=' '.join(c['text'] for c in T['subs']);ok('sous-titres = narration mot pour mot',j==' '.join(ORIG[n] for n in ORIG))
shown=[];[shown.append(m['sub']) for m in M['M'] if m['sub'] and (not shown or shown[-1]!=m['sub'])];ex=[c['text'] for c in T['subs'] if c['scene']!=9];ok('tous les sous-titres apparaissent, dans l\'ordre',shown==ex,f'{len(shown)}/{len(ex)}')
nw=[c['text'] for c in T['subs'] if not 2<=c['i1']-c['i0']<=5];ok('2 à 5 mots (sauf Un/Deux/Trois isolés)',nw==['« Un. »','« Deux. »','« Trois. »'],str(nw))
# logique : tous les couples jour/heure/compteur affichés
tl=[]
for m in M['M']:
    s=[q['s'].replace('\u00a0',' ').replace('’',"'") for q in m['lg'] if q['s']!=m['sub']];c=[x[-1] for x in s if x.startswith("Personnes à l'int") and x[-1].isdigit()];day=[x for x in s if x.lower() in('lundi','mardi','mercredi')];h=[x for x in s if re.match(r'^\d\d:\d\d',x)];al=[x for x in s if re.match(r'(Lundi|Mardi|Mercredi) · ',x) or 'SONNETTE · l' in x or x.startswith('EN DIRECT')]
    k=(tuple(day),tuple(x[:5] for x in h),tuple(c),tuple(al))
    if any(k) and (not tl or tl[-1][1]!=k):tl.append((round(m['T'],2),k))
print('--- chronologie affichée');[print('   ',a,b) for a,b in tl]
def pair():
    for t,(day,h,c,al) in tl:
        D=[x.lower() for x in day]
        if len(D)==1 and h:
            H=h[0]
            if D[0]=='mardi' and H!='03:12':yield t
            if D[0]=='mercredi' and H not in('03:11','03:12'):yield t
            if D[0]=='lundi' and c and ((H=='03:11' and c[0]!='0')or(H=='03:12' and c[0] not in'01')):yield t
        if D==['mercredi'] and c and c[0]!='3':yield t
        if c and c[0]=='1' and h and len(D)==1:yield t # compteur 1 alors qu'il est encore dehors
        if c and c[0]=='4' and t<E['count4']-.05:yield t
ok('logique jours/heures/compteurs',not list(pair()),str(list(pair())))
print('--- textes affichés hors sous-titres');sbs=set(' '.join(c['text'] for c in T['subs']).replace("'",'’').split());print('   ',sorted(k for k in seen if not all(w.replace('\u00a0',' ').split()[0] in sbs or w in'«»' for w in k.split()) or 'SONN' in k))
print('BILAN :','AUCUNE ERREUR' if not bad else 'ERREURS '+str(bad))

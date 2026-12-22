# Voix edge-tts -> une prise par segment -> traitement -> voix/scene_XX.wav + .json (mots horodatés)
import asyncio,sys,json,re,os,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,'src')
from script import *
import edge_tts,pyworld as pw
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
SR=48000;VOICE=os.environ.get('VOICE','fr-FR-YvesNeural')
# segments : (type, nb de mots, débit, hauteur, silence avant)
R={1:'-10%',2:'-12%',3:'-12%',4:'-12%',5:'-13%',6:'-15%',7:'-12%',8:'-13%',9:'-15%',10:'-13%',11:'-15%'}
P={1:'-4Hz',2:'-4Hz',3:'-4Hz',4:'-3Hz',5:'-3Hz',6:'-3Hz',7:'-2Hz',8:'-1Hz',9:'-4Hz',10:'+0Hz',11:'+1Hz'}
CUT={10:[('n','À cet instant, on a sonné. Sur l\'écran, il y avait Adam. Le vrai. Maigre, couvert de terre. Il s\'est approché du micro, et il a chuchoté :',0),('i','« Surtout, ne les laisse pas compter. »',.65)],
 11:[('n','Derrière moi, dans le noir, une voix a dit :',0),('v1','« Un. »',.75),('n','C\'était ma voix. Plus près, une autre a dit :',.60),('v2','« Deux. »',1.10),('n','Et ma bouche s\'est ouverte toute seule.',.90),('v3','« Trois. »',1.40)]}
let=lambda s:re.sub(r'[^a-zàâäéèêëîïôöùûüçœæ0-9]','',s.lower())
async def say(text,rate,pitch,out):
    if os.path.exists(out+'.json'):
        j=json.load(open(out+'.json'))
        if j['key']==[text,rate,pitch,VOICE]:return j['b']
    B=[];c=edge_tts.Communicate(text,VOICE,rate=rate,pitch=pitch,boundary='WordBoundary',proxy=os.environ.get('HTTPS_PROXY'))
    with open(out+'.mp3','wb') as f:
        async for m in c.stream():
            if m['type']=='audio':f.write(m['data'])
            elif m['type']=='WordBoundary':B.append([m['text'],m['offset']/1e7,(m['offset']+m['duration'])/1e7])
    json.dump(dict(key=[text,rate,pitch,VOICE],b=B),open(out+'.json','w'),ensure_ascii=False);return B
def align(W,B):
    out=[];k=0
    for w in W:
        t=let(w);acc='';a=None
        while acc!=t:
            assert k<len(B) and t.startswith(acc+let(B[k][0])),(w,acc,B[k] if k<len(B) else None)
            acc+=let(B[k][0]);a=B[k][1] if a is None else a;b=B[k][2];k+=1
        out.append(dict(w=w,a=a,b=b))
    assert k==len(B);return out
def bp(x,lo,hi,o=2):return sosfiltfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def shelf(x):lowb=sosfiltfilt(butter(1,170,fs=SR,output='sos'),x);air=sosfiltfilt(butter(1,7000,'high',fs=SR,output='sos'),x);return x+.45*lowb-.25*air
def comp(x,th=.10,ra=2.6):
    e=np.sqrt(np.maximum(sosfiltfilt(butter(1,12,fs=SR,output='sos'),x*x),1e-12));g=np.minimum(1,(e/th)**(1/ra-1));return x*g
def level(x,t):m=np.abs(x)>.02*np.abs(x).max();return x*(t/np.sqrt((x[m]**2).mean()))
def ir(d,lo,hi,seed):
    r=np.random.default_rng(seed);t=np.arange(int(d*SR))/SR;h=bp(r.standard_normal(len(t))*np.exp(-t*6.9/d),lo,hi);return h/np.sqrt((h**2).sum())
def rev(x,d,w,tail):h=ir(d,150,4200,7);y=fftconvolve(x,h)*w;y[:len(x)]+=x;n=len(x)+int(tail*SR);y=y[:n];y[-int(.2*SR):]*=np.linspace(1,0,int(.2*SR));return y
def world(x,f=1,sp=1,breath=0):
    x=x.astype(np.float64);f0,t=pw.harvest(x,SR,f0_floor=55,f0_ceil=300);s=pw.cheaptrick(x,f0,t,SR);a=pw.d4c(x,f0,t,SR)
    if sp!=1:
        n=s.shape[1];ix=np.clip(np.arange(n)/sp,0,n-1);i=ix.astype(int);j=np.minimum(i+1,n-1);w=ix-i;s=s[:,i]*(1-w)+s[:,j]*w;a=a[:,i]*(1-w)+a[:,j]*w;s=np.ascontiguousarray(s);a=np.ascontiguousarray(a)
    if breath:a=np.clip(a+breath,0,1)
    y=pw.synthesize(f0*f,s,a,SR);return y[:len(x)] if len(y)>=len(x) else np.pad(y,(0,len(x)-len(y)))
def load(p):
    subprocess.run(['ffmpeg','-v','error','-y','-i',p+'.mp3','-ar',str(SR),'-ac','1','-c:a','pcm_f32le',p+'.wav'],check=True);return sf.read(p+'.wav')[0]
def trim(x,W):
    e=np.sqrt(np.convolve(x*x,np.ones(480)/480,'same'));i=np.where(e>.012*np.abs(x).max())[0];a=max(0,i[0]-int(.03*SR));b=min(len(x),i[-1]+int(.06*SR));x=x[a:b].copy();n=240;x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n)
    return x,[dict(w=w['w'],a=max(0,w['a']-a/SR),b=min(w['b']-a/SR,len(x)/SR)) for w in W]
def treat(kind,x):
    if kind=='n':return level(comp(shelf(x)),.10)
    if kind=='i': # interphone : chuchoté (souffle WORLD) + bande étroite + saturation
        w=world(x,1.0,1.0,breath=.72);y=.75*w+.25*x*np.sqrt((w**2).mean()/(x**2).mean());y=bp(y,380,3300,3);y=y/np.abs(y).max();y=np.tanh(y*2.4);return level(bp(y,360,3400,2),.085)
    g={'v1':(.93,.97,1.6,.55,.050),'v2':(.90,.96,.9,.32,.080),'v3':(.90,.96,.25,.06,.150)}[kind]
    y=world(comp(shelf(x)),g[0],g[1]);y=level(y,1)
    if kind=='v1':y=sosfiltfilt(butter(1,3600,fs=SR,output='sos'),y)
    y=rev(y,g[2],g[3],{'v1':.9,'v2':.6,'v3':0}[kind]);return level(y,1)*g[4] if kind!='v3' else level(y,1)*g[4]
async def main():
    for n in ORIG:
        segs=CUT.get(n,[('n',ORIG[n],0)]);assert ' '.join(s[1] for s in segs)==ORIG[n],n
        A=[];W=[];t=0
        for k,(kd,tx,gap) in enumerate(segs):
            tx2=re.sub(r'[«»]','',tx).strip();tx2=re.sub(r'\s+',' ',tx2).replace(' :',' :') 
            if kd!='n' or n in(10,11):tx2=tx2.rstrip(' :')+('' if tx2.rstrip()[-1] in '.!?' else ',')
            tx2=tx2.replace('chose clochait','chose -clochait') # évite la sonorisation « glochait »
            rate={'i':'-18%','v1':'-22%','v2':'-22%','v3':'-6%'}.get(kd,R[n]);pit={'i':'-2Hz','v1':'-8Hz','v2':'-8Hz','v3':'-8Hz'}.get(kd,P[n])
            B=await say(tx2,rate,pit,f'raw/{VOICE}_{n:02d}_{k}');x=load(f'raw/{VOICE}_{n:02d}_{k}');w=align(words(tx),B);x,w=trim(x,w);y=treat(kd,x)
            A.append(np.zeros(int(gap*SR)));t+=int(gap*SR)/SR;W+=[dict(w=q['w'],a=q['a']+t,b=q['b']+t) for q in w];A.append(y);t+=len(y)/SR
        x=np.concatenate(A);sf.write(f'voix/scene_{n:02d}.wav',x,SR,subtype='FLOAT');json.dump(dict(words=W),open(f'voix/scene_{n:02d}.json','w'),ensure_ascii=False,indent=0);print(n,'%.2f s'%(len(x)/SR),'crête %.2f'%np.abs(x).max(),flush=True)
if __name__=='__main__':asyncio.run(main())

# Ambiance + bruitages 100 % synthétisés (numpy) + voix -> audio.wav ; ajoute aussi env10 dans timeline.json
import sys,json,numpy as np,soundfile as sf
sys.path.insert(0,'src')
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,lfilter
SR=48000;rng=np.random.default_rng(42)
TL=json.load(open('timeline.json'));N=int(TL['frames']/30*SR);tt=np.arange(N)/SR
def f(x,lo=None,hi=None,o=2):
    if lo and hi:s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo:s=butter(o,lo,'high',fs=SR,output='sos')
    else:s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x)
def nz(n):return rng.standard_normal(n)
def T(d):return np.arange(int(d*SR))/SR
def lfo(per,seed):
    r=np.random.default_rng(seed);k=int(N/SR/per)+4;return np.interp(tt/per,np.arange(k),r.random(k))
def norm(x,p):return x*(p/np.max(np.abs(x)))
def at(n,q):
    w=TL['scenes'][n-1]['words'];k=q.split();s=lambda z:z.rstrip('.,')
    for i in range(len(w)-len(k)+1):
        if all(s(w[i+j]['w'])==s(k[j]) for j in range(len(k))):return w[i]['a']
    raise KeyError(q)
E=TL['ev'];S=TL['scenes']
bed=np.zeros((N,2));fx=np.zeros((N,2))
def put(b,x,t,g=1,pan=0):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];b[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.414;b[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.414
# réverbérations
def ir(d,lo,hi,seed):
    r=np.random.default_rng(seed);t=T(d);return f(r.standard_normal(len(t))*np.exp(-t*6.9/d),lo,hi)
R1=ir(1.6,120,3800,1);R1/=np.sqrt((R1**2).sum());R2=ir(.45,150,5000,2);R2/=np.sqrt((R2**2).sum())
def rev(x,R,w):y=fftconvolve(x,R);y[:len(x)]=y[:len(x)]*w+x;y[len(x):]*=w;return y
# --- nappes
dr=np.zeros(N)
for k,(fq,a) in enumerate([(43,.9),(43.7,.8),(64.8,.45),(86.3,.35),(129.5,.16),(137.1,.10)]):dr+=a*np.sin(2*np.pi*fq*tt+k)*(.45+.55*lfo(5+k*1.7,k))
dr+=.8*f(nz(N),60,220)*(.3+.7*lfo(7,20));dr=np.tanh(dr*.6);dr/=np.sqrt((dr**2).mean())
def wind(seed):
    a=f(nz(N),180,520);b=f(nz(N),500,1100);c=f(nz(N),1100,2200);l=lfo(3.1,seed);m=lfo(2.3,seed+1);w=a*(.35+l)+b*l**2*1.2+c*m**4*.6;return w/np.sqrt((w**2).mean())
wl,wr=wind(30),wind(40)
def env(pts):return np.interp(tt,[p[0] for p in pts],[p[1] for p in pts])
s=lambda n:S[n-1]['t0']
n9a,n9b=S[7]['voice1'],E['bell']
drone=env([(0,.5),(s(3),.6),(s(5),.8),(s(6),1.0),(s(7),.8),(s(8),1.0),(n9a+.2,1.0),(n9a+.9,.10),(n9b-.05,.10),(n9b+.05,1.0),(s(11),1.15),(E['trois']-.9,1.5),(E['trois'],1.5),(E['trois']+.02,0),(E['count4']-.02,0),(E['count4'],.7),(E['part2'],.8),(E['end']-.1,.0)])
out={};ext=np.zeros(N)
def on(a,b,g,fd=.12):
    global ext;e=np.clip((tt-a)/fd,0,1)*np.clip((b-tt)/fd,0,1);ext=np.maximum(ext,e*g)
on(at(1,'Lundi'),at(1,'elle'),1);on(at(2,'Je vis'),at(2,"J'ai fait"),.8);on(at(3,'Adam vient'),at(3,'Cette'),1);on(at(4,"J'ai ouvert"),s(5),1);on(at(7,'Trois heures'),at(7,'Une minute'),.8);on(s(8),at(8,'Il monte'),1.1);on(E['bell'],s(11),1.0)
calm=env([(0,.22),(n9a+.2,.22),(n9a+.9,.03),(n9b,.03),(n9b+.1,.22),(E['trois'],.25),(E['trois']+.02,0),(E['end'],0)])
w=np.maximum(ext,calm)
bed[:,0]=dr*drone*.030+wl*w*.022;bed[:,1]=np.roll(dr,300)*drone*.030+wr*w*.022
# --- bruitages
def vib(d=2.0):
    t=T(d);p=((t%.9)<.55).astype(float);p=f(p,hi=40);x=np.sin(2*np.pi*172*t)+.5*np.sin(2*np.pi*344*t+.4)+.25*np.sin(2*np.pi*688*t);x=np.tanh(x*1.6)*p*(1+.25*np.sin(2*np.pi*23*t));x+=.3*f(nz(len(t)),900,2600)*p*np.maximum(0,np.sin(2*np.pi*172*t));return norm(rev(x,R2,.15),.9)*np.interp(np.arange(len(rev(x,R2,.15)))/SR,[0,d-.05,d,d+.4],[1,1,1,0])
VIB=vib()
def thud(fq=62,d=.5,k=9):t=T(d);return np.sin(2*np.pi*(fq*t+14*(1-np.exp(-t*20))/20))*np.exp(-t*k)
def creak(d,f0,f1,seed):
    r=np.random.default_rng(seed);n=int(d*SR);x=np.zeros(n);t=0
    while t<d-.02:
        u=t/d;x[int(t*SR)]=(.5+.5*r.random())*np.sin(np.pi*min(1,u*1.05))**.7;t+=1/(f0+(f1-f0)*u+r.normal(0,4)+8*np.sin(t*21))
    y=np.zeros(n)
    for fr,q,g in[(310,30,1),(540,35,.8),(870,30,.7),(1320,25,.45),(2100,25,.25)]:
        w0=2*np.pi*fr/SR;rr=np.exp(-w0/2/q);y+=g*lfilter([1-rr],[1,-2*rr*np.cos(w0),rr*rr],x)
    return norm(y,1)
def door():
    x=np.zeros(int(3.1*SR));c=creak(2.1,26,58,5);x[:len(c)]+=c*.20;i=int(2.45*SR);th=thud(74,.45,11);x[i:i+len(th)]+=th*.9
    cl=f(nz(int(.05*SR)),1200,5200)*np.exp(-T(.05)*110);j=int(2.56*SR);x[j:j+len(cl)]+=cl*.35;j=int(2.44*SR);x[j:j+len(cl)]+=cl*.22;return rev(x,R1,.35)
def step(seed,g=1):
    r=np.random.default_rng(seed);t=T(.22);return g*(thud(82+r.normal(0,6),.22,24)+.25*f(r.standard_normal(len(t)),300,1500)*np.exp(-t*45))
def steps(t0,t1,per,g,pan=0,crk=False):
    t=t0;k=0
    while t<t1:put(fx,rev(step(k),R2,.2),t,g,pan);t+=per;k+=1
def bellsnd():
    x=np.zeros(int(3.2*SR))
    for t0,fq in[(0,784),(.52,622.3)]:
        t=T(2.4);y=sum(a*np.sin(2*np.pi*fq*m*t)*np.exp(-t*k) for m,a,k in[(1,1,2.2),(2,.55,3.4),(3.01,.42,5),(4.2,.25,8),(6.3,.15,14)]);y+=.5*f(nz(len(t)),1500,7000)*np.exp(-t*90);i=int(t0*SR);x[i:i+len(y)]+=y
    x=np.tanh(x*1.5);x[:int(.6*SR)]+=1.1*thud(48,.6,6);return norm(rev(x,R1,.30),1)
def hb():t=T(.6);return np.pad(thud(50,.3,16),(0,int(.4*SR)))+np.pad(thud(44,.3,16)*.7,(int(.24*SR),int(.16*SR)))
def riser(d):t=T(d);x=f(nz(len(t)),300,4000)*(t/d)**3+.5*np.sin(2*np.pi*(60*t+40*t*t/d))*(t/d)**2;return norm(x,1)
def hit(d=1.4):t=T(d);return norm(rev(thud(40,d,3.2)+.12*f(nz(len(t)),60,500)*np.exp(-t*7),R1,.3),1)
put(fx,VIB,0,.16);put(fx,hit(),0,.22)
put(fx,VIB,at(1,'elle')+.5,.10)
put(fx,hit(),at(1,'Adam vient'),.16);put(fx,VIB,s(3)+.6,.12);put(fx,hit(),at(3,'Adam vient'),.14)
steps(at(2,"J'ai fait")+.1,at(2,'Personne'),.62,.10,-.2);put(fx,creak(.9,34,24,8),at(2,'Personne')+.35,.035,.4)
dt=at(3,'la porte');put(fx,door(),dt-.25,.26,-.25)
steps(at(3,'Comme')+.2,at(3,'Comme')+2.2,.55,.07,-.4)
put(fx,thud(90,.12,40),at(4,'Trois heures'),.18)
steps(at(4,'Un homme'),at(4,'Il avait mon pyjama'),.58,.12);put(fx,hit(2),at(4,'Et il a souri')+.1,.20)
put(fx,hit(),at(5,'Personnes'),.24);put(fx,hit(),s(6)+.05,.16)
for q in('Lundi','mardi','mercredi'):put(fx,thud(70,.4,10),at(6,q),.16)
put(fx,creak(1.0,24,38,12),at(6,'Aucun')+1.9,.05,.5)
put(fx,hit(),at(7,'Adam vient de sortir'),.24)
steps(at(8,'Pieds'),at(8,'Je cours'),.50,.11);steps(at(8,'Je cours'),at(8,'et je'),.27,.12)
sb=at(8,'Il monte')
for k in range(4):put(fx,rev(creak(.42,30+5*k,44-6*k,20+k),R1,.4),sb+.10+k*.55,.075,.1);put(fx,step(50+k),sb+.05+k*.55,.12)
cz=f(nz(int(.9*SR)),250,2600)*np.hanning(int(.9*SR));put(fx,norm(cz,1),at(8,'dans mon')-.1,.05)
B=E['bell'];put(fx,bellsnd(),B,.93)
for k in range(5):put(fx,VIB[:int(.55*SR)]*np.minimum(1,(np.arange(int(.55*SR))[::-1])/500),B+.05,.05) if k==0 else None
# battements de coeur, de plus en plus rapides (scène 11)
t=S[10]['t0'];per=1.15
while t<E['trois']-.35:put(fx,hb(),t,.20);t+=per;per*=.965
r0=E['trois']-2.0;x=riser(2.0);put(fx,x,r0,.16)
put(fx,rev(creak(.8,22,30,31),R1,.4),at(11,'Plus près')-.1,.05,.5)
put(fx,thud(88,.15,35),E['count3'],.12)
put(fx,VIB[:int(1.7*SR)],E['count4'],.17);put(fx,hit(2.4),E['count4'],.42);put(fx,hit(2.2),E['part2'],.30)
# coupe nette sur « Trois »
g=np.ones(N);i=int(E['trois']*SR);j=int((E['count3']-.02)*SR);g[i-240:i]=np.linspace(1,0,240);g[i:j]=0;fx*=g[:,None]
# --- voix + ducking
v,_=sf.read('voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N]
en=sosfiltfilt(butter(2,5,fs=SR,output='sos'),np.abs(v));en=np.clip(en/.02,0,1);en=sosfiltfilt(butter(1,3,fs=SR,output='sos'),en);duck=1-.62*np.clip(en,0,1)
fx=sosfiltfilt(butter(2,38,'high',fs=SR,output='sos'),fx,axis=0)
back=(bed+fx)*duck[:,None]
# grésillement d'interphone pendant la phrase du vrai Adam
a,b=at(10,'Surtout')-.35,S[9]['voice1']+.35;h=(f(nz(N),500,3000)*.006+(rng.random(N)<.0009)*rng.normal(0,.10,N))*np.clip((tt-a)/.03,0,1)*np.clip((b-tt)/.03,0,1);h=f(h,350,3200)
back[:,0]+=h;back[:,1]+=h
fade=np.clip((N/SR-tt)/.25,0,1)[:,None]
mixd=1.45*(back+v[:,None])
# limiteur doux
def limit(x,c=.70):
    p=np.max(np.abs(x),axis=1);from scipy.ndimage import maximum_filter1d,uniform_filter1d
    m=maximum_filter1d(p,481);g=np.minimum(1,c/np.maximum(m,1e-9));g=uniform_filter1d(g,481);return x*g[:,None]
mixd=limit(mixd)*fade
sf.write('audio.wav',mixd,SR,subtype='PCM_24');sf.write('back.wav',back*fade,SR,subtype='FLOAT')
hop=SR//30;e=np.array([np.sqrt((v[k*hop:(k+1)*hop]**2).mean()) for k in range(TL['frames'])]);TL['env10']=[round(float(z),3) for z in np.clip(e/max(1e-6,np.percentile(e[int(a*30):int(b*30)],97)),0,1)]
json.dump(TL,open('timeline.json','w'),ensure_ascii=False,indent=1)
vm=np.abs(v)>.01
def db(x):return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
for s_ in S:
    i,j=int(s_['voice0']*SR),int(s_['voice1']*SR);m=vm[i:j];print('scène %2d voix %.1f dB  fond %.1f dB  écart %.1f dB'%(s_['n'],db(v[i:j][m]),db(back[i:j][m]),db(v[i:j][m])-db(back[i:j][m])))
print('crête %.3f'%np.abs(mixd).max())

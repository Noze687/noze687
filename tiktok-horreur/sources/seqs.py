import sys,math,random;sys.path.insert(0,'src')
from seqlib import *
from math import sin,cos,pi
FPS=30
def sm(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def mx(a,b,t):return a+(b-a)*t
SEQ={}
def seq(name,n,f,**kw):SEQ[name]=(n,f,kw)
moon=(3,1.7,-.7,1.7,0,3)
BEDK=dict(sc='bed',ir=.30,irk=2.5,amb=.055,fog=0,win=.5)
HK=dict(sc='hall',irk=1.5,amb=.03,fog=.02,win=.5)
def ph(d,a):return d*2*pi/(3.4*sin(a))
def path(d,turn=1.1): # distance parcourue depuis z0 -> position en fin de parcours vers la porte (droite)
    return d
def walk_in(z0,v,amp,seed,sway=0,eyes=1,end=.75,headY=0,thin=1,lean=0):
    def f(i):
        t=i/FPS;d=v*t;z=z0-d
        u=sm(2.0,end,z);x=.95*u*u+sway*sin(d*2.2)*(1-u);yaw=pi-.95*u
        return line(**PC,figs=[fig(x,0 if z<1.55 else -.14*sm(1.5,1.75,z),max(z,end-.4),yaw,ph(d,amp)+seed,amp,lean,headY=headY,headP=.10,headR=.05*sin(d*2),seed=seed,eyes=eyes,thin=thin)])
    return f
seq('mon_in',150,walk_in(7.6,1.42,.34,1),**PO)
seq('tue_in',150,walk_in(5.6,1.02,.26,2,sway=.10,lean=.05),**PO)
seq('wed_walk',150,walk_in(10.8,1.25,.32,3),**PO)
C2=dict(cam=(0,1.5,-.35),bar=0)
def feet(z0,v,amp,yaw,seed):
    def f(i):
        d=v*i/FPS;z=z0-d if yaw>1 else z0+d
        return line(tgt=(0,.10,2.75),fov=30,**C2,figs=[fig(0,-.14,z,yaw,ph(d,amp)+.6,amp,seed=seed,eyes=0)])
    return f
seq('wed_feet',110,feet(4.3,.62,.26,pi,3),**PO)
def body(i):
    d=.75*i/FPS;return line(tgt=(0,1.02,3.0),fov=33,**C2,figs=[fig(0,-.14,4.3-d,pi,ph(d,.30),.30,seed=3,headP=.12)])
seq('wed_body',120,body,**PO)
def look(i):
    t=i/FPS;u=sm(.9,2.6,t);return line(cam=(0,1.5,-.35),tgt=(.12,1.28,1.2),fov=64,bar=.05,figs=[fig(.16,0,1.02,pi-1.05*(1-.10*u),0,0,.03,headY=.95*u,headP=.05+.02*u,headR=.10*u,seed=3)])
seq('wed_look',135,look,**PO)
def smile(i):
    t=i/FPS;u=sm(1.1,3.0,t);return line(cam=(0,1.5,-.35),tgt=(0,1.60,.7),fov=42,bar=.05,figs=[fig(.02,0,.62,pi-.12,0,0,.04,headY=.10,headP=.04-.04*u,headR=.05+.13*u,seed=3,smile=u,eyes=1.1)])
seq('wed_smile',165,smile,**PO)
# --- lundi 03:11, le vrai Adam sort
def out(i):
    t=i/FPS
    d=1.0*t+.42*t*t;amp=mx(.30,.55,sm(.5,2.2,t));z=.75+d;u=1-sm(.75,2.3,z);x=.9*u
    return line(**PC,figs=[fig(x,-.14*sm(1.45,1.7,z),z,-.75*u,3.4*d+1.2*sin(.2),amp,mx(.10,.24,sm(1,3,t)),headP=.35,arms=3 if t>1.4 else 0,seed=1,eyes=0)])
seq('out',150,out,**PO)
seq('out_feet',90,feet(2.45,.95,.34,0,1),**PO)
def cry(i):
    t=i/FPS;s=.012*sin(t*17)+.008*sin(t*29);d=.45*t
    return line(tgt=(0,1.12,2.6),fov=44,**C2,figs=[fig(.02*sin(t*2),-.14,2.2+d,.10*sin(t*1.3),ph(d,.2),.2,.20+s,headP=.42+2*s,arms=1,seed=1,eyes=0)])
seq('out_cry',110,cry,**PO)
def run(i):
    t=i/FPS;d=2.7*t;return line(tgt=(0,1.15,9),fov=30,**C2,figs=[fig(.10*sin(d)*(1-sm(4,9,d)),-.14,7.2+d,.10*sin(d*.7),d*3.1,.60,.24,headP=.2,arms=3,seed=1,eyes=0)])
seq('out_run',135,run,**{**PO,'ir':10})
seq('porch',1,lambda i:line(**PC),**PO)
# --- intérieurs
seq('house',1,lambda i:line((.4,1.5,0),(0,3.6,16),62,0,0,[(-.5,.8,-.6,.20,0,3)]),sc='house',ir=0,amb=.03,fog=.012,sky=.085,w=1080,h=1920)
seq('hall',1,lambda i:line((0,1.5,-1.1),(0,1.25,4),75,0,0,[(0,1.6,6.6,.30,.3,2)]),**{**HK,'ir':.8,'w':1080,'h':1920})
seq('living',1,lambda i:line((.6,1.5,-.8),(-.1,1.0,3.5),75,0,0,[(3,1.4,-.6,1.5,0,3)]),sc='living',ir=1.0,irk=1.5,amb=.04,fog=0,win=.4,w=1080,h=1920)
STL=[(-.05,3.9,7.6,3.4,.5,2)]
seq('stairs0',1,lambda i:line((.1,1.3,-1.6),(0,2.1,3),75,0,0,STL),sc='stairs',ir=.5,irk=1.5,amb=.03,fog=0,win=.7,w=1080,h=1920)
def climb(i):
    t=i/FPS;q=2.0+t*1.15;k=math.floor(q);y=.185*(k+sm(.25,.95,q-k)+1);z=1.2+.27*(q+.45)
    return line((.1,1.3,-1.6),(0,2.1,3),75,0,0,STL,[fig(-.05,y,z,0,q*pi,.42,.06,seed=1,eyes=0)])
seq('stairs',135,climb,sc='stairs',ir=.3,irk=1.5,amb=.025,fog=0,win=.7)
BC=((-1.5,1.9,.2),(-.05,.62,3.0),62)
seq('bed_empty',1,lambda i:line((-1.6,2.1,-.6),(.3,.7,2.9),70,0,.9,[moon]),**{**BEDK,'w':1080,'h':1920})
LY=lambda e=0:fig(-.30,.50,2.02,PI,0,0,0,pitch=-PI/2+.16,eyes=e,sit=1,seed=1)
seq('bed_lie',1,lambda i:line(*BC,0,.2,[moon],[LY()]),**{**BEDK,'duvet':1,'w':1080,'h':1920})
def bedin(i):
    t=i/FPS;d=.55*t;return line((1.2,1.75,.0),(-.7,.75,2.6),66,0,1.3,[moon,(-2.9,1.9,1.3,1.4,.3,2)],[fig(-1.35+.05*sin(t),0,1.25+d,.28,ph(d,.22),.22,.05,headP=.3,seed=1,eyes=.0)])
seq('bed_in',105,bedin,**BEDK)
# assis dans son lit, téléphone en main
def sitf(i):
    t=i/FPS;b=.006*sin(t*1.9);return line((.75,1.35,1.15),(-.22,.92,3.3),50,0,.2,[moon,(-.24,1.02,2.62,.085,.012,0)],[fig(-.28,-.24,3.42,PI,0,0,.10+b,headP=.42,pitch=-.32,arms=2,eyes=0,sit=1,seed=1)])
seq('bed_sit',150,sitf,**{**BEDK,'duvet':1,'ir':.12,'amb':.035})
seq('bed_pov',1,lambda i:line((-.2,1.25,3.3),(-1.35,1.0,1.0),72,0,.35,[moon,(-2.9,1.9,1.3,.9,.3,2)]),**{**BEDK,'duvet':1,'w':1080,'h':1920})
seq('door_low',1,lambda i:line((-.55,.42,1.45),(-2,.50,1.35),66,0,0,[moon]),**{**BEDK,'w':1080,'h':1920,'ir':.25})
def dorway(i):
    t=i/FPS;return line((.5,.95,3.4),(-2,1.05,1.3),58,0,-1.5,[(-3.0,2.2,1.35,3.2,.3,2)],[fig(-2.35,0,1.35,PI/2+.02*sin(t),0,0,.02,headR=.10,seed=2,eyes=.8*sm(1,2,t))])
def fdoor(i):
    t=i/FPS;return line((.15,1.45,2.2),(-.02,1.1,7),52,0,1.25*(1-sm(.3,2.9,t))**1.0,[(.3,2.6,10.5,5.0,.5,2)])
seq('fdoor',96,fdoor,**{**HK,'ir':.55})
def three(i):
    t=i/FPS;s=lambda k:.03*sin(t*.9+k*2)
    return line((0,1.5,-.9),(0,1.2,4),62,0,0,[(0,1.7,6.7,.9,.3,2)],[fig(-.42,0,2.3,PI+s(0)-.12,headR=.10,seed=1,eyes=sm(.2,.5,t)),fig(.40,0,3.5,PI+s(1)+.1,headR=-.14,seed=2,eyes=sm(1.0,1.3,t)),fig(-.12,0,4.9,PI+s(2),headR=.06,seed=3,eyes=sm(1.8,2.1,t))])
seq('three',150,three,**{**HK,'ir':.55})
# --- le vrai Adam à la porte
def tr(t,k):return .010*sin(t*23+k)+.007*sin(t*37+2*k)
AD=dict(thin=.70,dirt=1,seed=9)
def astand(i):
    t=i/FPS;return line(**PC,figs=[fig(.05+tr(t,0)*.6,0,1.42-.06*t,PI+.06,0,0,.13+tr(t,1),headP=.16,headR=.14,**AD)])
seq('ad_stand',150,astand,**PO)
def aclose(i):
    t=i/FPS;return line(cam=(0,1.5,-.35),tgt=(.02,1.06,1.1),fov=76,bar=.03,figs=[fig(.03+tr(t,0)*.5,0,1.12,PI+.08,0,0,.11+tr(t,1),headP=.12,headR=.12,**AD)])
seq('ad_close',150,aclose,**PO)
def amic(i):
    t=i/FPS;u=sm(0,1.6,t);return line(cam=(0,1.5,-.35),tgt=(.0,1.50,.6),fov=62,bar=.05,figs=[fig(.03+tr(t,0)*.4,0,mx(.80,.36,u),PI+.05,0,0,.16+tr(t,1)*.7,headP=.02,headR=.10+.04*sin(t*1.1),**AD)])
seq('ad_mic',210,amic,**PO)
# --- final : face au narrateur, le couloir noir derrière lui
def nar(kind):
    def f(i):
        t=i/FPS;b=.008*sin(t*2.4);F=[fig(-.10,0,1.30,PI+.05,0,0,.03+b,headP=.40-(.32*sm(.3,1.4,t) if kind==1 else .32 if kind==2 else 0),headY=0,arms=2,eyes=0,seed=1)]
        if kind==1:F.append(fig(.34,0,4.6,PI,headR=.08,seed=2,eyes=1.0*sm(1.0,1.25,t)))
        if kind==2:F+= [fig(.36,0,4.6,PI,headR=.08,seed=2,eyes=1),fig(.28,0,2.05-.0*t,PI+.10,headR=.20,lean=.05,seed=3,eyes=1.1*sm(.5,.7,t))]
        return line((0,1.50,-.15),(.02,1.38,3),50,0,0,[(-.10,1.20,.80,.16,.015,0),(0,1.7,6.7,.30,.3,2)],F)
    return f
for k in(0,1,2):seq('nar%d'%k,150,nar(k),**{**HK,'ir':.10,'amb':.022})
if __name__=='__main__':
    names=[a for a in sys.argv[1:] if not a.startswith('-')] or [k for k in SEQ if not os.path.isdir('frames/'+k)];prev='-p' in sys.argv
    for nme in names:
        n,f,kw=SEQ[nme];kw=dict(w=720,h=1280)|kw
        L=[f(i) for i in range(n)]
        if prev:
            L=[L[int(j*(n-1)/2)] for j in range(3)] if n>1 else L;kw.update(w=360,h=640)
        open(f'seq/{nme}.txt','w').write("\n".join(L)+"\n");a=' '.join(f'{k}={v}' for k,v in kw.items())
        os.makedirs(f'frames/{nme}',exist_ok=True)
        o=f'bg/p_{nme}_%02d.png' if prev else f'-q:v 2 frames/{nme}/%04d.jpg'
        subprocess.run(f'./rt seq=seq/{nme}.txt {a} out=- | ffmpeg -v error -y -f image2pipe -c:v ppm -i - {o}',shell=True,check=True)
        print(nme,n,flush=True)

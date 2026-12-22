import math,subprocess,os
PI=math.pi
def fig(x=0,y=0,z=3,yaw=PI,phase=0,amp=0,lean=0,headY=0,headP=0,headR=0,thin=1,pitch=0,smile=0,eyes=1,dirt=0,arms=0,seed=0,sit=0):
    return [x,y,z,yaw,phase,amp,lean,headY,headP,headR,thin,pitch,smile,eyes,dirt,arms,seed,sit]
def line(cam,tgt,fov,bar=0,door=0,lights=(),figs=()):
    v=[door,*cam,*tgt,fov,bar,len(lights)]
    for l in lights:v+=list(l)
    v.append(len(figs))
    for f in figs:v+=f
    return "F "+" ".join("%.5f"%a for a in v)
PC=dict(cam=(0,1.50,-.35),tgt=(0,1.02,2.2),fov=88,bar=.10)      # caméra de la sonnette
PO=dict(sc='porch',ir=2.6,irk=1.2,fog=.055,amb=.012,sky=.012,expo=1.0)

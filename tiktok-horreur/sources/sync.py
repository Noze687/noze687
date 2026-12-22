# Décalage sous-titre / voix mesuré sur l'onde : pour chaque sous-titre précédé d'un silence, attaque réelle vs apparition (arrondie à l'image).
# Pour les autres : mots horodatés par Whisper (asr.json).
import sys,json,numpy as np,soundfile as sf,math
sys.path.insert(0,'src')
TL=json.load(open('timeline.json'));v,SR=sf.read('voice.wav');hop=240
e=np.sqrt(np.maximum(np.convolve(v*v,np.ones(480)/480,'same')[::hop],1e-12));t=np.arange(len(e))*hop/SR
def onset(a):
    i=int(a*SR/hop);lo,hi=max(0,i-60),i+60;pk=e[i:i+80].max();sil=e<pk*.06;
    k=None
    for j in range(lo,hi):
        if not sil[j] and sil[max(0,j-12):j].all():
            if k is None or abs(t[j]-a)<abs(t[k]-a):k=j
    return None if k is None else t[k]
def measure():
    out=[]
    for c in TL['subs']:
        shown=math.ceil(c['a']*30-1e-4)/30;w=TL['scenes'][c['scene']-1]['words'];i=c['i0'];o=onset(c['a']) if i==0 or w[i]['a']-w[i-1]['b']>.10 else None;out.append((c['scene'],c['text'],shown,None if o is None else shown-o))
    return out
if __name__=='__main__':
    M=measure();m=[x for x in M if x[3] is not None];print(len(M),'sous-titres,',len(m),'mesurables sur attaque ; max |décalage| %.3f s'%max(abs(x[3]) for x in m))
    for x in M:
        if x[3] is not None and abs(x[3])>.08:print('  ',x[0],x[1],'%.3f'%x[3])
    json.dump(M,open('sync.json','w'),ensure_ascii=False)

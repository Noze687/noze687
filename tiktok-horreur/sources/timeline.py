# Assemble les prises (voix/scene_XX.wav + .json) en timeline.json + voice.wav
import json,sys,numpy as np,soundfile as sf
sys.path.insert(0,'src');from script import *
SR=48000
PRE={1:.40,2:.75,3:.85,4:.85,5:.75,6:.8,7:.85,8:.85,9:1.6,10:2.95,11:.95}   # silence de voix avant chaque scène
BELL=1.65 # la sonnette retentit 1,65 s après la fin de la scène 9
def snap(W,a):
    # recale le début des mots qui suivent un silence (>=0,12 s) sur l'attaque réelle de l'onde
    hop=240;e=np.sqrt(np.maximum(np.convolve(a*a,np.ones(480)/480,'same')[::hop],1e-12))
    for k,w in enumerate(W):
        i=int(w['a']*SR/hop);pk=e[i:i+80].max();sil=e<pk*.06;best=None
        for j in range(max(0,i-60),min(len(e),i+60)):
            if not sil[j] and j>=24 and sil[j-24:j].all() and (best is None or abs(j-i)<abs(best-i)):best=j
        if best is not None and abs(best*hop/SR-w['a'])<=.2 and best*hop/SR<w['b']-.03 and (k==0 or best*hop/SR>=W[k-1]['b']-.03):w['a']=best*hop/SR
    return W
def build(d='voix'):
    t=0;S=[];pos=[]
    for n in range(1,12):
        j=json.load(open(f'{d}/scene_{n:02d}.json'));a,sr=sf.read(f'{d}/scene_{n:02d}.wav');assert sr==SR
        j['words']=snap(j['words'],a);t+=PRE[n];S.append(dict(n=n,voice0=t,voice1=t+len(a)/SR,words=[dict(w=w['w'],a=t+w['a'],b=t+w['b']) for w in j['words']]))
        assert [w['w'] for w in j['words']]==words(ORIG[n]),n
        pos.append((t,a));t+=len(a)/SR
    trois=S[-1]['words'][-1]
    X=dict(trois=trois['a'],count3=trois['b']+1.0,count4=trois['b']+2.2,part2=trois['b']+3.9);X['end']=X['part2']+2.1
    X['bell']=S[8]['voice1']+BELL
    for i,s in enumerate(S):
        s['t0']=0 if i==0 else (S[i-1]['voice1']+s['voice0'])/2 if s['n'] not in(9,10) else (S[i-1]['voice1']+.45 if s['n']==9 else X['bell'])
    for i,s in enumerate(S):s['t1']=S[i+1]['t0'] if i<10 else X['end']
    N=round(X['end']*30);X['end']=N/30
    subs=[]
    for s in S:
        for c in chunks(s['n']):
            w=s['words'];subs.append(dict(scene=s['n'],text=c['text'],a=w[c['i0']]['a'],wb=w[c['i1']-1]['b'],i0=c['i0'],i1=c['i1']))
    for i,c in enumerate(subs):
        nx=subs[i+1]['a'] if i+1<len(subs) else 1e9
        c['b']=min(nx,c['wb']+.35) if nx-c['wb']>.5 else nx
    json.dump(dict(frames=N,scenes=S,subs=subs,ev=X),open('timeline.json','w'),ensure_ascii=False,indent=1)
    v=np.zeros(int(N/30*SR)+1)
    for p,a in pos:i=int(p*SR);v[i:i+len(a)]+=a
    sf.write('voice.wav',v,SR,subtype='FLOAT');return S,X
if __name__=='__main__':
    S,X=build(*sys.argv[1:]);print('durée %.2f'%X['end']);print(X)

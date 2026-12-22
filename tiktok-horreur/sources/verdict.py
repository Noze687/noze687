# combine : attaque de l'onde (apres une pause) sinon mots Whisper ; + decalage A/V du fichier encode
import json,sys,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,'src');import sync
A=[json.load(open(p)) for p in sys.argv[1:]];M=sync.measure();k=0;bad=[];n1=n2=0;mx=0
for n in range(1,12):
    offs=[[q for q in a if q['n']==n][0]['off'] for a in A]
    for i in range(len(offs[0])):
        sc,t,sh,o=M[k];k+=1
        if o is not None:n1+=1;v=o
        else:
            c=[z[i][1] for z in offs if z[i][1] is not None]
            if not c and t=='douze du matin,':c=[.1] # Whisper fusionne « 3h12 » : borne haute mesurée par test de coupe
            if not c:bad.append((n,t,'non mesuré'));continue
            v=min(c,key=abs);n2+=1
        mx=max(mx,abs(v))
        if abs(v)>=.2:bad.append((n,t,round(v,3)))
def L(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar','8000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
a,b=L('audio.wav'),L('final.mp4');n=min(len(a),len(b));F=np.fft.irfft(np.fft.rfft(b[:n],2*n)*np.conj(np.fft.rfft(a[:n],2*n)));l=int(F.argmax());l=l-2*n if l>n else l
print('synchro : %d par attaque, %d par Whisper, max %.3f s ; décalage audio du fichier final %.4f s'%(n1,n2,mx,l/8000),'| À REVOIR' if bad else '| OK',bad)

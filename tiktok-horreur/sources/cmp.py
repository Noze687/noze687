import glob,subprocess,numpy as np,pyworld as pw,soundfile as sf
for p in sorted(glob.glob('cmp/*.mp3')):
    w=p[:-3]+'wav';
    if subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ar','24000','-ac','1',w]).returncode:continue
    x,sr=sf.read(w);f0,t=pw.harvest(x,sr,f0_floor=55,f0_ceil=350);v=f0[f0>0];S=np.abs(np.fft.rfft(x))**2;fr=np.fft.rfftfreq(len(x),1/sr);c=(S*fr).sum()/S.sum()
    print('%-34s durée %.2f  F0 médiane %.0f Hz  étendue p10-p90 %.1f demi-tons  centroïde %.0f Hz'%(p[4:-4],len(x)/sr,np.median(v),12*np.log2(np.percentile(v,90)/np.percentile(v,10)),c))

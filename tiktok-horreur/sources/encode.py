import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor
T=json.load(open('timeline.json'));N=T['frames'];os.makedirs('scenes',exist_ok=True)
assert len([f for f in os.listdir('out') if f.endswith('.jpg')])==N
V='-c:v libx264 -preset veryfast -crf 21 -maxrate 4000k -bufsize 8M -profile:v high -pix_fmt yuv420p -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -r 30 -g 60 -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart'
def enc(a,b,o):subprocess.run(f'ffmpeg -v error -y -framerate 30 -start_number {a} -i out/%05d.jpg -ss {a/30:.6f} -i audio.wav -frames:v {b-a} -t {(b-a)/30:.6f} -map 0:v -map 1:a {V} {o}',shell=True,check=True)
J=[(round(s['t0']*30),round(s['t1']*30),f"scenes/scene_{s['n']:02d}.mp4") for s in T['scenes']];json.dump([j[:2] for j in J],open('scenes/bornes.json','w'))
with ThreadPoolExecutor(3) as p:list(p.map(lambda j:enc(*j),J+[(0,N,'final.mp4')]))
print('ok',os.path.getsize('final.mp4')/1e6,'Mo')

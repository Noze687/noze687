// node render.js outdir "f1,f2,..." | a-b   [meta]
const{chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
(async()=>{const[,,out,spec,meta]=process.argv;const root=process.cwd();fs.mkdirSync(out,{recursive:true});
 const srv=http.createServer((q,r)=>{const p=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(p,(e,d)=>{if(e){if(!p.includes('favicon'))console.error('404',p,e.code);r.writeHead(404);r.end()}else{r.writeHead(200,{'content-type':p.endsWith('.html')?'text/html':p.endsWith('.jpg')?'image/jpeg':p.endsWith('.json')?'application/json':'font/woff2','cache-control':'max-age=9999'});r.end(d)}})}).listen(0);
 const port=srv.address().port;const b=await chromium.launch();let L;const mk=async()=>{const p=await b.newPage();p.on('pageerror',e=>console.error('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.error('CON',m.text())});await p.goto(`http://localhost:${port}/src/page.html`);const i=await p.evaluate(()=>init());return[p,i]};
 const[p0,info]=await mk();if(spec.includes('-')){const[a,z]=spec.split('-').map(Number);L=[];for(let i=a;i<Math.min(z,info.n);i++)L.push(i)}else L=spec.split(',').map(Number).filter(i=>i<info.n);
 const K=Math.min(4,L.length),ps=[p0];while(ps.length<K)ps.push((await mk())[0]);let k=0;const M=[];
 await Promise.all(ps.map(async p=>{for(;;){const i=k++;if(i>=L.length)return;const f=L[i];const r=await p.evaluate(([f,m])=>frame(f,m),[f,!!meta]);if(meta)M[i]=r;else fs.writeFileSync(`${out}/${String(f).padStart(5,'0')}.jpg`,Buffer.from(r,'base64'))}}));
 if(meta)fs.writeFileSync(`${out}/meta.json`,JSON.stringify({info,M}));await b.close();srv.close();console.log('ok',L.length)})();

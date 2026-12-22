// Petit moteur SDF (raymarching) : décors + silhouettes, rendu façon caméra infrarouge.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <map>
#include <algorithm>
#include <omp.h>
using namespace std;
typedef float F;
struct V{F x,y,z; V(F a=0,F b=0,F c=0):x(a),y(b),z(c){} };
static inline V operator+(V a,V b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V operator-(V a,V b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V operator*(V a,F s){return V(a.x*s,a.y*s,a.z*s);} static inline F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline F len(V a){return sqrtf(dot(a,a));} static inline V norm(V a){return a*(1.f/(len(a)+1e-9f));}
static inline F cl(F x,F a=0,F b=1){return x<a?a:(x>b?b:x);} static inline F mix(F a,F b,F t){return a+(b-a)*t;} static inline V mixv(V a,V b,F t){return a+(b-a)*t;}
static inline F ss(F a,F b,F x){F t=cl((x-a)/(b-a));return t*t*(3-2*t);}
static inline F smin(F a,F b,F k){F h=cl(.5f+.5f*(b-a)/k);return mix(b,a,h)-k*h*(1-h);}
static inline F hsh(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777215.f;}
static F noise(V p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);F a=p.x-x,b=p.y-y,c=p.z-z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 F r=0;for(int i=0;i<8;i++){int X=i&1,Y=(i>>1)&1,Z=i>>2;r+=hsh(x+X,y+Y,z+Z)*(X?a:1-a)*(Y?b:1-b)*(Z?c:1-c);}return r;}
static F fbm(V p,int o=4){F s=0,a=.5;for(int i=0;i<o;i++){s+=a*noise(p);p=p*2.03f+V(11.3,7.1,3.7);a*=.5;}return s;}
static inline F box(V p,V b,F r=0){V q(fabsf(p.x)-b.x+r,fabsf(p.y)-b.y+r,fabsf(p.z)-b.z+r);V m(max(q.x,0.f),max(q.y,0.f),max(q.z,0.f));return len(m)+min(max(q.x,max(q.y,q.z)),0.f)-r;}
static inline F cone(V p,V a,V b,F r1,F r2){V pa=p-a,ba=b-a;F h=cl(dot(pa,ba)/(dot(ba,ba)+1e-9f));return len(pa-ba*h)-mix(r1,r2,h);}
static inline F ell(V p,V r){V k(p.x/r.x,p.y/r.y,p.z/r.z);F k0=len(k);V k2(k.x/r.x,k.y/r.y,k.z/r.z);F k1=len(k2);return k0<1e-4f?-min(r.x,min(r.y,r.z)):k0*(k0-1)/k1;}
static inline V rx(V p,F a){F c=cosf(a),s=sinf(a);return V(p.x,c*p.y-s*p.z,s*p.y+c*p.z);} static inline V ry(V p,F a){F c=cosf(a),s=sinf(a);return V(c*p.x+s*p.z,p.y,-s*p.x+c*p.z);} static inline V rz(V p,F a){F c=cosf(a),s=sinf(a);return V(c*p.x-s*p.y,s*p.x+c*p.y,p.z);}
map<string,F> P; static F G(const char*k,F d){auto i=P.find(k);return i==P.end()?d:i->second;}
struct Hit{F d;int m;}; static inline void U(Hit&h,F d,int m){if(d<h.d){h.d=d;h.m=m;}}

// ---------------- Silhouette humaine ----------------
struct Fig{ V pos;F yaw=0,phase=0,amp=0,lean=0,headY=0,headP=0,headR=0,thin=1,pitch=0,smile=0,eyes=1,dirt=0,armAmp=.5;int arms=0;F seed=0;bool sit=false;
 V hip[2],kn[2],an[2],sh[2],el[2],wr[2],fd[2];V pel,che,nk,hd;V c;F R;F footP[2];
 V toL(V p)const{V q=p-pos;q=ry(q,-yaw);if(pitch!=0){q.y-=.0f;q=rx(q,-pitch);}return q;}
 V toW(V q)const{if(pitch!=0)q=rx(q,pitch);return ry(q,yaw)+pos;}
 V dirW(V q)const{if(pitch!=0)q=rx(q,pitch);return ry(q,yaw);}
 void build(){
  F miny=9;V ax[2];
  for(int s=0;s<2;s++){F ph=phase+(s?M_PI:0);F ha=amp*sinf(ph);F kf=amp*1.5f*max(0.f,cosf(ph))*.9f+.06f*(amp>0?1:0);
   F sx=s?.095f:-.095f;hip[s]=V(sx*thin,0,0);kn[s]=hip[s]+V(0,-cosf(ha),sinf(ha))*.43f;F la=ha-kf;an[s]=kn[s]+V(0,-cosf(la),sinf(la))*.42f;
   F fp=la*.55f;fd[s]=norm(V(s?.12f:-.12f,-sinf(-fp)*1.f,cosf(fp)));footP[s]=fp;miny=min(miny,min(an[s].y-.05f,an[s].y+fd[s].y*.17f-.03f));}
  F py=sit?0.95f:-miny;for(int s=0;s<2;s++){hip[s].y+=py;kn[s].y+=py;an[s].y+=py;}
  pel=V(0,py+.03f,0);auto T=[&](V q){return rx(q,lean)+pel;};
  F tw=.10f*sinf(phase)*(amp>0?1:0);
  che=T(V(0,.36f,0));nk=T(V(0,.55f,.0f));hd=nk+rx(V(0,.137f,.025f),lean*.6f);
  for(int s=0;s<2;s++){F q=s?1:-1;sh[s]=T(V(q*.165f*(.45f+.55f*thin),.425f,q*tw*.3f));F sw=-amp*armAmp*sinf(phase+(s?M_PI:0));
   V u,f;if(arms==0){u=norm(V(q*.13f,-1,sw*1.0f-.02f));f=norm(V(q*.02f,-1,sw*1.1f+.16f+amp*.35f));}
   else if(arms==1){u=norm(V(q*-.05f,-.62f,.78f));f=norm(V(-q*.52f,.98f,.16f));} // mains au visage
   else if(arms==2){u=norm(V(q*.10f,-.93f,.35f));f=norm(V(-q*.56f,.16f,.9f));}   // téléphone
   else {u=norm(V(q*.45f,-.8f,.35f));f=norm(V(q*.1f,-.2f+.5f*sw,1));}           // course
   if(arms!=0){u=rx(u,lean*.8f);f=rx(f,lean*.8f);}
   el[s]=sh[s]+u*.285f;wr[s]=el[s]+f*.25f;ax[s]=f;hdv[s]=f;}
  c=toW(V(0,(py+.55f)*.62f,.05f));R=1.25f;}
 V hdv[2];
 V headL(V q)const{V h=q-hd;h=ry(h,-headY);h=rx(h,-headP);h=rz(h,-headR);return h;}
 V eyeW(int s)const{V e(s?.033f:-.033f,.018f,.088f);e=rz(e,headR);e=rx(e,headP);e=ry(e,headY);return toW(e+hd);}
 V headF()const{V e(0,0,1);e=rx(e,headP);e=ry(e,headY);return dirW(e);}
 Hit map(V pw,bool fine)const{V p=toL(pw);Hit h{9,0};
  F t=thin;
  // buste
  V a=pel,b=che;V q=p;q.z=(p.z-mix(a.z,b.z,cl((p.y-a.y)/(b.y-a.y))))*1.35f+mix(a.z,b.z,cl((p.y-a.y)/(b.y-a.y)));
  F tor=cone(q,a,b-V(0,.04f,0),.140f*t,.152f*t);tor=smin(tor,min(cone(p,sh[0],nk-V(0,.045f,0),.058f*t,.052f*t),cone(p,sh[1],nk-V(0,.045f,0),.058f*t,.052f*t)),.06f);U(h,cone(p,nk-V(0,.07f,0),nk+V(0,.07f,.01f),.054f*mix(1,t,.6f),.050f*mix(1,t,.6f)),6);tor=smin(tor,cone(p,nk-V(0,.075f,-.004f),nk-V(0,.045f,0),.078f*t,.066f*t),.04f);
  if(!sit)tor=smin(tor,cone(q,a-V(0,.11f,0),a,.176f*t,.146f*t),.05f);
  F fold=fine?.016f*(noise(V(p.x*16,p.y*3.2f,p.z*16)+V(seed,0,0))-.5f)+.010f*(noise(V(p.x*8+p.y*9,p.y*15,p.z*9)+V(seed,5,0))-.5f):0;
  F cl0=tor;
  for(int s=0;s<2;s++){F ar=cone(p,sh[s],el[s],.060f*t,.050f*t);ar=smin(ar,cone(p,el[s],wr[s],.050f*t,.046f*t),.05f);cl0=smin(cl0,ar,.035f);
   V w=wr[s],dv=hdv[s];V hc=w+dv*.085f;F hn=cone(p,w-dv*.02f,hc,.026f,.034f);
   if(hn<.12f){V side=norm(cross(dv,V(0,0,1)+V(.01f,.3f,0)));V fdn=norm(dv+V(0,arms==1?.1f:0,arms==2?.25f:.12f));for(int k=0;k<4;k++){V o=hc+side*((k-1.5f)*.018f);hn=smin(hn,cone(p,o,o+fdn*(.075f-.008f*fabsf(k-1.4f)),.0095f,.0075f),.012f);}
    hn=smin(hn,cone(p,w+dv*.03f+side*.025f,w+dv*.085f+side*.055f,.012f,.009f),.015f);}
   U(h,hn,2);}
  if(!sit)for(int s=0;s<2;s++){V k=kn[s],n=an[s];V n2=mixv(k,n,.86f);
   F lg=cone(p,hip[s],k,.094f*t,.076f*t);lg=smin(lg,cone(p,k,n2,.076f*t,.076f*t),.07f);cl0=smin(cl0,lg,.05f);
   F ft=cone(p,mixv(k,n,.7f),n,.040f,.036f);V heel=n+V(0,-.028f,-.03f);V ball=n+fd[s]*.125f+V(0,-.030f,0);ft=smin(ft,cone(p,heel,ball,.036f,.032f),.035f);ft=smin(ft,cone(p,n,ball,.034f,.026f),.03f);
   if(ft<.15f){V side=norm(cross(V(0,1,0),fd[s]));F in=s?-1:1;for(int k2=0;k2<5;k2++){F o=(k2-2)*.0165f*in*-1;F l=.045f-.006f*k2;V tb=ball+side*o+V(0,-.006f,0);ft=smin(ft,cone(p,tb,tb+fd[s]*l,k2==0?.0155f:.0115f,k2==0?.0145f:.0095f),.010f);}}
   U(h,ft,2);}
  U(h,cl0+fold,1);
  if(arms==2){V m=(wr[0]+wr[1])*.5f+V(0,.075f,.075f);V e=rx(p-m,.75f);U(h,box(e,V(.038f,.078f,.005f),.004f),5);}
  // tête
  V e=headL(p);F hb=len(e)-.16f;if(hb>.12f)U(h,hb,3);else{F hd_=ell(e-V(0,.02f,-.01f),V(.076f,.105f,.094f));hd_=smin(hd_,ell(e-V(0,-.055f,.022f),V(.052f,.058f,.060f)),.04f);
   hd_=smin(hd_,ell(e-V(0,-.018f,.092f),V(.013f,.026f,.018f)),.02f);
   for(int s=0;s<2;s++)hd_=smin(hd_,ell(e-V(s?.078f:-.078f,-.005f,-.008f),V(.009f,.027f,.018f)),.012f);
   U(h,hd_,3);F hr=ell(e-V(0,.042f,-.020f),V(.084f,.100f,.100f));hr=max(hr,-(e.y-(e.z>0?.035f+.25f*e.z:.035f+1.7f*e.z)));if(fine)hr+=.012f*(noise(e*60.f+V(seed,0,0))-.5f)+.010f*(noise(e*24.f)-.5f);U(h,hr,4);}
  return h;}
 F albedo(V pw,int m)const{V p=toL(pw);F d=dirt>0?ss(.42f,.62f,fbm(p*7.f+V(seed,3,1)))*dirt:0;F a;
  if(m==1){F s;bool leg=p.y<pel.y-.10f&&!sit;s=leg?p.x*52:p.x*52;a=.23f+.13f*ss(-.2f,.2f,sinf(s*1.55f));if(p.y>pel.y&&fabsf(p.x)<.006f&&p.z>0)a*=.6f;}
  else if(m==2)a=.46f;else if(m==6)a=.26f;else if(m==5)a=.03f;else if(m==4)a=.045f;
  else{V e=headL(p);F face=ss(-.075f,-.005f,e.z);a=mix(.24f,.018f,face);// visage noyé dans l'ombre
   if(smile>0){F yy=e.y+.062f-9.f*e.x*e.x*smile;F th=.0055f*smile*(1-ss(.026f,.040f,fabsf(e.x)));if(e.z>.03f&&fabsf(yy)<th&&fabsf(e.x)<.040f*smile)a=.20f*(.75f+.25f*(fabsf(fmodf(fabsf(e.x),.0095f)-.00475f)<.004f));}}
  return a*(1-.80f*d);}
};
vector<Fig> figs;

// ---------------- Décors ----------------
enum{PORCH,HALL,STAIRS,BED,LIVING,HOUSE,FOREST};int SC=PORCH;F doorA=0;F duvet=0,gap=0;
struct Tree{F x,z,r,lx,lz;int s;};vector<Tree> trees;
void initTrees(){srand(7);for(int i=0;i<95;i++){Tree t;t.z=11.5f+20*powf((i+.5f)/95,1.0f);t.x=((hsh(i,3,1)*2-1))*(5.0f+t.z*.75f);if(SC==PORCH&&fabsf(t.x)<.9f&&t.z<17)t.x+=t.x>0?1.6f:-1.6f;t.r=.10f+.16f*hsh(i,5,2);t.lx=(hsh(i,7,3)-.5f)*.12f;t.lz=(hsh(i,8,3)-.5f)*.1f;t.s=i;trees.push_back(t);}}
F treeSD(V p){F d=99;for(auto&t:trees){F dx=p.x-t.x,dz=p.z-t.z;F q=sqrtf(dx*dx+dz*dz)-t.r-2.2f;if(q>d||q>2.5f){d=min(d,max(q,.5f));continue;}
  F y=p.y;dx-=t.lx*y+.10f*sinf(y*.8f+t.s);dz-=t.lz*y;F r=t.r*(1-.055f*y)+.12f*expf(-y*3.f)*t.r*4;d=min(d,(sqrtf(dx*dx+dz*dz)-r)*.85f);
  for(int k=0;k<5;k++){F h=2.0f+k*.75f+hsh(t.s,k,9)*.5f;F an=hsh(t.s,k,4)*6.283f;V a(t.x+t.lx*h+.10f*sinf(h*.8f+t.s),h,t.z+t.lz*h);V b=a+V(cosf(an)*1.5f,.75f+hsh(t.s,k,6)*.5f,sinf(an)*1.5f);d=min(d,cone(p,a,b,.045f,.010f)*.9f);}}
  return d;}
F groundP(F x,F z){return z<1.55f?.0f:-.14f;}
Hit scene(V p){Hit h{50,0};
 if(SC==PORCH||SC==FOREST){F gy=-.14f+.04f*(noise(V(p.x*1.1f,0,p.z*1.1f))-.5f)*ss(.8f,1.6f,fabsf(p.x));F g=p.y-gy;if(g<.25f&&fabsf(p.x)>.72f){F bl=noise(V(p.x*26,0,p.z*26));g-=.055f*bl*bl*ss(.72f,.9f,fabsf(p.x));}U(h,g*.75f,fabsf(p.x)<.75f&&p.z<10.5f?11:10);
  if(SC==PORCH){U(h,box(p-V(0,-.12f,.4f),V(2.6f,.12f,1.15f),.015f),12);
   // poteau + rambarde
   U(h,box(p-V(-1.02f,1.4f,1.42f),V(.055f,1.6f,.055f),.01f),13);U(h,box(p-V(-1.9f,.92f,1.42f),V(.88f,.035f,.04f),.01f),13);
   if(p.x<-.9f&&p.z<1.8f){F xx=p.x+1.9f;F k=roundf(xx/.13f);k=cl(k,-6,6);U(h,box(V(xx-k*.13f,p.y-.45f,p.z-1.42f),V(.016f,.46f,.016f)),13);}
   // clôture et portail ouvert
   if(p.z>7){V q=p-V(0,0,9.2f);F ax=fabsf(q.x);if(ax>.7f){F k=max(roundf((ax-.9f)/.17f),0.f);k=min(k,40.f);U(h,box(V(ax-.9f-k*.17f,q.y-.38f,q.z),V(.045f,.55f+.02f*hsh(k,q.x>0,2),.012f),.005f),14);U(h,box(V(ax-4.2f,q.y-.15f,q.z+.03f),V(3.4f,.035f,.015f)),14);U(h,box(V(ax-4.2f,q.y-.65f,q.z+.03f),V(3.4f,.035f,.015f)),14);}U(h,box(V(ax-.78f,q.y-.45f,q.z),V(.06f,.72f,.06f),.01f),14);}
   // buissons
   for(int i=0;i<6;i++){V c((i&1?1:-1)*(1.55f+.5f*hsh(i,1,1)),.12f,3.f+i*.95f);F d=len(p-c)-.52f;if(d<.35f)d+=.28f*(fbm(p*7.f)-.45f)+.10f*(noise(p*28.f)-.5f);U(h,d*.6f,15);}}
  if(p.z>7)U(h,treeSD(p),16);else h.d=min(h.d,max(.4f,(8.5f-p.z)*.9f+0.f));
  return h;}
 if(SC==HALL){ // couloir : x±.85, y 0..2.5, z -1..7 ; porte d'entrée au fond
  U(h,p.y,20);U(h,2.5f-p.y,21);F wx=.85f-fabsf(p.x);U(h,wx,22);U(h,p.z+1.5f,22);
  F wall=7-p.z;F op=box(p-V(0,1.03f,7),V(.45f,1.03f,.3f));U(h,max(wall,-op),22);
  V q=p-V(-.45f,1.03f,7.02f);q=ry(q,-doorA);q=q-V(.45f,0,0);F dr=box(q,V(.44f,1.02f,.025f),.005f);dr=max(dr,-box(q-V(0,.55f,0),V(.24f,.26f,.1f)));for(int k=-1;k<=1;k+=2)dr=max(dr,-box(q-V(k*.19f,-.45f,-.03f),V(.14f,.36f,.012f)));U(h,dr,23);U(h,box(q-V(0,.55f,0),V(.24f,.012f,.01f)),23);U(h,box(q-V(0,.55f,0),V(.012f,.26f,.01f)),23);U(h,len(q-V(.36f,-.05f,-.06f))-.030f,24);
  for(int s=0;s<2;s++)for(int k=0;k<2;k++){V c(s?.85f:-.85f,1.02f,2.2f+k*2.6f+s*.7f);V e=p-c;F fr=max(box(e,V(.035f,1.07f,.50f)),-box(e,V(.2f,1.02f,.44f)));U(h,fr,23);F pn=box(e,V(.012f,1.02f,.44f));for(int j=-1;j<=1;j+=2)pn=max(pn,-box(e-V(s?-.012f:.012f,j*.48f,0),V(.008f,.38f,.30f)));U(h,pn,23);U(h,len(e-V(s?-.05f:.05f,-.05f,.36f))-.026f,24);}
  for(int k=0;k<2;k++){V e=p-V(k?.84f:-.84f,1.55f,k?1.7f:3.6f);U(h,box(e,V(.018f,.24f,.18f)),24);U(h,box(e,V(.022f,.19f,.13f)),25);}
  U(h,max(fabsf(p.x)-.42f,fabsf(p.y-.008f)-.008f),26);U(h,box(V(fabsf(p.x)-.85f,p.y-.06f,p.z-3),V(.014f,.06f,4.f)),23);
  return h;}
 if(SC==STAIRS){ // escalier montant vers +z
  U(h,p.y,20);F wl=p.x+.75f;U(h,wl,22);U(h,2.2f-p.x,22);U(h,8.2f-p.z,22);U(h,p.z+2.5f,22);U(h,5.2f-p.y,21);
  F win=box(p-V(-.05f,4.0f,8.2f),V(.42f,.55f,.3f));if(h.m==22&&p.z>7)h.d=max(8.2f-p.z,-win);U(h,box(p-V(-.05f,4.0f,8.2f),V(.018f,.55f,.02f)),23);U(h,box(p-V(-.05f,4.0f,8.2f),V(.42f,.018f,.02f)),23);
  F z=p.z-1.2f;F k=cl(floorf(z/.27f),0,13);F st=99;for(int i=-1;i<=1;i++){F kk=cl(k+i,0,13);F y=(kk+1)*.185f;st=min(st,box(p-V(0,y*.5f,1.2f+kk*.27f+.135f),V(.75f,y*.5f,.136f),.004f));st=min(st,box(p-V(0,y-.012f,1.2f+kk*.27f+.12f),V(.77f,.014f,.15f),.006f));}U(h,st,27);
  U(h,box(p-V(0,14*.185f*.5f,1.2f+14*.27f+1.7f),V(2.4f,14*.185f*.5f,1.7f)),20);
  F kb=cl(roundf((z-.135f)/.27f),0,13);F yb=(kb+1)*.185f;U(h,cone(p,V(.70f,yb,1.335f+kb*.27f),V(.70f,yb+.88f,1.335f+kb*.27f),.016f,.016f),23);U(h,cone(p,V(.70f,1.08f,1.25f),V(.70f,14*.185f+.88f,1.2f+13.5f*.27f),.035f,.035f),23);U(h,box(p-V(.70f,.62f,1.12f),V(.055f,.62f,.055f),.01f),23);
  for(int i=0;i<3;i++){V e=p-V(-.74f,1.9f+i*.75f,2.0f+i*1.1f);U(h,box(e,V(.018f,.22f,.17f)),24);}
  return h;}
 if(SC==BED){
  if(p.x>2.15f){h.d=.15f;h.m=0;return h;}U(h,p.y,20);U(h,2.6f-p.y,21);U(h,4.2f-p.z,22);U(h,p.z+1.0f,22);
  F wl=2.f+p.x;F op=box(p-V(-2.f,1.03f,1.35f),V(.4f,1.03f,.46f));U(h,max(wl,-op),22);U(h,p.x+3.2f,22);
  {V q=p-V(-2.f,1.03f,1.80f);q=ry(q,doorA);q=q-V(0,0,-.45f);F d=box(q,V(.022f,1.02f,.44f));for(int k=-1;k<=1;k+=2)d=max(d,-box(q-V(.022f,k*.48f,0),V(.008f,.38f,.30f)));U(h,d,23);}
  {V e=p-V(-2.f,1.05f,1.35f);U(h,max(box(e,V(.035f,1.09f,.53f)),-box(e,V(.2f,1.05f,.46f))),23);}
  F wr=2.f-p.x;F wi=box(p-V(12.f,1.5f,1.9f),V(10.4f,p.x>2.15f?20.f:.65f,p.x>2.15f?20.f:.6f));U(h,max(wr,-wi),22);{V e=p-V(2.02f,1.5f,1.9f);U(h,box(e,V(.02f,.65f,.02f)),23);U(h,box(e,V(.02f,.02f,.6f)),23);U(h,max(box(e+V(.03f,0,0),V(.03f,.71f,.66f)),-box(e,V(.2f,.65f,.6f))),23);}
  F wv=.05f*sinf(p.z*26)+.02f*sinf(p.z*61);for(int k=-1;k<=1;k+=2)U(h,box(p-V(1.86f+wv,1.35f,1.9f+k*.86f),V(.02f,1.15f,.24f),.01f)*.6f,28);
  U(h,box(p-V(.1f,.18f,2.85f),V(.88f,.16f,1.15f),.02f),24);U(h,box(p-V(.1f,.42f,2.85f),V(.85f,.12f,1.10f),.06f),28);U(h,box(p-V(.1f,.62f,4.08f),V(.92f,.62f,.05f),.02f),24);
  for(int k=-1;k<=1;k+=2){V e=p-V(.1f+k*.40f,.62f,3.62f);F d=ell(e,V(.36f,.11f,.23f));U(h,d*.8f,28);}
  U(h,box(p-V(-1.12f,.27f,3.75f),V(.24f,.27f,.22f),.01f),24);U(h,box(p-V(-1.12f,.36f,3.525f),V(.20f,.09f,.01f)),23);
  if(duvet>0){F wn=.05f*(fbm(p*3.2f)-.45f)+.018f*(noise(V(p.x*13,p.y*13,p.z*5))-.5f);F d=box(p-V(.1f,.54f,2.42f),V(.93f,.055f,.86f),.05f)-wn;
   if(duvet<1.5f){V a(-.28f+.0f,.60f,3.15f),b(-.24f,.60f,2.05f);d=smin(d,cone(p,a,b,.19f,.11f)-wn,.13f);d=smin(d,len(p-V(-.24f,.64f,1.92f))-.10f,.12f);}U(h,d*.7f,29);}
  return h;}
 if(SC==LIVING){if(p.x>2.75f){h.d=.15f;h.m=0;return h;}U(h,p.y,20);U(h,2.6f-p.y,21);U(h,5.5f-p.z,22);U(h,p.z+1.f,22);U(h,2.6f+p.x,22);F wr=2.6f-p.x;F wi=box(p-V(12.6f,1.4f,3.f),V(10.4f,p.x>2.75f?20.f:.8f,p.x>2.75f?20.f:.9f));U(h,max(wr,-wi),22);U(h,box(p-V(2.62f,1.4f,3.f),V(.02f,.8f,.02f)),23);
  V s=p-V(-.3f,0,4.7f);U(h,box(s-V(0,.22f,0),V(1.1f,.2f,.42f),.05f),28);U(h,box(s-V(0,.55f,.34f),V(1.1f,.38f,.12f),.07f),28);for(int k=-1;k<=1;k+=2){U(h,box(s-V(k*1.08f,.36f,0),V(.12f,.30f,.44f),.06f),28);U(h,box(s-V(k*.5f,.47f,-.05f),V(.48f,.09f,.34f),.06f),28);}
  V t=p-V(-.3f,0,3.2f);U(h,box(t-V(0,.40f,0),V(.6f,.02f,.32f),.01f),24);for(int i=0;i<4;i++)U(h,box(t-V(i&1?.52f:-.52f,.2f,i&2?.25f:-.25f),V(.02f,.2f,.02f)),24);U(h,cone(p,V(-.15f,.42f,3.15f),V(-.15f,.50f,3.15f),.035f,.04f),25);
  V l=p-V(1.35f,0,4.9f);U(h,cone(l,V(0,0,0),V(0,1.45f,0),.014f,.014f),24);U(h,max(cone(l,V(0,1.4f,0),V(0,1.72f,0),.22f,.15f),fabsf(l.y-1.56f)-.15f),28);U(h,box(l-V(0,.015f,0),V(.15f,.015f,.15f),.01f),24);
  U(h,box(p-V(-.3f,1.65f,5.48f),V(.5f,.34f,.02f)),24);U(h,box(p-V(-.3f,1.65f,5.47f),V(.44f,.28f,.02f)),25);
  {V b=p-V(-2.4f,0,3.0f);U(h,max(box(b-V(0,.95f,0),V(.17f,.95f,.6f)),-box(b-V(.1f,.95f,0),V(.17f,.90f,.56f))),24);F k=cl(roundf((b.y-.05f)/.36f),0,5);U(h,box(b-V(0,.05f+k*.36f,0),V(.16f,.012f,.58f)),24);F j=roundf(b.z/.06f);j=cl(j,-8,8);F hh=.10f+.05f*hsh(j,k,3);if(hsh(j,k,1)>.2f&&k<5)U(h,box(b-V(-.02f,.062f+k*.36f+hh,j*.06f),V(.10f,hh,.024f)),25);}
  return h;}
 // HOUSE : façade
 {F gy=-.0f;F g=p.y-gy;if(g<.25f&&fabsf(p.x)>.62f){F bl=noise(V(p.x*22,0,p.z*22));g-=.06f*bl*bl;}U(h,g*.75f,fabsf(p.x)<.62f&&p.z<12?11:10);
  V q=p-V(0,0,16);F w=box(q-V(0,2.7f,2),V(3.4f,2.7f,2.f));
  auto cut=[&](F x,F y,F a,F b){w=max(w,-box(q-V(x,y,0),V(a,b,.18f)));};cut(-2.f,1.55f,.55f,.7f);cut(2.f,1.55f,.55f,.7f);cut(-2.f,4.1f,.5f,.65f);cut(2.f,4.1f,.5f,.65f);cut(0,4.1f,.4f,.55f);cut(0,1.05f,.5f,1.05f);U(h,w,30);
  V wn[5]={V(-2,1.55f,0),V(2,1.55f,0),V(-2,4.1f,0),V(2,4.1f,0),V(0,4.1f,0)};for(auto&c:wn){V e=q-c;U(h,box(e-V(0,0,.1f),V(.022f,.7f,.02f)),23);U(h,box(e-V(0,0,.1f),V(.55f,.022f,.02f)),23);U(h,box(e-V(0,-.74f,-.05f),V(.64f,.04f,.1f)),23);}
  F rf=fabsf(q.x)*.62f+(q.y-7.9f)*.785f;rf=max(rf,max(fabsf(q.z-2)-2.35f,-(q.y-5.35f)));rf=max(rf,-(fabsf(q.x)*.62f+(q.y-7.7f)*.785f)*1.f);U(h,rf*.9f,31);F gb=max(max(fabsf(q.x)*.62f+(q.y-7.7f)*.785f,fabsf(q.z-2)-2.f),5.3f-q.y);U(h,gb,30);U(h,box(q-V(1.9f,7.4f,2.f),V(.3f,1.1f,.3f)),31);
  U(h,box(q-V(0,2.45f,-.6f),V(.95f,.06f,.7f),.02f),31);for(int k=-1;k<=1;k+=2)U(h,box(q-V(k*.85f,1.2f,-1.2f),V(.05f,1.2f,.05f)),23);U(h,box(q-V(0,.07f,-.6f),V(.95f,.07f,.7f)),12);
  U(h,box(q-V(0,1.05f,.12f),V(.48f,1.03f,.03f)),23);
  for(int i=0;i<6;i++){V c((i&1?1:-1)*(1.5f+.75f*(i/2)),.25f,-.55f);F d=len(q-c)-.5f;if(d<.3f)d+=.26f*(fbm(p*6.f)-.45f);U(h,d*.6f,15);}
  for(auto&t:trees){}
  F d=99;for(int i=0;i<14;i++){F tx=(i&1?1:-1)*(3.9f+hsh(i,1,5)*6),tz=9+hsh(i,2,5)*14;V a(tx,0,tz);F dd=cone(p,a,a+V(.3f*(hsh(i,3,3)-.5f),9,0),.17f,.05f);if(sqrtf((p.x-tx)*(p.x-tx)+(p.z-tz)*(p.z-tz))<2.4f)for(int k=0;k<7;k++){F y=2+k*.85f;F an=hsh(i,k,4)*6.28f;dd=min(dd,cone(p,a+V(0,y,0),a+V(cosf(an)*1.7f,y+1.1f,sinf(an)*1.7f),.045f,.008f));}else dd=min(dd,max(.3f,sqrtf((p.x-tx)*(p.x-tx)+(p.z-tz)*(p.z-tz))-2.2f));d=min(d,dd);}U(h,d*.9f,16);
  return h;}
}
F alb(V p,int m,V n){switch(m){
 case 10:return .20f+.30f*noise(V(p.x*17,p.y*30,p.z*17))*noise(V(p.x*3,0,p.z*3));
 case 11:{F z=p.z/.62f;F j=min(fabsf(z-roundf(z))*.62f,1.f);F o=(int)floorf(z)&1?.2f:0;F jx=fabsf(fmodf(fabsf(p.x+.0f+o)+.0f,.5f)-.25f);F a=.30f+.16f*fbm(V(p.x*8,floorf(z)*3,p.z*8));if(j<.018f||jx>.238f)a*=.35f;return a;}
 case 12:{F b=p.x/.145f;F f=fabsf(b-roundf(b));return f>.47f?.06f:.24f+.12f*fbm(V(p.z*2+roundf(b)*7,p.x*30,roundf(b)*5));}
 case 13:return .5f+.1f*noise(p*20.f);case 14:return .42f+.14f*fbm(V(p.x*30,p.y*4,3));case 15:return .10f+.42f*powf(noise(p*36.f),2.f);case 16:return .13f+.20f*fbm(V(p.x*14,p.y*3,p.z*14));
 case 20:{F b=p.x/.13f;return (fabsf(b-roundf(b))>.47f?.07f:.17f+.11f*fbm(V(p.z*2.2f+roundf(b)*7,p.x*34,roundf(b)*5)));}
 case 21:return .5f;case 22:return .36f+.05f*fbm(p*5.f);case 23:return .46f+.05f*noise(p*14.f);case 24:return .14f+.08f*fbm(V(p.x*20,p.y*4,p.z*20));case 25:return .22f+.22f*hsh(floorf(p.z*16),floorf(p.y*3),2);
 case 26:return .12f+.12f*(sinf(p.z*30)*sinf(p.x*40)>.2f);case 27:return n.y>.5f?.22f+.08f*fbm(p*12.f):.36f;case 28:return .42f+.05f*noise(p*30.f);case 29:return .50f+.06f*noise(p*34.f);
 case 30:{F b=p.y/.17f;return fabsf(b-roundf(b))>.45f?.12f:.30f+.05f*noise(p*9.f);}case 31:return .12f+.05f*noise(p*8.f);}return .3f;}
struct L{V p;F I;bool sh;F k;int kind;/*0 point,1 directionnel*/};vector<L> LG;F FK=1.2f,amb=.02f,fogd=.05f,expo=1,skyI=.02f;
F sceneD(V p){return scene(p).d;}
F figD(V p,bool f=false){F d=99;for(auto&g:figs){F b=len(p-g.c)-g.R;if(b>.3f)d=min(d,b);else d=min(d,g.map(p,f).d);}return d;}
F shadow(V o,V d,F mx,bool wf){F t=.03f,r=1;for(int i=0;i<70&&t<mx;i++){V p=o+d*t;F h=sceneD(p);if(wf)h=min(h,figD(p));if(h<.0015f)return 0;r=min(r,14*h/t);t+=cl(h,.015f,.6f);}return cl(r);}
F shade(V p,V n,int m,F a,V ro,bool isfig){F ao=0,s=1;for(int i=1;i<=4;i++){F h=.05f*i*i*.6f+.01f;V q=p+n*h;F d=sceneD(q);d=min(d,figD(q));ao+=(h-d)*s;s*=.62f;}ao=cl(1-2.1f*ao);
 F li=amb*(.55f+.45f*n.y)*ao;bool first=true;for(auto&l:LG){V dl;F att,mx;if(l.kind==0){V q=l.p-p;F d=len(q);dl=q*(1/d);att=l.I/(d*d+l.k+(isfig?FK:0));mx=d-.05f;}else{dl=norm(l.p);att=l.I;mx=14;}F nd=dot(n,dl);if(isfig)nd=nd*.85f+.15f;if(nd<=0)continue;F v=nd*att;if(l.sh&&v>.0008f)v*=shadow(p+n*.012f,dl,mx,true);li+=v*(.35f+.65f*ao);}
 return a*li;}
int main(int ac,char**av){ // rt clé=valeur ... out=fichier
 string out="o.ppm",sc="porch";string figspec;for(int i=1;i<ac;i++){string s=av[i];auto e=s.find('=');string k=s.substr(0,e),v=s.substr(e+1);if(k=="out")out=v;else if(k=="sc")sc=v;else if(k=="seq")figspec=v;else P[k]=atof(v.c_str());}
 map<string,int> SM={{"porch",PORCH},{"hall",HALL},{"stairs",STAIRS},{"bed",BED},{"living",LIVING},{"house",HOUSE},{"forest",FOREST}};SC=SM[sc];initTrees();
 int W=G("w",720),H=G("h",1280);duvet=G("duvet",0);
 // seq : fichier texte, une ligne par image : "door cx cy cz tx ty tz fov | fig: 20 valeurs ; ..."
 // lignes: F door cam(3) tgt(3) fov barrel npt  puis  fig...
 FILE*fi=fopen(figspec.c_str(),"r");if(!fi){fprintf(stderr,"seq?\n");return 1;}
 expo=G("expo",1);amb=G("amb",.02f);fogd=G("fog",.05f);skyI=G("sky",.02f);FK=G("fk",1.2f);F ir=G("ir",1.0f),irk=G("irk",.6f);
 vector<F> bL(W*H),bD(W*H);vector<int> bM(W*H);vector<V> bP(W*H),bN(W*H),rd(W*H);vector<float> LUM(W*H);string last;char ln[4096];int fr=0;
 int start=G("from",0),end_=G("to",1e9);
 FILE*fo=out=="-"?stdout:fopen(out.c_str(),"wb");vector<unsigned char> img(W*H*3);
 while(fgets(ln,4096,fi)){ if(ln[0]!='F')continue;if(fr<start||fr>=end_){fr++;continue;}
  vector<F> v;char*q=ln+1;string head;for(;;){char*e;F x=strtof(q,&e);if(e==q)break;v.push_back(x);q=e;}
  size_t i=0;doorA=v[i++];V cam(v[i],v[i+1],v[i+2]);i+=3;V tg(v[i],v[i+1],v[i+2]);i+=3;F fov=v[i++],bar=v[i++];int nl=v[i++];LG.clear();
  if(ir>0)LG.push_back({cam+V(0,.03f,0),ir,false,irk,0});
  for(int k=0;k<nl;k++){L l;l.p=V(v[i],v[i+1],v[i+2]);l.I=v[i+3];l.k=v[i+4];l.kind=(int)v[i+5]&1;l.sh=((int)v[i+5]&2)>0;i+=6;LG.push_back(l);}
  size_t bgEnd=i;int nf=v[i++];figs.clear();for(int k=0;k<nf;k++){Fig f;f.pos=V(v[i],v[i+1],v[i+2]);f.yaw=v[i+3];f.phase=v[i+4];f.amp=v[i+5];f.lean=v[i+6];f.headY=v[i+7];f.headP=v[i+8];f.headR=v[i+9];f.thin=v[i+10];f.pitch=v[i+11];f.smile=v[i+12];f.eyes=v[i+13];f.dirt=v[i+14];f.arms=v[i+15];f.seed=v[i+16];f.sit=v[i+17]>0;i+=18;f.build();figs.push_back(f);}
  string key((char*)v.data(),bgEnd*sizeof(F));bool redo=key!=last;last=key;
  V f=norm(tg-cam),r=norm(cross(V(0,1,0),f)),u=cross(f,r);F tf=tanf(fov*.5f*M_PI/180);
  vector<Fig> save=figs;
  if(redo){figs.clear();
   #pragma omp parallel for schedule(dynamic,8)
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){int o=y*W+x;F a=(2*(x+.5f)-W)/H,b=(H-2*(y+.5f))/H;F r2=a*a+b*b;F k=(1+bar*r2)/(1+bar*.6f);V d=norm(f+r*(a*tf*k)+u*(b*tf*k));rd[o]=d;
    F t=.02f;int m=-1;F mx=(SC==PORCH||SC==FOREST||SC==HOUSE)?38:16;for(int s=0;s<260&&t<mx;s++){Hit h=scene(cam+d*t);if(h.d<.0007f*(1+t*.6f)){m=h.m;break;}t+=h.d*.92f;}
    if(m<0){bD[o]=t;bM[o]=-1;F s=skyI;if(SC==PORCH||SC==HOUSE||SC==FOREST)s*=.6f+.8f*fbm(V(d.x*3,d.y*6,2))+.5f*ss(.0f,.5f,d.y);else s=G("win",.5f)*(.8f+.4f*d.y);bL[o]=s;continue;}
    V p=cam+d*t;const F e=.0012f*(1+t*.4f);V n=norm(V(1,-1,-1)*sceneD(p+V(e,-e,-e))+V(-1,-1,1)*sceneD(p+V(-e,-e,e))+V(-1,1,-1)*sceneD(p+V(-e,e,-e))+V(1,1,1)*sceneD(p+V(e,e,e)));
    F l=shade(p,n,m,alb(p,m,n),cam,false);F fg=expf(-t*fogd);bL[o]=l*fg+skyI*.5f*(1-fg)*((SC==PORCH||SC==HOUSE||SC==FOREST)?1:0);bD[o]=t;bM[o]=m;bP[o]=p;bN[o]=n;}
   figs=save;}
  LUM=bL;
  if(nf){
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int o=y*W+x;V d=rd[o];F L0=LUM[o];
    // ombre de contact + ombres portées
    if(bM[o]>=0){F dd=9;for(auto&g:figs){if(len(bP[o]-g.c)<g.R+.5f)dd=min(dd,g.map(bP[o],false).d);}if(dd<.4f)L0*=.35f+.65f*ss(-.05f,.4f,dd);
      for(auto&l:LG)if(l.sh){V dl=l.kind?norm(l.p):norm(l.p-bP[o]);F best=9;for(auto&g:figs){V oc=g.c-bP[o];F tt=dot(oc,dl);if(tt<0)continue;if(len(oc-dl*tt)>g.R)continue;F t=max(.02f,tt-g.R);F mxx=l.kind?tt+g.R:min(tt+g.R,len(l.p-bP[o]));for(int s=0;s<40&&t<mxx;s++){F h=g.map(bP[o]+dl*t,false).d;best=min(best,h/t*12);if(h<.002f){best=0;break;}t+=max(h,.01f);}}if(best<1)L0*=mix(.28f,1,best);}}
    for(auto&g:figs){V oc=g.c-cam;F tt=dot(oc,d);F pd=len(oc-d*tt);if(pd>g.R)continue;F t=max(.03f,tt-g.R);F mx=min(bD[o],tt+g.R);int m=0;bool hit=false;for(int s=0;s<110&&t<mx;s++){Hit h=g.map(cam+d*t,true);if(h.d<.0006f*(1+t)){hit=true;m=h.m;break;}t+=h.d*.8f;}
     if(!hit)continue;V p=cam+d*t;F e=.0015f*(1+t*.4f);auto D=[&](V q){return g.map(q,true).d;};V n=norm(V(1,-1,-1)*D(p+V(e,-e,-e))+V(-1,-1,1)*D(p+V(-e,-e,e))+V(-1,1,-1)*D(p+V(-e,e,-e))+V(1,1,1)*D(p+V(e,e,e)));
     F l=shade(p,n,m,g.albedo(p,m),cam,true);F fg=expf(-t*fogd);l=l*fg+skyI*.5f*(1-fg);if(t<bD[o]){bool front=true;for(auto&g2:figs)if(&g2!=&g){V oc2=g2.c-cam;if(len(oc2)<len(oc)&&len(oc2-d*dot(oc2,d))<g2.R){F t2=max(.03f,dot(oc2,d)-g2.R);for(int s=0;s<90&&t2<t;s++){F h=g2.map(cam+d*t2,false).d;if(h<.001f){front=false;break;}t2+=h*.85f;}}}if(front)L0=l;}}
    LUM[o]=L0;}
  // yeux : rétro-réflexion
  F px=2*tf/H;for(auto&g:figs)if(g.eyes>0)for(int s=0;s<2;s++){V e=g.eyeW(s);V q=e-cam;F dist=len(q);V dn=q*(1/dist);F fc=-dot(g.headF(),dn);if(fc<.25f)continue;
    bool vis=true;{F t=.05f;for(int k=0;k<140&&t<dist-.03f;k++){V p=cam+dn*t;F h=sceneD(p);for(auto&g2:figs)h=min(h,g2.map(p,false).d);if(h<.001f){vis=false;break;}t+=max(h*.85f,.002f);}}
    if(!vis)continue;F rad=max(.0060f/dist,px*1.15f);F amp=g.eyes*ss(.25f,.6f,fc)*expf(-dist*.05f);
    #pragma omp parallel for
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){int o=y*W+x;F c=dot(rd[o],dn);if(c<.97f)continue;F an=len(cross(rd[o],dn))/rad;if(an>14)continue;LUM[o]+=amp*(1.5f*expf(-an*an*.7f)+.10f*expf(-an*.62f));}}
  }
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int o=y*W+x;F l=1-expf(-LUM[o]*expo*3.2f);F a=(2*(x+.5f)-W)/(F)W,b=(H-2*(y+.5f))/(F)H;l*=1-.42f*ss(.45f,1.45f,sqrtf(a*a+b*b));F g=powf(cl(l),1/2.05f);g=cl((g-.045f)*1.10f);g=mix(g,g*g*(3-2*g),.55f);F dz=(hsh(x,y,fr*3+1)+hsh(x,y,fr*3+2)-1)*.010f;g=cl(g+dz);
   // rampe froide noir -> bleu -> blanc bleuté
   F R=g*g*.55f+g*.36f,Gc=g*g*.30f+g*.64f,B=.018f+g*.90f+.06f*g*(1-g);img[o*3]=cl(R)*255;img[o*3+1]=cl(Gc)*255;img[o*3+2]=cl(B)*255;}
  fprintf(fo,"P6\n%d %d\n255\n",W,H);fwrite(img.data(),1,img.size(),fo);fr++;
 }
 if(fo!=stdout)fclose(fo);return 0;}

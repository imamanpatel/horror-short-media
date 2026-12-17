// Andhera Files: "Farsh Mein Mat Dekhna" - an old hotel corridor, a night cleaner, and a woman who exists only in the wet floor.
// Own ray tracer: corridor = analytic planes and boxes, people = distance fields, floor = one true mirror bounce.
// usage: main W H params.txt first count [spp] > rgb24      one line of P_N floats per frame (see tools/farsh_3d.py)
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <algorithm>
#include <vector>
using namespace std;
typedef float F;
struct V{F x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(V a,F f){return{a.x*f,a.y*f,a.z*f};}
static inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
static inline F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline F len(V a){return sqrtf(dot(a,a));}
static inline V norm(V a){return a*(1.f/sqrtf(max(1e-12f,dot(a,a))));}
static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline F sat(F x){return x<0?0:x>1?1:x;}
static inline F ss(F a,F b,F x){x=sat((x-a)/(b-a));return x*x*(3-2*x);}
static inline F mixf(F a,F b,F t){return a+(b-a)*t;}
static inline V mixv(V a,V b,F t){return a+(b-a)*t;}
static inline F sq(F x){return x*x;}
static inline F gs(F x){return expf(-x*x);}
static inline uint32_t hs(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;return x^(x>>16);}
static inline F h1(uint32_t i){return (hs(i)>>8)*(1.f/16777216.f);}
static inline F h2(int i,int j){return h1((uint32_t)i*557771u+(uint32_t)j*797177u+91u);}
static inline F n2(F x,F y){int a=floorf(x),b=floorf(y);F u=x-a,v=y-b;u=u*u*(3-2*u);v=v*v*(3-2*v);
 return mixf(mixf(h2(a,b),h2(a+1,b),u),mixf(h2(a,b+1),h2(a+1,b+1),u),v);}
static inline F fb(F x,F y,int n){F t=0,a=.5f;for(int i=0;i<n;i++){t+=a*n2(x,y);F j=1.74f*x-1.07f*y;y=1.07f*x+1.74f*y;x=j;a*=.5f;}return t;}

// ------------------------------------------------------------------ frame parameters
enum{P_EX,P_EY,P_EZ,P_TX,P_TY,P_TZ,P_FOV,P_ROLL,P_L0,P_WIN=P_L0+9,P_W0,P_W1,P_WALL,
 C_VIS,C_X,C_Z,C_YAW,C_PITCH,C_HYAW,C_MX,C_MZ,C_LEAN,C_HEADLESS,
 G_WORLD,G_MIRROR,G_X,G_Z,G_YAW,G_TILT,G_SMILE,G_ARM,G_EYE,G_LEAN,
 M_VIS,M_X,M_Z,M_YAW,B_VIS,B_X,B_Z,P_EXPO,P_TIME,P_MIST,P_FOCUS,G_PITCH,P_N};
static F P[P_N];
static const F HW=1.35f,CH=2.8f,ZE=25.5f,ZB=-7.f,BAY=3.f; static const int NL=9;
static inline V lampPos(int k){return{0,2.28f,1.5f+BAY*k};}
static const V WARM={1.f,.62f,.28f};

// ------------------------------------------------------------------ distance-field people
struct H{F d;int m;};
static inline void U(H&a,F d,int m){if(d<a.d){a.d=d;a.m=m;}}
static inline F smin(F a,F b,F k){F h=max(k-fabsf(a-b),0.f)/k;return min(a,b)-h*h*k*.25f;}
static inline F cap(V p,V a,V b,F r1,F r2){V pa=p-a,ba=b-a;F h=sat(dot(pa,ba)/dot(ba,ba));return len(pa-ba*h)-mixf(r1,r2,h);}
static inline F ell(V p,V r){V q={p.x/r.x,p.y/r.y,p.z/r.z};F k=len(q);V w={q.x/r.x,q.y/r.y,q.z/r.z};return k*(k-1)/max(1e-5f,len(w));}
static inline V ry(V p,F a){F c=cosf(a),s=sinf(a);return{p.x*c+p.z*s,p.y,p.z*c-p.x*s};}
static inline V rx(V p,F a){F c=cosf(a),s=sinf(a);return{p.x,p.y*c-p.z*s,p.y*s+p.z*c};}
static inline V rz(V p,F a){F c=cosf(a),s=sinf(a);return{p.x*c-p.y*s,p.x*s+p.y*c,p.z};}
enum{SKIN=1,SHIRT,TROU,HAIR,SHOE,WOOD,MOP,SARI,PALE,GHAIR,GOLD,BUCKET,SUIT,CLOTH,WHITE};
static V elbow(V s,V h,F l,V out){V m=(s+h)*.5f;F d=len(h-s)*.5f;return m+norm(out)*sqrtf(max(0.f,l*l-d*d));}

struct Man{V pos;F yaw,pitch,hyaw,lean;V mop;bool headless,suit,hasmop,monly=false;
 V neck,shL,shR,elL,elR,haL,haR,top,hip,chest;
 void set(){hip={0,.96f,-.02f-lean*.08f};chest={0,1.34f,lean*.20f};neck={0,1.50f,.01f+lean*.30f};shL={-.195f,1.42f,lean*.25f};shR={.195f,1.42f,lean*.25f};
  if(hasmop){top={.10f+mop.x*.12f,1.36f,.33f+lean*.25f};V d=top-mop;haR=mop+d*.97f;haL=mop+d*.66f;elR=elbow(shR,haR,.29f,{.8f,-.7f,-.25f});elL=elbow(shL,haL,.30f,{-.9f,-.6f,-.1f});}
  else{haL={-.10f,.98f,.20f};haR={.10f,1.0f,.21f};elL=elbow(shL,haL,.285f,{-1,-.2f,-.5f});elR=elbow(shR,haR,.285f,{1,-.2f,-.5f});}}
 V local(V p)const{return ry(p-pos,-yaw);}
 V headLocal(V p)const{return rx(ry(p-neck,-hyaw),-pitch)-V{0,.155f,.025f};}
 H d(V w)const{V p=local(w);H h={1e9f,0};if(!monly){
  int cl=suit?SUIT:SHIRT,tr=suit?SUIT:TROU;
  F belly=suit?.05f:0;
  F t=cap(p,hip,chest,.135f+belly,.145f);t=smin(t,cap(p,shL,shR,.075f,.075f),.12f);t=smin(t,cap(p,hip+V{-.07f,0,0},hip+V{.07f,0,0},.12f+belly,.12f+belly),.1f);
  F wr=.004f*sinf(p.y*46+p.x*19+sinf(p.x*23)*1.5f);
  t=smin(t,cap(p,shL,elL,.062f,.052f),.05f);t=smin(t,cap(p,shR,elR,.062f,.052f),.05f);
  V fL=mixv(elL,haL,suit?.86f:.28f),fR=mixv(elR,haR,suit?.86f:.28f);
  t=min(t,cap(p,elL,fL,.054f,.05f));t=min(t,cap(p,elR,fR,.054f,.05f));U(h,t+wr,cl);
  F a=min(cap(p,fL,haL,.037f,.025f),cap(p,fR,haR,.037f,.025f));
  F hd;if(hasmop){V ax=norm(top-mop);hd=1e9f;for(int i=0;i<2;i++){V c=i?haR:haL,w0=i?fR:fL;V q=p-c;F al=dot(q,ax);V rd=q-ax*al;F rr=len(rd);V back=norm(w0-c);F pm=ell(p-(c+back*.020f),{.034f,.040f,.030f});
    F fg=1e9f;for(int j=0;j<4;j++)fg=min(fg,sqrtf(sq(rr-.0245f)+sq(al+.030f-.0195f*j))-.0102f);hd=min(hd,smin(pm,fg,.012f));}}else hd=min(len(p-haL)-.044f,len(p-haR)-.044f);U(h,smin(a,hd,.025f),SKIN);
  if(p.y<1.12f+h.d){V kL={-.11f,.52f,.05f+lean*.05f},kR={.12f,.51f,-.04f},aL={-.12f,.10f,-.02f},aR={.14f,.10f,-.12f};
  F l=min(cap(p,hip+V{-.09f,-.03f,0},kL,.095f,.068f),cap(p,hip+V{.09f,-.03f,0},kR,.095f,.068f));l=min(l,min(cap(p,kL,aL,.070f,.066f),cap(p,kR,aR,.070f,.066f)));U(h,l+wr*.8f,tr);
  F f=min(cap(p,aL+V{0,-.05f,-.02f},aL+V{-.01f,-.06f,.15f},.047f,.042f),cap(p,aR+V{0,-.05f,-.02f},aR+V{.01f,-.06f,.15f},.047f,.042f));if(p.y<.30f+h.d)U(h,f,SHOE);}
  if(!headless&&len(p-neck-V{0,.08f,.03f})-.33f<h.d){U(h,cap(p,neck+V{0,-.04f,0},neck+V{0,.07f,.01f},.055f,.050f),SKIN);
   if(!suit){F g=fabsf(len(V{p.x,(p.y-neck.y+.005f)*1.6f,p.z-neck.z})-.088f)-.022f;g=max(g,fabsf(p.y-neck.y+.005f)-.035f);g=min(g,cap(p,neck+V{-.075f,-.02f,.07f},neck+V{-.09f,-.30f,.15f},.024f,.032f));U(h,g*.7f,CLOTH);}
   V q=headLocal(p);if(len(q)-.135f<h.d){F b=ell(q,{.079f,.108f,.095f});b=smin(b,ell(q-V{0,-.058f,.026f},{.052f,.052f,.056f}),.05f);
   b=smin(b,cap(q,{0,.014f,.088f},{0,-.018f,.102f},.008f,.0125f),.022f);b=min(b,min(ell(q-V{.080f,-.005f,-.005f},{.013f,.030f,.020f}),ell(q-V{-.080f,-.005f,-.005f},{.013f,.030f,.020f})));
   b+=.010f*(gs((fabsf(q.x)-.031f)/.016f)*gs((q.y-.016f)/.012f))*(q.z>0);U(h,b,SKIN);
   F r=ell(q-V{0,.022f,-.012f},{.090f,.107f,.100f});r=max(r,-(q.y-.030f+(q.z>0?q.z*-.30f:-q.z*1.0f))*.8f);U(h,r+.0025f*sinf(q.x*160+q.y*60),HAIR);}}
  }if(hasmop){U(h,cap(p,mop+(top-mop)*.07f,top+(top-mop)*.10f,.0135f,.0135f),WOOD);
   V q=p-mop;if(len(q-V{0,.07f,0})-.27f<h.d){F an=atan2f(q.x,q.z);F rr=sqrtf(q.x*q.x+q.z*q.z);F R=.055f+.145f*ss(.17f,.0f,q.y);F s=max(rr-R-.013f*sinf(an*17+q.y*22)-.008f*sinf(an*7-q.y*30),max(-q.y-.03f,q.y-.17f));U(h,s*.55f,MOP);}}
  return h;}
 F bound(V w)const{V p=local(w);F b=cap(p,{0,.25f,.02f},{0,1.55f,.06f+lean*.2f},.36f,.34f);return hasmop?min(b,cap(p,{mop.x,0,mop.z},top+(top-mop)*.1f,.26f,.16f)):b;}
};
struct Ghost{V pos;F yaw,tilt,smile,arm,eye,lean,pitch;
 V local(V p)const{V q=ry(p-pos,-yaw);q.z-=lean*sq(max(0.f,q.y-.8f));return q;}
 V headLocal(V p)const{return rx(rz(p-V{0,1.50f,.035f},-tilt),-pitch)-V{0,.115f,.0f};}
 H d(V w)const{V p=local(w);H h={1e9f,0};
  F an=atan2f(p.x,p.z),rr=sqrtf(sq(p.x)+sq(p.z*1.12f));
  // sari skirt with pleats that open towards the hem
  F k=sat((1.0f-p.y)/.86f);F R=mixf(.135f,.205f,k*k*.6f+k*.4f)+(.004f+.016f*k)*sinf(an*13+1.5f*sinf(an*3)+p.y*2)+.006f*k*sinf(an*29);
  F s=max((rr-R)*.72f,max(p.y-1.02f,.165f+.010f*sinf(an*5)-.05f*sat(p.z*5)*-1.f-p.y));
  F t=cap(p,{0,1.0f,0},{0,1.30f,.005f},.118f,.122f);t=smin(t,cap(p,{-.145f,1.385f,0},{.145f,1.385f,0},.055f,.055f),.12f);
  V e1={-.205f,1.12f,-.02f},e2={.205f,1.12f,-.02f},a1={-.185f,.82f+arm*.30f,.05f+arm*.28f},a2={.185f,.80f+arm*.62f,.05f+arm*.30f};
  t=smin(t,min(cap(p,{-.155f,1.38f,0},mixv({-.155f,1.38f,0},e1,.6f),.052f,.044f),cap(p,{.155f,1.38f,0},mixv({.155f,1.38f,0},e2,.6f),.052f,.044f)),.04f);
  s=smin(s,t+.003f*sinf(p.y*38+p.x*31),.05f);U(h,s,SARI);
  F a=min(min(cap(p,mixv({-.155f,1.38f,0},e1,.55f),e1,.036f,.030f),cap(p,e1,a1,.030f,.020f)),min(cap(p,mixv({.155f,1.38f,0},e2,.55f),e2,.036f,.030f),cap(p,e2,a2,.030f,.020f)));
  for(int i=0;i<2;i++){V w0=i?a2:a1,el=i?e2:e1;if(len(p-w0)-.20f>min(a,h.d))continue;V dn=norm(w0-el);F sx=i?1.f:-1.f;F pm=ell(p-(w0+dn*.035f),{.022f,.040f,.027f});
   for(int f=0;f<4;f++){V b0=w0+dn*.062f+V{0,0,-.021f+.014f*f};V tp=b0+dn*(.085f+.012f*(f==1||f==2))+V{-sx*.012f,0,.004f*(f-1.5f)};pm=smin(pm,cap(p,b0,tp,.0068f,.0046f),.010f);}a=smin(a,pm,.018f);}
  a=min(a,cap(p,{0,1.38f,.0f},{0,1.52f,.02f},.045f,.040f));
  if(p.y<.30f+min(a,h.d))for(int i=0;i<2;i++){F sx=i?1.f:-1.f;V q=p-V{sx*.080f,0,.055f+(i?.035f:0.f)};q=ry(q,-sx*.13f);
   F f=cap(q,{0,.035f,-.045f},{0,.026f,.085f},.034f,.026f);f=smin(f,cap(q,{0,.05f,-.03f},{0,.22f,-.035f},.030f,.034f),.045f);
   for(int j=0;j<5;j++){F u=(j-2)*sx*-.0150f;F zz=.128f-.0065f*j-(j==0?.0f:.0f);f=smin(f,len(V{q.x-u,(q.y-.015f)*1.15f,(q.z-zz)*.62f})-(j==0?.0125f:.0092f),.0075f);}
   a=min(a,f);V o=q-V{0,.088f,-.030f};F tr=sqrtf(sq(sqrtf(o.x*o.x+o.z*o.z)-.041f)+sq(o.y+.10f*o.z))-.0055f;tr-=.0026f*sinf(atan2f(o.x,o.z)*18);U(h,tr*.8f,GOLD);}
  V q=headLocal(p);F b=1e9f;if(len(q)-.135f<min(a,h.d)){b=ell(q,{.073f,.104f,.086f});b=smin(b,ell(q-V{0,-.062f,.022f},{.040f,.046f,.046f}),.045f);
  b=smin(b,cap(q,{0,.018f,.078f},{0,-.016f,.094f},.0065f,.0105f),.020f);
  F ex=fabsf(q.x)-.031f;if(q.z>0){b+=.015f*gs(ex/.0195f)*gs((q.y-.013f)/.0175f);b+=.0035f*gs((fabsf(q.x)-.047f)/.016f)*gs((q.y+.03f)/.024f);
   F mw=.020f+.030f*smile,my=-.055f+smile*.50f*q.x*q.x/.030f*.6f;b+=(.0025f+.006f*smile)*gs((q.y-my)/(.0035f+.0055f*smile))*ss(mw+.006f,mw-.004f,fabsf(q.x));}}
  U(h,min(a,b),PALE);
  if(p.y>.62f-min(b,h.d)){
  F sd=.0016f*sinf(atan2f(q.x,q.z+.05f)*66+3.5f*sinf(q.y*8)+q.y*9)+.0011f*sinf(q.x*520+7*sinf(q.y*11))+.0016f*sinf(q.x*95+3*sinf(q.y*17));
  F r=ell(q-V{0,.016f,-.016f},{.088f,.112f,.099f});F part=.020f+.16f*max(0.f,.10f-q.y);part=min(part,.060f);r=max(r,-max(fabsf(q.x)-part,.034f-q.z));
  r=min(r,max(ell(q-V{0,.016f,-.016f},{.088f,.112f,.099f}),q.z-.030f));
  F fr=min(ell(V{fabsf(q.x)-.073f,q.y+.10f,q.z-.030f},{.027f,.185f,.040f}),ell(V{fabsf(q.x)-.088f,q.y+.34f,q.z-.040f},{.032f,.24f,.030f}));
  F bk=ell(q-V{0,-.26f,-.085f},{.135f,.40f,.052f});r=smin(r,smin(fr,bk,.05f),.035f);
  // a few strands across the face
  U(h,(r+sd)*.75f,GHAIR);}return h;}
 F bound(V w)const{V p=local(w);return cap(p,{0,.2f,.02f},{0,1.55f,.03f},.32f,.25f)-arm*.16f;}
};
static Man cl,mg;static Ghost gh;static bool gWorld,gMirror;

static H buck(V p){p=p-V{P[B_X],0,P[B_Z]};F r=sqrtf(p.x*p.x+p.z*p.z);F R=.125f+.10f*p.y;F d=max(r-R,max(-p.y,p.y-.30f));d=max(d,-(max(r-R+.012f,.03f-p.y)));
 d=min(d,sqrtf(sq(r-R)+sq(p.y-.30f))-.009f);V h=p-V{0,.30f,0};d=min(d,max(sqrtf(sq(sqrtf(h.x*h.x+h.y*h.y)-.158f)+sq(h.z-.05f*h.y))-.0055f,-h.y));return{d*.9f,BUCKET};}
static inline bool sph(V o,V d,V c,F r,F&t0,F&t1){V q=o-c;F b=dot(q,d),k=dot(q,q)-r*r,D=b*b-k;if(D<0)return 0;D=sqrtf(D);t0=-b-D;t1=-b+D;return t1>0;}

struct Hit{F t;V n;int m;int id;V lp;};// id: 0 room, 1 cleaner, 2 ghost, 3 manager, 4 bucket
template<class T>static void march(const T&f,V o,V d,V c,F r,int id,Hit&h){
 F a,b;if(!sph(o,d,c,r,a,b))return;a=max(a,.02f);b=min(b,h.t);F t=a;
 for(int i=0;i<110&&t<b;i++){V p=o+d*t;F bd=f.bound(p);if(bd>.08f){t+=bd*.95f;continue;}H q=f.d(p);if(q.d<.0007f+.0004f*t){
   F e=.0012f+.0004f*t;V k1={1,-1,-1},k2={-1,-1,1},k3={-1,1,-1},k4={1,1,1};V n=k1*f.d(p+k1*e).d+k2*f.d(p+k2*e).d+k3*f.d(p+k3*e).d+k4*f.d(p+k4*e).d;
   h.t=t;h.n=norm(n);h.m=q.m;h.id=id;h.lp=p;return;}t+=max(q.d*.86f,.0006f);}}
struct Bk{H d(V p)const{return buck(p);}F bound(V p)const{return len(p-V{P[B_X],.2f,P[B_Z]})-.36f;}};

// ------------------------------------------------------------------ room
enum{FLOOR=50,WALL,CEIL,DOOR,TRIM,BEAM,SHADE,BULB,ENDW,FRAME,PLATE,KNOB,PICT,BACK};
static inline void box(V o,V inv,V d,V a,V b,int m,Hit&h){F x0=(a.x-o.x)*inv.x,x1=(b.x-o.x)*inv.x,y0=(a.y-o.y)*inv.y,y1=(b.y-o.y)*inv.y,z0=(a.z-o.z)*inv.z,z1=(b.z-o.z)*inv.z;
 F tx=min(x0,x1),ty=min(y0,y1),tz=min(z0,z1);F n=max(tx,max(ty,tz)),f=min(max(x0,x1),min(max(y0,y1),max(z0,z1)));if(n>f||n<.001f||n>=h.t)return;
 h.t=n;h.m=m;h.id=0;h.n=n==tx?V{d.x>0?-1.f:1.f,0,0}:n==ty?V{0,d.y>0?-1.f:1.f,0}:V{0,0,d.z>0?-1.f:1.f};
 V p=o+d*n;F w=.012f;// soft bevel
 if(n==tx){h.n.y+=.7f*(gs((b.y-p.y)/w)-gs((p.y-a.y)/w));h.n.z+=.7f*(gs((b.z-p.z)/w)-gs((p.z-a.z)/w));h.n=norm(h.n);}}
static void room(V o,V d,Hit&h){
 V inv={1/(fabsf(d.x)<1e-7f?1e-7f:d.x),1/(fabsf(d.y)<1e-7f?1e-7f:d.y),1/(fabsf(d.z)<1e-7f?1e-7f:d.z)};
 auto pl=[&](F t,V n,int m){if(t>.001f&&t<h.t){h.t=t;h.n=n;h.m=m;h.id=0;}};
 if(d.y<0)pl(-o.y*inv.y,{0,1,0},FLOOR);else pl((CH-o.y)*inv.y,{0,-1,0},CEIL);
 if(d.x<0)pl((-HW-o.x)*inv.x,{1,0,0},WALL);else pl((HW-o.x)*inv.x,{-1,0,0},WALL);
 if(d.z>0)pl((ZE-o.z)*inv.z,{0,0,-1},ENDW);else pl((ZB-o.z)*inv.z,{0,0,1},BACK);
 F T=h.t;F sx=d.x>0?1.f:-1.f;
 // wall relief: only where the ray is within 0.16 of a wall
 for(int side=0;side<2;side++){F s=side?1.f:-1.f;F ta,tb;F xn=s*(HW-.17f);F t0=(xn-o.x)*inv.x;bool in=(o.x*s)>(HW-.17f);if(sx==s){ta=in?0:max(0.f,t0);tb=T;}else{if(!in)continue;ta=0;tb=min(T,t0);}
  F za=o.z+d.z*ta,zb=o.z+d.z*tb;if(za>zb)swap(za,zb);
  F xi=s*HW;auto B=[&](F y0,F y1,F z0,F z1,F dep,int m){V a={min(xi,xi-s*dep),y0,z0},b={max(xi,xi-s*dep),y1,z1};box(o,inv,d,a,b,m,h);};
  B(0,.16f,ZB,ZE,.022f,TRIM);B(1.02f,1.075f,ZB,ZE,.020f,TRIM);B(2.50f,2.54f,ZB,ZE,.016f,TRIM);
  int k0=floorf((za-.2f)/BAY),k1=floorf((zb+.2f)/BAY);k0=max(k0,-3);k1=min(k1,8);
  for(int k=k0;k<=k1;k++){F z=k*BAY+(side?.55f:.25f);// door
   B(0,2.12f,z,z+.92f,.034f,DOOR);B(0,2.21f,z-.09f,z,.062f,FRAME);B(0,2.21f,z+.92f,z+1.01f,.062f,FRAME);B(2.12f,2.21f,z,z+.92f,.062f,FRAME);
   for(int i=0;i<2;i++)for(int j=0;j<2;j++)B(j?1.16f:.22f,j?1.98f:.98f,z+.10f+i*.40f,z+.42f+i*.40f,.048f,DOOR);
   B(1.50f,1.60f,z+.39f,z+.53f,.056f,PLATE);
   V kc={xi-s*.085f,1.04f,z+(side?.08f:.84f)};F a,b;if(sph(o,d,kc,.030f,a,b)&&a>.001f&&a<h.t){h.t=a;h.n=norm(o+d*a-kc);h.m=KNOB;h.id=0;}
   F zp=z+1.62f;B(1.34f,1.94f,zp-.24f,zp+.24f,.030f,FRAME);B(1.39f,1.89f,zp-.19f,zp+.19f,.033f,PICT);}}
 // ceiling beams
 if(d.y>0||o.y>CH-.2f)for(int k=-2;k<=8;k++)box(o,inv,d,{-HW,CH-.14f,k*BAY-.09f},{HW,CH,k*BAY+.09f},BEAM,h);
 // pendant lamps
 for(int k=0;k<NL;k++){V L=lampPos(k);F a,b;if(!sph(o,d,L+V{0,.04f,0},.24f,a,b)){ if(o.y+0>2||d.y>0)box(o,inv,d,{-.006f,L.y+.12f,L.z-.006f},{.006f,CH,L.z+.006f},BEAM,h);continue;}if(a>h.t)continue;
  box(o,inv,d,{-.006f,L.y+.12f,L.z-.006f},{.006f,CH,L.z+.006f},BEAM,h);
  F t=max(a,.001f),e=min(b,h.t);for(int i=0;i<40&&t<e;i++){V p=o+d*t-L;F r=sqrtf(p.x*p.x+p.z*p.z);F bu=len(p-V{0,-.005f,0})-.042f;F y=sat((p.y+.02f)/.15f);F R=mixf(.205f,.035f,powf(y,.55f));F sh=max(fabsf(r-R)*.6f-.004f,max(-.02f-p.y,p.y-.14f));F q=min(bu,sh);
   if(q<.0012f){h.t=t;h.id=0;h.m=bu<sh?BULB:SHADE;V n=bu<sh?p:V{p.x/max(r,.001f),.75f,p.z/max(r,.001f)};if(h.m==SHADE&&r<R)n=n*-1.f;h.n=norm(n);h.lp=V{r<R?1.f:0.f,0,(F)k};break;}t+=max(q,.0012f);}}
}
static void trace(V o,V d,bool mirror,Hit&h){h.t=1e9f;h.id=0;room(o,d,h);
 if(P[C_VIS]>.5f){cl.headless=!mirror&&P[C_HEADLESS]>.5f;cl.monly=!mirror&&P[C_HEADLESS]>1.5f;march(cl,o,d,cl.pos+ry({0,.85f,.22f},cl.yaw),1.20f,1,h);cl.headless=false;cl.monly=false;}
 if(P[M_VIS]>.5f)march(mg,o,d,mg.pos+V{0,.9f,0},1.1f,3,h);
 if(P[B_VIS]>.5f){Bk b;march(b,o,d,{P[B_X],.22f,P[B_Z]},.40f,4,h);}
 if((mirror&&gMirror)||(!mirror&&gWorld))march(gh,o,d,gh.pos+V{0,.88f,0},1.05f,2,h);}

// soft shadow from bodies: how close the segment p->L passes the body axis
static inline F bodyShadow(V p,V L,V a,V b,F r){V d=L-p,e=b-a,w=p-a;F A=dot(d,d),B=dot(d,e),C=dot(e,e),D=dot(d,w),E=dot(e,w),q=A*C-B*B;F s=q>1e-6f?sat((B*E-C*D)/q):0;F t=sat((B*s+E)/C);s=sat((B*t-D)/A);V x=w+d*s-e*t;F m=len(x);F pen=.05f+.22f*s;return ss(r-pen*.6f,r+pen,m);}
static F shade(V p,V L,int self){F s=1;
 if(P[C_VIS]>.5f&&self!=1){V a=cl.pos+V{0,.1f,0},b=cl.pos+ry({0,1.62f,cl.lean*.3f},cl.yaw);s*=bodyShadow(p,L,a,b,.15f);V m=cl.pos+ry(cl.mop,cl.yaw),t=cl.pos+ry(cl.top,cl.yaw);s*=mixf(1,bodyShadow(p,L,m,t,.012f),.6f);}
 if(P[M_VIS]>.5f&&self!=3)s*=bodyShadow(p,L,mg.pos+V{0,.1f,0},mg.pos+V{0,1.62f,0},.18f);
 if(gWorld&&self!=2)s*=bodyShadow(p,L,gh.pos+V{0,.1f,0},gh.pos+V{0,1.6f,0},.17f);
 return s;}
static F contact(V p){F s=1;auto f=[&](V c,F r){s*=1-.75f*gs(len(V{p.x-c.x,0,p.z-c.z})/r);};if(P[C_VIS]>.5f){f(cl.pos+ry({-.12f,0,.03f},cl.yaw),.13f);f(cl.pos+ry({.14f,0,-.07f},cl.yaw),.13f);f(cl.pos+ry({cl.mop.x,0,cl.mop.z},cl.yaw),.17f);}
 if(P[M_VIS]>.5f)f(mg.pos,.2f);if(gWorld)f(gh.pos,.2f);if(P[B_VIS]>.5f)f({P[B_X],0,P[B_Z]},.2f);return s;}
static V light(V p,V n,V v,V alb,F spec,F gloss,int self,F wrap){
 V c={0,0,0};int k0=(int)roundf((p.z-1.5f)/BAY);
 for(int k=max(0,k0-2);k<=min(NL-1,k0+2);k++){F I=P[P_L0+k];if(I<.004f)continue;V L=lampPos(k)+V{0,-.03f,0};V l=L-p;F d2=dot(l,l),d=sqrtf(d2);l=l*(1/d);
  F cone=.10f+.90f*ss(-.12f,.40f,l.y);F nl=sat((dot(n,l)+wrap)/(1+wrap));F sh=(nl>.001f&&fabsf((F)k-k0)<2)?shade(p+n*.01f,L,self):1;F E=I*cone*sh*3.4f/(d2+.22f);
  V hh=norm(l+v);F s=spec*powf(sat(dot(n,hh)),gloss)*(gloss*.04f+.4f);c=c+WARM*(E*nl)*alb+WARM*(E*s*(nl>0?1:0));}
 F W=P[P_WIN];if(W>.004f){V l=norm(V{-p.x*.4f,1.3f-p.y*.75f,ZE-p.z});F nl=sat((dot(n,l)+wrap*.5f)/(1+wrap*.5f));F at=W*1.25f/(1+sq((ZE-p.z)*.085f));F sh=self==0?shade(p+n*.01f,{0,1.2f,ZE},self)*.6f+.4f:1;V cw={.36f,.62f,.95f};V hh=norm(l+v);c=c+cw*(at*nl*sh)*alb+cw*(at*sh*spec*powf(sat(dot(n,hh)),gloss)*(gloss*.03f+.4f));
  if(self>0)c=c+cw*(at*.55f*powf(1-sat(dot(n,v)),3.2f)*ss(-.3f,.5f,dot(n,l)));}
 F up=.5f+.5f*n.y;V amb=mixv({.016f,.013f,.012f},{.012f,.018f,.024f},up);F lm=0;for(int k=max(0,k0-1);k<=min(NL-1,k0+1);k++)lm+=P[P_L0+k]*.33f;c=c+(amb+V{.060f,.040f,.024f}*lm*(1.1f-.5f*up))*alb;return c;}

static F wetAt(V p){F w=0;F n=fb(p.x*2.1f+3,p.z*2.1f,3)-.45f;F e=.30f*n;w=ss(P[P_W0]-.10f,P[P_W0]+.16f,p.z+e)*ss(P[P_W1]+.10f,P[P_W1]-.16f,p.z+e);w*=ss(HW-.02f,HW-.22f,fabsf(p.x)+e*.35f);return max(w*P[P_WALL],.0f);}
static V shadeHit(V o,V d,const Hit&h,bool mirror,F*refl,V*rn){
 V p=o+d*h.t,n=h.n,v=d*-1.f;V a={.3f,.3f,.3f};F sp=.05f,gl=20,wr=0;F ao=1;
 if(h.id==0){
  F dy=min(p.y,CH-p.y),dx=HW-fabsf(p.x);
  switch(h.m){
  case FLOOR:{F u=(p.x+p.z)*.7071f/.36f,w=(p.x-p.z)*.7071f/.36f;int iu=floorf(u),iw=floorf(w);F fu=u-iu,fw=w-iw;bool c=(iu+iw)&1;F ve=fb(u*1.3f+iu*7.1f,w*1.3f+iw*3.3f,4);F vn=powf(1-fabsf(2*ve-1),9);
    a=c?V{.43f,.39f,.31f}:V{.030f,.050f,.045f};a=a*(.80f+.35f*h2(iu,iw))*(.72f+.55f*ve);a=a+(c?V{-.15f,-.14f,-.12f}:V{.07f,.08f,.07f})*vn*.7f;
    F g=min(min(fu,1-fu),min(fw,1-fw));F aa=.010f+h.t*.0016f;F gr=ss(aa+.004f,.004f,g)*sat(1.2f-h.t*.06f);a=mixv(a,{.035f,.03f,.026f},gr*.85f);
    F dirt=fb(p.x*3.1f,p.z*3.1f,4);F wet=wetAt(p);a=a*(1-.35f*ss(.45f,.75f,dirt)*(1-wet));a=a*(1-.87f*wet);ao=ss(-.04f,.30f,dx)*.45f+.55f;ao*=contact(p);
    sp=.10f*(1-wet)+.04f;gl=30+60*wet;F rp=wet*.9f+.1f;n.x+=(.016f*(h2(iu+9,iw)-.5f)+.020f*(n2(p.x*9,p.z*9+P[P_TIME]*.25f)-.5f)+.010f*(n2(p.x*27,p.z*27)-.5f)*(1.3f-wet))*rp;n.z+=(.012f*(h2(iu,iw+9)-.5f)+.014f*(n2(p.x*9+40,p.z*9)-.5f))*rp;n=norm(n);
    if(refl){F c5=powf(1-sat(dot(n,v)),4.f);*refl=mixf(.05f+.20f*c5,.66f+.32f*c5,wet)*(1-gr*.6f);*rn=n;}break;}
  case WALL:case BACK:case ENDW:{F u=h.m==WALL?p.z:p.x+30;F st=fb(u*1.3f,p.y*.9f+7,4),dr=fb(u*7,p.y*.5f,3);F pe=fb(u*2.6f+11,p.y*2.6f,5);
    V up={.50f,.40f,.23f},dn={.050f,.135f,.125f};a=p.y<1.04f?dn:up;a=a*(.62f+.7f*st)*(1-.35f*ss(.52f,.78f,dr)*ss(.2f,2.4f,p.y));
    F pl=ss(.655f,.675f,pe+.10f*gs((p.y-.25f)/.5f));a=mixv(a,V{.30f,.27f,.23f}*(.7f+.5f*st),pl);n=h.m==WALL?V{n.x,(n2(u*40,p.y*40)-.5f)*.10f+pl*.2f*(pe-.67f),(n2(u*40+9,p.y*40)-.5f)*.10f}:n;n=norm(n);sp=p.y<1.04f?.12f:.03f;gl=24;
    ao=(.42f+.58f*ss(0,.38f,dy))*(.75f+.25f*ss(0,.12f,fabsf(p.y-1.0f)));
    if(h.m==ENDW){F W=P[P_WIN];// tall frosted window with bars
      F wx=fabsf(p.x),in=(wx<.46f&&p.y>.75f&&p.y<2.25f)?1.f:0.f;if(in){F bar=min(min(fabsf(p.x),fabsf(wx-.23f)),min(fabsf(p.y-1.25f),fabsf(p.y-1.75f)));F f=ss(.008f,.018f,bar);F cl2=.7f+.6f*fb(p.x*3+P[P_TIME]*.05f,p.y*2,3);if(refl)*refl=0;return V{.55f,.82f,1.15f}*(W*2.1f*f*cl2);}
      if(wx<.54f&&p.y>.67f&&p.y<2.33f)a={.06f,.05f,.04f};}
    break;}
  case CEIL:a=V{.30f,.26f,.19f}*(.55f+.8f*fb(p.x*1.4f,p.z*1.4f,4));ao=.5f+.5f*ss(0,.4f,dx);break;
  case DOOR:{F g=fb(p.y*1.6f+floorf(p.z/BAY)*5,p.z*26,3);a=V{.105f,.048f,.022f}*(.5f+1.0f*g);sp=.22f;gl=34;ao=.45f+.55f*ss(0,.35f,p.y);break;}
  case FRAME:{F g=fb(p.y*2.2f,p.z*30+p.x*9,3);a=V{.075f,.036f,.018f}*(.6f+.9f*g);sp=.25f;gl=40;ao=.5f+.5f*ss(0,.35f,p.y);break;}
  case TRIM:a={.060f,.034f,.020f};sp=.2f;gl=30;ao=.55f+.45f*ss(0,.3f,dy);break;
  case BEAM:a={.050f,.030f,.019f};sp=.08f;break;
  case PLATE:a={.55f,.38f,.13f};sp=.6f;gl=50;break;
  case KNOB:a={.50f,.33f,.10f};sp=1.1f;gl=70;break;
  case PICT:{int k=floorf(p.z/BAY);F zz=(p.z/BAY-k);F q=fb(p.y*5+k*3,p.z*5,4);a=mixv({.10f,.075f,.045f},{.30f,.23f,.13f},q);F hz=gs((zz*BAY-1.87f-(p.x>0?.30f:0.f))/.075f);a=a*(1-.85f*hz*ss(1.78f,1.70f,p.y));sp=.35f;gl=90;break;}
  case SHADE:{int k=(int)h.lp.z;bool in=h.lp.x>.5f;if(in)return V{1.f,.70f,.36f}*(P[P_L0+k]*2.2f+.01f);a={.035f,.085f,.075f};sp=.5f;gl=40;break;}
  case BULB:{int k=(int)h.lp.z;return V{1.f,.78f,.48f}*(P[P_L0+k]*9.f+.03f);}
  }
 }else{
  V lp=p;F sk=0;wr=.18f;
  switch(h.m){
  case SKIN:{a={.25f,.145f,.090f};sp=.14f;gl=18;wr=.28f;if(h.id==1||h.id==3){const Man&M=h.id==1?cl:mg;V q=M.headLocal(M.local(p));if(fabsf(q.x)<.085f&&q.y>-.12f&&q.y<.12f&&q.z>.03f){F ex=fabsf(q.x)-.031f;F lid=gs(ex/.015f)*gs((q.y-.010f)/.0045f);a=a*(1-.75f*lid*(h.id==3?0.f:1-P[P_MIST]));a=a*(1-.45f*gs(ex/.020f)*gs((q.y-.018f)/.012f));{F op=P[P_MIST];F ew=ss(1.f,.82f,sqrtf(sq(ex/.0135f)+sq((q.y-.012f)/(.0012f+.0082f*op))));if(h.id==3)op=.55f;if(op>.02f){V ey={.50f,.47f,.42f};F ir=ss(.0060f,.0048f,sqrtf(sq(ex)+sq(q.y-.010f)));ey=mixv(ey,{.012f,.008f,.006f},ir);a=mixv(a,ey,ew);}}a=a*(1-.8f*ss(.021f,.015f,fabsf(ex))*gs((q.y-.037f-.10f*ex*0)/.0045f));a=a*(1-.6f*gs((q.y+.058f)/.004f)*ss(.028f,.018f,fabsf(q.x)));
      F mo=gs((q.y+.040f)/.006f)*ss(.034f,.024f,fabsf(q.x));if(h.id==3)a=mixv(a,{.03f,.02f,.015f},mo);}}break;}
  case SHIRT:a={.105f,.135f,.165f};sp=.05f;break;case TROU:a={.055f,.058f,.066f};sp=.04f;break;case HAIR:a={.013f,.010f,.009f};sp=.10f;gl=12;break;case SHOE:a={.045f,.040f,.045f};sp=.2f;break;
  case WOOD:a={.36f,.21f,.09f};sp=.2f;gl=30;break;case MOP:{F an=atan2f(p.x-cl.pos.x,p.z-cl.pos.z);a=V{.36f,.33f,.27f}*(.55f+.8f*n2(p.x*60,p.z*60+p.y*9));sp=.12f;(void)an;break;}
  case SARI:{V q=gh.local(p);F an=atan2f(q.x,q.z);a=V{.30f,.012f,.020f}*(.7f+.5f*fb(an*9,q.y*7,3));F bd=ss(.262f,.252f,q.y)+gs((q.y-1.17f-.95f*q.x)/.020f)*(q.z>0&&q.y>.98f&&q.y<1.45f);F zr=.5f+.5f*sinf(an*70)*sinf(q.y*240);a=mixv(a,V{.60f,.36f,.085f}*(.55f+.6f*zr),sat(bd));F bt=ss(.012f,.008f,len(V{fmodf(fabsf(an)*.20f+.03f*((int)floorf(q.y/.11f)&1),.06f)-.03f,fmodf(q.y,.11f)-.055f,0}));a=mixv(a,{.55f,.33f,.08f},bt*.75f*(q.y<.98f));sp=.22f+.5f*sat(bd);gl=22;if(n.y<-.55f&&q.y<.30f){a=a*.02f;sp=0;}a=a*(1-.5f*ss(.55f,.1f,q.y)*.8f);break;}
  case PALE:{a={.40f,.43f,.40f};sp=.28f;gl=26;wr=.30f;V q=gh.headLocal(gh.local(p));F vein=powf(1-fabsf(2*fb(p.x*16+3,p.y*16+p.z*9,4)-1),11);a=a*(1-.30f*vein);
    if(q.y>-.12f&&q.y<.13f&&fabsf(q.x)<.09f&&q.z>.02f){F ex=fabsf(q.x)-.031f;F so=gs(ex/.0215f)*gs((q.y-.012f)/.0185f);a=mixv(a,{.010f,.004f,.006f},ss(.16f,.62f,so));F pu=ss(.0036f,.0016f,sqrtf(sq(ex)+sq(q.y-.010f)));sk=pu*gh.eye;
      F sm=gh.smile,mw=.020f+.030f*sm,my=-.055f+sm*.30f*q.x*q.x/.030f;F th=(.0022f+.0078f*sm)*sqrtf(sat(1-sq(q.x/mw)));F mo=ss(th+.0018f,th-.0012f,fabsf(q.y-my))*(fabsf(q.x)<mw);V mc={.020f,.004f,.006f};
      F tt=sm>.25f?ss(.0018f,.0034f,fabsf(fmodf(fabsf(q.x)+.0035f,.0078f)-.0039f))*0+(fabsf(fmodf(q.x+.5f,.0082f)-.0041f)<.0034f?1.f:0.f):0;F gap=fabsf(q.y-my)>.0011f?1.f:0.f;mc=mixv(mc,{.34f,.30f,.22f},tt*gap*ss(.25f,.6f,sm)*ss(th,th-.0025f,fabsf(q.y-my)));a=mixv(a,mc,mo);a=mixv(a,a*V{.75f,.35f,.35f},gs((q.y-my)/(th+.006f))*(1-mo)*.5f*(fabsf(q.x)<mw*1.05f));
      F bi=ss(.0062f,.0048f,sqrtf(sq(q.x)+sq(q.y-.046f)));a=mixv(a,{.42f,.010f,.018f},bi);}break;}
  case GHAIR:{a={.0065f,.0058f,.0065f};sp=.07f;gl=16;{F st=sinf(p.x*900+11*sinf(p.y*7))*.5f+sinf(p.z*760+p.x*300+9*sinf(p.y*9))*.5f;n=norm(n+V{st*.22f,0,st*.14f});}break;}
  case GOLD:a={.62f,.39f,.10f};sp=1.3f;gl=44;break;case BUCKET:a={.11f,.035f,.030f};sp=.45f;gl=36;if(p.y<.29f&&len(V{p.x-P[B_X],0,p.z-P[B_Z]})<.115f+.1f*p.y)a=a*.4f;break;case SUIT:a={.030f,.026f,.028f};sp=.07f;break;case CLOTH:a=(fmodf(p.y*38+p.x*30+50,2.f)<1.f)?V{.36f,.05f,.035f}:V{.42f,.36f,.26f};break;}
  ao=.55f+.45f*ss(0,.5f,p.y);if(refl)*refl=0;
  V c=light(p,n,v,a*ao,sp*ao,gl,h.id,wr);if(h.m==PALE||h.m==SARI||h.m==GOLD||h.m==GHAIR){V key=norm(V{.35f,.5f,-.75f});c=c+V{.30f,.50f,.66f}*(gh.eye*(h.m==PALE?.26f:.12f)*sat(.35f+.65f*dot(n,key)))*a;}
  return c+V{.85f,.95f,1.f}*(sk*1.1f);}
 if(refl&&h.m!=FLOOR)*refl=0;return light(p,n,v,a*ao,sp*ao,gl,0,wr);}
static V fog(V o,V d,F T,V c){T=min(T,34.f);F ex=expf(-T*.020f);V g={0,0,0};
 for(int k=0;k<NL;k++){F I=P[P_L0+k];if(I<.004f)continue;V q=o-lampPos(k);F b=dot(d,q),c2=dot(q,q)-b*b+.012f;F s=1/sqrtf(c2);F in=s*(atanf((T+b)*s)-atanf(b*s));g=g+WARM*(I*in*.0125f);}
 F W=P[P_WIN];V q=o-V{0,1.5f,ZE-.3f};F b=dot(d,q),c2=dot(q,q)-b*b+.30f,s=1/sqrtf(c2);g=g+V{.30f,.55f,.85f}*(W*.050f*s*(atanf((T+b)*s)-atanf(b*s)));
 return c*ex+g+V{.0045f,.0065f,.0085f}*(1-ex);}
static V radiance(V o,V d){Hit h;trace(o,d,false,h);F r=0;V rn={0,1,0};V c=shadeHit(o,d,h,false,&r,&rn);
 if(r>.004f){V p=o+d*h.t;V rd=d-rn*(2*dot(d,rn));if(rd.y<.002f)rd.y=.002f;rd=norm(rd);Hit g;V ro=p+V{0,.002f,0};trace(ro,rd,true,g);V e=shadeHit(ro,rd,g,true,nullptr,nullptr);e=fog(ro,rd,g.t,e);c=c*(1-r*.75f)+e*r*V{.93f,1.f,.97f};}
 return fog(o,d,h.t,c);}

struct Im{int w,h;vector<V>c;};
static Im halfs(const Im&a){Im b{a.w/2,a.h/2,{}};b.c.resize(b.w*b.h);for(int y=0;y<b.h;y++)for(int x=0;x<b.w;x++){int k=2*(y*a.w+x);b.c[y*b.w+x]=(a.c[k]+a.c[k+1]+a.c[k+a.w]+a.c[k+a.w+1])*.25f;}return b;}
static void blur(Im&a,int r){vector<V>t(max(a.w,a.h));F k=1.f/(2*r+1);for(int q=0;q<2;q++){for(int y=0;y<a.h;y++){V*R=&a.c[y*a.w];V s=R[0]*r;for(int i=0;i<=r;i++)s=s+R[min(i,a.w-1)];for(int x=0;x<a.w;x++){t[x]=s*k;s=s+R[min(x+r+1,a.w-1)]-R[max(x-r,0)];}copy(t.begin(),t.begin()+a.w,R);}
  for(int x=0;x<a.w;x++){auto G=[&](int y){return a.c[min(max(y,0),a.h-1)*a.w+x];};V s=G(0)*r;for(int i=0;i<=r;i++)s=s+G(i);for(int y=0;y<a.h;y++){t[y]=s*k;s=s+G(y+r+1)-G(y-r);}for(int y=0;y<a.h;y++)a.c[y*a.w+x]=t[y];}}}
static V samp(const Im&a,F x,F y){x=min(max(x,0.f),a.w-1.001f);y=min(max(y,0.f),a.h-1.001f);int i=x,j=y;F u=x-i,v=y-j;const V*p=&a.c[j*a.w+i];return mixv(mixv(p[0],p[1],u),mixv(p[a.w],p[a.w+1],u),v);}
static inline F aces(F x){return sat(x*(2.51f*x+.03f)/(x*(2.43f*x+.59f)+.14f));}

int main(int c,char**v){if(c<6)return 1;int W=atoi(v[1]),Hh=atoi(v[2]),first=atoi(v[4]),cnt=atoi(v[5]),spp=c>6?atoi(v[6]):1;FILE*f=fopen(v[3],"r");if(!f)return 2;vector<vector<F>>all;while(1){vector<F>r(P_N);int i=0;for(;i<P_N;i++)if(fscanf(f,"%f",&r[i])!=1)break;if(i<P_N){if(i)return 3;break;}all.push_back(r);}fclose(f);
 vector<uint8_t>out(W*Hh*3);
 for(int q=first;q<first+cnt&&q<(int)all.size();q++){copy(all[q].begin(),all[q].end(),P);
  cl={{P[C_X],0,P[C_Z]},P[C_YAW],P[C_PITCH],P[C_HYAW],P[C_LEAN],{P[C_MX],.03f,P[C_MZ]},false,false,true};cl.set();
  mg={{P[M_X],0,P[M_Z]},P[M_YAW],P[P_FOCUS],0,0,{0,0,0},false,true,false};mg.set();gh={{P[G_X],0,P[G_Z]},P[G_YAW],P[G_TILT],P[G_SMILE],P[G_ARM],P[G_EYE],P[G_LEAN],P[G_PITCH]};gWorld=P[G_WORLD]>.5f;gMirror=P[G_MIRROR]>.5f;
  V e={P[P_EX],P[P_EY],P[P_EZ]},fw=norm(V{P[P_TX],P[P_TY],P[P_TZ]}-e),rt=norm(cross({0,1,0},fw)),up=cross(fw,rt);F R=P[P_ROLL];V r2=rt*cosf(R)+up*sinf(R);up=up*cosf(R)-rt*sinf(R);rt=r2;F k=tanf(P[P_FOV]*.5f*.0174533f);
  Im im{W,Hh,{}};im.c.resize(W*Hh);static const F ox[4]={.25f,.75f,.125f,.875f},oy[4]={.25f,.75f,.875f,.125f};
  for(int y=0;y<Hh;y++)for(int x=0;x<W;x++){V a={0,0,0};for(int s=0;s<spp;s++){F sx=spp>1?ox[s]:.5f,sy=spp>1?oy[s]:.5f;F px=((x+sx)/W*2-1)*k*W/Hh,py=(1-(y+sy)/Hh*2)*k;V z=radiance(e,norm(fw+rt*px+up*py));F m=1/(1+max(z.x,max(z.y,z.z))*.35f);a=a+z*m;}a=a*(1.f/spp);F m=1/max(.05f,1-max(a.x,max(a.y,a.z))*.35f);im.c[y*W+x]=a*m;}
  Im b=halfs(halfs(im));for(V&z:b.c){F l=max(z.x,max(z.y,z.z));z=z*(sat((l-.55f)/(l+.01f)));}Im b2=halfs(b);blur(b,max(1,W/270));blur(b2,max(2,W/90));
  F ex=P[P_EXPO];uint32_t sd=q*7919u;
  for(int y=0;y<Hh;y++)for(int x=0;x<W;x++){V z=im.c[y*W+x]+samp(b,(x+.5f)/4-.5f,(y+.5f)/4-.5f)*.16f+samp(b2,(x+.5f)/8-.5f,(y+.5f)/8-.5f)*.20f;
   F dx=(x-W*.5f)/W,dy=(y-Hh*.5f)/Hh;F vg=1-.55f*ss(.28f,.80f,sqrtf(dx*dx*.9f+dy*dy*1.25f));z=z*(ex*vg*2.15f);V t={aces(z.x),aces(z.y),aces(z.z)};F l=t.x*.25f+t.y*.65f+t.z*.1f;t=mixv({l,l,l},t,1.08f);t=t+V{-.004f,.004f,.010f}*(1-l);
   F gr=(h1(sd+x*1973u+y*9277u)-.5f)*(.030f*(1-.5f*l));uint8_t*o=&out[(y*W+x)*3];for(int i=0;i<3;i++){F u=i==0?t.x:i==1?t.y:t.z;u=powf(sat(u),1/2.2f)+gr;o[i]=(uint8_t)(sat(u)*255+.5f);}}
  fwrite(out.data(),1,out.size(),stdout);fflush(stdout);}
 return 0;}

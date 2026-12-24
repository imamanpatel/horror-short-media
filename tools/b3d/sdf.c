// Sculpts (head, torso, hands) as smooth signed distance fields. gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC
#include <math.h>
#include <stdlib.h>
typedef struct{float x,y,z;} V;
static inline V v(float x,float y,float z){V a={x,y,z};return a;}
static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline float len(V a){return sqrtf(dot(a,a));}
static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;}
static inline float cl(float a,float lo,float hi){return mn(mx(a,lo),hi);}
static inline float smin(float a,float b,float k){float h=mx(k-fabsf(a-b),0)/k;return mn(a,b)-h*h*k*.25f;}
static inline float smax(float a,float b,float k){return -smin(-a,-b,k);}
static inline float sph(V p,V c,float r){return len(sub(p,c))-r;}
static inline float ell(V p,V c,V r){p=sub(p,c);V a=v(p.x/r.x,p.y/r.y,p.z/r.z),b=v(a.x/r.x,a.y/r.y,a.z/r.z);float k0=len(a),k1=len(b);return k1<1e-6f?-mn(r.x,mn(r.y,r.z)):k0*(k0-1)/k1;}
static inline float cap(V p,V a,V b,float r1,float r2){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,v(ba.x*h,ba.y*h,ba.z*h)))-(r1+(r2-r1)*h);}
static inline float rbox(V p,V c,V b,float r){p=sub(p,c);V q=v(fabsf(p.x)-b.x+r,fabsf(p.y)-b.y+r,fabsf(p.z)-b.z+r);return len(v(mx(q.x,0),mx(q.y,0),mx(q.z,0)))+mn(mx(q.x,mx(q.y,q.z)),0)-r;}
/* head params: 0 upper lid angle(rad above horizon) 1 lower lid angle 2 mouth open 3 mouth width 4 smile 5 brow raise 6 jaw width 7 nose size 8 female 9 gaunt 10 browknit */
#define EX .365f
#define EY -.70f
#define EZ .02f
#define ER .275f
static float head(V p,const float*q){
  float ax=fabsf(p.x); V m=v(ax,p.y,p.z); float open=q[2],W=q[3],sm=q[4],jw=q[6];
  float d=ell(p,v(0,.10f,.30f),v(.90f,1.0f,.93f));
  float jz=-open*.16f;
  d=smin(d,ell(p,v(0,-.20f,-.38f+jz*.4f),v(.66f*jw,.66f,.70f-jz*.5f)),.38f);
  d=smin(d,ell(p,v(0,-.60f,-.93f+jz),v(.24f*jw,.20f,.17f)),.28f);
  d=smin(d,cap(m,v(.58f*jw,.12f,-.45f),v(.30f*jw,-.42f,-.88f+jz),.16f,.13f),.24f);      // jaw line
  d=smin(d,sph(m,v(.40f,-.60f,-.30f+sm*.05f),.27f-.08f*q[9]),.30f);                      // cheeks
  d=smin(d,cap(m,v(.14f,-.86f,.30f+q[5]*.05f-q[10]*.05f),v(.55f,-.70f,.33f+q[5]*.06f),.09f,.08f),.20f); // brow
  if(q[9]>0) d=smax(d,-sph(m,v(.66f,-.62f,-.50f),.22f*q[9]),.25f);
  V e=v(EX,EY,EZ);
  d=smax(d,-sph(m,e,ER+.012f),.10f);                                                      // socket
  // lids: shell around the eyeball, cut open between the two lid angles
  V pe=sub(m,e); float re=len(pe); float shell=fabsf(re-(ER+.012f))-.024f;
  float cx=cl(1.f-(pe.x-.01f)*(pe.x-.01f)/(.27f*.27f),0,1); float arch=sqrtf(cx);
  float ang=atan2f(pe.z,-pe.y+1e-5f); float up=q[0]*arch+.02f+(pe.x*.10f), lo=-q[1]*arch-.02f+(pe.x*.10f);
  float inside=mn(up-ang,ang-lo)*re;            // >0 in the opening
  float lids=smax(shell,inside,.022f); lids=mx(lids,pe.y-.06f);
  // nose
  float ns=q[7];
  d=smin(d,cap(p,v(0,-.86f,.16f),v(0,-1.05f,-.22f),.065f,.085f*ns),.16f);
  d=smin(d,sph(p,v(0,-1.085f,-.275f),.105f*ns),.10f);
  d=smin(d,sph(m,v(.105f*ns,-1.0f,-.315f),.070f*ns),.07f);
  d=smax(d,-ell(m,v(.055f*ns,-1.06f,-.385f),v(.032f,.05f,.04f)),.03f);
  d=smin(d,lids,.15f);
  // mouth
  float mw=.22f*W, t=cl(ax/mw,0,1), th=sqrtf(mx(1-t*t,0)), mz=-.62f+sm*t*t*.07f; float my=-.835f+.62f*ax*ax;
  d=smin(d,ell(p,v(0,-.62f,-.62f),v(.34f*W,.24f,.24f)),.18f);                                 // muzzle
  float bow=.012f*(cosf(cl(ax*22.f,0,3.14159f))*-.5f);
  float lipu=len(v(mx(ax-mw,0),(p.y-my)*.9f,(p.z-(mz+.030f+open*.05f*th+bow))*1.15f))-(.010f+.034f*th);
  float lipl=len(v(mx(ax-mw*.86f,0),(p.y-my-.006f)*.9f,p.z-(mz-.040f-open*.24f*th)))-(.010f+.044f*th);
  d=smin(d,lipu,.07f); d=smin(d,lipl,.07f);
  float gap=.003f+open*.145f*th; float slit=mx(fabsf(p.z-(mz-.004f-open*.095f*th))-gap, mx(ax-mw*.98f,p.y+.45f));
  d=smax(d,-slit,.030f);
  // ears
  V er=sub(m,v(.90f,.10f,-.02f)); float c=cosf(.35f),s=sinf(.35f); V el=v(er.x*c-er.y*s,er.x*s+er.y*c,er.z);
  float ear=ell(el,v(0,0,0),v(.075f,.17f,.25f)); ear=smax(ear,-ell(el,v(.055f,-.01f,.02f),v(.06f,.115f,.175f)),.04f);
  ear=smin(ear,ell(el,v(.02f,-.01f,-.03f),v(.04f,.05f,.09f)),.05f);
  d=smin(d,ear,.07f);
  d=smin(d,cap(p,v(0,.18f,-.55f),v(0,.24f,-1.75f),.33f-.05f*q[8],.38f-.08f*q[8]),.20f);        // neck
  d=smin(d,cap(m,v(.36f,.05f,-.8f),v(.06f,-.12f,-1.75f),.07f,.06f),.18f);
  if(q[8]<.5f) d=smin(d,sph(p,v(0,-.135f,-1.18f),.035f),.10f);
  return d;}
static float fold(V p,float a){return a*(sinf(p.x*3.1f+sinf(p.z*2.3f+p.y)*1.6f)*.5f+sinf(p.z*5.3f+sinf(p.x*3.7f)*1.9f+p.y*2.f)*.35f+sinf((p.x+p.z)*9.f+sinf(p.z*4.f)*2.f)*.14f);}
/* torso params: 0-2 L elbow,3-5 L wrist,6-8 R elbow,9-11 R wrist (kurta, sleeves) 12 folds */
static float torso(V p,const float*q){
  p.z-=.24f; V m=v(fabsf(p.x),p.y,p.z);
  float d=ell(p,v(0,.25f,-3.3f),v(1.12f,.76f,1.55f));
  d=smin(d,cap(p,v(0,.25f,-3.3f),v(0,.28f,-6.f),1.00f,1.12f),.5f);
  d=smin(d,cap(m,v(.22f,.28f,-1.98f),v(1.14f,.28f,-2.42f),.30f,.40f),.45f);
  for(int s=0;s<2;s++){float sx=s?1.f:-1.f;V sh=v(sx*1.20f,.28f,-2.48f),e=v(q[s*6],q[s*6+1],q[s*6+2]-.24f),w=v(q[s*6+3],q[s*6+4],q[s*6+5]-.24f);
    float a=cap(p,sh,e,.40f,.33f); V u=sub(w,e);V we=v(e.x+u.x*.86f,e.y+u.y*.86f,e.z+u.z*.86f); a=smin(a,cap(p,e,we,.33f,.27f),.16f);
    V pe=sub(p,e); a+=.035f*sinf(len(pe)*17.f)*expf(-dot(pe,pe)*2.2f); d=smin(d,a,.22f);}
  d+=fold(p,q[12]);
  V na=v(0,.20f,-1.3f),nb=v(0,.22f,-2.3f);
  d=smin(d,cap(p,v(0,.21f,-1.85f),nb,.44f,.52f),.30f);                                          // cloth rises to the collar
  float hole=mx(cap(p,na,nb,.40f,.40f),-(p.z+2.25f)); d=smax(d,-hole,.05f);
  float col=mx(fabsf(cap(p,na,nb,.455f,.475f))-.034f,mx(p.z+1.60f+.16f*p.y,-(p.z+2.1f))); 
  float slit=mx(mx(fabsf(p.x)-(.015f+.10f*cl((p.z+2.55f)/.9f,0,1)),p.y+.05f),-(p.z+2.62f));
  col=smax(col,-slit,.03f); d=smin(d,col,.06f); d=smax(d,-mx(slit,-(d+.13f)),.035f);
  float pl=mx(fabsf(p.x)-.13f,mx(p.z+2.1f,-(p.z+4.2f))); if(p.y<0) d-=.018f*cl(-pl/.03f,0,1);        // placket band
  return d;}
/* chain of capsules: n, then n*(ax ay az bx by bz r1 r2 k) */
static float chain(V p,const float*q){int n=(int)q[0];float d=1e9f;const float*c=q+1;for(int i=0;i<n;i++,c+=9){float e=cap(p,v(c[0],c[1],c[2]),v(c[3],c[4],c[5]),c[6],c[7]);d=i?smin(d,e,c[8]):e;}return d;}
static float eval(int kind,V p,const float*q){return kind==0?head(p,q):kind==1?torso(p,q):chain(p,q);}
void grid(int kind,const float*q,const float*o,float h,int nx,int ny,int nz,float*out){
  const int B=6; int bx=(nx+B-1)/B,by=(ny+B-1)/B,bz=(nz+B-1)/B; float R=h*B*.95f+ .06f;
  #pragma omp parallel for collapse(2) schedule(dynamic)
  for(int i=0;i<bx;i++)for(int j=0;j<by;j++)for(int k=0;k<bz;k++){
    V c=v(o[0]+(i*B+B*.5f)*h,o[1]+(j*B+B*.5f)*h,o[2]+(k*B+B*.5f)*h); float dc=eval(kind,c,q); int skip=fabsf(dc)>R*1.6f;
    for(int a=i*B;a<nx&&a<(i+1)*B;a++)for(int b=j*B;b<ny&&b<(j+1)*B;b++)for(int e=k*B;e<nz&&e<(k+1)*B;e++)
      out[((size_t)a*ny+b)*nz+e]=skip?dc:eval(kind,v(o[0]+a*h,o[1]+b*h,o[2]+e*h),q);}
}
void points(int kind,const float*q,const float*p,int n,float*out){
  #pragma omp parallel for
  for(int i=0;i<n;i++)out[i]=eval(kind,v(p[3*i],p[3*i+1],p[3*i+2]),q);}

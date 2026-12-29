// Andén elevado, trazado de rayos. Guarda 7 luces por separado para poder iluminarlo de día o de noche.
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct {float x,y,z;} V;
static inline V v(float x,float y,float z){return (V){x,y,z};}
static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);} static inline V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V nor(V a){return mul(a,1/sqrtf(dot(a,a)));}
static inline V mix(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
typedef struct {uint64_t s;} R; static inline float rnd(R*r){r->s^=r->s<<13;r->s^=r->s>>7;r->s^=r->s<<17;return (r->s>>40)*(1.f/16777216.f);}
static inline float h1(int a,int b,int c){uint32_t n=a*374761393u+b*668265263u+c*2147483647u;n=(n^(n>>13))*1274126177u;n^=n>>16;return (n&0xffffff)/16777216.f;}
static float vn(float x,float y){int i=floorf(x),j=floorf(y);float a=x-i,b=y-j;a=a*a*(3-2*a);b=b*b*(3-2*b);return (h1(i,j,7)*(1-a)+h1(i+1,j,7)*a)*(1-b)+(h1(i,j+1,7)*(1-a)+h1(i+1,j+1,7)*a)*b;}
static float fbm(float x,float y){float s=0,a=.5;for(int i=0;i<5;i++){s+=a*vn(x,y);x*=2.03f;y*=2.03f;a*=.5f;}return s;}
enum{CONC,PLAT,TREN,EDIF,METAL,TECHO,LAMP,ACENTO,PANEL,RIEL,BANCA,PISO,CAMA,POSTE2};
#define MX 256
static float X0[MX]__attribute__((aligned(64))),X1[MX],Y0[MX],Y1[MX],Z0[MX],Z1[MX]; static int M[MX],N=0;
static void box(float x0,float x1,float y0,float y1,float z0,float z1,int m){X0[N]=x0;X1[N]=x1;Y0[N]=y0;Y1[N]=y1;Z0[N]=z0;Z1[N]=z1;M[N++]=m;}
#define TX0 1.12f
#define TX1 3.62f
#define TY0 -0.85f
#define TY1 2.45f
static float TZ=7.2f; static int cochesN=5;
// caja redondeada (Quilez)
static float rbox(V ro,V rd,V size,float rad){
  V m=v(1/rd.x,1/rd.y,1/rd.z),n=had(m,ro),k=v(fabsf(m.x)*(size.x+rad),fabsf(m.y)*(size.y+rad),fabsf(m.z)*(size.z+rad));
  float t1=fmaxf(fmaxf(-n.x-k.x,-n.y-k.y),-n.z-k.z),t2=fminf(fminf(-n.x+k.x,-n.y+k.y),-n.z+k.z); if(t1>t2||t2<0)return -1;
  V pos=add(ro,mul(rd,t1>0?t1:0)); V s=v(pos.x<0?-1:1,pos.y<0?-1:1,pos.z<0?-1:1); ro=had(ro,s);rd=had(rd,s);pos=had(pos,s);
  pos=sub(pos,size); {float a=pos.x,b=pos.y,c=pos.z; pos=v(fmaxf(a,b),fmaxf(b,c),fmaxf(c,a));}
  if(fminf(fminf(pos.x,pos.y),pos.z)<0) return t1;
  V oc=sub(ro,size),dd=had(rd,rd),oo=had(oc,oc),od=had(oc,rd); float ra2=rad*rad,t=1e20f;
  {float b=dot(oc,rd),c=dot(oc,oc)-ra2,h=b*b-c; if(h>0)t=-b-sqrtf(h);}
  {float a=dd.y+dd.z,b=od.y+od.z,c=oo.y+oo.z-ra2,h=b*b-a*c; if(h>0){h=(-b-sqrtf(h))/a; if(h>0&&h<t&&fabsf(ro.x+rd.x*h)<size.x)t=h;}}
  {float a=dd.z+dd.x,b=od.z+od.x,c=oo.z+oo.x-ra2,h=b*b-a*c; if(h>0){h=(-b-sqrtf(h))/a; if(h>0&&h<t&&fabsf(ro.y+rd.y*h)<size.y)t=h;}}
  {float a=dd.x+dd.y,b=od.x+od.y,c=oo.x+oo.y-ra2,h=b*b-a*c; if(h>0){h=(-b-sqrtf(h))/a; if(h>0&&h<t&&fabsf(ro.z+rd.z*h)<size.z)t=h;}}
  return t>1e19f?-1:t;
}
static V rnorm(V p,V size){V q=v(fabsf(p.x)-size.x,fabsf(p.y)-size.y,fabsf(p.z)-size.z);q=v(fmaxf(q.x,0),fmaxf(q.y,0),fmaxf(q.z,0));q=nor(add(q,v(1e-6,1e-6,1e-6)));return v(p.x<0?-q.x:q.x,p.y<0?-q.y:q.y,p.z<0?-q.z:q.z);}
#define RAD .3f
static const float LC=16.5f;
static inline V csize(){return v((TX1-TX0)/2-RAD,(TY1-TY0)/2-RAD,LC/2-RAD);} static inline V ccen(int i){return v((TX0+TX1)/2,(TY0+TY1)/2,TZ+LC/2+i*(LC+.5f));}
typedef struct{float t;int id;V n;} H; // id>=1000: vagón
static int hit(V o,V d,float tmax,H*h,int any){
  float ix=1/d.x,iy=1/d.y,iz=1/d.z; static __thread float T[MX]__attribute__((aligned(64)));
  for(int i=0;i<N;i++){float a=(X0[i]-o.x)*ix,b=(X1[i]-o.x)*ix,c=(Y0[i]-o.y)*iy,e=(Y1[i]-o.y)*iy,f=(Z0[i]-o.z)*iz,g=(Z1[i]-o.z)*iz;
    float lo=fmaxf(fmaxf(fminf(a,b),fminf(c,e)),fminf(f,g)),hi=fminf(fminf(fmaxf(a,b),fmaxf(c,e)),fmaxf(f,g)); T[i]=(hi>=lo&&lo>1e-3f)?lo:1e9f;}
  float best=tmax;int id=-1; for(int i=0;i<N;i++) if(T[i]<best){best=T[i];id=i; if(any)return 1;}
  V cs=csize(); for(int i=0;i<cochesN;i++){V c=ccen(i);float t=rbox(sub(o,c),d,cs,RAD); if(t>1e-3f&&t<best){best=t;id=1000+i;if(any)return 1;}}
  if(id<0)return 0; h->t=best;h->id=id; V p=add(o,mul(d,best));
  if(id>=1000)h->n=rnorm(sub(p,ccen(id-1000)),cs);
  else{float e[6]={fabsf(p.x-X0[id]),fabsf(p.x-X1[id]),fabsf(p.y-Y0[id]),fabsf(p.y-Y1[id]),fabsf(p.z-Z0[id]),fabsf(p.z-Z1[id])};int k=0;for(int i=1;i<6;i++)if(e[i]<e[k])k=i;
    h->n=k==0?v(-1,0,0):k==1?v(1,0,0):k==2?v(0,-1,0):k==3?v(0,1,0):k==4?v(0,0,-1):v(0,0,1);}
  return 1;
}
#define G 7
typedef struct{V c[G];} L; // 0 cielo de día, 1 sol, 2 cielo de noche, 3 lámparas, 4 tren, 5 ventanas, 6 luz de línea
static float cresta(float az){ // dos volcanes y sierra, en grados
  float a=az*57.3f, r=.7f+.5f*fbm(a*.12f+3,1.5f)+.25f*fbm(a*.6f,8);
  float q=fabsf(a-9.6f); r=fmaxf(r,10.6f-.95f*sqrtf(q*q*.62f+.5f)-.010f*q*q*0+.30f*fbm(a*.9f,4)); r=fmaxf(r,5.6f-.30f*fabsf(a+3.0f)+1.3f*fbm(a*.45f,2)-.6f); return r/57.3f;}
static V diaE(V d){float e=d.y; V c=mix(v(.93,.95,.96),v(.42,.66,.98),ss(-.02,.42,e)); c=mix(c,v(.26,.50,.92),ss(.35,1,e));
  if(e>.02){float n=fbm(d.x/(e+.12f)*1.3f+2,d.z/(e+.12f)*.55f+5);c=mix(c,v(1.05,1.04,1.03),.55f*ss(.5,.78,n)*ss(.03,.2,e));} return c;}
static V nocheE(V d){float e=fmaxf(d.y,0),az=atan2f(d.x,d.z),w=expf(-az*az*.9f); V c=mix(v(.95,.42,.12),v(.40,.24,.36),ss(0,.15,e)); c=mix(v(.24,.18,.38),c,.25f+.75f*w); c=mix(c,v(.055,.085,.30),ss(.06,.42,e)); c=mix(c,v(.012,.020,.085),ss(.35,.95,e)); return c;}
static V env(V d,int noche){ float az=atan2f(d.x,d.z),e=asinf(cl(d.y,-1,1)); V c=noche?nocheE(d):diaE(d);
  if(d.z>0){float k=cresta(az); if(e<k){float nieve=ss(.128f,.142f,e+.016f*fbm(az*120,1))*(k>.125f); V m=noche?mix(v(.10,.075,.17),v(.30,.20,.30),nieve*.6f):mix(v(.52,.62,.74),v(.93,.95,.97),nieve); float b=ss(k,-.02f,e); c=mix(m,noche?v(.42,.22,.26):v(.84,.89,.93),b*.75f);} }
  return c;}
static V sol; 
// luces con muestreo directo: rectángulos horizontales que miran hacia abajo
typedef struct{V c;float hx,hz;int g;V e;} A; static A LU[64]; static int NL=0;
static V albedo; 
static void material(int id,V p,V n,V*alb,float*spec,float*rug,V*em,int*eg){
  *spec=0;*rug=0;*em=v(0,0,0);*eg=-1; V a=v(.5,.5,.5);
  if(id>=1000){ V c=ccen(id-1000); float y=p.y,x=p.x-c.x,z=p.z-(TZ+(id-1000)*(LC+.5f)); a=v(.80,.165,.012);*spec=.05;*rug=.04;
    int frente=n.z<-.6f&&id==1000, lado=fabsf(n.x)>.7f;
    if(frente){ 
      if(y>.78f&&y<1.86f&&fabsf(x)<1.02f){a=v(.012,.015,.02);*spec=.09;*rug=0; if(fabsf(x)<.035f)a=v(.03,.03,.03);
        float ix=x*.9f,iy=y; if(iy<1.7f&&iy>1.0f){*em=mul(v(1,.82,.55),.16f*(1-.5f*fabsf(ix)));*eg=4;} }
      else if(y>1.95f&&y<2.2f&&fabsf(x)<.62f){a=v(.02,.02,.02); if(y>2.0f&&y<2.15f&&fabsf(x)<.55f){*em=v(3.2,1.7,.3);*eg=4;}}
      else if(y<.62f&&y>.50f)a=v(.88,.86,.80);
      else if(fabsf(fabsf(x)-.40f)<.008f&&y<.5f&&y>-.42f)a=v(.35,.09,.01); else if(y<-.12f&&y>-.36f&&fabsf(x)<.30f)a=v(.05,.05,.055);
      else if(y<-.42f)a=v(.05,.05,.055);
      float hx=fabsf(x)-.86f,hy=y-.18f; float r=sqrtf(hx*hx+hy*hy); if(r<.15f){a=v(.6,.6,.6);*em=mul(v(1,.93,.78),r<.115f?46:6);*eg=4;}
      float qx=fabsf(x)-.52f; r=sqrtf(qx*qx+hy*hy); if(r<.075f){*em=v(3,.12,.05);*eg=4;}
    } else if(lado){ float u=fmodf(z+100,3.05f); int puerta=u>1.05f&&u<2.35f; float w=puerta?fabsf(fabsf(u-1.70f)-.32f):fabsf(fmodf(u+3.05f-2.7f,3.05f)-.35f);
      if(puerta&&(fabsf(u-1.7f)<.02f||fabsf(fabsf(u-1.7f)-.65f)<.02f))a=v(.25,.07,.01);
      if(y>.72f&&y<1.72f&&w<(puerta?.24f:.62f)){a=v(.02,.025,.03);*spec=.08;*rug=0;*em=mul(v(1,.86,.62),2.1f*(.75f+.25f*h1((int)(z*1.3f),2,3)));*eg=4;}
      else if(y>.50f&&y<.62f)a=v(.88,.86,.80); else if(y<-.42f)a=v(.05,.05,.055);
    } else if(n.y>.6f)a=v(.50,.50,.50);
    *alb=a;return;}
  int m=M[id];
  switch(m){
   case PLAT: a=v(.60,.58,.55); if(n.y>.5f){ float j=.93f+.07f*fbm(p.x*3,p.z*3); float g=fmodf(p.z+100,1.2f),k=fmodf(p.x+100,1.2f); if(g<.012f||k<.012f)j*=.72f; a=mul(v(.66,.64,.61),j*(.96f+.08f*h1((int)(p.x*220),(int)(p.z*220),1)));*spec=.04;*rug=.12;
       if(p.x>.30f&&p.x<.72f){float bx=fmodf(p.x-.30f,.07f)-.035f,bz=fmodf(p.z+100,.07f)-.035f; float r=sqrtf(bx*bx+bz*bz); a=r<.021f?v(.95,.62,.03):v(.86,.50,.015); if(fmodf(p.z+100,.42f)<.006f)a=v(.45,.28,.02);}
       if(p.x>.86f)a=v(.82,.82,.80);} break;
   case EDIF:{ float w=h1(id,1,1); V pal[6]={{.78,.74,.68},{.70,.52,.40},{.62,.64,.68},{.80,.66,.46},{.74,.50,.46},{.50,.55,.62}}; a=pal[(int)(w*6)]; if(n.y<.5f){ float u=fabsf(n.x)>.5f?p.z:p.x; float pw=1.7f+1.2f*h1(id,2,1),ph=3.1f; int i=floorf(u/pw),j=floorf(p.y/ph); float fu=u/pw-i,fv=p.y/ph-j; int vidrio=h1(id,5,2)>.72f;
       int ven=vidrio?(fu>.05f&&fu<.95f&&fv>.12f&&fv<.95f):(fu>.22f&&fu<.78f&&fv>.3f&&fv<.8f); if(ven&&p.y<Y1[id]-.6f){a=vidrio?v(.16,.24,.32):v(.10,.13,.17);*spec=.06; float q=h1(i*31+id,j,(int)(fabsf(n.x)*3)+4); if(q<.34f){*em=mul(q<.25f?v(1,.62,.26):v(.75,.88,1),.9f+2.2f*h1(i,j,id));*eg=5;}}
       else if(fv<.06f)a=mul(a,.8f);} else a=mul(a,.7f); break;}
   case METAL:a=v(.16,.19,.27);*spec=.05;*rug=.1;break; case POSTE2:a=v(.30,.33,.38);*spec=.05;*rug=.1;break; case TECHO:a=n.y<0?v(.80,.80,.80):v(.30,.33,.40);break;
   case LAMP:a=v(.9,.9,.9);*em=v(9,7.6,5.6);*eg=3;if(n.y>-.5f)*em=v(1.2,1,.75);break; case ACENTO:a=v(.4,.4,.4);*em=v(5,5,5);*eg=6;break;
   case PANEL:a=v(.13,.19,.85);*spec=.04;*rug=.05;break; case RIEL:a=v(.35,.33,.31);*spec=.3;*rug=.12;break; case BANCA:a=v(.42,.24,.12);break;
   case CAMA:a=mul(v(.36,.35,.34),.8f+.3f*fbm(p.x*4,p.z*4));break; case PISO:{float k=fbm(p.x*.03f,p.z*.03f);a=mix(v(.30,.32,.30),v(.24,.34,.20),ss(.45,.6,k));break;}
   default:a=mul(v(.58,.57,.55),.9f+.15f*fbm(p.x*2+p.z,p.y*2));}
  *alb=a;}
static void traza(V o,V d,R*r,L*out,float*niebla){
  V th=v(1,1,1); int directo=1,suave=0; *niebla=1;
  for(int b=0;b<6;b++){ H h; if(!hit(o,d,900,&h,0)){ if(d.y<-.02f&&b==0){} V e0=env(d,0),e2=env(d,1); if(b>0&&!directo){e0=diaE(d);} out->c[0]=add(out->c[0],had(th,e0)); out->c[2]=add(out->c[2],had(th,e2)); return; }
    V p=add(o,mul(d,h.t)),n=h.n; if(dot(n,d)>0)n=mul(n,-1); if(b==0)*niebla=expf(-fmaxf(p.z-25,0)/230.f);
    V a,e;float sp,ru;int eg; material(h.id,p,n,&a,&sp,&ru,&e,&eg);
    if(eg>=0&&(directo||(eg!=3&&eg!=6)))  {V q=had(th,e); if(!directo&&eg==4){q=v(fminf(q.x,1.2f),fminf(q.y,1.2f),fminf(q.z,1.2f));} if(suave){float mq=fmaxf(q.x,fmaxf(q.y,q.z)); if(mq>1.2f)q=mul(q,1.2f/mq);} out->c[eg]=add(out->c[eg],q);}
    p=add(p,mul(n,2e-3f));
    float co=-dot(n,d); if(co<0)co=0; float fr=sp>0?sp+(1-sp)*powf(1-co,5):0; if(sp>0&&sp<.06f)fr*=.55f;
    if(rnd(r)<fr){ V rf=sub(d,mul(n,2*dot(d,n))); if(ru>0){V j;do{j=v(2*rnd(r)-1,2*rnd(r)-1,2*rnd(r)-1);}while(dot(j,j)>1);rf=nor(add(rf,mul(j,ru)));if(dot(rf,n)<=0)rf=sub(rf,mul(n,2*dot(rf,n)));suave=1;} o=p;d=rf;directo=1;continue;}
    th=had(th,a); H s;
    {V sd=nor(add(sol,mul(v(rnd(r)-.5f,rnd(r)-.5f,rnd(r)-.5f),.03f)));float c=dot(n,sd); if(c>0&&!hit(p,sd,900,&s,1))out->c[1]=add(out->c[1],mul(had(th,v(1,.93,.82)),c));}
    {A*l=&LU[(int)(rnd(r)*NL)]; V q=v(l->c.x+(2*rnd(r)-1)*l->hx,l->c.y,l->c.z+(2*rnd(r)-1)*l->hz); V w=sub(q,p); float d2=dot(w,w),di=sqrtf(d2); w=mul(w,1/di); float c=dot(n,w); if(c>0&&w.y>0&&!hit(p,w,di-.02f,&s,1)){float k=c*w.y*4*l->hx*l->hz*NL/(3.14159f*fmaxf(d2,.05f)); out->c[l->g]=add(out->c[l->g],mul(had(th,l->e),fminf(k,12)));}}
    {int k=rnd(r)<.5f; V q=v((TX0+TX1)/2+(k?.86f:-.86f),.18f,TZ-.06f); V w=sub(q,p); float d2=dot(w,w),di=sqrtf(d2);w=mul(w,1/di);float c=dot(n,w); if(c>0&&w.z>0&&!hit(p,w,di-.05f,&s,1)){float f=powf(w.z,6)*22*c/fmaxf(d2,.3f);out->c[4]=add(out->c[4],mul(had(th,v(1,.9,.72)),fminf(f,6)));}}
    if(b>2){float q=fmaxf(th.x,fmaxf(th.y,th.z)); if(rnd(r)>q)return; th=mul(th,1/q);}
    float u1=rnd(r)*6.28318f,u2=rnd(r),r2=sqrtf(u2); V w=n,u=nor(fabsf(w.x)>.1f?v(w.z,0,-w.x):v(0,-w.z,w.y)),t=v(w.y*u.z-w.z*u.y,w.z*u.x-w.x*u.z,w.x*u.y-w.y*u.x);
    d=nor(add(add(mul(u,cosf(u1)*r2),mul(t,sinf(u1)*r2)),mul(w,sqrtf(1-u2)))); o=p; directo=0; }
}
static void mundo(){
  box(-500,500,-8,-7,-20,900,PISO);
  box(-4.2,1.0,-.25,0,-6,140,PLAT); box(-3.6,.7,-7,-.25,-6,140,CONC); box(1.0,7.0,-1.7,-1.25,-6,400,CAMA); 
  float r[4]={1.55f,3.1f,4.75f,6.3f}; for(int i=0;i<4;i++)box(r[i],r[i]+.12f,-1.25,-1.08,-6,300,RIEL);
  box(7.0,11.5,-.25,0,-6,140,PLAT); box(7.3,11,-7,-.25,-6,140,CONC); box(11.3,11.45,0,1.15,-6,140,PANEL);
  box(-4.2,-4.08,0,1.15,-6,140,PANEL); box(-4.24,-4.04,1.15,1.21,-6,140,METAL);
  // techo ligero del andén, con luz continua
  float T0=11.5f; box(-4.1,-.55,3.62,3.78,T0,75,TECHO); for(int i=0;i<8;i++){float z=T0+1+i*8.f;box(-2.52,-2.34,0,3.62,z,z+.18f,METAL);}
  for(int i=0;i<8;i++){float z=T0+1.2f+i*8.f; box(-1.55,-1.40,3.55,3.62,z,z+6.2f,LAMP); LU[NL++]=(A){v(-1.475,3.54,z+3.1f),.075,3.1,3,v(9,7.6,5.6)};}
  box(-.62,-.55,3.56,3.62,T0,75,ACENTO); LU[NL++]=(A){v(-.585,3.55,T0+10),.035,10,6,v(5,5,5)}; LU[NL++]=(A){v(-.585,3.55,T0+40),.035,20,6,v(5,5,5)};
  box(7.4,11.2,3.62,3.78,T0+6,75,TECHO); for(int i=0;i<7;i++){float z=T0+7+i*8.f;box(9.2,9.38,0,3.62,z,z+.18f,METAL); box(8.3,8.45,3.55,3.62,z,z+6.2f,LAMP); if(i<4)LU[NL++]=(A){v(8.375,3.54,z+3.1f),.075,3.1,3,v(9,7.6,5.6)};}
  // lámpara cercana
  box(-2.86,-2.78,0,4.3,9.3,9.38,POSTE2); box(-2.86,-1.62,4.3,4.35,9.29,9.39,POSTE2); box(-2.10,-1.64,4.255,4.30,9.27,9.41,LAMP); LU[NL++]=(A){v(-1.87,4.24,9.34),.23,.07,3,v(60,50,37)}; LU[NL++]=(A){v(1.6,7.0,1.2),.6,.6,3,v(13,10.5,7.2)};
  for(int i=0;i<4;i++){float z=8.4f+i*9; box(-3.75,-3.25,.42,.48,z,z+1.8f,BANCA); box(-3.8,-3.74,.48,.95,z,z+1.8f,BANCA); box(-3.7,-3.3,0,.42,z+.2f,z+.28f,METAL); box(-3.7,-3.3,0,.42,z+1.5f,z+1.58f,METAL);}
  // ciudad
  srand(11); 
  for(int i=0;i<44;i++){ float z=38+i*9.5f+h1(i,1,9)*8,w=9+h1(i,2,9)*12,dp=8+h1(i,3,9)*8,al=5+h1(i,4,9)*15+(h1(i,5,9)>.82f?18*h1(i,7,9)+6:0); int iz=i%2; if(!iz)al=fminf(al,8+h1(i,8,9)*9); float x=iz?-9-w-h1(i,6,9)*(4+z*.22f):16+h1(i,6,9)*(6+z*.30f); box(x,x+w,-7,-7+al+z*.022f,z,z+dp,EDIF);}
  for(int i=0;i<22;i++){ float z=250+h1(i,1,3)*280,w=14+h1(i,2,3)*18,x=-150+i*15.5f+h1(i,3,3)*8,al=9+h1(i,4,3)*14+(h1(i,5,3)>.7f?26*h1(i,6,3):0); if(x<8&&x+w>1.f&&al>12)al=9; box(x,x+w,-7,-7+al,z,z+14,EDIF);}
}
int main(int c,char**a){ int W=atoi(a[1]),HH=atoi(a[2]),S=atoi(a[3]),y0=atoi(a[4]),paso=atoi(a[5]); const char*f=a[6]; float esc=W/393.f,F=430,VX=150,VY=398; if(c>7)TZ=atof(a[7]);
  sol=nor(v(-.62,.78,-.42)); mundo(); fprintf(stderr,"%d cajas, %d luces\n",N,NL); FILE*o=fopen(f,"wb"); float*fila=malloc(W*(G*3+1)*4);
  for(int y=y0;y<HH;y+=paso){ memset(fila,0,W*(G*3+1)*4); for(int x=0;x<W;x++){ R r={(uint64_t)(y*7919+x)*6364136223846793005ull+1442695040888963407ull}; for(int k=0;k<5;k++)rnd(&r); L s={0}; float nb=0; int sq=(int)sqrtf(S);
      for(int k=0;k<sq*sq;k++){ float jx=((k%sq)+rnd(&r))/sq,jy=((k/sq)+rnd(&r))/sq; V d=nor(v(((x+jx)/esc-VX)/F,(VY-(y+jy)/esc)/F,1)); L q={0};float n1; traza(v(0,1.7,0),d,&r,&q,&n1); nb+=n1; for(int g=0;g<G;g++){V z=q.c[g];float mx=fmaxf(z.x,fmaxf(z.y,z.z)); float lim=(g==4)?50:12; if(mx>lim)z=mul(z,lim/mx); if(z.x==z.x)s.c[g]=add(s.c[g],z);} }
      float*p=fila+x*(G*3+1); for(int g=0;g<G;g++){p[g*3]=s.c[g].x/(sq*sq);p[g*3+1]=s.c[g].y/(sq*sq);p[g*3+2]=s.c[g].z/(sq*sq);} p[G*3]=nb/(sq*sq);} fwrite(fila,4,W*(G*3+1),o);} fclose(o); return 0;}

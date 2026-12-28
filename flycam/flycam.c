// flycam.c — máy dựng flycam quy hoạch (18/12/2026): dò tia trên địa hình nhiều lớp ảnh vệ tinh thật + khu công trình minh hoạ.
// flycam <thư mục dữ liệu> <rộng> <mẫu/điểm> < danh sách khung (số nguyên) → stdout: mỗi khung = RGB rộng×cao + độ sâu float (mét) rộng×cao
// Dữ liệu do flycam.py ghi (canh.txt + *.bin). Đơn vị mét, x Đông, y Bắc, z cao. gcc -O3 -march=native -ffast-math flycam.c -lm -lpthread
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <pthread.h>
#define STB_IMAGE_WRITE_IMPLEMENTATION
#include "ext/stb_image_write.h"
#include "ext/lodepng.c"
typedef struct{float x,y,z;}v3;
static inline v3 V(float x,float y,float z){v3 a={x,y,z};return a;}
static inline v3 ad(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline v3 mu(v3 a,float k){return V(a.x*k,a.y*k,a.z*k);}
static inline float dt(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline v3 nz(v3 a){return mu(a,1/sqrtf(dt(a,a)));}
static inline float cl(float x){return x<0?0:x>1?1:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline v3 mx(v3 a,v3 b,float t){return V(a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,a.z+(b.z-a.z)*t);}
#define ML 20
#define MZ 20
#define MK 8
typedef struct{float cx,cy,R;int TN,HN,TL[6];unsigned char*T[6];float*H;}Lop;
typedef struct{float x0,y0,x1,y1;int w,h,ngoai;float r,g,b,cx,cy,CR;unsigned char*m;}Vung;          // ngoai=1: làm tối phía ngoài
typedef struct{float cx,cy,R;int N,ZN;unsigned char*c,*r,*mt;float*hb,*kz;unsigned char*ao;float*hm;float g[10],f;}Khu; // c: mặt bằng RGBA · r: mái RGB + nhóm · hb: cao nhà
static Lop L[ML];static int NL;static Vung Z[MZ];static int NZ;static Khu K[MK];static int NK;
static float LUTs[256],HM,foc;static int W,HH,SP,NF,FS;static float*CAM,*cam;static unsigned char*out;static float*dep,*cz;static int cw,ch,phase,row;static pthread_mutex_t mu_=PTHREAD_MUTEX_INITIALIZER;static v3 SUN;
// khung: 0-2 vị trí · 3-5 điểm nhìn · 6 dịch dọc · 7 nhân cao độ · 8 tối ngoài ranh · 9.. vùng (lan, phủ) · rồi khu (hiện, g1..g8)
static char DIR_[1024];
// bản vẽ quy hoạch phủ mặt đất (banve.txt + b0.bin RGBA + bv.bin mỗi khung: phủ, lan, viền)
#define MB 6
static int BN=0,BW_[MB],BH_[MB];static float BX0[MB],BY0[MB],BX1[MB],BY1[MB],BCX[MB],BCY[MB],BR[MB],*BVF,bvo[MB],bvl[MB],bvg[MB];static unsigned char*BM[MB][6];static int BWL[MB][6],BHL[MB][6];
static char*RA_=0;
typedef struct{int i,w,h;unsigned char*rgb;float*dep;}Job;static pthread_mutex_t JM=PTHREAD_MUTEX_INITIALIZER;static pthread_cond_t JC=PTHREAD_COND_INITIALIZER;static int JN=0;
static void*ghi_job(void*a){Job*j=a;size_t m=(size_t)j->w*j->h;char fa[1300],fd[1300],ft[1310];snprintf(fa,1300,"%s/%04d.jpg",RA_,j->i);snprintf(fd,1300,"%s/%04dd.png",RA_,j->i);snprintf(ft,1310,"%s.tmp",fd);
 stbi_write_jpg(fa,j->w,j->h,3,j->rgb,96);unsigned char*d16=malloc(m*2);float LD=logf(1e6f);for(size_t k=0;k<m;k++){float v=logf(j->dep[k]>1?j->dep[k]:1)/LD*65535.f;unsigned u=v<0?0:v>65535?65535:(unsigned)v;d16[2*k]=u>>8;d16[2*k+1]=u&255;}
 LodePNGState st;lodepng_state_init(&st);st.info_raw.colortype=LCT_GREY;st.info_raw.bitdepth=16;st.info_png.color.colortype=LCT_GREY;st.info_png.color.bitdepth=16;st.encoder.auto_convert=0;st.encoder.filter_strategy=LFS_ZERO;st.encoder.zlibsettings.windowsize=2048;st.encoder.zlibsettings.lazymatching=0;
 unsigned char*png=0;size_t ps=0;lodepng_encode(&png,&ps,d16,j->w,j->h,&st);lodepng_state_cleanup(&st);if(png){lodepng_save_file(png,ps,ft);free(png);}remove(fd);rename(ft,fd);
 printf("KHUNG %d\n",j->i);fflush(stdout);free(d16);free(j->rgb);free(j->dep);free(j);pthread_mutex_lock(&JM);JN--;pthread_cond_broadcast(&JC);pthread_mutex_unlock(&JM);return 0;}
static void*rd(const char*f,size_t n){char b[1200];snprintf(b,1200,"%s/%s",DIR_,f);void*p=malloc(n);FILE*q=fopen(b,"rb");if(!q||fread(p,1,n,q)!=n){fprintf(stderr,"loi doc %s\n",b);exit(1);}fclose(q);return p;}
static inline float bl(const float*a,int n,float u,float v){if(u<0)u=0;if(v<0)v=0;if(u>n-1.01f)u=n-1.01f;if(v>n-1.01f)v=n-1.01f;int i=u,j=v;float p=u-i,q=v-j;const float*b=a+(size_t)j*n+i;return(b[0]*(1-p)+b[1]*p)*(1-q)+(b[n]*(1-p)+b[n+1]*p)*q;}
static inline float bien(const Lop*l,float x,float y){float m=fmaxf(fabsf(x-l->cx),fabsf(y-l->cy))/l->R;return m>=.995f?0:m<.86f?1:1-ss(.86f,.995f,m);}
static inline float hl(const Lop*l,float x,float y){int n=l->HN;return bl(l->H,n,((x-l->cx)/l->R+1)*.5f*n-.5f,(1-(y-l->cy)/l->R)*.5f*n-.5f);}
static inline int trong(const Khu*k,float x,float y,float m){return fabsf(x-k->cx)<k->R*m&&fabsf(y-k->cy)<k->R*m;}
static inline size_t ok(const Khu*k,float x,float y,int*U,int*Vv){int u=((x-k->cx)/k->R+1)*.5f*k->N,v=(1-(y-k->cy)/k->R)*.5f*k->N;u=u<0?0:u>=k->N?k->N-1:u;v=v<0?0:v>=k->N?k->N-1:v;*U=u;*Vv=v;return(size_t)v*k->N+u;}
static inline float nha(const Khu*k,float x,float y){if(k->f<=0||!trong(k,x,y,.995f))return 0;int u,v;size_t i=ok(k,x,y,&u,&v);float h=k->hb[i];return h>0?h*k->g[k->r[i*4+3]]:0;}
static float dat(float x,float y){float w=1,h=0;for(int k=NL-1;k>=0;k--){float b=k?bien(L+k,x,y):1;if(b<=0)continue;h+=w*b*hl(L+k,x,y);w*=1-b;if(w<1e-3f)break;}
 for(int k=0;k<NK;k++)if(K[k].f>0&&trong(K+k,x,y,.995f)){int u,v;size_t i=ok(K+k,x,y,&u,&v);float a=K[k].c[i*4+3]/255.f*K[k].f;if(a>0)h=h*(1-a)+a*bl(K[k].kz,K[k].ZN,((x-K[k].cx)/K[k].R+1)*.5f*K[k].ZN-.5f,(1-(y-K[k].cy)/K[k].R)*.5f*K[k].ZN-.5f);}
 return h*cam[7];}
static inline float cao(float x,float y){float h=dat(x,y);for(int k=0;k<NK;k++)h+=nha(K+k,x,y);return h;}
static v3 tx(const Lop*l,float x,float y,float fp){float u=((x-l->cx)/l->R+1)*.5f,v=(1-(y-l->cy)/l->R)*.5f,px=fp/(2*l->R/l->TN);int m_=px<1.4f?0:px<2.8f?1:px<5.6f?2:px<11.2f?3:px<22.4f?4:5,m=l->TL[m_];const unsigned char*t=l->T[m_];u=u*m-.5f;v=v*m-.5f;if(u<0)u=0;if(v<0)v=0;if(u>m-1.01f)u=m-1.01f;if(v>m-1.01f)v=m-1.01f;int i=u,j=v;float p=u-i,q=v-j;const unsigned char*a=t+((size_t)j*m+i)*3,*b=a+m*3;
#define S(o) ((LUTs[a[o]]*(1-p)+LUTs[a[o+3]]*p)*(1-q)+(LUTs[b[o]]*(1-p)+LUTs[b[o+3]]*p)*q)
 return V(S(0),S(1),S(2));}
static unsigned char*MAY;
static float nh(float x,float y){x-=floorf(x);y-=floorf(y);float u=x*1023.999f,v=y*1023.999f;int i=u,j=v;float p=u-i,q=v-j;int a=(i+1)&1023,b=(j+1)&1023;return((MAY[j*1024+i]*(1-p)+MAY[j*1024+a]*p)*(1-q)+(MAY[b*1024+i]*(1-p)+MAY[b*1024+a]*p)*q)/255.f;}
static float may_(float x,float y){float a=nh(x/31000.f,y/31000.f)*.58f+nh((.8f*x+.6f*y)/11300.f+.3f,(.8f*y-.6f*x)/11300.f+.7f)*.28f+nh((.6f*x-.8f*y)/2900.f,(.6f*y+.8f*x)/2900.f)*.14f;return ss(.54f,.76f,a);}
static int gankhu(v3 o,v3 d,float t){int r=0;float x=o.x+d.x*t,y=o.y+d.y*t;for(int k=0;k<NK;k++)if(K[k].f>0&&trong(K+k,x,y,1.02f)){int u,v;if(K[k].c[ok(K+k,x,y,&u,&v)*4+3]>127)return k+1;if(!r)r=k+1;}return r;}   // khu chồng khung: lấy khu có mặt bằng tại điểm đó
static inline float hmx(const Khu*k,float x,float y){int M=k->N/32,u=((x-k->cx)/k->R+1)*.5f*M,v=(1-(y-k->cy)/k->R)*.5f*M;if(u<0||v<0||u>=M||v>=M)return 0;return k->hm[v*M+u];}
static void taohm(Khu*k){int M=k->N/32;float*a=calloc(M*M,4);k->hm=malloc(M*M*4);for(int y=0;y<k->N;y++)for(int x=0;x<k->N;x++){float h=k->hb[(size_t)y*k->N+x],*q=a+(y/32)*M+x/32;if(h>*q)*q=h;}
 for(int y=0;y<M;y++)for(int x=0;x<M;x++){float m=0;for(int q=-2;q<=2;q++)for(int s=-2;s<=2;s++){int X=x+s,Y=y+q;if(X<0||Y<0||X>=M||Y>=M)continue;if(a[Y*M+X]>m)m=a[Y*M+X];}k->hm[y*M+x]=m;}free(a);}
static float di(v3 o,v3 d,float t0,float tmax,float px,int*hit){*hit=0;float top=HM*cam[7]+(NK&&K[0].f>0?150:60);
 if(o.z>top){if(d.z>-1e-4f)return tmax;float a=(top-o.z)/d.z;if(a>t0)t0=a;}
 int lai=0;batdau:;float t=t0,pt=t0;
 for(int n=0;n<420;n++){float x=o.x+d.x*t,y=o.y+d.y*t,z=o.z+d.z*t,g=z-cao(x,y);
  if(g<0&&n==0&&t>2&&lai<12){t0*=.75f;lai++;goto batdau;}
  if(g<0){float a=pt,b=t;for(int k=0;k<9;k++){float e=(a+b)*.5f;if(o.z+d.z*e-cao(o.x+d.x*e,o.y+d.y*e)<0)b=e;else a=e;}*hit=1;return b;}
  pt=t;float st=g*.45f;int gk_;if((gk_=gankhu(o,d,t))){Khu*k=K+gk_-1;float hg=z-dat(x,y)-hmx(k,x,y)*1.25f,lim;if(hg>0)lim=hg>60?36:8+hg*.45f;else{lim=.5f;if(lim<px*t*.9f)lim=px*t*.9f;if(t>400&&lim<t*.0010f)lim=t*.0010f;st=lim;}if(st>lim)st=lim;}
  float mn=px*t*.7f;if(st<mn)st=mn;t+=st;if(t>tmax||(z>top&&d.z>0)||fmaxf(fabsf(x-L[0].cx),fabsf(y-L[0].cy))>L[0].R*.99f)break;}
 return tmax;}
static v3 troi(v3 d){return mx(V(.62f,.70f,.80f),V(.20f,.36f,.62f),sqrtf(cl(d.z*2.2f)));}
static v3 bautroi(v3 d){float z=cl(d.z),sg=cl(dt(nz(V(d.x,d.y,0)),nz(V(SUN.x,SUN.y,0))));v3 c=mx(mx(V(.46f,.60f,.80f),V(1.0f,.84f,.62f),sg*sg*.75f),V(.09f,.24f,.58f),ss(0,.34f,z));
 float k=1/(z+.10f),u=d.x*k*.16f+cam[8]*.35f,v=d.y*k*.16f,m=nh(u,v)*.55f+nh(u*2.7f+.2f,v*2.7f)*.28f+nh(u*7,v*7+.5f)*.17f;return mx(c,mx(V(.98f,.97f,.96f),V(1.25f,1.08f,.86f),sg),ss(.50f,.80f,m)*.75f*ss(.015f,.10f,z));}
static int SAU=0;static __thread int sau=0;
static v3 mau(v3 o,v3 d,float t,float px){float x=o.x+d.x*t,y=o.y+d.y*t,z=o.z+d.z*t,fp=px*t;v3 a=V(0,0,0);float w=1;float min_=1e9f;
 for(int k=NL-1;k>=0;k--){float b=k?bien(L+k,x,y):1;if(b<=0)continue;b*=k?1-ss(2.2f,5.f,fp/(2*L[k].R/L[k].TN)):1;if(b<=0)continue;if(L[k].R/L[k].TN<min_)min_=L[k].R/L[k].TN;a=ad(a,mu(tx(L+k,x,y,fp),w*b));w*=1-b;if(w<1e-3f)break;}
 int gk=gankhu(o,d,t);float e=fmaxf(fp*1.2f,gk?.5f:fminf(8.f,fmaxf(1.2f,min_*2))),zz=(e>30?1.8f:1.f)/1.f;
 v3 n=nz(V(-(dat(x+e,y)-dat(x-e,y))/(2*e)*zz,-(dat(x,y+e)-dat(x,y-e))/(2*e)*zz,1));float ao=1,spec=0,bvk=1;
 if(gk){Khu*k=K+gk-1;int u,v;size_t i=ok(k,x,y,&u,&v);const unsigned char*c=k->c+i*4;float al=c[3]/255.f*k->f;
  if(al>0){if(c[0]|c[1]|c[2])a=mx(a,V(LUTs[c[0]],LUTs[c[1]],LUTs[c[2]]),al);n=nz(mx(n,V(0,0,1),al));ao=1-.55f*k->ao[i]/255.f*cl(k->g[3])*al;
   if(k->mt[i]==6&&al>.6f){float s1=1.f/(1+fp*.9f),rx=(nh(x/37.f+cam[8],y/29.f)-.5f)*.10f*s1+(nh(x/210.f,y/190.f-cam[8]*.3f)-.5f)*.05f,ry=(nh(x/31.f+.4f,y/41.f+cam[8])-.5f)*.10f*s1;v3 nw=nz(V(rx,ry,1));float cs=-dt(d,nw);if(cs<.02f)cs=.02f;v3 r=V(d.x+2*cs*nw.x,d.y+2*cs*nw.y,d.z+2*cs*nw.z);if(r.z<.02f)r.z=.02f;r=nz(r);float fr=.04f+.96f*powf(1-cs,5);v3 R0=mx(troi(r),V(.75f,.80f,.86f),.15f);
    if(!sau){sau=1;int h;v3 p=V(x,y,z+.6f);float tt=di(p,r,1.5f,900,px*(1+t*.0015f)*3+.004f,&h);if(h)R0=mau(p,r,tt,px*3);sau=0;}
    float sp=powf(cl(dt(r,SUN)),260)*2.2f;v3 b=mx(V(.012f,.075f,.085f),V(.02f,.12f,.12f),nh(x/900.f,y/700.f));v3 w0=mx(b,R0,cl(fr*1.25f+.07f));w0=V(w0.x+sp,w0.y+sp*.9f,w0.z+sp*.7f);float od=t*fminf(1.f,1500.f/fmaxf(o.z,1));return mx(w0,V(.56f,.63f,.71f),(1-expf(-od/26000.f))*.6f);}}
  float hh=z-dat(x,y),best=0;size_t bi=0;for(int q=-2;q<=2;q++)for(int s=-2;s<=2;s++){int U=u+s,Vv=v+q;if(U<0||Vv<0||U>=k->N||Vv>=k->N)continue;size_t j=(size_t)Vv*k->N+U;float h=k->hb[j]*k->g[k->r[j*4+3]];if(h>best){best=h;bi=j;}}
  if(best>.4f&&hh>.15f){const unsigned char*r=k->r+bi*4;v3 m=V(LUTs[r[0]],LUTs[r[1]],LUTs[r[2]]);
   int mt=k->mt[bi];float q=.9f,hx=nha(k,x-q,y)-nha(k,x+q,y),hy=nha(k,x,y-q)-nha(k,x,y+q);
   if(mt==5){n=nz(V(hx*.30f,hy*.30f,1));a=mu(m,.85f+.5f*cl(hh/7));ao=.50f+.50f*cl(hh/5);bvk=.25f;}
   else if(hh<best-.5f&&(fabsf(hx)>2.2f||fabsf(hy)>2.2f)){if(fabsf(hx)>fabsf(hy)){hx=hx>0?1:-1;hy=0;}else{hy=hy>0?1:-1;hx=0;}
     /* hướng tường thật: lấy vi phân rộng hơn để tường xoay không răng cưa */
     float e1=2.2f,gx=nha(k,x-e1,y)+nha(k,x-e1,y-e1)+nha(k,x-e1,y+e1)-nha(k,x+e1,y)-nha(k,x+e1,y-e1)-nha(k,x+e1,y+e1),gy=nha(k,x,y-e1)+nha(k,x-e1,y-e1)+nha(k,x+e1,y-e1)-nha(k,x,y+e1)-nha(k,x-e1,y+e1)-nha(k,x+e1,y+e1);n=fabsf(gx)+fabsf(gy)>.5f?nz(V(gx,gy,0)):V(hx,hy,0);
     if(mt>=8){   // mặt đứng theo phối cảnh từng dự án (28/12/2026)
      float s_=-n.y*x+n.x*y,FH=mt==14||mt==15?3.45f:3.55f,BW=mt==8||mt==9||mt==12?6.f:mt==10||mt==11?3.f:mt==13?4.6f:mt==14?4.2f:mt==15?4.8f:2.4f,fl=hh/FH,wi=s_/BW;int F=(int)floorf(fl),B=(int)floorf(wi);fl-=F;wi-=floorf(wi);unsigned q_=(unsigned)(B*73856093)^(unsigned)(F*19349663);q_^=q_>>13;float hs=(q_%97)/96.f;
      float mo=cl(1.35f-fp/1.7f);v3 wl,gl0=V(.030f,.048f,.066f),wa,la=V(.05f,.115f,.025f),am=V(.42f,.25f,.10f);float g0=0,lx=0,go=0;
      #define TR(v,a,b) ((v)>(a)&&(v)<(b)?1.f:0.f)
      if(mt==8){wl=V(.050f,.048f,.052f);g0=TR(wi,.10f,.90f)*TR(fl,.20f,.84f);go=TR(fl,0,.11f)*TR(wi,.05f,.95f)+(hs>.52f)*TR(wi,.60f,.88f)*TR(fl,.11f,.92f);lx=(hs<.55f)*TR(fl,.11f,.25f)*TR(wi,.12f,.85f);wa=V(.50f,.21f,.075f);}
      else if(mt==9){wl=V(.70f,.63f,.52f);g0=F==0?TR(wi,.08f,.92f)*TR(fl,.05f,.80f):(TR(wi,.12f,.44f)+TR(wi,.56f,.88f))*TR(fl,.20f,.78f);go=(F>0)*TR(fl,.0f,.07f);lx=(F>0&&hs<.6f)*TR(fl,.07f,.22f)*TR(wi,.1f,.9f);wa=V(.24f,.13f,.075f);}
      else if(mt==10||mt==11){wl=V(.84f,.825f,.79f);g0=F==0?TR(wi,.08f,.92f)*TR(fl,.03f,.82f):TR(wi,.27f,.73f)*TR(fl,.16f,.78f);go=TR(fl,.93f,1.01f)*.35f;lx=(mt==10&&F==1)*TR(fl,.0f,.16f);wa=V(.62f,.60f,.56f);}
      else if(mt==12){wl=V(.80f,.77f,.71f);float la_=(sinf(s_*9.f)*sinf(hh*9.f)>0)?.78f:1.f;if(wi>.08f&&wi<.55f&&F>0)wl=mu(V(.66f,.60f,.50f),mo>.5f?la_:.89f);g0=F==0?TR(wi,.10f,.90f)*TR(fl,.04f,.78f):TR(wi,.60f,.90f)*TR(fl,.10f,.84f);go=TR(wi,.93f,1.01f)+TR(wi,-.01f,.03f);wa=V(.075f,.055f,.045f);}
      else if(mt==13){wl=V(.60f,.60f,.585f);g0=TR(fl,.34f,.95f)*TR(wi,.07f,.93f);lx=TR(fl,.24f,.44f)*(hs<.72f)*TR(wi,.12f,.88f);wa=wl;}
      else if(mt==14){wl=V(.94f,.94f,.93f);g0=TR(wi,.42f,1.01f)*TR(fl,.17f,.98f);lx=(hs<.10f)*TR(fl,.17f,.32f)*TR(wi,.35f,.9f);wa=wl;}
      else if(mt==15){wl=V(.86f,.88f,.90f);float z_=fabsf(wi-.5f)*2.f;if(F&1)z_=1-z_;g0=fabsf(fl-.18f-z_*.42f)<.15f?0:1;gl0=V(.10f,.20f,.27f);wa=wl;}
      else {wl=V(.50f,.55f,.62f);g0=TR(wi,.16f,1.01f)*TR(fl,.10f,.92f);go=(hs>.62f)*g0;wa=V(.50f,.24f,.12f);}
      float tb=mt==8?.46f:mt==9?.38f:mt==10||mt==11?.30f:mt==12?.26f:mt==13?.5f:mt==14?.46f:mt==15?.32f:.7f;g0=g0*mo+(1-mo)*tb;go=cl(go)*mo+(1-mo)*(mt==8?.16f:mt==12?.09f:.03f);lx=cl(lx)*mo+(1-mo)*(mt==8||mt==13?.09f:.02f);
      v3 rd=V(d.x-2*n.x*(d.x*n.x+d.y*n.y),d.y-2*n.y*(d.x*n.x+d.y*n.y),0);rd.z=fabsf(d.z)*.35f+.06f;float cs=fabsf(d.x*n.x+d.y*n.y),fr=.20f+.55f*powf(1-cs,3);v3 gl=mx(gl0,troi(nz(rd)),fr*.62f);if(F==0&&mt!=14&&mt!=15)gl=mx(gl,am,.50f*mo);else if(hs>.86f)gl=mx(gl,am,.30f*mo);
      a=mx(wl,gl,g0);a=mx(a,wa,go);a=mx(a,la,lx);ao=.46f+.54f*cl(hh/9);if(mt==14||mt==15)ao*=1.45f;bvk=.0f;}
     else {
     float s_=-n.y*x+n.x*y,FH=mt==2?4.f:3.5f,BW=mt==2?1.6f:mt==3?4.2f:mt==7?3.4f:2.9f,fl=hh/FH,wi=s_/BW;fl-=floorf(fl);wi-=floorf(wi);float w0=mt==2?((fl>.10f&&wi>.07f)?1:0):mt==3?((fl>.30f&&wi>.10f)?1:0):mt==7?((fl>.08f&&wi>.06f)?1:0):mt==4?0:((fl>.28f&&fl<.80f&&wi>.18f&&wi<.80f)?1:0),tb=mt==2?.84f:mt==3?.63f:mt==7?.86f:mt==4?0:.32f,soft=cl(1.25f-fp/1.5f);w0=w0*soft+(1-soft)*tb;
     v3 wall=mt==2?V(.46f,.52f,.58f):mt==3?V(.70f,.66f,.60f):mt==4?V(.66f,.68f,.70f):mt==7?V(.78f,.80f,.82f):mx(mx(m,V(.80f,.75f,.65f),.80f),V(.86f,.84f,.80f),(bi/97%7)/9.f);
     v3 rd=V(d.x-2*n.x*(d.x*n.x+d.y*n.y),d.y-2*n.y*(d.x*n.x+d.y*n.y),0);rd.z=fabsf(d.z)*.35f+.06f;float cs=fabsf(d.x*n.x+d.y*n.y),fr=.22f+.6f*powf(1-cs,3);v3 gl=mx(mt==2||mt==7?V(.022f,.075f,.125f):V(.035f,.055f,.075f),troi(nz(rd)),mt==2||mt==7?fr*.80f:fr*.52f);a=mx(wall,gl,w0);ao=.42f+.58f*cl(hh/10);bvk=.05f;}}
   else{float sl=sqrtf(hx*hx+hy*hy)/(2*q);if(sl>.08f&&sl<1.5f)n=nz(V(hx/(2*q),hy/(2*q),1));else n=V(0,0,1);a=m;ao=1;bvk=.0f;if(mt==2||mt==3)a=mu(a,.85f+.15f*nh(x/23.f,y/23.f));}}}
 {float l=.3f*a.x+.6f*a.y+.1f*a.z;if(l>.22f&&n.z>.5f){float k=(.22f+(l-.22f)*.55f)/l;a=mu(a,k);l*=k;}a=V(fmaxf(0,l+(a.x-l)*1.12f),fmaxf(0,l+(a.y-l)*1.12f),fmaxf(0,l+(a.z-l)*1.12f));}
 v3 ph=V(0,0,0);float ng=0;
 for(int k=0;k<NZ;k++){Vung*q=Z+k;float lan=cam[9+k*2],phu=cam[10+k*2];if(phu<=.002f)continue;float s=0;if(x>q->x0&&x<q->x1&&y>q->y0&&y<q->y1){float u=(x-q->x0)/(q->x1-q->x0)*q->w-.5f,v=(q->y1-y)/(q->y1-q->y0)*q->h-.5f;if(u<0)u=0;if(v<0)v=0;if(u>q->w-1.01f)u=q->w-1.01f;if(v>q->h-1.01f)v=q->h-1.01f;int i=u,j=v;float p=u-i,r=v-j;const unsigned char*A=q->m+(size_t)j*q->w+i;s=((A[0]*(1-p)+A[1]*p)*(1-r)+(A[q->w]*(1-p)+A[q->w+1]*p)*r)/255.f;}
  float in=ss(.485f,.515f,s);if(q->ngoai){ng=fmaxf(ng,(1-in)*phu);continue;}
  if(in<=0&&s<.4f)continue;float R=sqrtf((x-q->cx)*(x-q->cx)+(y-q->cy)*(y-q->cy))/q->CR,v=ss(0,.05f,lan-R)*phu,l=.3f*a.x+.6f*a.y+.1f*a.z;v3 c=V(q->r,q->g,q->b);
  float gan=.55f+.45f*ss(60,600,o.z-z);a=mx(a,mu(c,.02f+2.2f*l),in*v*.50f*gan);float vi=(1-ss(.012f,.03f,fabsf(s-.5f)))*v;a=mx(a,mu(c,.9f),vi*.85f);ph=ad(ph,mu(c,in*phu*expf(-powf((R-lan)*16,2))*.35f*(lan<1.06f)));}
 {float g=.3f*a.x+.59f*a.y+.11f*a.z;a=mx(a,V(g*.82f,g*.92f,g*1.08f),ng*.45f);a=mu(a,1-ng*.40f);}
 float nl=cl(dt(n,SUN)),sh=1;if(gk&&nl>0){v3 p=V(x+n.x*.5f,y+n.y*.5f,z+n.z*.5f+.15f);float s=.4f;float mn=1;for(int k=0;k<70;k++){float g=p.z+SUN.z*s-cao(p.x+SUN.x*s,p.y+SUN.y*s);if(g<-.15f){sh=0;break;}float r_=g/(s*.030f+.05f);if(r_<mn)mn=r_;s+=fmaxf(.5f,g*.4f);if(s>230)break;}if(sh>0)sh=cl(.15f+.85f*mn);}
 {float cm=cam[FS-1];if(cm>.01f&&nl>0&&!sau)sh*=1-.42f*cm*may_(x+SUN.x/SUN.z*1500.f+cam[8]*300,y+SUN.y/SUN.z*1500.f);}
 v3 li=ad(mu(V(1.72f,1.40f,1.0f),nl*sh),mu(V(.22f,.28f,.38f),(.55f+.45f*n.z)*ao)),c=V(a.x*li.x,a.y*li.y,a.z*li.z);if(spec>0)c=ad(c,mu(troi(V(d.x,d.y,-d.z)),spec*.5f));
 for(int nb=0;nb<BN;nb++){float X0=BX0[nb],Y0=BY0[nb],X1=BX1[nb],Y1=BY1[nb];int bw=BW_[nb];if(!(bvo[nb]>.002f&&!sau&&x>X0&&x<X1&&y>Y0&&y<Y1))continue;float lv=log2f(fmaxf(1.f,fp*.80f/((X1-X0)/bw)));int l0=(int)lv;if(l0>4)l0=4;float lt=cl(lv-l0),pv[4]={0,0,0,0};
  for(int q_=0;q_<2;q_++){float wq=q_?lt:1-lt;if(wq<.01f)continue;int l=l0+q_,w2=BWL[nb][l],h2=BHL[nb][l];float u=(x-X0)/(X1-X0)*w2-.5f,v=(Y1-y)/(Y1-Y0)*h2-.5f;if(u<0)u=0;if(v<0)v=0;if(u>w2-1.01f)u=w2-1.01f;if(v>h2-1.01f)v=h2-1.01f;int i=u,j=v;float p=u-i,q=v-j;const unsigned char*A=BM[nb][l]+((size_t)j*w2+i)*4,*B=A+(size_t)w2*4;
#define BS(o) ((A[o]*(1-p)+A[o+4]*p)*(1-q)+(B[o]*(1-p)+B[o+4]*p)*q)
   for(int o_=0;o_<4;o_++)pv[o_]+=wq*BS(o_);}
  float al=pv[3]/255.f;if(al>.003f){v3 pc=V(powf(pv[0]/255.f,2.2f),powf(pv[1]/255.f,2.2f),powf(pv[2]/255.f,2.2f));float r=sqrtf((x-BCX[nb])*(x-BCX[nb])+(y-BCY[nb])*(y-BCY[nb]))/BR[nb],rv=ss(-.035f,.035f,bvl[nb]-r),fr=expf(-powf((r-bvl[nb])*15,2))*(bvl[nb]<1.12f?1:0)*bvg[nb];
   v3 pl=mu(pc,(.58f+.62f*nl*sh)*(.78f+.22f*ao)*1.14f);c=mx(c,pl,cl(al*bvo[nb]*rv*.93f*bvk));c=ad(c,mu(V(1.25f,.86f,.42f),fr*al*bvo[nb]*.55f));}}
 float od=t*fminf(1.f,1500.f/fmaxf(o.z,1)),hz=1-expf(-od/27000.f),xa=sqrtf((x-L[0].cx)*(x-L[0].cx)+(y-L[0].cy)*(y-L[0].cy));hz=fmaxf(hz,ss(.62f*L[0].R,.95f*L[0].R,xa));
 float sg=cl(dt(nz(V(d.x,d.y,0)),nz(V(SUN.x,SUN.y,0))));c=mx(c,mx(V(.50f,.60f,.72f),V(.92f,.80f,.62f),sg*sg*.8f),hz*.74f);{float q=ss(.42f*L[0].R,.86f*L[0].R,xa);if(q>0)c=mx(c,bautroi(nz(V(d.x,d.y,.004f*sqrtf(d.x*d.x+d.y*d.y)))),q);}c=ad(mu(c,1-.46f*ng),ph);
 {float cm=cam[FS-1],zc=fminf(o.z*.40f,2600.f);if(cm>.01f&&!sau&&o.z>900&&d.z<0){float tc=(zc-o.z)/d.z;if(tc>0&&tc<t){float cx=o.x+d.x*tc,cy=o.y+d.y*tc,D=sqrtf((cam[3]-o.x)*(cam[3]-o.x)+(cam[4]-o.y)*(cam[4]-o.y)+(cam[5]-o.z)*(cam[5]-o.z)),r=sqrtf((x-cam[3])*(x-cam[3])+(y-cam[4])*(y-cam[4]))/D,al=may_(cx+cam[8]*300,cy)*cm*ss(.55f,1.25f,r)*.85f;c=mx(c,mx(V(.86f,.88f,.92f),V(1.15f,1.0f,.84f),sg),al);}}}
 return c;}
static inline float tone(float x){x*=1.06f;x=(x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f);return powf(cl(x),1/2.2f)*255;}
static void*tho(void*_){(void)_;v3 o=V(cam[0],cam[1],cam[2]),f=nz(V(cam[3]-o.x,cam[4]-o.y,cam[5]-o.z)),r=nz(V(f.y,-f.x,0)),u=V(r.y*f.z-r.z*f.y,r.z*f.x-r.x*f.z,r.x*f.y-r.y*f.x);float px=1/foc,sd=cam[6],TM=L[0].R*6;
 for(;;){pthread_mutex_lock(&mu_);int y=row++;pthread_mutex_unlock(&mu_);
  if(phase==0){if(y>=ch)break;for(int x=0;x<cw;x++){v3 d=nz(ad(f,ad(mu(r,(x*8+4-W*.5f)/foc),mu(u,(HH*.5f-(y*8+4))/foc+sd))));int h;cz[y*cw+x]=di(o,d,1,TM,px*2,&h);}}
  else{if(y>=HH)break;for(int x=0;x<W;x++){int a=x/8,b=y/8;float m=1e9f,M_=0;for(int q=-1;q<=1;q++)for(int s=-1;s<=1;s++){int A=a+s,B=b+q;if(A<0||B<0||A>=cw||B>=ch)continue;float z=cz[B*cw+A];if(z<m)m=z;if(z>M_)M_=z;}m*=M_>m*1.12f?.80f:.93f;float R=0,G=0,Bb=0,D=0;
   for(int k=0;k<SP;k++){float jx=(k+.5f)/SP,jy=SP==1?.5f:SP==2?(k?.25f:.75f):(float[]){.375f,.875f,.125f,.625f}[k&3];v3 d=nz(ad(f,ad(mu(r,(x+jx-W*.5f)/foc),mu(u,(HH*.5f-(y+jy))/foc+sd))));int h;float t=di(o,d,m,TM,px,&h);v3 q=h?mau(o,d,t,px):bautroi(d);R+=tone(q.x);G+=tone(q.y);Bb+=tone(q.z);D+=h?t*dt(d,f):1e9f;}
   size_t i=(size_t)y*W+x;out[i*3]=R/SP+.5f;out[i*3+1]=G/SP+.5f;out[i*3+2]=Bb/SP+.5f;dep[i]=D/SP;}}}
 return 0;}
static void chay(int p){phase=p;row=0;pthread_t t[64];int n=2;char*e=getenv("FC_LUONG");if(e)n=atoi(e);if(n>64)n=64;for(int i=0;i<n;i++)pthread_create(t+i,0,tho,0);for(int i=0;i<n;i++)pthread_join(t[i],0);}
int main(int n,char**v){if(n<4)return 1;RA_=getenv("FC_RA");snprintf(DIR_,1024,"%s",v[1]);W=atoi(v[2]);HH=W*16/9;SP=atoi(v[3]);char b[1200];snprintf(b,1200,"%s/canh.txt",DIR_);FILE*f=fopen(b,"r");if(!f)return 1;float FOC;
 if(fscanf(f,"%f %d %d %d %d %d",&FOC,&NL,&NZ,&NK,&NF,&FS)!=6||NL>ML||NZ>MZ||NK>MK)return 2;foc=FOC*W;for(int i=0;i<256;i++)LUTs[i]=powf(i/255.f,2.2f);
 for(int k=0;k<NL;k++){Lop*l=L+k;if(fscanf(f,"%f %f %f %d %d",&l->cx,&l->cy,&l->R,&l->TN,&l->HN)!=5)return 3;snprintf(b,99,"t%d.bin",k);l->T[0]=rd(b,(size_t)l->TN*l->TN*3);l->TL[0]=l->TN;for(int q=1;q<6;q++){int M=l->TL[q-1],m=M/2;l->TL[q]=m;l->T[q]=malloc((size_t)m*m*3);for(int y=0;y<m;y++)for(int x=0;x<m;x++)for(int o=0;o<3;o++){unsigned char*p=l->T[q-1]+((size_t)y*2*M+x*2)*3+o;l->T[q][((size_t)y*m+x)*3+o]=(p[0]+p[3]+p[M*3]+p[M*3+3]+2)/4;}}
  snprintf(b,99,"h%d.bin",k);l->H=rd(b,(size_t)l->HN*l->HN*4);for(size_t i=0;i<(size_t)l->HN*l->HN;i++)if(l->H[i]>HM)HM=l->H[i];}
 for(int k=0;k<NZ;k++){Vung*q=Z+k;if(fscanf(f,"%f %f %f %f %d %d %d %f %f %f %f %f %f",&q->x0,&q->y0,&q->x1,&q->y1,&q->w,&q->h,&q->ngoai,&q->r,&q->g,&q->b,&q->cx,&q->cy,&q->CR)!=13)return 4;snprintf(b,99,"v%d.bin",k);q->m=rd(b,(size_t)q->w*q->h);}
 for(int k=0;k<NK;k++){Khu*q=K+k;if(fscanf(f,"%f %f %f %d %d",&q->cx,&q->cy,&q->R,&q->N,&q->ZN)!=5)return 5;size_t m=(size_t)q->N*q->N;snprintf(b,99,"k%dc.bin",k);q->c=rd(b,m*4);snprintf(b,99,"k%dr.bin",k);q->r=rd(b,m*4);snprintf(b,99,"k%dm.bin",k);q->mt=rd(b,m);snprintf(b,99,"k%dh.bin",k);q->hb=rd(b,m*4);snprintf(b,99,"k%da.bin",k);q->ao=rd(b,m);snprintf(b,99,"k%dz.bin",k);q->kz=rd(b,(size_t)q->ZN*q->ZN*4);}
 {char bb[1200];snprintf(bb,1200,"%s/banve.txt",DIR_);FILE*g=fopen(bb,"r");if(g){while(BN<MB&&fscanf(g,"%f %f %f %f %d %d %f %f %f",BX0+BN,BY0+BN,BX1+BN,BY1+BN,BW_+BN,BH_+BN,BCX+BN,BCY+BN,BR+BN)==9){char nm[32];snprintf(nm,32,"b%d.bin",BN);BM[BN][0]=rd(nm,(size_t)BW_[BN]*BH_[BN]*4);BWL[BN][0]=BW_[BN];BHL[BN][0]=BH_[BN];for(int l=1;l<6;l++){int W0=BWL[BN][l-1],w2=W0/2,h2=BHL[BN][l-1]/2;BWL[BN][l]=w2;BHL[BN][l]=h2;unsigned char*d=BM[BN][l]=malloc((size_t)w2*h2*4);for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){const unsigned char*A=BM[BN][l-1]+((size_t)y*2*W0+x*2)*4,*B=A+(size_t)W0*4;for(int o=0;o<4;o++)d[((size_t)y*w2+x)*4+o]=(A[o]+A[o+4]+B[o]+B[o+4]+2)/4;}}BN++;}fclose(g);if(BN)BVF=rd("bv.bin",(size_t)NF*BN*12);}}
 for(int k=0;k<NK;k++)taohm(K+k);fclose(f);MAY=rd("may.bin",1024*1024);CAM=rd("cam.bin",(size_t)NF*FS*4);SUN=nz(V(-.66f,-.40f,.60f));cw=(W+7)/8;ch=(HH+7)/8;size_t m=(size_t)W*HH;cz=malloc((size_t)cw*ch*4);dep=malloc(m*4);out=malloc(m*3);int i;
 while(scanf("%d",&i)==1){if(i<0||i>=NF)continue;cam=CAM+(size_t)i*FS;SAU=0;for(int nb=0;nb<BN;nb++){float*q=BVF+((size_t)i*BN+nb)*3;bvo[nb]=q[0];bvl[nb]=q[1];bvg[nb]=q[2];}for(int k=0;k<NK;k++){float*q=cam+9+NZ*2+k*9;K[k].f=q[0];K[k].g[0]=1;for(int g=1;g<9;g++)K[k].g[g]=q[g];}if(RA_){char fd0[1300];snprintf(fd0,1300,"%s/%04dd.png",RA_,i);FILE*x=fopen(fd0,"rb");if(x){fclose(x);continue;}
  chay(0);chay(1);Job*jb=malloc(sizeof(Job));jb->i=i;jb->w=W;jb->h=HH;jb->rgb=malloc(m*3);memcpy(jb->rgb,out,m*3);jb->dep=malloc(m*4);memcpy(jb->dep,dep,m*4);
  pthread_mutex_lock(&JM);while(JN>=6)pthread_cond_wait(&JC,&JM);JN++;pthread_mutex_unlock(&JM);pthread_t th;pthread_create(&th,0,ghi_job,jb);pthread_detach(th);continue;}
 chay(0);chay(1);if(fwrite(out,1,m*3,stdout)!=m*3||fwrite(dep,4,m,stdout)!=m)return 6;fflush(stdout);}
 if(RA_){pthread_mutex_lock(&JM);while(JN>0)pthread_cond_wait(&JC,&JM);pthread_mutex_unlock(&JM);}
 return 0;}

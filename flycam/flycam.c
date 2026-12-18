// flycam.c — máy dựng flycam quy hoạch (18/12/2026): dò tia trên địa hình nhiều lớp ảnh vệ tinh thật + khu công trình minh hoạ.
// flycam <thư mục dữ liệu> <rộng> <mẫu/điểm> < danh sách khung (số nguyên) → stdout: mỗi khung = RGB rộng×cao + độ sâu float (mét) rộng×cao
// Dữ liệu do flycam.py ghi (canh.txt + *.bin). Đơn vị mét, x Đông, y Bắc, z cao. gcc -O3 -march=native -ffast-math flycam.c -lm -lpthread
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <pthread.h>
typedef struct{float x,y,z;}v3;
static inline v3 V(float x,float y,float z){v3 a={x,y,z};return a;}
static inline v3 ad(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline v3 mu(v3 a,float k){return V(a.x*k,a.y*k,a.z*k);}
static inline float dt(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline v3 nz(v3 a){return mu(a,1/sqrtf(dt(a,a)));}
static inline float cl(float x){return x<0?0:x>1?1:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline v3 mx(v3 a,v3 b,float t){return V(a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,a.z+(b.z-a.z)*t);}
#define ML 16
#define MZ 20
#define MK 3
typedef struct{float cx,cy,R;int TN,HN,TL[6];unsigned char*T[6];float*H;}Lop;
typedef struct{float x0,y0,x1,y1;int w,h,ngoai;float r,g,b,cx,cy,CR;unsigned char*m;}Vung;          // ngoai=1: làm tối phía ngoài
typedef struct{float cx,cy,R;int N,ZN;unsigned char*c,*r;float*hb,*kz;unsigned char*ao;float g[10],f;}Khu; // c: mặt bằng RGBA · r: mái RGB + nhóm · hb: cao nhà
static Lop L[ML];static int NL;static Vung Z[MZ];static int NZ;static Khu K[MK];static int NK;
static float LUTs[256],HM,foc;static int W,HH,SP,NF,FS;static float*CAM,*cam;static unsigned char*out;static float*dep,*cz;static int cw,ch,phase,row;static pthread_mutex_t mu_=PTHREAD_MUTEX_INITIALIZER;static v3 SUN;
// khung: 0-2 vị trí · 3-5 điểm nhìn · 6 dịch dọc · 7 nhân cao độ · 8 tối ngoài ranh · 9.. vùng (lan, phủ) · rồi khu (hiện, g1..g8)
static char DIR_[1024];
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
static int gankhu(v3 o,v3 d,float t){for(int k=0;k<NK;k++)if(K[k].f>0&&trong(K+k,o.x+d.x*t,o.y+d.y*t,1.02f))return k+1;return 0;}
static float di(v3 o,v3 d,float t0,float tmax,float px,int*hit){*hit=0;float top=HM*cam[7]+60;
 if(o.z>top){if(d.z>-1e-4f)return tmax;float a=(top-o.z)/d.z;if(a>t0)t0=a;}
 int lai=0;batdau:;float t=t0,pt=t0;
 for(int n=0;n<420;n++){float x=o.x+d.x*t,y=o.y+d.y*t,z=o.z+d.z*t,g=z-cao(x,y);
  if(g<0&&n==0&&t>2&&lai<12){t0*=.75f;lai++;goto batdau;}
  if(g<0){float a=pt,b=t;for(int k=0;k<9;k++){float e=(a+b)*.5f;if(o.z+d.z*e-cao(o.x+d.x*e,o.y+d.y*e)<0)b=e;else a=e;}*hit=1;return b;}
  pt=t;float st=g*.45f;if(g<40&&gankhu(o,d,t)){float lim=.35f+(g>26?g-25:0)*.5f;if(lim<px*t*.9f)lim=px*t*.9f;if(st>lim)st=lim;}
  float mn=px*t*.7f;if(st<mn)st=mn;t+=st;if(t>tmax||(z>top&&d.z>0)||fmaxf(fabsf(x-L[0].cx),fabsf(y-L[0].cy))>L[0].R*.99f)break;}
 return tmax;}
static v3 troi(v3 d){return mx(V(.62f,.70f,.80f),V(.20f,.36f,.62f),sqrtf(cl(d.z*2.2f)));}
static v3 mau(v3 o,v3 d,float t,float px){float x=o.x+d.x*t,y=o.y+d.y*t,z=o.z+d.z*t,fp=px*t;v3 a=V(0,0,0);float w=1;float min_=1e9f;
 for(int k=NL-1;k>=0;k--){float b=k?bien(L+k,x,y):1;if(b<=0)continue;b*=k?1-ss(2.2f,5.f,fp/(2*L[k].R/L[k].TN)):1;if(b<=0)continue;if(L[k].R/L[k].TN<min_)min_=L[k].R/L[k].TN;a=ad(a,mu(tx(L+k,x,y,fp),w*b));w*=1-b;if(w<1e-3f)break;}
 int gk=gankhu(o,d,t);float e=fmaxf(fp*1.2f,gk?.5f:fminf(8.f,fmaxf(1.2f,min_*2))),zz=(e>30?1.8f:1.f)/1.f;
 v3 n=nz(V(-(dat(x+e,y)-dat(x-e,y))/(2*e)*zz,-(dat(x,y+e)-dat(x,y-e))/(2*e)*zz,1));float ao=1,spec=0;
 if(gk){Khu*k=K+gk-1;int u,v;size_t i=ok(k,x,y,&u,&v);const unsigned char*c=k->c+i*4;float al=c[3]/255.f*k->f;
  if(al>0){a=mx(a,V(LUTs[c[0]],LUTs[c[1]],LUTs[c[2]]),al);n=nz(mx(n,V(0,0,1),al));ao=1-.55f*k->ao[i]/255.f*cl(k->g[3])*al;if(c[2]>c[0]+40&&al>.5f)spec=.35f;}
  float hh=z-dat(x,y),best=0;size_t bi=0;for(int q=-2;q<=2;q++)for(int s=-2;s<=2;s++){int U=u+s,Vv=v+q;if(U<0||Vv<0||U>=k->N||Vv>=k->N)continue;size_t j=(size_t)Vv*k->N+U;float h=k->hb[j]*k->g[k->r[j*4+3]];if(h>best){best=h;bi=j;}}
  if(best>.4f&&hh>.15f){const unsigned char*r=k->r+bi*4;v3 m=V(LUTs[r[0]],LUTs[r[1]],LUTs[r[2]]);
   if(r[3]==8){float q=1.f;n=nz(V(-(nha(k,x+q,y)-nha(k,x-q,y))*.35f,-(nha(k,x,y+q)-nha(k,x,y-q))*.35f,1));a=m;ao=.55f+.45f*cl(hh/5);}
   else if(hh<best-.45f){float q=.75f,gx=nha(k,x-q,y)-nha(k,x+q,y),gy=nha(k,x,y-q)-nha(k,x,y+q);if(fabsf(gx)>fabsf(gy)){gx=gx>0?1:-1;gy=0;}else{gy=gy>0?1:-1;gx=0;}n=V(gx,gy,0);float s=gx!=0?y:x,fl=hh/3.35f,wi=s/2.7f;fl-=floorf(fl);wi-=floorf(wi);float soft=cl(1-fp/1.6f),win=(fl>.28f&&fl<.80f&&wi>.18f&&wi<.82f)?1:0;win=win*soft+(1-soft)*.33f;v3 wall=mx(m,V(.74f,.71f,.66f),.72f);v3 rf=troi(nz(V(d.x-2*n.x*(d.x*n.x+d.y*n.y),d.y-2*n.y*(d.x*n.x+d.y*n.y),fabsf(d.z)*.3f+.05f)));a=mx(wall,mx(V(.05f,.08f,.10f),rf,.35f),win);ao=.5f+.5f*cl(hh/9);}
   else{n=V(0,0,1);a=m;ao=1;}}}
 {float l=.3f*a.x+.6f*a.y+.1f*a.z;if(l>.22f&&n.z>.5f){float k=(.22f+(l-.22f)*.55f)/l;a=mu(a,k);l*=k;}a=V(fmaxf(0,l+(a.x-l)*1.12f),fmaxf(0,l+(a.y-l)*1.12f),fmaxf(0,l+(a.z-l)*1.12f));}
 v3 ph=V(0,0,0);float ng=0;
 for(int k=0;k<NZ;k++){Vung*q=Z+k;float lan=cam[9+k*2],phu=cam[10+k*2];if(phu<=.002f)continue;float s=0;if(x>q->x0&&x<q->x1&&y>q->y0&&y<q->y1){float u=(x-q->x0)/(q->x1-q->x0)*q->w-.5f,v=(q->y1-y)/(q->y1-q->y0)*q->h-.5f;if(u<0)u=0;if(v<0)v=0;if(u>q->w-1.01f)u=q->w-1.01f;if(v>q->h-1.01f)v=q->h-1.01f;int i=u,j=v;float p=u-i,r=v-j;const unsigned char*A=q->m+(size_t)j*q->w+i;s=((A[0]*(1-p)+A[1]*p)*(1-r)+(A[q->w]*(1-p)+A[q->w+1]*p)*r)/255.f;}
  float in=ss(.485f,.515f,s);if(q->ngoai){ng=fmaxf(ng,(1-in)*phu);continue;}
  if(in<=0&&s<.4f)continue;float R=sqrtf((x-q->cx)*(x-q->cx)+(y-q->cy)*(y-q->cy))/q->CR,v=ss(0,.05f,lan-R)*phu,l=.3f*a.x+.6f*a.y+.1f*a.z;v3 c=V(q->r,q->g,q->b);
  float gan=.55f+.45f*ss(60,600,o.z-z);a=mx(a,mu(c,.02f+2.2f*l),in*v*.50f*gan);float vi=(1-ss(.012f,.03f,fabsf(s-.5f)))*v;a=mx(a,mu(c,.9f),vi*.85f);ph=ad(ph,mu(c,in*phu*expf(-powf((R-lan)*16,2))*.35f*(lan<1.06f)));}
 {float g=.3f*a.x+.59f*a.y+.11f*a.z;a=mx(a,V(g*.82f,g*.92f,g*1.08f),ng*.45f);a=mu(a,1-ng*.40f);}
 float nl=cl(dt(n,SUN)),sh=1;if(gk&&nl>0){v3 p=V(x+n.x*.5f,y+n.y*.5f,z+n.z*.5f+.15f);float s=.4f;for(int k=0;k<60;k++){float g=p.z+SUN.z*s-cao(p.x+SUN.x*s,p.y+SUN.y*s);if(g<-.2f){sh=0;break;}s+=fmaxf(.45f,g*.4f);if(s>75)break;}}
 v3 li=ad(mu(V(1.72f,1.40f,1.0f),nl*sh),mu(V(.22f,.28f,.38f),(.55f+.45f*n.z)*ao)),c=V(a.x*li.x,a.y*li.y,a.z*li.z);if(spec>0)c=ad(c,mu(troi(V(d.x,d.y,-d.z)),spec*.5f));
 float od=t*fminf(1.f,1500.f/fmaxf(o.z,1)),hz=1-expf(-od/21000.f),xa=sqrtf((x-L[0].cx)*(x-L[0].cx)+(y-L[0].cy)*(y-L[0].cy));hz=fmaxf(hz,ss(.62f*L[0].R,.95f*L[0].R,xa));
 c=mx(c,V(.56f,.63f,.71f),hz*.72f);return ad(mu(c,1-.46f*ng),ph);}
static inline float tone(float x){x*=1.02f;x=(x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f);return powf(cl(x),1/2.2f)*255;}
static void*tho(void*_){(void)_;v3 o=V(cam[0],cam[1],cam[2]),f=nz(V(cam[3]-o.x,cam[4]-o.y,cam[5]-o.z)),r=nz(V(f.y,-f.x,0)),u=V(r.y*f.z-r.z*f.y,r.z*f.x-r.x*f.z,r.x*f.y-r.y*f.x);float px=1/foc,sd=cam[6],TM=L[0].R*6;
 for(;;){pthread_mutex_lock(&mu_);int y=row++;pthread_mutex_unlock(&mu_);
  if(phase==0){if(y>=ch)break;for(int x=0;x<cw;x++){v3 d=nz(ad(f,ad(mu(r,(x*8+4-W*.5f)/foc),mu(u,(HH*.5f-(y*8+4))/foc+sd))));int h;cz[y*cw+x]=di(o,d,1,TM,px*2,&h);}}
  else{if(y>=HH)break;for(int x=0;x<W;x++){int a=x/8,b=y/8;float m=1e9f,M_=0;for(int q=-1;q<=1;q++)for(int s=-1;s<=1;s++){int A=a+s,B=b+q;if(A<0||B<0||A>=cw||B>=ch)continue;float z=cz[B*cw+A];if(z<m)m=z;if(z>M_)M_=z;}m*=M_>m*1.12f?.80f:.93f;float R=0,G=0,Bb=0,D=0;
   for(int k=0;k<SP;k++){float jx=(k+.5f)/SP,jy=SP==1?.5f:SP==2?(k?.25f:.75f):(float[]){.375f,.875f,.125f,.625f}[k&3];v3 d=nz(ad(f,ad(mu(r,(x+jx-W*.5f)/foc),mu(u,(HH*.5f-(y+jy))/foc+sd))));int h;float t=di(o,d,m,TM,px,&h);v3 q=h?mau(o,d,t,px):mx(troi(d),V(.60f,.66f,.72f),.6f);R+=tone(q.x);G+=tone(q.y);Bb+=tone(q.z);D+=h?t*dt(d,f):1e9f;}
   size_t i=(size_t)y*W+x;out[i*3]=R/SP+.5f;out[i*3+1]=G/SP+.5f;out[i*3+2]=Bb/SP+.5f;dep[i]=D/SP;}}}
 return 0;}
static void chay(int p){phase=p;row=0;pthread_t t[16];int n=2;char*e=getenv("FC_LUONG");if(e)n=atoi(e);if(n>16)n=16;for(int i=0;i<n;i++)pthread_create(t+i,0,tho,0);for(int i=0;i<n;i++)pthread_join(t[i],0);}
int main(int n,char**v){if(n<4)return 1;snprintf(DIR_,1024,"%s",v[1]);W=atoi(v[2]);HH=W*16/9;SP=atoi(v[3]);char b[1200];snprintf(b,1200,"%s/canh.txt",DIR_);FILE*f=fopen(b,"r");if(!f)return 1;float FOC;
 if(fscanf(f,"%f %d %d %d %d %d",&FOC,&NL,&NZ,&NK,&NF,&FS)!=6||NL>ML||NZ>MZ||NK>MK)return 2;foc=FOC*W;for(int i=0;i<256;i++)LUTs[i]=powf(i/255.f,2.2f);
 for(int k=0;k<NL;k++){Lop*l=L+k;if(fscanf(f,"%f %f %f %d %d",&l->cx,&l->cy,&l->R,&l->TN,&l->HN)!=5)return 3;snprintf(b,99,"t%d.bin",k);l->T[0]=rd(b,(size_t)l->TN*l->TN*3);l->TL[0]=l->TN;for(int q=1;q<6;q++){int M=l->TL[q-1],m=M/2;l->TL[q]=m;l->T[q]=malloc((size_t)m*m*3);for(int y=0;y<m;y++)for(int x=0;x<m;x++)for(int o=0;o<3;o++){unsigned char*p=l->T[q-1]+((size_t)y*2*M+x*2)*3+o;l->T[q][((size_t)y*m+x)*3+o]=(p[0]+p[3]+p[M*3]+p[M*3+3]+2)/4;}}
  snprintf(b,99,"h%d.bin",k);l->H=rd(b,(size_t)l->HN*l->HN*4);for(size_t i=0;i<(size_t)l->HN*l->HN;i++)if(l->H[i]>HM)HM=l->H[i];}
 for(int k=0;k<NZ;k++){Vung*q=Z+k;if(fscanf(f,"%f %f %f %f %d %d %d %f %f %f %f %f %f",&q->x0,&q->y0,&q->x1,&q->y1,&q->w,&q->h,&q->ngoai,&q->r,&q->g,&q->b,&q->cx,&q->cy,&q->CR)!=13)return 4;snprintf(b,99,"v%d.bin",k);q->m=rd(b,(size_t)q->w*q->h);}
 for(int k=0;k<NK;k++){Khu*q=K+k;if(fscanf(f,"%f %f %f %d %d",&q->cx,&q->cy,&q->R,&q->N,&q->ZN)!=5)return 5;size_t m=(size_t)q->N*q->N;snprintf(b,99,"k%dc.bin",k);q->c=rd(b,m*4);snprintf(b,99,"k%dr.bin",k);q->r=rd(b,m*4);snprintf(b,99,"k%dh.bin",k);q->hb=rd(b,m*4);snprintf(b,99,"k%da.bin",k);q->ao=rd(b,m);snprintf(b,99,"k%dz.bin",k);q->kz=rd(b,(size_t)q->ZN*q->ZN*4);}
 fclose(f);CAM=rd("cam.bin",(size_t)NF*FS*4);SUN=nz(V(-.66f,-.40f,.60f));cw=(W+7)/8;ch=(HH+7)/8;size_t m=(size_t)W*HH;cz=malloc((size_t)cw*ch*4);dep=malloc(m*4);out=malloc(m*3);int i;
 while(scanf("%d",&i)==1){if(i<0||i>=NF)continue;cam=CAM+(size_t)i*FS;for(int k=0;k<NK;k++){float*q=cam+9+NZ*2+k*9;K[k].f=q[0];K[k].g[0]=1;for(int g=1;g<9;g++)K[k].g[g]=q[g];}chay(0);chay(1);if(fwrite(out,1,m*3,stdout)!=m*3||fwrite(dep,4,m,stdout)!=m)return 6;fflush(stdout);}
 return 0;}

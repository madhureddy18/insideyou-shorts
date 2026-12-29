#include <math.h>
#include <stdint.h>
#include <string.h>
typedef uint8_t u8;
// dst BGR u8; src BGRA premultiplied; inv: screen->src affine
void blit(u8*d,int W,int H,const u8*s,int sw,int sh,const float*m,float al,int mode,int x0,int y0,int x1,int y1){
 if(x0<0)x0=0;if(y0<0)y0=0;if(x1>W)x1=W;if(y1>H)y1=H; int A=(int)(al*256+.5f); if(A<=0)return;
 for(int y=y0;y<y1;y++){ float fx=m[0]*(x0+.5f)+m[1]*(y+.5f)+m[2]-.5f, fy=m[3]*(x0+.5f)+m[4]*(y+.5f)+m[5]-.5f; u8*p=d+3*(y*W+x0);
  for(int x=x0;x<x1;x++,p+=3,fx+=m[0],fy+=m[3]){ if(fx<=-1||fy<=-1||fx>=sw||fy>=sh)continue; int ix=(int)floorf(fx),iy=(int)floorf(fy); int u=(int)((fx-ix)*256),v=(int)((fy-iy)*256); int c[4]={0,0,0,0};
   #define P(X,Y,w) if((X)>=0&&(Y)>=0&&(X)<sw&&(Y)<sh){const u8*q=s+4*((Y)*sw+(X));int ww=(w);c[0]+=q[0]*ww;c[1]+=q[1]*ww;c[2]+=q[2]*ww;c[3]+=q[3]*ww;}
   int w00=(256-u)*(256-v),w10=u*(256-v),w01=(256-u)*v,w11=u*v; P(ix,iy,w00)P(ix+1,iy,w10)P(ix,iy+1,w01)P(ix+1,iy+1,w11)
   int a=c[3]>>16; if(mode==0&&a==0)continue;
   if(mode==0){int ia=255*256-(c[3]>>8)*A/256; for(int k=0;k<3;k++){int r=(p[k]*(ia>>8)+128)/255+((c[k]>>8)*A>>16);p[k]=r>255?255:r;}}
   else if(mode==1){for(int k=0;k<3;k++){int r=p[k]+((c[k]>>8)*A>>16);p[k]=r>255?255:r;}}
   else {for(int k=0;k<3;k++){int q=255-(((255*256-(c[k]>>8))*A>>8)>>8); p[k]=p[k]*q/255;}}
  }}}
void acc(uint16_t*a,const u8*s,int n){for(int i=0;i<n;i++)a[i]+=s[i];}
void fin(uint16_t*a,u8*d,int n,int k){int r=65536/k;for(int i=0;i<n;i++){d[i]=(a[i]*r+32768)>>16;} memset(a,0,n*2);}
// final look: dot screen (0..255, 128 neutral), grain, vignette
void look(u8*d,int W,int H,const int8_t*dot,const int8_t*gr,const u8*vg,int ox,int oy,int flick,int gs){
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;u8*p=d+3*i;int g=gr[((y+oy)&1023)*1024+((x+ox)&1023)]*gs/16; int v=vg[i]*flick>>8; int l=(p[0]+2*p[1]+p[2])>>2; int h=dot[i]*(l<128?l+30:285-l)>>9; for(int k=0;k<3;k++){int r=((p[k]+h)*v>>8)+g;p[k]=r<0?0:r>255?255:r;}}}

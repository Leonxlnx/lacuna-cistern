#pragma once
#include "camera.h"
int W,Ht;
vector<float> zdepth;
vector<V> img,temp;
inline void particle(Camera c,V p,float radius,V energy){
 V pos=p-c.eye;
 float z=dot(pos,c.f);
 if(z<.38f)return;
 float proj=.5f*W*c.focal/z;
 float x=.5f*W+proj*dot(pos,c.x),y=.5f*Ht-proj*dot(pos,c.y);
 if(x<0||y<0||x>=W||y>=Ht)return;
 float bokeh=c.aperture*proj*abs(z/c.focus-1);
 float r=radius*proj;
 float kernel=max(1.05f,sqrtf(sq(r)+sq(bokeh)));
 if(kernel>W*.022)return;
 energy*=min(1.0f,sq(r/kernel))*expf(-.048f*z);
 for(int j=max(0,int(y-kernel));j<=min(Ht-1,int(y+kernel));j++){
    for(int i=max(0,int(x-kernel));i<=min(W-1,int(x+kernel));i++){
       float k=(sq(i+.5f-x)+sq(j+.5f-y))/sq(kernel);
       if(k<1&&z<zdepth[j*W+i])img[j*W+i]+=energy*smooth(1,.26f,k);
    }
 }
}
void atmosphere(Camera c){
 uint32_t rnd=6753;
 float t=secondsNow;
 for(auto h:holes)for(int j=0;j<1470;j++){
    float a=2*PI*rng(rnd),r=2.3f*sqrtf(rng(rnd)),speed=rng(rnd);
    float v=fract(rng(rnd)-t*(.004f+speed*.006f))*10.6f;
    V p=h-slope*v+V(r*cosf(a)+.21f*sinf(t*.42f+2*a+v),r*sinf(a)+.13f*sinf(t*.65f+a*4),0);
    float radius=.00078f+.0028f*sq(rng(rnd));
    float power=(.4f+sq(sinf(t*speed+a*3)))*smooth(2.16f,1.48f,r)*smooth(0,.29f,p.z);
    particle(c,p,radius,V(1.71,1.42,1.02)*power);
 }
 for(int j=0;j<6;j++){
   float a=PI*j/3-PI*.5f;
   V base=V(cosf(a),sinf(a),0)*3.64f;
   for(int i=0;i<395;i++){
      float k=rng(rnd),life=.105f+k*k*.31f;
      float u=fract(t/life+rng(rnd)),az=rng(rnd)*2*PI;
      float dist=.045f+(.2f+.88f*rng(rnd))*u*life;
      V p=base+V(cosf(az)*dist,sinf(az)*dist,4.905f*life*life*u*(1-u));
      particle(c,p,.0019f+.0064f*sq(rng(rnd)),V(.55,.75,.73)*(.4f+rng(rnd)*1.24f));
   }
 }
}
inline int indexXY(int x,int y){return clamp(y,0,Ht-1)*W+clamp(x,0,W-1);}
// Depth continuity in several opposing directions distinguishes corners from sloping surfaces.
void relief(Camera c){
 #pragma omp parallel for schedule(static)
 for(int y=0;y<Ht;y++)for(int x=0;x<W;x++){
   int i=y*W+x;
   float z=zdepth[i],k=.5f*W*c.focal;
   float darkness=0;
   for(auto d: {V(1,0,0),V(.71,.71,0),V(0,1,0),V(-.71,.71,0)}){
     for(float r: {2.1f,6.1f,15.1f}){
       float scale=r*W/1280.f;
       int dx=lroundf(scale*d.x),dy=lroundf(scale*d.y);
       float a=z-zdepth[indexXY(x+dx,y+dy)];
       float b=z-zdepth[indexXY(x-dx,y-dy)];
       float dz=scale*z/k;
       float sum=a/sqrtf(sq(a)+sq(dz))+b/sqrtf(sq(b)+sq(dz));
       darkness+=sat(sum-.06f)*smooth(1.1f,.14f,max(abs(a),abs(b)));
     }
   }
   img[i]*=1.f-min(.46f,darkness*.057f)*smooth(28,9,z);
 }
}
void lens(Camera c){
 static auto disk=[](){
   array<V,36> table;
   for(int j=0;j<int(table.size());j++){
      float a=2.399963f*j,r=sqrtf((j+.5f)/table.size());table[j]=V(cosf(a),sinf(a),0)*r;
   }return table;
 }();
 float k=.5f*W*c.focal*c.aperture;
 #pragma omp parallel for schedule(static)
 for(int y=0;y<Ht;y++)for(int x=0;x<W;x++){
   int i=y*W+x;float z=zdepth[i];
   float r=min(.018f*W,k*fabsf(1/z-1/c.focus));
   if(r<.71f){temp[i]=img[i];continue;}
   V sum=img[i];float tot=1;
   for(auto v:disk){
     int q=indexXY(x+lroundf(v.x*r),y+lroundf(v.y*r));
     float w=sat(1.f-abs(zdepth[q]-z)/(.35f*z));
     if(z<c.focus)w=max(w,sat((zdepth[q]-z)/.4f));
     sum+=img[q]*w;tot+=w;
   }
   temp[i]=sum/tot;
 }
 img.swap(temp);
}
void diffusion(){
 int w=(W+3)/4,h=(Ht+3)/4;
 vector<V> a(w*h),b(w*h),total(w*h);
 for(int i=0;i<w*h;i++){
    V sum=0;
    for(int j=0;j<16;j++){
       V p=img[indexXY((i%w)*4+(j%4),(i/w)*4+(j/4))];
       float g=lum(p);
       sum+=p*(smooth(.045f,1.f,g)*min(1.f,9.f/(g+.001f)));
    }
    a[i]=sum/16;
 }
 for(int j=0;j<5;j++){
   int r=max(1,int((1<<j)*W/980.f));
   for(int i=0;i<w*h;i++){
      int x=i%w,y=i/w;
      auto get=[&](int u,int v){return a[clamp(v,0,h-1)*w+clamp(u,0,w-1)];};
      b[i]=(a[i]*4+get(x-r,y-r)+get(x-r,y+r)+get(x+r,y-r)+get(x+r,y+r)+
               (get(x-r,y)+get(x+r,y)+get(x,y+r)+get(x,y-r))*2)/16.f;
      total[i]+=b[i]*(.026f+j*.004f);
   }
   a.swap(b);
 }
 #pragma omp parallel for schedule(static)
 for(int y=0;y<Ht;y++)for(int x=0;x<W;x++){
   float fx=max(0.f,(x-1.5f)*.25f),fy=max(0.f,(y-1.5f)*.25f);
   int u=fx,v=fy,i=v*w+u,j=min(h-1,v+1)*w+u,t=u<w-1;
   V bloom=mix(mix(total[i],total[i+t],fract(fx)),mix(total[j],total[j+t],fract(fx)),fract(fy));
   img[y*W+x]+=bloom*V(1.09,.94,.83);
 }
}
V grade(V a,float radius,float grain){
 // Gradual roll-off toward the edge of the image, in linear radiance.
 a*=1.11f/sq(1.f+.183f*radius);
 float l=lum(a);
 // Cool shadow fill, gentle dye crosstalk, progressively neutral speculars.
 float satn=.834f-.084f*smooth(.46f,3.8f,l);
 a=mix(V(l),a,satn);
 a*=V(1.048f,1,.972f);
 auto shoulder=[](float x){
    x=max(0.f,x);
    return sqrtf(sat(x*(2.33f*x+.036f)/(x*(2.33f*x+.708f)+.132f)));
 };
 a={shoulder(a.x),shoulder(a.y),shoulder(a.z)};
 a*=.989f;
 a+=V(.009f,.012f,.016f)+V(grain*(.005f+.006f*smooth(.01f,.34f,lum(a))));
 return a;
}

// Reproject the last exposure to the new focal plane. Clamp its colour to
// this exposure's neighbourhood to reject disocclusion and moving glints.
struct History {
 vector<V> hdr;
 vector<float> z;
 Camera prev;
 int last=-2;
 void integrate(Camera c,int f,float jx,float jy,int samples){
   if(last+1==f&&f!=96&&f!=192&&f!=288&&f!=480&&f!=624&&f!=720&&f!=792){
     float amount=samples==1?.76f:samples<=4?.58f:.28f;
     float scale=2.f/(W*c.focal),old=.5f*W*prev.focal;
     #pragma omp parallel for
     for(int y=0;y<Ht;y++)for(int x=0;x<W;x++){
       int i=y*W+x;
       V current=img[i];
       temp[i]=current;
       V offset=(c.eye-prev.eye)+(c.f+c.x*((x+jx-W*.5f)*scale)+c.y*((Ht*.5f-y-jy)*scale))*zdepth[i];
       float dz=dot(offset,prev.f);
       if(dz<.1f)continue;
       float u=.5f*(W-1)+old*dot(offset,prev.x)/dz;
       float v=.5f*(Ht-1)-old*dot(offset,prev.y)/dz;
       if(u<0||u>=W-1||v<0||v>=Ht-1)continue;
       int q=int(v)*W+int(u);
       if(fabsf(z[int(v+.5f)*W+int(u+.5f)]-dz)>.09f*dz)continue;
       V lastColor=mix(mix(hdr[q],hdr[q+1],fract(u)),mix(hdr[q+W],hdr[q+W+1],fract(u)),fract(v));
       float mean=0,second=0;
       for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++){
         float g=lum(img[indexXY(x+a,y+b)]);
         mean+=g;second+=sq(g);
       }
       mean/=9;
       float margin=sqrtf(max(0.f,second/9-sq(mean)))*1.36f+.003f;
       float brightness=lum(lastColor);
       lastColor*=clamp(brightness,mean-margin,mean+margin)/(brightness+.00001f);
       temp[i]=mix(current,lastColor,amount);
     }
     img.swap(temp);
   }
   hdr=img;z=zdepth;prev=c;last=f;
 }
};

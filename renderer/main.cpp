#include "optics.h"
#include <cstdio>

int main(int argc,char** argv){
 if(argc<6){cerr<<"Usage: out/lacuna width height samples startFrame endFrameExclusive [frameStep] [quality]\n";return 1;}
 W=atoi(argv[1]);Ht=atoi(argv[2]);int spp=atoi(argv[3]),first=atoi(argv[4]),end=atoi(argv[5]),step=argc>6?atoi(argv[6]):1;
 quality=argc>7?atoi(argv[7]):0;
 omp_set_num_threads(4);
 double start=now();init();cerr<<"Build "<<now()-start<<"s\n";
 img.resize(W*Ht);temp.resize(W*Ht);zdepth.resize(W*Ht);
 vector<unsigned char> rgb(W*Ht*3);
 History history;
 bool temporal=step==1&&end-first>1;
 for(int no=first;no<end;no+=step){
   double tick=now();float t=no/24.f;
   Camera c=frame(t);c.prepare();
   animate(t);
   float jx=.5f,jy=.5f;
   if(temporal&&spp<8){
     jx=fract(.5f+no*.754877666f);
     jy=fract(.5f+no*.569840296f);
   }
   #pragma omp parallel for schedule(dynamic,3)
   for(int y=0;y<Ht;y++)for(int x=0;x<W;x++){
     int i=y*W+x;
     uint32_t seed=hash32(i+17+no*37711);
     V color=0;
     for(int s=0;s<spp;s++){
       float u=jx,v=jy;
       if(spp>1){u=fract(jx+s*.754877666f);v=fract(jy+s*.569840296f);}
       V d=norm(c.f*c.focal+c.x*((x+u-W*.5f)*2/W)+c.y*((Ht*.5f-y-v)*2/W));
       Sample a=sampleScene(c.eye,d,seed);
       color+=a.color*min(1.f,16.f/(lum(a.color)+.0001f));
       if(!s)zdepth[i]=a.depth*dot(d,c.f);
     }
     img[i]=color*(c.exposure/spp);
   }
   relief(c);
   if(temporal)history.integrate(c,no,jx,jy,spp);
   lens(c);
   atmosphere(c);
   diffusion();
   float fade=getenv("NO_FADE")?1.f:smooth(0,.82f,t+.07f)*smooth(39.98f,38.52f,t);
   #pragma omp parallel for
   for(int i=0;i<W*Ht;i++){
     float r=sq((i%W)*2.f/W-1)+sq(((i/W)*2.f-Ht)/W);
     float grain=lattice(i+no*333011u)-.5f;
     V a=grade(img[i],r,grain);

     auto tonemap=[=](float x){return (unsigned char)(255.f*sat(x)*fade+.5f);};
     rgb[i*3]=tonemap(a.x);rgb[i*3+1]=tonemap(a.y);rgb[i*3+2]=tonemap(a.z);
   }
   fwrite(rgb.data(),1,rgb.size(),stdout);
   cerr<<no<<" "<<now()-tick<<"s\n";
 }
}

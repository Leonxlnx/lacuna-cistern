#include "integration.h"
#include <cstdio>
#include <ctime>
#include <cstdlib>
#include <sstream>

double cpu(){
 timespec time;
 clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&time);
 return time.tv_sec+time.tv_nsec*1.e-9;
}

// A stratified exposure with camera movement over a 150-degree shutter.
// The first ray stays centered for an accurate depth buffer.
struct Exposure{
 Camera c;
 float u,v,shutter,instant;
 float lensU=0,lensV=0;
 bool center;
 Exposure(int frameNo,int sample,bool temporal,int spp){
   center=!sample||quality<2;
   shutter=center?0.f:fract(sample*.618034f);
   instant=frameNo/24.f+shutter*shutterDuration;
   c=frame(instant);c.prepare();
   int j=sample+(temporal&&spp<8 ? frameNo:0);
   u=fract(.5f+j*.754877666f);
   v=fract(.5f+j*.569840296f);
   if(quality>=2&&sample){
     float a=2*PI*fract(sample*.318309886f);
     float r=sqrtf(fract(sample*.41421356f))*c.aperture;
     lensU=cosf(a)*r;lensV=sinf(a)*r;
   }
 }
 Sample shoot(int x,int y,uint32_t& seed)const{
   secondsNow=instant;rayTime=shutter;
   V lensOffset;
   float a=u,b=v;
   if(!center){
     // Rotate the aperture samples independently per photosite so defocus
     // does not form ghost copies of edges or bright filaments.
     uint32_t i=x+y*W;
     float angle=lattice(i+78125u)*2*PI;
     float cs=cosf(angle),sn=sinf(angle);
     lensOffset=c.x*(cs*lensU-sn*lensV)+c.y*(sn*lensU+cs*lensV);
     a=fract(u+lattice(i+19827u));b=fract(v+lattice(i+122227u));
   }
   V d=c.f*c.focal+c.x*((x+a-W*.5f)*2/W)+c.y*((Ht*.5f-y-b)*2/W);
   d=norm(d-lensOffset*(c.focal/c.focus));
   auto s=sampleScene(c.eye+lensOffset,d,seed);
   s.depth*=dot(d,c.f);
   return s;
 }
};

int main(int argc,char** argv){
 if(argc<6){cerr<<"Usage: out/lacuna width height samples startFrame endFrameExclusive [frameStep] [quality] [cpuSecondsPerFrame]\n";return 1;}
 W=atoi(argv[1]);Ht=atoi(argv[2]);int spp=atoi(argv[3]),first=atoi(argv[4]),end=atoi(argv[5]),step=argc>6?atoi(argv[6]):1;
 quality=argc>7?atoi(argv[7]):0;
 double budget=argc>8?atof(argv[8]):0;
 if(W<=0||Ht<=0||spp<1||step<=0||first<0||first>=end||end>960||budget<0)return 2;
 omp_set_num_threads(4);
 double start=now();init();initFillets();initFlows();cerr<<"Build "<<now()-start<<"s\n";
 img.resize(W*Ht);temp.resize(W*Ht);zdepth.resize(W*Ht);
 vector<unsigned char> rgb(W*Ht*3);
 History history;
 bool temporal=step==1&&end-first>1&&quality<2;
 vector<int> frames;
 if(auto list=getenv("OPUS_FRAMES")){
   istringstream input(list);
   int f;
   while(input>>f){
     if(f<0||f>959)return 2;
     frames.push_back(f);
   }
   temporal=false;
 }else for(int no=first;no<end;no+=step)frames.push_back(no);
 for(int no:frames){
   double tick=now();float t=no/24.f;
   Exposure reference(no,0,temporal,spp);
   Camera c=reference.c;
   animate(t);
   // Time only the path sampling work, excluding imports, encoding, I/O
   // and time when the machine is suspended. Every pass adds new rays.
   if(quality>=2)stats.assign(W*Ht,{});
   double startCPU=cpu();
   int done=0;
   do {
     int count=done==0?spp:2;
     // A fixed minimum keeps expensive close-ups from losing samples.
     if(!done&&budget>0)count=max(count,(no>=480&&no<624)?32:24);
     vector<Exposure> rays;
     for(int s=0;s<count;s++)rays.emplace_back(no,done+s,temporal,spp);
     #pragma omp parallel for schedule(dynamic,3)
     for(int y=0;y<Ht;y++)for(int x=0;x<W;x++){
       int i=y*W+x;
       uint32_t seed=hash32(i+17+no*37711+done*196613u);
       V color=done?img[i]:V(0);
       for(int s=0;s<count;s++){
         Sample a=rays[s].shoot(x,y,seed);
         float value=lum(a.color);
         constexpr float limit=16.f;
         float weight=min(1.f,limit/(value+.0001f));
         color+=a.color*weight;
         if(quality>=2){
            stats[i].second+=sq(value*weight);
            if(done+s==0)stats[i].n=a.n;
         }
         if(done+s==0)zdepth[i]=a.depth;
       }
       img[i]=color;
     }
     done+=count;
     if(budget>0)cerr<<"pass "<<no<<" "<<done<<" spp "<<cpu()-startCPU<<" CPU s\n";
   }while(cpu()-startCPU<budget);
   double traced=cpu()-startCPU;
   for(V& p:img)p*=c.exposure/done;
   if(quality>=2)integrateLight(c,done);
   relief(c);
   if(temporal)history.integrate(c,no,reference.u,reference.v,spp);
   if(quality<2)lens(c);
   secondsNow=t;rayTime=0;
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
   if(fwrite(rgb.data(),1,rgb.size(),stdout)!=rgb.size())return 3;
   fflush(stdout);
   cerr<<"frame "<<no<<" "<<done<<" spp "<<traced<<" CPU s "<<now()-tick<<" wall s\n";
 }
}

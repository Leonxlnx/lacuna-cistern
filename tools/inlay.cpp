// Native camera windows for checking sub-centimetre features. The assembled
// movie source and production engine are read-only. Expose a smaller region
// at four times the review density, without the film's screen-space overlays.
#include "exposure.h"

struct Window{ int frame,cx,cy; const char *name; };
int main(int argc,char **argv){
    constexpr int sw=6144,sh=2688,width=864,height=504,spp=24;
    // Centers use coordinates of the 1536 by 672 viewfinder.
    const Window windows[]={{526,645,546,"gearwork"}, {228,473,463,"fringe"},
                            {377,669,494,"dolphin"}, {744,760,177,"rosette"}};
    quality=2;
    omp_set_num_threads(4);
    init();initFillets();initFlows();
    bool rendered=false;
    for(auto window: windows){
        if(argc>1&&string(argv[1])!=window.name)continue;
        rendered=true;
        W=sw;Ht=sh;
        const int no=window.frame;
        const int x0=4*window.cx-width/2, y0=4*window.cy-height/2;
        if(x0<0||y0<0||x0+width>W||y0+height>Ht)return 1;
        animate(no/24.f);
        vector<Exposure> rays;
        for(int i=0;i<spp;i++)rays.emplace_back(no,i,false,spp);
        Camera cam=rays.front().c;
        img.resize(width*height);temp.resize(width*height);
        zdepth.resize(width*height);stats.assign(width*height,{});
        // In the upward shot the camera rolls and focuses through the oculus.
        // Lock off the study camera and stop down to resolve the mosaic.
        if(no==744){
            cam.aperture*=.08f;
            cam.exposure*=1.28f;
            for(auto& ray:rays){
                ray.c=cam;
                ray.lensU*=.08f;ray.lensV*=.08f;
            }
        }
        double startCPU=cpu();
        #pragma omp parallel for schedule(dynamic,2)
        for(int y=0;y<height;y++)for(int x=0;x<width;x++){
            const int i=y*width+x;
            const int index=x+x0+sw*(y+y0);
            uint32_t seed=hash32(index+17+no*37711);
            V total=0;
            for(int j=0;j<spp;j++){
                auto sample=rays[j].shoot(x0+x,y0+y,seed);
                float lum0=lum(sample.color),weight=min(1.f,16.f/(lum0+.0001f));
                total+=sample.color*weight;
                stats[i].second+=sq(lum0*weight);
                if(!j){stats[i].n=sample.n;zdepth[i]=sample.depth;}
            }
            img[i]=total*(cam.exposure/spp);
        }
        double traced=cpu()-startCPU;
        // Apply the film's variance filter with the same physical blur width.
        W=width;Ht=height;cam.aperture*=float(sw)/width;
        integrateLight(cam,spp);
        ofstream pic(string("out/opus/")+window.name+".ppm",ios::binary);
        pic<<"P6\n"<<width<<" "<<height<<"\n255\n";
        for(int y=0;y<height;y++)for(int x=0;x<width;x++){
            float r=sq((x+x0)*2.f/sw-1)+sq(((y+y0)*2.f-sh)/sw);
            V c=grade(img[y*width+x],r,0);
            for(float b:{c.x,c.y,c.z})pic.put((unsigned char)(255.f*sat(b)+.5f));
        }
        pic.close();
        if(!pic)return 2;
        cerr<<window.name<<"  frame "<<no<<"  "<<spp<<" spp  "<<traced<<" CPU s\n";
    }
    return rendered?0:3;
}

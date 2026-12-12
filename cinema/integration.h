#pragma once
#include "optics.h"

// The first hit gives a guide to surface continuity. The radiance variance
// is measured across the lens, subpixel and shutter samples before exposure.
// Work in linear light and skip members of a neighbourhood separated by
// in-focus geometry. This keeps small specular lines and carvings resolved.
struct Statistics{
  float second=0,variance=0;
  V n;
};
vector<Statistics> stats;
void integrateLight(Camera c,int samples){
 if(samples<3)return;
 float gain=sq(c.exposure)/samples;
 #pragma omp parallel for schedule(static)
 for(int i=0;i<W*Ht;i++){
   float v=stats[i].second*gain-sq(lum(img[i]));
   stats[i].variance=max(0.f,v/(samples-1));
 }
 #pragma omp parallel for schedule(static)
 for(int y=0;y<Ht;y++)for(int x=0;x<W;x++){
   const int i=y*W+x;
   const float z=max(.01f,zdepth[i]),center=lum(img[i]);
   const float focusBlur=W*.5f*c.focal*c.aperture*abs(1.f/z-1.f/c.focus);
   float bokeh=smooth(.82f,4.2f,focusBlur);
   float invDepth=1.f/(.016f+.007f*z);
   float centerVar=stats[i].variance;
   float relative=sat(sqrtf(centerVar)/(center+.002f));
   // Expand only in defocused or high-variance regions.
   int r=1+(relative>.096f||bokeh>.13f);
   float spatial=r==1?.69f:.37f;
   V sum=img[i];
   float total=1;
   for(int a=-r;a<=r;a++)for(int b=-r;b<=r;b++){
      if(!a&&!b)continue;
      int j=indexXY(x+a,y+b);
      float depth=sq((zdepth[j]-z)*invDepth);
      float normal=len2(stats[i].n-stats[j].n);
      float continuity=mix(1.f/(1.f+depth+13*normal),1.f,bokeh*.93f);
      if(continuity<.005f)continue;
      float vcenter=centerVar+stats[j].variance+sq(.033f*center+.00037f);
      float diff=sq(lum(img[j])-center)+.034f*len2(img[j]-img[i]);
      float range=sq(vcenter/(vcenter+diff*.221f));
      float shape=sq(1.f/(1+.53f*spatial*(a*a+b*b)));
      float coeff=shape*range*continuity;
      sum+=img[j]*coeff;total+=coeff;
   }
   float trust=smooth(.009f,.073f,relative);
   temp[i]=mix(img[i],sum/total,.34f+.66f*trust);
 }
 img.swap(temp);
}

#pragma once
#include "shading.h"

// Each sloping skylight defines a finite chord of single scattering.
// Jitter along the chord before testing real occlusion by the rim, rings,
// branches, coping and bowl. A low multiple-scattering floor softens umbrae.
inline V air(V o,V d,float t,V col,uint32_t& seed){
 float fog=expf(-.0275f*t);
 V result=mix(V(.016,.037,.047),col,fog);
 V u=d-slope*d.z;
 float inv=1.f/max(len2(u),1e-6f);
 for(V c:holes){
   V v=o-c-slope*(o.z-c.z);
   float center=-dot(u,v)*inv;
   float rr=len2(v+u*center);
   if(rr>4.05f)continue;
   float w=sqrtf((4.05f-rr)*inv);
   float t0=max(0.f,center-w),t1=min(t,center+w);
   if(t1<=t0)continue;
   if(d.z>.001f)t1=min(t1,(11.1f-o.z)/d.z);
   if(t1<=t0)continue;
   float phase=.028f+.081f*sq(sq(sat(dot(d,sun))));
   float sum=0;
   int count=(quality>=2&&t1-t0>.61f)?3:1;
   float jitter=rng(seed);
   for(int j=0;j<count;j++){
      float s=mix(t0,t1,(j+jitter)/count);
      V p=o+d*s;
      V q=v+u*s;
      float radius=len2(q);
      float fall=smooth(4.05f,2.50f,radius);
      if(fall<.001f)continue;
      float lit=.135f;
      if(radius<3.86f&&visible(p,sun,14.6f-p.z+.55f))lit=1.f;
      float stripe=.56f+.64f*noise(q*5.7f)+.28f*noise(q*13.9f);
      float airMass=.57f+.74f*noise(p*.74f+secondsNow*.032f);
      sum+=expf(-.037f*s)*fall*(1.f+sq(p.z/6.53f))*stripe*lit*airMass;
   }
   result+=V(1,.895,.732)*(sum*phase*min(t1-t0,11.f)/count);
 }
 return result;
}

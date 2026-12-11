#pragma once
#include "shading.h"
// Integrate the chord inside each inclined beam, then taper both ends.
// The beam is textured in the plane of the corresponding roof aperture.
inline V air(V o,V d,float t,V col){
 float fog=expf(-.039f*t);
 V result=mix(V(.022,.048,.061),col,fog);
 V u=d-slope*d.z;
 float inv=1.f/max(len2(u),1e-5f);
 for(auto c:holes){
   V v=o-c-slope*(o.z-c.z);
   float center=-dot(u,v)*inv;
   float rr=len2(v+u*center);
   if(rr>4.05f)continue;
   float w=sqrtf((4.05f-rr)*inv);
   float t0=max(0.f,center-w),t1=min(t,center+w);
   if(t1<=t0)continue;
   float dist=(t0+t1)*.5f;
   V m=o+d*dist;
   if(m.z>11.1f)continue;
   float soft=0;
   for(float f:{.16f,.5f,.84f}){
      V q=v+u*mix(t0,t1,f);
      soft+=smooth(4.f,2.1f,len2(q))*(.33f+noise(q*5.2f)*.33f);
   }
   float glow=(.022f+.097f*sq(sq(sat(dot(d,sun)))))*(1+sq(m.z/6));
   result+=V(1,.89,.65)*(soft*glow*min(t1-t0,10.f)*expf(-.045f*dist));
 }
 return result;
}
inline V ripples(V p,float &foam){
 float t=secondsNow;
 V n=V(0);
 // Superimposed capillary and long gravity waves. Short waves travel more slowly.
 const V waves[]={{.64,.77,7.2},{.93,-.36,11.4},{-.45,.89,16.9},{.11,-.99,27},{-.71,-.70,44},{.95,.31,65},{-.23,.97,98}};
 float amp=.021f;
 float warp=noise(p*2+V(0,0,t*.32f))*2;
 for(auto v:waves){
    float phase=dot(p,v)*v.z-t*sqrtf(v.z*9.81f)+warp;
    n+=v*(amp*cosf(phase));
    amp*=.77f;
 }
 foam=0;
 if(len2(p)<64){
   for(int i=0;i<6;i++){
      float a=i*PI/3-PI*.5f;
      V w=p-V(cosf(a),sinf(a),0)*3.64f;
      float rr=len2(w);if(rr>10)continue;
      float r=sqrtf(rr);
      n+=norm(w)*(.13f*sinf(r*39-t*13+warp)*sq(sat(1-r*.36f))/(1+3*r));
      if(rr<.29f){
         float f=noise(p*42+V(0,0,t*9));
         foam+=sat((.31f-r)*3.5f+f-.63f)*.9f;
         n+=V(f-.5f,noise(p*53+V(t*9,0,0))-.5f,0)*foam;
      }
   }
 }
 n.z=1;
 return norm(n);
}
inline V reservoir(V p,V d,uint32_t &seed){
 float foam;
 V n=ripples(p,foam);
 V rd=reflect(d,n);
 rd.z=max(.004f,rd.z);
 float fres=.042f+.94f*powf(sat(1+dot(d,n)),4.2f);
 H r=hit(p+Z*.002f,rd,96);
 V mirror=r.f?shade(r,rd,seed,true):V(5.1,7.5,9);
 mirror=air(p,rd,r.dist,mirror);
 V bed=V(.003,.022,.026);
 float sunlight=0;
 for(auto &c:holes){
    float rr=len2(c-slope*c.z-p);
    if(rr<120){
      float glow=6.5f/(rr+3)*sq(1-rr/120);
      sunlight+=smooth(4.42f,1.51f,rr+1.55f*(noise(p*5+secondsNow*.25f)-.5f));
      bed+=aqua*(.083f*glow);
    }
 }
 if(sunlight>.01f&&!visible(p+Z*.004f,sun,14))sunlight*=.09f;
 if(sunlight>.01f)bed+=V(.061,.48,.39)*sunlight*(.64f+.65f*caustic(p-d*.6f));
 for(auto &l:lightGrid[tile(p)]){
    V q=l.pos-p;
    float rr=len2(q);if(rr>65)continue;
    float strength=l.power/(rr+.13f)*sq(1-rr/65);
    float reflection=sq(max(0.f,1-(1-dot(norm(q),rd))*rr*25/(.24f+rr*.025f)));
    bed+=l.color*(strength*(.012f+reflection*2.9f));
 }
 return mix(bed,mirror,fres)+V(.48,.75,.73)*foam;
}
struct Sample{V color;float depth;};
Sample sampleScene(V o,V d,uint32_t& seed){
 float t=d.z<-.00001f?-o.z/d.z:150;
 H h=hit(o,d,min(150.f,t));
 V color;
 if(h.f)color=shade(h,d,seed,false);
 else if(t<150)color=reservoir(o+d*t,d,seed);
 else if(d.z>.02f){
     float f=sat(dot(d,sun));
     return {V(2.9,5.3,7.8)+sunColor*(3+powf(f,160.f)*42.f),60};
 }else return {V(.034,.064,.081),90};
 return {air(o,d,h.dist,color),h.dist};
}

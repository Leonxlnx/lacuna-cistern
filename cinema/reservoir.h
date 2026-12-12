#pragma once
#include "atmosphere.h"
// Surface coordinates in metres. Only gravity waves displace the waterline.
// The shorter trains contribute their analytic slopes to the optical normal.
struct WaterLine {
 float height;
 V slope;
};
inline WaterLine waterLine(V p){
 const float t=secondsNow;
 WaterLine w{};
 auto wave=[&](float x,float y,float a,float phase){
    float angle=p.x*x+p.y*y+phase-t*sqrtf(9.81f*sqrtf(x*x+y*y));
    w.height+=a*sinf(angle);
    w.slope+=V(x,y,0)*(a*cosf(angle));
 };
 wave( 1.91f, 2.92f,.00215f,1.3f);
 wave(-4.81f, 1.77f,.00157f,4.7f);
 wave( 5.19f, 5.67f,.00109f,2.1f);
 wave( 3.26f,-9.17f,.00073f,5.6f);
 wave(-8.37f,11.46f,.00055f,.76f);
 return w;
}
inline V ripples(V p,float &foam){
 const float t=secondsNow;
 p.z=0;
 WaterLine swell=waterLine(p);
 V g=swell.slope;
 // Countercurrents catch the fine ripples in short moving patches. Dispersion
 // is omega^2 = g k + (surface tension / density) k^3, for freshwater.
 float drift=noise(p*.81f+V(-.12f*t,.06f*t,.13f*t))-.5f;
 float breeze=noise(p*2.37f+V(.37f*t,.12f*t,.25f*t))-.5f;
 V q=p+V(.054f*drift+.012f*breeze,.023f*breeze-1.6f*swell.height,0);
 auto wave=[&](float x,float y,float a,float phase){
    float k2=x*x+y*y,k=sqrtf(k2);
    float angle=q.x*x+q.y*y+phase-t*sqrtf((9.81f+.0000725f*k2)*k);
    return V(x,y,0)*((a/k)*cosf(angle));
 };
 g+=(wave(  8.19f, 15.47f,.0093f,1.7f)+wave( 20.25f, 14.37f,.0077f,4.3f)+
     wave( -8.97f, 31.03f,.0064f,5.9f)+wave( 35.72f, 24.09f,.0051f,3.8f))*(.94f+drift);
 g+=(wave(-19.36f,-12.41f,.0061f,3.2f)+wave(-41.51f, 17.48f,.0058f,1.8f)+
     wave( 16.31f,-56.77f,.0047f,2.3f)+wave( 62.36f,-47.17f,.0038f,5.1f))*(.91f-drift+.6f*breeze);
 g+=(wave( 86.31f, 52.56f,.0036f,1.7f)+wave( 46.32f,122.41f,.0027f,5.5f)+
     wave(-91.36f,151.61f,.0019f,3.1f)+wave(192.72f,-97.84f,.0012f,2.7f))*(.84f+1.25f*breeze);
 // The keeper's skiff rocks at its mooring. Small waves radiate away
 // from its sides and bend round the stem and the transom.
 V local=p-boatOffset;
 if(len2(local)<22){
    V along=V(-sinf(yaw),cosf(yaw),0);
    float y=dot(local,along);
    V fromHull=local-along*clamp(y,-1.47f,1.47f);
    fromHull.z=0;
    float r=sqrtf(len2(fromHull)+.0001f);
    float gap=r-.66f+.135f*sq(y);
    float offset=.44f*y+1.6f*drift;
    float kick=.012f*sinf(16.2f*gap-12.61f*t+offset)+.005f*sinf(37.1f*gap-19.07f*t-offset);
    g+=(fromHull/r)*(kick*sq(sat(1.f-.39f*max(gap,0.f))));
 }
 foam=0;
 // Outgoing waves from the six spouts. Geometrical spreading damps
 // the wave trains, while a second, shorter train breaks the crests.
 if(len2(p)<68.f){
   static constexpr V falls[]={{0,-3.64f,0},{3.15233f,-1.82f,0},{3.15233f,1.82f,0},
                               {0,3.64f,0},{-3.15233f,1.82f,0},{-3.15233f,-1.82f,0}};
   for(int i=0;i<6;i++){
      V w=p-falls[i];
      float rr=len2(w);if(rr>18.f)continue;
      float r=sqrtf(rr+.00001f);
      V radial=w/r;
      float crest=r+.038f*drift+.014f*breeze+1.81f*swell.height;
      float a=25.3f*crest-15.77f*t+i*2.4f;
      float b=42.4f*crest-20.53f*t-i*1.7f;
      float amp=smooth(4.22f,.13f,r)/sqrtf(.045f+r);
      float rings=.022f*cosf(a)+.016f*cosf(b)+.01f*cosf(73.9f*crest-27.46f*t+i);
      g+=radial*(amp*rings);
      if(r>.57f)continue;
      // Advection in polar coordinates keeps bubbles moving outwards
      // along the radius, without an angular seam or repeating tiles.
      V cell=radial*5.8f+V(0,0,29.f*r-t*6.2f+i*15.f);
      float fizz=noise(cell), spray=noise(cell*3.1f+V(t*.59f,0,0));
      float shape=r+.104f*(fizz-.5f)+.034f*(spray-.5f)-.025f*dot(radial,falls[i]);
      float churn=smooth(.41f,.045f,shape);
      float wash=smooth(.51f,.12f,shape)*smooth(.54f,.80f,spray);
      foam+=sat((.33f+.64f*spray)*churn*churn+.54f*wash);
      g+=V(fizz-.5f,spray-.5f,0)*(.66f*churn+.18f*wash);
   }
 }
 return norm(Z-g);
}
// Directional sunlight through suspended fine sediment. Each sample on
// the refracted view ray is back-projected to the surface along refracted
// sunlight. The aperture edge widens with depth as the light scatters.
inline V submerged(V p,V through,float &beam){
 V inside(0);
 beam=0;
 V downSun=V(sun.x,sun.y,0)*.7502f;
 downSun.z=-sqrtf(1.f-len2(downSun));
 V trace=through+V(downSun.x,downSun.y,0)*(through.z/downSun.z);
 trace.z=0;
 for(V c:holes){
    V v=p-c+slope*c.z;
    v.z=0;
    float rr=len2(v);
    if(rr>123.f)continue;
    inside+=V(.006f,.029f,.031f)*(sq(1-rr/123.f)*9.f/(rr+9.f));
    if(rr>31.f)continue;
    float nearBeam=smooth(3.88f,2.76f,len2(v+trace*.15f));
    float midBeam=smooth(4.97f,2.11f,len2(v+trace*.71f));
    float farBeam=smooth(7.87f,1.18f,len2(v+trace*1.69f));
    float cover=.31f*nearBeam+.43f*midBeam+.26f*farBeam;
    if(cover<.001f)continue;
    V start=p+trace*.47f;
    start.z=.009f;
    // A real shadow at the water's edge with a diffuse indirect floor.
    // The smoothed aperture is already included in cover. Trace to
    // just below the vault for obstructions inside the reservoir.
    float lit=visible(start,sun,8.f)?1.f:.18f;
    beam+=cover*lit;
    V q=p+through*.79f;
    float shimmer=caustic(q+trace*.25f);
    inside+=V(.044f,.122f,.101f)*cover*lit*(.86f+.38f*shimmer);
 }
 return inside;
}
inline V reservoir(V p,V d,uint32_t &seed){
 float foam;
 V n=ripples(p,foam);
 // At grazing angles, back-facing wavelets are masked by earlier crests.
 // Bound the apparent slope, preserving unit length and reflection energy.
 float projection=dot(d,V(n.x,n.y,0));
 if(projection>-.42f*d.z*n.z){
   float factor=(-.42f*d.z*n.z)/projection;
   n=norm(V(n.x*factor,n.y*factor,n.z));
 }
 constexpr float eta=1.f/1.333f;
 float ci=sat(-dot(d,n)),ct=sqrtf(1-eta*eta*(1-ci*ci));
 float fres=.5f*(sq((eta*ci-ct)/(eta*ci+ct))+sq((ci-eta*ct)/(ci+eta*ct)));
 V rd=reflect(d,n),through=d*eta+n*(eta*ci-ct);
 H r=hit(p+Z*.001f,rd,96);
 V mirror=r.f?shade(r,rd,seed,true):V(5.1,7.5,9);
 mirror=air(p,rd,r.dist,mirror,seed);
 float beam;
 V scatter=submerged(p,through,beam);
 float sediment=noise((p+through*.54f)*.87f+V(0,0,.13f*secondsNow));
 V bed=V(.0034f,.0145f,.0161f)*(.77f+.46f*sediment)+scatter;
 // Trace the near part of the underwater ray to catch the submerged
 // hull, column plinths, leaf stems and bronze votive bowls. The deeper
 // reservoir is optically thick and converges to the in-scattered colour.
 H sub=hit(p-Z*.001f,through,.82f);
 if(sub.f){
    const auto &f=*sub.f;
    float s=sub.dist;
    V attenuation(expf(-3.6f*s),expf(-2.31f*s),expf(-2.14f*s));
    attenuation*=smooth(.82f,.34f,s);
    V object=linear(V(f.r,f.g,f.b))*V(.47f,.69f,.68f)*(.037f+.34f*beam*sat(dot(sub.n,sun)));
    bed+=(object-bed)*attenuation;
 }
 V glints;
 for(const auto &l:lightGrid[tile(p)]){
    V q=l.pos-p;
    float rr=len2(q);if(rr>65||q.z<0)continue;
    float dist=sqrtf(rr+.00001f);
    float power=l.power*sq(1-rr/65.f);
    float strength=power/(rr+.15f);
    bed+=l.color*(strength*.0045f);
    if(dist>r.dist+l.radius*1.4f)continue;
    // Angular spread of the emitter plus unresolved capillary waves.
    float width2=sq(.54f*l.radius)+.000155f*rr;
    float miss2=len2(q-rd*dist);
    if(miss2>28.f*width2)continue;
    float lobe=sq(width2/(width2+miss2)) * sq(1-miss2/(28.f*width2));
    glints+=l.color*(lobe*power*.106f/(width2+.001f));
 }
 if(beam>.0f&&dot(rd,sun)>.998f&&r.dist>12.f)
    glints+=sunColor*(180.f*sq(.00012f/(.00012f+len2(rd-sun))));
 V waterColor=mix(bed,mirror+glints,fres);
 V froth=V(.25f,.31f,.31f)+sunColor*(1.15f*beam);
 return mix(waterColor,froth,foam);
}
struct Sample{V color;float depth;V n={};};
Sample sampleScene(V o,V d,uint32_t& seed){
 float t=d.z<-.00001f?-o.z/d.z:150;
 // Bound the intersection by the deepest possible trough. Only trace
 // the displaced water surface if no geometry hides that interval.
 float band=t<150.f?-.0062f/d.z:0.f;
 H h=hit(o,d,min(150.f,t+band));
 if(t<150.f&&h.dist>=t-band){
    WaterLine w=waterLine(o+d*t);
    float denom=min(-.024f,d.z-dot(d,w.slope));
    t+=clamp(w.height/denom,-band,band);
    if(!h.f||h.dist>t){
       V c=reservoir(o+d*t,d,seed);
       return {air(o,d,t,c,seed),t};
    }
 }
 if(h.f)return {air(o,d,h.dist,shade(h,d,seed,false),seed),h.dist,h.n};
 if(d.z>.02f){
     float f=sat(dot(d,sun));
     return {V(2.9,5.3,7.8)+sunColor*(3+powf(f,160.f)*42.f),60};
 }
 return {V(.034,.064,.081),90};
}

#pragma once
#include "world.h"
constexpr V holes[]={{0,0,10.7},{-8,-16,10.7},{8,16,10.7},{8,-24,10.7},{-16,8,10.7},{16,-8,10.7},{0,32,10.7},{0,-40,10.7}};
constexpr V slope(.245,.155,1);
V sun=norm(slope);
constexpr V sunColor(1,.855,.61), skylight(.47,.80,1), aqua(.13,.74,.72);
struct Mat{V base,n;float shine,rough;};
inline Mat finish(H h){
 auto& f=*h.f;V p=h.p,n=h.n;
 if(h.boat){V a=p-boatOffset;p=V(dot(a,transform({1,0,0})),dot(a,transform({0,1,0})),dot(a,transform({0,0,1})));}
 V al=linear({float(f.r),float(f.g),float(f.b)});
 float shine=.032f,r=.45f,bump=.169f;
 float coarse=fbm(p*1.6f),mid=noise(p*19.5f),fine=noise(p*91);
 float grain=(fine-.5f)+(mid-.5f)*.65f;
 if(f.kind<=granite){
    float grime=smooth(.52f,.27f,coarse+.048f*grain);
    float stains=fbm(p*V(2.15,2.15,.42));
    float pool=smooth(.4f,.12f,p.z+.22f*grain);
    float patina=grime*.36f+.39f*smooth(.37f,.15f,stains)+pool*.25f;
    al*=mix(V(1.05),V(.23,.20,.14),sat(patina*1.8f))*(.94f+.37f*grain);
    if(f.kind==marble){
       float vein=fabsf(sinf(4*p.x+2*p.z+p.y+12*coarse+.19f*grain));
       al*=.97f-.39f*smooth(.18f,.015f,vein);r=.234f;bump=.039f;
    }else if(f.kind==brick){bump=.165f;r=.61f;}
    else if(f.kind==granite)al*=.87f+.43f*fine;
    else if(f.kind==plain){bump=0;}
    float wet=sat(pool+smooth(.33f,.21f,stains)*.74f);
    r=mix(r,.16f,wet);shine+=.085f*wet;
    if(p.z<1.6f){
      float mossy=smooth(.98f,.15f,p.z+stains*.8f+.17f*grain);
      al=mix(al,V(.062,.102,.037),mossy);
    }
 }else if(f.kind==wood){
    V q=p*4;
    float g=noise(q*V(7,3,14)+V(coarse*2));
    al*=.78f+.52f*g+.145f*grain;r=.32f;bump=.06f;
 }else if(f.kind>=iron&&f.kind<=gold){
    float tarnish=smooth(.56f,.29f,coarse+grain*.19f);
    if(f.kind==bronze)al=mix(al,V(.036,.235,.18),.79f*tarnish);
    al*=.99f-.42f*tarnish+.17f*grain;
    r=(f.kind==gold?.142f:f.kind==brass?.225f:.33f)+.115f*tarnish;
    shine=f.kind==iron?.22f:f.kind==bronze?.31f:.68f;bump=.056f;
 }else if(f.kind==ceramic){r=.18f;bump=.025f;shine=.1f;}
 else if(f.kind==leaf||f.kind==moss){al*=.69f+.64f*mid;shine=.052f;}
 else if(f.kind==water){
    p.z+=secondsNow*2.35f;r=.11f;bump=.41f;shine=.5f;
    al=V(.17,.33,.36)*(.23f+noise(p*14)*.71f);
 }else al*=.86f+.28f*mid;
 if(h.dist<33&&bump>0){
    V b=V(noise(p*66),noise(p*43),noise(p*80))-.5f;
    b+=V(coarse-.5f,mid-.5f,fine-.5f);
    n=norm(n+b*(bump*smooth(33,8,h.dist)));
 }
 return {al,n,shine,r};
}
// GGX distribution with Schlick Fresnel, finite luminous area.
inline V brdf(Mat a,V view,V l,float radius){
 float nl=dot(a.n,l);
 if(nl<=0)return V(0);
 V h=norm(view+l);
 float nv=max(.05f,dot(view,a.n)),nh=sat(dot(a.n,h)),vh=sat(dot(view,h));
 float r2=sq(a.rough*a.rough)+radius*radius;
 float D=r2/max(1e-8f,sq(nh*nh*(r2-1)+1));
 float k=sq(1+a.rough)*.125f;
 float g=nl/((nv*(1-k)+k)*(nl*(1-k)+k));
 float f=sq(sq(1-vh))*(1-vh);
 V F=(a.shine>.14f?a.base*1.55f:V(1))*a.shine;
 return a.base*nl+mix(F,V(1),f)*(D*g*.25f);
}
inline float caustic(V p){
 V q=p*V(1.9,1.9,2.6);
 q.z+=secondsNow*.34f;
 float c=noise(q+.75f*noise(q*1.52f));
 return sq(sat(1.f-abs(c-.47f)*11.f))+.4f*sq(sat(1.f-abs(noise(q*1.61f+.8f)-.53f)*14));
}
int quality=0;
inline V shade(H h,V d,uint32_t& seed,bool secondary){
 Mat a=finish(h);
 V n=a.n,p=h.p,ro=p+h.geom*.0025f;
 auto k=h.f->kind;
 if(k==flame)return a.base*V(21,17,11);
 if(k==glow)return a.base*4.3f;
 V flux(.038,.048,.061);
 flux*=.77f+.31f*n.z;
 V radiance;
 float direct=0, caustics=0;
 for(V hole:holes){
   V l=hole-p;
   float rr=len2(l);
   if(rr>355)continue;
   float fall=sat(1-rr/355);
   V wi=norm(l);
   float vis=fall*fall*51.f/(rr+4);
   float facing=sat(.39f+.61f*dot(n,wi));
   flux+=skylight*(vis*(.058f+.71f*facing));
   if(a.shine>.08f||vis>.55f)radiance+=skylight*brdf(a,-d,wi,min(.75f,1.75f/sqrtf(rr)))*vis*.57f;
   V patch=hole-slope*hole.z-p;
   float rr2=len2(patch);
   float bounce=sq(sat(1-rr2/158))*7.5f/(rr2+4);
   caustics+=bounce*(.48f+.52f*dot(n,norm(patch)));
   float edge=len2(l-slope*l.z);
   if(edge<3.65f&&l.z>-.25f)direct=smooth(3.43f,2.84f,edge);
 }
 if(caustics>.009f)flux+=aqua*caustics*(.99f+2.55f*caustic(p));
 if(direct>0&&dot(n,sun)>0){
   V dir=quality?norm(sun+.0093f*randomDir(seed)):sun;
   if(visible(ro,dir,14))radiance+=sunColor*brdf(a,-d,dir,.014f)*(12.f*direct);
 }
 for(auto &l:lightGrid[tile(p)]){
    V to=l.pos-p;
    float rr=len2(to);
    if(rr>74)continue;
    float dist=sqrtf(rr);
    V dir=to/(dist+.00001f);
    float attenuation=l.power*sq(1-rr/74)/(rr+sq(l.radius)+.05f);
    flux+=l.color*(.077f*attenuation);
    float nd=dot(n,dir);
    if(nd<=0||attenuation<.006f)continue;
    V ray=quality?norm(to+randomDir(seed)*l.radius*.57f):dir;
    float visibility=(dist<.32f||attenuation<.027f||visible(ro,ray,dist-max(.19f,l.radius*1.6f)))?1.f:.14f;
    radiance+=l.color*brdf(a,-d,dir,min(.85f,l.radius/dist))*(attenuation*visibility);
 }
 if(quality>0){
   V ray=norm(h.n+randomDir(seed));
   if(!visible(ro,ray,1.28f))flux*=.27f;
 }
 if(k==leaf)flux+=V(.08f,.1f,.036f);
 V result=a.base*flux+radiance;
 if(k==gold||k==brass||k==bronze||k==water){
    V dir=reflect(d,n);
    float rim=sq(1-sat(-dot(d,n)));
    float high=sq(sat(dir.z));
    V env=mix(V(.018,.083,.086),V(.21,.25,.31),high);
    if(!secondary && (k==gold||k==brass||k==water)){
        H b=hit(ro,dir,32);
        if(b.f&&b.f->kind!=water){
           V reflected=shade(b,dir,seed,true);
           env=mix(env,reflected,.7f);
        }
    }
    result+=env*a.base*(.35f+rim);
    if(k==water)result+=V(.39,.61,.72)*(.058f+.72f*rim);
 }
 if(k==gold||k==brass){
   result*=V(1.15,.84,.59);
   result+=a.base*V(.49,.24,.085)*sq(sat(dot(reflect(d,n),V(-.9,-.35,.22))));
 }
 if(k==water&&abs(p.z-2.346f)<.024f&&len2(p-Z*p.z)<3.61f){
   result=V(.014,.11,.11)*(.37f+.54f*caustic(p))+result*.24f;
 }
 return result;
}

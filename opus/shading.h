#pragma once
#include "world.h"
constexpr V holes[]={{0,0,10.7},{-8,-16,10.7},{8,16,10.7},{8,-24,10.7},{-16,8,10.7},{16,-8,10.7},{0,32,10.7},{0,-40,10.7}};
constexpr V slope(.245,.155,1);
V sun=norm(slope);
constexpr V sunColor(1,.855,.61), skylight(.48,.84,1), aqua(.111,.81,.77);
#include "foundry.h"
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
 V F=a.spec;
 return a.base*nl+mix(F,V(1),f)*(D*g*.25f);
}
inline float caustic(V p){
 // The intensity of a refracted ray bundle follows the reciprocal
 // determinant of its differential. Evaluate a finite-footprint model of
 // five dispersive wave trains. The same field plays on all wet surfaces.
 V q=p+V(.34f,-.41f,0)*p.z;
 float time=secondsNow;
 float xx=1.f,yy=1.f,xy=0;
 float warp=noise(q*3.4f+V(.18f*time,0,0))-.5f;
 auto wave=[&](float x,float y,float amp,float off){
    float k2=x*x+y*y, k=sqrtf(k2);
    float phase=q.x*x+q.y*y+off+.054f*k*warp-time*sqrtf(9.81f*k);
    float curvature=amp*cosf(phase)/k2;
    xx+=x*x*curvature;
    yy+=y*y*curvature;
    xy+=x*y*curvature;
 };
 wave(13.71f,6.53f,.53f,.16f);
 wave(-6.19f,15.41f,.59f,1.52f);
 wave(23.74f,-9.17f,.38f,2.38f);
 wave(28.53f,25.79f,.24f,3.54f);
 wave(-12.15f,-34.53f,.172f,.72f);
 float area=xx*yy-xy*xy;
 return .158f/sqrtf(.017f+area*area);
}
int quality=0;

// Indirect diffuse radiance from the first surface along a cosine-weighted ray.
// The scene's low frequency ambient term accounts for later bounces.
inline V bounced(V ro, V rd){
 float dist=rd.z<-.001f?min(7.f,-ro.z/rd.z):7.f;
 H surface=hit(ro,rd,dist);
 if(!surface.f)return rd.z<-.001f&&dist<7 ? V(.013,.062,.060):V(.034,.051,.07);
 V p=surface.p,n=surface.n;
 auto &f=*surface.f;
 V tint=linear({float(f.r),float(f.g),float(f.b)});
 if(f.kind==glow||f.kind==flame)return tint*1.52f;
 V flux(.026,.034,.045);
 for(V hole:holes){
   V v=hole-p;
   float rr=len2(v);
   if(rr>200)continue;
   flux+=skylight*(sq(sat(1-rr/200))*18.f/(rr+4)*sat(dot(n,norm(v))));
   if(len2(v-slope*v.z)<2.95f&&dot(n,sun)>0&&visible(p+surface.geom*.0025f,sun,15))
       flux+=sunColor*(dot(n,sun)*1.28f);
 }
 for(const Light &light:lightGrid[tile(p)]){
   V d=light.pos-p;
   float rr=len2(d);
   if(rr>25.f)continue;
   flux+=light.color*(light.power/(rr+.15f)*(.18f+.36f*sat(dot(n,norm(d)))));
 }
 // Limit the influence of occasional very bright hits before accumulation.
 V c=tint*flux;
 return c*(1.f/(1.f+lum(c)*1.5f));
}

inline V shade(H h,V d,uint32_t& seed,bool secondary){
 Mat a=finish(h);
 if(dot(a.n,d)>-.03f)a.n=norm(a.n-d*(dot(a.n,d)+.03f));
 V n=a.n,p=h.p,ro=p+h.geom*.0018f;
 auto k=h.f->kind;
 if(h.part==canopyID||h.part==courtID){
    // Cool diffuse skylight and a stronger transmitted component on leaves.
    float directional=k==leaf?.26f+.63f*abs(dot(n,sun)):sat(dot(n,sun));
    V fill=V(1.46,1.71,2.13)*(.86f+.29f*n.z);
    V sky=norm(h.n+randomDir(seed));
    if(!visible(ro,sky,1.45f))fill*=.55f;
    if(k==leaf)fill+=V(.48,.44,.14);
    float lit=visible(p+sun*.005f,sun,16)?1.f:.088f;
    V lighting=fill+sunColor*(lit*9.3f*directional);
    return a.base*lighting+V(.066,.075,.09)*smooth(45.f,57.f,p.y);
 }
 if(k==flame)return a.base*V(21,17,11);
 if(k==glow)return a.base*4.3f;
 V flux(.034,.042,.053);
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
   if(quality>=2&&vis>.044f&&facing>.08f){
      float a=2*PI*rng(seed),r=1.58f*sqrtf(rng(seed));
      V point=l+V(r*cosf(a),r*sinf(a),.44f);
      if(!visible(ro,norm(point),sqrtf(len2(point))))vis*=.23f;
   }
   flux+=skylight*(vis*(.047f+.71f*facing));
   if(vis>.031f){
      // Project a finite sky disk. For conductors, reflection rays already
      // account for the sharp core of its reflection.
      float scale=(1-.45f*a.metal)*(.43f+.14f*smooth(.12f,.64f,vis));
      radiance+=skylight*brdf(a,-d,wi,min(.75f,1.75f/sqrtf(rr)))*vis*scale;
   }
   V patch=hole-slope*hole.z-p;
   float rr2=len2(patch);
   float bounce=sq(sat(1-rr2/158))*7.5f/(rr2+4);
   caustics+=bounce*(.48f+.52f*dot(n,norm(patch)));
   float edge=len2(l-slope*l.z);
   if(edge<3.65f&&l.z>-.25f)direct=smooth(3.43f,2.84f,edge);
 }
 if(caustics>.009f)flux+=aqua*caustics*(.63f+2.42f*caustic(p));
 if(direct>0&&dot(n,sun)>0){
   V dir=quality?norm(sun+.0093f*randomDir(seed)):sun;
   if(visible(ro,dir,15))radiance+=sunColor*brdf(a,-d,dir,.014f)*(12.f*direct);
 }
 for(auto &l:lightGrid[tile(p)]){
    V to=l.pos-p;
    float rr=len2(to);
    if(rr>74)continue;
    float dist=sqrtf(rr);
    V dir=to/(dist+.00001f);
    float attenuation=(h.boat?.76f:1.f)*l.power*sq(1-rr/74)/(rr+sq(l.radius)+.05f);
    flux+=l.color*(.042f*attenuation);
    float nd=dot(n,dir);
    if(nd<=0||attenuation<.006f)continue;
    V ray=quality?norm(to+randomDir(seed)*l.radius*.57f):dir;
    float visibility=(dist<.32f||attenuation<.027f||visible(ro,ray,dist-max(.19f,l.radius*1.6f)))?1.f:.062f;
    radiance+=l.color*brdf(a,-d,dir,min(.85f,l.radius/dist))*(attenuation*visibility);
 }
 if(quality>=2){
   V ray=norm(h.n+randomDir(seed));
   V indirect=bounced(ro,ray);
   flux=flux*(visible(ro,ray,1.28f)?.89f:.24f)+indirect*.58f;
 }else if(quality>0){
   V ray=norm(h.n+randomDir(seed));
   if(!visible(ro,ray,1.28f))flux*=.27f;
 }
 if(k==leaf)flux+=V(.08f,.1f,.036f);
 V result=a.base*flux+radiance;

 if(k==water || a.metal>.015f || k==ceramic || (a.rough<.264f && a.shine>.043f)){
    float nv=sat(-dot(d,n)),rim=sq(sq(1-nv))*(1-nv);
    V dir=reflect(d,n);
    if(quality>=2)dir=norm(dir+randomDir(seed)*sq(a.rough)*1.31f);
    // Keep microfacet directions above the true triangle.
    if(dot(dir,h.geom)<.01f)dir=norm(dir+h.geom*(.01f-dot(dir,h.geom)));
    V env=mix(V(.014,.054,.062),V(.21,.234,.26),sat(dir.z));
    if(!secondary){
       float limit=dir.z<-.001f?clamp(-ro.z/dir.z,.01f,42.f):42.f;
       H b=hit(ro,dir,limit);
       if(b.f){
          if(b.f->kind!=water){
            V reflected=shade(b,dir,seed,true);
            env=mix(env,reflected,.88f*expf(-.05f*b.dist));
          }
       }else if(dir.z>.025f&&ro.z+dir.z*42.f>10.9f){
          env=V(2.44,4.12,6.18)+sunColor*(1.f+sq(sq(sat(dot(dir,sun))))*1.68f);
       }else if(limit<42){
          V pool=ro+dir*limit;
          for(auto c:holes){
             float rr=len2(c-slope*c.z-pool);
             if(rr<9)env+=aqua*(.42f*smooth(8.f,1.f,rr));
          }
       }
    }
    // Broad reflected daylight from the surrounding illuminated haze.
    float lobe=sq(sat(dot(dir,norm(V(-.25,-.68,.64)))));
    env+=V(.169,.141,.10)*lobe*(.35f+.65f*sat((p.z-1)*.23f));
    V F=mix(a.spec,V(1),rim);
    result+=env*F*(1.f-a.rough*.53f);
    if(k==water){
       // At the glassy surface of the jets, trace through the water and
       // back out. Drop internal bounces after one exit to bound cost.
       V through=V(.025,.094,.1);
       float rad=sqrtf(sq(p.x)+sq(p.y));
       if(!secondary&&rad>1.90f){
          constexpr float eta=.7502f;
          V inside=norm(d*eta+n*(nv*eta-sqrtf(1-eta*eta*(1-nv*nv))));
          H exit=hit(p-h.geom*.0025f,inside,.35f);
          V out=d;
          if(exit.f&&exit.f->kind==water){
             float cost=sat(-dot(inside,exit.n));
             float escape=1-(1-cost*cost)/(eta*eta);
             if(escape>0)out=norm(inside/eta+exit.n*(cost/eta-sqrtf(escape)));
             else out=reflect(inside,exit.n);
          }
          H outside=hit(p+out*.152f,out,33);
          if(outside.f&&outside.f->kind!=water)through=mix(through,shade(outside,out,seed,true),.78f);
          else if(!outside.f&&out.z>.17f)through=V(.49,.85,.98);
       }
       if(rad<1.90f){
          // Refract into the shallow mosaic pool. The radial wall,
          // pillar foot and coin relief all interrupt the view of its floor.
          constexpr float eta=.7502f;
          V inside=norm(d*eta+n*(nv*eta-sqrtf(1-eta*eta*(1-nv*nv))));
          H floor=hit(p-h.geom*.003f,inside,.62f);
          through=V(.014,.092,.081);
          if(floor.f&&floor.f->kind!=water){
             auto& tile=*floor.f;
             V pigment=linear({float(tile.r),float(tile.g),float(tile.b)});
             V v=floor.p;
             float angle=sat(dot(floor.n,sun));
             float caustics=caustic(v);
             float patch=len2(v-slope*(v.z-10.7f)-V(0,0,v.z));
             float direct=smooth(3.43f,2.66f,patch);
             if(direct>0&&(!visible(v+floor.geom*.003f,sun,.18f)||
                         !visible(v+sun*.335f,sun,10.f)))direct*=.21f;
             V light=V(.25f,.53f,.62f)*(.23f+.31f*angle)+sunColor*(1.38f*direct*angle);
             V path=V(expf(-4.3f*floor.dist),expf(-1.92f*floor.dist),expf(-1.53f*floor.dist));
             through=through*(V(1)-path)+pigment*light*path*(.64f+1.23f*caustics);
             if(tile.kind==gold||tile.kind==brass)
                through+=V(.73,.48,.16)*sq(sat(dot(reflect(inside,floor.n),sun)))*(.23f+caustics);
          }
       }
       result+=through*(V(1)-F)*V(.73,.91,.94);
       if(rad>1.91f){
          float flight=(rad-2.263f)/1.377f;
          float foam=noise(V(atan2f(p.y,p.x)*71.f,flight*24-secondsNow*33.08f,flight*4));
          float airFraction=(.07f+.56f*smooth(.05f,1.f,flight))*(.36f+smooth(.3f,.81f,foam));
          result+=V(.156,.196,.205)*airFraction*(.74f+sat(n.z)+.49f*sat(-n.y));
       }
    }
 }
 return result;
}

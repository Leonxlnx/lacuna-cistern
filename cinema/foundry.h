#pragma once
#include "mineral.h"
#include "timber.h"
#include "fillet.h"

struct Mat{V base,n;float shine,rough;V spec;float metal;};

// Work in rest space so chasing, scratches and corrosion stay on the
// moving orrery and the boat. Barycentric coordinates survive both rigs.
inline V restPoint(H h){
 auto &p=h.f->p;
 return p[0]+(p[1]-p[0])*h.u+(p[2]-p[0])*h.v;
}
inline V toWorld(H h,V v){
 if(h.boat)return transform(v);
 if(h.part==clockID)return planetTransform(h.prim,v,secondsNow);
 return v;
}

inline Mat alloy(H h,V al,V n){
 V p=restPoint(h),q=mineral::rotateField(p);
 auto k=h.f->kind;
 bool green=h.f->g>h.f->r;
 float close=smooth(16,3,h.dist);
 float age=noise(q*4.2f)-.5f;
 float bloom=noise(p*19+age)-.5f;
 auto hammer=mineral::field(q*41+age);
 auto fleck=mineral::field(p*154+bloom*.39f);
 // Long polishing scores bordered by small, rarer nicked edges.
 V axis=V(.21f,.31f,.927f);
 float mark=noise(q*V(18,23,522)+hammer.v*.36f);
 float scratch=close*smooth(.28f,.09f,mark)*smooth(-.2f,.17f,bloom+.65f*fleck.v);
 float pits=smooth(-.21f,-.41f,fleck.v+.31f*hammer.v);
 float weather=.57f*age+.44f*bloom+.51f*hammer.v+.41f*fleck.v;
 float edge=smooth(.99f,.79f,dot(n,h.n));
 float oxide=smooth(.14f,-.28f,weather-.25f*pits+.28f*edge);
 V reflectance,tarnish;
 float rough,coverage;
 if(k==gold){
    reflectance=mix(V(.958,.66,.253),V(.993,.826,.46),sat(4.f*(al.y-.49f)));
    tarnish=V(.155,.077,.025);
    coverage=oxide*(.21f+.58f*pits);
    rough=.166f+.111f*oxide;
 }else if(k==brass){
    reflectance=V(.88,.552,.203);
    tarnish=mix(V(.124,.056,.021),V(.028,.126,.099),smooth(-.13f,-.32f,weather));
    coverage=oxide*(.52f+.44f*pits);rough=.239f+.126f*oxide;
 }else if(k==bronze){
    reflectance=green?V(.46,.395,.224):V(.673,.376,.189);
    tarnish=mix(V(.106,.055,.022),V(.034,.175,.131),smooth(.09f,-.17f,weather-(green?.23f:0)));
    coverage=green?.58f+.4f*oxide:.13f+.84f*oxide;
    rough=.30f+.16f*coverage;
 }else{
    reflectance=V(.398,.37,.352);
    tarnish=mix(al*.4f,V(.158,.058,.022),smooth(-.13f,-.39f,weather));
    coverage=.54f+.44f*oxide;rough=.43f+.158f*oxide;
 }
 float metal=sat(1.f-coverage+.08f*edge);
 rough=clamp(rough-.067f*edge+.086f*fleck.v+.19f*scratch+.13f*pits,.094f,.74f);
 V slope=mineral::rotateField(hammer.gradient)*(.033f+.026f*coverage)+
         fleck.gradient*(.026f+.071f*pits+.052f*coverage)*close+axis*(scratch*.13f);
 V nt=toWorld(h,slope);
 n=norm(n-nt+n*dot(n,nt));
 V base=mix(tarnish,reflectance*.241f,metal);
 return {base,n,.3f,rough,mix(V(.045f),reflectance,metal),metal};
}

inline Mat finish(H h){
 const auto &f=*h.f;
 V al=linear({float(f.r),float(f.g),float(f.b)});
 V p=h.p,n=softenEdges(h);
 float shine=.032f,r=.45f;
 if(f.kind>=iron&&f.kind<=gold)return alloy(h,al,n);
 if(f.kind>=stone&&f.kind<=granite)mineralFinish(h,al,n,shine,r);
 else if(f.kind==wood||f.kind==cloth||f.kind==rope)timberFinish(h,al,n,shine,r);
 else if(f.kind==ceramic){
    V q=restPoint(h);
    float fleck=noise(q*169);
    float inclusion=noise(q*32.f+fleck*.22f);
    al*=.64f+.47f*inclusion+.13f*fleck;
    al+=V(.35,.21,.057)*smooth(.827f,.988f,fleck)*smooth(.45f,.69f,inclusion);
    shine=.061f;r=.169f+.106f*fleck;
 }else if(f.kind==leaf||f.kind==moss){
    float cell=noise(p*96),vein=noise(p*V(218,175,48));
    al*=.66f+.48f*cell+.34f*vein;shine=.041f;r=.38f;
    n=norm(n+V(cell-.5f,vein-.5f,noise(p*85)-.5f)*.24f);
 }else if(f.kind==water){
    // Advect surface wrinkles with the accelerating stream.
    float rad=sqrtf(sq(p.x)+sq(p.y));
    float path=(rad-2.263f)/1.377f;
    V q=p*16;
    if(rad>1.91f){
      q.z=path*34-secondsNow*46.85f;
      q.x=atan2f(p.y,p.x)*84.f;q.y=(p.z-2.3f-.282f*path+2.582f*path*path)*8.f;
    }else q.z+=secondsNow*1.47f;
    V detail=V(noise(q),noise(q+17),noise(q+34))-.5f;
    n=norm(n+detail*(rad>1.91f?.52f:.19f));
    shine=.021f;r=.099f;al=V(.006,.021,.022);
 }
 return {al,n,shine,r,V(shine),0};
}

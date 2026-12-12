#pragma once
#include "world.h"

// All coordinates below are in metres in the vessel's own frame. Keep the
// growth lines, abrasion and damp marks registered to the moving timbers.
namespace joinery {
constexpr V X(1,0,0),Y(0,1,0);

// Planed fibres. Return the cross-grain derivative with the value so the
// grooves in the varnish break up its reflections at precisely the pores.
struct Sample { float value, slope; };
inline Sample field(float u,float v) {
 int i=floorf(u),j=floorf(v);
 float x=u-i,y=v-j;
 uint32_t s=198491317u*i+6542989u*j;
 x=x*x*(3-2*x);
 float a=mix(lattice(s),lattice(s+198491317u),x);
 s+=6542989u;
 float b=mix(lattice(s),lattice(s+198491317u),x);
 return {mix(a,b,y*y*(3-2*y)),(b-a)*6*y*(1-y)};
}

// Recover the longitudinal station and height from the raked stem and
// curved sheer of the eight laps in world/skiff.py.
struct Lap {float s,h,width,rise;};
inline Lap lap(V p) {
 float s=clamp(p.y/1.858f,-1.f,1.f),h=0,rise=0;
 float k=p.y>0?.29f:-.158f;
 for(int i=0;i<3;i++){
   float s2=s*s,s4=s2*s2;
   float chine=-.287f+s4*(.188f+.051f*s);
   float sheer=.368f+.19f*s2+.058f*s+s4*(.057f*s+.045f*s2);
   h=(p.z-chine)/(sheer-chine);
   float dz=4*s*s2*.188f+5*s4*.051f;
   rise=mix(dz,.38f*s+.058f+s4*(.285f+.27f*s),h);
   if(i<2){
     float dy=1.858f+k*(4*s*s2*h-s4*rise/(sheer-chine));
     s=clamp(s-(1.858f*s+k*s4*h-p.y)/max(1.0f,dy),-1.f,1.f);
   }
 }
 float w=.756f*(1-(s>0?.961f:.498f)*powf(fabsf(s),2.32f));
 return {s,h,w*(.662f+h*(.388f-.05f*h)+.075f*sinf(h*3.21f)),rise};
}

inline void plank(H hit,V p,V &a,V &n,float &shine,float &r,float detail) {
 const Face &f=*hit.f;
 Lap l=lap(p);
 float side=fabsf(p.x)-l.width;
 bool transom=l.s<-.979f&&fabsf(n.y)>.69f;
 bool stem=p.y>1.82f&&fabsf(p.x)<.055f&&f.r==97;
 bool deck=(p.y>1.09f||p.y<-1.35f)&&l.h>.914f&&l.h<1.047f&&side<-.024f;
 bool hull=!stem&&!transom&&l.h<1.002f&&side>-.031f&&side<.022f;
 bool rail=side>-.063f&&l.h>.997f&&l.h<1.09f;
 bool ribs=!hull&&side<-.022f&&side>-.076f&&l.h<1.025f;
 bool oar=p.x<-.27f&&p.x>-.486f&&p.z>.256f&&p.z<.314f;
 bool thwart=fabsf(p.y+.785f)<.127f||fabsf(p.y-.388f)<.127f;
 float u=p.y,v=p.x+.63f*p.z;
 V across=X+.63f*Z;
 // The actual overlap runs between 1 and 7 mm above each station.
 float lapIndex=clamp(floorf(l.h*8-.012f),0.f,7.f);
 float band=l.h*8-lapIndex;
 float offset=float(f.r)*.113f;
 if(hull||rail) {
   u=1.858f*l.s;
   v=.68f*l.h;
   across=Z-Y*(l.rise/1.858f);
   if(rail) {v+=side*.69f;across+=p.x<0?-.69f*X:.69f*X;}
   offset+=p.x>0?14.7f:-8.1f;
 } else if(transom) {
   u=p.x;v=.68f*l.h;across=Z;
 } else if(deck){
   u=p.x;v=p.y+.33f*p.z;across=Y+.33f*Z;
 } else if(ribs||stem||p.z>.53f){
   u=p.z;v=p.y+.74f*p.x;across=Y+.74f*X;
 } else if(!oar&&(thwart||p.z>.33f)){
   u=p.x;v=p.y+.65f*p.z;across=Y+.65f*Z;
 }

 float wet=smooth(.15f,.041f,p.z+.085f*(noise(p*V(12,12,4))-.5f));
 float bloom=noise(p*V(8,8,2));
 float rubbed=0,stain=0,under=0,tarnish=0;
 float seed=offset+lapIndex*3.6f;
 float knot=0;
 if(hull||transom){
    // Grain sweeps around an occasional dark, elliptical pin knot, with
    // different spacing on each board and on either side of the keel.
    int cell=floorf(u*.93f+seed);
    unsigned id=uint32_t(cell)*672823u+uint32_t(int(seed*43))*1873u;
    if(lattice(id)<.54f){
      float dx=(fract(u*.93f+seed)-.22f-.56f*lattice(id+1))/.059f;
      float dy=(band-.27f-.50f*lattice(id+2))/.15f;
      float rr=dx*dx+dy*dy;
      float influence=sq(sat(1-rr*.135f))*smooth(0,.18f,min(band,1.f-band));
      v+=.0105f*dy*influence;
      knot=smooth(.55f,.015f,rr)+.19f*influence*sq(sinf(9*sqrtf(rr)));
    }
    // Projected lip is burnished. The recess under the next board traps
    // soot. At each fastening a narrow dark wash runs down the lap.
    float chip=field(41*u,91*v).value;
    rubbed=smooth(.169f,.065f,band+.082f*(chip-.5f))*smooth(.24f,.72f,bloom+.31f*chip);
    under=smooth(.88f,1.023f,band);
    if(!transom&&lapIndex>=3){
       float d=fabsf(fract((l.s+.95f)*(17.f/1.9f)+.5f)-.5f);
       stain=smooth(.09f,.006f,d)*smooth(.43f,.21f,band)*(.42f+.58f*chip);
       if(lapIndex==7&&fabsf(l.s)<.958f){
          float dx=fract(l.s/.101f+.5f)-.5f;
          float dy=l.h-.938f;
          float radius=sq(dx*9.5f)+sq(dy*33.f);
          tarnish=smooth(3.2f,.74f,radius+.43f*chip);
          stain=max(stain,tarnish);
       }
    }
 }
 // Earlywood and tighter latewood, with torn pores, fine ray flecks,
 // and long shallow checks in the exposed layer of varnish.
 u+=offset;
 v+=offset*.038f;
 v+=.012f*(field(u*2.9f,v*15.f).value-.5f)+.0023f*(field(u*11,v*47).value-.5f);
 Sample grain=field(5*u,139*v);
 Sample pores=field(21*u,420*v);
 Sample hair=field(42*u,885*v);
 float annual=field(1.7f*u,46*v).value;
 float check=smooth(.71f,.94f,pores.value)*smooth(.38f,.76f,annual);
 float fleck=smooth(.73f,.96f,field(u*82,v*293).value)*detail;
 float rough=field(13*u,56*v).value;
 float bleach=sat(.62f*rubbed+.24f*smooth(.63f,.9f,bloom+.19f*rough)+.11f*check);
 float red=f.r==151&&f.g==40?.61f:1.f;
 float tone=1+.38f*(annual-.5f)+red*(.59f*(grain.value-.5f)
           +.47f*(pores.value-.5f)*detail+.36f*(hair.value-.5f)*detail-.43f*check)
           +detail*.25f*(noise(p*279)-.5f)+fleck*.31f;
 a=mix(a,V(lum(a)),.135f);
 a*=mix(V(.78,.68,.59),V(1.05,1.11,1.13),rough);
 a=mix(a,V(.425,.265,.137),bleach*.69f);
 a*=max(.15f,tone)*(1-.58f*sat(knot))*(1-.46f*under)*(1-.39f*stain);
 a=mix(a,V(.043,.081,.054),tarnish*.33f);
 a*=mix(V(1),V(.63,.65,.58),wet);
 r=mix(.29f+.126f*rough+.16f*bleach+.074f*check,.202f+.045f*rough,wet);
 shine=mix(.036f-.012f*bleach,.055f,wet);
 across=norm(across-n*dot(n,across));
 float bump=.048f*grain.slope+detail*(.049f*pores.slope+.033f*hair.slope);
 n=norm(n+across*(bump*red*(1-.41f*wet)));
}

inline void fabric(H hit,V p,V &a,V &n,float &shine,float &r,float detail) {
 bool cord=hit.f->kind==rope;
 bool roll=hit.boat&&!cord&&p.y<-.57f;
 bool sack=hit.boat&&!cord&&p.y>.42f;
 V q=p;
 V warp=X,weft=Y;
 if(roll){
    float angle=atan2f(p.z-.366f,p.y+.785f);
    q.y=.125f*angle;
    weft=V(0,-sinf(angle),cosf(angle));
 } else if(sack){
    float angle=atan2f(p.y-.752f,p.x-.242f);
    q.x=.173f*angle;q.y=p.z;
    warp=V(-sinf(angle),cosf(angle),0);weft=Z;
 } else if(!cord){
    q.y=p.y-.73f*p.z;weft=Y-.73f*Z;
 }
 float dye=noise(p*22),fuzz=noise(p*563);
 V bump;
 if(cord){
   // The helix and the wicker weave are in the mesh. Only model split
   // reeds and small, loose hemp fibres at this scale.
   float split=noise(p*V(79,89,398));
   a=mix(a,V(lum(a)),.105f);
   a*=.92f+.44f*(dye-.5f)+detail*(.57f*(split-.5f)+.46f*(fuzz-.5f));
   bump=V(fuzz-.5f,split-.5f,noise(p*361)-.5f)*(.23f*detail);
   // The two overboard fenders carry three-ply cords. The ply turns
   // around the normal of each upright strand, at a 40 mm lay length.
   if(hit.boat&&fabsf(p.x)>.58f&&hit.f->r!=104){
     float lay=3.f*atan2f(n.y,n.x)-471.24f*p.z;
     float relief=smooth(.72f,.28f,fabsf(n.z))*detail;
     a*=1.f-.35f*sq(.5f+.5f*cosf(lay))*relief;
     bump+=cross(Z,n)*(.174f*sinf(lay)*relief);
   }
   r=.631f;shine=.023f;
 }else{
   // Soft tension creases across the rolled blanket and gathered neck.
   float gather=sack?smooth(.14f,.46f,p.z):roll?smooth(.061f,.012f,fabsf(fabsf(p.x-.079f)-.196f)):.54f;
   float x=q.x+.006f*(field(21*q.x,13*q.y).value-.5f);
   float y=q.y+.009f*(field(12*q.x,18*q.y).value-.5f);
   Sample crease=field(12*y,54*x),fold=field(11*x,66*y);
   Sample thread=field(66*x,542*y),fill=field(63*y,554*x);
   float flat=sat(.5f+.36f*(dye-.5f)+.35f*(crease.value-.5f));
   float weave=(thread.value+fill.value-1)*.39f+.32f*(fuzz-.5f);
   a=mix(a,V(lum(a)),.117f);
   a*=.90f+.40f*(flat-.5f)+detail*weave+.21f*gather*(crease.value-.5f);
   if(sack) a*=mix(V(.44,.35,.27),V(1),smooth(.02f,.293f,p.z+.078f*(dye-.5f)));
   bump=warp*(crease.slope*(.058f+.135f*gather)+.069f*fill.slope*detail)
        +weft*(fold.slope*.111f+.072f*thread.slope*detail);
   r=.735f+.08f*flat;shine=.019f;
 }
 n=norm(n+bump-n*dot(bump,n));
}
}

inline void timberFinish(H h,V &al,V &n,float &shine,float &r) {
 V p=h.p;
 if(h.boat){
    V x=transform(joinery::X),y=transform(joinery::Y),z=transform(Z);
    auto local=[&](V v){return V(dot(v,x),dot(v,y),dot(v,z));};
    p=local(p-boatOffset);n=local(n);
 }
 float detail=smooth(9.f,2.1f,h.dist);
 if(h.f->kind==wood&&h.boat)joinery::plank(h,p,al,n,shine,r,detail);
 else if(h.f->kind==wood) {
   // Bark on the garden stems, outside the boat.
   float furrow=noise(p*V(108,108,14));
   al*=.74f+.54f*furrow;r=.69f;shine=.022f;
 } else joinery::fabric(h,p,al,n,shine,r,detail);
 al={sat(al.x),sat(al.y),sat(al.z)};
 if(h.boat)n=transform(n);
}

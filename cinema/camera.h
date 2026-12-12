#pragma once
#include "reservoir.h"
struct Camera{
 V eye,aim;
 float fov,exposure=1,roll=0,aperture=0;
 V f,x,y;
 float focal,focus;
 void prepare(){
   f=norm(aim-eye);
   x=norm(cross(f,Z));
   y=cross(x,f);
   x=x*cosf(roll)+y*sinf(roll);
   y=cross(x,f);
   focus=sqrtf(len2(aim-eye));focal=1.f/tanf(fov*PI/360);
   // Smoothly pull toward the foreground boards while circling the bow.
   if(len2(aim-vessel)<2)focus-=.42f+.38f*smooth(-.3f,1.9f,eye.y-vessel.y);
   if(fov==60.f)focus-=.14f;
 }
};
float ease(float t){return mix(t,smooth(0.f,1.f,t),.38f);}
Camera frame(float t){
 if(t<4){
   float u=ease(t/4);
   return {mix(V(-.36,29.28,.32),V(.15,33.13,.91),u),mix(V(0,43.8,2.51),V(0,43.5,2.92),u),81,.87,0,.016};
 }
 if(t<8){
   float u=ease((t-4)/4);
   return {mix(V(-2.39,-28.1,.39),V(.1,-21,.79),u),mix(V(-2,-14,2.7),V(-6,-13,1.8),u),81,1.08,0,.021};
 }
 if(t<12){
   float u=ease((t-8)/4);
   return {vessel+mix(V(4.32,-1,1.44),V(2.84,2.89,1.03),u),vessel+V(.18,.21,.64),72,.90,0,.0088};
 }
 if(t<20){
    float u=ease((t-12)/8);
    return {mix(V(-1.73,-16,.86),V(1.95,-9.6,2.12),u),V(0,0,3.10),67+u*14,.91f,0,.02};
 }
 if(t<26){
    float u=ease((t-20)/6),a=-1.87f+1.48f*u;
    return {V(cosf(a)*4.72f,sinf(a)*4.72f,2.21f+u*1.33f),V(0,0,4.52),60,.86,0,.022};
 }
 if(t<30){
   float u=ease((t-26)/4);
   return {V(2.04f-u*1.1f,-8+u*5.8f,7.36f+u*1.26f),V(0,0,2.94),93,.76,.08f-u*.12f,.018};
 }
 if(t<33){
   float u=ease((t-30)/3);
   return {V(-.43f+u,-7+u*4,4.84),V(0,-2+u*2,9.7f),98,.69,-.19f+u*.36f,.014};
 }
 float u=ease((t-33)/7);
 return {V(1.62f-4.1f*u,-13.f-7*u,.73f+u*3.1f),V(0,0,3.43),79,.96,0,.027};
}

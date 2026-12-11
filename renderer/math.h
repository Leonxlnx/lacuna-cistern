#pragma once
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdint>
using namespace std;
struct V{
 float x,y,z;
 constexpr V(float a=0):x(a),y(a),z(a){}
 constexpr V(float x,float y,float z):x(x),y(y),z(z){}
 V operator-()const{return {-x,-y,-z};}
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
 V operator*(float a)const{return {x*a,y*a,z*a};}
 V operator/(float a)const{return *this*(1.f/a);}
 V& operator+=(V a){return *this=*this+a;}
 V& operator*=(V a){return *this=*this*a;}
};
inline V operator*(float p,V a){return a*p;}
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline float len2(V v){return dot(v,v);}
inline V norm(V v){return v*(1.f/sqrtf(max(1.e-16f,len2(v))));}
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float lum(V a){return dot(a,{.26,.66,.08});}
inline float sq(float x){return x*x;}
inline float sat(float x){return min(1.f,max(0.f,x));}
inline float smooth(float a,float b,float x){float u=sat((x-a)/(b-a));return u*u*(3-2*u);}
inline float mix(float a,float b,float k){return a+k*(b-a);}
inline V mix(V a,V b,float k){return a+(b-a)*k;}
inline V reflect(V d,V n){return d-2*dot(d,n)*n;}
inline float fract(float x){return x-floorf(x);}
inline V linear(V col){return col*col/(255*255);}
constexpr float PI=3.14159265f;
constexpr V Z(0,0,1);
inline uint32_t hash32(uint32_t x){
 x^=x>>16; x*=0x7feb352d; x^=x>>15; x*=0x846ca68b; x^=x>>16;return x;
}
inline float rng(uint32_t &x){x^=x<<13;x^=x>>17;x^=x<<5;return x*2.3283064e-10f;}
inline float lattice(unsigned x){return hash32(x)*2.3283064e-10f;}
inline float noise(V p){
 int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);
 float a=p.x-x,b=p.y-y,c=p.z-z;
 a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 const uint32_t X=198491317u,Y=6542989u,S=357239u;
 uint32_t h=x*X+y*Y+z*S;
 auto sl=[&](uint32_t t){
    return mix(mix(lattice(t),lattice(t+X),a),mix(lattice(t+Y),lattice(t+X+Y),a),b);
 };
 return mix(sl(h),sl(h+S),c);
}
inline float fbm(V p){return noise(p)*.52f+noise(p*2.13f)*.265f+noise(p*4.31f)*.145f+noise(p*9.01f)*.07f;}
inline V randomDir(uint32_t &s){
 float u=2*rng(s)-1, a=2*PI*rng(s), r=sqrtf(1-u*u);return {r*cosf(a),r*sinf(a),u};
}

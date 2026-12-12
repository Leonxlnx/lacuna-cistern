#pragma once
#include "math.h"
#include <embree4/rtcore.h>
#include <iostream>
#include <fstream>
#include <array>
#include <chrono>
#include <omp.h>
#include <filesystem>
using namespace std::chrono;
double now(){return omp_get_wtime();}
enum Surface:uint8_t{plain,stone,marble,brick,plaster,granite,moss,leaf,wood,iron,bronze,brass,gold,cloth,rope,ceramic,water,flame,glow};
struct Face{V p[3],n[3];Surface kind;uint8_t r,g,b;};
static_assert(sizeof(Face)==76);
struct Light{V pos,color;float power,radius;};
struct Part{string name;vector<Face> faces;vector<Light> lights;};
struct H{V p,n,geom;float dist;const Face* f;bool boat=false;unsigned part=~0u,prim=~0u;float u=0,v=0;};
RTCDevice device;
RTCScene scene;
vector<Part> parts;
unsigned boatID=~0u,clockID=~0u,courtID=~0u,canopyID=~0u;
struct Orbit{
 unsigned first,end;
 V axis;
 float speed;
 V turn(V p,float t) const {
   float a=t*speed,c=cosf(a),s=sinf(a);
   return p*c+cross(axis,p)*s+axis*((1-c)*dot(p,axis));
 }
};
vector<Orbit> drives;
constexpr V hub(0,0,4.545);
struct Pinion{Orbit rotation; V pivot;};
vector<Pinion> pinions;
vector<int> pinionID;
unsigned orreryStart=~0u;
V planetTransform(unsigned i,V p,float t,bool vertex=false){
 if(i<drives[0].first||i>=drives[0].end)return p;
 if(i>=orreryStart){
    int id=pinionID[i-orreryStart];
    if(id>=0){
       auto& wheel=pinions[id];
       V pivot=vertex?wheel.pivot:V(0);
       p=pivot+wheel.rotation.turn(p-pivot,t-21.f);
    }
    return drives[0].turn(p,t-21.f);
 }
 for(auto it=drives.rbegin();it!=drives.rend();it++)
    if(i>=it->first&&i<it->end)p=it->turn(p,t-21.f);
 return p;
}
bool useLayer(const string& name){
 if(!getenv("OPUS_STUDY"))return true;
 return filesystem::exists("out/opus/"+name+".tri");
}
void attachDetail(Part &p,const string& name){
 if(!useLayer(name))return;
 string path="out/opus/"+name;
 ifstream in(path+".tri",ios::binary|ios::ate);
 if(!in)throw runtime_error("Missing "+path);
 size_t size=in.tellg(),start=p.faces.size();
 in.seekg(0);
 p.faces.resize(start+size/sizeof(Face));
 if(size%sizeof(Face)||!in.read((char*)&p.faces[start],size))throw runtime_error("Bad "+name);
 if(name!="celestial")return;
 orreryStart=start;
 pinionID.assign(size/sizeof(Face),-1);
 ifstream gears(path+".gears");
 if(!gears)throw runtime_error("Missing pinion table");
 Pinion x;
 auto& r=x.rotation;
 while(gears>>r.first>>r.end>>x.pivot.x>>x.pivot.y>>x.pivot.z>>
       r.axis.x>>r.axis.y>>r.axis.z>>r.speed){
    if(r.first>=r.end||r.end>pinionID.size())throw runtime_error("Bad pinion range");
    x.pivot=x.pivot-hub;
    for(unsigned i=r.first;i<r.end;i++){
       if(pinionID[i]>=0)throw runtime_error("Overlapping drive ranges");
       pinionID[i]=int(pinions.size());
    }
    pinions.push_back(x);
 }
 cerr<<pinions.size()<<" rotating pinions\n";
}
vector<Light> lights;
constexpr V vessel(-8.1,-16.95,0);
constexpr float shutterDuration=150.f/(360.f*24.f);
thread_local float secondsNow=0,rayTime=0;
vector<array<V,3>> closingNormals;
V boatOffset;
float yaw,roll,tilt;
V transform(V p){
 float a=p.z*cosf(roll)+p.x*sinf(roll),b=p.x*cosf(roll)-p.z*sinf(roll);
 float c=p.y*cosf(tilt)-a*sinf(tilt),d=p.y*sinf(tilt)+a*cosf(tilt);
 return {b*cosf(yaw)-c*sinf(yaw),b*sinf(yaw)+c*cosf(yaw),d};
}
struct I3{unsigned a,b,c;};
void append(const string &name,bool extra=false){
 string path=(name=="skiff"||name=="court"||name=="canopy"?"out/cinema/":"out/")+name;
 if(extra)path="out/opus/"+name;
 ifstream in(path+".tri",ios::binary|ios::ate);
 if(!in&&getenv("PARTIAL_SCENE"))return;
 if(!in)throw runtime_error("Missing "+path);
 size_t size=in.tellg();in.seekg(0);
 Part &p=parts.emplace_back();p.name=name;p.faces.resize(size/sizeof(Face));
 if(size%sizeof(Face)||!in.read((char*)p.faces.data(),size))throw runtime_error("truncated geometry");
 // In the extended set the gate opens onto modeled sunlit steps.
 if(name=="shores"){
    erase_if(p.faces,[](const Face& f){return f.kind==glow;});
 }
 if(name=="fountain")attachDetail(p,"celestial");
 if(name=="skiff")attachDetail(p,"skiff_relics");
 ifstream ls(path+".lights");Light l;
 while(ls>>l.pos.x>>l.pos.y>>l.pos.z>>l.color.x>>l.color.y>>l.color.z>>l.power>>l.radius){
    l.color=linear(l.color);p.lights.push_back(l);
 }
 RTCGeometry g=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
 size_t n=p.faces.size();
 if(name=="fountain")rtcSetGeometryTimeStepCount(g,2);
 auto vertices=(V*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,12,3*n);
 auto index=(I3*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,n);
 for(unsigned i=0;i<n;++i){
    for(int j=0;j<3;j++)vertices[3*i+j]=p.faces[i].p[j];
    index[i]={3*i,3*i+1,3*i+2};
 }
 if(name=="skiff")rtcSetGeometryBuildQuality(g,RTC_BUILD_QUALITY_REFIT);
 if(name=="fountain"){
    auto end=(V*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,1,RTC_FORMAT_FLOAT3,12,3*n);
    copy(vertices,vertices+3*n,end);
    closingNormals.resize(n);
 }
 rtcCommitGeometry(g);
 unsigned id=rtcAttachGeometry(scene,g);rtcReleaseGeometry(g);
 if(name=="skiff")boatID=id;
 if(name=="court")courtID=id;
 if(name=="canopy")canopyID=id;
 if(name=="fountain"){
    clockID=id;
    ifstream inDrive(path+".drive");
    Orbit r;
    while(inDrive>>r.first>>r.end>>r.axis.x>>r.axis.y>>r.axis.z>>r.speed){
       if(r.end>n||r.first>=r.end)throw runtime_error("Invalid motion range");
       drives.push_back(r);
    }
    if(drives.size()!=3)throw runtime_error("Regenerate the fountain and its drive");
    if(orreryStart!=~0u){
       if(orreryStart!=drives[0].end)throw runtime_error("Unregistered gear drive");
       drives[0].end=n;
    }
 }
 cerr<<name<<"  "<<n<<" tris  "<<p.lights.size()<<" lights\n";
}
// Each grid tile owns only lights within its support, for close and reflected hits.
array<vector<Light>,16*24> lightGrid;
int tile(V p){return clamp(int((p.y+48)*.25f),0,23)*16+clamp(int((p.x+32)*.25f),0,15);}
#include "flow.h"
void animate(float t){
 secondsNow=t;rayTime=0;
 yaw=-.71f+.04f*sinf(t*.49f);roll=.022f*sinf(t*1.94f);tilt=.012f*sinf(t*2.4f);
 boatOffset=vessel+V(.066f*sinf(t*.83f),.055f*cosf(.5f*t),.021f*sinf(1.82f*t));
 if(boatID!=~0u){
   RTCGeometry g=rtcGetGeometry(scene,boatID);
   auto v=(V*)rtcGetGeometryBufferData(g,RTC_BUFFER_TYPE_VERTEX,0);
   auto &faces=parts[boatID].faces;
   V x=transform({1,0,0}),y=transform({0,1,0}),z=transform({0,0,1});
   for(size_t i=0;i<faces.size();i++)for(int j=0;j<3;j++){
     V a=faces[i].p[j];v[3*i+j]=boatOffset+x*a.x+y*a.y+z*a.z;
   }
   rtcUpdateGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0);rtcCommitGeometry(g);
 }
 if(clockID!=~0u){
   RTCGeometry g=rtcGetGeometry(scene,clockID);
   auto v=(V*)rtcGetGeometryBufferData(g,RTC_BUFFER_TYPE_VERTEX,0);
   auto &faces=parts[clockID].faces;
   auto last=(V*)rtcGetGeometryBufferData(g,RTC_BUFFER_TYPE_VERTEX,1);
   V center(0,0,4.545);
   float close=t+shutterDuration;
   for(unsigned i=drives[0].first;i<drives[0].end;i++)for(int j=0;j<3;j++)
     last[3*i+j]=center+planetTransform(i,faces[i].p[j]-center,close,true);
   animateFlows(last,close);
   for(unsigned i=0;i<faces.size();i++)if(faces[i].kind==water)
     copy(faces[i].n,faces[i].n+3,closingNormals[i].begin());
   for(unsigned i=drives[0].first;i<drives[0].end;i++)for(int j=0;j<3;j++)
     v[3*i+j]=center+planetTransform(i,faces[i].p[j]-center,t,true);
   animateFlows(v,t);
   // A drop can be recycled only under the surface. Avoid sweeping a
   // triangle backwards through the air when a new drop is emitted.
   for(auto mouth:flow::mouths){
     for(int j=0;j<flow::jetSize;j++){
       unsigned i=mouth.first+j;
       if(len2(last[3*i]-v[3*i])>.15f){
          copy(v+3*i,v+3*i+3,last+3*i);
          copy(faces[i].n,faces[i].n+3,closingNormals[i].begin());
       }
     }
   }
   rtcUpdateGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,1);
   rtcUpdateGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0);rtcCommitGeometry(g);
 }
 rtcCommitScene(scene);
 lights.clear();
 for(auto& c:lightGrid)c.clear();
 for(const auto& part:parts)for(auto l:part.lights){
   if(part.name=="skiff")l.pos=transform(l.pos)+boatOffset;
   float x=l.pos.x*32+l.pos.y*55;
   l.power*=.98f+.045f*sinf(t*13+x)+.035f*sinf(t*19.7f+x*2);
   lights.push_back(l);
   for(int i=0;i<16*24;i++)if(sq(float(i%16*4-30)-l.pos.x)+sq(float(i/16*4-46)-l.pos.y)<145.f)lightGrid[i].push_back(l);
 }
}
void init(){
 device=rtcNewDevice("threads=4");scene=rtcNewScene(device);
 rtcSetSceneFlags(scene,RTC_SCENE_FLAG_DYNAMIC);
 rtcSetSceneBuildQuality(scene,RTC_BUILD_QUALITY_LOW);
 for(string name:{"pillars","vaults","shores","fountain","skiff","garden","canopy"})append(name);
 append("court");
 for(string layer:{"tazza","lamps","portico","lilies","lapidary","vaultmosaic","loggia","piscina"})
    if(useLayer(layer))append(layer,true);
 rtcCommitScene(scene);
}
inline H hit(V o,V d,float maxDist=150){
 RTCRayHit r;
 r.ray={o.x,o.y,o.z,.001f,d.x,d.y,d.z,rayTime,maxDist,~0u,0,0};
 r.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(scene,&r);
 if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return {{},{},{},maxDist,nullptr};
 const Face &f=parts[r.hit.geomID].faces[r.hit.primID];
 V geo=norm({r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z});
 V n=norm(f.n[0]+(f.n[1]-f.n[0])*r.hit.u+(f.n[2]-f.n[0])*r.hit.v);
 if(r.hit.geomID==boatID)n=transform(n);
 if(r.hit.geomID==clockID){
    if(f.kind==water){
       auto &m=closingNormals[r.hit.primID];
       V end=m[0]+(m[1]-m[0])*r.hit.u+(m[2]-m[0])*r.hit.v;
       n=norm(mix(n,end,rayTime));
    }else n=planetTransform(r.hit.primID,n,secondsNow);
 }
 if(dot(geo,d)>0)geo=-geo;
 if(dot(n,geo)<0)n=-n;
 if(dot(n,d)>-.001f)n=geo;
 return {o+d*r.ray.tfar,n,geo,r.ray.tfar,&f,r.hit.geomID==boatID,r.hit.geomID,r.hit.primID,r.hit.u,r.hit.v};
}
inline bool visible(V o,V d,float dist){
 RTCRay r={o.x,o.y,o.z,.0025f,d.x,d.y,d.z,rayTime,dist,~0u,0,0};
 rtcOccluded1(scene,&r);return r.tfar>0;
}

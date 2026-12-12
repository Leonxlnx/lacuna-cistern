#pragma once
#include "world.h"
#include <cstring>
#include <numeric>
#include <unistd.h>

// All measurements here are in metres. Only the shading normal is affected.
// Intersection, shadows and the surface position use the original triangles.
namespace fillet {
inline float radius(Surface k) {
 switch(k){
 case stone: return .010f;
 case marble:return .006f;
 case brick:return .009f;
 case plaster:return .008f;
 case granite:return .007f;
 case wood:return .0035f;
 case iron:return .0025f;
 case bronze:return .0022f;
 case brass:return .0018f;
 case gold:return .0014f;
 case ceramic:return .0017f;
 default:return 0;
 }
}
struct Span{ unsigned first, smooth; };
struct Bend{ _Float16 d[3], tx,ty,tz; };
struct Curve{ _Float16 nx[3],ny[3],nz[3]; };
struct Cache {
 vector<Span> spans;
 vector<Bend> bends;
 vector<Curve> curves;
};
inline vector<Cache> table;
constexpr unsigned none=~0u;
inline V faceN(const Face& f){return cross(f.p[1]-f.p[0],f.p[2]-f.p[0]);}

// Weld pairs of edges only, with 20 micron tolerance. Ambiguous junctions
// remain sharp. Keep the winding sign because some lofts are inside-out.
struct Key {
 uint64_t a,b;
 unsigned edge;
 bool operator<(const Key& k)const{return a==k.a?b<k.b:a<k.a;}
};
inline uint64_t key(V p){
 auto q=[](float x){return uint64_t(lrintf(x*50000));};
 return q(p.x)*0x9e3779b185ebca87ull ^ q(p.y)*0xc2b2ae3d27d4eb4full ^ q(p.z)*0x165667b19e3779f9ull;
}
inline unsigned corner(unsigned e,unsigned i){return e-e%3+(e+i)%3;}
struct Pair {unsigned other=none; int sign=1;};
inline vector<Pair> adjacency(const vector<Face>& faces){
 vector<Key> keys;
 keys.reserve(3*faces.size());
 for(unsigned t=0;t<faces.size();t++){
   const Face& f=faces[t];
   if(!radius(f.kind))continue;
   uint64_t a[3]={key(f.p[0]),key(f.p[1]),key(f.p[2])};
   for(unsigned j=0;j<3;j++){
     auto p=a[(j+1)%3],q=a[(j+2)%3];
     if(p!=q)keys.push_back({min(p,q),max(p,q),3*t+j});
   }
 }
 sort(keys.begin(),keys.end());
 vector<Pair> pairs(3*faces.size());
 for(size_t i=0,end;i<keys.size();i=end){
   for(end=i+1;end<keys.size()&&!(keys[i]<keys[end]);end++);
   if(end!=i+2)continue;
   unsigned e=keys[i].edge,g=keys[i+1].edge;
   auto p=[&](unsigned a,int j){return faces[a/3].p[(a+j)%3];};
   int sign=key(p(e,1))==key(p(g,1))?-1:1;
   if(e/3==g/3||len2(p(e,1)-p(g,sign==1?2:1))>2e-9f||len2(p(e,2)-p(g,sign==1?1:2))>2e-9f)continue;
   pairs[e]={g,sign};
   pairs[g]={e,sign};
 }
 return pairs;
}

// Signed disjoint sets: connected shallow facets share an angle-weighted
// normal at their common corner, even across a quad's diagonal.
struct Fans {
 vector<int> parent;
 explicit Fans(size_t count):parent(count){iota(parent.begin(),parent.end(),1);}
 int root(unsigned x){
   int p=parent[x];
   if(unsigned(abs(p))==x+1)return p;
   int q=root(abs(p)-1);
   return parent[x]=p<0?-q:q;
 }
 void join(unsigned x,unsigned y,int sign){
   int a=root(x),b=root(y);
   if(abs(a)!=abs(b))parent[abs(b)-1]=(b<0?-a:a)*sign;
 }
};
inline bool flat(const Face& f){
 return len2(f.n[0]-f.n[1])+len2(f.n[0]-f.n[2])<1e-10f;
}
inline void build(Cache& c,const vector<Face>& faces){
 const unsigned count=faces.size();
 auto pairs=adjacency(faces);
 vector<V> normals(count),cornerN(3*count);
 vector<bool> shallow(3*count),smoothed(count);
 for(unsigned t=0;t<count;t++)normals[t]=norm(faceN(faces[t]));
 {
   Fans fans(3*count);
   for(unsigned e=0;e<3*count;e++){
     auto [g,sign]=pairs[e];
     if(g==none||g<e||dot(normals[e/3],normals[g/3])*sign<.934f)continue;
     shallow[e]=shallow[g]=true;
     if(!flat(faces[e/3])||!flat(faces[g/3]))continue;
     fans.join(corner(e,1),corner(g,sign==1?2:1),sign);
     fans.join(corner(e,2),corner(g,sign==1?1:2),sign);
   }
   vector<V> sums(3*count);
   for(unsigned t=0;t<count;t++)if(radius(faces[t].kind)&&flat(faces[t])){
     auto& f=faces[t];
     for(unsigned i=0;i<3;i++){
       int id=fans.root(3*t+i);
       V a=f.p[(i+1)%3]-f.p[i],b=f.p[(i+2)%3]-f.p[i];
       float angle=atan2f(sqrtf(len2(cross(a,b))),dot(a,b));
       sums[abs(id)-1]+=normals[t]*(id<0?-angle:angle);
     }
   }
   for(unsigned t=0;t<count;t++)if(radius(faces[t].kind)){
     auto& f=faces[t];
     for(unsigned i=0;i<3;i++){
       V n=f.n[i];
       if(flat(f)){
         int id=fans.root(3*t+i);
         V avg=norm(sums[abs(id)-1])*(id<0?-1.f:1.f);
         n=dot(avg,normals[t])>.88f?avg:normals[t];
         if(len2(n-normals[t])>3e-6f)smoothed[t]=true;
       }
       cornerN[3*t+i]=dot(n,normals[t])<0?-n:n;
     }
   }
 }
 auto edgeN=[&](unsigned e){return norm(cornerN[corner(e,1)]+cornerN[corner(e,2)]);};
 c.spans.resize(count+1);
 for(unsigned t=0;t<count;t++){
   const Face& f=faces[t];
   Span& span=c.spans[t];
   span={unsigned(c.bends.size()),none};
   if(!radius(f.kind))continue;
   if(smoothed[t]){
     span.smooth=c.curves.size();
     Curve curve;
     for(unsigned i=0;i<3;i++){
       V v=cornerN[3*t+i]-normals[t];
       curve.nx[i]=_Float16(v.x);curve.ny[i]=_Float16(v.y);curve.nz[i]=_Float16(v.z);
     }
     c.curves.push_back(curve);
   }
   auto add=[&](unsigned e,int winding){
     auto [g,sign]=pairs[e];
     if(g==none||shallow[e]||g/3==t)return;
     // A hard edge is recognized by a genuine break in the authored
     // normals. Tubes, tori and other hand-smoothed curves need no bevel.
     V n=edgeN(e),adj=edgeN(g)*float(sign);
     float cosine=dot(n,adj);
     if(cosine>.96f||cosine<-.40f)return;
     auto& a=faces[e/3];
     auto& b=faces[g/3];
     V p=a.p[(e+1)%3],axis=norm(a.p[(e+2)%3]-p);
     V inside=cross(normals[e/3],axis);
     float h=dot(a.p[e%3]-p,inside);
     float k=abs(dot(b.p[g%3]-p,cross(normals[g/3],axis)));
     float tangent=sqrtf((1-cosine)/(1+cosine));
     float width=min(.46f*min(h,k),.5f*(radius(a.kind)+radius(b.kind))*min(1.f,tangent));
     if(width<.00005f)return;
     V delta=(adj-n*cosine)*(winding/(1+cosine));
     Bend bend;
     for(unsigned i=0;i<3;i++){
       float d=dot(f.p[i]-p,inside);
       if(d<-.000045f)return;
       bend.d[i]=_Float16(clamp(d/width,0.f,60000.f));
     }
     bend.tx=_Float16(delta.x);bend.ty=_Float16(delta.y);bend.tz=_Float16(delta.z);
     c.bends.push_back(bend);
   };
   for(unsigned e=3*t;e<3*t+3;e++){
     add(e,1);
     if(shallow[e]){
       // Carry the strip over the quad diagonal. Otherwise long thin
       // triangles cut a triangular gap out of every specular highlight.
       auto [g,sign]=pairs[e];
       add(corner(g,1),sign);add(corner(g,2),sign);
     }
   }
 }
 c.spans[count]={unsigned(c.bends.size()),none};
}
struct Header {uint64_t version,stamp,count,bends,curves;};
constexpr uint64_t version=0x4c414346494c0002ull;
inline void prepare(Cache& c,const Part& p){
 string file="out/cinema/"+p.name+".fillets";
 // The hero meshes can be rebuilt in out/cinema while the archival
 // meshes remain untouched. Stamp the exact bytes attached to the scene.
 const unsigned char* data=reinterpret_cast<const unsigned char*>(p.faces.data());
 uint64_t stamp=0xcbf29ce484222325ull;
 for(size_t i=0;i<sizeof(Face)*p.faces.size();i+=4){
   uint32_t word;
   memcpy(&word,data+i,sizeof(word));
   stamp=(stamp^word)*0x100000001b3ull;
 }
 Header h;
 ifstream in(file,ios::binary);
 if(in.read((char*)&h,sizeof(h))&&h.version==version&&h.stamp==stamp&&h.count==p.faces.size()
    &&h.bends<=h.count*9&&h.curves<=h.count){
   c.spans.resize(h.count+1);c.bends.resize(h.bends);c.curves.resize(h.curves);
   if(in.read((char*)c.spans.data(),c.spans.size()*sizeof(Span))
      &&in.read((char*)c.bends.data(),c.bends.size()*sizeof(Bend))
      &&in.read((char*)c.curves.data(),c.curves.size()*sizeof(Curve)))return;
 }
 c=Cache();
 build(c,p.faces);
 h={version,stamp,p.faces.size(),c.bends.size(),c.curves.size()};
 string tmp=file+"."+to_string(getpid())+".tmp";
 ofstream out(tmp,ios::binary);
 out.write((char*)&h,sizeof(h));
 out.write((char*)c.spans.data(),c.spans.size()*sizeof(Span));
 out.write((char*)c.bends.data(),c.bends.size()*sizeof(Bend));
 out.write((char*)c.curves.data(),c.curves.size()*sizeof(Curve));
 out.close();
 if(out)filesystem::rename(tmp,file);
 else filesystem::remove(tmp);
}
}
inline void initFillets(){
 filesystem::create_directories("out/cinema");
 fillet::table.resize(parts.size());
 for(unsigned t=0;t<parts.size();t++)fillet::prepare(fillet::table[t],parts[t]);
}
inline V softenEdges(const H& h){
 if(h.part>=fillet::table.size())return h.n;
 const auto& c=fillet::table[h.part];
 auto span=c.spans[h.prim];
 unsigned end=c.spans[h.prim+1].first;
 if(span.first==end&&span.smooth==fillet::none)return h.n;
 float w=1.f-h.u-h.v;
 auto interp=[&](const _Float16* x){return w*float(x[0])+h.u*float(x[1])+h.v*float(x[2]);};
 V delta;
 if(span.smooth!=fillet::none){
   auto& curve=c.curves[span.smooth];
   delta=V(interp(curve.nx),interp(curve.ny),interp(curve.nz));
 }
 for(unsigned i=span.first;i<end;i++){
   auto& b=c.bends[i];
   float d=interp(b.d);
   if(d<1.f){
     // A quarter-circle fillet turns fastest at its bisector.
     float x=sat(1.f-d);
     delta+=V(b.tx,b.ty,b.tz)*(x*(.58f+.42f*x));
   }
 }
 if(len2(delta)<1e-10f)return h.n;
 V orientation=fillet::faceN(*h.f);
 if(h.boat){delta=transform(delta);orientation=transform(orientation);}
 else if(h.part==clockID&&!drives.empty()&&h.prim>=drives[0].first&&h.prim<drives[0].end){
   delta=planetTransform(h.prim,delta,secondsNow);
   orientation=planetTransform(h.prim,orientation,secondsNow);
 }
 if(dot(orientation,h.geom)<0)delta=-delta;
 V n=norm(h.n+delta);
 return dot(n,h.geom)>.35f?n:h.n;
}

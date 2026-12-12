#pragma once
#include "world.h"

// The water patches occupy the original fountain's primitive ranges. The
// rotating cage, marble, nozzle positions and the rest vertices never move
// here. Each time is evaluated independently, including after a camera cut.
namespace flow {
constexpr int sections=48, sides=16, filaments=4, rings=26, strands=5;
constexpr int core=2*sections*sides, threadSize=2*rings*strands+2*(strands-2);
constexpr int jetSize=core+filaments*threadSize, poolSize=2*56*152;
constexpr float fall=0.725535410f; // sqrt(2 * 2.582 / g), seconds to the reservoir
struct Mouth {unsigned first; V out,across; float seed;};
inline vector<Mouth> mouths;
inline unsigned bowl=~0u;

struct Vertex {V p,n;};
struct Writer {
    V* dst;
    vector<Face>& faces;
    unsigned i;
    void tri(Vertex a,Vertex b,Vertex c) {
        dst[3*i]=a.p; dst[3*i+1]=b.p; dst[3*i+2]=c.p;
        auto& n=faces[i++].n;
        n[0]=a.n; n[1]=b.n; n[2]=c.n;
    }
    void quad(Vertex a,Vertex b,Vertex c,Vertex d) {tri(a,b,c);tri(a,c,d);}
    void cap(Vertex x,Vertex y,Vertex z) {
        x.n=y.n=z.n=norm(cross(y.p-x.p,z.p-x.p));
        tri(x,y,z);
    }
    // Preserve the seam across the wrap. Central differences on the displaced
    // surface give a single smooth shading normal at each shared vertex.
    template<int M,int N> void shell(Vertex (&r)[M][N], bool caps=false,bool reverse=false) {
        for(int i=0;i<M;i++)for(int j=0;j<N;j++){
            V around=r[i][(j+1)%N].p-r[i][(j+N-1)%N].p;
            V along=r[min(i+1,M-1)][j].p-r[max(0,i-1)][j].p;
            r[i][j].n=norm(reverse?cross(along,around):cross(around,along));
        }
        if(caps)for(int j=2;j<N;j++)cap(r[0][0],r[0][j],r[0][j-1]);
        for(int i=1;i<M;i++)for(int j=0;j<N;j++){
            int k=(j+1)%N;
            if(reverse)quad(r[i-1][j],r[i][j],r[i][k],r[i-1][k]);
            else quad(r[i-1][j],r[i-1][k],r[i][k],r[i][j]);
        }
        if(caps)for(int j=2;j<N;j++)cap(r[M-1][0],r[M-1][j-1],r[M-1][j]);
    }
};

// The ejection time, rather than distance down the arc, is the material
// coordinate. An upstream velocity fluctuation travels with the water and
// stretches as it accelerates. The mean area varies inversely with speed.
struct Section {
    V center,up;
    float radius,phase,spread;
    Section(const Mouth& m,float u,float time) {
        float e=time-u*fall;
        phase=e*9.15f+m.seed;
        spread=smooth(.02f,.94f,u);
        up=norm(m.out*(5.164f*u-.282f)+Z*1.377f);
        radius=.069f/sqrtf(sqrtf(1+sq((.282f-5.164f*u)/1.377f)));
        center=m.out*(2.263f+1.377f*u)+Z*(2.3f+.282f*u-2.582f*u*u);
        // A swaying core and a weaker short wavelength shear disturbance.
        V drift=m.across*(noise({phase*.47f,.71f,9})-.5f)
               +up*(noise({6.41f,phase*.53f,.3f})-.5f);
        V shear=m.across*(noise({phase,11,0})-.5f)+up*(noise({phase,2,7})-.5f);
        center+=(drift*.053f+shear*.042f)*u;
    }
};

inline void stream(Writer &w,const Mouth& m,float t){
    Vertex r[sections+1][sides];
    for(int i=0;i<=sections;i++){
        float u=1.02f*i/sections;
        Section s(m,u,t);
        float neck=(noise({s.phase*1.2f,.7f,3.8f})-.5f)*(.14f+.53f*s.spread);
        float bend=.21f*sinf(s.phase*1.7f)+u*1.7f;
        for(int j=0;j<sides;j++){
            float a=2*PI*j/sides,x=cosf(a),y=sinf(a);
            // Retain the fluting at the bronze lip, then let turbulence
            // strip it away in lobes that follow the jet downstream.
            const auto &face=w.faces[m.first+2*(min(i,sections-1)*sides+j)+(i==sections)];
            V original=face.p[i==sections?2:0];
            float fluting=dot(original,m.across)*x
                +dot(original-m.out*(2.263f+1.377f*u)-Z*(2.3f+.282f*u-2.582f*u*u),s.up)*y;
            float radius=mix(fluting,s.radius,smooth(0,.4f,u)*.82f);
            float eddy=noise({x*1.82f,y*1.82f,s.phase*1.56f})-.5f;
            float lobes=.057f*sinf(3*a+bend*3+s.phase)+.039f*cosf(5*a-bend*2);
            float warp=neck+eddy*(.24f+.60f*s.spread)+lobes;
            r[i][j].p=s.center+(m.across*x+s.up*y)*(radius*(1+smooth(0,.18f,u)*warp));
        }
    }
    w.shell(r);
    // Two narrow ligaments are stripped from opposite sides, pinched and
    // drawn back into the core. Their starts are inside the nozzle.
    for(int k=0;k<2;k++){
        Vertex strand[rings+1][strands];
        for(int i=0;i<=rings;i++){
            float u=1.024f*i/rings;
            Section s(m,u,t);
            float a=m.seed+PI*k+.64f*sinf(k+u*5)+.37f*sinf(.72f*s.phase+k);
            float kinks=noise({s.phase*1.07f,float(k),2})-.5f;
            float lift=.68f+u*(1.08f+1.78f*kinks);
            V q=s.center+(m.across*cosf(a)+s.up*sinf(a))*(s.radius*lift);
            float pinch=smooth(.25f,.76f,noise({s.phase*1.5f,4,float(k)}));
            float width=mix(.015f,.0018f,pinch*smooth(.08f,.52f,u));
            for(int j=0;j<strands;j++){
                float b=2*PI*j/strands;
                strand[i][j].p=q+(m.across*cosf(b)+s.up*sinf(b))*width;
            }
        }
        w.shell(strand,true);
    }
}

// Free droplets use the last two filament ranges. A fresh launch velocity
// is chosen only after the previous drop has passed below the water plane.
template<int N,int R> inline void drop(Writer& w,const Mouth &m,float t,unsigned id){
    uint32_t seed=hash32(m.first+id*4973u);
    float rate=1.11f+.085f*rng(seed);
    float cycle=t*rate+rng(seed);
    float u=fract(cycle)*1.14f;
    seed=hash32(seed+uint32_t(floorf(cycle))*357239u);
    float a=2*PI*rng(seed);
    float side=.015f+.03f*rng(seed),splay=.076f+.148f*rng(seed);
    V kick=m.across*cosf(a)+Z*sinf(a);
    V q=m.out*(2.263f+1.377f*u)+Z*(2.3f+.282f*u-2.582f*u*u)+kick*(side+u*splay);
    V velocity=m.out*1.377f+Z*(.282f-5.164f*u)+kick*splay;
    V axis=norm(velocity),right=norm(cross(Z,axis)),up=cross(axis,right);
    float rad=.0047f+.008f*sq(rng(seed));
    float reach=rad+.0024f*sqrtf(len2(velocity))/fall;
    Vertex end[2]={{q-axis*reach,-axis},{q+axis*reach,axis}};
    Vertex v[R][N];
    for(int i=0;i<R;i++)for(int j=0;j<N;j++){
        float b=2*PI*j/N,c=PI*((i+1.f)/(R+1)-.5f);
        V disk=(right*cosf(b)+up*sinf(b))*cosf(c);
        v[i][j]={q+disk*rad+axis*(reach*sinf(c)),norm(disk*reach+axis*(rad*sinf(c)))};
    }
    for(int j=0;j<N;j++){
        int k=(j+1)%N;
        w.tri(end[0],v[0][k],v[0][j]);
        for(int i=1;i<R;i++)w.quad(v[i-1][j],v[i-1][k],v[i][k],v[i][j]);
        w.tri(end[1],v[R-1][j],v[R-1][k]);
    }
}

inline void surface(Writer &w,float t){
    // Six convergent intakes and the return flow at the pedestal excite
    // dispersive waves in the shallow basin. The stone rim masks the seam.
    Vertex v[57][152];
    for(int i=0;i<=56;i++)for(int j=0;j<152;j++){
        V p=w.faces[bowl+2*(min(55,i)*152+j)].p[i==56?1:0];
        p.z=0;
        float r=.55f+i*.024f;
        float h=.0037f*sinf(31*r-17.44f*t+.54f*sinf(4*atan2f(p.y,p.x)))
               +.0027f*sinf(18*p.x+7*p.y-13.77f*t)+.0023f*cosf(22*p.y-6*p.x+14.95f*t);
        for(const auto &m:mouths){
            float d=len2(p-m.out*1.869f);
            h+=.0081f*sinf(39*sqrtf(d)-19.56f*t+m.seed)/(1+27*d);
        }
        p.z=2.346f+h;
        v[i][j].p=p;
    }
    w.shell(v,false,true);
}
} // namespace flow

inline void initFlows(){
    using namespace flow;
    mouths.clear();
    bowl=~0u;
    if(clockID==~0u)return;
    const auto &faces=parts[clockID].faces;
    for(unsigned i=0;i<faces.size();){
        if(faces[i].kind!=water){++i;continue;}
        unsigned start=i;
        while(i<faces.size()&&faces[i].kind==water)i++;
        if(i-start==poolSize){bowl=start;continue;}
        if(i-start!=jetSize)throw runtime_error("Unexpected water mesh in fountain");
        float a=-PI*.5f+mouths.size()*(PI/3);
        V out(cosf(a),sinf(a),0);
        if(fabsf(dot(out,faces[start].p[0])-2.263f)>.002f)
            throw runtime_error("Unexpected fountain nozzle position");
        mouths.push_back({start,out,cross(Z,out),43*lattice(start)});
    }
    if(bowl==~0u||mouths.size()!=6)throw runtime_error("Incomplete fountain water mesh");
}

inline void animateFlows(V* v,float t){
    using namespace flow;
    if(clockID==~0u)return;
    Writer w{v,parts[clockID].faces,bowl};
    surface(w,t);
    static_assert(14*2*6*3+2*7*2==2*threadSize);
    for(const auto &m:mouths){
        w.i=m.first;
        stream(w,m,t);
        for(unsigned j=0;j<14;j++)drop<6,3>(w,m,t,j);
        drop<7,2>(w,m,t,14);
    }
}

#pragma once
#include "world.h"

namespace mineral {
// Rotating a three-dimensional field keeps it continuous over mouldings,
// curved soffits and the cut ends of blocks. This rotation is its own inverse.
inline V rotateField(V p) {
    return V((p.x+p.y+p.z)*(2.f/3))-p;
}
struct Relief { float v; V gradient; };

// Cubic lattice interpolation with its analytic partial derivatives.
// Gradients are in lattice units so the same slope can be used at any scale.
inline Relief field(V p) {
    int x=floorf(p.x), y=floorf(p.y), z=floorf(p.z);
    V u=p-V(x,y,z), du=u*(V(1)-u)*6;
    u=u*u*(V(3)-u*2);
    constexpr uint32_t X=198491317u, Y=6542989u, S=357239u;
    uint32_t a=x*X+y*Y+z*S;
    float c0=lattice(a), c1=lattice(a+X), c2=lattice(a+Y), c3=lattice(a+X+Y);
    float c4=lattice(a+S), c5=lattice(a+X+S), c6=lattice(a+Y+S), c7=lattice(a+X+Y+S);
    float x0=mix(c0,c1,u.x), x1=mix(c2,c3,u.x);
    float x2=mix(c4,c5,u.x), x3=mix(c6,c7,u.x);
    float y0=mix(x0,x1,u.y), y1=mix(x2,x3,u.y);
    float dx=mix(mix(c1-c0,c3-c2,u.y),mix(c5-c4,c7-c6,u.y),u.z);
    return {mix(y0,y1,u.z)-.5f, du*V(dx,mix(x1-x0,x3-x2,u.z),y1-y0)};
}
} // namespace mineral

inline void mineralFinish(H h,V &al,V &n,float &shine,float &r) {
    using namespace mineral;
    const auto &f=*h.f;
    const V p=h.p, q=rotateField(p);
    // Offset the rock strata with the original quarry colours. Staining
    // remains in world space so runnels can cross multiple masonry courses.
    const float cut=lattice(f.r*65536u+f.g*256u+f.b)*19.f;
    float wash=noise(q*1.13f)-.5f;
    float vein=noise(p*2.88f+wash)-.5f;
    float seep=noise(p*V(3.1f,3.1f,.53f)+wash*.34f)-.5f;
    float run=noise(p*V(19,19,1.9f)+seep*.84f+vein*.28f)-.5f;
    // Filter the small pits at distance. Keep the larger broken contours.
    const float local=smooth(39,7,h.dist), micro=smooth(18,3,h.dist);
    Relief bed=field(q*7.9f+cut);
    Relief scale=field(p*23.4f+cut+bed.v*.45f);
    Relief grit=field(q*76.5f+cut);
    Relief fine=micro>0 ? field(p*236.7f+cut) : Relief{};
    bed.gradient=rotateField(bed.gradient);
    grit.gradient=rotateField(grit.gradient);
    float dust=grit.v*local+.65f*fine.v*micro;
    float wear=bed.v*.61f+scale.v*.66f+.48f*dust;
    // A friable rind partly detached from the body. The narrow transition
    // carries the steepest slopes, while the exposed interior holds dirt.
    float exposed=smooth(.14f,-.21f,wash*.74f+seep*.68f+vein*.43f);
    float split=wear+.25f*wash+.13f-.15f*exposed;
    float bare=smooth(-.165f,-.318f,split);
    float lip=4*bare*(1-bare);
    float pitting=smooth(-.24f,-.41f,dust+.34f*scale.v+.12f*bed.v)*(.46f+.54f*exposed);
    float slope, polish;
    if(f.kind==marble) {
        // Folded inclusions in marble, with paired veins of translucent
        // calcite and a hairline iron deposit in the principal cleavage.
        float fold=noise(q*V(1.05f,1.23f,2.4f)+cut+vein*.53f)-.5f;
        float plane=dot(p,V(.49f,-.21f,.82f))+.92f*fold+.21f*vein
                    +.073f*bed.v+.034f*scale.v+.009f*dust+cut;
        float seam=fabsf(fract(plane+.5f)-.5f);
        float thread=smooth(.016f,.001f,seam)*smooth(-.33f,.08f,vein+.18f*wear);
        float fissure=fabsf(seam-.077f-.18f*vein-.10f*wash-.036f*bed.v+.022f*scale.v);
        float quartz=smooth(.009f,.001f,fissure)*smooth(-.24f,.09f,bed.v+.41f*dust);
        float border=smooth(.062f,.009f,fabsf(seam-.052f-.057f*bed.v));
        float cloud=smooth(.24f,.025f,seam);
        float milky=smooth(-.09f,.28f,fold+.29f*scale.v+.19f*dust);
        V texture=V(1.f+fold*.56f+.21f*wear-.43f*thread-.24f*cloud);
        texture*=mix(V(1),V(1.24f,1.14f,.96f),border);
        al=al*texture+V(.087f,.077f,.064f)*(border*(.75f+vein)+milky*.61f+quartz*1.38f);
        polish=.253f+.074f*cloud+.046f*milky;
        slope=.048f+.077f*thread;
        bare*=.18f;
        pitting*=.23f;
    } else if(f.kind==stone) {
        // Travertine. Gas cavities follow thin, gently inclined beds.
        V sediment=p*V(4.7f,4.7f,36);
        sediment.z+=(.19f*cut-.53f)*p.x-2.44f*p.y+wash*1.18f+.36f*bed.v;
        float layer=noise(sediment+cut)-.5f;
        float cavities=smooth(-.19f,-.41f,layer+.37f*dust+.27f*scale.v);
        pitting=max(pitting,.61f*cavities);
        al*=mix(V(1),V(.77f,.64f,.52f),cavities)*
            (1.f+.29f*layer+.22f*bed.v+.26f*scale.v+.24f*dust);
        slope=.207f+.067f*cavities;
        polish=.54f;
    } else if(f.kind==brick) {
        float fired=smooth(-.08f,-.32f,bed.v+.42f*scale.v+.21f*dust+.4f*wash);
        float grog=smooth(.22f,.43f,dust+.34f*scale.v);
        al*=mix(V(1.09f,1.04f,.99f),V(.66f,.69f,.72f),fired)*
            (1.f+.35f*scale.v+.35f*dust);
        al+=V(.105f,.082f,.064f)*grog;
        slope=.259f;
        polish=.71f;
    } else if(f.kind==plaster) {
        float flakes=smooth(.09f,.18f,wear+.18f*vein);
        al*=.86f+.53f*flakes+.29f*dust+.34f*scale.v;
        al+=V(.046f,.042f,.033f)*flakes;
        lip=max(lip,4*flakes*(1-flakes));
        polish=.77f;
        slope=.29f;
    } else { // Granite with angular pale feldspar and dark mica inclusions.
        float crystal=smooth(.13f,.29f,dust+.19f*scale.v);
        al*=.95f+.37f*scale.v+.44f*dust;
        al+=V(.14f,.125f,.102f)*crystal;
        slope=.175f;
        polish=.41f-.112f*crystal;
    }
    al*=1.f-.26f*bare-.36f*pitting;
    // Seepage and pale salt crust on the evaporating side of its boundary.
    float trace=seep+.55f*run+.21f*wash+.13f*wear;
    float dark=smooth(-.04f,-.31f,trace);
    float salt=smooth(.054f,.008f,fabsf(trace+.21f+.14f*dust))*
               smooth(-.1f,.23f,vein+.68f*wear+.34f*dust);
    float wet=.55f*smooth(-.19f,-.44f,trace);
    al*=mix(V(.956f,.946f,.932f),V(.42f,.41f,.36f),dark);
    al=mix(al,V(.59f,.51f,.41f),salt*(f.kind==marble?.12f:.32f));
    if(p.z<1.6f) {
        float level=p.z+.16f*seep+.10f*wear+.047f*dust;
        float tide=smooth(.42f,.10f,level);
        float moss=smooth(.78f,.11f,level+.45f*vein)*
                   smooth(.05f,-.26f,trace+.34f*wear+.42f*dust);
        al*=1.f-.46f*tide;
        al=mix(al,V(.065f,.092f,.029f)*(.86f+.54f*dust),.83f*moss);
        al*=1.f-.34f*smooth(.032f,.005f,fabsf(level-.33f));
        wet=max(wet,smooth(.31f,.066f,level));
    }
    // Roll the palest inclusions off below white without changing hue.
    float peak=max(al.x,max(al.y,al.z));
    float high=max(0.f,peak-.73f);
    al*=1.f-high*high/(max(.73f,peak)*(.23f+high));
    r=mix(polish+.071f*bare+.10f*pitting+.10f*wear,.17f,wet);
    shine=mix(.036f,.059f,wet);
    // Project the summed relief gradient onto the current tangent plane.
    V g=bed.gradient*.27f+scale.gradient*.52f+
        grit.gradient*(.83f*local)+fine.gradient*(.68f*micro);
    g*=slope*(.63f+.67f*bare+.75f*lip+.57f*pitting)*(1.f-.45f*wet);
    n=norm(n-(g-n*dot(n,g)));
}

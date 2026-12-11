"""Small modelling library in metres. Triangle positions, shading normals, surface tag and base colour."""
from math import *
import struct,sys,importlib,os,time
from functools import lru_cache

kinds='plain stone marble brick plaster granite moss leaf wood iron bronze brass gold cloth rope ceramic water flame glow'.split()
def rgb(c):
    return tuple(bytes.fromhex(c.lstrip('#'))) if isinstance(c,str) else tuple(round(max(0,min(i,255))) for i in c)
def mat(kind,color):
    return (kinds.index(kind),*rgb(color))
def add(a,b): return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def sub(a,b): return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def mul(a,x): return (a[0]*x,a[1]*x,a[2]*x)
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def length(a): return sqrt(dot(a,a))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a): return mul(a,1/max(length(a),1e-14))
def basis(v):
    u=norm(cross(v,(0,0,1) if abs(v[2])<0.92 else (0,1,0)))
    return u,cross(v,u)
@lru_cache(None)
def ring(n):return [(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]
pack=struct.Struct('<18f4B').pack
count=0
lights=[]
def light(pos,color,power,radius=0.1): lights.append((*pos,*rgb(color),power,radius))
def emit(a,b,c,na,nb,nc,m):
    global count
    output.write(pack(*a,*b,*c,*na,*nb,*nc,*m))
    count+=1
def tri(a,b,c,m):
    n=norm(cross(sub(b,a),sub(c,a)))
    emit(a,b,c,n,n,n,m)
def quad(a,b,c,d,m):
    tri(a,b,c,m);tri(a,c,d,m)
def mesh(verts,faces,m,smooth=False):
    if smooth:
        ns=[(0,0,0)]*len(verts)
        for f in faces:
            a,b,c=(verts[j] for j in f[:3])
            n=norm(cross(sub(b,a),sub(c,a)))
            for j in f:ns[j]=add(ns[j],n)
        ns=list(map(norm,ns))
    for k,f in enumerate(faces):
        s=m[k] if isinstance(m,list) else m
        i=f[0]
        for j,h in zip(f[1:],f[2:]):
            if smooth: emit(verts[i],verts[j],verts[h],ns[i],ns[j],ns[h],s)
            else: tri(verts[i],verts[j],verts[h],s)
def box(center,size,m,angle=0,bevel=0):
    ca,sa=cos(angle),sin(angle)
    h=[v*.5 for v in size]
    b=min(bevel,min(h)*.48)
    def p(i,k):
        x,y,z=[(v if j==k else v-max(0,b))*(1 if i>>j&1 else -1) for j,v in enumerate(h)]
        return add(center,(ca*x-sa*y,sa*x+ca*y,z))
    for k in range(3):
        a,d=1<<((k+1)%3),1<<((k+2)%3)
        for i in (0,1<<k):
            pts=[p(j,k) for j in (i,i+a,i+a+d,i+d)]
            quad(*(pts if i else pts[::-1]),m)
        if b>0:
            l=(k+1)%3
            for i in (0,a,1<<k,a+(1<<k)):
                pts=[p(i,k),p(i,l),p(i+d,l),p(i+d,k)]
                quad(*(pts if bool(i&a)==bool(i&(1<<k)) else pts[::-1]),m)
    if b>0:
        for i in range(8):
            pts=[p(i,k) for k in range(3)]
            tri(*(pts if i.bit_count()%2 else pts[::-1]),m)
def join(a,b,na,nb,m):
    for i in range(len(a)):
        j=i-1
        emit(a[j],a[i],b[i],na[j],na[i],nb[i],m)
        emit(a[j],b[i],b[j],na[j],nb[i],nb[j],m)
def cap(points,m,invert=False):
    for i in range(2,len(points)):
        if invert:tri(points[0],points[i],points[i-1],m)
        else:tri(points[0],points[i-1],points[i],m)
def cyl(a,b,r,m,n=12,r2=None,caps=True):
    if r2 is None:r2=r
    v=sub(b,a)
    if length(v)<1e-9:return
    t=norm(v);u,w=basis(t)
    rad=[add(mul(u,c),mul(w,s)) for c,s in ring(n)]
    pa=[add(a,mul(x,r)) for x in rad];pb=[add(b,mul(x,r2)) for x in rad]
    ns=rad if r==r2 else [norm(add(x,mul(t,(r-r2)/length(v)))) for x in rad]
    join(pa,pb,ns,ns,m)
    if caps:cap(pa,m,True);cap(pb,m)
def tube(points,r,m,n=8,closed=False,caps=True):
    N=len(points)
    if N<2:return
    if closed and length(sub(points[-1],points[0]))<1e-8:N-=1
    for i in range(N+int(closed)):
        if i==N:
            join(last,first,ln,fn,m)
            break
        t=norm(sub(points[(i+1)%N if closed else min(i+1,N-1)], points[(i-1)%N if closed else max(i-1,0)]))
        if i==0 or abs(dot(u,t))>.9999:u,v=basis(t)
        else:v=norm(cross(t,u));u=cross(v,t)
        ns=[add(mul(u,c),mul(v,s)) for c,s in ring(n)]
        radius=r[i] if hasattr(r,'__len__') else r
        row=[add(points[i],mul(x,radius)) for x in ns]
        if i:join(last,row,ln,ns,m)
        else:
            first,fn=row,ns
            if caps and not closed:cap(row,m,True)
        last,ln=row,ns
    if caps and not closed:cap(last,m)
def sphere(center,r,m,n=12,rings=6):
    rx,ry,rz=r if hasattr(r,'__len__') else (r,r,r)
    for j in range(rings+1):
        a=pi*(j/rings-.5);c,s=cos(a),sin(a)
        row=[add(center,(rx*c*x,ry*c*y,rz*s)) for x,y in ring(n)]
        ns=[norm((c*x/max(rx,1e-8),c*y/max(ry,1e-8),s/max(rz,1e-8))) for x,y in ring(n)]
        if j==1:
            for i in range(n):
                emit(last[i-1],row[i],row[i-1],ln[i-1],ns[i],ns[i-1],m)
        elif j==rings:
            for i in range(n):
                emit(last[i-1],last[i],row[i],ln[i-1],ln[i],ns[i],m)
        elif j:
            join(last,row,ln,ns,m)
        last,ln=row,ns
def lathe(center,profile,m,n=32,angle=0):
    cs=ring(n) if angle==0 else [(cos(tau*i/n+angle),sin(tau*i/n+angle)) for i in range(n)]
    for j,(r,z) in enumerate(profile):
        row=[add(center,(r*c,r*s,z)) for c,s in cs]
        if j:
            dr=r-rr;dz=z-zz
            ns=[norm((dz*c,dz*s,-dr)) for c,s in cs]
            join(last,row,ns,ns,m[j-1] if isinstance(m,list) else m)
        last,rr,zz=row,r,z
def torus(center,major,minor,m,n=32,k=8,normal=(0,0,1)):
    u,v=basis(norm(normal))
    tube([add(center,add(mul(u,major*c),mul(v,major*s))) for c,s in ring(n)],minor,m,k,True)
def export(name):
    global output,count,lights
    os.makedirs('out',exist_ok=True)
    file='out/'+name
    count=0;lights=[]
    start=time.monotonic()
    with open(file+'.tmp','wb',buffering=2**20) as output:
        importlib.import_module('world.'+name).build()
    os.replace(file+'.tmp',file+'.tri')
    with open(file+'.lights','w') as f:
        for l in lights:print(*l,file=f)
    print(f'{name}: {count:,} faces {len(lights)} lights in {time.monotonic()-start:.2f}s')
if __name__=='__main__':
    sys.modules['world.geo']=sys.modules[__name__]
    for name in sys.argv[1:]:export(name)

"""Glass and limestone opus vermiculatum under the orrery's upper pool."""
from world.geo import *
from world.fountain import xy
from random import Random

ivory = '#e2ddbf'
jade = '#246d6a'
black = '#152c3e'
gold = '#efb755'
lapis = '#265584'
russet = '#ab4a32'


def colours(r,a,j):
    # Twisted two-colour guilloche border, alternating over and under.
    if j in (0,1,7,9,47,50,59,61):return black
    if j in (2,8,48,49,60):return gold
    if j in (3,4,5,6):
        return jade if sin(36*a+(j-3)*.84)>.1 else ivory
    if j>=51:
        t=a*21
        y=(j-54.5)/2.45
        d1,d2=abs(y-sin(t)),abs(y+sin(t))
        if max(d1,d2)<.66 and cos(t)<0:d1,d2=d2,d1
        if d1<.36:return ivory
        if d1<.66:return black
        if d2<.39:return gold
        if d2<.66:return black
        return jade if cos(t*2)>0 else lapis
    # A twelve-petalled rosette within a second pointed star.
    t=a*12
    h=(j-10)/36
    petal=.17+.69*pow(.5+.5*cos(t),1.52)
    inner=.14+.46*pow(.5+.5*cos(t),1.17)
    rib=abs(sin(t/2))
    if abs(h-petal)<.026:return gold
    if h<petal:
        if rib<.094 and h>.13:return russet
        if h<inner:return jade if rib<.48 else lapis
        return ivory
    if h>.92-.19*(abs(sin(t))):return jade
    if abs(h-.61)<.11 and abs(cos(t*.5))<.168:return gold
    return black


def build():
    rng=Random(78983)
    dr=(1.808-.592)/62
    for j in range(62):
        r=.592+(j+.5)*dr
        count=round(tau*r/dr)
        step=tau/count
        off=rng.random()
        for i in range(count):
            if rng.random()<.008:continue
            a=(i+off)*step
            tone=colours(r,a,j)
            scale=rng.uniform(.78,1.08)
            m=mat('ceramic' if tone!=ivory else 'marble',[scale*k for k in rgb(tone)])
            bottom,top=[],[]
            z=2.126+rng.uniform(-.0021,.0016)
            for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)):
                b=a+step*x*rng.uniform(.425,.487)
                d=r+dr*y*rng.uniform(.42,.49)
                bottom.append(xy(b,d,2.113))
                top.append(xy(b,d,z+rng.uniform(-.0008,.0008)))
            cap(top,m,True)
            for k in range(4):
                quad(bottom[k],bottom[k-1],top[k-1],top[k],m)
    # Offerings settle on the grout. Separate silhouettes on every coin.
    coins=[]
    for i in range(145):
        a=rng.uniform(0,tau)
        r=sqrt(rng.uniform(.67**2,1.73**2))
        s=rng.uniform(.011,.021)
        center=xy(a,r,2.127)
        if any(length(sub(center,o))<s+t+.002 for o,t in coins):continue
        coins.append((center,s))
        m=mat(*rng.choice([('gold','#eab952'),('bronze','#78734a'),('brass','#c49446')]))
        cyl(add(center,(0,0,-.002)),add(center,(0,0,.002)),s,m,18)
        torus(add(center,(0,0,.002)),s*.87,.00075,m,18,5)
        for k in range(4):
            t=a+pi*k/2
            q=add(center,(0,0,.0023))
            tri(add(q,xy(t+.94,.23*s)),add(q,xy(t-.94,.23*s)),add(q,xy(t,.70*s,.00035)),m)

"""Suspended pierced-bronze polycandela in the side aisles."""
from random import Random
from world.geo import *
from world.fountain import bead, xy, Z, leaf

cast=mat('bronze','#705035')
dark=mat('bronze','#2d554a')
link=mat('brass','#c4965a')
gold=mat('gold','#f2ca78')
blue=mat('ceramic','#217277')
glass=mat('glow','#ec863a')
wick=mat('plain','#352011')
flame=mat('flame','#ffe4a3')
enamel=mat('ceramic','#9e3930')


def chain(a,b,step,thick,r):
    axis=norm(sub(b,a))
    u,v=basis(axis)
    span=length(sub(b,a))
    links=max(2,round(span/step))
    for j in range(links):
        side=u if j%2==0 else v
        center=add(a,mul(axis,(j+.5)*span/links))
        path=[add(center,add(mul(side,r*si),mul(axis,span/links*.67*co))) for co,si in ring(12)]
        tube(path,thick,cast if j%3 else link,5,True)


def corona(x,y,z,s,qty,rng):
    def p(r,a,h):return add((x,y,z),xy(a,r*s,h*s))
    origin=p(0,0,0)
    # A scalloped cage and an open silhouette between the upper and lower rims.
    for d,h,w,m in ((.527,.036,.022,cast),(.52,-.082,.015,link),(.47,-.172,.023,cast),
                    (.468,-.19,.009,gold),(.554,.067,.012,link),(.245,-.321,.014,gold)):
        torus(p(0,0,h),s*d,s*w,m,112,8)
    for k in range(qty*2):
        a=k*pi/qty
        for sign in (-1,1):
            path=[p(.52-.052*t*t,a+sign*(.155*sin(t*pi/2)),.039-.209*t)
                  for t in (0,.125,.25,.375,.5,.625,.75,.875,1)]
            tube(path,.011*s,link if sign==1 else cast,6)
        for t in (-1,1):
            b=a+t*.026
            blade=[p(r,b,h) for r,h in ((.12,-.358),(.24,-.329),(.33,-.286),(.42,-.22),(.47,-.17))]
            leaf(blade,xy(a+pi/2),xy(a,1,-1),.027*s,dark if k%2 else cast)
        bead(p(.523,a,-.061),.029*s,gold if k%2 else blue,10,6)
        if k%2:
            path=[p(.469,a,h) for h in (-.185,-.24,-.276)]
            tube(path,.004*s,link,6)
            bead(path[-1],(.015*s,.015*s,.039*s),enamel if k%4==1 else blue,10,7)
            bead(p(.469,a,-.316),.007*s,gold,8,4)
        else:
            lip=p(.541,a,.077)
            profile=[(.016,-.097),(.038,-.084),(.049,-.051),(.054,.028),(.065,.055),(.049,.071),
                     (.034,.076),(.034,.091),(.042,.103),(.02,.104)]
            lathe(lip,[(r*s,h*s) for r,h in profile],
                  [cast,link,glass,glass,glass,link,cast,gold,cast],16)
            base=p(.541,a,.182)
            cyl(base,add(base,(0,0,.028*s)),s*.004,wick,6)
            h=rng.uniform(.064,.099)
            tube([add(base,(s*u,s*v,s*w)) for u,v,w in
                  [(0,0,.012),(0,0,.031),(.001,0,h*.63),(.004,.003,h*.86),(.011,.005,h)]],
                 [s*q for q in (.009,.017,.013,.008,.001)],flame,n=8)
    lathe(origin,[(s*r,s*h) for r,h in [(.001,-.586),(.048,-.538),(.062,-.48),
          (.056,-.443),(.093,-.429),(.094,-.41),(.162,-.356),(.243,-.333),(.243,-.307),
          (.158,-.295),(.04,-.23),(.04,.093),(.011,.135)]],
          [gold,blue,blue,link,link,cast,dark,link,cast,cast,cast,gold],32)
    for j in range(4):
        a=tau*(j+.5)/4
        pin=p(.497,a,.035)
        torus(pin,.054*s,.013*s,link,14,6,xy(a+pi/2))
        chain(p(.496,a,.075),p(.053,a,1.353),.075*s,.007*s,.021*s)
    head=p(0,0,1.39)
    torus(head,.078*s,.016*s,link,20,7)
    bead(head,(.067*s,.067*s,.104*s),cast,n=14,rings=8)
    # Hang the chain from the masonry rather than the open well above the water.
    stop=9.95-sqrt(max(0,abs(y-round(y/8)*8)-1))*.68
    chain(p(0,0,1.45),(x,y,stop+.62),.101*s,.008*s,.03*s)
    for k in range(3):
        q=p(.45,(k+.25)*tau/3,.248)
        light(q,'#ffb46b',s*s*1.48,.185*s)


def build():
    rng=Random(4719)
    # Sightlines stay clear through the central bays. Suspensions avoid the
    # vertical air shafts and the return paths of both moving cameras.
    anchors=[(-7.86,-.42,4.91,1.18),(7.94,-.77,4.66,1.09),
             (-7.68,8.48,4.78,.91),(7.32,8.11,4.35,.97),
             (-2.47,17.55,4.51,.91),(2.47,17.55,4.37,.96),
             (-7.57,-7.55,4.93,.89),(7.27,-7.62,4.24,.93),
             (-15.62,-15.58,3.54,.88),(-15.53,-23.38,4.49,1.04),
             (-7.49,-23.49,4.07,.95),(1.05,-15.26,4.69,.96),
             (-7.52,39.12,4.02,1.06),(7.73,39.22,4.23,1.03)]
    for i,anchor in enumerate(anchors):
        corona(*anchor,12 if i<4 else 9,rng)

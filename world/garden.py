"""Small islands of Nymphaea and floating lights in the cistern.

Leaves grow from an off-centre sinus. Their radial ribs follow the same
corrugated surface as the membrane, right up to its curled edge.
"""
from random import Random

from world.geo import (add, mul, tri, quad, mesh, cyl, torus, tube, lathe,
                       mat, light, cos, sin, hypot, sqrt, pi, tau)

VERDIGRIS = mat('bronze', '#517268')
BRONZE = mat('bronze', '#93582e')
BRASS = mat('brass', '#ce913f')
CLAY = mat('ceramic', '#8e361d')
AMBER = mat('ceramic', '#6c2d0c')
WICK = mat('rope', '#34221a')
REED = mat('leaf', '#545e31')
FIRE = mat('flame', '#ff9f3c')
HEART = mat('flame', '#ffda89')
DEW = mat('water', '#b9ebde')


def radial(center, a, r, h=0, side=0):
    return add(center, (r*cos(a)-side*sin(a), r*sin(a)+side*cos(a), h))


def pad(o, r, rng):
    phase, bearing = rng.random()*tau, rng.random()*tau
    notch = rng.uniform(.097, .31)
    shade = rng.choice([(68, 96, 52), (61, 93, 53), (105, 117, 56),
                        (75, 110, 63), (74, 106, 52), (52, 97, 63)])
    m = mat('leaf', shade)
    mid = mat('leaf', mul(shade, 1.15))
    lip = mat('leaf', (shade[0]*1.17, shade[1]*.92, shade[2]*.94))
    vein = mat('leaf', (shade[0]*1.32, shade[1]*1.19, shade[2]*1.07))
    n = 36 if r > .148 else 27
    def p(i, t, lift=0):
        u = i/n
        a = notch*(1.55-t*.75) + u*(tau-2*notch*(1.55-t*.75))
        d = 1-.17*cos(a)-.10*cos(2*a)+.027*sin(6*a+phase)
        d *= (1-.32*abs(u*2-1)**13)
        ripple = (.034*sin(3*a+phase)+.013*sin(9*a+phase)
                  +.012*cos(11*a-phase)+.008*sin(19*a+phase))
        h = .007 + r*((.067+ripple)*t**3 + .011*sin(9*a)*t) + lift
        return radial(o, bearing+a, r*t*d, h)
    verts, faces, colors = [add(o,(0,0,.007))], [], []
    for j,t in enumerate((.18,.52,.86,.968,1)):
        for i in range(n+1):
            k = len(verts)
            verts.append(p(i,t))
            if i:
                faces.append((0,k-1,k) if j==0 else (k-n-2,k-1,k,k-n-1))
                colors.append([mid,m,m,m,lip][j])
    mesh(verts, faces, colors, smooth=True)
    # A two-millimetre red-green edge, lighter underneath where it rolls up.
    rind = mat('leaf',(shade[0]*1.18,shade[1]*.70,shade[2]*.74))
    edge = ([0] + [1+j*(n+1) for j in range(4)]
            + list(range(1+4*(n+1),len(verts)))
            + [(n+1)*j for j in (4,3,2,1)] + [0])
    bottom = [add(v,(0,0,-.0027)) for v in verts]
    for i,j in zip(edge,edge[1:]):
        quad(verts[i],bottom[i],bottom[j],verts[j],rind)
    mesh(bottom,[f[::-1] for f in faces],rind,smooth=True)
    for i in range(1,n,3):
        q = p(0,.01,.001)
        for t in (.18,.52,.86):
            l, u = p(i-.057*(1.16-t), t, .001), p(i+.057*(1.16-t),t,.001)
            if t==.18:
                tri(q,l,u,vein)
            else:
                quad(la,l,u,ua,vein)
            la,ua = l,u
        for direction in (-1,1):
            tri(p(i,.53,.001),p(i,.56,.001),p(i+direction,.86,.001),mid)

    # Condensation sits on the upper surface of the wider, mature leaves.
    if r>.14:
        index = 3+int((n-6)*phase/tau)
        for i,t,size in ((index,.52,.0048),(index+1,.52,.0026),(index-1,.86,.0021)):
            c = p(i,t)
            lathe(c,[(a*size,b*size) for a,b in
                     [(.70,-.06),(1,.37),(.84,.80),(.44,1.08),(.03,1.15)]],DEW,7)
    cyl(add(o,(0,0,-.021)),add(o,(0,0,.009)),r*.028,REED,6)


def petal(o, a, length, width, tilt, roll, colors, n=6, k=6):
    """Fold a lens-shaped blade, with its tip bending out from the flower."""
    verts, faces, mats = [], [], []
    for j in range(n+1):
        t = j/n
        w = width*(.054+.94*sin(t*pi)**.74)*(1.12-.33*t)
        b = tilt + .19 - .35*t*t
        for i in range(k+1):
            across = (2*i/k-1)
            cup = (.29*across**2 + roll*across)*w
            r = length*t*cos(b)-cup*sin(b)
            h = length*t*sin(b)+cup*cos(b)
            s = len(verts)
            verts.append(radial(o,a,r,h,w*across))
            if i and j:
                faces.append((s-k-2,s-1,s,s-k-1))
                mats.append(colors[min(len(colors)-1,(j-1)*len(colors)//n)])
    mesh(verts,faces,mats,smooth=True)


def blossom(o, s, rng):
    root = add(o,(0,0,.033*s))
    cyl(add(o,(0,0,-.025)),root,.010*s,REED,7,r2=.017*s)
    phase = rng.random()*tau
    for j in range(5):
        a = phase + j*tau/5
        petal(root,a,.085*s,.021*s,.11,.08,[REED,mat('leaf','#7f965a')],5,4)
    for k,(n,l,w,tilt) in enumerate([(10,.113,.028,.34),(9,.099,.025,.75),
                                        (7,.087,.021,1.08),(5,.067,.017,1.29)]):
        for j in range(n):
            a = phase + j*tau/n + .73*k + rng.uniform(-.064,.064)
            base = radial(root,a,.008*s,.004*k*s)
            blush = rng.choice(('#f8dfcf','#efc4b8','#f4e1c4'))
            colors = [mat('leaf', x) for x in ('#d4ad6d',blush,'#fffae5','#fffced')]
            petal(base,a,l*s*rng.uniform(.91,1.09),w*s,
                  tilt+rng.uniform(-.082,.082),rng.uniform(-.22,.22),colors)
    pollen = mat('leaf','#f7a622')
    for j in range(21):
        a = j*2.39996323
        r = sqrt((j+.5)/21)*.025*s
        tip = radial(root,a,r,(.059+rng.random()*.013)*s)
        cyl(radial(root,a,.24*r),tip,.0017*s,pollen,5,caps=False)
        cyl(tip,add(tip,(0,0,.008*s)),.003*s,mat('leaf','#ffd13f'),5,r2=.001*s)


def lucerna(o, s, rng):
    """A shallow votive boat with repoussé brass leaves around a terracotta bowl."""
    def p(a,r,h,side=0):
        return radial(o,a,r*s,h*s,side*s)
    profile = [(.064,-.041),(.099,-.016),(.119,.013),(.124,.032),(.121,.041),
               (.127,.052),(.131,.057),(.129,.063),(.121,.065),(.113,.058),
               (.103,.029),(.083,.017),(.016,.017)]
    lathe(o,[(r*s,z*s) for r,z in profile],
          [BRONZE,BRONZE,CLAY,VERDIGRIS,CLAY,BRASS,BRASS,BRASS,CLAY,CLAY,CLAY,CLAY],
          n=36)
    torus(p(0,0,.028),.125*s,.0033*s,BRASS,36,5)
    torus(p(0,0,.016),.121*s,.0027*s,BRONZE,36,5)
    phase = rng.random()*tau
    # A matched pair of small bronze wire handles brazed to the rim.
    for a in (phase,phase+pi):
        loop = [p(a,.125+.046*sin(t*pi),.048+.025*sin(t*pi),.027*cos(t*pi))
                for t in (j/10 for j in range(11))]
        tube(loop,.004*s,BRASS,6)
    for i in range(18):
        a=i*tau/18+phase
        bottom,tip = p(a,.12,.015),p(a,.14,.065)
        bump = p(a,.132,.04)
        for side in (-1,1):
            mid = p(a+side*.104,.127,.039)
            tri(bottom,bump,mid,BRASS)
            tri(tip,mid,bump,BRASS if side==1 else BRONZE)
    cyl(p(0,0,.033),p(0,0,.037),.106*s,AMBER,32)
    lathe(o,[(r*s,z*s) for r,z in [(.031,.035),(.028,.045),(.015,.052),
                                  (.013,.066),(.006,.069)]],BRASS,15)
    cyl(p(0,0,.065),p(0,.004,.094),.005*s,WICK,7)
    flick = phase+1.01
    tube([p(flick,r,h) for r,h in [(0,.077),(.002,.092),(.005,.107),(.015,.125),(.019,.151)]],
         [s*r for r in (.005,.014,.013,.008,.001)],FIRE,9)
    tube([p(flick,r,h) for r,h in [(0,.082),(0,.094),(.004,.107),(.014,.126)]],
         [s*r for r in (.006,.0147,.0132,.001)],HEART,8)
    light(p(flick,.006,.12),'#ffa24e',.16*s*s,.067*s)


def clear(x,y,r):
    # Masonry, spray and the swept hull of the skiff stay clear of the plants.
    if abs(x-8*round((x-4)/8)-4)<.94+r and abs(y-8*round((y-4)/8)-4)<.94+r:
        return False
    if hypot(x,y)<4.03+r or y>39.04-r:
        return False
    along = .652*(x+8.1)+.758*(y+16.95)
    across = .758*(x+8.1)-.652*(y+16.95)
    return (along/(2.56+r))**2+(across/(1.05+r))**2>1


def build():
    rng = Random(112244)
    used = []
    def place(x,y,r):
        if not clear(x,y,r) or any(hypot(x-u,y-v)<r+w+.008 for u,v,w in used):
            return False
        used.append((x,y,r))
        return True
    for x,y in [(-2.01,-4.67),(-2.39,-5.27),(3.04,-3.04),
                (4.72,-5.11),(-5.43,-1.62),(2.18,4.84),
                (-1.88,37.97),(2.39,37.34),(2.73,37.99),
                (-2.67,-12.97),(-9.98,-18.68)]:
        if place(x,y,.155):
            lucerna((x,y,0),rng.uniform(.83,1.03),rng)
    # The longest chains run along the base of each nearest pier.
    for x,y,rx,ry,n,flower in [
        (-2.64,-4.39,.60,.87,12,True),(-3.87,-5.28,1.06,.40,12,True),
        (-4.65,-2.36,.74,.56,10,False),(3.86,-5.18,1.29,.34,13,True),
        (2.68,-3.77,.49,.79,7,False),(-5.76,-.88,1.13,.77,15,False),
        (4.55,5.30,1.21,.47,8,False),(-2.62,37.54,.56,1.35,14,True),
        (2.12,38.39,.99,.43,11,True),(3.31,35.04,.71,.87,8,False),
        (-9.96,-17.74,.81,.76,13,True),(-8.57,-19.09,.73,.60,8,True),
        (-8.28,-14.53,.61,1.08,11,False),(-3.6,-13.37,1.04,.43,12,False),
        (5.76,-25.5,1.29,.90,10,False),(-2.89,30.26,.77,.80,11,False)]:
        if flower and place(x,y,.143):
            blossom((x,y,0),rng.uniform(.91,1.13),rng)
        count=0
        for _ in range(n*14):
            if count>=n:
                break
            a = rng.random()*tau
            d = rng.random()**.7
            u,v = x+rx*d*cos(a), y+ry*d*sin(a)
            radius = rng.uniform(.075,.21)
            if place(u,v,radius*1.1):
                pad((u,v,0),radius,rng)
                count+=1
        for _ in range(n):
            u,v = x+rng.uniform(-1.61,1.61)*rx,y+rng.uniform(-1.26,1.26)*ry
            if place(u,v,.058):
                color=rng.choice(('#cea452','#b74e29','#c8804f','#e9d8bb'))
                petal((u,v,.003),rng.random()*tau,rng.uniform(.04,.081),
                      .017,.16,.08,[mat('leaf',color)],4,4)

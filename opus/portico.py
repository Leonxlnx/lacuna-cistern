"""North ambulatory. Relief, openwork and votive offerings for the sun gate.

Coordinates are local to the same plane as the original wall. Positive d
is measured out from the wall into the hall and z from the waterline.
"""
from random import Random

from world.geo import *

IVORY = mat('marble', '#f4dfb2')
TIVOLI = mat('stone', '#d2bc9e')
WARM = mat('marble', '#ddab79')
CHALK = mat('marble', '#f7ecd5')
BASALT = mat('granite', '#544239')
SHADOW = mat('granite', '#302e32')
LAPIS = mat('ceramic', '#214865')
SMALT = mat('ceramic', '#376b83')
SEA = mat('ceramic', '#387f79')
BLUE = mat('marble', '#244751')
VERDE = mat('marble', '#447064')
PORPHYRY = mat('marble', '#91342c')
RED = mat('ceramic', '#af5842')
VARNISH = mat('ceramic', '#442620')
COAL = mat('ceramic', '#332935')
GOLD = mat('gold', '#fed28c')
BRASS = mat('brass', '#ca9c64')
BRONZE = mat('bronze', '#967041')
OXIDE = mat('bronze', '#427366')
CANDLE = mat('plain', '#ffe8b1')
FIRE = mat('flame', '#ffd283')
EMBER = mat('glow', '#e56527')
LAUREL = [mat('leaf', v) for v in ('#455337','#778544','#6c8139','#83984c','#506a42')]
FRUIT = [mat('ceramic', v) for v in ('#8d3322','#b95031','#88424c','#63312c')]
FACE = (0,-1,0)


def p(x,d,z):
    return x, 44.1-d, z


def tint(m,rng,spread=16):
    s=rng.uniform(-spread,spread)
    return (m[0],*rgb(tuple(c+s for c in m[1:])))


def bead(x,d,z,r,m,n=10):
    sphere(p(x,d,z),(r,.70*r,r),m,n,n//2)


def strip(x,d,z,w,t,h,m,b=.004):
    box(p(x,d,z),(w,t,h),m,bevel=b)


def arc(x,z,r,d,th,m,start=0,end=pi,n=90):
    tube([p(x+r*cos(t),d,z+r*sin(t)) for t in
          (start+(end-start)*i/n for i in range(n+1))],th,m,8)


def panel_tile(corners,d,h,m):
    """Thin inlaid plaque with exposed sides."""
    high=[p(x,d,z) for x,z in corners]
    low=[p(x,d-h,z) for x,z in corners]
    quad(*high,m)
    for i in range(4):
        quad(high[i-1],high[i],low[i],low[i-1],m)


def diamond(x,d,z,w,h,m):
    panel_tile([(x-w,z),(x,z+h),(x+w,z),(x,z-h)],d,.019,m)


def petal(x,d,z,a,r,w,bend,relief,m,ribs=0,steps=9,vein=None):
    """A carved leaf on a curved midline. Concave cheeks meet a central ridge."""
    u,v=cos(a),sin(a)
    spine=[]
    for i in range(steps+1):
        t=i/steps
        b=max(0.,sin(pi*t))
        curl=bend*t*t
        sx,sz=x+r*t*u-v*curl,z+r*t*v+u*curl
        normal=norm((-r*v-2*bend*t*u,0,r*u-2*bend*t*v))
        width=w*(.034+b**.71)*(1-.19*abs(sin(t*pi*ribs)))
        row=[]
        for f,level in ((-1,.37),(-.64,.72),(-.26,.53),(0,1),(.26,.53),(.64,.72),(1,.37)):
            q=d+relief*(.039+(.63*b+.39*t)*level)
            row.append(p(sx+f*width*normal[0],q,sz+f*width*normal[2]))
        if i:
            for j in range(6):
                quad(prev[j],row[j],row[j+1],prev[j+1],m)
            for j in (0,-1):
                q0,q1=prev[j],row[j]
                quad(q0,q1,(q1[0],44.1-d+.006,q1[2]),(q0[0],44.1-d+.006,q0[2]),m)
        if i<steps:
            spine.append(row[3])
        prev=row
    if vein:
        tube(spine,min(w*.15,.006),vein,5)


def rosette(x,d,z,r,m,n=8,heart=GOLD):
    for i in range(n):
        a=tau*i/n
        petal(x+.11*r*cos(a),d,z+.11*r*sin(a),a,r*.89,r*2.15/n,
              .07*r,.245*r,m,steps=6)
    bead(x,d+.12*r,z,.231*r,heart,12)


def palmette(x,d,z,a,r,m,m2):
    """Split anthemion on the crown of the arch."""
    for i in range(-4,5):
        h=i/4
        petal(x,d,z,a+.164*i,r*(1-.41*h*h),r*.087,-h*r*.179,
              r*(.21-.11*h*h),m if i%2 else m2,3,10,BRASS if not i else None)
    bead(x,d+.028,z,r*.13,GOLD)


def band(x,z,ri,ro,d,m,n,start=0,end=pi,gap=.001):
    for i in range(n):
        a=start+(end-start)*(i+gap)/n
        b=start+(end-start)*(i+1-gap)/n
        corners=[(x+r*cos(t),z+r*sin(t)) for t,r in ((a,ri),(a,ro),(b,ro),(b,ri))]
        panel_tile(corners,d,.042,m[i%len(m)] if isinstance(m,list) else m)


def archivolt(rng,offset,s,ri,ro,n):
    main=offset==0
    d=.29 if main else .276
    r=(ri+ro)/2
    width=ro-ri
    band(offset,s,ri,ro,d-.026,BLUE,n*4)
    band(offset,s,ri+.052*width,ro-.052*width,d,
         [LAPIS,SMALT,LAPIS,BLUE]*3+[PORPHYRY] if main else [VERDE,BLUE],n*4,gap=.013)
    for f,m,thick in ((-.02,IVORY,.043),(.073,BRASS,.011),(.13,GOLD,.008),
                      (.86,GOLD,.009),(.93,BRASS,.018),(1,TIVOLI,.028)):
        arc(offset,s,ri+f*width,d+.018,thick,m)
    # The keystone is set farther forward than the ordinary blocks.
    for j in range(n):
        a=pi*(j+.5)/n
        x=offset+(ri+.19*width)*cos(a)
        z=s+(ri+.19*width)*sin(a)
        col=tint(IVORY,rng,9)
        palmette(x,d+.012+(.044 if j==n//2 else 0),z,a,width*.61,
                 col,CHALK if j%4 else WARM)
        t=pi*j/n
        if j:
            tube([p(offset+rad*cos(t),d+.007,s+rad*sin(t))
                  for rad in (ri+.085*width,ro-.054*width)],width*.019,BRASS,7)
            bead(offset+r*cos(t),d+.020,s+r*sin(t),width*.059,WARM)
    # Alternating pearl and reel border. A pair of hollow chasing tools
    # cut the vine that runs outside the carved blocks.
    for i in range(n*5):
        a=pi*(i+.5)/(n*5)
        rr=ri+.088*width
        bead(offset+rr*cos(a),d+.030,s+rr*sin(a),width*(.033 if i%2 else .026),
             GOLD if i%2 else WARM,8)
    rr=ro+.096
    band(offset,s,ro+.007,ro+.171,d-.016,[tint(WARM,rng) for i in range(9)],5*n,gap=.042)
    arc(offset,s,ro+.171,d,.023,IVORY)
    for k in (-1,1):
        path=[]
        for j in range(n*18+1):
            t=pi*j/(n*18)
            v=k*cos(t*n*2)
            radius=rr+.043*v
            path.append(p(offset+radius*cos(t),d+.006+.012*k*sin(t*n*2),s+radius*sin(t)))
        tube(path,.011,VERDE if k<0 else BRASS,6)
    for j in range(2*n):
        t=pi*j/(2*n)
        bead(offset+rr*cos(t),d+.004,s+rr*sin(t),.027,CHALK if j%3 else OXIDE,10)


def gate(rng):
    # The original arch and paired bronze doors are retained. The relief is
    # mounted entirely outside the daylight aperture.
    archivolt(rng,0,3.65,1.791,2.222,25)
    for side in (-1,1):
        x=side*1.95
        for off,m in ((-.116,BRASS),(.116,GOLD)):
            cyl(p(x+off,.283,1.09),p(x+off,.283,3.49),.021,m,10)
        strip(x,.261,2.261,.216,.072,2.393,BLUE,.008)
        for i in range(11):
            z=1.188+.218*i
            diamond(x,.310,z,.099,.103,SMALT if i%2 else SEA)
            rosette(x,.319,z,.069,IVORY,7,BRASS)
        # Strap rosettes and vertical running motifs on the two gate leaves.
        for j in range(8):
            x=side*(.2235+j*.193)
            for z in (1.19,1.84,2.82,3.40):
                bead(x,-.307,z,.035,BRASS,10)
                bead(x,-.279,z,.015,GOLD,8)
            for z in (1.508,3.117):
                for sign in (-1,1):
                    bead(x-sign*.020,-.378,z+.112*sign,.025,BRASS)
        for x in (side*.064,side*1.726):
            for j in range(23):
                z=1.16+j*.107
                bead(x,-.294,z,.018,GOLD,8)
        # Cast escutcheon face and a chain of tiny enamels around each pull.
        for i in range(18):
            a=tau*i/18
            bead(side*.39+.141*cos(a),-.273,2.345+.141*sin(a),.018,
                 SEA if i%2 else GOLD)
        torus(p(side*.39,-.233,2.345),.081,.013,BRASS,32,8,FACE)
    # The flattened cusps of the upper grille have a common circular return.
    for i in range(20):
        a=pi*(i+1)/21
        for sign in (-1,1):
            row=[]
            for j in range(27):
                t=j/26
                theta=a+sign*(.056*sin(t*1.66*pi)-.022*sin(t*3.1*pi))
                rad=.952+t*.462
                row.append(p(rad*cos(theta),-.35-.027*sin(t*tau),3.65+rad*sin(theta)))
            tube(row,.012,BRASS,7)
        x,z=1.18*cos(a),3.65+1.18*sin(a)
        petal(x,-.344,z,a,.151,.023,0,.026,GOLD,steps=7)
        petal(x,-.344,z,a+pi,.147,.025,0,.026,BRASS,steps=7)
        bead(x,-.326,z,.029,SEA)
        # A cloisonné centre hung on four spokes in the outer circle.
        x,z=1.584*cos(a),3.65+1.584*sin(a)
        for j in range(4):
            u=a+pi*.5*j
            tip=p(x+.096*cos(u),-.361,z+.096*sin(u))
            cyl(p(x,-.354,z),tip,.009,BRASS,6)
            petal(x,-.354,z,u,.092,.017,.007,.023,GOLD,steps=6)
        bead(x,-.337,z,.041,SMALT)
        torus(p(x,-.337,z),.041,.006,BRASS,14,5,FACE)
    for r in (.429,.952,1.404,1.71):
        arc(0,3.65,r,-.295,.009,GOLD)
    # Small suspended lunulae at the sides of the inscription.
    for side in (-1,1):
        x=1.928*side
        cyl(p(x,.13,6.268),p(x,.403,6.268),.181,VERDE,28)
        torus(p(x,.417,6.268),.164,.013,GOLD,32,6,FACE)
        rosette(x,.411,6.268,.161,IVORY,12,SEA)
    for k in (-1,1):
        for j in range(53):
            bead((j-26)*.064,.451,6.266+.215*k,.012,GOLD,8)


def dolphin(x,d,z,k,sign,material):
    """Swept dolphin with a bent rostrum, raised back fin and split fluke."""
    path=[(.132,.435,.008),(.171,.398,.024),(.212,.32,.034),(.232,.258,.047),
          (.237,.15,.077),(.216,.084,.093),(.164,.008,.113),(.074,-.063,.132),
          (-.052,-.125,.141),(-.154,-.148,.134),(-.215,-.176,.118),
          (-.263,-.231,.082),(-.322,-.261,.048),(-.41,-.285,.035),
          (-.454,-.302,.023),(-.468,-.317,.007)]
    def at(a,b,c=0):
        return p(x+sign*k*a,d+k*c,z+k*b)
    rows=[]
    for i,(a,b,r) in enumerate(path):
        ax,az,_=path[max(i-1,0)]
        bx,bz,_=path[min(i+1,len(path)-1)]
        tx,_,tz=norm((az-bz,0,bx-ax))
        rows.append([at(a+r*tx*cos(u),b+r*tz*cos(u),r*.81*sin(u))
                     for u in (j*pi/14 for j in range(15))])
    shape=[]
    for j in range(1,len(rows)):
        for i in range(14):
            a=(j-1)*15+i
            shape.append((a,a+1,a+16,a+15))
    mesh([v for row in rows for v in row],shape,material,smooth=True)
    pupil=at(-.203,-.196,.094)
    sphere(pupil,(.029*k,.018*k,.029*k),BRASS,14,7)
    sphere(add(pupil,(0,-.013*k,0)),(.017*k,.014*k,.017*k),LAPIS,10,5)
    tube([at(a,b,c) for a,b,c in ((-.305,-.278,.036),(-.364,-.282,.037),
            (-.41,-.292,.035),(-.465,-.314,.011))],.005*k,BRONZE,6)
    for a,b,theta,r,w,bend,depth in ((.14,.42,1.19,.18,.061,-.133,.01),
            (.14,.42,2.77,.172,.051,-.091,.01),(.12,-.088,-.21,.171,.066,.081,.013),
            (-.118,-.132,-1.03,.236,.065,.09,.077)):
        petal(x+sign*k*a,d+depth*k,z+k*b,theta if sign>0 else pi-theta,
              k*r,k*w,k*bend*sign,k*.065,material,3,11,BRASS)
    # A thin gilded line follows the side of the animal.
    tube([at(a,b+.28*r,.797*r) for a,b,r in path[1:-4]],.006*k,BRASS,6)


def nautilus(x,d,z,r,sign,m):
    """Spiraling relief with an alternating trail of pointed leaves."""
    def point(u):
        a=u*2.23*pi
        rad=r*(1-.94*u)
        return (x+sign*rad*sin(a),z-rad*cos(a))
    tube([p(px,d,pz) for px,pz in map(point,(i/60 for i in range(61)))],
         [.041*r*(1-i/96) for i in range(61)],m,7)
    for i in range(19):
        u=(i+.45)/19
        px,pz=point(u)
        a=u*2.23*pi
        theta=a+(.68 if i%2 else -.54)
        size=r*(1-u)**.69
        petal(px,d-.004,pz,theta if sign>0 else pi-theta,size*.23,size*.074,
              -.055*size*sign,.058*size,m,2,7)
    bead(x,d,z,.079*r,GOLD)


def sectile(rng,x,w,height,sign,major):
    """Cut-stone wall inlay with scrolling dolphin frieze and acanthus border."""
    zbase=(6.12-height)
    mid=zbase+height*.5
    strip(x,.079,mid,w,.17,height,BASALT,.018)
    strip(x,.167,mid,w-.073,.079,height-.052,TIVOLI,.013)
    strip(x,.201,mid,w-.167,.048,height-.151,BLUE if major else PORPHYRY)
    for side in (-1,1):
        for f,r,m in ((.5,.015,VERDE),(.46,.018,IVORY),(.39,.012,BRASS)):
            xx=x+side*f*w
            cyl(p(xx,.209,zbase+.013),p(xx,.209,6.107),r,m,10)
        for j in range(95):
            z=zbase+(height-.12)*(j+.5)/95+.06
            xx=x+side*w*.427
            panel_tile([(xx-.023,z-.019),(xx+.020,z-.019),(xx+.020,z+.019),
                        (xx-.023,z+.019)],.235,.036,tint((IVORY,SMALT,SEA,BRASS)[j%4],rng))
    for j in range(4):
        z=zbase+j*height/4+.035
        strip(x,.229,z,w*.76,.019,.052,IVORY)
        strip(x,.241,z,w*.76,.012,.014,GOLD)
        if major:
            r=w*.37
            cx=x
            zc=z+.583
            for i in range(64):
                a=tau*i/64
                px,pz=cx+r*.906*cos(a),zc+r*.906*sin(a)
                bead(px,.246,pz,r*.030,GOLD if i%4==0 else IVORY,8)
            cyl(p(cx,.221,zc),p(cx,.234,zc),r*.849,VERDE if j%2 else PORPHYRY,48)
            torus(p(cx,.244,zc),r*.833,.012,BRASS,64,6,FACE)
            torus(p(cx,.241,zc),r*.993,.017,WARM,64,6,FACE)
            if j in (1,2):
                k=-sign if j==1 else sign
                dolphin(cx,.243,zc-.045,r*1.19,k,CHALK)
                nautilus(cx+.24*r*k,.249,zc-.49*r,.236*r,-k,BRASS)
                nautilus(cx-.34*r*k,.249,zc+.37*r,.209*r,k,BRASS)
            else:
                rosette(cx,.241,zc,r*.76,IVORY,12,SMALT)
                for k in range(12):
                    t=tau*(k+.5)/12
                    bead(cx+.632*r*cos(t),.275,zc+.632*r*sin(t),r*.066,SEA)
            for k in (-1,1):
                for h in (-1,1):
                    px,pz=cx+.9*r*k,zc+.95*r*h
                    angle=atan2(-h,-k)
                    palmette(px,.234,pz,angle,.147,IVORY,BRASS)
        else:
            r=w*.28
            for k in (0,1):
                zc=z+.274+k*.546
                diamond(x,.234,zc,.32*w,.24,BLUE)
                nautilus(x,.243,zc,r,-sign if (k+j)%2 else sign,IVORY)
                for v in (-1,1):
                    x1=x+v*w*.30
                    bead(x1,.248,zc,.016,BRASS)
    for side in (-1,1):
        z=mid+(height*.5-.041)*side
        strip(x,.143,z,w+.095,.271,.071,IVORY,.012)
        strip(x,.141,z+.062*side,w+.119,.297,.039,TIVOLI,.006)


def sprig(rng,root,tip,width,m):
    """Folded leaf, pale lower surface, slight twist and a drooping point."""
    u=sub(tip,root)
    side=mul(norm(cross(u,(.21,rng.uniform(.8,1.2),rng.uniform(-1,1)))),width)
    v=mul(norm(cross(side,u)),width)
    phase=rng.uniform(-1.3,1.3)
    lower=tint(m,rng,8)
    for i in range(7):
        t=i/6
        s=max(0.,sin(pi*t))
        a=phase*(t-.3)
        pos=add(root,add(mul(u,t),mul(v,.71*s+.31*t)))
        off=mul(add(mul(side,cos(a)),mul(v,sin(a))),.037+s**.79)
        row=(add(pos,off),add(pos,mul(v,.32*s)),sub(pos,off))
        if i:
            quad(last[0],last[1],row[1],row[0],m)
            quad(last[1],last[2],row[2],row[1],lower)
        last=row


def wreath(rng,point,n,k=1):
    """Olive and myrtle festoons bound to a cord with tiny clusters of berries."""
    stem=[point(i/n) for i in range(n+1)]
    tube(stem,.017*k,mat('rope','#60432b'),7)
    for i in range(n):
        pos=stem[i]
        u=norm(sub(stem[i+1],pos))
        if i<n/2:
            u=mul(u,-1)
        v,w=basis(u)
        a=i*2.39
        for sign in (-1,1):
            b=a+rng.uniform(-.45,.45)
            outward=mul(add(mul(v,sin(b)),mul(w,cos(b))),sign)
            tip=add(pos,mul(add(mul(u,rng.uniform(.079,.142)),mul(outward,rng.uniform(.076,.124))),k))
            sprig(rng,pos,tip,.036*k,rng.choice(LAUREL))
        if rng.random()<.30:
            for j in range(4):
                t=a+j*1.52
                r=.055 if j else .038
                u1=add(mul(v,r*sin(t)),mul(w,r*cos(t)))
                fruitpos=add(pos,mul(add(u1,mul(u,.014*j)),k))
                sphere(fruitpos,.021*k,rng.choice(FRUIT),7,4)


def garlands(rng,side):
    for i,(start,end,h0,h1,sag) in enumerate(((1.928,4.,6.268,6.21,.72),
                                             (4.,7.92,6.21,6.43,1.035),
                                             (7.92,9.78,6.43,5.91,.774))):
        x=side*end
        cyl(p(x,.078,h1),p(x,.813,h1),.033,BRONZE,10)
        torus(p(x,.818,h1),.101,.022,BRASS,16,6,FACE)
        rosette(x,.82,h1,.099,IVORY,7,BRASS)
        def drape(t):
            y=(.462 if not i else .802)*(1.-t)+.805*t+.23*sin(pi*t)
            z=h0+(h1-h0)*t-sag*4*t*(1-t)
            return p(side*(start+(end-start)*t),y+.025*sin(21*t),z)
        wreath(rng,drape,int((end-start)*41),1.01 if i==0 else 1.18)
        # Each drape supports a fine chain below, terminating in three lunulae.
        chain=[add(drape(i/74),(0,.047,-.238*sin(i*pi/74))) for i in range(75)]
        tube(chain,.009,BRASS,6)
        for j in (20,37,54):
            x,y,z=chain[j]
            d=44.1-y
            torus(p(x,d,z-.058),.052,.008,BRASS,16,6,FACE)
            arc(x,z-.063,.047,d+.013,.018,GOLD,pi,2*pi,14)
            bead(x,d+.013,z-.043,.026,SEA)
            bead(x,d+.013,z-.146,.022,WARM)
        for j in range(2,73,3):
            sphere(chain[j],.014,GOLD,8,4)


def candle(rng,x,d,z,h,r):
    m=tint(CANDLE,rng,14)
    lathe(p(x,d,z),[(r*1.05,0),(r,.02),(r,h-r*.19),(r*.79,h),
                    (r*.58,h-.005),(r*.04,h-.009)],m,16)
    for j in range(5):
        a=rng.uniform(0,tau)
        length=rng.uniform(.10,.63)*h
        stem=[p(x+r*cos(a),d+r*sin(a),z+h-length*i/4-r*.14) for i in range(5)]
        tube(stem,[r*.193,r*.104,r*.084,r*.096,r*.133],m,6)
        sphere(stem[-1],r*.14,m,6,4)
    cyl(p(x,d,z+h-.012),p(x,d,z+h+.023),.0025,SHADOW,6)
    k=rng.uniform(.8,1.26)
    lean=rng.uniform(-.027,.023)
    path=[p(x+lean*f,d,z+h+k*v) for f,v in
          ((0,.009),(0,.019),(.09,.036),(.45,.065),(.7,.083),(1.,.112))]
    tube(path,[.005,.014,.017,.011,.006,.001],FIRE,10)


def lamp(rng,x,d,z,k,tall):
    """Cast tripod. Three recurved stems brace an oil tray for the votives."""
    def radial(r,h,a):
        return p(x+k*r*cos(a),d+k*r*sin(a),z+k*h)
    def turn(arr,m,n=40):
        lathe(p(x,d,z),[(k*r,k*h) for r,h in arr],m,n)
    def rim(r,h,t,m):
        torus(p(x,d,z+k*h),k*r,k*t,m,40,7)
    turn([(.013,-.012),(.181,-.012),(.195,.011),(.19,.035),(.149,.061),
          (.156,.074),(.151,.093),(.132,.102),(.103,.111),(.062,.161),
          (.075,.186),(.071,.207),(.058,.222),(.049,.424),(.063,.469),
          (.091,.496),(.085,.539),(.044,.586),(.046,.863),(.063,.892),
          (.073,.911),(.053,.972),(.053,1.017),(.142,1.08)],
         [BASALT,IVORY,VERDE,BRASS,IVORY,GOLD,IVORY,VERDE,BRONZE,BRASS,
          GOLD,OXIDE,BRASS,BRONZE,BRASS,VERDE,BRASS,BRONZE,BRASS,BRONZE,
          BRASS,BRONZE,BRASS])
    for i in range(12):
        a=tau*i/12
        cyl(radial(.058,.22,a),radial(.05,.428,a),k*.006,BRASS,6)
        path=[radial(.044,.592+.258*j/13,a+j*.062) for j in range(14)]
        tube(path,k*.006,GOLD if i%2 else BRASS,6)
    for i in range(3):
        a=tau*i/3+pi*.5
        for sign in (-1,1):
            path=[radial(r,h,a+sign*da) for r,h,da in
                  ((.118,.095,.23),(.141,.136,.21),(.151,.16,.17),(.167,.18,.13),
                   (.176,.21,.08),(.153,.312,.04),(.135,.38,.01),(.102,.432,0),
                   (.10,.49,0),(.129,.55,0),(.126,.608,.01),(.10,.637,.04),
                   (.06,.68,.10),(.042,.76,.34),(.056,.816,.6),(.094,.89,.76),
                   (.129,.954,.86),(.176,1.024,.94),(.196,1.066,1.05),
                   (.192,1.104,1.05))]
            tube(path,k*.009,BRASS if sign>0 else BRONZE,7)
        for r,h,t,m in ((.176,.208,.023,GOLD),(.124,.55,.019,SEA),(.10,.44,.02,GOLD)):
            sphere(radial(r,h,a),k*t,m,10,6)
        ring_pos=radial(.181,.166,a)
        torus(ring_pos,k*.053,k*.008,BRASS,16,6,(cos(a),-sin(a),0))
    turn([(.049,1.014),(.121,1.038),(.186,1.068),(.192,1.09),
          (.224,1.123),(.24,1.17),(.235,1.184),(.223,1.178),(.197,1.148),
          (.166,1.121),(.012,1.121)],
         [BRONZE,BRASS,BRONZE,OXIDE,BRONZE,BRASS,GOLD,BRASS,BRONZE,OXIDE])
    for h,r,t,m in ((.027,.19,.006,BRASS),(.102,.137,.005,GOLD),
                    (.466,.062,.007,GOLD),(.534,.084,.005,BRASS),(.592,.047,.005,GOLD),
                    (.855,.048,.009,BRASS),(1.088,.19,.009,GOLD),
                    (1.14,.229,.006,GOLD),(1.183,.237,.008,BRASS)):
        rim(r,h,t,m)
    for i in range(27):
        a=tau*i/27
        q=radial(.241,1.163,a)
        sphere(q,.011*k,SEA if i%3 else GOLD,8,4)
        path=[radial(.184+.051*sin(.5*pi*j/7),1.078+.092*j/7,
                     a-.18+.18*j/7) for j in range(8)]
        tube(path,.006*k,BRASS,6)
    candle(rng,x,d,z+k*1.12,k*.279,k*.039)
    n=8 if tall else 5
    for i in range(n):
        a=tau*i/n
        q=radial(.124,1.12,a)
        candle(rng,q[0],44.1-q[1],q[2],k*rng.uniform(.105,.235),k*rng.uniform(.018,.034))
    light(p(x,d+.11*k,z+k*1.397),'#ffb35e',4.4 if tall else 1.54,.18*k)


def spray(rng,x,d,z,k):
    """Foliage and red poppies rising out of a water jar."""
    for i in range(13):
        a=i*2.39
        lean=rng.uniform(.09,.34)*k
        height=(.789-lean/k)*rng.uniform(.68,1.14)*k
        line=[p(x+lean*cos(a)*t**1.5,d+lean*sin(a)*t**1.5,z+height*t-.044*k)
              for t in (j/18 for j in range(19))]
        tube(line,.0038*k,LAUREL[0],5)
        for j in range(5,16):
            u=a+(j%2-.5)*2.9
            dx=rng.uniform(.062,.12)*k
            h=rng.uniform(.041,.114)*k
            pos=line[j]
            tip=add(pos,(dx*cos(u),dx*sin(u),h))
            sprig(rng,pos,tip,.021*k,rng.choice(LAUREL))
        if i%3==0:
            pos=line[-1]
            for j in range(7):
                t=a+j*tau/7
                end=add(pos,(k*.044*cos(t),k*.044*sin(t),.027*k))
                sprig(rng,pos,end,.022*k,rng.choice(FRUIT[:2]))
            sphere(add(pos,(0,0,k*.018)),k*.012,GOLD,8,4)
        else:
            for j in range(3):
                sphere(line[-1-j],k*.011,rng.choice(FRUIT),7,4)


def hydria(rng,x,d,z,k,m,paint,filled=False,roundness=1):
    """Wheel-thrown urn. A painted ivy scroll follows the swell of the belly."""
    profile=[(.087,-.014),(.112,.007),(.111,.032),(.104,.043),
             (.081,.054),(.077,.067),(.091,.081),(.127,.12),(.153,.16),(.177,.214),
             (.189,.263),(.193,.297),(.191,.33),(.184,.365),(.162,.401),
             (.143,.418),(.118,.432),(.091,.444),(.073,.462),(.064,.493),
             (.063,.562),(.071,.578),(.102,.598),(.112,.619),(.11,.633),
             (.092,.64),(.082,.622),(.078,.603),(.054,.572),(.053,.468),
             (.112,.412),(.162,.36),(.173,.297),(.149,.192),(.079,.117),(.001,.117)]
    kr=roundness*k
    col=[paint if i in (0,1,5,8,13,16,19,21,24,25,26) else
         BRASS if i in (2,4,22,23) else COAL if i>26 else m for i in range(len(profile)-1)]
    lathe(p(x,d,z),[(r*kr,h*k) for r,h in profile],col,48)
    def radial(r,h,a):
        return p(x+kr*r*cos(a),d+kr*r*sin(a),z+k*h)
    def belly(h):
        for (r0,h0),(r1,h1) in zip(profile,profile[1:21]):
            if h0<=h<=h1:
                return r0+(r1-r0)*(h-h0)/(h1-h0)
        return .19
    for j in (1,9,10,12,13,14,16,18,21):
        r,h=profile[j]
        torus(p(x,d,z+k*h),kr*r,k*.0032,paint if j%2 else IVORY,32,5)
    offset=rng.uniform(-.45,.45)
    for a in (offset,offset+pi):
        arr=[(.067,.553),(.093,.563),(.113,.604),(.143,.614),(.169,.602),
             (.184,.575),(.186,.544),(.171,.473),(.159,.452),(.156,.429),(.162,.40)]
        for t in (-1,1):
            tube([radial(r,h,a+.046*t) for r,h in arr],.009*k,paint,8)
        sphere(radial(.16,.412,a),.022*k,BRASS,10,5)
    for direction in (-1,1):
        path=[]
        for i in range(180):
            a=tau*i/180
            h=.296+.039*direction*sin(a*9)
            path.append(radial(belly(h)+.001,h,a))
        tube(path,.003*k,paint if direction>0 else IVORY,5,closed=True)
    for i in range(18):
        a=tau*(i+.5)/18
        pos=radial(.193,.294,a)
        sphere(pos,.011*k,paint if i%2 else GOLD,8,4)
        for sign in (-1,1):
            line=[]
            for j in range(10):
                h=.212+.047*j/9
                u=a+.089*sign*sin(pi*j/9)
                line.append(radial(belly(h),h,u))
            tube(line,.003*k,paint,5)
    if filled:
        spray(rng,x,d,z+.641*k,k)


def patera(rng,x,d,z,k):
    """Fluted libation dish of pomegranates with dried calyxes and loose leaves."""
    profile=[(.072,-.015),(.11,.007),(.11,.024),(.066,.031),(.068,.053),
             (.155,.082),(.214,.12),(.233,.161),(.228,.169),(.219,.164),
             (.21,.146),(.151,.097),(.066,.074),(.001,.074)]
    lathe(p(x,d,z),[(r*k,h*k) for r,h in profile],
          [BRONZE,BRASS,OXIDE,BRASS,IVORY,VERDE,BRASS,GOLD,IVORY,BRONZE,
           BRASS,BRONZE,BRONZE],48)
    for i in range(29):
        a=tau*i/29
        path=[p(x+r*k*cos(a),d+r*k*sin(a),z+h*k) for r,h in profile[4:8]]
        tube(path,[.005*k,.008*k,.007*k,.003*k],BRASS,6)
    for j,(n,r,h) in enumerate(((10,.154,.181),(5,.079,.253),(1,0,.314))):
        for i in range(n):
            a=tau*i/n+j*.52
            c=p(x+r*k*cos(a),d+r*k*sin(a),z+k*(h+rng.uniform(-.007,.007)))
            fruit=tint(rng.choice(FRUIT),rng,9)
            sphere(c,(.048*k,.048*k,.043*k),fruit,12,7)
            for q in range(5):
                angle=tau*q/5
                start=add(c,(0,0,.035*k))
                end=add(c,(k*.011*cos(angle),k*.011*sin(angle),.055*k))
                cyl(start,end,.005*k,VARNISH,5,.001*k)
            if j or i%2:
                sprig(rng,add(c,(0,0,.021*k)),
                      add(c,(.111*k*cos(a),-.111*k*sin(a),.061*k)),.023*k,rng.choice(LAUREL))


def offerings(rng):
    for side in (-1,1):
        lamp(rng,side*5.40,1.38,.655,1.475,True)
        lamp(rng,side*1.959,3.40,.837,.594,False)
        # The votives on the two sides were laid at different times.
        k=1 if side>0 else .79
        hydria(rng,side*3.072,2.18,.659,1.32*k,COAL,RED,True)
        hydria(rng,side*2.582,2.496,.659,.84,RED,VARNISH,roundness=1.16)
        patera(rng,side*3.35,2.736,.659,.926)
        hydria(rng,side*4.820,1.76,.659,1.10*k,SEA,IVORY,True,.86)
        hydria(rng,side*6.176,1.96,.659,1.78*k,RED,COAL,True)
        hydria(rng,side*5.553,2.245,.659,1.05,COAL,RED,False,1.13)
        patera(rng,side*6.668,2.575,.659,.86)
        hydria(rng,side*6.998,1.363,.659,.775,VERDE,IVORY)
        if side<0:
            hydria(rng,side*7.883,.956,.659,1.64,VARNISH,WARM,True)
            patera(rng,side*7.44,1.576,.659,1.02)
        else:
            hydria(rng,side*7.947,2.123,.659,.96,RED,COAL)
        for center in (2.766,4.963,5.972):
            for i in range(6):
                a=tau*i/6
                x=side*center+.128*cos(a)
                d=2.758+.118*sin(a)
                candle(rng,x,d,.663,rng.uniform(.061,.176),rng.uniform(.023,.036))


def alcove(x,s,sill,r):
    """Ribbon-fluted colonnettes on the lintels of the two side bays."""
    for sign in (-1,1):
        cx=x+sign*(r+.146)
        h=s-sill-.194
        lathe(p(cx,.235,sill),[(.148,0),(.148,.042),(.135,.059),(.14,.08),
              (.118,.091),(.106,.133),(.107,.162),(.087,.187),(.078,h-.31),
              (.095,h-.28),(.10,h-.26),(.084,h-.24),(.088,h-.211),
              (.133,h-.105),(.155,h-.077),(.15,h-.038),(.146,h)],
              [BASALT,IVORY,BRASS,IVORY,VERDE,IVORY,BRASS,PORPHYRY,BRASS,
               IVORY,VERDE,BRASS,IVORY,TIVOLI,BRASS,IVORY],32)
        strip(cx,.231,sill+h,.372,.344,.056,TIVOLI,.008)
        for j in range(12):
            a=tau*j/12
            path=[]
            for i in range(47):
                t=i/46
                u=a+t*pi*sign*1.72
                rad=.086-.008*t
                path.append(p(cx+rad*cos(u),.235+rad*sin(u),sill+.174+(h-.48)*t))
            tube(path,.0065,BRASS if j%3 else GOLD,6)
            path=[p(cx+rr*cos(a),.235+rr*sin(a),sill+h-zz) for rr,zz in
                  ((.08,.24),(.108,.17),(.137,.133),(.16,.109),(.176,.13))]
            tube(path,[.01,.021,.028,.016,.009],IVORY,7)
            sphere(path[-1],.012,BRASS,8,4)
        for dh,rad in ((.046,.145),(.138,.11),(.181,.089),(h-.268,.098),(h-.082,.153)):
            torus(p(cx,.235,sill+dh),rad,.007,BRASS,28,6)
    if x<0:
        # Small lattice of paired scrolls filling the clerestory of the grate.
        for i in range(-6,6):
            xx=x+(i+.5)*.203
            for sign in (-1,1):
                path=[]
                for j in range(41):
                    a=j/40*2.7*pi
                    rr=.099*(1-.88*j/40)
                    path.append(p(xx+rr*cos(a)*sign,-.151,2.984+sign*(.134+1.4*rr*sin(a))))
                tube([p(xx,-.162,2.984-.15*sign),*path],.0125,BRASS,7)
                sphere(path[-1],.021,GOLD,8,4)
            for z in (1.14,2.67):
                bead(xx-.1015,-.137,z,.029,BRASS)
        for i in range(8):
            a=pi*(i+.5)/8
            x1,z1=x+.676*cos(a),s+.676*sin(a)
            palmette(x1,-.13,z1,a,.396,BRASS,BRONZE)
    else:
        for i in range(13):
            a=pi*(i+.5)/13
            rosette(x+.909*cos(a),-.199,s+.909*sin(a),.065,BRASS,7,SEA)


def steps(rng,side):
    x=side*1.959
    # Lower stair terminals, each with a mineral-stained stone cap and
    # a pair of pierced metal cheek-pieces.
    for i in range(3):
        d=3.40+i*.606
        z=.84-i*.152
        strip(x,d,z+.007,.298,.606,.037,VERDE,.008)
        strip(x,d,z+.033,.28,.572,.026,IVORY,.006)
        strip(x,d+.301,z-.068,.215,.014,.128,BLUE)
        rosette(x,d+.318,z-.068,.061,BRASS,8,WARM)
        if i:
            lathe(p(x,d,z),[(.112,.044),(.124,.058),(.115,.069),(.088,.076),
                            (.08,.101),(.063,.143),(.071,.175),(.056,.196),
                            (.044,.253),(.062,.269),(.051,.28),(.031,.307)],
                  [BRONZE,BRASS,BRONZE,OXIDE,BRASS,BRONZE,GOLD,BRONZE,
                   BRASS,BRONZE,GOLD],32)
            sphere(p(x,d,z+.332),(.073,.073,.085),BRONZE,16,8)
            for j in range(10):
                a=tau*j/10
                path=[p(x+r*cos(a),d+r*sin(a),z+h) for r,h in
                      ((.04,.264),(.073,.306),(.079,.347),(.069,.377),(.014,.417))]
                tube(path,.006,GOLD,6)
            torus(p(x,d,z+.332),.077,.009,BRASS,24,7)
            sphere(p(x,d,z+.431),.024,GOLD,10,5)
    for i in range(2):
        def cord(t):
            d=3.4+.606*(i+t)
            h=1.156-.152*(i+t)-.132*sin(t*pi)
            return p(x+.01*sin(pi*t),d,h)
        wreath(rng,cord,42,.61)
        path=[add(cord(j/24),(0,0,.033)) for j in range(25)]
        tube(path,.012,BRASS,7)
    # Quay frieze. Each medallion has a fine red or blue enamel field.
    for j in range(13):
        px=side*(2.344+j*.517)
        z=.563+rng.uniform(-.005,.005)
        strip(px,3.094,z,.511,.043,.144,tint(BASALT,rng),.006)
        for k in (-1,1):
            strip(px,3.118,z+k*.076,.514,.025,.02,tint(IVORY,rng),.003)
        for i in range(2):
            xx=px+(2*i-1)*.128
            field=PORPHYRY if (i+j)%3==1 else VERDE
            diamond(xx,3.122,z,.117,.068,tint(field,rng))
            rosette(xx,3.135,z,.055,IVORY,7,BRASS)
            for u in (-1,1):
                bead(xx+.084*u,3.131,z,.013,BRASS,7)
        for i in range(11):
            a=side*(i-5)
            xx=px+a*.046
            for k in (-1,1):
                z1=z-.15+.021*k
                if rng.random()>.06:
                    strip(xx,3.052,z1,.043,.019,.04,
                          tint((TIVOLI,BLUE,SMALT,VERDE,BRASS)[(i+j+2*k)%5],rng),.002)
    for xx in (2.408,4.987,7.573):
        xx*=side
        strip(xx,3.069,.25,.175,.132,.187,BRONZE,.011)
        cyl(p(xx,3.066,.262),p(xx,3.204,.262),.038,BRASS,12)
        torus(p(xx,3.154,.18),.109,.021,OXIDE,26,8,FACE)
        for u in (-1,1):
            for v in (-1,1):
                bead(xx+u*.066,3.137,.25+v*.061,.015,BRASS,8)


def risers(rng):
    for i in range(5):
        d=3.434+i*.303
        z=.605-.152*i
        strip(0,d,z,3.639,.019,.083,BASALT)
        for s in (-1,1):
            strip(0,d+.014,z+.038*s,3.646,.018,.012,BRASS,.002)
        for j in range(91):
            x=(j-45)*.0398
            for k in (-1,1):
                if rng.random()<.021*(1+i): continue
                sign=(-1)**j
                zc=z+.017*k
                slope=.008*sign
                panel_tile([(x-.019,zc-.012+slope),(x+.019,zc-.012-slope),
                            (x+.019,zc+.012-slope),(x-.019,zc+.012+slope)],
                           d+rng.uniform(.012,.017),.012,
                           tint((IVORY,BLUE,SEA,IVORY,VERDE,BRASS)[(j+i+k)%6],rng))
        for j in range(-9,10):
            x=j*.194
            diamond(x,d+.021,z,.036,.034,BLUE)
            bead(x,d+.032,z,.016,BRASS if j%2 else IVORY,9)
    for i in range(3):
        d=1.4165-.35*i
        z=.706+.13*i
        strip(0,d,z,4.166,.021,.063,VERDE)
        for j in range(51):
            x=(j-25)*.081
            diamond(x,d+.021,z,.036,.026,tint(IVORY if j%2 else BRASS,rng))
        for s in (-1,1):
            strip(0,d+.024,z+.031*s,4.158,.019,.009,BRASS,.002)


def build():
    rng=Random(23174)
    gate(rng)
    for side in (-1,1):
        sectile(rng,side*3.165,.61,4.96,side,False)
        sectile(rng,side*5.45,1.30,4.96,side,True)
        garlands(rng,side)
        steps(rng,side)
    archivolt(rng,-8,3.29,1.353,1.651,17)
    archivolt(rng,8,3.11,1.025,1.32,17)
    alcove(-8,3.29,.72,1.36)
    alcove(8,3.11,1.32,1.03)
    risers(rng)
    offerings(rng)

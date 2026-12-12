"""A surveyor's sandolo. The seat cover, measuring gear and fittings share
the vessel frame used for the animated hull. All dimensions in metres."""
from random import Random

from world.geo import *
from world.skiff import station, samples, oak, walnut, brass, gilt, copper, cord, iron, leather

Z = (0, 0, 1)
ivory = mat('ceramic', '#f4d699')
lapis = mat('ceramic', '#183e62')
turquoise = mat('ceramic', '#38877c')
garnet = mat('ceramic', '#882c24')
verdigris = mat('bronze', '#406f65')
dark = mat('bronze', '#374447')
briar = mat('wood', '#733724')
pitch = mat('plain', '#211918')
papyrus = mat('cloth', '#ecca91')
redink = mat('plain', '#992e22')
flax = mat('rope', '#e1c59c')
blue = mat('cloth', '#164467')
aqua = mat('cloth', '#237677')
night = mat('cloth', '#182f43')
wine = mat('cloth', '#902539')
dye = mat('cloth', '#bd4527')
thread = mat('cloth', '#f1b85a')
cream = mat('cloth', '#ffedbc')
lapis_thread = mat('cloth','#193654')
blue_yarn = mat('rope', '#276571')
red_yarn = mat('rope', '#b3412b')
silk = mat('rope', '#faca73')


def cloth_pos(u, v, h=0.):
    """Across the warp, up the valance, over the rail, down to the basket.

    The seven broad folds relax where the warp bears on the rounded rail.
    A slight draw on the weft scallops the two selvedges.
    """
    pressure = max(0., 1 - abs(v-.57)*5)
    tension = (1-pressure)**2
    s = -.323 + .432*u
    s += tension*(.0024*sin(12*u+2*v)+.0023*cos(32*u-3*v))
    x, y, z = station(s, 1)
    f = 41.53*u+.5*cos(u*9) + .98*sin(v*4+u*5) + .32*sin(u*8+v)
    fold = sin(f)*.017+.0054*sin(2*f+.3)+.0023*sin(92*u+v*5)
    wrinkle = .00094*sin(156*u+10*v) + .0007*cos(190*u-6*v)
    edge = .013*sin(u*9+1)+.004*sin(f-.28)+.003*cos(104*u)+.014*(u-.5)
    radius = .100 + (tension*.71+.29)*fold + wrinkle
    if v < .38:
        depth = (.211-edge)*(1-v/.38)
        dx = radius+h - .058*depth - .148*depth*depth
        dz = -depth
    elif v <= .76:
        a = pi*(v-.38)/.38
        dx = (radius+h)*cos(a)
        dz = (.077+h+tension*fold*.55+.002*sin(f)+wrinkle)*sin(a)
    else:
        depth = (.151+.61*edge)*(v-.76)/.24
        dx = -radius-h-.18*depth
        dz = -depth
    return (x-.012+dx, y+.005*sin(14*u+1.5*v), z-.013+dz)


def weave(u, v):
    """A woven star ground with a stepped lozenge band and two guard stripes."""
    e = min(u, 1-u, v*.85, (1-v)*.85)
    if e < .008: return cream
    if e < .015: return wine
    if e < .023: return thread
    if e < .028: return night
    if e < .065:
        a = u*16 if min(u,1-u)>min(v,1-v)*.85 else v*14
        r = abs(a%1-.5)+abs(e-.046)*23
        if r < .19: return cream
        if r < .31: return blue
        if r < .4: return thread
        return wine
    if e < .07: return cream
    if e < .078: return blue
    if e < .086: return thread
    # Three large octagrams, with complementary pomegranate lozenges at
    # their joins. Use the same tile width for the repeat over the rail.
    x = abs(((u-.086)/.828*3)%1-.5)*2
    y = abs(((v-.101)/.322)%1-.5)*2
    a,b = max(x,y),min(x,y)
    diamond = x+y
    star = min(a,diamond*.70710678)
    if star < .125: return cream
    if diamond < .31: return lapis_thread
    if a < .29 and b < .14: return dye
    if star < .29: return thread
    if star < .38: return wine
    if star < .44: return cream
    if star < .49: return aqua
    if diamond < .86: return dye if a < .68 else thread
    if .893 < diamond < .969: return thread
    if 1.073 < diamond < 1.136: return aqua
    if star < .61 and a < .75: return night
    if abs(b-.51)+abs(a-.78) < .084: return cream
    if diamond > 1.816: return cream
    if diamond > 1.595: return wine
    if diamond > 1.523: return thread
    return blue


def tapestry(rng):
    # Each small quadrilateral is one change of yarn in the pattern. A
    # staggered relief catches the light on alternate rows of the weave.
    nx, ny = 360, 232
    yarns = [wine,dye,thread,cream,night,blue,aqua,lapis_thread]
    colors = {m:[mat('cloth', [c*k for c in m[1:]]) for k in (.86,.95,1.,1.055)] for m in yarns}
    warp = [rng.uniform(-1,1) for i in range(nx)]
    points, faces, pigments = [],[],[]
    for j in range(ny+1):
        v=j/ny
        band=rng.uniform(-.72,.72)
        for i in range(nx+1):
            u=i/nx
            height=.00033*(1 if (i+j)%2 else -1)+.0001*sin(i*1.83)
            points.append(cloth_pos(u,v,height))
            if i==0 or j==0: continue
            c=len(points)-1
            faces.append((c-nx-2,c-nx-1,c,c-1))
            detail=weave((i-.5)/nx,(j-.5)/ny)
            abrash=warp[i-1]+band+.38*sin(23*v)+rng.uniform(-.63,.63)
            pigments.append(colors[detail][min(3,max(0,int(2.16+abrash)))])
    mesh(points,faces,pigments,smooth=True)
    for edge in (0.,1.):
        for d,r,m in [(0,.0027,red_yarn),(.008,.0016,flax),(.025,.0012,silk),(.078,.0015,silk)]:
            k=abs(edge-d)
            tube([cloth_pos(k,v,.00045) for v in samples(0,1,118)],r,m,6)
            tube([cloth_pos(u,k,.00045) for u in samples(0,1,194)],r,m,6)

    # Laid couched cords follow the lozenges over the real folds.
    for block in range(3):
        for row in range(2):
            def place(x,y,z):
                return cloth_pos(.086+.276*(block+.5+.5*x),.101+.322*(row+.5+.5*y),z)
            for radius,r,m in [(.985,.0015,silk),(.875,.0013,red_yarn)]:
                for k in range(4):
                    a=tau*k/4
                    tube([place(radius*(cos(a)*(1-t)-sin(a)*t),
                                radius*(sin(a)*(1-t)+cos(a)*t),.0014)
                          for t in samples(0,1,38)],r,m,6)
            for k in range(8):
                a=tau*k/8
                radius=.59 if k%2==0 else .60
                tube([place(cos(a+b)*rho,sin(a+b)*rho,.001)
                      for b,rho in [(-pi/8,.447),(-.19,.505),(0,radius),(.19,.505),(pi/8,.447)]],
                     .0019,flax,7)
            sphere(place(0,0,.001),.006,brass,12,7)

    # Cut warp ends divide into small pairs, tied with contrasting yarn.
    for i in range(66):
        u=(i+.5)/66
        m=flax if i%6 not in (2,3) else blue_yarn if i%3 else red_yarn
        p=cloth_pos(u,0)
        q=add(p,(rng.uniform(-.004,.003),rng.uniform(-.002,.002),-.014))
        for sign in (-1,1):
            root=cloth_pos(u+sign*.006,.006)
            tube([root,add(root,(0,0,-.004)),q],.0024,m,6)
        sphere(q,(.0044,.0048,.0055),m,10,5)
        torus(q,.0042,.0014,silk,11,5)
        side=rng.uniform(-.011,.011)
        drop=rng.uniform(.026,.052)
        for j in range(8):
            a=tau*j/8
            dz=drop*rng.uniform(.75,1.14)
            end=[]
            for t in samples(0.,1.,6):
                r=.0027+.0049*t
                end.append(add(q,(r*cos(a+.83*t)-.003*t*t,
                                  r*sin(a+.83*t)+side*t+.0013*sin(j+5*t),-t*dz)))
            tube(end,[.0015,.00134,.00127,.00123,.00115,.001,.00058],m,5)


def dioptra():
    """Open sighting circle, rotating rule and pendulum on a turned stand."""
    origin=(-.137,-.252,.718)
    n=norm((.733,.67,.151))
    e=norm(cross(Z,n))
    up=cross(n,e)

    def xy(x,y,z=0):
        return add(origin,add(add(mul(e,x),mul(up,y)),mul(n,z)))

    def radial(a,r,d=0):
        return xy(r*cos(a), r*sin(a), d)

    def annulus(r1,r2,z0,z1,m,segments=112):
        for i in range(segments):
            a,b=tau*i/segments,tau*(i+1)/segments
            for face in [[(r1,z0),(r2,z0)],[(r2,z0),(r2,z1)],
                         [(r2,z1),(r1,z1)],[(r1,z1),(r1,z0)]]:
                (p,q),(r,s)=face
                quad(radial(a,p,q),radial(b,p,q),radial(b,r,s),radial(a,r,s),m)

    anchor=(origin[0],origin[1],0)
    # A mortised heel and four adjustable feet keep the plate upright.
    box(add(anchor,(0,0,-.045)),(.206,.394,.053),walnut,bevel=.009)
    box(add(anchor,(0,0,-.012)),(.197,.369,.015),brass,bevel=.003)
    for dx in (-.078,.078):
        for dy in (-.166,.166):
            p=add(anchor,(dx,dy,-.004))
            cyl(p,add(p,(0,0,.022)),.013,iron,18)
            torus(add(p,(0,0,.014)),.014,.003,gilt,20,7)
            box(add(p,(0,0,.022)),(.022,.002,.001),pitch,.47)
    profile=[(.093,-.012),(.093,.016),(.081,.022),(.071,.044),(.057,.048),
             (.061,.068),(.050,.08),(.043,.085),(.037,.133),(.031,.305),
             (.044,.318),(.044,.336),(.032,.341),(.026,.381),(.026,.436),
             (.042,.455),(.046,.472),(.036,.488),(.024,.493),(.017,.512)]
    lathe(anchor,profile,[brass,verdigris,walnut,brass,briar,copper,brass,oak,briar,
                          copper,brass,walnut,verdigris,briar,brass,copper,gilt,brass,brass],40)
    for h,r in [(.034,.079),(.102,.042),(.14,.036),(.287,.032),
                (.354,.031),(.411,.026),(.447,.038),(.478,.044)]:
        torus(add(anchor,(0,0,h)),r,.0034,brass,42,8)

    # Hinged brass fork braced from the foot to two trunnions.
    for sign in (-1,1):
        a,b,c,d=[xy(sign*x,y,z) for x,y,z in
                 [(0,-.36,-.056),(.151,-.326,-.053),(.253,-.163,-.04),(.242,0,-.037)]]
        curve=[add(add(mul(a,(1-t)**3),mul(b,3*t*(1-t)**2)),
                   add(mul(c,3*t*t*(1-t)),mul(d,t**3))) for t in samples(0,1,36)]
        tube(curve,[.015-.009*sin(pi*t) for t in samples(0,1,36)],brass,12)
        for k in (-1,1):
            tube([add(p,mul(n,.008*k)) for p in curve],.0022,verdigris,7)
        cyl(xy(.209*sign,0,-.026),xy(.253*sign,0,-.026),.019,brass,28)
        cyl(xy(.244*sign,0,-.05),xy(.244*sign,0,.002),.0165,dark,28)
        torus(xy(.244*sign,0,.001),.0145,.003,gilt,26,8,n)
        sphere(xy(.244*sign,0,0),.0105,turquoise,18,8)

    annulus(.184,.226,-.012,.011,brass)
    annulus(.187,.222,.0111,.0129,lapis)
    annulus(.189,.221,-.014,-.0122,verdigris)
    for r,w,m,h in [(.225,.0045,gilt,.01),(.220,.0023,copper,.013),
                    (.213,.0012,ivory,.013),(.193,.0012,ivory,.013),
                    (.185,.004,brass,.012),(.168,.0058,gilt,.003),
                    (.13,.004,brass,.001),(.106,.0028,gilt,-.001),
                    (.052,.007,brass,.004)]:
        torus(xy(0,0,h),r,w,m,116,8,n)
    # Graduations and chased rivets alternate around both faces of the rim.
    for i in range(180):
        a=tau*i/180
        delta=.017 if i%15==0 else .012 if i%5==0 else .0067
        r=.00162 if i%5==0 else .00093
        cyl(radial(a,.219-delta,.0135),radial(a,.219,.0135),r,
            gilt if i%5==0 else ivory,7)
        if i%3==0:
            cyl(radial(a,.203,-.014),radial(a,.218,-.014),.0015,brass,7)
        if i%5==0:
            cyl(radial(a,.166,-.002),radial(a,.186,-.002),.0042,copper,9)
            sphere(radial(a,.168,.0064),.0045,ivory,10,5)
        if i%15==0:
            c=radial(a,.198,.013)
            torus(c,.0068,.0016,gilt,16,6,n)
            sphere(c,.0057,garnet if i%45==0 else turquoise,14,7)
    for i in range(12):
        a=tau*i/12
        # Chased lancets curve from the hub into the open work of the rete.
        for sign in (-1,1):
            points=[radial(a+sign*(.134*sin(pi*t)+.024*t),.05+.118*t,.002+.002*sin(t*pi))
                    for t in samples(0,1,20)]
            radii=[.005-.0029*sin(pi*t) for t in samples(0,1,20)]
            tube(points,radii,brass,8)
            tube([add(p,mul(n,.0031)) for p in points],.0011,gilt,6)
        c=radial(a,.13,.001)
        torus(c,.0095,.0029,brass,22,6,n)
        sphere(add(c,mul(n,.004)),.0069,ivory if i%2 else turquoise,16,6)
        if i%3==0:
            tube([radial(a,r,-.004) for r in (.018,.053,.164,.191)],.0052,dark,12)
        # Pearl-shaped inlays on the chamfer above the scale.
        for t in samples(0,1,6)[:-1]:
            b=a+t*pi/6
            sphere(radial(b,.224,.014),.0025,ivory,9,5)

    # Compass rose, centre bosses, locking collar and projecting sight bar.
    cyl(xy(0,0,-.015),xy(0,0,.011),.055,lapis,56)
    cyl(xy(0,0,-.018),xy(0,0,-.014),.044,copper,40)
    for i in range(16):
        a=tau*i/16
        for sign in (-1,1):
            tri(xy(0,0,.024),radial(a,.048 if i%2==0 else .035,.012),
                radial(a+sign*pi/16,.019,.013),gilt if sign==1 else ivory)
    axis=.436
    def bar(x,y,z):
        return xy(cos(axis)*x-sin(axis)*y,sin(axis)*x+cos(axis)*y,z)
    for sign in (-1,1):
        tube([bar(sign*x,0,.029) for x in (.008,.033,.128,.203,.222)],
             [.011,.0081,.0068,.0099,.003],brass,12)
        tube([bar(sign*x,0,.037) for x in (.026,.204)],.0019,ivory,7)
        # Two raised backsights with small circular apertures.
        for y in (-.006,.006):
            cyl(bar(.19*sign,y,.028),bar(.19*sign,y,.051),.003,brass,10)
        torus(bar(.19*sign,0,.054),.0072,.0033,gilt,20,8,
              norm(sub(bar(1,0,0),origin)))
    for a,b,r,col in ((.013,.036,.018,brass),(.036,.044,.023,copper),
                      (.044,.052,.016,gilt),(.052,.057,.014,lapis)):
        cyl(xy(0,0,a),xy(0,0,b),r,col,36)
    sphere(xy(0,0,.057),.008,ivory,20,8)
    torus(radial(pi/2,.247,0),.021,.0046,brass,36,9,n)
    cyl(radial(pi/2,.224,0),radial(pi/2,.238,0),.009,gilt,20)
    # Plumb bob hangs just clear of the lower limb.
    p=xy(.219,0,.015)
    tube([p,add(p,(.004,.003,-.222))],.00155,flax,7)
    lathe(add(p,(.004,.003,-.232)),[(.001,-.034),(.014,-.009),(.014,.001),
           (.009,.007),(.005,.011),(.005,.019),(.001,.019)],
          [brass,gilt,brass,brass,copper,gilt],26)
    for z in (-.009,.004):
        torus(add(p,(.004,.003,z-.232)),.014 if z<0 else .012,.002,gilt,18,7)


def charts(rng):
    """A capsa of vellum soundings with oiled straps and wax seals."""
    center=(.172,-1.168,0)
    def radial(a,r,h):
        return add(center,(r*cos(a),r*sin(a),h))

    lathe(center,[(.001,-.054),(.185,-.054),(.19,-.036),(.19,.035),
                  (.188,.043),(.188,.38),(.191,.388),(.191,.457),
                  (.195,.46),(.195,.489),(.191,.493),(.18,.493),
                  (.178,.487),(.178,-.036),(.001,-.036)],
          [oak,brass,briar,copper,leather,brass,briar,copper,verdigris,gilt,
           brass,brass,walnut,walnut],60)
    for h in (.101,.303,.404):
        lathe(center,[(.187,h-.024),(.195,h-.02),(.195,h+.02),(.187,h+.024)],
              [copper,lapis,copper],64)
        for k in (-1,1):
            torus(add(center,(0,0,h+k*.019)),.195,.0034,brass,64,7)
        for i in range(32):
            a=tau*i/32
            sphere(radial(a,.196,h),.0056,brass,9,5)
            for k in (-1,1):
                tube([radial(a+.014,.195,h+.002*k),
                      radial(a+pi/32,.196,h+.015*k),
                      radial(a+pi/16-.014,.195,h+.002*k)],.0024,gilt,6)
    for i in range(48):
        a=tau*i/48
        p=radial(a,.195,.474)
        sphere(p,.0069,brass if i%4 else ivory,12,6)
    # Strap rides over the exterior in a catenary. The edge stitching
    # follows the embossed leather under both of the brass buckles.
    for a in (1.71,-.424):
        p=radial(a,.205,.415)
        normal=(cos(a),sin(a),0)
        torus(p,.031,.006,brass,32,8,normal)
        cyl(radial(a,.191,.442),radial(a,.21,.442),.012,iron,14)
        sphere(radial(a,.212,.442),.009,gilt,12,6)

    def sling(t,d=0,r=0):
        a=-.424+2.134*t
        return radial(a,.205+.014*sin(t*pi)+r,.393-.187*sin(t*pi)+d)
    tvals=samples(0,1,77)
    for a,b in zip(tvals,tvals[1:]):
        quad(sling(a,-.021),sling(b,-.021),sling(b,.021),sling(a,.021),briar)
        for k in (-1,1):
            tube([sling(q,.02*k) for q in (a,b)],.0037,leather,7,caps=False)
            tube([sling(a,.014*k,.001),sling(.34*a+.66*b,.014*k,.001)],.0013,cord,6)
    # Make the exposed turns from continuous curled sheets. The first
    # turns are deeper in the roll and catch less of the sky at the edge.
    pale=mat('cloth','#f5d69c')
    grey=mat('cloth','#c19b6e')
    parchment=mat('cloth','#fff0bc')
    for i,top in enumerate((.758,.624,.719,.681,.792,.665,.575)):
        phi=tau*(i-1)/6+.194
        x,y,_=center if not i else radial(phi,.111,0)
        angle=rng.uniform(-.35,1.67)
        R=rng.uniform(.044,.049)
        tilt=(rng.uniform(-.012,.013),rng.uniform(-.01,.012))
        turns=rng.uniform(3.84,5.63)
        stock=rng.choice([pale,papyrus,parchment])
        ink=redink if i%2 else blue
        def page(t,d=0,dr=0):
            a=angle+t*tau*turns
            r=R+t*(R-.012)+dr
            h=top-.004*t+.0013*cos(a*3.1)+.0009*sin(a*7)-d
            return (x+cos(a)*r+tilt[0]*(h-.49)*2,
                    y+sin(a)*r+tilt[1]*(h-.49)*2,h)
        # Culled hidden bottoms stop a little below the lip.
        cyl((x,y,.04),(x,y,.445),R-.002,stock,28)
        start=-1/turns
        for a,b,steps in [(-1,start,130),(start,0,66)]:
            vals=samples(a,b,steps)
            tube([page(t) for t in vals],.00113,stock if a==start else grey,6)
            for p,q in zip(vals,vals[1:]):
                quad(page(p),page(q),page(q,top-.434),page(p,top-.434),
                     stock if a==start else grey)
        for h,w,m in ((.009,.0015,ink),(.017,.0026,ink),(.032,.0012,ink),(.036,.0011,ink)):
            tube([page(t,h) for t in samples(start,.0,48)],w,m,6)
        for k in range(30):
            t=-(k+.5)/30/turns
            cyl(page(t,.019,.0003),page(t,.026 if k%3 else .03,.0003),.0014,ink,6)
        tube([page(0,d) for d in samples(0,top-.434,9)],.0012,stock,6)
        # Ties, loose tails and stamped seals.
        h=top-.072
        def tie(a,r,d=0):
            return (x+cos(a)*r+tilt[0]*(h-.49)*2,
                    y+sin(a)*r+tilt[1]*(h-.49)*2,h+d)
        for k in range(3):
            tube([tie(a,R-.0015,(k-1)*.004+.002*sin(a+.7*k))
                  for a in samples(0,tau,43)],.0025,red_yarn if i%2 else cord,7,True)
        a=.57 if not i else phi
        axis=(cos(a),sin(a),0)
        for k in (-1,1):
            tube([tie(a+k*t*.204,R+.003*sin(t*pi),-.047*t)
                  for t in samples(0,1,8)],.00193,red_yarn,6)
        cyl(tie(a,R-.003),tie(a,R+.004),.015,garnet,24)
        torus(tie(a,R+.004),.012,.0017,redink,22,6,axis)
        sphere(tie(a,R+.004),.0045,brass,10,5)


def bow_eyes():
    """Twin enamel ophthalmi sunk into chased metal at the bows."""
    for side in (-1,1):
        def p(x,y,d=0):
            # The bow rakes forward as it rises; compensate on the pupil
            # and lids so the iris stays approximately round.
            return station(.834+.081*x-.005*y,.677+.095*y-.018*x,side,.019+d)
        def lid(t,b,d=.001):
            return p(t,b*(1-t*t)*(.918+.075*t),d)
        for k in (-1,1):
            ts=samples(-1,1,88)
            for y0,y1,d,m in ((0.,1.,.005,ivory),(1.,1.26,.002,lapis),
                               (1.26,1.43,0,verdigris)):
                for j,(a,b) in enumerate(zip(ts,ts[1:])):
                    pts=[lid(a,k*y0,d),lid(b,k*y0,d),lid(b,k*y1,d),lid(a,k*y1,d)]
                    if j==0:
                        tri(*pts[:3],m)
                    elif j==len(ts)-2:
                        tri(pts[0],pts[1],pts[3],m)
                    else:
                        quad(*pts,m)
            for b,d,r,m in ((1.43,0,.005,gilt),(1.24,.006,.003,copper),
                            (1.,.009,.006,brass),(.934,.009,.0023,dark)):
                tube([lid(t,k*b,d) for t in ts],r,m,8)
            for a,b in zip(ts,ts[1:]):
                quad(lid(a,k*1.43,0),lid(b,k*1.43,0),lid(b,k*1.55,-.02),
                     lid(a,k*1.55,-.02),copper)
            for i,t in enumerate(samples(-.714,.714,18)):
                sphere(lid(t,1.137*k,.005),.0035,gilt if i%3 else turquoise,10,5)
        for k in (-1,1):
            sphere(p(k,0,.006),.012,brass,18,8)
            sphere(p(k,0,.014),.008,lapis,15,7)
        def polar(a,r,d):
            return p(.065+.34*r*cos(a),.92*r*sin(a),d)
        bands=[(1,.009),(.932,.014),(.79,.019),(.575,.026),
               (.478,.027),(.41,.028),(.25,.032),(.079,.034)]
        pigments=[brass,lapis,turquoise,ivory,brass,lapis,pitch]
        angles=samples(0,tau,92)
        for ((r0,d0),(r1,d1)),m in zip(zip(bands,bands[1:]),pigments):
            for i,(a,b) in enumerate(zip(angles,angles[1:])):
                glaze=verdigris if m==turquoise and i%2 else m
                quad(polar(a,r0,d0),polar(b,r0,d0),polar(b,r1,d1),polar(a,r1,d1),glaze)
        for a,b in zip(angles,angles[1:]):
            tri(polar(a,.079,.034),polar(b,.079,.034),polar(0,0,.034),pitch)
        for r,d,w,m in [(1,.009,.0047,brass),(.911,.013,.0025,gilt),
                        (.793,.019,.002,brass),(.51,.027,.0032,gilt)]:
            tube([polar(a,r,d) for a in angles],w,m,8,True)
        sphere(polar(1.09,.311,.033),.0072,ivory,16,8)
        # A long curling kohl line and blue tear below each eye.
        for k,m in [(0,brass),(1,verdigris),(-1,copper)]:
            tube([p(-.542-.753*t,.19*k*sin(pi*t)-.853-1.024*sin(pi*t*.8),.002)
                  for t in samples(0,1,60)],
                 [.0038+.004*sin(pi*t) for t in samples(0,1,60)],m,8)
        for k in (-1,1):
            tube([p(.241*t+k*.164*sin(pi*t),-1.345-.963*t,.005)
                  for t in samples(0,1,32)],.0046,gilt,8)
        for i in range(26):
            t=(i+.5)/26
            tube([p(.241*t+k*.164*sin(pi*t),-1.345-.963*t,.004)
                  for k in (-1,1)],.0021,turquoise,6)

        # A fan of fluted lotus petals closes the gap between each
        # almond-shaped bezel and the copper stem band.
        for j in range(-2,3):
            def petal(t,q=0,d=0):
                length=.067-.0021*j*j
                s=.915+length*t
                h=.66+.055*j*t+.041*t+.011*j*sin(t*pi)
                h+=q*(.00085+.021*sin(t*pi)**.77)
                return station(s,h,side,.021+d+.008*sin(pi*t)*(1-abs(q)))
            vals=samples(0,1,44)
            for sign in (-1,1):
                m=brass if sign==1 else (copper if j%2 else verdigris)
                for a,b in zip(vals,vals[1:]):
                    quad(petal(a),petal(b),petal(b,sign),petal(a,sign),m)
                    quad(petal(a,sign),petal(b,sign),petal(b,sign,-.023),
                         petal(a,sign,-.023),dark)
                tube([petal(t,sign) for t in vals],.0024,brass,7)
            tube([petal(t) for t in vals],.0023,gilt,7)
            sphere(petal(1),.0058,brass,12,6)
            if j%2==0:
                for t in samples(.36,.88,7):
                    sphere(petal(t,0,.002),.0031,ivory,10,5)
        for h in (.619,.796):
            tube([station(s,h,side,.018) for s in samples(.735,.749,14)],
                 [.0046*(1-.82*t) for t in samples(0,1,14)],brass,8)
        tube([station(.735+.019*sin(t*pi),.613+.185*t,side,.022)
              for t in samples(0,1,47)],.0046,gilt,8)


def running_scroll(rng):
    """Raised lotus and wave bands pinned to the strakes below the rub rail."""
    s0,s1=-.969,.735
    count=15
    spacing=(s1-s0)/count
    for side in (-1,1):
        for h,dx,w,m in ((.602,.015,.006,walnut),(.611,.018,.0027,brass),
                         (.625,.018,.0043,verdigris),(.788,.018,.0045,copper),
                         (.803,.017,.0028,brass)):
            tube([station(s,h,side,dx) for s in samples(s0,s1,204)],w,m,8)
        # Each panel has an S-scroll spine and a pair of opposed, curled leaves.
        for i in range(count):
            if side==1 and s0+i*spacing>-.319 and s0+(i+1)*spacing<.102:
                continue
            def pos(u,v,d=0):
                return station(s0+(i+u)*spacing,.706+.074*v,side,.017+d)
            def raised_leaf(path,width,pigments):
                left=[]
                mid=[]
                right=[]
                ts=samples(0,1,18)
                for t in ts:
                    u,v=path(t)
                    a,b=path(t-.001)
                    c,d=path(t+.001)
                    x=(c-a)*.22
                    y=(d-b)*.05
                    w=width*(.026+.974*sin(pi*t)**.8)/hypot(x,y)
                    left.append(pos(u-y*w/.22,v+x*w/.05,.002))
                    mid.append(pos(u,v,.003+.009*sin(pi*t)**.84))
                    right.append(pos(u+y*w/.22,v-x*w/.05,.002))
                for arr,brr,m in [(left,mid,pigments[0]),(mid,right,pigments[1])]:
                    for j in range(len(ts)-1):
                        quad(arr[j],brr[j],brr[j+1],arr[j+1],m)
                tube(mid,.00156,gilt,6)
                for edge in (left,right):
                    tube(edge,.00173,copper,6)

            ts=samples(0,1,76)
            for k in (-1,1):
                def locate(x,y):
                    return (.5+k*(x-.5),k*y)
                def leaf(t):
                    return locate(.097+.36*t,.564*sin(pi*.884*t)+.371*t)
                def blade(t):
                    return locate(.029+.233*t,.583*t+.274*sin(pi*t))
                def hook(t):
                    return locate(.431-.159*t,.16-.57*sin(t*pi/2))
                patina=rng.choice([verdigris,verdigris,copper,dark])
                raised_leaf(leaf,.012,(patina,brass))
                raised_leaf(blade,.007,(brass,copper))
                raised_leaf(hook,.009,(verdigris,patina))
                def scroll(t,d=0):
                    a=pi*.17+1.91*pi*t
                    r=.126-.103*t
                    return pos(*locate(.177+r*cos(a),-.404+3.46*r*sin(a)),d)
                tube([scroll(t,.006) for t in ts],
                     [.0057-.0027*t for t in ts],brass,8)
                tube([scroll(t,.01-.0027*t) for t in ts],.00138,gilt,6)
                sphere(scroll(1,.008),.0064,turquoise if i%2 else garnet,12,6)
                tube([pos(*locate(.5-.207*t,-.239*sin(t*pi*.77)),.005)
                      for t in samples(0,1,19)],.0052,brass,8)
            # Pinned rosette with fluted petals and tiny verdigris recesses.
            for j in range(8):
                a=tau*j/8
                tip=pos(.5+.109*cos(a),.578*sin(a),.005)
                left=pos(.5+.068*cos(a-.42),.279*sin(a-.42),.004)
                right=pos(.5+.068*cos(a+.42),.279*sin(a+.42),.004)
                ridge=pos(.5+.072*cos(a),.289*sin(a),.013)
                center=pos(.5,0,.005)
                for l,m in ((left,brass),(right,copper)):
                    tri(tip,l,ridge,m)
                    tri(l,ridge,center,m)
            sphere(pos(.5,0,.013),.0105,brass,16,7)
            sphere(pos(.5,0,.019),.0076,ivory if i%3 else turquoise,16,7)
            for u,v in ((.5,0),(.09,.34),(.91,-.34),(.23,-.52),(.77,.52)):
                cyl(pos(u,v,-.021),pos(u,v,.004),.0062,verdigris,12)
            for j in range(11):
                sphere(pos((j+.5)/11,-1.207,.004),.003,brass,8,4)


def build():
    rng=Random(3387)
    tapestry(rng)
    dioptra()
    charts(rng)
    bow_eyes()
    running_scroll(rng)

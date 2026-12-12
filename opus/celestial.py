"""Lacuna's calendar, zodiac and two opposed seven-wheel clock trains.

All dimensions in metres. Bearing positions and rotation axes in `gears`
are expressed in the rest pose, before the daily rotation of the cage.
"""
from world.geo import *
from world import geo
from world.fountain import (C, axis, pole, back, west_east, frame, xy,
                            turned, oval, bead, leaf, lapis, deep, bronze,
                            gold, gilt, pale, verdigris, ivory)

gears = []
blued = mat('iron', '#294658')
ruby = mat('ceramic', '#a62433')
navy = mat('ceramic', '#103148')
celadon = mat('ceramic', '#197b71')
coral = mat('ceramic', '#b74729')
umber = mat('bronze', '#955433')
eye = mul(back, -1.)


def at(p, x=0, y=0, z=0, angle=0):
    """Orient an insert on a planar or wrapped dial."""
    c,s = cos(angle),sin(angle)
    return lambda u=0,v=0,w=0:p(x+c*u-s*v,y+s*u+c*v,z+w)


def gem(p, radius, enamel, n=16, depth=1.):
    """Hand-cut garnet or lapis, fluted gold claws and two stepped bezels."""
    def turn(x,y,z):
        return p(x*radius,y*radius,z*radius*depth)
    turned(turn,[(1.20,-.26),(1.20,.04),(1.13,.14),(1.,.14),
                 (.98,.25),(.91,.25),(.81,.08),(.81,-.26)],
           [gilt,pale,gold,bronze,pale,gilt,bronze],n)
    oval(turn,(0,0,.12),(.91,.91,.58),enamel,n=n,k=7)
    for i in range(4):
        a = i*tau/4+pi/4
        bead(turn(*xy(a,.89,.26)),.116*radius,pale,n=7,rings=4)


def ray(p, a, r, length, width, height, m, shade=gilt):
    """Engraved lozenge with four individually cut shoulders."""
    t = at(p,*xy(a,r),angle=a)
    q = [t(length,0), t(0,width), t(-length*.77,0), t(0,-width)]
    tip = t(0.,0.,height)
    for j in range(4):
        tri(q[j-1],q[j],tip,m if j%2 else shade)


def flower(p, r, n, enamel):
    for j in range(2*n):
        ray(p,j*pi/n,r*.59,r*(.41 if j%2==0 else .19),.56*r/n,.106*r,
            pale if j%2==0 else gold)
    gem(p,r*.35,enamel,n=12)


def line(p, points, width, m=gold, closed=False, z=0., n=6):
    tube([p(x,y,z) for x,y in points],width,m,n=n,closed=closed)


def arc(start=0., stop=tau, cx=0., cy=0., rx=1., ry=1., n=16):
    return [(cx+rx*cos(t),cy+ry*sin(t)) for t in
            (start+(stop-start)*i/n for i in range(n+1))]


def curve(a,b,c,d,steps=12):
    """Die or swept spoke path, in the local plane."""
    def point(t,s):
        return tuple(v*s**3 + 3*w*s*s*t + 3*x*s*t*t+y*t**3
                     for v,w,x,y in zip(a,b,c,d))
    return [point(i/steps,1.-i/steps) for i in range(steps+1)]


def band(p, path, width, depth, m=gilt, trim=pale, inlay=None):
    """Chamfered, flat-sided clock bridge following a centre line."""
    h,w = depth/2,width/2
    b = min(h,w)*.32
    section = [(-w+b,-h),(w-b,-h),(w,-h+b),(w,h-b),(w-b,h),
               (-w+b,h),(-w,h-b),(-w,-h+b)]
    vs,fs,ms = [],[],[]
    for i,(x,y) in enumerate(path):
        a,c = path[max(i-1,0)],path[min(i+1,len(path)-1)]
        dx,dy,_ = norm((c[0]-a[0],c[1]-a[1],0))
        for j,(u,v) in enumerate(section):
            vs.append(p(x-u*dy,y+u*dx,v))
            if i:
                k,l = i*8+j,i*8+(j+1)%8
                fs.append((k-8,l-8,l,k))
                ms.append(trim if j%2 else m)
    fs.extend([tuple(reversed(range(8))),tuple(range(len(vs)-8,len(vs)))])
    mesh(vs,fs,ms+[m,m])
    if inlay:
        line(p,path,width*.074,inlay,z=h,n=5)


# 5 mm module, matching external wheels (30,24) and internal wheel (78).
# The same annulus backs a second 90-tooth rim for the two 50-tooth wheels.
MODULE = .005


def cog(p, teeth, inside, phase, stock, m=bronze):
    """Machine both flanks of every tooth, including its polished bevel.

    Stock is a radius within the wheel's solid rim. On the main annulus
    the two cuts meet at that radius, and no internal wall is required.
    """
    s = -1 if inside else 1
    radius = teeth*MODULE*.5
    contour = [(-.434,-1.23),(-.352,-1.12),(-.283,-.41),
               (-.201,.41),(-.124,.91),(-.084,.97),
               (.084,.97),(.124,.91),(.201,.41),
               (.283,-.41),(.352,-1.12),(.434,-1.23)]
    h = .009
    vs,fs,ms = [],[],[]
    for i in range(teeth):
        for pitch,rise in contour:
            a = (i+pitch+phase)*tau/teeth
            r = radius+s*MODULE*rise
            inset = r-s*.00091
            for b,d in [(stock,-h),(inset,-h),(r,-h+.0011),
                        (r,h-.0011),(inset,h),(stock,h)]:
                vs.append(p(*xy(a,b,d)))
    for i in range(0,len(vs),6):
        k = (i+6)%len(vs)
        for j,tint in enumerate((m,gold,gilt,pale,m)):
            row = (i+j,k+j,k+j+1,i+j+1)
            fs.append(row if s>0 else row[::-1])
            ms.append(tint)
    mesh(vs,fs,ms)


def screw(p, r, cut):
    """Conical shoulder, forged head and blued screwdriver slot."""
    def f(x,y,z):
        return p(x*r,y*r,z*r)
    turned(f,[(1.41,-.37),(1.41,-.07),(1.22,.13),(1.,.13),
              (.99,.28),(.78,.45),(.001,.45)],
           [bronze,gold,pale,blued,bronze,blued],12)
    line(f,[xy(cut,-.76)[:2],xy(cut,.76)[:2]],.098*r,navy,z=.45,n=5)


def enamel_sectors(p, n, radius, width, tint):
    """Separate vitreous inlays, each edged with a stand of raised gold."""
    for i in range(n):
        half = pi/n
        sweep = half-min(.0013/radius,.2*half)
        path = arc(-sweep,sweep,rx=radius,ry=radius,n=5)
        band(at(p,angle=(2*i+1)*half),path,width,.0019,
             tint if i%5 else celadon,pale)


def wheel(p, teeth, inner, spokes, m, offset):
    """Spoked escape wheel with a turned hub and milled spoke junctions."""
    radius = teeth*MODULE*.5
    rim = radius-.015
    bore = .009 if teeth==24 else .014
    cog(p,teeth,False,offset,rim,m)
    turned(p,[(rim,-.009),(rim-.002,-.007),(rim-.002,.007),(rim,.009)],
           [gold,bronze,pale],spokes*12)
    turned(p,[(bore,-.011),(inner-.003,-.011),(inner,-.008),
              (inner,.009),(inner-.003,.012),(bore+.002,.012),
              (bore,.011),(bore,-.011)],
           [gilt,gold,m,pale,deep,pale,bronze],spokes*8)
    for d in (-1,1):
        torus(p(0,0,d*.009),rim+.002,.0016,pale,
              n=spokes*12,k=6,normal=eye)
    if teeth==50:
        enamel_sectors(at(p,z=.0095),40,rim+.006,.0044,ivory)
        torus(p(0,0,.012),inner-.003,.0019,gold,n=64,k=7,normal=eye)
    else:
        enamel_sectors(at(p,z=.0095),spokes*2,rim+.0057,.0042,ivory)
    length = rim-inner
    for j in range(spokes):
        a = j*tau/spokes
        f = at(p,angle=a)
        points = curve((inner-.003,0),(inner+.43*length,-.29*length),
                       (rim-.4*length,.23*length),(rim,0),steps=8)
        band(f,points,.011,.011,m,gold,pale)
        # Split the ends of the long spokes into matching ogee forks.
        if teeth==50:
            for d in (-1,1):
                path = curve((.063,0),(.085,d*.004),(.082,d*.022),
                             (.107,d*.026),8)
                band(f,path,.006,.008,gilt,pale)
            ray(at(f,z=.006),0,.068,.017,.007,.004,pale)
            for d in (-1,1):
                # Repoussé petals and pearl tips on the outer wheels.
                t = at(f,.083,.013*d,.004,angle=d*.65)
                ray(t,0.,0.,.019,.005,.004,pale)
                oval(t,(.013,0.,.002),(.005,.0032,.003),ivory,n=10,k=5)
        screw(at(f,rim+.005,0,.009),.0029,a*3.1)
        if j%2==0 and teeth==50:
            gem(at(f,.038,0,.012),.005,ruby,n=10)


def annulus(p):
    seam = .210
    cog(p,78,True,0,seam,deep)
    cog(p,90,False,0,seam,deep)
    for s in (-1,1):
        for r in (.204,.216):
            torus(p(0,0,s*.009),r,.0015,gold,n=180,k=6,normal=eye)
    enamel_sectors(at(p,z=.0093),90,.210,.008,ivory)
    # Serrated gold ribbon embedded in the blued bronze.
    f = at(p,z=.0103)
    for i in range(90):
        a = i*tau/90
        if i%5:
            ray(f,a,.210,.0039,.0049,.002,gold)
        else:
            gem(at(f,*xy(a,.210)),.0047,coral,n=10)


def guard(p, direction):
    """Curved micrometer scale carried by a little flying cock.

    The open quadrant on the inside leaves the 90:50 mesh visible. The
    pointer belongs to the rotating arbor, the scale to the bridge.
    """
    f = at(p,direction*.350,0.,angle=0 if direction>0 else pi)
    low,high = -1.87,1.87
    span = arc(low,high,rx=.152,ry=.152,n=64)
    band(at(f,z=.006),span,.017,.013,deep,gold)
    for r in (.145,.159):
        line(f,arc(low,high,rx=r,ry=r,n=64),.002,pale,z=.012)
    for i in range(49):
        a = low+(high-low)*i/48
        t = at(f,*xy(a,.151,.0129),angle=a)
        if i%12==0:
            gem(t,.008,coral,n=12)
        else:
            ray(t,0.,0.,.007 if i%3==0 else .004,.0023,.0019,
                ivory if i%3==0 else gold)
    for s in (-1,1):
        points = curve((0.,0.),(.094,s*.008),(.11,s*.07),(.095,s*.115),14)
        band(at(f,z=-.032),points,.012,.014,gilt,pale)
        v = f(.095,s*.115,-.032)
        w = f(.095,s*.115,.01)
        cyl(v,w,.007,bronze,n=12)
        screw(at(f,.095,s*.115,.013),.006,s*.28)
        # Terminal paired C-scrolls curl back into the brass scale.
        t = at(f,0.,s*.152,.005,angle=s*pi/2)
        path = curve((-.008,.044),(.023,.078),(.053,.009),(.012,.014),18)
        tube([t(x,y,0.) for x,y in path],
             [.0068-i*.0002 for i in range(len(path))],gold,n=8)
        screw(at(t,.012,.014,.003),.0053,s*1.1)
        for i in range(3):
            angle = s*(.63+i*.23)
            loc = at(f,*xy(angle,.159,.006),angle=angle)
            coords = [loc(d,b*s,h) for d,b,h in
                      [(0.,0.,0.),(.009,.001,.005),(.018,.004,.006),
                       (.021,.009,.006),(.022,.015,.004),(.019,.026,0.)]]
            leaf(coords,norm(sub(loc(0,1),loc())),eye,.0076,gold,pale)


def train(s):
    """Two cut-away planetary trains, mounted on opposing trunnions."""
    center = axis(0,-.116,.883*s)
    p = frame(center,west_east,pole,eye)
    # Three planet axes fixed to an open three-lobed bridge. 108 is
    # divisible by three, so a single phase works at all three contacts.
    locations = [(0.,0.,.014)]
    for i in range(3):
        a = tau*i/3
        locations.append((.135*cos(a),.135*sin(a),.009))
    locations += [(-.350,0.,.014),(.350,0.,.014)]
    omega = .172*s
    start = geo.count
    annulus(p)
    gears.append((start,geo.count,center,eye,omega))
    for j,(x,y,r) in enumerate(locations):
        f = at(p,x,y)
        start = geo.count
        if j==0:
            wheel(f,30,.029,6,bronze,0)
            rate = -omega*78/30
        elif j<=3:
            wheel(f,24,.019,6,gilt,.5)
            rate = omega*78/24
        else:
            wheel(f,50,.045,10,bronze,.5)
            # Counterpoised index pointer above the subsidiary scale.
            # Clear the three fixed annulus screws on the return sweep.
            h = at(f,z=.034,angle=0. if j==5 else tau/5)
            cyl(h(.079,0.,-.029),h(.079,0.,.003),.005,gilt,n=12)
            band(h,[(.039,0.),(.116,0.),(.141,0.)],.006,.004,gold,pale)
            ray(at(h,z=.002),0.,.130,.02,.008,.003,pale)
            gem(at(h,.045,0.,.003),.006,ruby,n=12)
            rate = -omega*90/50
        gears.append((start,geo.count,p(x,y),eye,rate))

    # Pierced back plate, clear of the teeth. The main bearing projects
    # forward from the spindle. A turned boss supports the bearing.
    turned(p,[(.023,-.117),(.031,-.108),(.034,-.087),(.048,-.073),
              (.048,-.061),(.035,-.054),(.035,-.041),(.051,-.039),
              (.051,-.031),(.027,-.023),(.014,-.023)],
           [bronze,gilt,pale,deep,gold,bronze,pale,gilt,gold,gilt],48)
    post = lambda x,y,z:axis(x,y,(.883+z)*s)
    turned(post,[(.024,-.083),(.034,-.076),(.04,-.055),(.049,-.052),
                 (.049,.05),(.041,.058),(.033,.077),(.024,.08)],
           [gilt,deep,gold,bronze,pale,deep,gold],44)
    for sign in (-1,1):
        guard(p,sign)
        torus(post(0,0,.049*sign),.047,.0054,pale,n=48,k=8,normal=pole)
        f = at(p,z=-.032,angle=0 if sign==1 else pi)
        for u in (-1,1):
            points = curve((.018,0),(.119,.086*u),(.256,.098*u),(.35,0),24)
            band(f,points,.021,.015,deep,gold,pale)
            points = curve((.18,.068*u),(.245,.148*u),(.32,.107*u),(.35,0),18)
            band(f,points,.011,.015,gilt,pale)
        band(f,[(0.,0.),(.35,0.)],.014,.016,bronze,gold)
    for i in range(3):
        a = i*tau/3
        f = at(p,z=-.031,angle=a)
        band(f,[(0.,0.),(.135,0.)],.019,.017,bronze,gold)
        # Retaining rail overlaps each face of the annulus at .210 m
        # without touching its flanks.
        f = at(p,z=.022,angle=a)
        path = curve((0.,0.),(.044,-.026),(.084,.019),(.135,0.),15)
        band(f,path,.013,.008,deep,pale,gold)
        band(f,[(.135,0.),(.209,0.)],.013,.008,gilt,pale)
        band(at(p,z=-.022,angle=a),[(.135,0.),(.209,0.)],.013,.008,gilt,pale)
        for sgn in (-1,1):
            cyl(p(*xy(a,.210,.015*sgn)),p(*xy(a,.210,.026*sgn)),
                .007,bronze,n=16)
        screw(at(f,.210,0.,.004),.005,a+.4)
    for j,(x,y,r) in enumerate(locations):
        f = at(p,x,y)
        cyl(f(0,0,-.039),f(0,0,.026),r*.96,blued,n=24)
        turned(f,[(1.5*r,-.041),(1.9*r,-.038),(1.9*r,-.024),
                  (1.3*r,-.021),(1.3*r,-.013),(.94*r,-.013),
                  (.94*r,.013),(1.34*r,.013),(1.42*r,.019),
                  (1.91*r,.021),(1.91*r,.026),(1.65*r,.029),(.9*r,.029)],
               [pale,bronze,gold,deep,gold,blued,gold,bronze,pale,deep,gold,gilt],24)
        gem(at(f,z=.029),r*1.22,ruby if j<=3 else lapis)
        for k in range(5):
            a = k*tau/5+.117*j
            bead(f(*xy(a,r*1.61,.029)),r*.14,pale,n=7,rings=4)


def zodiac(p, i):
    """The twelve calendar punches drawn in the die's own 10 cm square."""
    def draw(*points, loop=False):
        for size,z,m in ((.0066,.0011,umber),(.0041,.0049,pale)):
            line(p,[(.048*x,.048*y) for x,y in points],size,m,loop,z,7)

    def circle(x,y,r):
        draw(*arc(cx=x,cy=y,rx=r,ry=r,n=20),loop=True)

    def c(*pts):
        draw(*curve(*pts,steps=10))

    if i==0:  # Aries
        for sign in (-1,1):
            c((0.,-.9),(0.,1.4),(sign*1.21,1.3),(sign*.75,.25))
    elif i==1:  # Taurus
        circle(0.,-.24,.62)
        c((-.88,.84),(-.49,.18),(.49,.18),(.88,.84))
    elif i==2:  # Gemini
        for s in (-1,1):
            draw((s*.44,-.69),(s*.44,.69))
            c((-.83,s*.86),(-.58,s*.57),(.58,s*.57),(.83,s*.86))
    elif i==3:  # Cancer
        for s in (-1,1):
            circle(-s*.5,s*.16,.28)
            c((-s*.78,s*.16),(-s*.79,s*.82),(.32*s,s*.87),(.81*s,.49*s))
    elif i==4:  # Leo
        circle(-.53,-.25,.31)
        c((-.30,-.02),(-.88,1.17),(.84,1.19),(.4,-.01))
        c((.4,-.01),(-.1,-.99),(.58,-1.03),(.75,-.53))
    elif i==5 or i==7:  # Virgo and Scorpio
        draw((-.83,.63),(-.74,.51),(-.74,-.45))
        for x in (-.74,-.28):
            c((x,.31),(x+.08,.83),(x+.45,.76),(x+.46,.35))
            draw((x+.46,.35),(x+.46,-.39))
        c((.18,.21),(.28,.91),(.86,.95),(.6,-.12))
        if i==5:
            c((.6,-.12),(.54,-.54),(.24,-.67),(-.12,-.79))
            draw((.24,-.01),(.69,-.74))
        else:
            c((.6,-.12),(.54,-.54),(.59,-.76),(.95,-.64))
            draw((.77,-.47),(.95,-.64),(.77,-.79))
    elif i==6:  # Libra
        draw((-.82,-.56),(.82,-.56))
        draw((-.82,-.17),*arc(3.84,-.7,0.,.16,.5,.5),(.82,-.17))
    elif i==8:  # Sagittarius
        draw((-.72,-.72),(.72,.72),(.7,.19))
        draw((.72,.72),(.19,.7))
        draw((-.7,.04),(.04,-.7))
    elif i==9:  # Capricorn
        draw((-.83,.49),(-.52,.74),(-.34,-.67))
        c((-.34,-.67),(-.13,1.07),(.37,1.28),(.26,.26))
        c((.26,.26),(.21,-1.04),(1.19,-.25),(.67,.02))
        c((.67,.02),(.31,.28),(.21,-.72),(-.02,-.87))
    elif i==10:  # Aquarius
        for y in (-.42,.14):
            draw(*[(i*.28-.84,y+.31*(i%2)) for i in range(7)])
    else:  # Pisces
        draw((-.71,0.),(.71,0.))
        for s in (-1,1):
            c((s*.66,-.81),(s*.12,-.33),(s*.12,.33),(s*.66,.81))


def scroll(p, metal, stone):
    """A pair of opposing tendrils, each cut with a heavy base and fine tip."""
    for s in (-1,1):
        a = lambda x=0.,y=0.,z=0.:p(s*x*.69,s*y,z)
        points = curve((0.,0.),(.063,.008),(.076,.064),(.119,.067))
        points += curve((.119,.067),(.178,.067),(.169,-.005),(.128,.018))[1:]
        tube([a(u,v,.003) for u,v in points],
             [.0058-.0034*i/(len(points)-1) for i in range(len(points))],
             metal,n=7)
        gem(at(a,.128,.018,.004),.008,stone,n=10)
        # Tarnished leaflets with a chased centre vein.
        for j in range(3):
            x = .027+.024*j
            y = .007+.016*j
            f = at(a,x,y,.002,angle=1.19-.11*j)
            side = norm(sub(f(0,.01,0),f()))
            surface = norm(sub(f(0,0,.01),f()))
            leaf([f(*xy(a,r,h)) for a,r,h in
                  [(0,0,0),(.05,.013,0),(.12,.026,.004),(.20,.04,.004),
                   (.28,.048,.002)]],side,surface,.0088,gold,gilt)


def calendar(index, angle):
    """Read from within the ring. Thirty divisions to each celestial sign."""
    def p(x=0.,y=0.,z=0.):
        return axis(*xy(angle-x/1.334,1.334-z,y))
    # Polished black-blue field and a high double stepped edging.
    turned(p,[(.086,-.002),(.086,.004),(.081,.008),(.076,.008),
              (.073,.005),(.070,.005),(.069,.007),(.066,.007),
              (.064,.004),(.001,.004)],
           [deep,gold,pale,bronze,gold,pale,gold,gilt,navy],48)
    zodiac(at(p,z=.004),index)
    for j in range(24):
        ray(at(p,z=.008),j*tau/24,.079,.003,.003,.002,gold)
    for sign in (-1,1):
        f = at(p,sign*.179,0.,angle=pi/2 if sign>0 else -pi/2)
        # Slim concentric stars bookend six-pointed knotwork.
        flower(f,.041,6,ruby if index%3==0 else lapis)
        for k in (-1,1):
            path = curve((.0,k*.041),(.083,k*.081),(.085,-k*.078),(.0,-k*.041))
            band(at(f,z=.002,angle=0 if k==1 else pi),path,.005,.004,bronze,pale)
        # Graduated ticks in gold leaf.
        for j in range(15):
            x = sign*(j+.5)*1.334*tau/360
            height = .012 if j%5 not in (0,4) else .020
            width = .0013 if height<.02 else .0021
            for k in (-1,1):
                line(p,[(x,k*.096),(x,k*(.096-height))],width,gold,z=.0015,n=5)
    station = at(p,1.334*pi/12)
    scroll(station,gilt,ivory)
    gem(station,.019,celadon)
    for j in range(8):
        ray(station,j*tau/8,.04,.017,.007,.004,pale)


def coronet(p):
    """Claw setting around the old convex lapis hour button."""
    for j in range(8):
        a = tau*j/8
        f = at(p,angle=a)
        path = [f(r,0.,z) for r,z in [(.067,.005),(.063,.014),
                (.053,.024),(.046,.032),(.043,.037),(.040,.039)]]
        tube(path,[.005,.0064,.007,.006,.0038,.0028],gold,n=8)
        oval(f,(.043,0.,.037),(.0058,.0058,.0048),pale,n=10,k=6)
    for j in range(24):
        a = tau*(j+.5)/24
        t = at(p,*xy(a,.061,.014),angle=a)
        oval(t,(0.,0.,0.),(.005,.005,.004),
             gold if j%3!=1 else ivory,n=8,k=5)


def edge(angle,side):
    """Faceted vine relief on the broad horizontal returns of the dial."""
    def p(x=0.,y=0.,z=0.):
        return axis(*xy(angle+x/1.357,1.357+y,side*(.129+z)))
    width = 1.357*tau/12
    for k in (-1,1):
        line(p,[(width*(j/32-.5),k*.018) for j in range(33)],
             .0021,bronze,z=.001,n=6)
    for i in range(6):
        t = at(p,width*((i+.5)/6-.5),0.,.001)
        for s in (-1,1):
            f = at(t,angle=0 if s==1 else pi)
            path = curve((0.,-.001),(.016,-.024),(.043,.023),
                         (.060,0.),9)
            line(f,path,.0026,deep,z=.0006,n=6)
            ray(at(f,.032,.006,.001,angle=.11),0.,0.,.019,.005,.004,pale)
        if i%2:
            gem(t,.008,celadon,n=10)
        else:
            screw(t,.006,.2+i)


def tablet(index, angle):
    """A star setting underneath each existing hour jewel, guilloché over
    the borders and precise little interlaced tendrils clear of the type."""
    def p(x=0.,y=0.,z=0.):
        return axis(*xy(angle+x/1.383,1.383+z,y))
    span = 1.383*tau/12
    f = at(p,.5*span)
    coronet(f)
    for sign in (-1,1):
        edge(angle,sign)
        a = at(f,angle=0 if sign==1 else pi)
        path = curve((.032,.023),(.117,.14),(.137,-.021),(.173,.061))
        line(a,path,.0035,pale,z=.0027,n=7)
        path = curve((.075,.061),(.107,.048),(.099,.024),(.078,.039))
        line(a,path,.0024,gilt,z=.0027)
        gem(at(a,.174,.061,.003),.0088,celadon,n=10)
        path = curve((.04,-.035),(.079,-.078),(.108,-.073),(.141,-.031))
        line(a,path,.0033,gold,z=.002,n=7)
        gem(at(a,.095,-.004,.003),.0118,ruby,n=12)
        # A feathered, gilt acanthus spray between the ruby and the
        # celadon terminal. Shorter than the gap at the longest number.
        for j in range(4):
            t = at(a,.123+.01*j,.014-.007*j,.004,
                   angle=.62-.21*j)
            stem = [t(x,y,z) for x,y,z in
                    [(0.,0.,0.),(.009,.002,.003),(.019,.003,.005),
                     (.026,.005,.005),(.034,.009,.002),(.04,.014,.001)]]
            leaf(stem,norm(sub(t(0,.01,0),t())),norm(sub(t(0,0,.01),t())),
                 .0067,gold if j%2==0 else bronze,pale)
        # A continuous running laurel at the lip, in alternating light
        # and dark gold. Avoid stacking the engravings on the Roman type.
        lip = at(p,0.,sign*.088,.002)
        line(lip,[(-span*.5+j*span/52,0.) for j in range(53)],.00175,
             gilt,n=6)
        for j in range(24):
            x = span*((j+.5)/24-.5)
            ray(at(lip,x,0.),.33*sign*(1 if j%2 else -1),0.,.0158,.004,.0029,
                pale if j%2==0 else gold,umber)
        # Individually domed beading just beyond the tablet.
        for j in range(30):
            x = span*((j+.5)/30-.5)
            wet = j%5==0
            oval(p,(x,.110*sign,.007),(.0084 if wet else .0067,.0068,.0068),
                 pale if wet else gilt,n=8,k=5)
        for j in range(3):
            x = .217+.018*j
            a = at(p,sign*x,sign*(.056-.008*j),.002,
                   angle=-1.05 if sign==1 else 2.09)
            ray(a,0.,0.,.017,.005,.004,gold)
    for j in range(16):
        a = tau*j/16
        t = at(f,*xy(a,.069,.002),angle=a)
        ray(t,0.,0.,.017 if j%2==0 else .009,.006,.003,pale)
    for radius,height,m in ((.073,.0032,gilt),(.054,.012,pale)):
        line(f,arc(rx=radius,ry=radius,n=40),.0026,m,True,height,n=7)


def ring_inlays():
    # The protected inner face carries the signs, with the Roman hours
    # kept on the public face of the clock.
    for i in range(12):
        a = -pi/2+(i-5)*tau/12
        calendar(i,a)
        tablet(i,a)


def meridian_cap(f, a, r, shade):
    """Lobed setting on one of the brass bolts at 22½ degree intervals."""
    def p(x=0.,y=0.,z=0.):
        return f(*xy(a+x/r,r+z,y))
    turned(p,[(.041,-.015),(.041,.003),(.037,.007),(.030,.007),(.026,.002)],
           [deep,gold,gilt,bronze],32)
    line(p,arc(rx=.032,ry=.032,n=28),.0025,pale,True,.009)
    # The original bolt forms a domed backing. Seat a smaller insert
    # onto the crown, with a folded six-ray rosette fanning around it.
    gem(at(p,z=.026),.019,shade,n=14)
    for j in range(12):
        t = at(p,*xy(j*pi/6,.028,.011),angle=j*pi/6)
        ray(t,0.,0.,.017 if j%2==0 else .009,.006,.007,pale)
    for d in (-1,1):
        side = lambda x=0.,y=0.,z=0.:f(*xy(a+x/r,r-.017+y,d*(.027+z)))
        turned(side,[(.024,-.006),(.024,.009),(.021,.012),(.011,.012)],
               [bronze,gold,deep],24)
        gem(at(side,z=.012),.012,lapis,n=12)
        for i in range(8):
            ray(at(side,z=.012),i*pi/4,.017,.005,.003,.003,gold)
        for v in (-1,1):
            t = at(side,angle=0 if v==1 else pi)
            q = curve((.02,0.),(.043,.029),(.058,-.017),(.105,.001))
            line(t,q,.003,pale,z=.0025)
            ray(at(t,z=.001),0.,.052,.017,.006,.004,gold)


def vernier(f, r):
    """Keep the internal degree track shallow, clear of the white moon."""
    for s in (-1,1):
        turned(f,[(r,s*.014),(r-.00068,s*.015),(r-.00068,s*.022),
                  (r,s*.023)],[gold,deep,pale],n=384)
    for i in range(360):
        a = i*tau/360
        def q(x=0.,y=0.,z=0.):
            return f(*xy(a+x/r,r-.00078-z,y))
        if i%15==0:
            for j in range(8):
                ray(q,j*pi/4,.008,.008 if j%2==0 else .004,.003,.001,
                    navy,bronze)
        for s in (-1,1):
            stop = s*(.015 if i%5 else .008)
            line(q,[(0.,stop),(0.,s*.023)],.00122 if i%5 else .0018,
                 bronze if i%5==0 else gold,n=6)


def meridian(f, normal, r, shade):
    """Inlaid meridian strips and chains of tiny barleycorn cuts."""
    # The centre is slightly crowned and lies above the original bronze.
    turned(f,[(r,-.011),(r+.0015,-.009),(r+.0015,.009),(r,.011)],
           [gold,navy,gold],n=256)
    vernier(f,r-.033)
    for s in (-1,1):
        torus(f(0,0,s*.0127),r,.0019,gold,n=288,k=6,normal=normal)
        torus(f(0,0,s*.027),r-.029,.0022,bronze,n=288,k=6,normal=normal)
        torus(f(0,0,s*.027),r-.014,.0021,pale,n=288,k=6,normal=normal)
    for j in range(16):
        a = j*tau/16
        if j%4:
            meridian_cap(f,a,r,shade)
        span = r*tau/16
        def p(x=0.,y=0.,z=0.):
            return f(*xy(a+x/r,r+.002+z,y))
        # Delicate engine-turning over lapis enamel. The two wires cross
        # at alternate heights to read as real interlace in reflection.
        for s in (-1,1):
            points = [p(span*u/60,.0084*s*sin(pi*u/6),
                        .0018+.0016*s*cos(pi*u/6)) for u in range(61)]
            tube(points,.0016,gold if s==1 else gilt,n=6)
            def q(x=0.,y=0.,z=0.):
                return f(*xy(a+x/r,r-.021+y,s*(.0277+z)))
            # The side strip has 16 milled teeth and a diamond in the
            # middle. Each is a raised pinpoint, not a painted line.
            for i in range(2,19):
                if i==10:
                    gem(at(q,.5*span),.0057,shade,n=10)
                else:
                    ray(at(q,span*i/20,0.,.0004,
                           angle=.29 if i<10 else -.29),0.,0.,.012,.004,.003,
                        gold if i%2 else gilt,deep)
            for i in (0,1):
                line(q,[((i+u/16)*.5*span,.005*cos(u*pi/4))
                        for u in range(17)],.0014,deep,z=.0002,n=5)
        for i in range(1,9):
            oval(p,(span*(i+.5)/10,0.,.002),(.007,.005,.004),
                 pale if i%2 else celadon,n=8,k=5)


def paired_meridians():
    for i,a in enumerate((.77,2.07)):
        u = add(mul(west_east,cos(a)),mul(back,sin(a)))
        w = cross(u,pole)
        meridian(frame(C,u,pole,w),w,1.269-i*.089,ruby if i else lapis)


def spindle(s):
    """Helical bronze fluting and two leaf crowns on the polar arbor."""
    def p(x=0.,y=0.,z=0.):
        return axis(x,s*y,s*z)
    for height in (.647,1.092):
        def f(x,y,z):
            return p(x,y,height+z)
        turned(f,[(.025,-.044),(.044,-.039),(.051,-.032),
                  (.051,-.025),(.045,-.020),(.045,.018),(.051,.024),
                  (.051,.031),(.043,.036),(.026,.041)],
               [gilt,gold,bronze,pale,deep,gold,gilt,pale,gilt],48)
        for d in (-1,1):
            torus(f(0,0,d*.018),.046,.0039,pale,48,7,pole)
        for i in range(12):
            a = i*tau/12
            t = lambda x=0.,y=0.,z=0.:f(*xy(a+x/.045,.045+z,y))
            gem(t,.011,lapis if i%2 else ruby,n=12)
    for lo,hi in ((.683,.82),(.945,1.06)):
        for i in range(8):
            angles = [(i+.04*j)*tau/8 for j in range(25)]
            tube([p(*xy(a,.026,lo+(hi-lo)*j/24)) for j,a in enumerate(angles)],
                 .0038,gold if i%2 else bronze,n=7)
    # Acanthus at the bearing tips.
    for i in range(16):
        a = tau*i/16
        outer = norm(sub(p(*xy(a)),C))
        side = norm(sub(p(*xy(a+pi/2)),C))
        pts = [(1.115,.037),(1.136,.045),(1.158,.048),(1.179,.048),
               (1.192,.042),(1.217,.028),(1.242,.039),(1.256,.048)]
        leaf([p(*xy(a,d,h)) for h,d in pts],side,outer,.0108,
             gilt if i%2 else deep,pale)
    for z,r in ((1.128,.041),(1.159,.049),(1.225,.032)):
        torus(p(0.,0.,z),r,.0045,gold,n=56,k=7,normal=pole)


def build():
    gears.clear()
    base = geo.count
    for s in (-1,1):
        train(s)
        spindle(s)
    if base:
        gears[:] = [(lo-base,hi-base,pivot,ax,v) for lo,hi,pivot,ax,v in gears]
    ring_inlays()
    paired_meridians()

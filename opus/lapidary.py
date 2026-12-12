"""Restored spolia along the processional aisles.

All sections are in metres, measured against the extant Attic bases and
Corinthian capitals. The fluted shaft stays exposed between the two cuffs.
The narrower cuts are reserved for the bays the camera actually visits.
"""
from world.geo import *
from random import Random


bronze = mat('bronze', '#967343')
patina = mat('bronze', '#527467')
brass = mat('brass', '#cd9b50')
gold = mat('gold', '#dfb76e')
lapis = mat('ceramic', '#203c59')
malachite = mat('ceramic', '#225554')
calcite = mat('marble', '#e4cea3')
travertine = mat('stone', '#d2b994')
shell = mat('stone', '#ead8b6')
cut = mat('stone', '#ad916d')
umber = mat('granite', '#715641')
jade = mat('marble', '#869f90')
red = mat('marble', '#945843')


def turn(x, y, a, u, r, z):
    """u is distance across a capital face, r out from the shaft centre."""
    return x + cos(a)*r - sin(a)*u, y + sin(a)*r + cos(a)*u, z


def polar(x, y, a, r, z):
    return x + cos(a)*r, y + sin(a)*r, z


def strip(rows, material, loop=False, smooth=False):
    """Connect cross sections. Rows may make one closed contour each."""
    k = len(rows[0])
    faces = []
    for j in range(len(rows)-1):
        for i in range(k if loop else k-1):
            a, b = k*j+i, k*j+(i+1)%k
            faces.append((a, b, b+k, a+k))
    mesh([p for row in rows for p in row], faces, material, smooth=smooth)


def chipped(rng, u0, u1, z, depth, width, height, point, stone):
    """A moulded limestone block with spalled corners and a worn arris.

    Three unequal chamfers meet a broken face, with losses concentrated
    near one side. Each block sinks into its older backing stone.
    """
    half = .5*(u1-u0)
    centre = u0+half
    rim = []
    corner = rng.randrange(4)
    for i, (sx, sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        loss = rng.uniform(.26,.64) if i == corner else rng.uniform(.016,.15)
        dx = half * loss
        dz = height * loss
        section = [(sx*half, sz*(height-dz)), (sx*(half-dx), sz*height)]
        if i%2:
            section.reverse()
        rim.extend((u, v, loss*rng.uniform(.31,1.)) for u, v in section)
    def row(scale, fraction, roughness):
        return [point(centre+u*scale, depth+width*(fraction-roughness*loss),
                      z+v*scale) for u, v, loss in rim]
    rings = [row(.98,0,0), row(1,.63,.24), row(.84,1.,.72)]
    strip(rings, stone, True)
    p = point(centre, depth+width, z)
    for a,b in zip(rings[-1], rings[-1][1:]+rings[-1][:1]):
        tri(a,b,p,stone)


def key_frieze(rng, point, quality):
    """A continuous double-return meander at the first dry step.

    The corner offset is the sum of neighboring unit normals since the
    turns are square. Cutting the bevel through the mitre keeps the
    highlights continuous all the way around each return.
    """
    N = 10
    pitch = 1.48/N
    section = [(-.009,.798),(-.009,.821),(-.006,.826),
               (.006,.826),(.009,.821),(.009,.798)]
    if quality == 1:
        section = [(-.009,.799),(-.008,.825),(.008,.825),(.009,.799)]
    stroke = []
    # Walk a square wave with inward curls at both ends.
    for j in range(N):
        for da, dz in ((0,0),(0,3),(3,3),(3,1),(2,1),(2,2),(1,2),(1,0)):
            stroke.append((-.74+pitch*(j+da/4), .365+dz*.025))
    stroke.append((.74,.365))
    corners = []
    prev = (0.,0.)
    for i,(u,z) in enumerate(stroke):
        if i == len(stroke)-1:
            next_normal = (0.,0.)
        else:
            dx, dz = stroke[i+1][0]-u, stroke[i+1][1]-z
            l = hypot(dx,dz)
            next_normal = (-dz/l,dx/l)
        corners.append((prev[0]+next_normal[0],prev[1]+next_normal[1]))
        prev = next_normal
    missing = rng.choice((None,None,None,rng.randrange(10,len(stroke)-9)))
    edge = []
    for i, ((u,z),(dx,dz)) in enumerate(zip(stroke,corners)):
        if missing is not None and abs(i-missing)<2:
            if edge:
                strip(edge, calcite)
                cap(edge[-1], cut)
                edge = []
            continue
        wear = rng.random()**5
        row = [point(u+dx*w, d-wear*.009, z+dz*w) for w,d in section]
        if not edge:
            cap(row,cut,True)
        edge.append(row)
    if edge:
        strip(edge, calcite)
        cap(edge[-1],cut)


def plinth(x,y,rng,quality):
    for k in range(4):
        a = k*pi/2
        def point(u,r,z):
            return turn(x,y,a,u,r,z)
        if quality:
            box(point(0,.801,.403),(.027,1.505,.116),umber,a,bevel=.004)
            key_frieze(rng,point,quality)
            for z in (.349, .457):
                box(point(0,.805,z),(.031,1.52,.012),bronze,a,bevel=.003)
            # A diagonally set cramp returns the key into the next face.
            b = a+pi/4
            box(polar(x,y,b,1.100,.403),(.055,.108,.122),
                bronze,b,bevel=.009)
            box(polar(x,y,b,1.125,.403),(.018,.083,.090),
                brass,b,bevel=.007)
            cyl(polar(x,y,b,1.130,.403),polar(x,y,b,1.146,.403),
                .032,patina,8,.021)
            sphere(polar(x,y,b,1.146,.403),.013,brass,7,3)
        # Eroded dentils on the next step up. An odd tooth has been lost.
        for j in range(17 if quality else 0):
            if rng.random() < .08:
                continue
            u = (j-8)*.0815
            width = rng.uniform(.027,.035)
            chipped(rng,u-width,u+width,.562,.735,.056,.031,point,
                    rng.choice((travertine,travertine,shell)))
    if not quality:
        return
    # Alternating projecting ovoli and limestone tongues on the outer torus.
    count = 32
    for i in range(count):
        a = tau*i/count
        if rng.random() > .038:
            # Rounded, wide crown narrowing to a point below.
            rings = []
            sections = ((-.043,.008,.01),(-.032,.028,.022),(-.016,.043,.039),
                        (.008,.048,.045),(.032,.045,.039),(.047,.031,.023),
                        (.052,.008,.009))
            if quality == 1:
                sections = sections[::2]
            for z,w,d in sections:
                rings.append([turn(x,y,a,w*c,.715+d*s,.660+z)
                              for c,s in ring(10 if quality==2 else 7)])
            strip(rings, shell, True, True)
            cap(rings[0], travertine, True)
            cap(rings[-1], shell)
            if quality == 2:
                for side in (-1,1):
                    edge = [turn(x,y,a,side*u,r,z) for u,r,z in (
                        (.0,.708,.604),(.032,.739,.619),(.052,.744,.642),
                        (.057,.745,.671),(.054,.732,.697),(.042,.697,.714))]
                    tube(edge,.008,calcite,5,caps=False)
        # The dart is carved against the stone between the rounded eggs.
        b = a+pi/count
        outline = [(0,.628),(.012,.662),(.004,.653),
                   (.009,.706),(-.009,.706),(-.004,.653),(-.012,.662)]
        apex = turn(x,y,b,0,.758,.668)
        pts = [turn(x,y,b,u,.729 if z<.69 else .694,z) for u,z in outline]
        for p,q in zip(pts,pts[1:]+pts[:1]):
            tri(p,q,apex,brass if i%4==0 else travertine)


def cable(x,y,z,r,twists,thickness,quality,metals):
    """Interwoven moulding in the deep hollow of a torus."""
    n = twists*(9 if quality==2 else 6)
    for j,m in enumerate(metals):
        row = []
        for i in range(n):
            a = i*tau/n
            phase = twists*a+j*tau/len(metals)
            row.append(polar(x,y,a,r+thickness*cos(phase),z+thickness*sin(phase)))
        tube(row,thickness,m,6 if quality == 2 else 4,closed=True)


def cuff(x,y,z,r,n,quality,rng,enamel):
    """Turned bronze channel, lozenge settings and hand-burnished lips."""
    profile = [(-.113,-.081),(-.014,-.081),(.002,-.071),
               (.004,-.055),(-.013,-.048),(-.013,.048),
               (.004,.055),(.002,.071),(-.014,.081),(-.113,.081)]
    materials = [patina,bronze,brass,bronze,patina,bronze,brass,bronze,patina]
    lathe((x,y,z), [(r+d,h) for d,h in profile], materials, n*(5 if quality else 2))
    if not quality:
        return
    for i in range(n):
        theta = i*tau/n
        def point(u,f,h):
            return polar(x,y,theta+u/r, r+f,z+h)
        half = r*pi/n
        if rng.random() > .07:
            # Four shoulders meeting at the ridge of a prismatic stone.
            rim = [(0,-.045),(half*.79,0),(0,.045),(-half*.79,0)]
            bands = [[point(u*s,f,h*s) for u,h in rim] for s,f in (
                      (1.,-.021),(1.,-.001),(.95,.004),(.74,.004),(.68,-.001))]
            strip(bands,brass,True)
            centre = point(0,.008,0)
            for a,b in zip(bands[-1],bands[-1][1:]+bands[-1][:1]):
                tri(a,b,centre,enamel)
        b = theta+pi/n
        boss = polar(x,y,b,r-.003,z)
        sphere(boss,.017 if n>20 else .022,bronze if i%3 else brass,
               8 if quality==2 else 5,4 if quality==2 else 3)
        if quality == 2:
            for s in (-1,1):
                sphere(polar(x,y,b,r-.010,z+s*.033),.009,gold,6,3)


def reed(x,y,a,r,z,up,length,reach,width,front,stone,quality,rng,fillet):
    """One ridged blade of a low-relief anthemion.

    Cut the tip of a damaged leaf on an irregular rake. The exposed
    cleavage closes the entire fluted section with individual facets.
    """
    shape = ((0,.22),(.19,.41),(.42,.64),(.59,.91),(.71,1),
             (.81,.88),(.91,.52),(.978,.25),(1,.06))
    if quality < 2:
        shape = shape[::2]
    broken = rng.random()<.13
    base = .62 if quality==2 else .72
    if broken:
        shape = [(t,b) for t,b in shape if t < base-.12]
        shape.append((base,.91))
    # Convex ribs with a central crease. The tips curve back toward the shaft.
    profile = [(-1,-.005),(-.77,.011),(-.45,.002),(-.16,.016),
               (0,.021),(.16,.016),(.45,.002),(.77,.011),(1,-.005)]
    if quality == 1:
        profile = profile[::2]
    elif not quality:
        profile = profile[::4]
    profile += [(.8,-.064),(-.8,-.064)]
    rows = []
    line = []
    for j,(t,b) in enumerate(shape):
        row = []
        broken_end = broken and j==len(shape)-1
        for u,w in profile:
            s = t + (rng.uniform(-.041,.051)+u*.061 if broken_end else 0)
            h = s*length
            arc = reach*(.15*s+.85*s*s)
            radial = r - .023*up*h + front - .022*cos(2*pi*s) + w*b
            row.append(polar(x,y,a+(arc+u*width*b)/r,radial,z+up*h))
        rows.append(row)
        line.append(row[(len(profile)-3)//2])
    strip(rows,stone,True)
    p = mul(tuple(map(sum, zip(*rows[-1]))),1/len(profile))
    for a0,b0 in zip(rows[-1],rows[-1][1:]+rows[-1][:1]):
        tri(a0,b0,p,cut if broken else stone)
    if fillet:
        tube(line,[.003+.004*b for t,b in shape],brass,6)


def anthemion(x,y,r,z,up,quality,rng,stone):
    """A ring of eight fan-shaped palmettes with paired Ionic tendrils."""
    count = 8
    for i in range(count):
        a = i*tau/count
        rich = up > 0
        length = (.68 if i%2==0 else .525) if rich else .304
        length *= rng.uniform(.956,1.056)
        reach = .164 if rich else .135
        reed(x,y,a,r,z,up,length,0,.041,.049,stone,quality,rng,quality==2 and rich)
        if quality:
            for side in (-1,1):
                for j,(w,h,d) in enumerate(((.51,.79,.040),(.88,.565,.030),
                                              (1.,.333,.020))):
                    if j==2 and (quality<2 or not rich):
                        continue
                    reed(x,y,a,r,z,up,length*h,side*reach*w,.033 if rich else .027,
                         d,stone if j!=1 else travertine,quality,rng,False)
        if not rich or quality < 1:
            continue
        # The two tendrils curl back into themselves beneath each fan.
        for side in (-1,1):
            trace = [polar(x,y,a+side*u/r,r+d,z+h)
                     for u,d,h in ((.010,.025,-.002),(.024,.043,.039),
                                   (.038,.057,.048))]
            sizes = [.012,.017,.019]
            n = 20 if quality==2 else 13
            for j in range(n+1):
                t = j/n
                b = pi*1.21+tau*1.17*t
                rad = .076*(1-.82*t)
                u = side*(.117+rad*cos(b))
                h = .096+rad*sin(b)
                trace.append(polar(x,y,a+u/r,r+.061-.019*t,z+h))
                sizes.append(.019-.012*t)
            tube(trace, sizes, calcite, 8 if quality==2 else 5)
            if quality==2:
                sphere(trace[-1],.012,brass,8,4)


def rose(x,y,a,r,z,quality,enamel):
    """The central stone extends through the bronze plate into the neck."""
    def face(u,d,h):
        return turn(x,y,a,u,r+d,z+h)
    axis = (cos(a),sin(a),0)
    n = 28 if quality==2 else 16
    cyl(face(0,-.165,0),face(0,.002,0),.073,bronze,n,.127)
    if quality==2:
        # Turned shoulders lock the casting to the column.
        for d,radius,m in ((-.103,.094,patina),(-.081,.102,brass),
                           (-.039,.118,bronze)):
            torus(face(0,d,0),radius,.009,m,n,5,axis)
    cyl(face(0,0,0),face(0,.025,0),.124,patina,n,.102)
    torus(face(0,.011,0),.117,.009,brass,n,6,axis)
    for j in range(12):
        b = j*pi/6
        # Spoon-shaped petals with narrow curled ends.
        def p(t,w,d):
            return face(cos(b)*t-sin(b)*w,d,sin(b)*t+cos(b)*w)
        edge = [p(u,w,d) for u,w,d in ((.023,0,.027),(.077,-.019,.025),
                  (.102,-.014,.021),(.121,0,.014),(.102,.014,.021),(.077,.019,.025))]
        apex = p(.081,0,.053)
        for u,v in zip(edge,edge[1:]+edge[:1]):
            tri(u,v,apex,brass if j%2 else calcite)
        if quality==2:
            sphere(p(.119,0,.019),.009,gold,7,3)
    cyl(face(0,0,0),face(0,.048,0),.046,brass,n,.039)
    sphere(face(0,.041,0),.037,enamel,n//2,n//4)
    if quality==2:
        torus(face(0,.051,0),.037,.005,gold,20,5,axis)


def link(centre,tangent,side,pitch,metal):
    """Elliptical wire, with alternating axes for interlocking neighbors."""
    wire = [add(add(centre,mul(tangent,c*pitch*.674)),mul(side,s*pitch*.352))
            for c,s in ring(12)]
    tube(wire,pitch*.078,metal,5,True)


def drop(x,y,a,r,z,enamel):
    """Pear-shaped votive drops with a channeled cage."""
    p = polar(x,y,a,r,z)
    # The last chain link is horizontal. Thread the eye through its
    # short axis, with the crown of the eye above the chain.
    eye = add(p,(0,0,-.011))
    torus(eye,.029,.006,brass,16,5,(-sin(a),cos(a),0))
    profile = [(.002,-.231),(.012,-.218),(.012,-.205),(.024,-.201),
               (.029,-.194),(.043,-.166),(.049,-.146),(.047,-.125),
               (.035,-.106),(.015,-.086),(.018,-.077),(.028,-.074),
               (.024,-.061),(.013,-.058),(.009,-.037)]
    lathe(p,profile,[brass,bronze,brass,gold,enamel,enamel,enamel,
                     enamel,enamel,bronze,brass,brass,bronze,brass],16)
    for j in range(7):
        line = []
        for i,(rad,h) in enumerate(profile[3:12]):
            b = a + j*tau/7 + .05*i
            line.append(polar(p[0],p[1],b,rad+.001,z+h))
        tube(line,.004,bronze if j%2 else brass,5,caps=False)
    sphere(add(p,(0,0,-.228)),.008,gold,8,4)
    sphere(add(p,(0,0,-.037)),.010,bronze,8,4)


def wreath_leaf(root,tangent,side,out,w,rng):
    """One pressed olive leaf. An angled fold catches the skylight."""
    size = rng.uniform(.87,1.22)
    tip = mul(add(mul(tangent,.112),mul(side,w)),size)
    rows = []
    for t,b,d in [(0,.18,0),(.32,.89,.018),(.6,1,.028),(.86,.61,.035),(1,.073,.043)]:
        centre = add(add(root,mul(tip,t)),mul(out,d))
        rows.append([add(centre,mul(side,-.023*b)),add(centre,mul(out,.013*b)),
                     add(centre,mul(side,.023*b))])
    strip(rows,rng.choice((patina,bronze,bronze,brass)))


def festoon(x,y,a,rng,quality,enamel):
    """Two suspended swags in each quadrant.

    The heavier upper cable carries a paired laurel. Below it a second
    chain takes the weight of the votive drop. Resample the catenary by
    distance so its links interlock at the steep parts as well as the dip.
    """
    top = 4.869
    reach = rng.uniform(.416,.539)
    def path(t,depth):
        s = 2*t-1
        u = .416*s
        # A shallow bow in plan clears the ribs of the stone neck.
        r = .416 + .119*(1-s*s)
        h = top-depth*(cosh(1.42)-cosh(1.42*s))/(cosh(1.42)-1)
        return turn(x,y,a,u,r,h)
    def frame(t,depth):
        p = path(t,depth)
        tangent = norm(sub(path(t+.0001,depth),path(t-.0001,depth)))
        out = norm((p[0]-x,p[1]-y,0))
        side = norm(cross(out,tangent))
        return p,tangent,side,cross(tangent,side)
    def equal_steps(depth,n):
        samples = [path(i/192,depth) for i in range(193)]
        dist = [0.]
        for p,q in zip(samples,samples[1:]):
            dist.append(dist[-1]+length(sub(p,q)))
        pitch = dist[-1]/n
        points = []
        j = 0
        for k in range(n+1):
            while j<191 and dist[j+1]<k*pitch:
                j += 1
            points.append((j+(k*pitch-dist[j])/(dist[j+1]-dist[j]))/192)
        return points,pitch
    # Twisted pair cast in two alloys, with a binding down the centre.
    n = [10,33,96][quality]
    ts,_ = equal_steps(reach,n)
    centre,copper,ridge = [],[],[]
    for i,t in enumerate(ts):
        p,tangent,side,out = frame(t,reach)
        centre.append(p)
        if quality==2:
            b = tau*12*i/n
            d = add(mul(side,.014*cos(b)),mul(out,.014*sin(b)))
            copper.append(add(p,d))
            ridge.append(sub(p,d))
    if quality==2:
        tube(copper,.015,bronze,6,caps=False)
        tube(ridge,.015,brass,6,caps=False)
    else:
        tube(centre,.026,bronze,6,caps=False)
    if quality:
        ts,_ = equal_steps(reach,24 if quality==2 else 16)
        for i,t in enumerate(ts[1:-1],1):
            p,tangent,side,out = frame(t,reach)
            if t>.5:
                tangent = mul(tangent,-1)
            for sign in (-1,1):
                if rng.random()>.066:
                    wreath_leaf(p,tangent,side,out,sign*.066,rng)
            if quality==2 and i%3==0:
                sphere(add(p,mul(out,.029)),.015,brass,7,4)
        torus(polar(x,y,a,.535,top-reach),.031,.008,gold,16,6,
              (-sin(a),cos(a),0))
    depth = reach+.254
    if quality==2:
        ts,pitch = equal_steps(depth,30)
        for j,t in enumerate(ts):
            p,tangent,side,out = frame(t,depth)
            link(p,tangent,out if j%2 else side,pitch,brass if j%4 else bronze)
        if rng.random()>.11:
            drop(x,y,a,.535,top-depth-.004,enamel)
    else:
        tube([path(i/14,depth) for i in range(15)],.009,brass,5,caps=False)
        sphere(path(.5,depth),(.029,.029,.078),brass,7,4)
    if quality:
        rose(x,y,a-pi/4,.591,top,quality,enamel)
    else:
        cyl(polar(x,y,a-pi/4,.455,top),polar(x,y,a-pi/4,.619,top),.105,
            bronze,8,.084)


def coil(x,y,a,side,quality):
    """A narrow inlaid ribbon follows each existing Ionic helix."""
    trace = []
    n = 46 if quality==2 else 24
    for i in range(n+1):
        t = i/n
        b = pi-2.66*pi*t
        radius = .183*(1-.83*t)
        trace.append(turn(x,y,a,side*(.49+radius*cos(b)),
                          .742-.056*(1-t)**5,6.107+radius*sin(b)))
    tube(trace,[.010-.003*j/n for j in range(n+1)],brass,
         6 if quality==2 else 4)
    if quality==2:
        centre = turn(x,y,a,side*.49,.759,6.107)
        sphere(centre,.021,malachite,10,5)
        torus(centre,.021,.005,gold,16,5,(cos(a),sin(a),0))


def capital(x,y,rng,quality):
    """Carved bead-and-reel, with gilt pins and corroded clamps."""
    if not quality:
        return
    for k in range(4):
        a = k*pi/2
        def point(u,r,z):
            return turn(x,y,a,u,r,z)
        for side in (-1,1):
            coil(x,y,a,side,quality)
        box(point(0,.894,6.532),(.028,1.682,.086),cut,a,bevel=.004)
        if quality==2:
            for z in (6.489,6.574):
                box(point(0,.904,z),(.028,1.698,.013),brass,a,bevel=.004)
        for i in range(15):
            u = .110*(i-7)
            if rng.random() > .068:
                rad = (.047,.032,.032) if k%2 else (.032,.047,.032)
                sphere(point(u,.911,6.531),rad,calcite,
                       10 if quality==2 else 6,5 if quality==2 else 3)
            if i<14 and quality==2:
                p = point(u+.055,.908,6.531)
                axis = (-sin(a),cos(a),0)
                cyl(add(p,mul(axis,-.007)),add(p,mul(axis,.007)),
                    .035,bronze,10)
                torus(p,.034,.005,brass,10,4,axis)
        if quality == 2:
            # Tiny clamps laid over the abacus corners.
            for side in (-1,1):
                u = side*.805
                box(point(u,.851,6.430),(.032,.067,.067),bronze,a,.009)
                sphere(point(u,.866,6.430),.018,brass,8,4)


def pillar(x,y,quality):
    rng = Random(25191+x*357+y)
    porphyry = abs(y)==12 and abs(x) in (4,20)
    body = red if porphyry else jade if abs(x)==12 else travertine
    enamel = lapis if porphyry or x*y<0 else malachite
    plinth(x,y,rng,quality)
    if quality:
        cable(x,y,.798,.598,21,.016,quality,(patina,calcite,brass))
    cuff(x,y,1.042,.573,20,quality,rng,enamel)
    anthemion(x,y,.516,1.106,1,quality,rng,body)
    cuff(x,y,4.873,.480,16,quality,rng,enamel)
    anthemion(x,y,.428,4.812,-1,quality,rng,travertine)
    for k in range(4):
        festoon(x,y,k*pi/2,rng,quality,enamel)
    if quality==2:
        cable(x,y,5.133,.447,18,.013,quality,(brass,bronze,bronze))
    capital(x,y,rng,quality)


def grade(x,y):
    # Processional route from the door, around the skiff and into the
    # four bays encircling the armillary. No frame-dependent geometry.
    if abs(x)==4 and y in (-12,-4,4,36,44):
        return 2
    if (x,y) in ((-4,-20),(-12,-12),(-12,-20)):
        return 2
    if abs(x)==4 and y in (-28,-20,12,20,28):
        return 1
    if abs(x)==12 and y in (-12,-4,4,12,36,44):
        return 1
    if abs(x) <= 20 and -28<=y<=44:
        return 0
    return -1


def build():
    for x in range(-20,21,8):
        for y in range(-28,45,8):
            quality = grade(x,y)
            if quality>=0:
                pillar(x,y,quality)

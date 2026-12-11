"""Fontana delle Ore. All dimensions in metres.

The day ring tilts with the axis of the sun. Its inscribed tablets turn with
the local tangent so the numbers read from left to right on the near side.
Six lion masks are built in outwards-facing frames around the tazza.
"""
from random import Random
from world.geo import *

VENTS = tuple(-pi/2 + i*pi/3 for i in range(6))
IMPACTS = tuple((3.64*cos(a), 3.64*sin(a), 0.) for a in VENTS)

O, X, Y, Z = (0.,0.,0.), (1.,0.,0.), (0.,1.,0.), (0.,0.,1.)
honey = mat('stone','#ccac80')
travertine = mat('stone','#dec19a')
cream = mat('marble','#f3d9b4')
verde = mat('marble','#376460')
pavonazzo = mat('marble','#a65d44')
basalt = mat('granite','#332e2b')
bronze = mat('bronze','#90714e')
verdigris = mat('bronze','#46877b')
deep = mat('bronze','#225852')
gilt = mat('brass','#de953a')
gold = mat('gold','#ffc658')
pale = mat('gold','#ffdc88')
lapis = mat('ceramic','#145476')
ivory = mat('ceramic','#ffdfb6')
shadow = mat('plain','#171815')
stream = mat('water','#c2ecdf')


def frame(o, u, v, w):
    def p(x=0., y=0., z=0.):
        return (o[0]+x*u[0]+y*v[0]+z*w[0], o[1]+x*u[1]+y*v[1]+z*w[1],
                o[2]+x*u[2]+y*v[2]+z*w[2])
    return p


def xy(a, r=1., z=0.):
    return (r*cos(a), r*sin(a), z)


def turned(p, profile, m, n=96, warp=None, smooth=False):
    """Turn a profile in a given frame, optionally fluting each section."""
    vs, fs = [], []
    for j, (r,z) in enumerate(profile):
        for i in range(n):
            a = i*tau/n
            d = r if not warp else warp(j,a,r)
            vs.append(p(*xy(a,d,z)))
            if j:
                k = n*j+i
                l = n*j+(i+1)%n
                fs.append((k-n,l-n,l,k))
    mesh(vs,fs,[s for s in m for _ in range(n)] if isinstance(m,list) else m,smooth=smooth)


def oval(p, mid, scale, m, slope=0., n=12, k=7):
    """Ovoid, tilted in the x,z plane of the face."""
    a,b,c = mid
    rx,ry,rz = scale
    def vertex(x,y,z):
        x,z = rx*x,rz*z
        return p(a+x*cos(slope)+z*sin(slope), b+ry*y, c-x*sin(slope)+z*cos(slope))
    vs = [vertex(0,0,-1)]
    for j in range(1,k):
        for i in range(n):
            t,u = j*pi/k,i*tau/n
            vs.append(vertex(*xy(u,sin(t),-cos(t))))
    vs.append(vertex(0,0,1))
    fs = []
    for i in range(n):
        a,b = i+1, 1+(i+1)%n
        fs.append((0,b,a))
        for _ in range(k-2):
            fs.append((a,b,b+n,a+n))
            a,b = a+n,b+n
        fs.append((a,b,len(vs)-1))
    mesh(vs,fs,m,smooth=True)


def bead(center, radius, m, n=12, rings=6):
    # A single pole vertex at each end avoids collapsed triangles at
    # sub-centimetre scales after conversion to the renderer's float32.
    scale = radius if isinstance(radius,tuple) else (radius,)*3
    oval(frame(center,X,Y,Z),O,scale,m,n=n,k=rings)


def leaf(samples, side, normal, width, m, vein=None):
    """Carved blade with a raised keel and undercut edges on a curved spine."""
    vs,fs,ridge = [],[],[]
    for i,v in enumerate(samples):
        t = i/(len(samples)-1)
        w = width * (.04 + sin(pi*t)**.68) * (1.18-.38*t)
        offsets = [(-1.,0),(-.58,.22),(0,.55),(.58,.22),(1.,0),(0,-.36)]
        for j,(x,z) in enumerate(offsets):
            a = add(v,add(mul(side,w*x),mul(normal,w*z)))
            vs.append(a)
            if j==2:
                ridge.append(a)
            if i:
                k = i*6+j
                l = i*6+(j+1)%6
                fs.append((k-6,l-6,l,k))
    fs.extend([(5,4,3,2,1,0),tuple(range(len(vs)-6,len(vs)))])
    mesh(vs,fs,m,smooth=True)
    if vein:
        tube(ridge,width*.058,vein,n=5)


def wedge(a,b,profile,m,n=5):
    """A closed, individually cut radial voussoir for steps and coping."""
    vs,fs = [],[]
    s = len(profile)
    for i in range(n+1):
        for j,(r,z) in enumerate(profile):
            vs.append(xy(a+(b-a)*i/n,r,z))
            if i:
                u,v = s*i+j, s*i+(j+1)%s
                fs.append((u-s,u,v,v-s))
    fs.extend([tuple(range(s)),tuple(range(len(vs)-1,len(vs)-s-1,-1))])
    mesh(vs,fs,m)


def island(rng):
    for k,(r,z,n) in enumerate([(3.25,.075,32),(2.93,.245,28),(2.61,.415,24)]):
        h = -.36 if not k else z-.183
        # The next course covers the inside joints.
        lathe(O,[(r-.014,h),(r-.014,z-.007),(r-.48,z-.007)],basalt,128)
        for i in range(n):
            a = (i+k*.465)*tau/n
            b = a+tau/n
            top = z+rng.uniform(-.002,.003)
            edge = r+rng.uniform(-.007,.003)
            profile = [(edge,h),(edge,top-.037),(edge-.012,top-.014),
                       (edge-.03,top),(r-.467,top),(r-.467,h)]
            wedge(a+.0014,b-.0014,profile,
                  mat('stone',rng.choice(['#c6a889','#d7b68d','#d5b68f','#c6a477','#bca487'])))
    cyl((0,0,-.2),(0,0,.409),2.235,basalt,n=144)
    # Radial opus sectile pavement. The two halves of each compass point
    # alternate green serpentine, pale marble and burnt red porphyry.
    for i in range(24):
        a,d = i*tau/24,pi/24
        z = .416
        l,r = xy(a-d,1.18,z),xy(a+d,1.18,z)
        A,B = xy(a-d,1.967,z),xy(a+d,1.967,z)
        tip = xy(a,1.958 if i%2==0 else 1.74,z)
        foot = xy(a,1.164,z)
        tri(l,foot,tip,cream)
        tri(foot,r,tip,pavonazzo if i%2 else honey)
        tri(l,tip,A,verde)
        tri(r,B,tip,verde)
        if i%2:
            tri(A,tip,B,verde)
        for j in range(4):
            q = a-d + j*d/2
            wedge(q+.002,q+d/2-.002,[(1.968,.408),(1.968,.416),(2.09,.416),(2.09,.408)],
                  cream if j%2 else basalt,1)
    for r in (1.19,1.96,2.1,2.19):
        torus((0,0,.412),r,.009,gilt,144,6)
    lathe(O,[(2.09,.412),(2.19,.412)],pavonazzo,n=144)


def tazza():
    # Turned marble plinth and stem
    lathe(O,[(1.22,.406),(1.22,.47),(1.19,.49),(1.12,.49),(1.12,.535),
             (1.075,.57),(.95,.57),(.92,.59),(.91,.635),(.86,.64),(.85,.67),
             (.81,.69),(.78,.70),(.75,.72),(.68,.77),(.64,.82),(.61,.885),(.595,.98),
             (.61,1.02),(.66,1.06),(.70,1.07),(.72,1.095),(.74,1.15),(.8,1.19),(.8,1.3)],
          [honey,travertine,travertine,verde,verde,verde,gilt,gilt,cream,verde,
           cream,cream,cream,cream,cream,cream,cream,cream,cream,cream,gilt,gilt,honey,honey],n=112)
    for z,r,w,m in [(.50,1.113,.016,gilt),(.648,.861,.035,cream),(.69,.78,.024,gilt),
                    (.95,.599,.026,bronze),(1.00,.601,.014,gold),(1.12,.716,.03,cream),
                    (1.23,.81,.051,cream),(1.29,.87,.023,gilt)]:
        torus((0,0,z),r,w,m,104,8)
    for i in range(28):
        a = i*tau/28
        leaf([xy(a,r,z) for r,z in [(.98,.556),(.98,.601),(.895,.663),(.782,.74),
                                    (.723,.804),(.68,.869),(.64,.92),(.61,.943)]],
             xy(a+pi/2),xy(a),.081,cream)
    # The radial flutes die away at the rim.
    levels = [(.715,1.15),(.832,1.245),(.99,1.33),(1.19,1.398),(1.35,1.465),
              (1.52,1.552),(1.673,1.658),(1.792,1.766),(1.877,1.88),
              (1.925,1.955),(1.935,2.015),(1.913,2.086)]
    def ribs(i,a,r):
        return r+(.038*cos(36*a)-.01*cos(72*a))*sin(pi*i/(len(levels)-1))
    turned(frame(O,X,Y,Z),levels,travertine,288,ribs,True)
    # Rows of deeply carved lotus petals, each following the underside
    for i in range(36):
        a = i*tau/36
        leaf([xy(a,r,z) for r,z in [(.867,1.24),(1.04,1.305),(1.21,1.374),
                                    (1.392,1.45),(1.58,1.556),(1.74,1.68),
                                    (1.851,1.797),(1.902,1.89),(1.92,1.965)]],
             xy(a+pi/2),norm(add(xy(a),(0.,0.,-.83))),.107,cream, honey)
    lathe(O,[(1.9,1.944),(1.96,1.973),(1.985,2.015),(1.965,2.054),(1.99,2.096),
             (1.99,2.246),(2.035,2.28),(2.06,2.319),(2.06,2.369),(2.03,2.398),
             (1.91,2.398),(1.878,2.372),(1.815,2.114),(.23,2.114)],
          [travertine,cream,cream,gilt,verde,gilt,cream,cream,cream,cream,cream,travertine,honey],n=144)
    for z,r,w,m in [(1.935,1.915,.026,gilt),(2.061,1.97,.016,gold),(2.268,2.023,.018,gold),
                    (2.34,2.052,.014,gilt),(2.398,1.956,.008,gold)]:
        torus((0,0,z),r,w,m,144,7)
    for i in range(72):
        if i%12 in (0,1,11):
            continue
        a = i*tau/72
        p = frame(xy(a,1.995,2.17),xy(a+pi/2),xy(a),Z)
        v = [p(0,0,.068),p(.082,0,0),p(0,0,-.068),p(-.082,0,0)]
        for j in range(4):
            tri(v[j-1],v[j],p(0,.026,0),gilt if j%2 else gold)
        oval(p,(0,.022,0),(.026,.017,.026),lapis,n=8,k=4)
    # Ring waves interfere with the six inward-moving waves from the
    # intake mouths. The animated fine-scale capillaries are in the shader.
    vs,fs = [],[]
    n = 152
    for j in range(57):
        r = .55+j*.024
        for i in range(n):
            a = tau*i/n
            x,y,_ = xy(a,r)
            h = .0037*sin(31*r+.41*sin(4*a))+.0027*sin(18*x+7*y)+.0023*cos(22*y-6*x)
            for b in VENTS:
                d = hypot(x-1.869*cos(b),y-1.869*sin(b))
                h += .009*sin(39*d)/(1+27*d*d)
            vs.append((x,y,2.346+h))
            if j:
                u,v = j*n+i,j*n+(i+1)%n
                fs.append((u-n,u,v,v-n))
    mesh(vs,fs,stream,smooth=True)


def mask(a):
    # The lion's coordinates are across the face, out from the wall, up.
    p = frame(xy(a,1.976,2.30),xy(a+pi/2),xy(a),Z)
    oval(p,(0,.034,.023),(.318,.083,.351),deep,n=20,k=12)
    oval(p,(0,.118,.089),(.212,.129,.211),bronze,n=22,k=14)
    # Serrated mane with rolled tips. Each has a raised central ridge.
    for i in range(22):
        b = tau*i/22
        def curl(t):
            r = .168+.234*t+.05*sin(i*1.7)*t
            c = b + .13*t + .084*sin(t*tau)
            return p(r*cos(c),.093+.017*cos(i*4)+.036*cos(7*t),r*1.1*sin(c)+.024)
        leaf([curl(j/9) for j in range(10)],
             add(mul(xy(a+pi/2),-sin(b)),mul(Z,cos(b))),xy(a),
             .054,verdigris if i%4==0 else bronze,gilt if i%4==0 else None)
        if sin(b)<-.95:
            continue
        # A second, smaller tier emerges from under the cheek and brow.
        leaf([p(r*cos(t),d,r*sin(t)+.05) for r,d,t in
              [(.144,.163,b),(.182,.173,b),(.211,.163,b+.042),
               (.24,.154,b+.125),(.272,.142,b+.17),(.304,.13,b+.14),
               (.325,.124,b+.105)]],
             add(mul(xy(a+pi/2),-sin(b)),mul(Z,cos(b))),xy(a),
             .033,bronze,gilt if i%3==0 else None)
    for s in (-1,1):
        oval(p,(.175*s,.104,.225),(.069,.052,.082),bronze,.69*s)
        oval(p,(.18*s,.145,.228),(.044,.018,.055),deep,.69*s)
        # Cheek, socket, eye and brow
        oval(p,(.107*s,.18,.044),(.082,.052,.099),bronze,.63*s)
        oval(p,(.091*s,.222,.155),(.057,.017,.032),deep,-.29*s)
        oval(p,(.091*s,.235,.154),(.032,.011,.013),gilt,-.29*s)
        oval(p,(.089*s,.243,.154),(.010,.006,.012),basalt,n=8,k=5)
        tube([p(x*s,y,z) for x,y,z in
              [(.013,.236,.153),(.044,.249,.169),(.08,.247,.179),
               (.112,.236,.196),(.137,.224,.195),(.16,.211,.174),(.197,.162,.126)]],
             [.022,.025,.022,.028,.023,.016,.005],bronze,n=10)
        tube([p(x*s,y,z) for x,y,z in
              [(.046,.239,.14),(.078,.239,.129),(.105,.235,.132),
               (.14,.219,.146),(.174,.187,.134)]],
             [.007,.011,.013,.008,.003],bronze,n=7)
        for i in range(3):
            leaf([p(s*(x+i*.031),y-i*.01,z-i*.008) for x,y,z in
                  [(.008,.225,.171),(.011,.248,.197),(.023,.229,.228),
                   (.038,.214,.252),(.041,.185,.273),(.036,.16,.315)]],
                 xy(a+pi/2),xy(a),.024,bronze)
        oval(p,(.063*s,.239,.045),(.073,.052,.056),bronze,-.15*s)
        for j in range(3):
            for i in range(3):
                oval(p,(s*(.071+.017*i+.004*(j%2)),.288-.003*i,.065-j*.017),
                     (.005,.005,.004),deep,n=6,k=4)
        oval(p,(.046*s,.293,.101),(.019,.012,.014),deep,.4*s,n=10)
    oval(p,(0,.24,.159),(.043,.04,.083),bronze)
    oval(p,(0,.278,.102),(.066,.026,.027),bronze)
    # Bronze nozzle and heavy jaw ring
    oval(p,(0,.157,-.102),(.11,.071,.085),bronze)
    cyl(p(0,.15,0),p(0,.302,0),.099,bronze,n=24,r2=.081)
    cyl(p(0,.299,0),p(0,.306,0),.076,shadow,n=24)
    torus(p(0,.301,0),.08,.012,gold,28,7,xy(a))
    torus(p(0,.22,-.137),.115,.016,gilt,32,8,xy(a))


def jet(a):
    # Constant horizontal velocity with a slight upwards kick from the lip.
    # Continuity narrows the jet as it accelerates into the reservoir.
    def centre(t):
        return xy(a,2.263+1.377*t,2.3+.282*t-2.582*t*t)
    def radius(t):
        return .069*(1+((.282-5.164*t)/1.377)**2)**(-.25)
    vs,fs = [],[]
    n = 16
    for i in range(49):
        t = 1.02*i/48
        p = frame(centre(t),xy(a+pi/2),norm(xy(a,5.164*t-.282,1.377)),xy(a))
        for j in range(n):
            b = tau*j/n
            r = radius(t)*(1+.067*sin(5*b-6*t)+.047*cos(7*b+21*t)+.03*sin(113*t+b))
            vs.append(p(*xy(b,r)))
            if i:
                u,v = i*n+j,i*n+(j+1)%n
                fs.append((u-n,v-n,v,u))
    mesh(vs,fs,stream,smooth=True)
    for i in range(4):
        b = a+tau*i/4
        points,widths = [],[]
        for j in range(27):
            t = j/26
            points.append(add(centre(t),mul(xy(a+pi/2),radius(t)*cos(b+4*t)*(1+.8*t))))
            widths.append(.014+.003*sin(33*t+b))
        tube(points,widths,stream,n=5)


def votives(rng):
    wax = mat('plain','#f8d7a0')
    for j in range(6):
        a = VENTS[j]+pi/6
        p = frame(xy(a,2.296,.413),xy(a+pi/2),xy(a),Z)
        cyl(p(0,0,.001),p(0,0,.042),.17,bronze,n=28,r2=.205)
        torus(p(0,0,.043),.202,.009,gilt,28,6)
        for i,(u,v) in enumerate([(-.086,-.041),(.059,-.074),(.01,.081)]):
            r = .051 if i else .068
            h = (.284,.213,.141)[i]+rng.uniform(-.031,.031)
            lathe(p(u,v,.04),[(r,0),(r,h),(r*.85,h+.004),(.012,h-.016)],wax,16)
            for k in range(5):
                b = k*tau/5+rng.uniform(-.28,.28)
                end = h*rng.uniform(.19,.89)
                pts = [add(p(u,v,.04+z),xy(c,d)) for c,d,z in
                       [(b,r*.87,h),(b,r,h-.006),(b,r,h-.019),
                        (b+.031,r,.5*(end+h)),(b-.066,r,end)]]
                tube(pts,[.009,.008,.006,.003,.006],wax,n=6)
                bead(pts[-1],(.005,.005,.009),wax,n=6,rings=4)
            wick = p(u,v,h+.04)
            cyl(add(wick,(0,0,-.02)),add(wick,(0,0,.025)),.003,shadow,n=5)
            tube([add(wick,v) for v in [(0,0,.005),(0,0,.024),(.005,.001,.038),(.012,.006,.082)]],
                 [.008,.015,.013,.001],mat('flame','#ffbe65'),n=8)
        light(p(0,0,.326),'#ffab50',.48,.112)
        # Groups of votive coins and petals placed on the central pavement.
        coins = []
        for k in range(19):
            x,y = rng.uniform(-.41,.41),rng.uniform(-.77,-.44)
            if any(hypot(x-u,y-v)<.054 for u,v in coins):
                continue
            coins.append((x,y))
            r = rng.uniform(.017,.026)
            q = p(x,y,.0028)
            metal = rng.choice([gilt,bronze,gold])
            cyl(q,add(q,(0,0,.004)),r,metal,n=12)
            cyl(add(q,(0,0,.003)),add(q,(0,0,.0056)),r*.68,metal,n=8)
        for k in range(15):
            b,r = a+rng.uniform(-.28,.28),rng.uniform(1.42,1.90)
            u = rng.uniform(0,tau)
            leaf([add(xy(b,r,.418),xy(u,d,z)) for d,z in
                  [(0,0),(.014,.001),(.028,.004),(.043,.008),(.052,.017)]],
                 xy(u+pi/2),Z,.012,rng.choice([mat('leaf','#c75a2d'),mat('leaf','#cda04a')]))


# Celestial frame. The fixed meridian is held by the yoke and contains
# the skew polar axis. The ecliptic is carried on trunnions inside it.
C = (0.,0.,4.545)
yaw = .231
obliquity = radians(23.44)
east = xy(yaw)
back = xy(yaw+pi/2)
front = mul(back,-1)
pole = xy(yaw,sin(obliquity),cos(obliquity))
west_east = cross(back,pole)
axis = frame(C,west_east,back,pole)
sky = frame(C,east,Z,front)


def marble_yoke():
    lathe(O,[(.588,2.104),(.588,2.379),(.568,2.41),(.56,2.427),(.43,2.465),
             (.36,2.489),(.32,2.545),(.317,2.613),(.283,2.658),(.25,2.697),
             (.225,2.778),(.241,2.84),(.293,2.878),(.326,2.894),(.326,2.968),
             (.291,2.994),(.236,3.015),(.236,3.063),(.001,3.063)],
          [verde,gilt,gilt,cream,cream,cream,verde,gilt,cream,cream,cream,
           cream,gilt,bronze,gold,gilt,bronze,bronze],n=92)
    for r,z,w,m in [(.527,2.438,.02,gold),(.37,2.496,.032,gilt),
                    (.314,2.548,.022,gold),(.322,2.608,.015,gold),
                    (.263,2.866,.022,bronze),(.298,2.974,.025,gilt)]:
        torus((0,0,z),r,w,m,n=92,k=8)
    for i in range(16):
        a = i*tau/16
        leaf([xy(a,r,z) for r,z in [(.43,2.437),(.524,2.486),(.506,2.581),
                                    (.44,2.626),(.377,2.691),(.365,2.742),
                                    (.381,2.776),(.405,2.781)]],
             xy(a+pi/2),xy(a),.073,bronze,gold)
    for s in (-1,1):
        for h in (-1,1):
            # Paired scrolls spring up to meet the meridian.
            points = []
            for j in range(16):
                t = j/15
                x = .35*t**2+.48*t+.16
                y = .036+.102*(1-t)
                z = 2.602+1.049*t-1.287*t*t+.655*t**3
                points.append(sky(s*x,z-C[2],h*y))
            for j in range(21):
                t = j/20
                d = .096*(1-.79*t)
                points.append(sky(s*(.971+d*sin(5*t)),3.115-C[2]-d*cos(5*t),h*.036))
            tube(points,[.046-.031*j/(len(points)-1) for j in range(len(points))],gilt,n=8)
            tube([add(v,mul(front,h*.026)) for v in points],.008,gold,n=6)
        for j in range(3):
            leaf([sky(s*x,z-C[2]+j*.052,0) for x,z in
                  [(.232,2.778),(.338,2.826),(.459,2.854),
                   (.563,2.865),(.654,2.949),(.695,3.087)]],
                 front,Z,.079,bronze,gilt)


def meridian():
    # The outer meridian has a step each side of the enamel bed.
    profile = [(1.485,-.045),(1.506,-.059),(1.516,-.059),(1.521,-.045),
               (1.600,-.045),(1.606,-.059),(1.622,-.059),(1.636,-.043),
               (1.636,.043),(1.622,.059),(1.606,.059),(1.600,.045),
               (1.521,.045),(1.516,.059),(1.506,.059),(1.485,.045),(1.485,-.045)]
    turned(sky,profile,[gilt,gold,gilt,deep,gilt,gold,gilt,bronze,
                        gilt,gold,gilt,deep,gilt,gold,gilt,gilt],n=192)
    for i in range(360):
        a = i*tau/360
        width = .0032 if i%5==0 else .0012
        outer = 1.595 if i%5==0 else 1.568 if i%2==0 else 1.551
        for sign in (-1,1):
            quad(*(sky(*xy(b,r,sign*.046)) for b,r in
                   [(a-width,1.523),(a+width,1.523),(a+width,outer),(a-width,outer)]),
                 pale if i%5==0 else gilt)
    for i in range(24):
        a = i*tau/24
        r = 1.56
        for s in (-1,1):
            center = sky(*xy(a,r,.046*s))
            torus(center,.044,.01,gold,n=16,k=6,normal=front)
            bead(center,.042,lapis if i%3==0 else gilt,n=10,rings=6)
        if i%6==0 and i!=18:
            # Framed directional fleurons.
            p = frame(sky(*xy(a,1.625)),sub(sky(*xy(a+pi/2)),C),
                      front,sub(sky(*xy(a)),C))
            for k in (-1,1):
                leaf([p(k*x,0,z) for x,z in [(0,.02),(.051,.035),(.098,.086),
                                                (.093,.129),(.081,.167),(.052,.182)]],
                     front,sub(sky(*xy(a)),C),.047,gilt)
            oval(p,(0,0,.066),(.084,.072,.089),bronze,n=16,k=8)
            oval(p,(0,.054,.072),(.043,.026,.059),lapis)
            leaf([p(0,0,z) for z in [.093,.128,.16,.19,.215,.247,.302]],
                 sub(sky(*xy(a+pi/2)),C),front,.046,gold,pale)
        # Rivets on the cylindrical outer face
        for d in (-.03,.03):
            bead(sky(*xy(a+d,1.635)),.021,gold,n=8,rings=4)
    for s in (-1,1):
        # Polar bearings and acorn finials
        def spindle(x,y,z):
            return axis(x,s*y,s*z)
        profile = [(.034,0),(.034,.65),(.025,.69),(.025,1.21),
                   (.052,1.24),(.062,1.284),(.062,1.363),(.044,1.385),
                   (.044,1.458),(.091,1.48),(.103,1.514),(.103,1.641),
                   (.106,1.657),(.089,1.673),(.055,1.68),(.039,1.711),
                   (.048,1.734),(.055,1.766),(.023,1.825),(.001,1.873)]
        turned(spindle,profile,[gold,gilt,bronze,gold,gilt,deep,gilt,
                                gold,gold,gilt,bronze,gilt,pale,gilt,gold,gilt,gold,gilt,gold],n=36)
        for d,r,m in [(1.275,.062,gold),(1.361,.06,gold),(1.488,.093,gilt),
                      (1.635,.103,gold),(1.711,.04,pale)]:
            torus(spindle(0,0,d),r,.012,m,24,7,pole)


def day_ring():
    # Raised bronze Roman hours backed by turquoise enamel. Twelve stations
    # begin a quarter sector to one side of the nearest orbit crossing.
    rr = 1.383
    profile = [(rr-.049,-.129),(rr,-.129),(rr+.008,-.106),(rr,-.096),
               (rr,.096),(rr+.008,.106),(rr,.129),(rr-.049,.129),(rr-.049,-.129)]
    turned(axis,profile,[gilt,gold,gilt,deep,gilt,gold,gilt,verdigris],n=192)
    for s in (-1,1):
        torus(axis(0,0,s*.119),rr,.012,pale,156,7,pole)
        torus(axis(0,0,s*.101),rr,.005,gold,156,6,pole)
        torus(axis(0,0,s*.101),rr-.05,.008,gilt,156,6,pole)
    roman = ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII']
    shapes = {'I':[(0,.069,0,-.069),(-.019,.069,.019,.069),(-.019,-.069,.019,-.069)],
              'V':[(-.046,.069,0,-.069),(.046,.069,0,-.069),(-.062,.069,-.032,.069),(.032,.069,.062,.069)],
              'X':[(-.045,.069,.045,-.069),(.045,.069,-.045,-.069),
                   (-.061,.069,-.028,.069),(.028,.069,.061,.069),
                   (-.061,-.069,-.028,-.069),(.028,-.069,.061,-.069)]}
    for i,text in enumerate(roman):
        a = -pi/2+(i-5)*tau/12
        def p(x,y,z):
            return axis(*xy(a+x/rr,rr+y,z))
        widths = [.077 if c=='I' else .143 for c in text]
        x = -.5*sum(widths)
        for c,h in zip(text,widths):
            x += h*.5
            for j,(u,v,r,s) in enumerate(shapes[c]):
                cyl(p(x+u,.008,v),p(x+r,.008,s),.013 if j==0 else .008,pale,n=7)
            x += h*.5
        for s in (-1,1):
            u,v = s*.263, s*.227
            leaf([p(q,.004,z) for q,z in [(v,0),(u,-.025),(u+s*.04,0),(u,.026),(v,0)]],
                 pole,sub(p(0,1,0),p(0,0,0)),.011,gold)
        station = p(rr*pi/12,.003,0)
        outwards = norm(sub(station,C))
        torus(station,.059,.012,gold,n=20,k=6,normal=outwards)
        bead(station,.055,lapis,n=12,rings=7)


def sun():
    # Convex metal sun with two sets of hand-cut, folded rays.
    bead(C,.335,gold,n=48,rings=24)
    torus(C,.338,.036,gilt,n=80,k=10,normal=front)
    for s in (-1,1):
        torus(sky(0,0,.107*s),.311,.018,pale,80,8,front)
        torus(sky(0,0,.142*s),.297,.009,gilt,64,7,front)
        for i in range(30):
            bead(sky(*xy(i*tau/30,.33,s*.041)),.021,pale,n=8,rings=5)
        # A compass rose chased into the curved face of the gilded orb.
        def raised(r,a,lift):
            return sky(*xy(a,r,s*(sqrt(.335**2-r*r)+lift)))
        for i in range(16):
            a = i*tau/16
            reach = .253 if i%2==0 else .156
            rows = []
            for j in range(10):
                t = j/9
                r = .044+t*(reach-.044)
                w = .19*(1.-t)+.002
                rows.append([raised(r,a-w,.002),raised(r,a,.011-.008*t),raised(r,a+w,.002)])
                if j:
                    u,v = rows[-2:]
                    quad(u[0],v[0],v[1],u[1],pale)
                    quad(u[1],v[1],v[2],u[2],gilt)
            if i%2:
                bead(raised(.206,a,.002),.012,lapis,n=8,rings=4)
        torus(sky(0,0,.331*s),.051,.012,pale,32,8,front)
        bead(sky(0,0,.327*s),.047,lapis,n=16,rings=9)
    for i in range(32):
        a = i*tau/32
        reach = .26 if i%4==0 else .19 if i%2==0 else .112
        vs,fs = [],[]
        for j in range(9):
            t = j/8
            r = .357+t*reach
            u = a + (.047*sin(6.7*t) if i%2 else 0)
            w = .096*(1.-t)**1.25+.002
            for k,(b,d) in enumerate([(u-w,0),(u,w*.41),(u+w,0),(u,-w*.41)]):
                vs.append(sky(*xy(b,r,d)))
                if j:
                    h,l = j*4+k,j*4+(k+1)%4
                    fs.append((h-4,l-4,l,h))
        mesh(vs,fs,[gold if j%2 else pale for j in range(len(fs))])


def trunnion(direction, inner, outer):
    """A pair of pivots, on the line where two orbital planes intersect."""
    for sign in (-1,1):
        def point(r):
            return add(C,mul(direction,sign*r))
        cyl(point(inner),point(outer),.017,bronze,n=12)
        for r in (inner+.019,outer-.023):
            cyl(point(r-.012),point(r+.012),.029,gilt,n=16)
            torus(point(r),.029,.005,pale,n=16,k=5,normal=direction)
        bead(point((inner+outer)*.5),.024,gold,n=12,rings=6)


def orbits(motions):
    from world import geo
    # Two narrow meridians, the lunar orbit, and its orbiting bodies.
    meridians = []
    for i,a in enumerate((.77,2.07)):
        u = add(mul(west_east,cos(a)),mul(back,sin(a)))
        w = cross(u,pole)
        f = frame(C,u,pole,w)
        r = 1.269-i*.089
        meridians.append((w,r))
        trunnion(u,r-.021,1.353)
        turned(f,[(r-.033,-.027),(r-.011,-.027),(r,-.017),
                  (r,.017),(r-.011,.027),(r-.033,.027),(r-.033,-.027)],
               [gilt,gold,bronze,gold,gilt,gilt],n=140)
        for j in range(16):
            if j%4:
                bead(f(*xy(j*tau/16,r)),.031,gold,n=8,rings=5)
    for i,(r,a,b,t,d,m) in enumerate([(.789,-.61,-.39,-2.61,.083,lapis),
                                     (1.011,.75,.32,-.09,.124,ivory)]):
        u = xy(b)
        w = xy(b-pi/2,sin(a),cos(a))
        v = cross(w,u)
        f = frame(C,u,v,w)
        torus(C,r,.016,gold,n=128,k=8,normal=w)
        if i:
            normal,limit = meridians[-1]
            trunnion(norm(cross(w,normal)),r,limit-.014)
            trunnion(norm(cross(w,inner_plane)),inner_radius,r)
        else:
            inner_plane,inner_radius = w,r
        start = geo.count
        planet = f(*xy(t,r))
        bead(planet,d,m,n=24,rings=12)
        torus(planet,d,.009,gold,n=36,k=6,normal=pole)
        for s in (-1,1):
            cyl(add(planet,mul(pole,s*d*.98)),add(planet,mul(pole,s*d*1.21)),.012,gilt,n=8)
            bead(add(planet,mul(pole,s*d*1.26)),.014,gold,n=8,rings=5)
        stud = f(*xy(t+pi,r))
        bead(stud,d*.48,bronze,n=12,rings=6)
        torus(stud,d*.48,.009,gold,n=24,k=6,normal=w)
        motions.append((start,geo.count,*w, (.74,-.45)[i]))


def build():
    rng = Random(1582)
    island(rng)
    tazza()
    for a in VENTS:
        mask(a)
        jet(a)
    votives(rng)
    marble_yoke()
    meridian()
    sun()
    # The entire inner cage is carried by the two polar bearings.
    # Each satellite and its counterweight turns in its own local orbital plane.
    from world import geo
    start = geo.count
    day_ring()
    motions = []
    orbits(motions)
    with open('out/fountain.drive','w') as f:
        print(start,geo.count,*pole,.133,file=f)
        for group in motions:
            print(*group,file=f)

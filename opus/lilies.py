"""Marsh gardens in the wet seams of the cistern.

Scale in metres. The stone ledges catch clumps of rhizomes, with taller
growth against the piers and a loose drift of Nymphaea out in the current.
There are three scales of detail, from the broken silhouettes of the rushes
through folded blades and pinnae to the seeds in an open lotus.
"""
from random import Random

from world.geo import *
from world.garden import clear


def foliage(*colors):
    return tuple(mat('leaf', color) for color in colors)


def tint(m, scale):
    return (m[0], *rgb(mul(m[1:], scale)))


RUSH = foliage('557446', '678645', '728345', '838a3e', '47714e', '789450', '547748')
STRAW = foliage('9e8346', 'b19b60', 'b28848', 'b6a95c', '927548')
PADS = foliage('638951', '3b7653', '759759', '507647', '879646', '427257', '648254')
YOUNG = foliage('a58942', '869244', 'ab7948', '846544')
FERN = foliage('668c47', '789e43', '638d52', '8ca446', '4c824e', '839f51')
MIDRIB, RHIZOME, GREEN, HOOD = foliage('a0a657', '6f532c', '7b964d', '3f653e')
SILK, POLLEN, OCHRE = foliage('ffec9e', 'ffc639', 'df8c33')
SPATHE = foliage('556331', '8b894a', '899051', 'a29454')
BLOOMS = (
    foliage('d59743', 'fac98a', 'ffeab4', 'fff3d4', 'fffce5', 'fffdf2'),
    foliage('cf785e', 'f4b597', 'ffdad3', 'ffefea', 'fff9ef', 'fffcee'),
    foliage('df8740', 'ffd267', 'ffe5a0', 'fff0b0', 'fff3c3', 'fff7d6'),
    foliage('be584b', 'ec9379', 'f6bab0', 'ffd3c2', 'ffebd4', 'fff5d5'),
)
FLAGS = (
    foliage('c98a24', 'f6ab28', 'ffcd40', 'ffed85', 'ffffbd'),
    foliage('64547e', '8e72b6', 'b29acd', 'ded1ea', 'fff7fa'),
    foliage('bf7244', 'ee9c56', 'ffc588', 'ffeece', 'fffaeb'),
)
Z = (0, 0, 1)


def offset(o, a, r, h=0, side=0):
    c, s = cos(a), sin(a)
    return o[0]+c*r-s*side, o[1]+s*r+c*side, o[2]+h


def raised(o, z):
    return o[0], o[1], o[2]+z


@lru_cache(None)
def panels(rows, cols):
    # Positive normals for a strip grown forward, with the left edge last.
    return [(i, i+cols, i+cols+1, i+1) for i in range(cols*(rows-1)) if (i+1) % cols]


def grass(rng, o, a, size, width, reach, color, steps=7):
    """Folded, twisting blade. Long leaves turn down and touch the water."""
    twist = rng.uniform(-1.3, 1.3)
    lean = rng.uniform(-.24, .24)
    curve = .12+reach**2*rng.uniform(.78, 1.18)
    verts, mats = [], []
    palette = [tint(color, x) for x in (.46, .72, .9, 1., 1.11, 1.15)]
    for i in range(steps+1):
        t = i/steps
        p = offset(o, a+lean*t, size*reach*t*(.24+.76*t), size*t*(1-curve*t*t))
        w = width*(.039+.97*(1-t**1.95)**.84)
        # Roll the two margins around the rib.
        angle = twist*t
        for sign in (-1, 0, 1):
            fold = .26*abs(sign)+sin(angle)*sign
            verts.append(offset(p, a+lean*t, -w*fold, w*fold*t*reach, sign*w*cos(angle)))
        if i:
            m = palette[min(i-1, 5)]
            mats.extend((m, tint(m, .94)))
    mesh(verts, panels(steps+1, 3), mats, True)


def fern(rng, o, a, reach, height, droop, pairs):
    """A drooping sword fern. The leaflets alternate along a bowed rachis."""
    phase, turn = rng.uniform(-.25, .25), rng.uniform(-.39, .39)
    base = rng.choice(FERN)

    def spine(t):
        return offset(o, a+turn*t, reach*t**1.41, height*t-droop*t**2.25)

    tube([spine(i/11) for i in range(12)],
         [.004-.003*i/11 for i in range(12)], MIDRIB, 4, caps=False)
    for i in range(pairs):
        for sign in (-1, 1):
            t = .12+.86*(i+.48+.26*sign)/pairs
            p = spine(t)
            forward = norm(sub(spine(t+.01), p))
            side = norm(cross(Z, forward))
            up = cross(forward, side)
            l = reach*.23*(.12+sin(pi*t)**.68)*(1.3-.56*t)*rng.uniform(.84, 1.11)
            w = reach*.55/pairs*(.55+.45*sin(pi*t))
            m = tint(base, rng.uniform(.86, 1.05)*(.78+.36*t))
            verts = []
            for j in range(6):
                u = j/5
                q = add(p, mul(side, sign*l*u))
                q = add(q, mul(forward, l*u*(.11+.48*t+.34*u)))
                q = add(q, mul(up, l*u*(.37+phase*sign-.61*u)))
                r = w*(.06+sin(pi*u)**.73)*(1.22-.57*u)
                for k in (-1, 0, 1):
                    verts.append(add(add(q, mul(forward, r*k)), mul(up, r*(.24*k-.29*abs(k)))))
            mesh(verts, panels(6, 3), [x for x in (tint(m, .79), m, m, m, tint(m, 1.1))
                                      for _ in range(2)], True)


def flag(rng, top, s, a, palette):
    """Marsh iris. Three arching falls, three upright standards, gold signals."""
    for i in range(3):
        for upright in (False, True):
            b = a+tau*i/3+upright*pi/3+rng.uniform(-.13, .13)
            l = s*rng.uniform(.91, 1.12)
            verts, mats = [], []
            for j in range(10):
                t = j/9
                width = l*(.029 if upright else .037)*(.09+sin(pi*t)**.60)*(.49+.76*t)
                if upright:
                    r, z = l*(.023*t+.018*sin(pi*t)), l*.087*t
                else:
                    r, z = l*(.095*t+.014*sin(pi*t)), l*(.041*sin(pi*t)-.036*t*t)
                for k in range(-3, 4):
                    u = k/3
                    fold = width*(u*u*.39+.14*sin(16*t+3*k)*t*t-.24*u)
                    verts.append(offset(top, b, r-fold*upright, z+fold*(not upright), width*u))
                    if j and k>-3:
                        m = palette[min(4, (j+1)//2)]
                        if not upright and k in (0, 1) and j <= 5:
                            m = (OCHRE, POLLEN, POLLEN, SILK, SILK)[j-1]
                        mats.append(m)
            mesh(verts, panels(10, 7), mats, True)
        q = offset(top, a+tau*i/3, .037*s, .052*s)
        cyl(top, q, .0028*s, SILK, 5, caps=False)
        sphere(q, (.004*s, .004*s, .009*s), POLLEN, 5, 3)


def iris(rng, base, size, palette):
    a = rng.random()*tau
    color = rng.choice(RUSH)
    for i in range(10):
        grass(rng, offset(base, a, rng.uniform(-.038, .038)), a+(i%2)*pi+rng.uniform(-.42, .42),
              size*rng.uniform(.51, .88), size*rng.uniform(.012, .023), rng.uniform(.05, .61), color, 9)
    b = a+rng.uniform(-.38, .38)
    p = offset(base, b, .047*size, .58*size)
    q = offset(p, b, .096*size, .32*size)
    tip = raised(q, .05*size)
    tube([base, p, q, tip], [.009*size, .008*size, .006*size, .01*size], GREEN, 7, caps=False)
    flag(rng, tip, size, a, palette)
    # A smaller, still folded bloom on a lateral shoot.
    bud = offset(p, b, -.118*size, .21*size)
    cyl(p, bud, .005*size, GREEN, 5, caps=False)
    for pos in (bud, q):
        for k in range(2):
            grass(rng, raised(pos, -.036*size), b+k*pi, .124*size, .011*size,
                  rng.uniform(.19, .45), rng.choice(SPATHE), 5)
    lathe(bud, [(size*r, size*h) for r,h in ((.004,0), (.014,.019), (.012,.054), (.001,.089))],
          [GREEN, palette[1], palette[3]], 8)


def rush(rng, base, size, a, plume):
    """Reed mace or an airy sedge carrying bowed stems and small nutlets."""
    t = rng.uniform(.06, .33)
    p = offset(base, a, t*size*.14, .52*size)
    tip = offset(base, a, t*size, size)
    tube([base, p, tip], [.007, .005, .0036], rng.choice(RUSH), 5, caps=False)
    if not plume:
        axis = norm(sub(tip, p))
        dark = rng.choice(foliage('82442b', '936040', '723821', '987041'))
        tube([add(tip, mul(axis, size*h)) for h in (-.17, -.158, -.112, -.02, -.012)],
             [size*r for r in (.005, .016, .017, .014, .004)], dark, 9, caps=False)
        cyl(tip, add(tip, mul(axis, .058*size)), .0029, rng.choice(STRAW), 5, r2=.001)
        return
    for i in range(11):
        b = a+i*2.39996323
        l = rng.uniform(.077, .201)*size
        z = rng.uniform(.31, 1.23)
        def spike(t):
            return offset(tip, b, l*t, l*(z*t-.79*t*t))
        tube([spike(t) for t in (0, .45, .74, 1)], [.0017, .0014, .0013, .0006],
             MIDRIB, 3, caps=False)
        for j in range(4):
            q = spike(.57+.14*j)
            stem = offset(q, b, .009, .008-.003*j, (-1)**j*.006)
            cyl(q, stem, .0028, rng.choice(STRAW), 4, r2=.0008, caps=False)


def cushion(rng, o, rx, ry, h):
    """Undercut mat of moss with an irregular damp fringe at water level."""
    m = mat('moss', rng.choice(('647139', '4a602f', '687840', '718748', '8a8444')))
    a = rng.random()*pi
    verts, faces, colors = [raised(o, h)], [], []
    n = 13
    radius = [rng.uniform(.87, 1.11) for _ in range(n)]
    for j, (r, z) in enumerate(((.56,.86), (.85,.61), (1.,.28), (.97,-.6))):
        for i, (x, y) in enumerate(ring(n)):
            k = 1+n*j+i
            scale = r*radius[i]*rng.uniform(.93, 1.07)
            verts.append(offset(o, a, x*rx*scale, (z+rng.uniform(-.11, .11))*h, y*ry*scale))
            v = 1+n*j+(i+1)%n
            faces.append((0, k, v) if not j else (k-n, k, v, v-n))
            colors.append(tint(m, (1.14, 1, .83, .64)[j]*rng.uniform(.87, 1.11)))
    mesh(verts, faces, colors, True)


def bank(rng, x, y, side, shift, span, scale, hue, rich):
    """One patch of wet stone. Sparse banks break the rhythm of distant piers."""
    a = side*pi/2
    o = (x, y, 0)
    origin = offset(o, a, .859, 0, shift)
    count = 18 if rich else 9
    for i in range(count):
        u = (i+rng.random())/count*2-1
        radius = (.17-.069*u*u)*rng.uniform(.68, 1.4)
        p = offset(origin, a, radius*.68, -.018, u*span)
        cushion(rng, p, radius*1.52, radius, radius*rng.uniform(.49, 1.13))
        for _ in range(5 if rich else 2):
            v = offset(p, a, radius*rng.uniform(.65, 1.74), .008, radius*rng.uniform(-1.1, 1.1))
            s = radius*rng.uniform(.18, .56)
            cushion(rng, v, s, s*.78, s*rng.uniform(.56, 1.14))
        color = rng.choice(RUSH)
        height = rng.uniform(.35, .97)*scale*(1-.66*u*u)
        for _ in range(22 if rich else 12):
            q = offset(p, a, rng.uniform(-.044, .093), .008, rng.uniform(-.06, .06))
            b = a+rng.uniform(-1.84, 1.84)
            grass(rng, q, b, height*rng.uniform(.52, 1.21),
                  rng.uniform(.004, .014)*scale, rng.uniform(.11, .99),
                  rng.choice(STRAW) if rng.random()<.092 else color, 7 if rich else 5)
        # Wiry runners, exposed where the sediment has washed away.
        if rich:
            for _ in range(4):
                b = a+rng.uniform(-1.05, 1.05)
                q = offset(p, b, radius*1.09, radius*.41)
                tube([p, q, offset(q, b, radius*.54, .02), offset(q, b, radius, -.14)],
                     [.008, .005, .004, .002], RHIZOME, 4, caps=False)
    for i in range(11 if rich else 4):
        t = rng.uniform(-.57, .56)
        p = offset(origin, a, rng.uniform(.058, .196), -.021, span*t)
        rush(rng, p, rng.uniform(.79, 1.31)*scale*(1-.43*t*t),
             a+rng.uniform(-1.58, 1.58), i%3!=0)
    for i in range(5 if rich else 2):
        t = rng.uniform(-.9, .92)
        p = offset(origin, a, rng.uniform(.18, .32), -.016, span*t)
        iris(rng, p, rng.uniform(.54, 1.03)*scale, FLAGS[hue])
    # Fronds splay from two wet joints in the stepped moulding.
    for j in range(2 if rich else 1):
        lateral = min(.67, max(-.67, shift+span*(.61 if j else -.58)))
        p = offset(o, a, .792 if j else .68, .45 if j else .591, lateral)
        n = 11 if rich else 6
        for i in range(n):
            angle = a+((i+rng.random())/n-.5)*2.78
            reach = rng.uniform(.38, .83)*scale
            lift = rng.uniform(.28, .91)*scale
            fall = rng.uniform(.32, .95)*reach
            fern(rng, p, angle, reach, lift, fall, 17 if rich else 10)


# Footprints of older colonies in world.garden. A new leaf growing through
# one of these mats has to rise on its stalk to find an open patch of light.
EARLIER = (
    (-3.87,-5.28,1.3,.51), (3.86,-5.18,1.42,.51), (-4.65,-2.36,.91,.72),
    (-9.96,-17.74,.94,.87), (-8.57,-19.09,.88,.79), (-8.28,-14.53,.81,1.29),
    (-2.62,37.54,.72,1.51), (2.12,38.39,1.14,.58), (3.31,35.04,.94,1.01),
)


def crowded(o, r):
    return any(((o[0]-x)/(u+r))**2+((o[1]-y)/(v+r))**2<1 for x,y,u,v in EARLIER)


def lily_leaf(rng, o, r, high):
    """Flat leaves have a deep cleft. New leaves rise clear of the surface."""
    phase, a = rng.random()*tau, rng.random()*tau
    tilt = rng.uniform(.14, .56) if high else .013
    dish = rng.uniform(.19, .37) if high else rng.uniform(.031, .062)
    h = r*rng.uniform(.52, 1.38) if high else .007
    shaded = not high and crowded(o, r)
    if shaded:
        h = .042+r*(.14+.047*sin(a))
        tilt = .11+.063*sin(phase)
        dish += .076
    center = raised(o, h)
    p = offset(o, a, r*.29, -.04)
    tube([p, offset(o, a, r*.068, .37*h), center], [.008, .0058, .004], GREEN, 5, caps=False)
    m = rng.choice(YOUNG if rng.random()<.14 else PADS)
    cut = rng.uniform(.012, .04) if high else rng.uniform(.054, .15)
    rays = 42 if high or r>.224 else (30 if r>.154 else 20)
    layers = (.15, .41, .67, .85, .96, 1.) if rays>20 else (.26, .68, .93, 1.)
    back = mat('leaf', (m[1]*1.17, m[2]*.74, m[3]*.91))
    rib, branch = tint(m, 1.26), tint(m, 1.12)
    hues = [tint(m, v) for v in (1.22, 1.09, 1., .98, .93, .8)]
    def shape(i, t, lift=0):
        u = 2*i/rays-1
        b = pi+(pi-cut*(1.9-t))*u
        span = r*t*(1-.13*cos(b)-.055*cos(2*b))*(1-.31*abs(u)**13)
        rip = .033*sin(5*b+phase)+.013*sin(9*b-phase)+.009*cos(16*b+phase)
        curl = r*t**2*(dish+rip*(2 if high else 1)) + span*tilt*sin(b+phase)
        return offset(center, a+b, span*(1+.64*rip), curl+lift)
    verts, faces, colors = [center], [], []
    for j,t in enumerate(layers):
        for i in range(rays+1):
            k = len(verts)
            verts.append(shape(i, t))
            if i:
                faces.append((0,k-1,k) if not j else (k-rays-2,k-1,k,k-rays-1))
                colors.append(hues[-1 if j==len(layers)-1 else j])
    mesh(verts, faces, colors, True)
    lower = [raised(v, -.0026) for v in verts]
    edge = ([0]+[1+j*(rays+1) for j in range(len(layers)-1)]
            +list(range(len(verts)-rays-1, len(verts)))
            +[j*(rays+1) for j in range(len(layers)-1,0,-1)]+[0])
    for i, j in zip(edge, edge[1:]):
        quad(verts[i], lower[i], lower[j], verts[j], back)
    if high or shaded:
        mesh(lower, [f[::-1] for f in faces], back, True)
    # Subdivided main ribs and their shorter lateral forks.
    for i in range(2, rays, 3):
        last = None
        for t in layers[:-1]:
            w = .094*(1.03-t)
            left, right = shape(i-w, t, .0009), shape(i+w, t, .0009)
            if last:
                quad(last[0], left, right, last[1], rib)
            else:
                tri(raised(center, .0009), left, right, rib)
            last = (left, right)
        if rays>20:
            for k in (-1, 1):
                tri(shape(i, .41, .0011), shape(i, .457, .0011), shape(i+k, .67, .0011), branch)
                tri(shape(i, .67, .0011), shape(i, .704, .0011), shape(i+k, .85, .0011), branch)


def lotus_petal(rng, o, a, l, w, theta, hue, opening):
    """Spoon-shaped petal around an oblique axis. Outer tips start to reflex."""
    twist = rng.uniform(-.34, .34)
    turn = rng.uniform(-.17, .17)
    verts, colors = [], []
    for i in range(9):
        t = i/8
        bend = theta+.18-.25*t*t*opening
        width = w*(.061+sin(pi*t)**.66)*(1.02-.14*t)
        for j in range(-3,4):
            u = j/3
            depth = width*(.36*u*u+twist*u*t+.042*cos(pi*j))
            radius = l*t*cos(bend)-depth*sin(bend)
            z = l*t*sin(bend)+depth*cos(bend)
            verts.append(offset(o, a+turn*t, radius, z, width*u))
            if i and j>-3:
                idx = min(len(hue)-1, int((i-.34)*len(hue)/7.8))
                colors.append(hue[min(idx+int(j in (-2,3) and i>1),len(hue)-1)])
    mesh(verts, panels(9,7), colors, True)


def lotus(rng, o, size, hue, h, stage):
    a = rng.random()*tau
    # Mature blooms have a thick receptacle and a cane with a slight crook.
    base = raised(o, h)
    tube([offset(o, a, -.086, -.037), offset(o, a, -.053, .56*h), base],
         [.012*size, .009*size, .016*size], GREEN, 8, caps=False)
    if stage == 'bud':
        for k in range(8):
            b = a+k*2.39996323
            p = offset(base, b, .006*size, .008*k*size)
            lotus_petal(rng, p, b, (.117-.005*k)*size, size*.028,
                        1.13+.042*k, SPATHE if k<4 else hue, -.91)
        return
    if stage != 'pod':
        opening = rng.uniform(.68, 1.12)
        for layer,(n,l,w,theta) in enumerate(((5,.117,.037,.13), (8,.157,.046,.33),
                                               (8,.138,.047,.63), (6,.122,.041,.88), (5,.089,.033,1.14))):
            for i in range(n):
                b = a+tau*i/n+layer*.73+rng.uniform(-.12, .12)
                p = offset(base, b, (.01+.003*layer)*size, .005*layer*size)
                lotus_petal(rng, p, b, size*l*rng.uniform(.87, 1.09), size*w,
                            pi/2-(pi/2-theta)*opening+rng.uniform(-.09, .09),
                            hue if layer else SPATHE, opening)
        for i in range(34):
            b = a+i*2.39996323
            span = rng.uniform(.029,.049)*size
            q = offset(base,b,span,size*rng.uniform(.053,.081))
            cyl(offset(base,b,.017*size), q, .0016*size, SILK, 4, r2=.0012*size, caps=False)
            cyl(q,offset(q,b,.004*size,.009*size),.0032*size,POLLEN,5,r2=.0012*size)
    # Pitted seed head, green in flower and ochre when the petals have fallen.
    m = OCHRE if stage=='pod' else MIDRIB
    lathe(base, [(r*size,z*size) for r,z in
                 ((.008,-.006),(.015,.028),(.031,.058),(.03,.065),(.001,.066))],
          [GREEN, m, m, tint(m, 1.18)], 16)
    for i in range(12):
        b = a+i*2.39996323
        q = offset(base, b, size*.022*sqrt((i+.5)/12), .065*size)
        sphere(q, mul((.004, .004, .0026),size), RHIZOME if stage=='pod' else GREEN, 5, 3)


def flotsam(rng, o, a, size, m):
    """A spent petal or a curled, autumnal leaf."""
    verts = []
    for j in range(6):
        t = j/5
        w = size*(.011+.24*sin(pi*t)**.76)
        q = offset(o, a, t*size, .005+size*.22*(t-.35)**2, size*.052*sin(pi*t))
        for i in (-1,0,1):
            verts.append(offset(q, a, 0, abs(i)*w*.19+w*i*(t-.67), w*i))
    mesh(verts, panels(6,3), [x for x in (tint(m,.67), m, m, tint(m,1.09), tint(m,.88))
                              for _ in range(2)], True)


def drift(rng, occupied, x, y, a, length, width, n, hue, blooms):
    """Staggered colonies following the curved line of the reflected arches."""
    arc = rng.uniform(-.56,.56)

    def place(r):
        for _ in range(56):
            u,v = rng.uniform(-1,1),rng.uniform(-1,1)
            if u*u+v*v>1:
                continue
            p = offset((x,y,0), a, u*length, 0, width*v+arc*u*u)
            i,j = p[:2]
            if clear(i,j,r) and all((i-c)**2+(j-d)**2>(r+w)**2 for c,d,w in occupied):
                occupied.append((i,j,r))
                return p
    for i in range(blooms):
        size = rng.uniform(.84,1.29)
        stage = 'bloom' if i<2 else rng.choice(('bud', 'pod', 'bloom', 'bud'))
        pos = place(size*(.164 if stage=='bloom' else .067))
        if pos:
            lotus(rng,pos,size,BLOOMS[hue],rng.uniform(.074,.312)*size,stage)
    for i in range(n):
        elevated = rng.random()<.23
        r = rng.uniform(.129,.273) if i<n*.57 else rng.uniform(.047,.138)
        pos = place(r*(.8 if elevated else 1.03))
        if pos:
            lily_leaf(rng, pos, r, elevated)
    # Fragments collect in little eddies just outside each main group.
    for _ in range(4):
        p = offset((x,y,0),a,length*rng.uniform(-1.41,1.41),0,width*rng.uniform(-1.76,1.76))
        for _ in range(rng.randint(9,28)):
            q = offset(p,rng.random()*tau,rng.random()**.79*.72)
            if clear(*q[:2],.06) and all((q[0]-c)**2+(q[1]-d)**2>(w+.026)**2 for c,d,w in occupied):
                m = rng.choice(BLOOMS[hue] if rng.random()<.27 else STRAW+PADS)
                flotsam(rng,q,rng.random()*tau,rng.uniform(.022,.095),m)


def arrow(rng, o, a, l, lean):
    """Sagittaria. Two pointed basal lobes flank a long, upright spear."""
    m = rng.choice(foliage('759946', '668b4c', '859947', '87ae60', '9da858', '72975d'))
    base, tip = tint(m,.81), tint(m,1.12)
    torsion = rng.uniform(-.68,.68)
    width = rng.uniform(.19,.32)
    lift = rng.uniform(.61,1.01)

    def shape(t, u, rib=0):
        v = abs(u)
        # The lower silhouette breaks twice at the sinus.
        extension = (t-(1-t)**3*(.36*sin(v*1.98)+.05*v))*l
        w = width*l*(.023+.86*(1-t)**.81+.21*sin(pi*t))
        axis = lean+.37*t*t
        z = w*(.22*v**1.18-.076*sin(7*v)-.09*sin(12*t)*v**4+torsion*t*u)+rib
        return offset(o, a, extension*sin(axis)-z*cos(axis),
                      extension*cos(axis)*lift+z*sin(axis), u*w)

    verts, colors = [], []
    for i in range(13):
        for j in range(-5,6):
            verts.append(shape(i/12,j/5))
            if i and j>-5:
                colors.append(base if i<2 else tip if i>=11 or j in (-4,5) else m)
    mesh(verts, panels(13,11), colors, True)
    main = tint(m,1.34)
    for k in (-1,1):
        for i in range(12):
            t, u = i/12,(i+1)/12
            quad(shape(t,0,.0016),shape(u,0,.0016),shape(u,k*.029),shape(t,k*.029),main)
        for start,rise in ((0,-.015),(.03,.25),(.11,.35),(.34,.32),(.59,.24)):
            for i in range(4):
                t,u = i/4,(i+1)/4
                quad(shape(start+t*rise,k*t,.0009),shape(start+u*rise,k*u,.0009),
                     shape(start+u*rise+.008,k*u,.0009),shape(start+t*rise+.008,k*t,.0009),tip)


def raceme(rng, root, a, scale, hue):
    """A whorl of three-petalled flowers above the aquatic arrowhead leaves."""
    lean = rng.uniform(.1,.45)
    def cane(t):
        return offset(root,a,t*t*scale*lean,scale*t)
    tube([cane(t/8) for t in range(9)],
         [.0067-.0049*t/8 for t in range(9)], MIDRIB, 5, caps=False)
    for i in range(5):
        h = .68+.069*i
        p = cane(h)
        for j in range(3):
            b = a+tau*j/3+1.24*i
            l = scale*(1-.12*i)
            q = offset(p,b,l*rng.uniform(.049,.088),.037*l)
            cyl(p,q,.0019*l,MIDRIB,4,r2=.0014*l,caps=False)
            if i==4:
                sphere(q,(.007,.007,.012),SPATHE[2],6,3)
                continue
            axis = norm(offset(Z,b,1.27))
            across = -sin(b),cos(b),0
            vertical = cross(axis,across)
            for k in range(3):
                theta = 2*pi*k/3+i
                forward = add(mul(across,cos(theta)),mul(vertical,sin(theta)))
                side = cross(axis,forward)
                verts = []
                for t in (0,.23,.54,.87,1.):
                    w = l*.019*(.1+sin(pi*t)**.54)*(.81+.57*t)
                    c = add(q,mul(forward,l*.035*t))
                    for u in (-1,-.44,0,.44,1):
                        z = w*u*u*.47+l*.012*t*t
                        verts.append(add(add(c,mul(side,w*u)),mul(axis,z)))
                mesh(verts,panels(5,5),[c for c in (hue[1],hue[3],hue[4],hue[5])
                                         for _ in range(4)], True)
            sphere(raised(q,.001),l*.009,POLLEN,6,3)


def sagittaria(rng, x, y, a, size, hue):
    center = x,y,-.021
    base = rng.uniform(-.22,.22)+a
    for i in range(31):
        r = (i+.5)/31
        angle = base+rng.uniform(-1.69,1.69)
        scale = size*rng.uniform(.81,1.12)*(1-.57*r)
        root = offset(center,angle,.21*r,0,rng.uniform(-.13,.13))
        span = rng.uniform(.03,.33)*size+r*.24
        tip = offset(root,angle,span,.67*scale)
        joint = offset(root,angle,.29*span,.37*scale)
        tube([root,joint,tip],[.007,.005,.004],rng.choice(RUSH),5,caps=False)
        arrow(rng,tip,angle,scale*rng.uniform(.28,.53),rng.uniform(.14,1.1))
    for _ in range(7):
        root = offset(center,a,rng.uniform(-.04,.24),0,rng.uniform(-.24,.24))
        raceme(rng,root,a+rng.uniform(-2,2),size*rng.uniform(.67,1.28),BLOOMS[hue])


def build():
    # Compass sides 0 east, 1 north, 2 west, 3 south. Vary how far a patch
    # wraps round a corner to keep the stone, gates and bronze lamps visible.
    close = [
        (-4,-4, 3, -.29,.62,1.05,0), (-4,-4, 0, -.12,.51,.73,1),
        (4,-4, 3, -.36,.48,.68,2), (4,-4, 2, .28,.68,.94,0),
        (-4,4, 0, -.42,.46,.91,2), (4,4, 3, -.14,.74,.96,1),
        (-4,-12, 0, -.17,.72,.91,0), (4,-12, 2, -.38,.49,.79,1),
        (-4,-20, 3, .15,.73,1.05,2), (-4,-20, 0, .34,.57,.67,0),
        (-12,-20, 0, .09,.76,.85,0), (-12,-12, 3, -.19,.57,.78,1),
        (-4,36, 0, .31,.6,.95,0), (4,36, 2, -.21,.63,.77,2),
    ]
    far = [
        (-4,4, 3, -.27,.51,.61,0), (4,4, 2, .29,.63,.7,1),
        (-4,12, 3, -.2,.64,.85,2), (4,12, 2, -.16,.72,.89,0),
        (-12,4, 0, -.21,.53,.78,1), (12,4, 3, -.18,.77,.71,2),
        (-12,-4, 0, .2,.7,.94,0), (12,-4, 2, .33,.55,.72,1),
        (-4,-12, 3, -.23,.65,.66,1), (4,-12, 3, .43,.46,.86,0),
        (-12,-12, 0, .31,.6,.75,2), (12,-12, 2, -.18,.64,.87,0),
        (-4,-20, 2, -.36,.53,.63,0), (4,-20, 2, .27,.57,1.03,1),
        (-4,36, 3, .21,.7,.71,2), (4,36, 3, -.1,.64,.9,0),
        (-12,36, 0, .11,.72,.81,1), (12,36, 2, -.13,.78,.9,2),
    ]
    for i, site in enumerate(close+far):
        bank(Random(83137+i), *site, i<len(close))

    # Leave room for the original floating clay lamps and open lilies.
    occupied = [(x,y,.208) for x,y in (
        (-2.01,-4.67),(-2.39,-5.27),(3.04,-3.04),(4.72,-5.11),(-5.43,-1.62),
        (2.18,4.84),(-1.88,37.97),(2.39,37.34),(2.73,37.99),(-2.67,-12.97),
        (-9.98,-18.68),(-2.64,-4.39),(-3.87,-5.28),(3.86,-5.18),(-2.62,37.54),
        (2.12,38.39),(-9.96,-17.74),(-8.57,-19.09))]
    # Narrowest reflections lead through the central aisle. Keep these open,
    # even when the camera is just a few hand spans above the water.
    drifts = [
        (-2.71,-5.94, .2,1.43,.68,25,0,4), (3.09,-5.92,-.22,1.25,.78,27,1,4),
        (-5.85,-3.36, 1.36,1.29,.88,20,2,4), (5.97,-2.14, 1.38,1.71,.94,26,0,3),
        (-4.94,1.77, .97,1.52,.62,23,1,3), (4.72,1.86, -.96,1.49,.72,24,2,4),
        (-2.22,4.21, .29,1.27,.64,18,0,2), (2.58,4.61,-.87,1.54,.75,21,3,3),
        (-2.57,-11.19,1.51,1.52,.66,21,1,3), (2.4,-10.65,1.68,1.67,.67,25,0,4),
        (-4.07,-21.76,.31,1.51,.71,26,0,4), (-2.38,-19.99,1.35,1.35,.67,20,2,3),
        (-10.37,-16.71,1.09,1.14,.72,19,0,3), (-7.35,-19.93,.12,1.16,.63,17,1,3),
        (-9.73,-14.22,.6,1.41,.84,25,3,4), (-6.14,-14.19,.51,1.11,.58,14,0,2),
        (-2.33,35.65,1.62,1.59,.66,24,1,4), (2.41,36.16,1.35,1.67,.68,24,0,3),
        (-2.82,38.18,.16,1.19,.49,15,2,2), (2.92,38.37,-.3,1.26,.51,15,3,2),
    ]
    for i, site in enumerate(drifts):
        drift(Random(318345+i), occupied, *site)

    # Small groups, deliberately taller and brighter on the side of each
    # channel that receives the strongest reflected light.
    spears = [
        (-4.65,-5.1,-2.16,1.19,1), (-4.21,-5.18,-1.69,.82,0),
        (3.01,-3.76,2.77,.86,0), (4.72,-5.04,-.87,.77,2),
        (-2.96,3.54,-.54,.73,0), (3.58,2.94,-1.62,1.05,3),
        (-2.79,-12.39,.12,.87,2), (2.99,-11.99,2.96,1.07,0),
        (-4.16,-21.03,-1.82,.81,1), (-2.86,-19.35,.49,1.18,2),
        (-10.94,-19.49,.97,1.09,0), (-10.53,-18.96,.21,.69,3),
        (-11.55,-13.1,-.77,1.03,1), (-2.84,36.69,.52,1.12,0),
        (3.05,35.86,3.41,.84,3), (3.46,34.98,-1.85,.64,1),
        (10.91,-4.32,-2.67,.9,0), (-10.97,-3.71,.56,.98,2),
    ]
    for i, site in enumerate(spears):
        sagittaria(Random(43882+i), *site)

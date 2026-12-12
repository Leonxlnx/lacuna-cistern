"""Modelled ceiling ornament for the cistern.

Two independent sets of masons' coordinates are in use here. On the barrel
arches the abscissa is arc length along a voussoir. On the groined vaults an
annular layout is transferred vertically from a floor plan to the brickwork.
The diagonals are actual creases and always fall on a joint in the paving.
"""
from random import Random

from world.geo import *
from world.vaults import SKYLIGHTS, SPRING, R


FOIL = mat('gold', '#ffdb83')
BRASS = mat('brass', '#d2a153')
PATINA = mat('bronze', '#527569')
UMBER = mat('bronze', '#945e35')
SLATE = mat('granite', '#4b4341')
BED = mat('plaster', '#928273')
IVORY = mat('marble', '#f3dbb0')
HONEY = mat('marble', '#e3b362')
RUSSET = mat('marble', '#98462e')
LAPIS = mat('ceramic', '#264468')
VIRIDIAN = mat('ceramic', '#356862')
NIGHT = mat('ceramic', '#20344b')
TERRA = mat('ceramic', '#994431')
LIME = (mat('stone','#ddba94'), mat('marble','#cdad85'),
        mat('marble','#e6cdab'), mat('stone','#b59876'))


def sweep(p, start, end, rows, section, materials):
    """Run a moulding. Each entry is (transverse distance, projection)."""
    for j in range(rows + 1):
        a = start + (end-start)*j/rows
        now = [p(a, y, h) for y, h in section]
        if j:
            for i, m in enumerate(materials):
                quad(prev[i], now[i], now[i+1], prev[i+1], m)
        prev = now


def button(p, profile, colors, n):
    """Round beading and a domed or faceted centre on a curved substrate."""
    for k, (radius, z) in enumerate(profile):
        now = [p(radius*c, radius*s, z) for c, s in ring(n)]
        if k:
            for i in range(n):
                quad(prev[i-1], prev[i], now[i], now[i-1], colors[k-1])
        prev = now
    center = p(0, 0, z+.26*radius)
    for i in range(n):
        tri(now[i-1], now[i], center, colors[-1])


def palm(p, sequence, m, edge=None):
    """A folded leaf. Rows give the spine centre, half width, and fold."""
    tip = p(*sequence[0])
    for j, (x, y, width, z, fold) in enumerate(sequence[1:-1]):
        now = [p(x+side*width, y, z + (1-abs(side))*fold)
               for side in (-1, 0, 1)]
        for i, color in enumerate((m, edge or m)):
            if not j:
                tri(tip, now[i], now[i+1], color)
            else:
                quad(prev[i+1], prev[i], now[i], now[i+1], color)
        prev = now
    tip = p(*sequence[-1])
    tri(*now[:2], tip, m)
    tri(*now[1:], tip, edge or m)


def flower(p, metal, stone, jewel, tier, points):
    """Chased star rosette in local units, outer radius 1."""
    for i, (c,s) in enumerate(ring(points)):
        def petal(u, v, h):
            return p(v*c-u*s, v*s+u*c, h)
        if tier:
            # Little lanceolate leaves emerge from under the main rosette.
            a = pi*(2*i+1)/points
            ap = p(.79*cos(a), .79*sin(a), -.04)
            b = p(.48*cos(a), .48*sin(a), .17)
            base = p(.24*cos(a), .24*sin(a), .012)
            for sign in (-1, 1):
                t = a+sign*.195
                wing = p(.47*cos(t), .47*sin(t), .005)
                tri(base, wing, b, metal)
                tri(ap, wing, b, metal)
        body = stone if i%2 == 0 else metal
        palm(petal, ((0,.17,.065), (0,.46,.159,.05,.22),
                     (0,.65,.128,.002,.146), (0,1,-.025)), body)
    if tier:
        button(p, ((.315,.018),(.273,.227),(.212,.245),
                   (.184,.182),(.118,.333)),
               (UMBER,metal,metal,jewel,jewel), 14 if tier==2 else 8)
    else:
        button(p, ((.27,.042),(.18,.246)), (metal,jewel), 8)


def coffer(p, rng, tier, step):
    """An octagonal lacunar panel with a gilded fillet and carved palm ends."""
    old = rng.random() < .11
    metal = PATINA if old else FOIL if step%3 else BRASS
    stone = rng.choice(LIME)
    ground = (VIRIDIAN if step%2 else NIGHT) if step%6 else TERRA
    # A few lost insets reveal bare marble beneath.
    lost = rng.random() < .048
    if lost:
        ground = rng.choice((SLATE,stone,RUSSET))
    # Half span along the arch, half span through the arch, corner clip,
    # and projection. The back is sunk into the existing intrados.
    profile = ((.163,.418,.064,-.074),(.162,.416,.064,-.019),
               (.154,.407,.062,.007),(.146,.400,.057,.010),
               (.142,.396,.059,.002),(.132,.385,.055,.012),
               (.124,.377,.051,.009),(.112,.365,.047,-.007),
               (.109,.361,.047,-.010))
    materials = (stone,stone,IVORY,UMBER,metal,metal,stone,SLATE)
    if tier < 2:
        profile = profile[0],profile[1],profile[2],profile[5],profile[-1]
        materials = stone,stone,metal,stone
    for j, (a,b,cut,h) in enumerate(profile):
        now = [p(x,y,h) for x,y in (
            (-a+cut,-b),(a-cut,-b),(a,-b+cut),(a,b-cut),
            (a-cut,b),(-a+cut,b),(-a,b-cut),(-a,-b+cut))]
        if j:
            for i in range(8):
                quad(prev[i-1], prev[i], now[i], now[i-1], materials[j-1])
        prev = now
    for i in range(8):
        tri(now[i-1], now[i], p(0,0,-.010), ground)
    if lost:
        return
    def rosette(u,v,h):
        return p(.105*u,.133*v,-.008+.128*h)
    flower(rosette,metal,IVORY,TERRA if step%2 else LAPIS,tier,
           8 if tier else 6)
    for side in (-1,1):
        def tip(u,v,h):
            return p(side*u, side*v, h-.011)
        palm(tip, ((0,.130,.003), (0,.214,.040,.002,.027),
                   (0,.256,.023,.002,.015),(0,.328,-.001)),
             metal, HONEY if tier else metal)
        if tier:
            for sign in (-1,1):
                def branch(u,v,h):
                    return tip(sign*u,v,h)
                palm(branch, ((.009,.155,.003), (.056,.177,.019,.001,.019),
                              (.078,.207,.016,.001,.013),
                              (.073,.254,.012,.002,.009), (.051,.279,0)),
                     IVORY if step%2 else stone)
        if tier == 2:
            # One pair of rolled volutes on either end of the coffer.
            for sign in (-1,1):
                curve = []
                for i in range(11):
                    t = i/10
                    a = t*1.82*pi - .33
                    d = (.028 - .023*t)
                    curve.append(tip(sign*(.065 + d*cos(a)),
                                     .300 + .042*sin(a)*(1.-.83*t), .006))
                tube([tip(.093*sign,.214,.005)] + curve, .0057, metal, 5)
                sphere(curve[-1], .0105, HONEY, 6, 3)


def braid(p, first, last, tiers, rng):
    """Continuous two-colour guilloche. The cords exchange height as they cross."""
    n = (3,6,9)[tiers]
    for i in range(first,last):
        aged = rng.random() < .127
        metal = PATINA if aged else BRASS
        # The depth of each band overlaps the original limestone, even
        # where an individual voussoir was cut back by the mason.
        profile = ((-.124,-.086),(-.116,-.008),(-.107,.010),
                   (-.087,.014),(-.080,.001),(.080,.001),
                   (.087,.014),(.107,.010),(.116,-.008),(.124,-.086))
        materials = (SLATE,IVORY,metal,UMBER,NIGHT,UMBER,metal,IVORY,SLATE)
        if not tiers:
            profile = (profile[0],profile[3],profile[4],
                       profile[5],profile[6],profile[-1])
            materials = (IVORY,metal,NIGHT,metal,IVORY)
        sweep(p,i,i+1, 2 if tiers else 1, profile, materials)
        for hand, cord in ((-1,IVORY),(1,metal if aged else HONEY)):
            def strand(t, x, h):
                a = pi*t
                y = .055*sin(a)*hand
                # Tilt each sloping face slightly towards the light.
                return p(t,y+x,.012+.009*hand*cos(a)+h)
            sweep(strand,i,i+1,n,
                  ((-.018,-.012),(0,.010),(.018,-.012)), (cord,cord))
        def centre(u,v,h):
            return p(i+.5+u/.395,v,h)
        if tiers:
            stone = TERRA if i%2 else VIRIDIAN
            button(centre, ((.039,-.002),(.032,.024),(.022,.023),(.014,.030)),
                   (metal,FOIL,UMBER,stone), 8 if tiers==2 else 6)
        else:
            button(centre, ((.032,.001),), (RUSSET if i%2 else FOIL,), 6)


def arch(x,y,along_y,tier):
    rng = Random(107861 + 631*x + 3281*y)
    def at(a,d,r):
        if along_y:
            return (x-d,y+r*cos(a),SPRING+r*sin(a))
        return (x+r*cos(a),y+d,SPRING+r*sin(a))
    step = pi/27
    for side in (-1,1):
        def fascia(t,v,h):
            return at(step*t,side*(.613+h),3.397+v)
        braid(fascia,1,13,tier,rng)
        braid(fascia,14,26,tier,rng)
    for i in range(1,26):
        if i == 13:
            continue  # preserve the hanging palm of the old key
        if not tier and i%2:
            continue
        def panel(u,v,h):
            return at((i+.5)*step+u/3.104,v,3.088-h)
        coffer(panel,rng,tier,abs(13-i))


def galleries():
    # The dense chasing is reserved for the axial aisles and the arches
    # around the pool. Receding galleries carry the same simpler guilloche.
    for along_y in (False, True):
        for x in range(-20 if along_y else -16,21,8):
            for y in range(-32 if along_y else -28,45,8):
                focus = ((abs(x)<=8 and abs(y)<=8) or
                         (x==0 and y in (-20,-12,12,36,44)) or
                         abs(x+8)+abs(y+16)==4)
                near = (abs(x)<=12 and -20<=y<=12 or
                        abs(x)<=8 and 28<=y<=44)
                distant = (abs(x)<=20 and -24<=y<=20 or
                           abs(x)<=16 and 28<=y<=44)
                if focus or near or distant:
                    arch(x,y,along_y,2 if focus else int(near))


def ceiling(x, y):
    return SPRING + sqrt(R*R-min(x*x,y*y))


def paste(*palette):
    return tuple(mat('ceramic', c) for c in palette)


SHELL = paste('e4d7b6','f5ebcd','eadbb9','ebca93')
SMALT = paste('1d3660','1a2a42','245074','2b3c58')
JADE = paste('367b71','397267','427c70','255848')
POMPEII = paste('9a3e29','aa512b','963c25','753421')
AURUM = paste('edb64d','d99b42','f6bf55') + (FOIL,FOIL)


def inlay(a, y):
    """Two interwoven ribbons, ochre edging, stepped border, and scroll eyes."""
    q = a*12
    s, c = sin(q), cos(q)
    if abs(y) > .818:
        if abs(y) < .882:
            return SMALT
        if abs(y) > .947:
            return SHELL
        return POMPEII if sin(8*q) > 0 else AURUM
    sign = 1 if c > 0 else -1
    for hand in (sign,-sign):
        gap = abs(y-hand*.577*s)
        if gap < .101:
            return SHELL if hand > 0 else AURUM
        if gap < .184:
            return AURUM if hand > 0 else POMPEII
        if gap < .218:
            return SMALT
    if abs(y) < .577*abs(s):
        return JADE if s > 0 else POMPEII
    if abs(c) > .935 and abs(y) > .43:
        return SHELL if abs(y) > .57 else AURUM
    return SMALT


def tesserae(p, rows, columns, rng):
    """Each piece of smalti has a tapered bed, inset sides and a tilted face."""
    dr = .82/rows
    da = tau/columns
    # Narrow diagonal seams coincide with the four ridges of the vault.
    for j in range(rows):
        radius = 2.36 + j*dr
        y = 2*(j+.5)/rows-1
        for i in range(columns):
            a = (i+.5)*da
            wear = .006 + .12*max(0, sin(13*a+.64*y)+cos(7*a-3*y)-1.44)
            if rng.random() < wear:
                continue
            tile = rng.choice(inlay(a,y))
            z = rng.uniform(.078,.088)
            pitch = rng.uniform(-.003,.003)
            roll = rng.uniform(-.003,.003)
            border = rng.uniform(.027,.059)
            base, face = [], []
            for u, v in ((-1,-1),(-1,1),(1,1),(1,-1)):
                base.append(p(a+.49*da*u,radius+dr*(.5+.49*v),.062))
                chip = rng.uniform(.065,.17) if rng.random()<.033 else 0
                face.append(p(a+(.5-border-chip)*da*u,
                              radius+dr*(.5+(.5-border-chip)*v),
                              z+pitch*u+roll*v))
            quad(*face,tile)
            for k in range(4):
                quad(base[k-1], base[k], face[k], face[k-1], tile)


def aureole(x, y, tier, rng):
    def p(a, r, h):
        dx, dy = r*cos(a), r*sin(a)
        return x+dx,y+dy,ceiling(dx,dy)-h
    rows, columns = ((16,384),(24,576),(32,768))[tier]
    bed = tuple((2.35+.105*i,.068) for i in range(9))
    sweep(p,0,tau,columns//2,bed,(BED,)*8)
    tesserae(p,rows,columns,rng)
    rim = ((2.252,.119),(2.265,.168),(2.281,.173),(2.303,.165),
           (2.313,.145),(2.325,.142),(2.343,.101),(2.36,.097),
           (2.362,.065))
    sweep(p,0,tau,192,rim,(SLATE,IVORY,FOIL,UMBER,FOIL,IVORY,BRASS,SLATE))
    rim = ((3.178,.052),(3.18,.098),(3.202,.110),(3.226,.099),
           (3.238,.08),(3.257,.092),(3.279,.091),(3.306,.068),
           (3.32,.031),(3.32,-.008))
    sweep(p,0,tau,192,rim,(SLATE,BRASS,FOIL,UMBER,PATINA,BRASS,IVORY,RUSSET,SLATE))
    for k in range(24):
        angle = (k+.5)*tau/24
        metal = FOIL if rng.random()>.13 else PATINA
        def disc(u,v,h):
            return p(angle+u/2.77,2.77+v,h)
        button(disc, ((.162,.059),(.162,.099),(.148,.112),
                      (.137,.108),(.132,.093),(.063,.087)),
               (UMBER,metal,IVORY,UMBER,NIGHT,NIGHT), 32 if tier==2 else 20)
        def star(u,v,h):
            return disc(.133*u,.133*v,.098+h*.171)
        flower(star, metal, HONEY if k%2 else IVORY,
               TERRA if k%2 else VIRIDIAN, 2 if tier else 1, 8)
    # Egg-and-dart relief on the inside of the existing cove. Each shell
    # is convex, cupped by a descending pair of cast leaves.
    for i in range(64):
        a = i*tau/64
        metal = rng.choice((BRASS,BRASS,FOIL,PATINA))
        def egg(u,v,h):
            return p(a+u/1.948,1.948+v,h)
        def shell(u,v,h):
            return egg(.752*u*(1+v*3),v,h)
        button(shell, ((.078,.149),(.075,.176),(.053,.20),(.024,.218)),
               (UMBER,metal,IVORY,IVORY), 12 if tier else 8)
        for hand in (-1,1):
            def dart(u,v,h):
                return egg(hand*u,v,h)
            palm(dart, ((.009,-.079,.157),(.054,-.051,.012,.159,.023),
                        (.076,.008,.012,.158,.029),
                        (.073,.052,.010,.159,.016),(.064,.085,.154)),
                 metal)


def ribs(x,y):
    # The joint between the two barrel vaults sweeps downward faster than
    # the flanking brickwork. Follow the true cross section on either side.
    profile = ((-.149,-.008),(-.149,.048),(-.124,.068),(-.106,.068),
               (-.091,.088),(-.079,.078),(-.046,.102),(-.038,.12),
               (.038,.12),(.046,.102),(.079,.078),(.091,.088),
               (.106,.068),(.124,.068),(.149,.048),(.149,-.008))
    side = (SLATE, IVORY,BRASS,UMBER,PATINA,IVORY,BRASS)
    for k in range(4):
        a = (k+.5)*pi/2
        c,s = cos(a),sin(a)
        def p(t,d,h):
            dx,dy = t*c-d*s,t*s+d*c
            return x+dx,y+dy,ceiling(dx,dy)-h
        # The central channel follows the crease, so divide it at the ridge.
        cross_profile = profile[:8]+((0,.121),)+profile[8:]
        sweep(p,3.227,4.59,28,cross_profile,side+(TERRA,)*2+side[::-1])
        for j in range(11):
            a0 = 3.282+j*.118
            def lozenge(u,v,h):
                return p(a0+v,u,h)
            for sign in (-1,1):
                def petal(u,v,h):
                    return lozenge(u,sign*v,h)
                palm(petal, ((0,0,.118),(0,.018,.026,.121,.023),
                             (0,.047,.118)), FOIL,BRASS)
        # Chamfered collar over the end of the rib.
        def end(u,v,h):
            return p(4.53+v,u,h)
        sweep(end,-.154,.154,12,((-.064,-.005),(-.064,.124),
                   (-.043,.151),(-.013,.152),(.012,.137),(.012,-.015)),
              (SLATE,BRASS,IVORY,UMBER,SLATE))


LEAF = tuple(mat('leaf',c) for c in ('52613a','789043','586937',
               '727e41','80944e','375136','7e833c','66763a','858945'))
STALK = mat('wood','#6d522e')
VEIN = mat('leaf','#a4a059')


def blade(origin, angle, size, rng, detail):
    """Fold a lobed ivy leaf around the midrib, then curl the apex over."""
    tilt = rng.uniform(.14,1.19)
    u = (cos(angle)*cos(tilt),sin(angle)*cos(tilt),-sin(tilt))
    w = cross(u,(-sin(angle),cos(angle),0))
    twist = rng.uniform(-1.32,1.32)
    v = add(mul((-sin(angle),cos(angle),0),cos(twist)),mul(w,sin(twist)))
    n = cross(u,v)
    color = rng.choice(LEAF)
    droop = rng.uniform(.07,.24)
    fold = rng.uniform(.064,.2)
    def p(a,b,d=0):
        h = fold*(sin(pi*a)-abs(b)) - droop*a*a*a+d
        return add(origin,mul(add(mul(u,a),add(mul(v,b),mul(n,h))),size))
    tip = p(1,0)
    root, mid, bend = origin, p(.36,0), p(.68,0)
    for sign in (-1,1):
        radius = rng.uniform(.88,1.08)*sign
        outline = [p(a,b*radius) for a,b in (
            (-.13,.30),(.064,.396),(.213,.308),(.331,.537),
            (.417,.378),(.476,.217),(.652,.176),(.772,.09))]
        tri(root,outline[0],mid,color)
        for i in range(1,6):
            tri(outline[i-1],outline[i],mid,color)
        tri(mid,outline[5],bend,color)
        tri(outline[5],outline[6],bend,color)
        tri(outline[6],outline[7],bend,color)
        tri(outline[7],tip,bend,color)
        if detail:
            tri(p(.313,0,.005),p(.355,0,.005),
                p(.331,.512*radius,.012),VEIN)
    if detail:
        tube([p(0,0,.004),p(.36,0,.004),p(.68,0,.004),tip],
             [.0014,.0011,.00076,.00021],VEIN,4,caps=False)


def ivy(x,y,tier,rng):
    # Break the symmetry of the mosaic at a few patches of damp mortar.
    # Roots spill over the lip and trail down the outside of the light cone.
    centers = (rng.uniform(-.35,.17),rng.uniform(2.84,3.54),
               rng.uniform(1.34,2.14))
    for k, angle in enumerate(centers):
        span = rng.uniform(1.35,1.91) if k<2 else rng.uniform(.61,1.23)
        for j in range(7 if tier else 5):
            phi = angle + rng.uniform(-.196,.196)
            c,s = cos(phi),sin(phi)
            start = (x+1.79*c,y+1.79*s,ceiling(1.79*c,1.79*s)-.178)
            height = span*(1. if not j else rng.uniform(.23,.96))
            turns = rng.uniform(7,18)
            phase = rng.random()*tau
            swing = rng.uniform(-.15,.22)
            width = rng.uniform(.018,.056)
            count = ceil(height*18)
            path = []
            diam = []
            bare = j==3 or j==5
            for i in range(count+1):
                f = i/count
                a = phi+swing*f + width*sin(phase+turns*f)
                r = 1.925 + width*cos(phase+turns*f) + .043*f
                z = start[2]-.099-height*f
                path.append((x+r*cos(a),y+r*sin(a),z))
                diam.append((.006 if bare else .013)*(1-.91*f))
            tube([start]+path,[diam[0]]+diam,STALK,6)
            azimuth = rng.random()*tau
            for i in range(1,count):
                pos = path[i]
                if (not bare and rng.random()<.77) or rng.random()<.09:
                    azimuth += 2.4+rng.uniform(-.53,.61)
                    scale = rng.uniform(.094,.185)*(1-.46*i/count)
                    tip = add(pos,(.35*scale*cos(azimuth),.35*scale*sin(azimuth),-.033))
                    if hypot(tip[0]-x,tip[1]-y)<1.894:
                        # Keep broad lobes clear of the pupil.
                        azimuth = phi + rng.choice((-1,1))*1.18
                        tip = add(pos,(.35*scale*cos(azimuth),.35*scale*sin(azimuth),-.033))
                    cyl(pos,tip,.0027,VEIN,5,.0019,False)
                    blade(tip,azimuth,scale,rng,tier>0)
                if i%7==3:
                    # Wiry, corkscrewing tendrils become finer towards the tip.
                    a = rng.uniform(-1.12,1.12)+phi
                    u,v = (cos(a),sin(a),0),(-sin(a),cos(a),0)
                    curve = []
                    for l in range(23):
                        f = l/22
                        along = .13*f
                        side = .022*sin(f*16)
                        drop = -.18*f + .024*(cos(f*16)-1)
                        curve.append(add(pos,add(add(mul(u,along),mul(v,side)),(0,0,drop))))
                    tube(curve,[.0029-.0022*l/22 for l in range(23)],STALK,4)
            if bare:
                for i in range(2,count,3):
                    a = phi+rng.random()*pi
                    twig = [add(path[i],(.043*t*cos(a+2*t),.043*t*sin(a+2*t),
                                         -.28*t)) for t in (0,.2,.4,.6,.8,1)]
                    tube(twig,[.0033,.003,.0026,.0018,.0012,.00052],STALK,4)


def build():
    galleries()
    for x,y in SKYLIGHTS:
        tier = 2 if (x,y)==(0,0) else int((x,y) in ((-8,-16),(0,32),(8,16)))
        rng = Random(37826+73*x+293*y)
        aureole(x,y,tier,rng)
        ribs(x,y)
        ivy(x,y,tier,rng)

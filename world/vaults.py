"""Cross vaults of the cistern.

A web is one octant of the intersection of two cylindrical tunnels. Every
course bends over its tunnel at constant arc length. Running bond terminates
at the arrises and at the rim of the daylight shaft. The sculpted rings of
the oculus follow that doubly curved surface before rising into a round well.

All measurements here are metres, z measured from the surface of the water.
"""
from random import Random

from world.geo import *


SKYLIGHTS = ((0, 0), (-8, -16), (8, 16), (8, -24),
             (-16, 8), (16, -8), (0, 32), (0, -40))
SPRING = 6.60
R = 3.80
LIMIT = 3.50
COURSES = 25
LIME = ((201, 168, 130), (221, 193, 159), (184, 155, 119),
        (191, 165, 136), (197, 161, 125), (211, 181, 143),
        (184, 152, 116), (193, 162, 129), (175, 150, 128))
CLAY = ((156, 92, 63), (162, 95, 69), (177, 108, 78),
        (147, 90, 67), (164, 103, 76), (150, 84, 64),
        (129, 76, 57), (159, 96, 71), (165, 106, 77),
        (174, 104, 67), (149, 95, 73), (177, 114, 81))
MORTAR = mat('plaster', '#796453')
SHADOW = mat('stone', '#614e41')
RUST = mat('bronze', '#685231')
VERDIGRIS = mat('bronze', '#517162')
BAND = mat('granite', '#63514c')
GILT = mat('brass', '#c69349')
PALE = mat('stone', '#d2b392')


def tint(color, t):
    return tuple(round(c * t) for c in color)


def web(cx, cy, spring, transform, hole, rng):
    """Model the tapered courses, recessed mortar beds, spalled bevels."""
    ax, ay, bx, by = transform

    def p(x, y, z):
        return (cx + ax*x + bx*y, cy + ay*x + by*y, z)

    def cut(y):
        if hole and y < 1.94 / sqrt(2):
            return sqrt(1.94**2 - y*y)
        return y

    delta = asin(LIMIT / R) / COURSES
    for j in range(COURSES):
        t0, t1 = j * delta, (j+1) * delta
        y0, y1 = R * sin(t0), R * sin(t1)
        z0, z1 = spring + R * cos(t0), spring + R * cos(t1)
        x0, x1 = cut(y0), cut(y1)
        A, B = p(x0, y0, z0), p(LIMIT, y0, z0)
        C, D = p(LIMIT, y1, z1), p(x1, y1, z1)
        if j == COURSES-1:
            tri(A, B, C, MORTAR)
            continue
        quad(A, B, C, D, MORTAR)
        # Distribute the cut stones at the ends. Preserve the half-step
        # of alternating courses rather than tilting an entire row.
        span = LIMIT - max(x0, x1)
        n = max(1, round(span/.475))
        stagger = (.25 if j % 2 else -.25) * span/n
        joints = [LIMIT - k*span/n - stagger + rng.uniform(-.042, .042)
                  for k in range(1, n)]
        left0, left1 = x0, x1
        for right in list(reversed(joints)) + [LIMIT]:
            # One occasional lost brick exposes a bed of eroded plaster.
            if rng.random() < .007:
                left0 = left1 = right
                continue
            depth = rng.uniform(.020, .033)
            a = rng.uniform(.035, .053)
            b = rng.uniform(.946, .963)
            # A taper of the voussoirs towards the arch centre gives
            # the little raking edges that catch the daylight.
            def corner(u, side, inset, relief):
                x = left0 + (left1 - left0)*u + inset if side == 0 else right - inset
                y = y0 + (y1-y0)*u - relief*sin(t0 + delta*u)
                z = z0 + (z1-z0)*u - relief*cos(t0 + delta*u)
                return p(x, y, z)
            bevel = rng.uniform(.007, .015)
            chip = rng.uniform(.018, .055) if rng.random() < .18 else 0
            base = [corner(a,0,.005,-.003), corner(a,1,.005,-.003),
                    corner(b,1,.005,-.003), corner(b,0,.005,-.003)]
            face = [corner(a+.058,0,.005+bevel+chip,depth),
                    corner(a+.058,1,.005+bevel,depth),
                    corner(b-.061,1,.005+bevel,depth+.003),
                    corner(b-.061,0,.005+bevel,depth)]
            wet = 1.0
            if hole:
                distance = hypot(right, y0)
                wet -= .28 * max(0, 1 - abs(distance-2.1)*.86)
            if j > COURSES-5:
                wet *= 1 - .04*(j-(COURSES-5))
            material = mat('brick', tint(rng.choice(CLAY), wet*rng.uniform(.94,1.05)))
            quad(*face, material)
            for k in range(4):
                quad(base[k-1], base[k], face[k], face[k-1], material)
            left0 = left1 = right


def vault(x, y, rng):
    hole = (x, y) in SKYLIGHTS
    for sx in (-1, 1):
        for sy in (-1, 1):
            web(x, y, SPRING, (sx, 0, 0, sy), hole, rng)
            web(x, y, SPRING, (0, sy, sx, 0), hole, rng)


def join_sections(a, b, colors):
    for i, material in enumerate(colors):
        quad(a[i], b[i], b[i+1], a[i+1], material)


def seal(pt, offset, sign, rng):
    """A small sun seal let into each face of the keystone."""
    section = [(0.157, 0.000), (.149,.031), (.127,.031),
               (.118,.015), (.089,.020), (.037,.058)]
    metal = GILT if rng.random() > .27 else VERDIGRIS
    colors = [SHADOW, metal, RUST, VERDIGRIS, metal]
    def circle(t):
        return [pt(r*cos(t), sign*(offset + d), 3.34+r*sin(t))
                for r, d in section]
    center = pt(0, sign*(offset+.066), 3.34)
    old = circle(0)
    for i in range(1,13):
        new = circle(i*pi/6)
        join_sections(old, new, colors)
        tri(old[-1], new[-1], center, RUST)
        old = new


def soffit(pt, r, rng):
    """A four-pointed palm on the exposed underside of the closing stone."""
    aged = VERDIGRIS if rng.random() < .23 else GILT
    for sign in (-1, 1):
        for side in (-1, 1):
            base = pt(0, 0, r+.004)
            center = pt(0, sign*.144, r-.029)
            lower = pt(side*.089, sign*.061, r+.004)
            middle = pt(side*.119, sign*.154, r+.004)
            upper = pt(side*.069, sign*.278, r+.004)
            tip = pt(0, sign*.429, r+.004)
            tri(base, lower, center, RUST)
            tri(lower, middle, center, aged)
            tri(middle, upper, center, aged)
            tri(upper, tip, center, RUST)
    # A bronze boss at the intersection of the leaves.
    def line(t):
        return [pt(h*cos(t), h*sin(t), z+r) for h, z in
                ((.134,.006), (.109,-.047), (.085,-.047), (.078,-.041))]
    last = line(0)
    for k in range(1,13):
        now = line(k*pi/6)
        join_sections(last, now, [BAND, aged, RUST])
        tri(now[-1], last[-1], pt(0,0,r-.089), VERDIGRIS)
        last = now


def arch(cx, cy, along_y, rng):
    """An archivolt with voussoirs laid on a recessed mortar core."""
    def pt(x, d, z):
        if along_y:
            return (cx - d, cy + x, SPRING + z)
        return (cx + x, cy + d, SPRING + z)

    def section(t, profile):
        ct, st = cos(t), sin(t)
        return [pt(r*ct, d, r*st) for r, d in profile]

    wear = Random(53*cx + 1307*cy + int(along_y))

    def bed_joint(t, direction, profile, material):
        """Buckled radial arrises, sometimes lost at one projecting corner."""
        body = section(t, profile)
        flat = list(body)
        chip = wear.choice((0,1,2,7)) if wear.random() < .28 else -1
        for k in (0,1,2,7):
            radius, width = profile[k]
            depth = wear.uniform(.010,.022)
            if k == chip:
                depth += wear.uniform(.018,.049)
            cut = t + direction*depth/radius
            body[k] = pt(cos(cut)*radius, width, sin(cut)*radius)
            h = radius + depth*(.45 if k in (2,7) else .92)
            v = width - copysign(depth*.65, width)
            flat[k] = pt(cos(t)*h, v, sin(t)*h)
        for i,j in ((7,0), (0,1), (1,2)):
            quad(flat[i], flat[j], body[j], body[i], material)
        tri(flat[6], flat[7], body[7], material)
        tri(flat[3], flat[2], body[2], material)
        for j in range(1,7):
            tri(flat[0], flat[j], flat[j+1], material)
        return body

    n = 27
    step = pi/n
    core = ((3.87,-.511), (3.254,-.511), (3.254,.511),
            (3.87,.511), (3.87,-.511))
    core_mat = [SHADOW]*4
    for i in range(n):
        low, high = i*step, (i+1)*step
        join_sections(section(low, core), section(high, core), core_mat)
        key = i == n//2
        special = abs(i - n//2) in (6, 12)
        r = 3.045 if key else rng.uniform(3.128, 3.162)
        d = .662 if key else rng.uniform(.559, .598)
        material = mat('stone', tint(rng.choice(LIME), rng.uniform(.94,1.04)))
        if special:
            material = mat('marble', '#a37056')
        if key:
            material = mat('marble', '#e3c9a0')
        bevel = rng.uniform(.041, .081)
        wedge = ((r, .472), (r,-.472), (r+bevel,-d), (3.55,-d),
                 (3.625,-d+.045), (3.625,d-.045), (3.55,d),
                 (r+bevel,d))
        gap = rng.uniform(.0018, .0034)
        start = bed_joint(low+gap, 1, wedge, material)
        end = bed_joint(high-gap, -1, wedge, material)
        for j in range(8):
            quad(start[j-1], end[j-1], end[j], start[j], material)
        if key:
            soffit(pt, r*cos(step*.5-gap+.005), wear)
        for sign in (-1, 1):
            lost = rng.random() < .08
            trim = ((3.56,sign*.515), (3.606,sign*.638),
                    (3.675,sign*.638), (3.71,sign*.593),
                    (3.746,sign*.593), (3.797,sign*.504))
            colors = [BAND, RUST if lost else GILT, BAND, PALE, SHADOW]
            join_sections(section(low, trim), section(high, trim), colors)
            if key:
                seal(pt, d-.015, sign, rng)


def lunette(x, y, sx, sy, rng):
    """Blind fan pattern over each bay in the boundary wall."""
    def at(u, v, d):
        return (x + sy*u + sx*d, y - sx*u + sy*d, SPRING+v)

    quad(at(-4, 0, -.01), at(4, 0, -.01), at(4, 4, -.01),
         at(-4, 4, -.01), MORTAR)
    def radial(r, theta, depth):
        return at(r*cos(theta), r*sin(theta), -depth)

    # A stone sun disc with rays of varying lengths on a red plaster bed.
    for i in range(39):
        a, b = pi*i/39, pi*(i+1)/39
        edge = ((.40,.11), (.44,.09), (.54,.09), (.59,.055),
                (2.77,.055), (2.84,.086), (2.91,.086),
                (2.95,.067), (3.27,.065))
        stone = mat('stone', rng.choice(LIME))
        red = mat('brick', rng.choice(CLAY))
        colors = (SHADOW, GILT, BAND, red, SHADOW, RUST, PALE, stone)
        start = [radial(r,a,d) for r,d in edge]
        end = [radial(r,b,d) for r,d in edge]
        join_sections(start, end, colors)
        tri(at(0,0,-.165), start[0], end[0], RUST if i%2 else GILT)
        reach = 2.67 if i%2 else 1.41
        ap = radial(reach, .5*(a+b), .056)
        left = radial(.565, a+.012, .055)
        right = radial(.565, b-.012, .055)
        ridge = radial(.66, .5*(a+b), .143)
        tri(ridge, left, ap, stone)
        tri(ridge, ap, right, mat('stone', tint(rng.choice(LIME), .86)))
        tri(ridge, right, left, GILT)


def ivy(x, y, theta, size, rng):
    """Hang a few long roots with uneven clutches of young ivy."""
    foliage = ((54,78,40), (97,115,53), (80,98,54), (134,138,69),
               (75,89,52), (104,120,67))
    bark = mat('wood','#5d3d22')
    radius = 1.77
    ox, oy = x+radius*cos(theta), y+radius*sin(theta)
    n = max(5, round(12*size))
    ang = rng.random()*tau
    root = [(x+1.828*cos(theta), y+1.828*sin(theta), 10.31)]
    for j in range(n+1):
        t = j/n
        root.append((ox+.037*sin(ang+t*10)-.12*t,
                     oy+.035*cos(ang+t*12)-.03*t,
                     10.02 - t*size))
    tube(root, [.014]+[.011*(1-j/n)+.001 for j in range(n+1)], bark, n=5)
    leafed = rng.random() < .71
    for j in range(2, n+1):
        p = root[j]
        ang += 2.42 + rng.uniform(-.33,.33)
        u = (cos(ang), sin(ang), -.53)
        v = (-u[1], u[0], -.17)
        if leafed and rng.random() < .81:
            s = rng.uniform(.068,.135) * (1.-.41*j/n)
            m = mat('leaf',rng.choice(foliage))
            def point(a, b, d=0):
                return add(add(p,mul(u,s*a)),add(mul(v,s*b), (0,0,d*s)))
            tip = point(1,0,-.31)
            ridge = point(.53,0,.13)
            for sign in (-1, 1):
                a, b = point(.12, sign*.42), point(.43, sign*.27)
                c = point(.54, sign*.42)
                tri(p, a, ridge, m)
                tri(a, b, ridge, m)
                tri(b, c, ridge, m)
                tri(c, tip, ridge, m)
        if rng.random() < .16:
            d = rng.uniform(.061,.32)
            tube([p, add(p, mul(u,.074)), add(p,(u[0]*.115,
                  u[1]*.115,-d))], [.004,.003,.0005], bark, n=4)


def oculus(x, y, rng):
    def point(r, theta, dz, flat=False):
        a, b = r*cos(theta), r*sin(theta)
        z = dz if flat else SPRING + sqrt(R*R - min(a*a,b*b)) + dz
        return (x+a, y+b, z)

    # The frieze dips in the diagonals to meet the arrises of the vault.
    # A stone-lined shaft carries the full circular opening above the crown.
    bands = ((2.34, .042), (2.34, -.077), (2.28, -.147), (2.22, -.147),
             (2.19, -.117), (2.08, -.117), (2.04, -.158), (1.86, -.158),
             (1.83, -.198), (1.78, -.198), (1.75, -.15),
             (1.75, 10.51, True), (1.79, 10.55, True),
             (1.79, 11.03, True), (1.76, 11.06, True), (1.76,11.1,True),
             (2.34, 11.1, True), (2.34, .042))
    def section(t):
        return [point(p[0], t, *p[1:]) for p in bands]

    n = 96
    start = section(0)
    for i in range(n):
        low, high = i*tau/n, (i+1)*tau/n
        end = section(high)
        if i%2 == 0:
            slab = mat('stone', tint(rng.choice(LIME), .86))
        ringstone = mat('marble', rng.choice(LIME))
        trim = GILT if rng.random() > .13 else VERDIGRIS
        bricks = mat('brick', rng.choice(CLAY))
        colors = [SHADOW, slab, trim, RUST, BAND, SHADOW, ringstone, RUST,
                  trim, slab, slab, SHADOW, bricks, trim, BAND, SHADOW, MORTAR]
        join_sections(start, end, colors)
        # Inlaid bosses cut four ways in the recessed band.
        pp = (point(2.135,low,-.121), point(2.186,(low+high)*.5,-.121),
              point(2.135,high,-.121), point(2.085,(low+high)*.5,-.121))
        center = point(2.135,(low+high)*.5,-.15)
        for k in range(4):
            tri(pp[k-1], pp[k], center, trim)
        start = end

    for a in range(3):
        angle = rng.uniform(2.58,4.81) if a<2 else rng.random()*tau
        length = rng.uniform(.72, 1.89)
        for _ in range(rng.randint(3, 5)):
            ivy(x, y, angle+rng.uniform(-.16,.16),
                length*rng.uniform(.31,1), rng)


def roundel(x, y):
    """Opus tessellatum in the blind vaults along the two main aisles."""
    rng = Random(4701 + x + 191*y)
    z = SPRING + R - .166
    c = (x, y, z)
    lathe(c, [(.001,.012), (.654,.012), (.67,-.022), (.703,-.022),
              (.718,-.001), (.753,-.001), (.776,-.026), (.813,-.026),
              (.858,.042), (.858,.185)],
          [SHADOW, BAND, GILT, RUST, VERDIGRIS, RUST, PALE, BAND, SHADOW], n=64)
    lathe(c, [(.001,-.127), (.058,-.096), (.106,-.060), (.098,-.042),
              (.158,-.037), (.172,.021)], [RUST, GILT, RUST, BAND, PALE], n=24)
    bone = ((210,180,136), (227,203,156), (187,158,121))
    smalt = ((50,71,79), (43,70,69), (48,63,73))
    clay = ((135,61,44), (157,77,49), (156,97,62))
    # Eight petals and a stepped meander made of individually set tesserae.
    # The stonework is deliberately incomplete, in patches, on older bays.
    missing = rng.uniform(.0,.13)
    for row in range(10):
        radius = .159 + .049*row
        n = 48 if row < 3 else 80
        for i in range(n):
            if rng.random() < missing:
                continue
            start = tau*(i+.034)/n
            end = tau*(i+.966)/n
            outer = radius+.046
            phi = 4*(start+end)
            if row < 8:
                bloom = .59*cos(phi-.3*row) - abs(row-3.5)*.11
                palette = bone if bloom > .12 else smalt if bloom > -.24 else clay
            else:
                palette = bone if ((i//2)+row)%2 else smalt
            m = mat('ceramic', rng.choice(palette))
            d = z+rng.uniform(-.004,.003)
            p = [(x+r*cos(a), y+r*sin(a), d) for r, a in
                 ((radius,start),(outer,start),(outer,end),(radius,end))]
            quad(*p, m)
            for j in range(4):
                quad(p[j-1], p[j], (*p[j][:2],z+.013),
                     (*p[j-1][:2],z+.013), m)


def build():
    rng = Random(183124)
    for x in range(-24, 25, 8):
        for y in range(-40, 41, 8):
            vault(x, y, rng)
            if (not x or not y) and (x, y) not in SKYLIGHTS:
                roundel(x, y)
    for x in range(-24, 25, 8):
        for y in range(-44, 45, 8):
            arch(x, y, False, rng)
            if abs(y) == 44:
                lunette(x, y, 0, y//44, rng)
    for x in range(-28, 29, 8):
        for y in range(-40, 41, 8):
            arch(x, y, True, rng)
            if abs(x) == 28:
                lunette(x, y, x//28, 0, rng)
    for x, y in SKYLIGHTS:
        oculus(x, y, rng)

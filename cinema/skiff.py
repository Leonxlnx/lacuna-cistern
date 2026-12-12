"""Close-up skiff for the second cut. Dimensions in the keeper's local frame.

Run with python3 cinema/skiff.py. The project generator and its cache stay
independent. Only the two files under out/cinema are replaced.
"""
from contextlib import contextmanager
from math import cos, sin, pi, tau
import shutil
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

from world import geo as g, skiff as boat
from world.skiff import samples, brass, copper, cord, gilt, iron, walnut, pewter

base_loft = boat.ring_loft


def fair(points, steps):
    """Cubic Hermite interpolation with tangents scaled by chord length.

    The fourth coordinate, when present, is the local section radius.
    """
    chord = [g.length(g.sub(b, a)) for a, b in zip(points, points[1:])]
    deriv = []
    for i in range(len(points)):
        a, b = max(0, i - 1), min(len(points) - 1, i + 1)
        deriv.append([(q - p) / sum(chord[a:b]) for p, q in zip(points[a], points[b])])
    line = []
    for i, ds in enumerate(chord):
        for j in range(steps):
            t = j / steps
            u = 1 - t
            line.append(tuple(
                p*u*u*(1+2*t) + q*t*t*(1+2*u) + ds*t*u*(u*m - t*n)
                for p, q, m, n in zip(points[i], points[i+1], deriv[i], deriv[i+1])
            ))
    return [*line, points[-1]]


def planked_loft(rows, material, cap=True, smooth=False):
    """Fair long boards and smooth along the grain, keeping lap corners crisp."""
    if len(rows) < 10 or smooth:
        return base_loft(rows, material, cap, smooth)
    cols = [fair(col, 2) for col in zip(*rows)]
    for j, a in enumerate(cols):
        b = cols[(j+1) % len(cols)]
        strip = [p for pair in zip(a, b) for p in pair]
        quads = [(i, i+1, i+3, i+2) for i in range(0, len(strip)-2, 2)]
        m = material[j] if isinstance(material, list) else material
        g.mesh(strip, quads, m, smooth=True)
    if cap:
        m = material[0] if isinstance(material, list) else material
        g.cap(rows[0], m, True)
        g.cap(rows[-1], m)


def fittings(points, r, m, n=8, closed=False, caps=True):
    """Bent rails, brass scrolls and forked oar rests."""
    if isinstance(r, list):
        curve = fair([(*p, rad) for p, rad in zip(points, r)], 5)
        # A forcola is carved from a broad board. Its in-plane radius
        # narrows at the crook so that the inside of the fork never folds.
        path = [p[:3] for p in curve]
        for _ in range(5):
            path = [path[0]] + [
                g.mul(g.add(g.add(a, c),g.mul(b, 2)), .25)
                for a, b, c in zip(path, path[1:], path[2:])
            ] + [path[-1]]
        u = g.norm((1, 0, -.24))
        rows = []
        for i, p in enumerate(path):
            q = g.norm(g.sub(path[min(i+1, len(path)-1)], path[max(0, i-1)]))
            v = g.cross(q, u)
            w = .81 - .20*sin(pi*i/(len(path)-1))
            rows.append([g.add(p, g.mul(g.add(g.mul(u, x), g.mul(v, y*w)), curve[i][3]))
                         for x,y in g.ring(22)])
        base_loft(rows, m, False, True)
        g.cap(rows[0], m, True)
        g.cap(rows[-1], m)
        return
    elif not closed and len(points) > 2:
        is_vine = n == 4 and m == brass
        points = fair(points, 3 if is_vine else 2)
        n = max(14 if r > .008 else 10 if is_vine else 6, n)
    g.tube(points, r, m, n, closed, caps)


def bosses(a, b, r, m, n=12, r2=None, caps=True):
    """Pressed six-lobed brass rosettes with a domed bronze centre pin."""
    if r == .019 and m == brass:
        axis = g.norm(g.sub(b, a))
        u = g.norm(g.cross(axis, (0,0,1)))
        v = g.cross(u, axis)
        rows = []
        for h, width, relief in ((-.002, .79, .10),(.001, .99, .13),
                                  (.004, .91, .12),(.005, .65, .041),(.005, .41, 0)):
            ring = []
            for t in samples(0, tau, 36)[:-1]:
                d = r*(width + relief*cos(6*t))
                ring.append(g.add(g.add(a, g.mul(axis, h)),
                                  g.add(g.mul(u, d*cos(t)), g.mul(v, d*sin(t)))))
            rows.append(ring)
        base_loft(rows, brass, False, True)
        g.cap(rows[-1], brass)
    elif r == .009 and m == pewter:
        g.cyl(a, b, .0085, pewter, 18, .007)
        g.sphere(b, .0057, copper, 12, 6)
    else:
        g.cyl(a, b, r, m, n, r2, caps)


def stem():
    # The wooden core joins the original raked stem on a sloped socket.
    # In the crest plane the section axis follows the centreline. The
    # copper shoe and its beading use exactly the same moving frame.
    controls = [
        (2.134, .681, .053), (2.157, .738, .051), (2.19, .794, .045),
        (2.202, .843, .038), (2.194, .888, .033), (2.163, .923, .029),
        (2.116, .939, .025), (2.068, .936, .023), (2.031, .918, .020),
        (2.011, .894, .018), (2.009, .873, .016), (2.019, .857, .014),
        (2.035, .854, .012), (2.047, .865, .009), (2.048, .872, .007),
    ]
    curve = fair([(0, y, z, r) for y, z, r in controls], 6)
    radii = [p[3] for p in curve]
    path = [p[:3] for p in curve]
    tangent = [g.norm(g.sub(path[min(i+1, len(path)-1)], path[max(i-1, 0)]))
               for i in range(len(path))]
    side = (1, 0, 0)
    out = [g.cross(t, side) for t in tangent]

    def at(i, a, scale=1):
        ray = g.add(g.mul(out[i], cos(a)), g.mul(side, .93*sin(a)))
        return g.add(path[i], g.mul(ray, radii[i]*scale))

    rows = [[at(i, tau*j/40) for j in range(40)] for i in range(len(path))]
    base_loft(rows, walnut, False, True)
    g.cap(rows[0], walnut, True)
    g.cap(rows[-1], walnut)
    g.sphere(path[-1], .0087, brass, 20, 10)

    # A domed copper shoe, seated half-round brass edge wires, and two
    # raised mouldings flanking the centre bead. Brads follow the bend.
    mesh = []
    for i in range(len(path)):
        width = .20 + .03*cos(pi*i/len(path))
        mesh.append([at(i, width*j/4, 1.019 + .014*(1-(j/4)**2)) for j in range(-4, 5)])
    quads = [(i+j, i+j+1, i+j+10, i+j+9)
             for i in range(0, (len(path)-1)*9, 9) for j in range(8)]
    g.mesh([v for row in mesh for v in row], quads, copper, smooth=True)
    for sign in (-1, 1):
        g.tube([row[0 if sign < 0 else -1] for row in mesh],
               [.067*r for r in radii], brass, 10)
        for a, width, m in ((1.24, .093, walnut), (1.55, .108, brass), (1.89, .089, walnut)):
            g.tube([at(i, a*sign, .987) for i in range(len(path))],
                   [width*r for r in radii], m, 10)
    for i in (9, 17, 26, 34, 43, 53, 65, 75):
        g.sphere(at(i, 0, 1.021), min(.005, .125*radii[i]), gilt, 12, 6)

    axis = g.norm((0, .38, 1))
    for h in (.279, .328, .408, .485):
        p = (0, 2.148+(h-.718)*.38+.063, h)
        g.cyl(p, g.add(p, (0, .011, -.004)), .011, brass, 16, .007)
    for h in (.551, .575, .615, .688, .727):
        centre = (0, 2.148+(h-.718)*.38, h)
        g.torus(centre, .055, .007, copper if h < .6 else brass, 38, 10, axis)
    g.cyl((0, 2.1366, .688), (0, 2.15142, .727), .055, copper, 40, .054)
    for sign in (-1, 1):
        g.torus((sign*.049, 2.111, .654), .026, .006, pewter, 24, 8, side)
        g.sphere((sign*.055, 2.143, .705), (.006, .009, .009), brass, 16, 8)
    for index in (70, 73):
        g.torus(path[index], .975*radii[index], .0024, brass, 22, 8, tangent[index])


def lamp():
    x, y, z = boat.lamp

    def post(h):
        return (.248, y, h)

    def at(h):
        return (x, y, z+h)

    def spoke(a, r, h):
        return (x + r*cos(a), y + r*sin(a), z+h)

    # Forged gooseneck and a riveted cast foot. The hemp grip is a
    # continuous helix with the two loose ends tucked against the shaft.
    g.lathe(post(.522), [(.071,-.052),(.071,.011),(.062,.019),(.038,.023),(.027,.039),
                         (.027,.102),(.021,.11)], [walnut,brass,copper,copper,iron,brass], 44)
    for a in range(6):
        g.sphere(g.add(post(.54), (.053*cos(a*pi/3),.053*sin(a*pi/3),0)),
                 (.005,.005,.0035), brass, 12, 6)
    g.cyl(post(.575), post(1.184), .014, iron, 20, .013)
    hook = [(.248,1.173),(.248,1.206),(.244,1.25),(.225,1.32),(.192,1.371),
            (.144,1.4),(.088,1.404),(.041,1.388),(.01,1.354),(.001,1.322),
            (.009,1.306),(.028,1.306),(.039,1.327)]
    bend = fair([(u, y, h) for u, h in hook], 5)
    taper = [.013 - .006*min(1,max(0,(i-35)/17)) for i in range(len(bend))]
    g.tube(bend, taper, iron, 20)
    g.sphere((.039, y, 1.327), .009, iron, 16, 10)
    filigree = [(.249,.94,.011),(.236,1.093,.010),(.207,1.22,.008),(.171,1.295,.008),
                (.133,1.323,.007),(.107,1.324,.007),(.093,1.307,.007),(.096,1.287,.006),
                (.11,1.272,.005),(.13,1.276,.004)]
    arc = fair([(u,y,h,r) for u,h,r in filigree], 5)
    g.tube([p[:3] for p in arc], [p[3] for p in arc], brass, 12)
    g.sphere(arc[-1][:3], .006, brass, 14, 8)
    for h in (.64,.766,.81,.971,1.183,1.211):
        g.torus(post(h), .015, .004, brass, 24, 8)
    turns = []
    for t in samples(0, 14, 280):
        r = .016 - .005*max(0, 1-3*min(t, 14-t))
        turns.append(g.add(post(.645 + .00835*t), (r*cos(t*tau),r*sin(t*tau),0)))
    g.tube(turns, .0044, cord, 8)

    # Wick chamber, scalloped reflector, diagonal cage wires. The bail
    # passes through a pair of bronze hinge pins at the sides of the hood.
    g.torus(at(.233), .018, .004, brass, 28, 8, (1,0,0))
    g.tube([(x+.097*cos(t), y, z+.133+.087*sin(t)) for t in samples(0,pi,50)],
           .005, pewter, 12)
    g.lathe(boat.lamp, [(.001,-.164),(.071,-.164),(.08,-.16),(.079,-.152),(.071,-.146),
                        (.071,-.141),(.083,-.133),(.086,-.113),(.079,-.102),(.066,-.099),
                        (.066,-.094),(.097,-.086),(.097,-.078),(.091,-.073),(.055,-.071)],
            [iron,brass,brass,iron,pewter,copper,copper,copper,gilt,iron,copper,
             brass,brass,iron], 56)
    g.lathe(boat.lamp, [(.053,-.073),(.063,-.058),(.067,-.032),(.061,-.008),
                        (.052,.028),(.052,.083)],
            [g.mat('glow','#ec7426'),g.mat('flame','#ffa037'),g.mat('flame','#ffbe5e'),
             g.mat('flame','#ffad45'),g.mat('glow','#ff932b')], 48)
    for i in range(8):
        a = (i+.5)*pi/4
        g.cyl(spoke(a,.083,-.077), spoke(a,.083,.084), .0054, iron, 12)
        for sign in (-1,1):
            wire = [spoke(a + sign*t*pi/4, .081 - .003*sin(pi*t), -.064 + .142*t)
                    for t in samples(0, 1, 10)]
            g.tube(wire, .0024, brass, 8)
        for h in (-.061, .063):
            g.sphere(spoke(a,.085,h), .0062, brass, 12, 6)
    for h in (-.06,.062):
        g.torus(at(h), .081, .0038, brass, 40, 8)
    g.lathe(boat.lamp, [(.051,.075),(.098,.075),(.104,.082),(.104,.089),(.087,.091),
                        (.071,.11),(.066,.118),(.064,.12)],
            [iron,brass,gilt,pewter,copper,copper,brass], 64)
    g.lathe(boat.lamp, [(.063,.138),(.073,.139),(.073,.146),(.066,.147),(.046,.159),
                        (.029,.164),(.022,.174),(.001,.175)],
            [pewter,brass,pewter,copper,copper,gilt,brass], 64)
    # Open slots in the vent ring let the light out between vertical webs.
    g.cyl(at(.113), at(.14), .046, g.mat('glow','#bc5320'), 40)
    for i in range(16):
        a = i*tau/16
        rows = [[spoke(b,r,h) for r,h in ((.058,.119),(.065,.119),(.065,.139),(.058,.139))]
                for b in samples(a-.123, a+.123, 4)]
        base_loft(rows, iron)
        g.sphere(spoke(a,.065,.129), .0042, brass, 10, 5)
    for sign in (-1,1):
        g.cyl((x+sign*.059,y,z+.13), (x+sign*.099,y,z+.13), .007, copper, 12)
        g.sphere((x+sign*.097,y,z+.13), .01, brass, 16, 8)
    g.light(boat.lamp, '#ffa24e', 4.6, .15)


def fabric_loft(rows, m, cap=True, smooth=False):
    if m == boat.azure and cap and smooth:
        # Draw the non-planar cloth into the basket. A single flat polygon
        # would bridge the folds and leave triangles facing the wrong way.
        base_loft(rows, m, False, True)
        for rim, drop in ((rows[0][::-1], -.045), (rows[-1], 0)):
            centre = tuple(sum(col)/len(rim) for col in zip(*rim))
            centre = g.add(centre, (0, 0, drop))
            for i, p in enumerate(rim):
                g.tri(centre, rim[i-1], p, m)
    elif smooth and isinstance(m, list) and m[0] == cord:
        # Resolve the original three-lobed coil as intertwined hemp strands.
        # Spinning the cross-section alone can invert its inside triangles.
        path = fair([tuple(sum(col)/len(row) for col in zip(*row)) for row in rows], 2)
        fibres = [[], [], []]
        phase = 0
        for i, p in enumerate(path):
            previous = path[max(0, i-1)]
            phase += g.length(g.sub(p, previous))*tau/.083
            t = g.norm(g.sub(path[min(i+1, len(path)-1)], previous))
            u = g.norm(g.cross(t, (0,0,1)))
            v = g.cross(u, t)
            for k, fibre in enumerate(fibres):
                a = phase + k*tau/3
                r = g.add(g.mul(u, cos(a)), g.mul(v, sin(a)))
                fibre.append(g.add(p, g.mul(r, .006)))
        for strand, col in zip(fibres, (cord, boat.hemp, g.mat('rope','#ad8251'))):
            g.tube(strand, .00645, col, 7)
    else:
        base_loft(rows, m, cap, smooth)


def spiral(points, r, m, n=8, closed=False, caps=True):
    if m == g.mat('cloth','#63251b'):
        x = points[0][0]
        sign = -1 if x < 0 else 1
        points = []
        for a in samples(0, 6*pi, 166):
            radius = .012+.00595*a
            radius += (radius/.125)*(.003*sin(a*7+sign*1.94)+.0016*cos(a*13+sign*3.55))
            points.append((x, -.785+radius*cos(a), .366+radius*sin(a)))
        n = 8
    g.tube(points, r, m, n, closed, caps)


@contextmanager
def tools(**custom):
    """Use alternate sweeps only while building the matching parts."""
    original = {name: getattr(boat, name) for name in custom}
    try:
        vars(boat).update(custom)
        yield
    finally:
        vars(boat).update(original)


def build():
    """Retain the original random stream for the planks and furnishings."""
    rng = boat.random.Random(2749)
    with tools(ring_loft=planked_loft, tube=fittings):
        with tools(cyl=bosses):
            boat.planking(rng)
        boat.framing(rng)
        boat.row_gear()
    stem()
    lamp()
    with tools(ring_loft=fabric_loft):
        boat.tackle()
        with tools(tube=spiral):
            boat.bedding()
        boat.basket(rng)
    boat.provisions()
    boat.fenders()
    boat.wind_roses()


def export():
    destination = ROOT / 'out/cinema'
    destination.mkdir(parents=True, exist_ok=True)
    g.count, g.lights = 0, []
    with tempfile.TemporaryDirectory(prefix='lacuna-skiff-') as tmp:
        triangles = Path(tmp) / 'skiff.tri'
        lights = Path(tmp) / 'skiff.lights'
        with triangles.open('wb', buffering=2**20) as g.output:
            build()
        assert triangles.stat().st_size == 76*g.count and len(g.lights) == 1
        lights.write_text(''.join(' '.join(map(str, row)) + '\n' for row in g.lights))
        for file in (triangles, lights):
            shutil.move(file, destination/file.name)
    print(f'cinema/skiff: {g.count:,} faces, {len(g.lights)} light')


if __name__ == '__main__':
    export()

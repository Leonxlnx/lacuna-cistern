"""Garden court seen through the bronze leaves of the north portal.

All coordinates are in metres, continuing the stairs beyond the vestibule.
Run python3 cinema/court.py to write the separate court mesh.
"""
from math import cos, sin, tau, pi, sqrt
from pathlib import Path
from random import Random
import os
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
from world import geo as g

limestone = g.mat('stone', '#e3ceaa')
paving = g.mat('stone', '#ccb995')
cream = g.mat('marble', '#eddcb9')
ochre = g.mat('plaster', '#ce9565')
tile = g.mat('brick', '#bf704e')
earth = g.mat('plain', '#744f30')
bark = g.mat('wood', '#7b6a51')
bronze = g.mat('bronze', '#96703c')
court_z = 2.07
spring = 5.84
bay = 3.78


def tint(rng, base, span=15):
    delta = rng.uniform(-span, span)
    return g.mat(g.kinds[base[0]], [v+delta for v in base[1:]])


def steps(rng):
    # The bronze gate has a threshold at 1.05. Every riser has a slightly
    # overhanging bullnose, with staggered joints in the facing stone.
    for j in range(6):
        y, z = 45.46+j*.39, 1.05+.17*(j+1)
        xs = [-2.26, -.86+.29*(j % 2), .59+.29*(j % 2), 2.26]
        for x0, x1 in zip(xs, xs[1:]):
            x = (x0+x1)/2
            g.box((x,y+.195,z-.115), (x1-x0-.003,.39,.118), tint(rng,paving), bevel=.006)
            g.box((x,y+.183,z-.030), (x1-x0-.003,.414,.060), tint(rng,cream), bevel=.011)
    for sign in (-1,1):
        for j in range(3):
            y, top = 45.46+.78*(j+.5), 1.74+.34*j
            g.box((sign*2.15,y,(top+1)/2), (.40,.78,top-1), limestone, bevel=.012)
            g.box((sign*2.15,y,top+.035), (.49,.78,.07), cream, bevel=.012)
    for j in range(22):
        for i in range(-4,5):
            g.box((i*1.14+.57*(j%2),48.19+.78*j,court_z-.067),
                  (1.138,.777,.134), tint(rng,paving), bevel=.011)
    # Low balustrade on the far edge. The skyline remains open.
    for z, height, width, material in ((.21,.42,.45,limestone),
            (.445,.071,.50,cream),(.827,.066,.52,cream),(.901,.093,.48,limestone)):
        g.box((0,64.12,court_z+z),(11,width,height),material,bevel=.012)
    for j in range(-11,12):
        g.lathe((j*.44,64.12,court_z+.47),[(.11,0),(.11,.042),(.082,.083),
                (.067,.242),(.111,.293),(.111,.331)],cream,n=12)


def pier(sign,y):
    # A tapered shaft between a double torus base and a Tuscan capital.
    x = sign*2.43
    g.box((x,y,court_z+.15),(.85,.85,.30), limestone, bevel=.012)
    g.box((x,y,court_z+.33),(.92,.92,.08),cream,bevel=.009)
    profile = [(.40,.37),(.40,.42),(.32,.44),(.36,.48),(.375,.51),(.36,.54),
               (.288,.58),(.288,.623),(.302,.72),(.307,1.21),(.288,2.1),
               (.262,3.04),(.293,3.08),(.293,3.13),(.278,3.158),(.278,3.31),
               (.309,3.35),(.34,3.37),(.382,3.422),(.418,3.495),(.418,3.532)]
    g.lathe((x,y,court_z),profile,cream,n=32)
    g.torus((x,y,court_z+3.256),.278,.009,bronze,n=24,k=6)
    g.box((x,y,spring-.17),(.887,.887,.148),limestone,bevel=.012)
    g.box((x,y,spring-.049),(.954,.954,.105),cream,bevel=.012)


def arcade(rng, sign):
    # Radial voussoirs follow the side of the garden. Their depth and the
    # recessed spandrels both remain visible in perspective through the gate.
    start = 49.91
    for j in range(5):
        pier(sign,start+j*bay)
    for j in range(4):
        yc, x = start+bay*(j+.5), sign*2.43

        def point(d,t,r):
            return x+sign*d, yc+r*cos(t), spring+r*sin(t)

        def course(a,b,r,s,d0,d1,m):
            ends = []
            for t in (a,b):
                ends.append([point(d,t,rad) for rad,d in
                             [(r,d0),(s,d0),(s,d1),(r,d1)]])
            for i in range(4):
                g.quad(ends[0][i-1],ends[0][i],ends[1][i],ends[1][i-1],m)
            g.quad(*ends[0],m)
            g.quad(*reversed(ends[1]),m)

        for i in range(31):
            a,b = pi*(i+.007)/31, pi*(i+.993)/31
            course(a,b,1.505,1.827,-.364,.363,tint(rng,limestone))
            course(a,b,1.827,1.89,-.389,.363,cream)
            for d in (-.311,.331):
                p,q = point(d,a,1.89),point(d,b,1.89)
                g.quad(p,q,(*q[:2],7.875),(*p[:2],7.875),ochre)
        for z,thick,width,col in [(7.88,.129,.84,limestone),(7.98,.089,.947,cream),
                                  (8.132,.216,.79,ochre),(8.277,.102,.902,tile)]:
            g.box((x,yc,z),(width,bay,thick),col,bevel=.009)
        for k in range(21):
            y = yc-bay/2+(k+.5)*bay/21
            g.cyl((x-.48,y,8.314),(x+.48,y,8.314),.065,tint(rng,tile),10)


def foliage(rng, center, size, palette, count, slender=False):
    """Individual keeled leaves in a wind-combed spray."""
    az = rng.uniform(0,tau)
    for _ in range(count):
        u,t = rng.uniform(-1,1),rng.uniform(0,tau)
        r = rng.random()**(1/3)
        f = r*sqrt(1-u*u)
        root = g.add(center,(size[0]*f*cos(t),size[1]*f*sin(t),size[2]*r*u))
        a = az+rng.uniform(-1.3,1.3)
        lift = rng.uniform(.72,1.6) if slender else rng.uniform(-.48,.61)
        length = rng.uniform(.112,.246) if slender else rng.uniform(.065,.139)
        width = rng.uniform(.021,.049) if slender else rng.uniform(.009,.025)
        tip = g.add(root,g.mul(g.norm((cos(a),sin(a),lift)),length))
        side = g.mul((-sin(a),cos(a),rng.uniform(-1.08,1.08)),width)
        mid = g.mul(g.add(root,tip),.5)
        ridge = g.add(mid,(0,0,width*.65))
        m = g.mat('leaf',rng.choice(palette))
        g.quad(root,g.sub(mid,side),tip,ridge,m)
        g.quad(root,ridge,tip,g.add(mid,side),m)


def cypress(rng):
    x,y = 1.59,54.1
    leaves = ['#486137','#6b7b42','#3e5b3e','#859156','#546b44']
    g.box((x,y,court_z+.19),(1.06,1.19,.38),limestone,bevel=.025)
    g.box((x,y,court_z+.39),(1.13,1.24,.126),cream,bevel=.017)
    g.box((x,y,court_z+.45),(.923,1.046,.027),earth)
    g.cyl((x,y,2.51),(x-.106,y,7.53),.109,bark,14,r2=.017)
    for i in range(104):
        f = i/104
        a = i*2.39996
        width = (.465-.418*f**1.8)*rng.uniform(.59,1.04)
        z = 2.97+f*4.86
        size = .19-.142*f**2
        p = x-.106*f+width*cos(a), y+width*sin(a), z
        g.cyl((x-.106*f,y,z-.32),p,.019,bark,5,r2=.005,caps=False)
        foliage(rng,p,(size,size,1.42*size),leaves,52,True)


def olive(rng):
    x,y = -2.04,49.05
    leaves = ['#9fab75','#889e61','#6b7f45','#b5bc85','#627d4d','#a0af89']
    g.tube([(x,y,2.02),(x+.09,y,2.43),(x+.24,y-.077,2.89),
            (x+.18,y,3.18),(x+.08,y+.03,3.44)],
           [.227,.193,.131,.148,.112],bark,14)
    for j in range(7):
        a = j*2.39996
        reach = rng.uniform(.62,1.21)
        end = x+.22+reach*cos(a), y+reach*sin(a), rng.uniform(3.84,5.55)
        start = x+.18,y,3.18
        mid = g.add(g.mul(g.add(end,start),.5),(-.12,.145,.05))
        g.tube([start,mid,end],[.083,.054,.029],bark,9)
        for i in range(6):
            b = i*2.39996+a
            branch = g.add(end,(.49*cos(b),.49*sin(b),rng.uniform(.074,.66)))
            fork = g.add(g.mul(g.add(branch,end),.5),(.069,-.066,.07))
            g.tube([end,fork,branch],[.035,.021,.009],bark,6)
            for k in range(6):
                t = rng.uniform(0,tau)
                spray = g.add(branch,(.275*cos(t),.275*sin(t),rng.uniform(-.09,.295)))
                g.cyl(branch,spray,.008,bark,5,r2=.003,caps=False)
                foliage(rng,spray,(.218,.219,.18),leaves,39)


def build():
    rng = Random(54071)
    steps(rng)
    for side in (-1,1):
        arcade(rng,side)
    cypress(rng)
    olive(rng)


def export():
    destination = ROOT / 'out/cinema'
    destination.mkdir(parents=True,exist_ok=True)
    g.count, g.lights = 0, []
    with tempfile.TemporaryDirectory(dir=destination) as tmp:
        triangles = Path(tmp)/'court.tri'
        lights = Path(tmp)/'court.lights'
        with triangles.open('wb',buffering=2**20) as g.output:
            build()
        assert triangles.stat().st_size == 76*g.count and not g.lights
        lights.write_text('')
        for p in (triangles,lights):
            os.replace(p,destination/p.name)
    print(f'cinema/court: {g.count:,} faces, {len(g.lights)} lights')


if __name__ == '__main__':
    export()

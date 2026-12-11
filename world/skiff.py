"""Sandolo for the cistern keeper. Metres, starboard +X, stem +Y, load line at 0.

The hull is lofted from developed strakes. Ribs, trunnels, wale ornament and
foredeck are taken from the same stations so they follow the twist of the hull.
"""
from world.geo import *
import random


oak = mat('wood','#914e2b')
larch = mat('wood','#b67543')
pine = mat('wood','#d59a5e')
walnut = mat('wood','#61331e')
tar = mat('wood','#301d1a')
lacquer = mat('wood','#97281d')
copper = mat('bronze','#a85b32')
pewter = mat('bronze','#7e7150')
brass = mat('brass','#de994a')
gilt = mat('gold','#f5bd5a')
iron = mat('iron','#493933')
cord = mat('rope','#c39255')
hemp = mat('rope','#80623b')
saffron = mat('cloth','#d59243')
madder = mat('cloth','#ac3021')
linen = mat('cloth','#ead0a3')
azure = mat('cloth','#27575a')
leather = mat('plain','#633422')

lamp = (0.017,1.31,1.06)


def ring_loft(rings, m, cap=True, smooth=False):
    """Sweep a polygon, optionally coloring the strips separately."""
    width = len(rings[0])
    verts = [point for ring in rings for point in ring]
    faces = []
    for i in range(len(rings)-1):
        for j in range(width):
            p = width*i + j
            q = width*i + (j+1)%width
            faces.append((p,q,q+width,p+width))
    if isinstance(m,list):
        m = m * (len(rings)-1)
    if cap:
        faces.extend([tuple(reversed(range(width))), tuple(range(len(verts)-width,len(verts)))])
        if isinstance(m,list):
            m.extend([m[0],m[0]])
    mesh(verts,faces,m,smooth=smooth)


def end_knob(c,r,m,n,rings):
    """Truncated poles let the turned end grain close on a tiny flat."""
    rows=[[add(c,(r[0]*cos(a)*x,r[1]*cos(a)*y,r[2]*sin(a)))
           for x,y in ring(n)] for a in samples(-1.486,1.486,rings)]
    ring_loft(rows,m,True,True)


def samples(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]


def station(s, h, side=1, dx=0., dz=0.):
    """Longitudinal station -1..1 and height fraction from chine to gunwale."""
    sheer = .368 + .19*s*s + .058*s + .057*s**5 + .045*abs(s)**6
    chine = -.287 + .188*s**4 + .051*s**5
    y = 1.858*s + (.29 if s>0 else -.158)*s**4*h
    w = .756*(1-(.961 if s>=0 else .498)*abs(s)**2.32)
    w *= .662 + .388*h + .075*sin(h*3.21) - .05*h*h
    return side*(w+dx), y, chine+(sheer-chine)*h+dz


def planking(rng):
    # The lower edge of each lap projects over the plank below it.
    stations = samples(-1,1,62)
    paints = [tar, walnut, mat('wood','#754023'), oak, mat('wood','#814222'),
              mat('wood','#9b542b'), mat('wood','#6d3020'), lacquer]
    for side in (-1,1):
        for i,col in enumerate(paints):
            a,b = i/8,(i+1)/8
            shape = [(a,.006,.003),(a,.012,.007),(b,.0,.001),
                     (b,-.004,.003),(b,-.027,0),(a,-.026,0)]
            ring_loft([[station(s,h,side,x,z) for h,x,z in shape] for s in stations],
                      [col,col,col,tar,col,tar])

        # Bronze-beaded rubbing strake and cap rail inlaid in pale pearwood.
        for h,x,z,r,m in [(.865,.004,0,.022,tar),(.879,.023,.003,.006,brass),
                          (.821,.018,0,.005,larch),(1,-.027,.023,.026,walnut),
                          (1,.009,.018,.021,oak),(1,.024,.027,.008,pine)]:
            tube([station(s,h,side,x,z) for s in stations],r,m,8)
        # Scars reflect an old, often beached boat. Tapered chips follow wood fibers.
        for i in range(171):
            s = rng.uniform(-.98,.93)
            n = rng.randint(4,7)
            h = (n+rng.uniform(.16,.88))/8
            d = min(rng.uniform(.008,.102),.984-s)
            slope = rng.uniform(-.006,.006)
            size = rng.uniform(.0018,.0058)
            def nick(t,y):
                return station(s+d*t,h+slope*t,side,.014-(8*(h+t*slope)-n)*.011,y)
            quad(nick(0,0),nick(.29,size),nick(1,0),nick(.54,-.0009),
                 rng.choice([oak,oak,walnut,tar]))
        # Wale vines, alternately beaten copper and gilt, end at painted rosettes.
        for i in range(-9,10):
            s=i*.101
            c = station(s,.938,side,.008)
            r = norm(sub(station(s+.02,.938,side), station(s-.02,.938,side)))
            n = (side*r[1],-side*r[0],0)
            for k in (-1,1):
                strip = [station(s+k*t*.046,.938+.026*sin(t*2*pi),side,.010-.003*sin(t*2*pi))
                         for t in samples(0,1,10)]
                tube(strip,.0027,brass,4)
            cyl(c,add(c,mul(n,.005)),.019,brass,8,r2=.014)
            cyl(add(c,mul(n,.004)),add(c,mul(n,.007)),.009,pewter,6)
        for s in samples(-.95,.95,17):
            for i in range(3,8):
                p=station(s,(i+.22)/8,side,.009)
                cyl(p,add(p,(side*.006,0,0)),.0067,copper,6,r2=.004)
    # Bottom, transom and the sawn oak stem cap.
    ring_loft([[station(s,0,k,0,dz) for k,dz in ((1,0),(-1,0),(-1,-.035),(1,-.035))]
               for s in stations],tar)
    for i in range(8):
        ring_loft([[add(station(-1,h,k), (0,y,0)) for k,y in ((1,0),(-1,0),(-1,.03),(1,.03))]
                   for h in (i/8+.002,(i+1)/8)],paints[i])
    tube([station(-1,1,k,0,.017) for k in (-1,1)],.038,walnut,10)
    tube([station(-1,.88,k,0,0) for k in (-1,1)],.013,brass,8)
    for dy,col,r in [(0,walnut,.054),(.047,copper,.018)]:
        tube([(0,station(1,h)[1]+dy,station(1,h)[2]) for h in samples(-.025,1.007,12)],r,col,10)


def framing(rng):
    # Continuous bent oak frames.
    for i,s in enumerate(samples(-.9,.9,15)):
        for side in (-1,1):
            ring_loft([[station(s+q,h,side,x) for x,q in
                        [(-.017,-.015),(-.017,.015),(-.065,.015),(-.075,.012),
                         (-.075,-.012),(-.065,-.015)]] for h in samples(0,1.018,10)],
                      [walnut,oak,larch,oak,larch,oak])
            c=station(s,.95,side,-.074)
            cyl(c,add(c,(-side*.005,0,0)),.008,pewter,7)
    for k in (-1,1):
        tube([station(s,.707,k,-.08) for s in samples(-.96,.935,44)],.025,walnut,7)
        tube([station(s,.262,k,-.073) for s in samples(-.96,.90,44)],.02,oak,6)
    # Removable sole boards, with a sprung sheer.
    for i in range(-4,5):
        stations = samples(-.903,.804,28)
        def point(s,dx,z):
            w,y,_=station(s,.318)
            return ((i+dx)*(w-.067)/4.5, y, -.074+.125*s**4+z)
        ring_loft([[point(s,x,z) for x,z in [(-.48,0),(-.44,.004),(.44,.004),
                                              (.48,0),(.48,-.021),(-.48,-.021)]]
                    for s in stations],rng.choice([oak,oak,walnut,larch]))
        for s in [-.73,-.235,.12,.43,.63]:
            p=point(s,0,.003)
            cyl(p,add(p,(0,0,.003)),.006,iron,6)

    # Two low, pegged thwarts with mortised knees.
    for s in [-.42,.206]:
        w,y,z = station(s,.755)
        for d in (-1,1):
            box((0,y+.061*d,z),(2*w-.101,.119,.052),oak,bevel=.008)
            for k in (-1,1):
                x = k*(w-.14)
                box((x,y+.061*d,z+.025),(.011,.102,.003),larch)
                for q in (.072,.205):
                    cyl((k*(w-q),y+.061*d,z+.024),(k*(w-q),y+.061*d,z+.029),.008,brass,8)
            box((0,y+.11*d,z+.025),(2*w-.16,.005,.003),pine)
        for k in (-1,1):
            box((k*(w-.127),y,z-.052),(.176,.279,.057),walnut,bevel=.008)
            box((k*(w-.14),y,(z-.1)/2),(.07,.1,z+.056),oak,bevel=.007)

    # Foredeck and stern sheets. Planks cut across, with a slight camber.
    for a,b,n in [(.586,.991,10),(-1,-.737,6)]:
        d=(b-a)/n
        for i in range(n):
            def xyz(s,f,h):
                w,y,z=station(s,.983)
                return (f*(w-.025),y,z+h+(1-f**2)*.018)
            ring_loft([[xyz(s,f,h) for s,h in [(u,.001),(u+.002,.005),(v-.002,.005),
                                                 (v,.001),(v,-.03),(u,-.03)]]
                       for u,v in [(a+d*i+.0008,a+d*(i+1)-.0008)] for f in samples(-1,1,10)],
                      rng.choice([oak,larch,oak]))
            for f in (-.81,.81):
                p=xyz(a+d*(i+.5),f,.003)
                cyl(p,add(p,(0,0,.005)),.006,copper,6)
        tube([station(a if a>0 else b,.968,k,-.038,-.014) for k in (-1,1)],.031,walnut,8)


def lamp_and_stem():
    # Wrought iron gooseneck with hand-wrapped heel and concentric hanging rings.
    def p(x,z):
        return (x,lamp[1],z)
    foot = p(.248,.522)
    lathe(foot,[(.071,-.052),(.071,.011),(.062,.019),(.038,.023),(.027,.039),
                (.027,.102),(.021,.11)], [walnut,brass,copper,copper,iron,brass],24)
    tube([p(.248,.544),p(.248,1.19),p(.246,1.25),p(.225,1.32),p(.192,1.371),
          p(.144,1.4),p(.088,1.404),p(.041,1.388),p(.01,1.354),p(.001,1.322),
          p(.009,1.306),p(.028,1.306),p(.039,1.327)],.013,iron,10)
    tube([p(.249,.94),p(.236,1.093),p(.207,1.22),p(.171,1.295),p(.133,1.323),
          p(.107,1.324),p(.093,1.307),p(.096,1.287),p(.11,1.272),p(.13,1.276)],
         [.011,.01,.008,.008,.007,.007,.007,.006,.005,.004],brass,8)
    for z in (.64,.766,.81,.971,1.183,1.211):
        torus(p(.248,z),.015,.004,brass,14,6)
    for z in samples(.649,.758,13):
        torus(p(.248,z),.015,.0045,cord,14,5)

    # Oil lamp: hammered reservoir, glowing glass, pierced cap, hinged bail.
    x,y,z = lamp
    def at(h):
        return (x,y,z+h)
    torus(at(.233),.018,.004,brass,20,6,(1,0,0))
    tube([(x+.097*cos(t),y,z+.133+.087*sin(t)) for t in samples(0,pi,20)],.005,pewter,8)
    lathe(lamp,[(.001,-.164),(.071,-.164),(.08,-.16),(.079,-.152),(.071,-.146),
                (.071,-.141),(.083,-.133),(.086,-.113),(.079,-.102),(.066,-.099),
                (.066,-.094),(.097,-.086),(.097,-.078),(.091,-.073),(.055,-.071)],
          [iron,brass,brass,iron,pewter,copper,copper,copper,gilt,iron,copper,
           brass,brass,iron],32)
    lathe(lamp,[(.053,-.073),(.063,-.058),(.067,-.032),(.061,-.008),
                (.052,.028),(.052,.083)],
          [mat('glow','#ec7426'),mat('flame','#ffa037'),mat('flame','#ffbe5e'),
           mat('flame','#ffad45'),mat('glow','#ff932b')],24)
    for i in range(8):
        def spoke(r,h,da=0):
            a = (i+.5)*pi/4+da
            return x+r*cos(a),y+r*sin(a),z+h
        tube([spoke(.083,-.077),spoke(.083,.084)],.0054,iron,6)
        for k in (-1,1):
            tube([spoke(.081,-.064),spoke(.079,.001,k*.38),spoke(.081,.078,k*.76)],.0024,brass,5)
    for h in (-.06,.062):
        torus(at(h),.081,.0038,brass,24,6)
    lathe(lamp,[(.051,.075),(.098,.075),(.104,.082),(.104,.089),(.087,.091),
                (.071,.11),(.066,.118),(.064,.12),(.063,.138),(.073,.139),
                (.073,.146),(.066,.147),(.046,.159),(.029,.164),(.022,.174),
                (.001,.175)],[iron,brass,gilt,pewter,copper,copper,brass,iron,pewter,
                              brass,pewter,copper,copper,gilt,brass],32)
    for i in range(12):
        t=i*pi/6
        cyl((x+.061*cos(t),y+.061*sin(t),z+.129),
            (x+.066*cos(t),y+.066*sin(t),z+.129),.0055,brass,7)
    for k in (-1,1):
        cyl((x+k*.059,y,z+.13),(x+k*.099,y,z+.13),.007,copper,8)
        end_knob((x+k*.097,y,z+.13),(.01,.01,.01),brass,10,5)
    light(lamp,'#ffa24e',4.6,.15)

    # Recurved crest; rolled edge and two captive rings.
    crest = [(2.145,.68,.054),(2.18,.732,.051),(2.204,.789,.045),
             (2.211,.841,.037),(2.202,.888,.034),(2.171,.926,.029),
             (2.116,.943,.025),(2.068,.94,.023),(2.031,.921,.02),
             (2.01,.898,.019),(2.003,.875,.016),(2.014,.859,.014),
             (2.033,.854,.013),(2.045,.866,.008)]
    tube([(0,y,h) for y,h,r in crest],[r for y,h,r in crest],walnut,12)
    # Beaten stem shoe continues around the high curve, where it is
    # interrupted by little rivet heads. Inset twin raised beads flank it.
    def bead(i,k):
        y,h,r = crest[i]
        a,b,_=crest[max(0,i-1)]
        c,d,_=crest[min(len(crest)-1,i+1)]
        normal=norm((0,d-b,a-c))
        return add((r*k,y,h),mul(normal,r*sqrt(1-k*k)))
    for k in (-.26,.26):
        tube([bead(i,k) for i in range(len(crest))],
             [r*.107 for y,h,r in crest],brass,7)
    for i in range(1,len(crest)-1):
        a=bead(i,0)
        quad(bead(i,-.225),bead(i,.225),bead(i+1,.225),bead(i+1,-.225),copper)
        if i%2==0:
            end_knob(a,(.005,.005,.005),brass,7,5)
    for h in (.279,.328,.408,.485):
        p=(0,2.148+(h-.718)*.38+.063,h)
        cyl(p,add(p,(0,.011,-.004)),.011,brass,10,.007)
    for k in (-1,1):
        tube([(k*r,y,h) for y,h,r in crest],[r*.24 for y,h,r in crest],brass,6)
    torus((0,2.152,.716),.056,.011,brass,24,8,(0,.38,1))
    torus((0,2.109,.615),.056,.009,brass,24,8,(0,.38,1))
    for k in (-1,1):
        torus((k*.049,2.111,.654),.026,.007,pewter,16,6,(1,0,0))
    for h in (.551,.575):
        torus((0,2.148+(h-.718)*.38,h),.059,.008,copper,24,8,(0,.38,1))


def row_gear():
    # Forked walnut oar rest (forcola) on a squared heel.
    x,y,z=station(-.635,1,1,-.031,.027)
    box((x-.013,y,z-.011),(.118,.17,.082),walnut,bevel=.014)
    for dy in (-.056,.056):
        cyl((x-.022,y+dy,z+.027),(x-.022,y+dy,z+.036),.011,copper,8)
    shape = [(0,.001,.04),(.002,.091,.044),(.018,.156,.054),(.049,.193,.055),
             (.058,.228,.045),(.032,.259,.037),(-.019,.289,.039),
             (-.052,.32,.034),(-.061,.355,.028),(-.046,.39,.022),
             (-.024,.404,.013),(.002,.411,.006)]
    for flip in (False,True):
        if flip:
            shape=[(.037,.193,.031),(.093,.208,.027),(.121,.234,.022),(.117,.256,.018),
                   (.106,.265,.012),(.087,.27,.005)]
        tube([(x+h*.24,y+d,z+h) for d,h,r in shape],[r for d,h,r in shape],oak,12)
    for h in (.044,.064,.107,.116):
        torus((x+.24*h,y+.003,z+h),.043,.004,copper,16,6,(.24,0,1))

    # Blades lofted on their edges. Both oars lie on the two thwarts.
    for j in range(2):
        sx=-.439+.122*j
        def pos(t,a=0,b=0):
            return sx+.025*t+a, -.133+t, .267+.007*t+b
        cyl(pos(-.974),pos(.967),.022,larch,12,.028)
        cyl(pos(.966),pos(.987),.027,copper,12,.022)
        cyl(pos(.983),pos(1.183),.021,walnut,12,.019)
        end_knob(pos(1.183),(.024,.031,.024),oak,12,6)
        for t in (.477,.704):
            cyl(pos(t-.012),pos(t+.012),.029,brass,12)
        cyl(pos(.491),pos(.692),.028,leather,12)
        for t in samples(.493,.691,6):
            torus(pos(t),.027,.0018,cord,12,5,(.018,1,-.014))
        da=.69 if j==0 else .44
        def blade(t,a,b):
            return pos(t,a*cos(da)-b*sin(da),b*cos(da)+a*sin(da))
        # Clip inboard at the stern shoulders.
        shape=[(-.83,.022,.021),(-.922,.03,.021),(-1.021,.053,.019),
               (-1.087,.069,.015),(-1.175,.075,.011),(-1.212,.063,.01),
               (-1.234,.032,.009),(-1.243,.004,.007)]
        ring_loft([[blade(t,c*w,d*h) for c,d in ring(12)] for t,w,h in shape],larch)
        for t,w,h in shape[2:4]:
            ring_loft([[blade(t+dt,c*w*1.05,d*h*1.05) for c,d in ring(12)]
                       for dt in (-.013,.013)],lacquer,False)
        for d in (-1,1):
            tube([blade(t,0,d*h) for t,w,h in shape],.0025,pine,5)


def tackle():
    def coil(x0,y0,r0,dy,n,fun_z):
        # A three-strand lay with elliptical turns; the profile spins about
        # the rope centreline by cumulative arc length, independent of radius.
        rows = []
        phase = 0.
        last = None
        for u in samples(0,n,int(n*(r0+dy*n/2)*tau/.0086)):
            r=r0+u*dy
            t=tau*u
            x,y=x0+r*cos(t), y0+r*sin(t)
            c=x,y,fun_z(x,y)+.0023*sin(7*t)
            if last:
                phase+=length(sub(c,last))*tau/.083
            last=c
            row=[]
            for j in range(12):
                a=tau*j/12+phase
                rj=.0115+.0018*cos(j*pi*.5)
                row.append(add(c,(cos(t)*cos(a)*rj,sin(t)*cos(a)*rj,sin(a)*rj)))
            rows.append(row)
        ring_loft(rows,[cord,hemp,hemp,cord]*3,smooth=True)
        return last
    def stern(x,y):
        return .482-.168*(y+1.71)-.082*x*x
    last=coil(-.071,-1.69,.041,.0258,6.81,stern)
    x,y,z = .271,-1.656,.454
    lathe((x,y,z),[(.066,-.037),(.066,.007),(.056,.018),(.037,.022),(.038,.128),
                   (.054,.146),(.054,.16),(.049,.163),(.001,.163)],
          [oak,copper,brass,walnut,brass,copper,gilt,copper],24)
    tube([last, (.166,-1.83,.497), (.249,-1.74,.47)]
         + [(x+.054*cos(a),y+.054*sin(a),.489+.004*a) for a in samples(-1.43,14.4,48)]
         + [(.16,-1.71,.557),(.1,-1.786,.549),(.032,-1.805,.544),(-.012,-1.806,.546)],
         .0118,cord,8)
    for k in (-1,1):
        p=(.163+k*.014,1.66,.606)
        torus(p,.026,.008,brass,20,7,(1,0,0))
        cyl(add(p,(0,0,-.071)),add(p,(0,0,-.014)),.012,iron,8)
    box((-.147,1.384,.538),(.079,.094,.112),walnut,bevel=.012)
    cyl((-.154,1.255,.577),(-.154,1.519,.625),.024,copper,12)
    tube([(-.146+.067*cos(a),1.389+.071*sin(a),.553+a*.0035+.012*sin(a))
          for a in samples(0,5*pi,49)],.009,cord,7)
    tube([(-.207,1.39,.61),(-.164,1.498,.616),(-.108,1.543,.615),(-.026,1.601,.62),
          (.072,1.661,.626),(.117,1.679,.635),(.165,1.682,.638),(.192,1.665,.624),
          (.152,1.656,.61),(.121,1.662,.62),(.123,1.699,.641),(.16,1.704,.64)],
         .009,cord,7)


def bedding():
    # Bedroll, ends of exposed blanket spiral, bands, buckles and keeper loops.
    x,y,z=.079,-.785,.366
    def pt(d,a,r=.125):
        amp=.003*sin(a*7+d*6)+.0016*cos(a*13+d*11)
        amp-=.006*sum(exp(-((d-k*.196)/.033)**2) for k in (-1,1))
        return x+d, y+(r+amp)*cos(a), z+(r+amp)*sin(a)
    for i,d in enumerate(samples(-.32,.32,32)):
        if i:
            col = madder
            if i in (2,4,29,31): col=linen
            ring_loft([[pt(u,a) for a in samples(0,tau,28)[:-1]]
                       for u in (d-.02,d)],col,False,True)
    for k in (-1,1):
        s=k*.32
        cyl((x+s*.997,y,z),(x+s,y,z),.126,madder,32)
        tube([pt(s*1.01,a,.012+.00595*a) for a in samples(0,6*pi,84)],.0037,
             mat('cloth','#63251b'),5)
        for t in (s*.97,s*.87):
            torus((x+t,y,z),.125,.003,saffron,36,5,(1,0,0))
        s=k*.196
        ring_loft([[pt(u,a,.128) for a in samples(0,tau,36)[:-1]]
                  for u in (s-.023,s+.023)],leather,False,True)
        box((x+s,y-.012,z+.128),(.06,.046,.006),brass,bevel=.002)
        box((x+s,y-.012,z+.131),(.048,.038,.004),leather)
        box((x+s,y-.012,z+.134),(.005,.056,.005),brass)
        tube([pt(s,a,.132) for a in samples(.4,1.36,8)],.009,leather,6)
    tube([pt(t,1.57,.156-.025*(t/.196)**2) for t in samples(-.196,.196,18)],.012,leather,8)


def basket(rng):
    # Woven rush basket; each successive horizontal reed alternates in and
    # out at the uprights. A folded teal cloth catches the lamp's reflection.
    center=(.272,-.226,-.068)
    def pt(t,z,w=0):
        r=.193+.134*z+.008*sin(z*9)+w
        return add(center,(r*cos(t),r*sin(t)*.971,z))
    cyl(center,add(center,(0,0,.022)),.196,oak,32)
    count=30
    for i in range(count):
        a=tau*i/count
        tube([pt(a,h) for h in samples(.009,.384,5)],.0052,cord,5)
    weave=[hemp,cord,mat('rope','#b27f49'),mat('rope','#d3a469')]
    for j in range(23):
        h=.027+.015*j
        rows=[]
        for i in range(count*2+1):
            t=pi*i/count
            w=.009*cos(pi*(i*.5+j))
            rows.append([pt(t,h+dz,w+dx) for dx,dz in
                         [(-.002,-.0069),(.002,-.0069),(.002,.0069),(-.002,.0069)]])
        ring_loft(rows,rng.choice(weave),False,True)
    for h in [.016,.357,.37,.382]:
        tube([pt(t,h) for t in samples(0,tau,46)],.0073,cord,7,closed=True)
    for k in (-1,1):
        def loop(t,o):
            return add(center,(.244*k,.093*cos(t),.347+.121*sin(t)+o))
        for i in range(2):
            tube([loop(t,.011*i) for t in samples(-.18,pi+.18,16)],.0085,cord,6)
    def fold(t,a):
        r=.235*cos(a)
        h=.324+.103*sin(a)
        h+=.012*cos(15*r+4*t)*cos(a)+.008*sin(6*t+8*r)*cos(a)
        h+=.013*sin(t)*cos(a)
        return add(center,(r*cos(t),r*sin(t)*.916,h))
    ring_loft([[fold(t,a) for t in samples(0,tau,40)[:-1]]
               for a in samples(0,pi/2-.02,12)],azure,True,True)
    path=[(.171,.389),(.196,.412),(.22,.421),(.245,.412),(.257,.39),(.263,.37),
          (.264,.335),(.26,.296),(.255,.244),(.257,.206),(.255,.185)]
    for j in range(1,len(path)):
        patch=[]
        for r,z in path[j-1:j+1]:
            row=[]
            for a in samples(-.69,.69,32):
                dr=.012*cos(a*17+z*6)+.004*sin(a*29+z*5)
                row.append(add(center,((r+dr)*sin(a),(r+dr)*cos(a),
                                       z+.014*cos(7*a)+.02*a)))
            patch.append(row)
        for i in range(32):
            col=azure
            if i in (2,29) or j==9: col=saffron
            if i in (0,31) or j==7: col=linen
            quad(patch[0][i],patch[0][i+1],patch[1][i+1],patch[1][i],col)


def provisions():
    # Gathered canvas of grain and hand-thrown oil amphora.
    c=(.242,.752,-.065)
    profile=[(.132,0,.003),(.19,.035,.008),(.219,.093,.003),(.207,.142,.006),
             (.216,.224,.005),(.192,.309,.007),(.176,.355,.009),
             (.109,.43,.018),(.073,.476,.008),(.049,.49,.004),
             (.045,.52,.004),(.07,.56,.009),(.094,.594,.021),(.103,.6,.019)]
    rows=[]
    for r,z,g in profile:
        row=[]
        for a in samples(0,tau,52)[:-1]:
            w=r+g*(cos(10*a+z*2)+.55*sin(6*a-z*8)+.22*cos(19*a))
            row.append(add(c,(w*cos(a)-.055*z,w*sin(a)+.045*z,
                              z+.013*sin(a*3+z*12)+.009*cos(a*5+z*9))))
        rows.append(row)
    ring_loft(rows,[linen,linen,linen,madder,linen,linen,madder,linen,linen,linen,
                    linen,linen,linen]*4,False,True)
    for i in range(3):
        torus(add(c,(-.027,.023,.496+.012*i)),.056,.0076,hemp,20,5)
    tube([add(c,xyz) for xyz in [(.027,.005,.51),(.047,.004,.486),(.093,-.012,.439),
                                  (.157,-.057,.363),(.17,-.065,.317)]],.006,hemp,5)
    c=(-.141,.713,-.067)
    clay=mat('ceramic','#ad5733')
    blue=mat('ceramic','#295a63')
    cream=mat('ceramic','#e8bd7d')
    lathe(c,[(.002,0),(.076,0),(.092,.014),(.116,.096),(.124,.143),(.128,.167),
             (.127,.18),(.125,.201),(.122,.207),(.117,.216),(.093,.254),
             (.062,.275),(.049,.294),(.045,.362),(.062,.375),(.062,.389),
             (.041,.389),(.04,.373),(.04,.313)],
          [clay,clay,clay,clay,cream,blue,cream,blue,clay,clay,clay,blue,blue,
           cream,blue,cream,clay,clay],32)
    for k in (-1,1):
        tube([add(c,(k*x,0,h)) for x,h in [(.04,.33),(.076,.326),(.109,.313),
             (.132,.281),(.128,.251),(.118,.228),(.096,.219)]],.016,clay,8)
    cyl(add(c,(0,0,.358)),add(c,(0,0,.414)),.042,walnut,12,.047)


def fenders():
    # Net-covered rope buffers. The same normal frame is used for the fairleads
    # and their tails so both follow the changing tangent of the sheer.
    for side,s in [(1,.207),(-1,-.575)]:
        anchor=station(s,1,side)
        t=norm(sub(station(s+.02,1,side),station(s-.02,1,side)))
        n=norm((t[1]*side,-t[0]*side,0))
        def point(d,v,h):
            return add(add(anchor,mul(n,d)),add(mul(t,v),(0,0,h)))
        inner=point(-.078,0,-.041)
        torus(inner,.025,.007,pewter,16,6,t)
        cyl(add(inner,mul(n,.021)),point(-.015,0,-.041),.013,iron,8)
        center=point(.095,0,-.181)
        for k in (-1,1):
            tube([point(x,k*y,h) for x,y,h in
                  [(-.079,0,-.057),(-.082,.009,-.024),(-.075,.013,.025),
                   (-.051,.014,.055),(-.014,.016,.06),(.02,.016,.054),
                   (.054,.014,.033),(.081,.012,-.01),(.091,.011,-.051),
                   (.094,.007,-.083)]],.008,cord,7)
        for h in (.101,.114,.127,.14):
            torus(add(center,(0,0,h)),.021,.0068,hemp,18,6)
        profile=[(.002,-.109),(.028,-.105),(.047,-.093),(.056,-.069),
                 (.058,-.017),(.058,.024),(.056,.067),(.047,.083),
                 (.021,.101),(.001,.101)]
        lathe(center,profile,mat('rope','#684731'),24)
        for j in range(10):
            a=tau*j/10
            for k in (-1,1):
                def braid(r,h):
                    t=a+k*(h+.105)*10.7
                    return add(center,((r+.0031)*cos(t),(r+.0031)*sin(t),h))
                tube([braid(r,h) for r,h in profile[1:-1]],.0051,cord if k>0 else hemp,6)
        for h in [-.081,-.069,.061,.073]:
            torus(add(center,(0,0,h)),.057,.006,cord,24,6)


def wind_roses():
    # A bronze transom badge repeated on the keeper's brass pocket compass.
    def rose(origin,axis,r,angle):
        u=(1,0,0)
        v=cross(axis,u)
        def p(a,w,d):
            return add(origin,add(add(mul(u,w*r*cos(a)),mul(v,w*r*sin(a))),mul(axis,d*r)))
        cyl(p(0,0,-.05),p(0,0,.05),r,pewter,32)
        cyl(p(0,0,.04),p(0,0,.068),r*.9,azure,32)
        torus(p(0,0,.061),r*.931,r*.058,brass,32,7,axis)
        torus(p(0,0,.074),r*.731,r*.014,gilt,32,5,axis)
        for i in range(8):
            a=angle+i*tau/8
            for k,col in [(-1,copper),(1,gilt)]:
                tri(p(a,0,.172),p(a,.83 if i%2==0 else .569,.082),
                    p(a+k*pi/8,.214,.079),col)
        cyl(p(0,0,.158),p(0,0,.221),r*.090,brass,12)
        for i in range(32):
            a=angle+i*tau/32
            tri(p(a-.013,.853,.083),p(a+.013,.853,.083),p(a,.763,.083),linen)
    rose((0,-1.958,.221),norm((0,-1,-.248)),.099,0)
    for k in (-1,1):
        for i in range(2,8):
            w,y,z=station(-1,(i+.5)/8)
            cyl((k*(w-.045),y+.004,z),(k*(w-.045),y-.007,z),.008,copper,7)
        c=(k*.247,-1.984,.31)
        cyl(c,add(c,(0,-.021,-.004)),.032,pewter,12,.028)
        torus(add(c,(0,-.026,-.036)),.032,.006,brass,16,7,(0,1,0))
    c=(.298,.397,.269)
    lathe(c,[(.001,-.021),(.076,-.021),(.086,-.013),(.086,.004),
             (.08,.009),(.076,.01)],[walnut,brass,copper,gilt,brass],32)
    rose(add(c,(0,0,.004)),(0,0,1),.077,.41)
    torus((.392,.397,.253),.024,.004,brass,16,6)
    # A compact calf-bound tally book with a wrapped cord and leather thong.
    angle=-.116
    for z,col,x,y,h in [(.254,leather,.271,.186,.01),(.278,linen,.258,.176,.041),
                        (.303,leather,.271,.186,.011)]:
        box((.012,.389,z),(x,y,h),col,angle,min(.003,h*.2))
    def pt(x,y,z):
        return (.012+x*cos(angle)-y*sin(angle),.389+y*cos(angle)+x*sin(angle),z)
    cyl(pt(-.127,-.093,.279),pt(-.127,.093,.279),.029,leather,12)
    for offset in (-.008,0,.008):
        x=.044+offset
        tube([pt(x,y,z) for y,z in [(-.094,.25),(-.096,.309),(-.086,.313),
                                    (.088,.313),(.096,.309),(.095,.25)]],.003,cord,5)
    for y in (-.062,.062):
        for x in (-.101,.106):
            cyl(pt(x,y,.306),pt(x,y,.312),.006,brass,8)
    tube([pt(x,y,z) for x,y,z in [(.042,.015,.313),(.017,.024,.319),
                                  (-.013,.018,.32),(-.034,-.003,.319),(-.06,.02,.317)]],
         .004,hemp,5)


def build():
    rng=random.Random(2749)
    planking(rng)
    framing(rng)
    lamp_and_stem()
    row_gear()
    tackle()
    bedding()
    basket(rng)
    provisions()
    fenders()
    wind_roses()

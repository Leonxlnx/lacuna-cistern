"""The cistern's spolia. All distances in metres, all profiles cut in section.

The two acanthus crowns, paired volutes, flutes and plinths are modeled in relief.
The outer ambulatory uses progressively fewer cuts on the same stone profiles.
"""
from world.geo import *
from random import Random


def _tone(hex_value, shade=1, kind='stone'):
    return mat(kind, tuple(min(255, round(i * shade)) for i in bytes.fromhex(hex_value)))


def _turn(x, y, angle, across, forward, z):
    c, s = cos(angle), sin(angle)
    return x + c * forward - s * across, y + s * forward + c * across, z


def _skin(rows, materials, close=True, smooth=False):
    """Sweep a sequence of sections. One material per band or one for the whole."""
    n = len(rows[0])
    faces = []
    m = []
    for r in range(len(rows) - 1):
        for i in range(n if close else n - 1):
            j = r*n+i
            k = r*n+(i+1)%n
            faces.append((j, k, k+n, j+n))
            if isinstance(materials, list):
                m.append(materials[r])
    mesh([p for ring in rows for p in ring], faces, m or materials, smooth=smooth)


def _plate(x, y, section, materials, count, hollow=0, caps=False):
    """Square molding with clipped horns. The upper abacus curves in on each face."""
    rings = []
    for half, z in section:
        points = []
        edge = half - min(half*.075, .05)
        for k in range(4):
            for i in range(count+1):
                u = 2*i/count-1
                points.append(_turn(x, y, k*pi/2, edge*u, half-hollow*(1-u*u), z))
        rings.append(points)
    _skin(rings, materials)
    if caps:
        for index in (0,-1):
            center = x, y, section[index][1]
            cap = rings[index]
            for a,b in zip(cap, cap[1:]+cap[:1]):
                tri(center, a, b, materials[index] if isinstance(materials, list) else materials)


def _water_steps(x, y, level, rng, stone, dark, pale):
    """Asymmetric damp stone and eroded edges at the lower steps."""
    n = [3, 9, 29][level]
    rim = []
    for k in range(4):
        for i in range(n+1):
            u = 2*i/n-1
            r = .886-rng.uniform(0, .018)
            rim.append(_turn(0, 0, k*pi/2, u*.82, r, 0))
    wet, green = _tone('625944'), _tone('655e3e', 1, 'moss')
    wet2 = _tone('86794f', rng.uniform(.86, 1.1), 'moss')
    rings = [[] for _ in range(7)]
    for i, (a, b, _) in enumerate(rim):
        tide = .089 + .027*sin(i*tau*6/len(rim)) + rng.uniform(-.026, .026)
        loss = .018+rng.random()**7*.081
        for ring, scale, z in zip(rings, (1., 1., 1., 1., 1., 1-loss, .79),
                                 (-.5, tide-rng.uniform(.012,.081), tide,
                                  tide+rng.uniform(.003,.051), .338-loss, .339, .339)):
            ring.append((x+a*scale, y+b*scale, z))
    _skin(rings, [wet, green, wet2, dark, stone, stone])
    _plate(x, y, [(.716,.328), (.808,.365), (.808,.435), (.775,.462),
                  (.735,.466), (.728,.484), (.728,.524), (.765,.544), (.765,.596),
                  (.748,.613), (.50,.613)], [dark, pale, stone, dark, stone, dark, stone, pale,
                                                pale, stone], 1)
    # Moss clings to the upper arris where water drips from the corbel.
    if level:
        for _ in range(rng.randint(1,3)*level):
            a = rng.randrange(4)*pi/2
            start = rng.uniform(-.74,.44)
            rows = [[],[],[],[]]
            for i in range(13):
                t = start+i*.025
                bulge = sin(i*pi/12)
                depth = rng.random()**2*.079*bulge+.008
                d = .798+bulge*rng.uniform(.019,.032)
                for row, f, z in zip(rows, (.735+rng.random()*.05, d, d+.004, .787),
                                     (.457+rng.random()*.011,.443,.428-depth*.32,.421-depth)):
                    row.append(_turn(x,y,a,t,f,z))
            _skin(rows, [wet2,green,green], False)


def _bases(x, y, level, stone, pale, dark, gilding, body):
    # Attic base. Two tori with a recessed scotia and paired fillets.
    p = [(.695,.604),(.723,.623),(.733,.646),(.733,.669),(.718,.696),(.686,.716),
         (.639,.722),(.639,.746),(.624,.753),(.585,.771),(.577,.799),
         (.588,.828),(.622,.851),(.622,.870),(.603,.870),(.632,.894),
         (.634,.920),(.612,.948),(.577,.962),(.557,.964),(.557,.995),
         (.539,1.005),(.535,1.019),(.513,1.051),(.474,1.081)]
    m = [stone, pale,pale,pale,pale,stone,pale,stone,dark,dark, dark,stone,gilding,dark,
         stone,pale,pale,pale,stone,stone,body,body,body,body]
    if level == 0:
        keep = (0,2,4,6,9,11,13,16,19,21,24)
        p, m = [p[i] for i in keep], [m[i] for i in keep[:-1]]
    lathe((x,y,0), p, m, n=[20,32,48][level])


def _shaft(x, y, level, rng, body, shadow, rough):
    """A tapered column with slight entasis and round-ended flutes cut into the drum."""
    n = [14,18,20][level]
    pattern = [[(0.,0.),(.4,.96),(.8,0.)],
               [(0.,0.),(.19,.8),(.42,1.),(.65,.8),(.84,0.)],
               [(0.,0.),(.115,.64),(.258,.92),(.42,1.),(.582,.92),(.725,.64),(.84,0.)]][level]
    phase = rng.random()*.4
    rings = [[] for _ in range([5,9,13][level])]
    # Spolia have scuffed arrises. Displace a few adjacent flutes inward together.
    scars = [(rng.uniform(1,5),rng.uniform(0,tau),rng.uniform(.016,.039)) for _ in range(5)]
    for i in range(n):
        for u, hollow in pattern:
            theta = (i+u)*tau/n + phase
            c, s = cos(theta), sin(theta)
            outline = .065*hollow
            if level == 0:
                rows = [(1.025,0), (1.157,1), (2.43,1), (4.864,1), (5.015,0)]
            else:
                rows = [(1.025,0), (1.166-outline,0), (1.182-outline,.74),
                        (1.215-outline,1), (2.46,1), (4.826+outline,1),
                        (4.86+outline,.72),(4.876+outline,0), (5.014,0)]
                if level==2:
                    rows[4:5] = [(1.56,1),(2.19,1),(2.923,1),(3.86,1),(4.35,1)]
            for ring,(z,depth) in zip(rings, rows):
                t = (z-1.025)/3.989
                rad = .516-.097*t + .018*sin(t*pi)
                rad -= .037*hollow*depth*(1-t*.23)
                if level:
                    for sz,sa,d in scars:
                        rad -= d * max(0,1-abs(sz-z)*1.8-abs(remainder(theta-sa,tau))*2.4)
                ring.append((x+rad*c,y+rad*s,z))
    _skin(rings, body)
    # Extra battered ferrules only on repaired drums.
    if level and rng.random() < .18:
        z = rng.uniform(1.43,2.4)
        t = (z-1.025)/3.989
        r = .516-.097*t + .018*sin(t*pi)
        lathe((x,y,z), [(r-.04,-.048),(r+.008,-.048),(r+.013,-.039),(r+.01,.038),
                       (r+.005,.046),(r-.042,.046)], rough, n=40)
        for i in range(12):
            a = i*tau/12
            cyl(_turn(x,y,a,0,r+.008,z), _turn(x,y,a,0,r+.027,z),
                .02, shadow, n=6, r2=.012)


def _neck(x, y, level, body, stone, pale, dark, gilding):
    # Astragal, necking, lip, then the inverted bell beneath the foliage.
    p = [(.376,4.954),(.435,4.954),(.45,4.974),(.45,4.995),(.478,5.013),
         (.483,5.038),(.466,5.06),(.446,5.07),(.446,5.101),(.433,5.11),
         (.433,5.158),(.473,5.17),(.494,5.199),(.494,5.224),(.468,5.244),
         (.45,5.25),(.423,5.295),(.437,5.6),(.476,5.923),(.528,6.158),
         (.584,6.241),(.584,6.293),(.622,6.338)]
    m = [body,body,body,stone,pale,pale,stone,gilding,dark,stone,gilding,stone,pale,stone,
         dark,stone,dark,dark,stone,stone,pale,stone]
    if level==0:
        keep = (0,2,5,7,10,12,15,17,19,21,22)
        p, m = [p[i] for i in keep], [m[i] for i in keep[:-1]]
    lathe((x,y,0),p,m,n=[20,32,48][level])


def _acanthus(x, y, angle, tall, level, leaf, shade, twist=0):
    # Axial section (height, projection, half-width, tip rise, ridge height).
    # Three staggered pairs of lobes open into the folded tip. Returns under each
    # edge give the leaves enough thickness to be seen in silhouette from below.
    section = [
        (.00, .393, .049, .000, .026),
        (.10, .444, .080, .019, .042),
        (.19, .467, .147, .046, .044),
        (.23, .486, .082, .004, .047),
        (.31, .495, .172, .043, .048),
        (.36, .511, .096, .010, .039),
        (.44, .536, .169, .035, .043),
        (.49, .559, .115, .003, .037),
        (.54, .612, .141, .004, .041),
        (.55, .673, .116, -.014, .037),
        (.51, .722, .091, -.029, .028),
        (.43, .724, .049, .023, .017),
        (.386,.675, .021, .034, .013)]
    if not level:
        section = [section[i] for i in (0, 4, 7, 9, 11)]
    if level == 1:
        section = [section[i] for i in (0, 2, 3, 4, 5, 6, 8, 9, 10, 11)]
    if level == 2:
        # Secondary teeth and the returning lip.
        section.insert(2, (.157,.458,.133,.029,.045))
        section.insert(3, (.172,.462,.114,.018,.042))
        section.insert(6, (.273,.490,.151,.032,.049))
        section.insert(7, (.284,.492,.129,.019,.045))
        section.insert(10,(.399,.524,.158,.036,.048))
        section.insert(11,(.412,.528,.132,.020,.043))
    rows = []
    cuts = [(0,1.2),(.15,.43),(.49,.72),(.71,.32),(.89,.51),(1,-.28)]
    if level < 2:
        cuts = [(0,1),(.48,.16),(1,-.28)] if level else [(0,1),(1,-.25)]
    for z, projection, width, tip, depth in section:
        if tall:
            h, f = 5.412 + 1.21*z, .42+(projection-.393)*1.21
        else:
            h, f = 5.214 + z, projection
        row = []
        for u, weight in cuts[:0:-1] + cuts:
            sx = -1 if len(row) < len(cuts)-1 else 1
            arc = u*u*tip
            row.append(_turn(x,y,angle,u*sx*width+twist*z,
                             f + depth*weight - (u*width)**2, h+arc))
        if level:
            # Back of the curl.
            back = f-.058
            row.extend([_turn(x,y,angle,width*.77+twist*z,back,h+tip-.02),
                        _turn(x,y,angle,-width*.77+twist*z,back,h+tip-.02)])
        else:
            row.append(_turn(x,y,angle,twist*z,f-.05,h-.035))
        rows.append(row)
    _skin(rows, leaf)
    cap(rows[-1], shade)


def _volute(x, y, angle, side, little, level, stone, highlight):
    # Paired spirals carved in relief. Larger ones open out to carry each horn.
    cu, cz = (.132, 6.111) if little else (.49, 6.107)
    radius = .115 if little else .183
    depth = .608 if little else .733
    sign = -1 if little else 1
    n = [10,14,23][level] - (4 if little else 0)
    width = .032 if little else .052
    foot = [(.248, .373, 5.759 if little else 5.668),
            (.261 if little else .297,.492,5.975 if little else 5.834)]
    path = [(u,b,h,1.) for u,b,h in foot]
    for i in range(n+1):
        t = i/n
        a = pi-2.66*pi*t
        r = radius*(1-.83*t)
        path.append((cu+sign*cos(a)*r,depth-.056*(1-t)**5,
                     cz+sin(a)*r,1-.56*t))
    bands = []
    outline = [(-1,-.110),(-1,.0),(-.67,.018),(.0,.007),(.67,.018),(1,0),(1,-.110)]
    if level<2 or little:
        outline = [(-1,-.096),(-1,0),(.0,.017),(1,0),(1,-.096)]
    for i,(u,f,h,scale) in enumerate(path):
        p = path[max(i-1,0)]
        q = path[min(i+1,len(path)-1)]
        a = atan2(q[2]-p[2], q[0]-p[0])
        bands.append([_turn(x,y,angle,side*(u-sin(a)*width*scale*s), f+d,
                            h+cos(a)*width*scale*s) for s,d in outline])
    _skin(bands, stone)
    cap(bands[-1], highlight)
    p = _turn(x,y,angle,side*cu,depth-.018,cz)
    cyl(p, _turn(x,y,angle,side*cu,depth+.029,cz), width*.67, highlight,
        n=6, r2=width*.51)


def _rosette(x, y, angle, stone, gilding, level):
    z = 6.339
    def point(a, r, f):
        return _turn(x,y,angle,r*cos(a),f,z+r*sin(a))
    cyl(point(0,0,.535), point(0,0,.748), .076, stone, n=8, r2=.054)
    if level:
        for i in range(8):
            a = i*tau/8
            base = point(a,.025,.707)
            tip = point(a,.119,.695)
            peak = point(a,.079,.76)
            left = point(a-.378,.076,.697)
            right = point(a+.378,.076,.697)
            for u, v in ((left, tip),(tip,right),(right,base),(base,left)):
                tri(u,v,peak,stone)
            quad(base,left,tip,right,stone)
        cyl(point(0,0,.725),point(0,0,.779),.044,gilding,n=8,r2=.029)


def _capital(x, y, level, rng, stone, dark, pale, gilding):
    for k in range(8):
        if level:
            _acanthus(x,y,(k+.5)*tau/8,True,level,stone,dark,rng.uniform(-.041,.041))
        _acanthus(x,y,k*tau/8,False,level,pale,stone,rng.uniform(-.032,.032))
    for k in range(4):
        a = k*pi/2
        for sign in (-1,1):
            _volute(x,y,a,sign,False,level,stone,pale)
            if level == 2:
                _volute(x,y,a,sign,True,level,pale,gilding)
        _rosette(x,y,a,pale,gilding,level)
    # Curved abacus under the impost block. Keep its central section concave.
    _plate(x,y,[(.716,6.244),(.737,6.273),(.796,6.303),(.796,6.322),(.814,6.342),
                (.828,6.359),(.828,6.387)], [dark,stone,gilding,pale,stone,pale],
           [2,4,6][level], .155, True)
    _plate(x,y,[(.786,6.378),(.832,6.401),(.849,6.43),(.849,6.458),(.873,6.468),
                (.90,6.488),(.9,6.58),(.883,6.6)], [stone,pale,dark,dark,stone,pale,stone],
           1, caps=True)


def _ferns(x,y):
    """Fronds in the wet seam between the torus and the plinth, facing daylight."""
    from world.vaults import SKYLIGHTS
    for sx, sy in SKYLIGHTS:
        if abs(x-sx)!=4 or abs(y-sy)!=4:
            continue
        rng = Random(48593 + 56*x+y+sx*2+sy)
        if rng.random() < .18 and (sx,sy)!=(0,0):
            continue
        direction = atan2(sy-y,sx-x)
        scale = rng.uniform(.82,1.34)
        for i in range(10):
            a = direction + (i-4.5)*.367 + rng.uniform(-.13,.13)
            reach = rng.uniform(.16,.53)*scale
            height = rng.uniform(.28,.52)*scale
            bow = rng.uniform(.47,.90)*reach
            u,v,_ = _turn(x,y,direction,rng.uniform(-.125,.125),.804,0)
            leaf = _tone(rng.choice(('647139','53612c','879742','738b46','587545')),
                         rng.uniform(.75,1.21),'leaf')
            stem = _tone('777943',1,'leaf')
            def midrib(t):
                return _turn(u,v,a,.0,reach*t**1.43,
                             .588+height*t-bow*t*t)
            steps = 11
            tube([midrib(t/steps) for t in range(steps+1)],
                 [.0032-.0022*t/steps for t in range(steps+1)], stem,n=3)
            lateral = -sin(a), cos(a), 0
            for j in range(10):
                for sign in (-1,1):
                    t = .25+(j+.24*sign)*.075
                    p = midrib(t)
                    axis = norm(sub(midrib(t+.015),p))
                    width = .017*scale*(1-.46*t)
                    reach_side = sign*(1.16-t)*.108*scale*rng.uniform(.85,1.11)
                    def tip(progress, edge):
                        q = add(p,mul(axis,progress*.039+edge*width))
                        q = add(q,mul(lateral,progress*reach_side))
                        return add(q,(0,0,abs(edge)*.007-.023*progress**2))
                    a0, b0 = tip(.36,-1), tip(.36,1)
                    a1, b1 = tip(.77,-.73), tip(.77,.73)
                    c, d = tip(.51,0), tip(1,.17)
                    for r, s in ((p,a0),(a0,a1),(a1,d),(d,b1),(b1,b0),(b0,p)):
                        tri(c,r,s,leaf)


def _column(x,y,level):
    rng = Random(9781+100*x+y)
    cool = abs(x)==12 or (abs(x) > 12 and rng.random()<.25)
    porphyry = abs(y)==12 and abs(x) in (4,20)
    shade = rng.uniform(.87,1.03)
    if porphyry:
        body = _tone('985c4b',shade,'marble')
    elif cool:
        body = _tone('96a19b',shade,'marble')
    else:
        body = _tone('dfc39a',shade,'stone')
    stone = _tone('d1b48d',shade)
    pale = _tone('e3c9a2',shade)
    dark = _tone('a48b6a',shade)
    gilding = _tone('b78846',shade,'brass')
    bronze = _tone('88734c',shade,'bronze')
    _water_steps(x,y,level,rng,stone,dark,pale)
    _bases(x,y,level,stone,pale,dark,gilding,body)
    _shaft(x,y,level,rng,body,gilding,bronze)
    _neck(x,y,level,body,stone,pale,dark,gilding)
    _capital(x,y,level,rng,stone,dark,pale,gilding)
    if level:
        _ferns(x,y)


def build():
    for x in range(-28,29,8):
        for y in range(-44,45,8):
            level = 0 if abs(x)==28 or abs(y)==44 else 1
            if abs(x)<=12 and -28<=y<=20:
                level = 2
            _column(x, y, level)

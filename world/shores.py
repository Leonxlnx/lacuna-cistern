"""Ambulatory, service galleries and the bronze sun gate of the cistern.

Bay-local coordinates are lateral distance, projection INTO the chamber
(measured from the wall face), and elevation above the water, all in metres.
"""
from math import cos, sin, sqrt, pi, tau
from random import Random

from world.geo import (mat, box, cyl, lathe, torus, sphere, tube, quad,
                       tri, light)

# Earth pigments, discoloured marble, salvaged volcanic stone.
LIME = mat("stone", "#cba782")
TIVOLI = mat("stone", "#dac198")
CARVE = mat("marble", "#ead2a4")
DARK = mat("granite", "#6f6860")
MORTAR = mat("plaster", "#736558")
PLASTER = mat("plaster", "#af9074")
RUST = mat("brick", "#a26045")
IRON = mat("iron", "#524134")
COPPER = mat("bronze", "#957548")
BRASS = mat("brass", "#d59643")
GOLD = mat("gold", "#f0bf5c")
FLAME = mat("flame", "#ffae49")
WAX = mat("plain", "#e7c684")
VERDE = mat("marble", "#426158")
PORTA = mat("bronze", "#46534a")

def tone(base, rng, lo=-19, hi=15):
    delta = rng.uniform(lo, hi)
    return (base[0], *(max(0, min(255, round(v + delta))) for v in base[1:]))

class Bay:
    def __init__(self, wall, offset):
        self.wall = wall      # N, W, S, E counterclockwise
        self.offset = offset
        self.far = 28.1 if wall % 2 else 44.1
        self.angle = wall * pi/2
        self.c = round(cos(self.angle))
        self.s = round(sin(self.angle))
        self.rng = Random(83913 + wall * 191 + offset)
        self.portal = wall == 0 and offset == 0
        self.steps = abs(offset) == 16 if wall % 2 else offset == 0
        # The blind service galleries run staggered on the long sides.
        self.drain = (offset//8 + (wall//2)) % 3 == 2 or (wall == 2 and offset == 0)
        if self.portal:
            self.r, self.spring, self.sill = 1.80, 3.65, 1.05
        elif self.drain:
            self.r, self.spring, self.sill = 1.36, 3.29, .72
        else:
            self.r, self.spring, self.sill = 1.03, 3.11, 1.32
        self.normal = (self.s, -self.c, 0)

    def p(self, x, d, z):
        x += self.offset
        y = self.far - d
        return (self.c*x - self.s*y, self.s*x + self.c*y, z)

    def block(self, x, d, z, w, t, h, m, b=0, angle=0):
        box(self.p(x, d, z), (w, t, h), m, self.angle + angle, b)

    def rod(self, a, b, radius, m, n=8, **kw):
        cyl(self.p(*a), self.p(*b), radius, m, n, **kw)

    def arc(self, ri, ro, db, df, m, n=32, a=0, b=pi, origin=None, ends=False):
        """Short lengths of archivolt, trim or bronze band."""
        cx, cz = origin or (0, self.spring)
        for i in range(n + 1):
            t = a + (b-a)*i/n
            c, s = cos(t), sin(t)
            q = [self.p(cx+r*c, d, cz+r*s) for r, d in
                 ((ri, db), (ri, df), (ro, df), (ro, db))]
            if i:
                for j in range(4):
                    quad(prev[j-1], prev[j], q[j], q[j-1], m)
            if ends and i in (0, n):
                quad(*q, m)
            prev = q

    def wall_core(self):
        p = self.p
        r, s, h = self.r, self.spring, self.sill
        back = -1.32 if self.portal else -.96
        # Leave a true vaulted opening through the full wall thickness.
        self.block(0, (back-.06)/2, (h-.5)/2, 8.02, -back-.06, h+.5, MORTAR)
        for sign in (-1, 1):
            self.block(sign*(4.01+r)/2, (back-.06)/2, (6.6+h)/2,
                       4.01-r, -back-.06, 6.6-h, MORTAR)
            self.block(sign*(r+.01), (back+.05)/2, (s+h)/2,
                       .035, .05-back, s-h, tone(LIME, self.rng))
        n = 48 if self.portal else 28
        for i in range(n+1):
            a = pi*i/n
            x, z = r*cos(a), s+r*sin(a)
            q = [p(x, d, height) for d, height in
                 ((-.06, 6.6), (-.06, z), (back, z), (back, 6.6))]
            if i:
                for j in range(3):
                    quad(prev[j], prev[j+1], q[j+1], q[j], LIME if j == 1 else MORTAR)
            prev = q
        if not self.portal:
            self.block(0, back-.09, 3, 5, .19, 7, DARK)

    def courses(self):
        """Rubble ashlar punctuated by two double rows of fired Roman brick.
        Cut the stones against the outer shoulder of each arch.
        """
        p, rng = self.p, self.rng
        u = rng.uniform
        r, s = self.r, self.spring
        extrados = r + (.385 if self.portal else .215)
        def cut(z):
            return sqrt(max(0, extrados**2 - max(0, z-s)**2))
        heights = [.53, .78, 1.03, 1.37, 1.80, 2.23, 2.34, 2.45,
                   2.88, 3.31, 3.74, 4.17, 4.60, 4.71, 4.82, 5.25, 5.68, 6.11, 6.53]
        for lo, hi in zip(heights, heights[1:]):
            brick = hi-lo < .13
            joint = .009 if brick else .013
            z0, z1 = lo+joint/2, hi-joint/2
            x0, x1 = cut(z0), cut(z1)
            for sign in (-1, 1):
                x = 4.0
                while x > x0+.02:
                    w = u(.33, .63) if brick else u(.58, 1.26)
                    last = x-w < x0+.26
                    d = u(.0, .065) if not brick else u(.04, .09)
                    m = tone(RUST if brick else rng.choice([LIME, PLASTER, PLASTER]), rng, -19, 19)
                    if last:
                        # Taper the corner stones where they meet the arch.
                        v = [(x-joint/2, z0), (x0, z0), (x1, z1), (x-joint/2, z1)]
                    else:
                        v = [(x-joint/2, z0), (x-w+joint/2, z0),
                             (x-w+joint/2, z1), (x-joint/2, z1)]
                    front = [p(y*sign, d, z) for y, z in v]
                    rear = [p(y*sign, -.08, z) for y, z in v]
                    quad(*front, m)
                    for j in range(4):
                        quad(rear[j-1], front[j-1], front[j], rear[j], m)
                    if last:
                        break
                    x -= w
        # Drip mould and an ochre ribbon under the vaults.
        for z, h, d, material in ((6.17,.085,.17,LIME), (6.29,.17,.13,RUST),
                                   (6.40,.07,.19,LIME), (6.52,.16,.29,TIVOLI)):
            self.block(0, d/2, z, 8, d+.16, h, material, .012)

    def surrounds(self):
        rng = self.rng
        r, s, h = self.r, self.spring, self.sill
        main = self.portal
        t = .46 if main else .29
        n = 25 if main else 17
        for i in range(n):
            key = i == n//2
            a, b = pi*i/n+.004, pi*(i+1)/n-.004
            outward = rng.uniform(.194, .24) + (.079 if key else 0)
            m = tone(TIVOLI if i%2 else LIME, rng, -14, 14)
            self.arc(r-.018, r+t+(.14 if key else .0), -.12, outward, m, 3 if main else 2, a,b,ends=True)
        self.arc(r+t-.014, r+t+.043, -.10, .183, DARK)
        self.arc(r+t+.03, r+t+.123, -.095, .239, TIVOLI)
        self.arc(r-.055, r+.04, -.11, .259, CARVE if main else LIME)
        for sign in (-1, 1):
            for i in range(6):
                dh = (s-h)/6
                self.block(sign*(r+t/2), .045, h+(i+.5)*dh,
                           t+.055, .38, dh-.006, tone(TIVOLI, rng), .009)
            self.block(sign*(r+t+.053), .044, (s+h)/2,
                       .095, .32, s-h, LIME, .01)
            self.block(sign*(r-.006), .071, (s+h)/2,
                       .09, .38, s-h, CARVE if main else LIME,.013)
            for dz, w, d, hh in ((-.17,.04,.32,.12),(-.082,.18,.41,.068),
                                 (-.026,.22,.46,.052)):
                self.block(sign*(r+t/2), .12, s+dz,
                           t+w, d, hh, TIVOLI, .009)
        if not main:
            self.block(0, -.19, h-.078, 2*r+.95, 1.47, .156, LIME,.022)
            self.block(0, .12, h-.195, 2*r+.72, .62,.08, TIVOLI,.014)

    def paving(self):
        p, rng = self.p, self.rng
        # At the corners the short walls own the turning square.
        lo, hi = -4., 4.
        if self.wall % 2:
            if self.offset == -40: lo += 3.
            if self.offset == 40: hi -= 3.
        else:
            if self.offset == -24: lo -= .1
            if self.offset == 24: hi += .1
        w, mid = hi-lo, (hi+lo)/2
        self.block(mid, 1.47, -.026, w, 2.99, 1.04, DARK)
        self.block(mid, 1.40, .532, w, 2.9, .09, MORTAR)
        for k, (a, b) in enumerate(((0,.94),(.94,1.81),(1.81,2.60),(2.60,3.10))):
            x = lo
            while x < hi-.02:
                x1 = x + rng.uniform(.8, 1.44)
                if x1 > hi-.45:
                    x1 = hi
                tx, width = (x+x1)/2, x1-x-.007
                self.block(tx, (a+b)/2, .566+rng.uniform(-.009,.009), width,
                           b-a-.007,.19,tone(LIME if k==3 else PLASTER,rng,-27,20), .018)
                if k == 3:
                    self.block(tx, 2.90, .407, width, .30, .143,
                               tone(DARK, rng, 0,38), .012)
                x = x1
        x = lo
        while x < hi-.02:
            x1 = min(hi, x+rng.uniform(.52, 1.13))
            if x1 > hi-.26:
                x1 = hi
            self.block((x+x1)/2, 2.90+rng.uniform(.0,.045), -.044,
                       x1-x-.015,.23,.78,tone(DARK, rng,-5,50),.013)
            x = x1
        if self.steps:
            sw = 3.65 if self.portal else 2.6
            for i in range(6):
                z = .657 - i*.152
                dep = 3.239 + i*.303
                self.block(0, dep, (z-.28)/2, sw, .31, .28+z-.073, DARK)
                self.block(0, dep+.024,z-.052,sw+.075,.342,.105,tone(LIME,rng,-23,10),.011)
            for sign in (-1,1):
                for i in range(3):
                    self.block(sign*(sw/2+.134), 3.40+i*.606,
                               .25-i*.152, .275, .60, 1.18-i*.304, tone(LIME,rng),.023)
        elif abs(self.offset) < 40 and rng.random() < .52:
            # Mooring rings are pinned to the lip of the stone quay.
            x = rng.uniform(-1.6,1.6)
            self.block(x,3.072,.246,.245,.063,.24,IRON,.016)
            self.rod((x,3.087,.271),(x,3.188,.271),.037,COPPER,8)
            torus(p(x,3.182,.159), .112,.021, COPPER, 12,5,self.normal)

    def votives(self, x, d, z, count, spread, power=1.5):
        """One pooled light per cluster, with individual wick and wax silhouettes."""
        rng = self.rng
        for i in range(count):
            u = (i+.5)/count
            px, pd = x + (u-.5)*spread, d + rng.uniform(-.054,.054)
            r, h = rng.uniform(.033,.06), rng.uniform(.11,.29)
            self.rod((px,pd,z), (px,pd,z+h), r, tone(WAX,rng), 8)
            self.rod((px,pd,z+h), (px+.004,pd,z+h+.033), .006, IRON, 4)
            self.rod((px,pd,z+h+.016), (px,pd,z+h+.052), .006, FLAME, 6, r2=.025)
            self.rod((px,pd,z+h+.052), (px+rng.uniform(-.012,.013),pd,z+h+.117),
                     .025, FLAME, 6, r2=.001)
        light(self.p(x, d+.055, z+.38), '#ff9e4d', power,.24)

    def sanctuary(self):
        # Corbels supporting the projection of the niche sill.
        for sign in (-1,1):
            self.block(.81*sign,.072,.895,.285,.23,.47,PLASTER,.014)
            for i in range(3):
                self.block(.81*sign,.135+.044*i,1.003+.059*i,.32+.050*i,.29+.078*i,
                           .067,LIME if i!=1 else VERDE,.009)
        # A scalloped shell of coloured marble set in a shallow gilded recess.
        p, rng = self.p, self.rng
        s, r = self.spring, self.r
        hue = rng.choice([VERDE,VERDE,mat("marble","#805042"), mat("ceramic","#356377")])
        self.block(0, -.77, (s+self.sill)/2, 2*r,.25,s-self.sill, hue)
        for i in range(13):
            a, b = pi*i/13, pi*(i+1)/13
            color = tone(hue,rng,-10,23)
            for k, m in enumerate((color,tone(color,rng,-20,0))):
                a0, a1 = a+k*(b-a)/2, a+(k+1)*(b-a)/2
                quad(p(.18*cos(a0),-.76,s+.18*sin(a0)),
                     p(.18*cos(a1),-.76,s+.18*sin(a1)),
                     p(r*cos(a1),-.21+.12*k,s+r*sin(a1)),
                     p(r*cos(a0),-.09-.12*k,s+r*sin(a0)),m)
            self.rod((.18*cos(a),-.76,s+.18*sin(a)),(r*cos(a),-.09,s+r*sin(a)),
                     .016,BRASS,5)
        self.arc(.94,1.02,-.26,-.04,BRASS,20)
        self.rod((0,-.806,s), (0,-.523,s), .182, COPPER, 14)
        self.rod((0,-.529,s), (0,-.49,s), .125, BRASS, 14)
        for sign in (-1,1):
            self.block(sign*.976,-.26,2.18,.065,.4,1.77,COPPER)
        # Hanging lamp with three fine stays and a counterweight finial.
        self.rod((0,-.165,4.14),(0,-.165,3.54),.017,BRASS)
        for i in range(3):
            a = tau*i/3+pi/2
            self.rod((0,-.165,3.58),(.245*cos(a),-.165+.245*sin(a),2.68),.009,COPPER,5)
        lathe(p(0,-.165,2.65),
              [(.011,-.305),(.056,-.235),(.037,-.206),(.18,-.116),
               (.237,-.043),(.262,.017),(.256,.054),(.19,.035),(.02,.012)],
              [BRASS,COPPER,COPPER,BRASS,COPPER,BRASS,BRASS,COPPER], 14)
        lit = rng.random() < .80 or self.wall == 0
        if lit:
            self.rod((0,-.165,2.68),(.013,-.162,2.84),.067,FLAME,8,r2=.002)
        self.block(0, -.17, 1.421, 1.22, .58, .195, VERDE, .018)
        self.block(0, -.17, 1.553, 1.34, .64, .07, TIVOLI, .012)
        if lit:
            self.votives(0,-.08,1.59,7,.99,3.2)
        else:
            self.votives(rng.choice([-.44,.44]),.262,1.32,2,.28,.7)

    def grate(self):
        # Wrought bars closing off a dark feeder gallery.
        s = self.spring
        self.block(0,-.77,2.7,2.85,.22,4.06,mat("granite","#2e2825"))
        for j in range(-6,7):
            x = j*.203
            z = s + sqrt(self.r**2 - x*x)
            self.block(x,-.213,(z+.708)/2,.045,.055,z-.708,IRON)
            for zz in (1.14, 2.67):
                self.block(x,-.177,zz,.079,.084,.093,COPPER)
        for z in (1.14,2.67,s):
            self.block(0,-.17,z,2.72,.065,.065,IRON)
        self.arc(.62, .68, -.134,-.091, BRASS, 13)
        self.arc(1.25,1.29,-.193,-.107, COPPER,18)
        for j in range(1,8):
            a = j*pi/8
            self.rod((.67*cos(a),-.114,s+.67*sin(a)),
                     (1.27*cos(a),-.114,s+1.27*sin(a)),.021,BRASS,6)
        for sign in (-1,1):
            self.block(sign*1.10,-.14,1.90,.33,.10,.41,COPPER,.018)
            torus(self.p(sign*1.10,-.023,1.807),.116,.016,BRASS,12,5,self.normal)
            self.rod((sign*1.10,-.092,1.913),(sign*1.10,.01,1.913),.035,BRASS)

    def vines(self):
        """Alternating heart-shaped leaves curled along pendant stems."""
        rng, p = self.rng, self.p
        u = rng.uniform
        for sign in (-1,1):
            if rng.random() < .18 and not self.portal:
                continue
            root = sign*u(2.23,2.90)
            for i in range(rng.randint(3,6)):
                x, d, z = root+u(-.46,.46), .32, 6.49
                fall = rng.randint(8,28)
                if self.portal:
                    d, fall = .75, rng.randint(8,22)
                span = u(-.032, .032)
                stem = [p(x, .12, z)]
                for j in range(fall):
                    z -= u(.069,.129)
                    d += u(-.023,.022)
                    x += span + u(-.037,.037)
                    leaf = (-1)**j
                    m = tone(mat('leaf','#617337'),rng,-26,21)
                    h = u(.097,.181)
                    cant = .17*sin(31.*x+4.*z)
                    twist = .33*cos(41.*d+2.55*z)
                    def edge(a,b,c):
                        a,c = a+cant*c,c-cant*a
                        b += twist*(a-.5*c)

                        return p(x+leaf*h*a,d+h*b,z-h*c)
                    a, b, c = edge(0,0,0), edge(.65,.39,.39), edge(.90,.31,1.13)
                    # Two small rounded lobes, folded across a midrib.
                    left, right = edge(.85,.23,-.04), edge(.10,.22,.69)
                    tri(a,edge(.42,.125,-.16),left,m); tri(a,left,b,m); tri(left,c,b,m)
                    tri(a,b,right,m); tri(right,b,c,m); tri(a,right,edge(-.13,.14,.33),m)
                    if j%3 == 0 or j+1 == fall:
                        stem.append(a)
                tube(stem,.011, mat("moss","#48462b"),4)

    def inscription(self):
        # A cast tablet with raised capitals. Letterforms are individual strokes
        # and wedge serifs on the face of the tablet, independent of system fonts.
        p = self.p
        self.block(0,.274,6.266,3.54,.29,.492,PORTA,.017)
        for sign in (-1,1):
            self.block(0,.418,6.266+sign*.214,3.45,.063,.029,BRASS,.006)
            self.block(sign*1.714,.418,6.266,.029,.063,.43,BRASS,.006)
            for x in (1.55,1.63):
                sphere(p(x*sign,.421,6.266), .025, GOLD, 7,4)

        paths = {
            'A': [[(0,0),(.46,1),(.90,0)],[(.20,.38),(.73,.38)]],
            'Q': [[(.49+.44*cos(tau*i/18),.5+.502*sin(tau*i/18)) for i in range(19)],
                  [(.48,.23),(.78,-.056),(1.05,-.10)]],
            'V': [[(0,1),(.44,0),(.86,1)]],
            'I': [[(.18,0),(.18,1)]],
            'T': [[(0,1),(.88,1)],[(.44,1),(.44,0)],
                  [(0,1),(0,.86)],[(.88,1),(.88,.86)]],
            'E': [[(.8,1),(.10,1),(.10,0),(.83,0)],
                  [(.10,.51),(.65,.51)],[(.8,1),(.8,.87)],[(.83,0),(.83,.14)]]
        }
        widths = dict(A=.90, Q=.98, V=.86, I=.36, T=.88, E=.83)
        widths['·'] = .46
        title = 'AQVA·VITAE'
        advance = sum(widths[c] for c in title) + .288*(len(title)-1)
        x, scale = -advance/2, .273
        for c in title:
            if c == '·':
                sphere(p((x+.23)*scale,.419,6.266),.034,GOLD,8,4)
            else:
                for path in paths[c]:
                    v = [p((x+xx)*scale,.418,6.135+scale*zz) for xx,zz in path]
                    tube(v,.013,GOLD,6)
                    for xx,zz in (path[0],path[-1]):
                        if zz in (0,1) and c in 'AVIT':
                            self.block((x+xx)*scale,.418,6.135+zz*scale,.078,.025,.018,GOLD)
            x += widths[c]+.288

    def gate(self):
        """Two bronze leaves, running scrollwork and the radiate fanlight."""
        s, r = self.spring, self.r
        p = self.p
        self.block(0,-2.14,3.26,5.05,.05,6.65,mat('glow','#fff0ca'))
        light(p(0,-.87,3.55),'#ffdfaa',25,1.55)
        self.block(0,-.43,s,3.61,.12,.17,PORTA,.013)
        for a in (-1,1):
            self.block(0,-.347,s+a*.079,3.61,.055,.024,BRASS,.005)
        # Horizontal and vertical members, hinge straps and small rosettes.
        for sign in (-1,1):
            for x in (.064,1.726):
                self.block(sign*x,-.39,2.34,.12,.144,2.60,IRON,.016)
                self.block(sign*x,-.311,2.34,.027,.018,2.53,BRASS,.003)
            for z in (1.19,1.84,2.82,3.40):
                self.block(sign*.90,-.388,z,1.68,.105,.093,PORTA,.012)
                self.block(sign*.90,-.327,z,1.68,.023,.023,BRASS,.005)
            pitch = .193
            for i in range(9):
                x = sign*(.127+pitch*i)
                self.rod((x,-.432,1.05), (x,-.432,s), .022,IRON,9)
                for z in (1.19,1.84,2.82,3.40):
                    self.block(x,-.307,z,.057,.032,.057,BRASS,.008)
            # Pairs of mirrored S-scrolls between the bars.
            for i in range(8):
                x = sign*(.127+pitch*(i+.5))
                for z in (1.508,3.117):
                    for hand in (-1,1):
                        pts = [p(x-.087*hand,-.39,z-.182*hand), p(x,-.39,z)]
                        for k in range(15):
                            t = k*1.82*pi/14
                            radius = .084 - .065*k/14
                            pts.append(p(x+hand*cos(t)*radius,-.39,z+hand*(.13+sin(t)*radius)))
                        tube(pts,.012, COPPER,6)
            # Hinged circular pull and hammered boss, carried on an escutcheon.
            cx = sign*.39
            self.block(cx,-.36,2.345,.406,.118,.41,PORTA,.029)
            for x in (-.162,.162):
                for z in (-.166,.166):
                    sphere(p(cx+x,-.286,2.345+z),.023,BRASS,8,4)
            for rad, thickness, m in ((.17,.017,BRASS),(.116,.016,COPPER)):
                torus(p(cx,-.293,2.345),rad,thickness,m,24,7,self.normal)
            sphere(p(cx,-.27,2.345),(.091,.071,.091),BRASS,14,7)
            torus(p(cx,-.18,2.178),.174,.024,COPPER,28,8,self.normal)
            self.rod((cx,-.286,2.345),(cx,-.137,2.345),.047,BRASS,10)
            # Small rhombi repeated along the lower edge.
            for i in range(4):
                x = sign*(.32+pitch*2*i)
                pts = [p(x+dx,-.468,2.327+dz) for dx,dz in
                       ((-.189,0),(0,-.395),(.189,0),(0,.395))]
                tube(pts,.018,BRASS,6,closed=True)

        # The bronze fanlight echoes the monumental half-round above the door.
        for a,b,col in ((.31,.39,BRASS),(.425,.45,IRON),(.886,.956,COPPER),
                        (1.412,1.473,COPPER),(1.708,1.806,PORTA)):
            self.arc(a,b,-.452,-.31,col,54)
        for i in range(21):
            t = pi*(i+.5)/21
            self.rod((.35*cos(t),-.383,s+.35*sin(t)),
                     (1.744*cos(t),-.383,s+1.744*sin(t)),.023,IRON,8)
            for radius in (.92,1.441):
                sphere(p(radius*cos(t),-.295,s+radius*sin(t)),.039,GOLD,7,5)
            if i%2 == 0:
                u, v = cos(t), sin(t)
                diamond = [p(x*u-y*v,-.337,s+x*v+y*u)
                           for x,y in ((.414,0),(.642,.053),(.855,0),(.642,-.053))]
                for k in range(4):
                    tri(diamond[k-1],diamond[k],p(.626*u,-.275,s+.626*v),BRASS)
        for i in range(20):
            a = (i+1)*pi/21
            self.arc(.084,.102,-.41,-.35,BRASS,12,0,tau,
                     origin=(1.584*cos(a),s+1.584*sin(a)))
        self.rod((0,-.36,s),(0,-.28,s),.235,BRASS,28)
        torus(p(0,-.277,s),.277,.026,GOLD,32,8,self.normal)
        for i in range(12):
            a = tau*i/12
            x, z = cos(a), sin(a)
            tri(p(.15*x+.033*z,-.24,s+.15*z-.033*x),
                p(.15*x-.033*z,-.24,s+.15*z+.033*x),
                p(.249*x,-.24,s+.249*z),GOLD)
        sphere(p(0,-.257,s),(.135,.11,.135),GOLD,20,10)


    def hydria(self, x, d, k, dark=False):
        """Tall two-handled water vessel with a slip-painted shoulder."""
        z = .651
        c = self.p(x,d,z)
        terracotta = tone(mat("ceramic","#a95033"),self.rng,-12,17)
        black = mat("ceramic","#33302c")
        clay, stripe = (black,terracotta) if dark else (terracotta,black)
        profile = [(.134,.0),(.138,.053),(.105,.071),(.174,.239),
                   (.217,.36),(.219,.389),(.215,.417),(.207,.441),(.169,.491),
                   (.081,.532),(.079,.637),(.103,.668),(.101,.691),
                   (.067,.69),(.062,.498),(.012,.449)]
        materials = [black, stripe, clay, clay, stripe, clay, stripe, clay,
                     clay, stripe, stripe, clay, black, black, black]
        lathe(c,[(r*k,h*k) for r,h in profile],materials,16)
        a = self.rng.uniform(-.6,.6)
        for hand in (-1,1):
            pts = [self.p(x+hand*r*k*cos(a),d+hand*r*k*sin(a),z+h*k) for r,h in
                   ((.07,.612),(.123,.627),(.176,.609),(.194,.553),(.193,.506),(.172,.465))]
            tube(pts,.019*k,stripe,6)
        self.rod((x,d,z+.44*k),(x,d,z+.457*k),.038*k,black)

    def tide_mark(self):
        """Fallen mortar, small water jugs, and the irregular moss fringe."""
        rng, p = self.rng, self.p
        u = rng.uniform
        if self.portal:
            self.hydria(-2.87,1.02,1.15)
            self.hydria(-2.839,1.559,.79,True)
            self.hydria(2.912,1.07,.99,True)
        elif rng.random() < .42:
            sign = rng.choice((-1,1))
            self.hydria(sign*2.15,.496,u(.87,1.34),rng.random()<.5)
            if rng.random() < .64:
                self.hydria(sign*2.68,.74,u(.65,.94))
        def fragment(x,d,z,r,h,m):
            n = rng.randint(4,7)
            verts = []
            for j in range(n):
                a, b = tau*j/n, u(.71,1.19)*r
                verts.append(p(x+b*cos(a),d+.77*b*sin(a),z+u(-.02,.006)))
            peak = p(x+r*u(-.49,.49), d+r*u(-.43,.43), z+h)
            for j in range(n):
                tri(verts[j-1],peak,verts[j],m)
        limit = 2.4 if abs(self.offset)==40 else 3.2
        for sign in (-1,1):
            x0, d0 = sign*u(1.63,limit), u(.4,2.4)
            for i in range(rng.randint(12,25)):
                x, d = rng.gauss(x0,.278), rng.gauss(d0,.164)
                r = u(.015,.117)
                fragment(x,d,.658,r,u(.34,.81)*r,tone(rng.choice([LIME,RUST,PLASTER,DARK]),rng))
            if self.steps:
                x0 = sign*u(2.23,2.7)
            else:
                x0 = sign*u(1.3,limit)
            moss = mat("moss","#58612d")
            for j in range(20):
                x = rng.gauss(x0,.245)
                d = 3.066 + u(-.108,.014)
                r = u(.026,.117)
                fragment(x,d,.655,r,.36*r,tone(moss,rng,-20,14))
                if j%2:
                    continue
                # Wet runners hang from the front of the projecting lip.
                depth = u(.10,.59)
                for k in range(3):
                    a, b = k/3, (k+1)/3
                    col = tone(moss,rng)
                    def edge(f,v):
                        return p(x+.01*f+v*(1.04-f)*r,3.126+.019*sin(x+4*v*f),.643-depth*f)
                    quad(edge(a,0),edge(a,1),edge(b,1),edge(b,0),col)

    def portal_stairs(self):
        p = self.p
        self.block(0,-.52, .995,4.145,2.36,.108,VERDE,.015)
        for i in range(3):
            dep, z = 1.235-.35*i, .788+.13*i
            self.block(0,dep,(z+.63)/2,4.21,.363,z-.63,LIME,.015)
            self.block(0,dep+.016,z-.023,4.254,.386,.046,TIVOLI,.009)
        for sign in (-1,1):
            x = sign*2.39
            self.block(x,.476,.882,.77,.886,.449,DARK,.019)
            self.block(x,.476,1.132,.835,.964,.101,TIVOLI,.021)
            lathe(p(x,.47,1.18),
                  [(.38,0),(.38,.057),(.31,.10),(.32,.147),(.318,.182),(.275,.2),
                   (.27,.258),(.247,.27),(.214,1.881),(.248,1.895),(.248,1.95),
                   (.213,1.96),(.225,2.06),(.325,2.236),(.339,2.267),(.345,2.31)],
                  [CARVE,LIME,BRASS,TIVOLI,CARVE,LIME,GOLD,VERDE,BRASS,CARVE,BRASS,
                   TIVOLI,CARVE,LIME,BRASS],24)
            for i in range(18):
                t = i*tau/18
                self.rod((x+.242*cos(t),.47+.242*sin(t),1.455),
                         (x+.213*cos(t),.47+.213*sin(t),3.077),.014,COPPER,6)
                # Individual acanthus tips turned out over the bell.
                pts = [p(x+a*cos(t),.47+a*sin(t),zz) for a,zz in
                       ((.212,3.137),(.246,3.225),(.322,3.34),(.374,3.38),(.38,3.322))]
                tube(pts,[.017,.036,.05,.033,.014],TIVOLI,6)
            self.block(x,.47,3.544,.776,.761,.115,CARVE,.013)
            self.block(x,.47,3.63,.843,.85,.063,LIME,.01)
            self.block(x,1.348,.85,.68,.805,.43,VERDE,.03)
            self.block(x,1.348,1.086,.735,.84,.09,TIVOLI,.017)
            lathe(p(x,1.348,1.123),
                  [(.26,.0),(.271,.07),(.182,.131),(.135,.32),(.151,.42),
                   (.112,.47),(.138,.69),(.243,.762),(.247,.82),(.037,.82)],
                  [COPPER,BRASS,PORTA,BRASS,COPPER,PORTA,BRASS,COPPER,BRASS],16)
            self.votives(x,1.348,1.943,4,.356,3.4)
        # Small bronze dentils tilted along the archivolt.
        for j in range(37):
            t = (j+.5)*pi/37
            self.arc(2.115,2.203,.163,.268,BRASS,2,t-.021,t+.021,ends=True)
        self.arc(2.204,2.236,.159,.26,COPPER,64)
        self.arc(1.788,1.817,.202,.274,BRASS,64)
        self.inscription()

    def build(self):
        self.wall_core()
        self.courses()
        self.surrounds()
        self.paving()
        if self.portal:
            self.gate()
            self.portal_stairs()
        elif self.drain:
            self.grate()
        else:
            self.sanctuary()
        self.vines()
        self.tide_mark()


def build():
    for side in range(4):
        spans = 5 if side%2 else 3
        for bay in range(-spans,spans+1):
            Bay(side,8*bay).build()

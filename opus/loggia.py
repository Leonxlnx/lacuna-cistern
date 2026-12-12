"""Marble loggias carried over the water on low segmental arches.

The walkways occupy the old eight-metre structural grid, straddling the
piers. Local u follows each bridge, d projects into the central aisle. One
bay houses three arches above deck and one wide passage at water level.
"""
from random import Random
from world.geo import *


SHELL = mat('marble','#f3deba')
MARMOR = mat('marble','#e3cba6')
PALE = mat('stone','#ddc9aa')
MALT = mat('stone','#b79a72')
GIALLO = mat('marble','#edc487')
PORPHYRY = mat('marble','#aa6049')
JADE = mat('marble','#678c7e')
MORTAR = mat('plaster','#78664e')
BASALT = mat('granite','#6c6053')
BRONZE = mat('bronze','#805f40')
PATINA = mat('bronze','#397764')
GOLD = mat('gold','#f9d490')
BRASS = mat('brass','#c69751')
GLASS = mat('ceramic','#255276')
TEAL = mat('ceramic','#1d645e')
WINE = mat('cloth','#923027')
INDIGO = mat('cloth','#245b68')
SILK = mat('cloth','#e4ac55')
WARP = mat('cloth','#f3d9a1')
STONE = (MARMOR,PALE,MALT,PALE,GIALLO,PALE)


class Bay:
    def __init__(self,x,y,side,rich):
        self.x, self.y, self.side = x, y, side
        self.rich = rich
        self.rng = Random(53431+x*937+y*1717)
        self.angle = pi/2 if side else 0
        self.axis = (-side,0,0) if side else (0,-1,0)

    def p(self,u,d,z):
        if self.side:
            return self.x-self.side*d,self.y+u,z
        return self.x+u,self.y-d,z

    def block(self,u,d,z,w,t,h,m,b=.009):
        box(self.p(u,d,z),(w,t,h),m,self.angle,b)

    def arc(self,x,z,w,h,profile,materials,count,a=0,b=pi,ends=False):
        for i in range(count+1):
            t = a+(b-a)*i/count
            row = [self.p(x+(w+r)*cos(t),d,z+(h+r)*sin(t)) for r,d in profile]
            if i:
                for j, material in enumerate(materials):
                    quad(prev[j],row[j],row[j+1],prev[j+1],material)
            if ends and i in (0,count):
                cap(row,materials[0],bool(i))
            prev = row

    def arch(self,x,z,w,h,thickness,roof,base):
        """Alternating rubbed voussoirs and cut spandrels above a solid core."""
        rng,p = self.rng,self.p
        rear, front = (-.708,.694) if base else (.555,.904)
        outer = thickness
        n = 39 if base else 19
        t = pi/n
        for i in range(n):
            key = i==n//2
            s = rng.choice(STONE) if base or i%2 else SHELL
            if key:
                s = GIALLO
            elif not base and i%2:
                s = PORPHYRY if self.side else JADE
            face = front+rng.uniform(.016,.039)+(.044 if key else 0)
            inward = -.041 if key else 0
            wedge = ((inward,rear-.02),(inward,face-.032),
                     (inward+.025,face),(outer-.025,face),
                     (outer,face-.026),(outer,rear-.02))
            cut = .0018 if base else .003
            self.arc(x,z,w,h,wedge,(s,)*5,3,i*t+cut,(i+1)*t-cut,True)
            # Backing grout, cut to the same curve as the exposed blocks.
            self.arc(x,z,w,h,((.012,rear),(.012,front),(outer,front),
                                (outer,rear),(.012,rear)),(MORTAR,)*4,3,i*t,(i+1)*t)
        for i in range(2*n+1):
            a = pi*i/(2*n)
            xx = x+(w+outer-.004)*cos(a)
            lo = z+(h+outer-.004)*sin(a)
            row = [p(xx,d,k) for k,d in
                   ((lo,front-.04),(roof,front-.04),(roof,rear),(lo,rear))]
            if i:
                quad(prev[0],prev[1],row[1],row[0],rng.choice(STONE))
                quad(prev[2],prev[3],row[3],row[2],PALE)
            if i in (0,2*n):
                quad(*row,PALE)
            prev = row
        # Narrow gilt arris and a darker serpentine outer drip mould.
        for r in (.012,outer-.023):
            section = ((r-.021,front-.015),(r-.018,front+.045),
                       (r-.011,front+.061),(r+.009,front+.067),
                       (r+.022,front+.049),(r+.022,front-.008))
            self.arc(x,z,w,h,section,(BASALT,MARMOR,BRASS,GOLD,PATINA),n*3)
        if not base:
            # Small enamel studs on every other wedge catch the lamplight.
            for i in range(1,n,2):
                a = t*(i+.5)
                at = p(x+(w+outer*.5)*cos(a),front+(.081 if i==n//2 else .036),
                       z+(h+outer*.5)*sin(a))
                torus(at,.038,.009,BRASS,12,5,self.axis)
                sphere(at,.031,TEAL if i==n//2 else GOLD,8,4)

    def bridge(self):
        b = self.block
        self.arch(0,.485,2.865,1.479,.308,2.313,True)
        for side in (-1,1):
            # Footings flare around the older water-stained abaci.
            for i,(z,w,t,h,m) in enumerate((
                    (.070,.480,1.69,.294,BASALT),(.276,.392,1.609,.138,MALT),
                    (.373,.363,1.524,.077,PALE),(.449,.39,1.59,.073,MARMOR))):
                b(3.018*side,0,z,w,t,h,m,.015)
            b(3.267*side,0,1.539,.23,1.38,1.536,MALT,.016)
            for i in range(7):
                b(3.254*side,.704,.887+.218*i,.183,.082,.211,
                  self.rng.choice(STONE))
        # The slab forms the circulation surface around each column shaft.
        slab = 3.124 if self.side else 3.996
        b(0,0,2.361,slab*2,1.66,.111,PALE,.015)
        b(0,0,2.474,slab*2,1.71,.13,JADE,.012)
        for i in range(10):
            b(slab*(2*i-9)/10,0,2.564,slab*.2-.006,1.80,.082,
              self.rng.choice(STONE),.011)
        for z,d,h,m in ((2.34,.842,.027,BRASS),(2.391,.86,.036,MARMOR),
                        (2.483,.873,.054,TEAL),(2.526,.876,.021,GOLD)):
            b(0,d,z,6.42,.087,h,m,.006)
        for i in range(42):
            b((i-20.5)*.15,.823,2.273,.095,.173,.109,
              self.rng.choice(STONE),.011)
        # Scallop-and-pearl bosses either side of the water arch.
        for side in (-1,1):
            self.patera(2.621*side,.695,1.936,.222)
            self.patera(2.171*side,.69,2.083,.116)

    def patera(self,u,d,z,r):
        """A concave palm shell with a fluted edge and central glass cabochon."""
        def pt(a,s,h):
            return self.p(u+s*r*cos(a),d+r*h,z+s*r*sin(a))
        center = self.p(u,d,z)
        cyl(add(center,mul(self.axis,-.067)),add(center,mul(self.axis,r*.024)),
            r,TEAL,36)
        torus(add(center,mul(self.axis,r*.026)),r*.92,r*.082,GOLD,36,6,self.axis)
        for k in range(12):
            a = tau*k/12
            right = pt(a,.247,.037)
            tip = pt(a,.814,.01)
            fold = pt(a,.54,.226)
            for sign in (-1,1):
                rib = pt(a+sign*.237,.565,.017)
                tri(right,fold,rib,SHELL)
                tri(rib,fold,tip,GIALLO if k%2 else SHELL)
        sphere(add(center,mul(self.axis,r*.13)),r*.214,GOLD,14,7)

    def balusters(self):
        b,p,rng=self.block,self.p,self.rng
        for bay in (-1,0,1):
            u = bay*1.94
            # A solid base, turned balusters and a two-piece marble handrail.
            for z,t,h,m in ((2.656,.247,.122,MARMOR),(2.729,.201,.044,BRASS),
                            (3.239,.181,.045,JADE),(3.287,.212,.059,SHELL),
                            (3.333,.245,.051,MARMOR)):
                b(u,.757,z,1.784,t,h,m)
            for i in range(-3,4):
                x = u+.225*i
                m=rng.choice((MARMOR,GIALLO,SHELL,PALE))
                profile = ((.074,2.740),(.077,2.776),(.070,2.789),(.049,2.795),
                           (.046,2.813),(.064,2.840),(.072,2.875),(.069,2.912),
                           (.054,2.954),(.037,2.985),(.033,3.019),(.035,3.071),
                           (.043,3.106),(.051,3.133),(.062,3.145),(.062,3.167),
                           (.055,3.179),(.074,3.191),(.074,3.223))
                colors=[m]*(len(profile)-1)
                colors[1],colors[14],colors[16] = BRASS,BRASS,JADE
                lathe(p(x,.757,0),profile,colors,16 if self.rich else 10)
            # Bronze safety railing on the far edge. The thin members
            # preserve a view through the arcade to the next chandelier.
            for z,r in ((3.389,.034),(2.733,.024)):
                cyl(p(u-.98,-.749,z),p(u+.98,-.749,z),r,PATINA,10)
            for i in range(-4,5):
                x=u+.217*i
                cyl(p(x,-.749,2.592),p(x,-.749,3.39),.015,BRONZE,7)
                sphere(p(x,-.749,3.385),.039,BRASS,7,4)

    def shaft(self,u):
        p,b=self.p,self.block
        d=.739
        b(u,d,2.712,.38,.38,.222,MARMOR,.02)
        b(u,d,2.839,.342,.342,.056,BASALT,.007)
        foot=((.156,2.859),(.173,2.886),(.173,2.914),(.146,2.937),
              (.131,2.961),(.142,2.986),(.142,3.003),(.118,3.026))
        lathe(p(u,d,0),foot,(MARMOR if self.side else SHELL),24)
        # Real spiral fluting. The tiny helical fillets pick up a moving
        # highlight as the camera passes the aisle.
        n=60 if self.rich else 40
        for i in range(28):
            t=i/27
            section=[]
            for j in range(n):
                a=tau*j/n
                r=.122-.027*t+.009*sin(t*pi)+.008*cos(10*a)
                b0=a+2.18*t
                section.append(p(u+r*cos(b0),d+r*sin(b0),3.02+1.548*t))
            if i:
                for j in range(n):
                    material = JADE if self.side else MARMOR
                    if j%(n//10)==0:
                        material=BRASS if self.rich else GIALLO
                    quad(prev[j-1],prev[j],section[j],section[j-1],material)
            prev=section
        crown=((.094,4.542),(.119,4.565),(.124,4.584),(.108,4.611),
               (.127,4.663),(.141,4.729),(.177,4.804),(.176,4.836))
        lathe(p(u,d,0),crown,[MARMOR,BRASS,GOLD,JADE,JADE,MARMOR,MARMOR],24)
        for j in range(10):
            a=j*tau/10
            def leaf(r,t,z):
                return p(u+r*cos(a+t),d+r*sin(a+t),z)
            base=leaf(.11,0,4.604)
            tip=leaf(.20,0,4.762)
            crease=leaf(.166,0,4.717)
            for hand in (-1,1):
                wing=leaf(.148,.283*hand,4.702)
                tri(base,wing,crease,SHELL)
                tri(wing,tip,crease,GIALLO)
            sphere(tip,.021,BRASS,8,4)
        b(u,d,4.851,.425,.423,.066,SHELL)
        b(u,d,4.891,.431,.437,.017,BRASS,.004)
        b(u,d,4.914,.451,.454,.037,MARMOR)
        for z,r,t,m in ((3.337,.128,.018,BRASS),(3.374,.129,.011,GOLD),
                        (4.512,.109,.016,BRASS)):
            torus(p(u,d,z),r,t,m,24,6)

    def arcade(self):
        b=self.block
        for i in (-3,-1,1,3):
            self.shaft(i*.97)
        for u in (-1.94,0,1.94):
            self.arch(u,4.930,.785,.804,.185,5.995,False)
        for u in (-1.94,0,1.94):
            for j in range(12):
                b(u+(j-5.5)*.155,.866,6.018,.100,.247,.105,
                  self.rng.choice(STONE))
        for i in (-3,-1,1,3):
            self.patera(.97*i,.875,5.602,.191)
        for z,d,h,w,t,m in (
                  (6.002,.729,.051,5.99,.422,JADE),
                  (6.073,.724,.045,6.06,.53,BRASS),
                  (6.124,.714,.085,6.084,.559,SHELL),
                  (6.201,.707,.084,6.127,.617,PORPHYRY),
                  (6.272,.696,.060,6.164,.68,MARMOR),
                  (6.317,.683,.032,6.177,.69,GOLD)):
            # Leave a return joint between the two perpendicular cornices.
            relief = max(0,w/2-2.914) if self.side and self.y==0 else 0
            b(-relief/2,d,z,w-relief,t,h,m,.01)

    def carving(self):
        """String of egg-and-dart carvings over the water and gilt acanthus
        leaves tucked into the upper arcade's triangular spandrels."""
        p,rng = self.p,self.rng
        n=39
        for i in range(n):
            angle=pi*(i+.5)/n
            # Unequal radii around the ellipse alter the width of each egg.
            def cartouche(u,r,h):
                a=angle+u*pi/n
                return p((3.019+r)*cos(a),.694+h,(1.633+r)*sin(a)+.485)
            if rng.random()<.05:
                continue
            metal=GOLD if i%3==0 else BRASS
            stone=JADE if i%2 else PORPHYRY
            if i==n//2:
                self.patera(0,.775,2.117,.094)
                continue
            profile=((.378,.112,.011),(.378,.112,.047),(.286,.085,.064),
                     (.243,.071,.056),(.168,.050,.077),(.082,.029,.092))
            colors=(BASALT,metal,PATINA,stone,stone)
            for k,(w,t,z) in enumerate(profile):
                row=[cartouche(w*a*(1-.23*b),t*b,z) for a,b in ring(14)]
                if k:
                    for j in range(14):
                        quad(prev[j-1],prev[j],row[j],row[j-1],colors[k-1])
                prev=row
            cap(prev,stone)
            # A separate gilt lanceolate leaf between consecutive shells.
            for hand in (-1,1):
                a=cartouche(.5,.103,.015)
                b=cartouche(.5,-.106,.013)
                d=cartouche(.5,.008,.082)
                w=cartouche(.50+.119*hand,.027,.038)
                tri(a,d,w,metal)
                tri(b,w,d,GIALLO)
        for index in (-1,1):
            # Two sprays per spandrel curve away from the enamel patera.
            for hand in (-1,1):
                def acanthus(t):
                    return index*.97+hand*(.069+.688*t),5.725+.186*sin(t*pi/2)
                for delta,stone in ((0,GOLD),(.023,PATINA)):
                    tube([p(u,.873,z+delta) for u,z in
                         (acanthus(t/24) for t in range(25))],.012,stone,6)
                for i in range(10):
                    t=i/10
                    u,z=acanthus(t)
                    for sign in (-1,1):
                        bent= max(.054,.157-.107*t)
                        orientation=sign*(1.021-.32*t)
                        if sign==1 and i>2:
                            bent=min(bent,5.979-z)
                        def point(a,b,d):
                            x=a*cos(orientation)-b*sin(orientation)
                            v=a*sin(orientation)+b*cos(orientation)
                            return p(u+x*hand,.861+d,z+v)
                        base=point(0,0,0)
                        tip=point(bent,0,.001)
                        for j in range(5):
                            f=(j+1)/6
                            width=.024*sin(f*pi)
                            row=[point(f*bent,side*width,
                                  .028*(1.-abs(side)*.84)*sin(pi*f))
                                  for side in (-1,0,1)]
                            if not j:
                                tri(base,row[0],row[1],SHELL)
                                tri(base,row[1],row[2],GIALLO)
                            else:
                                quad(prev[0],prev[1],row[1],row[0],SHELL)
                                quad(prev[1],prev[2],row[2],row[1],GIALLO)
                            prev=row
                        tri(tip,row[0],row[1],SHELL)
                        tri(tip,row[1],row[2],GIALLO)
                        if sign==1:
                            sphere(p(u,.891,z),.018,BRASS,8,4)
        # Pearl and reel course immediately beneath the gold-leaf cornice.
        for i in range(55):
            u=(i-27)*.104
            if rng.random()<.058:
                continue
            at=p(u,1.017,6.204)
            sphere(at,.031,GIALLO,9,4)
            cyl(p(u-.044,1.014,6.204),p(u-.035,1.014,6.204),.032,BRASS,8)

    def banner(self):
        """A notched silk standard hangs clear of the two outer arches."""
        p,rng=self.p,self.rng
        rich=self.rich
        width=.618 if rich else .525
        phase=rng.random()*tau
        drop=rng.uniform(1.81,2.13)
        cloth=WINE if self.x*self.y>0 else INDIGO
        if not self.side:
            cloth=WINE if abs(self.x)!=16 else INDIGO
        skew=rng.uniform(-.135,.135)
        def panel(u,v,h=0):
            x=u/width
            t=v/2
            # The rod carries the full width. Long folds spread slightly
            # below it, hanging lower between the five discrete loops.
            flutter = .062*sin(3.2*pi*x+.54*t)*(.44+t)
            flutter += .027*sin(6.6*pi*x-.49*t)+.019*sin(11.9*x+phase+t)
            xx = u*(1-.055*t)+t*t*(skew+.013*sin(phase+12*t))
            y = .984+h+flutter+.064*t*sin(phase+2.6*t)
            z = 5.409 - drop*t-.028*sin(2*pi*x)**2*(1-t)
            z -= .29*max(0,t-.65)/.35*(1-abs(x)) + .065*t*sin(phase+4*x)
            return p(xx,y,z)
        def rod(u):
            return p(u,.984,5.493)
        cyl(rod(-.815),rod(.815),.024,BRASS,16)
        for side in (-1,1):
            sphere(rod(side*.823),.049,GOLD,14,7)
            cyl(rod(side*.706),p(side*.706,.854,5.473),.017,BRONZE,10)
        for i in range(-2,3):
            u=i*width/2
            loop=[]
            for j in range(13):
                a=tau*j/13
                loop.append(p(u,.984+.039*cos(a),5.487+.048*sin(a)))
            tube(loop,.007,GOLD,6,True)
            cyl(p(u,.984,5.445),panel(u,.025),.018,SILK,7)
        n,k = (48,76) if rich else (32,48)
        for j in range(k+1):
            row=[panel((i/n*2-1)*width,2*j/k) for i in range(n+1)]
            if j:
                for i in range(n):
                    quad(prev[i],prev[i+1],row[i+1],row[i],cloth)
            prev=row
        # The inlaid lines follow the actual folds of the weave.
        def line(points,r,m):
            tube([panel(u,v,.008) for u,v in points],r,m,5)
        for side in (-1,1):
            for d,r,m in ((0,.009,SILK),(.054,.015,SILK),(.092,.005,WARP)):
                line([((width-d)*side,j/20) for j in range(41)],r,m)
            for i in range(19):
                v=.104+.098*i
                u=side*(width-.054)
                a,b,c,d = [panel(u+s,v+t,.019) for s,t in
                           ((-.027,0),(0,.041),(.027,0),(0,-.041))]
                quad(a,b,c,d,WARP)
        for v in (.054,.116,1.904,1.992):
            line([((i/24-1)*width,v) for i in range(49)],
                 .012 if v in (.054,1.992) else .005,SILK)
        # Embroidered solar calendar with long and short flame-shaped rays.
        def polar(a,r):
            return r*cos(a),.945+r*sin(a)
        for r,w,m in ((.119,.014,WARP),(.178,.019,SILK),(.395,.012,SILK)):
            line([polar(tau*i/64,r) for i in range(65)],w,m)
        for i in range(24):
            a=tau*i/24
            tip=.367 if i%2 else .306
            for j in range(7):
                t=j/6
                r=.177+(tip-.177)*t
                b=a+.115*sin(pi*t)
                span=.117*(1-t*.982)
                row=[panel(*polar(b+q*span,r),.013) for q in (-1,0,1)]
                if j:
                    quad(prev[0],prev[1],row[1],row[0],WARP)
                    quad(prev[1],prev[2],row[2],row[1],SILK)
                prev=row
        for i in range(8):
            a=i*tau/8
            tri(panel(0,.945,.016),panel(*polar(a,.113),.012),
                panel(*polar(a+.48,.036),.012),WARP)
        # Two branched laurel sprigs below the disk.
        for hand in (-1,1):
            def frond(t):
                return hand*.368*sin(t*1.429),1.767-.322*(t**1.7)
            line([frond(i/31) for i in range(32)],.008,SILK)
            for i in range(1,9):
                t=i/9
                u,v=frond(t)
                a=-1.24*t
                for sign in (-1,1):
                    b=a+sign*.854
                    def leaf(x,y,h):
                        return panel(u+hand*(x*cos(b)-y*sin(b)),
                                     v+x*sin(b)+y*cos(b),h)
                    tip,root=leaf(.075,0,.011),leaf(0,0,.012)
                    fold=leaf(.031,0,.029)
                    for q in (-1,1):
                        edge=leaf(.034,.016*q,.009)
                        tri(tip,edge,fold,SILK)
                        tri(root,edge,fold,WARP)
        for i in range(-14,15):
            end=panel(width*i/14,1.997)
            tip=add(end,(rng.uniform(-.02,.02),.013,-rng.uniform(.055,.108)))
            cyl(end,tip,.006,SILK,5,.004)
            if not i%7:
                sphere(tip,.021,BRASS,9,4)

    def lamp(self,u):
        """A fluted bronze oil bowl on a short corbel, grazing the balusters."""
        p,b=self.p,self.block
        b(u,.961,3.073,.143,.112,.324,PATINA,.016)
        b(u,1.096,3.236,.195,.499,.087,MARMOR,.016)
        path=[p(u,.95+.369*sin(t*pi/2),2.88+.338*t) for t in (j/18 for j in range(19))]
        tube(path,.041,BRASS,9)
        for sign in (-1,1):
            curve=[]
            for i in range(34):
                t=i/33
                a=t*1.81*pi-pi*.62
                radius=.138*(1-.84*t)
                curve.append(p(u+.052*sign,1.094+radius*cos(a),3.081+radius*sin(a)))
            tube(curve,.013,GOLD,7)
            sphere(curve[-1],.022,BRASS,10,5)
        pos=p(u,1.268,3.275)
        profile=((.023,0),(.098,.001),(.104,.025),(.084,.041),(.056,.067),
                 (.043,.118),(.064,.132),(.066,.162),(.115,.19),(.144,.223),
                 (.16,.285),(.174,.299),(.163,.308),(.149,.296),(.124,.232),
                 (.072,.208),(.068,.225),(.031,.248),(.026,.277),(.001,.277))
        lathe(pos,profile,[BRONZE,GOLD,BRASS,PATINA,BRONZE,GOLD,BRASS,BRONZE,
                          PATINA,BRONZE,GOLD,GOLD,BRASS,BRONZE,BRONZE,PATINA,
                          BRASS,BRONZE,BASALT],40)
        for k in range(20):
            a=k*tau/20
            def pin(r,h,dt=0):
                return add(pos,(r*cos(a+dt),r*sin(a+dt),h))
            tube([pin(r,h) for r,h in ((.058,.132),(.077,.163),(.119,.19),
                  (.145,.222),(.164,.282),(.171,.298))],.006,GOLD,6)
            sphere(pin(.159,.26),.018,GOLD if k%2 else GLASS,9,4)
        heat=mat('flame','#ffbc62')
        core=mat('flame','#fff3b5')
        wick=add(pos,(0,0,.276))
        for i in range(3):
            a=2*pi*i/3
            points=[add(wick,(r*cos(a)+.002-h*h*.72,r*sin(a)+h*h*.52,h))
                    for r,h in ((.015,.00),(.024,.034),(.019,.059),(.014,.092),
                                (.008,.119),(.04,.152-i*.012))]
            tube(points,[.014,.028,.025,.016,.009,.001],heat if i else core,8)
        light(add(wick,(0,0,.113)),'#ffb762',.93,.178)

    def build(self):
        self.bridge()
        self.balusters()
        self.arcade()
        self.banner()
        self.carving()
        if self.rich:
            # One at each end of the central opening on the first two bays.
            if not self.side and abs(self.x)==8:
                for sign in (-1,1):
                    self.lamp(sign*.97)
            else:
                self.lamp(.97 if self.side else -copysign(.97,self.x))


def build():
    for side in (-1,1):
        for x in (8,16,24):
            Bay(x*side,4,0,x<24).build()
        for y in (-8,0):
            Bay(12*side,y,side,y==0).build()

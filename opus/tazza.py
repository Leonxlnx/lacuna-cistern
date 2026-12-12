"""Marble hippocampi, chased shells and individual glass tesserae for the tazza."""
from random import Random

from world.geo import *
from world.fountain import frame, oval, bead, xy, Z, VENTS, wedge, leaf

ivory=mat('marble','#efdaba')
stain=mat('marble','#957750')
shell=mat('marble','#c99867')
milk=mat('ceramic','#ffedca')
ocean=mat('ceramic','#1d6370')
wine=mat('ceramic','#993738')
onyx=mat('ceramic','#202735')
brass=mat('brass','#c39152')
aureus=mat('gold','#f2c56b')
pale=mat('gold','#fede9f')
bronze=mat('bronze','#786044')
verde=mat('bronze','#518073')
porphyry=mat('marble','#854537')
deep=mat('granite','#273738')
copper=mat('bronze','#ae7054')


def curve(points,n):
    """Catmull-Rom interpolation through the measured sections."""
    path=[]
    for i in range(len(points)-1):
        a,b,c,d=points[max(0,i-1)],points[i],points[i+1],points[min(i+2,len(points)-1)]
        for j in range(n):
            t=j/n
            path.append(tuple(.5*(2*x+(-w+y)*t+(2*w-5*x+4*y-z)*t*t+
                (3*(x-y)-w+z)*t*t*t) for w,x,y,z in zip(a,b,c,d)))
    return path+[points[-1]]


def scallop(a):
    """Fluted convex shell or half palmette, set into the arc of the bowl."""
    p=frame(xy(a,1.928,1.64),xy(a+pi/2),xy(a),Z)
    def pos(t,s,h=0):
        v=.47*t
        width=.028+.35*t**.84
        wave=.021*cos(9*pi*s)*t**.5
        arch=sin(t*pi)**.65
        return p(s*width,.005+.103*t+.125*arch*(1-.63*s*s)+wave+h,
                 v*(1-.23*s*s)+.008*t*cos(9*pi*s))
    n,m=23,108
    vs=[pos(i/n,2*j/m-1) for i in range(n+1) for j in range(m+1)]
    fs=[]; colors=[]
    for i in range(n):
        for j in range(m):
            k=i*(m+1)+j
            fs.append((k,k+1,k+m+2,k+m+1))
            colors.append(onyx if j%12==0 else ocean if j%12 in (1,11) else
                          (ivory if j//12%2 else shell))
    mesh(vs,fs,colors,True)
    tube([pos(1,2*j/m-1,.008) for j in range(m+1)],.014,brass,10)
    for j in range(10):
        s=2*j/9-1
        tube([pos(i/24,s,.006) for i in range(25)],.009 if j in (0,9) else .0055,aureus,8)
        bead(pos(1,s,.023),.012,milk,n=12,rings=8)
    for i in range(16):
        bead(pos(.94,i/7.5-1,.021),.009,pale,10,6)
    oval(p,(0,.032,.029),(.069,.05,.083),brass,n=24,k=12)
    oval(p,(0,.073,.028),(.05,.037,.057),milk,n=24,k=13)


def fish(a):
    # Classical dolphin volute. The short head bears the weight of the tazza
    # and the tail doubles back down toward a footing at the island edge.
    rad=xy(a);side=xy(a+pi/2)
    p=frame((0,0,0),side,rad,Z)
    lines=curve([(2.17,.54,.026,.032),(2.10,.55,.084,.063),
        (1.975,.6,.095,.075),(1.88,.673,.163,.16),(1.769,.795,.216,.224),
        (1.60,1.01,.188,.225),(1.407,1.13,.14,.193),(1.19,1.126,.115,.141),
        (1.05,1.01,.084,.116),(.99,.88,.066,.088),(.877,.85,.047,.063),
        (.845,.955,.043,.045),(.91,1.024,.022,.03),(.966,.992,.005,.006)],7)
    def skin(i,b,h=0):
        r,z,rx,rz=lines[i]
        l,rgt=lines[max(0,i-1)],lines[min(len(lines)-1,i+1)]
        dr,dz=rgt[0]-l[0],rgt[1]-l[1]
        s=1/hypot(dr,dz)
        u=cos(b)*(rz+h)
        return p(sin(b)*(rx+h),r+u*dz*s,z-u*dr*s)
    n=48; vs=[]; fs=[]; ms=[]
    for i in range(len(lines)):
        for j in range(n):
            vs.append(skin(i,j*tau/n))
            if i:
                u,v=i*n+j,i*n+(j+1)%n
                fs.append((u-n,v-n,v,u))
                ms.append(ivory if j not in (0,n-1) else shell)
    mesh(vs,fs,ms,True)
    for s in (-1,1):
        # Paired spiraled brows, eyelids and glass pupils.
        eye=p(s*.183,1.883,.774)
        torus(eye,.064,.017,shell,36,9,mul(side,s))
        torus(eye,.048,.009,aureus,36,8,mul(side,s))
        oval(p,(s*.186,1.883,.774),(.024,.043,.043),onyx,n=18,k=11)
        oval(p,(s*.205,1.905,.784),(.007,.012,.012),milk,n=12,k=7)
        path=curve([(.04,2.156,.539),(.082,2.08,.54),(.095,1.975,.573),
                    (.14,1.887,.592),(.163,1.839,.616),(.178,1.81,.676)],5)
        for k,r,m in [(0,.011,deep),(.019,.01,brass)]:
            tube([p(s*x,y,z+k) for x,y,z in path],r,m,9)
        for row in range(4):
            path=[p(s*(.161+.016*row),1.873+.107*cos(.18+i*.068),
                    .739+(.095+.017*row)*sin(.18+i*.068)) for i in range(50)]
            tube(path,.012 if row%2 else .009,brass if row==1 else ivory,8)
        # Undercut fin with raised fluting curling around each shoulder.
        for j in range(11):
            d=j/10
            path=curve([(.153,1.72,.715+.17*d),(.233,1.64,.693+.235*d),
                        (.283,1.476-.07*d,.696+.27*d),
                        (.294+.075*d,1.33-.124*d,.78+.253*d),
                        (.238+.118*d,1.31-.156*d,.81+.32*d)],5)
            leaf([p(s*x,y,z) for x,y,z in path],Z,mul(side,s),.032,
                 shell if j%3==0 else ivory, brass if j%2==0 else None)
        # Scale rows stagger at the lateral line, wrapping around the volute.
        for row in range(12):
            i0=32+row*3
            for j in range(6):
                b0=s*(.38+j*.365+.14*(row%2))
                pts=[skin(i0+int(2.6*sin(pi*k/12)),b0+s*(k/12-.5)*.352,.005)
                     for k in range(13)]
                tube(pts,.0045 if row<6 else .003,
                     brass if (row+j)%4==0 else stain,6,caps=False)
    for i in range(10):
        j=22+3*i
        path=[skin(j+k,.0,(.046+.05*sin(i/10*pi))*sin(k/8*pi)) for k in range(9)]
        leaf(path,side,Z,.038,ivory,brass)
    for i in (27,29,53,55,61):
        tube([skin(i,j*tau/56,.004) for j in range(56)],.011,
             aureus if i%2 else bronze,8,True)
    oval(p,(0,1.923,.48),(.233,.33,.079),verde,n=30,k=11)
    for j in range(13):
        b=j*tau/13
        path=[p(.262*cos(b)*t,1.92+.34*sin(b)*t,.452+.086*sin(t*pi)) for t in (0,.25,.5,.75,1)]
        leaf(path,add(mul(side,sin(b)),mul(rad,-cos(b))),Z,.06,shell,aureus)


def mosaic(rng):
    # Each chip has a unique height, chipped margin and independently
    # sloped sides. The interlocking braids swap order at each crossing.
    for r,z,n,rows,width in ((2.78,.245,624,9,.227),(3.102,.075,672,8,.192)):
        for i in range(n):
            a=tau*i/n
            t=24*(a+pi/n)
            for j in range(rows):
                if rng.random()<.018: continue
                x=(j+.5)/rows*2-1
                field=(x-.445*sin(t))*(x+.445*sin(t))
                y=x-(.445 if cos(t)>0 else -.445)*sin(t)
                col=(deep if field>0 else porphyry)
                if abs(x-.445*sin(t))<.17:col=shell
                if abs(x+.445*sin(t))<.17:col=ocean
                if abs(y)<.17:col=ivory if cos(t)>0 else ocean
                if j==0 or j==rows-1:col=brass if i%4==0 else ivory
                if abs(sin(t))>.965 and abs(x)<.14:col=pale
                m=mat(kinds[col[0]],[e*rng.uniform(.91,1.05) for e in col[1:]])
                h=z+rng.uniform(.007,.013)
                r0=r+width*(j/rows-.5)+.001
                r1=r+width*((j+1)/rows-.5)-.001
                wedge(a+.00035,a+tau/n-.00035,[(r0,z-.003),(r0,h),(r1,h),(r1,z-.003)],m,1)
        for s in (-1,1):torus((0,0,z+.007),r+s*width*.51,.007,brass,400,7)


def swag(a):
    # Two braided garlands, a pair of swifts and pearl drops hang from
    # small bronze eyes between the six lion spouts.
    def strand(u,z):
        b=a+u*.396
        return xy(b,2.048+.031*(1-u*u),2.227-z*(1-u*u))
    for k in range(2):
        for s in (1,-1):
            points=[]
            for j in range(161):
                u=j/80-1
                points.append(add(strand(u,.17+.128*k),add(xy(a+u*.396,.007*s*cos(90*u)),(0,0,.007*s*sin(90*u)))))
            tube(points,.009,aureus if s==1 else bronze,7)
    for j in range(-14,15):
        u=j/14
        pt=strand(u,.298)
        bead(pt,.023 if j%2==0 else .015,brass if j%2 else milk,10,6)
        if j%4==0:
            end=add(pt,(0,0,-.076))
            cyl(pt,end,.006,brass,6)
            bead(end,(.021,.021,.036),ocean if j%3 else wine,14,9)
            bead(add(end,(0,0,-.036)),.008,pale,9,5)
    for s in (1,-1):
        pt=strand(s,.17)
        cyl(xy(a+s*.396,1.975,2.227),pt,.023,brass,9)
        bead(pt,.038,aureus,12,8)


def build():
    rng=Random(8197)
    mosaic(rng)
    for vent in VENTS:
        fish(vent)
        a=vent+pi/6
        scallop(a)
        swag(a)
    for r,z,c,n in [(2.038,2.375,brass,256),(1.94,1.965,ivory,224),
                    (1.176,.488,brass,144),(.6,2.356,aureus,96)]:
        for i in range(n):
            b=tau*(i+.5)/n
            bead(xy(b,r,z),(.018,.018,.024),c if i%4 else pale,10,7)
    # Rich stepped bands repeat the color of the celestial pole.
    for r,z in [(.816,1.22),(1.12,.52),(.318,2.61),(.276,2.865)]:
        for j in (-1,1):
            tube([xy(t,r+.013*j*cos(48*t),z+.019*j*sin(48*t))
                  for t in [tau*i/400 for i in range(400)]],.008,aureus if j==1 else bronze,8,True)

"""Wiesbaden. The Russian church on the Neroberg above its vineyard, the spa town and the Rhine below."""
from math import atan2, cos, exp, hypot, log, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 15.5, 200., 4.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,440.)
sc['orbit_target'] = tuple(xyz(-2.,0.,target))

import backdrop as bd  # reads the camera above
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, foliage

wahl = Random(1855)
TAL = 13.5   # from the church terrace down to the streets

for name,tone,shade in (('Sandstein','ecdcb9','cdb488'), ('Sandstein hell','f6ead0','dcc9a2'), ('Sandstein rot','b9745a','8d5140'),
                        ('Sandstein grau','c9beaa','a0937e')):
    surface(name,tone,.72,texture=(shade,(1.9,2.1,2.4),.012))
city_bond(material('Sandstein'),True)
for name,tone,shade in (('Wiese','8aa053','5f7b3b'), ('Waldboden','5f6b3d','454f2f'), ('Rebenerde','ad8b60','7f633f'), ('Kies','dccdb0','bda984'),
                        ('Putz weiß','f7f1e4','ddd3c0'), ('Putz gelb','eed9a6','d2b478'), ('Pflaster','a89d92','857a70')):
    surface(name,tone,.82,texture=(shade,(1.6,1.7,1.8),.014))
surface('Blattgold','ffd052',.25,.74,('eea02f',(.5,.55,.7),.006))
surface('Kupferblech','83a797',.5,.25,('5d8375',(2.6,2.6,1.2),.01))
surface('Blei','8f979b',.5,.3,('6c7478',(2.4,2.4,1.2),.01))
surface('Bronzetür','5d4a37',.45,.4,('3a2d22',(3.,3.,2.),.012))
surface('Eisen','30353a',.45,.4)
surface('Holz','8a6b4a',.7,texture=('644a31',(4.,4.,.6),.012))
reben = [surface(f'Rebe {i}',tone,.8,texture=(shade,(5.2,5.6,6.1),.03)).name for i,(tone,shade) in
         enumerate((('7f9f3f','4d7030'),('6c9139','42642c'),('95ad49','5f7d34'),('5c8236','38582a')))]


class Riss(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Riss) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def weich(t, r=.06):
    """A ramp that starts at zero, with a bend of width r."""
    return t if t > 30*r else r*log(1+exp(t/r))


def stufe(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


# The edge of the hilltop, from the lower right around the church and back along the woods.
SCHRITT = .5


def spline(points, step):
    """An even walk along a smooth curve through the points: position and heading."""
    fine = []
    pts = [points[0]]+list(points)+[points[-1]]
    for a,b,c,e in zip(pts,pts[1:],pts[2:],pts[3:]):
        for i in range(40):
            t = i/40
            fine.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,e)))
    fine = np.array(fine+[points[-1]])
    run = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(fine,axis=0).T))))
    at = np.arange(0.,run[-1],step)
    x, d = np.interp(at,run,fine[:,0]), np.interp(at,run,fine[:,1])
    u, v = np.gradient(x), np.gradient(d)
    n = np.hypot(u,v)
    return x, d, u/n, v/n


KX, KD, KU, KV = spline([(5.4,-84.),(4.4,-66.),(3.3,-50.),(2.9,-37.),(3.5,-25.),(5.,-15.),(6.7,-7.),(7.2,-.5),(5.8,5.4),(1.8,9.),
                         (-3.8,10.6),(-9.4,8.8),(-13.4,4.2),(-16.8,-2.4),(-20.2,-9.6),(-22.4,-19.),(-23.,-34.),(-23.4,-52.),(-24.,-84.)],SCHRITT)
TEMPEL = -5.3, -25.2


def kante(x, d):
    """Distance outside the edge of the hilltop, and the station along it."""
    i = int(np.argmin((KX-x)**2+(KD-d)**2))
    a, b = x-KX[i], d-KD[i]
    return float(a*KV[i]-b*KU[i]), float(i*SCHRITT+a*KU[i]+b*KV[i])


def hang(t, s):
    """The point s metres outside the edge at station t."""
    f = min(len(KX)-1.001,max(0.,t/SCHRITT))
    i, g = int(f), f-int(f)
    x, d, u, v = (float(q[i]*(1-g)+q[i+1]*g) for q in (KX,KD,KU,KV))
    return x+v*s, d-u*s


def breite(x, d):
    """How far the slope reaches out: long and even below the vines, short in the woods."""
    return 18.+7.*stufe((x+1.)/7.)*stufe((12.-d)/12.)


def natur(x, d):
    """Height of the Neroberg above the church terrace, with the knoll of the temple."""
    q = kante(x,d)[0]/breite(x,d)
    r = hypot(x-TEMPEL[0],d-TEMPEL[1])
    # The foot dips a little below the streets of the town.
    return -TAL*(weich(q)-weich(q-1.))+.62*(1.-stufe((r-2.1)/3.4))-.14*stufe((q-.94)/.1)


# The pool lies on a terrace cut into the slope. Its axes run down the hill and along it.
BAD_T, BAD_S = 77., 7.6
BAD = hang(BAD_T,BAD_S)
DECK = natur(*BAD)+.05
BAD_TURN = atan2(BAD[1]-hang(BAD_T,0.)[1],BAD[0]-hang(BAD_T,0.)[0])


def bad(x, d):
    """Position on the axes of the pool."""
    c, s = cos(BAD_TURN), sin(BAD_TURN)
    return c*(x-BAD[0])+s*(d-BAD[1]), c*(d-BAD[1])-s*(x-BAD[0])


def berg(x, d):
    """The hill with the cut for the pool."""
    z = natur(x,d)
    if hypot(x-BAD[0],d-BAD[1]) < 7.5:
        u, v = bad(x,d)
        w = (1.-stufe((abs(u)-2.7)/.7))*(1.-stufe((abs(v)-4.3)/.7))
        z += (min(z,DECK-.3)-z)*w
    return z


T_REBEN = kante(4.,-70.)[1], kante(-2.,10.4)[1]
T_LOEWEN = kante(3.,-42.4)[1]   # the terrace with the two lions

group('09  •  Neroberg')
grid_mesh('Sunlit hillside',84,132,lambda i,j: xyz(-44.+i,-76.+.85*j,berg(-44.+i,-76.+.85*j)),'Wiese')


def streifen(name, t0, t1, s0, s1, lift, m, dt=.6, ds=.8, hoch=berg):
    """Ground that follows the edge of the hill between two offsets."""
    n, k = max(1,round((t1-t0)/dt)), max(1,round((s1-s0)/ds))
    def at(i, j):
        x, d = hang(t0+(t1-t0)*i/n,s1+(s0-s1)*j/k)
        return xyz(x,d,hoch(x,d)+lift)
    return grid_mesh(name,n,k,at,m)


streifen('Worked earth',*T_REBEN,.25,23.,.025,'Rebenerde')
streifen('Gravel',T_REBEN[0],kante(-1.,10.1)[1],-1.95,-.3,.06,'Kies')

group('10  •  Weinberg')
wege = [T_REBEN[0]+t for t in (22.,47.,66.)]
p, pfahl, lese = city_parts(), city_parts(), Random(1525)
rosen = []


def zeile(ringe):
    """One closed hedge of vines with a rose bush at its lower head."""
    if len(ringe) < 6:
        return
    for (q,m),(r,_) in zip(ringe,ringe[1:]):
        for a in range(4):
            p.face([q[a],q[a+1],r[a+1],r[a]],m)
    p.face(ringe[0][0],ringe[0][1])
    p.face(ringe[-1][0][::-1],ringe[-1][1])
    for (q,m) in ringe[4::8]:
        x, d, z = ((q[0][i]+q[4][i])/2 for i in range(3))
        pfahl.block(x,d,z+.27,.03,.03,.54,'Holz')
    x, d, z = ((ringe[0][0][0][i]+ringe[0][0][4][i])/2 for i in range(3))
    rosen.append((x,d-.24,z))


for k in range(35):
    s = .75+.64*k
    tone, lauf = lese.random()*9, []
    for i in range(int((T_REBEN[1]-T_REBEN[0])/.42)):
        t = T_REBEN[0]+.42*i
        x, d = hang(t,s)
        u, v = bad(x,d)
        if any(abs(t-w) < .6 for w in wege) or lese.random() < .003 or (-4.9 < u < 3.1 and abs(v) < 4.8) or (abs(t-T_LOEWEN) < 2.7 and s < 4.2):
            zeile(lauf)
            lauf = []
            continue
        z = berg(x,d)
        i_ = min(len(KU)-1,int(t/SCHRITT))
        u, v = float(KV[i_]), float(-KU[i_])
        h, w = lese.uniform(.36,.5), lese.uniform(.1,.17)
        o = lese.uniform(-.04,.04)
        m = reben[int((sin(.11*t+tone)+sin(.31*s+.2*t)+2.4)*.8+lese.uniform(-.4,.4))%4]
        lauf.append(([(x+a*u,d+a*v,z+b) for a,b in ((-.07,.0),(o-w,.55*h),(o,h),(o+w,.6*h),(.07,.0))],m))
    zeile(lauf)
p.draw('Reben',0,0,0)
pfahl.draw('Rebstöcke',0,0,0)


group('11  •  Russische Kirche')
KIRCHE = -2.2, 0., 0., radians(-22.), .9
gold = [[],[]]


def zwiebel(q, u, v, w, r, h, lobes, rows=20, fine=5):
    """A gilded onion with melon ribs, collected in one smooth mesh."""
    shape = ((0.,.8),(.06,.9),(.14,.98),(.22,1.),(.31,.965),(.4,.87),(.5,.7),(.6,.5),(.7,.315),(.8,.175),(.9,.09),(1.,.045))
    n, first = lobes*fine, len(gold[0])
    for j in range(rows+1):
        t = j/rows
        a = next(i for i in range(len(shape)-1) if shape[i+1][0] >= t)
        (t0,r0),(t1,r1) = shape[a], shape[a+1]
        radius = r*(r0+(r1-r0)*(t-t0)/(t1-t0))
        rib = .13*stufe(t/.12)*(1.-stufe((t-.62)/.3))
        for i in range(n):
            k = radius*(1+rib*(abs(cos(pi*i/fine))-.72))
            gold[0].append(xyz(*q.point(u+k*cos(tau*i/n),v+k*sin(tau*i/n),w+h*t)))
    gold[1].extend((first+j*n+i,first+j*n+(i+1)%n,first+(j+1)*n+(i+1)%n,first+(j+1)*n+i) for j in range(rows) for i in range(n))


def kreuz(q, u, v, w, h):
    """The gilded cross with three bars on its ball."""
    r = .028*h+.008
    lathe(q,u,v,[(w-.02*h,.05*h),(w+.05*h,.12*h),(w+.12*h,.12*h),(w+.19*h,.03*h)],'Blattgold',8)
    q.block(u,v,w+.58*h,2*r,2*r,.84*h,'Blattgold')
    for b,k in ((.84,.13),(.66,.25)):
        q.block(u,v,w+b*h,2*k*h,2*r,2*r,'Blattgold')
    q.tube((u-.14*h,v,w+.43*h),(u+.14*h,v,w+.35*h),r,'Blattgold',n=4)


def bogen(f, u, y, z, w, h, glas='smoke', rahmen=.055, m='Sandstein hell'):
    """A round-arched window between slender shafts."""
    arch(f,u,y-.012,z,w,h,w/2,glas,8)
    archivolt(f,u,y-.05,z+h-w/2,w/2,w/2,rahmen,.05,m,8)
    for s in (-1,1):
        f.block(u+s*(w/2+rahmen/2),y-.025,z+(h-w/2)/2,rahmen,.05,h-w/2,m)
        f.block(u+s*(w/2+rahmen/2),y-.035,z+h-w/2,rahmen*1.5,.07,.05,m)
    f.block(u,y-.04,z-.03,w+3*rahmen,.08,.06,m)


def fries(f, u0, u1, y, z, step=.22):
    """Small arches under a cornice."""
    n = max(1,round((u1-u0)/step))
    for i in range(n):
        arch(f,u0+(i+.5)*(u1-u0)/n,y-.008,z,.62*(u1-u0)/n,.2,.07,'Sandstein grau',4)


KIEL = ((1.,0.),(.985,.2),(.9,.41),(.73,.6),(.5,.74),(.28,.83),(.11,.92),(0.,1.05))


def kiel(half, w, h):
    """The outline of a kokoshnik gable, counterclockwise from the lower right."""
    right = [(half*a,w+h*b) for a,b in KIEL]
    return right+[(-u,z) for u,z in right[-2::-1]]


def laterne(q, u, v, w, r, h, fenster, saeule):
    """A round drum with arched windows between columns."""
    n = 2*fenster
    lathe(q,u,v,[(w,1.12*r),(w+.08*h,1.12*r),(w+.1*h,r),(w+.86*h,r)],'Sandstein',n,pi/n)
    for i in range(fenster):
        f = Riss(q,u,v,0.,i*tau/fenster)
        k = r*cos(pi/n)
        breit = 1.15*r*sin(pi/n)*2*.62
        bogen(f,0.,-k,w+.19*h,breit,.56*h,wahl.choice(('honey','curtain','honey','honey')) if saeule > .05 else 'smoke',.028 if r < 1 else .04)
        a = Riss(q,u,v,0.,(i+.5)*tau/fenster)
        a.vertical(0.,-1.02*r,w+.1*h,w+.8*h,saeule,'Sandstein hell',n=6)
        a.block(0.,-1.03*r,w+.81*h,2.6*saeule,2.6*saeule,.03*h,'Sandstein hell')
    lathe(q,u,v,[(w+.84*h,1.05*r),(w+.87*h,1.14*r),(w+.93*h,1.15*r),(w+.96*h,1.24*r),(w+h,1.24*r),(w+1.02*h,1.*r)],'Sandstein hell',n,pi/n)


def russische_kirche():
    p = city_parts()
    c = Riss(p,*KIRCHE)
    a, b, sockel, sims = 3.35, 2.48, .55, 4.55
    c.block(0,0,-.1,2*a+1.5,2*a+1.5,.36,'Sandstein grau')
    c.block(0,0,sockel/2,2*a+.24,2*a+.24,sockel,'Sandstein grau')
    c.block(0,0,(sockel+sims)/2,2*a-.1,2*a-.1,sims-sockel,'Sandstein')
    for i in (-1,1):
        for j in (-1,1):
            c.block(i*b,j*b,(sockel+sims)/2,1.78,1.78,sims-sockel,'Sandstein')
            c.block(i*b,j*b,sims+.42,1.5,1.5,.5,'Sandstein')
            frieze(c,i*b,j*b,[(sims+.6,1.56,1.56),(sims+.68,1.66,1.66),(sims+.74,1.62,1.62)],'Sandstein hell')
            laterne(c,i*b,j*b,sims+.7,.62,1.75,8,.045)
            zwiebel(c,i*b,j*b,sims+2.44,.86,1.5,12,14)
            kreuz(c,i*b,j*b,sims+3.9,.85)
    for k in range(4):
        f = Riss(c,0,0,0,k*pi/2)
        y = -a-.02
        for s in (-1,1):
            for e in (1.66,3.3):
                f.vertical(s*e,y,sockel,sims-.1,.075,'Sandstein hell',n=8)
            for o in (-.3,.3):
                bogen(f,s*b+o,y,1.5,.3,1.72)
            f.block(s*b,y-.03,1.02,1.5,.06,.07,'Sandstein hell')
            f.block(s*b,y-.03,3.72,1.5,.06,.07,'Sandstein hell')
            fries(f,s*b-.76,s*b+.76,y,3.98)
        # The arm of the Greek cross ends in a kokoshnik gable.
        front = -a-.34
        f.block(0,front/2-.7,(sockel+sims)/2,3.04,-front-1.4,sims-sockel,'Sandstein')
        f.block(0,front/2-.7,sockel/2,3.2,-front-1.26,sockel,'Sandstein grau')
        outline = kiel(1.5,sims+.1,1.42)
        polygon(f,outline,front,1.9,'Sandstein')
        aussen = kiel(1.72,sims+.1,1.62)
        for (g,h),(q,r) in zip(zip(aussen,aussen[1:]),zip(outline,outline[1:])):
            f.face([(g[0],front-.14,g[1]),(h[0],front-.14,h[1]),(r[0],front-.14,r[1]),(q[0],front-.14,q[1])][::-1],'Sandstein hell')
            f.face([(g[0],front-.14,g[1]),(g[0],-1.5,g[1]),(h[0],-1.5,h[1]),(h[0],front-.14,h[1])][::-1],'Kupferblech')
            f.face([(q[0],front-.14,q[1]),(r[0],front-.14,r[1]),(r[0],front,r[1]),(q[0],front,q[1])][::-1],'Sandstein hell')
        ring = [(.42*cos(i*tau/20),.42*sin(i*tau/20)) for i in range(20)]
        f.face([(u,front-.05,sims+.6+w) for u,w in ring],'Sandstein hell')
        f.face([(.8*u,front-.062,sims+.6+.8*w) for u,w in ring],'c79a3f')
        f.face([(.21*cos(i*tau/12),front-.072,sims+.43+(.21 if i < 7 else .1)*sin(i*tau/12)) for i in range(12)],'8f3f3a')
        f.face([(.085*cos(i*tau/10),front-.08,sims+.72+.1*sin(i*tau/10)) for i in range(10)],'e6bd93')
        for s in (-1,1):
            f.vertical(s*1.42,front-.01,sockel,sims-.1,.085,'Sandstein hell',n=8)
        for o in (-.52,0.,.52):
            bogen(f,o,front,3.,.32,1.02,'honey')
        fries(f,-1.3,1.3,front,sims-.4)
    frieze(c,0,0,[(sims-.14,2*a+.06,2*a+.06),(sims-.02,2*a+.22,2*a+.22),(sims+.1,2*a+.4,2*a+.4),(sims+.18,2*a+.34,2*a+.34)],'Sandstein hell')
    frieze(c,0,0,[(sims+.16,2*a+.1,2*a+.1),(sims+.95,3.6,3.6)],'Kupferblech')
    # The burial chapel on the north side.
    r, y = 1.62, -a-.34
    for z0,z1,o,m in ((0.,sockel,.1,'Sandstein grau'),(sockel,2.75,0.,'Sandstein'),(2.68,2.92,.14,'Sandstein hell')):
        plan = [((r+o)*cos(t),y+.2-1.15*(r+o)*sin(t)*1.05) for t in (0.,pi/4,pi/2,3*pi/4,pi)]
        rings(c,[[(u,v,z) for u,v in plan[::-1]] for z in (z0,z1)],m)
    plan = [((r+.1)*cos(t),y+.2-1.2*(r+.1)*sin(t)) for t in (0.,pi/4,pi/2,3*pi/4,pi)]
    rings(c,[[(u*k,(v-y-.2)*k+y+.2,z) for u,v in plan[::-1]] for z,k in ((2.9,1.),(3.2,.86),(3.5,.56),(3.66,.2))],'Kupferblech')
    ecken = [(r*cos(t),y+.2-1.2075*r*sin(t)) for t in (0.,pi/4,pi/2,3*pi/4,pi)]
    for (u,v),(e,g) in zip(ecken,ecken[1:]):
        f = Riss(c,(u+e)/2,(v+g)/2,0.,atan2(v-g,u-e))
        bogen(f,0.,0.,1.05,.4,1.3,'honey')
        f.vertical(-hypot(u-e,v-g)/2,-.01,sockel,2.7,.06,'Sandstein hell',n=8)
        fries(f,-.5,.5,0.,2.46)
    # The west portal and its red steps.
    f = Riss(c,0,0,0,pi/2)
    y = -a-.34
    f.block(0,y-.5,sockel/2,3.3,1.,sockel,'Sandstein rot')
    for i in range(1,10):
        w = sockel*(10-i)/10
        f.block(0,y-1.-.17*(i-.5),w/2,3.3,.17,w,'Sandstein rot')
    for s in (-1,1):
        for v,l,h in ((.52,1.04,.86),(1.44,.8,.66),(2.2,.72,.4)):
            f.block(s*1.79,y-v,h/2,.26,l,h,'Sandstein')
            f.block(s*1.79,y-v,h+.03,.34,l+.06,.06,'Sandstein hell')
        lathe(f,s*1.79,y-2.2,[(.46,.09),(.5,.1),(.54,.035),(1.04,.028)],'Eisen',8)
        lathe(f,s*1.79,y-2.2,[(1.03,.04),(1.08,.085),(1.18,.085),(1.23,.03)],'opal',8)
    f.block(0,y-.3,1.5,2.3,.6,1.9,'Sandstein')
    polygon(f,kiel(1.24,2.42,.98),y-.6,.6,'Sandstein')
    aussen = kiel(1.38,2.42,1.12)
    for g,h in zip(aussen,aussen[1:]):
        f.face([(g[0],y-.72,g[1]),(g[0],y,g[1]),(h[0],y,h[1]),(h[0],y-.72,h[1])][::-1],'Kupferblech')
    polygon(f,aussen,y-.7,.08,'Sandstein hell')
    arch(f,0,y-.712,sockel,1.1,2.,.55,'Bronzetür',12)
    for o,m in ((0.,'Sandstein hell'),(.15,'Sandstein'),(.3,'Sandstein hell')):
        archivolt(f,0,y-.86+.1*o,sockel+1.45,.55+o,.55+o,.14,.16,m,14)
    for s in (-1,1):
        for o in (.68,.98):
            f.vertical(s*o,y-.8,sockel,sockel+1.36,.075,'Sandstein hell',n=8)
            f.block(s*o,y-.8,sockel+1.41,.2,.2,.1,'Sandstein hell')
            f.block(s*o,y-.8,sockel+.05,.2,.2,.1,'Sandstein hell')
    # The great drum and its dome.
    lathe(c,0,0,[(sims+.1,2.3),(sims+1.1,2.05),(sims+1.2,2.05)],'Sandstein',8,pi/8)
    laterne(c,0,0,sims+1.15,1.56,2.6,12,.075)
    zwiebel(c,0,0,sims+3.72,2.02,2.95,20,24)
    kreuz(c,0,0,sims+6.6,1.35)
    p.draw('Russische Kirche',0,0,0)
    mesh('Goldkuppeln',gold[0],gold[1],'Blattgold',True)


russische_kirche()


group('12  •  Wahrzeichen der Stadt')
# Built in tenths of a real metre with the front towards -v. The town scales them down with distance.


def spitz(f, u, y, z, w, h, m='cool'):
    """A pointed window."""
    f.face([(u+a*w,y,z+b*h) for a,b in ((-.5,0.),(.5,0.),(.5,.68),(.3,.88),(0.,1.),(-.3,.88),(-.5,.68))],m)


def rund(f, us, y, z, w, h, m='honey', rand=.03, trim='joinery'):
    """A row of round-arched windows with a raised surround."""
    for u in us:
        if rand:
            arch(f,u,y-.01,z-rand,w+2*rand,h+2*rand,w/2+rand,trim,6)
        arch(f,u,y-.02,z,w,h,w/2,m,6)


def reihe(n, breit):
    return [((i+.5)/n-.5)*breit for i in range(n)]


def seiten(b, w, l, mitte=0.):
    """The four walls of a box: a frame for each, its width and its distance."""
    return [(Riss(b,0.,mitte,0.,k*pi/2),(w,l)[k%2],-(l,w)[k%2]/2) for k in range(4)]


def nadelturm(b, x, y, w, schaft, spitze, m='redbrick', trim='c98468', helm='a5503f'):
    """One of the five towers of the Marktkirche: buttressed shaft, gablets, pinnacles and a needle."""
    t = Riss(b,x,y)
    t.block(0,0,schaft/2,w,w,schaft,m)
    for i in (-1,1):
        for j in (-1,1):
            t.block(i*w*.5,j*w*.5,schaft*.48,w*.24,w*.24,schaft*.96,m)
            t.block(i*w*.44,j*w*.44,schaft+.12*w,w*.2,w*.2,.5*w,trim)
            lathe(t,i*w*.44,j*w*.44,[(schaft+.36*w,.15*w),(schaft+1.15*w,.012)],helm,4,pi/4)
    for z in (.3,.62,.97):
        t.block(0,0,z*schaft,1.16*w,1.16*w,.05*w+.02,trim)
    for f,_,o in seiten(t,w,w):
        for u in (-.17*w,.17*w):
            spitz(f,u,o-.012,.66*schaft,.2*w,.27*schaft)
        spitz(f,0.,o-.012,.36*schaft,.24*w,.2*schaft)
        polygon(f,[(-.42*w,schaft),(.42*w,schaft),(0.,schaft+.72*w)],o-.02,.12*w,m)
        spitz(f,0.,o-.03,schaft+.05*w,.16*w,.4*w)
    lathe(t,0,0,[(schaft,.5*w),(schaft+.3*w,.47*w),(spitze-.05,.02),(spitze,.02)],helm,8,pi/8)
    for z in (.3,.55,.78):
        r = .47*w*(1-z)+.03
        lathe(t,0,0,[(schaft+.3*w+z*(spitze-schaft-.3*w)-.03,r),(schaft+.3*w+z*(spitze-schaft-.3*w)+.03,r)],trim,8,pi/8)


def marktkirche():
    """Bright brick from the plinth to the needles: a tall hall between the main tower and the two of the choir."""
    b = city_parts()
    b.block(0,3.6,1.35,2.5,6.,2.7,'redbrick')
    b.block(0,3.6,.14,2.8,6.3,.28,'stone')
    rings(b,[[(-1.36,.5,2.7),(1.36,.5,2.7),(1.36,6.7,2.7),(-1.36,6.7,2.7)],[(-.02,.7,4.25),(.02,.7,4.25),(.02,6.4,4.25),(-.02,6.4,4.25)]],'slate')
    for f,l,o in seiten(b,2.5,6.,3.6)[1::2]:
        for u in reihe(6,l-.3):
            spitz(f,u,o-.012,.75,.44,1.5,'smoke')
            spitz(f,u,o-.02,.8,.17,1.36,'honey')
            polygon(f,[(u-.36,2.62),(u+.36,2.62),(u,3.2)],o-.05,.1,'redbrick')
            f.block(u-.47,o-.1,1.35,.13,.26,2.7,'c98468')
            lathe(f,u-.47,o-.1,[(2.7,.11),(3.36,.01)],'a5503f',4,pi/4)
        f.block(0,o-.03,2.62,l,.08,.1,'c98468')
    lathe(b,0,6.6,[(0,1.05),(2.5,1.05)],'redbrick',8,pi/8)
    lathe(b,0,6.6,[(2.5,1.14),(3.6,.05)],'slate',8,pi/8)
    nadelturm(b,0,.1,1.24,5.6,9.8)
    for s in (-1,1):
        nadelturm(b,s*1.42,.35,.58,3.3,5.8)
        nadelturm(b,s*1.42,6.1,.72,4.4,7.3)
    f = Riss(b,0,-.52)
    spitz(f,0,-.1,.0,.62,1.5,'reveal')
    polygon(f,[(-.55,1.2),(.55,1.2),(0,2.1)],-.09,.12,'c98468')
    return b


def saeulenreihe(b, x0, x1, y, z, h, step, r=.055, m='joinery'):
    n = max(1,round((x1-x0)/step))
    for i in range(n+1):
        b.vertical(x0+(x1-x0)*i/n,y,z,z+h,r,m,.86*r,6)


def walmdach(b, x, y, w, l, z, h, m='slate', knick=.5):
    """A hipped roof with a steep lower and a flat upper slope."""
    k = min(w,l)
    frieze(b,x,y,[(z,w,l),(z+.62*h,w-knick*k,l-knick*k),(z+h,w-.92*k,l-.92*k)],m)


def kurhaus():
    """Two long wings beside the columned porch, with the dome of the foyer behind it."""
    b = city_parts()
    for s in (-1,1):
        x = s*3.75
        b.block(x,2.7,.8,4.2,5.4,1.6,'cream')
        b.block(x,2.7,1.62,4.4,5.6,.12,'joinery')
        walmdach(b,x,2.7,4.2,5.4,1.68,1.25)
        for f,l,o in seiten(Riss(b,x,2.7),4.2,5.4):
            rund(f,reihe(6 if l > 5 else 5,l-.3),o,.36,.4,.92)
            f.block(0,o-.03,.2,l,.08,.1,'joinery')
        b.block(s*5.6,-.06,.92,.62,.3,1.84,'joinery')
    b.block(0,2.6,1.,3.4,5.6,2.,'cream')
    b.block(0,2.6,2.02,3.6,5.8,.12,'joinery')
    saeulenreihe(b,-1.4,1.4,-.72,.2,1.3,.56,.095)
    b.block(0,-.42,.1,3.5,1.1,.2,'joinery')
    b.block(0,-.42,1.6,3.4,.95,.22,'joinery')
    polygon(b,[(-1.76,1.72),(1.76,1.72),(0,2.42)],-.92,1.1,'joinery')
    b.face([(-1.3,-.93,1.78),(1.3,-.93,1.78),(0,-.93,2.3)],'cream')
    rund(b,(-.84,-.28,.28,.84),-.2,.22,.34,1.1,rand=0)
    lathe(b,0,2.3,[(2.05,1.5),(2.5,1.5),(2.54,1.6),(2.62,1.58)],'cream',20)
    lathe(b,0,2.3,[(2.62,1.52),(2.95,1.42),(3.3,1.12),(3.55,.68),(3.66,.3)],'copper',20)
    lathe(b,0,2.3,[(3.6,.26),(3.86,.24),(3.9,.3),(4.1,.04)],'joinery',8)
    lathe(b,3.75,5.4,[(0,1.3),(1.3,1.3)],'cool',12)
    lathe(b,3.75,5.4,[(1.3,1.4),(1.4,1.36),(1.8,.1)],'copper',12)
    return b


def kolonnade(l):
    """The long open hall beside the Bowling Green."""
    b = city_parts()
    b.block(0,.3,.05,l,1.1,.1,'stone')
    b.block(0,.72,.42,l,.16,.7,'cream')
    saeulenreihe(b,-l/2+.1,l/2-.1,-.14,.1,.62,.3,.045)
    b.block(0,.3,.79,l+.1,1.16,.14,'joinery')
    b.block(0,.3,.92,l-.2,.8,.14,'zinc')
    for s in (-1,1):
        b.block(s*(l/2-.35),.2,.55,.9,1.3,1.1,'joinery')
        polygon(b,[(s*(l/2-.35)-.5,1.1),(s*(l/2-.35)+.5,1.1),(s*(l/2-.35),1.4)],-.5,1.4,'joinery')
    return b


def schale(b, x, y, k=1.):
    """A fountain in three basins with its jet."""
    lathe(b,x,y,[(0,1.*k),(.1*k,1.05*k),(.12*k,.95*k),(.08*k,.94*k)],'stone',16,caps=False)
    b.face([(x+.94*k*cos(i*tau/16),y+.94*k*sin(i*tau/16),.08*k) for i in range(16)],'9fc4d2')
    for z,r in ((.45,.5),(.75,.28)):
        b.vertical(x,y,0,z*k,.06*k,'stone',n=6)
        lathe(b,x,y,[((z-.08)*k,.1*k),(z*k,r*k),((z+.03)*k,r*k),((z+.01)*k,.05*k)],'stone',12)
        lathe(b,x,y,[((z-.3)*k,1.12*r*k),(z*k,.98*r*k)],'dbe9ec',12,caps=False)
    lathe(b,x,y,[(.75*k,.05*k),(1.2*k,.09*k),(1.5*k,.02*k)],'e8f2f2',6)


def theater():
    """The State Theatre: a tall stage house among baroque pavilions."""
    b = city_parts()
    b.block(0,0,.85,4.6,6.4,1.7,'cream')
    b.block(0,0,1.74,4.8,6.6,.12,'joinery')
    walmdach(b,0,-1.6,4.4,3.,1.8,.9)
    b.block(0,1.,1.7,3.2,2.8,3.4,'cream')
    b.block(0,1.,3.42,3.4,3.,.12,'joinery')
    walmdach(b,0,1.,3.3,2.9,3.48,1.1,'copper',.4)
    for f,l,o in seiten(b,4.6,6.4):
        rund(f,reihe(9 if l > 5 else 7,l-.3),o,.28,.28,.52,'smoke')
        rund(f,reihe(9 if l > 5 else 7,l-.3),o,1.,.24,.5)
    for i in (-1,1):
        for j in (-1,1):
            b.block(i*1.95,j*2.85,1.1,1.1,1.1,2.2,'joinery')
            lathe(b,i*1.95,j*2.85,[(2.2,.62),(2.5,.56),(2.75,.34),(2.9,.12),(3.2,.02)],'copper',8,pi/8)
    saeulenreihe(b,-1.3,1.3,-3.75,.2,1.2,.52,.085)
    b.block(0,-3.5,1.5,3.,1.,.2,'joinery')
    polygon(b,[(-1.5,1.6),(1.5,1.6),(0,2.2)],-4.,1.1,'joinery')
    b.block(0,-3.6,2.4,.7,.3,.5,'bronze')
    return b


def hauptbahnhof():
    """Red sandstone and green roofs, the clock tower at the side and five sheds behind."""
    b, stein, dach = city_parts(), 'b06a54', '6f9484'
    b.block(0,.9,.7,8.6,1.8,1.4,stein)
    b.block(0,.9,1.42,8.8,2.,.1,'d9b79b')
    walmdach(b,0,.9,8.6,1.9,1.46,.7,dach)
    b.block(.6,.7,1.05,2.6,2.3,2.1,stein)
    polygon(b,[(-.8,2.1),(2.,2.1),(1.7,2.5),(.6,2.95),(-.5,2.5)],-.5,2.2,stein)
    rund(b,(.6,),-.52,.4,1.5,1.75,'honey',.09,'d9b79b')
    lathe(b,-2.7,.9,[(1.5,1.),(2.,1.),(2.3,.86),(2.7,.45),(2.9,.12),(3.2,.02)],dach,12)
    rund(b,[u for u in reihe(12,8.2) if abs(u-.6) > 1.4],0,.3,.36,.8,'honey',.04,'d9b79b')
    t = Riss(b,-4.1,.5)
    t.block(0,0,1.8,1.1,1.1,3.6,stein)
    for z in (1.45,2.6,3.55):
        t.block(0,0,z,1.24,1.24,.1,'d9b79b')
    for f,_,o in seiten(t,1.1,1.1):
        f.face([(.36*cos(i*tau/14),o-.02,3.08+.36*sin(i*tau/14)) for i in range(14)],'joinery')
        f.block(.02,o-.03,3.17,.03,.01,.22,'iron')
        f.block(.08,o-.03,3.08,.18,.01,.03,'iron')
        rund(f,(-.24,.24),o,1.7,.2,.7,'smoke',.03,'d9b79b')
    frieze(t,0,0,[(3.6,1.3,1.3),(3.8,1.1,1.1),(4.1,.95,.95),(4.3,.5,.5),(4.42,.42,.42),(4.7,.4,.4),(4.76,.52,.52),(5.05,.05,.05)],dach)
    for i in range(5):
        x, r = -3.+1.6*i, .78
        bogen_ = [(x+r*cos(pi*j/8),.62+.62*sin(pi*j/8)) for j in range(9)]
        for (u,z),(e,w) in zip(bogen_,bogen_[1:]):
            b.face([(u,2.,z),(u,11.,z),(e,11.,w),(e,2.,w)],'9aa7aa' if 0 < u-x+.3 < .9 else '7f8c90')
        b.block(x+r+.02,6.5,.31,.05,9.,.62,'iron')
    return b


def basilika():
    """St Boniface: two openwork spires above the Luisenplatz."""
    b, stein = city_parts(), 'c79f7f'
    b.block(0,3.4,1.1,3.,5.6,2.2,stein)
    rings(b,[[(-1.6,.6,2.2),(1.6,.6,2.2),(1.6,6.3,2.2),(-1.6,6.3,2.2)],[(-.02,.8,3.4),(.02,.8,3.4),(.02,6.1,3.4),(-.02,6.1,3.4)]],'8d5a48')
    for f,l,o in seiten(b,3.,5.6,3.4)[1::2]:
        for u in reihe(6,l-.3):
            spitz(f,u,o-.012,.5,.3,1.3)
    b.block(0,.35,1.3,1.5,.6,2.6,stein)
    polygon(b,[(-.8,2.6),(.8,2.6),(0,3.5)],.05,.6,stein)
    spitz(b,0,.03,.0,.5,1.1,'reveal')
    b.face([(.36*cos(i*tau/14),.03,1.95+.36*sin(i*tau/14)) for i in range(14)],'smoke')
    for s in (-1,1):
        nadelturm(b,s*1.18,.5,.92,3.7,6.8,stein,'dcc0a2','b98f72')
    return b


def ringkirche():
    """Two blunt Romanesque towers and the broad tent over the crossing."""
    b, stein = city_parts(), 'd6bd96'
    b.block(0,3.,.95,3.6,4.6,1.9,stein)
    walmdach(b,0,3.,3.8,4.8,1.9,1.1,'8d5a48',.4)
    lathe(b,0,3.,[(1.9,1.6),(2.9,1.55)],stein,8,pi/8)
    lathe(b,0,3.,[(2.9,1.7),(4.7,.05)],'7f5142',8,pi/8)
    for s in (-1,1):
        t = Riss(b,s*1.35,.3)
        t.block(0,0,2.3,1.,1.,4.6,stein)
        for f,_,o in seiten(t,1.,1.):
            rund(f,(-.2,.2),o,3.5,.2,.7,'smoke',0)
            rund(f,(0.,),o,2.2,.24,.7,'smoke',0)
            polygon(f,[(-.5,4.6),(.5,4.6),(0,5.2)],o-.01,.1,stein)
        lathe(t,0,0,[(4.6,.62),(6.5,.02)],'7f5142',8,pi/8)
    rund(b,(-.36,0.,.36),.68,.1,.28,.8,'reveal',0)
    return b


def bergkirche():
    """The brick church of the hill quarter, with one tall spire over the crossing."""
    b, m = city_parts(), 'a9563f'
    for turn in (0.,pi/2):
        q = Riss(b,0,0,0,turn)
        q.block(0,0,.95,1.7,5.2,1.9,m)
        rings(q,[[(-.95,-2.7,1.9),(.95,-2.7,1.9),(.95,2.7,1.9),(-.95,2.7,1.9)],[(-.01,-2.6,3.),(.01,-2.6,3.),(.01,2.6,3.),(-.01,2.6,3.)]],'slate')
        for s in (0.,pi):
            f = Riss(q,0,0,0,s)
            polygon(f,[(-.85,1.9),(.85,1.9),(0,2.95)],-2.62,.1,m)
            for u in (-.42,0.,.42):
                spitz(f,u,-2.64,.6,.24,1.3 if u else 1.6)
    nadelturm(b,0,0,1.25,3.7,7.6,m,'cfa184','4a5361')
    return b


def schloss_biebrich():
    """The Rhine front of Biebrich Palace: a rotunda between two galleries and their end pavilions."""
    b = city_parts()
    b.block(0,0,.5,12.4,.9,1.,'cream')
    b.block(0,0,1.04,12.5,1.,.1,'c98a76')
    walmdach(b,0,0,12.4,.95,1.08,.4,'slate')
    lathe(b,0,0,[(0,1.3),(1.65,1.3),(1.7,1.4),(1.8,1.38)],'cream',18)
    lathe(b,0,0,[(1.8,1.3),(2.2,1.1),(2.5,.6),(2.6,.1)],'slate',18)
    for s in (-1,1):
        b.block(s*6.2,.3,.8,2.2,2.2,1.6,'cream')
        walmdach(b,s*6.2,.3,2.3,2.3,1.6,.9,'slate')
        b.block(s*7.,3.4,.65,1.2,4.6,1.3,'cream')
        walmdach(b,s*7.,3.4,1.3,4.7,1.3,.6,'slate')
    for f,l,o in seiten(b,12.4,.9)[::2]:
        for u in reihe(20,12.):
            f.block(u+.3,o-.02,.52,.08,.05,.94,'c98a76')
        rund(f,reihe(20,12.),o,.12,.26,.62,'smoke',0)
    for s in (-1,1):
        for f,l,o in seiten(Riss(b,s*6.2,.3),2.2,2.2):
            rund(f,(-.68,0.,.68),o,.16,.28,.62,'smoke',0)
            rund(f,(-.68,0.,.68),o,1.,.24,.42,'honey' if s < 0 else 'smoke',0)
            f.block(0,o-.02,.88,2.24,.06,.07,'c98a76')
    for i in range(0,18,2):
        f = Riss(b,0,0,0,i*tau/18)
        rund(f,(0.,),-1.3*cos(pi/18),.14,.26,.9,'smoke',0)
        rund(f,(0.,),-1.3*cos(pi/18),1.2,.2,.32,'honey',0)
    return b


def mainzer_dom():
    """The red cathedral of Mainz from the north: the tall western group on the right, the lower eastern one on the left."""
    b, m, hell_, dach = city_parts(), 'ad5c48', 'cf9478', '566470'
    b.block(-.3,0,.55,6.6,2.5,1.1,m)
    frieze(b,-.3,0,[(1.1,6.7,2.6),(1.45,6.7,1.25)],dach)
    b.block(-.3,0,1.3,6.6,1.15,1.5,m)
    rings(b,[[(-3.65,-.66,2.05),(3.05,-.66,2.05),(3.05,.66,2.05),(-3.65,.66,2.05)],[(-3.5,-.01,2.75),(3.,-.01,2.75),(3.,.01,2.75),(-3.5,.01,2.75)]],dach)
    rund(b,[-3.1+.52*i for i in range(9)],-1.25,.3,.2,.55,'smoke',.04,hell_)
    rund(b,[-3.1+.52*i for i in range(9)],-.575,1.5,.17,.4,'honey',.03,hell_)
    # The western transept with its gable.
    b.block(2.4,0,1.15,1.6,3.5,2.3,m)
    rings(b,[[(1.5,-1.85,2.3),(3.3,-1.85,2.3),(3.3,1.85,2.3),(1.5,1.85,2.3)],[(2.38,-1.8,3.2),(2.42,-1.8,3.2),(2.42,1.8,3.2),(2.38,1.8,3.2)]],dach)
    polygon(b,[(1.55,2.3),(3.25,2.3),(2.4,3.2)],-1.88,.1,m)
    rund(b,(2.05,2.75),-1.76,.7,.28,1.1,'smoke',.05,hell_)
    b.face([(2.4+.22*cos(i*tau/12),-1.9,2.6+.22*sin(i*tau/12)) for i in range(12)],'smoke')
    def achteck(x, y, r, z0, z1, helm, reihen, n=8):
        """A tower in storeys of small arches under a stepped helm."""
        lathe(b,x,y,[(z0,r),(z1,r)],m,n,pi/n)
        for z,h in reihen:
            lathe(b,x,y,[(z-.12,1.05*r),(z-.06,1.05*r)],hell_,n,pi/n)
            for i in range(n):
                f = Riss(b,x,y,0.,i*tau/n)
                w = 2*r*sin(pi/n)
                rund(f,(-.24*w,.24*w),-r*cos(pi/n),z,.26*w,h,'smoke',0)
        lathe(b,x,y,[(z1,1.12*r),(z1+.08,1.12*r)],hell_,n,pi/n)
        lathe(b,x,y,[(z1+.08,1.06*r)]+[(z,k*r) for z,k in helm],'6d4c46',n,pi/n)
    achteck(2.4,0.,1.,2.4,4.6,((5.,.8),(5.05,.62),(5.6,.6),(5.7,.7),(6.1,.42),(6.2,.3),(6.6,.28),(7.6,.02)),((2.9,.5),(3.75,.55)))
    achteck(-3.3,0.,.82,1.9,3.5,((4.,.7),(4.9,.02)),((2.6,.5),))
    for x,y,r,z,top in ((3.35,-1.15,.36,4.3,5.5),(3.35,1.15,.36,4.3,5.5),(-3.75,-1.1,.38,3.3,4.4),(-3.75,1.1,.38,3.3,4.4)):
        achteck(x,y,r,0.,z,((top,.03),),((z-1.3,.32),(z-.65,.36)),8)
    lathe(b,-3.95,0,[(0,.85),(1.6,.85),(1.64,.95),(2.2,.1)],m,12)
    return b


group('13  •  Stadt')
lens = bd.Lens()


def ausserhalb(x, d):
    """The streets begin where the slope runs out and end before the Rhine."""
    return kante(x,d)[0] > breite(x,d)+1.2 and d < 84.+6.*stufe((2.-x)/8.)


town = bd.City('Stadt',806,near=30.,far=94.,top=.452,level=-TAL,turn=.33,shrink=.38,cell=(9.4,8.),storey=.58,pitch=.43,
               haze=(.02,.32),paint=72.,start=16.)


def wahrzeichen(teile, name, u, top, turn, k=1., **mehr):
    """A landmark at its place in the frame, drawn a little smaller with distance."""
    x, d = town.spot(u,top)
    town.put(teile,x,d,turn,name=name,scale=k*town.size(d)**.6,**mehr)
    return x, d


def flaeche(b, x, d, w, l, turn, m, lift=.05, n=4):
    """A lawn or a square, draped on the ground of the town."""
    c, s = cos(turn), sin(turn)
    at = lambda i,j: (x+c*(i/n-.5)*w-s*(j/n-.5)*l, d+s*(i/n-.5)*w+c*(j/n-.5)*l)
    for i in range(n):
        for j in range(n):
            b.face([(p,q,town.ground(p,q)+lift) for p,q in (at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1))],m)


wahrzeichen(marktkirche(),'Marktkirche',6.45,.512,radians(66.),1.,haze=.14,flood=.24)
wahrzeichen(bergkirche(),'Bergkirche',10.7,.558,radians(20.),.8,haze=.1,flood=.2)
bx, bz = wahrzeichen(hauptbahnhof(),'Hauptbahnhof',10.7,.4865,radians(-10.),1.12,haze=.1,flood=.3)
wahrzeichen(basilika(),'St. Bonifatius',13.4,.49,radians(-20.),.95,haze=.1,flood=.28)
wahrzeichen(ringkirche(),'Ringkirche',19.4,.494,radians(-62.),.95,haze=.1,flood=.25)
kx, kd = town.spot(-16.4,.508)
kt = radians(52.)
K = lambda u, v: (kx+cos(kt)*u-sin(kt)*v, kd+sin(kt)*u+cos(kt)*v)
kk = .95*town.size(kd)**.6
town.put(kurhaus(),kx,kd,kt,name='Kurhaus',haze=.05,flood=.35,scale=kk)
for s in (-1,1):
    town.put(kolonnade(9.6),*K(s*4.6*kk,-6.6*kk),kt+(pi/2 if s < 0 else -pi/2),name='Kolonnade',haze=.05,flood=.3,scale=kk)
town.put(theater(),*K(8.8*kk,-6.4*kk),kt+pi,name='Staatstheater',haze=.07,flood=.35,scale=kk)


def rasen(name, x, d, w, l, turn, haze):
    """A lawn in the town. Beyond 72 m the town is painted, and the lawn with it."""
    b = city_parts()
    flaeche(b,x,d,w,l,turn,'Wiese')
    bd.put(b,name,0.,0.,0.,haze=haze,paint=d > 72.)


# The gardens in front of the station keep its red front and the clock tower in view.
rasen('Reisinger-Anlagen',bx-.5,bz-3.2,6.6,4.2,radians(-10.),.12)
town.reserve(bx-.5,bz-3.4,7.4,4.6,radians(-10.))
rasen('Bowling Green • Rasen',*K(0.,-6.8*kk),7.*kk,10.6*kk,kt,.06)
town.reserve(*K(0.,-6.8*kk),8.4*kk,11.6*kk,kt)
for v in (-4.2,-9.4):
    b = city_parts()
    schale(b,0,0,1.1)
    town.put(b,*K(0.,v*kk),0.,name='Bowling Green',haze=.05,scale=kk)
# The palace of Biebrich turns its garden to the town and its front to the river.
sx, sz = town.spot(16.25,.462)
town.put(schloss_biebrich(),sx,sz,.1,name='Schloss Biebrich',haze=.1,flood=.45,scale=.5,sink=-.42)
rasen('Schlosspark Biebrich',sx+.7,sz-5.6,5.4,8.6,.1,.16)
town.reserve(sx+.6,sz-6.2,7.6,11.,.1)

town.avenue([(-15.5,48.),(-11.6,58.),(-6.5,70.),(-1.5,86.)],1.9)
town.avenue([(28.,34.),(17.,45.),(8.,52.5),(-2.,57.)],1.5)
town.avenue([town.spot(u,top) for u,top in ((17.4,.64),(15.2,.59),(13.4,.545),(12.2,.515))],1.5)


def viertel(x, d):
    """What stands where: villas below the hill, the spa gardens, blocks of 1900 and the Rhine suburbs."""
    r = town.rng.random()
    if x < -14.-.35*(d-60) and d > 56:
        return 'park' if r < .72 else 'villas'
    if d < 43 or (x < -12 and d < 58):
        return 'villas' if r < .62 else 'park'
    if d > 80:
        return 'field' if r < .55 else 'villas'
    if d > 74:
        return 'quarter' if r < .4 else 'villas' if r < .7 else 'industry' if r < .8 else 'park'
    return 'quarter' if r < .84 else 'park' if r < .93 else 'square'


town.fill(viertel,walls=('f0ddb8','e6c79c','efe6d4','d9b08a','e3cfae','c98f6d','dcd5c6'),trees=('4b6a3c','5d7c43','3d5d38','74894a'),
          roofs=('4f5764','5d6470','a9553d','8f4636','6a5a55'),roof=('mansard','gable','hip'),lamps=0,where=ausserhalb,apron=.5,
          lit=.34,leafy=1.5)
town.stats()

group('14  •  Rhein und Mainz')
HORIZONT = .431
rhein = bd.water('Rhein',near=80.,far=140.,level=town.base(80.)-.6,top=HORIZONT,haze=(.06,.24),glitter=2.5,left=-8.)
bd.plain('Main-Taunus-Land',31,near=88.,far=140.,paint=60.,level=town.base(88.)-.1,top=HORIZONT,haze=(.14,.34),shrink=.3,villages=.09,woods=.12,
         where=lambda x,d: x < -5.5)


def ueber_wasser(name, seed, near, far, kinds, where, lift=.1, storey=.2, **mehr):
    """Land that lies on the river: islands and the far bank."""
    land = bd.City(name,seed,near=near,far=far,level=rhein.base(near)+lift,top=HORIZONT,turn=.4,shrink=.7,cell=(3.6,3.),
                   storey=storey,pitch=.17,street=.16,haze=(.16,.3),paint=0.)
    land.base = lambda d: rhein.base(min(d,140.))+lift
    land.fill(kinds,where=where,lamps=0,**mehr)
    return land


oval = lambda x0,d0,w,l: lambda x,d: ((x-x0)/w)**2+((d-d0)/l)**2 < 1
ueber_wasser('Rettbergsaue',5,100.,118.,('copse',),oval(21.,109.,9.5,2.6),storey=.12,leafy=1.6)
ueber_wasser('Petersaue',6,112.,128.,('copse',),oval(8.4,117.,3.6,2.4),storey=.11,leafy=1.6)
ueber_wasser('Mainz',7,128.,142.,('quarter','old','quarter'),lambda x,d: d > 132.-.1*(x-8.) and x > -6.,parks=.12,
             walls=('f0dcb8','e8c9a0','efe4d0'),roofs=('9c5442','7d5148','5f6068'),lit=.4)
for teile,name,u,turn,k,flood in ((mainzer_dom(),'Mainzer Dom',7.75,-.12,.41,.45),(bd.domed(3.4,2.4,wall='sandstone',wings=1.2),'Christuskirche',11.5,.2,.55,.3),
                                  (bd.tower(2.4,.6,wall='sandstone',head='dome'),'St. Stephan',10.3,.3,.85,.3)):
    x, d = rhein.spot(u,.4345)
    bd.put(teile,name,x,d,rhein.base(d)+.1,turn,haze=.13,flood=flood,paint=True,scale=k)
x, d = rhein.spot(4.9,.4405)
bd.put(bd.bridge(4.6,.62,'stone',width=.3,stone='8d9aa3',spans=5),'Theodor-Heuss-Brücke',x,d,rhein.base(d),-.12,haze=.14,flood=.3,paint=True)
for art,laenge,u,top,turn in (('cargo',2.8,5.4,.4475,.08),('container',3.,12.4,.4465,pi+.1),('cruise',2.4,19.4,.4475,.05)):
    rhein.put(bd.ship(laenge,art),*rhein.spot(u,top),turn,haze=.1)

group('15  •  Horizont')
bd.air(day='9db9dd',evening='b9a3c0')
bd.hills('Odenwald • Höhen',[(-31,1.5),(-26.5,1.95),(-23.,1.75),(-20.,2.15),(-17.,2.05),(-14.6,2.4),(-12.2,2.25),(-10.6,2.5),(-7.4,2.2),(-5.,1.95),(-2.6,1.6),
                             (.4,1.35),(3.,1.05),(6.,.7),(9.,.35),(12.,.05),(31.,0.)],d=222.,foot=HORIZONT-.001,haze=.66,detail=.7,seed=31)
bd.hills('Pfälzer Wald',[(-31,0.),(-1.,.05),(2.,.45),(5.,.95),(8.,1.3),(11.6,1.5),(14.,1.75),(16.4,1.6),(18.6,1.95),(21.4,1.8),(24.,2.05),(27.5,1.8),(31.,1.9)],
         d=214.,foot=HORIZONT-.001,haze=.64,detail=.7,seed=17)
bd.hills('Odenwald',[(-31,.7),(-26,.95),(-23.4,1.3),(-21.4,1.05),(-19.4,1.2),(-17.4,1.05),(-15.4,1.5),(-13.8,1.35),(-12.6,1.6),(-11.4,1.3),(-10.1,1.25),(-9.1,1.65),
                     (-8.4,2.),(-7.8,1.7),(-6.9,1.),(-5.6,.45),(-4.,.1),(31.,.05)],
         d=204.,foot=HORIZONT-.001,haze=.48,detail=1.,seed=3,soft=False)
bd.hills('Donnersberg',[(-31,0.),(2.6,.05),(4.6,.35),(6.6,1.),(8.4,1.9),(9.8,2.35),(11.4,2.5),(13.,2.32),(14.4,1.6),(16.,.85),(17.6,.6),(19.4,.8),
                        (21.6,.55),(25.,.75),(31.,.9)],d=196.,foot=HORIZONT-.001,haze=.45,detail=1.,seed=5)
bd.hills('Hochheimer Höhe',[(-31,.75),(-24,.55),(-20.6,.7),(-17.,.5),(-13.6,.62),(-10.,.4),(-7.,.22),(-4.,0.),(-2.,-.1),(31.,-.1)],
         d=158.,foot=HORIZONT,haze=.2,detail=.7,seed=12,woods=('4f6a45','93a05c'),lights=40)
rebland = bd.hills('Rheinhessen',[(-31,-.1),(-3,-.1),(.4,.3),(3.4,.75),(6.6,.6),(9.6,.8),(12.6,1.1),(15.6,.95),(18.4,1.25),(22.,1.05),(31.,1.4)],
                   d=164.,foot=HORIZONT,haze=.2,detail=.8,seed=8,woods=('6f8450','aa9f5e'),canopy=.02,lights=50)
for i,u in enumerate((11.7,12.6,13.3,17.2,18.1,18.9,20.1)):
    bd.put(bd.turbine(1.75+.15*(i%3),angle=.3+.7*i),f'Windrad {i+1}',*rebland.crest(u),.25,haze=.3,paint=True)

group('16  •  Kirchplatz und Wege')
surface('Hecke','4e6d39',.86,texture=('32502a',(6.,6.5,6.),.05))
stein, holz = city_parts(), city_parts()
hell = 'Sandstein hell'


def platz(u, v):
    """A point in the axes of the church: u towards the portal side, v away from the viewer."""
    c, s = cos(KIRCHE[3]), sin(KIRCHE[3])
    return KIRCHE[0]+c*u-s*v, KIRCHE[1]+s*u+c*v


def umriss(n, rx, ry, e=2., u0=0., v0=0.):
    """An outline between an ellipse (e=2) and a rectangle (large e), counterclockwise."""
    p = lambda t: abs(t)**(2/e)*(1 if t > 0 else -1)
    return [(u0+rx*p(cos(i*tau/n)),v0+ry*p(sin(i*tau/n))) for i in range(n)]


def flur(name, rand, m, lift, ringe=3):
    """A sheet of ground inside an outline, draped over the hill."""
    cx, cd = (sum(q[i] for q in rand)/len(rand) for i in (0,1))
    def at(i, j):
        k = (j+.02)/(ringe+.02)
        x, d = rand[-i%len(rand)]
        x, d = cx+(x-cx)*k, cd+(d-cd)*k
        return xyz(x,d,berg(x,d)+lift)
    grid_mesh(name,len(rand),ringe,at,m)


def weg(name, punkte, breit, m='Kies', lift=.045):
    """A path along a smooth curve."""
    X, D, U, V = spline(punkte,.5)
    def at(i, j):
        o = (j/2-.5)*breit
        x, d = X[i]-V[i]*o, D[i]+U[i]*o
        return xyz(x,d,berg(x,d)+lift)
    grid_mesh(name,len(X)-1,2,at,m)
    return X, D, U, V


def saum(b, punkte, w, h, m, lift=0., hoch=None):
    """Kerbs, walls, hedges and rails: a rectangular section swept along a line, with mitred corners."""
    hoch = hoch or berg
    ringe, n = [], len(punkte)
    zu = hypot(punkte[0][0]-punkte[-1][0],punkte[0][1]-punkte[-1][1]) < 1e-6
    def richtung(i):
        (x,d),(u,v) = punkte[i%(n-1) if zu else i], punkte[(i%(n-1) if zu else i)+1]
        l = hypot(u-x,v-d)
        return (u-x)/l, (v-d)/l
    for i,(x,d) in enumerate(punkte):
        p = richtung(i-1) if i or zu else richtung(0)
        q = richtung(i) if i < n-1 or zu else richtung(n-2)
        u, v = p[0]+q[0], p[1]+q[1]
        k = max(.7,u*u+v*v)
        r, t, z = v/k*2*w/2, -u/k*2*w/2, hoch(x,d)+lift
        ringe.append([(x-r,d-t,z),(x-r,d-t,z+h),(x+r,d+t,z+h),(x+r,d+t,z)])
    for q,r in zip(ringe,ringe[1:]):
        for i in range(4):
            b.face([q[i],q[(i+1)%4],r[(i+1)%4],r[i]],m)
    if not zu:
        b.face(ringe[0],m)
        b.face(ringe[-1][::-1],m)


hof = [platz(u,v) for u,v in umriss(64,6.3,5.9,5.,.8,-.8)]
flur('Gravel',hof,'Kies',.03,5)
saum(stein,[p for p in hof if kante(*p)[0] < -2.2],.1,.09,'Sandstein grau')
rand_t = np.arange(T_REBEN[0],kante(-1.,10.1)[1],1.1)
saum(stein,[hang(t,-2.) for t in rand_t],.1,.12,'Sandstein grau')
# A low wall holds the upper edge of the vineyard.
oben = np.arange(T_REBEN[0],T_REBEN[1]+4.,1.)
for teil in (oben[oben < T_LOEWEN-2.4],oben[oben > T_LOEWEN+2.4]):
    saum(stein,[hang(t,-.14) for t in teil],.2,.42,'Sandstein grau')
    saum(stein,[hang(t,-.14) for t in teil],.28,.06,hell,.42)
achse = weg('Gravel',[platz(0,-6.5),platz(0,-9.),(-5.2,-12.),(-2.8,-15.2),(.6,-17.2),(3.4,-18.2)],1.1)
hin = weg('Gravel',[(2.6,-21.8),(.6,-22.8),(-1.6,-24.2),(-3.2,-24.9)],1.)
fort = weg('Gravel',[(-7.,-24.2),(-9.6,-21.8),(-11.6,-18.),(-11.9,-13.6),(-10.6,-9.2),(-8.6,-5.4)],.95,lift=.05)
flur('Gravel',[(TEMPEL[0]+2.5*cos(i*tau/40),TEMPEL[1]+2.5*sin(i*tau/40)) for i in range(40)],'Kies',.055,3)
hecke = city_parts()
for a,b in ((-5.5,-1.1),(1.1,6.2)):
    saum(hecke,[platz(a+(b-a)*i/5,-6.98) for i in range(6)],.3,.32,'Hecke')
saum(hecke,[platz(-5.8,v) for v in (-6.4,-5.4,-4.2,-3.,-1.8,-.6,.6,1.8,3.,4.2)],.3,.32,'Hecke')
blumen = Batch([foliage('Blüte '+h,h) for h in ('d2374a','f2a7b4','f6efe2','f2c14b','4f7a3c')])
beete = Random(1884)


def staude(x, d, z, r, ton, n=5):
    """A tuft of petals over a few leaves."""
    for i in range(n):
        a = beete.uniform(0,tau)
        out, quer = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        p = xyz(x,d,z)+out*r*beete.uniform(0,.5)
        q = p+out*r*.6+up*r*beete.uniform(.5,1.3)
        m = p.lerp(q,.55)+up*.2*r
        blumen.face([p,m-quer*.35*r,q,m+quer*.35*r],4 if i == 0 else beete.choice(ton))


def rondell(x, d, r):
    """A round bed: a clipped hedge, rings of flowers and a yew in the middle."""
    z = berg(x,d)
    lathe(hecke,x,d,[(z-.05,r),(z+.22,r),(z+.22,r-.2),(z+.05,r-.22)],'Hecke',28,caps=False)
    flur('Worked earth',[(x+(r-.15)*cos(i*tau/28),d+(r-.15)*sin(i*tau/28)) for i in range(28)],'Rebenerde',.06,1)
    for ring,ton in ((.78,(0,0,1)),(.6,(3,3,2)),(.42,(2,2,1))):
        n = round(34*ring*r)
        for i in range(n):
            staude(x+ring*r*cos(i*tau/n),d+ring*r*sin(i*tau/n),z+.06,.15,ton,4)
    lathe(hecke,x,d,[(z,.3),(z+.2,.36),(z+.9,.12),(z+1.05,.02)],'Hecke',9)


rondell(.4,-10.6,1.75)
rondell(-9.2,-14.6,1.15)
for x,d,z in rosen:
    staude(x,d,z+.12,.17,(0,0,1),7)
blumen.flush('Scarlet geraniums')
hecke.draw('Clipped hedges • Kirchplatz',0,0,0)


def bank(x, d, turn):
    """A park bench that looks along the bearing."""
    f = Riss(holz,x,d,berg(x,d)+.05,turn)
    f.block(0,0,.2,.95,.26,.045,'Holz')
    f.block(0,.14,.36,.95,.04,.17,'Holz')
    for s in (-1,1):
        f.block(.38*s,.02,.1,.05,.26,.2,'Eisen')


def laterne_am(x, d, h=1.2, watt=0.):
    """A park lantern. Some carry a real lamp."""
    z = berg(x,d)
    holz.vertical(x,d,z,z+.12,.055,'Eisen',.04,6)
    holz.vertical(x,d,z+.1,z+h,.024,'Eisen',.018,6)
    holz.vertical(x,d,z+h-.02,z+h+.13,.045,'opal',.075,6)
    holz.vertical(x,d,z+h+.13,z+h+.2,.095,'Eisen',.015,6)
    if watt:
        lamp('Laterne',xyz(x,d,z+h-.05),watt,.12,'ffbe78')


W = 38.
for i,t in enumerate(np.arange(T_REBEN[0]+11.,kante(5.8,5.4)[1],6.2)):
    laterne_am(*hang(t,-2.3),1.2,W if i%4 != 3 else 0.)
    if i > 1:
        x, d = hang(t+3.1,-2.35)
        q = min(len(KU)-1,int((t+3.1)/SCHRITT))
        bank(x,d,atan2(-KU[q],KV[q])-pi/2+pi)
for u,v in ((-5.1,-6.3),(6.2,-6.2),(-5.1,3.8)):
    laterne_am(*platz(u,v),1.2,W)
for x,d in ((-6.6,-11.),(-1.4,-16.8),(-.6,-24.4),(-10.4,-19.),(-10.8,-12.4),(-13.6,-15.),(-11.,-4.8)):
    laterne_am(x,d,1.1,.8*W)
for x,d,turn in ((2.6,-9.4,1.9),(-1.8,-9.8,-1.9),(.4,-13.2,0.),(-7.9,-13.2,-2.4),(-2.6,-22.,.4),(-8.4,-26.6,-1.6)):
    bank(x,d,turn)

wiese = Batch([foliage('Wiesenblume '+h,h) for h in ('fbf6e6','f0c63e','c98fb8','8fa04c')])
felder = [(-1.2,-33.6,2.2),(-6.4,-40.4,2.6),(-1.4,-49.6,2.6),(-13.4,-36.2,2.6),(1.,-53.6,1.6),(-6.,-31.4,1.6),(-17.6,-34.6,2.2),(-2.2,-20.2,1.),(-9.4,-37.,2.)]
for x,d,r in felder:
    for _ in range(int(34*r*r)):
        a, k = beete.uniform(0,tau), r*beete.random()**.6
        u, v = x+1.5*k*cos(a), d+k*sin(a)
        if kante(u,v)[0] > -2.15:
            continue
        p, w = xyz(u,v,berg(u,v)+beete.uniform(.05,.12)), beete.uniform(.028,.05)
        wiese.face([p-xyz(w,0,0),p-xyz(0,w,-.4*w),p+xyz(w,0,0),p+xyz(0,w,.4*w)],beete.choice((0,0,1,1,2,3)))
wiese.flush('Wind • Meadow flowers')

def kugel(b, x, y, z, rx, ry, rz, m, n=9, k=5):
    """An ellipsoid."""
    rings(b,[[(x+rx*sin(pi*j/k)*cos(i*tau/n),y+ry*sin(pi*j/k)*sin(i*tau/n),z-rz*cos(pi*j/k)) for i in range(n)]
             for j in [.18]+list(range(1,k))+[k-.18]],m)


def loewe(b, u, v, w):
    """A seated stone lion that looks along +u."""
    f = Riss(b,u,v,w,0.,1.25)
    m = 'Sandstein grau'
    kugel(f,-.14,0,.15,.2,.16,.16,m)
    f.tube((-.14,0,.18),(.06,0,.4),.14,m,.13,9)
    kugel(f,.09,0,.42,.155,.17,.19,m,10,6)
    kugel(f,.07,0,.63,.185,.215,.225,m,11,6)
    kugel(f,.23,0,.63,.075,.1,.115,m)
    kugel(f,.285,0,.585,.05,.062,.05,m,8,4)
    for s in (-1,1):
        f.tube((.17,s*.08,.03),(.1,s*.09,.38),.045,m,.06,7)
        kugel(f,.2,s*.08,.03,.08,.05,.035,m,8,4)
        kugel(f,-.08,s*.15,.1,.14,.06,.1,m,8,4)
        kugel(f,.06,s*.17,.03,.08,.045,.035,m,8,4)
    f.tube((-.32,0,.05),(-.38,.13,.12),.022,m,.035,6)


def loewenterrasse():
    """The look-out above the vineyard: a bow with a balustrade between two lions."""
    b = city_parts()
    x, d = hang(T_LOEWEN,0.)
    u, v = hang(T_LOEWEN,1.)
    q = Riss(b,x,d,natur(*hang(T_LOEWEN,-.3))+.07,atan2(v-d,u-x))
    R, H = 1.25, 2.35
    q.block(1.12,0,-1.14,2.7,2*H+.1,2.2,'Sandstein grau')
    lathe(q,2.46,0,[(-2.3,R+.06),(-.03,R)],'Sandstein grau',28)
    boden = [(-.3,-H)]+[(2.46,-H)]+[(2.46+R*cos(a),R*sin(a)) for a in np.linspace(-pi/2,pi/2,15)]+[(2.46,H),(-.3,H)]
    # Three convex pieces, so that no edge crosses the bow.
    q.face([(-.3,-H,0),(2.46,-H,0),(2.46,H,0),(-.3,H,0)],'Pflaster')
    q.face([(e,g,0) for e,g in boden[2:-2]],'Pflaster')
    kontur = [(-.1,-H+.08),(2.4,-H+.08),(2.4,-R)]+[(2.46+(R-.08)*cos(a),(R-.08)*sin(a)) for a in np.linspace(-pi/2,pi/2,15)]+[(2.4,R),(2.4,H-.08),(-.1,H-.08)]
    eben = lambda x,d: 0.
    saum(q,kontur,.15,.1,hell,0.,eben)
    saum(q,kontur,.17,.07,hell,.42,eben)
    for (e,g),(h,i) in zip(kontur,kontur[1:]):
        l = hypot(h-e,i-g)
        n = round(l/.21)
        for j in range(n):
            t = (j+.5)/n
            lathe(q,e+(h-e)*t,g+(i-g)*t,[(.1,.05),(.2,.062),(.3,.03),(.42,.045)],hell,6,caps=False)
    for s in (-1,1):
        q.block(2.32,s*(H-.2),.3,.72,.52,.6,'Sandstein')
        q.block(2.32,s*(H-.2),.63,.82,.62,.07,hell)
        loewe(q,2.28,s*(H-.2),.66)
        f = Riss(q,1.1,s*1.25,0.,-pi/2)
        f.block(0,0,.24,.95,.28,.05,'Holz')
        f.block(0,-.15,.4,.95,.04,.17,'Holz')
        for e in (-1,1):
            f.block(.36*e,0,.11,.06,.26,.22,'Eisen')
    b.draw('Löwenterrasse',0,0,0)
    return q


ausblick = loewenterrasse()
for v in (-2.05,2.05):
    laterne_am(*ausblick.point(-.1,v)[:2],1.2,1.3*W)
for x,d,turn,t1,t2 in ((-3.5,-39.6,.3,'c9503f','f1e6d2'),(-.9,-35.,-.5,'3f6a8f','eff0ea')):
    f = Riss(holz,x,d,berg(x,d),turn)
    for i in range(4):
        f.block(-.36+.24*i,0,.02,.24,.8,.03,(t1,t2)[i%2])
    f.block(.62,.1,.09,.24,.18,.18,'Holz')


def traktor(x, d, turn):
    """A narrow vineyard tractor on the cart path."""
    b = city_parts()
    f = Riss(b,x,d,berg(x,d)+.03,turn)
    f.block(.18,0,.3,.6,.24,.2,'c4392f')
    f.block(-.22,0,.27,.3,.3,.16,'3a3c40')
    f.block(-.28,.0,.4,.16,.2,.1,'3a3c40')
    for u in (-.38,-.08):
        for v in (-.14,.14):
            f.block(u,v,.52,.025,.025,.4,'3a3c40')
    f.block(-.23,0,.73,.42,.36,.03,'f1ece0')
    for u,r in ((-.28,.19),(.34,.13)):
        for v in (-.2,.2):
            f.tube((u,v-.045,r),(u,v+.045,r),r,'2b2c2e',n=12)
    f.block(-.95,0,.26,.7,.42,.26,'8a6b4a')
    f.tube((-.95,-.26,.12),(-.95,.26,.12),.12,'2b2c2e',n=10)
    b.draw('Weinbergtraktor',0,0,0)


t = wege[1]
traktor(*hang(t,8.2),atan2(hang(t,9.)[1]-hang(t,8.)[1],hang(t,9.)[0]-hang(t,8.)[0]))

group('17  •  Tempel')


def tempel():
    """The round temple of 1851: steps, eight columns that carry arches, a low dome."""
    b = city_parts()
    q = Riss(b,*TEMPEL,natur(*TEMPEL)+.05,.2,1.22)
    for i,r in enumerate((1.72,1.57,1.42)):
        lathe(q,0,0,[(.12*i-(.1 if i == 0 else 0.),r),(.12*(i+1),r)],'Sandstein grau',32)
    n, r, z0, h = 8, 1.14, .36, 1.3
    half, y = r*sin(pi/n), r*cos(pi/n)
    z1 = z0+h+.1
    for i in range(n):
        f = Riss(q,0,0,0,(i+.5)*tau/n)
        f.block(0,-r,z0+.05,.27,.27,.1,hell)
        f.vertical(0,-r,z0+.1,z0+h,.086,hell,.074,10)
        f.block(0,-r,z0+h+.05,.25,.25,.1,hell)
        f.block(0,-r+.01,z0+h+.32,.2,.25,.44,'Sandstein')
        g = Riss(q,0,0,0,i*tau/n)
        a = half-.09
        bogen_ = [(a*cos(pi*j/10),z1+a*sin(pi*j/10)) for j in range(11)]
        for o,s in ((-.1,1),(.1,-1)):
            for (u,z),(e,w) in zip(bogen_,bogen_[1:]):
                g.face([(u,-y+o,z),(u,-y+o,z1+.44),(e,-y+o,z1+.44),(e,-y+o,w)][::s],'Sandstein')
            for s2 in (-1,1):
                g.face([(s2*a,-y+o,z1),(s2*half*1.02,-y+o,z1),(s2*half*1.02,-y+o,z1+.44),(s2*a,-y+o,z1+.44)][::s*s2],'Sandstein')
        for (u,z),(e,w) in zip(bogen_,bogen_[1:]):
            g.face([(u,-y-.1,z),(e,-y-.1,w),(e,-y+.1,w),(u,-y+.1,z)],hell)
        archivolt(g,0,-y-.14,z1,a-.02,a-.02,.07,.05,hell,10)
    lathe(q,0,0,[(z1+.42,1.26),(z1+.52,1.27),(z1+.53,1.33),(z1+.62,1.42),(z1+.68,1.42),(z1+.7,1.28)],hell,32)
    lathe(q,0,0,[(z1+.7,1.24),(z1+.84,1.22),(z1+1.05,1.08),(z1+1.24,.82),(z1+1.36,.5),(z1+1.42,.2)],'Blei',32)
    lathe(q,0,0,[(z1+1.4,.16),(z1+1.52,.1),(z1+1.58,.13),(z1+1.68,.13),(z1+1.76,.02)],hell,10)
    b.draw('Tempel',0,0,0)
    x, d, z = q.point(0,0,1.5)
    lamp('Tempel • Licht',xyz(x,d,z),26.,.2,'ffcf94')


tempel()

group('18  •  Pfarrhaus und Friedhof')
city_house(-13.3,-3.3,berg(-13.3,-3.3),3.5,2.6,2.05,'cream','hip',.32,floors=2,bays=4,roof_mat='slate',shutters=True,detail=1,seed=12)
FRIED = -17.1, -16.2, 0., radians(-9.)
f = Riss(stein,*FRIED)
B, L = 2.95, 4.1
for a,b_,c,e in ((0,L,2*B,.18),(-B,0,.18,2*L),(0,-L,2*B,.18),(B,1.9,.18,2*L-3.8),(B,-3.05,.18,2*L-6.1)):
    f.block(a,b_,.27,c,e,.54,'Sandstein')
    f.block(a,b_,.57,c+.1,e+.1,.06,hell)
for u,v in [(i*B,j*L) for i in (-1,1) for j in (-1,1)]+[(B,-1.95),(B,-.05)]:
    f.block(u,v,.36,.3,.3,.72,'Sandstein')
    lathe(f,u,v,[(.72,.24),(.92,.02)],hell,4,pi/4)
f.face([(-.3,-L+.2,.02),(.3,-L+.2,.02),(.3,L-.9,.02),(-.3,L-.9,.02)],'Kies')
f.face([(.3,-1.35,.02),(B+.5,-1.35,.02),(B+.5,-.65,.02),(.3,-.65,.02)],'Kies')
grab = Random(1856)
for u in (-2.25,-1.35,1.05,1.95):
    for i in range(9):
        v = -L+.75+.82*i
        if v > L-1.2 or (u > 0 and abs(v+1.) < .5) or grab.random() < .08:
            continue
        m = grab.choice(('joinery',hell,'Sandstein grau','iron','joinery'))
        f.block(u,v,.04,.34,.6,.08,grab.choice(('Sandstein grau',hell)))
        k = grab.uniform(.42,.66)
        v += .26
        f.block(u,v,k/2,.05,.05,k,m)
        f.block(u,v,.72*k,.3*k+.1,.045,.045,m)
        f.block(u,v,.86*k,.2*k,.045,.04,m)
        f.tube((u-.09,v,.5*k),(u+.09,v,.42*k),.02,m,n=4)
# A small burial chapel closes the main path.
f.block(0,L-.75,.62,1.1,1.05,1.24,'Putz weiß')
f.block(0,L-.75,1.26,1.24,1.2,.08,hell)
arch(f,0,L-1.285,.02,.4,.86,.2,'Bronzetür',8)
polygon(f,kiel(.6,1.3,.5),L-1.34,.14,'Putz weiß')
frieze(f,0,L-.75,[(1.3,1.16,1.1),(1.62,.5,.5)],'Kupferblech')
lathe(f,0,L-.75,[(1.55,.2),(1.95,.2),(1.97,.25),(2.,.2)],'Putz weiß',10)
gold = [[],[]]
zwiebel(f,0,L-.75,1.98,.27,.52,8,10,3)
kreuz(stein,*f.point(0,L-.75,2.44),.42)
mesh('Goldkuppel • Friedhof',gold[0],gold[1],'Blattgold',True)

group('19  •  Opelbad')
surface('Beckenwasser','35b9cc',.12,.1,('5fd3dc',(1.1,1.3,1.),.02))


def opelbad():
    """White decks like a ship, a turquoise pool and rails above the vines."""
    p = city_parts()
    q = Riss(p,*BAD,DECK,BAD_TURN)
    m = 'Putz weiß'
    q.block(0,0,-.95,5.5,8.7,1.9,m)
    q.block(0,0,.012,5.3,8.5,.024,'stone')
    for u,v,w,l in ((.45,-3.15,2.9,.22),(.45,2.05,2.9,.22),(-.9,-.55,.2,5.),(1.8,-.55,.2,5.)):
        q.block(u,v,.07,w,l,.1,'joinery')
    q.face([(-.8,-3.04,.09),(1.7,-3.04,.09),(1.7,1.94,.09),(-.8,1.94,.09)],'Beckenwasser')
    for i in range(1,4):
        q.block(-.8+.625*i,-.55,.094,.03,4.9,.012,'joinery')
    lathe(q,-1.75,-3.3,[(.02,.55),(.12,.55),(.12,.47),(.1,.46)],'joinery',16,caps=False)
    q.face([(-1.75+.47*cos(i*tau/16),-3.3+.47*sin(i*tau/16),.1) for i in range(16)],'Beckenwasser')
    q.block(1.1,-3.5,.3,.28,.95,.04,'joinery')
    q.block(1.1,-3.8,.15,.24,.12,.3,'joinery')
    # Changing rooms below the wall, the restaurant with its round bow at the far end.
    q.block(-2.2,-.6,.44,.72,5.4,.88,m)
    q.block(-2.14,-.6,.92,.95,5.6,.07,'joinery')
    for i in range(8):
        q.block(-1.83,-2.9+.66*i,.36,.03,.34,.62,('blue','joinery','e8bd4c','joinery')[i%4])
    q.block(-.3,3.45,.62,4.1,1.5,1.24,m)
    for i in range(8):
        q.block(-1.9625+.475*i,2.69,.68,.475,.04,.5,('cool','honey','curtain','cool','honey','honey','cool','curtain')[i])
    for i in range(9):
        q.block(-2.2+.475*i,2.66,.68,.04,.04,.5,'joinery')
    q.block(-.3,3.45,1.27,4.4,1.8,.07,'joinery')
    q.block(-1.05,3.55,1.62,2.3,1.15,.66,m)
    q.block(-1.05,2.96,1.66,2.1,.04,.34,'curtain')
    for i in range(6):
        q.block(-2.1+.42*i,2.93,1.66,.035,.03,.34,'joinery')
    q.block(-.95,3.45,1.98,2.8,1.6,.07,'joinery')
    lathe(q,1.75,3.3,[(0,1.),(.34,1.)],m,20)
    for i in range(20):
        a, c = i*tau/20, (i+1)*tau/20
        q.face([(1.75+.96*cos(t),3.3+.96*sin(t),w) for t,w in ((a,.34),(c,.34),(c,.98),(a,.98))],('honey','cool','curtain','cool','honey','cool')[i%6])
    for i in range(20):
        q.vertical(1.75+.97*cos((i+.5)*tau/20),3.3+.97*sin((i+.5)*tau/20),.34,.98,.016,'joinery',n=4)
    lathe(q,1.75,3.3,[(.98,1.04),(1.2,1.04),(1.24,1.12),(1.3,1.12)],m,20)
    def reling(punkte, z, n=6):
        for (a,b),(c,e) in zip(punkte,punkte[1:]):
            for h in (.16,.28,.4):
                q.tube((a,b,z+h),(c,e,z+h),.011,'joinery',n=4)
            for i in range(n+1):
                q.block(a+(c-a)*i/n,b+(e-b)*i/n,z+.2,.022,.022,.4,'joinery')
    reling([(-2.6,-4.2),(2.62,-4.2),(2.62,2.3)],.02,10)
    reling([(1.75+1.06*cos(a),3.3+1.06*sin(a)) for a in np.linspace(-2.6,1.6,9)],1.3,1)
    reling([(-2.4,2.6),(.6,2.6)],1.3,7)
    q.vertical(1.75,3.3,1.3,3.5,.03,'joinery',.018,6)
    for i,t in enumerate(('blue','joinery','blue')):
        q.face([(1.77,3.3,3.42-.12*i),(2.45,3.24,3.42-.12*i),(2.45,3.24,3.3-.12*i),(1.77,3.3,3.3-.12*i)],t)
    # The wall towards the lawn above.
    q.block(-2.86,0,.62,.2,9.2,1.95,'Sandstein grau')
    q.block(-2.86,0,1.62,.3,9.3,.06,hell)
    p.draw('Opelbad',0,0,0)
    return q


opel = opelbad()
streifen('Field',BAD_T-4.5,BAD_T+4.5,2.75,BAD_S-2.8,.05,'Wiese',.6,.7,natur)
leben = city_parts()


def schirm(x, d, z, r, m):
    """A parasol."""
    leben.vertical(x,d,z,z+.72,.016,'joinery',n=5)
    lathe(leben,x,d,[(z+.6,r),(z+.62,r),(z+.8,.03)],m,8)


def liege(b, u, v, turn, m, z=.02):
    f = Riss(b,u,v,z,turn)
    f.block(0,0,.09,.2,.42,.035,'joinery')
    f.block(0,.24,.15,.2,.04,.16,'joinery')
    f.block(0,-.03,.115,.17,.34,.02,m)


tuecher = ('blue','e8bd4c','c9503f','f1e6d2','3f8a8f','e2ad55')
deck = Riss(leben,*BAD,DECK,BAD_TURN)
for u,v in ((-.4,-2.),(.2,.7),(1.1,-.9),(1.3,1.2)):
    deck.vertical(u,v,.09,.17,.055,'d9a37c',.04,6)
    deck.block(u,v-.14,.1,.12,.24,.02,'d9a37c')
for i in range(7):
    liege(deck,2.25,-3.5+.78*i,-pi/2,tuecher[i%6])
for i,v in enumerate((-3.1,-1.6,-.05,1.5)):
    schirm(*deck.point(2.3,v,0.),.42,('joinery','e8bd4c','joinery','blue')[i])
for i,(t,s) in enumerate(((-3.6,3.4),(-2.2,4.2),(-.9,3.3),(.6,4.1),(1.9,3.4),(3.3,4.2))):
    x, d = hang(BAD_T+t,s)
    schirm(x,d,natur(x,d)+.05,.42,('e8bd4c','joinery','c9503f','joinery','blue','e8bd4c')[i])
    liege(Riss(leben,x+.3,d-.35,natur(x,d)+.02,BAD_TURN),0,0,-.6,tuecher[(i+2)%6],0.)
leben.draw('Opelbad • Sonnenschirme',0,0,0)

group('20  •  Buchen')
surface('Buchenrinde','8d8778',.8,texture=('6b6558',(3.,3.,1.),.01))
laub = Random(1525)
kronen = Batch([foliage('Laub '+h,h) for h in ('2f4a2b','42642f','5a7e39','78994a','a0b45a','365438','4f7340','43202c','6a323e','93504c','2b4636','3f6148')])
zweige = city_parts()
BUCHE, HELL, BLUT, NADEL = (0,1,2,3), (1,2,3,4), (7,8,8,9), (10,10,11,11)


def blattwerk(p, r, h, ton, n, blatt):
    """Leaves around the end of a branch, dark below and light on top."""
    for j in range(n):
        a, u = 2.4*j+laub.uniform(-.4,.4), laub.uniform(-.8,1.)
        out, quer = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        ende = p+out*r*sqrt(1-.8*u*u)+up*h*u
        fuss = p.lerp(ende,1.05-blatt)
        mitte, t = fuss.lerp(ende,.52)+up*.1*h*blatt, quer*r*blatt*laub.uniform(.22,.34)
        kronen.face([fuss,mitte-t,ende,mitte+t],laub.choice(ton[1:] if u > .15 else ton[:2]))
        for _ in range(2):
            q = p.lerp(ende,laub.uniform(.4,1.05))
            e = q+(out*.3+quer*laub.choice((-.44,.44))+up*laub.uniform(-.3,.2))*r*blatt
            w = (e-q).cross(up).normalized()*r*blatt*laub.uniform(.12,.19)
            m = q.lerp(e,.6)+up*.05*r*blatt
            kronen.face([q,m-w,e,m+w],laub.choice(ton[1:] if u > -.1 else ton[:2]))


def buche(x, d, h, ton=BUCHE, weite=1., aeste=62, n=22, blatt=.5, z=None):
    """A beech: grey trunk, boughs that rise steeply and a wide dome of leaves almost down to the grass."""
    z = berg(x,d) if z is None else z
    spanne = TreeSpan(x,d,z,kronen,zweige)
    zweige.tube((x,d,z-.1),(x,d,z+.42*h),.036*h,'Buchenrinde',.022*h,7)
    for j in range(aeste):
        t, a = (j+.5)/aeste, 2.4*j+laub.uniform(-.25,.25)
        w = weite*h*.34*sqrt(max(.03,1-((t-.3)/.73)**2))*(1. if j%3 else .5)
        c = x+w*cos(a), d+w*sin(a), z+h*(.26+.62*t)
        if j%3 == 1 and aeste > 24:
            zweige.tube((x,d,z+h*(.22+.3*t)),c,.011*h,'Buchenrinde',.003*h,4)
        k = h*laub.uniform(.125,.165)*(44/aeste)**.36
        blattwerk(xyz(*c),k*weite,.86*k,ton,n,blatt)
    spanne.finish()


def krone(c, r, h, ton, n):
    """One mass of a tree seen from afar: a faceted heart with a fringe of sprays."""
    herz = [c+xyz(.8*r*cos(a),.8*r*sin(a),h*laub.uniform(-.16,.16)) for a in (i*tau/6+laub.random() for i in range(6))]
    unten, gipfel = c-up*h*.6, c+up*h*.66
    for p,q in zip(herz,herz[1:]+herz[:1]):
        kronen.face([unten,q,p],ton[0])
        kronen.face([p,q,gipfel],laub.choice(ton[1:]))
    for i in range(n):
        a, t = i*2.399+laub.uniform(-.2,.2), laub.uniform(-.5,1.)
        weit = xyz(cos(a),sin(a),0)*r*sqrt(1-t*t)+up*h*t
        fuss, ende = c+weit*.55, c+weit*laub.uniform(1.,1.22)
        mitte, v = fuss.lerp(ende,.5)+up*h*.13, xyz(-sin(a),cos(a),0)*r*laub.uniform(.2,.32)
        kronen.face([fuss,mitte+v,ende,mitte-v],laub.choice(ton[1:] if t > .1 else ton[:2]))


def waldbaum(x, d, h, z, ton=BUCHE, n=9):
    spanne = TreeSpan(x,d,z,kronen,zweige)
    zweige.tube((x,d,z-.1),(x,d,z+.5*h),.03*h,'Buchenrinde',.018*h,4)
    turn = laub.uniform(0,tau)
    for out,hoch,r,k in ((.18,.5,.25,0),(.18,.55,.25,1),(.18,.52,.24,2),(.03,.78,.25,0)):
        a = turn+k*tau/3
        krone(xyz(x+out*h*cos(a),d+out*h*sin(a),z+hoch*h),r*h,.86*r*h,ton,n)
    spanne.finish()


def thuja(x, d, h):
    """A narrow evergreen in the cemetery."""
    z = berg(x,d)
    spanne = TreeSpan(x,d,z,kronen,zweige)
    last = None
    for t,r in ((0.,.5),(.08,.95),(.28,1.),(.5,.86),(.7,.62),(.88,.32),(1.,.03)):
        ring = [xyz(x+.13*h*r*q*cos(a),d+.13*h*r*q*sin(a),z+h*(t+laub.uniform(-.02,.02))) for a,q in ((i*tau/8+2*t,laub.uniform(.8,1.16)) for i in range(8))]
        for i in range(8 if last else 0):
            j = (i+1)%8
            kronen.face([last[i],last[j],ring[j],ring[i]],laub.choice(NADEL))
        last = ring
    spanne.finish()


# Old trees along the lower edge and around the glade. They leave the temple and the church in view.
for x,d,h,ton,weite in ((-12.6,-47.4,7.6,BUCHE,1.),(-18.2,-43.4,7.8,HELL,1.05),(-8.2,-53.6,6.4,HELL,1.),(-15.2,-55.4,8.2,BUCHE,1.05),(-21.4,-51.,8.,BUCHE,1.),
                        (-3.9,-59.4,5.2,BUCHE,1.05),(-11.3,-31.6,6.,BLUT,1.02)):
    buche(x,d,h,ton,weite)
for x,d,h,ton in ((-9.7,-9.9,4.5,BUCHE),(-16.,-8.3,4.3,HELL),(-19.4,-9.3,4.9,BUCHE),(-21.2,-13.4,5.2,BUCHE),(-21.8,-20.6,5.6,HELL),(-12.9,-13.4,3.4,HELL),
                  (-20.9,-26.8,5.2,BUCHE),(-17.,-26.4,3.6,BUCHE),(-10.6,1.6,2.5,BUCHE),(-10.1,-1.6,3.3,BUCHE),(-22.6,-33.,6.6,BUCHE)):
    buche(x,d,h,ton,1.06,34,15,.6)
f = Riss(stein,*FRIED)
for u,v,h in ((-2.5,-3.7,1.9),(2.5,-3.6,1.7),(-2.5,3.6,2.3),(2.5,3.6,2.2),(-.62,-2.6,1.3),(.62,-2.6,1.3),(-.62,1.,1.4),(.62,1.,1.4),(-1.2,3.7,2.1),(1.2,3.7,2.1)):
    x, d, _ = f.point(u,v)
    thuja(x,d,h)
buche(-2.9,-45.2,4.1,HELL,1.05,40,18,.56)


def strauch(x, d, r, ton=BUCHE):
    """A shrub that reaches the ground."""
    z = berg(x,d)
    spanne = TreeSpan(x,d,z,kronen,zweige)
    krone(xyz(x,d,z+.42*r),.82*r,.56*r,ton,14)
    for i in range(9):
        a, w = 2.4*i+laub.random(), (.62 if i > 2 else .25)*r
        blattwerk(xyz(x+w*cos(a),d+w*sin(a),z+(.36 if i > 2 else .72)*r),.5*r,.42*r,ton,12,.5)
    spanne.finish()


for x,d,r,ton in ((-8.6,-28.2,.75,BUCHE),(-7.7,-29.3,.55,HELL),(-13.9,-9.7,.6,HELL),(-11.2,-6.6,.5,BUCHE),(-15.7,-4.6,.8,BUCHE),(-11.,-3.9,.55,HELL),(3.,7.4,.6,BUCHE),
                  (1.4,8.2,.75,HELL),(-7.9,5.6,.8,BUCHE),(-14.6,-24.2,.7,HELL),(-13.4,-24.9,.5,BUCHE),(-18.6,-23.4,.8,BUCHE),(.2,-26.9,.5,HELL),(-.3,-28.,.6,BUCHE),
                  (-1.2,-37.4,.55,HELL),(-1.,-38.7,.7,BUCHE),(3.9,-45.9,.5,HELL),(4.7,-46.1,.62,BUCHE),(5.5,-45.8,.5,HELL),(6.6,-44.9,.55,BUCHE),(7.3,-43.9,.5,HELL)):
    strauch(x,d,r,ton)
# Woods on the flank towards the town. Their tops stay below the Kurhaus in the picture.
wald = []
for _ in range(2600):
    t, s = laub.uniform(kante(-3.6,10.6)[1],kante(-23.,-30.)[1]), laub.uniform(.9,15.)
    x, d = hang(t,s)
    z = berg(x,d)
    frei_h = lens.at(0.,.53,d)[1]-z
    h = min(laub.uniform(2.2,3.9),frei_h)
    if h < 1.5 or any(hypot(x-a,d-c) < .3*(h+k) for a,c,k in wald):
        continue
    wald.append((x,d,h))
for x,d,h in wald:
    waldbaum(x,d,h,berg(x,d),laub.choice((BUCHE,BUCHE,HELL)))
print('WALD',len(wald),flush=True)
zweige.draw('Crown clusters • Äste',0,0,0)
kronen.flush('Crown clusters')['breeze'] = .34
stein.draw('Mauern und Gräber',0,0,0)
holz.draw('Bänke und Laternen',0,0,0)

group('21  •  Menschen und Licht')
leute = Random(65)
KLEIDER = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
gruppen = []
for i,t in enumerate(np.arange(T_REBEN[0]+9.,kante(5.8,5.4)[1],2.7)):
    if leute.random() < .8:
        x, d = hang(t+leute.uniform(-.9,.9),-leute.uniform(.6,1.7))
        gruppen.append((x,d,0.,leute.choice((1,2,2,3))))
for u,v in ((-3.4,-5.7),(1.8,-5.8),(3.9,-4.9),(5.8,-3.4),(6.2,.6),(6.6,2.8),(-4.6,-4.3),(4.8,-6.),(5.7,-1.9)):
    gruppen.append((*platz(u,v),0.,leute.choice((2,2,3,4))))
for X,D in ((achse[0],achse[1]),(fort[0],fort[1]),(hin[0],hin[1])):
    for i in range(4,len(X)-2,5):
        gruppen.append((X[i],D[i],0.,leute.choice((1,2,2))))
gruppen += [(-2.4,-28.8,0.,3),(-.9,-34.6,0.,4),(-3.4,-39.2,0.,3),(-6.2,-36.8,0.,2),(.4,-41.6,0.,2),(-14.9,-30.8,0.,2),(-17.1,-15.6,0.,2),(-15.4,-21.4,0.,2)]
strollers('Aussicht',15,[(*ausblick.point(u,v)[:2],ausblick.at[2]+.01,n) for u,v,n in ((3.15,-.3,2),(2.75,.75,2),(1.75,-1.1,1),(.6,.2,3),(1.7,.3,1))],KLEIDER,.4)
strollers('Spaziergänger',11,gruppen,KLEIDER,.4,ground=lambda x,d,z: berg(x,d)+.055)
f = Riss(city_parts(),*KIRCHE)
stufen = [(*f.point(3.69+u,v,w),n) for u,v,w,n in ((.75,.2,.55,2),(1.6,-.6,.33,2),(1.25,.9,.44,1))]
strollers('Kirchgänger',12,stufen,KLEIDER,.4)
gaeste = [(*opel.point(u,v)[:2],DECK+.024,n) for u,v,n in ((-1.3,-1.6,2),(-1.2,.6,1),(2.15,-4.,2),(-.2,-3.7,2),(-1.3,2.3,2),(1.2,2.4,3))]
gaeste += [(*opel.point(u,v)[:2],DECK+1.31,n) for u,v,n in ((1.5,3.,2),(-2.,2.9,1),(.5,2.85,2))]
strollers('Badegäste',13,gaeste,['e8bd4c','c9503f','3f8a8f','f1e6d2'],.38)
strollers('Weinlese',14,[(*hang(t,s),0.,n) for t,s,n in ((wege[0],3.,2),(wege[0]+.1,9.,1),(wege[1],4.4,2),(wege[1],12.4,2),(wege[2],2.6,1))],KLEIDER,.4,
          ground=lambda x,d,z: berg(x,d)+.03)


def strahler(ort, ziel, watt, size=.4, tint='ffd49a'):
    """A floodlight in the axes of the church."""
    lamp('Strahler',xyz(*platz(*ort[:2]),ort[2]),watt,size,tint,xyz(*platz(*ziel[:2]),ziel[2])).data.spread = 2.2


strahler((-4.9,-6.2,.3),(-1.5,-2.8,2.7),95.)
strahler((3.7,-6.2,.3),(1.3,-2.8,2.7),95.)
strahler((7.2,-3.4,.4),(2.8,0.,2.7),115.)
strahler((7.4,4.,.4),(3.,1.6,3.4),90.)
strahler((-3.4,-7.2,6.),(-.4,0.,8.5),150.,1.6)
strahler((3.8,-6.4,5.8),(.4,0.,8.5),150.,1.6)
strahler((6.8,1.4,6.2),(.6,0.,8.3),110.,1.4)
for u,v,w in ((-1.2,-2.6,1.3),(2.4,1.4,1.2)):
    x, d, z = opel.point(u,v,w)
    lamp('Opelbad • Licht',xyz(x,d,z),22.,.2,'ffd9a8')
x, d, z = opel.point(.45,-.5,.7)
lamp('Becken',xyz(x,d,z),14.,.6,'7fe6f0')

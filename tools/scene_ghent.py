"""Ghent. The guildhalls of the Graslei on the Leie, below St Nicholas's, the Belfry and St Bavo's."""
from math import atan2, cos, exp, hypot, log, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 16.5, 235., 5.8
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage

plots, paint, heading = Plots(), Random(1540), .31
water_level = -.62

for name,tone,shade in (
        ('Witkalk','eee6d6','d6cab4'), ('Crème','e8d8b2','c7b083'), ('Oker','d6b277','ab8a52'), ('Roze','d6a594','b07f6d'),
        ('Lichtgrijs','d3cfc5','aba598'), ('Blauwgrijs','bcc6c8','929da0'), ('Kassei','8f877d','6c645b'), ('Arduin','959a9d','71777c'),
        ('Voetpad','b6ad9f','90877a'), ('Gras','7f9450','566f36')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.013))
for name,tone,shade in (('Witsteen','efe5d1','cbbda3'), ('Balegemse steen','e3d0a6','bda577'), ('Doornikse steen','a3a7a4','73797b'),
                        ('Poststeen','dcd5c4','b5ac98'), ('Kaaimuur','a0988b','736b61')):
    city_bond(surface(name,tone,.74,texture=(shade,(2.6,2.8,3.1),.015)),True)
for name,tone,shade in (('Baksteen','a75e49','78402f'), ('Baksteen donker','8b5040','5e3428'), ('Baksteen licht','ba7f65','916048')):
    city_bond(surface(name,tone,.78,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade in (('Pannen','ad6248','7c4634'), ('Pannen donker','90503e','633729'), ('Pannen licht','bd7b5b','91583f'),
                        ('Pannen oud','95674f','634536'), ('Leien','5d6672','3c4550'), ('Leien licht','747d88','525b66')):
    city_bond(surface(name,tone,.72,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
for name,tone,shade in (('Blauwe steen','a3a9ab','767d81'), ('Toren grijs','b3ab9b','8a8374'), ('Toren licht','d3cab5','aba28c'),
                        ('Lede licht','dacdb0','b5a581'), ('Burchtsteen','a39f94','77746a'), ('Beton','dcd6c8','b9b2a2')):
    surface(name,tone,.8,texture=(shade,(3.,3.2,3.6),.01))
surface('Goud','f0bd55',.3,.7)
surface('Gietijzer','2c3936',.45,.35)
surface('Brons','6b5b45',.42,.5,('3c3329',(3.,3.,2.),.012))
surface('Koper','7fa596',.6)
surface('Eik','6f4b34',.6,texture=('47301f',(4.,4.,.6),.012))
surface('Zeil','fbf3e0',.7)
daken = ('Pannen','Pannen donker','Pannen licht','Pannen oud','Leien','Pannen','Pannen oud','Leien licht')
muren = ('Witkalk','Baksteen','Crème','Baksteen donker','Witkalk','Lichtgrijs','Baksteen licht','Oker','Baksteen','Roze','Blauwgrijs')
ruiten = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey','cool','amber')


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def soft(t, w):
    """A ramp that starts at zero with a bend of width w."""
    return t if t > 30*w else w*log(1+exp(t/w))


def far(x):
    """Edge of the Graslei. The Leie bends away at both bridges."""
    return -.95+.32*x+.24*soft(x-7.5,2.)+1.15*soft(-x-16.2,.8)


def near(x):
    """Edge of the Korenlei."""
    return -17.6+.32*x+.24*soft(x-7.5,2.)+.9*soft(-x-15.,1.5)


def langs(edge, x, o):
    """A point o metres beyond the edge of a quay, and the bearing of the quay there."""
    t = atan2(edge(x+.3)-edge(x-.3),.6)
    return x-o*sin(t), edge(x)+o*cos(t), t


def steeg(d):
    """Middle of the lane that leads down to the Korenlei."""
    return -1.8-.17*(d+24.)+.5*sin((d+24.)*.12)


def op(p):
    """The row of guildhalls: u along the quay, v into the houses."""
    return Plot(p,-3.,2.08,0.,heading)


def ribbon(p, xs, lo, hi, z, m, sub=1):
    for a,b in zip(xs,xs[1:]):
        for k in range(sub):
            p.face([(x,lo(x)+(hi(x)-lo(x))*t/sub,z) for x,t in ((a,k),(b,k),(b,k+1),(a,k+1))],m)


def bank_wall(p, xs, edge, z0, z1, m, way=1):
    for a,b in zip(xs,xs[1:]):
        p.face([(a,edge(a),z0),(b,edge(b),z0),(b,edge(b),z1),(a,edge(a),z1)][::way],m)


group('09  •  Leie')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .018
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .09
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('234340'), color('5d8376')


def wave(i, j):
    x = -46.+i*.3
    lo, hi = near(x)-.4, far(x)+.4
    d = lo+(hi-lo)*j/54
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    h = .01*cos(1.9*x-.7*d+t)+.005*sin(4.1*x+1.3*d+.6*t)+.003*sin(2.3*x-6.2*d)
    return xyz(x,d,water_level+h)


grid_mesh('Leie',307,54,wave,'Fjord')
shore = [-46.+.8*i for i in range(116)]
p = city_parts()
ribbon(p,shore,lambda x: far(x)+.42,lambda x: far(x)+15.,0.,'Kassei',3)
ribbon(p,shore,lambda x: -84.,lambda x: near(x)-.42,0.,'Kassei',5)
p.draw('Road bed',0,0,0)
p = city_parts()
ribbon(p,shore,far,lambda x: far(x)+.42,0.,'Arduin')
ribbon(p,shore,lambda x: near(x)-.42,near,0.,'Arduin')
p.draw('Quay coping',0,0,0)
p = city_parts()
bank_wall(p,shore,far,water_level-.4,0.,'Kaaimuur')
bank_wall(p,shore,near,water_level-.4,0.,'Kaaimuur',-1)
p.draw('Kaaimuren',0,0,0)


group('10  •  Onderdelen')
def raam(f, u, y, z, w, h, lijst, fijn=1, glas=None):
    """A window in the wall v = y. fijn = 2 adds a sill and bars, 3 a stone cross and a hood."""
    k = .036
    f.face([(u+a*(w/2+k),y-.012,z+b) for a,b in ((-1,-k),(1,-k),(1,h+k),(-1,h+k))],lijst)
    f.face([(u+a*w/2,y-.022,z+b) for a,b in ((-1,0),(1,0),(1,h),(-1,h))],glas or paint.choice(ruiten))
    if fijn > 1:
        b = .028 if fijn == 2 else .036
        f.block(u,y-.04,z-.055,w+.15,.08,.04,lijst)
        f.block(u,y-.028,z+h/2,b,.014,h,lijst)
        f.block(u,y-.025,z+.62*h,w,.014,b,lijst)
    if fijn > 2:
        f.block(u,y-.035,z+h+.055,w+.14,.07,.05,lijst)


def spits(w, h, n=4):
    """Outline of a pointed window, w wide and h high."""
    z = h-.866*w
    boog = [(-w/2+w*cos(pi/3*i/n),z+w*sin(pi/3*i/n)) for i in range(n+1)]
    return [(-w/2,0.),(w/2,0.),*boog,*[(-u,v) for u,v in boog[-2::-1]]]


def galm(f, u, y, z, w, h, m='reveal', rand=None, stijlen=0):
    """A pointed opening with a stone border and mullions."""
    if rand:
        f.face([(u+a,y-.01,z+b) for a,b in spits(w+.1,h+.08)],rand)
    f.face([(u+a,y-.02,z+b) for a,b in spits(w,h)],m)
    for i in range(stijlen):
        f.block(u+((i+1)/(stijlen+1)-.5)*w,y-.03,z+(h-.6*w)/2,.03,.02,h-.6*w,rand or 'Toren licht')


def schijf(f, u, y, z, r, m, n=14, plat=1.):
    f.face([(u+r*cos(2*pi*i/n),y,z+plat*r*sin(2*pi*i/n)) for i in range(n)],m)


def klok(f, u, y, z, r):
    schijf(f,u,y,z,r,'Goud',16)
    schijf(f,u,y-.012,z,.84*r,'2e3a48',16)
    for a,l in ((.5,.7),(2.3,.5)):
        s, t = l*r*cos(a), l*r*sin(a)
        f.tube((u,y-.03,z),(u+s,y-.03,z+t),.05*r,'Goud',n=4)


def zadel(q, u, v, w, l, h, rise, dak, muur=None, over=.06, turn=0.):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Plot(q,u,v,h,turn)
    a, b, k = w/2, l/2, 2*rise/w
    for t in (-1,1):
        r.face([(t*(a+over),-t*b,-k*over),(t*(a+over),t*b,-k*over),(0,t*b,rise),(0,-t*b,rise)],dak)
        if muur:
            r.face([(t*a,t*b,0),(-t*a,t*b,0),(0,t*b,rise)],muur)


def beuk(q, s, ui, w, v0, v1, h, H, muur, dak):
    """An aisle at one side of a nave, under a lean-to roof from h up to H."""
    q.block(s*(ui+w/2),(v0+v1)/2,h/2,w,v1-v0,h,muur)
    U = ui+w+.05
    e = [(s*U,v0,h-.04),(s*U,v1,h-.04),(s*ui,v1,H),(s*ui,v0,H)]
    q.face(e if s > 0 else [e[1],e[0],e[3],e[2]],dak)
    d = [(s*ui,v0,h),(s*(ui+w),v0,h),(s*ui,v0,H)]
    q.face(d if s > 0 else d[::-1],muur)


def pinakel(q, u, v, z, h, m, w=.1):
    frieze(q,u,v,[(z,w,w),(z+.5*h,w,w),(z+.54*h,1.45*w,1.45*w),(z+h,.01,.01)],m)


def beeld(q, u, v, z, h, m='Witsteen'):
    lathe(q,u,v,[(z,.17*h),(z+.4*h,.13*h),(z+.7*h,.17*h),(z+.8*h,.06*h),(z+.93*h,.09*h),(z+h,.03*h)],m,6)


def kantelen(q, w, l, z, n, m, h=.2):
    """Battlements around a rectangle of w x l."""
    for s in (-1,1):
        for i in range(n):
            q.block(((i+.5)/n-.5)*w,s*l/2,z+h/2,.55*w/n,.12,h,m)
        k = max(2,round(n*l/w))
        for i in range(k):
            q.block(s*w/2,((i+.5)/k-.5)*l,z+h/2,.12,.55*l/k,h,m)


def trapgevel(q, w, z, rise, n, y, dik, muur, dek, over=.07, u0=0.):
    """A stepped gable on a wall of width w. The steps follow a roof that climbs by rise from z."""
    a, stap = w/2, w/2/n
    rechts = [(a-stap*k,z+rise*(k+t)/n+(over if t else over*(k > 0))) for k in range(n) for t in (0,1)]
    polygon(q,[(u0+u,h) for u,h in ((-a,z),*rechts,*((-u,h) for u,h in rechts[:0:-1]))],y,dik,muur)
    for k in range(n):
        for s in (-1,1) if k < n-1 else (0,):
            u = u0+s*(a-stap*(k+.5))
            q.block(u,y+dik/2,z+rise*(k+1)/n+over+.02,(stap if s else 2*stap)+.05,dik+.07,.045,dek)


def krul(q, treden, top, y, dik, muur, tip=.05, voet=.12, pier=.09, n=5, u0=0.):
    """A late Gothic gable that narrows in hollow curves. treden: (half width, height) from below."""
    rechts, lijn = [], [*treden,(tip,top)]
    for (a,z),(b,Z) in zip(lijn,lijn[1:]):
        c = a-pier
        rechts += [(a,z),(a,z+voet)]+[(c+(c-b)*cos(t),Z+(Z-z-voet)*sin(t)) for t in (-pi/2-pi/2*i/n for i in range(n))]
    rechts.append((tip,top))
    polygon(q,[(u0+u,h) for u,h in ((-rechts[0][0],rechts[0][1]),*rechts,*((-u,h) for u,h in rechts[:0:-1]))],y,dik,muur)
    return [(u0+s*(a-pier/2),z+voet) for a,z in treden for s in (-1,1)]


def klokgevel(q, w, z, rise, y, dik, muur, dek):
    """A bell gable of the eighteenth century."""
    a = w/2
    r = [(a,z),(a,z+.1*rise),(.9*a,z+.2*rise),(.72*a,z+.32*rise),(.56*a,z+.52*rise),(.46*a,z+.76*rise),(.46*a,z+.88*rise),
         (.24*a,z+1.02*rise),(0.,z+1.08*rise)]
    polygon(q,[(-a,z),*r,*((-u,h) for u,h in r[-2:0:-1])],y,dik,muur)
    for (u,h),(U,H) in zip(r[1:],r[2:]):
        for s in (-1,1):
            q.tube((s*u,y,h),(s*U,y,H),.035,dek,n=4)


def kapel(q, u, v0, t, h, k, w, f, muur, dak, trap=0):
    """A dormer t metres up a roof of pitch k that starts at v0 and the height h."""
    v = v0+t
    z, crest = h+k*t, f+.5*w
    back, ver = v+f/k, v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],muur)
    raam(q,u,v,z+.2*f,.5*w,.66*f,'Witsteen')
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],muur)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],muur)
    e, o = w/2+.04, z+f-.04
    q.face([(u+e,v-.04,o),(u+e,back,o),(u,ver,z+crest+.02),(u,v-.04,z+crest+.02)],dak)
    q.face([(u,v-.04,z+crest+.02),(u,ver,z+crest+.02),(u-e,back,o),(u-e,v-.04,o)],dak)
    if trap:
        trapgevel(q,w,z+f,.62*w,trap,v-.05,.1,muur,'Witsteen',.05,u)


def schouw(q, u, v, z0, z1, w=.2):
    q.block(u,v,(z0+z1)/2,w,w*1.25,z1-z0,paint.choice(('Baksteen','Baksteen donker','Witkalk','Baksteen licht')))
    q.block(u,v,z1,w*1.3,w*1.55,.05,'Arduin')
    for s in (-1,1):
        q.block(u,v+s*.055,z1+.07,.07,.07,.1,'Pannen donker')


def lantaarn(p, x, d, z, h=1.12, armen=1, watt=0.):
    """A cast-iron lamp post with a square lantern on every arm."""
    p.vertical(x,d,z,z+.16,.05,'Gietijzer',.03,n=6)
    p.vertical(x,d,z+.16,z+h,.02,'Gietijzer',n=5)
    for i in range(armen):
        a = 2*pi*i/armen+.4
        u, v = (x+.2*cos(a),d+.2*sin(a)) if armen > 1 else (x,d)
        if armen > 1:
            p.tube((x,d,z+h-.06),(u,v,z+h),.014,'Gietijzer',n=4)
        lathe(p,u,v,[(z+h,.035),(z+h+.13,.062)],'opal',4,pi/4)
        lathe(p,u,v,[(z+h+.13,.08),(z+h+.2,.012)],'Gietijzer',4,pi/4)
    if watt:
        lichten.append(((x,d,z+h-.08),watt))


lichten = []


group('11  •  Graslei')
p = city_parts()
g = op(p)


def romp(u0, u1, h, muur, dak, rise, l=5., dwars=False, rook=()):
    """Body and roof of a guildhall between u0 and u1. Returns the axes in the middle of its front."""
    w, f = u1-u0, Plot(g,(u0+u1)/2,0.)
    f.block(0,l/2,h/2,w,l,h,muur)
    if dwars:
        zadel(f,0,l/2,l,w,h,rise,dak,muur,.06,pi/2)
    else:
        zadel(f,0,l/2+.08,w,l-.16,h,rise,dak,muur,0.)
    for u,v in rook:
        schouw(f,u,v,h+rise*(1-2*abs(u)/w)-.1,h+rise+.22,.19)
    f.block(0,-.02,.1,w+.01,.052,.2,'Arduin')
    return f


def ramen(f, w, n, rijen, lijst='Witsteen', fijn=3, skip=()):
    """Rows of windows as (z, width, height). skip holds the (row, bay) of a door."""
    for j,(z,b,h) in enumerate(rijen):
        for i in range(n):
            if (j,i) not in skip:
                raam(f,((i+.5)/n-.5)*w,0,z,b,h,lijst,fijn)


def band(f, w, zs, m='Witsteen', d=.08, h=.05):
    for z in zs:
        f.block(0,-.01,z,w+.03,d,h,m)


def poort(f, u, w, h, m='Eik', rand='Witsteen', y=0.):
    """A round-headed door."""
    arch(f,u,y-.014,0.,w,h,w/2,m,6)
    archivolt(f,u,y-.05,h-w/2,w/2,w/2,.06,.05,rand,6)
    for s in (-1,1):
        f.block(u+s*(w/2+.03),y-.025,(h-w/2)/2,.06,.05,h-w/2,rand)


def bordes(f, u, n, w=.5, s=1):
    """Steps along the front that climb to a raised door."""
    f.block(u,-.2,.055*n/2,w,.4,.055*n,'Arduin')
    for i in range(1,n):
        z = .055*(n-i)
        f.block(u+s*(w/2+.09*i-.045),-.2,z/2,.09,.4,z,'Arduin')


def rondboog(f, u, z, w, h, m, rand, y=0.):
    arch(f,u,y-.016,z,w,h,w/2,m,6)
    archivolt(f,u,y-.045,z+h-w/2,w/2,w/2,.045,.045,rand,6)


def middelhuis():
    """Nr 6, 't Middelhuus."""
    f = romp(-12.1,-9.2,2.75,'Baksteen','Leien',1.75,dwars=True)
    ramen(f,2.76,5,((.3,.3,.6),(1.2,.3,.6),(2.05,.3,.46)),skip=((0,2),))
    poort(f,0,.34,.86)
    band(f,2.9,(1.08,1.94,2.72))
    for u in (-.75,.75):
        kapel(f,u,0.,.12,2.75,.7,.74,.62,'Baksteen','Leien',3)
    f.block(1.2,2.4,3.9,.3,.36,1.7,'Baksteen donker')


def maagdeken():
    """Nr 7. The two bays on the left stand forward under a stepped gable."""
    f = romp(-9.16,-7.24,3.1,'Baksteen licht','Leien',1.6,dwars=True)
    f.block(-.32,-.07,2.1,1.26,.16,2.02,'Baksteen licht')
    zadel(f,-.32,1.2,1.26,2.4,3.1,1.3,'Leien',None,0.)
    trapgevel(f,1.26,3.1,1.35,5,-.15,.16,'Baksteen licht','Witsteen',.06,-.32)
    for z,h in ((1.22,.66),(2.2,.62)):
        for u in (-.62,-.02):
            raam(f,u,-.15,z,.34,h,'Witsteen',3)
        raam(f,.64,0,z,.32,h,'Witsteen',3)
    for u in (-.62,-.02):
        raam(f,u,0,.28,.34,.6,'Witsteen',2)
        for s in (-1,1):
            f.block(u+s*.25,-.03,.6,.13,.03,.62,'Baksteen donker')
    poort(f,.64,.36,.9)
    raam(f,-.32,-.15,3.32,.3,.44,'Witsteen',3)
    kapel(f,.64,0.,.06,3.1,.64,.5,.44,'Baksteen licht','Leien',3)
    f.block(-.32,-.17,1.06,1.34,.08,.06,'Witsteen')
    for z in (2.08,3.05):
        f.block(-.32,-.16,z,1.3,.06,.05,'Witsteen')


def engel():
    """Nr 8, the masons' hall, with an angel on its gable."""
    m, w = 'Balegemse steen', 2.18
    f = romp(-7.18,-5.,3.5,m,'Leien',1.5,rook=((-.4,3.6),))
    ramen(f,2.1,5,((.5,.27,.72),(1.52,.27,.74),(2.55,.27,.72)),'Witsteen',skip=((0,2),))
    poort(f,0,.34,1.16)
    bordes(f,0,6,.5,-1)
    for z in (.42,1.44,2.47):
        for i in range(6):
            f.vertical((i/5-.5)*2.1,-.02,z,z+.94,.042,m,n=6)
    band(f,w,(1.38,2.41,3.44),m,.13,.09)
    for u,z in krul(f,((1.09,3.48),(.74,4.02),(.4,4.52)),5.12,-.06,.18,m):
        pinakel(f,u,.02,z,.34,m,.08)
    for u in (-.42,0.,.42):
        raam(f,u,-.06,3.62,.24,.42,'Witsteen',2)
    raam(f,0,-.06,4.32,.22,.36,'Witsteen',2)
    for u,z in ((-.21,3.6),(.21,3.6),(-.66,3.6),(.66,3.6),(-.24,4.2),(.24,4.2)):
        beeld(f,u,-.13,z,.36,m)
    f.block(0,-.08,4.12,.98,.1,.05,m)
    beeld(f,0,.02,5.1,.42,'Goud')
    for s in (-1,1):
        f.face([(0,.05,5.3),(s*.17,.06,5.5),(s*.13,.06,5.26)][::s],'Goud')


def korenmeters():
    """Nr 9, the first hall of the grain measurers."""
    f = romp(-4.9,-2.96,3.15,'Baksteen donker','Leien',1.62,rook=((-.3,2.4),))
    ramen(f,1.84,4,((.42,.28,.62),(1.38,.28,.64),(2.32,.28,.6)),skip=((0,1),))
    poort(f,-.23,.32,1.04)
    bordes(f,-.23,5,.46,-1)
    band(f,1.94,(1.26,2.22,3.1))
    trapgevel(f,1.94,3.15,1.68,6,-.04,.18,'Baksteen donker','Witsteen')
    for u in (-.28,.28):
        raam(f,u,-.04,3.36,.26,.46,'Witsteen',3)
    raam(f,0,-.04,4.08,.24,.34,'Witsteen',3)


def spijker():
    """Nr 10, the grain store of about 1200, in grey stone from Tournai."""
    m, w = 'Doornikse steen', 3.
    f = romp(-2.9,.1,3.1,m,'Pannen',2.,rook=((-.55,1.9),(-.55,4.1)))
    licht = 'Lichtgrijs'
    for i in range(5):
        u = (i-2)*.57
        rondboog(f,u,.06,.36,.86,'Eik' if i == 2 else 'reveal' if i%2 else 'honey',licht)
    for i in range(7):
        rondboog(f,(i-3)*.41,1.2,.24,.66,('smoke','cool','honey','smoke','cool')[i%5],licht)
    for i in range(5):
        u = (i-2)*.57
        archivolt(f,u,-.045,2.6,.23,.23,.04,.045,licht,6)
        for s in (-1,1):
            raam(f,u+s*.1,0,2.14,.13,.46,licht,1)
    band(f,w,(1.06,1.14,1.96,2.06,2.94,3.08),licht,.09,.045)
    trapgevel(f,w,3.1,2.1,5,-.05,.22,m,licht,.05)
    for u in (-.66,0.,.66):
        for s in (-1,1):
            raam(f,u+s*.1,-.05,3.36,.13,.44,licht,1)
    for s in (-1,1):
        raam(f,s*.12,-.05,4.16,.15,.42,licht,1)
    for z,b in ((3.98,2.0),(4.76,1.2)):
        f.block(0,-.06,z,b,.08,.045,licht)
    for i in range(9):
        f.vertical((i/8-.5)*2.7,-.42,0.,.42,.018,'Gietijzer',n=4)
    f.block(0,-.42,.4,2.74,.025,.025,'Gietijzer')


def tolhuisje():
    """Nr 11, the narrow toll house."""
    f = romp(.14,1.2,1.75,'Baksteen licht','Pannen',.95,l=4.4)
    ramen(f,.98,2,((.98,.27,.5),))
    poort(f,.2,.28,.7)
    raam(f,-.24,0,.26,.28,.44,'Witsteen',3)
    band(f,1.06,(.86,1.7))
    trapgevel(f,1.06,1.75,1.02,4,-.04,.16,'Baksteen licht','Witsteen')
    raam(f,0,-.04,1.96,.22,.36,'Witsteen',2)


def tweede_korenmeters():
    """Nr 12, the grain measurers' second hall of 1698."""
    m, w = 'Baksteen', 2.86
    f = romp(1.24,4.1,3.2,m,'Pannen donker',2.05,rook=((-.5,2.2),(-.5,4.)))
    ramen(f,2.72,6,((.36,.27,.68),(1.34,.27,.7),(2.32,.27,.62)),skip=((0,2),))
    poort(f,-.23,.32,1.02)
    band(f,w,(1.2,2.18,3.14))
    for s in (-1,1):
        for j in range(8):
            f.block(s*(w/2-(.08 if j%2 else .06)),-.012,.3+.38*j,.16 if j%2 else .12,.05,.16,'Witsteen')
    for z in (1.26,2.24):
        for i in range(5):
            schijf(f,((i+1)/6-.5)*2.72,-.02,z-.17,.08,'Witsteen',8,.6)
    trapgevel(f,w,3.2,1.86,5,-.05,.2,m,'Witsteen',.05)
    polygon(f,[(-.34,5.04),(.34,5.04),(.24,5.24),(0,5.32),(-.24,5.24)],-.08,.26,'Witsteen')
    for u in (-.72,-.24,.24,.72):
        raam(f,u,-.05,3.42,.26,.5,'Witsteen',3)
    schijf(f,0,-.062,4.42,.27,'Witsteen',14,.72)
    schijf(f,0,-.074,4.42,.2,'smoke',14,.72)
    for s in (-1,1):
        schijf(f,s*.5,-.062,4.3,.1,'Witsteen',8,.6)
        beeld(f,s*1.32,.04,3.62,.3)


def schippers():
    """Nr 14, the hall of the free boatmen, 1531, in the Gothic of Brabant."""
    m, w = 'Balegemse steen', 2.72
    f = romp(4.13,6.85,3.4,m,'Leien',2.,rook=((-.45,3.2),))
    for i in range(6):
        u = ((i+.5)/6-.5)*2.6
        for z,h in ((.42,.78),(1.5,.82),(2.56,.7)):
            if z > 1. or i != 3:
                galm(f,u,0,z,.3,h,paint.choice(ruiten),'Witsteen',1)
    for i in range(7):
        f.block((i/6-.5)*2.6,-.03,1.7,.05,.07,3.3,m)
    for z in (1.36,2.44):
        f.block(0,-.03,z-.06,w,.1,.05,m)
        f.block(0,-.03,z+.08,w,.1,.04,m)
        for i in range(18):
            f.block((i/17-.5)*2.6,-.03,z+.01,.03,.06,.1,'Witsteen')
    poort(f,.22,.34,1.02,rand=m)
    f.tube((.02,-.1,1.2),(.42,-.1,1.2),.045,'Brons',n=5)
    f.vertical(.22,-.1,1.2,1.52,.012,'Brons',n=4)
    f.face([(.1,-.11,1.27),(.36,-.11,1.27),(.31,-.11,1.46),(.13,-.11,1.46)],'Zeil')
    band(f,w,(3.36,),m,.14,.1)
    for u,z in krul(f,((1.36,3.4),(1.,3.92),(.64,4.44),(.3,4.94)),5.5,-.06,.18,m,voet=.14):
        pinakel(f,u,.02,z,.44,m,.09)
    pinakel(f,0,.02,5.46,.4,m,.09)
    for u,z,r in ((-.66,3.72,.13),(.66,3.72,.13),(-.34,4.5,.1),(.34,4.5,.1),(0.,4.86,.13)):
        schijf(f,u,-.068,z,r+.035,'Witsteen',12)
        schijf(f,u,-.078,z,r,'smoke',12)
    for u in (-.28,0.,.28):
        galm(f,u,-.06,3.6,.2,.62,paint.choice(ruiten),'Witsteen')


def postgebouw():
    """The back of the former post office, with its tower on the corner of St Michael's Bridge."""
    m = 'Poststeen'
    f = romp(7.45,10.6,3.3,m,'Leien',2.1,4.6,True)
    for i in range(6):
        u = ((i+.5)/6-.5)*2.9
        galm(f,u,0,.34,.32,.84,paint.choice(ruiten),'Witsteen',1)
        raam(f,u,0,1.5,.3,.66,'Witsteen',3)
        raam(f,u,0,2.46,.3,.56,'Witsteen',3)
    band(f,3.15,(1.36,2.34,3.24),'Arduin')
    for u in (-.62,.42):
        kapel(f,u,0.,.03,3.3,.91,.86,.66,m,'Leien',4)
    t = Plot(f,-1.5,.12)
    lathe(t,0,0,[(0,.36),(3.9,.36),(3.94,.42),(4.06,.42)],m,10)
    lathe(t,0,0,[(4.06,.44),(4.5,.3),(5.3,.02)],'Leien',10)
    for z in (.6,1.7,2.7):
        raam(t,0,-.36,z,.16,.5,'Witsteen',1)
    t = Plot(f,1.2,1.6)
    t.block(0,0,2.95,1.06,1.06,5.9,m)
    for z in (3.5,4.3,5.86):
        t.block(0,0,z,1.18,1.18,.08,'Arduin')
    for k in (0,1,3):
        s = Plot(t,0,0,0,k*pi/2)
        klok(s,0,-.55,4.98,.32)
        for u in (-.24,.24):
            galm(s,u,-.53,3.62,.2,.56,'reveal','Witsteen')
        polygon(s,[(-.4,5.9),(.4,5.9),(0,6.6)],-.56,.1,m)
    for i in (-1,1):
        for j in (-1,1):
            pinakel(t,i*.52,j*.52,5.9,.9,m,.14)
    lathe(t,0,0,[(5.9,.7),(6.5,.52),(8.2,.03)],'Leien',4,pi/4)
    t.vertical(0,0,8.15,8.6,.02,'Goud',n=4)


for bouw in (middelhuis,maagdeken,engel,korenmeters,spijker,tolhuisje,tweede_korenmeters,schippers,postgebouw):
    bouw()
p.draw('Graslei',0,0,0)


group('12  •  Bruggen')
def balk(q, a, b, w, h, m):
    """A bar from a to b with level sides, w wide and h high."""
    (x,y,z),(X,Y,Z) = a, b
    L = hypot(X-x,Y-y)
    r = Plot(q,x,y,z,atan2(Y-y,X-x))
    r.add([(u,v,(Z-z)*u/L+t) for t in (-h/2,h/2) for v in (-w/2,w/2) for u in (0.,L)],
          [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)


def brug(p, a, b, w, bogen, hoog, laag, steen, ijzer=False, posten=9):
    """A bridge from the far bank a to the near bank b. bogen: (middle, half span) of its arches."""
    L = hypot(b[0]-a[0],b[1]-a[1])
    q = Plot(p,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,atan2(b[1]-a[1],b[0]-a[0]))
    diep, voet = water_level-.3, water_level+.22

    def dek(u):
        return laag+(hoog-laag)*(1-(2*u/L)**2)

    def welf(u, c, r):
        return voet+(dek(c)-.2-voet)*sqrt(max(0.,1-((u-c)/r)**2))
    grid = {-L/2:None, L/2:None}
    for c,r in bogen:
        grid.update({c+r*cos(pi*i/12):None for i in range(13)})
        for s in (-1,1):
            e = [(c+s*r,-w/2,diep),(c+s*r,w/2,diep),(c+s*r,w/2,voet),(c+s*r,-w/2,voet)]
            q.face(e if s < 0 else e[::-1],steen)
        for i in range(12):
            t, T = pi*i/12, pi*(i+1)/12
            h = dek(c)-.2-voet
            q.face([(c+R*cos(k),-w/2-.03,voet+H*sin(k)) for R,H,k in ((r,h,t),(r+.13,h+.13,t),(r+.13,h+.13,T),(r,h,T))],'Witsteen')
    us = sorted(grid)
    for s,t in zip(us,us[1:]):
        boog = next(((c,r) for c,r in bogen if abs((s+t)/2-c) < r),None)
        S, T = (welf(s,*boog),welf(t,*boog)) if boog else (diep,diep)
        q.face([(s,-w/2,dek(s)),(t,-w/2,dek(t)),(t,w/2,dek(t)),(s,w/2,dek(s))],'Kassei')
        q.face([(s,-w/2,S),(t,-w/2,T),(t,-w/2,dek(t)),(s,-w/2,dek(s))],steen)
        q.face([(t,w/2,T),(s,w/2,S),(s,w/2,dek(s)),(t,w/2,dek(t))],steen)
        if boog:
            q.face([(s,w/2,S),(t,w/2,T),(t,-w/2,T),(s,-w/2,S)],steen)
    stap = L/(posten-1)
    for s in (-1,1):
        v = s*(w/2-.07)
        for i in range(posten):
            u = -L/2+stap*i
            if ijzer:
                q.vertical(u,v,dek(u),dek(u)+.42,.03,'Gietijzer',n=5)
            else:
                q.block(u,v,dek(u)+.2,.2,.2,.44,'Witsteen')
                q.block(u,v,dek(u)+.44,.26,.26,.05,'Witsteen')
            if i == posten-1:
                break
            t = u+stap
            for z,b,h in ((.38,.05,.03),(.2,.03,.02)) if ijzer else ((.04,.16,.08),(.36,.17,.07)):
                balk(q,(u,v,dek(u)+z),(t,v,dek(t)+z),b,h,'Gietijzer' if ijzer else 'Witsteen')
            n = 7 if ijzer else round(stap/.2)
            for j in range(1,n):
                e = u+stap*j/n
                k = dek(u)+(dek(t)-dek(u))*j/n
                q.block(e,v,k+.2,.02 if ijzer else .08,.02 if ijzer else .08,.32,'Gietijzer' if ijzer else 'Witsteen')
    for s in (-1,1):
        # The road runs down to the quay.
        q.face([(s*L/2,-s*w/2,laag),(s*(L/2+1.6),-s*w/2,.012),(s*(L/2+1.6),s*w/2,.012),(s*L/2,s*w/2,laag)],'Kassei')
        for v in (-w/2,w/2):
            e = [(s*L/2,v,0.),(s*(L/2+1.6),v,0.),(s*L/2,v,laag)]
            q.face(e if s*v < 0 else e[::-1],steen)
    return q, dek


p = city_parts()
q_brug, dek_brug = q, dek = brug(p,(9.47,3.3),(16.73,-10.7),3.2,((0.,2.35),(-4.7,1.75),(4.7,1.75)),1.2,.42,'Poststeen')
for u in (-2.65,2.65):
    lathe(q,u,-1.6,[(water_level-.3,.34),(.42,.34),(.5,.4),(.6,.4),(.8,.05)],'Witsteen',10)
    for v in (-1.53,1.53):
        lantaarn(q,u,v,dek(u)+.46,.86,2)
        lichten.append((q.point(u,v,dek(u)+1.36),1.4))
# St Michael and the dragon on the lantern in the middle.
t = Plot(q,0,-1.53,dek(0)+.4)
t.block(0,0,.2,.5,.44,.4,'Witsteen')
lathe(t,0,0,[(.4,.13),(.5,.09),(1.1,.06),(1.2,.12),(1.26,.12)],'Brons',8)
for i in range(4):
    a = i*pi/2+pi/4
    t.tube((0,0,.96),(.3*cos(a),.3*sin(a),1.),.022,'Brons',n=4)
    lathe(t,.3*cos(a),.3*sin(a),[(.8,.04),(.98,.08)],'opal',6)
    lathe(t,.3*cos(a),.3*sin(a),[(.98,.09),(1.08,.015)],'Brons',6)
beeld(t,0,0,1.26,.74,'Brons')
for s in (-1,1):
    vleugel = [(s*.04,.05,1.66),(s*.2,.08,1.86),(s*.4,.09,2.22),(s*.36,.09,1.8),(s*.2,.08,1.5)]
    t.face(vleugel[::-s],'Brons')
    t.face([(u,v+.012,w) for u,v,w in vleugel[::s]],'Brons')
t.tube((.12,-.06,1.7),(.36,-.12,2.3),.018,'Goud',n=4)
lichten.append((q.point(0,-1.6,dek(0)+1.7),1.6))
p.draw('Sint-Michielsbrug',0,0,0)
p = city_parts()
q_gras, dek_gras = brug(p,(-17.45,-4.6),(-12.55,-21.6),2.5,((0.,5.2),),.62,.3,'Arduin',True,13)
p.draw('Grasbrug',0,0,0)


group('13  •  Korenlei')
def huis(p, x, d, z, w, l, h, lagen, muur, dak, turn=0., stijl='trap', rise=None, *, assen=None, fijn=1, lijst='Witsteen',
         kapellen=0, schouwen=1, winkel=False):
    """A town house, w x l on plan and h to the eaves. Its front looks towards -v."""
    q = Plot(p,x,d,z,turn)
    s, a, b = h/lagen, w/2, l/2
    assen = assen or max(2,round(w/(.8*s)))
    q.block(0,0,h/2,w,l,h,muur)
    for side,facing in enumerate((cos(turn),-sin(turn),-cos(turn),sin(turn))):
        if facing < .08:
            continue
        span, out = (l,a) if side%2 else (w,b)
        n = max(1,round(span*assen/w)) if side%2 else assen
        f, t = Plot(q,0,0,0,side*pi/2), span/n
        for j in range(lagen):
            for i in range(n):
                u = (i+.5)*t-span/2
                if winkel and j == side == 0:
                    raam(f,u,-out,.06,.74*t,.66*s,lijst,1,paint.choice(('honey','amber','cool','honey','smoke')))
                else:
                    raam(f,u,-out,(j+.24)*s,min(.44*t,.4*s),.54*s,lijst,fijn if side == 0 else 1)
        f.block(0,-out,.04,span+.02,.05,.08,'Arduin')
    if stijl in ('trap','klok','punt'):
        rise = rise or .74*w
        k = 0.
        if stijl == 'punt':
            zadel(q,0,0,w,l+.1,h,rise,dak,muur,.07)
        else:
            zadel(q,0,0,w,l-.3,h,rise,dak,None,.05)
            for y in (-b,b-.18):
                if stijl == 'trap':
                    trapgevel(q,w,h,rise,5 if w > 2.3 else 4,y,.18,muur,lijst)
                else:
                    klokgevel(q,w,h,rise,y,.18,muur,lijst)
        for u,v in ((-.2*w,.1),(.2*w,.1),(0,.48)):
            raam(q,u,-b-(.05 if stijl == 'punt' else 0.),h+v*rise,.28*s,.42*s,lijst,fijn)
        top = h+.4*rise
    elif stijl == 'schild':
        rise = rise or .46*l
        k, o, e = 2*rise/l, .08, max(.02,a-.8*b)
        voet = [(-a-o,-b-o),(a+o,-b-o),(a+o,b+o),(-a-o,b+o)]
        rings(q,[[(u,v,h-.06) for u,v in voet],[(u,v,h) for u,v in voet],
                 [(-e,-.01,h+rise),(e,-.01,h+rise),(e,.01,h+rise),(-e,.01,h+rise)]],dak)
        top = h+rise
    else:
        rise = rise or .5*l
        k = 2*rise/l
        zadel(q,0,0,l,w,h,rise,dak,muur,.08,pi/2)
        top = h+rise
    q.block(0,0,h-.04,w+.08,l+.08,.08,lijst)
    ruim = 2*a-1.2*b if stijl == 'schild' else .92*w
    if ruim < 1.3:
        kapellen = min(1,kapellen)
    for i in range(kapellen if k else 0):
        r = min(.52*s,.6*w/kapellen)
        kapel(q,((i+.5)/kapellen-.5)*ruim,-b,.2*b,h,k,r,.44*s,muur,dak)
    if k and not kapellen and fijn > 1:
        # Skylights lie on the slope.
        for u in paint.sample((-.34,-.1,.15,.36),2):
            t, n = b*paint.uniform(.36,.58), hypot(k,1.)
            for o,m,j in ((.02,'Gietijzer',.16),(.034,paint.choice(('cool','cool','honey')),.125)):
                q.face([(u*w+i*j,-b+t+e*1.3*j/n-o*k/n,h+k*(t+e*1.3*j/n)+o/n) for i,e in ((-1,-1),(1,-1),(1,1),(-1,1))],m)
    for i in range(schouwen):
        if k:
            u = (.13 if i else -.1) if stijl == 'schild' else (.3 if i else -.36)
            schouw(q,u*w*paint.uniform(.85,1.1),paint.uniform(.02,.12)*l,h,top+paint.uniform(.2,.42)*s)
        else:
            schouw(q,(-.2 if i else .2)*w,paint.uniform(-.1,.34)*l,h,h+rise*.6+.62*s)


def rij(name, seed, x0, x1, line, w=(2.2,3.2), l=(4.2,5.2), h=(2.,2.7), *, stijlen=('trap','trap','lijst'), skip=None, fijn=1,
        winkel=False, bouwen=0., vrij=()):
    """Houses side by side along the curve d = line(x), from x0 towards x1."""
    r, p = Random(seed), city_parts()
    x, way, last = x0, 1 if x1 > x0 else -1, (None,None)
    while way*(x1-x) > 0:
        k, m, e = r.uniform(*w), r.uniform(*l), r.uniform(*h)
        t = atan2(line(x+way*1.3+.3)-line(x+way*1.3-.3),.6)
        a = x+way*k/2*cos(t)
        b = line(a)
        if (skip and skip(a,b,k)) or not plots.fits(a,b,.84*k,.84*m,t):
            x += way*.3
            continue
        x += way*k*cos(t)
        plots.reserve(a,b,k,m,t,fixed=True)
        b += r.uniform(-.25,.25)
        stijl = r.choice(stijlen)
        last = r.choice([q for q in muren if q != last[0]]), r.choice([q for q in daken if q != last[1]])
        huis(p,a,b,0.,k,m,e,max(2,round(e/.78)),*last,t,stijl,fijn=fijn,winkel=winkel,
             kapellen=r.choice((0,1,2,2)) if stijl in ('lijst','schild') else 0,schouwen=r.choice((1,1,2)))
        if r.random() < bouwen:
            # A lower wing reaches into the yard.
            n, o = r.uniform(1.2,1.7), r.uniform(1.3,1.9)
            u, v = r.uniform(-.5,.5)*(k-n), -(m+o)/2
            u, v = a+u*cos(t)-v*sin(t), b+u*sin(t)+v*cos(t)
            if all(hypot(u-i,v-j) > 1.75 for i,j,_ in vrij):
                huis(p,u,v,0.,n,o+.06,e*r.uniform(.5,.7),2,r.choice(muren),r.choice(daken),t,'punt',r.uniform(.6,.85),
                     assen=2,schouwen=r.choice((0,1)),fijn=fijn)
    p.draw(name,0,0,0)


def rang(k):
    """The rows behind the Korenlei: yards and lanes by turns."""
    return lambda x: near(x)-(7.7,16.,24.8,33.2,42.,50.4)[k]


def open_plein(x, d, k):
    """The lanes and squares that stay free of houses."""
    return (abs(x-steeg(d)) < 1.2+k/2 or (d > -31. and -6.2 < x+.17*(d+24) < 3.4) or (x > 14.6-k/2 and d > -33.)
            or (abs(x+12.2) < 1.2+k/2 and d > -36.) or (x < -14.6 and d > -36.))


def schip(p, x, d, z, k=1.):
    """A gilded ship as a weather vane."""
    q = Plot(p,x,d,z,.2,k)
    q.vertical(0,0,0,.8,.018,'Gietijzer',n=4)
    polygon(q,[(-.2,.34),(.2,.34),(.32,.5),(.2,.44),(-.18,.44),(-.32,.54)],-.05,.1,'Goud')
    for u,h in ((-.12,.26),(.08,.3)):
        q.face([(u-.09,0,.5),(u+.09,0,.5),(u+.07,0,.5+h),(u-.07,0,.5+h)],'Goud')
        q.face([(u+.09,.004,.5),(u-.09,.004,.5),(u-.07,.004,.5+h),(u+.07,.004,.5+h)],'Goud')


def hek(p, edge, x0, x1, o):
    """An iron railing o metres from the edge of a quay."""
    n = round(abs(x1-x0)/.8)
    q = [(*langs(edge,x0+(x1-x0)*i/n,o)[:2],0.) for i in range(n+1)]
    for x,d,_ in q:
        p.vertical(x,d,0.,.4,.022,'Gietijzer',n=5)
    for a,b in zip(q,q[1:]):
        for z in (.18,.38):
            balk(p,(*a[:2],z),(*b[:2],z),.022,.022,'Gietijzer')


tuin = [-14.7-.8*i for i in range(19)][::-1]
p = city_parts()
ribbon(p,tuin,lambda x: near(x)-12.6,lambda x: near(x)-2.2,.02,'Gras',3)
p.draw('Continuous park',0,0,0)
p = city_parts()
ribbon(p,tuin,lambda x: near(x)-7.3-.9*sin(.5*x),lambda x: near(x)-6.5-.9*sin(.5*x),.035,'Voetpad')
for x in (-16.6,-22.6):
    ribbon(p,[x-.4,x+.4],lambda x: near(x)-12.6,lambda x: near(x)-2.2,.04,'Voetpad',4)
p.draw('Towpath',0,0,0)
p = city_parts()
hek(p,near,-29.,-13.8,-.55)
hek(p,far,-29.,-18.6,.5)
hek(p,far,12.,34.,.5)
hek(p,near,18.4,34.,-.5)
for x,o in ((-15.6,5.9),(-18.6,7.8),(-20.4,6.6),(-24.6,8.3)):
    q = Plot(p,*langs(near,x,-o)[:2],0.,.3)
    q.block(0,0,.13,.6,.2,.03,'Eik')
    q.block(0,.1,.24,.6,.03,.14,'Eik')
    for i in (-1,1):
        q.block(i*.24,0,.06,.04,.18,.12,'Gietijzer')
p.draw('Appelbrugparkje',0,0,0)

kerk = 21.2, -20.4, .15
plots.reserve(*kerk[:2],7.4,17.6,kerk[2],fixed=True)
hoven = []
for k in (0,2,4):
    for i in range(13):
        x = -27.+4.4*i+paint.uniform(-1.1,1.1)
        if abs(x-steeg(rang(k)(x)-4.2)) > 1.9 and not (k == 0 and (x < -13.2 or x > 14.)):
            hoven.append((x,rang(k)(x)-4.2+paint.uniform(-.2,.2),paint.uniform(3.7,4.6)))
p = city_parts()
x, d = 5.3, near(5.3)-7.9
huis(p,x,d,0.,2.9,5.,2.7,3,'Roze','Leien',heading,'klok',2.1,assen=4,fijn=2)
schip(p,*Plot(None,x,d,0.,heading).point(0,-2.4)[:2],4.98,1.3)
p.draw('Onvrije Schippers',0,0,0)
plots.reserve(x,d,2.9,5.,heading,fixed=True)
for k in range(6):
    maat = dict(w=(2.2,3.3),l=(3.8,4.6) if k%2 else (4.2,5.1),h=(1.9,2.5) if k == 0 else (2.,2.8),
                skip=open_plein,fijn=2,bouwen=.4,vrij=hoven)
    x = steeg(rang(k)(0.))+1.2
    if k < 5:
        rij(f'Korenlei {k}',700+k,x,-30.,rang(k),**maat,
            stijlen=('trap','trap','klok','lijst','punt') if k < 2 else ('trap','lijst','trap','schild','punt','lijst'))
    rij(f'Korenlei {k} zuid',760+k,x,30.,rang(k),**maat,
        stijlen=('trap','lijst','trap','klok','trap') if k < 2 else ('lijst','trap','punt','trap','schild'))


group('14  •  Sint-Michiel')
def michiel():
    """Sint-Michielskerk. Its west tower was never finished and ends flat."""
    p = city_parts()
    q, m = Plot(p,*kerk[:2],0.,kerk[2]), 'Balegemse steen'
    t = Plot(q,0,-6.6)
    t.block(0,0,2.6,2.7,2.5,5.2,m)
    for i in (-1,1):
        for j in (-1,1):
            for z0,z1,b in ((0.,1.9,.62),(1.9,3.7,.5),(3.7,5.1,.38)):
                t.block(i*1.3,j*1.2,(z0+z1)/2,b,b,z1-z0,m)
                t.block(i*1.3,j*1.2,z1+.03,b+.08,b+.08,.08,'Witsteen')
    for z in (1.9,3.7,5.16):
        t.block(0,0,z,2.9,2.7,.1,'Witsteen')
    t.block(0,0,5.23,2.5,2.3,.06,'Leien licht')
    kantelen(t,2.8,2.6,5.2,7,'Witsteen',.24)
    galm(t,0,-1.25,0.,.8,1.5,'Eik','Witsteen',1)
    galm(t,0,-1.25,2.05,1.,1.5,'cool','Witsteen',3)
    for k in (0,3):
        f, o = Plot(t,0,0,0,k*pi/2), 1.35 if k else 1.25
        for u in (-.45,.45):
            galm(f,u,-o,3.85,.5,1.12,'reveal','Witsteen',1)
    q.block(0,1.4,1.75,2.1,13.6,3.5,m)
    zadel(q,0,1.4,2.1,13.6,3.5,1.35,'Leien',m)
    for s in (-1,1):
        beuk(q,s,1.05,1.,-5.3,6.4,2.,2.7,m,'Leien')
        for i in range(6):
            v = -4.4+1.75*i
            if i == 4:
                continue
            q.block(s*2.4,v,1.,.9,1.5,2.,m)
            zadel(q,s*2.4,v,1.5,1.0,2.,.8,'Leien',m,.05,pi/2)
            f = Plot(q,0,0,0,s*pi/2)
            galm(f,s*v,-2.86,.45,.8,1.6,'cool' if i%2 else 'honey','Witsteen',2)
            q.block(s*2.75,v-.87,.95,.5,.2,1.9,m)
            galm(f,s*v,-1.06,2.78,.6,.66,'cool','Witsteen',1)
    q.block(0,2.6,1.75,6.2,1.9,3.5,m)
    zadel(q,0,2.6,1.9,6.2,3.5,1.25,'Leien',m,.05,pi/2)
    for s in (-1,1):
        f = Plot(q,0,2.6,0.,s*pi/2)
        trapgevel(f,1.9,3.5,1.35,5,-3.16,.2,m,'Witsteen')
        galm(f,0,-3.12,.9,1.1,2.4,'cool','Witsteen',3)
        for v in (-.95,.95):
            lathe(f,v,-3.05,[(0,.2),(3.9,.2),(3.95,.25),(4.9,.02)],m,8)
        for u in (1.7,2.6):
            galm(q,s*u,1.63,2.6,.4,.7,'cool','Witsteen')
    lathe(q,0,8.2,[(0,1.05),(3.5,1.05)],m,8,pi/8)
    lathe(q,0,8.2,[(3.46,1.15),(4.85,.03)],'Leien',8,pi/8)
    lathe(q,0,2.6,[(4.6,.24),(5.4,.24),(5.45,.3),(6.6,.02)],'Leien',8)
    q.vertical(0,2.6,6.5,6.9,.02,'Goud',n=4)
    p.draw('Sint-Michielskerk',0,0,0)


michiel()


group('15  •  Vleeshuis en oevers')
def vleeshuis(p, x, d, turn):
    """The butchers' hall of 1407 under its long roof, with stalls along the wall."""
    q, m = Plot(p,x,d,0.,turn), 'Balegemse steen'
    q.block(0,0,.8,8.4,2.7,1.6,m)
    zadel(q,0,0,2.7,8.4,1.6,2.3,'Leien',m,.07,pi/2)
    for s in (-1,1):
        f = Plot(q,0,0,0,s*pi/2)
        trapgevel(f,2.7,1.6,2.35,8,-4.28,.2,m,'Witsteen')
        for u in (-.5,.5):
            raam(f,u,-4.28,1.9,.32,.6,'Witsteen',3)
        raam(f,0,-4.28,2.85,.28,.5,'Witsteen',2)
    for i in range(9):
        raam(q,(i-4)*.88,-1.35,.86,.34,.56,'Witsteen',3)
    for i in range(5):
        kapel(q,(i-2)*1.62,-1.35,.12,1.6,1.7,.62,.5,m,'Leien',3)
    for i in range(4):
        kapel(q,(i-1.5)*1.62,-1.35,.74,1.6,1.7,.32,.26,'Eik','Leien')
    q.block(0,-1.6,.32,7.9,.55,.64,'Witkalk')
    q.face([(-4.,-1.96,.6),(4.,-1.96,.6),(4.,-1.34,.86),(-4.,-1.34,.86)],'Pannen oud')
    for i in range(9):
        raam(q,(i-4)*.86,-1.88,.12,.46,.4,'Eik',1,paint.choice(('honey','amber','cool')))


p = city_parts()
vleeshuis(p,-22.4,3.5,-.69)
plots.reserve(-22.4,3.5,8.8,3.4,-.69,fixed=True)
for u,w,h,muur,dak,stijl,k in ((-12.22-1.35,2.6,2.7,'Witkalk','Pannen','trap',0),(-16.05,2.2,2.5,'Crème','Leien','lijst',2)):
    x, d, _ = op(None).point(u,2.4)
    huis(p,x,d,0.,w,4.8,h,3,muur,dak,heading,stijl,assen=3,fijn=2,winkel=True,kapellen=k)
    plots.reserve(x,d,w,4.8,heading,fixed=True)
p.draw('Groentenmarkt',0,0,0)
p = city_parts()
x = 12.7
d, t = far(x)+5.3, .5
huis(p,x,d,0.,2.9,4.8,2.6,3,'Poststeen','Leien',t,'trap',2.,assen=4,fijn=2,winkel=True)
q = Plot(p,x,d,0.,t)
lathe(q,-1.45,-2.4,[(1.,.06),(1.3,.36),(3.3,.36),(3.36,.42),(3.46,.42)],'Poststeen',10)
lathe(q,-1.45,-2.4,[(3.46,.42),(3.8,.3),(4.9,.02)],'Leien',10)
for z in (1.5,2.4):
    for a in (-.9,-.1,.7):
        raam(Plot(q,-1.45,-2.4,0.,a),0,-.35,z,.17,.5,'Witsteen',1)
p.draw('Sint-Michielshelling',0,0,0)
plots.reserve(x,d,3.2,5.4,t,fixed=True)
rij('Kraanlei',811,-28.2,-40.,lambda x: far(x)+4.2,(2.,2.8),(4.,4.6),(2.1,2.7),stijlen=('trap','klok','trap','lijst'),fijn=2,winkel=True)
rij('Predikherenlei',812,14.2,38.,lambda x: far(x)+5.3,(2.1,2.9),(4.2,4.8),(1.9,2.6),stijlen=('trap','lijst','trap','klok'),fijn=2,
    winkel=True)


group('16  •  Drie torens')
def niklaas():
    """Sint-Niklaaskerk. The crossing tower stands between four stair turrets and serves as a lantern."""
    b, m, licht = city_parts(), 'Blauwe steen', 'Toren licht'
    for v0,v1 in ((-5.3,-.8),(.8,4.8)):
        b.block(0,(v0+v1)/2,1.6,1.7,v1-v0,3.2,m)
        zadel(b,0,(v0+v1)/2,1.7,v1-v0,3.2,1.15,'Leien',m)
        for s in (-1,1):
            beuk(b,s,.85,.8,v0+.1,v1,1.55,2.25,m,'Leien')
    f = Plot(b,0,-5.3)
    polygon(f,[(-.98,0),(.98,0),(.98,3.3),(0,4.55),(-.98,3.3)],-.12,.24,m)
    galm(f,0,-.12,0.,.46,.9,'Eik',licht,1)
    galm(f,0,-.12,1.25,.95,1.9,'cool',licht,3)
    galm(f,0,-.12,3.42,.2,.5,'reveal',licht)
    for s in (-1,1):
        lathe(f,s*1.02,-.02,[(0,.21),(3.8,.21),(3.84,.26),(3.92,.26)],m,8)
        lathe(f,s*1.02,-.02,[(3.92,.26),(4.95,.01)],'Leien licht',8)
        galm(f,s*1.38,.08,.4,.34,.8,'cool',licht)
    f = Plot(b,0,0,0,-pi/2)
    for v in (-4.65,-3.7,-2.75,-1.8,1.6,2.6,3.6):
        galm(f,-v,-1.65,.5,.42,.85,'cool',licht)
        galm(f,-v,-.85,2.36,.36,.72,'cool' if v < 0 else 'honey',licht)
        b.block(-1.74,v-.47,.8,.16,.12,1.6,m)
    b.block(0,0,1.6,4.9,1.7,3.2,m)
    zadel(b,0,0,1.7,4.9,3.2,1.15,'Leien',m,.05,pi/2)
    for s in (-1,1):
        t = Plot(b,0,0,0,s*pi/2)
        polygon(t,[(-.92,0),(.92,0),(.92,3.25),(0,4.5),(-.92,3.25)],-2.54,.2,m)
        galm(t,0,-2.54,1.,.95,2.1,'cool',licht,3)
        for v in (-.9,.9):
            lathe(t,v,-2.48,[(0,.17),(3.7,.17),(3.74,.21)],m,8)
            lathe(t,v,-2.48,[(3.74,.22),(4.7,.01)],'Leien licht',8)
        galm(b,s*2.05,-.85,2.3,.3,.75,'cool',licht)
    b.block(0,0,5.6,1.66,1.66,4.8,m)
    for z in (4.42,5.86,7.96):
        b.block(0,0,z,1.8,1.8,.09,licht)
    for k in (0,1,3):
        t = Plot(b,0,0,0,k*pi/2)
        for u in (-.42,-.14,.14,.42):
            galm(t,u,-.83,4.62,.17,1.02,'reveal',licht)
        for u in (-.31,.31):
            galm(t,u,-.83,6.08,.44,1.68,licht,m)
            for s in (-1,1):
                galm(t,u+s*.11,-.845,6.1,.16,1.4,'reveal')
    lathe(b,0,0,[(8.,1.14),(8.08,1.14),(9.3,.02)],'Leien',4,pi/4)
    for i in (-1,1):
        for j in (-1,1):
            lathe(b,i*.84,j*.84,[(3.3,.24),(8.5,.24),(8.54,.3),(8.64,.3)],m,8,pi/8)
            for z in (4.42,5.86,7.3):
                lathe(b,i*.84,j*.84,[(z-.04,.28),(z+.04,.28)],licht,8,pi/8)
            lathe(b,i*.84,j*.84,[(8.64,.3),(9.95,.012)],'Leien licht',8,pi/8)
            b.vertical(i*.84,j*.84,9.9,10.2,.018,'Goud',n=4)
    lathe(b,0,4.8,[(0,.85),(3.2,.85)],m,8,pi/8)
    lathe(b,0,4.8,[(3.16,.93),(4.3,.02)],'Leien',8,pi/8)
    return b


def draak(q, k=1.):
    """The gilded copper dragon that has turned on the Belfry since 1377."""
    d = Plot(q,0,0,0,.35,k)
    lijf = [(-.4,.5,.012),(-.56,.42,.03),(-.6,.24,.04),(-.46,.1,.05),(-.24,.12,.07),(0.,.22,.1),(.14,.32,.08),(.24,.46,.055),(.32,.56,.06),
            (.52,.55,.025)]
    for (x,z,r),(X,Z,R) in zip(lijf,lijf[1:]):
        d.tube((x,0,z),(X,0,Z),r,'Goud',R,n=6)
    d.tube((.34,0,.5),(.48,0,.44),.03,'Goud',.012,n=4)
    d.face([(-.4,.004,.42),(-.28,.004,.58),(-.46,.004,.62)],'Goud')
    d.face([(-.46,0.,.62),(-.28,0.,.58),(-.4,0.,.42)],'Goud')
    for s in (-1,1):
        w = [(.08,.3,.06),(.02,.62,.16),(-.1,.9,.26),(-.16,.66,.24),(-.3,.7,.26),(-.28,.48,.18),(-.38,.42,.16),(-.14,.24,.07)]
        d.face([(x,s*y,z) for x,z,y in w][::s],'Goud')
        d.face([(x,s*y-.006*s,z) for x,z,y in w][::-s],'Goud')
        d.tube((.04,s*.06,.16),(.1,s*.1,-.04),.03,'Goud',n=4)


def belfort():
    """Het Belfort, with the Cloth Hall against its side."""
    b, m, licht = city_parts(), 'Toren grijs', 'Toren licht'
    b.block(0,0,2.6,1.34,1.34,5.2,m)
    for i in (-1,1):
        for j in (-1,1):
            b.block(i*.63,j*.63,2.6,.24,.24,5.2,m)
    for z in (1.,1.95,2.85,3.55,4.35):
        b.block(0,0,z,1.52,1.52,.07,licht)
    frieze(b,0,0,[(5.02,1.4,1.4),(5.18,1.72,1.72),(5.3,1.72,1.72)],licht)
    kantelen(b,1.66,1.66,5.3,6,licht,.17)
    for k in (0,1,3):
        t = Plot(b,0,0,0,k*pi/2)
        for z,h in ((1.12,.68),(2.08,.62),(2.95,.48),(3.68,.52),(4.45,.48)):
            for s in (-1,1):
                galm(t,s*.26,-.67,z,.2,h,'reveal' if z > 3 else 'cool',licht)
        klok(t,0,-.57,6.02,.33)
        for s in (-1,1):
            galm(t,s*.44,-.55,5.62,.13,.68,'reveal',licht)
    b.block(0,0,5.95,1.1,1.1,1.3,m)
    frieze(b,0,0,[(6.52,1.14,1.14),(6.62,1.34,1.34),(6.7,1.34,1.34)],licht)
    for i in (-1,1):
        for j in (-1,1):
            lathe(b,i*.8,j*.8,[(4.85,.06),(5.18,.2),(6.1,.2),(6.14,.25),(6.2,.25)],licht,8,pi/8)
            lathe(b,i*.8,j*.8,[(6.2,.23),(7.15,.01)],licht,8,pi/8)
            lathe(b,i*.55,j*.55,[(6.7,.13),(7.08,.13),(7.1,.16),(7.75,.01)],licht,6)
    lathe(b,0,0,[(6.7,.56),(7.25,.43),(7.28,.5),(7.35,.5),(7.38,.39),(7.8,.27),(7.83,.33),(7.89,.33),(7.92,.24),(8.35,.11),
                 (8.38,.16),(8.43,.16),(8.46,.08),(8.66,.05)],licht,8,pi/8)
    for z,r,w in ((6.78,.5,.22),(7.42,.34,.15),(7.95,.2,.1)):
        for k in range(4):
            t = Plot(b,0,0,0,k*pi/2)
            t.block(0,-r+.02,z+.12,w,.16,.24,licht)
            t.face([(-.3*w,-r-.066,z+.03),(.3*w,-r-.066,z+.03),(.3*w,-r-.066,z+.2),(-.3*w,-r-.066,z+.2)],'reveal')
            lathe(t,0,-r+.02,[(z+.24,.8*w),(z+.24+1.3*w,.01)],licht,4,pi/4)
    draak(Plot(b,0,0,8.6),1.25)
    q = Plot(b,2.45,.35)
    q.block(0,0,1.,3.5,1.9,2.,licht)
    zadel(q,0,0,1.9,3.5,2.,1.55,'Leien',licht,.06,pi/2)
    for s in (-1,1):
        t = Plot(q,0,0,0,s*pi/2)
        trapgevel(t,1.9,2.,1.6,6,-1.8,.16,licht,'Witsteen')
        lathe(q,s*1.72,-.95,[(1.2,.05),(1.5,.15),(2.7,.15),(3.5,.01)],licht,8)
    for i in range(5):
        galm(q,(i-2)*.62,-.95,.75,.36,1.05,'honey' if i%2 else 'cool','Witsteen',1)
        q.block((i-2)*.62-.31,-1.,.95,.08,.12,1.9,licht)
    for i in range(3):
        kapel(q,(i-1)*1.05,-.95,.16,2.,1.63,.5,.36,licht,'Leien',3)
    return b


def baafs():
    """Sint-Baafskathedraal. The top storey is an octagon between four turrets, without a spire."""
    b, m, licht = city_parts(), 'Lede licht', 'Witsteen'
    b.block(0,0,2.35,1.5,1.5,4.7,m)
    for i in (-1,1):
        for j in (-1,1):
            for z0,z1,w in ((0.,1.6,.46),(1.6,3.2,.36),(3.2,4.7,.28)):
                b.block(i*.74,j*.74,(z0+z1)/2,w,w,z1-z0,m)
            lathe(b,i*.72,j*.72,[(4.7,.18),(6.35,.18),(6.4,.24),(6.48,.24)],m,8,pi/8)
            lathe(b,i*.72,j*.72,[(6.48,.23),(7.7,.01)],licht,8,pi/8)
            b.tube((i*.62,j*.62,5.9),(i*.4,j*.4,6.2),.05,m,n=4)
    for z in (1.35,2.45,3.55,4.66):
        b.block(0,0,z,1.66,1.66,.08,licht)
    for k in (0,1,3):
        t = Plot(b,0,0,0,k*pi/2)
        galm(t,0,-.75,1.45,.72,.92,'cool',licht,2)
        for s in (-1,1):
            galm(t,s*.27,-.75,2.56,.32,.88,'cool',licht)
            galm(t,s*.27,-.75,3.66,.32,.9,'reveal',licht)
    galm(b,0,-.75,0.,.56,1.1,'Eik',licht,1)
    lathe(b,0,0,[(4.7,.68),(6.6,.68),(6.64,.76),(6.76,.76)],m,8,pi/8)
    for k in range(8):
        t = Plot(b,0,0,0,k*pi/4)
        galm(t,0,-.63,4.9,.32,1.55,'reveal',licht,1)
        pinakel(Plot(b,0,0,0,k*pi/4+pi/8),0,-.7,6.76,.42,licht,.09)
    b.block(0,3.3,1.35,1.7,5.2,2.7,m)
    zadel(b,0,3.3,1.7,5.2,2.7,1.25,'Leien',m)
    for s in (-1,1):
        beuk(b,s,.85,.95,.8,5.9,1.7,2.2,m,'Leien')
        for v in (1.5,2.5,3.5):
            galm(Plot(b,0,0,0,s*pi/2),s*v,-1.8,.5,.5,.95,'cool',licht)
    b.block(0,5.,1.35,5.6,1.7,2.7,m)
    zadel(b,0,5.,1.7,5.6,2.7,1.25,'Leien',m,.05,pi/2)
    for s in (-1,1):
        t = Plot(b,0,5.,0,s*pi/2)
        for v in (-.9,.9):
            lathe(t,v,-2.75,[(0,.17),(3.3,.17),(4.2,.01)],m,8)
        for u in (1.95,2.5):
            galm(b,s*u,4.15,1.1,.34,1.2,'cool',licht)
    return b


group('17  •  Binnenstad')
def steen():
    """Het Gravensteen: a ring of turrets, the gatehouse and the keep of 1180."""
    b, m, n = city_parts(), 'Burchtsteen', 22
    ring = [(3.35*cos(2*pi*(i+.5)/n),2.5*sin(2*pi*(i+.5)/n)) for i in range(n)]
    for (x,y),(X,Y) in zip(ring,ring[1:]+ring[:1]):
        L, t = hypot(X-x,Y-y), atan2(Y-y,X-x)
        q = Plot(b,(x+X)/2,(y+Y)/2,0.,t)
        q.block(0,0,.85,L+.08,.24,1.7,m)
        for i in range(3):
            q.block((i-1)*.27*L,0,1.8,.16*L,.2,.22,m)
        a = atan2(y/2.5**2,x/3.35**2)
        lathe(b,x,y,[(.7,.06),(1.05,.25),(1.95,.25),(1.98,.29),(2.06,.29)],m,10)
        for i in range(5):
            e = a+(i-2)*.62
            b.block(x+.26*cos(e),y+.26*sin(e),2.15,.12,.12,.18,m)
    q = Plot(b,.55,.45)
    q.block(0,0,2.4,2.6,1.75,4.8,m)
    for i in range(6):
        q.block((i-2.5)*.48,-.9,2.2,.17,.14,4.4,m)
    for i in range(4):
        q.block(-1.33,(i-1.5)*.48,2.2,.14,.17,4.4,m)
    frieze(q,0,0,[(4.6,2.66,1.82),(4.72,2.9,2.06),(4.84,2.9,2.06)],m)
    kantelen(q,2.8,1.96,4.84,9,m,.24)
    for i in (-1,1):
        for j in (-1,1):
            lathe(q,i*1.36,j*.94,[(3.7,.06),(4.05,.27),(5.2,.27),(5.24,.32),(5.34,.32)],m,10)
            for k in range(8):
                q.block(i*1.36+.28*cos(k*pi/4),j*.94+.28*sin(k*pi/4),5.44,.12,.12,.2,m)
    for z,h in ((1.5,.42),(2.6,.5),(3.6,.42)):
        for i in range(5):
            galm(q,(i-2)*.48,-.875,z,.15,h)
    q.vertical(-1.2,.8,5.3,6.5,.025,'Gietijzer',n=4)
    q = Plot(b,-1.75,.1,0.,.1)
    q.block(0,0,1.25,1.5,1.5,2.5,m)
    zadel(q,0,0,1.5,1.3,2.5,1.1,'Leien',None,0.)
    for y in (-.75,.6):
        trapgevel(q,1.5,2.5,1.15,5,y,.15,m,'Lichtgrijs')
    for u in (-.36,.36):
        galm(q,u,-.75,1.75,.2,.5)
    q = Plot(b,1.55,-2.42,0.,.16)
    q.block(0,0,1.15,1.1,.9,2.3,m)
    galm(q,0,-.45,0.,.62,1.15)
    for a,c in ((.32,.09),(.09,.32)):
        q.face([(s*a/2,-.47,1.62+t*c/2) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],'reveal')
    kantelen(q,1.,.9,2.3,4,m,.2)
    for s in (-1,1):
        lathe(q,s*.68,-.15,[(0,.36),(2.5,.33),(2.56,.42),(2.7,.42)],m,8,pi/8)
        for k in range(8):
            q.block(s*.68+.36*cos(k*pi/4),-.15+.36*sin(k*pi/4),2.8,.15,.15,.2,m)
    return b


def jacobs():
    """Sint-Jacobskerk, two Romanesque towers in the west and a needle over the crossing."""
    b, m = city_parts(), 'Blauwe steen'
    b.block(0,1.,.95,1.3,4.6,1.9,m)
    zadel(b,0,1.,1.3,4.6,1.9,.95,'Leien',m)
    for s in (-1,1):
        beuk(b,s,.65,.6,-1.,3.2,1.,1.4,m,'Leien')
        q = Plot(b,s*.66,-1.55)
        q.block(0,0,1.6,.72,.72,3.2,m)
        for z in (1.1,2.1,3.18):
            q.block(0,0,z,.8,.8,.07,'Toren licht')
        for k in (0,1,3):
            for z in (1.3,2.35):
                for u in (-.15,.15):
                    galm(Plot(q,0,0,0,k*pi/2),u,-.36,z,.15,.55)
        lathe(q,0,0,[(3.2,.42),(5.,.015)],'Toren licht' if s > 0 else 'Leien',8,pi/8)
    galm(b,0,-1.3,.9,.5,.9,'cool','Toren licht',1)
    lathe(b,0,1.3,[(1.8,.56),(3.5,.56),(3.55,.64)],m,8,pi/8)
    for k in range(8):
        galm(Plot(b,0,1.3,0.,k*pi/4),0,-.52,2.65,.2,.65)
    lathe(b,0,1.3,[(3.55,.62),(4.,.3),(5.9,.01)],'Leien',8,pi/8)
    return b


def boekentoren():
    """Henry van de Velde's library tower of 1942 with its glazed belvedere."""
    b, m = city_parts(), 'Beton'
    b.block(0,0,2.15,1.5,1.5,4.3,m)
    for k in (0,1,3):
        t = Plot(b,0,0,0,k*pi/2)
        for u in (-.44,0.,.44):
            t.face([(u+a*.09,-.77,z) for a,z in ((-1,.4),(1,.4),(1,4.05),(-1,4.05))],'smoke')
            for z in range(9):
                t.block(u,-.775,.8+.38*z,.18,.02,.05,m)
    b.block(0,0,4.38,1.3,1.3,.16,'Koper')
    for w,l in ((1.2,.62),(.62,1.2)):
        b.block(0,0,4.72,w,l,.52,'honey')
        b.block(0,0,5.02+.004*l,w+.1,l+.1,.09,'Koper')
        for i in range(5):
            for s in (-1,1):
                b.block((i/4-.5)*w,s*l/2,4.72,.05,.04,.52,m)
    b.block(-2.1,.2,.6,2.8,1.6,1.2,m)
    b.block(-2.1,-.61,.65,2.6,.03,.4,'cool')
    return b


def pieters():
    """Sint-Pieterskerk on the Blandijnberg, with a slender dome on a drum."""
    b, m, licht = city_parts(), 'Lede licht', 'Witsteen'
    b.block(0,2.2,.95,2.2,3.6,1.9,m)
    zadel(b,0,2.2,2.2,3.6,1.9,.9,'Leien',m)
    for z,w in ((.75,3.),(1.85,2.1)):
        b.block(0,-.3,z,w,1.,1.5 if z < 1 else .9,m)
        b.block(0,-.3,z+(.78 if z < 1 else .48),w+.16,1.16,.09,licht)
        for i in range(6):
            b.vertical((i/5-.5)*(w-.3),-.84,.1 if z < 1 else 1.55,1.5 if z < 1 else 2.28,.07,licht,n=6)
    polygon(b,[(-1.05,2.4),(1.05,2.4),(0,2.95)],-.85,1.,m)
    galm(b,0,-.8,.1,.5,1.05,'Eik',licht)
    raam(b,0,-.8,1.6,.4,.55,licht,1,'cool')
    lathe(b,0,1.1,[(1.9,.9),(3.3,.9),(3.36,1.02),(3.46,1.02)],m,16)
    for k in range(16):
        t = Plot(b,0,1.1,0.,k*pi/8)
        if k%2:
            t.vertical(0,-.92,2.3,3.3,.06,licht,n=5)
        else:
            galm(t,0,-.885,2.45,.24,.75,'cool',licht)
    lathe(b,0,1.1,[(3.46+1.35*sin(a),.92*cos(a)) for a in (0.,.3,.6,.85,1.08,1.28)],'Leien',16)
    lathe(b,0,1.1,[(4.72,.24),(5.15,.24),(5.2,.3)],licht,8)
    lathe(b,0,1.1,[(5.2,.28),(5.38,.18),(5.6,.02)],'Leien',8)
    b.vertical(0,1.1,5.55,5.95,.02,'Goud',n=4)
    return b


town = bd.City('Binnenstad',1540,near=14.,far=98.,top=.447,level=-.03,turn=.2,shrink=.4,start=-6.,cell=(10.,8.4),
               storey=.68,pitch=.46,haze=(.03,.4))


def zet(name, u, d, parts, turn=heading, **look):
    k = town.lens.scale(d,town.ground(0.,d))
    return town.put(parts,u/k,d,turn,name=name,**look)


zet('Sint-Niklaaskerk',-2.5,24.,niklaas(),flood=.32,haze=.02)
zet('Belfort',1.9,38.,belfort(),flood=.36,haze=.05,scale=.95)
zet('Sint-Baafskathedraal',7.,52.,baafs(),flood=.32,haze=.1)
zet('Gravensteen',-8.3,26.,steen(),.2,flood=.3,haze=.03)
zet('Sint-Jacobskerk',-5.4,50.,jacobs(),.2,flood=.26,haze=.1)
zet('Boekentoren',11.6,64.,boekentoren(),.35,haze=.16,flood=.12)
zet('Sint-Pieterskerk',15.8,66.,pieters(),.35,flood=.3,haze=.18)
for u,d,h,kop in ((-13.6,44.,3.8,'helm'),(-10.9,72.,3.4,'needle'),(10.2,80.,3.,'spire'),(19.4,50.,3.6,'needle'),(-18.6,60.,3.4,'spire')):
    zet('Stadskerk',u,d,bd.church(h,1,wall='sandstone',roof='slate',cap='slate',head=kop),.3,flood=.24)


def stad(x, d):
    """Where the city stands: behind the quays and never in front of the castle."""
    return d > far(x)+(10.6 if -15. < x < 8.4 else 8.4 if x > 0 else 9.6)


def wijk(x, d):
    if d < 24. and -16. < x < -5.6:
        return 'square'
    r, t = town.rng.random(), (d-14.)/84.
    if r < .07 and t > .1:
        return 'park'
    vaak, soms, deel = ('old','quarter',.8) if t < .42 else ('quarter','old',.72) if t < .7 else ('villas','quarter',.5)
    return vaak if r < deel else soms


town.fill(wijk,where=stad,walls=('ece2ce','ab6a54','ddc79c','96584a','e4dccd','cfc7ba','b98a70','c9b189'),
          roofs=('a2604a','8c4e3e','ae7258','7c5145','5e6570','6d5a55'),old=('gabled','gabled','gable'),
          roof=('gable','gable','hip','mansard'),paving='938b80',lamps=5,glow=1.1,lit=.36)
town.stats()


group('18  •  Vlaanderen')
vlaanderen = bd.plain('Vlaanderen',1830,near=92.,far=186.,level=town.base(92.)-.1,top=.421,turn=.5,shrink=.3,cell=(9.,6.4),
                      haze=(.16,.42),woods=.08,villages=.05,crops=('8fa24f','c9b468','a9ab58','6f8f47','d2c48a'),
                      trees=('4a6239','64793f','3a5535'))


def verte(name, u, top, parts, haze=.34, turn=.3, **look):
    """Paint a thing on the plain, u metres from the middle of the frame."""
    x, d = vlaanderen.spot(u,top)
    bd.put(parts,name,x,d,vlaanderen.ground(x,d)-.1,turn,haze=haze,paint=True,**look)


def populieren(n, h, stap, seed):
    """A row of poplars along a canal, with a gap here and there."""
    b, r = city_parts(), Random(seed)
    for i in range(n):
        if r.random() < .16:
            continue
        u, k = (i-(n-1)/2+r.uniform(-.24,.24))*stap, h*r.uniform(.62,1.12)
        b.vertical(u,0,0,.3*k,.03*k,'5b4a3a',n=4)
        lathe(b,u,r.uniform(-.1,.1),[(.1*k,.05*k),(.3*k,.15*k),(.6*k,.14*k),(.85*k,.08*k),(k,.01*k)],
              r.choice(('4c6a3c','5b7a42','44603a')),6)
    return b


for u,top,n,h,stap,turn in ((-15.2,.4285,9,2.1,.7,.25),(-9.6,.426,8,1.8,.66,.5),(-5.2,.4285,8,2.1,.66,.3),(3.4,.428,10,2.2,.66,.2),
                            (9.8,.4265,8,1.9,.62,.4),(13.6,.4285,10,2.1,.66,.15),(19.8,.427,9,1.9,.66,.4)):
    verte('Populieren',u,top,populieren(n,h,stap,round(100*top)+n+int(u)),.3,turn)
for u,h,kop in ((-17.3,2.5,'spire'),(-7.3,2.2,'needle'),(-.6,2.3,'spire'),(4.6,2.6,'needle'),(9.2,2.1,'spire'),
                (17.6,2.5,'spire'),(21.6,2.2,'needle')):
    verte('Vlaanderen • dorpskerk',u,.4255,bd.tower(h,.17*h,wall='sandstone',cap='slate',head=kop,share=.52,storeys=3),.36,flood=.3)
for u,top in ((.6,.4285),(18.7,.428),(-11.8,.4285)):
    verte('Windmolen',u,top,bd.windmill(1.9),.28,.5)
for u,a in ((-20.8,.3),(-19.4,1.),(-13.2,.6),(11.9,.2),(13.1,1.1),(14.4,.7)):
    verte('Windpark',u,.4245,bd.turbine(3.4,angle=a,tone='dfe0dc'),.24)
# The docks run north along the canal to Terneuzen.
for u,h,soort in ((-22.4,2.9,'harbour'),(-21.6,2.6,'harbour'),(-18.4,2.8,'harbour'),(-17.9,2.5,'slewing'),
                  (-16.4,2.7,'harbour'),(-14.3,2.4,'harbour')):
    verte('Gentse haven',u,.4262,bd.crane(h,soort,tone='3f6a88'),.3,.7)
verte('Sidmar',-20.1,.4252,bd.chimney(3.,bands=None,steam=2.2),.32)
verte('Sidmar',-20.5,.4252,bd.chimney(2.3,bands=None),.34)
bd.hills('Meetjesland',[(-27,.26),(-20,.3),(-13,.24),(-6,.3),(1,.24),(8,.28),(15,.32),(21,.26),(27,.3)],d=188.,foot=.4212,
         haze=.42,woods=('4a634c','60795a'),seed=7,lights=50)


group('19  •  Aan het water')
p, r = city_parts(), Random(61)
for u in (-6.4,-3.4,-.4,2.6,5.4):
    # Mooring posts with a crowned lion.
    x, d, _ = op(None).point(u,0.)
    x, d, _ = langs(far,x+1.2,.26)
    lathe(p,x,d,[(0,.06),(.04,.06),(.06,.042),(.3,.04),(.33,.058),(.38,.058)],'Gietijzer',8)
    lathe(p,x,d,[(.38,.035),(.44,.05),(.5,.022)],'Gietijzer',6)
    lathe(p,x,d,[(.5,.03),(.54,.038)],'Goud',6)
t = atan2(near(-1.6)-near(-2.2),.6)
q = Plot(p,*langs(near,-1.6,.62)[:2],0.,t)
q.block(0,0,-.46,6.4,1.1,.12,'Eik')
q.block(0,0,-.62,6.2,.96,.24,'Gietijzer')
for i in range(8):
    q.vertical((i-3.5)*.86,.46,-.8,.04,.05,'Eik',n=6)
for s in (-1,1):
    for i in range(5):
        q.block(s*(2.2+.24*i),-.46,-.05-.075*i,.24,.5,.09,'Arduin')
x, d, t = langs(far,1.4,-.42)
q = Plot(p,x,d,0.,t)
q.block(0,0,-.5,5.,.8,.24,'Arduin')
for i in range(5):
    q.block(-2.7-.2*i,.1,-.4+.09*i,.2,.6,.2,'Arduin')
p.draw('Aanlegsteigers',0,0,0)


def boot(p, x, d, turn, L, romp, kap=None, banken=6):
    """A canal boat, open or under a low glass roof."""
    q = Plot(p,x,d,water_level,turn)
    vorm = [(-.5,.7),(-.44,.92),(-.2,1.),(.12,1.),(.34,.8),(.45,.46),(.5,.06)]

    def ring(k, z):
        zij = [(u*L*(1-.03*(1-k)),w*.13*L*k,z+.05*max(0.,u)**2*4) for u,w in vorm]
        return [(u,-w,z) for u,w,z in zij]+[(u,w,z) for u,w,z in zij[::-1]]
    rings(q,[ring(.76,-.12),ring(.95,.08),ring(1.,.2)],romp,False)
    rings(q,[ring(1.,.2),ring(1.04,.23),ring(.92,.23)],'Witsteen',False)
    q.face(ring(.92,.12),'Eik')
    for i in range(banken):
        for s in (-1,1):
            q.block((-.34+.62*i/(banken-1))*L,s*.058*L,.2,.035*L,.075*L,.1,'Zeil' if i%2 else 'Oker')
    if kap:
        for i in range(5):
            for s in (-1,1):
                q.block((-.36+.16*i)*L,s*.112*L,.42,.022,.022,.5,'Witsteen')
        rings(q,[[(a*.36*L-.03*L,b*w,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
                 for z,w in ((.64,.13*L),(.68,.135*L),(.74,.06*L))],kap)
    q.block(-.43*L,0,.28,.05*L,.08*L,.14,'Eik')
    q.vertical(-.49*L,0,.2,.66,.012,'Witsteen',n=4)
    for i,m in enumerate(('1f1d1c','e8bf3a','b8322a')):
        q.block(-.49*L-.05-.09*i,0,.57,.09,.012,.15,m)


p = city_parts()
# Boats with a positive distance lie off the Korenlei, the others off the Graslei.
for x,o,L,romp,kap,om in ((-4.4,8.6,3.7,'27404f','',0.),(3.6,-.98,3.4,'Zeil','',0.),(-.2,-.98,3.3,'2f5a48','',pi),
                         (-3.4,1.9,3.4,'7d3b2c','Zeil',0.),(.9,1.9,3.3,'34506b','Zeil',pi),(-9.4,-1.,2.9,'Zeil','',pi),
                         (8.4,-9.4,3.6,'8f3a2e','Zeil',0.),(-15.6,-10.2,2.8,'34506b','',.6),(22.5,-4.6,3.4,'Zeil','Zeil',pi),
                         (-21.6,-3.4,2.6,'8a5a3a','',.2),(28.5,-1.1,2.8,'27404f','',0.)):
    X, D, t = langs(far,x,o) if o < 0 else langs(near,x,o)
    boot(p,X,D,t+om,L,romp,kap)
p.draw('Rondvaartboten',0,0,0)


def zitter(p, x, d, a, kleur, z=0.):
    """Someone who sits on the edge of the quay with the legs over the water."""
    q = Plot(p,x,d,z,a)
    q.vertical(0,.02,.01,.17,.036,kleur,.046,n=6)
    q.vertical(0,.01,.18,.25,.026,r.choice(('ebad87','c1845a','a36643')),.03,n=6)
    q.vertical(0,.02,.235,.27,.034,r.choice(('49342a','322a23','c9a279')),.022,n=6)
    for s in (-1,1):
        q.tube((s*.024,0.,.03),(s*.024,-.12,.03),.018,'293445',n=4)
        q.tube((s*.024,-.12,.03),(s*.024,-.13,-.12),.016,'293445',n=4)


zomer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
p = city_parts()
for x in (r.uniform(-9.5,6.4) for _ in range(46)):
    X, D, t = langs(far,x,.07)
    zitter(p,X,D,t,r.choice(zomer))
for x in (r.uniform(-6.,3.) for _ in range(16)):
    X, D, t = langs(near,x,-.07)
    zitter(p,X,D,t+pi,r.choice(zomer))
p.draw('Zitters',0,0,0)


def parasol(p, x, d, s=.5, h=.86, m='Zeil'):
    p.vertical(x,d,0.,h,.018,'Gietijzer',n=4)
    lathe(p,x,d,[(h-.2,s),(h-.15,s),(h,.03)],m,8,pi/8,caps=False)


def tafel(p, x, d, a):
    q = Plot(p,x,d,0.,a)
    q.vertical(0,0,0,.17,.02,'Gietijzer',n=4)
    q.vertical(0,0,.16,.18,.13,'Witsteen',n=8)
    for s in (-1,1):
        q.block(s*.24,0,.1,.12,.12,.02,'Eik')
        q.block(s*.29,0,.17,.02,.12,.14,'Eik')


p = city_parts()
terras = [op(None).point(u,v)[:2] for u in (-14.6,-13.4,-12.2,-11.,-9.8,8.1,9.3) for v in (-1.,-2.)]
terras += [langs(near,x,-o)[:2] for x in (-5.4,-4.3,-3.2,1.2,2.3) for o in (1.5,2.7)]
terras += [langs(far,x,1.5)[:2] for x in (13.8,14.8,17.4,18.4,22.)]
terras += [(9.,9.4),(10.4,10.6),(8.4,11.2),(9.9,12.4)]
for x,d in terras:
    parasol(p,x,d,.5,.86,r.choice(('Zeil','Zeil','b8402f','Zeil','3f6f52')))
    tafel(p,x-.02,d-.06,r.uniform(0,3))
    tafel(p,x+r.choice((-.52,.52)),d+r.uniform(-.2,.2),r.uniform(0,3))
p.draw('Terrassen',0,0,0)
x, d, _ = langs(near,2.4,-.5)
p = city_parts()
p.vertical(x,d,0.,3.1,.026,'Witsteen',.016,n=6)
p.draw('Vlaggenmast',0,0,0)
tricolour('Vlag • België',x+.02,d,3.05,.9,('1f1d1c','e8bf3a','b8322a'),.12,vertical=True)


group('20  •  Linden, kastanjes en wilgen')
crowns = Batch([foliage('Blad '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f')])
twigs, wood = city_parts(), Random(5150)
linde, populier, wilg, kastanje, berk = (0,1,2,3), (1,10,2,3), (5,6,7,8), (0,1,10,3), (10,3,4,7)


def twijg(p, w, h, tint, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*w*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*w*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(tint[1:] if u > .15 else tint[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*w*leaf
            s = (e-q).cross(up).normalized()*w*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*w*leaf
            crowns.face([q,m-s,e,m+s],wood.choice(tint[1:] if u > -.1 else tint[:2]))


def boom(x, d, h, spread=1., tint=linde, takken=18, n=9, leaf=1., z=0.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(takken):
        t, a = (j+.5)/takken, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/takken)**.36
        twijg(xyz(*c),k*spread,k,tint,n,leaf)
    span.finish()


def treurwilg(x, d, h, lean=0., z=0.):
    """A weeping willow. The strands hang almost to the water."""
    span = TreeSpan(x,d,z,crowns,twigs)
    X, D = x+lean*h*.5, d-.06*h
    twigs.tube((x,d,z-.05),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(18):
        a, w = 2.4*j, h*.32*sqrt((j+.5)/18)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-.9*(w/h)**1.6)
        twigs.tube((X,D,z+.48*h),c,.014*h,'Bark',.005*h,4)
        twijg(xyz(*c),.13*h,.1*h,wilg,8)
    for j in range(96):
        a, w = 2.4*j+wood.uniform(-.2,.2), h*wood.uniform(.16,.46)
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.93-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tint = wood.choice(wilg)
        for i in range(wood.randint(7,12)):
            e = q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.024*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.008*h-side*.004*h,t,q.lerp(t,.5)+out*.008*h+side*.004*h],
                            tint if i%3 else wood.choice(wilg))
            q = e
    span.finish()


def bos():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


for x in (15.9,19.4,23.4,26.8):
    boom(*langs(far,x,.95)[:2],wood.uniform(1.8,2.2))
for x in (-19.4,-25.6,-27.4):
    boom(*langs(far,x,.9)[:2],wood.uniform(1.7,2.1))
for u,v,h in ((-15.4,-1.5,2.),(-8.4,-1.6,1.7),(7.2,-1.7,1.9),(10.6,-1.5,1.8)):
    boom(*op(None).point(u,v)[:2],h)
bos()
for x,h in ((-13.9,2.5),(-10.4,2.4),(-8.6,2.6),(4.8,2.4),(6.9,2.6),(9.1,2.4),(11.2,2.5)):
    boom(*langs(near,x,-1.15)[:2],h,.95)
for x,o,h in ((-5.2,4.4,2.5),(-3.1,6.4,2.3),(2.2,3.6,2.4)):
    boom(*langs(near,x,-o)[:2],h,1.)
treurwilg(*langs(near,-16.2,-.7)[:2],3.2,-.1)
treurwilg(*langs(near,-22.8,-.7)[:2],3.1,.1)
bos()
for x,o,h in ((-15.6,4.6,3.),(-18.4,3.2,2.7),(-20.3,5.6,3.4),(-17.2,7.2,3.3),(-22.6,8.,3.6),
              (-24.4,3.8,3.),(-26.2,6.6,3.4),(-15.4,10.6,3.5),(-19.6,10.8,3.6),(-23.4,12.2,3.7)):
    boom(*langs(near,x,-o)[:2],h,1.,kastanje if h > 3.3 else linde,24,13,.8)
bos()
for x,d,h in ((16.4,-14.8,2.2),(16.1,-18.6,2.3),(15.8,-22.4,2.4),(25.9,-14.6,2.8),(26.6,-20.4,3.),(26.2,-26.2,2.9),
              (18.4,-31.2,3.),(21.4,-31.8,3.2),(24.2,-31.2,3.),(16.2,-29.6,2.8),(27.2,-31.4,3.2)):
    boom(x,d,h,1.,linde,22,12,.85)
bos()
for x,d,h in hoven:
    if plots.fits(x,d,.7,.7,heading):
        boom(x,d,h,1.02,wood.choice((linde,kastanje,linde,berk)),26,14,.76)
bos()


group('21  •  Gentenaars en licht')
r = Random(404)
wandel = [(*op(None).point(r.uniform(-15.,10.4),-r.uniform(.5,2.9))[:2],0.,r.choice((1,2,2,3))) for _ in range(44)]
wandel += [(*langs(near,r.uniform(-14.,14.),-r.uniform(.5,3.4))[:2],0.,r.choice((1,2,2,3))) for _ in range(30)]
wandel += [(*langs(far,r.uniform(12.,30.),r.uniform(.4,2.2))[:2],0.,2) for _ in range(12)]
wandel += [(*langs(far,-r.uniform(18.,28.),r.uniform(.4,1.7))[:2],0.,2) for _ in range(8)]
wandel += [(*langs(near,r.uniform(-5.4,2.4),-r.uniform(3.2,9.))[:2],0.,r.choice((1,2,2,3))) for _ in range(18)]
wandel += [(steeg(d)+r.uniform(-.7,.7),d,0.,r.choice((1,2,2,3))) for d in (r.uniform(-60.,-24.) for _ in range(30))]
for i in range(18):
    u, v = r.uniform(-7.,7.), r.uniform(-1.1,1.1)
    wandel.append((*q_brug.point(u,v)[:2],dek_brug(u),r.choice((1,2,2))))
for i in range(6):
    u, v = r.uniform(-7.,7.), r.uniform(-.8,.8)
    wandel.append((*q_gras.point(u,v)[:2],dek_gras(u),r.choice((1,2))))
wandel += [(r.uniform(16.4,18.),r.uniform(-28.,-13.),0.,r.choice((1,2,2,3))) for _ in range(14)]
wandel += [(9.6+r.uniform(-1.,1.),r.uniform(5.4,13.),0.,2) for _ in range(8)]
wandel += [(*langs(near,r.uniform(-4.2,1.),.6)[:2],-.4,2) for _ in range(5)]
strollers('Gentenaars',9,wandel,zomer,.36)

p = city_parts()
palen = [(*langs(far,x,.62)[:2],1.2) for x in (-11.6,-8.,-4.4,-.8,2.8,6.2,13.4,17.2,21.2,25.4,-19.,-23.8)]
palen += [(*langs(near,x,-.75)[:2],1.2) for x in (-17.6,-12.6,-9.4,-6.4,-2.8,.8,3.7,7.8,11.8,14.6,-21.2)]
palen += [(steeg(d)+s*1.05,d,1.7) for d,s in ((-30.4,-1),(-35.,1),(-39.8,-1),(-44.6,1),(-49.4,-1),(-54.4,1),(-58.8,-1))]
palen += [(x,d,1.5) for x,d in ((15.9,-16.6),(15.6,-26.),(18.6,-29.6),(23.4,-29.8),(8.2,8.2),
                                (11.1,11.4),(-11.6,-26.6),(-10.9,-31.6),(-17.4,-27.),(-21.6,-28.6))]
for i,(x,d,k) in enumerate(palen):
    lantaarn(p,x,d,0.,1.12,1,0. if i%6 == 4 else k)
for k,x0 in ((1,-21.),(3,-23.),(0,-10.),(2,-19.)):
    for i in range(8):
        x = x0+(6.2 if k%2 else 8.8)*i
        d = rang(k)(x)-4.3
        if plots.fits(x,d,.4,.4) and x < 27 and not (k == 0 and x > 14.):
            lantaarn(p,x,d,0.,1.2,1,2.)
p.draw('Lantaarns',0,0,0)
for (x,d,z),k in lichten:
    # The lantern glass shows in the water, not the light source inside it.
    lamp('Gent • licht',xyz(x,d,z),32.*k,.1,'ffc47c').visible_glossy = False
# Ghent's lighting plan washes the guildhalls from the quay.
for u,watt,m in ((-10.6,60.,2.6),(-7.9,60.,3.),(-5.3,64.,3.),(-2.6,60.,3.),(.2,60.,3.),(3.,66.,3.),(5.8,66.,3.2),(9.2,60.,3.)):
    x, d, _ = op(None).point(u,-2.5)
    X, D, _ = op(None).point(u,.2)
    lamp('Graslei • schijnwerper',xyz(x,d,.25),watt,.6,'ffcf96',xyz(X,D,m))
x, d, _ = Plot(None,*kerk[:2],0.,kerk[2]).point(-1.2,-10.8)
lamp('Sint-Michiel • schijnwerper',xyz(x,d,.3),80.,.6,'ffd3a0',xyz(kerk[0]+.9,kerk[1]-6.4,3.))
x, d, _ = Plot(None,-22.4,3.5,0.,-.69).point(0.,-3.1)
lamp('Vleeshuis • schijnwerper',xyz(x,d,.3),60.,.6,'ffcf96',xyz(-22.4,3.5,2.2))

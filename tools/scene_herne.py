"""Herne. The Crange fair beside the Rhine-Herne Canal, seen from the showmen's caravans on the north bank.

The camera looks due south (180 degrees), so east lies on the left and the evening sun stands on the right. One unit is 4.6 metres
at the big wheel (50 m high, 36 closed cabins) and more in the town behind it. From left to right: the Wanne-Eickel lock (165),
the main station two kilometres off (168), the wheel, old Crange (177), the lanes of the fair (180) and the festival hall.
The wheel covers the middle of old Crange, so the village church stands a little further right than its bearing.
"""
from bisect import bisect
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

from hillside import aim_camera

pitch, distance, target = 13.2, 190., 4.3
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, frieze, lathe, polygon, rings
from hillside import Batch, TreeSpan, color, foliage, key, moments

hand = Random(1484)
garten = Random(1935)

for name,tone,shade in (
        ('Asphalt','aca191','8a8073'), ('Kies','cdbf9f','a8987a'), ('Sandweg','d6c5a2','b09b77'), ('Fahrbahn','6f7073','56585c'),
        ('Rasen','7f9c42','55742f'), ('Böschung','7c9144','56703a'), ('Kanalstein','9c9285','5a534b'),
        ('Beton','c6bfb2','989184'), ('Beton hell','e4dccd','c4baa8'),
        ('Putz','f4eee0','ddd2bd'), ('Putz creme','efdcb6','d2ba8c'), ('Gefach','f5f0e4','e0d8c6'), ('Holz','a5764b','74502f'), ('Tanne','c89a63','9c7143')):
    surface(name,tone,.78,texture=(shade,(2.4,2.6,2.9),.014))
for name,tone,shade in (('Klinker','94503f','66372c'), ('Klinker dunkel','74392e','4d2620')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.6,1.8,2.1),.012)),course=.05)
city_pantiles('Dachziegel','a8553a','74382a')
city_pantiles('Dachziegel dunkel','6e4a42','4a302c')
for name,tone in (('Rot','cf2f28'), ('Weiß','f8f3e8'), ('Creme','f6e6bf'), ('Blau','2559ad'), ('Nachtblau','1c2f66'), ('Türkis','1f9c9d'), ('Grün','2f7d4d'),
                  ('Orange','e67a2a'), ('Rosa','e582a8'), ('Violett','6a4699'), ('Gelb','f0bc35'), ('Schwarz','26282c'), ('Eiche','3d2b20'), ('Haut','dba27c')):
    surface(name,tone,.55)
surface('Gold','e0a93d',.32,.45)
surface('Radweiß','f1eee6',.4,.08)
surface('Radstahl','d3d9de',.4,.15)
surface('Stahl','9aa1a7',.42,.5)
surface('Stahl dunkel','43484e',.5,.3)
surface('Schiefer','4b525c',.6,texture=('363c45',(3.,3.,6.),.01))
surface('Schleusentor','4d6a72',.5,.2)
surface('Schallwand','8c9a86',.7)
surface('Schallwand hell','a9b39d',.7)
surface('Schirmgrün','4d9a5c',.6)
surface('Wagenweiß','f3efe6',.4)
for name,tone in (('Mint','9ed2bf'), ('Himmelblau','9cc3e2'), ('Koralle','ee9a80'), ('Vanille','f2d68c')):
    surface('Lack '+name,tone,.4)
surface('Rinnenwasser','5fb4d2',.12,.2)
surface('Unterwasser','7a2d27',.55)
surface('Spundwand','8a6a55',.6,.1,('5d4538',(3.,3.,3.),.006))
surface('Ladung Kies','c9b58d',.9,texture=('9d8a66',(9.,9.,9.),.02))
surface('Ladung Kohle','3a383a',.8,texture=('242325',(9.,9.,9.),.02))
surface('Rumpf','2b3036',.42)


def nachtglanz(name, tone, light, power, rough=.3, metal=0., evening=.32, day=.0, dawn=.3):
    """A lamp, a lit window or a glowing canvas: its own colour by day, its light after dark."""
    bs = surface(name,tone,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(light)
    for frame,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',power*dict(night=1.,dusk=.92,evening=evening,day=day,dawn=dawn)[m],frame)


for name,tone,light,power in (('Birne','fff1d2','ffbe68',3.4), ('Birne rot','ee3a2c','ff2a1c',3.6), ('Birne gold','ffbf2e','ffa516',3.8), ('Birne blau','3a86f0','2470ff',4.6),
                              ('Birne türkis','2fc9c4','12e0d2',3.), ('Birne rosa','f2609f','ff3d94',3.6), ('Birne grün','53c566','35e868',2.6)):
    nachtglanz(name,tone,light,power)
nachtglanz('Fenster','4f5b66','ffbf74',.5,.16,.4,.2)
nachtglanz('Fenster hell','7b7568','ffb964',2.2,.25,.2,.35)
nachtglanz('Kabinenglas','86a9bd','ffc988',.42,.16,.3,.25)
nachtglanz('Budenlicht','f3d9a4','ffb85c',3.2,.5,0.,.4,.05)
nachtglanz('Lampenkopf','fff0cf','ffca84',4.6,.3,0.,.35)
nachtglanz('Zeltbahn','f7f2e6','ffcf8c',.5,.6,0.,.1)
nachtglanz('Zeltblau','3d72b8','4a90ff',.4,.6,0.,.1)
nachtglanz('Scheinwerfer','f4f1e4','fff2d0',5.,.3,0.,.5)
nachtglanz('Rücklicht','c4281f','ff2a1a',3.6,.3,0.,.5)
BUNT = 'Birne rot','Birne gold','Birne türkis','Birne blau'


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


class Weg:
    """A smooth way through (x, d) points, measured in metres along it."""
    def __init__(self, points, n=10):
        q = [points[0],*points,points[-1]]
        self.p = [tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3) for a,b,c,e in zip(*four))
                  for four in zip(q,q[1:],q[2:],q[3:]) for t in (i/n for i in range(n))]+[tuple(points[-1])]
        self.s = [0.]
        for a,b in zip(self.p,self.p[1:]):
            self.s.append(self.s[-1]+hypot(b[0]-a[0],b[1]-a[1]))
        self.length = self.s[-1]

    def _on(self, s):
        i = min(max(bisect(self.s,s)-1,0),len(self.p)-2)
        a, b = self.p[i], self.p[i+1]
        t = (s-self.s[i])/(self.s[i+1]-self.s[i] or 1.)
        return a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t

    def at(self, s, u=0.):
        """x, d and heading at s metres, u metres to the right of the way."""
        (a,b), (c,e), (x,d) = self._on(s-.15), self._on(s+.15), self._on(s)
        h = atan2(e-b,c-a)
        return x+u*sin(h), d-u*cos(h), h

    def near(self, x, d):
        return min(hypot(x-a,d-b) for a,b in self.p)


def schritte(a, b, step):
    n = max(1,round((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def band(b, weg, u0, u1, z, m, step=.7, s0=0., s1=None):
    """A strip between two offsets of a way. z is a level or a function of (x, d)."""
    hoch = z if callable(z) else lambda x,d: z
    reihe = [[(x,d,hoch(x,d)) for x,d,_ in (weg.at(s,u1),weg.at(s,u0))] for s in schritte(s0,weg.length if s1 is None else s1,step)]
    for (a,c),(e,f) in zip(reihe,reihe[1:]):
        b.face([a,e,f,c],m)


def schlauch(b, punkte, r, m, n=6, zu=False):
    """A smooth tube through the points, closed to a ring with zu=True."""
    ps, seite, reihen = [Vector(p) for p in punkte], None, []
    l = len(ps)
    for i,p in enumerate(ps):
        t = (ps[(i+1)%l]-ps[i-1] if zu else ps[min(i+1,l-1)]-ps[max(i-1,0)]).normalized()
        seite = t.orthogonal().normalized() if seite is None else (seite-t*seite.dot(t)).normalized()
        quer = t.cross(seite)
        reihen.append([tuple(p+(seite*cos(k*tau/n)+quer*sin(k*tau/n))*r) for k in range(n)])
    rings(b,reihen+reihen[:1] if zu else reihen,m,not zu)


def reif(b, r, v, z, dick, m, n=72, seiten=5):
    """A hoop that faces the front, round (0, v, z)."""
    rows = [[((r+dick*cos(t))*cos(a),v+dick*sin(t),z+(r+dick*cos(t))*sin(a)) for t in (k*tau/seiten for k in range(seiten))] for a in (i*tau/n for i in range(n+1))]
    rings(b,rows,m,False)


def tafel(q, u, z, w, h, m, y=-.012):
    """A flat panel on the front of a wall."""
    q.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def waende(q, w, l):
    """The front, the left and the right wall of a block w across and l deep, each with its width."""
    return (Plot(q,0.,-l/2),w),(Plot(q,-w/2,0.,0.,-pi/2),l),(Plot(q,w/2,0.,0.,pi/2),l)


def birne(q, u, v, w, r, m):
    """A bulb that faces the front."""
    ring = [(u+r*cos(k*tau/6),v,w+r*sin(k*tau/6)) for k in range(6)]
    for a,c in zip(ring,ring[1:]+ring[:1]):
        q.face([a,c,(u,v-.6*r,w)],m)


def birnen(q, a, c, step, ms, r=.035):
    """A row of bulbs from a to c. ms is one colour or several in turn."""
    ms = (ms,) if isinstance(ms,str) else ms
    n = max(1,round(sqrt(sum((p-o)**2 for o,p in zip(a,c)))/step))
    for i in range(n+1):
        birne(q,*(o+(p-o)*i/n for o,p in zip(a,c)),r,ms[i%len(ms)])


anzahl = [0]


def licht(name, x, d, z, power, size=.1, tint='ffbe78', ziel=None):
    anzahl[0] += 1
    ob = lamp(name,xyz(x,d,z),power,size,tint,ziel and xyz(*ziel))
    ob.visible_glossy = False                # the canal mirrors the bulbs, not the light source
    return ob


A, WASSER = .14, -.75                        # bearing of the canal in the picture, level of the water
KD = -6.                                     # the far quay passes x=0 at this depth
SCHLEUSE = -12.6                             # lower heads of the two lock chambers


def kanal(X, Y):
    """Scene position X metres along the canal, Y metres behind the far quay."""
    return cos(A)*X-sin(A)*Y, KD+sin(A)*X+cos(A)*Y


def ufer(x, d):
    """Canal axes of a scene position, the reverse of kanal."""
    return x*cos(A)+(d-KD)*sin(A), (d-KD)*cos(A)-x*sin(A)


def sanft(t):
    t = max(0.,min(1.,t))
    return t*t*(3-2*t)


def nah(X):
    """The near waterline: the lower lock basin is wide in the middle and narrows to the canal on the right."""
    return -11.4-10.3*sanft((X+12.4)/8.)+6.2*sanft((X-2.)/17.)+.12*sin(.5*X)


def autobahn(x):
    """Depth of the middle of the A42."""
    return 25.4-.035*x


town = bd.City('Wanne',938,near=31.,far=106.,top=.412,level=-.05,turn=.34,shrink=.42,cell=(8.4,6.6),
               storey=.46,pitch=.34,haze=(.08,.64),start=28.4)


group('09  •  Rhein-Herne-Kanal')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .008
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .07
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1d4650'), color('4f8c8f')


def welle(X, Y, level=WASSER):
    x, d = kanal(X,Y)
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    return xyz(x,d,level+.0045*cos(1.3*x-.9*d+t)+.0022*sin(2.7*x+1.9*d+.6*t)+.0016*sin(1.1*x-5.6*d+t))


grid_mesh('Rhein-Herne-Kanal',230,110,lambda i,j: welle(-46.+.4*i,-22.6+.21*j),'Fjord')

# The near bank: rubble at the water, the towpath, a lawn and the gravel of the showmen's yard
hang = [(-.55,-1.15),(-.25,-.9),(0.,-.72),(.2,-.56),(.42,-.4),(.62,-.26),(.8,-.19)]
stein = Random(5)


def schuettung(i, j):
    X = -46.+.3*i
    o, z = hang[j]
    rau = .07*(0 < j < 6)
    x, d = kanal(X+stein.uniform(-.08,.08),nah(X)-o+stein.uniform(-rau,rau))
    return xyz(x,d,z+stein.uniform(-rau,rau))


ob = grid_mesh('Canal bank',306,6,schuettung,'Kanalstein')
ob.data.flip_normals()
ob.data.polygons.foreach_set('use_smooth',[False]*len(ob.data.polygons))


def boden(x, d):
    """Level of the near bank."""
    X, Y = ufer(x,d)
    e = nah(X)-Y                             # metres from the water
    return -.2+.12*sanft((e-2.6)/4.)+.012*sin(.7*x+.3*d)*sin(.23*d-.4*x)*sanft((e-2.6)/2.)


def land(i, j):
    X = -46.+.5*i
    x0, d0 = kanal(X,nah(X)-.76)
    d = d0-(d0+74.)*(j/80)**1.25
    x = x0*(1.-.0021*(d0-d))
    return xyz(x,d,boden(x,d) if j else -.205)


ob = grid_mesh('Continuous park',184,80,land,'Rasen')
ob.data.flip_normals()


def platz(i, j):
    """The paved fairground from the quay to the foot of the motorway."""
    X = -46.+i
    x, d = kanal(X,-.02)
    D = autobahn(x)-3.9
    return xyz(x,d+(D-d)*j/40,0.)


grid_mesh('Open forum',92,40,platz,'Asphalt')
b = city_parts()
K = Plot(b,0.,KD,0.,A)
for i in range(171):                         # sheet piling under a concrete coping
    X = SCHLEUSE+.3*i
    for (u,v),(o,p) in (((0.,-.2),(.09,-.2)),((.09,-.2),(.15,-.1)),((.15,-.1),(.24,-.1)),((.24,-.1),(.3,-.2))):
        K.face([(X+u,v,-1.3),(X+o,p,-1.3),(X+o,p,-.12),(X+u,v,-.12)],'Spundwand')
K.block(13.05,-.09,-.04,51.6,.36,.2,'Beton hell')
for X in schritte(-9.6,36.,3.4):             # fenders and ladders
    K.block(X,-.25,-.5,.12,.1,.9,'Eiche')
    K.vertical(X+.4,-.12,.06,.2,.05,'Gelb',.065,8)
b.draw('Kaimauer',0,0,0)


group('10  •  Riesenrad')
RX, RD, RT = -1.3, 0., .24                   # where the wheel stands and how far it is turned
NABE, RAD, INNEN, SPUR = 6., 5.25, 4.75, .43
SPEICHEN = 18


def rund(r, a, v=0.):
    return r*cos(a),v,NABE+r*sin(a)


def leiste(q, a, c, breit, m):
    """A light strip in the plane of the wheel."""
    (u,v,w), (e,_,g) = a, c
    l = hypot(e-u,g-w)
    n, o = -(g-w)/l*breit/2, (e-u)/l*breit/2
    q.face([(u-n,v,w-o),(e-n,v,g-o),(e+n,v,g+o),(u+n,v,w+o)],m)


def traeger(q, a, c, breit, r, m, felder, quer=(1.,0.,0.), spitz=1.):
    """A flat lattice girder from a to c, breit wide along quer."""
    a, c, quer = Vector(a), Vector(c), Vector(quer)
    for s in (-1,1):
        q.tube(a+quer*s*breit/2,c+quer*s*breit*spitz/2,r,m,n=5)
    for i in range(felder):
        s = 1 if i%2 else -1
        p, o = a.lerp(c,i/felder), a.lerp(c,(i+1)/felder)
        w, e = breit*(1+(spitz-1)*i/felder)/2, breit*(1+(spitz-1)*(i+1)/felder)/2
        q.tube(p+quer*s*w,o-quer*s*e,.55*r,m,n=3)


def gondel(q, u, w, m, dach):
    """A closed cabin below its pivot at (u, w)."""
    lathe(q,u,0.,[(w-.72,.1),(w-.68,.2),(w-.46,.265)],m,8,pi/8)
    lathe(q,u,0.,[(w-.46,.248),(w-.2,.248)],'Kabinenglas',8,pi/8,caps=False)
    lathe(q,u,0.,[(w-.2,.28),(w-.12,.23),(w-.05,.1)],dach,8,pi/8)
    for k in range(4):
        a = pi/4+k*pi/2
        q.vertical(u+.25*cos(a),.25*sin(a),w-.47,w-.19,.016,'Radweiß',n=3)
    lathe(q,u,0.,[(w-.475,.285),(w-.445,.285)],'Gold',8,pi/8)
    q.tube((u,-.12,w-.08),(u,-.12,w+.02),.012,'Radweiß',n=3)


b = city_parts()
q = Plot(b,RX,RD,0.,RT)
for s in (-1,1):
    v = s*SPUR
    reif(q,RAD,v,NABE,.055,'Radweiß')
    reif(q,INNEN,v,NABE,.04,'Radweiß')
    reif(q,3.2,v,NABE,.022,'Radstahl',54,4)
    reif(q,1.6,v,NABE,.028,'Radstahl',36,4)
    for k in range(72):
        a = k*tau/72
        q.tube(rund(INNEN,a,v),rund(RAD,a+tau/144,v),.014,'Radweiß',n=3)
        q.tube(rund(RAD,a+tau/144,v),rund(INNEN,a+tau/72,v),.014,'Radweiß',n=3)
    for k in range(SPEICHEN):                # ladder spokes that taper towards the rim
        a = (k+.5)*tau/SPEICHEN
        traeger(q,rund(.42,a,1.35*v),rund(INNEN,a,v),.17,.022,'Radstahl',9,(-sin(a),0.,cos(a)),.8)
FARBEN = 'Rot','Gelb','Blau','Türkis'
for k in range(36):
    a = (k+.25)*tau/36
    q.tube(rund(RAD,a,-SPUR),rund(RAD,a,SPUR),.018,'Stahl',n=4)
    u, _, w = rund(RAD,a)
    gondel(q,u,w,FARBEN[k%4],'Weiß' if k%2 else FARBEN[(k+2)%4])
for k in range(72):                          # painted shields between the two hoops
    a = k*tau/72
    q.face([rund(INNEN+.03,a+.01,-SPUR-.03),rund(INNEN+.03,a+tau/72-.01,-SPUR-.03),rund(RAD-.09,a+tau/144,-SPUR-.03)],FARBEN[k//2%4])
LV = -SPUR-.085                              # the light strips hang in front of the spokes
for k in range(SPEICHEN):
    a, h = (k+.5)*tau/SPEICHEN, pi/SPEICHEN
    q.face([rund(.84,a-h+.03,LV-.13),rund(.84,a+h-.03,LV-.13),rund(1.56,a,LV-.11)],'Rot' if k%2 else 'Blau')
    leiste(q,rund(.86,a,LV-.145),rund(1.54,a,LV-.13),.06,'Birne gold')
    leiste(q,rund(1.7,a,LV-.09),rund(3.14,a,LV-.04),.065,'Birne rot' if k%2 else 'Birne türkis')
    leiste(q,rund(3.28,a,LV-.03),rund(4.66,a,LV),.065,'Birne blau' if k%2 else 'Birne gold')
    for s in (-1,1):                         # two wreaths of rays between the spokes
        t = .006*s                           # neighbours that meet at a tip lie one before the other
        leiste(q,rund(1.68,a+s*.1,LV-.07+t),rund(3.14,a+s*h,LV-.05+t),.05,'Birne gold')
        leiste(q,rund(3.26,a+s*h,LV-.05+t),rund(4.64,a+s*.03,LV-.01+t),.05,'Birne türkis' if k%2 else 'Birne rot')
for k in range(108):
    birne(q,*rund(RAD,k*tau/108,-SPUR-.075),.052,'Birne')
for k in range(72):
    birne(q,*rund(INNEN,k*tau/72,-SPUR-.06),.036,BUNT[k//2%4])
reif(q,.82,-.74,NABE,.055,'Gold',40,5)
q.face([rund(.82,-k*tau/40,-.73) for k in range(40)][::-1],'Nachtblau')
stern = [rund(.7 if k%2 else .3,pi/2+k*pi/12,-.755) for k in range(24)]
for a,c in zip(stern,stern[1:]+stern[:1]):
    q.face([a,c,(0.,-.79,NABE)],'Birne gold')
for k in range(24):
    birne(q,*rund(.82,k*tau/24,-.8),.038,'Birne')
q.tube((0.,-.72,NABE),(0.,1.,NABE),.2,'Radweiß',n=12)
for s in (-1,1):                             # the two trestles that carry the axle
    for t in (-1,1):
        traeger(q,(t*2.85,s*1.42,.18),(t*.14,s*.88,NABE+.1),.2,.045,'Radweiß',12,spitz=.7)
    traeger(q,(-1.7,s*1.19,2.6),(1.7,s*1.19,2.6),.16,.03,'Radweiß',9,(0.,0.,1.))
    q.tube((0.,s*.88-.09,NABE),(0.,s*.88+.09,NABE),.31,'Radweiß',n=20)
q.face([(.23*cos(k*tau/20),-.975,NABE+.23*sin(k*tau/20)) for k in range(20)],'Rot')
q.face([(.15*cos(k*tau/16),-.982,NABE+.15*sin(k*tau/16)) for k in range(16)],'Birne gold')
for t in (-1,1):
    birnen(q,(t*2.82,-1.5,.4),(t*.2,-.97,NABE-.1),.2,'Birne',.042)
q.block(0.,0.,.08,7.6,3.7,.16,'Nachtblau')
q.block(0.,0.,.17,7.5,3.6,.03,'Holz')
b.draw('Riesenrad',0,0,0)

b = city_parts()                             # a Roman portico at its foot
q = Plot(b,RX,RD,0.,RT)
V = -1.95
q.block(0.,V,.12,6.8,.5,.24,'Weiß')
q.block(0.,V-.34,.05,7.1,.3,.1,'Weiß')
for i in range(12):
    u = (i-5.5)*.575
    lathe(q,u,V-.06,[(.24,.105),(.29,.105),(.31,.078),(.98,.064),(1.,.085),(1.05,.1)],'Weiß',10)
    q.block(u,V-.06,1.07,.24,.24,.05,'Gold')
q.block(0.,V,1.17,6.7,.36,.15,'Weiß')
q.block(0.,V,1.27,6.86,.46,.05,'Gold')
birnen(q,(-3.3,V-.2,1.17),(3.3,V-.2,1.17),.16,BUNT,.034)
polygon(q,[(-1.35,1.3),(1.35,1.3),(0.,1.9)],V-.2,.3,'Weiß')
q.face([(-1.02,V-.215,1.36),(1.02,V-.215,1.36),(0.,V-.215,1.8)],'Nachtblau')
for t in (-1,1):
    birnen(q,(t*1.3,V-.23,1.36),(0.,V-.23,1.94),.15,'Birne gold',.034)
    q.block(t*3.15,V,1.42,.34,.34,.24,'Weiß')
    lathe(q,t*3.15,V,[(1.54,.05),(1.6,.12),(1.76,.15),(1.84,.09),(1.92,.13)],'Gold',10)
stern = [(.2*cos(pi/2+k*pi/8)*(1. if k%2 == 0 else .45),V-.23,1.54+.2*sin(pi/2+k*pi/8)*(1. if k%2 == 0 else .45)) for k in range(16)]
for a,c in zip(stern,stern[1:]+stern[:1]):
    q.face([a,c,(0.,V-.25,1.54)],'Birne gold')
b.draw('Riesenrad • Portikus',0,0,0)


group('11  •  Kirmes')
KLEIDER = 'cf4a35','e3b03a','3f74ad','f1eadc','4f8560','8c4c7c','dd7d39','34425c','7fb2c8','b8b2a6'


def mensch(q, u, v, z, h=.38, m=None, sitzt=False):
    """A visitor made of four tapered pieces, standing or on a seat at z."""
    haut, haar, hose = hand.choice(('c1845a','ebad87','8d5a43','dba27c')), hand.choice(('49342a','2a211d','c9a279','7a4a2c')), hand.choice(('293445','443b3a','4a595f','6b5a48'))
    if sitzt:
        q.block(u,v-.12*h,z+.04*h,.2*h,.34*h,.12*h,hose)
        z -= .36*h
    else:
        q.vertical(u,v,z,z+.47*h,.07*h,hose,.105*h,5)
    q.vertical(u,v,z+.44*h,z+.82*h,.11*h,m or hand.choice(KLEIDER),.14*h,5)
    q.vertical(u,v,z+.82*h,z+.94*h,.065*h,haut,.08*h,5)
    q.vertical(u,v,z+.93*h,z+1.01*h,.088*h,haar,.055*h,5)


def schirm(q, reihen, ms, n=16, u=0., v=0.):
    """A pleated roof. The rows are (radius, height) from the rim to the tip, the colour changes from pleat to pleat."""
    for i in range(n):
        a, c = i*tau/n, (i+1)*tau/n
        for (r,z),(s,y) in zip(reihen,reihen[1:]):
            p = [(u+r*cos(a),v+r*sin(a),z),(u+r*cos(c),v+r*sin(c),z),(u+s*cos(c),v+s*sin(c),y),(u+s*cos(a),v+s*sin(a),y)]
            q.face(p[:3] if s < .001 else p,ms[i%len(ms)])


def kranz(q, r, z, n, ms, gr=.034, u=0., v=0.):
    """A ring of bulbs on the side that is seen."""
    ms = (ms,) if isinstance(ms,str) else ms
    for k in range(n):
        a = k*tau/n
        if sin(a) < .3:
            birne(q,u+(r+.02)*cos(a),v+(r+.02)*sin(a)-.01,z,gr,ms[k%len(ms)])


def volant(q, r, z, h, n, ms, zier=None):
    """The scalloped edge of a canopy with a painted shield on every flap."""
    for i in range(n):
        a, c = i*tau/n, (i+1)*tau/n
        m = (a+c)/2
        q.face([(r*cos(a),r*sin(a),z-.72*h),(r*cos(m),r*sin(m),z-h),(r*cos(c),r*sin(c),z-.72*h),(r*cos(c),r*sin(c),z),(r*cos(a),r*sin(a),z)],ms[i%len(ms)])
        if zier and sin(m) < .3:
            o = Plot(q,(r+.012)*cos(m),(r+.012)*sin(m),z-.44*h,m+pi/2)
            w = .55*r*sin(pi/n)
            o.face([(0.,0.,-.3*h),(w,0.,0.),(0.,0.,.3*h),(-w,0.,0.)],zier)


def felder(q, r, z, w, h, n, ms, rahmen=None):
    """Panels around a column with n sides."""
    for k in range(n):
        a = (k+.5)*tau/n
        if sin(a) < .5:
            o = Plot(q,r*cos(pi/n)*cos(a),r*cos(pi/n)*sin(a),0.,a+pi/2)
            if rahmen:
                tafel(o,0.,z,w,h,rahmen,-.012)
            tafel(o,0.,z+.05*h,.78*w,.9*h,ms[k%len(ms)],-.02)


def kettenflieger(q, r=1.95):
    """The chair ride at rest, with its painted canopy."""
    lathe(q,0,0,[(0.,r+.2),(.15,r+.2)],'Nachtblau',28)
    lathe(q,0,0,[(.15,r+.14),(.17,r+.14)],'Holz',28)
    lathe(q,0,0,[(.17,.62),(.42,.6),(.5,.46),(2.62,.4)],'Creme',12)
    felder(q,.47,.6,.22,.85,12,('Rot','Nachtblau'),'Gold')
    felder(q,.45,1.6,.2,.8,12,('Budenlicht','Rot'),'Gold')
    volant(q,r,3.02,.46,24,('Rot','Creme','Nachtblau','Creme'),'Gold')
    schirm(q,[(r,3.02),(.9*r,3.2),(.5*r,3.46),(.42,3.62)],('Rot','Creme'),24)
    lathe(q,0,0,[(3.6,.42),(3.68,.5),(3.92,.46)],'Nachtblau',12)
    felder(q,.5,3.69,.17,.2,12,('Gold','Rot'))
    schirm(q,[(.5,3.92),(.3,4.12),(.1,4.24),(0.,4.6)],('Gold','Rot'),12)
    kranz(q,r,3.04,48,('Birne','Birne gold','Birne rot'),.04)
    kranz(q,r,2.68,24,'Birne türkis',.036)
    kranz(q,.7*r,3.37,24,'Birne gold')
    kranz(q,.5,3.93,16,'Birne')
    for k in range(36):
        aussen = k < 24
        a, s = (k/24+.02 if aussen else (k-24)/12+.045)*tau, 1.76 if aussen else 1.3
        o = Plot(q,s*cos(a),s*sin(a),0.,a+pi)
        for e in (-.055,.055):
            o.tube((e,0.,.78),(.4*e,0.,2.85),.0075,'Stahl',n=3)
        o.block(0.,0.,.68,.13,.12,.025,('Rot','Gelb','Blau')[k%3])
        o.block(0.,.055,.75,.13,.018,.13,('Rot','Gelb','Blau')[k%3])
        if hand.random() < .55:
            mensch(o,0.,0.,.7,.34,sitzt=True)
    for k in range(26):                      # a fence round the stage, open towards the front
        a = k*tau/26
        if abs(a-1.5*pi) > .3:
            q.vertical((r+.16)*cos(a),(r+.16)*sin(a),.17,.42,.014,'Gold',n=4)
    reif_flach(q,r+.16,.42,.012,'Gold')


def reif_flach(q, r, z, dick, m, n=28):
    """A level hoop."""
    rings(q,[[((r+dick*cos(t))*cos(a),(r+dick*cos(t))*sin(a),z+dick*sin(t)) for t in (0.,tau/4,tau/2,3*tau/4)] for a in (-i*tau/n for i in range(n+1))],m,False)


def pferd(q, m, k=1., decke='Rot'):
    """A carousel horse that looks along +u, its feet at z=0."""
    q.tube((-.13*k,0.,.2*k),(.1*k,0.,.21*k),.052*k,m,.047*k,6)
    q.tube((.08*k,0.,.2*k),(.18*k,0.,.36*k),.042*k,m,.028*k,5)
    q.tube((.165*k,0.,.365*k),(.26*k,0.,.3*k),.03*k,m,.018*k,5)
    for s,(u,e) in zip((-1,1,-1,1),((-.11,-.2),(-.09,-.02),(.07,.19),(.08,.07))):
        q.tube((u*k,s*.028*k,.19*k),(e*k,s*.028*k,.02*k),.015*k,m,.011*k,3)
    q.tube((-.13*k,0.,.22*k),(-.2*k,0.,.08*k),.02*k,'Gold',.004*k,3)
    q.block(-.01*k,0.,.255*k,.12*k,.112*k,.03*k,decke)


def karussell(q, r=1.42):
    """A carousel on two floors, cream and gold, with horses all round."""
    lathe(q,0,0,[(0.,r+.16),(.14,r+.16)],'Rot',24)
    lathe(q,0,0,[(.14,r+.1),(.16,r+.1)],'Holz',24)
    lathe(q,0,0,[(.16,.5),(1.2,.5)],'Creme',12,caps=False)
    felder(q,.5,.3,.2,.75,12,('Budenlicht','Rosa'),'Gold')
    lathe(q,0,0,[(1.2,r),(1.3,r)],'Creme',24)
    volant(q,r+.012,1.3,.24,24,('Rosa','Creme'),'Gold')
    lathe(q,0,0,[(1.3,.42),(2.3,.42)],'Creme',12,caps=False)
    felder(q,.42,1.42,.17,.72,12,('Rosa','Budenlicht'),'Gold')
    reif_flach(q,r-.05,1.52,.014,'Gold',24)
    volant(q,r-.02,2.5,.3,24,('Türkis','Creme'),'Gold')
    schirm(q,[(r-.02,2.5),(.8*r,2.72),(.36*r,2.95),(.2,3.12)],('Creme','Rosa','Creme','Türkis'),24)
    lathe(q,0,0,[(3.1,.2),(3.16,.26),(3.34,.24)],'Gold',12)
    schirm(q,[(.26,3.34),(.1,3.5),(0.,3.86)],('Rosa','Gold'),12)
    kranz(q,r+.01,1.31,36,('Birne','Birne gold'))
    kranz(q,r-.02,2.52,36,('Birne','Birne rosa'),.036)
    kranz(q,.6*r,2.86,18,'Birne gold')
    for k in range(24):
        a = k*tau/24
        if k%2 == 0:
            q.vertical((r-.07)*cos(a),(r-.07)*sin(a),.16,1.2,.02,'Gold',n=5)
            q.vertical((r-.08)*cos(a),(r-.08)*sin(a),1.3,2.36,.017,'Gold',n=5)
        q.vertical((r-.05)*cos(a),(r-.05)*sin(a),1.3,1.52,.01,'Weiß',n=3)
    for e,s,n in ((.16,.8*r,12),(.16,.55*r,8),(1.3,.72*r,10)):
        for k in range(n):
            a = (k+.5)*tau/n
            if sin(a) < .75:
                hub = .06+.05*sin(2.4*k)
                q.vertical(s*cos(a),s*sin(a),e,e+1.04,.009,'Gold',n=3)
                pferd(Plot(q,s*cos(a),s*sin(a),e+hub,a+pi/2),('Weiß','Schwarz','Weiß','Eiche','Creme')[k%5],1.05,FARBEN[k%4])


def fallturm(q, h=8.6):
    """The drop tower, its ring of seats on the way up."""
    q.block(0.,0.,.1,2.5,2.2,.2,'Nachtblau')
    q.block(0.,0.,.21,2.4,2.1,.03,'Stahl')
    for s in (-1,1):
        for t in (-1,1):
            q.vertical(s*.27,t*.27,.2,h,.045,'Weiß',n=5)
    n = 22
    for i in range(n):
        z, y = .3+(h-.4)*i/n, .3+(h-.4)*(i+1)/n
        s = 1 if i%2 else -1
        q.tube((-s*.27,-.27,z),(s*.27,-.27,y),.018,'Weiß',n=3)
        for e in (-1,1):
            q.tube((e*.27,-s*.27,z),(e*.27,s*.27,y),.018,'Weiß',n=3)
        m = ('Birne blau','Birne türkis','Birne rosa','Birne gold')[4*i//n]
        for e in (-1,1):                     # arrows of light that point upwards
            leiste(q,(e*.24,-.34,z),(e*.012,-.34,z+.26),.055,m)
    z = 3.4
    lathe(q,0,0,[(z,.5),(z+.55,.5)],'Türkis',12,caps=False)
    lathe(q,0,0,[(z-.1,.6),(z-.02,.78),(z+.03,.78)],'Nachtblau',16)
    for k in range(16):
        a = (k+.5)*tau/16
        o = Plot(q,.68*cos(a),.68*sin(a),z+.03,a+pi/2)
        o.block(0.,.05,.16,.19,.07,.3,FARBEN[k%4])
        if sin(a) < .4:
            mensch(o,0.,-.05,.06,.3,sitzt=True)
    kranz(q,.79,z,20,'Birne')
    lathe(q,0,0,[(h-.5,.42),(h-.3,.62),(h-.1,.62),(h+.05,.42)],'Rot',12)
    kranz(q,.62,h-.2,20,('Birne','Birne gold'),.045)
    for k in range(8):                       # a star on top
        a = k*tau/8
        leiste(q,(0.,-.05,h+.55),(.62*cos(a),-.05,h+.55+.62*sin(a)),.05,'Birne gold' if k%2 else 'Birne rot')
        birne(q,.66*cos(a),-.07,h+.55+.66*sin(a),.055,'Birne')
    birne(q,0.,-.09,h+.55,.12,'Birne')
    q.vertical(0.,0.,h,h+.6,.05,'Weiß',n=5)
    for s in (-1,1):                         # the cashier and a gate
        q.block(s*.95,-.95,.55,.42,.36,.66,'Türkis')
        tafel(Plot(q,s*.95,-1.13),0.,.5,.3,.24,'Budenlicht')
        schirm(q,[(.36,.88),(0.,1.12)],('Rot','Weiß'),8,s*.95,-.95)


def achterbahn(q, r=1.75, hoch=4.7):
    """A steel coaster: up at the back, down through the loop, round the bend and over two humps to the station."""
    auf = (0.,0.,1.)
    pkt = [((9.4,2.8,.8),auf),((8.5,3.2,1.3),auf),((7.3,3.3,2.9),auf),((6.3,3.3,3.9),auf),((5.,3.3,4.1),auf),((3.7,3.2,4.1),auf),((2.8,2.9,3.85),auf),((1.9,2.2,2.55),auf),((1.,1.4,.95),auf)]
    for k in range(13):                      # the loop, a drop that is narrower at the top
        t = tau*k/12
        u, w = -(r-.22*(1-cos(t)))*sin(t), .55+hoch/2*(1-cos(t))
        pkt.append(((u,.9-.75*k/12,w),(-.9*u,0.,.45+hoch*.55-w) if 1 < k < 11 else auf))
    pkt += [((-1.6,-.1,.75),(0.,-.2,1.)),((-2.7,-.8,1.),(.55,-.2,1.)),((-2.9,-1.9,1.1),(.7,.1,1.)),((-2.,-2.8,.95),(.45,.4,1.)),((-.6,-3.,1.35),auf),((.9,-3.,.7),auf),((2.4,-3.,1.25),auf),((3.9,-3.,.6),auf),
            ((5.4,-3.,.6),auf),((7.2,-3.,.6),auf),((8.8,-2.6,.6),(-.3,.2,1.)),((9.9,-1.2,.6),(-.5,.1,1.)),((10.2,.4,.62),(-.5,-.1,1.)),((10.1,1.8,.7),(-.4,-.3,1.))]
    pkt = [(*p,*h) for p,h in pkt]
    l, weg = len(pkt), []
    for i in range(l):
        for t in (j/5 for j in range(5)):
            weg.append([.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3) for a,b,c,e in zip(*(pkt[(i+k-1)%l] for k in range(4)))])
    n, gleis, holm, seit = len(weg), ([],[]), [], 0.
    for i,p in enumerate(weg):
        P, U = Vector(p[:3]), Vector(p[3:])
        T = (Vector(weg[(i+1)%n][:3])-Vector(weg[i-1][:3])).normalized()
        S = T.cross(U).normalized()
        U = S.cross(T)
        for s,g in zip((-1,1),gleis):
            g.append(P+S*s*.115)
        holm.append(P-U*.14)
        q.tube(P-S*.115,P+S*.115,.013,'Rot',n=3)
        if i%2 == 0:
            for s in (-1,1):
                q.tube(P+S*s*.115,P-U*.14,.011,'Rot',n=3)
        seit += (P-Vector(weg[i-1][:3])).length if i else 0.
        if U.z > .55 and P.z > .5 and seit > .95:
            seit = 0.
            q.vertical(holm[-1].x,holm[-1].y,0.,holm[-1].z,.042,'Weiß',n=5)
    for g in gleis:
        schlauch(q,g,.024,'Rot',4,True)
    schlauch(q,holm,.05,'Rot',5,True)
    for s in (-1,1):                         # trestles beside the loop
        traeger(q,(s*2.5,1.1,0.),(s*1.62,.75,2.9),.22,.035,'Weiß',7,(0.,1.,0.))
        traeger(q,(s*1.3,1.6,0.),(s*.55,.75,hoch+.75),.2,.032,'Weiß',11,(0.,1.,0.),.5)
    q.tube((-.6,.75,hoch+.72),(.6,.75,hoch+.72),.05,'Weiß',n=5)
    for i in range(46,104):                  # bulbs on the outside of the loop
        p = holm[i]
        birne(q,p.x,p.y-.07,p.z,.042,BUNT[i%4])
    for k in range(5):                       # the train at the top of the lift
        p, o = Vector(weg[17+2*k][:3]), Vector(weg[18+2*k][:3])
        h = atan2(o.y-p.y,o.x-p.x)
        w = Plot(q,p.x,p.y,p.z+.02,h)
        w.block(0.,0.,.1,.4,.25,.15,'Gelb' if k%2 else 'Türkis')
        for s in (-.06,.06):
            mensch(w,-.02,s,.12,.3,sitzt=True)
    q.block(5.6,-3.,.2,4.6,1.5,.4,'Nachtblau')   # the station
    for u in (3.5,5.6,7.7):
        for v in (-3.66,-2.34):
            q.vertical(u,v,.4,1.42,.035,'Gold',n=6)
    for i in range(12):
        u0, u1 = 3.2+.4*i, 3.6+.4*i
        m = 'Rot' if i%2 else 'Weiß'
        q.face([(u0,-3.85,1.4),(u1,-3.85,1.4),(u1,-3.,1.75),(u0,-3.,1.75)],m)
        q.face([(u1,-2.15,1.4),(u0,-2.15,1.4),(u0,-3.,1.75),(u1,-3.,1.75)],m)
        q.face([(u0,-3.86,1.3),(u0/2+u1/2,-3.86,1.22),(u1,-3.86,1.3),(u1,-3.86,1.4),(u0,-3.86,1.4)],m)
    birnen(q,(3.2,-3.9,1.42),(8.,-3.9,1.42),.16,BUNT)


def scooter(q, w=4.8, l=2.9):
    """Bumper cars under a wide lit roof."""
    q.block(0.,0.,.08,w+.5,l+.5,.16,'Blau')
    q.block(0.,0.,.17,w,l,.03,'Schwarz')
    for u in (-w/2,-w/6,w/6,w/2):
        for v in (-l/2,l/2):
            q.block(u,v,.8,.09,.09,1.24,'Weiß')
            birnen(q,(u,v-.06,.3),(u,v-.06,1.3),.17,'Birne türkis',.03)
    q.block(0.,0.,1.46,w+.5,l+.5,.1,'Nachtblau')
    frieze(q,0.,0.,[(1.51,w+.4,l+.4),(1.72,.6*w,.4*l)],'Türkis')
    n = 12
    for i in range(n):                       # the front: a wave of painted fans
        u0, u1 = (w+.5)*(i/n-.5), (w+.5)*((i+1)/n-.5)
        z = 1.78+.32*sin(pi*(i+.5)/n)
        q.face([(u0+.01,-l/2-.27,1.42),(u1-.01,-l/2-.27,1.42),(u1-.01,-l/2-.27,z),((u0+u1)/2,-l/2-.27,z+.13),(u0+.01,-l/2-.27,z)],FARBEN[i%4])
        for k,t in enumerate((-.12,0.,.12)):
            leiste(q,((u0+u1)/2,-l/2-.284-.006*k,1.46),((u0+u1)/2+t,-l/2-.284-.006*k,z-.02),.026,'Birne gold' if k%2 else 'Birne')
    birnen(q,(-w/2-.25,-l/2-.3,1.41),(w/2+.25,-l/2-.3,1.41),.15,BUNT)
    for i in range(11):
        o = Plot(q,hand.uniform(-.42,.42)*w,l*(-.4+.08*((i*4)%11)),.185,hand.uniform(0,tau))
        lathe(o,0,0,[(0.,.17),(.07,.19),(.1,.16)],'Schwarz',8)
        o.block(0.,0.,.14,.27,.2,.12,(*FARBEN,'Orange','Rosa')[i%6])
        o.vertical(-.1,0.,.15,1.22,.007,'Stahl',n=3)
        mensch(o,-.03,.04,.16,.3,sitzt=True)


def geisterbahn(q, w=4.6, l=2.6):
    """The ghost train: a painted castle front, two portals and a white sheet of a ghost."""
    q.block(0.,.2,.95,w-.3,l-.6,1.9,'Violett')
    q.block(0.,.2,1.94,w-.2,l-.5,.1,'Schwarz')
    v = -l/2+.35
    polygon(q,[(-w/2,.12),(w/2,.12),(w/2,2.7),(w/2-.3,3.2),(w/2-.6,2.7),(w/2-.6,2.1),(w/2-1.1,2.1),(w/2-1.1,2.35),(.75,2.35),(.75,2.75),(0.,3.35),(-.75,2.75),(-.75,2.35),(1.1-w/2,2.35),(1.1-w/2,2.1),(.6-w/2,2.1),(.6-w/2,2.7),(.3-w/2,3.2),(-w/2,2.7)],v,.14,'Nachtblau')
    for s in (-1,1):
        bogen = [(s*1.35+.5*cos(t),.2+.62+.5*sin(t)) for t in (pi*k/10 for k in range(11))]
        q.face([(u,v-.012,z) for u,z in [(s*1.35-.5,.2),(s*1.35+.5,.2),*bogen]],'Schwarz')
        for (u0,z0),(u1,z1) in zip(bogen,bogen[1:]):
            leiste(q,(u0,v-.03,z0),(u1,v-.03,z1),.07,'Birne grün')
        for e in (-.18,.18):                 # eyes in the dark
            birne(q,s*1.35+e,v-.03,.78,.055,'Birne rot')
        tafel(Plot(q,s*(w/2-.3),v),0.,2.2,.26,.36,'Birne gold')
        birnen(q,(s*w/2,v-.03,2.72),(s*(w/2-.3),v-.03,3.2),.15,'Birne rosa')
    birnen(q,(.75,v-.03,2.75),(0.,v-.03,3.35),.15,'Birne rosa')
    birnen(q,(-.75,v-.03,2.75),(0.,v-.03,3.35),.15,'Birne rosa')
    lathe(q,0.,v-.18,[(.8,.52),(1.05,.46),(1.7,.4),(2.1,.36),(2.4,.24),(2.52,.08)],'Weiß',12)
    for s in (-1,1):
        q.tube((s*.3,v-.25,1.75),(s*.78,v-.4,2.2),.12,'Weiß',.07,6)
        q.tube((s*.13,v-.5,2.12),(s*.13,v-.56,2.12),.07,'Schwarz',n=8)
    q.tube((0.,v-.54,1.86),(0.,v-.6,1.86),.08,'Schwarz',n=8)
    q.block(0.,v-.75,.1,w,1.1,.2,'Schwarz')
    for t in (-.12,.12):
        q.block(0.,v-.72+t,.215,w-.2,.03,.03,'Stahl')
    for u in (-.55,.5):
        o = Plot(q,u,v-.72,.23)
        o.block(0.,0.,.12,.44,.34,.18,'Violett')
        o.block(-.19,0.,.28,.06,.34,.2,'Rot')
        for s in (-.07,.07):
            mensch(o,0.,s,.16,.3,sitzt=True)


def schiffschaukel(q, h=3.3):
    """The big swing boat, moored between its trestles."""
    q.block(0.,0.,.09,4.2,1.9,.18,'Rot')
    for s in (-1,1):
        for t in (-1,1):
            traeger(q,(t*1.35,s*.78,.18),(t*.08,s*.66,h),.16,.04,'Weiß',9)
        birnen(q,(s*1.35,-.86,.3),(s*.08,-.74,h-.1),.17,('Birne gold','Birne rot'))
    q.tube((0.,-.8,h),(0.,.8,h),.07,'Gold',n=8)
    for s in (-1,1):
        for t in (-1,1):
            q.tube((0.,s*.36,h),(t*1.05,s*.36,1.05),.025,'Gold',n=4)
    halt = [(-1.75,.1,1.42,1.72),(-1.4,.3,.88,1.36),(-.8,.42,.55,1.06),(0.,.46,.45,.98),(.8,.42,.55,1.06),(1.4,.3,.88,1.36),(1.75,.1,1.42,1.72)]
    rumpf(q,[(u,w,lo,.55*lo+.45*hi,hi) for u,w,lo,hi in halt],'Rot','Eiche','Holz')
    for (u,w,lo,hi),(e,x,ln,hn) in zip(halt,halt[1:]):
        leiste(q,(u,-w-.012,hi-.07),(e,-x-.012,hn-.07),.05,'Gold')
        for t in (.25,.75):
            birne(q,u+(e-u)*t,-w-(x-w)*t-.03,.6*(lo+(ln-lo)*t)+.4*(hi+(hn-hi)*t),.035,'Birne')
    q.tube((1.68,0.,1.62),(1.98,0.,2.25),.06,'Gold',.03,6)
    for u in (-1.,-.6,-.2,.2,.6,1.):
        for v in (-.2,.15):
            mensch(q,u,v,.86+.24*abs(u),.32,sitzt=True)


def rumpf(q, halt, m, unten='Unterwasser', oberseite=None):
    """A hull from (u, half width, keel, waterline, deck) sections."""
    rows = [[(u,-w,hi),(u,-w,mid),(u,-.8*w,lo),(u,.8*w,lo),(u,w,mid),(u,w,hi)] for u,w,lo,mid,hi in halt]
    for p,r in zip(rows,rows[1:]):
        for k in range(5):
            q.face([p[k],p[k+1],r[k+1],r[k]],m if k in (0,4) else unten)
        q.face([p[0],r[0],r[5],p[5]],oberseite or m)
    q.face(rows[0],m)
    q.face(rows[-1][::-1],m)


def wildwasser(q):
    """The log flume: a blue channel on trestles, a rocky hill and the drop into the pool."""
    rinne = Weg([(-3.2,-.9),(-3.4,.6),(-2.4,1.9),(0.,2.2),(2.2,1.9),(3.1,.9),(2.6,-.2),(1.5,-.8),(.1,-1.1),(-1.7,-1.4)],8)
    hoch = lambda t: .5+2.7*sanft((t-.14)/.42) if t < .66 else .4+2.8*(1.-sanft((t-.66)/.29))
    n, reihe = 56, []
    for i in range(n+1):
        s, z = i/n*rinne.length, hoch(i/n)
        o, p, e, f = (rinne.at(s,u)[:2] for u in (.28,.23,-.23,-.28))
        reihe.append([(*o,z-.06),(*o,z+.2),(*p,z+.2),(*p,z),(*e,z),(*e,z+.2),(*f,z+.2),(*f,z-.06)])
        if i%2 == 0 and z > .45:
            for u in (.25,-.25):
                q.vertical(*rinne.at(s,u)[:2],0.,z-.03,.03,'Eiche',n=4)
        if i > 36:
            x, d, _ = rinne.at(s,.25)
            birne(q,x,d-.04,z+.24,.04,'Birne türkis' if i%2 else 'Birne')
    for a,c in zip(reihe,reihe[1:]):
        for k in range(7):
            q.face([a[k],c[k],c[k+1],a[k+1]],'Rinnenwasser' if k == 3 else 'Türkis')
    for u,v,r,h in ((2.7,.7,.95,2.75),(3.5,.1,.7,1.9),(2.1,1.2,.8,2.1),(1.2,1.4,.6,1.2)):
        fels = Random(round(97*u))           # papier-mâché rocks
        lathe(q,u,v,[(0.,r),(.35*h,.86*r*fels.uniform(.9,1.1)),(.7*h,.62*r*fels.uniform(.85,1.1)),(h,.3*r)],'Kanalstein',9,fels.random())
    q.block(-2.6,-1.5,.16,2.9,1.5,.32,'Türkis')
    q.face([(-3.95,-2.15,.335),(-1.25,-2.15,.335),(-1.25,-.85,.335),(-3.95,-.85,.335)],'Rinnenwasser')
    for t in (.02,.36,.63):
        x, d, h = rinne.at(t*rinne.length)
        o = Plot(q,x,d,hoch(t)+.02,h)
        o.tube((-.36,0.,.09),(.36,0.,.09),.15,'Eiche',n=8)
        for e in (-.15,.12):
            mensch(o,e,0.,.2,.3,sitzt=True)


def bude(q, w=1.5, l=.66, h=.72, ms=('Rot','Weiß'), art=0):
    """A stall: counter, lit shelves full of prizes, a striped awning and a row of bulbs."""
    q.block(0.,.04,.15,w,l-.08,.3,ms[0] if ms[0] != 'Weiß' else 'Nachtblau')
    q.block(0.,-l/2+.05,.315,w+.05,.16,.03,'Holz')
    q.block(0.,l/2-.03,.3+h/2,w,.05,h-.3,'Creme')
    for s in (-1,1):
        q.block(s*(w/2-.02),.03,.3+(h-.3)/2,.04,l-.12,h-.3,'Creme')
    q.face([(-w/2+.04,l/2-.075,.3),(w/2-.04,l/2-.075,.3),(w/2-.04,l/2-.075,h),(-w/2+.04,l/2-.075,h)],'Budenlicht')
    for i in range(round(w/.19)):            # sweets, bears and gingerbread hearts
        u = (i+.5)*.19-w/2+.02
        z = .33 if i%2 else .47
        q.block(u,-.02+.16*(i%2),z+.05,.11,.09,hand.uniform(.08,.14),hand.choice((*FARBEN,'Rosa','Orange','Tanne','Grün')))
    if hand.random() < .8:
        mensch(q,hand.uniform(-.3,.3)*w,.1,.08,.38)
    n = max(5,round(w/.2))
    for i in range(n):
        u0, u1 = (w+.12)*(i/n-.5), (w+.12)*((i+1)/n-.5)
        m = ms[i%len(ms)]
        q.face([(u0,-l/2-.34,h-.1),(u1,-l/2-.34,h-.1),(u1,-.02,h+.16),(u0,-.02,h+.16)],m)
        q.face([(u1,l/2+.05,h),(u0,l/2+.05,h),(u0,-.02,h+.16),(u1,-.02,h+.16)],m)
        q.face([(u0,-l/2-.345,h-.17),((u0+u1)/2,-l/2-.345,h-.23),(u1,-l/2-.345,h-.17),(u1,-l/2-.345,h-.1),(u0,-l/2-.345,h-.1)],m)
    birnen(q,(-w/2,-l/2-.36,h-.09),(w/2,-l/2-.36,h-.09),.17,('Birne','Birne gold') if art < 2 else BUNT,.032)
    if art:                                  # a painted sign over the awning
        s = .46*w
        q.block(0.,-.06,h+.29,2*s+.04,.05,.3,ms[0] if ms[0] != 'Weiß' else 'Nachtblau')
        polygon(q,[(-.5*s,h+.44),(.5*s,h+.44),(.3*s,h+.58),(0.,h+.64),(-.3*s,h+.58)],-.085,.05,'Gold')
        birnen(q,(-s,-.1,h+.41),(s,-.1,h+.41),.15,'Birne rot' if art == 1 else 'Birne türkis',.03)
        for k in range(5):
            tafel(Plot(q,(k-2)*.34*s,-.085),0.,h+.21,.22*s,.12,'Creme' if art == 1 else 'Gelb',-.008)


def rundbude(q, r=.62, ms=('Rot','Weiß')):
    """A round kiosk under a pointed roof."""
    lathe(q,0,0,[(0.,r),(.32,r)],ms[0],10)
    lathe(q,0,0,[(.32,r+.05),(.35,r+.05)],'Holz',10)
    lathe(q,0,0,[(.35,.5*r),(.8,.5*r)],'Budenlicht',10,caps=False)
    for k in range(10):
        a = k*tau/10
        q.vertical(.96*r*cos(a),.96*r*sin(a),.35,.86,.018,'Weiß',n=4)
        q.block(.76*r*cos(a+.3),.76*r*sin(a+.3),.41,.1,.1,.12,hand.choice((*FARBEN,'Rosa','Orange')))
    volant(q,1.3*r,.92,.14,16,ms)
    schirm(q,[(1.3*r,.92),(.6*r,1.12),(.1,1.36),(0.,1.55)],ms,16)
    kranz(q,1.3*r,.93,20,('Birne','Birne gold'),.03)


def festzelt(q, w=5.2, l=10.5, e=1.05, f=2.85):
    """The big beer tent. Its canvas glows after dark, a timber front with a balcony faces the lanes."""
    n = 22
    for i in range(n):
        v0, v1 = l*(i/n-.5), l*((i+1)/n-.5)
        m = 'Zeltbahn' if i%2 else 'Zeltblau'
        for s in (-1,1):
            p = [(s*(w/2+.16),v0,e-.03),(s*(w/2+.16),v1,e-.03),(s*.25*w,v1,e+.62*(f-e)),(s*.25*w,v0,e+.62*(f-e))]
            o = [p[3],p[2],(0.,v1,f),(0.,v0,f)]
            r = [(s*(w/2+.165),v0,e-.13),(s*(w/2+.165),(v0+v1)/2,e-.19),(s*(w/2+.165),v1,e-.13),(s*(w/2+.165),v1,e-.03),(s*(w/2+.165),v0,e-.03)]
            for g in (p,o,r):
                q.face(g if s > 0 else g[::-1],m)
    q.block(0.,0.,.5,w-.1,l-.1,1.,'Zeltbahn')
    for s in (-1,1):
        o = Plot(q,s*(w/2-.05),0.,0.,s*pi/2)
        for i in range(n//2):                # wide windows in the long sides
            u = l*((i+.5)/(n//2)-.5)
            tafel(o,u,.2,.72*l/(n//2),.58,'Budenlicht')
            o.block(u+l/n,0.,.5,.07,.1,1.,'Tanne')
        q.face([(-s*(w/2+.1),s*(l/2-.02),e-.05),(-s*.25*w,s*(l/2-.02),e+.62*(f-e)),(0.,s*(l/2-.02),f),(s*.25*w,s*(l/2-.02),e+.62*(f-e)),(s*(w/2+.1),s*(l/2-.02),e-.05)],'Zeltbahn')
    v = -l/2-.4                              # the timber front
    polygon(q,[(-2.1,0.),(2.1,0.),(2.1,1.55),(1.35,1.9),(1.35,2.45),(0.,3.2),(-1.35,2.45),(-1.35,1.9),(-2.1,1.55)],v,.36,'Tanne')
    o = Plot(q,0.,v)
    for u in (-1.3,0.,1.3):
        tafel(o,u,.02,.72,.94,'Budenlicht')
    for u in (-1.96,-.65,.65,1.96):
        o.block(u,-.03,.76,.12,.06,1.52,'Holz')
    o.block(0.,-.33,1.17,3.7,.62,.07,'Holz')
    for i in range(19):
        o.block((i-9)*.2,-.61,1.33,.05,.04,.26,'Weiß')
    o.block(0.,-.61,1.47,3.76,.06,.04,'Holz')
    for i in range(17):
        o.block((i-8)*.215,-.68,1.24,.17,.1,.09,('Rot','Rosa')[i%2])
    for u in (-.8,0.,.8):
        tafel(o,u,1.62,.38,.52,'Budenlicht')
    polygon(o,[(-.52,2.36),(.52,2.36),(.62,2.5),(.4,2.72),(0.,2.84),(-.4,2.72),(-.62,2.5)],-.06,.05,'Nachtblau')
    for s in (-1,1):
        birnen(o,(s*1.4,-.03,2.47),(0.,-.03,3.24),.16,'Birne gold')
        birnen(o,(s*2.15,-.03,1.57),(s*1.4,-.03,1.92),.16,'Birne gold')
        birnen(o,(s*.58,-.08,2.42),(0.,-.08,2.78),.13,'Birne',.03)
    birnen(o,(-1.85,-.66,1.13),(1.85,-.66,1.13),.17,('Birne','Birne gold'))
    for i in range(6):                       # pennants along the ridge
        v = l*((i+.5)/6-.5)
        q.vertical(0.,v,f-.05,f+.6,.014,'Weiß',n=4)
        q.face([(0.,v,f+.58),(0.,v,f+.36),(.34,v+.03,f+.47)],FARBEN[i%4])


def stelle(art, name, x, d, turn=A, k=1., **wie):
    """Set up a ride or a building as an object of its own."""
    b = city_parts()
    art(Plot(b,x,d,0.,turn,k),**wie)
    b.draw(name,0,0,0)


plaetze = Plots()
for x,d,w,l,t in ((RX,RD,7.8,5.4,RT),(6.5,-1.5,4.6,4.6,0.),(-7.9,-2.7,3.4,3.4,0.),(-8.3,5.2,2.8,2.6,A),(12.4,8.4,14.,8.4,A),(-13.4,-1.3,5.6,3.6,A),(-19.4,-1.7,4.9,3.8,A),
                  (-15.2,5.9,7.6,5.2,A),(12.4,-1.1,4.4,2.2,A),(18.6,4.4,5.8,12.,-.42)):
    plaetze.reserve(x,d,w,l,t,fixed=True)
stelle(kettenflieger,'Kettenflieger',6.5,-1.5)
stelle(karussell,'Etagenkarussell',-7.9,-2.7)
stelle(fallturm,'Fallturm',-8.3,5.2)
stelle(achterbahn,'Achterbahn',8.7,8.4)
rasen = city_parts()                         # every lawn between the lanes, drawn with the village
for i in range(14):
    for j in range(8):
        g = [(-6.8+13.6*e/14,-4.+k,.027) for e,k in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
        Plot(rasen,12.4,8.4,0.,A).face(g,'Rasen')
b = city_parts()                             # flower beds and a fence round the lawn under its track
q = Plot(b,12.4,8.4,0.,A)
for s in (-1,1):
    for i in range(35):
        q.vertical(6.75*(i/17-1.),s*3.95,0.,.3,.018,'Weiß',n=4)
    q.block(0.,s*3.95,.28,13.5,.022,.026,'Weiß')
    q.block(0.,s*3.95,.16,13.5,.022,.026,'Weiß')
for i in range(260):
    u, v = 6.4*(2.*((i*.618034)%1.)-1.), -3.55+.38*((i*.754878)%1.)
    q.vertical(u,v,.026,.13,.07,('Rot','Gelb','Weiß','Rosa')[int((u+6.4)*1.1)%4],.03,5)
b.draw('Achterbahn • Beete',0,0,0)
stelle(scooter,'Autoscooter',-13.4,-1.3)
stelle(geisterbahn,'Geisterbahn',-19.4,-1.7)
stelle(wildwasser,'Wildwasserbahn',-15.2,5.9)
stelle(schiffschaukel,'Schiffschaukel',12.4,-1.1)
stelle(festzelt,'Festzelt',18.6,4.4,-.42)

STREIFEN = ('Rot','Weiß'),('Blau','Weiß'),('Gelb','Weiß'),('Grün','Weiß'),('Türkis','Creme'),('Orange','Weiß'),('Rot','Gelb'),('Rosa','Weiß')
b = city_parts()


def stand(x, d, turn, **wie):
    """Put up a stall where there is room."""
    w = wie.get('w',1.5)
    if plaetze.fits(x,d,w+.1,1.15,turn):
        plaetze.reserve(x,d,w+.1,1.15,turn,fixed=True)
        bude(Plot(b,x,d,0.,turn),ms=hand.choice(STREIFEN),art=hand.choice((0,1,1,2)),**wie)


def zeile(x0, d0, x1, d1, turn, luecke=.18):
    """A row of stalls side by side."""
    l, s = hypot(x1-x0,d1-d0), 0.
    while s < l:
        w = hand.choice((1.2,1.5,1.5,1.9))
        t = (s+w/2)/l
        stand(x0+(x1-x0)*t,d0+(d1-d0)*t,turn,w=w)
        s += w+luecke


zeile(-6.2,4.1,3.,5.4,A)                     # across the fair behind the wheel
zeile(-7.,9.6,4.4,11.,A)
zeile(-6.6,6.9,3.,8.2,A)
zeile(-26.5,6.,-19.6,6.7,A)
zeile(-11.4,6.6,-9.9,6.8,A)
zeile(3.15,.9,3.7,10.,A+pi/2)                # both sides of the lane to the church
zeile(5.75,1.2,6.05,4.6,A-pi/2)
zeile(-22.6,2.6,-10.6,3.4,A)
zeile(-24.,9.6,-10.,11.2,A)
zeile(8.9,-3.1,10.4,-2.9,A)
zeile(14.4,-3.,15.8,-2.8,A)
zeile(9.4,2.3,14.4,2.9,A)
zeile(-10.7,-5.1,-10.1,-5.,A)
for x,d,ms in ((-10.2,-3.5,STREIFEN[0]),(-16.5,-4.1,STREIFEN[1]),(3.95,-3.3,STREIFEN[6]),(9.6,-.6,STREIFEN[4]),(-5.7,1.7,STREIFEN[7]),(-22.6,-4.,STREIFEN[3]),(14.9,.2,STREIFEN[2])):
    if plaetze.fits(x,d,1.7,1.7):
        plaetze.reserve(x,d,1.7,1.7,fixed=True)
        rundbude(Plot(b,x,d),ms=ms)
b.draw('Buden',0,0,0)

b = city_parts()                             # the beer garden before the tent
q = Plot(b,17.4,-2.4,0.,A)
for i in range(5):
    for j in range(2):
        u, v = 1.35*(i-2),.95*(j-.5)
        q.block(u,v,.2,.95,.24,.03,'Tanne')
        for s in (-1,1):
            q.block(u,v+s*.24,.12,.95,.1,.025,'Tanne')
            q.block(u+s*.38,v,.1,.04,.4,.18,'Stahl dunkel')
            for e in (-.3,0.,.3):
                if hand.random() < .7:
                    mensch(q,u+e,v+s*.24+(.05 if s < 0 else 0.),.13,.36,sitzt=True)
        if (i+j)%2:
            q.vertical(u,v,.2,.86,.014,'Weiß',n=4)
            schirm(q,[(.62,.82),(0.,1.04)],('Gelb','Weiß') if i%2 else ('Rot','Weiß'),10,u,v)
b.draw('Biergarten',0,0,0)


group('12  •  Alt-Crange')


def fachwerk(q, w, h, felder_, stock, z=.14, laden='Grün', giebel=0.):
    """Oak posts, rails and braces on the front of a wall, with windows in the panels between them."""
    t = w/felder_
    for i in range(stock+1):
        tafel(q,0.,z+(h-z-.05)*i/stock,w,.05,'Eiche',-.012)
    for i in range(felder_+1):
        q.block(-w/2+.024+(w-.048)*i/felder_,-.008,(z+h)/2,.048,.02,h-z,'Eiche')
    for j in range(stock):
        z0, z1 = z+(h-z-.05)*j/stock+.05, z+(h-z-.05)*(j+1)/stock
        for i in range(felder_):
            u = -w/2+(i+.5)*t
            if i in (0,felder_-1) and felder_ > 3:
                s = 1 if i == 0 else -1
                leiste(q,(u-s*.42*t,-.013,z0) if s > 0 else (u-s*.42*t,-.013,z0),(u+s*.4*t,-.013,z1),.04,'Eiche')
            elif (i+j)%2 or felder_ < 4:
                tafel(q,u,z0+.3*(z1-z0),.62*t,.56*(z1-z0),'Weiß',-.016)
                tafel(q,u,z0+.34*(z1-z0),.5*t,.48*(z1-z0),'Fenster hell' if hand.random() < .5 else 'Fenster',-.022)
                for s in (-1,1):
                    tafel(q,u+s*.41*t,z0+.3*(z1-z0),.17*t,.56*(z1-z0),laden,-.02)


def giebelfeld(q, w, h, r):
    """The timbered triangle of a gable."""
    for k,y in enumerate((.02,.36,.66)):
        tafel(q,0.,h+y*r,w*(1-y)*.98,.045,'Eiche',-.012)
    for k in range(-2,3):
        u = k*w/6
        hoch = r*(1-abs(u)/(w/2))-.05
        if hoch > .1:
            q.block(u,-.008,h+hoch/2,.042,.02,hoch,'Eiche')
    tafel(q,.26*w/3,h+.09*r,.2*w/1.6,.2*r,'Fenster hell',-.02)
    tafel(q,-.26*w/3,h+.09*r,.2*w/1.6,.2*r,'Fenster',-.02)


def haus(q, w, l, h, r, stock=2, art='fachwerk', dach='Dachziegel'):
    """A house of the old village with its gable to the front. The ridge runs along v."""
    wand = {'fachwerk':'Gefach','putz':'Putz creme','ziegel':'Klinker'}[art]
    q.block(0.,0.,.06,w+.05,l+.05,.13,'Kanalstein')
    q.block(0.,0.,.05+h/2,w,l,h-.1,wand)
    laden = hand.choice(('Grün','Grün','Nachtblau','Rot'))
    for s in (-1,1):
        g = [(-w/2,s*l/2,h),(w/2,s*l/2,h),(0.,s*l/2,h+r)]
        q.face(g if s < 0 else g[::-1],wand)
    for o,breit in waende(q,w,l):
        if art == 'fachwerk':
            fachwerk(o,breit,h,max(3,round(breit/.4)),stock,laden=laden)
        else:
            n = max(2,round(breit/.62))
            for i in range(n):
                for j in range(stock):
                    u, z = ((i+.5)/n-.5)*breit, .1+(h-.1)*(j+.24)/stock
                    tafel(o,u,z,.27,.5*(h-.1)/stock,'Weiß',-.01)
                    tafel(o,u,z+.03,.21,.5*(h-.1)/stock-.06,'Fenster hell' if hand.random() < .45 else 'Fenster',-.016)
                    for s in (-.18,.18):
                        tafel(o,u+s,z,.085,.5*(h-.1)/stock,laden,-.02)
    if art == 'fachwerk':
        giebelfeld(Plot(q,0.,-l/2),w,h,r)
    else:
        tafel(Plot(q,0.,-l/2),0.,h+.16*r,.24,.3*r,'Fenster hell',-.012)
    k = r/(w/2)
    for s in (-1,1):                         # roof, thick enough to show its edge
        a, c = (s*(w/2+.13),h-.13*k), (0.,h+r)
        oben = [(a[0],-l/2-.14,a[1]+.07),(a[0],l/2+.14,a[1]+.07),(0.,l/2+.14,c[1]+.07),(0.,-l/2-.14,c[1]+.07)]
        unten = [(u,v,z-.075) for u,v,z in oben]
        q.face(oben if s > 0 else oben[::-1],dach)
        q.face([unten[0],unten[1],oben[1],oben[0]] if s > 0 else [oben[0],oben[1],unten[1],unten[0]],'Eiche')
        g = [unten[0],oben[0],oben[3],unten[3]]
        q.face(g if s < 0 else g[::-1],'Weiß')
    q.block(.2*w,.18*l,h+.78*r,.17,.2,.62*r,'Klinker dunkel')
    q.block(.2*w,.18*l,h+1.1*r,.22,.25,.05,'Beton')
    tafel(Plot(q,0.,-l/2),hand.choice((-.2,.2))*w,.13,.2,.4,'Grün',-.026)


def garten_(x, d, t, w, l):
    """A patch of lawn with a white fence, beds along the front and a path to the door."""
    Plot(rasen,x,d,0.,t).face([(-w/2,-l/2,.009),(w/2,-l/2,.009),(w/2,l/2,.009),(-w/2,l/2,.009)],'Rasen')
    q = Plot(b,x,d,0.,t)
    q.face([(-.13,-l/2-.01,.016),(.13,-l/2-.01,.016),(.13,-l/2+.62,.016),(-.13,-l/2+.62,.016)],'Kies')
    for s in (-1,1):
        q.block(s*(w/4+.05),-l/2+.02,.2,w/2-.2,.018,.03,'Weiß')
        for i in range(8):
            q.vertical(s*(.17+(w/2-.19)*i/7),-l/2+.02,0.,.27,.016,'Weiß',n=4)
        for i in range(7):
            q.vertical(s*(.24+(w/2-.32)*i/6),-l/2+.14+.05*(i%2),.01,.13,.055,hand.choice(('Rot','Rosa','Gelb','Weiß','Violett')),.02,5)


b = city_parts()
KIRCHE = 6.2, 18.4
plaetze.reserve(*KIRCHE,2.6,4.4,.5,fixed=True)
gasse = Weg([(4.4,-4.8),(4.5,1.),(4.75,8.),(5.,12.5),(4.6,16.),(3.,20.),(2.6,23.)])
for i in range(3):
    for j in range(17):
        x, d = -20.6+2.45*j+1.2*(i%2)+hand.uniform(-.25,.25), 12.6+3.25*i+.03*j+hand.uniform(-.3,.3)
        w, l = hand.uniform(1.6,2.05), hand.uniform(1.8,2.35)
        t = A+hand.uniform(-.16,.16)+(pi/2 if hand.random() < .34 else 0.)
        if gasse.near(x,d) < 1.3 or not plaetze.fits(x,d,w+.25,l+.25,t):
            continue
        plaetze.reserve(x,d,w+.25,l+.25,t,fixed=True)
        art = 'fachwerk' if abs(x-1.) < 9. and hand.random() < .84 else hand.choice(('fachwerk','putz','ziegel','ziegel'))
        if abs(t) < 1. and plaetze.fits(x+.62*sin(t),d-(l/2+.75)*cos(t),w,.9,t):
            garten_(x+.35*sin(t),d-.35*cos(t),t,w+.5,l+.7)
        haus(Plot(b,x,d,0.,t),w,l,hand.uniform(1.1,1.45) if art == 'fachwerk' else hand.uniform(1.,1.3),hand.uniform(.85,1.1),2,art,hand.choice(('Dachziegel','Dachziegel','Dachziegel dunkel')))
b.draw('Fachwerkhäuser',0,0,0)
rasen.draw('Forum meadow',0,0,0)


def dorfkirche(q, h=4.3):
    """The small church of the village: a stout tower with a slate spire before a short nave."""
    q.block(0.,1.35,.62,1.5,2.4,1.24,'Putz')
    for s in (-1,1):
        q.face([(s*.86,.1,1.16),(s*.86,2.62,1.16),(0.,2.62,2.06),(0.,.1,2.06)][::s],'Schiefer')
        g = [(-.75,1.35+s*1.2,1.24),(.75,1.35+s*1.2,1.24),(0.,1.35+s*1.2,2.)]
        q.face(g if s < 0 else g[::-1],'Putz')
        o = Plot(q,s*.75,1.35,0.,s*pi/2)
        for u in (-.72,0.,.72):
            arch(o,u,-.012,.36,.24,.62,.12,'Fenster hell',6)
    lathe(q,0.,2.5,[(0.,.62),(1.1,.62)],'Putz',10)
    lathe(q,0.,2.5,[(1.1,.68),(1.7,.03)],'Schiefer',10)
    q.block(0.,-.1,.5*.53*h,.94,.94,.53*h,'Putz')
    for z in (.2*h,.36*h,.53*h):
        q.block(0.,-.1,z,1.02,1.02,.05,'Beton hell')
    for o,_ in waende(Plot(q,0.,-.1),.94,.94):
        for s in (-1,1):
            arch(o,s*.17,-.012,.4*h,.17,.36,.085,'Fenster',6)
        zifferblatt(o,.3*h)
    arch(Plot(q,0.,-.57),0.,-.02,0.,.36,.66,.18,'Eiche',8)
    frieze(q,0.,-.1,[(.535*h,1.1,1.1),(.6*h,.74,.74),(.7*h,.44,.44),(h,.02,.02)],'Schiefer')
    q.vertical(0.,-.1,h-.03,h+.3,.012,'Gold',n=4)
    q.block(0.,-.1,h+.2,.15,.02,.02,'Gold')


def zifferblatt(o, z):
    """A clock face."""
    o.face([(.15*cos(k*tau/14),-.014,z+.15*sin(k*tau/14)) for k in range(14)],'Weiß')
    leiste(o,(0.,-.02,z),(0.,-.02,z+.12),.02,'Schwarz')
    leiste(o,(0.,-.021,z),(.08,-.021,z+.03),.022,'Schwarz')


stelle(dorfkirche,'Dorfkirche',*KIRCHE,.5)


group('13  •  A 42')
b = city_parts()
A42 = Weg([(-60.,autobahn(-60.)),(0.,autobahn(0.)),(60.,autobahn(60.))],2)
DAMM = .72
profil = [(3.4,-.14),(1.62,DAMM),(-1.62,DAMM),(-3.6,-.14)]
st = schritte(0.,A42.length,2.)
for (u,z),(e,g),name,m in zip(profil,profil[1:],('Bank','Service lane','Bank'),('Böschung','Fahrbahn','Böschung')):
    b = city_parts()
    for s0,s1 in zip(st,st[1:]):
        (x,d,_),(o,p,_),(i,j,_),(k,l,_) = A42.at(s0,u),A42.at(s1,u),A42.at(s1,e),A42.at(s0,e)
        b.face([(x,d,z),(o,p,z),(i,j,g),(k,l,g)],m)
    b.draw(name,0,0,0)
b = city_parts()
for u in (1.5,.17,-.17,-1.5):
    band(b,A42,u-.025,u+.025,DAMM+.012,'Weiß',6.)
for u in (1.07,.62,-.62,-1.07):
    for s in schritte(30.,90.,1.1):
        band(b,A42,u-.015,u+.015,DAMM+.012,'Weiß',2.,s,s+.5)
K = Plot(b,*A42.at(60.)[:2],0.,A42.at(60.)[2])
K.block(0.,0.,DAMM+.05,70.,.08,.1,'Beton')
for i in range(26):                          # a noise barrier on the far side, open on the left
    K.block(-4.+1.5*i,1.74,DAMM+.2,1.47,.05,.42,('Schallwand','Schallwand hell')[i%3 == 0])
    K.vertical(-4.75+1.5*i,1.74,DAMM-.02,DAMM+.45,.03,'Stahl',n=4)


def lkw(q, plane, kopf):
    """An articulated lorry that drives along +u."""
    q.block(-.35,0.,.55,2.2,.46,.6,plane)
    q.block(-.35,0.,.18,2.1,.3,.12,'Schwarz')
    polygon(q,[(.86,.14),(1.38,.14),(1.38,.42),(1.3,.72),(.86,.74)],-.22,.44,kopf)
    q.block(1.345,0.,.52,.04,.36,.16,'Fenster')
    for u in (-1.2,-1.,-.8,.72,1.18):
        for s in (-1,1):
            q.tube((u,s*.17,.09),(u,s*.235,.09),.09,'Schwarz',n=8)
    for s in (-.15,.15):
        q.block(1.39,s,.24,.02,.07,.05,'Scheinwerfer')
        q.block(-1.46,s,.32,.02,.07,.05,'Rücklicht')


def pkw(q, m):
    polygon(q,[(-.46,.07),(.46,.07),(.47,.17),(.24,.2),(.1,.32),(-.25,.33),(-.4,.22),(-.47,.2)],-.19,.38,m)
    polygon(q,[(-.36,.215),(.2,.215),(.09,.305),(-.24,.315)],-.196,.392,'Fenster')
    for u in (-.29,.29):
        for s in (-1,1):
            q.tube((u,s*.14,.07),(u,s*.2,.07),.07,'Schwarz',n=8)
    for s in (-.12,.12):
        q.block(.472,s,.15,.02,.07,.04,'Scheinwerfer')
        q.block(-.476,s,.17,.02,.07,.04,'Rücklicht')


for u,richtung,start in ((1.28,0.,31.),(.85,0.,33.),(.4,0.,30.),(-.4,pi,32.),(-.85,pi,30.),(-1.28,pi,33.)):
    s = start
    while s < 90.:
        x, d, h = A42.at(s,u)
        q = Plot(b,x,d,DAMM+.006,h+richtung,.6)
        if abs(u) > 1.2 and hand.random() < .55:
            lkw(q,hand.choice(('Weiß','Creme','Blau','Rot','Weiß','Grün','Stahl','Creme')),hand.choice(('Weiß','Rot','Blau','Creme')))
            s += hand.uniform(2.8,6.5)
        else:
            pkw(q,hand.choice(('Weiß','Stahl','Schwarz','Rot','Blau','Stahl dunkel','Creme')))
            s += hand.uniform(.9,3.4)
bd.put(b,'Verkehr',0.,0.,0.,haze=.07)


group('14  •  Schleuse Wanne-Eickel')
OBEN = .3
b = city_parts()
K = Plot(b,0.,KD,0.,A)
for y0,y1,x1 in ((.12,-2.6,SCHLEUSE),(-5.2,-7.9,SCHLEUSE+.5),(-10.5,-11.75,SCHLEUSE)):
    K.block((x1-46.)/2,(y0+y1)/2,(OBEN-1.35)/2,x1+46.,y0-y1,OBEN+1.35,'Beton')
    K.block((x1-46.)/2+.03,(y0+y1)/2,OBEN+.02,x1+46.1,y0-y1+.1,.04,'Beton hell')
    for y,s in ((y0,-1),(y1,1)):             # a yellow line along the edge and rubbing strips on the wall
        if -11. < y < 0.:
            K.block((x1-46.)/2,y+s*.13,OBEN+.045,x1+45.6,.05,.012,'Gelb')
            for i in range(16):
                K.block(x1-.6-1.5*i,y-s*.03,-.35,.1,.08,1.15,'Stahl dunkel')
for X in schritte(-34.,SCHLEUSE-.7,2.4):     # bollards
    for Y in (-2.2,-5.6,-7.5,-10.9):
        K.vertical(X,Y,OBEN,OBEN+.17,.055,'Gelb',.07,8)


def torfluegel(K, a, c, z0, z1):
    """One leaf of a mitre gate with its ribs and a narrow footbridge."""
    l = hypot(c[0]-a[0],c[1]-a[1])
    q = Plot(K,*a,0.,atan2(c[1]-a[1],c[0]-a[0]))
    q.block(l/2,0.,(z0+z1)/2,l,.12,z1-z0,'Schleusentor')
    for z in schritte(z0+.12,z1-.1,.24):
        q.block(l/2,0.,z,l-.04,.2,.05,'Schleusentor')
    q.block(l/2,0.,z1+.02,l+.04,.3,.04,'Stahl')
    for v in (-.13,.13):
        q.tube((0.,v,z1+.26),(l,v,z1+.26),.012,'Gelb',n=4)
        for u in schritte(0.,l,.45):
            q.vertical(u,v,z1+.03,z1+.26,.01,'Gelb',n=3)


X = SCHLEUSE-.35
torfluegel(K,(X,-2.62),(X-.42,-3.9),-1.15,.36)
torfluegel(K,(X-.42,-3.9),(X,-5.18),-1.15,.36)
torfluegel(K,(X-1.45,-8.02),(X-.05,-8.02),-1.15,.36)
torfluegel(K,(X-1.45,-10.38),(X-.05,-10.38),-1.15,.36)
q = Plot(K,-15.3,-6.55,OBEN+.04)             # the control house
q.block(0.,0.,.85,1.15,1.15,1.7,'Klinker')
q.block(0.,0.,1.75,1.75,1.55,.1,'Beton hell')
q.block(0.,0.,2.05,1.5,1.3,.5,'Fenster hell')
for s in (-1,1):
    for t in (-1,1):
        q.block(s*.75,t*.65,2.05,.07,.07,.5,'Weiß')
    for u in (-.33,.04,.4):
        q.block(u,s*.655,2.05,.035,.03,.5,'Weiß')
q.block(0.,0.,2.37,1.95,1.75,.12,'Weiß')
q.block(0.,0.,2.45,1.7,1.5,.05,'Stahl dunkel')
q.vertical(.45,.3,2.45,3.3,.018,'Stahl',n=5)
q.block(.45,.3,3.1,.34,.03,.03,'Stahl')
for o,breit in waende(q,1.15,1.15):
    for u in (-.28,.28):
        for z in (.3,1.02):
            tafel(o,u,z,.26,.4,'Fenster hell' if z > 1. else 'Fenster')
q.block(-1.5,.1,.32,1.5,1.,.64,'Putz')
frieze(q,-1.5,.1,[(.64,1.7,1.2),(.98,1.3,.04)],'Schiefer')
for Y in (-1.3,-6.55,-11.2):                 # machine houses and signals at the lower heads
    q = Plot(K,SCHLEUSE-1.3,Y,OBEN+.04)
    q.block(0.,.2,.26,.7,.5,.52,'Putz')
    q.block(0.,.2,.55,.82,.62,.06,'Stahl dunkel')
    q.vertical(1.,-.2,0.,1.15,.03,'Stahl dunkel',n=6)
    q.block(1.,-.22,1.28,.2,.1,.42,'Schwarz')
    birne(q,1.,-.28,1.38,.075,'Birne rot')
    birne(q,1.,-.28,1.18,.075,'Birne grün' if Y < -8. else 'Birne rot')
for X in schritte(SCHLEUSE,-7.6,.62):        # the timber guide wall leads the ships into the chambers
    for v in (-6.2,-6.9):
        K.vertical(X,v,-1.5,.12,.06,'Eiche',n=6)
K.block((SCHLEUSE-7.4)/2+.1,-6.55,.14,5.4,.9,.07,'Holz')
for v in (-6.12,-6.98):
    for z in (-.28,-.02):
        K.block((SCHLEUSE-7.4)/2+.1,v,z,5.4,.06,.1,'Holz')
lathe(K,-7.1,-6.55,[(-1.4,.5),(.2,.5),(.26,.44)],'Beton',14)
K.vertical(-7.1,-6.55,.26,1.3,.05,'Weiß',.04,8)
lathe(K,-7.1,-6.55,[(1.3,.1),(1.46,.1),(1.56,.02)],'Birne grün',8)
b.draw('Schleuse',0,0,0)
grid_mesh('Schleusenkammer',66,6,lambda i,j: xyz(*kanal(-46.+.5*i,-5.32+.473*j),.02+.003*sin(.9*i+j)),'Fjord')


group('15  •  Schiffe')


def frachter(q, l=15.6, w=.95, ladung='Ladung Kies'):
    """A motor barge loaded with gravel or coal. The bow points along -u, the wheelhouse stands at the stern."""
    h = l/2
    rumpf(q,[(-h,.12,-.05,.2,.72),(-h+.45,.52,-.1,.12,.66),(-h+1.2,.88*w,-.1,.08,.58),(-h+2.1,w,-.1,.06,.52),(h-1.7,w,-.1,.06,.52),(h-.6,.94*w,-.1,.08,.58),(h,.72*w,-.05,.12,.62)],'Rumpf','Unterwasser','Stahl dunkel')
    for s in (-1,1):                         # a white strake below the deck
        leiste(Plot(q,0.,s*(w+.012),0.,0. if s < 0 else pi),(-h+2.1,0.,.46),(h-1.7,0.,.46),.05,'Weiß')
    u0, u1 = -h+2.4, h-3.9                   # the open hold
    for v in (-.86*w,.86*w):
        q.block((u0+u1)/2,v,.66,u1-u0,.07,.36,'Schleusentor')
        for k in range(14):
            q.block(u0+(u1-u0)*(k+.5)/14,v*1.045,.64,.06,.05,.3,'Schleusentor')
    for u in (u0,u1):
        q.block(u,0.,.66,.08,1.66*w,.36,'Schleusentor')
    haufen = Random(7)
    nx, ny = 44, 7
    hoehe = [[.5+(.52*abs(cos(pi*3.*i/nx+.2))+.16)*(1.-(2*j/ny-1.)**2)+haufen.uniform(-.02,.03) for j in range(ny+1)] for i in range(nx+1)]
    for i in range(nx):
        for j in range(ny):
            g = [(u0+(u1-u0)*e/nx,.82*w*(2*k/ny-1.),hoehe[e][k]) for e,k in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            q.face(g,ladung)
    q.block(h-1.35,0.,.82,2.1,1.5*w,.42,'Weiß')
    for s in (-1,1):
        o = Plot(q,h-1.35,s*.75*w,0.,0. if s < 0 else pi)
        for u in (-.7,-.25,.2,.65):
            tafel(o,u,.76,.26,.17,'Fenster hell',-.014)
    q.block(h-1.35,0.,1.05,2.25,1.62*w,.05,'Blau')
    q.block(h-1.5,0.,1.33,.95,1.02*w,.5,'Weiß')
    for o,breit in waende(Plot(q,h-1.5,0.),.95,1.02*w):
        for t in (-.31,0.,.31):
            tafel(o,t*breit,1.32,.27*breit,.2,'Fenster hell',-.014)
    q.block(h-1.5,0.,1.61,1.15,1.2*w,.06,'Blau')
    q.vertical(h-1.2,0.,1.6,2.35,.02,'Weiß',n=5)
    q.block(h-1.2,0.,2.05,.03,.4,.03,'Weiß')
    q.vertical(-h+.95,0.,.6,1.5,.022,'Weiß',n=5)
    birne(q,-h+.95,-.03,1.52,.05,'Birne')
    pkw(Plot(q,h-3.25,0.,.78,pi/2,.95),'Rot')
    q.block(-h+.75,0.,.72,.22,.4,.14,'Gelb')
    q.vertical(h-.1,0.,.6,1.25,.014,'Weiß',n=4)
    for k,m in enumerate(('Schwarz','Rot','Gelb')):
        q.face([(h-.09,0.,1.22-.08*k),(h-.09,0.,1.14-.08*k),(h+.3,.05,1.12-.08*k),(h+.3,.05,1.2-.08*k)],m)
    for s in (-1,1):                         # tyres as fenders
        for u in (-h+2.8,-h+5.2,.4,h-4.,h-1.9):
            o = Plot(q,u,s*(w+.02),0.)
            o.tube((0.,-.03,.3),(0.,.03,.3),.12,'Schwarz',n=10)
    mensch(q,-h+1.6,.25,.56,.38,'dd7d39')


def fahrgastschiff(q, l=7.6, w=.72):
    """The white excursion boat, lit for an evening trip."""
    h = l/2
    rumpf(q,[(-h,.16,0.,.16,.62),(-h+.5,.5,-.05,.12,.56),(-h+1.2,w,-.05,.1,.52),(h-.7,w,-.05,.1,.5),(h,.8*w,-.05,.12,.52)],'Weiß','Nachtblau','Holz')
    q.block(.35,0.,.72,l-2.3,1.62*w,.42,'Weiß')
    for s in (-1,1):
        o = Plot(q,.35,s*.81*w,0.,0. if s < 0 else pi)
        for i in range(11):
            tafel(o,(i-5)*.46,.6,.36,.25,'Fenster hell',-.014)
        leiste(Plot(q,0.,s*(w+.012),0.,0. if s < 0 else pi),(-h+1.2,0.,.42),(h-.7,0.,.42),.05,'Blau')
    q.block(.35,0.,.955,l-2.,1.82*w,.05,'Weiß')
    q.block(-1.75,0.,1.18,.95,1.2*w,.4,'Weiß')
    for o,breit in waende(Plot(q,-1.75,0.),.95,1.2*w):
        tafel(o,0.,1.13,.84*breit,.2,'Fenster hell',-.014)
    q.block(-1.75,0.,1.41,1.15,1.36*w,.05,'Blau')
    n = 9
    for i in range(n):                       # a striped sun sail over the upper deck
        u0, u1 = -1.+3.9*i/n, -1.+3.9*(i+1)/n
        m = 'Weiß' if i%2 else 'Blau'
        for s in (-1,1):
            p = [(u0,s*.86*w,1.58),(u1,s*.86*w,1.58),(u1,0.,1.7),(u0,0.,1.7)]
            q.face(p if s < 0 else p[::-1],m)
    for u in (-.95,.35,1.6,2.85):
        for s in (-1,1):
            q.vertical(u,s*.84*w,.97,1.59,.016,'Weiß',n=4)
    for s in (-1,1):
        q.tube((-1.1,s*.88*w,1.2),(h-.75,s*.88*w,1.2),.012,'Weiß',n=4)
        birnen(q,(-1.,s*.86*w-.03,1.55),(2.9,s*.86*w-.03,1.55),.2,('Birne','Birne gold'),.03)
    for i in range(12):
        mensch(q,-.7+.33*i+hand.uniform(-.08,.08),hand.choice((-.36,-.1,.2)),.98,.36)


def yacht(q, l=2.1, m='Weiß', streif='Blau'):
    """A small motor cruiser, its bow along +v."""
    q = Plot(q,0.,0.,0.,pi/2)
    h, w = l/2, .15*l
    rumpf(q,[(-h,.9*w,-.03,.06,.24),(-.3*h,w,-.04,.05,.26),(.4*h,.86*w,-.03,.06,.3),(.8*h,.45*w,-.01,.1,.35),(h,.04,.05,.18,.4)],m,streif,'Holz')
    q.block(-.08*l,0.,.34,.46*l,1.3*w,.2,m)
    for s in (-1,1):
        tafel(Plot(q,-.08*l,s*.65*w,0.,0. if s < 0 else pi),0.,.32,.38*l,.09,'Fenster hell',-.012)
    polygon(q,[(-.26*l,.44),(.13*l,.44),(.05*l,.56),(-.24*l,.57)],-.55*w,1.1*w,'Fenster')
    q.block(-.11*l,0.,.585,.32*l,1.2*w,.03,m)
    q.vertical(-.2*l,0.,.58,.95,.01,'Weiß',n=4)


b = city_parts()
K = Plot(b,0.,KD,WASSER,A)
frachter(Plot(K,12.2,-13.1))
fahrgastschiff(Plot(K,9.4,-1.05))
K.block(-8.1,-.72,.16,5.4,.5,.14,'Holz')     # a floating jetty with pleasure boats
for i,(l,m,s) in enumerate(((2.1,'Weiß','Blau'),(1.8,'Weiß','Rot'),(2.3,'Nachtblau','Weiß'),(1.9,'Weiß','Türkis'),(2.05,'Creme','Grün'))):
    yacht(Plot(K,-10.2+1.05*i,-1.02-l/2-.04),l,m,s)
    K.vertical(-10.2+1.05*i+.5,-1.02,-.6,.62,.035,'Weiß',n=6)
K.tube((-6.6,-.62,.24),(-6.,.1,.78),.05,'Stahl',n=4)
for i in range(6):                           # mooring piles beside the barge
    K.vertical(5.4+2.9*i,-14.45,-.7,1.25,.1,'Stahl dunkel',n=8)
    K.vertical(5.4+2.9*i,-14.45,1.25,1.33,.12,'Weiß',.08,8)
frachter(Plot(b,*kanal(-17.9,-9.2),WASSER,A+pi),15.6,.95,'Ladung Kohle')   # on its way out of the lock
for X,Y,m,t in ((-3.6,-18.2,'Rot',.5),(-2.4,-16.9,'Gelb',.35)):   # two kayaks
    q = Plot(K,X,Y,0.,t)
    rumpf(q,[(-.6,.01,.05,.08,.12),(-.3,.09,-.01,.03,.12),(.3,.09,-.01,.03,.12),(.6,.01,.05,.08,.12)],m,m,m)
    mensch(q,0.,0.,.08,.36,sitzt=True)
    q.tube((-.12,-.36,.12),(.1,.34,.36),.011,'Weiß',n=4)
b.draw('Schiffe',0,0,0)


group('16  •  Wohnwagen und Leinpfad')


def am_ufer(X, e):
    """Scene position e metres inland from the near waterline."""
    return kanal(X,nah(X)-e)


def vom_wasser(x, d):
    X, Y = ufer(x,d)
    return nah(X)-Y


def eben(hoch):
    return lambda x,d: boden(x,d)+hoch


HOF = -.6,-45.6                              # the old lime tree in the middle of the wagons


def im_hof(r, a):
    """A place r metres from the lime tree. The rings are flattened to keep them short of the cross path."""
    return HOF[0]+r*cos(a),HOF[1]+.82*r*sin(a)


leinpfad = Weg([am_ufer(X,1.7) for X in schritte(-46.,46.,2.)],3)
querweg = Weg([am_ufer(X,9.) for X in schritte(-46.,46.,2.)],3)
zum_wasser = Weg([im_hof(3.9,1.2),(1.7,-39.4),(2.5,-36.4),am_ufer(3.1,5.4),am_ufer(2.6,2.1)])
hinaus = Weg([im_hof(3.7,-.95),(3.4,-51.4),(5.1,-56.),(4.2,-63.),(5.4,-76.)])
b = city_parts()
band(b,leinpfad,-.55,.55,eben(.014),'Sandweg',.6)
b.draw('Towpath',0,0,0)
b = city_parts()
band(b,querweg,-.42,.42,eben(.014),'Sandweg',.6)
band(b,zum_wasser,-.5,.5,eben(.021),'Sandweg',.5)
band(b,hinaus,-.6,.6,eben(.021),'Sandweg',.6)
rand = Random(12)
kante = [1.+rand.uniform(-.025,.025) for _ in range(72)]
kreis = lambda r,i: (*im_hof(r*(1.+(kante[i%72]-1.)*r/4.4),i*tau/72),0.)
for r0,r1 in ((0.,1.5),(1.5,3.),(3.,4.4)):   # the trodden yard round the lime tree
    for i in range(72):
        g = [kreis(r0,i),kreis(r1,i),kreis(r1,i+1),kreis(r0,i+1)]
        b.face([(x,d,boden(x,d)+.028) for x,d,_ in (g if r0 else g[1:3]+g[:1])],'Kies')
b.draw('Gravel',0,0,0)
b = city_parts()                             # wheel tracks round the camp
for r in (7.75,8.35):
    spur = Weg([im_hof(r,a) for a in schritte(-.62,3.76,.2)],3)
    band(b,spur,-.11,.11,eben(.007),'Kies',.5)
b.draw('Wheel tracks',0,0,0)


def raeder(q, us, w, r=.12, m='Schwarz'):
    for u in us:
        for s in (-1,1):
            q.tube((u,s*(w/2-.07),r),(u,s*(w/2+.02),r),r,m,n=10)
            q.tube((u,s*(w/2+.02),r),(u,s*(w/2+.038),r),.5*r,'Stahl',n=8)


def wohnwagen(q, l=2.05, w=.58, m='Blau', unten=None):
    """A caravan with a coloured stripe or painted in two tones."""
    polygon(q,[(-l/2,.34),(-l/2+.06,.15),(l/2-.1,.15),(l/2,.3),(l/2-.03,.56),(l/2-.22,.78),(-l/2+.14,.8),(-l/2,.68)],-w/2,w,'Wagenweiß')
    for s in (-1,1):
        o = Plot(q,0.,s*w/2,0.,0. if s < 0 else pi)
        if unten:
            tafel(o,0.,.165,l-.16,.245,'Lack '+unten,-.006)
            tafel(o,0.,.405,l-.1,.022,m)
        else:
            tafel(o,0.,.27,l-.12,.055,m)
            tafel(o,0.,.345,l-.12,.02,m)
        for u in (-.36,.02,.36):
            tafel(o,u*l,.44,.27*l,.2,'Weiß',-.008)
            tafel(o,u*l,.46,.235*l,.16,'Fenster hell' if hand.random() < .6 else 'Fenster',-.014)
    q.block(-.1*l,0.,.815,.3,.24,.05,'Weiß')
    q.block(l/2+.16,0.,.2,.36,.06,.05,'Stahl dunkel')
    raeder(q,(-.1,.14),w,.1)


def zirkuswagen(q, l=2.5, w=.66, m='Rot', zier='Gold', dach='Creme'):
    """An old showman's wagon with a barrel roof, carved frames and shutters."""
    q.block(0.,0.,.5,l,w,.56,m)
    q.block(0.,0.,.215,l+.06,w+.05,.05,zier)
    o = Plot(q,0.,0.,0.,pi/2)
    bogen = [(-(w/2+.09)*cos(k*pi/8),.77+.2*sin(k*pi/8)) for k in range(9)]
    polygon(o,[(-w/2-.09,.73),(w/2+.09,.73),*bogen[::-1]],-l/2-.1,l+.2,dach)
    for s in (-1,1):
        g = Plot(q,0.,s*w/2,0.,0. if s < 0 else pi)
        tafel(g,0.,.7,l,.05,zier)
        tafel(g,0.,.27,l,.035,zier)
        for u in (-.34,0.,.34):
            tafel(g,u*l,.4,.2*l,.27,zier,-.01)
            tafel(g,u*l,.425,.165*l,.22,'Fenster hell' if hand.random() < .7 else 'Fenster',-.016)
            for t in (-1,1):
                tafel(g,(u+t*.128)*l,.4,.05*l,.27,'Weiß',-.014)
        for u in (-.47,-.17,.17,.47):
            tafel(g,u*l,.3,.03,.4,zier,-.008)
    raeder(q,(-.36*l,.36*l),w,.15,'Eiche')
    q.vertical(.28*l,.1,.9,1.24,.035,'Stahl dunkel',n=6)
    q.block(l/2+.16,0.,.16,.3,.34,.05,'Holz')
    q.block(l/2+.3,0.,.08,.2,.34,.05,'Holz')


def packwagen(q, l=3.3, m='Blau', n='Gelb', kopf='Rot'):
    """A lorry with a painted box: stars and stripes that promise the ride inside."""
    q.block(-.4,0.,.66,l-1.,.64,.84,m)
    q.block(-.4,0.,1.09,l-.94,.7,.04,'Weiß')
    for s in (-1,1):
        o = Plot(q,-.4,s*.32,0.,0. if s < 0 else pi)
        tafel(o,0.,.26,l-1.02,.09,n)
        tafel(o,0.,.96,l-1.02,.06,n)
        for k in range(4):
            u = (k-1.5)*(l-1.)/4
            stern_ = [(u+.21*cos(pi/2+j*pi/5)*(1. if j%2 == 0 else .42),-.018,.66+.21*sin(pi/2+j*pi/5)*(1. if j%2 == 0 else .42)) for j in range(10)]
            for a,c in zip(stern_,stern_[1:]+stern_[:1]):
                o.face([a,c,(u,-.018,.66)],n if k%2 else 'Weiß')
    polygon(q,[(l/2-.85,.16),(l/2-.02,.16),(l/2,.5),(l/2-.12,.88),(l/2-.85,.9)],-.3,.6,kopf)
    for s in (-1,1):
        tafel(Plot(q,l/2-.45,s*.3,0.,0. if s < 0 else pi),0. if s < 0 else 0.,.54,.42,.24,'Fenster')
    q.block(l/2-.05,0.,.66,.05,.5,.24,'Fenster')
    raeder(q,(-l/2+.4,-l/2+.68,l/2-.42),.62,.14)


def schlepper(q, m='Grün'):
    """An old tractor that moves the wagons."""
    q.block(.18,0.,.34,.62,.24,.2,m)
    q.block(-.2,0.,.34,.3,.34,.16,m)
    q.vertical(.36,.05,.44,.68,.022,'Schwarz',n=6)
    raeder(q,(-.22,),.56,.23)
    raeder(q,(.38,),.4,.12)
    mensch(q,-.2,0.,.44,.36,sitzt=True)


def vorzelt(q, l, t=.85, h=.74, ms=('Blau','Weiß')):
    """A striped awning in front of a wagon whose side stands at v=0."""
    n = max(4,round(l/.2))
    for i in range(n):
        u0, u1 = l*(i/n-.5), l*((i+1)/n-.5)
        m = ms[i%2]
        q.face([(u0,-t,h-.12),(u1,-t,h-.12),(u1,-.01,h),(u0,-.01,h)],m)
        q.face([(u0,-t-.004,h-.19),((u0+u1)/2,-t-.004,h-.24),(u1,-t-.004,h-.19),(u1,-t-.004,h-.12),(u0,-t-.004,h-.12)],m)
    for s in (-1,1):
        q.vertical(s*(l/2-.04),-t+.03,0.,h-.13,.014,'Weiß',n=4)
    birnen(q,(-l/2,-t-.03,h-.11),(l/2,-t-.03,h-.11),.24,('Birne','Birne gold'),.03)


def sitzgruppe(q, leute=3):
    """A folding table, chairs and whoever is having coffee."""
    q.vertical(0.,0.,0.,.2,.03,'Weiß',n=5)
    lathe(q,0.,0.,[(.2,.24),(.225,.24)],'Weiß',12)
    for k in range(4):
        a = pi/4+k*pi/2+.2
        o = Plot(q,.36*cos(a),.36*sin(a),0.,a+pi/2)
        m = hand.choice(('Blau','Grün','Rot','Gelb'))
        o.block(0.,0.,.13,.17,.16,.025,m)
        o.block(0.,-.08,.23,.17,.02,.2,m)
        for s in (-.07,.07):
            for t in (-.07,.07):
                o.vertical(s,t,0.,.13,.009,'Weiß',n=3)
        if k < leute:
            o = Plot(q,.36*cos(a),.36*sin(a),0.,a-pi/2)
            mensch(o,0.,0.,.15,.36,sitzt=True)


def waesche(q, l=1.6):
    """A washing line."""
    for s in (-1,1):
        q.vertical(s*l/2,0.,0.,.62,.016,'Holz',n=5)
    q.tube((-l/2,0.,.6),(l/2,0.,.6),.006,'Weiß',n=3)
    for i in range(6):
        u = l*((i+.5)/6-.5)
        tafel(Plot(q,u,0.),0.,.6-(.2,.28,.24)[i%3],.17,(.2,.28,.24)[i%3],hand.choice(('Weiß','Rosa','Blau','Gelb','Weiß','Türkis')))


def lichterkette(q, a, c, hang_=.25, step=.3):
    """Bulbs on a sagging wire."""
    n = max(3,round(sqrt(sum((p-o)**2 for o,p in zip(a,c)))/step))
    ps = [tuple(o+(p-o)*i/n for o,p in zip(a,c)) for i in range(n+1)]
    ps = [(u,v,w-hang_*4*(i/n)*(1-i/n)) for i,(u,v,w) in enumerate(ps)]
    for p,o in zip(ps,ps[1:]):
        q.tube(p,o,.006,'Schwarz',n=3)
    for i,(u,v,w) in enumerate(ps[1:-1]):
        birne(q,u,v-.01,w-.035,.034,(*BUNT,'Birne')[i%5])


def biertisch(q, leute=6):
    """A folding table between two benches."""
    q.block(0.,0.,.2,1.,.25,.026,'Tanne')
    for s in (-1,1):
        q.block(0.,s*.25,.12,1.,.1,.024,'Tanne')
        q.block(s*.4,0.,.1,.04,.42,.18,'Stahl dunkel')
    for k in range(leute):
        t = 1 if k%2 else -1
        mensch(Plot(q,(k//2-1)*.3+hand.uniform(-.04,.04),t*.25,0.,0. if t > 0 else pi),0.,0.,.13,.36,sitzt=True)
    for k in range(4):
        q.vertical(-.36+.24*k,hand.uniform(-.07,.07),.21,.27,.022,hand.choice(('Gelb','Weiß','Rot')),n=5)


def pony(q, m, frisst=True):
    """A pony that looks along +u, grazing or with its head up."""
    q.tube((-.17,0.,.27),(.14,0.,.28),.075,m,.068,8)
    kopf = ((.2,0.,.2),(.3,0.,.05)) if frisst else ((.24,0.,.44),(.36,0.,.38))
    q.tube((.12,0.,.29),kopf[0],.05,m,.036,6)
    q.tube(kopf[0],kopf[1],.036,m,.024,6)
    for u in (-.15,.12):
        for v in (-.04,.04):
            q.tube((u,v,.24),(u+.01,v,0.),.024,m,.016,4)
    q.tube((-.17,0.,.3),(-.24,0.,.1),.024,'Eiche',.01,4)
    q.tube((.11,0.,.36),(kopf[0][0]-.01,0.,kopf[0][2]+.045),.018,'Eiche',.014,4)


def decke(q, leute):
    """A picnic on the grass."""
    q.block(0.,0.,.012,.66,.5,.016,hand.choice(('Rot','Blau','Türkis','Gelb','Rosa','Creme')))
    q.block(.08,.02,.06,.14,.1,.08,'Holz')
    for k in range(leute):
        a = k*tau/leute+hand.uniform(-.3,.3)
        mensch(Plot(q,.23*cos(a),.17*sin(a),0.,a-pi/2),0.,0.,.03,.36,sitzt=True)


lager = Plots()
for w,breit in ((zum_wasser,1.),(hinaus,1.2)):
    for s in schritte(.5,w.length,1.):
        x, d, h = w.at(s)
        lager.reserve(x,d,1.05,breit,h,fixed=True)
KOPPEL = [am_ufer(X,e) for X,e in ((6.9,10.6),(9.6,10.5),(12.6,10.6),(14.4,12.4),(13.4,15.6),(9.8,16.4),(7.,14.6))]
kx, kd = (sum(p[k] for p in KOPPEL)/len(KOPPEL) for k in (0,1))
lager.reserve(kx,kd,7.,4.6,A,fixed=True)
BAEUME = [(*HOF,5.,(1,2,3))]                 # (x, d, height, tones): the lime tree and those that frame the picture
for x,d,h in ((-15.4,-50.6,5.4),(-18.6,-46.6,5.),(-13.4,-55.6,4.8),(15.4,-51.,5.4),(18.,-46.4,5.),(12.6,-55.8,4.8),(-19.4,-39.6,4.4),(-20.8,-53.,5.),(20.4,-52.,5.),(-8.4,-61.,4.6),(10.4,-62.,4.8),(-15.,-63.,5.),
              (16.4,-61.,5.),(-9.7,-39.4,3.),(8.6,-39.6,2.9),(-13.2,-43.4,3.6),(12.7,-44.4,3.6),(-3.4,-60.6,4.),(-21.,-60.,5.),(21.6,-59.,5.),(-26.,-44.,5.),(25.,-42.,5.),(-12.,-70.,5.),(2.,-70.,5.),(13.,-70.,5.),(20.,-68.,5.),(-19.,-70.,5.)):
    if lager.fits(x,d,.9,.9):
        lager.reserve(x,d,.9,.9,fixed=True)
        BAEUME.append((x,d,h,None))
b = city_parts()
FEUER = []                                   # awnings that get a light
wagenfarben = ('Rot','Nachtblau','Grün','Türkis','Violett','Orange')


def wagen(X, D, t, art, k=1.2, vorn=True):
    """One household: a wagon and, if it is seen from the front, its awning, table or washing line."""
    l = dict(wohn=hand.uniform(1.95,2.4),zirkus=hand.uniform(2.3,2.8),pack=3.3,klein=1.3)[art]
    tief = 1.95 if vorn and art in ('wohn','zirkus') else .95
    x, d = X+k*.24*(tief-.9)*sin(t)*2, D-k*.24*(tief-.9)*cos(t)*2
    if not lager.fits(x,d,k*(l+.42),k*tief,t):
        return False
    lager.reserve(x,d,k*(l+.42),k*tief,t,fixed=True)
    q = Plot(b,X,D,boden(X,D),t+(pi if hand.random() < .4 else 0.),k)
    f = Plot(b,X,D,boden(X,D),t,k)
    if art == 'wohn':
        wohnwagen(q,l,.58,hand.choice(('Blau','Rot','Grün','Türkis','Orange')),hand.choice((None,'Mint','Himmelblau','Koralle','Vanille')))
    elif art == 'zirkus':
        zirkuswagen(q,l,.66,hand.choice(wagenfarben),'Gold',hand.choice(('Creme','Weiß','Creme')))
    elif art == 'pack':
        packwagen(q,l,hand.choice(('Blau','Rot','Violett','Grün')),'Gelb',hand.choice(('Rot','Weiß','Blau')))
    elif hand.random() < .5:
        schlepper(q,hand.choice(('Grün','Rot','Blau')))
    else:
        pkw(q,hand.choice(('Weiß','Rot','Blau','Stahl')))
    if tief < 1.:
        return True
    wurf = hand.random()
    if wurf < .66:
        f.block(0.,-.78,.012,.84*l,.86,.016,hand.choice(('Schirmgrün','Blau','Stahl','Creme')))
        vorzelt(Plot(f,0.,-.34),.8*l,.82,.8,hand.choice((('Blau','Weiß'),('Rot','Weiß'),('Grün','Weiß'),('Gelb','Weiß'),('Orange','Creme'))))
        FEUER.append((*f.point(0.,-.8,.55),))
        sitzgruppe(Plot(f,hand.uniform(-.2,.2)*l,-.84,.02,hand.uniform(0,1.5)),hand.choice((2,3,4)))
    elif wurf < .82:
        waesche(Plot(f,0.,-.95,0.,hand.uniform(-.2,.2)))
    else:
        sitzgruppe(Plot(f,hand.uniform(-.3,.3)*l,-.85,0.,hand.uniform(0,1.5)),hand.choice((2,3)))
    if hand.random() < .5:                   # pots of flowers beside the steps
        for k_ in range(3):
            u = -.44*l+.14*k_
            f.vertical(u,-.46,0.,.09,.045,'Kanalstein',.055,7)
            f.vertical(u,-.46,.09,.2,.07,('Rot','Rosa','Gelb')[k_],.03,6)
    return True


for i,(X,e) in enumerate(((-20.4,11.8),(-16.3,11.8),(-12.2,11.9))):   # lorries at rest beside the cross path
    (x,d), (u,v) = am_ufer(X,e), am_ufer(X+1.,e)
    wagen(x,d,atan2(v-d,u-x),'pack')
for r,schritt,arten in ((6.45,.47,('zirkus','wohn','zirkus')),(10.,.31,('wohn','wohn','zirkus','wohn','klein','wohn')),
                        (13.4,.245,('wohn','pack','wohn','zirkus','wohn','klein')),(17.,.2,('pack','wohn','wohn','klein','pack'))):
    n = round(tau/schritt)
    for i in range(n):                       # rings of wagons that look at the lime tree
        a = pi/2+i*tau/n
        X, D = im_hof(r,a)
        vorn = sin(a) > -.5
        t = .6*((a+pi/2)%tau-pi) if vorn else 0.
        if vom_wasser(X,D) > (11.6 if vorn else 10.6):
            wagen(X+hand.uniform(-.12,.12),D+hand.uniform(-.12,.12),t+hand.uniform(-.06,.06),arten[i%len(arten)],vorn=vorn)
for d0 in (-61.5,-65.6,-70.):                # more of them outside the frame, seen when the picture is moved
    for X in schritte(-19.,19.,3.5):
        wagen(X+hand.uniform(-.4,.4),d0+hand.uniform(-.3,.3),hand.uniform(-.14,.14),hand.choice(('wohn','wohn','zirkus','pack')))
b.draw('Wohnwagen',0,0,0)

b = city_parts()                             # life round the lime tree
q = Plot(b,*HOF,boden(*HOF))
lathe(q,0.,0.,[(.1,.36),(.1,.62),(.14,.62),(.14,.36)],'Tanne',14,caps=False)
for i in range(8):
    a = i*tau/8+.2
    q.vertical(.5*cos(a),.5*sin(a),0.,.1,.03,'Holz',n=5)
    if i%8 != 5:
        mensch(Plot(q,.52*cos(a),.52*sin(a),0.,a-pi/2),0.,0.,.15,.36,sitzt=True)
for r,a,t in ((2.1,3.5,.2),(2.2,-.5,-.25),(2.3,4.3,.12),(2.35,5.1,-.1),(2.4,2.5,-.2),(2.4,.45,.25)):
    x, d = im_hof(r,a)
    biertisch(Plot(b,x,d,boden(x,d)+.028,t,1.2),hand.choice((4,5,6)))
MAST = [im_hof(4.55,a) for a in (i*tau/11+.42 for i in range(11))]
for i,(x,d) in enumerate(MAST):              # strings of bulbs from the tree to a ring of poles
    b.vertical(x,d,boden(x,d)-.05,boden(x,d)+1.62,.026,'Weiß',.018,6)
    lichterkette(b,(HOF[0],HOF[1],2.35),(x,d,boden(x,d)+1.6),.32,.24)
    u, v = MAST[(i+1)%11]
    lichterkette(b,(x,d,boden(x,d)+1.6),(u,v,boden(u,v)+1.6),.3,.24)
for s in schritte(1.,zum_wasser.length-1.4,3.1):   # and along the way to the water
    (x,d,_), (u,v,_) = zum_wasser.at(s,.72), zum_wasser.at(s,-.72)
    for p,o in ((x,d),(u,v)):
        b.vertical(p,o,boden(p,o)-.05,boden(p,o)+1.35,.022,'Weiß',.016,6)
    lichterkette(b,(x,d,boden(x,d)+1.33),(u,v,boden(u,v)+1.33),.12,.2)
    if s+3.1 < zum_wasser.length-1.:
        for seite in (.72,-.72):
            (x,d,_), (u,v,_) = zum_wasser.at(s,seite), zum_wasser.at(s+3.1,seite)
            lichterkette(b,(x,d,boden(x,d)+1.33),(u,v,boden(u,v)+1.33),.26,.24)
b.draw('Lichterketten',0,0,0)

b = city_parts()                             # a paddock, for the fair began as a horse market
for p,o in zip(KOPPEL,KOPPEL[1:]+KOPPEL[:1]):
    n = max(1,round(hypot(o[0]-p[0],o[1]-p[1])/.8))
    q = [(p[0]+(o[0]-p[0])*i/n,p[1]+(o[1]-p[1])*i/n) for i in range(n+1)]
    for (x,d),(u,v) in zip(q,q[1:]):
        b.vertical(x,d,boden(x,d)-.05,boden(x,d)+.32,.026,'Weiß',n=5)
        for z in (.15,.28):
            b.tube((x,d,boden(x,d)+z),(u,v,boden(u,v)+z),.014,'Weiß',n=4)
for u,v,t,m,frisst in ((-2.1,.7,.3,'Eiche',True),(-.6,-.8,2.7,'Weiß',True),(.9,.5,-.4,'Holz',False),(1.9,-.7,.5,'Schwarz',True),(-1.6,-1.1,-.2,'Creme',False),(.2,1.2,3.3,'Holz',True)):
    x, d = kx+u, kd+v
    pony(Plot(b,x,d,boden(x,d),t,1.5),m,frisst)
q = Plot(b,kx+2.4,kd+.9,boden(kx+2.4,kd+.9),A)   # a shelter with a hay rack
polygon(q,[(-.62,.62),(.62,.62),(.7,.68),(0.,1.),(-.7,.68)],-.42,.84,'Dachziegel dunkel')
for s in (-.56,.56):
    for v in (-.36,.36):
        q.vertical(s,v,0.,.64,.032,'Holz',n=5)
q.block(0.,.3,.32,1.12,.04,.6,'Tanne')
q.block(0.,-.05,.16,.7,.3,.22,'Gelb')
b.draw('Pferdekoppel',0,0,0)

b = city_parts()                             # picnics between the towpath and the cross path
for X,e in ((-6.4,4.9),(-4.4,6.2),(-2.4,4.4),(-.8,6.3),(.9,4.7),(5.2,4.6),(6.9,6.1),(8.6,4.5),(-8.4,5.9),(10.6,6.2),(-11.8,5.6),(13.,5.)):
    x, d = am_ufer(X+hand.uniform(-.3,.3),e+hand.uniform(-.2,.2))
    if zum_wasser.near(x,d) > 1.1:
        decke(Plot(b,x,d,boden(x,d),hand.uniform(-.6,.6)),hand.choice((2,3,3,4)))
for X,e in ((-7.4,3.6),(3.9,6.3),(4.3,6.7),(11.8,3.8)):   # children with a ball
    x, d = am_ufer(X,e)
    mensch(b,x,d,boden(x,d),.27)
    lathe(b,x+.24,d-.1,[(boden(x,d)+.01,.02),(boden(x,d)+.05,.05),(boden(x,d)+.09,.02)],'Rot',7)
b.draw('Liegewiese',0,0,0)

blume, b = Random(77), city_parts()          # flowers in the grass, thick along the hedge and round the trees
for i in range(260):
    if i%2:
        x, d = am_ufer(blume.uniform(-21.,21.),blume.choice((3.1,6.7,7.1,10.3))+blume.gauss(0.,.3))
    else:
        u, v, *_ = blume.choice(BAEUME[1:])
        x, d = u+blume.gauss(0.,1.1), v+blume.gauss(0.,.8)
    if min(zum_wasser.near(x,d),hinaus.near(x,d),querweg.near(x,d),leinpfad.near(x,d)) < .8 or hypot(x-HOF[0],(d-HOF[1])/.82) < 5.:
        continue
    m = blume.choice(('Weiß','Weiß','Gelb','Gelb','Rosa','Violett','Rot'))
    for _ in range(blume.randint(6,14)):
        u, v, r = x+blume.gauss(0.,.26), d+blume.gauss(0.,.2), blume.uniform(.02,.038)
        z = boden(u,v)+blume.uniform(.05,.1)
        b.face([(u-r,v,z-.4*r),(u,v-r,z-.6*r),(u+r,v,z),(u,v+.6*r,z+r)],m)
b.draw('Wiesenblumen',0,0,0)


def radler(q, m):
    for u in (-.14,.14):
        ring = [(u+.085*cos(i*tau/10),0.,.085+.085*sin(i*tau/10)) for i in range(11)]
        for a,c in zip(ring,ring[1:]):
            q.tube(a,c,.007,'Schwarz',n=3)
    for a,c in (((-.14,0.,.085),(0.,0.,.085)),((0.,0.,.085),(-.05,0.,.21)),((-.04,0.,.19),(.11,0.,.2)),((.11,0.,.22),(.14,0.,.085))):
        q.tube(a,c,.009,m,n=4)
    q.tube((-.05,0.,.22),(.03,0.,.38),.038,m,.05,6)
    q.vertical(.045,0.,.385,.45,.03,'Haut',.026,6)
    q.vertical(.045,0.,.44,.475,.034,'Weiß',.018,6)
    q.tube((.03,0.,.34),(.12,0.,.24),.013,m,n=4)
    q.tube((-.04,0.,.21),(.04,0.,.1),.02,'Nachtblau',.013,4)


def angler(q, m):
    """An angler under a green umbrella, the rod out over the water (+v)."""
    q.block(0.,0.,.09,.18,.16,.03,'Grün')
    mensch(q,0.,0.,.1,.38,m,sitzt=True)
    q.vertical(-.16,-.06,0.,.66,.012,'Stahl',n=4)
    schirm(q,[(.46,.58),(.3,.7),(0.,.78)],('Grün','Schirmgrün'),10,-.16,-.06)
    q.tube((.08,.1,.18),(.3,1.35,.62),.011,'Schwarz',.004,3)
    q.block(.28,-.05,.06,.18,.13,.12,'Blau')


b = city_parts()
for X,m in ((-4.9,'4f8560'),(-1.6,'8c4c7c'),(5.9,'3f74ad'),(8.4,'cf4a35'),(14.4,'4f8560')):
    x, d = am_ufer(X,.98)
    angler(Plot(b,x,d,boden(x,d)-.01,A+hand.uniform(-.2,.2)),m)
for s,u,m,r in ((38.,.25,'cf4a35',0.),(42.6,-.2,'e3b03a',pi),(43.7,.28,'3f74ad',0.),(50.2,.2,'f1eadc',0.),(51.,-.12,'4f8560',0.),(57.5,-.25,'dd7d39',pi),(33.,-.2,'3f74ad',pi)):
    x, d, h = leinpfad.at(s,u)
    radler(Plot(b,x,d,boden(x,d)+.015,h+r),m)
for X in (-6.6,-3.2,.4,3.9,7.2,10.8,-10.5,14.):   # benches that look at the wheel
    x, d = am_ufer(X,2.75)
    q = Plot(b,x,d,boden(x,d),A)
    q.block(0.,0.,.13,.62,.14,.03,'Holz')
    q.block(0.,-.09,.24,.62,.025,.14,'Holz')
    for s in (-.24,.24):
        q.block(s,-.02,.06,.04,.16,.12,'Stahl dunkel')
    for s in (-.15,.15):
        if hand.random() < .6:
            mensch(Plot(q,s,-.02,0.,pi),0.,0.,.15,.37,sitzt=True)
b.draw('Leinpfad • Besucher',0,0,0)


group('17  •  Wanne, Eickel und Bochum')


def ort(u, d):
    """The ground at depth d that appears u metres from the middle of the frame."""
    return u/town.lens.scale(d,town.base(d)), d


def bahnhof():
    """A brick station with a tall window, a clock tower and the roofs of its platforms."""
    b = city_parts()
    b.block(0.,0.,.6,8.,1.7,1.2,'brick')
    frieze(b,0.,0.,[(1.2,8.3,2.),(1.85,7.2,.1)],'redtile')
    b.block(0.,-.35,.95,2.2,1.4,1.9,'brick')
    b.add([(-1.25,-1.15,1.9),(1.25,-1.15,1.9),(0.,-1.15,2.9),(-1.25,.5,1.9),(1.25,.5,1.9),(0.,.5,2.9)],[(0,1,2),(0,2,5,3),(1,4,5,2)],'redtile')
    arch(b,0.,-1.07,.35,1.1,1.4,.55,'honey',8)
    for i in range(12):
        if abs(i-5.5) > 1.6:
            arch(b,(i-5.5)*.62,-.87,.3,.32,.6,.14,'honey' if i%3 else 'cool',5)
    b.block(3.1,-.2,1.6,.8,.8,3.2,'brick')
    frieze(b,3.1,-.2,[(3.2,1.,1.),(4.1,.06,.06)],'slate')
    b.face([(3.1+.26*cos(k*tau/12),-.615,2.8+.26*sin(k*tau/12)) for k in range(12)],'joinery')
    return b


def gueterzug(seed, n=15):
    """A goods train: containers, tank cars, covered and open wagons, a red locomotive in front."""
    zug, b = Random(seed), city_parts()
    b.block(0.,0.,.03,1.55*n+3.,1.,.1,'8a8278')
    for i in range(n):
        u, art = 1.55*(i-(n-1)/2), zug.choice('ccckkto') if i else 'l'
        b.block(u,0.,.2,1.42,.44,.1,'iron')
        for s in (-.45,.45):
            b.block(u+s,0.,.12,.3,.46,.12,'iron')
        if art == 'l':
            b.block(u,0.,.56,1.4,.46,.62,'c5342b')
            b.block(u,-.01,.66,1.2,.47,.16,'cool')
        elif art == 'c':
            for s in ((-.36,.36) if zug.random() < .5 else (0.,)):
                b.block(u+s,0.,.52,.7 if s else 1.4,.44,.5,zug.choice(('b5402f','2f5d93','d98b36','4d7f56','e3ddd0','3f8d92')))
        elif art == 'k':
            b.tube((u-.62,0.,.5),(u+.62,0.,.5),.24,zug.choice(('d8d4ca','6b6f74','b9b4a8')),n=8)
        elif art == 't':
            b.block(u,0.,.5,1.36,.44,.5,'7a4636')
        else:
            b.block(u,0.,.42,1.36,.44,.32,'5a5f63')
    return b


def viertel(x, d):
    """Gardens and the railway on the left, miners' brick rows on the right, then Wanne and the green towards Bochum."""
    r, u = town.rng.random(), x*distance/(distance+d)
    if -16.4 < u < -8.4 and d < 50.:         # keep the view of the station open
        return 'field'
    if u < -5.4 and d < 45.:
        return ('field','copse','villas','field','park','villas')[int(6*r)] if d < 38. else ('field','field','copse')[int(3*r)]
    if d < 50.:
        return ('villas','quarter','villas','quarter','park')[int(5*r)]
    if d < 72.:
        return ('quarter','villas','quarter','estate','copse','quarter')[int(6*r)]
    return ('copse','villas','field','copse','quarter','field')[int(6*r)]


for x,d,seed,n in ((-20.,46.6,3,17),(-13.5,48.4,8,14)):
    town.put(gueterzug(seed,n),x,d,.02,name='Güterzug',scale=.86)
town.put(bahnhof(),*ort(-12.4,51.2),.1,name='Wanne-Eickel Hauptbahnhof',flood=.3,scale=.92)
town.put(bd.church(5.2,1,wall='brick',roof='slate',cap='slate'),*ort(-10.9,63.),.5,name='Kirche Wanne',flood=.3)
town.put(bd.church(4.6,1,wall='brick',roof='slate',cap='copper',head='needle'),*ort(9.6,66.),.45,name='Kirche Eickel',flood=.3)
town.put(bd.headframe(4.3,tone='8a4a3a'),*ort(7.1,54.),.25,name='Fördergerüst')
town.put(bd.chimney(5.,r=.17,steam=3.4),*ort(16.4,78.),name='Schornstein')
town.put(bd.chimney(4.2,r=.15,bands=None,tone='a4573f'),*ort(-15.6,72.),name='Zechenschornstein')
town.put(bd.gasometer(2.3),*ort(-18.4,80.),name='Gasbehälter')
town.avenue([(14.,29.),(12.5,36.),(12.,46.),(13.4,60.),(12.6,80.),(13.,106.)],1.7,lamps=False)
town.fill(viertel,walls=('b7705a','a9583f','c98a6c','e6dccb','a9583f','ead9b8','b7705a'),roofs=('a4553f','8c4c3a','7b5a52','b9694a'),lamps=0,glow=1.2,lit=.36,leafy=1.5,apron=.2,
          paving='938a80',slabs=(4,5,6,8),where=lambda x,d: d > autobahn(x)+4.4)
town.stats()

halde = bd.hills('Halde',[(2.6,.02),(6.8,.1),(8.6,.7),(9.8,1.45),(10.8,1.95),(12.,2.1),(13.8,2.06),(14.8,1.7),(15.5,1.6),(16.8,.8),(18.4,.16),(22.,.02)],d=122.,foot=.4125,haze=.27,woods=('7f8f4c','a3aa62'),canopy=.012,detail=.9,seed=3,rugged=.3)
bd.put(bd.turbine(1.7,angle=.5),'Windrad',*halde.crest(12.8),haze=.3,paint=True)
vorn = bd.hills('Bochumer Rücken',[(-40,.6),(-30,.95),(-22,.8),(-15,1.1),(-9.,.84),(-3,1.02),(4,.86),(9,1.1),(18,.9),(26,1.14),(40,.7)],d=146.,foot=.4118,haze=.42,detail=.75,seed=8,lights=46)
for u,h in ((-19.4,1.5),(-17.8,1.25),(18.6,1.4)):   # works on the way to Bochum
    bd.put(bd.chimney(h,r=.055,bands=None,tone='9a7266'),'Schlot',*vorn.crest(u),haze=.45,paint=True)
bd.put(bd.turbine(1.3,angle=1.1),'Windrad im Süden',*vorn.crest(-13.2),haze=.42,paint=True)
bd.hills('Ruhrhöhen',[(-40,1.36),(-30,1.62),(-20,1.4),(-12,1.76),(-5,1.5),(3,1.6),(11,1.42),(20,1.8),(30,1.56),(40,1.3)],d=178.,foot=.4112,haze=.62,detail=.7,seed=4)


group('18  •  Bäume')
rinde = city_parts()
surface('Rinde','6d5a49',.9,texture=('45372b',(5.,5.,3.),.02))
kronen = Batch([foliage('Laub '+t,t) for t in ('2d4a2b','476a31','698c3d','90a849','b4bf5c','d3a745','c4682f','53793e','3a5b4a','83a075','b2a55c')])
LAUB = ((0,1,2),(0,1,2),(1,2,3),(0,7,2),(1,2,3),(1,7,3))
HERBST = ((1,3,5),(2,4,5))


def krone(c, r, h, ton, n, hang_=0.):
    """One bough of a crown: a dark heart inside a broken coat of small leaves, the young ones on top."""
    dark, mid, light = ton
    kern = .5/(1.+hang_)
    herz = [c+xyz(kern*r*cos(a),kern*r*sin(a),h*garten.uniform(-.14,.14)) for a in (i*tau/6+garten.random() for i in range(6))]
    low, top = c-up*h*.42, c+up*h*.8*kern
    for p,q in zip(herz,herz[1:]+herz[:1]):
        kronen.face([low,q,p],dark)
        kronen.face([p,q,top],dark)
    for i in range(n):
        a, t = i*2.399+garten.uniform(-.3,.3), garten.uniform(-.75,1.)
        aus, quer = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = c+aus*r*sqrt(1-.85*t*t)*garten.uniform(.94,1.12)+up*h*t-up*hang_*h*garten.uniform(.4,1.3)*(1.-.7*max(t,0.))
        bud = c.lerp(tip,.4)
        mitte, v = bud.lerp(tip,.55)+up*h*.1, quer*r*garten.uniform(.14,.23)
        kronen.face([bud,mitte+v,tip,mitte-v],garten.choice((mid,light,light) if t > .25 else (mid,mid,dark) if t > -.25 else (dark,)))
        for _ in range(3):
            p = c.lerp(tip,garten.uniform(.55,1.04))
            e = p+(aus*.28+quer*garten.choice((-.38,.38))+up*(garten.uniform(-.28,.24)-.35*hang_))*r
            w = (e-p).cross(up).normalized()*r*garten.uniform(.08,.15)
            m = p.lerp(e,.58)+up*.05*r
            kronen.face([p,m-w,e,m+w],garten.choice((mid,light,light) if t > .1 else (mid,dark)))


def baum(x, d, h, ton=None, weit=1., z=0.):
    """A lime, a maple or a robinia: boughs in rings that grow smaller towards the top. Finer close by."""
    span = TreeSpan(x,d,z,kronen,rinde)
    ton = ton or garten.choice(LAUB)
    nah_ = d < -30.
    rinde.tube((x,d,z-.1),(x+garten.uniform(-.03,.03)*h,d,z+.5*h),.032*h,'Rinde',.015*h,n=6)
    stufen = ((7,.24,.41,.165),(6,.19,.57,.17),(4,.12,.73,.15),(1,0.,.87,.12)) if nah_ else ((5,.21,.45,.19),(4,.13,.65,.19),(1,0.,.85,.15))
    for zahl,aus,hoch,r in stufen:
        turn = garten.uniform(0,tau)
        for i in range(zahl):
            a, g = turn+i*tau/zahl+garten.uniform(-.25,.25), aus*h*weit*garten.uniform(.82,1.16)
            c = x+g*cos(a), d+g*sin(a), z+h*hoch*garten.uniform(.94,1.06)
            if nah_ and hoch < .5 and i%2:
                rinde.tube((x,d,z+.3*h),c,.013*h,'Rinde',.005*h,4)
            k = r*h*weit*garten.uniform(.88,1.14)
            krone(xyz(*c),k,.88*k/sqrt(weit),ton,17 if nah_ else 10)
    span.finish()


def weide(x, d, h, z=0.):
    """A willow that hangs over the water."""
    span = TreeSpan(x,d,z,kronen,rinde)
    rinde.vertical(x,d,z-.1,z+.5*h,.04*h,'Rinde',.025*h,6)
    for i in range(10):
        a = i*2.399
        aus, hoch = (.29,.56) if i < 6 else (.15,.74) if i < 9 else (0.,.86)
        krone(xyz(x+aus*h*cos(a),d+aus*h*sin(a),z+hoch*h),.18*h,.18*h,(8,2,9),17,1.15)
    span.finish()


def busch(x, d, r, ton=None, z=0.):
    span = TreeSpan(x,d,z,kronen,rinde)
    ton, a = ton or garten.choice(LAUB+HERBST[:1]), garten.uniform(0,tau)
    for i in range(3):
        krone(xyz(x+.42*r*cos(a+i*tau/3),d+.42*r*sin(a+i*tau/3),z+(.4+.12*(i == 0))*r),.62*r,.5*r,ton,6)
    span.finish()


for x,d,h,ton in BAEUME:
    baum(x,d,h*garten.uniform(.95,1.05) if ton is None else h,ton,1. if ton is None else 1.12,z=boden(x,d))
for X,e,h,art in ((-16.9,3.5,2.5,weide),(-20.8,5.4,2.9,baum),(-24.4,3.6,2.9,weide),(-10.9,6.1,2.,baum),(12.4,3.9,2.4,weide),(15.4,5.6,2.7,baum),(18.6,3.4,2.8,baum),(22.,5.2,3.,baum),(25.,3.6,2.9,weide)):
    x, d = am_ufer(X,e)
    art(x,d,h,z=boden(x,d))
for X in schritte(-26.,26.,.6):              # shrubs in the rubble, open where people look at the water
    if (X < -8.4 or X > 9.6) and garten.random() < .6:
        x, d = am_ufer(X+garten.uniform(-.2,.2),.72)
        busch(x,d,garten.uniform(.2,.4),z=-.3)
for X in schritte(-24.,24.,.42):             # a hedge between the lawn and the cross path
    x, d = am_ufer(X,7.7)
    if zum_wasser.near(x,d) > .95 and garten.random() < .92:
        busch(x,d,garten.uniform(.25,.33),(0,1,7),z=boden(x,d))


def hain(count, x0, x1, d0, d1, h, abstand, ok=lambda x,d: True, art=baum):
    """A stand of trees wherever the plan has room."""
    found = []
    for _ in range(count*30):
        x, d = garten.uniform(x0,x1), garten.uniform(d0,d1)
        r = .5*h
        if len(found) < count and ok(x,d) and gasse.near(x,d) > .6+.25*h and plaetze.fits(x,d,r,r) and all(hypot(x-a,d-c) > abstand for a,c in found):
            found.append((x,d))
            plaetze.reserve(x,d,.4*r,.4*r,fixed=True)
    for x,d in found:
        art(x,d,h*garten.uniform(.78,1.2))


hain(15,-15.,15.,10.8,21.4,1.75,2.)          # the old limes of the village
hain(7,-7.,4.4,6.4,9.,1.4,1.6)
hain(12,-26.,-9.,7.5,12.,1.8,1.8)
hain(16,-34.,-13.,11.,21.6,2.,1.9)
hain(16,14.,34.,10.5,21.4,2.,1.9)
hain(8,22.5,30.,-2.,10.,2.3,1.8)
hain(9,-32.,-23.,-6.,9.,2.3,1.8)
for x in schritte(-34.,34.,.62):             # bushes on the slope of the motorway
    if garten.random() < .72:
        o = garten.uniform(-3.5,-2.5)
        busch(x,autobahn(x)+o,garten.uniform(.22,.5),z=max(-.05,(o+4.2)*.5-.2))
kronen.flush('Crown clusters')['breeze'] = .34
rinde.draw('Crown clusters • Stämme',0,0,0)


group('19  •  Besucher und Licht')
b = city_parts()


def gedraenge(n, ort_, z=0., h=.38):
    """n visitors in twos and threes at places drawn from ort_."""
    while n > 0:
        x, d = ort_()
        for _ in range(hand.choice((1,2,2,3,4))):
            u, v = x+hand.gauss(0.,.16), d+hand.gauss(0.,.13)
            mensch(b,u,v,z,h*hand.uniform(.9,1.1)*(1. if hand.random() < .84 else .66))
            n -= 1


def auf(weg, breit, s0=0., s1=None):
    def ort_():
        x, d, _ = weg.at(hand.uniform(s0,s1 or weg.length),hand.uniform(-breit,breit))
        return x, d
    return ort_


gedraenge(115,lambda: kanal(hand.uniform(-11.6,24.),hand.uniform(.55,1.7)))
gedraenge(34,lambda: kanal(hand.uniform(-4.6,3.4),hand.uniform(1.7,2.6)))
gedraenge(40,lambda: kanal(hand.uniform(-25.,-11.4),hand.uniform(.5,1.9)))
gedraenge(80,auf(gasse,.62))
gedraenge(44,lambda: kanal(hand.uniform(-6.6,3.8),hand.uniform(9.,10.)))
gedraenge(34,lambda: kanal(hand.uniform(-6.6,4.6),hand.uniform(14.3,15.4)))
gedraenge(26,lambda: kanal(hand.uniform(-10.4,-5.8),hand.uniform(5.6,10.)))
gedraenge(40,lambda: kanal(hand.uniform(-22.,-10.6),hand.uniform(6.8,8.)))
gedraenge(26,lambda: kanal(hand.uniform(8.4,14.6),hand.uniform(5.6,7.)))
gedraenge(44,lambda: kanal(hand.uniform(-5.6,2.6),hand.uniform(11.7,12.7)))
gedraenge(30,lambda: kanal(hand.uniform(-11.,-9.6),hand.uniform(1.6,8.)))
gedraenge(36,lambda: kanal(hand.uniform(3.6,14.6),hand.uniform(2.,2.7)))
gedraenge(26,lambda: kanal(hand.uniform(-20.,-11.),hand.uniform(1.6,2.6)))
gedraenge(24,lambda: kanal(hand.uniform(-24.,-11.),hand.uniform(13.4,14.6)))
for X,Y in ((-6.4,1.5),(1.9,1.3),(9.2,1.5),(-10.4,2.3),(3.6,6.4)):   # balloon sellers
    x, d = kanal(X,Y)
    mensch(b,x,d,0.,.4,'cf4a35')
    for i in range(13):
        a, r = i*2.399, .055*sqrt(i)
        u, v, w = x+.1+r*cos(a), d+r*sin(a), .92-.35*r*r/.04+.05*(i%3)
        b.tube((x+.1,d,.3),(u,v,w-.06),.004,'Weiß',n=3)
        lathe(b,u,v,[(w-.075,.012),(w-.03,.055),(w+.03,.062),(w+.075,.02)],('Rot','Gelb','Türkis','Blau','Rosa','Orange')[i%6],7)
for _ in range(16):
    x, d, _ = leinpfad.at(hand.uniform(26.,66.),hand.uniform(-.4,.4))
    for k in range(hand.choice((1,2,2,3))):
        mensch(b,x+.17*k+hand.uniform(-.04,.04),d+hand.uniform(-.13,.13),boden(x,d)+.014,.38*hand.uniform(.92,1.08))
for _ in range(24):
    x, d, _ = (zum_wasser,hinaus)[_%2].at(hand.uniform(.4,9.),hand.uniform(-.4,.4))
    for k in range(hand.choice((1,2,3))):
        mensch(b,x+.18*k+hand.uniform(-.05,.05),d+hand.uniform(-.2,.2),boden(x,d)+.02,.38*hand.uniform(.92,1.08))
b.draw('Besucher',0,0,0)

b = city_parts()                             # the promenade: railing, lamps and tubs of flowers
K = Plot(b,0.,KD,0.,A)
for X in schritte(-12.2,34.,.5):
    K.vertical(X,.2,.05,.34,.014,'Weiß',n=4)
for z in (.2,.34):
    K.tube((-12.2,.2,z),(34.,.2,z),.013,'Weiß',n=4)
for X in schritte(-12.,33.,2.6):
    K.vertical(X,.34,0.,.92,.022,'Stahl dunkel',.014,6)
    lathe(K,X,.34,[(.9,.05),(.94,.085),(1.04,.085),(1.1,.03)],'Lampenkopf',8)
for X in schritte(-12.,33.,2.6)[:-1]:        # bulbs from lamp to lamp, doubled by the canal
    lichterkette(K,(X,.33,.9),(X+45./17.,.33,.9),.15,.17)
for X in schritte(-10.6,32.,2.6):
    K.block(X,.42,.09,.7,.2,.18,'Kanalstein')
    for i in range(7):
        m = ('Rot','Rosa','Gelb','Weiß')[(i+round(X))%4]
        K.vertical(X-.27+.09*i,.42+.03*(i%2),.17,.27,.05,m,.02,5)
b.draw('Uferpromenade',0,0,0)
b = city_parts()
for s in schritte(6.4,17.6,1.9):             # strings of bulbs over the lane to the church
    (x,d,_), (u,v,_) = gasse.at(s,.84), gasse.at(s+.3,-.84)
    for p,o in ((x,d),(u,v)):
        b.vertical(p,o,0.,1.95,.024,'Weiß',.018,6)
    lichterkette(b,(x,d,1.92),(u,v,1.92),.2,.17)
b.draw('Gasse • Lichterketten',0,0,0)


def fahne(x, d, z, w, h, toene, rot=0.):
    """A tall banner that hangs from its pole along the hoist."""
    cols, rows = 7, 10
    p = lambda i,j: (w*i/cols*(.95+.03*sin(j)),.12*w*(i/cols)*sin(5.2*i/cols+.5*j),-h*j/rows-.1*w*(i/cols)**2)
    b = city_parts()
    for i in range(cols):
        for j in range(rows):
            b.face([p(i,j+1),p(i+1,j+1),p(i+1,j),p(i,j)],toene[j*len(toene)//rows])
    ob = b.draw('Fahne',x,d,z,rot)
    ob['breeze'] = 1.


b = city_parts()
for i,X in enumerate((-11.2,-5.6,3.9,9.,13.9,19.4,24.4)):
    x, d = kanal(X,.62)
    b.vertical(x,d,0.,3.05,.032,'Weiß',.02,6)
    b.vertical(x,d,3.05,3.12,.05,'Gold',.01,6)
    fahne(x+.02,d,3.,.62,1.35,(('Rot','Weiß'),('Gelb','Blau'),('Türkis','Weiß'),('Rot','Gelb'))[i%4],.12)
q = Plot(b,RX,RD,0.,RT)
for s in (-1,1):
    x, d, _ = q.point(s*3.7,-1.9)
    b.vertical(x,d,0.,2.7,.03,'Weiß',.02,6)
    fahne(x+.02,d,2.66,.56,1.1,('Rot','Gelb') if s < 0 else ('Blau','Weiß'),.2)
b.draw('Masten',0,0,0)

R = Plot(None,RX,RD,0.,RT)                   # lamps: the wheel first
for u,v,z,power,tint in ((-2.6,-3.,.5,26.,'ffb25a'),(2.6,-3.,.5,26.,'ffb25a'),(0.,-1.4,1.1,20.,'5aa8ff'),(-3.,-.2,1.3,16.,'ff6a4a'),(3.,-.2,1.3,16.,'3fd8d0')):
    licht('Riesenrad',*R.point(u,v,z),2.*power,.15,tint)
for x,d,z,power,tint in ((6.,-3.4,2.3,30.,'ffb45e'),(7.5,-3.3,1.2,20.,'ff5a46'),(-7.9,-4.5,1.,20.,'ffc88a'),(-7.9,-4.4,2.2,18.,'ffb0c8'),(-8.3,3.4,1.4,22.,'58a8ff'),(-8.3,3.2,4.2,22.,'46ddd6'),
                         (8.7,6.2,1.6,34.,'ff6048'),(13.4,3.4,1.2,24.,'ffc070'),(8.4,6.8,4.4,20.,'ffd090'),(-14.6,-1.4,1.2,24.,'5cb8ff'),(-12.2,-1.6,1.2,24.,'ff7ac0'),
                         (-20.6,-3.8,1.1,22.,'5cf08a'),(-18.,-3.7,1.8,22.,'b07cff'),(-15.6,3.2,1.6,28.,'52c4ff'),(-12.4,4.4,2.4,16.,'ffc070'),(12.4,-2.6,1.6,28.,'ffb050'),
                         (15.8,-2.2,1.5,34.,'ffb760'),(18.6,-1.8,1.3,30.,'ffc478'),(20.6,2.4,1.1,26.,'ffb760')):
    licht('Fahrgeschäft',x,d,z,2.2*power,.18,tint)
for x,d,power,tint in ((-5.2,3.,20.,'ffb85c'),(-2.4,3.5,20.,'ff8a4a'),(.6,3.9,20.,'ffb85c'),(3.9,1.8,22.,'ffc070'),(4.6,5.,22.,'ff9a50'),(4.9,8.6,22.,'ffc070'),(5.,12.4,20.,'ffc88a'),(4.,16.6,18.,'ffc88a'),(-5.4,8.2,20.,'50c8ff'),(-1.8,8.6,20.,'ffb85c'),
                       (1.8,9.2,18.,'ff7a54'),(-13.,2.2,20.,'ffb85c'),(-18.4,1.6,20.,'ffb85c'),(-21.6,8.6,18.,'ffb85c'),(-14.2,9.2,18.,'ffb85c'),(10.6,1.6,20.,'ffb85c'),(-9.6,13.6,15.,'ffc88a'),(-3.6,14.2,15.,'ffc88a'),(1.4,14.8,15.,'ffc88a'),(9.8,14.4,15.,'ffc88a'),(12.8,18.,14.,'ffc88a'),(-7.4,17.6,14.,'ffc88a')):
    licht('Gasse',x,d,1.6,4.*power,.14,tint)
for X in schritte(-12.,33.,2.6)[1:13:2]:
    licht('Promenade',*kanal(X,.3),.86,42.,.07)
K = Plot(None,0.,KD,0.,A)
for X,Y,power in ((-14.,-6.55,20.),(-18.6,-6.55,20.),(-23.,-6.55,18.),(-13.6,-1.2,14.),(-19.4,-11.2,14.)):
    licht('Schleuse',*K.point(X,Y,2.),1.7*power,.12,'ffe0b0')
b = city_parts()
L = Plot(b,0.,KD,0.,A)
for X,Y in ((-14.,-6.55),(-18.6,-6.55),(-23.,-6.55),(-27.6,-6.55),(-13.6,-1.2),(-19.4,-11.2),(-19.4,-1.2),(-25.,-11.2)):
    L.vertical(X,Y,OBEN,2.12,.03,'Stahl',.02,6)
    L.block(X,Y,2.14,.3,.12,.05,'Stahl dunkel')
    L.block(X,Y,2.105,.24,.09,.02,'Lampenkopf')
for s in schritte(20.,72.,3.4):              # lamps on the towpath
    x, d, _ = leinpfad.at(s,.86)
    b.vertical(x,d,boden(x,d)-.05,.78,.02,'Stahl dunkel',.014,6)
    lathe(b,x,d,[(.76,.04),(.8,.075),(.89,.075),(.95,.02)],'Lampenkopf',8)
b.draw('Laternen',0,0,0)
for s in schritte(20.,72.,3.4)[2:14:2]:
    x, d, _ = leinpfad.at(s,.86)
    licht('Leinpfad',x,d,.74,16.,.06)
for x,d,z in sorted(FEUER,key=lambda p: hypot(p[0]-HOF[0],p[1]-HOF[1]-3.))[:9]:
    licht('Vorzelt',x,d,z,16.,.08,'ffb660')
for r,a in ((2.6,.9),(2.6,2.4),(2.6,4.),(2.6,5.4)):
    x, d = im_hof(r,a)
    licht('Lichterkette',x,d,1.6,60.,.12,'ffbe74')
licht('Fahrgastschiff',*kanal(9.4,-2.1),.5,12.,.12,'ffc98a')
print('Lampen',anzahl[0])

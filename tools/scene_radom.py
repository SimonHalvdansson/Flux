"""Radom • The village museum and its post mills from above, looking north-east (bearing about 47 degrees).

West is on the left, so the evening sun stands there and lights the sails, which face the west wind. Behind the
museum the town has moved in from six kilometres, in its true order from left to right: the power station at Kozienice
(38 degrees), St Wenceslas (41), the town hall (42), the Corazzi palace (50), the cathedral (53) and the airport (72),
which is squeezed in from beyond the right edge. The cathedral shows its west front with the south side on its right.
How mills, farmsteads, manor and watermill stand to each other is our own arrangement. The large mill is drawn bigger than the houses.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 15.5, 190., 3.3
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,460.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import frieze, lathe, polygon, rings
from hillside import TreeSpan, color, foliage, key, moments

lens, plots, los = bd.Lens(), Plots(), Random(1725)
K, M = .43, .6                                 # scene metres per metre of a house, and of the mill in the middle
WODA, STOK, MIASTO = -.42, 9., 36.             # the pond, where the ground begins to fall, and where the town takes over
KOPIEC = (-.7,1.8)                             # the knoll with the large mill


def lerp(a, b, t):
    return a+(b-a)*t


def gladko(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


def pasy(a, b, step):
    n = max(1,round(abs(b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def szum(x, y, s=0.):
    """Smooth, cheap noise between about -1 and 1."""
    return .6*sin(2.3*x+1.7*s)*cos(1.9*y-s)+.4*sin(4.1*x-2.9*y+3.*s)


class Linia:
    """A smooth line through (x, d) points, measured along its length. Offsets count to the right of it."""
    def __init__(self, points, step=.3):
        fine = []
        for i in range(len(points)-1):
            p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
            for j in range(16):
                t = j/16.
                fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                      +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
        fine = np.array(fine+[points[-1]])
        run = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(fine,axis=0).T))))
        self.length, self.step = float(run[-1]), step
        self.s = np.linspace(0.,self.length,int(self.length/step)+2)
        self.x, self.d = (np.interp(self.s,run,fine[:,a]) for a in (0,1))
        tx, td = np.gradient(self.x), np.gradient(self.d)
        n = np.hypot(tx,td)
        self.tx, self.td = tx/n, td/n

    def at(self, s, o=0.):
        x, d, a, b = (float(np.interp(s,self.s,q)) for q in (self.x,self.d,self.tx,self.td))
        return x+o*b, d-o*a, atan2(b,a)

    def obok(self, x, d):
        """Length along the line and signed distance to its right, for numbers or arrays."""
        x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
        fx, fd = x.ravel(), d.ravel()
        i = np.concatenate([np.argmin((a[:,None]-self.x)**2+(b[:,None]-self.d)**2,axis=1)
                            for a,b in ((fx[j:j+4000],fd[j:j+4000]) for j in range(0,len(fx),4000))])
        dx, dd = fx-self.x[i], fd-self.d[i]
        along, side = dx*self.tx[i]+dd*self.td[i], dx*self.td[i]-dd*self.tx[i]
        side = np.where(np.abs(along) <= self.step,side,np.copysign(np.hypot(dx,dd),side))
        return (self.s[i]+along).reshape(x.shape), side.reshape(x.shape)

    def przy(self, d):
        """The length at which the line passes depth d for the first time."""
        return float(self.s[int(np.argmax(self.d >= d))])


# --- Lines on the map ----------------------------------------------------------------------------------------------

TRAKT = Linia([(3.4,-66.),(2.4,-56.),(-.2,-45.),(-3.2,-35.),(-3.9,-26.),(-2.2,-18.4),(.5,-12.6),(2.4,-8.2),(3.5,-3.6),(3.7,1.4),(3.6,6.2),(2.4,11.6),(1.,17.5),(.4,24.),(1.4,31.),(3.4,37.)])
DROGA = Linia([(-2.4,-18.8),(-3.4,-13.8),(-5.6,-9.6),(-9.4,-7.7),(-14.,-7.2),(-20.,-8.4),(-32.,-11.)])            # to the farmsteads on the left
POLNA = Linia([(3.5,7.6),(5.6,8.4),(8.8,8.2),(13.,7.6),(18.6,9.4),(25.,9.),(34.,10.)])                              # behind the watermill, past the manor
PRZEDNIA = Linia([(-5.2,-9.9),(-2.6,-6.9),(.4,-5.5),(3.3,-4.6)])                                                    # below the knoll
LEWA = Linia([(2.6,11.),(-.8,10.4),(-4.6,9.2),(-9.,8.6),(-14.,10.6),(-21.,10.),(-33.,12.)])                         # behind the mill to the left
POTOK = Linia([(8.,-6.),(6.9,-10.6),(7.4,-16.4),(9.4,-23.),(8.9,-31.),(9.6,-40.),(12.4,-51.),(13.,-66.)])           # out of the pond, towards the viewer
MLYNOWKA = Linia([(37.,8.),(29.,5.6),(22.6,3.6),(18.6,2.4),(16.,.9),(14.4,-.5),(13.2,-1.9),(12.,-3.2),(10.9,-4.)])  # the mill stream and its fall into the pond
STAW = (8.6,-5.1,4.3,3.3)                                                                                           # centre and half axes of the pond
MLYN = (8.7,1.15,.04)                                                                                               # the watermill and its bearing
SCIEZKI = ((TRAKT,.62),(DROGA,.5),(POLNA,.46),(LEWA,.46),(PRZEDNIA,.46))


def szeroko(s):
    """Half the width of the brook."""
    return .52+.12*np.sin(.5*np.asarray(s,float))


def od_wody(x, d):
    """Metres from the edge of the pond or the brook, negative on the water."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    a, b, w, l = STAW
    u, v = (x-a)/w, (d-b)/l
    t = np.arctan2(v,u)
    edge = 1+.06*np.sin(2*t+.6)+.05*np.sin(3*t-1.1)+.025*np.sin(5*t+.3)
    s, o = POTOK.obok(x,d)
    return np.minimum((np.hypot(u,v)/edge-1)*l,np.abs(o)-szeroko(s))


za_mlynem = lens.recede(STOK,0.,MIASTO,.467)
TABLICA = np.arange(-90.,MIASTO+4.,.5)
WYSOKO = np.array([za_mlynem(d) for d in TABLICA])
# The smaller mills: place, bearing, scale, angle of the sails, walls, roof, height of the knoll.
# Turn the two mills flanking the knoll inwards. Even the outer sail
# tips should clear the phone edge with the standard crop.
KOZLAKI = ((7.94,25.4,-29.,.285,36.,'Deski szare','Gont',1.1),
           (-7.93,24.6,24.,.3,31.,'Deski ciemne','Gont ciemny',.8),
           (15.1,25.4,-62.,.32,38.,'Deski rude','Gont',.9),
           (-21.4,26.,-24.,.33,20.,'Deski szare','Gont',.6))
WZGORKI = ((*KOPIEC,3.3,1.), *((x,d,2.1,h) for x,d,*_,h in KOZLAKI), (17.2,1.4,3.1,1.7))        # knolls, the last one is the mill dam


def teren(x, d):
    """Height of the ground, for numbers or arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    z = np.interp(d,TABLICA,WYSOKO)+.13*np.sin(.23*x+.9)*np.sin(.19*d+.5)+.06*np.sin(.41*x-.27*d)
    for a,b,r_,h in WZGORKI:
        z = z+h/(1+(np.hypot(x-a,d-b)/r_)**4)
    s, o = MLYNOWKA.obok(x,d)
    z = z-.2*np.exp(-(o/.55)**2)*gladko((od_wody(x,d)+.2)/.8)
    return lerp(WODA-.5,z,gladko((od_wody(x,d)+.75)/1.6))


def ziemia(x, d):
    return float(teren(x,d))


# --- Materials -------------------------------------------------------------------------------------------------------

def sciana_osie(g):
    """Metres along a wall and upwards, whatever its bearing."""
    geo = g.node('NewGeometry').outputs
    across = g.node('VectorMath',geo['True Normal'],geo['Position'],operation='CROSS_PRODUCT').outputs[0]
    return g.node('SeparateXYZ',across).outputs[2], g.node('SeparateXYZ',geo['Position']).outputs[2]


def deski(name, ciemne, jasne, width, *, leza=False, fuga='2a2019', spoina=.13, okraglo=0.):
    """Boards or logs drawn by the shader. They stand upright, or lie one on the other."""
    g = bd._Graph(surface(name,jasne,.86))
    a, z = sciana_osie(g)
    across, along = (z,a) if leza else (a,z)
    run = g.math('DIVIDE',across,width)
    cell, part = g.math('FLOOR',run), g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',run),.5))
    tone = g.node('TexWhiteNoise',None,cell,noise_dimensions='1D').outputs['Value']
    grain = g.node('CombineXYZ',g.math('MULTIPLY',across,2.6/width),g.math('MULTIPLY',along,.22/width),g.math('MULTIPLY',cell,.37)).outputs[0]
    grain = g.node('TexNoise',grain,None,1.,3.,.6).outputs[0]
    out = g.blend(g.math('ADD',g.math('MULTIPLY',tone,.55),g.math('MULTIPLY_ADD',grain,1.1,-.32),clamp=True),color(ciemne),color(jasne))
    if okraglo:
        shade = g.node('MapRange',part,.12,.5,1.,1.-okraglo).outputs[0]
        out = g.blend(1.,out,g.node('CombineXYZ',shade,shade,shade).outputs[0],'MULTIPLY')
    joint = g.node('MapRange',part,.5-spoina,.5-.3*spoina,0.,1.).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(joint,out,color(fuga)))
    bump = g.node('Bump',.5,.012,None,g.math('SUBTRACT',g.math('MULTIPLY',grain,.4),joint))
    g.set(bump.inputs['Height'],g.math('SUBTRACT',g.math('MULTIPLY',grain,.4),joint))
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    return name


deski('Deski młyna','8a7056','cfb28c',.25*M,fuga='4a3828')
deski('Deski szare','655e55','a1978a',.25*.32)
deski('Deski ciemne','3f2c20','785439',.25*.32)
deski('Deski rude','5e3b26','9a6540',.25*.32)
deski('Deski stodoły','5d4b3b','9b8165',.24*K)
deski('Szalówka','4c3525','87603f',.24*K)
deski('Bale ciemne','4a3323','7d5a3c',.25*K,leza=True,fuga='d8cbb2',spoina=.16,okraglo=.35)
deski('Bale smolone','33251c','5d4331',.25*K,leza=True,fuga='1f1712',spoina=.12,okraglo=.4)
deski('Bale białe','dcd6c8','f8f4ea',.25*K,leza=True,fuga='c4beb0',spoina=.12,okraglo=.16)
deski('Bale niebieskie','9fbccb','c6dbe2',.25*K,leza=True,fuga='8aa7b6',spoina=.12,okraglo=.16)
for name,tone,shade in (
        ('Śmigi','5b3f2c','3a281b'), ('Śmiga','4b3323','30211a'), ('Belki','6b4c34','45301f'), ('Drewno','8a6442','5f432b'), ('Drewno szare','8f867a','655d53'), ('Drewno jasne','c39d6c','96744b'),
        ('Zapierzenie','e1be89','b18552'), ('Zapierzenie jasne','f0d3a1','c7955f'),
        ('Tynk biały','f7f2e6','dfd8c8'), ('Tynk cokół','cfc6b4','a89f8d'), ('Kamień polny','a59c8f','746c62'), ('Rama biała','fbf8f0','e4dfd2'), ('Okiennice zielone','4f7d5c','355a41'),
        ('Okiennice niebieskie','4f7fa8','365d80'), ('Okiennice czerwone','a8453a','7a3029'), ('Drzwi','7a4f33','52341f'), ('Cegła','a9583f','7d3e2d'), ('Kora','6d5744','46372a'),
        ('Kora sosny','a8683f','6f432a'), ('Kora brzozy','eae5d9','8d877c'), ('Słoma','c9a466','96753f'), ('Słoma ciemna','8d7750','62512f'), ('Snopy','e2bd6c','b48b43'), ('Glina','b9744c','8a5236')):
    surface(name,tone,.82,texture=(shade,(3.1,3.3,3.7),.012))
surface('Siano','c2b265',.92,texture=('857838',(9.,9.,2.6),.03))
for name,tone,shade,course in (('Gont','8d7a68','5b4c40',.085), ('Gont ciemny','6e5c4d','453a31',.085), ('Gont młyna','87725e','56473a',.11)):
    city_bond(surface(name,tone,.84,texture=(shade,(4.,4.4,2.4),.016)),course=course)
for name,tone in (('Biel','fbf9f2'), ('Czerń','25252a'), ('Czerwień','c8372e'), ('Błękit','4d86b8'), ('Żółć','f0c140'), ('Zieleń','3f7d55'), ('Pomarańcz','e08030'), ('Róż','d9798f'),
                  ('Skóra','e2ab86'), ('Skóra ciemna','c28762'), ('Włosy','4a3628'), ('Kasztan','8a4a2a'), ('Grzywa','2e2019'), ('Dziób','e2702c'), ('Granat','2f4468'), ('Kapelusz','dcbf7c')):
    surface(name,tone,.62)
surface('Żelazo','33363a',.45,.5)
surface('Złoto','e2b13e',.3,.7)


def swieci(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


for i,(base,shade,tint,gain) in enumerate((('4b6273','2b3d4c','986549',.04), ('596a74','303c47','ffb765',.7), ('4a5863','2a333d','ffc271',1.5), ('5b4b42','2c2428','ffa850',2.1))):
    surface('Szyba %d'%i,base,.28,.12,(shade,(6.,6.,3.),.001))
    swieci('Szyba %d'%i,tint,gain,(.5,.02,.42,.95,1.1))
surface('Latarnia','ffd79a',.35)
swieci('Latarnia','ffc877',7.,(.6,0.,.3,1.,1.05))


def szyba():
    return 'Szyba %d'%los.choice((0,1,2,2,3))


def strzecha():
    """Straw laid down the slope: fine threads, courses, moss where it is old."""
    g = bd._Graph(surface('Strzecha','c2a067',.95))
    at = g.node('SeparateXYZ',g.node('Attribute',attribute_name='Słoma').outputs['Vector']).outputs
    a, b, age = at
    thread = g.node('TexNoise',g.node('CombineXYZ',g.math('MULTIPLY',a,11.),g.math('MULTIPLY',b,1.3),g.math('MULTIPLY',age,31.)).outputs[0],None,1.,4.,.62).outputs[0]
    patch = g.node('TexNoise',g.node('CombineXYZ',g.math('MULTIPLY',a,.62),g.math('MULTIPLY',b,.8),g.math('MULTIPLY',age,17.)).outputs[0],None,1.,3.,.55).outputs[0]
    t = g.math('ADD',g.math('MULTIPLY_ADD',thread,1.5,-.55),g.math('MULTIPLY_ADD',patch,.7,-.1),clamp=True)
    young = g.blend(t,color('8f6d3a'),color('dcb773'))
    old = g.blend(t,color('6a5d47'),color('ab9b7c'))
    out = g.blend(age,young,old)
    moss = g.node('MapRange',g.math('ADD',patch,g.math('MULTIPLY',age,.16)),.6,.74,0.,.62).outputs[0]
    out = g.blend(moss,out,color('76803f'))
    course = g.math('FRACT',g.math('DIVIDE',b,.62))
    out = g.blend(g.node('MapRange',course,.0,.16,.34,0.).outputs[0],out,color('4b3a22'))
    g.set(g.bs.inputs['Base Color'],out)
    bump = g.node('Bump',.7,.02)
    g.set(bump.inputs['Height'],thread)
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


strzecha()


def grunt(name, ciemny, jasny, suchy, share=.5, grain=8., bump=.02):
    """Turf or sand: broad patches and fine grain."""
    g = bd._Graph(surface(name,jasny,.94))
    fine, wide = g.noise(grain,4.), g.noise(.42,3.)
    out = g.blend(g.math('MULTIPLY_ADD',fine,1.7,-.36,clamp=True),color(ciemny),color(jasny))
    dry = g.node('MapRange',g.math('MULTIPLY_ADD',fine,.35,wide),.72-.2*share,.95-.2*share,0.,.8).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(dry,out,color(suchy)))
    b = g.node('Bump',.5,bump)
    g.set(b.inputs['Height'],fine)
    g.set(g.bs.inputs['Normal'],b.outputs[0])
    return g


def uprawa(name, ciemny, jasny, *, rzad=0., ziemia_='7d5c3f', kwiat=None, gesto=.5, drobno=9., bump=.05, plamy=19.):
    """A crop: fine grain, the wind in it, rows along the strip, and flowers."""
    g = bd._Graph(surface(name,jasny,.95))
    u = g.node('SeparateXYZ',g.node('Attribute',attribute_name='Łan').outputs['Vector']).outputs[0]
    fine, wide = g.noise(drobno,4.), g.noise(.55,2.)
    out = g.blend(g.math('ADD',g.math('MULTIPLY_ADD',fine,1.5,-.42),g.math('MULTIPLY_ADD',wide,.8,-.22),clamp=True),color(ciemny),color(jasny))
    height = fine
    if rzad:
        wave = g.math('MULTIPLY_ADD',g.math('SINE',g.math('MULTIPLY',u,tau/rzad)),.5,.5)
        full = g.node('MapRange',g.math('MULTIPLY_ADD',fine,.7,wave),.42,.8,0.,1.).outputs[0]
        out, height = g.blend(full,color(ziemia_),out), g.math('ADD',fine,g.math('MULTIPLY',wave,1.4))
    if kwiat:
        spots = g.node('MapRange',g.noise(plamy,2.),.66-.24*gesto,.74-.24*gesto,0.,.92).outputs[0]
        out = g.blend(spots,out,color(kwiat))
    g.set(g.bs.inputs['Base Color'],out)
    b = g.node('Bump',.6,bump)
    g.set(b.inputs['Height'],height)
    g.set(g.bs.inputs['Normal'],b.outputs[0])
    return name


grunt('Łąka','587a34','8fae52','b5b56c',.42)
grunt('Klepisko','b99a68','dcc191','a8925f',.3)
g = grunt('Piasek','c4a26c','ecd3a0','b79a66',.3,7.,.012)
u = g.node('SeparateXYZ',g.node('Attribute',attribute_name='Łan').outputs['Vector']).outputs[0]
kolej = g.node('MapRange',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('ABSOLUTE',u),.23)),.05,.13,.5,0.).outputs[0]     # two ruts, and grass between them
trawa = g.node('MapRange',g.math('ADD',g.math('ABSOLUTE',u),g.math('MULTIPLY',g.noise(5.),.12)),.07,.14,.55,0.).outputs[0]
base = g.bs.inputs['Base Color'].links[0].from_socket
g.set(g.bs.inputs['Base Color'],g.blend(trawa,g.blend(kolej,base,color('a9854f')),color('8d9a52')))
# name: material, height of the stand
UPRAWY = {
    'żyto': (uprawa('Żyto','94661a','edb63c',bump=.08,drobno=14.),.36), 'dojrzałe': (uprawa('Żyto jasne','ab7f2a','f5d060',bump=.08,drobno=14.),.36), 'owies': (uprawa('Owies','8c9c46','cfd482',bump=.07,drobno=14.),.3),
    'gryka': (uprawa('Gryka','8f9a55','c9a98c',kwiat='f6e3da',gesto=.78),.24), 'ziemniaki': (uprawa('Ziemniaki','2f5a2a','5f8c3c',rzad=.3,ziemia_='7a5638',kwiat='efe6f2',gesto=.12),.16),
    'len': (uprawa('Len','56803e','84a653',kwiat='8a9bea',gesto=.62,plamy=6.),.24), 'łubin': (uprawa('Łubin','6d8a35','9aa83e',kwiat='ffd23c',gesto=.95),.22),
    'koniczyna': (uprawa('Koniczyna','4f8038','74a04a',kwiat='df7fa6',gesto=.62,plamy=6.),.14), 'kapusta': (uprawa('Zagon','6a4a33','8f6a49',drobno=14.),.05),
    'ugór': (uprawa('Ugór','6a8a38','a9b45a',kwiat='e2472f',gesto=.42),.2),
    'ściernisko': (uprawa('Ściernisko','c9a55c','efd596',rzad=.2,ziemia_='b8935a',drobno=12.),.06), 'orka': (uprawa('Orka','5f432d','8f6a49',rzad=.26,ziemia_='4d3524',bump=.09),.07),
    'łąka': (uprawa('Koszona','7fa344','b3c866',rzad=.8,ziemia_='93b050',bump=.02),.05)}


class Uklad(city_parts):
    """Axes inside a shared mesh: u to the right along a front, v away from it, w up. One unit is k scene metres."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.pos, self.kat = into, (x,d,z), turn+getattr(into,'kat',0.)
        self.k, self.c, self.s = k, k*cos(turn), k*sin(turn)

    def add(self, vs, fs, m):
        x, d, z = self.pos
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def punkt(self, u, v, w=0.):
        """The same point in scene metres."""
        x, d, z = self.pos
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.punkt(*p) if isinstance(self.into,Uklad) else p

    def widac(self):
        """Whether the front looks towards the camera, on any of the tabs."""
        return -cos(self.kat) < .12


def belka(q, a, b, w, h, m, tip=1.):
    """A squared timber from a to b, w wide and h high."""
    a, b = Vector(a), Vector(b)
    t = (b-a).normalized()
    s = t.cross(up)
    s = s.normalized() if s.length > .05 else Vector((1,0,0))
    n = t.cross(s)
    q.add([tuple(p+s*(i*w/2*k)+n*(j*h/2*k)) for p,k in ((a,1.),(b,tip)) for j in (-1,1) for i in (-1,1)],
          ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),m)


def plyta(q, points, t, m, spod=None):
    """A slab. points run counterclockwise seen from above, t is its thickness."""
    n = len(points)
    q.add([tuple(p) for p in points],[tuple(range(n))],m)
    low = [(u,v,w-t) for u,v,w in points]
    q.add([tuple(p) for p in points]+low,[tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],spod or m)


def strony(q, w, l):
    """Frames on the four walls of a house: front, right, back and left."""
    return (Uklad(q,0,-l/2,0,0.),Uklad(q,w/2,0,0,pi/2),Uklad(q,0,l/2,0,pi),Uklad(q,-w/2,0,0,-pi/2))


def okno(f, u, z, w=.74, h=.95, okiennice=None, rama='Rama biała', szczebel=2):
    """A small window with glazing bars on a wall at v=0."""
    f.block(u,-.02,z+h/2,w+.2,.1,h+.2,rama)
    f.face([(u-w/2,-.078,z),(u+w/2,-.078,z),(u+w/2,-.078,z+h),(u-w/2,-.078,z+h)],szyba())
    f.block(u,-.09,z+h/2,.06,.03,h,rama)
    for i in range(1,szczebel):
        f.block(u,-.09,z+h*i/szczebel,w,.03,.06,rama)
    if okiennice:
        for s in (-1,1):
            f.block(u+s*(w/2+.32),-.05,z+h/2,.38,.07,h+.16,okiennice)


def najnizej(x, d, w, l, turn):
    """The lowest ground under a building."""
    c, s = cos(turn), sin(turn)
    return min(ziemia(x+u*c-v*s,d+u*s+v*c) for u in (-w/2,0,w/2) for v in (-l/2,0,l/2))


# --- Ground, water and tracks ------------------------------------------------------------------------------------------

group('10  •  Ziemia i woda')


def siatka(name, X, D, Z, keep, m, **fields):
    """A height field without the cells that keep leaves out. fields become vertex attributes."""
    n = X.shape[1]
    idx = [(i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1) for i,j in zip(*np.nonzero(keep))]
    used = np.unique(idx)
    new = dict(zip(used.tolist(),range(len(used))))
    x, d, z = (q.ravel()[used].tolist() for q in (X,D,Z))
    ob = mesh(name,[xyz(*p) for p in zip(x,d,z)],[tuple(new[k] for k in q) for q in idx],m,True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.broadcast_to(values,X.shape).astype(np.float32).ravel()[used])
    return ob


def rogi(q, how=np.maximum):
    """The highest (or lowest) corner of every cell of a grid."""
    return how(how(q[:-1,:-1],q[1:,:-1]),how(q[1:,1:],q[:-1,1:]))


zasieg = np.vectorize(lens.reach)
X, D = np.meshgrid(np.arange(-36.,36.01,.45),np.concatenate((np.arange(-66.,-14.,.55),np.arange(-14.,4.,.4),np.arange(4.,MIASTO+1.2,.55))),indexing='ij')
Z = teren(X,D)-.06*gladko((D-MIASTO)/.8)
siatka('Continuous park',X,D,Z,rogi(np.abs(X)-zasieg(D),np.minimum) < 5.,'Łąka')

PIANA = [(12.,-3.2,.75,1.), (11.2,-3.8,.8,.55)]          # white water where the stream comes in: x, d, radius, strength


def woda():
    g = bd._Graph(material('Fjord'))
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
    g.bs.inputs['Roughness'].default_value = .1
    ramp = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('27524f'),color('5f9287')
    out = g.nt.nodes['Material Output'].inputs['Surface']
    white = g.node('BsdfDiffuse',color('fdfffe')).outputs[0]
    grain = g.node('MapRange',g.noise(1.,2.6,(5.2,5.2,1.)),.2,.46,.25,1.).outputs[0]
    g.set(out,g.node('MixShader',g.math('MULTIPLY',g.node('Attribute',attribute_name='Piana').outputs['Fac'],grain),out.links[0].from_socket,white).outputs[0])
    X, D = np.meshgrid(np.arange(3.,17.6,.26),np.arange(-66.,.4,.28),indexing='ij')
    foam = np.zeros(X.shape)
    for a,b,r_,k in PIANA:
        foam = np.maximum(foam,k*np.exp(-((X-a)**2+(D-b)**2)/r_**2))
    Z = WODA+.009*np.sin(1.7*X-2.3*D+np.sin(.8*X))+.005*np.sin(3.9*X+3.1*D)
    siatka('Staw i potok',X,D,Z,rogi(od_wody(X,D),np.minimum) < .55,'Fjord',Piana=foam)


woda()


def droga(line, half, s0=0., s1=None, m='Piasek', lift=.035):
    """A sandy track. Its own coordinates carry the ruts."""
    ss, across = pasy(s0,s1 or line.length,.5), (-half-.12,-half,-.3*half,.3*half,half,half+.12)
    vs, slady = [], []
    for s in ss:
        for o in across:
            wide = o*(1+.1*sin(1.3*s+o)+.07*sin(3.1*s))
            x, d, _ = line.at(s,wide)
            vs.append(xyz(x,d,ziemia(x,d)+(lift if abs(o) <= half else -.05)))
            slady.append((o,s,0.))
    n = len(across)
    ob = mesh('Service lane',vs,[(i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j) for i in range(len(ss)-1) for j in range(n-1)],m,True)
    ob.data.attributes.new(name='Łan',type='FLOAT_VECTOR',domain='POINT').data.foreach_set('vector',np.array(slady,np.float32).ravel())


droga(TRAKT,.5)
droga(DROGA,.4,.5)
droga(POLNA,.36,.4)
droga(LEWA,.34,.5)
droga(PRZEDNIA,.34,.3,PRZEDNIA.length-.3)

# --- The strips ------------------------------------------------------------------------------------------------------------

group('11  •  Łany')
KLOSY = Batch([foliage('Kłos '+h,h) for h in ('f3cf78','d9a844','fbe3a0','c08e35','d8d98f','aab35c','fdf3ee','f0d3d6','3f6f2f','6f9a45','e8402c','d32f26','3f62cf','5b7fe0','ffd84a','c45a88','a9c0a0','efe3f3','93abf0','f4d3c8','6f9f80','a8cdaa','4f7f63','8fb98f','ee9dbd')])


class Lany:
    """The strips of one kind of ground in a single mesh."""
    def __init__(self, name):
        self.name, self.vs, self.fs, self.ids, self.at, self.slots = name, [], [], [], [], {}

    def lan(self, L, P, crop, seed):
        """One strip between two lines with the same number of points. It ends a little before the next one."""
        m, h = UPRAWY[crop]
        w = hypot(P[0][0]-L[0][0],P[0][1]-L[0][1])
        edge = min(.3,.1/max(w,.4))
        across = ((0.,-.05),(edge,h),(.36,h+.03),(.64,h+.03),(1-edge,h),(1.,-.05))
        rows = [(L[0],P[0],1)]+[(a,b,0) for a,b in zip(L,P)]+[(L[-1],P[-1],1)]
        # Turned so that the faces look up, whichever way the lines run.
        (x0,d0),(x1,d1),(x2,d2) = L[0],P[0],L[1]
        flip = (x1-x0)*(d2-d0)-(d1-d0)*(x2-x0) < 0
        k0, n, run = len(self.vs), len(across), 0.
        for i,(a,b,low) in enumerate(rows):
            if i and not low:
                run += hypot(a[0]-rows[i-1][0][0],a[1]-rows[i-1][0][1])
            for t,z in across:
                x, d = lerp(a[0],b[0],t), lerp(a[1],b[1],t)
                if t < .3 or t > .7:
                    x, d = x+.05*szum(3.1*x,2.7*d,seed), d+.05*szum(2.9*d,3.3*x,seed+2.)
                self.vs.append(xyz(x,d,ziemia(x,d)+(-.05 if low else z+.035*szum(1.7*x,1.9*d,seed))))
                self.at.append((t*hypot(b[0]-a[0],b[1]-a[1]),run,seed))
        for i in range(len(rows)-1):
            for j in range(n-1):
                q = (k0+i*n+j,k0+i*n+j+1,k0+i*n+n+j+1,k0+i*n+n+j)
                self.fs.append(q[::-1] if flip else q)
                self.ids.append(self.slots.setdefault(m,len(self.slots)))

    def draw(self):
        ob = mesh(self.name,self.vs,self.fs,list(self.slots),False,self.ids)
        ob.data.attributes.new(name='Łan',type='FLOAT_VECTOR',domain='POINT').data.foreach_set('vector',np.array(self.at,np.float32).ravel())


zboza, zagony = Lany('Crop rotation'), Lany('Contour field')
KOPKI = []


def ziarno(L, P, crop, r):
    """Ears, blossoms and leaves on top of a strip, painted into its surface later."""
    h = UPRAWY[crop][1]
    # colours, number per square metre, height, width; upright or flat
    if crop == 'kapusta':
        return glowki(L,P,r)
    klos = {'żyto': ((0,1,1,3,3),58,.2,.036,True), 'dojrzałe': ((0,2,0,1,0),58,.2,.036,True), 'owies': ((4,4,5,2),50,.17,.036,True), 'gryka': ((6,19,19,7,9),30,.05,.05,False),
            'len': ((18,18,13,9,9,8),40,.09,.06,False), 'łubin': ((14,14,14,9),30,.14,.05,True), 'koniczyna': ((15,15,24,9,8),34,.05,.05,False), 'ziemniaki': ((8,9,9,17),18,.08,.07,False),
            'ugór': ((10,10,10,11,11,12,6,14,9,9,4),44,.15,.055,False)}.get(crop)
    if not klos:
        return
    tones, dense, high, wide, stands = klos
    for (a,b),(e,f) in zip(zip(L,P),zip(L[1:],P[1:])):
        area = .5*(hypot(b[0]-a[0],b[1]-a[1])+hypot(f[0]-e[0],f[1]-e[1]))*hypot(e[0]-a[0],e[1]-a[1])
        for _ in range(int(area*dense+r.random())):
            s, t = r.uniform(.05,.95), r.random()
            x, d = (lerp(lerp(a[k],b[k],s),lerp(e[k],f[k],s),t) for k in (0,1))
            if abs(x) > lens.reach(d) or d > 12.:
                continue
            z, w = ziemia_szybko(x,d)+h, wide*r.uniform(.7,1.3)
            p, c = r.uniform(0,tau), r.choice(tones)
            if stands:
                q = xyz(x,d,z-.02)
                tip = q+xyz(.05*r.uniform(.3,1.4),.03*r.uniform(-1,1),high*r.uniform(.7,1.2))
                side = xyz(w*cos(.5*p),w*sin(.5*p),0)
                KLOSY.face([q-side*.4,q+side*.4,tip+side*.5,tip-side*.5],c)
            else:
                e1, e2 = xyz(w*cos(p),w*sin(p),.4*w), xyz(-w*sin(p),w*cos(p),0)
                q = xyz(x,d,z+r.uniform(.01,high))
                KLOSY.face([q-e1,q-e2,q+e1,q+e2],c)


def glowki(L, P, r):
    """Cabbages in rows: a rosette of outer leaves round a paler heart."""
    wide = max(hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(L,P))
    rows = max(2,round(wide/.42))
    for j in range(rows):
        t = (j+.5)/rows
        line = [(lerp(a[0],b[0],t),lerp(a[1],b[1],t)) for a,b in zip(L,P)]
        run = np.concatenate(([0.],np.cumsum([hypot(q[0]-p[0],q[1]-p[1]) for p,q in zip(line,line[1:])])))
        for s in np.arange(.2,run[-1],.4):
            x, d = (float(np.interp(s+r.uniform(-.04,.04),run,[p[k] for p in line])) for k in (0,1))
            if abs(x) > lens.reach(d) or d > 12.:
                continue
            p, k, a0 = xyz(x,d,ziemia_szybko(x,d)+.05), r.uniform(.85,1.15), r.uniform(0,tau)
            for i in range(6):
                a = a0+i*tau/6
                out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
                KLOSY.face([p,p+(out*.12-side*.085)*k+up*.05*k,p+out*.2*k+up*.1*k,p+(out*.12+side*.085)*k+up*.05*k],r.choice((20,20,22,23)))
            top = p+up*.17*k
            for i in range(5):
                a, e = a0+i*tau/5, a0+(i+1)*tau/5
                KLOSY.face([p+xyz(.1*cos(a),.1*sin(a),.04)*k,p+xyz(.1*cos(e),.1*sin(e),.04)*k,top],r.choice((21,21,23)))


def brzeg(line, crop, r):
    """Stalks along the edge of a strip, so that it does not end like a box."""
    tones = {'żyto': (3,3,1), 'dojrzałe': (1,3,0), 'owies': (5,4,3), 'gryka': (9,5,19), 'len': (8,9,18), 'łubin': (9,8,14), 'koniczyna': (9,8,15), 'ugór': (9,8,5,10)}.get(crop)
    if not tones:
        return
    h = UPRAWY[crop][1]
    for (a,b),(c,e) in zip(line,line[1:]):
        for _ in range(max(1,round(hypot(c-a,e-b)/.075))):
            t = r.random()
            x, d, n = lerp(a,c,t)+r.uniform(-.05,.05), lerp(b,e,t)+r.uniform(-.05,.05), r.uniform(0,pi)
            if abs(x) > lens.reach(d) or d > 12.:
                continue
            q, w = xyz(x,d,ziemia_szybko(x,d)-.03), xyz(.026*cos(n),.026*sin(n),0)
            tip = q+up*(h+.05)*r.uniform(.65,1.15)+xyz(r.uniform(-.05,.09),r.uniform(-.05,.05),0)
            KLOSY.face([q-w,q+w,tip+w*.8,tip-w*.8],r.choice(tones))


siatka_z = {}


def ziemia_szybko(x, d):
    """The ground from a coarse table, for the many thousand ears."""
    i, j = round(x*2), round(d*2)
    if (i,j) not in siatka_z:
        siatka_z[i,j] = ziemia(i/2,j/2)
    return siatka_z[i,j]


def kwiaty(points, n, tones, r, spread=.35, h=.1, size=.05):
    """Poppies and cornflowers in a loose drift along points."""
    for _ in range(n):
        i = r.randrange(len(points)-1)
        t = r.random()
        x, d = (lerp(points[i][k],points[i+1][k],t)+r.gauss(0,spread) for k in (0,1))
        if abs(x) > lens.reach(d) or d > 12. or float(od_wody(x,d)) < .25:
            continue
        a, w = r.uniform(0,tau), size*r.uniform(.7,1.25)
        e1, e2, q = xyz(w*cos(a),w*sin(a),.5*w), xyz(-w*sin(a),w*cos(a),.2*w), xyz(x,d,ziemia_szybko(x,d)+h*r.uniform(.5,1.3))
        KLOSY.face([q-e1,q-e2,q+e1,q+e2],r.choice(tones))


MAK, CHABER = (10,10,11), (12,13)


def przytnij(points, a, b):
    """The part of a line between two shares of its length, with as many points."""
    n = len(points)
    at = np.linspace(a*(n-1),b*(n-1),n)
    return [tuple(float(np.interp(i,range(n),[p[k] for p in points])) for k in (0,1)) for i in at]


def parcela(A, B, crops, seed, miedza=.2, luz=(.045,.045)):
    """A field cut into strips between the lines A and B. crops lists (crop, share of the width)."""
    r, total, at = Random(seed), sum(w for _,w in crops), 0.
    wide = max(hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(A,B))
    gap = miedza/wide/2
    for crop,w in crops:
        s, t = at/total+gap, (at+w)/total-gap
        at += w
        L, P = ([(lerp(a[0],b[0],k),lerp(a[1],b[1],k)) for a,b in zip(A,B)] for k in (s,t))
        ends = (r.uniform(0.,luz[0]),1.-r.uniform(0.,luz[1]))                   # no two strips end on one line
        L, P = (przytnij(q,*ends) for q in (L,P))
        (zagony if crop in ('orka','ściernisko','łąka') else zboza).lan(L,P,crop,r.random())
        ziarno(L,P,crop,r)
        for line in (L,P,[L[0],P[0]],[L[-1],P[-1]]):
            brzeg(line,crop,r)
        length = sum(hypot(q[0]-p[0],q[1]-p[1]) for p,q in zip(L,L[1:]))
        if crop in ('żyto','dojrzałe','owies'):
            kwiaty(L,int(length*7),MAK*2+CHABER,r,.16,UPRAWY[crop][1]+.03)
            kwiaty([(lerp(a[0],b[0],.5),lerp(a[1],b[1],.5)) for a,b in zip(L,P)],int(length*4),MAK+CHABER,r,.3,UPRAWY[crop][1]+.05)
        if crop == 'ściernisko':
            for i in range(1,len(L)-1):
                KOPKI.append((lerp(L[i][0],P[i][0],.5+.18*(-1)**i),lerp(L[i][1],P[i][1],.5)))


def wzdluz(line, s0, s1, n, o):
    return [line.at(lerp(s0,s1,i/n),o)[:2] for i in range(n+1)]


def odcinek(a, b, n):
    return [(lerp(a[0],b[0],i/n),lerp(a[1],b[1],i/n)) for i in range(n+1)]


t, p = TRAKT.przy, lambda d: float(POTOK.s[int(np.argmax(POTOK.d <= d))])
# Between the track and the brook the strips follow both.
parcela(wzdluz(TRAKT,t(-58.),t(-37.),26,.95),wzdluz(POTOK,p(-58.),p(-37.),26,1.5),
        (('dojrzałe',1.5),('ziemniaki',1.3),('len',1.),('gryka',1.4),('ugór',1.1),('koniczyna',1.),('żyto',1.4),('łubin',1.)),11)
parcela(wzdluz(TRAKT,t(-36.),t(-14.6),28,.95),wzdluz(POTOK,p(-36.),p(-13.),28,1.5),
        (('żyto',1.4),('gryka',1.1),('ziemniaki',1.3),('łubin',.9),('len',.9),('ugór',.9),('dojrzałe',1.3)),12)
# On both sides they run in from the edges of the picture and point to the mill.
lewo = lambda d, o=-.95: TRAKT.at(t(d),o)[:2]
prawo = lambda d, o=-1.5: POTOK.at(p(d),o)[:2]
def za(a, x1, slope, bow):
    """From the edge of the picture at x1 to a point a, in a slight bow."""
    return [(lerp(x1,a[0],u),a[1]-slope*(1-u)+bow*sin(pi*u)) for u in pasy(0.,1.,1/30)]
for i,(d0,d1,crops) in enumerate((
        (-58.,-49.6,(('żyto',1.4),('len',1.),('ziemniaki',1.2),('dojrzałe',1.4))),
        (-49.,-39.4,(('gryka',1.4),('ugór',1.),('żyto',1.6),('łubin',1.))),
        (-38.8,-29.6,(('ziemniaki',1.3),('dojrzałe',1.5),('len',1.1),('koniczyna',1.))),
        (-29.,-20.6,(('gryka',1.2),('kapusta',1.3),('ściernisko',1.8),('ugór',.9),('żyto',1.4))))):
    parcela(za(lewo(d0),-27.,17.,1.6),za(lewo(d1),-27.,17.,1.6),crops,20+i,luz=(0.,.05))
for i,(d0,d1,crops) in enumerate((
        (-58.,-46.6,(('dojrzałe',1.4),('gryka',1.2),('ziemniaki',1.3),('łubin',1.),('żyto',1.4))),
        (-46.,-35.6,(('ugór',1.),('owies',1.3),('len',1.1),('dojrzałe',1.5))),
        (-35.,-24.6,(('ziemniaki',1.3),('żyto',1.5),('gryka',1.3),('ściernisko',1.8))),
        (-24.,-16.4,(('łubin',1.),('ugór',.9),('dojrzałe',1.4))))):
    parcela(za(prawo(d0),27.,15.,1.4),za(prawo(d1),27.,15.,1.4),crops,30+i,luz=(0.,.05))
# A few more between the farmsteads and the town.
def dalej(a, b, c, e, crops, seed):
    parcela(odcinek(a,b,14),odcinek(c,e,14),crops,seed)
dalej((-4.6,19.),(-3.,32.),(-.8,17.6),(-.2,32.),(('dojrzałe',1.),('gryka',1.),('ziemniaki',1.),('łubin',.8)),41)
dalej((2.,18.4),(2.4,31.4),(6.8,18.8),(8.4,31.6),(('len',1.),('żyto',1.2),('koniczyna',1.),('dojrzałe',1.2)),42)
dalej((-27.,13.4),(-11.6,12.6),(-27.,20.),(-12.8,19.4),(('dojrzałe',1.1),('ziemniaki',1.),('koniczyna',1.),('żyto',1.2)),43)
dalej((13.4,17.4),(29.,15.8),(13.6,23.6),(29.,22.6),(('łubin',1.),('dojrzałe',1.2),('koniczyna',1.),('gryka',1.1)),44)
dalej((-19.,21.8),(-12.4,22.6),(-18.6,30.),(-11.8,31.),(('łubin',1.),('żyto',1.2),('len',1.),('dojrzałe',1.1),('ziemniaki',1.)),45)
dalej((17.4,24.4),(27.6,23.6),(17.,32.),(27.6,31.),(('dojrzałe',1.2),('ziemniaki',1.),('łubin',1.),('ugór',1.),('żyto',1.2)),46)
zboza.draw()
zagony.draw()
for _ in range(150):                                        # flowers in the grass, in loose patches
    x, d = los.uniform(-24.,24.), los.uniform(-23.,11.)
    if abs(x) < lens.reach(d) and all(abs(float(line.obok(x,d)[1])) > .9 for line,_ in SCIEZKI):
        kwiaty([(x-.5,d),(x+.5,d+.3)],los.randrange(9,22),los.choice(((6,6,14),(14,14,6),(15,6),(10,6,12),(6,))),los,.42,.07,.036)
KLOSY.flush('Ground cover • kłosy')

# --- Post mills --------------------------------------------------------------------------------------------------------------

group('12  •  Wiatraki')


def smigi(q, kat, v, w, R=7.4, pochyl=.09, krok=.44, boarded=False):
    """Four lattice sails. Their plane leans back a little, as the windshaft rises towards the front."""
    def na(r_, s, thickness=0.):
        u, z = r_*cos(a)-s*sin(a), r_*sin(a)+s*cos(a)
        return u, v+pochyl*z+thickness, w+z
    for i in range(4):
        a = kat+i*pi/2
        belka(q,na(-.3,0),na(R,0),.27,.2,'Śmiga',.6)
        n = round((R-1.75)/krok)
        for j in range(n+1):
            r_ = 1.65+j*(R-.12-1.65)/n
            belka(q,na(r_,-.34),na(r_,1.46),.085,.06,'Śmigi')
        for s in (-.34,.5,.98,1.46):
            belka(q,na(1.6,s),na(R-.08,s),.085,.07,'Śmigi')
        if boarded:
            # Shutters on the working mill only. The outer three bays
            # are open, so sky and roof show through the lattice tips.
            for j in range(n-3):
                r = 1.65+j*(R-.12-1.65)/n
                edge = 1.42 if j < n-6 else .94
                for k in range(2):
                    foot = r+(k+.05)*(R-.12-1.65)/(2*n)
                    head = foot+.45*(R-.12-1.65)/n
                    q.face([na(foot,.1,.053),na(head,.1,.053),
                            na(head,edge,.095),na(foot,edge,.095)],
                           'Zapierzenie jasne' if (j+k)%3 else 'Zapierzenie')
            for station in (.74,1.52,4.36):
                belka(q,na(station-.06,0),na(station+.06,0),.31-station*.013,.23,'Żelazo')
    belka(q,(0,v+1.7,w-.12),(0,v-.42,w+.07),.62,.62,'Śmiga')
    belka(q,(0,v-.4,w+.07),(0,v-.52,w+.08),.44,.44,'Żelazo')
    if boarded:
        q.tube((0,v-.54,w+.08),(0,v-.64,w+.08),.17,'Drewno jasne',n=10)


def dach_naczolkowy(q, w, l, ze, zr, zh, hip, m, sciana, zw, *, over=.42, front=.4, t=.18):
    """A gabled roof along v with a small hip at each end, and the gables below it."""
    W, V = w/2+over, l/2+front
    uh = W*(zr-zh)/(zr-ze)
    for s in (-1,1):
        rows = [(s*W,-V,ze),(s*W,V,ze),(s*uh,V,zh),(0,V-hip,zr),(0,-V+hip,zr),(s*uh,-V,zh)]
        plyta(q,rows if s > 0 else rows[::-1],t,m,'Belki')
    plyta(q,[(-uh,-V,zh),(uh,-V,zh),(0,-V+hip,zr)],t,m,'Belki')
    plyta(q,[(uh,V,zh),(-uh,V,zh),(0,V-hip,zr)],t,m,'Belki')
    zs, us = ze+(zr-ze)*over/W-t, uh*.97
    for f in (Uklad(q,0,-l/2,0,0.),Uklad(q,0,l/2,0,pi)):
        f.face([(-w/2,0,zw),(w/2,0,zw),(w/2,0,zs),(us,0,zh-t),(-us,0,zh-t),(-w/2,0,zs)],sciana)


def wiatrak(x, d, turn, k, kat, sciana, dach='Gont', *, bogato=False):
    """A post mill: a boarded box of three floors that turns on its trestle. The sails look at the front."""
    z = ziemia(x,d)
    b = city_parts()
    q = Uklad(b,x,d,z,turn,k)
    plots.reserve(x,d,9.*k,9.*k,turn,fixed=True)
    # The trestle has a bearing of its own, for it stays while the mill turns.
    g = Uklad(b,x,d,z,turn+.5,k)
    for i in range(4):
        a = i*pi/2
        lathe(g,2.75*cos(a),2.75*sin(a),[(-.5,.62),(.42,.55),(.5,.42)],'Kamień polny',8,.3*i)
        belka(g,(2.5*cos(a),2.5*sin(a),.95),(.3*cos(a),.3*sin(a),2.75),.24,.24,'Belki')
        belka(g,(1.5*cos(a),1.5*sin(a),.95),(.3*cos(a),.3*sin(a),2.05),.2,.2,'Belki')
    belka(g,(-3.1,0,.68),(3.1,0,.68),.36,.36,'Belki')
    belka(g,(0,-3.1,.86),(0,3.1,.86),.36,.34,'Belki')
    g.vertical(0,0,.7,3.2,.4,'Belki',.36,8)
    w, l, z0, z1 = 5.7,6.3,2.35,9.5
    q.block(0,0,z0-.12,w*.72,l*.9,.3,'Belki')
    frieze(q,0,0,[(z0,w-.12,l-.12),(z1,w+.08,l+.08)],sciana)
    for s in (-1,1):
        for h in (-1,1):
            belka(q,(s*(w/2-.05),h*(l/2-.05),z0-.05),(s*(w/2+.02),h*(l/2+.02),z1+.1),.24,.24,'Belki')
    for h in (z0+.08,4.72,7.12):                            # one line at each floor
        q.block(0,0,h,w+.16,l+.16,.16,'Belki')
    dach_naczolkowy(q,w+.08,l+.08,9.25,12.9,11.7,.95,dach,sciana,z1-.1)
    przod, prawa, tyl, lewa = strony(q,w+.04,l+.04)
    for f in (prawa,lewa):
        if f.widac():
            for u,h in ((-1.5,3.3),(1.2,5.6),(-1.1,7.9)):
                if bogato:
                    okno(f,u,h,.72,.86,okiennice='Drzwi',rama='Drewno jasne')
                    f.block(u,-.114,h-.126,1.38,.25,.099,'Belki')
                    f.block(u,-.112,h+1.,1.34,.22,.094,'Belki')
                else:
                    okno(f,u,h,.6,.72,rama='Drewno szare')
    if przod.widac():
        okno(przod,-1.6,3.4,.6,.7,rama='Drewno szare')
        okno(przod,1.5,5.7,.55,.65,rama='Drewno szare')
        przod.block(0,-.06,8.8,1.5,.14,1.7,'Belki')
    smigi(q,kat,-l/2-1.15,8.75,boarded=bogato)
    # The back: a landing with its roof, the stair, the tail beam and the hoist above.
    v0 = l/2
    q.block(1.1,v0+.65,z0+.1,2.6,1.4,.16,'Drewno')
    tyl.block(-1.1,-.04,z0+1.25,1.15,.12,2.05,'Drzwi')
    for u in (-.15,2.35):
        belka(q,(u,v0+1.25,z0),(u,v0+1.25,z0+2.5),.13,.13,'Drewno')
        belka(q,(u,v0+.05,z0+1.05),(u,v0+1.25,z0+1.05),.1,.1,'Drewno')
    plyta(q,[(-.4,v0+1.6,z0+2.45),(-.4,v0,z0+3.15),(2.6,v0,z0+3.15),(2.6,v0+1.6,z0+2.45)][::-1],.1,dach,'Belki')
    n = 9
    foot = max(0.,(ziemia(*q.punkt(1.1,v0+5.6)[:2])-z)/k)
    for i in range(n):
        s = (i+.5)/n
        q.block(1.1,v0+1.35+4.2*s,lerp(z0+.02,foot+.12,s),1.15,.36,.09,'Drewno jasne')
    for u in (.5,1.7):
        belka(q,(u,v0+1.3,z0-.04),(u,v0+5.7,foot),.1,.28,'Drewno')
        belka(q,(u,v0+1.3,z0+1.02),(u,v0+5.7,foot+1.05),.08,.08,'Drewno')
        for s in (.33,.66,1.):
            belka(q,(u,v0+1.3+4.4*s,lerp(z0,foot,s)),(u,v0+1.3+4.4*s,lerp(z0,foot,s)+1.04),.07,.07,'Drewno')
    ground = (ziemia(*q.punkt(-1.1,v0+7.4)[:2])-z)/k
    belka(q,(-1.1,v0-1.6,z0-.2),(-1.1,v0+8.2,ground+1.35),.32,.34,'Belki',.7)
    for s in (-1,1):
        belka(q,(-1.1+.9*s,v0+7.4,ground-.2),(-1.1,v0+7.1,ground+1.7),.17,.17,'Belki')
    belka(q,(0,v0-.3,11.2),(0,v0+1.5,11.3),.18,.2,'Belki')
    belka(q,(0,v0+1.3,11.2),(0,v0+1.3,9.6),.05,.05,'Żelazo')
    tyl.block(0,-.04,8.3,1.1,.1,1.5,'Drzwi')
    b.draw('Wiatrak',0,0,0)
    return q


DUZY = wiatrak(*KOPIEC,radians(-33.),M,radians(28.),'Deski młyna','Gont młyna',bogato=True)
for x,d,turn,k,kat,sciana,dach,_ in KOZLAKI:
    wiatrak(x,d,radians(turn),k,radians(kat),sciana,dach)

# --- Thatch ---------------------------------------------------------------------------------------------------------------------

group('13  •  Zagrody')


class Strzechy:
    """The thatch of every roof in one mesh. Each point knows its place along the eaves, down the slope, and the age of the straw."""
    def __init__(self):
        self.vs, self.fs, self.at = [], [], []

    def polac(self, q, punkt, nu, nt, wiek):
        k0 = len(self.vs)
        for j in range(nt+1):
            for i in range(nu+1):
                p, a, b = punkt(i/nu,j)
                self.vs.append(xyz(*q.punkt(*p)))
                self.at.append((a,b,wiek))
        n = nu+1
        self.fs.extend((k0+j*n+i,k0+j*n+i+1,k0+j*n+n+i+1,k0+j*n+n+i) for j in range(nt) for i in range(nu))

    def draw(self):
        ob = mesh('Strzechy',self.vs,self.fs,'Strzecha',True)
        ob.data.attributes.new(name='Słoma',type='FLOAT_VECTOR',domain='POINT').data.foreach_set('vector',np.array(self.at,np.float32).ravel())


strzechy = Strzechy()


def dach_strzecha(q, w, l, ze, zr, inset, wiek, over=.75, nt=6):
    """A hipped roof of straw. The hips are laid in steps, crossed sticks hold down the ridge."""
    W, L, r_, g_, seed = w/2+over, l/2+over, w/2-inset, .22, los.uniform(0,9.)
    rise = zr-ze
    def wysoko(u, v, t):
        return ze+rise*(t+.2*t*(1-t))+.09*szum(.8*u,.8*v,seed)
    for (a,b),(e,f),along in ((((-W,-L),(W,-L)),((-r_,-g_),(r_,-g_)),0),(((W,-L),(W,L)),((r_,-g_),(r_,g_)),1),
                              (((W,L),(-W,L)),((r_,g_),(-r_,g_)),0),(((-W,L),(-W,-L)),((-r_,g_),(-r_,-g_)),1)):
        slope = hypot(rise,L-g_ if not along else W-r_)
        def punkt(s, j):
            t = max(0,j-1)/(nt-1)
            u, v = (lerp(lerp(a[k],b[k],s),lerp(e[k],f[k],s),t) for k in (0,1))
            z = wysoko(u,v,t)
            if j == 0:                                      # the thick edge of the straw
                u, v, z = u*(1-.1/W), v*(1-.1/L), z-.34
            return (u,v,z), (v if along else u)+seed, slope*t-(.3 if j == 0 else 0.)
        strzechy.polac(q,punkt,5 if along else max(6,round(w*.9)),nt,wiek)
    ring = [(-W+.1,-L+.1),(W-.1,-L+.1),(W-.1,L-.1),(-W+.1,L-.1)]
    inner = [(-w/2+.1,-l/2+.1),(w/2-.1,-l/2+.1),(w/2-.1,l/2-.1),(-w/2+.1,l/2-.1)]
    q.add([(*p,ze-.33) for p in ring]+[(*p,ze-.2) for p in inner],[(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)],'Słoma ciemna')
    n = 8
    for a in (-1,1):
        for b in (-1,1):
            for i in range(n):
                t0, t1 = i/n, min(1.,(i+1.35)/n)
                p, e = ((lerp(a*W,a*r_,t),lerp(b*L,b*g_,t)) for t in (t0,t1))
                q.tube((*p,wysoko(*p,t0)-.02),(*e,wysoko(*e,t1)-.08),.21,'Słoma ciemna' if wiek > .5 else 'Słoma',.1,5)
    frieze(q,0,0,[(zr-.12,2*r_+.7,1.),(zr+.12,2*r_+.56,.6),(zr+.24,2*r_+.4,.16)],'Słoma ciemna')
    n = max(3,round(2*r_/.75))
    for i in range(n+1):
        u = lerp(-r_,r_,i/n)
        for s in (-1,1):
            belka(q,(u+.04*s,s*.62,zr-.36),(u+.04*s,-s*.3,zr+.5),.07,.07,'Drewno szare')


def narozniki(q, w, l, h, m, z0=.35):
    """Log ends at the corners."""
    for a in (-1,1):
        for b in (-1,1):
            if a*b > 0 or b < 0:
                for i in range(int(h/.5)):
                    q.block(a*w/2,b*(l/2+.1),z0+.14+.5*i,.24,.26,.22,m)
                    q.block(a*(w/2+.1),b*l/2,z0+.39+.5*i,.26,.24,.22,m)


def chalupa(x, d, turn, w=12., l=6., *, sciana='Bale białe', rog='Rama biała', okiennice=None, wiek=.4, k=K, okna=(-4.4,-2.3,2.2,4.4), drzwi=0., komin=.9, h=2.55, rise=4.1):
    """A thatched cottage. The door stands in the middle of the long front."""
    z = najnizej(x,d,w*k,l*k,turn)
    b = city_parts()
    q = Uklad(b,x,d,z,turn,k)
    plots.reserve(x,d,(w+1.8)*k,(l+1.8)*k,turn,fixed=True)
    q.block(0,0,.02,w+.3,l+.3,.9,'Kamień polny')
    q.block(0,0,.4+h/2,w,l,h,sciana)
    narozniki(q,w,l,h,rog,.4)
    for i,f in enumerate(strony(q,w,l)):
        if not f.widac():
            continue
        if i%2 == 0:
            for u in okna:
                okno(f,u if i == 0 else -u,1.05,okiennice=okiennice)
            f.block(drzwi,-.04,.4+1.02,1.35,.12,2.16,rog)
            f.block(drzwi,-.1,.4+.98,1.05,.08,1.96,'Drzwi')
            f.block(drzwi,-.5,.18,1.5,.9,.36,'Kamień polny')
            f.block(okna[0]+1.,-.45,.62,2.6,.36,.1,'Drewno')
            for u in (okna[0]-.1,okna[0]+2.1):
                f.block(u,-.45,.3,.12,.3,.6,'Drewno')
        else:
            okno(f,-1.3,1.05,okiennice=okiennice)
            okno(f,1.3,1.05,okiennice=okiennice)
    dach_strzecha(q,w,l,.4+h-.12,.4+h+rise,2.9,wiek)
    if komin is not None:
        top = .4+h+rise
        q.block(komin,.15,top+.25,.78,.78,1.7,'Tynk biały')
        q.block(komin,.15,top+1.12,.94,.94,.14,'Tynk cokół')
    b.draw('Chałupa',0,0,0)
    return q


def bocianie_gniazdo(q, u, v, w):
    """A nest of sticks with a pair of storks."""
    for i in range(6):                                      # an old cart wheel carries it
        a = i*pi/6
        belka(q,(u-.95*cos(a),v-.95*sin(a),w-.02),(u+.95*cos(a),v+.95*sin(a),w-.02),.07,.07,'Belki')
    lathe(q,u,v,[(w,.7),(w+.18,.98),(w+.42,1.02),(w+.44,.8),(w+.34,.3)],'Drewno',12,.2,caps=False)
    for i in range(46):                                     # twigs that stick out all round
        a, h = i*2.4, w+.06+.36*(i%5)/4
        e = a+(-1)**i*(.7+.2*sin(3.*i))
        belka(q,(u+.86*cos(a),v+.86*sin(a),h),(u+1.2*cos(e),v+1.2*sin(e),h+.1*sin(7.*i)),.045,.045,('Drewno szare','Drewno','Belki')[i%3])
    bocian(q,u-.25,v,w+.45,.4,1.25)
    bocian(q,u+.4,v+.2,w+.4,2.6,1.15)


def bocian(q, u, v, w, turn, k=1.):
    """A white stork, a metre tall."""
    p = Uklad(q,u,v,w,turn,k)
    for s in (-.06,.06):
        belka(p,(0,s,0),(0,s,.5),.035,.035,'Dziób')
    p.tube((-.3,0,.58),(.16,0,.68),.12,'Biel',.13,6)
    p.tube((.12,0,.68),(.3,0,.98),.1,'Biel',.05,6)
    p.tube((.3,0,.96),(.36,0,1.04),.06,'Biel',.05,6)
    p.tube((.38,0,1.02),(.66,0,.92),.03,'Dziób',.008,4)
    for s in (-1,1):
        belka(p,(-.1,s*.11,.62),(-.52,s*.05,.56),.05,.16,'Czerń',.5)


def stodola(x, d, turn, w=15., l=8., *, wiek=.6, k=K, h=3.1, rise=5.2, bocian_=0, sciana='Deski stodoły'):
    """A boarded barn with a threshing floor behind its tall doors."""
    z = najnizej(x,d,w*k,l*k,turn)
    b = city_parts()
    q = Uklad(b,x,d,z,turn,k)
    plots.reserve(x,d,(w+1.8)*k,(l+1.8)*k,turn,fixed=True)
    q.block(0,0,-.05,w+.2,l+.2,.8,'Kamień polny')
    q.block(0,0,.3+h/2,w,l,h,sciana)
    for f in strony(q,w,l):
        if f.widac():
            half = (w if f.kat-q.kat in (0.,pi) else l)/2
            for u in pasy(-half,half,2.5):
                f.block(u,-.03,.3+h/2,.2,.12,h,'Belki')
    for f in strony(q,w,l)[::2]:
        if f.widac():
            for s in (-1,1):
                f.block(s*.83,-.06,.3+1.4,1.6,.1,2.75,'Drewno')
                belka(f,(s*.1,-.13,.45),(s*1.55,-.13,2.95),.05,.16,'Belki')
            f.block(0,-.06,3.15,3.6,.14,.22,'Belki')
    dach_strzecha(q,w,l,.3+h-.1,.3+h+rise,3.6,wiek,nt=7)
    if bocian_:
        bocianie_gniazdo(q,bocian_*(w/2-3.9),0,.3+h+rise+.2)
    b.draw('Stodoła',0,0,0)
    return q


# --- the farmsteads
GOSPODA = chalupa(-7.9,-3.,.13,okiennice='Okiennice niebieskie',wiek=.3)
stodola(-13.,2.2,-.5,14.,7.4,wiek=.62,bocian_=1)
chalupa(-18.4,-2.6,.42,11.,5.8,sciana='Bale niebieskie',okiennice='Okiennice czerwone',wiek=.5)
chalupa(-5.2,11.6,-.3,10.5,5.6,sciana='Bale ciemne',rog='Belki',wiek=.6,k=.33,okiennice='Okiennice zielone')
chalupa(-20.6,6.4,-.3,11.,5.8,sciana='Bale smolone',rog='Belki',wiek=.7,k=.4)
chalupa(17.6,12.8,.3,11.5,5.8,sciana='Bale białe',wiek=.45,k=.36,okiennice='Okiennice zielone')
stodola(23.6,13.6,-.35,13.,7.,k=.36,wiek=.7)
chalupa(-17.,-19.4,.5,12.,6.,sciana='Bale ciemne',rog='Belki',wiek=.5,okiennice='Okiennice niebieskie')
stodola(-22.6,-15.4,-.7,13.,7.2,wiek=.75)
chalupa(20.6,-13.2,-.42,11.5,6.,sciana='Bale białe',okiennice='Okiennice zielone',wiek=.35)
strzechy.draw()

# --- The manor, the watermill and the lookout tower ------------------------------------------------------------------------

group('14  •  Dwór i młyn wodny')


def dach_dwuspadowy(q, w, l, ze, zr, m, sciana, zw, *, over=.5, front=.5, t=.16):
    """A plain gabled roof along v."""
    W, V = w/2+over, l/2+front
    for s in (-1,1):
        rows = [(s*W,-V,ze),(s*W,V,ze),(0,V,zr),(0,-V,zr)]
        plyta(q,rows if s > 0 else rows[::-1],t,m,'Belki')
    zs = ze+(zr-ze)*over/W-t
    for f in (Uklad(q,0,-l/2,0,0.),Uklad(q,0,l/2,0,pi)):
        f.face([(-w/2,0,zw),(w/2,0,zw),(w/2,0,zs),(0,0,zr-t),(-w/2,0,zs)],sciana)


def dwor(x, d, turn, k):
    """The manor: a white house under a broken roof of shingles, with a porch on four columns."""
    w, l, h = 19.,9.6,3.9
    z = najnizej(x,d,w*k,l*k,turn)
    b = city_parts()
    q = Uklad(b,x,d,z,turn,k)
    plots.reserve(x,d,(w+2.)*k,(l+2.)*k,turn,fixed=True)
    plots.reserve(*q.punkt(0,-l/2-3.4)[:2],9.*k,6.6*k,turn,fixed=True)
    q.block(0,0,-.1,w+.3,l+.3,1.3,'Tynk cokół')
    q.block(0,0,.5+h/2,w,l,h,'Tynk biały')
    for i,f in enumerate(strony(q,w,l)):
        if not f.widac():
            continue
        half = (w if i%2 == 0 else l)/2
        for s in (-1,1):
            f.block(s*(half-.4),-.05,.5+h/2,.8,.12,h,'Rama biała')
        for u in ((-7.5,-5.2,5.2,7.5) if i%2 == 0 else (-2.8,0.,2.8)):
            okno(f,u,1.35,1.05,1.9,okiennice='Okiennice zielone',szczebel=3)
            f.block(u,-.1,3.5,1.5,.2,.16,'Rama biała')
    frieze(q,0,0,[(4.25,w+.2,l+.2),(4.5,w+.8,l+.8),(4.66,w+.8,l+.8)],'Rama biała')
    frieze(q,0,0,[(4.62,w+1.5,l+1.5),(5.1,w+.8,l+.8),(7.1,w-2.4,l-2.4)],'Gont dworu')
    q.block(0,0,7.3,w-2.9,l-2.9,.9,'Tynk biały')
    frieze(q,0,0,[(7.62,w-1.9,l-1.9),(7.9,w-2.4,l-2.4),(10.4,w-9.4,.16)],'Gont dworu')
    for u in (-3.1,3.1):
        q.block(u,.3,10.3,1.,.9,2.2,'Tynk biały')
        q.block(u,.3,11.45,1.25,1.15,.18,'Tynk cokół')
    v = -l/2
    q.block(0,v-1.6,.2,7.,3.4,.68,'Tynk cokół')
    for i in range(3):
        q.block(0,v-3.5-.36*i,.36-.16*i-.2,5.2,.4,.4,'Kamień polny')
    for u in (-2.9,-1.05,1.05,2.9):
        lathe(q,u,v-2.8,[(.54,.46),(.78,.46),(.8,.34),(2.6,.33),(4.2,.26),(4.24,.4),(4.44,.42)],'Biel',10)
    q.block(0,v-1.6,4.7,7.1,3.5,.52,'Biel')
    polygon(q,[(-3.4,4.95),(3.4,4.95),(0,7.)],v-3.2,.3,'Tynk biały')
    for s in (-1,1):
        rows = [(s*4.,v-3.6,4.9),(s*4.,v+2.8,4.9),(0,v+2.8,7.35),(0,v-3.6,7.35)]
        plyta(q,rows if s > 0 else rows[::-1],.2,'Gont dworu','Biel')
    f = Uklad(q,0,v-3.21,0,0.)
    f.face([(.52*cos(a),-.02,5.75+.52*sin(a)) for a in [i*tau/12 for i in range(12)]],'Okiennice niebieskie')
    f = Uklad(q,0,v,0,0.)
    f.block(0,-.04,1.95,2.,.12,2.9,'Rama biała')
    f.block(0,-.1,1.7,1.5,.1,2.3,'Drzwi')
    f.face([(-.7,-.16,2.95),(.7,-.16,2.95),(.5,-.16,3.35),(0,-.16,3.5),(-.5,-.16,3.35)],'Szyba 2')
    for u in (-2.1,2.1):
        okno(f,u,1.35,.95,1.9,szczebel=3)
    b.draw('Dwór',0,0,0)
    return q


city_bond(surface('Gont dworu','7d6a5c',.84,texture=('4d4038',(4.,4.4,2.4),.016)),course=.075)
DWOR = dwor(5.7,13.2,-.12,.31)


def kolo(q, u, v, w, R, width):
    """The wheel of the watermill, at rest."""
    n = 20
    ring = [(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]
    for y in (v-width/2,v+width/2):
        for (a,b_),(c,e) in zip(ring,ring[1:]+ring[:1]):
            belka(q,(u+R*a,y,w+R*b_),(u+R*c,y,w+R*e),.12,.26,'Belki')
        for i in range(4):
            a = i*pi/4+.2
            belka(q,(u-R*cos(a),y,w-R*sin(a)),(u+R*cos(a),y,w+R*sin(a)),.12,.16,'Drewno')
    for i in range(n):
        a, e = i*tau/n, i*tau/n+.17
        p, s = (u+.8*R*cos(a),w+.8*R*sin(a)), (u+1.08*R*cos(e),w+1.08*R*sin(e))
        q.face([(p[0],v-width/2,p[1]),(s[0],v-width/2,s[1]),(s[0],v+width/2,s[1]),(p[0],v+width/2,p[1])],'Drewno')
        q.face([(p[0],v+width/2,p[1]),(s[0],v+width/2,s[1]),(s[0],v-width/2,s[1]),(p[0],v-width/2,p[1])],'Drewno')
    q.tube((u,v-width/2-.3,w),(u,v+width/2+1.2,w),.24,'Śmiga',n=8)


def tasma(name, rows, m, **fields):
    """A sheet through rows of points of equal length. fields hold one value for each point."""
    n = len(rows[0])
    ob = mesh(name,[xyz(*p) for row in rows for p in row],[(i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j) for i in range(len(rows)-1) for j in range(n-1)],m,True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.asarray(values,np.float32).ravel())
    return ob


def mlyn_wodny():
    """The watermill: two boarded storeys under shingles. The stream comes down from the right, and a trough takes a part of it to the wheel."""
    x, d, turn = MLYN
    w, l, h, k = 10.6,7.8,5.5,K
    b = city_parts()
    q = Uklad(b,x,d,0.,turn,k)
    plots.reserve(x,d,(w+1.)*k,(l+1.)*k,turn,fixed=True)
    q.block(0,0,-.5,w+.3,l+.3,1.9,'Kamień polny')
    q.block(0,0,.4+1.35,w,l,2.7,'Bale ciemne')
    narozniki(q,w,l,2.6,'Belki',.4)
    q.block(0,0,3.1+h/2-1.35,w+.16,l+.16,h-2.7,'Szalówka')
    q.block(0,0,3.12,w+.34,l+.34,.2,'Belki')
    r_ = Uklad(q,0,0,0,pi/2)
    dach_dwuspadowy(r_,l+.16,w+.16,.4+h-.35,.4+h+4.3,'Gont','Szalówka',.4+h-.1,over=.65,front=.55)
    for i,f in enumerate(strony(q,w+.16,l+.16)):
        if not f.widac():
            continue
        if i%2 == 0:
            for u in (-3.9,-1.3,1.3,3.9):
                okno(f,u,3.85,.8,1.05)
            for u in (.6,2.2):
                okno(f,u,1.4,.8,1.05)
            f.block(4.,.02,1.5,1.3,.12,2.1,'Drzwi')
        else:
            for u in (-2.1,2.1):
                okno(f,u,3.85,.8,1.05)
                okno(f,u,1.4,.8,1.05)
            okno(f,0,6.7,.8,1.05)
    e = Uklad(q,1.6,-l/2+.9,0,0.)                        # the hoist
    e.block(0,.6,7.5,1.7,2.4,1.7,'Szalówka')
    dach_dwuspadowy(Uklad(e,0,.7,0,0.),1.7,2.5,8.2,9.2,'Gont','Szalówka',8.35,over=.3,front=.4,t=.1)
    e.block(0,-.62,7.6,.95,.08,1.2,'Drzwi')
    belka(e,(0,.2,8.75),(0,-1.5,8.75),.14,.16,'Belki')
    belka(e,(0,-1.4,8.7),(0,-1.4,7.),.04,.04,'Żelazo')
    kolo(q,-2.7,-l/2-1.05,1.3,2.3,1.)
    q.block(-2.7,-l/2-1.75,1.3,.5,.3,.5,'Belki')
    belka(q,(-2.7,-l/2-1.78,1.2),(-2.7,-l/2-1.78,-1.8),.3,.3,'Belki')
    q.block(4.,-l/2-.9,.1,2.6,1.5,.2,'Drewno')            # a landing at the pond
    # The trough on its trestles.
    s1 = MLYNOWKA.przy(.5) if MLYNOWKA.d[0] < .5 else float(MLYNOWKA.s[int(np.argmax(MLYNOWKA.d <= .5))])
    sx, sd, _ = MLYNOWKA.at(s1)
    ex, ed, _ = q.punkt(-1.9,-l/2-1.05)
    top0, top1 = ziemia(sx,sd)+.16, k*(1.3+2.3)+.12
    rows = []
    for t in pasy(0.,1.,.09):
        X, D_, Z_ = lerp(sx,ex,t), lerp(sd,ed,gladko(min(1.,t*1.6))), lerp(top0,top1,t)
        rows.append((X,float(D_),Z_))
    for (a,e_,f_),(c,g_,i_) in zip(rows,rows[1:]):
        belka(b,(a,e_,f_-.08),(c,g_,i_-.08),.44,.05,'Drewno')
        for s in (-.22,.22):
            belka(b,(a,e_+s,f_+.03),(c,g_+s,i_+.03),.05,.24,'Drewno szare')
    for i,(a,e_,f_) in enumerate(rows):
        g0 = max(WODA-.5,ziemia(a,e_))
        if f_-g0 > .35:
            for s in (-.24,.24):
                belka(b,(a,e_+1.5*s,g0-.05),(a,e_+s,f_+.02),.08,.08,'Belki')
            belka(b,(a,e_-.3,f_-.14),(a,e_+.3,f_-.14),.07,.07,'Belki')
            belka(b,(a,e_-.33,g0+.25),(a,e_+.25,f_-.2),.05,.05,'Belki')
    b.draw('Młyn wodny',0,0,0)
    tasma('Koryto',[[(a,e_+s,f_+.05) for s in (-.19,0.,.19)] for a,e_,f_ in rows],'Fjord',Piana=[.1]*3*len(rows))
    # The stream itself, white where it falls.
    ss, water, white = pasy(0.,MLYNOWKA.length,.22), [], []
    for s in ss:
        a, e_, _ = MLYNOWKA.at(s)
        if abs(a) > lens.reach(e_)+5.:
            continue
        if float(od_wody(a,e_)) < -.3:
            break
        level = max(WODA+.012,ziemia(a,e_)+.1)
        u, v, _ = MLYNOWKA.at(min(MLYNOWKA.length,s+.3))
        fall = level-max(WODA+.012,ziemia(u,v)+.1)
        for j in range(11):
            o = -.5+.1*j
            c, g_, _ = MLYNOWKA.at(s,o*(1.+.25*sin(1.7*s)))
            water.append((c,g_,level-.02*abs(o)+.012*szum(9.*o,1.7*s)))
            white.append(min(1.,max(0.,min(1.,max(.1,(fall-.02)*16.))*(.62+.75*szum(7.3*o+.4*sin(s),.9*s,1.3)))))
    tasma('Młynówka',[water[i:i+11] for i in range(0,len(water),11)],'Fjord',Piana=white)
    return q


MW = mlyn_wodny()


def wieza(x, d, turn, k=.42):
    """A lookout tower of round timber, with a stair from floor to floor."""
    z = najnizej(x,d,4.*k,4.*k,turn)
    b = city_parts()
    q = Uklad(b,x,d,z,turn,k)
    plots.reserve(x,d,5.6*k,5.6*k,turn,fixed=True)
    wide = lambda w: 2.2-.075*w
    floors = (0.,3.6,7.,10.4)
    for i in range(4):
        a, e = ((-1,-1),(1,-1),(1,1),(-1,1))[i], ((1,-1),(1,1),(-1,1),(-1,-1))[i]
        q.tube((a[0]*wide(-.4),a[1]*wide(-.4),-.4),(a[0]*wide(13.),a[1]*wide(13.),13.),.17,'Drewno',.13,7)
        for lo,hi in zip(floors,floors[1:]):
            belka(q,(a[0]*wide(lo),a[1]*wide(lo),lo+.2),(e[0]*wide(hi),e[1]*wide(hi),hi-.1),.13,.13,'Drewno')
            belka(q,(e[0]*wide(lo),e[1]*wide(lo),lo+.2),(a[0]*wide(hi),a[1]*wide(hi),hi-.1),.13,.13,'Drewno')
    for j,f in enumerate(floors[1:]):
        s = 2*wide(f)+(.7 if j == 2 else .3)
        q.block(0,0,f,s,s,.16,'Drewno jasne')
        for a in range(4):
            g_ = Uklad(q,0,0,f,a*pi/2)
            for h in (.55,1.05):
                belka(g_,(-s/2,-s/2,h),(s/2,-s/2,h),.08,.1,'Drewno')
            for u in pasy(-s/2,s/2,.6)[:-1]:
                belka(g_,(u,-s/2,.05),(u,-s/2,1.05),.06,.06,'Drewno')
    for j,(lo,hi) in enumerate(zip(floors,floors[1:])):
        s = (-1)**j
        for v in (-.45,.35):
            belka(q,(-1.4*s,v,lo+.1),(1.2*s,v,hi),.08,.2,'Drewno jasne')
        for i in range(8):
            q.block(lerp(-1.4*s,1.2*s,(i+.5)/8),-.05,lerp(lo+.1,hi,(i+.5)/8),.3,.8,.06,'Drewno jasne')
    lathe(q,0,0,[(12.7,3.),(15.2,.12)],'Gont',4,pi/4)
    lathe(q,0,0,[(15.1,.16),(16.1,.05)],'Belki',5)
    b.draw('Wieża widokowa',0,0,0)
    return q


WIEZA = wieza(15.9,-7.6,.35)

# --- Wells, shrines, hives, fences ---------------------------------------------------------------------------------------------

group('15  •  Obejścia')
b = city_parts()


def studnia(x, d, turn, k=K):
    """A well with its sweep: a long pole on a forked post, weighted at the thick end."""
    q = Uklad(b,x,d,ziemia(x,d),turn,k)
    plots.reserve(x,d,3.*k,2.*k,turn,fixed=True)
    for s in (-1,1):
        belka(q,(0,0,-.3),(0,s*.34,5.),.2,.2,'Belki',.7)
    q.block(0,0,1.7,.3,.42,3.4,'Belki')
    belka(q,(-3.9,0,2.5),(4.5,0,7.4),.24,.24,'Drewno szare',.45)
    q.block(-3.5,0,2.5,.7,.62,.6,'Kamień polny')
    belka(q,(4.4,0,7.3),(4.4,0,1.3),.07,.07,'Drewno')
    for i,(u,v,w,l) in enumerate(((4.4,-.7,1.6,.16),(4.4,.7,1.6,.16),(3.7,0,.16,1.5),(5.1,0,.16,1.5))):
        q.block(u,v,.42,w,l,1.05,'Bale ciemne')
    q.block(4.4,0,.72,1.3,1.3,.05,'cool')
    lathe(q,4.4,0,[(.98,.19),(1.4,.25)],'Drewno',8)
    lathe(q,5.7,-.5,[(-.05,.24),(.36,.3)],'Drewno',8)


def kapliczka(x, d, turn, rodzaj, k=.46):
    """A wayside shrine: a white pillar with a niche, a box on a post, or a tall cross under a little roof."""
    q = Uklad(b,x,d,ziemia(x,d),turn,k)
    plots.reserve(x,d,1.8*k,1.8*k,turn,fixed=True)
    if rodzaj == 'słup':
        q.block(0,0,.2,1.5,1.5,.9,'Kamień polny')
        q.block(0,0,1.5,1.05,1.05,1.9,'Tynk biały')
        q.block(0,0,2.5,1.35,1.35,.14,'Rama biała')
        q.block(0,0,3.2,1.15,1.15,1.3,'Tynk biały')
        for a in (0.,pi/2,-pi/2):
            f = Uklad(q,0,0,0,a)
            f.face([(-.32,-.59,2.72),(.32,-.59,2.72),(.32,-.59,3.4),(0,-.59,3.68),(-.32,-.59,3.4)],'Błękit')
            lathe(f,0,-.62,[(2.74,.13),(3.1,.09),(3.2,.05),(3.3,.09),(3.42,.03)],'Biel',6)
        lathe(q,0,0,[(3.82,1.02),(4.9,.1)],'Cegła',4,pi/4)
        z = 4.85
    elif rodzaj == 'skrzynka':
        q.block(0,0,1.4,.24,.24,3.,'Belki')
        q.block(0,0,2.9,.85,.62,1.05,'Okiennice niebieskie')
        q.face([(-.28,-.33,2.5),(.28,-.33,2.5),(.28,-.33,3.1),(0,-.33,3.3),(-.28,-.33,3.1)],'Biel')
        lathe(q,0,-.34,[(2.52,.1),(2.95,.07),(3.12,.03)],'Czerwień',6)
        dach_dwuspadowy(Uklad(q,0,0,0,0.),.85,.62,3.4,3.95,'Gont','Okiennice niebieskie',3.4,over=.24,front=.2,t=.07)
        z = 3.9
    else:
        q.block(0,0,2.3,.26,.24,5.,'Belki')
        q.block(0,0,3.7,1.9,.2,.24,'Belki')
        for s in (-1,1):
            belka(q,(s*1.15,-.12,3.95),(0,-.12,5.),.4,.08,'Gont')
        q.tube((0,-.18,2.9),(0,-.18,3.62),.09,'Skóra',.11,6)
        belka(q,(-.6,-.18,3.72),(.6,-.18,3.72),.07,.07,'Skóra')
        for s in range(4):                                  # a small paling with flowers
            f = Uklad(q,0,0,0,s*pi/2)
            for u in pasy(-.95,.95,.38):
                f.block(u,-.95,.4,.12,.06,.85,'Rama biała')
            f.block(0,-.95,.5,1.95,.05,.1,'Rama biała')
        return
    q.block(0,0,z+.3,.07,.07,.7,'Żelazo')
    q.block(0,0,z+.42,.36,.07,.07,'Żelazo')


def ul(x, d, turn, rodzaj, m, k=.5):
    """A hive cut from a log: standing, lying, or carved into a figure."""
    q = Uklad(b,x,d,ziemia(x,d),turn,k)
    if rodzaj == 'leżak':
        q.tube((-.95,0,.62),(.95,0,.7),.36,m,.34,9)
        for u in (-.6,.6):
            belka(q,(u,-.4,0),(u,.1,.5),.1,.1,'Belki')
            belka(q,(u,.4,0),(u,-.1,.5),.1,.1,'Belki')
        q.block(0,-.35,.66,1.,.06,.16,'Belki')
    elif rodzaj == 'figura':
        lathe(q,0,0,[(-.05,.42),(.3,.45),(1.2,.36),(1.45,.4),(1.62,.18)],m,9)
        lathe(q,0,0,[(1.56,.16),(1.72,.24),(1.92,.23),(2.06,.1)],'Skóra',9)
        lathe(q,0,0,[(1.95,.44),(2.,.44),(2.04,.24),(2.36,.18)],'Kapelusz',9)
        for s in (-1,1):
            q.tube((s*.4,-.02,1.35),(s*.16,-.42,.95),.1,m,.08,5)
        q.block(0,-.43,.72,.1,.05,.34,'Czerń')
    else:
        lathe(q,0,0,[(-.05,.42),(.1,.4),(1.5,.36)],m,9)
        lathe(q,0,0,[(1.46,.62),(1.52,.62),(1.95,.06)],'Słoma',9)
        q.block(0,-.4,.85,.12,.06,.62,'Czerń')
    plots.reserve(x,d,.6,.6,turn,fixed=True)


def plot(points, h=.36, step=.3, garnki=0):
    """A wattle fence: rods woven round stakes, now and then a pot drying on one."""
    r = Random(round(points[0][0]*100))
    for (x0,d0),(x1,d1) in zip(points,points[1:]):
        n = max(1,round(hypot(x1-x0,d1-d0)/step))
        nx, nd = -(d1-d0)/hypot(x1-x0,d1-d0)*.022, (x1-x0)/hypot(x1-x0,d1-d0)*.022
        for i in range(n):
            ends = [(lerp(x0,x1,t),lerp(d0,d1,t)) for t in (i/n,(i+1)/n)]
            zs = [ziemia(*p) for p in ends]
            tops = [h+.03*sin(5.1*p[0]+3.7*p[1]) for p in ends]
            b.add([(p[0]+s*nx,p[1]+s*nd,z+(-.04 if low else t)) for low in (1,0) for s in (-1,1) for p,z,t in zip(ends,zs,tops)],
                  ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),'Wiklina')
            x, d = ends[0]
            top = zs[0]+h+r.uniform(.06,.13)
            b.vertical(x,d,zs[0]-.04,top,.02,'Drewno',.014,4)
            if garnki and r.random() < garnki:
                lathe(b,x,d,[(top-.09,.05),(top-.04,.065),(top+.03,.05),(top+.045,.03)],r.choice(('Glina','Glina','Tynk biały')),7)




def plecionka():
    """Willow rods that run in turn before and behind the stakes."""
    g = bd._Graph(surface('Wiklina','a47e54',.9))
    a, z = sciana_osie(g)
    row = g.math('DIVIDE',z,.052)
    wave = g.math('SINE',g.math('ADD',g.math('MULTIPLY',a,pi/.17),g.math('MULTIPLY',g.math('FLOOR',row),pi)))
    round_ = g.math('SUBTRACT',1.,g.math('ABSOLUTE',g.math('MULTIPLY_ADD',g.math('FRACT',row),2.,-1.)))
    light = g.math('ADD',g.math('MULTIPLY_ADD',wave,.3,.2),g.math('MULTIPLY',round_,.62),clamp=True)
    g.set(g.bs.inputs['Base Color'],g.blend(light,color('4a3423'),color('c49a68')))
    b = g.node('Bump',.6,.02)
    g.set(b.inputs['Height'],light)
    g.set(g.bs.inputs['Normal'],b.outputs[0])


plecionka()
studnia(-4.3,-6.7,.1)
studnia(-15.6,-6.,.4)
studnia(14.6,10.9,-.2,.36)
kapliczka(1.75,-7.1,.2,'słup',.5)
kapliczka(-4.4,-11.9,.3,'krzyż')
kapliczka(4.6,9.7,-.2,'krzyż',.36)
kapliczka(12.7,-9.7,-.3,'skrzynka')
kapliczka(-12.2,-9.,.1,'skrzynka')
for i,(x,d,t_,kind,m) in enumerate((
        (-10.6,-16.4,.1,'stojak','Drewno jasne'),(-9.5,-16.2,.05,'figura','Czerwień'),(-8.4,-16.4,-.05,'stojak','Okiennice niebieskie'),(-7.2,-16.6,.1,'leżak','Drewno szare'),(-5.9,-16.5,-.1,'figura','Zieleń'),
        (-11.4,-18.3,.2,'leżak','Drewno'),(-10.,-18.1,.1,'stojak','Żółć'),(-8.9,-18.3,-.1,'figura','Granat'),(-7.8,-18.5,.1,'stojak','Drewno szare'),(-6.7,-18.6,.0,'stojak','Okiennice zielone'),(-5.5,-18.4,.1,'leżak','Drewno jasne'),
        (18.2,-10.2,-.3,'stojak','Drewno jasne'),(19.2,-9.8,-.3,'figura','Czerwień'),(20.3,-9.4,-.2,'stojak','Żółć'))):
    ul(x,d,t_,kind,m)
at = GOSPODA.punkt
plot([at(u,v)[:2] for u,v in ((-7.4,-3.4),(-7.6,-8.),(-1.1,-8.2))],garnki=.25)
plot([at(u,v)[:2] for u,v in ((1.1,-8.2),(7.8,-7.9),(8.2,-2.6),(8.,1.8))],garnki=.2)
plot([(-14.2,-10.4),(-10.,-10.3),(-5.9,-11.2)])
plot([(-14.2,-10.4),(-14.6,-17.2)])
plot([(-22.6,-6.4),(-19.6,-6.2),(-16.4,-5.2)],garnki=.2)
plot([(13.4,9.4),(16.,9.8),(20.4,10.8)],.3,garnki=.15)
plot([(17.,-15.6),(20.4,-16.8),(24.4,-16.6)],garnki=.2)
plot([(-21.4,-22.4),(-17.8,-23.4),(-14.4,-22.4)],garnki=.15)
plot([(-8.4,9.6),(-7.4,9.9),(-6.6,9.6)],.28)
for x,d in KOPKI:
    if abs(x) < lens.reach(d):
        z, t_ = ziemia(x,d), los.uniform(.85,1.12)
        lathe(b,x,d,[(z,.21*t_),(z+.3*t_,.1*t_),(z+.36*t_,.07*t_),(z+.5*t_,.15*t_)],'Snopy',7,los.uniform(0,1.))
for x,d,h in ((16.8,-15.,1.5),(13.6,-13.2,1.35),(12.2,-15.6,1.45),(23.6,-9.6,1.5),(-24.4,-8.6,1.5),(-11.4,13.6,1.1),(-13.6,14.6,1.),(14.4,14.4,1.1),(-20.,-27.4,1.5),(-23.4,-25.4,1.4)):
    z, s = ziemia(x,d), los.uniform(0,9.)                # hay round a pole
    rings(b,[[(x+r_*h*(1+.07*szum(2.1*cos(a),2.1*sin(a),s+2*w))*cos(a),d+r_*h*(1+.07*szum(2.1*cos(a),2.1*sin(a),s+2*w))*sin(a),z+w*h) for a in [i*tau/20 for i in range(20)]]
             for w,r_ in ((-.04,.43),(.12,.5),(.28,.52),(.44,.49),(.6,.41),(.75,.3),(.88,.17),(1.,.05))],'Siano')
    b.vertical(x,d,z+.9*h,z+1.2*h,.03,'Drewno',.02,5)
    plots.reserve(x,d,1.1*h,1.1*h,0.,fixed=True)
q = Uklad(b,-8.5,6.6,ziemia(-8.5,6.6),.4,.42)          # storks on a pole
q.vertical(0,0,-.3,6.4,.17,'Drewno szare',.12,7)
bocianie_gniazdo(q,0,0,6.4)
plots.reserve(-8.5,6.6,.9,.9,0.,fixed=True)
# A plank bridge over the brook, and a punt on the pond.
s = float(POTOK.s[int(np.argmax(POTOK.d <= -11.6))])
px, pd, pt = POTOK.at(s)
q = Uklad(b,px,pd,-.02,pt-pi/2,1.)
for i in range(13):
    u = lerp(-1.3,1.3,i/12)
    q.block(u,0,.07+.12*(1-(u/1.3)**2),.19,.86,.05,'Drewno jasne' if i%3 else 'Drewno szare')
for v in (-.4,.4):
    belka(q,(-1.35,v,.0),(0,v,.13),.09,.12,'Belki')
    belka(q,(0,v,.13),(1.35,v,.0),.09,.12,'Belki')
    for u in (-1.2,-.4,.4,1.2):
        belka(q,(u,v,0.),(u,v,.62),.05,.05,'Drewno')
    belka(q,(-1.25,v,.6),(1.25,v,.6),.05,.06,'Drewno')
plots.reserve(px,pd,3.2,1.6,pt-pi/2,fixed=True)
q = Uklad(b,6.1,-6.3,WODA,.6,.42)
q.add([(u,v,w) for w,k in ((-.12,.8),(.42,1.)) for u,v in ((-2.3*k,-.5*k),(1.6*k,-.6*k),(2.7*k,0),(1.6*k,.6*k),(-2.3*k,.5*k))],
      [(4,3,2,1,0)]+[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)],'Drewno')
q.block(-.2,0,.2,3.,.8,.06,'Drewno jasne')
for u in (-1.2,.6):
    q.block(u,0,.36,.3,1.,.07,'Drewno jasne')
b.draw('Studnie, kapliczki, ule',0,0,0)

# --- Animals and people ----------------------------------------------------------------------------------------------------------

group('16  •  Ludzie i zwierzęta')
b = city_parts()


def tulow(q, stacje, m, n=10):
    """A body lofted along u. stacje holds (u, height of its middle, half its width, half its height)."""
    rings(q,[[(u,a*cos(i*tau/n),w+h*sin(i*tau/n)) for i in range(n)] for u,w,a,h in stacje],m)


def kon(q, u, v, w, turn=0., siersc='Kasztan'):
    """A horse that looks along +u, 1.6 metres at the withers."""
    p = Uklad(q,u,v,w,turn)
    tulow(p,[(-.96,1.26,.1,.16),(-.86,1.26,.24,.28),(-.6,1.23,.3,.33),(-.2,1.16,.3,.32),(.2,1.15,.3,.34),(.5,1.22,.26,.34),(.68,1.3,.17,.26)],siersc)
    p.tube((.5,0,1.36),(1.04,0,2.02),.25,siersc,.13,8)
    tulow(p,[(.92,2.02,.1,.14),(1.04,2.06,.11,.16),(1.24,1.94,.09,.12),(1.44,1.8,.07,.085),(1.5,1.77,.05,.05)],siersc,8)
    belka(p,(.36,0,1.62),(.98,0,2.2),.07,.18,'Grzywa')
    for s in (-1,1):
        belka(p,(1.0,s*.07,2.12),(1.0,s*.08,2.32),.05,.05,siersc,.3)
        for a,e in ((-.6,-.74),(.5,.62)):
            p.tube((a,s*.17,1.1),((a+e)/2,s*.17,.58),.12,siersc,.06,6)
            p.tube(((a+e)/2,s*.17,.58),(e if s > 0 else a,s*.17,.02),.06,siersc,.06,6)
    p.tube((-.98,0,1.36),(-1.14,0,.62),.07,'Grzywa',.03,6)


def fura(x, d, turn, k=K):
    """A hay cart between ladders, drawn by one horse along +u."""
    q = Uklad(b,x,d,ziemia(x,d)+.03,turn,k)
    for u,r_ in ((-1.55,.56),(.75,.48)):
        for v in (-.78,.78):
            ring = [(u+r_*cos(i*tau/12),r_+r_*sin(i*tau/12)) for i in range(12)]
            for (a,c),(e,f) in zip(ring,ring[1:]+ring[:1]):
                belka(q,(a,v,c),(e,v,f),.08,.1,'Belki')
            for i in range(3):
                a = i*pi/3+.3
                belka(q,(u-r_*cos(a),v,r_-r_*sin(a)),(u+r_*cos(a),v,r_+r_*sin(a)),.05,.07,'Drewno')
        belka(q,(u,-.8,r_),(u,.8,r_),.1,.1,'Belki')
    q.block(-.4,0,.78,3.6,1.,.12,'Drewno')
    for s in (-1,1):
        for h in (.95,1.5):
            belka(q,(-2.2,s*lerp(.5,.86,(h-.8)/.8),h),(1.4,s*lerp(.5,.86,(h-.8)/.8),h),.07,.08,'Drewno')
        for u in pasy(-2.1,1.3,.42):
            belka(q,(u,s*.5,.85),(u,s*.9,1.6),.05,.05,'Drewno')
        belka(q,(1.3,s*.3,.8),(3.7,s*.42,1.15),.07,.07,'Drewno')
    rings(q,[[(u*a-.45,v*e,z) for u,v in ((-1,-.8),(-.5,-1),(.5,-1),(1,-.8),(1,.8),(.5,1),(-.5,1),(-1,.8))] for z,a,e in ((.86,1.6,.5),(1.5,1.95,.95),(2.05,1.8,.95),(2.5,1.25,.6),(2.66,.6,.25))],'Siano')
    kon(q,2.9,0,0)
    osoba(q,1.2,0,1.25,-pi/2,'chłop',1.75,siedzi=True)


STROJE = ('c8372e','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
WELNIAKI = (('c8372e','2f4468','c8372e','3f7d55'),('c8372e','e2ad55','3f7d55','2f4468'),('a8322c','25252a','d98a2f','25252a'),('3f7d55','c8372e','f0c140','c8372e'))


def osoba(into, x, d, z, turn, rodzaj, h=.76, siedzi=False):
    """Someone looking along the front: a woman in a striped skirt, a farmer in a straw hat, a visitor, a child."""
    q = Uklad(into,x,d,z,turn,h/1.75)
    skin, hair = los.choice(('Skóra','Skóra','Skóra ciemna')), los.choice(('Włosy','Grzywa','Słoma'))
    if rodzaj == 'baba':
        tones, n = los.choice(WELNIAKI), 12
        low, high = ([(r_*cos(i*tau/n),r_*sin(i*tau/n),w) for i in range(n)] for r_,w in ((.4,.1),(.17,1.04)))
        for i in range(n):
            q.face([low[i],low[(i+1)%n],high[(i+1)%n],high[i]],tones[i%4])
        q.block(0,-.24,.62,.3,.05,.72,'Biel')
        q.vertical(0,0,1.02,1.42,.17,los.choice(('Czerń','Granat','Czerwień')),.2,8)
        for s in (-1,1):
            q.tube((s*.21,0,1.38),(s*.27,-.12,.96),.075,'Biel',.06,5)
        q.vertical(0,0,1.42,1.68,.1,skin,.12,8)
        lathe(q,0,.03,[(1.44,.1),(1.54,.15),(1.68,.15),(1.77,.06)],los.choice(('Czerwień','Biel','Żółć','Błękit','Róż')),8)
    else:
        coat = {'chłop':los.choice(('Biel','Kasztan','Drewno szare','Granat'))}.get(rodzaj,los.choice(STROJE))
        legs = los.choice(('Granat','443b3a','4a595f','594236'))
        step = los.uniform(.05,.17)
        for s in (-1,1):
            if siedzi:
                belka(q,(s*.1,0,.5),(s*.12,-.4,.48),.14,.14,legs)
                belka(q,(s*.12,-.4,.48),(s*.12,-.42,.08),.12,.12,legs)
            else:
                q.tube((s*.09,s*step,0.),(s*.08,0,.86),.075,legs,.09,5)
        q.vertical(0,0,.45 if siedzi else .72,1.44,.18,coat,.21,8)
        for s in (-1,1):
            q.tube((s*.23,0,1.38),(s*.27,-s*step,.88),.07,coat,.055,5)
        q.vertical(0,0,1.44,1.72,.09,skin,.12,8)
        if rodzaj == 'chłop':
            lathe(q,0,0,[(1.64,.29),(1.67,.29),(1.69,.15),(1.84,.12)],'Kapelusz',10)
        else:
            q.vertical(0,.02,1.62,1.78,.13,hair,.08,8)


def ges(x, d, z, turn, k=.5, plywa=False):
    q = Uklad(b,x,d,z-(.12*k if plywa else 0.),turn,k)
    q.tube((-.42,0,.42),(-.05,0,.32),.05,'Biel',.2,7)
    q.tube((-.05,0,.32),(.3,0,.36),.2,'Biel',.12,7)
    q.tube((.24,0,.4),(.36,0,.8),.08,'Biel',.05,6)
    q.tube((.33,0,.8),(.45,0,.78),.075,'Biel',.06,6)
    q.tube((.45,0,.78),(.58,0,.75),.045,'Dziób',.02,5)
    if not plywa:
        for s in (-.08,.08):
            belka(q,(.02,s,0),(.02,s,.2),.03,.03,'Dziób')


def krowa(x, d, turn, m, k=K):
    q = Uklad(b,x,d,ziemia(x,d),turn,k)
    tors = [(-1.02,1.1,.1,.14),(-.94,1.08,.24,.26),(-.62,1.04,.34,.36),(-.25,1.,.38,.41),(.15,.98,.38,.42),(.5,1.04,.31,.37),(.76,1.08,.2,.28),(.86,1.06,.12,.18)]
    if m == 'Czerń':                                             # black and white
        for part,tone in ((tors[:3],m),(tors[2:5],'Biel'),(tors[4:],m)):
            tulow(q,part,tone)
    else:
        tulow(q,tors,m)
    q.tube((.7,0,1.1),(1.2,0,.7),.23,m,.13,8)                    # grazing
    tulow(q,[(1.08,.72,.1,.14),(1.2,.6,.12,.17),(1.38,.36,.09,.13),(1.48,.2,.07,.08)],m,8)
    q.tube((1.42,0,.26),(1.52,0,.13),.085,'Róż',.07,7)
    lathe(q,-.45,0,[(.5,.09),(.62,.17),(.72,.17)],'Róż',7)
    for s in (-1,1):
        belka(q,(1.14,s*.08,.84),(1.24,s*.24,1.),.05,.05,'Rama biała',.4)
        belka(q,(1.12,s*.12,.76),(1.1,s*.32,.74),.05,.12,m,.5)
        for u in (-.72,.56):
            q.tube((u,s*.2,.86),(u+.03,s*.2,.4),.13,m,.065,7)
            q.tube((u+.03,s*.2,.4),(u,s*.2,.02),.065,'Biel' if m == 'Czerń' else m,.07,6)
    belka(q,(-1.,0,1.2),(-1.1,0,.45),.05,.05,m)
    q.tube((-1.1,0,.5),(-1.1,0,.3),.05,'Grzywa',.03,5)


fura(-1.15,-6.15,radians(20.))
for x,d,t_ in ((4.9,-8.6,.3),(5.4,-9.1,.7),(4.4,-9.2,-.2),(5.,-9.8,.4),(4.,-8.3,2.8),(3.9,-9.9,.2),(5.7,-9.7,1.),(-9.7,-8.6,.2),(-10.4,-8.9,.1),(-11.,-8.5,.3),(-11.8,-8.8,.2)):
    ges(x,d,ziemia(x,d),t_)
for x,d,t_ in ((6.9,-4.4,2.6),(7.6,-3.9,2.8),(8.2,-4.5,2.5),(7.4,-5.2,2.7),(9.6,-5.9,.4),(10.3,-5.5,.5)):
    ges(x,d,WODA,t_,plywa=True)
for x,d,t_,m in ((13.2,-17.2,.4,'Kasztan'),(15.,-17.6,-.5,'Czerń'),(17.4,-18.8,2.7,'Czerń'),(11.6,-12.,2.4,'Kasztan'),(-10.6,19.6,.2,'Kasztan'),(-11.,16.2,2.9,'Kasztan')):
    krowa(x,d,t_,m)
q = Uklad(b,10.6,-9.4,ziemia(10.6,-9.4),0.,.5)
bocian(q,0,0,0,2.7,1.)
q = Uklad(b,12.,-10.8,ziemia(12.,-10.8),0.,.5)
bocian(q,0,0,0,.6,1.)
for x,d,t_,kind,h in (
        # by the mill and on the track
        (1.9,-3.9,.4,'gość',.78),(2.3,-3.7,-.2,'gość',.74),(2.05,-3.3,2.8,'dziecko',.5),(2.9,-1.2,1.2,'chłop',.8),(3.4,2.4,.3,'gość',.76),(3.8,2.6,-.3,'gość',.72),(1.2,-7.9,.6,'baba',.76),(2.5,-7.9,-.6,'baba',.74),
        (.3,-12.,.2,'gość',.76),(.75,-12.3,.1,'gość',.72),(-2.7,-20.,.1,'gość',.76),(-2.3,-20.4,0.,'dziecko',.52),(-3.5,-27.2,.2,'gość',.76),(-3.9,-27.,.1,'gość',.74),(-1.6,-40.6,.3,'gość',.76),(-3.2,-7.6,.9,'baba',.75),
        # at the cottages
        (-6.3,-5.2,.2,'baba',.75),(-9.7,-5.7,-.2,'chłop',.79),(-5.,-7.6,-1.4,'chłop',.78),(-10.3,-7.7,1.5,'baba',.74),(-8.7,-14.4,2.9,'chłop',.78),(-11.4,-14.2,-.4,'gość',.76),(-12.4,-4.8,.4,'baba',.74),
        (-15.8,-7.3,1.2,'gość',.74),(-16.3,-7.4,1.2,'gość',.76),(-17.2,-5.2,0.,'baba',.75),(-19.6,-8.2,-1.4,'chłop',.78),
        # in the strips
        (-8.3,-31.6,.5,'baba',.75),(-10.2,-33.4,.2,'chłop',.78),(-14.2,-35.4,.9,'baba',.75),(12.6,-31.4,.4,'baba',.75),(14.4,-32.6,-.3,'chłop',.78),(1.7,-30.4,.2,'baba',.75),(2.4,-26.8,2.8,'chłop',.78),
        # at the watermill, the tower and behind
        (4.6,-10.5,1.2,'baba',.75),(11.,-1.,.1,'chłop',.78),(12.,-9.2,.6,'gość',.76),(12.5,-9.,.5,'gość',.73),(14.2,-9.6,.3,'dziecko',.5),(18.7,-11.2,2.8,'chłop',.78),(21.6,-15.6,.2,'baba',.75),
        (4.7,10.3,.2,'gość',.62),(5.1,10.1,-.1,'gość',.6),(6.8,10.,.2,'baba',.62),(7.6,9.8,-.4,'gość',.62),(3.6,9.2,-.4,'gość',.62),(-3.2,9.6,.3,'baba',.62),(-6.4,8.9,1.,'chłop',.64),(1.7,13.4,.2,'gość',.6),
        (.9,17.2,.2,'gość',.58),(.4,17.5,.1,'gość',.57),(16.2,10.3,.2,'baba',.62),(11.4,8.,-1.3,'gość',.62),(11.9,8.1,-1.3,'gość',.6),(-12.,10.2,.3,'gość',.62),(-16.2,-22.,.4,'baba',.75),(-19.,-23.8,-.2,'chłop',.78)):
    osoba(b,x,d,ziemia(x,d)+(.03 if min(abs(float(line.obok(x,d)[1])) for line,_ in SCIEZKI) < .5 else 0.),t_,kind,h)
for u,v,t_,kind in ((-.6,-.8,.4,'gość'),(.7,-.5,-.6,'gość')):
    osoba(WIEZA,u,v,10.5,t_,kind,1.75)
b.draw('Ludzie i zwierzęta',0,0,0)

# --- Planting ---------------------------------------------------------------------------------------------------------------------

group('17  •  Drzewa')
liscie = Batch([foliage('Liść '+h,h) for h in
                ('32552b','487230','628b3b','81a045','a2b957','587f3a','8dac50','b7c96a','72883f','99ad6c','bac794','2c4a33','3b5f3d','557a4a',
                 'f8f3e6','f3c844','d8372f','de88ac','8f62ab','e98a34','5b7fe0','6b4a2c')])
galezie, zyje = city_parts(), Random(1884)
LIPA, KLON, WIERZBA, BRZOZA, SOSNA, JABLON = (0,1,2,3,4), (5,2,6,7), (5,8,9,10), (5,6,7,7), (11,11,12,13), (1,5,2,6)
BIALY, ZOLTY, MALINA, ROZ, FIOLET, ORANZ, NIEBIESKI, BRAZ = range(14,22)


def galazka(p, r_, h, tone, n, leaf=.78):
    """Leaves around the end of a branch, lighter on top."""
    for j in range(n):
        a, u = 2.4*j+zyje.uniform(-.4,.4), zyje.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r_*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r_*leaf*zyje.uniform(.2,.33)
        liscie.face([base,mid-t,tip,mid+t],zyje.choice(tone[1:] if u > .15 else tone[:2]))
        for _ in range(3):
            q = p.lerp(tip,zyje.uniform(.35,1.05))
            e = q+(out*.3+side*zyje.choice((-.42,.42))+up*zyje.uniform(-.3,.24))*r_*leaf
            w = (e-q).cross(up).normalized()*r_*leaf*zyje.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r_*leaf
            liscie.face([q,m-w,e,m+w],zyje.choice(tone[1:] if u > -.1 else tone[:2]))


def drzewo(x, d, h, tone=LIPA, wide=1., limbs=19, n=11, owoc=None):
    """A broad-leaved tree: a short stem and a full, domed crown."""
    z = ziemia(x,d)
    span = TreeSpan(x,d,z,liscie,galezie)
    galezie.tube((x,d,z-.05),(x,d,z+.42*h),.028*h,'Kora',.016*h,6)
    for j in range(limbs):
        t, a = (j+.5)/limbs, 2.4*j+zyje.uniform(-.2,.2)
        w = wide*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            galezie.tube((x,d,z+.36*h),c,.011*h,'Kora',.004*h,4)
        k = h*zyje.uniform(.17,.21)*(18/limbs)**.36
        galazka(xyz(*c),k*wide,k,tone,n)
        if owoc is not None:
            for _ in range(3):
                e, v = zyje.uniform(0,tau), zyje.uniform(-.3,.7)
                q, s = xyz(c[0]+1.02*k*cos(e),c[1]+1.02*k*sin(e),c[2]+k*v), .032
                liscie.face([q-xyz(s,0,0),q-up*s,q+xyz(s,0,0),q+up*s],owoc)
    span.finish()


def wierzba(x, d, h):
    """A pollard willow: a stout, bent stem with a fist at its head and rods shooting up from it."""
    z = ziemia(x,d)
    span = TreeSpan(x,d,z,liscie,galezie)
    lean = zyje.uniform(-.1,.1)*h
    top = x+lean, d, z+.44*h
    galezie.tube((x,d,z-.06),(x+.35*lean,d,z+.2*h),.085*h,'Kora',.06*h,8)
    galezie.tube((x+.35*lean,d,z+.2*h),top,.06*h,'Kora',.085*h,8)
    lathe(galezie,top[0],d,[(top[2]-.05*h,.07*h),(top[2]+.02*h,.115*h),(top[2]+.08*h,.06*h)],'Kora',8)
    for j in range(30):
        a, u = 2.4*j+zyje.uniform(-.2,.2), (j+.5)/30
        out = xyz(cos(a),sin(a),0)
        w, high = h*(.12+.34*u), h*(.56-.4*u)*zyje.uniform(.85,1.1)
        p = xyz(top[0],d,top[2]+.05*h)
        e = p+out*w+up*high
        m = p+out*w*.45+up*high*.7
        for q0,q1,r0,r1 in ((p,m,.011,.007),(m,e,.007,.003)):
            galezie.tube((x_(q0),d_(q0),q0.z),(x_(q1),d_(q1),q1.z),r0*h,'Kora',r1*h,3)
        for t in (.4,.6,.8,1.):
            q = p.lerp(m,2*t) if t < .5 else m.lerp(e,2*t-1)
            galazka(q,.085*h,.1*h,WIERZBA,3,.9)
    span.finish()


def x_(p):
    """Back from world space to the camera's axes."""
    return float(p.dot(xyz(1,0,0)))


def d_(p):
    return float(p.dot(xyz(0,1,0)))


def brzoza(x, d, h):
    """A birch: a white stem and hanging twigs."""
    z = ziemia(x,d)
    span = TreeSpan(x,d,z,liscie,galezie)
    galezie.tube((x,d,z-.05),(x+.02*h,d,z+.9*h),.018*h,'Kora brzozy',.005*h,6)
    for j in range(24):
        t, a = (j+.5)/24, 2.4*j
        w = h*.15*sin(pi*(.2+.76*t))
        c = xyz(x+w*cos(a),d+w*sin(a),z+h*(.3+.64*t))
        galazka(c,.095*h,.085*h,BRZOZA,7,.8)
        for _ in range(3):
            q = c+xyz(cos(a+zyje.uniform(-.8,.8)),sin(a),0)*.07*h
            e, s = q-up*zyje.uniform(.08,.14)*h, xyz(.012*h,0,0)
            liscie.face([q,q.lerp(e,.5)-s,e,q.lerp(e,.5)+s],zyje.choice(BRZOZA))
    span.finish()


def sosna(x, d, h):
    """A Scots pine: a bare, reddish stem and flat clouds of needles."""
    z = ziemia(x,d)
    span = TreeSpan(x,d,z,liscie,galezie)
    galezie.tube((x,d,z-.05),(x+.03*h,d,z+.86*h),.02*h,'Kora sosny',.008*h,6)
    for j in range(15):
        t, a = (j+.5)/15, 2.4*j+zyje.uniform(-.3,.3)
        w = h*.2*(1-.75*t)*(1. if j%4 else .3)
        c = x+w*cos(a), d+w*sin(a), z+h*(.5+.46*t)
        galezie.tube((x+.02*h,d,z+h*(.46+.42*t)),c,.008*h,'Kora sosny',.004*h,4)
        galazka(xyz(*c),.13*h,.06*h,SOSNA,9,.8)
    span.finish()


def krzak(x, d, h, tone=LIPA, wide=1., n=8, kwiat=None):
    z = ziemia(x,d)
    span = TreeSpan(x,d,z,liscie)
    for j in range(6):
        a, w = 2.4*j, .32*h*wide*(j > 0)
        p = xyz(x+w*cos(a),d+w*sin(a),z+h*(.24+.05*(j%3) if j else .58))
        galazka(p,.34*h*wide,.3*h,tone,n)
        if kwiat is not None:
            for _ in range(6):
                q = p+xyz(zyje.uniform(-.3,.3)*h,zyje.uniform(-.4,.1)*h,zyje.uniform(.05,.34)*h)
                s = .035
                liscie.face([q-xyz(s,0,0),q-up*s,q+xyz(s,0,0),q+up*s],kwiat)
    span.finish()


def malwy(points, n, tones, h=.7, tarcza=.05):
    """Hollyhocks along a wall, or sunflowers when the heads are large."""
    for i in range(n):
        t = (i+zyje.uniform(.2,.8))/n*(len(points)-1)
        k = min(len(points)-2,int(t))
        x, d = (lerp(points[k][a],points[k+1][a],t-k)+zyje.uniform(-.05,.05) for a in (0,1))
        z, high, tone = ziemia(x,d), h*zyje.uniform(.75,1.15), zyje.choice(tones)
        span = TreeSpan(x,d,z,liscie)
        p, s = xyz(x,d,z), xyz(.012,0,0)
        liscie.face([p-s,p+s,p+s+up*high,p-s+up*high],1)
        for j in range(4):
            a = 2.4*j+i
            q = p+up*high*(.12+.16*j)
            e = q+xyz(.13*cos(a),.13*sin(a),.02)
            w = xyz(-.045*sin(a),.045*cos(a),0)
            liscie.face([q,q.lerp(e,.6)-w,e,q.lerp(e,.6)+w],zyje.choice((1,2,5)))
        if tarcza > .08:
            c = p+up*high+xyz(0,-.02,0)
            liscie.face([c+xyz(tarcza*cos(e),-.02+.3*tarcza*sin(e),tarcza*sin(e)) for e in [j*tau/9 for j in range(9)]],tone)
            liscie.face([c+xyz(.5*tarcza*cos(e),-.045+.15*tarcza*sin(e),.5*tarcza*sin(e)) for e in [j*tau/7 for j in range(7)]],BRAZ)
        else:
            for j in range(6):
                c = p+up*high*(.45+.1*j)+xyz(zyje.uniform(-.035,.035),-.03,0)
                r_ = tarcza*(1.1-.1*j)
                liscie.face([c+xyz(r_*cos(e),0,r_*sin(e)) for e in [j*tau/6 for j in range(6)]],tone)
        span.finish()


def wolne(x, d, r_=.7, woda_=.1):
    """Whether something of this breadth finds room: no house, no track, no water, no strip."""
    return (plots.fits(x,d,r_,r_) and abs(x) < lens.reach(d)+1.6 and float(od_wody(x,d)) > .4*r_+woda_ and abs(float(MLYNOWKA.obok(x,d)[1])) > .5+.3*r_
            and all(abs(float(line.obok(x,d)[1])) > w+.35*r_-.1 for line,w in SCIEZKI))


def sad(places, high, tone=JABLON, owoc=MALINA, gap=.8):
    for x,d in places:
        if wolne(x,d,gap):
            drzewo(x,d,zyje.uniform(*high),tone,1.2,15,10,owoc)


def posadz():
    """Hand the finished trees over to Blender."""
    global galezie
    galezie.draw('Crown clusters • gałęzie',0,0,0)
    galezie = city_parts()
    if liscie.vs:
        liscie.flush('Crown clusters')['breeze'] = .32


# The orchard with the hives, and trees round the farmsteads.
sad([(x+zyje.uniform(-.2,.2),d+zyje.uniform(-.2,.2)) for x,d in ((-13.2,-11.9),(-11.2,-11.8),(-9.2,-11.9),(-7.2,-12.3),(-12.8,-14.2),(-10.6,-14.),(-8.4,-14.1),(-6.3,-14.4),(-13.2,-16.8))],(1.5,1.9))
sad([(x+zyje.uniform(-.2,.2),d+zyje.uniform(-.2,.2)) for x,d in ((-20.6,-18.2),(-19.6,-21.),(-13.4,-19.6),(-13.8,-21.8),(-12.,-20.6),(-22.4,-20.4),(-24.4,-19.4))],(1.6,2.1))
posadz()
for x,d,h,tone in ((-10.6,-.1,3.1,LIPA),(-15.8,5.,3.8,LIPA),(-10.4,5.4,2.8,KLON),(-21.6,-.4,3.4,LIPA),(-15.,-1.2,2.4,KLON),(-23.,3.,3.3,KLON),(-17.4,8.6,2.8,LIPA),(-24.6,9.,3.4,LIPA)):
    if wolne(x,d,.8):
        drzewo(x,d,h,tone,1.05,24,12)
sad([(-4.9,7.),(-10.4,11.4),(-9.3,13.),(-2.9,13.2),(-7.9,14.6)],(1.2,1.5),gap=.6)
posadz()
for x,d,h,tone in ((2.1,15.2,2.6,LIPA),(2.,12.6,2.4,LIPA),(11.4,14.4,2.5,LIPA),(9.6,11.4,2.1,LIPA),(12.9,12.6,2.6,KLON),(1.4,20.4,2.,KLON),(14.2,11.8,2.4,LIPA),(21.4,10.4,2.8,LIPA),(26.,11.2,3.2,LIPA)):
    drzewo(x,d,h,tone,1.05,24,12)
posadz()
for x,d,h in ((-5.9,16.8,2.),(-5.4,16.,1.8),(-13.,17.2,2.7),(-13.5,18.2,2.4),(-6.4,17.8,1.8),(12.4,19.6,2.1),(12.,20.6,2.),(18.4,20.6,2.4),(19.,21.6,2.2),(27.4,21.4,2.5)):
    brzoza(x,d,h)
posadz()
for x,d,h in ((-26.6,16.6,4.),(-25.4,21.4,3.7),(-28.,20.4,4.2),(-26.4,24.8,3.6),(-24.6,29.4,3.4),(-28.2,28.4,3.6),(27.4,17.,4.),(28.6,20.4,3.8),(25.2,20.6,3.5),(26.8,24.6,3.7),(24.4,28.4,3.4),(28.6,28.6,3.5),(30.,24.,3.8)):
    sosna(x,d,h)
posadz()
# Pollards along the track and the brook.
for s in pasy(TRAKT.przy(-52.),TRAKT.przy(-16.5),4.7):
    wierzba(*TRAKT.at(s,-.78)[:2],zyje.uniform(1.75,2.15))
posadz()
for d in (-13.2,-17.6,-21.,-25.6,-29.8,-34.6,-39.2,-44.6,-50.):
    s = float(POTOK.s[int(np.argmax(POTOK.d <= d))])
    wierzba(*POTOK.at(s,-.95 if round(d)%2 else .98)[:2],zyje.uniform(1.7,2.2))
for x,d,h in ((13.6,-3.6,2.2),(12.6,-6.6,2.),(4.4,-1.2,1.9)):
    wierzba(x,d,h)
posadz()
for x,d,h in ((13.2,1.6,2.8),(12.3,2.9,3.),(5.9,3.5,2.5),(20.6,.2,2.9),(22.6,-2.4,3.1),(23.6,4.6,3.2),(18.8,5.6,2.8),(24.6,-6.,3.1),(17.6,-15.9,2.2),(23.6,-12.,3.)):
    if wolne(x,d,.6):
        drzewo(x,d,h,zyje.choice((LIPA,KLON,LIPA)),1.05,22,12)
posadz()
# The pear trees on the balks.
for x,d,h in ((5.2,-36.6,2.3),(-9.6,-29.6,2.2),(-15.6,-42.6,2.5),(15.4,-40.,2.4),(20.6,-26.4,2.3)):
    drzewo(x,d,h,KLON,1.1,20,11,ZOLTY)
posadz()
# Reeds and shrubs by the water, shrubs in the balks and the yards.
for i in range(170):
    a = zyje.uniform(0,tau)
    x, d = STAW[0]+STAW[2]*1.03*cos(a)+zyje.uniform(-.25,.25), STAW[1]+STAW[3]*1.03*sin(a)+zyje.uniform(-.25,.25)
    if -.25 < float(od_wody(x,d)) < .3 and plots.fits(x,d,.3,.3) and not (5.6 < x < 12.6 and d > -3.):
        z, k = max(WODA-.03,ziemia(x,d)), zyje.uniform(.5,.95)
        span = TreeSpan(x,d,z,liscie)
        for _ in range(9):
            p = xyz(x+zyje.uniform(-.16,.16),d+zyje.uniform(-.12,.12),z)
            t = p+up*k*zyje.uniform(.7,1.1)+xyz(zyje.uniform(-.1,.14),0,0)
            w = xyz(.018,0,0)
            liscie.face([p-w,p+w,t],zyje.choice((5,6,8,9)))
        if i%3 == 0:
            p = xyz(x,d,z+k*.86)
            liscie.face([p-xyz(.02,0,0),p+xyz(.02,0,0),p+xyz(.02,0,.16),p+xyz(-.02,0,.16)],BRAZ)
        span.finish()
for d in np.arange(-56.,-12.,.85):
    s = float(POTOK.s[int(np.argmax(POTOK.d <= d))])
    for side in (-1,1):
        x, e, _ = POTOK.at(s,side*zyje.uniform(.6,.86))
        if zyje.random() < .62 and plots.fits(x,e,.3,.3):
            krzak(x,e,zyje.uniform(.2,.42),zyje.choice((WIERZBA,KLON,LIPA)),1.3,5)
posadz()
for x,d,h,tone,kwiat in ((-11.6,-4.6,.8,LIPA,FIOLET),(-4.7,-.9,.75,KLON,BIALY),(-10.9,-2.1,.9,LIPA,BIALY),(-3.6,-3.4,.55,LIPA,ROZ),(-14.6,-3.6,.8,KLON,FIOLET),(3.6,12.2,.5,LIPA,ROZ),(8.8,11.2,.5,LIPA,ROZ),(3.2,11.6,.45,LIPA,BIALY),
                         (9.6,10.8,.45,LIPA,BIALY),(-2.9,1.2,.5,KLON,None),(-3.9,2.9,.6,LIPA,None),(1.7,4.4,.45,KLON,BIALY),(14.8,-4.4,.7,WIERZBA,None),(16.8,-3.4,.8,LIPA,None),(15.4,2.8,.8,KLON,None),(11.8,4.4,.8,LIPA,None),
                         (17.6,-6.4,.7,LIPA,BIALY),(-13.8,-9.6,.6,LIPA,ROZ),(-6.2,-10.8,.5,KLON,None),(-1.4,-9.8,.5,KLON,None),(-.6,-10.6,.45,LIPA,BIALY)):
    if wolne(x,d,.5):
        krzak(x,d,h,tone,1.1,9,kwiat)
for i in range(150):                                   # low trees that lead over to the town
    x, d = zyje.uniform(-31.,31.), zyje.uniform(30.,36.4)
    if abs(x) < lens.reach(d) and wolne(x,d,.5) and (d > 33.4 or zyje.random() < .25):
        krzak(x,d,zyje.uniform(.7,1.35)*(1.25 if abs(x) > 12. else .85),zyje.choice((LIPA,KLON,WIERZBA)),1.05,7)
posadz()
# Hollyhocks and sunflowers in the front gardens.
at = GOSPODA.punkt
malwy([at(u,-3.75)[:2] for u in (-5.4,-3.4)],9,(ROZ,MALINA,BIALY,ZOLTY),.82)
malwy([at(u,-3.75)[:2] for u in (1.3,5.6)],16,(ROZ,MALINA,BIALY,ROZ),.8)
malwy([at(u,-7.5)[:2] for u in (-7.,-4.,-1.8)],12,(ZOLTY,),.8,.1)
malwy([at(u,-7.4)[:2] for u in (1.9,4.6,7.2)],16,(ROZ,MALINA,BIALY,ORANZ),.62)
malwy([(-21.6,-5.8),(-17.,-4.8)],18,(ZOLTY,ZOLTY,ROZ),.8,.09)
malwy([(14.2,9.9),(19.4,10.9)],16,(ROZ,MALINA,ZOLTY),.6)
malwy([(17.8,-15.2),(23.4,-16.1)],18,(ZOLTY,ROZ,MALINA),.8,.085)
malwy([(-20.4,-22.),(-15.,-22.3)],18,(ROZ,MALINA,BIALY,ZOLTY),.8)
for u in pasy(-6.6,-1.6,.42)+pasy(1.6,7.2,.42):         # beds behind the fence
    for v in (-6.7,-5.6):
        x, d, _ = at(u,v)
        krzak(x,d,.24,(1,2,6),1.2,4,zyje.choice((MALINA,ZOLTY,BIALY,ORANZ,ROZ,NIEBIESKI)))
posadz()

# --- Lanterns and floodlights --------------------------------------------------------------------------------------------------------

group('18  •  Światła')
b = city_parts()
for i,(x,d,watt) in enumerate((
        *((*TRAKT.at(TRAKT.przy(d),.82)[:2],w) for d,w in ((-47.,20.),(-37.5,20.),(-28.,22.),(-19.6,24.),(-9.6,24.),(-1.6,24.),(5.4,20.),(12.6,16.),(19.5,14.),(27.,12.))),
        (-6.6,-7.7,24.),(-12.6,-6.3,22.),(-19.,-7.2,22.),(-9.6,-11.6,20.),(-18.4,-16.4,22.),(9.2,7.4,20.),(14.6,8.7,18.),(20.4,8.6,18.),(-6.4,8.1,16.),(-13.6,9.8,18.),(13.6,-8.6,22.),(19.6,-11.4,22.),(4.5,-4.6,18.))):
    z = ziemia(x,d)
    b.vertical(x,d,z-.05,z+1.18,.032,'Belki',.026,5)
    belka(b,(x,d,z+1.12),(x-.2,d,z+1.18),.03,.035,'Belki')
    lathe(b,x-.19,d,[(z+.94,.05),(z+1.1,.062)],'Latarnia',6)
    lathe(b,x-.19,d,[(z+1.1,.085),(z+1.17,.02)],'Żelazo',6)
    lamp('Dróżka • Latarnia',xyz(x-.19,d-.02,z+.9),watt,.1,'ffc47c')
b.draw('Latarnie',0,0,0)


def reflektor(name, von, to, watt, size=.3, tint='ffcf9c'):
    lamp(name,xyz(*von),watt,size,tint,xyz(*to))


z = ziemia(*KOPIEC)
for von,to,watt in (((-3.9,-4.6,z-.3),(-1.6,.4,z+5.2),95.),((2.2,-4.7,z-.3),(-.4,.2,z+6.),95.),((-2.9,-9.2,ziemia(-2.9,-9.2)+.7),(-1.2,-.4,z+8.4),170.),((4.8,4.4,z+.1),(.8,2.4,z+5.),44.)):
    reflektor('Wiatrak • Reflektor',von,to,watt)
for x,d,turn,k,*_ in KOZLAKI:
    z = ziemia(x,d)
    reflektor('Koźlak • Reflektor',(x-1.9,d-3.4,z+.45),(x,d,z+2.6),42.)
    reflektor('Koźlak • Reflektor',(x+2.,d-3.2,z+.45),(x,d,z+2.8),30.)
z = ziemia(5.7,13.2)
for x in (3.4,7.8):
    reflektor('Dwór • Reflektor',(x,9.4,z+.45),(x+.3*(5.7-x),11.8,z+1.3),24.)
reflektor('Młyn • Reflektor',(6.4,-3.6,WODA+.2),(7.6,-.6,1.4),30.)
reflektor('Młyn • Reflektor',(12.4,-2.2,WODA+1.1),(9.6,-.6,2.),20.)
reflektor('Wieża • Reflektor',(14.4,-10.2,ziemia(14.4,-10.2)+.6),(15.9,-7.6,3.2),24.)

# --- The town's own buildings ---------------------------------------------------------------------------------------------------------

group('30  •  Miasto')
for name,tone,shade in (('Mur ceglany','a8543a','7e3b2a'), ('Mur gotycki','95482f','6c3323'), ('Kamień jasny','e6dcc6','c4b9a2'), ('Łupek','5c6168','41464d'), ('Dachówka','ad5336','7e3a28'), ('Blacha','8fa29a','6c7f78'),
                        ('Tynk kremowy','f2e4c2','d8c69f'), ('Tynk piaskowy','e8c896','c9a570'), ('Beton','cfcac0','aaa59b')):
    surface(name,tone,.82,texture=(shade,(2.4,2.4,2.8),.008))
surface('Okno ciemne','2c3743',.3,.1)


def ostroluk(f, u, z, w, h, m='Okno ciemne', y=-.08, rama=None):
    """A pointed opening on a wall."""
    if rama:
        ostroluk(f,u,z-.3,w+.9,h+.8,rama,y+.04)
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h-.85*w),(u+.3*w,y,z+h-.32*w),(u,y,z+h),(u-.3*w,y,z+h-.32*w),(u-w/2,y,z+h-.85*w)],m)


def pinakiel(q, u, v, z, w, h, m='Kamień jasny'):
    q.block(u,v,z+.2*h,w,w,.4*h,m)
    lathe(q,u,v,[(z+.4*h,.72*w),(z+h,.05)],m,4,pi/4)


def katedra():
    """The cathedral, in metres: two brick towers of 72 m in front of a long nave."""
    b = city_parts()
    L, v0, mur = 62., -31., 'Mur ceglany'
    n = Uklad(b,0,3.,0,0.)
    n.block(0,0,5.5,23.,L-8,11.,mur)
    dach_dwuspadowy(n,11.6,L-6,22.,32.,'Łupek',mur,22.,over=.6,front=.2,t=.4)
    n.block(0,0,16.,11.5,L-6.2,12.,mur)
    for s in (-1,1):
        rows = [(s*12.1,-27.,11.),(s*12.1,27.,11.),(s*5.7,27.,15.4),(s*5.7,-27.,15.4)]
        plyta(n,rows if s > 0 else rows[::-1],.5,'Łupek')
        w1, w2 = Uklad(n,s*11.5,0,0,s*pi/2), Uklad(n,s*5.75,0,0,s*pi/2)
        for i in range(7):
            u = s*(-22.+6.6*i)
            ostroluk(w1,u,3.,2.,6.4,rama='Kamień jasny')
            ostroluk(w2,u,16.4,1.9,4.8,rama='Kamień jasny')
            w1.block(u+s*3.3,-.9,5.4,1.1,1.9,10.8,mur)
            w1.block(u+s*3.3,-.9,11.,1.4,2.3,.5,'Kamień jasny')
            w2.block(u+s*3.3,-.35,18.4,.8,.8,7.2,mur)
    t = Uklad(b,0,13.,0,pi/2)                               # the transept
    t.block(0,0,11.,12.4,35.,22.,mur)
    dach_dwuspadowy(t,12.4,35.,22.,32.,'Łupek',mur,22.,over=.6,front=.3,t=.4)
    for s in (0,pi):
        f = Uklad(b,17.5 if s == 0 else -17.5,13.,0,pi/2 if s == 0 else -pi/2)
        ostroluk(f,0,9.,5.2,13.,rama='Kamień jasny')
        for u in (-5.6,5.6):
            f.block(u,-.7,11.,1.3,1.5,22.,mur)
            pinakiel(f,u,-.7,22.,1.5,8.,mur)
    lathe(b,0,30.,[(0,5.9),(21.,5.9)],mur,10)               # the choir
    lathe(b,0,30.,[(21.,6.6),(31.6,.3)],'Łupek',10)
    lathe(b,0,13.,[(30.,1.5),(37.,1.4),(37.2,1.9),(50.,.05)],'Blacha',8)
    f = Uklad(b,0,v0+1.,0,0.)                               # the west front
    f.block(0,2.,14.,9.6,4.,28.,mur)
    polygon(f,[(-5.,28.),(5.,28.),(0,38.)],0.,2.4,mur)
    for s in (-1,1):
        belka(f,(s*5.,-.1,28.),(0,-.1,38.2),.8,.6,'Kamień jasny')
    ostroluk(f,0,.2,5.4,9.6,'Drzwi',rama='Kamień jasny')
    ostroluk(f,0,12.5,5.,13.,rama='Kamień jasny')
    f.block(0,-.2,11.2,9.6,.6,.6,'Kamień jasny')
    pinakiel(f,0,.6,37.6,.9,5.)
    for s in (-1,1):
        q = Uklad(b,s*9.2,v0+4.6,0,0.)
        frieze(q,0,0,[(0,9.4,9.4),(14.,9.2,9.2),(14.3,8.7,8.7),(28.,8.6,8.6),(28.3,8.2,8.2),(43.,8.1,8.1)],mur)
        for z in (14.1,28.1,42.8):
            q.block(0,0,z,9.5 if z < 20 else 9.,9.5 if z < 20 else 9.,.5,'Kamień jasny')
        for a in (-1,1):
            for e in (-1,1):
                q.block(a*4.4,e*4.4,17.,1.5,1.5,34.,mur)
                frieze(q,a*4.4,e*4.4,[(34.,1.7,1.7),(35.6,.9,.9)],'Kamień jasny')
                pinakiel(q,a*3.6,e*3.6,43.,1.5,10.,mur)
        for i in range(4):
            g = Uklad(q,0,0,0,i*pi/2)
            h = Uklad(g,0,-4.32,0,0.)
            ostroluk(h,0,3.,1.8,6.5,y=-.42,rama='Kamień jasny')
            for u in (-1.8,1.8):
                ostroluk(h,u,17.6,1.3,7.6)
                ostroluk(h,u*.95,30.4,1.9,10.6,y=.1,rama='Kamień jasny')
            polygon(h,[(-3.1,43.),(3.1,43.),(0,50.)],.25,.7,mur)
            for a in (-1,1):
                belka(h,(a*3.1,.2,43.),(0,.2,50.2),.45,.4,'Kamień jasny')
            h.face([(1.15*cos(e),.18,45.6+1.15*sin(e)) for e in [j*tau/10 for j in range(10)]],'Kamień jasny')
        lathe(q,0,0,[(42.6,4.2),(70.6,.2)],mur,8,pi/8)
        for z in (51.,57.5,63.):
            r_ = lerp(4.2,.2,(z-42.6)/28.)+.12
            lathe(q,0,0,[(z,r_),(z+.7,r_-.1)],'Kamień jasny',8,pi/8)
        b.vertical(s*9.2,v0+4.6,70.,73.6,.16,'Złoto',.1,5)
        q.block(0,0,72.6,1.3,.22,.22,'Złoto')
    return b


def swiety_waclaw():
    """St Wenceslas: a brick nave under a steep tiled roof, a stepped gable and a small turret."""
    b = city_parts()
    q, mur = Uklad(b,0,0,0,0.), 'Mur gotycki'
    q.block(0,0,5.6,13.,27.,11.2,mur)
    dach_dwuspadowy(q,13.,26.6,11.,23.,'Dachówka',mur,10.6,over=.6,front=-.5,t=.4)
    f = Uklad(b,0,-13.5,0,0.)
    for i in range(5):                                      # the stepped gable with its blind arches
        w, z = 13.6-2.7*i, 11.2+2.75*i
        f.block(0,.5,z+1.3,w,1.2,2.75,mur)
        for s in (-1,1):
            f.block(s*(w/2-.4),.5,z+2.95,1.,1.5,.5,'Dachówka')
    for u,z,h in ((-3.9,12.,4.),(-1.3,12.,9.6),(1.3,12.,9.6),(3.9,12.,4.)):
        ostroluk(f,u,z,1.4,h,'Tynk piaskowy',y=-.16)
    ostroluk(f,0,.2,2.8,5.2,'Drzwi',rama='Kamień jasny')
    ostroluk(f,0,6.4,1.8,4.,rama='Kamień jasny')
    for s in (-1,1):
        w = Uklad(b,s*6.5,0,0,s*pi/2)
        for i in range(4):
            u = -10.+6.7*i
            ostroluk(w,u*s,3.6,1.6,5.8,rama='Tynk piaskowy')
            w.block((u+3.35)*s if i < 3 else 13.*s,-.7,4.,1.2,1.7,8.,mur)
        f.block(s*6.6,-.5,4.6,1.3,1.6,9.2,mur)
    q.block(0,18.,4.6,9.6,11.,9.2,mur)
    dach_dwuspadowy(Uklad(q,0,18.,0,0.),9.6,11.,9.,17.6,'Dachówka',mur,8.8,over=.5,front=.2,t=.4)
    lathe(b,0,23.4,[(0,4.6),(9.,4.6)],mur,8)
    lathe(b,0,23.4,[(9.,5.2),(17.,.2)],'Dachówka',8)
    q.block(0,2.,23.6,1.9,1.9,3.4,mur)
    lathe(b,0,2.,[(25.2,1.6),(26.4,1.2),(33.,.06)],'Blacha',8)
    return b


def okna_rzedem(f, us, z, w, h, m='Okno ciemne', rama='Kamień jasny'):
    for u in us:
        f.block(u,-.06,z+h/2,w+.7,.24,h+.7,rama)
        f.face([(u-w/2,-.32,z),(u+w/2,-.32,z),(u+w/2,-.32,z+h),(u-w/2,-.32,z+h)],m)


def ratusz():
    """The town hall: three storeys of pale render and a clock tower that is drawn taller than its 22 metres."""
    b = city_parts()
    q, w, l = Uklad(b,0,0,0,0.), 38., 20.
    q.block(0,0,2.4,w+.6,l+.6,4.8,'Tynk piaskowy')
    q.block(0,0,9.2,w,l,9.2,'Tynk kremowy')
    for z,o in ((4.9,1.1),(9.3,.5),(13.9,1.6)):
        q.block(0,0,z,w+o,l+o,.5,'Kamień jasny')
    frieze(q,0,0,[(14.1,w+1.6,l+1.6),(18.6,w-15.,.6)],'Blacha')
    for i,f in enumerate(strony(q,w+.6,l+.6)):
        us = [-16.2,-12.,-7.8,7.8,12.,16.2] if i%2 == 0 else [-6.4,-2.1,2.1,6.4]
        for u in us:
            f.block(u,-.04,1.9,2.3,.2,3.4,'Okno ciemne')
            f.block(u,-.04,3.7,1.5,.2,.8,'Okno ciemne')
        okna_rzedem(Uklad(f,0,.3,0,0.),us,5.9,1.5,2.5)
        okna_rzedem(Uklad(f,0,.3,0,0.),us,10.3,1.4,2.2)
    t = Uklad(b,0,-9.6,0,0.)
    frieze(t,0,0,[(0,9.2,7.),(20.,8.8,6.8)],'Tynk kremowy')
    for z in (4.9,9.3,14.,20.2,26.6):
        t.block(0,0,z,9.8,7.8,.6,'Kamień jasny')
    frieze(t,0,0,[(20.4,7.6,6.4),(26.6,7.4,6.2)],'Tynk kremowy')
    frieze(t,0,0,[(26.9,9.2,7.6),(29.4,3.2,2.8),(31.,2.4,2.2),(33.6,.1,.1)],'Blacha')
    b.vertical(0,-9.6,33.,38.,.14,'Złoto',.08,5)
    for i,g in enumerate(strony(t,8.8,6.8)):
        g.block(0,-.1,7.2,3.6,.2,2.8,'Okno ciemne')
        g.block(0,-.1,11.8,2.,.2,2.6,'Okno ciemne')
        for u in (-1.9,0,1.9):
            g.block(u,.05,17.2,1.2,.2,3.4,'Okno ciemne')
        c = Uklad(g,0,.2 if i%2 == 0 else .6,23.5,0.)
        c.face([(2.2*cos(e),-.16,2.2*sin(e)) for e in [j*tau/16 for j in range(16)]],'Czerń')
        c.face([(1.9*cos(e),-.24,1.9*sin(e)) for e in [j*tau/16 for j in range(16)]],'Biel')
        c.block(0,-.3,.6,.3,.08,1.5,'Czerń')
        c.block(.5,-.3,0,1.1,.08,.3,'Czerń')
    t.block(0,-3.6,2.,3.2,.3,4.,'Drzwi')
    return b


def palac():
    """Corazzi's palace: three classical storeys, a portico over an arcade, and wings that step forward."""
    b = city_parts()
    q, w, l = Uklad(b,0,0,0,0.), 54., 15.
    q.block(0,0,2.6,w+.4,l+.4,5.2,'Kamień jasny')
    q.block(0,0,10.2,w,l,10.,'Tynk kremowy')
    frieze(q,0,0,[(16.,w+1.,l+1.),(19.4,w-14.,.8)],'Blacha')
    for s in (-1,1):
        e = Uklad(b,s*22.4,-1.6,0,0.)
        e.block(0,0,2.6,12.4,l+1.4,5.2,'Kamień jasny')
        e.block(0,0,10.2,12.,l+1.,10.,'Tynk kremowy')
        for u in (-5.6,-1.9,1.9,5.6):
            e.block(u,-l/2-.6,10.2,.9,.5,9.6,'Biel')
        f = Uklad(e,0,-l/2-.5,0,0.)
        okna_rzedem(f,(-3.8,0,3.8),6.3,1.6,3.4)
        okna_rzedem(f,(-3.8,0,3.8),11.8,1.5,2.4)
        okna_rzedem(Uklad(f,0,-.1,0,0.),(-3.8,0,3.8),1.,1.6,2.8)
        e.block(0,0,15.4,13.4,l+2.4,.9,'Biel')
        frieze(e,0,0,[(15.8,13.4,l+2.4),(19.,.6,l-10.)],'Blacha')
    f = Uklad(b,0,-l/2,0,0.)
    us = [s*(11.4+3.6*i) for i in range(2) for s in (-1,1)]
    okna_rzedem(f,us,6.3,1.6,3.4)
    okna_rzedem(f,us,11.8,1.5,2.4)
    okna_rzedem(Uklad(f,0,-.2,0,0.),us,1.,1.6,2.8)
    q.block(0,0,5.3,w+1.,l+1.,.5,'Biel')
    q.block(0,0,15.4,w+1.4,l+1.4,.9,'Biel')
    for s in (-1,1):
        g = strony(q,w,l)[1 if s > 0 else 3]
        okna_rzedem(g,(-4.,0,4.),6.3,1.6,3.4)
        okna_rzedem(g,(-4.,0,4.),11.8,1.5,2.4)
    # The portico.
    p = Uklad(b,0,-l/2-2.6,0,0.)
    p.block(0,0,2.6,19.,5.2,5.2,'Kamień jasny')
    for u in (-7.,-3.5,0,3.5,7.):
        p.block(u,-2.62,2.,2.2,.12,3.6,'Okno ciemne')
    for u in (-8.4,-5.04,-1.68,1.68,5.04,8.4):
        lathe(p,u,-1.9,[(5.2,.85),(5.6,.75),(6.,.66),(13.6,.55),(14.,.8),(14.4,.9)],'Biel',10)
    p.block(0,0,15.,19.4,5.8,1.3,'Biel')
    polygon(p,[(-9.9,15.7),(9.9,15.7),(0,20.4)],-2.9,1.,'Tynk kremowy')
    for s in (-1,1):
        belka(p,(s*10.,-3.1,15.8),(0,-3.1,20.7),.7,.7,'Biel')
        rows = [(s*10.2,-3.3,15.8),(s*10.2,9.,15.8),(0,9.,20.9),(0,-3.3,20.9)]
        plyta(p,rows if s > 0 else rows[::-1],.3,'Blacha')
    okna_rzedem(f,(-6.7,-3.36,0,3.36,6.7),6.4,1.7,3.6)
    okna_rzedem(f,(-6.7,-3.36,0,3.36,6.7),11.6,1.5,2.2)
    return b


def fabryka(naw=5):
    """A works hall with a saw-tooth roof, and an office in front."""
    b = city_parts()
    q = Uklad(b,0,0,0,0.)
    w = 10.*naw
    q.block(0,0,4.,w,34.,8.,'Mur gotycki')
    for i in range(naw):
        u = -w/2+10.*i
        q.add([(u,-17,8),(u+10,-17,8),(u+2,-17,13),(u,17,8),(u+10,17,8),(u+2,17,13)],[(0,1,2),(4,3,5),(1,4,5,2)],'Blacha')
        q.face([(u,17,8),(u,-17,8),(u+2,-17,13),(u+2,17,13)],'Okno ciemne')
    f = Uklad(b,0,-17,0,0.)
    for i in range(3*naw):
        f.block(-w/2+(i+.5)*10/3,-.1,3.6,1.9,.3,4.6,'Okno ciemne')
    return b


town = bd.City('Radom',642,near=MIASTO,far=98.,top=.4185,level=ziemia(0.,MIASTO)-.05,turn=.24,shrink=.5,cell=(6.8,5.6),storey=.33,pitch=.28,street=.42,haze=(.1,.42),paint=76.)
KAT, WAC, RAT, PAL = town.spot(4.47,.4365), town.spot(-5.15,.4385), town.spot(-4.2,.4315), town.spot(2.52,.4365)
town.put(katedra(),*KAT,-.68,name='Katedra',flood=.42,scale=.074)
town.put(palac(),*PAL,.12,name='Pałac Corazziego',flood=.42,scale=.058)
town.put(swiety_waclaw(),*WAC,-.72,name='Święty Wacław',flood=.4,scale=.074)
town.put(ratusz(),*RAT,.16,name='Ratusz',flood=.42,scale=.062)
for u,top,h,steam in ((-12.4,.4475,3.3,0.),(-11.7,.4465,2.6,0.),(11.,.4405,3.5,0.)):
    town.put(bd.chimney(h,r=.12,tone='b5694c',bands='f0e4d2',steam=steam),*town.spot(u,top),0.,name='Komin fabryczny')
town.put(fabryka(5),*town.spot(-13.4,.4535),.2,name='Fabryka',scale=.055)
town.put(fabryka(4),*town.spot(10.4,.4455),.3,name='Zakłady',scale=.05)
for p,wide in ((KAT,2.9),(PAL,3.3),(WAC,3.2),(RAT,2.)):        # greens in front keep the view free
    town.reserve(p[0]-.25,p[1]-6.6,wide,11.,0.)

# The airport on the right, with its display jets on the apron.
LOT = town.spot(16.2,.4415)
beton, trawnik = bd._matter('b9b6af',town.haze,town.sky,shade=.9,grain=.6), bd._matter('97a566',town.haze,town.sky,shade=.8)


def plaszczyzna(name, x0, d0, x1, d1, m, lift=.03, step=1.1):
    """Paving that follows the slope of the town. Its edges dip into the ground, so that no gap shows below them."""
    us, vs = ([a-.3]+pasy(a,e,step)+[e+.3] for a,e in ((x0,x1),(d0,d1)))
    mesh(name,[xyz(u,v,town.ground(u,v)+(lift if x0 <= u <= x1 and d0 <= v <= d1 else -.08)) for v in vs for u in us],
         [(j*len(us)+i,j*len(us)+i+1,(j+1)*len(us)+i+1,(j+1)*len(us)+i) for j in range(len(vs)-1) for i in range(len(us)-1)],m,True)


lx, ld = LOT
plaszczyzna('Lotnisko • trawa',lx-7.6,ld-4.6,lx+17.,ld+12.6,trawnik,.02)
plaszczyzna('Lotnisko • płyta',lx-5.4,ld-3.4,lx+9.4,ld+2.6,beton,.045)
plaszczyzna('Lotnisko • pas',lx-7.4,ld+7.6,lx+17.,ld+9.4,beton,.045)
town.reserve(lx+4.7,ld+4.,24.6,17.2,0.)


def odrzutowiec():
    """A display jet, eleven metres long, nose towards the front, white over red."""
    b = city_parts()
    q = Uklad(b,0,0,0,0.)
    q.tube((0,-5.6,1.5),(0,-3.6,1.7),.12,'Czerwień',.62,8)
    q.tube((0,-3.6,1.7),(0,2.6,1.7),.62,'Biel',.6,8)
    q.tube((0,2.6,1.7),(0,5.4,1.9),.6,'Czerwień',.3,8)
    lathe(Uklad(q,0,-1.9,0,0.),0,0,[(2.1,.5),(2.6,.34),(2.75,.05)],'Okno ciemne',8,stretch=2.6)
    for s in (-1,1):
        for rows,m in (([(s*.5,-1.6,1.5),(s*3.,-.2,1.55),(s*3.,1.3,1.55),(s*.5,1.5,1.5)],'Biel'),([(s*3.,-.2,1.55),(s*5.1,.8,1.6),(s*5.1,1.6,1.6),(s*3.,1.3,1.55)],'Czerwień'),([(s*.2,3.9,2.3),(s*2.,4.7,2.3),(s*2.,5.5,2.3),(s*.2,5.3,2.3)],'Czerwień')):
            plyta(q,rows if s > 0 else rows[::-1],.16,m)
        belka(q,(s*1.3,.4,0.),(s*1.2,.4,1.5),.2,.2,'Żelazo')
    polygon(Uklad(q,0,0,0,pi/2),[(2.6,2.),(5.3,2.),(5.7,4.3),(4.6,4.3)],-.08,.16,'Czerwień')
    belka(q,(0,-3.4,0.),(0,-3.4,1.3),.18,.18,'Żelazo')
    return b


def terminal():
    b = city_parts()
    q = Uklad(b,0,0,0,0.)
    q.block(0,0,4.5,70.,24.,9.,'Beton')
    q.block(0,-12.1,4.4,66.,.3,6.6,'Okno ciemne')
    for i in range(12):
        q.block(-33.+6.*i,-12.4,4.4,.5,.4,6.8,'Biel')
    frieze(q,0,-1.,[(9.,76.,30.),(10.4,76.,30.)],'Biel')
    lathe(q,46.,2.,[(0,3.2),(20.,2.6),(21.,4.6),(24.6,5.2),(25.2,3.),(26.,.3)],'Beton',10)
    lathe(q,46.,2.,[(21.4,4.9),(24.2,5.4)],'Okno ciemne',10)
    return b


town.put(terminal(),lx+3.4,ld+4.6,.06,name='Lotnisko • terminal',flood=.3,scale=.05)
for i in range(7):
    x, d = lx-4.3+1.55*i, ld-1.2+.28*(i%2)
    bd.put(odrzutowiec(),'Lotnisko • odrzutowiec',x,d,town.ground(x,d)+.05,.42,haze=town.air(d)*.7,scale=.105)


def dzielnica(x, d):
    if x > lx-7. and d < ld:
        return 'field'
    if d < 41.:
        return 'villas'
    if abs(x-RAT[0]) < 8. and d < 66.:
        return 'old'
    if abs(x-PAL[0]-3.) < 8. and d < 72.:
        return 'quarter'
    if x < -11. and d < 62. or x > 11. and 46. < d < 60.:
        return 'industry' if los.random() < .5 else 'estate'
    return 'estate' if d > 62. or abs(x) > 14. else 'quarter'


for (x,d),o in ((WAC,(-.9,-3.6)),(WAC,(1.4,-3.)),(RAT,(1.2,-2.6)),(PAL,(-1.2,-2.6)),(PAL,(1.2,-2.8)),(KAT,(-2.2,-3.4))):
    lamp('Plac • Latarnia',xyz(x+o[0],d+o[1],town.ground(x+o[0],d+o[1])+.8),13.,.3,'ffb469')
town.fill(kinds=dzielnica,lit=.32,lamps=5,apron=.4,slabs=(4,5,5,6),leafy=1.5)
town.stats()

group('31  •  Horyzont')
bd.plain('Równina Radomska',643,near=94.,far=150.,level=town.base(94.)-.05,top=.4075,haze=(.3,.5),woods=.34,villages=.05,cell=(15.,9.),paint=60.)
puszcza = bd.hills('Puszcza Kozienicka',[(-34,.95),(-26,1.12),(-20,1.),(-13,1.16),(-8,1.02),(-2,1.1),(4,.98),(9,1.12),(14,.96),(22,1.14),(34,.9)],d=176.,foot=.408,haze=.42,seed=8)
for u,h in ((-8.72,2.45),(-8.16,2.2)):                          # the power station at Kozienice
    x, z = lens.at(u,.3945,182.)
    k = lens.scale(182.)
    bd.put(bd.chimney(h/k,r=.05*h/k,tone='d9d3ca',bands='c8483a'),'Elektrownia Kozienice',x,182.,z,0.,haze=.46,paint=True)
    bd.plume('Elektrownia Kozienice',x,182.,z+.985*h/k,1.7/k,mouth=.05/k,lean=1.05,wide=.13,haze=.44,seed=3+round(-u),paint=True)

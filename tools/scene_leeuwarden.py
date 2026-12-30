"""Leeuwarden. The Eleven Cities Tour on the frozen town canal below the leaning Oldehove, looking south-south-east (160 degrees).

The camera hangs some 600 m north of the tower. From there the Great Church and the spire of Saint Boniface stand at 139 degrees,
the weigh house at 156, the office tower at 172 and the Oldehove at 183. This order from left to right is kept, the angles are
pressed together. North faces look at the viewer, west faces to the right, so the low sun of a January evening (south-west, on the
right) warms the west side of the tower. The dawn stands mirrored.

Moved or invented: the side water in front (like the Ee, on which the tour runs both ways), the canal that leads straight to the
weigh house, the chancery beside it, the bridge, every single house, the stalls, the barge, the course and all that happens on it.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

from city_kit import city_bond, city_pantiles, city_parts
from country_homes import Frame as Assen, _box, _parts, finish, leaf
from hillside import aim_camera, color, focus, key, lamp, lighting, moments

helling, doel = 13., 4.5
aim_camera(xyz(0.,-focus*cos(radians(helling)),doel+focus*sin(radians(helling))),helling,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,doel))

import backdrop as bd                    # reads the camera

bd.air(day='c3d3e8',evening='bcadc4',dawn='c5b1c8')   # pale air over so much snow

S_ = S
lens = bd.Lens()
IJS = -.42                               # how far the ice lies below the streets
grond = lens.recede(20.,0.,190.,.402)
TX, TD, TH, SCHEEF = 4.3, .6, 10.5, .66  # the Oldehove: place, height and how far its top hangs over
GX = -1.9                                # middle of the canal that runs into the town


def ijs(d):
    return grond(d)+IJS


def maat(d):
    """Scale of people and things: the ice is drawn with a strong perspective, 1 for a grown skater at d = -41."""
    return .3+.0169*-d if d < 0. else max(.17,.3*exp(-.013*d))


def reeks(a, b, stap):
    return [float(v) for v in np.arange(a,b,stap)]


def glad(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def plek(u, v, z=IJS):
    """The place (x, d) on a level that shows at u and v in the frame."""
    a, b = -90., 60.
    for _ in range(40):
        d = .5*(a+b)
        a, b = (d,b) if lens.see(0.,d,z)[1] > v else (a,d)
    return u/lens.scale(d,z), d


# --- Finishes --------------------------------------------------------------------------------------

WIT = dict(night=.92,dawn=.88,day=.62,evening=.84,dusk=.92)      # snow would burn out at noon


def dagkleur(g, tone, deel=WIT, koel=(.86,1.,.96)):
    """A colour that follows the hours."""
    out = g.node('RGB').outputs[0]
    for frame,phase in moments:
        c = color(tone,deel[phase])
        key(out,'default_value',(*(a*b for a,b in zip(c,koel)),1.) if phase == 'night' else c,frame)
    return out


def etmaal(name, deel=WIT):
    """Scale a finished material through the day."""
    g = bd._Graph(material(name))
    base = g.bs.inputs['Base Color']
    now = base.links[0].from_socket if base.is_linked else tuple(base.default_value)
    g.set(base,g.blend(1.,now,dagkleur(g,'ffffff',deel),'MULTIPLY'))
    return name


def gloed(name, tone, licht, kracht, deel=None, shade=None, rough=.3):
    """A surface with a light of its own. deel is its strength through the hours."""
    bs = surface(name,tone,rough,0.,shade and (shade,(5.,5.,3.),.002)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(licht)
    deel = deel or dict(night=1.1,dusk=.95,evening=.42,dawn=.4,day=.02)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',kracht*deel[phase],frame)
    return name


def sneeuw_op(name, dekking, schaal=1.5, rek=(1.,1.,.7), dik=.03):
    """Snow in patches on a roof: dekking is the share it covers. The tiles show through where it slid off."""
    g = bd._Graph(material(name))
    base = g.bs.inputs['Base Color']
    n = g.noise(schaal,5.,rek)
    lap = g.node('MapRange',n,.5-.42*(dekking-.5)-.02,.5-.42*(dekking-.5)+.02,0.,1.).outputs[0]
    wit = g.blend(g.node('MapRange',g.noise(3.*schaal,3.),.3,.7,0.,1.).outputs[0],dagkleur(g,'d3ddeb'),dagkleur(g,'eef2f8'))
    g.set(base,g.blend(lap,base.links[0].from_socket if base.is_linked else tuple(base.default_value),wit))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .7, dik
    g.set(bump.inputs['Height'],lap)
    if g.bs.inputs['Normal'].is_linked:         # only a hint of the tiles is left under the snow
        vlak = g.node('NewGeometry').outputs['True Normal']
        g.set(bump.inputs['Normal'],g.node('VectorMath',g.blend(g.math('MULTIPLY',lap,.84),g.bs.inputs['Normal'].links[0].from_socket,vlak),operation='NORMALIZE').outputs[0])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    return name


for name,tone,shade in (('Sneeuw','e8edf6','d3dcea'), ('Daksneeuw','edf1f8','d9e1ee'), ('Stuifsneeuw','e4eaf4','c9d4e5')):
    etmaal(surface(name,tone,.66,texture=(shade,(1.4,1.4,1.4),.03)).name)
for name,tone,shade in (
        ('Zandsteen','d8cbae','b8a887'), ('Hardsteen','9a9da0','72767b'), ('Pleister','e6ddcb','cabfa9'), ('Pleister geel','e3cd9d','c3a874'), ('Klinker','8d766a','6a564d'),
        ('Eikenhout','7a5a40','553c2a'), ('Planken','a58a66','7c6345'), ('Teerhout','37302d','25201f'), ('Schors','6a5d54','453b37'), ('Twijg','8b8391','615a69'),
        ('Stro','d9b765','a9853d'), ('Stro licht','e8cd85','b9964c'), ('Riet','c3a468','8f7443'), ('Zeildoek','7d4433','572d24')):
    surface(name,tone,.82,texture=(shade,(2.4,2.6,3.),.012))
for name,tone,shade in (('Steen rood','a4553f','743629'), ('Steen bruin','8a5a46','5f3b2e'), ('Steen donker','74463a','4d2d27'),
                        ('Steen geel','c09a68','95734a'), ('Steen roze','b87a63','8c5747'), ('Kaaisteen','7c5a4c','553d35'), ('Kerksteen','9f5f47','713f31')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,3.),.014)),course=.075)


def oude_steen(name, tonen):
    """Five centuries of weather on yellow brick: pale and dark patches, streaks, and thin courses."""
    g = bd._Graph(surface(name,tonen[1],.86))
    def ramp(v, a, b, c=0., e=1.):
        return g.node('MapRange',v,a,b,c,e).outputs[0]
    hoog = g.node('SeparateXYZ',g.node('NewGeometry').outputs['Position']).outputs[2]
    laag = g.math('SINE',g.math('MULTIPLY',hoog,2*pi/.062))
    ton = g.blend(ramp(g.noise(1.05,5.,(1.,1.,.6)),.34,.66),color(tonen[0]),color(tonen[1]))
    ton = g.blend(ramp(g.noise(9.,3.,(1.,1.,2.4)),.42,.72,0.,.6),ton,color(tonen[2]))
    ton = g.blend(ramp(g.noise(3.2,4.,(1.,1.,.16)),.58,.78,0.,.34),ton,color(tonen[3]))
    ton = g.blend(ramp(laag,.1,1.,0.,.16),ton,color(tonen[3]))
    g.set(g.bs.inputs['Base Color'],ton)
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .5, .012
    g.set(bump.inputs['Height'],g.math('ADD',g.noise(9.,3.,(1.,1.,2.4)),g.math('MULTIPLY',laag,-.25)))
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


oude_steen('Oude steen',('93704a','ae8c5e','c4a87b','644b32'))
oude_steen('Oude steen diep',('6f5539','85694a','98805a','493827'))
for i,(tone,shade,deel) in enumerate((('c9653c','96452a',.8), ('b9573a','843a29',.72), ('d0744a','9c5033',.86), ('5a5d68','3c3f49',.78), ('a94f38','783326',.9))):
    sneeuw_op(city_pantiles('Pannen %d'%i,tone,shade,rib=.085,course=.05),deel)
sneeuw_op(city_bond(surface('Leien','566273',.62,texture=('3b4554',(1.4,1.6,2.2),.012)),course=.07).name,.7,1.1)
sneeuw_op(city_bond(surface('Leien steil','4c5868',.6,texture=('333d4b',(1.4,1.6,2.2),.01)),course=.09).name,.16,2.2)
for name,tone,rough,metal in (
        ('Wit','f1ede3',.6,0.), ('Crème','eadfc6',.7,0.), ('Grachtengroen','2c4b3d',.5,0.), ('Donkerblauw','28405f',.5,0.), ('Donkerrood','6e2a28',.5,0.), ('Zwart','26272b',.6,0.),
        ('IJzer','33373d',.45,.4), ('Staal','aeb8c2',.3,.7), ('Lood','6d7783',.5,.3), ('Goud','e2b04c',.3,.7), ('Koper','c98f3c',.28,.75), ('Galmgat','3b3230',.8,0.), ('Glas donker','2b323c',.25,.2),
        ('Fries blauw','2c58a0',.62,0.), ('Fries wit','f4f3ee',.62,0.), ('Pompeblad','d3242e',.6,0.),
        ('Huid','dba380',.6,0.), ('Huid koud','e0977f',.6,0.), ('Leer','4a342a',.6,0.), ('Zeil','f2e6cf',.75,0.), ('Touw','a38f6d',.8,0.), ('Soep','8a8f3c',.4,0.), ('Chocola','5b3527',.4,0.)):
    surface(name,tone,rough,metal)
KLEUREN = ('Jas rood','c8352c'), ('Jas oranje','ec7420'), ('Jas geel','eab52e'), ('Jas blauw','2f66a8'), ('Jas marine','28395a'), ('Jas groen','3a7a55'), ('Jas turkoois','2f9aa0'), ('Jas paars','6f4a86'), ('Jas grijs','767d88'), ('Jas bruin','6d4c39'), ('Jas roze','d9607f'), ('Jas wit','eceae4'), ('Jas zwart','2a2b30')
for name,tone in KLEUREN:
    surface(name,tone,.62)
JASSEN = [n for n,_ in KLEUREN]
MUTSEN = 'Jas oranje', 'Jas rood', 'Jas geel', 'Jas turkoois', 'Jas oranje', 'Jas blauw', 'Jas wit', 'Jas roze', 'Jas groen'
BROEKEN = 'Jas zwart', 'Jas marine', 'Jas zwart', 'Jas grijs', 'Jas zwart'
RUIT = [gloed('Ruit %d'%i,tone,licht,kracht,None,shade) for i,(tone,shade,licht,kracht) in enumerate((
    ('4b6076','2c3a4b','c98f58',.03), ('596672','323a48','d59a5c',.06), ('4a4a50','27262d','ffbb6b',1.5), ('58483d','2f2724','ff9f43',1.25), ('57524d','2c2a2f','ffd193',2.)))]
gloed('Kerkruit','56606c','ffb35a',.9,dict(night=1.1,dusk=.7,evening=.17,dawn=.15,day=.0),'30363f')
gloed('Lantaarn','ffd596','ffb562',5.5)
gloed('Lampion','ffcf7a','ffae4a',3.4)
gloed('Vuur','ff9b3c','ff6a1c',6.,dict(night=1.1,dusk=1.,evening=.8,dawn=.8,day=.6))
gloed('Hoofdlamp','efece0','fff0cc',9.,dict(night=1.1,dusk=.8,evening=.02,dawn=.6,day=.0))


def ruit(rng, warm=.45):
    return RUIT[rng.choice((2,3,3,4)) if rng.random() < warm else rng.choice((0,0,1))]


# --- Small helpers ---------------------------------------------------------------------------------

class Frame(Assen):
    """Axes as in country_homes. Poles, limbs and heads remember that they are round."""
    def _rond(self, n, van, eind):
        if n > 4:
            self.parts.__dict__.setdefault('rond',[]).extend(range(van,eind))

    def child(self, *plaats, **meer):
        other = super().child(*plaats,**meer)
        other.__class__ = self.__class__
        return other

    def tube(self, a, b, radius, mat, end=None, n=7):
        van = len(self.parts.faces)
        super().tube(a,b,radius,mat,end,n)
        self._rond(n,van,van+n)

    def lump(self, x, d, z, rx, rd, rz, mat, rng=None, n=7, bands=3):
        van = len(self.parts.faces)
        super().lump(x,d,z,rx,rd,rz,mat,rng,n,bands)
        self._rond(n,van,len(self.parts.faces))


def klaar():
    """Draw every batch, with a smooth skin on what is round."""
    glad_ = {naam:p.rond for naam,p in _parts.items() if hasattr(p,'rond')}
    finish()
    for naam,vlakken in glad_.items():
        if (ob := bpy.data.objects.get(naam)):
            zacht = np.zeros(len(ob.data.polygons),bool)
            zacht[vlakken] = True
            ob.data.polygons.foreach_set('use_smooth',zacht)


def vlakje(f, x, y, z, w, h, mat):
    """An upright panel around (x, z) that looks to the front."""
    f.face([(x+i*w*.5,y,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def ringen(f, rijen, mat, n=4, fase=None, dicht=True, x=0., y=0.):
    """Regular polygons stacked at (height, half width)."""
    fase, k = pi/n if fase is None else fase, 1./cos(pi/n)
    om = [(k*cos(fase+2*pi*i/n),k*sin(fase+2*pi*i/n)) for i in range(n)]
    m, van = len(rijen), len(f.parts.faces)
    f.shape([(x+r*u,y+r*v,z) for z,r in rijen for u,v in om],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(m-1) for i in range(n)]+([tuple(range(n*m-n,n*m))] if dicht else []),mat)
    if n > 8:
        f._rond(n,van,van+n*(m-1))


def boog(x, z, b, h, spits=1.25, n=5):
    """Outline of an opening b wide and h high, counterclockwise. spits above 1 gives a pointed arch, 1 a round one."""
    r = b*.5*spits
    top = sqrt(max(0.,r*r-(r-b*.5)**2))
    voet = z+h-top
    eind = atan2(top,r-b*.5) if spits > 1. else pi/2
    rechts = [(x+b*.5-r+r*cos(eind*i/n),voet+r*sin(eind*i/n)) for i in range(n+1)]
    return [(x-b*.5,z),(x+b*.5,z)]+rechts+[(2*x-p,q) for p,q in reversed(rechts[:-1])]


def muur(f, omtrek, gaten, mat, y=0.):
    """A wall in the plane y with real recesses: gaten holds (outline, depth, back, reveal)."""
    lussen = [omtrek]+[g[0] for g in gaten]
    punten = [p for s in lussen for p in s]
    for tri in tessellate_polygon([[Vector((x,z,0.)) for x,z in s] for s in lussen]):
        a, b, c = (punten[i] for i in tri)
        if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]) < 0:
            b, c = c, b
        f.face([(p[0],y,p[1]) for p in (a,b,c)],mat)
    for rand,diep,achter,dag in gaten:
        for p,q in zip(rand,rand[1:]+rand[:1]):
            f.face([(p[0],y,p[1]),(p[0],y+diep,p[1]),(q[0],y+diep,q[1]),(q[0],y,q[1])],dag)
        if achter:
            f.face([(x,y+diep,z) for x,z in rand],achter)


def binnen(P, hoeken):
    """Which of the points lie in a polygon."""
    x, y = np.asarray(P,float).T
    uit = np.zeros(x.shape,bool)
    for (a,b),(c,e) in zip(hoeken,hoeken[1:]+hoeken[:1]):
        if b != e:
            uit ^= ((b > y) != (e > y)) & (x < (c-a)*(y-b)/(e-b)+a)
    return uit


def ver_van(P, Q):
    """Distance from every point to the nearest one of Q."""
    P, Q = np.asarray(P,float), np.asarray(Q,float)
    return np.concatenate([np.hypot(b[:,None,0]-Q[None,:,0],b[:,None,1]-Q[None,:,1]).min(1) for b in np.array_split(P,1+len(P)//4000)])


class Wit:
    """Rounded snow. Everything of one name becomes one smooth mesh."""
    alles = {}

    def __new__(cls, naam, mat='Daksneeuw'):
        if naam not in cls.alles:
            self = cls.alles[naam] = super().__new__(cls)
            self.v, self.f, self.mat = [], [], mat
        return cls.alles[naam]

    def _erbij(self, vlakken):
        """Add faces so that they look up."""
        op = 0.
        for q in vlakken[::max(1,len(vlakken)//24)]:
            a, b, c = (self.v[i] for i in q[:3])
            op += (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        self.f += [q[::-1] for q in vlakken] if op < 0. else vlakken

    def net(self, rijen, rond=False):
        a, n = len(self.v), len(rijen[0])
        self.v += [tuple(p) for r in rijen for p in r]
        self._erbij([(a+j*n+i,a+j*n+(i+1)%n,a+j*n+n+(i+1)%n,a+j*n+n+i) for j in range(len(rijen)-1) for i in range(n if rond else n-1)])

    def hoop(self, f, x, y, z, rx, ry, h, rng=None, n=8, m=3):
        """A flat heap, open below."""
        fase = rng.random()*6. if rng else 0.
        k = [rng.uniform(.84,1.14) if rng else 1. for _ in range(n)]
        self.net([[f.p(x+rx*k[i]*cos(t)*cos(fase+2*pi*i/n),y+ry*k[i]*cos(t)*sin(fase+2*pi*i/n),z+h*sin(t)) for i in range(n)] for t in (pi/2*j/m for j in range(m))],True)
        q = len(self.v)-n
        self.v.append(tuple(f.p(x,y,z+h)))
        self._erbij([(q+i,q+(i+1)%n,len(self.v)-1) for i in range(n)])

    def rol(self, punten, b, h, rng=None):
        """A rounded bolster along world points: the snow on a wall, a rail or a boom."""
        rijen, m = [], len(punten)
        for i,p in enumerate(punten):
            t = (Vector(punten[min(m-1,i+1)])-Vector(punten[max(0,i-1)]))
            n = Vector((t.y,-t.x,0.)).normalized()
            k = (.5 if i in (0,m-1) else 1.)*(rng.uniform(.8,1.2) if rng else 1.)
            rijen.append([Vector(p)+n*u*b+Vector((0.,0.,v*h*k)) for u,v in ((.52,-.1),(.56,.42),(.32,.92),(0.,1.05),(-.32,.92),(-.56,.42),(-.52,-.1))])
        self.net(rijen)
        for rij,om in ((rijen[0],-1),(rijen[-1],1)):
            a = len(self.v)
            self.v += [tuple(p) for p in rij]
            self.f.append(tuple(range(a,a+len(rij)))[::om])

    def streng(self, f, a, b, breed, h, rng=None, stap=.4):
        n = max(2,round(sqrt(sum((q-p)**2 for p,q in zip(a,b)))/stap))
        self.rol([f.p(*(p+(q-p)*i/n for p,q in zip(a,b))) for i in range(n+1)],breed,h,rng)

    @classmethod
    def klaar(cls):
        for naam,w in cls.alles.items():
            if w.f:
                mesh(naam,w.v,w.f,w.mat,True)
        cls.alles.clear()


def vlag(naam, x, d, z, b, h, turn=0., rng=None):
    """The Frisian flag: seven slanting bands of blue and white with seven red leaves of the water lily. (x, d, z) is the top of the hoist."""
    p, fase = city_parts(), rng.random()*6. if rng else 0.
    def doek(u, v, uit=0.):
        golf = sin(u*7.6+.7*v+fase)+.28*sin(u*14.+fase)-sin(fase)*(1.-u)
        return b*u*(.95+.02*golf), .1*b*u*golf+uit, -h*v-b*u*(.09+.05*golf)
    n = 12
    def knip(vorm, c, teken):
        """Keep the part of a polygon where teken*(v-u) stays below teken*c."""
        uit = []
        for (u,v),(s,t) in zip(vorm,vorm[1:]+vorm[:1]):
            a, e = teken*(c-(v-u)), teken*(c-(t-s))
            if a >= 0:
                uit.append((u,v))
            if a*e < 0:
                k = a/(a-e)
                uit.append((u+(s-u)*k,v+(t-v)*k))
        return uit
    p.add([doek(0.,0.)],[],'Fries blauw')                      # the wind takes hold from this vertex on
    for i in range(n):
        for k in range(7):
            vorm = [(i/n,0.),(i/n,1.),((i+1)/n,1.),((i+1)/n,0.)]
            vorm = knip(knip(vorm,-1.+2*k/7,-1),-1.+2*(k+1)/7,1)
            if len(vorm) > 2:
                p.face([doek(*q) for q in vorm],'Fries wit' if k%2 else 'Fries blauw')
    r = .075
    for u,v in ((.2,.2),(.5,.5),(.8,.8),(.13,.7),(.31,.88),(.69,.12),(.87,.3)):
        for kant in (-1,1):
            hart = [(0.,.62),(.44,.12),(.52,-.24),(.3,-.48),(0.,-.26),(-.3,-.48),(-.52,-.24),(-.44,.12)]
            p.face([doek(u+r*1.25*a,v+r*1.25*c*b/h,kant*.012) for a,c in (hart if kant < 0 else hart[::-1])],'Pompeblad')
    ob = p.draw(naam,x,d,z,radians(turn))
    ob['breeze'] = 1.
    return ob


def vlaggenlijn(f, a, b, zak, n, w, h):
    """A line of small Frisian flags between two points of a frame."""
    def koord(t):
        return tuple(p+(q-p)*t for p,q in zip(a[:2],b[:2]))+(a[2]+(b[2]-a[2])*t-zak*4*t*(1-t),)
    m = max(6,n)
    for i in range(m):
        f.tube(koord(i/m),koord((i+1)/m),.012*h/.3,'Touw',n=3)
    for i in range(n):
        t = (i+.5)/n
        x, y, z = koord(t)
        x1, y1, z1 = koord(t+.4*w/hypot(b[0]-a[0],b[1]-a[1]))
        g = f.child(x,y,z,atan2(y1-y,x1-x)*180/pi)
        s = (z1-z)/(.4*w)
        def q(u, v, uit=0.):
            return u*w, -uit, s*u*w-.012-v*h
        g.face([q(-.5,1.),q(.5,1.),q(.5,0.),q(-.5,0.)],'Fries blauw')
        g.face([q(.5,1.,-.004),q(-.5,1.,-.004),q(-.5,0.,-.004),q(.5,0.,-.004)],'Fries blauw')
        for vorm in (((-.5,0.),(.5,1.),(.32,1.),(-.5,.18)),((-.5,0.),(-.32,0.),(.5,.82),(.5,1.)),((-.5,.5),(0.,1.),(-.22,1.),(-.5,.72)),((0.,0.),(.22,0.),(.5,.28),(.5,.5))):
            g.face([q(*e,.005) for e in vorm[::-1]],'Fries wit')
        for u,v in ((0.,.5),(-.3,.2),(.3,.8)):
            g.face([q(u+.075*cos(j*pi/3+.5),v+.11*sin(j*pi/3+.5),.01) for j in range(6)][::-1],'Pompeblad')


# --- Ice and land ----------------------------------------------------------------------------------

def rond(punten, stap=.5):
    return [(x,d) for x,d,_,_ in bd._walk(punten,stap)]


GL, GR = (lambda d: GX-1.28+.01*(d+4.6)), (lambda d: GX+1.28-.01*(d+4.6))
GRACHT = 18.4                             # where the canal ends in front of the weigh house
wal_links = rond([(-60.,42.),(-40.,27.),(-30.,14.),(-24.,5.5),(-19.5,0.),(-15.5,-3.2),(-11.,-4.9),(-7.,-5.2),(-3.6,-4.6),(GL(-4.6),-4.6)])
wal_rechts = rond([(GR(-4.6),-4.6),(-.2,-4.6),(3.,-5.),(8.,-5.2),(11.6,-4.6),(14.4,-2.4),(16.6,1.6),(18.8,7.),(22.5,15.),(30.,28.),(44.,48.),(60.,64.)])
gracht = [(GL(d),d) for d in reeks(-3.6,GRACHT,1.)]+[(GL(GRACHT),GRACHT),(GR(GRACHT),GRACHT)]+[(GR(d),d) for d in reeks(-3.6,GRACHT,1.)[::-1]]
oever_l = rond([(-4.2,-75.),(-4.7,-66.),(-5.4,-58.),(-6.4,-51.),(-7.8,-46.),(-9.8,-41.5),(-12.3,-36.5),(-15.2,-31.5),(-18.6,-26.),(-21.6,-20.),(-24.4,-13.),(-27.,-6.),(-33.,4.),(-44.,16.),(-62.,31.)])
oever_r = rond([(62.,49.),(46.,30.),(36.,14.),(30.,2.),(26.5,-6.),(23.8,-14.),(20.8,-21.),(17.4,-27.),(13.8,-32.),(10.6,-37.),(8.4,-42.),(7.,-47.),(6.1,-52.),(5.6,-58.),(5.2,-66.),(5.,-75.)])
stad = [p for p in wal_links if p[1] < 30.]+gracht+[p for p in wal_rechts if p[1] < 30.]
links = oever_l+[(-62.,-75.)]
rechts = oever_r+[(62.,-75.)]
_randen = np.array([p for lijn in (wal_links,gracht,wal_rechts,oever_l,oever_r) for p in rond(lijn,.35)])

# The course: from the canal in the town under the bridge, in an S across the ice to the viewer.
baan = [(GX,d) for d in reeks(GRACHT-.6,-4.,-1.)]+[plek(u,v) for u,v in (
    (-1.7,.624),(-.5,.638),(2.1,.659),(4.4,.684),(4.7,.714),(2.,.746),(-2.4,.776),(-5.2,.81),(-5.,.853),(-2.2,.898),(.6,.95),(1.4,1.005),(1.,1.09))]
baan = bd._walk(baan,.4)
_baan = np.array(baan)
_lang = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(_baan[:,:2],axis=0).T))))
_half = np.array([1.08 if d > -4.6 else min(4.7*maat(d),1.08+.34*(-4.6-d)) for d in _baan[:,1]])


def op_baan(x, d):
    """Nearest part of the course: metres along it, metres to its right, half its width there."""
    r = np.hypot(_baan[:,0]-x,_baan[:,1]-d)
    i = int(r.argmin())
    return _lang[i], (x-_baan[i,0])*_baan[i,3]-(d-_baan[i,1])*_baan[i,2], _half[i]


def baanplek(s, q):
    """The place s metres along the course and q half widths to its right, with the course there (dx, dd)."""
    i = min(len(baan)-1,max(0,int(np.searchsorted(_lang,s))))
    x, d, ux, ud = (float(v) for v in baan[i])
    q *= float(_half[i])
    return x+q*ud, d-q*ux, ux, ud


def ijsveld():
    """The ice in one sheet. Snow lies swept up along the banks and beside the course."""
    ds = np.concatenate((np.arange(-66.,-6.,.42),np.arange(-6.,30.,.5)))
    n = 170
    veld = np.array([((i/n*2-1)*(lens.reach(d)+2.5),d) for d in ds for i in range(n+1)])
    r = np.hypot(veld[:,None,0]-_baan[None,::2,0],veld[:,None,1]-_baan[None,::2,1])
    k = r.argmin(1)*2
    dwars = (veld[:,0]-_baan[k,0])*_baan[k,3]-(veld[:,1]-_baan[k,1])*_baan[k,2]
    ver = r.min(1)/_half[k]
    kant = ver_van(veld,_randen)
    land = (kant > .9) & np.any([binnen(veld,v) for v in (stad,links,rechts)],0) | (veld[:,1] > 23.) & (abs(veld[:,0]) < 24.)
    s = np.array([maat(d) for d in veld[:,1]])
    ruis = bd._noise(.9*veld[:,0],.9*veld[:,1],3)
    in_gracht = (abs(veld[:,0]-GX) < 1.6) & (veld[:,1] > -4.7)
    rug = np.exp(-((ver-1.16)/.09)**2)*(.75+.8*ruis)*~in_gracht
    zoom = np.clip(1.-kant/(1.5*s),0.,1.)**1.4*(.8+.5*ruis)*np.where(in_gracht,.4,1.)
    wit = np.clip(.95*np.clip(rug,0.,1.)+1.5*zoom,0.,1.)
    z = np.array([ijs(d) for d in veld[:,1]])+s*(.13*np.clip(rug,0.,1.3)+.2*zoom)
    m = n+1
    vlakken = [(j*m+i,j*m+i+1,j*m+m+i+1,j*m+m+i) for j in range(len(ds)-1) for i in range(n)]
    vlakken = [f for f in vlakken if not all(land[i] for i in f)]
    ob = mesh('Channel',[xyz(x,d,h) for (x,d),h in zip(veld,z)],vlakken,'IJs',True)
    for label,data in (('Ver',ver),('Langs',_lang[k]),('Dwars',dwars),('Wit',wit)):
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',np.asarray(data,np.float32))


def ijskleur():
    """Dark ice with blades drawn all over it, old cracks and thin drifts of snow."""
    mat = surface('IJs','4a6a82',.2)
    g = bd._Graph(mat)
    def veld(naam):
        a = g.node('Attribute')
        a.attribute_name = naam
        return a.outputs['Fac']
    def ramp(v, a, b, c=0., e=1.):
        return g.node('MapRange',v,a,b,c,e).outputs[0]
    P = g.node('NewGeometry').outputs['Position']
    X = g.node('VectorMath',P,(C,-S_,0.),operation='DOT_PRODUCT').outputs['Value']
    D = g.node('VectorMath',P,(S_,C,0.),operation='DOT_PRODUCT').outputs['Value']
    def ruis(a, b, schaal, detail=3., vervorm=0.):
        n = g.node('TexNoise',g.node('CombineXYZ',a,b,0.).outputs[0],None,schaal,detail,.55)
        n.inputs['Distortion'].default_value = vervorm
        return n.outputs[0]
    in_baan = ramp(veld('Ver'),.97,1.12,1.,0.)
    diep = g.blend(ramp(ruis(X,D,.11,4.,.6),.3,.7),color('2b4a63'),color('55809b'))
    melk = ramp(ruis(X,D,.42,5.,1.2),.5,.72,0.,.55)
    ton = g.blend(melk,diep,color('8fb0c4'))
    # Blades: long ones that follow the course, and loops in every direction beside it.
    langs, dwars = veld('Langs'), veld('Dwars')
    halen = g.math('MAXIMUM',ramp(ruis(g.math('MULTIPLY',langs,.16),g.math('MULTIPLY',dwars,4.2),1.,3.,.25),.56,.66),
                   ramp(ruis(g.math('MULTIPLY',langs,.34),g.math('MULTIPLY',dwars,9.),1.,2.,.3),.6,.7,0.,.8))
    halen = g.math('MULTIPLY',halen,in_baan)
    los = 0.
    for a,rek in ((.5,(.22,5.2)),(-.7,(.26,4.6)),(1.9,(.2,5.6))):
        p = g.math('MULTIPLY_ADD',X,cos(a),g.math('MULTIPLY',D,sin(a)))
        q = g.math('MULTIPLY_ADD',X,-sin(a),g.math('MULTIPLY',D,cos(a)))
        q = g.math('MULTIPLY_ADD',ruis(X,D,.13+.02*rek[0],2.),7.,q)
        los = g.math('MAXIMUM',ramp(ruis(g.math('MULTIPLY',p,rek[0]),g.math('MULTIPLY',q,rek[1]),1.,2.),.635,.68,0.,.8),los)
    krassen = g.math('MAXIMUM',halen,los)
    # Cracks: wide old ones with a pale edge, and hair lines in between.
    q = g.node('VectorMath',P,g.node('VectorMath',g.node('TexNoise',P,None,.5,3.,.5).outputs['Color'],(1.5,1.5,0.),operation='MULTIPLY').outputs[0],operation='ADD').outputs[0]
    barst = ramp(g.node('TexVoronoi',q,None,.15,feature='DISTANCE_TO_EDGE').outputs['Distance'],.004,.016,1.,0.)
    schol = ramp(g.node('TexVoronoi',q,None,.15,feature='DISTANCE_TO_EDGE').outputs['Distance'],.0,.09,.34,0.)
    haar = g.math('MULTIPLY',ramp(g.node('TexVoronoi',q,None,.47,feature='DISTANCE_TO_EDGE').outputs['Distance'],.004,.014,.75,0.),ramp(ruis(X,D,.2,2.),.5,.6))
    ton = g.blend(schol,ton,color('9dbdcf'))
    ton = g.blend(g.math('MULTIPLY',krassen,.62),ton,dagkleur(g,'d7e5ee'))
    ton = g.blend(g.math('MAXIMUM',barst,haar),ton,dagkleur(g,'eaf2f7'))
    # Drifts: long tongues that the east wind drew over the ice, swept away on the course.
    drift = ruis(g.math('MULTIPLY',X,.34),D,.36,5.,.5)
    drift = g.math('ADD',drift,g.math('MULTIPLY',in_baan,-.4))
    stof = ramp(ruis(X,D,2.2,4.),.3,.7,-.05,.05)
    wit = g.math('MAXIMUM',ramp(g.math('ADD',drift,stof),.565,.62,0.,.95),ramp(g.math('ADD',veld('Wit'),g.math('MULTIPLY',stof,2.4)),.34,.5))
    sneeuw = g.blend(ramp(ruis(X,D,1.1,4.),.3,.7),dagkleur(g,'cdd8e7'),dagkleur(g,'edf1f8'))
    g.set(g.bs.inputs['Base Color'],g.blend(wit,ton,sneeuw))
    ruw = g.math('MULTIPLY_ADD',krassen,.22,.17)
    g.set(g.bs.inputs['Roughness'],g.math('ADD',ruw,g.math('MULTIPLY',wit,.5)))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .4, .03
    g.set(bump.inputs['Height'],g.math('ADD',wit,g.math('MULTIPLY',barst,-.6)))
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


PADEN = []                                # (points, half width, wear): walks trodden into the snow


def sleet(P):
    """How far the snow is trodden down, from 0 to 1."""
    uit = np.zeros(len(P))
    for punten,b,k in PADEN:
        t = np.clip((1.35-ver_van(P,rond(punten,.3))/b)/.6,0.,1.)
        uit = np.maximum(uit,k*t*t*(3.-2.*t))
    return uit


def terrein(naam, omtrek, stap, hoogte):
    """Snow over an outline (counterclockwise), with the walks in it."""
    n = len(omtrek)
    xs, ds = [p[0] for p in omtrek], [p[1] for p in omtrek]
    punten, j = [], 0
    d = min(ds)+stap*.6
    while d < max(ds):
        x = max(min(xs),-lens.reach(d)-3.)+stap*(.5*(j%2)+.3)
        while x < min(max(xs),lens.reach(d)+3.):
            punten.append((x,d))
            x += stap
        d, j = d+.87*stap, j+1
    goed = binnen(punten,omtrek) & (ver_van(punten,omtrek) > .45*stap)
    punten = [p for p,k in zip(punten,goed) if k]
    v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in list(omtrek)+punten],[(i,(i+1)%n) for i in range(n)],[],1,1e-5)
    f = [t for t,k in zip(f,binnen([[sum(v[i][k] for i in t)/3 for k in (0,1)] for t in f],omtrek)) if k]
    f = [t if (v[t[1]]-v[t[0]]).cross(v[t[2]]-v[t[0]]) > 0 else t[::-1] for t in f]
    ob = mesh(naam,[xyz(x,d,hoogte(x,d)) for x,d in v],f,'Sneeuwland',True)
    ob.data.attributes.new('Pad','FLOAT','POINT').data.foreach_set('value',sleet([tuple(p) for p in v]).astype(np.float32))


def landkleur():
    mat = surface('Sneeuwland','e6ebf4',.7)
    g = bd._Graph(mat)
    a = g.node('Attribute')
    a.attribute_name = 'Pad'
    def ramp(v, p, q, c=0., e=1.):
        return g.node('MapRange',v,p,q,c,e).outputs[0]
    sneeuw = g.blend(ramp(g.noise(.7,4.),.3,.7),dagkleur(g,'cbd6e6'),dagkleur(g,'ebeff7'))
    trap = g.blend(ramp(g.noise(2.4,4.),.35,.65),dagkleur(g,'a4a6ad'),dagkleur(g,'cbd0d9'))
    steen = g.blend(ramp(g.noise(3.6,3.),.35,.65),color('7d6e66'),color('9b8d83'))
    pad = g.math('MULTIPLY',a.outputs['Fac'],ramp(g.noise(1.5,4.),.2,.55,.65,1.),clamp=True)
    ton = g.blend(ramp(pad,.12,.5),sneeuw,trap)
    ton = g.blend(g.math('MULTIPLY',ramp(pad,.72,.92),ramp(g.noise(1.2,4.),.42,.56)),ton,steen)
    g.set(g.bs.inputs['Base Color'],ton)
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .4, .05
    g.set(bump.inputs['Height'],g.noise(3.4,4.))
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


def talud(naam, rand, breed, top, seed):
    """A soft bank of snow from the edge of the land down to the ice. rand has the land on its left."""
    rijen = []
    for i,(x,d) in enumerate(rand):
        (a,b), (c,e) = rand[max(0,i-1)], rand[min(len(rand)-1,i+1)]
        l = hypot(c-a,e-b) or 1.
        nx, nd = (e-b)/l, -(c-a)/l
        s = maat(d)
        w = breed*s*(1.+.3*float(bd._noise(np.array(.6*x),np.array(.6*d),seed)))
        z0, z1 = top(x,d), ijs(d)-.05*s
        rijen.append([xyz(x+nx*w*t,d+nd*w*t,z0+(z1-z0)*k) for t,k in ((0.,0.),(.22,.1),(.45,.36),(.7,.72),(1.,1.))])
    m = len(rijen[0])
    ob = mesh(naam,[p for r in rijen for p in r],[(j*m+i,j*m+i+1,j*m+m+i+1,j*m+m+i) for j in range(len(rijen)-1) for i in range(m-1)],'Sneeuwland',True)
    ob.data.attributes.new('Pad','FLOAT','POINT').data.foreach_set('value',np.zeros(len(rijen)*m,np.float32))


def kademuur(f, rand, rng, diep=.75):
    """A quay of brick with a coping of stone under snow. rand has the land on its left."""
    w = Wit('Kade • sneeuw')
    for (a,b),(c,e) in zip(rand,rand[1:]):
        z0, z1 = grond(b), grond(e)
        l = hypot(c-a,e-b)
        nx, nd = (e-b)/l, -(c-a)/l
        f.face([(a,b,z0-diep),(c,e,z1-diep),(c,e,z1-.07),(a,b,z0-.07)],'Kaaisteen')
        o = .035
        f.face([(a+o*nx,b+o*nd,z0-.075),(c+o*nx,e+o*nd,z1-.075),(c+o*nx,e+o*nd,z1+.02),(a+o*nx,b+o*nd,z0+.02)],'Hardsteen')
        f.face([(a+o*nx,b+o*nd,z0+.02),(c+o*nx,e+o*nd,z1+.02),(c-.16*nx,e-.16*nd,z1+.02),(a-.16*nx,b-.16*nd,z0+.02)],'Hardsteen')
    w.rol([xyz(x,d,grond(d)+.015) for x,d in rand[::2]+[rand[-1]]],.17,.075,rng)


# --- What stands where -----------------------------------------------------------------------------

bezet, ROOK = [], []                      # taken places (x, d, radius) and mouths of chimneys


def vrij(x, d, r, erbij=True):
    if any(hypot(x-a,d-b) < r+q for a,b,q in bezet):
        return False
    if erbij:
        bezet.append((x,d,r))
    return True


def schijnwerper(f, naam, plaats, watt, straal, toon, naar):
    """A floodlight that comes on when the sun has gone."""
    ob = lamp(naam,f.p(*plaats),watt,straal,toon,f.p(*naar))
    for frame,phase in moments:
        key(ob.data,'energy',watt*lighting[phase][-1]*dict(evening=.12,dawn=.16,day=0.).get(phase,1.),frame)


def omlijst(f, rand, b, mat, y=0., uit=.02, dorpel=False):
    """A raised band of stone around an opening. rand is its outline, counterclockwise from the lower left."""
    n, buiten = len(rand), []
    for i,(x,z) in enumerate(rand):
        (a,c), (e,g) = rand[i-1], rand[(i+1)%n]
        l = hypot(e-a,g-c)
        buiten.append((x+b*(g-c)/l,z-b*(e-a)/l))
    buiten[0], buiten[1] = (rand[0][0]-b,rand[0][1]), (rand[1][0]+b,rand[1][1])
    for i in range(0 if dorpel else 1,n):
        j = (i+1)%n
        p, q, u, v = rand[i], rand[j], buiten[i], buiten[j]
        f.face([(p[0],y-uit,p[1]),(u[0],y-uit,u[1]),(v[0],y-uit,v[1]),(q[0],y-uit,q[1])],mat)
        f.face([(u[0],y-uit,u[1]),(u[0],y,u[1]),(v[0],y,v[1]),(v[0],y-uit,v[1])],mat)


def openingen(z, gaten, rand):
    """The stretches of x that openings take at height z, with some room."""
    uit = []
    for g in gaten:
        xs = []
        for (a,b),(c,e) in zip(g[0],g[0][1:]+g[0][:1]):
            if (b > z) != (e > z):
                xs.append(a+(c-a)*(z-b)/(e-b))
        if xs:
            uit.append((min(xs)-rand,max(xs)+rand))
    return sorted(uit)


def stroken(f, z, dik, x0, x1, gaten, mat, y=0., uit=.012, rand=0.):
    """A band of stone along a wall that stops at the openings."""
    for a,b in openingen(z,gaten,rand)+[(x1,x1)]:
        if min(a,x1)-x0 > .02:
            f.box(.5*(x0+min(a,x1)),y-.5*uit+.02,z,min(a,x1)-x0,uit+.04,dik,mat)
        x0 = max(x0,b)


# --- The Oldehove ----------------------------------------------------------------------------------

_opzij = xyz(1.,0.,0.)


class Scheef(Frame):
    """A frame that hangs over to the right, most of all low down: the masons tried to put it right while they built."""
    def p(self, x, d, z):
        q = self.origin+x*self.x+d*self.d+z*(TH/10.9)*self.z
        t = q.z/TH
        return q+_opzij*(SCHEEF*(.62*t+.38*(1.-(1.-min(t,1.))**2)))

    def child(self, x=0., d=0., z=0., turn=0., name=None):
        recht = Frame.__new__(Frame)          # upright, or the lean would count twice
        recht.__dict__ = self.__dict__
        other = recht.child(x,d,z,turn,name)
        other.__class__ = Scheef
        return other

    def box(self, x, d, z, w, length, h, mat):
        self.shape([(x+i*w*.5,d+j*length*.5,z+k*h*.5) for k in (-1,1) for j in (-1,1) for i in (-1,1)],_box,mat)


def oldehove():
    T = Scheef('Oldehove',TX,TD,0.,-22.)
    w = Wit('Oldehove • sneeuw')
    rng = Random(40)
    steen, band, diep = 'Oude steen', 'Zandsteen', 'Oude steen diep'
    lagen = (-.1,3.6,2.14), (3.6,7.1,2.07), (7.1,10.35,2.)
    beer = [(-.1,2.67),(2.1,2.67),(2.42,2.54),(4.6,2.54),(4.94,2.4),(7.2,2.4),(7.52,2.25),(9.25,2.25),(9.72,1.99)]
    hx, hb = 1.84, .28                    # where the buttresses stand, and half their width
    def uitsteek(z):
        for (a,p),(b,q) in zip(beer,beer[1:]):
            if a <= z <= b:
                return p if p == q else None
        return None
    hoogten = [.34+.462*i for i in range(22)]
    for k in range(4):
        g = T.child(turn=90*k)
        for j,(z0,z1,a) in enumerate(lagen):
            y, gaten = -a, []
            if k < 2 and j == 0:
                gaten = [(boog(0.,.03,1.42,3.06,1.3,7),.26,diep,steen)] if k else [(boog(0.,.62,1.46,2.54,1.3,7),.22,diep,steen)]
            elif k < 2:
                gaten = [(boog(q*.56,z0+(.36 if j == 1 else .42),.72,2.72 if j == 1 else 2.36,1.35,6),.22,diep if j == 1 else 'Galmgat',steen) for q in (-1,1)]
            muur(g,[(-a,z0),(a,z0),(a,z1),(-a,z1)],gaten,steen,y)
            for rand,*_ in gaten:
                omlijst(g,rand,.085,band,y,.022)
            for z in hoogten:
                if z0+.12 < z < z1-.14:
                    stroken(g,z,.058,-(hx-hb),hx-hb,gaten,band,y,.01,.085)
            if not gaten:
                continue
            for n,(rand,d_,*_) in enumerate(gaten):
                b, x = rand[1][0]-rand[0][0], .5*(rand[0][0]+rand[1][0])
                z, h = rand[0][1], max(p[1] for p in rand)-rand[0][1]
                if j == 0 and k == 1:
                    # The west door, under a tall blind window.
                    m = g.child(0.,y+d_)
                    deur = boog(x,z,.74,1.12,1.2,5)
                    muur(m,boog(x,z,1.02,1.4,1.2,5),[(deur,.08,'Donkerrood',band)],band,-.05)
                    m.box(x,.02,z+.5,.03,.03,1.02,'Teerhout')
                    for q in (-1,1):
                        for u in (.3,.78):
                            m.box(x+q*.17,.022,z+u,.26,.02,.035,'IJzer')
                    m.box(x,-.03,z+1.5,1.2,.1,.07,band)
                    for q in (-1,1):
                        muur(m,boog(x+q*.27,z+1.62,.4,1.02,1.3,4),[(boog(x+q*.27,z+1.68,.3,.9,1.3,4),.05,'Kerkruit',band)],band,-.04)
                elif j < 2:
                    # Blind tracery with a small window in it.
                    m = g.child(0.,y+d_)
                    if j == 0:
                        for q in (-1,1):
                            muur(m,boog(x+q*.31,z+.06,.56,1.86,1.3,5),[(boog(x+q*.31,z+.14,.42,1.68,1.3,5),.06,'Kerkruit',band)],band,-.05)
                        m.box(x,-.03,z+1.02,1.3,.06,.05,band)
                        muur(m,[(x+.2*cos(i*pi/4),z+2.08+.2*sin(i*pi/4)) for i in range(8)],[([(x+.13*cos(i*pi/4),z+2.08+.13*sin(i*pi/4)) for i in range(8)],.05,'Kerkruit',band)],band,-.05)
                    else:
                        m.box(x+.01,-.03,z+.5*(h-.4),.055,.06,h-.4,band)
                        for u in (.31,.66):
                            m.box(x,-.028,z+u*h,b,.05,.05,band)
                        for q in (-1,1):
                            m.face([(x+q*.16+i*.1,-.012,z+.36*h+v) for i,v in ((-1,0.),(1,0.),(1,.52),(-1,.52))],'Kerkruit')
                else:
                    # Louvres of the bell chamber.
                    m = g.child(0.,y+d_)
                    m.box(x+.01,-.07,z+.5*(h-.36),.055,.07,h-.36,band)
                    for i in range(7):
                        u = z+.12+i*.27
                        if u < z+h-.36:
                            m.shape([(x+i_*.33,yy,zz) for i_ in (-1,1) for yy,zz in ((-.12,u),(-.02,u+.17),(-.02,u+.2),(-.12,u+.03))],[(0,4,7,3),(3,7,6,2),(0,1,5,4)],'Leien steil')
                w.streng(g,(x-.5*b+.02,y+.02,z+.004),(x+.5*b-.02,y+.02,z+.004),.12,.05,rng,.2)
        # Buttresses in pairs at the corners, with a slope of stone at every step back.
        for q in (-1,1):
            x, b = q*hx, hb
            for (z0,p),(z1,r) in zip(beer,beer[1:]):
                helt = p != r
                g.face([(x-b,-p,z0),(x+b,-p,z0),(x+b,-r,z1),(x-b,-r,z1)],band if helt else steen)
                for s in (-1,1):
                    punten = [(x+s*b,-p,z0),(x+s*b,-1.93,z0),(x+s*b,-1.93,z1),(x+s*b,-r,z1)]
                    g.face(punten if s > 0 else punten[::-1],steen)
                if helt and k < 2:
                    w.streng(g,(x-b,-.45*p-.55*r,z0+.62*(z1-z0)),(x+b,-.45*p-.55*r,z0+.62*(z1-z0)),.15,.055,rng,.18)
            for z in hoogten:
                if (p := uitsteek(z)):
                    g.box(x,-.5*(p+.01+1.95),z,2*b+.02,p+.01-1.95,.058,band)
        for z,a,h,uit in ((3.6,2.14,.12,.07),(7.1,2.07,.12,.07),(10.38,2.,.16,.12)):
            if z > 10.:                       # at the corners two sides run through and two butt against them
                g.box(0.,-a-.5*uit+.05,z,2*(a+uit) if k%2 else 2*a-.204,uit+.1,h,band)
                g.box(0.,-a-.03,z-.17,2*a+.12 if k%2 else 2*a-.004,.06,.09,band)
            else:
                g.box(0.,-a-.5*uit+.05,z,2*(hx-hb)-.004,uit+.1,h,band)
                if k < 2:
                    w.streng(g,(-1.52,-a-.03,z+.055),(1.52,-a-.03,z+.055),.13,.045,rng,.3)
        # Parapet.
        a = 2.03
        g.box(0.,-a+.07,10.65,2*a if k%2 else 2*a-.284,.14,.4,steen)
        g.box(0.,-a+.06,10.87,2*a+.1 if k%2 else 2*a-.344,.22,.06,band)
        w.streng(g,(-a,-a+.06,10.895),(a,-a+.06,10.895),.22,.075,rng,.3)
        for i in range(10):
            g.box(-1.8+.4*i,-a-.008,10.62,.07,.03,.26,band)
    T.box(0.,0.,10.5,3.84,3.84,.06,'Daksneeuw')
    T.tube((.9,.7,10.5),(.9,.7,13.),.028,'Wit',.018,n=6)
    T.lump(.9,.7,13.02,.045,.045,.045,'Goud',n=6)
    top = T.p(.9,.7,12.92)
    vlag('Oldehove • vlag',C*top.x-S_*top.y,S_*top.x+C*top.y,top.z,1.3,.88,186.,rng)
    for x,y,k in ((-1.5,-1.7,0),(-1.05,-1.73,1),(-.4,-1.7,2),(.2,-1.74,3),(1.3,-1.7,4),(1.72,-.9,5),(1.7,.1,6)):
        q = T.p(x,y,10.54)
        mens(Frame('Oldehove • bezoek',C*q.x-S_*q.y,S_*q.x+C*q.y,q.z,(-1)**k*20.-22.),.54,rng,1,('staat','juicht','wijst')[k%3],JASSEN[(3*k+1)%len(JASSEN)])
    # A low plinth of stone keeps the lawn off the walls.
    for k in range(4):
        T.child(turn=90*k).box(0.,-2.28,.05,4.86 if k%2 else 4.256,.3,.14,'Hardsteen')
    for i,(x,y,naar,watt) in enumerate(((-.2,-7.2,(-.6,-2.1,4.6),330.),(2.2,-7.4,(.4,-2.,8.6),430.),(7.6,-2.2,(2.1,-.3,4.6),220.),(8.6,-.8,(2.,.2,8.8),300.))):
        schijnwerper(T,'Oldehove • schijnwerper %d'%i,(x,y,2.2),watt,.6,'ffd49b',naar)


# --- Bridge ----------------------------------------------------------------------------------------

BD, BB = -3.5, .8                         # the bridge: depth of its middle and half its width


def brugdek(x):
    """Height of the deck of the humped bridge, x metres from its middle."""
    return .03+.92*(.5+.5*cos(pi*max(-1.,min(1.,x/3.5))))


def brug():
    f = Frame('Brug',GX,BD)
    w, rng = Wit('Brug • sneeuw'), Random(5)
    n, h = 24, 1.28
    xs = [-3.5+7.*i/n for i in range(n+1)]
    rond_ = [(-h*cos(pi*i/14),-.5+1.1*sin(pi*i/14)) for i in range(15)]
    for y,om in ((-BB,1),(BB,-1)):
        g = f if om > 0 else f.child(turn=180)
        omtrek = [(-3.5,-.5),*rond_,(3.5,-.5)]+[(x,brugdek(x)) for x in xs[::-1]]
        muur(g,omtrek,[],'Steen rood',-BB)
        # An arch ring of stone with a keystone, and a string course below the railing.
        for i,(p,q) in enumerate(zip(rond_,rond_[1:])):
            a, b = pi*i/14, pi*(i+1)/14
            u, v = (-(h+.17)*cos(a),-.5+1.27*sin(a)), (-(h+.17)*cos(b),-.5+1.27*sin(b))
            t = .034 if i in (6,7) else .022
            g.face([(p[0],-BB-t,p[1]),(q[0],-BB-t,q[1]),(v[0],-BB-t,v[1]),(u[0],-BB-t,u[1])],'Zandsteen')
            g.face([(u[0],-BB-t,u[1]),(v[0],-BB-t,v[1]),(v[0],-BB,v[1]),(u[0],-BB,u[1])],'Zandsteen')
        for a,b in zip(xs,xs[1:]):
            p, q = brugdek(a), brugdek(b)
            g.face([(a,-BB-.05,p-.05),(b,-BB-.05,q-.05),(b,-BB-.05,q+.05),(a,-BB-.05,p+.05)],'Zandsteen')
            g.face([(a,-BB-.05,p+.05),(b,-BB-.05,q+.05),(b,-BB+.1,q+.05),(a,-BB+.1,p+.05)],'Zandsteen')
            g.face([(a,-BB,p-.05),(b,-BB,q-.05),(b,-BB-.05,q-.05),(a,-BB-.05,p-.05)],'Zandsteen')
            g.tube((a,-BB,p+.36),(b,-BB,q+.36),.018,'Wit',n=5)
            g.tube((a,-BB,p+.2),(b,-BB,q+.2),.009,'Wit',n=4)
        for i,x in enumerate(xs):
            g.tube((x,-BB,brugdek(x)+.04),(x,-BB,brugdek(x)+.37),.02 if i%4 == 0 else .009,'Wit',n=5 if i%4 == 0 else 3)
            if i%4 == 0:
                g.lump(x,-BB,brugdek(x)+.4,.032,.032,.034,'Wit',n=6)
        w.rol([g.p(x,-BB,brugdek(x)+.372) for x in xs[1:-1]],.05,.03,rng)
        w.rol([g.p(x,-BB+.02,brugdek(x)+.045) for x in xs],.12,.05,rng)
    for p,q in zip(rond_,rond_[1:]):
        f.face([(p[0],-BB,p[1]),(p[0],BB,p[1]),(q[0],BB,q[1]),(q[0],-BB,q[1])],'Kaaisteen')
    for a,b in zip(xs,xs[1:]):
        f.face([(a,-BB+.04,brugdek(a)+.012),(b,-BB+.04,brugdek(b)+.012),(b,BB-.04,brugdek(b)+.012),(a,BB-.04,brugdek(a)+.012)],'Stuifsneeuw')
    for i,x in enumerate((-3.35,3.35)):
        for y in (-BB,BB):
            f.box(x,y,.4,.2,.2,.84,'Steen rood')
            f.box(x,y,.84,.26,.26,.07,'Zandsteen')
            w.hoop(f,x,y,.87,.15,.15,.09,rng)
        lantaarn(f.child(x,-BB,.87),.62,'Brug • lamp %d'%i,5.)


def lantaarn(f, h, naam=None, watt=0.):
    """A street lamp with four panes under a small roof. h is its height."""
    f.tube((0.,0.,0.),(0.,0.,.14*h),.045*h,'IJzer',.03*h,n=6)
    f.tube((0.,0.,.12*h),(0.,0.,.76*h),.02*h,'IJzer',.015*h,n=6)
    ringen(f,[(.76*h,.035*h),(.92*h,.06*h)],'Lantaarn',4,pi/4,False)
    ringen(f,[(.915*h,.078*h),(.97*h,.04*h),(h,.008*h)],'IJzer',4,pi/4)
    Wit('Lantaarns • sneeuw').hoop(f,0.,0.,.945*h,.066*h,.066*h,.075*h,n=6,m=2)
    if naam:
        f.light(naam,(0.,-.14*h,.85*h),watt,.08)


def ophaalbrug(d, m, rng):
    """A white drawbridge over the canal, with its balance beams up in the air."""
    f = Frame('Ophaalbrug',GX,d,grond(d))
    a, h = GR(d)-GX+.04, 3.9*m
    f.box(0.,0.,.05*m,2*a,2.6*m,.16*m,'Planken')
    f.box(0.,0.,.15*m,2*a,2.4*m,.04*m,'Stuifsneeuw')
    for y in (-1.3*m,1.3*m):
        f.box(0.,y,.08*m,2*a+.1,.1*m,.2*m,'Wit')
        for i in range(9):
            x = -a+2*a*i/8
            f.box(x,y,.6*m,.05*m,.05*m,.95*m,'Wit')
        for z in (.68*m,1.08*m):
            f.box(0.,y,z,2*a,.05*m,.05*m,'Wit')
        # Portal on the right bank, beam and chains.
        f.box(-a-.25*m,y,.5*h,.26*m,.26*m,h,'Wit')
        f.tube((-a-3.*m,y*.8,h+.9*m),(.45*a,y*.8,h-.05*m),.13*m,'Wit',.09*m,n=4)
        f.tube((.4*a,y*.8,h-.05*m),(.4*a,y,.15*m),.022*m,'IJzer',n=3)
        f.tube((-a-.25*m,y,.62*h),(-a-1.5*m,y*.8,h+.42*m),.07*m,'Wit',n=4)
    f.box(-a-.25*m,0.,h,.3*m,3.*m,.26*m,'Wit')
    f.box(-a-2.9*m,0.,h+.9*m,.7*m,2.4*m,.5*m,'Grachtengroen')
    w = Wit('Ophaalbrug • sneeuw')
    w.streng(f,(-a-.25*m,-1.5*m,h+.13*m),(-a-.25*m,1.5*m,h+.13*m),.32*m,.13*m,rng,.3)
    w.streng(f,(-a-2.9*m,-1.2*m,h+1.15*m),(-a-2.9*m,1.2*m,h+1.15*m),.7*m,.2*m,rng,.3)


# --- Houses ----------------------------------------------------------------------------------------

def geveltop(soort, b, e, top):
    """Right half of a gable from the eaves to the ridge, seen from the front."""
    h, r = .5*b, top-e
    if soort == 'trap':
        n = 5
        t = [(h,e+.06*r)]
        for i in range(1,n+1):
            x = h-(h-.13*b)*i/n
            t += [(x,t[-1][1]),(x,e+.06*r+1.1*r*i/n)]
        return t
    vorm = dict(klok=((1.,.02),(.97,.07),(.83,.16),(.69,.34),(.62,.58),(.57,.76),(.45,.92),(.26,1.05),(0.,1.1)),
                hals=((1.,.02),(1.,.07),(.9,.1),(.68,.24),(.53,.47),(.47,.56),(.47,.88),(.56,.89),(.56,.94),(0.,1.18)),
                tuit=((1.,.02),(1.,.09),(.92,.09),(.2,.86),(.2,1.08)),
                lijst=((1.,.16),))[soort]
    return [(h*x,e+r*z) for x,z in vorm]


def raam(g, gaten, x, z, w, h, m, rng, warm=.4, fijn=2, kozijn='Wit', y=0.):
    """An opening with a window in it. Its pane and bars stand back in the wall."""
    diep, k = .13*m, .075*m
    glas = ruit(rng,warm)
    rand = [(x-.5*w,z),(x+.5*w,z),(x+.5*w,z+h),(x-.5*w,z+h)]
    if fijn:
        gaten.append((rand,diep,glas,kozijn))
        y0 = y+diep-.028*m
    else:
        vlakje(g,x,y-.02*m,z+.5*h,w+.1*m,h+.1*m,kozijn)
        vlakje(g,x,y-.04*m,z+.5*h,w-.06*m,h-.06*m,glas)
        y0 = y-.06*m
    if fijn:
        for s in (-1,1):
            vlakje(g,x+s*(.5*w-.5*k),y0,z+.5*h,k,h,kozijn)
            vlakje(g,x,y0-.004*m,z+.5*h+s*(.5*h-.5*k),w,k,kozijn)
    vlakje(g,x+.015*w,y0-.008*m,z+.5*h,.62*k,h,kozijn)
    for t in (.36,.69) if fijn > 1 else (.64,):
        vlakje(g,x,y0-.012*m,z+t*h,w,.55*k if t != .69 else .9*k,kozijn)


def huis(f, b, l, m, verd, soort, steen, dak, rng, fijn=2, warm=.42, tint='Wit', winkel=False, kop=()):
    """A town house of b x l metres with verd storeys, front at y = 0. m turns real metres into those of the scene."""
    w = Wit('Huizen • sneeuw')
    e, r = m*(3.55+2.95*(verd-1)), (.44 if soort == 'lijst' else .66)*b
    if soort == 'lijst':
        r = min(r,3.2*m)
    top, h = e+r, .5*b
    kant = geveltop(soort,b,e,top)
    recht = [(h,-.1)]+kant
    links_ = [(-x,z) for x,z in recht[::-1] if x > 1e-6]
    omtrek = [(-h,-.1)]+[p for p in recht]+links_[:-1]
    gaten = []
    # Ground floor: a door with a light above it, and windows or a shop beside it.
    deur = (-1 if rng.random() < .5 else 1)*(.5*b-.95*m)
    n = max(2,round(b/(2.05*m)))
    kol = [(i-.5*(n-1))*b/(n+.12) for i in range(n)]
    dk = min(kol,key=lambda x: abs(x-deur))
    wv = min(1.24*m,.6*b/n)
    for x in kol:
        if x == dk:
            gaten.append(([(x-.5*m,.22*m),(x+.5*m,.22*m),(x+.5*m,2.95*m),(x-.5*m,2.95*m)],.2*m,rng.choice(('Grachtengroen','Donkerrood','Donkerblauw','Zwart')),tint))
            vlakje(f,x,.2*m-.03*m,2.62*m,.86*m,.5*m,ruit(rng,.7))
            f.box(x,-.25*m,.11*m,1.5*m,.5*m,.3*m,'Hardsteen')
            if fijn:
                w.streng(f,(x-.8*m,-.12*m,2.98*m),(x+.8*m,-.12*m,2.98*m),.3*m,.1*m,rng,.2)
        elif winkel:
            raam(f,gaten,x,.62*m,1.24*wv,2.3*m,m,rng,.95,fijn,tint)
        else:
            raam(f,gaten,x,.95*m,wv,1.95*m,m,rng,warm,fijn,tint)
    if winkel:
        # An awning with a load of snow.
        z, kl = 3.16*m, rng.choice(('Jas rood','Jas groen','Jas blauw','Jas oranje'))
        for i in range(6):
            x0, x1 = -h+b*i/6+.02*m, -h+b*(i+1)/6-.0*m
            f.face([(x0,-1.15*m,z-.52*m),(x1,-1.15*m,z-.52*m),(x1,-.01*m,z),(x0,-.01*m,z)],kl if i%2 else 'Zeil')
        w.streng(f,(-h+.1*m,-.42*m,z-.17*m),(h-.1*m,-.42*m,z-.17*m),.6*m,.13*m,rng,.25)
    for j in range(1,verd):
        z, hoog = m*(3.55+2.95*(j-1)+.62), m*(1.85 if j < verd-1 or verd < 3 else 1.6)
        for x in kol:
            raam(f,gaten,x,z,wv,hoog,m,rng,warm,fijn,tint)
            if fijn > 1:
                w.streng(f,(x-.55*wv,-.03*m,z+.0*m),(x+.55*wv,-.03*m,z+.0*m),.15*m,.07*m,rng,.3)
    if soort != 'lijst':
        z = e+.16*r
        for x in ((-.17*b,.17*b) if b > 5.6*m and soort in ('trap','tuit') else (0.,)):
            raam(f,gaten,x,z,.86*m,1.4*m,m,rng,.3,min(fijn,1),tint)
        if r > 3.4*m and fijn:
            raam(f,gaten,0.,z+1.95*m,.6*m,.8*m,m,rng,.2,1,tint)
    muur(f,omtrek,gaten,steen)
    dik = .32*m
    # Coping of the gable, under snow.
    bol = [p for p in kant]+[(-x,z) for x,z in kant[::-1] if x > 1e-6]
    for (a,c),(p,q) in zip(bol,bol[1:]):
        f.face([(a,-.05*m,c),(a,dik,c),(p,dik,q),(p,-.05*m,q)],'Zandsteen')
        f.face([(a,-.05*m,c-.13*m),(a,-.05*m,c),(p,-.05*m,q),(p,-.05*m,q-.13*m)],'Zandsteen')
        f.face([(p,dik,q),(a,dik,c),(a,dik,c-.9*m),(p,dik,q-.9*m)],steen)
        if c == q or abs(q-c) < 1.4*abs(p-a):
            w.streng(f,(a,.12*m,c),(p,.12*m,q),.4*m,.13*m,rng,.35)
    if soort == 'lijst':
        f.box(0.,-.16*m,e+.1*r-.1*m,b+.2*m,.36*m,.42*m,tint)
        w.streng(f,(-h,-.14*m,e+.1*r+.1*m),(h,-.14*m,e+.1*r+.1*m),.4*m,.16*m,rng,.3)
    elif fijn:
        f.box(0.,-.45*m,e+.16*r+1.72*m,.13*m,.95*m,.15*m,tint)
        if soort in ('klok','hals'):
            f.box(0.,-.05*m,e+.02*r,b+.05*m,.14*m,.2*m,'Zandsteen')
    # Side and rear walls, roof.
    for s in (-1,1):
        g, gaten = f.child(s*h,0. if s > 0 else l,0.,90*s), []
        if s in kop:
            for j in range(verd):
                for u in (.17,.5,.83):
                    if j or u != .5:
                        raam(g,gaten,u*l,m*(3.55+2.95*(j-1)+.62) if j else .95*m,1.1*m,1.75*m,m,rng,warm,1,tint)
        muur(g,[(0.,-.1),(l,-.1),(l,e),(0.,e)],gaten,steen)
    f.face([(h,l,-.1),(-h,l,-.1),(-h,l,e),(0.,l,top-.1*m),(h,l,e)],steen)
    o = .1*m
    if soort == 'lijst':
        y0, y1, t = .1*m, l, min(.8*h,.36*l)
        hoek = [(-h-o,y0,e-.02*m),(h+o,y0,e-.02*m),(h+o,y1+o,e-.02*m),(-h-o,y1+o,e-.02*m)]
        if b < l:
            p, q = (0.,y0+t,top), (0.,y1-t,top)
            vlak = ([hoek[0],hoek[1],p],[hoek[1],hoek[2],q,p],[hoek[2],hoek[3],q],[hoek[3],hoek[0],p,q])
        else:
            t = max(.03,h-.8*.5*l)
            p, q = (-t,.5*l,top), (t,.5*l,top)
            vlak = ([hoek[0],hoek[1],q,p],[hoek[1],hoek[2],q],[hoek[2],hoek[3],p,q],[hoek[3],hoek[0],p])
        for v in vlak:
            f.face(v,dak)
        w.streng(f,p,q,.34*m,.12*m,rng,.5)
    else:
        for s in (-1,1):
            v = [(s*(h+o),dik,e-.1*m),(s*(h+o),l+o,e-.1*m),(0.,l+o,top-.06*m),(0.,dik,top-.06*m)]
            f.face(v if s > 0 else v[::-1],dak)
            w.streng(f,(s*(h+.4*o),dik,e-.03*m),(s*(h+.4*o),l,e-.03*m),.3*m,.12*m,rng,.6)
        w.streng(f,(0.,dik,top-.09*m),(0.,l,top-.09*m),.34*m,.14*m,rng,.6)
        if fijn and l > 7*m:
            # Dormers on both slopes.
            for s in (-1,1):
                if rng.random() < .62:
                    y, x, z = rng.uniform(.35,.65)*l, s*.62*h, e+.38*r*.95
                    g = f.child(x,y,z-.35*m,90*s)
                    k = .78*m
                    g.face([(-k,-.55*m,0.),(k,-.55*m,0.),(k,-.55*m,1.3*m),(-k,-.55*m,1.3*m)],tint)
                    vlakje(g,0.,-.58*m,.72*m,1.15*m,.9*m,ruit(rng,.4))
                    vlakje(g,.02*m,-.6*m,.72*m,.07*m,.9*m,tint)
                    for q in (-1,1):
                        v = [(q*k,-.55*m,0.),(q*k,1.*m,.9*m),(q*k,1.2*m,1.3*m),(q*k,-.55*m,1.3*m)]
                        g.face(v if q > 0 else v[::-1],'Lood')
                    g.box(0.,.3*m,1.34*m,2.3*k,2.*m,.1*m,tint)
                    w.streng(g,(-1.05*k,.05*m,1.38*m),(1.05*k,.05*m,1.38*m),1.3*m,.22*m,rng,.25)
    # Chimneys.
    for y in rng.sample((.24,.5,.8),rng.choice((1,1,2))):
        y *= l
        x = 0. if soort != 'lijst' else rng.uniform(-.25,.25)*b
        z = top-.5*m-(.7*m if soort == 'lijst' else 0.)
        f.box(x,y,.5*(z+1.6*m+e+.1*m),.75*m,.6*m,z+1.6*m-e-.1*m,'Steen donker')
        f.box(x,y,z+1.58*m,.9*m,.75*m,.13*m,'Zandsteen')
        for q in (-.18,.18):
            f.tube((x+q*m,y,z+1.6*m),(x+q*m,y,z+1.95*m),.1*m,'Steen rood',n=5)
        w.hoop(f,x,y,z+1.63*m,.42*m,.34*m,.12*m,rng,6,2)
        ROOK.append(f.p(x,y,z+1.95*m))
        if fijn == 0:
            break


STENEN = 'Steen rood', 'Steen bruin', 'Steen rood', 'Steen donker', 'Steen geel', 'Pleister', 'Steen roze', 'Steen bruin', 'Pleister geel', 'Steen rood'


def straat(naam, a, b, rng, fijn=2, diep=9.5, breed=(5.,7.4), verd=(2,2,3), soorten=None, winkel=.2, m=None, warm=.42):
    """A row of houses from a to b (x, d). Their fronts look to the right of that way."""
    lang, u = hypot(b[0]-a[0],b[1]-a[1]), 0.
    ux, ud = (b[0]-a[0])/lang, (b[1]-a[1])/lang
    delen = []
    while u < lang-1.2*breed[0]*.3:
        d = a[1]+ud*u
        k = m or maat(max(d,0.))
        delen.append(rng.uniform(*breed)*k)
        u += delen[-1]
    rek, u, vorig = lang/sum(delen), 0., None
    for i,bw in enumerate(delen):
        bw *= rek
        x, d = a[0]+ux*(u+.5*bw), a[1]+ud*(u+.5*bw)
        k = m or maat(max(d,0.))
        soort = rng.choice([s for s in (soorten or ('trap','klok','hals','tuit','lijst','lijst')) if s != vorig])
        f = Frame(naam,x,d,min(grond(d),grond(d-.3))-.004*(i%2),atan2(ud,ux)*180/pi)
        f = f.child(0.,rng.uniform(0.,.05))
        huis(f,bw-.01,diep*k*rng.uniform(.9,1.15),k*rng.uniform(.93,1.07),rng.choice(verd),soort,STENEN[(i*3+rng.randrange(3))%len(STENEN)],'Pannen %d'%rng.choice((0,1,2,3,4)),rng,fijn,
             warm,rng.choice(('Wit','Wit','Crème')),rng.random() < winkel,(-1,)*(i == 0)+(1,)*(i == len(delen)-1))
        u, vorig = u+bw, soort


# --- Great Church, Saint Boniface, chancery, weigh house ---------------------------------------------

def kerkraam(g, gaten, x, z, b, h, mat='Zandsteen', y=0.):
    """A tall Gothic window with a mullion and a ring in its head."""
    rand = boog(x,z,b,h,1.3,5)
    gaten.append((rand,.1,'Kerkruit',mat))
    omlijst(g,rand,.05,mat,y,.018)
    g.box(x+.006,y+.085,z+.5*(h-.6*b),.035,.03,h-.6*b,mat)
    for t in (.3,.58):
        g.box(x,y+.088,z+t*h,b,.024,.026,mat)
    for q in (-1,1):
        g.tube((x,y+.085,z+h-.62*b),(x+q*.24*b,y+.085,z+h-.28*b),.014,mat,n=4)


def grote_kerk():
    K = Frame('Grote Kerk',-9.4,14.9,0.,-19.)
    w, rng = Wit('Grote Kerk • sneeuw'), Random(12)
    L, B, E, N = 5.05, 1.95, 2.55, 4.95
    steen, band = 'Kerksteen', 'Zandsteen'
    vak = 2*L/8
    for om in (0,180):
        g = K.child(turn=om)
        gaten = []
        if om == 0:
            for i in range(8):
                x = -L+vak*(i+.5)
                if i == 6:
                    gaten.append((boog(x,.02,.5,1.05,1.2,5),.14,'Donkerrood',band))
                    omlijst(g,boog(x,.02,.5,1.05,1.2,5),.07,band,-B,.03)
                    kerkraam(g,gaten,x,1.28,.56,1.,band,-B)
                else:
                    kerkraam(g,gaten,x,.62,.6,1.72,band,-B)
        muur(g,[(-L,-.15),(L,-.15),(L,E),(-L,E)],gaten,steen,-B)
        for i in range(9):
            # Buttresses with two slopes.
            x = -L+vak*i
            for (z0,p),(z1,r) in zip(((-.15,.42),(.95,.42),(1.12,.3),(2.05,.3)),((.95,.42),(1.12,.3),(2.05,.3),(2.32,.0))):
                g.face([(x-.1,-B-p,z0),(x+.1,-B-p,z0),(x+.1,-B-r,z1),(x-.1,-B-r,z1)],band if p != r else steen)
                for s in (-1,1):
                    v = [(x+s*.1,-B-p,z0),(x+s*.1,-B+.02,z0),(x+s*.1,-B+.02,z1),(x+s*.1,-B-r,z1)]
                    g.face(v if s > 0 else v[::-1],steen)
                if p != r and om == 0:
                    w.streng(g,(x-.1,-B-.5*(p+r)-.02,z0+.06),(x+.1,-B-.5*(p+r)-.02,z0+.06),.16,.06,rng,.12)
        g.box(0.,-B-.03,E-.03,2*L+.1,.12,.12,band)
        g.box(0.,-B-.015,.5,2*L,.05,.05,band)
        w.streng(g,(-L-.02,-B-.02,E+.03),(L+.02,-B-.02,E+.03),.22,.1,rng,.4)
        g.face([(-L,-B-.1,E+.02),(L,-B-.1,E+.02),(L,0.,N),(-L,0.,N)],'Leien')
    # West front: it looks to the right and has the sun.
    g = K.child(L,0.,0.,90.)
    gaten = []
    kerkraam(g,gaten,0.,1.42,.86,2.3,band)
    gaten.append((boog(0.,.02,.62,1.12,1.25,5),.16,'Donkerrood',band))
    omlijst(g,boog(0.,.02,.62,1.12,1.25,5),.08,band,0.,.03)
    muur(g,[(-B,-.15),(B,-.15),(B,E+.12),(0.,N+.2),(-B,E+.12)],gaten,steen)
    for s in (-1,1):
        g.box(s*(B-.12),-.13,1.25,.24,.3,2.8,steen)
        g.box(s*(B-.12),-.13,2.68,.3,.36,.08,band)
        w.hoop(g,s*(B-.12),-.13,2.72,.17,.2,.12,rng,6,2)
        g.beam((s*B,.02,E+.12),(0.,.02,N+.2),.12,.16,band)
        w.streng(g,(s*B,.03,E+.16),(0.,.03,N+.26),.16,.06,rng,.3)
        for z in (.62,1.3,1.98):
            stroken(g,z,.06,-B if s < 0 else .5,-.5 if s < 0 else B,[],band,0.,.012)
    # Choir: half an octagon at the left end.
    hoek = [(-L,-B),(-L-1.02,-B*.42),(-L-1.02,B*.42),(-L,B)]
    for (a,b),(c,e) in zip(hoek,hoek[1:]):
        l = hypot(c-a,e-b)
        g = K.child(.5*(a+c),.5*(b+e),0.,atan2(b-e,a-c)*180/pi)
        gaten = []
        if b < .5:
            kerkraam(g,gaten,0.,.66,.58,1.7,band)
        muur(g,[(-.5*l,-.15),(.5*l,-.15),(.5*l,E),(-.5*l,E)],gaten,steen)
        g.box(0.,-.03,E-.03,l+.06,.1,.12,band)
        w.streng(g,(-.5*l,-.02,E+.03),(.5*l,-.02,E+.03),.2,.09,rng,.3)
        K.face([(c-.06,e*1.03,E+.02),(a-.06,b*1.03,E+.02),(-L,0.,N)],'Leien')
    for x,y in hoek[1:3]:
        K.child(x,y,0.,-60. if y < 0 else 60.).box(0.,-.12,1.1,.2,.42,2.5,steen)
    w.streng(K,(-L,0.,N-.02),(L-.05,0.,N-.02),.2,.09,rng,.5)
    # Ridge turret with an open lantern.
    t = K.child(1.25,0.,N-.42)
    ringen(t,[(0.,.36),(.52,.3),(.56,.34),(.6,.34)],'Leien steil',8)
    for i in range(8):
        a = pi/8+i*pi/4
        t.tube((.29*cos(a),.29*sin(a),.6),(.27*cos(a),.27*sin(a),.98),.032,'Wit',n=4)
    t.box(0.,0.,.62,.3,.3,.04,'Galmgat')
    ringen(t,[(.97,.35),(1.02,.35),(1.1,.22),(1.62,.02)],'Leien steil',8)
    t.tube((0.,0.,1.6),(0.,0.,1.82),.012,'Goud',n=4)
    w.streng(t,(-.24,-.2,1.03),(.24,-.2,1.03),.1,.05,rng,.2)
    schijnwerper(K,'Grote Kerk • schijnwerper',(3.4,-6.2,.3),110.,.6,'ffc983',(.6,-B,2.2))
    schijnwerper(K,'Grote Kerk • schijnwerper west',(8.2,-1.2,.3),70.,.5,'ffc983',(L,0.,2.2))


BONIF = -6.45, 33.


def bonifatius():
    """The neo-Gothic spire, behind the Great Church."""
    x, d = BONIF
    z = grond(d)
    hoog = lens.at(0.,.352,d)[1]-z
    f = Frame('Bonifatius',x,d,z,-24.)
    w, rng = Wit('Bonifatius • sneeuw'), Random(7)
    s = hoog/8.6
    steen, band = 'Steen rood', 'Zandsteen'
    f.box(0.,2.2*s,1.05*s,1.75*s,4.2*s,2.4*s,steen)
    for q in (-1,1):
        v = [(q*1.*s,.1*s,2.2*s),(q*1.*s,4.4*s,2.2*s),(0.,4.4*s,3.45*s),(0.,.1*s,3.45*s)]
        f.face(v if q > 0 else v[::-1],'Leien')
    lagen = (0.,1.5,.74), (1.5,2.9,.68), (2.9,4.25,.62)
    for z0,z1,a in lagen:
        for k in range(4):
            g = f.child(turn=90*k)
            gaten = []
            if k < 2:
                if z0 > 2.:
                    gaten = [(boog(q*.24*s,(z0+.18)*s,.27*s,.94*s,1.35,4),.07*s,'Galmgat',band) for q in (-1,1)]
                else:
                    gaten = [(boog(0.,(z0+.26)*s,.34*s,.9*s,1.35,4),.07*s,'Kerkruit',band)]
            muur(g,[(-a*s,(z0-.05)*s),(a*s,(z0-.05)*s),(a*s,z1*s),(-a*s,z1*s)],gaten,steen,-a*s)
            for rand,*_ in gaten:
                omlijst(g,rand,.035*s,band,-a*s,.014)
            g.box(0.,-(a+.02)*s,z1*s,2*(a+.06)*s,.1*s,.09*s,band)
            for q in (-1,1):
                g.box(q*(a-.06)*s,-(a+.07)*s,.5*(z0+z1)*s,.15*s,.18*s,(z1-z0)*s,steen)
                g.box(q*(a-.06)*s,-(a+.07)*s,(z1-.03)*s,.19*s,.22*s,.07*s,band)
            w.streng(g,(-a*s,-(a+.03)*s,(z1+.045)*s),(a*s,-(a+.03)*s,(z1+.045)*s),.12*s,.05*s,rng,.4)
    for i in range(4):
        a = pi/4+i*pi/2
        p, q = .8*s*cos(a), .8*s*sin(a)
        ringen(f,[(4.2*s,.1*s),(4.62*s,.09*s),(4.64*s,.12*s),(5.2*s,.006*s)],band,4,pi/4,True,p,q)
        # Gables at the foot of the spire.
        g = f.child(turn=90*i)
        g.face([(-.4*s,-.6*s,4.27*s),(.4*s,-.6*s,4.27*s),(0.,-.6*s,4.98*s)],steen)
        g.face([(.4*s,-.6*s,4.27*s),(.1*s,-.2*s,4.98*s),(0.,-.6*s,4.98*s)],'Leien steil')
        g.face([(-.4*s,-.6*s,4.27*s),(0.,-.6*s,4.98*s),(-.1*s,-.2*s,4.98*s)],'Leien steil')
        w.streng(g,(-.38*s,-.6*s,4.3*s),(0.,-.6*s,5.*s),.07*s,.04*s,rng,.3)
        w.streng(g,(.38*s,-.6*s,4.3*s),(0.,-.6*s,5.*s),.07*s,.04*s,rng,.3)
    ringen(f,[(4.24*s,.55*s),(5.4*s,.37*s),(6.9*s,.18*s),(8.3*s,.02*s)],'Leien steil',8)
    for zz,r in ((5.42,.385),(6.3,.272),(7.2,.155)):
        ringen(f,[((zz-.03)*s,r*s),((zz+.03)*s,(r-.004)*s)],'Koper',8,None,False)
    f.tube((0.,0.,8.25*s),(0.,0.,8.6*s),.02*s,'Goud',n=4)
    f.tube((-.09*s,0.,8.46*s),(.09*s,0.,8.46*s),.016*s,'Goud',n=4)


def kanselarij():
    """The old chancery: a striped Renaissance front with a tall gable and a double stair."""
    m = maat(8.2)
    f = Frame('Kanselarij',-5.5,8.1,0.,-12.)
    w, rng = Wit('Kanselarij • sneeuw'), Random(21)
    B, L, E = 1.62, 1.9, 2.25
    top, steen, band = 3.45, 'Steen rood', 'Zandsteen'
    gaten, midden = [], [(.62,E),(.62,2.62),(.5,2.7),(.5,3.12),(.36,3.2),(.36,3.56),(.2,3.64),(.2,3.9),(0.,4.12)]
    omtrek = [(-B,-.1),(B,-.1),(B,E)]+midden+[(-x,z) for x,z in midden[-2::-1]]+[(-B,E)]
    xs = [-1.32,-.86,-.4,.4,.86,1.32]
    for x in xs:
        raam(f,gaten,x,.1,.24,.24,m,rng,.3,1,band)
        raam(f,gaten,x,.56,.27,.62,m,rng,.75,2,band)
        raam(f,gaten,x,1.46,.27,.56,m,rng,.6,2,band)
    gaten.append(([(-.17,.52),(.17,.52),(.17,1.16),(-.17,1.16)],.06,'Donkerrood',band))
    raam(f,gaten,0.,1.42,.32,.62,m,rng,.7,2,band)
    for x in (-.24,.24):
        raam(f,gaten,x,2.36,.22,.38,m,rng,.4,1,band)
    raam(f,gaten,0.,3.,.24,.36,m,rng,.4,1,band)
    muur(f,omtrek,gaten,steen)
    for i in range(24):
        z = .06+.17*i
        a = B if z < E else next(x for x,h in midden if h >= z)
        stroken(f,z,.05,-a,a,gaten,band,0.,.01,.03)
    for z in (.44,1.3,2.2):
        f.box(0.,-.03,z,2*B+.06,.1,.06,band)
        w.streng(f,(-B,-.04,z+.03),(B,-.04,z+.03),.1,.035,rng,.3)
    for x,z in midden[::2]+[(-x,z) for x,z in midden[::2]]:
        if x:
            ringen(f,[(z,.035),(z+.1,.03),(z+.22,.004)],band,4,pi/4,True,x*.94,.04)
    for x in (-.62,.62):                    # curls beside the gable
        f.prism([(x,E),(x+(.3 if x > 0 else -.3),E),(x,2.62)] if x > 0 else [(x-.3,E),(x,E),(x,2.62)],0.,.08,band)
        w.streng(f,(x*1.42,.04,E+.03),(x,.04,2.62),.1,.05,rng,.15)
    f.lump(0.,.02,4.24,.05,.05,.1,band,n=6)
    kant = midden+[(-x,z) for x,z in midden[-2::-1]]
    for (a,c),(p,q) in zip(kant,kant[1:]):
        f.face([(a,-.02,c),(a,.12,c),(p,.12,q),(p,-.02,q)],band)
        f.face([(p,.12,q),(a,.12,c),(a,.12,c-.4),(p,.12,q-.4)],steen)
        if abs(a-p) > .05:
            w.streng(f,(a,.05,c),(p,.05,q),.15,.05,rng,.2)
    f.face([(B,0.,-.1),(B,L,-.1),(B,L,E),(B,0.,E)],steen)
    f.face([(-B,L,-.1),(-B,0.,-.1),(-B,0.,E),(-B,L,E)],steen)
    f.face([(B,L,-.1),(-B,L,-.1),(-B,L,E),(B,L,E)],steen)
    t = B-.62
    hk = [(-B-.06,-.05,E),(B+.06,-.05,E),(B+.06,L+.06,E),(-B-.06,L+.06,E)]
    p, q = (-t,.5*L,top), (t,.5*L,top)
    for v in ([hk[0],hk[1],q,p],[hk[1],hk[2],q],[hk[2],hk[3],p,q],[hk[3],hk[0],p]):
        f.face(v,'Leien')
    w.streng(f,(-B,-.03,E+.02),(-.95,-.03,E+.02),.2,.09,rng,.3)
    w.streng(f,(.95,-.03,E+.02),(B,-.03,E+.02),.2,.09,rng,.3)
    w.streng(f,p,q,.18,.08,rng,.4)
    for x in (-1.15,1.15):                  # dormers and chimneys
        g = f.child(x,.24,E+.2)
        g.box(0.,.22,.16,.3,.5,.34,band)
        vlakje(g,0.,-.035,.16,.2,.24,ruit(rng,.6))
        g.face([(-.18,-.05,.33),(.18,-.05,.33),(0.,-.05,.52)],band)
        w.streng(g,(0.,-.04,.5),(0.,.4,.5),.24,.08,rng,.2)
        f.box(x*.8,.5*L,top+.1,.2,.18,.6,'Steen donker')
        w.hoop(f,x*.8,.5*L,top+.4,.13,.12,.06,rng,6,2)
        ROOK.append(f.p(x*.8,.5*L,top+.42))
    # The stair: two flights that meet before the door.
    for s in (-1,1):
        for i in range(7):
            z = .52-.075*i
            f.box(s*(.3+.075+.15*i),-.36,.5*z,.15,.42,z,'Hardsteen')
            f.box(s*(.3+.075+.15*i),-.36,z+.012,.14,.4,.024,'Stuifsneeuw')
        f.tube((s*.3,-.56,.84),(s*1.35,-.56,.3),.014,'IJzer',n=4)
        for i in range(5):
            x, z = .3+.26*i, .84-.134*i
            f.tube((s*x,-.56,z-.33),(s*x,-.56,z),.01,'IJzer',n=3)
        f.lump(s*1.42,-.56,.36,.06,.06,.09,band,n=6)
        f.box(s*1.42,-.56,.13,.12,.12,.3,band)
    f.box(0.,-.36,.26,.6,.42,.52,'Hardsteen')
    f.box(0.,-.36,.53,.58,.4,.024,'Stuifsneeuw')
    f.tube((-.3,-.56,.84),(.3,-.56,.84),.014,'IJzer',n=4)
    for x in (-.3,-.1,.1,.3):
        f.tube((x,-.56,.5),(x,-.56,.84),.01,'IJzer',n=3)
    f.light('Kanselarij • lamp',(0.,-1.5,.9),12.,.12,'ffc27a')


def waag():
    """The weigh house at the head of the canal, square under a hipped roof."""
    x, d = GX, 21.7
    m = maat(d)
    f = Frame('Waag',x,d,grond(d)-.02,-7.)
    w, rng = Wit('Waag • sneeuw'), Random(16)
    B, E, N = 1.24, 1.8, 3.05
    for k in range(4):
        g = f.child(turn=90*k)
        gaten = []
        if k in (0,1,3):
            for x in (-.72,0.,.72):
                gaten.append((boog(x,.1,.42,.76,1.,4),.07,'Ruit %d'%(2 if x else 4),'Zandsteen'))
                omlijst(g,boog(x,.1,.42,.76,1.,4),.04,'Zandsteen',-B,.014)
                raam(g,gaten,x,1.17,.29,.4,m,rng,.8,1,'Wit',-B)
        muur(g,[(-B,-.1),(B,-.1),(B,E),(-B,E)],gaten,'Steen rood',-B)
        for z in (.55,1.12,1.44,1.68):
            stroken(g,z,.045,-B,B,gaten,'Zandsteen',-B,.01,.03)
        for q in (-1,1):
            g.box(q*(B-.05),-B-.006,.8,.12,.03,1.9,'Zandsteen')
        # Canopy all round, on brackets.
        g.face([(-B-.4,-B-.4,.9),(B+.4,-B-.4,.9),(B,-B,1.08),(-B,-B,1.08)],'Pannen 1')
        g.face([(-B-.4,-B-.4,.86),(B+.4,-B-.4,.86),(B+.4,-B-.4,.9),(-B-.4,-B-.4,.9)],'Wit')
        w.streng(g,(-B-.3,-B-.2,.95),(B+.3,-B-.2,.95),.3,.08,rng,.4)
        for x in (-1.1,-.36,.36,1.1):
            g.tube((x,-B,.62),(x,-B-.34,.87),.016,'Wit',n=4)
        g.box(0.,-B-.06,E,2*B+.26,.16,.1,'Wit')
        w.streng(g,(-B-.1,-B-.08,E+.05),(B+.1,-B-.08,E+.05),.18,.08,rng,.4)
        g.face([(-B-.12,-B-.12,E+.05),(B+.12,-B-.12,E+.05),(.05,-.05,N),(-.05,-.05,N)],'Pannen 0')
        if k < 2:
            h = g.child(0.,-.82,E+.34)
            h.box(0.,.2,.14,.36,.5,.36,'Steen rood')
            vlakje(h,0.,-.056,.15,.2,.22,ruit(rng,.7))
            h.face([(-.24,-.06,.3),(.24,-.06,.3),(0.,-.06,.54)],'Zandsteen')
            w.streng(h,(0.,-.05,.5),(0.,.4,.5),.3,.1,rng,.2)
    ringen(f,[(N-.05,.17),(N+.1,.17),(N+.12,.2),(N+.17,.2),(N+.38,.02)],'Lood',4,pi/4)
    f.tube((0.,0.,N+.36),(0.,0.,N+.62),.012,'Goud',n=4)
    f.light('Waag • lamp',(-.4,-2.6,1.2),16.,.15,'ffbe72')


# --- Trees in hoarfrost, reeds -----------------------------------------------------------------------

for i,tone in enumerate(('8d95a8','a3acbe','b9c2d2','cdd5e2','dde3ed','eaeef5','f6f4f3')):
    etmaal(surface('Rijp %d'%i,tone,.7).name,dict(night=.95,dawn=.95,day=.8,evening=.92,dusk=.95))


def rijpboom(f, h, rng, naam, breed=.36, takken=18, twijgen=8, blad=18, stam=.3, fijn=1.):
    """A bare old tree, white with frost: dark limbs, and fans of fine twigs that carry the crystals."""
    r0, lut = .021*h+.01, rng.uniform(-.03,.03)*h
    f.tube((0.,0.,-.1),(lut,0.,stam*h),r0*1.25,'Schors',r0*.86,n=7)
    f.tube((lut,0.,stam*h),(1.5*lut,.01*h,.72*h),r0*.86,'Schors',r0*.3,n=6)
    kroon = f.child(name='Linden canopy • '+naam)
    eerst = len(kroon.parts.faces)
    fase = rng.random()*6.
    for i in range(takken):
        t = (i+.5)/takken
        a = fase+2.39996*i
        # The ends lie on a broad oval, the forks low on the stem.
        hoogte = .36+.58*t**.8
        ver = breed*sqrt(max(.08,1.-((hoogte-.62)/.4)**2))*rng.uniform(.82,1.12)
        p = (lut*min(1.5,1.+t),0.,h*(stam+.36*t))
        q = (.55*ver*h*cos(a)+lut,.55*ver*h*sin(a),h*(.5*(p[2]/h+hoogte)-.02))
        e = (ver*h*cos(a+.15)+lut,ver*h*sin(a+.15),h*(hoogte+.03))
        f.tube(p,q,r0*(.5-.2*t),'Schors',r0*.3,n=5)
        f.tube(q,e,r0*.3,'Schors',r0*.1,n=4)
        for j in range(twijgen):
            u = .12+.95*(j+rng.random()*.7)/twijgen
            s, z = (p,q) if u < .5 else (q,e), None
            k = 2*u if u < .5 else 2*u-1
            x, y, z = (m+(n-m)*k for m,n in zip(*s))
            v = a+(-1)**j*rng.uniform(.25,1.25)
            l = h*rng.uniform(.09,.17)
            uit = x+l*cos(v), y+l*sin(v), z+h*rng.uniform(-.005,.085)
            leaf(kroon,(x,y,z),1.05*l,.0045*h*fijn,v,uit[2]-z,'Rijp 0')
            for m in range(blad):
                g = rng.uniform(.08,1.05)
                x_, y_, z_ = x+(uit[0]-x)*g, y+(uit[1]-y)*g, z+(uit[2]-z)*g
                ton = 2.1+5.*(z_/h-.36)+rng.uniform(-1.2,1.6)
                leaf(kroon,(x_,y_,z_),h*rng.uniform(.04,.105)*fijn,h*rng.uniform(.0028,.0062)*fijn,v+rng.uniform(-1.2,1.2),h*rng.uniform(-.05,.06)*fijn,'Rijp %d'%min(6,max(0,round(ton))))
    kroon.finish_crown(eerst)


def knotwilg(f, h, rng, naam='knotwilgen'):
    """A pollard willow: a thick bent stem with a head of straight shoots."""
    lut = rng.uniform(-.06,.06)*h
    f.tube((0.,0.,-.15),(lut,0.,.46*h),.075*h,'Schors',.06*h,n=8)
    f.lump(lut,0.,.48*h,.105*h,.1*h,.07*h,'Schors',rng,n=8,bands=4)
    Wit('Wilgen • sneeuw').hoop(f,lut,0.,.525*h,.085*h,.08*h,.04*h,rng,7,2)
    kroon = f.child(name='Linden canopy • '+naam)
    eerst = len(kroon.parts.faces)
    for i in range(46):
        a, s = 2.39996*i, sqrt((i+.5)/46)
        l = h*rng.uniform(.38,.54)
        x, y = lut+.07*h*s*cos(a), .07*h*s*sin(a)
        ver = l*(.1+.62*s)
        p = (x,y,.5*h)
        top = (x+ver*cos(a),y+ver*sin(a),.5*h+l*(1.-.26*s))
        leaf(kroon,p,hypot(top[0]-x,top[1]-y)+.001,.009*h,a,top[2]-p[2],'Rijp %d'%rng.choice((1,2,3)))
        for m in range(5):
            g = rng.uniform(.3,1.)
            x_, y_, z_ = (u+(v-u)*g for u,v in zip(p,top))
            leaf(kroon,(x_,y_,z_),h*rng.uniform(.04,.08),h*.009,a+rng.uniform(-1.2,1.2),h*rng.uniform(.03,.09),'Rijp %d'%rng.choice((2,3,4,5,5,6)))
    kroon.finish_crown(eerst)


def rietpol(kroon, x, y, h, n, rng, straal):
    """A tuft of reed, dry and rimed."""
    for _ in range(n):
        a, r = rng.random()*6.283, straal*sqrt(rng.random())
        u, v = x+r*cos(a), y+r*sin(a)
        l, helt, b = h*rng.uniform(.55,1.08), rng.uniform(-.3,.24)*h, h*rng.uniform(.005,.0095)
        w = rng.uniform(-.1,.1)*h
        mat = rng.choice(('Riet','Stro','Rijp 2','Rijp 4','Rijp 5'))
        kroon.face([(u-b,v,-.05*h),(u+b,v,-.05*h),(u+helt+.4*b,v+w,l),(u+helt-.4*b,v+w,l)],mat)
        if rng.random() < .55:
            kroon.face([(u+helt-1.9*b,v+w,l*.95),(u+helt+1.7*b,v+w,l*.92),(u+helt*1.12+2.8*b,v+w,l*1.09),(u+helt*1.15+.3*b,v+w,l*1.19)],rng.choice(('Riet','Rijp 5','Rijp 4','Rijp 6')))
        if rng.random() < .4:
            leaf(kroon,(u+.4*helt,v,.5*l),.34*h,b*2.4,rng.random()*6.283,.05*h,mat)


# --- People ----------------------------------------------------------------------------------------

def schaatser(f, h, rng, fijn=1, jas=None, muts=None, broek=None, arm=None, been=None, buk=None, sjaal=None):
    """A skater h metres tall who goes along -d, bent forward. fijn: 0 far, 1 middle, 2 near."""
    jas, muts, broek = jas or rng.choice(JASSEN), muts or rng.choice(MUTSEN), broek or rng.choice(BROEKEN)
    been, arm = been or rng.choice((-1,1)), arm or rng.choice(('rug','rug','rug','een','een','twee'))
    buk = rng.uniform(.25,1.) if buk is None else buk
    duw = rng.uniform(.35,1.)
    hel = -.05*been*duw                                                      # the body hangs over the gliding leg
    p = lambda x, y, z: ((x+hel*min(1.,max(0.,z-.06)/.42))*h,y*h,z*h)
    hz, by, bz = .485-.03*buk, -.13-.1*buk, .745-.075*buk
    hy = .07
    ky, kz = by-.115, bz+.115-.045*buk                                      # head
    nk = (5,6,8)[fijn]
    # Legs: one glides under the body, the other pushes off to the side.
    benen = ((-been,p(-been*.055,hy-.02,hz),p(-been*.062,-.075-.03*buk,.27),p(-been*.05,.045,.07)),
             (been,p(been*.06,hy-.01,hz),p(been*(.12+.05*duw),.03+.04*duw,.275),p(been*(.17+.13*duw),.12+.17*duw,.075)))
    for s,a,b,c in benen:
        f.tube(a,b,.062*h,broek,.046*h,n=(3,5,7)[fijn])
        f.tube(b,c,.045*h,broek,.03*h,n=(3,5,7)[fijn])
        if fijn:
            g = f.child(c[0],c[1],0.,(24. if s == been else 3.)*s*(1 if s == been else 0))
            g.box(0.,-.028*h,.058*h,.05*h,.16*h,.052*h,'Jas zwart')
            g.box(0.,-.045*h,.016*h,.012*h,.3*h,.03*h,'Staal')
            if fijn > 1:
                g.lump(0.,.03*h,.09*h,.034*h,.045*h,.04*h,'Jas zwart',n=6)
                f.lump(*b,.05*h,.05*h,.05*h,broek,n=6)
    # Body: a rounded back.
    if fijn:
        f.tube(p(0,hy+.02,hz-.02),p(0,.45*(hy+by)+.045,.5*(hz+bz)+.035),.092*h,jas,.108*h,n=nk)
        f.tube(p(0,.45*(hy+by)+.045,.5*(hz+bz)+.035),p(0,by,bz),.108*h,jas,.1*h,n=nk)
        f.lump(*p(0,hy+.02,hz),.095*h,.085*h,.08*h,broek,n=nk)
        f.lump(*p(0,by-.005,bz),.118*h,.085*h,.078*h,jas,n=nk)
    else:
        f.tube(p(0,hy+.03,hz-.03),p(0,by-.03,bz+.01),.09*h,jas,.1*h,n=nk)
    # Arms.
    la, ha = (.05 if fijn == 0 else .042)*h, .03*h
    for s in (-1,1):
        schouder = p(s*.115,by+.01,bz+.005)
        if arm == 'rug' or (arm == 'een' and s != been):
            elleboog, hand = p(s*.165,hy-.01,.5*(hz+bz)+.03), p(s*.028,hy+.065,hz+.1)
        else:
            voor = s == been if arm == 'een' else s == -been
            elleboog, hand = (p(s*.17,by-.03,bz-.14),p(s*.07,by-.2,bz-.12)) if voor else (p(s*.2,by+.14,bz-.02),p(s*.25,by+.3,bz+.02))
        if fijn:
            f.tube(schouder,elleboog,la,jas,.036*h,n=(3,4,6)[fijn])
            f.tube(elleboog,hand,.036*h,jas,.028*h,n=(3,4,6)[fijn])
            f.lump(*hand,.034*h,.036*h,.034*h,rng.choice(('Jas zwart','Jas rood','Jas wit','Jas zwart')),n=5,bands=2)
        elif s == been:
            f.tube(schouder,hand,la,jas,ha,n=3)
    # Head with a cap, a scarf, a glimpse of the face.
    f.tube(p(0,by-.05,bz+.03),p(0,ky+.02,kz-.03),.045*h,sjaal or jas,.04*h,n=(3,5,6)[fijn])
    f.lump(*p(0,ky,kz),.054*h,.064*h,.068*h,'Huid koud' if fijn > 1 else 'Huid',n=(4,6,8)[fijn],bands=3)
    f.lump(*p(0,ky+.016,kz+.03),.063*h,.072*h,.055*h,muts,n=(4,6,8)[fijn],bands=(3,3,4)[fijn])
    if fijn > 1:
        f.tube(p(0,ky+.012,kz+.006),p(0,ky+.012,kz+.03),.068*h,rng.choice(('Jas wit',muts,'Jas marine')),.066*h,n=8)
        if rng.random() < .5:
            f.lump(*p(0,ky+.03,kz+.09),.026*h,.026*h,.026*h,'Jas wit',n=6)
        f.lump(*p(0,ky-.064,kz-.012),.013*h,.016*h,.014*h,'Huid koud',n=5,bands=2)
        if rng.random() < .3:
            f.lump(*p(0,ky-.047,kz+.003),.049*h,.02*h,.013*h,'Zwart',n=6,bands=2)
    if fijn and rng.random() < .4:            # they set out hours before daybreak
        f.lump(*p(0,ky-.052,kz+.036),.02*h,.016*h,.016*h,'Hoofdlamp',n=5,bands=2)
    if fijn and rng.random() < (.45 if fijn > 1 else .3):
        # A small rucksack for dry gloves and the stamp card.
        f.lump(*p(0,.5*(hy+by)+.085,.5*(hz+bz)+.13),.07*h,.1*h,.055*h,rng.choice(('Jas zwart','Jas blauw','Jas rood','Jas grijs')),n=(4,6,8)[fijn],bands=3)


def mens(f, h, rng, fijn=1, doet='staat', jas=None, muts=None, broek=None):
    """Somebody in winter clothes, h metres tall, who looks along -d."""
    jas, muts, broek = jas or rng.choice(JASSEN), muts or rng.choice(MUTSEN), broek or rng.choice(BROEKEN)
    n = (4,6,8)[fijn]
    stap = .09*rng.choice((-1,1)) if doet == 'loopt' else 0.
    if fijn == 0:
        f.tube((0.,0.,0.),(0.,0.,.48*h),.062*h,broek,.08*h,n=3)
        f.tube((0.,0.,.4*h),(0.,0.,.82*h),.12*h,jas,.09*h,n=n)
        f.lump(0.,-.01*h,.9*h,.062*h,.066*h,.075*h,'Huid',n=n,bands=3)
        f.lump(0.,.012*h,.935*h,.07*h,.074*h,.06*h,muts,n=n,bands=2)
        return
    lang = doet != 'loopt' and rng.random() < .4
    for s in (-1,1):
        f.box(s*.062*h,(s*stap-.03)*h,.03*h,.07*h,.16*h,.055*h,'Leer')
        f.tube((s*.062*h,s*stap*h,.04*h),(s*.05*h,0.,.48*h),.045*h,broek,.06*h,n=(3,4,6)[fijn])
    f.tube((0.,0.,(.24 if lang else .4)*h),(0.,-.008*h,.79*h),(.15 if lang else .125)*h,jas,.095*h,n=n)
    f.lump(0.,-.006*h,.785*h,.12*h,.085*h,.05*h,jas,n=n,bands=3)
    for s in (-1,1):
        a = (s*.118*h,-.005*h,.775*h)
        hand = dict(staat=(s*.15*h,-.03*h,.47*h),loopt=(s*.16*h,(-.03-.9*s*stap)*h,.48*h),juicht=(s*.2*h,-.06*h,1.03*h),houdt=(s*.05*h,-.2*h,.62*h),wijst=(s*.15*h,-.28*h if s > 0 else -.02*h,(.8 if s > 0 else .47)*h),duwt=(s*.1*h,-.27*h,.56*h))[doet]
        if doet == 'juicht' and s < 0 and rng.random() < .5:
            hand = (s*.15*h,-.03*h,.47*h)
        b = tuple(.5*(p+q)+o for p,q,o in zip(a,hand,(s*.03*h,.02*h,-.02*h)))
        f.tube(a,b,.04*h,jas,.036*h,n=(3,4,6)[fijn])
        f.tube(b,hand,.036*h,jas,.03*h,n=(3,4,6)[fijn])
        f.lump(*hand,.034*h,.034*h,.034*h,'Leer' if fijn == 1 else rng.choice(MUTSEN),n=5,bands=2)
    f.tube((0.,-.012*h,.785*h),(0.,-.014*h,.85*h),.066*h,rng.choice(MUTSEN),.056*h,n=n)
    f.lump(0.,-.018*h,.895*h,.058*h,.064*h,.07*h,'Huid koud' if fijn > 1 else 'Huid',n=n,bands=3)
    f.lump(0.,-.002*h,.935*h,.067*h,.072*h,.056*h,muts,n=n,bands=3)
    if fijn > 1:
        f.tube((0.,-.002*h,.915*h),(0.,-.002*h,.94*h),.071*h,rng.choice(MUTSEN),.07*h,n=n)
        f.lump(0.,0.,1.*h,.026*h,.026*h,.026*h,'Jas wit',n=6)


def poppetje(naam, x, d, turn, rng, wat=mens, z=None, k=1., fijn=None, **o):
    """Put somebody at (x, d). The turn is where he looks: 0 at the viewer, 90 to the right."""
    s = maat(d)
    if fijn is None:
        u = abs(x*lens.scale(d,IJS))
        fijn = 2 if d < -34. and u < 24. else 1 if d < -9.5 else 0
    f = Frame(naam,x,d,(ijs(d)+.004) if z is None else z,turn)
    wat(f,1.75*k*s*rng.uniform(.95,1.05),rng,fijn,**o)
    return f


def hoofdlicht(f):
    """The pool of light that the headlamp of a leading skater throws on the ice ahead of him, once it is dark."""
    k = maat(S_*f.origin.x+C*f.origin.y)
    schijnwerper(f,'Hoofdlamp %d'%len(KOPLAMPEN),(0.,-.75*k,1.05*k),21.*k*k,.12*k,'ffe9bd',(0.,-3.6*k,0.))
    KOPLAMPEN.append(f)


KOPLAMPEN = []


def peloton(rng):
    """The two streams of the tour. Each keeps to its right."""
    tel = 0
    for richting,banen in ((1,(.3,.5,.7,.9)),(-1,(-.34,-.58,-.82))):
        for q in banen:
            s = rng.uniform(.0,1.6)
            while s < _lang[-1]-.5:
                n = rng.choice((1,2,2,3,3,4,5,6,8))
                stijl = rng.choice(('rug','rug','een',None))
                club = dict(jas=rng.choice(JASSEN[:9]),muts=rng.choice(MUTSEN)) if n > 3 and rng.random() < .7 else {}
                for i in range(n):
                    x, d, ux, ud = baanplek(s,q+rng.uniform(-.05,.05))
                    k = maat(d)
                    if s > _lang[-1]-.5:
                        break
                    if d > -4.2 and abs(q) > .7:
                        s += k
                        continue
                    if abs(x)*lens.scale(d,IJS) < 24.5 and (d > -6. or ver_van([(x,d)],_randen)[0] > .75*k) and vrij(x,d,.34*k):
                        f = poppetje('IJs • schaatsers %d'%(2 if d < -34. else 1 if d < -9.5 else 0),x,d,atan2(richting*ux,-richting*ud)*180/pi+rng.uniform(-6.,6.),rng,schaatser,arm=stijl,**club)
                        if i == 0 and n > 1 and -48. < d < -14. and len(KOPLAMPEN) < 18:
                            hoofdlicht(f)
                        tel += 1
                    s += k*rng.uniform(1.5,2.1)
                d = baanplek(s,0.)[1]
                s += maat(d)*(rng.uniform(2.4,8.) if d < -30. else rng.uniform(1.6,6.))
    print('SCHAATSERS',tel,flush=True)


# --- Backdrop --------------------------------------------------------------------------------------

def winterkleed(plaats, tone, shade, grain, bump=.02, pools=0., deel=WIT):
    """A white material for the kit: it asks for these tones and gets them with their own hours."""
    label = tone,plaats.haze,plaats.sky,shade,grain,bump,pools
    mat = surface('Distance • winter %s %d'%(tone,len(bd._kept)),tone,.8,0.,(bd._shade(tone,shade),(grain,)*3,bump))
    etmaal(mat.name,deel)
    bd._fade(mat,plaats.haze,plaats.sky)
    bd._kept[label] = mat


def winterdak(plaats, tone, dekking, schaal):
    """A tiled roof of the kit with snow in patches."""
    mat = surface('Distance • dak %s %d'%(tone,len(bd._kept)),tone,.8,0.,(bd._shade(tone,.72),(1.7,)*3,.02))
    sneeuw_op(mat.name,dekking,schaal,(1.,1.,1.),.02)
    bd._fade(mat,plaats.haze,plaats.sky)
    bd._kept[tone,plaats.haze,plaats.sky,.72,1.7,.02,0.] = mat


DAKTONEN = 'b5603f', 'a04c36', 'c27350', '59606d', '8a4434'
_wl, _wr = (np.array([p for p in w if p[1] >= 0.]) for w in (wal_links,wal_rechts))
_wl = _wl[_wl[:,1].argsort()]


def oever_links(d):
    return float(np.interp(d,_wl[:,1],_wl[:,0]))


def oever_rechts(d):
    return float(np.interp(d,_wr[:,1],_wr[:,0]))


LUCHT = .42                               # how much of the colour of the low sky lies in the air over the plain
STAD = 19.5, 45.                          # where the city of the kit begins and ends


def binnenstad():
    s = bd.City('Stad',581,near=STAD[0],far=STAD[1],top=.45,turn=.36,shrink=.62,cell=(6.6,5.4),storey=.58,pitch=.4,street=.4,haze=(.05,.28),sky=.12)
    s.base = lambda d: grond(d)-.03
    for t,k in zip(DAKTONEN,(.62,.55,.7,.66,.72)):
        winterdak(s,t,k,2.6)
    winterkleed(s,'b9c0cd',.82,.8,pools=.5)
    winterkleed(s,'e2e8f2',.7,.9)
    for t in ('b4bccb','c9d0dd','a5aebf'):
        winterkleed(s,t,.55,4.2,.09)
    s.reserve(GX,20.6,3.4,6.4)
    s.reserve(BONIF[0],BONIF[1]+1.4,2.6,5.6)
    s.reserve(-9.4,18.,11.4,3.)
    s.reserve(.63,42.4,3.2,2.4)
    s.reserve(13.4,41.,4.6,3.)
    s.avenue([(-1.9,24.),(-.6,32.),(.2,41.)],1.,trees=False)
    s.fill(('old','old','old','quarter','quarter'),walls=('a4553f','c09a68','8a5a46','e6ddcb','b87a63','d8c3a0'),roofs=DAKTONEN,trees=('b4bccb','c9d0dd','a5aebf'),
           floors=(2,2,3,3),old=('gable','gabled','gable','gabled'),parks=.05,squares=.05,leafy=.8,lit=.4,lamps=5,paving='b9c0cd',lawn='e2e8f2',rise=.46,apron=.5,fit=True,
           where=lambda x,d: STAD[0]-.4 < d < STAD[1]-9.*float(bd._noise(np.array(.13*x),np.array(3.),4)) and oever_links(d)+1.2 < x < oever_rechts(d)-1.)
    s.stats()
    return s


def friesland():
    """The plain behind the town, white and level to the horizon."""
    land = bd.plain('Friesland',77,near=STAD[1]-1.,far=190.,top=.402,turn=.22,shrink=.34,cell=(13.5,6.4),haze=(.24,.9),sky=LUCHT,fill=False,woods=.004,villages=0.)
    land.base = lambda d: grond(d)-.06
    ver = dict(night=.92,dawn=.92,day=.86,evening=.88,dusk=.95)
    for t in (velden := ('e3e9f3','dae2ee','ebeff6','d2dbe9','e0e6f0')):
        winterkleed(land,t,.84,1.4,deel=ver)
    for t in DAKTONEN[:3]:
        winterdak(land,t,.66,3.)
    winterkleed(land,'c3ccdb',.82,.8,pools=.12)
    winterkleed(land,'dde4ef',.7,.9,deel=ver)
    for t in ('a9b3c6','bcc5d5'):
        winterkleed(land,t,.55,4.2,.09)
    land.fill(kinds=land.farmland,paving='c3ccdb',lawn='dde4ef',lamps=0,glow=.12,roofs=DAKTONEN[:3],walls=('a4553f','c9a883','d8cdb8'),trees=('a9b3c6','bcc5d5'),crops=velden,leafy=.09)
    land.stats()
    return land


for _i,(_t,_s) in enumerate((('b9573a','843a29'),('c9653c','96452a'),('a94f38','783326'))):
    sneeuw_op(surface('Boerendak %d'%_i,_t,.8,texture=(_s,(2.4,)*3,.01)).name,.46,1.5)


def gladde_bomen(ob):
    """Soft crowns between the flat walls and roofs of one batch."""
    if ob:
        zacht = [i for i,m in enumerate(ob.data.materials) if 'Rijp' in m.name]
        idx = np.zeros(len(ob.data.polygons),np.int32)
        ob.data.polygons.foreach_get('material_index',idx)
        ob.data.polygons.foreach_set('use_smooth',np.isin(idx,zacht))
    return ob


def bol(b, x, y, z, r, mat, hoog=1., n=7):
    """A round bush of a few faces."""
    k, rijen = len(b.vs), ((-.75,.62),(-.1,1.),(.5,.8))
    b.add([(x+r*s*cos(2*pi*i/n+j),y+r*s*sin(2*pi*i/n+j),z+r*hoog*(1.+c)) for j,(c,s) in enumerate(rijen) for i in range(n)]+[(x,y,z+2.*r*hoog)],
          [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(2) for i in range(n)]+[(2*n+i,2*n+(i+1)%n,3*n) for i in range(n)],mat)


def boompje(b, x, y, h, rng):
    b.tube((x,y,0.),(x,y,.4*h),.03*h,'Schors',n=4)
    for _ in range(3):
        bol(b,x+rng.uniform(-.13,.13)*h,y+rng.uniform(-.13,.13)*h,rng.uniform(.26,.5)*h,rng.uniform(.17,.25)*h,rng.choice(('Rijp 1','Rijp 2','Rijp 3','Rijp 4')),1.05)


def zadel(b, w, l, h, top, wand, dak, x=0., y=0., z=0.):
    """A house with a saddle roof, ridge along y."""
    b.block(x,y,z+.5*h,w,l,h,wand)
    o = .06*w
    for s in (-1,1):
        v = [(x+s*(.5*w+o),y-.5*l-o,z+h-.5*o),(x+s*(.5*w+o),y+.5*l+o,z+h-.5*o),(x,y+.5*l+o,z+top),(x,y-.5*l-o,z+top)]
        b.face(v if s > 0 else v[::-1],dak)
        b.face([(x-.5*w,y+s*.5*l,z+h),(x+.5*w,y+s*.5*l,z+h),(x,y+s*.5*l,z+top-.4*o)][::1 if s < 0 else -1],wand)


def stelp(k, rng):
    """A Frisian farm: one huge pyramid of a roof on low walls, with a yard of old trees. k turns real metres into those of the scene."""
    b = city_parts()
    w, l, h, top = 10.*k, 11.5*k, 2.7*k, 14.*k
    b.block(0,0,.5*h,2*w,2*l,h,'Steen rood')
    o, r = .9*k, 1.6*k
    p, q = (0.,-r,top), (0.,r,top)
    hoek = [(-w-o,-l-o,h-.3*k),(w+o,-l-o,h-.3*k),(w+o,l+o,h-.3*k),(-w-o,l+o,h-.3*k)]
    dak = 'Boerendak %d'%rng.choice((0,1,2))
    for v in ([hoek[0],hoek[1],p],[hoek[1],hoek[2],q,p],[hoek[2],hoek[3],q],[hoek[3],hoek[0],p,q]):
        b.face(v,dak)
    b.block(0.,0.,top,.8*k,2.4*r,.9*k,'Wit')
    b.block(-.45*w,.1*l,.62*top,1.*k,1.*k,3.4*k,'Steen donker')
    for x in (-7.4,-4.6,-1.8,1.8):
        b.face([(x*k+i*.7*k,-l-.05*k,1.*k+j) for i,j in ((-1,0.),(1,0.),(1,1.4*k),(-1,1.4*k))],'Wit')
        b.face([(x*k+i*.5*k,-l-.1*k,1.15*k+j) for i,j in ((-1,0.),(1,0.),(1,1.1*k),(-1,1.1*k))],'Ruit 4' if x > 0 else 'Ruit 0')
    b.face([(w*.42,-l-.05*k,.05*k),(w*.86,-l-.05*k,.05*k),(w*.86,-l-.05*k,2.5*k),(w*.42,-l-.05*k,2.5*k)],'Grachtengroen')
    zadel(b,8.*k,14.*k,2.6*k,6.6*k,'Teerhout','Boerendak 2',17.*k,4.*k)
    for _ in range(4):
        a = rng.uniform(.3,2.9)
        boompje(b,17.5*k*cos(a)*1.25,16.5*k*sin(a),rng.uniform(8.,13.)*k,rng)
    return b


def terpkerk(k, rng):
    """A village on its mound: a brick church, whose tower has a saddle roof, and a ring of small houses."""
    b = city_parts()
    n, rijen = 18, ((0.,34.),(1.4,29.),(3.,20.))
    b.add([(r*k*1.25*cos(2*pi*i/n),r*k*sin(2*pi*i/n),z*k) for z,r in rijen for i in range(n)],
          [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(2) for i in range(n)]+[tuple(range(2*n,3*n))],'Sneeuw')
    z = 3.*k
    b.block(4.*k,0.,z+3.4*k,20.*k,8.*k,6.8*k,'Steen rood')
    for s in (-1,1):
        v = [(-6.*k,s*4.5*k,z+6.6*k),(14.6*k,s*4.5*k,z+6.6*k),(14.6*k,0.,z+11.6*k),(-6.*k,0.,z+11.6*k)]
        b.face(v if s < 0 else v[::-1],'Leien')
    b.face([(14.*k,-4.*k,z+6.8*k),(14.*k,4.*k,z+6.8*k),(14.*k,0.,z+11.2*k)],'Steen rood')
    for x in (-3.,1.,5.,9.):
        b.face([(x*k+i*.8*k,-4.05*k,z+1.8*k+j) for i,j in ((-1,0.),(1,0.),(1,2.6*k),(0,3.6*k),(-1,2.6*k))],'Kerkruit')
    x = -9.*k
    b.block(x,0.,z+8.5*k,6.4*k,6.4*k,17.*k,'Steen rood')
    for s in (-1,1):
        v = [(x-3.2*k,s*3.7*k,z+16.6*k),(x+3.2*k,s*3.7*k,z+16.6*k),(x+3.2*k,0.,z+22.5*k),(x-3.2*k,0.,z+22.5*k)]
        b.face(v if s < 0 else v[::-1],'Leien')
        b.face([(x+s*3.21*k,-3.2*k,z+16.6*k),(x+s*3.21*k,3.2*k,z+16.6*k),(x+s*3.21*k,0.,z+22.4*k)][::s],'Steen rood')
        b.face([(x+s*1.2*k+i*.7*k,-3.25*k,z+12.*k+j) for i,j in ((-1,0.),(1,0.),(1,2.4*k),(0,3.2*k),(-1,2.4*k))],'Galmgat')
    for i in range(8):
        a = 2*pi*(i+.5)/8+rng.uniform(-.2,.2)
        zadel(b,6.*k,8.5*k,2.8*k,6.4*k,rng.choice(('Steen rood','Steen geel','Pleister')),'Boerendak %d'%rng.choice((0,1,2)),31.*k*cos(a)*1.2,26.*k*sin(a),.7*k)
    for i in range(6):
        a = 2*pi*i/6+rng.uniform(-.3,.3)
        boompje(b,20.*k*cos(a)*1.3,17.*k*sin(a),rng.uniform(8.,12.)*k+3.*k,rng)
    return b


def friesland_vol(rng):
    """What stands on the plain: farms like pyramids, villages on mounds, mills, turbines, and lakes full of dots."""
    def nevel(d):
        return .24+.62*min(1.,max(0.,(d-STAD[1])/(190.-STAD[1])))**.75
    def zet(delen, naam, x, d, turn=0., diep=.02):
        gladde_bomen(bd.put(delen,naam,x,d,land.ground(x,d)-diep,turn,haze=nevel(d),sky=LUCHT,paint=True))
    def bij(u, d):
        return u/lens.scale(d,grond(d)), d
    def k(d):
        return .155*(d/50.)**-.62
    # Frozen lakes and straight ditches.
    vlak = [surface('Meer %d'%i,t,.35).name for i,t in enumerate(('9fbdd3','b4cbdc'))]
    for naam in vlak:
        etmaal(naam)
    for i,(u,d,w,l) in enumerate(((-13.6,56.,6.4,3.6),(-4.2,64.,4.6,4.6),(14.6,72.,8.6,6.4),(-18.,92.,10.,9.),(4.6,104.,7.4,9.),(21.,118.,12.,12.))):
        x, d = bij(u,d)
        b, n = city_parts(), 26
        fase = rng.random()*6.
        rand = [(w*(1.+.16*sin(2*a+fase)+.1*sin(5*a))*cos(a),l*(1.+.14*sin(3*a+fase))*sin(a)) for a in (2*pi*j/n for j in range(n))]
        z0 = land.ground(x,d)
        for r,dz,mat in ((1.07,.035,'Daksneeuw'),(1.,.05,vlak[i%2])):
            for j in range(n):
                (p,q), (e,f) = rand[j], rand[(j+1)%n]
                b.face([(0.,0.,dz),(p*r,q*r,land.ground(x,d+q*r)-z0+dz),(e*r,f*r,land.ground(x,d+f*r)-z0+dz)],mat)
        for _ in range(34 if d < 80. else 16):   # skaters
            a, r = rng.random()*6.283, sqrt(rng.random())*.86
            p, q = w*r*cos(a), l*r*sin(a)
            h = 1.9*k(d)
            b.block(p,q,land.ground(x,d+q)-z0+.05+.5*h,.42*h,.3*h,h,rng.choice(('Jas zwart','Jas marine','Jas rood','Jas oranje','Jas zwart')))
        for j in range(3 if d < 110. else 0):      # ice yachts
            a = rng.random()*6.283
            p, q = .55*w*cos(a), .5*l*sin(a)
            z, h = land.ground(x,d+q)-z0+.06, 7.*k(d)
            b.face([(p,q,z+.1*h),(p+.55*h,q,z+.1*h),(p+.03*h,q,z+h)],'Zeil')
            b.face([(p,q,z+.1*h),(p+.03*h,q,z+h),(p+.55*h,q,z+.1*h)],'Zeil')
            b.block(p+.15*h,q,z+.05*h,.9*h,.1*h,.07*h,'Eikenhout')
        zet(b,'Meer %d'%i,x,d,0.,0.)
    b = city_parts()
    for u0,u1 in ((-30.,-15.),(-21.,-9.6),(-11.4,-5.4),(-2.6,-1.6),(6.6,2.4),(11.6,6.),(19.4,9.6),(27.,14.6)):
        P = []
        for i in range(25):
            d = 50.+118.*(i/24)**1.5
            x = (u0+(u1-u0)*(1.-(1.-i/24)**1.6))/lens.scale(d,grond(d))
            P.append((x,d))
        for (x,d),(e,f) in zip(P,P[1:]):
            w, v = .24*(d/50.)**-.2, .24*(f/50.)**-.2
            b.face([(x-w,d,land.ground(x,d)+.03),(x+w,d,land.ground(x,d)+.03),(e+v,f,land.ground(e,f)+.03),(e-v,f,land.ground(e,f)+.03)],vlak[1])
    ob = bd.veil(b,.42,0.,LUCHT).draw('Valley • sloten',0,0,0)
    ob.visible_shadow = False
    for i,(u,d) in enumerate(((-20.6,49.5),(-9.4,52.5),(-15.6,66.),(2.8,56.),(10.4,53.),(19.6,50.),(17.4,86.),(-7.6,84.),(7.2,76.),(-23.,78.),(23.4,64.),(-12.4,112.),(11.8,108.))):
        x, d = bij(u,d)
        zet(stelp(k(d),rng),'Stelp %d'%i,x,d,rng.uniform(-.6,.6))
    for i,(u,d) in enumerate(((-17.4,76.),(9.4,92.),(-2.8,118.),(20.4,104.),(-21.6,128.),(5.8,146.))):
        x, d = bij(u,d)
        zet(terpkerk(k(d),rng),'Terp %d'%i,x,d,rng.uniform(-.5,.4))
    for i,(u,d,h,a) in enumerate(((-12.2,58.5,2.5,.5),(15.4,60.,2.4,.2),(-5.8,98.,2.,.8),(22.6,84.,2.1,.4),(-20.4,106.,1.8,.1))):
        x, d = bij(u,d)
        zet(bd.windmill(h),'Molen %d'%i,x,d,-.5+.3*i)
    for i in range(9):
        u, d = ((-19.4+2.15*i),150.-2.*i) if i < 5 else (13.2+2.3*(i-5),142.+3.*i)
        x, d = bij(u,d)
        zet(bd.turbine(4.1-.1*i,angle=.4+.7*i),'Windmolen %d'%i,x,d,.25)
    # Lines of old trees along the dykes.
    b = city_parts()
    for (u0,d0),(u1,d1),n in (((-24.,72.),(-10.,76.),17),((8.,82.),(24.,79.),19),((-13.,98.),(3.,94.),15),((7.,122.),(25.,116.),13)):
        for i in range(n):
            t = i/(n-1)
            x, d = bij(u0+(u1-u0)*t+rng.uniform(-.1,.1),d0+(d1-d0)*t)
            c = city_parts()
            boompje(c,0.,0.,rng.uniform(8.,12.)*k(d),rng)
            z = land.ground(x,d)-.02
            for vlak_,s in zip(c.fs,c.ids):
                b.face([(c.vs[j][0]+x,c.vs[j][1]+d,c.vs[j][2]+z) for j in vlak_],list(c.slots)[s])
    ob = gladde_bomen(bd.veil(b,.5,0.,LUCHT).draw('Valley • dijkbomen',0,0,0))
    ob.visible_shadow = False


# --- Stalls, straw, music and flags on the ice --------------------------------------------------------

surface('Paard','2b2624',.5)
surface('Emaille','e9ecea',.3)


def baal(f, x, y, z, m, rng, turn=0., wit=True):
    """A bale of straw with its strings, loose stalks and a cap of snow."""
    g = f.child(x,y,z,turn)
    l, b, h = 1.02*m, .5*m, .42*m
    g.shape([(i*(.5*l-.02*m*(k > 0)),j*(.5*b-.02*m*(k > 0)),.5*h+k*.5*h) for k in (-1,1) for j in (-1,1) for i in (-1,1)],_box,rng.choice(('Stro','Stro','Stro licht')))
    for s in (-.27,.24):
        g.box(s*l,0.,.5*h,.022*m,b+.02*m,h+.018*m,'Touw')
    for _ in range(7):
        leaf(g,(rng.uniform(-.5,.5)*l,-.5*b,rng.uniform(.0,1.)*h),.26*m,.022*m,rng.uniform(-2.6,-.5),rng.uniform(-.1,.12)*m,'Stro licht')
    if wit:
        Wit('Balen • sneeuw').streng(g,(-.47*l,.02*m,h-.012*m),(.47*l,.02*m,h-.012*m),b*.8,.09*m,rng,.34*m)


def lampjes(f, a, b, zak, n, r):
    """A cord with round lamps between two points of a frame."""
    def koord(t):
        return tuple(p+(q-p)*t for p,q in zip(a[:2],b[:2]))+(a[2]+(b[2]-a[2])*t-zak*4*t*(1-t),)
    for i in range(n):
        f.tube(koord(i/n),koord((i+1)/n),.18*r,'Zwart',n=3)
        x, y, z = koord((i+.5)/n)
        f.lump(x,y,z-1.1*r,r,r,1.15*r,'Lampion',n=6)


def ketel(f, x, y, z, m, vol='Soep'):
    """A copper kettle, filled to the brim."""
    ringen(f,[(z,.2*m),(z+.1*m,.29*m),(z+.34*m,.29*m),(z+.4*m,.26*m)],'Koper',10,None,False,x,y)
    ringen(f,[(z+.36*m,.255*m),(z+.375*m,.25*m)],vol,10,None,True,x,y)
    for s in (-1,1):
        f.line([(x+s*.29*m,y-.05*m,z+.28*m),(x+s*.36*m,y-.05*m,z+.3*m),(x+s*.36*m,y+.05*m,z+.3*m),(x+s*.29*m,y+.05*m,z+.28*m)],.016*m,'IJzer',4)


def kraam(naam, x, d, turn, rng, kleur, w=3.6, watt=14., klanten=5, stoom=True, bord=True):
    """A stall on the ice with pea soup and hot chocolate under a striped awning."""
    m, sn = maat(d), Wit('Kramen • sneeuw')
    f = Frame(naam,x,d,ijs(d),turn)
    b, l = w*m, 2.1*m
    f.box(0.,0.,.05*m,b+.3*m,l+.5*m,.1*m,'Planken')
    for s in (-1,1):
        for y,h in ((-.5*l,2.3),(.5*l,2.3)):
            f.box(s*.5*b,y,.5*h*m,.09*m,.09*m,h*m,'Eikenhout')
        # Canvas sides.
        for i in range(4):
            y0, y1 = -.18*l+.68*l*i/4, -.18*l+.68*l*(i+1)/4
            v = [(s*(.5*b-.01*m),y0,.1*m),(s*(.5*b-.01*m),y1,.1*m),(s*(.5*b-.01*m),y1,2.25*m),(s*(.5*b-.01*m),y0,2.25*m)]
            f.face(v if s > 0 else v[::-1],kleur[i%2])
            f.face(v[::-1] if s > 0 else v,kleur[i%2])
    n = max(8,round(w*2.8))//2*2
    for i in range(n):
        x0, x1 = -.5*b+b*i/n, -.5*b+b*(i+1)/n
        f.face([(x0,.5*l,.1*m),(x1,.5*l,.1*m),(x1,.5*l,2.3*m),(x0,.5*l,2.3*m)],kleur[i%2])
        x0, x1 = 1.09*x0, 1.09*x1
        for s in (-1,1):
            y0 = s*(.5*l+.34*m)
            v = [(x0,y0,2.16*m),(x1,y0,2.16*m),(x1,0.,2.94*m),(x0,0.,2.94*m)]
            f.face(v if s < 0 else v[::-1],kleur[i%2])
            onder = [(q[0],q[1],q[2]-.025*m) for q in v]
            f.face(onder[::-1] if s < 0 else onder,kleur[i%2])
        y0 = -.5*l-.34*m
        c = .5*(x0+x1)
        f.face([(x0,y0-.004,1.94*m),(c,y0-.004,1.86*m),(x1,y0-.004,1.94*m),(x1,y0-.004,2.17*m),(x0,y0-.004,2.17*m)],kleur[(i+1)%2])
    for s in (-1,1):
        v = [(s*.545*b,-.5*l-.34*m,2.16*m),(s*.545*b,.5*l+.34*m,2.16*m),(s*.545*b,0.,2.94*m)]
        f.face(v if s > 0 else v[::-1],kleur[0])
    # Snow that slid halfway down the awning.
    for s in (-1,1):
        rijen = []
        for i in range(17):
            u = i/16
            r = .34+.16*sin(5.1*u*pi+s)+rng.uniform(-.05,.05)
            rijen.append([f.p(1.08*b*(u-.5),s*(.5*l+.34*m)*t,2.94*m-.78*m*t+.1*m*k) for t,k in ((-.02,1.),(.5*r,1.05),(r,.7),(r+.03,.02))])
        sn.net(rijen)
    # Counter with kettles, bowls, bread and sausage.
    f.box(0.,-.5*l+.02*m,.56*m,b-.1*m,.06*m,.9*m,'Eikenhout')
    for i in range(1,8):
        f.box(-.5*b+b*i/8,-.5*l-.012*m,.56*m,.025*m,.012*m,.88*m,'Teerhout')
    f.box(0.,-.5*l-.02*m,1.03*m,b+.1*m,.62*m,.06*m,'Planken')
    top = 1.06*m
    ketel(f,-.28*b,-.5*l+.06*m,top,1.1*m)
    ketel(f,.02*b,-.5*l+.08*m,top,.92*m,'Chocola')
    for i in range(6):
        u, v = (.17+.062*i)*b, -.5*l-.16*m+.14*m*(i%2)
        ringen(f,[(top,.05*m),(top+.075*m,.085*m)],'Emaille',7,None,False,u,v)
        ringen(f,[(top+.055*m,.07*m),(top+.06*m,.069*m)],'Soep' if i%3 else 'Chocola',7,None,True,u,v)
    for i in range(3):
        f.lump((.24+.09*i)*b,-.5*l+.16*m,top+.07*m,.15*m,.09*m,.075*m,'Leer' if i%2 else 'Steen geel',rng,8)
    for i in range(6):                     # smoked sausages on a line
        u = (-.4+.05*i)*b
        f.tube((u,-.5*l+.1*m,1.98*m),(u+.01*m,-.5*l+.1*m,1.72*m),.035*m,'Donkerrood',n=5)
    f.tube((-.46*b,-.5*l+.1*m,1.99*m),(.46*b,-.5*l+.1*m,1.99*m),.014*m,'Eikenhout',n=4)
    f.box(.12*b,.38*l,1.5*m,.62*b,.24*m,.04*m,'Planken')
    for i in range(9):
        ringen(f,[(1.52*m,.05*m),(1.66*m,.06*m)],rng.choice(('Emaille','Jas blauw','Jas rood','Emaille')),6,None,True,(-.16+.068*i)*b,.37*l)
    lampjes(f,(-.53*b,-.5*l-.3*m,2.02*m),(.53*b,-.5*l-.3*m,2.02*m),.1*m,9,.065*m)
    f.light(naam+' • lamp',(0.,-.12*l,1.92*m),watt,.09,'ffbe72')
    for u,j in ((-.2,'Jas wit'),(.24,'Jas rood')):
        mens(f.child(u*b,-.02*l,.1*m,rng.uniform(-14.,14.)),1.74*m,rng,2 if m > .7 else 1,'houdt',j)
    for i in range(klanten):
        u = (-.42+.84*(i+.5)/klanten)*b+rng.uniform(-.1,.1)*m
        v = -.5*l-rng.uniform(.72,.98)*m
        g = f.child(u,v,.012*m,180.+rng.uniform(-30.,30.))
        mens(g,rng.choice((1.75,1.7,1.8,1.3))*m,rng,2 if m > .7 else 1,rng.choice(('houdt','houdt','staat')))
        if i%2:
            ringen(g,[(1.1*m,.045*m),(1.17*m,.08*m)],'Emaille',6,None,True,0.,-.37*m)
    if stoom:
        for i,(u,k) in enumerate(((-.28*b,1.1),(.02*b,.92))):
            top_ = f.p(u,-.5*l+.06*m,1.06*m+.4*k*m)
            bd.plume('%s %d • steam'%(naam,i),C*top_.x-S_*top_.y,S_*top_.x+C*top_.y,top_.z-.02,1.15*m,mouth=.2*m,lean=-.75,wide=.24,haze=.02,seed=11+i+int(9*abs(x)),paint=False)
    if bord:
        # A round sign without words: a bowl with a spoon.
        g = f.child(-.5*b-.62*m,-.34*l,0.,0.)
        g.tube((0.,0.,0.),(0.,0.,2.5*m),.035*m,'Eikenhout',n=6)
        schijf = [(.42*m*cos(i*pi/9),2.62*m+.42*m*sin(i*pi/9)) for i in range(18)]
        g.prism(schijf,-.05*m,.07*m,'Donkerblauw')
        y = -.062*m
        g.face([(.27*m*cos(a),y,2.61*m+.27*m*sin(a)) for a in (pi+i*pi/8 for i in range(9))],'Zeil')
        g.box(0.,y,2.63*m,.66*m,.012*m,.05*m,'Zeil')
        g.face([(p*m,y,(2.65+q)*m) for p,q in ((.03,0.),(.09,0.),(.215,.21),(.2,.27),(.15,.24))],'Zeil')
        sn.streng(g,(-.3*m,0.,2.93*m),(.3*m,0.,2.93*m),.12*m,.09*m,rng,.15*m)
    return f


def stempelpost(x, d, turn, rng):
    """Where every skater has the card stamped: a blue hut with two hatches and a huge stamp on its roof."""
    m, sn = maat(d), Wit('Stempelpost • sneeuw')
    f = Frame('Stempelpost',x,d,ijs(d),turn)
    b, l, h, r = 3.4*m, 2.3*m, 2.25*m, 3.1*m
    f.box(0.,0.,.05*m,b+.3*m,l+.3*m,.1*m,'Planken')
    luik = [([(s*.82*m-.55*m,1.02*m),(s*.82*m+.55*m,1.02*m),(s*.82*m+.55*m,1.86*m),(s*.82*m-.55*m,1.86*m)],.3*m,'Ruit 4','Wit') for s in (-1,1)]
    muur(f,[(-.5*b,.1*m),(.5*b,.1*m),(.5*b,h),(0.,r),(-.5*b,h)],luik,'Fries blauw',-.5*l)
    for s in (-1,1):
        v = [(s*.5*b,-.5*l,.1*m),(s*.5*b,.5*l,.1*m),(s*.5*b,.5*l,h),(s*.5*b,-.5*l,h)]
        f.face(v if s > 0 else v[::-1],'Fries blauw')
        v = [(s*(.5*b+.22*m),-.5*l-.28*m,h-.1*m),(s*(.5*b+.22*m),.5*l+.2*m,h-.1*m),(0.,.5*l+.2*m,r+.03*m),(0.,-.5*l-.28*m,r+.03*m)]
        f.face(v if s > 0 else v[::-1],'Eikenhout')
        f.beam((s*(.5*b+.22*m),-.5*l-.29*m,h-.14*m),(0.,-.5*l-.29*m,r-.01*m),.17*m,.05*m,'Fries wit')
        sn.streng(f,(s*.38*b,-.5*l-.26*m,h+.24*m),(s*.38*b,.5*l+.16*m,h+.24*m),1.1*m,.16*m,rng,.4*m)
        g = f.child(s*.82*m,-.5*l)
        g.box(0.,-.18*m,1.*m,1.24*m,.42*m,.05*m,'Fries wit')
        g.face([(-.6*m,-.62*m,2.2*m),(.6*m,-.62*m,2.2*m),(.6*m,-.01*m,1.92*m),(-.6*m,-.01*m,1.92*m)],'Fries wit')
        g.face([(-.6*m,-.01*m,1.92*m-.02*m),(.6*m,-.01*m,1.92*m-.02*m),(.6*m,-.62*m,2.18*m),(-.6*m,-.62*m,2.18*m)],'Fries wit')
        sn.streng(g,(-.56*m,-.32*m,2.08*m),(.56*m,-.32*m,2.08*m),.5*m,.1*m,rng,.3*m)
        mens(f.child(s*.82*m+.1*m,-.5*l+.42*m,.1*m),1.76*m,rng,1,'houdt','Donkerblauw','Fries wit')
        for i in range(-1,2):
            g.box(.56*m*i+.01*m,-.008*m,.56*m,.05*m,.02*m,.84*m,'Fries wit')
    # A red leaf on a white shield in the gable.
    f.prism([(.36*m*cos(i*pi/8),h+.24*m+.34*m*sin(i*pi/8)) for i in range(16)],-.5*l-.03*m,.028*m,'Fries wit')
    f.face([(.25*m*a,-.5*l-.034*m,h+.21*m+.27*m*c) for a,c in ((0.,-.66),(.44,-.12),(.55,.26),(.3,.5),(0.,.26),(-.3,.5),(-.55,.26),(-.44,-.12))],'Pompeblad')
    sn.streng(f,(0.,-.5*l-.26*m,r+.04*m),(0.,.5*l+.18*m,r+.04*m),.4*m,.14*m,rng,.4*m)
    # The stamp.
    z = r+.1*m
    f.box(0.,.1*m,z+.16*m,.9*m,.62*m,.26*m,'Eikenhout')
    f.box(0.,.1*m,z+.02*m,.96*m,.68*m,.07*m,'Pompeblad')
    ringen(f,[(z+.28*m,.17*m),(z+.42*m,.09*m),(z+.72*m,.08*m),(z+.86*m,.17*m),(z+1.04*m,.2*m),(z+1.18*m,.12*m)],'Planken',10,None,True,0.,.1*m)
    sn.hoop(f,0.,.1*m,z+1.13*m,.17*m,.17*m,.1*m,rng,8,2)
    lampjes(f,(-.5*b,-.5*l-.36*m,2.08*m),(.5*b,-.5*l-.36*m,2.08*m),.1*m,8,.06*m)
    f.light('Stempelpost • lamp',(0.,-.5*l-.7*m,1.95*m),11.,.1,'ffc27a')
    # Two queues between bales of straw.
    for s in (-1,1):
        for i in range(5):
            g = f.child(s*(.82+.05*i)*m+rng.uniform(-.06,.06)*m,-.5*l-(.62+.78*i)*m,0.,180.+rng.uniform(-16.,16.))
            mens(g,rng.uniform(1.62,1.84)*m,rng,1,'houdt' if i < 2 else 'staat')
            g.box(0.,-.02*m,.012*m,.2*m,.34*m,.02*m,'Staal')
            if i < 2:
                g.box(0.,-.4*m,1.12*m,.13*m,.02*m,.1*m,'Fries wit')
    for i in range(3):
        baal(f,0.,-.5*l-(.9+1.15*i)*m,0.,m,rng,90.)


def vlaggenmast(naam, x, d, z, h, b, rng, turn=180., mat='Wit'):
    """A pole with the Frisian flag. b is the length of the cloth."""
    f = Frame('Vlaggenmasten',x,d,z)
    f.tube((0.,0.,-.05),(0.,0.,h),.012*h,mat,.007*h,n=6)
    f.lump(0.,0.,h+.012*h,.016*h,.016*h,.016*h,'Goud',n=6)
    vlag(naam,x,d,z+.975*h,b,.68*b,turn+rng.uniform(-7.,7.),rng)


def muzikant(f, h, rng, wat, fijn=1):
    """A bandsman in blue with a peaked cap. wat is the instrument."""
    mens(f,h,rng,fijn,'houdt','Donkerblauw','Donkerblauw','Jas zwart')
    f.tube((0.,0.,.915*h),(0.,0.,.935*h),.074*h,'Goud',n=8)
    f.box(0.,-.012*h,.63*h,.03*h,.24*h,.02*h,'Goud')
    k = 'Koper' if wat == 'tuba' else 'Goud'
    if wat == 'tuba':
        f.tube((.1*h,-.2*h,.5*h),(.12*h,-.17*h,.86*h),.075*h,k,.085*h,n=8)
        ringen(f,[(.86*h,.085*h),(.96*h,.11*h),(1.05*h,.19*h)],k,10,None,False,.12*h,-.17*h)
        ringen(f,[(.97*h,.1*h),(.975*h,.09*h)],'Galmgat',10,None,True,.12*h,-.17*h)
        f.line([(.04*h,-.24*h,.5*h),(-.06*h,-.25*h,.56*h),(-.05*h,-.22*h,.76*h),(0.,-.1*h,.87*h)],.024*h,k,5)
    elif wat in ('trompet','trombone'):
        ver = .36 if wat == 'trompet' else .56
        f.tube((0.,-.08*h,.87*h),(.02*h,-ver*h,.85*h),.016*h,k,n=5)
        f.tube((.02*h,-ver*h,.85*h),(.025*h,-(ver+.12)*h,.845*h),.02*h,k,.075*h,n=8)
        f.line([(.0,-.16*h,.84*h),(.0,-(ver-.04)*h,.79*h),(.03*h,-(ver-.04)*h,.82*h)],.013*h,k,4)
    elif wat == 'hoorn':
        for i in range(8):
            a, b = 2*pi*i/8, 2*pi*(i+1)/8
            f.tube((.08*h+.09*h*cos(a),-.2*h,.66*h+.09*h*sin(a)),(.08*h+.09*h*cos(b),-.2*h,.66*h+.09*h*sin(b)),.02*h,k,n=5)
        f.tube((.16*h,-.2*h,.62*h),(.2*h,-.1*h,.52*h),.025*h,k,.09*h,n=8)
        f.tube((.04*h,-.2*h,.74*h),(0.,-.08*h,.86*h),.012*h,k,n=4)
    elif wat == 'trom':
        g = f.child(0.,-.3*h,.55*h)
        for y,mat,r in ((0.,'Pompeblad',.21),):
            hoek = [(r*h*cos(i*pi/7),r*h*sin(i*pi/7)) for i in range(14)]
            g.shape([(s*.09*h,u,v) for s in (-1,1) for u,v in hoek],[(i,14+i,14+(i+1)%14,(i+1)%14) for i in range(14)],mat)
            g.face([(.09*h,u,v) for u,v in hoek],'Zeil')
            g.face([(-.09*h,u,v) for u,v in hoek[::-1]],'Zeil')
        for s in (-1,1):
            f.tube((s*.12*h,-.2*h,.68*h),(s*.19*h,-.3*h,.6*h),.01*h,'Planken',n=3)
            f.lump(s*.17*h,-.3*h,.6*h,.03*h,.03*h,.03*h,'Zeil',n=5,bands=2)


def fanfare(x, d, turn, rng):
    """A small brass band on a raft of planks."""
    m = maat(d)
    f = Frame('Fanfare',x,d,ijs(d),turn)
    f.box(0.,.2*m,.09*m,5.6*m,3.6*m,.18*m,'Planken')
    for i in range(9):
        f.box((-2.5+.62*i)*m,.2*m,.181*m,.02*m,3.58*m,.006*m,'Eikenhout')
    speler = ('trompet','trompet','hoorn','trombone'), ('tuba','hoorn','trom','tuba')
    for j,rij in enumerate(speler):
        for i,wat in enumerate(rij):
            u, v = (i-1.5)*1.22, .0+1.3*j-.16*abs(i-1.5)
            muzikant(f.child(u*m,v*m,.18*m,-u*13.),1.76*m,rng,wat,2)
    # The conductor has his back to us.
    g = f.child(0.,-1.3*m,.18*m,180.)
    mens(g,1.8*m,rng,2,'juicht','Donkerblauw','Donkerblauw','Jas zwart')
    g.tube((.2*1.8*m,-.06*1.8*m,1.03*1.8*m),(.3*1.8*m,-.16*1.8*m,1.16*1.8*m),.012*m,'Wit',n=3)
    bezet.append((x,d,2.6*m))


def stoel(f, k):
    """A kitchen chair, the first support of every child on skates."""
    for s in (-1,1):
        f.tube((s*.2*k,.2*k,0.),(s*.19*k,.17*k,.95*k),.024*k,'Donkerrood',n=5)
        f.tube((s*.21*k,-.2*k,0.),(s*.2*k,-.18*k,.45*k),.024*k,'Donkerrood',n=5)
        f.tube((s*.205*k,-.19*k,.16*k),(s*.205*k,.19*k,.16*k),.014*k,'Donkerrood',n=4)
    f.box(0.,0.,.46*k,.46*k,.44*k,.04*k,'Stro')
    for z in (.62,.76,.9):
        f.box(0.,.175*k,z*k,.38*k,.025*k,.06*k,'Donkerrood')


def met_ijzers(f, h, rng, fijn=2, **o):
    """Somebody who stands on skates."""
    g = f.child(0.,0.,.035*h)
    for s in (-1,1):
        f.box(s*.062*h,-.03*h,.018*h,.012*h,.27*h,.036*h,'Staal')
    mens(g,h,rng,fijn,**o)


def kind_met_stoel(naam, x, d, turn, rng, jas, muts, k=1.2):
    s = maat(d)
    f = Frame(naam,x,d,ijs(d)+.004,turn)
    met_ijzers(f,k*s,rng,2,doet='duwt',jas=jas,muts=muts)
    stoel(f.child(0.,-.52*s,0.,0.),.82*s)
    bezet.append((x,d,.6*s))


def opa(f, h, rng):
    """An old man in a long dark coat on wooden skates, upright, his hands on his back."""
    g = f.child(0.,0.,.05*h)
    for s,v in ((-1,-.1),(1,.13)):
        f.box(s*.06*h,(v-.02)*h,.03*h,.055*h,.2*h,.026*h,'Stro licht')
        f.box(s*.06*h,(v-.05)*h,.012*h,.01*h,.3*h,.022*h,'Staal')
        f.tube((s*.06*h,(v-.2)*h,.02*h),(s*.06*h,(v-.235)*h,.075*h),.008*h,'Staal',n=4)
        g.box(s*.06*h,(v-.02)*h,.022*h,.06*h,.17*h,.05*h,'Zwart')
        g.tube((s*.06*h,v*h,.03*h),(s*.045*h,0.,.46*h),.045*h,'Jas zwart',.06*h,n=6)
    g.tube((0.,.01*h,.2*h),(0.,-.03*h,.79*h),.155*h,'Jas zwart',.1*h,n=9)
    g.lump(0.,-.028*h,.79*h,.12*h,.09*h,.055*h,'Jas zwart',n=9)
    for s in (-1,1):
        g.tube((s*.115*h,-.02*h,.78*h),(s*.16*h,.07*h,.62*h),.042*h,'Jas zwart',.038*h,n=6)
        g.tube((s*.16*h,.07*h,.62*h),(s*.02*h,.15*h,.5*h),.038*h,'Jas zwart',.03*h,n=6)
    g.lump(0.,.155*h,.5*h,.05*h,.035*h,.035*h,'Leer',n=6)
    g.tube((0.,-.04*h,.79*h),(0.,-.05*h,.86*h),.068*h,'Jas rood',.058*h,n=8)
    g.tube((.03*h,.06*h,.8*h),(.05*h,.15*h,.66*h),.026*h,'Jas rood',.03*h,n=5)
    g.lump(0.,-.055*h,.905*h,.058*h,.066*h,.07*h,'Huid koud',n=9,bands=4)
    g.lump(0.,-.1*h,.87*h,.045*h,.03*h,.045*h,'Jas wit',n=7)
    ringen(g,[(.93*h,.068*h),(.965*h,.07*h),(.985*h,.05*h)],'Zwart',9,None,True,0.,-.05*h)
    g.box(0.,-.125*h,.938*h,.09*h,.05*h,.012*h,'Zwart')
    g.tube((.02*h,-.12*h,.885*h),(.035*h,-.18*h,.87*h),.007*h,'Eikenhout',n=4)
    g.lump(.036*h,-.185*h,.885*h,.014*h,.014*h,.02*h,'Eikenhout',n=5)


def slee(f, k, rng, jas='Jas rood'):
    """A sledge with a small child on it. It goes along -y."""
    for s in (-1,1):
        f.box(s*.2*k,0.,.03*k,.03*k,.95*k,.05*k,'Planken')
        f.tube((s*.2*k,-.46*k,.03*k),(s*.2*k,-.6*k,.2*k),.022*k,'Planken',n=4)
        for y in (-.3,.3):
            f.box(s*.2*k,y*k,.125*k,.022*k,.04*k,.15*k,'Planken')
    for i in range(4):
        f.box((-.18+.12*i)*k,0.,.21*k,.09*k,.92*k,.03*k,'Eikenhout')
    h = 1.*k
    f.tube((0.,.1*k,.22*k),(0.,.06*k,.62*k),.17*h,jas,.12*h,n=7)
    f.lump(0.,.05*k,.75*k,.09*h,.095*h,.1*h,'Huid koud',n=7)
    f.lump(0.,.07*k,.8*k,.1*h,.105*h,.085*h,'Jas geel',n=7)
    for s in (-1,1):
        f.tube((s*.07*k,.04*k,.28*k),(s*.09*k,-.32*k,.26*k),.07*k,'Jas marine',.055*k,n=5)
        f.tube((s*.13*k,.05*k,.56*k),(s*.12*k,-.2*k,.42*k),.05*k,jas,.04*k,n=5)


def paard(f, k):
    """A black Frisian horse with a long wavy mane, in harness. It trots along +x."""
    p = 'Paard'
    f.lump(0.,0.,1.18*k,.62*k,.3*k,.36*k,p,n=11,bands=6)
    f.lump(-.46*k,0.,1.24*k,.36*k,.31*k,.36*k,p,n=10,bands=5)
    f.lump(.46*k,0.,1.22*k,.33*k,.28*k,.38*k,p,n=10,bands=5)
    f.tube((.5*k,0.,1.3*k),(.86*k,0.,2.02*k),.26*k,p,.15*k,n=9)
    f.lump(.88*k,0.,2.04*k,.17*k,.13*k,.17*k,p,n=8,bands=4)
    f.tube((.9*k,0.,2.06*k),(1.2*k,0.,1.72*k),.135*k,p,.08*k,n=8)
    f.lump(1.21*k,0.,1.7*k,.09*k,.08*k,.085*k,p,n=7)
    for q in (-1,1):
        f.tube((.86*k,q*.06*k,2.18*k),(.87*k,q*.08*k,2.34*k),.035*k,p,.008*k,n=4)
    for q,x,vx,kx in ((-1,.44,.42,.36),(1,.46,-.12,.06),(-1,-.5,-.3,-.02),(1,-.52,.14,.2)):
        f.tube((x*k,q*.17*k,1.12*k),((x+kx)*k,q*.17*k,.66*k),.13*k,p,.075*k,n=7)
        z = .3 if (q < 0) == (x > 0) else .12
        f.tube(((x+kx)*k,q*.17*k,.68*k),((x+vx)*k,q*.17*k,z*k),.07*k,p,.05*k,n=6)
        f.tube(((x+vx)*k,q*.17*k,(z+.12)*k),((x+vx+.03)*k,q*.17*k,(z-.1)*k),.06*k,p,.115*k,n=7)
    for i in range(8):
        u = i/7
        x, z = (.42+.42*u)*k, (1.52+.66*u)*k
        for q in (-1,1):
            leaf(f,(x,q*.02*k,z),.34*k,.09*k,q*1.5,-.34*k,p)
    f.line([(-.8*k,0.,1.36*k),(-1.02*k,0.,1.18*k),(-1.1*k,0.,.8*k),(-1.05*k,0.,.42*k)],.085*k,p,6)
    f.lump(.4*k,0.,1.3*k,.07*k,.32*k,.42*k,'Donkerrood',n=10,bands=4)
    f.lump(-.05*k,0.,1.2*k,.05*k,.315*k,.38*k,'Leer',n=10,bands=4)
    for q in (-1,1):
        f.line([(.55*k,q*.33*k,1.12*k),(-.6*k,q*.38*k,1.02*k),(-1.75*k,q*.36*k,.72*k)],.028*k,'Eikenhout',5)
        f.line([(1.14*k,q*.09*k,1.78*k),(.3*k,q*.22*k,1.7*k),(-1.8*k,q*.14*k,1.5*k)],.012*k,'Leer',3)
    f.box(.93*k,0.,2.*k,.04*k,.29*k,.04*k,'Leer')
    f.tube((.92*k,0.,2.2*k),(.9*k,0.,2.46*k),.02*k,'Jas rood',.075*k,n=6)


def arrenslee(x, d, turn, rng):
    """A curled sleigh of green and gold behind a Frisian horse."""
    k = maat(d)
    f = Frame('Arrenslee',x,d,ijs(d)+.01,turn)
    paard(f,k)
    g = f.child(-2.55*k,0.)
    for q in (-1,1):
        rail = [(-.95*k,q*.42*k,.05*k),(.7*k,q*.42*k,.05*k),(1.02*k,q*.4*k,.14*k),(1.22*k,q*.34*k,.42*k),(1.18*k,q*.24*k,.72*k),(1.02*k,q*.2*k,.8*k)]
        g.line(rail,.035*k,'Goud',5)
        for u in (-.6,.1,.6):
            g.tube((u*k,q*.42*k,.06*k),(u*k,q*.34*k,.42*k),.025*k,'IJzer',n=4)
    for q in (-1,1):
        zij = [(-.95,.42),(.72,.42),(1.02,.78),(.96,1.16),(.62,.86),(.1,.78),(-.4,1.),(-.86,1.52),(-1.12,1.46)]
        g.prism([(u*k,z*k) for u,z in zij],q*.42*k-.02*k,.04*k,'Grachtengroen')
        g.line([(u*k,q*.45*k,z*k) for u,z in zij[2:]],.022*k,'Goud',4)
    g.box(-.1*k,0.,.44*k,1.7*k,.8*k,.05*k,'Grachtengroen')
    g.box(-.98*k,0.,1.*k,.08*k,.8*k,.95*k,'Donkerrood')
    g.box(-.55*k,0.,.68*k,.7*k,.76*k,.22*k,'Donkerrood')
    for q,j,u in ((-1,'Jas groen',-.42),(1,'Jas paars',-.46)):
        h = g.child(u*k,q*.2*k,.34*k,90.)
        h.tube((0.,0.,.42*k),(0.,-.02*k,.98*k),.21*k,j,.13*k,n=8)
        h.lump(0.,-.02*k,1.16*k,.1*k,.11*k,.125*k,'Huid koud',n=8)
        h.lump(0.,.01*k,1.23*k,.12*k,.125*k,.1*k,'Jas bruin' if q < 0 else 'Jas wit',n=8)
    g.shape([(u*k,v*k,z*k) for v in (-.38,.38) for u,z in ((-.3,.86),(.35,.8),(.5,.5))],[(0,1,4,3),(1,2,5,4)],'Jas rood')
    bezet.append((x-1.2*k*cos(radians(turn)),d-1.2*k*sin(radians(turn)),2.7*k))


def hond(f, k, mat='Jas bruin', bek='Jas wit'):
    """A Wetterhoun like dog, looking along -y."""
    f.lump(0.,.05*k,.36*k,.13*k,.28*k,.14*k,mat,n=8,bands=4)
    f.tube((0.,-.16*k,.42*k),(0.,-.3*k,.58*k),.09*k,mat,.07*k,n=6)
    f.lump(0.,-.34*k,.62*k,.085*k,.1*k,.085*k,mat,n=7)
    f.tube((0.,-.38*k,.6*k),(0.,-.5*k,.57*k),.05*k,bek,.035*k,n=5)
    for q in (-1,1):
        leaf(f,(q*.06*k,-.33*k,.67*k),.13*k,.06*k,q*.9-1.57+1.57*(q > 0),-.1*k,mat)
        for y in (-.14,.24):
            f.tube((q*.075*k,y*k,.32*k),(q*.08*k,(y-.03)*k,0.),.04*k,bek if y < 0 else mat,.032*k,n=5)
    f.line([(0.,.3*k,.42*k),(0.,.42*k,.56*k),(0.,.36*k,.68*k)],.035*k,mat,5)


# --- The sailing barge ------------------------------------------------------------------------------

def skutsje(rng):
    """A Frisian barge, frozen in at the quay with snow on its boom."""
    d = -7.35
    m = maat(d)
    f = Frame('Skûtsje',9.6,d,ijs(d),-3.)
    sn = Wit('Skûtsje • sneeuw')
    L, B, n = 9.6*m, 2.05*m, 22           # half the length, half the beam
    def half(t):
        return B*max(.03,1.-abs(t)**(3.4 if t < 0 else 4.2))**.62
    def boord(t):
        return m*(1.15+(.95*max(0.,-t)**2.2 if t < 0 else .55*t**2.4))
    ts = [-1.+2.*i/n for i in range(n+1)]
    lagen = ((-.06,.8,'Teerhout'),(.3,.93,'Teerhout'),(.62,1.,'Teerhout'),(.7,1.035,'Wit'),(.78,1.035,'Wit'),(.8,1.,'Grachtengroen'),(1.,.97,'Grachtengroen'))
    def punt(t, k, s):
        z, w, _ = lagen[k]
        h = boord(t)
        return t*L*(1.+.02*z), s*half(t)*w, (z*h if z > 0 else z*m)
    for s in (-1,1):
        for a,b in zip(ts,ts[1:]):
            for k in range(len(lagen)-1):
                v = [punt(a,k,s),punt(b,k,s),punt(b,k+1,s),punt(a,k+1,s)]
                f.face(v if s < 0 else v[::-1],lagen[k+1][2])
            v = [punt(a,6,s),punt(b,6,s),(b*L*1.02,s*half(b)*.86,boord(b)),(a*L*1.02,s*half(a)*.86,boord(a))]
            f.face(v if s < 0 else v[::-1],'Planken')
        sn.rol([f.p(t*L*1.02,s*half(t)*.92,boord(t)-.01*m) for t in ts[1:-1]],.2*m,.1*m,rng)
    for t in (-1.,1.):                      # stem and stern
        f.box(t*L*1.015,0.,.52*boord(t),.09*m,.14*m,1.12*boord(t),'Eikenhout')
    f.shape([(t*L*1.01,s*half(t)*.9,boord(t)-.2*m) for t in ts for s in (-1,1)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],'Stuifsneeuw')
    # Hatches with a round top, and the cabin aft.
    n_ = 8
    ring = [(.8*B*cos(pi*i/n_),.52*m+.36*m*sin(pi*i/n_)) for i in range(n_+1)]
    x0, x1 = -.4*L, .3*L
    z = .92*m
    for i in range(n_):
        (a,c), (b,e) = ring[i], ring[i+1]
        f.face([(x0,a,z+c),(x1,a,z+c),(x1,b,z+e),(x0,b,z+e)][::-1],'Grachtengroen')
    for x,om in ((x0,-1),(x1,1)):
        v = [(x,a,z+c) for a,c in ring]+[(x,-.8*B,z),(x,.8*B,z)]
        f.face(v[::om],'Grachtengroen')
    for s in (-1,1):
        v = [(x0,s*.8*B,z),(x1,s*.8*B,z),(x1,s*.8*B,z+.52*m),(x0,s*.8*B,z+.52*m)]
        f.face(v if s < 0 else v[::-1],'Eikenhout')
    sn.net([[f.p(x0+(x1-x0)*(.01+.98*i/12),.86*a*rng.uniform(.93,1.),z+c+.1*m*(1. if 0 < j < n_ else .2)) for j,(a,c) in enumerate(ring)] for i in range(13)])
    g = f.child(.52*L,0.)
    g.box(0.,0.,1.35*m,.3*L,1.36*B,.86*m,'Wit')
    g.box(0.,0.,1.82*m,.32*L,1.5*B,.08*m,'Grachtengroen')
    sn.streng(g,(-.155*L,0.,1.86*m),(.155*L,0.,1.86*m),1.4*B,.2*m,rng,.5*m)
    for i in range(3):
        vlakje(g,(-.09+.09*i)*L,-.68*B-.008*m,1.42*m,.42*m,.4*m,'Ruit 4' if i != 1 else 'Ruit 2')
    g.tube((.1*L,.3*B,1.85*m),(.1*L,.3*B,2.7*m),.09*m,'IJzer',n=7)
    top = g.p(.1*L,.3*B,2.7*m)
    bd.plume('Skûtsje • steam',C*top.x-S_*top.y,S_*top.x+C*top.y,top.z-.02,2.4*m,mouth=.08*m,lean=-1.,wide=.17,haze=.04,seed=21,paint=False)
    # Leeboards, like the ears of a dog.
    for s in (-1,1):
        blad = [(.0,1.25),(.32,1.2),(.62,.5),(.66,.08),(.3,-.04),(-.1,.16),(-.16,.7)]
        f.prism([((-.1*L)+u*1.9*m,v*1.05*m) for u,v in blad],(-B*1.1 if s < 0 else B*1.02),.09*m,'Eikenhout')
        sn.streng(f,(-.1*L,s*B*1.07,1.3*m),(-.1*L+.6*m,s*B*1.07,1.26*m),.14*m,.09*m,rng,.2*m)
    f.prism([(1.015*L,-.05*m),(1.13*L,-.05*m),(1.16*L,.9*m),(1.08*L,1.95*m),(1.02*L,1.95*m)],-.06*m,.12*m,'Eikenhout')
    f.tube((1.08*L,0.,1.9*m),(.74*L,0.,2.2*m),.06*m,'Wit',.04*m,n=6)
    # Mast, boom with the furled sail under snow, and rigging.
    H, xm = 15.4*m, -.42*L
    f.tube((xm,0.,m),(xm,0.,H),.15*m,'Planken',.075*m,n=9)
    f.tube((xm,0.,H),(xm,0.,H+.5*m),.09*m,'Wit',.05*m,n=7)
    f.lump(xm,0.,H+.58*m,.09*m,.09*m,.11*m,'Goud',n=7)
    e = (.62*L,0.,3.5*m)
    a = (xm+.2*m,0.,2.75*m)
    f.tube(a,e,.1*m,'Planken',.07*m,n=7)
    lijn = lambda t, dz=0.: tuple(p+(q-p)*t for p,q in zip(a,e))[:2]+(a[2]+(e[2]-a[2])*t+dz,)
    for i in range(9):
        t, u = .02+.1*i, .02+.1*(i+1)
        f.tube(lijn(t,.27*m),lijn(u,.27*m),m*(.27-.013*i+.03*(-1)**i),'Zeildoek',m*(.27-.013*(i+1)-.03*(-1)**i),n=9)
        f.tube(lijn(u,.27*m),lijn(u+.012,.27*m),m*(.27-.013*i),'Touw',n=8)
    sn.streng(f,lijn(.01,.45*m),lijn(.93,.4*m),.42*m,.24*m,rng,.42*m)
    f.tube(lijn(.02,.62*m),lijn(1.02,.6*m),.06*m,'Planken',n=6)
    for p,q in (((xm,0.,H-.3*m),(-1.01*L,0.,2.1*m)),((xm,0.,.62*H),(-1.01*L,0.,2.05*m)),((xm,0.,H-.4*m),e),((xm,0.,.97*H),(1.*L,0.,1.75*m))):
        f.tube(p,q,.022*m,'Touw',n=3)
    for s in (-1,1):
        for u in (-.3,.5):
            f.tube((xm,0.,.9*H),(xm+u*m,s*B*.96,1.2*m),.02*m,'Touw',n=3)
    sn.rol([f.p(-1.*L+(xm+1.*L)*t,0.,2.1*m+(.62*H-2.1*m)*t) for t in (.03,.14,.25,.36)],.07*m,.05*m,rng)
    # Dressed overall.
    vlaggenlijn(f,(xm,0.,H-.9*m),(.99*L,0.,2.2*m),.6*m,20,.5*m,.66*m)
    top = f.p(1.02*L,0.,3.9*m)
    f.tube((1.02*L,0.,1.8*m),(1.02*L,0.,4.*m),.05*m,'Wit',.035*m,n=5)
    vlag('Skûtsje • vlag',C*top.x-S_*top.y,S_*top.x+C*top.y,top.z,1.9*m,1.3*m,184.,rng)
    # The gangway to the quay, and the family on deck.
    f.tube((.1*L,B*.9,1.2*m),(.14*L,B*2.3,1.75*m),.05*m,'Planken',n=4)
    f.box(.12*L,B*1.7,1.5*m,.62*m,2.7*m,.07*m,'Planken')
    for u,v,q,doet in ((.36,-.5,1,'staat'),(-.62,-.2,1,'juicht'),(.8,-.2,1,'wijst')):
        mens(f.child(u*L,v*B,boord(u)-.2*m,rng.uniform(-40.,40.)),1.75*m,rng,q,doet)
    f.light('Skûtsje • lamp',(.4*L,-1.3*B,2.3*m),7.,.08,'ffbe72')
    for i in range(-4,5):
        bezet.append((9.6+i*L/4.2,d,1.35*B))


# --- Park and banks --------------------------------------------------------------------------------

def muziektent(x, d):
    """The round bandstand in the park, with thick snow on its hat."""
    m = maat(d)*1.12
    f, sn, rng = Frame('Muziektent',x,d,grond(d),8.), Wit('Muziektent • sneeuw'), Random(8)
    R, n = 3.5*m, 10
    om = [(R*cos(2*pi*i/n),R*sin(2*pi*i/n)) for i in range(n)]
    ringen(f,[(-.05,1.02*R),(.9*m,1.02*R),(.92*m,1.08*R),(1.02*m,1.08*R)],'Steen geel',n,0.,False)
    ringen(f,[(1.02*m,1.08*R),(1.025*m,1.07*R)],'Stuifsneeuw',n,0.)
    z0, z1 = 1.02*m, 4.1*m
    for i,(u,v) in enumerate(om):
        f.tube((u,v,z0),(u,v,z1),.09*m,'Wit',.075*m,n=7)
        ringen(f,[(z1-.3*m,.09*m),(z1-.12*m,.17*m),(z1,.17*m)],'Wit',6,None,True,u,v)
        a, b = om[(i+1)%n]
        if i not in (6,7):
            for z in (.5,.95):
                f.tube((u,v,z0+z*m),(a,b,z0+z*m),.028*m,'Grachtengroen',n=4)
            for j in range(1,6):
                p, q = u+(a-u)*j/6, v+(b-v)*j/6
                f.tube((p,q,z0),(p,q,z0+.95*m),.016*m,'Grachtengroen',n=3)
        # Fretwork arches below the eaves.
        for j in range(4):
            t0, t1 = j/4, (j+1)/4
            h0, h1 = (.62*(2*t-1)**2 for t in (t0,t1))
            f.face([(u+(a-u)*t0,v+(b-v)*t0,z1-.12*m-h0*m),(u+(a-u)*t1,v+(b-v)*t1,z1-.12*m-h1*m),(u+(a-u)*t1,v+(b-v)*t1,z1),(u+(a-u)*t0,v+(b-v)*t0,z1)],'Wit')
    ringen(f,[(z1,1.03*R),(z1+.2*m,1.22*R)],'Wit',n,0.,False)
    ringen(f,[(z1-.02*m,1.2*R),(z1-.01*m,1.02*R)],'Planken',n,0.)
    dak = [(z1+.2*m,1.22*R),(z1+.55*m,.96*R),(z1+1.05*m,.62*R),(z1+1.75*m,.3*R),(z1+2.1*m,.2*R)]
    ringen(f,dak,'Leien steil',n,0.,False)
    ringen(f,[(z1+2.1*m,.2*R),(z1+2.8*m,.2*R),(z1+2.84*m,.27*R),(z1+3.3*m,.12*R),(z1+3.7*m,.02*R)],'Wit',n,0.)
    f.tube((0.,0.,z1+3.6*m),(0.,0.,z1+4.4*m),.03*m,'Goud',n=4)
    vol = [(z1+.24*m,1.24*R),(z1+.42*m,1.22*R),(z1+.86*m,.95*R),(z1+1.34*m,.6*R),(z1+1.95*m,.29*R)]
    sn.net([[f.p(r*rng.uniform(.98,1.02)*cos(2*pi*i/30),r*sin(2*pi*i/30),z) for i in range(30)] for z,r in vol],True)
    sn.net([[f.p(r*cos(2*pi*i/10),r*sin(2*pi*i/10),z) for i in range(10)] for z,r in ((z1+2.86*m,.275*R),(z1+2.98*m,.27*R),(z1+3.42*m,.12*R))],True)
    for i,(j,(u,v)) in enumerate(zip(('Jas rood','Jas geel','Jas blauw','Jas groen','Jas oranje'),((-.4,-.6),(.1,-.74),(.52,-.5),(.0,.1),(-.62,.0)))):
        mens(f.child(u*R,v*R,z0,rng.uniform(-40.,40.)),1.7*m,rng,1,'staat',j)
    f.light('Muziektent • lamp',(0.,-.2*R,3.4*m),10.,.12,'ffc27a')
    lampjes(f,(-1.12*R,-.42*R,z1+.1*m),(0.,-1.2*R,z1+.1*m),.12*m,6,.09*m)
    lampjes(f,(0.,-1.2*R,z1+.1*m),(1.12*R,-.42*R,z1+.1*m),.12*m,6,.09*m)
    bezet.append((x,d,1.3*R))


def clubhuis(x, d, turn, rng):
    """The wooden house of the skating club, with a veranda on the ice."""
    m = maat(d)
    f, sn = Frame('Clubhuis',x,d,hl(x,d)-.25*m,turn), Wit('Clubhuis • sneeuw')
    b, l, h, r = 7.6*m, 4.4*m, 2.75*m, 5.1*m
    f.box(0.,-.5*l-1.1*m,.18*m,b+.6*m,2.4*m,.36*m,'Planken')
    for i in range(3):
        f.box(0.,-.5*l-(2.42+.26*i)*m,(.25-.11*i)*m,2.4*m,.3*m,.12*m,'Eikenhout')
    f.box(0.,0.,-.1*m,b+.1*m,l+.1*m,.8*m,'Hardsteen')
    gaten = []
    for u in (-2.75,-1.15,2.,3.1):
        raam(f,gaten,u*m,1.12*m,.98*m,1.25*m,m,rng,.9,2,'Wit',-.5*l)
    gaten.append(([(.05*m,.38*m),(1.05*m,.38*m),(1.05*m,2.4*m),(.05*m,2.4*m)],.12*m,'Donkerrood','Wit'))
    raam(f,gaten,0.,3.3*m,1.1*m,.95*m,m,rng,.95,2,'Wit',-.5*l)
    muur(f,[(-.5*b,.3*m),(.5*b,.3*m),(.5*b,h),(0.,r),(-.5*b,h)],gaten,'Grachtengroen',-.5*l)
    vlakje(f,.55*m,-.5*l+.12*m-.03*m,1.92*m,.6*m,.62*m,'Ruit 4')
    # Boards: battens over the joints.
    for i in range(1,19):
        u = (-.5+i/19)*b
        top = r-(r-h)*abs(u)/(.5*b)
        stuk = openingen_v(u,gaten,.09*m)
        z0 = .3*m
        for p,q in stuk+[(top,top)]:
            if min(p,top)-z0 > .1*m:
                f.box(u,-.5*l-.012*m,.5*(z0+min(p,top)),.045*m,.03*m,min(p,top)-z0,'Grachtengroen')
            z0 = max(z0,q)
    for s in (-1,1):
        v = [(s*.5*b,-.5*l,.3*m),(s*.5*b,.5*l,.3*m),(s*.5*b,.5*l,h),(s*.5*b,-.5*l,h)]
        f.face(v if s > 0 else v[::-1],'Grachtengroen')
        g = f.child(s*.5*b,0.,0.,90.*s)
        for u in (-1.2,.9):
            vlakje(g,u*m,-.02*m,1.72*m,1.1*m,1.36*m,'Wit')
            vlakje(g,u*m,-.03*m,1.72*m,.92*m,1.18*m,'Ruit 4')
            vlakje(g,u*m+.012*m,-.04*m,1.72*m,.07*m,1.18*m,'Wit')
            vlakje(g,u*m,-.045*m,1.98*m,.92*m,.06*m,'Wit')
        for i in range(11):
            g.box((-.5+(i+.5)/11)*l,-.01*m,.62*m,.04*m,.03*m,.62*m,'Grachtengroen')
        # Roof with deep eaves, and all its snow.
        e = .62*m
        y0, y1 = -.5*l-1.5*m, .5*l+.4*m
        q0, q1 = (s*(.5*b+e),h-(r-h)*e/(.5*b)), (0.,r+.06*m)
        for dz,om in ((0.,1),(-.14*m,-1)):
            v = [(q0[0],y0,q0[1]+dz),(q0[0],y1,q0[1]+dz),(0.,y1,q1[1]+dz),(0.,y0,q1[1]+dz)]
            f.face(v[::om] if s > 0 else v[::-om],'Pannen 4' if om > 0 else 'Planken')
        f.beam((q0[0],y0-.01*m,q0[1]-.07*m),(0.,y0-.01*m,q1[1]-.07*m),.24*m,.07*m,'Wit')
        rijen = []
        for i in range(12):
            t = i/11
            y = y0+(y1-y0)*t
            rand = [(-.05,.0),(-.07,.16),(0.,.3),(.3,.36),(.7,.36),(1.,.4)]
            rijen.append([f.p(q0[0]+(q1[0]-q0[0])*u,y,q0[1]+(q1[1]-q0[1])*u+k*m*rng.uniform(.85,1.12)*(.35 if i in (0,11) else 1.)) for u,k in rand])
        sn.net(rijen)
        f.box(s*(.5*b+e),.5*(y0+y1),q0[1]-.06*m,.05*m,y1-y0,.14*m,'Wit')
        for i in range(17):                   # icicles
            y = y0+(y1-y0)*(i+.5)/17
            f.tube((s*(.5*b+e),y,q0[1]-.1*m),(s*(.5*b+e),y,q0[1]-rng.uniform(.25,.62)*m),.03*m,'Rijp 5',.004*m,n=4)
    for u in (-3.7,-1.25,1.25,3.7):
        z1 = r-(r-h)*abs(u)*m/(.5*b)-.12*m if abs(u) > 2 else h+.12*m
        f.tube((u*m,-.5*l-1.2*m,.36*m),(u*m,-.5*l-1.2*m,min(z1,h+.1*m)),.07*m,'Wit',n=6)
    f.box(0.,-.5*l-1.2*m,h+.12*m,b,.12*m,.16*m,'Wit')
    for u0,u1 in ((-3.7,-1.25),(1.25,3.7)):
        for z in (.72,1.22):
            f.box(.5*(u0+u1)*m,-.5*l-1.2*m,z*m,(u1-u0)*m,.05*m,.06*m,'Wit')
        for i in range(1,8):
            f.box((u0+(u1-u0)*i/8)*m,-.5*l-1.2*m,.8*m,.035*m,.035*m,.86*m,'Wit')
        sn.streng(f,(u0*m,-.5*l-1.2*m,1.25*m),(u1*m,-.5*l-1.2*m,1.25*m),.1*m,.06*m,rng,.3*m)
    f.box(-.24*b,.1*l,r+.1*m,.62*m,.62*m,2.2*m,'Steen rood')
    f.box(-.24*b,.1*l,r+1.2*m,.76*m,.76*m,.12*m,'Hardsteen')
    sn.hoop(f,-.24*b,.1*l,r+1.25*m,.36*m,.36*m,.14*m,rng,8,2)
    top = f.p(-.24*b,.1*l,r+1.3*m)
    bd.plume('Clubhuis • steam',C*top.x-S_*top.y,S_*top.x+C*top.y,top.z,2.6*m,mouth=.14*m,lean=-.9,wide=.2,haze=.02,seed=33,paint=False)
    lampjes(f,(-.5*b-.4*m,-.5*l-1.5*m,h-.1*m),(0.,-.5*l-1.52*m,h+.1*m),.22*m,9,.07*m)
    lampjes(f,(0.,-.5*l-1.52*m,h+.1*m),(.5*b+.4*m,-.5*l-1.5*m,h-.1*m),.22*m,9,.07*m)
    f.light('Clubhuis • lamp 1',(-1.8*m,-.5*l-.7*m,2.4*m),13.,.12,'ffbe72')
    f.light('Clubhuis • lamp 2',(2.2*m,-.5*l-.7*m,2.4*m),13.,.12,'ffbe72')
    # A bench with people who lace their skates, and skates on a rail.
    for u in (-2.5,2.6):
        f.box(u*m,-.5*l-.62*m,.82*m,2.*m,.42*m,.07*m,'Eikenhout')
        for v in (-.8,.8):
            f.box((u+v)*m,-.5*l-.62*m,.58*m,.07*m,.38*m,.44*m,'Eikenhout')
        for i in range(3):
            zitter(f.child((u-.62+.62*i)*m,-.5*l-.72*m,.36*m,rng.uniform(-18.,18.)),1.7*m,rng)
    bezet.append((x,d,.62*b))


def openingen_v(x, gaten, rand):
    """The stretches of z that openings take at x."""
    uit = []
    for g in gaten:
        zs = []
        for (a,b),(c,e) in zip(g[0],g[0][1:]+g[0][:1]):
            if (a > x-rand) != (c > x-rand) or (a > x+rand) != (c > x+rand):
                zs += [b,e]
        if zs:
            uit.append((min(p[1] for p in g[0])-rand,max(p[1] for p in g[0])+rand))
    return sorted(uit)


def zitter(f, h, rng, fijn=2, jas=None):
    """Somebody who sits and bends to the laces, a seat of .27 h high."""
    jas, muts, broek = jas or rng.choice(JASSEN), rng.choice(MUTSEN), rng.choice(BROEKEN)
    n = 8 if fijn > 1 else 5
    z = .28*h
    for s in (-1,1):
        f.tube((s*.06*h,.02*h,z+.02*h),(s*.09*h,-.24*h,z+.02*h),.065*h,broek,.05*h,n=6)
        f.tube((s*.09*h,-.24*h,z+.03*h),(s*.08*h,(-.24-.06*s)*h,.06*h),.048*h,broek,.034*h,n=6)
        f.box(s*.08*h,(-.27-.06*s)*h,.04*h,.055*h,.17*h,.055*h,'Jas zwart')
        f.box(s*.08*h,(-.28-.06*s)*h,.008*h,.012*h,.28*h,.016*h,'Staal')
    f.tube((0.,.03*h,z),(0.,-.14*h,z+.32*h),.125*h,jas,.1*h,n=n)
    f.lump(0.,-.15*h,z+.32*h,.115*h,.08*h,.06*h,jas,n=n)
    for s in (-1,1):
        f.tube((s*.115*h,-.15*h,z+.31*h),(s*.12*h,-.27*h,z+.12*h),.04*h,jas,.036*h,n=5)
        f.tube((s*.12*h,-.27*h,z+.12*h),(s*.085*h,-.34*h,z-.08*h),.036*h,jas,.03*h,n=5)
    f.lump(0.,-.24*h,z+.42*h,.057*h,.064*h,.068*h,'Huid koud',n=n)
    f.lump(0.,-.225*h,z+.455*h,.068*h,.074*h,.058*h,muts,n=n)


# --- Everybody in place ----------------------------------------------------------------------------

def helden(rng, u, v, n, q, jassen, mutsen, broek='Jas zwart'):
    """A club in line behind one another, all with their hands on their backs. The first of them is at (u, v)."""
    s = op_baan(*plek(u,v))[0]
    for i in range(n):
        x, d, ux, ud = baanplek(s,q)
        k = maat(d)
        f = poppetje('IJs • kop van de groep',x,d,atan2(ux,-ud)*180/pi+rng.uniform(-3.,3.),rng,schaatser,k=1.07,fijn=2,jas=jassen[i%len(jassen)],muts=mutsen[i%len(mutsen)],broek=broek,arm='rug' if i else 'een',been=1 if i%4 < 2 else -1,buk=rng.uniform(.75,1.))
        bezet.append((x,d,.98*k))
        if i%4 == 0:
            hoofdlicht(f)
        s -= 1.6*k


def bocht(rng, u0, v0, u1, v1, q, stap=1.12):
    """Bales of straw along the outside of a bend, with people behind them."""
    f = Frame('Balen')
    s, eind = op_baan(*plek(u0,v0))[0], op_baan(*plek(u1,v1))[0]
    i = 0
    while s < eind:
        x, d, ux, ud = baanplek(s,q)
        k = maat(d)
        if binnen([(x,d)],links)[0] or binnen([(x,d)],rechts)[0] or ver_van([(x,d)],_randen)[0] < 1.5*k:
            s, i = s+stap*k, i+1
            continue
        a = atan2(ud,ux)*180/pi
        baal(f,x,d,ijs(d),k,rng,a+rng.uniform(-5.,5.))
        bezet.append((x,d,.5*k))
        if i%4 == 0:                          # oil lamps mark the bends in the dark
            f.lump(x,d,ijs(d)+.56*k,.075*k,.075*k,.09*k,'Lampion',n=7)
            f.tube((x,d,ijs(d)+.4*k),(x,d,ijs(d)+.49*k),.05*k,'IJzer',n=6)
            if i%8 == 0:
                f.light('Balen • lamp %d %d'%(i,q > 0),(x,d,ijs(d)+1.*k),6.5*k*k,.09)
        elif i%5 == 2:
            baal(f,x+rng.uniform(-.1,.1)*k,d,ijs(d)+.43*k,k,rng,a+rng.uniform(-14.,14.))
        kant = 1. if q > 0 else -1.
        for j in range(2):
            y, w_ = d-kant*(1.1+.75*j+rng.uniform(-.2,.2))*k*ux+rng.uniform(-.4,.4)*k*ud, x+kant*(1.1+.75*j+rng.uniform(-.2,.2))*k*ud+rng.uniform(-.4,.4)*k*ux
            if rng.random() < .72 and vrij(w_,y,.27*k):
                poppetje('IJs • publiek',w_,y,atan2(-kant*ud,-(kant*ux))*180/pi+rng.uniform(-24.,24.),rng,mens,k=rng.choice((1.,1.,.96,.72)),doet=rng.choice(('staat','staat','juicht','wijst','houdt')))
        s, i = s+stap*k, i+1


def langs(rng, rand, van, tot, ver, stap, kijk, naam, hoogte, kans=.8, rijen=1, fijn=None):
    """Spectators along a shore, ver metres (times their scale) from its edge. van and tot count from 0 to 1."""
    P = rand[int(van*(len(rand)-1)):int(tot*(len(rand)-1))+1]
    t, groep = 0., 0
    for (a,b),(c,e) in zip(P,P[1:]):
        l = hypot(c-a,e-b)
        k = maat(b)
        while t < l:
            if groep <= 0:                    # people stand in knots, with room in between
                groep = rng.choice((1,2,2,3,4,5,7))
                t += k*rng.uniform(.4,3.4)*(1.-.75*kans)*2.
                continue
            groep -= 1
            for j in range(rijen):
                if j == 0 or rng.random() < .6:
                    r = (ver+.55*j+rng.uniform(-.25,.3))*k
                    x, d = a+(c-a)*t/l-r*(e-b)/l, b+(e-b)*t/l+r*(c-a)/l
                    if abs(x)*lens.scale(d,0.) < 25. and vrij(x,d,.2*k):
                        q = kijk if kijk is not None else atan2((e-b)/l,-(-(c-a)/l))*180/pi
                        poppetje(naam,x,d,q+rng.uniform(-28.,28.),rng,mens,z=hoogte(x,d),k=rng.choice((1.,1.04,.95,1.,.7)),fijn=fijn,doet=rng.choice(('staat','staat','staat','juicht','wijst','loopt')))
            t += stap*k*rng.uniform(.6,1.2)
        t -= l


def brugpubliek(rng):
    """The bridge is black with people."""
    k = maat(BD)
    for y,stap,kans,kijk in ((-.62,.185,.94,0.),(-.4,.2,.75,0.),(.1,.42,.5,None),(.62,.24,.7,180.)):
        x = -2.95
        while x < 2.95:
            if rng.random() < kans:
                a = rng.choice((90.,-90.,60.)) if kijk is None else kijk
                f = Frame('Brug • publiek',GX+x,BD+y+rng.uniform(-.03,.03),brugdek(x)+.012,a+rng.uniform(-24.,24.))
                mens(f,1.75*k*rng.choice((1.,1.05,.94,.72)),rng,1 if y < -.5 else 0,rng.choice(('staat','juicht','wijst','staat')) if kijk is not None else 'loopt')
            x += stap*rng.uniform(.8,1.25)


def riet(rng, rand, van, tot, naam, dicht=1., hoog=1.45, uit=.1):
    """Reeds with rime along the foot of a bank."""
    f = Frame('Oevers • riet')
    kroon = f.child(name='Bank scrub • '+naam)
    P = rand[int(van*(len(rand)-1)):int(tot*(len(rand)-1))+1]
    for (a,b),(c,e) in zip(P,P[1:]):
        l, k = hypot(c-a,e-b), maat(b)
        if abs(a)*lens.scale(b,0.) > 27. or l < 1e-6:
            continue
        nx, nd = (e-b)/l, -(c-a)/l
        for _ in range(max(1,round(dicht*l/(.55*k)))):
            if float(bd._noise(np.array(.5*a),np.array(.5*b),13)) < .42 and rng.random() < .75:
                continue
            t, r = rng.random(), (uit+rng.uniform(.1,.95))*k
            x, d = a+(c-a)*t+nx*r, b+(e-b)*t+nd*r
            eerst = len(kroon.parts.faces)
            g = kroon.child(x,d,ijs(d)+.03*k)
            rietpol(g,0.,0.,hoog*k*rng.uniform(.7,1.15),24 if b < -30. else 14 if b < -12. else 8,rng,.34*k)
            g.finish_crown(eerst)


def vuurkorf(naam, x, d, z, rng, watt=9.):
    """An iron basket of embers on three legs."""
    k = maat(d)
    f = Frame('Vuurkorven',x,d,z)
    for a in (.3,2.4,4.5):
        f.tube((.3*k*cos(a),.3*k*sin(a),0.),(.16*k*cos(a),.16*k*sin(a),.5*k),.022*k,'IJzer',n=4)
    ringen(f,[(.46*k,.17*k),(.5*k,.2*k)],'IJzer',9)
    for i in range(9):
        a, b = 2*pi*i/9, 2*pi*(i+1)/9
        f.tube((.2*k*cos(a),.2*k*sin(a),.48*k),(.3*k*cos(a),.3*k*sin(a),.92*k),.018*k,'IJzer',n=4)
        f.tube((.3*k*cos(a),.3*k*sin(a),.9*k),(.3*k*cos(b),.3*k*sin(b),.9*k),.02*k,'IJzer',n=4)
    for i in range(10):
        a, r = 2.4*i, .16*k*sqrt(i/10)
        f.lump(r*cos(a),r*sin(a),(.62+.1*(i%3))*k,.1*k,.1*k,.085*k,'Vuur' if i%3 else 'Teerhout',rng,6)
    for i in range(3):
        a = 2.1*i
        f.tube((-.2*k*cos(a),-.2*k*sin(a),.7*k),(.17*k*cos(a),.17*k*sin(a),1.02*k),.05*k,'Teerhout',n=5)
    f.light(naam,(0.,-.1*k,1.25*k),watt*k*k,.12,'ff9448')
    bezet.append((x,d,.8*k))


def ijshockey(x, d, rng):
    """Boys with sticks between two goals of coats and bags."""
    k = maat(d)
    f = Frame('IJs • hockey')
    for s in (-1,1):
        g = f.child(x+s*5.2*k,d+s*.7*k,ijs(d),90.*s+14.)
        bezet.append((x+s*5.2*k,d+s*.7*k,1.3*k))
        for u in (-.9,.9):
            g.tube((u*k,0.,0.),(u*k,0.,1.2*k),.05*k,'Pompeblad',n=6)
            g.tube((u*k,0.,1.2*k),(u*k,.7*k,.04*k),.03*k,'Pompeblad',n=5)
        g.tube((-.9*k,0.,1.2*k),(.9*k,0.,1.2*k),.05*k,'Pompeblad',n=6)
        for i in range(9):
            u = -.9+1.8*i/8
            g.tube((u*k,0.,1.18*k),(u*k,.7*k,.04*k),.01*k,'Zeil',n=3)
        for i in range(1,5):
            g.tube((-.9*k,.7*k*i/5,(1.18-1.14*i/5)*k),(.9*k,.7*k*i/5,(1.18-1.14*i/5)*k),.01*k,'Zeil',n=3)
    for i in range(9):
        a, b = x+rng.uniform(-4.2,4.2)*k, d+rng.uniform(-2.4,2.4)*k
        if not vrij(a,b,.5*k):
            continue
        turn = atan2(x+.4*k-a,-(d-b))*180/pi+rng.uniform(-20.,20.)
        g = f.child(a,b,ijs(b)+.004,turn)
        h = rng.uniform(1.25,1.6)*k
        schaatser(g,h,rng,1,arm='twee',buk=.4)
        g.tube((.1*h,-.18*h,.62*h),(.16*h,-.62*h,.03*h),.012*h,'Planken',n=4)
        g.beam((.16*h,-.62*h,.025*h),(.02*h,-.72*h,.02*h),.05*h,.02*h,'Planken')
    f.lump(x+.4*k,d,ijs(d)+.04*k,.07*k,.07*k,.04*k,'Zwart',n=6)


def leven(rng):
    """The people who do not race."""
    # A child with a chair on the clear strip below the chart, an old man, a couple, a sledge.
    kind_met_stoel('IJs • kind met stoel 1',*plek(6.35,.9),-52.,rng,'Jas geel','Jas rood')
    kind_met_stoel('IJs • kind met stoel 2',*plek(7.5,.862),-118.,rng,'Jas blauw','Jas oranje',1.05)
    kind_met_stoel('IJs • kind met stoel 3',*plek(-8.4,.752),40.,rng,'Jas roze','Jas turkoois',1.1)
    x, d = plek(4.6,.846)
    opa(Frame('IJs • opa',x,d,ijs(d)+.004,-64.),1.74*maat(d),rng)
    bezet.append((x,d,.5*maat(d)))
    x, d = plek(5.9,.822)                   # father and mother with a child between them
    k = maat(d)
    for u,h,j,m_ in ((-.46,1.8,'Jas marine','Jas oranje'),(0.,1.02,'Jas rood','Jas wit'),(.44,1.68,'Jas groen','Jas geel')):
        g = Frame('IJs • gezin',x+u*k,d+.12*abs(u)*k,ijs(d)+.004,-26.+18.*u)
        met_ijzers(g,h*k,rng,2,doet='staat',jas=j,muts=m_)
    bezet.append((x,d,.8*k))
    x, d = plek(3.2,.812)
    k = maat(d)
    g = Frame('IJs • slee',x,d,ijs(d)+.004,-72.)
    slee(g,k,rng)
    h = g.child(0.,-1.75*k)
    schaatser(h,1.76*k,rng,2,jas='Jas bruin',muts='Jas groen',arm='een',buk=.35)
    for s in (-1,1):
        g.tube((s*.18*k,-.6*k,.2*k),(.04*k,-1.6*k,.92*k),.012*k,'Touw',n=3)
    bezet.append((x-.9*k,d-.3*k,1.1*k))
    x, d = plek(7.9,.836)
    hond(Frame('IJs • hond',x,d,ijs(d)+.004,-60.),1.15*maat(d))
    # Somebody ties his skates on a bale in the left corner, others at the right.
    f = Frame('Oevers • balen')
    for u,v,turn in ((-7.6,.905,34.),(-8.9,.874,60.),(8.3,.905,-40.)):
        x, d = plek(u,v)
        k = maat(d)
        baal(f,x,d,ijs(d),1.15*k,rng,turn)
        zitter(Frame('Oevers • schaatsen aan',x+.12*k*sin(radians(turn)),d-.12*k*cos(radians(turn)),ijs(d)+.02*k,turn),1.72*k,rng)
        bezet.append((x,d,.8*k))
    for u,v,a in ((-3.6,.706,30.),(-2.3,.7,-150.),(-8.6,.69,60.),(-1.2,.668,10.),(-7.9,.655,80.),(7.7,.7,-80.),(8.4,.735,-30.),(7.2,.665,160.),(3.7,.79,-40.)):
        x, d = plek(u,v)
        for i in range(rng.choice((1,2,2,3))):
            a_, b_ = x+.62*i*maat(d), d+rng.uniform(-.2,.2)*maat(d)
            if vrij(a_,b_,.3*maat(d)):
                g = Frame('IJs • wandelaars',a_,b_,ijs(b_)+.004,a+rng.uniform(-20.,20.))
                met_ijzers(g,rng.choice((1.75,1.7,1.2))*maat(d),rng,1,doet=rng.choice(('staat','loopt','wijst')))


def losse(rng, n):
    """Skaters on their own beside the course."""
    tel = 0
    for _ in range(n*6):
        u, v = rng.uniform(-24.,24.), .612+.2*rng.random()**1.2
        x, d = plek(u,v)
        k = maat(d)
        s, q, h = op_baan(x,d)
        if abs(q) < 1.45*h or d > -5.6 or not binnen([(x,d)],WATER)[0] or ver_van([(x,d)],_randen)[0] < 1.2*k or not vrij(x,d,.45*k):
            continue
        a = rng.random()*360.
        stel = rng.random() < .3
        for i in range(2 if stel else 1):
            f = Frame('IJs • losse schaatsers',x+.55*i*k*cos(radians(a)),d+.55*i*k*sin(radians(a)),ijs(d)+.004,a)
            schaatser(f,rng.choice((1.75,1.8,1.65,1.25))*k,rng,1 if d < -16. else 0,buk=rng.uniform(0.,.6))
        tel += 1
        if tel == n:
            break
    print('LOSSE SCHAATSERS',tel,flush=True)


WATER = [p for p in wal_links if p[1] < 20.]+[(GX,-4.6)]+[p for p in wal_rechts if p[1] < 20.]+[p for p in oever_r if p[1] < 20.]+oever_l


# --- Things on the snow ----------------------------------------------------------------------------

def hek(f, a, b, hoogte, rng, m=None):
    """A fence of split posts and two rails, with snow on it, from a to b (x, d)."""
    m, l = m or maat(.5*(a[1]+b[1])), hypot(b[0]-a[0],b[1]-a[1])
    sn, n = Wit('Hekken • sneeuw'), max(2,round(l/(2.1*m)))
    P = [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
    P = [(x,d,hoogte(x,d)) for x,d in P]
    for x,d,z in P:
        f.tube((x,d,z-.1*m),(x+rng.uniform(-.04,.04)*m,d,z+1.15*m),.07*m,'Eikenhout',.06*m,n=6)
        sn.hoop(f,x,d,z+1.13*m,.1*m,.1*m,.1*m,rng,6,2)
    for h in (.5,.92):
        for p,q in zip(P,P[1:]):
            f.tube((p[0],p[1],p[2]+h*m),(q[0],q[1],q[2]+(h+rng.uniform(-.05,.05))*m),.045*m,'Eikenhout',n=5)
        sn.rol([f.p(x,d,z+(h+.03)*m) for x,d,z in P],.1*m,.07*m,rng)


def fiets(f, k, mat, rng):
    """A Dutch bicycle on its stand, its saddle under snow. It points along +x."""
    for x in (-.55,.55):
        for i in range(12):
            a, b = 2*pi*i/12, 2*pi*(i+1)/12
            f.tube(((x+.34*cos(a))*k,0.,(.35+.34*sin(a))*k),((x+.34*cos(b))*k,0.,(.35+.34*sin(b))*k),.022*k,'Zwart',n=4)
        for i in range(4):
            a = pi*i/4+.3
            f.tube(((x+.33*cos(a))*k,0.,(.35+.33*sin(a))*k),((x-.33*cos(a))*k,0.,(.35-.33*sin(a))*k),.006*k,'Staal',n=3)
    for p,q in (((-.55,.35),(-.08,.32)),((-.08,.32),(-.2,.86)),((-.2,.8),(.38,.82)),((-.08,.32),(.4,.72)),((-.55,.35),(-.2,.78)),((.36,.98),(.55,.35))):
        f.tube((p[0]*k,0.,p[1]*k),(q[0]*k,0.,q[1]*k),.022*k,mat,n=5)
    f.tube((.36*k,-.26*k,1.05*k),(.36*k,.26*k,1.05*k),.02*k,'Staal',n=4)
    for s in (-1,1):
        f.tube((.36*k,s*.26*k,1.05*k),(.24*k,s*.27*k,1.04*k),.026*k,'Zwart',n=4)
    f.lump(-.22*k,0.,.92*k,.14*k,.08*k,.045*k,'Leer',n=7)
    f.box(-.6*k,0.,.76*k,.36*k,.14*k,.03*k,'Zwart')
    sn = Wit('Hekken • sneeuw')
    sn.hoop(f,-.22*k,0.,.95*k,.14*k,.09*k,.08*k,rng,6,2)
    sn.streng(f,(-.77*k,0.,.77*k),(-.44*k,0.,.77*k),.15*k,.08*k,rng,.16*k)


def struik(f, h, rng, naam):
    """A bush of bare twigs, white with frost."""
    kroon = f.child(name='Bank scrub • '+naam)
    eerst = len(kroon.parts.faces)
    for i in range(20):
        a, s = 2.39996*i, sqrt((i+.5)/20)
        l = h*rng.uniform(.8,1.1)*(1.-.32*s)
        top = (.62*h*s*cos(a),.62*h*s*sin(a),l)
        leaf(kroon,(0.,0.,0.),hypot(*top[:2])+.001,.012*h,a,l,rng.choice(('Schors','Rijp 0','Rijp 1')))
        for _ in range(9):
            g = rng.uniform(.35,1.)
            leaf(kroon,(top[0]*g,top[1]*g,top[2]*g),h*rng.uniform(.1,.24),h*.012,a+rng.uniform(-1.4,1.4),h*rng.uniform(.0,.17),'Rijp %d'%rng.choice((2,3,4,5,6)))
    kroon.finish_crown(eerst)


def sneeuwpop(f, k, rng):
    sn = Wit('Sneeuwpop')
    for z,r in ((.0,.52),(.72,.38),(1.28,.27)):
        rijen = [[f.p(r*k*cos(b)*cos(2*pi*i/14),r*k*cos(b)*sin(2*pi*i/14),(z+.86*r+.94*r*sin(b))*k) for i in range(14)] for b in (-1.2,-.7,-.2,.3,.8,1.25)]
        sn.net(rijen,True)
        q = len(sn.v)-14
        sn.v.append(tuple(f.p(0.,0.,(z+1.8*r)*k)))
        sn._erbij([(q+i,q+(i+1)%14,len(sn.v)-1) for i in range(14)])
    f.tube((0.,-.24*k,1.54*k),(.04*k,-.55*k,1.5*k),.045*k,'Jas oranje',.008*k,n=6)
    for s in (-1,1):
        f.lump(s*.1*k,-.235*k,1.63*k,.03*k,.03*k,.03*k,'Zwart',n=5,bands=2)
        f.tube((s*.3*k,0.,1.*k),(s*.78*k,-.05*k,1.32*k),.022*k,'Schors',.012*k,n=4)
    for i in range(3):
        f.lump(0.,(-.36-.015*(-1)**i)*k,(.86+.16*i)*k,.03*k,.03*k,.03*k,'Zwart',n=5,bands=2)
    ringen(f,[(1.7*k,.33*k),(1.73*k,.33*k),(1.74*k,.2*k),(2.06*k,.19*k)],'Zwart',10)
    f.tube((0.,0.,1.24*k),(0.,0.,1.34*k),.25*k,'Jas rood',.23*k,n=10)
    f.box(.14*k,-.33*k,1.02*k,.12*k,.05*k,.42*k,'Jas rood')


def roeiboot(f, k, rng):
    """A rowing boat, upside down under its snow for the winter."""
    n, L, B = 12, 2.1*k, .72*k
    rijen = []
    for i in range(n+1):
        t = -1.+2.*i/n
        b = B*(1.-abs(t)**2.6)**.6+.02*k
        rijen.append([(t*L,b*cos(pi*j/6),.06*k+.62*k*(1.-.3*t*t)*sin(pi*j/6)) for j in range(7)])
    f.shape([p for r in rijen for p in r],[(i*7+j,i*7+j+7,i*7+j+8,i*7+j+1)[::-1] for i in range(n) for j in range(6)],'Fries blauw')
    Wit('Hekken • sneeuw').net([[f.p(x*.94,y*.8,z+.09*k*(1. if 0 < j < 4 else .1)) for j,(x,y,z) in enumerate(r[1:6])] for r in rijen[1:-1]])


def bankje(f, k, rng):
    for x in (-.8,.8):
        f.box(x*k,0.,.22*k,.07*k,.44*k,.44*k,'IJzer')
        f.box(x*k,.2*k,.62*k,.06*k,.06*k,.6*k,'IJzer')
    f.box(0.,-.02*k,.46*k,1.9*k,.46*k,.05*k,'Grachtengroen')
    for z in (.66,.84):
        f.box(0.,.17*k,z*k,1.9*k,.04*k,.12*k,'Grachtengroen')
    Wit('Hekken • sneeuw').streng(f,(-.93*k,-.04*k,.48*k),(.93*k,-.04*k,.48*k),.42*k,.12*k,rng,.4*k)


def oevers(rng):
    """Fences, bicycles, bushes and play on the snow of both near banks."""
    f = Frame('Oevers • hekken')
    for a,b in (((-23.4,-45.6),(-17.6,-47.4)),((-15.8,-48.),(-10.2,-52.4))):
        hek(f,a,b,hl,rng)
    for a,b in (((10.8,-50.6),(16.4,-45.4)),((17.8,-44.4),(23.2,-40.2)),((23.4,-29.6),(26.8,-21.4))):
        hek(f,a,b,hr,rng)
    for i in range(7):
        x, d = -20.6+.95*i, -40.2-.32*i+rng.uniform(-.1,.1)
        fiets(Frame('Oevers • fietsen',x,d,hl(x,d),78.+rng.uniform(-9.,9.)),1.02*maat(d),rng.choice(('Zwart','Grachtengroen','Donkerblauw','Donkerrood','Zwart')),rng)
    for i in range(5):
        x, d = 15.2+1.*i, -40.6+.42*i
        fiets(Frame('Oevers • fietsen',x,d,hr(x,d),104.+rng.uniform(-9.,9.)),1.02*maat(d),rng.choice(('Zwart','Donkerblauw','Zwart','Donkerrood')),rng)
    x, d = -13.4,-44.4
    sneeuwpop(Frame('Oevers • sneeuwpop',x,d,hl(x,d)-.03,18.),1.05*maat(d),rng)
    for u,v,a,j in ((-1.5,-.5,60.,'Jas rood'),(1.35,-.3,-70.,'Jas geel'),(.3,1.4,-170.,'Jas groen')):
        poppetje('Oevers • kinderen',x+u,d+v,a,rng,z=hl(x+u,d+v),k=.68,fijn=2,doet='juicht',jas=j)
    x, d = -17.6,-51.
    roeiboot(Frame('Oevers • roeiboot',x,d,hl(x,d)-.03,24.),1.1,rng)
    for x,d,a in ((13.4,-43.8,-32.),(21.2,-33.6,-50.)):
        bankje(Frame('Oevers • banken',x,d,hr(x,d)-.02,a),1.05*maat(d),rng)
    for i,(x,d,h) in enumerate(((-23.,-49.5,1.5),(-20.4,-52.,1.2),(-12.4,-49.4,1.1),(-22.6,-41.8,1.4),(-19.2,-26.4,1.2),(13.2,-53.,1.4),(17.8,-49.6,1.6),(22.4,-46.4,1.5),(20.6,-41.4,1.),(12.6,-47.,1.),(24.8,-34.,1.4),(18.6,-29.6,.9))):
        struik(Frame('Oevers • struiken',x,d,(hl if x < 0 else hr)(x,d)-.02),h*maat(d)*1.25,rng,'struiken %d'%(i%3))
    # Two on their way with a sledge, and one with a camera on three legs.
    for x,d,a,doet in ((14.6,-47.6,-118.,'loopt'),(15.5,-46.8,-122.,'loopt'),(-15.6,-41.,64.,'loopt'),(-18.6,-44.2,120.,'staat'),(19.,-37.6,-60.,'loopt')):
        poppetje('Oevers • wandelaars',x,d,a,rng,z=(hl if x < 0 else hr)(x,d),fijn=2,doet=doet)
    slee(Frame('Oevers • slee',16.9,-46.2,hr(16.9,-46.2),-118.),.95,rng,'Jas blauw')
    x, d = 9.7,-42.6
    g = Frame('Oevers • camera',x,d,hr(x,d),-46.)
    mens(g,1.76*maat(d),rng,2,'houdt','Jas bruin','Jas groen')
    for a in (0.,2.1,4.2):
        g.tube((0.,-.62,1.32),(.34*sin(a),-.62-.34*cos(a),0.),.022,'IJzer',n=4)
    g.box(0.,-.62,1.42,.16,.22,.17,'Zwart')
    g.tube((0.,-.7,1.42),(0.,-.92,1.42),.06,'Zwart',.065,n=8)


def in_de_stad(rng, n):
    """Walkers on the square, in the park and along the canal, lamps and benches."""
    tel = 0
    vakken = ((1.2,13.,-4.1,5.6,5),(-20.,-4.2,-3.4,5.8,4),(-3.95,-3.35,-2.4,16.,2),(-.45,.05,-2.4,16.,2),(7.,18.,3.6,7.2,2))
    while tel < n:
        x0, x1, d0, d1, _ = rng.choices(vakken,[v[4] for v in vakken])[0]
        x, d = rng.uniform(x0,x1), rng.uniform(d0,d1)
        k = maat(d)
        if hypot(x-TX,d-TD) < 3.4 or not binnen([(x,d)],stad)[0] or ver_van([(x,d)],_randen)[0] < .5*k or not vrij(x,d,.4*k):
            continue
        a = rng.random()*360.
        for i in range(rng.choice((1,1,2,2,3))):
            poppetje('Stad • wandelaars',x+.62*i*k*cos(radians(a)),d+.62*i*k*sin(radians(a)),a+rng.uniform(-20.,20.),rng,z=grond(d),fijn=1 if d < 4. else 0,k=rng.choice((1.,1.,.95,.68)),doet=rng.choice(('loopt','loopt','staat','wijst')))
        tel += 1
    for i,(x,d,watt) in enumerate(((3.,-4.2,5.),(8.4,-4.4,5.),(12.8,-2.8,5.),(16.2,2.6,5.),(-4.5,-3.6,0.),(-9.4,-3.9,5.),(-14.8,-2.2,5.),(-19.,1.,5.),(-3.5,4.2,4.),(-.45,2.6,4.),(-3.5,12.6,4.),(-.4,9.6,0.))):
        lantaarn(Frame('Lantaarns',x,d,grond(d)),4.4*maat(d),'Lantaarn %d'%i if watt else None,watt)
    for x,d,a in ((-11.6,.2,20.),(-9.8,-.9,-10.),(-16.2,1.4,30.),(9.8,.4,-20.),(13.4,1.4,-30.)):
        bankje(Frame('Stad • banken',x,d,grond(d),a),1.05*maat(d),rng)
    k = maat(-1.)
    sneeuwpop(Frame('Park • sneeuwpop',-10.9,-2.6,grond(-2.6),10.),1.1*k,rng)


# --- The picture -----------------------------------------------------------------------------------

PADEN += [([(TX-4.2,-3.9),(TX-1.,-3.5),(TX+4.6,-3.4),(TX+8.,-2.4)],1.5,.9), ([(TX+3.4,-3.),(TX+3.6,1.),(TX+2.,4.4)],1.2,.8), ([(-22.,1.),(-15.,-1.6),(-9.,-2.7),(-5.4,-3.6)],.42,.85),
          ([(-13.,-2.2),(-8.6,.6),(-7.,4.6),(-6.6,8.)],.36,.75), ([(-4.4,-3.6),(-3.9,2.),(-3.9,9.),(-3.8,18.)],.5,.85), ([(.1,-3.6),(-.1,6.),(-.2,18.)],.4,.85),
          ([(-24.,-37.5),(-17.6,-36.4),(-13.6,-38.),(-11.4,-41.6)],.8,.8), ([(-17.6,-36.4),(-15.,-41.6),(-12.2,-46.8),(-9.6,-49.6)],.55,.65), ([(27.,-39.6),(19.4,-39.2),(13.6,-41.6),(9.8,-43.8)],.7,.8), ([(13.6,-41.6),(15.4,-47.4),(13.6,-56.)],.5,.62), ([(19.4,-39.2),(21.8,-30.),(24.2,-19.)],.5,.6)]
ijskleur()
ijsveld()
landkleur()


def hoogte_land(x, d):
    return grond(d)


def oeverhoogte(rand):
    P = np.array(rand)
    def z(x, d):
        s = maat(d)
        r = float(np.hypot(P[:,0]-x,P[:,1]-d).min())
        return ijs(d)+s*(.42+.62*glad(r/(6.*s))+.22*(float(bd._noise(np.array(.5*x),np.array(.5*d),9))-.5)*min(1.,r/s))
    return z


terrein('Plain',stad,.7,hoogte_land)
hl, hr = oeverhoogte(oever_l), oeverhoogte(oever_r)
terrein('Shore',links,.9,hl)
terrein('Bank',rechts,.9,hr)
wit_l = [p for p in wal_links if p[0] < -3.2-2.]
talud('Road bed',wit_l,1.7,lambda x,d: grond(d),4)
talud('Gravel',oever_l,1.5,hl,5)
talud('Wheel tracks',oever_r,1.5,hr,6)
kade = Frame('Kade')
rng = Random(1170)
kademuur(kade,[p for p in wal_links if p[0] >= -5.6 and p[1] < 0.]+[(GL(d),d) for d in reeks(-3.6,GRACHT,.7)]+[(GL(GRACHT),GRACHT)],rng)
kademuur(kade,[(GR(d),d) for d in reeks(GRACHT,-4.4,-.7)]+[p for p in wal_rechts if p[1] < 30.],rng)
kademuur(kade,[(GL(GRACHT),GRACHT),(GX,GRACHT),(GR(GRACHT),GRACHT)],rng)

oldehove()
brug()
grote_kerk()
bonifatius()
kanselarij()
waag()
ophaalbrug(10.4,1.2*maat(10.4),rng)

rh = Random(31)
straat('Huizen • gracht links',(-3.95,14.4),(-3.9,18.2),rh,1,8.)
straat('Huizen • gracht rechts',(.2,18.2),(.16,5.2),rh,2,8.)
straat('Huizen • park',(-23.5,9.6),(-15.4,7.4),rh,2,8.5)
straat('Huizen • plein',(8.,7.6),(14.2,8.3),rh,2,9.)
straat('Huizen • haven',(14.4,8.4),(19.,14.),rh,2,8.)
straat('Huizen • achter 1',(2.6,13.4),(13.,13.8),rh,1,8.)
straat('Huizen • achter 2',(-24.,15.2),(-15.6,14.6),rh,1,8.)

stad_ = binnenstad()
land = friesland()
friesland_vol(Random(8))
for i,(x,h,w_,l_,dd) in enumerate(((.34,5.75,.62,.42,42.),(.98,5.2,.62,.42,42.5))):
    bd.put(bd.skyscraper(h,w_,l_,style='glass',crown='flat',tone='7d97ab'),'Kantoortoren %d'%i,x,dd,grond(dd)-.05,-.3,haze=.24,sky=.12)
for i,(x,d,h) in enumerate(((12.8,41.,3.2),(14.,41.5,2.9))):
    bd.put(bd.chimney(h,r=.13,tone='c9bdb0',bands=None),'Zuivel • schoorsteen %d'%i,x,d,grond(d)-.05,0.,haze=.22,sky=.12)
    bd.plume('Zuivel • schoorsteen %d • steam'%i,x,d,grond(d)+h-.06,2.1,mouth=.12,lean=-.9,wide=.2,haze=.22,seed=3+i,paint=False)

zuivel = city_parts()
for x,y,w_,l_,h in ((0.,0.,2.3,1.1,.72),(-1.75,.1,1.,.9,.5),(1.5,.35,.7,.6,1.25)):
    zuivel.block(x,y,.5*h,w_,l_,h,'Pleister')
    zuivel.block(x,y,h+.03,w_+.05,l_+.05,.06,'Daksneeuw')
    for i in range(int(w_/.2)):
        for z in ((.2,.48) if h > .6 else (.22,)):
            u = x-.5*w_+.2*(i+.5)
            zuivel.face([(u-.06,y-.5*l_-.008,z),(u+.06,y-.5*l_-.008,z),(u+.06,y-.5*l_-.008,z+.15),(u-.06,y-.5*l_-.008,z+.15)],'Ruit 4' if (3*i)%5 < 2 else 'Ruit 0')
for i in range(3):
    zuivel.vertical(-2.7-.42*i,.1,0.,.95,.18,'Staal',n=12)
    zuivel.vertical(-2.7-.42*i,.1,.95,1.06,.18,'Daksneeuw',.02,n=12)
bd.put(zuivel,'Zuivel • fabriek',13.4,39.6,grond(39.6)-.03,-.16,haze=.2,sky=.12)
# Smoke from the hearths, straight up in the frost and a little to the left.
rk = sorted((p for p in ROOK if abs(C*p.x-S_*p.y) < 21. and p.z > 1.6),key=lambda p: C*p.x-S_*p.y)
for i,j in enumerate((1,len(rk)//6,len(rk)//3,len(rk)//2,3*len(rk)//4,len(rk)-3)):
    p = rk[j]
    d = S_*p.x+C*p.y
    bd.plume('Schoorsteen %d • steam'%i,C*p.x-S_*p.y,d,p.z-.02,5.4*maat(d),mouth=.11*maat(d),lean=-.42,wide=.14,haze=.06+.004*d,seed=41+i,paint=False)

# On the ice.
ri = Random(1909)
helden(ri,-2.9,.776,8,.36,('Jas oranje',),('Jas wit','Jas blauw'))
helden(ri,1.9,.962,7,.3,('Fries blauw',),('Jas oranje',))
kraam('Kraam soep',6.15,-27.6,-22.,ri,('Fries blauw','Fries wit'))
kraam('Kraam chocola',14.8,-19.6,-24.,ri,('Jas oranje','Zeil'),3.2,9.,4)
kraam('Kraam koek',18.2,-13.2,-34.,ri,('Jas rood','Zeil'),3.2,7.,3,stoom=False)
for x,d,r in ((6.15,-27.9,1.7),(6.15,-29.2,1.2),(14.8,-20.,1.6),(18.2,-13.4,1.2)):
    bezet.append((x,d,r))
stempelpost(-6.7,-21.2,20.,ri)
bezet += [(-6.7,-21.2,1.5),(-6.1,-23.2,1.3),(-5.6,-24.4,1.),(4.4,-10.3,.2),(-2.2,-19.4,.2),(8.,-18.2,.2)]
fanfare(-5.3,-12.7,10.,ri)
skutsje(ri)
arrenslee(12.4,-28.2,172.,ri)
bocht(ri,4.4,.684,2.,.746,-1.22)
bocht(ri,-2.4,.776,-3.4,.88,1.2)
leven(ri)
for i,(u,v) in enumerate(((5.2,.797),(-3.7,.692),(8.6,.868),(13.6,.742),(-9.4,.7))):
    x, d = plek(u,v)
    vuurkorf('Vuurkorf %d'%i,x,d,ijs(d),ri,13.)
vuurkorf('Vuurkorf oever',-13.,-39.6,hl(-13.,-39.6),ri,13.)
peloton(Random(97))
ijshockey(-14.6,-13.4,ri)
losse(ri,46)

# Park, quays and banks.
muziektent(-7.7,1.5)
brugpubliek(ri)
langs(ri,wal_rechts,.0,.3,.42,1.05,0.,'Kade • publiek',lambda x,d: grond(d),.72,2,1)
langs(ri,wal_links,.52,.99,.55,1.1,0.,'Park • publiek',lambda x,d: grond(d),.7,2,1)
langs(ri,oever_l,.24,.6,.6,1.3,None,'Oevers • publiek',lambda x,d: hl(x,d),.6)
langs(ri,oever_r,.42,.86,.6,1.5,None,'Oevers • publiek',lambda x,d: hr(x,d),.55)
clubhuis(-16.4,-30.4,46.,ri)
rb = Random(15)
for i,(x,d,h) in enumerate(((-20.4,2.6,4.2),(-17.6,-.9,4.5),(-14.4,3.4,4.1),(-12.4,-1.9,4.2),(-10.4,3.6,3.9),(-16.6,5.6,3.9),(-22.6,5.2,4.),(9.4,4.2,3.5),(12.2,2.2,3.8),(15.2,4.6,3.8),(18.2,8.6,3.4),(-6.9,12.,2.7),(-5.,13.4,2.6))):
    rijpboom(Frame('Park • stammen',x,d,grond(d)),h,rb,'park %d'%(i%4))
for i,(x,d,h) in enumerate(((-20.4,-35.5,8.4),(-24.2,-24.6,6.6),(-27.,-13.6,5.2),(19.2,-36.4,8.2),(23.2,-25.4,6.4),(26.2,-13.,5.1))):
    rijpboom(Frame('Oevers • stammen',x,d,(hl if x < 0 else hr)(x,d)),h,rb,'oever %d'%i,.38,24,10,30 if d < -30. else 24,.26,.62)
for i,(x,d) in enumerate(((-13.6,-37.2),(-11.,-41.2),(-22.6,-21.2),(12.7,-36.8),(15.7,-31.8),(19.9,-24.8),(10.6,-40.6))):
    knotwilg(Frame('Oevers • stammen',x,d,(hl if x < 0 else hr)(x,d)),3.3*maat(d),rb,'knotwilgen %d'%(i%3))
riet(rb,wal_links,.35,.8,'riet park',1.1)
oevers(ri)
in_de_stad(ri,58)
riet(rb,oever_l,.14,.72,'riet links',1.2)
riet(rb,oever_r,.36,.9,'riet rechts',1.2)
rv = Random(3)
for i,(x,d,h,b) in enumerate(((8.3,-25.4,4.2,1.5),(-8.6,-19.4,3.7,1.25),(-3.05,-5.3,2.1,.72),(1.15,-5.3,2.1,.72),(-12.6,-33.2,4.6,1.7),(16.9,-21.6,3.6,1.2))):
    vlaggenmast('Vlag %d'%i,x,d,ijs(d) if x > -12. else hl(x,d),h,b,rv)
fl = Frame('Vlaggenlijnen')
for a,b,n in (((-3.4,-9.4),(4.4,-10.3),19),((-2.2,-19.4),(8.,-18.2),20)):
    k = maat(a[1])
    for x,d in (a,b):
        fl.tube((x,d,ijs(d)),(x,d,ijs(d)+4.6*k),.055*k,'Wit',.04*k,n=6)
        fl.lump(x,d,ijs(d)+4.65*k,.07*k,.07*k,.07*k,'Goud',n=6)
    vlaggenlijn(fl,(*a,ijs(a[1])+4.5*k),(*b,ijs(b[1])+4.5*k),.5*k,n,.42*k,.6*k)

Wit.klaar()
klaar()

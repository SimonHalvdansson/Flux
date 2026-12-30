"""Helsingborg. Kärnan on the edge of the upper town, with the lower town, the Öresund and the Danish shore behind it.

The camera looks along a bearing of 253 degrees (west-south-west): x points to 343, d to 253. From left to right as on the map: the
station and the ferry berths (223 degrees, moved in from beyond the left edge), the town hall (245), Helsingør (252), Kärnan (253),
Kronborg (258) and the white cultural centre at the marina (259). The evening sun stands on the right.

Drawn from research notes and from memory, without photographs or a map. The notes give the positions, the keep (35 m tall, 15 m wide,
brick, narrow openings and a larger arched window, a battlement parapet, a metal stair up to an arched door), the town hall of red-brown
brick with its clock tower of 65 m, and Kronborg with its court, copper roofs and spires. Kronborg is drawn about twice as large as it
looks from here. Unchecked: the turn of the keep, the side of its stair, its stair turret and flag, the turrets of the terrace, the shapes
of the station, the church, the cultural centre and the ferries, the outline of the Danish hills. The park with its rhododendrons and ice
cream stand, the street with its houses and the gardens with their greenhouses are invented.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, target = 13., 4.9
lean = radians(pitch)
aim_camera(xyz(0.,-focus*cos(lean),target+focus*sin(lean)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts, city_paving
from civic import arch, archivolt, lathe, polygon, rings, saloon, strollers
from hillside import TreeSpan, color, foliage, key, moments, sunrise, sunset

dice, lens = Random(253), bd.Lens()
TORN, VRID = (-.6,0.), radians(22.)                 # the middle of the keep and its turn
NERE, KUST = -5., .4105                             # the level of the lower town, and the far shore in the frame

# --- Materials --------------------------------------------------------------------------------------------------------
for name,tone,shade in (
        ('Vit','f7f4ea','dfd9ca'), ('Puts vit','f1ecdf','d6cdba'), ('Puts gul','ecca82','cfa65c'), ('Puts ljusgul','f3e2b8','d9c08c'), ('Puts rosa','e6bfa9','c89a83'),
        ('Kalk','f4eee0','ddd3bf'), ('Grus','e0cfae','c5ad85'), ('Trä','94714c','694c33'), ('Brygga','b9a78c','8d7c64'), ('Asfalt','8b8a88','757371'), ('Sten','cfc8ba','a69e90'),
        ('Jord','57452f','3f3224'), ('Ljussten','ede6d6','d2c9b5'), ('Skorsten','cfc3ae','a69a86'), ('Fjällsten','8f897f','68635c'), ('Buxbom','4c6f38','32502a'),
        ('Slänt','53653a','33441f'), ('Bark','6f5a46','4a3b2e'), ('Timmer','4a2f25','33211b'), ('Falurött','9c3a2c','74281f'), ('Betong','cfcac0','aea89d'), ('Segeltak','e6e6e0','cfd2cf')):
    surface(name,tone,.82,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,shade,rad in (('Kajmur','a59d90','797266',.17), ('Gråsten','a39b8d','756e62',.2), ('Tegel','a9503c','7f3a2e',.105), ('Tegel mörk','8a4335','62302a',.105), ('Tegel gul','d3a766','aa8048',.105), ('Tegel ljus','bd6a4b','94503a',.105)):
    city_bond(surface(name,tone,.82,texture=(shade,(1.4,1.6,1.9),.012)),course=rad)
city_paving(surface('Terrasten','d4cab8',.8,texture=('b8ad99',(2.2,2.4,2.8),.01)),.62,.42,.04)
for name,tone,shade in (('Panna','b4553a','843d29'), ('Panna mörk','8a4a39','5f3027'), ('Panna ljus','c9704c','99503a')):
    city_pantiles(name,tone,shade,rib=.13,course=.1)
for name,tone,rough,metal in (
        ('Järn','2f3639',.45,.35), ('Stål','8f9a9e',.42,.35), ('Svartplåt','44474e',.45,.3), ('Koppar','74ad9b',.5,.2), ('Kopparfals','5d9483',.5,.2), ('Guld','f0bd55',.3,.7), ('Mörk','2c2a2b',.9,0.),
        ('Lack vit','fbfaf5',.32,.03), ('Lack blå','2c5a90',.38,.05), ('Lack röd','c23a2c',.38,.05), ('Lack grön','2f6f5a',.4,.05), ('Lack gul','eebb3a',.4,.05), ('Lack turkos','2f9fa8',.4,.05),
        ('Lack orange','e2762c',.4,.05), ('Lack rosa','ec8fae',.4,.05), ('Mahogny','8b4b2b',.32,.05), ('Teak','c39a68',.7,0.), ('Duk vit','fbf6ea',.7,0.), ('Duk röd','cc4a3c',.7,0.), ('Duk gul','efc04c',.7,0.), ('Duk blå','3d6d9e',.7,0.),
        ('Flagg blå','1f63a8',.7,0.), ('Flagg gul','fecb1f',.7,0.), ('Hud','d9a27c',.7,0.), ('Gummi','26282b',.8,0.), ('Hund','8a6a4c',.8,0.), ('Glass rosa','f3a9b8',.6,0.), ('Rån','d9a25c',.7,0.)):
    surface(name,tone,rough,metal)


def tegelmur(name, tone, shade, gammal, skift=.092, sten=.29):
    """Old brick laid in courses, with darker bands, patches of later repairs and streaks below the battlements."""
    g = bd._Graph(surface(name,tone,.88,texture=(shade,(1.5,1.7,1.2),.016)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    at = g.node('CombineXYZ',g.math('ADD',q[0],q[1]),q[2]).outputs[0]
    tegel = g.node('TexBrick',at,color('ffffff'),color('bda59c'),color('cdb6aa'),1.,.0085,.35,-.12,sten,skift)
    lapp = g.node('MapRange',g.node('TexNoise',at,None,.62,3.4,.6).outputs[0],.47,.63,0.,.62).outputs[0]
    ton = g.blend(lapp,g.bs.inputs['Base Color'].links[0].from_socket,color(gammal))
    rand_ = g.node('MapRange',g.node('TexNoise',g.node('VectorMath',at,(.16,1.5,1.),operation='MULTIPLY').outputs[0],None,1.,2.2,.5).outputs[0],.5,.7,0.,.4).outputs[0]
    ton = g.blend(rand_,ton,color(shade))
    strimma = g.node('MapRange',g.node('TexNoise',g.node('VectorMath',at,(2.6,.3,1.),operation='MULTIPLY').outputs[0],None,1.,2.6,.55).outputs[0],.55,.8,0.,.22).outputs[0]
    ton = g.blend(strimma,ton,color('d8b49c'))
    g.set(g.bs.inputs['Base Color'],g.blend(.72,ton,tegel.outputs[0],'MULTIPLY'))
    bump = g.node('Bump')
    bump.invert = True
    bump.inputs['Distance'].default_value, bump.inputs['Strength'].default_value = .014,.5
    g.nt.links.new(tegel.outputs[1],bump.inputs['Height'])
    g.nt.links.new(g.bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


def strålkastare(name, höjd, styrka, ton='ffb873'):
    """Floodlight at night, brightest at the foot of a wall. Roofs and floors stay dark."""
    g = bd._Graph(material(name))
    base = g.bs.inputs['Base Color'].links[0].from_socket
    upp_ = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
    plan = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
    ljus = g.math('MULTIPLY',g.node('MapRange',upp_,0.,höjd,1.7,.32).outputs[0],g.math('SUBTRACT',1.,g.math('MULTIPLY',plan,1.6),clamp=True))
    g.set(g.bs.inputs['Emission Color'],g.blend(.4,g.blend(1.,base,color(ton),'MULTIPLY'),color('9c7656')))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',ljus,g.daily(dict(day=0.,evening=.03,dusk=.42*styrka,night=.55*styrka,dawn=.05))))


tegelmur('Kärntegel','86453a','5c2e28','9f5e4b')
tegelmur('Kärntegel ljus','a5614c','80443a','b67d66')
for name in ('Kärntegel','Kärntegel ljus'):
    strålkastare(name,10.,1.15,'ffc890')


def glöd(name, tone, glas=None, **styrka):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,tone,.6 if glas is None else .22,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',styrka[m],f)


glöd('Fönster','ffb765','5b6a70',day=.03,evening=.3,dusk=.75,night=.85,dawn=.26)
glöd('Kaféglas','ffbd72','6d7c80',day=.04,evening=.38,dusk=.9,night=1.05,dawn=.3)
glöd('Blyglas','ffc079','34424c',day=.0,evening=.16,dusk=.62,night=.8,dawn=.12)
glöd('Växtglas','ffe2a8','a9c6bd',day=.02,evening=.1,dusk=.4,night=.55,dawn=.1)
glöd('Lykta','ffe0a6','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
RUTOR = ('cool','smoke','Fönster','cool','smoke','cool','Fönster','smoke','cool','Fönster')
KLÄDER = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
HÅR = ('49342a','322a23','c9a279','dcc08a')
flaggor, lampor = [], []


# --- Geometry ---------------------------------------------------------------------------------------------------------
class Bit(city_parts):
    """Local axes inside a shared batch: u to the right along the front, v away from it, w up."""
    def __init__(self, i, x=0., d=0., z=0., vrid=0., k=1.):
        super().__init__()
        self.i, self.at, self.k = i, (x,d,z), k
        self.vrid = vrid+(i.vrid if isinstance(i,Bit) else 0.)
        self.c, self.s = cos(vrid)*k, sin(vrid)*k

    def plats(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.i.plats(*p) if isinstance(self.i,Bit) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.i.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def mjuk(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Linje:
    """A smooth line through (x, d) points."""
    def __init__(self, points, steg=.5):
        way = np.array(bd._walk(points,steg))
        self.p, self.t = way[:,:2], way[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.lång = float(self.s[-1])

    def vid(self, s, o=0.):
        """The point o metres to the left after s metres, and the course there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def nära(self, x, d):
        """How far along the line it passes closest to a point."""
        return float(self.s[np.hypot(self.p[:,0]-x,self.p[:,1]-d).argmin()])

    def från(self, x, d):
        """The distance of a point from the line."""
        return float(np.hypot(self.p[:,0]-x,self.p[:,1]-d).min())

    def väg(self, s0=0., s1=None, steg=.6):
        s1 = self.lång if s1 is None else s1
        return [self.vid(s) for s in np.linspace(s0,s1,max(2,round(abs(s1-s0)/steg)))]


def inne(ring, x, d):
    """True inside a polygon. Works on arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    ut = np.zeros(np.broadcast(x,d).shape,bool)
    for (a,b),(p,q) in zip(ring,ring[1:]+ring[:1]):
        if b != q:
            ut ^= ((b > d) != (q > d))&(x < (p-a)*(d-b)/(q-b)+a)
    return ut


def band(p, väg, o0, o1, m, z, kant=0.):
    """A strip between two offsets to the left of a line, at height z or z(x, d). kant is the depth of its edges."""
    hög = z if callable(z) else lambda x,d: z
    for (x,d,a),(X,Y,A) in zip(väg,väg[1:]):
        inn, ut = ([(q,r,float(hög(q,r))) for q,r in ((x-sin(a)*o,d+cos(a)*o),(X-sin(A)*o,Y+cos(A)*o))] for o in (o0,o1))
        p.face([inn[0],inn[1],ut[1],ut[0]],m)
        for (e,f),k in (((inn[0],inn[1]),1),((ut[0],ut[1]),-1)) if kant else ():
            p.face([(*e[:2],e[2]-kant),(*f[:2],f[2]-kant),f,e][::k],m)


def balk(p, points, b, h, m, ändar=True):
    """A bar of b x h along points (x, d, z), mitred at its bends and open below."""
    n, rad = len(points), []
    for i,(x,d,z) in enumerate(points):
        (a,c,_), (e,f,_) = points[max(0,i-1)], points[min(n-1,i+1)]
        l = hypot(e-a,f-c) or 1.
        u, v = -(f-c)/l*b/2, (e-a)/l*b/2
        rad.append([(x-u,d-v,z),(x+u,d+v,z),(x+u,d+v,z+h),(x-u,d-v,z+h)])
    for r,s in zip(rad,rad[1:]):
        for j in (1,2,3):
            p.face([r[j],r[(j+1)%4],s[(j+1)%4],s[j]],m)
    if ändar:
        p.face([rad[0][j] for j in (0,3,2,1)],m)
        p.face(rad[-1],m)


def yta(f, u0, u1, z0, z1, y, m):
    """An upright panel that faces the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def rätt(f, points, m, mot):
    """A face that looks towards mot."""
    n = sum(((np.cross(np.subtract(points[i],points[0]),np.subtract(points[i+1],points[0]))) for i in range(1,len(points)-1)),np.zeros(3))
    f.face(points if np.dot(n,mot) > 0 else points[::-1],m)


def sidor(q, w, l):
    """The four walls of a body of w x l: a frame for each, its length, its distance from the middle and its number."""
    for k in range(4):
        yield Bit(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


rekt = lambda a, b, z, u=0., v=0.: [(u-a,v-b,z),(u+a,v-b,z),(u+a,v+b,z),(u-a,v+b,z)]


def ruta(f, u, y, z, w, h, karm='Vit', fin=1, glas=None):
    """A window in the wall v = y. fin = 2 adds a sill and sash bars."""
    yta(f,u-w/2-.03,u+w/2+.03,z-.03,z+h+.03,y-.012,karm)
    yta(f,u-w/2,u+w/2,z,z+h,y-.021,glas or dice.choice(RUTOR))
    if fin > 1:
        f.block(u,y-.035,z-.045,w+.12,.06,.03,karm)
        yta(f,u+.03*w-.011,u+.03*w+.011,z,z+h,y-.029,karm)
        yta(f,u-w/2,u+w/2,z+.6*h,z+.6*h+.02,y-.028,karm)


def valvruta(f, u, y, z, w, h, karm='Ljussten', glas=None, stick=.3):
    """A window under a flat arch of stone, with a sill and sash bars."""
    arch(f,u,y-.014,z-.04,w+.09,h+.08,stick*w+.02,karm,6)
    arch(f,u,y-.022,z,w,h,stick*w,glas or dice.choice(RUTOR),6)
    f.block(u,y-.04,z-.05,w+.16,.08,.045,karm)
    yta(f,u+.03*w-.012,u+.03*w+.012,z,z+h-.02,y-.031,'Vit')
    yta(f,u-w/2,u+w/2,z+.56*h,z+.56*h+.022,y-.03,'Vit')


def sadel(q, w, l, h, resning, tak, vägg=None, ut=.07, vrid=0., u=0., v=0., vind='Vit', fram=None):
    """A saddle roof over a body of w x l. The ridge runs along l. fram is how far it goes past the front, if that differs."""
    r = Bit(q,u,v,h,vrid)
    a, b, k = w/2, l/2, 2*resning/w
    y0, y1 = -b-(ut if fram is None else fram), b+ut
    for t in (-1,1):
        f = [(t*(a+ut),y0,-k*ut),(t*(a+ut),y1,-k*ut),(0,y1,resning),(0,y0,resning)]
        r.face(f if t > 0 else f[::-1],tak)
        f = [(x,y,z-.05) for x,y,z in f]
        r.face(f[::-1] if t > 0 else f,vind)
        if vägg:
            r.face([(t*a,t*b,0),(-t*a,t*b,0),(0,t*b,resning)],vägg)
        for e,y in ((-1,y0),(1,y1)):                # barge boards
            f = [(t*(a+ut),y,-k*ut-.07),(0,y,resning-.07),(0,y,resning+.012),(t*(a+ut),y,-k*ut+.012)]
            r.face(f[::-1] if t*e < 0 else f,vind)


def valm(q, w, l, h, resning, tak, ut=.1, u=0., v=0., brant=1.):
    """A hipped roof over a body of w x l. brant below 1 makes its ends steeper."""
    a, b = w/2, l/2
    e, f = (max(.03,a-brant*b),.03) if w > l else (.03,max(.03,b-brant*a))
    rings(q,[rekt(a+ut,b+ut,h-.05,u,v),rekt(a+ut,b+ut,h,u,v),rekt(e,f,h+resning,u,v)],tak)


def slang(q, points, r, m, n=6):
    for a,b in zip(points,points[1:]):
        q.tube(a,b,r,m,n=n)


# --- Small things -----------------------------------------------------------------------------------------------------
def sitter(q, u, v, z, m, h=.44):
    """Someone who sits, from the hips up."""
    q.vertical(u,v,z,z+.38*h,.12*h,m,.14*h,n=6)
    q.vertical(u,v,z+.38*h,z+.6*h,.075*h,'Hud',.09*h,n=6)
    q.vertical(u,v,z+.55*h,z+.68*h,.105*h,dice.choice(HÅR),.06*h,n=6)


def står(q, u, v, z, m, h=.44, steg=.045):
    for s in (-1,1):
        q.tube((u+s*steg*h,v+s*.05*h,z),(u,v+s*.045*h,z+.46*h),.055*h,dice.choice(('293445','443b3a','4a595f')),n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,m,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'Hud',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,dice.choice(HÅR),.06*h,n=6)


def springer(q, u, v, z, m, a, h=.32):
    """A child that runs, one leg ahead and the arms out."""
    f = Bit(q,u,v,z,a)
    for s in (-1,1):
        f.tube((s*.22*h,s*.05*h,.02),(0,s*.045*h,.46*h),.055*h,'39506a',n=4)
        f.tube((.02*h,s*.13*h,.74*h),(-s*.2*h,s*.24*h,.62*h),.036*h,'Hud',n=4)
    f.tube((0,0,.42*h),(.06*h,0,.8*h),.12*h,m,.13*h,6)
    f.vertical(.08*h,0,.78*h,.97*h,.075*h,'Hud',.095*h,n=6)
    f.vertical(.07*h,0,.93*h,1.03*h,.11*h,dice.choice(HÅR),.06*h,n=6)


def parasoll(p, x, d, z, m, r=.62, h=1.02):
    p.tube((x,d,z),(x,d,z+h),.017,'Vit',n=4)
    kant = [(x+r*cos(tau*i/8),d+r*sin(tau*i/8),z+h-.15) for i in range(8)]
    for i in range(8):
        t = m if i%2 else 'Duk vit'
        p.face([kant[i],kant[(i+1)%8],(x,d,z+h+.06)],t)
        p.face([kant[(i+1)%8],kant[i],(x,d,z+h+.045)],t)


def bord(p, x, d, z, vrid, gäster=2):
    q = Bit(p,x,d,z,vrid,1.15)
    q.vertical(0,0,0.,.2,.016,'Järn',n=5)
    q.vertical(0,0,.2,.22,.18,'Vit',n=9)
    for i in range(4 if gäster > 2 else 2):
        a = tau*i/(4 if gäster > 2 else 2)
        q.block(.28*cos(a),.28*sin(a),.08,.11,.11,.16,'Trä')
        if i < gäster:
            sitter(q,.27*cos(a),.27*sin(a),.16,dice.choice(KLÄDER),.4)


def bänk(p, x, d, z, vrid, gäster=0):
    q = Bit(p,x,d,z,vrid,1.2)
    for u in (-.26,.26):
        q.block(u,0,.07,.045,.19,.18,'Järn')
    q.block(0,0,.17,.72,.2,.03,'Trä')
    q.block(0,.11,.29,.72,.03,.14,'Trä')
    for i in range(gäster):
        sitter(q,-.16+.3*i,-.01,.18,dice.choice(KLÄDER),.4)


def stolpe(p, x, d, z, h=1.5, watt=0.):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.06,z+.18,.055,'Järn',.032,n=6)
    p.vertical(x,d,z+.18,z+h,.024,'Järn',n=5)
    lathe(p,x,d,[(z+h,.05),(z+h+.18,.09)],'Lykta',6,pi/6)
    lathe(p,x,d,[(z+h+.18,.11),(z+h+.27,.014)],'Järn',6,pi/6)
    if watt:
        lampor.append(((x,d,z+h-.08),watt))


def cykel(p, x, d, z, a, m, förare=None, k=1.35):
    """A bicycle, with someone on it or on its stand."""
    q = Bit(p,x,d,z,a,k)
    for u in (-.17,.17):
        slang(q,[(u+.115*cos(tau*i/9),0,.125+.115*sin(tau*i/9)) for i in range(10)],.012,'Gummi',3)
    for f,t in (((-.17,.125),(-.05,.27)),((-.05,.12),(-.05,.3)),((-.05,.12),(.12,.29)),((.17,.125),(.11,.33)),((-.05,.27),(.12,.29)),((-.17,.125),(-.05,.12))):
        q.tube((f[0],0,f[1]),(t[0],0,t[1]),.011,m,n=4)
    q.tube((.1,-.075,.34),(.1,.075,.34),.011,'Järn',n=4)
    q.block(-.06,0,.31,.1,.05,.025,'Mörk')
    if förare:
        q.tube((-.06,0,.32),(.0,0,.5),.052,förare,.06,6)
        q.vertical(.02,0,.5,.6,.032,'Hud',.036,n=6)
        q.vertical(.018,0,.575,.625,.042,dice.choice(HÅR),.026,n=6)
        for s in (-1,1):
            q.tube((-.05,s*.03,.32),(.03,s*.035,.22),.026,'39506a',n=4)
            q.tube((.03,s*.035,.22),(-.04+s*.03,s*.035,.09),.02,'39506a',n=4)
            q.tube((.0,s*.05,.48),(.1,s*.065,.35),.016,förare,n=4)


def barnvagn(p, x, d, z, a, m, förälder):
    """A pram and the one who pushes it."""
    q = Bit(p,x,d,z,a,1.12)
    for u in (-.1,.1):
        for s in (-1,1):
            q.tube((u,s*.075,.055),(u,s*.09,.055),.055,'Gummi',n=8)
    rings(q,[rekt(.11,.065,.13),rekt(.155,.085,.25)],m)
    rings(q,[[(.155,-.086,.25),(.155,.086,.25),(.02,.086,.25),(.02,-.086,.25)],[(.12,-.07,.37),(.12,.07,.37),(.03,.07,.4),(.03,-.07,.4)]],m)
    q.tube((-.14,0,.22),(-.26,0,.3),.012,'Järn',n=4)
    står(q,-.36,0,0.,förälder,.4)
    q.tube((-.34,.03,.27),(-.25,.02,.3),.016,förälder,n=4)


def filt(p, x, d, z, a, m, n=2):
    """A picnic on a blanket."""
    q = Bit(p,x,d,z,a,1.15)
    q.block(0,0,.012,.9,.62,.02,m)
    for i in range(-2,3):
        q.face([(i*.18-.03,-.31,.026),(i*.18+.03,-.31,.026),(i*.18+.03,.31,.026),(i*.18-.03,.31,.026)],'Duk vit')
    for i in range(n):
        sitter(q,(-.26,.24,.0)[i],(.08,-.05,.2)[i],.01,dice.choice(KLÄDER),.4)
        q.tube(((-.26,.24,.0)[i],(.0,-.1,.12)[i],.05),((-.1,.4,.18)[i],(-.2,-.24,.0)[i],.03),.03,'39506a',n=4)
    q.block(.02,-.14,.07,.17,.12,.1,'Teak')


def hund(p, x, d, z, a, m='Hund'):
    q = Bit(p,x,d,z,a,1.15)
    q.tube((-.1,0,.13),(.1,0,.14),.045,m,.05,6)
    q.tube((.1,0,.17),(.19,0,.2),.036,m,.02,6)
    q.tube((-.1,0,.15),(-.17,0,.24),.012,m,.006,4)
    for u in (-.08,.08):
        for s in (-1,1):
            q.vertical(u,s*.026,0,.12,.013,m,n=4)

# --- Lie of the land --------------------------------------------------------------------------------------------------
_d = np.linspace(-120.,150.,2701)
_r = np.array([lens.reach(float(d)) for d in _d])
VATTEN, STRAND = NERE-.55, 46.                      # the water in the harbour, and the depth from which the sound recedes to the far shore
hav = lens.recede(STRAND,VATTEN,114.,KUST)
_z = np.array([hav(float(d)) for d in _d])
Z = lambda d: np.interp(d,_d,_z)
KANT = lambda x: 8.2+.9*np.sin(.13*np.asarray(x,float)+.6)-.0062*np.asarray(x,float)**2          # the edge of the upper town
KAJ = [(-90.,43.),(-34.,43.5),(-27.4,43.8),(-27.,56.),(-24.4,56.),(-23.9,44.6),(-17.6,44.6),(-17.1,55.),(-14.7,55.),(-14.2,45.2),(-7.,46.),(0.,46.6),(5.,46.),(5.6,39.4),(18.4,38.2),(19.4,46.2),(28.,45.6),(42.,42.),(90.,34.)]
LANDET = KAJ+[(90.,-20.),(-90.,-20.)]


def syns(x, d, mer=2.):
    """Within the widest view of all tabs."""
    return np.abs(x) < np.interp(d,_d,_r)+mer


def mark(x, d):
    """The upper town: a level park with soft hollows that ends in a steep, wooded slope."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    s = KANT(x)-d
    mjukt = mjuk((d+32.)/6.)*mjuk((s-1.6)/3.)*mjuk((np.hypot(x-TORN[0],d-TORN[1])-5.6)/3.)
    z = .1*np.sin(.31*x+.2*d)*np.cos(.19*d-.13*x+.5)*mjukt-5.5*mjuk((-s-.2)/6.)
    return float(z) if z.ndim == 0 else z


def nät(name, us, vs, höjd, behåll, m):
    """A height field over a grid, only the cells that behåll allows. Returns the object and its points."""
    X, Y = np.meshgrid(us,vs,indexing='ij')
    mid = lambda a: (a[:-1,:-1]+a[1:,:-1]+a[1:,1:]+a[:-1,1:])/4
    i, j = np.nonzero(behåll(mid(X),mid(Y)))
    n = X.shape[1]
    used, back = np.unique(np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1),return_inverse=True)
    x, d = X.ravel()[used], Y.ravel()[used]
    z = np.broadcast_to(höjd(x,d),x.shape)
    ob = mesh(name,[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],back.reshape(-1,4).tolist(),m,True)
    return ob, x, d, z


def märk(ob, **values):
    for label,w in values.items():
        w = np.ascontiguousarray(np.broadcast_to(np.asarray(w,np.float32),len(ob.data.vertices)))
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',w)


def gräs(name):
    """A lawn in several greens, bare where many people walk."""
    g = bd._Graph(surface(name,'86a24e',.88))
    ramp = lambda noise, low, high, a=0., b=1.: g.node('MapRange',noise,low,high,a,b).outputs[0]
    grönt = g.blend(ramp(g.noise(.55,4.),.34,.68),color('5d8737'),color('8db04e'))
    grönt = g.blend(ramp(g.noise(.21,3.),.45,.7,0.,.5),grönt,color('a4bd58'))
    grönt = g.blend(ramp(g.noise(7.5,3.),.5,.75,0.,.3),grönt,color('4b6b33'))
    jord = g.blend(ramp(g.noise(2.6,4.),.35,.68),color('b79f74'),color('d3c092'))
    bar = g.node('Attribute',attribute_name='Bar').outputs['Fac']
    edge = ramp(g.math('MULTIPLY_ADD',g.noise(3.2,5.),.7,g.math('SUBTRACT',bar,.35)),.42,.58)
    g.set(g.bs.inputs['Base Color'],g.blend(edge,grönt,jord))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .2,.02
    g.nt.links.new(g.noise(11.,3.),bump.inputs['Height'])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


# The street, the paths of the park and the lane between the gardens.
GATA = Linje([(-60.,-31.),(-44.,-33.),(-24.,-35.6),(-10.,-37.4),(0.,-37.8),(10.,-36.9),(24.,-34.2),(44.,-30.),(60.,-27.)],.5)
STIG = Linje([(.6,-33.4),(.2,-31.4),(-1.2,-27.6),(-2.7,-23.5),(-2.2,-19.),(.5,-15.6),(2.5,-12.),(1.9,-7.6),(.4,-4.6)],.4)
VÄNSTER = Linje([(-2.75,-22.4),(-6.6,-19.6),(-11.4,-15.2),(-17.,-12.),(-26.,-10.6),(-46.,-10.4)],.4)
HÖGER = Linje([(2.45,-11.4),(6.6,-12.4),(11.2,-10.8),(15.6,-7.),(20.5,-4.2),(28.,-3.),(46.,-4.4)],.4)
KRÖNET = Linje([(x,float(KANT(x))-1.75) for x in np.arange(-34.,34.1,2.)],.5)              # the walk along the edge
SKRÅ = Linje([(-5.2,-3.2),(-9.4,.6),(-14.,3.4),(-19.,3.6)],.4)                             # from the keep to the walk
GRÄND = Linje([(2.6,-68.),(2.2,-62.),(1.5,-55.),(.6,-49.),(.1,-44.),(.3,-39.8)],.4)
VÄGAR = ((STIG,.78),(VÄNSTER,.62),(HÖGER,.62),(KRÖNET,.62),(SKRÅ,.5),(GRÄND,.68))
FORUM = [(-4.3,-34.6),(3.9,-34.6),(3.4,-31.9),(-3.7,-31.9)]                                # the paved court at the gate
GLASS = (2.35,-20.6,.22)                            # the ice cream stand


def slitage(x, d):
    """How worn the lawn is: beside the paths, round the stand and where children play."""
    w = np.zeros_like(x)
    for linje,b in VÄGAR:
        s = np.hypot(x[:,None]-linje.p[None,::2,0],d[:,None]-linje.p[None,::2,1]).min(1)-b
        w = np.maximum(w,.62*np.exp(-np.maximum(s,0.)/.42))
    w = np.maximum(w,.8*np.exp(-np.maximum(np.hypot(x-GLASS[0],d-GLASS[1]+.6)-1.1,0.)/.5))
    return np.maximum(w,.5*np.exp(-np.maximum(np.hypot(x-TORN[0],d-TORN[1])-5.3,0.)/.5))


group('09  •  Mark')
gräs('Gräsmatta')
ob, x, d, z = nät('Continuous park',np.arange(-46.,46.5,.5),np.arange(-68.,10.,.5),mark,lambda x,d: (d < KANT(x)+.3)&syns(x,d,3.),'Gräsmatta')
märk(ob,Bar=slitage(x,d))
nät('Castle hill',np.arange(-46.,46.5,.6),np.arange(-8.,18.,.6),lambda x,d: mark(x,d)-.05,lambda x,d: (d > KANT(x)-1.4)&(d < KANT(x)+7.)&syns(x,d,3.),'Slänt')
mesh('Open forum',[xyz(x,d,NERE-.05) for x,d in ([(-46.,1.),(-30.,8.),(-20.,11.),(0.,14.),(20.,11.5),(30.,8.),(46.,1.)]+KAJ[::-1])],[tuple(range(7+len(KAJ)))],'Terrasten')
PÅ = lambda x, d, h=0.: float(mark(x,d))+h


def synlig(linje, steg=.55, mer=3.):
    """The part of a line that some tab can see."""
    s = [t for t in np.arange(0.,linje.lång,.5) if syns(*linje.vid(t)[:2],mer)]
    return linje.väg(max(0.,s[0]-.5),min(linje.lång,s[-1]+.5),steg)


p = city_parts()
for linje,b,h in ((KRÖNET,.62,.02),(SKRÅ,.5,.024),(VÄNSTER,.62,.028),(HÖGER,.62,.028),(STIG,.78,.036)):
    band(p,synlig(linje),-b,b,'Grus',lambda x,d: PÅ(x,d,h),.1)
lathe(p,*TORN,[(-.1,5.3),(.042,5.3),(.042,0.)],'Grus',48,caps=False)
band(p,GRÄND.väg(steg=.6),-.68,.68,'Grus',.03,.1)
p.draw('Gravel',0,0,0)
p = city_parts()                                    # stone edges along the main path, open where the others branch off
for o,s in ((.78,STIG.nära(-2.75,-22.4)),(-.84,STIG.nära(2.45,-11.4))):
    for s0,s1 in ((1.5,s-.78),(s+.78,STIG.lång)):
        band(p,STIG.väg(s0,s1,.5),o,o+.06,'Sten',lambda x,d: PÅ(x,d,.05),.12)
p.draw('Worn stone',0,0,0)

# --- Kärnan -----------------------------------------------------------------------------------------------------------
group('10  •  Kärnan')
B, GÅNG, KRÖN = 2.29,9.45,10.66                     # half its width, the walk behind the parapet and the top of the merlons


def spets(u, z, w, h, n=5):
    """The outline of a pointed arch of width w and height h."""
    s = z+h-.866*w
    hö = [(u-w/2+w*cos(pi/3*i/n),s+w*sin(pi/3*i/n)) for i in range(n+1)]
    return [(u-w/2,z),(u+w/2,z)]+hö+[(2*u-a,b) for a,b in hö[-2::-1]]


def glugg(f, u, y, z, w, h):
    """A narrow opening: jambs of lighter brick, a sloping sill and the dark behind it."""
    yta(f,u-w/2,u+w/2,z,z+h,y-.006,'Mörk')
    for s in (-1,1):
        f.block(u+s*(w/2+.045),y-.012,z+h/2,.09,.05,h+.02,'Kärntegel ljus')
    f.block(u,y-.014,z+h+.05,w+.2,.056,.09,'Kärntegel ljus')
    f.block(u,y-.03,z-.03,w+.16,.09,.05,'Sten')


def spetsfönster(f, u, y, z, w, h):
    """The larger window: a pointed arch with a mullion and two lights."""
    f.face([(a,y-.016,b) for a,b in spets(u,z-.05,w+.3,h+.21)],'Kärntegel ljus')
    f.face([(a,y-.026,b) for a,b in spets(u,z,w+.1,h+.08)],'Ljussten')
    f.face([(a,y-.034,b) for a,b in spets(u,z,w,h)],'Blyglas')
    for t in (.17,.35,.54,.71):                     # glazing bars
        yta(f,u-w/2+.01,u+w/2-.01,z+t*h,z+t*h+.018,y-.04,'Järn')
    f.block(u+.012,y-.045,z+.36*h,.05,.04,.72*h,'Ljussten')
    for s in (-1,1):
        archivolt(f,u+.012+s*(w/4),y-.06,z+.66*h,w/4-.035,w/4+.02,.035,.03,'Ljussten',6)
    f.block(u,y-.05,z-.03,w+.34,.13,.06,'Ljussten')


def trappa(q, u0, u1, v, z0, z1, b):
    """A steel stair with open treads between two stringers, from (u0, z0) up to (u1, z1)."""
    n = round((z1-z0)/.12)
    for i in range(n):
        q.block(u0+(u1-u0)*(i+.5)/n,v,z0+(z1-z0)*(i+1)/n-.02,abs(u1-u0)/n+.035,b,.028,'Stål')
    for s in (-1,1):
        w = v+s*(b/2+.02)
        for h,r in ((-.05,.045),(.4,.02),(.22,.012)):
            q.tube((u0,w,z0+h),(u1,w,z1+h),r,'Järn',n=4)
        for i in range(0,n+1,3):
            u, z = u0+(u1-u0)*i/n, z0+(z1-z0)*i/n
            q.tube((u,w,z-.05),(u,w,z+.4),.015,'Järn',n=4)


ÖPPNINGAR = (                                       # u, z, width and height of the openings in each side, wide ones have a pointed arch
    ((1.35,1.15,.12,.5),(-1.5,3.45,.13,.64),(1.42,3.3,.13,.64),(.18,4.72,.78,1.52),(-1.4,5.7,.14,.7),(1.5,6.25,.14,.7),(-.3,7.35,.14,.66),(1.12,8.05,.13,.55)),
    ((-1.2,2.3,.13,.6),(.9,3.7,.13,.6),(-.2,4.9,.6,1.25),(1.3,6.4,.13,.6),(-.9,7.6,.13,.6)),
    ((-1.3,2.4,.13,.6),(1.1,3.6,.13,.6),(0.,4.8,.72,1.4),(-1.2,6.8,.13,.6),(1.2,7.7,.13,.6)),
    ((1.1,1.5,.12,.5),(-.95,3.1,.13,.62),(.15,4.85,.6,1.25),(1.35,5.2,.13,.62),(-1.2,6.5,.13,.62),(.95,7.35,.13,.6),(-.35,8.1,.12,.52)))


def kärnan():
    """The keep: a square tower of old brick on a rubble foot, a walk behind battlements and the head of its stair."""
    p = city_parts()
    rings(p,[rekt(B+.34,B+.34,-.4),rekt(B+.24,B+.24,.3),rekt(B+.04,B+.04,.52)],'Gråsten',False)
    rings(p,[rekt(B+.035,B+.035,.5),rekt(B,B,GÅNG-.32)],'Kärntegel',False)
    rings(p,[rekt(B+o,B+o,GÅNG+h) for o,h in ((0.,-.32),(.055,-.3),(.055,-.2),(.02,-.18))],'Kärntegel ljus',False)
    rings(p,[rekt(B+.02,B+.02,GÅNG-.18),rekt(B+.02,B+.02,GÅNG+.5),rekt(B-.36,B-.36,GÅNG+.5),rekt(B-.36,B-.36,GÅNG)],'Kärntegel',False)
    p.face(rekt(B-.36,B-.36,GÅNG),'Terrasten')
    for f,span,ut,sida in sidor(p,2*B,2*B):
        for u,z,w,h in ÖPPNINGAR[sida]:
            y = -(B+.035*(1-(z+h/2-.5)/(GÅNG-.82)))         # the wall leans in a little
            (glugg if w < .3 else spetsfönster)(f,u,y-.004,z,w,h)
        for i in range(4):                          # putlog holes
            for j in range(6):
                u, z = (i-1.5)*1.18+.12*(j%2), .95+1.45*j
                if all(abs(u-a) > w/2+.2 or not b-.2 < z < b+h+.2 for a,b,w,h in ÖPPNINGAR[sida]) and not (sida == 0 and abs(u+.62) < .6 and 1.6 < z < 3.3):
                    yta(f,u-.03,u+.03,z,z+.06,-B-.038+.0036*z,'Mörk')
        for u in (-.95,0.,.95):
            f.block(u,-B+.16,(GÅNG+.5+KRÖN)/2,.5,.36,KRÖN-GÅNG-.5,'Kärntegel')
            rings(f,[rekt(.28,.21,KRÖN,u,-B+.16),rekt(.28,.21,KRÖN+.045,u,-B+.16),rekt(.24,.03,KRÖN+.12,u,-B+.16)],'Sten')
            yta(f,u-.032,u+.032,GÅNG+.66,KRÖN-.2,-B-.026,'Mörk')
        u = -B+.31                                  # the corners
        f.block(u,-B+.31,(GÅNG+.5+KRÖN)/2,.66,.66,KRÖN-GÅNG-.5,'Kärntegel')
        rings(f,[rekt(.36,.36,KRÖN,u,u),rekt(.36,.36,KRÖN+.045,u,u),rekt(.1,.1,KRÖN+.15,u,u)],'Sten')
        yta(f,u-.032,u+.032,GÅNG+.66,KRÖN-.2,-B-.026,'Mörk')
    q = Bit(p,-B+1.02,B-1.02,GÅNG)                  # the head of the stair with the flagpole
    rings(q,[rekt(.62,.62,0.),rekt(.62,.62,1.6)],'Kärntegel',False)
    rings(q,[rekt(.62+o,.62+o,h) for o,h in ((0.,1.58),(.05,1.6),(.05,1.68),(.02,1.7),(.02,1.84),(-.12,1.84),(-.12,1.7))],'Kärntegel ljus',False)
    q.face(rekt(.52,.52,1.72),'Terrasten')
    for f,span,ut,sida in sidor(q,1.28,1.28):
        for u in (-.5,0.,.5):
            if u < .4:
                f.block(u,-.5,1.98,.26,.26 if u < -.4 else .14,.28,'Kärntegel ljus')
                f.block(u,-.5,2.14,.3,.3 if u < -.4 else .18,.05,'Sten')
        if sida%2 == 0:
            arch(f,-.1,-.624,.0,.36,.92,.18,'Mörk',6)
            archivolt(f,-.1,-.64,.74,.18,.18,.07,.03,'Ljussten',6)
        glugg(f,.18 if sida%2 else .36,-.62,.72,.1,.4)
    lathe(q,0,0,[(1.7,.09),(1.86,.05),(2.86,.024),(2.89,.05),(2.95,.05),(2.98,.01)],'Vit',9)
    # The stair and the arched door above the ground.
    y, uz = -B-.03, 1.8
    f = Bit(p)
    arch(f,-.62,y-.01,uz,.56,1.12,.28,'Trä',8)
    for i in range(3):
        yta(f,-.62-.19+.19*i-.012,-.62-.19+.19*i+.012,uz,uz+.86,y-.022,'Mörk')
    archivolt(f,-.62,y-.05,uz+.84,.28,.28,.13,.07,'Ljussten',8)
    for s in (-1,1):
        f.block(-.62+s*.345,y-.015,uz+.42,.13,.07,.84,'Ljussten')
    v = y-.42
    f.block(-.62,v,uz-.03,1.16,.78,.05,'Stål')
    trappa(f,1.86,-.02,v-.02,.06,uz,.62)
    for a,b_ in (((-1.18,v-.37),(-.06,v-.37)),((-1.18,v-.37),(-1.18,v+.36))):
        for h,r in ((.44,.02),(.24,.012),(-.04,.04)):
            f.tube((*a,uz+h),(*b_,uz+h),r,'Järn',n=4)
        for t in (0.,.5,1.):
            u, w = a[0]+(b_[0]-a[0])*t, a[1]+(b_[1]-a[1])*t
            f.tube((u,w,uz),(u,w,uz+.44),.016,'Järn',n=4)
    for u in (-1.14,-.1):
        f.vertical(u,v-.34,0.,uz-.04,.035,'Järn',n=5)
    f.tube((-1.14,v-.34,.3),(-.1,v-.34,uz-.15),.016,'Järn',n=4)
    f.block(-1.02,y-.05,uz+1.04,.1,.12,.16,'Lykta')
    lampor.append(((*f_plats(-1.02,y-.3),uz+1.),9.))
    for u,v,m in ((-.4,-1.7,'c9503f'),(.52,-1.75,'e2ad55'),(1.5,-1.7,'3f6a8f'),(-1.75,-.45,'f1e6d2')):       # visitors at the battlements
        står(p,u,v,GÅNG,m,.52)
    står(f,-.3,y-.45,uz-.01,'5e7f63',.5)
    p.draw('Kärnan',*TORN,0.,VRID)
    flaggor.append((*f_plats(-B+1.02,B-1.02),GÅNG+2.83,1.))


def f_plats(u, v):
    """A point beside the keep, in its own axes."""
    return TORN[0]+u*cos(VRID)-v*sin(VRID), TORN[1]+u*sin(VRID)+v*cos(VRID)


kärnan()

# --- Trees and flowers ------------------------------------------------------------------------------------------------
grön, upp = Random(1658), xyz(0,0,1)-xyz(0,0,0)
löv = Batch([foliage('Löv '+h,h) for h in ('2f4d2a','4c7434','69983d','88af4b','a9c45a','c2d46e','3b6539','6e9040','8bad5e','42202a','673040','8a4350','a85d5e','e58fa9','f3bccb','fbe9e6','7a5aa6','9d7cc6','c4a9de','f7f3e6')])
rodo = Batch([foliage('Rododendron '+h,h) for h in ('1f3a24','2c5034','3d693c','5a8a4a','b83d77','e0629d','f291ba','fbd0e0','66439f','9067cb','b48fe0','d9c4f2','861f52','b82f6d','dc4a86','f07fa8','d6b6c5','f1d5e0','fbeff2','fffdf9')])
blom = Batch([foliage('Blom '+h,h) for h in ('3f6d3a','d23a2e','f4c430','fbf3e6','ee7fa2','7b4ba4','f07f33','b3273a','8f9fe0','5f8f45')])
kvistar = city_parts()
BOK, LIND, EK, SLY, BLODBOK, ÄPPLE, KASTANJ = (1,3,4,5,4), (1,2,3,4), (6,7,8,4), (1,2,3,8), (9,10,10,11,12), (2,14,15,15,13), (6,1,2,3)
ROSA, LILA, CERISE, VIT = 4, 8, 12, 16


def knippe(p, r, h, ton, n, blad=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+grön.uniform(-.4,.4), grön.uniform(-.85,1.)
        ut, sida = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        e = p+ut*r*sqrt(1-.8*u*u)+upp*h*u
        b = p.lerp(e,1.08-blad)
        m, t = b.lerp(e,.52)+upp*.1*h*blad, sida*r*blad*grön.uniform(.2,.33)
        löv.face([b,m-t,e,m+t],grön.choice(ton[1:] if u > .15 else ton[:2]))
        for _ in range(3):
            q = p.lerp(e,grön.uniform(.35,1.05))
            s = q+(ut*.3+sida*grön.choice((-.42,.42))+upp*grön.uniform(-.3,.24))*r*blad
            w = (s-q).cross(upp).normalized()*r*blad*grön.uniform(.1,.17)
            m = q.lerp(s,.6)+upp*.05*r*blad
            löv.face([q,m-w,s,m+w],grön.choice(ton[1:] if u > -.1 else ton[:2]))


def kärna(batch, x, d, z, r, h, ton, n=9):
    """The shaded inside of a crown, a dented ball that the leaves cover."""
    rows = [[xyz(x+r*w*k*cos(tau*i/n+t),d+r*w*k*sin(tau*i/n+t),z+h*t) for i in range(n) for k in (grön.uniform(.82,1.12),)] for t,w in ((-.92,.42),(-.5,.86),(.05,1.),(.55,.83),(.95,.36))]
    for a,b in zip(rows,rows[1:]):
        for i in range(n):
            batch.face([a[i],a[(i+1)%n],b[(i+1)%n],b[i]],ton)
    batch.face(rows[-1],ton)
    batch.face(rows[0][::-1],ton)


def klase(batch, p, h, r, m, ljus):
    """An upright spike of flowers, on a chestnut or a lilac."""
    a = grön.uniform(0.,tau)
    ring = [p+upp*.24*h+xyz(cos(a+i*tau/4),sin(a+i*tau/4),0)*r for i in range(4)]
    for i in range(4):
        batch.face([ring[i],ring[(i+1)%4],p+upp*h],ljus if i%2 else m)
        batch.face([ring[(i+1)%4],ring[i],p],m)


def lövträd(x, d, z, h, bred=1., ton=LIND, grenar=48, n=12, blad=.68, stam=.3, ljus=0):
    """A broad old tree. ljus is the number of white candles at the end of each branch of a chestnut."""
    span = TreeSpan(x,d,z,löv,kvistar)
    kvistar.tube((x,d,z-.12),(x,d,z+.44*h),.03*h,'Bark',.017*h,7)
    kärna(löv,x,d,z+h*(stam+.95)/2,.17*h*bred,.225*h*(1.2-stam)/.86,ton[0])
    for j in range(grenar):
        t, a = (j+.5)/grenar, 2.4*j+grön.uniform(-.2,.2)
        w = bred*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(stam+(.86-stam)*t)
        if j%3 == 0:
            kvistar.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*grön.uniform(.16,.2)*(18/grenar)**.36
        knippe(xyz(*c),k*bred,k,ton,n,blad)
        for i in range(ljus if j%3 else 0):
            b = a+2.4*i
            klase(löv,xyz(*c)+xyz(cos(b),sin(b),0)*k*bred*(.2+.24*i)+upp*k*(.98-.13*i),.3,.062,15,19)
    span.finish()


def buske(x, d, z, r, ton=SLY, klasar=0, färg=(16,17), n=11):
    """A shrub. klasar gives a lilac its flowers."""
    span = TreeSpan(x,d,z,löv,kvistar)
    kärna(löv,x,d,z+.5*r,.72*r,.62*r,ton[0])
    for j in range(n):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/n)
        c = xyz(x+w*cos(a),d+w*sin(a),z+r*(1.2-.9*(w/r)**2)*grön.uniform(.72,1.))
        knippe(c,.44*r,.4*r,ton,8,.86)
        for i in range(klasar):
            b = 2.4*i+a
            klase(löv,c+xyz(cos(b),sin(b),0)*.36*r+upp*(.16+.1*(i%3))*r,.26,.05,färg[0],färg[1])
    span.finish()


def rododendron(x, d, r, h, färg, *, z=None, n=0, klot=.066, voll=.78):
    """An old bush, dense down to the lawn: round trusses of flowers in drifts between dark leaves."""
    z = (PÅ(x,d) if z is None else z)-.05
    span = TreeSpan(x,d,z,rodo)
    p0, p1, p2 = (grön.uniform(0.,tau) for _ in range(3))
    form = lambda o: 1+.13*sin(3*atan2(o[1],o[0])+p0)*cos(2.2*o[2]+p1)+.07*sin(5*atan2(o[1],o[0])+p2)
    rows = []
    for v in (-.42,.05,.5,.86):
        f = sqrt(1-v*v)
        rows.append([(f*cos(tau*i/9+v),f*sin(tau*i/9+v),v) for i in range(9)])
    rows = [[xyz(x+.88*r*form(o)*o[0],d+.88*r*form(o)*o[1],z+.42*h+.52*h*o[2]*form(o)) for o in rad] for rad in rows]
    for a,b in zip(rows,rows[1:]):
        for i in range(9):
            rodo.face([a[i],a[(i+1)%9],b[(i+1)%9],b[i]],0)
    rodo.face(rows[-1],0)
    n = n or round(r*(.5*r+h)*5.4/(klot*klot*4.1))
    for j in range(n):
        v = 1-1.42*(j+.5)/n
        f, t = sqrt(max(0.,1-v*v)), 2.39996*j+p0
        o = (f*cos(t),f*sin(t),v)
        if o[1] > .28 and grön.random() < .8:
            continue                                # few flowers on the far side
        k = form(o)*grön.uniform(.95,1.05)
        q = xyz(x+r*k*o[0],d+r*k*o[1],z+.42*h+.6*h*k*o[2])
        if q.z < z+.04:
            continue
        ut = xyz(o[0],o[1],o[2]*.9+.12)
        sida = xyz(-o[1],o[0],0.) if f > .1 else xyz(1.,0.,0.)
        sida.normalize()
        ut.normalize()
        tvär = ut.cross(sida)
        driv = sin(3.1*o[0]+p1)*sin(2.7*o[2]+2.*o[1]+p2)
        if grön.random() < voll+.3*driv:
            l, w0 = klot*grön.uniform(.78,1.25), grön.uniform(0.,tau)
            ton = färg+min(3,max(0,int(1.1+1.7*v+grön.uniform(-.7,.9))))
            horn = [q+(sida*cos(w0+i*tau/4)+tvär*sin(w0+i*tau/4))*l for i in range(4)]
            for i in range(4):
                rodo.face([horn[i],horn[(i+1)%4],q+ut*1.05*l],max(färg,ton-(i == 0)))
        else:
            l = klot*grön.uniform(1.6,2.4)
            for i in range(2):
                w0 = 2.4*i+j
                längs = (sida*cos(w0)+tvär*sin(w0)+ut*.55).normalized()
                bred = ut.cross(längs).normalized()*.28*l
                rodo.face([q-längs*.2*l,q+längs*.45*l+bred,q+längs*l,q+längs*.45*l-bred],min(3,max(1,int(1.4+1.5*v+grön.uniform(-.6,.9)))))
    span.finish()


def rabatt(x, d, z, r, färger=(1,2,3), n=14, k=1.):
    """A small bed or tub of flowers."""
    for j in range(n):
        a, w = 2.4*j, r*sqrt((j+.5)/n)
        c = xyz(x+w*cos(a),d+w*sin(a),z+grön.uniform(.02,.1))
        for m,l,o in ((0,.075*k,-.05),(grön.choice(färger),.05*k,.035)):
            s, t = xyz(cos(a+o),sin(a+o),0)*l, xyz(-sin(a+o),cos(a+o),0)*l
            blom.face([c-s+upp*o,c-t+upp*o,c+s+upp*(o+.02),c+t+upp*(o+.02)],m)


def ängsblom(x, d, rx, rd, färger, n, z=None):
    """Daisies, buttercups or anemones scattered in the grass."""
    for _ in range(n):
        a, r = grön.uniform(0.,tau), sqrt(grön.random())
        u, v = x+rx*r*cos(a), d+rd*r*sin(a)
        c, k = xyz(u,v,(PÅ(u,v) if z is None else z)+grön.uniform(.03,.08)), grön.uniform(.026,.042)
        s, t = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k
        blom.face([c-s,c-t,c+s+upp*.02,c+t+upp*.02],grön.choice(färger))


def rosor(points, bred=.2, ton=(1,2,3), färg=13):
    """Climbing roses along a line of (x, d, z)."""
    span = TreeSpan(points[0][0],points[0][1],0.,löv)
    for x,d,z in points:
        p = xyz(x+grön.uniform(-.4,.4)*bred,d,z)
        knippe(p,bred*grön.uniform(.7,1.05),bred*.8,ton,5,.9)
        for i in range(4):
            a = 2.4*i+x+z
            klase(löv,p+xyz(cos(a),-abs(sin(a))*.7-.25,.5*sin(3*a))*bred*.8,.07,.038,färg,14)
    span.finish()


def planterat(vad):
    """Hand over what has been planted so far."""
    if löv.fs:
        löv.flush('Crown clusters • '+vad)['breeze'] = .34
    if rodo.fs:
        rodo.flush('Crown clusters • Rododendron, '+vad)['breeze'] = .2
    if blom.fs:
        blom.flush('Terrace flowers • '+vad)['breeze'] = .2
    if kvistar.vs:
        kvistar.draw('Stammar • '+vad,0,0,0)
        kvistar.__init__()


# --- The castle park --------------------------------------------------------------------------------------------------
group('11  •  Slottshagen')


def glasskiosk(q):
    """The ice cream stand: a white cart-house on wheels under a striped awning, with a large cone on its roof."""
    w, l, h = 1.5,.86,1.02
    q.block(0,0,.1+.42/2,w,l,.42,'Lack turkos')
    yta(q,-w/2+.05,w/2-.05,.16,.44,-l/2-.008,'Lack vit')
    for i in range(5):                              # painted cones on the front
        u = (i-2)*.27
        q.face([(u-.045,-l/2-.014,.31),(u,-l/2-.014,.2),(u+.045,-l/2-.014,.31)],'Rån')
        q.tube((u,-l/2-.013,.34),(u,-l/2-.02,.34),.05,('Glass rosa','Lack gul','Duk vit','Glass rosa','Lack turkos')[i],n=8)
    for s in (-1,1):
        q.block(s*(w/2-.04),0,.52+h/2-.24,.08,l,h-.48,'Lack vit')
        q.tube((s*.46,-l/2-.02,.12),(s*.46,-l/2-.09,.12),.13,'Gummi',n=10)
        q.tube((s*.46,-l/2-.09,.12),(s*.46,-l/2-.1,.12),.06,'Lack vit',n=8)
    q.block(0,l/2-.04,.52+h/2-.24,w,.08,h-.48,'Lack vit')
    q.block(0,0,.535,w+.16,l+.2,.045,'Teak')        # the counter
    q.block(0,l/2-.13,.8,w-.3,.08,.3,'Kaféglas')
    for i in range(6):
        q.vertical(-.5+.2*i,-.2,.56,.62,.075,('Glass rosa','Duk vit','Lack gul','Rån','Lack turkos','Glass rosa')[i],n=8)
    sitter(q,.2,.12,.5,'eff0ea',.62)
    q.block(0,0,1.11,w+.1,l+.1,.07,'Lack vit')
    n = 8
    for j in range(n):                              # the awning
        a, c = -w/2-.08+(w+.16)*j/n, -w/2-.08+(w+.16)*(j+1)/n
        m = 'Lack rosa' if j%2 else 'Duk vit'
        f = [(a,-l/2-.62,.9),(c,-l/2-.62,.9),(c,-l/2-.02,1.13),(a,-l/2-.02,1.13)]
        q.face(f,m)
        q.face([(x,y,z-.012) for x,y,z in f[::-1]],m)
        yta(q,a,c,.8,.9,-l/2-.622,m)
    for s in (-1,1):
        q.tube((s*w/2,-l/2-.6,.89),(s*w/2,-l/2,.98),.012,'Järn',n=4)
    lathe(q,.36,.05,[(1.14,.02),(1.17,.05),(1.56,.17)],'Rån',10)
    lathe(q,.36,.05,[(1.52,.16),(1.56,.2),(1.68,.19),(1.8,.11),(1.86,.02)],'Glass rosa',10)


def terrassen(p):
    """The crown of the great stairs down to the market place: a low wall with battlements between two turrets."""
    a, b = (-7.5,float(KANT(-7.5))-.5), (-4.1,float(KANT(-4.1))-.5)
    l, v = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
    q = Bit(p,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,v)
    for s in (-1,1):
        q.block(s*(l/2-.62),0,.1,1.0,.24,.5,'Kärntegel')
        for i in range(3):
            q.block(s*(l/2-.94+.32*i),0,.43,.17,.24,.17,'Kärntegel')
        t = Bit(q,s*l/2,0.)
        lathe(t,0,0,[(-.3,.36),(.95,.34),(.97,.4),(1.08,.4)],'Kärntegel',8,pi/8)
        for i in range(8):
            c = tau*i/8
            t.block(.32*cos(c),.32*sin(c),1.15,.13,.13,.16,'Kärntegel')
        for u in (-.12,.1):
            yta(t,u-.025,u+.025,.42,.72,-.325,'Mörk')


p, folk = city_parts(), []
glasskiosk(Bit(p,GLASS[0],GLASS[1],PÅ(*GLASS[:2]),GLASS[2],1.12))
p.draw('Glasskiosken',0,0,0)
p = city_parts()
terrassen(p)
for i,x in enumerate(np.arange(-30.,31.,1.5)):      # the parapet along the edge, open at the great stairs
    if -8.4 < x < -3.2:
        continue
    x0, x1 = x-.75, x+.75
    balk(p,[(x0,float(KANT(x0))-.72,PÅ(x0,KANT(x0)-.72)-.06),(x1,float(KANT(x1))-.72,PÅ(x1,KANT(x1)-.72)-.06)],.2,.34,'Gråsten')
    balk(p,[(x0,float(KANT(x0))-.72,PÅ(x0,KANT(x0)-.72)+.28),(x1,float(KANT(x1))-.72,PÅ(x1,KANT(x1)-.72)+.28)],.27,.055,'Sten')
for x,g in ((3.4,2),(6.4,1),(9.4,2),(-10.8,2),(-13.4,0),(-16.4,1),(13.2,2),(17.4,0)):                    # benches that face the sound
    s = KRÖNET.nära(x,float(KANT(x))-1.75)
    X, D, v = KRÖNET.vid(s,.36)
    bänk(p,X,D,PÅ(X,D,.02),v+pi,g)
for x,w in ((-15.,30.),(-9.2,30.),(4.9,30.),(8.,30.),(11.4,30.),(15.4,30.)):
    X, D, _ = KRÖNET.vid(KRÖNET.nära(x,float(KANT(x))-1.75),-.7)
    stolpe(p,X,D,PÅ(X,D),1.15,w)
for s,o,a,g in ((5.6,1.06,0.,2),(10.2,-1.06,pi,1),(14.6,1.04,0.,2),(20.6,1.06,0.,1),(26.,-1.06,pi,2)):       # and along the main path
    x, d, v = STIG.vid(s,o)
    bänk(p,x,d,PÅ(x,d),v+a,g)
for s,o,a,g in ((4.6,.86,0.,1),(9.,.86,0.,2),(14.6,.86,0.,0)):
    x, d, v = VÄNSTER.vid(s,-o)
    bänk(p,x,d,PÅ(x,d),v+pi,g)
for s,o,g in ((4.,.86,2),(9.,.86,0),(14.,.86,1)):
    x, d, v = HÖGER.vid(s,o)
    bänk(p,x,d,PÅ(x,d),v,g)
for i,s in enumerate((3.2,8.2,13.2,18.2,23.4)):
    x, d, _ = STIG.vid(s,-1.02 if i%2 else 1.02)
    stolpe(p,x,d,PÅ(x,d),1.3,60.)
for linje,rad in ((VÄNSTER,(3.6,9.4,15.4)),(HÖGER,(5.6,11.4,17.4))):
    for i,s in enumerate(rad):
        x, d, _ = linje.vid(s,.84 if i%2 else -.84)
        stolpe(p,x,d,PÅ(x,d),1.25,50.)
kx, kd, kz = GLASS[0], GLASS[1], PÅ(*GLASS[:2])
lampor.append(((kx-.1,kd-.5,kz+.98),26.))
for u,v,h,m in ((-.35,-1.02,.5,'c9503f'),(-.62,-1.3,.34,'e2ad55'),(-.5,-1.72,.52,'3f6a8f'),(-.86,-1.84,.33,'f1e6d2'),(-.74,-2.3,.5,'8d5f86')):         # the queue
    står(p,kx+u,kd+v,PÅ(kx+u,kd+v),m,h)
for x,d,v,g,m in ((3.9,-22.1,.4,2,'Lack rosa'),(3.5,-23.9,1.2,3,'Duk gul'),(1.2,-22.9,.2,2,None)):
    bord(p,x,d,PÅ(x,d),v,g)
    if m:
        parasoll(p,x,d,PÅ(x,d),m,.6,.98)
for x,d,a,m in ((-.6,-20.2,.5,'c9503f'),(.1,-19.4,2.6,'f1e6d2'),(-.9,-18.3,-.4,'3f6a8f'),(-5.4,-14.6,.3,'e2ad55'),(-4.6,-15.1,3.,'d98a70'),(5.2,-7.2,.2,'c9503f'),(6.,-6.7,2.8,'eff0ea')):              # children at play
    springer(p,x,d,PÅ(x,d),m,a)
p.tube((-.24,-19.86,PÅ(-.24,-19.86)+.03),(-.24,-19.78,PÅ(-.24,-19.86)+.13),.062,'Duk röd',.03,7)
filt(p,-.6,-25.2,PÅ(-.6,-25.2),.4,'Duk röd',3)
filt(p,3.3,-15.6,PÅ(3.3,-15.6),-.35,'Lack blå',2)
filt(p,-9.6,-13.,PÅ(-9.6,-13.),.3,'Duk gul',2)
filt(p,12.8,-14.2,PÅ(12.8,-14.2),-.2,'Duk röd',3)
hund(p,-1.5,-25.6,PÅ(-1.5,-25.6),2.7,'Mörk')
hund(p,*STIG.vid(9.4,-.35)[:2],PÅ(*STIG.vid(9.4,-.35)[:2],.036),1.7)
barnvagn(p,*STIG.vid(7.2,.25)[:2],PÅ(*STIG.vid(7.2,.25)[:2],.036),STIG.vid(7.2)[2],'39506a','c9503f')
barnvagn(p,*STIG.vid(19.4,-.2)[:2],PÅ(*STIG.vid(19.4,-.2)[:2],.036),STIG.vid(19.4)[2]+pi,'8d5f86','f1e6d2')
barnvagn(p,*HÖGER.vid(8.,.1)[:2],PÅ(*HÖGER.vid(8.,.1)[:2],.03),HÖGER.vid(8.)[2],'5e7f63','e2ad55')
for linje,s,o,k,m,f in ((STIG,16.4,.3,0.,'Lack röd','eff0ea'),(VÄNSTER,7.,.2,pi,'Lack blå','e2ad55'),(VÄNSTER,12.6,-.2,0.,'Lack gul','c9503f'),(HÖGER,13.,-.2,pi,'Lack turkos','8d5f86'),(KRÖNET,25.,0.,0.,'Lack grön','c9503f')):
    x, d, v = linje.vid(s,o)
    cykel(p,x,d,PÅ(x,d,.036),v+k,m,f)
folk += [(*linje.vid(s,o)[:2],PÅ(*linje.vid(s,o)[:2],.036),n) for linje,s,o,n in (
    (STIG,1.8,.3,2),(STIG,4.4,-.3,3),(STIG,11.4,.2,2),(STIG,22.,.25,2),(STIG,24.6,-.3,3),(VÄNSTER,2.4,.1,2),(VÄNSTER,11.6,-.2,2),(VÄNSTER,20.,.1,2),(HÖGER,3.,-.2,2),(HÖGER,11.,.2,3),(HÖGER,19.,.1,2),
    (KRÖNET,20.6,.1,2),(KRÖNET,22.8,-.1,1),(KRÖNET,29.4,.1,2),(KRÖNET,37.6,.1,2),(KRÖNET,39.8,.2,3),(KRÖNET,43.4,0.,2),(KRÖNET,47.,.1,2),(SKRÅ,6.,.1,2))]
folk += [(*f_plats(u,v),.05,n) for u,v,n in ((2.9,-3.4,2),(-1.6,-4.4,3),(3.6,-1.2,1),(-3.9,-2.6,2),(1.2,-4.9,2))]
p.draw('Livet i parken',0,0,0)
strollers('Flanörer i parken',29,folk,KLÄDER,.5)

# Old trees behind the houses, lower ones towards the edge so that the keep and the sound stay free.
for x,d,h,b,t,ljus in ((-8.2,-22.6,6.,1.1,BLODBOK,0),(-6.1,-15.4,4.6,1.1,BOK,0),(8.6,-22.2,6.,1.1,KASTANJ,2),(6.9,-15.2,4.5,1.12,BOK,0),
                       (-12.4,-19.4,5.6,1.1,LIND,0),(-16.8,-17.4,5.6,1.1,BOK,0),(-21.4,-18.6,5.8,1.1,KASTANJ,3),(12.9,-18.8,5.4,1.1,LIND,0),(17.4,-16.6,5.6,1.1,BLODBOK,0),(21.8,-15.,5.6,1.1,BOK,0),
                       (-9.8,-7.6,3.5,1.1,LIND,0),(10.2,-5.8,3.4,1.1,LIND,0),(-14.2,-6.4,4.4,1.1,BOK,0),(14.6,-3.2,4.4,1.1,EK,0),(-19.4,-5.4,4.6,1.1,EK,0),(19.4,-.4,4.6,1.1,KASTANJ,3),(-24.6,-12.,5.4,1.1,LIND,0),(25.4,-10.,5.4,1.1,LIND,0)):
    lövträd(x,d,PÅ(x,d),h,b,t,*((84,14,.58) if abs(x) < 9. else (66,12,.66)),ljus=ljus)


def driv(linje, r0, r1, färger, bredd=.8, steg=.95, je=3):
    """Rhododendrons in a bank along a line, in drifts of one colour."""
    L = Linje(linje,.3)
    for i,s in enumerate(np.arange(.3,L.lång,steg)):
        x, d, v = L.vid(s)
        for o in (-bredd/2,bredd/2) if bredd else (0.,):
            r = grön.uniform(r0,r1)
            X, D = x-sin(v)*o+grön.uniform(-.2,.2), d+cos(v)*o+grön.uniform(-.2,.2)
            if any(l.från(X,D) < b+.72*r for l,b in VÄGAR) or hypot(X-TORN[0],D-TORN[1]) < 5.3+.6*r:
                continue
            rododendron(X,D,r,r*grön.uniform(1.15,1.5),färger[(i//je+(grön.random() < .16))%len(färger)],klot=.057 if abs(X) < 9. else .066)


driv([(-4.4,-29.2),(-4.9,-26.2),(-5.6,-24.)],.62,.86,(ROSA,LILA,VIT))
driv([(-5.6,-17.6),(-4.9,-15.),(-3.4,-12.8),(-2.4,-11.4)],.5,.74,(LILA,ROSA,CERISE,VIT))
driv([(3.4,-29.4),(4.6,-27.2),(5.6,-24.6)],.62,.86,(LILA,ROSA,CERISE))
driv([(4.8,-17.6),(5.2,-15.2),(4.7,-13.9)],.5,.74,(ROSA,VIT,LILA))
driv([(4.2,-9.8),(6.6,-10.),(8.8,-9.4)],.45,.62,(CERISE,LILA,ROSA),.7)
driv([(-7.,-9.4),(-6.,-6.8),(-6.4,-4.6)],.45,.62,(VIT,ROSA,LILA),.7)
driv([(-9.4,-15.4),(-12.6,-12.4),(-16.,-10.2),(-21.,-8.8)],.5,.72,(ROSA,LILA,VIT,CERISE))
driv([(9.4,-13.6),(12.2,-12.4),(15.8,-9.2),(19.6,-6.6),(24.,-5.4)],.5,.72,(LILA,CERISE,ROSA,VIT))
driv([(-.1,-23.6),(.5,-23.)],.4,.5,(LILA,VIT),0.,.6,1)
for x,d,rx,rd,m,n in ((.8,-27.2,1.4,1.6,(3,3,2),110),(-.4,-17.6,1.2,1.,(3,3,2),70),(-7.8,-11.6,1.6,1.2,(3,2,2),90),(8.4,-11.4,1.4,.8,(2,3),70),(-.8,-10.6,1.8,1.6,(3,3,2),110),(5.,-4.6,1.6,1.6,(3,2),90),(-8.4,-2.4,1.8,1.6,(3,2),90),(11.,-1.4,2.2,1.4,(3,2),90),(-13.6,-1.4,2.4,1.6,(2,3),90)):
    ängsblom(x,d,rx,rd,m,n)
planterat('Slottshagen')

# --- The street -------------------------------------------------------------------------------------------------------
group('12  •  Slottshagsgatan')
p = city_parts()
väg = synlig(GATA,.7,6.)
band(p,väg,-2.1,2.1,'Asfalt',.06,.1)
for s in (-1,1):
    band(p,väg,*sorted((s*2.22,s*3.15)),'Terrasten',.06,.1)
p.face([(*q,.066) for q in FORUM],'Terrasten')
for s in (-1,1):
    band(p,väg,*sorted((s*2.1,s*2.22)),'Sten',.07,.11)
ÖVER = GATA.nära(-.05,-37.8)                        # the crossing between the lane and the gate
for i in range(7):
    x, d, a = GATA.vid(ÖVER,-1.74+.58*i)
    Bit(p,x,d,.064,a).block(0,0,0,1.5,.3,.008,'Vit')
for s in np.arange(4.,GATA.lång-3.,2.2):
    if abs(s-ÖVER) > 1.9:
        x, d, a = GATA.vid(s)
        if syns(x,d,1.):
            Bit(p,x,d,.064,a).block(0,0,0,.95,.07,.006,'Vit')
p.draw('Road bed',0,0,0)


def dörr(f, u, y, z, w=.46, h=.92, m='Lack grön', karm='Ljussten', steg=2, båge=.12, lykta=True):
    """A panelled front door under a light, with steps and a lantern."""
    arch(f,u,y-.014,z-.02,w+.17,h+.29,båge+.05,karm,6)
    arch(f,u,y-.022,z+h+.03,w,.16,min(båge,.14),'Fönster',6)
    yta(f,u-w/2,u+w/2,z,z+h,y-.022,m)
    for s in (-1,1):
        yta(f,u+s*w/4-.32*w/2,u+s*w/4+.32*w/2,z+.5*h,z+.88*h,y-.03,'cool')
        yta(f,u+s*w/4-.32*w/2,u+s*w/4+.32*w/2,z+.1*h,z+.4*h,y-.028,karm)
    yta(f,u-.011,u+.011,z,z+h,y-.034,'Mörk')
    f.block(u+.05,y-.05,z+.46*h,.025,.05,.06,'Guld')
    for i in range(steg):
        f.block(u,y-.1-.075*(steg-1-i),z-.035-.07*(steg-1-i),w+.3+.14*(steg-1-i),.2+.15*(steg-1-i),.07,'Sten')
    if lykta:
        f.block(u+w/2+.2,y-.07,z+.98*h,.09,.1,.15,'Lykta')
        f.block(u+w/2+.2,y-.07,z+.98*h+.09,.12,.13,.03,'Järn')


def balkonglåda(f, u, y, z, w=.5, färger=(1,3,4)):
    """A window box, planted with the other flowers."""
    f.block(u,y-.11,z-.07,w,.14,.1,'Trä')
    for i in range(3):
        rabatt(*f.plats(u+(i-1)*.36*w,y-.11,z-.01),.09,färger,7,.9)


def markis(f, u, y, z, w, m, djup=.5, fall=.2, n=8):
    """A striped awning with a valance."""
    for j in range(n):
        a, c, t = u-w/2+w*j/n, u-w/2+w*(j+1)/n, m if j%2 else 'Duk vit'
        q = [(a,y-djup,z-fall),(c,y-djup,z-fall),(c,y-.02,z),(a,y-.02,z)]
        f.face(q,t)
        f.face([(x,v,h-.012) for x,v,h in q[::-1]],t)
        yta(f,a,c,z-fall-.09,z-fall,y-djup-.004,t)
    for s in (-1,1):
        f.tube((u+s*(w/2-.02),y-djup+.02,z-fall),(u+s*(w/2-.02),y-.02,z-fall-.06),.01,'Järn',n=4)


def skorsten(q, u, v, z0, z1, m='Skorsten', w=.34, l=.4):
    q.block(u,v,(z0+z1)/2,w,l,z1-z0,m)
    q.block(u,v,z1+.03,w+.1,l+.1,.06,'Ljussten')
    q.block(u,v,z1+.11,w-.1,l-.1,.1,'Mörk')


def takkupa(q, u, v, z, w, h, l, vägg, tak, vrid=0., glas=None):
    """A small gabled dormer with its window. v is its front, l how far it reaches into the roof."""
    f = Bit(q,u,v,z,vrid)
    f.block(0,l/2,h/2,w,l,h,vägg)
    ruta(f,0.,0.,.1,w-.24,h-.18,'Vit',2,glas)
    sadel(f,w,l,h,.42*w,tak,vägg,.05,v=l/2)


def stuprör(f, u, y, h):
    f.tube((u,y-.05,h),(u,y-.05,.1),.026,'Järn',n=6)
    f.tube((u,y-.05,.1),(u,y-.13,.04),.026,'Järn',n=6)


def ankare(f, u, y, z):
    """A wall anchor of black iron."""
    f.block(u,y-.012,z,.024,.02,.22,'Järn')
    f.block(u,y-.012,z+.04,.1,.018,.022,'Järn')


def trappgavel(f, w, y, z, h, n, vägg, täck='Panna mörk', nisch='Kalk', glas=True):
    """A gable that climbs in n steps to a height h over z, with tall blind niches that climb with it."""
    a, dz = w/2, h/(n+.62)
    f.block(0,y+.13,z+dz/2-.02,w+.02,.26,dz+.04,vägg)
    for j in range(n+1):
        b = a*(1-j/(n+.8))
        topp = z+dz*(j+1)
        if j:
            f.block(0,y+.13,topp-dz/2,2*b,.26,dz,vägg)
        inre = a*(1-(j+1)/(n+.8)) if j < n else 0.
        for s in (-1,1) if inre else (0,):
            u, bred = (s*(b+inre)/2,b-inre) if inre else (0.,2*b)
            f.block(u,y+.13,topp+.03,bred+.07,.36,.06,täck)
            f.block(u,y+.13,topp+.075,bred+.01,.2,.04,täck)
    m = 2*n-1
    for i in range(m):
        u = (i-(m-1)/2)*w/(m+.75)
        k = n-abs(i-(m-1)/2)
        nh = dz*(k-.1)+.12
        b = .66*w/(m+.75)
        arch(f,u,y-.01,z+.16,b+.09,nh+.05,b/2+.045,'Tegel mörk' if vägg != 'Tegel mörk' else 'Tegel ljus',8)
        arch(f,u,y-.018,z+.2,b,nh-.04,b/2,nisch,8)
        if glas and abs(i-(m-1)/2) < 2 and nh > .8:
            arch(f,u,y-.026,z+.3,.68*b,.5,.3*b,dice.choice(RUTOR),6)
            f.block(u,y-.036,z+.28,.8*b,.05,.035,'Ljussten')
            yta(f,u-.01,u+.01,z+.3,z+.78,y-.034,'Vit')


def trapphus(x, w, l, n, vägg, dm, *, s=.92, vrid=0., ut=5.4, tak='Panna', axlar=3, nisch='Kalk', karm='Ljussten', täck='Panna mörk', butik=None, resning=None, steg=5):
    """A brick house with a stepped gable to the street."""
    sp = GATA.nära(x,float(np.interp(x,GATA.p[:,0],GATA.p[:,1])))
    X, D, a = GATA.vid(sp,ut)
    p = city_parts()
    q = Bit(p,X,D,0.,a+vrid)
    h, r = .16+n*s, resning or .58*w
    q.block(0,0,h/2-.06,w,l,h+.12,vägg)
    for f,span,y,sida in sidor(q,w,l):
        f.block(0,-y-.012,.07,span+.06,.06,.3,'Gråsten')
        for j in range(1,n+1):
            f.block(0,-y-.008,.16+j*s-.03,span+.05,.05,.07,karm)
        m = axlar if sida%2 == 0 else 4
        for i in range(m):
            u = ((i+.5)/m-.5)*(span-.24)
            for j in range(n):
                z = .16+j*s+.2
                if sida == 0 and j == 0:
                    if butik and i != axlar//2:
                        valvruta(f,u,-y,z-.06,.72,.7,karm,'Fönster',.16)
                        markis(f,u,-y,z+.76,.9,butik)
                    elif i == axlar//2:
                        dörr(f,u,-y,.16,.52 if axlar > 3 else .56,.76,dm,karm)
                    else:
                        valvruta(f,u,-y,z,.5,.58,karm)
                elif sida != 2 or j:
                    valvruta(f,u,-y,z,.42 if sida == 0 else .4,.56,karm)
                    if sida == 0 and j == 1 and i != axlar//2:
                        balkonglåda(f,u,-y,z-.03,.5)
        if sida%2 == 0:
            trappgavel(f,w,-y,h,r+.24,steg,vägg,täck,nisch,sida == 0)
            for u in (-w/2+.16,w/2-.16):
                for j in range(1,n):
                    ankare(f,u,-y,.16+j*s-.2)
        else:
            stuprör(f,-span/2+.2,-y,h-.02)
            f.tube((-span/2+.1,-y-.1,h-.02),(span/2-.1,-y-.1,h-.02),.045,'Järn',n=6)
    sadel(q,w,l-.5,h,r-.06,tak,None,.08,vind='Vit')
    for t in (-1,1):                                # roof lights
        for v in (-.9,.6):
            u, k = t*.56*w/2, 2*(r-.06)/w
            z = h+(r-.06)-k*abs(u)+.02
            du, dz = .17, .17*k
            rätt(q,[(u-du,v-.19,z+t*dz+.02),(u+du,v-.19,z-t*dz+.02),(u+du,v+.19,z-t*dz+.02),(u-du,v+.19,z+t*dz+.02)],'cool',(t,0,1))
            for e in (-.21,.21):
                q.tube((u-du,v+e,z+t*dz+.02),(u+du,v+e,z-t*dz+.02),.018,'Svartplåt',n=4)
    skorsten(q,-.16*w,.22*l,h+.55*r,h+r+.5,vägg)
    p.draw('Trappgavelhuset',0,0,0)
    lampor.append((q.plats(.52,-l/2-.32,1.02),7.))
    return q


def ram(f, L, y, z, s, n, m='Timmer', fönster_=True, streva=(0,-1), dörr_=None, skip=()):
    """One storey of timber framing on the wall v = y: sill, rail, plate, posts and braces, with windows between them."""
    t = L/n
    for lo,hi in ((0.,.09),(.37*s,.37*s+.05),(s-.075,s)):
        yta(f,-L/2,L/2,z+lo,z+hi,y-.012,m)
    for i in range(n+1):
        u = min(L/2-.035,max(-L/2+.035,-L/2+i*t))
        f.block(u,y-.005,z+s/2,.07,.03,s,m)
    for i in range(n):
        u = -L/2+(i+.5)*t
        if i in skip:
            continue
        if fönster_ and i%2 == (n%2 == 0 and i >= n/2)*1 and i not in [k%n for k in streva]:
            ruta(f,u,y-.002,z+.45*s,min(.4,.72*t),.4*s,'Vit',2)
        if i in [k%n for k in streva]:
            e = t/2-.035
            g = 1 if i < n/2 else -1
            a, b, w = (u-g*e,z+.09), (u+g*e,z+s-.075), .036
            nx, nz = -(b[1]-a[1]), b[0]-a[0]
            l_ = hypot(nx,nz)
            nx, nz = nx/l_*w, nz/l_*w
            rätt(f,[(a[0]+nx,y-.0165,a[1]+nz),(a[0]-nx,y-.0165,a[1]-nz),(b[0]-nx,y-.0165,b[1]-nz),(b[0]+nx,y-.0165,b[1]+nz)],m,(0,-1,0))


def korsvirkeshus(x, w=4.5, l=3.3, vrid=-.12, ut=5.1, fält='Puts ljusgul', tak='Panna ljus'):
    """A half-timbered house of two storeys: the upper one leans out over carved beam ends, with a gable over the door."""
    sp = GATA.nära(x,float(np.interp(x,GATA.p[:,0],GATA.p[:,1])))
    X, D, a = GATA.vid(sp,ut)
    p = city_parts()
    q = Bit(p,X,D,0.,a+vrid)
    s, h0 = .88, .18
    q.block(0,0,h0/2-.05,w+.08,l+.08,h0+.1,'Gråsten')
    q.block(0,0,h0+s/2,w,l,s,fält)
    W, L_, z1 = w+.24, l+.24, h0+s
    q.block(0,0,z1+s/2,W,L_,s,fält)
    for f,span,y,sida in sidor(q,w,l):
        n = 9 if sida%2 == 0 else 6
        ram(f,span,-y,h0,s,n,skip=(4,) if sida == 0 else ())
        ram(f,span+.24,-y-.12,z1,s,n)
        f.block(0,-y-.13,z1-.015,span+.3,.07,.075,'Timmer')
        for i in range(2*n+1):                      # beam ends below the upper floor
            u = (i/(2*n)-.5)*(span-.06)
            f.block(u,-y-.07,z1-.075,.06,.13,.07,'Timmer')
        if sida == 0:
            dörr(f,0.,-y,h0,.44,.7,'Lack grön','Timmer',2,.02,True)
            for u in (-1.75,-.75,.75,1.75):
                balkonglåda(f,u*w/4.5,-y-.12,z1+.38*s,.42,(1,4,3))
    h, r = h0+2*s, 1.5
    sadel(q,L_,W,h,r,tak,fält,.13,pi/2,vind='Timmer')
    for f in (Bit(q,0,0,0,-pi/2),Bit(q,0,0,0,pi/2)):       # framing in the end gables
        for z in (.02,.52,.98):
            b = (L_/2)*(1-z/r)
            yta(f,-b,b,h+z,h+z+.055,-W/2-.012,'Timmer')
        for u in (-.9,-.45,0.,.45,.9):
            yta(f,u-.03,u+.03,h,h+r*(1-abs(u)/(L_/2))-.05,-W/2-.016,'Timmer')
        ruta(f,.225,-W/2-.004,h+.14,.28,.32,'Vit',2)
        ruta(f,-.225,-W/2-.004,h+.14,.28,.32,'Vit',2)
    g = Bit(q,0.,-L_/2-.03,h-.04)                   # the gable over the door
    gw, gh = 1.5,.62
    g.block(0,.8,gh/2,gw,1.6,gh,fält)
    ram(g,gw,0.,0.,gh,4,streva=(0,3),fönster_=False)
    for u in (-.19,.19):
        ruta(g,u,-.002,.24,.26,.3,'Vit',2)
    sadel(g,gw,1.9,gh,.72,tak,fält,.1,v=.95,vind='Timmer')
    yta(g,-.03,.03,gh,gh+.62,-.012,'Timmer')
    yta(g,-.4,.4,gh+.26,gh+.31,-.014,'Timmer')
    for t in (-1,1):
        takkupa(q,t*1.55,-L_/2+.42,h+.34,.56,.42,.9,'Timmer',tak)
    skorsten(q,-.9,.18,h+r-.4,h+r+.46,'Kalk')
    skorsten(q,1.3,.18,h+r-.4,h+r+.4,'Kalk')
    p.draw('Korsvirkeshuset',0,0,0)
    lampor.append((q.plats(.5,-l/2-.34,1.),7.))
    return q


def putshus(x, w, l, n, vägg, tak, *, s=.94, vrid=0., ut=5.3, resning=1.25, form='sadel', kupor=3, butik=None, dm='Lack blå', gavel=False, namn='Putshuset', axlar=4, takton='Vit'):
    """A plastered town house with its eaves to the street: cornice, corner strips, dormers and perhaps a shop."""
    sp = GATA.nära(x,float(np.interp(x,GATA.p[:,0],GATA.p[:,1])))
    X, D, a = GATA.vid(sp,ut)
    p = city_parts()
    q = Bit(p,X,D,0.,a+vrid)
    h = .16+n*s
    q.block(0,0,h/2-.06,w,l,h+.12,vägg)
    rings(q,[rekt(w/2+o,l/2+o,h+z) for o,z in ((0.,-.2),(.05,-.17),(.08,-.12),(.08,-.06),(.16,-.03),(.16,.015))],'Vit',False)
    for f,span,y,sida in sidor(q,w,l):
        f.block(0,-y-.012,.07,span+.06,.06,.3,'Gråsten')
        f.block(0,-y-.01,.16+s-.03,span+.06,.06,.06,'Vit')
        for t in (-1,1):
            f.block(t*(span/2-.08),-y-.01,(h+.3)/2-.02,.2,.04,h-.5,'Vit')
        m = axlar if sida%2 == 0 else 3
        for i in range(m):
            u = ((i+.5)/m-.5)*(span-.44)
            for j in range(n):
                z = .16+j*s+.22
                if sida == 0 and j == 0:
                    if i == axlar-1:
                        dörr(f,u,-y,.16,.46,.74,dm,'Vit')
                    elif butik:
                        ruta(f,u,-y,z-.12,.78,.7,'Vit',1,'Kaféglas')
                    else:
                        ruta(f,u,-y,z,.44,.56,'Vit',2)
                elif sida != 2 or j:
                    ruta(f,u,-y,z,.42,.56,'Vit',2)
                    f.block(u,-y-.03,z+.64,.58,.07,.045,'Vit')
        if sida == 0 and butik:
            b = (span-.44)*(axlar-1)/axlar
            markis(f,-(span-.44)/2+b/2,-y,.16+s-.08,b-.06,butik,.62,.24,12)
        if sida%2:
            stuprör(f,-span/2+.22,-y,h-.12)
    if form == 'sadel':
        sadel(q,l,w,h,resning,tak,vägg,.12,pi/2,vind='Vit')
        lut = 2*resning/l
    elif form == 'valm':
        valm(q,w,l,h,resning,tak,.14,brant=.8)
        lut = 2*resning/l
    else:                                           # mansard
        rings(q,[rekt(w/2+.13,l/2+.13,h),rekt(w/2-.3,l/2-.3,h+.86),rekt(w/2-.32,.03,h+.86+.55)],tak)
        lut = .86/.43
    for i in range(kupor):
        u = ((i+.5)/kupor-.5)*(w-.5)
        t = .5 if form == 'mansard' else .62
        takkupa(q,u,-l/2+(.02 if form == 'mansard' else .34),h+(.1 if form == 'mansard' else .3*lut),t,.5,.7 if form == 'mansard' else 1.1,'Vit',tak)
    topp = h+(1.41 if form == 'mansard' else resning)
    skorsten(q,-.3*w,.12*l,topp-.5,topp+.42,'Skorsten')
    skorsten(q,.26*w,.12*l,topp-.5,topp+.36,'Skorsten')
    p.draw(namn,0,0,0)
    return q


def hörnhus(x, w=4.7, l=4.4, n=3, vrid=0., ut=5.6, vägg='Tegel mörk', s=.94, sida_=1):
    """A brick house with a round turret at its corner, under a pointed copper cap."""
    sp = GATA.nära(x,float(np.interp(x,GATA.p[:,0],GATA.p[:,1])))
    X, D, a = GATA.vid(sp,ut)
    p = city_parts()
    q = Bit(p,X,D,0.,a+vrid)
    h = .16+n*s
    q.block(0,0,h/2-.06,w,l,h+.12,vägg)
    for f,span,y,sida in sidor(q,w,l):
        f.block(0,-y-.012,.07,span+.06,.06,.3,'Gråsten')
        for j in range(1,n+1):
            f.block(0,-y-.008,.16+j*s-.04,span+.05,.05,.08,'Ljussten')
        m = 4
        for i in range(m):
            u = ((i+.5)/m-.5)*(span-.3)-(sida_*.24 if sida == 0 else 0.)
            for j in range(n):
                z = .16+j*s+.22
                if sida == 0 and i == (m-1 if sida_ > 0 else 0):
                    continue
                if sida == 0 and j == 0 and i == 1:
                    dörr(f,u,-y,.16,.5,.76,'Mahogny')
                elif sida != 2 or j:
                    valvruta(f,u,-y,z,.44,.56)
        if sida%2:
            stuprör(f,-span/2+.2,-y,h-.1)
    valm(q,w,l,h,1.35,'Svartplåt',.12,brant=.7)
    g = Bit(q,-sida_*.7,-l/2,h-.02)                 # a stepped gable over two axes
    trappgavel(g,1.9,0.,0.,1.25,3,vägg,'Svartplåt','Kalk')
    sadel(g,1.7,2.1,.2,.9,'Svartplåt',None,.04,v=1.2,vind='Svartplåt')
    u, v, r = sida_*(w/2-.12), -l/2+.12, .74       # the turret
    lathe(q,u,v,[(-.06,r+.05),(.2,r+.05),(.21,r),(h+.72,r),(h+.74,r+.07),(h+.86,r+.07)],vägg,16)
    for j in range(n+1):
        z = .16+j*s
        if j:
            lathe(q,u,v,[(z-.08,r+.012),(z-.08,r+.04),(z,r+.04),(z,r+.012)],'Ljussten',16)
        for i in range(-2,3):
            c = (-pi/2 if sida_ > 0 else -pi/2)+i*pi/4+sida_*pi/8
            t = Bit(q,u+(r*.985)*cos(c),v+(r*.985)*sin(c),0.,c+pi/2)
            if j < n or abs(i) < 3:
                valvruta(t,0.,0.,z+.2,.3,.54 if j < n else .36)
    lathe(q,u,v,[(h+.84,r+.16),(h+.9,r+.16),(h+1.12,.6*r),(h+1.55,.34*r),(h+2.35,.03)],'Koppar',16)
    lathe(q,u,v,[(h+2.3,.02),(h+2.38,.06),(h+2.46,.02),(h+2.8,.006)],'Guld',6)
    skorsten(q,-sida_*.32*w,.1*l,h+.7,h+1.75,vägg)
    p.draw('Hörnhuset',0,0,0)
    return q


def kringla(q, u, y, z):
    """The gilded pretzel of a baker on an iron arm."""
    q.tube((u,y,z+.24),(u,y-.42,z+.24),.012,'Järn',n=4)
    f = Bit(q,u,y-.27,z,pi/2)
    slang(f,[(.13*sin(t)*(1+.35*cos(2*t)),0.,.02+.12*cos(t)*(1+.2*sin(t)**2)) for t in np.linspace(.35,tau-.35,15)],.022,'Guld',5)
    f.tube((-.05,0,-.1),(.07,0,.06),.018,'Guld',n=5)
    f.tube((.05,0,-.1),(-.07,0,.06),.018,'Guld',n=5)


VÄNSTRA = trapphus(-6.15,3.5,4.2,3,'Tegel','Lack grön',vrid=.15,ut=5.45)
q = putshus(-10.9,4.5,3.9,2,'Puts gul','Panna ljus',vrid=.05,ut=5.35,resning=1.7,butik='Duk röd',dm='Lack blå',namn='Bageriet')
p = city_parts()
kringla(Bit(p,q.at[0],q.at[1],0.,q.vrid),.4,-1.99,1.42)
p.draw('Bagarens kringla',0,0,0)
hörnhus(-16.1,4.6,4.4,3,.04,5.7,sida_=1)
trapphus(-21.3,3.9,4.2,3,'Tegel gul','Lack röd',vrid=-.04,ut=5.6,tak='Panna mörk',täck='Sten',nisch='Tegel ljus',axlar=3)
putshus(-26.4,4.6,4.,2,'Puts rosa','Panna',vrid=-.05,ut=5.5,resning=1.6,form='valm',kupor=2,namn='Rosa huset')
HÖGRA = korsvirkeshus(6.25,4.5,3.3,-.14,5.0)
trapphus(11.4,3.7,4.2,3,'Tegel gul','Lack blå',vrid=-.06,ut=5.6,tak='Panna mörk',täck='Sten',nisch='Kalk',axlar=3,steg=4)
putshus(16.3,4.5,4.1,3,'Puts vit','Svartplåt',vrid=.0,ut=5.6,form='mansard',kupor=3,namn='Vita huset',dm='Lack grön')
trapphus(21.4,3.9,4.2,2,'Tegel ljus','Mahogny',vrid=.04,ut=5.4,axlar=3)
hörnhus(26.6,4.6,4.4,3,.02,5.7,'Tegel',sida_=-1)

rosor([HÖGRA.plats(-2.12+.05*(i%2),-1.86-.12*(z > 1.),z) for i,z in enumerate(np.arange(.2,1.75,.17))]+[HÖGRA.plats(-1.95+.2*i,-1.98,1.72+.03*(i%2)) for i in range(5)])
rosor([VÄNSTRA.plats(1.62-.04*(i%2),-2.2,z) for i,z in enumerate(np.arange(.2,2.3,.18))],.18,(1,2,3),19)
p = city_parts()                                    # the gate of the park
for s,(x,d) in ((-1,(-1.05,-32.15)),(1,(1.95,-32.15))):
    q = Bit(p,x,d,0.)
    q.block(0,0,.72,.44,.44,1.5,'Tegel')
    q.block(0,0,.1,.54,.54,.36,'Gråsten')
    q.block(0,0,1.5,.56,.56,.08,'Sten')
    rings(q,[rekt(.24,.24,1.54),rekt(.05,.05,1.72)],'Sten')
    lathe(q,0,0,[(1.7,.06),(1.74,.1),(1.98,.13)],'Lykta',8)
    lathe(q,0,0,[(1.98,.17),(2.1,.02)],'Järn',8)
    lampor.append(((x,d-.36,1.86),30.))
    for i in range(5):                              # one leaf of the iron gate stands open
        q.vertical(s*.0-.2*s,.3+.16*i,.12,1.02+.05*i,.014,'Järn',n=4)
    for z in (.16,.9):
        q.tube((-.2*s,.24,z),(-.2*s,1.0,z+.0),.016,'Järn',n=4)
for (x0,d0),(x1,d1) in (((-3.75,-32.1),(-1.3,-32.15)),((2.2,-32.15),(3.75,-32.1))):         # a low wall with railings beside it
    balk(p,[(x0,d0,-.04),(x1,d1,-.04)],.2,.34,'Tegel')
    balk(p,[(x0,d0,.3),(x1,d1,.3)],.27,.05,'Sten')
    n = round(hypot(x1-x0,d1-d0)/.17)
    for i in range(n+1):
        p.vertical(x0+(x1-x0)*i/n,d0+(d1-d0)*i/n,.34,.8,.011,'Järn',n=3)
    for z in (.42,.74):
        p.tube((x0,d0,z),(x1,d1,z),.014,'Järn',n=4)
for i in range(5):                                  # bicycles beside the gate
    cykel(p,-3.3+.34*i,-32.75,.066,1.45,('Lack röd','Lack turkos','Lack blå','Lack gul','Lack grön')[i])
q = Bit(p,3.2,-33.7,.066,-.3)                       # a letter box
q.block(0,0,.42,.22,.18,.5,'Lack gul')
q.block(0,0,.1,.06,.06,.2,'Järn')
for x,o,w in ((-13.6,2.6,60.),(-8.6,2.6,60.),(-3.7,2.6,64.),(3.2,2.6,64.),(8.7,2.6,60.),(13.7,2.6,60.),(-18.6,2.6,50.),(18.6,2.6,50.)):
    X, D, _ = GATA.vid(GATA.nära(x,float(np.interp(x,GATA.p[:,0],GATA.p[:,1]))),o-.16)
    stolpe(p,X,D,.06,1.75,w)
for x,o,k,m,f in ((-2.9,-.9,0.,'Lack röd','f1e6d2'),(-4.1,-1.15,0.,'Lack turkos','c9503f'),(3.1,1.05,pi,'Lack blå','e2ad55'),(9.4,1.,pi,'Lack gul','8d5f86'),(-12.,1.,pi,'Lack grön','eff0ea'),(14.6,-1.1,0.,'Lack röd','39506a'),(-17.4,-1.1,0.,'Lack blå','d98a70')):
    X, D, a = GATA.vid(GATA.nära(x,float(np.interp(x,GATA.p[:,0],GATA.p[:,1]))),o)
    cykel(p,X,D,.06,a+k,m,f,1.42)
for x,v in ((-12.55,.2),(-11.6,1.),(-10.65,.5)):     # tables outside the bakery
    X, D, a = GATA.vid(GATA.nära(x,float(np.interp(x,GATA.p[:,0],GATA.p[:,1]))),2.86)
    bord(p,X,D,.06,a+v,2)
for x,o in ((-7.62,3.2),(-5.1,3.0),(4.75,2.98),(7.45,3.12),(10.3,3.3),(12.7,3.3),(-13.9,3.2),(-17.6,3.2),(14.9,3.3)):       # tubs with box and flowers beside the doors
    X, D, a = GATA.vid(GATA.nära(x,float(np.interp(x,GATA.p[:,0],GATA.p[:,1]))),o)
    lathe(p,X,D,[(.05,.12),(.27,.16),(.27,.13)],'Skorsten',9)
    if x in (-5.1,4.75,-13.9,10.3,12.7):
        lathe(p,X,D,[(.26,.03),(.42,.03),(.46,.14),(.6,.19),(.75,.14),(.82,.03)],'Buxbom',9)
    else:
        rabatt(X,D,.28,.16,(1,3,4,5),12)
p.draw('Livet på gatan',0,0,0)
for x,o,k,m in ((-7.6,1.72,pi,'Lack turkos'),(7.4,1.72,pi,'Lack röd'),(12.2,-1.1,0.,'Lack vit'),(-14.8,1.72,pi,'Lack gul'),(17.8,1.72,pi,'Lack blå'),(-20.6,-1.1,0.,'Lack vit')):
    X, D, a = GATA.vid(GATA.nära(x,float(np.interp(x,GATA.p[:,0],GATA.p[:,1]))),o)
    saloon('Bilar på gatan',X,D,.06,1.45,a+k,m)
folk = [(*GATA.vid(GATA.nära(x,float(np.interp(x,GATA.p[:,0],GATA.p[:,1]))),o)[:2],.06,n) for x,o,n in ((-9.9,2.75,3),(-12.6,2.7,2),(-4.9,2.7,2),(5.6,2.7,2),(9.8,2.75,2),(15.2,2.7,2),(-17.6,2.7,2),(20.,2.7,3),(-6.6,-2.7,2),(7.6,-2.7,2),(-15.,-2.7,2),(16.6,-2.7,2))]
folk += [(-1.9,-33.8,.066,2),(1.1,-34.1,.066,3),(.25,-36.6,.066,2),(2.6,-32.9,.066,1)]
strollers('Folk på gatan',57,folk,KLÄDER,.5)

# --- The gardens below the street -------------------------------------------------------------------------------------
group('13  •  Trädgårdarna')


def häck(p, points, b=.34, h=.62, ton=(1,2,3), tät=105):
    """A clipped hedge of beech, with leaves on its top and its sides."""
    balk(p,[(x,d,-.05) for x,d in points],.84*b,.97*h+.05,'Buxbom')
    for (x,d),(X,D) in zip(points,points[1:]):
        l = hypot(X-x,D-d)
        u, v = (X-x)/l, (D-d)/l
        n = max(1,round(l))
        for i in range(n):                          # a metre at a time, each with its own place among the rows of leaves
            span = TreeSpan(x+u*l*(i+.5)/n,d+v*l*(i+.5)/n,0.,löv)
            for _ in range(round(l/n*tät)):
                s = l*(i+grön.random())/n
                if i in (0,n-1) and grön.random() < .16:                # the two ends
                    e = -1. if i == 0 else 1.
                    s, o, z, ut = l*(i > 0)+.02*e, grön.uniform(-.46,.46)*b, grön.uniform(.06,1.)*h, xyz(u*e,v*e,.3).normalized()
                elif grön.random() < .5:
                    o, z, ut = grön.uniform(-.5,.5)*b, h, xyz(0,0,1)
                else:
                    e = (-1. if u > 0 else 1.)*(1. if grön.random() < .8 else -1.)
                    o, z, ut = e*.46*b, grön.uniform(.06,1.)*h, xyz(-v*e,u*e,.35).normalized()
                q = xyz(x+u*s-v*o,d+v*s+u*o,z)
                a, k = grön.uniform(0.,tau), grön.uniform(.05,.085)
                t = xyz(cos(a),sin(a),grön.uniform(-.3,.6)).normalized()
                w = ut.cross(t)*k*.55
                löv.face([q-t*k*.5,q+w+ut*.02,q+t*k+ut*.03,q-w+ut*.02],grön.choice(ton))
            span.finish()


def staket(p, points, h=.52, m='Lack vit'):
    """A white picket fence."""
    for (x,d),(X,D) in zip(points,points[1:]):
        l, a = hypot(X-x,D-d), atan2(D-d,X-x)
        q = Bit(p,x,d,0.,a)
        for z in (.15,.38):
            q.block(l/2,.02,z,l,.025,.04,m)
        n = max(1,round(l/.135))
        for i in range(n+1):
            u = l*i/n
            if i%8 == 0:
                q.block(u,.05,h/2,.075,.06,h+.1,m)
            q.face([(u-.032,-.004,.04),(u+.032,-.004,.04),(u+.032,-.004,h-.05),(u,-.004,h),(u-.032,-.004,h-.05)],m)
            q.face([(u-.032,.004,h-.05),(u,.004,h),(u+.032,.004,h-.05),(u+.032,.004,.04),(u-.032,.004,.04)],m)


def planta(x, d, z, art, k=1.):
    """One vegetable: a rosette, a feathery tuft or a leafy bush."""
    n, ton, r, h = {'sallad':(7,(3,4,5),.1,.09), 'kål':(7,(8,8,2),.13,.13), 'beta':(6,(10,11,2),.09,.17), 'morot':(7,(2,3,3),.06,.2), 'böna':(6,(1,2,3),.1,.16)}[art]
    for i in range(n):
        a = 2.4*i+grön.uniform(-.3,.3)
        ut, s = xyz(cos(a),sin(a),0)*r*k*(1. if i < n-2 else .5), xyz(-sin(a),cos(a),0)*r*k*(.22 if art == 'morot' else .5)
        q = xyz(x,d,z)
        löv.face([q,q+ut*.62-s+upp*h*.6*k,q+ut+upp*h*k*grön.uniform(.8,1.2),q+ut*.62+s+upp*h*.6*k],grön.choice(ton))


def odling(p, x, d, a, w, l, rader, h=.16):
    """A raised bed with rows of vegetables along its length w."""
    q = Bit(p,x,d,0.,a)
    q.block(0,0,h/2-.02,w-.06,l-.06,h,'Jord')
    for s in (-1,1):
        q.block(0,s*l/2,h/2,w+.05,.045,h+.05,'Trä')
        q.block(s*w/2,0,h/2,.045,l-.05,h+.04,'Trä')
    span = TreeSpan(x,d,0.,löv)
    for j,art in enumerate(rader):
        v = ((j+.5)/len(rader)-.5)*(l-.16)
        n = round(w/{'sallad':.21,'kål':.27,'beta':.17,'morot':.12,'böna':.2}[art])
        for i in range(n):
            planta(*q.plats(((i+.5)/n-.5)*(w-.12)+grön.uniform(-.02,.02),v,h-.03),art)
    span.finish()


def bönstör(p, x, d, h=1.05, r=.26):
    """Beans on a wigwam of poles."""
    span = TreeSpan(x,d,0.,löv)
    for i in range(5):
        a = tau*i/5
        b, t = (x+r*cos(a),d+r*sin(a),0.), (x-.04*cos(a),d-.04*sin(a),h+.1)
        p.tube(b,t,.011,'Trä',n=4)
        for j in range(11):
            s = (j+.3)/11
            c = xyz(*(u+(v-u)*s for u,v in zip(b,t)))
            e, w = xyz(cos(2.4*j),sin(2.4*j),.2)*.085, xyz(-sin(2.4*j),cos(2.4*j),0)*.04
            löv.face([c-e*.3,c+e*.4-w,c+e,c+e*.4+w],grön.choice((1,2,3)))
    span.finish()


def perenner(x, d, a, w, l, sorter, n, z=.02):
    """A border in bloom: lupins, peonies, alliums and daisies over a floor of leaves."""
    for i in range(n):
        u, v = ((i+.5)/n-.5)*w+grön.uniform(-.09,.09), grön.uniform(-.5,.5)*l
        X, D = x+u*cos(a)-v*sin(a), d+u*sin(a)+v*cos(a)
        art = sorter[int(3.*(u/w+.5)*len(sorter)+.8*grön.random())%len(sorter)]
        bak = .5+v/l                                # the taller ones stand at the back
        span = TreeSpan(X,D,z,löv)
        for j in range(5):
            b = 2.4*j+i
            t, s = xyz(cos(b),sin(b),0)*.12, xyz(-sin(b),cos(b),0)*.035
            q = xyz(X,D,z)
            löv.face([q,q+t*.55-s+upp*.13,q+t+upp*grön.uniform(.12,.22),q+t*.55+s+upp*.13],grön.choice((1,2,3,8)))
        if art in ('lupin','riddar','rosa'):
            m, k = {'lupin':(16,17),'riddar':(17,18),'rosa':(13,14)}[art]
            for j in range(3):
                b = 2.1*j+i
                q = xyz(X+.07*cos(b),D+.07*sin(b),z+.1+.12*bak)
                klase(löv,q,grön.uniform(.24,.36)*(.9+.3*bak),.042,m,k)
        elif art in ('allium','pion','vit'):
            m = {'allium':(16,17),'pion':(13,14),'vit':(19,15)}[art]
            for j in range(3 if art != 'allium' else 2):
                b, r = 2.3*j+i, .062 if art != 'allium' else .072
                q = xyz(X+.08*cos(b),D+.08*sin(b),z+(.24 if art != 'allium' else .44)+.12*bak+.03*j)
                if art == 'allium':
                    löv.face([q-upp*.4-xyz(.006,0,0),q-upp*.4+xyz(.006,0,0),q+xyz(.006,0,0),q-xyz(.006,0,0)],1)
                ring = [q+xyz(cos(tau*c/5),sin(tau*c/5),0)*r for c in range(5)]
                for c in range(5):
                    löv.face([ring[c],ring[(c+1)%5],q+upp*r],m[c%2])
                    löv.face([ring[(c+1)%5],ring[c],q-upp*.7*r],m[0])
        span.finish()


def växthus(q, w=2.8, l=1.8, h=.92, r=.62, gavel=False):
    """A greenhouse: a low brick wall and a white frame. The panes towards the viewer are clear, so they are left out."""
    q.block(0,0,.02,w+.3,l+.3,.09,'Terrasten')
    for f,span,y,sida in sidor(q,w,l):
        dör = sida == (0 if gavel else 1)
        for s in (-1,1) if dör else (0,):
            u, b = (s*(span/4+.13),span/2-.26) if dör else (0.,span)
            k = .2 if sida%2 else 0.                # the walls meet at the corners without lying in each other
            u, b = (u-s*k/4,b-k/2) if dör else (u,b-k)
            f.block(u,-y+.05,.16,b,.1,.26,'Tegel')
            f.block(u-s*.02*(k > 0)*dör,-y+.05,.3,b+(.02 if not k else -.04 if dör else -.05),.14,.03,'Sten')
        n = round(span/.3)
        for i in range(n+1):
            u = (i/n-.5)*span
            if dör and abs(u) < .24 and 0 < i < n:
                continue
            f.block(u,-y+.03,(h+.3)/2,.045 if i%n == 0 else .026,.04,h-.3,'Lack vit')
        for z in (.62,h-.015):
            f.block(0,-y+.03,z,span+.02,.03,.03 if z < .7 else .05,'Lack vit')
        if sida == 2 or (gavel and sida == 1):      # the far walls carry glass
            yta(f,-span/2+.03,span/2-.03,.31,h,-y+.075,'Växtglas')
            f.face([(span/2-.03,-y+.07,.31),(-span/2+.03,-y+.07,.31),(-span/2+.03,-y+.07,h),(span/2-.03,-y+.07,h)],'Växtglas')
        if dör:
            for s in (-1,1):
                f.block(s*.24,-y+.02,.03+h/2,.05,.06,h,'Lack vit')
            f.block(.24+.21,-y-.2,.03+h/2,.03,.42,h-.06,'Växtglas')
    t = Bit(q,0,0,h,0. if not gavel else pi/2)
    a, b = (w/2,l/2) if not gavel else (l/2,w/2)    # half the ridge, half the span
    n = round(2*a/.3)
    for s in (-1,1):
        for i in range(n+1):
            u = (i/n-.5)*2*a
            t.tube((u,s*(b+.02),0),(u,0,r),.02 if i%n == 0 else .013,'Lack vit',n=4)
        t.tube((-a,s*.5*b,.5*r+.005),(a,s*.5*b,.5*r+.005),.011,'Lack vit',n=4)
    rätt(t,[(-a,b,0.),(a,b,0.),(a,.012,r-.015),(-a,.012,r-.015)],'Växtglas',(0,-1,-.5))       # glass on the far slope, seen from within
    rätt(t,[(-a,b,.006),(a,b,.006),(a,.012,r-.009),(-a,.012,r-.009)],'Växtglas',(0,1,.5))
    t.tube((-a-.03,0,r),(a+.03,0,r),.026,'Lack vit',n=5)
    for i in range(round(2*a/.12)):                 # cresting
        u = -a+.06+.12*i
        t.face([(u-.045,-.003,r+.02),(u+.045,-.003,r+.02),(u,-.003,r+.1)],'Lack vit')
        t.face([(u+.045,.003,r+.02),(u-.045,.003,r+.02),(u,.003,r+.1)],'Lack vit')
    for s in (-1,1):
        t.vertical(s*a,0,r,r+.2,.016,'Lack vit',.004,n=5)
        for u in (-.32*b,.32*b):
            t.tube((s*a,u,0),(s*a,u,r*(1-.32)),.012,'Lack vit',n=4)
    for s in (-1,1):                                # benches with pots and tall tomatoes inside
        u0, v0 = (0.,s*(l/2-.36)) if not gavel else (s*(w/2-.36),0.)
        L = (w if not gavel else l)-.5
        q.block(u0,v0,.42,L if not gavel else .42,.42 if not gavel else L,.04,'Trä')
        k = round(L/.34)
        for i in range(k):
            o = ((i+.5)/k-.5)*L
            u, v = (o,v0) if not gavel else (u0,o)
            lathe(q,u,v,[(.44,.07),(.57,.095),(.57,.08)],'Skorsten' if i%3 else 'Tegel',7)
            X, D, Z_ = q.plats(u,v,.6)
            span = TreeSpan(X,D,0.,löv)
            hög = .2+.1*((3*i+s)%3)
            for j in range(2):
                knippe(xyz(X,D,Z_+.04+hög*.55*j),.13,.11,((1,2,3,4),(1,2,3),(2,3,4))[(i+j)%3],6,.9)
            for j in range(5 if i%2 else 3):        # tomatoes, lemons and geraniums
                b_ = 2.4*j+i
                c = xyz(X+.12*cos(b_),D+.12*sin(b_)-.03,Z_+hög*grön.uniform(.2,.9))
                e = .03
                blom.face([c-xyz(e,0,0),c-upp*e,c+xyz(e,0,0),c+upp*e],(1,6,4,2)[(i+s)%4])
            span.finish()


def skjul(q, w=1.6, l=1.2, h=1.02, m='Falurött'):
    """A red garden shed with white corners."""
    q.block(0,0,h/2,w,l,h,m)
    for f,span,y,sida in sidor(q,w,l):
        for s in (-1,1):
            f.block(s*(span/2-.035),-y-.004,h/2,.09,.05,h,'Lack vit')
        for i in range(1,round(span/.16)):
            u = i*.16-span/2
            if abs(u) < span/2-.1:
                yta(f,u-.006,u+.006,.03,h-.03,-y-.005,'Mörk')
        if sida == 0:
            yta(f,-.52,-.08,.04,.8,-y-.012,'Lack vit')
            yta(f,-.48,-.12,.06,.76,-y-.018,'Lack grön')
            ruta(f,.32,-y-.006,.42,.36,.34,'Lack vit',2)
    sadel(q,l,w,h,.5,'Panna',m,.1,pi/2,vind='Lack vit')


def ljusslinga(p, a, b, n=9, sack=.24):
    """A string of small lamps between two points."""
    pt = [tuple(u+(v-u)*i/n for u,v in zip(a,b)) for i in range(n+1)]
    pt = [(x,d,z-sack*4*(i/n)*(1-i/n)) for i,(x,d,z) in enumerate(pt)]
    slang(p,pt,.006,'Järn',3)
    for x,d,z in pt[1:-1]:
        p.vertical(x,d,z-.075,z-.035,.012,'Lykta',.026,n=6)
        p.vertical(x,d,z-.035,z-.01,.026,'Lykta',.01,n=6)


def tvättlina(p, x, d, a, l=2.2):
    """Washing on a line."""
    q = Bit(p,x,d,0.,a)
    for s in (-1,1):
        q.vertical(s*l/2,0,0,1.08,.028,'Lack vit',n=6)
        q.block(s*l/2,0,1.06,.04,.46,.04,'Lack vit')
    for v in (-.2,.2):
        q.tube((-l/2,v,1.07),(l/2,v,1.07),.006,'Järn',n=3)
        u = -l/2+.14
        while u < l/2-.3:
            w, h, m = dice.choice(((.46,.5,'Duk vit'),(.3,.36,'Lack turkos'),(.5,.48,'Lack rosa'),(.26,.34,'Duk gul'),(.42,.5,'Duk blå'),(.24,.3,'Duk röd')))
            if u+w > l/2-.05:
                break
            n = 5
            for i in range(n):                      # cloth in soft folds
                f = [(u+w*(i+e)/n,v+.03*sin(2.2*(i+e)+u)*(1. if z < 1. else .2),z) for e,z in ((0,1.06-h),(1,1.06-h),(1,1.065),(0,1.065))]
                q.face(f,m)
                q.face([(a_,b_+.004,c) for a_,b_,c in f[::-1]],m)
            u += w+.08


def studsmatta(p, x, d, r=.92):
    """A trampoline inside its net posts, with a child on it."""
    lathe(p,x,d,[(.34,r),(.42,r),(.43,r-.14),(.36,r-.15)],'Lack blå',22,caps=False)
    lathe(p,x,d,[(.395,r-.13),(.396,0.)],'Mörk',22,caps=False)
    for i in range(6):
        a = tau*i/6
        p.vertical(x+(r-.05)*cos(a),d+(r-.05)*sin(a),0.,1.15,.018,'Stål',n=5)
        b = tau*(i+1)/6
        p.tube((x+(r-.05)*cos(a),d+(r-.05)*sin(a),1.13),(x+(r-.05)*cos(b),d+(r-.05)*sin(b),1.13),.014,'Stål',n=4)
    står(p,x+.1,d,.4,'e2ad55',.36)


def gungor(p, x, d, a):
    """Two swings below a beam, one of them in use."""
    q = Bit(p,x,d,0.,a)
    q.tube((-.8,0,1.24),(.8,0,1.24),.035,'Trä',n=6)
    for s in (-1,1):
        for t in (-1,1):
            q.tube((s*.86,t*.42,0.),(s*.76,0,1.27),.03,'Trä',n=5)
    for u,v,g in ((-.34,.36,True),(.36,-.05,False)):
        z = 1.24-sqrt(.92**2-v*v)
        for s in (-.1,.1):
            q.tube((u+s,0,1.24),(u+s,v,z),.008,'Järn',n=3)
        q.block(u,v,z,.26,.11,.025,'Lack röd')
        if g:
            sitter(q,u,v,z+.01,'e2ad55',.34)
            for s in (-.05,.05):
                q.tube((u+s,v-.02,z+.04),(u+s,v-.2,z+.02),.022,'39506a',n=4)


def villa(x, d, vrid, w, l, vägg, tak, *, form='valm', veranda='Lack vit', s=.92, namn='Villan', kupa=True):
    """A house in its garden, seen from the lawn side: bay windows, a glazed veranda and a balcony on its roof."""
    p = city_parts()
    q = Bit(p,x,d,0.,vrid)
    h = .2+2*s if form == 'valm' else .2+1.4*s
    q.block(0,0,h/2-.06,w,l,h+.12,vägg)
    rings(q,[rekt(w/2+o,l/2+o,h+z) for o,z in ((0.,-.17),(.05,-.14),(.09,-.09),(.09,-.04),(.16,.01))],'Vit',False)
    for f,span,y,sida in sidor(q,w,l):
        f.block(0,-y-.012,.08,span+.06,.06,.32,'Gråsten')
        m = 4 if sida%2 == 0 else 3
        for i in range(m):
            u = ((i+.5)/m-.5)*(span-.4)
            for j in range(2 if form == 'valm' else 1):
                if sida == 0 and i in (1,2) and j == 0:
                    continue
                ruta(f,u,-y,.2+j*s+.24,.44,.54,'Vit',2)
    g = Bit(q,0.,-l/2-.55)                          # the veranda
    g.block(0,.0,.12,2.3,1.16,.3,'Gråsten')
    g.block(0,0,.27+.36,2.2,1.06,.74,'Kaféglas')
    for f,span,y,sida in sidor(g,2.2,1.06):
        n = 7 if sida%2 == 0 else 5
        for i in range(n+1):
            f.block((i/n-.5)*span,-y-.012,.63,.045,.05,.78,veranda)
        for z in (.29,.76,1.):
            f.block(0,-y-.014,z,span+.04,.05,.05,veranda)
    g.block(0,.02,1.05,2.36,1.2,.07,veranda)
    if form == 'valm':
        for (a,b_),(c,e) in (((-1.12,-.54),(1.12,-.54)),((-1.12,-.54),(-1.12,.5)),((1.12,-.54),(1.12,.5))):
            g.tube((a,b_,1.44),(c,e,1.44),.022,veranda,n=4)
            n = round(hypot(c-a,e-b_)/.14)
            for i in range(n+1):
                g.vertical(a+(c-a)*i/n,b_+(e-b_)*i/n,1.08,1.44,.011,veranda,n=3)
        yta(q,-.42,.42,.2+s+.1,.2+s+.78,-l/2-.02,'Kaféglas')
        valm(q,w,l,h,1.3,tak,.16,brant=.85)
        topp = h+1.3
    else:
        sadel(q,l,w,h,1.55,tak,vägg,.14,pi/2,vind='Vit')
        for u in (-1.2,0.,1.2):
            takkupa(q,u,-l/2+.36,h+.24,.7,.56,1.2,'Vit',tak)
        topp = h+1.55
    skorsten(q,-.24*w,.1*l,topp-.6,topp+.4,'Kalk' if vägg != 'Puts vit' else 'Tegel')
    p.draw(namn,0,0,0)
    lampor.append((q.plats(0.,-l/2-1.35,.8),9.))
    return q


def gångstenar(p, points, steg=.36):
    """Stepping stones across a lawn."""
    L = Linje(points,.2)
    for s in np.arange(.1,L.lång,steg):
        x, d, a = L.vid(s,dice.uniform(-.05,.05))
        r, v = dice.uniform(.13,.17), dice.uniform(0.,tau)
        ring = [(x+r*k*cos(tau*i/7+v),d+r*k*sin(tau*i/7+v)) for i in range(7) for k in (dice.uniform(.85,1.12),)]
        rings(p,[[(u,w,.0) for u,w in ring],[(u,w,.03) for u,w in ring]],'Sten')


def höna(p, x, d, a, m='Lack vit'):
    q = Bit(p,x,d,0.,a)
    q.tube((-.09,0,.13),(.07,0,.14),.062,m,.055,6)
    q.tube((-.08,0,.15),(-.17,0,.24),.05,m,.012,5)
    q.tube((.06,0,.16),(.1,0,.27),.036,m,.03,5)
    q.tube((.1,0,.25),(.1,0,.31),.02,'Lack röd',.008,4)
    q.tube((.12,0,.25),(.17,0,.24),.014,'Lack gul',.003,4)
    for s in (-1,1):
        q.vertical(0,s*.03,0,.09,.008,'Lack gul',n=3)


# The left garden: a greenhouse, vegetables, apple trees and a red shed.
p = city_parts()
p.face([(x,d,.018) for x,d in ((-7.75,-54.1),(-2.15,-54.3),(-2.25,-49.2),(-7.55,-49.)) ],'Grus')
p.draw('Gravel',0,0,0)
p = city_parts()
gångstenar(p,[(-.85,-46.2),(-1.9,-46.),(-2.6,-47.1),(-2.75,-48.3),(-4.3,-48.95)])
gångstenar(p,[(-6.,-48.8),(-6.7,-47.6),(-7.,-46.2)])
gångstenar(p,[(1.95,-46.6),(2.9,-46.2),(3.5,-45.5)])
gångstenar(p,[(5.9,-45.2),(6.8,-45.9),(7.4,-46.)])
q = Bit(p,-9.25,-46.6,0.,.35)                       # the hen house and its hens
q.block(0,0,.36,.8,.56,.4,'Falurött')
for u in (-.32,.32):
    for v in (-.2,.2):
        q.block(u,v,.1,.05,.05,.2,'Trä')
sadel(q,.56,.8,.56,.26,'Panna mörk','Falurött',.06,pi/2,vind='Lack vit')
yta(q,-.12,.1,.2,.44,-.286,'Mörk')
q.tube((-.01,-.29,.2),(-.01,-.62,.02),.05,'Trä',n=4)
for x,d,a,m in ((-8.8,-47.3,.4,'Lack vit'),(-8.3,-46.8,2.6,'Hund'),(-9.4,-47.7,-.6,'Lack vit'),(-8.2,-47.8,1.5,'Lack vit'),(-7.8,-47.1,3.5,'Hund')):
    höna(p,x,d,a,m)
p.draw('Gångstenar och höns',0,0,0)
p = city_parts()
VH = (-4.55,-46.7,.1)
växthus(Bit(p,*VH[:2],0.,VH[2],1.12))
lampor.append(((VH[0]-.7,VH[1],1.05),18.))
lampor.append(((VH[0]+.8,VH[1],1.05),18.))
p.draw('Växthuset',0,0,0)
p = city_parts()
for x,d,a,w,l,rader in ((-6.2,-49.9,.05,2.3,.92,('kål','kål','sallad')),(-3.4,-50.1,.05,2.3,.92,('morot','beta','morot')),(-6.4,-51.5,.05,2.3,.92,('sallad','beta','sallad')),(-3.5,-51.7,.05,2.3,.92,('böna','sallad','kål')),
                        (-6.6,-53.2,.05,2.3,.92,('morot','kål','beta')),(-3.7,-53.4,.05,2.3,.92,('sallad','sallad','morot'))):
    odling(p,x,d,a,w,l,rader)
for x,d in ((-1.75,-49.9),(-1.7,-51.),(-1.6,-52.1)):
    bönstör(p,x,d)
skjul(Bit(p,-8.7,-49.4,0.,.22))
häck(p,[(-9.6,-41.35),(-6.,-41.75),(-1.05,-41.8)],.34,.56)
häck(p,[(-1.05,-41.8),(-.75,-45.),(-.35,-48.6),(.35,-53.),(1.05,-57.6)],.3,.5)
häck(p,[(-9.9,-41.4),(-10.1,-47.),(-10.4,-55.),(-10.6,-61.)],.34,.6)
x, d = -2.,-46.9                                   # the water butt, the barrow and the can
lathe(p,x,d,[(0.,.2),(.3,.24),(.52,.21)],'Lack grön',12)
lathe(p,x,d,[(.505,.19),(.506,0.)],'cool',12,caps=False)
q = Bit(p,-5.1,-48.65,0.,-.4)
rings(q,[rekt(.16,.12,.16),rekt(.27,.18,.33)],'Lack grön')
q.tube((-.3,-.02,.1),(-.3,.02,.1),.1,'Gummi',n=9)
for s in (-1,1):
    q.tube((-.3,s*.05,.1),(.5,s*.16,.3),.013,'Järn',n=4)
rabatt(*q.plats(0.,0.,.3),.18,(1,3,4),12)
står(p,-4.9,-50.95,0.,'3f6a8f',.52)                 # people at work and at the table
står(p,-7.7,-50.7,0.,'c9503f',.52)
q = Bit(p,-4.62,-50.9,.2,.2)
q.vertical(0,0,0.,.12,.05,'Lack gul',n=8)
q.tube((.04,0,.04),(.15,0,.13),.012,'Lack gul',n=4)
sitter(p,-2.55,-49.2,.02,'e2ad55',.42)
bord(p,-7.05,-45.1,.0,.3,3)
parasoll(p,-7.05,-45.1,.0,'Duk röd',.72,1.12)
p.draw('Köksträdgården',0,0,0)
for x,d,h,b,g in ((-8.7,-43.6,2.2,1.3,22),(-6.3,-43.1,1.9,1.3,20),(-2.2,-44.5,1.9,1.3,20),(-9.4,-52.4,2.1,1.25,20)):
    lövträd(x,d,0.,h,b,ÄPPLE,g+6,13,.62,.26)
perenner(-5.6,-55.1,.03,8.,.85,('lupin','pion','allium','vit','rosa'),74)
perenner(-1.5,-47.6,-1.43,3.8,.36,('pion','lupin','vit'),22)

# The right garden: a lawn with borders in bloom, a table under strings of lamps, swings and a smaller greenhouse.
p = city_parts()
q = Bit(p,7.6,-47.2,0.,-.22,1.1)
växthus(q,1.7,2.2,.92,.7,True)
lampor.append((q.plats(0.,-.3,1.),14.))
p.draw('Orangeriet',0,0,0)
p = city_parts()
staket(p,[(1.25,-41.75),(5.2,-41.35),(9.4,-40.9)])
staket(p,[(1.35,-41.9),(1.62,-45.7)])
staket(p,[(1.8,-46.85),(2.05,-48.8),(2.75,-53.),(3.4,-57.4)])
häck(p,[(9.7,-40.9),(9.9,-46.),(10.2,-55.),(10.4,-61.)],.34,.6)
for x,d,z in ((3.2,-43.6,1.35),(6.3,-43.3,1.35),(3.5,-46.4,1.35),(6.1,-46.3,1.35)):
    p.vertical(x,d,0.,z,.022,'Trä',n=5)
q = Bit(p,1.72,-46.3,0.,-1.46)                      # an arch of roses over the way in from the lane
for v in (-.2,.2):
    slang(q,[(-.52,v,0.),(-.52,v,1.),(-.4,v,1.24),(-.16,v,1.36),(.16,v,1.36),(.4,v,1.24),(.52,v,1.),(.52,v,0.)],.018,'Lack vit',4)
rosor([q.plats(u,-.05*(-1)**i,z) for i,(u,z) in enumerate([(-.52,t) for t in np.arange(.2,1.1,.2)]+[(-.44,1.2),(-.28,1.32),(-.1,1.38),(.1,1.38),(.28,1.32),(.44,1.2)]+[(.52,t) for t in np.arange(1.,.1,-.2)])],.17)
ljusslinga(p,(3.2,-43.6,1.34),(6.1,-46.3,1.34),11)
ljusslinga(p,(6.3,-43.3,1.34),(3.5,-46.4,1.34),11)
ljusslinga(p,(3.2,-43.6,1.34),(6.3,-43.3,1.34),9,.16)
lampor.append(((4.75,-44.95,1.12),30.))
lathe(p,4.75,-44.95,[(-.05,1.32),(.035,1.32),(.035,0.)],'Terrasten',26,caps=False)
q = Bit(p,4.75,-44.95,.035,.12)                     # a long table laid for coffee
q.block(0,0,.32,1.5,.6,.045,'Duk vit')
for u in (-.62,.62):
    q.block(u,0,.16,.07,.44,.3,'Trä')
for s in (-1,1):
    q.block(0,s*.5,.17,1.4,.2,.04,'Trä')
    for u in (-.5,.52):
        q.block(u,s*.5,.08,.05,.18,.16,'Trä')
    for i,u in enumerate((-.45,.0,.46)):
        if (i,s) != (1,-1):
            sitter(q,u,s*.5,.19,dice.choice(KLÄDER),.42)
for i in range(6):
    q.vertical(-.5+.2*i,.12*(-1)**i,.342,.4,.034,('Lack vit','Lack turkos','Lack röd')[i%3],n=7)
q.vertical(.05,0.,.342,.46,.05,'Lack blå',.035,n=8)
rabatt(*q.plats(.05,0.,.45),.09,(4,3,1),9)
gungor(p,4.1,-49.4,.2)
tvättlina(p,8.,-43.4,.12,2.3)
q = Bit(p,6.1,-50.3,0.,.3)                          # a sandpit
for s in (-1,1):
    q.block(0,s*.55,.06,1.2,.1,.14,'Trä')
    q.block(s*.55,0,.06,.1,1.,.13,'Trä')
q.block(0,0,.03,1.02,1.02,.08,'Grus')
lathe(q,.2,.1,[(.06,.16),(.24,.03)],'Grus',8)
sitter(q,-.18,-.1,.06,'c9503f',.3)
sitter(q,.12,-.3,.06,'e2ad55',.3)
hund(p,3.4,-47.6,0.,.4)
p.draw('Lusthagen',0,0,0)
for x,d,h,b,g in ((9.,-51.4,2.2,1.3,22),(2.6,-43.,1.7,1.2,18)):
    lövträd(x,d,0.,h,b,ÄPPLE,g+6,13,.62,.26)
for x,d,r in ((9.05,-42.2,.62),(6.9,-42.3,.5),(-10.9,-43.,.62)):
    buske(x,d,0.,r,SLY,3,(16,17))
perenner(5.9,-54.6,-.02,6.4,.85,('allium','rosa','vit','lupin','pion'),62)
perenner(2.6,-46.,-1.44,4.6,.42,('lupin','vit','rosa','riddar'),30)
perenner(6.3,-52.2,.05,3.6,.55,('pion','riddar','vit'),28)
for x,d,r,h,f in ((-8.9,-56.4,.7,.95,ROSA),(-7.6,-56.9,.66,.9,LILA),(9.,-56.2,.7,.95,LILA),(7.8,-56.7,.62,.9,ROSA),(10.6,-56.8,.7,1.,CERISE)):
    rododendron(x,d,r,h,f,z=0.)

# The lane, and the houses at both sides of the wide view.
p = city_parts()
for i,s in enumerate((6.,13.,20.4,26.6)):
    x, d, _ = GRÄND.vid(s,.86 if i%2 else -.86)
    stolpe(p,x,d,0.,1.4,56.)
for s,o,k,m,f in ((17.2,.2,0.,'Lack röd','eff0ea'),(24.4,-.2,pi,'Lack blå','c9503f')):
    x, d, v = GRÄND.vid(s,o)
    cykel(p,x,d,.03,v+k,m,f,1.42)
x, d, v = GRÄND.vid(21.,-.25)
barnvagn(p,x,d,.03,v,'5e7f63','8d5f86')
studsmatta(p,-12.4,-44.4)
tvättlina(p,12.9,-43.9,-.1,2.2)
häck(p,[(-20.4,-39.2),(-15.,-40.4),(-10.4,-41.2)],.34,.56)
häck(p,[(10.2,-40.9),(15.,-39.6),(20.4,-37.8)],.34,.56)
bord(p,14.6,-45.7,0.,.5,2)
parasoll(p,14.6,-45.7,0.,'Lack turkos',.7,1.1)
for x,d,a,m in ((-14.6,-43.4,.4,'c9503f'),(-15.2,-43.9,3.4,'3f6a8f')):
    springer(p,x,d,0.,m,a)
p.draw('Gränden',0,0,0)
strollers('Folk i gränden',77,[(*GRÄND.vid(s,o)[:2],.03,n) for s,o,n in ((14.6,-.2,2),(27.2,.1,2))],KLÄDER,.52)
villa(-14.6,-50.6,.1,4.6,3.6,'Tegel ljus','Panna',form='valm',namn='Tegelvillan')
villa(14.8,-50.,-.1,4.6,3.6,'Puts gul','Svartplåt',form='sadel',namn='Gula villan')
for x,d,h,b,t,g in ((-18.2,-45.4,3.,1.15,LIND,26),(18.6,-44.4,3.,1.15,BOK,26),(-11.4,-47.4,2.,1.25,ÄPPLE,20),(11.6,-46.2,2.1,1.25,ÄPPLE,20),(-19.6,-52.4,3.2,1.1,EK,26),(19.4,-51.,3.2,1.1,LIND,26)):
    lövträd(x,d,0.,h,b,t,g+8,12,.64,.28)
perenner(-14.4,-47.1,.1,4.2,.5,('rosa','lupin','vit','pion'),32)
perenner(14.7,-46.8,-.1,3.4,.5,('vit','allium','rosa','lupin'),28)
for x,d,rx,rd,n in ((-3.6,-44.2,2.2,1.4,60),(-8.4,-53.6,1.2,2.,50),(-1.1,-55.,.9,1.6,40),(3.4,-51.8,1.3,2.2,70),(7.4,-50.6,1.6,1.4,60),(5.6,-47.8,1.8,1.,50),(-13.6,-45.2,3.4,1.6,90),(13.4,-44.4,3.4,1.6,90),(-13.,-54.6,2.4,1.6,60),(13.,-54.4,2.4,1.6,60)):
    ängsblom(x,d,rx,rd,(3,3,2),n,0.)
planterat('Trädgårdarna')

# --- The harbour ------------------------------------------------------------------------------------------------------
group('14  •  Hamnen')
_rad = [(lens.see(0.,float(d),float(Z(d)))[1],float(d)) for d in np.arange(STRAND,114.,.25)][::-1]


def på_sundet(u, topp):
    """The point (x, d) on the water that appears at u and at this height in the frame."""
    d = float(np.interp(topp,*zip(*_rad)))
    return u/lens.scale(d,float(Z(d))), d


KÖLVATTEN = []                                      # moving boats: bow, course, length, half width and strength of the wake


def i_fart(x, d, a, L, b, kraft):
    KÖLVATTEN.append((x+L/2*cos(a),d+L/2*sin(a),a,L,b/2,kraft))
    return x, d, float(Z(d)), a


def skrov(q, L, B, fri, färg, rand, däck='Teak', akter=.72, botten='Mörk'):
    """A hull with its bow towards +u and the waterline at w = 0. fri is the height of the rail aft, amidships and at the bow."""
    bredd = lambda t: (1-((t+.1)/.61)**2.3)**.8 if t > -.1 else 1-(1-akter)*((-.1-t)/.4)**2
    räling = lambda t: fri[1]+(fri[2]-fri[1])*max(0.,t/.5)**2+(fri[0]-fri[1])*max(0.,(-.1-t)/.4)**2
    sida = []
    for t in (-.5,-.36,-.16,.08,.28,.42,.505):
        b, h = max(.012,bredd(t))*B/2, räling(t)
        sida.append([(t*L*g,b*k,w) for g,k,w in ((.93,.7,-.3*fri[1]),(.965,.9,.1*fri[1]),(.99,1.,.8*h),(1.,1.02,h))])
    for a,b in zip(sida,sida[1:]):
        for s in (-1,1):
            for j,m in enumerate((botten,färg,rand)):
                f = [(a[j][0],s*a[j][1],a[j][2]),(b[j][0],s*b[j][1],b[j][2]),(b[j+1][0],s*b[j+1][1],b[j+1][2]),(a[j+1][0],s*a[j+1][1],a[j+1][2])]
                q.face(f if s < 0 else f[::-1],m)
        q.face([(a[3][0],-.95*a[3][1],.93*a[3][2]),(b[3][0],-.95*b[3][1],.93*b[3][2]),(b[3][0],.95*b[3][1],.93*b[3][2]),(a[3][0],.95*a[3][1],.93*a[3][2])],däck)
    a = sida[0]
    for j,m in enumerate((botten,färg,rand)):
        q.face([(a[j][0],a[j][1],a[j][2]),(a[j][0],-a[j][1],a[j][2]),(a[j+1][0],-a[j+1][1],a[j+1][2]),(a[j+1][0],a[j+1][1],a[j+1][2])],m)


GNISTA, TOPPLJUS = bd._spark('ffc27a',4.).name, bd._spark('fff0cf',5.).name


def segel(q, hörn, buk, m, n=5):
    """A sail between tack, clew and head that bellies out sideways by buk."""
    a, b, c = (np.array(p,float) for p in hörn)
    rad = [[a+(b-a)*i/n*(1-j/n)+(c-a)*j/n+np.array((0.,buk*4*(i/n)*(1-i/n)*(1-j/n)**.7,0.)) for i in range(n+1)] for j in range(n)]
    for j in range(n):
        for i in range(n):
            f = [rad[j][i],rad[j][i+1]]+([rad[j+1][i+1],rad[j+1][i]] if j+1 < n else [c])
            f = [tuple(map(float,p)) for p in f]
            q.face(f,m)
            q.face([(u,v+.004,w) for u,v,w in f[::-1]],m)


def segelbåt(q, L=1.6, färg='Lack vit', duk='Duk vit', satt=True, lut=.12):
    """A yacht under full sail, or on its mooring with the sail furled."""
    H = 1.32*L
    skrov(q,L,.3*L,(.085*L,.075*L,.11*L),färg,'Lack vit' if färg != 'Lack vit' else 'Lack blå')
    rings(q,[[(.18*L,-.05*L,.07*L),(.18*L,.05*L,.07*L),(-.1*L,.08*L,.07*L),(-.1*L,-.08*L,.07*L)],[(.12*L,-.04*L,.13*L),(.12*L,.04*L,.13*L),(-.1*L,.065*L,.135*L),(-.1*L,-.065*L,.135*L)]],'Lack vit')
    topp = (.05*L,lut*H if satt else 0.,H)
    q.tube((.05*L,0,.08*L),topp,.0085*L+.004,'Lack vit',n=4)
    if satt:
        q.block(topp[0],topp[1],H+.02,.035,.035,.035,TOPPLJUS)
    if satt:
        k = lambda t: (.05*L,t*topp[1],.08*L+t*(H-.08*L))
        segel(q,[(.03*L,.0,.17*L),(-.4*L,.1*L,.19*L),(.03*L,k(.97)[1],k(.97)[2])],.05*L,duk)
        segel(q,[(.47*L,0,.12*L),(.0*L,.12*L,.17*L),(.07*L,k(.84)[1],k(.84)[2])],.06*L,'Duk vit')
        q.tube((.04*L,0,.165*L),(-.42*L,.105*L,.18*L),.01*L,'Teak',n=4)
        sitter(q,-.3*L,-.05*L,.07*L,dice.choice(KLÄDER),.2*L)
    else:
        q.tube((.05*L,0,.18*L),(-.38*L,0,.185*L),.022*L,dice.choice(('Duk blå','Duk vit','Duk röd','Duk blå')),n=5)
        q.tube((.49*L,0,.1*L),topp,.003*L+.002,'Stål',n=3)
        q.tube((-.48*L,0,.09*L),topp,.003*L+.002,'Stål',n=3)


def färja(q, L, band_='Lack blå'):
    """A white double-ended ferry: the same bow at both ends, cars on the lower deck, lounges above and a bridge in the middle."""
    B, k = .25*L, L/7.
    plan = lambda b, l, z: [(u*l,v*b,z) for u,v in ((-.5,-.14),(-.42,-.36),(-.3,-.49),(.3,-.49),(.42,-.36),(.5,-.14),(.5,.14),(.42,.36),(.3,.49),(-.3,.49),(-.42,.36),(-.5,.14))]
    rings(q,[plan(B*.86,L*.93,-.2*k),plan(B*.94,L*.965,.1*k)],'Mörk')
    rings(q,[plan(B*.94,L*.965,.1*k),plan(B*.985,L*.985,.3*k)],band_,False)
    rings(q,[plan(B*.985,L*.985,.3*k),plan(B,L,.78*k),plan(B,.985*L,.8*k)],'Lack vit',False)
    q.face(plan(B,.985*L,.8*k),'Brygga')
    for f,s in ((q,1),(Bit(q,0,0,0,pi),-1)):
        for i in range(15):                         # openings of the car deck
            u = (i-7)*.27*k
            yta(f,u-.09*k,u+.09*k,.44*k,.6*k,-.49*B-.006,'Mörk' if i%3 else 'smoke')
        f.block(.462*L,0,.56*k,.06*k,.36*k,.44*k,'Stål')
    for z,l,b in ((.8,.8,.92),(1.14,.72,.9)):       # two decks of lounges
        rings(q,[plan(B*b,L*l,z*k),plan(B*b,L*l,(z+.32)*k)],'Lack vit',False)
        rings(q,[plan(B*(b+.05),L*(l+.02),(z+.31)*k),plan(B*(b+.05),L*(l+.02),(z+.35)*k)],'Lack vit')
        for f in (q,Bit(q,0,0,0,pi)):
            n = round(l*L/(.24*k)*.62)
            for i in range(n):
                u = (i-(n-1)/2)*.24*k
                yta(f,u-.09*k,u+.09*k,(z+.1)*k,(z+.23)*k,-.49*B*b-.006*k,'Fönster' if i%4 else 'cool')
    q.block(0,0,1.62*k,.72*k,1.04*B,.26*k,'Lack vit')           # the bridge spans the ship
    for f,span,ut,sida in sidor(q,.72*k,1.04*B):
        yta(f,-span/2+.05*k,span/2-.05*k,1.6*k,1.71*k,-ut-.006*k,'cool')
    q.block(0,0,1.77*k,.8*k,1.1*B,.04*k,'Lack vit')
    for s in (-1,1):
        rings(q,[rekt(.17*k,.13*k,1.49*k,s*1.1*k,0),rekt(.13*k,.1*k,2.*k,s*1.1*k,0)],band_)
        q.vertical(s*.2*k,0,1.78*k,2.35*k,.02*k,'Lack vit',.01*k,n=5)
        for u in (-1.75,1.75):                      # rafts and boats
            q.tube(((u-.2)*k,s*.44*B,1.56*k),((u+.2)*k,s*.44*B,1.56*k),.075*k,'Lack orange',n=7)
    q.tube((.2*k,0,2.18*k),(-.2*k,0,2.18*k),.012*k,'Lack vit',n=4)
    for i in range(9):                              # lamps along the decks
        for s in (-1,1):
            q.block((i-4)*.6*k,s*.49*B,1.13*k,.05*k,.04*k,.05*k,GNISTA)
    q.block(0,0,2.37*k,.05*k,.05*k,.05*k,TOPPLJUS)


def snipa(q, L=.9, m='Lack vit', kapell='Lack blå'):
    skrov(q,L,.34*L,(.14*L,.12*L,.19*L),m,'Lack vit','Teak',.5)
    rings(q,[rekt(.16*L,.11*L,.1*L,.02*L),rekt(.1*L,.09*L,.27*L,-.02*L)],kapell)


p, mur = city_parts(), city_parts()
for (x,d),(X,D) in zip(KAJ,KAJ[1:]):                # the quay wall and its coping
    if abs(x) > 60. and abs(X) > 60.:
        continue
    mur.face([(X,D,VATTEN-1.1),(x,d,VATTEN-1.1),(x,d,NERE+.02),(X,D,NERE+.02)],'Kajmur')
    a = atan2(D-d,X-x)
    n = max(1,round(hypot(X-x,D-d)/.95))
    for i in range(n):
        t = (i+.5)/n
        if syns(x+(X-x)*t,d+(D-d)*t,2.):
            Bit(p,x+(X-x)*t+.13*sin(a),d+(D-d)*t-.13*cos(a),NERE,a).block(0,0,.035,hypot(X-x,D-d)/n-.03,.36,.13,'Sten')
mur.draw('Kajmurar',0,0,0)
PIR = Linje([(19.,46.6),(18.4,51.),(15.4,54.4),(11.,55.6),(7.2,54.9)],.5)          # the breakwater of the marina
väg = PIR.väg(steg=.5)
for i,(x,d,a) in enumerate(väg):
    for o in (-.62,-.2,.24,.64):
        r = dice.uniform(.2,.34)*(1.15 if abs(o) > .4 else 1.)
        X, D, v = x-sin(a)*o+dice.uniform(-.1,.1), d+cos(a)*o+dice.uniform(-.1,.1), dice.uniform(0.,tau)
        rings(p,[[(X+r*w*cos(tau*j/7+v)*k,D+r*w*sin(tau*j/7+v)*k,VATTEN+z*r+.12*(abs(o) < .4)) for j in range(7) for k in (dice.uniform(.82,1.1),)] for z,w in ((-1.4,1.),(.1,1.),(.62,.66))],'Fjällsten')
x, d, _ = PIR.vid(PIR.lång-.3)
lathe(p,x,d,[(VATTEN-.2,.36),(VATTEN+.42,.34),(VATTEN+.44,.2),(VATTEN+1.36,.14),(VATTEN+1.38,.2),(VATTEN+1.44,.2)],'Lack grön',10)
lathe(p,x,d,[(VATTEN+1.44,.09),(VATTEN+1.62,.09)],'Lykta',8)
lathe(p,x,d,[(VATTEN+1.62,.13),(VATTEN+1.78,.02)],'Lack grön',8)
lampor.append(((x,d-.5,VATTEN+1.6),6.))
for k,(x,d0,d1) in enumerate(((8.4,40.4,51.),(11.4,40.,52.4),(14.4,39.8,52.),(17.2,39.6,49.6))):       # jetties and moored yachts
    p.block(x,(d0+d1)/2,VATTEN+.12,.34,d1-d0,.1,'Brygga')
    for i in range(int((d1-d0-.4)/.92)):
        for s in (-1,1):
            if dice.random() < .86:
                L = dice.uniform(1.,1.42)
                q = Bit(p,x+s*(.26+L/2),d0+.6+.92*i+dice.uniform(-.06,.06),VATTEN,0. if s < 0 else pi)
                if dice.random() < .8:
                    segelbåt(q,L,dice.choice(('Lack vit','Lack vit','Lack blå','Lack vit','Lack röd')),satt=False)
                else:
                    snipa(q,.8*L,'Lack vit',dice.choice(('Lack blå','Lack vit','Mahogny')))
p.draw('Marinan',0,0,0)
p = city_parts()
färja(Bit(p,-20.8,50.6,VATTEN,pi/2-.04),6.4)        # one ferry lies in its berth
for s in (-1,1):
    p.block(-20.8+s*1.35,45.6,NERE+.5,.16,.16,2.,'Lack vit')
p.block(-20.8,45.6,NERE+1.5,2.9,.2,.16,'Lack vit')
p.block(-20.8,45.4,NERE+.03,2.1,2.2,.1,'Stål')
p.draw('Färjan vid kaj',0,0,0)
p = city_parts()
for u,topp,a,L in ((-4.85,.4455,pi-.16,3.75),(-10.6,.4275,pi-.1,2.7)):       # two on their way across
    x, d = på_sundet(u,topp)
    färja(Bit(p,*i_fart(x,d,a,L,.25*L,.95)),L)
for u,topp,a,L,färg,duk in ((3.35,.4585,.5,1.5,'Lack vit','Duk vit'),(4.75,.4375,2.7,1.2,'Lack blå','Duk vit'),(8.35,.4335,.3,1.15,'Lack vit','Duk röd'),(7.1,.4525,2.5,1.4,'Lack vit','Duk vit'),(-7.9,.4655,.35,1.5,'Lack röd','Duk vit'),
                         (-8.4,.4405,2.9,1.2,'Lack vit','Duk vit'),(12.3,.4555,.4,1.45,'Lack blå','Duk vit'),(14.6,.4385,2.6,1.2,'Lack vit','Duk gul'),(18.4,.452,.2,1.4,'Lack vit','Duk vit'),(20.6,.4325,2.8,1.1,'Lack vit','Duk vit'),
                         (10.4,.4275,2.9,1.,'Lack vit','Duk vit'),(-13.4,.4535,.3,1.4,'Lack vit','Duk röd'),(-16.6,.4365,2.8,1.2,'Lack blå','Duk vit'),(-20.4,.446,.4,1.3,'Lack vit','Duk vit')):
    x, d = på_sundet(u,topp)
    segelbåt(Bit(p,*i_fart(x,d,a,L,.3*L,.42)),L,färg,duk)
for u,topp,a,L in ((2.9,.476,2.9,1.),(15.8,.4665,.4,1.05),(-11.8,.4745,2.6,1.),(9.9,.4465,.1,.9)):
    x, d = på_sundet(u,topp)
    snipa(Bit(p,*i_fart(x,d,a,L,.34*L,.8)),L)
p.draw('Båtar på sundet',0,0,0)
p = city_parts()                                    # the piers: cars and lorries that wait for the ferry, and lamps
for x0,n in ((-16.7,3),(-26.4,2)):
    for i in range(n):
        for j in range(8):
            x, d = x0+.62*i, 45.7+1.12*j
            if dice.random() < .24:
                continue
            m = dice.choice(('Lack vit','Lack röd','Lack blå','Stål','Lack turkos','Svartplåt','Lack gul'))
            if n == 2:                              # lorries
                if j%2:
                    p.block(x,d,NERE+.34,.42,1.5,.46,m)
                    p.block(x,d-.95,NERE+.27,.38,.3,.4,'Lack vit')
                continue
            p.block(x,d,NERE+.14,.36,.84,.17,m)
            p.block(x,d+.04,NERE+.27,.31,.46,.12,'cool')
for x,d in ((-15.,47.),(-15.,50.6),(-15.,54.),(-24.7,47.),(-24.7,51.),(-24.7,55.),(-10.,45.5),(-4.6,45.8),(1.6,46.),(12.,37.6),(20.6,45.4),(26.,45.2)):
    stolpe(p,x,d,NERE,1.5,16. if x in (-15.,1.6,12.,20.6) and d < 48. else 0.)
p.draw('Kajerna',0,0,0)
x, d = på_sundet(12.9,.4232)
bd.put(bd.ship(5.2,'cargo',hull='2d4f73'),'Lastfartyget',x,d,float(Z(d)),pi-.08,haze=.16)
KÖLVATTEN.append((x-2.6,d,pi-.08,5.2,.4,.5))

# --- The lower town ---------------------------------------------------------------------------------------------------
group('15  •  Nedre staden')
stad = bd.City('Nedre staden',253,near=15.,far=46.,top=lens.see(0.,46.,NERE)[1],level=NERE,turn=.16,shrink=.72,cell=(7.8,6.2),storey=.54,pitch=.38,street=.5,haze=(.03,.13),start=7.5)
TORGET = [(-3.4,13.),(-5.6,27.),(-8.6,46.)]
stad.avenue(TORGET,2.9,trees=False)


def spira(q, u, v, z, r, h, m='Koppar', n=8):
    """A pointed cap with a small knob."""
    lathe(q,u,v,[(z-.04,r*1.18),(z,r*1.18),(z+.16*h,.78*r),(z+.94*h,.05*r+.008)],m,n,pi/n)
    lathe(q,u,v,[(z+.92*h,.02),(z+.95*h,.05),(z+.98*h,.02),(z+1.12*h,.006)],'Guld',6)


def rådhuset():
    """The town hall: red-brown brick, gables and turrets with pointed copper caps, and the clock tower at the corner."""
    b = city_parts()
    w, l, h = 5.2,3.5,2.75
    b.block(0,0,h/2-.2,w,l,h+.4,'Tegel mörk')
    b.block(0,0,.14,w+.1,l+.1,.5,'Gråsten')
    for z in (.98,1.86,h-.05):
        b.block(0,0,z,w+.06,l+.06,.06,'Ljussten')
    valm(b,w,l,h,1.35,'Panna mörk',.1,brant=.6)
    for f,span,ut,sida in sidor(b,w,l):
        k = 9 if sida%2 == 0 else 6
        for i in range(k):
            u = ((i+.5)/k-.5)*(span-.5)
            for z,s in ((.42,.4),(1.12,.56),(2.,.5)):
                arch(f,u,-ut-.012,z-.04,.34,s+.08,.12,'Ljussten',4)
                arch(f,u,-ut-.02,z,.26,s,.09,dice.choice(RUTOR),4)
        for s in (-1,1) if sida%2 == 0 else (0,):   # gables with steps
            for j,(a,z) in enumerate(((.72,.34),(.5,.68),(.28,1.02),(.1,1.3))):
                f.block(s*1.45,-ut+.08,h+z-.17-.02*j,2*a,.26,.31,'Tegel mörk')
                f.block(s*1.45,-ut+.08,h+z+.02-.02*j,2*a+.06,.32,.05,'Ljussten')
            arch(f,s*1.45,-ut-.06,h+.12,.34,.52,.16,'Fönster',5)
    for u,v in ((-1,-1),(-1,1),(1,1)):              # turrets at the corners
        lathe(b,u*w/2,v*l/2,[(-.3,.36),(h+.5,.36),(h+.52,.42),(h+.62,.42)],'Tegel mörk',10)
        spira(b,u*w/2,v*l/2,h+.62,.38,1.25,n=10)
    q, t = Bit(b,w/2-.55,-l/2+.45), .64             # the clock tower
    rings(q,[rekt(t+.05,t+.05,-.3),rekt(t,t,.5),rekt(t,t,6.1)],'Tegel mörk',False)
    for z in (2.9,4.55,6.06):
        rings(q,[rekt(t+o,t+o,z+h_) for o,h_ in ((0,0),(.06,.02),(.06,.09),(0,.11))],'Ljussten',False)
    for f,span,ut,sida in sidor(q,2*t,2*t):
        f.tube((0,-t-.05,5.34),(0,-t+.02,5.34),.46,'Ljussten',n=20)
        f.tube((0,-t-.065,5.34),(0,-t-.02,5.34),.38,'Mörk',n=20)
        f.tube((0,-t-.075,5.34),(.2,-t-.075,5.5),.02,'Guld',n=4)
        f.tube((0,-t-.075,5.34),(-.05,-t-.075,5.64),.02,'Guld',n=4)
        for i in range(12):
            f.block(.32*sin(tau*i/12),-t-.07,5.34+.32*cos(tau*i/12),.035,.012,.035,'Guld')
        for z,s in ((.9,.6),(1.9,.7),(3.3,.85)):
            for u in (-.26,.26):
                arch(f,u,-t-.016,z,.22,s,.1,'cool',4)
    rings(q,[rekt(t+.16,t+.16,6.16),rekt(t+.16,t+.16,6.5)],'Tegel mörk')
    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
        lathe(q,u*(t+.1),v*(t+.1),[(6.,.14),(6.2,.2),(6.78,.2)],'Tegel mörk',8)
        spira(q,u*(t+.1),v*(t+.1),6.78,.2,.8)
    rings(q,[rekt(t-.02,t-.02,6.48),rekt(t-.06,t-.06,6.86),rekt(.4,.4,7.3),rekt(.05,.05,9.05)],'Koppar',False)
    lathe(q,0,0,[(9.,.03),(9.06,.09),(9.14,.09),(9.2,.02),(9.5,.008)],'Guld',8)
    return b


def mariakyrkan():
    """The church in the lower town: a brick nave and a broad tower between stepped gables."""
    b = city_parts()
    b.block(0,0,.75,4.,1.9,1.9,'Tegel ljus')
    sadel(b,1.9,4.,1.7,1.35,'Panna','Tegel ljus',.06,pi/2,vind='Sten')
    for f in (b,Bit(b,0,0,0,pi)):
        for i in range(5):
            arch(f,(i-2)*.76,-.966,.35,.3,1.05,.2,'cool',5)
            f.block((i-1.5)*.76,-1.02,.6,.14,.2,1.5,'Tegel ljus')
    q = Bit(b,-2.6,0.)
    q.block(0,0,1.9,1.7,1.7,4.2,'Tegel ljus')
    sadel(q,1.7,1.5,4.,1.,'Panna mörk',None,.0,0.,vind='Sten')
    for s in (-1,1):
        for j,a in enumerate((.85,.68,.5,.32,.15)):
            q.block(0,s*.76,4.+.24*j+.1,2*a,.22,.236,'Tegel ljus')
            q.block(0,s*.76,4.+.24*j+.25,2*a+.05,.25,.04,'Sten')
    for f,span,ut,sida in sidor(q,1.7,1.7):
        for z,h in ((2.7,.8),(1.3,.7)):
            for u in (-.36,.36):
                arch(f,u,-ut-.012,z,.24,h,.14,'smoke',5)
    return b


def stationen():
    """The station and ferry terminal: long bands of windows, a glazed hall under a curved roof and an office block."""
    b = city_parts()
    for u,w,l,h in ((-2.2,5.6,2.6,1.7),(3.4,2.4,2.4,3.3)):
        b.block(u,0,h/2-.2,w,l,h+.4,'Betong')
        for j in range(round((h-.2)/.5)):
            b.block(u,0,.42+.5*j,w+.05,l+.05,.22,'cool')
            b.block(u,0,.42+.5*j+.16,w+.09,l+.09,.05,'Vit')
        b.block(u,0,h+.05,w+.12,l+.12,.12,'Vit')
    n = 10                                          # the hall
    for i in range(n):
        a, c = pi*i/n, pi*(i+1)/n
        f = [(1.4-1.1*cos(t),v,1.1+1.05*sin(t)) for v,t in ((-1.5,a),(-1.5,c),(1.5,c),(1.5,a))]
        rätt(b,f,'Kaféglas' if i%2 else 'Koppar',(-cos((a+c)/2),0,sin((a+c)/2)))
        b.face([(1.4,-1.5,1.1),(1.4-1.1*cos(c),-1.5,1.1+1.05*sin(c)),(1.4-1.1*cos(a),-1.5,1.1+1.05*sin(a))][::-1],'Kaféglas')
    b.block(1.4,0,.45,2.2,3.,1.3,'Kaféglas')
    for i in range(7):
        b.block(1.4+(i-3)*.33,-1.51,.5,.05,.04,1.5,'Vit')
    return b


def kulturhuset():
    """The white cultural centre: long halls side by side, each under a roof that swells like a sail."""
    b = city_parts()
    for k,(u,w,l,z0,z1) in enumerate(((-2.3,1.3,3.,.95,1.9),(-.98,1.3,3.4,1.05,2.2),(.34,1.3,3.7,1.1,2.45),(1.66,1.3,3.3,1.,2.1),(2.9,1.1,2.7,.85,1.65))):
        n = 7
        prof = [(-l/2+l*i/n,z0+(z1-z0)*sin(pi*.5*(i/n)**.8)+.1*sin(pi*i/n)) for i in range(n+1)]
        a, c = u-w/2+.03, u+w/2-.03
        b.face([(a,v,z) for v,z in [(l/2,-.3),(-l/2,-.3)]+prof],'Puts vit')
        b.face([(c,v,z) for v,z in ([(l/2,-.3),(-l/2,-.3)]+prof)[::-1]],'Puts vit')
        b.face([(a,-l/2,-.3),(c,-l/2,-.3),(c,-l/2,z0),(a,-l/2,z0)],'Puts vit')
        b.face([(c,l/2,-.3),(a,l/2,-.3),(a,l/2,prof[-1][1]),(c,l/2,prof[-1][1])],'Kaféglas')
        for (v,z),(V,Z_) in zip(prof,prof[1:]):     # the sail, with a lip on both sides and a strip of glass beside it
            b.face([(a+.02,v,z+.05),(c+.04,v,z+.05),(c+.04,V,Z_+.05),(a+.02,V,Z_+.05)],'Segeltak')
            b.face([(a-.1,v,z-.02),(a+.02,v,z-.02),(a+.02,V,Z_-.02),(a-.1,V,Z_-.02)],'cool')
            for x,s in ((a+.02,-1),(c+.04,1)):
                rätt(b,[(x,v,z-.1),(x,V,Z_-.1),(x,V,Z_+.05),(x,v,z+.05)],'Lack vit',(s,0,0))
        b.face([(a+.02,-l/2-.04,z0-.1),(c+.04,-l/2-.04,z0-.1),(c+.04,-l/2-.04,z0+.05),(a+.02,-l/2-.04,z0+.05)],'Lack vit')
        b.face([(a+.02,-l/2-.04,z0+.05),(c+.04,-l/2-.04,z0+.05),(c+.04,-l/2,z0+.052),(a+.02,-l/2,z0+.052)],'Lack vit')
        for i in range(3):
            yta(b,u+(i-1)*.36-.13,u+(i-1)*.36+.13,.12,.72,-l/2-.012,'Kaféglas' if (i+k)%3 else 'cool')
    return b


def lägenheter(w, l, n, vägg='Puts vit'):
    """A block of flats by the marina: white decks, glass and balconies."""
    b = city_parts()
    b.block(0,0,.25*n+.1,w,l,.5*n+.6,vägg)
    for j in range(n):
        for f,span,ut,sida in sidor(b,w,l):
            m = round(span/.42)
            for i in range(m):
                u = ((i+.5)/m-.5)*span
                yta(f,u-.15,u+.15,.12+.5*j,.44+.5*j,-ut-.012,dice.choice(('cool','cool','Fönster','smoke')))
            if sida in (0,2):
                f.block(-.1*w,-ut-.17,.5*j+.52,.62*w,.32,.04,'Lack vit')
                f.block(-.1*w,-ut-.345,.5*j+.62,.61*w,.02,.18,'cool')
    b.block(0,0,.5*n+.42,w+.12,l+.12,.07,'Svartplåt')
    b.block(.1*w,.05*l,.5*n+.62,.6*w,.6*l,.4,'cool')
    b.block(.1*w,.05*l,.5*n+.84,.68*w,.7*l,.06,'Vit')
    return b


stad.put(rådhuset(),-9.1,26.4,.14,name='Rådhuset',haze=.035,flood=.3,clear=.5)
stad.put(mariakyrkan(),-18.4,26.6,.3,name='Mariakyrkan',haze=.05,flood=.25,clear=.5)
stad.put(stationen(),-21.6,38.4,.06,name='Stationen',haze=.08,flood=.12,clear=.4)
stad.put(kulturhuset(),7.2,32.8,-.14,name='Kulturhuset',haze=.05,flood=.3,clear=.6,scale=1.18)
for x,d,w,l,n,a,vägg in ((21.4,41.8,2.5,2.,5,.1,'Puts vit'),(24.6,41.,2.5,2.,6,.05,'Tegel gul'),(27.8,40.2,2.6,2.,5,.12,'Puts vit'),(31.,39.2,2.5,2.,6,.1,'Tegel ljus'),(14.4,34.,3.,1.9,4,.04,'Puts vit'),(18.4,33.4,2.8,1.9,5,.08,'Puts ljusgul')):
    stad.put(lägenheter(w,l,n,vägg),x,d,a,name='Bostäder vid hamnen',haze=.08,clear=.35)


def kvarter(x, d):
    if 2.4 < x < 11.6 and d > 23.:                  # open ground in front of the cultural centre
        return 'park' if d < 28. else 'square'
    if x > 3. and d > 27.:
        return ('park','square','park','quarter')[int(7.3*x+3.1*d)%4]
    if x < -16. and d > 40.:
        return 'square'
    return ('old','quarter','quarter','quarter','old','park')[int(3.7*abs(x)+5.3*d)%6]


stad.fill(kvarter,where=lambda x,d: d > KANT(x)+6.6 and bool(inne(LANDET,x,d+1.4)) and bool(inne(LANDET,x-1.3,d)) and bool(inne(LANDET,x+1.3,d)),fit=True,
          walls=('f1ebde','e9cf98','c2694c','ecdfc0','d7d3ca','a9503c'),roofs=('9c4e38','5a5f68','8a4a3a','4d5563','b0593f'),trees=('3f5f33','557a3c','6d8c48','35543a'),floors=(3,4,4,5),roof=('gable','hip','mansard','gable'),
          old=('gable','gabled','gable'),lit=.32,lamps=0,rise=.55)


# --- The far shore ----------------------------------------------------------------------------------------------------
group('16  •  Helsingør')
bd.hills('Nordsjælland',[(-31,.08),(-25,.1),(-20,.16),(-16,.22),(-12,.34),(-9,.46),(-6,.42),(-3,.55),(1,.5),(4,.4),(7,.48),(10,.66),(13,.6),(16,.44),(19,.36),(22,.22),(26,.12),(31,.06)],d=119.,foot=KUST-.0008,haze=.24,detail=.8,seed=31,canopy=.14,mist=0.,woods=('3b5c3b','789153'),lights=70)
bd.hills('Skogarna bakom',[(-31,.2),(-24,.4),(-17,.5),(-12,.8),(-7,.72),(-2,.9),(4,.76),(9,1.02),(14,.84),(19,.7),(24,.42),(31,.2)],d=146.,foot=KUST-.0008,haze=.44,detail=.7,seed=9,canopy=.09,mist=0.,woods=('44664a','7e9767'))
bd.hills('Höjderna',[(-31,.55),(-22,.9),(-14,1.28),(-7,1.12),(0,1.3),(6,1.1),(12,1.4),(18,1.16),(25,.8),(31,.5)],d=176.,foot=KUST-.0008,haze=.62,detail=.5,seed=5,canopy=.04,mist=.02)


def helsingör():
    """The roofs of the town on the far shore, with its church and the halls of the old yard. Painted."""
    b, rng = city_parts(), Random(1231)
    d = 115.4
    k = lens.scale(d,lens.at(0.,KUST,d)[1])
    def hus(u, h0, w, h, vägg, tak, rygg=.6):
        x, z = lens.at(u,KUST-.0004-h0/44.7,d+2.*h0)
        w, h = w/k, h/k
        b.block(x,d+2.*h0,z+h/2-.2,w,.6*w,h+.4,vägg)
        rings(b,[rekt(w/2+.02,.3*w+.02,z+h,x,d+2.*h0),rekt(w/2+.02,.02,z+h+rygg*h,x,d+2.*h0)],tak)
        if rng.random() < .55:
            yta(b,x-.06,x+.05,z+.25*h,z+.25*h+.12,d+2.*h0-.3*w-.02,GNISTA)
    for h0,n,u0,u1 in ((.26,34,-8.6,2.6),(.15,46,-9.6,3.2),(.04,60,-10.6,3.6)):
        for i in range(n):
            u = u0+(u1-u0)*(i+rng.uniform(.1,.9))/n
            hus(u,h0+rng.uniform(-.02,.03),rng.uniform(.13,.24),rng.uniform(.08,.14),rng.choice(('ece3d0','e2c48e','b4614a','f3eee2','cf8d6c','d9d3c6')),rng.choice(('a4523c','8f4636','b56347','6a6e76')))
    for u,w,h in ((2.15,.62,.17),(2.85,.7,.2)):     # the yard
        hus(u,.03,w,h,'c98a6c','8b9298',.3)
    for u,h0,w,h in ((-5.3,.2,.13,.42),(-7.7,.2,.11,.26)):       # the spires
        hus(u+.17,h0,.34,.16,'b4614a','8f4636',.8)
        x, z = lens.at(u,KUST-.0004-h0/44.7,d+.3)
        b.block(x,d+.3,z+h/2/k,w/k,w/k,h/k,'b4614a')
        lathe(b,x,d+.3,[(z+h/k,.62*w/k),(z+1.95*h/k,.01)],'6fa38f',6)
    for i in range(44):                             # trees between the houses
        u, h0 = rng.uniform(-11.,3.8), rng.choice((.0,.12,.24))
        x, z = lens.at(u,KUST-.0004-h0/44.7,d-.2)
        r = rng.uniform(.05,.1)/k
        lathe(b,x,d-.2,[(z-.1,.6*r),(z+.7*r,r),(z+1.5*r,.8*r),(z+2.1*r,.2*r)],rng.choice(('4a6b41','5f8049','3d5c3a')),7)
    bd.put(b,'Helsingør',0.,0.,0.,haze=.27,paint=True)


def kronborg():
    """The castle on its point: four ranges of pale stone round a court, copper roofs, slim spires and green ramparts."""
    b = city_parts()
    w, l, t, h, r = 5.,4.2,1.05,1.12,.78            # the ranges
    rings(b,[[(u*k,v*k,z) for u,v in ((-3.9,-1.9),(-2.4,-3.3),(2.6,-3.4),(4.,-1.7),(3.9,1.9),(2.4,3.2),(-2.6,3.2),(-4.,1.7))] for k,z in ((1.06,-.5),(1.,.06),(.97,.1))],'b98d72')
    rings(b,[[(u*k,v*k,z) for u,v in ((-3.9,-1.9),(-2.4,-3.3),(2.6,-3.4),(4.,-1.7),(3.9,1.9),(2.4,3.2),(-2.6,3.2),(-4.,1.7))] for k,z in ((.975,.1),(.86,.36),(.8,.37))],'7f9a55')
    q = Bit(b,0,.1,.34)
    rings(q,[rekt(w/2,l/2,-.1),rekt(w/2,l/2,h)],'Slottssten',False)
    rings(q,[rekt(w/2-t,l/2-t,h),rekt(w/2-t,l/2-t,0.)],'Slottssten',False)
    rings(q,[rekt(w/2+.05,l/2+.05,h-.02),rekt(w/2-t/2,l/2-t/2,h+r),rekt(w/2-t-.05,l/2-t-.05,h-.02)],'Koppar',False)
    for f,span,ut,sida in sidor(q,w,l):
        n = 13 if sida%2 == 0 else 11
        for i in range(n):
            u = ((i+.5)/n-.5)*(span-.3)
            for z,s in ((.2,.2),(.58,.26)):
                yta(f,u-.06,u+.06,z,z+s,-ut-.01,'Fönster' if (3*i+sida)%5 == 0 else 'smoke')
        for u in (-.32*span,0.,.32*span):           # gabled dormers
            f.face([(u-.24,-ut-.03,h-.05),(u+.24,-ut-.03,h-.05),(u+.24,-ut-.03,h+.22),(u,-ut-.03,h+.62),(u-.24,-ut-.03,h+.22)],'Slottssten')
            for s in (-1,1):
                rätt(f,[(u+s*.26,-ut-.05,h+.2),(u,-ut-.05,h+.64),(u,-ut+.5,h+.64),(u+s*.26,-ut+.2,h+.2)],'Kopparfals',(s,0,1))
            yta(f,u-.05,u+.05,h+.06,h+.28,-ut-.036,'smoke')
    def spira_(u, v, a, z0, z1, topp, n=8, lanterna=True):
        """A tower of width 2a with its spire."""
        rings(q,[rekt(a,a,0.,u,v),rekt(a,a,z0,u,v)],'Slottssten',False)
        rings(q,[rekt(a+.04,a+.04,z0-.02,u,v),rekt(a+.04,a+.04,z0+.04,u,v)],'Slottssten')
        for f in (Bit(q,u,v),Bit(q,u,v,0.,pi/2),Bit(q,u,v,0.,-pi/2)):
            yta(f,-.3*a,.3*a,z0-.4,z0-.12,-a-.01,'smoke')
        lathe(q,u,v,[(z0+.02,1.25*a),(z0+.1,1.2*a),(z0+.24,.6*a)],'Koppar',n,pi/n)
        if lanterna:
            lathe(q,u,v,[(z0+.2,.5*a),(z1-.1,.5*a)],'Mörk',n,pi/n)
            lathe(q,u,v,[(z1-.12,.78*a),(z1-.04,.78*a),(z1+.12,.36*a),(topp,.012)],'Koppar',n,pi/n)
        else:
            lathe(q,u,v,[(z0+.2,.62*a),(z1,.3*a),(topp,.012)],'Koppar',n,pi/n)
    spira_(-1.45,-.95,.24,2.45,2.9,4.35)            # the slim trumpeter's tower
    spira_(-w/2+.42,l/2-.42,.5,2.2,2.62,3.2)        # the great square one
    spira_(w/2-.3,-l/2+.3,.34,1.7,2.05,2.95)
    spira_(-w/2+.3,-l/2+.3,.34,1.6,1.95,2.8)
    spira_(.95,l/2-.5,.27,2.1,2.5,3.55)
    return b


surface('Slottssten','e9dfca',.8,texture=('cdbfa4',(2.2,2.4,2.8),.012))
d = 100.
x = 5.2/lens.scale(d,float(Z(d)))
bd.put(kronborg(),'Kronborg',x,d,float(Z(d))+.02,.24,haze=.12,flood=.55)
helsingör()

# --- The sound --------------------------------------------------------------------------------------------------------
group('09  •  Öresund')


def lokal(g, vrid=0., sträck=(1.,1.,1.)):
    """Positions in the axes of the view, turned by vrid and stretched."""
    at = g.node('VectorRotate',g.node('NewGeometry').outputs['Position'],None,None,yaw+vrid,rotation_type='Z_AXIS').outputs[0]
    return g.node('VectorMath',at,sträck,operation='MULTIPLY').outputs[0]


def skum(x, d):
    """Where the wakes foam."""
    f = np.zeros_like(x)
    for X,D,a,L,b,kraft in KÖLVATTEN:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        efter = np.maximum(e-L,0.)
        bog = np.exp(-((t-b-.2*np.maximum(e,0.))/(.1+.03*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.3*L))*(e > 0)
        akter = .9*np.exp(-(t/(.8*b+.05*efter))**2)*np.exp(-efter/(1.7*L))*(e > .97*L)
        f = np.maximum(f,kraft*np.maximum(bog,akter))
    return f


def sundet():
    """The sound as one sheet up to the far shore: lanes of wind, white crests, wakes and the path of the low sun."""
    g = bd._Graph(material('Fjord'))
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,v in (('Roughness',.13),('Metallic',.25),('Specular IOR Level',.38)):
        g.bs.inputs[slot].default_value = v
    ramp = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('154a6b'), color('2d7394')
    fält = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
    g.set(g.bs.inputs['Base Color'],g.blend(fält('Vind'),g.bs.inputs['Base Color'].links[0].from_socket,color('7fb2c8')))
    korn = lambda s, lo, hi: g.node('MapRange',g.node('TexNoise',lokal(g,.12,s),None,1.,2.6,.55).outputs[0],lo,hi,0.,1.).outputs[0]
    sol = g.math('ADD',g.math('MULTIPLY',fält('Kväll'),g.daily(dict(day=0.,evening=1.25,dusk=.14,night=0.,dawn=0.))),g.math('MULTIPLY',fält('Morgon'),g.daily(dict(day=0.,evening=0.,dusk=0.,night=0.,dawn=.85))))
    g.set(g.bs.inputs['Emission Color'],color('ffc98a'))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',sol,korn((1.7,3.4,1.),.48,.66)))
    vitt = g.math('MAXIMUM',g.math('MULTIPLY',fält('Skum'),korn((4.2,6.,1.),.2,.6)),g.math('MULTIPLY',korn((.85,3.6,1.),.665,.72),g.math('MULTIPLY',korn((.12,.2,1.),.42,.6),.62)))
    g.nt.links.new(g.node('MixShader',vitt,g.bs.outputs[0],g.node('BsdfDiffuse',color('f0f8f8')).outputs[0]).outputs[0],g.nt.nodes['Material Output'].inputs['Surface'])
    dyp = [36.+.45*j for j in range(54)]
    while dyp[-1] < 114.:
        dyp.append(min(114.,dyp[-1]+.42+.011*(dyp[-1]-60.)))
    ob, x, d, z = nät('Öresund',np.arange(-64.,64.1,.55),np.array(dyp),lambda x,d: Z(d)+.012*np.sin(.8*x+3.3*d+.7*np.sin(.75*x+.68*d))+.007*np.cos(.95*x-5.2*d),
                      lambda x,d: ~inne(LANDET,x,d-.35)&syns(x,d,3.),'Fjord')
    k = np.array([lens.scale(float(v),float(Z(v))) for v in dyp])
    u, bort = x*np.interp(d,dyp,k), np.clip((d-46.)/60.,0.,1.)
    stig = {n: np.exp(-((u-w)/(.85+.02*np.maximum(0.,114.-d)))**2)*np.clip((d-40.)/20.,0.,1.) for n,w in (('Kväll',sunset),('Morgon',sunrise))}
    märk(ob,Skum=np.clip(skum(x,d),0.,1.),Vind=np.clip((.08+.3*bort)*(.5+.5*np.sin(.42*d+.9*np.sin(.11*x+.4)+.07*x)*np.cos(.23*d-.05*x+1.))+.12*bort,0.,.6),**stig)


sundet()

# --- Flags and lamps --------------------------------------------------------------------------------------------------
group('20  •  Ljus')


def flagga(x, d, z, w, vrid=.2):
    """The Swedish flag in a light wind. It moves in the app. (x, d, z) is the top of its hoist."""
    us, vs = (0.,.104,.208,.3125,.4375,.55,.66,.775,.89,1.), (0.,.133,.267,.4,.6,.733,.867,1.)
    b = city_parts()
    points = [(w*u,.1*w*u*sin(6.4*u+.5*v),-.625*w*v-.1*w*u*u) for u in us for v in vs]
    for ton in ('Flagg blå','Flagg gul'):
        faces = [(i*8+j,i*8+j+1,i*8+j+9,i*8+j+8) for i in range(9) for j in range(7) if (i == 3 or j == 3) == (ton == 'Flagg gul')]
        used = sorted({k for quad in faces for k in quad})
        b.add([points[k] for k in used],[tuple(used.index(k) for k in quad) for quad in faces],ton)
    b.draw('Svenska flaggan',x,d,z,vrid)['breeze'] = 1.


def mås(p, x, d, z, a, k=1., lyft=.12):
    """A gull on the wing."""
    q = Bit(p,x,d,z,a,k)
    q.tube((-.15,0,0),(.09,0,.015),.02,'Lack vit',.042,6)
    q.tube((.09,0,.015),(.17,0,.02),.04,'Lack vit',.018,6)
    q.tube((.17,0,.02),(.22,0,.01),.012,'Lack gul',.004,4)
    for s in (-1,1):
        for (a0,a1),m in (((0.,.6),'Lack vit'),((.6,.88),'Stål'),((.88,1.),'Mörk')):
            f = []
            for t,e in ((a0,1),(a1,1),(a1,-1),(a0,-1)):
                b = .075*(1-.75*t**2)
                f.append((.03-.16*max(0.,t-.45)+e*b,s*(.03+.42*t),lyft*sin(pi*min(1.,t*1.15))+.02))
            q.face(f if s < 0 else f[::-1],m)
            q.face([(u,v,w-.006) for u,v,w in (f[::-1] if s < 0 else f)],m)


p = city_parts()
for x,d,z,a,k,l in ((-6.6,2.,8.3,.5,1.15,.16),(-7.9,5.,7.2,.2,1.05,.04),(-5.2,-4.,9.6,.9,1.2,.1),(4.6,3.,6.1,2.7,1.05,.15),(9.4,-2.,7.1,2.3,1.15,.05),(-13.4,4.,6.4,.4,1.1,.14),(14.2,2.,6.8,2.8,1.1,.1),(-15.2,8.,5.2,.1,1.05,.05)):
    mås(p,x,d,z,a,k,l)
p.draw('Måsar',0,0,0)
for x,d,z,w in flaggor:
    flagga(x+.02,d,z,w)
for (x,d,z),watt in lampor:
    lamp('Lykta',xyz(x,d,z),watt,.1,'ffc47c').visible_glossy = False

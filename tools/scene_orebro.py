"""Örebro. The castle on its islet in the Svartån, seen across the river from the park on the south bank.

The camera looks along a bearing of 14 degrees (north-north-east): x points to 104, d to 14. The streets, the bridges and the walls of the
castle are drawn at about 350 degrees, 24 to the left of the view. The castle therefore turns its south-western corner towards us, its west
front to the evening sun, which belongs on the left, and its south front with the gate to the park. From left to right as on the map: the
station (347 degrees, moved in from beyond the left edge), the castle (14) and the water tower Svampen (19).

Drawn from research notes and from memory, without photographs or a map. The notes give the positions, the four round towers, the four ranges
round a court, light stone below dark blue caps with slender finials, the crossing of the river and the 58 metres of Svampen, which is drawn
about half as tall again as it looks from here. The turn of the castle, its gables, windows and gate, the weir, the street bridge on the left
and the small one on the right, the openings of all bridges, the station building and the colours of the houses are unchecked. The park with
its tulips, the café, the jetty and the boathouse are invented.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, target = 15., 4.6
lean = radians(pitch)
aim_camera(xyz(0.,-focus*cos(lean),target+focus*sin(lean)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts, city_paving
from civic import arch, archivolt, lathe, rings, saloon, strollers
from hillside import TreeSpan, color, foliage, key, moments

dice, lens = Random(1265), bd.Lens()
GATA = radians(24.)                                 # the turn of the streets and of the castle
SLOTT = (-1.3,6.)                                   # the middle of the castle
B, D, R = 7.5,9.2,1.26                              # between the middles of its towers, across and deep, and their radius
VATTEN, HOLME = -.62,.3                             # the river below the weir and the ground of the islet. The town lies at 0

# --- Materials --------------------------------------------------------------------------------------------------------
for name,tone,shade in (
        ('Vit','f7f4ea','dfd9ca'), ('Puts vit','f1ecdf','d6cdba'), ('Puts gul','efd291','d2ae69'), ('Puts ljusgul','f3e2b8','d9c08c'), ('Puts grå','d2cfc7','b3afa5'), ('Puts terrakotta','d1906b','ad6f4e'),
        ('Puts rosa','e6bfa9','c89a83'), ('Puts grön','cdd3b4','a9b08c'), ('Grus','dfcfae','c4ad85'), ('Trä','94714c','694c33'), ('Brygga','b9a78c','8d7c64'), ('Asfalt','8d8b87','767470'),
        ('Sten','cfc8ba','a69e90'), ('Jord','57452f','3f3224'), ('Ljussten','ede6d6','d2c9b5'), ('Tulpanblad','5f8549','3b5a33'), ('Skorsten','cfc3ae','a69a86'), ('Fjällsten','8f897f','68635c'),
        ('Buxbom','4c6f38','32502a')):
    surface(name,tone,.82,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,shade,rad in (('Kajmur','a59d90','797266',.17), ('Tegel','a9503c','7f3a2e',.105)):
    city_bond(surface(name,tone,.82,texture=(shade,(1.4,1.6,1.9),.012)),course=rad)
city_paving(surface('Gatsten','bdb4a5',.82,texture=('9c9385',(2.2,2.4,2.8),.01)),.62,.36,GATA)
city_paving(surface('Terrasten','d9cfbc',.8,texture=('bdb29d',(2.2,2.4,2.8),.01)),.7,.46,.1)
for name,tone,shade in (('Panna','b4553a','843d29'), ('Panna mörk','8a4a39','5f3027')):
    city_pantiles(name,tone,shade,rib=.12,course=.09)
for name,tone,rough,metal in (
        ('Järn','2f3639',.45,.35), ('Stål','a3adb1',.4,.35), ('Takblå','34466b',.42,.35), ('Falsblå','4f6490',.42,.35), ('Takskiffer','343c4c',.46,.3), ('Falsskiffer','4d576a',.46,.3), ('Svartplåt','44474e',.45,.3), ('Rödplåt','8d4034',.5,.2),
        ('Koppar','74ad9b',.5,.2), ('Guld','f0bd55',.3,.7), ('Mörk','2c2a2b',.9,0.),
        ('Lack vit','fbfaf5',.32,.03), ('Lack blå','2c5a90',.38,.05), ('Lack röd','c23a2c',.38,.05), ('Lack grön','2f6f5a',.4,.05), ('Lack gul','eebb3a',.4,.05), ('Lack turkos','2f9fa8',.4,.05),
        ('Lack orange','e2762c',.4,.05), ('Mahogny','8b4b2b',.32,.05), ('Teak','c39a68',.7,0.), ('Duk vit','fbf6ea',.7,0.), ('Duk röd','cc4a3c',.7,0.), ('Duk gul','efc04c',.7,0.),
        ('Flagg blå','1f63a8',.7,0.), ('Flagg gul','fecb1f',.7,0.), ('Näver','ece7dc',.7,0.), ('Hud','d9a27c',.7,0.), ('Gummi','26282b',.8,0.), ('And brun','8a6a4c',.8,0.), ('And grå','b9b2a4',.8,0.),
        ('And grön','2f6b4a',.4,.1), ('Näbb','e0a13a',.6,0.)):
    surface(name,tone,rough,metal)


def lokal(g, vrid=0., sträck=(1.,1.,1.)):
    """Positions in the axes of the view, turned by vrid and stretched."""
    at = g.node('VectorRotate',g.node('NewGeometry').outputs['Position'],None,None,yaw+vrid,rotation_type='Z_AXIS').outputs[0]
    return g.node('VectorMath',at,sträck,operation='MULTIPLY').outputs[0]


def murverk(name, tone, shade, b=.36, h=.145, runt=None, fog='f1e9da'):
    """Coursed rubble with wandering joints. runt is the radius of a tower, whose courses run round the axis of the object."""
    g = bd._Graph(surface(name,tone,.86,texture=(shade,(1.9,2.1,2.5),.014)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    u = g.math('MULTIPLY',g.math('ARCTAN2',q[1],q[0]),runt) if runt else g.math('ADD',q[0],q[1])
    at = g.node('CombineXYZ',u,q[2]).outputs[0]
    at = g.node('VectorMath',at,g.node('VectorMath',g.node('TexNoise',at,None,2.6,2.).outputs[1],(.07,.05,0.),operation='MULTIPLY').outputs[0],operation='ADD').outputs[0]
    sten = g.node('TexBrick',at,color('ffffff'),color('c3b39c'),color('a89d8b'),1.,.011,.5,-.1,b,h,squash=.62,squash_frequency=2)
    ton = g.blend(.8,g.bs.inputs['Base Color'].links[0].from_socket,sten.outputs[0],'MULTIPLY')
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',sten.outputs[1],.5),ton,color(fog)))
    bump = g.node('Bump')
    bump.invert = True
    bump.inputs['Distance'].default_value, bump.inputs['Strength'].default_value = .02,.5
    g.nt.links.new(sten.outputs[1],bump.inputs['Height'])
    g.nt.links.new(g.bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


def strålkastare(name, höjd, styrka):
    """Floodlight at night, brightest at the foot of a wall. Roofs and floors stay dark."""
    g = bd._Graph(material(name))
    base = g.bs.inputs['Base Color'].links[0].from_socket
    upp_ = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs[2]
    plan = g.math('ABSOLUTE',g.node('SeparateXYZ',g.node('NewGeometry').outputs['True Normal']).outputs[2])
    ljus = g.math('MULTIPLY',g.node('MapRange',upp_,0.,höjd,1.3,.42).outputs[0],g.math('SUBTRACT',1.,g.math('MULTIPLY',plan,1.6),clamp=True))
    g.set(g.bs.inputs['Emission Color'],g.blend(1.,base,color('ffb873'),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',ljus,g.daily(dict(day=0.,evening=.03,dusk=.42*styrka,night=.55*styrka,dawn=.05))))


murverk('Slottssten','e0d8c8','c3b8a4')
murverk('Tornsten','e0d8c8','c3b8a4',runt=R)
for name in ('Slottssten','Tornsten','Ljussten'):
    strålkastare(name,6.,1.)


def brädor(name, tone, shade, bredd):
    """Upright boards, drawn by the shader round every corner."""
    g = bd._Graph(surface(name,tone,.8,texture=(shade,(1.7,1.9,2.4),.01)))
    q = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    t = g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',g.math('ADD',q[0],q[1]),bredd)),.5))
    g.set(g.bs.inputs['Base Color'],g.blend(g.node('MapRange',t,.36,.5,0.,.62).outputs[0],g.bs.inputs['Base Color'].links[0].from_socket,color(shade,.45)))


brädor('Falu','ab3a2a','87301f',.14)
brädor('Panel vit','f6f2e6','ded7c6',.16)


def glöd(name, tone, glas=None, **styrka):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,tone,.6 if glas is None else .22,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',styrka[m],f)


glöd('Fönster','ffb765','5b6a70',day=.03,evening=.3,dusk=.75,night=.85,dawn=.26)
glöd('Kaféglas','ffbd72','6d7c80',day=.04,evening=.38,dusk=.9,night=1.05,dawn=.3)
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
    """A smooth line through (x, d) points. A shore has the land on its left."""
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

    def väg(self, s0=0., s1=None, steg=.6):
        s1 = self.lång if s1 is None else s1
        return [self.vid(s) for s in np.linspace(s0,s1,max(2,round(abs(s1-s0)/steg)))]

    def in_(self, x, d):
        """The distance from the line, positive on its left."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        ut = []
        for part in np.array_split(q,max(1,len(q)//3000)):
            r = part[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            rest = r-t[:,:,None]*b
            far = np.hypot(rest[:,:,0],rest[:,:,1])
            k, i = far.argmin(1), np.arange(len(part))
            ut.append(far[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
        ut = np.concatenate(ut)
        return float(ut[0]) if np.ndim(x) == 0 else ut.reshape(np.shape(x))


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


def sadel(q, w, l, h, resning, tak, vägg=None, ut=.07, vrid=0., u=0., v=0., vind='Vit'):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Bit(q,u,v,h,vrid)
    a, b, k = w/2, l/2, 2*resning/w
    for t in (-1,1):
        r.face([(t*(a+ut),-t*(b+ut),-k*ut),(t*(a+ut),t*(b+ut),-k*ut),(0,t*(b+ut),resning),(0,-t*(b+ut),resning)],tak)
        r.face([(t*(a+ut),-t*(b+ut),-k*ut-.05),(0,-t*(b+ut),resning-.05),(0,t*(b+ut),resning-.05),(t*(a+ut),t*(b+ut),-k*ut-.05)],vind)
        if vägg:
            r.face([(t*a,t*b,0),(-t*a,t*b,0),(0,t*b,resning)],vägg)
        for e in (-1,1):                            # barge boards
            y = e*(b+ut)
            f = [(t*(a+ut),y,-k*ut-.07),(0,y,resning-.07),(0,y,resning+.012),(t*(a+ut),y,-k*ut+.012)]
            r.face(f[::-1] if t*e < 0 else f,vind)


def valm(q, w, l, h, resning, tak, ut=.1, u=0., v=0., brant=1.):
    """A hipped roof over a body of w x l. brant below 1 makes its ends steeper."""
    a, b = w/2, l/2
    e, f = (max(.03,a-brant*b),.03) if w > l else (.03,max(.03,b-brant*a))
    rings(q,[rekt(a+ut,b+ut,h-.05,u,v),rekt(a+ut,b+ut,h,u,v),rekt(e,f,h+resning,u,v)],tak)


def fals(q, a, b, h, m, bred=.02):
    """A standing seam from the eave a to the ridge b, h high."""
    u, v = b[1]-a[1], a[0]-b[0]
    l = hypot(u,v) or 1.
    u, v = u/l*bred, v/l*bred
    for s in (-1,1):
        e = [(a[0]+s*u,a[1]+s*v,a[2]),(b[0]+s*u,b[1]+s*v,b[2]),(b[0],b[1],b[2]+h),(a[0],a[1],a[2]+h)]
        q.face(e if s > 0 else e[::-1],m)


def slang(q, points, r, m, n=6):
    for a,b in zip(points,points[1:]):
        q.tube(a,b,r,m,n=n)


# --- Small things -----------------------------------------------------------------------------------------------------
def sitter(q, u, v, z, m, h=.4):
    """Someone who sits, from the hips up."""
    q.vertical(u,v,z,z+.38*h,.12*h,m,.14*h,n=6)
    q.vertical(u,v,z+.38*h,z+.6*h,.075*h,'Hud',.09*h,n=6)
    q.vertical(u,v,z+.55*h,z+.68*h,.105*h,dice.choice(HÅR),.06*h,n=6)


def står(q, u, v, z, m, h=.38, steg=.045):
    for s in (-1,1):
        q.tube((u+s*steg*h,v+s*.05*h,z),(u,v+s*.045*h,z+.46*h),.055*h,dice.choice(('293445','443b3a','4a595f')),n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,m,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'Hud',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,dice.choice(HÅR),.06*h,n=6)


def parasoll(p, x, d, z, m, r=.5, h=.8):
    p.tube((x,d,z),(x,d,z+h),.015,'Vit',n=4)
    kant = [(x+r*cos(tau*i/8),d+r*sin(tau*i/8),z+h-.13) for i in range(8)]
    for i in range(8):
        t = m if i%2 else 'Duk vit'
        p.face([kant[i],kant[(i+1)%8],(x,d,z+h+.05)],t)
        p.face([kant[(i+1)%8],kant[i],(x,d,z+h+.035)],t)


def bord(p, x, d, z, vrid, gäster=2):
    q = Bit(p,x,d,z,vrid)
    q.vertical(0,0,0.,.2,.016,'Järn',n=5)
    q.vertical(0,0,.2,.22,.17,'Vit',n=9)
    for i in range(4 if gäster > 2 else 2):
        a = tau*i/(4 if gäster > 2 else 2)
        q.block(.28*cos(a),.28*sin(a),.08,.11,.11,.16,'Trä')
        if i < gäster:
            sitter(q,.27*cos(a),.27*sin(a),.16,dice.choice(KLÄDER))


def bänk(p, x, d, z, vrid, gäster=0):
    q = Bit(p,x,d,z,vrid)
    for u in (-.26,.26):
        q.block(u,0,.07,.045,.19,.18,'Järn')
    q.block(0,0,.17,.72,.2,.03,'Trä')
    q.block(0,.11,.29,.72,.03,.14,'Trä')
    for i in range(gäster):
        sitter(q,-.16+.3*i,-.01,.18,dice.choice(KLÄDER))


def stolpe(p, x, d, z, h=1.25, watt=0.):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.06,z+.16,.05,'Järn',.03,n=6)
    p.vertical(x,d,z+.16,z+h,.022,'Järn',n=5)
    lathe(p,x,d,[(z+h,.045),(z+h+.16,.08)],'Lykta',6,pi/6)
    lathe(p,x,d,[(z+h+.16,.1),(z+h+.24,.012)],'Järn',6,pi/6)
    if watt:
        lampor.append(((x,d,z+h-.08),watt))


def cykel(p, x, d, z, a, m, förare=None, k=1.15):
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
    q = Bit(p,x,d,z,a)
    for u in (-.1,.1):
        for s in (-1,1):
            q.tube((u,s*.075,.055),(u,s*.09,.055),.055,'Gummi',n=8)
    rings(q,[rekt(.11,.065,.13),rekt(.155,.085,.25)],m)
    rings(q,[[(.155,-.086,.25),(.155,.086,.25),(.02,.086,.25),(.02,-.086,.25)],[(.12,-.07,.37),(.12,.07,.37),(.03,.07,.4),(.03,-.07,.4)]],m)
    q.tube((-.14,0,.22),(-.26,0,.3),.012,'Järn',n=4)
    står(q,-.36,0,0.,förälder,.4)
    q.tube((-.34,.03,.27),(-.25,.02,.3),.016,förälder,n=4)


# --- Lie of the land --------------------------------------------------------------------------------------------------
group('09  •  Svartån')
stad = bd.City('Örebro',1265,near=14.,far=96.,top=.411,level=-.03,turn=GATA,shrink=.36,cell=(8.4,6.6),storey=.42,pitch=.32,street=.5,haze=(.03,.44),paint=72.,start=14.)
_d = np.linspace(-120.,130.,2501)
_z = np.array([stad.base(float(d)) for d in _d])+.03
_r = np.array([lens.reach(float(d)) for d in _d])
Z = lambda d: float(np.interp(d,_d,_z))             # the level of the streets
slott = Bit(None,*SLOTT,HOLME,GATA)
S = lambda u, v=0.: slott.plats(u,v)[:2]            # a point beside the castle, in its own axes
SYD = Linje([(60.,24.),(42.,13.),(30.,6.5),(22.,1.5),(16.,-3.),(11.,-8.4),(7.6,-12.7),(3.6,-16.6),(-1.4,-19.),(-6.6,-18.9),(-9.7,-16.7),(-11.3,-13.9),(-13.6,-12.3),(-17.6,-12.),(-26.,-12.),(-40.,-14.),(-60.,-18.)],.4)
NORR = Linje([(-60.,2.),(-40.,3.),(-28.,4.4),(-20.,6.4),(-14.4,10.),(-9.4,14.6),(-3.4,17.6),(3.6,18.4),(10.,17.2),(15.,16.6),(21.,18.4),(28.,21.8),(40.,28.),(60.,39.)],.4)
_a, _b = B/2+R+2.2, D/2+R+2.1
HOLM = Linje([S(_a*np.sign(cos(t))*abs(cos(t))**.55,_b*np.sign(sin(t))*abs(sin(t))**.55) for t in np.linspace(0.,tau,49)],.4)
DAMM = (-10.6,-15.4), (-6.4,-1.4)                   # the weir, from the south bank to the islet
ÖVRE = .26                                          # how much higher the river stands above it
_t = atan2(DAMM[1][1]-DAMM[0][1],DAMM[1][0]-DAMM[0][0])
FALL = Linje([(DAMM[0][0]-14*cos(_t),DAMM[0][1]-14*sin(_t)),(DAMM[1][0]+6*cos(_t),DAMM[1][1]+6*sin(_t))],.5)


def syns(x, d, mer=2.):
    """Within the widest view of all tabs."""
    return np.abs(x) < np.interp(d,_d,_r)+mer


def älv(x, d):
    """The level of the river. North of the islet it drops where the castle hides it."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    uppe = np.where(d < 7.,FALL.in_(x,d) > 0.,1-mjuk((x+3.)/5.))
    return VATTEN+ÖVRE*uppe+np.minimum(0.,np.interp(d,_d,_z))


def mark(x, d):
    """The park on the south bank: a lawn with soft hollows that slopes down to the river."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    s = SYD.in_(x,d)
    z = np.interp(s,(-1.6,-.5,0.,.5,1.1,2.),(-1.6,-.84,-.66,-.32,-.06,0.))-.05*(.5+.5*np.sin(.33*x+.21*d))*mjuk((s-3.)/4.)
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
    """A lawn with lighter mown stripes, clover and a wet, bare edge. The attributes say what lies where."""
    g = bd._Graph(surface(name,'86a24e',.88))
    bar, våt = (g.node('Attribute',attribute_name=k).outputs['Fac'] for k in ('Bar','Våt'))
    ramp = lambda noise, low, high, a=0., b=1.: g.node('MapRange',noise,low,high,a,b).outputs[0]
    grönt = g.blend(ramp(g.noise(.6,4.),.34,.68),color('5d8737'),color('8db04e'))
    q = g.node('SeparateXYZ',lokal(g,.45)).outputs[0]
    rand_ = ramp(g.math('SINE',g.math('MULTIPLY',q,tau/2.3)),-.3,.3,0.,.3)
    grönt = g.blend(rand_,grönt,color('b4c960'))
    grönt = g.blend(ramp(g.noise(7.5,3.),.5,.75,0.,.28),grönt,color('4b6b33'))
    jord = g.blend(våt,g.blend(ramp(g.noise(2.6,4.),.35,.68),color('b79f74'),color('d3c092')),color('5e543f'))
    edge = ramp(g.math('MULTIPLY_ADD',g.noise(3.2,5.),.7,g.math('SUBTRACT',bar,.35)),.42,.58)
    g.set(g.bs.inputs['Base Color'],g.blend(edge,grönt,jord))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .2,.02
    g.nt.links.new(g.noise(11.,3.),bump.inputs['Height'])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


gräs('Gräsmatta')
ob, x, d, z = nät('Continuous park',np.arange(-42.,44.,.5),np.arange(-66.,16.,.5),mark,lambda x,d: (SYD.in_(x,d) > -1.2)&syns(x,d,3.),'Gräsmatta')
s = SYD.in_(x,d)
märk(ob,Bar=1-mjuk((s-.35)/.6),Våt=1-mjuk((s+.05)/.4))
ob, x, d, z = nät('Continuous park',np.arange(-13.,11.,.4),np.arange(-7.,20.,.4),lambda x,d: HOLME,lambda x,d: HOLM.in_(x,d) > .32,'Gräsmatta')
märk(ob,Bar=0.,Våt=0.)
ob, x, d, z = nät('Continuous park',np.arange(-46.,46.,.6),np.arange(2.,46.,.6),lambda x,d: np.interp(d,_d,_z)-.04,lambda x,d: (NORR.in_(x,d) > .5)&(NORR.in_(x,d) < 12.)&syns(x,d,3.),'Gräsmatta')
märk(ob,Bar=0.,Våt=0.)

# The quays of the islet and of the town: a wall, a coping and a walk.
mur, krön = city_parts(), city_parts()
for väg,z in ((HOLM.väg(steg=.42),lambda d: HOLME),(NORR.väg(NORR.nära(-40.,3.),NORR.nära(38.,27.),.55),Z)):
    for (x,d,a),(X,Y,A) in zip(väg,väg[1:]):
        e = lambda o,h: [(x-sin(a)*o,d+cos(a)*o,z(d)+h),(X-sin(A)*o,Y+cos(A)*o,z(Y)+h)]
        mur.face([*e(-.06,-1.7),*e(.06,-.06)[::-1]],'Kajmur')
        krön.face([*e(-.04,-.08),*e(-.04,.05)[::-1]],'Sten')
        krön.face([*e(-.04,.05),*e(.3,.05)[::-1]],'Sten')
        krön.face([*e(.3,-.06)[::-1],*e(.3,.05)],'Sten')
mur.draw('Kajmurar',0,0,0)
krön.draw('Quay coping',0,0,0)
p = city_parts()
band(p,HOLM.väg(steg=.42),.28,1.36,'Grus',HOLME+.035,.06)
p.draw('Gravel',0,0,0)
p = city_parts()
band(p,NORR.väg(NORR.nära(-40.,3.),NORR.nära(38.,27.),.6),.3,3.9,'Gatsten',lambda x,d: Z(d)+.02,.1)
p.draw('Road bed',0,0,0)

# --- The castle -------------------------------------------------------------------------------------------------------
group('10  •  Slottet')
HE, TE, T, RES = 4.15,4.85,2.6,1.85                 # eaves of the ranges and of the towers, thickness and roof of the ranges
a, b = B/2+.24, D/2+.24
LUT = RES/(T/2+.17)                                 # the slope of the roofs


def rund(ob, vinkel=32.):
    """Smooth round bodies with crisp edges."""
    ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
    ob.data.set_sharp_from_angle(angle=radians(vinkel))


def rätt(f, points, m, mot):
    """A face that looks towards mot."""
    n = sum(((np.cross(np.subtract(points[i],points[0]),np.subtract(points[i+1],points[0]))) for i in range(1,len(points)-1)),np.zeros(3))
    f.face(points if np.dot(n,mot) > 0 else points[::-1],m)


def glugg(f, u, y, z, w, h, glas=None):
    """A castle window: a stone surround, the pane and its cross."""
    c = .055
    for s in (-1,1):
        f.block(u+s*(w+c)/2,y-.015,z+h/2,c,.1,h,'Ljussten')
    f.block(u,y-.025,z-c/2,w+2*c+.05,.12,c,'Ljussten')
    f.block(u,y-.015,z+h+c/2,w+2*c,.1,c,'Ljussten')
    yta(f,u-w/2,u+w/2,z,z+h,y-.013,glas or dice.choice(RUTOR))
    yta(f,u+.03*w-.012,u+.03*w+.012,z,z+h,y-.022,'Vit')
    if h > .4:
        yta(f,u-w/2,u+w/2,z+.6*h,z+.6*h+.022,y-.021,'Vit')


def torn(k, u, v):
    """A corner tower with its bell-shaped cap, an open lantern and a finial."""
    t, n = city_parts(), 40
    lathe(t,0,0,[(-.9,R+.2),(.5,R+.06),(.56,R),(TE-.45,R)],'Tornsten',n,caps=False)
    for z in (1.15,3.16):
        lathe(t,0,0,[(z,R),(z+.015,R+.05),(z+.07,R+.05),(z+.085,R)],'Ljussten',n,caps=False)
    lathe(t,0,0,[(TE-.46,R),(TE-.44,R+.05),(TE-.38,R+.05),(TE-.36,R+.02),(TE-.18,R+.02),(TE-.16,R+.13),(TE,R+.13)],'Ljussten',n,caps=False)
    for i in range(30):
        Bit(t,0,0,0,tau*i/30).block(0,-R-.06,TE-.25,.1,.12,.14,'Ljussten')
    hatt = [(TE-.03,R+.1),(TE-.01,R+.22),(TE+.05,R+.23),(TE+.12,R+.15),(TE+.28,R+.04),(TE+.52,R-.12),(TE+.78,R-.33),(TE+1.,R-.57),(TE+1.18,R-.78),(TE+1.32,R-.88),(TE+1.42,R-.92)]
    lathe(t,0,0,hatt,'Takblå',n,caps=False)
    for i in range(16):                             # seams of the sheet metal
        q = tau*(i+.5)/16
        for (z0,r0),(z1,r1) in zip(hatt[2:],hatt[3:]):
            for s in (-1,1):
                f = [(r*cos(q)-s*o*sin(q),r*sin(q)+s*o*cos(q),z) for r,o,z in ((r0,.022,z0),(r1,.018,z1),(r1+.03,0,z1),(r0+.03,0,z0))]
                rätt(t,f,'Falsblå',(-s*sin(q),s*cos(q),.4))
    z = TE+1.4
    lathe(t,0,0,[(z,.36),(z+.03,.45),(z+.1,.45)],'Takblå',16)
    lathe(t,0,0,[(z+.09,.2),(z+.6,.2)],'Mörk',8,caps=False)
    for i in range(8):
        q = tau*(i+.5)/8
        t.block(.33*cos(q),.33*sin(q),z+.34,.075,.075,.5,'Falsblå')
    lathe(t,0,0,[(z+.56,.4),(z+.6,.47),(z+.65,.47),(z+.74,.42),(z+.88,.28),(z+1.03,.14),(z+1.2,.05)],'Takblå',16)
    lathe(t,0,0,[(z+1.18,.022),(z+1.22,.05),(z+1.28,.085),(z+1.34,.05),(z+1.38,.018),(z+1.98,.008)],'Guld',8)
    t.block(.07,0,z+1.84,.17,.012,.09,'Guld')
    for j,(z,w,h) in enumerate(((.68,.17,.26),(1.52,.24,.44),(2.44,.24,.44),(3.46,.22,.3))):
        for i in range(8):
            a_ = tau*(i+.5*(j%2))/8
            r = hypot(*(p-q for p,q in zip((u+(R+.1)*sin(a_),v-(R+.1)*cos(a_)),(0.,0.))))
            if abs(u+(R+.1)*sin(a_)) > B/2+.1 or abs(v-(R+.1)*cos(a_)) > D/2+.1:       # not inside the ranges
                glugg(Bit(t,0,0,0,a_),0,-R,z,w,h,'Fönster' if (i+2*j+k)%4 == 0 else ('smoke','cool')[(i+j)%2])
    rund(t.draw('Slottet • torn %d'%k,*S(u,v),HOLME,GATA))


for k,(u,v) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
    torn(k+1,u*B/2,v*D/2)

p = city_parts()
rings(p,[rekt(a+.16,b+.16,-.6),rekt(a+.1,b+.1,.4),rekt(a,b,.48),rekt(a,b,HE)],'Slottssten',False)
rings(p,[rekt(a-T,b-T,0.)[::-1],rekt(a-T,b-T,HE)[::-1]],'Slottssten',False)
for z in (1.15,3.16):
    rings(p,[rekt(a+o,b+o,z+h) for o,h in ((0,0),(.05,.015),(.05,.07),(0,.085))],'Ljussten',False)
rings(p,[rekt(a+o,b+o,HE+h) for o,h in ((0.,-.36),(.045,-.34),(.045,-.28),(.02,-.26),(.02,-.12),(.12,-.1),(.12,-.03))],'Ljussten',False)
rings(p,[rekt(a+.1,b+.1,HE-.04),rekt(a+.17,b+.17,HE-.03),rekt(a+.17,b+.17,HE+.03),rekt(a-T/2,b-T/2,HE+RES),rekt(a-T-.17,b-T-.17,HE+.03),rekt(a-T-.1,b-T-.1,HE-.04)],'Takskiffer',False)
ås = rekt(a-T/2,b-T/2,HE+RES-.02)
mitt = tuple((q+r)/2 for q,r in zip(*ås[:2]))
balk(p,[mitt,*ås[1:],ås[0],mitt],.09,.07,'Falsskiffer',False)
KRÖK = [(1.04,-.12),(1.04,.44)]+[(.68+.36*(1-t)**2.3,.44+.5*t) for t in (.12,.3,.55,.8,1.)]+[(.76,.96),(.76,1.03)]+[(.34+.36*(1-t)**2.3,1.03+.42*t) for t in (.06,.3,.6,1.)]+[(.34*cos(q*pi/12),1.45+.32*sin(q*pi/12)) for q in range(1,6)]
for f,span,out,side in sidor(p,2*a,2*b):
    fri = span/2-.24-R                              # half the length of the wall between the towers
    n = 5 if side%2 == 0 else 7
    for i in range(n):                              # windows on four floors
        u = ((i+.5)/n-.5)*(2*fri-.1)
        for j,(z,w,h) in enumerate(((.62,.22,.3),(1.5,.33,.52),(2.42,.33,.52),(3.36,.27,.3))):
            if side == 0 and i == 2 and j < 2:
                continue
            glugg(f,u,-out,z,w,h,'Fönster' if (3*i+2*j+side)%5 in (0,3) else ('smoke','cool')[(i+j)%2])
    for i in range(round(2*fri/.21)):               # brackets below the eaves
        f.block(-fri+.1+.21*i,-out-.05,HE-.19,.09,.1,.13,'Ljussten')
    A, ut = span/2+.17, out+.17
    for i in range(round((2*A-.5)/.36)+1):          # seams on both slopes of the roof
        u = -A+.25+.36*i
        t = min(1.,(A-abs(u))/(T/2+.17))
        if abs(u) < fri+.7 and not abs(u) < .66:
            fals(f,(u,-ut,HE+.03),(u,-ut+t*(T/2+.17),HE+.03+t*(RES-.03)),.035,'Falsskiffer')
        t = (A-T/2-.17-abs(u))/(T/2+.17)
        if t > .05:
            t = min(1.,t)
            fals(f,(u,-out+T/2,HE+RES),(u,-out+T/2+t*(T/2+.17),HE+RES-t*(RES-.03)),.035,'Falsskiffer')
    # The curved gable in the middle of the front, with a roof of its own that runs back into the slope.
    kontur = [(u,HE+z) for u,z in KRÖK]+[(0.,HE+1.77)]+[(-u,HE+z) for u,z in KRÖK[::-1]]
    m = len(kontur)
    f.face([(u,-out-.05,z) for u,z in kontur],'Slottssten')
    f.face([(u,-out+.2,z) for u,z in kontur[::-1]],'Slottssten')
    for (u,z),(e,h) in zip(kontur,kontur[1:]):      # its moulded edge
        l = hypot(e-u,h-z) or 1.
        o, w = (h-z)/l*.055, -(e-u)/l*.055
        rätt(f,[(u,-out-.1,z),(e,-out-.1,h),(e+o,-out-.1,h+w),(u+o,-out-.1,z+w)],'Ljussten',(0,-1,0))
        rätt(f,[(u+o,-out-.1,z+w),(e+o,-out-.1,h+w),(e+o,-out+.22,h+w),(u+o,-out+.22,z+w)],'Ljussten',(o,0,w))
        rätt(f,[(u,-out-.1,z),(e,-out-.1,h),(e,-out-.05,h),(u,-out-.05,z)],'Ljussten',(-o,0,-w))
    lathe(f,0,-out+.05,[(HE+1.8,.03),(HE+1.86,.07),(HE+1.95,.07),(HE+2.02,.02),(HE+2.2,.008)],'Guld',8)
    for s in (-1,1):
        lathe(f,s*.95,-out+.05,[(HE+.46,.05),(HE+.54,.075),(HE+.62,.06),(HE+.86,.008)],'Ljussten',8)
        yr, ye = -ut+1.3/LUT, -ut+.42/LUT
        rätt(f,[(s*.72,-out+.15,HE+.42),(0,-out+.15,HE+1.3),(0,yr,HE+1.3),(s*.72,ye,HE+.42)],'Takskiffer',(s,0,1))
        glugg(f,s*.36,-out-.05,HE+.1,.24,.38,'Fönster' if side == 0 else 'smoke')
        for u in (fri*.56,) if side%2 == 0 else (fri*.42,fri*.78):          # small dormers
            y = -ut+.62/LUT
            f.block(s*u,y+.2,HE+.62,.42,.5,.5,'Takskiffer')
            yta(f,s*u-.13,s*u+.13,HE+.52,HE+.8,y-.062,'Fönster' if s > 0 else 'cool')
            yta(f,s*u-.17,s*u+.17,HE+.48,HE+.84,y-.055,'Vit')
            rings(f,[rekt(.27,.32,HE+.86,s*u,y+.2),rekt(.27,.32,HE+.9,s*u,y+.2),rekt(.03,.2,HE+1.12,s*u,y+.26)],'Takskiffer')
    glugg(f,0,-out-.05,HE+.82,.24,.36,'Fönster' if side == 3 else 'smoke')
    for s in (-1,1) if side%2 else (1,):            # chimneys on the ridge
        u = s*fri*.6 if side%2 else fri*.62
        f.block(u,-out+T/2,HE+RES+.22,.34,.42,.95,'Skorsten')
        f.block(u,-out+T/2,HE+RES+.72,.42,.5,.07,'Ljussten')
# The gate in the south front.
y = -b
arch(p,0,y-.013,0.,.92,1.42,.46,'Mörk',10)
for s in (-1,1):
    p.block(s*.56,y-.07,.5,.2,.2,1.,'Ljussten')
    p.block(s*.56,y-.08,.98,.26,.24,.07,'Ljussten')
    p.block(s*.86,y-.09,.92,.16,.22,1.84,'Ljussten')
archivolt(p,0,y-.13,1.,.46,.46,.17,.15,'Ljussten',10)
p.block(0,y-.11,1.9,2.02,.28,.12,'Ljussten')
p.block(0,y-.07,2.16,.74,.12,.4,'Ljussten')
p.block(0,y-.14,2.17,.3,.03,.3,'Falsblå')
for s in (-1,1):                                    # one leaf of the door stands open
    p.block(s*.4,y-.09,.5,.05,.16,.98,'Trä')
    p.block(s*1.12,y-.16,1.2,.05,.05,.12,'Järn')
    p.block(s*1.12,y-.2,1.12,.09,.09,.16,'Lykta')
p.draw('Slottet • längor',*SLOTT,HOLME,GATA)
p = Bit(q0 := city_parts(),*SLOTT,HOLME,GATA)
p.block(0,0,.0,2*(a-T)+.1,2*(b-T)+.1,.05,'Gatsten')
lathe(p,.4,.5,[(.02,.42),(.4,.42),(.42,.48),(.5,.48)],'Sten',12)
q0.draw('Borggården',0,0,0)


# --- Bridges and weir -------------------------------------------------------------------------------------------------
group('11  •  Broar')


def stenbro(q, L, W, valv, däck, botten=-1.5, fäste=VATTEN+.02, stick=.62, m='Kajmur', ring='Sten', bröst=.2, farbana='Gatsten'):
    """A masonry bridge along u with its deck at däck(u). valv lists the middle and half the width of each arch."""
    kanter = [-L/2]
    for c,h in valv:
        kanter += [c-h,c+h]
    kanter.append(L/2)
    for i,(u0,u1) in enumerate(zip(kanter,kanter[1:])):
        n = 12 if i%2 else max(1,round((u1-u0)/.6))
        c, h = valv[i//2] if i%2 else (0.,1.)
        under = (lambda u: fäste+stick*sqrt(max(0.,1-((u-c)/h)**2))) if i%2 else (lambda u: botten)
        us = [u0+(u1-u0)*(.5-.5*cos(pi*k/n)) if i%2 else u0+(u1-u0)*k/n for k in range(n+1)]
        for e,f in zip(us,us[1:]):
            for s in (-1,1):
                w = [(e,s*W/2,under(e)),(f,s*W/2,under(f)),(f,s*W/2,däck(f)),(e,s*W/2,däck(e))]
                q.face(w if s < 0 else w[::-1],m)
            if i%2:
                q.face([(e,-W/2,under(e)),(e,W/2,under(e)),(f,W/2,under(f)),(f,-W/2,under(f))],m)
        if i%2:
            for s,u in ((1,u0),(-1,u1)):
                w = [(u,-W/2,botten),(u,W/2,botten),(u,W/2,fäste),(u,-W/2,fäste)]
                q.face(w if s > 0 else w[::-1],m)
            for f,c_ in ((q,c),(Bit(q,0,0,0,pi),-c)):
                archivolt(f,c_,-W/2-.02,fäste-.01,h-.014,stick-.004,.14,.06,ring,12)
        elif 0 < i < len(kanter)-2:                 # cutwaters
            for s in (-1,1):
                r = [(u0+.01,s*(W/2-.04)),((u0+u1)/2,s*(W/2+.42)),(u1-.01,s*(W/2-.04))]
                r = r if s > 0 else r[::-1]
                r = r[::-1]
                rings(q,[[(*w,botten) for w in r],[(*w,fäste+.3) for w in r],[((u0+u1)/2+.3*(w[0]-(u0+u1)/2),s*W/2+.1*(w[1]-s*W/2),fäste+.52) for w in r]],ring)
    us = [-L/2+L*k/24 for k in range(25)]
    for e,f in zip(us,us[1:]):
        q.face([(e,-W/2+.12,däck(e)),(f,-W/2+.12,däck(f)),(f,W/2-.12,däck(f)),(e,W/2-.12,däck(e))],farbana)
    for s in (-1,1):
        balk(q,[(u,s*(W/2-.07),däck(u)-.02) for u in us],.16,bröst,m)
        balk(q,[(u,s*(W/2-.07),däck(u)-.02+bröst) for u in us],.22,.055,ring)
        balk(q,[(u,s*(W/2+.02),däck(u)-.13) for u in us],.1,.07,ring)
        f = [(s*L/2,-W/2,botten),(s*L/2,W/2,botten),(s*L/2,W/2,däck(s*L/2)),(s*L/2,-W/2,däck(s*L/2))]
        q.face(f if s > 0 else f[::-1],m)


p, gäng = city_parts(), []
syd = Bit(p,*S(0.,-15.55),0.,GATA-pi/2)             # from the gate to the park. u runs towards the viewer
L = 15.8
däck = lambda u: .34+(.035-.34)*(u/L+.5)+.42*(1-(2*u/L)**2)
stenbro(syd,L,1.55,[(-5.3,1.72),(-1.25,1.8),(2.8,1.72)],däck,stick=.66)
for u,w in ((-7.4,22.),(-3.28,0.),(.8,22.),(5.,22.)):
    for s in (-1,1):
        x, d, _ = syd.plats(u,s*.7)
        p.block(x,d,däck(u)+.16,.22,.22,.34,'Sten')
        p.block(x,d,däck(u)+.35,.28,.28,.05,'Ljussten')
        stolpe(p,x,d,däck(u)+.38,.84,w if s < 0 else 0.)
gäng += [(*syd.plats(u,v)[:2],däck(u)+.005,n) for u,v,n in ((-5.6,.2,2),(-2.4,-.3,2),(-.1,.28,3),(3.2,-.25,1),(6.1,.2,2))]

STOR = Bit(p,-16.83,-3.77,0.,GATA+pi/2)             # the street bridge on the left. u runs away from the viewer
L2 = 22.6
däck2 = lambda u: .03+.62*(1-(2*u/L2)**2)
stenbro(STOR,L2,3.9,[(-5.6,2.15),(0.,2.3),(5.6,2.15)],däck2,stick=.86,fäste=VATTEN+ÖVRE+.02,farbana='Asfalt')
for s in (-1,1):                                    # pavements beside the carriageway
    us = [-L2/2+L2*k/20 for k in range(21)]
    for e,f in zip(us,us[1:]):
        STOR.face([(e,s*1.42-.33,däck2(e)+.05),(f,s*1.42-.33,däck2(f)+.05),(f,s*1.42+.33,däck2(f)+.05),(e,s*1.42+.33,däck2(e)+.05)],'Terrasten')
        w = [(e,s*1.09,däck2(e)-.02),(f,s*1.09,däck2(f)-.02),(f,s*1.09,däck2(f)+.05),(e,s*1.09,däck2(e)+.05)]
        STOR.face(w[::-1] if s > 0 else w,'Sten')
    for u in (-8.4,-2.8,2.8,8.4):
        x, d, _ = STOR.plats(u,s*1.88)
        p.block(x,d,däck2(u)+.14,.26,.26,.32,'Sten')
        p.block(x,d,däck2(u)+.32,.32,.32,.05,'Ljussten')
        stolpe(p,x,d,däck2(u)+.35,1.1,30. if s > 0 and abs(u) < 4 or s < 0 and u < -8. else 0.)
gäng += [(*STOR.plats(u,v)[:2],däck2(u)+.055,n) for u,v,n in ((-6.5,1.4,2),(-2.,1.45,1),(2.2,1.4,3),(6.,1.45,2),(4.,-1.4,2),(-4.4,-1.4,1))]

öst = Bit(p,6.85,14.5,0.,.85)                       # from the islet to the town, on the right behind the castle
L3 = 9.6
däck3 = lambda u: .32+(.05-.32)*(u/L3+.5)+.34*(1-(2*u/L3)**2)
stenbro(öst,L3,1.5,[(-1.95,1.6),(1.9,1.6)],däck3,stick=.66)
for u in (-4.2,0.,4.2):
    for s in (-1,1):
        x, d, _ = öst.plats(u,s*.68)
        stolpe(p,x,d,däck3(u)+.22,.86,16. if (u,s) == (0.,-1) else 0.)
gäng += [(*öst.plats(1.4,.1)[:2],däck3(1.4)+.005,2)]
p.draw('Broar',0,0,0)
strollers('På broarna',12,gäng,KLÄDER,.36)

# --- The weir, the jetty and the boats --------------------------------------------------------------------------------
group('12  •  Vid vattnet')
KÖLVATTEN = []                                      # moving boats: bow, course, length, half width and strength of the wake


def bumling(p, x, d, z, r, m='Fjällsten'):
    """A boulder."""
    v = dice.uniform(0.,tau)
    rings(p,[[(x+r*w*k*cos(tau*i/8+v),d+r*w*k*sin(tau*i/8+v),z+.72*r*t) for i in range(8) for k in (dice.uniform(.82,1.12),)] for t,w in ((-.6,.8),(0.,1.),(.45,.78),(.74,.32))],m)


forsar = lambda o: np.exp(-np.maximum(0.,o-.5)/1.25)*(o > .3)              # the foam o metres below the weir


def dämning():
    """The weir: water that slides over a sill of stone in white streaks, with boulders at its foot."""
    rad = FALL.väg(FALL.nära(*DAMM[0])-1.7,FALL.nära(*DAMM[1])+1.5,.36)
    profil = ((-2.4,-.04,None),(-1.7,.014,None),(-1.1,.03,None),(-.75,.034,None),(-.5,.06,1.),(-.34,.14,1.),(-.2,.22,.9),(-.06,ÖVRE+.01,.5),(.08,ÖVRE+.024,.1),(.4,ÖVRE+.024,0.),(1.5,ÖVRE+.02,0.))
    vs, vit, n = [], [], len(profil)
    for i,(x,d,a) in enumerate(rad):
        for o,h,w in profil:
            q = o+(.08*sin(1.9*i)+.06*sin(.8*i+1.))*(o < -.3)
            vs.append(xyz(x-sin(a)*q,d+cos(a)*q,VATTEN+h+.014*sin(2.7*i+5.*o)*(-1.6 < o < 0.)))
            vit.append(forsar(-q) if w is None else w)
    märk(mesh('Svartån • fallet',vs,[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(rad)-1) for j in range(n-1)],'Fjord',True),Skum=vit,Grunt=0.)
    p = city_parts()
    for (x,d),a in zip(DAMM,(_t,_t)):               # an abutment at both ends
        Bit(p,x,d,0.,a).block(0.,.1,-.62,.8,1.3,1.5,'Kajmur')
        Bit(p,x,d,0.,a).block(0.,.1,.16,.9,1.4,.08,'Sten')
    s0, s1 = FALL.nära(*DAMM[0]), FALL.nära(*DAMM[1])
    for i in range(26):
        x, d, _ = FALL.vid(s0+(s1-s0)*(i+dice.random())/26,dice.uniform(-1.9,-.62))
        bumling(p,x,d,VATTEN-.02,dice.uniform(.12,.28))
    for i in range(8):                              # the sill, with openings where the river pours through
        x, d, a = FALL.vid(s0+(s1-s0)*(i+.5)/8,.1)
        Bit(p,x,d,VATTEN+ÖVRE-.32,a).block(0,0,.2,1.12,.34,.46,'Kajmur')
        Bit(p,x,d,VATTEN+ÖVRE-.32,a).block(0,0,.455,1.18,.4,.06,'Sten')
    p.draw('Fördämningen',0,0,0)


dämning()


def i_fart(x, d, a, L, b, kraft):
    """A boat under way: its wake follows the bow."""
    KÖLVATTEN.append((x+L/2*cos(a),d+L/2*sin(a),a,L,b/2,kraft))
    return x, d, a


def skrov(q, L, B, fri, färg, rand, däck='Trä', akter=.72, botten='Mörk'):
    """A hull with its bow towards +u and the waterline at w = 0. fri is the height of the rail aft, amidships and at the bow."""
    bredd = lambda t: (1-((t+.1)/.61)**2.3)**.8 if t > -.1 else 1-(1-akter)*((-.1-t)/.4)**2
    räling = lambda t: fri[1]+(fri[2]-fri[1])*max(0.,t/.5)**2+(fri[0]-fri[1])*max(0.,(-.1-t)/.4)**2
    sida = []
    for t in (-.5,-.46,-.36,-.2,-.02,.16,.3,.4,.465,.505):
        b, h = max(.012,bredd(t))*B/2, räling(t)
        sida.append([(t*L*g,b*k,w) for g,k,w in ((.93,.7,-.12),(.965,.9,.035),(.985,.98,h-.055),(1.,1.03,h-.04),(1.,1.,h))])
    for s in (-1,1):
        for a,b in zip(sida,sida[1:]):
            for j,m in enumerate((botten,färg,rand,rand)):
                f = [(a[j][0],s*a[j][1],a[j][2]),(b[j][0],s*b[j][1],b[j][2]),(b[j+1][0],s*b[j+1][1],b[j+1][2]),(a[j+1][0],s*a[j+1][1],a[j+1][2])]
                q.face(f if s < 0 else f[::-1],m)
    a = sida[0]                                     # the transom
    for j,m in enumerate((botten,färg,rand,rand)):
        q.face([(a[j][0],a[j][1],a[j][2]),(a[j][0],-a[j][1],a[j][2]),(a[j+1][0],-a[j+1][1],a[j+1][2]),(a[j+1][0],a[j+1][1],a[j+1][2])],m)
    for a,b in zip(sida,sida[1:]):
        for z,m in ((-.09,däck),):
            q.face([(a[4][0],-.93*a[4][1],a[4][2]+z),(b[4][0],-.93*b[4][1],b[4][2]+z),(b[4][0],.93*b[4][1],b[4][2]+z),(a[4][0],.93*a[4][1],a[4][2]+z)],m)
        for s in (-1,1):                            # the inside of the planking
            f = [(a[4][0],s*a[4][1],a[4][2]),(b[4][0],s*b[4][1],b[4][2]),(b[4][0],s*.93*b[4][1],b[4][2]-.1),(a[4][0],s*.93*a[4][1],a[4][2]-.1)]
            q.face(f if s < 0 else f[::-1],'Teak')


def eka(q, m='Lack grön', folk=0, ror=False):
    """A wooden rowing boat. ror puts its oars into the water."""
    skrov(q,1.55,.58,(.21,.18,.28),m,'Lack vit','Trä',.7)
    for u in (-.46,.02,.38):
        q.block(u,0,.17,.12,.48,.03,'Teak')
    for s in (-1,1):
        if ror:
            q.tube((-.02,s*.1,.36),(.2,s*1.,-.01),.013,'Teak',n=4)
            q.tube((.17,s*.86,.05),(.21,s*1.06,-.03),.034,'Teak',n=4)
        else:
            q.tube((-.55,s*.12,.22),(.46,s*.17,.24),.013,'Teak',n=4)
    for u in ((.02,-.46,.38) if folk > 1 else (.02,))[:folk]:
        sitter(q,u,0,.18,dice.choice(KLÄDER),.42)


def kanot(q, m, folk=2, L=1.95, B=.44):
    """An open canoe with upturned ends. Its paddlers dip on opposite sides."""
    rad = []
    for t in (-.5,-.485,-.43,-.3,-.12,.12,.3,.43,.485,.5):
        b, h = max(.008,(1-abs(2*t)**2.6)**.7*B/2 if abs(t) < .5 else 0.), .15+.14*abs(2*t)**5
        rad.append([(t*L*g,s*b*k,w) for s,k,g,w in ((-1,1.,1.,h),(-1,.95,.985,.05),(-1,.5,.95,-.08),(1,.5,.95,-.08),(1,.95,.985,.05),(1,1.,1.,h))])
    for r,s in zip(rad,rad[1:]):
        for j in range(5):
            q.face([r[j+1],s[j+1],s[j],r[j]],m)
        inne = lambda e, j, k: (e[j][0],k*e[j][1],.055 if j in (1,4) else e[j][2])
        q.face([inne(r,1,.9),inne(s,1,.9),inne(s,4,.9),inne(r,4,.9)],'Teak')
        q.face([inne(r,0,1.),inne(s,0,1.),inne(s,1,.9),inne(r,1,.9)],'Teak')
        q.face([inne(r,4,.9),inne(s,4,.9),inne(s,5,1.),inne(r,5,1.)],'Teak')
        for j in (0,5):
            q.tube(r[j],s[j],.014,'Teak',n=3)
    for i in range(folk):
        u, s = (.46,-.46)[i] if folk > 1 else -.2, (-1,1)[i]
        sitter(q,u,0,.08,dice.choice(('Lack orange','Lack gul','Lack röd','eff0ea','3f6a8f')),.44)
        q.tube((u+.07,-s*.05,.37),(u+.18,s*.31,.0),.012,'Teak',n=4)
        q.tube((u+.15,s*.25,.08),(u+.2,s*.37,-.06),.036,'Teak',n=4)
        q.tube((u,s*.05,.3),(u+.12,s*.13,.22),.02,'Hud',n=4)


def snipa(q, m='Mahogny', kapell='Lack blå', folk=0):
    """A small motor launch with a hood."""
    skrov(q,1.75,.6,(.26,.21,.33),m,'Lack vit','Teak',.4)
    q.block(-.1,0,.22,.66,.32,.06,'Trä')
    rings(q,[[(u,v,w) for u,v in ((-.04,-.22),(.34,-.18),(.34,.18),(-.04,.22))] for w in (.22,)]+[[(u,v,.44) for u,v in ((-.04,-.18),(.2,-.15),(.2,.15),(-.04,.18))]],kapell)
    for i in range(folk):
        sitter(q,-.22-.24*i,(-1)**i*.1,.24,dice.choice(KLÄDER),.38)


def brygga(p, a, b, z, w=.95):
    """A jetty of planks on posts from a to b."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    q = Bit(p,(a[0]+b[0])/2,(a[1]+b[1])/2,z,atan2(b[1]-a[1],b[0]-a[0]))
    for s in (-1,1):
        q.block(0,s*.36*w,-.09,l,.09,.12,'Trä')
    n = round(l/.18)
    for i in range(n):
        q.block((i+.5)*l/n-l/2,0,0.,.15,w*(1+.02*(i%3)),.05,'Brygga')
    for i in range(round(l/1.4)+1):
        for s in (-1,1):
            q.vertical((i/round(l/1.4)-.5)*(l-.2),s*.5*w,-1.1,.2,.05,'Trä',n=7)
    return q


def fågel(p, x, d, a, slag, k=1.):
    """A duck or a swan on the water."""
    q = Bit(p,x,d,float(älv(x,d)),a,k)
    kropp, huvud, bröst = dict(hane=('And grå','And grön','And brun'),hona=('And brun','And brun','And brun'),svan=('Vit','Vit','Vit'))[slag]
    f = 2.1 if slag == 'svan' else 1.
    rings(q,[[(u*f,v*f*cos(tau*i/8),w*f+h*f*sin(tau*i/8)) for i in range(8)] for u,v,h,w in ((-.27,.012,.015,.13),(-.2,.07,.045,.085),(-.08,.115,.085,.05),(.06,.11,.085,.05),(.15,.06,.06,.06),(.19,.012,.015,.08))],kropp)
    if slag == 'svan':
        slang(q,[(.3,0,.12),(.4,0,.26),(.37,0,.46),(.4,0,.6),(.47,0,.62)],.045,'Vit',7)
        q.tube((.47,0,.62),(.56,0,.59),.036,'Lack orange',.012,6)
        for s in (-1,1):
            rings(q,[[(-.5+u*1.,s*(.2+.02*cos(tau*i/6))+.06*cos(tau*i/6)*r,.24+.16*r*sin(tau*i/6)) for i in range(6)] for u,r in ((0.,.2),(.25,.8),(.6,.8),(.75,.2))],'Vit')
    else:
        q.vertical(.17,0,.07,.2,.036,bröst if slag == 'hona' else 'Vit',.034,n=6)
        rings(q,[[(.18+u,r*cos(tau*i/7),.225+w+r*sin(tau*i/7)) for i in range(7)] for u,r,w in ((-.05,.012,0.),(-.03,.042,0.),(.02,.045,0.),(.06,.02,-.01))],huvud)
        q.tube((.235,0,.212),(.3,0,.2),.02,'Näbb',.012,5)


def båthus(p, x, d, z, vrid):
    """The red wooden boathouse with white corners, on piles above the water."""
    q, w, l, h, g = Bit(p,x,d,z,vrid), 2.6,1.9,1.06,.06
    for u in (-1.44,-.5,.5,1.44):
        for v in (-1.1,0.,1.05):
            q.vertical(u,v,-1.3,0.,.065,'Trä',n=7)
    for v in (-1.06,0.,1.0):
        q.block(0,v,-.06,w+.9,.09,.12,'Trä')
    for i in range(19):
        q.block((i-9)*.182,-.02,.02,.155,l+.66,.05,'Brygga')
    q.block(0,0,g+h/2,w,l,h,'Falu')
    for u in (-1,1):
        for v in (-1,1):
            q.block(u*(w/2-.03),v*(l/2-.03),g+h/2,.13,.13,h,'Vit')
    q.block(0,0,g+h-.03,w+.05,l+.05,.09,'Vit')
    sadel(q,l,w,g+h,.88,'Panna','Falu',.17,pi/2)
    q.block(0,0,g+h+.89,w+.36,.12,.06,'Panna mörk')
    f = Bit(q)
    for u in (-.8,0.,.8):                           # three windows with shutters towards the park
        ruta(f,u,-l/2,g+.4,.3,.4,'Vit',2)
        for s in (-1,1):
            f.block(u+s*.265,-l/2-.02,g+.6,.13,.03,.46,'Lack grön')
        f.block(u,-l/2-.08,g+.29,.42,.12,.09,'Lack vit')
        for i in range(5):
            f.vertical(u-.16+.08*i,-l/2-.09,g+.32,g+.41,.045,dice.choice(('Lack röd','Lack gul','Tulpanblad','Lack röd')),.02,n=5)
    f = Bit(q,0,0,0,pi/2)                           # double doors in the gable towards the jetty, one of them open
    yta(f,-.5,.5,g,g+.86,-w/2-.008,'Mörk')
    for a,b in (((-.54,0.),(-.54,.9)),((.54,0.),(.54,.9)),((-.58,.9),(.58,.9))):
        f.tube((a[0],-w/2-.02,g+a[1]),(b[0],-w/2-.02,g+b[1]),.045,'Vit',n=4)
    f.block(-.25,-w/2-.03,g+.43,.48,.04,.84,'Falu')
    f.tube((-.47,-w/2-.06,g+.05),(-.03,-w/2-.06,g+.81),.02,'Vit',n=4)
    f.block(.54,-w/2-.26,g+.43,.04,.48,.84,'Falu')
    ruta(f,0,-w/2,g+h+.2,.26,.26,'Vit',2)
    f.block(.76,-w/2-.05,g+.9,.09,.12,.14,'Lykta')
    lampor.append((f.plats(.7,-w/2-.4,g+.85),16.))
    slang(q,[(-1.2+.1*cos(tau*i/12),-l/2-.05,g+.6+.1*sin(tau*i/12)) for i in range(13)],.035,'Lack orange',6)
    return q


p, folk = city_parts(), []
båthus(p,-7.1,-17.45,-.27,.06)
p.draw('Båthuset',0,0,0)
p = city_parts()
BRY = -.33                                          # the level of the jetty
J0, J1 = (-3.4,-19.6), (-2.75,-14.7)
q = brygga(p,J0,J1,BRY)
t = brygga(p,(-4.2,-14.4),(-1.2,-14.75),BRY+.004,1.)
brygga(p,(-5.55,-18.1),(-3.7,-18.),BRY-.004,.85)    # over to the boathouse
stolpe(p,*q.plats(-1.7,-.42)[:2],BRY,1.05,18.)
stolpe(p,*t.plats(1.36,.4)[:2],BRY,1.05,18.)
bänk(p,*t.plats(.2,.3)[:2],BRY+.02,t.vrid,2)
folk += [(*q.plats(.4,.1)[:2],BRY+.025,2),(*t.plats(-1.1,-.1)[:2],BRY+.03,1)]
for (x,d,a),m in zip(((-1.65,-16.4,1.42),(-1.75,-18.2,1.55),(-3.85,-16.2,1.48)),('Lack grön','Lack blå','Lack gul')):      # moored rowing boats
    eka(Bit(p,x,d,VATTEN,a),m)
kanot(Bit(p,-2.6,-13.6,VATTEN,-.12),'Lack röd',0)
kanot(Bit(p,*i_fart(-3.4,-8.7,.42,1.95,.42,.55)[:2],VATTEN,.42),'Lack röd')
kanot(Bit(p,*i_fart(.9,-11.9,.12+pi,1.95,.42,.5)[:2],VATTEN,.12+pi),'Lack grön')
kanot(Bit(p,*i_fart(11.6,-3.2,.72,1.95,.42,.5)[:2],VATTEN,.72),'Lack gul')
kanot(Bit(p,*i_fart(17.6,2.8,.55+pi,1.95,.42,.5)[:2],VATTEN,.55+pi),'Lack orange')
eka(Bit(p,*i_fart(-6.3,-12.2,2.2,1.55,.56,.5)[:2],VATTEN,2.2),'Lack turkos',2,True)
eka(Bit(p,*i_fart(6.6,-6.6,.98,1.55,.56,.5)[:2],VATTEN,.98),'Lack vit',3,True)
eka(Bit(p,*i_fart(-23.6,-4.6,2.6,1.55,.56,.4)[:2],VATTEN+ÖVRE,2.6),'Lack blå',2,True)
for x,d,a in ((-5.1,-21.2,.1),):                    # a rack of canoes on the lawn
    r = Bit(p,x,d,mark(x,d),a)
    for u in (-.6,.6):
        for v in (-.32,.32):
            r.vertical(u,v,-.1,.98,.035,'Trä',n=5)
        for z in (.12,.44,.76):
            r.block(u,0,z,.05,.8,.05,'Trä')
    for z,m in ((.22,'Lack röd'),(.54,'Lack grön'),(.86,'Lack gul')):
        kanot(Bit(r,dice.uniform(-.08,.08),0,z),m,0)
p.draw('Bryggor och båtar',0,0,0)
strollers('På bryggan',17,folk,KLÄDER,.4)
p = city_parts()
for x,d,a,s in ((2.7,-14.9,2.6,'hane'),(3.5,-14.4,2.8,'hona'),(3.1,-15.4,2.4,'hona'),(1.9,-15.7,3.,'hane'),(9.4,-8.1,.9,'hane'),(9.9,-7.3,.7,'hona'),(-7.6,-8.3,.4,'hona'),(-6.9,-7.7,.6,'hane'),(13.6,-1.4,2.,'hona'),(14.2,-.9,1.4,'hane'),
                 (-20.2,-7.6,2.5,'hane'),(-19.6,-8.2,2.9,'hona')):
    fågel(p,x,d,a,s,1.05)
for x,d,a in ((-.9,-6.1,2.8),(.35,-6.7,3.3)):
    fågel(p,x,d,a,'svan',.78)
p.draw('Fåglar',0,0,0)

# --- Trees ------------------------------------------------------------------------------------------------------------
grön, upp = Random(1265), xyz(0,0,1)-xyz(0,0,0)
löv = Batch([foliage('Löv '+h,h) for h in ('34512c','4c7434','69983d','88af4b','a9c45a','8bad5e','a9c56c','c0d381','cbb06a','3b6539','6e9040','582a35','7a3b43','9a5552','e58fa9','f3bccb','fbe3e6')])
barr = Batch([foliage('Barr '+h,h) for h in ('294833','376040','49744a','5e8a53','799d5f','93b06f')])
blom = Batch([foliage('Blom '+h,h) for h in ('3f6d3a','d23a2e','f4c430','fbf3e6','ee7fa2','7b4ba4','f07f33','b3273a','8f9fe0')])
kvistar = city_parts()
LIND, EK, BJÖRK, SLY, BLODBOK, KÖRSBÄR = (1,2,3,4), (9,1,2,10), (10,5,6,7), (2,3,4,10), (11,11,12,13), (14,14,15,16)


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


def kärna(batch, x, d, z, r, h, ton):
    """The shaded inside of a crown, a dented ball that the leaves cover."""
    rows = [[xyz(x+r*w*k*cos(tau*i/9+t),d+r*w*k*sin(tau*i/9+t),z+h*t) for i in range(9) for k in (grön.uniform(.82,1.12),)] for t,w in ((-.92,.42),(-.5,.86),(.05,1.),(.55,.83),(.95,.36))]
    for a,b in zip(rows,rows[1:]):
        for i in range(9):
            batch.face([a[i],a[(i+1)%9],b[(i+1)%9],b[i]],ton)
    batch.face(rows[-1],ton)
    batch.face(rows[0][::-1],ton)


def lövträd(x, d, z, h, bred=1., ton=LIND, grenar=48, n=12, blad=.68, stam=.3):
    span = TreeSpan(x,d,z,löv,kvistar)
    kvistar.tube((x,d,z-.12),(x,d,z+.44*h),.026*h,'Trä',.015*h,6)
    kärna(löv,x,d,z+h*(stam+.95)/2,.17*h*bred,.225*h*(1.2-stam)/.86,ton[0])
    for j in range(grenar):
        t, a = (j+.5)/grenar, 2.4*j+grön.uniform(-.2,.2)
        w = bred*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(stam+(.86-stam)*t)
        if j%3 == 0:
            kvistar.tube((x,d,z+.36*h),c,.011*h,'Trä',.004*h,4)
        k = h*grön.uniform(.16,.2)*(18/grenar)**.36
        knippe(xyz(*c),k*bred,k,ton,n,blad)
    span.finish()


def björk(x, d, z, h, stammar=1, grenar=26, n=8, bred=1.):
    """A birch: a white stem with dark scars and light, hanging shoots."""
    span = TreeSpan(x,d,z,löv,kvistar)
    for s in range(stammar):
        a0 = tau*s/stammar+grön.uniform(-.4,.4)
        off = .09*h*(stammar > 1)
        X, D, topp = x+off*cos(a0), d+off*sin(a0), h*(1. if s == 0 else grön.uniform(.8,.94))
        kvistar.tube((x+.12*off*cos(a0),d+.12*off*sin(a0),z-.1),(X,D,z+.55*topp),.021*h,'Näver',.013*h,7)
        kvistar.tube((X,D,z+.55*topp),(X,D,z+.92*topp),.013*h,'Näver',.004*h,5)
        for i in range(5):                          # scars in the bark
            t = .06+.09*i+grön.uniform(-.02,.02)
            u, v = x+(X-x)*(.12+.88*t/.55), d+(D-d)*(.12+.88*t/.55)
            kvistar.tube((u,v,z+t*topp),(u,v,z+(t+.018)*topp),(.0222-.0146*t)*h,'Mörk',n=7)
        m = max(8,round(grenar/stammar))
        for j in range(m):
            t, a = (j+.5)/m, 2.4*j+a0+grön.uniform(-.3,.3)
            w = bred*h*.2*sin(pi*(.2+.76*t))**.8*(1. if j%3 else .4)
            c = X+w*cos(a), D+w*sin(a), z+topp*(.4+.58*t)
            if j%2 == 0:
                kvistar.tube((X,D,z+topp*(.3+.52*t)),c,.008*h,'Näver',.003*h,4)
            k = h*grön.uniform(.085,.115)*(24/m)**.3
            knippe(xyz(*c),k,1.05*k,BJÖRK,n,.7)
            sida = xyz(-sin(a),cos(a),0)
            for o in (-.05*h,.0,.05*h):             # hanging shoots, chains of small leaves
                q = xyz(*c)+sida*o+xyz(cos(a),sin(a),0)*.03*h
                for i in range(grön.choice((2,3))):
                    e = q-upp*h*.062+sida*grön.uniform(-.012,.012)*h
                    b, v = sida*h*grön.uniform(.012,.02), q.lerp(e,.45)
                    löv.face([q,v-b,e,v+b],grön.choice(BJÖRK if i else BJÖRK[1:]))
                    q = q-upp*h*.052
    span.finish()


def buske(x, d, z, r, ton=None):
    ton = ton or grön.choice((LIND,EK,SLY))
    span = TreeSpan(x,d,z,löv,kvistar)
    kärna(löv,x,d,z+.4*r,.72*r,.5*r,ton[0])
    for j in range(11):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/11)
        knippe(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*grön.uniform(.7,1.)),.44*r,.38*r,ton,8,.86)
    span.finish()


def vass(x, d, z, h=.6, n=12):
    for _ in range(n):
        a, b, k = x+grön.uniform(-.3,.3), d+grön.uniform(-.24,.24), h*grön.uniform(.6,1.15)
        rot, böj, w = xyz(a,b,z-.05), xyz(grön.uniform(-.06,.2)*k,grön.uniform(-.1,.1)*k,0), xyz(1,grön.uniform(-.6,.6),0)*.022
        löv.face([rot-w,rot+w,rot+upp*k+böj],grön.choice((10,5,3,2)))


def rabatt(x, d, z, r, färger=(1,2,3), n=14):
    """A small bed or tub of flowers."""
    for j in range(n):
        a, w = 2.4*j, r*sqrt((j+.5)/n)
        c = xyz(x+w*cos(a),d+w*sin(a),z+grön.uniform(.02,.1))
        for m,k,o in ((0,.075,-.05),(grön.choice(färger),.05,.035)):
            s, t = xyz(cos(a+o),sin(a+o),0)*k, xyz(-sin(a+o),cos(a+o),0)*k
            blom.face([c-s+upp*o,c-t+upp*o,c+s+upp*(o+.02),c+t+upp*(o+.02)],m)


def tulpan(x, d, z, m, k=1.):
    """A tulip: a cup from two crossed petals that opens a little at the top."""
    t, q = grön.uniform(0.,pi), xyz(x,d,z)
    for e in (xyz(cos(t),sin(t),0)*.045*k,xyz(-sin(t),cos(t),0)*.045*k):
        blom.face([q-e*.55,q+e*.55,q+e+upp*.1*k,q-e+upp*.1*k],m)


def planterat(vad):
    """Hand over what has been planted so far."""
    if löv.fs:
        löv.flush('Crown clusters • '+vad)['breeze'] = .34
    if barr.fs:
        barr.flush('Pine foliage • '+vad)['breeze'] = .3
    if blom.fs:
        blom.flush('Terrace flowers • '+vad)['breeze'] = .2
    if kvistar.vs:
        kvistar.draw('Stammar • '+vad,0,0,0)
        kvistar.__init__()


# --- The riverside park -----------------------------------------------------------------------------------------------
group('13  •  Parken')
PÅ = lambda x, d, h=0.: mark(x,d)+h
STIG = Linje([(8.24,-15.4),(7.3,-18.4),(4.7,-21.7),(1.5,-24.9),(-1.,-29.2),(-1.5,-34.6),(-.1,-40.4),(1.5,-46.),(1.7,-52.),(.6,-58.),(-1.4,-66.)],.4)
ALLÉ = Linje([(-12.6,-20.6),(-11.9,-25.),(-11.,-31.),(-11.1,-38.),(-12.7,-45.),(-14.6,-52.),(-16.2,-60.),(-17.,-66.)],.5)
TVÄR = Linje([(-11.,-33.),(-7.,-31.2),(-3.6,-29.8),(-.9,-29.6)],.4)                                  # from the avenue to the main path
HÖGER = Linje([(-.4,-39.6),(3.4,-37.4),(7.6,-37.6),(10.6,-36.6),(14.6,-32.),(20.,-28.4),(28.,-26.)],.4)       # from the main path past the café to the right
VÄG = Linje([(-12.23,-14.1),(-11.6,-16.4),(-12.4,-18.8),(-15.,-20.4),(-19.,-20.9),(-28.,-21.3),(-44.,-22.4)],.4)          # the street from the bridge
s0, s1 = SYD.nära(40.,12.), SYD.nära(-10.6,-15.4)
p = city_parts()
for linje,o0,o1,h in ((STIG,-.8,.8,.036),(ALLÉ,-.62,.62,.032),(TVÄR,-.5,.5,.028),(HÖGER,-.6,.6,.024)):
    band(p,linje.väg(steg=.55),o0,o1,'Grus',lambda x,d: PÅ(x,d,h),.1)
band(p,SYD.väg(s0,s1,.55),2.2,3.3,'Grus',lambda x,d: PÅ(x,d,.02),.1)
KAFÉ = (5.9,-29.2,-.16)                             # the café and its turn
q = Bit(p,*KAFÉ[:2],0.,KAFÉ[2])
for i,z in enumerate((.04,.08)):                    # its terrace, two steps up
    q.block(-.1,-1.15+.05*i,z/2-.05,6.1-.3*i,4.9-.3*i,z+.1,'Terrasten')
RUND = (11.4,-43.6)                                 # the round garden on the right
lathe(p,*RUND,[(-.1,3.9),(.04,3.9),(.04,0.)],'Grus',44,caps=False)
band(p,Linje([(11.3,-40.),(11.,-38.4),(10.7,-36.9)],.4).väg(steg=.5),-.5,.5,'Grus',lambda x,d: PÅ(x,d,.03),.1)
p.draw('Gravel',0,0,0)
p = city_parts()
band(p,VÄG.väg(steg=.6),-1.45,1.45,'Asfalt',lambda x,d: PÅ(x,d,.03),.1)
for o in (-1.95,1.45):
    band(p,VÄG.väg(steg=.6),o,o+.5,'Terrasten',lambda x,d: PÅ(x,d,.075),.12)
for i in range(13):
    x, d, a = VÄG.vid(3.4+1.7*i)
    Bit(p,x,d,PÅ(x,d,.036),a).block(0,0,0,.7,.07,.006,'Vit')
p.draw('Road bed',0,0,0)

# Tulips in strips that follow the path, one colour each.
RADER = ((1.5,1,18.6,44.),(2.5,3,19.,44.),(3.5,4,19.6,44.),(4.5,5,20.2,44.),(5.5,2,20.9,44.),(6.5,6,21.7,44.),(-1.5,2,28.9,46.),(-2.5,7,29.,46.),(-3.5,3,29.2,46.),(-4.5,1,29.4,46.),(-5.5,4,29.7,46.))
p = city_parts()
for o,m,a,b in RADER:
    o = -o                                          # the path runs towards the viewer, its left is our right
    band(p,STIG.väg(a,b,.5),o-.36,o+.36,'Jord',lambda x,d: PÅ(x,d,.05),.14)
    band(p,STIG.väg(a+.06,b-.06,.4),o-.3,o+.3,'Tulpanblad',lambda x,d: PÅ(x,d,.125),.09)
    for s in np.arange(a+.12,b-.1,.105):
        for k in range(6):
            x, d, _ = STIG.vid(s+grön.uniform(-.03,.03),o+(k-2.5)*.105+grön.uniform(-.02,.02))
            if grön.random() < .9:
                tulpan(x,d,PÅ(x,d,.13+grön.uniform(0.,.05)),m if grön.random() < .985 else 3)
p.draw('Tulpanrader',0,0,0)


def kafé(q, w=4.4, l=2.1, h=1.2):
    """The café pavilion: glass between white posts, striped awnings and a hipped copper roof with a lantern."""
    q.block(0,0,.1,w+.24,l+.24,.12,'Sten')
    q.block(0,0,.14+h/2,w-.1,l-.1,h,'Kaféglas')
    for f,span,out,side in sidor(q,w,l):
        n = 5 if side%2 == 0 else 3
        yta(f,-span/2+.04,span/2-.04,.14,.44,-out+.03,'Panel vit')
        for i in range(n+1):
            f.block((i/n-.5)*(span-.1),-out+.02,.14+h/2,.1,.1,h,'Lack vit')
        for z in (.44,.98):
            f.block(0,-out+.03,.14+z*h/1.2,span,.06,.045,'Lack vit')
        f.block(0,-out+.02,.14+h-.05,span+.06,.12,.12,'Lack vit')
        for i in range(n):                          # sash bars, and awnings over every bay
            u = ((i+.5)/n-.5)*(span-.1)
            if side == 0 and i == 2:                # the way in
                yta(f,u-.34,u+.34,.13,1.05,-out-.022,'Mörk')
                for s in (-1,1):
                    f.block(u+s*.3,-out-.06,.6,.06,.04,.92,'Lack vit')
                continue
            f.block(u+.03,-out+.03,.14+.73*h,.035,.05,.5*h,'Lack vit')
            if side in (0,3):
                m, k = ('Duk röd','Duk vit'), 7
                b = (span-.1)/n-.06
                for j in range(k):
                    a, c = u-b/2+b*j/k, u-b/2+b*(j+1)/k
                    ut = [(a,-out-.62,.14+h-.36),(c,-out-.62,.14+h-.36),(c,-out-.03,.14+h-.04),(a,-out-.03,.14+h-.04)]
                    f.face(ut,m[j%2])
                    f.face([(x,y,z-.012) for x,y,z in ut[::-1]],m[j%2])
                    yta(f,a,c,.14+h-.46,.14+h-.36,-out-.622,m[j%2])
                for s in (-1,1):
                    f.tube((u+s*b/2,-out-.6,.14+h-.37),(u+s*b/2,-out-.02,.14+h-.42),.01,'Järn',n=4)
    valm(q,w,l,.14+h,.62,'Koppar',.24)
    for s in (-1,1):                                # seams of the copper
        f = Bit(q,0,0,0,0. if s < 0 else pi)
        for i in range(12):
            u = (i-5.5)*.38
            t = min(1.,(w/2+.24-abs(u))/(l/2+.24))
            fals(f,(u,-l/2-.24,.14+h),(u,-l/2-.24+t*(l/2+.21),.14+h+t*.62),.03,'Koppar',.014)
    q.block(0,0,.14+h+.72,1.1,.46,.34,'Lack vit')
    for f,span,out,side in sidor(Bit(q,0,0,.14+h+.6),1.1,.46):
        for i in range(4 if side%2 == 0 else 2):
            c = 4 if side%2 == 0 else 2
            yta(f,((i+.1)/c-.5)*span,((i+.9)/c-.5)*span,.06,.24,-out-.006,'Kaféglas')
    valm(q,1.1,.46,.14+h+.9,.24,'Koppar',.08)
    q.vertical(0,0,.14+h+1.1,.14+h+1.5,.02,'Guld',.006,n=6)


def kärra(p, x, d, z, a):
    """An ice-cream cart under a parasol."""
    q = Bit(p,x,d,z,a)
    q.block(0,0,.27,.5,.28,.26,'Lack vit')
    q.block(0,-.145,.27,.5,.01,.09,'Lack turkos')
    for s in (-1,1):
        q.tube((-.12,s*.13,.13),(-.12,s*.17,.13),.13,'Gummi',n=10)
    q.tube((.25,0,.36),(.46,0,.42),.013,'Järn',n=4)
    parasoll(p,*q.plats(0.,.02)[:2],z+.12,'Lack turkos',.42,.86)


def filt(p, x, d, z, a, m, n=2):
    """A picnic on a blanket."""
    q = Bit(p,x,d,z,a)
    q.block(0,0,.012,.9,.62,.02,m)
    for i in range(-2,3):
        yta_ = [(i*.18-.03,-.31,.026),(i*.18+.03,-.31,.026),(i*.18+.03,.31,.026),(i*.18-.03,.31,.026)]
        q.face(yta_,'Duk vit')
    for i in range(n):
        sitter(q,(-.26,.24,.0)[i],(.08,-.05,.2)[i],.01,dice.choice(KLÄDER))
        q.tube(((-.26,.24,.0)[i],(.0,-.1,.12)[i],.05),((-.1,.4,.18)[i],(-.2,-.24,.0)[i],.03),.03,'39506a',n=4)
    q.block(.02,-.14,.07,.17,.12,.1,'Teak')


def hund(p, x, d, z, a, m):
    q = Bit(p,x,d,z,a)
    q.tube((-.1,0,.13),(.1,0,.14),.045,m,.05,6)
    q.tube((.1,0,.17),(.19,0,.2),.036,m,.02,6)
    q.tube((-.1,0,.15),(-.17,0,.24),.012,m,.006,4)
    for u in (-.08,.08):
        for s in (-1,1):
            q.vertical(u,s*.026,0,.12,.013,m,n=4)


p, folk = city_parts(), []
q = Bit(p,*KAFÉ[:2],.08,KAFÉ[2])
kafé(q)
p.draw('Kaféet',0,0,0)
p = city_parts()
q = Bit(p,*KAFÉ[:2],.095,KAFÉ[2])
for i,(u,v,g,m) in enumerate(((-2.35,-1.95,2,'Duk röd'),(-1.2,-2.9,3,'Duk gul'),(.35,-2.35,2,'Duk röd'),(1.6,-3.0,3,'Duk gul'),(2.3,-1.9,2,'Duk röd'),(-2.5,-3.2,0,None),(.2,-3.25,2,None))):
    x, d, z = q.plats(u,v)
    bord(p,x,d,z,.5*i,g)
    if m:
        parasoll(p,x,d,z,m,.56,.92)
står(q,-.3,-1.35,0.,'eff0ea')
for u,v in ((-2.95,-3.45),(2.75,-3.45),(-.95,-1.3),(.95,-1.3)):         # tubs of flowers
    x, d, z = q.plats(u,v)
    lathe(p,x,d,[(z-.02,.15),(z+.2,.2),(z+.2,.17),(z+.17,.17)],'Skorsten',10)
    rabatt(x,d,z+.2,.19,(1,3,4))
for u in (-3.0,2.8):
    stolpe(p,*q.plats(u,-.4),1.15,20.)
lampor += [(q.plats(-1.2,-1.75,1.02),16.),(q.plats(1.2,-1.75,1.02),16.)]
x, d, z = q.plats(-3.,-2.4)                         # a flagpole beside the terrace
lathe(p,x-.45,d-.2,[(0.,.05),(3.1,.022),(3.13,.045),(3.18,.045),(3.2,.01)],'Vit',8)
flaggor.append((x-.45,d-.2,3.08,.84))
kärra(p,2.35,-24.7,PÅ(2.35,-24.7),.8)
for s,o,a,g in ((3.4,1.28,0.,2),(9.4,1.24,0.,1),(12.6,-1.24,pi,2),(15.2,1.24,0.,0)):            # benches along the main path
    x, d, v = STIG.vid(s,o)
    bänk(p,x,d,PÅ(x,d),v+a,g)
for x_,g in ((13.,2),(16.6,0),(20.,1),(25.6,2),(31.,1),(1.2,1),(-.6,2)):                             # and along the river
    x, d, v = SYD.vid(SYD.nära(x_,float(np.interp(x_,(-2.,3.6,11.,22.,42.),(-19.,-16.6,-8.4,1.5,13.)))),3.62)
    bänk(p,x,d,PÅ(x,d),v,g)
for s,o,a,g in ((9.6,.95,0.,1),(17.6,-.95,pi,2),(27.,.95,0.,0),(33.6,-.95,pi,1)):
    x, d, v = ALLÉ.vid(s,o)
    bänk(p,x,d,PÅ(x,d),v+a,g)
for i,s in enumerate((2.2,7.4,12.,17.2,23.4,29.4,35.8,42.)):
    x, d, _ = STIG.vid(s,-.95 if i%2 else .95)
    stolpe(p,x,d,PÅ(x,d),1.3,26.)
for i,s in enumerate((5.,13.5,22.,30.5)):
    x, d, _ = ALLÉ.vid(s,.84 if i%2 else -.84)
    stolpe(p,x,d,PÅ(x,d),1.3,22. if i < 3 else 0.)
for i,x_ in enumerate((-4.9,.6,14.6,19.,24.2,30.)):
    x, d, _ = SYD.vid(SYD.nära(x_,float(np.interp(x_,(-6.,-1.4,3.6,11.,22.,42.),(-19.,-19.,-16.6,-8.4,1.5,13.)))),1.95)
    stolpe(p,x,d,PÅ(x,d),1.25,22.)
for i,s in enumerate((5.,11.,17.)):
    x, d, _ = VÄG.vid(s,1.75)
    stolpe(p,x,d,PÅ(x,d,.07),1.5,26. if i < 2 else 0.)
for x,d,a,m,f in ((*STIG.vid(6.1,.3),'Lack röd','f1e6d2'),(*STIG.vid(20.6,-.34),'Lack blå','c9503f'),(*STIG.vid(38.2,.3),'Lack turkos','e2ad55'),(*VÄG.vid(8.4,1.1),'Lack gul','3f6a8f'),(*HÖGER.vid(6.,.1),'Lack grön','d98a70')):
    cykel(p,x,d,PÅ(x,d,.036),a+(0. if f in ('c9503f','3f6a8f','d98a70') else pi),m,f)
for x_,o,k,m,f in ((9.8,2.6,0.,'Lack grön','8d5f86'),(18.2,2.9,pi,'Lack röd','39506a'),(28.2,2.6,0.,'Lack blå','e2ad55')):
    x, d, v = SYD.vid(SYD.nära(x_,float(np.interp(x_,(3.6,11.,22.,42.),(-16.6,-8.4,1.5,13.)))),o)
    cykel(p,x,d,PÅ(x,d,.02),v+k,m,f)
for x,d,a,m,f in ((*STIG.vid(14.2,.25),'39506a','c9503f'),(*STIG.vid(26.,.3),'8d5f86','f1e6d2'),(*ALLÉ.vid(15.4,.1),'5e7f63','e2ad55'),(*SYD.vid(SYD.nära(6.,-14.6),2.7),'c9503f','3f6a8f')):
    barnvagn(p,x,d,PÅ(x,d,.036),a+pi,m,f)
for i,(x,d) in enumerate(((7.1,-23.6),(7.35,-23.7),(7.6,-23.8),(7.85,-23.9),(-9.1,-22.4),(-8.85,-22.45))):          # bicycles on their stands
    cykel(p,x,d,PÅ(x,d),1.1+.06*(i%3),('Lack röd','Lack blå','Lack gul','Lack turkos','Lack grön','Lack orange')[i])
filt(p,11.8,-22.6,PÅ(11.8,-22.6),.5,'Duk röd',3)
filt(p,-8.6,-26.6,PÅ(-8.6,-26.6),-.3,'Lack blå',2)
filt(p,15.4,-14.4,PÅ(15.4,-14.4),.9,'Duk gul',2)
hund(p,*STIG.vid(10.3,-.4)[:2],PÅ(*STIG.vid(10.3,-.4)[:2],.036),.9,'And brun')
hund(p,12.7,-21.9,PÅ(12.7,-21.9),2.6,'Mörk')
folk += [(*STIG.vid(s,o)[:2],PÅ(*STIG.vid(s,o)[:2],.036),n) for s,o,n in ((1.6,.3,2),(4.6,-.3,3),(10.6,-.1,1),(16.4,-.3,2),(22.4,.35,2),(28.,-.35,2),(31.4,.3,3),(36.8,-.3,2),(41.,.2,2))]
folk += [(*ALLÉ.vid(s,o)[:2],PÅ(*ALLÉ.vid(s,o)[:2],.032),n) for s,o,n in ((3.4,.2,2),(11.6,-.2,2),(20.8,.2,1),(25.6,-.1,2),(32.,.2,2))]
folk += [(*HÖGER.vid(s,o)[:2],PÅ(*HÖGER.vid(s,o)[:2],.024),n) for s,o,n in ((3.,.2,2),(9.4,-.2,2),(16.,.1,2),(22.,-.2,3))]
folk += [(*SYD.vid(s,2.75)[:2],PÅ(*SYD.vid(s,2.75)[:2],.02),n) for s,n in ((s0+3.,2),(s0+9.4,1),(s0+14.6,3),(s0+19.,2),(s0+25.4,2),(s0+30.6,2),(s0+45.5,2),(s0+49.8,3),(s0+53.,1))]
folk += [(*TVÄR.vid(4.6,0.)[:2],PÅ(*TVÄR.vid(4.6,0.)[:2],.03),2),(8.9,-41.6,.04,2),(13.9,-45.,.04,3),(12.9,-41.4,.04,1),(*q.plats(-1.7,-1.2)[:2],.1,2),(2.9,-24.1,PÅ(2.9,-24.1),3)]
x, d = RUND                                         # the round garden: rings of tulips about a basin
lathe(p,x,d,[(-.05,.9),(.3,.9),(.36,.96),(.42,.96),(.42,.8),(.3,.8)],'Sten',28)
lathe(p,x,d,[(.3,.12),(.62,.1),(.66,.36),(.74,.42),(.74,.36),(.7,.1),(1.,.07),(1.04,.18),(1.1,.2),(1.1,.02)],'Ljussten',18)
lathe(p,x,d,[(.33,.81),(.34,0.)],'Stål',28,caps=False)
for r0,r1,m in ((1.7,2.05,2),(2.05,2.4,1),(2.4,2.75,3)):
    for i in range(4):
        a0, a1 = pi/2*i+.24, pi/2*(i+1)-.24
        steg = [a0+(a1-a0)*j/12 for j in range(13)]
        for a,b in zip(steg,steg[1:]):
            p.face([(x+r*cos(t),d+r*sin(t),.12) for r,t in ((r0,a),(r1,a),(r1,b),(r0,b))],'Tulpanblad')
        for _ in range(round((r1-r0)*(a1-a0)*(r0+r1)/2*95)):
            r, t = grön.uniform(r0+.04,r1-.04), grön.uniform(a0+.02,a1-.02)
            tulpan(x+r*cos(t),d+r*sin(t),.13+grön.uniform(0.,.04),m)
        for r in (1.62,2.83) if m == 2 else ():     # low hedges of box
            balk(p,[(x+r*cos(t),d+r*sin(t),.02) for t in steg],.12,.17,'Buxbom')
for a in (.0,pi/2,pi,3*pi/2):
    bänk(p,x+3.5*cos(a+.78),d+3.5*sin(a+.78),.03,a+.78-pi/2,1 if a < 2. else 0)
p.draw('Livet i parken',0,0,0)
strollers('Flanörer i parken',29,folk,KLÄDER,.4)

# Trees round the open middle of the park.
for i,s in enumerate((3.2,7.4,11.6,15.8,20.,24.2,28.6,33.)):
    for k in (-1,1):
        if (i,k) not in ((0,1),(2,1)):
            x, d, _ = ALLÉ.vid(s,1.75*k)
            lövträd(x,d,PÅ(x,d),grön.uniform(3.2,3.7),1.,LIND)
for x,d,h,b,t in ((-18.6,-16.9,3.,1.,LIND),(-23.,-17.2,3.1,1.,LIND),(-18.4,-27.4,4.1,1.15,EK),(-19.4,-37.,3.9,1.1,LIND),(17.4,-23.2,4.1,1.2,BLODBOK),(23.6,-17.6,3.7,1.1,LIND),(21.8,-34.4,3.9,1.15,EK),(16.2,-30.2,3.4,1.,LIND),
                  (19.6,-50.6,3.6,1.1,LIND),(25.4,-24.6,3.6,1.,LIND),(14.2,-53.4,3.4,1.05,LIND),(21.6,-41.4,3.7,1.1,LIND),(-20.6,-45.4,3.8,1.1,LIND),(-10.6,-19.7,2.2,1.15,KÖRSBÄR),(11.4,-17.3,2.2,1.15,KÖRSBÄR),(16.1,-40.8,2.3,1.2,KÖRSBÄR),(17.,-45.8,2.4,1.2,KÖRSBÄR),(9.4,-50.4,2.2,1.2,KÖRSBÄR),
                  (16.4,-9.4,3.1,1.,LIND),(22.6,-4.4,3.2,1.,LIND),(34.4,4.6,3.2,1.,LIND)):
    lövträd(x,d,PÅ(x,d),h,b,t)
for x,d,h,n in ((10.5,-26.4,3.3,1),(12.1,-28.3,3.,2),(9.7,-24.4,2.7,1),(13.6,-25.4,3.2,1),(28.4,-.2,3.2,2),(-16.6,-44.6,3.5,2),(20.4,-12.6,3.2,2),(-15.9,-31.4,3.3,1)):
    björk(x,d,PÅ(x,d),h,n)
for x,d,r,t in ((9.7,-27.4,.42,None),(10.4,-30.8,.46,KÖRSBÄR),(11.4,-30.2,.4,None),(8.6,-25.9,.4,LIND),(-9.7,-23.6,.4,None),(-10.,-28.6,.36,SLY),(14.9,-28.,.5,BLODBOK),(18.9,-28.4,.5,None),(-13.4,-24.2,.42,KÖRSBÄR),(-8.9,-19.9,.34,LIND),
                (13.6,-19.,.42,None),(15.9,-20.2,.4,KÖRSBÄR),(18.8,-41.,.5,None),(20.4,-46.4,.5,None),(-18.,-32.,.5,None),(-15.2,-37.6,.44,KÖRSBÄR),(-18.6,-22.8,.42,None)):
    buske(x,d,PÅ(x,d)-.04,r,t)
for a,b,n in ((1.6,-18.1,9),(4.4,-15.9,6),(-5.4,-19.,3),(9.6,-10.2,7),(12.9,-6.4,8),(18.4,-1.4,8),(-9.3,-17.2,4),(25.,3.6,7),(-15.6,-11.9,6),(-21.,-11.7,8)):         # reeds along the bank
    for _ in range(n):
        x, d = a+grön.uniform(-.8,.8), b+grön.uniform(-.3,.3)
        if SYD.in_(x,d) < .7:
            vass(x,d,VATTEN-.1,.6,12)
for x,d,rx,rd,m,n in ((-13.9,-27.6,1.5,2.2,3,170),(-15.6,-40.2,1.7,2.4,8,190),(-9.2,-25.4,.9,1.,2,90),(12.6,-24.4,1.6,1.3,2,170),(17.6,-25.,1.9,1.4,3,170),(14.4,-34.4,1.6,1.1,8,150),(20.6,-36.6,1.7,1.4,2,130),(9.6,-19.4,.9,.8,3,90),
                    (-4.6,-25.6,1.7,.7,2,130),(.4,-22.6,1.1,.4,3,80),(17.6,-11.2,1.6,.7,2,110),(23.8,-6.2,1.5,.8,3,90),(12.6,-48.9,1.7,.8,2,130),(-18.9,-19.4,1.4,.5,2,80)):          # daffodils and wild anemones in the grass
    for _ in range(n):
        a, r = grön.uniform(0.,tau), sqrt(grön.random())
        u, v = x+rx*r*cos(a), d+rd*r*sin(a)
        c, k = xyz(u,v,PÅ(u,v,grön.uniform(.05,.1))), grön.uniform(.032,.05)
        s, t = xyz(cos(a),sin(a),0)*k, xyz(-sin(a),cos(a),0)*k
        blom.face([c-s,c-t,c+s+upp*.02,c+t+upp*.02],m)
planterat('Parken')

# --- The islet --------------------------------------------------------------------------------------------------------
group('10  •  Slottet')
p, folk = city_parts(), []
for u,v in ((-5.75,-5.6),(-5.75,-3.4),(-5.75,-1.2),(-5.75,1.),(-5.75,3.2),(-5.75,5.4),(5.75,-4.6),(5.75,-2.4),(5.75,-.2),(5.75,2.)):          # clipped yews along the lawns
    lathe(p,*S(u,v),[(HOLME-.02,.2),(HOLME+.12,.27),(HOLME+.5,.17),(HOLME+.84,.02)],'Buxbom',9)
for u,a in ((-2.3,0.),(2.3,0.)):                    # beds of flowers on both sides of the gate
    x, d = S(u,-6.35)
    Bit(p,x,d,HOLME,GATA).block(0,0,.03,1.9,.5,.1,'Jord')
    for i in range(11):
        rabatt(*S(u-.84+.168*i,-6.35),HOLME+.08,.19,(1,2,3),9)
x, d = S(-6.05,-7.0)                                # the flagpole at the corner
lathe(p,x,d,[(HOLME-.02,.16),(HOLME+.1,.16),(HOLME+.12,.055),(HOLME+3.5,.022),(HOLME+3.52,.05),(HOLME+3.58,.05),(HOLME+3.61,.01)],'Vit',9)
flaggor.append((x,d,HOLME+3.46,1.02))
for u,v,w in ((-1.5,-7.5,16.),(-6.45,-2.2,16.),(6.4,-3.,16.),(-6.45,3.6,16.),(6.4,3.6,0.)):
    x, d = S(u,v)
    stolpe(p,x,d,HOLME,1.1,w)
for u,v,a,g in ((-3.4,-7.15,0.,2),(3.5,-7.15,0.,1),(-5.95,2.1,-pi/2,1),(-5.95,-4.5,-pi/2,2)):
    bänk(p,*S(u,v),HOLME,GATA+a,g)
folk += [(*S(u,v),HOLME+.04,n) for u,v,n in ((.35,-6.2,2),(-.5,-7.1,3),(-4.6,-7.1,1),(-6.6,-.4,2),(4.6,-7.1,2),(6.5,-1.,2),(-6.6,4.6,2),(1.6,-7.3,1))]
p.draw('Holmen',0,0,0)
strollers('Besökare på holmen',41,folk,KLÄDER,.36)
planterat('Holmen')

# --- The north bank ---------------------------------------------------------------------------------------------------
group('14  •  Norra stranden')


def stadshus(q, w, l, n, vägg, tak, form='sadel', butik='Duk röd'):
    """A plaster house of n storeys above its shops. The front looks towards -v."""
    h, karm = .56+.46*n, 'Ljussten' if vägg in ('Vit','Puts vit') else 'Vit'
    q.block(0,0,h/2-.15,w,l,h+.3,vägg)
    q.block(0,0,.02,w+.05,l+.05,.2,'Sten')
    q.block(0,0,.585,w+.05,l+.05,.045,karm)
    q.block(0,0,h-.035,w+.1,l+.1,.07,karm)
    for f,span,out,side in sidor(q,w,l):
        if side == 2:
            continue
        k = max(2,round(span/.4))
        for i in range(k):
            u = ((i+.5)/k-.5)*(span-.14)
            for j in range(n):
                ruta(f,u,-out,.7+.46*j,.19,.28,karm,2 if side == 0 else 1)
            if side == 0:
                dörr = i == k//2
                yta(f,u-.15,u+.15,.12 if dörr else .2,.5,-out-.028,'Mörk' if dörr else dice.choice(('Fönster','Kaféglas','cool')))
                yta(f,u-.175,u+.175,.12,.525,-out-.014,karm)
                if butik and not dörr:
                    m = butik if i%2 else 'Duk vit'
                    f.face([(u-.17,-out-.2,.44),(u+.17,-out-.2,.44),(u+.17,-out-.03,.54),(u-.17,-out-.03,.54)],m)
                    yta(f,u-.17,u+.17,.4,.44,-out-.2,m)
            elif i%2:
                ruta(f,u,-out,.2,.19,.26,karm)
    r = .42*l
    if form == 'sadel':
        sadel(q,l,w,h,r,tak,vägg,.09,pi/2)
    elif form == 'gavel':                           # a gable towards the river
        r = .5*w
        sadel(q,w,l,h,r,tak,vägg,.09)
        for u,z in ((0.,.12),(-.2*w,.12),(.2*w,.12),(0.,.62))[:1 if w < 2.3 else 4]:
            ruta(q,u,-l/2,h+z,.2,.28,karm,2)
    elif form == 'mansard':
        rings(q,[rekt(w/2+.1,l/2+.1,h-.02),rekt(w/2+.1,l/2+.1,h+.02),rekt(w/2-.16,l/2-.16,h+.5),rekt(max(.05,w/2-.75),.05,h+.8)],tak)
        r = .8
    else:
        valm(q,w,l,h,r,tak,.11)
    if form in ('sadel','valm','mansard'):          # dormers, and the seams of a metal roof
        k = max(1,round(w/1.05))
        for i in range(k):
            u, y = ((i+.5)/k-.5)*(w-.7), -l/2+.17
            q.block(u,y+.18,h+.25,.27,.42,.36,vägg if form != 'mansard' else tak)
            yta(q,u-.085,u+.085,h+.13,h+.36,y-.04,dice.choice(RUTOR))
            rings(q,[rekt(.18,.27,h+.42,u,y+.16),rekt(.18,.27,h+.45,u,y+.16),rekt(.02,.2,h+.58,u,y+.2)],tak)
        if form == 'sadel' and tak in ('Svartplåt','Rödplåt','Koppar'):
            k = round(w/.26)
            for i in range(k+1):
                u = (i/k-.5)*w
                fals(q,(u,-l/2-.09,h-.076),(u,0.,h+r),.02,tak,.012)
    for i in range(1+(w > 2.7)):
        u = (.3-.62*i)*w*(.3 if form == 'gavel' else 1.)
        q.block(u,.12*l,h+r/2+.16,.2,.26,r+.14,'Skorsten' if tak != 'Panna' else 'Tegel')
        q.block(u,.12*l,h+r+.25,.25,.31,.05,'Mörk')


p, folk = city_parts(), []
GATOR = (NORR.nära(-21.4,6.4),2.25),(NORR.nära(9.9,17.2),1.5)          # Storgatan and the street from the small bridge
stil = (('Puts gul','Svartplåt','sadel','Duk röd'),('Puts grå','Panna','sadel','Duk gul'),('Puts terrakotta','Svartplåt','mansard',None),('Puts vit','Panna','gavel','Duk röd'),('Puts ljusgul','Koppar','valm','Duk gul'),
        ('Tegel','Svartplåt','sadel',None),('Puts rosa','Panna mörk','sadel','Duk gul'),('Puts gul','Rödplåt','mansard','Duk röd'),('Puts grå','Svartplåt','valm',None),('Puts vit','Rödplåt','sadel','Duk röd'),
        ('Puts terrakotta','Panna','gavel','Duk gul'),('Puts grön','Svartplåt','sadel','Duk röd'),('Puts ljusgul','Panna','sadel',None))
rad = Random(77)
s, slut, i = NORR.nära(-36.,3.4), NORR.nära(36.,26.), 0
while s < slut:
    w, n = rad.choice((2.1,2.4,2.7,3.1,3.5)), rad.choice((2,2,3,3,2))
    hinder = next((g for g,b in GATOR if s+w > g-b and s < g+b),None)
    if hinder is not None:
        w = hinder-dict(GATOR)[hinder]-s            # a narrow house fills the row up to the street
        if w < 1.4:
            s = hinder+dict(GATOR)[hinder]
            continue
    vägg, tak, form, butik = stil[i%len(stil)]
    l = rad.uniform(2.1,2.5)
    x, d, a = NORR.vid(s+w/2,4.2+l/2+rad.choice((0.,0.,.12)))
    if syns(x,d,3.2):
        stadshus(Bit(p,x,d,Z(d),a),w-.02,l,n if form != 'gavel' else 3,vägg,tak,form,butik)
    s, i = s+w+(.0 if rad.random() < .8 else .5), i+1
p.draw('Husen vid ån',0,0,0)
p = city_parts()                                    # the two streets that lead on from the bridges
for gata,b in ((Linje([(-21.3,6.5),(-22.9,10.1),(-25.4,15.7),(-29.,24.)],.5),1.5),(Linje([(9.9,17.7),(11.3,20.6),(12.4,24.4),(13.4,29.)],.5),.85)):
    band(p,gata.väg(steg=.7),-b,b,'Asfalt',lambda x,d: Z(d)+.0,.1)
    for o in (-b-.55,b):
        band(p,gata.väg(steg=.7),o,o+.55,'Terrasten',lambda x,d: Z(d)+.04,.12)
p.draw('Road bed',0,0,0)
p = city_parts()
for k,s in enumerate(np.arange(NORR.nära(-33.,3.8),NORR.nära(33.,24.),1.75)):
    x, d, a = NORR.vid(s,.95)
    if any(abs(s-g) < b+.3 for g,b in GATOR) or not syns(x,d,1.):
        continue
    if k%2:
        stolpe(p,x,d,Z(d),1.1,20. if not -5. < x < 4. else 0.)
        if k%4 == 3:
            bänk(p,*NORR.vid(s,1.05)[:2],Z(d)+.02,a,dice.choice((0,1,2)))
    else:
        lövträd(x,d,Z(d),grön.uniform(1.75,2.1),1.05,LIND if k%3 else SLY,20,8,.78,.36)
    if k%3 == 0:
        folk.append((*NORR.vid(s+.8,1.75)[:2],Z(d)+.03,dice.choice((1,2,2,3))))
for x_,y,m,k,g in ((-26.6,4.6,'Mahogny','Lack blå',0),(-15.4,9.2,'Lack vit','Lack röd',1),(-13.6,10.8,'Mahogny','Lack grön',0),(13.6,16.6,'Mahogny','Lack röd',2),(16.2,16.7,'Lack vit','Lack blå',0),(18.6,17.4,'Lack blå','Duk vit',1),(23.4,19.6,'Mahogny','Lack grön',0),(25.6,20.6,'Lack vit','Lack röd',0)):
    x, d, a = NORR.vid(NORR.nära(x_,y),-.52)        # launches moored along the quay
    snipa(Bit(p,x,d,float(älv(x,d)),a+(pi if x_ < 0. else 0.),1.1),m,k,g)
for x,d,h in ((8.3,19.6,1.7),(9.,21.6,1.5),(13.9,21.,1.6),(-21.2,12.6,1.6),(-26.4,12.4,1.7)):     # small trees by the two streets
    lövträd(x,d,Z(d)-.04,h,1.05,LIND,18,8,.8,.32)
for x,d in ((7.6,18.9),(8.6,20.6),(-20.9,11.4)):
    buske(x,d,Z(d)-.06,.32)
p.draw('Kajen i norr',0,0,0)
planterat('Norra kajen')
for i,(x_,y,k,m) in enumerate(((-28.4,4.4,0.,'Lack röd'),(-17.4,7.8,pi,'Lack vit'),(-11.6,12.6,0.,'Lack blå'),(12.6,16.6,pi,'Lack gul'),(18.4,17.4,0.,'Lack vit'),(24.6,20.,pi,'Lack röd'))):          # cars along the quay
    x, d, a = NORR.vid(NORR.nära(x_,y),2.65+.6*(k > 0))
    saloon('Bil vid kajen',x,d,Z(d)+.03,.95,a+k,m)
for i,(u,v,k,m) in enumerate(((-7.6,-.5,0.,'Lack röd'),(1.1,-.5,0.,'Lack vit'),(4.7,.5,pi,'Lack blå'))):                 # and on the street bridge
    x, d, _ = STOR.plats(u,v)
    saloon('Bil på bron',x,d,däck2(u)+.01,.95,STOR.vrid+k,m)
saloon('Bil på vägen',*VÄG.vid(7.6,-.62)[:2],PÅ(*VÄG.vid(7.6,-.62)[:2],.04),.95,VÄG.vid(7.6)[2]+pi,'Lack gul')
strollers('Folk vid norra kajen',53,folk,KLÄDER,.36)
p = city_parts()


def buss(q, m='Lack grön', L=2.6, B=.6, H=.68):
    """A city bus, its nose towards +u."""
    q.block(0,0,.1+H/2,L,B,H,m)
    q.block(0,0,.1+H,L-.1,B-.06,.05,'Lack vit')
    for f,span,out,side in sidor(Bit(q,0,0,.1),L,B):
        k = 7 if side%2 == 0 else 1
        for i in range(k):
            yta(f,((i+.06)/k-.5)*(span-.08),((i+.94)/k-.5)*(span-.08),.29,.58,-out-.01,'Fönster' if i%3 == 1 else 'cool')
        yta(f,-span/2+.02,span/2-.02,.17,.22,-out-.008,'Lack vit')
    for u in (-.31*L,.31*L):
        for s in (-1,1):
            q.tube((u,s*(B/2-.06),.13),(u,s*(B/2+.012),.13),.13,'Gummi',n=12)
            q.tube((u,s*(B/2),.13),(u,s*(B/2+.016),.13),.06,'Stål',n=8)


x, d, _ = STOR.plats(-3.1,.5)
buss(Bit(p,x,d,däck2(-3.1)+.01,STOR.vrid+pi))
for u,v,k,m,f in ((3.,-.95,0.,'Lack turkos','c9503f'),(-5.4,.98,pi,'Lack röd','f1e6d2'),(7.9,.95,pi,'Lack blå','5e7f63')):
    x, d, _ = STOR.plats(u,v)
    cykel(p,x,d,däck2(u)+.01,STOR.vrid+k,m,f)
p.draw('Bussen',0,0,0)

# --- The town ---------------------------------------------------------------------------------------------------------
group('15  •  Staden')


def svampen(h):
    """The water tower: a round shaft that opens into a wide bowl with a flat top, and a round lookout on it."""
    b = city_parts()
    lathe(b,0,0,[(-.02*h,.098*h),(.02*h,.085*h),(.3*h,.071*h),(.48*h,.069*h),(.57*h,.081*h),(.64*h,.112*h),(.71*h,.172*h),(.78*h,.25*h),(.85*h,.33*h),(.9*h,.386*h),(.928*h,.408*h),(.945*h,.414*h),(.965*h,.41*h),(.972*h,.396*h)],'Puts vit',48)
    lathe(b,0,0,[(.968*h,.2*h),(1.018*h,.2*h)],'Kaféglas',28,caps=False)
    lathe(b,0,0,[(1.016*h,.232*h),(1.034*h,.232*h),(1.046*h,.2*h)],'Svartplåt',28)
    lathe(b,0,0,[(1.04*h,.06*h),(1.075*h,.06*h)],'Puts vit',12)
    b.vertical(0,0,h,1.2*h,.007*h,'Järn',n=4)
    for i in range(24):                             # rail round the terrace
        b.vertical(.375*h*cos(tau*i/24),.375*h*sin(tau*i/24),.97*h,.995*h,.003*h,'Vit',n=3)
    return b


def stationen():
    """The old station: a long plaster house with a taller middle, a clock and a roof over its platform."""
    b = city_parts()
    for u,w,h,l in ((0.,1.7,1.72,1.5),(-2.35,3.,1.12,1.2),(2.35,3.,1.12,1.2)):
        b.block(u,0,h/2-.2,w,l,h+.4,'Puts ljusgul')
        b.block(u,0,h-.04,w+.1,l+.1,.07,'Vit')
        b.block(u,0,.58,w+.05,l+.05,.05,'Vit')
        valm(b,w,l,h,.5 if u else .62,'Svartplåt',.12,u)
        k = 4 if u == 0 else 7
        for i in range(k):
            x = u+((i+.5)/k-.5)*(w-.1)
            for z in ((.14,.7,1.22) if u == 0 else (.14,.7)):
                ruta(b,x,-l/2,z,.19,.31,'Vit',1)
    b.tube((0,-.9,1.95),(0,-.7,1.95),.17,'Vit',n=16)
    b.block(0,-.72,1.93,.5,.3,.5,'Puts ljusgul')
    b.block(0,-.905,1.98,.02,.02,.13,'Mörk')
    b.block(.035,-.905,1.95,.08,.02,.02,'Mörk')
    b.block(0,-1.3,.82,6.4,.62,.05,'Svartplåt')
    for i in range(7):
        b.vertical((i-3)*1.,-1.3,-.1,.8,.025,'Järn',n=5)
    return b


def tåget():
    """A platform, two tracks and a red train under its wires."""
    b = city_parts()
    b.block(0,.85,.12,10.,.7,.24,'Terrasten')
    b.block(0,-.4,.02,19.,1.7,.12,'Skorsten')
    for v in (0.,-.8):
        for s in (-1,1):
            b.block(0,v+s*.13,.1,19.,.03,.05,'Stål')
        b.tube((-9.4,v,1.16),(9.4,v,1.16),.008,'Järn',n=3)
    for i in range(4):
        u = (i-1.5)*2.2-.6
        b.block(u,0,.47,2.13,.44,.46,'Lack röd')
        b.block(u,0,.72,2.04,.36,.06,'Stål')
        b.block(u,0,.2,1.9,.34,.12,'Mörk')
        yta(b,u-1.066,u+1.066,.44,.64,-.224,'Lack vit')
        for j in range(7):
            yta(b,u+(j-3)*.29-.12,u+(j-3)*.29+.12,.46,.62,-.228,'Fönster' if (i+j)%3 else 'cool')
    for i in range(7):                              # masts of the overhead line
        u = (i-3)*2.9
        b.vertical(u,-1.3,0.,1.34,.028,'Järn',n=5)
        b.tube((u,-1.3,1.28),(u,.05,1.2),.016,'Järn',n=4)
    return b


x, d = stad.spot(6.95,.4345)
stad.put(svampen(4.6),x,d,0.,name='Svampen',haze=.1,flood=.4,clear=.9)
SVAMP = x, d
x, d = stad.spot(-15.6,.4495)
STATION = x, d
stad.put(stationen(),x,d,.1,name='Stationen',haze=.07,flood=.25,scale=1.)
stad.put(tåget(),x+.25,d-2.5,.1,name='Tåget',haze=.05)
stad.reserve(x+.6,d-6.6,17.,5.4,.1)
_slag = Random(8)


def kvarter(x, d):
    """What a block holds: closed blocks by the river, then villas and copses, and at last fields."""
    if d < 34.:
        return _slag.choice(('old','quarter','quarter','quarter','park'))
    if d < 56.:
        return _slag.choice(('quarter','villas','villas','copse','estate','quarter','park'))
    return _slag.choice(('villas','copse','copse','field','villas','copse','estate' if abs(x) > 12. else 'villas'))


stad.fill(kvarter,where=lambda x,d: NORR.in_(x,d) > 7.6 and all(abs(NORR.nära(x,d)-g) > b+.2 or d > 30. for g,b in GATOR),fit=True,apron=.5,walls=('f1ebde','e9cf98','d8a27f','ecdfc0','d7d3ca','b06a50'),roofs=('94503a','5a5f68','767b82','4d5563','7d4437'),
          trees=('3f5f33','557a3c','6d8c48','35543a'),floors=(2,3,3,4),roof=('gable','hip','gable','flat'),lit=.32,lamps=0,rise=.5,slabs=(4,5,6))
stad.stats()
löv = Batch([bd._fade(foliage('Dis '+h,h),stad.haze,stad.sky) for h in ('34512c','4c7434','69983d','88af4b','a9c45a','8bad5e','a9c56c','c0d381','cbb06a','3b6539','6e9040')])
x, d = SVAMP                                        # the wood round the foot of the water tower
for i in range(13):
    a, r = 2.4*i, .9+.17*i
    X, D = x+r*cos(a), d+.7*r*sin(a)-.7
    lövträd(X,D,stad.ground(X,D),grön.uniform(1.,1.45),1.15,EK if i%3 else LIND,11,7,.9,.2)
x, d = STATION                                      # and the trees before the station
for i,(u,v) in enumerate(((-7.6,-4.6),(-6.7,-5.8),(-5.4,-4.8),(5.6,-5.2),(6.6,-4.4),(7.7,-5.6),(-8.6,.4),(8.4,.6))):
    X, D = x+u, d+v
    if i%3 == 1:
        björk(X,D,stad.ground(X,D),1.3,1,10,6)
    else:
        lövträd(X,D,stad.ground(X,D),grön.uniform(1.05,1.35),1.1,LIND,12,7,.9,.26)
planterat('Staden')

# --- The horizon: two dark forests and a low ridge, each paler than the one before ------------------------------------
bd.hills('Skogen',[(-40,.62),(-27,.72),(-20,.6),(-14,.78),(-8,.7),(-3,.62),(3,.74),(8,.66),(13,.8),(19,.66),(26,.78),(40,.62)],d=108.,foot=.411,haze=.13,detail=.8,seed=31,canopy=.17,mist=0.,woods=('26402f','3f5d3c'))
bd.hills('Skogen längre bort',[(-40,1.15),(-28,1.22),(-19,1.1),(-11,1.26),(-4,1.36),(3,1.2),(10,1.3),(17,1.42),(25,1.24),(40,1.14)],d=136.,foot=.411,haze=.31,detail=.7,seed=9,canopy=.12,mist=0.,woods=('2c4836','4b6848'))
bd.hills('Åsen',[(-40,1.55),(-30,1.7),(-22,1.86),(-14,1.74),(-6,1.6),(2,1.58),(9,1.62),(17,1.82),(26,1.76),(40,1.6)],d=170.,foot=.411,haze=.6,detail=.5,seed=5,canopy=.05,mist=.03)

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


for x,d,z,w in flaggor:
    flagga(x+.02,d,z,w)
for (x,d,z),watt in lampor:
    lamp('Lykta',xyz(x,d,z),watt,.1,'ffc47c').visible_glossy = False
print('LYKTOR',len(lampor))

# --- The river --------------------------------------------------------------------------------------------------------
group('09  •  Svartån')


def skum(x, d):
    """Where the weir and the wakes foam."""
    o = -FALL.in_(x,d)
    f = forsar(o)*(d < 1.)*(x < 0.)
    for X,D,a,L,b,kraft in KÖLVATTEN:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        efter = np.maximum(e-L,0.)
        bog = np.exp(-((t-b-.19*np.maximum(e,0.))/(.1+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.4+.4*L))*(e > 0)
        akter = .9*np.exp(-(t/(.7*b+.05*efter))**2)*np.exp(-efter/(1.4+.4*L))*(e > .97*L)
        f = np.maximum(f,kraft*np.maximum(bog,akter))
    return f


def vatten():
    """The river as one sheet, drawn last because the boats leave their wakes on it."""
    krus = lambda x, d: .007*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.004*np.sin(2.9*x+2.3*d)
    ob, x, d, z = nät('Svartån',np.arange(-48.,48.,.4),np.arange(-24.,34.,.4),lambda x,d: älv(x,d)+krus(x,d),
                      lambda x,d: (SYD.in_(x,d) < .75)&(NORR.in_(x,d) < .3)&(HOLM.in_(x,d) < .3)&syns(x,d,3.),'Fjord')
    märk(ob,Skum=skum(x,d),Grunt=np.clip(np.exp(-np.maximum(0.,-SYD.in_(x,d)-.1)/.7)-.12,0.,1.))


g = bd._Graph(material('Fjord'))
g.nt.nodes['Bump'].inputs['Distance'].default_value = .014
g.bs.inputs['Roughness'].default_value = .06
ramp = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('16313c'), color('35606e')
attr = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
korn = g.node('TexNoise',lokal(g,-_t+pi/2,(1.3,5.,1.)),None,1.,2.6,.58).outputs[0]      # streaks along the current below the weir
g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',attr('Grunt'),.62),g.bs.inputs['Base Color'].links[0].from_socket,color('6f7a55')))
spray = g.node('BsdfDiffuse',color('e2ecec'))
vitt = g.math('MULTIPLY_ADD',attr('Skum'),1.35,g.math('SUBTRACT',g.node('MapRange',korn,.3,.62).outputs[0],.95))          # whole where Skum is 1, torn below
vitt = g.math('MINIMUM',g.math('DIVIDE',vitt,.36,clamp=True),g.math('MULTIPLY',attr('Skum'),6.,clamp=True))
g.nt.links.new(g.node('MixShader',vitt,g.bs.outputs[0],spray.outputs[0]).outputs[0],
               g.nt.nodes['Material Output'].inputs['Surface'])
vatten()

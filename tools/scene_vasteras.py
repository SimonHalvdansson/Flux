"""Västerås. The old steam power plant on Lake Mälaren, seen across the marina and an islet with a red cottage.

The camera looks along a bearing of about 335 degrees: x points to 65 (east-north-east), d to the north-north-west. A church that points east
is turned 115 degrees to the right of the view, so its west tower stands on the left and its choir comes towards the viewer. The evening sun
belongs on the left.

Drawn from research notes and from memory, without photographs or a map. The notes give the bearings of the baths, the station, the cathedral and
the castle, the 62 metres, eighteen floors and four chimneys of the power plant, and the brick terraces beside it. The castle (288 degrees), the
station (299) and the cathedral (304) lie outside the frame of 60 degrees and are pulled in from the left in their true order. The city hall, the
glass tower and the outlines of the castle and the cathedral come from memory. The bays of the façades, the turbine hall, the slides, the marina,
the raft, the islets with their beacon and the shore are invented.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, target = 13.6, 5.1
lean = radians(pitch)
aim_camera(xyz(0.,-focus*cos(lean),target+focus*sin(lean)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts, city_paving
from civic import lathe, rings, strollers
from hillside import TreeSpan, color, foliage, key, moments, sunrise, sunset

dice, lens = Random(1917), bd.Lens()
VERK, VRID = (1.6,3.4), -.22                        # the power plant: the middle of its tall block and its turn to the left
SJÖ = -.62                                          # the lake. The quay lies at 0
VÄST = radians(-115.)                               # a front with this turn looks west

# --- Materials --------------------------------------------------------------------------------------------------------
for name,tone,shade in (
        ('Vit','f7f4ea','dfd9ca'), ('Puts vit','f1ecdf','d6cdba'), ('Puts gul','ecd08f','cdaa68'), ('Puts sand','e2cba6','c2a67c'), ('Puts grå','cfccc4','b0aca2'), ('Marmor','e6e4da','c9c6ba'),
        ('Grus','d6c6a4','b9a47e'), ('Brygga','b9a78c','8d7c64'), ('Pråm','6b6660','4c4945'), ('Trä','94714c','694c33'), ('Lärk','b98a5c','8d6440'), ('Asfalt','8b8984','74726e'), ('Sten','c3bcae','9a9284'),
        ('Tak','6d6a6b','545153'), ('Betong','c9c4b8','a8a296'), ('Sand','e4d3ac','cbb68a'), ('Marinteak','a8794e','7e5736')):
    surface(name,tone,.82,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,shade in (('Tegel','99483a','733629'), ('Tegel ljust','b4664a','8c4b36'), ('Tegel mörkt','7d3c30','5b2b23'), ('Kajmur','a9a193','7d766a'), ('Domtegel','a5563f','7d3d2e')):
    city_bond(surface(name,tone,.8,texture=(shade,(1.4,1.6,1.9),.012)),course=.105 if name != 'Kajmur' else .17)
city_paving(surface('Kajsten','cdc4b4',.8,texture=('ada392',(2.2,2.4,2.8),.01)),.86,.5,VRID)
for name,tone,shade in (('Panna','b4553a','843d29'), ('Panna mörk','7c4336','573029')):
    city_pantiles(name,tone,shade,rib=.12,course=.09)
for name,tone,rough,metal in (
        ('Stål','a3adb1',.4,.35), ('Järn','2f3639',.45,.35), ('Svartplåt','3a3d42',.45,.3), ('Skorsten','594f51',.5,.25), ('Koppar','6fae9b',.5,.2), ('Guld','f0bd55',.3,.7),
        ('Lack vit','fbfaf5',.32,.03), ('Lack blå','2c5a90',.38,.05), ('Lack marin','233652',.38,.05), ('Lack röd','b8352a',.38,.05), ('Lack grön','2f6f5a',.4,.05), ('Lack gul','eebb3a',.4,.05),
        ('Lack turkos','2f9fa8',.4,.05), ('Lack orange','e2762c',.4,.05), ('Däck','ebe4d4',.6,0.), ('Mahogny','8b4b2b',.32,.05), ('Teak','c39a68',.7,0.), ('Segel','fbf8f0',.7,0.),
        ('Kapell blå','2f5688',.75,0.), ('Kapell röd','a83a34',.75,0.), ('Kapell sand','cdbb98',.75,0.), ('Kapell grön','3c6a58',.75,0.), ('Duk vit','fbf6ea',.7,0.), ('Duk röd','cc4a3c',.7,0.),
        ('Duk gul','efc04c',.7,0.), ('Duk blå','4f82b4',.7,0.), ('Flagg blå','1f63a8',.7,0.), ('Flagg gul','fecb1f',.7,0.), ('Mörk','2c2a2b',.9,0.), ('Näver','ece7dc',.7,0.),
        ('Tallbark','b9663a',.85,0.), ('Hud','d9a27c',.7,0.), ('Gummi','26282b',.8,0.)):
    surface(name,tone,rough,metal)


def brädor(name, tone, shade, bredd):
    """Upright boards, drawn by the shader round every corner."""
    g = bd._Graph(surface(name,tone,.8,texture=(shade,(1.7,1.9,2.4),.01)))
    split = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    t = g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',g.math('ADD',split[0],split[1]),bredd)),.5))
    fog = g.node('MapRange',t,.36,.5,0.,.62).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(fog,g.bs.inputs['Base Color'].links[0].from_socket,color(shade,.45)))


brädor('Falu','a8392a','85301f',.13)
brädor('Tjärat','5c4a3c','3f3229',.14)


def glöd(name, tone, glas=None, **styrka):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,tone,.6 if glas is None else .22,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',styrka[m],f)


glöd('Fönster','ffb765','5b6a70',day=.03,evening=.3,dusk=.75,night=.85,dawn=.26)
glöd('Hallglas','ffb05c','31404a',day=.02,evening=.13,dusk=.6,night=.85,dawn=.12)
glöd('Hallglas matt','ffb768','24323e',day=.02,evening=.06,dusk=.42,night=.62,dawn=.06)
glöd('Badglas','6fe0e6','2f6c7c',day=.05,evening=.16,dusk=.5,night=.62,dawn=.14)
glöd('Badglas ljus','8fe9ea','4d9fae',day=.06,evening=.2,dusk=.55,night=.68,dawn=.16)
glöd('Lykta','ffe0a6','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
glöd('Ljus röd','ff5a45','c0392b',day=.3,evening=1.2,dusk=2.4,night=3.,dawn=1.2)
glöd('Ljus grön','52e08a','2f9e62',day=.3,evening=1.2,dusk=2.4,night=3.,dawn=1.2)
RUTOR = ('cool','smoke','Fönster','cool','smoke','cool','Fönster','smoke','cool','Fönster')
KLÄDER = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
HÅR = ('49342a','322a23','c9a279','dcc08a')
flaggor, lampor = [], []


# --- Geometry ---------------------------------------------------------------------------------------------------------
class Del(city_parts):
    """Local axes inside a shared batch: u to the right along the front, v away from it, w up."""
    def __init__(self, i, x=0., d=0., z=0., vrid=0., k=1.):
        super().__init__()
        self.i, self.at, self.k = i, (x,d,z), k
        self.vrid = vrid+(i.vrid if isinstance(i,Del) else 0.)
        self.c, self.s = cos(vrid)*k, sin(vrid)*k

    def plats(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.i.plats(*p) if isinstance(self.i,Del) else p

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
    for (x,d,a),(X,D,A) in zip(väg,väg[1:]):
        inn, ut = ([(q,r,float(hög(q,r))) for q,r in ((x-sin(a)*o,d+cos(a)*o),(X-sin(A)*o,D+cos(A)*o))] for o in (o0,o1))
        p.face([inn[0],inn[1],ut[1],ut[0]],m)
        for (e,f),k in (((inn[0],inn[1]),1),((ut[0],ut[1]),-1)) if kant else ():
            p.face([(*e[:2],e[2]-kant),(*f[:2],f[2]-kant),f,e][::k],m)


def yta(f, u0, u1, z0, z1, y, m):
    """An upright panel that faces the front."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def sidor(q, w, l):
    """The four walls of a body of w x l: a frame for each, its length, its distance from the middle and its number."""
    for k in range(4):
        yield Del(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


def ruta(f, u, y, z, w, h, karm='Vit', fin=1, glas=None):
    """A window in the wall v = y. fin = 2 adds a sill and sash bars."""
    yta(f,u-w/2-.03,u+w/2+.03,z-.03,z+h+.03,y-.012,karm)
    yta(f,u-w/2,u+w/2,z,z+h,y-.021,glas or dice.choice(RUTOR))
    if fin > 1:
        f.block(u,y-.035,z-.045,w+.12,.06,.03,karm)
        yta(f,u+.03*w-.011,u+.03*w+.011,z,z+h,y-.029,karm)
        yta(f,u-w/2,u+w/2,z+.6*h,z+.6*h+.02,y-.028,karm)


def stålfönster(f, u, y, z, w, h, n=3, m=3, glas='Hallglas', båge=0.):
    """A workshop window: glass behind thin steel bars. båge is the rise of its arch."""
    def form(k, o):
        r = [(u-w/2-o,y-k,z-o),(u+w/2+o,y-k,z-o)]
        if not båge:
            return r+[(u+w/2+o,y-k,z+h+o),(u-w/2-o,y-k,z+h+o)]
        return r+[(u+(w/2+o)*cos(pi*i/8),y-k,z+h-båge+(båge+o)*sin(pi*i/8)) for i in range(9)]
    f.face(form(.01,.075),'Sten' if båge else 'Järn')
    f.face(form(.02,0.),glas)
    for i in range(n):                              # some panes mirror the sky, some are lit
        for j in range(m-(1 if båge else 0)):
            if dice.random() < .36:
                b, t = z+(h-båge)*(j+.04)/(m-(0 if not båge else .4)), z+(h-båge)*(j+1.04)/(m-(0 if not båge else .4))
                yta(f,u+w*(i/n-.5)+.01,u+w*((i+1)/n-.5)-.01,max(z,b),min(z+h-.8*båge,t),y-.024,'Hallglas matt' if glas != 'Badglas' else 'Badglas ljus')
    for i in range(1,n):
        x = u+w*((i+.06)/n-.5)
        topp = z+h if not båge else z+h-båge+båge*sqrt(max(0.,1-((x-u)/(w/2))**2))
        yta(f,x-.014,x+.014,z,topp,y-.031,'Järn')
    for i in range(1,m):
        o = z+(h-båge)*(i+.04)/(m-(0 if not båge else .4))
        yta(f,u-w/2,u+w/2,o-.012,o+.012,y-.028,'Järn')


def sadel(q, w, l, h, resning, tak, vägg=None, ut=.07, vrid=0., u=0., v=0., vind='Vit'):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Del(q,u,v,h,vrid)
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
    rad = lambda p,r,z: [(u+s*p,v+t*r,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    rings(q,[rad(a+ut,b+ut,h-.05),rad(a+ut,b+ut,h),rad(e,f,h+resning)],tak)


def bröstning(q, w, l, z, h, t, m, krön=None, golv='Tak'):
    """A flat roof behind a low wall with a coping."""
    q.block(0,0,z+.01,w-2*t,l-2*t,.03,golv)
    for s in (-1,1):
        q.block(0,s*(l/2-t/2),z+h/2,w,t,h,m)
        q.block(s*(w/2-t/2),0,z+h/2,t,l-2*t,h,m)
        if krön:
            q.block(0,s*(l/2-t/2),z+h+.02,w+.06,t+.06,.04,krön)
            q.block(s*(w/2-t/2),0,z+h+.02,t+.06,l-2*t-.06,.04,krön)


def räcke(p, points, h=.3, m='Vit', varje=1, r=.013, stänger=(.5,1.)):
    """A railing along points (x, d, z)."""
    for a,b in zip(points,points[1:]):
        for t in stänger:
            p.tube((*a[:2],a[2]+t*h),(*b[:2],b[2]+t*h),r,m,n=4)
    for a in points[::varje]:
        p.vertical(*a[:2],a[2]-.02,a[2]+h+.01,r*1.3,m,n=4)


def sitter(q, u, v, z, m, h=.4):
    """Someone who sits, from the hips up."""
    q.vertical(u,v,z,z+.38*h,.12*h,m,.14*h,n=6)
    q.vertical(u,v,z+.38*h,z+.6*h,.075*h,'Hud',.09*h,n=6)
    q.vertical(u,v,z+.55*h,z+.68*h,.105*h,dice.choice(HÅR),.06*h,n=6)


def står(q, u, v, z, m, h=.38):
    for s in (-1,1):
        q.tube((u,v+s*.075*h,z),(u,v+s*.045*h,z+.46*h),.055*h,dice.choice(('293445','443b3a','4a595f')),n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,m,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'Hud',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,dice.choice(HÅR),.06*h,n=6)


def parasoll(p, x, d, z, m, r=.46, h=.72):
    p.tube((x,d,z),(x,d,z+h),.014,'Vit',n=4)
    rim = [(x+r*cos(tau*i/8),d+r*sin(tau*i/8),z+h-.12) for i in range(8)]
    for i in range(8):
        t = m if i%2 else 'Duk vit'
        p.face([rim[i],rim[(i+1)%8],(x,d,z+h+.05)],t)
        p.face([rim[(i+1)%8],rim[i],(x,d,z+h+.035)],t)


def bord(p, x, d, z, vrid, gäster=2):
    q = Del(p,x,d,z,vrid)
    q.vertical(0,0,0.,.18,.016,'Järn',n=5)
    q.vertical(0,0,.18,.2,.15,'Vit',n=9)
    for i in range(gäster):
        a = tau*i/max(gäster,2)
        q.block(.25*cos(a),.25*sin(a),.07,.1,.1,.14,'Trä')
        sitter(q,.24*cos(a),.24*sin(a),.14,dice.choice(KLÄDER))


def bänk(p, x, d, z, vrid):
    q = Del(p,x,d,z,vrid)
    for u in (-.22,.22):
        q.block(u,0,.06,.04,.17,.16,'Järn')
    q.block(0,0,.15,.6,.18,.03,'Trä')
    q.block(0,.1,.26,.6,.03,.13,'Trä')


def stolpe(p, x, d, z, h=1.15, watt=0.):
    """A dark post with a lantern."""
    p.vertical(x,d,z-.06,z+.14,.045,'Järn',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.02,'Järn',n=5)
    lathe(p,x,d,[(z+h,.04),(z+h+.14,.07)],'Lykta',6,pi/6)
    lathe(p,x,d,[(z+h+.14,.09),(z+h+.21,.012)],'Järn',6,pi/6)
    if watt:
        lampor.append(((x,d,z+h-.08),watt))


# --- Lie of the land --------------------------------------------------------------------------------------------------
group('09  •  Mälaren')
verk = Del(None,*VERK,0.,VRID)
V = lambda u, v=0.: verk.plats(u,v)[:2]             # a point beside the power plant, in its own axes
KANT, VÄNSTER, HÖGER = -6.,-9.2,15.2                # the edge of its quay in those axes, and its two ends
hörn = [V(VÄNSTER+.35*sin(a),KANT+.35-.35*cos(a)) for a in (-pi/2,-pi/4,0.)]
STRAND = Linje([(-37.,118.),(-31.5,92.),(-27.6,70.),(-24.4,52.),(-21.8,38.),(-20.2,28.),(-19.,21.),(-17.4,17.4),(-14.4,15.6),(-11.4,14.8),(-9.7,13.4),(-9.3,11.),(-8.95,5.),(-8.75,1.4),*hörn,V(-7.8,KANT),
                V(HÖGER-.4,KANT),V(HÖGER,KANT),(19.8,-7.3),(23.,-9.2),(27.6,-12.4),(33.,-17.),(42.,-25.),(58.,-38.)],.4)
stad = bd.City('Västerås',990,near=15.,far=92.,top=.4185,level=-.03,turn=.36,shrink=.37,cell=(8.4,6.6),storey=.4,pitch=.31,street=.5,haze=(.03,.42),paint=70.,start=9.)
_d = np.linspace(-120.,130.,2501)
_z = np.array([stad.base(float(d)) for d in _d])
_k = np.array([stad.size(float(d)) for d in _d])
_r = np.array([lens.reach(float(d)) for d in _d])
_s = np.array([lens.scale(float(d),float(z)) for d,z in zip(_d,_z)])


def skala(d):
    """How much smaller things are drawn at this depth."""
    return np.interp(d,_d,_k)


def sjö(d):
    """The level of the water. The far lake falls away with the ground of the kit."""
    return np.interp(d,_d,_z)+(SJÖ+.03)*skala(d)


def syns(x, d, mer=2.):
    """Within the widest view of all tabs."""
    return np.abs(x) < np.interp(d,_d,_r)+mer


u_ = lambda u, d: u/float(np.interp(d,_d,_s))       # the x of a place in the frame


def nät(name, us, vs, höjd, behåll, m):
    """A height field over a grid, only the cells that behåll allows. Returns the object and its points."""
    X, D = np.meshgrid(us,vs,indexing='ij')
    mid = lambda a: (a[:-1,:-1]+a[1:,:-1]+a[1:,1:]+a[:-1,1:])/4
    i, j = np.nonzero(behåll(mid(X),mid(D)))
    n = X.shape[1]
    used, back = np.unique(np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1),return_inverse=True)
    x, d = X.ravel()[used], D.ravel()[used]
    z = np.broadcast_to(höjd(x,d),x.shape)
    ob = mesh(name,[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],back.reshape(-1,4).tolist(),m,True)
    return ob, x, d, z


def märk(ob, **values):
    for label,w in values.items():
        w = np.ascontiguousarray(np.broadcast_to(np.asarray(w,np.float32),len(ob.data.vertices)))
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',w)


def gräs(name, dis=None):
    """Grass with worn patches and a wet edge. The attributes say what lies where."""
    g = bd._Graph(surface(name,'86a24e',.88))
    bar, våt = (g.node('Attribute',attribute_name=k).outputs['Fac'] for k in ('Bar','Våt'))
    ramp = lambda noise, low, high, a=0., b=1.: g.node('MapRange',noise,low,high,a,b).outputs[0]
    grönt = g.blend(ramp(g.noise(.7,4.),.34,.68),color('688f3f'),color('93b254'))
    grönt = g.blend(ramp(g.noise(.4,3.),.46,.68,0.,.5),grönt,color('b5bb60'))
    grönt = g.blend(ramp(g.noise(7.5,3.),.5,.75,0.,.3),grönt,color('4e6d35'))
    jord = g.blend(våt,g.blend(ramp(g.noise(2.6,4.),.35,.68),color('c2ab80'),color('e0cda0')),color('756a52'))
    edge = ramp(g.math('MULTIPLY_ADD',g.noise(3.2,5.),.7,g.math('SUBTRACT',bar,.35)),.42,.58)
    g.set(g.bs.inputs['Base Color'],g.blend(edge,grönt,jord))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .2,.02
    g.nt.links.new(g.noise(11.,3.),bump.inputs['Height'])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    if dis:
        bd._fade(material(name),dis,.1)


gräs('Strandäng',stad.haze)
BAK = lambda x: 13.4-.2*x                           # where the city of the kit begins behind the power plant


def mark(x, d):
    """The land behind the quays: flat, with a slope down to the natural shore on the right."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    s = STRAND.in_(x,d)
    z = np.interp(s,(-1.6,-.4,0.,.6,1.5,4.,12.),(-1.5,-.74,-.62,-.36,-.1,-.02,.0))
    z = np.where((x < 15.1)|(d > 8.),np.where(s > .3,-.02,-1.5),z)+.05*np.sin(.7*x+.4*d)*mjuk((s-5.)/4.)*(x > 15.4)*(d < 8.)+np.interp(d,_d,_z)+.03
    return float(z) if z.ndim == 0 else z


def stadsmark(x, d):
    """Where the kit lays its blocks. The rest of the ground is drawn here."""
    s = STRAND.in_(x,d)
    x, d = np.asarray(x,float), np.asarray(d,float)
    fri = ((x > -19.6)&(x < -11.)&(d < 25.))|((x > -13.5)&(x < -7.6)&(d < 20.))
    return (s >= np.where(d < 40.,2.35,1.6*skala(d)))&~fri&(d > np.where(x < -7.,20.,BAK(x)))


ob, x, d, z = nät('Gravel',np.arange(-22.,32.,.5),np.arange(-34.,42.,.5),mark,
                  lambda x,d: np.where(x > 15.1,STRAND.in_(x,d) > -1.2,(STRAND.in_(x,d) > 2.)&(d > 5.-.2*x))&syns(x,d,3.)&(d < np.where(x < -7.,42.,BAK(x)+.3))&~stadsmark(x,d),'Strandäng')
s = STRAND.in_(x,d)
märk(ob,Bar=np.where(x > 15.4,1-mjuk((s-.8)/.5),.0),Våt=1-mjuk((s+.1)/.4))

# The quays: a stone wall with a coping, and paving at one height behind it.
mur, krön = city_parts(), city_parts()
s0, s1 = STRAND.nära(-22.2,40.), STRAND.nära(*V(HÖGER,KANT))
väg = STRAND.väg(s0,s1,.42)
for (x,d,a),(X,D,A) in zip(väg,väg[1:]):            # the coping is 3 cm proud of the wall and of the paving
    k, K = float(skala(d)), float(skala(D))
    e = lambda o,z: [(x-sin(a)*o*k,d+cos(a)*o*k,float(np.interp(d,_d,_z))+.03+z*k),(X-sin(A)*o*K,D+cos(A)*o*K,float(np.interp(D,_d,_z))+.03+z*K)]
    mur.face([*e(0.,-1.5),*e(0.,-.08)[::-1]],'Kajmur')
    krön.face([*e(-.05,-.1),*e(-.05,.03)[::-1]],'Sten')
    krön.face([*e(-.05,.03),*e(.42,.03)[::-1]],'Sten')
    krön.face([*e(.42,-.05)[::-1],*e(.42,.03)],'Sten')
band(krön,[(*V(HÖGER,v),VRID+pi/2) for v in np.arange(KANT,4.7,.5)],-.08,.08,'Sten',.05,.2)      # kerbs, where the paving meets grass
band(krön,[(*V(u,4.6),VRID) for u in np.arange(-7.2,HÖGER+.05,.5)],-.08,.08,'Sten',.05,.2)
band(krön,STRAND.väg(STRAND.nära(-20.2,28.),STRAND.nära(-9.2,9.6),.42),2.14,2.3,'Sten',lambda x,d: float(np.interp(d,_d,_z))+.08,.2)
mur.draw('Kajmur',0,0,0)
krön.draw('Quay coping',0,0,0)


def på_kajen(x, d):
    s = STRAND.in_(x,d)
    a, b = x-VERK[0], d-VERK[1]
    u, v = a*cos(VRID)+b*sin(VRID), b*cos(VRID)-a*sin(VRID)
    return (s > .2)&((s < 2.2)|((v < 4.62)&(u > -9.)))&(u < HÖGER)&(d < 40.)


nät('Road bed',np.arange(-24.,19.,.3),np.arange(-7.,40.3,.3),lambda x,d: np.interp(d,_d,_z)+.03,på_kajen,'Kajsten')

# Beyond the quay the shore is natural: grass that slopes into the lake. Its far end belongs to the painted distance.
prof = ((-1.3,-1.1),(-.5,-.72),(0.,-.6),(.35,-.34),(.9,-.06),(1.7,.0),(2.3,-.25))
for namn,a,b in (('Shore',(-27.2,68.),(-22.2,40.)),('Valley • Stranden',(-32.6,96.),(-27.2,68.))):
    rad, vs, n = STRAND.väg(STRAND.nära(*a),STRAND.nära(*b),1.1), [], len(prof)
    for x,d,a in rad:
        k = float(skala(d))
        vs += [xyz(x-sin(a)*o*k,d+cos(a)*o*k,float(np.interp(d+cos(a)*o*k,_d,_z))+.03+h*k) for o,h in prof]
    ob = mesh(namn,vs,[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(rad)-1) for j in range(n-1)],'Strandäng',True)
    märk(ob,Bar=np.tile([1.,1.,1.,.75,.3,0.,0.],len(rad)),Våt=np.tile([1.,1.,.8,.1,0.,0.,0.],len(rad)))
# A sheet of grass below the blocks of the kit, for the gaps between them.
ob, x, d, z = nät('Gravel',np.arange(-31.,33.,1.3),np.arange(15.,69.5,1.3),lambda x,d: np.interp(d,_d,_z)-.34*skala(d),lambda x,d: (STRAND.in_(x,d) > 2.6)&stadsmark(x,d)&(d > BAK(x)+1.5)&syns(x,d,2.),'Strandäng')
märk(ob,Bar=0.,Våt=0.)

# --- The power plant --------------------------------------------------------------------------------------------------
group('10  •  Ångkraftverket')
W, L, H = 8.4, 4.6, 8.55                            # the tall block, eighteen floors


def slang(q, points, r, m, n=8):
    """A round tube without joints along a line of points."""
    p = [Vector(o) for o in points]
    sida, rader = Vector((0,0,1)), []
    for i,o in enumerate(p):
        t = (p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized()
        annan = t.cross(sida)
        annan = annan.normalized() if annan.length > .05 else t.orthogonal().normalized()
        sida = annan.cross(t)
        rader.append([o+(sida*cos(tau*k/n)+annan*sin(tau*k/n))*r for k in range(n)])
    rings(q,rader,m)


def panncentral(q):
    """Four bays for four boilers, each with tall strips of windows below its own chimney."""
    q.block(0,0,.15,W+.42,L+.42,.3,'Sten')
    q.block(0,0,H/2,W,L,H,'Tegel')
    for s in (-1,1):
        for t in (-1,1):
            q.block(s*(W/2-.18),t*(L/2-.18),(H+.3)/2,.64,.64,H-.3,'Tegel')
    for f,span,out,side in sidor(q,W,L):
        fack = 4 if side%2 == 0 else 2
        steg = (span-.5)/fack
        for i in range(1,fack):
            f.block(-span/2+.25+i*steg,-out-.02,(H+.3)/2,.5,.24,H-.3,'Tegel')
        n = round(span/.29)
        for i in range(n):                          # a row of brick consoles below the cornice
            f.block(((i+.5)/n-.5)*(span+.2),-out-.12,H-.07,.13,.26,.15,'Tegel ljust')
        if side == 2:
            continue
        for i in range(fack):
            m = -span/2+.25+(i+.5)*steg
            if side or i != 1:
                stålfönster(f,m,-out,.44,1.18,.98,4,3)
            for s in (-.37,.37):
                yta(f,m+s-.29,m+s+.29,1.78,7.4,-out-.012,'Svartplåt')
                for j in range(12):
                    yta(f,m+s-.245,m+s+.245,1.84+.463*j,2.155+.463*j,-out-.022,dice.choice(RUTOR))
                yta(f,m+s+.005,m+s+.035,1.8,7.38,-out-.031,'Svartplåt')
            for s in (-.48,0.,.48):
                ruta(f,m+s,-out,7.74,.3,.42,'Sten')
    q.block(0,0,1.62,W+.38,L+.38,.11,'Sten')
    q.block(0,0,7.56,W+.38,L+.38,.09,'Sten')
    q.block(0,0,H+.07,W+.6,L+.6,.14,'Tegel ljust')
    bröstning(q,W+.44,L+.44,H+.14,.14,.14,'Tegel','Sten')
    f = Del(q,0.,-L/2,0.)                           # the way in, below a glass roof
    m = -W/2+.25+1.5*(W-.5)/4
    yta(f,m-.62,m+.62,.02,1.46,-.012,'Svartplåt')
    for a,b,g in ((-.58,-.24,'Hallglas'),(-.2,.2,'Fönster'),(.24,.58,'Hallglas')):
        yta(f,m+a,m+b,.05,1.4,-.022,g)
    f.block(m,-.62,1.2,1.7,.9,.05,'Stål')
    for s in (-.78,.78):
        f.vertical(m+s,-1.,0.,1.18,.025,'Stål',n=6)
    f.block(m,-.75,.014,1.1,1.1,.024,'Lack röd')
    z = H+.17                                       # the bar on the roof
    q.block(0,1.15,z+.36,6.4,1.5,.72,'Hallglas')
    for i in range(17):
        q.block((i/16-.5)*6.36,.395,z+.36,.05,.05,.72,'Stål')
    for v in (.4,1.15,1.9):
        for s in (-1,1):
            q.block(s*3.205,v,z+.36,.05,.05,.72,'Stål')
    q.block(0,1.,z+.755,6.9,2.2,.07,'Betong')
    q.block(1.9,1.5,z+1.06,1.3,.9,.54,'Tegel mörkt')
    for i in range(4):
        c = -2.9625+1.975*i
        q.block(c,-.4,z+.2,.98,.98,.4,'Tegel mörkt')
        q.block(c,-.4,z+.42,1.06,1.06,.05,'Sten')
        lathe(q,c,-.4,[(z+.44,.405),(z+2.75,.36)],'Skorsten',18,caps=False)
        for h in (1.15,1.95):
            lathe(q,c,-.4,[(z+h,.41-.009*h),(z+h+.06,.41-.009*h)],'Järn',18)
        lathe(q,c,-.4,[(z+2.62,.372),(z+2.72,.425),(z+2.9,.425)],'Stål',18)
        lathe(q,c,-.4,[(z+2.88,.34),(z+2.906,.34)],'Mörk',18)
        for t in (-.07,.07):                        # a ladder up to the rim
            q.tube((c+t,-.82,z+.45),(c+t,-.79,z+2.86),.014,'Järn',n=3)
        q.block(c+.36,-.6,z+2.95,.05,.05,.1,'Ljus röd')
    räcke(q,[((i/14-.5)*(W+.3),-L/2-.14,z+.13) for i in range(15)],.16,'Stål',1,.009,(1.,))
    for i,(u,v) in enumerate(((-3.7,-1.35),(-1.98,-1.2),(0.,-1.35),(1.98,-1.2),(3.7,-1.3))):
        parasoll(q,u,v,z+.02,('Duk röd','Duk gul')[i%2],.36,.62)
        for a in (-.3,.28):
            står(q,u+a,v-.3-.1*(i%2),z+.02,dice.choice(KLÄDER),.34)


for lack,ljus,ton in (('Lack turkos','37ebe9','268e98'),('Lack gul','ffb544','efbc3c'),('Lack röd','ff4233','b8352a')):
    glöd('Bad • '+lack,ljus,ton,day=0.,evening=.044,dusk=.24,night=.34,dawn=.095)


def badhuset(q):
    """The water park: a brick hall and a tower from which coloured slides wind down outside the walls."""
    w, l, h = 4.,4.2,3.3
    q.block(0,0,.13,w+.12,l+.12,.26,'Sten')
    q.block(0,0,h/2,w,l,h,'Tegel ljust')
    for f,span,out,side in sidor(q,w,l):
        for i in range(3 if side != 2 else 0):
            u = ((i+.5)/3-.5)*(span-.3)
            stålfönster(f,u,-out,.42,.92,2.05,2,5,'Badglas')
        f.block(0,-out-.04,2.72,span+.1,.1,.09+.006*(side%2),'Sten')
    q.block(0,0,h+.05,w+.26,l+.26,.1,'Sten')
    bröstning(q,w+.1,l+.1,h+.1,.16,.12,'Tegel ljust','Sten')
    t = Del(q,-.55,.7,h)                            # the tower with the start platform
    t.block(0,0,1.05,1.9,1.7,2.1,'Puts vit')
    for f,span,out,side in sidor(t,1.9,1.7):
        for i,m in enumerate(('Lack gul','Lack turkos','Lack orange','Lack röd')):
            yta(f,((i+.14)/4-.5)*span,((i+.86)/4-.5)*span,.25,.95+.3*((i+side)%3),-out-.012,m)
            yta(f,((i+.14)/4-.5)*span,((i+.86)/4-.5)*span,1.25+.3*((i+side)%3),1.94,-out-.012,'Badglas')
    t.block(0,0,2.14,2.1,1.9,.08,'Betong')
    def snurra(m, start, mitt, r, z0, z1, varv, a0, slut, pelare=()):
        a1 = a0+tau*varv
        way = list(start)+[(mitt[0]+r*cos(a),mitt[1]+r*sin(a),z0+(z1-z0)*(a-a0)/(a1-a0)) for a in np.linspace(a0,a1,round(abs(varv)*26)+1)]+list(slut)
        slang(q,way,.19,'Bad • '+m,12)
        for x,d,z in pelare:
            q.vertical(x,d,0.,z,.035,'Stål',n=6)
    snurra('Lack gul',[(-.9,-.1,4.95),(-.93,-.6,4.9),(-1.,-1.1,4.78),(-1.1,-1.7,4.6),(-1.19,-2.15,4.44),(-1.21,-2.6,4.3)],(-.55,-3.),.66,4.2,1.25,-1.75,pi*.86,[(.1,-2.3,1.1),(.1,-1.9,1.08)],((-.55,-3.,4.1),(.2,-3.3,2.6)))
    snurra('Lack turkos',[(-1.4,.9,4.8),(-1.8,.88,4.66),(-2.2,.82,4.45),(-2.45,.74,4.26)],(-2.72,.05),.62,4.1,1.3,1.5,pi*.4,[(-2.3,-.7,1.1),(-1.9,-.72,1.08)],((-2.72,.05,3.9),))
    slang(q,[(-.1,.2,4.6),(.25,-.3,4.52),(.6,-.9,4.38),(.9,-1.5,4.18),(1.1,-2.1,3.96),(1.15,-2.42,3.82)]+[(1.15+.42*sin(2.1*t),-2.54-.12*(1-cos(2.1*t)),3.72-.62*t) for t in np.linspace(0.,4.,49)],.17,'Bad • Lack röd',12)
    for x,z in ((1.15,2.9),(1.5,1.6)):
        q.vertical(x,-2.62,0.,z,.035,'Stål',n=6)


def turbinhall(q):
    """The hall of the first years: tall arched windows between pilasters, a low roof with a lantern."""
    w, l, h = 7.9,4.2,3.15
    q.block(0,0,.17,w+.16,l+.16,.34,'Sten')
    q.block(0,0,h/2,w,l,h,'Tegel')
    for f,span,out,side in sidor(q,w,l):
        n = 6 if side%2 == 0 else 3
        for i in range(n+1):
            f.block((i/n-.5)*(span-.3),-out-.03,h/2+.17,.26,.18,h-.34,'Tegel ljust')
        for i in range(n if side != 2 else 0):
            stålfönster(f,((i+.5)/n-.5)*(span-.3),-out,.56,.8,1.98,3,5,båge=.36)
    q.block(0,0,h-.3,w+.26,l+.26,.08,'Sten')
    q.block(0,0,h+.02,w+.42,l+.42,.12,'Tegel ljust')
    valm(q,w,l,h+.13,.72,'Svartplåt',.3)
    q.block(0,0,h+.86,4.2,.7,.34,'Hallglas')
    for i in range(13):
        for s in (-1,1):
            q.block((i/12-.5)*4.16,s*.36,h+.86,.045,.03,.34,'Stål')
    valm(q,4.2,.7,h+1.03,.16,'Svartplåt',.1)


p = city_parts()
q = Del(p,*VERK,0.,VRID,.92)
panncentral(q)
badhuset(Del(q,-6.1,.1))
turbinhall(Del(q,8.6,.1))
b = Del(q,7.3,4.9)                                  # the boiler house behind
b.block(0,0,2.75,5.4,3.4,5.5,'Tegel mörkt')
for i in range(5):
    b.block((i/4-.5)*5.1,-1.74,2.75,.32,.14,5.5,'Tegel mörkt')
for i in range(4):
    for z,h in ((1.,1.1),(3.5,1.5)):
        stålfönster(b,((i+.5)/4-.5)*5.1,-1.7,z,.76,h,3,5)
b.block(0,0,5.55,5.7,3.7,.12,'Sten')
bröstning(b,5.5,3.5,5.61,.16,.12,'Tegel mörkt','Sten')
for u in (-1.6,0.,1.6):
    b.vertical(u,.2,5.6,6.1,.2,'Stål',n=10)
    lathe(b,u,.2,[(6.1,.3),(6.2,.3),(6.34,.05)],'Stål',10)
b = Del(q,13.85,.5)                                 # the school
b.block(0,0,.95,2.,3.4,1.9,'Tegel ljust')
for f,span,out,side in sidor(b,2.,3.4):
    for z in (.32,1.18):
        n = 3 if side%2 == 0 else 5
        for i in range(n):
            ruta(f,((i+.5)/n-.5)*(span-.2),-out,z,.4,.44,'Svartplåt')
bröstning(b,2.12,3.52,1.9,.16,.12,'Tegel ljust','Sten')
p.draw('Ångkraftverket',0,0,0)
for u,v,z,w in ((-3.,-4.2,.4,24.),(-.98,-4.2,.4,24.),(1.,-4.2,.4,24.),(2.95,-4.2,.4,24.),(-3.,-5.4,4.3,46.),(-1.,-5.4,4.3,46.),(1.,-5.4,4.3,46.),(3.,-5.4,4.3,46.),
                (-1.98,-1.5,H+1.1,17.),(0.,-1.5,H+1.1,17.),(1.98,-1.5,H+1.1,17.),(6.8,-3.6,.4,18.),(10.4,-3.6,.4,18.),(-6.4,-4.4,.5,18.)):
    lampor.append((q.plats(u,v,z),w))

# --- Boats ------------------------------------------------------------------------------------------------------------
group('11  •  Marinan')
SPANT = (-.5,-.46,-.36,-.2,-.02,.16,.3,.4,.465,.505)
KÖLVATTEN = []                            # moving boats: bow, course, length, half width and strength of the wake


def skrov(q, L, B, fri, färg, rand, däck='Däck', akter=.72, botten='Mörk'):
    """A hull with its bow towards +u and the waterline at w = 0. fri is the height of the rail aft, amidships and at the bow."""
    def bredd(t):
        return (1-((t+.1)/.61)**2.3)**.8 if t > -.1 else 1-(1-akter)*((-.1-t)/.4)**2

    def räling(t):
        return fri[1]+(fri[2]-fri[1])*max(0.,t/.5)**2+(fri[0]-fri[1])*max(0.,(-.1-t)/.4)**2
    sida = []
    for t in SPANT:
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
        q.face([(a[4][0],-a[4][1],a[4][2]-.02),(b[4][0],-b[4][1],b[4][2]-.02),(b[4][0],b[4][1],b[4][2]-.02),(a[4][0],a[4][1],a[4][2]-.02)],däck)
    return räling


def duk(q, a, b, c, ut, m='Segel', n=5):
    """A bellied sail with its tack a, clew b and head c, seen from both sides."""
    rader = []
    for i in range(n+1):
        t = .97*i/n
        rader.append([tuple((a[k]*(1-w)+b[k]*w)*(1-t)+c[k]*t+(ut*sin(pi*w)*(1-.65*t) if k == 1 else 0.) for k in range(3)) for w in (0.,.33,.67,1.)])
    for r,o in zip(rader,rader[1:]):
        for j in range(3):
            e = [r[j],r[j+1],o[j+1],o[j]]
            q.face([(u,v-.004,w) for u,v,w in e],m)
            q.face([(u,v+.004,w) for u,v,w in e[::-1]],m)


def vimpel(q, u, v, w, k=1.):
    """A small Swedish flag on its staff at the stern."""
    q.tube((u,v,w),(u-.05*k,v,w+.34*k),.009,'Vit',n=4)
    a, z = u-.045*k, w+.2*k
    for m,x0,x1,z0,z1,e in (('Flagg blå',0.,.24,0.,.15,0.),('Flagg gul',.07,.11,0.,.15,.004),('Flagg gul',0.,.24,.055,.09,.006)):
        for s in (-1,1):
            f = [(a-x*k,v+s*(.003+e)-.12*x*k,z+y*k-.25*x*k) for x,y in ((x0,z0),(x1,z0),(x1,z1),(x0,z1))]
            q.face(f if s > 0 else f[::-1],m)


def segelbåt(q, färg='Lack vit', rand='Lack blå', kapell='Kapell blå', däck='Däck', segel=0., folk=0, tänt=False, flagga=False):
    """A yacht of 2.7 m that its frame scales. In her berth the main lies on the boom under a cover and the jib is furled."""
    L, B = 2.7, .85
    h = skrov(q,L,B,(.25,.23,.33),färg,rand,däck)
    ruff = [(-.1,.27),(.12,.235),(.24,.17),(.29,.07)]
    rad = lambda w,o: [(u*L,-v*B*o,w) for u,v in ruff]+[(u*L,v*B*o,w) for u,v in ruff[::-1]]
    rings(q,[rad(.2,1.),rad(.345,.93)],'Lack vit')
    for s in (-1,1):                                # the windows follow the cabin side
        for a,b in ((-.075,.015),(.04,.12)):
            y = lambda u: s*(B*np.interp(u,(-.1,.12),(.27,.235))*.965+.006)
            e = [(a*L,float(y(a)),.252),(b*L,float(y(b)),.252),(b*L,float(y(b))-s*.01,.31),(a*L,float(y(a))-s*.01,.31)]
            q.face(e if s < 0 else e[::-1],'Fönster' if tänt else 'cool')
    q.block(-.28*L,0,.225,.3*L,.44*B,.03,'Teak')
    for s in (-1,1):
        q.block(-.28*L,s*.255*B,.25,.31*L,.05*B,.09,'Lack vit')
    rings(q,[[(u*L,v*B,w) for u,v in ((-.175,-.27),(-.075,-.27),(-.075,.27),(-.175,.27))] for w in (.34,)]+[[(u*L,v*B,.47) for u,v in ((-.165,-.23),(-.12,-.23),(-.12,.23),(-.165,.23))]],kapell)
    topp = 1.32*L
    q.vertical(.09*L,0,.3,topp,.024,'Stål',.016,n=6)
    for w,b in ((.5,.2),(.76,.13)):
        q.tube((.085*L,-b,w*topp),(.085*L,b,w*topp),.01,'Stål',n=4)
    for a in ((-.49*L,0,.25),(.07*L,.47*B,.23),(.07*L,-.47*B,.23)):
        q.tube((.09*L,0,topp-.04),a,.0045,'Stål',n=3)
    if segel:
        q.tube((.09*L,0,.55),(-.36*L,.4*segel,.56),.018,'Stål',n=5)
        duk(q,(.08*L,0,.58),(-.35*L,.4*segel,.59),(.085*L,0,.98*topp),.26*segel)
        duk(q,(.48*L,0,.36),(.03*L,.34*segel,.42),(.1*L,.02*segel,.86*topp),.26*segel)
    else:
        q.tube((.09*L,0,.56),(-.33*L,0,.585),.05,kapell,.032,n=6)
        q.tube((.49*L,0,.34),(.1*L,0,.93*topp),.026,'Segel',.011,n=5)
        for s in (-1,1):
            for u in (-.12,.1):
                q.vertical(u*L,s*.52*B,.06,.2,.033,'Vit' if rand != 'Lack vit' else 'Lack blå',n=6)
    for s in (-1,1):                                # the pulpit
        q.tube((.36*L,s*.24*B,.29),(.37*L,s*.24*B,.44),.008,'Stål',n=3)
        q.tube((.37*L,s*.24*B,.44),(.5*L,s*.03*B,.49),.009,'Stål',n=3)
        q.tube((-.49*L,s*.34*B,.25),(-.49*L,s*.34*B,.42),.008,'Stål',n=3)
    q.tube((-.49*L,-.34*B,.42),(-.49*L,.34*B,.42),.009,'Stål',n=3)
    for u,b in ((.2,.16),(.02,.2)):                 # hatches, winches, the wheel
        q.block(u*L,0,.35,.15,b,.016,'smoke')
    for s in (-1,1):
        q.vertical(-.2*L,s*.25*B,.29,.34,.028,'Stål',n=6)
        q.tube((-.44*L,s*.33*B,.33),(.36*L,s*.24*B,.36),.0045,'Stål',n=3)
        q.vertical(-.02*L,s*.455*B,.22,.36,.007,'Stål',n=3)
    slang(q,[(-.37*L,.12*cos(tau*i/10),.37+.12*sin(tau*i/10)) for i in range(11)],.009,'Stål',4)
    q.vertical(-.36*L,0,.22,.38,.025,'Vit',n=5)
    for i in range(folk):
        sitter(q,(-.22-.11*i)*L,(-1)**i*.2*B,.24,dice.choice(KLÄDER),.36)
    if flagga:
        vimpel(q,-.49*L,-.2*B,.26)


def motorbåt(q, rand='Lack blå', tak='Lack vit', folk=0, flagga=False):
    """A cabin cruiser of 2.4 m."""
    L, B = 2.4,.9
    skrov(q,L,B,(.29,.29,.42),'Lack vit',rand,'Teak',.88)
    rings(q,[[(u*L,v*B,w) for u,v in ((-.14,-.34),(.18,-.28),(.33,-.1),(.33,.1),(.18,.28),(-.14,.34))] for w in (.27,.46)],'Lack vit')
    for s in (-1,1):
        e = [(-.08*L,s*(.329*B+.006),.32),(.12*L,s*(.293*B+.006),.32),(.12*L,s*(.293*B+.006),.4),(-.08*L,s*(.329*B+.006),.4)]
        q.face(e if s < 0 else e[::-1],'cool')
    rings(q,[[(u*L,v*B,w) for u,v in ((-.1,-.31),(.16,-.25),(.16,.25),(-.1,.31))] for w in (.46,)]+[[(u*L,v*B,.7) for u,v in ((-.1,-.28),(.08,-.23),(.08,.23),(-.1,.28))]],'cool')
    q.block(-.02*L,0,.715,.27*L,.6*B,.035,tak)
    q.block(-.31*L,0,.31,.28*L,.66*B,.05,'Teak')
    q.block(-.43*L,0,.37,.08*L,.6*B,.14,'Lack vit')
    q.tube((-.06*L,0,.73),(-.1*L,0,.98),.012,'Vit',n=4)
    for s in (-1,1):                                # rails on the foredeck and struts below the roof
        q.tube((.2*L,s*.36*B,.46),(.47*L,s*.05*B,.56),.009,'Stål',n=3)
        for u,v,w in ((.2,.36,.3),(.34,.23,.36),(.47,.05,.4)):
            q.vertical(u*L,s*v*B,w,w+.17,.008,'Stål',n=3)
        q.vertical(-.14*L,s*.27*B,.45,.71,.012,'Vit',n=4)
        q.vertical(-.2*L,s*.5*B,.06,.2,.034,'Vit',n=6)
    q.block(.26*L,0,.47,.16,.2,.018,'smoke')
    for i in range(folk):
        sitter(q,(-.26-.09*i)*L,(-1)**i*.17*B,.34,dice.choice(KLÄDER),.36)
    if flagga:
        vimpel(q,-.48*L,.2*B,.3)


def snipa(q, kapell='Kapell blå', folk=0):
    """A varnished motor launch with a hood."""
    L, B = 2.2,.74
    skrov(q,L,B,(.3,.24,.37),'Mahogny','Lack vit','Teak',.34)
    q.block(-.06*L,0,.27,.4*L,.5*B,.06,'Trä')
    rings(q,[[(u*L,v*B,w) for u,v in ((-.02,-.36),(.2,-.3),(.2,.3),(-.02,.36))] for w in (.26,)]+[[(u*L,v*B,.52) for u,v in ((-.02,-.3),(.12,-.26),(.12,.26),(-.02,.3))]],kapell)
    for i in range(folk):
        sitter(q,(-.12-.12*i)*L,(-1)**i*.16*B,.28,dice.choice(KLÄDER),.36)


def eka(q, m='Lack grön', folk=0):
    """A flat wooden rowing boat with its oars in."""
    skrov(q,1.7,.62,(.22,.19,.3),m,'Lack vit','Trä',.7)
    for u in (-.45,.05,.42):
        q.block(u,0,.2,.12,.5,.03,'Teak')
    for s in (-1,1):
        q.tube((-.6,s*.12,.23),(.5,s*.2,.25),.013,'Teak',n=4)
    for i in range(folk):
        sitter(q,-.42+.5*i,0,.2,dice.choice(KLÄDER),.38)


def kajak(q, m, tröja):
    rader = [[(t*1.9,b*cos(tau*i/7),.06+.75*b*sin(tau*i/7)+lyft) for i in range(7)] for t,b,lyft in ((-.5,.012,.05),(-.34,.075,.01),(-.12,.13,0.),(.12,.13,0.),(.34,.075,.015),(.5,.012,.06))]
    rings(q,rader,m)
    sitter(q,-.06,0,.1,tröja,.5)
    q.tube((-.02,-.5,.27),(.1,.5,.42),.012,'Vit',n=4)
    for s in (-1,1):
        e = [(.04+s*.055-.03,s*.46,.345+s*.066),(.04+s*.055+.05,s*.46,.345+s*.066),(.04+s*.075+.05,s*.62,.345+s*.09),(.04+s*.075-.03,s*.62,.345+s*.09)]
        q.face(e,'Lack vit')
        q.face([(u-.006,v,w) for u,v,w in e[::-1]],'Lack vit')


def hus(q, u0, u1, b, z, h, n, m='Lack vit', glas=('Fönster','cool','Fönster','honey','cool')):
    """A deck house with windows all round."""
    q.block((u0+u1)/2,0,z+h/2,u1-u0,b,h,m)
    for s in (-1,1):
        f = Del(q,(u0+u1)/2,0,z,0. if s < 0 else pi)
        for i in range(n):
            u = ((i+.5)/n-.5)*(u1-u0-.08)
            yta(f,u-.36*(u1-u0)/n,u+.36*(u1-u0)/n,.32*h,.8*h,-b/2-.012,dice.choice(glas))
    for s,u in ((1,u1),(-1,u0)):
        f = Del(q,u,0,z,s*pi/2)
        for i in range(3):
            yta(f,(i-1.5)*.3*b+.02,(i-.5)*.3*b-.02,.32*h,.8*h,-.012,'cool')


def krans(q, x, d, z, r):
    """Birch wreath with a few white, blue and golden flowers."""
    slang(q,[(x+r*cos(tau*i/16),d,z+r*sin(tau*i/16)) for i in range(17)],.19*r,'3c823d',6)
    for i in range(11):
        t = tau*i/11
        u, h = x+r*cos(t), z+r*sin(t)
        q.tube((u,d-.09*r,h),(u,d-.28*r,h),.146*r,('Lykta','f9ae48','7292df')[i%3],n=5)


def ångare(q, L=7.4, B=1.8):
    """The white steamer: a slender hull, a varnished upper house, an awning and a tall buff funnel."""
    h = skrov(q,L,B,(.6,.55,.86),'Lack vit','Lack marin','Teak',.5,'Lack röd')
    for s in (-1,1):                                # portholes
        for i in range(13):
            t = -.36+.055*i
            b = B/2*((1-((t+.1)/.61)**2.3)**.8 if t > -.1 else 1-.5*((-.1-t)/.4)**2)*.955
            q.tube((t*L,s*(b-.05),.29),(t*L,s*(b+.014),.29),.05,'cool' if i%3 else 'Fönster',n=8)
    hus(q,-.36*L,.26*L,.72*B,.52,.46,15)
    q.block(-.055*L,0,1.005,.72*L,.94*B,.05,'Lack vit')
    for s in (-1,1):                                # posts and rails round the promenade deck
        for i in range(12):
            q.block((-.405+.0635*i)*L,s*.44*B,1.23,.026,.026,.42,'Lack vit')
        for t in (.12,.24):
            q.tube((-.405*L,s*.44*B,1.02+t),(.295*L,s*.44*B,1.02+t),.011,'Lack vit',n=4)
    for t in (.12,.24):
        for u in (-.405*L,.295*L):
            q.tube((u,-.44*B,1.02+t),(u,.44*B,1.02+t),.011,'Lack vit',n=4)
    hus(q,-.12*L,.17*L,.56*B,1.03,.42,7,'Mahogny')
    q.block(-.05*L,0,1.47,.7*L,.94*B,.045,'Lack vit')
    q.block(-.3*L,0,1.5,.19*L,.9*B,.02,'Duk vit')   # the awning aft
    hus(q,.12*L,.2*L,.5*B,1.492,.42,2,'Mahogny')
    q.block(.16*L,0,1.93,.12*L,.62*B,.04,'Lack vit')
    lathe(q,-.01*L,0,[(1.49,.21),(2.5,.185)],'Puts gul',14)
    lathe(q,-.01*L,0,[(2.36,.197),(2.62,.19)],'Mörk',14)
    for s in (-1,1):                                # lifeboats
        b = Del(q,-.13*L,s*.36*B,1.6)
        skrov(b,1.05,.3,(.18,.16,.22),'Lack vit','Mahogny','Duk vit',.3)
    for u,t in ((.385,2.9),(-.43,2.5)):
        q.vertical(u*L,0,.7,t,.032,'Mahogny',.015,n=6)
    for a,b in (((.385*L,0,2.8),(.5*L,0,.9)),((.385*L,0,2.8),(-.01*L,0,2.6)),((-.01*L,0,2.6),(-.43*L,0,2.42)),((-.43*L,0,2.42),(-.49*L,0,.62))):
        q.tube(a,b,.0055,'Järn',n=3)
    # Dress the stays between masts and funnel for a Midsummer excursion.
    for u,z in ((.385,2.8),(-.43,2.42)):
        for j in range(1,10):
            x, h = L*(-.01+(u+.01)*j/10), 2.6+(z-2.6)*j/10
            m = ('Flagg blå','Flagg gul','Lack vit','Lack röd')[(j+(u>0))%4]
            q.face([(x-.103,0,h-.103*(z-2.6)/(L*(u+.01))),(x+.063,-.038,h-.267),
                    (x+.103,0,h+.103*(z-2.6)/(L*(u+.01)))],m)
            q.vertical(x-.103,0,h-.038,h+.035,.034,'Lykta',n=6)
    for u in (-.43,.385):
        lampor.append((q.plats(L*u,-.28,1.57),8.))
    for i in range(14):
        x = (-.395+.052*i)*L
        q.vertical(x,-.445*B,1.369,1.452,.033,'Lykta',n=5)
    krans(q,-.013*L,-.477*B,1.19,.18)
    for u,v,z in ((.36,.24,.6),(.33,-.3,.6),(.31,.1,.6),(-.42,.3,.55),(-.44,-.2,.55),(-.3,-.62,1.03),(-.24,-.6,1.03),(-.35,.4,1.03),(-.17,-.66,1.03),(.24,-.5,1.03),(.27,.4,1.03),(.22,.1,1.03),(-.31,-.1,1.03)):
        står(q,u*L,v,z,dice.choice(KLÄDER),.36)


def skärgårdsbåt(q, L=4.4, B=1.25, band_='Lack gul'):
    """A small ferry to the islands."""
    skrov(q,L,B,(.42,.4,.62),'Lack vit',band_,'Däck',.86,'Lack marin')
    hus(q,-.34*L,.22*L,.8*B,.38,.44,8)
    q.block(-.06*L,0,.84,.6*L,.9*B,.04,'Lack vit')
    hus(q,.02*L,.17*L,.6*B,.86,.36,3)
    q.block(.09*L,0,1.24,.2*L,.7*B,.035,band_)
    for s in (-1,1):
        q.tube((-.35*L,s*.42*B,1.06),(.0,s*.42*B,1.06),.011,'Vit',n=4)
        for i in range(5):
            q.block((-.35+.0875*i)*L,s*.42*B,.96,.02,.02,.22,'Vit')
    q.vertical(.05*L,0,1.25,1.75,.014,'Vit',n=4)
    for u,v in ((-.3,.2),(-.24,-.25),(-.16,.1),(-.1,-.3)):
        står(q,u*L,v,.86,dice.choice(KLÄDER),.34)
    vimpel(q,-.49*L,0.,.42,1.3)


def i_fart(x, d, a, L, B, kraft=.7):
    """Give a moving boat its wake. Returns the place and the course again."""
    KÖLVATTEN.append((x+.5*L*cos(a),d+.5*L*sin(a),a,L,.46*B,kraft))
    return x, d, a


def brygga(p, x0, d0, x1, d1, ramp=True, stolpar=(), bred=.72):
    """A floating jetty of planks. Returns its frame, u along it from the shore, and its length."""
    l = hypot(x1-x0,d1-d0)
    q = Del(p,x0,d0,SJÖ,atan2(d1-d0,x1-x0))
    a = 1.7 if ramp else 0.
    n = round((l-a)/4.4)
    for i in range(n):
        q.block(a+(i+.5)*(l-a)/n,0,.06,(l-a)/n-.5,bred-.08,.22,'Pråm')
    n = round((l-a)/.17)
    for i in range(n):
        q.block(a+(i+.5)*(l-a)/n,0,.2,.15,bred,.05,'Brygga')
    for s in (-1,1):
        q.block(a+(l-a)/2,s*(bred/2+.02),.17,l-a,.04,.09,'Trä')
    if ramp:
        z = -SJÖ+.035
        q.face([(-.45,-.4,z),(-.45,.4,z),(a+.12,.4,.24),(a+.12,-.4,.24)][::-1],'Brygga')
        for s in (-1,1):
            q.tube((-.45,s*.4,z+.32),(a+.1,s*.4,.56),.014,'Vit',n=4)
            for t in (0.,.5,1.):
                q.tube((-.45+t*(a+.5),s*.4,z+(.24-z)*t),(-.45+t*(a+.5),s*.4,z+.32+(.24-z)*t),.014,'Vit',n=4)
    for u,w in stolpar:
        stolpe(p,*q.plats(u,bred/2-.07)[:2],SJÖ+.22,1.1,w)
    return q, l


p, bryggor, folk = city_parts(), city_parts(), []
hamn = Random(77)
BÅTAR = (('Lack vit','Lack blå','Kapell blå'),('Lack vit','Lack röd','Kapell röd'),('Lack vit','Lack marin','Kapell blå'),('Lack marin','Lack vit','Kapell sand'),('Lack vit','Lack grön','Kapell grön'),
         ('Mahogny','Lack vit','Kapell sand'),('Lack vit','Lack blå','Kapell sand'),('Lack röd','Lack vit','Kapell blå'),('Lack vit','Lack marin','Kapell röd'))
START = V(.7,KANT), V(8.9,KANT), (17.9,-6.4)
SLUT = (4.1,-41.4), (15.4,-38.6), (21.7,-22.6)
for n,((x0,d0),(x1,d1)) in enumerate(zip(START,SLUT)):
    q, l = brygga(bryggor,x0,d0,x1,d1,stolpar=[(u,14. if j%2 == 0 or n == 0 else 0.) for j,u in enumerate(np.arange(4.4,hypot(x1-x0,d1-d0)-1.,6.6))])
    antal = round((l-5.6)/2.2)
    for i in range(antal+1):
        u = 3.9+2.2*i
        for s in (-1,1):                            # booms between the berths
            if u < l-.8 and not (n == 0 and s < 0 and u < 15.):
                q.tube((u-1.1,s*.36,.12),(u-1.1,s*2.3,.1),.022,'Stål',n=4)
                q.vertical(u-1.1,s*2.3,-.05,.16,.06,'Lack orange' if (i+n)%4 == 0 else 'Vit',n=6)
    for i in range(antal):
        u = 3.9+2.2*i
        if i%3 == 1:
            q.block(u+.4,-.28,.42,.1,.09,.36,'Lack marin')      # a post with water and power
            q.block(u+.4,-.28,.62,.12,.11,.05,'Vit')
        for s in (-1,1):
            if n == 0 and s < 0 and u < 15.:        # room for the steamer
                continue
            if hamn.random() < .1 and not (n == 0 and u > 30.):
                continue
            slag = hamn.random()
            if i < 2 and slag < .62:
                slag = .8
            k = hamn.uniform(1.08,1.32)
            lång = (2.7 if slag < .62 else 2.4 if slag < .88 else 2.2)*k
            x, d, _ = q.plats(u+hamn.uniform(-.08,.08),s*(.46+lång/2+hamn.uniform(0.,.16)))
            if not syns(x,d,1.4):
                continue
            for o in (-.55,.55):                    # mooring lines to the jetty and to the booms
                q.tube((u+o,s*.34,.24),(u+.3*o,s*(.62+.08*lång),.3*k),.012,'Segel',n=3)
                q.tube((u+2.*o,s*2.2,.12),(u+.7*o,s*(.4+.86*lång),.27*k),.01,'Segel',n=3)
            f = Del(p,x,d,SJÖ,q.vrid-s*pi/2+hamn.uniform(-.04,.04)+(pi if hamn.random() < .2 else 0.),k)
            ombord, flagga = (1 if hamn.random() < .3 else 0)*hamn.choice((1,2)), hamn.random() < .4
            if slag < .62:
                färg, rand, kapell = hamn.choice(BÅTAR)
                segelbåt(f,färg,rand,kapell,hamn.choice(('Däck','Däck','Teak')),folk=ombord,tänt=hamn.random() < .4,flagga=flagga)
            elif slag < .88:
                motorbåt(f,hamn.choice(('Lack blå','Lack marin','Lack röd','Lack grön')),hamn.choice(('Lack vit','Kapell blå','Lack vit')),ombord,flagga)
            else:
                snipa(f,hamn.choice(('Kapell blå','Kapell grön','Kapell sand')),ombord)
        if hamn.random() < .55:
            folk.append((*q.plats(u+.9,hamn.uniform(-.1,.1))[:2],SJÖ+.225,hamn.choice((1,2,2,3))))
    if n < 2:                                       # a cross pontoon at the end
        t = Del(q,l+.42,0.,0.)
        t.block(0,0,.06,.72,4.6,.22,'Pråm')
        for i in range(28):
            t.block(0,(i-13.5)*.17,.2,.84,.15,.05,'Brygga')
        for s in (-1,1):
            stolpe(bryggor,*t.plats(-.3,s*2.1)[:2],SJÖ+.22,1.1,14.)
        bänk(bryggor,*t.plats(-.2,.9)[:2],SJÖ+.225,q.vrid+pi/2)
        folk += [(*t.plats(.05,v)[:2],SJÖ+.225,k) for v,k in ((-1.3,2),(1.6,1))]
q = Del(p,4.3,-43.3,SJÖ,.02+pi,1.62)                 # the big wooden yacht at the end of the first jetty
segelbåt(q,'Mahogny','Lack vit','Kapell sand','Teak',folk=2,tänt=True,flagga=True)
motorbåt(Del(p,15.9,-40.4,SJÖ,-.1,1.5),'Lack marin','Lack vit',2,True)
x, d, a = i_fart(-4.5,-9.9,pi+.3,7.4,1.8,.85)
ångare(Del(p,x,d,SJÖ,a))
flaggor.append((*Del(None,x,d,SJÖ,a).plats(-.5*7.4,0.,1.5),.62))
bryggor.vertical(*Del(None,x,d,SJÖ,a).plats(-.5*7.4,0.,0.)[:2],SJÖ+.55,SJÖ+1.56,.013,'Vit',n=4)
lampor.append((Del(None,x,d,SJÖ,a).plats(-.2,1.3,1.1),10.))
skärgårdsbåt(Del(p,*V(4.9,KANT-.95),SJÖ,VRID,1.12))
skärgårdsbåt(Del(p,*V(12.6,KANT-.95),SJÖ,VRID+pi,1.),band_='Lack blå')
p.draw('Båtar i marinan',0,0,0)
bryggor.draw('Bryggor',0,0,0)
strollers('På bryggorna',31,folk,KLÄDER,.4)

# --- Trees ------------------------------------------------------------------------------------------------------------
grön, upp = Random(1300), xyz(0,0,1)-xyz(0,0,0)
löv = Batch([foliage('Löv '+h,h) for h in ('2f4a2a','40642f','587f38','759842','9db253','86a95c','a5c169','bcd07f','cbb06a','37603a','6a8b3f','a99a4e','6f8f4e')])
barr = Batch([foliage('Barr '+h,h) for h in ('294833','376040','49744a','5e8a53','799d5f','93b06f')])
blom = Batch([foliage('Blom '+h,h) for h in ('3f6d3a','d9453b','f3c04a','f6efe2','c65a8c','7d6bb5')])
kvistar = city_parts()
LIND, EK, BJÖRK, AL, SLY = (0,1,2,3), (0,9,1,10), (12,5,6,7), (0,9,1,2), (2,3,4,12)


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


def lövträd(x, d, z, h, bred=1., ton=LIND, grenar=26, n=9, blad=.72, stam=.34):
    span = TreeSpan(x,d,z,löv,kvistar)
    kvistar.tube((x,d,z-.12),(x,d,z+.44*h),.027*h,'Trä',.015*h,6)
    kärna(löv,x,d,z+h*(stam+.95)/2,.17*h*bred,.225*h*(1.2-stam)/.86,ton[0])
    for j in range(grenar):
        t, a = (j+.5)/grenar, 2.4*j+grön.uniform(-.2,.2)
        w = bred*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(stam+(.86-stam)*t)
        if j%2 == 0:
            kvistar.tube((x,d,z+.36*h),c,.011*h,'Trä',.004*h,4)
        k = h*grön.uniform(.16,.2)*(18/grenar)**.36
        knippe(xyz(*c),k*bred,k,ton,n,blad)
    span.finish()


def björk(x, d, z, h, stammar=1, grenar=24, n=7, bred=1.):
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
            knippe(xyz(*c),k,1.05*k,BJÖRK,n,.62 if n > 7 else .9)
            sida = xyz(-sin(a),cos(a),0)
            for o in (-.05*h,.0,.05*h):             # hanging shoots, chains of small leaves
                q = xyz(*c)+sida*o+xyz(cos(a),sin(a),0)*.03*h
                for i in range(grön.choice((2,3))):
                    e = q-upp*h*.062+sida*grön.uniform(-.012,.012)*h
                    b, v = sida*h*grön.uniform(.012,.02), q.lerp(e,.45)
                    löv.face([q,v-b,e,v+b],grön.choice(BJÖRK if i else BJÖRK[1:]))
                    q = q-upp*h*.052
    span.finish()


def tall(x, d, z, h, moln=9, n=46):
    """A pine: a bare stem, grey below and copper above, and flat clouds of needles."""
    span = TreeSpan(x,d,z,barr,kvistar)
    lut, a0, stor = grön.uniform(-.06,.06)*h, grön.uniform(0.,tau), (9/moln)**.55
    kvistar.tube((x,d,z-.12),(x+.4*lut,d,z+.4*h),.026*h**.9,'Trä',.02*h**.9,7)
    kvistar.tube((x+.4*lut,d,z+.4*h),(x+lut,d,z+.9*h),.02*h**.9,'Tallbark',.007*h**.9,6)
    for i in range(moln):
        t = i/(moln-1)
        a, w = a0+2.4*i+grön.uniform(-.35,.35), h*(.215-.17*t**1.6)*grön.uniform(.75,1.15)*(i < moln-1)
        r, e = h*(.165-.05*t)*grön.uniform(.88,1.12)*stor, h*.058*grön.uniform(.85,1.15)*stor
        X, D, Z = x+lut*(.55+.4*t)+w*cos(a), d+w*sin(a), z+h*(.52+.43*t)+grön.uniform(-.015,.015)*h
        kvistar.tube((x+lut*(.5+.4*t),d,Z-.07*h),(X,D,Z),.0095*h,'Tallbark',.004*h,4)
        ton = min(3,max(0,round(.9+1.9*t+grön.uniform(-.5,.5))))
        kärna(barr,X,D,Z,.62*r,.62*e,max(0,ton-1))
        for j in range(n):
            v = 1-1.75*(j+.5)/n
            b, q = 2.39996*j+grön.uniform(-.3,.3), sqrt(max(0.,1-v*v))
            c = xyz(X+.6*r*q*cos(b),D+.6*r*q*sin(b),Z+.62*e*v)
            for o in (-.6,0.,.6):
                s = xyz(-sin(b+o),cos(b+o),0)*.05*r
                barr.face([c-s,c+s,c+xyz(cos(b+o),sin(b+o),0)*r*grön.uniform(.32,.52)+upp*e*(.35*v+grön.uniform(.1,.6))],min(5,max(0,ton+round(1.4*v)+grön.choice((-1,0,0,1)))))
    span.finish()


def buske(x, d, z, r, ton=None):
    ton = ton or grön.choice((LIND,AL,SLY))
    span = TreeSpan(x,d,z,löv,kvistar)
    kärna(löv,x,d,z+.4*r,.72*r,.5*r,ton[0])
    for j in range(11):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/11)
        knippe(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*grön.uniform(.7,1.)),.44*r,.38*r,ton,8,.86)
    span.finish()


def en(x, d, z, h):
    """A juniper, a dense dark flame."""
    span = TreeSpan(x,d,z,barr,kvistar)
    kärna(barr,x,d,z+.38*h,.16*h,.34*h,0)
    for j in range(150):
        t, a = (j+.5)/150, 2.39996*j
        w = .25*h*sin(pi*(.16+.8*t))**.8*(1+.22*sin(3*a)+.16*sin(7*t*pi))
        c, s = xyz(x+.75*w*cos(a),d+.75*w*sin(a),z+h*(.02+.78*t)), xyz(-sin(a),cos(a),0)*.034*h
        barr.face([c-s,c+s,c+xyz(cos(a),sin(a),0)*grön.uniform(.05,.12)*h+upp*grön.uniform(.12,.26)*h],grön.choice((1,2,3,3) if t > .3 else (0,1,2)))
    span.finish()


def vass(x, d, z, h=.6, n=12):
    for _ in range(n):
        a, b, k = x+grön.uniform(-.3,.3), d+grön.uniform(-.24,.24), h*grön.uniform(.6,1.15)
        rot, böj, w = xyz(a,b,z-.05), xyz(grön.uniform(-.06,.2)*k,grön.uniform(-.1,.1)*k,0), xyz(1,grön.uniform(-.6,.6),0)*.022
        löv.face([rot-w,rot+w,rot+upp*k+böj],grön.choice((12,5,10,3)))
        if grön.random() < .25:
            t = rot+upp*(k+.04)+böj
            löv.face([t-w*.7,t+w*.7,t+upp*.17*k+w*.3,t+upp*.17*k-w*.3],grön.choice((8,11)))


def rabatt(x, d, z, r, färger=(1,2,3)):
    """A small bed or tub of flowers."""
    for j in range(14):
        a, w = 2.4*j, r*sqrt((j+.5)/14)
        c = xyz(x+w*cos(a),d+w*sin(a),z+grön.uniform(.02,.1))
        for m,k,o in ((0,.075,-.05),(grön.choice(färger),.05,.035)):
            s, t = xyz(cos(a+o),sin(a+o),0)*k, xyz(-sin(a+o),cos(a+o),0)*k
            blom.face([c-s+upp*o,c-t+upp*o,c+s+upp*(o+.02),c+t+upp*(o+.02)],m)


def planterat(vad):
    """Hand over what has been planted so far."""
    global kvistar
    kvistar.draw('Crown clusters • Grenar '+vad,0,0,0)
    kvistar = city_parts()
    for batch,namn in ((löv,'Crown clusters • '+vad),(barr,'Pine foliage • '+vad)):
        if batch.vs:
            batch.flush(namn)['breeze'] = .34


# --- Islets of smooth rock --------------------------------------------------------------------------------------------
group('12  •  Holmarna')
HOLMAR = (                                # backs of rock (x, d, half width, half depth, height) and levelled plots (x, d, half width, half depth, height)
    (((-11.2,-43.1,5.2,4.8,1.5),(-6.2,-45.1,4.6,4.2,1.),(-3.9,-47.6,2.7,2.6,.62),(-9.2,-49.4,5.,3.4,.9),(-14.6,-47.6,3.8,3.6,1.),(-5.3,-41.4,3.1,2.3,.7),(-3.1,-44.2,1.8,2.2,.42),(-14.4,-52.4,3.4,3.,.6)),((-4.6,-44.1,1.75,1.45,.92),(-11.6,-42.,1.,.9,1.38))),
    (((-19.4,-24.4,4.4,3.6,1.),(-16.8,-25.6,3.,2.6,.55),(-21.,-27.,3.4,2.8,.8)),((-18.9,-24.6,1.7,1.35,.78),)),
    (((12.4,-52.6,2.6,2.2,.75),(14.2,-53.8,2.,1.7,.45),(10.5,-53.3,1.3,1.1,.3)),()),
    (((.3,-50.9,1.2,1.,.3),(1.5,-52.,.8,.7,.2)),()),
    (((-25.4,27.,2.3,4.4,.45),(-24.6,31.,1.9,3.4,.35)),()),
    (((-29.6,44.,2.8,5.,.5),),()),
    (((-25.4,58.,1.6,4.6,.35),),()))


def berg(k, x, d):
    """The height of an islet above the lake: low backs that the ice has worn smooth, with a level plot for a house."""
    kupor, tomter = HOLMAR[k]
    x, d = np.asarray(x,float), np.asarray(d,float)
    t = np.stack([h*(1-((x-a)/w)**2-((d-b)/l)**2) for a,b,w,l,h in kupor])
    z = np.maximum(np.log(np.exp(np.clip(6*t,-60.,60.)).sum(0))/6,-1.)
    z = z+(.07*np.sin(1.9*x+.8*d+k)*np.cos(1.6*d-.7*x)+.03*np.sin(4.1*x-2.3*d))*np.clip(2.5*z,0.,1.)
    for a,b,w,l,h in tomter:
        m = 1-mjuk((np.maximum(np.abs(x-a)/w,np.abs(d-b)/l)-1)/.5)
        z = z*(1-m)+h*m
    return float(z) if z.ndim == 0 else z


def häll():
    """Granite with long cracks and lichen. Heather and grass grow where the mesh says so, algae darken it along the water."""
    g = bd._Graph(surface('Häll','b3a598',.84))
    turf, höjd = (g.node('Attribute',attribute_name=k).outputs['Fac'] for k in ('Gräs','Höjd'))
    ramp = lambda t, low, high, a=0., b=1.: g.node('MapRange',t,low,high,a,b).outputs[0]
    fläck = g.noise(2.1,4.)
    sten = g.blend(ramp(g.noise(.5,4.),.36,.66),color('bcaa9c'),color('97877d'))
    sten = g.blend(ramp(g.noise(3.6,3.),.5,.74,0.,.5),sten,color('d2b9a6'))
    sten = g.blend(ramp(g.noise(7.,3.),.6,.7,0.,.45),sten,color('74706b'))
    böjd = g.node('VectorMath',g.node('NewGeometry').outputs['Position'],(.17,.62,.3),operation='MULTIPLY').outputs[0]
    böjd = g.node('VectorMath',böjd,g.node('TexNoise',böjd,None,1.3,2.).outputs[1],operation='ADD').outputs[0]
    sten = g.blend(ramp(g.node('TexVoronoi',böjd,None,1.05,feature='DISTANCE_TO_EDGE').outputs['Distance'],.002,.014,.5,0.),sten,color('54473f'))
    gräs_ = g.blend(ramp(g.noise(.9,3.),.38,.64),color('5f7f3c'),color('97a653'))
    gräs_ = g.blend(ramp(g.noise(3.1,3.),.56,.68,0.,.6),gräs_,color('95647f'))         # heather
    ton = g.blend(g.node('MapRange',g.math('ADD',turf,g.math('MULTIPLY_ADD',fläck,.7,-.35)),.4,.6,0.,1.,interpolation_type='SMOOTHSTEP').outputs[0],sten,gräs_)
    våt = g.node('MapRange',g.math('MULTIPLY_ADD',fläck,.1,höjd),.09,.2,.8,0.,interpolation_type='SMOOTHSTEP').outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(våt,ton,color('4a4038')))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .3,.03
    g.nt.links.new(g.noise(4.2,4.),bump.inputs['Height'])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


häll()
for k,(kupor,tomter) in enumerate(HOLMAR):
    x0, x1 = min(a-w for a,b,w,l,h in kupor)-.6, max(a+w for a,b,w,l,h in kupor)+.6
    d0, d1 = min(b-l for a,b,w,l,h in kupor)-.6, max(b+l for a,b,w,l,h in kupor)+.6
    steg = .2 if k == 0 else .26 if k < 4 else .34
    ob, x, d, z = nät('Outer skerry',np.arange(x0,x1,steg),np.arange(d0,d1,steg),lambda x,d,k=k: sjö(d)+berg(k,x,d),lambda x,d,k=k: berg(k,x,d) > -.42,'Häll')
    h = berg(k,x,d)
    fläck = .5+.5*np.sin(1.1*x+.5*d+1.7*k)*np.cos(.9*d-.55*x+k)
    turf = mjuk((h-.3)/.45)*(.2+.75*fläck)
    for a,b,w,l,_ in tomter:
        r = np.maximum(np.abs(x-a)/w,np.abs(d-b)/l)
        turf = np.maximum(turf,.95*(1-mjuk((r-1.25)/.5)))
    märk(ob,Gräs=turf if k < 2 else .3*turf if k < 4 else mjuk((h-.05)/.15),Höjd=h)
PÅ = lambda k, x, d: float(sjö(d))+berg(k,x,d)       # the ground on an islet


# --- Red cottages -----------------------------------------------------------------------------------------------------
def stuga(q, w=3., l=2.1, h=1.3, resning=.95, fram=(('f',-1.02),('f',1.02)), sockel=.14, djup=.4, glas='Fönster'):
    """A red cottage with white corners. Its front looks along -v, the ridge runs along u."""
    q.block(0,0,(sockel-djup)/2,w-.08,l-.08,sockel+djup,'Sten')
    q.block(0,0,sockel+h/2,w,l,h,'Falu')
    for s in (-1,1):
        for t in (-1,1):
            q.block(s*(w/2-.04),t*(l/2-.04),sockel+h/2,.14,.14,h,'Vit')
    z = sockel+h
    sadel(q,l,w,z,resning,'Panna','Falu',.15,pi/2)
    for sort,u in fram:
        if sort == 'f':
            ruta(q,u,-l/2,sockel+.42,.48,.62,'Vit',2,glas)
        else:
            yta(q,u-.28,u+.28,sockel,sockel+1.08,-l/2-.012,'Vit')
            yta(q,u-.22,u+.22,sockel,sockel+1.02,-l/2-.022,'Lack grön')
            yta(q,u-.14,u+.14,sockel+.55,sockel+.92,-l/2-.03,'Fönster')
            q.block(u,-l/2-.2,sockel/2-.02,.7,.4,sockel,'Sten')
    for s in (-1,1):
        f = Del(q,0.,0.,0.,s*pi/2)
        ruta(f,.0,-w/2,sockel+.42,.5,.62,'Vit',2)
        ruta(f,.0,-w/2,z+.1,.34,.4,'Vit',2)
    q.block(.27*w,.12*l,z+resning+.02,.3,.3,.7,'Tegel mörkt')
    q.block(.27*w,.12*l,z+resning+.38,.38,.38,.06,'Sten')


def glasveranda(q, sockel=.14):
    """A glazed porch below its own small gable, to stand against a front."""
    q.block(0,0,(sockel-.4)/2,1.12,.86,sockel+.4,'Sten')
    q.block(0,0,sockel+.21,1.04,.8,.42,'Falu')
    q.block(0,0,sockel+.72,.98,.74,.62,'Fönster')
    for u in (-.5,-.17,.17,.5):
        for t in (-1,1):
            q.block(u,t*.38,sockel+.52,.06,.06,1.04,'Vit')
    for s in (-1,1):
        q.block(s*.5,0.,sockel+.52,.06,.06,1.04,'Vit')
    for z in (.43,.8,1.04):
        q.block(0,0,sockel+z,1.08,.84,.05,'Vit')
    sadel(q,1.04,.8,sockel+1.06,.44,'Panna','Falu',.1)


def ring(q, u, v, w, r, m='Lack orange'):
    """A lifebuoy that hangs in the plane v = const."""
    slang(q,[(u+r*cos(tau*i/12),v,w+r*sin(tau*i/12)) for i in range(13)],.28*r,m,6)


def badare(p, x, d, z, vrid, m, duk_):
    """Someone in the sun on a towel."""
    q = Del(p,x,d,z,vrid)
    q.block(0,0,.012,.95,.42,.02,duk_)
    q.tube((-.12,0,.07),(.22,0,.075),.075,m,.085,6)
    q.tube((.22,0,.08),(.36,0,.1),.055,'Hud',.06,6)
    q.block(.38,0,.1,.09,.12,.1,dice.choice(HÅR))
    for s in (-1,1):
        q.tube((-.12,s*.045,.06),(-.46,s*.06,.045),.034,'Hud',n=5)
        q.tube((.2,s*.09,.06),(.0,s*.17,.035),.024,'Hud',n=4)


def simmare(p, x, d, vrid, mössa=None):
    q = Del(p,x,d,float(sjö(d)),vrid)
    q.vertical(0,0,-.06,.025,.085,'Hud',.06,n=8)
    q.vertical(.015,0,.02,.15,.058,'Hud',.062,n=8)
    q.vertical(.0,0,.08,.185,.072,mössa or dice.choice(HÅR),.045,n=8)
    for s in (-1,1):
        q.tube((.02,s*.07,-.01),(.26,s*.13,.012),.022,'Hud',.014,5)


def mås(p, x, d, z, a, k=1., lyft=.1):
    """A gull that glides."""
    q = Del(p,x,d,z,a,k)
    rings(q,[[(u,r*cos(tau*i/6),r*sin(tau*i/6)+w) for i in range(6)] for u,r,w in ((-.2,.012,.02),(-.05,.045,0.),(.1,.045,0.),(.17,.03,.012),(.22,.004,0.))],'Vit')
    for s in (-1,1):
        v = [(.07,s*.03,.02),(.09,s*.24,.02+lyft),(.0,s*.5,lyft-.01),(-.05,s*.24,.015+lyft),(-.06,s*.03,.02)]
        q.face(v if s > 0 else v[::-1],'Vit')
        q.face([(a,b,c-.008) for a,b,c in (v[::-1] if s > 0 else v)],'Puts grå')
        t = [(.0,s*.501,lyft-.007),(.032,s*.42,lyft+.004),(-.018,s*.42,lyft+.002)]
        q.face(t if s < 0 else t[::-1],'Mörk')
        q.face([(a,b,c-.016) for a,b,c in (t[::-1] if s < 0 else t)],'Mörk')


def svan(p, x, d, a, k=1., m='Vit'):
    q = Del(p,x,d,float(sjö(d)),a,k)
    rings(q,[[(u,b*cos(tau*i/8),w+h*sin(tau*i/8)) for i in range(8)] for u,b,h,w in ((-.34,.02,.02,.17),(-.18,.12,.1,.09),(.02,.15,.13,.07),(.18,.08,.09,.07),(.24,.02,.03,.08))],m)
    slang(q,[(.18,0,.1),(.25,0,.2),(.22,0,.32),(.24,0,.42),(.31,0,.44)],.03,m,6)
    q.tube((.31,0,.44),(.4,0,.415),.02,'Lack orange',.006,4)


p, folk, tomt = city_parts(), [], city_parts()
# The islet in front: cottage, jetty, flag, boats and bathers.
q = Del(p,-4.6,-44.1,PÅ(0,-4.6,-44.1),-.24)
stuga(q)
glasveranda(Del(q,0.,-1.46))
q.block(0.,-2.16,.03,.7,.34,.1,'Sten')
q.block(-1.02,-1.14,.5,.6,.16,.12,'Vit')
q.block(1.02,-1.14,.5,.6,.16,.12,'Vit')
for u in (-1.2,-1.02,-.84,.84,1.02,1.2):
    rabatt(*q.plats(u,-1.15,.55),.07,(1,3))
for i in range(4):                                  # a stack of birch logs at the gable
    for j in range(7-i):
        q.tube((-1.56-.14,-.5+.13*j+.065*i,.07+.115*i),(-1.56+.02,-.5+.13*j+.065*i,.07+.115*i),.06,'Näver',n=6)
lampor.append((q.plats(-1.0,-1.9,.55),7.))
lampor.append((q.plats(1.05,-1.9,.55),7.))
stolpe(p,*(lambda x,d: (x,d,PÅ(0,x,d)))(-2,-45.3),1.05,14.)
x, d = -2.2,-46.5
p.vertical(x,d,PÅ(0,x,d)-.1,PÅ(0,x,d)+3.5,.034,'Vit',.02,n=7)
p.vertical(x,d,PÅ(0,x,d)+3.5,PÅ(0,x,d)+3.58,.05,'Guld',n=7)
flaggor.append((x,d,PÅ(0,x,d)+3.42,1.05))
bord(p,-6.6,-46.6,PÅ(0,-6.6,-46.6)+.01,.3,3)
parasoll(p,-6.6,-46.6,PÅ(0,-6.6,-46.6),'Duk röd',.52,.86)
q, l = brygga(tomt,-4.2,-39.8,-3.4,-36.2,ramp=False,bred=.8)          # its jetty, on poles
for u in (.4,1.6,2.8,3.5):
    for s in (-1,1):
        q.vertical(u,s*.43,-.5,.42,.05,'Trä',n=6)
tomt.face([(-4.65,-40.5,PÅ(0,-4.6,-40.6)+.04),(-4.05,-40.62,PÅ(0,-4.1,-40.6)+.04),(*q.plats(.15,-.36,.25),),(*q.plats(.15,.36,.25),)],'Brygga')
for t in (.1,.26):
    tomt.tube(q.plats(l,-.14,t),q.plats(l+.02,.14,t),.012,'Stål',n=4)
for s in (-1,1):
    tomt.tube(q.plats(l+.01,s*.14,-.2),q.plats(l+.01,s*.14,.55),.014,'Stål',n=4)
eka(Del(p,*q.plats(1.7,.95)[:2],SJÖ,q.vrid+.05,1.15),'Lack grön')
ring(Del(p,*q.plats(2.8,-.5,.36),q.vrid),0,0,0,.13)
sitter(Del(p,*q.plats(3.42,-.2,.21),q.vrid),0,0,0,'Lack röd',.42)
sitter(Del(p,*q.plats(3.4,.2,.21),q.vrid),0,0,0,'Lack blå',.42)
badare(p,*q.plats(2.2,.02,.226),q.vrid+.06,'Lack turkos','Duk gul')
for x,d,a,m,t in ((-1.95,-44.3,.5,'Lack röd','Duk blå'),(-2.2,-47.6,.9,'Lack marin','Duk vit'),(-3,-48.5,.6,'Lack gul','Duk röd'),(-8,-49.2,.4,'Lack grön','Duk gul')):
    badare(p,x,d,PÅ(0,x,d)+.02,a,m,t)
for x,d,a in ((-1.3,-38.4,2.4),(-0.6,-39.7,2.9),(-5.7,-37,.6),(0,-46.2,2.6),(-3.6,-32.,.5)):
    simmare(p,x,d,a,dice.choice(('Lack röd','Lack gul',None,None)))
folk += [(-3,-45.5,PÅ(0,-3,-45.5)+.01,2),(-5.5,-41.8,PÅ(0,-5.5,-41.8)+.01,1)]
b = Del(p,-8,-44.1,PÅ(0,-8,-44.1)+.16,1.1,.95)  # a dinghy drying keel up
skrov(b,1.7,.66,(.02,.02,.06),'Lack blå','Lack vit','Trä',.7,'Lack blå')
b.block(0,0,.13,1.3,.05,.08,'Lack vit')
q = Del(p,-11.6,-42.,PÅ(0,-11.6,-42.),.32)         # the sauna on the highest back
stuga(q,1.9,1.5,1.05,.62,(('d',-.4),('f',.45)),.1)
# The second islet.
q = Del(p,-18.9,-24.6,PÅ(1,-18.9,-24.6),.12)
stuga(q,2.8,2.,1.25,.9,(('f',-.95),('d',0.),('f',.95)))
lampor.append((q.plats(.4,-1.5,.6),7.))
q, l = brygga(tomt,-16.2,-27.6,-14.,-28.6,ramp=False,bred=.7)
for u in (.4,1.4,2.2):
    for s in (-1,1):
        q.vertical(u,s*.38,-.5,.4,.045,'Trä',n=6)
snipa(Del(p,*q.plats(1.5,.85)[:2],SJÖ,q.vrid+pi,1.),'Kapell sand')
# A beacon on the bare skerry.
x, d = 12.4,-52.6
q = Del(p,x,d,PÅ(2,x,d)-.06,0.,1.15)
lathe(q,0,0,[(-.3,.42),(.16,.36)],'Sten',12)
lathe(q,0,0,[(.16,.27),(.62,.245)],'Lack vit',14)
lathe(q,0,0,[(.62,.245),(1.02,.225)],'Lack röd',14)
lathe(q,0,0,[(1.02,.225),(1.42,.205)],'Lack vit',14)
lathe(q,0,0,[(1.42,.3),(1.48,.3)],'Järn',14)
lathe(q,0,0,[(1.48,.15),(1.76,.15)],'Lykta',10)
lathe(q,0,0,[(1.76,.2),(1.92,.03),(2.02,.012)],'Lack röd',12)
for i in range(8):
    q.vertical(.28*cos(tau*i/8),.28*sin(tau*i/8),1.48,1.66,.009,'Vit',n=3)
slang(q,[(.28*cos(tau*i/16),.28*sin(tau*i/16),1.66) for i in range(17)],.01,'Vit',4)
q.block(0.,-.262,.4,.17,.03,.42,'Lack marin')
lampor.append((q.plats(-.5,-.6,1.5),10.))
for x,d,a in ((13.8,-54.1,.6),(14.6,-53.6,2.4),(.4,-51.,.4),(1.5,-52.,2.6),(10.6,-53.4,1.2)):     # gulls that rest
    rings(Del(p,x,d,PÅ(2 if x > 5. else 3,x,d)+.1,a),[[(u,r*cos(tau*i/6),r*sin(tau*i/6)+w) for i in range(6)] for u,r,w in ((-.15,.01,.03),(-.03,.05,.01),(.07,.045,.03),(.12,.035,.09),(.17,.005,.09))],'Vit')

# The hut on the raft.
q = Del(p,-4.95,-24.2,SJÖ,-.24)
for v in (-1.5,-.5,.5,1.5):
    q.tube((-2.35,v,.02),(2.35,v,.02),.22,'Pråm',n=10)
for i in range(29):
    q.block((i-14)*.17,0,.255,.15,3.9,.05,'Brygga')
for s in (-1,1):
    q.block(0,s*1.978,.19,5.02,.05,.15,'Trä')
    q.block(s*2.488,0,.185,.05,3.9,.15,'Trä')
hus_ = Del(q,.3,.55,.28)
stuga(hus_,2.8,2.,1.25,.95,(('f',-.88),('d',0.),('f',.88)),.06,.05)
ring(hus_,1.32,-1.05,.66,.12)
# A miniature midsommarstång opposite the flagpole, with twin birch rings.
q.vertical(2.11,-.55,.275,2.65,.055,'386f39',.042,n=6)
q.tube((1.434,-.55,2.221),(2.786,-.55,2.221),.062,'44803a',n=6)
for s in (-1,1):
    x = 2.11+s*.458
    q.vertical(x,-.55,2.039,2.21,.018,'Lack gul',n=5)
    krans(q,x,-.55,1.835,.223)
    for i,m in enumerate(('Flagg blå','Flagg gul')):
        a = 2.11+s*(.643-.067*i)
        q.face([(a-.032,-.55,2.2),(a+.069,-.58,1.771-.169*i),
                (a+.134,-.58,1.789-.169*i),(a+.032,-.55,2.2)],m)
    hus_.block(.879*s,-1.092,.461,.63,.15,.121,'Vit')
    for i in range(6):
        u = .879*s+(i-2.5)*.091
        lathe(hus_,u,-1.112,[(.511,.056),(.578,.052),(.609,.02)],
              ('cf3842','f9b743','fff7e4')[i%3],6)
lampor.append((q.plats(1.919,-.91,2.18),3.))
räcke(p,[q.plats(u,v,.28) for u,v in ((-2.4,-.7),(-2.4,.2),(-2.4,1.1),(-2.4,1.88),(-1.4,1.88),(-.2,1.88),(1.,1.88),(2.4,1.88),(2.4,.9),(2.4,-.1),(2.4,-1.))],.36,'Vit',1,.014)
bord(q,-1.55,-1.05,.28,.2,2)
parasoll(q,-1.55,-1.05,.28,'Duk gul',.5,.84)
står(q,1.35,-1.5,.28,'Lack marin',.42)
sitter(q,.25,-1.84,.29,'Lack röd',.42)
q.vertical(-2.3,-1.78,.2,2.9,.03,'Vit',.018,n=6)
flaggor.append((*q.plats(-2.3,-1.78,2.84),.78))
for s in (-1,1):
    q.tube((1.9+s*.15,-2.02,-.2),(1.9+s*.15,-2.02,.72),.015,'Stål',n=4)
for w in (.05,.4):
    q.tube((1.75,-2.02,w),(2.05,-2.02,w),.013,'Stål',n=4)
stolpe(q,2.3,-1.8,.28,.95)
lampor += [(q.plats(2.3,-1.95,1.2),12.),(q.plats(-.5,-1.6,.8),9.)]
eka(Del(p,*q.plats(-3.05,.2)[:2],SJÖ,q.vrid+pi/2+.1,1.1),'Lack röd')

# Kayaks, sails and gulls.
for x,d,a,m,t in ((-3.1,-30.9,2.55,'Lack gul','c9503f'),(-4.9,-32.8,2.7,'Lack röd','f1e6d2'),(-7.,-30.6,2.6,'Lack turkos','39506a'),(-15.2,-35.,.4,'Lack orange','f1e6d2'),(9.6,-47.4,2.9,'Lack orange','3f6a8f')):
    kajak(Del(p,*i_fart(x,d,a,2.1,.5,.3)[:2],SJÖ,a,1.18),m,t)


class Krängd(Del):
    """A boat that heels."""
    def __init__(self, i, x, d, z, vrid, k, rull):
        super().__init__(i,x,d,z,vrid,k)
        self.r = cos(rull), sin(rull)

    def add(self, vs, fs, m):
        c, s = self.r
        super().add([(u,v*c-w*s,v*s+w*c) for u,v,w in vs],fs,m)


for x,d,a,k,s,(färg,rand,kapell) in ((-13.8,-9.,.35,1.3,1,BÅTAR[0]),(-18.2,1.,2.85,1.2,-1,BÅTAR[3]),(-22.4,10.,.3,1.1,1,BÅTAR[1]),(-11.6,-22.,2.9,1.3,-1,BÅTAR[5]),(-24.2,-6.6,.25,1.25,1,BÅTAR[4]),(-22.6,23.,2.8,.85,-1,BÅTAR[2]),(-26.4,37.,.3,.66,1,BÅTAR[0])):
    q = Krängd(p,*i_fart(x,d,a,2.7*k,.85*k,.45)[:2],float(sjö(d)),a,k,s*.17)
    segelbåt(q,färg,rand,kapell,segel=s*1.,folk=2)
snipa(Del(p,*i_fart(6.4,-50.,2.75,2.7,.9,.8)[:2],SJÖ,2.75,1.22),'Kapell blå',2)
for x,d,z,a,k in ((-2.4,-27.4,2.6,.4,1.2),(-9.4,-17.,3.1,2.5,1.1),(1.6,-50.,1.9,.7,1.),(-7.4,-33.,2.2,.2,1.2),(9.6,-46.,2.4,2.8,1.),(-14.5,-20.,3.4,.5,1.2),(-5.4,-15.,3.7,2.7,1.),(16.4,-45.,2.6,.3,1.1),(6.6,-30.,5.4,.6,1.)):
    mås(p,x,d,z,a,1.25*k)
for x,d,a,k,m in ((3.7,-52.8,2.7,1.,'Vit'),(4.7,-53.4,2.8,.95,'Vit'),(4.2,-54.4,2.7,.45,'Puts grå'),(4.9,-54.6,2.9,.45,'Puts grå'),(5.6,-54.2,2.7,.45,'Puts grå'),(18.6,-13.4,.4,.9,'Vit'),(19.6,-14.4,.6,.85,'Vit')):
    svan(p,x,d,a,k,m)
for x,d,m in ((-8.4,-27.6,'Lack orange'),(-9.6,-16.2,'Lack gul'),(9.6,-43.6,'Lack orange'),(-14.2,-13.6,'Lack röd'),(8.4,-51.4,'Lack röd')):      # mooring buoys
    lathe(p,x,d,[(SJÖ-.05,.05),(SJÖ+.02,.17),(SJÖ+.12,.2),(SJÖ+.24,.13),(SJÖ+.28,.04)],m,10)
    p.vertical(x,d,SJÖ+.28,SJÖ+.4,.02,'Stål',n=5)
p.draw('Stugor och småbåtar',0,0,0)
tomt.draw('Holmarnas bryggor',0,0,0)
strollers('På holmen',47,folk,KLÄDER,.4)

for x,d,h in ((-7.4,-42.1,4.3),(-9.3,-44.2,4.9),(-13,-41,4.5),(-14.5,-45.4,4.2),(-10.4,-47,3.9),(-7.7,-40.5,3.7)):
    tall(x,d,PÅ(0,x,d),h,11,92)
for x,d,h,n in ((-2.1,-42.3,2.7,2),(-7.5,-48.3,2.5,1),(-13.7,-48.6,2.8,2)):
    björk(x,d,PÅ(0,x,d),h,n,40,9)
for x,d,h in ((-6.8,-45.5,.8),(-8.2,-45.6,.95),(-3.8,-47.1,.7),(-9.9,-41,.9),(-12.3,-47.2,.8),(-3.2,-42.2,.75)):
    en(x,d,PÅ(0,x,d),h)
for x,d,r in ((-6.7,-42.8,.42),(-2.6,-45.8,.26),(-10.7,-45,.4),(-5,-46.5,.24),(-8.7,-49,.36),(-2.5,-43.2,.28)):
    buske(x,d,PÅ(0,x,d)-.04,r)
for x,d,h in ((-21.6,-24.6,3.8),(-20.6,-27.2,3.4),(-17.2,-23.4,3.3),(-22.6,-26.6,3.6)):
    tall(x,d,PÅ(1,x,d),h,10,60)
for x,d,h,n in ((-16.6,-25.4,2.4,2),(-20.6,-22.9,2.7,1)):
    björk(x,d,PÅ(1,x,d),h,n,30)
for x,d,r in ((-17.4,-26.4,.32),(-19.9,-26.6,.36),(-18.2,-27.,.26)):
    buske(x,d,PÅ(1,x,d)-.04,r)
for a,b,n in ((-6.,-50.6,9),(-2.2,-49.2,6),(-1.9,-41.4,6),(-7.7,-38.9,8),(-18.,-28.2,7),(-15.9,-23.6,8),(13.6,-55.4,7),(-9.7,-38.2,7),(-12.,-54.,8)):          # reeds in the bays
    for _ in range(n):
        x, d = a+grön.uniform(-.9,.9), b+grön.uniform(-.4,.4)
        vass(x,d,SJÖ,.62,14)
for k,ps in ((4,((-25.8,25.4),(-25.,27.),(-26.1,28.2),(-24.7,29.2),(-25.4,30.6),(-24.4,31.8))),(5,((-29.4,42.),(-30.4,43.6),(-28.8,44.4),(-29.9,46.))),(6,((-25.2,56.4),(-25.7,58.),(-25.1,59.6)))):
    for i,(x,d) in enumerate(ps):                   # wooded islands farther out
        if i%3 == 1:
            björk(x,d,PÅ(k,x,d),2.7*float(skala(d)),1,12,6)
        else:
            tall(x,d,PÅ(k,x,d),3.3*float(skala(d)),8,34)
planterat('Holmarna')

# --- The lake ---------------------------------------------------------------------------------------------------------
group('09  •  Mälaren')


def skum(x, d):
    """Where wakes foam."""
    f = np.zeros(x.shape)
    for X,D,a,L,b,kraft in KÖLVATTEN:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        efter = np.maximum(e-L,0.)
        bog = np.exp(-((t-b-.19*np.maximum(e,0.))/(.1+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.6+.5*L))*(e > 0)
        akter = .9*np.exp(-(t/(.7*b+.05*efter))**2)*np.exp(-efter/(1.6+.5*L))*(e > .97*L)
        f = np.maximum(f,kraft*np.maximum(bog,akter))
    return f


def krusning(x, d):
    h = np.sin(.7*x+.9*d)+.6*np.sin(.35*x-1.1*d)
    return .009*np.cos(1.3*x-1.1*d+h)+.005*np.sin(2.9*x+2.3*d+.8*h)+.004*np.sin(2.3*x-6.2*d)


def grunt(x, d):
    """1 where the bottom shows through."""
    f = np.exp(-np.maximum(0.,-STRAND.in_(x,d)-.3)/1.1)*(x > 15.2)
    for k in range(len(HOLMAR)):
        f = np.maximum(f,np.exp(2.2*np.minimum(0.,berg(k,x,d)+.12)))
    return f


def vatten():
    """The lake as one sheet, drawn last because the boats leave their wakes on it."""
    rows = np.concatenate((np.arange(-76.,18.,.42),np.arange(18.,92.,.9),[92.]))
    ob, x, d, z = nät('Mälaren',np.arange(-48.,36.,.42),rows,lambda x,d: sjö(d)+krusning(x,d)*skala(d),lambda x,d: (STRAND.in_(x,d) < .6)&syns(x,d,3.),'Fjord')
    u = x*np.interp(d,_d,_s)
    spår = lambda at: np.exp(-((u-at)/(.75+.012*np.maximum(0.,88.-d)))**2)
    märk(ob,Skum=skum(x,d),Grunt=np.clip(grunt(x,d)-.12,0.,1.),Kväll=spår(sunset),Morgon=spår(sunrise))


g = bd._Graph(material('Fjord'))
g.nt.nodes['Bump'].inputs['Distance'].default_value = .02
g.bs.inputs['Roughness'].default_value = .09
g.bs.inputs['Specular IOR Level'].default_value = .36
ramp = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1c4c69'), color('4b8fb0')
attr = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
grain = lambda size, low, high: g.node('MapRange',g.noise(1.,2.6,size),low,high).outputs[0]
g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',attr('Grunt'),.72),g.bs.inputs['Base Color'].links[0].from_socket,color('7d9c7c')))
path = g.math('ADD',g.math('MULTIPLY',attr('Kväll'),g.daily(dict(day=0.,evening=.8,dusk=.08,night=0.,dawn=0.))),
              g.math('MULTIPLY',attr('Morgon'),g.daily(dict(day=0.,evening=0.,dusk=0.,night=0.,dawn=.55))))
g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',path,grain((1.4,4.,1.),.5,.68)))
g.bs.inputs['Emission Color'].default_value = color('ffc98a')
spray = g.node('BsdfDiffuse',color('eef6f5'))
g.nt.links.new(g.node('MixShader',g.math('MULTIPLY',attr('Skum'),grain((4.2,4.2,1.),.24,.62)),g.bs.outputs[0],spray.outputs[0]).outputs[0],
               g.nt.nodes['Material Output'].inputs['Surface'])
bd._fade(material('Fjord'),(12.,0.,92.,.32),.2)

# --- The harbour front on the left ------------------------------------------------------------------------------------
group('13  •  Hamnen')
Z = lambda d: float(np.interp(d,_d,_z))+.03         # the level of the paving
p, ljus, folk = city_parts(), city_parts(), []


def radhus(p, x, d, vrid, typer, w=1.1, l=2.):
    """A brick terrace: stepped gables of the German kind and bay windows of the English kind by turns."""
    rad = Del(p,x,d,Z(d),vrid)
    n = len(typer)
    for i,(typ,m,tak) in enumerate(typer):
        q = Del(rad,(i-(n-1)/2)*w,.06*(i%2))
        h, r = 1.56+.05*(i%2), .84
        q.block(0,0,h/2-.1,w,l,h+.2,m)
        sadel(q,w-.04,l,h,r,tak,m,.05)
        q.block(0,-l/2-.03,.1,w+.02,.1,.24,'Sten')
        for z in (.56,1.08):
            q.block(0,-l/2-.015,z,w,.05,.045,'Sten')
        y = -l/2
        yta(q,-.42,-.14,.04,.52,y-.022,'Vit')
        yta(q,-.38,-.18,.04,.47,y-.03,dice.choice(('Lack grön','Lack marin','Mahogny')))
        q.block(-.28,y-.16,.05,.36,.24,.1,'Sten')
        if typ == 'burspråk':
            q.block(.17,y-.1,.53,.54,.24,1.04,'Vit')
            for z in (.16,.66):
                for u in (-.17,0.,.17):
                    yta(q,.17+u-.07,.17+u+.07,z,z+.28,y-.228,dice.choice(RUTOR))
            q.block(.17,y-.1,1.07,.62,.32,.05,tak)
            ruta(q,-.28,y,.64,.26,.34,'Vit',2)
            for u in (-.26,.26):
                ruta(q,u,y,1.16,.26,.32,'Vit',2)
        else:
            ruta(q,.2,y,.13,.4,.34,'Vit',2)
            for z in (.64,1.16):
                for u in (-.26,.26):
                    ruta(q,u,y,z,.26,.34,'Vit',2)
        if typ == 'trapp':
            for k in range(5):                      # brick steps with stone caps in front of the roof
                b = (w-.02)*(1-k/5)
                q.block(0,y+.03,h+k*.2+.1,b,.14,.2,m)
                for s in (-1,1) if k < 4 else ():
                    q.block(s*(b/2-.05),y+.03,h+k*.2+.215,.13,.18,.035,'Sten')
            q.block(0,y+.03,h+1.015,.27,.18,.035,'Sten')
            q.block(0,y+.03,h+1.06,.12,.12,.08,'Sten')
        ruta(q,0,y-(.04 if typ == 'trapp' else 0.),h+.1,.24,.32,'Vit',2)
        q.block(.28,.35,h+r-.12,.2,.26,.62,'Tegel mörkt')
        q.block(.28,.35,h+r+.2,.25,.31,.05,'Sten')
        if i%2 == 0:
            ljus.vertical(*q.plats(-.02,y-.06,.5),q.plats(0,0,.5)[2]+.08,.03,'Lykta',n=6)
    return rad


T, TL, TM = 'Tegel', 'Tegel ljust', 'Tegel mörkt'
rad = radhus(p,-10.4,18.1,-.2,(('trapp',T,'Panna'),('burspråk',TL,'Panna mörk'),('trapp',TM,'Panna'),('burspråk',T,'Panna'),))
lampor += [(rad.plats(u,-1.8,.7),9.) for u in (-1.6,.55)]

# The station, plain and pale, with a train in front of it.
q = Del(p,-15.3,22.4,Z(22.4),-.2,.92)
q.block(0,0,.12,5.2,1.7,.24,'Sten')
q.block(0,0,.75,5.1,1.6,1.5,'Puts gul')
q.block(0,0,1.05,1.5,1.8,2.1,'Puts gul')
q.block(0,0,1.52,5.26,1.76,.06,'Vit')
valm(q,5.1,1.6,1.55,.55,'Panna mörk',.12)
q.block(0,0,2.12,1.62,1.92,.06,'Vit')
sadel(q,1.5,1.8,2.15,.5,'Panna mörk','Puts gul',.1)
for i in range(6):
    u = (-2.2,-1.65,-1.1,1.1,1.65,2.2)[i]
    ruta(q,u,-.8,.3,.32,.52,'Vit',2,'Fönster' if i%2 else None)
    ruta(q,u,-.8,1.02,.28,.34,'Vit',2)
for u in (-.48,0.,.48):
    stålfönster(q,u,-.9,.24,.3,.74,1,2,'Fönster',.12)
    ruta(q,u,-.9,1.12,.24,.36,'Vit',2)
for a,m,o in ((.21,'Vit',.012),(.18,'Marmor',.02)):
    q.face([(a*cos(tau*i/16),-.9-o,1.86+a*sin(tau*i/16)) for i in range(16)],m)
q.block(.0,-.93,1.92,.022,.012,.13,'Mörk')
q.block(.05,-.93,1.86,.11,.012,.022,'Mörk')
q.block(0,-1.18,.86,4.8,.5,.05,'Svartplåt')          # the platform roof
for i in range(7):
    q.vertical((i/6-.5)*4.6,-1.36,0.,.84,.022,'Järn',n=5)
SPÅR = (-14.4,20.2,-.2)
q = Del(p,SPÅR[0],SPÅR[1],Z(SPÅR[1]),SPÅR[2],.92)
q.block(0,.1,-.02,9.2,1.5,.06,'Grus')
for i in range(38):
    q.block((i/37-.5)*9.,.1,.02,.09,.62,.05,'Trä')
for s in (-1,1):
    q.block(0,.1+s*.2,.06,9.1,.035,.05,'Stål')
for i,(a,b) in enumerate(((-3.95,-1.35),(-1.25,1.35),(1.45,4.05))):
    m = (a+b)/2
    q.block(m,.1,.42,b-a,.5,.52,'Lack vit')
    q.block(m,.1,.12,b-a-.2,.42,.14,'Mörk')
    q.block(m,.1,.71,b-a-.12,.42,.06,'Puts grå')
    q.block(m,-.151,.22,b-a+.004,.01,.09,'Lack marin')
    for k in range(7):
        u = m+(k-3)*.34
        yta(q,u-.14,u+.14,.38,.6,-.156,'Fönster' if (k+i)%3 else 'cool')
    for k in (-1,1):
        yta(q,m+k*.86-.085,m+k*.86+.085,.2,.63,-.16,'Lack gul')
for i in range(4):
    p.vertical(*Del(None,*SPÅR[:2],0.,SPÅR[2]).plats(-3.6+2.5*i,.75)[:2],Z(20.),Z(20.)+1.3,.024,'Järn',n=5)
    a = Del(None,*SPÅR[:2],Z(20.),SPÅR[2])
    p.tube(a.plats(-3.6+2.5*i,.75,1.26),a.plats(-3.6+2.5*i,.05,1.2),.013,'Järn',n=4)
p.tube(Del(None,*SPÅR[:2],Z(20.),SPÅR[2]).plats(-4.2,.1,1.19),Del(None,*SPÅR[:2],Z(20.),SPÅR[2]).plats(4.,.1,1.19),.007,'Järn',n=3)
lampor += [(Del(None,-15.3,22.4,Z(22.),-.2).plats(u,-1.9,.8),9.) for u in (-1.4,1.4)]


# --- Life on the quay -------------------------------------------------------------------------------------------------
def pollare(p, x, d, z):
    lathe(p,x,d,[(z-.02,.075),(z+.13,.06),(z+.15,.1),(z+.2,.1),(z+.22,.04)],'Järn',9)


def cykel(p, x, d, z, a, m, förare=None):
    """A bicycle, with someone on it or on its stand."""
    q = Del(p,x,d,z,a)
    for u in (-.22,.22):
        slang(q,[(u+.14*cos(tau*i/12),0,.15+.14*sin(tau*i/12)) for i in range(13)],.012,'Gummi',4)
    for a_,b_ in (((-.22,.15),(-.04,.16)),((-.04,.16),(.15,.36)),((-.04,.16),(-.1,.4)),((-.09,.37),(.14,.35)),((.22,.15),(.14,.42)),((-.22,.15),(-.09,.36))):
        q.tube((a_[0],0,a_[1]),(b_[0],0,b_[1]),.013,m,n=4)
    q.block(-.1,0,.42,.12,.06,.025,'Mörk')
    q.tube((.13,-.09,.43),(.13,.09,.43),.011,'Stål',n=4)
    if förare:
        for s in (-1,1):
            q.tube((-.08,s*.04,.44),(.05,s*.05,.3),.035,'293445',n=4)
            q.tube((.05,s*.05,.3),(-.02+.03*s,s*.05,.14),.028,'293445',n=4)
            q.tube((.0,s*.07,.66),(.13,s*.08,.45),.02,förare,n=4)
        q.tube((-.09,0,.44),(.01,0,.7),.062,förare,.075,6)
        q.vertical(.03,0,.7,.82,.05,'Hud',.055,n=6)
        q.vertical(.02,0,.79,.86,.062,dice.choice(('Lack vit','Lack röd','Lack turkos')),.035,n=6)


def lindkar(p, x, d, z, r=.34):
    """A round tub of steel for a tree."""
    lathe(p,x,d,[(z-.02,.92*r),(z+.26,r),(z+.28,r),(z+.28,.9*r),(z+.24,.88*r)],'Svartplåt',14)


KAJ = .03
for i in range(12):                                 # bollards and ladders along the edge
    x, d = V(VÄNSTER+1.2+2.05*i,KANT+.22)
    if i not in (4,8):
        pollare(p,x,d,KAJ+.03)
for s in np.arange(STRAND.nära(-19.,21.),STRAND.nära(-8.8,2.),2.6):
    x, d, _ = STRAND.vid(s,.24)
    pollare(p,x,d,Z(d)+.02)
for i,u in enumerate((-8.5,-6.1,-3.6,2.6,5.2,7.3,10.6,13.2)):          # lamps by the water, benches between them
    stolpe(ljus,*V(u,KANT+.62),KAJ,1.3,15.)
for u,a in ((-7.3,0.),(-4.8,0.),(3.9,0.),(6.3,0.),(9.9,0.),(12.,0.)):
    bänk(p,*V(u,KANT+.8),KAJ,VRID+pi)
for s in (.5,3.4,6.4,9.6,13.,16.6):
    x, d, _ = STRAND.vid(STRAND.nära(-8.85,3.)-s,.6)
    stolpe(ljus,x,d,Z(d),1.2,13. if s != 3.4 else 0.)
for u,v,h,r in ((-4.05,-3.3,2.1,.34),(4.35,-3.1,2.2,.34),(12.4,-3.1,1.9,.32),(-8.35,-2.9,1.8,.32),(14.5,-3.6,1.8,.3)):
    x, d = V(u,v)
    lindkar(p,x,d,KAJ,r)
    lövträd(x,d,KAJ+.24,h,1.1,(1,2,3,4),34,11,.8,.34)
for u,v in ((-2.05,-3.05),(.3,-3.05),(8.,-3.),(6.,-3.),(10.2,-3.)):     # tubs of flowers
    x, d = V(u,v)
    lathe(p,x,d,[(KAJ,.17),(KAJ+.18,.22),(KAJ+.18,.18)],'Betong',9)
    rabatt(x,d,KAJ+.2,.2)
for i,(u,v,k) in enumerate(((5.7,-4.,3),(6.7,-4.25,2),(7.7,-4.05,3),(8.7,-4.3,2),(9.6,-4.05,2),(-6.6,-4.2,2),(-5.6,-4.4,3))):     # cafés
    x, d = V(u,v)
    bord(p,x,d,KAJ,.4*i,k)
    parasoll(p,x,d,KAJ,('Duk röd','Duk blå','Duk gul')[i%3],.46,.8)
for i in range(7):                                  # a rack of bicycles
    x, d = V(11.1+.2*i,-2.75)
    cykel(p,x,d,KAJ,VRID+pi/2+.08*(i%3-1),('Lack röd','Lack blå','Lack grön','Lack gul')[i%4])
for x,d,a,m,t in ((*V(1.9,-4.6),VRID,'Lack turkos','c9503f'),(*V(-5.4,-5.05),VRID+pi,'Lack röd','3f6a8f'),(*V(12.6,-4.5),VRID,'Lack marin','e2ad55'),(-8.2,5.6,-1.6,'Lack gul','5e7f63')):
    cykel(p,x,d,KAJ,a,m,t)
q = Del(p,*V(11.4,-4.1),KAJ,VRID)                    # a kiosk with a striped awning
q.block(0,0,.42,1.05,.7,.84,'Lack grön')
yta(q,-.42,.42,.4,.74,-.362,'Fönster')
q.block(0,-.4,.37,.94,.14,.03,'Trä')
q.block(0,0,.88,1.2,.84,.06,'Lack vit')
for i in range(6):
    u = -.54+.18*i
    q.face([(u,-.4,.86),(u+.18,-.4,.86),(u+.18,-.72,.7),(u,-.72,.7)][::-1],'Duk röd' if i%2 else 'Duk vit')
    q.face([(u,-.4,.855),(u+.18,-.4,.855),(u+.18,-.72,.695),(u,-.72,.695)],'Duk vit')
lampor.append((q.plats(0.,-.8,.65),7.))
for u in (-2.75,1.):                                # flags on both sides of the way in
    x, d = V(u,-4.5)
    p.vertical(x,d,KAJ-.05,KAJ+3.1,.034,'Vit',.018,n=7)
    lathe(p,x,d,[(KAJ+3.09,.01),(KAJ+3.13,.04),(KAJ+3.17,.01)],'Guld',7)
    flaggor.append((x,d,KAJ+3.04,.85))
slump = Random(5)
for _ in range(400):                                # strollers, most of them near the water
    if len(folk) > 40:
        break
    u, v = slump.uniform(VÄNSTER+.6,HÖGER-.5), KANT+.75+3.*slump.random()**1.7
    x, d = V(u,v)
    if all(hypot(x-a,d-b) > .85 for a,b,*_ in folk) and not (5. < u < 10.3 and v < -3.6) and not (-7.2 < u < -5. and v < -3.8) and not (10.6 < u < 12.2 and v > -4.9):
        folk.append((x,d,KAJ,slump.choice((1,2,2,2,3))))
for s in np.arange(1.6,17.,1.45):
    x, d, _ = STRAND.vid(STRAND.nära(-8.85,3.)-s,slump.uniform(.8,1.7))
    folk.append((x,d,Z(d),slump.choice((1,2,2,3))))
p.draw('Hamnfronten',0,0,0)
strollers('På kajen',83,folk,KLÄDER,.4)

# --- The shore on the right -------------------------------------------------------------------------------------------
group('14  •  Östra stranden')
p, folk = city_parts(), []


def punkthus(p, x, d, vrid, w, l, n, ton, sockel_='Tegel ljust'):
    """A pale block of flats with balconies and a set-back top floor."""
    f_, z0 = .47, mark(x,d)
    q = Del(p,x,d,z0,vrid)
    q.block(0,0,.2,w+.03,l+.03,.62,sockel_)
    q.block(0,0,(n*f_)/2+.25,w,l,n*f_-.5,ton)
    for f,span,out,side in sidor(q,w,l):
        if side == 2:
            continue
        m = max(2,round(span/.62))
        balkong = {0:(0,m-1),1:(1,),3:(m-2,)}[side]
        for j in range(n):
            for i in range(m):
                u = ((i+.5)/m-.5)*(span-.16)
                if j and i in balkong:
                    yta(f,u-.23,u+.23,j*f_+.04,j*f_+.41,-out-.012,'Vit')
                    yta(f,u-.21,u-.01,j*f_+.05,j*f_+.39,-out-.02,dice.choice(RUTOR))
                    yta(f,u+.01,u+.21,j*f_+.05,j*f_+.39,-out-.02,dice.choice(RUTOR))
                    f.block(u,-out-.17,j*f_+.015,.6,.34,.04,'Betong')
                    f.block(u,-out-.32,j*f_+.115,.59,.02,.17,('cool','Lärk','Puts grå')[(j+side)%3 if n > 5 else 0])
                    for s in (-1,1):
                        f.block(u+s*.28,-out-.16,j*f_+.11,.018,.29,.155,'cool')
                    f.tube((u-.3,-out-.32,j*f_+.215),(u+.3,-out-.32,j*f_+.215),.012,'Stål',n=4)
                else:
                    ruta(f,u,-out,j*f_+.12,.3 if (i+side)%2 else .36,.27,'Svartplåt')
    z = n*f_
    q.block(0,0,z+.02,w+.1,l+.1,.07,'Betong')
    q.block(0,.12,z+.24,w-.7,l-.62,.42,'Lärk')
    for i in range(4):
        u = ((i+.5)/4-.5)*(w-.8)
        yta(q,u-.2,u+.2,z+.1,z+.4,.12-(l-.62)/2-.012,dice.choice(('Fönster','cool')))
    q.block(0,.08,z+.48,w-.5,l-.4,.06,'Tak')
    räcke(q,[(-w/2+.06,-l/2+.06,z+.05),(w/2-.06,-l/2+.06,z+.05)],.17,'Stål',1,.01,(.55,1.))
    q.block(.0,-l/2-.2,.32,.7,.4,.04,'Stål')
    yta(q,-.24,.24,.01,.3,-l/2-.03,'Fönster')
    return q


for x,d,w,l,n,t,ton in ((17.9,-1.9,3.,2.3,5,-.34,'Puts vit'),(22.,-4.2,2.8,2.3,6,-.46,'Puts sand'),(26.6,-7.,3.2,2.3,5,-.52,'Puts vit'),(18.6,2.6,2.6,2.3,7,-.26,'Puts grå'),(23.2,.6,3.,2.4,6,-.4,'Puts vit'),(21.6,5.4,3.2,2.2,5,-.3,'Puts sand')):
    q = punkthus(p,x,d,t,w,l,n,ton)
    if d < 0.:
        lampor.append((q.plats(0.,-l/2-.9,.7),11.))
STIG = STRAND.väg(STRAND.nära(16.6,-6.),STRAND.nära(27.6,-12.4),.5)
band(p,STIG,1.55,2.45,'Trä',lambda x,d: mark(x,d)+.06,.1)          # a boardwalk along the shore
for x,d,a in STIG:
    for o in (1.58,2.42):
        p.block(x-sin(a)*o,d+cos(a)*o,mark(x-sin(a)*o,d+cos(a)*o)+.07,.05,.05,.06,'Sten')
for x,d,a,m,t in ((21.9,-7.6,.4,'Lack röd','Duk vit'),(23.,-8.1,-.5,'Lack marin','Duk gul'),(24.4,-8.9,.2,'Lack turkos','Duk röd')):
    badare(p,x,d,mark(x,d)+.02,a,m,t)
for x,d in ((21.3,-6.7),(24.,-8.),(26.,-9.6)):
    parasoll(p,x,d,mark(x,d),dice.choice(('Duk röd','Duk gul','Duk blå')),.44,.74)
for x,d,a in ((19.8,-11.6,1.),(21.4,-11.,2.4),(17.4,-10.2,.3)):
    simmare(p,x,d,a,dice.choice(('Lack gul','Lack röd',None)))
for i in range(0,len(STIG),5):
    x, d, a = STIG[i]
    folk.append((x-sin(a)*2.,d+cos(a)*2.,mark(x-sin(a)*2.,d+cos(a)*2.)+.065,(1,2,2,3)[i%4]))
for i in range(2,len(STIG),7):
    x, d, a = STIG[i]
    x, d = x-sin(a)*2.75, d+cos(a)*2.75
    stolpe(ljus,x,d,mark(x,d),1.15,12.)
p.draw('Östra stranden',0,0,0)
ljus.draw('Lyktor',0,0,0)
strollers('Vid stranden',19,folk,KLÄDER,.4)
for x,d,h,n in ((16.2,-4.6,2.3,1),(20.1,-2.7,2.5,2),(24.6,-5.2,2.4,1),(20.4,.4,2.6,1),(25.6,-3.6,2.5,1),(16.2,1.2,2.4,2),(16.1,4.6,2.5,1),(24.9,-9.2,2.2,1)):
    björk(x,d,mark(x,d),h,n,26,7)
for x,d,h in ((19.6,.6,3.1),(25.3,-1.2,3.2),(16.9,6.4,3.3),(20.4,8.,3.2),(24.6,5.4,3.3)):
    tall(x,d,mark(x,d),h,9,40)
for x,d,r in ((16.4,-3.3,.3),(19.5,-4.1,.34),(20.3,-5.,.28),(24.2,-6.6,.3),(23.9,-3.1,.36),(18.2,-4.1,.26),(27.,-9.,.3),(16.,-1.4,.34),(17.4,-5.4,.26),(26.2,-5.2,.3)):
    buske(x,d,mark(x,d)-.03,r)
for s in np.arange(STRAND.nära(15.4,-6.2)+.6,STRAND.nära(28.,-12.8),.3):          # reeds, with a gap at the beach
    x, d, _ = STRAND.vid(s,grön.uniform(-.7,-.05))
    if not 18.3 < x < 25.2 or sin(1.9*s) > .75:
        vass(x,d,SJÖ,.62,11)

# Birch and pine between the power plant and the town.
skog = Random(8)
plats = []
for _ in range(900):
    x = skog.uniform(-7.4,27.)
    d = BAK(x)+skog.uniform(-4.6,.9)
    q = verk.vrid
    u, v = (x-VERK[0])*cos(q)+(d-VERK[1])*sin(q), (d-VERK[1])*cos(q)-(x-VERK[0])*sin(q)
    if (v < 4.9 and u < 15.3) or (3.6 < u < 10.2 and v < 7.) or (x > 15. and d < 7.6) or not syns(x,d,.5) or any(hypot(x-a,d-b) < .95 for a,b in plats) or len(plats) > 62:
        continue
    plats.append((x,d))
    if skog.random() < .46:
        tall(x,d,-.03,skog.uniform(2.3,3.2),8,30)
    elif skog.random() < .6:
        björk(x,d,-.03,skog.uniform(1.9,2.7),1,14,6)
    else:
        lövträd(x,d,-.03,skog.uniform(1.7,2.4),1.1,skog.choice((LIND,EK)),16,6,.95,.28)
planterat('Stranden')
blom.flush('Quayside planting • Krukor')

# --- The city ---------------------------------------------------------------------------------------------------------
group('16  •  Staden')


def domkyrkan(h=4.6):
    """The cathedral: a long brick church and a square tower whose copper spire narrows in three stages."""
    b = city_parts()
    b.block(0,0,.62,1.7,3.7,1.24,'Domtegel')
    sadel(b,1.7,3.7,1.24,.95,'Svartplåt','Domtegel',.05)
    lathe(b,0,1.85,[(0,.72),(1.16,.72)],'Domtegel',10)
    lathe(b,0,1.85,[(1.16,.78),(1.9,.04)],'Svartplåt',10)
    for f,span,out,side in sidor(b,1.7,3.7):
        for i in range(6 if side%2 else 0):
            u = ((i+.5)/6-.5)*3.6
            yta(f,u-.11,u+.11,.3,1.,-out-.012,'cool')
            f.block(u+.3,-out-.06,.5,.12,.14,1.,'Domtegel')
    t = Del(b,0.,-2.1)
    w, z = .82, .46*h
    t.block(0,0,z/2,w,w,z,'Domtegel')
    for f,span,out,side in sidor(t,w,w):
        for s in (-1,1):
            f.block(s*(w/2-.07),-out-.02,z/2,.15,.08,z,'Domtegel')
        for o in (.36,.62):
            f.block(0,-out-.035,o*z,w+.1,.08,.05,'Sten')
        for s in (-.14,.14):
            yta(f,s-.08,s+.08,.68*z,.86*z,-out-.012,'Mörk')
            yta(f,s-.05,s+.05,.42*z,.56*z,-out-.012,'cool')
        yta(f,-.13,.13,.0,.17*z,-out-.012,'Mörk')
        f.face([(.13*cos(tau*i/12),-out-.05,.935*z+.13*sin(tau*i/12)) for i in range(12)],'Marmor')
    t.block(0,0,z+.03,w+.16,w+.16,.09,'Sten')
    r = lambda k,q: (z+(h-z)*k,q*w)
    lathe(t,0,0,[r(.02,.76),r(.07,.7),r(.15,.5),r(.2,.44)],'Koppar',8,pi/8)      # the bell of the roof
    lathe(t,0,0,[r(.2,.36),r(.31,.35)],'Koppar',8,pi/8)
    for i in range(8):
        a = pi/4*i
        q = Del(t,0,0,0,a)
        yta(q,-.06,.06,z+(h-z)*.215,z+(h-z)*.295,-.35*w*cos(pi/8)-.012,'Mörk')
    lathe(t,0,0,[r(.31,.44),r(.35,.38),r(.42,.23),r(.62,.15),r(.95,.02)],'Koppar',8,pi/8)
    lathe(t,0,0,[r(.945,.01),r(.96,.05),r(.975,.01)],'Guld',8)
    t.vertical(0,0,r(.97,0)[0],h,.012,'Guld',n=4)
    for s in (-1,1):
        for e in (-1,1):                            # small spires at the corners
            lathe(t,s*.37*w,e*.37*w,[(z+.05,.09),(z+.2,.08),(z+.5,.005)],'Koppar',6)
    return b


def slottet():
    """The castle: a squat pale block with a hipped roof, one corner higher than the rest."""
    b = city_parts()
    b.block(0,0,.15,3.5,2.7,.5,'Sten')
    b.block(0,0,.82,3.4,2.6,1.64,'Puts vit')
    b.block(0,0,1.65,3.48,2.68,.07,'Vit')
    valm(b,3.4,2.6,1.68,.72,'Panna mörk',.1)
    b.block(1.2,-.75,1.05,1.12,1.22,2.1,'Puts vit')
    b.block(1.2,-.75,2.1,1.22,1.32,.07,'Vit')
    valm(b,1.12,1.22,2.13,.5,'Panna mörk',.08,1.2,-.75)
    for f,span,out,side in sidor(b,3.4,2.6):
        n = 7 if side%2 == 0 else 5
        for i in range(n):
            u = ((i+.5)/n-.5)*(span-.2)
            for z,h in ((.42,.24),(.88,.3),(1.34,.18)):
                if not (side == 0 and u > .62) and not (side == 1 and u < -.1):
                    yta(f,u-.07,u+.07,z,z+h,-out-.012,'Fönster' if (i*3+round(9*z))%4 == 0 else 'Mörk')
    t = Del(b,1.2,-.75)
    for f,span,out,side in sidor(t,1.12,1.22):
        if side < 2:
            for u in (-.28,.02,.32):
                for z,h in ((.42,.24),(.88,.3),(1.34,.24),(1.78,.2)):
                    yta(f,u-.07,u+.07,z,z+h,-out-.012,'Fönster' if (round(20*u)+round(9*z))%4 == 0 else 'Mörk')
    for u,v in ((-1.,.3),(.1,.5),(-.2,-.5)):
        b.block(u,v,2.18,.18,.18,.5,'Tegel')
    return b


def stadshuset(h=5.):
    """The city hall: a slender square tower with an open bell stage above a long low house."""
    b = city_parts()
    b.block(1.3,.3,.6,2.6,1.1,1.2,'Marmor')
    b.block(1.3,.3,1.23,2.7,1.2,.06,'Koppar')
    for i in range(9):
        for z in (.2,.55,.88):
            yta(b,.14+.27*i,.3+.27*i,z,z+.2,-.262,'Fönster' if (i+round(9*z))%4 == 0 else 'cool')
    w = .56
    b.block(0,0,.4*h,w,w,.8*h,'Marmor')
    for f,span,out,side in sidor(b,w,w):
        for i in range(9):
            yta(f,-.05,.05,.06*h+.08*h*i,.06*h+.08*h*i+.2,-out-.012,'Mörk' if i%3 else 'Fönster')
    for s in (-1,1):
        for e in (-1,1):
            b.block(s*(w/2-.05),e*(w/2-.05),.875*h,.1,.1,.15*h,'Marmor')
    b.block(0,0,.87*h,.2,.2,.13*h,'Koppar')
    b.block(0,0,.955*h,w+.08,w+.08,.05,'Marmor')
    lathe(b,0,0,[(.96*h,.4),(.985*h,.22),(1.02*h,.03)],'Koppar',4,pi/4)
    b.vertical(0,0,1.02*h,1.09*h,.014,'Guld',n=4)
    return b


for namn,b,u,d,turn,kw in (
        ('Domkyrkan',domkyrkan(),-6.7,46.,VÄST,dict(haze=.12,flood=.45)),
        ('Slottet',slottet(),-16.4,32.,.25,dict(haze=.08,flood=.35)),
        ('Stadshuset',stadshuset(),-11.6,43.,.2,dict(haze=.12,flood=.3)),
        ('Glastornet',bd.skyscraper(3.5,.86,.86,style='glass',tone='a7685a',pitch=.15,storey=.16,podium=False),-4.9,54.,.4,dict(haze=.15))):
    stad.put(b,u_(u,d),d,turn,name=namn,**kw)


stad.fill(lambda x,d: stad.rng.choice(('old','quarter','quarter') if x < -3. and d < 52. else ('villas','copse','quarter','estate') if d < 50. else ('villas','copse','copse','estate','villas','industry')),
          where=lambda x,d: bool(stadsmark(x,d)),fit=True,apron=.5,walls=('f1ebde','e6cf9f','d7a084','ece2cc','dcd8cf'),roofs=('9c5038','5a5f68','7d4437','4d5563'),trees=('3f5f33','557a3c','6d8c48','35543a'),floors=(2,3,3,4),
          roof=('gable','hip','gable','flat'),lit=.32,lamps=0,rise=.5,slabs=(4,5,7,9))
stad.stats()

# --- The horizon: three wooded ridges behind each other, each paler, and open lake on the left -------------------------
LÄGE = lambda u: 0. if u < -17. else 2.6
skogen = bd.hills('Skogsbrynet',[(-40,.0),(-21.5,.12),(-18.6,.55),(-15,.9),(-9,1.),(-4,.9),(2,1.05),(7,1.1),(12,.95),(17,1.1),(24,1.),(40,.9)],d=106.,foot=.4185,haze=.22,detail=.7,seed=31,canopy=.1,skirt=LÄGE,woods=('35503c','4d6b45'),lights=(26,-12.,22.))
åsen = bd.hills('Badelundaåsen',[(-40,1.),(-24,1.05),(-20,1.2),(-16,1.6),(-11,1.7),(-6,1.6),(0,1.7),(5,1.6),(10,1.75),(16,1.62),(24,1.72),(40,1.6)],d=135.,foot=.4185,haze=.48,detail=.6,seed=9,canopy=.06,skirt=LÄGE)
bd.hills('Bergslagen',[(-40,2.05),(-26,2.1),(-19,2.2),(-12,2.28),(-5,2.3),(2,2.2),(8,2.35),(14,2.25),(20,2.38),(28,2.2),(40,2.1)],d=170.,foot=.4185,haze=.82,detail=.5,seed=5,canopy=.03,skirt=LÄGE)
for i,(u,h,v) in enumerate(((8.15,3.6,.35),(9.05,3.2,1.1),(11.2,3.5,.8),(13.1,3.3,1.6),(15.4,3.6,.2))):
    x, d, z = åsen.crest(u)
    bd.put(bd.turbine(h,angle=v),'Vindkraftverk %d'%i,x,d,z-.12,.25,haze=.3,paint=True)
x, d, z = skogen.crest(17.6)
bd.put(bd.tower(2.3,.42,wall='white',head='tent',cap='copper',top=1.9,share=.78,sides=12,storeys=3,clock=False),'Vattentornet',x,d,z-.12,0.,haze=.2,flood=.2,paint=True)

# --- Flags and lamps --------------------------------------------------------------------------------------------------
group('20  •  Ljus')


def flagga(x, d, z, w, vrid=.14):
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


vatten()

"""Sosnowiec. The Three Emperors' Corner, where the Black Przemsza and the White Przemsza become one river.

Until the First World War Prussia lay on the left bank, Austria on the right one and Russia on the tongue between the two. The camera
stands south of the meeting point and looks north, at 355 degrees: the Black Przemsza comes from the north and lies on the left, the
White Przemsza comes round from the east and lies on the right. The joined river flows towards the viewer, under the old railway
bridge between Mysłowice and Jaworzno. The town lies six kilometres further on and is pulled up close. The order from left to right
is that of the compass: cathedral and Orthodox church (341 degrees), Dorotka hill (349), Będzin castle (350), Sielec castle (352),
Schön palace (353), then the mine and the steelworks of Dąbrowa in the north-east (35). Only the station (339) has slipped to the right
of the cathedral, because the river runs close by on its left. Churches have their towers in the west, on the left, and their choirs in
the east. The shapes of the monuments are from short descriptions, without photographs. A small obelisk of stone stands on the point.
The boundary posts beside it stand for the three states. The form of the obelisk, the outline of the bridge, the steps down to the
water, the allotments and the spoil heap beside the town are assumptions.
"""
from math import atan2, ceil, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import aim_camera

pitch, distance, target = 12.5, 190., 1.
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from civic import lathe, polygon, rings, saloon, strollers
from hillside import TreeSpan, color, foliage, key, moments, sunrise, sunset

los, lens = Random(1846), bd.Lens()
WODA, SZYNA, MGŁA = -1.05, 1.05, (10.,0.,112.,.42)          # water below the meadows, top of the rails, haze by depth
CYPEL, MOST, OŚ = (0.,-4.7), (0.,-27.), radians(-9.)       # the point, the middle of the bridge and its course

for name,tone,shade in (
        ('Kamień','bdb3a0','8d8372'), ('Kamień jasny','ddd3bd','b3a88f'), ('Dolomit','cdc3ac','a2967e'), ('Granit','9c9890','6f6b65'),
        ('Tynk krem','eadcbc','cbb88f'), ('Tynk żółty','e6c37c','c49c56'), ('Tynk biały','f2ecdd','d5ccb8'), ('Wanilia','f3e2b4','d3bd88'),
        ('Beton','bdb8ae','928d84'), ('Szuter','d9c49a','b59d72'), ('Żwir','c9b793','a08e6c'), ('Asfalt','77757a','5e5d61'), ('Tłuczeń','8d837a','5f5751'),
        ('Papa','5f5b5e','454246'), ('Drewno','99744f','6c4e34'), ('Drewno stare','7d6a58','55473a'), ('Podkład','5b4a3f','3c302a'),
        ('Węgiel','2a2a2f','141418'), ('Rdza','6e4337','472a24'), ('Rdza jasna','845143','5c372d'), ('Kopalnia','a8452f','74301f'),
        ('Wagon brąz','7a4a38','55342a'), ('Wagon szary','6f7674','4e5453'), ('Wagon zieleń','566b58','3d4d40')):
    surface(name,tone,.82,texture=(shade,(2.3,2.5,2.9),.012))
for name,tone,shade in (('Cegła','b0553c','7c3727'), ('Cegła ciemna','8d4432','5f2c22'), ('Cegła jasna','c4714e','924d34')):
    city_bond(surface(name,tone,.82,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade in (('Dachówka','a9523a','743327'), ('Dachówka ciemna','7e4437','552c25'), ('Dachówka stara','966050','69403a')):
    city_pantiles(name,tone,shade,rib=.14,course=.1)
for name,tone,rough,metal in (
        ('Żelazo','2e3337',.5,.35), ('Stal','8b9297',.4,.45), ('Guma','25262a',.8,0.), ('Blacha','8f9a9f',.5,.25), ('Mosiądz','c99a48',.35,.6),
        ('Złoto','f0bf58',.3,.7), ('Czerń','1f1f23',.55,0.), ('Biel','f6f2e6',.55,0.), ('Żółcień','f4bb23',.5,0.), ('Oranż','ee7420',.5,0.),
        ('Szyba','3b4a58',.2,.4), ('Mrok','35302f',.9,0.), ('Lakier','2c5f93',.4,.05), ('Krem','efe0b4',.5,0.), ('Czerwień','c93a2c',.5,0.)):
    surface(name,tone,rough,metal)
surface('Patyna','5fae95',.5,.2,('3f8573',(3.1,3.3,1.4),.012))


def żar(name, tone, off=None, **moc):
    """A surface that shines by itself, with a strength for each time of day. off is its colour without the light."""
    mat = surface(name,tone,.6 if off is None else .3,0,None,1.)
    bs = mat.node_tree.nodes['Principled BSDF']
    if off:
        bs.inputs['Base Color'].default_value = color(off)
    for f,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',moc[m],f)


żar('Okno ciepłe','ffb45e','5c4a40',day=.03,evening=.75,dusk=1.1,night=1.15,dawn=.55)
żar('Lampa','ffe0a0','f4efe2',day=0.,evening=1.6,dusk=3.6,night=5.,dawn=1.4)
żar('Reflektor','fff0cf','fbf7ea',day=.4,evening=2.4,dusk=4.,night=6.,dawn=2.)
żar('Ognisko','ff8a33',day=1.2,evening=2.6,dusk=4.,night=5.,dawn=1.6)
szyby = ('Szyba','Szyba','Okno ciepłe','Szyba','cool','Okno ciepłe','smoke','Szyba')
światła = []


class Układ(city_parts):
    """Local axes inside a shared mesh: u to the right, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.kurs = turn+(into.kurs if isinstance(into,Układ) else 0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def punkt(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.punkt(*p) if isinstance(self.into,Układ) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Ściana:
    """One side of a block of w x l metres: u along it, y out of it. Side 0 looks at the viewer, 1 to the right, 2 back, 3 left."""
    def __init__(self, q, bok, w, l, o=(0.,0.)):
        self.q, self.o, self.len = q, o, l if bok%2 else w
        self.a, self.b = ((1,0),(0,1),(-1,0),(0,-1))[bok]
        self.far = (w if bok%2 else l)/2

    def at(self, u, y, z):
        y += self.far
        return self.o[0]+self.a*u+self.b*y, self.o[1]+self.b*u-self.a*y, z

    def block(self, u, y, z, w, t, h, m):
        """A block whose back lies in the wall and whose face stands y+t in front of it."""
        self.q.block(*self.at(u,y+t/2,z),*((t,w) if self.b else (w,t)),h,m)

    def tafla(self, obrys, y, m):
        self.q.face([self.at(u,y,z) for u,z in obrys],m)

    def płyta(self, obrys, y, t, m):
        """An outline with an edge, without a back."""
        n = len(obrys)
        self.q.add([self.at(u,h,z) for h in (y+t,y) for u,z in obrys],[tuple(range(n))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)


def łuk(u, z, w, h, n=5):
    """The outline of a round-headed opening whose sill is at z."""
    r = w/2
    return [(u-r,z),(u+r,z)]+[(u+r*cos(i*pi/n),z+h-r+r*sin(i*pi/n)) for i in range(n+1)]


def okno(f, u, z, w, h, rama='Tynk biały', szyba=None, *, krój='prosty', y=0., podział=True, rant=.035, t=.03):
    """A window: a moulded surround, the pane and its glazing bar. z is the sill."""
    szyba = szyba or los.choice(szyby)
    if krój == 'prosty':
        f.block(u,y,z+h/2,w+2*rant,t,h+2*rant,rama)
        f.tafla([(u-w/2,z),(u+w/2,z),(u+w/2,z+h),(u-w/2,z+h)],y+t+.008,szyba)
    else:
        f.płyta(łuk(u,z-rant,w+2*rant,h+2*rant),y,t,rama)
        f.tafla(łuk(u,z,w,h),y+t+.008,szyba)
    if podział:
        f.block(u+.012*w,y+t,z+h/2,.09*w,.018,h,rama)


def siodło(q, w, l, h, rise, dach, mur=None, o=.09, t=.05, u=0., v=0.):
    """A gable roof of some thickness with its ridge along u, and the two gables below it."""
    s = rise/(l/2)
    a, b = w/2+o, l/2+o
    prof = [(-b,h-o*s),(0.,h+rise),(b,h-o*s),(b,h-o*s+t),(0.,h+rise+t*1.25),(-b,h-o*s+t)]
    vs = [(u+e*a,v+y,z) for e in (-1,1) for y,z in prof]
    q.add(vs,[(5,4,10,11),(4,3,9,10),(0,5,11,6),(3,2,8,9),(1,0,6,7),(2,1,7,8)],dach)
    for k in (0,6):
        for quad in ((0,1,4,5),(1,2,3,4)):
            q.add([vs[k+i] for i in (quad if k else quad[::-1])],[(0,1,2,3)],dach)
    if mur:
        q.face([(u+w/2,v-l/2,h),(u+w/2,v+l/2,h),(u+w/2,v,h+rise)],mur)
        q.face([(u-w/2,v+l/2,h),(u-w/2,v-l/2,h),(u-w/2,v,h+rise)],mur)


def namiot(q, u, v, w, l, z, rise, dach, o=.07, wierzch=0.):
    """A hipped or tented roof."""
    a, b = w/2+o, l/2+o
    r = max(.02,a-b*.92) if w >= l else .02
    e = max(.02,b-a*.92) if l > w else .02
    r, e = max(r,wierzch), max(e,wierzch)
    rings(q,[[(u-A,v-B,h),(u+A,v-B,h),(u+A,v+B,h),(u-A,v+B,h)] for A,B,h in ((a,b,z-.02),(a,b,z+.03),(r,e,z+rise))],dach)


def cebula(q, u, v, z, r, h, m='Patyna', n=14):
    """An onion dome with its gilded cross. h is the height without the cross."""
    lathe(q,u,v,[(z,.66*r),(z+.06*h,.78*r),(z+.17*h,.97*r),(z+.28*h,r),(z+.41*h,.87*r),(z+.54*h,.6*r),(z+.68*h,.32*r),(z+.83*h,.14*r),(z+h,.05*r)],m,n)
    g = max(.018,.05*r)
    lathe(q,u,v,[(z+.97*h,.02),(z+1.02*h,.17*r),(z+1.07*h,.02)],'Złoto',6)
    q.vertical(u,v,z+h,z+h+1.05*r,g,'Złoto',n=4)
    q.tube((u-.33*r,v,z+h+.72*r),(u+.33*r,v,z+h+.72*r),g,'Złoto',n=4)


def pręt(q, a, b, w, h, m, plane=(0,1,0)):
    """A steel member from a to b. w is measured along the normal of its plane, h across it."""
    a, b = Vector(a), Vector(b)
    t = (b-a).normalized()
    e = t.cross(Vector(plane)).normalized()
    f = e.cross(t)
    ring = [f*(i*w/2)+e*(j*h/2) for i,j in ((1,-1),(1,1),(-1,1),(-1,-1))]
    q.add([tuple(p+r) for p in (a,b) for r in ring],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]+[(3,2,1,0),(4,5,6,7)],m)


def gładko(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


# --- The rivers and their valleys -----------------------------------------------------------------------------------------

group('09  •  Czarna i Biała Przemsza')
miasto = bd.City('Sosnowiec',1902,near=-4.,far=112.,top=.422,turn=.42,shrink=.4,cell=(8.8,7.2),storey=.5,pitch=.38,street=.5,paint=66.,start=13.)
miasto.haze = MGŁA
miasto.hill(-27.,34.,9.,1.7,18.)                             # the old town of Mysłowice
głębie = np.arange(-95.,135.,.5)
_poziomy = np.array([miasto.base(float(v)) for v in głębie])


def poziom(d):
    """The height of the meadows, which fall away behind the point."""
    return np.interp(d,głębie,_poziomy)


def skala(d):
    """How much smaller things are drawn at this depth."""
    return np.exp(-miasto.rate*np.clip((np.asarray(d,float)-miasto.near)/miasto.length,0.,1.))


class Rzeka:
    """A river as a smooth line of (x, d) points with half its width by depth."""
    def __init__(self, punkty, pół):
        way = np.array(bd._walk(punkty,.6))
        self.p, self.t, self.pół = way[:,:2], way[:,2:], pół

    def od(self, x, d):
        """Metres to the edge of the water, positive on land."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        out = []
        for part in np.array_split(q,max(1,len(q)//3000)):
            r = part[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            s = r-t[:,:,None]*b
            out.append((np.hypot(s[:,:,0],s[:,:,1])-self.pół(a[:,1]+t*b[:,1])).min(1))
        return np.concatenate(out).reshape(np.shape(x))

    def x(self, d):
        k = np.argsort(self.p[:,1])
        return np.interp(d,self.p[k,1],self.p[k,0])


przemsza = Rzeka([(5.4,-92.),(4.6,-76.),(3.2,-60.),(1.7,-46.),(.5,-34.),(0.,-24.),(0.,-14.)],lambda d: np.interp(d,(-70.,-24.,-14.),(4.3,3.9,3.7)))
czarna = Rzeka([(0.,-14.),(-2.65,-7.5),(-5.6,0.),(-8.4,8.),(-10.3,17.),(-10.7,27.),(-9.8,37.),(-8.6,48.),(-8.4,60.),(-9.4,80.)],lambda d: 2.4*skala(d))
biała = Rzeka([(0.,-14.),(2.7,-7.5),(5.9,0.),(9.8,7.),(15.2,12.8),(22.,17.),(31.,20.),(42.,22.),(60.,23.5)],lambda d: 2.2*skala(d))
rzeki = przemsza, czarna, biała
_xs, _ds = np.arange(-62.,62.1,.5), np.arange(-94.,122.1,.5)
_siatka = np.minimum.reduce([r.od(*np.meshgrid(_xs,_ds,indexing='ij')) for r in rzeki])


def brzeg(x, d):
    """Metres to the water, positive on land. The point has a round stone head."""
    if np.ndim(x) == 0:
        i, j = min(247,max(0,int((x+62.)*2))), min(431,max(0,int((d+94.)*2)))
        a, b = min(1.,max(0.,(x+62.)*2-i)), min(1.,max(0.,(d+94.)*2-j))
        e = ((_siatka[i,j]*(1-a)+_siatka[i+1,j]*a)*(1-b)+(_siatka[i,j+1]*(1-a)+_siatka[i+1,j+1]*a)*b)
        return max(float(e),2.15-hypot(x-CYPEL[0],d-CYPEL[1]))
    return np.maximum(np.minimum.reduce([r.od(x,d) for r in rzeki]),2.15-np.hypot(x-CYPEL[0],d-CYPEL[1]))


def strona(x, d):
    """'L' for the Prussian bank, 'P' for the Austrian one, 'C' for the land between the rivers."""
    if d < -8.:
        return 'L' if x < przemsza.x(d) else 'P'
    if x < czarna.x(d):
        return 'L'
    k = np.argsort(biała.p[:,0])
    return 'C' if d > np.interp(x,biała.p[k,0],biała.p[k,1]) else 'P'


_nurt = np.argsort(biała.p[:,0])


def nisko(x, d):
    """1 where the banks stay flat, so that both valleys can be seen: along the White Przemsza and, less so, left of the point."""
    prawa = np.where((x > przemsza.x(np.minimum(d,-14.)))&(d < np.interp(x,biała.p[_nurt,0],biała.p[_nurt,1])),gładko((d+17.)/7.),0.)
    lewa = np.where(x < czarna.x(np.maximum(d,-14.)),.85*np.exp(-((d+1.)/9.)**2),0.)
    return np.maximum(prawa,lewa)


def teren(x, d):
    """The height of the ground, also under water."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    k, b = skala(d), brzeg(x,d)
    b = b/k
    z = np.interp(b,(-2.4,-1.,0.,.35,.95,1.8,3.),(-2.2,-1.65,WODA,-.76,-.32,-.08,0.))
    t = nisko(x,d)
    z = z*(1-t)+t*np.interp(b,(-2.4,-1.,0.,.35,1.2,3.,6.5,10.),(-2.2,-1.65,WODA,-.82,-.74,-.62,-.3,0.))
    z = z+np.clip(b-1.2,0.,1.)*(.05*np.sin(.71*x+.43*d)+.03*np.sin(1.7*x-1.1*d))
    r = np.hypot(x-CYPEL[0],d-CYPEL[1])
    z = np.where(r < 1.75,np.minimum(z,-.24),z)
    z = np.where((r < 3.8)&(d < CYPEL[1]-.4),np.minimum(z,WODA-.35),z)      # under the steps
    wzgórze = sum(h*np.exp(-((x-a)/r)**2-((d-c)/q)**2) for a,c,r,q,h in miasto.bumps)
    z = poziom(d)+k*z+wzgórze*gładko((b-.6)/3.)
    return float(z) if z.ndim == 0 else z


def lustro(d):
    """The height of the water."""
    return poziom(d)+skala(d)*WODA


def siatka(name, X, D, wysokość, zostaw, m):
    """A height field on a grid, without the cells that zostaw leaves out. Returns the object and its points."""
    Z = wysokość(X,D)
    ok = zostaw(X,D,Z)
    cell = ok[:-1,:-1]|ok[1:,:-1]|ok[1:,1:]|ok[:-1,1:]
    i, j = np.nonzero(cell)
    n = X.shape[1]
    rogi = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(rogi,return_inverse=True)
    x, d, z = X.ravel()[used], D.ravel()[used], Z.ravel()[used]
    ob = mesh(name,[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],back.reshape(-1,4).tolist(),m,True)
    return ob, x, d, z


def cecha(ob, **wartości):
    for label,w in wartości.items():
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',np.asarray(w,np.float32))


def łąka(name, haze=MGŁA):
    """Meadow and river sand in one material. The attributes say how much sand lies on a point, how wet it is and how lush the grass."""
    g = bd._Graph(surface(name,'86a24e',.9))
    piasek, mokro, sucho = (g.node('Attribute',attribute_name=k).outputs['Fac'] for k in ('Piasek','Mokro','Sucho'))
    część = lambda szum, a, b, lo=0., hi=1.: g.node('MapRange',szum,a,b,lo,hi).outputs[0]
    trawa = g.blend(część(g.noise(1.1,4.),.34,.68),color('557b39'),color('88a750'))
    trawa = g.blend(g.math('MULTIPLY',część(g.noise(.46,3.),.44,.62,0.,.85),sucho),trawa,color('bdb062'))
    trawa = g.blend(część(g.noise(.31,4.),.52,.7,0.,.5),trawa,color('4a7038'))
    trawa = g.blend(część(g.noise(8.,3.),.5,.75,0.,.34),trawa,color('43642f'))
    ziemia = g.blend(część(g.noise(2.6,4.),.35,.68),color('9c8661'),color('c9b283'))
    ziemia = g.blend(mokro,ziemia,color('75654b'))
    rand = część(g.math('MULTIPLY_ADD',g.noise(3.2,5.),.7,g.math('SUBTRACT',piasek,.35)),.42,.58)
    g.set(g.bs.inputs['Base Color'],g.blend(rand,trawa,ziemia))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .22,.022
    g.nt.links.new(g.noise(11.,3.),bump.inputs['Height'])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    bd._fade(material(name),haze,.1)
    return name


łąka('Łąka')


def w_mieście(x, d):
    """Where the streets of the kit begin."""
    b, k = brzeg(x,d), float(skala(d))
    if x < czarna.x(d):
        return b > 2.6*k and d > 14. and x*lens.scale(d) < -9.6
    return b > 2.4*k and d > 36.5+.16*max(0.,x-9.)


def pod_miastem(X, D):
    return np.vectorize(w_mieście)(X,D)


xs = np.concatenate([np.arange(-48.,-14.,.8),np.arange(-14.,14.,.42),np.arange(14.,48.1,.8)])
ds = np.concatenate([np.arange(-84.,-32.,.62),np.arange(-32.,16.,.42),np.arange(16.,64.1,.7)])
ob, x, d, z = siatka('Bank',*np.meshgrid(xs,ds,indexing='ij'),lambda x,d: teren(x,d)-np.where(pod_miastem(x,d),.14,0.),
                     lambda x,d,z: (z > lustro(d)-.5*skala(d))&((d < 40.)|(brzeg(x,d) < 4.)|(x > 8.)&(d < 56.)),'Łąka')
b = brzeg(x,d)/skala(d)
plaża = np.clip(np.sin(.55*x+.41*d)*np.sin(.27*x-.33*d+1.),0.,1.)
cecha(ob,Piasek=1-gładko((b-.02-.5*plaża)/.26),Mokro=1-gładko((z-lustro(d)-.03)/.12),Sucho=gładko((b-2.)/4.)*np.where(d < -9.,1.,.35))


def fala(x, d):
    h = np.sin(.7*x+.9*d)+.6*np.sin(.35*x-1.1*d)
    return .010*np.cos(1.3*x-1.1*d+h)+.006*np.sin(2.9*x+2.3*d+.8*h)+.004*np.sin(2.3*x-6.2*d)


tropy = []                                # kayaks under way: bow, course, length and strength of the wake


def piana(x, d):
    """The light lines that spread from a bow."""
    f = np.zeros(x.shape)
    for X,D,a,L,moc in tropy:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        f = np.maximum(f,moc*np.exp(-((t-.06-.2*np.maximum(e,0.))/.07)**2)*np.exp(-np.maximum(e,0.)/(1.5*L))*(e > 0))
    return f


def woda():
    X, D = np.meshgrid(np.arange(-15.,50.1,.3),np.arange(-86.,63.,.3),indexing='ij')
    ob, x, d, z = siatka('Przemsza',X,D,lambda x,d: lustro(d)+fala(x,d)*skala(d),lambda x,d,z: brzeg(x,d) < .55,'Fjord')
    b, środek = brzeg(x,d), przemsza.x(d)
    # Two waters side by side: dark from the left, pale from the right. They mix on their way downstream.
    szew = 1.1+.075*np.maximum(0.,-14.-d)
    biel = np.where(d > -12.,gładko((x+.5)/1.),.5+(gładko((x-środek+.35*np.sin(.5*d)+szew)/(2*szew))-.5)*np.exp(np.minimum(0.,d+14.)/52.))
    u = x*np.vectorize(lens.scale)(d)
    blask = lambda gdzie: np.exp(-((u-gdzie)/(.75+.02*np.maximum(0.,-d)))**2)*np.clip((d+80.)/40.,0.,1.)
    cecha(ob,Płytko=np.clip(.62*np.exp(b/.5),0.,.75),Biel=biel,Piana=piana(x,d),Wieczór=blask(sunset),Rano=blask(sunrise))


g = bd._Graph(material('Fjord'))
g.nt.nodes['Bump'].inputs['Distance'].default_value = .022
g.bs.inputs['Roughness'].default_value = .08
ramp = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('17292f'), color('365860')
ślad = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
ziarno = lambda scale, lo, hi: g.node('MapRange',g.noise(1.,2.6,scale),lo,hi).outputs[0]
barwa = g.blend(ślad('Biel'),g.bs.inputs['Base Color'].links[0].from_socket,g.blend(ziarno((.9,2.2,1.),.3,.7),color('8fb0a0'),color('c3d6bf')))
g.set(g.bs.inputs['Base Color'],g.blend(ślad('Płytko'),barwa,color('a99b72')))
droga = g.math('ADD',g.math('MULTIPLY',ślad('Wieczór'),g.daily(dict(day=0.,evening=.75,dusk=.08,night=0.,dawn=0.))),
               g.math('MULTIPLY',ślad('Rano'),g.daily(dict(day=0.,evening=0.,dusk=0.,night=0.,dawn=.5))))
g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',droga,ziarno((1.4,4.,1.),.5,.7)))
g.bs.inputs['Emission Color'].default_value = color('ffc98a')
g.nt.links.new(g.node('MixShader',g.math('MULTIPLY',ślad('Piana'),ziarno((4.2,4.2,1.),.24,.62)),g.bs.outputs[0],
               g.node('BsdfDiffuse',color('eef6f5')).outputs[0]).outputs[0],g.nt.nodes['Material Output'].inputs['Surface'])
bd._fade(material('Fjord'),MGŁA,.15)


# --- The railway bridge ---------------------------------------------------------------------------------------------------

group('10  •  Most kolejowy')
def na_moście(u, v=0.):
    return MOST[0]+u*cos(OŚ)-v*sin(OŚ), MOST[1]+u*sin(OŚ)+v*cos(OŚ)


PRZĘSŁO, BOCZNE, DŹWIGAR = 6.4, 11.2, .76                  # half the main span, end of the side spans, half the distance of the trusses
tor = np.array(bd._walk([(-47.,24.),(-41.,9.),(-35.,-2.),(-29.5,-10.),(-24.,-16.2),(-18.8,-20.6),na_moście(-14.8),na_moście(-12.6),
                         na_moście(12.6),na_moście(14.8),(24.,-29.9),(36.,-31.8),(56.,-33.)],.3))
_s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(tor[:,:2],axis=0).T))])
_s = _s-_s[int(np.argmin(np.hypot(tor[:,0]-MOST[0],tor[:,1]-MOST[1])))]


def na_torze(s, o=0.):
    """The point s metres to the right of the middle of the bridge and o metres beside the track, with the course there."""
    x, d, u, v = (float(np.interp(s,_s,q)) for q in tor.T)
    return x-v*o, d+u*o, atan2(v,u)


def szyna(d):
    return SZYNA+float(poziom(d))


def kratownica(q):
    """The main span: two trusses with an arched upper chord and a double lattice, their cross beams and the open deck."""
    dół, n, m = .7, 16, 'Rdza'
    us = [PRZĘSŁO*(2*i/n-1) for i in range(n+1)]
    góra = [dół+1.55+.72*(1-(u/(PRZĘSŁO-1.6))**2) for u in us]
    for v in (-DŹWIGAR,DŹWIGAR):
        s = 1 if v > 0 else -1
        pręt(q,(-PRZĘSŁO-.12,v,dół),(PRZĘSŁO+.12,v,dół),.14,.17,m)
        for i in range(2,n-2):
            pręt(q,(us[i],v,góra[i]),(us[i+1],v,góra[i+1]),.15,.17,m)
        for e in (0,n):
            k = 2 if e == 0 else n-2
            pręt(q,(us[e],v,dół),(us[k],v,góra[k]),.14,.17,m)
        for i in range(2,n-1,2):
            pręt(q,(us[i],v,dół),(us[i],v,góra[i]),.09,.075,m)
        for i in range(2,n-3):
            # Every bar of the lattice crosses the others in a plane of its own.
            pręt(q,(us[i],v+.032,dół),(us[i+2],v+.032,góra[i+2]),.05,.062,'Rdza jasna')
            pręt(q,(us[i],v-.032,góra[i]),(us[i+2],v-.032,dół),.05,.062,'Rdza jasna')
        for i in range(0,n+1,2):
            q.block(us[i],v+s*.085,dół+.03,.34,.02,.3,m)
            if 1 < i < n-1:
                q.block(us[i],v+s*.09,góra[i]-.05,.32,.02,.25,m)
    for i in range(0,n+1,2):
        pręt(q,(us[i],-DŹWIGAR,dół-.05),(us[i],DŹWIGAR,dół-.05),.17,.08,'Rdza',(1,0,0))
        if 1 < i < n-1:
            pręt(q,(us[i],-DŹWIGAR,góra[i]+.02),(us[i],DŹWIGAR,góra[i]+.02),.08,.08,m,(1,0,0))
            if i < n-2:
                pręt(q,(us[i],-DŹWIGAR,góra[i]),(us[i+2],DŹWIGAR,góra[i+2]),.04,.04,'Rdza jasna',(0,0,1))
                pręt(q,(us[i],DŹWIGAR,góra[i]-.05),(us[i+2],-DŹWIGAR,góra[i+2]-.05),.04,.04,'Rdza jasna',(0,0,1))
    for e in (2,n-2):
        pręt(q,(us[e],-DŹWIGAR,góra[e]-.2),(us[e],DŹWIGAR,góra[e]-.2),.2,.05,m,(1,0,0))


def przęsło(q, a, b):
    """A side span: two low lattice girders under the track."""
    n = max(4,round((b-a)/.55))
    us = [a+(b-a)*i/n for i in range(n+1)]
    for v in (-.4,.4):
        pręt(q,(a,v,.3),(b,v,.3),.1,.13,'Rdza')
        pręt(q,(a,v,.8),(b,v,.8),.1,.13,'Rdza')
        for i in range(n):
            pręt(q,(us[i],v+.024,.3),(us[i+1],v+.024,.8),.04,.055,'Rdza jasna')
            pręt(q,(us[i],v-.024,.8),(us[i+1],v-.024,.3),.04,.055,'Rdza jasna')
        for u in us:
            q.block(u,v,.55,.06,.11,.44,'Rdza')
    for u in us[::2]:
        q.block(u,0,.55,.05,.7,.09,'Rdza')


def filar(q, u, z0, z1, a, b, nos=.36):
    """A stone pier with cutwaters, a along the bridge and b across it."""
    def ring(z, k):
        return [(u+a/2*k*e,(b/2*k-(0. if g else nos))*f,z) for e,f,g in ((0,-1,1),(1,-1,0),(1,1,0),(0,1,1),(-1,1,0),(-1,-1,0))]
    rings(q,[ring(z0,1.12),ring(z1-.12,1.)],'Kamień')
    rings(q,[ring(z1-.12,1.09),ring(z1,1.09)],'Kamień jasny')


p = city_parts()
q = Układ(p,*MOST,0.,OŚ)
kratownica(q)
for a,b in ((-BOCZNE,-PRZĘSŁO-.2),(PRZĘSŁO+.2,BOCZNE)):
    przęsło(q,a,b)
for v in (-.26,.26):
    q.block(0,v,.86,2*PRZĘSŁO,.09,.12,'Rdza')
for u in (-PRZĘSŁO,PRZĘSŁO):
    filar(q,u,-1.9,.2,.95,2.7)
    for v in (-DŹWIGAR,DŹWIGAR):
        q.block(u,v,.4,.34,.28,.42,'Granit')
for s in (-1,1):
    q.block(s*(BOCZNE+.5),0,-.1,1.1,1.9,1.5,'Kamień')
    q.block(s*(BOCZNE+.5),0,.69,1.2,2.,.1,'Kamień jasny')
    for v in (-1,1):
        q.block(s*(BOCZNE+1.4),v*.93,.42,.9,.2,.9,'Kamień')
        q.block(s*(BOCZNE+.2),v*.86,.94,.42,.3,.42,'Kamień')
        q.block(s*(BOCZNE+.2),v*.86,1.18,.5,.38,.08,'Kamień jasny')
# A plank walk for the lineman on the side of the viewer.
q.block(0,-1.03,.84,2*BOCZNE-.6,.3,.04,'Drewno stare')
for i in range(38):
    q.block(-BOCZNE+.5+i*(2*BOCZNE-1.)/37,-1.17,1.06,.026,.026,.42,'Rdza')
for z in (1.1,1.27):
    pręt(q,(-BOCZNE+.4,-1.17,z),(BOCZNE-.4,-1.17,z),.026,.026,'Rdza')
p.draw('Most kolejowy',0,0,0)


def nasyp(a, b):
    """The embankment between two stations of the track, with its bed of ballast."""
    ss = np.linspace(a,b,max(3,round(abs(b-a)/.6)))
    vs, bs = [], []
    for s in ss:
        d0 = na_torze(s)[1]
        top = szyna(d0)-.2
        row = []
        for e in (-1,1):
            stopa = .74
            for _ in range(3):
                stopa = .74+1.45*max(.1,top-teren(*na_torze(s,e*stopa)[:2]))
            x, d, _ = na_torze(s,e*(stopa+.1))
            row.append((e*(stopa+.1),teren(x,d)-.1))
        rows = [row[0],(-.74,top-.02),(-.7,top),(.7,top),(.74,top-.02),row[1]]
        vs.append([xyz(*na_torze(s,o)[:2],z) for o,z in rows])
        bs.append([xyz(*na_torze(s,o)[:2],z) for o,z in ((-.62,top-.02),(-.42,top+.09),(.42,top+.09),(.62,top-.02))])
    for name,rows,m in (('Bank',vs,'Łąka'),('Road bed',bs,'Tłuczeń')):
        n = len(rows[0])
        mesh(name,[v for row in rows for v in row],[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1)[::-1] for i in range(len(rows)-1) for j in range(n-1)],m)


nasyp(float(_s[0]),-BOCZNE-.95)
nasyp(BOCZNE+.95,float(_s[-1]))
p = city_parts()
s = -46.
while s < 46.:
    x, d, a = na_torze(s)
    if abs(x*lens.scale(d)) < 25.:
        Układ(p,x,d,szyna(d),a).block(0,0,-.1,.1,.56,.06,'Podkład' if abs(s) > PRZĘSŁO else 'Drewno stare')
    s += .27
for o in (-.156,.156):
    ss = [*np.arange(-46.,-11.,.8),-11.,11.,*np.arange(11.8,46.,.8)]
    for a,b in zip(ss,ss[1:]):
        A, B = na_torze(a,o), na_torze(b,o)
        pręt(p,(A[0],A[1],szyna(A[1])-.035),(B[0],B[1],szyna(B[1])-.035),.045,.07,'Stal',(sin(A[2]),-cos(A[2]),0.))
p.draw('Tory',0,0,0)


def wózek(q, u, osie=(-.24,.24), r=.1):
    """A bogie."""
    q.block(u,0,r+.03,2*osie[-1]+.3,.4,.09,'Żelazo')
    for a in osie:
        for v in (-1,1):
            q.tube((u+a,v*.15,r),(u+a,v*.215,r),r,'Żelazo',n=10)


def lokomotywa(q):
    """A blue diesel engine with a cab at either end, its nose towards +u."""
    for e in (-1,1):
        wózek(q,e*1.12,(-.34,0.,.34),.11)
        q.block(e*1.84,0,.27,.1,.5,.1,'Czerwień')
        for v in (-.17,.17):
            q.tube((e*1.86,v,.27),(e*1.97,v,.27),.045,'Żelazo',n=6)
    q.block(0,0,.2,1.1,.44,.16,'Żelazo')
    def pas(z0, z1, m, a=1.8, w=.32, b=None, k=None):
        rings(q,[[(e*(A-c),f*(W-g),z) for e,f,c,g in ((-1,-1,0.,.12),(-1,-1,.12,0.),(1,-1,.12,0.),(1,-1,0.,.12),(1,1,0.,.12),(1,1,.12,0.),(-1,1,.12,0.),(-1,1,0.,.12))]
                 for z,A,W in ((z0,a,w),(z1,b or a,k or w))],m)
    pas(.28,.52,'Lakier')
    pas(.52,.6,'Krem',1.81,.33)
    pas(.6,.95,'Lakier',1.8,.32,1.7,.31)
    pas(.95,1.03,'Stal',1.66,.3,1.5,.2)
    for v in (-1,1):
        for u,w in ((-1.42,.26),(1.42,.26),(-.7,.16),(-.35,.16),(0.,.16),(.35,.16),(.7,.16)):
            q.face([(u+s*w/2,v*.329,z) for s,z in ((-1,.67),(1,.67),(1,.86),(-1,.86))][::-v],'Szyba' if w < .2 else 'Okno ciepłe')
        for e in (-1,1):
            q.block(e*1.06,v*.33,.55,.03,.03,.5,'Stal')
    for e in (-1,1):
        q.face([(e*(1.815-.1*(z-.6)/.35),e*y,z) for y,z in ((-.17,.67),(.17,.67),(.16,.88),(-.16,.88))],'Szyba')
        q.face([(e*1.812,e*y,z) for y,z in ((-.19,.31),(.19,.31),(.19,.5),(-.19,.5))],'Żółcień')
        for v in (-.13,.13):
            q.tube((e*1.8,v,.41),(e*1.83,v,.41),.034,'Reflektor' if e > 0 else 'Czerwień',n=8)
    q.tube((1.7,0,.955),(1.76,0,.955),.04,'Reflektor',n=8)
    for u in (-.5,.1,.6):
        q.block(u,0,1.05,.34,.24,.05,'Żelazo')


def węglarka(q, m, r):
    """An open wagon with a heap of coal."""
    for e in (-1,1):
        wózek(q,e*.92)
        q.tube((e*1.38,.16,.27),(e*1.48,.16,.27),.04,'Żelazo',n=6)
        q.tube((e*1.38,-.16,.27),(e*1.48,-.16,.27),.04,'Żelazo',n=6)
    q.block(0,0,.25,2.78,.46,.09,'Żelazo')
    q.block(0,0,.52,2.72,.6,.46,m)
    for v in (-1,1):
        q.block(0,v*.31,.75,2.76,.05,.05,m)
        for i in range(9):
            q.block(-1.32+.33*i,v*.318,.5,.055,.04,.44,m)
    for e in (-1,1):
        for v in (-.2,0.,.2):
            q.block(e*1.372,v,.5,.03,.05,.42,m)
    n = 14
    kształt = [(cos(tau*i/n),sin(tau*i/n)) for i in range(n)]
    rings(q,[[(A*max(-1.,min(1.,1.25*c))*r.uniform(.94,1.),B*max(-1.,min(1.,1.25*s))*r.uniform(.9,1.),z+h*r.uniform(-1.,1.)) for c,s in kształt]
             for A,B,z,h in ((1.33,.28,.752,0.),(1.2,.24,.83,.02),(.86,.14,.91,.025))],'Węgiel')


p, r = city_parts(), Random(44)
CZOŁO = 5.3                               # where the engine has got to, in metres from the middle of the bridge
x, d, a = na_torze(CZOŁO-1.95)
lokomotywa(Układ(p,x,d,szyna(d),a))
for i in range(13):
    x, d, a = na_torze(CZOŁO-1.95-3.48-2.98*i)
    if abs(x*lens.scale(d)) < 26.:
        węglarka(Układ(p,x,d,szyna(d),a),('Wagon brąz','Wagon szary','Wagon brąz','Wagon zieleń','Wagon brąz','Wagon szary')[i%6],r)
p.draw('Pociąg',0,0,0)


# --- The point between the rivers -----------------------------------------------------------------------------------------

group('11  •  Trójkąt Trzech Cesarzy')
PLAC = -.12
p = city_parts()
for k,(r1,z) in enumerate(((2.5,-.96),(2.22,-.75),(1.94,-.54),(1.66,-.33),(1.4,PLAC))):
    lathe(p,*CYPEL,[(-1.75 if k == 0 else z-.24,r1),(z,r1)],'Kamień' if k%2 else 'Kamień jasny',44)
p.draw('Cypel • stopnie',0,0,0)


def słup(p, x, d, z, turn, barwy, h=1.72, w=.19):
    """An old boundary post with slanting stripes. No arms on it, only the colours of the state."""
    q = Układ(p,x,d,z,turn)
    q.block(0,0,.05,.36,.36,.1,'Kamień jasny')
    n = len(barwy)
    pas = .75/n                           # one turn of all the colours is .75 m
    for bok in range(4):
        f = Ściana(q,bok,w,w)
        for j in range(-n-1,ceil(h/pas)+1):
            z0 = j*pas+bok*.1875
            rog = [(-w/2,z0),(w/2,z0+.1875),(w/2,z0+pas+.1875),(-w/2,z0+pas)]
            if rog[0][1] >= h and rog[1][1] >= h or max(rog[2][1],rog[3][1]) <= .1:
                continue
            f.tafla([(u,min(h,max(.1,t))) for u,t in rog],0.,barwy[j%n])
    rings(q,[[(e*a,f*a,t) for e,f in ((-1,-1),(1,-1),(1,1),(-1,1))] for t,a in ((h,w*.64),(h+.05,w*.64),(h+.2,.012))],barwy[0])
    lathe(q,0,0,[(h+.17,.02),(h+.22,.055),(h+.27,.02)],barwy[0],7)


p = city_parts()
słup(p,-1.12,-5.25,PLAC,.25,('Czerń','Biel'))
słup(p,.3,-5.98,PLAC,.1,('Czerń','Biel','Oranż'))
słup(p,1.22,-5.05,PLAC,-.2,('Czerń','Żółcień'))
p.draw('Słupy graniczne',0,0,0)


def pomnik(p, x, d, z):
    """The memorial: a small obelisk of granite on a base of pale stone and three steps."""
    q = Układ(p,x,d,z,-.32)
    for k,(w,t) in enumerate(((1.75,0.),(1.4,.12),(1.06,.24))):
        q.block(0,0,t+.0,w,w,.24,'Kamień' if k%2 else 'Kamień jasny')
    def pień(z0, z1, a, b, m, over=0.):
        rings(q,[[(e*(w/2+over),f*(w/2+over),t) for e,f in ((-1,-1),(1,-1),(1,1),(-1,1))] for t,w in ((z0,a),(z1,b))],m)
    pień(.3,.78,.7,.66,'Kamień jasny')
    pień(.78,.86,.78,.78,'Kamień')
    pień(.86,1.86,.48,.33,'Granit')
    pień(1.86,2.08,.33,.02,'Granit')
    for bok in range(4):
        f = Ściana(q,bok,.66,.66)
        f.płyta([(-.2,.4),(.2,.4),(.2,.68),(-.2,.68)],.015,.02,'Granit')
    for u,v,m in ((-.36,-.62,'c9372c'),(-.12,-.66,'f4f0e4'),(.16,-.64,'c9372c'),(.38,-.6,'e9b53c')):
        lathe(q,u,v,[(.22,.05),(.3,.1),(.36,.07),(.39,.02)],m,7)


p = city_parts()
POMNIK = (-.12,-1.15)
pomnik(p,*POMNIK,teren(*POMNIK)-.06)
p.draw('Obelisk',0,0,0)


# --- The town -------------------------------------------------------------------------------------------------------------

group('12  •  Sosnowiec')
def nad_wodą(u, d):
    """The x of a place in the frame."""
    return u/lens.scale(d,float(poziom(d)))


def katedra():
    """The cathedral of 1899 from the south: one tall tower in the west with a slim spire, aisles, transept, choir and a flèche.
    One unit stands for ten metres."""
    q = city_parts()
    m, t, dach = 'Dolomit', 'Kamień jasny', 'Łupek'
    def okna(f, us, z, w, h):
        for u in us:
            okno(f,u,z,w,h,t,'Szyba',krój='łuk',podział=False,rant=.04,t=.03)
    def fryz(f, z, long, k=.13):
        f.block(0,0.,z+.05,long+.06,.06,.07,t)
        n = max(3,round(long/k))
        for i in range(n):
            f.block(((i+.5)/n-.5)*long,0.,z-.03,.05,.04,.09,t)
    q.block(.35,0,.06,4.4,2.3,.12,'Granit')
    q.block(.3,0,.5,3.7,2.1,1.,m)                           # aisles
    for s in (-1,1):
        q.face([(-1.6,s*1.1,.98),(2.2,s*1.1,.98),(2.2,s*.48,1.4),(-1.6,s*.48,1.4)][::s if s < 0 else -1],dach)
    q.block(.3,0,.85,3.7,.96,1.7,m)                         # nave
    siodło(q,3.9,.96,1.7,.66,dach,m,.05,.04,.4)
    q.block(1.15,0,.85,.96,2.62,1.7,m)                      # transept
    for s in (-1,1):
        q.face([(1.63,s*1.31,1.7),(.67,s*1.31,1.7),(1.15,s*1.31,2.36)][::s if s > 0 else -1],m)
    vs = [(1.15+a*.55,s*1.36,z) for s in (-1,1) for a,z in ((-1,1.64),(0,2.4),(1,1.64))]
    q.add(vs,[(0,1,4,3)[::-1],(1,2,5,4)[::-1]],dach)
    q.block(2.35,0,.8,.5,.96,1.6,m)                         # choir and apse
    lathe(q,2.6,0,[(0.,.48),(1.5,.48)],m,16)
    lathe(q,2.6,0,[(1.5,.54),(1.56,.54),(2.2,.02)],dach,16)
    f = Ściana(q,0,3.7,2.1,(.3,0.))
    okna(f,(-1.5,-1.05,-.6,-.15),.3,.17,.5)
    fryz(f,.92,3.7)
    f = Ściana(q,0,3.7,.96,(.3,0.))
    okna(f,(-1.5,-1.2,-.9,-.6,-.3,0.),1.42,.12,.2)
    f = Ściana(q,0,.96,2.62,(1.15,0.))
    okna(f,(-.24,0.,.24),.45,.15,.75)
    f.płyta([(.16*cos(tau*i/12),1.68+.16*sin(tau*i/12)) for i in range(12)],0.,.03,t)
    f.tafla([(.12*cos(tau*i/12),1.68+.12*sin(tau*i/12)) for i in range(12)],.04,'Szyba')
    fryz(f,1.36,.96)
    for s in (-1,1):
        f.block(s*.46,0.,.85,.1,.07,1.7,t)
    for k in range(5):
        a = -pi/2+(k-1)*pi/4.6
        q.face([(2.6+.487*cos(a)-c*sin(a),.487*sin(a)+c*cos(a),z) for c,z in ((-.07,.5),(.07,.5),(.07,1.05),(0.,1.15),(-.07,1.05))],'Szyba')
    # The tower over the porch.
    U, W = -1.95, 1.04
    q.block(U,0,1.75,W,W,3.5,m)
    for z,o in ((1.15,.05),(2.2,.05),(3.46,.09)):
        q.block(U,0,z,W+2*o,W+2*o,.09,t)
    for bok in range(4):
        f = Ściana(q,bok,W,W,(U,0.))
        for s in (-1,1):
            f.block(s*(W/2-.08),0.,1.7,.17,.05,3.4,t)
        okna(f,(-.19,.19),2.4,.2,.78)
        okna(f,(0.,),1.42,.17,.5)
        f.płyta([(.17*cos(tau*i/14),2.12+.17*sin(tau*i/14)) for i in range(14)],.0,.05,'Biel')
        fryz(f,3.3,W-.3,.12)
        f.płyta([(-.4,3.5),(.4,3.5),(0.,4.05)],-.12,.1,m)       # a gable at the foot of the spire
    lathe(q,U,0,[(3.5,.62),(3.62,.6),(4.2,.42),(6.1,.035)],dach,8,pi/8)
    for e in (-1,1):
        for f_ in (-1,1):
            q.block(U+e*.45,f_*.45,3.66,.17,.17,.34,m)
            lathe(q,U+e*.45,f_*.45,[(3.83,.14),(4.25,.01)],dach,4,pi/4)
    lathe(q,U,0,[(6.06,.02),(6.12,.07),(6.18,.02)],'Złoto',6)
    q.vertical(U,0,6.1,6.55,.022,'Złoto',n=4)
    q.tube((U-.11,0,6.4),(U+.11,0,6.4),.022,'Złoto',n=4)
    f = Ściana(q,3,W,W,(U,0.))
    f.płyta(łuk(0.,.1,.46,.8),0.,.07,t)
    f.tafla(łuk(0.,.1,.32,.68),.08,'Drewno')
    lathe(q,1.15,0,[(2.3,.13),(2.72,.13)],t,8,pi/8)
    lathe(q,1.15,0,[(2.72,.18),(2.8,.13),(3.7,.012)],dach,8,pi/8)
    return q


def cerkiew():
    """The Orthodox church of 1889 from the south: a bell tower over the western porch, an octagon with a big onion dome over a
    Greek cross, the apse in the east. Red brick, vanilla mouldings and green copper. One unit stands for ten metres."""
    q = city_parts()
    c, t, dach = 'Mur', 'Wanilia', 'Patyna'
    def okna(f, us, z, w, h):
        for u in us:
            okno(f,u,z,w,h,t,'Okno ciepłe' if los.random() < .4 else 'Szyba',krój='łuk',podział=False,rant=.045,t=.035)
    def rogi(f, half, z0, z1):
        for s in (-1,1):
            f.block(s*(half-.05),0.,(z0+z1)/2,.1,.045,z1-z0,t)
    def szczyt(f, z, r):
        """A round gable with an ogee point, as on Russian churches."""
        def zarys(k):
            return [(-r*k,z),(r*k,z)]+[(r*k*cos(a),z+r*k*sin(a)*.86) for a in (.35,.8,1.2)]+[(0.,z+r*k*1.16)]+[(-r*k*cos(a),z+r*k*sin(a)*.86) for a in (1.2,.8,.35)]
        f.płyta(zarys(1.12),-.16,.2,t)
        f.tafla(zarys(.86),.05,c)
        f.płyta(łuk(0.,z+.06,.2,.32),.05,.02,t)
        f.tafla(łuk(0.,z+.09,.12,.25),.08,'Szyba')
    q.block(-.35,0,.07,3.3,1.3,.14,'Granit')
    q.block(0,0,.55,1.24,1.24,1.1,c)                         # crossing with its four arms
    q.block(0,0,.5,.82,2.0,1.,c)
    q.block(-.75,0,.5,.6,.84,1.,c)
    q.block(.72,0,.48,.4,.84,.96,c)
    for bok,o in ((0,(0.,0.)),(2,(0.,0.))):
        f = Ściana(q,bok,.82,2.,o)
        rogi(f,.41,.14,.98)
        f.block(0,0.,.99,.9,.06,.08,t)
        f.block(0,0.,.34,.84,.03,.05,t)
        okna(f,(-.17,.17),.42,.17,.46)
        szczyt(f,1.02,.42)
    q.add([(e*.42,s*1.02,z) for s in (-1,1) for e,z in ((-1,1.04),(0,1.4),(1,1.04))],[(0,1,4,3)[::-1],(1,2,5,4)[::-1]],dach)
    for bok in range(4):
        f = Ściana(q,bok,1.24,1.24)
        rogi(f,.62,.14,1.08)
        f.block(0,0.,1.09,1.3,.05,.08,t)
    namiot(q,0,0,1.24,1.24,1.12,.3,dach,.05,.4)
    f = Ściana(q,0,.6,.84,(-.75,0.))
    okna(f,(0.,),.42,.17,.42)
    f.block(0,0.,.97,.6,.05,.08,t)
    q.add([(u,s*.47,z) for u in (-1.08,-.5) for s,z in ((-1,1.),(0,1.3),(1,1.))],[(0,1,4,3),(1,2,5,4)],dach)
    lathe(q,.9,0,[(0.,.4),(.86,.4)],c,16)
    lathe(q,.9,0,[(.84,.45),(.92,.45)],t,16)
    lathe(q,.9,0,[(.92,.43),(1.12,.32),(1.24,.12),(1.28,.02)],dach,16)
    for a in (-1.35,-.55,.25):
        q.face([(.9+.408*cos(a)-e*sin(a),.408*sin(a)+e*cos(a),z) for e,z in ((-.07,.34),(.07,.34),(.07,.62),(0.,.7),(-.07,.62))],'Szyba')
    # The octagon under the great dome.
    lathe(q,0,0,[(1.1,.6),(1.66,.6)],c,8,pi/8)
    for z,r,h in ((1.36,.64,.05),(1.66,.67,.07)):
        lathe(q,0,0,[(z,r),(z+h,r)],t,8,pi/8)
    for k in range(8):
        a = k*pi/4
        x, y = .558*cos(a), .558*sin(a)
        q.face([(x*1.02-e*sin(a),y*1.02+e*cos(a),z) for e,z in [(-.115,1.42),(.115,1.42)]+[(.115*cos(b),1.54+.1*sin(b)) for b in (0.,.8,1.57,2.34,pi)]],t)
        q.face([(x*1.04-e*sin(a),y*1.04+e*cos(a),z) for e,z in [(-.07,1.43),(.07,1.43)]+[(.07*cos(b),1.54+.065*sin(b)) for b in (0.,.8,1.57,2.34,pi)]],'Okno ciepłe' if k%2 else 'Szyba')
    lathe(q,0,0,[(1.73,.62),(1.83,.4),(1.86,.36)],dach,16)
    cebula(q,0,0,1.84,.56,.78,dach,18)
    # The bell tower of four storeys.
    U, W = -1.4, .74
    q.block(U,0,1.12,W,W,2.24,c)
    for z,o in ((.56,.04),(1.08,.04),(1.62,.05),(2.24,.08)):
        q.block(U,0,z,W+2*o,W+2*o,.08,t)
    for bok in range(4):
        f = Ściana(q,bok,W,W,(U,0.))
        rogi(f,W/2,.1,2.2)
        okna(f,(0.,),.66,.18,.32)
        okna(f,(-.13,.13),1.18,.15,.34)
        f.płyta(łuk(0.,1.7,.42,.48),0.,.04,t)
        f.tafla(łuk(0.,1.71,.3,.42),.05,'Mrok')
        f.płyta(łuk(0.,2.28,.5,.34),-.06,.08,t)
        f.tafla(łuk(0.,2.28,.34,.25),.03,c)
    lathe(q,U,0,[(2.27,.53),(2.33,.53),(2.72,.21)],dach,8,pi/8)
    lathe(q,U,0,[(2.7,.17),(2.86,.17)],t,8,pi/8)
    cebula(q,U,0,2.86,.29,.46,dach,14)
    f = Ściana(q,3,W,W,(U,0.))
    f.płyta(łuk(0.,.1,.36,.5),0.,.06,t)
    f.tafla(łuk(0.,.1,.24,.42),.07,'Drewno')
    return q


def dworzec():
    """The railway station of 1859: a long low house with a higher middle and two pavilions, a platform roof and a train behind it."""
    q = city_parts()
    m, t = 'Tynk żółty', 'Tynk biały'
    for u,w,l,h in ((-2.,2.6,.9,.72),(2.,2.6,.9,.72),(0.,1.7,1.12,1.16),(-3.75,1.,1.08,1.),(3.75,1.,1.08,1.)):
        q.block(u,0,h/2,w,l,h,m)
        q.block(u,0,h,w+.1,l+.1,.07,t)
        namiot(q,u,0,w,l,h+.03,.2 if h < .8 else .26,'Blacha',.06)
        f = Ściana(q,0,w,l,(u,0.))
        n = round(w/.27)
        for i in range(n):
            okno(f,((i+.5)/n-.5)*w*.95,.14,.14,.4,t,krój='łuk',podział=False)
            if h > .8:
                okno(f,((i+.5)/n-.5)*w*.95,.72,.13,.24,t,podział=False)
        if h > .8:
            f.block(0,0.,.63,w+.02,.04,.05,t)
    f = Ściana(q,0,1.7,1.12)
    f.płyta([(-.5,1.2),(.5,1.2),(0.,1.5)],0.,.06,t)
    q.block(0,1.3,.52,7.6,.8,.05,'Blacha')
    for i in range(12):
        q.block(-3.6+7.2*i/11,1.3,.26,.04,.04,.52,'Żelazo')
    return q


def zamek():
    """Sielec castle: three wings round a court that is open to the east, square corner towers, a turret with a baroque helm in the north."""
    q = city_parts()
    m, t = 'Tynk krem', 'Dolomit'
    for u,v,w,l in ((0.,-1.3,3.5,.95),(-1.3,0.,.95,2.6),(0.,1.3,3.5,.95)):
        q.block(u,v,.5,w,l,1.,m)
        q.block(u,v,.08,w+.06,l+.06,.16,t)
        q.block(u,v,.98,w+.08,l+.08,.06,t)
    siodło(q,3.5,.95,1.,.52,'Blacha',m,.05,.04,0.,-1.3)
    siodło(q,3.5,.95,1.,.52,'Blacha',m,.05,.04,0.,1.3)
    r = Układ(q,-1.3,0.,0.,pi/2)
    siodło(r,2.6,.95,1.,.52,'Blacha',None,.05,.04)
    f = Ściana(q,0,3.5,.95,(0.,-1.3))
    for i in range(8):
        for z,h in ((.24,.24),(.62,.24)):
            okno(f,-1.12+i*.34,z,.14,h,t,podział=False)
    for u,v,h in ((-1.72,-1.72,1.35),(1.72,-1.42,1.25),(-1.72,1.72,1.35),(1.72,1.42,1.25)):
        q.block(u,v,h/2,.92,.92,h,m)
        q.block(u,v,h,1.02,1.02,.07,t)
        namiot(q,u,v,.92,.92,h+.04,.84,'Dachówka gładka',.08)
        f = Ściana(q,0,.92,.92,(u,v))
        for s in (-1,1):
            f.block(s*.42,0.,h/2,.1,.03,h,t)
            for z in (.28,.76):
                okno(f,s*.18,z,.14,.24,t,podział=False)
    lathe(q,.3,1.3,[(1.2,.3),(2.,.3)],m,8,pi/8)
    lathe(q,.3,1.3,[(2.,.36),(2.08,.36),(2.3,.2),(2.36,.13),(2.55,.13),(2.62,.2),(2.78,.12),(3.1,.012)],'Blacha',8,pi/8)
    return q


def pałac():
    """The Schön palace that is now the museum: neo-baroque, with onion helms on its corner towers."""
    q = city_parts()
    m, t = 'Tynk krem', 'Tynk biały'
    q.block(0,0,.62,3.,1.5,1.24,m)
    q.block(0,0,.09,3.08,1.58,.18,'Kamień')
    for z in (.62,1.22):
        q.block(0,0,z,3.1,1.6,.07,t)
    rings(q,[[(e*a,f*b,z) for e,f in ((-1,-1),(1,-1),(1,1),(-1,1))] for a,b,z in ((1.56,.81,1.25),(1.36,.61,1.66),(1.2,.45,1.74),(.8,.03,1.88))],'Dachówka gładka')
    for bok,w,l in ((0,3.,1.5),(3,3.,1.5),(1,3.,1.5)):
        f = Ściana(q,bok,w,l)
        n = 8 if bok == 0 else 4
        for i in range(n):
            u = ((i+.5)/n-.5)*(w if bok == 0 else l)*.86
            okno(f,u,.24,.15,.29,t,podział=False)
            okno(f,u,.72,.15,.37,t,krój='łuk',podział=False)
    q.block(0,-.8,.7,.78,.2,1.4,m)
    f = Ściana(q,0,.78,1.8)
    f.płyta([(-.45,1.36),(.45,1.36),(.4,1.5),(.27,1.56),(.2,1.78),(0.,1.86),(-.2,1.78),(-.27,1.56),(-.4,1.5)],-.12,.16,t)
    for z,h in ((.2,.42),(.76,.46)):
        okno(f,0.,z,.26,h,t,'Okno ciepłe',krój='łuk',podział=False)
    for u,v in ((-1.5,-.72),(1.5,-.72),(1.5,.72),(-1.5,.72)):
        lathe(q,u,v,[(0.,.33),(1.62,.33)],m,12)
        for z in (.62,1.22,1.62):
            lathe(q,u,v,[(z-.03,.37),(z+.05,.37)],t,12)
        for a in (-2.2,-1.3,-.4):
            for z in (.26,.76,1.32):
                q.face([(u+.342*cos(a)-e*sin(a),v+.342*sin(a)+e*cos(a),z+h) for e,h in ((-.06,0.),(.06,0.),(.06,.24),(-.06,.24))],'Szyba')
        lathe(q,u,v,[(1.67,.38),(1.76,.36),(1.86,.27),(1.94,.33),(2.04,.32),(2.16,.18),(2.26,.09),(2.55,.012)],'Łupek',12)
    return q


def szyb(h):
    """The steel winding tower, h metres high, seen from the side: guide frame, raking legs, two sheaves, and the ropes to the engine house."""
    q = city_parts()
    m, a, b = 'Kopalnia', .085*h, .075*h
    for v in (-b,b):
        for u in (-a,a):
            pręt(q,(u,v,0),(u*.86,v,.86*h),.032*h,.032*h,m)
        for i in range(6):
            z0, z1 = h*(.12+.12*i), h*(.24+.12*i)
            pręt(q,(-a,v+.006*h,z0),(a,v+.006*h,z1),.013*h,.013*h,m)
            pręt(q,(a,v-.006*h,z0),(-a,v-.006*h,z1),.013*h,.013*h,m)
            pręt(q,(-a,v,z1),(a,v,z1),.016*h,.016*h,m)
        pręt(q,(.62*h,v*1.7,0),(.07*h,v,.84*h),.038*h,.03*h,m)
        for t in (.25,.5,.75):
            z, u = .84*h*t, .62*h-.55*h*t
            pręt(q,(.86*a,v,z),(u,v*(1.7-.7*t),z),.014*h,.014*h,m)
    for t in (.25,.5,.75):
        z, u, w = .84*h*t, .62*h-.55*h*t, b*(1.7-.7*t)
        pręt(q,(u,-w,z),(u,w,z),.018*h,.018*h,m,(1,0,0))
        pręt(q,(u,-w,z),(.62*h-.55*h*(t+.22),b*(1.7-.7*(t+.22)),.84*h*(t+.22)),.012*h,.012*h,m,(1,0,0))
    for z in (.62,.86):
        q.block(0,0,z*h,.27*h,.22*h,.02*h,'Żelazo')
        for v in (-.11*h,.11*h):
            pręt(q,(-.135*h,v,(z+.05)*h),(.135*h,v,(z+.05)*h),.008*h,.008*h,m)
    for z,s in ((.95,1),(.71,-1)):                          # the sheaves
        r, v = .078*h, s*.03*h
        koło = [(r*cos(tau*k/18),v,z*h+r*sin(tau*k/18)) for k in range(18)]
        for A,B in zip(koło,koło[1:]+koło[:1]):
            pręt(q,A,B,.014*h,.022*h,'Żelazo')
        for k in range(0,18,3):
            pręt(q,(0,v,z*h),koło[k],.007*h,.009*h,'Żelazo')
        for e in (-1,1):
            pręt(q,(0,e*.075*h,z*h-.09*h),(0,v,z*h),.018*h,.018*h,m)
        pręt(q,(r*.62,v,z*h+r*.8),(1.02*h,v,.17*h),.006*h,.006*h,'Żelazo')
    namiot(q,0,0,.24*h,.2*h,1.05*h,.05*h,'Blacha',.02*h)
    for e in (-1,1):
        for f in (-1,1):
            q.vertical(e*.11*h,f*.09*h,.87*h,1.05*h,.008*h,m,n=4)
    for u,v,w,l,k in ((1.1*h,0.,.5*h,.34*h,.24*h),(-.02*h,0.,.38*h,.36*h,.16*h)):    # engine house and shaft house
        q.block(u,v,k/2,w,l,k,'Mur')
        q.block(u,v,k,w*1.04,l*1.05,.016*h,'Kamień jasny')
        namiot(q,u,v,w,l,k+.006*h,.07*h,'Papa',.02*h)
        f = Ściana(q,0,w,l,(u,v))
        for i in range(5):
            okno(f,((i+.5)/5-.5)*w*.92,.05*h,.045*h,.62*k,'Wanilia','Okno ciepłe' if i%2 else 'Szyba',krój='łuk',rant=.008*h,podział=False)
    return q


surface('Mur','b5523a',.85,texture=('8a3d2b',(1.4,1.4,1.4),.012))
surface('Dachówka gładka','a4523b',.85,texture=('7c3a2b',(1.6,1.6,1.6),.012))
surface('Łupek','59646d',.6,.1,('444e57',(1.6,1.6,1.6),.008))

DOM_BOŻY, CERKIEW, HAŁDA = (nad_wodą(-6.5,51.),51.), (nad_wodą(-1.8,41.5),41.5), (13.9,48.5)


def halda(x, d):
    """The spoil heap: a terraced hill with a flat top."""
    a, b = np.asarray(x,float)-HAŁDA[0], np.asarray(d,float)-HAŁDA[1]
    r = np.hypot(a/6.6,b/6.4)*(1+.05*np.sin(3*np.arctan2(b,a)+1.)+.03*np.sin(7*np.arctan2(b,a)))
    return 3.3*np.interp(r,(0.,.24,.3,.52,.58,.8,.86,1.08),(1.,.97,.9,.6,.55,.24,.2,0.))


X, D = np.meshgrid(np.arange(5.6,21.7,.4),np.arange(39.6,55.5,.4),indexing='ij')
ob, x, d, z = siatka('Sunlit hillside',X,D,lambda x,d: poziom(d)+halda(x,d)-.12,lambda x,d,z: halda(x,d) > 0.,'Łąka')
stok = halda(x,d)/3.3
cecha(ob,Piasek=np.where((np.abs(stok-.57) < .05)|(np.abs(stok-.21) < .04),1.,.55*(np.sin(1.7*x+.9*d)*np.sin(1.1*d-.6*x) > .62)),Mokro=np.full(len(x),.35),Sucho=np.full(len(x),.8))
miasto.reserve(*HAŁDA,12.6,12.4)


def stań(b, x, d, turn, name, k, flood=0., haze=None, luz=.3):
    """Stand a monument that was drawn at ten metres to the unit."""
    miasto.put(b,x,d,turn,name=name,scale=1.6*k*float(miasto.size(d)),flood=flood,haze=float(miasto.air(d))*.8 if haze is None else haze,clear=luz)


stań(katedra(),*DOM_BOŻY,-.34,'Katedra',.75,.34)
stań(cerkiew(),*CERKIEW,-.3,'Cerkiew',1.12,.4)
stań(dworzec(),nad_wodą(-4.5,44.),44.,-.1,'Dworzec',.56,.3)
stań(zamek(),nad_wodą(2.,42.5),42.5,-.16,'Zamek Sielecki',1.08,.3)
stań(pałac(),nad_wodą(4.9,50.),50.,.12,'Pałac Schöna',.98,.36)
miasto.put(szyb(4.1),nad_wodą(6.75,41.),41.,0.,name='Szyb',haze=.1,flood=.3)
stań(bd.church(5.4,1,wall='brick',roof='slate',cap='slate',head='spire',pointed=True),nad_wodą(-14.9,26.),26.,-.3,'Kościół w Mysłowicach',.78,.3)
for x,d,w,l in ((nad_wodą(-1.6,38.),38.,7.,2.6),(nad_wodą(-6.2,46.),46.,5.,3.),(nad_wodą(2.1,39.5),39.5,6.,3.),(nad_wodą(5.,45.8),45.8,5.,2.6)):
    miasto.reserve(x,d,w,l)                                 # open ground in front of the monuments


def dzielnice(x, d):
    u = x*lens.scale(d)
    if x < czarna.x(d):
        return los.choice(('old','old','quarter','quarter')) if d < 40. else los.choice(('villas','quarter','copse','estate','park'))
    if u > 9.5 and d < 62.:
        return los.choice(('quarter','villas','industry','park','copse'))
    if d < 60.:
        if -.4 < u < 8.:
            return los.choice(('park','park','villas','quarter'))
        return los.choice(('quarter','quarter','quarter','old','park'))
    if u > 8.:
        return los.choice(('industry','villas','copse','villas','field'))      # the furnaces stay in view
    if -3.4 < u < 6.4:                                      # nothing tall in front of Dorotka and Będzin
        return los.choice(('villas','quarter','copse','park','villas'))
    return los.choice(('estate','estate','quarter','quarter','villas','park','copse'))


miasto.fill(dzielnice,walls=('ead8b4','dfc08c','c47d5c','efe6d2','b9674c','d6cbb6','cfa07a'),roofs=('a3553f','8a4a3a','6e6361','7d7a7a','b0644a'),
            roof=('gable','hip','flat','mansard'),floors=None,where=w_mieście,fit=True,slabs=(5,8,11,11),leafy=.75,lit=.3,lamps=4,apron=.3)
miasto.stats()


# --- The horizon ----------------------------------------------------------------------------------------------------------

group('13  •  Zagłębie')
TOP = miasto.top
bd.hills('Garb Tarnogórski',[(-34,1.2),(-24,1.5),(-17,1.15),(-11,1.4),(-5,1.05),(3,1.1),(9,1.4),(15,1.2),(22,1.5),(34,1.3)],d=168.,foot=TOP-.003,haze=.5,seed=7,detail=.7)
dorotka = bd.hills('Dorotka',[(-34,.8),(-22,1.),(-15,.75),(-9,.7),(-5.6,.95),(-3.6,1.5),(-2.2,2.02),(-1.2,2.2),(-.2,1.96),(1.1,1.35),(3.2,.95),(7,.8),(14,1.),(22,.8),(34,.8)],
                   d=134.,foot=TOP-.001,haze=.3,seed=3,detail=.9,woods=('3c5a40','6f8a4c'))
zamkowa = bd.hills('Góra Zamkowa',[(-34,-.5),(-1.5,-.4),(-.5,.45),(.3,.95),(1.1,1.06),(1.9,.82),(2.9,.3),(4.2,-.4),(34,-.5)],d=116.,foot=TOP+.001,haze=.2,seed=5,detail=.9,woods=('3c5a40','6f8a4c'))


def kościółek():
    """St Dorothy's on its hilltop: a small white church with a steep roof and a turret."""
    q = city_parts()
    q.block(0,0,.4,1.5,.7,.8,'Tynk biały')
    siodło(q,1.5,.7,.8,.42,'Dachówka gładka','Tynk biały',.05,.04)
    q.block(-.9,0,.6,.5,.5,1.2,'Tynk biały')
    namiot(q,-.9,0,.5,.5,1.2,.55,'Dachówka gładka',.05)
    lathe(q,.2,0,[(1.12,.1),(1.4,.1),(1.44,.15),(1.72,.01)],'Łupek',6)
    f = Ściana(q,0,1.5,.7)
    for u in (-.35,.1,.5):
        okno(f,u,.2,.12,.26,'Tynk biały','Szyba',podział=False)
    return q


def będzin():
    """Będzin castle: the round keep, the square tower, the residential wing between them and the walls, all with battlements."""
    q = city_parts()
    m = 'Dolomit'
    def blanki(u, v, w, l, z, n):
        for i in range(n):
            for s in (-1,1):
                q.block(u+((i+.5)/n-.5)*w,v+s*l/2,z+.05,w/n*.55,.08,.13,m)
    lathe(q,-.95,0,[(0.,.45),(1.75,.42),(1.78,.48),(1.92,.48)],m,18)
    for k in range(12):
        q.block(-.95+.44*cos(tau*k/12),.44*sin(tau*k/12),1.98,.12,.12,.15,m)
    q.block(.15,.1,.5,1.7,.7,1.,m)
    blanki(.15,.1,1.7,.7,1.,9)
    q.block(1.1,.05,.68,.6,.62,1.36,m)
    blanki(1.1,.05,.6,.62,1.36,4)
    q.block(.1,-.6,.22,3.,.12,.44,m)
    blanki(.1,-.6,3.,.02,.44,15)
    f = Ściana(q,0,1.7,.7,(.15,.1))
    for u in (-.55,-.2,.15,.5):
        for z in (.5,.74):
            okno(f,u,z,.12,.15,m,'Szyba',podział=False)
    for a,z in ((-1.7,.9),(-1.2,1.35),(-2.1,1.3)):
        q.block(-.95+.44*cos(a),.44*sin(a),z,.07,.07,.2,'Szyba')
    return q


bd.put(kościółek(),'Kościółek św. Doroty',*dorotka.crest(-1.2),-.3,haze=.3,flood=.4,paint=True,scale=.62)
x, d, z = zamkowa.crest(.95)
bd.put(będzin(),'Zamek w Będzinie',x,d+.5,z-.3,-.12,haze=.18,flood=.5,paint=True,scale=1.)


def huta():
    """The steelworks of Dąbrowa: blast furnaces with their stoves, halls, gas holder, cooling towers and stacks."""
    dym = lambda name, x, d, z, h, seed, **o: bd.plume(name,x,d,z,h,haze=.24,seed=seed,**o)
    def miejsce(u, d):
        return u/lens.scale(d,miasto.base(d)), d, miasto.base(d)
    piece = city_parts()
    for u in (12.6,15.9):
        x, d, z = miejsce(u,96.)
        q = Układ(piece,x,d,z)
        lathe(q,0,0,[(0.,.62),(.9,.62),(1.5,.5),(2.5,.36),(2.9,.24),(3.2,.24)],'Mur huty',12)
        for t in (.9,1.7,2.5):
            q.block(0,0,t,1.7,1.4,.07,'Żelazo')
        for a in (-.75,.75):
            for b in (-.6,.6):
                q.block(a,b,1.35,.09,.09,2.7,'Żelazo')
        q.tube((-2.6,0,.1),(-.1,0,3.3),.14,'Mur huty',n=4)
        q.tube((0,0,3.2),(.9,0,3.6),.13,'Mur huty',n=6)
        q.tube((.9,0,3.6),(1.5,0,1.4),.13,'Mur huty',n=6)
        for i in range(3):
            lathe(q,2.1+.72*i,0,[(0.,.3),(2.1,.3),(2.32,.2),(2.42,.03)],'Stal',10)
        q.tube((2.,0,2.5),(4.3,0,2.5),.08,'Mur huty',n=6)
    bd.veil(piece,.26,0.,.1).draw('Valley • Wielkie piece',0,0,0)
    hale = city_parts()
    for u,d,w,h,m in ((17.6,90.,7.,1.1,'Blacha'),(20.8,93.,6.,.8,'Beton'),(10.6,99.,4.6,1.,'Blacha'),(14.2,87.,4.,.8,'Mur huty'),(22.6,88.,5.,.6,'Blacha')):
        x, d, z = miejsce(u,d)
        hale.block(x,d,z+h/2,w,2.4,h,m)
        siodło(Układ(hale,x,d,z),w,2.4,h,.4,'Papa',m,.1,.08)
        for i in range(round(w/.5)):
            hale.block(x-w/2+.3+i*.5,d-1.22,z+.55*h,.26,.04,.3*h,'Okno ciepłe' if i%3 else 'Szyba')
    lathe(hale,*miejsce(11.6,93.)[:2],[(miejsce(11.6,93.)[2]+a,b) for a,b in ((0.,.95),(2.,.95),(2.2,.6),(2.28,.05))],'Stal',20)
    bd.veil(hale,.24,0.,.1).draw('Valley • Hale huty',0,0,0)
    for i,(u,h,para) in enumerate(((9.35,4.2,3.4),(11.,4.9,0.),(13.6,5.6,4.4),(16.7,4.5,0.),(18.4,5.4,3.8),(20.6,4.2,3.))):
        x, d, z = miejsce(u,97.+i%2)
        bd.put(bd.chimney(h,r=.028*h,tone='c4b6a6'),f'Komin {i}',x,d,z,haze=.22,paint=True)
        if para:
            dym(f'Dym {i}',x,d,z+h,para,i+2,mouth=.09,lean=-1.1,wide=.27)
    for i,u in enumerate((19.3,21.2)):
        x, d, z = miejsce(u,101.)
        bd.put(bd.cooling_tower(2.6),f'Chłodnia {i}',x,d,z,haze=.26,paint=True)
        dym(f'Para {i}',x,d,z+2.5,3.,i+11,mouth=.62,lean=-.8,wide=.2)


surface('Mur huty','7c5247',.85,texture=('5c3b34',(1.2,1.2,1.2),.01))
huta()



# --- The miners' colony ---------------------------------------------------------------------------------------------------

group('14  •  Niwka')
ULICA = radians(-77.)                     # the rows run away from the viewer and turn their long sides to the evening sun
UX, UD = cos(ULICA), sin(ULICA)


def familok(p, x, d, n, mur='Cegła', dach='Dachówka ciemna', k=1., turn=ULICA, ganek=True):
    """A row for miners' families, two storeys of brick and n bays long. Its near gable stands at (x, d)."""
    a, l = .54, 1.85
    w = n*a
    c, s = cos(turn), sin(turn)
    x, d = x-c*w/2*k, d-s*w/2*k
    q = Układ(p,x,d,float(teren(x,d)),turn,k)
    h = 1.5
    q.block(0,0,.02,w+.06,l+.06,.36,'Granit')
    q.block(0,0,h/2,w,l,h,mur)
    siodło(q,w,l,h,.92,dach,mur,.1,.05)
    jasna = 'Cegła jasna' if mur != 'Cegła jasna' else 'Cegła ciemna'
    f = Ściana(q,0,w,l)
    f.block(0,0.,.86,w,.03,.055,jasna)
    f.block(0,0.,1.45,w,.05,.08,jasna)
    drzwi = [i for i in range(n) if i%5 == 2]
    for i in range(n):
        u = ((i+.5)/n-.5)*w
        if i in drzwi:
            f.block(u,0.,.4,.3,.03,.66,'Tynk biały')
            f.tafla([(u-.11,.1),(u+.11,.1),(u+.11,.66),(u-.11,.66)],.04,'Drewno')
            f.block(u,0.,.05,.36,.2,.1,'Kamień')
            if ganek:
                f.block(u,0.,.8,.42,.26,.045,dach)
        else:
            okno(f,u,.3,.22,.38,'Tynk biały',podział=k > .85)
        okno(f,u,.98,.22,.36,'Tynk biały',podział=k > .85)
    f = Ściana(q,1,w,l)
    f.block(0,0.,.86,l,.03,.055,jasna)
    f.block(0,0.,1.5,l,.035,.055,jasna)
    for u in (-.5,.5):
        okno(f,u,.3,.22,.38,'Tynk biały')
        okno(f,u,.98,.22,.36,'Tynk biały')
    okno(f,0.,1.66,.24,.36,'Tynk biały',krój='łuk')
    for i in range(max(2,round(n/4))):
        u = ((i+.5)/max(2,round(n/4))-.5)*w*.9
        q.block(u,0,h+.98,.3,.22,.5,mur)
        q.block(u,0,h+1.23,.36,.28,.05,'Granit')
        for e in (-.07,.07):
            q.vertical(u+e,0,h+1.24,h+1.36,.03,'Cegła jasna',n=6)
        if i%2 == 0 and k > .7:             # a dormer in the slope towards the sun
            g = Układ(q,u+.95,-.5*l+.3,h+.27)
            g.block(0,.2,.17,.44,.4,.36,mur)
            siodło(Układ(g,0,.3,0,pi/2),.66,.44,.35,.2,'Łupek' if dach == 'Łupek' else 'Dachówka gładka',mur,.05,.03)
            okno(Ściana(g,0,.44,0.),0.,.06,.2,.24,'Tynk biały')
    return q


def szopa(p, x, d, n, k=1., turn=ULICA):
    """A line of brick sheds with a tarred roof, behind the gardens."""
    w = n*.42
    x, d = x-cos(turn)*w/2*k, d-sin(turn)*w/2*k
    q = Układ(p,x,d,float(teren(x,d)),turn,k)
    q.block(0,0,.25,w,.7,.6,'Cegła ciemna')
    q.face([(-w/2-.05,-.42,.55),(w/2+.05,-.42,.55),(w/2+.05,.42,.7),(-w/2-.05,.42,.7)],'Papa')
    f = Ściana(q,0,w,.7)
    for i in range(n):
        u = ((i+.5)/n-.5)*w
        f.tafla([(u-.11,.02),(u+.11,.02),(u+.11,.44),(u-.11,.44)],.012,los.choice(('Drewno','Drewno stare','Wagon zieleń')))


bliskie, dalsze = city_parts(), city_parts()
domy = []                                 # near gable, bays, brick, roof
for i,(x,d,n,mur,dach) in enumerate((
        (-4.9,13.9,10,'Cegła','Dachówka ciemna'), (-1.35,14.2,15,'Cegła jasna','Dachówka stara'), (3.05,14.,15,'Cegła','Łupek'), (7.1,14.6,14,'Cegła ciemna','Dachówka'),
        (11.3,16.8,14,'Cegła','Dachówka ciemna'), (15.7,19.6,13,'Cegła jasna','Dachówka stara'), (20.4,22.,12,'Cegła','Łupek'), (25.4,24.,12,'Cegła ciemna','Dachówka'),
        (-6.3,22.5,9,'Cegła ciemna','Dachówka'), (-3.6,24.4,15,'Cegła','Łupek'), (.2,24.6,11,'Cegła ciemna','Dachówka ciemna'),
        (8.9,26.,13,'Cegła','Dachówka ciemna'), (13.4,28.2,11,'Cegła','Łupek'), (18.2,30.6,11,'Cegła ciemna','Dachówka stara'), (23.2,32.6,11,'Cegła jasna','Dachówka ciemna'))):
    k = float(skala(d+4.))*1.08
    familok(bliskie if i < 8 else dalsze,x,d,n,mur,dach,k)
    domy.append((x,d,n*.54*k,k))
for x,d,n in ((1.25,17.,0),(5.35,16.4,9),(9.5,17.6,9),(13.9,20.,8),(18.4,22.6,8)):
    if n:
        szopa(bliskie,x,d,n,float(skala(d)))
bliskie.draw('Familoki',0,0,0)
bd.veil(dalsze,.08,0.,.05).draw('Familoki dalsze',0,0,0)


def przy_domu(x, d, luz=.4):
    """True close to one of the rows."""
    for a,b,w,k in domy:
        u, v = (x-a)*UX+(d-b)*UD, -(x-a)*UD+(d-b)*UX
        if -w-luz < u < luz and abs(v) < .95*k+luz:
            return True
    return False


# --- Paths ----------------------------------------------------------------------------------------------------------------

group('15  •  Ścieżki')
ALEJE = dict(środek=[(.75,-2.9),(1.12,-1.2),(.75,1.6),(.2,5.),(.65,9.),(.95,12.4),(.35,15.6),(-1.9,25.4),(-4.3,36.)],
             lewa=[(-.9,-2.7),(-1.75,-.4),(-3.05,3.),(-5.3,7.2),(-6.75,11.4),(-7.2,14.6)],
             prawa=[(1.05,-2.3),(2.1,.2),(3.9,3.4),(7.,7.2),(11.4,11.2),(16.6,14.8),(23.,17.9),(31.,20.6),(44.,23.4)],
             łącznik=[(.3,5.4),(2.4,5.),(4.7,4.3)],
             myslowice=[(-12.,-90.),(-9.4,-72.),(-8.1,-58.),(-7.9,-46.),(-8.8,-37.),(-12.,-31.),(-15.6,-26.),(-17.,-20.6),(-15.6,-13.),(-13.6,-6.),(-13.8,1.),(-15.6,8.),(-16.,12.9)],
             ulica=[(-7.4,12.5),(-5.,12.6),(0.,12.7),(4.,12.8),(7.4,13.3),(11.4,15.4),(15.8,18.2),(20.4,20.6),(25.6,22.5),(33.,24.2),(44.,26.)],
             zabrzeg=[(-47.,12.4),(-34.,12.9),(-24.,13.),(-18.,12.9),(-14.7,13.2)],
             łęg=[(13.,-90.),(10.6,-74.),(8.9,-60.),(8.2,-48.),(9.4,-38.),(14.,-34.),(22.,-34.6),(34.,-37.),(52.,-39.)])
SZEROKO = dict(środek=.42,lewa=.24,prawa=.27,łącznik=.22,myslowice=.33,łęg=.27,ulica=.72,zabrzeg=.86)
drogi = {k: bd._walk(v,.35) for k,v in ALEJE.items()}
def pas(name, way, w, lift, m):
    """A strip along a way, w to either side of its middle."""
    vs = []
    for i,(x,d,u,v) in enumerate(way):
        size = float(skala(d))
        for o in (-w-.05,-w,0.,w,w+.05):
            a, b = x-v*o*size, d+u*o*size
            vs.append(xyz(a,b,float(teren(a,b))+(lift if abs(o) <= w else -.05)))
    mesh(name,vs,[(i*5+j,(i+1)*5+j,(i+1)*5+j+1,i*5+j+1)[::-1] for i in range(len(way)-1) for j in range(4)],m)


for k,way in drogi.items():
    if k in ('ulica','zabrzeg'):              # pavement, kerb and carriageway
        pas('Road bed',way,SZEROKO[k],.05,'Beton')
        pas('Road bed',way,SZEROKO[k]-.22,.068,'Asfalt')
    else:
        pas('Towpath',way,SZEROKO[k],.034,'Szuter' if k in ('środek','lewa','prawa','łącznik') else 'Żwir')


def przy_drodze(x, d, luz=.5):
    return any(bd._apart([q[:2] for q in way[::3]],x,d)[0] < SZEROKO[k]*float(skala(d))+luz for k,way in drogi.items())


# The paved court round the memorial joins the steps with the park.
lathe(b := city_parts(),*POMNIK,[(teren(*POMNIK)-.5,1.32),(teren(*POMNIK)+.045,1.32)],'Kamień',36)
lathe(b,*POMNIK,[(teren(*POMNIK)-.4,1.2),(teren(*POMNIK)+.062,1.2)],'Żwir',36)
b.draw('Placyk',0,0,0)


# --- Trees, reeds and grass -----------------------------------------------------------------------------------------------

group('16  •  Łęgi i park')
liście = Batch([foliage('Liść '+h,h) for h in
                ('2c4727','3d5f2c','557c35','74964a','9bb155','4c6e45','7a9a58','a0b166','c0c47e','35592f','66893d','a89a4d','cbb05c','8fae5a')])
for m in liście.palette:
    bd._fade(m,MGŁA,.1)
gałęzie, ogród = city_parts(), Random(1914)
lipa, topola_, wierzba_, dąb, krzak, trzcina, brzoza_ = (0,1,2,3), (1,9,2,3), (5,6,7,8), (0,1,9,10), (2,3,4,7), (6,7,10,3,11,12), (2,3,13,4)


def kiść(p, r, h, barwy, n, liść=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+ogród.uniform(-.4,.4), ogród.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        end = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(end,1.08-liść)
        mid, t = base.lerp(end,.52)+up*.1*h*liść, side*r*liść*ogród.uniform(.2,.33)
        liście.face([base,mid-t,end,mid+t],ogród.choice(barwy[1:] if u > .15 else barwy[:2]))
        for _ in range(3):
            q = p.lerp(end,ogród.uniform(.35,1.05))
            e = q+(out*.3+side*ogród.choice((-.42,.42))+up*ogród.uniform(-.3,.24))*r*liść
            w = (e-q).cross(up).normalized()*r*liść*ogród.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*liść
            liście.face([q,m-w,e,m+w],ogród.choice(barwy[1:] if u > -.1 else barwy[:2]))


def drzewo(x, d, h, spread=1., barwy=lipa, pędy=20, n=9, liść=.86, z=None):
    z = float(teren(x,d)) if z is None else z
    span = TreeSpan(x,d,z,liście,gałęzie)
    gałęzie.tube((x,d,z-.12),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(pędy):
        t, a = (j+.5)/pędy, 2.4*j+ogród.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%3 == 0:
            gałęzie.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*ogród.uniform(.16,.2)*(18/pędy)**.36
        kiść(xyz(*c),k*spread,k,barwy,n,liść)
    span.finish()


def topola(x, d, h):
    z = float(teren(x,d))
    span = TreeSpan(x,d,z,liście,gałęzie)
    gałęzie.tube((x,d,z-.12),(x,d,z+.8*h),.02*h,'Bark',.004*h,5)
    for j in range(38):
        t, a = (j+.5)/38, 2.4*j
        w = h*.085*min(1.,3.4*(t+.08))*(1.08-t)**.55
        kiść(xyz(x+w*cos(a),d+w*sin(a),z+h*(.09+.85*t)),h*.07*(1.15-.6*t),h*.09,topola_,6)
    span.finish()


def brzoza(x, d, z, h, k=.7):
    """A birch, slender and light, with a white stem."""
    span = TreeSpan(x,d,z,liście,gałęzie)
    gałęzie.tube((x,d,z-.1),(x,d,z+.85*h),.02*h,'Biel',.005*h,5)
    for j in range(15):
        t, a = (j+.5)/15, 2.4*j+ogród.uniform(-.3,.3)
        w = h*.2*sin(pi*(.18+.74*t))
        kiść(xyz(x+w*cos(a),d+w*sin(a),z+h*(.3+.64*t)),h*.17,h*.15,brzoza_,round(8*k),1.)
    span.finish()


def wierzba(x, d, h, lean=0., n=62):
    """A willow whose n strands hang almost to the ground."""
    z = float(teren(x,d))
    span = TreeSpan(x,d,z,liście,gałęzie)
    X, D = x+lean*h*.5, d+.06*h
    gałęzie.tube((x,d,z-.12),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(28):
        a, w = 2.4*j, h*.36*sqrt((j+.5)/28)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-1.*(w/h)**1.6)
        if j%2:
            gałęzie.tube((X,D,z+.46*h),c,.012*h,'Bark',.004*h,4)
        kiść(xyz(*c),.12*h,.1*h,wierzba_,12 if n > 99 else 7,.8)
    g = 1.+.5*(n < 99)
    for j in range(n):
        a, w = 2.4*j+ogród.uniform(-.2,.2), h*(.16+.31*sqrt(ogród.random()))
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.92-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        barwa = ogród.choice(wierzba_)
        for i in range(ogród.randint(5,10)):
            e = q-up*.056*h+out*ogród.uniform(-.004,.014)*h+side*ogród.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.03*h*g-up*.03*h
                liście.face([q,q.lerp(t,.5)-out*.01*h*g-side*.004*h,t,q.lerp(t,.5)+out*.01*h*g+side*.004*h],barwa if i%3 else ogród.choice(wierzba_))
            q = e
    span.finish()


def ogłowiona(x, d, h):
    """A pollard willow: a thick short trunk with a shock of rods."""
    z = float(teren(x,d))
    span = TreeSpan(x,d,z,liście,gałęzie)
    gałęzie.tube((x,d,z-.12),(x+.04*h,d,z+.3*h),.075*h,'Bark',.058*h,8)
    gałęzie.tube((x+.04*h,d,z+.3*h),(x+.02*h,d,z+.45*h),.058*h,'Bark',.095*h,8)
    for j in range(30):
        a, t = 2.4*j, sqrt((j+.5)/30)
        root = xyz(x+.02*h+.07*h*cos(a),d+.07*h*sin(a),z+.44*h)
        end = xyz(x+.02*h+.44*h*t*cos(a),d+.44*h*t*sin(a),z+h*(1.-.36*t*t))
        if j%2 == 0:
            gałęzie.tube((x+.02*h+.06*h*cos(a),d+.06*h*sin(a),z+.44*h),(x+.02*h+.36*h*t*cos(a),d+.36*h*t*sin(a),z+h*(.86-.3*t*t)),.012*h,'Bark',.005*h,4)
        for s in (.45,.7,.95):
            kiść(root.lerp(end,s),.085*h,.1*h,wierzba_,5,1.)
    span.finish()


def krzew(x, d, r, barwy=None, z=None):
    z = float(teren(x,d))-.02 if z is None else z
    span = TreeSpan(x,d,z,liście,gałęzie)
    barwy = barwy or ogród.choice((lipa,wierzba_,krzak))
    for j in range(11):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/11)
        kiść(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*ogród.uniform(.7,1.)),.44*r,.38*r,barwy,9,.85)
    span.finish()


def posadź(name='Crown clusters'):
    """Hand over what has been planted so far."""
    global gałęzie
    gałęzie.draw(name+' • gałęzie',0,0,0)
    gałęzie = city_parts()
    liście.flush(name)['breeze'] = .34


# The park on the point: the middle stays open, so that the memorial, the street and the domes line up.
for x,d,h,kind in ((-2.3,1.7,2.3,'l'),(-3.7,5.6,2.5,'l'),(-2.2,5.,2.2,'b'),(-1.7,8.4,2.2,'l'),(-4.2,8.8,2.6,'d'),(-3.,11.2,2.2,'l'),(-5.6,11.8,2.2,'w'),(8.6,8.3,2.2,'b'),(2.6,7.3,2.5,'l'),(8.3,10.8,2.3,'d'),
                   (4.3,10.6,2.3,'l'),(6.7,10.8,2.5,'l'),(11.2,13.,2.1,'b'),(9.7,12.6,2.3,'l'),(1.9,10.9,2.,'l')):
    k = float(skala(d))
    if kind == 'b':
        brzoza(x,d,float(teren(x,d)),h*1.12*k,1.2)
    elif kind == 'w':
        wierzba(x,d,h*k)
    elif kind:
        drzewo(x,d,h*k,1.12,dąb if kind == 'd' else lipa,22,9)
for x,d,r in ((-2.55,-.9,.26),(-2.75,-.1,.3),(2.55,.9,.28),(-3.9,3.3,.34),(4.9,4.3,.34),(-1.3,3.4,.3),(3.3,2.9,.26),(1.9,-.3,.22),(-6.1,9.2,.36),(8.6,9.4,.36)):
    krzew(x,d,r*float(skala(d)))
posadź()
# Both valleys: willows, alders and poplars along the water, thicker on the Prussian bank.
sadzonki = []
def wolne(x, d, luz):
    return all(hypot(x-a,d-b) > luz+c for a,b,c in sadzonki) and not przy_drodze(x,d,.35) and not przy_domu(x,d,.55) and halda(x,d) <= 0.


def rząd(rzeka, strona_, d0, d1, ile, h, o=(.5,2.2), rodzaj='lwwd'):
    """Scatter trees along one side of a river."""
    p = rzeka.p
    dobre = [i for i in range(len(p)) if d0 < p[i,1] < d1]
    for _ in range(ile*9):
        if ile <= 0:
            return
        i = ogród.choice(dobre)
        (x, d), (u, v) = p[i], rzeka.t[i]
        off = (float(rzeka.pół(d))+ogród.uniform(*o)*float(skala(d)))*strona_
        x, d = x-v*off, d+u*off
        k = float(skala(d))
        H = h*k*ogród.uniform(.75,1.2)
        if brzeg(x,d) < .45*k or not wolne(x,d,.33*H) or w_mieście(x,d) or abs(x*lens.scale(d)) > 26. or hypot(x-MOST[0],d-MOST[1]) < 5.:
            continue
        kind = ogród.choice(rodzaj)
        sadzonki.append((x,d,.33*H))
        ile -= 1
        if kind == 'w':
            wierzba(x,d,H*1.05)
        elif kind == 't':
            topola(x,d,H*1.6)
        elif kind == 'k':
            krzew(x,d,.24*H)
        else:
            drzewo(x,d,H,1.15,dąb if kind == 'd' else lipa,16,8,.95)


rząd(czarna,1,-6.,12.,8,2.5,(2.6,6.),'lwdl')
rząd(czarna,1,-8.,12.,6,1.7,(.45,.9),'k')
rząd(czarna,1,13.,46.,9,2.5,(.4,2.),'lwdt')
rząd(czarna,-1,12.,40.,8,2.2,(.4,1.2),'lwd')
posadź()
rząd(biała,-1,6.,12.,4,2.4,(.6,4.),'lwd')
rząd(biała,-1,-8.,8.,6,1.7,(.5,1.2),'k')
rząd(biała,-1,12.,23.,12,2.6,(.5,5.5),'lwdtk')
rząd(biała,1,8.,23.,11,2.2,(.5,1.6),'lwdk')
posadź()
# Birches have settled on the spoil heap.
for _ in range(700):
    x, d = ogród.uniform(7.,20.6), ogród.uniform(41.,55.)
    s = float(halda(x,d))/3.3
    if (.06 < s < .2 or .27 < s < .5 or .62 < s < .9) and len(sadzonki) < 330 and all(hypot(x-a,d-b) > .55 for a,b,_ in sadzonki) and ogród.random() < .35:
        sadzonki.append((x,d,.2))
        z = float(poziom(d)+halda(x,d))-.14
        brzoza(x,d,z,ogród.uniform(.7,1.25),.6) if ogród.random() < .6 else krzew(x,d,ogród.uniform(.2,.34),brzoza_,z)
posadź('Crown clusters • hałda')
# The gardens and the street of the colony.
for x,d,h in ((1.95,16.4,1.5),(1.2,20.6,1.5),(-3.1,17.4,1.4),(-3.7,20.6,1.3),(5.,20.6,1.4),(9.,22.,1.4),(13.1,24.2,1.4),(17.6,26.8,1.3),(.2,23.,1.4),(-1.6,30.,1.3),(-6.6,17.4,1.5),(2.7,30.2,1.2),(6.9,31.4,1.3),(11.2,33.4,1.3),(16.,35.4,1.3),
              (4.5,25.6,1.4),(6.2,28.,1.3),(3.3,30.4,1.1),(5.2,33.,1.1),(7.4,33.4,1.2)):         # the park of Sielec castle
    drzewo(x,d,h,1.15,ogród.choice((lipa,krzak,dąb)),12,7,1.)
posadź()
# The foreground: weeping willows over the water, pollards along the path.
for x,d,h,kind in ((-7.1,-61.5,4.6,'w'),(8.3,-67.5,4.2,'w'),(-15.6,-44.,4.4,'w'),(16.6,-52.,5.,'w'),(12.6,-19.6,3.4,'w'),(-10.4,-15.4,3.,'w'),
                   (-9.6,-49.,2.5,'o'),(-9.9,-43.4,2.4,'o'),(-10.4,-55.,2.7,'o'),(-11.2,-61.6,2.8,'o'),(-12.6,-68.,2.9,'o'),(10.3,-42.6,2.4,'o'),(10.5,-50.,2.6,'o'),(11.8,-58.,2.7,'o'),
                   (18.8,-24.4,3.6,'d'),(21.4,-22.6,3.2,'d'),(-20.6,-33.,3.8,'d'),(-18.6,-31.4,3.,'d'),(20.,-63.,4.2,'d'),(-17.6,-60.,4.4,'d'),(17.,-13.,2.8,'d'),(-19.6,-8.6,2.8,'d'),(-17.8,-6.,2.5,'d')):
    if kind == 'w':
        wierzba(x,d,h,.05 if x < 0 else -.05,130)
    elif kind == 'o':
        ogłowiona(x,d,h)
    else:
        drzewo(x,d,h,1.18,dąb,34,12,.78)
for x,d,r in ((-6.1,-66.,.5),(7.4,-62.,.5),(-13.6,-37.,.55),(14.4,-45.6,.6),(-6.,-33.6,.42),(6.6,-34.4,.46),(8.4,-20.4,.46),(-8.6,-19.6,.42),(9.4,-15.6,.4),(-16.8,-49.,.6),(18.4,-41.,.6),(-7.,-14.,.36),(6.6,-13.2,.36)):
    krzew(x,d,r)
for i in range(46):                        # brambles and sloe along the railway and in the corners
    x, d = ((ogród.uniform(-21.,-9.8),ogród.uniform(-26.5,-20.)) if i < 12 else (ogród.uniform(9.,22.),ogród.uniform(-35.5,-31.2)) if i < 22 else
            (ogród.uniform(-17.,-10.6),ogród.uniform(-80.,-56.)) if i < 34 else (ogród.uniform(10.5,17.),ogród.uniform(-80.,-60.)))
    x0, d0, _ = na_torze(float(np.interp(x,tor[:,0],_s)))
    if abs(d-d0) > 1.9 and not przy_drodze(x,d,.55) and brzeg(x,d) > .6:
        krzew(x,d,ogród.uniform(.28,.55),ogród.choice((lipa,krzak,wierzba_,dąb)))
posadź()


def kępa(x, d, z, h=.7, n=12):
    """A clump of reeds with brown heads."""
    for _ in range(n):
        a, b, k = x+ogród.uniform(-.3,.3), d+ogród.uniform(-.26,.26), h*ogród.uniform(.6,1.15)
        root = xyz(a,b,z-.08)
        bend, w = xyz(ogród.uniform(-.06,.2)*k,ogród.uniform(-.1,.1)*k,0), xyz(1,ogród.uniform(-.6,.6),0)*.022
        liście.face([root-w,root+w,root+up*k+bend],ogród.choice(trzcina[:4]))
        if ogród.random() < .4:
            top = root+up*(k+.08)+bend
            liście.face([top-w*.9,top+w*.9,top+up*.15+w*.4,top+up*.15-w*.4],ogród.choice((11,12)))


def źdźbła(x, d, h, n=6):
    z = float(teren(x,d))
    for _ in range(n):
        a, b, k = x+ogród.uniform(-.16,.16), d+ogród.uniform(-.12,.12), h*ogród.uniform(.55,1.2)
        root, w = xyz(a,b,z-.03), xyz(1,ogród.uniform(-.7,.7),0)*.018
        liście.face([root-w,root+w,root+up*k+xyz(ogród.uniform(-.1,.12),0,0)],ogród.choice((1,2,3,4,10,11)))


for _ in range(420):
    rzeka = ogród.choice((przemsza,przemsza,przemsza,czarna,biała))
    i = ogród.randrange(len(rzeka.p))
    (x, d), (u, v) = rzeka.p[i], rzeka.t[i]
    k = float(skala(d))
    off = (float(rzeka.pół(d))+ogród.uniform(-.35,.15)*k)*ogród.choice((-1,1))
    x, d = x-v*off, d+u*off
    if d > 24. or abs(brzeg(x,d)) > .5 or hypot(x-CYPEL[0],d-CYPEL[1]) < (4.6 if d < -5. else 3.4) or sin(.9*x+.63*d) < -.1 or abs(x*lens.scale(d)) > 25.:
        continue
    kępa(x,d,max(float(lustro(d)),float(teren(x,d))),.62*k)
for d0,d1,s in ((-52.,-43.,1),(-61.,-54.5,-1),(-20.,-15.,-1),(-22.,-18.,1)):      # beds of reed
    dobre = [i for i in range(len(przemsza.p)) if d0 < przemsza.p[i,1] < d1]
    for _ in range(20):
        i = ogród.choice(dobre)
        (x, d), (u, v) = przemsza.p[i], przemsza.t[i]
        off = (float(przemsza.pół(d))+ogród.uniform(-.7,.25))*s
        x, d = x-v*off, d+u*off
        if hypot(x-CYPEL[0],d-CYPEL[1]) > 5.:
            kępa(x,d,max(float(lustro(d)),float(teren(x,d))),.72,14)
i = 0
while i < 2600:
    x, d = ogród.uniform(-19.,19.), ogród.choice((ogród.uniform(-74.,-30.),ogród.uniform(-74.,-44.),ogród.uniform(-30.,2.)))
    b = brzeg(x,d)
    if b < .35 or abs(x*lens.scale(d)) > 25. or ogród.random() > .34+.7*exp(-b/1.3):
        continue
    i += 1
    if not przy_drodze(x,d,.12) and hypot(x-POMNIK[0],d-POMNIK[1]) > 1.6 and abs((x-MOST[0])*sin(-OŚ)+(d-MOST[1])*cos(OŚ)) > 1.6:
        źdźbła(x,d,.22 if i%5 else .34)
liście.flush('Crown clusters • trzciny i trawy')['breeze'] = .3
kwiaty = Batch([foliage('Kwiat '+h,h) for h in ('d9452f','f3c936','f8f1e2','8f6bb0','5d86c4','e88fb0')])
for i in range(620):
    x, d = ogród.uniform(-17.,17.), ogród.uniform(-73.,-30.)
    if brzeg(x,d) < .5 or przy_drodze(x,d,.1) or sin(.5*x+1.)*sin(.37*d) < -.25:
        continue
    barwa = ogród.choice((0,0,1,1,2,2,4,3))
    for _ in range(8):
        a, b = x+ogród.uniform(-.34,.34), d+ogród.uniform(-.24,.24)
        q, r = xyz(a,b,float(teren(a,b))+ogród.uniform(.08,.24)), ogród.uniform(.028,.045)
        for k in range(3):
            c = pi*k/3
            kwiaty.face([q+xyz(cos(c)*e*r,sin(c)*e*r,f*r) for e,f in ((-1,0),(0,-.7),(1,0),(0,.7))],barwa)
for i in range(90):                       # a ring of flowers round the memorial
    a, r0 = tau*i/90, 1.02+.08*(i%2)
    x, d = POMNIK[0]+r0*cos(a), POMNIK[1]+r0*sin(a)
    if abs(a-4.71) < .5:
        continue
    q = xyz(x,d,float(teren(*POMNIK))+.13)
    for k in range(3):
        c = pi*k/3
        kwiaty.face([q+xyz(cos(c)*e*.055,sin(c)*e*.055,f*.05) for e,f in ((-1,0),(0,-.7),(1,0),(0,.7))],(0,2,0,5)[i//2%4])
kwiaty.flush('Quayside planting • łąka')['breeze'] = .2


# --- Allotments, meadows and animals --------------------------------------------------------------------------------------

group('17  •  Ogródki i łąki')
def na_ziemi(q, u, v):
    """The height of the ground under a point of a local frame, in its own units."""
    x, d, z = q.punkt(u,v,0.)
    return (float(teren(x,d))-z)/q.k


def działka(p, x, d, turn, w, l, i):
    """An allotment: fence, shed, fruit trees, beds, a barrel for rain."""
    q = Układ(p,x,d,float(teren(x,d)),turn)
    for a,b,n in (((-w/2,-l/2),(w/2,-l/2),4),((w/2,-l/2),(w/2,l/2),4),((w/2,l/2),(-w/2,l/2),4),((-w/2,l/2),(-w/2,-l/2),4)):
        prev = None
        for j in range(n+1):
            u, v = a[0]+(b[0]-a[0])*j/n, a[1]+(b[1]-a[1])*j/n
            h = na_ziemi(q,u,v)
            if j < n:
                q.block(u,v,h+.13,.035,.035,.34,'Drewno stare')
            for t in (.12,.24):
                if prev:
                    q.tube((prev[0],prev[1],prev[2]+t),(u,v,h+t),.012,'Drewno',n=3)
            prev = u, v, h
    s = (-1,1)[i%2]
    t = (.5,-.45,.1,.55,-.3)[i%5]
    h = na_ziemi(q,s*.62,t)
    g = Układ(q,s*.62,t,h,(0.,.05,pi/2,0.)[i%4])
    barwa = ('Drewno','Wanilia','Wagon zieleń','Tynk żółty','Drewno stare')[i%5]
    g.block(0,0,.22,.8,.6,.62,barwa)
    siodło(g,.8,.6,.52,.26,('Papa','Dachówka gładka','Papa')[i%3],barwa,.07,.03)
    f = Ściana(g,0,.8,.6)
    f.tafla([(-.3,.02),(-.12,.02),(-.12,.4),(-.3,.4)],.01,'Tynk biały')
    okno(f,.16,.18,.22,.18,'Tynk biały')
    lathe(q,s*.02,.72,[(na_ziemi(q,s*.02,.72)-.05,.07),(na_ziemi(q,s*.02,.72)+.2,.08)],('Lakier','Rdza')[i%2],8)
    for j in range(3):                      # beds with rows of green
        u0 = -s*(.2+.34*j)
        for t in range(6):
            v = -.95+.26*t
            X, D, _ = q.punkt(u0,v,0.)
            c = xyz(X,D,float(teren(X,D))+.05)
            for e in range(4):
                a = pi*e/4+ogród.random()
                r = xyz(cos(a),sin(a),0)*ogród.uniform(.07,.11)
                liście.face([c-r,c-r*.4+up*.09,c+r,c+r*.4-up*.05],ogród.choice(((2,3,4),(5,6,3),(9,10,2))[(i+j)%3]))
            if (i+j)%4 == 0:
                for e in range(3):
                    kwiat.append((X+ogród.uniform(-.07,.07),D+ogród.uniform(-.05,.05),float(teren(X,D))+ogród.uniform(.14,.2),(1,0,5,3)[i%4]))
    X, D, _ = q.punkt(-s*.75,.62,0.)
    drzewo(X,D,ogród.uniform(1.15,1.5),1.25,ogród.choice((lipa,krzak,dąb)),10,6,1.)


kwiat, p = [], city_parts()
for i in range(12):
    a, b = -.3, (i%4, i//4)
    u, v = 3.05*b[0]+(0.,1.25,.3)[b[1]], 3.3*b[1]
    działka(p,14.2+u*cos(a)-v*sin(a),-7.9+u*sin(a)+v*cos(a),a,2.65,2.4,i)
p.draw('Ogródki działkowe',0,0,0)
posadź('Crown clusters • ogródki')


def snop(p, x, d, turn, r=.36):
    """A round bale of hay."""
    z = float(teren(x,d))+r-.02
    c, s = cos(turn), sin(turn)
    ring = lambda o, k: [(x+c*o-s*k*r*cos(tau*j/14),d+s*o+c*k*r*cos(tau*j/14),z+k*r*sin(tau*j/14)) for j in range(14)]
    rings(p,[ring(-.33,.55),ring(-.32,.96),ring(-.24,1.),ring(.24,1.),ring(.32,.96),ring(.33,.55)],'Siano')


def krowa(p, x, d, turn, łaty, pasie, k=1.):
    q = Układ(p,x,d,float(teren(x,d)),turn,k)
    m, n = ('f3efe6','2b2928') if łaty else ('8a5236','6d3f29')
    rings(q,[[(u,b*cos(j*pi/4),z+c*sin(j*pi/4)) for j in range(8)] for u,b,c,z in ((-.42,.05,.1,.52),(-.38,.14,.16,.48),(-.05,.17,.19,.46),(.26,.14,.17,.48),(.36,.07,.1,.53))],m)
    if łaty:
        rings(q,[[(u,b*cos(j*pi/4),z+c*sin(j*pi/4)) for j in range(8)] for u,b,c,z in ((-.2,.171,.187,.468),(-.02,.182,.202,.46),(.1,.173,.192,.467))],n)
    for u,v in ((-.3,.09),(-.3,-.09),(.24,.09),(.24,-.09)):
        q.tube((u,v,.4),(u,v,-.02),.035,m,.025,n=5)
    a, b = ((.32,0,.52),(.56,0,.2)) if pasie else ((.32,0,.54),(.54,0,.7))
    q.tube(a,b,.09,n if łaty else m,.055,6)
    q.tube(b,(b[0]+.13,0,b[2]-(.08 if pasie else .05)),.06,m,.045,6)
    q.tube((-.42,0,.58),(-.46,0,.2),.012,n,n=4)


def ptak(p, x, d, z, turn, k=1., lijf='f6f4ee', skrzydło='9aa3aa', dziób='e2a63a', szyja=0., nogi=0.):
    """A gull or duck at rest, a swan, stork or heron with a long neck, on legs if it stands."""
    q = Układ(p,x,d,z+nogi*k,turn,k)
    rings(q,[[(u+a*cos(j*pi/3),b*sin(j*pi/3),h) for j in range(6)] for u,a,b,h in ((0.,.05,.03,.0),(0.,.12,.055,.03),(-.01,.11,.055,.08),(-.03,.04,.025,.11))],lijf)
    q.tube((-.03,0,.08),(-.18,0,.07),.035,skrzydło,.006,n=5)
    q.tube((.08,0,.05),(.12,0,.12+szyja),.022,lijf,.018,n=5)
    lathe(q,.125,0,[(.1+szyja,.012),(.13+szyja,.028),(.16+szyja,.024),(.18+szyja,.006)],lijf,6)
    q.tube((.145,0,.14+szyja),(.19+.3*nogi,0,.125+szyja),.011,dziób,.003,n=4)
    if nogi:
        for v in (-.02,.02):
            q.tube((0,v,.02),(.01,v,-nogi-.02),.008,dziób,n=3)


def mewa(p, x, d, z, turn, k=1.):
    """A gull in the air."""
    q = Układ(p,x,d,z,turn,k)
    q.tube((-.13,0,0),(.12,0,.01),.03,'f6f4ee',.018,n=6)
    for s in (-1,1):
        for v in (((.05,.02,.02),(-.05,.02,.02),(-.04,.2,.09),(.06,.2,.09)),((.06,.2,.09),(-.04,.2,.09),(-.08,.42,.05),(-.03,.42,.05))):
            v = [(u,s*w,h) for u,w,h in v]
            q.face(v,'d9dee2')
            q.face(v[::-1],'d9dee2')


surface('Siano','d8b865',.9,texture=('a98842',(3.,3.,7.),.02))
p, r = city_parts(), Random(77)
for x,d,a in ((15.,-19.4,.3),(17.4,-17.6,.9),(13.6,-16.6,1.3),(20.6,-18.4,.5),(22.4,-16.,1.1),(-18.4,-19.6,.4),(-20.6,-17.4,1.),(-17.2,-14.8,.8),(-15.6,-1.9,.2),(-18.8,2.6,.9),(-21.8,-1.,.5),(-11.6,3.4,1.2)):
    snop(p,x,d,a)
for x,d,a,b,c in ((16.2,-45.,2.6,1,1),(18.6,-48.4,.4,1,0),(14.6,-50.6,2.9,0,1),(19.8,-43.6,3.3,1,1),(-19.4,-52.4,.5,1,1),(-17.4,-55.6,2.7,0,1),(-21.4,-57.6,.2,1,0),(-15.6,-52.8,-.3,1,1)):
    krowa(p,x,d,a,b,c,1.12)
for x,d,a in ((-13.9,-40.4,-.4),(-12.9,-41.6,.5),(12.8,-62.4,2.6)):
    ptak(p,x,d,float(teren(x,d)),a,1.7,'f6f4ee','2b2928','d8512f',.12,.2)
p.draw('Siano i bydło',0,0,0)


# --- Along the water ------------------------------------------------------------------------------------------------------

group('18  •  Nad wodą')
kleding = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
włosy = ('49342a','322a23','c9a279')


def na_brzegu(rzeka, d, s, o=.45):
    """A place o metres from the water, on the side s (-1 right, 1 left of the course), with the direction of the water."""
    i = int(np.argmin(np.abs(rzeka.p[:,1]-d)))
    (x, d), (u, v) = rzeka.p[i], rzeka.t[i]
    w = (float(rzeka.pół(d))+o*float(skala(d)))*s
    return x-v*w, d+u*w, atan2(-u*s,v*s)


def wędkarz(p, x, d, turn, kurtka, parasol=False, stoi=False, z=None):
    """An angler with a long rod, on a folding stool or on his feet."""
    q = Układ(p,x,d,float(teren(x,d)) if z is None else z,turn,float(skala(d))*1.05)
    if stoi:
        for v in (-.03,.03):
            q.tube((0,v,.18),(0,v*1.2,-.02),.026,'443b3a',n=4)
        t = 0.
    else:
        q.vertical(-.01,0,-.04,.17,.055,'443b3a',n=6)
        q.tube((0,.03,.17),(.17,.03,.16),.028,'443b3a',n=4)
        q.tube((.17,.03,.17),(.18,.03,-.02),.022,'443b3a',n=4)
        t = .0
    q.vertical(0,0,.17+t,.34,.055,kurtka,.06,n=7)
    q.tube((.02,0,.3),(.15,0,.25),.02,kurtka,n=4)
    lathe(q,0,0,[(.34,.02),(.37,.043),(.42,.043),(.45,.058),(.47,.012)],los.choice(('a98b5c','4f6a4c','c9503f')),7)
    q.tube((.1,0,.23),(1.45,0,.82),.01,'Drewno stare',.004,n=3)
    q.block(-.2,.14,.05,.14,.1,.14,los.choice(('3f6a8f','c9503f')))
    if parasol:
        q.tube((-.16,-.06,-.05),(-.1,-.03,.82),.011,'Stal',n=4)
        lathe(q,-.1,-.03,[(.62,.46),(.76,.3),(.86,.02)],parasol,10,caps=False)
        lathe(q,-.1,-.03,[(.86,.018),(.755,.295),(.615,.455)],parasol,10,caps=False)


def kajak(p, x, d, a, kolor, ludzie=1, z=None, k=None):
    """A kayak, on the water with a wake or lying on the bank."""
    płynie = z is None
    k = k or float(skala(d))*1.05
    q = Układ(p,x,d,float(lustro(d)) if płynie else z,a,k)
    L = 1.3+.35*(ludzie > 1)
    rings(q,[[(u*L,v*b,h) for v,h in ((-1.,.08),(-.6,-.02),(.6,-.02),(1.,.08),(0.,.115))] for u,b in ((-.5,.008),(-.31,.08),(0.,.115),(.31,.08),(.5,.008))],kolor)
    for u in ((0.,) if ludzie < 2 else (-.27,.27)):
        q.face([(u+.15*cos(tau*i/8),.066*sin(tau*i/8),.119) for i in range(8)],'Mrok')
        if ludzie:
            q.vertical(u,0,.07,.25,.05,('d9562f','e9b53c')[int(u*10)%2],.06,n=6)
            q.vertical(u,0,.25,.35,.036,'d9a27c',.04,n=6)
            q.vertical(u,0,.33,.38,.044,los.choice(włosy),.024,n=6)
            q.tube((u+.09,-.4,.07 if u >= 0 else .3),(u+.07,.4,.36 if u >= 0 else .09),.011,'Drewno',n=4)
            q.tube((u+.02,-.06,.21),(u+.08,-.17,.18),.017,'d9a27c',n=4)
            q.tube((u+.02,.06,.21),(u+.08,.17,.25),.017,'d9a27c',n=4)
    if płynie and ludzie:
        tropy.append((x+.5*L*k*cos(a),d+.5*L*k*sin(a),a,L*k,.75))


p = city_parts()
# The landing stage left of the point, with two kayaks alongside and more on the grass.
def pomost(p, x, d, a, n=9):
    """A landing stage of n planks, from the bank at (x, d) over the water."""
    q = Układ(p,x,d,float(lustro(d)),a)
    for i in range(n):
        q.block(.05+.19*i,0,.2,.17,.62,.035,'Drewno')
    for u in (.1,.095*n,.19*n-.11):
        for v in (-.26,.26):
            q.vertical(u,v,-.7,.3 if u > .2 else .2,.03,'Drewno stare',n=6)
    q.face([(-.75,-.28,.42),(.0,-.28,.215),(.0,.28,.215),(-.75,.28,.42)],'Drewno')
    return q


x0, d0, a0 = na_brzegu(przemsza,-58.2,-1,.25)
q = pomost(p,x0,d0,a0,8)
kajak(p,*q.punkt(.95,.66,0.)[:2],a0+pi/2-.1,'Drewno',0,float(lustro(d0))+.01,1.5)
wędkarz(p,*q.punkt(1.35,0,0)[:2],a0-.4,'3f6a8f',z=float(lustro(d0))+.22)
x0, d0, a0 = na_brzegu(czarna,-1.6,-1,.35)
q = pomost(p,x0,d0,a0)
for (u,v),t,m in (((1.05,.62),pi/2-.03,'Czerwień'),((1.05,-.6),pi/2+.04,'Żółcień')):
    x, d, _ = q.punkt(u,v,0.)
    kajak(p,x,d,a0+t-pi/2,m,0,float(lustro(d))+.01,.95)
wędkarz(p,*q.punkt(1.5,0,0)[:2],a0+.5,'5e7f63',z=float(lustro(d0))+.22)
for i,(x,d,a,m) in enumerate(((2.45,-1.75,1.02,'Czerwień'),(2.75,-1.35,1.06,'Żółcień'),(3.05,-.9,1.,'Lakier'),(-2.35,-2.35,2.,'Oranż'))):
    kajak(p,x,d,a,m,0,float(teren(x,d))+.05,.92)
for x,d,a,m,n in ((-3.35,-8.,2.02,'Czerwień',1),(3.75,-6.,1.12,'Żółcień',2),(6.6,.9,.98,'Oranż',1),(1.5,-37.4,1.66,'Czerwień',2),(-.2,-41.2,1.6,'Żółcień',1),(3.6,-62.,-1.5,'Lakier',1),(-7.1,4.6,1.93,'Lakier',1)):
    kajak(p,x,d,a,m,n)
for rzeka,d,s,o,m,ps,st in ((czarna,-11.4,1,.5,'39506a','Wagon zieleń',0),(biała,-11.2,-1,.5,'8d5f86',False,1),(biała,-3.4,-1,.45,'5e7f63','Wagon zieleń',0),(biała,4.,-1,.5,'c9503f',False,0),(czarna,4.8,1,.45,'e2ad55',False,1),
                            (przemsza,-34.4,1,.5,'5e7f63',False,0),(przemsza,-36.2,-1,.45,'b7c3b0','Czerwień',0),(przemsza,-47.,1,.5,'39506a','Wagon zieleń',0),(przemsza,-53.4,-1,.5,'c9503f',False,1),(przemsza,-61.,1,.5,'8d5f86',False,0),
                            (biała,1.6,1,.4,'39506a',False,1),(biała,9.,1,.4,'5e7f63',False,0)):
    x, d, a = na_brzegu(rzeka,d,s,o)
    wędkarz(p,x,d,a+los.uniform(-.35,.35),m,ps,st)
for x,d,a,k in ((2.6,-33.2,2.9,1.5),(3.3,-32.8,3.1,1.45),(-1.6,-49.6,.5,1.55),(-2.2,-50.2,.7,1.5),(-2.6,-49.4,.4,1.1),(-6.6,2.,2.1,1.2),(9.,6.,.8,1.2)):
    ptak(p,x,d,float(lustro(d)),a,k,'f6f4ee','f6f4ee','e07f3f',.16)
for i in range(11):
    x, d = (4.2,-57.6) if i < 5 else (-1.4,-35.6) if i < 8 else (2.4,-10.6)
    x, d = x+r.uniform(-.8,.8), d+r.uniform(-.9,.9)
    ptak(p,x,d,float(lustro(d)),r.uniform(0,tau),1.05,('6f6153','b9ab98')[i%2],'4b433c','d9a63a')
x, d, a = na_brzegu(przemsza,-41.6,-1,-.1)
ptak(p,x,d,float(lustro(d)),a,1.7,'aeb6bb','77828b','d9a63a',.2,.24)
for x,d,z,a in ((2.6,-16.,1.5,.5),(4.,-17.4,2.1,.8),(-3.4,-18.6,2.4,2.5),(-4.8,-9.,1.6,2.7),(1.4,-44.,1.1,.4),(6.4,-9.6,2.2,.2)):
    mewa(p,x,d,z,a,1.2)
p.draw('Kajaki, wędkarze i ptaki',0,0,0)


# --- People, benches and cars ---------------------------------------------------------------------------------------------

group('19  •  Ludzie')
def na_ścieżce(k, a, o=0.):
    """A place at the share a of a path, o metres to its left, with its course."""
    x, d, u, v = drogi[k][int(a*(len(drogi[k])-1))]
    return x-v*o, d+u*o, atan2(v,u)


def ławka(p, x, d, turn):
    q = Układ(p,x,d,float(teren(x,d)),turn,float(skala(d)))
    for u in (-.22,.22):
        q.block(u,0,.06,.04,.17,.2,'Żelazo')
    q.block(0,0,.17,.6,.18,.03,'Drewno')
    q.block(0,.1,.28,.6,.03,.13,'Drewno')


def rowerzysta(p, x, d, turn, koszula, k=1.):
    """Somebody on a bicycle."""
    q = Układ(p,x,d,float(teren(x,d))+.035,turn,k*float(skala(d))*1.05)
    for u in (-.13,.13):
        q.tube((u,-.008,.09),(u,.008,.09),.09,'iron',n=12)
    for a,b in (((-.13,.09),(-.04,.22)),((-.04,.22),(.1,.23)),((-.02,.09),(.1,.23)),((.13,.09),(.09,.29))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.011,koszula,n=4)
    q.tube((-.05,0,.24),(.02,0,.41),.055,koszula,.065,n=6)
    q.tube((.01,0,.39),(.1,0,.3),.02,koszula,n=4)
    q.tube((-.05,0,.24),(.02,0,.11),.027,'293445',n=4)
    lathe(q,.03,0,[(.42,.02),(.46,.045),(.52,.043),(.55,.01)],los.choice(('c1845a','49342a','c9a279')),7)


def siedzi(p, x, d, z, turn, koszula):
    """Somebody who sits on the steps, legs towards the water."""
    q = Układ(p,x,d,z,turn)
    for v in (-.035,.035):
        q.tube((0,v,.035),(.13,v,.04),.026,'39506a',n=4)
        q.tube((.13,v,.04),(.15,v,-.14),.022,'39506a',n=4)
    q.vertical(0,0,0,.18,.05,koszula,.058,n=6)
    q.vertical(0,0,.18,.27,.034,'d9a27c',.038,n=6)
    q.vertical(0,0,.25,.3,.042,los.choice(włosy),.026,n=6)


strollers('Na cyplu',21,[(-.62,-4.75,PLAC+.004,2),(.72,-4.3,PLAC+.004,3),(-.05,-3.7,PLAC+.004,1),(.1,-5.25,PLAC+.004,2)],kleding,.38)
schody = [(CYPEL[0]+q*cos(a),CYPEL[1]+q*sin(a),z,n) for a,q,z,n in ((-1.05,2.36,-.955,2),(-2.3,2.08,-.745,1),(-.35,2.08,-.745,2),(-2.85,2.36,-.955,1),(-1.75,1.8,-.535,2))]
strollers('Na stopniach',22,schody,kleding,.38)
p = city_parts()
for i,(a,q,z) in enumerate(((-1.42,1.95,-.54),(-1.55,1.95,-.54),(-2.05,2.23,-.75),(-.72,1.67,-.33),(-.83,1.67,-.33),(-2.62,1.67,-.33))):
    siedzi(p,CYPEL[0]+q*cos(a),CYPEL[1]+q*sin(a),z,a,kleding[i])
spacer = []
for k,rzędy in dict(środek=((.05,2),(.12,2),(.2,1),(.27,3),(.36,2),(.44,2),(.5,1),(.58,2)),lewa=((.2,2),(.34,1),(.5,2),(.66,3),(.86,2)),prawa=((.04,2),(.1,2),(.155,1),(.21,2),(.27,3),(.36,2),(.45,2)),łącznik=((.5,2),),
                   myslowice=((.12,2),(.21,1),(.33,2),(.45,3),(.52,1),(.66,2),(.74,2),(.85,1),(.93,2)),łęg=((.16,2),(.27,2),(.36,1),(.46,3),(.6,2))).items():
    for a,n in rzędy:
        x, d, _ = na_ścieżce(k,a,los.uniform(-.12,.12))
        spacer.append((x,d,0.,n))
strollers('Spacerowicze',23,spacer,kleding,.385,ground=lambda x,d,z: float(teren(x,d))+.036)
pobocze = [(*na_ścieżce('ulica',a,o*.6)[:2],0.,n) for a,o,n in ((.04,1,2),(.1,-1,2),(.15,1,1),(.2,-1,3),(.26,1,2),(.3,-1,2),(.36,1,2),(.43,-1,1),(.5,-1,2))]
pobocze += [(*na_ścieżce('zabrzeg',a,-.74)[:2],0.,n) for a,n in ((.55,2),(.66,3),(.75,1),(.83,2),(.92,2))]
strollers('Na chodniku',24,pobocze,kleding,.35,ground=lambda x,d,z: float(teren(x,d))+.052)
for k,a,o,w,m in (('myslowice',.38,.1,0,'c9503f'),('myslowice',.3,-.1,1,'3f6a8f'),('myslowice',.6,.1,0,'e2ad55'),('łęg',.31,-.08,1,'eff0ea'),('łęg',.42,.08,0,'c9503f'),('prawa',.3,.07,0,'e2ad55'),('prawa',.4,-.07,1,'c9503f'),('środek',.32,.12,1,'3f6a8f'),('lewa',.42,.06,0,'eff0ea')):
    x, d, t = na_ścieżce(k,a,o)
    rowerzysta(p,x,d,t+pi*w,m)
for k,a,o,m,k_ in (('ulica',.07,-.24,'e9e6df',0),('ulica',.17,.24,'b8403a',1),('ulica',.23,-.24,'35557a',0),('ulica',.33,.24,'e2c46a',1),('ulica',.41,-.24,'e9e6df',0),('ulica',.52,.24,'5d7f5a',1),('ulica',.63,-.24,'b8403a',0),
                   ('zabrzeg',.52,.3,'35557a',1),('zabrzeg',.62,-.3,'e9e6df',0),('zabrzeg',.74,.3,'e2c46a',1),('zabrzeg',.86,-.3,'b8403a',0)):
    x, d, t = na_ścieżce(k,a,o)
    saloon('Auto',x,d,float(teren(x,d))+.075,.76*float(skala(d)),t+pi*k_,m)
for k,a,s in (('środek',.14,1),('środek',.31,-1),('lewa',.28,1),('lewa',.58,1),('prawa',.075,1),('prawa',.18,1),('myslowice',.42,1),('myslowice',.24,1),('łęg',.33,-1),('łęg',.22,-1)):
    x, d, t = na_ścieżce(k,a,s*(SZEROKO[k]+.22)*float(skala(na_ścieżce(k,a)[1])))
    ławka(p,x,d,t+(0. if s > 0 else pi))
# The shelter among the limes, with a table, and the ring of stones for a fire.
x, d = 5.2,8.3
q = Układ(p,x,d,float(teren(x,d)),-.35,float(skala(d)))
q.block(0,0,.0,2.1,1.5,.12,'Kamień')
for u in (-.85,.85):
    for v in (-.55,.55):
        q.vertical(u,v,.05,1.02,.045,'Drewno',n=6)
siodło(q,1.9,1.3,.98,.52,'Łupek',None,.14,.05)
q.block(0,0,.3,1.1,.34,.04,'Drewno')
for v in (-.36,.36):
    q.block(0,v,.19,1.1,.16,.035,'Drewno')
for u in (-.4,.4):
    q.block(u,0,.17,.05,.7,.03,'Drewno stare')
    q.block(u,0,.18,.06,.1,.24,'Drewno stare')
x, d = 2.15,3.05
q = Układ(p,x,d,float(teren(x,d)),.3)
lathe(q,0,0,[(-.05,.62),(.035,.62)],'Żwir',18)
for i in range(11):
    a = tau*i/11
    q.block(.27*cos(a),.27*sin(a),.07,.13,.12,.13,'Granit')
lathe(q,0,0,[(.03,.2),(.1,.13),(.14,.02)],'Ognisko',9)
for a in (.2,1.3,2.5):
    q.tube((-.16*cos(a),-.16*sin(a),.08),(.16*cos(a),.16*sin(a),.15),.028,'Węgiel',n=6)
for a in (.35,1.75,3.3,4.9):
    u, v = .92*cos(a), .92*sin(a)
    q.tube((u+.27*sin(a),v-.27*cos(a),.1),(u-.27*sin(a),v+.27*cos(a),.1),.075,'Drewno stare',n=7)
strollers('Przy ognisku',25,[(*q.punkt(1.25*cos(a),1.25*sin(a),0)[:2],0.,n) for a,n in ((1.1,2),(2.5,2),(5.6,1))],kleding,.36,ground=lambda x,d,z: float(teren(x,d)))
# A board about the place, without lettering.
x, d = -1.86,-2.5
q = Układ(p,x,d,float(teren(x,d)),.28)
for u in (-.3,.3):
    q.block(u,0,.3,.05,.05,.72,'Drewno stare')
q.block(0,0,.42,.6,.035,.38,'Tynk biały')
for u,z,w,h,m in ((-.14,.47,.24,.18,'Tynk żółty'),(.14,.51,.2,.08,'Lakier'),(.14,.4,.2,.05,'Kamień'),(-.14,.32,.24,.05,'Kamień'),(.14,.31,.2,.07,'Czerwień')):
    q.block(u,-.02,z,w,.012,h,m)
siodło(q,.72,.3,.64,.09,'Łupek',None,.02,.02)
p.draw('Rowerzyści, ławki i wiata',0,0,0)
for i in range(9):                         # lime trees and shrubs between the street and the meadow on the left
    x = -31.+2.1*i
    drzewo(x,11.4+.25*sin(3*i),1.9*ogród.uniform(.9,1.1),1.15,lipa,16,8,.95)
    krzew(x+1.05,11.7,ogród.uniform(.3,.42))
posadź()
for x,d,z,m in kwiat:
    q = xyz(x,d,z)
    for k in range(3):
        c = pi*k/3
        kwiaty.face([q+xyz(cos(c)*e*.05,sin(c)*e*.05,f*.05) for e,f in ((-1,0),(0,-.7),(1,0),(0,.7))],m)
kwiaty.flush('Quayside planting • ogródki')['breeze'] = .2


# --- Light ----------------------------------------------------------------------------------------------------------------

group('20  •  Światło')
def latarnia(p, x, d, z, h=1.05, watt=0.):
    """A lamp post with a lantern on top."""
    k = float(skala(d))
    p.vertical(x,d,z-.06,z+.14*k,.045*k,'Żelazo',.028*k,n=6)
    p.vertical(x,d,z+.14*k,z+h*k,.019*k,'Żelazo',n=5)
    lathe(p,x,d,[(z+h*k,.032*k),(z+(h+.12)*k,.058*k)],'Lampa',4,pi/4)
    lathe(p,x,d,[(z+(h+.12)*k,.074*k),(z+(h+.18)*k,.012*k)],'Żelazo',4,pi/4)
    if watt:
        światła.append(((x,d,z+(h-.08)*k),watt*k*k))


p = city_parts()
for k,gdzie,s,watt in (('środek',(.1,.24,.38,.5,.62),-1,46.),('lewa',(.18,.44,.7),1,46.),('prawa',(.09,.17,.25,.33,.42),1,46.),('ulica',(.06,.13,.21,.29,.38,.48,.6),-1,46.),
                       ('zabrzeg',(.5,.6,.7,.8,.9),1,46.),('myslowice',(.2,.29,.38,.62,.72,.84),1,46.),('łęg',(.29,.38,.5),-1,46.)):
    for i,a in enumerate(gdzie):
        x, d, _ = na_ścieżce(k,a,s*(SZEROKO[k]+.16)*float(skala(na_ścieżce(k,a)[1])))
        latarnia(p,x,d,float(teren(x,d)),1.12 if k != 'ulica' else 1.3,watt if k != 'łęg' or i%2 == 0 else 0.)
p.draw('Latarnie',0,0,0)
for (x,d,z),watt in światła:
    lamp('Latarnia',xyz(x,d,z),watt,.1,'ffc47c').visible_glossy = False
lamp('Ognisko',xyz(2.15,3.05,float(teren(2.15,3.05))+.3),26.,.12,'ff8a3c')


for k,a in (('lewa',.2),('lewa',.45),('lewa',.72),('prawa',.12),('prawa',.3)):      # only there to be mirrored in the rivers after dusk
    x, d, _ = na_ścieżce(k,a)
    ob = lamp('Odbicie',xyz(x,d,float(teren(x,d))+.95),1.,.1,'ffc47c')
    ob.visible_diffuse = ob.visible_camera = False
    for f,m in moments:
        key(ob.data,'energy',dict(day=0.,evening=3.,dusk=34.,night=48.,dawn=3.)[m],f)


def reflektor(skąd, dokąd, watt, size=.3, tint='ffd2a0'):
    lamp('Reflektor',xyz(*skąd),watt,size,tint,xyz(*dokąd)).visible_glossy = False


z = float(teren(*POMNIK))
reflektor((-1.35,-2.5,z+.1),(-.12,-1.15,z+1.4),42.)
reflektor((1.1,-2.45,z+.1),(-.12,-1.15,z+1.5),30.)
for x,d in ((-1.12,-5.25),(.3,-5.98),(1.22,-5.05)):
    reflektor((x*.7-.1,d-.95,PLAC+.06),(x,d,PLAC+1.4),11.,.2,'ffe2b8')
for u,v in ((-5.6,-2.6),(0.,-3.2),(5.6,-2.6)):              # the bridge from below, on the near side
    x, d, _ = na_moście(u,v)[:2]+(0.,)
    reflektor((x,d,-.55),(*na_moście(u*.8,0.)[:2],2.),120.,.4,'ffc890')
for x,d,h,watt in ((CERKIEW[0],CERKIEW[1],3.6,190.),(DOM_BOŻY[0],DOM_BOŻY[1],3.8,190.)):
    reflektor((x-1.9,d-4.4,float(teren(x,d))+.7),(x,d,float(teren(x,d))+h),watt,.5)
woda()

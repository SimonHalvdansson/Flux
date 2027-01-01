"""Mülheim an der Ruhr. The Wasserbahnhof on the lock island from above the Ruhr, looking downstream to the north-north-west.

The camera looks along a bearing of about 340 degrees: x runs east-north-east, d down the river, so the evening sun stands on
the left and buildings that point east are turned by 20 degrees. The pavilion shows the front that faces upstream. The west bank
follows with Broich Castle, the water tower with the camera obscura and the Stadthalle, the east bank with the church hill, the
town hall and the towers by the station. The Gasometer in Oberhausen (356 degrees) stands between the bridge (352) and the
town hall (7), the Haniel heap to the right of them. Nothing changes sides, but the panorama is pressed together: castle and
water tower have moved in from the left edge, the church from the right. Drawn without photographs or a map: the roof and the
glazed half-round of the pavilion, the sides of the lock and the weir, the arches of the bridge and the details of all houses
and ships are assumptions. Villas, boathouse, orchard and hay bales are invented.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector

from hillside import aim_camera

pitch, ziel = 13.4, 2.6
neigung = radians(pitch)
aim_camera(xyz(0.,-focus*cos(neigung),ziel+focus*sin(neigung)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,ziel))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from civic import arch, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments, sunrise, sunset

los, lens = Random(1926), bd.Lens()
OBER, UNTER, INSEL, WEHR = -.35, -.95, .35, 1.      # water above and below the weir, the island, and where the river drops
OST_WEST = radians(-20.)                            # the turn of a building that points east

# --- Materials --------------------------------------------------------------------------------------------------------
for name,tone,shade in (
        ('Putz weiß','f8f3e7','ddd4c3'), ('Putz creme','f1e3c6','d3c19b'), ('Putz grau','d3cec3','b0a99c'), ('Putz gelb','edd59c','cdb176'),
        ('Putz rosa','e3c1a8','c09c83'), ('Ocker','e3b063','c48f45'), ('Ocker hell','f0d6a2','d5b577'), ('Tuffstein','d2cab8','b2a994'),
        ('Beton','c8c4b9','a39e92'), ('Beton weiß','f5f2ea','dedace'), ('Asphalt','707177','5b5c62'), ('Kies','decda8','c2ae86'),
        ('Platten','cdc1ac','ad9f89'), ('Rasen','83a44f','617f3b'), ('Hecke','4b6d37','36542a'), ('Radweg','a4604c','85493a'),
        ('Holz','96724c','694c32'), ('Steg','b89c72','8c734f'), ('Heu','d9bf7c','b0934f'), ('Erde','7d644a','5a4634')):
    surface(name,tone,.8,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,shade in (('Backstein','a9573f','7b3a2a'), ('Backstein dunkel','84463a','5b2f27'), ('Backstein hell','c08966','96603f'), ('Viadukt','9b5d4b','6f3d31')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade in (('Quader','d3c4a6','ad9c7e'), ('Quader hell','e6dbc4','c8baa0'), ('Rathausstein','d9d0bd','b5aa95')):
    city_bond(surface(name,tone,.78,texture=(shade,(2.4,2.6,3.),.014)),True)
for name,tone,shade in (('Schiefer','5c6878','3f4b59'), ('Schiefer hell','707c8b','525d6c'), ('Schiefer dunkel','48525f','333c47')):
    city_bond(surface(name,tone,.58,texture=(shade,(2.1,2.3,3.1),.012)),course=.075)
city_bond(surface('Schieferwand','636e7d',.6,texture=('485360',(2.4,2.4,2.8),.008)),course=.055)
for name,tone,shade in (('Ziegel','b85b3e','86402b'), ('Ziegel braun','8f5141','63352b'), ('Ziegel alt','a5664c','764330'), ('Ziegel Bahnhof','a4543b','74392a')):
    city_pantiles(name,tone,shade,rib=.13,course=.1)
for name,tone,rough,metal in (
        ('Eisen','2d3437',.45,.35), ('Stahl','9aa6ab',.4,.35), ('Stahl grün','54806c',.45,.2), ('Zink','9ba5aa',.45,.2), ('Gold','f0bd55',.3,.7),
        ('Kupfer','7fb0a0',.5,.2), ('Dunkel','2c2a2b',.9,0.), ('Schallloch','3b3e46',.8,0.), ('Schiffsweiß','f9f8f2',.38,.03), ('Schiffsblau','2d5f96',.45,.05),
        ('Schiffsgrün','2f7a5c',.45,.05), ('Schiffsrot','a9382f',.45,.05), ('Rot','c43a2f',.5,0.), ('Weiß','f8f5ec',.6,0.), ('Balken','41332b',.7,0.),
        ('Laden','47704f',.6,0.), ('Tuch creme','f8edd6',.7,0.), ('Tuch gelb','ecbb48',.7,0.), ('Tuch blau','4f7fae',.7,0.), ('Tuch rot','c4513f',.7,0.),
        ('Gummi','26282b',.8,0.), ('Hülle','eceff0',.35,.12), ('Schwan','fbf9f2',.7,0.)):
    surface(name,tone,rough,metal)


def bruchstein(name, a, b, fuge, size=.105):
    """Rubble masonry, drawn by the shader. The stones are cut out of space, so they run on round every corner."""
    g = bd._Graph(surface(name,a,.88))
    at = g.node('NewGeometry').outputs['Position']
    at = g.node('VectorMath',at,(1/size,1/size,1.7/size),operation='MULTIPLY').outputs[0]
    stone = g.node('SeparateColor',g.node('TexVoronoi',at,None,1.).outputs['Color'])
    edge = g.node('TexVoronoi',at,None,1.,feature='DISTANCE_TO_EDGE').outputs['Distance']
    joint = g.node('MapRange',edge,.02,.1,.75,0.).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(joint,g.blend(stone.outputs[0],color(a),color(b)),color(fuge)))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .5, .02
    g.set(bump.inputs['Height'],g.node('MapRange',edge,.0,.14,0.,1.).outputs[0])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])


bruchstein('Burgmauer','c0ae90','94836a','ddd0b6',.13)
bruchstein('Uferstein','a59d8e','767065','57534a',.22)


def leuchten(name, ton, glas=None, **kraft):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,ton,.6 if glas is None else .3,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',kraft[m],f)


leuchten('Saalfenster','ffc680','6f7f86',day=.06,evening=.75,dusk=1.25,night=1.35,dawn=.5)
leuchten('Kirchenfenster','ffb260','59626b',day=.02,evening=.3,dusk=.7,night=.85,dawn=.3)
leuchten('Laterne','ffe0a6','f4efe2',day=0.,evening=.7,dusk=2.4,night=3.4,dawn=.6)
leuchten('Signal rot','ff5a45','c0392b',day=.4,evening=1.2,dusk=2.4,night=3.,dawn=1.2)
leuchten('Emaille','fff0cd','fdfbf3',day=.02,evening=.24,dusk=.85,night=1.37,dawn=.52)
scheiben = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey','cool','amber')
kleidung = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
haare = ('49342a','322a23','c9a279')
fahnen, lichter = [], []


# --- Geometry ---------------------------------------------------------------------------------------------------------
class Teil(city_parts):
    """Local axes inside a shared mesh: u to the right along the front, v away from it, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.lage = turn+(into.lage if isinstance(into,Teil) else 0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def punkt(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.punkt(*p) if isinstance(self.into,Teil) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def glatt(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Linie:
    """A smooth line through (x, d) points. Banks have the land on its left."""
    def __init__(self, punkte, schritt=.5):
        weg = np.array(bd._walk(punkte,schritt))
        self.p, self.t = weg[:,:2], weg[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.lang = float(self.s[-1])

    def at(self, s, o=0.):
        """The point o metres to the left after s metres, and the course there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def bei(self, d):
        """How far along the line it reaches the depth d."""
        k = np.argsort(self.p[:,1])
        return float(np.interp(d,self.p[k,1],self.s[k]))

    def weg(self, d0, d1, schritt=.6):
        """Points between two depths, for streifen()."""
        a, b = self.bei(d0), self.bei(d1)
        return [self.at(s) for s in np.linspace(a,b,max(2,round(abs(b-a)/schritt)))]

    def ab(self, x, d):
        """The distance from the line, positive on its left."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        out = []
        for teil in np.array_split(q,max(1,len(q)//3000)):
            r = teil[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            rest = r-t[:,:,None]*b
            fern = np.hypot(rest[:,:,0],rest[:,:,1])
            k, i = fern.argmin(1), np.arange(len(teil))
            out.append(fern[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
        out = np.concatenate(out)
        return float(out[0]) if np.ndim(x) == 0 else out.reshape(np.shape(x))


def streifen(p, weg, o0, o1, m, hoch, z=.02, n=1, rock=0.):
    """A ribbon between two offsets to the left of a line, laid over the ground. rock is the depth of its edges."""
    os_ = [o0+(o1-o0)*i/n for i in range(n+1)]
    for (x,d,a),(X,D,A) in zip(weg,weg[1:]):
        reihen = [[(q,r,hoch(q,r)+z) for q,r in ((x-sin(a)*o,d+cos(a)*o),(X-sin(A)*o,D+cos(A)*o))] for o in os_]
        for (e,f),(g,h) in zip(reihen,reihen[1:]):
            p.face([e,f,h,g],m)
        for (e,f),k in ((reihen[0],1),(reihen[-1],-1)) if rock else ():
            p.face([(*e[:2],e[2]-rock),(*f[:2],f[2]-rock),f,e][::k],m)


def tafel(f, u0, u1, z0, z1, y, m):
    """An upright panel."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def seiten(q, w, l, grenze=-.22):
    """The walls of a body of w x l that show now or from the last tab: frame, length, distance to the axis, number."""
    X = q.punkt(0.,0.)[0]/focus
    for k in range(4):
        a = q.lage+k*pi/2
        if cos(a)-X*sin(a) > grenze:
            yield Teil(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


def fenster(f, u, y, z, w, h, rahmen='Weiß', fein=1, glas=None, laden=None):
    """A window in the wall v = y. fein = 2 adds a sill and sash bars."""
    k = .028
    tafel(f,u-w/2-k,u+w/2+k,z-k,z+h+k,y-.012,rahmen)
    tafel(f,u-w/2,u+w/2,z,z+h,y-.021,glas or los.choice(scheiben))
    if fein > 1:
        f.block(u,y-.04,z-.045,w+.12,.07,.03,rahmen)
        tafel(f,u+.04*w-.011,u+.04*w+.011,z,z+h,y-.028,rahmen)
        tafel(f,u-w/2,u+w/2,z+.63*h,z+.63*h+.02,y-.027,rahmen)
    if laden:
        for s in (-1,1):
            f.block(u+s*(.78*w+.02),y-.022,z+h/2,.46*w,.03,h+.03,laden)


def rundbogen(f, u, y, z, w, h, glas, rahmen='Weiß', fein=1, steps=8):
    """A tall window with a round head."""
    arch(f,u,y-.012,z-.03,w+.09,h+.075,w/2+.045,rahmen,steps)
    arch(f,u,y-.021,z,w,h,w/2,glas,steps)
    if fein:
        tafel(f,u+.03*w-.012,u+.03*w+.012,z,z+h-.02,y-.028,rahmen)
        tafel(f,u-w/2,u+w/2,z+h-.53*w,z+h-.53*w+.022,y-.027,rahmen)
        tafel(f,u-w/2,u+w/2,z+.31*h,z+.31*h+.02,y-.027,rahmen)


def spitzbogen(f, u, y, z, w, h, glas='Kirchenfenster', rahmen='Quader hell', n=4):
    """A Gothic window."""
    def riss(w, h, y, m):
        z1 = h-.87*w
        pts = [(u-w/2,z),(u+w/2,z)]
        pts += [(u-w/2+w*cos(a*pi/3/n),z+z1+w*sin(a*pi/3/n)) for a in range(n+1)]
        pts += [(u+w/2-w*cos(a*pi/3/n),z+z1+w*sin(a*pi/3/n)) for a in range(n-1,-1,-1)]
        f.face([(a,y,b) for a,b in pts],m)
    riss(w+.07,h+.06,y-.012,rahmen)
    riss(w,h,y-.021,glas)


def walmdach(q, w, l, h, rise, dach, ueber=.08, steil=.85):
    """A hipped roof with its ridge along the longer side."""
    a, b = w/2+ueber, l/2+ueber
    e, f = max(.03,a-steil*b), max(.03,b-steil*a)
    fuss = [(-a,-b),(a,-b),(a,b),(-a,b)]
    rings(q,[[(u,v,h-.05) for u,v in fuss],[(u,v,h) for u,v in fuss],[(s*e,t*f,h+rise) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]],dach)
    return e


def satteldach(q, w, l, h, rise, dach, wand=None, ueber=.05, turn=0., u=0., v=0.):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Teil(q,u,v,h,turn)
    a, b, k = w/2, l/2, 2*rise/w
    for t in (-1,1):
        r.face([(t*(a+ueber),-t*b,-k*ueber),(t*(a+ueber),t*b,-k*ueber),(0,t*b,rise),(0,-t*b,rise)],dach)
        if wand:
            r.face([(t*a,t*(b-.02),0),(-t*a,t*(b-.02),0),(0,t*(b-.02),rise)],wand)


def gaube(q, u, v0, t, h, k, w, f, wand, dach, n=1):
    """A dormer t metres up a roof of pitch k that starts at v0 and the height h, with n windows side by side."""
    v, z = v0+t, h+k*t
    back = v+f/k
    tafel(q,u-w/2,u+w/2,z-.02,z+f,v,wand)
    for i in range(n):
        fenster(q,u+((i+.5)/n-.5)*.9*w,v,z+.18*f,.66*w/n,.62*f)
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],wand)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],wand)
    q.block(u,(v+back)/2-.03,z+f+.02,w+.1,back-v+.06,.045,dach)


def schornstein(q, u, v, z0, z1, w=.17):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,los.choice(('Backstein','Backstein dunkel','Putz weiß')))
    q.block(u,v,z1,w*1.3,w*1.6,.045,'Quader')


def gelaender(p, punkte, h=.24, m='Weiß', alle=1, r=.011):
    """A railing along points (x, d, z)."""
    for a,b in zip(punkte,punkte[1:]):
        for t in (.55,1.):
            p.tube((*a[:2],a[2]+t*h),(*b[:2],b[2]+t*h),r,m,n=4)
    for a in punkte[::alle]:
        p.vertical(*a[:2],a[2]-.02,a[2]+h+.01,r*1.25,m,n=4)


# --- Lie of the land --------------------------------------------------------------------------------------------------
group('09  •  Ruhr')
WEST = Linie([(1.6,-98.),(-1.4,-82.),(-3.2,-68.),(-4.7,-58.),(-6.5,-48.),(-8.5,-38.),(-10.,-28.),(-10.7,-18.),(-10.6,-8.),(-9.7,.5),(-8.,4.6),(-6.1,8.),(-4.7,11.),
              (-3.8,14.5),(-3.3,19.),(-3.5,25.),(-4.6,32.),(-7.,41.),(-10.7,51.),(-15.4,62.),(-23.,76.),(-32.,90.)])
OST = Linie([(-24.,90.),(-15.8,76.),(-9.6,62.),(-5.6,50.),(-2.4,40.),(-.2,31.),(1.1,25.),(2.6,20.),(4.9,14.4),(6.5,8.6),(7.9,2.),(8.5,-4.),(8.7,-10.),(9.5,-16.),
             (9.6,-24.),(8.6,-32.),(6.9,-40.),(5.2,-48.),(3.9,-56.),(3.1,-66.),(3.2,-80.),(5.4,-98.)])
RAND = Linie([(6.05,-5.),(6.,0.),(5.2,4.),(3.6,7.6),(1.4,10.),(-.6,10.2),(-2.8,8.),(-4.6,4.6),(-5.9,0.),(-6.8,-5.),(-7.1,-9.2),(-6.4,-12.2),(-3.8,-14.3),(-.2,-16.9),
              (2.4,-18.8),(4.3,-19.3),(5.5,-17.4),(5.95,-13.),(6.05,-9.),(6.05,-5.)],.42)
BECKEN = 1.3, 3.5, 24.2, 30.4                      # the harbour behind the bridge

stadt = bd.City('Mülheim',1926,near=8.,far=104.,top=.42,level=.25,turn=.42,shrink=.4,cell=(7.2,6.),storey=.42,pitch=.33,street=.46,haze=(.03,.42),paint=70.,start=3.)
stadt.hill(9.8,12.8,4.4,2.,4.4)                    # the church hill
stadt.hill(-7.1,11.3,3.4,.5,3.)                   # and the rise under the castle
_d = np.linspace(-100.,112.,2121)
_z = np.array([stadt.base(float(d)) for d in _d])


def grund(x, d):
    """The level of the land away from the banks."""
    z = np.interp(d,_d,_z)
    for a,b,r,q,h in stadt.bumps:
        z = z+h*np.exp(-((x-a)/r)**2-((d-b)/q)**2)
    return z


def pegel(d):
    """The water: a pool above the weir, and a river that recedes with the land below it."""
    return np.where(np.asarray(d) < WEHR,OBER,UNTER-.25+np.interp(d,_d,_z))


def groesse(d):
    return np.interp(d,(8.,104.),(1.,.4))


def boden(x, d):
    """Land, banks and river bed. The meadows on the left lie low, the Kahlenberg rises on the right."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    a, b = WEST.ab(x,d), OST.ab(x,d)
    wiese = grund(x,d)-.2*(1-glatt((d+16.)/14.))+.05*np.sin(.5*x+.3*d)+.035*np.sin(1.3*x-.8*d)
    berg = np.interp(d,(-100.,-60.,-44.,-26.,-12.,-1.),(4.8,5.4,5.6,4.4,1.7,0.))
    hang = grund(x,d)-.04+berg*glatt((b-4.)/12.)+.05*np.sin(.9*x+.7*d)*glatt((b-4.)/3.)
    o, oben = np.where(a > b,a,b)/groesse(d), np.where(a > b,wiese,hang)
    rand = pegel(d)+np.interp(o,(-2.6,-.8,0.,.35,.9),(-1.5,-.7,-.04,.1,.24))
    z = rand+(oben-rand)*glatt((o-.45)/1.1)
    return float(z) if z.ndim == 0 else z


def becken(x, d):
    x0, x1, d0, d1 = BECKEN
    return np.minimum(np.minimum(x1-x,d1-d),np.minimum(d-d0,x-x0+3.))


def tiefe(x, d):
    """How far a point lies from the next bank, negative on land."""
    return np.maximum(np.minimum(np.minimum(-WEST.ab(x,d),-OST.ab(x,d)),-RAND.ab(x,d)),becken(x,d))


def im_bild(x, d, rand=2.):
    """Within the widest view of all tabs."""
    return np.abs(x) < np.vectorize(lens.reach)(d)+rand


def gelaende(name, xs, ds, hoehe, wo, m):
    """A height field on a grid, without the cells that wo leaves out. Returns the object and its points."""
    X, D = np.meshgrid(xs,ds,indexing='ij')
    Z, ok = hoehe(X,D), wo(X,D)
    i, j = np.nonzero(ok[:-1,:-1]|ok[1:,:-1]|ok[1:,1:]|ok[:-1,1:])
    n = X.shape[1]
    used, back = np.unique(np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1),return_inverse=True)
    x, d, z = X.ravel()[used], D.ravel()[used], Z.ravel()[used]
    ob = mesh(name,[xyz(float(a),float(b),float(c)) for a,b,c in zip(x,d,z)],back.reshape(-1,4).tolist(),m,True)
    return ob, x, d, z


def merkmal(ob, **werte):
    for label,w in werte.items():
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',np.asarray(w,np.float32))


def erdreich(name, haze=None):
    """Grass, bare earth and wet shore in one material. The attributes say what lies where."""
    g = bd._Graph(surface(name,'86a24e',.88))
    kahl, nass, satt = (g.node('Attribute',attribute_name=k).outputs['Fac'] for k in ('Kahl','Nass','Satt'))
    stufe = lambda rausch, tief, hoch, a=0., b=1.: g.node('MapRange',rausch,tief,hoch,a,b).outputs[0]
    gras = g.blend(stufe(g.noise(.7,4.),.34,.68),color('6f9040'),color('9cb458'))
    gras = g.blend(g.math('MULTIPLY',stufe(g.noise(.4,3.),.46,.68,0.,.75),g.math('SUBTRACT',1.,satt)),gras,color('c6b866'))
    gras = g.blend(stufe(g.noise(7.5,3.),.5,.75,0.,.3),gras,color('4e6d35'))
    erde = g.blend(stufe(g.noise(2.6,4.),.35,.68),color('a08a64'),color('c9b488'))
    erde = g.blend(nass,erde,color('6b6048'))
    rand = stufe(g.math('MULTIPLY_ADD',g.noise(3.2,5.),.7,g.math('SUBTRACT',kahl,.35)),.42,.58)
    g.set(g.bs.inputs['Base Color'],g.blend(rand,gras,erde))
    buckel = g.node('Bump')
    buckel.inputs['Strength'].default_value, buckel.inputs['Distance'].default_value = .2,.02
    g.nt.links.new(g.noise(11.,3.),buckel.inputs['Height'])
    g.set(g.bs.inputs['Normal'],buckel.outputs[0])
    if haze:
        bd._fade(material(name),haze,.1)


def in_stadt(x, d):
    """Where the houses of the kit may stand."""
    if d > 68.:                                     # the last bend lies behind the first painted roofs
        return True
    a, b, k = WEST.ab(x,d), OST.ab(x,d), float(groesse(d))
    if a > b:
        return (d > 25. and a > 2.4*k) or (d > 15.5 and x < -12.2)
    huegel = ((x-9.9)/4.7)**2+((d-11.6)/5.8)**2
    return huegel > 1. and becken(x,d) < -1. and ((d > 17. and b > 1.5*k) or (x > 13.2 and d > 3.))


erdreich('Aue')
erdreich('Stadtgrund',stadt.haze)
_in = np.vectorize(in_stadt)
for name,xs,ds,wo,m in (
        ('Shore',np.arange(-30.,3.,.36),np.arange(-86.,10.1,.36),lambda x,d: (WEST.ab(x,d) > -1.5)&im_bild(x,d,3.),'Aue'),
        ('Shore',np.arange(-36.,-3.,.5),np.arange(9.4,69.5,.7),lambda x,d: (WEST.ab(x,d) > -1.2)&((d < 25.)|(WEST.ab(x,d) < 5.))&im_bild(x,d),'Stadtgrund'),
        ('Bank',np.arange(1.5,30.,.36),np.arange(-86.,10.1,.36),lambda x,d: (OST.ab(x,d) > -1.5)&im_bild(x,d,3.),'Aue'),
        ('Bank',np.arange(-28.,28.,.5),np.arange(9.4,69.5,.7),lambda x,d: (OST.ab(x,d) > -1.2)&((d < 22.)|(OST.ab(x,d) < 5.))&(becken(x,d) < .6)&im_bild(x,d),'Stadtgrund')):
    ob, x, d, z = gelaende(name,xs,ds,lambda x,d: boden(x,d)-np.where(_in(x,d),.1,0.)-np.where((ds[0] > 0.)&(d < 9.8),.03,0.),wo,m)    # the far part slips under the near one
    o = np.maximum(WEST.ab(x,d),OST.ab(x,d))/groesse(d)
    merkmal(ob,Kahl=1-glatt((o-.3)/.75),Nass=1-glatt((z-pegel(d)-.03)/.1),Satt=np.where(OST.ab(x,d) > WEST.ab(x,d),.85,.35))


# --- Water ------------------------------------------------------------------------------------------------------------
FAHRT = []                                # moving ships: bow, course, length, half width and strength of the wake


def schaum(x, d):
    """Foam along the bow waves and behind the stern of the ships under way."""
    f = np.zeros(x.shape)
    for X,D,a,L,b,kraft in FAHRT:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        nach = np.maximum(e-L,0.)
        bug = np.exp(-((t-b-.19*np.maximum(e,0.))/(.12+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(2.+.5*L))*(e > 0)
        heck = .9*np.exp(-(t/(.7*b+.05*nach))**2)*np.exp(-nach/(2.+.5*L))*(e > .97*L)
        f = np.maximum(f,kraft*np.maximum(bug,heck))
    return f


# The far street drops away behind the bedroom windows between two
# blocks. Continue the road bed below their staggered foundations.
from city_details import ground_patch
ground_patch('Asphalt',(.27,3.31),(30.,37.5),boden,cells=(5,11),below=.16)


def welle(x, d):
    h = np.sin(.7*x+.9*d)+.6*np.sin(.35*x-1.1*d)
    return .009*np.cos(1.3*x-1.1*d+h)+.005*np.sin(2.9*x+2.3*d+.8*h)+.004*np.sin(2.3*x-6.2*d)


def wasser():
    """The pool above the weir and the river below it, down to the last bend."""
    for name,xs,ds in (('Ruhr • Oberwasser',np.arange(-15.,12.1,.3),np.append(np.arange(-88.,WEHR-.1,.3),WEHR)),
                       ('Ruhr • Unterwasser',np.arange(-34.,9.,.36),np.concatenate((np.arange(WEHR,36.,.36),np.arange(36.,69.5,.8))))):
        ob, x, d, z = gelaende(name,xs,ds,lambda x,d: np.where(name.endswith('Oberwasser'),OBER,UNTER-.25+np.interp(d,_d,_z))+welle(x,d)*groesse(d),
                               lambda x,d: (tiefe(x,d) > -.6)&im_bild(x,d,3.),'Fjord')
        u, nah = x*np.vectorize(lens.scale)(d), tiefe(x,d)
        bahn = lambda ort: np.exp(-((u-ort)/(.8+.035*np.maximum(0.,-d)))**2)*np.clip((d+66.)/40.,0.,1.)
        weiss = schaum(x,d)
        if name.endswith('Unterwasser'):  # white water behind the rollers, long streaks down the river
            weiss = np.maximum(weiss,np.clip(1.25-(d-WEHR)/7.,0.,1.)*(x < -4.6)*(.62+.38*np.sin(3.1*x+.6*np.sin(1.2*d))))
        else:                             # the glassy edge above them
            weiss = np.maximum(weiss,.8*glatt((d-WEHR+.42)/.4)*(x < -5.6))
        merkmal(ob,Flach=np.clip(.6*np.exp(-np.maximum(nah,0.)/.55),0.,.6),Schaum=weiss,Abend=bahn(sunset),Morgen=bahn(sunrise))


g = bd._Graph(material('Fjord'))
g.nt.nodes['Bump'].inputs['Distance'].default_value = .022
g.bs.inputs['Roughness'].default_value = .09
g.bs.inputs['Specular IOR Level'].default_value = .34
verlauf = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
verlauf.elements[0].color, verlauf.elements[1].color = color('24493a'), color('72a07e')
merk = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
korn = lambda mass, tief, hoch: g.node('MapRange',g.noise(1.,2.6,mass),tief,hoch).outputs[0]
g.set(g.bs.inputs['Base Color'],g.blend(merk('Flach'),g.bs.inputs['Base Color'].links[0].from_socket,color('7f8a58')))
pfad = g.math('ADD',g.math('MULTIPLY',merk('Abend'),g.daily(dict(day=0.,evening=.7,dusk=.08,night=0.,dawn=0.))),
              g.math('MULTIPLY',merk('Morgen'),g.daily(dict(day=0.,evening=0.,dusk=0.,night=0.,dawn=.5))))
g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',pfad,korn((1.4,4.,1.),.52,.7)))
g.bs.inputs['Emission Color'].default_value = color('ffc98a')
gischt = g.node('BsdfDiffuse',color('eef6f5'))
g.nt.links.new(g.node('MixShader',g.math('MULTIPLY',merk('Schaum'),korn((4.2,4.2,1.),.24,.62)),g.bs.outputs[0],gischt.outputs[0]).outputs[0],
               g.nt.nodes['Material Output'].inputs['Surface'])
bd._fade(material('Fjord'),(8.,0.,104.,.36),.15)


# --- Small things -----------------------------------------------------------------------------------------------------
def schirm(p, x, d, z, m, r=.42, h=.68):
    """A striped parasol."""
    p.tube((x,d,z),(x,d,z+h),.014,'Weiß',n=4)
    rand = [(x+r*cos(tau*i/8),d+r*sin(tau*i/8),z+h-.12) for i in range(8)]
    for i in range(8):
        p.face([rand[i],rand[(i+1)%8],(x,d,z+h+.04)],m if i%2 else 'Tuch creme')
        p.face([rand[(i+1)%8],rand[i],(x,d,z+h+.03)],m if i%2 else 'Tuch creme')


def sitzend(q, u, v, z, m, h=.4):
    q.vertical(u,v,z,z+.38*h,.12*h,m,.14*h,n=6)
    q.vertical(u,v,z+.38*h,z+.6*h,.075*h,'d9a27c',.09*h,n=6)
    q.vertical(u,v,z+.55*h,z+.68*h,.105*h,los.choice(haare),.06*h,n=6)


def tisch(p, x, d, z, turn, gaeste=2):
    """A round table and the guests at it."""
    q = Teil(p,x,d,z,turn)
    q.vertical(0,0,0.,.18,.016,'Eisen',n=5)
    q.vertical(0,0,.18,.2,.13,'Weiß',n=9)
    for i in range(gaeste):
        a = tau*i/max(gaeste,2)
        q.block(.23*cos(a),.23*sin(a),.07,.1,.1,.14,'Holz')
        sitzend(q,.22*cos(a),.22*sin(a),.14,los.choice(kleidung))


def mensch(q, u, v, z, m, h=.36):
    for s in (-1,1):
        q.tube((u,v+s*.075*h,z),(u,v+s*.045*h,z+.46*h),.055*h,los.choice(('293445','443b3a','4a595f')),n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,m,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'d9a27c',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,los.choice(haare),.06*h,n=6)


def bank(p, x, d, z, turn):
    q = Teil(p,x,d,z,turn)
    for u in (-.22,.22):
        q.block(u,0,.06,.04,.17,.16,'Eisen')
    q.block(0,0,.15,.6,.18,.03,'Holz')
    q.block(0,.1,.26,.6,.03,.13,'Holz')


def laterne(p, x, d, z, h=1.1, watt=0.):
    """A lamp post with a lantern on top."""
    p.vertical(x,d,z-.06,z+.14,.045,'Eisen',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.019,'Eisen',n=5)
    lathe(p,x,d,[(z+h,.035),(z+h+.13,.062)],'opal',4,pi/4)
    lathe(p,x,d,[(z+h+.13,.08),(z+h+.19,.012)],'Eisen',4,pi/4)
    if watt:
        lichter.append(((x,d,z+h-.08),watt))


# Letters as strokes on a grid of 2 x 4.
ZEICHEN = {'W':((0,4,.4,0),(.4,0,1,2.4),(1,2.4,1.6,0),(1.6,0,2,4)), 'A':((0,0,1,4),(1,4,2,0),(.4,1.4,1.6,1.4)), 'S':((0,0,2,0),(2,0,2,2),(0,2,2,2),(0,2,0,4),(0,4,2,4)),
           'E':((0,0,0,4),(0,0,2,0),(0,2,1.6,2),(0,4,2,4)), 'R':((0,0,0,4),(0,4,1.9,4),(1.9,4,1.9,2),(0,2,1.9,2),(.8,2,2,0)),
           'B':((0,0,0,4),(0,4,1.7,4),(1.7,4,1.7,2),(0,2,2,2),(2,2,2,0),(0,0,2,0)), 'H':((0,0,0,4),(2,0,2,4),(0,2,2,2)), 'N':((0,0,0,4),(0,4,2,0),(2,0,2,4)),
           'O':((0,0,0,4),(2,0,2,4),(0,0,2,0),(0,4,2,4)), 'F':((0,0,0,4),(0,2,1.6,2),(0,4,2,4))}


def schriftzug(q, text, r, z, h, schritt, m):
    """Letters round the outside of a drum of radius r."""
    for i,c in enumerate(text):
        f = Teil(q,0.,0.,0.,(i-(len(text)-1)/2)*schritt/r)
        k = h/4
        for a,b,e,g in ZEICHEN[c]:
            u, v = Vector((a-1,b))*k, Vector((e-1,g))*k
            t = (v-u).normalized()*.3*k
            s = Vector((-t.y,t.x))*1.15
            f.face([(w.x,-r,z+w.y) for w in (u-t-s,v+t-s,v+t+s,u-t+s)],m)


# --- The lock island --------------------------------------------------------------------------------------------------
group('10  •  Schleuseninsel')
UHR = 2.,-12.2                                     # the flower clock
HAUS = -.2,-3.4                                    # the middle of the pavilion
rund = [RAND.at(s) for s in np.linspace(0.,RAND.lang,132)]
eben = lambda x, d: INSEL
p, z_, w_ = city_parts(), city_parts(), city_parts()
for (x,d,a),(X,D,A) in zip(rund,rund[1:]):
    aus = lambda x, d, a, o, z: (x+sin(a)*o,d-cos(a)*o,z)
    tief = (OBER if min(d,D) < WEHR else UNTER)-1.2
    p.face([(x,d,tief),(X,D,tief),(X,D,INSEL-.05),(x,d,INSEL-.05)],'Uferstein')
    for (o,z),(O,Z) in zip(((.0,INSEL-.05),(.05,INSEL-.05),(.05,INSEL+.05),(-.26,INSEL+.05)),((.05,INSEL-.05),(.05,INSEL+.05),(-.26,INSEL+.05),(-.26,INSEL-.02))):
        z_.face([aus(x,d,a,o,z),aus(X,D,A,o,z),aus(X,D,A,O,Z),aus(x,d,a,O,Z)],'Quader')
p.draw('Schleuseninsel • Ufermauer',0,0,0)
z_.draw('Quay coping',0,0,0)
MITTE, ringe = (-.6,-4.6), 15
punkte = [xyz(MITTE[0]+(x-sin(a)*.24-MITTE[0])*(1-k/ringe),MITTE[1]+(d+cos(a)*.24-MITTE[1])*(1-k/ringe),INSEL) for k in range(ringe) for x,d,a in rund[:-1]]
n = len(rund)-1
flaechen = [(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(ringe-1) for i in range(n)]
mesh('Bank',punkte+[xyz(*MITTE,INSEL)],flaechen+[((ringe-1)*n+i,(ringe-1)*n+(i+1)%n,ringe*n) for i in range(n)],'Rasen',True)
streifen(w_,rund,.32,1.02,'Kies',eben,.02,1,.03)
anlage = Linie([(-3.9,-13.7),(-3.3,-12.2),(-2.7,-10.4),(-2.,-7.8)],.4)      # from the landing stage to the terrace
quer = Linie([(-2.75,-10.6),(-1.2,-9.9),(.2,-9.5),(2.,-9.4),(3.8,-9.8),(5.2,-10.6)],.4)
for weg_ in (anlage,quer):
    streifen(w_,[weg_.at(s) for s in np.linspace(0.,weg_.lang,14)],-.42,.42,'Kies',eben,.028 if weg_ is anlage else .024,1,.03)
w_.draw('Gravel',0,0,0)
bahnhof = lambda p: Teil(p,*HAUS,INSEL,OST_WEST)
L, T = 10., 3.1                                    # length and depth of the pavilion
p, w_ = city_parts(), city_parts()
q, w = bahnhof(p), bahnhof(w_)
saum = [(5.1*cos(a),-T/2+2.75*sin(a)) for a in np.linspace(pi,tau,33)]
TERRASSE = .12
w.face([(u,v,TERRASSE) for u,v in saum],'Platten')
for (a,b),(c,e) in zip(saum,saum[1:]):
    q.face([(a,b,-.05),(c,e,-.05),(c,e,TERRASSE),(a,b,TERRASSE)],'Quader')
w_.draw('Gravel',0,0,0)


def pavillon(q):
    """Two storeys of the 1920s under one long hipped roof: ochre arcades below, white walls above.
    The glazed half-round in the middle carries the upper terrace and the name of the house."""
    S, EG, OG, n = .24, .9, .7, 13
    H, t = S+EG+OG, L/n
    q.block(0,0,S/2-.1,L+.14,T+.14,S+.2,'Quader')
    q.block(0,0,S+EG/2,L,T,EG,'Ocker')
    q.block(0,0,S+EG+OG/2,L,T,OG,'Putz weiß')
    rechteck = lambda z, o: [(s*(L/2+o),r*(T/2+o),z) for s,r in ((-1,-1),(1,-1),(1,1),(-1,1))]
    rings(q,[rechteck(S+EG-.05,.01),rechteck(S+EG-.03,.06),rechteck(S+EG+.03,.06),rechteck(S+EG+.05,.01)],'Weiß',False)
    rings(q,[rechteck(H-.12,.01),rechteck(H-.08,.07),rechteck(H-.01,.1),rechteck(H+.05,.2)],'Weiß')
    for f,span,uit,k in seiten(q,L,T):
        m = n if k%2 == 0 else 4
        b = span/m
        for i in range(m):
            u = (i+.5)*b-span/2
            if k or abs(u) > 1.9:
                rundbogen(f,u,-uit,S+.05,.46,.7,'Saalfenster' if los.random() < .7 else 'cool')
            fenster(f,u,-uit,S+EG+.15,.32,.41,'Weiß',2,None if los.random() < .6 else 'honey','Laden')
        for i in range(m+1):
            if k or abs(i*b-span/2) > 1.75:
                f.block(i*b-span/2,-uit-.015,S+EG/2-.01,.1,.05,EG-.02,'Weiß')
    walmdach(q,L,T,H+.05,1.22,'Ziegel Bahnhof',.2)
    steig = 1.22/(.85*(T/2+.2))
    q.tube((-3.72,0,H+1.27),(3.72,0,H+1.27),.05,'Ziegel braun',n=6)
    for i in range(5):
        gaube(q,(i-2)*1.62,-T/2-.2,.4,H+.05,steig,.86,.36,'Putz weiß','Ziegel braun',2)
    for u,v in ((-2.5,.3),(1.4,.35),(3.4,-.1)):
        schornstein(q,u,v,H+.7,H+1.62,.22)
    # The half-round hall.
    R, Z = 1.74, S+EG+.1
    r_ = Teil(q,0.,-T/2)
    halb = lambda r, z, m=18: [(r*cos(pi+pi*i/m),r*sin(pi+pi*i/m),z) for i in range(m+1)]
    rings(r_,[halb(R+.07,-.02),halb(R+.07,S)],'Quader')
    rings(r_,[halb(R,S),halb(R,Z)],'Putz weiß')
    for i in range(9):
        f = Teil(r_,0.,0.,0.,(i-4)*pi/9)
        rundbogen(f,0.,-R-.004,S+.03,.44,.78,'Saalfenster')
    for i in range(10):
        a = pi+pi*i/9
        r_.vertical((R+.035)*cos(a),(R+.035)*sin(a),S,Z-.04,.05,'Weiß',n=8)
    rings(r_,[halb(R+.03,Z-.1),halb(R+.1,Z-.05),halb(R+.16,Z+.02)],'Weiß')
    r_.face([(u,v,Z+.026) for u,v,_ in halb(R+.02,0.)],'Platten')
    auss, inn = halb(R+.09,0.), halb(R+.02,0.)
    for a,b,c,e in zip(auss,auss[1:],inn,inn[1:]):  # a solid parapet with the lettering
        r_.face([(*a[:2],Z+.02),(*b[:2],Z+.02),(*b[:2],Z+.31),(*a[:2],Z+.31)],'Weiß')
        r_.face([(*e[:2],Z+.026),(*c[:2],Z+.026),(*c[:2],Z+.31),(*e[:2],Z+.31)],'Weiß')
        r_.face([(*a[:2],Z+.31),(*b[:2],Z+.31),(*e[:2],Z+.31),(*c[:2],Z+.31)],'Quader hell')
    schriftzug(r_,'WASSERBAHNHOF',R+.098,Z+.075,.17,.212,'Schiffsblau')
    for i in range(3):                              # steps down to the lower terrace
        rings(r_,[halb(R+.24+.16*i,-.02),halb(R+.24+.16*i,.2-.055*i)],'Quader hell')
    for a,m in ((-.95,'Tuch gelb'),(0.,'Tuch gelb'),(.95,'Tuch gelb')):
        u, v = 1.08*sin(a), -1.08*cos(a)
        schirm(r_,u,v,Z+.02,m,.44,.72)
        tisch(r_,u+.04,v+.03,Z+.02,a,3)
    for i in range(6):                              # awnings over the arcades of the restaurant
        for s in (-1,1):
            u0 = s*(2.34+i*t)
            if i < 4:
                for j in range(4):
                    a, b, m = u0-.33+.165*j, u0-.165+.165*j, 'Tuch gelb' if j%2 else 'Tuch creme'
                    q.face([(a,-T/2-.42,S+.62),(b,-T/2-.42,S+.62),(b,-T/2-.03,S+.84),(a,-T/2-.03,S+.84)],m)
                    q.face([(a,-T/2-.42,S+.54),(b,-T/2-.42,S+.54),(b,-T/2-.42,S+.62),(a,-T/2-.42,S+.62)],m)


pavillon(q)
for i,(u,v) in enumerate(((-4.1,-2.35),(-3.3,-2.75),(-2.7,-3.45),(-1.7,-3.85),(-3.5,-3.3),(4.1,-2.3),(3.3,-2.75),(2.7,-3.4),(1.7,-3.85),(3.6,-3.2),(.6,-3.98),(-.6,-3.98))):
    tisch(q,u,v,TERRASSE,los.uniform(0,3),los.choice((2,2,3)))
    if i < 10 and i%5 != 4:
        schirm(q,u+.05,v+.05,TERRASSE,'Tuch gelb' if i%2 else 'Tuch creme')
p.draw('Wasserbahnhof',0,0,0)

p, blumen = city_parts(), Batch([foliage('Blüte '+h,h) for h in ('d63a2c','f2c230','fbf3e6','8a4fa3','e8819f','5b7f38','e8892f')])
beete = Random(12)


def bluete(q, r_, tone, hoch=.07):
    """A flower head at q, a few small petals that stand up."""
    for k in range(2):
        a = beete.uniform(0,pi)
        e = xyz(cos(a),sin(a),0)*r_
        blumen.face([q-e,q+e,q+e*.8+up*hoch,q-e*.8+up*hoch],tone)


def blumenuhr(p, x, d, r=1.4, neigt=radians(34)):
    """A dial of flowers on a sloping bed, with white hands."""
    z0 = INSEL+.06+r*sin(neigt)
    def P(a, s, h=0.):
        u, v = s*cos(a), s*sin(a)
        return x+u, d+v*cos(neigt)-h*sin(neigt), z0+v*sin(neigt)+h*cos(neigt)
    n = 48
    ring = lambda s, h=0.: [P(tau*i/n,s,h) for i in range(n)]
    rings(p,[[(x+1.32*r*cos(tau*i/n),d+1.22*r*sin(tau*i/n)+.1,INSEL-.02) for i in range(n)],ring(r+.05,-.02)],'Rasen',False)
    rings(p,[ring(r+.05,-.04),ring(r+.05,.05),ring(r-.05,.05),ring(r-.05,-.02)],'Quader hell',False)
    def farbe(i, k):
        stunde = i%4 in (0,3)
        return (('Blüte f2c230','Blüte d63a2c')[not stunde],'Blüte fbf3e6','Blüte 5b7f38',('Blüte 8a4fa3','Blüte 5b7f38')[(i//4)%2],'Blüte e8892f')[k]
    grenzen = (r-.05,.8*r,.72*r,.62*r,.24*r,.0)
    for k,(a,b) in enumerate(zip(grenzen,grenzen[1:])):
        for i in range(n):
            q = [P(tau*i/n,a),P(tau*(i+1)/n,a),P(tau*(i+1)/n,b),P(tau*i/n,b)]
            p.face(q[:3] if b == 0. else q,farbe(i,k))
            for _ in range((5,2,1,5,3)[k]):
                s, w = sqrt(beete.uniform(b*b,a*a)), tau*(i+beete.random())/n
                bluete(xyz(*P(w,s,.005)),.035,{'Blüte f2c230':1,'Blüte d63a2c':0,'Blüte fbf3e6':2,'Blüte 5b7f38':5,'Blüte 8a4fa3':3,'Blüte e8892f':6}[farbe(i,k)],.05)
    # Porcelain hour markers stand above the petals. Each quarter gets
    # a broad gold lozenge, the other eight a short ivory baton.
    for i in range(12):
        a = pi/2-tau*i/12
        if i%3 == 0:
            pts = ((a,.768*r),(a+.077,.864*r),(a,.956*r),(a-.077,.864*r))
            rings(p,[[P(t,s,h) for t,s in pts] for h in (.035,.065)],'Gold')
            p.tube(P(a,.869*r,.067),P(a,.869*r,.086),.051,'Laterne',n=8)
        else:
            p.tube(P(a,.809*r,.068),P(a,.921*r,.068),.031,'Emaille',n=6)
    for stunde,lang,breit,h in ((10+1/6,.5*r,.075,.077),(2.,.74*r,.055,.126)):
        a = pi/2-tau*stunde/12
        e, f = (cos(a),sin(a)), (-sin(a),cos(a))
        def Q(s, t, h):
            u, v = e[0]*s+f[0]*t, e[1]*s+f[1]*t
            return P(atan2(v,u),hypot(u,v),h)
        eck = ((-.12*r,-breit),(lang,-.45*breit),(lang,.45*breit),(-.12*r,breit))
        rings(p,[[Q(s,t,h) for s,t in eck],[Q(s,t,h+.044) for s,t in eck]],'Emaille')
    rings(p,[[P(tau*i/10,.07*r,h) for i in range(10)] for h in (.07,.19)],'Gold')
    for s in (-1,1):
        lamp('Uhr',xyz(*P(pi+.5 if s < 0 else -.5,1.6*r,1.3)),6.6,.32,'ffe3ba',xyz(x,d,z0)).visible_glossy = False


blumenuhr(p,*UHR)
p.draw('Blumenuhr',0,0,0)


def rabatte(weg, breit, tones, dicht=60):
    """A bed of flowers along a line of (x, d, course)."""
    b = city_parts()
    streifen(b,weg,-breit/2,breit/2,'Erde',eben,.045,1,.05)
    b.draw('Beete',0,0,0)
    for (x,d,a),(X,D,A) in zip(weg,weg[1:]):
        for _ in range(round(dicht*breit*hypot(X-x,D-d))):
            t, o = beete.random(), beete.uniform(-.46,.46)*breit
            band = tones[min(len(tones)-1,int((o/breit+.5)*len(tones)))]
            bluete(xyz(x+t*(X-x)-sin(a)*o,d+t*(D-d)+cos(a)*o,INSEL+.05),.05,band,beete.uniform(.06,.12))


rabatte([quer.at(s,-.75) for s in np.linspace(1.2,7.6,16)],.42,(0,1,0))
rabatte([quer.at(s,.72) for s in np.linspace(1.6,7.4,16)],.34,(4,2))
rabatte([anlage.at(s,.72) for s in np.linspace(.6,3.,8)],.36,(3,1))
rabatte([RAND.at(s,1.35) for s in np.linspace(RAND.lang-17.6,RAND.lang-13.4,12)],.36,(0,2,6))
blumen.flush('Quayside planting • Insel')['breeze'] = .2


# --- Lock and weir ----------------------------------------------------------------------------------------------------
group('11  •  Schleuse und Wehr')
KAMMER, OBERTOR, UNTERTOR = 7.2, -9.2, 1.          # the axis of the lock chamber, and its gates
p, z_ = city_parts(), city_parts()
for s,x0,x1 in ((-1,6.02,6.34),(1,8.06,8.6)):      # chamber walls, on the right with a walk along them
    m = (x0+x1)/2
    p.block(m,-4.3,-.78,x1-x0,14.6,2.1,'Uferstein')
    z_.block(m,-4.3,.31,x1-x0+.06,14.7,.08,'Quader')
    q = [(x1 if s < 0 else x0)+t*s*.02 for t in (0,1)]
    for i in range(8):                             # ladders and rubbing strakes
        p.block(q[0],-10.8+1.9*i,-.35,.05,.09,1.1,'Holz')
for d,hoch in ((OBERTOR,INSEL+.02),(UNTERTOR,INSEL+.02)):  # mitre gates, pointing upstream, with a gangway on top
    for s in (-1,1):
        a, b = (KAMMER+s*.86,d), (KAMMER,d-.42)
        c, l = atan2(b[1]-a[1],b[0]-a[0]), hypot(b[0]-a[0],b[1]-a[1])
        f = Teil(p,(a[0]+b[0])/2,(a[1]+b[1])/2,0.,c if s < 0 else c+pi)
        f.block(0,0,hoch-.85,l,.1,1.6,'Stahl grün')
        for u in (-.3,0.,.3):
            f.block(u,-.07,hoch-.42,.05,.05,.72,'Stahl')
        f.block(0,.0,hoch+.0,l+.02,.24,.05,'Steg')
        gelaender(f,[(-l/2,.1,hoch+.02),(0.,.1,hoch+.02),(l/2,.1,hoch+.02)],.24,'Weiß')
        p.vertical(a[0]+s*.05,d+.05,INSEL-.4,INSEL+.32,.07,'Stahl grün',n=8)
    for s in (-1,1):                               # signals for the skippers
        x = KAMMER+s*1.08
        p.vertical(x,d-.9,INSEL,INSEL+1.05,.03,'Eisen',n=6)
        p.block(x,d-.93,INSEL+.95,.14,.08,.34,'Dunkel')
        p.block(x,d-.98,INSEL+1.02,.07,.03,.07,'Signal rot')
for i in range(12):
    for x in (6.18,8.2):
        lathe(p,x,-11.+1.15*i,[(INSEL,.04),(INSEL+.1,.035),(INSEL+.11,.055),(INSEL+.15,.05)],'Eisen',7)
q = Teil(p,8.32,3.05,0.,0.)                        # the road onto the island crosses below the lower gate
q.block(-1.55,0,INSEL+.02,4.6,.92,.16,'Beton')
q.block(-1.55,0,INSEL+.105,4.5,.66,.02,'Asphalt')
for v in (-.44,.44):
    gelaender(q,[(-3.8+.75*i,v,INSEL+.1) for i in range(7)],.26,'Stahl')
q = Teil(p,5.25,-10.2,INSEL,OST_WEST)              # the lock keeper's lodge
q.block(0,0,.31,.86,.72,.74,'Putz weiß')
q.block(0,0,.03,.92,.78,.1,'Quader')
for f,span,uit,k in seiten(q,.86,.72):
    fenster(f,-.2,-uit,.2,.22,.3,'Weiß',2,'Saalfenster','Laden')
    if k == 0:
        tafel(f,.1,.32,.06,.52,-uit-.015,'Laden')
walmdach(q,.86,.72,.68,.34,'Ziegel Bahnhof',.12)
p.draw('Schleuse',0,0,0)
z_.draw('Quay coping',0,0,0)

p = city_parts()
A, B = (-5.9,WEHR+.12), (-9.85,WEHR-.02)           # roller weir between three piers, with a footbridge over it
c, lang = atan2(A[1]-B[1],A[0]-B[0]), hypot(A[0]-B[0],A[1]-B[1])
q = Teil(p,*B,0.,c)
FELD = lang/2
for i in range(3):
    u = min(max(i*FELD,.18),lang-.12)
    q.block(u,.25,-.35,.46,1.7,2.5,'Quader')
    for s in (-1,):
        q.vertical(u,-.6,-1.6,.9,.23,'Quader',n=12)
    q.block(u,.25,.93,.56,1.8,.07,'Quader hell')
    if i < 2:                                      # little houses for the winches
        f = Teil(q,u,.42,.96)
        f.block(0,0,.34,.5,.86,.7,'Ocker')
        for g_,span,uit,k in seiten(f,.5,.86):
            fenster(g_,0.,-uit,.2,.2 if k%2 == 0 else .34,.3,'Weiß',1,'honey')
        walmdach(f,.5,.86,.69,.3,'Ziegel Bahnhof',.09)
for i in range(2):
    u = (i+.5)*FELD
    q.tube((i*FELD+.2,0.,OBER-.02),((i+1)*FELD-.2,0.,OBER-.02),.2,'Stahl grün',n=14)
    for t in np.linspace(-.42,.42,6):
        q.tube((u+t*FELD-.02,0.,OBER-.02),(u+t*FELD+.02,0.,OBER-.02),.215,'Stahl',n=14)
    q.block(u,.72,.95,FELD-.3,.4,.06,'Steg')
    for v in (.54,.9):
        gelaender(q,[(i*FELD+.24+(FELD-.48)*j/3,v,.97) for j in range(4)],.25,'Stahl grün')
p.draw('Wehr',0,0,0)


# --- Castle bridge ----------------------------------------------------------------------------------------------------
group('12  •  Schloßbrücke')
def bogenreihe(p, punkte, breite, felder, kopf, m, rand=None, dick=.1, steps=9):
    """A row of arches between two points. felder lists (from, to, spring line, crown) in metres along it and kopf(s)
    is the top of the wall. Draws both faces, the soffits and the piers between the openings."""
    (x0,d0), (x1,d1) = punkte
    lang_ = hypot(x1-x0,d1-d0)
    q, ende = Teil(p,x0,d0,0.,atan2(d1-d0,x1-x0)), 0.
    h = breite/2
    def pfeiler(a, b, links, rechts):
        f = fuss(q,(a+b)/2)
        for v,k in ((-h,1),(h,-1)):
            q.face([(a,v,f),(b,v,f),(b,v,kopf(b)),(a,v,kopf(a))][::k],m)
        for u,k,z in ((a,-1,links),(b,1,rechts)):
            if z is not None:
                q.face([(u,-h,f),(u,h,f),(u,h,z),(u,-h,z)][::k],m)
    for i,(a,b,kampf,scheitel) in enumerate(felder):
        pfeiler(ende,a,felder[i-1][2] if i else None,kampf)
        bogen_ = [((a+b)/2-(b-a)/2*cos(pi*j/steps),kampf+(scheitel-kampf)*sin(pi*j/steps)**.7) for j in range(steps+1)]
        for (u,z),(U,Z) in zip(bogen_,bogen_[1:]):
            for v,k in ((-h,1),(h,-1)):
                q.face([(u,v,z),(U,v,Z),(U,v,kopf(U)),(u,v,kopf(u))][::k],m)
                if rand:
                    q.face([(u,v-.02*k,z),(U,v-.02*k,Z),(U,v-.02*k,Z+dick),(u,v-.02*k,z+dick)][::k],rand)
            q.face([(U,-h,Z),(u,-h,z),(u,h,z),(U,h,Z)],m)
        ende = b
    pfeiler(ende,lang_,felder[-1][2],None)
    return q


def fuss(q, u):
    """The bottom of a pier: below the river or in the ground."""
    x, d, _ = q.punkt(u,0.)
    return float(pegel(d))-.7 if tiefe(x,d) > -.4 else boden(x,d)-.5


BR0, BR1, BREIT = (-5.4,13.8), (6.2,14.3), 1.7
BRL, WASSER_B = hypot(BR1[0]-BR0[0],BR1[1]-BR0[1]), float(pegel(14.))
_ends = boden(*BR0)+.04, boden(*BR1)+.04
bahn_z = lambda s: float(np.interp(s,(0.,BRL),_ends))+.3*sin(pi*min(1.,max(0.,s/BRL)))
p, w_, z_ = city_parts(), city_parts(), city_parts()
FELDER = (1.2,4.2), (4.65,7.65), (8.1,10.7)
q = bogenreihe(p,(BR0,BR1),BREIT,[(a,b,WASSER_B+.5,bahn_z((a+b)/2)-.4) for a,b in FELDER],lambda s: bahn_z(s)-.02,'Quader','Quader hell',.13,14)
bruecke = Teil(None,*BR0,0.,atan2(BR1[1]-BR0[1],BR1[0]-BR0[0]))
for u in (4.425,7.875):                             # the river piers have round noses and end in lamp plinths
    for v in (-BREIT/2,BREIT/2):
        q.vertical(u,v,WASSER_B-.7,bahn_z(u)-.32,.3,'Quader',n=14)
        q.vertical(u,v,bahn_z(u)-.32,bahn_z(u)-.24,.36,'Quader hell',n=14)
        q.block(u,v*1.02,bahn_z(u)+.02,.42,.26,.56,'Quader hell')
ss = np.linspace(-.2,BRL+.2,26)
w, z = Teil(w_,*BR0,0.,bruecke.lage), Teil(z_,*BR0,0.,bruecke.lage)
for a,b in zip(ss,ss[1:]):
    A, B = bahn_z(a), bahn_z(b)
    w.face([(a,-.55,A),(b,-.55,B),(b,.55,B),(a,.55,A)],'Asphalt')
    for s in (-1,1):
        z.face([(a,s*.69-.14,A+.03),(b,s*.69-.14,B+.03),(b,s*.69+.14,B+.03),(a,s*.69+.14,A+.03)],'Platten')
        for v,k in ((s*(BREIT/2+.05),-s),(s*(BREIT/2-.05),s)):
            q.face([(a,v,A-.03),(b,v,B-.03),(b,v,B+.2),(a,v,A+.2)][::k],'Quader')
        q.face([(a,s*BREIT/2-.075,A+.2),(b,s*BREIT/2-.075,B+.2),(b,s*BREIT/2+.075,B+.2),(a,s*BREIT/2+.075,A+.2)],'Quader hell')
        q.face([(a,s*(BREIT/2+.075),A+.15),(b,s*(BREIT/2+.075),B+.15),(b,s*(BREIT/2+.075),B+.2),(a,s*(BREIT/2+.075),A+.2)][::-s],'Quader hell')
p.draw('Schloßbrücke',0,0,0)
w_.draw('Road bed',0,0,0)
z_.draw('Quay coping',0,0,0)


def strassenbahn(p, x, d, z, turn, wagen=3):
    """A low-floor tram in cream and green."""
    q = Teil(p,x,d,z,turn)
    for i in range(wagen):
        u = (i-(wagen-1)/2)*.94
        q.block(u,0,.13,.9,.35,.17,'Schiffsgrün')
        q.block(u,0,.3,.9,.34,.2,'smoke')
        q.block(u,0,.305,.905,.24,.15,'honey')
        q.block(u,0,.43,.9,.35,.08,'Tuch creme')
        q.block(u,0,.49,.56,.24,.05,'Zink')
        for a in (-.4,-.13,.14,.4):
            for s in (-1,1):
                q.block(u+a,s*.17,.3,.04,.02,.2,'Tuch creme')
        if i < wagen-1:
            q.block(u+.47,0,.28,.06,.3,.32,'Eisen')
    for a,c in (((0,0,.51),(.12,0,.64)),((.12,0,.64),(0,0,.76)),((0,-.12,.76),(0,.12,.76))):
        q.tube(a,c,.009,'Eisen',n=4)


# --- Broich Castle, water tower and Stadthalle ------------------------------------------------------------------------
group('13  •  Schloss Broich')
def schloss_broich():
    """The oval ring wall of the ninth century. Later houses stand inside it, and the gate looks at the bridge."""
    b = city_parts()
    q = Teil(b)
    n, rx, ry, hoch, dick = 40, 2.35, 1.95, .98, .26
    ring = lambda k, z: [((rx+k)*cos(tau*i/n),(ry+k)*sin(tau*i/n),z) for i in range(n)]
    tor = lambda i: tau*(i+.5)/n > 5.42 and tau*(i+.5)/n < 5.86
    aus, inn = (.05,.0,.0), -dick
    E_ = lambda t, k, z: ((rx+k)*cos(t),(ry+k)*sin(t),z)
    zz = lambda i: hoch+.07*sin(2.3*tau*i/n)+.05*sin(5.*tau*i/n+1.)
    for i in range(n):
        j = (i+1)%n
        if tor(i):
            continue
        a, c = tau*i/n, tau*j/n
        E = lambda t, k, z: ((rx+k)*cos(t),(ry+k)*sin(t),z)
        q.face([E(a,.09,-1.1),E(c,.09,-1.1),E(c,0.,zz(j)),E(a,0.,zz(i))],'Burgmauer')
        q.face([E(c,inn,-.1),E(a,inn,-.1),E(a,inn,zz(i)),E(c,inn,zz(j))],'Burgmauer')
        q.face([E(a,0.,zz(i)),E(c,0.,zz(j)),E(c,inn,zz(j)),E(a,inn,zz(i))],'Quader')
        if i%4 == 1:                                # loopholes
            f = Teil(q,0.,0.,0.,(a+c)/2+pi/2)
            r = rx*ry/sqrt((ry*cos((a+c)/2))**2+(rx*sin((a+c)/2))**2)
            tafel(f,-.035,.035,.42,.66,-r-.03,'Dunkel')
    q.face([E_(tau*i/n,inn+.02,0.) for i in range(n)],'Rasen')
    # The gate house in the gap, towards the river.
    a = 5.64
    f = Teil(q,2.35*cos(a),1.95*sin(a),0.,a+pi/2-.12)
    f.block(0,.02,.25,.92,.62,2.6,'Burgmauer')
    satteldach(f,.62,.98,1.55,.42,'Schiefer','Putz weiß',.05,pi/2)
    rundbogen(f,0.,-.29,-.1,.34,.62,'Dunkel','Quader hell',0)
    for u in (-.24,.24):
        fenster(f,u,-.29,.98,.16,.26,'Weiß',1)
    # The high house against the south wall, two storeys and a steep roof.
    h = Teil(q,-.55,-.72,0.,.1)
    h.block(0,0,.72,2.5,1.02,1.9,'Putz weiß')
    for f,span,uit,k in seiten(h,2.5,1.02):
        m = 7 if k%2 == 0 else 3
        for i in range(m):
            for z in ((.62,1.12) if k else (1.12,)):
                fenster(f,((i+.5)/m-.5)*span,-uit,z,.17,.3,'Quader hell',1)
    satteldach(h,1.02,2.5,1.67,.78,'Schiefer','Putz weiß',.07,pi/2)
    for u in (-.7,0.,.7):
        gaube(h,u,-.58,.16,1.6,1.4,.26,.24,'Putz weiß','Schiefer')
    for u in (-1.,.9):
        schornstein(h,u,.08,2.1,2.66,.13)
    h = Teil(q,.72,.92,0.,.28)                      # the service wing at the back
    h.block(0,0,.5,1.7,.72,1.4,'Putz creme')
    satteldach(h,.72,1.7,1.2,.52,'Ziegel alt','Putz creme',.06,pi/2)
    t = Teil(q,-1.72,.3,0.)                         # the stump of the round keep
    lathe(t,0,0,[(-.4,.42),(1.32,.4)],'Burgmauer',18)
    lathe(t,0,0,[(1.3,.46),(1.42,.46)],'Quader hell',18)
    return b


def camera_obscura(h=3.7):
    """The water tower of 1904: a slim brick shaft, the wide tank above it and the little dome with the lens on top."""
    b = city_parts()
    q = Teil(b)
    lathe(b,0,0,[(-.6,.66),(.18*h,.6),(.2*h,.56),(.52*h,.5)],'Backstein',20)
    for z in (.2*h,.36*h):
        lathe(b,0,0,[(z,.6),(z+.05,.6)],'Quader hell',20)
    lathe(b,0,0,[(.52*h,.5),(.6*h,.74),(.62*h,.78),(.8*h,.78)],'Backstein hell',20)
    for z in (.61*h,.79*h):
        lathe(b,0,0,[(z,.82),(z+.05,.82)],'Quader hell',20)
    lathe(b,0,0,[(.81*h,.88),(.84*h,.86),(.92*h,.36)],'Schiefer',20)
    lathe(b,0,0,[(.9*h,.36),(.95*h,.36)],'Weiß',12)
    lathe(b,0,0,[(.95*h,.41),(.975*h,.3),(.995*h,.08)],'Kupfer',12)
    b.vertical(0,0,.98*h,1.03*h,.05,'Zink',n=6)
    for i in range(10):
        f = Teil(q,0.,0.,0.,tau*i/10)
        if cos(f.lage) > -.3:
            rundbogen(f,0.,-.775,.65*h,.2,.32,'Saalfenster','Quader hell',0,5)
            if i%2 == 0:
                for z,r in ((.05*h,.66),(.25*h,.55),(.4*h,.525)):
                    rundbogen(f,0.,-r,z,.15,.32,'smoke','Quader hell',0,5)
    return b


def stadthalle():
    """The concert hall of 1925 by the river: pale stone, a tall row of columns to the water and terraces down to it."""
    b = city_parts()
    q = Teil(b)
    q.block(0,.0,.35,4.4,1.9,2.1,'Quader hell')
    q.block(0,-1.12,.3,3.5,.5,1.8,'Quader hell')
    q.block(0,0,1.44,4.6,2.1,.1,'Weiß')
    walmdach(q,4.4,1.9,1.48,.44,'Schiefer hell',.05)
    for i in range(9):
        u = (i-4)*.42
        tafel(q,u-.12,u+.12,.1,1.02,-1.385,'Saalfenster')
        q.vertical(u+.21,-1.44,.02,1.16,.05,'Weiß',n=8)
    q.vertical(-1.89,-1.44,.02,1.16,.05,'Weiß',n=8)
    for f,span,uit,k in seiten(q,4.4,1.9):
        if k%2:
            for i in range(4):
                fenster(f,(i-1.5)*.44,-uit,.3,.2,.72,'Weiß',1,'honey')
    for i in range(4):
        q.block(0,-1.62-.24*i,-.1-.16*i,3.4+.3*i,.26,.2,'Quader')
    return b


BURG = -7.05, 11.25
HOF = stadt.ground(*BURG)+.3                        # the level of the court inside the ring wall
bd.put(schloss_broich(),'Schloss Broich',*BURG,HOF,.12,flood=.28)
stadt.reserve(*BURG,5.2,4.6,.12)
stadt.put(camera_obscura(4.5),-8.75,18.6,.2,name='Camera Obscura',flood=.25)
stadt.put(stadthalle(),-6.35,25.6,radians(42.),name='Stadthalle',flood=.3)


# --- Church hill ------------------------------------------------------------------------------------------------------
group('14  •  Kirchenhügel')
def petrikirche():
    """St Peter's: a sturdy square tower in the west with a tall spire of slate, a Gothic nave and a choir in the east."""
    b = city_parts()
    q = Teil(b)
    m, h, a = 'Quader', 2.35, .5
    q.block(0,0,h/2-.4,2*a,2*a,h+.8,m)
    for z in (.72,1.5):
        q.block(0,0,z,2*a+.07,2*a+.07,.05,'Quader hell')
    q.block(0,0,h,2*a+.12,2*a+.12,.08,'Quader hell')
    for f,span,uit,k in seiten(q,2*a,2*a):
        for u in (-.2,.2):
            spitzbogen(f,u,-uit,1.62,.17,.5,'Schallloch')
        spitzbogen(f,0.,-uit,.86,.2,.46)
        if k == 0:
            arch(f,0.,-uit-.03,-.02,.34,.6,.17,'Dunkel',6)
        polygon(f,[(-.34,h+.04),(.34,h+.04),(0.,h+.52)],-a-.02,.3,m)   # small gables at the foot of the spire
        lathe(f,0.,-a-.03,[(h+.2,.1),(h+.21,.1)],'Quader hell',8)
    spitze = [(h+.04,.74),(h+.34,.5),(h+.7,.4),(h+2.3,.012)]
    lathe(b,0,0,spitze[:1]+[(h+.36,.5)],'Schiefer',4,pi/4)
    lathe(b,0,0,[(h+.2,.52),(h+.7,.41),(h+2.35,.012)],'Schiefer',8,pi/8)
    b.vertical(0,0,h+2.3,h+2.62,.012,'Gold',n=4)
    lathe(b,0,0,[(h+2.36,.01),(h+2.4,.035),(h+2.44,.01)],'Gold',7)
    l, w = 2.5, 1.9                                 # the nave
    n = Teil(q,a+l/2,0.)
    n.block(0,0,.15,l,w,1.9,m)
    satteldach(n,w,l,1.1,1.05,'Schiefer',m,.06,pi/2)
    for i in range(5):
        u = (i+.5)*l/5-l/2
        spitzbogen(n,u,-w/2,.16,.25,.76)
        n.block(u-l/10,-w/2-.05,.2,.08,.13,1.5,'Quader hell')
        n.face([(u-l/10-.04,-w/2-.115,.95),(u-l/10+.04,-w/2-.115,.95),(u-l/10+.04,-w/2,1.06),(u-l/10-.04,-w/2,1.06)],'Schiefer')
    c = Teil(q,a+l,0.)                              # the choir, lower, with five sides
    c.block(.45,0,.05,.9,1.3,1.7,m)
    satteldach(c,1.3,.9,.9,.74,'Schiefer',None,.05,pi/2,.45)
    ecken = [(.9,-.65),(1.3,-.27),(1.3,.27),(.9,.65)]
    for (e,f),(g_,h_) in zip(ecken,ecken[1:]):
        c.face([(e,f,-.8),(g_,h_,-.8),(g_,h_,.9),(e,f,.9)],m)
        c.face([(e+.04,1.06*f,.87),(g_+.05,1.06*h_,.87),(.9,0.,1.64)],'Schiefer')
        s = Teil(c,(e+g_)/2,(f+h_)/2,0.,atan2(h_-f,g_-e))
        spitzbogen(s,0.,0.,.14,.18,.62)
    spitzbogen(c,.45,-.65,.14,.2,.62)
    return b


def marienkirche():
    """St Mary's of 1928: plain white cubes with narrow tall windows, and a square tower without a spire."""
    b = city_parts()
    q = Teil(b)
    q.block(0,0,.5,2.5,1.2,2.2,'Tuffstein')
    q.block(0,0,1.62,2.58,1.28,.06,'Quader hell')
    for i in range(8):
        u = (i-3.5)*.29
        tafel(q,u-.055,u+.055,.3,1.36,-.615,'Kirchenfenster')
    q.block(1.62,.1,.9,.86,.86,3.8,'Tuffstein')
    q.block(1.62,.1,2.82,.92,.92,.06,'Quader hell')
    t = Teil(q,1.62,.1)
    for f,span,uit,k in seiten(t,.86,.86):
        for i in range(3):
            tafel(f,-.24+.2*i,-.16+.2*i,1.96,2.6,-uit-.014,'Schallloch')
    q.vertical(1.62,.1,2.84,3.3,.014,'Gold',n=4)
    q.block(1.62,.1,3.16,.2,.02,.02,'Gold')
    return b


def fachwerk(f, u0, u1, z0, z1, y, riegel=2, streben=True, m='Balken'):
    """The timber frame of one storey: posts, rails and corner braces, a little proud of the plaster."""
    n = max(2,round((u1-u0)/.3))
    t = .036
    for i in range(n+1):
        u = u0+(u1-u0)*i/n
        tafel(f,u-t/2 if 0 < i else u,u+t/2 if i < n else u,z0,z1,y-.008,m)
    for j in range(riegel+1):
        z = z0+(z1-z0)*j/riegel
        tafel(f,u0,u1,z-t/2,z+t/2,y-.011,m)
    if streben:
        k = (u1-u0)/n
        for a,b in ((u0,u0+k),(u1,u1-k)):
            s = .5*t*(1 if b > a else -1)
            v = [(a-s,z1),(a+s,z1),(b+s,z0),(b-s,z0)]
            f.face([(e,y-.0095,h) for e,h in (v if b < a else v[::-1])],m)


def altstadthaus(p, x, d, z, turn, w, l, n, art, dach, rise=None, giebel=False, s=.46):
    """A house of the old town, w x l on plan and n storeys high: timber-framed, slated or plastered, with green shutters.
    giebel turns the gable to the front."""
    q = Teil(p,x,d,z,turn)
    h, tief = n*s, 1.2
    wand = {'fachwerk':'Putz weiß','schiefer':'Schieferwand'}.get(art,art)
    q.block(0,0,h/2-tief/2,w,l,h+tief,wand)
    q.block(0,0,-tief/2+.04,w+.05,l+.05,tief+.08,'Quader')
    rise = rise or (.62*w if giebel else .52*l)
    laden = 'Laden' if art != 'fachwerk' else None
    for f,span,uit,k in seiten(q,w,l):
        spitz = (k%2 == 0) == giebel
        m = max(2,round(span/.42))
        t, tuer = span/m, los.randrange(m)
        for j in range(n):
            if art == 'fachwerk':
                fachwerk(f,-span/2,span/2,j*s+(.06 if j == 0 else .0),(j+1)*s,-uit,2,j == n-1 or k == 0)
            for i in range(m):
                u = (i+.5)*t-span/2
                if k == j == 0 and i == tuer:
                    tafel(f,u-.09,u+.09,.03,.34,-uit-.024,los.choice(('Laden','Holz','Rot')))
                    tafel(f,u-.12,u+.12,.0,.38,-uit-.014,'Weiß')
                else:
                    fenster(f,u,-uit-.004,(j+.3)*s,.15,.45*s,'Weiß',2 if k == 0 else 1,None,laden if k == 0 or los.random() < .5 else None)
        if spitz:                                   # the gable wall
            polygon(f,[(-span/2,h-.02),(span/2,h-.02),(0.,h+rise-.03)],-uit,.06,wand)
            if art == 'fachwerk':
                for t_ in (.0,.34,.66):
                    b = span/2*(1-t_)
                    tafel(f,-b,b,h+t_*rise-.018,h+t_*rise+.018,-uit-.011,'Balken')
                for u in (-.3*span,-.12*span,.12*span,.3*span):
                    tafel(f,u-.016,u+.016,h,h+rise*(1-2*abs(u)/span)-.03,-uit-.008,'Balken')
            for u in ((-.15*span,.15*span) if span > 1.15 else (0.,)):
                fenster(f,u,-uit-.004,h+.14*rise,.14,.36*s,'Weiß',1,None)
    if giebel:
        satteldach(q,w,l+.08,h,rise,dach,None,.07)
        k = 2*rise/w
    else:
        satteldach(q,l,w+.08,h,rise,dach,None,.07,pi/2)
        k = 2*rise/l
        for i in range(max(1,round(w/.75))):
            m = max(1,round(w/.75))
            gaube(q,((i+.5)/m-.5)*.9*w,-l/2-.07,.3*rise/k+.05,h-.07*k,k,.26,.24,wand,dach)
    schornstein(q,.22*w,.1*l,h+.4*rise,h+rise+.2,.12)


T_PETRI = stadt.ground(9.2,13.)
stadt.put(petrikirche(),8.15,13.2,OST_WEST,name='Petrikirche',flood=.17,haze=.03)
stadt.put(marienkirche(),13.4,15.2,OST_WEST,name='Mariä Geburt',flood=.2,haze=.04)
p = city_parts()
arten, daecher = ('fachwerk','schiefer','fachwerk','Putz weiß','schiefer','fachwerk','Putz creme'), ('Ziegel alt','Schiefer','Ziegel','Schiefer','Ziegel braun','Ziegel')
altstadt = [(7.35,7.9,-.52,1.15,1.1,3,0,1,1),(8.65,7.35,-.4,1.3,1.1,2,1,0,1),(10.05,6.9,-.32,1.25,1.15,3,2,1,0),(11.5,6.5,-.26,1.35,1.1,2,4,0,1),(12.9,6.2,-.2,1.2,1.2,3,5,1,0),(14.4,5.95,-.15,1.4,1.15,2,3,0,1),
            (6.7,9.9,-.7,1.1,1.1,2,3,0,0),(8.2,9.75,-.45,1.2,1.05,2,5,0,1),(9.65,9.35,-.35,1.2,1.05,2,0,1,0),(11.1,9.0,-.3,1.25,1.1,2,1,0,1),(12.6,8.7,-.25,1.3,1.1,3,2,0,0),(14.1,8.4,-.2,1.25,1.1,2,6,1,1),
            (12.4,11.3,-.3,1.2,1.05,2,5,1,1),(13.9,11.,-.25,1.2,1.05,2,4,0,0),(11.3,16.4,-.2,1.3,1.,3,3,0,1),(7.6,16.2,-.35,1.3,1.,3,0,0,0),(15.5,11.4,-.2,1.2,1.1,3,0,1,1)]
for x,d,turn,w,l,n,a,g_,r in altstadt:
    art = arten[a]
    altstadthaus(p,x,d,min(stadt.ground(x+i*.5,d+j*.5) for i in (-1,1) for j in (-1,1)),turn,w,l,n,art,'Schiefer' if art == 'schiefer' and r else daecher[(a+3*r+round(x))%6],None,bool(g_))
    stadt.reserve(x,d,w+.3,l+.3,turn)
p.draw('Altstadt',0,0,0)
stadt.reserve(9.9,11.6,9.,10.)


# --- Town hall, harbour and viaduct -----------------------------------------------------------------------------------
group('15  •  Rathaus und Stadthafen')
def rathaus():
    """The town hall of 1916: four storeys of pale stone under hipped slate, and a square tower of 60 metres beside the river."""
    b = city_parts()
    q = Teil(b)
    m, s, n = 'Rathausstein', .44, 4
    h = n*s+.1
    for u,v,w,l in ((1.95,.2,3.7,1.7),(3.3,-.75,1.1,1.4)):
        f0 = Teil(q,u,v)
        f0.block(0,0,h/2-.6,w,l,h+1.2,m)
        f0.block(0,0,h,w+.12,l+.12,.08,'Quader hell')
        for f,span,uit,k in seiten(f0,w,l):
            c = max(3,round(span/.3))
            for j in range(n):
                for i in range(c):
                    x = ((i+.5)/c-.5)*(span-.1)
                    if j == 0:
                        rundbogen(f,x,-uit,.06,.16,.3,'honey' if los.random() < .5 else 'smoke','Quader hell',0,4)
                    else:
                        fenster(f,x,-uit,j*s+.12,.13,.25,'Quader hell',1)
        walmdach(f0,w,l,h+.04,.62,'Schiefer',.09)
    a, top = .5, 3.9
    q.block(-.35,-.35,top/2-.7,2*a,2*a,top+1.4,m)
    t = Teil(q,-.35,-.35)
    for z in (h,top-1.02,top-.02):
        t.block(0,0,z,2*a+.1,2*a+.1,.06,'Quader hell')
    for f,span,uit,k in seiten(t,2*a,2*a):
        for j in range(6):
            tafel(f,-.05,.05,.25+.42*j,.5+.42*j,-uit-.014,'smoke' if j%3 else 'honey')
        for i in range(3):
            tafel(f,-.29+.23*i,-.17+.23*i,top-.9,top-.16,-uit-.014,'Schallloch')
        g_ = Teil(f,0.,-uit-.02,top-1.32)           # the clock
        g_.face([(.2*cos(tau*i/16),0.,.2*sin(tau*i/16)) for i in range(16)],'Saalfenster')
        g_.face([(-.012,-.008,-.02),(.012,-.008,-.02),(.012,-.008,.15),(-.012,-.008,.15)],'Dunkel')
        g_.face([(-.02,-.01,-.012),(.1,-.01,-.012),(.1,-.01,.012),(-.02,-.01,.012)],'Dunkel')
    t.block(0,0,top+.2,.78,.78,.4,m)
    walmdach(t,.78,.78,top+.4,.42,'Kupfer',.1)
    lathe(t,0,0,[(top+.72,.14),(top+.95,.14)],'Quader hell',8)
    lathe(t,0,0,[(top+.94,.19),(top+1.2,.012)],'Kupfer',8)
    return b


def hafenhaus(w, l, n, s=.42, versatz=0):
    """A white block by the harbour: ribbon windows, glazed balconies, the top floor set back."""
    b = city_parts()
    q = Teil(b)
    for j in range(n):
        k = .0 if j < n-1 else .34
        f0 = Teil(q,-k/2 if versatz else k/2,0.)
        f0.block(0,0,(j+.5)*s-(.5 if j == 0 else 0.),w-k,l-k,s+(1. if j == 0 else 0.),'Beton weiß')
        for f,span,uit,r in seiten(f0,w-k,l-k):
            c = max(2,round(span/.52))
            for i in range(c):
                u = ((i+.5)/c-.5)*(span-.08)
                fenster(f,u,-uit,j*s+(.06 if j == 0 else .12),.62*span/c,.28 if j == 0 else .22,'Zink',1,'honey' if los.random() < .28 else los.choice(('cool','cool','smoke','curtain')))
                if r == 0 and j and (i+j)%2:
                    f.block(u,-uit-.08,j*s+.03,.44*span/c*2,.16,.03,'Beton weiß')
                    tafel(f,u-.42*span/c,u+.42*span/c,j*s+.05,j*s+.17,-uit-.165,'cool')
    return b


stadt.put(rathaus(),4.05,20.9,OST_WEST,name='Rathaus',flood=.35)
for i,(w,l,n,x,d,turn) in enumerate(((1.9,1.2,5,.6,32.6,-.3),(1.7,1.2,6,2.75,31.9,-.24),(1.6,1.2,4,-1.1,36.9,-.35))):
    stadt.put(hafenhaus(w,l,n,.42,i%2),x,d,turn,name='Hafenhaus')

def jolle(p, x, d, turn, farbe, l=1.5):
    """A sailing boat at its berth, the sail furled on the boom."""
    q = Teil(p,x,d,float(pegel(d)),turn)
    ring = lambda k, z: [(-.5*l,-.2*k,z),(.1*l,-.24*k,z),(.5*l*k,-.02,z),(.5*l*k,.02,z),(.1*l,.24*k,z),(-.5*l,.2*k,z)]
    rings(q,[ring(.6,-.12),ring(1.,.2)],farbe)
    q.block(-.02*l,0,.25,.42*l,.26,.12,'Schiffsweiß')
    q.vertical(.08*l,0,.2,2.1,.036,'Weiß',.026,n=5)
    q.tube((.08*l,0,.5),(-.42*l,0,.46),.045,'Tuch creme',n=5)
    for u in (-.48,.47):
        q.tube((.08*l,0,1.9),(u*l,0,.2),.006,'Weiß',n=3)


p = city_parts()
for x,d,turn,farbe in ((.2,27.4,.3,'Schiffsblau'),(1.3,28.6,.2,'Schiffsweiß'),(2.2,27.2,.35,'Schiffsrot'),(-.9,29.4,.25,'Schiffsweiß'),(.9,25.6,.3,'Schiffsweiß'),(2.6,29.4,.2,'Schiffsblau')):
    jolle(p,x,d,turn,farbe)
bd.veil(p,stadt.air(28.),0.,.1).draw('Boote im Hafen',0,0,0)

VIADUKT = [(-31.,49.),(-8.4,42.3),(-1.4,39.8),(1.6,38.8)]
p = city_parts()
kopf_ = lambda q: (lambda s: float(np.interp(q.punkt(s,0.)[1],_d,_z))+.9)
for a,b,n in ((VIADUKT[0],VIADUKT[1],16),(VIADUKT[2],VIADUKT[3],2)):
    q = Teil(None,*a,0.,atan2(b[1]-a[1],b[0]-a[0]))
    lang_, k = hypot(b[0]-a[0],b[1]-a[1]), kopf_(q)
    t = lang_/n
    q = bogenreihe(p,(a,b),.62,[(i*t+.14,(i+1)*t-.14,k((i+.5)*t)-.72,k((i+.5)*t)-.2) for i in range(n)],k,'Viadukt','Backstein hell',.05,8)
    for i in range(n):
        A, B = k(i*t), k((i+1)*t)
        q.face([(i*t,-.33,A),((i+1)*t,-.33,B),((i+1)*t,.33,B),(i*t,.33,A)],'Radweg')
        for s in (-1,1):
            q.face([(i*t,s*.34,A-.06),((i+1)*t,s*.34,B-.06),((i+1)*t,s*.34,B+.1),(i*t,s*.34,A+.1)][::-s],'Quader')
a, b = VIADUKT[1:3]                                 # steel girders over the river
q = Teil(p,*a,0.,atan2(b[1]-a[1],b[0]-a[0]))
lang_, k = hypot(b[0]-a[0],b[1]-a[1]), kopf_(Teil(None,*a,0.,atan2(b[1]-a[1],b[0]-a[0])))
n = 12
for i in range(n):
    u, U = i*lang_/n, (i+1)*lang_/n
    A, B = k(u), k(U)
    q.face([(u,-.3,A),(U,-.3,B),(U,.3,B),(u,.3,A)],'Radweg')
    for v in (-.32,.32):
        for z in (-.3,.2):
            q.tube((u,v,A+z),(U,v,B+z),.035,'Stahl grün',n=4)
        q.tube((u,v,A-.27),(u,v,A+.17),.022,'Stahl grün',n=4)
        q.tube((u,v,A+(-.27 if i%2 else .17)),(U,v,B+(.17 if i%2 else -.27)),.02,'Stahl grün',n=4)
for u in (lang_/2,):
    q.block(u,0,k(u)-1.1,.3,.8,1.6,'Quader')
bd.veil(p,stadt.air(41.),0.,.1).draw('Ruhrviadukt',0,0,0)
stadt.reserve(-20.,46.,24.,1.2,atan2(-6.4,21.6))


# --- Town, works and the plain from the kit ---------------------------------------------------------------------------
group('16  •  Stadt und Emscherland')
def viertel(x, d):
    r, a, b = stadt.rng.random(), WEST.ab(x,d), OST.ab(x,d)
    k = float(groesse(d))
    if a > b:
        if a < 6.*k and d > 24.:
            return 'field' if r < .6 else 'copse' if r < .8 else 'park'
        if d < 40.:
            return 'copse' if r < .42 else 'villas' if r < .84 else 'park'
        return 'villas' if r < .36 else 'copse' if r < .6 else 'quarter' if r < .84 else 'industry'
    if b < 5.*k and d > 36.:
        return 'field' if r < .5 else 'park' if r < .75 else 'copse'
    if d < 30.:
        return 'old' if r < .42 else 'quarter' if r < .95 else 'square'
    if d < 62.:
        return 'quarter' if r < .7 else 'villas' if r < .86 else 'park'
    return 'villas' if r < .4 else 'quarter' if r < .64 else 'copse' if r < .84 else 'industry'


def aquarius(h=3.3):
    """The water tower by Styrum House: a tall round shaft of brick with a wide, pointed cap."""
    b = city_parts()
    lathe(b,0,0,[(-.5,.13*h),(.6*h,.1*h)],'Backstein',16)
    lathe(b,0,0,[(.59*h,.1*h),(.67*h,.16*h),(.84*h,.16*h)],'Backstein hell',16)
    lathe(b,0,0,[(.83*h,.18*h),(.97*h,.03*h),(h,.01*h)],'Schiefer',16)
    return b


def luftschiff(q, l=3.2):
    """The local airship. No lettering on the hull."""
    prof = [(-.5,.012),(-.47,.05),(-.4,.085),(-.28,.118),(-.12,.137),(.05,.142),(.2,.134),(.33,.112),(.42,.08),(.475,.045),(.5,.01)]
    ringe = lambda r0, r1, k: [[(t*l,k*r*l*cos(a),k*r*l*sin(a)) for a in np.linspace(r0,r1,17)[:16]] for t,r in prof]
    rings(q,ringe(0.,tau,1.),'Hülle')
    for a,b in zip(prof[2:8],prof[3:9]):            # a blue band along both sides
        for s in (-1,1):
            f = [(t*l,s*1.006*r*l*cos(w),1.006*r*l*sin(w)) for t,r,w in ((a[0],a[1],-.2),(b[0],b[1],-.2),(b[0],b[1],.12),(a[0],a[1],.12))]
            q.face(f if s < 0 else f[::-1],'Schiffsblau')
    for a in (pi/4,3*pi/4,5*pi/4,7*pi/4):           # fins
        c, s = cos(a), sin(a)
        ecke = lambda u, r, o: (u*l,r*l*c-o*s,r*l*s+o*c)
        for o in (.012,-.012):
            f = [ecke(-.47,.05,o),(ecke(-.3,.11,o)),ecke(-.36,.2,o),ecke(-.47,.2,o)]
            q.face(f[::1 if o < 0 else -1],'Schiffsblau')
    q.block(.08*l,0,-.165*l,.2*l,.07*l,.055*l,'Hülle')
    q.block(.08*l,0,-.16*l,.17*l,.073*l,.026*l,'Saalfenster')
    for u in range(4):
        q.block((.024+.037*u)*l,0,-.165*l,.007*l,.078*l,.039*l,'Schiffsblau')
    q.vertical(-.37*l,0.,.071*l,.099*l,.012*l,'Signal rot',n=6)
    q.tube((.49*l,0.,0.),(.516*l,0.,0.),.011*l,'Emaille',n=6)
    for s in (-1,1):
        q.tube((.03*l,s*.07*l,-.13*l),(.09*l,s*.07*l,-.13*l),.018*l,'Zink',n=7)


stadt.avenue([(6.2,14.3),(8.4,17.4),(10.6,24.),(13.,36.),(17.,56.)],1.3,lamps=False)
stadt.avenue([(-12.8,19.2),(-14.6,23.),(-18.5,32.),(-24.,48.)],1.2,lamps=False)
for name,b,u,d,turn,kw in (
        ('Gasometer',bd.gasometer(3.5),1.,78.,0.,dict(haze=.2,flood=.35)),('Aquarius',aquarius(),-1.5,66.,.2,dict(haze=.17,flood=.3)),
        ('Hochhaus',bd.skyscraper(4.1,1.5,.9,style='slab',tone='e2ddd2',podium=False),10.6,46.,.4,{}),('Hochhaus',bd.skyscraper(4.5,1.5,.9,style='slab',tone='d9cfc0',podium=False),12.4,50.,.4,{}),
        ('Hochhaus',bd.skyscraper(3.9,1.4,.9,style='slab',tone='ece7dc',podium=False),14.1,45.,.4,{}),('Hochhaus',bd.skyscraper(4.2,1.4,.9,style='slab',tone='d2cabd',podium=False),15.9,51.,.4,{}),
        ('Schlot',bd.chimney(4.2,steam=1.7),-3.7,74.,0.,{}),('Schlot',bd.chimney(3.6),-2.95,75.,0.,{}),('Schlot',bd.chimney(3.2,bands=None,tone='a4705c'),-10.6,72.,0.,{}),
        ('Röhrenwerk',bd.hall(4.6,2.6,.95,naves=3,wall='a9705a'),-6.1,64.,.35,{}),('Röhrenwerk',bd.hall(4.2,2.4,.9,naves=3,wall='b98a6c'),.2,72.,.3,{}),
        ('Förderturm',bd.headframe(3.1),5.9,84.,.5,dict(haze=.27)),('Förderturm',bd.headframe(2.9,tone='6f7d88'),-9.4,84.,2.4,dict(haze=.27)),
        ('Styrumer Kirche',bd.church(3.4,wall='brick',roof='slate',cap='slate'),-12.6,52.,OST_WEST,dict(flood=.3))):
    x = u/lens.scale(d,stadt.base(d))
    stadt.put(b,x,d,turn,name=name,**kw)
saat = Random(7)


def ufergehoelz(name, linie_, ds):
    """Trees along the river below the bridge, as round as those of the kit, which only plants among its houses."""
    p = city_parts()
    for d_ in ds:
        x, d, _ = linie_.at(linie_.bei(d_),.5+.8*saat.random())
        if not im_bild(x,d,0.) or any(hypot(x-a,d-b) < r for a,b,r in ((-6.35,25.6,2.9),(-8.75,18.6,1.2),(-5.4,13.8,1.6),(-8.4,42.3,.9),(-1.4,39.8,.9))):
            continue
        z, r, ton = boden(x,d)-.06, .56*float(groesse(d))*saat.uniform(.75,1.2), saat.choice(('4c6d3c','5f8443','75934d','557549'))
        for o,h,q in ((.45,.5,.74),(.5,.75,.68),(.15,1.15,.7)):
            a = saat.uniform(0,tau)
            u, v = x+o*r*cos(a), d+o*r*sin(a)
            rings(p,[[(u+w*q*r*k*cos(tau*i/8+t),v+w*q*r*k*sin(tau*i/8+t),z+r*(h+q*t)) for i in range(8) for k in (saat.uniform(.86,1.1),)] for t,w in ((-.9,.45),(-.35,.94),(.3,.95),(.85,.5))],ton)
    bd.veil(p,stadt.air(sum(ds)/len(ds)),0.,.1).draw(name,0,0,0)


for i,(linie_,d0,d1) in enumerate(((WEST,17.,30.),(WEST,30.,44.),(WEST,44.,62.),(OST,16.,19.),(OST,34.,46.),(OST,46.,62.))):
    ufergehoelz(f'Crown clusters • Ufer {i}',linie_,np.arange(d0,d1,1.3))
stadt.fill(viertel,where=in_stadt,fit=True,walls=('f1ebde','e6d2ae','c9a58a','ab6a53','d9d4c8','efe3cb'),slabs=(4,5,6),roofs=('a8583f','8a4c3c','5a6270','96604a','4d5563'),
           trees=('3f5f33','557a3c','6d8c48','4a6b45','7f9950'),old=('gable','gabled','gable'),floors=(2,3,3),roof=('gable','hip','gable','flat'),lit=.32,lamps=0,rise=.5,leafy=.82)
stadt.stats()
halden = bd.hills('Halden',[(-40,.5),(-24,.55),(-19.6,.5),(-18.4,1.15),(-16.4,1.2),(-15.2,.5),(-9.,.42),(-3.4,.4),(-2.6,.85),(-1.,.9),(0.2,.38),(4.,.4),(7.3,.42),(8.5,1.5),(9.2,1.62),(11.,1.66),(11.8,1.5),(13.2,.5),(16.,.5),(17.6,1.3),(18.6,1.36),(20.,.55),(40,.6)],
                  d=124.,foot=.4215,haze=.24,detail=.72,seed=31,canopy=.05,woods=('4c6b47','7f9058'),lights=(50,-34.,34.))
bd.hills('Köllnischer Wald',[(-40,.9),(-22,1.),(-14,.85),(-8,.8),(-2,.95),(5,1.1),(12,1.25),(18,1.05),(26,1.),(40,.9)],d=150.,foot=.421,haze=.42,detail=.6,seed=9,canopy=.05)
bd.hills('Hohe Mark',[(-40,1.2),(-24,1.3),(-15,1.45),(-6,1.25),(2,1.35),(9,1.6),(17,1.5),(26,1.4),(40,1.3)],d=180.,foot=.4205,haze=.58,detail=.5,seed=5,canopy=.03)
x, d, z = halden.crest(10.4)
kreuz = city_parts()
kreuz.block(0,0,.55,.05,.05,1.1,'Holz')
kreuz.block(0,0,.8,.42,.05,.05,'Holz')
bd.put(kreuz,'Haldenkreuz',x,d,z,0.,haze=.26,paint=True)
p = city_parts()
luftschiff(p,4.1)
LUFT = 100.                                         # painted with the sky, so it keeps its distance to the sun and the roofs on every tab
x, z = lens.at(.5,.352,LUFT)
bd.put(p,'Luftschiff',x,LUFT,z,.3,haze=.1,paint=True)


# --- Banks ------------------------------------------------------------------------------------------------------------
group('17  •  Ufer')
def an(linie, d, o):
    """The point o metres inland from a bank at the depth d, with the course of the bank there."""
    return linie.at(linie.bei(d),o)


huette = lambda d: exp(-((d+33.)/4.6)**2)           # the towpath and the road make room for the boathouse
pfad_o, dohne_o = (lambda d: 2.1+2.7*huette(d)), (lambda d: 4.5+2.1*huette(d))
linie_ab = lambda bank_, o, ds, *rest: Linie([an(bank_,float(d),o(float(d)))[:2] for d in ds]+list(rest),.6)
LEINPFAD = linie_ab(OST,pfad_o,np.arange(-76.,-5.5,2.5),(10.5,-2.4),(10.1,.6),(10.,2.75))      # towpath on the right bank
DOHNE = linie_ab(OST,dohne_o,np.arange(-76.,-8.,2.5),(13.3,-5.),(13.5,-1.4),(13.2,2.),(12.9,4.3))      # the road at the foot of the Kahlenberg
WIESE = linie_ab(WEST,lambda d: 2.5+.35*sin(.21*d),np.arange(-78.,-1.5,2.5),(-12.1,2.4),(-11.7,6.4),(-11.2,10.6),(-10.8,15.4))    # the path through the meadows
ZUFAHRT = Linie([(-5.4,13.8),(-7.8,14.9),(-10.4,16.4),(-12.8,19.2)],.5)       # from the bridge to Broich
GASSE = Linie([(8.3,6.2),(9.6,5.55),(11.15,5.15),(12.6,4.75),(14.2,4.45),(16.4,4.1),(20.5,3.4)],.5)
RAMPE = Linie([(8.98,3.05),(9.9,3.1),(10.8,3.4),(11.6,4.1),(12.,4.9)],.4)
g_, r_, z_ = city_parts(), city_parts(), city_parts()
ganz = lambda linie, n: [linie.at(s) for s in np.linspace(0.,linie.lang,n)]
streifen(g_,ganz(LEINPFAD,130),-.42,.42,'Kies',boden,.05,2,.08)
streifen(g_,ganz(WIESE,140),-.4,.4,'Kies',boden,.05,2,.08)
streifen(r_,ganz(DOHNE,120),-.62,.62,'Asphalt',boden,.06,3,.09)
streifen(r_,ganz(ZUFAHRT,18),-.62,.62,'Asphalt',boden,.07,3,.1)
streifen(r_,ganz(GASSE,26),-.55,.55,'Platten',boden,.07,3,.1)
deck = lambda x, d: boden(x,d)+max(0.,INSEL+.05-boden(x,d))*(1.-float(glatt((x-9.)/2.2)))    # down from the lock bridge
streifen(r_,ganz(RAMPE,14),-.33,.33,'Asphalt',deck,.066,2,.4)
for a,b in ((-.95,-.66),(.66,.95)):
    streifen(z_,ganz(DOHNE,120),a,b,'Platten',boden,.085,1,.1)
    streifen(z_,ganz(ZUFAHRT,18),a,b,'Platten',boden,.095,1,.11)
g_.draw('Gravel',0,0,0)
r_.draw('Road bed',0,0,0)
z_.draw('Quay coping',0,0,0)


def erker(q, u, l, h, wand, dach, glas='honey'):
    """A bay with windows on three sides and a small roof."""
    f = Teil(q,u,-l/2)
    ring = lambda z, o=0.: [(-.42-o,.06,z),(-.24-.5*o,-.3-o,z),(.24+.5*o,-.3-o,z),(.42+o,.06,z)]
    rings(f,[ring(-.3),ring(h)],wand)
    rings(f,[ring(h,.05),ring(h+.05,.05),[(-.2,.06,h+.24),(-.1,.0,h+.24),(.1,.0,h+.24),(.2,.06,h+.24)]],dach)
    fenster(f,0.,-.3,.2,.3,.36,'Weiß',2,glas)
    for s in (-1,1):
        e = Teil(f,s*.33,-.12,0.,s*atan2(.36,.18))
        fenster(e,0.,0.,.2,.2,.36,'Weiß',1,glas)


def villa(p, x, d, turn, art, w=2.7, l=2.1):
    """A villa on the Kahlenberg: plinth, two storeys, a high roof and a terrace towards the river."""
    wand, dach, laden = (('Putz creme','Ziegel','Laden'),('Putz weiß','Schiefer','Laden'),('Putz gelb','Ziegel braun','Weiß'),('Putz rosa','Schiefer dunkel','Weiß'),('Backstein hell','Ziegel alt','Weiß'))[art%5]
    z = max(boden(x+a*w/2,d+b*l/2) for a in (-1,1) for b in (-1,1))-.12
    q = Teil(p,x,d,z,turn)
    s, h = .54, 1.24
    q.block(0,0,-.5,w+.08,l+.08,1.32,'Quader')
    q.block(0,0,.16+(h-.16)/2,w,l,h-.16,wand)
    q.block(0,0,.16+s,w+.05,l+.05,.05,'Quader hell')
    q.block(0,0,h-.02,w+.1,l+.1,.07,'Weiß')
    for f,span,uit,k in seiten(q,w,l):
        m = 5 if k%2 == 0 else 3
        for i in range(m):
            u = ((i+.5)/m-.5)*(span-.16)
            for j in range(2):
                if k == 0 and j == 0 and i in (1,2,3) and art%2 == 0:
                    rundbogen(f,u,-uit,.16,.3,.5,'Saalfenster' if i == 2 else 'cool')
                elif not (k == 0 and art%2 and i in (0,1) and j == 0):
                    fenster(f,u,-uit,.16+j*s+.12,.23,.33,'Weiß',2,'honey' if los.random() < .3 else None,laden if span/m > .5 else None)
    if art%2:
        erker(q,-.3*w,l,.86,wand,dach)
        satteldach(q,l,w,h+.02,1.28,dach,wand,.09,pi/2)
        v = Teil(q,.22*w,-l/2-.04)                 # a gable of timber framing over the terrace
        polygon(v,[(-.55,h),(.55,h),(.55,h+.42),(0.,h+1.06),(-.55,h+.42)],0.,.5,'Putz weiß')
        fachwerk(v,-.55,.55,h+.04,h+.42,0.,1,False)
        fenster(v,0.,-.012,h+.12,.26,.26,'Weiß',1,'honey')
        for t in (-1,1):
            v.face([(t*.64,-.08,h+.33),(t*.64,1.,h+.33),(0.,1.,h+1.12),(0.,-.08,h+1.12)][::t],dach)
    else:
        walmdach(q,w,l,h+.02,1.06,dach,.14)
        for u in (-.5,.5):
            gaube(q,u,-l/2-.14,.34,h+.02,1.06/(.85*(l/2+.14)),.42,.3,wand,dach)
    schornstein(q,.3*w,.12*l,h+.4,h+1.42,.17)
    schornstein(q,-.26*w,.2*l,h+.4,h+1.36,.15)
    q.block(.1*w,-l/2-.5,-.3,1.6,1.,.86,'Quader')   # terrace
    q.block(.1*w,-l/2-.5,.14,1.7,1.08,.05,'Quader hell')
    gelaender(q,[(.1*w-.8,-l/2-.98,.16),(.1*w-.27,-l/2-.98,.16),(.1*w+.27,-l/2-.98,.16),(.1*w+.8,-l/2-.98,.16),(.1*w+.8,-l/2-.1,.16)],.22,'Weiß')
    schirm(q,.1*w+.45,-l/2-.5,.16,('Tuch gelb','Tuch blau','Tuch rot')[art%3],.4,.62)
    tisch(q,.1*w+.42,-l/2-.52,.16,0.,2)


VILLEN = [(-57.5,8.6,0),(-49.,8.9,1),(-41.4,10.2,2),(-33.6,11.2,3),(-25.4,9.4,4),(-17.4,9.,1),(-9.6,9.4,0),(-2.6,11.6,3),(-45.6,15.2,3),(-54.,14.8,2),(-29.6,15.4,0),(-21.4,14.6,1)]
p = city_parts()
haeuser = []
for i,(d_,o,art) in enumerate(VILLEN):
    x, d, _ = an(OST,d_,o)
    haeuser.append((x,d))
    villa(p,x,d,-radians((38.,30.,42.,34.)[i%4]),art,(2.7,2.9,2.6)[i%3])
p.draw('Villen am Kahlenberg',0,0,0)


def mauer(p, weg, o, h, t, m='Uferstein', deckel='Quader'):
    """A low garden wall o metres to the left of a line."""
    for (x,d,a),(X,D,A) in zip(weg,weg[1:]):
        P = lambda q, r, w, e: (q-sin(w)*(o+e),r+cos(w)*(o+e))
        z, Z = boden(*P(x,d,a,0.)), boden(*P(X,D,A,0.))
        for e,k in ((-t/2,1),(t/2,-1)):
            p.face([(*P(x,d,a,e),z-.2),(*P(X,D,A,e),Z-.2),(*P(X,D,A,e),Z+h),(*P(x,d,a,e),z+h)][::k],m)
        p.face([(*P(x,d,a,-t/2-.03),z+h+.004),(*P(X,D,A,-t/2-.03),Z+h+.004),(*P(X,D,A,t/2+.03),Z+h+.004),(*P(x,d,a,t/2+.03),z+h+.004)],deckel)


p = city_parts()
stuecke = [(d0,d1) for d0,d1 in ((-70.,-60.4),(-59.2,-51.),(-49.8,-43.6),(-42.2,-35.4),(-34.,-27.4),(-26.,-19.6),(-18.2,-11.6))]
for d0,d1 in stuecke:
    a, b = DOHNE.bei(d0), DOHNE.bei(d1)
    weg_ = [DOHNE.at(s) for s in np.linspace(a,b,12)]
    mauer(p,weg_,-1.24,.34,.16)
    for x,d,a in (weg_[0],weg_[-1]):                # gate posts
        X, D = x+sin(a)*1.24, d-cos(a)*1.24
        p.block(X,D,boden(X,D)+.2,.26,.26,.7,'Quader')
        p.block(X,D,boden(X,D)+.57,.33,.33,.06,'Quader hell')
p.draw('Gartenmauern',0,0,0)


def bootshaus(p, w_):
    """The rowing club: boat hall below, clubroom with a veranda above, a ramp and a floating stage in front."""
    x, d, a = an(OST,-33.,2.6)
    z = boden(x,d)
    q = Teil(p,x,d,z,-radians(56.))
    w, l = 3.4, 1.7
    q.block(0,0,.18,w-.03,l-.03,.96,'Quader')
    q.block(0,0,.97,w,l,.62,'Putz weiß')
    for f,span,uit,k in seiten(q,w,l):
        if k == 0:
            for i in range(4):
                u = (i-1.5)*.82
                tafel(f,u-.35,u+.35,.03,.56,-uit-.012,'Weiß')
                tafel(f,u-.31,u+.31,.03,.52,-uit-.022,'Schiffsblau')
                for t in (-.1,.1):
                    tafel(f,u+t-.008,u+t+.008,.05,.5,-uit-.03,'Weiß')
        for i in range(7 if k%2 == 0 else 3):
            fenster(f,((i+.5)/(7 if k%2 == 0 else 3)-.5)*(span-.2),-uit,.84,.28,.34,'Weiß',1,'honey' if i%3 != 1 else 'cool')
    q.block(0,-l/2-.28,.7,w+.1,.56,.06,'Steg')      # veranda
    gelaender(q,[((i/6-.5)*w,-l/2-.54,.73) for i in range(7)],.24,'Weiß')
    for i in range(5):
        q.vertical((i/4-.5)*(w-.1),-l/2-.5,-.1,.68,.035,'Weiß',n=6)
    walmdach(q,w,l,1.28,.72,'Ziegel Bahnhof',.24)
    for i in range(4):
        sitzend(q,-1.2+.8*i,-l/2-.25,.8,los.choice(kleidung),.38)
    s = OST.bei(-33.)
    P = [OST.at(s+u,o) for u,o in ((-2.2,-.95),(2.2,-.95),(2.2,-.35),(-2.2,-.35))]
    ring = lambda z: [(x,d,z) for x,d,_ in P]
    rings(w_,[ring(OBER-.05),ring(OBER+.1)],'Steg')
    for u in (-.9,.9):                              # gangways
        a_, b_ = OST.at(s+u,-.4), OST.at(s+u,1.2)
        A, B = (a_[0],a_[1],OBER+.13), (b_[0],b_[1],boden(*b_[:2])+.06)
        c, e = cos(a_[2])*.2, sin(a_[2])*.2
        p.face([(A[0]-c,A[1]-e,A[2]),(A[0]+c,A[1]+e,A[2]),(B[0]+c,B[1]+e,B[2]),(B[0]-c,B[1]-e,B[2])],'Steg')
        p.face([(A[0]-c,A[1]-e,A[2]),(A[0]+c,A[1]+e,A[2]),(B[0]+c,B[1]+e,B[2]),(B[0]-c,B[1]-e,B[2])][::-1],'Steg')
    q.vertical(-w/2-.4,-l/2-.5,-.3,2.7,.022,'Weiß',.014,n=6)
    fahnen.append((*q.punkt(-w/2-.38,-l/2-.5,2.64),.62,('2d5f96','f6f3ea','2d5f96')))


p, w_ = city_parts(), city_parts()
bootshaus(p,w_)
p.draw('Bootshaus',0,0,0)
w_.draw('Bootssteg',0,0,0)


# --- Ships ------------------------------------------------------------------------------------------------------------
group('18  •  Weiße Flotte')
SPANT = (-.5,-.475,-.43,-.36,-.24,-.08,.1,.24,.33,.4,.45,.48,.5)


def fahre(x, d, a, L, B, kraft=.8):
    """Give a moving ship its wake. Returns the place and the course again."""
    FAHRT.append((x+.5*L*cos(a),d+.5*L*sin(a),a,L,.46*B,kraft))
    return x, d, a


def rumpf(q, L, B, kleur, bord, bug, heck, spiegel, band, deck, unten):
    """A hull with its bow towards +u. bord is the height of the rail at the stern, amidships and at the bow."""
    def breit(t):
        if t > .5-bug:
            return max(.05,(1-((t-.5+bug)/bug)**2.3)**.6)
        return 1-(1-spiegel)*max(0.,(-.5+heck-t)/heck)**1.8

    def hoch(t):
        return bord[1]+(bord[2]-bord[1])*max(0.,(t-.05)/.45)**2+(bord[0]-bord[1])*max(0.,(-.1-t)/.4)**2

    def ring(k, z, g=1.):
        seite = [(t*L*g,.5*B*breit(t)*k,z(t)) for t in SPANT]
        return [(u,-v,h) for u,v,h in seite]+[(u,v,h) for u,v,h in seite[::-1]]
    rings(q,[ring(.7,lambda t: -.2,.95),ring(.93,lambda t: .03,.975)],unten,False)
    rings(q,[ring(.93,lambda t: .03,.975),ring(1.,lambda t: hoch(t)-.07)],kleur,False)
    rings(q,[ring(1.,lambda t: hoch(t)-.07),ring(1.03,lambda t: hoch(t)-.05,1.003),ring(1.03,hoch,1.003),ring(.94,hoch,.99)],band,False)
    for a,b in zip(SPANT,SPANT[1:]):
        q.face([(t*L*.99,s*.475*B*breit(t),hoch(t)-.05) for t,s in ((a,-1),(b,-1),(b,1),(a,1))],deck)
    return hoch


def salon(q, u0, u1, b, z, h, felder, glas=('Saalfenster','Saalfenster','honey','cool')):
    """A deck house, glazed all round, with rounded ends."""
    q.block((u0+u1)/2,0,z+h/2,u1-u0,b,h,'Schiffsweiß')
    for s in (-1,1):
        f = Teil(q,(u0+u1)/2,0,z,0. if s < 0 else pi)
        for i in range(felder):
            u = ((i+.5)/felder-.5)*(u1-u0-.1)
            tafel(f,u-.41*(u1-u0)/felder,u+.41*(u1-u0)/felder,.3*h,.84*h,-b/2-.012,los.choice(glas))
    for s,u in ((1,u1),(-1,u0)):
        f = Teil(q,u,0,z,s*pi/2)
        for i in range(3):
            tafel(f,(i-1.5)*.3*b+.02,(i-.5)*.3*b-.02,.3*h,.84*h,-.012,'cool')


def reling(q, u0, u1, b, z, h=.17):
    n = max(2,round((u1-u0)/.4))
    for s in (-1,1):
        for t in (.5,1.):
            q.tube((u0,s*b,z+t*h),(u1,s*b,z+t*h),.009,'Weiß',n=3)
        for i in range(n+1):
            q.block(u0+(u1-u0)*i/n,s*b,z+h/2,.014,.014,h,'Weiß')


def bruecke_(q, u, z, l, b, h):
    """A wheelhouse with windows all round."""
    q.block(u,0,z+.22*h,l,b,.44*h,'Schiffsweiß')
    q.block(u,0,z+.65*h,l-.04,b-.04,.42*h,'cool')
    q.block(u,0,z+.93*h,l,b,.14*h,'Schiffsweiß')
    for s in (-1,.1,1):
        for t in (-1,1):
            q.block(u+s*(l/2-.02),t*(b/2-.02),z+.65*h,.04,.04,.44*h,'Schiffsweiß')
    q.block(u,0,z+h+.02,l+.12,b+.12,.04,'Schiffsblau')


def dampfer(q, L=6.2, B=1.2, gaeste=16, schlot=True):
    """An excursion ship of the white fleet: saloon, sun deck with an awning, wheelhouse and a short funnel."""
    hoch = rumpf(q,L,B,'Schiffsweiß',(.36,.31,.56),.24,.1,.8,'Schiffsblau','Steg','Schiffsblau')
    salon(q,-.43*L,.27*L,B-.2,.26,.38,11)
    q.block(-.07*L,0,.655,.8*L,B-.06,.035,'Schiffsweiß')
    q.block(-.07*L,0,.63,.805*L,B-.04,.018,'Schiffsblau')
    reling(q,-.46*L,.32*L,B/2-.06,.67)
    salon(q,.0*L,.17*L,.72*B,.67,.34,3)
    q.block(.085*L,0,1.025,.2*L,.8*B,.035,'Schiffsweiß')
    bruecke_(q,.235*L,.67,.5,.66*B,.38)
    q.block(-.24*L,0,1.1,.36*L,B-.22,.03,'Tuch creme')   # awning over the sun deck
    for i in range(5):
        q.block((-.24-.144+.072*i)*L,0,1.118,.034*L,B-.215,.012,'Tuch blau')
    for u in (-.41,-.24,-.07):
        for v in (-.4*B,.4*B):
            q.vertical(u*L,v,.67,1.09,.013,'Schiffsweiß',n=4)
    if schlot:
        lathe(q,-.028*L,0,[(.68,.13),(1.4,.12)],'Schiffsblau',12,stretch=.8)
        lathe(q,-.028*L,0,[(1.2,.128),(1.31,.126)],'Schiffsweiß',12,stretch=.8)
        lathe(q,-.028*L,0,[(1.39,.13),(1.44,.125)],'Dunkel',12,stretch=.8)
    q.vertical(.3*L,0,1.05,1.62,.012,'Schiffsweiß',n=4)
    q.block(.3*L,0,1.42,.03,.34,.02,'Schiffsweiß')
    for i in range(gaeste):
        mensch(q,(-.44+.43*(i+.5)/gaeste)*L,(-.27,.24,-.08,.3,.05)[i%5],.67,kleidung[(3*i)%len(kleidung)],.32)
    for u,v in ((.36,.12),(.4,-.1),(.34,-.2)):
        mensch(q,u*L,v,hoch(u)-.05,los.choice(kleidung),.32)
    for i in range(5):
        for s in (-1,1):
            q.tube(((-.35+.13*i)*L,s*(B/2+.02),.2),((-.35+.13*i)*L,s*(B/2+.02),.12),.045,'Gummi',n=6)
    q.tube((-.495*L,0,hoch(-.5)-.04),(-.515*L,0,.95),.012,'Holz',n=4)
    fahnen.append((*q.punkt(-.515*L,0.,.94),.4,('1e2024','b3282d','e0ad3f')))
    lichter.append((q.punkt(-.22*L,0.,1.02),14.))


def achter(q, farbe, L=3.4, n=8):
    """A rowing boat with n at the oars and a cox. The blades are in the water."""
    b = .075
    stationen = [(L/2,.012,0.,.07),(.36*L,.7*b,-.03,.06),(.1*L,b,-.03,.055),(-.3*L,.95*b,-.03,.055),(-.42*L,.6*b,-.03,.06),(-.5*L,.012,0.,.065)]
    ringe = [[(u,-c,o),(u,c,o),(u,.8*c,k),(u,-.8*c,k)] for u,c,k,o in stationen]
    for r,s in zip(ringe,ringe[1:]):
        for i in (0,1,3):
            q.face([r[i],r[(i+1)%4],s[(i+1)%4],s[i]],farbe)
    for i in range(n+1):
        u = (.33-.083*8/n*i)*L if n > 1 else 0.
        m = 'Tuch rot' if i == n else 'Schiffsweiß'
        if n == 1 and i:
            break
        lathe(q,u,0,[(.05,.036),(.17,.046),(.2,.022)],m,6)
        lathe(q,u,0,[(.19,.018),(.22,.029),(.26,.01)],'c1845a',6)
        if i == n:
            break
        for k in ((1 if i%2 else -1),) if n > 1 else (-1,1):
            q.tube((u-.03,0,.15),(u-.11,k*.08,.1),.013,'c1845a',n=4)
            q.tube((u-.11,k*.05,.1),(u-.2,k*.74,.022),.008,'Steg',n=4)
            blatt = [(u-.2,k*.7,.01),(u-.23,k*.84,.01),(u-.19,k*.84,.04),(u-.17,k*.7,.04)]
            q.face(blatt,farbe)
            q.face(blatt[::-1],farbe)


def ruderboot(q, farbe, leute=2, L=1.25):
    """A broad wooden boat for hire."""
    stationen = [(L/2,.02,.06,.2),(.36*L,.15,-.03,.16),(.08*L,.22,-.05,.14),(-.3*L,.2,-.05,.14),(-.5*L,.13,-.02,.16)]
    aussen = [[(u,-b,o),(u,b,o),(u,.6*b,k),(u,-.6*b,k)] for u,b,k,o in stationen]
    for r,s in zip(aussen,aussen[1:]):
        q.face([r[1],r[2],s[2],s[1]],farbe)
        q.face([r[3],r[0],s[0],s[3]],farbe)
        q.face([(r[0][0],.86*r[0][1],.03),(r[1][0],.86*r[1][1],.03),(s[1][0],.86*s[1][1],.03),(s[0][0],.86*s[0][1],.03)][::-1],'Holz')
        for i,k in ((0,1),(1,-1)):
            e = [r[i],s[i],(s[i][0],.84*s[i][1],s[i][2]),(r[i][0],.84*r[i][1],r[i][2])]
            q.face(e[::-k],'Weiß')
            q.face([(s[i][0],.84*s[i][1],s[i][2]),(r[i][0],.84*r[i][1],r[i][2]),(r[i][0],.84*r[i][1],.03),(s[i][0],.84*s[i][1],.03)][::k],'Holz')
    q.face(aussen[-1][::-1],farbe)
    for u in (-.18,.12):
        q.block(u*L,0,.1,.1,.36,.02,'Steg')
    for i in range(leute):
        sitzend(q,(-.18,.12)[i]*L,0.,.11,kleidung[(4*i+round(9*L)+len(farbe))%len(kleidung)],.38)
    for k in (-1,1):
        q.tube((.03*L,k*.1,.22),(-.1*L,k*.62,.02),.009,'Steg',n=4)


def schwan(q):
    lathe(q,0,0,[(-.01,.03),(.02,.07),(.05,.075),(.08,.045),(.095,.01)],'Schwan',8)
    q.tube((-.03,0,.05),(-.13,0,.09),.04,'Schwan',tip=.008,n=6)
    q.tube((.05,0,.05),(.095,0,.12),.022,'Schwan',tip=.014,n=5)
    q.tube((.095,0,.12),(.08,0,.175),.014,'Schwan',tip=.012,n=5)
    q.tube((.075,0,.18),(.115,0,.172),.017,'Schwan',tip=.01,n=5)
    q.tube((.113,0,.172),(.135,0,.165),.008,'Tuch gelb',tip=.002,n=4)


p = city_parts()
dampfer(Teil(p,*fahre(1.3,-36.,-.78,6.4,1.24)[:2],OBER,-.78),6.4,1.24)
p.draw('Ausflugsschiff • unterwegs',0,0,0)
p, w_ = city_parts(), city_parts()
KAI = atan2(-2.6,3.6)                               # the landing stage lies along the left front of the island
dampfer(Teil(p,-2.95,-17.15,OBER,KAI+pi),5.8,1.14,9,False)
q = Teil(w_,-2.32,-16.27,OBER,KAI)
q.block(0,0,.08,4.4,.5,.2,'Steg')
wartende = Teil(p,-2.32,-16.27,OBER,KAI)
for i,u in enumerate((-1.89,-1.56,-1.06,-.86,-.38,.06,.49,.77,1.39,1.74)):
    v, h = .077*(-1)**i,.269 if i in (1,3,6) else .362
    wartende.tube((u,v,.18),(u,v,.18+.43*h),.031,'Schiffsblau',n=5)
    wartende.tube((u,v,.18+.42*h),(u,v,.18+.8*h),.053,kleidung[i],.042,n=6)
    wartende.vertical(u,v,.18+.8*h,.18+.97*h,.033,'d9a27c',n=6)
    wartende.vertical(u,v,.18+.93*h,.18+1.04*h,.041,haare[i%len(haare)],.025,n=6)
    if i in (0,4,8):
        wartende.block(u+.082,v,.241,.087,.069,.124,'Tuch gelb')
for u in (-2.1,-.7,.7,2.1):
    p.vertical(*q.punkt(u,-.2)[:2],OBER-.6,OBER+.75,.05,'Holz',n=8)
    p.vertical(*q.punkt(u,-.2)[:2],OBER+.74,OBER+.79,.06,'Weiß',n=8)
    wartende.vertical(u,-.2,.788,.894,.041,'Laterne',n=7)
    wartende.vertical(u,-.2,.894,.94,.069,'Schiffsblau',.022,n=7)
    lichter.append((q.punkt(u,-.055,.82),1.15))
for u in (-1.2,1.1):
    a_, b_ = q.punkt(u,.22,.19), q.punkt(u,1.02,INSEL-OBER+.07)
    e = cos(KAI)*.2, sin(KAI)*.2
    f = [(a_[0]-e[0],a_[1]-e[1],a_[2]),(a_[0]+e[0],a_[1]+e[1],a_[2]),(b_[0]+e[0],b_[1]+e[1],b_[2]),(b_[0]-e[0],b_[1]-e[1],b_[2])]
    p.face(f,'Steg')
    p.face(f[::-1],'Steg')
    for s in (-1,1):
        gelaender(p,[(a_[0]+s*e[0],a_[1]+s*e[1],a_[2]),(b_[0]+s*e[0],b_[1]+s*e[1],b_[2])],.24,'Weiß')
w_.draw('Landungssteg',0,0,0)
p.draw('Ausflugsschiff • am Steg',0,0,0)
p = city_parts()
q = Teil(p,KAMMER,-4.4,OBER,pi/2-.02)               # a motor yacht on its way through the lock
rumpf(q,2.3,.78,'Schiffsweiß',(.26,.24,.36),.34,.1,.82,'Holz','Steg','Schiffsrot')
salon(q,-.55,.35,.52,.2,.3,3)
bruecke_(q,-.2,.5,.42,.46,.26)
for x,d,a,m,n in ((-3.2,-47.5,1.42,'Tuch gelb',8),(4.6,-24.6,-1.36,'Tuch rot',8),(-5.6,-35.5,1.7,'Schiffsblau',1)):
    L = 3.5 if n > 1 else 1.9
    fahre(x,d,a,L,.2,.42 if n > 1 else .3)
    achter(Teil(p,x,d,OBER+.02,a),m,L,n)
for x,d,a,m,n in ((-7.4,-22.6,.5,'Schiffsrot',2),(-8.2,-27.4,1.2,'Schiffsgrün',2),(-.6,-55.4,.35,'Schiffsblau',2)):
    ruderboot(Teil(p,x,d,OBER,a),m,n)
s = OST.bei(-33.)
for i,m in enumerate(('Tuch gelb','Schiffsrot','Schiffsweiß')):   # boats by the club's stage
    x, d, a = OST.at(s-1.5+1.45*i,-1.22)
    ruderboot(Teil(p,x,d,OBER,a+(-1)**i*.05),m,0,1.15)
teich = Random(5)
for x,d,n in ((-7.2,-41.6,4),(-3.6,-60.6,3),(5.2,-37.4,2),(-8.9,-12.2,3)):
    for i in range(n):
        schwan(Teil(p,x+.62*i+teich.uniform(-.2,.2),d+teich.uniform(-.9,.9),OBER+.012,teich.uniform(0,tau),1.25))
p.draw('Ruderer und Schwäne',0,0,0)
wasser()


# --- Trees, reeds and flowers -----------------------------------------------------------------------------------------
group('19  •  Bäume und Wiesen')
laub = Batch([foliage('Laub '+h,h) for h in
              ('2f4a2a','40642f','587f38','759842','9db253','4f7048','7b9a55','9fb062','bcc27a','37603a','6a8b3f','a99a4e','c9ad5a')])
astwerk, garten = city_parts(), Random(1300)
linde, platane, pappel_, weide_, eiche, strauch, schilf_ = (0,1,2,3), (1,2,6,7,3), (1,9,2,3), (5,6,7,8), (0,1,9,10), (2,3,4,7), (6,7,10,3,11,12)


def buschel(p, r, h, tint, n, blatt=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+garten.uniform(-.4,.4), garten.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        end = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(end,1.08-blatt)
        mid, t = base.lerp(end,.52)+up*.1*h*blatt, side*r*blatt*garten.uniform(.2,.33)
        laub.face([base,mid-t,end,mid+t],garten.choice(tint[1:] if u > .15 else tint[:2]))
        for _ in range(3):
            q = p.lerp(end,garten.uniform(.35,1.05))
            e = q+(out*.3+side*garten.choice((-.42,.42))+up*garten.uniform(-.3,.24))*r*blatt
            w = (e-q).cross(up).normalized()*r*blatt*garten.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*blatt
            laub.face([q,m-w,e,m+w],garten.choice(tint[1:] if u > -.1 else tint[:2]))


def kern(x, d, z, r, h, tone):
    """The shaded inside of a crown, a dented ball that the leaves cover."""
    ringe = [(-.92,.42),(-.5,.86),(.05,1.),(.55,.83),(.95,.36)]
    reihen = [[xyz(x+r*w*k*cos(tau*i/9+t),d+r*w*k*sin(tau*i/9+t),z+h*t) for i in range(9) for k in (garten.uniform(.82,1.12),)] for t,w in ringe]
    for a,b in zip(reihen,reihen[1:]):
        for i in range(9):
            laub.face([a[i],a[(i+1)%9],b[(i+1)%9],b[i]],tone)
    laub.face(reihen[-1],tone)
    laub.face(reihen[0][::-1],tone)


def baum(x, d, h, breit=1., tint=linde, zweige=20, n=9, blatt=.86, z=None, stamm=.34):
    z = boden(x,d) if z is None else z
    span = TreeSpan(x,d,z,laub,astwerk)
    astwerk.tube((x,d,z-.12),(x,d,z+.44*h),.027*h,'Bark',.015*h,6)
    kern(x,d,z+h*(stamm+.95)/2,.205*h*breit,.26*h*(1.2-stamm)/.86,tint[1])
    zweige, n = (round(1.1*zweige), n) if h > 2.4 else (round(.8*zweige), max(6,n-2))
    for j in range(zweige):
        t, a = (j+.5)/zweige, 2.4*j+garten.uniform(-.2,.2)
        w = breit*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(stamm+(.86-stamm)*t)
        if j%2 == 0:
            astwerk.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*garten.uniform(.16,.2)*(18/zweige)**.36
        buschel(xyz(*c),k*breit,k,tint,n,blatt)
    span.finish()


def pappel(x, d, h):
    z = boden(x,d)
    span = TreeSpan(x,d,z,laub,astwerk)
    astwerk.tube((x,d,z-.12),(x,d,z+.8*h),.02*h,'Bark',.004*h,5)
    kern(x,d,z+.46*h,.075*h,.36*h,9)
    for j in range(32):
        t, a = (j+.5)/32, 2.4*j
        w = h*.085*min(1.,3.4*(t+.08))*(1.08-t)**.55
        buschel(xyz(x+w*cos(a),d+w*sin(a),z+h*(.09+.85*t)),h*.068*(1.15-.6*t),h*.088,pappel_,5)
    span.finish()


def weide(x, d, h, neig=0.):
    """A weeping willow, long shoots hanging down to the water."""
    z = boden(x,d)
    span = TreeSpan(x,d,z,laub,astwerk)
    X = x+neig*.16*h
    astwerk.tube((x,d,z-.15),(X,d,z+.46*h),.04*h,'Bark',.026*h,7)
    for j in range(46):
        a, s_ = 2.4*j, sqrt((j+.6)/46)
        c = Vector((X+.4*h*s_*cos(a),d+.36*h*s_*sin(a),z+h*(1.-.3*s_*s_)))
        if j%3 == 0:
            astwerk.tube((X,d,z+.44*h),tuple(c-Vector((0,0,.05*h))),.013*h,'Bark',.004*h,4)
        buschel(xyz(*c),.1*h,.075*h,weide_,5,1.)
        lang_, glied = h*(.16+.42*s_*garten.uniform(.75,1.1)), .11*h
        n, seite = max(2,round(lang_/glied)), xyz(-sin(a),cos(a),0)
        for i in range(n):                          # each shoot is a chain of slender leaves
            for o in (-.045*h,.05*h):
                q = xyz(*c)+seite*(o+garten.uniform(-.02,.02)*h)-up*glied*(i+garten.uniform(-.1,.2))+xyz(cos(a),sin(a),0)*.012*h*i
                e = q-up*glied*1.25+seite*garten.uniform(-.02,.02)*h
                w = seite*h*garten.uniform(.017,.027)
                m = q.lerp(e,.42)
                laub.face([q,m-w,e,m+w],garten.choice(weide_[1:] if i < 2 else weide_[:3]))
    span.finish()


def busch(x, d, r, tint=None, z=None):
    z = boden(x,d)-.02 if z is None else z
    span = TreeSpan(x,d,z,laub,astwerk)
    tint = tint or garten.choice((linde,weide_,strauch))
    for j in range(11):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/11)
        buschel(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*garten.uniform(.7,1.)),.44*r,.38*r,tint,9,.86)
    span.finish()


def pflanzen(naam='Crown clusters'):
    """Hand over what has been planted so far."""
    global astwerk
    astwerk.draw(naam+' • Äste',0,0,0)
    astwerk = city_parts()
    laub.flush(naam)['breeze'] = .34


belegt = [(x,d,1.9) for x,d in haeuser]+[(*an(OST,-33.,2.6)[:2],2.2)]


def frei(x, d, r):
    """Room for a tree: off the paths and roads, clear of houses and of the other trees."""
    return (abs(LEINPFAD.ab(x,d)) > .5+.45*r and abs(DOHNE.ab(x,d)) > 1.1+.5*r and abs(WIESE.ab(x,d)) > .5+.4*r and abs(ZUFAHRT.ab(x,d)) > 1.+.4*r
            and abs(GASSE.ab(x,d)) > .7+.4*r and abs(RAMPE.ab(x,d)) > .5+.4*r and all(hypot(x-a,d-b) > c+r for a,b,c in belegt))


def setze(art, x, d, r, *was, **mehr):
    belegt.append((x,d,r))
    art(x,d,*was,**mehr)


# The island: small round trees along the quay, two larger ones at the ends of the pavilion.
for s,h in ((RAND.lang-23.4,.95),(RAND.lang-21.9,.95),(RAND.lang-13.,.95),(RAND.lang-11.6,.95),(RAND.lang-10.2,.95)):
    x, d, _ = RAND.at(s,1.42)
    baum(x,d,h,.98,platane,12,8,1.,INSEL,.5)
for x,d,h,b in ((-4.9,2.6,1.8,1.),(-3.3,5.4,1.5,1.05),(3.9,3.4,1.7,1.),(5.15,-1.6,1.2,.95)):
    baum(x,d,h,b,linde,18,9,.9,INSEL)
for x,d,r_ in ((-5.6,-2.6,.3),(-5.2,.4,.34),(4.9,1.6,.3),(5.3,-3.4,.26)):
    busch(x,d,r_,linde,INSEL)
pflanzen()
# West bank.
for d,o,h in ((-63.,.7,3.),(-53.5,.55,2.9),(-43.6,.6,2.7),(-31.6,.5,2.5),(-19.4,.55,2.4),(-7.6,.6,2.1)):
    x, y, _ = an(WEST,d,o)
    setze(weide,x,y,.4*h,h,1.)
for d,o,r_ in ((-58.6,.5,.42),(-49.,.5,.4),(-47.4,.7,.34),(-39.4,.5,.42),(-36.6,.55,.36),(-27.,.5,.4),(-24.6,.6,.36),(-14.6,.55,.4),(-12.8,.6,.32),(-3.6,.6,.34),(2.6,.7,.36),(5.2,.7,.32)):
    x, y, _ = an(WEST,d,o)
    setze(busch,x,y,r_,r_)
for x,d,h,art in ((-13.2,-57.4,3.9,'e'),(-9.9,-66.5,3.4,'e'),(-15.6,-46.,3.2,'e'),(-13.9,-44.2,2.8,'l'),(-17.6,-31.5,3.1,'e'),(-15.8,-30.4,2.6,'l'),(-18.9,-14.6,2.6,'e'),(-17.4,-13.4,2.8,'e'),(-19.6,-12.2,2.4,'l'),
                  (-15.2,10.6,2.4,'p'),(-16.3,11.,2.7,'p'),(-17.4,11.4,2.5,'p'),(-18.5,11.8,2.8,'p'),(-19.6,12.2,2.6,'p'),(-20.7,12.6,2.7,'p'),(-21.8,13.,2.6,'p'),
                  (-12.7,8.,1.8,'l'),(-13.,11.6,1.8,'l'),(-12.5,14.4,1.7,'l'),(-10.2,12.9,1.6,'l'),(-10.,8.8,1.7,'l'),(-13.4,4.6,1.9,'l'),(-10.4,5.,1.7,'e')):
    if art == 'p':
        setze(pappel,x,d,.35,h)
    else:
        setze(baum,x,d,.3*h,h,1.12,eiche if art == 'e' else linde,24 if h > 2.5 else 18,10)
for i in range(11):                                 # a field hedge across the meadow
    busch(-13.7-.72*i+garten.uniform(-.12,.12),-24.4+.34*i+garten.uniform(-.16,.16),garten.uniform(.34,.52),strauch if i%3 else linde)
pflanzen()
obst = [(-15.2-1.5*i+.35*(j%2),-5.4+1.9*j) for i in range(4) for j in range(5)]      # an orchard in rows
for x,d in obst:
    if frei(x,d,.3):
        setze(baum,x+garten.uniform(-.1,.1),d+garten.uniform(-.1,.1),.5,garten.uniform(1.05,1.3),1.2,strauch if garten.random() < .4 else linde,12,8,1.,None,.42)
# East bank: planes between towpath and road, gardens on the slope, woods above them.
for d in np.arange(-70.,-9.,3.4):
    x, y, _ = an(OST,d,(pfad_o(d)+dohne_o(d))/2-.03)
    if abs(d+33.) > 4.4:
        belegt.append((x,y,.6))
        baum(x,y,garten.uniform(1.75,2.05),.95,platane,16,9,.95)
for d,o,h in ((-60.,.5,2.5),(-45.4,.5,2.4),(-19.6,.55,2.2)):
    x, y, _ = an(OST,d,o)
    setze(weide,x,y,.4*h,h,-1.)
for d,o,r_ in ((-66.,.5,.4),(-55.4,.5,.42),(-52.,.6,.36),(-41.,.5,.4),(-39.4,.6,.32),(-26.6,.5,.42),(-24.,.6,.34),(-15.4,.55,.36),(-12.4,.6,.4),(-6.6,.7,.34),(-1.4,.9,.3),(5.6,.9,.36),(7.4,1.,.34)):
    x, y, _ = an(OST,d,o)
    setze(busch,x,y,r_,r_)
pflanzen()
for d,o,h in ((-61.4,7.4,2.4),(-53.6,7.2,2.),(-45.6,7.6,2.1),(-38.,8.4,2.),(-29.6,8.6,2.1),(-21.4,7.4,2.),(-13.6,7.4,2.),(-5.6,8.4,1.9)):   # one tree between every two villas
    x, y, _ = an(OST,d,o)
    setze(baum,x,y,.3*h,h,1.05,garten.choice((linde,eiche,platane)),20,10)
wald = 0
for _ in range(4000):
    d, o = garten.uniform(-68.,4.), garten.uniform(7.,20.)
    x, y, _ = an(OST,d,o)
    if o > 11.5+1.8*sin(.4*d) and im_bild(x,y,-.4) and frei(x,y,.62) and wald < 38:
        wald += 1
        h = garten.uniform(1.9,2.9)
        belegt.append((x,y,.5))
        baum(x,y,h,1.12,garten.choice((linde,eiche,eiche,platane)),14,9,1.05)
pflanzen()
for _ in range(900):                                # shrubs in the gardens
    d, o = garten.uniform(-66.,-2.), garten.uniform(6.2,11.6)
    x, y, _ = an(OST,d,o)
    if im_bild(x,y,-.3) and frei(x,y,.3) and len(belegt) < 330:
        setze(busch,x,y,.36,garten.uniform(.24,.4),garten.choice((linde,strauch,eiche)))
for x,d,h in ((15.4,2.6,1.6),(17.4,1.4,1.8),(19.,2.4,1.7),(11.2,.8,1.7),(11.6,-2.4,1.8),(15.2,-.6,1.7),(18.8,-3.4,2.1),(10.9,7.2,1.15)):
    if frei(x,d,.4):
        setze(baum,x,d,.3*h,h,1.05,garten.choice((linde,platane)),17,9,.95)
for x,d,h in ((11.6,-62.4,2.6),(13.4,-58.6,2.4),(9.4,-66.,2.3),(14.4,-52.6,2.4),(13.6,-64.8,2.7),(15.6,-60.6,2.5),(16.2,-55.4,2.3),(10.2,-70.,2.4)):       # the corner next to the viewer
    if frei(x,d,.5):
        setze(baum,x,d,.3*h,h,1.1,garten.choice((linde,eiche)),20,10)
for x,d in ((9.6,-60.6),(10.6,-59.2),(12.2,-60.6),(8.6,-62.6),(11.,-64.4),(12.9,-55.6),(13.8,-61.),(9.,-57.8),(7.9,-66.4),(12.4,-66.8),(15.2,-63.2),(11.6,-56.6)):
    busch(x,d,garten.uniform(.3,.46),garten.choice((strauch,linde)))
for x,d,r_ in ((5.2,16.6,.4),(4.4,17.6,.46),(3.7,18.4,.4),(3.2,19.6,.38),(6.55,7.3,.42),(6.75,8.5,.45),(7.55,6.7,.5),(7.05,7.05,.56),(8.1,6.5,.36),(6.2,10.4,.5),(6.3,11.7,.44)):       # below the first houses of the old town
    busch(x,d,r_)
pflanzen()

def halme(x, d, h, n=6):
    z = boden(x,d)
    for _ in range(n):
        a, b, k = x+garten.uniform(-.16,.16), d+garten.uniform(-.12,.12), h*garten.uniform(.55,1.2)
        root, w = xyz(a,b,z-.03), xyz(1,garten.uniform(-.7,.7),0)*.018
        laub.face([root-w,root+w,root+up*k+xyz(garten.uniform(-.1,.12),0,0)],garten.choice((2,3,4,7,10,11)))


def schilf(x, d, h=.6, n=12):
    z = max(OBER,boden(x,d))-.06
    for _ in range(n):
        a, b, k = x+garten.uniform(-.3,.3), d+garten.uniform(-.24,.24), h*garten.uniform(.6,1.15)
        root = xyz(a,b,z)
        beug, w = xyz(garten.uniform(-.06,.2)*k,garten.uniform(-.1,.1)*k,0), xyz(1,garten.uniform(-.6,.6),0)*.02
        laub.face([root-w,root+w,root+up*k+beug],garten.choice(schilf_[:4]))
        if garten.random() < .35:
            top = root+up*(k+.08)+beug
            laub.face([top-w*.9,top+w*.9,top+up*.14+w*.4,top+up*.14-w*.4],garten.choice((11,12)))


for linie_,d0,d1,lucken in ((WEST,-72.,-2.,()),(OST,-72.,-4.,((-36.,-29.8),))):
    for d in np.arange(d0,d1,.42):
        if sin(.5*d+(1. if linie_ is OST else 0.))+.5*sin(1.3*d) > -.25 and not any(a < d < b for a,b in lucken):
            x, y, _ = an(linie_,d,garten.uniform(-.28,.12))
            schilf(x,y,garten.uniform(.42,.66))
n = 0
for _ in range(9000):
    x, d = garten.uniform(-21.,-6.), garten.uniform(-72.,8.)
    o = WEST.ab(x,d)
    if o > .8 and im_bild(x,d,.3) and abs(WIESE.ab(x,d)) > .55 and (d < -52. or sin(.55*x-.3*d)+sin(.8*d+.3*x) > .3) and n < 1500:
        n += 1
        halme(x,d,.3 if n%5 == 0 else .19,5)
laub.flush('Crown clusters • Schilf und Gras')['breeze'] = .3
blumen = Batch([foliage('Wiese '+h,h) for h in ('d9452f','f3c936','f8f1e2','8f6bb0','5d86c4','e88fb0')])
for i in range(2100):
    links = i < 1500
    x, d = (garten.uniform(-21.,-6.),garten.uniform(-70.,8.)) if links else (garten.uniform(6.,16.),garten.uniform(-70.,-46.))
    if (WEST.ab(x,d) > 1. and abs(WIESE.ab(x,d)) > .6 if links else DOHNE.ab(x,d) < -2.1) and im_bild(x,d,.2) and sin(.42*x+.2*d+1.)+sin(.5*d-.35*x) > (.55 if links else -.4):
        tint = garten.choice((0,1,1,2,2,3,5))
        for _ in range(6):
            e, f = x+garten.uniform(-.34,.34), d+garten.uniform(-.24,.24)
            q, r_ = xyz(e,f,boden(e,f)+garten.uniform(.1,.24)), garten.uniform(.028,.044)
            for k in range(2):
                g_ = .4+pi*k/2
                blumen.face([q+xyz(cos(g_)*u*r_,sin(g_)*u*r_,v*r_) for u,v in ((-1,0),(0,-.7),(1,0),(0,.7))],tint)
blumen.flush('Quayside planting • Wiese')['breeze'] = .2


def hecke(weg, o, h=.42, b=.26):
    """A clipped hedge o metres to the left of a line."""
    p = city_parts()
    for (x,d,a),(X,D,A) in zip(weg,weg[1:]):
        P = lambda q, r, w, e: (q-sin(w)*(o+e),r+cos(w)*(o+e))
        e0, e1, f0, f1 = P(x,d,a,-b/2), P(x,d,a,b/2), P(X,D,A,-b/2), P(X,D,A,b/2)
        z, Z = boden(*P(x,d,a,0.)), boden(*P(X,D,A,0.))
        for (i,j) in ((e0,f0),(f1,e1)):
            zi, zj = (z,Z) if i is e0 else (Z,z)
            p.face([(*i,zi-.1),(*j,zj-.1),(*j,zj+h),(*i,zi+h)],'Hecke')
        p.face([(*e0,z+h),(*f0,Z+h),(*f1,Z+h),(*e1,z+h)],'Hecke')
        for _ in range(round(34*hypot(X-x,D-d))):
            t, e, w = garten.random(), garten.uniform(-b/2,b/2), garten.uniform(.3,1.)*h
            if garten.random() < .5:
                w = h
            else:
                e = -b/2*(1 if garten.random() < .8 else -1)
            q = xyz(x+t*(X-x)-sin(a)*(o+e),d+t*(D-d)+cos(a)*(o+e),z+t*(Z-z)+w)
            r_, g_ = garten.uniform(.05,.085), garten.uniform(0,pi)
            s_ = xyz(cos(g_),sin(g_),0)*r_
            laub.face([q-s_,q+up*r_*.5,q+s_,q+up*r_*1.3],garten.choice((1,2,2,3,10)))
    p.draw('Clipped hedges',0,0,0)


for d0,d1 in stuecke:                               # hedges behind the garden walls
    hecke([DOHNE.at(s) for s in np.linspace(DOHNE.bei(d0+.2),DOHNE.bei(d1-.2),12)],-1.6)
laub.flush('Clipped hedges • Laub')['breeze'] = .1


# --- People, traffic and flags ----------------------------------------------------------------------------------------
group('20  •  Menschen und Verkehr')
def radler(p, x, d, z, turn, shirt, k=1.05):
    """Somebody on a bicycle."""
    q = Teil(p,x,d,z,turn,k)
    for u in (-.13,.13):
        q.tube((u,-.008,.09),(u,.008,.09),.09,'Gummi',n=12)
    for a,b in (((-.13,.09),(-.04,.22)),((-.04,.22),(.1,.23)),((-.02,.09),(.1,.23)),((.13,.09),(.09,.29))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.011,shirt,n=4)
    q.tube((-.05,0,.24),(.02,0,.41),.055,shirt,.065,n=6)
    q.tube((.01,0,.39),(.1,0,.3),.02,shirt,n=4)
    q.tube((-.05,0,.24),(.02,0,.11),.027,'293445',n=4)
    lathe(q,.03,0,[(.42,.02),(.46,.045),(.52,.043),(.55,.01)],los.choice(('c1845a','49342a','c9a279')),7)


lack = ('e9e6df','b8403a','35557a','3c3f45','d9d6cf','5d7f5a','c9b48a','6f8fa3')
p = city_parts()
x, d, _ = bruecke.punkt(6.1,.27)
strassenbahn(p,x,d,bahn_z(6.1)+.01,bruecke.lage,3)
p.draw('Straßenbahn',0,0,0)
for i,(u,v) in enumerate(((1.9,-.27),(8.9,-.27),(10.4,.27),(3.4,.27))):
    x, d, _ = bruecke.punkt(u,v)
    saloon('Auto',x,d,bahn_z(u)+.006,.84,bruecke.lage+(0. if v < 0 else pi),lack[i])
for i,(d_,o,k) in enumerate(((-61.,.3,0),(-52.4,-.3,1),(-43.,.3,0),(-27.8,-.3,1),(-24.2,-.3,1),(-14.,.3,0),(-6.4,-.3,1),(1.4,.3,0))):
    x, d, a = DOHNE.at(DOHNE.bei(d_),o)
    saloon('Auto',x,d,boden(x,d)+.068,.8,a+(pi if o > 0 else 0.),lack[(3*i+1)%8])
for s,o,i in ((2.4,.3,5),(6.2,-.3,2)):
    x, d, a = ZUFAHRT.at(s,o)
    saloon('Auto',x,d,boden(x,d)+.078,.72,a+(pi if o > 0 else 0.),lack[i])

auf = lambda linie, d_, o, n: (*linie.at(linie.bei(d_),o)[:2],0.,n)
strollers('Auf der Brücke',14,[(*bruecke.punkt(u,-.69)[:2],bahn_z(u)+.035,n) for u,n in ((.6,2),(2.9,1),(5.2,2),(6.6,3),(8.3,1),(9.7,2),(11.,2))],kleidung,.33)
insel = [RAND.at(RAND.lang-s,.67) for s in (28.5,26.4,24.6,22.8,20.3,18.4,15.2,13.2,11.4,9.4,6.6,3.6)]
strollers('Auf der Insel',17,[(x,d,INSEL+.02,n) for (x,d,_),n in zip(insel,(2,1,3,2,1,2,2,3,2,1,2,2))]+[(*anlage.at(s,.05)[:2],INSEL+.03,n) for s,n in ((.7,3),(2.2,2),(4.1,2))]
          +[(*quer.at(s,.1)[:2],INSEL+.026,n) for s,n in ((2.4,2),(4.4,3),(6.4,2))],kleidung,.36)
strollers('An der Ruhr',21,[auf(WIESE,d_,o,n) for d_,o,n in ((-64.5,.1,2),(-55.,-.1,3),(-46.2,.1,2),(-35.,.05,1),(-28.6,-.1,2),(-17.,.1,2),(-6.2,0.,2),(7.,.1,2))]
          +[auf(LEINPFAD,d_,o,n) for d_,o,n in ((-66.,.05,2),(-57.2,-.1,1),(-48.4,.1,2),(-39.6,0.,2),(-24.,.1,3),(-13.4,-.1,2),(-3.4,.1,1))]
          +[auf(DOHNE,d_,-.8,n) for d_,n in ((-47.,2),(-19.,1),(-9.6,2))],kleidung,.39,ground=lambda x,d,z: boden(x,d)+.06)
strollers('In der Altstadt',5,[(*GASSE.at(s,o)[:2],0.,n) for s,o,n in ((.8,.1,2),(2.2,-.2,2),(3.6,.2,3),(5.2,-.1,2),(7.,.2,1),(8.8,0.,2))],kleidung,.36,ground=lambda x,d,z: boden(x,d)+.08)
p = city_parts()
for linie_,d_,o,k,m in ((WIESE,-59.6,.16,0,'c9503f'),(WIESE,-58.6,.14,0,'e2ad55'),(WIESE,-40.4,-.16,1,'eff0ea'),(WIESE,-23.4,.16,0,'3f6a8f'),(WIESE,-22.4,.14,0,'5e7f63'),(WIESE,-11.4,-.16,1,'c9503f'),(WIESE,3.6,.16,0,'e2ad55'),
                        (LEINPFAD,-61.6,.16,0,'3f6a8f'),(LEINPFAD,-52.6,-.16,1,'c9503f'),(LEINPFAD,-29.6,.16,0,'eff0ea'),(LEINPFAD,-18.4,-.16,1,'e2ad55'),(LEINPFAD,-17.4,-.14,1,'5e7f63')):
    x, d, a = linie_.at(linie_.bei(d_),o)
    radler(p,x,d,boden(x,d)+.06,a+(pi if k else 0.),m,1.12)
for u,v,m in ((4.1,.69,'c9503f'),(7.6,.69,'3f6a8f')):
    x, d, _ = bruecke.punkt(u,v)
    radler(p,x,d,bahn_z(u)+.035,bruecke.lage,m)
_v = Teil(None,*VIADUKT[1],0.,atan2(VIADUKT[2][1]-VIADUKT[1][1],VIADUKT[2][0]-VIADUKT[1][0]))
for u,m in ((1.6,'c9503f'),(2.2,'e2ad55'),(5.4,'3f6a8f')):    # on the old railway bridge
    x, d, _ = _v.punkt(u,0.)
    radler(p,x,d,kopf_(_v)(u)+.01,_v.lage,m,.72)
for linie_,d_,o in ((WIESE,-51.,.72),(WIESE,-33.,.72),(WIESE,-14.6,.72),(LEINPFAD,-54.8,-.72),(LEINPFAD,-43.,-.72),(LEINPFAD,-21.4,-.72),(LEINPFAD,-9.6,-.72)):
    x, d, a = linie_.at(linie_.bei(d_),o)           # benches look at the river
    bank(p,x,d,boden(x,d)+.01,radians(58. if linie_ is WIESE else -58.))
for s in (26.6,23.7,16.4,12.4,8.2):
    x, d, a = RAND.at(RAND.lang-s,1.2)
    bank(p,x,d,INSEL,a)
p.draw('Radfahrer und Bänke',0,0,0)

p = city_parts()
for x,d,a in ((-14.8,-38.6,.4),(-16.6,-40.8,1.1),(-13.4,-35.2,.2),(-15.2,-26.6,.8),(-12.6,-50.8,.5),(-14.6,-52.4,1.4),(-17.2,-18.4,.3)):
    z, c, e = boden(x,d)+.17, .16*cos(a), .16*sin(a)    # round bales on the mown meadow
    p.tube((x-c,d-e,z),(x+c,d+e,z),.2,'Heu',n=16)
p.draw('Heuballen',0,0,0)
p = city_parts()
masten = [RAND.at(RAND.lang-s,.2) for s in (27.7,25.9,24.1)]
for (x,d,_),farben in zip(masten,(('3a8a52','f6f3ea','c8392c'),('1e2024','b3282d','e0ad3f'),('f6f3ea','3f74ab','f6f3ea'))):
    fahnen.append((x+.02,d,INSEL+2.3,.72,farben))
    p.vertical(x,d,INSEL-.02,INSEL+2.36,.022,'Weiß',.014,n=6)
    lathe(p,x,d,[(INSEL+2.35,.01),(INSEL+2.38,.03),(INSEL+2.41,.01)],'Gold',7)
p.draw('Fahnenmasten',0,0,0)
for x,d,z,w,farben in fahnen:
    tricolour('Fahne',x,d,z,w,farben,.22)


# --- Light ------------------------------------------------------------------------------------------------------------
group('21  •  Licht')
p = city_parts()
for i,s in enumerate(np.arange(1.6,37.,3.05)):      # round the island
    x, d, _ = RAND.at(RAND.lang-s-(.9 if i == 8 else 0.),.3)
    laterne(p,x,d,INSEL+.04,1.05,34. if i%4 != 3 else 0.)
for u in (.5,2.7,4.43,6.15,7.87,9.6,11.2):          # on the bridge
    for v in (-.95,.95):
        x, d, _ = bruecke.punkt(u,v*(1.02 if u in (4.43,7.87) else .895))
        z = bahn_z(u)+(.3 if u in (4.43,7.87) else .2)
        laterne(p,x,d,z,.82,24. if v < 0 and u not in (6.15,) else 0.)
for linie_,o,ds,watt in ((WIESE,.62,(-66.,-57.4,-48.6,-37.,-26.,-12.8,-3.6,8.6),30.),(LEINPFAD,-.62,(-69.,-59.,-50.2,-41.6,-26.8,-16.4,-6.8,.6),32.),(DOHNE,-1.02,(-63.,-50.4,-37.4,-22.8,-11.,-.6),34.)):
    for i,d_ in enumerate(ds):
        x, d, _ = linie_.at(linie_.bei(d_),o)
        laterne(p,x,d,boden(x,d)+.03,1.15,watt)
for s in (.5,2.6,4.7,6.8,9.2):
    x, d, _ = GASSE.at(s,-.7)
    laterne(p,x,d,boden(x,d)+.02,1.,28.)
for s in (.9,4.,7.2):
    x, d, _ = ZUFAHRT.at(s,-1.04)
    laterne(p,x,d,boden(x,d)+.04,1.,24.)
for x,d in ((8.42,-6.6),(8.42,-1.2)):
    laterne(p,x,d,INSEL,1.05,24.)
p.draw('Laternen',0,0,0)
for (x,d,z),watt in lichter:
    lamp('Laterne',xyz(x,d,z),watt,.1,'ffc47c').visible_glossy = False
H = bahnhof(None)
for u,v,z,watt in ((-2.9,-3.1,1.15,16.),(2.9,-3.1,1.15,16.),(0.,-2.5,2.1,14.)):   # under the parasols and on the upper terrace
    lamp('Terrasse',xyz(*H.punkt(u,v,z)),watt,.14,'ffb86a').visible_glossy = False
for x,d in ((-3.6,-15.2),(1.2,-18.4),(4.4,-19.6),(-7.4,-8.6)):     # seen only as a glitter in the river after dusk
    ob = lamp('Widerschein',xyz(x,d,INSEL+1.),1.,.1,'ffc47c')
    ob.visible_diffuse = ob.visible_camera = False
    for f,m in moments:
        key(ob.data,'energy',dict(day=0.,evening=3.,dusk=34.,night=48.,dawn=3.)[m],f)


def strahler(von, nach, watt, mass=.3, ton='ffc689'):
    x, d, z = von
    lamp('Strahler',xyz(x,d,max(z,boden(x,d)+.6)),watt,mass,ton,xyz(*nach)).visible_glossy = False


B = lambda u, v, z: (BURG[0]+u,BURG[1]+v,HOF+z)
P = lambda u, v, z: Teil(None,8.15,13.2,T_PETRI,OST_WEST).punkt(u,v,z)
R = lambda u, v, z: Teil(None,4.05,20.9,stadt.ground(4.05,20.9),OST_WEST).punkt(u,v,z)
for von,nach,watt in ((B(-2.2,-3.9,.3),B(-1.2,-1.6,.6),34.),(B(.6,-3.9,.2),B(.5,-1.6,.5),34.),(B(3.2,-2.6,-.6),B(2.,-1.,1.2),26.),(P(-1.4,-1.8,1.),P(0.,-.3,2.6),34.),(P(1.,-1.6,1.9),P(0.,-.1,3.8),26.),
                      (R(-1.6,-2.4,.9),R(-.35,-.6,2.8),44.),(R(2.2,-2.6,.9),R(2.,-.6,1.),34.)):
    strahler(von,nach,watt)

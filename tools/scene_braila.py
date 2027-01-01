"""Brăila. The suspension bridge of 2023 over the Danube, seen from above the flood plain on the western bank.

The camera stands north-west of the bridge and looks south-east, at 130 degrees. The deck runs from the near tower on the Brăila bank,
right, away to the tower on the far bank, left. The bridge, the ships and both shores are set out in real metres (class Real): two
towers of 192 m, spans of 490, 1,120 and 365 m. Only the depth behind them is pressed together. True order from left to right: Jijila
100 degrees, the Măcin mountains 126, the main span 130, Smârdan 160. Jijila and Smârdan have moved in to the edges of the frame, and the
granite ridge is drawn half as high again. West and the evening sun are on the right. The side arm, the fishermen's yard and the
herds in front are typical of this river but invented. The cross beams, colours and lighting are an interpretation.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 12.5, 190., 1.
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_parts
from civic import lathe, rings
from hillside import TreeSpan, color, foliage, key, moments

lens, soarta = bd.Lens(), Random(1120)

# --- The lie of the land --------------------------------------------------------------------------------------------------

ORIZONT, OCHI, FOCAR = 2.85, 123., 49.5     # horizon above the middle of the frame, height of the eye over the river, focal length
CIMP = .4428                                # where the plain ends in the frame
DS = np.arange(-104.,150.,.25)
_sol = lens.recede(-26.,0.,130.,CIMP)
SOL = np.array([_sol(float(d)) for d in DS])
APA = SOL-np.interp(DS,(-30.,0.,40.,130.),(.45,.165,.095,.05))
VS = np.array([(.5-lens.see(0.,float(d),float(w))[1])*lens.rise for d,w in zip(DS,APA)])
SCARA = np.array([lens.scale(float(d),float(w)) for d,w in zip(DS,APA)])


def sol(d):
    """Height of the meadows. They are level in front and then sink away along the line of sight."""
    return np.interp(d,DS,SOL)


def apa(d):
    """Level of the river, which follows the same slope."""
    return np.interp(d,DS,APA)


def scara(d):
    return np.interp(d,DS,SCARA)


def mic(d):
    """Metres of the model for one real metre at this depth. What stands close to the viewer is drawn larger than life."""
    d = np.asarray(d,float)
    return (ORIZONT-np.interp(d,DS,VS))/OCHI/scara(d)*(1+1.55*np.clip((2.-d)/44.,0.,1.))


def cadru(u, v):
    """The point (x, d) at the level of the river that appears at u and v, in metres of the frame from its middle."""
    d = float(np.interp(v,VS,DS))
    return lens.x+u/float(scara(d)), d


def real(e, y, h=0.):
    """Real metres to the model: e to the right of the line of sight, y along it and h above the river."""
    d = float(np.interp(ORIZONT-OCHI*FOCAR/y,VS,DS))
    x, z = lens.at(FOCAR*e/y,.5-(ORIZONT-(OCHI-h)*FOCAR/y)/lens.rise,d)
    return x, d, z


class Real(city_parts):
    """A mesh in real metres: u along its course, v to the left of it, w above the river."""
    def __init__(self, e, y, turn=0., k=1.):
        super().__init__()
        self.at, self.c, self.s, self.k = (e,y), cos(turn)*k, sin(turn)*k, k

    def punct(self, u, v, w=0.):
        return real(self.at[0]+self.c*u-self.s*v,self.at[1]+self.s*u+self.c*v,self.k*w)

    def add(self, vs, fs, m):
        super().add([self.punct(*v) for v in vs],fs,m)


class Loc(city_parts):
    """Local axes inside another mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k, self.turn = into, (x,d,z), k, turn+getattr(into,'turn',0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def punct(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.punct(*p) if hasattr(self.into,'punct') else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def loft(q, rows, m, caps=True, inchis=True):
    """Join outlines of equal size. Seen from the end they run counterclockwise. inchis=False leaves the outline open."""
    n = len(rows[0])
    fs = [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n if inchis else n-1)]
    if caps:
        fs += [tuple(reversed(range(n))),tuple(range(len(rows)*n-n,len(rows)*n))]
    q.add([p for row in rows for p in row],fs,m)


# --- Materials ------------------------------------------------------------------------------------------------------------

for name,tone,shade in (
        ('Beton','d3cdc2','a9a297'), ('Beton umed','8f8a7f','6b675e'), ('Tablier','cfd5d8','a5adb2'), ('Asfalt','6a6a6d','535356'), ('Var','f6f1e6','ddd5c4'),
        ('Var albastru','4f86b5','3a6c98'), ('Lemn','a07c55','6f5337'), ('Lemn vechi','8f8474','655b4e'), ('Smoală','2b2826','191716'), ('Nisip','dcc694','b9a06c'),
        ('Pânză','efe6d0','cbbfa2'), ('Fân','cfae5c','a07f38')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,3.),.012))
for name,tone,rough,metal in (('Fier','3a4045',.5,.3), ('Alb','f4f2ea',.45,.02), ('Roșu','c23c2e',.5,0.), ('Verde','3d7f5b',.5,0.), ('Albastru','2f6596',.5,0.),
                              ('Negru','23262a',.5,.05), ('Rugină','8d4a34',.6,.1), ('Cauciuc','26282b',.8,0.)):
    surface(name,tone,rough,metal)
city_bond(surface('Stuf acoperiș','bd9d60',.9,texture=('7f6438',(1.4,1.6,7.),.03)),course=.13)
surface('Oțel vopsit','486279',.32,.24,texture=('24394a',(3.,1.,7.),.008))
surface('Muchie','f4eddb',.63,texture=('c1b8aa',(2.,3.,6.),.012))


def lumina(name, tone, stins=None, **putere):
    """A surface that shines by itself, with a strength for each time of day. stins is its colour without the light."""
    mat = surface(name,tone,.6 if stins is None else .3,0,None,1.)
    if stins:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(stins)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',putere[m],f)


lumina('Fereastră','ffbc6c','56616a',day=.02,evening=.45,dusk=1.1,night=1.2,dawn=.5)
lumina('Lampă pod','ffe2b0','e9e6da',day=0.,evening=1.,dusk=4.,night=5.5,dawn=1.)
# Cool reflected skylight on the steel jacket, warm pools along the deck.
lumina('Cablu','b7d5ea','647983',day=0.,evening=.008,dusk=.089,night=.089,dawn=.009)
lumina('Piesă de prindere','ffe2bc','374456',day=0.,evening=.02,dusk=.24,night=.33,dawn=.026)
lumina('Far','fff0cf','f4efe2',day=.1,evening=1.4,dusk=3.,night=3.6,dawn=1.)
lumina('Stop','ff4a30','a83a30',day=.05,evening=.8,dusk=2.,night=2.6,dawn=.8)
lumina('Baliză','ff3524','b8382c',day=.2,evening=2.,dusk=5.,night=7.,dawn=2.)
lumini = []


# --- Shores ---------------------------------------------------------------------------------------------------------------

class Mal:
    """A shore as a smooth line through (x, d) points with the land on its left. latime makes it a stream of that half width."""
    def __init__(self, puncte, pas=.5, latime=None):
        way = np.array(bd._walk(puncte,pas))
        self.p, self.t = way[:,:2], way[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.lung = float(self.s[-1])
        self.w = np.zeros(len(self.p)) if latime is None else np.interp(np.linspace(0,1,len(self.p)),np.linspace(0,1,len(latime)),latime)

    def at(self, s, o=0.):
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def la(self, x):
        """How far along the line it reaches x."""
        k = np.argsort(self.p[:,0])
        return float(np.interp(x,self.p[k,0],self.s[k]))

    def af(self, x, d, stream=False):
        """Distance from the line, positive on the land, or outside the stream."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        out = []
        for part in np.array_split(q,max(1,len(q)//3000)):
            r = part[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            way = r-t[:,:,None]*b
            far = np.hypot(way[:,:,0],way[:,:,1])
            if stream:
                w = self.w[:-1]+t*np.diff(self.w)
                out.append((far-w).min(1))
            else:
                k = far.argmin(1)
                i = np.arange(len(part))
                out.append(far[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
        out = np.concatenate(out)
        return float(out[0]) if np.ndim(x) == 0 else out.reshape(np.shape(x))


def neted(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


group('09  •  Dunărea și malurile')
APROAPE = [(-36.,-6.9),(-27.,-6.75),(-21.,-6.5),(-15.,-6.45),(-10.,-5.85),(-5.5,-5.55),(-1.5,-4.95),(2.6,-4.05),(6.,-3.05),(9.,-2.85),(13.,-2.6),(18.,-2.3),(25.,-1.95),(36.,-1.7)]
DEPARTE = [(-36.,-.6),(-21.,-.26),(-12.,0.),(-7.2,.06),(0.,.22),(6.,.36),(12.7,.48),(21.,.66),(36.,.9)]
vest = Mal([cadru(u,v) for u,v in APROAPE[::-1]])
est = Mal([cadru(u,v) for u,v in DEPARTE])
garla = Mal([(-1.8,-88.),(-1.6,-76.),(-.9,-66.),(.3,-56.),(.8,-47.),(-.9,-38.5),(-3.1,-31.4),(-2.,-23.4),(.9,-16.),(3.1,-9.6),(4.2,-4.2),(4.6,.5)],.5,(5.,4.9,4.7,4.3,3.3,2.5,1.9,1.45,1.05,.9,1.,1.3))
BALTA = -12.9,-39.6,3.5,2.5                 # a pond on the left: place and half sizes


HARTI = np.random.default_rng(23).uniform(-1.,1.,(3,128,128))


def zgomot(x, d, marime, k):
    """Smooth noise between -1 and 1 with waves of about this size."""
    a, b = np.asarray(x,float)/marime+400., np.asarray(d,float)/marime+400.
    i, j = np.floor(a).astype(int), np.floor(b).astype(int)
    s, t = neted(a-i), neted(b-j)
    g = lambda m, n: HARTI[k][m%128,n%128]
    return (1-s)*((1-t)*g(i,j)+t*g(i,j+1))+s*((1-t)*g(i+1,j)+t*g(i+1,j+1))


def lat(d):
    """Width of a bank in the model."""
    return np.interp(d,(-30.,0.,40.),(1.,.38,.3))


def malul(x, d):
    """Distance from the nearest water on the western side, in widths of a bank."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    rupt = (1.15*zgomot(x,d,5.2,0)+.5*zgomot(x,d,2.1,1)+.22*zgomot(x,d,.8,2))*np.interp(d,(-34.,-12.),(1.,.5))
    a, b, w, l = BALTA
    balta = (np.sqrt(((x-a)/w)**2+((d-b)/l)**2)-1)*2.6
    return np.minimum(vest.af(x,d)/lat(d)+.5*rupt,np.minimum(garla.af(x,d,True)/lat(d),balta)+rupt)


def teren(x, d):
    """Height of the near bank, also below the water."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    m = malul(x,d)
    z = apa(d)+(sol(d)-apa(d))*np.interp(m,(-2.,-.5,0.,.35,1.,2.2,3.4),(-2.6,-1.,0.,.28,.6,.95,1.))
    z = z+np.clip(m/3,0.,1.)*lat(d)*(.06*np.sin(.55*x+.31*d)+.04*np.sin(1.3*x-.8*d))
    return float(z) if z.ndim == 0 else z


def panza(name, X, D, Z, ok, m):
    """A height field without the cells that lie outside. Returns the object and its points."""
    cel = ok[:-1,:-1]|ok[1:,:-1]|ok[1:,1:]|ok[:-1,1:]
    i, j = np.nonzero(cel)
    n = X.shape[1]
    corners = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(corners,return_inverse=True)
    x, d, z = X.ravel()[used], D.ravel()[used], Z.ravel()[used]
    ob = mesh(name,np.stack((C*x+S*d,-S*x+C*d,z),1).tolist(),back.reshape(-1,4).tolist(),m,True)
    return ob, x, d, z


def semne(ob, **valori):
    for label,w in valori.items():
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',np.asarray(w,np.float32))


def rost(d0, d1, pas):
    """A grid that follows the frame: columns stay at the same place in the picture. It is coarse outside the frame, where
    only the tilted view of the last tab reaches."""
    us = np.concatenate((np.arange(-37.,-25.,1.),np.arange(-25.,25.,pas),np.arange(25.,38.1,1.)))
    U, D = np.meshgrid(us,np.arange(d0,d1+pas/2,1.08*pas),indexing='ij')
    return lens.x+U/scara(D), D


def lunca_material(name, haze=None):
    """Meadow, sand and mud in one material. The attributes say how bare, wet, dry and trodden a point is."""
    g = bd._Graph(surface(name,'8a9c52',.9))
    nisip, ud, uscat, drum = (g.node('Attribute',attribute_name=k).outputs['Fac'] for k in ('Nisip','Ud','Uscat','Drum'))
    part = lambda grain, low, high, a=0., b=1.: g.node('MapRange',grain,low,high,a,b).outputs[0]
    verde = g.blend(part(g.noise(.9,4.),.32,.63),color('486829'),color('98af5b'))
    verde = g.blend(g.math('MULTIPLY',part(g.noise(.42,3.),.48,.68),uscat),verde,color('d4b465'))
    verde = g.blend(part(g.noise(7.5,3.),.5,.75,0.,.44),verde,color('425725'))
    bare = g.blend(part(g.noise(2.6,4.),.35,.68),color('d9c38d'),color('efddaa'))
    bare = g.blend(ud,bare,color('8f7c56'))
    edge = part(g.math('MULTIPLY_ADD',g.noise(2.8,5.),.7,g.math('SUBTRACT',nisip,.35)),.42,.58)
    tone = g.blend(edge,verde,bare)
    g.set(g.bs.inputs['Base Color'],g.blend(part(g.math('MULTIPLY_ADD',g.noise(5.,4.),.5,g.math('SUBTRACT',drum,.25)),.35,.6),tone,g.blend(part(g.noise(3.,4.),.35,.65),color('b99f72'),color('d3bd8f'))))
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .25,.03
    g.nt.links.new(g.noise(9.,3.),bump.inputs['Height'])
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    if haze:
        bd._fade(material(name),haze,.1)
    return name


def loc(u, v):
    """The point (x, d) on the near meadow that appears at u and v in the frame."""
    x, d = cadru(u,v)
    for _ in range(3):
        d += (v-(.5-lens.see(x,d,teren(x,d))[1])*lens.rise)/3.2*lat(d)
        x = lens.x+u/lens.scale(d,teren(x,d))
    return x, d


lunca_material('Luncă',(-20.,0.,34.,.1))
X, D = rost(-93.,13.,.35)
M = malul(X,D)
ob, x, d, z = panza('Bank',X,D,teren(X,D),M > -.5,'Luncă')
m = malul(x,d)
fluviu = vest.af(x,d)/lat(d)
# Bare sand on the river, along the side arm only where boats and cattle have worn the grass away.
calcat = sum(np.exp(-(((x-a)/r)**2+((d-b)/r)**2)) for a,b,r in ((-3.9,-47.4,2.3),(3.6,-43.4,2.6),(-4.6,-55.5,1.6),(2.9,-26.5,1.4),(-10.6,-41.6,1.5)))
us, vs_ = x*scara(d), np.interp(d,DS,VS)
fanata = np.exp(-((us-18.4)/4.6)**4-((vs_+11.6)/1.5)**4)            # mown, the hay lies in rows
semne(ob,Nisip=1-neted((np.where(fluviu < 3.6,fluviu-1.7-.9*np.sin(.5*x),m-.04-1.15*np.minimum(calcat,1.2)-.3*zgomot(x,d,1.7,1)))/.55),Ud=1-neted((m-.05)/.5),Uscat=.8+fanata*(1.6+1.1*np.sin(5.2*d+1.1*x)),Drum=np.zeros(len(x)))
DRUM = Mal([loc(u,v) for u,v in ((27.,-16.8),(21.,-15.),(15.4,-13.4),(10.8,-11.6),(8.4,-9.4),(7.9,-7.4),(8.9,-5.6),(11.6,-4.5),(16.,-4.),(23.,-3.6))],.4)
ULITA = Mal([loc(u,v) for u,v in ((-27.,-10.3),(-20.,-9.7),(-14.,-9.4),(-10.6,-10.2),(-9.6,-12.2),(-8.6,-14.6),(-6.,-15.6),(-4.2,-14.9))],.4)


def urme(name, linie):
    """Two ruts with grass between them."""
    oo = np.array((-2.,-1.45,-1.1,-.75,-.4,0.,.4,.75,1.1,1.45,2.))
    ss = np.arange(0.,linie.lung,.3)
    way = np.array([linie.at(s) for s in ss])
    k = mic(way[:,1])
    X = way[:,:1]-np.sin(way[:,2:])*oo*k[:,None]
    D = way[:,1:2]+np.cos(way[:,2:])*oo*k[:,None]
    ob, x, d, z = panza(name,X,D,teren(X,D)+.018,np.ones(X.shape,bool),'Luncă')
    O = np.tile(oo,(len(ss),1)).ravel()
    semne(ob,Nisip=np.zeros(len(x)),Ud=np.zeros(len(x)),Uscat=np.full(len(x),.8),Drum=np.interp(np.abs(O),(0.,.4,.75,1.1,1.45,2.),(.42,.6,1.,1.,.62,.05)))


urme('Wheel tracks',DRUM)
urme('Wheel tracks',ULITA)


AMONTE = radians(23.)                       # upstream, to the right and away
NAVE = {                                    # place in real metres, course, length and width of what follows, share of foam
    'convoi':(-103.,1200.,AMONTE,196.,24.,.75), 'croaziera':(74.,1470.,AMONTE+pi,150.,16.,1.), 'bac':(44.,985.,-.55,46.,15.,.8), 'salupa':(-150.,1010.,.5,16.,6.,.8)}


def spuma(x, d):
    """Foam behind the ships: a boiling trail and the two arms of the bow wave."""
    v = np.interp(d,DS,VS)
    y = OCHI*FOCAR/(ORIZONT-np.minimum(v,1.))
    e = x*scara(d)*y/FOCAR
    out = np.zeros(np.shape(x))
    for a,b,curs,L,B,tare in NAVE.values():
        p, q = (e-a)*cos(curs)+(y-b)*sin(curs), np.abs((y-b)*cos(curs)-(e-a)*sin(curs))
        r, t = np.maximum(-(p+L/2-4.),0.), np.maximum(L/2+4.-p,0.)
        dara = np.exp(-(q/(.48*B+.075*r))**2)*np.exp(-r/(32.+8.*B))*(p < -L/2+6.)
        arm = .83*np.exp(-((q-.5*B-.29*t)/(5.+.037*t))**2)*np.exp(-t/(16.+8.*B))*(p < L/2+6.)
        out = np.maximum(out,tare*np.maximum(.95*dara,np.maximum(arm,.4*np.exp(-((q-.5*B)/4.)**2)*(np.abs(p) < L/2))))
    return out


def val(x, d):
    h = np.sin(.7*x+.9*d)+.6*np.sin(.35*x-1.1*d)
    return .012*np.cos(1.3*x-1.1*d+h)+.007*np.sin(2.9*x+2.3*d+.8*h)+.004*np.sin(2.3*x-6.2*d)


def pe_apa(x, d):
    """Distance from the nearest shore in widths of a bank, negative on the water."""
    return np.maximum(malul(x,d),est.af(x,d)/lat(d))


X, D = rost(-93.,58.,.32)
ob, x, d, z = panza('Dunărea',X,D,apa(D)+val(X,D)*lat(D),pe_apa(X,D) < .5,'Fjord')
u = x*scara(d)
licht = lambda loc: np.exp(-((u-loc)/(.75+.03*np.maximum(0.,-d)))**2)*np.clip((d+80.)/40.,0.,1.)
semne(ob,Mic=np.clip(.75*np.exp(pe_apa(x,d)/.7),0.,.8),Spuma=np.where(d > -14.,spuma(x,d),0.),Apus=licht(3.3),Rasarit=licht(-3.3))
g = bd._Graph(material('Fjord'))
g.nt.nodes['Bump'].inputs['Distance'].default_value = .037
g.bs.inputs['Roughness'].default_value = .12
g.bs.inputs['Metallic'].default_value = .38
ramp = g.bs.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('133b42'), color('45786e')
semn = lambda k: g.node('Attribute',attribute_name=k).outputs['Fac']
grain = lambda size, low, high: g.node('MapRange',g.noise(1.,2.6,size),low,high).outputs[0]
g.set(g.bs.inputs['Base Color'],g.blend(semn('Mic'),g.bs.inputs['Base Color'].links[0].from_socket,color('a99b6c')))
cale = g.math('ADD',g.math('MULTIPLY',semn('Apus'),g.daily(dict(day=0.,evening=.8,dusk=.08,night=0.,dawn=0.))),
              g.math('MULTIPLY',semn('Rasarit'),g.daily(dict(day=0.,evening=0.,dusk=0.,night=0.,dawn=.55))))
g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',cale,grain((1.4,4.,1.),.52,.7)))
g.bs.inputs['Emission Color'].default_value = color('ffc98a')
foam = g.node('BsdfDiffuse',color('eef6f5'))
g.nt.links.new(g.node('MixShader',g.math('MULTIPLY',semn('Spuma'),grain((5.2,4.2,1.),.19,.61)),g.bs.outputs[0],foam.outputs[0]).outputs[0],
               g.nt.nodes['Material Output'].inputs['Surface'])
bd._fade(material('Fjord'),(0.,0.,48.,.2),.15)


# --- The bridge -----------------------------------------------------------------------------------------------------------

group('10  •  Podul')
E1, Y1, E2, Y2 = 137.9, 1034., -300.2, 2064.                    # the towers in real metres
CURS = atan2(Y2-Y1,E2-E1)                                       # course of the deck from the near tower to the far one
MARE, VEST, EST, CAP = 1120., -490., 1485., 1905.               # main span, anchorages, end of the far viaduct


def cale_z(s):
    """Height of the roadway."""
    return 45.+7.*(1-((s-560.)/560.)**2) if 0. < s < MARE else 45.-.031*(-s if s < 0. else s-MARE)


def cablu_z(s):
    if 0. <= s <= MARE:
        return 55.5+131.5*((s-560.)/560.)**2
    t, sag, jos = (s/VEST,25.7,27.) if s < 0. else ((s-MARE)/(EST-MARE),14.3,31.)
    return 187.+(jos-187.)*t-4*sag*t*(1-t)


def pasi(a, b, pas):
    n = max(1,round((b-a)/pas))
    return [a+(b-a)*i/n for i in range(n+1)]


def grinda(q, ss, contur, m, z=cale_z):
    loft(q,[[(s,v,z(s)+w) for v,w in contur] for s in ss],m)


def turn(q, s):
    """A portal of concrete: two legs that lean towards each other and three beams."""
    ax = lambda w: 22.-7.4*(w-4.)/186.                          # distance of a leg from the middle of the road
    talpa = [(-31.,-9.),(-27.,-13.),(27.,-13.),(31.,-9.),(31.,9.),(27.,13.),(-27.,13.),(-31.,9.)]
    def soclu(rows,m):
        rings(q,[[(s+a*b,v*b,w) for v,a in talpa[::-1]] for b,w in rows],m)
    soclu(((1.08,-6.),(1.08,3.),(1.04,4.5)),'Beton umed')
    soclu(((1.,4.44),(1.,7.),(.94,8.5)),'Beton')
    soclu(((1.014,6.8),(1.014,7.6)),'Muchie')
    for e in (-1,1):
        rows = []
        for i in range(13):
            w = 8.+(185.6-8.)*i/12
            a, b, k = 5.2-1.1*i/12, 4.6-1.*i/12, 1.1
            c = e*ax(w)
            rows.append([(s+x,c+y,w) for x,y in ((-a,-b+k),(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k))])
        rings(q,rows,'Beton')
        # Recessed construction joints and a bright arris facing the river.
        for z in (12.,41.5,78.,105.,146.,171.):
            t=(z-8.)/177.6
            a,b=5.2-1.1*t,4.6-t
            q.block(s,e*ax(z),z,2*a+.16,2*b+.16,.59,'Beton umed')
        for side in (-1,1):
            q.face([(s+side*(5.2-1.1*t+.1),e*ax(w)+side*v,w)
                    for t,w,v in ((0.,8.5,-3.),(0.,8.5,-1.3),(1.,185.6,-1.3),(1.,185.6,-2.46))],'Muchie')
        q.block(s,e*ax(186.),186.5,11.,9.4,2.4,'Beton')
        q.block(s,e*ax(186.),187.84,11.7,10.1,.59,'Muchie')
        q.block(s,e*ax(186.),188.9,7.2,5.3,2.6,'Oțel vopsit')
        q.block(s,e*ax(186.),191.3,2.4,2.4,2.2,'Baliză')
    for w,h,l in ((36.4,7.,7.6),(110.,6.4,6.8),(176.,8.,6.8)):
        v = ax(w)
        q.block(s,0,w,l,2*v-6.,h,'Beton')
        q.block(s,0,w+h*.5,l+.4,2*v-5.,.76,'Muchie')
        q.block(s,0,w-h*.5,l+.2,2*v-5.,.53,'Beton umed')
        for e in (-1,1):
            # Haunches below the beams leave the middle of the portal open.
            tip=e*(v-2.)
            z=w-h*.5
            loft(q,[[(s+x,tip-y*e,z-hh) for y,hh in ((0.,-.09),(6.,-.09),(0.,6.3))[::e]]
                    for x in (-.43*l,.43*l)],'Beton')


def pod():
    q = Real(E1,Y1,CURS)
    turn(q,0.)
    turn(q,MARE)
    ss = pasi(VEST-60.,EST+20.,20.)
    grinda(q,ss,((-15.8,-1.),(-10.5,-4.3),(10.5,-4.3),(15.8,-1.),(14.4,0.),(-14.4,0.)),'Oțel vopsit')
    for sign in (-1,1):
        v=15.4*sign
        grinda(q,ss,((v-.68,-1.15),(v+.68,-1.15),(v+.68,.41),(v-.68,.41)),'Tablier')
    for s0,s1 in zip(ss,ss[1:]):
        a, b = cale_z(s0)+.16, cale_z(s1)+.16
        q.face([(s0,-13.,a),(s1,-13.,b),(s1,13.,b),(s0,13.,a)],'Asfalt')
    for v,t,h,m in ((0.,.5,1.2,'Beton'),(-13.5,.5,1.7,'Tablier'),(13.5,.5,1.7,'Tablier')):
        grinda(q,ss,((v-t,0.),(v+t,0.),(v+t,h),(v-t,h)),m)
    for v in (-6.6,6.6):
        for s in pasi(VEST,EST,18.)[:-1]:
            q.face([(s,v-.22,cale_z(s)+.32),(s+8.,v-.22,cale_z(s+8.)+.32),(s+8.,v+.22,cale_z(s+8.)+.32),(s,v+.22,cale_z(s)+.32)],'Alb')
    for v in (-14.6,14.6):
        for a,b in ((VEST,0.),(0.,MARE),(MARE,EST)):
            # Two cable runs have to be legible against both the hills and
            # sky at phone size. Enlarge the radius, retain the true sag.
            radius=1.34 if v>0 else 1.16
            rows, k = [], pasi(a,b,24.)
            for i,s in enumerate(k):
                e = (cablu_z(min(b,s+1.))-cablu_z(max(a,s-1.)))/(min(b,s+1.)-max(a,s-1.))
                r = radius*sqrt(1+e*e)
                rows.append([(s,v+radius*cos(tau*j/8),cablu_z(s)+r*sin(tau*j/8)) for j in range(8)])
            loft(q,rows,'Cablu')
            for s in k[1:-1]:
                if cablu_z(s)-cale_z(s) > 5.:
                    q.tube((s,v,cale_z(s)),(s,v,cablu_z(s)),.47,'Cablu',n=5)
                    q.block(s,v,cablu_z(s),1.48,2.84,3.11,'Piesă de prindere')
                    q.block(s,v,cale_z(s)+.78,1.65,1.66,1.83,'Fier')
    # The far anchorage and the viaduct, which comes down on slim piers.
    for s,l in ((VEST-26.,52.),(EST+26.,52.)):
        q.block(s,0,10.,l,44.,22.,'Beton')
    ss = pasi(EST+20.,CAP,42.)
    grinda(q,ss,((-15.4,-3.2),(15.4,-3.2),(15.4,0.),(-15.4,0.)),'Beton')
    for s0,s1 in zip(ss,ss[1:]):
        a, b = cale_z(s0)+.16, cale_z(s1)+.16
        q.face([(s0,-13.,a),(s1,-13.,b),(s1,13.,b),(s0,13.,a)],'Asfalt')
    for s in ss[1:]:
        for v in (-8.,8.):
            q.block(s,v,cale_z(s)/2-2.,3.4,4.4,cale_z(s)-3.,'Beton')
        q.block(s,0,cale_z(s)-4.6,4.2,27.,2.8,'Beton')
    q.draw('Podul peste Dunăre',0,0,0)


def trafic():
    """Cars and lorries, a third larger than life. They keep to the right."""
    q, r = Real(E1,Y1,CURS), Random(2023)
    culori = 'f4f1ea','c23b30','2f5f94','23262a','b9bec2','d9b23a','5f8a6a','f4f1ea','8a2f2b'
    for sens in (1,-1):
        s, i = VEST+r.uniform(4.,26.), 0
        while s < CAP-40.:
            i += 1
            z, m = cale_z(s)+.2, r.choice(culori)
            v = -sens*(8.4 if i%5 == 3 else 3.7)
            greu = r.random()
            if greu < .3:
                # An articulated lorry: tractor, gap, trailer.
                q.block(s-1.6*sens,v,z+3.3,17.,3.7,4.1,m)
                q.block(s-1.6*sens,v,z+.7,15.,3.2,1.2,'Cauciuc')
                q.block(s+9.6*sens,v,z+2.3,3.6,3.5,3.9,r.choice(('f4f1ea','c23b30','2f5f94','d9b23a')))
                q.block(s+11.45*sens,v,z+2.9,.2,3.1,1.3,'smoke')
                fata, spate, inalt = 11.5, 10.2, 1.1
            elif greu < .38:
                q.block(s,v,z+2.4,15.,3.6,3.9,m)
                q.block(s,v,z+2.9,14.6,3.75,1.3,'smoke')
                fata, spate, inalt = 7.6, 7.6, 1.1
            else:
                q.block(s,v,z+1.05,6.1,2.7,1.1,m)
                q.block(s,v,z+.45,5.2,2.5,.7,'Cauciuc')
                rings(q,[[(s-.35*sens+a*k,v+b*k,z+w) for a,b in ((-1.9,-1.2),(1.9,-1.2),(1.9,1.2),(-1.9,1.2))] for k,w in ((1.,1.6),(.78,2.35))],'smoke')
                q.block(s-.35*sens,v,z+2.42,2.9,1.86,.12,m)
                fata, spate, inalt = 3.1, 3.1, .95
            for w in (-.95,.95):
                q.block(s+fata*sens,v+w,z+inalt,.24,.6,.5,'Far')
                q.block(s-spate*sens,v+w,z+inalt,.24,.6,.5,'Stop')
            s += r.choice((26.,34.,48.,70.,96.))
    q.draw('Trafic pe pod',0,0,0)
    q = Real(E1,Y1,CURS)
    for i,s in enumerate(pasi(VEST+22.,CAP-24.,37.)):
        v, z = (-14.,14.)[i%2], cale_z(s)
        if min(abs(s),abs(s-MARE)) < 9.:
            continue
        q.tube((s,v,z),(s,v,z+11.),.24,'Fier',.17,4)
        q.tube((s,v,z+11.),(s,.76*v,z+11.8),.16,'Fier',n=3)
        q.block(s,.76*v,z+11.7,2.95,2.14,.95,'Lampă pod')
    q.draw('Stâlpi de iluminat pe pod',0,0,0)


def anrocament():
    """Stone against the current round both foundations."""
    r = Random(5)
    for e,y,n,k in ((E1,Y1,92,1.),(E2,Y2,54,1.4)):
        q = Real(e,y,CURS)
        for i in range(n):
            a, w = tau*i/n, r.uniform(1.,1.2)
            u, v = 17.*w*cos(a)*1.15, 35.*w*sin(a)
            l, h = r.uniform(2.4,4.6)*k, r.uniform(1.4,3.2)*k
            t = r.uniform(0,tau)
            rings(q,[[(u+l*g*cos(t+j*tau/5)*r.uniform(.8,1.2),v+l*g*sin(t+j*tau/5)*r.uniform(.8,1.2),w_) for j in range(5)] for g,w_ in ((.8,-1.5),(.72,.4*h),(.34,h))],r.choice(('8f8a80','a39c8f','7d7870','b0a99b')))
        q.draw('Anrocament',0,0,0)


pod()
trafic()
anrocament()


# --- The far bank ---------------------------------------------------------------------------------------------------------

group('11  •  Lunca și satele')
PICTAT = 70.
AER = (30.,.08,130.,.5)
VSOL = np.array([(.5-lens.see(0.,float(d),float(w))[1])*lens.rise for d,w in zip(DS,SOL)])
lunca = bd.City('Lunca',1829,near=30.,far=130.,top=CIMP,level=0.,turn=.4,shrink=.36,cell=(7.4,4.4),storey=.17,pitch=.16,street=.05,warp=.28,haze=AER[1::2],paint=PICTAT)
lunca.base = lambda d: float(sol(d))
lunca.ground = lambda x,d: float(sol(d))


def pe_lunca(u, v):
    """The point (x, d) of the plain at u and v in the frame."""
    d = float(np.interp(v,VSOL,DS))
    return lens.x+u/lens.scale(d,float(sol(d))), d


def in_cadru(x, d):
    return float(x*scara(d)), float(np.interp(d,DS,VSOL))


def malul_estic():
    """Sand and grass along the far shore. It runs on under the fields, so that no gap opens between them and the river."""
    ss = np.arange(0.,est.lung+.3,.45)
    oo = np.array((-1.4,-.5,-.1,.15,.4,.7,1.05,1.5,2.4,4.,7.,11.))
    way = np.array([est.at(s) for s in ss])
    X, D = way[:,:1]-np.sin(way[:,2:])*oo, way[:,1:2]+np.cos(way[:,2:])*oo
    a, b = apa(D), sol(D)-.025
    ob, x, d, z = panza('Northern shore',X,D,np.where(oo < 0.,a+.22*oo,a+(b-a)*np.interp(oo,(0.,.4,1.5),(0.,.55,1.))),np.ones(X.shape,bool),'Luncă')
    o = np.tile(oo,(len(ss),1)).ravel()+.45*zgomot(x,d,2.2,1)
    semne(ob,Nisip=1-neted((o-.5)/.7),Ud=1-neted((o+.1)/.5),Uscat=np.full(len(x),.8),Drum=np.zeros(len(x)))


malul_estic()
LACURI = ((-14.6,.64,2.2,.13),(-9.4,1.04,1.7,.1),(-3.9,.8,1.6,.095),(-1.2,1.24,1.9,.085),(2.4,1.,1.5,.08),(4.4,1.44,1.4,.065),(9.3,1.,1.2,.07),(15.4,1.26,2.3,.1),(-17.8,1.34,2.3,.085),(19.8,1.68,2.,.065),(-6.2,1.62,1.7,.06))
SATE = (('Smârdan',9.6,1.44,2.3,.26),('Jijila',-19.4,1.92,2.,.22),('Măcin',-1.4,2.44,2.5,.16),('Carcaliu',14.6,1.9,1.8,.14))      # place and half sizes in the frame


def balta(k, u, v, w, l):
    """A lake in the marsh with a belt of reeds."""
    r, n = Random(k), 30
    val_ = [1.+.17*sin(2.*i*tau/n+k)+.1*sin(5.*i*tau/n+2.3*k) for i in range(n)]
    def at(i, g, h):
        a = i*tau/n
        x, d = pe_lunca(u+w*g*val_[i%n]*cos(a),v+l*g*val_[i%n]*sin(a))
        return x, d, float(sol(d))+h
    _, d = pe_lunca(u,v)
    aer = round(lunca.air(d),2)
    p = city_parts()
    p.face([at(i,1.,.03) for i in range(n)],bd._wet(aer))
    for i in range(n):
        for g,h,m in ((1.,.06,'8f9150'),(1.1,.085,'a89a5c')):
            q = [at(i,g,.02),at(i+1,g,.02),at(i+1,g+.05,h),at(i,g+.05,h)]
            p.face(q[::-1],bd._matter(m,aer))
    p.draw('Balta',0,0,0)
    x, d = pe_lunca(u,v)
    lunca.reserve(x,d,2.2*w/float(scara(d)),1.3*(pe_lunca(u,v+l)[1]-pe_lunca(u,v-l)[1]),0.)


for k,loc_ in enumerate(LACURI):
    balta(k+1,*loc_)


def drumul():
    """The road on its dam from the end of the viaduct to the villages at the foot of the hills."""
    c, s = cos(CURS), sin(CURS)
    way = [(E1+c*t-9.*sin(t/900.)*(t-CAP)/400.,Y1+s*t) for t in [CAP-10.+160.*1.13**i-160. for i in range(38)]]
    for name,paint in (('Drumul spre Jijila',False),('Drumul spre Jijila la orizont',True)):
        p = city_parts()
        for (a,b),(e,f) in zip(way,way[1:]):
            la = real(a,b)
            if (la[1] > PICTAT) != paint or la[1] > 126.:
                continue
            aer = round(lunca.air(la[1]),2)
            jos, sus = 0., 7.*min(1.,2600./b)
            for r0,r1,h0,h1,m in ((-34.,-15.,jos,sus,'7f8f55'),(-15.,15.,sus,sus,'a9a49c'),(15.,34.,sus,jos,'7f8f55')):
                p.face([real(a+r0,b,h0+2.),real(a+r1,b,h1+2.),real(e+r1,f,h1+2.),real(e+r0,f,h0+2.)],bd._matter(m,aer))
        bd.put(p,name,0,0,0,paint=paint)
    for i,t in enumerate((1990.,2075.,2230.,2420.,2540.,2900.,3300.)):
        q = Real(E1+c*t,Y1+s*t,CURS)
        m = ('f4f1ea','c23b30','2f5f94','f4f1ea','d9b23a','5f8a6a','f4f1ea')[i]
        q.block(0,(-9.,9.)[i%2],13.,26.,6.,7.,m)
        q.block((17.,-17.)[i%2],(-9.,9.)[i%2],12.,6.,5.6,5.6,'f4f1ea')
        bd.put(q,'Camioane pe dig',0,0,0,haze=.2)


drumul()
for name,u,v,h,turn_,t in (('Biserica din Smârdan',9.3,1.34,1.75,.5,'zinc'),('Biserica din Jijila',-19.,1.82,.8,-.3,'zinc')):
    x, d = pe_lunca(u,v)
    lunca.put(bd.church(h,1,wall='white',trim='stone',head='needle',cap=t,roof=t,storeys=2,clock=False),x,d,turn_,name=name,flood=.3)


def feluri(x, d):
    u, v = in_cadru(x,d)
    for _,a,b,w,l in SATE:
        if ((u-a)/w)**2+((v-b)/l)**2 < soarta.uniform(.6,1.3):
            return 'copse' if soarta.random() < (.34 if v > 1.85 else .14) else 'villas'
    if any(((u-a)/(1.5*w))**2+((v-b)/(2.2*l))**2 < 1. for a,b,w,l in LACURI):
        return None
    if est.af(x,d) < 7.:
        return soarta.choices(('copse','field',None),(.16,.14,.7))[0]
    return soarta.choices(('field','copse',None),(.74,.08,.18))[0]


def pomi():
    """The gallery wood along the river, rows of poplars on the dams and scattered willows."""
    r = Random(77)
    s = 0.
    while s < est.lung:
        s += r.uniform(.2,.44)
        x, d, _ = est.at(s)
        u = x*float(scara(d))
        if abs(u) > 25. or zgomot(x,0.,4.4,0)+.42*zgomot(x,3.,1.3,1) < -.24:
            continue
        for o,k in ((r.uniform(.35,1.1),1.),(r.uniform(1.,2.4),1.12)):
            if r.random() < .8:
                a, b, _ = est.at(s,o)
                lunca.tree(a,b,float(mic(b))*r.uniform(7.5,13.)*k)
    for u0,v0,u1,v1,n in ((-22.,.86,-12.6,1.16,26),(-7.4,1.36,.4,1.72,24),(1.2,.72,8.2,1.14,24),(10.6,.92,22.,1.4,32),(-20.,1.66,-11.4,1.78,24),(5.2,1.74,12.6,1.68,20),(13.,1.72,22.,1.95,22)):
        for i in range(n):
            if r.random() < .88:
                x, d = pe_lunca(u0+(u1-u0)*i/n,v0+(v1-v0)*i/n)
                lunca.tree(x,d,float(mic(d))*r.uniform(5.5,8.))
    for u,v,w,l in LACURI:
        for _ in range(9):
            a = r.uniform(0,tau)
            x, d = pe_lunca(u+1.3*w*cos(a),v+1.7*l*sin(a))
            lunca.tree(x,d,float(mic(d))*r.uniform(5.,9.5))


pomi()
for _,u,v,w,l in SATE:
    for i in range(int(7*w)):
        lunca.spark(*pe_lunca(u+w*soarta.uniform(-.9,.9),v+l*soarta.uniform(-.8,.8)),1.6)
aprinde = lunca.spark


def in_sat(x, d, height=1.):
    """The kit lights every lane. Out on the plain the lanes between the fields stay dark."""
    u, v = in_cadru(x,d)
    if any(((u-a)/w)**2+((v-b)/l)**2 < 1.15 for _,a,b,w,l in SATE):
        aprinde(x,d,height)


lunca.spark = in_sat
lunca.fill(kinds=feluri,where=lambda x,d: est.af(x,d) > 1.2,fit=True,paving='8f9a62',lamps=0,glow=.12,roofs=('a65a41','8c4c3a','b06a4c','8f8a86'),walls=('f1e9da','e8d8b8','dfe3df'),
           trees=('6b7f4e','8a9a62','566f43','9ba873'),crops=('8a9a54','d0ba6c','b3ab5c','6f8a4c','a3ab66','c9a95c'),leafy=.8)
lunca.stats()

group('12  •  Munții Măcin')
bd.hills('Podișul Niculițel',[(-31,.5),(-22,.95),(-17,.8),(-11,.55),(-4,.4),(5,.6),(12,.75),(20,.5),(31,.4)],d=212.,foot=CIMP,haze=.6)
bd.mountains('Munții Măcin',[(-31,.2),(-20,.3),(-14,.55),(-10.5,1.05),(-8,1.35),(-6,1.2),(-3,1.5),(1.5,1.45),(3.4,1.75),(5.4,1.2),(8,.8),(12,.45),(18,.25),(31,.2)],d=190.,foot=CIMP,haze=.46,rugged=.6,treeline=.5,seed=5)
bd.mountains('Culmea Pricopanului',[(-31,.1),(-15,.12),(-9.5,.35),(-7,.75),(-5.6,1.15),(-4.6,1.75),(-3.7,1.35),(-2.9,1.7),(-1.9,1.25),(-1.,2.05),(-.1,1.45),(.8,1.6),(1.9,1.),(3.,.85),(4.6,.45),(7,.2),(12,.1),(31,.1)],
             d=164.,foot=CIMP,haze=.46,rugged=.9,treeline=.32,rock=('a08d88','7a6a70'),seed=9)

# --- On the river ---------------------------------------------------------------------------------------------------------

group('13  •  Vase')
OCUPAT = []                                 # circles (x, d, r) without grass


def corp(q, rows, n, ton, v0=0.):
    """A body along u from rings (u, half width, half height, height of the middle). ton(row, place) names the paint of a face."""
    vs = [(u,v0+a*cos(tau*i/n),z+b*sin(tau*i/n)) for u,a,b,z in rows for i in range(n)]
    petice = {}
    for j in range(len(rows)-1):
        for i in range(n):
            petice.setdefault(ton(j,i),[]).append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    petice.setdefault(ton(0,2),[]).append(tuple(reversed(range(n))))
    petice.setdefault(ton(len(rows)-2,2),[]).append(tuple(range(len(vs)-n,len(vs))))
    for m,fs in petice.items():
        ales = {i:k for k,i in enumerate(sorted({i for f in fs for i in f}))}
        q.add([vs[i] for i in ales],[tuple(ales[i] for i in f) for f in fs],m)


def om(q, haina, palarie='d3b878', pantaloni='3d4450', maini=None, jos=False, z=0.):
    """A person of 1.75 m who looks along u. maini are the places of both hands."""
    if jos:
        for v in (-.11,.11):
            q.tube((0,v,z+.5),(.5,v,z+.52),.1,pantaloni,.08,5)
            q.tube((.5,v,z+.52),(.56,v,z+.04),.08,pantaloni,.06,5)
        j = z+.44
    else:
        for v in (-.11,.11):
            q.tube((0,v,z+.88),(1.3*v,v,z),.1,pantaloni,.075,5)
        j = z+.84
    q.vertical(0,0,j,j+.6,.2,haina,.24,7)
    for i,v in enumerate((-1,1)):
        q.tube((0,.24*v,j+.54),(maini or ((.3,-.28,j+.08),(.2,.3,j+.02)))[i],.08,haina,.055,5)
    q.vertical(0,0,j+.58,j+.72,.08,'c98f68',n=5)
    q.vertical(0,0,j+.68,j+.92,.12,'c98f68',.11,7)
    if palarie:
        q.vertical(0,0,j+.85,j+.89,.28,palarie,.27,9)
        q.vertical(0,0,j+.89,j+1.03,.15,palarie,.11,7)


def punte(q, u, v, z, L, B, H, ton='Alb', geam='Fereastră', pas=2.6):
    """A deckhouse with a band of windows, broken by posts."""
    q.block(u,v,z+H/2,L,B,H,ton)
    n = max(1,round(L/pas))
    for i in range(n):
        a = u-L/2+L*(i+.5)/n
        for s in (-1,1):
            q.block(a,v+s*B/2,z+.56*H,.68*L/n,.16,.5*H,geam if (i*7+(s > 0)*3)%5 < 3 else 'smoke')
    return z+H


def slep(q, marfa, L=62., B=11.4):
    """A barge: raked ends, a long hold, a load in heaps or under hatches."""
    m = {'ore':'8d4632','piatra':'5a5d5c','capace':'35594f','nisip':'5a3a34'}[marfa]
    rings(q,[[(s*a,t*b,w) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for a,b,w in ((L/2-6.,B/2-.4,-1.2),(L/2-1.,B/2,1.1),(L/2,B/2,3.2))],m)
    rings(q,[[(s*a,t*b,w) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for a,b,w in ((L/2+.1,B/2+.12,2.5),(L/2+.1,B/2+.12,3.2))],'e7e0cf',caps=False)
    for s in (-1,1):
        q.block(0,s*.42*B,3.9,L-9.,.5,1.5,'a8a195')
        q.block(s*(L/2-4.5),0,3.9,.5,.84*B,1.5,'a8a195')
        for i in range(3):
            q.block(s*(L/2-2.2),(i-1)*3.6,3.5,.9,.6,.7,'23262a')
    if marfa == 'capace':
        for i in range(7):
            u = (i-3)*(L-10.)/7
            loft(q,[[(u+e*(L-11.)/14,.42*B*cos(pi*j/6),4.6+1.5*sin(pi*j/6)) for j in range(7)] for e in (-1,1)],('9fb0a4','8fa195')[i%2])
    else:
        ton = {'ore':'a2492f','piatra':'6d7175','nisip':'dcc089'}[marfa]
        for i in range(6):
            lathe(q,(i-2.5)*(L-12.)/6,0,[(3.6,4.8),(5.2,3.5),(6.6,1.7),(7.2,.3)],ton,9,.4*i)


def convoi():
    e, y, curs = NAVE['convoi'][:3]
    k = 1.36
    c, s = cos(curs), sin(curs)
    loc_ = lambda u, v: Real(e+c*u-s*v,y+s*u+c*v,curs,k)
    for i,(u,v,marfa) in enumerate(((-14.,-7.9,'ore'),(-14.,7.9,'capace'),(71.,-7.9,'capace'),(71.,7.9,'nisip'))):
        q = loc_(u,v)
        slep(q,marfa)
        q.draw('Șlep',0,0,0)
    q = loc_(-78.,0.)
    rings(q,[[(s_*a,t*b,w) for s_,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for a,b,w in ((13.,6.,-1.),(15.,6.6,1.5),(15.4,6.8,3.4))],'234a78')
    rings(q,[[(s_*15.5,t*6.9,w) for s_,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for w in (2.6,3.4)],'e7e0cf',caps=False)
    for v in (-3.6,3.6):
        q.block(15.8,v,3.2,1.2,1.6,6.4,'23262a')
    z = punte(q,-1.,0,3.4,20.,9.6,3.3)
    z = punte(q,1.,0,z,14.,8.2,3.)
    q.block(1.,0,z+.1,15.4,9.4,.25,'e7e0cf')
    z = punte(q,4.,0,z+.2,6.4,6.4,3.1,geam='smoke',pas=1.7)
    q.block(4.,0,z+.15,7.4,7.4,.35,'234a78')
    q.vertical(3.,0,z,z+6.,.2,'Alb',n=4)
    q.block(3.,0,z+4.,.4,4.,.35,'Alb')
    q.block(3.,0,z+6.2,.8,.8,.7,'Lampă pod')
    for v in (-2.7,2.7):
        q.vertical(-7.4,v,9.4,14.4,1.05,'c4442f',.95,8)
        q.vertical(-7.4,v,14.4,15.2,.95,'23262a',.95,8)
    tricolour_real(q,-15.,0,3.4,5.6)
    q.draw('Împingător',0,0,0)


def tricolour_real(q, u, v, z, h):
    """The national flag at the stern."""
    q.vertical(u,v,z,z+h,.14,'Alb',n=4)
    for i,m in enumerate(('26509e','f2c53d','c8322f')):
        a, b = u-.2-1.3*i, u-1.5-1.3*i
        for f in (1,-1):
            q.face([(a,v,z+h-2.6),(b,v+.25,z+h-2.7),(b,v+.25,z+h-.1),(a,v,z+h)][::f],m)


def croaziera():
    """A river cruiser that comes down to the bridge: three rows of cabins and a sun deck."""
    e, y, curs = NAVE['croaziera'][:3]
    q = Real(e,y,curs,1.3)
    def contur(w, k, L=114., B=11.4):
        a = [(-.5*L,-.44),(-.47*L,-.5),(.34*L,-.5),(.43*L,-.38),(.48*L,-.17),(.5*L+.4*w,0.),(.48*L,.17),(.43*L,.38),(.34*L,.5),(-.47*L,.5),(-.5*L,.44)]
        return [(u,v*B*k,w) for u,v in a]
    rings(q,[contur(-1.,.86),contur(.9,.98),contur(1.6,1.)],'8a2f2b')
    rings(q,[contur(1.6,1.),contur(3.2,1.01)],'203a5c')
    rings(q,[contur(3.2,1.01),contur(5.,1.02),contur(5.2,.98)],'Alb')
    q.block(-3.,0,3.9,92.,11.75,.75,'Fereastră')
    z = 5.
    for i,(L,B) in enumerate(((94.,10.8),(88.,10.4))):
        z = punte(q,-5.+i,0,z,L,B,2.8,pas=3.)
        q.block(-5.+i,0,z+.08,L+3.,B+1.3,.22,'f0e9da')
        z += .2
    for s_ in (-1,1):
        q.block(-6.,s_*5.7,z+1.,84.,.1,.12,'Alb')
        for i in range(22):
            q.block(-48.+4.*i,s_*5.7,z+.5,.12,.12,1.,'Alb')
    for u,l in ((-34.,18.),(-6.,16.)):
        q.block(u,0,z+2.7,l,8.4,.2,'2f6fa0')
        for a in (-1,1):
            for b in (-1,1):
                q.vertical(u+.46*a*l,3.9*b,z,z+2.7,.12,'Alb',n=4)
    for i in range(26):
        q.block(8.+1.5*(i%13),(-2.6,2.4)[i > 12],z+.4,.9,2.,.4,('e3a23a','f4f2ea','2f6fa0')[i%3])
    zz = punte(q,34.,0,z,7.,6.6,2.9,geam='smoke',pas=1.8)
    q.block(34.,0,zz+.1,8.,7.6,.3,'203a5c')
    q.vertical(31.,0,zz,zz+4.6,.16,'Alb',n=4)
    q.block(31.,0,zz+4.8,.7,.7,.6,'Lampă pod')
    q.block(-46.,0,z+1.3,5.,4.4,2.6,'Alb')
    tricolour_real(q,-56.,0,5.,6.)
    q.draw('Vas de croazieră',0,0,0)


def bac():
    """The little passenger ferry: a cabin with windows all round and people on the open deck above it."""
    e, y, curs = NAVE['bac'][:3]
    q = Real(e,y,curs,1.36)
    def contur(w, k, L=34., B=8.8):
        return [(u*L+(.35*w if u == .5 else 0.),v*B*k,w) for u,v in ((-.5,-.42),(-.46,-.5),(.24,-.5),(.4,-.3),(.5,0.),(.4,.3),(.24,.5),(-.46,.5),(-.5,.42))]
    rings(q,[contur(-1.,.82),contur(.8,.97),contur(1.4,1.)],'2f6b50')
    rings(q,[contur(1.4,1.),contur(2.7,1.02),contur(2.8,.98)],'Alb')
    z = punte(q,-2.6,0,2.8,23.,7.2,2.7,pas=1.9)
    q.block(-2.6,0,z+.1,24.4,8.3,.22,'2f6b50')
    z += .2
    for s in (-1,1):
        q.block(-5.6,3.9*s,z+1.05,18.,.12,.14,'Alb')
        for i in range(10):
            q.block(-14.4+1.96*i,3.9*s,z+.52,.14,.14,1.05,'Alb')
        for u in (-13.,-8.4,-3.8):
            q.vertical(u,3.2*s,z,z+2.7,.12,'Alb',n=4)
    q.block(-8.4,0,z+2.78,11.4,7.4,.2,'e0b23c')
    zz = punte(q,5.6,0,z,4.8,5.,2.6,geam='smoke',pas=1.4)
    q.block(5.6,0,zz+.12,5.8,6.,.28,'c4442f')
    q.vertical(4.6,0,zz,zz+3.8,.15,'Alb',n=4)
    q.block(4.6,0,zz+4.,.7,.7,.6,'Lampă pod')
    q.vertical(-1.6,-2.4,z,z+2.6,.6,'c4442f',.52,7)
    for i,(u,v) in enumerate(((-12.6,-2.6),(-10.8,1.9),(-9.2,-2.9),(-6.6,-2.7),(-5.8,1.2),(1.2,-2.9),(2.,1.6),(-3.2,2.9))):
        om(Loc(q,u,v,z,1.3*i,1.3),('c23b30','e8dcc0','3f6f9a','5f8a6a','d9b23a','f0e9da','8a4a6a','2f5f94')[i],None)
    tricolour_real(q,-16.6,0,2.8,5.)
    q.draw('Bac de pasageri',0,0,0)


def salupa():
    """A small open launch, a sand bank with gulls and the buoys of the channel."""
    e, y, curs = NAVE['salupa'][:3]
    q = Real(e,y,curs,1.7)
    rings(q,[[(-4.6*a,-1.4*b,w),(2.*a,-1.5*b,w),(4.9*a,0,w+.3*a),(2.*a,1.5*b,w),(-4.6*a,1.4*b,w)] for a,b,w in ((.86,.75,-.3),(1.,1.,.9))],'Alb')
    rings(q,[[(-4.65,-1.45,w),(2.,-1.55,w),(5.,0,w+.3),(2.,1.55,w),(-4.65,1.45,w)] for w in (.6,.86)],'c4442f',caps=False)
    q.block(.6,0,1.5,1.8,2.1,1.3,'smoke')
    q.block(.4,0,2.2,2.4,2.4,.12,'Alb')
    om(Loc(q,-1.6,0,.7),'2f5f94')
    q.draw('Șalupă',0,0,0)
    p = city_parts()
    for u,v,m,t in ((-6.4,-3.3,'c4342c','con'),(-1.8,-2.7,'2f7f55','cil'),(-9.6,-1.4,'2f7f55','cil'),(1.4,-.7,'c4342c','con'),(-12.6,-1.9,'c4342c','con')):
        x, d = cadru(u,v)
        k = 3.1*float(mic(d))
        z = float(apa(d))
        lathe(p,x,d,[(z-.4*k,.3*k),(z,1.1*k),(z+.5*k,1.1*k),(z+.7*k,.5*k)],m,9)
        lathe(p,x,d,[(z+.7*k,.5*k),(z+2.6*k,.16*k)] if t == 'con' else [(z+.7*k,.55*k),(z+2.2*k,.5*k)],m,8)
        p.vertical(x,d,z+2.2*k,z+3.*k,.16*k,'Baliză' if m[0] == 'c' else 'Lampă pod',n=5)
    p.draw('Geamanduri',0,0,0)


def pescarus(q, aripa=.3, l=1., ton='f7f4ec', varf='6d7276'):
    """A gull or, larger, a pelican on the wing. aripa is the rise of the wings."""
    corp(q,((-.62*l,.02*l,.02*l,0),(-.3*l,.12*l,.1*l,0),(.12*l,.13*l,.12*l,.02*l),(.42*l,.05*l,.06*l,.05*l)),6,lambda j,i: ton)
    for s in (-1,1):
        a, b, c, e = (.24*l,s*.08*l,.05*l), (-.22*l,s*.08*l,.05*l), (.2*l,s*.72*l,(.05+aripa)*l), (-.14*l,s*.72*l,(.05+aripa)*l)
        f, g = (-.02*l,s*1.42*l,(.05+.7*aripa)*l), (-.16*l,s*1.36*l,(.05+.72*aripa)*l)
        for t in (1,-1):
            q.face([a,c,e,b][::t],ton)
            q.face([c,f,g,e][::t],varf)


def pasari():
    """Pelicans in a skein over the river, gulls over the convoy and on the sand bank."""
    p = city_parts()
    for i,(u,v) in enumerate(((-.25,5.5),(-.8,5.72),(.35,5.66),(-1.33,5.9),(.95,5.84),(-1.86,6.08),(1.5,6.))):
        d = 6.+.9*i
        q = Loc(p,*(lens.at(u,.5-v/lens.rise,d)[0],d,lens.at(u,.5-v/lens.rise,d)[1]),2.75+.05*sin(3*i),.27)
        pescarus(q,(.34,.1,.4,.22,.3,.05,.36)[i],1.,'f8f3e8','3a3c40')
        q.tube((.4,0,.06),(.86,0,0.),.06,'e8a03c',.02,4)
    p.draw('Pelicani în zbor',0,0,0)
    p = city_parts()
    for i,(u,v,d) in enumerate(((-6.6,-.2,2.),(-5.2,.35,4.),(-3.3,-.45,1.),(-8.,-.75,3.),(3.1,-1.9,-4.),(-1.1,-3.7,-10.),(1.6,-5.3,-18.),(-4.6,-4.5,-14.),(4.9,-8.6,-30.),(-2.4,-9.4,-34.))):
        x, z = lens.at(u,.5-v/lens.rise,d)
        pescarus(Loc(p,x,d,z,(.4,2.6,.1,3.,.8,2.4,.3,2.9,2.5,.5)[i],.17+.0021*max(0.,-d)),(.3,.1,-.12,.36,.24,.05,.32,-.1,.28,.16)[i])
    p.draw('Pescăruși',0,0,0)


NISIP_ = -9.2,-4.35,3.1,.2                  # the sand bank in the frame


def grind():
    """A low sand bank off the shore with resting birds."""
    a, b, w, l = NISIP_
    n, r = 34, Random(8)
    val_ = [1.+.2*sin(2*i*tau/n+1.)+.1*sin(5*i*tau/n) for i in range(n)]
    def at(i, g, h):
        t = i*tau/n
        x, d = cadru(a+w*g*val_[i%n]*cos(t),b+l*g*val_[i%n]*sin(t))
        return x, d, float(apa(d))+h
    p = city_parts()
    rows = [(1.12,-.06,'a08c60'),(.96,.03,'cdb684'),(.7,.09,'Nisip'),(.3,.13,'Nisip')]
    for (g0,h0,_),(g1,h1,m) in zip(rows,rows[1:]):
        for i in range(n):
            p.face([at(i,g0,h0),at(i+1,g0,h0),at(i+1,g1,h1),at(i,g1,h1)],m)
    p.face([at(i,.3,.13) for i in range(n)],'Nisip')
    p.draw('Banc de nisip',0,0,0)
    p = city_parts()
    for i in range(19):
        t, g = r.uniform(0,tau), .72*sqrt(r.random())
        x, d = cadru(a+w*g*cos(t),b+l*g*sin(t))
        q = Loc(p,x,d,float(apa(d))+.1,r.uniform(0,tau),.24)
        alb = i%4
        corp(q,((-.7,.03,.03,.5),(-.3,.18,.16,.44),(.2,.2,.2,.46),(.5,.08,.1,.56)),6,lambda j,i_: 'f7f4ec' if alb else '2e3034')
        q.tube((.4,0,.56),(.52,0,.86),.08,'f7f4ec' if alb else '2e3034',.09,5)
        q.tube((.5,0,.86),(.84,0,.8),.04,'e8a03c',.01,3)
    p.draw('Păsări pe nisip',0,0,0)


convoi()
croaziera()
bac()
salupa()
pasari()
grind()


# --- The fishermen's yard -------------------------------------------------------------------------------------------------

group('14  •  Cherhana')


def tarm(d, o, parte):
    """x at depth d where the ground lies o widths of a bank from the side arm. parte -1 is the left shore, 1 the right one."""
    xs = np.interp(d,garla.p[:,1],garla.p[:,0])+parte*np.arange(0.,16.,.05)
    return float(xs[np.argmax(malul(xs,np.full(len(xs),float(d))) >= o)])


def pe(p, x, d, turn=0., k=1., z=None):
    """Axes in real metres on the meadow or, with z, at that height."""
    return Loc(p,x,d,teren(x,d)-.01 if z is None else z,turn,k*float(mic(d)))


def fereastra(q, u, v, w, l=.86, h=1.12, lateral=False):
    """A blue framed window with shutters. lateral: in the gable instead of the front."""
    def scandura(a, b, l_, h_, gros, m):
        q.block(*((v,u-a,w+b,gros,l_,h_) if lateral else (u+a,v,w+b,l_,gros,h_)),m)
    scandura(0,0,l+.2,h+.2,.1,'Var albastru')
    scandura(0,0,l,h,.16,'Fereastră')
    scandura(0,0,.06,h,.2,'Alb')
    scandura(0,.12,l,.06,.2,'Alb')
    for s in (-1,1):
        scandura(s*(l/2+.32),0,.4,h+.16,.12,'Var albastru')


def acoperis(q, L, partile, jos, sus, straturi=5):
    """A thick roof of reed in courses, uneven at the edges, with a ridge that is tied down by crossed sticks."""
    for s,r in partile:
        n = hypot(sus-jos,r)
        nv, nw = s*(sus-jos)/n, r/n
        for i in range(straturi):
            a, b = i/straturi, min(1.,(i+1.3)/straturi)
            rows = []
            for j in range(15):
                u, e = -L/2+L*j/14, soarta.uniform(-.07,.07)
                pts = [(s*r*(1-a)+s*e,jos+(sus-jos)*a),(s*r*(1-b),jos+(sus-jos)*b),(s*r*(1-b)+.18*nv,jos+(sus-jos)*b+.18*nw),(s*r*(1-a)+(.4+e)*nv,jos+(sus-jos)*a+(.4+e)*nw)]
                rows.append([(u,v,w) for v,w in pts[::-s]])
            loft(q,rows,'Stuf acoperiș')
    q.tube((-L/2-.1,0,sus+.24),(L/2+.1,0,sus+.24),.34,'Stuf acoperiș',n=8)
    for i in range(int(L/.95)):
        u = -L/2+.4+.95*i
        for s in (-1,1):
            q.tube((u,s*.72,sus-.12),(u+.1,-s*.34,sus+1.),.055,'Lemn vechi',.04,4)


def cherhana():
    """The fishermen's house: whitewash, blue wood and a roof of reed that reaches over the porch."""
    x, d = loc(-6.42,-13.75)
    OCUPAT.append((x,d,2.5))
    p = city_parts()
    q = pe(p,x,d,.5,1.06)
    L, W, H = 10.2, 5.2, 2.75
    q.block(0,0,H/2-.3,L,W,H+.6,'Var')
    q.block(0,0,.12,L+.12,W+.12,.84,'Var albastru')
    f = -W/2
    q.block(0,f-.85,.06,L+.2,1.7,.5,'Lemn vechi')
    for i in range(6):
        u = -L/2+.12+i*(L-.24)/5
        q.block(u,f-1.55,1.35,.15,.15,2.3,'Var albastru')
        for s in (-1,1):
            q.tube((u,f-1.55,2.),(u+.42*s,f-1.55,2.46),.05,'Var albastru',n=4)
        if i in (0,1,3,4):
            m = u+(L-.24)/10
            for w in (.62,1.12):
                q.block(m,f-1.55,w,(L-.24)/5,.07,.08,'Var albastru')
            for e in (-.6,-.2,.2,.6):
                q.block(m+e,f-1.55,.86,.07,.05,.5,'Var albastru')
    q.block(0,f-1.55,2.54,L+.4,.18,.2,'Var albastru')
    q.block(0,f-.04,1.36,1.12,.12,2.16,'Alb')
    q.block(0,f-.08,1.32,.92,.12,2.04,'Var albastru')
    q.block(0,f-.12,1.9,.6,.1,.6,'Fereastră')
    q.block(0,f-1.95,.0,1.7,.7,.3,'Lemn vechi')
    for u in (-3.7,-1.75,2.1,4.):
        fereastra(q,u,f-.02,1.5)
    fereastra(q,.9,-L/2-.02,1.5,lateral=True)
    fereastra(q,-1.2,-L/2-.02,1.5,lateral=True)
    acoperis(q,L+1.5,((-1,W/2+2.05),(1,W/2+.75)),2.28,5.75)
    for s in (-1,1):
        u = s*L/2
        g = [(u,W/2,H),(u,-W/2,H),(u,-W/2,3.75),(u,0,5.65)]
        q.face(g[::-s],'Lemn vechi')
        for i in range(-4,5):
            h = 5.5-abs(i)*.56*(5.7-H)/(W/2)
            q.block(u+.03*s,.56*i,(H+h)/2,.06,.07,max(.1,h-H),'Var albastru')
        for t in (-1,1):       # the two little horses that cross at the ridge
            q.tube((s*(L/2+.72),t*1.1,4.75),(s*(L/2+.74),-t*.55,6.5),.09,'Var albastru',.07,4)
            q.tube((s*(L/2+.74),-t*.55,6.5),(s*(L/2+.74),-t*1.,6.42),.09,'Var albastru',.05,4)
    q.block(2.7,.7,5.3,.8,.8,2.7,'Var')
    q.block(2.7,.7,6.7,1.02,1.02,.18,'8d4632')
    q.block(2.7,.7,6.86,.6,.6,.2,'smoke')
    # On the porch: a bench, a table, baskets, plaits of onions, oars against the wall and a lantern.
    q.block(-2.7,f-.42,.66,1.9,.42,.08,'Lemn')
    for u in (-3.5,-1.9):
        q.block(u,f-.42,.46,.08,.38,.36,'Lemn')
    q.block(3.1,f-.8,1.02,1.3,.75,.08,'Lemn')
    q.block(3.1,f-.8,.66,.16,.5,.66,'Lemn vechi')
    for u,m in ((1.3,'c9a066'),(1.75,'a97d4b'),(4.6,'c9a066')):
        lathe(q,u,f-.5,[(.31,.18),(.62,.27)],m,8)
    for u in (-4.6,-4.3,1.15):
        q.tube((u,f-.3,.32),(u+.2,f-.12,3.),.05,'Lemn',n=4)
        q.block(u,f-.3,.5,.2,.05,.6,'Lemn')
    om(Loc(q,-2.7,f-.5,.24,-pi/2),'7a4a3a','6d5a45','4a4a44',jos=True)
    q.vertical(.9,f-1.5,2.05,2.42,.03,'Fier',n=3)
    q.block(.9,f-1.5,1.95,.26,.26,.36,'Lampă pod')
    p.draw('Cherhana',0,0,0)
    lumini.append(('Cherhana',q.punct(.9,f-2.1,1.9),26.,.12,'ffc27c',None))


def plasa(q, l, h, m, dx=0., pas=.42):
    """A net hung between two poles, drawn as the crossing lines of its mesh."""
    for u in (0.,l):
        q.vertical(u,0,-.3,h+.35,.08,'Lemn vechi',.06,5)
    top = lambda t: h-.7*t*(1-t)
    jos = lambda t: .28+.12*sin(9*t)
    at = lambda t, r: (l*t,.16*sin(5*t+2*r),jos(t)+(top(t)-jos(t))*r)
    pasi_, g = 5, .034
    for sens in (1,-1):
        t0 = -h/l
        while t0 < 1.:
            drum_ = [(t0+(h/l)*i/pasi_,i/pasi_) for i in range(pasi_+1)]
            for (a,r0),(b,r1) in zip(drum_,drum_[1:]):
                if 0. <= a and b <= 1.:
                    a_, b_ = (a,b) if sens > 0 else (1-a,1-b)
                    p0, p1 = at(a_,r0), at(b_,r1)
                    q.face([(p0[0]-g,p0[1],p0[2]),(p0[0]+g,p0[1],p0[2]),(p1[0]+g,p1[1],p1[2]),(p1[0]-g,p1[1],p1[2])],m)
            t0 += pas/l
    for i in range(12):
        a, b = at(i/12,1.), at((i+1)/12,1.)
        q.tube(a,b,.045,'Lemn',n=3)
        q.block(*at((i+.5)/12,1.),.2,.14,.14,('e07a3a','f4f2ea')[i%2])


def lotca(q, dunga, L=7.8, B=1.7, incarcata=True):
    """The tarred boat of the Danube fishermen, pointed and raised at both ends, with a painted strake."""
    n = 12
    def contur(w, k, e):
        jum = [((i/n-.5)*L*e,.5*B*k*sin(pi*i/n)**.75,w+.85*abs(2*i/n-1)**3.) for i in range(n+1)]
        return [(u,-b,z) for u,b,z in jum]+[(u,b,z) for u,b,z in jum[-2:0:-1]]
    a, b, c, e = contur(-.22,.55,.84), contur(.2,.92,.95), contur(.5,1.,1.), contur(.68,1.04,1.01)
    rings(q,[a,b,c],'Smoală',caps=False)
    q.face(a[::-1],'Smoală')
    rings(q,[c,e],dunga,caps=False)
    rings(q,[e,contur(.68,.9,.96),contur(.2,.74,.86)],'Lemn vechi',caps=False)
    q.face(contur(.2,.74,.86),'7d6a50')
    for u in (-2.1,-.2,1.8):
        q.block(u,0,.52,.34,B*(.6 if abs(u) > 1 else .84),.06,'Lemn')
    if incarcata:
        lathe(q,-1.2,0,[(.2,.62),(.5,.54),(.74,.2)],'6f8f7a',9)
        lathe(q,.9,.1,[(.2,.3),(.62,.32)],'c9a066',8)
        q.tube((-.6,-.4,.62),(2.9,-.2,.8),.045,'Lemn',n=4)


class Intors(Loc):
    """Upside down, keel up."""
    def add(self, vs, fs, m):
        super().add([(u,-v,1.42-w) for u,v,w in vs],fs,m)


def vasle(q, u=-.1):
    """Both oars out."""
    for s in (-1,1):
        q.tube((u,s*.35,.95),(u-.9,s*2.7,.1),.045,'c9a476',n=4)
        q.face([(u-.8,s*2.45,.2),(u-1.05,s*3.1,.02),(u-.86,s*3.2,.02),(u-.6,s*2.55,.2)][::s],'c9a476')


def ponton():
    """The landing stage, planks on posts, with a wider head where the boats tie up."""
    d = -47.2
    x = tarm(d,.7,-1)
    a = float(apa(d))
    OCUPAT.append((x-.3,d,1.1))
    p = city_parts()
    q = Loc(p,x,d,a,-.1,float(mic(d))*1.04)
    U = 11.4
    r = Random(3)
    for i in range(int(U/.34)):
        q.block(.17+.34*i,r.uniform(-.05,.05),1.02,.29,2.1+r.uniform(0.,.14),.09,('Lemn','Lemn vechi','Lemn','b08a60')[r.randrange(4)])
    for i in range(20):
        q.block(U+1.2+r.uniform(-.05,.05),-3.4+.36*i,1.02,2.7+r.uniform(0.,.14),.3,.09,('Lemn','Lemn vechi','Lemn','b08a60')[r.randrange(4)])
    for v in (-.8,.8):
        q.block(U/2,v,.9,U,.14,.16,'Lemn vechi')
    stalpi = [(u,s*1.1) for u in (.5,3.6,6.8,10.) for s in (-1,1)]+[(U+.1,-3.4),(U+2.4,-3.4),(U+2.4,0.),(U+.1,3.5),(U+2.4,3.5)]
    for u,v in stalpi:
        q.vertical(u,v,-2.4,1.5+r.uniform(-.1,.4),.13,'Lemn vechi',.12,7)
        q.vertical(u,v,-.3,.35,.15,'4f5340',n=7)
    for (a_,b_),(c_,e_) in ((stalpi[0],stalpi[2]),(stalpi[2],stalpi[4]),(stalpi[4],stalpi[6])):
        q.tube((a_,b_,.0),(c_,e_,.86),.06,'Lemn vechi',n=4)
    # A lamp on a post, crates of fish, a heap of nets, buckets, and people.
    q.vertical(U+2.2,3.2,1.,4.3,.08,'Lemn vechi',.06,6)
    q.tube((U+2.2,3.2,4.15),(U+1.3,3.1,4.25),.05,'Lemn vechi',n=4)
    q.block(U+1.3,3.1,3.98,.34,.34,.44,'Lampă pod')
    lumini.append(('Ponton',q.punct(U+1.2,2.6,3.6),30.,.1,'ffcf8e',None))
    for u,v,w in ((U+.6,-2.4,0),(U+.7,-2.35,1),(U+1.5,-2.6,0)):
        q.block(u,v,1.26+.36*w,.8,.52,.3,('3f79a8','c9a066','4f8f6b')[int(w+u*3)%3])
        q.block(u,v,1.42+.36*w,.7,.42,.04,'d5dadb')
    lathe(q,8.7,.5,[(1.05,.62),(1.4,.5),(1.62,.18)],'5f8a7a',9)
    lathe(q,2.4,-.6,[(1.05,.2),(1.45,.25)],'8f9aa0',8)
    om(Loc(q,9.6,-.2,1.06,2.9),'d9d2c0',maini=((.5,-.2,1.15),(.5,.2,1.1)))
    om(Loc(q,U+2.35,1.4,.62,0.),'c4442f','e8dcc0','4a6a8a',jos=True,maini=((.5,-.12,.95),(.5,.12,.95)))
    q.tube((U+2.8,1.4,1.6),(U+6.6,1.2,3.3),.03,'c9a476',.012,4)
    om(Loc(q,1.4,.3,1.06,.1),'4f7fa8',maini=((.1,-.4,.9),(.15,.45,.62)))
    lathe(q,1.6,.86,[(1.1,.16),(1.5,.21)],'4f8f6b',8)
    p.draw('Ponton',0,0,0)
    return q


def barci():
    """Black boats at the stage, on the shore and on the water. One man hauls his net."""
    for u,v,t,m in ((6.2,-2.3,.05,'c4442f'),(16.2,.6,1.45,'2f7fae'),(5.6,2.5,-.06,'4f8f5b')):
        lotca(Loc(STAGIU,u,v,0.,t,1.),m)
    STAGIU.into.draw('Lotci la ponton',0,0,0)
    p = city_parts()
    x, d = loc(1.7,-12.4)
    q = Loc(p,x,d,float(apa(d)),.32,float(mic(d))*1.1)
    lotca(q,'e0b23c')
    vasle(q,.7)
    q.vertical(3.,.0,.6,2.1,.035,'Fier',n=4)
    q.block(3.,.0,2.16,.24,.24,.32,'Lampă pod')
    lumini.append(('Felinar',q.punct(2.7,-.4,2.),12.,.08,'ffcf8e',None))
    om(Loc(q,-1.5,.1,.24,2.6),'3f5a78',maini=((.62,-.3,.98),(.62,.3,.92)))
    om(Loc(q,1.2,0,.24,pi),'a8482f','2c2f33',jos=True)
    q.face([(-2.1,.15,1.1),(-1.95,.55,1.1),(-1.9,1.5,.05),(-2.5,1.2,.05)],'5f8a7a')
    q.face([(-2.5,1.2,.05),(-1.9,1.5,.05),(-1.95,.55,1.1),(-2.1,.15,1.1)],'5f8a7a')
    for i in range(30):                    # the floats of the net lie in a wide bow
        t = i/29
        q_ = Loc(q,-2.2-9.5*t,1.4+7.*sin(pi*t*.8),0.)
        q_.block(0,0,.04,.26,.26,.2,('f4f2ea','e07a3a')[i%3 == 0])
    p.draw('Lotcă cu pescari',0,0,0)
    p = city_parts()
    x, d = tarm(-55.4,.42,-1)-.1, -55.4
    q = pe(p,x,d,.42,1.05)
    lotca(q,'2f7fae',incarcata=False)
    OCUPAT.append((x,d,1.3))
    x, d = loc(-8.4,-17.)
    OCUPAT.append((x,d,1.4))
    q = pe(p,x,d,-.22,1.)
    for u in (-2.,2.):
        q.block(u,0,.3,.14,1.5,.12,'Lemn vechi')
        for v in (-.6,.6):
            q.block(u,v,.1,.12,.12,.5,'Lemn vechi')
    lotca(Intors(q,0,0,.3),'c4442f',incarcata=False)
    om(Loc(q,.4,-1.5,0,pi/2),'e8dcc0','4a5a6a','6a5a48',maini=((.72,-.2,1.12),(.6,.3,1.)))
    lathe(q,2.6,-1.3,[(0,.24),(.44,.27)],'2b2826',8)
    p.draw('Lotci pe mal',0,0,0)


def curte():
    """Nets on poles, a drying line for fish, stacks of cut reed, barrels and the kettle over the fire."""
    p = city_parts()
    for u,v,t,l,h,m in ((-9.7,-16.1,.08,8.,2.2,'c9b48a'),(-11.6,-15.1,.2,7.,2.1,'5f8f86'),(-6.4,-15.75,-.06,5.6,2.,'b5654a')):
        x, d = loc(u,v)
        plasa(pe(p,x,d,t),l,h,m)
    p.draw('Năvoade la uscat',0,0,0)
    p = city_parts()
    for i,(u,v,h) in enumerate(((-12.4,-13.4,1.),(-13.3,-13.,1.15),(-11.5,-12.9,1.1),(-12.5,-12.5,.95),(-14.1,-13.7,.9),(-13.2,-14.1,1.05))):
        x, d = loc(u,v)
        OCUPAT.append((x,d,.4))
        q = pe(p,x,d,i,h)
        lathe(q,0,0,[(-.1,1.15),(1.1,.86),(2.4,.3),(2.7,.2),(3.3,.46)],'Stuf acoperiș',10)
        lathe(q,0,0,[(2.42,.33),(2.62,.27)],'8d6a42',8)
    p.draw('Glugi de stuf',0,0,0)
    x, d = loc(-4.7,-14.5)
    x -= .25
    OCUPAT.append((x,d,.7))
    p = city_parts()
    q = pe(p,x,d,.2)
    for i in range(3):
        a = i*tau/3+.4
        q.tube((1.05*cos(a),1.05*sin(a),0),(-.06*cos(a),-.06*sin(a),2.5),.05,'Lemn vechi',.04,5)
    q.vertical(0,0,1.25,2.35,.025,'Fier',n=3)
    lathe(q,0,0,[(.62,.2),(.72,.42),(1.05,.46),(1.2,.42)],'2b2c2e',10)
    q.vertical(0,0,1.12,1.16,.4,'b5703a',n=10)
    for i in range(7):
        a = i*tau/7
        q.tube((.6*cos(a),.6*sin(a),.04),(.05*cos(a),.05*sin(a),.26),.07,'4a3a2e',.05,4)
        q.tube((.16*cos(a),.16*sin(a),.08),(.1*cos(a+.7),.1*sin(a+.7),.62),.09,'Jar',.01,4)
        lathe(q,.86*cos(a+.2),.86*sin(a+.2),[(0,.17),(.16,.1)],'8f8a80',5)
    om(Loc(q,-1.5,-.3,0,.2),'5f7f4f','6d5a45',maini=((.9,-.1,1.25),(.35,.3,1.)))
    q.tube((-.6,-.35,1.25),(-.1,-.05,1.15),.03,'Lemn',n=4)
    p.draw('Ceaun pe foc',0,0,0)
    lumini.append(('Foc',q.punct(0,-.5,.9),22.,.14,'ff8a3c',None))
    m = q.punct(0,0,1.5)
    bd.plume('Ceaun',m[0],m[1],m[2],1.5,mouth=.05,lean=.5,wide=.12,haze=.05,seed=4,paint=False)
    p = city_parts()
    for u,v,t in ((-9.4,-13.6,0),(-9.75,-13.8,1),(-9.3,-14.15,2)):
        x, d = loc(u,v)
        q = pe(p,x,d)
        lathe(q,0,0,[(0,.36),(.45,.44),(.9,.36)],('2f6f9a','a8683a','2f6f9a')[t],10)
        for w in (.16,.72):
            lathe(q,0,0,[(w,.42),(w+.08,.43)],'5a5d5c',10,caps=False)
    x, d = loc(-10.5,-14.2)
    q = pe(p,x,d,.3)
    for i in range(6):
        q.block(.5*(i%3)-.5,.1*(i > 2),.2+.36*(i > 2),.46,.7,.32,('c9a066','3f79a8','c9a066','4f8f6b')[i%4])
    # Bream drying on a line between two forked sticks.
    x, d = loc(-3.75,-16.9)
    x = min(x,tarm(d,1.,-1)-.4)
    q = pe(p,x,d,.12)
    for u in (-1.8,1.8):
        q.vertical(u,0,0,1.9,.05,'Lemn vechi',n=4)
    q.tube((-1.8,0,1.85),(1.8,0,1.85),.025,'Lemn',n=3)
    for i in range(9):
        u = -1.5+.375*i
        for f in (1,-1):
            q.face([(u-.12,0,1.55),(u,0,1.18),(u+.12,0,1.55),(u,0,1.84)][::f],'c3ccd0')
    p.draw('Butoaie și lăzi',0,0,0)


lumina('Jar','ff7a24','c8641e',day=1.2,evening=4.,dusk=8.,night=9.,dawn=4.)
cherhana()
STAGIU = ponton()
STAGIU.into = city_parts()
barci()
curte()


def curent():
    """The electricity line along the track. On the last pole storks have built their nest."""
    p = city_parts()
    capete = []
    for i,(u,v) in enumerate(((-24.5,-9.6),(-19.6,-9.1),(-14.8,-8.9),(-10.6,-9.3),(-5.7,-10.7))):
        x, d = loc(u,v)
        q = pe(p,x,d,(0.,0.,-.1,-.3,-.4)[i],1.15)
        q.vertical(0,0,-.3,9.,.15,'Lemn vechi',.1,6)
        q.block(0,0,8.5,.12,1.9,.12,'Lemn vechi')
        if i in (3,4):
            q.tube((0,0,6.4),(.9,-.9,6.9),.05,'Fier',n=4)
            q.block(.9,-.9,6.84,.5,.3,.14,'Lampă pod')
            lumini.append(('Stâlp',q.punct(1.,-1.1,6.5),26.,.1,'ffd29a',None))
        row = []
        for v_ in (-.8,.8):
            q.vertical(0,v_,8.56,8.78,.06,'Alb',n=5)
            row.append(q.punct(0,v_,8.78))
        capete.append(row)
    for a,b in zip(capete,capete[1:]):
        for r,s in zip(a,b):
            fir = [tuple(r[k]+(s[k]-r[k])*t-(k == 2)*1.1*t*(1-t) for k in range(3)) for t in (0,.2,.4,.6,.8,1.)]
            for m,n in zip(fir,fir[1:]):
                p.tube(m,n,.008,'Fier',n=3)
    p.draw('Linie electrică',0,0,0)
    r = Random(6)
    p = city_parts()
    q = Loc(q,0,0,0,0,1.)
    q.into.into = p
    lathe(q,0,0,[(8.85,.3),(9.2,.95),(9.75,1.12),(9.8,.7),(9.6,.2)],'8a7450',12)
    for _ in range(46):
        a, b = r.uniform(0,tau), r.uniform(0,tau)
        w = r.uniform(9.1,9.8)
        q.tube((1.*cos(a),1.*sin(a),w),(1.*cos(a)+.6*cos(b),1.*sin(a)+.6*sin(b),w+r.uniform(-.12,.2)),.035,('6d5a3e','a08a60')[_%2],n=3)
    p.draw('Cuib de barză',0,0,0)
    p = city_parts()
    q.into.into = p
    barza(Loc(q,.25,.1,9.7,2.7,1.35))
    barza(Loc(q,-.3,-.1,9.7,.3,1.35),True)
    p.draw('Berze',0,0,0)


def barza(q, sus=False, alb='f8f4ea', negru='2a2b2e', rosu='d8502f', h=1.):
    """A white stork, one metre high. sus: the bill thrown back, as they clatter."""
    for v in (-.07,.07):
        q.tube((0,v,.5*h),(.02,v,0),.026,rosu,n=4)
    corp(q,((-.42,.03,.03,.46),(-.26,.12,.09,.52),(0.,.17,.15,.6),(.2,.13,.13,.68),(.32,.05,.06,.74)),7,lambda j,i: negru if j < 2 and i < 4 else alb)
    q.tube((.27,0,.72),(.36,0,1.02) if not sus else (.2,0,1.),.06,alb,.045,5)
    if sus:
        q.tube((.2,0,1.),(.02,0,1.1),.055,alb,.05,5)
        q.tube((.02,0,1.1),(-.34,0,.98),.03,rosu,.008,4)
    else:
        q.tube((.35,0,1.02),(.46,0,1.06),.055,alb,.045,5)
        q.tube((.45,0,1.05),(.8,0,.9),.03,rosu,.008,4)


curent()


# --- The pasture ----------------------------------------------------------------------------------------------------------

group('15  •  Islaz')


def vaca(q, ton, k, paste=True):
    """A cow, 2.4 m long, that looks along u. k gives another pattern of patches."""
    alb = 'f2ebdd'
    petice = ((),((2,3),(2,4),(2,7),(2,0)),((3,0),(3,1),(3,3),(3,4),(4,3)),((0,1),(0,2),(1,1),(1,2),(1,0),(1,3)))[k%4]
    pata = lambda j,i: alb if i in (5,6) or (j,i) in petice else ton
    corp(q,((-1.2,.13,.14,1.2),(-1.08,.38,.4,1.12),(-.6,.46,.46,1.04),(.1,.48,.48,1.),(.65,.42,.46,1.05),(1.,.28,.36,1.18),(1.2,.15,.2,1.28)),8,pata)
    for u in (-.92,.78):
        for v in (-.25,.25):
            q.tube((u,v,.85),(u+.04,v,0.),.13,alb if u > 0 else ton,.075,5)
    if paste:
        q.tube((1.05,0,1.22),(1.52,0,.7),.23,ton,.15,6)
        q.tube((1.46,0,.78),(1.74,0,.2),.17,alb,.11,6)
        corn = 1.5,.84
    else:
        q.tube((1.05,0,1.26),(1.52,0,1.6),.24,ton,.16,6)
        q.tube((1.42,0,1.66),(1.98,0,1.42),.17,alb,.11,6)
        corn = 1.46,1.78
    for s in (-1,1):
        q.tube((corn[0],s*.12,corn[1]),(corn[0]+.06,s*.36,corn[1]+.16),.04,'e8dcc0',.015,3)
    q.tube((-1.2,0,1.25),(-1.32,.05,.4),.045,ton,.06,3)


def cal(q, ton='7c4a2a', coama='2b211c', pas=.18, paste=False):
    """A horse, in harness or grazing."""
    corp(q,((-1.12,.13,.14,1.32),(-1.02,.33,.36,1.24),(-.6,.38,.38,1.18),(0.,.36,.36,1.12),(.5,.36,.4,1.18),(.85,.24,.3,1.32),(1.,.12,.18,1.42)),8,lambda j,i: ton)
    if paste:
        q.tube((.78,0,1.3),(1.48,0,.72),.24,ton,.13,7)
        q.tube((1.42,0,.8),(1.66,0,.16),.14,ton,.08,6)
        q.tube((.74,0,1.5),(1.5,0,.9),.07,coama,.05,4)
    else:
        q.tube((.76,0,1.32),(1.3,0,1.98),.25,ton,.15,7)
        q.tube((1.2,0,1.98),(1.68,0,1.62),.15,ton,.09,6)
        q.tube((.66,0,1.56),(1.18,0,2.12),.07,coama,.06,4)
    for s in (-1,1):
        if not paste:
            q.tube((1.24,s*.07,2.04),(1.26,s*.09,2.24),.045,ton,.01,3)
        for u,e in ((-.88,-s),(.72,s)):
            g = (u+.5*pas*e+(.08 if u < 0 else .1),s*.2,.56)
            q.tube((u,s*.2,1.),g,.12,ton,.07,5)
            q.tube(g,(u+pas*e,s*.2,0.),.07,ton,.075,5)
    q.tube((-1.1,0,1.4),(-1.34,0,.5),.09,coama,.05,4)


def caruta(q):
    """A cart loaded with hay behind a brown horse, a man on the seat and a boy in the hay."""
    for u in (-1.3,1.25):
        for s in (-1,1):
            q.tube((u,.86*s,.52),(u,.98*s,.52),.52,'3a332c',n=12)
            q.tube((u,.84*s,.52),(u,1.01*s,.52),.13,'c23b30',n=6)
            for i in range(4):
                a = i*pi/4
                q.tube((u-.44*cos(a),1.*s,.52-.44*sin(a)),(u+.44*cos(a),1.*s,.52+.44*sin(a)),.035,'d9b77c',n=3)
    q.block(0,0,.82,3.9,1.3,.14,'Lemn vechi')
    for s in (-1,1):
        pts = [(-2.,s*.62,.86),(2.,s*.62,.86),(2.15,s*.98,1.5),(-2.15,s*.98,1.5)]
        q.face(pts[::-s],'2f7f8a')
        q.face(pts[::s],'2f7f8a')
        q.tube((-2.2,s*.98,1.52),(2.2,s*.98,1.52),.05,'e0b23c',n=4)
        for i in range(6):
            q.tube((-1.8+.72*i,s*.64,.9),(-1.86+.74*i,s*1.,1.5),.035,'e0b23c',n=3)
    corp(q,((-2.5,.3,.2,1.5),(-2.2,.95,.62,1.6),(-1.,1.12,.98,1.72),(.4,1.1,.92,1.7),(1.1,.8,.6,1.55),(1.35,.3,.2,1.4)),10,lambda j,i: 'Fân')
    for s in (-1,1):
        q.tube((1.9,s*.42,.9),(4.7,s*.44,1.06),.045,'Lemn',n=4)
    om(Loc(q,1.45,0,.9),'3f5f86','4a3a2c','4a4038',jos=True,maini=((.62,-.12,1.),(.62,.12,1.)))
    om(Loc(q,-1.4,.2,2.05,.5),'c4442f','d3b878','4a5a6a',jos=True)
    for s in (-1,1):
        q.tube((2.05,s*.12,1.86),(4.5,s*.2,1.52),.02,'2b2826',n=3)
    cal(Loc(q,4.1,0,0))


def cumpana(q):
    """A well with a swing beam and a trough, as on every pasture of the plain."""
    q.tube((0,0,-.1),(0,0,4.4),.18,'Lemn vechi',.15,7)
    for s in (-1,1):
        q.tube((0,0,4.1),(0,s*.34,5.3),.12,'Lemn vechi',.09,5)
    q.tube((-4.4,0,3.1),(4.1,0,7.1),.19,'Lemn',.09,6)
    q.block(-3.9,0,3.,1.1,.62,.7,'8f8a80')
    q.tube((4.1,0,7.1),(4.1,0,1.7),.045,'Lemn',n=4)
    lathe(q,4.1,0,[(1.05,.22),(1.7,.3)],'Lemn vechi',8)
    lathe(q,4.1,0,[(0,1.05),(.9,1.05),(.9,.8),(.1,.8)],'Var',12,caps=False)
    lathe(q,4.1,0,[(.92,1.1),(1.02,1.1)],'Var albastru',12)
    q.block(8.,-.5,.4,5.2,.95,.62,'Lemn vechi')
    q.block(8.,-.5,.73,4.9,.68,.03,'9fc0cf')


def oaie(q, ton='ece4d2', paste=True):
    """A sheep; a tuft of wool on four thin legs."""
    corp(q,((-.62,.06,.06,.66),(-.52,.24,.24,.64),(-.15,.31,.31,.62),(.25,.3,.3,.63),(.5,.18,.2,.68),(.6,.05,.06,.72)),8,lambda j,i: ton)
    cap = '3a322c' if ton != '4a3f36' else '2b2522'
    q.tube((.5,0,.74),(.88,0,.34) if paste else (.86,0,.88),.12,cap,.07,5)
    for u in (-.34,.32):
        for v in (-.14,.14):
            q.tube((u,v,.46),(u,v,0),.04,cap,n=3)


def capita(q, h=1.):
    """A haystack round its pole."""
    lathe(q,0,0,[(-.05,1.5*h),(.5,1.8*h),(1.4*h,1.68*h),(2.5*h,1.12*h),(3.3*h,.45*h),(3.6*h,.12)],'Fân',12)
    q.vertical(0,0,3.3*h,4.5*h,.06,'Lemn vechi',n=4)


def gard(p, linie, s0, s1, o, pas=2.6):
    """A fence of posts and two rails along a track."""
    s, puncte = s0, []
    while s < s1:
        x, d, a = linie.at(s,o)
        if malul(x,d) > .5:
            puncte.append((x,d))
        s += pas*float(mic(d))
    for i,(x,d) in enumerate(puncte):
        k, z = float(mic(d)), teren(x,d)
        p.vertical(x,d,z-.05,z+(1.3+.1*sin(5*i))*k,.09*k,'Lemn vechi',.075*k,5)
        if i and hypot(x-puncte[i-1][0],d-puncte[i-1][1]) < 4.*k:
            a, b = puncte[i-1]
            y, l = teren(a,b), float(mic(b))
            for w in (.5,1.05):
                p.tube((a,b,y+w*l),(x,d,z+w*k),.045*k,'Lemn',n=4)


def foc(u, v, putere):
    """A small fire between stones, with logs to sit on."""
    x, d = loc(u,v)
    OCUPAT.append((x,d,.7))
    p = city_parts()
    q = pe(p,x,d,u,1.15)
    for i in range(8):
        a = i*tau/8
        lathe(q,.7*cos(a),.7*sin(a),[(-.03,.18),(.17,.11)],'8f8a80',5,a)
        if i%2:
            q.tube((.5*cos(a),.5*sin(a),.05),(.04*cos(a),.04*sin(a),.3),.07,'4a3a2e',.05,4)
            q.tube((.15*cos(a),.15*sin(a),.08),(.1*cos(a+.7),.1*sin(a+.7),.74),.11,'Jar',.01,4)
    for a in (.6,2.5):
        q.tube((1.6*cos(a)-.6*sin(a),1.6*sin(a)+.6*cos(a),.16),(1.6*cos(a)+.6*sin(a),1.6*sin(a)-.6*cos(a),.16),.17,'Lemn vechi',n=7)
    p.draw('Foc de tabără',0,0,0)
    lumini.append(('Foc',q.punct(.2,-.6,.9),putere,.14,'ff8a3c',None))


def turme():
    foc(-10.2,-18.4,26.)
    foc(15.3,-13.1,30.)
    # Romanian pied cattle come down to the water, a few graze behind.
    r = Random(12)
    p = city_parts()
    for i,(d,o,t,paste) in enumerate(((-43.6,-.2,2.9,True),(-42.,-.12,3.3,True),(-45.2,.35,3.05,False),(-40.3,.5,2.6,True),(-44.4,1.9,2.2,True),(-41.3,2.3,.3,True),(-46.6,1.9,3.6,False),(-43.4,4.1,.6,True),(-46.2,4.5,2.7,True),(-44.9,3.4,.2,True))):
        x = tarm(d,o,1)
        OCUPAT.append((x,d,.3))
        vaca(pe(p,x,d,t+r.uniform(-.15,.15),(1.12,1.,1.08,.62,1.1,1.05,1.15,1.1,1.05,.66)[i]),('a8502c','9c4a2a','b05a34','a8502c','7a3f28','a8502c','2f2c2b','9c4a2a','a8502c','b05a34')[i],i,paste)
    x, d = tarm(-45.8,3.,1), -45.8
    q = pe(p,x,d,2.6)
    om(q,'5f6f4a','d3b878','4a4038',maini=((.5,-.4,1.3),(.2,.3,.9)))
    q.tube((.55,-.42,0),(.45,-.4,1.9),.035,'Lemn',n=4)
    p.draw('Cireadă',0,0,0)
    p = city_parts()
    for i,(u,v,t) in enumerate(((3.6,-10.1,.3),(5.,-9.7,2.8),(6.3,-10.4,.7),(4.6,-10.7,3.3),(2.6,-9.2,2.5))):
        x, d = loc(u,v)
        cal(pe(p,x,d,t,(1.3,1.3,1.35,.95,1.25)[i]),('7c4a2a','3a2c26','d9d2c6','8a5632','5e3a24')[i],('2b211c','1d1a1a','a8a196','4a3020','2b211c')[i],.05,i != 2)
    p.draw('Cai',0,0,0)
    # The cart on its way to the river.
    s = min((abs(DRUM.at(s)[1]+33.6),s) for s in np.arange(0.,DRUM.lung,.25))[1]
    x, d, a = DRUM.at(s)
    p = city_parts()
    caruta(pe(p,x,d,a,1.35))
    p.draw('Căruță cu fân',0,0,0)
    p = city_parts()
    x, d = loc(9.35,-11.9)
    q = pe(p,x,d,pi-.1,1.15)
    cumpana(q)
    for u in (0.,4.1,8.):
        OCUPAT.append((*q.punct(u,0.)[:2],.45))
    p.draw('Cumpănă',0,0,0)
    p = city_parts()
    for i,(u,v,t) in enumerate(((6.9,2.1,-pi/2+.12),(8.6,2.2,-pi/2-.1))):
        x, d, _ = q.punct(u,v)
        vaca(pe(p,x,d,pi-.1+t,1.1),('a8502c','9c4a2a')[i],i+1)
    p.draw('Vaci la jgheab',0,0,0)
    p = city_parts()
    for u,v,h in ((15.6,-11.2,1.1),(17.4,-10.7,1.),(19.4,-11.4,1.15),(18.3,-12.3,.95),(21.2,-10.8,1.05),(23.,-11.6,1.1)):
        x, d = loc(u,v)
        OCUPAT.append((x,d,.42))
        capita(pe(p,x,d,u,h))
    p.draw('Căpițe',0,0,0)
    # Two men who stack the hay.
    p = city_parts()
    for u,v,t,m in ((16.7,-12.4,.6,'f0e9da'),(14.4,-11.9,2.6,'4f7fa8')):
        x, d = loc(u,v)
        q = pe(p,x,d,t)
        om(q,m,maini=((.4,-.2,1.3),(.55,.2,1.05)))
        q.tube((.1,-.3,1.55),(1.5,.5,.5),.03,'Lemn',n=3)
    p.draw('Cosași',0,0,0)
    p = city_parts()
    gard(p,DRUM,0.,DRUM.lung*.5,-.95)
    gard(p,ULITA,0.,ULITA.lung*.48,.6)
    p.draw('Garduri',0,0,0)
    # The flock on the left with its shepherd and two dogs.
    p = city_parts()
    for i in range(27):
        t, g = 2.4*i, sqrt((i+.4)/27)
        u, v = -16.2+4.*g*cos(t)+r.uniform(-.3,.3), -16.9+1.25*g*sin(t)+r.uniform(-.12,.12)
        x, d = loc(u,v)
        oaie(pe(p,x,d,2.9+r.uniform(-.8,.8),r.uniform(1.05,1.3)),'4a3f36' if i%9 == 4 else ('ece4d2','e0d6c0')[i%2],i%4 != 1)
    p.draw('Turmă de oi',0,0,0)
    p = city_parts()
    x, d = loc(-10.9,-17.4)
    q = pe(p,x,d,2.8,1.12)
    om(q,'6f5a42','2f2824','5a4a38',maini=((.45,-.4,1.3),(.2,.32,.9)))
    corp(q,((-.24,.3,.02,.4),(-.05,.36,.3,.8),(.0,.3,.3,1.2),(.02,.16,.1,1.5)),8,lambda j,i: 'e0d6c0')
    q.tube((.5,-.42,0),(.42,-.4,1.95),.035,'Lemn',n=4)
    for a,b,t,m in ((1.6,.9,.3,'3a322c'),(-2.6,-1.2,2.,'e4dccb')):
        c = Loc(q,a,b,0,t,.72)
        oaie(c,m,False)
        c.tube((-.6,0,.7),(-.95,0,1.),.05,m,.03,4)
    p.draw('Cioban',0,0,0)


turme()


# --- Birds of the side arm ------------------------------------------------------------------------------------------------

group('16  •  Păsările gârlei')


def pelican(q, m='f8f3ea'):
    """A white pelican afloat, its bill on its breast."""
    corp(q,((-.9,.03,.03,.44),(-.7,.17,.12,.36),(-.3,.34,.25,.27),(.18,.33,.27,.24),(.52,.18,.2,.27),(.66,.05,.07,.32)),9,lambda j,i: '3a3a3c' if j == 0 else m)
    for s in (-1,1):
        corp(q,((-.78,.03,.03,.42),(-.4,.09,.16,.4),(.12,.08,.16,.38),(.4,.02,.03,.34)),6,lambda j,i: '4a4a4c' if j == 0 else 'fffaf0',.27*s)
    linie = [(.5,0,.36),(.76,0,.6),(.62,0,.9),(.72,0,1.08)]
    for a,b in zip(linie,linie[1:]):
        q.tube(a,b,.09,m,.08,6)
    corp(q,((.58,.03,.03,1.08),(.66,.1,.1,1.1),(.8,.1,.1,1.1),(.9,.05,.06,1.06)),6,lambda j,i: m)
    q.tube((.84,0,1.08),(1.26,0,.64),.055,'e8953a',.02,5)
    q.tube((.84,0,.98),(1.16,0,.64),.075,'f2bd52',.015,5)


def starc(q, m='f6f2e8', plecat=False):
    """An egret or, in grey, a heron on its long legs."""
    for v in (-.04,.04):
        q.tube((0,v,0),(0,.6*v,.44),.016,'3a3d3c',n=3)
    corp(q,((-.3,.02,.02,.44),(-.16,.08,.07,.5),(.04,.09,.1,.58),(.16,.04,.05,.66)),7,lambda j,i: m)
    linie = [(.12,0,.64),(.26,0,.78),(.16,0,.92),(.24,0,1.02)] if not plecat else [(.12,0,.64),(.32,0,.72),(.42,0,.58),(.5,0,.42)]
    for a,b in zip(linie,linie[1:]):
        q.tube(a,b,.035,m,.028,5)
    a = linie[-1]
    q.tube((a[0]-.03,0,a[2]),(a[0]+.08,0,a[2]-.01),.04,m,.03,5)
    q.tube((a[0]+.06,0,a[2]-.01),(a[0]+(.3 if not plecat else .16),0,a[2]-(.04 if not plecat else .24)),.024,'e0a03a',.006,3)


def pasari_garla():
    p = city_parts()
    for u,v,t,k in ((-3.2,-18.2,.25,1.5),(-1.75,-18.75,.1,1.62),(-.35,-18.05,.35,1.45),(1.05,-18.7,-.05,1.58),(.1,-19.9,2.9,1.6),(2.5,-19.5,.2,1.5),(-2.6,-20.4,.4,1.65)):
        x, d = cadru(u,v)
        pelican(Loc(p,x,d,float(apa(d))-.02,t,k*float(mic(d))))
    p.draw('Pelicani',0,0,0)
    p = city_parts()
    for d,o,parte,t,m,plecat in ((-49.4,-.35,1,2.9,'f6f2e8',True),(-51.2,-.3,1,2.4,'f6f2e8',False),(-36.4,-.3,-1,.3,'8f9aa2',False),(-34.,-.3,1,3.,'f6f2e8',True),(-28.6,-.3,-1,.2,'f6f2e8',False),(-59.6,-.35,-1,.5,'8f9aa2',True),(-62.,-.3,1,2.8,'f6f2e8',False)):
        x = tarm(d,o,parte)
        starc(Loc(p,x,d,float(apa(d))-.03,t,1.9*float(mic(d))),m,plecat)
    p.draw('Stârci',0,0,0)
    # A fallen willow in the water with cormorants.
    d = -53.
    x = tarm(d,.5,1)
    q = Loc(p := city_parts(),x,d,float(apa(d)),2.95,float(mic(d)))
    q.tube((-1.6,0,.9),(5.6,.4,.05),.34,'Lemn vechi',.2,8)
    q.tube((5.6,.4,.05),(8.2,.2,.5),.2,'Lemn vechi',.07,6)
    q.tube((3.,.2,.35),(4.6,-1.4,1.5),.13,'Lemn vechi',.05,5)
    q.tube((4.4,.3,.2),(6.2,1.6,1.2),.12,'Lemn vechi',.04,5)
    q.tube((-1.6,0,.9),(-2.4,.5,1.7),.2,'Lemn vechi',.06,5)
    for u,v,z,t in ((8.,.2,.48,.4),(5.7,.4,.24,2.8),(4.5,-1.3,1.45,.2),(2.2,.2,.72,2.9)):
        c = Loc(q,u,v,z,t,1.25)
        corp(c,((-.34,.02,.02,.1),(-.12,.1,.12,.24),(.1,.11,.16,.42),(.16,.06,.07,.6)),6,lambda j,i: '26292c')
        c.tube((.15,0,.56),(.2,0,.86),.05,'26292c',.045,5)
        c.tube((.18,0,.87),(.44,0,.92),.035,'c9a03a',.012,3)
    p.draw('Salcie căzută',0,0,0)


pasari_garla()


# --- Planting -------------------------------------------------------------------------------------------------------------

group('17  •  Zăvoi')
TONURI = ('2f4a2b','456330','5d7f3a','7a9a49','9ab25a','b9c46c',          # 0-5 broad leaves from dark to light
          '58754f','83a06a','a9c08a','c6d3b2',                            # 6-9 willow
          '6d8a44','93a653','c2b56f','8f6f52','c4a988',                   # 10-12 reed, 13-14 its plumes
          '47773f','6a9a50','a6b65a')                                     # 15-17 lily pads
frunze = Batch([foliage('Frunze '+t,t) for t in TONURI])
crengi, arta = city_parts(), np.random.default_rng(1905)
surface('Scoarță','6b594a',.9,texture=('45382c',(5.,5.,3.),.02))
surface('Scoarță de plop','b8b2a2',.88,texture=('7d776a',(3.,3.,8.),.01))
SUS = np.array((0.,0.,1.))
SALCIE, PLOP, ALB, ARIN, ARTAR = (6,7,8), (1,2,3), (2,3,9,8), (0,1,2,2), (2,3,4,5)


def aseaza(corners, tones, batch=None):
    """Add leaves given as an array (n, 4, 3) in camera-local metres."""
    b = batch or frunze
    first, n = len(b.vs), len(corners)
    p = corners.reshape(-1,3)
    b.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    b.fs.extend((k,k+1,k+2,k+3) for k in range(first,first+4*n,4))
    b.ids.extend(np.asarray(tones).tolist())


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)


def jur(a):
    """Outward and sideways unit vectors for an array of angles."""
    return np.stack((np.cos(a),np.sin(a),0*a),-1), np.stack((-np.sin(a),np.cos(a),0*a),-1)


def ramuri(c, r, h, n, ton, fire=2, miez_=.3):
    """Sprigs of pointed leaves that spread from their centres c (m, 3), each r wide and h high."""
    m, ton = len(c), np.array(ton)
    a = arta.uniform(0,tau,(m,1))+2.39996*np.arange(n)[None,:]
    u = (1-2*(np.arange(n)+.5)/n)[None,:]+arta.uniform(-.1,.1,(m,n))
    out, side = jur(a)
    p, R, H, U_ = np.asarray(c)[:,None,:], np.asarray(r)[:,None,None], np.asarray(h)[:,None,None], u[...,None]
    tip = p+out*R*np.sqrt(np.clip(1-.8*U_*U_,0,1))+SUS*H*U_
    base = p+(tip-p)*miez_
    mid, t = base+(tip-base)*.52+SUS*.1*H*(1-miez_), side*R*(1-.8*miez_)*arta.uniform(.2,.33,(m,n,1))
    aseaza(np.stack((base,mid-t,tip,mid+t),-2).reshape(-1,4,3),np.where(u > .12,arta.choice(ton[1:],(m,n)),arta.choice(ton[:2],(m,n))).ravel())
    for _ in range(fire):
        q = p+(tip-p)*arta.uniform(.35,1.05,(m,n,1))
        e = q+(out*.3+side*arta.choice((-.42,.42),(m,n,1))+SUS*arta.uniform(-.3,.24,(m,n,1)))*R
        w, k = unit(np.cross(e-q,SUS))*R*arta.uniform(.1,.17,(m,n,1)), q+(e-q)*.6+SUS*.05*R
        aseaza(np.stack((q,k-w,e,k+w),-2).reshape(-1,4,3),np.where(u > -.1,arta.choice(ton[1:],(m,n)),arta.choice(ton[:2],(m,n))).ravel())


def miez(x, d, z, h, r, jos, ton):
    """The dark heart of a crown. It keeps the light from shining straight through."""
    core = [[xyz(x+r*q*cos(j*tau/6),d+r*q*sin(j*tau/6),z+h*(jos+(1-jos)*c)) for j in range(6)] for c,q in ((.1,.4),(.42,.72),(.78,.42))]
    for low,high in zip(core,core[1:]):
        for j in range(6):
            frunze.face([low[j],low[(j+1)%6],high[(j+1)%6],high[j]],ton)
    frunze.face(core[2],ton)


def puncte_(d, h):
    """Height of a plant in points of the full picture."""
    return 23.8*h*float(scara(d))


def copac(x, d, h, ton=ARIN, larg=1., jos=.22):
    """A broad crown on a forked stem. The nearer the tree, the more and the finer its sprigs."""
    z, mare = teren(x,d), puncte_(d,h)
    buchete, n, fire = int(np.clip(20+.0042*mare*mare,26,165)), 12 if mare > 110 else 9 if mare > 50 else 8, 3 if mare > 110 else 2
    scoarta = 'Scoarță de plop' if ton is ALB else 'Scoarță'
    span = TreeSpan(x,d,z,frunze,crengi)
    apl, faza = arta.uniform(-.06,.06)*h, arta.uniform(0,tau)
    crengi.tube((x,d,z-.1),(x+apl,d,z+(jos+.14)*h),.03*h,scoarta,.016*h,7 if mare > 60 else 5)
    j = np.arange(buchete)
    t, a = (j+.5)/buchete, 2.39996*j+faza
    lob = 1+.2*np.sin(3*a+faza+5*t)+.12*np.sin(5*a-7*t)            # the crown swells and falls back between its limbs
    w = larg*h*.3*np.sin(pi*(.2+.74*t))*np.where(j%4,1.,.5)*lob*arta.uniform(.88,1.14,buchete)
    c = np.stack((x+apl*(1+t)+w*np.cos(a),d+w*np.sin(a),z+h*(jos+(.89-jos)*t+.05*(lob-1))),1)
    k = h*arta.uniform(.16,.21,buchete)*(18/buchete)**.4
    for i in range(0,buchete,4 if mare > 60 else 5):
        if i < 60:
            crengi.tube((x+apl,d,z+(jos+.06)*h),tuple(c[i]),.011*h,scoarta,.004*h,4)
    miez(x+apl,d,z,h,(.27 if mare > 60 else .2)*h*larg,jos,ton[0])
    ramuri(c,k*larg,k,n,ton,fire,.34)
    span.finish()


def salcie(x, d, h, inclin=0.):
    """A weeping willow: a tuft of foliage at the end of every limb, each with its own curtain of strands."""
    z, mare = teren(x,d), puncte_(d,h)
    span = TreeSpan(x,d,z,frunze,crengi)
    dark, mid, light = SALCIE
    fire, pas = int(np.clip(60+.036*mare*mare,130,820)), float(np.clip(.13-.0004*mare,.056,.12))
    m = 19 if mare > 60 else 11
    X = x+inclin*h
    a = 2.39996*np.arange(m)+arta.uniform(-.25,.25,m)
    w = .41*h*np.sqrt((np.arange(m)+.25)/m)*arta.uniform(.72,1.08,m)
    c = np.stack((X+w*np.cos(a),d+w*np.sin(a),z+h*(.97-1.12*(w/h)**1.25)*arta.uniform(.86,1.03,m)),1)
    crengi.tube((x,d,z-.15),(X,d,z+.46*h),.055*h,'Scoarță',.032*h,n=7)
    for i in range(m):
        crengi.tube((x+.85*(X-x),d,z+.4*h),(c[i,0],c[i,1],c[i,2]-.05*h),.017*h,'Scoarță',.005*h,n=4)
    miez(X,d,z,.84*h,.2*h,.5,dark)
    k = .125*h*arta.uniform(.85,1.2,m)
    n = 6 if mare > 90 else 3
    b, g = 2.39996*np.arange(m*n)+arta.uniform(0,tau), np.repeat(k,n)*np.sqrt((np.arange(m*n)%n+.4)/n)
    e = np.repeat(c,n,0)+np.stack((g*np.cos(b),g*np.sin(b),.62*np.repeat(k,n)*(1-(g/np.repeat(k,n))**2)-.02*h),1)
    r = np.repeat(k,n)*(.62 if n == 6 else .8)
    ramuri(e,r,.6*r,9,(dark,mid,mid,light,light),1)
    i = np.arange(fire)%m
    b, g = arta.uniform(0,tau,fire), k[i]*np.sqrt(arta.random(fire))*1.2
    at = c[i]+np.stack((g*np.cos(b),g*np.sin(b),.5*k[i]*(1-(g/k[i])**2)),1)
    out = unit(at*np.array((1.,1.,0.))-np.array((X,d,0.)))
    side = np.stack((-out[:,1],out[:,0],0*g),1)
    capat = np.where(w > .2*h,arta.uniform(.03,.44,m),arta.uniform(.42,.62,m))
    low = z+h*np.clip(capat[i]+arta.uniform(-.07,.1,fire),.03,.8)
    for _ in range(18):
        alive = at[:,2] > low
        if not alive.any():
            break
        at, out, side, low = at[alive], out[alive], side[alive], low[alive]
        n = len(at)
        e = at-SUS*arta.uniform(.8,1.1,(n,1))*pas*h+out*arta.uniform(-.002,.011,(n,1))*h+side*arta.uniform(-.009,.009,(n,1))*h
        l = arta.uniform(.1,.16,(n,1))*pas*h
        q = (at+e)/2+side*arta.uniform(-.7,.7,(n,1))*l
        aseaza(np.stack((at,q-side*l,e-SUS*.4*pas*h,q+side*l),1),arta.choice((dark,mid,mid,mid,light,light),n))
        at = e
    span.finish()


def plop(x, d, h, ton=PLOP):
    """A Lombardy poplar."""
    z = teren(x,d)
    span = TreeSpan(x,d,z,frunze,crengi)
    crengi.tube((x,d,z-.1),(x,d,z+.4*h),.02*h,'Scoarță',.012*h,n=5)
    n = 620 if d < -40 else 340
    t, a = (np.arange(n)+.5)/n, 2.39996*np.arange(n)
    r = .1*h*np.sin(pi*np.clip(t,.02,1.)**.72)**.7*arta.uniform(.8,1.2,n)
    p = np.stack((x+r*np.cos(a),d+r*np.sin(a),z+h*(.09+.89*t)),1)
    out, side = jur(a)
    l = h*arta.uniform(.03,.054,(n,1))*(260/n)**.4
    up_ = SUS+out*.25
    aseaza(np.stack((p-l*up_*.6,p-side*l*.5,p+l*up_,p+side*l*.5),1),arta.choice((ton[0],ton[1],ton[1],ton[2]),n))
    core = [[xyz(x+q*h*cos(j*tau/5),d+q*h*sin(j*tau/5),z+h*c) for j in range(5)] for c,q in ((.12,.04),(.45,.088),(.92,.02))]
    for lo,hi in zip(core,core[1:]):
        for j in range(5):
            frunze.face([lo[j],lo[(j+1)%5],hi[(j+1)%5],hi[j]],0)
    span.finish()


def tufa(x, d, r, ton=SALCIE):
    """A round bush of willow or thorn."""
    z = teren(x,d)
    span = TreeSpan(x,d,z,frunze,crengi)
    j = np.arange(9)
    w = .66*r*np.sqrt((j+.3)/9)
    c = np.stack((x+w*np.cos(2.4*j),d+w*np.sin(2.4*j),z+r*(1.02-.08*j)),1)
    ramuri(c,.5*r*np.ones(9),.42*r*np.ones(9),9,tuple(ton)+(ton[-1],),1)
    miez(x,d,z-.1*r,1.2*r,.6*r,0.,ton[0])
    span.finish()


def gata(name):
    global crengi
    crengi.draw('Crown clusters • '+name+' • ramuri',0,0,0)
    crengi = city_parts()
    if (ob := frunze.flush('Crown clusters • '+name)):
        ob['breeze'] = .3


def liber(x, d, marja=.3):
    """Points of the meadow that are free of water, tracks and yards."""
    ok = malul(x,d) > marja
    for linie in (DRUM,ULITA):
        ok &= np.abs(linie.af(x,d)) > 1.9*mic(d)
    for a,b,r in OCUPAT:
        ok &= np.hypot(x-a,d-b) > r
    return ok


def cadre(u, v):
    """cadru for arrays."""
    d = np.interp(v,VS,DS)
    return lens.x+u/scara(d), d


def planteaza(*lista):
    """Trees as (u, v, height, kind): s weeping willow, w white willow, a white poplar, p Lombardy poplar, e alder."""
    for u,v,h,fel in lista:
        x, d = loc(u,v)
        OCUPAT.append((x,d,.1*h))
        if fel == 's':
            salcie(x,d,h,.05 if u < 0 else -.05)
        elif fel == 'p':
            plop(x,d,h)
        else:
            copac(x,d,h,{'w':RACHITA,'a':ALB,'e':ARIN,'f':ARTAR}[fel],{'w':1.16,'a':.92,'e':1.,'f':1.12}[fel])


RACHITA = 6,7,7,8,8,9
soarta = Random(41)
# The gallery wood on the great river: thick on the left, thin where it would hide the ships.
for i in range(46):
    u = -24.6+15.6*(i+soarta.uniform(0.,.8))/46
    planteaza((u,-7.05+soarta.uniform(-.55,.3)+.012*(u+16.),soarta.uniform(1.6,2.5)*(1. if u < -13. else .74)*(1.12 if i%5 == 2 else 1.),soarta.choice('wwwaaepw')))
planteaza((-7.9,-6.75,1.1,'w'),(-7.2,-6.9,1.4,'w'),(-6.6,-6.7,1.,'a'),(8.8,-3.55,1.05,'w'),(9.5,-3.75,1.4,'w'),(10.4,-3.6,1.2,'a'),(11.1,-3.95,1.5,'w'),(12.1,-3.8,1.3,'e'),(12.8,-4.2,1.5,'w'),(4.9,-4.25,.8,'w'),(4.35,-4.6,1.05,'w'),
          *((u,v,h,f) for u,v,h,f in ((14.3,-2.62,1.05,'w'),(15.1,-2.55,1.3,'a'),(15.9,-2.6,1.15,'w'),(17.4,-2.5,1.25,'w'),(18.2,-2.52,1.45,'a'),(19.1,-2.45,1.2,'w'),(20.8,-2.4,1.35,'w'),(21.7,-2.36,1.5,'a'),(22.6,-2.3,1.3,'w'),(24.1,-2.25,1.4,'w'))),
          *((13.6+1.06*i,-4.7-.155*i,1.9+.24*sin(2.6*i),'p') for i in range(10)))
# A ragged edge of riparian woodland, with a clear channel between
# the two groups. Keep the hulls and the foundations above the canopy.
planteaza((-5.88,-6.77,1.29,'a'),(-5.42,-6.46,1.03,'w'),(-4.83,-6.71,1.41,'w'),
          (-4.28,-6.33,1.32,'s'),(-3.6,-6.56,1.25,'a'),(-2.87,-6.77,1.67,'a'),
          (-1.98,-6.22,.99,'w'),(-1.21,-5.88,.77,'w'),(-.77,-6.04,1.05,'s'),
          (-.09,-5.64,.96,'w'),(.57,-5.69,1.18,'a'),(1.17,-5.72,.95,'s'),
          (5.58,-4.76,1.21,'a'),(6.37,-4.41,.94,'w'),(6.95,-4.86,1.41,'e'),
          (7.55,-4.46,1.17,'w'),(8.33,-4.03,1.3,'p'))
for j in range(76):
    u=soarta.choice([soarta.uniform(-7.4,1.38),soarta.uniform(4.64,7.85)])
    v=float(np.interp(u,*zip(*APROAPE)))-soarta.uniform(.42,1.13)
    x,d=loc(u,v)
    if malul(x,d)>.4:
        tufa(x,d,soarta.uniform(.13,.32),soarta.choice([SALCIE,ARIN,RACHITA]))
gata('malul Dunării')
planteaza((-10.9,-11.6,3.2,'s'),(-4.5,-9.5,1.7,'w'),(-5.3,-8.9,2.,'a'),(-6.1,-9.3,1.6,'w'),(-3.6,-8.5,1.3,'w'),(-7.1,-9.,1.8,'e'),(2.1,-7.9,1.3,'w'),(2.9,-7.4,1.7,'a'),(3.7,-7.9,1.9,'w'),(4.6,-7.2,1.6,'w'),(5.5,-7.7,1.9,'e'),(1.5,-8.7,1.1,'w'),(6.3,-7.1,1.3,'a'),
          (-20.2,-10.8,3.,'e'),(-21.6,-11.2,3.3,'w'),(-23.3,-11.,3.2,'a'),(-18.6,-10.9,2.3,'w'),(-15.6,-10.3,2.2,'w'),(-14.4,-10.,2.5,'a'),(-13.4,-10.4,1.9,'w'),
          (11.7,-9.1,2.4,'w'),(12.6,-9.5,2.8,'a'),(13.5,-9.2,2.2,'e'),(12.9,-10.1,2.2,'w'),(23.4,-9.4,3.2,'a'),(22.3,-9.1,2.6,'w'),(24.6,-9.9,3.4,'e'))
for u,v,r in ((-3.1,-8.1,.3),(-5.7,-9.7,.34),(1.1,-8.2,.26),(7.,-8.2,.34),(9.8,-6.7,.3),(12.4,-5.6,.3),(-17.2,-9.9,.4),(-12.6,-9.7,.36),(-20.6,-13.9,.5),(-10.9,-14.4,.3),(10.7,-14.8,.4),(14.6,-9.8,.36),(5.1,-8.3,.3),(8.7,-5.4,.24),(11.2,-5.,.2),(14.2,-3.9,.22),(16.4,-4.1,.24),(19.6,-4.4,.24),(10.4,-4.6,.18),(-8.4,-7.7,.3),(-10.6,-8.,.34)):
    x, d = loc(u,v)
    if malul(x,d) > .3:
        tufa(x,d,r,(SALCIE,ARIN,ARTAR)[int(97*r)%3])
gata('gârla')
planteaza((12.9,-17.6,5.,'s'),(20.8,-20.2,5.4,'f'),(-21.6,-20.6,5.2,'s'),(24.2,-15.2,4.5,'p'),(23.3,-14.6,4.1,'p'),(28.2,-17.8,4.8,'e'),(29.4,-12.4,3.6,'w'),(31.6,-21.,5.,'w'),(-24.2,-15.2,4.3,'p'),(-23.2,-14.5,3.9,'p'))
for u,v,r in ((-12.4,-20.9,.6),(15.9,-19.6,.55),(9.9,-20.6,.46),(-17.4,-21.6,.6),(17.4,-17.1,.44),(-9.7,-19.7,.4),(18.6,-22.4,.6),(11.2,-23.,.5)):
    x, d = loc(u,v)
    tufa(x,d,r,(SALCIE,ARTAR,ARIN)[int(97*r)%3])
gata('prim plan')


def stufaris():
    """Reeds along both shores of the side arm and round the pond, in stands with gaps for boats and cattle."""
    n = 210000
    u, v = arta.uniform(-24.,24.,n), -26.5+20.5*arta.random(n)**1.15
    x, d = cadre(u,v)
    m = malul(x,d)
    des = zgomot(x,d,2.6,2)+.5*zgomot(x,d,1.1,0)
    ok = (m > -.8-.5*np.clip(des,0.,.6)) & (m < .12+.4*(des > .25)) & (des > -.12) & (vest.af(x,d)/lat(d) > 2.4)
    for a,b,r in ((-3.4,-47.2,2.6),(1.2,-47.6,2.6),(3.4,-43.6,2.5),(2.4,-39.6,1.5),(-4.4,-55.4,1.4)):
        ok &= np.hypot(x-a,d-b) > r
    ok &= arta.random(n) < np.interp(d,(-70.,-25.),(.95,.7))
    x, d, des = x[ok], d[ok], des[ok]
    n, z, k = len(x), np.maximum(teren(x,d),apa(d))-.03, mic(d)
    h = k*2.5*arta.uniform(.62,1.15,n)*np.clip(.86+.3*des,.7,1.2)
    a, l = arta.uniform(0,tau,n), k*.052*arta.uniform(.75,1.3,n)
    p, h = np.stack((x,d,z),1), h[:,None]
    w = np.stack((np.cos(.45*np.sin(a)),np.sin(.45*np.sin(a)),0*a),1)*l[:,None]
    bent = np.stack((arta.uniform(-.1,.2,n),arta.uniform(-.1,.1,n),0*a),1)*h
    aseaza(np.stack((p-w*.7,p+w*.7,p+bent*.45+SUS*h*.62+w,p+bent+SUS*h),1),arta.choice((10,10,11,11,3,12),n))
    # A second, shorter leaf bends away from every stalk.
    q = p+SUS*h*.42+bent*.2
    e = q+np.stack((np.cos(a),.5*np.sin(a),0*a),1)*h*.3+SUS*h*.2
    aseaza(np.stack((q,(q+e)/2+SUS*l[:,None]*1.1,e,(q+e)/2-SUS*l[:,None]*.7),1),arta.choice((10,11,11,4),n))
    f = arta.random(n) < .2
    p, h, w, bent = p[f], h[f], w[f], bent[f]
    s = p+bent+SUS*h*.96
    g, m_ = w*1.9, np.stack((0*h[:,0]+.06,0*h[:,0],0*h[:,0]),1)*h
    aseaza(np.stack((s,s+SUS*h*.1+g+m_*.5,s+SUS*h*.26+m_,s+SUS*h*.12-g*.6+m_*.4),1),arta.choice((13,14,14),len(p)))


def iarba():
    """Tufts of grass on the meadow, dense in front and thin towards the river."""
    n = 29000
    u, v = arta.uniform(-25.5,31.,n), -27.+20.*arta.random(n)**1.7
    x, d = cadre(u,v)
    ok = liber(x,d,.25)
    ok &= zgomot(x,d,3.1,1)+.7*zgomot(x,d,.9,2) > arta.uniform(-.95,.5,n)
    x, d = x[ok], d[ok]
    n, z, k = len(x), teren(x,d)-.02, mic(d)
    for i in range(3):
        a = arta.uniform(0,tau,n)
        r, h = k*arta.uniform(0.,.5,n), k*arta.uniform(.34,.95,n)
        p = np.stack((x+r*np.cos(a),d+r*np.sin(a),z),1)
        w = np.stack((k*.075*arta.uniform(.7,1.3,n),k*.04*np.sin(a),0*a),1)
        tip = p+np.stack((h*arta.uniform(-.3,.4,n),h*arta.uniform(-.2,.2,n),h),1)
        aseaza(np.stack((p-w,p+w,p+(tip-p)*.6+w*.55,tip),1),arta.choice((2,3,3,4,4,5,10,12),n))


def nuferi():
    """Water lilies, white and yellow, in the slack water along the reeds."""
    for u,v,a,b,m in ((-5.4,-17.4,1.5,.75,26),(-6.,-20.4,1.9,1.2,44),(3.9,-17.7,1.2,.8,24),(4.6,-20.8,1.6,1.1,40),(-2.6,-22.6,2.4,1.,34),(1.9,-22.4,1.6,.8,22),(-3.9,-13.2,.6,.5,9),(1.9,-10.8,.7,.6,10),(-1.3,-10.4,.5,.6,8)):
        pus = []
        for _ in range(14*m):
            if len(pus) >= m:
                break
            t, g = arta.uniform(0,tau), sqrt(arta.random())
            x, d = cadru(u+a*g*cos(t),v+b*g*sin(t))
            r = float(mic(d))*arta.uniform(.42,.82)
            if malul(x,d) > -.6 or any(hypot(x-p,d-q) < .92*(r+s) for p,q,s in pus):
                continue
            pus.append((x,d,r))
            t, z = arta.uniform(0,tau), float(apa(d))+.028
            frunze.face([xyz(x+r*cos(t+.3+5.7*i/9),d+r*sin(t+.3+5.7*i/9),z+.012*(i%2)) for i in range(10)]+[xyz(x,d,z)],int(arta.choice((15,16,16,17))))
            if arta.random() < .3:
                galben = arta.random() < .42
                c = np.array((x+.5*r*cos(t),d+.5*r*sin(t),z+.03))
                for k,(m_,l,s_) in enumerate(((7,.36,.3),(6,.26,.62))):
                    o, e = jur(t+k+tau*np.arange(m_)/m_)
                    l = l*(.6 if galben else 1.)*r*1.15
                    p = c+0*o
                    f = p+o*l+SUS*l*s_*1.5
                    w = (p+f)/2-SUS*l*.12
                    aseaza(np.stack((p,w+e*l*.32,f,w-e*l*.32),1),np.full(m_,1 if galben else 2),flori)
                aseaza(np.stack((c+np.array(((-.1,0,.12),(0,-.1,.12),(.1,0,.12),(0,.1,.12)))*r*1.3,)),[1],flori)


def flori_camp():
    """Drifts of poppies, camomile, chicory and mullein in the meadow."""
    for u,v,a,b,n,ton in ((-13.6,-19.2,3.2,1.2,420,0),(-9.4,-21.3,2.4,1.1,360,2),(8.6,-18.6,2.4,1.2,380,3),(13.6,-20.8,3.4,1.2,460,0),(18.8,-15.6,3.6,.9,360,2),(-19.6,-14.6,2.8,.7,260,1),(7.4,-16.4,1.8,.7,220,1),(10.8,-13.2,2.2,.6,220,0),
                          (-8.6,-8.7,2.6,.5,200,1),(8.4,-7.8,2.2,.5,180,2),(19.4,-9.2,3.,.6,220,0),(-16.4,-8.4,3.,.4,180,3),(21.4,-22.,2.6,1.4,300,4),(-22.6,-18.,1.6,1.4,220,4),(5.9,-12.1,1.6,.4,120,2)):
        n = int(1.9*n)
        t, g = arta.uniform(0,tau,n), 1.35*arta.random(n)**.8
        x, d = cadre(u+a*g*np.cos(t),v+b*g*np.sin(t))
        ok = liber(x,d,.3) & (zgomot(x,d,1.7,0)+.6*zgomot(x,d,.6,1) > .75*g-.55+arta.uniform(-.25,.25,n))
        x, d = x[ok], d[ok]
        n, k = len(x), mic(d)
        c = np.stack((x,d,teren(x,d)+k*arta.uniform(.45,1.05,n)),1)
        o, e = jur(arta.uniform(0,tau,n))
        r = (k*arta.uniform(.1,.17,n)*(1.25 if ton in (0,2) else 1.))[:,None]
        s = SUS*r*.5
        alt = np.where(arta.random(n) < .84,ton,arta.integers(0,6,n))
        aseaza(np.stack((c-o*r,c-e*r+s,c+o*r+s*1.6,c+e*r+s),1),alt,flori)
        w = np.array((.012,0.,0.))*(k/.3)[:,None]
        j = c.copy()
        j[:,2] = teren(x,d)-.01
        aseaza(np.stack((j-w,j+w,c+w*.8,c-w*.8),1),arta.choice((2,3,10),n))


def lan():
    """Sunflowers in rows. Their heads look towards the viewer and a little to the left."""
    a, b, t = *loc(17.9,-7.5), .16
    rows, n = np.arange(-2.4,2.4,.27), 74
    P = np.array([(a+e*cos(t)-o*sin(t),b+e*sin(t)+o*cos(t)) for o in rows for e in np.linspace(-7.6,7.6,n)])
    P += arta.uniform(-.045,.045,P.shape)
    x, d = P[:,0], P[:,1]
    ok = liber(x,d,.6) & (np.abs(DRUM.af(x,d)) > .5)
    x, d = x[ok], d[ok]
    n, k = len(x), 1.25*mic(d)
    z, h = teren(x,d)-.01, (k*arta.uniform(1.55,2.,n))[:,None]
    p, a = np.stack((x,d,z),1), arta.uniform(0,tau,n)
    for f in range(3):
        out, side = jur(a+f*tau/3)
        c = p+SUS*h*(.3+.2*f)
        l = k[:,None]*.62
        aseaza(np.stack((c-out*.04*l,c+out*.55*l+side*.34*l+SUS*.12*l,c+out*l-SUS*.1*l,c+out*.55*l-side*.34*l+SUS*.12*l),1),arta.choice((1,2,2,3),n))
    c, r = p+SUS*h, (k*arta.uniform(.27,.36,n))[:,None]
    e, g = np.array((.96,-.22,0.)), np.array((-.1,-.5,.86))
    aseaza(np.stack((c-e*r,c-g*r,c+e*r,c+g*r),1),np.ones(n,int),flori)
    c = c+np.array((0.,-.02,.012))
    q = .4*r
    aseaza(np.stack((c-e*q,c-g*q,c+e*q,c+g*q),1),np.full(n,6),flori)


flori = Batch([foliage('Floare '+t,t) for t in ('d8432e','f2c63f','fbf6ea','8f74c0','dfe0a0','e79ab2','5a3a22')])
stufaris()
frunze.flush('Crown clusters • Stufăriș')['breeze'] = .3
nuferi()
frunze.flush('Crown clusters • Nuferi')['breeze'] = .08
iarba()
flori_camp()
lan()
frunze.flush('Crown clusters • Iarbă')['breeze'] = .2
flori.flush('Quayside planting • Flori')['breeze'] = .2


# --- Lights ---------------------------------------------------------------------------------------------------------------

group('18  •  Lumini')


def lumineaza(name, loc_, putere, raza, ton='ffc684', spre=None):
    lamp(name,xyz(*loc_),putere,raza,ton,None if spre is None else xyz(*spre)).visible_glossy = False


for name,at,putere,raza,ton,spre in lumini:
    lumineaza(name,at,putere,raza,ton,spre)
# Floodlights at the feet of the towers, two on each leg, and one on the crown.
for e,y,k,k1 in ((E1,Y1,1.,1.),(E2,Y2,.42,1.6)):
    for s in (-1,1):
        q = Real(e,y,CURS)
        for u in (-46.,46.):
            lumineaza('Turn',q.punct(u,s*32.,9.),150.*k,.35,'ffe3b8',q.punct(0,s*17.,92.))
        lumineaza('Turn',q.punct(-30.*k1,s*30.,60.),46.*k,.3,'ffe3b8',q.punct(0,s*14.,176.))
q = Real(E1,Y1,CURS)
for i,s in enumerate(pasi(VEST+22.,CAP-24.,37.)):
    if i%2==0 and min(abs(s),abs(s-MARE)) >= 9.:
        lumineaza('Pod',q.punct(s,-10.6,cale_z(s)+11.),15.*(1.-.55*neted(s/MARE)),.09,
                  'ffbf78',q.punct(s,0.,cale_z(s)))
for name,h,putere in (('convoi',11.,7.),('croaziera',15.,9.),('bac',10.,8.)):
    e, y = NAVE[name][:2]
    lumineaza('Vase',real(e,y-9.,h),putere,.08,'ffcf90')

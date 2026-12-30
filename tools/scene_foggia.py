"""Foggia • The wheat harvest on the Tavoliere in June, from above the fields south-west of the town, looking north-east (bearing 45 degrees).

West is on the left, so the evening sun stands there and lights the fronts. The order from left to right is the true one:
San Giovanni Rotondo (29 degrees), the cathedral tower (48), Monte Sant'Angelo on the rim of the Gargano (52) and the colonnade
of the park (69). The horizon is squeezed, so that all of them stand in the picture. The station (62) belongs left of the
colonnade; the cathedral hides that place, so it stands behind the park on the right. The cathedral shows its west front and its
south side. The farm, the fields and the festival lights are our own invention, as is the way they lie together.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 13.5, 190., 2.9
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import archivolt, frieze, lathe, polygon, rings
from hillside import TreeSpan, color, foliage, key, moments

lens, plots, caso = bd.Lens(), Plots(), Random(1731)      # the year of the earthquake that brought the baroque storeys
CITTA, PIANA, MONTE = .4555, .4285, .4275                  # where the town, the fields and the foot of the mountain end in the frame
giu, su = (.8,-.6), (.6,.8)                               # along the furrows towards the viewer, and across them


def lerp(a, b, t):
    return a+(b-a)*t


def dolce(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


class Linea:
    """A smooth line through (x, d) points, measured along its length. Offsets count to the right of it."""
    def __init__(self, points, step=.25):
        p = np.array([points[0],*points,points[-1]],float)
        fine = [p[1]]
        for i in range(1,len(p)-2):
            a, b, c, e = p[i-1:i+3]
            for t in np.linspace(0,1,17)[1:]:
                fine.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3))
        fine = np.array(fine)
        run = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(fine,axis=0).T))))
        self.length = float(run[-1])
        self.s = np.linspace(0.,self.length,int(self.length/step)+2)
        self.x, self.d = (np.interp(self.s,run,fine[:,a]) for a in (0,1))
        tx, td = np.gradient(self.x), np.gradient(self.d)
        n = np.hypot(tx,td)
        self.tx, self.td = tx/n, td/n

    def at(self, s, o=0.):
        x, d, a, b = (float(np.interp(s,self.s,q)) for q in (self.x,self.d,self.tx,self.td))
        return x+o*b, d-o*a, atan2(b,a)

    def presso(self, x, d):
        """Length along the line and signed distance to its right, for numbers or arrays."""
        x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
        fx, fd = x.ravel(), d.ravel()
        i = np.concatenate([np.argmin((fx[j:j+4000,None]-self.x)**2+(fd[j:j+4000,None]-self.d)**2,axis=1) for j in range(0,len(fx),4000)])
        dx, dd = fx-self.x[i], fd-self.d[i]
        along, side = dx*self.tx[i]+dd*self.td[i], dx*self.td[i]-dd*self.tx[i]
        side = np.where(np.abs(along) <= .3,side,np.copysign(np.hypot(dx,dd),side))
        return (self.s[i]+along).reshape(x.shape), side.reshape(x.shape)

    def tratto(self, s0, s1, o=0., n=40):
        """The points of a piece of it, o metres to the right."""
        return [self.at(lerp(s0,s1,i/n),o)[:2] for i in range(n+1)]

    def a_profondo(self, d):
        """The length at which the line first reaches depth d."""
        i = int(np.argmax(self.d >= d)) if self.d[-1] > self.d[0] else int(np.argmax(self.d <= d))
        return float(self.s[i])


STRADA = Linea([(-3.4,-80.),(-3.8,-66.),(-4.9,-56.),(-6.3,-47.5),(-6.9,-40.),(-6.7,-34.6),(-6.1,-29.6),(-5.7,-25.9)])                     # the white lane to the farm
PASSI = [(38.,-41.),(26.,-34.5),(16.,-28.6),(9.8,-22.8),(6.4,-17.6),(3.4,-13.4),(1.4,-11.2)]
TRATTURO = Linea(PASSI)                                         # the drove road


def terra(x, d):
    """Height of the ground, for numbers or arrays: flat as far as the farm, then long swells towards the viewer."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    share = dolce((-31.-d)/11.)
    z = share*(.4*np.sin(.15*x-.2*d+.4)+.2*np.sin(.31*x+.13*d+2.1)-.2)
    return z


def quota(x, d):
    return float(terra(x,d))


def solco(s, o):
    """A place in the harvested strip: s metres along the furrows from its upper left corner, o metres across."""
    return -5.7+s*giu[0]+o*su[0], -41.+s*giu[1]+o*su[1]


# --- Materials ---------------------------------------------------------------------------------------------------------------

for name,tone,shade in (
        ('Calce','fbf7ec','e4dac6'), ('Calce vecchia','efe6d2','cfc0a2'), ('Pietra','ecdcba','cdb58a'), ('Pietra antica','d9c49a','ab9160'), ('Pietra chiara','f4e9cf','dccaa4'), ('Stucco','f8edd3','e2d0aa'), ('Muretto','d8ceb8','a3967c'),
        ('Muretto chiaro','e8dfca','bbae92'), ('Muretto scuro','b7aa8f','857860'), ('Piombo','a9b3a4','7f8a80'), ('Corteccia','7d6a55','4c3e30'), ('Corteccia olivo','8a7d6a','574b3c'), ('Legno','9a6e48','6a4830'), ('Legno chiaro','c7a477','9a7850'),
        ('Paglia','ecd08c','bd9550'), ('Paglia chiara','f6e2ab','cfac68'), ('Paglia scura','c9a55e','93723a'), ('Chicchi','e0ab4c','b17f2e'), ('Terra vaso','c4794f','95553a'), ('Cotto','c88a66','9c6245'), ('Cemento','c9c3b6','a39c8e')):
    surface(name,tone,.84,texture=(shade,(2.3,2.6,3.),.014))
for name,tone in (
        ('Bianco','fdfaf1'), ('Nero','232326'), ('Rosso','d0342a'), ('Rosso scuro','8e2620'), ('Arancio','ec7a2a'), ('Giallo','f4c13a'), ('Blu','2c62ad'), ('Blu scuro','223a64'), ('Azzurro','78aecb'), ('Verde','3f7f55'), ('Verde persiana','4f7a60'),
        ('Verde scuro','2f5a44'), ('Marrone','74492f'), ('Grigio','8e9294'), ('Grigio chiaro','c9cbc8'), ('Gomma','2a2a2d'), ('Pelle','dba27c'), ('Pelle bruna','b97b55'), ('Capelli','3a2a22'), ('Vello','f1e9d6'), ('Vello grigio','d6cab2'), ('Muso','6e5a48'),
        ('Lilla','a58fc4'), ('Rosa','df8c9c'), ('Tela','efe6d2'), ('Crema','f3e6c6'), ('Cappello','e3c886'), ('Persiana grigia','8b9896'), ('Persiana azzurra','7fa3b0'), ('Persiana marrone','7c573c')):
    surface(name,tone,.6)
surface('Ferro','34363a',.45,.5)
surface('Lamiera','b9c0c2',.4,.5)
surface('Bronzo','7a6238',.42,.5)
surface('Oro','e0ae3e',.3,.7)
surface('Acqua ferma','4e8a96',.12,.25,('2f626e',(1.6,1.6,1.),.008))


def luce(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength at dawn, by day, in the evening, at dusk and at night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


for i,(base,shade,tint,gain) in enumerate((('4b6273','2b3d4c','986549',.03), ('5d7078','303c47','ffb765',.6), ('4a5863','2a333d','ffc271',1.4), ('5b4b42','2c2428','ffa850',2.))):
    surface('Vetro %d'%i,base,.26,.14,(shade,(6.,6.,3.),.001))
    luce('Vetro %d'%i,tint,gain,(.5,.02,.42,.95,1.1))
surface('Lampione','ffdba0',.35)
luce('Lampione','ffc877',7.,(.6,0.,.35,1.,1.05))
surface('Faro','fff3d2',.25)
luce('Faro','ffe6b0',9.,(.8,.15,.9,1.,1.))
LUCI = []
for name,tone in (('bianca','fff0c8'), ('rossa','ff3a2c'), ('verde','25c46a'), ('azzurra','3a86ff'), ('gialla','ffc12e')):
    LUCI.append('Lampadina '+name)
    surface(LUCI[-1],tone,.35)
    luce(LUCI[-1],tone,2.6 if name == 'bianca' else 1.7,(.8,.1,.7,1.,1.))


def vetro(r=caso):
    return 'Vetro %d'%r.choice((0,1,1,2,2,3))


def asse(g, vx, vd):
    """How far a point lies along a direction on the ground, in camera metres."""
    return g.node('VectorMath',g.node('NewGeometry').outputs['Position'],(C*vx+S*vd,-S*vx+C*vd,0.),operation='DOT_PRODUCT').outputs['Value']


def striscia(g, value, centre, half, soft):
    """1 on a stripe of this half width, 0 outside."""
    return g.node('MapRange',g.math('ABSOLUTE',g.math('SUBTRACT',value,centre)),half,half+soft,1.,0.).outputs[0]


def rilievo(g, height, distance_, strength=.6):
    n = g.node('Bump',strength,distance_)
    g.set(n.inputs['Height'],height)
    g.set(g.bs.inputs['Normal'],n.outputs[0])


def grano(name, scuro, medio, chiaro, corsie=5.7):
    """Ripe wheat: grain, the wind in it, the paler heads of the crests and the wheel tracks of the spring."""
    g = bd._Graph(surface(name,medio,.95))
    vento = g.node('Attribute',attribute_name='Onda').outputs['Fac']
    alto = g.node('Attribute',attribute_name='Stelo').outputs['Fac']
    fine, wide = g.noise(15.,4.,(1.,1.,.22)), g.noise(.42,2.)
    t = g.math('ADD',g.math('MULTIPLY_ADD',fine,1.35,-.3),g.math('MULTIPLY_ADD',wide,.7,-.3))
    t = g.math('MULTIPLY_ADD',vento,.27,t,clamp=True)
    out = g.blend(g.node('MapRange',t,0.,.55,0.,1.).outputs[0],color(scuro),color(medio))
    out = g.blend(g.node('MapRange',t,.5,1.,0.,1.).outputs[0],out,color(chiaro))
    q = g.math('MULTIPLY_ADD',g.noise(.35,1.),.5,asse(g,*su))
    q = g.math('MULTIPLY',g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',q,corsie)),.5)),corsie)
    out = g.blend(g.math('MULTIPLY',striscia(g,q,.33,.055,.05),.62),out,color('8f6428'))
    foot = g.node('MapRange',alto,0.,1.,.5,1.).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(1.,out,g.node('CombineXYZ',foot,foot,foot).outputs[0],'MULTIPLY'))
    rilievo(g,fine,.09)
    return name


grano('Grano','9c6a24','dba84a','fbe3a0')
grano('Grano duro','a87a30','e6bd66','fdeab4')

g = bd._Graph(surface('Stoppie','ddb768',.95))
fine, wide = g.noise(11.,4.), g.noise(.5,3.)
o = asse(g,*su)
file_ = g.math('MULTIPLY_ADD',g.math('SINE',g.math('MULTIPLY',o,tau/.2)),.5,.5)
passata = g.math('GREATER_THAN',g.math('FRACT',g.math('DIVIDE',o,5.4)),.5)          # the bands lean one way and the other
out = g.blend(g.math('MULTIPLY_ADD',fine,1.5,-.32,clamp=True),color('b2843c'),color('eed08a'))
out = g.blend(g.math('MULTIPLY',file_,.4),out,color('a87a36'))
out = g.blend(g.math('MULTIPLY',passata,.2),out,color('fbe6a8'))
out = g.blend(g.node('MapRange',wide,.56,.72,0.,.4).outputs[0],out,color('c39a56'))
g.set(g.bs.inputs['Base Color'],out)
rilievo(g,g.math('ADD',fine,g.math('MULTIPLY',file_,.6)),.03)


def suolo(name, scuro, chiaro, secco, share=.5, grain=8., bump=.02):
    """Turf, dust or red earth: broad patches and fine grain."""
    g = bd._Graph(surface(name,chiaro,.95))
    fine, wide = g.noise(grain,4.), g.noise(.4,3.)
    out = g.blend(g.math('MULTIPLY_ADD',fine,1.7,-.36,clamp=True),color(scuro),color(chiaro))
    dry = g.node('MapRange',g.math('MULTIPLY_ADD',fine,.35,wide),.74-.24*share,.95-.2*share,0.,.85).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(dry,out,color(secco)))
    rilievo(g,fine,bump)
    return g


def sopra(g, share, tone):
    """Lay another colour over a finished ground."""
    base = g.bs.inputs['Base Color'].links[0].from_socket
    g.set(g.bs.inputs['Base Color'],g.blend(share,base,color(tone)))


g = suolo('Prato secco','8f9048','bdb56a','d8c48a',.7)
gx, gd = (g.math('MULTIPLY_ADD',g.noise(.8,3.),2.6,asse(g,*v)) for v in ((1.,0.),(0.,1.)))
lontano = g.math('ADD',g.math('POWER',g.math('DIVIDE',g.math('ABSOLUTE',g.math('SUBTRACT',gx,-1.7)),7.6),2.),g.math('POWER',g.math('DIVIDE',g.math('ABSOLUTE',g.math('SUBTRACT',gd,-24.9)),4.1),2.))
sopra(g,g.node('MapRange',lontano,.55,1.15,.85,0.).outputs[0],'e3cfa4')                                                     # trodden bare round the farm
suolo('Aia battuta','c4a878','e9d6ae','d0b684',.4,9.,.012)
g = suolo('Terra rossa','7c3c24','b0643d','c98a5c',.35,6.,.04)
sopra(g,g.math('MULTIPLY',g.math('MULTIPLY_ADD',g.math('SINE',g.math('MULTIPLY',asse(g,.16,.987),tau/.42)),.5,.5),.3),'5f2c1a')       # harrowed between the trees
g = suolo('Orto','6b4a30','96704a','a98258',.3,7.,.03)
g = suolo('Strada bianca','d9c59c','f6ecd2','cdb689',.3,9.,.012)
at = g.node('SeparateXYZ',g.node('Attribute',attribute_name='Traccia').outputs['Vector']).outputs[0]
sopra(g,g.math('MULTIPLY',striscia(g,g.math('ABSOLUTE',at),.24,.04,.08),.5),'b99a68')                                            # two ruts, and grass between them
sopra(g,g.math('MULTIPLY',striscia(g,g.math('MULTIPLY_ADD',g.noise(4.),.16,at),.08,.045,.07),.55),'a9a55e')
g = suolo('Tratturo','a59a58','c9bd82','dccba0',.7,7.,.02)
at = g.node('SeparateXYZ',g.node('Attribute',attribute_name='Traccia').outputs['Vector']).outputs[0]
way = g.math('MULTIPLY_ADD',g.noise(.32,2.),1.1,at)
for o in (-1.35,-.55,.3,1.,1.9):                            # the paths that the flocks have trodden
    sopra(g,g.math('MULTIPLY',striscia(g,way,o+.05,.05,.16),.72),'ecdcb6')


# --- Fields ------------------------------------------------------------------------------------------------------------------

def coons(sotto, sopra_, sinistra, destra, nu, nv, orlo=0.):
    """Points inside four border lines (functions of 0..1) that meet at the corners. orlo adds a row this close to every edge."""
    def passi(n, length):
        t = np.linspace(0,1,n+1)
        e = orlo/length
        return np.concatenate(([0.,e],t[1:-1],[1-e,1.])) if orlo else t
    s = passi(nu,hypot(sotto(1.)[0]-sotto(0.)[0],sotto(1.)[1]-sotto(0.)[1]))
    t = passi(nv,hypot(sinistra(1.)[0]-sinistra(0.)[0],sinistra(1.)[1]-sinistra(0.)[1]))
    B, T = (np.array([f(a) for a in s])[:,None,:] for f in (sotto,sopra_))
    L, R = (np.array([f(a) for a in t])[None,:,:] for f in (sinistra,destra))
    u, v = s[:,None,None], t[None,:,None]
    return (1-v)*B+v*T+(1-u)*L+u*R-((1-u)*(1-v)*B[:1]+u*(1-v)*B[-1:]+(1-u)*v*T[:1]+u*v*T[-1:])


def rasato(G):
    """Heights of a low crop that comes down to the ground along its edges."""
    z = np.full(G.shape[:2],-.07)
    z[1:-1,1:-1] = .05
    return z


def spezzata(*points):
    """A polyline as a function of 0..1."""
    p = np.array([q[:2] for q in points],float)
    run = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(p,axis=0).T))))
    return lambda t: (float(np.interp(t*run[-1],run,p[:,0])),float(np.interp(t*run[-1],run,p[:,1])))


def onda(x, d):
    """The wind in the wheat: long crests across the picture, from -1 in a trough to 1 on a crest."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    fase = tau*(-.3*x+.95*d)/3.1+1.5*np.sin(.17*x+.11*d+.8)+.9*np.sin(.41*x-.23*d)+.5*np.sin(.9*x+.5*d)
    return (.62+.38*np.sin(.23*x-.17*d+1.))*np.sin(fase+.5*np.sin(fase))


reach_ = np.vectorize(lens.reach)


def orlo_(d):
    """How far to the side ears and flowers stand. Near ones need more, as the last tab at full tilt shows."""
    return reach_(d)+.9+.07*np.maximum(0.,-28.-d)


def telo(name, G, z, m, **fields):
    """A sheet over a grid of (x, d) points at heights z, without the cells that no camera sees. fields become vertex attributes."""
    n = G.shape[1]
    X, D = G[...,0], G[...,1]
    far = np.abs(X)-reach_(D)
    keep = np.minimum(np.minimum(far[:-1,:-1],far[1:,1:]),np.minimum(far[1:,:-1],far[:-1,1:])) < 2.
    i, j = np.nonzero(keep)
    quad = np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1)
    a, b, c = (G.reshape(-1,2)[quad[:,k]] for k in (0,1,2))
    flip = (b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]) < 0
    quad[flip] = quad[flip][:,::-1]
    used, quad = np.unique(quad,return_inverse=True)
    quad = quad.reshape(-1,4)
    x, d, h = X.ravel()[used], D.ravel()[used], np.broadcast_to(z,X.shape).ravel()[used]
    ob = mesh(name,np.stack((C*x+S*d,-S*x+C*d,h),1).tolist(),quad.tolist(),m,True)
    for label,values in fields.items():
        values = np.asarray(values,np.float32)
        flat = values.ndim == X.ndim+1
        values = np.broadcast_to(values,X.shape+((3,) if flat else ())).reshape((-1,3) if flat else -1)[used]
        ob.data.attributes.new(name=label,type='FLOAT_VECTOR' if flat else 'FLOAT',domain='POINT').data.foreach_set('vector' if flat else 'value',np.ascontiguousarray(values).ravel())
    return ob


SPIGHE = [foliage('Spiga '+h,h) for h in ('c8923a','dfae50','f0cb74','fae5a6','b57f30','e53a22','f2563a','c42a1c','4468d8','6c8cf0','fbf6e6','7f8f44','a5a85a')]
PAPAVERO, FIORDALISO, CAMOMILLA, VERDE = (5,6,6,7), (8,9), (10,), (11,12)


def cartine(name, x, d, z, wide, high, tone, r, lean=.05, yaw_=1.2):
    """Upright little cards, one for every ear or blossom, painted into the ground beneath them later."""
    n = len(x)
    a = r.uniform(-yaw_,yaw_,n)
    sx, sd = .5*wide*np.cos(a), .5*wide*np.sin(a)
    tx, td = x+high*lean*r.uniform(.4,1.6,n)*4, d-high*lean*r.uniform(-.6,1.4,n)*3
    P = np.stack([np.stack((C*p+S*q,-S*p+C*q,h),1) for p,q,h in ((x-.6*sx,d-.6*sd,z),(x+.6*sx,d+.6*sd,z),(tx+sx,td+sd,z+high),(tx-sx,td-sd,z+high))],1)
    k = np.arange(4*n).reshape(-1,4)
    return mesh(name,P.reshape(-1,3).tolist(),k.tolist(),SPIGHE,False,np.asarray(tone,int).tolist())


def sparsi(G, density, r, far=-12.):
    """Random points on a grid of (x, d), so many for each square metre, where the camera sees them."""
    a, b, c, e = G[:-1,:-1].reshape(-1,2), G[1:,:-1].reshape(-1,2), G[1:,1:].reshape(-1,2), G[:-1,1:].reshape(-1,2)
    area = .5*np.abs((c[:,0]-a[:,0])*(e[:,1]-b[:,1])-(c[:,1]-a[:,1])*(e[:,0]-b[:,0]))
    n = r.poisson(area*density)
    k = np.repeat(np.arange(len(a)),n)
    u, v = r.random((2,len(k),1))
    p = (a[k]*(1-u)+b[k]*u)*(1-v)+(e[k]*(1-u)+c[k]*u)*v
    seen = (np.abs(p[:,0]) < orlo_(p[:,1])) & (p[:,1] < far) & (p[:,1] > -69.)
    return p[seen,0], p[seen,1]


def campo(G, h, m, seed, density=46., toni=(0,1,2,3), largo=.04, alto=.17):
    """Standing wheat over a grid whose outer row falls to the ground. Ears stand on top and along the cut faces."""
    r = np.random.default_rng(seed)
    X, D = G[...,0], G[...,1]
    inside = np.zeros(X.shape)
    inside[1:-1,1:-1] = 1.
    wind = onda(X,D)
    telo('Crop rotation',G,terra(X,D)-.05+inside*(h+.05+.075*wind+.02*np.sin(5.1*X+3.7*D)),m,Onda=wind,Stelo=inside)
    x, d = sparsi(G[1:-1,1:-1],density,r)
    w = onda(x,d)
    tone = np.array(toni)[np.clip(np.rint(1.45+1.1*w+r.normal(0,.75,len(x))),0,3).astype(int)]
    cartine('Ground cover • spighe',x,d,terra(x,d)+h+.075*w-.03,largo*r.uniform(.7,1.3,len(x)),alto*r.uniform(.7,1.3,len(x)),tone,r,.06+.05*w)
    for line in (G[0],G[-1],G[:,0],G[:,-1]):                    # stalks along the edges, so that the field does not end like a box
        run = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(line,axis=0).T))))
        s = r.uniform(0,run[-1],int(run[-1]*26))
        x, d = (np.interp(s,run,line[:,a])+r.normal(0,.03,len(s)) for a in (0,1))
        seen = (np.abs(x) < orlo_(d)) & (d > -69.)
        x, d = x[seen], d[seen]
        cartine('Ground cover • steli',x,d,terra(x,d)-.02,.035,(h+.1)*r.uniform(.75,1.12,len(x)),r.choice((0,1,1,2,4) if toni[0] == 0 else (15,16,17),len(x)),r,.02)


def fiori(line, half, density, tones, h, seed, size=.06, clump=.55):
    """Poppies and cornflowers in drifts along a line of (x, d) points."""
    r = np.random.default_rng(seed)
    p = np.array(line,float)
    run = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(p,axis=0).T))))
    s = r.uniform(0,run[-1],int(run[-1]*density))
    s = s[np.sin(1.7*s+seed)+.6*np.sin(.63*s+2.*seed) > 1.2*(1-2*clump)*r.uniform(.4,1.6,len(s))-.6]
    x, d = (np.interp(s,run,p[:,a])+r.normal(0,half,len(s)) for a in (0,1))
    seen = (np.abs(x) < orlo_(d)) & (d > -69.)
    x, d = x[seen], d[seen]
    wide = size*r.uniform(.7,1.35,len(x))
    cartine('Ground cover • papaveri',x,d,terra(x,d)+h*r.uniform(.45,1.1,len(x)),wide,.9*wide,r.choice(tones,len(x)),r,.0,.7)


group('10  •  Terra')
X, D = np.meshgrid(np.arange(-40.,40.1,.8),np.concatenate((np.arange(-80.,-28.,.7),np.arange(-28.,-9.6,1.6))),indexing='ij')
telo('Continuous park',np.stack((X,D),2),terra(X,D)-.04,'Prato secco')
s0 = STRADA.a_profondo(-41.3)
G1 = coons(spezzata(STRADA.at(0.,.85),(34.,-80.)),spezzata(STRADA.at(s0,.85),solco(0,0),solco(44.,0)),spezzata(*STRADA.tratto(0.,s0,.85)),spezzata((34.,-80.),solco(44.,0)),84,74,.08)
campo(G1,.36,'Grano',11)
T1, T2 = TRATTURO.a_profondo(-26.), TRATTURO.a_profondo(-34.)
G2 = coons(spezzata(solco(-1.2,8.4),solco(8.3,8.4),solco(8.4,5.8),solco(44.,5.8)),spezzata((-.4,-33.4),(2.4,-30.8),(6.4,-28.4),(7.9,-25.4),TRATTURO.at(T1,-2.6),TRATTURO.at(T2,-2.6),TRATTURO.at(0.,-2.6)),
           spezzata(solco(-1.2,8.4),(-.4,-33.4)),spezzata(solco(44.,5.8),TRATTURO.at(0.,-2.6)),110,40,.08)
campo(G2,.34,'Grano duro',12)
G3 = coons(spezzata(solco(0,0),solco(44.,0)),spezzata((-4.9,-32.8),solco(-1.2,8.4),solco(44.,8.4)),spezzata(solco(0,0),(-4.9,-32.8)),spezzata(solco(44.,0),solco(44.,8.4)),70,22)
telo('Contour field',G3,terra(G3[...,0],G3[...,1])+.02,'Stoppie')
r = np.random.default_rng(5)
x, d = sparsi(G3,34.,r)
cartine('Ground cover • stoppie',x,d,terra(x,d)+.01,.03,.07*r.uniform(.6,1.5,len(x)),r.choice((1,2,3,3),len(x)),r)
CORDOLO = -11.41                                            # the near edge of the asphalt, where the drove road ends
for line,half,m,n in ((STRADA,.52,'Strada bianca','Service lane'),(Linea(PASSI+[(-.6,-9.)]),2.45,'Tratturo','Farm pasture')):
    o = np.array([-half-.12,-half,-.35*half,.35*half,half,half+.12])
    prova = np.linspace(0.,line.length,3000)
    lati_ = [np.append(prova[np.interp(prova,line.s,line.d)-a*np.interp(prova,line.s,line.tx) > CORDOLO],line.length)[0] for a in o]
    s = np.linspace(0.,1.,int(line.length/.6)+1)[:,None]*lati_
    G = np.array([[line.at(t,a*(1+.05*sin(.7*t+a)+.02*sin(1.7*t)))[:2] for a,t in zip(o,row)] for row in s])
    if line is not STRADA:
        G[-1,:,1] = CORDOLO
    telo(n,G,terra(G[...,0],G[...,1])+np.where(np.abs(o) > half,-.05,.02),m,Traccia=np.stack(np.broadcast_arrays(o[None,:],s,0.),2))
G4 = coons(spezzata((-34.,-80.),STRADA.at(0.,-1.)),spezzata((-34.,-31.6),STRADA.at(STRADA.a_profondo(-32.2),-1.)),spezzata((-34.,-80.),(-34.,-31.6)),spezzata(*STRADA.tratto(0.,STRADA.a_profondo(-32.2),-1.)),40,60)
telo('Worked earth',G4,terra(G4[...,0],G4[...,1])+.015,'Terra rossa')
fiori(STRADA.tratto(0.,s0,.74),.16,90,PAPAVERO*3+FIORDALISO*2+CAMOMILLA+VERDE,.34,3)
fiori(STRADA.tratto(0.,s0+4.,-.72),.1,60,PAPAVERO*2+FIORDALISO+CAMOMILLA*2+VERDE*3,.16,4)
for i,(a,b,n) in enumerate((((-2.6,-60.),(1.5,-51.),330),((1.6,-62.),(9.,-55.),260),((-3.6,-46.6),(4.5,-50.5),240),((4.,-33.4),(13.,-36.4),240),((-2.4,-54.),(6.,-57.),260))):       # drifts among the wheat
    fiori([a,(lerp(a[0],b[0],.5)+.6,lerp(a[1],b[1],.5)),b],.5,n/8.,PAPAVERO*5+FIORDALISO,.44,20+i,.066,.7)
fiori(TRATTURO.tratto(T1,TRATTURO.length-4.,-2.5,30),.14,40,PAPAVERO*2+FIORDALISO+CAMOMILLA+VERDE*2,.2,7)
# One floor for the town: pale stone, the asphalt of the road along its edge, the lawns of the park.
g = suolo('Selciato','bfb198','ddd2bd','cabba0',.3,7.,.008)
gx, gd = asse(g,1.,0.), asse(g,0.,1.)
giunti = g.math('ADD',striscia(g,g.math('FRACT',g.math('DIVIDE',asse(g,*giu),.5)),.5,.02,.03),striscia(g,g.math('FRACT',g.math('DIVIDE',asse(g,*su),.34)),.5,.03,.04),clamp=True)
sopra(g,g.math('MULTIPLY',giunti,.22),'a2947a')
sopra(g,striscia(g,gd,-10.72,.66,.03),'9a9389')
sopra(g,g.math('MULTIPLY',striscia(g,gd,-10.72,.018,.012),g.math('GREATER_THAN',g.math('FRACT',g.math('DIVIDE',gx,.9)),.45)),'f2ede0')
for cx in (7.6,11.5,15.6,19.4):
    for cd in (2.5,6.4):
        prato = g.math('MULTIPLY',striscia(g,g.math('MULTIPLY_ADD',g.noise(1.4,2.),.5,gx),cx+.25,1.45,.08),striscia(g,g.math('MULTIPLY_ADD',g.noise(1.7,2.),.5,gd),cd+.25,1.45,.08))
        sopra(g,g.math('MULTIPLY',prato,.92),'8a9f58')
G = np.stack(np.meshgrid(np.arange(-38.,38.1,2.),np.concatenate(([-11.55],np.arange(-11.5,12.6,1.),[13.4])),indexing='ij'),2)
telo('Open forum',G,np.where(G[...,1] < -11.52,-.08,0.),'Selciato')      # with a kerb towards the fields

# --- Shapes shared by houses, machines and animals ---------------------------------------------------------------------------

class Telaio(city_parts):
    """Axes inside a shared batch: u to the right along a front, v away from it, w up. One unit is k scene metres."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.origin, self.turn = into, (x,d,z), turn+getattr(into,'turn',0.)
        self.k, self.c, self.s = k, k*cos(turn), k*sin(turn)

    def add(self, vs, fs, m):
        x, d, z = self.origin
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def punto(self, u, v, w=0.):
        """The same point in scene metres."""
        x, d, z = self.origin
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.punto(*p) if isinstance(self.into,Telaio) else p

    def visto(self):
        """Whether the front of these axes looks towards the camera, on any of the tabs."""
        return -cos(self.turn) < .1


def lati(q, w, l):
    """Frames on the four walls of a house w wide and l deep whose front stands at v=0: front, right, back, left."""
    return Telaio(q,0,0,0,0.), Telaio(q,w/2,l/2,0,pi/2), Telaio(q,0,l,0,pi), Telaio(q,-w/2,l/2,0,-pi/2)


def sagoma(q, points, u0, u1, m):
    """An outline in (v, w), counterclockwise seen from the right, carried from u0 to u1."""
    n = len(points)
    q.add([(u,v,w) for u in (u0,u1) for v,w in points],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)


def trave(q, a, b, w, h, m, tip=1.):
    """A squared beam from a to b, w wide and h high."""
    a, b = Vector(a), Vector(b)
    t = (b-a).normalized()
    s = t.cross(up)
    s = s.normalized() if s.length > .05 else Vector((1,0,0))
    n = t.cross(s)
    q.add([tuple(p+s*(i*w/2*k)+n*(j*h/2*k)) for p,k in ((a,1.),(b,tip)) for j in (-1,1) for i in (-1,1)],
          ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),m)


def lastra(q, points, t, m, sotto=None):
    """A slab of thickness t below points that run counterclockwise seen from above."""
    n = len(points)
    q.face([tuple(p) for p in points],m)
    q.add([tuple(p) for p in points]+[(u,v,w-t) for u,v,w in points],[tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],sotto or m)


def lastra_v(f, u, w, b, h, m, v=0.):
    """A pane on a front, b wide and h high, standing on (u, w)."""
    f.face([(u-b/2,v,w),(u+b/2,v,w),(u+b/2,v,w+h),(u-b/2,v,w+h)],m)


def ad_arco(f, u, w, b, h, m, v=0., n=8):
    """The same with a round head inside its height."""
    r = b/2
    f.face([(u-r,v,w),(u+r,v,w)]+[(u+r*cos(pi*i/n),v,w+h-r+r*sin(pi*i/n)) for i in range(n+1)],m)


def ruota(q, u, v, r, w, cerchio='Giallo', n=16):
    q.tube((u-w/2,v,r),(u+w/2,v,r),r,'Gomma',n=n)
    q.tube((u-w/2-.03,v,r),(u+w/2+.03,v,r),.56*r,cerchio,n=10)
    q.tube((u-w/2-.06,v,r),(u+w/2+.06,v,r),.2*r,'Ferro',n=6)


def mucchio(q, u0, u1, v0, v1, w, h, m, orlo=0.):
    """A heap of grain that rises from a rectangle."""
    a, b = (u1-u0)*.32, (v1-v0)*.24
    frieze(q,(u0+u1)/2,(v0+v1)/2,[(w-orlo,u1-u0,v1-v0),(w+.62*h,u1-u0-1.3*a,v1-v0-1.3*b),(w+h,u1-u0-2.4*a,v1-v0-2.6*b)],m)


# --- The harvest -------------------------------------------------------------------------------------------------------------

group('11  •  Mietitura')
mezzi = city_parts()


def mietitrebbia(x, d, turn, k):
    """A combine harvester, nine metres long, cutting towards its front. Real metres."""
    q = Telaio(mezzi,x,d,quota(x,d)-.02,turn,k)
    for s in (-1,1):
        ruota(q,s*1.36,0.,.96,.72,'Crema',18)
        ruota(q,s*1.2,4.5,.62,.46,'Crema',14)
    sagoma(q,[(-.5,.72),(4.9,.72),(4.9,1.02),(-.5,1.02)],-.95,.95,'Ferro')
    sagoma(q,[(-.3,1.),(4.5,1.),(5.9,1.32),(6.35,2.2),(5.6,2.92),(.95,2.92),(.8,2.),(-.3,1.9)],-1.32,1.32,'Rosso')
    for s in (-1,1):                                            # panels, a pale band and the big round air intake
        for v0,v1 in ((1.1,2.5),(2.62,4.),(4.12,5.3)):
            q.block(s*1.335,(v0+v1)/2,1.62,.05,v1-v0,.86,'Rosso scuro' if v0 == 2.62 else 'Rosso')
        q.block(s*1.34,3.25,2.3,.07,4.3,.2,'Crema')
        q.tube((s*1.3,4.72,2.38),(s*1.43,4.72,2.38),.44,'Nero',n=14)
        q.tube((s*1.3,4.72,2.38),(s*1.47,4.72,2.38),.16,'Grigio chiaro',n=8)
        q.block(s*1.02,6.2,1.62,.34,.24,.16,'Lampadina rossa')
    q.block(0,6.05,1.05,2.1,.7,.62,'Ferro')                     # straw spreader
    q.block(0,2.45,3.12,2.5,2.6,.42,'Rosso scuro')              # grain tank with its open lid
    ring = lambda a, b, w: [(-a,2.45-b,w),(a,2.45-b,w),(a,2.45+b,w),(-a,2.45+b,w)]
    rings(q,[ring(1.25,1.3,3.32),ring(1.62,1.62,3.86),ring(1.54,1.54,3.86),ring(1.2,1.25,3.34)],'Rosso',False)
    mucchio(q,-1.42,1.42,1.03,3.87,3.6,.62,'Chicchi')
    q.block(0,4.65,3.1,2.2,1.3,.4,'Grigio')
    for i in range(5):
        q.block(0,4.2+.22*i,3.32,1.9,.08,.05,'Nero')
    q.vertical(.85,4.9,3.2,4.15,.1,'Ferro',n=8)
    # The cab, all glass, with its white roof and working lights.
    sagoma(q,[(-1.05,1.75),(.72,1.75),(.72,3.36),(-1.28,3.36)],-.84,.84,'Vetro 1')
    for s in (-1,1):
        trave(q,(s*.85,-1.06,1.7),(s*.85,-1.29,3.4),.09,.09,'Nero')
        trave(q,(s*.85,.72,1.7),(s*.85,.72,3.4),.09,.09,'Nero')
        q.block(s*.85,-.2,1.78,.08,1.9,.12,'Nero')
        trave(q,(s*.9,-1.2,3.1),(s*1.55,-1.6,3.),.05,.05,'Nero')
        q.block(s*1.56,-1.62,2.75,.3,.06,.5,'Nero')
    frieze(q,0,-.32,[(3.36,1.94,2.3),(3.5,2.,2.4),(3.62,1.7,2.1)],'Bianco')
    for u in (-.75,-.3,.3,.75):
        q.block(u,-1.55,3.47,.26,.1,.16,'Faro')
    q.vertical(.6,.4,3.62,3.86,.1,'Lampadina gialla',n=8)
    q.block(0,-.35,1.62,1.9,2.,.16,'Ferro')
    # Feeder house and header: the auger in its trough and the turning reel above the knives.
    sagoma(q,[(-2.25,.22),(-.1,.95),(-.1,1.55),(-2.25,.98)],-.62,.62,'Rosso scuro')
    q.block(0,-2.24,.66,6.7,.1,1.04,'Rosso')
    q.block(0,-2.95,.13,6.6,1.36,.1,'Grigio')
    q.block(0,-2.27,1.25,6.7,.2,.14,'Rosso scuro')
    q.tube((-3.25,-2.62,.5),(3.25,-2.62,.5),.2,'Grigio chiaro',n=10)
    for i in range(18):
        u = -3.1+i*.365
        q.tube((u,-2.58,.5),(u+.05,-2.66,.5),.34,'Lamiera',n=10)
    for s in (-1,1):
        sagoma(q,[(-4.5,.1),(-2.1,.1),(-2.1,1.24),(-3.1,1.05)],s*3.38-.05,s*3.38+.05,'Rosso')
        trave(q,(s*3.42,-2.3,1.22),(s*3.42,-3.42,1.34),.1,.12,'Rosso scuro')
    q.tube((-3.3,-3.4,1.3),(3.3,-3.4,1.3),.07,'Ferro',n=6)
    for j in range(6):
        a = .3+j*tau/6
        v, w = -3.4+.62*cos(a), 1.3+.62*sin(a)
        q.tube((-3.24,v,w),(3.24,v,w),.05,'Giallo',n=5)
        for u in (-3.2,-1.1,1.1,3.2):
            trave(q,(u,-3.4,1.3),(u,v,w),.05,.05,'Giallo')
        for i in range(22):
            u = -3.12+.297*i
            q.face([(u-.02,v,w),(u+.02,v,w),(u+.02,v-.05,w-.26),(u-.02,v-.05,w-.26)],'Grigio chiaro')
    q.tube((1.42,1.5,3.5),(1.5,6.9,3.42),.17,'Rosso',n=9)          # the unloading pipe, folded back
    q.tube((1.42,1.5,2.9),(1.42,1.5,3.5),.2,'Rosso scuro',n=9)
    q.tube((1.5,6.8,3.44),(1.5,7.15,3.2),.2,'Nero',n=9)
    for u in (-.55,.55):                                        # its light on the wheat
        lamp('Mietitrebbia • faro',xyz(*q.punto(u,-1.62,3.4)),42.,.12,'ffe2ae',xyz(*q.punto(1.6*u,-7.5,.3)))
    lamp('Mietitrebbia • faro posteriore',xyz(*q.punto(0,6.6,2.8)),12.,.12,'ffe2ae',xyz(*q.punto(-.6,11.,.1)))
    return q


def trattore(x, d, turn, k, vernice='Blu', rimorchio=True, z=None):
    """A tractor, and behind it a trailer full of grain. The front axle stands at v=-1.6."""
    q = Telaio(mezzi,x,d,(quota(x,d) if z is None else z)-.015,turn,k)
    for s in (-1,1):
        ruota(q,s*.92,1.1,.92,.5,'Bianco',18)
        ruota(q,s*.86,-1.6,.62,.4,'Bianco',14)
        sagoma(q,[(.1,1.5),(.45,1.5),(.75,1.78),(1.5,1.78),(2.,1.3),(2.1,1.42),(1.6,1.95),(.6,1.95)],s*.92-.3,s*.92+.3,vernice)
        q.block(s*.55,-2.36,1.18,.2,.08,.16,'Faro')
        q.block(s*.98,2.1,1.35,.14,.06,.18,'Lampadina rossa')
    q.block(0,-.5,.82,.62,3.4,.42,'Ferro')
    sagoma(q,[(-2.3,.95),(-.1,.95),(-.1,1.86),(-1.9,1.7),(-2.3,1.5)],-.42,.42,vernice)
    q.block(0,-1.1,1.42,.88,1.7,.09,'Bianco')
    q.block(0,-2.33,1.24,.66,.06,.44,'Nero')
    q.vertical(.52,-.6,1.5,2.75,.06,'Ferro',n=7)
    sagoma(q,[(-.1,1.35),(1.4,1.35),(1.4,2.72),(-.25,2.72)],-.7,.7,'Vetro 1')
    for s in (-1,1):
        trave(q,(s*.71,-.1,1.3),(s*.71,-.26,2.75),.08,.08,'Nero')
        trave(q,(s*.71,1.4,1.3),(s*.71,1.4,2.75),.08,.08,'Nero')
        q.block(s*.4,-.42,2.8,.2,.08,.12,'Faro')
    frieze(q,0,.58,[(2.72,1.6,1.9),(2.84,1.64,1.96),(2.93,1.4,1.7)],'Bianco')
    if rimorchio:
        trave(q,(0,1.6,.75),(0,3.4,.9),.16,.16,'Ferro')
        q.block(0,5.7,.95,.9,4.9,.2,'Ferro')
        for s in (-1,1):
            for v in (5.5,6.75):
                ruota(q,s*1.,v,.52,.36,'Bianco',14)
            q.block(s*1.2,5.7,1.66,.08,5.1,1.2,'Arancio')
            for i in range(6):
                q.block(s*1.27,3.35+.94*i,1.66,.08,.14,1.24,'Rosso scuro')
        for v in (3.15,8.25):
            q.block(0,v,1.66,2.4,.08,1.2,'Arancio')
        mucchio(q,-1.15,1.15,3.2,8.2,2.05,.75,'Chicchi',.3)
        q.block(0,8.32,1.1,2.1,.06,.12,'Crema')
        for s in (-1,1):
            q.block(s*.9,8.34,1.2,.24,.06,.14,'Lampadina rossa')
    return q


def balla(q, x, d, z, turn, r=.32, wide=.58):
    """A round bale on its side: the outside of the roll, and its spiral ends."""
    c, s = cos(turn), sin(turn)
    p, e = (x-c*wide/2,d-s*wide/2,z+.94*r), (x+c*wide/2,d+s*wide/2,z+.94*r)
    q.tube(p,e,r,'Paglia',n=20)
    for a,side in ((p,-1),(e,1)):
        for j,(t,m) in enumerate(((.93,'Paglia chiara'),(.74,'Paglia scura'),(.66,'Paglia chiara'),(.42,'Paglia scura'),(.34,'Paglia chiara'))):
            q.tube((a[0],a[1],a[2]),(a[0]+side*c*(.006+.004*j),a[1]+side*s*(.006+.004*j),a[2]),t*r,m,n=16)


HX, HD = solco(7.6,7.1)
VERSO = atan2(giu[0],-giu[1])                               # a front that looks down the furrows
macchina = mietitrebbia(HX,HD,VERSO,.42)
TX, TD = solco(.9,2.1)
trattore(TX,TD,VERSO+pi-.06,.36)
mezzi.draw('Macchine agricole',0,0,0)


def andana(o, s0, s1, seed):
    """A swath of straw left on the stubble."""
    r = Random(seed)
    s, t = np.linspace(s0,s1,int((s1-s0)/.22)+2), np.array([-.5,-.44,-.26,0.,.26,.44,.5])
    G = np.array([[solco(a,o+.62*b*(1+.2*sin(2.1*a+seed)+.14*sin(5.3*a))+.05*sin(.9*a+seed)) for b in t] for a in s])
    up_ = np.array([-.05,.05,.13,.16,.13,.05,-.05])[None,:]*(1+.22*np.sin(3.1*s+seed)[:,None]+.15*np.sin(7.7*s)[:,None])
    up_[[0,-1]] = -.05
    telo('Contour field',G,terra(G[...,0],G[...,1])+up_,'Paglia')
    q = np.random.default_rng(seed)
    a, b = q.uniform(s0,s1,int((s1-s0)*60)), q.normal(0,.24,int((s1-s0)*60))
    p = np.array([solco(i,o+j) for i,j in zip(a,b)])
    cartine('Ground cover • paglia',p[:,0],p[:,1],terra(p[:,0],p[:,1])+.1*np.maximum(0,1-(b/.33)**2),.025,.1*q.uniform(.6,1.4,len(a)),q.choice((1,2,3,3),len(a)),q,.3)


balle = city_parts()
andana(7.1,-1.,4.6,3)
BALLE = [(-.4,4.4),(2.6,5.),(5.6,4.2),(4.4,.9),(8.4,1.4),(10.6,4.4),(12.6,1.),(13.4,4.9),(15.6,3.4),(17.4,.8),(18.4,4.9),(20.6,2.9),(22.6,5.),(24.4,1.6),(26.4,4.6),(29.,2.2),(30.6,4.9)]     # clear of the uncut wheat
for i,(s,o) in enumerate(BALLE):
    x, d = solco(s+caso.uniform(-.3,.3),o+caso.uniform(-.2,.2))
    balla(balle,x,d,quota(x,d)-.02,VERSO+caso.uniform(-.3,.3))
    plots.reserve(x,d,.7,.7,VERSO)
balle.draw('Balle di paglia',0,0,0)


def polvere(name, x, d, z, w, h, seed, tint, strength, lean=.2):
    """Dust or chaff in the low sun: a soft bank of cloud that thins out towards its edges."""
    nx, nz = 96, 40
    T, W = np.meshgrid(np.linspace(-1,1,nx+1),np.linspace(0,1,nz+1),indexing='ij')
    X, Z = T*w/2+lean*W*w/2, W*h
    puffs = bd._fractal(X*1.5/h,Z*1.9/h-seed,seed,5,.56)
    step = .05*h
    a, c = ((bd._fractal((X+i)*1.5/h,(Z+j)*1.9/h-seed,seed,5,.56)-puffs)*2.4 for i,j in ((step,0.),(0.,step)))
    normal = np.stack((.5*T-a,np.ones_like(T),.6*(W-.3)-c),-1)
    normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
    body = (1-np.abs(T)**2.2)*(1-W**1.5)*1.15+.75*puffs-.3
    share = np.clip(body/.8,0,1)
    share = share*share*(3-2*share)*np.clip((1-np.abs(T))/.12,0,1)*np.clip((1-W)/.2,0,1)*strength
    sun = [np.clip(.62+.5*(normal@np.array(bd._suns()[p])),.1,1)**1.2 for p in ('evening','dawn','day')]
    mat = bd._painted(name+' • steam',.06,.2,(4.,.04),tint)
    nt = mat.node_tree
    end = nt.nodes['Material Output'].inputs['Surface']
    shown, clear, cover = (nt.nodes.new('ShaderNode'+q) for q in ('MixShader','BsdfTransparent','Attribute'))
    cover.attribute_name = 'Cover'
    nt.links.new(cover.outputs['Fac'],shown.inputs[0])
    nt.links.new(clear.outputs[0],shown.inputs[1])
    nt.links.new(end.links[0].from_socket,shown.inputs[2])
    nt.links.new(shown.outputs[0],end)
    P = np.stack((C*(X+x)+S*d,-S*(X+x)+C*d,Z+z),-1).reshape(-1,3)
    i, j = np.meshgrid(np.arange(nx),np.arange(nz),indexing='ij')
    q = (i*(nz+1)+j).ravel()
    ob = mesh(name+' • steam',P.tolist(),np.stack((q,q+1,q+nz+2,q+nz+1),1).tolist(),mat,True)
    ones, tone = np.ones(X.shape), color(tint)
    for label,kind,slot,data in (
            ('Sunlight','FLOAT_COLOR','color',np.stack((*sun,ones),-1)), ('Tint','FLOAT_COLOR','color',np.stack([v*ones for v in tone[:3]]+[ones],-1)),
            ('Openness','FLOAT','value',.85+.3*normal[...,2]), ('Mist','FLOAT','value',.06*ones), ('Cover','FLOAT','value',share)):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    return ob


x, d = macchina.punto(.2,8.2)[:2]
polvere('Polvere della trebbia',x-.5,d,quota(x,d)-.12,4.6,1.35,3,'f0d29a',.62,-.1)
x, d = macchina.punto(0.,-1.6)[:2]
polvere('Pula',x+.4,d+.9,quota(x,d),3.,.95,6,'f7dfaa',.5,.1)

# --- People and animals ------------------------------------------------------------------------------------------------------

MAGLIE = ('Bianco','Crema','Rosso','Azzurro','Blu','Giallo','Rosa','Verde','Lilla','Arancio','Bianco','Crema')
SOTTO = ('Blu scuro','Marrone','4a595f','594236','Grigio','Blu scuro')


def persona(into, x, d, z, turn, k, posa='fermo', maglia=None, sotto=None, capo=None, gonna=None, braccia=None):
    """Someone who looks along the front of these axes. posa: fermo, cammina, siede. Real metres, k scene metres each."""
    q = Telaio(into,x,d,z,turn,k)
    maglia, sotto, pelle = maglia or caso.choice(MAGLIE), sotto or caso.choice(SOTTO), caso.choice(('Pelle','Pelle','Pelle bruna'))
    gonna = caso.random() < .4 if gonna is None else gonna
    passo, giu_ = (.2 if posa == 'cammina' else .03), (.4 if posa == 'siede' else 0.)
    if gonna and posa != 'siede':
        lathe(q,0,0,[(.34,.25),(.7,.21),(.98,.15)],caso.choice(('Rosso','Blu scuro','Lilla','Verde scuro','Crema','Rosa')),8,stretch=.8)
        for s in (-1,1):
            q.tube((s*.08,-s*.5*passo,0),(s*.08,0,.4),.05,pelle,n=4)
    else:
        for s in (-1,1):
            if posa == 'siede':
                q.tube((s*.1,.05,.5),(s*.13,-.42,.5),.09,sotto,.08,5)
                q.tube((s*.13,-.42,.5),(s*.13,-.46,.04),.07,sotto,.06,5)
            else:
                q.tube((s*.09,-s*passo,0),(s*.09,0,.86),.07,sotto,.1,5)
    frieze(q,0,0,[(w-giu_,a,b) for w,a,b in ((.84,.34,.23),(1.12,.3,.2),(1.38,.42,.23),(1.48,.2,.14))],maglia)
    for s in (-1,1):
        if braccia:                                             # both hands on something ahead
            gomito, mano = (s*.27,-.14,1.1-giu_), (s*.12,-.44,braccia-giu_)
        else:
            gomito, mano = (s*.27,s*.4*passo,1.12-giu_), (s*(.12 if posa == 'siede' else .26),(-.34 if posa == 'siede' else s*.9*passo-.04),(1.12 if posa == 'siede' else .86)-giu_)
        q.tube((s*.22,0,1.41-giu_),gomito,.06,maglia,.05,5)
        q.tube(gomito,mano,.045,pelle,.04,4)
    lathe(q,0,-.01,[(1.45-giu_,.06),(1.52-giu_,.1),(1.62-giu_,.115),(1.7-giu_,.09),(1.75-giu_,.03)],pelle,8)
    if capo == 'paglia' or capo is None and caso.random() < .3:
        lathe(q,0,0,[(1.665-giu_,.25),(1.69-giu_,.25),(1.7-giu_,.13),(1.8-giu_,.1)],'Cappello',10)
    elif capo == 'berretto':
        lathe(q,0,-.03,[(1.66-giu_,.15),(1.7-giu_,.15),(1.77-giu_,.08)],'Grigio',8)
    else:
        lathe(q,0,.025,[(1.54-giu_,.1),(1.66-giu_,.125),(1.77-giu_,.05)],caso.choice(('Capelli','Capelli','Marrone','Grigio chiaro')),8)
    return q


def tondo(q, stazioni, m, n=8):
    """A body along v: rings (v, w, half width, half height)."""
    rings(q,[[(a*cos(j*tau/n),v,w+c*sin(j*tau/n)) for j in range(n)] for v,w,a,c in reversed(stazioni)],m)


def pecora(into, x, d, z, turn, k, bruca=True, vello='Vello'):
    q = Telaio(into,x,d,z,turn,k)
    tondo(q,[(-.42,.62,.08,.1),(-.34,.62,.22,.24),(-.1,.6,.27,.3),(.2,.6,.28,.31),(.44,.62,.22,.25),(.54,.64,.08,.1)],vello,8)
    a = .3 if bruca else .82
    q.tube((0,-.32,.68),(0,-.56,a+.12),.12,vello,.09,6)
    q.tube((0,-.5,a+.16),(0,-.74,a-.04),.085,'Muso',.055,6)
    for s in (-1,1):
        q.block(s*.12,-.55,a+.17,.14,.05,.05,'Muso')
        for v in (-.24,.3):
            q.tube((s*.13,v,0),(s*.13,v,.42),.035,'Muso',.045,4)
    q.tube((0,.5,.66),(0,.6,.4),.05,vello,.03,4)


def cane(into, x, d, z, turn, k, m='Bianco', coda=.75):
    """The white sheepdog of the Abruzzi, that came down with the flocks."""
    q = Telaio(into,x,d,z,turn,k)
    tondo(q,[(-.42,.6,.1,.13),(-.3,.58,.16,.2),(.1,.55,.15,.17),(.4,.56,.14,.16),(.5,.58,.06,.07)],m,8)
    q.tube((0,-.34,.66),(0,-.54,.86),.12,m,.1,6)
    lathe(q,0,-.58,[(.78,.06),(.84,.12),(.95,.11),(1.,.05)],m,7)
    q.tube((0,-.62,.87),(0,-.82,.83),.065,m,.045,5)
    q.block(0,-.83,.84,.05,.03,.04,'Nero')
    for s in (-1,1):
        q.block(s*.1,-.55,.96,.06,.04,.1,m)
        for v in (-.3,.36):
            q.tube((s*.1,v,0),(s*.1,v,.5),.045,m,.06,4)
    q.tube((0,.46,.62),(0,.72,coda),.05,m,.02,5)


def cicogna(q, u, v, w, turn, k=1., becco=-.1):
    q = Telaio(q,u,v,w,turn,k)
    for s in (-1,1):
        q.tube((s*.06,.02,0),(s*.06,.02,.52),.016,'Rosso',n=4)
    tondo(q,[(-.24,.74,.05,.06),(-.14,.7,.13,.14),(.1,.66,.13,.14),(.3,.62,.05,.06)],'Bianco',8)
    tondo(q,[(.02,.68,.135,.09),(.26,.64,.1,.07),(.46,.58,.03,.03)],'Nero',7)
    q.tube((0,-.2,.76),(0,-.26,1.02),.05,'Bianco',.035,5)
    lathe(q,0,-.28,[(1.,.035),(1.05,.06),(1.11,.03)],'Bianco',6)
    q.tube((0,-.32,1.05),(0,-.6,1.05+becco),.022,'Rosso',.008,4)


def in_volo(q, x, d, z, turn, k, corpo, punta, alzo=.12, apertura=1.05, collo=.5):
    """A gliding bird: two bent wings and a slim body. Real metres."""
    q = Telaio(q,x,d,z,turn,k)
    tondo(q,[(-collo,.02,.02,.02),(-.2,0.,.07,.06),(.14,0.,.06,.05),(.34,.0,.03,.02)],corpo,6)
    q.face([(-.05,.26,.0),(.05,.26,.0),(.1,.48,.0),(-.1,.48,.0)],corpo)
    for s in (-1,1):
        a, b, c = (s*.05,-.12,.03), (s*.5*apertura,-.17,alzo), (s*apertura,.02,.7*alzo)
        e, f, g = (s*.05,.16,.02), (s*.5*apertura,.12,alzo-.01), (s*apertura,.12,.7*alzo)
        for quad,m in (([a,b,f,e],corpo),([b,c,g,f],punta)):
            q.face(quad if s > 0 else quad[::-1],m)
            q.face([(u,v,w-.02) for u,v,w in (quad[::-1] if s > 0 else quad)],punta)


def gallina(q, u, v, w, turn, m='Marrone'):
    q = Telaio(q,u,v,w,turn,1.)
    tondo(q,[(-.16,.2,.05,.06),(-.06,.19,.1,.1),(.1,.2,.09,.09),(.22,.3,.02,.05)],m,7)
    q.tube((0,-.12,.24),(0,-.18,.36),.045,m,.03,5)
    q.block(0,-.18,.4,.02,.07,.06,'Rosso')
    q.vertical(0,0,0,.14,.03,'Giallo',n=4)


# --- The farm ----------------------------------------------------------------------------------------------------------------

group('12  •  Masseria')
city_pantiles('Coppi della masseria','cf9468','955a3c',rib=.11,course=.08)
surface('Cocciopesto','dcbba2',.9,texture=('bd957e',(1.5,1.5,1.5),.01))
surface('Ombra','2f2822',.9)
surface('Pigna','6d5233',.9)
MX, MD, MT, MK = -4.1, -23., -.42, .285


def finestra(f, u, w, b=1., h=1.6, pers='Verde persiana', tel='Pietra', v=0.):
    """A window with a stone frame, a sill and open shutters."""
    lastra_v(f,u,w,b,h,vetro(),v-.03)
    f.block(u,v-.055,w+h/2,.07,.05,h,'Bianco')
    f.block(u,v-.058,w+.63*h,b,.05,.07,'Bianco')
    for s in (-1,1):
        f.block(u+s*(b/2+.1),v-.06,w+h/2,.2,.14,h,tel)
        if pers:
            f.block(u+s*(.75*b+.24),v-.05,w+h/2,b/2,.09,h+.04,pers)
    f.block(u,v-.075,w+h+.11,b+.5,.17,.22,tel)
    f.block(u,v-.11,w-.07,b+.6,.24,.14,tel)


def luminaria(q, a, b, n, sag, tones=('Lampadina bianca',), r=.11, filo='Nero', fune=.022):
    """Bulbs on a cable that hangs between two points."""
    p = [tuple(lerp(a[j],b[j],i/n)-(sag*4*(i/n)*(1-i/n) if j == 2 else 0.) for j in range(3)) for i in range(n+1)]
    for i in range(n):
        q.tube(p[i],p[i+1],fune,filo,n=3)
        if i:
            u, v, w = p[i]
            lathe(q,u,v,[(w-1.9*r,.3*r),(w-1.2*r,r),(w-.4*r,.7*r),(w,.25*r)],tones[i%len(tones)],6)


def stesa(q, a, b, panni, h=1.1):
    """A washing line: coloured cloths that hang from it."""
    q.tube(a,b,.02,'Nero',n=3)
    n = len(panni)
    for i,m in enumerate(panni):
        t0, t1 = (i+.12)/n, (i+.88)/n
        p, e = ([lerp(a[j],b[j],t) for j in range(3)] for t in (t0,t1))
        k = h*caso.uniform(.6,1.)
        for s in (1,-1):
            quad = [(p[0],p[1]+.012*s,p[2]-k),(e[0],e[1]+.012*s,e[2]-k*caso.uniform(.93,1.)),(e[0],e[1]+.012*s,e[2]),(p[0],p[1]+.012*s,p[2])]
            q.face(quad if s < 0 else quad[::-1],m)


def merli(q, a, b, n, w, h=.8, t=.45, m='Calce'):
    """Merlons between two corners, every other step free."""
    for i in range(2*n+1):
        if i%2 == 0:
            u, v = (lerp(a[j],b[j],(i+.5)/(2*n+1)) for j in (0,1))
            along = abs(b[0]-a[0]) > abs(b[1]-a[1])
            wide = (abs(b[0]-a[0]) if along else abs(b[1]-a[1]))/(2*n+1)
            q.block(u,v,w+h/2,wide if along else t,t if along else wide,h,m)
            frieze(q,u,v,[(w+h,(wide if along else t)+.1,(t if along else wide)+.1),(w+h+.12,(wide if along else t)*.7,(t if along else wide)*.7)],'Calce vecchia')


def vaso(q, u, v, w, r=.24, h=.36):
    lathe(q,u,v,[(w,.68*r),(w+.82*h,.95*r),(w+.84*h,1.12*r),(w+h,1.12*r)],'Terra vaso',8)


VASI = []                                                       # pots that get flowers later: scene point, radius, tone
b = city_parts()
q = Telaio(b,MX,MD,0.,MT,MK)
arco = [(1.6*cos(pi*i/12),2.6+1.6*sin(pi*i/12)) for i in range(13)]
polygon(q,[(-9,-.3),(-1.6,-.3)]+arco[::-1]+[(1.6,-.3),(9,-.3),(9,9.3),(-9,9.3)],0.,11.,'Calce')
frieze(q,0,5.5,[(9.3,18.,11.),(9.42,18.5,11.5),(9.68,18.5,11.5)],'Calce vecchia')
q.face([(-8.6,.4,9.74),(8.6,.4,9.74),(8.6,10.6,9.74),(-8.6,10.6,9.74)],'Cocciopesto')
for u,v,w_,l in ((0,.22,18.1,.44),(0,10.78,18.1,.44),(-8.83,5.5,.44,10.1),(8.83,5.5,.44,10.1)):
    q.block(u,v,10.05,w_,l,.8,'Calce')
merli(q,(-9.05,.22),(-2.7,.22),4,10.45)
merli(q,(2.7,.22),(9.05,.22),4,10.45)
merli(q,(8.83,.6),(8.83,10.6),5,10.45)
for u0,u1 in ((-9.05,-2.05),(2.05,2.7)):                        # the wall leans out at its foot
    sagoma(q,[(-.6,-.3),(.1,-.3),(.1,2.2),(-.02,2.2)],u0,u1,'Calce vecchia')
sagoma(Telaio(q,9,5.5,0,pi/2),[(-.6,-.3),(.1,-.3),(.1,2.2),(-.02,2.2)],-5.54,5.5,'Calce vecchia')
# The gate, and the bay above it from which to pour things on visitors.
archivolt(q,0,-.2,2.6,1.6,1.6,.46,.26,'Pietra',12)
for s in (-1,1):
    q.block(s*1.81,-.07,1.15,.5,.26,2.9,'Pietra')
    q.block(s*1.83,-.1,2.6,.6,.34,.2,'Pietra')
    q.block(s*1.45,1.5,1.75,.1,1.5,3.5,'Legno')
polygon(q,[(-.24,3.95),(.24,3.95),(.36,4.8),(-.36,4.8)],-.3,.34,'Pietra')
for i in range(4):
    sagoma(q,[(-1.05,7.5),(-1.05,7.86),(.05,7.86),(.05,6.6),(-.25,6.7)][::-1],-2.05+1.24*i,-1.71+1.24*i,'Pietra')
    if i < 3:
        archivolt(q,-1.26+1.24*i,-1.02,7.5,.4,.32,.1,1.,'Pietra',6)
q.block(0,-.55,9.2,4.3,1.12,2.7,'Calce')
frieze(q,0,-.55,[(10.55,4.3,1.12),(10.62,4.6,1.42),(10.8,4.6,1.42)],'Calce vecchia')
merli(q,(-2.2,-.9),(2.2,-.9),2,10.8)
for u in (-1.1,1.1):
    lastra_v(q,u,8.7,.22,.9,'Ombra',-1.14)
polygon(q,[(-.55,6.),(0,5.2),(.55,6.),(.55,6.95),(-.55,6.95)],-.12,.14,'Pietra')                       # a shield without a sign
polygon(q,[(-.36,6.02),(0,5.5),(.36,6.02),(.36,6.8),(-.36,6.8)],-.18,.08,'Calce vecchia')
polygon(q,[(-1.15,10.8),(-.5,10.8)]+[(.5*cos(pi*i/8),12.2+.5*sin(pi*i/8)) for i in range(9)][::-1]+[(.5,10.8),(1.15,10.8),(1.15,12.9),(.7,13.1),(0,13.7),(-.7,13.1),(-1.15,12.9)],-.1,.5,'Calce')       # bell gable
lathe(q,0,.15,[(11.6,.3),(11.68,.3),(11.8,.2),(12.1,.15),(12.2,.04)],'Bronzo',9)
q.block(0,.15,14.05,.09,.09,.8,'Ferro')
q.block(0,.15,14.15,.44,.09,.09,'Ferro')
# The outside stair, carried on an arch.
giro = [(4.2+1.15*cos(pi*i/10),1.9+1.15*sin(pi*i/10)) for i in range(11)]
polygon(q,[(2.3,-.3),(3.05,-.3)]+giro[::-1]+[(5.35,-.3),(10.1,-.3),(10.1,.1),(5.1,4.15),(2.3,4.15)],-2.3,2.3,'Calce')
q.face([(3.05,-.4,-.3),(5.35,-.4,-.3),(5.35,-.4,3.1),(3.05,-.4,3.1)],'Ombra')
q.block(3.7,-1.2,4.24,2.9,2.4,.18,'Pietra')
for i in range(13):
    q.block(5.3+.37*i,-1.16,(4.0-.312*i)/2+.1,.37,2.2,4.0-.312*i+.2,'Pietra')
    if i%3 == 1:
        vaso(q,5.3+.37*i,-2.1,4.2-.312*i)
        VASI.append((q.punto(5.3+.37*i,-2.1,4.56-.312*i),.1,'Scarlet geraniums'))
for u in (2.45,3.7,4.95):
    q.vertical(u,-2.2,4.3,5.3,.035,'Ferro',n=5)
q.tube((2.45,-2.2,5.3),(4.95,-2.2,5.3),.04,'Ferro',n=5)
lastra_v(q,3.7,4.36,1.15,2.3,'Verde persiana',-.04)
for s in (-1,1):
    q.block(3.7+s*.7,-.06,5.5,.24,.16,2.5,'Pietra')
q.block(3.7,-.08,6.8,1.9,.2,.24,'Pietra')
for u in (-7.4,-4.6,6.7):
    finestra(q,u,5.7)
for u in (-7.4,-4.6):
    finestra(q,u,2.6,.8,.9,None)
    for i in range(3):
        q.block(u-.2+.2*i,-.1,3.05,.045,.05,.9,'Ferro')
lato = Telaio(q,9,5.5,0,pi/2)
for u in (-3.3,0,3.3):
    finestra(lato,u,5.7)
ad_arco(lato,3.1,0,1.5,2.7,'Legno',-.62)
# On the roof: a pavilion, chimneys and the washing.
q.block(5.6,7.6,11.2,4.4,4.2,3.,'Calce')
frieze(q,5.6,7.6,[(12.7,4.4,4.2),(12.62,5.2,5.),(12.84,5.2,5.),(14.,.9,.7)],'Coppi della masseria')
finestra(Telaio(q,5.6,5.5,0,0),-.9,10.5,.9,1.4,None)
lastra_v(Telaio(q,5.6,5.5,0,0),1.,9.75,1.,2.1,'Verde persiana',-.04)
finestra(Telaio(q,7.8,7.6,0,pi/2),0,10.6,1.,1.4,None)
for u,v,h in ((-6.4,8.6,1.9),(-.6,9.2,1.6),(-7.6,2.6,1.4)):
    q.block(u,v,9.7+h/2,.9,.7,h,'Calce')
    frieze(q,u,v,[(9.7+h,1.1,.9),(9.84+h,1.1,.9),(10.1+h,.5,.3)],'Coppi della masseria')
    for s in (-1,1):
        q.block(u+s*.22,v-.36,9.4+h,.2,.04,.24,'Ombra')
for u in (-5.4,-1.4):
    q.vertical(u,4.6,9.7,11.8,.05,'Legno',n=5)
stesa(q,(-5.4,4.6,11.7),(-1.4,4.6,11.7),('Bianco','Azzurro','Bianco','Rosa','Giallo','Bianco'),1.2)
# The dovecote tower, with a stork's nest.
frieze(q,-12.2,4.6,[(-.3,7.1,7.1),(3.,5.9,5.9),(8.6,5.8,5.8)],'Calce')
frieze(q,-12.2,4.6,[(8.6,5.8,5.8),(8.66,6.4,6.4),(8.84,6.4,6.4),(8.95,5.8,5.8)],'Pietra')
q.block(-12.2,4.6,11.1,5.8,5.8,4.6,'Calce')
frieze(q,-12.2,4.6,[(13.2,5.8,5.8),(13.4,6.5,6.5),(13.7,6.5,6.5)],'Pietra')
for u,v,a,l in ((-12.2,1.7,6.2,.4),(-12.2,7.5,6.2,.4),(-15.1,4.6,.4,5.4),(-9.3,4.6,.4,5.4)):
    q.block(u,v,14.1,a,l,.8,'Calce')
for a,e in (((-15.3,1.7),(-9.1,1.7)),((-9.3,1.9),(-9.3,7.5)),((-15.1,1.9),(-15.1,7.5))):
    merli(q,a,e,2,14.5,.8,.42)
q.face([(-14.8,2.,13.8),(-9.6,2.,13.8),(-9.6,7.2,13.8),(-14.8,7.2,13.8)],'Cocciopesto')
for f in (Telaio(q,-12.2,1.7,0,0),Telaio(q,-9.3,4.6,0,pi/2),Telaio(q,-15.1,4.6,0,-pi/2)):
    if f.visto():
        for j in range(4):
            f.block(0,-.09,9.36+.95*j,5.2,.2,.09,'Pietra')
            for i in range(9):
                ad_arco(f,-2.3+.575*i,9.42+.95*j,.28,.42,'Ombra',-.02,5)
finestra(Telaio(q,-12.2,1.7,0,0),0,5.4,.9,1.5)
ad_arco(Telaio(q,-12.2,1.7,0,0),0,.1,1.3,2.5,'Verde persiana',-.55)
lathe(q,-14.6,2.2,[(15.2,.5),(15.4,1.1),(15.8,1.3),(15.95,1.),(15.7,.3)],'Paglia scura',11)
for i in range(16):
    a = i*tau/16
    q.tube((-14.6+.9*cos(a),2.2+.9*sin(a),15.45),(-14.6+1.6*cos(a+.4),2.2+1.6*sin(a+.4),15.9),.04,'Legno',n=3)
cicogna(q,-14.8,2.1,15.7,1.1,1.7)
cicogna(q,-14.,2.5,15.7,-1.,1.6,.15)
for i in range(15):                                             # doves on the ledges and on the wall
    u, w_ = (caso.uniform(-14.6,-9.8),caso.choice((9.42,10.37,11.32,12.27))) if i < 9 else (caso.uniform(-8,8.4),11.42)
    v = 1.45 if i < 9 else .22
    e = Telaio(q,u,v,w_,caso.uniform(-1.4,1.4),1.)
    tondo(e,[(-.16,.17,.04,.05),(-.04,.14,.09,.09),(.12,.13,.07,.06),(.3,.12,.03,.015)],caso.choice(('Bianco','Bianco','Grigio chiaro')),6)
    e.tube((0,-.13,.2),(0,-.2,.3),.045,'Bianco',.03,5)
# The long shed with its arches.
voci = []
for c in (20.6,17.4,14.2,11.):
    voci += [(c+1.2,-.3)]+[(c+1.2*cos(pi*i/8),1.9+1.2*sin(pi*i/8)) for i in range(9)]+[(c-1.2,-.3)]
polygon(q,([(8.9,-.3)]+voci[::-1]+[(22.57,-.3),(22.57,4.7),(8.9,4.7)]),3.,.6,'Calce')
q.block(15.8,10.7,2.2,13.7,.6,5.,'Calce')
q.block(22.3,7.,2.2,.6,7.4,5.,'Calce')
q.block(15.6,7.6,2.2,12.6,.1,4.8,'Ombra')
q.face([(9.,3.6,4.66),(9.,7.6,4.66),(22.,7.6,4.66),(22.,3.6,4.66)],'Ombra')
polygon(Telaio(q,22.6,7.,0,pi/2),[(-4.,4.7),(4.,4.7),(0,7.15)],0.,.6,'Calce')
for s in (-1,1):
    e = [(8.95,7.+s*4.6,4.5),(23.1,7.+s*4.6,4.5),(23.1,7.,7.3),(8.95,7.,7.3)]
    lastra(q,e if s < 0 else e[::-1],.2,'Coppi della masseria','Legno')
q.tube((8.95,7.,7.34),(23.1,7.,7.34),.16,'Coppi della masseria',n=6)
for c in (11.,14.2,17.4,20.6):
    archivolt(q,c,2.93,1.9,1.2,1.2,.26,.14,'Pietra',10)
for u,v,w_ in ((10.4,4.6,.35),(11.4,4.8,.35),(10.9,4.7,1.05),(16.9,5.,.35),(17.9,4.9,.35),(17.3,5.,1.05),(17.5,5.1,1.7)):
    q.block(u,v,w_,.95,.6,.66,'Paglia')
for u,v in ((13.8,4.4),(14.7,4.6)):
    lathe(q,u,v,[(0,.34),(.5,.44),(1.,.34)],'Legno',10)
mucchio(q,19.5,21.7,4.,6.2,0.,1.3,'Chicchi')
# The court: its wall, the gate, a well, jars, a cart.
def cinta(q, points, h=1.15, t=.4):
    for i,(p,e) in enumerate(zip(points,points[1:])):
        l, a = hypot(e[0]-p[0],e[1]-p[1]), atan2(e[1]-p[1],e[0]-p[0])
        f = Telaio(q,(p[0]+e[0])/2,(p[1]+e[1])/2,0,a)
        s = t+.08*(i%2)                                         # no two faces in one plane at the corners
        f.block(0,0,h/2-.15,l+t-.08,s,h+.3,'Calce')
        frieze(f,0,0,[(h,l+t+.08,s+.16),(h+.1+.03*(i%2),l+t+.08,s+.16),(h+.24+.03*(i%2),l+t-.18,s-.2)],'Calce vecchia')
cinta(q,[(-14.8,.9),(-14.8,-9.4),(-4.1,-9.4)])
cinta(q,[(.7,-9.4),(8.6,-9.4),(8.6,-6.6)])
for u in (-4.1,.7):
    q.block(u,-9.4,1.2,.8,.8,3.,'Calce')
    frieze(q,u,-9.4,[(2.7,.8,.8),(2.76,1.1,1.1),(2.92,1.1,1.1),(3.05,.6,.6)],'Pietra')
    lathe(q,u,-9.4,[(3.05,.12),(3.2,.3),(3.45,.36),(3.7,.26),(3.82,.05)],'Pietra',10)
lathe(q,-8.8,-4.4,[(-.1,1.),(.9,1.),(.92,1.12),(1.08,1.12),(1.08,.75),(.7,.75)],'Pietra',14,caps=False)
q.face([(-8.8+.78*cos(i*tau/14),-4.4+.78*sin(i*tau/14),.8) for i in range(14)],'Ombra')
archivolt(q,-8.8,-4.45,1.05,.95,1.5,.07,.1,'Ferro',10)
q.vertical(-8.8,-4.4,1.9,2.55,.02,'Ferro',n=4)
lathe(q,-8.8,-4.4,[(1.5,.13),(1.9,.17)],'Lamiera',8)
for u,v,h in ((-6.4,-.9,1.1),(-5.6,-1.1,.9),(-3.2,-.8,1.),(1.9,-3.1,.8)):
    lathe(q,u,v,[(0,.2*h),(.35*h,.38*h),(.72*h,.36*h),(.9*h,.2*h),(h,.26*h)],'Terra vaso',10)
    VASI.append((q.punto(u,v,1.02*h),.12,'Terrace flowers'))
carro = Telaio(q,-1.9,-5.6,0,1.15)
for s in (-1,1):
    ruota(carro,s*.75,0,.62,.1,'Rosso',14)
    trave(carro,(s*.45,-.9,.75),(s*.4,-2.7,.45),.09,.09,'Azzurro')
    carro.block(s*.62,.15,1.,.07,2.2,.36,'Azzurro')
carro.block(0,.15,.8,1.3,2.2,.1,'Legno')
for i in range(6):
    carro.block(-.3+.6*(i%2),-.6+.7*(i//2),1.04,.5,.62,.34,'Legno chiaro')
    mucchio(carro,-.52+.6*(i%2),-.08+.6*(i%2),-.88+.7*(i//2),-.32+.7*(i//2),1.18,.16,caso.choice(('Rosso','Rosso','Arancio','Verde')))
# The pergola and the long table in its shade.
for u in (10.2,13.9,17.6,21.3):
    q.block(u,-4.4,1.4,.42,.42,3.1,'Calce')
    frieze(q,u,-4.4,[(2.9,.42,.42),(2.95,.6,.6),(3.08,.6,.6)],'Pietra')
    trave(q,(u,-5.,3.2),(u,3.,3.35),.14,.18,'Legno')
for v in (-4.4,-2.4,-.4,1.6):
    trave(q,(9.6,v,3.35+.02*v),(21.9,v,3.35+.02*v),.1,.12,'Legno')
q.block(15.6,-2.2,.76,9.,1.15,.07,'Bianco')
for v,s in ((-2.79,-1),(-1.61,1)):
    q.block(15.6,v,.62,9.,.03,.28,'Bianco')
for u in (11.6,14.3,17.,19.6):
    for s in (-1,1):
        trave(q,(u,-2.2+s*.4,0),(u,-2.2+s*.2,.74),.09,.09,'Legno')
for s in (-1,1):
    q.block(15.6,-2.2+s*1.02,.45,8.8,.34,.06,'Legno')
    for u in (11.8,15.6,19.4):
        q.block(u,-2.2+s*1.02,.21,.08,.3,.42,'Legno')
for i in range(13):
    u = 11.7+.65*i
    for s in (-1,1):
        q.vertical(u,-2.2+s*.38,.8,.82,.13,'Azzurro' if (i+s)%3 else 'Giallo',n=8)
    if i%3 == 0:
        lathe(q,u+.3,-2.2,[(.8,.09),(1.,.12),(1.12,.05),(1.18,.07)],'Terra vaso' if i%2 else 'Rosso scuro',8)
    elif i%3 == 1:
        lathe(q,u+.3,-2.2,[(.8,.12),(.86,.24),(.96,.22),(1.02,.06)],caso.choice(('Paglia scura','Legno chiaro')),9)
    else:
        q.block(u+.3,-2.2,.86,.4,.26,.12,caso.choice(('Rosso','Arancio','Rosso')))
for i in range(12):
    s = -1 if i%2 else 1
    if i != 5:
        persona(q,11.95+1.45*(i//2)+.3*(i%2),-2.2+s*1.02,0,0. if s > 0 else pi,1.,'siede',capo='nudo')
persona(q,10.4,-2.2,0,pi/2,1.,'fermo','Bianco',capo='paglia',braccia=1.05)
persona(q,20.9,-2.4,0,-pi/2,1.,'fermo','Rosso',gonna=True,capo='nudo',braccia=1.1)
persona(q,8.4,-3.8,0,1.4,1.,'cammina','Crema',gonna=True,capo='nudo',braccia=1.1)
q.block(8.98,-3.7,1.12,.5,.36,.14,'Paglia scura')
persona(q,-7.4,-5.,0,-1.2,1.,'fermo','Azzurro',capo='paglia',braccia=1.05)
persona(q,-3.4,-7.4,0,.7,1.,'cammina','Bianco',capo='berretto')
persona(q,4.3,-1.2,4.33,-.3,1.,'fermo','Rosa',gonna=True,capo='nudo')
for u,v,t_,m in ((-5.6,-6.6,.4,'Marrone'),(-5.,-7.3,1.9,'Bianco'),(-6.6,-7.,-1.,'Marrone'),(-4.5,-6.2,2.6,'Nero'),(-11.4,-2.8,.2,'Bianco'),(-10.8,-3.5,1.4,'Marrone'),(-10.4,-2.4,-2.,'Marrone')):
    gallina(q,u,v,0,t_,m)
cane(q,2.6,-7.6,0,-.7,1.)
filari = [((10.2,-4.4,3.05),(21.3,-4.4,3.05),18,.32),((10.2,-4.4,3.05),(2.2,-1.1,7.4),13,1.),((21.3,-4.4,3.05),(22.4,2.6,4.3),9,.3),((10.2,.2,3.),(21.3,.2,3.),14,.3)]
for a,e,n,sag in filari:
    luminaria(q,a,e,n,sag,LUCI if sag < 1. else ('Lampadina bianca',))
b.draw('Masseria',0,0,0)
for name,p,watt,to in (('pergola',(13.,-2.2,2.9),15.,None),('tavola',(18.4,-2.2,2.9),15.,None),('corte',(-3.2,-5.4,4.4),22.,None),('pozzo',(-10.6,-3.,3.6),12.,None),('androne',(0,3.4,3.2),8.,None),('torre',(-12.6,-6.,1.),20.,(-12.2,1.7,9.5)),('stalla',(17.4,5.,3.),7.,None)):
    lamp('Masseria • '+name,xyz(*q.punto(*p)),watt,.1,'ffc27a',to and xyz(*q.punto(*to)))
FATTORIA = q

# --- The cathedral -----------------------------------------------------------------------------------------------------------

group('14  •  Cattedrale')
city_bond(surface('Pietra del duomo','eedcb8',.86,texture=('cfb88c',(1.5,1.6,1.2),.016)))
surface('Pietra scolpita','f3e4c4',.82,texture=('d8c295',(2.4,2.4,2.4),.012))
surface('Pietra in ombra','a18a66',.9)
city_pantiles('Coppi','c98c64','8e5438',rib=.09,course=.06)
surface('Portale bronzo','5d5138',.5,.35)
DX, DD, DT, DK = -2.8, -1.5, -radians(41.), .19
b = city_parts()
q = Telaio(b,DX,DD,0.,DT,DK)


def tondo_v(f, u, w, r, m, v=0., n=14):
    f.face([(u+r*cos(i*tau/n),v,w+r*sin(i*tau/n)) for i in range(n)],m)


def arcata(f, u, w0, spring, r, m='Pietra scolpita', oculo=True):
    """One blind arch of the Romanesque storey, with a little rose in it."""
    ad_arco(f,u,w0,2*r,spring-w0+r,'Pietra in ombra' if not oculo else 'Pietra del duomo',-.05,12)
    archivolt(f,u,-.34 if oculo else -.38,spring,r,r,.34,.36,m,12)
    archivolt(f,u,-.2,spring,r-.3,r-.3,.18,.18,m,12)
    if oculo:
        archivolt(f,u,-.22,spring-.5,.52,.52,.2,.2,m,14,0,tau)
        tondo_v(f,u,spring-.5,.53,'Vetro 0',-.09,12)


def lesena(f, u, w0, w1, wide=.62, out=.3, m='Pietra scolpita'):
    f.block(u,-out/2,(w0+w1)/2,wide,out,w1-w0,m)
    f.block(u,-out/2-.04,w0+.2,wide+.22,out+.16,.4,m)
    frieze(f,u,-out/2,[(w1-.5,wide,out),(w1-.12,wide+.34,out+.3),(w1,wide+.34,out+.3)],m)


def cornicione(f, half, w, m='Pietra scolpita', out=.9, passo=.78):
    """The heavy cornice on its row of carved corbels, that ends the old storey."""
    f.block(0,-.12,w-1.05,2*half,.26,.3,m)
    n = int(2*half/passo)
    for i in range(n+1):
        u = -half+.2+(2*half-.4)*i/n
        sagoma(f,[(0,w-.86),(0,w-.16),(-out+.12,w-.16),(-out+.12,w-.36)][::-1],u-.15,u+.15,m)
    frieze(f,0,-out/2,[(w-.16,2*half+.1,out),(w,2*half+.5,out+.42),(w+.22,2*half+.5,out+.42),(w+.34,2*half+.1,out+.05)],m)


# The Romanesque storey, walls first: the front, both aisles, the transept.
q.block(0,18.5,5.2,23.,37.,10.9,'Pietra del duomo')
q.block(0,.6,11.2,23.,1.2,1.3,'Pietra del duomo')
f = Telaio(q,0,0,0,0)
f.block(0,-.2,.5,23.3,.5,1.4,'Pietra scolpita')
for u,r in ((-8.7,1.55),(-4.55,1.75),(4.55,1.75),(8.7,1.55)):
    arcata(f,u,1.2,6.1,r)
arcata(f,0,1.2,6.,2.35,oculo=False)
for u in (-11.1,-6.65,-2.68,2.68,6.65,11.1):
    lesena(f,u,1.2,6.1)
    if abs(u) < 11.:
        f.block(u,-.13,7.6,.5,.2,3.2,'Pietra scolpita')
ad_arco(f,0,-.2,2.7,5.4,'Pietra scolpita',-.12,10)
f.block(0,-.2,2.3,2.05,.12,4.6,'Portale bronzo')
f.block(0,-.24,2.3,.08,.12,4.6,'Ombra')
for s in (-1,1):
    f.block(s*1.24,-.28,2.35,.4,.3,4.7,'Pietra scolpita')
f.block(0,-.34,4.8,3.3,.42,.34,'Pietra scolpita')
archivolt(f,0,-.34,5.1,1.25,1.25,.3,.3,'Pietra scolpita',10)
ad_arco(f,0,4.95,2.3,1.35,'Azzurro',-.16,8)
for i in range(4):
    f.block(0,-1.2+.22*i,.1+.18*i-.35,8.-.8*i,2.4-.44*i,.9,'Pietra chiara')
cornicione(f,11.5,10.5)
# The baroque front above it.
f = Telaio(q,0,.5,0,0)
q.block(0,1.4,16.3,17.,1.8,9.6,'Pietra del duomo')
for u in (-7.9,-4.,4.,7.9):
    f.block(u,-.18,12.1,1.35,.4,1.,'Pietra scolpita')
    lesena(f,u,12.6,19.7,.95,.42)
    f.block(u,-.5,19.2,.4,.12,.7,'Pietra scolpita')
finestrone = Telaio(q,0,.5,0,0)
finestrone.block(0,-.12,15.4,4.3,.26,6.8,'Pietra scolpita')
ad_arco(finestrone,0,12.7,3.1,5.7,'Vetro 2',-.3,12)
archivolt(finestrone,0,-.5,16.85,1.55,1.55,.34,.3,'Pietra scolpita',12)
for s in (-1,1):
    finestrone.block(s*1.72,-.4,14.8,.34,.3,4.3,'Pietra scolpita')
    finestrone.block(s*.52,-.33,15.2,.1,.08,4.9,'Pietra scolpita')
for w in (14.1,15.5,16.9):
    finestrone.block(0,-.34,w,3.1,.08,.1,'Pietra scolpita')
for i in range(12):
    a, e = pi*i/12, pi*(i+1)/12
    finestrone.add([(2.5*cos(t)*r_,v,18.4+.95*sin(t)*r_) for v in (-.75,-.1) for t,r_ in ((a,1.),(e,1.),(e,1.18),(a,1.18))],((0,1,2,3),(7,6,5,4),(0,4,5,1),(3,2,6,7),(1,5,6,2),(4,0,3,7)),'Pietra scolpita')
for u in (-5.95,5.95):                                          # niches with saints
    ad_arco(f,u,13.6,1.7,4.1,'Pietra in ombra',-.03,8)
    archivolt(f,u,-.24,16.9,.86,.86,.24,.24,'Pietra scolpita',8)
    f.block(u,-.3,13.5,2.1,.6,.26,'Pietra scolpita')
    lathe(f,u,-.24,[(13.6,.5),(14.6,.42),(15.6,.5),(16.1,.34),(16.3,.14)],'Pietra scolpita',8,stretch=.6)
    lathe(f,u,-.26,[(16.2,.1),(16.4,.23),(16.7,.24),(16.9,.08)],'Pietra scolpita',7)
frieze(f,0,.4,[(19.7,17.5,1.9),(20.,18.1,2.5),(20.3,18.1,2.5),(20.4,17.5,1.9),(20.9,17.5,1.9),(21.15,18.7,3.1),(21.45,18.7,3.1),(21.6,17.6,2.)],'Pietra scolpita')
curva = [(8.5,21.5),(8.3,22.1),(6.6,22.3),(5.2,22.9),(4.3,24.),(3.5,25.1),(2.,25.9),(0,26.2)]
curva += [(-u,w) for u,w in curva[-2::-1]]
polygon(f,curva,-.05,1.2,'Pietra del duomo')
for (u,w),(e,h) in zip(curva,curva[1:]):
    trave(f,(u,-.15,w+.1),(e,-.15,h+.1),.7,.34,'Pietra scolpita')
archivolt(f,0,-.3,23.5,1.05,.8,.26,.26,'Pietra scolpita',14,0,tau)
tondo_v(f,0,23.5,.95,'Vetro 1',-.12)
def urna(q, u, v, w, h, m='Pietra scolpita'):
    lathe(q,u,v,[(w,.2*h),(w+.12*h,.2*h),(w+.16*h,.08*h),(w+.45*h,.26*h),(w+.62*h,.2*h),(w+.7*h,.1*h),(w+h,.03*h)],m,8)
def croce(q, u, v, w, h, m='Ferro'):
    q.block(u,v,w+h/2,.09*h,.09*h,h,m)
    q.block(u,v,w+.66*h,.52*h,.09*h,.1*h,m)
for u in (-8.,8.):
    urna(f,u,.2,22.1,2.2)
croce(f,0,.3,26.3,2.6)
for s in (-1,1):                                                # the scrolls beside it
    voluta = [(8.4,11.8),(11.3,11.8),(11.3,12.7),(10.5,13.),(9.7,14.),(9.2,15.4),(8.9,17.2),(8.4,17.6)]
    polygon(f,voluta if s > 0 else [(-u,w) for u,w in voluta[::-1]],.1,.9,'Pietra del duomo')
    archivolt(f,s*10.5,.0,12.7,.55,.55,.34,.3,'Pietra scolpita',12,0,tau)
    for (u,w),(e,h) in zip(voluta[2:],voluta[3:]):
        trave(f,(s*u,.1,w+.05),(s*e,.1,h+.05),.5,.24,'Pietra scolpita')
    urna(f,s*11.,.4,11.9,1.9)
# The sides of the nave. Only the one that looks at the camera gets its arches.
for f in (Telaio(q,11.5,18.5,0,pi/2),Telaio(q,-11.5,18.5,0,-pi/2)):
    if not f.visto():
        continue
    f.block(0,-.2,.5,37.2,.5,1.4,'Pietra scolpita')
    for i in range(8):
        arcata(f,-16.1+4.6*i,1.2,6.2,1.7,oculo=i%2 == 0)
    for i in range(9):
        lesena(f,-18.2+4.58*i,1.2,6.2,.56)
        f.block(-18.2+4.58*i,-.13,7.7,.46,.2,3.2,'Pietra scolpita')
    cornicione(f,18.4,10.5)
    ad_arco(f,-6.9,-.2,2.,4.2,'Portale bronzo',-.2,8)
for s in (-1,1):
    q.block(s*10.95,18.8,11.2,.9,35.3,.95,'Pietra del duomo')
    e = [(s*11.7,1.1,11.7),(s*11.7,36.6,11.7),(s*8.4,36.6,13.9),(s*8.4,1.1,13.9)]
    lastra(q,e if s > 0 else e[::-1],.3,'Coppi','Pietra scolpita')
q.block(0,19.2,14.8,16.8,35.4,7.4,'Pietra del duomo')
for f in (Telaio(q,8.4,19.2,0,pi/2),Telaio(q,-8.4,19.2,0,-pi/2)):
    if f.visto():
        for i in range(6):
            u = -13.6+5.2*i
            ad_arco(f,u,14.6,1.9,2.9,'Vetro 1',-.04,8)
            archivolt(f,u,-.22,16.55,.95,.95,.26,.22,'Pietra scolpita',8)
            for t in (-1,1):
                f.block(u+t*1.08,-.12,15.5,.26,.22,2.1,'Pietra scolpita')
            f.block(u,-.16,14.45,2.7,.3,.24,'Pietra scolpita')
            f.block(u+2.6,-.14,16.,.7,.28,4.8,'Pietra scolpita')
frieze(q,0,19.2,[(18.3,16.8,35.4),(18.5,18.,36.4),(18.85,18.,36.4)],'Pietra scolpita')
for s in (-1,1):
    e = [(s*9.2,1.1,18.9),(s*9.2,37.4,18.9),(0,37.4,22.3),(0,1.1,22.3)]
    lastra(q,e if s > 0 else e[::-1],.28,'Coppi','Pietra scolpita')
polygon(q,[(-9.,18.8),(9.,18.8),(0,22.1)],1.2,.4,'Pietra del duomo')
# Transept, crossing and dome.
q.block(0,41.5,9.1,27.6,9.4,18.6,'Pietra del duomo')
frieze(q,0,41.5,[(18.3,27.6,9.4),(18.5,28.8,10.6),(18.9,28.8,10.6)],'Pietra scolpita')
frieze(q,0,41.5,[(18.9,28.6,10.4),(22.,20.4,.5)],'Coppi')
for f in (Telaio(q,13.8,41.5,0,pi/2),Telaio(q,-13.8,41.5,0,-pi/2),Telaio(q,12.6,36.8,0,0),Telaio(q,-12.6,36.8,0,0)):
    if not f.visto():
        continue
    if abs(sin(f.turn-q.turn)) > .5:
        for u in (-4.24,4.24):
            f.block(u,-.2,9.,1.,.44,18.,'Pietra scolpita')
        ad_arco(f,0,12.2,2.6,4.4,'Vetro 1',-.05,10)
        archivolt(f,0,-.3,15.3,1.3,1.3,.36,.3,'Pietra scolpita',10)
        for t in (-1,1):
            f.block(t*1.5,-.16,13.7,.36,.3,3.2,'Pietra scolpita')
        cornicione(f,4.7,10.5)
        for u in (-2.2,2.2):
            arcata(f,u,1.2,6.2,1.7,oculo=False)
q.block(0,41.5,20.6,14.2,11.6,4.4,'Pietra del duomo')
rings(q,[[(r_*cos(pi/8+i*pi/4),41.5+r_*sin(pi/8+i*pi/4),w) for i in range(8)] for w,r_ in ((21.4,7.6),(22.9,7.3),(23.,6.9),(26.9,6.9),(27.1,7.6),(27.5,7.6))],'Pietra scolpita')
for i in range(8):
    a = -pi/2+i*pi/4                                        # eight fronts of the drum
    f = Telaio(q,6.38*cos(a),41.5+6.38*sin(a),0,a+pi/2)
    if f.visto():
        ad_arco(f,0,23.4,1.7,3.1,'Vetro 2',-.05,8)
        archivolt(f,0,-.28,25.65,.85,.85,.24,.24,'Pietra scolpita',8)
        for t in (-1,1):
            f.block(t*.98,-.14,24.5,.24,.24,2.3,'Pietra scolpita')
    a += pi/8
    q.tube((6.9*cos(a),41.5+6.9*sin(a),22.9),(6.9*cos(a),41.5+6.9*sin(a),27.),.42,'Pietra scolpita',n=6)
cupola = [(27.5,7.),(28.6,6.9),(30.,6.4),(31.4,5.4),(32.6,3.9),(33.4,2.2),(33.7,1.4)]
lathe(q,0,41.5,cupola,'Piombo',24)
for i in range(8):
    a = pi/8+i*pi/4
    for (w,r_),(h,t) in zip(cupola,cupola[1:]):
        q.tube((1.01*r_*cos(a),41.5+1.01*r_*sin(a),w),(1.01*t*cos(a),41.5+1.01*t*sin(a),h),.17,'Pietra scolpita',n=4)
lathe(q,0,41.5,[(33.5,1.9),(33.8,1.9),(33.85,1.15),(36.,1.15),(36.05,1.5),(36.3,1.5),(37.2,.8),(37.7,.2),(37.9,.24),(38.1,.05)],'Pietra scolpita',12)
for i in range(8):
    a = i*pi/4-DT
    f = Telaio(q,1.13*cos(a),41.5+1.13*sin(a),0,a+pi/2)
    ad_arco(f,0,34.1,.5,1.6,'Vetro 3',-.03,6)
croce(q,0,41.5,38.,2.2)
# Choir and apse.
q.block(0,51.,7.6,11.6,10.,15.4,'Pietra del duomo')
frieze(q,0,51.,[(15.2,11.6,10.),(15.4,12.6,11.),(15.7,12.6,11.),(15.75,12.4,10.8),(18.6,2.4,10.)],'Coppi')
rings(q,[[(r_*cos(t),56.+r_*sin(t),w) for t in [pi*i/10 for i in range(11)]] for w,r_ in ((-.3,4.8),(12.8,4.8),(13.1,5.4),(13.4,5.4))],'Pietra del duomo')
rings(q,[[(r_*cos(t),55.9+r_*sin(t),w) for t in [pi*i/10 for i in range(11)]] for w,r_ in ((13.4,5.3),(15.8,.4))],'Coppi')
# Its bell tower: two closed storeys, the belfry, and an open octagon under a bulb.
NAVE, q, CT = q, Telaio(q,-16.,33.,0,0.,.95), (0.,0.)
q.block(*CT,12.,8.2,8.2,24.6,'Pietra del duomo')
for w,k in ((12.6,0.),(24.2,.1),(34.2,.25)):
    frieze(q,*CT,[(w-.5,8.2,8.2),(w-.1,8.9+k,8.9+k),(w,9.5+k,9.5+k),(w+.3,9.5+k,9.5+k),(w+.42,8.3,8.3)],'Pietra scolpita')
q.block(*CT,25.2,7.7,7.7,1.6,'Pietra del duomo')
for i in range(4):
    f = Telaio(q,CT[0],CT[1],0,i*pi/2)
    f = Telaio(f,0,-4.1,0,0)
    if f.visto():
        for w0,w1 in ((13.,23.7),):
            for u in (-3.5,3.5):
                lesena(f,u,w0,w1+.3,1.,.34)
        archivolt(f,0,-.26,19.6,1.15,1.15,.34,.28,'Pietra scolpita',10)
        ad_arco(f,0,16.6,2.3,4.15,'Vetro 0',-.05,8)
        for t in (-1,1):
            f.block(t*1.32,-.13,18.1,.34,.28,3.,'Pietra scolpita')
        f.block(0,-.2,16.4,3.6,.44,.32,'Pietra scolpita')
        trave(f,(-1.9,-.3,21.7),(0,-.3,22.6),.5,.24,'Pietra scolpita')
        trave(f,(0,-.3,22.6),(1.9,-.3,21.7),.5,.24,'Pietra scolpita')
    # The belfry stands on four corner piers with an arch between them.
    g_ = Telaio(q,CT[0],CT[1],0,i*pi/2)
    foro = [(1.35*cos(pi*j/10),31.2+1.35*sin(pi*j/10)) for j in range(11)]
    e = 3.85-.04*(i%2)
    polygon(g_,[(-e,26.),(-1.35,26.)]+foro[::-1]+[(1.35,26.),(e,26.),(e,33.9),(-e,33.9)],-3.85-.04*(i%2),.9,'Pietra del duomo')
    if g_.visto():
        f = Telaio(g_,0,-3.85,0,0)
        for u in (-3.2,-2.,2.,3.2):
            lesena(f,u,26.,34.,.62,.34)
        archivolt(f,0,-.24,31.2,1.35,1.35,.3,.26,'Pietra scolpita',10)
        f.block(0,-.1,26.9,2.7,.24,.18,'Pietra scolpita')
        lathe(g_,0,-3.4,[(28.4,.84),(28.56,.8),(29.2,.52),(30.,.42),(30.2,.14)],'Bronzo',12)
        g_.block(0,-3.4,30.4,2.8,.24,.24,'Legno')
        for u in (-.9,-.3,.3,.9):
            f.vertical(u,-.05,26.,26.9,.11,'Pietra scolpita',n=6)
q.block(*CT,34.7,8.,8.,.5,'Pietra scolpita')
for i in range(4):
    g_ = Telaio(q,CT[0],CT[1],0,i*pi/2)
    g_.block(0,-3.95,35.85,6.6,.26,.2,'Pietra scolpita')
    for j in range(11):
        g_.vertical(-3.1+.62*j,-3.95,34.9,35.8,.14,'Pietra scolpita',n=6)
    g_.block(-3.95,-3.95,35.5,.9,.9,1.4,'Pietra scolpita')
    urna(g_,-3.95,-3.95,36.2,2.3)
for i in range(8):
    a = pi/8+i*pi/4
    u, v = CT[0]+2.75*cos(a), CT[1]+2.75*sin(a)
    q.tube((u,v,34.9),(u,v,39.6),.5,'Pietra scolpita',n=8)
    e = Telaio(q,CT[0]+2.55*cos(a+pi/8),CT[1]+2.55*sin(a+pi/8),0,a+pi/8+pi/2)
    archivolt(e,0,-.25,38.4,.66,.66,.55,.5,'Pietra scolpita',6)
    e.block(0,0,39.35,1.86,.6,.5,'Pietra scolpita')
rings(q,[[(CT[0]+r_*cos(pi/8+i*pi/4),CT[1]+r_*sin(pi/8+i*pi/4),w) for i in range(8)] for w,r_ in ((39.4,3.),(39.6,3.7),(39.95,3.7),(40.05,3.))],'Pietra scolpita')
lathe(q,*CT,[(40.,2.9),(40.9,3.15),(41.9,2.9),(42.8,2.),(43.5,1.05),(44.2,.6),(44.4,.62),(44.7,.3)],'Piombo',16)
lathe(q,*CT,[(44.7,.16),(44.9,.42),(45.2,.42),(45.4,.1)],'Oro',10)
croce(q,*CT,45.4,2.1)
q = NAVE
b.draw('Cattedrale',0,0,0)
DUOMO = q
for name,p,to,watt in (('facciata',(-7.,-13.,2.),(0,0,12.),62.),('portale',(5.5,-9.,1.5),(1.5,0,15.),46.),('fianco',(21.,14.,3.),(8.4,16.,10.),46.),('transetto',(23.,36.,8.),(8.,41.5,20.),36.),
                       ('torre',(-14.,10.,24.),(-16.,31.,36.),44.),('torre a destra',(-3.,25.,24.),(-13.,31.,34.),22.),('cella',(-16.,33.,27.),None,5.)):
    lamp('Cattedrale • '+name,xyz(*q.punto(*p)),watt,.3 if to else .15,'ffd39a',to and xyz(*q.punto(*to)))

# --- The town between the fields and the cathedral ---------------------------------------------------------------------------

group('15  •  Case')
MURI = []
for name,tone,shade in (('crema','f5e5c2','dcc69a'),('ocra','ebc688','cda264'),('rosa','eec6ae','d3a389'),('bianco','f9f3e8','e2d8c6'),('giallo','f4dc9f','d8b972'),('salmone','ebb492','cd8d6a'),('grigio','e4ddcf','c6bda9')):
    MURI.append('Intonaco '+name)
    surface(MURI[-1],tone,.88,texture=(shade,(1.7,1.7,.8),.01))
MURI.append('Intonaco bianco')
surface('Guaina','c9c3b8',.9,texture=('aba497',(1.2,1.2,1.2),.008))
surface('Pannello','24344e',.25,.3)
case_ = city_parts()


def scala(d):
    """Scene metres per real metre in the town."""
    return lerp(.19,.155,min(1.,max(0.,(d+9.)/21.)))


def tenda(f, u, w, b, out, tone, v=0., giu=.7):
    """A striped awning."""
    n = max(3,round(b/.45))
    for i in range(n):
        a, e = u-b/2+b*i/n, u-b/2+b*(i+1)/n
        m = tone if i%2 == 0 else 'Bianco'
        f.face([(a,v-out,w-giu),(e,v-out,w-giu),(e,v,w),(a,v,w)],m)
        f.face([(a,v-out,w-giu-.28),(e,v-out,w-giu-.28),(e,v-out,w-giu),(a,v-out,w-giu)],m)


def balcone(f, u, w, b, out=.95, m='Pietra chiara', fine=True):
    f.block(u,-out/2,w,b,out,.16,m)
    f.block(u,-out+.04,w+1.05,b,.06,.07,'Ferro')
    for s in (-1,1):
        f.block(u+s*(b/2-.03),-out/2,w+1.05,.06,out,.07,'Ferro')
    n = max(3,round(b/(.3 if fine else .5)))
    for i in range(n+1):
        a = u-b/2+.03+(b-.06)*i/n
        f.face([(a-.025,-out+.02,w+.08),(a+.025,-out+.02,w+.08),(a+.025,-out+.02,w+1.02),(a-.025,-out+.02,w+1.02)],'Ferro')


def casa(x, d, turn, w, l, piani, muro=None, tetto=None, bottega=.4, fino=None, cose=None, alza=None):
    """A town house of w x l scene metres with its fronts to the street. Plaster, shutters, balconies; a lived-in flat roof or tiles."""
    k = scala(d)
    q = Telaio(case_,x,d,0.,turn,k)
    W, L, H = w/k, l/k, 3.5*piani+.5+(caso.uniform(-.3,.3) if alza is None else alza)
    fino = d < -5. if fino is None else fino
    muro, tetto = muro or caso.choice(MURI), tetto or caso.choice(('piano','piano','piano','tegole'))
    orlo, pers = 'Intonaco grigio' if muro == 'Intonaco bianco' else 'Pietra chiara', caso.choice(('Verde persiana','Persiana grigia','Persiana marrone','Persiana azzurra','Verde persiana'))
    nobile = caso.random() < .6
    q.block(0,0,H/2-.25,W,L,H+.5,muro)
    for f,a,g in ((Telaio(q,0,-L/2,0,0),W,0.),(Telaio(q,W/2,0,0,pi/2),L,.04),(Telaio(q,-W/2,0,0,-pi/2),L,.04)):
        if not f.visto():
            continue
        n = max(1,round(a/3.2))
        passo = a/n
        f.block(0,-.05,.35-g,a+.2,.16,1.1,orlo)                 # g keeps the bands of two fronts out of one plane where they meet
        f.block(0,-.06,3.75-g,a+.24,.2,.26,orlo)
        f.block(0,-.2,H-.2-g,a+.7,.6,.36,orlo)
        for p in range(piani):
            for j in range(n):
                u, w0 = (j+.5-n/2)*passo, 3.5*p
                if p == 0:
                    s = caso.random()
                    if s < bottega:
                        lastra_v(f,u,.1,2.3,2.7,orlo,-.15)
                        lastra_v(f,u,.15,1.95,2.45,caso.choice(('Vetro 2','Vetro 3','Vetro 3')),-.19)
                        if fino and caso.random() < .75:
                            tenda(f,u,3.2,2.6,1.5,caso.choice(('Rosso','Verde','Azzurro','Arancio','Giallo')),-.16)
                    elif s < .72:
                        lastra_v(f,u,.0,1.7,2.9,orlo,-.15)
                        (ad_arco if caso.random() < .5 else lastra_v)(f,u,.0,1.2,2.6,caso.choice(('Legno','Verde scuro','Marrone','Grigio')),-.19)
                    else:
                        lastra_v(f,u,1.1,1.3,1.6,orlo,-.04)
                        lastra_v(f,u,1.25,.95,1.3,vetro(),-.08)
                    continue
                aperto = p == 1 and nobile or caso.random() < .28
                h, b, z = (2.35,1.1,w0+.6) if aperto else (1.6,1.05,w0+1.35)
                lastra_v(f,u,z-.16,b+.4,h+.36,orlo,-.03)
                lastra_v(f,u,z,b,h,vetro(),-.07)
                if caso.random() < .2:                          # shutters half closed
                    lastra_v(f,u-b/4,z,b/2-.02,h,pers,-.11)
                    lastra_v(f,u+b*.78,z,b/2,h,pers,-.11)
                else:
                    for s in (-1,1):
                        lastra_v(f,u+s*b*.78,z,b/2,h,pers,-.11)
                if aperto:
                    balcone(f,u,w0+.48,min(passo-.3,b+1.3),fine=fino)
                    if fino and caso.random() < .4:
                        VASI.append((f.punto(u+caso.uniform(-.6,.6),-.8,w0+1.3),.075,'Scarlet geraniums'))
                    elif fino and caso.random() < .3:
                        stesa(f,(u-1.,-1.,w0+1.5),(u+1.,-1.,w0+1.5),[caso.choice(('Bianco','Azzurro','Rosa','Giallo','Bianco')) for _ in range(3)],.8)
                elif fino:
                    f.block(u,-.1,z-.12,b+.5,.24,.12,orlo)
    if tetto == 'tegole':
        s = min(W,L)
        frieze(q,0,0,[(H-.06,W+.9,L+.9),(H+.12,W+1.,L+1.),(H+.2+.2*s,max(.3,W-.95*L),max(.3,L-.95*W))],'Coppi')
        u, v = caso.uniform(-.25,.25)*W, caso.uniform(-.2,.2)*L
        q.block(u,v,H+.16*s,.8,.6,.2*s+1.6,muro)
        frieze(q,u,v,[(H+.26*s+.8,1.,.8),(H+.26*s+.95,1.,.8),(H+.26*s+1.15,.4,.3)],'Coppi')
        return q
    for u,v,a,e in ((0,-L/2+.15,W,.3),(0,L/2-.15,W,.3),(-W/2+.15,0,.3,L-.6),(W/2-.15,0,.3,L-.6)):
        q.block(u,v,H+.43,a,e,.86,muro)
    g_ = [(-W/2+.3,-L/2+.3,H+.05),(W/2-.3,-L/2+.3,H+.05),(W/2-.3,L/2-.3,H+.05),(-W/2+.3,L/2-.3,H+.05)]
    q.face(g_,caso.choice(('Cocciopesto','Guaina','Cocciopesto','Intonaco grigio')))
    posti = [(-.27,.2),(.25,.24),(-.2,-.2),(.24,-.18)]
    caso.shuffle(posti)
    for (u,v),cosa in zip(posti,cose or caso.choice((('torrino','cisterna','panni'),('torrino','sole','cisterna'),('cisterna','panni','antenna'),('torrino','vasi','ombra'),('cisterna','cisterna','antenna'),('torrino','panni','vasi')))):
        u, v = u*W, v*L
        if cosa == 'torrino':
            q.block(u,v,H+1.3,2.6,2.8,2.6,muro)
            frieze(q,u,v,[(H+2.6,2.9,3.1),(H+2.8,2.9,3.1)],orlo)
            lastra_v(Telaio(q,u,v-1.4,0,0),.4,H+.05,.9,2.,'Persiana grigia',-.04)
        elif cosa == 'cisterna':
            if caso.random() < .5:
                q.vertical(u,v,H+.3,H+1.7,.62,caso.choice(('Bianco','Grigio chiaro','Azzurro')),n=10)
                q.vertical(u,v,H+1.7,H+1.95,.62,'Grigio chiaro',.2,10)
            else:
                q.tube((u-.8,v,H+.95),(u+.8,v,H+.95),.55,caso.choice(('Grigio chiaro','Lamiera')),n=10)
                for s in (-.5,.5):
                    q.block(u+s,v,H+.25,.12,.9,.5,'Ferro')
        elif cosa == 'panni':
            for s in (-1,1):
                q.vertical(u+1.6*s,v,H,H+2.2,.05,'Ferro',n=4)
            stesa(q,(u-1.6,v,H+2.1),(u+1.6,v,H+2.1),[caso.choice(('Bianco','Azzurro','Rosa','Giallo','Bianco','Rosso')) for _ in range(5)],1.2)
        elif cosa == 'sole':
            for s in (-.95,.95):
                q.face([(u+s-.8,v-.7,H+.3),(u+s+.8,v-.7,H+.3),(u+s+.8,v+.7,H+1.2),(u+s-.8,v+.7,H+1.2)],'Pannello')
                q.block(u+s,v+.66,H+.6,1.5,.06,1.1,'Lamiera')
        elif cosa == 'antenna':
            q.vertical(u,v,H,H+3.2,.04,'Ferro',n=3)
            for i in range(4):
                q.block(u,v,H+2.4+.24*i,1.2-.2*i,.04,.04,'Ferro')
        elif cosa == 'vasi':
            for i in range(3):
                vaso(q,u-.7+.7*i,v,H+.05,.26,.4)
                VASI.append((q.punto(u-.7+.7*i,v,H+.5),.08,caso.choice(('Terrace flowers','Clipped hedges'))))
        elif cosa == 'ombra':
            for s in (-1,1):
                for t in (-1,1):
                    q.vertical(u+1.4*s,v+1.1*t,H,H+2.3,.05,'Legno',n=4)
            q.face([(u-1.6,v-1.3,H+2.25),(u+1.6,v-1.3,H+2.25),(u+1.6,v+1.3,H+2.4),(u-1.6,v+1.3,H+2.4)],caso.choice(('Tela','Arancio','Verde','Tela')))
    return q


def lampioncino(x, d, h=.95, luce_=True):
    """A street lamp of the town: a post, two arms, warm globes."""
    q = Telaio(vita,x,d,0.,-.5,1.)
    lathe(q,0,0,[(0,.045),(.06*h,.045),(.08*h,.02),(.8*h,.013)],'Ferro',6)
    for s in (-1,1):
        q.tube((0,0,.78*h),(s*.13,0,.84*h),.01,'Ferro',n=4)
        lathe(q,s*.13,0,[(.84*h,.02),(.87*h,.05),(.93*h,.05),(.96*h,.02)],'Lampione',7)


def auto(x, d, turn, tone, k=.19):
    q = Telaio(case_,x,d,.012,turn,k)
    sagoma(q,[(-2.,.3),(2.,.3),(2.05,.75),(1.7,.92),(-1.1,.88),(-2.05,.68)],-.85,.85,tone)
    sagoma(q,[(-1.05,.86),(1.6,.9),(1.1,1.44),(-.35,1.44)],-.72,.72,'Vetro 1')
    sagoma(q,[(-.4,1.42),(1.12,1.42),(1.05,1.5),(-.3,1.5)],-.7,.7,tone)
    for s in (-1,1):
        for v in (-1.25,1.25):
            q.tube((s*.72,v,.32),(s*.9,v,.32),.32,'Gomma',n=10)
            q.tube((s*.74,v,.32),(s*.92,v,.32),.17,'Grigio chiaro',n=8)
        q.block(s*.6,-2.03,.62,.32,.08,.14,'Faro')
        q.block(s*.62,2.04,.7,.3,.06,.14,'Lampadina rossa')


# Room for what stands apart, then houses on a grid that follows the cathedral.
VIA = Linea([(-6.5,-11.4),(-5.9,-9.6),(-5.3,-6.6),(-4.9,-3.4)])
plots.reserve(*DUOMO.punto(-2.6,24.)[:2],.19*36.,.19*82.,DT,fixed=True)
plots.reserve(*VIA.at(3.6)[:2],2.5,8.,-.2,fixed=True)
plots.reserve(8.6,-5.,8.6,9.6,0.,fixed=True)                # the square with its fountain and the park gate
plots.reserve(12.,4.,12.,11.4,0.,fixed=True)                 # park
plots.reserve(12.6,-4.6,5.6,4.6,-.62,fixed=True)
plots.reserve(25.,14.8,42.,8.2,0.,fixed=True)                # railway
plots.reserve(0.,-10.7,80.,1.5,0.,fixed=True)                # the road along the edge of the town
plots.reserve(-10.4,1.6,7.2,2.6,-.12,fixed=True)             # the chapels of the Croci
plots.reserve(-7.7,-1.9,2.2,2.2,0.,fixed=True)               # the bandstand
x, passo_ = -23., False
while x < 23.:                                                  # terraces along the road
    w = caso.uniform(1.45,2.2)
    l = caso.uniform(1.7,2.1)
    p = caso.choice((1,2,2,2,3)) if not -4. < x < 4.6 else caso.choice((1,1,2))
    d = -8.95+(.035 if passo_ else -.035)
    if plots.reserve(x+w/2,d,w-.02,l,-.07):
        casa(x+w/2,d,-.07,w-.02,l,p,bottega=.5,alza=.3*passo_)
        x, passo_ = x+w, not passo_
    else:
        x += .25
c, s = cos(DT), sin(DT)
for i in range(-7,9):
    for j in range(-6,8):
        for a in range(3):
            for e in range(2):
                w, l = caso.uniform(1.6,2.),caso.uniform(1.75,2.)
                u, v = 6.6*i+1.9*(a-1)+caso.uniform(-.05,.05), 5.4*j+2.02*(e-.5)
                x, d = -2.8+u*c-v*s, 1.5+u*s+v*c
                if abs(x) > lens.reach(d)+.6 or not -8.2 < d < 11.6:
                    continue
                if plots.reserve(x,d,w,l,DT):
                    casa(x,d,DT+caso.uniform(-.03,.03),w,l,caso.choice((1,1,2,2)) if -4. < x < 6. and d < -3. else caso.choice((2,2,3,3,4)))

# The street with the festival lights: white lattice arches full of coloured bulbs, a bandstand at its end.
group('16  •  Festa')
luci = city_parts()


def bulbo(q, u, v, w, m, r=.034):
    q.add([(u+r,v,w),(u-r,v,w),(u,v+r,w),(u,v-r,w),(u,v,w+r),(u,v,w-r)],((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)),m)


def arco_di_luci(x, d, turn, half=1.02, spring=1.05, seed=0):
    """One arch of the feast: two lattice posts, a double bow with rosettes, a crown on top. Scene metres."""
    q = Telaio(luci,x,d,0.,turn,1.)
    r = Random(seed)
    def stecca(a, e, m='Bianco'):
        q.tube((a[0],0,a[1]),(e[0],0,e[1]),.011,m,n=4)
    def fila(points, tones, step=.085):
        run, i = 0., 0
        for a,e in zip(points,points[1:]):
            l = hypot(e[0]-a[0],e[1]-a[1])
            while run < l:
                t = run/l
                bulbo(q,lerp(a[0],e[0],t),-.03,lerp(a[1],e[1],t),tones[i%len(tones)])
                run, i = run+step, i+1
            run -= l
    bianca, rossa, verde, azzurra, gialla = LUCI
    for s in (-1,1):
        for o in (0.,.17):
            stecca((s*(half+o),0),(s*(half+o),spring+.24))
            fila([(s*(half+o),.12),(s*(half+o),spring+.2)],(bianca,gialla))
        for i in range(6):
            stecca((s*half,.05+.2*i),(s*(half+.17),.2+.2*i))
            fila([(s*(half+.085),.14+.2*i),(s*(half+.085),.15+.2*i)],((rossa,verde,azzurra)[(i+seed)%3],),1.)
        stecca((s*(half+.085),spring+.2),(s*(half+.085),spring+.62))
        fila([(s*(half+.085),spring+.28),(s*(half+.085),spring+.62)],(gialla,rossa),.07)
    bow = lambda k: [(k*cos(pi*i/24),spring+k*sin(pi*i/24)) for i in range(25)]
    for k,tones in ((half,(bianca,)),(half+.17,(rossa,gialla)),(half+.34,(azzurra,bianca))):
        line = bow(k)
        for a,e in zip(line[::2],line[2::2]):
            stecca(a,e)
        fila(line,tones,.075)
    for i in range(13):                                         # rosettes and struts between the bows, a scalloped hem below
        a = pi*(i+.5)/13
        for k,s_,tone in ((.085,.045,(rossa,verde,gialla)[i%3]),(.255,.05,(verde,gialla,rossa)[i%3])):
            for t in range(7):
                e = t*tau/7
                bulbo(q,(half+k)*cos(a)+s_*cos(e),-.03,spring+(half+k)*sin(a)+s_*sin(e),tone,.022)
            bulbo(q,(half+k)*cos(a),-.03,spring+(half+k)*sin(a),bianca,.026)
        stecca((half*cos(a+pi/26),spring+half*sin(a+pi/26)),((half+.34)*cos(a+pi/26),spring+(half+.34)*sin(a+pi/26)))
        for t in range(1,6):
            e = a+pi/13*(t/6-.5)
            k = half-.13*sin(pi*t/6)
            bulbo(q,k*cos(e),-.03,spring+k*sin(e),(azzurra,verde)[i%2],.024)
    top = spring+half+.34
    for i,h in ((-2,.2),(-1,.34),(0,.56),(1,.34),(2,.2)):       # the crest, leaves about a star
        x0, x1 = .15*i, .26*i
        z0 = spring+sqrt((half+.34)**2-x0*x0)
        stecca((x0,z0),(x1,z0+h))
        fila([(x0,z0+.05),(x1,z0+h)],((rossa,bianca,verde,gialla)[i%4],),.07)
        for s in (-1,1):
            fila([(x0,z0+.04),((x0+x1)/2+s*.07,z0+.55*h),(x1,z0+h)],((verde,gialla)[i%2],),.075)
    for t in range(8):
        e = t*tau/8
        fila([(.03*cos(e),top+.62+.03*sin(e)),(.13*cos(e),top+.62+.13*sin(e))],(gialla,),.05)
    for s in (-1,1):
        q.block(s*(half+.085),0,.03,.3,.24,.08,'Bianco')


arco_di_luci(-5.35,-9.3,-.05,1.08,1.1,1)
q = Telaio(luci,-7.7,-1.9,0.,-.6,1.)                           # the bandstand
rings(q,[[(r_*cos(pi/8+i*pi/4),r_*sin(pi/8+i*pi/4),w) for i in range(8)] for w,r_ in ((-.05,.8),(.2,.8),(.22,.84),(.26,.84))],'Bianco')
for i in range(8):
    a = pi/8+i*pi/4
    q.tube((.76*cos(a),.76*sin(a),.26),(.76*cos(a),.76*sin(a),1.),.022,'Bianco',n=6)
    for t in range(9):
        bulbo(q,.79*cos(a),.79*sin(a),.3+.08*t,LUCI[(t+i)%5],.022)
    for t in range(12):
        e = a+pi/4*t/12
        bulbo(q,.83*cos(e),.83*sin(e),1.05,LUCI[t%2*4],.022)
    for (r0,w0),(r1,w1) in zip(((.82,1.08),(.72,1.26),(.42,1.42),(.1,1.5)),((.72,1.26),(.42,1.42),(.1,1.5),(.06,1.62))):
        for t in range(3):
            p = lerp(r0,r1,t/3)
            bulbo(q,(p+.02)*cos(a),(p+.02)*sin(a),lerp(w0,w1,t/3)+.02,LUCI[(t+i)%5],.022)
rings(q,[[(r_*cos(pi/8+i*pi/4),r_*sin(pi/8+i*pi/4),w) for i in range(8)] for w,r_ in ((1.,.82),(1.08,.82),(1.26,.72),(1.42,.42),(1.5,.1),(1.62,.04))],'Azzurro')
luci.draw('Luminarie',0,0,0)
for i,s in enumerate((1.6,4.4)):
    x, d, _ = VIA.at(s)
    lamp('Festa • luce %d'%i,xyz(x,d-.2,1.7),26.,.3,'ffb46a')
lamp('Festa • palco',xyz(-7.7,-2.1,.85),9.,.2,'ffc27a')

# --- The square with the fountain, the park gate, the palace, the chapels and the station ------------------------------------

group('17  •  Piazza e stazione')
p_ = city_parts()
FX, FD = 6.7, -6.1
q = Telaio(p_,FX,FD,0.,0.,1.)                                  # the round fountain, its water at rest
lathe(q,0,0,[(-.05,1.62),(.05,1.62),(.05,1.5)],'Pietra chiara',40)
rings(q,[[(r_*cos(i*tau/40),r_*sin(i*tau/40),w) for i in range(40)] for w,r_ in ((0.,1.34),(.17,1.34),(.17,1.42),(.23,1.42),(.23,1.2),(.09,1.2))],'Pietra scolpita',False)
q.face([(1.21*cos(i*tau/40),1.21*sin(i*tau/40),.14) for i in range(40)],'Acqua ferma')
lathe(q,0,0,[(.0,.34),(.22,.34),(.26,.2),(.46,.13),(.5,.3),(.56,.46),(.6,.46),(.57,.4)],'Pietra scolpita',18,caps=False)
q.face([(.41*cos(i*tau/18),.41*sin(i*tau/18),.575) for i in range(18)],'Acqua ferma')
lathe(q,0,0,[(.5,.09),(.74,.07),(.77,.17),(.82,.2),(.84,.1),(.98,.03)],'Pietra scolpita',12)
for i in range(8):
    a = i*tau/8
    q.tube((1.31*cos(a),1.31*sin(a),.23),(1.31*cos(a),1.31*sin(a),.34),.06,'Pietra scolpita',.02,8)


def pronao(x, d, turn, k):
    """The gate of the park: two rows of Doric columns between end blocks, under a high attic. Real metres."""
    q = Telaio(p_,x,d,0.,turn,k)
    for i in range(3):
        q.block(0,3.,.14+.2*i-.2,31.4-.8*i,8.4-.8*i,.6,'Pietra chiara')
    for s in (-1,1):
        q.block(s*13.,3.,3.6,3.6,6.,6.2,'Calce')
        for f in (Telaio(q,s*13.,0,0,0),Telaio(q,s*13.+1.8,3.,0,pi/2)):
            f.block(0,-.1,.8,3.9,.3,.9,'Pietra chiara')
            ad_arco(f,0,1.1,1.6,4.2,'Pietra in ombra',-.05,10)
            archivolt(f,0,-.2,4.5,.8,.8,.24,.2,'Pietra scolpita',10)
            for t in (-1,1):
                f.block(t*1.45,-.13,3.72,.5,.4,5.86,'Pietra scolpita')
    for j in range(8):
        u = -9.45+2.7*j
        for v in (.7,5.3):
            lathe(q,u,v,[(.55,.56),(.62,.5),(3.,.47),(5.9,.39),(5.95,.5),(6.2,.62),(6.24,.66),(6.5,.66)],'Calce',14)
    frieze(q,0,3.,[(6.5,29.8,6.4),(7.1,29.8,6.4),(7.12,29.9,6.5),(7.9,29.9,6.5),(8.,30.8,7.4),(8.25,30.8,7.4),(8.3,29.4,6.),(8.4,29.4,6.)],'Calce')
    for i in range(33):
        q.block(-14.4+.9*i,-.32,7.5,.34,.12,.7,'Pietra scolpita')
    frieze(q,0,3.,[(8.3,23.,5.2),(10.,23.,5.2),(10.1,23.8,6.),(10.35,23.8,6.),(10.5,22.6,4.8)],'Calce')
    q.block(0,.36,9.2,20.6,.1,1.2,'Pietra scolpita')                                                          # the attic keeps no letters
    for u in (-13.,13.):
        frieze(q,u,3.,[(8.3,3.6,4.9),(9.1,3.6,4.9),(9.3,2.,3.)],'Calce')
        urna(q,u,3.,9.3,2.4,'Calce')
    return q


def palazzo(x, d, turn, k, w=27., l=12.):
    """A pale palace over an arcade."""
    q = Telaio(p_,x,d,0.,turn,k)
    q.block(0,l/2+1.4,3.,w,l-2.8,6.6,'Ombra')
    q.block(0,l/2,10.6,w,l,9.6,'Intonaco crema')
    n = 8
    passo = w/n
    for f,a,m in ((Telaio(q,0,0,0,0),w,n),(Telaio(q,w/2+.03,l/2,.03,pi/2),l,4),(Telaio(q,-w/2-.03,l/2,.03,-pi/2),l,4)):
        if not f.visto():
            continue
        t = a/m
        punti = []
        for j in range(m):
            c_ = -a/2+(j+.5)*t
            r_ = .34*t
            punti += [(c_-r_,-.3)]+[(c_-r_*cos(pi*i/10),3.4+r_*sin(pi*i/10)) for i in range(11)]+[(c_+r_,-.3)]
            archivolt(f,c_,-.12,3.4,r_,r_,.26,.16,'Pietra scolpita',10)
        polygon(f,[(-a/2,-.3)]+punti+[(a/2,-.3),(a/2,5.9),(-a/2,5.9)],0.,.8,'Pietra chiara')
        frieze(f,0,-.2,[(5.7,a+.3,.5),(5.85,a+.8,.9),(6.1,a+.8,.9)],'Pietra scolpita')
        for p in (0,1):
            for j in range(m):
                u = -a/2+(j+.5)*t
                finestra(f,u,7.+4.3*p,1.2,2.5 if p == 0 else 2.,'Persiana grigia','Pietra scolpita')
                if p == 0:
                    trave(f,(u-1.1,-.15,9.95),(u,-.15,10.5),.4,.2,'Pietra scolpita')
                    trave(f,(u,-.15,10.5),(u+1.1,-.15,9.95),.4,.2,'Pietra scolpita')
                    balcone(f,u,6.7,2.3)
        for j in range(m+1):
            f.block(-a/2+j*t+(.3 if j == 0 else -.3 if j == m else 0),-.1,10.6,.6,.26,9.,'Pietra chiara')
        frieze(f,0,-.3,[(15.,a+.3,.7),(15.3,a+1.4,1.5),(15.7,a+1.4,1.5)],'Pietra scolpita')
    for u,v,a,e in ((0,.2,w,.4),(0,l-.2,w,.4),(-w/2+.2,l/2,.4,l-.8),(w/2-.2,l/2,.4,l-.8)):
        q.block(u,v,15.9,a,e,1.4,'Intonaco crema')
    q.face([(-w/2+.4,.4,15.6),(w/2-.4,.4,15.6),(w/2-.4,l-.4,15.6),(-w/2+.4,l-.4,15.6)],'Guaina')
    q.block(-4.,7.,17.,6.,4.,3.,'Intonaco crema')
    frieze(q,-4.,7.,[(18.5,6.6,4.6),(18.8,6.6,4.6),(20.,1.8,.4)],'Coppi')
    return q


def cappelle(x, d, turn, k):
    """The chapels of the Way of the Cross: five small domes in a row before a plain church."""
    q = Telaio(p_,x,d,0.,turn,k)
    for i in range(5):
        u = -14.+6.1*i
        q.block(u,2.6,2.3,4.8,5.2,5.2,'Calce')
        frieze(q,u,2.6,[(4.6,4.8,5.2),(4.75,5.4,5.8),(5.05,5.4,5.8)],'Pietra scolpita')
        f = Telaio(q,u,0,0,0)
        ad_arco(f,0,.0,1.9,3.5,'Ombra',-.04,8)
        archivolt(f,0,-.2,2.55,.95,.95,.3,.2,'Pietra scolpita',8)
        for s in (-1,1):
            f.block(s*2.05,-.12,2.2,.5,.26,4.6,'Pietra scolpita')
        trave(f,(-2.5,-.1,5.),(0,-.1,6.3),.6,.24,'Pietra scolpita')
        trave(f,(0,-.1,6.3),(2.5,-.1,5.),.6,.24,'Pietra scolpita')
        polygon(f,[(-2.4,5.),(2.4,5.),(0,6.2)],0.,.4,'Calce')
        lathe(q,u,2.9,[(5.,2.15),(6.,2.15),(6.1,2.35),(6.3,2.35),(6.35,2.1),(7.2,1.85),(7.9,1.3),(8.3,.6),(8.4,.34),(9.1,.34),(9.2,.5),(9.6,.1)],'Calce',14)
        croce(q,u,2.9,9.5,1.3)
    q.block(18.6,4.,4.2,9.,12.,9.,'Intonaco crema')
    f = Telaio(q,18.6,-2.,0,0)
    for u in (-4.,4.):
        f.block(u,-.14,4.3,.9,.3,8.6,'Pietra scolpita')
    lastra_v(f,0,0,2.,3.8,'Legno',-.05)
    f.block(0,-.12,4.1,3.,.3,.4,'Pietra scolpita')
    ad_arco(f,0,5.2,1.8,2.6,'Vetro 2',-.05,8)
    frieze(q,18.6,4.,[(8.5,9.,12.),(8.65,9.9,12.9),(8.95,9.9,12.9)],'Pietra scolpita')
    curva = [(4.6,8.9),(4.2,9.5),(2.9,9.9),(2.,11.),(0,11.8)]
    polygon(f,curva+[(-u,w) for u,w in curva[-2::-1]],-.05,.6,'Intonaco crema')
    frieze(q,18.6,4.4,[(8.95,9.6,12.),(11.2,.3,9.)],'Coppi')
    q.block(22.,9.,7.,2.6,2.6,14.,'Intonaco crema')
    frieze(q,22.,9.,[(13.8,2.6,2.6),(14.,3.2,3.2),(14.3,3.2,3.2),(15.6,.2,.2)],'Coppi')
    for f in (Telaio(q,22.,7.7,0,0),Telaio(q,23.3,9.,0,pi/2)):
        ad_arco(f,0,10.4,1.1,2.4,'Ombra',-.04,8)


def treno(x, d, z, turn, k, vagoni, fascia, testa='Bianco'):
    """A plain regional train; the first car carries the cab at its left end."""
    q = Telaio(p_,x,d,z,turn,k)
    lungo = 24.
    for i in range(vagoni):
        u0 = i*(lungo+.7)
        prof = [(-1.4,.9),(1.4,.9),(1.45,2.4),(1.3,3.7),(.8,4.1),(-.8,4.1),(-1.3,3.7),(-1.45,2.4)]
        a, e = u0+(1.6 if i == 0 else 0), u0+lungo-(1.6 if i == vagoni-1 else 0)
        sagoma(q,prof,a,e,testa)
        for ok,o,p in ((i == 0,a,u0),(i == vagoni-1,e,u0+lungo)):
            if ok:
                small = [(.72*v,.9+.62*(w-.9)) for v,w in prof]
                rings_ = [[(o,v,w) for v,w in prof],[(p,v,w) for v,w in small]]
                n = len(prof)
                sign = 1 if p > o else -1
                q.add(rings_[0]+rings_[1],[((j,(j+1)%n,(j+1)%n+n,j+n) if sign > 0 else (j+n,(j+1)%n+n,(j+1)%n,j)) for j in range(n)]+[tuple(range(n,2*n)) if sign > 0 else tuple(reversed(range(n,2*n)))],fascia)
                q.block(p-.75*sign,-1.1,2.7,1.2,.4,.7,'Nero')
                q.block(p-.1*sign,-.7,1.6,.3,.3,.24,'Faro')
        q.block((a+e)/2,-1.47,1.45,e-a,.08,.8,fascia)
        q.block((a+e)/2,-1.42,2.85,e-a-1.,.1,.85,'Vetro 2')
        for u in (u0+6.,u0+18.):
            q.block(u,-1.5,2.3,1.5,.1,2.4,'Grigio chiaro')
        for t in (.12,.5,.88):
            q.block(u0+.1+lungo*t,0,4.2,3.,1.8,.3,'Grigio chiaro')
        for t in (.14,.86):
            q.block(u0+lungo*t,0,.55,3.6,2.4,.8,'Ferro')


def stazione(x, d, turn, k):
    """A long, pale station with a high middle and roofs over its platforms."""
    q = Telaio(p_,x,d,-.02,turn,k)
    for u,w,l,h,m in ((-27.,34.,12.,8.6,'Intonaco crema'),(27.,34.,12.,8.6,'Intonaco crema'),(0,20.,14.,12.4,'Pietra chiara')):
        q.block(u,l/2-(1. if w == 20. else 0.),h/2-.3,w,l,h+.6,m)
        v0 = -1. if w == 20. else 0.
        frieze(q,u,l/2+v0,[(h-.2,w+.2,l+.2),(h,w+1.2,l+1.2),(h+.4,w+1.2,l+1.2)],'Pietra scolpita')
        q.block(u,v0-.05,.5,w+.2,.2,1.4,'Pietra scolpita')
    f = Telaio(q,0,-1.,0,0)
    for j in range(5):
        u = -7.2+3.6*j
        lastra_v(f,u,.4,2.4,9.4,'Vetro 2',-.05)
        for t in (2.8,5.2,7.6):
            f.block(u,-.1,t,2.4,.1,.14,'Bianco')
        f.block(u+1.8,-.18,5.2,.7,.4,10.,'Pietra scolpita')
    f.block(0,-2.4,3.9,19.,4.4,.3,'Bianco')
    for u in (-8.6,-2.9,2.9,8.6):
        f.vertical(u,-4.2,0,3.8,.12,'Ferro',n=6)
    f.tube((0,-.1,11.2),(0,-.35,11.2),.85,'Bianco',n=16)
    f.block(0,-.42,11.5,.1,.06,.6,'Nero')
    f.block(.2,-.42,11.2,.44,.06,.1,'Nero')
    for s in (-1,1):
        f = Telaio(q,s*27.,0,0,0)
        for j in range(10):
            u = -15.+3.33*j
            lastra_v(f,u,1.2,1.7,2.6,'Vetro 1',-.04)
            lastra_v(f,u,5.2,1.5,2.,vetro(),-.04)
            f.block(u,-.08,5.05,2.1,.2,.2,'Pietra scolpita')
            f.block(u,-.08,3.95,2.1,.2,.2,'Pietra scolpita')
    for v in (18.5,30.):                                        # platforms
        q.block(-4.,v,.3,120.,4.6,.9,'Pietra chiara')
        q.block(-4.,v,4.7,84.,4.2,.24,'Bianco')
        for i in range(15):
            q.block(-44.+5.7*i,v,2.6,.24,.24,4.2,'Ferro')
    for i in range(11):                                         # masts and wires over the tracks
        u = -66.+15.*i
        q.vertical(u,35.5,0,7.6,.13,'Ferro',n=5)
        q.block(u,29.,7.2,.12,13.,.12,'Ferro')


PRONAO = pronao(7.7,-2.6,-.42,.172)
PALAZZO = palazzo(12.6,-5.4,-.62,.172)
cappelle(-10.6,1.2,-.12,.168)
SX, SD = 14.6, 11.2
stazione(SX,SD,0.,.142)
treno(-.4,SD+3.45,.0,0.,.142,3,'Verde','Bianco')
treno(20.6,SD+3.45,.0,0.,.142,4,'Rosso','Grigio chiaro')
treno(12.,SD+5.2,.0,0.,.142,4,'Blu','Bianco')
for x,d,t_,m in ((-15.4,-10.5,pi/2,'Rosso'),(-12.2,-10.95,-pi/2,'Bianco'),(-9.6,-10.5,pi/2,'Azzurro'),(2.9,-10.95,-pi/2,'Giallo'),(5.6,-10.5,pi/2,'Bianco'),(9.4,-10.95,-pi/2,'Rosso'),(12.4,-10.5,pi/2,'Blu'),(17.6,-10.95,-pi/2,'Bianco')):
    auto(x,d,t_,m)
def autobus(x, d, turn, tone, k=.15):
    q = Telaio(p_,x,d,.012,turn,k)
    q.block(0,0,1.75,2.5,11.4,2.6,tone)
    q.block(0,0,2.2,2.56,10.8,1.1,'Vetro 1')
    q.block(0,0,3.12,2.3,10.8,.2,'Bianco')
    q.block(0,-5.72,2.,2.2,.08,1.5,'Vetro 1')
    for s in (-1,1):
        for v in (-3.6,3.4):
            q.tube((s*1.0,v,.5),(s*1.3,v,.5),.5,'Gomma',n=10)


for x,d,t_,m in ((7.2,8.9,pi/2,'Azzurro'),(10.4,9.5,pi/2,'Arancio'),(16.6,9.1,-pi/2,'Azzurro')):
    autobus(x,d,t_,m)
for i in range(9):
    if i not in (2,6):
        auto(5.7+.62*i,9.95,0.,('Rosso','Bianco','Grigio chiaro','Blu','Giallo','Bianco','Azzurro','Rosso scuro','Grigio')[i],.15)
p_.draw('Piazza e stazione',0,0,0)
for name,p,watt,to in (('fontana',(FX+.9,FD-.7,1.2),11.,None),('fontana dietro',(FX-1.,FD+.8,.9),7.,None),('pronao',(5.9,-6.4,.6),20.,(7.2,-2.8,1.)),('pronao destra',(9.2,-7.,.6),16.,(9.4,-3.4,1.)),('palazzo',(9.9,-8.8,.6),24.,(12.,-6.2,1.5)),
                       ('portici',(11.4,-6.4,.5),5.,None),('stazione',(12.,8.6,1.),24.,(14.4,11.2,1.)),('stazione sinistra',(8.2,8.4,.8),13.,(9.,11.2,.6)),('parco',(8.2,.9,1.1),9.,None),('parco destra',(12.6,2.6,1.3),10.,None),
                       ('croci',(-11.4,-.6,.5),9.,(-11.2,1.2,.6)),('croci chiesa',(-8.4,-.9,.6),9.,(-7.7,.9,1.)),('piazza',(-4.4,-4.4,1.4),14.,None),('piazza sud',(1.6,-4.8,1.3),9.,None)):
    lamp('Piazza • '+name,xyz(*p),watt,.16,'ffc788',to and xyz(*to))
for x in (-18.4,-14.2,-10.2,-2.9,1.,5.2,10.6,15.,19.):
    lamp('Strada • lampione',xyz(x,-10.25,1.05),7.5,.12,'ffbf78')
for x,d in ((-14.6,-5.2),(-9.6,-4.9),(-16.8,.8),(-9.4,5.2),(-14.,7.2),(17.4,-5.),(20.6,1.6),(3.6,-6.4)):
    lamp('Vicolo • lampione',xyz(x,d,1.5),9.,.2,'ffb870')
case_.draw('Case',0,0,0)

# --- Threshing floor, flock and walls ----------------------------------------------------------------------------------------

group('18  •  Aia e tratturo')
vita = city_parts()


def muretto(points, h=.27, seed=0, passo=.155, spessore=.16):
    """A dry stone wall along (x, d) points: rough stones in two courses, flat ones on top, some of them fallen."""
    r = Random(seed)
    line = Linea(points)
    for corso,(w0,w1,l0,t) in enumerate(((-.06,.44,1.,1.),(.44,.86,.9,.86),(.86,1.02,1.5,1.))):
        s = r.uniform(0,.1)
        while s < line.length:
            l = passo*l0*r.uniform(.65,1.4)
            x, d, a = line.at(s+l/2)
            s += l
            if abs(x) > lens.reach(d)+.5 or corso and r.random() < .07:
                continue
            q = Telaio(vita,x,d,quota(x,d),a,1.)
            q.add([(u*(l/2-.006)+r.uniform(-.016,.016),v*spessore*t/2+r.uniform(-.02,.02),h*(w+(r.uniform(-.07,.07) if n else 0.))) for n,w in enumerate((w0,w1)) for v in (-1,1) for u in (-1,1)],
                  ((4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),r.choice(('Muretto','Muretto','Muretto chiaro','Muretto scuro')))


def fico_dindia(x, d, h, seed, z=None):
    """A prickly pear: flat pads that grow out of each other, red and yellow fruit on their rims."""
    r = Random(seed)
    z = quota(x,d) if z is None else z
    def pala(p, a, tilt, l, livello):
        # p foot, a bearing of the flat side, tilt from the vertical within the plane of the pad
        side, out = Vector((cos(a),sin(a),0)), Vector((-sin(a),cos(a),0))
        axis = (side*sin(tilt)+up*cos(tilt)).normalized()
        cross = (side*cos(tilt)-up*sin(tilt)).normalized()
        m = r.choice(('Pala','Pala chiara','Pala'))
        n, c = 9, p+axis*l*.5
        rim = [c+cross*(.31*l*cos(i*tau/n))+axis*(.5*l*sin(i*tau/n)) for i in range(n)]
        t = out*.055*l
        faces = [(n,i,(i+1)%n) for i in range(n)]+[(n+1,(i+1)%n,i) for i in range(n)]
        vita.add([tuple(v) for v in rim]+[tuple(c-t),tuple(c+t)],faces,m)
        if livello:
            for k in range(r.choice((1,2,2,3))):
                e = r.uniform(.15,.85)*pi
                pala(c+cross*(.29*l*cos(e))+axis*(.47*l*sin(e)),a+r.uniform(-.9,.9),tilt+(pi/2-e)*.62+r.uniform(-.2,.2),l*r.uniform(.72,.92),livello-1)
        else:
            for k in range(r.choice((0,2,3))):
                e = r.uniform(.2,.8)*pi
                b_ = c+cross*(.31*l*cos(e))+axis*(.5*l*sin(e))
                bulbo(vita,b_.x,b_.y,b_.z+.02,r.choice(('Rosso','Arancio','Giallo')),.024)
    for k in range(3):
        pala(Vector((x+r.uniform(-.16,.16)*h,d+r.uniform(-.12,.12)*h,z-.03)),r.uniform(-.7,.7),r.uniform(-.4,.4),h*.36,2)


surface('Pala','6f8f52',.75,texture=('4f6f3c',(5.,5.,5.),.01))
surface('Pala chiara','8ea863',.75,texture=('688648',(5.,5.,5.),.01))
AX, AD = 4.5, -25.9                                            # the threshing floor, a ring of stones round beaten earth
q = Telaio(vita,AX,AD,0.,0.,1.)
q.add([(r_*cos(i*tau/36),r_*sin(i*tau/36),w) for w,r_ in ((-.05,1.72),(.05,1.62)) for i in range(36)],[(i,(i+1)%36,(i+1)%36+36,i+36) for i in range(36)]+[tuple(range(36,72))],'Aia battuta')
for i in range(40):
    a = i*tau/40
    e = Telaio(vita,AX+1.68*cos(a),AD+1.68*sin(a),0.,a+pi/2,1.)
    e.block(0,0,.04,.235,.15,.16+.02*caso.random(),caso.choice(('Muretto','Muretto chiaro','Pietra')))
lathe(vita,AX-.5,AD+.35,[(.04,.62),(.12,.55),(.3,.3),(.42,.1),(.46,.02)],'Chicchi',16)
lathe(vita,AX+.75,AD+.6,[(.04,.34),(.14,.26),(.24,.1),(.27,.02)],'Chicchi',12)
for i in range(7):                                              # sacks
    u, v = AX+.55+.2*(i%4), AD-.5-.22*(i//4)
    lathe(vita,u,v,[(.04,.075),(.1,.1),(.24,.095),(.29,.05),(.33,.07)],'Tela',8)
pagliaio = [(-.05,.6),(.12,.66),(.45,.69),(.8,.6),(1.08,.44),(1.32,.26),(1.5,.12),(1.62,.03)]
for i in range(26):                                             # the straw stack round its pole, combed from top to bottom
    a, e = i*tau/26, (i+1)*tau/26
    for (w,r_),(h_,t_) in zip(pagliaio,pagliaio[1:]):
        k = 1.+.035*(i%2)
        vita.face([(6.25+k*r_*cos(a),-23.95+k*r_*sin(a),w),(6.25+r_*cos(e)*(2.035-k),-23.95+r_*sin(e)*(2.035-k),w),(6.25+t_*cos(e)*(2.035-k),-23.95+t_*sin(e)*(2.035-k),h_),(6.25+k*t_*cos(a),-23.95+k*t_*sin(a),h_)],('Paglia','Paglia chiara','Paglia','Paglia scura')[i%4])
vita.vertical(6.25,-23.95,1.6,2.05,.02,'Legno',n=5)
for x,d,t_,posa,maglia,capo in ((AX+.25,AD+.25,1.3,'fermo','Bianco','paglia'),(AX-1.2,AD-.1,-1.9,'fermo','Azzurro','paglia'),(AX+.3,AD-.9,.5,'cammina','Crema','berretto'),(AX+1.3,AD-.15,1.1,'fermo','Rosso','nudo')):
    q = persona(vita,x,d,.04,t_,.285,posa,maglia,None,capo,capo == 'nudo',None if posa == 'cammina' else 1.12)
    if posa == 'fermo' and capo == 'paglia':                    # wooden forks to throw the grain up
        q.tube((.12,-.44,1.12),(-.1,-1.25,.5),.03,'Legno chiaro',n=4)
        q.block(-.13,-1.4,.42,.34,.4,.05,'Legno chiaro')
T = lambda d: TRATTURO.a_profondo(d)
gregge = Random(12)
pecore = []
for i in range(400):                                            # the flock on the drove road, drawn out towards the town
    s, o = T(-20.6)+gregge.gauss(0,1.5), gregge.gauss(.1,.85)
    x, d, a = TRATTURO.at(s,o)
    if abs(o) < 2.1 and all(hypot(x-u,d-v) > .34 for u,v in pecore) and len(pecore) < 58:
        pecore.append((x,d))
        pecora(vita,x,d,quota(x,d)+.03,a+pi/2+gregge.gauss(0,.45),.36*gregge.uniform(.85,1.1),gregge.random() < .55,'Vello' if gregge.random() < .85 else 'Vello grigio')
x, d, a = TRATTURO.at(T(-20.6)+3.1,-.5)
q = persona(vita,x,d,quota(x,d)+.03,a+pi/2-.3,.3,'cammina','Marrone','594236','berretto',False)
q.tube((.34,-.3,0),(.3,-.24,1.75),.022,'Legno',n=5)
for o,ds,t_ in ((1.9,1.9,.5),(-1.7,-1.4,-.4),(.3,-3.4,.1),(-1.3,3.7,.3)):
    x, d, a = TRATTURO.at(T(-20.6)+ds,o)
    cane(vita,x,d,quota(x,d)+.03,a+pi/2+t_,.36)
x, d, a = STRADA.at(STRADA.a_profondo(-52.),.1)
persona(vita,x,d,quota(x,d)+.03,a+pi/2,.36,'cammina','Bianco',None,'paglia',True)
persona(vita,x+.42,d+.12,quota(x,d)+.03,a+pi/2,.24,'cammina','Rosso',None,'nudo',False)
for u,v,t_,b_ in ((3.4,5.6,2.2,-.5),(4.4,3.6,-.4,-.1),(9.,4.4,.9,-.6),(9.7,2.6,2.7,-.1),(13.9,3.6,.3,-.5),(1.8,1.2,1.,-.1)):        # storks behind the harvest
    x, d = solco(u,v)
    cicogna(Telaio(vita,x,d,quota(x,d)+.02,0.,.44),0,0,0,t_,1.,b_)
in_volo(vita,9.4,-26.,5.4,1.1,.5,'Bianco','Nero')
L0, L1 = STRADA.a_profondo(-64.), STRADA.a_profondo(-33.4)
muretto(STRADA.tratto(L0,L1,-1.06,40),.3,1)
muretto([STRADA.at(L1,-1.06)[:2],(-9.6,-31.9),(-16.,-31.4),(-26.,-31.)],.3,2)
muretto(TRATTURO.tratto(T(-21.8),T(-13.7),2.75,24),.26,3)
muretto(TRATTURO.tratto(T(-32.5),T(-24.9),2.8,24),.3,4)
muretto([(-26.,-24.),(-16.,-23.4),(-10.6,-22.4)],.26,5)
for i,(x,d,h) in enumerate(((-8.9,-31.2,1.25),(-11.4,-30.9,1.1),(-9.7,-23.,1.15),(-13.6,-22.7,1.3),(-18.4,-31.,1.4),(-20.,-23.2,1.2),(3.,-19.4,1.1),(12.6,-22.6,1.3),(11.9,-22.,1.),(8.6,-18.2,1.1),(16.4,-25.6,1.3),(1.9,-22.4,1.1),(6.2,-14.8,.9))):
    fico_dindia(x,d,h,i)

# --- Planting ----------------------------------------------------------------------------------------------------------------

group('19  •  Alberi')
FOGLIE = [foliage('Foglia '+h,h) for h in (
    '76905f','98ae80','b8c79e','d2dcbe','3d5d3a','57784a','7a9658','98ae6a','42703a','639044','86ae54','a9c66c','54783f','7d9f52','a6bd6c','c3cd84','2f4d35','46673f','5f8049',
    '6d9440','90b150','b6cc68','c73684','de5c9e','f08cba','e78fa9','f6c2cf','fbeeea','dc3a2e','f2583e','f3c53a','f8dc6a','6a4a2a','f7f3ea','f4a83c')]
ULIVO, PINO, LATIFOGLIA, PALMA, CIPRESSO, VITE = (0,1,2,3), (4,5,6,7), (8,9,10,11), (12,13,14,15), (16,17,18), (19,20,21)
BUGANVILLEA, OLEANDRO, GERANIO, GIRASOLE, SECCO, BIANCHI = (22,23,24), (25,26,27), (28,29), (30,31), 32, (27,33)
chiome, olivi, aiuole, buganvillea = (Batch(FOGLIE) for _ in range(4))
rami, verde = city_parts(), Random(1447)                        # the year of the customs house for the sheep


def ciuffo(batch, p, r_, h, tone, n, leaf=.5, largo=.25):
    """4n leaves around the end of a branch, lighter on top."""
    for j in range(4*n):
        a, u = 2.4*j+verde.uniform(-.5,.5), verde.uniform(-.9,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        q = p+(out*r_*sqrt(1-.8*u*u)+up*h*u)*verde.uniform(.5,.98)
        e = (out*verde.uniform(.4,1.)+side*verde.uniform(-.8,.8)+up*verde.uniform(-.4,.5)).normalized()
        l = r_*leaf*verde.uniform(.75,1.25)
        w = e.cross(up).lerp(e.cross(side),verde.uniform(0.,.6)).normalized()*l*largo
        m = q+e*.45*l
        batch.face([q,m-w,q+e*l,m+w],verde.choice(tone[1:] if u > verde.uniform(-.3,.3) else tone[:2]))


def frutti(batch, p, r_, h, n, tones, s=.03):
    for _ in range(n):
        e, v = verde.uniform(0,tau), verde.uniform(-.4,.8)
        q = p+xyz(1.02*r_*cos(e),1.02*r_*sin(e),h*v)
        batch.face([q-xyz(s,0,0),q-up*s,q+xyz(s,0,0),q+up*s],verde.choice(tones))


def ulivo(x, d, h, z=None):
    """An old olive: a hollow, twisted stem that parts low down, and a round, silver crown."""
    z = quota(x,d) if z is None else z
    span = TreeSpan(x,d,z,olivi,rami)
    a0 = verde.uniform(0,tau)
    lathe(rami,x,d,[(z-.05,.13*h),(z+.05*h,.085*h),(z+.16*h,.07*h)],'Corteccia olivo',7,a0)
    for j in range(3):
        a = a0+j*tau/3+verde.uniform(-.4,.4)
        m = x+.09*h*cos(a+.7), d+.09*h*sin(a+.7), z+.3*h
        e = x+.23*h*cos(a), d+.23*h*sin(a), z+.55*h
        rami.tube((x+.02*h*cos(a),d+.02*h*sin(a),z+.1*h),m,.055*h,'Corteccia olivo',.04*h,6)
        rami.tube(m,e,.04*h,'Corteccia olivo',.018*h,5)
    for j in range(12):
        t, a = (j+.5)/12, 2.4*j+a0
        w = h*.36*sin(pi*(.2+.68*t))*(1. if j%4 else .3)
        ciuffo(olivi,xyz(x+w*cos(a),d+w*sin(a),z+h*(.42+.44*t)),h*.2,h*.165,ULIVO,12,.44,.17)
    span.finish()


def albero(x, d, h, tone=LATIFOGLIA, wide=1., limbs=13, n=9, z=None, fiore=None, tronco=.4):
    """A broad-leaved tree with a full crown."""
    z = quota(x,d) if z is None else z
    span = TreeSpan(x,d,z,chiome,rami)
    rami.tube((x,d,z-.05),(x,d,z+(tronco+.04)*h),.03*h,'Corteccia',.018*h,6)
    for j in range(limbs):
        t, a = (j+.5)/limbs, 2.4*j+verde.uniform(-.2,.2)
        w = wide*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c_ = x+w*cos(a), d+w*sin(a), z+h*(tronco-.06+(.94-tronco)*t)
        if j%2 == 0:
            rami.tube((x,d,z+tronco*.9*h),c_,.012*h,'Corteccia',.005*h,4)
        k = h*verde.uniform(.17,.21)*(18/limbs)**.36
        ciuffo(chiome,xyz(*c_),k*wide,k*(1.-tronco)/.6,tone,n,.46,.27)
        if fiore:
            frutti(chiome,xyz(*c_),k*wide,k,4,fiore)
    span.finish()


def pino(x, d, h, z=None):
    """An umbrella pine: a bare, leaning stem that forks under a flat dome."""
    z = quota(x,d) if z is None else z
    span = TreeSpan(x,d,z,chiome,rami)
    lean = verde.uniform(-.06,.06)*h
    nodo = x+lean, d, z+.58*h
    rami.tube((x,d,z-.05),nodo,.028*h,'Corteccia',.019*h,7)
    for j in range(17):
        t, a = sqrt((j+.4)/17), 2.4*j
        w = .36*h*t
        c_ = nodo[0]+w*cos(a), nodo[1]+w*sin(a), z+h*(.92-.17*t*t+verde.uniform(-.015,.015))
        if j%3 == 0:
            rami.tube(nodo,(c_[0],c_[1],c_[2]-.05*h),.012*h,'Corteccia',.005*h,4)
        ciuffo(chiome,xyz(*c_),.13*h,.062*h,PINO,14,.4,.15)
    span.finish()


def cipresso(x, d, h, z=None):
    z = quota(x,d) if z is None else z
    span = TreeSpan(x,d,z,chiome,rami)
    rami.tube((x,d,z-.05),(x,d,z+.2*h),.02*h,'Corteccia',.016*h,5)
    for j in range(13):
        t = j/12
        r_ = h*(.088*sin(pi*min(1.,.22+.62*t))+.006)
        ciuffo(chiome,xyz(x+.012*h*cos(2.4*j),d+.012*h*sin(2.4*j),z+h*(.1+.82*t)),r_,.1*h,CIPRESSO,8,.8,.14)
    span.finish()


def palma(x, d, h, z=0., fronde=27):
    """A date palm with a full head of arching fronds."""
    span = TreeSpan(x,d,z,chiome,rami)
    lean = verde.uniform(-.05,.05)*h
    ring = [(z-.04,.034*h)]+[(z+h*(.03+.062*i)+(.018*h if j else 0.),h*(.0235-.0005*i+(.005 if j else 0.))) for i in range(12) for j in (0,1)]
    rings(rami,[[(x+lean*((w-z)/h)**2+r_*cos(i*tau/7),d+r_*sin(i*tau/7),w) for i in range(7)] for w,r_ in ring],'Corteccia')
    top = xyz(x+lean*.62,d,z+.78*h)
    for j in range(fronde):
        a, t = 2.4*j, (j+.5)/fronde
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        l, rise = h*verde.uniform(.31,.38), 1.3-1.95*t
        def spina(s):
            return top+out*(l*s*(1-.16*s))+up*(l*(rise*s-(.7+.35*t)*s*s))
        tone = PALMA[2:] if t < .35 else PALMA[1:3] if t < .7 else PALMA[:2]
        for i in range(4):
            p, e, w = spina(i/4), spina((i+1)/4), side*.006*h*(1-.2*i)
            chiome.face([p-w,e-w*.8,e+w*.8,p+w],tone[0])
        for i in range(10):
            f = .14+.086*i
            p, e = spina(f), spina(f+.05)
            k = l*.27*sin(pi*(.2+.72*f))
            for s in (-1,1):
                tip = p+side*(s*k)+(e-p)*3.+up*(.18-.5*f)*k
                chiome.face([p,e,tip],verde.choice(tone))
        if j%8 == 0:
            frutti(chiome,top-up*.05*h+out*.04*h,.03*h,.05*h,5,(34,30),.016)
    span.finish()


def siepe(points, h, tone, passo=.24, batch=None, fiore=None, z=None, n=5, wide=.62):
    """A hedge, a row of vines or oleanders: clusters along a line."""
    batch = batch or chiome
    line = Linea(points)
    s = passo/2
    while s < line.length:
        x, d, _ = line.at(s,verde.uniform(-.03,.03))
        if abs(x) < lens.reach(d)+.4:
            b0 = quota(x,d) if z is None else z
            span = TreeSpan(x,d,b0,batch)
            k = h*verde.uniform(.85,1.12)
            ciuffo(batch,xyz(x,d,b0+.55*k),wide*k,.42*k,tone,n,.55,.28)
            if fiore:
                frutti(batch,xyz(x,d,b0+.6*k),wide*.95*k,.42*k,5,fiore,.026)
            span.finish()
        s += passo


def libero(x, d, r_=.5):
    """No house, no road and no wall in the way."""
    return plots.fits(x,d,2*r_,2*r_) and abs(float(TRATTURO.presso(x,d)[1])) > 2.6+r_ and abs(float(STRADA.presso(x,d)[1])) > .9+r_


# Olives in rows on the red earth.
for i in range(-14,2):
    for j in range(-2,20):
        x, d = -8.2+2.55*i+.42*j+verde.uniform(-.2,.2), -34.6-2.35*j+.3*i+verde.uniform(-.2,.2)
        side = float(STRADA.presso(x,d)[1])
        if side < -1.95 and d < -33.2 and d > -72. and abs(x) < lens.reach(d)+1.:
            ulivo(x,d,1.62*verde.uniform(.88,1.12))

# Round the farm.
def presso(u, v, w=0.):
    return FATTORIA.punto(u,v,w)


for u,v,h,wide in ((-12.4,-6.6,1.2,1.35),(24.9,.6,1.35,1.3),(26.6,5.6,1.2,1.2)):          # figs
    x, d, _ = presso(u,v)
    albero(x,d,h,(8,9,10,11),wide,12,8,0.,tronco=.24)
x, d, _ = presso(4.9,-6.2)
albero(x,d,1.15,(12,13,14,11),1.1,10,8,0.,(34,),.36)                                     # an orange tree in the court
for x,d,h in ((-10.7,-20.1,3.9),(-12.4,-21.,3.4),(-11.7,-18.4,3.6),(12.9,-14.6,2.6),(20.6,-16.5,3.),(-19.6,-15.4,2.9),(-21.2,-16.2,2.6)):
    pino(x,d,h)
span = TreeSpan(*presso(15.8,-1.),chiome)
for i in range(15):                                             # the vine over the long table
    for j in range(8):
        if verde.random() < .9:
            x, d, z = presso(9.9+.86*i+verde.uniform(-.2,.2),-5.+1.02*j+verde.uniform(-.2,.2),3.5+verde.uniform(-.05,.2))
            ciuffo(chiome,xyz(x,d,z),.17,.085,VITE,4,.6,.34)
span.finish()
for i in range(26):                                             # bougainvillea on the front and over the stair
    t = i/25
    u, w = (lerp(-8.7,-6.1,verde.random()),lerp(.5,8.3,t)) if i < 20 else (lerp(8.6,9.3,verde.random()),lerp(1.,6.5,(i-20)/5))
    x, d, z = presso(u+(.9*sin(5.*t) if i < 20 else 0.),-.3,w)
    ciuffo(buganvillea,xyz(x,d,z),.2,.18,BUGANVILLEA if verde.random() < .85 else (9,10,11),7,.42,.34)
for p,r_,kind in VASI:
    tone = {'Scarlet geraniums':GERANIO,'Terrace flowers':verde.choice((OLEANDRO,GERANIO,BIANCHI,(30,31)))}.get(kind,(8,9))
    for _ in range(3):
        ciuffo(aiuole,xyz(p[0]+verde.uniform(-.5,.5)*r_,p[1]+verde.uniform(-.4,.4)*r_,p[2]+.3*r_),.95*r_,.8*r_,verde.choice((tone,tone,(9,10,11))),2,.7,.36)

def nel_prato(x, d):
    """Whether these points lie in open meadow round the farm, away from walls, roads and corn."""
    s = np.abs(STRADA.presso(x,d)[1]) > .72
    s &= np.abs(TRATTURO.presso(x,d)[1]) > 2.5
    c_, s_ = cos(MT)/MK, sin(MT)/MK
    u, v = c_*(x-MX)+s_*(d-MD), -s_*(x-MX)+c_*(d-MD)
    s &= ~((u > -16.) & (u < 23.5) & (v > -10.4) & (v < 11.4))
    s &= np.hypot(x-AX,d-AD) > 1.85
    s &= d > np.interp(x,[-9.,-5.,-.4,2.4,6.4,7.9,9.],[-32.4,-32.7,-33.,-30.5,-28.,-25.2,-23.6])
    return s & (x > -9.6-.02*(d+31.)) & (x < 9.) & (d < -12.2)


r = np.random.default_rng(77)
x, d = r.uniform(-10.4,9.,9000), r.uniform(-32.6,-12.2,9000)
s = nel_prato(x,d) & (r.random(9000) < .3+.7*(np.sin(.9*x+.4*d)+np.sin(.5*x-1.3*d) > .1))
x, d = x[s], d[s]
cartine('Ground cover • erba',x,d,terra(x,d)-.045,.034*r.uniform(.6,1.4,len(x)),.12*r.uniform(.5,1.4,len(x)),r.choice((11,12,12,3,1),len(x)),r,.05)
fiori([(-9.4,-28.6),(-7.8,-30.6),(-6.9,-31.6)],.5,60,PAPAVERO*3+CAMOMILLA*2,.14,31,.05,.7)
fiori([(-2.6,-31.4),(1.2,-30.2),(4.2,-28.7)],.34,80,PAPAVERO*4+CAMOMILLA*2+FIORDALISO+VERDE*2,.14,32,.05,.6)
fiori([(3.4,-22.6),(2.6,-19.4),(-1.,-17.8)],.5,40,PAPAVERO*2+CAMOMILLA*3,.13,33,.05,.7)

# Vines and an orchard to the left, sunflowers and green rows to the right of the drove road.
grano('Girasoli','55732f','c7a22c','f7cf3e',3.1)
grano('Pomodori','4d6b32','789a48','a8c066',.62)
SPIGHE += [foliage('Spiga '+h,h) for h in ('f2b513','f9cf2c','74502a','5c8439','88ac4e')]
G5 = coons(spezzata((-27.,-30.4),(-9.7,-31.3)),spezzata((-27.,-24.6),(-10.4,-23.)),spezzata((-27.,-30.4),(-27.,-24.6)),spezzata((-9.7,-31.3),(-10.4,-23.)),28,14)
telo('Worked earth',G5,terra(G5[...,0],G5[...,1])+.01,'Orto')
for i in range(17):
    x0 = -10.9-1.02*i
    a, e = (x0-1.2,-30.7-.02*i), (x0+.6,-23.6-.07*i)
    siepe([a,e],.52,VITE,.3,n=4,wide=.5)
    for t in np.linspace(0.,1.,6):
        x, d = lerp(a[0],e[0],t), lerp(a[1],e[1],t)
        if abs(x) < lens.reach(d):
            vita.vertical(x,d,quota(x,d)-.02,quota(x,d)+.6,.018,'Legno',n=4)
A, B = (TRATTURO.at(T(d),3.2)[:2] for d in (-34.,-20.6))
G6 = coons(spezzata(*TRATTURO.tratto(T(-34.),T(-20.6),3.2)),spezzata((31.,-23.4),(20.,-20.2),(12.4,-16.9)),spezzata(A,(31.,-23.4)),spezzata(B,(12.4,-16.9)),46,18,.08)
campo(G6,.3,'Girasoli',21,64.,(16,13,14,13),.058,.085)
G7 = coons(spezzata((12.,-16.2),(20.,-19.4),(31.,-22.6)),spezzata((8.2,-12.5),(31.,-12.5)),spezzata((12.,-16.2),(8.2,-12.5)),spezzata((31.,-22.6),(31.,-12.5)),40,14,.08)
telo('Crop rotation',G7,terra(G7[...,0],G7[...,1])+rasato(G7),'Pomodori',Onda=onda(G7[...,0],G7[...,1]),Stelo=1.)
G8 = coons(spezzata((-27.,-17.6),(-10.8,-16.8)),spezzata((-27.,-12.5),(-10.2,-12.5)),spezzata((-27.,-17.6),(-27.,-12.5)),spezzata((-10.8,-16.8),(-10.2,-12.5)),28,8,.08)
telo('Crop rotation',G8,terra(G8[...,0],G8[...,1])+rasato(G8),'Pomodori',Onda=onda(G8[...,0],G8[...,1]),Stelo=1.)
for i in range(9):                                              # almonds
    for j in range(2):
        x, d = -13.2-1.9*i+.5*j, -21.5+2.1*j+.2*sin(i)
        if abs(x) < lens.reach(d)+.6 and all(hypot(x-u,d-v) > 1.3 for u,v in ((-10.7,-20.1),(-12.4,-21.),(-11.7,-18.4),(-19.6,-15.4),(-21.2,-16.2))):
            albero(x,d,1.35*verde.uniform(.85,1.1),(9,10,14,15),1.1,9,7,tronco=.34)
for x,d,h in ((-7.6,-17.4,1.5),(-5.2,-16.2,1.6),(-2.4,-15.6,1.5),(2.6,-16.9,1.4),(.6,-14.4,1.5),(7.4,-14.4,1.4),(9.6,-13.6,1.5)):
    ulivo(x,d,h)
for x0,x1 in ((-23.,-17.4),(-15.8,-9.6),(4.6,9.),(10.4,15.6),(17.4,23.)):               # oleanders along the road
    siepe([(x0,-11.85),(x1,-11.85)],.36,(8,9,14),.25,aiuole,OLEANDRO,n=11)

# In the town: palms by the square and in the park, pines, street trees.
for x,d,h in ((4.75,-7.6,2.1),(9.7,-8.3,2.2),(5.7,.3,2.5),(7.2,-.1,2.8),(8.9,-.6,2.6),(10.5,-1.5,2.9),(12.4,1.4,2.7),(5.2,3.9,1.7),(9.,4.2,1.5),(18.8,-1.2,2.2)):
    palma(x,d,h)
for x,d,h in ((14.6,1.9,2.4),(16.6,3.4,2.6),(13.3,4.6,2.2),(17.4,6.4,2.3),(15.2,7.4,2.)):
    pino(x,d,h,0.)
for x,d,h in ((6.7,2.4,1.1),(8.1,2.9,1.),(7.3,5.6,.9),(10.8,3.,1.1),(10.7,6.4,.9),(12.2,7.8,.9),(9.2,7.,.8),(5.6,6.4,.9)):
    albero(x,d,h,LATIFOGLIA,1.15,9,7,0.)
for x,d,h in ((5.4,8.2,.8),(6.6,8.1,.72),(8.5,8.3,.78),(9.8,8.6,.7),(11.6,8.7,.82),(12.9,8.9,.75),(18.4,8.7,.85),(5.6,10.8,.75),(8.1,10.7,.7)):
    albero(x,d,h,LATIFOGLIA,1.2,8,6,0.)
for u,h in ((15.,1.9),(13.4,1.5),(24.4,1.8)):
    x, d = -10.6+.168*(cos(-.12)*u-sin(-.12)*-1.2), 1.2+.168*(sin(-.12)*u+cos(-.12)*-1.2)
    cipresso(x,d,h,0.)
for x in (-20.4,-17.2,-13.9,-11.2,-8.6,1.2,3.6,11.2,14.4,17.6,20.8):
    albero(x+verde.uniform(-.2,.2),-10.02,1.05*verde.uniform(.88,1.12),LATIFOGLIA,1.05,9,7,0.,tronco=.46)
messi = 0
for i in range(900):                                            # wherever the streets leave room
    x, d = verde.uniform(-23.,23.), verde.uniform(-7.6,11.6)
    if messi < 34 and abs(x) < lens.reach(d) and plots.reserve(x,d,.72,.72):
        albero(x,d,verde.uniform(.85,1.25),verde.choice((LATIFOGLIA,LATIFOGLIA,(12,13,14,11))),1.,8,7,0.)
        messi += 1
for batch,name in ((chiome,'Crown clusters'),(olivi,'Olive crowns'),(aiuole,'Terrace flowers'),(buganvillea,'Bougainvillea')):
    ob = batch.flush(name)
    if ob:
        ob['breeze'] = .32
rami.draw('Crown clusters • rami',0,0,0)

def bancarella(x, d, turn, tone, merce):
    """A stall of the feast under a striped roof."""
    q = Telaio(vita,x,d,0.,turn,.19)
    q.block(0,0,.45,2.6,1.1,.9,'Legno chiaro')
    q.block(0,-.58,.5,2.7,.06,.8,'Bianco')
    for s in (-1,1):
        for v in (-.7,.7):
            q.vertical(1.35*s,v,0,2.3,.04,'Bianco',n=4)
        tenda(Telaio(q,0,0,0,0 if s < 0 else pi),0,2.85,2.9,.95,tone,0.,.55)
    for i in range(4):
        mucchio(q,-1.2+.6*i,-.68+.6*i,-.4,.4,.9,.28,merce[i%len(merce)])
    luminaria(q,(-1.35,-.9,2.25),(1.35,-.9,2.25),9,.1,('Lampadina bianca','Lampadina gialla'),.09)


for x,d,t_,tone,merce in ((-6.75,-5.4,1.1,'Rosso',('Arancio','Giallo')),(-6.95,-4.4,1.15,'Azzurro',('Paglia chiara','Marrone')),(-3.45,-6.3,-.5,'Verde',('Rosso','Verde','Giallo')),(4.5,-8.6,.9,'Arancio',('Rosso','Arancio'))):
    bancarella(x,d,t_,tone,merce)
# People in the square, by the fountain, on the road and in the park.
folla = Random(5)
for x,d,n in ((-5.7,-7.3,3),(-4.7,-6.9,2),(-6.1,-6.6,3),(-5.3,-3.4,3),(-3.9,-3.7,2),(-6.3,-3.4,2),(-4.5,-5.3,3),(-5.,-8.7,3),(-6.35,-5.6,2),(-4.2,-4.3,4),(-3.4,-5.2,3),(-5.6,-5.4,4),(-5.1,-8.,3),(-4.9,-9.9,3),(-5.9,-10.,2),(-6.3,-4.6,3),(4.9,-6.2,3),(6.2,-8.1,4),(8.4,-7.4,3),(7.4,-4.4,2),(9.2,-5.6,3),(10.2,-7.9,2),(4.6,-3.6,3),(6.,-3.9,2),(3.9,-9.7,2),(9.4,-9.6,2),(-12.,-9.98,2),(-16.,-9.98,2),(1.2,-9.98,2),(13.4,-9.98,2),(16.4,-9.98,2),(7.,1.4,2),(9.6,2.,2)):
    a = folla.uniform(0,tau)
    for j in range(n):
        persona(vita,x+.17*(j-(n-1)/2)*cos(a)+folla.uniform(-.04,.04),d+.17*(j-(n-1)/2)*sin(a)+folla.uniform(-.04,.04),0.,a+folla.uniform(-1.2,1.2),.195 if d < -3. else .185,folla.choice(('fermo','cammina','cammina')),capo=None if d < -9. else 'nudo')
PALI = [(-20.6,-9.98),(-17.4,-9.98),(-14.2,-9.98),(-11.,-9.98),(-7.9,-9.98),(-2.9,-9.98),(-.2,-9.98),(2.4,-9.98),(5.2,-9.75),(8.,-9.75),(10.6,-9.75),(13.4,-9.98),(16.4,-9.98),(19.6,-9.98)]
for x,d in PALI+[(5.3,-4.6),(8.1,-8.6),(9.8,-6.4),(6.6,.9),(9.9,.6),(3.9,-4.9),(-6.2,-6.4),(-3.9,-5.4)]:
    lampioncino(x,d)
for i,((x,d),(e,h)) in enumerate(zip(PALI,PALI[1:])):           # coloured lamps over the pavement, from post to post
    if e-x < 3.5:
        luminaria(Telaio(vita),(x,d,.94),(e,h,.94),14,.1,LUCI,.03,'Ferro',.005)
for a,e in (((-6.2,-6.4,.94),(-3.9,-5.4,.94)),((5.3,-4.6,.94),(8.1,-8.6,.94)),((5.2,-9.75,.94),(8.1,-8.6,.94)),((8.1,-8.6,.94),(9.8,-6.4,.94)),((9.8,-6.4,.94),(10.6,-9.75,.94))):
    luminaria(Telaio(vita),a,e,16,.12,LUCI,.03,'Ferro',.005)
# A three-wheeler with crates on its way from the farm.
x, d, a = STRADA.at(STRADA.a_profondo(-43.4),.12)
q = Telaio(vita,x,d,quota(x,d)+.02,a-pi/2+pi,.37)
sagoma(q,[(-1.45,.35),(-.35,.35),(-.35,1.62),(-.95,1.66),(-1.3,1.1),(-1.5,.8)],-.62,.62,'Verde persiana')
sagoma(q,[(-1.24,1.02),(-.5,1.02),(-.5,1.5),(-.94,1.54)],-.635,.635,'Vetro 0')
q.face([(-.5,-1.31,1.12),(.5,-1.31,1.12),(.5,-1.01,1.58),(-.5,-1.01,1.58)],'Vetro 0')
q.block(0,.62,.62,1.3,1.8,.14,'Verde persiana')
for s in (-1,1):
    q.block(s*.62,.62,.86,.06,1.8,.36,'Verde persiana')
    ruota(q,s*.56,.8,.27,.16,'Bianco',12)
    q.block(s*.4,-1.5,.82,.2,.08,.18,'Faro')
ruota(q,0,-1.15,.27,.16,'Bianco',12)
for i in range(6):
    q.block(-.32+.64*(i%2),.02+.56*(i//2),.88,.56,.5,.36,'Legno chiaro')
    mucchio(q,-.56+.64*(i%2),-.08+.64*(i%2),-.18+.56*(i//2),.22+.56*(i//2),1.05,.18,('Rosso','Verde','Arancio','Rosso','Giallo','Rosso')[i])
for x,d,z,t_,k,c_,p_t in ((8.6,-9.,12.,.9,.5,'Bianco','Nero'),(7.3,-7.,12.5,.5,.44,'Bianco','Nero'),(9.6,-6.,12.9,1.3,.42,'Bianco','Nero')):      # storks over the plain
    in_volo(vita,x,d,z,t_,k,c_,p_t)
for x,d,z,t_ in ((-3.4,-6.,10.7,.7),(-4.4,-5.,11.,1.2),(-3.9,-7.,10.,.2),(.6,-6.,11.2,-.9),(1.4,-5.,10.6,-.4),(-5.6,-6.,10.3,.9),(2.4,-7.,11.3,-1.2),(-.6,-8.,11.9,.4)):    # swallows round the tower
    in_volo(vita,x,d,z,t_,.27,'Blu scuro','Nero',.2,.75,.24)
vita.draw('Gente e animali',0,0,0)

group('30  •  Città')
bd.air(evening='95a2cf',dawn='afa8cf')                         # a blue mountain, also against the evening sky
town = bd.City('Foggia',1068,start=12.4,near=15.,far=88.,top=CITTA,level=-.03,turn=-radians(41.),shrink=.4,cell=(6.8,5.4),storey=.42,pitch=.32,street=.42,haze=(.05,.36),sky=.09,paint=60.)
town.reserve(24.5,14.9,42.,8.6)
for u,top,parts in ((-14.6,.4855,bd.church(2.5,1,wall='cream',roof='b57a58',cap='stone')),(-6.6,.478,bd.domed(2.3,2.,wall='cream',cap='8f9c92')),(-10.4,.471,bd.tower(2.6,.62,wall='sandstone',head='tent',cap='b57a58')),
                    (5.6,.474,bd.domed(2.1,1.9,wall='stone',cap='a9917a')),(10.4,.4735,bd.tower(2.7,.6,wall='cream',head='tent',cap='c99a78')),(17.6,.479,bd.domed(2.2,1.9,wall='cream',cap='8f9c92'))):
    town.put(parts,*town.spot(u,top),-.5,flood=.5)
town.fill(kinds=('old','quarter','quarter','estate'),walls=('f3e2c0','eac9a4','e8b98f','f6efe0','e2c08a','f0d4b0'),roofs=('c08a68','b57a58','c99a78'),roof=('flat','flat','hip'),old=('flat','gable','flat'),rise=.17,floors=(2,3,3,4),slabs=(5,6,7),leafy=.7,lamps=4,paving='c2b49c')
town.stats()

group('31  •  Orizzonte')
campi = bd.plain('Tavoliere',5,near=84.,far=168.,level=town.base(84.)-.06,top=PIANA,turn=.3,shrink=.34,cell=(10.,6.5),haze=(.08,.36),paint=60.,woods=.02,villages=0.,leafy=.28,crops=('e6b93e','d79f34','f0d070','6f9440','a8683a','d9b84a','8fae52','e8c04c'))
alto = [(-40,.9),(-32,1.25),(-26,1.6),(-21,1.95),(-17,2.2),(-13,2.34),(-9,2.4),(-5,2.42),(-1,2.38),(3,2.32),(5.6,2.2),(7.,1.95),(7.9,1.45),(8.8,1.),(9.8,.62),(10.7,.32),(11.5,.04),(12.6,-.5),(15,-1.4),(40,-1.6)]
bd.mountains('Monte Calvo',alto,d=214.,foot=MONTE,haze=.6,sky=.1,rugged=.22,treeline=.9,seed=5,detail=.7,rock=('9aa6c0','7888aa'),cover=('6b80a0','7288a0'),skirt=lambda u: 0. if u > 10. else 2.6)
orlo = [(-40,.4),(-30,.7),(-24,1.),(-19,1.34),(-15,1.66),(-12,1.82),(-8.5,1.9),(-5,1.86),(-2,1.94),(1,1.86),(3.2,1.98),(5.,2.08),(6.4,1.98),(7.2,1.6),(7.9,1.14),(8.8,.78),(9.7,.48),(10.6,.2),(11.3,-.04),(12.4,-.6),(15.,-1.4),(40,-1.6)]
gargano = bd.mountains('Gargano',orlo,d=196.,foot=MONTE,haze=.4,sky=.06,rugged=.62,treeline=.62,seed=9,detail=.9,rock=('b4b9c6','8791ac'),cover=('58707e','6b837c'),lights=(18,-10.6,-5.8),skirt=lambda u: 0. if u > 10. else 2.6)
piede = bd.hills('Pedegarganica',[(-40,.3),(-24,.5),(-16,.66),(-10,.62),(-6.6,.5),(-3,.4),(2,.52),(6,.42),(8.4,.3),(9.6,.16),(10.8,-.04),(12.,-.5),(15.,-1.2),(40,-1.4)],d=180.,foot=MONTE,haze=.24,seed=3,detail=.7,woods=('5e7a58','96a067'),skirt=lambda u: 0. if u > 9.6 else 2.6)
bd.water('Adriatico',near=150.,far=222.,level=lens.at(0.,PIANA+.004,150.)[1],top=.4232,deep='5f9fc4',haze=(.02,.24),sky=.75,left=7.,right=34.,glitter=0.)


def borgo(name, dove, u0, u1, n, seed, t0, t1, haze, monumenti=lambda b, k, at: None):
    """A white town on a slope of the mountain. Houses in frame metres; dove gives the slope."""
    r, b = Random(seed), city_parts()
    X, D, Z = dove.slope((u0+u1)/2,t0)
    k = lens.scale(D,Z)
    def at(u, t):
        x, d, z = dove.slope(u,t) if t > .012 else dove.crest(u)
        return x-X, d-D-.25, z-Z
    for i in range(n):
        u = r.triangular(u0,u1)
        e = (2*u-u0-u1)/(u1-u0)
        x, d, z = at(u,t0+(t1-t0)*r.random()**1.2*(1-.75*e*e))
        w, h = r.uniform(.12,.22)/k, r.uniform(.08,.15)/k
        b.block(x,d,z+.1*h,w,.6*w,1.8*h,r.choice(('fbf6ea','f6efe0','f3e6d0','fdfaf2')))
        if r.random() < .4:
            b.block(x,d,z+1.06*h,1.08*w,.7*w,.2*h,'c49a80')
        for j in range(r.choice((1,2,3))):
            b.add([(x+w*(a+.28*j-.28),d-.3*w-.04,z+h*q) for a,q in ((-.05,.35),(.05,.35),(.05,.75),(-.05,.75))],[(0,1,2,3)],r.choice(('6b6f7c','6b6f7c','ffc774')))
    monumenti(b,1/k,at)
    bd.put(b,name,X,D,Z,0.,haze=haze,flood=.26,paint=True,sky=.06)


def angelo(b, k, at):
    x, d, z = at(4.35,0.)                                       # the castle, and the eight-sided bell tower
    for a,w,h in ((-.2,.2,.3),(0.,.3,.2),(.2,.16,.34)):
        b.block(x+a*k,d-.1,z+.4*h*k,w*k,.2*k,h*1.2*k,'d9cdb8')
    x, d, z = at(5.35,0.)
    lathe(b,x,d-.2,[(z-.1*k,.07*k),(z+.4*k,.07*k),(z+.41*k,.085*k),(z+.44*k,.085*k),(z+.55*k,.01*k)],'f1e6d0',8)


def giovanni(b, k, at):
    x, d, z = at(-8.7,.45)                                      # the large, pale hospital
    b.block(x,d-.3,z+.14*k,1.05*k,.16*k,.42*k,'f7ede4')
    b.block(x,d-.42,z+.2*k,.3*k,.16*k,.54*k,'fbf5ee')
    for i in range(13):
        for j in range(4):
            b.block(x+(-.48+.08*i)*k,d-.3-.085*k-(.1*k if abs(i-6) < 2 else 0.),z+(.03+.08*j)*k,.032*k,.02,.036*k,'8f94a2')
    x, d, z = at(-7.4,.5)
    b.block(x,d-.2,z+.1*k,.3*k,.2*k,.24*k,'f7efe2')
    b.block(x+.18*k,d-.2,z+.22*k,.07*k,.07*k,.5*k,'f3e7d3')


borgo('Monte Sant’Angelo',gargano,3.7,6.7,95,3,0.,.13,.2,angelo)
borgo('San Giovanni Rotondo',gargano,-9.9,-6.4,80,8,.42,.66,.22,giovanni)
r = Random(21)
for u,top,h in ((-19.6,.4445,1.25),(-17.9,.4405,1.1),(-16.2,.4455,1.3),(-14.7,.441,1.12),(-13.1,.446,1.3),(-11.6,.441,1.1),(-10.2,.4455,1.22),(7.,.441,1.05),(8.3,.4455,1.2),(9.6,.4405,1.02),(11.3,.445,1.2),(13.,.441,1.08),(14.7,.4455,1.25),(16.6,.441,1.1),(18.4,.445,1.22)):
    x, d = campi.spot(u,top)
    z = campi.ground(x,d)
    k = lens.scale(d,z)
    bd.put(bd.turbine(h/k,angle=r.uniform(0,2),tone='fbfaf6'),'Pale %d'%round(10*u),x,d,z-.08,-.35+r.uniform(-.1,.1),haze=campi.air(d)*.6,paint=True,sky=.05)
for u,top in ((-12.4,.4495),(-4.6,.4485),(1.6,.449),(4.6,.443),(7.7,.4495),(12.2,.4495),(-7.4,.4445),(15.6,.4495),(-17.,.4495)):          # white farms in the fields
    x, d = campi.spot(u,top)
    z = campi.ground(x,d)
    k = 1/lens.scale(d,z)
    b = city_parts()
    b.block(0,0,.05*k,.42*k,.2*k,.16*k,'fbf6ea')
    b.block(-.15*k,.02*k,.1*k,.1*k,.1*k,.3*k,'f6efe0')
    b.block(.32*k,0,.03*k,.26*k,.18*k,.1*k,'f3e6d0')
    frieze(b,.32*k,0,[(.08*k,.3*k,.22*k),(.12*k,.2*k,.02*k)],'c08a68')
    bd.put(b,'Masseria %d'%round(10*u),x,d,z,-.3,haze=campi.air(d)*.7,flood=.3,paint=True,sky=.05)

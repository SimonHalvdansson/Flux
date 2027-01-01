"""Tours. The cathedral of Saint Gatien and the long stone bridge over the Loire, from above the northern bank just below the bridge.

The camera looks south-south-east (158 degrees), so the evening sun stands on the right. The river comes from the left. One unit is eight to nine
metres in the town, and about five for boats, trams and people. From left to right as on the map: the suspension footbridge, the cathedral, the two round towers
of the castle, Pont Wilson, the Charlemagne tower, the basilica of Saint Martin and the old quarter.
Liberties: the cathedral shows its west front, which really faces the right edge. The bridge leads away at 26 degrees to the picture, as it does to somebody
standing right of its head. The old quarter with its square has moved up to the quay. White cliffs with cave houses (upstream), the château with its square
gardens (downstream) and the keep (up the Indre) have moved in behind the Cher. The dance café by the water is invented.
Everything is drawn from memory.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import TreeSpan, aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, cible = 13.6, 3.3
pente = radians(pitch)
aim_camera(xyz(0.,-focus*cos(pente),cible+focus*sin(pente)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,cible))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, lathe, polygon, rings, strollers, tricolour

lens, plots, sort = bd.Lens(), Plots(), Random(1098)
EAU = -1.                                                # level of the river. The town stands at 0.


def feu(*args):
    """A light that the river does not mirror as a white blot."""
    lamp(*args).visible_glossy = False


# --- Materials ---------------------------------------------------------------------------
for name,tone,shade in (
        ('Enduit blanc','f8f3e8','ddd2bf'), ('Enduit crème','f5ead0','dac7a2'), ('Enduit sable','eedbb8','cfb688'), ('Enduit rose','ebcbb6','cc9f8a'), ('Enduit gris','dcd8ce','b8b2a6'),
        ('Pavé','b9ad9c','8f8574'), ('Pavé clair','d3c7b1','ad9f88'), ('Stabilisé','e0cfa8','bfa97c'), ('Asphalte','7d7a7e','62606a'), ('Herbe','8da552','627e3a'), ('Buis','5a7b3c','3d592b')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Tuffeau','f9f1e1','e2d3b6'), ('Tuffeau ancien','ecdfc5','cbb891'), ('Tuffeau gris','d5c9b2','ad9f86'), ('Pierre du quai','cdbfa2','9d8f71'), ('Moellon','b9ab90','8b7f67')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.6,2.8,3.1),.013)),True)
for name,tone,shade in (('Ardoise','5f6e84','424e62'), ('Ardoise bleue','6d80a0','4d5f7d'), ('Ardoise claire','8190a5','5e6c82'), ('Ardoise sombre','4e5a6e','363f50')):
    city_bond(surface(name,tone,.55,texture=(shade,(1.4,1.6,2.3),.013)),course=.07)
for name,tone,shade in (('Brique','bd6a50','8d4632'), ('Torchis crème','f5e8cc','dcc69e'), ('Torchis blanc','f8f3e7','dfd4bf'), ('Torchis ocre','ecc88a','cda161'), ('Torchis brique','cb8566','a55f47'),
                        ('Bois rouge','8f3a2c','65251b'), ('Bois brun','65452f','432a1b'), ('Bois gris','75838b','525e66'), ('Bois vert','4f7862','355641'), ('Bois','94694a','60402b'),
                        ('Plancher','c49a6c','946d45'), ('Goudron','4a3a30','2f2520'), ('Bois flotté','b3a38c','82745f')):
    surface(name,tone,.68,texture=(shade,(3.1,3.3,2.2),.008))
for name,tone,rough,metal in (('Zinc','9fadb9',.42,.4), ('Plomb','aab5bd',.5,.2), ('Fonte','3f4a4c',.45,.3), ('Acier','c3cacf',.4,.35), ('Argent','dfe5ea',.22,.75), ('Or','e6b553',.3,.65), ('Bronze','6f8f7c',.5,.4),
                              ('Toile','fbf4e2',.75,0.), ('Voile','fffdf6',.75,0.), ('Coque blanche','f8f5ec',.4,0.)):
    surface(name,tone,rough,metal)
surface('Ombre','3a3942',.8)
surface('Verre de lanterne','ffd795',.3,glow=2.4)
shader = surface('Vitrail','4d5d76',.22,.2,glow=.3).node_tree.nodes['Principled BSDF']
shader.inputs['Emission Color'].default_value = color('ffb464')
for frame,phase in moments:                              # church windows, dark by day
    key(shader.inputs['Emission Strength'],'default_value',dict(night=.8,dusk=.55,evening=.26,dawn=.2).get(phase,.02),frame)


# --- Geometry ----------------------------------------------------------------------------
class Cadre(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up. lean tips it over, as old houses do."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1., lean=(0.,0.)):
        super().__init__()
        self.into, self.at, self.lean, self.turn = into, (x,d,z), lean, turn
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def dehors(self, u, v, w=0.):
        """A point in the coordinates of whatever this frame stands in."""
        x, d, z = self.at
        u, v = u+self.lean[0]*w, v+self.lean[1]*w
        return x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w

    def point(self, u, v, w=0.):
        p = self.dehors(u,v,w)
        return self.into.point(*p) if isinstance(self.into,Cadre) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        a, b = self.lean
        self.into.add([(x+self.c*(u+a*w)-self.s*(v+b*w),d+self.s*(u+a*w)+self.c*(v+b*w),z+self.k*w) for u,v,w in vs],fs,m)


def doux(t):
    """A smooth step from 0 to 1, for numbers and arrays."""
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def entre(a, b, t):
    return tuple(p+(q-p)*t for p,q in zip(a,b))


def plat(f, u, y, z, w, h, m):
    """An upright pane in the plane v = y, centred on u, from z up."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def planche(f, low, m, t=.04):
    """A sloping board over four corners: left and right of the near edge, then of the far edge."""
    f.add([*low,*((u,v,w+t) for u,v,w in low)],((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),m)


def courbe(points, n=8):
    """A smooth line through a list of points."""
    q, out = [points[0],*points,points[-1]], []
    for a,b,c,e in zip(q,q[1:],q[2:],q[3:]):
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in range(len(b))))
    return out+[tuple(points[-1])]


# --- The lie of the land -----------------------------------------------------------------
sud_ = np.array(courbe([(-74.,30.),(-44.,17.),(-30.,10.5),(-20.,6.2),(-12.,3.2),(-4.,1.1),(4.,0.),(14.,-1.),(26.,-3.),(45.,-8.),(74.,-18.)]))
nord_ = np.array(courbe([(-74.,-30.),(-40.,-36.),(-24.,-40.),(-15.,-42.4),(-8.6,-43.4),(-3.,-42.),(1.5,-39.8),(6.5,-39.5),(11.5,-41.6),(18.,-44.4),(30.,-48.),(74.,-60.)]))


def sud(x):
    """The foot of the quay on the far side of the river."""
    return np.interp(x,sud_[:,0],sud_[:,1])


def nord(x):
    """The water's edge on the near side."""
    return np.interp(x,nord_[:,0],nord_[:,1])+.22*np.sin(.9*x+.4)+.11*np.sin(2.3*x)


# Sandbanks and islets: a line down the middle as (x, d, half width), the height above the water, and how flat the top is.
bancs = [(np.array(courbe(line,10)),h,p) for line,h,p in (
    ([(-14.6,-28.4,.3),(-10.6,-29.4,1.7),(-6.,-31.6,2.7),(-.6,-33.,3.1),(4.4,-32.9,2.4),(8.4,-31.,1.3),(11.4,-28.6,.3)],.2,2),  # the great bank before the café
    ([(2.6,-4.7,.2),(5.4,-5.3,.9),(8.6,-7.2,1.5),(12.,-9.6,1.3)],.15,2),                                                     # the tail of the lower island
    ([(8.2,-15.2,.3),(11.6,-16.6,1.7),(15.4,-18.8,2.4),(19.4,-22.,2.1),(23.,-25.6,.7)],.18,2),
    ([(13.4,-29.8,.4),(17.,-32.,1.8),(21.,-35.2,2.3),(25.5,-39.,1.4)],.2,2),
    ([(-11.2,-2.4,.3),(-8.2,-4.,1.2),(-4.9,-5.4,1.3),(-2.2,-6.6,.3)],.14,2),                                                 # above the bridge
    ([(-23.,-18.6,.6),(-20.2,-20.6,1.7),(-17.4,-23.8,1.8),(-15.8,-27.2,.5)],.18,2),
    ([(-6.6,-19.4,.2),(-4.6,-20.6,.8),(-2.2,-22.4,1.),(-.4,-24.8,.3)],.09,2),
    ([(-21.,-5.2,.6),(-17.4,-7.2,1.9),(-13.6,-9.6,1.7),(-10.8,-11.8,.5)],.46,4),                                               # Île Aucard
    ([(11.6,-9.4,.4),(14.8,-10.6,1.7),(19.,-13.,2.1),(23.,-16.6,1.3)],.46,4))]                                                 # Île Simon


def lit(x, d):
    """The river bed and the near bank, in metres above the water."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    X, D = x.ravel(), d.ravel()
    grain, fin = bd._fractal(.5*X,.9*D,31,3), bd._fractal(1.7*X,2.6*D,37,3)
    out = np.full(X.shape,-.5)
    for line,h,p in bancs:
        near = np.nonzero((X > line[:,0].min()-2.5)&(X < line[:,0].max()+2.5)&(D > line[:,1].min()-2.5)&(D < line[:,1].max()+2.5))[0]
        for part in np.array_split(near,max(1,len(near)//4000)):
            r = np.min(np.hypot(X[part,None]-line[:,0],D[part,None]-line[:,1])/line[:,2],axis=1)*(1.+.34*grain[part])
            out[part] = np.maximum(out[part],np.where(r < 1.,h*(1.-np.minimum(r,1.)**p),-.5*np.minimum(1.,(r-1.)/.7)))
    t = nord(X)-D                                         # the near bank: a strip of sand, then grass
    out = np.maximum(out,np.where(t < 0.,.4*t,.16*doux(t/1.1)+.36*doux((t-.8)/1.6)+.5*doux((t-9.)/8.)))
    out = out+np.where(out > -.3,.055*fin*np.minimum(1.,(out+.3)/.3),0.)
    return float(out[0]) if x.ndim == 0 else out.reshape(x.shape)


ville = bd.City('Tours',1098,near=17.,far=80.,top=.4315,level=0.,turn=.2,shrink=.36,cell=(8.4,7.),storey=.48,pitch=.37,street=.52,haze=(.05,.36),paint=62.,start=17.)
QUAI = 1.6                                               # width of the lower quay
BAS = -.52                                               # and its height


def sol(x, d):
    """Height of the ground anywhere."""
    o = d-float(sud(x))
    return EAU+lit(x,d) if o < 0. else BAS if o < QUAI else ville.ground(x,d)


def nappe(name, xs, ds, hauteur, garder, m, **champs):
    """A smooth sheet over the rows xs and ds, where garder says so. champs are numbers for its material."""
    X, D = np.meshgrid(xs,ds,indexing='ij')
    Z, bon, n = hauteur(X,D), garder(X,D), len(ds)
    use = (bon[:-1,:-1]|bon[1:,:-1]|bon[1:,1:]|bon[:-1,1:])&(np.abs(X[1:,1:]) < np.array([lens.reach(max(d,-72.))+5. for d in ds[1:]]))
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    ob = mesh(name,[xyz(*p) for p in np.stack((X,D,Z),-1).reshape(-1,3)[used].tolist()],back.reshape(-1,4).tolist(),m,True)
    for label,f in champs.items():
        ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',np.clip(f(X,D),0.,1.).ravel()[used].astype(np.float32))
    return ob


def tissu(g):
    """Shorthands for a material: a number stored on the mesh, noise stretched along the picture, and two tones mottled into each other."""
    place = g.node('NewGeometry').outputs['Position']
    def champ(label):
        return g.node('Attribute',attribute_name=label).outputs['Fac']
    def bruit(kx, kd, low=.36, high=.64, detail=4.):
        axes = [g.node('VectorMath',place,tuple(k*v for v in xyz(*axis)),operation='DOT_PRODUCT').outputs['Value'] for axis,k in (((1.,0.,0.),kx),((0.,1.,0.),kd))]
        return g.node('MapRange',g.node('TexNoise',g.node('CombineXYZ',*axes).outputs[0],None,1.,detail,.55).outputs[0],low,high).outputs[0]
    return champ, bruit, lambda a,b,kx,kd: g.blend(bruit(kx,kd),color(a),color(b))


# --- The river ---------------------------------------------------------------------------
group('09  •  La Loire')
A, B = (-20.6,-43.4), (1.3,.6)                           # Pont Wilson, from the near bank to the far one
PONT, CAP = hypot(B[0]-A[0],B[1]-A[1]), atan2(B[1]-A[1],B[0]-A[0])
PILE, CULEE, ARCHES = .5, .45, 15
TRAVEE = (PONT-2*CULEE-(ARCHES-1)*PILE)/ARCHES
piles = [CULEE+(i+1)*TRAVEE+(i+.5)*PILE for i in range(ARCHES-1)]   # the middles of the piers, along the bridge
# What is under way, as (x, d, heading, length, strength of the wake).
routes = [(3.4,-22.2,2.55,7.6,.7), (7.6,-10.6,2.9,3.4,.45)]
tourbillons = [(-2.6,-13.6,1.5,1.), (12.4,-24.6,1.9,-1.), (-11.4,-24.6,1.3,1.), (9.6,-20.8,1.2,-1.), (-7.6,-36.6,1.5,1.), (10.4,-36.4,1.4,1.)]


def eau_vive(X, D):
    """White water behind the piers of the bridge and the boats under way."""
    a, o = (X-A[0])*cos(CAP)+(D-A[1])*sin(CAP), (X-A[0])*sin(CAP)-(D-A[1])*cos(CAP)     # along the bridge, and downstream of it
    out = np.zeros(X.shape)
    for u in piles:
        q = o-1.5
        bras = np.exp(-((np.abs(a-u)-.2-.1*np.maximum(0.,q))/(.1+.04*np.maximum(0.,q)))**2)*np.exp(-np.maximum(0.,q)/2.6)*(q > -.4)
        out = np.maximum(out,.62*bras)
    for x,d,cap,l,force in routes:
        s, v = (X-x)*cos(cap)+(D-d)*sin(cap), np.abs((D-d)*cos(cap)-(X-x)*sin(cap))
        q = .5*l-s
        bras = np.exp(-((v-.1*l*np.minimum(1.,q/(.2*l))-.16*np.maximum(0.,q-.1*l))/(.1+.03*np.maximum(0.,q)))**2)*np.exp(-np.maximum(0.,q)/(1.2*l))
        suite = np.exp(-(v/(.08*l+.07*np.maximum(0.,q-l)))**2)*np.exp(-np.maximum(0.,q-l)/(.7*l))*(q > .96*l)
        out = np.maximum(out,force*np.where((q > -.15)&(q < 5.*l),np.maximum(.85*bras,suite),0.))
    return out


def remous(X, D):
    """Slow eddies and streaks in the current."""
    fil = bd._fractal(.13*X+.1*D,.75*D+.25*X,47,4)
    out = .5+1.2*fil
    for x,d,r,k in tourbillons:
        a, t = np.hypot(X-x,(D-d)*1.15)/r, np.arctan2(D-d,X-x)
        out = out+np.exp(-a*a)*.7*np.cos(2.*t*k+5.5*np.log(a+.12))
    return .5*np.clip(out,0.,1.)


def loire():
    g = bd._Graph(material('Fjord'))
    champ, bruit, _ = tissu(g)
    bs, tree = g.bs, g.nt
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.11),('Metallic',.2)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('2f6d86'), color('5f9fb2')
    out = ramp.outputs[0]
    for label,tone in (('Remous','86bccb'),('Haut-fond','c9b98a')):
        out = g.blend(champ(label),out,color(tone))
    g.set(bs.inputs['Base Color'],out)
    path = g.node('MixRGB',None,champ('Soleil'),champ('Aube'))    # below the setting sun, and at dawn below the rising one
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
        key(bs.inputs['Emission Color'],'default_value',color('ffcb8f',dict(dawn=.45,evening=.8,dusk=.12).get(phase,0.)),frame)
    g.set(bs.inputs['Emission Strength'],g.math('MULTIPLY',path.outputs[0],bruit(1.5,4.8,.52,.7,2.2)))
    ecume = g.math('MULTIPLY',champ('Ecume'),bruit(2.6,4.4,.3,.6))
    g.set(tree.nodes['Material Output'].inputs['Surface'],g.node('MixShader',ecume,bs.outputs[0],g.node('BsdfDiffuse',color('f4fafa')).outputs[0]).outputs[0])

    def eclat(at):
        return lambda X,D: np.exp(-((X*np.vectorize(lens.scale)(D,EAU)-at)/(1.1-.02*D))**2)*np.interp(D,(-44.,-26.,-6.),(.15,.7,1.))
    onde = lambda X,D: EAU+.011*np.sin(1.1*X+2.7*D+.7*np.sin(.7*X-.6*D))+.007*np.sin(.9*X-4.6*D+.5*np.cos(1.4*X))
    nappe('La Loire',np.arange(-52.,52.1,.32),np.concatenate([np.arange(-62.,-20.,.3),np.arange(-20.,24.,.36)]),onde,
          lambda X,D: (D < sud(X)+.5)&(lit(X,D) < .1),'Fjord',Remous=remous,Ecume=eau_vive,Soleil=eclat(sunset),Aube=eclat(sunrise),
          **{'Haut-fond':lambda X,D: .82*doux((lit(X,D)+.42)/.42)})


chemin = courbe([(-46.,-47.),(-30.,-48.6),(-19.,-50.4),(-11.,-51.6),(-5.,-52.8),(1.,-53.4),(7.5,-52.6),(14.,-52.4),(22.,-54.6),(34.,-58.),(50.,-63.)])   # the path of the cyclists
sentiers = [(chemin,.62), (courbe([(5.6,-52.7),(5.,-50.4),(4.6,-48.6),(4.4,-46.6)]),.5), (courbe([(-7.6,-52.2),(-8.6,-49.),(-8.8,-46.),(-7.4,-43.4)]),.34),
            (courbe([(12.6,-52.4),(13.,-49.6),(12.4,-46.),(11.4,-43.2)]),.32)]


def pres_de(lignes, X, D):
    """Distance from the nearest of some lines, as a share of their half width."""
    out = np.full(X.shape,9.)
    for line,w in lignes:
        for (a,b),(c,e) in zip(line,line[1:]):
            t = np.clip(((X-a)*(c-a)+(D-b)*(e-b))/max(1e-9,(c-a)**2+(e-b)**2),0.,1.)
            out = np.minimum(out,np.hypot(X-a-t*(c-a),D-b-t*(e-b))/w)
    return out


def sables():
    """Pale sand with a damp edge. Grass takes over where it lies high."""
    g = bd._Graph(surface('Sable de Loire','f1e4c4',.92))
    champ, bruit, tons = tissu(g)
    out = g.blend(g.math('MULTIPLY',bruit(1.3,7.5,.42,.6),.42),tons('fbf0d2','f0ddb0',.5,1.3),color('dcc797'))
    herbe = g.math('MULTIPLY_ADD',bruit(2.2,3.4,.2,.8),.7,champ('Herbage'))
    herbe = g.node('MapRange',herbe,.72,.98).outputs[0]
    out = g.blend(herbe,out,g.blend(bruit(.32,.7,.42,.6),g.blend(bruit(.6,1.1,.5,.72),tons('7c9a45','97b058',2.6,4.),color('b0b866')),tons('66853c','7d9a48',3.,5.)))
    out = g.blend(champ('Sentier'),out,tons('e6d6b1','cdb98d',1.8,2.8))
    humide = g.math('MULTIPLY',champ('Humide'),.6)
    g.set(g.bs.inputs['Base Color'],g.blend(humide,out,color('9c8659')))
    g.set(g.bs.inputs['Roughness'],g.math('MULTIPLY_ADD',humide,-.75,.92))
    def herbage(X, D):
        h = lit(X,D)
        return doux((h-.24)/.22)*(.75+.5*bd._fractal(.6*X,.9*D,53,3))+.55*doux((bd._fractal(.8*X,1.6*D,59,3)-.2)/.2)*doux((h-.12)/.08)+.6*doux((nord(X)-D-3.)/2.)
    champs = dict(Humide=lambda X,D: doux((.1-lit(X,D))/.12),Herbage=herbage,Sentier=lambda X,D: doux((1.15-pres_de(sentiers,X,D))/.3))
    haut = lambda X,D: EAU+lit(X,D)
    nappe('Fine shingle',np.arange(-27.,27.1,.2),np.arange(-38.4,-1.,.2),haut,lambda X,D: (lit(X,D) > -.1)&(D < sud(X)-.4),'Sable de Loire',**champs)
    nappe('Shore',np.arange(-34.,34.1,.26),np.linspace(-70.,-38.4,144),haut,lambda X,D: lit(X,D) > -.1,'Sable de Loire',**champs)


loire()
sables()

# --- The quay ----------------------------------------------------------------------------
group('10  •  Les quais')
rive = [(x,float(sud(x))) for x in np.arange(-56.,56.1,.8).tolist()]
rive = [(x,d,*(lambda a,b,l: (-b/l,a/l))(e-c,h-g,hypot(e-c,h-g))) for (x,d),(c,g),(e,h) in zip(rive,rive[:1]+rive,rive[1:]+rive[-1:])]   # with the bearing inland


def bati(x, d):
    """Where the far town may stand."""
    return d > 17. and d-float(sud(x)) > 13.


def profil(p, rows, m, i0=0, i1=len(rive)-1):
    """Sweep a section of (metres inland, height) along the quay."""
    for (x,d,a,b),(u,v,e,f) in zip(rive[i0:i1],rive[i0+1:i1+1]):
        for (o,z),(q,h) in zip(rows,rows[1:]):
            p.face([(x+o*a,d+o*b,z),(u+o*e,v+o*f,z),(u+q*e,v+q*f,h),(x+q*a,d+q*b,h)],m)


p = city_parts()
profil(p,[(0.,-2.3),(0.,BAS-.02)],'Pierre du quai')
profil(p,[(-.05,BAS-.1),(-.05,BAS+.03),(.3,BAS+.03),(.3,BAS-.05)],'Tuffeau ancien')
profil(p,[(QUAI,BAS-.2),(QUAI+.14,-.02)],'Pierre du quai')
profil(p,[(QUAI+.1,-.06),(QUAI+.1,.03),(QUAI+.15,.03),(QUAI+.15,.2),(QUAI+.1,.2),(QUAI+.1,.25),(QUAI+.36,.25),(QUAI+.36,-.05)],'Tuffeau ancien')
p.draw('Murs des quais',0,0,0)


def parterre(name, offsets, finish, enfoncer=lambda x,d: 0.):
    """Ground along the quay between lines at these distances inland. finish(x, d, o) names the material of a cell, or None for a hole."""
    n, points = len(offsets), [(x+o*a,d+o*b) for x,d,a,b in rive for o in offsets]
    fs, ids, slots = [], [], {}
    for i in range(len(rive)-1):
        for j in range(n-1):
            x, d = (points[i*n+j][k]*.5+points[(i+1)*n+j+1][k]*.5 for k in (0,1))
            if (m := finish(x,d,.5*(offsets[j]+offsets[j+1]))):
                fs.append((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1))
                ids.append(slots.setdefault(m,len(slots)))
    return mesh(name,[xyz(x,d,(BAS if o < QUAI+.05 else ville.ground(x,d))-enfoncer(x,d)) for (x,d),o in zip(points,offsets*len(rive))],fs,list(slots),indices=ids)


ROUTE = 3.3, 4.8                                         # the road on the quay, inland from the water
parterre('Road bed',[.25,QUAI+.03],lambda x,d,o: 'Pavé')
parterre('Road bed',[QUAI+.3,2.6,ROUTE[0],ROUTE[1],5.7,6.6,7.6,8.6,9.6,10.6,11.6,12.6,13.6,14.8,16.,17.4,19.,21.,23.5,26.],
         lambda x,d,o: 'Stabilisé' if o < ROUTE[0] else 'Asphalte' if o < ROUTE[1] else 'Pavé clair',lambda x,d: .22*float(doux((d-17.)/2.)) if bati(x,d) else 0.)

# --- Pont Wilson -------------------------------------------------------------------------
group('11  •  Pont Wilson')
LARGE = 1.2                                              # half the width of the roadway


def tablier(u):
    """Height of the roadway, u metres from the near bank."""
    return .14+.36*sin(pi*min(1.,max(0.,u/PONT))) if u < PONT else .14-.11*float(doux((u-PONT)/3.))


def pont_wilson(p):
    """Fifteen flat arches on pointed piers."""
    q, H, m = Cadre(p,*A,0.,CAP), LARGE, 'Tuffeau ancien'
    arches = [(CULEE+i*(TRAVEE+PILE),CULEE+i*(TRAVEE+PILE)+TRAVEE) for i in range(ARCHES)]
    cuts = sorted({round(u,4) for u in [i*PONT/60 for i in range(61)]+[a+(b-a)*(1-cos(pi*k/14))/2 for a,b in arches for k in range(15)]}|{-7.,-3.5,PONT+1.2,PONT+2.4,PONT+3.4})
    base = EAU+.3
    for s,t in zip(cuts,cuts[1:]):
        if t-s < .002:
            continue
        lo, vide = (-2.4,-2.4), next((g for g in arches if g[0] < (s+t)/2 < g[1]),None)
        if vide:
            i, j = vide
            fleche = tablier((i+j)/2)-.3-base
            lo = tuple(base+fleche*sqrt(max(0.,1.-((2*u-i-j)/(j-i))**2)) for u in (s,t))
            q.face([(s,H,lo[0]),(t,H,lo[1]),(t,-H,lo[1]),(s,-H,lo[0])],m)
        hi = tablier(s), tablier(t)
        q.face([(s,-H,lo[0]),(t,-H,lo[1]),(t,-H,hi[1]),(s,-H,hi[0])],m)
        q.face([(t,H,lo[1]),(s,H,lo[0]),(s,H,hi[0]),(t,H,hi[1])],m)
        for a,b,z,tone in ((-H,-.68,.05,'Pavé clair'),(-.68,.68,0.,'Asphalte'),(.68,H,.05,'Pavé clair')):
            q.face([(s,a,hi[0]+z),(t,a,hi[1]+z),(t,b,hi[1]+z),(s,b,hi[0]+z)],tone)
        for v in (-.68,.68):                              # kerbs
            k = [(s,v,hi[0]),(t,v,hi[1]),(t,v,hi[1]+.05),(s,v,hi[0]+.05)]
            q.face(k if v > 0 else k[::-1],'Tuffeau')
        if s > -.01 and t < PONT+2.5:
            for v in (-1,1):                              # the parapet on its string course
                for z0,z1,y0,y1,tone in ((-.08,.03,H-.1,H+.08,'Tuffeau'),(.03,.3,H-.12,H+.02,m),(.3,.37,H-.15,H+.05,'Tuffeau')):
                    y = sorted((v*y0,v*y1))
                    q.add([(u,y_,tablier(u)+h) for h in (z0,z1) for y_ in y for u in (s,t)],((4,5,7,6),(0,1,5,4),(3,2,6,7),(1,0,2,3)),tone)
    for v in (-.42,-.2,.2,.42):                           # the rails of the tram
        for s,t in zip(cuts,cuts[1:]):
            q.face([(s,v-.018,tablier(s)+.006),(t,v-.018,tablier(t)+.006),(t,v+.018,tablier(t)+.006),(s,v+.018,tablier(s)+.006)],'Fonte')
    for i,j in arches:
        q.face([(i,-H,-2.4),(i,H,-2.4),(i,H,base),(i,-H,base)],m)
        q.face([(j,H,-2.4),(j,-H,-2.4),(j,-H,base),(j,H,base)],m)
        fleche = tablier((i+j)/2)-.3-base
        for f,u in ((q,(i+j)/2),(Cadre(q,PONT,0,0,pi),PONT-(i+j)/2)):
            archivolt(f,u,-H-.035,base,(j-i)/2,fleche,.13,.045,'Tuffeau',14)
    for u in piles:
        for v in (-1,1):
            plan = [(u-.25,v*H),(u,v*(H+.62)),(u+.25,v*H)]
            rings(q,[[(g,h,z) for g,h in plan][::-v] for z in (-2.4,-.3)],m)
            top = [(u-.3,v*H,-.3),(u,v*(H+.7),-.3),(u+.3,v*H,-.3),(u,v*H,.06)]
            for g,h in ((0,1),(1,2)):
                tri = [top[g],top[h],top[3]]
                q.face(tri if v < 0 else tri[::-1],'Tuffeau')
            q.face([top[0],top[2],top[1]] if v < 0 else [top[0],top[1],top[2]],'Tuffeau')
    return q


p = city_parts()
pont = pont_wilson(p)
p.draw('Pont Wilson',0,0,0)

# --- Houses ------------------------------------------------------------------------------
group('12  •  Maisons')
vitres = 'cool','cool','smoke','curtain','cool','honey','smoke','amber','cool','cool'
volets = 'f3efe4','d9dcd8','8fa3ad','c9cfc6','7d94a3','a9b7a6'
stores = 'b8402f','2f6b52','d3963a','34608a','8c2f3c','c8693a','e6dcc4'
ardoises = 'Ardoise','Ardoise bleue','Ardoise sombre','Ardoise','Ardoise claire'
enduits = 'Tuffeau','Enduit blanc','Tuffeau ancien','Enduit crème','Tuffeau','Enduit sable','Enduit gris','Tuffeau','Enduit rose'
colombes = (('Bois brun','Torchis crème'), ('Bois rouge','Torchis blanc'), ('Bois gris','Torchis blanc'), ('Bois brun','Torchis brique'),
            ('Bois vert','Torchis crème'), ('Bois rouge','Torchis ocre'), ('Bois brun','Torchis blanc'))


def trait(f, y, a, b, e, m):
    """A flat bar on the wall, from a to b in (u, z)."""
    k = .5*e/hypot(b[0]-a[0],b[1]-a[1])
    n = -(b[1]-a[1])*k, (b[0]-a[0])*k
    f.face([(a[0]-n[0],y,a[1]-n[1]),(b[0]-n[0],y,b[1]-n[1]),(b[0]+n[0],y,b[1]+n[1]),(a[0]+n[0],y,a[1]+n[1])],m)


def croisee(f, u, y, z, w, h, cadre, soin=1, volet=None):
    """A casement. soin 2 adds the sill, the mullion and a transom."""
    plat(f,u,y-.01,z-.025,w+.05,h+.05,cadre)
    plat(f,u,y-.018,z,w,h,sort.choice(vitres))
    if volet:
        for s in (-1,1):
            plat(f,u+s*.79*w,y-.02,z,.5*w,h,volet)
    if soin > 1:
        f.block(u,y-.03,z-.03,w+.1,.05,.028,cadre)
        plat(f,u+.004,y-.024,z,.014,h,'Enduit blanc')
        plat(f,u,y-.024,z+.66*h,w,.014,'Enduit blanc')


def colombage(f, w, y, z, h, n, bois, motif):
    """A storey of timber framing: windows over a row of crosses, lozenges or struts."""
    for t,e in ((.056,.045),(.41,.03),(.955,.04)):
        f.block(0,y-.008,z+t*h,w,.024,e,bois)
    pas = w/n
    for i in range(n+1):
        plat(f,(i/n-.5)*(w-.04),y-.012,z,.036,h,bois)
    for i in range(n):
        u, a, b, c = (i+.5)*pas-w/2, .5*pas-.03, z+.06*h, z+.39*h
        croisee(f,u,y-.004,z+.46*h,.58*pas,.44*h,bois)
        if motif == 'croix':
            for s in (-1,1):
                trait(f,y-.01-.002*s,(u-s*a,b),(u+s*a,c),.026,bois)
        elif motif == 'losange':
            m = (b+c)/2
            for e,g in (((u-a,m),(u,b)),((u,b),(u+a,m)),((u+a,m),(u,c)),((u,c),(u-a,m))):
                trait(f,y-.01,e,g,.026,bois)
        else:
            s = 1 if i < n/2 else -1
            trait(f,y-.01,(u-s*a,b),(u+s*a,c),.03,bois)


def batiere(q, w, l, h, rise, m, mur, over=.08, rive_=.03, trim='Zinc', dick=.035):
    """A gabled roof over a body w x l, its ridge along u and its wall plate at h."""
    a, b, k = w/2, l/2, 2*rise/l
    A_, B_, e, top = a+rive_, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A_,-s*B_,e),(s*A_,-s*B_,e),(s*A_,0,top),(-s*A_,0,top)],m)
        q.face([(-s*A_,-s*B_,e-dick),(s*A_,-s*B_,e-dick),(s*A_,-s*B_,e),(-s*A_,-s*B_,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],mur)
        for t in (-1,1):
            v = [(s*A_,-t*s*B_,e-dick),(s*A_,0,top-dick),(s*A_,0,top),(s*A_,-t*s*B_,e)]
            q.face(v if t > 0 else v[::-1],trim)


def coque(q, w, l, rows, m):
    """A hipped roof from (height, inset) courses, on both sides alike."""
    rings(q,[[(u*max(.012,w/2-r),v*max(.012,l/2-r),z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in rows],m)


def lucarne(q, u, b, h, k, t, w, f, mur, toit, cadre='Tuffeau'):
    """A gabled dormer on the slope above v = -b, t of the way up."""
    v = -b*(1-t)-.01
    z, first = h+k*(v+b), f+.46*w
    dos, fond, e, o = v+f/k, v+first/k, w/2+.03, z+f-.02
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+first),(u-w/2,v,z+f)],mur)
    q.face([(u+w/2,v,z),(u+w/2,dos,z+f),(u+w/2,v,z+f)],mur)
    q.face([(u-w/2,v,z+f),(u-w/2,dos,z+f),(u-w/2,v,z)],mur)
    q.face([(u+e,v-.04,o),(u+e,dos,o),(u,fond,z+first+.02),(u,v-.04,z+first+.02)],toit)
    q.face([(u,v-.04,z+first+.02),(u,fond,z+first+.02),(u-e,dos,o),(u-e,v-.04,o)],toit)
    plat(q,u,v-.01,z+.08*f,.74*w,.88*f,cadre)
    plat(q,u,v-.018,z+.14*f,.56*w,.76*f,sort.choice(vitres))


def souche(q, u, v, z0, z1, w=.13, l=.3, m=None):
    """A broad chimney stack with its pots."""
    q.block(u,v,(z0+z1)/2,w,l,z1-z0,m or sort.choice(('Brique','Tuffeau','Tuffeau ancien')))
    q.block(u,v,z1,w+.05,l+.05,.03,'Tuffeau')
    for i in (-1,1):
        q.vertical(u,v+i*.24*l,z1,z1+.09,.03,'b5694a',.024,5)


def vitrine(f, u, y, w, h, tone, store=True):
    """A shopfront with its awning."""
    plat(f,u,y-.012,.02,w,h,tone)
    plat(f,u,y-.02,.1,.86*w,.62*h,sort.choice(('honey','amber','honey','cool')))
    f.block(u,y-.03,.86*h,w,.06,.1*h,tone)
    if store:
        f.face([(u-.48*w,y-.24,.6*h),(u+.48*w,y-.24,.6*h),(u+.48*w,y-.03,.8*h),(u-.48*w,y-.03,.8*h)],tone)
        f.face([(u-.48*w,y-.24,.55*h),(u+.48*w,y-.24,.55*h),(u+.48*w,y-.24,.6*h),(u-.48*w,y-.24,.6*h)],'Toile')


def maison(p, x, d, w, l, n, turn=0., *, bois=None, mur='Tuffeau', toit='Ardoise', forme='batiere', raide=.62, lucarnes=0,
           boutique=False, souches=1, motif='croix', soin=1, volet=None, z=None, s=.52, lean=(0.,0.), cadre='Tuffeau', flancs=True):
    """A town house, w wide and l deep, with n storeys of s. Its front looks to -v. bois paints a timber front."""
    q = Cadre(p,x,d,ville.ground(x,d) if z is None else z,turn,1.,lean)
    a, b, h, jut = w/2, l/2, n*s, .045 if bois else 0.
    q.block(0,0,h/2-.3,w,l,h+.6,mur)
    for k in range(4):
        if cos(turn+k*pi/2) < .08 or k%2 and not flancs:
            continue
        f = Cadre(q,0,0,0,k*pi/2)
        span, out = (l,a) if k%2 else (w,b)
        baies = max(1 if k%2 else 2,round(span/(.62 if k%2 else .46)))
        pas = span/baies
        plat(f,0,-out-.006,-.3,span,.36,'Moellon')
        for j in range(n):
            front, y = k%2 == 0, -out-(jut*j if k == 0 else 0.)
            if j == 0 and boutique and k == 0:
                m = max(1,round(w/.75))
                tone = sort.choice(stores)
                for i in range(m):
                    vitrine(f,(i+.5)*w/m-w/2,-out,.9*w/m,s,tone,sort.random() < .7)
            elif bois and front and j:
                if jut and k == 0:
                    f.block(0,-out-jut*j/2,(j+.5)*s,w,jut*j,s,mur)
                colombage(f,w,y,j*s,s,baies,bois,motif)
            else:
                for i in range(baies):
                    if k%2 and sort.random() < .35:
                        continue
                    croisee(f,(i+.5)*pas-span/2,y,(j+.2)*s,.42*pas,.62*s,cadre,soin if front else 1,volet if j and front else None)
        if soin > 1 and not k%2 and not bois:
            for j in range(1,n):
                plat(f,0,-out-.008,j*s-.02,w,.035,cadre)
    q.block(0,-jut*(n-1)/2,h-.03,w+.03,l+.06+jut*(n-1),.06,cadre if not bois else bois)
    q, l = Cadre(q,0,-jut*(n-1)/2), l+jut*(n-1)           # the roof covers the jetties too
    b = l/2
    if forme == 'pignon':                                 # the gable faces the street
        rise = raide*w*1.25
        batiere(Cadre(q,0,0,0,pi/2),l,w,h,rise,toit,mur,.05,.05,bois or 'Zinc')
        for t in (0,pi):
            if cos(turn+t) > .08:
                f, y = Cadre(q,0,0,0,t), -b-.012
                for u,o in ((-.2,.1),(.2,.1),(0.,.46)):
                    croisee(f,u*w,y+.008,h+o*rise,.2*w if o < .4 else .16*w,.24*rise,bois or cadre)
                if bois:
                    plat(f,0,y-.006,h+.38*rise,.62*w,.04,bois)
                    trait(f,y-.0145,(-.46*w,h+.02),(0.,h+.96*rise),.045,bois)
                    trait(f,y-.019,(0.,h+.96*rise),(.46*w,h+.02),.045,bois)
        if souches:
            souche(q,sort.choice((-.3,.3))*w,sort.uniform(-.2,.3)*l,h+.2*rise,h+rise+.14)
        return q
    k = 0.
    if forme == 'mansarde':
        rise = .52*l
        coque(q,w,l,[(h,-.06),(h+.02,-.05),(h+.66*rise,.2),(h+.67*rise,.17),(h+rise,min(.62*b,a-.03))],toit)
        for t in range(4):
            if cos(turn+t*pi/2) > .2 and (flancs or t%2 == 0):
                g, span, out = Cadre(q,0,0,0,t*pi/2), *((l,a) if t%2 else (w,b))
                m = max(1,round(span/.56))
                for i in range(m):
                    u = ((i+.5)/m-.5)*(span-.2)
                    g.block(u,-out+.1,h+.34*rise,.25,.26,.52*rise,cadre)
                    g.block(u,-out+.09,h+.62*rise,.31,.32,.04,'Zinc')
                    plat(g,u,-out-.04,h+.14*rise,.16,.4*rise,sort.choice(vitres))
    elif forme == 'croupe':
        rise = raide*l
        coque(q,w,l,[(h-.03,-.07),(h,-.06),(h+rise,b-.02)] if w > l+.2 else [(h-.03,-.07),(h,-.06),(h+rise*min(1.,w/l),a-.02)],toit)
        k = rise/b if w > l+.2 else 0.
    else:
        rise = raide*l
        batiere(q,w,l,h,rise,toit,mur)
        k = 2*rise/l
        if flancs:
            for t in (1,3):
                if cos(turn+t*pi/2) > .2:
                    croisee(Cadre(q,0,0,0,t*pi/2),0,-a,h+.2*rise,.15*l,.26*rise,cadre)
    if k and lucarnes:
        reste = w-(1.1*b if forme != 'batiere' else .2)
        m = max(1,min(lucarnes,int(reste/.4))) if reste > .3 else 0
        for i in range(m):
            for g,facing in ((q,cos(turn)),(Cadre(q,0,0,0,pi),-cos(turn))):
                if facing > .15:
                    lucarne(g,((i+.5)/m-.5)*reste,b,h,k,.1,.28,.32,cadre if not bois else mur,toit,bois or cadre)
    for i in range(souches):
        t = (-1,1)[i%2]
        souche(q,t*(a-.09) if forme in ('batiere','croupe') else t*.5*a,sort.uniform(-.1,.2)*l,h+.4*rise,h+rise+sort.uniform(.08,.22))
    return q


def rang(p, seed, a, b, large=(1.1,1.7), fond=(1.6,2.1), etages=(3,3,3,4), *, bois=0., boutique=0., soin=1, raide=(.58,.74),
         formes=('batiere','batiere','croupe','mansarde','batiere','pignon'), vide=0., s=(.48,.54)):
    """Houses side by side from a to b, with their fronts on the right-hand side of that line."""
    r = Random(seed)
    L, t = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
    ligne = Cadre(p,*a,0.,t)
    parts = [r.uniform(*large)]
    while sum(parts) < L-.5*large[0]:
        parts.append(r.uniform(*large))
    k, u, avant, lots = L/sum(parts), 0., None, []
    for w in parts:
        w *= k
        l, n = r.uniform(*fond), r.choice(etages)
        x, d, _ = ligne.point(u+w/2,l/2+r.uniform(0.,.06))
        u += w
        if r.random() < vide or not plots.fits(x,d,.8*w,.8*l,t):
            lots.append(None)
            continue
        plots.reserve(x,d,w,l,t,fixed=True)
        look = dict(toit=r.choice(ardoises),forme=r.choice(formes),raide=r.uniform(*raide),lucarnes=r.choice((0,1,2,2,3)),souches=r.choice((1,1,2)),
                    boutique=r.random() < boutique,soin=soin,s=r.uniform(*s))
        if r.random() < bois:
            tone, mur = r.choice([c for c in colombes if c[0] != avant])
            avant = tone
            look.update(bois=tone,mur=mur,motif=r.choice(('croix','losange','echarpe','croix')),lean=(r.uniform(-.02,.02),r.uniform(-.01,.01)),
                        forme=r.choice(('pignon','batiere','pignon')))
        else:
            avant = r.choice([m for m in enduits if m != avant])
            look.update(mur=avant,volet=r.choice(volets) if r.random() < .5 else None,cadre=r.choice(('Tuffeau','Enduit blanc')))
        lots.append((x,d,w-.01,l,n,t,look))
    for avant,lot,suite in zip([None,*lots],lots,[*lots[1:],None]):
        if lot:                                           # windows on a flank only where the neighbour is missing
            maison(p,*lot[:6],flancs=not (avant and suite),**lot[6])


def front(x, o):
    """The point o metres inland from the water, on the line of the quay at x."""
    return x, float(sud(x))+o


p = city_parts()
quai = dict(large=(1.15,1.75),fond=(1.7,2.1),soin=2,etages=(3,3,4,3),boutique=.3)
for i,(x0,x1) in enumerate(((-28.,-20.4),(-19.8,-12.6),(-12.,-5.7),(13.2,19.6),(20.2,28.))):
    rang(p,500+i,front(x0,5.7),front(x1,5.7),**quai)
p.draw('Quai • maisons',0,0,0)
p = city_parts()
for i,(a,b) in enumerate((((-28.,17.),(-20.,14.3)),((-19.2,14.),(-10.8,11.4)),((-28.,20.6),(-19.4,17.8)),((-18.6,17.6),(-12.6,15.8)),   # behind them, left
                          ((3.75,9.2),(5.,9.2)),((4.3,16.6),(3.9,11.2)),((1.5,9.6),(1.9,16.6)),((-.6,16.4),(1.2,16.4)),                  # along Rue Nationale
                          ((6.8,12.),(12.,12.2)),((12.8,9.2),(19.6,8.6)),((20.4,8.6),(28.,7.8)),((13.,12.6),(20.4,12.2)),((21.,12.2),(28.,11.4)),((11.6,15.4),(17.,15.4)))):
    rang(p,520+i,a,b,soin=1,boutique=.3,bois=.25 if a[0] > 6. else 0.)
bd.veil(p,.03)
p.draw('Vieille ville • maisons',0,0,0)

p = city_parts()                                         # the old quarter: timber fronts round three sides of a square full of tables
PLACE = (6.1,5.2), (7.5,8.5), (10.9,8.5), (12.5,5.2)
for i,(a,b) in enumerate(zip(PLACE,PLACE[1:])):
    rang(p,560+3*i,a,b,(.95,1.25),(1.6,1.9),(3,4,3),bois=.85,boutique=.9,soin=2,raide=(.72,.86),formes=('pignon','batiere','pignon'),s=(.5,.55))
p.draw('Place Plumereau • maisons',0,0,0)

# The library at the head of the bridge: a broad stone block under a high roof.
p = city_parts()
q = Cadre(p,*front(4.45,6.75),0.,-.04)
q.block(0,0,.95,2.9,1.9,1.9,'Tuffeau')
for z,e in ((.2,.05),(1.5,.04),(1.9,.09)):
    q.block(0,0,z,2.9+2*e,1.9+2*e,.07,'Tuffeau ancien')
for k,(n,w,out) in enumerate(((9,2.9,.95),(5,1.9,1.45),(9,2.9,.95),(5,1.9,1.45))):
    f = Cadre(q,0,0,0,k*pi/2)
    for i in range(n):
        u = ((i+.5)/n-.5)*w*.96
        croisee(f,u,-out,.42,.17,.86,'Tuffeau ancien')
        croisee(f,u,-out,1.56,.15,.2,'Tuffeau ancien')
    for i in range(n+1) if k == 0 else ():
        f.vertical((i/n-.5)*w*.96,-out-.05,.24,1.48,.04,'Tuffeau',n=6)
coque(q,2.9,1.9,[(1.95,-.1),(1.98,-.08),(3.05,.72)],'Ardoise')
for i in range(5):
    lucarne(q,(i-2)*.52,1.03,1.98,1.07/.8,.12,.24,.26,'Tuffeau','Ardoise')
p.draw('Bibliothèque',0,0,0)
plots.reserve(*front(4.45,6.75),3.1,2.1,-.04,fixed=True)

# --- The cathedral -----------------------------------------------------------------------
group('13  •  Cathédrale Saint-Gatien')


def ogive(f, u, y, z, w, h, m, n=5):
    """A pointed pane, h to its tip."""
    r, side = h-.87*w, []
    for i in range(n+1):
        a = pi/3*i/n
        side.append((u+w/2-w*(1-cos(a)),z+r+w*sin(a)))
    f.face([(u-w/2,y,z),(u+w/2,y,z),*[(a,y,b) for a,b in side],*[(2*u-a,y,b) for a,b in side[-2::-1]]],m)


def verriere(f, u, y, z, w, h, n=3, verre='Vitrail', m='Tuffeau', cadre='Tuffeau gris'):
    """A tall window with n lights and a ring of tracery in its pointed head. y is the plane of the wall."""
    ogive(f,u,y-.06,z-.2,w+.8,h+.7,cadre)
    ogive(f,u,y-.12,z,w,h,verre)
    r = h-.87*w
    for i in range(1,n):
        plat(f,u+(i/n-.5)*w+.013*w,y-.2,z,.075*w,r+.1*w,m)
    plat(f,u,y-.22,z+r-.02*w,w*.97,.07*w,m)
    archivolt(f,u,y-.26,z+r+.31*w,.17*w,.17*w,.07*w,.12,m,10,0.,tau)


def pinacle(q, u, v, z, r, h, m='Tuffeau'):
    """A slender turret with a spire, h to its tip."""
    lathe(q,u,v,[(z-.3,r),(z+.4*h,.92*r),(z+.4*h,1.3*r),(z+.46*h,1.3*r),(z+h,.04*r)],m,4,pi/4)


def balustrade(f, u, y, z, w, n, m='Tuffeau', h=1.4):
    """A pierced parapet along u."""
    f.block(u,y,z+.1*h,w,.5,.2*h,m)
    f.block(u,y,z+.92*h,w,.5,.16*h,m)
    for i in range(n+1):
        f.block(u+(i/n-.5)*(w-.4),y+.03,z+.52*h,.24,.3,.66*h,m)


def arete(q, a, b, e, h, m):
    """A beam e wide and h deep below the line from a to b, with upright sides."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    n = -(b[1]-a[1])/l*e/2, (b[0]-a[0])/l*e/2
    q.add([(u+k*n[0],v+k*n[1],z-g) for g in (h,0.) for u,v,z in (a,b) for k in (-1,1)],
          ((4,6,7,5),(0,2,6,4),(3,1,5,7),(1,0,4,5),(2,3,7,6),(0,1,3,2)),m)


def gable(f, u, y, z, w, h, m='Tuffeau', e=.5):
    """An openwork gable over a portal."""
    for s in (-1,1):
        trait(f,y-.02*s,(u+s*w/2,z),(u,z+h),e,m)
        for i in range(1,6):                              # crockets
            t = i/6
            f.block(u+s*(w/2*(1-t)+.35),y+.1,z+h*t+.2,.4,.3,.5,m)
    trait(f,y+.03,(u-.3*w,z+.4*h),(u+.3*w,z+.4*h),.6*e,m)
    archivolt(f,u,y-.04,z+.62*h,.1*w,.1*w,.45*e,.12,m,8,0.,tau)
    pinacle(f,u,y+.2,z+h-.4,.3,3.4,m)


def portail(f, u, y, w, h, porte='Bois brun'):
    """A deep portal of nested arches, with glass over the doors and a gable in front."""
    for i,(k,m) in enumerate(((1.36,'Tuffeau'),(1.24,'Tuffeau gris'),(1.12,'Tuffeau ancien'),(1.,'Tuffeau gris'))):
        ogive(f,u,y-.1-.05*i,0.,k*w,h*(.72+.28*k),m)
    ogive(f,u,y-.32,0.,.82*w,.9*h,'Vitrail')
    plat(f,u,y-.36,0.,.8*w,.44*h,porte)
    plat(f,u,y-.42,0.,.07*w,.9*h-.4*w,'Tuffeau')
    plat(f,u,y-.42,.44*h,.8*w,.035*h,'Tuffeau')
    gable(f,u,y-.7,.86*h,1.5*w,.72*h)


def clocher(q, s):
    """One of the two towers of the front: flamboyant below, with a small domed lantern of the Renaissance on top."""
    c, e, m = 11.2*s, 5.8, 'Tuffeau'
    for z0,z1,w in ((-1.,17.,11.6),(17.,34.,10.9),(34.,46.4,9.6)):
        q.block(c,e,(z0+z1)/2,w,w,z1-z0,m)
        q.block(c,e,z1,w+.9,w+.9,.55,'Tuffeau ancien')
    for k in (0,3):
        f = Cadre(q,c,e,0,k*pi/2)
        for o in (-4.7,4.7):
            for z0,z1,b,l,y in ((-1.,17.2,2.1,3.,-5.8),(17.2,34.2,1.8,2.2,-5.45),(34.2,44.,1.4,1.3,-4.8)):
                f.block(o,y-l/2+.1,(z0+z1)/2,b,l,z1-z0,m)
                f.block(o,y-l/2+.05,z1,b+.35,l+.3,.45,'Tuffeau ancien')
                for t in (.24,.6):                        # niches with their canopies
                    zn, g = z0+t*(z1-z0), y-l+.04
                    ogive(f,o,g,zn,.6*b,.26*(z1-z0),'Tuffeau gris')
                    plat(f,o,g-.05,zn+.3,.26*b,.15*(z1-z0),'Tuffeau ancien')
                    pinacle(f,o,g-.1,zn+.25*(z1-z0),.24*b,2.6)
                pinacle(f,o,y-l+.6,z1+.2,.42*b,5.4)
        verriere(f,0,-5.45,18.6,4.7,13.6,4,'Ombre')
        balustrade(f,0,-5.85,17.2,7.4,12)
        balustrade(f,0,-5.5,34.2,7.4,12)
        for o in (-1.65,1.65):
            verriere(f,o,-4.8,35.4,2.3,9.8,2,'Ombre')
        balustrade(f,0,-5.,46.6,10.2,14)
        if k:
            verriere(f,0,-5.8,3.2,4.6,12.,4,'Ombre')
    portail(Cadre(q,c,0,0),0,0.,5.3,11.4)
    lathe(q,c,e,[(46.2,4.75),(54.4,4.6),(54.4,5.2),(55.,5.35),(55.3,5.)],m,8,pi/8)
    for k in range(8):
        f = Cadre(q,c,e,0,k*pi/4)
        arch(f,0,-4.36,47.6,2.2,5.6,1.1,'Ombre')
        archivolt(f,0,-4.42,52.1,1.1,1.1,.26,.1,'Tuffeau ancien',8)
        a = pi/8+k*pi/4
        q.vertical(c+4.75*cos(a),e+4.75*sin(a),46.6,54.4,.34,m,n=6)
        dome = [(55.3,4.6),(57.2,4.4),(58.9,3.75),(60.3,2.75),(61.1,1.9)]
        for (z,r),(h,o) in zip(dome,dome[1:]):
            q.tube((c+r*cos(a),e+r*sin(a),z),(c+o*cos(a),e+o*sin(a),h),.2,m,n=4)
        arch(Cadre(q,c,e,0,k*pi/4),0,-1.4,61.9,.62,3.2,.31,'Ombre')
    lathe(q,c,e,dome,'Tuffeau gris',16)
    for i in (-1,1):
        for j in (-1,1):
            lathe(q,c+4.4*i,e+4.4*j,[(46.4,.95),(51.2,.9),(51.2,1.2),(51.7,1.2),(53.,.8),(54.2,.25),(56.2,.04)],m,8)
    lathe(q,c,e,[(61.,2.),(61.5,2.05),(61.5,1.5),(65.5,1.45),(65.5,1.95),(66.,1.95),(67.1,1.5),(68.,.7),(68.7,.35),(69.6,.08)],m,8,pi/8)
    q.vertical(c,e,69.4,72.4,.13,'Or',n=4)
    q.tube((c-.7,e,71.4),(c+.7,e,71.4),.12,'Or',n=4)


def saint_gatien(q):
    """The whole church in metres, its west front towards -v."""
    m = 'Tuffeau'
    for s in (-1,1):
        clocher(q,s)
    q.block(0,5.4,19.5,11.4,8.4,41.,m)                     # the front between the towers
    portail(q,0,1.2,7.2,14.6,'Bois rouge')
    ogive(q,0,1.14,19.6,10.6,20.4,'Tuffeau ancien')
    ogive(q,0,1.06,20.,9.8,19.4,'Vitrail')
    for i in range(1,8):
        plat(q,(i/8-.5)*9.8,.98,20.,.26,7.4,m)
    for z in (23.6,27.2):
        plat(q,0,.95,z,9.8,.5,m)
    archivolt(q,0,.9,32.4,4.1,4.1,.5,.16,m,24,0.,tau)
    archivolt(q,0,.92,32.4,2.5,2.5,.3,.14,m,16,0.,tau)
    archivolt(q,0,.94,32.4,.8,.8,.3,.14,m,10,0.,tau)
    for i in range(12):
        a = tau*i/12
        trait(q,.96,(1.*cos(a),32.4+1.*sin(a)),(4.1*cos(a),32.4+4.1*sin(a)),.24,m)
    q.block(0,1.,40.4,11.4,1.4,.7,'Tuffeau ancien')
    balustrade(q,0,.7,40.7,11.,16)
    q.face([(-5.6,3.,40.),(5.6,3.,40.),(0,3.,50.)],m)
    archivolt(q,0,2.9,43.6,1.3,1.3,.35,.12,'Tuffeau ancien',12,0.,tau)
    arch(q,0,2.94,42.3,2.6,2.6,1.3,'Ombre')
    pinacle(q,0,3.,49.6,.4,4.)
    # The nave, with chapels below, flying buttresses above them and a steep roof.
    W, L0, L1, N, R = 6.4, 9.6, 84., 29., 40.
    q.block(0,(L0+L1)/2,(N-1)/2,2*W,L1-L0,N+1,m)
    rings(q,[[(u*W*k,v,z) for u,v in ((-1,L0),(1,L0),(1,L1),(-1,L1))] for z,k in ((N,1.08),(N+.4,1.08),(R,.02))],'Ardoise bleue')
    q.block(0,(L0+L1)/2,R+.1,.3,L1-L0,.4,'Zinc')
    q.block(0,46.,5.,30.,72.,12.,m)
    for s in (-1,1):
        f = Cadre(q,s*W,46.,0,s*pi/2)                      # local u runs along the wall, -v points out
        g = Cadre(q,s*15.,46.,0,s*pi/2)
        toit = [(s*15.6,10.,11.),(s*W,10.,16.),(s*W,82.,16.),(s*15.6,82.,11.)]
        q.face(toit if s < 0 else toit[::-1],'Ardoise')
        g.block(0,-.3,11.,72.6,.8,.5,'Tuffeau ancien')
        balustrade(g,0,-.4,11.2,72.,70)
        f.block(0,-.3,N,72.,.6,.6,'Tuffeau ancien')
        for i in range(11):
            v = 15.+6.6*i
            u = s*(v-46.)
            if not 50. < v < 66.:
                verriere(f,u,0.,16.9,4.5,11.2,4)
                verriere(g,u,0.,1.6,4.2,8.4,3)
            if 48.5 < v+3.3 < 67.:
                continue
            o = v+3.3                                      # a pier and its two arches
            q.block(s*16.4,o,9.5,4.,1.5,21.,m)
            q.block(s*16.6,o,20.1,4.4,1.8,.5,'Tuffeau ancien')
            pinacle(q,s*17.,o,20.3,.75,7.)
            pinacle(q,s*15.2,o,20.3,.5,4.6)
            arete(q,(s*14.8,o,20.),(s*6.3,o,26.6),.8,1.1,m)
            arete(q,(s*14.8,o,14.8),(s*6.3,o,20.),.8,1.,m)
            f.block(s*(o-46.),-.25,22.,1.,.7,14.,m)
    for s in (-1,1):                                       # the transept with its rose
        f = Cadre(q,s*21.,58.,0,s*pi/2)
        q.block(s*13.7,58.,(N-1)/2,14.8,13.,N+1,m)
        q.face([(s*21.4,51.,N),(s*21.4,58.,R-1.),(0,58.,R-1.),(0,51.,N)][::s],'Ardoise bleue')
        q.face([(s*21.4,65.,N),(0,65.,N),(0,58.,R-1.),(s*21.4,58.,R-1.)][::s],'Ardoise bleue')
        f.face([(-6.5,0.,N),(6.5,0.,N),(0.,0.,R-1.)],m)
        for k in (-1,1):
            f.block(k*6.4,-1.,13.,2.2,2.4,27.,m)
            pinacle(f,k*6.4,-1.,26.4,.95,8.)
            trait(f,-.12-.03*k,(k*6.9,N-.3),(0.,R-.3),.6,'Tuffeau ancien')
        ogive(f,0,-.06,8.6,10.4,19.6,'Tuffeau gris')
        ogive(f,0,-.12,9.,9.7,18.8,'Vitrail')
        for i in range(1,6):
            plat(f,(i/6-.5)*9.7,-.2,9.,.3,7.2,m)
        plat(f,0,-.22,16.,9.7,.5,m)
        for r in (4.1,2.2):
            archivolt(f,0,-.3,21.2,r,r,.4,.16,m,20,0.,tau)
        for i in range(12):
            a = tau*i/12
            trait(f,-.24,(.9*cos(a),21.2+.9*sin(a)),(4.1*cos(a),21.2+4.1*sin(a)),.26,m)
        arch(f,0,-.1,0.,3.2,6.4,1.6,'Ombre')
    # The choir ends in five sides, with chapels round its foot.
    lathe(q,0,L1,[(-1.,1.02*W),(N,1.02*W)],m,10,pi/2)
    lathe(q,0,L1,[(N,1.12*W),(N+.4,1.12*W),(R-.4,.1)],'Ardoise bleue',10,pi/2)
    lathe(q,0,L1-2.,[(-1.,14.4),(10.4,14.4)],m,14)
    lathe(q,0,L1-2.,[(10.4,14.9),(15.6,6.8)],'Ardoise',14)
    for i in range(7):
        a = pi*(i+.5)/7
        x, y = 14.6*cos(a), L1-2.+14.6*sin(a)
        lathe(q,x,y,[(-1.,4.),(9.6,4.),(9.6,4.4),(14.4,.3)],m,8,pi/8)
        b = a-pi/14
        q.block(17.*cos(b),L1-2.+17.*sin(b),9.,1.5,1.5,20.,m)
        pinacle(q,17.*cos(b),L1-2.+17.*sin(b),19.,.75,7.)
        arete(q,(16.4*cos(b),L1-2.+16.4*sin(b),19.4),(6.4*cos(b),L1+6.4*sin(b),26.),.8,1.1,m)


CATHEDRALE, CAP_CATH, TAILLE = (-3.55,12.4), radians(41.), .1115
p = city_parts()
eglise = Cadre(p,*CATHEDRALE,0.,CAP_CATH,TAILLE)
saint_gatien(eglise)
p.draw('Cathédrale Saint-Gatien',0,0,0)
x, d, _ = eglise.point(0.,46.)
plots.reserve(x,d,40.*TAILLE,104.*TAILLE,CAP_CATH,fixed=True)
ville.reserve(x,d,44.*TAILLE,106.*TAILLE,CAP_CATH)

# --- The castle, the towers of Saint Martin and his basilica -------------------------------
group('14  •  Château et Saint-Martin')


def tour_ronde(p, x, d, r, h, toit, n=24):
    """A round tower with a crown of corbels and a slate cone."""
    lathe(p,x,d,[(-.2,1.06*r),(.25,1.02*r),(h,r)],'Tuffeau ancien',n)
    lathe(p,x,d,[(h-.16,r),(h,1.16*r),(h+.34,1.16*r)],'Tuffeau',n)
    lathe(p,x,d,[(.98,1.035*r),(1.04,1.035*r)],'Tuffeau',n)
    for i in range(n):                                     # the holes between the corbels and the arrow slits
        a = tau*(i+.5)/n
        f = Cadre(p,x,d,0.,a)
        plat(f,0,-1.165*r-.002,h+.1,.07,.13,'Ombre')
        if i%6 in (1,4):
            plat(f,0,-1.02*r,.6+.75*(i%2),.045,.24,'Ombre')
    lathe(p,x,d,[(h+.3,.98*r),(h+.34,1.02*r),(h+.34+toit,.012)],'Ardoise',n)
    p.vertical(x,d,h+.3+toit,h+.62+toit,.016,'Or',n=4)
    for a in (-.5,.6):                                     # dormers in the cone
        f = Cadre(p,x,d,h+.34,a)
        y, z = -.74*r, .27*toit
        f.block(0,y+.08,z,.17,.2,.26,'Tuffeau')
        plat(f,0,y-.024,z-.07,.1,.16,'smoke')
        rings(f,[[(-.12,y-.05,z+.13),(.12,y-.05,z+.13),(.12,y+.3,z+.13),(-.12,y+.3,z+.13)],[(-.01,y-.05,z+.27),(.01,y-.05,z+.27),(.01,y+.3,z+.27),(-.01,y+.3,z+.27)]],'Ardoise')


p = city_parts()
GUISE, MARS = (-2.35,6.4), (-.55,6.1)
tour_ronde(p,*GUISE,.78,2.5,1.5)
tour_ronde(p,*MARS,.62,2.05,1.25)
q = Cadre(p,-1.45,6.5,0.,-.16)                             # the wall between them and the lodge behind it
q.block(0,-.1,.55,1.3,.3,1.4,'Tuffeau ancien')
for i in range(5):
    q.block((i-2)*.25,-.14,1.34,.15,.22,.18,'Tuffeau')
arch(q,0,-.26,-.1,.34,.72,.17,'Ombre')
maison(p,-1.35,7.8,2.7,1.3,2,-.12,mur='Tuffeau',toit='Ardoise bleue',lucarnes=4,souches=2,soin=2,s=.58,raide=.86)
p.draw('Château',0,0,0)
for x,d,w,l in ((-1.45,6.4,3.4,1.8),(-1.35,7.8,3.,1.5)):
    plots.reserve(x,d,w,l,fixed=True)


def tour_charlemagne(q, w=13.4, h=47.):
    """The huge square tower left over from the old basilica, in metres. One side is new since its fall."""
    q.block(0,0,h/2-1.,w,w,h+2.,'Tuffeau ancien')
    for z,o in ((9.,.5),(29.,.5),(h,.7)):
        q.block(0,0,z,w+o,w+o,.7,'Tuffeau')
    for k in range(4):
        f = Cadre(q,0,0,0,k*pi/2)
        for u in (-w/2+1.1,0.,w/2-1.1):
            f.block(u,-w/2-.4,h/2-1.,1.9,.9,h+1.4,'Tuffeau ancien' if k != 3 else 'Tuffeau')
        for u in (-.235*w,.235*w):
            for z,b,g in ((11.,3.1,15.),(31.,2.8,10.6)):
                arch(f,u,-w/2-.08,z,b,g,b/2,'Tuffeau gris')
                archivolt(f,u,-w/2-.24,z+g-b/2,b/2,b/2,.45,.2,'Tuffeau',10)
            arch(f,u,-w/2-.14,14.,1.3,9.,.65,'Ombre')
            for o in (-.65,.65):
                arch(f,u+o,-w/2-.14,32.,1.,8.,.5,'Ombre')
            arch(f,u,-w/2-.1,2.,2.2,5.,1.1,'Tuffeau gris')
    q.block(.2*w,-.1*w,h+1.,.5*w,.7*w,2.2,'Tuffeau ancien')
    q.block(-.25*w,.2*w,h+.7,.4*w,.4*w,1.2,'Zinc')


def saint_martin(q):
    """The basilica in metres: round arches, a broad dome on a drum of windows, and the saint in bronze on top."""
    m, t = 'Tuffeau', 'Ardoise claire'
    def corps(w, l, h, r, u=0., v=0.):
        q.block(u,v,h/2-1.,w,l,h+2.,m)
        q.block(u,v,h,w+.8,l+.8,.6,'Tuffeau ancien')
        return Cadre(q,u,v)
    def toit(f, w, l, h, r, croupe=0.):
        a, b, c = w/2+.6, -l/2, l/2
        f.face([(a,b,h),(a,c,h),(0,c,r),(0,b+croupe,r)],t)
        f.face([(-a,c,h),(-a,b,h),(0,b+croupe,r),(0,c,r)],t)
        if croupe:                                         # its front end is hipped
            f.face([(-a,b,h),(a,b,h),(0,b+croupe,r)],t)
        for v,s in ((b+.1,-1),(c-.1,1))[bool(croupe):]:
            f.face([(-w/2,v,h),(w/2,v,h),(0,v,r-.2)][::-s],m)
    toit(corps(14.,46.,17.,0.,0.,-2.),14.,46.,17.3,23.5,7.)
    corps(26.,38.,9.,0.,0.,-4.)
    for s in (-1,1):
        q.face([(s*13.4,-23.,9.3),(s*13.4,15.,9.3),(s*7.,15.,13.),(s*7.,-23.,13.)][::s],t)
    q.block(0,6.,8.,34.,14.,18.,m)
    toit(Cadre(q,0,6.,0,pi/2),14.,34.,17.,23.)
    for k,(u,v,w,n) in enumerate(((0.,-25.,14.,3),(17.,6.,14.,3),(0.,21.,14.,3),(-17.,6.,14.,3))):
        f = Cadre(q,u,v,0,k*pi/2)
        for i in range(n):
            arch(f,(i-(n-1)/2)*4.,-.1,7.,2.,7.4,1.,'Vitrail')
            archivolt(f,(i-(n-1)/2)*4.,-.2,13.4,1.,1.,.4,.16,'Tuffeau ancien',8)
        archivolt(f,0,-.2,19.3,1.2,1.2,.35,.16,'Tuffeau ancien',10,0.,tau)
        arch(f,0,-.12,0.,2.6,5.4,1.3,'Bois brun')
    for s in (-1,1):
        f, g = Cadre(q,s*13.,-4.,0,s*pi/2), Cadre(q,s*7.,-4.,0,s*pi/2)
        for i in range(6):
            arch(f,(i-2.5)*5.6,-.1,2.4,1.8,4.8,.9,'Vitrail')
            arch(g,(i-2.5)*5.6,-.1,13.4,1.6,2.9,.8,'Vitrail')
    v = 6.
    q.block(0,v,20.,17.4,17.4,9.,m)                         # the square under the drum, with a turret on every corner
    q.block(0,v,24.4,18.4,18.4,.7,'Tuffeau ancien')
    for i in (-1,1):
        for j in (-1,1):
            lathe(q,8.*i,v+8.*j,[(16.,1.8),(28.,1.8),(28.,2.2),(28.6,2.2),(30.2,1.6),(31.4,.6),(33.,.06)],m,10)
            for k in range(8):
                arch(Cadre(q,8.*i,v+8.*j,0,k*pi/4),0,-1.78,24.9,.7,2.6,.35,'Ombre')
    lathe(q,0,v,[(24.,8.7),(25.4,8.7),(25.4,8.2),(33.2,8.2),(33.2,8.9),(34.,9.1),(34.4,8.4)],m,32)
    for k in range(16):
        f, a = Cadre(q,0,v,0,k*tau/16), (k+.5)*tau/16
        arch(f,0,-8.22,26.4,1.7,5.8,.85,'Vitrail')
        archivolt(f,0,-8.36,31.35,.85,.85,.3,.18,'Tuffeau ancien',8)
        q.vertical(8.35*sin(a),v-8.35*cos(a),25.6,33.2,.32,'Tuffeau ancien',n=6)
        f.block(0,-8.,35.1,1.5,1.,1.7,m)                     # round windows at the foot of the dome
        archivolt(f,0,-8.6,35.2,.4,.4,.25,.2,'Tuffeau ancien',8,0.,tau)
        arch(f,0,-8.52,34.85,.7,.7,.35,'Ombre')
    dome = [(34.4,8.2),(37.4,7.95),(40.2,7.1),(42.6,5.7),(44.4,3.9),(45.3,2.4)]
    lathe(q,0,v,dome,'Plomb',32)
    for k in range(16):
        a = (k+.5)*tau/16
        for (z,r),(h,o) in zip(dome,dome[1:]):
            q.tube((r*sin(a),v-r*cos(a),z),(o*sin(a),v-o*cos(a),h),.2,m,n=4)
    lathe(q,0,v,[(45.2,2.5),(45.8,2.6),(45.8,1.7),(49.2,1.6),(49.2,2.2),(49.8,2.2),(50.8,1.3),(51.2,1.),(52.,1.)],m,12)
    for k in range(6):
        arch(Cadre(q,0,v,0,k*pi/3),0,-1.68,46.2,.8,2.6,.4,'Ombre')
    lathe(q,0,v,[(51.8,1.15),(54.6,.8),(56.3,.95),(56.9,.4)],'Bronze',10)   # Saint Martin blesses the town
    lathe(q,0,v,[(56.7,.3),(57.2,.5),(57.7,.45),(58.6,.05)],'Bronze',8)
    q.tube((.5,v-.2,56.1),(1.9,v-.9,57.7),.24,'Bronze',.16,5)
    q.tube((-.7,v-.3,56.1),(-1.3,v-.9,54.6),.24,'Bronze',.18,5)
    q.tube((-1.35,v-1.,51.8),(-1.35,v-1.,58.4),.09,'Bronze',n=4)
    lathe(q,0,21.,[(-1.,7.),(13.,7.),(13.,7.5),(17.6,.2)],m,14)
    lathe(q,0,21.,[(13.1,7.6),(17.7,.2)],t,14)


CHARLEMAGNE, MARTIN = (5.6,13.8), (8.7,17.)
p = city_parts()
tour_charlemagne(Cadre(p,*CHARLEMAGNE,0.,.2,.122))
p.draw('Tour Charlemagne',0,0,0)
p = city_parts()
saint_martin(Cadre(p,*MARTIN,0.,.32,.1195))
p.draw('Basilique Saint-Martin',0,0,0)
for (x,d),w,l in ((CHARLEMAGNE,1.9,1.9),(MARTIN,4.4,6.2)):
    plots.reserve(x,d,w,l,.3,fixed=True)
    ville.reserve(x,d,w+.3,l+.3,.3)
# Saint-Julien with its old porch tower, left of Rue Nationale.
p = city_parts()
q = Cadre(p,.45,12.6,0.,.12)
q.block(0,.9,.7,1.2,3.,1.5,'Tuffeau ancien')
batiere(Cadre(q,0,.9,0,pi/2),3.,1.2,1.45,.8,'Ardoise','Tuffeau ancien')
q.block(0,-.95,1.25,.95,.95,2.6,'Tuffeau ancien')
for k in range(4):
    f = Cadre(q,0,-.95,0,k*pi/2)
    for o in (-.2,.2):
        arch(f,o,-.485,1.75,.2,.55,.1,'Ombre')
coque(Cadre(q,0,-.95),.95,.95,[(2.5,-.06),(2.54,-.05),(3.25,.46)],'Ardoise')
p.draw('Saint-Julien',0,0,0)
plots.reserve(.45,13.,1.4,4.4,.12,fixed=True)

# --- Trams on the bridge, and the footbridge upstream -------------------------------------
group('15  •  Tram et passerelle')


def tram(q, u, v, L=6.4, sens=1):
    """A silver tram of five sections. The doors carry upright black and white stripes."""
    n, w, l = 5, .56, L/5
    for i in range(n):
        a = u+(i-(n-1)/2)*l
        z, bout = tablier(a), sens*(i-(n-1)/2)
        c = Cadre(q,a,v,z+.04)
        if i:
            c.block(-l/2,0,.36,.09,w-.1,.52,'Ombre')
        long = l-.06
        if abs(bout) == 2:                                # a rounded nose at either end
            s = 1 if i else -1
            for z0,z1,k0,k1,m in ((.05,.27,.5,.5,'Argent'),(.27,.53,.5,.36,'Ombre'),(.53,.66,.36,.26,'Argent')):
                rings(c,[[(g*s,y,h) for g,y in ((-long/2,-w/2),(k*long*.62,-w/2),(k*long,-w*.27),(k*long,w*.27),(k*long*.62,w/2),(-long/2,w/2))][::s] for h,k in ((z0,k0),(z1,k1))],m)
        else:
            c.block(0,0,.16,long,w,.22,'Argent')
            c.block(0,0,.4,long,w-.01,.26,'Ombre')
            c.block(0,0,.6,long,w,.13,'Argent')
            c.block(0,0,.69,.6*long,.6*w,.07,'Plomb')
        c.block(0,0,.03,.7*long,w-.14,.08,'Ombre')
        for t in (0.,pi):
            f = Cadre(c,0,0,0,t)
            for o,m in ((-.36,'honey'),(0.,'cool'),(.3,'honey')):
                plat(f,o,-w/2-.004,.3,.24,.2,m)
            for k in range(6):
                plat(f,-.21+.03*k,-w/2-.006,.06,.03,.45,('Ombre','Coque blanche')[k%2])


p = city_parts()
for u,v in ((38.6,-.31),(16.4,.31)):
    tram(Cadre(p,*A,0.,CAP),u,v)
p.draw('Tramways',0,0,0)
p = city_parts()
for i in range(12):                                       # pairs of lamps
    u = 2.2+4.2*i
    for v in (-1,1):
        x, d, _ = pont.point(u,1.06*v)
        z = tablier(u)+.05
        p.vertical(x,d,z,z+1.,.026,'Fonte',.014,6)
        p.vertical(x,d,z,z+.1,.05,'Fonte',.026,6)
        lathe(p,x,d,[(z+1.,.02),(z+1.07,.062),(z+1.13,.062)],'Verre de lanterne',6)
        lathe(p,x,d,[(z+1.13,.07),(z+1.2,.008)],'Fonte',6)
p.draw('Lampadaires du pont',0,0,0)


def passerelle(p, bout, n=3):
    """A slim suspension footbridge between two points, with pale pylons and parabolic cables."""
    (a,b), (c,e) = bout
    L = hypot(c-a,e-b)
    q = Cadre(p,a,b,0.,atan2(e-b,c-a))
    pas, w, H = L/n, .34, 2.3
    z = lambda u: .16+.3*sin(pi*min(1.,max(0.,u/L)))
    pts = [i*L/60 for i in range(61)]
    for s,t in zip(pts,pts[1:]):
        q.add([(u,v,z(u)+h) for h in (-.07,0.) for v in (-w,w) for u in (s,t)],((4,5,7,6),(0,1,5,4),(3,2,6,7),(1,0,2,3)),'Plancher')
        for v in (-w,w):
            q.tube((s,v,z(s)+.28),(t,v,z(t)+.28),.014,'Acier',n=4)
            q.tube((s,v,z(s)-.09),(t,v,z(t)-.09),.03,'Tuffeau ancien',n=4)
            q.vertical(s,v,z(s),z(s)+.28,.009,'Acier',n=3)
    for i in range(n+1):
        u = i*pas
        if 0 < i < n:
            q.block(u,0,-1.2,.7,1.2,2.4,'Pierre du quai')
            q.block(u,0,.02,.8,1.3,.08,'Tuffeau')
        for v in (-w-.05,w+.05):
            q.vertical(u,v,-.1,z(u)+H,.1,'Tuffeau',.07,8)
            lathe(q,u,v,[(z(u)+H,.1),(z(u)+H+.08,.1),(z(u)+H+.2,.02)],'Tuffeau',8)
        q.block(u,0,z(u)+1.75,.09,2*w,.09,'Tuffeau')
        for v in (-w-.05,w+.05) if i < n else ():
            avant = None
            for k in range(17):
                t = k/16
                g, h = u+t*pas, z(u+t*pas)+.34+(H-.4)*(2*t-1)**2
                if avant:
                    q.tube(avant,(g,v,h),.022,'Acier',n=4)
                if 0 < k < 16:
                    q.vertical(g,v,z(g),h,.007,'Acier',n=3)
                avant = g, v, h
    return q


p = city_parts()
passerelle(p,((-16.4,float(sud(-16.4))+1.4),(-34.5,-13.6)))
p.draw('Passerelle suspendue',0,0,0)

# --- On the river --------------------------------------------------------------------------
group('16  •  Bateaux de Loire')
eau = Random(77)
habits = 'c9483a','3f6c93','e6dcc8','4f7a4d','d9a441','6b4a63','2f3e50','b98a5a','8fa9b8','f1ece0','7a3b3b','d07f4a'
peaux = 'c1845a','a36643','ebad87','e0a27c'


def assis(q, u, v, z, ton, k=1.):
    """Somebody sitting."""
    lathe(q,u,v,[(z,.05*k),(z+.13*k,.062*k),(z+.18*k,.03*k)],ton,6)
    lathe(q,u,v,[(z+.17*k,.022*k),(z+.215*k,.037*k),(z+.265*k,.016*k)],eau.choice(peaux),6)
    lathe(q,u,v+.01,[(z+.225*k,.04*k),(z+.275*k,.02*k)],eau.choice(('49342a','322a23','c9a279','8a5a33')),6)


def debout(q, u, v, z, ton, h=.42, bras=None, chapeau=None, jupe=False):
    """Somebody standing. bras lists the points where the hands are, chapeau is the tone of a straw hat."""
    if jupe:
        lathe(q,u,v,[(z+.06*h,.17*h),(z+.5*h,.09*h)],ton,7)
        for s in (-1,1):
            q.tube((u+s*.04*h,v,z),(u+s*.04*h,v,z+.1*h),.025*h,'c1845a',n=4)
    else:
        for s in (-1,1):
            q.tube((u+s*.05*h,v,z),(u+s*.035*h,v,z+.46*h),.045*h,eau.choice(('293445','443b3a','4a595f','594236')),n=4)
    lathe(q,u,v,[(z+.44*h,.085*h),(z+.72*h,.12*h),(z+.82*h,.06*h)],ton,6)
    lathe(q,u,v,[(z+.81*h,.04*h),(z+.9*h,.07*h),(z+h,.035*h)],eau.choice(peaux),6)
    if chapeau:
        lathe(q,u,v,[(z+.94*h,.15*h),(z+.955*h,.15*h),(z+.97*h,.08*h),(z+1.04*h,.06*h)],chapeau,8)
    else:
        lathe(q,u,v,[(z+.92*h,.075*h),(z+1.01*h,.045*h)],eau.choice(('49342a','322a23','c9a279','8a5a33')),6)
    for i,(a,b,c) in enumerate(bras or ()):
        q.tube((u+(.1 if i else -.1)*h,v,z+.74*h),(u+a,v+b,z+c),.034*h,ton,.026*h,4)


def bordage(q, stations, m, pont='Plancher', creux=.2, liste=None):
    """A flat-bottomed hull lofted from the bow: (u, half beam, height of the bottom, height of the rail)."""
    c = [[(u,b,o),(u,-b,o),(u,-.8*b,k),(u,.8*b,k)] for u,b,k,o in stations]
    for i,(r,s) in enumerate(zip(c,c[1:])):
        for j in (1,2,3):
            q.face([s[j],s[(j+1)%4],r[(j+1)%4],r[j]],m)
        (u,b,_,o), (v,e,_,h) = stations[i], stations[i+1]
        q.face([(v,.9*e,h-creux),(v,-.9*e,h-creux),(u,-.9*b,o-creux),(u,.9*b,o-creux)],pont)
        for k in (-1,1):
            for f in ([(u,k*b,o),(u,k*.9*b,o),(v,k*.9*e,h),(v,k*e,h)],[(u,k*.9*b,o),(u,k*.9*b,o-creux),(v,k*.9*e,h-creux),(v,k*.9*e,h)]):
                q.face(f if k < 0 else f[::-1],pont)
            if liste:                                     # the painted top strake
                f = [(v,k*(1.012*e),h-.13),(u,k*(1.012*b),o-.13),(u,k*(1.02*b),o+.012),(v,k*(1.02*e),h+.012)]
                q.face(f if k < 0 else f[::-1],liste)
    q.face(c[-1][::-1],m)
    q.face(c[0],liste or m)


def tonneau(q, u, v, z, r=.13, h=.34):
    """A wine barrel on its end."""
    lathe(q,u,v,[(z,.8*r),(z+.3*h,r),(z+.7*h,r),(z+h,.8*r)],'Bois',10)
    for t in (.08,.3,.7,.92):
        lathe(q,u,v,[(z+(t-.025)*h,(.86 if t in (.08,.92) else 1.02)*r),(z+(t+.025)*h,(.88 if t in (.08,.92) else 1.02)*r)],'Fonte',10,caps=False)


def tonneau_couche(q, u, v, z, r=.13, l=.34, axe=0.):
    a, b = cos(axe)*l/2, sin(axe)*l/2
    for s in (-1,1):
        q.tube((u,v,z+r),(u+s*a,v+s*b,z+r),r,'Bois',.8*r,10)
        q.tube((u+s*.5*a,v+s*.5*b,z+r),(u+s*.6*a,v+s*.6*b,z+r),.95*r,'Fonte',.93*r,10)


def armes_de_tours(f, toile):
    """Three silver towers and a gold lily band painted on the port half of the sail."""
    def piece(points, tone, relief=.033):
        # Sample the billowed canvas at the corners of each piece. Run the
        # broad areas in strips so they stay on the cloth between seams.
        vs = []
        for x,y in points:
            u,v,z = toile(3.39+2.34*x,4.24-2.07*y)
            vs.append((u,v-relief,z))
        f.face(vs,tone)

    rouge, bleu, or_, argent = 'ac3f32','274b7c','ffca54','fff4dc'
    def edge(x,t):
        base = -1.34+.36*abs(x)+.26*x**4
        return x,base+(.52-base)*t/5
    for i in range(8):
        a,b = (i-4)*.25,(i-3)*.25
        # Follow the vertical belly as well as the horizontal bend. A single
        # chord between the point and the chief would cover the towers.
        for j in range(5):
            piece([edge(a,j),edge(b,j),edge(b,j+1),edge(a,j+1)],rouge,.023)
        piece([(a,.52),(b,.52),(b,1.12),(a,1.12)],bleu)
    for x,y in ((-.499,-.156),(.499,-.156),(0.,-.914)):
        piece([(x+u,y+v) for u,v in ((-.296,0.),(.296,0.),(.248,.377),(.305,.377),(.305,.574),(.169,.574),
              (.169,.483),(.069,.483),(.069,.574),(-.069,.574),(-.069,.483),(-.169,.483),(-.169,.574),
              (-.305,.574),(-.305,.377),(-.248,.377))],argent,.054)
        piece([(x+u,y+v) for u,v in ((-.081,0.),(.081,0.),(.081,.173),(0.,.231),(-.081,.173))],rouge,.067)
    for x in (-.631,0.,.631):
        piece([(x+u,y) for u,y in ((-.083,.614),(-.061,.731),(-.206,.787),(-.173,.903),(-.056,.793),
              (-.098,.932),(0.,1.071),(.098,.932),(.056,.793),(.173,.903),(.206,.787),(.061,.731),(.083,.614))][::-1],or_,.055)


def voile_carree(f, large, haut, bas, creux, n=12, m=10, *, blason=False):
    """A square sail seen from behind: it hangs in the plane v = 0 and fills away from the viewer."""
    def at(i, j):
        k, h = i/n, j/m
        return (k-.5)*(large+.35*h-.16*sin(pi*h)), creux*sin(pi*(.1+.86*h))*(1-.62*(2*k-1)**2)-.1*creux, haut+(bas-haut)*h+.2*h*(1-(2*k-1)**2)
    for i in range(n):
        tone = 'Voile' if i//2%2 else 'f8f1e2'
        for j in range(m):
            f.face([at(i,j+1),at(i+1,j+1),at(i+1,j),at(i,j)],tone)
    for a,b in [((0,j),(0,j+1)) for j in range(m)]+[((n,j),(n,j+1)) for j in range(m)]+[((i,m),(i+1,m)) for i in range(n)]:
        f.tube(at(*a),at(*b),.022,'Bois flotté',n=4)
    for j in (3,5):                                       # two rows of reef points
        for i in range(1,n):
            if blason and i <= 6:
                continue
            u, v, z = at(i,j)
            f.tube((u,v-.015,z),(u+.01,v-.035,z-.17),.009,'Bois flotté',n=3)
    if blason:
        armes_de_tours(f,at)
    return at(0,m), at(n,m)


def gabare(q, L=7.8):
    """A large flat Loire barge under its square sail, with barrels on deck and a long rudder."""
    k = L/7.8
    stations = [(3.9,.36,.66,1.06),(3.5,.48,.32,.9),(2.7,.66,-.04,.7),(1.2,.8,-.14,.58),(-1.8,.82,-.14,.56),(-3.2,.74,-.08,.62),(-3.75,.64,.04,.72),(-3.9,.6,.12,.76)]
    bordage(q,[tuple(k*w for w in s) for s in stations],'Goudron','Plancher',.24,'b5432f')
    for s in (-1,1):                                      # rubbing strakes
        for (u,b,_,o),(v,e,_,h) in zip(stations[1:-1],stations[2:-1]):
            q.tube((k*u,s*k*.97*b,k*(o-.24)),(k*v,s*k*.97*e,k*(h-.24)),.028,'Bois',n=4)
    q.vertical(.75*k,0,0.,6.7*k,.085*k,'Bois',.045*k,8)
    f = Cadre(q,.75*k,0,0,radians(-116.),k)               # the yard is braced round, so that the west wind fills the sail
    for s in (-1,1):
        f.tube((0,-.09,6.05),(s*2.55,-.09,6.05),.052,'Bois',.03,6)
        f.tube((0,0,6.62),(s*2.4,-.09,6.07),.01,'Fonte',n=3)
    coins = voile_carree(f,4.7,5.98,1.5,.62,blason=True)
    for coin,(a,b) in zip(coins,((-1.2,-.76),(-.9,.76))):    # the sheets
        q.tube(f.dehors(*coin),(k*a,k*b,.58*k),.013,'Fonte',n=3)
    for u,v in ((3.4,0.),(-3.3,0.),(-.5,.78),(-.5,-.78),(.1,.78),(.1,-.78)):   # stays and shrouds
        q.tube((.75*k,0,6.3*k),(k*u,k*v,(.95 if u > 3 else .6)*k),.011,'Fonte',n=3)
        if abs(u)>3.:
            for j in range(7):
                a = (j+.55)/7.6
                x,z = k*(.75*(1-a)+u*a),k*(6.3*(1-a)+(.95 if u>3 else .6)*a)
                lathe(q,x,0,[(z-.115,.03),(z-.067,.067),(z-.019,.042),(z+.017,.015)],'Verre de lanterne',6)
    # The rudder: a broad blade far behind the stern on a long tiller.
    polygon(q,[(k*u,k*z) for u,z in ((-6.5,-.3),(-3.96,-.3),(-3.96,.72),(-4.5,.7),(-6.6,.16))],-.035,.07,'Bois brun')
    q.tube((-4.6*k,0,.76*k),(-1.7*k,.12,1.02*k),.045,'Bois',.028,6)
    q.block(-3.98*k,0,.3*k,.08,.12,1.1*k,'Bois')
    z = .33*k
    for i in range(4):
        for v in (-.34,0.,.34):
            tonneau_couche(q,k*(2.1-.36*i),k*v,z+.02,.14*k,.32*k)
        if i < 3:
            for v in (-.17,.17):
                tonneau_couche(q,k*(1.92-.36*i),k*v,z+.25*k,.14*k,.32*k)
    q.block(-1.75*k,0,.56*k,1.5*k,1.06*k,.5*k,'Bois rouge')   # a low cabin before the helmsman
    c = [(-.58,.78),(-.36,.93),(0.,1.),(.36,.93),(.58,.78)]
    for (a,h),(b,g) in zip(c,c[1:]):
        planche(q,[(-2.58*k,k*a,k*h),(-.92*k,k*a,k*h),(-2.58*k,k*b,k*g),(-.92*k,k*b,k*g)],'Zinc',.02)
    for t in (0.,pi):
        g = Cadre(q,-1.75*k,0,0,t)
        for u in (-.42,.42):
            plat(g,k*u,-.535*k,.52*k,.3*k,.18*k,'honey')
    for i in range(3):                                    # poles along the rail
        q.tube((-1.2*k,k*(.7+.03*i),.64*k),(3.2*k,k*(.6+.03*i),(.86+.03*i)*k),.018,'Plancher',n=4)
    debout(q,-3.0*k,.1,.4*k,'3f6c93',.62,((.2,.02,.66*k),),'e8d49a')
    debout(q,2.95*k,-.12,.5*k,'c9483a',.6,((.1,.1,.2),))
    debout(q,-.2*k,.4*k,.34*k,'f1ece0',.6,((.16,-.1,.5),),'e8d49a')
    assis(q,-.62*k,-.4*k,.36*k,'d9a441',1.6)


def toue(q, L=4.6):
    """A cabin boat: planks, a rounded roof and the pipe of a stove."""
    k = L/4.6
    bordage(q,[tuple(k*w for w in s) for s in ((2.3,.3,.4,.74),(1.95,.42,.12,.58),(1.3,.54,-.08,.44),(-1.5,.56,-.08,.42),(-2.1,.5,.0,.48),(-2.3,.46,.06,.52))],'Bois brun','Plancher',.18,'4f7862')
    q.block(-.35*k,0,.62*k,2.1*k,.86*k,.72*k,'Bois')
    for i in range(12):
        for s in (-1,1):
            q.block((-1.35+.18*i)*k,s*.432*k,.62*k,.015,.012,.72*k,'Bois brun')
    c = [(-.52,.95),(-.34,1.1),(0.,1.17),(.34,1.1),(.52,.95)]
    for (a,h),(b,g) in zip(c,c[1:]):
        planche(q,[(-1.5*k,k*a,k*h),(.82*k,k*a,k*h),(-1.5*k,k*b,k*g),(.82*k,k*b,k*g)],'Zinc',.025)
    for t in (0.,pi):
        g = Cadre(q,-.35*k,0,0,t)
        for u in (-.62,.05,.68):
            plat(g,k*u,-.445*k,.56*k,.34*k,.28*k,'Coque blanche')
            plat(g,k*u,-.452*k,.59*k,.27*k,.22*k,'honey')
            g.block(k*u,-.47*k,.52*k,.4*k,.07*k,.06*k,'c9483a')
    g = Cadre(q,.7*k,0,0,pi/2)
    plat(g,0,-.012,.3*k,.36*k,.6*k,'4f7862')
    q.vertical(-1.05*k,.14*k,1.05*k,1.72*k,.055*k,'Fonte',.05*k,8)
    lathe(q,-1.05*k,.14*k,[(1.72*k,.1*k),(1.75*k,.1*k),(1.82*k,.02*k)],'Fonte',8)
    assis(q,1.25*k,.1,.3*k,'c9a24a',1.2)
    assis(q,1.6*k,-.12,.34*k,'3f6c93',1.2)
    q.block(-1.95*k,.05,.36*k,.3,.24,.16,'b98a5a')
    q.tube((-2.3*k,0,.5*k),(-3.3*k,.05,-.1),.05,'Bois',.09,5)


def futreau(q, L=3., mat=True, voile=None):
    """A small barge at its mooring, with a bare mast or a little sail."""
    k = L/3.
    bordage(q,[tuple(k*w for w in s) for s in ((1.5,.2,.26,.5),(1.2,.29,.06,.38),(.6,.36,-.06,.28),(-1.,.37,-.06,.27),(-1.4,.32,.0,.32),(-1.5,.3,.03,.34))],'Goudron','Plancher',.13,eau.choice(('b5432f','4f7862','3f6c93','d3963a')))
    for u in (.7,-.1,-.9):
        q.block(k*u,0,.24*k,.12*k,.62*k,.03,'Bois')
    if mat:
        q.vertical(.35*k,0,0.,2.7*k,.035*k,'Bois',.02*k,6)
        for u,v in ((1.35,0.),(-1.3,0.),(-.1,.34),(-.1,-.34)):
            q.tube((.35*k,0,2.5*k),(k*u,k*v,.36*k),.008,'Fonte',n=3)
        if voile:
            f = Cadre(q,.35*k,0,0,radians(-116.),k)
            f.tube((-1.05,-.05,2.42),(1.05,-.05,2.42),.024,'Bois',n=5)
            voile_carree(f,1.9,2.4,.62,.26,8,6)
            q.tube((-1.5*k,0,.34*k),(-2.4*k,.04,-.1),.03,'Bois',.06,4)
            assis(q,-1.1*k,.05,.3*k,'3f6c93',1.15)
            assis(q,.8*k,-.05,.3*k,'e6dcc8',1.15)
        else:
            q.tube((-.9*k,.1,.42*k),(1.1*k,.1,.5*k),.05,'Voile',n=6)


def canoe(q, tone, deux=True, L=1.75):
    """A canoe with its paddlers."""
    bordage(q,[(L/2,.012,.08,.2),(.36*L,.1,-.02,.13),(.1*L,.16,-.04,.11),(-.1*L,.16,-.04,.11),(-.36*L,.1,-.02,.13),(-.5*L,.012,.08,.2)],tone,'Bois',.07)
    for i,u in enumerate((.24*L,-.26*L) if deux else (-.12*L,)):
        assis(q,u,0,.06,eau.choice(('e6732e','3f6c93','f1c84a','c9483a')),1.25)
        s = -1 if i else 1
        q.tube((u+.1,-s*.1,.36),(u+.16,s*.3,-.02),.011,'Plancher',n=4)
        q.block(u+.17,s*.31,-.02,.03,.09,.14,'Plancher')


def pecheur(p, x, d, a, ton, L=1.9):
    """An angler up to the knees in the river."""
    q = Cadre(p,x,d,EAU-.13,a)
    debout(q,0,0,0.,ton,.5,((.04,-.2,.36),(-.02,-.18,.33)),'d8c48c')
    q.tube((.02,-.12,.32),(.12,-.2-.86*L,.4+.5*L),.012,'Bois brun',.004,4)


def heron(p, x, d, z, a, h=.46, tone='9fb0bd'):
    q = Cadre(p,x,d,z,a,h)
    for s in (-1,1):
        q.tube((0,.05*s,0),(-.02,.04*s,.46),.016,'b08a4e',n=3)
    q.tube((.02,0,.52),(-.32,0,.44),.1,tone,.02,6)
    q.tube((.0,0,.5),(.14,0,.6),.085,tone,.045,6)
    q.tube((.12,0,.58),(.06,0,.78),.036,'f1ece0',.028,5)
    q.tube((.06,0,.77),(.12,0,.93),.028,'f1ece0',.03,5)
    q.tube((.11,0,.93),(.4,0,.89),.028,'e0a23e',.004,4)
    q.tube((.12,0,.95),(-.06,0,.93),.018,'2f3640',.003,3)


def sterne(p, x, d, z, a, k=.36, roulis=.3):
    """A tern on the wing."""
    q = Cadre(p,x,d,z,a,k)
    q.tube((.24,0,0),(-.3,0,.02),.07,'Coque blanche',.012,6)
    lathe(q,.23,0,[(-.05,.02),(.0,.055),(.05,.02)],'2b2f33',6)
    q.tube((.28,0,0),(.42,0,-.03),.016,'d9482f',.004,4)
    for s in (-1,1):
        w = [(.12,s*.04,.03),(.02,s*.42,.03+.18+s*roulis*.3),(-.24,s*.95,.03+.08+s*roulis*.62),(-.1,s*.4,.03+.15+s*roulis*.28),(-.12,s*.04,.03)]
        q.face(w if s > 0 else w[::-1],'e9edf0')
    for s in (-1,1):
        w = [(-.26,0,.02),(-.56,s*.12,.02),(-.3,s*.03,.02)]
        q.face(w if s < 0 else w[::-1],'Coque blanche')


def posee(p, x, d, z, a, k=.2):
    """A gull at rest on the sand."""
    q = Cadre(p,x,d,z,a,k)
    q.tube((.3,0,.3),(-.5,0,.34),.17,'Coque blanche',.03,6)
    lathe(q,.36,0,[(.32,.05),(.45,.1),(.56,.04)],'Coque blanche',6)
    q.face([(.2,-.12,.45),(-.5,-.05,.4),(-.5,.05,.4),(.2,.12,.45)],'a9b4bd')
    for s in (-1,1):
        q.vertical(0,.06*s,0,.24,.02,'d98a3a',n=3)


def tronc(p, x, d, a, L=2.6, seed=0):
    """A stranded tree, bleached by the sun: roots at one end, broken limbs along it."""
    r = Random(seed)
    q = Cadre(p,x,d,EAU+max(0.,lit(x,d)),a)
    lean = .16*L
    q.tube((-L/2,0,.12),(L/2,0,lean),.14*L/2.6,'Bois flotté',.05,7)
    for i in range(6):
        t = tau*i/6+r.uniform(-.3,.3)
        q.tube((-L/2+.05,0,.12),(-L/2-r.uniform(.1,.35),.42*cos(t),.16+.36*sin(t)+.1),.06,'Bois flotté',.012,4)
    for i in range(6):
        u = r.uniform(-.2,.48)*L
        z = .12+(u/L+.5)*(lean-.12)
        s = r.choice((-1,1))
        e = u+r.uniform(.2,.6), s*r.uniform(.2,.8), z+r.uniform(.05,.6)
        q.tube((u,0,z),e,.045,'Bois flotté',.014,4)
        q.tube(entre((u,0,z),e,.6),(e[0]+r.uniform(-.1,.3),e[1]+s*r.uniform(.05,.3),e[2]+r.uniform(.0,.3)),.02,'Bois flotté',.006,3)


p = city_parts()
x, d, cap, l, _ = routes[0]
barge = Cadre(p,x,d,EAU,cap)
gabare(barge,l)
lathe(barge,.62,-.2,[(1.62,.03),(1.68,.075),(1.82,.075),(1.88,.02)],'Verre de lanterne',6)
barge.tube((.75,0,1.92),(.62,-.2,1.9),.012,'Fonte',n=3)
p.draw('Gabare',0,0,0)
feu('Gabare • lanterne',xyz(*barge.point(-.5,-.5,1.7)),44.,.12,'ffc47c')   # it lights the sail from the deck
feu('Gabare • blason',xyz(*barge.point(.27,1.32,2.24)),23.,.28,'ffe1aa',xyz(*barge.point(1.5,.81,3.99)))
x, d, z = barge.point(.75,0,6.55)
flamme = tricolour('Girouette',x,d,z+.1,1.5,('c9483a','d8604a'),2.75)
for v in flamme.data.vertices:                            # the cloth is cut to a long pennant
    v.co.z *= .4*(1.-.5*v.co.x)
p = city_parts()
x, d, cap, l, _ = routes[1]
futreau(Cadre(p,x,d,EAU,cap),l,True,True)
TOUE = Cadre(p,-6.1,-40.3,EAU,.14)
toue(TOUE)
toue(Cadre(p,-9.4,-6.6,EAU,2.8),3.4)
for x,o,a,l,mat in ((4.4,-.6,.0,3.2,True),(7.9,-.66,-.04,2.7,True),(10.9,-.62,-.1,3.4,True),(12.9,-.6,-.06,2.2,False),(-3.3,-.6,-.22,2.8,True),(-6.9,-.6,-.28,3.,True),(17.4,-.6,-.1,3.,True),(21.6,-.6,-.16,2.6,True)):
    futreau(Cadre(p,x,float(sud(x))+o,EAU,a+(pi if l > 3. else 0.)),l,mat)
for x,d,a,l,mat in ((9.6,-39.2,-.3,2.6,False),(11.9,-40.6,-.5,2.9,True),(-11.,-41.6,.1,2.4,False),(-14.6,-15.2,.5,2.2,False)):
    futreau(Cadre(p,x,d,EAU,a),l,mat)
for x,d,a,tone,deux in ((-1.4,-11.6,.5,'d9482f',True),(-2.7,-15.4,.62,'f1b93a',True),(3.7,-2.4,2.9,'4f7a4d',False),(12.6,-26.4,2.7,'d9482f',True),(15.4,-25.2,2.75,'3f8fb0',True),(-9.2,-24.2,.3,'f1b93a',True)):
    canoe(Cadre(p,x,d,EAU,a),tone,deux)
for i,(x,d) in enumerate(((13.8,-42.6),(14.5,-42.95),(15.2,-43.3))):  # canoes drawn up on the beach
    q = Cadre(p,x,d,EAU+max(.02,lit(x,d))+.02,1.1+.05*i)
    bordage(q,[(.9,.012,.08,.2),(.6,.1,-.02,.13),(-.6,.1,-.02,.13),(-.9,.012,.08,.2)],('d9482f','f1b93a','3f8fb0')[i],'Bois',.07)
p.draw('Bateaux',0,0,0)
x, d, z = TOUE.point(-1.05,.14,1.76)
bd.plume('Poêle',x,d,z,3.1,mouth=.07,lean=-.5,wide=.15,haze=.05,seed=3,paint=False)

p = city_parts()
for i,(x,d,a) in enumerate(((-3.6,-36.9,.3),(1.9,-36.6,-.25),(7.2,-35.2,.5),(-7.9,-27.2,2.8),(12.9,-19.9,.4),(-17.6,-16.9,2.9),(5.6,-7.4,.2))):
    pecheur(p,x,d,a,habits[(3*i+1)%12])
for i,(x,d,a) in enumerate(((-.9,-29.4,2.6),(2.6,-30.3,.4),(9.4,-29.3,2.9),(6.3,-4.7,.3),(10.4,-8.9,2.8),(-5.8,-4.1,.3),(16.8,-17.2,.2),(-19.4,-22.6,.4),(-9.4,-31.3,2.7),(18.4,-34.2,2.8))):
    heron(p,x,d,EAU+max(-.06,lit(x,d)),a,.5,('9fb0bd','f4f3ee')[i%3 == 1])
gris = Random(5)
for x,d,n,e in ((-6.6,-32.6,9,1.2),(5.2,-33.6,7,1.),(12.6,-17.4,7,1.1),(-6.6,-4.6,6,.8),(8.2,-6.8,6,.8),(-19.2,-21.4,6,1.),(19.6,-33.9,7,1.2)):
    for _ in range(n):
        a, b = x+gris.gauss(0,e), d+gris.gauss(0,.45*e)
        if lit(a,b) > .02:
            posee(p,a,b,EAU+lit(a,b),gris.uniform(-.5,.5)+(pi if gris.random() < .4 else 0.),gris.uniform(.2,.26))
for x,d,z,a,k,roulis in ((-6.,-30.,1.1,2.6,.62,.35),(-4.4,-31.,1.9,2.4,.6,-.2),(-7.6,-27.6,2.1,2.9,.56,.15),(-2.6,-26.4,.7,.4,.56,-.3),(9.6,-27.,1.3,2.7,.6,.3),(11.2,-24.4,.6,2.5,.54,-.2),
                         (-3.8,-8.,.9,2.7,.5,.2),(-6.2,-6.4,1.5,.5,.48,-.25),(3.2,-9.4,.3,2.8,.5,.3),(15.,-20.4,1.1,2.6,.56,.2),(-15.6,-20.,1.3,.4,.56,-.3),(17.6,-28.4,1.5,2.8,.58,.25)):
    sterne(p,x,d,z,a,k,roulis)
p.draw('Pêcheurs et oiseaux',0,0,0)
p = city_parts()
for i,(x,d,a,l) in enumerate(((-6.9,-30.6,.35,3.2),(6.9,-32.2,2.7,2.6),(13.6,-16.6,.2,2.8),(-4.,-20.2,2.6,1.9),(-19.,-20.2,.5,2.6),(19.,-32.8,-.2,2.8),(9.3,-7.4,2.9,2.),(-7.4,-4.1,.1,1.9))):
    tronc(p,x,d,a,l,i)
p.draw('Bois flottés',0,0,0)

# --- The city behind ---------------------------------------------------------------------
group('17  •  La ville')


def hotel_de_ville(h):
    """The town hall: a white palace with high slate pavilions and a slim belfry. h is the height to the tip."""
    b, w = city_parts(), 1.2*h
    b.block(0,0,.17*h,w,.5*h,.34*h,'Tuffeau')
    b.block(0,0,.345*h,1.03*w,.54*h,.03*h,'Tuffeau ancien')
    for u,l,top in ((-.42*w,.3*h,.66*h),(.42*w,.3*h,.66*h),(0.,.42*h,.72*h)):
        b.block(u,-.03*h,.2*h,l,.56*h,.4*h,'Tuffeau')
        rings(b,[[(u+i*k*l/2,-.03*h+j*(k*.28*h),z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,k in ((.4*h,1.08),(.44*h,1.04),(top-.02*h,.4),(top,.36))],'Ardoise bleue')
    rings(b,[[(i*k*.49*w,j*r*h,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,k,r in ((.35*h,1.,.27),(.5*h,.9,.06))],'Ardoise')
    for i in range(13):
        u = (i-6)*w/13.5
        for z in (.04*h,.19*h):
            arch(b,u,-.254*h-(.058*h if abs(u) < .21*h or abs(u) > .32*w else 0.),z,.05*h,.12*h,.025*h,'cool' if i%3 else 'honey')
    b.block(0,0,.66*h,.15*h,.15*h,.3*h,'Tuffeau')
    for k in range(4):
        f = Cadre(b,0,0,0,k*pi/2)
        arch(f,0,-.077*h,.66*h,.07*h,.12*h,.035*h,'Ombre')
        lathe(b,.085*h*(1 if k in (0,3) else -1),.085*h*(1 if k < 2 else -1),[(.78*h,.018*h),(.86*h,.002*h)],'Tuffeau',4)
    lathe(b,0,0,[(.81*h,.115*h),(.83*h,.11*h),(.88*h,.05*h),(.88*h,.04*h),(.93*h,.04*h),(.93*h,.05*h),(h,.002*h)],'Ardoise',8,pi/8)
    return b


def gare(w):
    """The railway station: two great arches of glass between four stone piers with statues."""
    h = .42*w
    b = bd.hall(w,1.15*w,h,naves=2,wall='Tuffeau',roof='a9bcc6',trim='Tuffeau',glass='cool')
    y = -.575*w
    for u in (-.5*w,-.07*w,.07*w,.5*w):
        b.block(u,y-.02*w,.42*h,.075*w,.1*w,.84*h,'Tuffeau')
        b.block(u,y-.02*w,.86*h,.1*w,.125*w,.05*h,'Tuffeau ancien')
        lathe(b,u,y-.03*w,[(.88*h,.03*w),(1.02*h,.022*w),(1.1*h,.014*w),(1.16*h,.004*w)],'Tuffeau ancien',6)
    for s in (-1,1):
        b.block(s*.61*w,.1*w,.26*h,.2*w,1.1*w,.52*h,'Tuffeau')
        rings(b,[[(s*.61*w+i*k*.1*w,.1*w+j*(.45+.1*k)*w,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,k in ((.52*h,1.08),(.8*h,.2))],'Ardoise')
    return b


def quartier(x, d):
    if d < 36.:
        return ville.rng.choices(('old','quarter'),(2,1))[0]
    if d > 59.:                                           # the town ends in gardens above the Cher
        return ville.rng.choices(('villas','park','field'),(.5,4,2))[0]
    return ville.rng.choices(('quarter','old','villas','park'),(5,2,2,1.6))[0]


ville.avenue([(2.8,16.),(2.6,24.),(2.45,34.)],1.2,trees=False)
ville.avenue([(2.45,34.),(2.4,52.),(2.45,84.)],1.2)
x, d = ville.spot(-.35,.4515)
ville.put(gare(4.4),x,d,.1,name='Gare',flood=.25)
ville.reserve(x+.1,d-4.6,4.2,4.6,.1)
x, d = ville.spot(3.55,.451)
ville.put(hotel_de_ville(3.6),x,d,.1,name='Hôtel de ville',flood=.3)
ville.reserve(x+.3,d-3.4,3.4,3.6,.1)
for u,t,h,look in ((-14.4,.455,3.4,dict(spires=1,head='spire')),(12.6,.459,3.4,dict(spires=1,head='spire')),(17.8,.449,2.8,dict(spires=1,head='needle')),(6.9,.4445,2.5,dict(spires=1,head='needle')),
                   (-19.4,.4445,2.3,dict(spires=1,head='spire'))):
    ville.put(bd.church(h,wall='cream',trim='stone',roof='slate',cap='slate',clock=False,**look),*ville.spot(u,t),.6,flood=.25)
ville.fill(quartier,walls=('f8f1e2','f1e6ce','fbf7ed','eadec4','f0dfc2','e2dacb'),roofs=('52607a','5f6f87','485469','6e7e95','5a687f'),
           roof=('gable','hip','mansard'),old=('gable','gabled','hip','gable'),lit=.3,lamps=0,where=bati,fit=True,leafy=1.25,lawn='7f9a55',crops=('8a9d55','a3a95e','6f8d4c','bcae66'),
           trees=('4a6a38','638440','3b5a33','7d9549'))
ville.stats()

group('18  •  Le Cher et l’horizon')
cher = bd.water('Le Cher',near=78.,far=96.,level=ville.base(80.)-.03,top=.4215,deep='4d86a0',haze=(.18,.24),glitter=.4)
bd.plain('Vallée du Cher',61,near=96.,far=166.,level=cher.base(96.)+.02,top=.4005,turn=.42,shrink=.4,cell=(8.4,6.4),haze=(.22,.44),paint=60.,
         crops=('8a9d55','a3a95e','6f8d4c','bcae66','7d9450'),roofs=('55637a','6a7a90','9a6150'),walls=('f3ead6','e9dcc0'),woods=.2,villages=.07,leafy=1.1)
coteau = bd.hills('Coteaux du Cher',[(-34,.62),(-24,.55),(-17,.66),(-11,.5),(-6,.4),(-2.6,.66),(-.5,1.06),(1.5,.56),(4,.34),(9,.4),(14,.56),(19,.66),(25,.5),(34,.6)],160.,.4075,haze=.27,sky=.06,seed=8,detail=.7)
bd.hills('Plateau de Champeigne',[(-34,.52),(-20,.6),(-8,.5),(4,.56),(16,.48),(34,.56)],190.,.4015,haze=.45,sky=.1,seed=4,detail=.55,rugged=.1)
bd.hills('Plateau de Sainte-Maure',[(-34,.46),(-16,.42),(0,.5),(15,.44),(34,.46)],208.,.3965,haze=.6,sky=.13,seed=6,detail=.5,rugged=.06)
bd.hills('Horizon',[(-34,.34),(-18,.38),(2,.33),(17,.38),(34,.34)],224.,.3915,haze=.74,sky=.16,seed=9,detail=.45,rugged=.05)


def donjon(h):
    """A square keep on its hill, with a figure on top."""
    b, w = city_parts(), .52*h
    b.block(0,0,.42*h,w,w,.84*h,'Tuffeau gris')
    for k in range(4):
        f = Cadre(b,0,0,0,k*pi/2)
        for u in (-.42,0.,.42):
            f.block(u*w,-.53*w,.36*h,.16*w,.1*w,.72*h,'Tuffeau gris')
        for u,z in ((-.2,.5),(.2,.5),(-.2,.26)):
            plat(f,u*w,-.52*w,z*h,.09*w,.14*h,'Ombre')
    b.block(-.2*w,.1*w,.88*h,.5*w,.6*w,.12*h,'Tuffeau gris')
    lathe(b,.24*w,-.2*w,[(.84*h,.07*w),(.94*h,.04*w),(h,.01*w)],'Bronze',6)
    b.block(.9*w,.2*w,.12*h,1.2*w,.3*w,.28*h,'Tuffeau gris')
    return b


def chateau(w):
    """A Renaissance house round three sides of a court, with an old keep at its back and square gardens in front."""
    b, h = city_parts(), .16*w
    for u,v,a,l in ((-.3,.1,.14,.42),(.3,.1,.14,.42),(0.,.3,.72,.14)):
        b.block(u*w,v*w,h/2,a*w,l*w,h,'Tuffeau')
        rings(b,[[(u*w+i*(a*w/2+.01*w)*k,v*w+j*(l*w/2+.01*w)*q,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                 for z,k,q in ((h,1.,1.),(2.*h,.7 if a > l else .06,.06 if a > l else .7))],'Ardoise bleue')
        for t in range(4):
            f, span, out = Cadre(b,u*w,v*w,0,t*pi/2), (a,l)[t%2], (l,a)[t%2]
            for i in range(n := max(2,round(span/.07))):
                for z in (.1*h,.56*h):
                    plat(f,((i+.5)/n-.5)*span*w,-out*w/2-.004*w,z,.026*w,.28*h,'smoke')
                if i%2 == 0:
                    f.block(((i+.5)/n-.5)*span*w,-out*w/2+.012*w,1.24*h,.03*w,.04*w,.42*h,'Tuffeau')
    b.block(.36*w,.36*w,1.1*h,.17*w,.17*w,2.2*h,'Tuffeau ancien')
    rings(b,[[(.36*w+i*k*.09*w,.36*w+j*k*.09*w,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,k in ((2.2*h,1.06),(3.*h,.05))],'Ardoise')
    return b


# The château lies on a terrace beyond the Cher, its gardens fall towards us.
CHU, CHD = 1.75, 101.
def terrasse(u, t):
    """A point of the garden slope in the frame: t runs from its lower edge to the house."""
    d = CHD+4.*t
    x, z = lens.at(CHU+u*(1.-.1*t),.4208-.0112*t,d)
    return x, d, z


b = city_parts()
b.face([terrasse(*q) for q in ((-1.75,-.12),(1.75,-.12),(1.7,1.1),(-1.7,1.1))],'8fa95c')
for i in range(7):
    for j in range(4):
        u, t, m = (i-3)*.46, .04+.25*j, ('c9566a','d9a441','9b6fae','7da04c','e7dcc0','b8506a','86a852')[(3*i+2*j)%7]
        for k,(a,e,g,tone) in enumerate(((.2,.1,0.,'4f7238'),(.165,.08,.006,'dcd0ae'),(.13,.06,.012,m),(.05,.024,.018,'4f7238'))):
            b.face([(x,d-.3*g,z+g) for x,d,z in (terrasse(u-a,t+.1-e),terrasse(u+a,t+.1-e),terrasse(u+a,t+.1+e),terrasse(u-a,t+.1+e))],tone)
bd.put(b,'Jardins du château',0.,0.,0.,haze=.17,paint=True)
x, d, z = terrasse(0.,1.12)
bd.put(chateau(2.7/lens.scale(d,z)),'Château de la Renaissance',x,d,z-.02,.12,haze=.16,flood=.2,paint=True)
x, d, z = coteau.crest(-.55)
bd.put(donjon(.85/lens.scale(d,z)),'Donjon',x,d-.5,z-.12,.35,haze=.26,flood=.2,paint=True)

# White cliffs over the river with houses cut into them, vines on top.
def paroi(u, t, saillie=0.):
    """The face of the cliff: u in the frame, t from its foot to its edge."""
    d = 101.-.34*float(bd._fractal(1.1*u,.5*t,23,3))-.16*float(bd._fractal(.5*u,7.*t,27,2))-saillie+.9*t
    bord = .4193-(.0162+.003*float(bd._fractal(.23*u,0.,29,3)))*float(doux((-8.2-u)/2.4)+.03)
    x, z = lens.at(u,.4193+(bord-.4193)*t,d)
    return x, d, z


def falaise(u0, u1, name):
    n, k = round((u1-u0)/.09), 9
    b = city_parts()
    vs = [paroi(u0+(u1-u0)*i/n,j/k) for i in range(n+1) for j in range(k+1)]
    for m,lits in (('Tuffeau',(0,1,3,4,6,7)),('Tuffeau ancien',(2,5,8))):   # beds of two tones
        b.add(vs,[(i*(k+1)+j,(i+1)*(k+1)+j,(i+1)*(k+1)+j+1,i*(k+1)+j+1) for i in range(n) for j in lits],m)
    r = Random(round(10*u0))
    u = u0+.3
    while u < u1-1.4:                                      # doors, windows and chimneys of the cave houses, cellars with wide mouths
        for t,w,h in ((.1,.09,.2),(.14,.06,.13),(.46,.055,.13)) if r.random() < .7 else ((.08,.19,.27),):
            v = u+r.uniform(-.1,.1)
            x, d, z = paroi(v,t,.35)
            q = lens.scale(d,z)
            arch(b,x,d,z,1.5*w/q,1.35*h/q,.7*w/q,'Enduit blanc')
            arch(b,x,d-.05,z,w/q,h/q,.5*w/q,'honey' if r.random() < .25 else 'Ombre')
        if r.random() < .5:
            x, d, z = paroi(u,1.)
            b.block(x,d,z+.12,.12,.12,.34,'Tuffeau ancien')
        if r.random() < .45:                               # a front of masonry under a slate roof
            x, d, z = paroi(u+.35,.05,.75)
            q = lens.scale(d,z)
            f = Cadre(b,x,d,z-.05,0.)
            f.block(0,0,.16/q,.42/q,.4/q,.34/q,'Enduit blanc')
            batiere(f,.42/q,.4/q,.32/q,.16/q,'Ardoise','Enduit blanc')
            for o in (-.12,0.,.12):
                plat(f,o/q,-.21/q,.12/q,.05/q,.11/q,'smoke')
        u += r.uniform(.34,.62)
    for i in range(round((u1-u0-1.2)/.13)):                # rows of vines above the edge
        u = u0+.13*i
        a, c = paroi(u,1.), paroi(u+.07,1.)
        x, z = lens.at(u+.32,.3975+.004*float(1.-doux((-9.-u)/2.4)),a[1]+7.)
        b.face([(a[0],a[1]+.5,a[2]+.03),(c[0],c[1]+.5,c[2]+.03),(x+.09,a[1]+7.,z),(x,a[1]+7.,z)],('7f9a42','a9a662')[i%2])
    bd.put(b,name,0.,0.,0.,haze=.17,flood=.12,paint=True)


falaise(-24.5,-8.4,'Falaises de tuffeau')
vignes = city_parts()                                    # vines on the far slopes
for u0,u1,t0,t1,m in ((9.4,11.6,.1,.6,'7f9a42'),(12.2,14.6,.12,.64,'8ea24c'),(15.4,17.6,.1,.58,'7f9a42'),(18.6,21.2,.1,.6,'8ea24c'),(5.4,7.,.14,.6,'7f9a42'),(-4.6,-3.1,.12,.6,'8ea24c')):
    for i in range(9):
        a, b = u0+(u1-u0)*i/9, u0+(u1-u0)*(i+.5)/9
        for e,g,tone in ((a,b,m),(b,a+(u1-u0)/9,'c9c08e')):
            vignes.face([(x,d-.3,z+.03) for x,d,z in (coteau.slope(e+.5,t1),coteau.slope(g+.5,t1),coteau.slope(g,t0),coteau.slope(e,t0))],tone)
bd.put(vignes,'Vignes',0.,0.,0.,haze=.24,paint=True)
for u,h in ((10.4,2.6),(-7.4,2.6),(16.6,3.)):
    x, d, z = coteau.crest(u)
    bd.put(bd.church(h,wall='cream',trim='stone',roof='slate',cap='slate',clock=False,spires=1,head='needle'),'Clocher',x,d-.6,z-.3,.5,haze=.28,paint=True,scale=.8)


def montgolfiere(name, u, top, r, tons):
    """A hot-air balloon, r metres wide in the frame, before the plateau."""
    d = 118.
    x, z = lens.at(u,top,d)
    r /= lens.scale(d,z)
    b = city_parts()
    profil_ = [(.0,.2),(.3,.38),(.78,.72),(1.25,.95),(1.65,1.),(2.,.93),(2.3,.72),(2.52,.42),(2.62,.1)]
    for i in range(16):
        a, c = tau*i/16, tau*(i+1)/16
        for (h,w),(g,v) in zip(profil_,profil_[1:]):
            b.face([(r*w*cos(a),r*w*sin(a),r*h),(r*w*cos(c),r*w*sin(c),r*h),(r*v*cos(c),r*v*sin(c),r*g),(r*v*cos(a),r*v*sin(a),r*g)],tons[i%len(tons)])
    lathe(b,0,0,[(2.6*r,.12*r),(2.63*r,.02*r)],tons[0],12)
    b.block(0,0,-.62*r,.34*r,.34*r,.26*r,'Bois')
    for i in (-1,1):
        for j in (-1,1):
            b.tube((.15*r*i,.15*r*j,-.5*r),(.14*r*i,.14*r*j,.05*r),.014*r,'Fonte',n=3)
    lathe(b,0,0,[(-.3*r,.02*r),(-.2*r,.06*r),(.0,.01*r)],'Verre de lanterne',6)
    bd.put(b,name,x,d,z,.2,haze=.1,paint=True)
    # A short burst of burner light through the lower part of the envelope.
    feu(name+' • brûleur',xyz(x,d-.91*r,z-.13*r),35.*r*r,.19*r,'ff8c39',xyz(x,d-.62*r,z+.93*r))


montgolfiere('Montgolfière',.55,.3765,.62,('c9483a','f6ead0','c9483a','e6a63c'))
montgolfiere('Montgolfière • 2',-12.4,.373,.4,('3f6fa0','f6ead0','3f6fa0','f6ead0'))

# --- The dance café on the near bank --------------------------------------------------------
group('19  •  La guinguette')
for name,tone in (('Ampoule rouge','ff5d45'),('Ampoule jaune','ffd23e'),('Ampoule verte','6fdc7c'),('Ampoule bleue','5ab4ff'),('Ampoule orange','ff9d3c')):
    surface(name,tone,.3,glow=2.3)
ampoules = 'Ampoule rouge','Ampoule jaune','Ampoule verte','Ampoule jaune','Ampoule bleue','Ampoule orange'
PISTE, RAYON, SOL = (1.5,-44.6), 2.25, -.33             # the dance floor and its height


def guirlande(p, a, b, creux, n, k0=0):
    """Coloured bulbs on a string between two points."""
    avant = a
    for i in range(1,n+1):
        t = i/n
        x, d, z = entre(a,b,t)
        z -= creux*4.*t*(1.-t)
        p.tube(avant,(x,d,z),.007,'Fonte',n=3)
        avant = x, d, z
        if i < n:
            lathe(p,x,d,[(z-.085,.006),(z-.05,.036),(z-.01,.012)],ampoules[(i+k0)%6],6)


def table(q, u, v, z, chaises=4, phase=0., plein=.75, nappe_='Toile'):
    """A round table with chairs and guests."""
    q.vertical(u,v,z,z+.2,.02,'Fonte',n=5)
    lathe(q,u,v,[(z+.2,.22),(z+.225,.22)],nappe_,12)
    for i in range(2+chaises%2):                          # bottles and glasses
        a = 2.1*i+phase
        q.vertical(u+.1*cos(a),v+.1*sin(a),z+.225,z+(.33 if i == 0 else .28),.016,('4d6b45','Coque blanche','8c2f3c')[i],.008 if i == 0 else .016,5)
    for i in range(chaises):
        a = phase+tau*i/chaises
        f = Cadre(q,u+.36*cos(a),v+.36*sin(a),z,a-pi/2)
        f.block(0,0,.12,.15,.15,.02,('c9483a','4f7862','3f6c93','e6a63c')[(i+int(9*phase))%4])
        f.block(0,.075,.22,.15,.02,.13,('c9483a','4f7862','3f6c93','e6a63c')[(i+int(9*phase))%4])
        for k in (-.06,.06):
            for o in (-.06,.06):
                f.vertical(k,o,0.,.12,.009,'Fonte',n=3)
        if eau.random() < plein:
            assis(f,0,-.01,.13,eau.choice(habits),1.5)


p = city_parts()
x, d = PISTE
lathe(p,x,d,[(SOL-.4,RAYON+.02),(SOL-.05,RAYON+.02),(SOL-.05,RAYON+.07),(SOL,RAYON+.07)],'Bois',36)
for i in range(18):                                       # boards of the floor, light and dark by turns
    a, b = -RAYON+.25*i, -RAYON+.25*(i+1)
    la, lb = (sqrt(max(0.,RAYON**2-t*t)) for t in (a,b))
    v = [(x-la,d+a,SOL+.006),(x+la,d+a,SOL+.006),(x+lb,d+b,SOL+.006),(x-lb,d+b,SOL+.006)]
    p.face(v if min(la,lb) > .01 else v[2:]+v[:1] if la < .01 else v[:3],('Plancher','d3ac7d')[i%2])
MAT = SOL+3.1
p.vertical(x,d,SOL,MAT,.055,'Bois',.04,8)                  # a mast in the middle, from which the strings run to twelve posts
lathe(p,x,d,[(MAT,.05),(MAT+.06,.1),(MAT+.2,.13),(MAT+.34,.06),(MAT+.4,.01)],'Verre de lanterne',8)
poteaux = [(x+(RAYON+.32)*cos(tau*i/12+.13),d+(RAYON+.32)*sin(tau*i/12+.13)) for i in range(12)]
for i,(a,b) in enumerate(poteaux):
    z = EAU+lit(a,b)
    p.vertical(a,b,z-.05,SOL+1.55,.032,'Coque blanche',.026,6)
    lathe(p,a,b,[(SOL+1.55,.03),(SOL+1.6,.05),(SOL+1.65,.01)],'c9483a',6)
    guirlande(p,(x,d,MAT-.04),(a,b,SOL+1.54),.2,13,i)
    guirlande(p,(a,b,SOL+1.5),(*poteaux[(i+1)%12],SOL+1.5),.14,7,2*i)
for i in range(2):                                         # steps down to the meadow
    p.block(x+1.1,d-RAYON-.12-.15*i,SOL-.05-.07*i,1.1,.18,.09,'Plancher')


def danseurs(p, u, v, a, robe, veste):
    """A couple in the middle of a waltz."""
    q = Cadre(p,u,v,SOL+.01,a)
    debout(q,0,-.1,0,robe,.53,((-.16,.15,.4),(.21,.06,.42)),jupe=True)
    debout(q,0,.12,0,veste,.58,((.21,-.14,.42),(-.12,-.17,.36)))


for i,(r,t) in enumerate(((1.55,.2),(1.6,1.25),(1.5,2.3),(1.62,3.35),(1.5,4.4),(1.6,5.4),(.75,.9),(.8,3.9))):
    danseurs(p,x+r*cos(t),d+r*sin(t),t+.8*i,('c9483a','f1c84a','f4efe4','3f8fb0','e07a8c','d9482f','8cb86a','f4efe4')[i],('2f3e50','f1ece0','7a5a45','2f3e50','f1ece0','6b4a63','2f3e50','c9a24a')[i])
# The band on its little stage: accordion, double bass and guitar.
q = Cadre(p,-2.15,-43.7,SOL,.5)
q.block(0,0,-.1,2.1,1.3,.28,'Plancher')
q.block(0,.6,.55,2.1,.05,1.1,'4f7862')
for i in range(7):
    q.block((i-3)*.3,.565,.55,.14,.02,1.08,'Coque blanche')
for u in (-1.,1.):
    q.vertical(u,-.6,0.,1.35,.03,'Coque blanche',n=6)
for i in range(7):                                         # striped canvas over the stage
    a, b = -1.1+2.2*i/7, -1.1+2.2*(i+1)/7
    v = [(a,-.72,1.3),(b,-.72,1.3),(b,.66,1.62),(a,.66,1.62)]
    q.face(v,('c9483a','Toile')[i%2])
    q.face([(g,h,z-.012) for g,h,z in v[::-1]],('c9483a','Toile')[i%2])
    q.face([(a,-.722,1.18),(b,-.722,1.18),(b,-.722,1.3),(a,-.722,1.3)],('c9483a','Toile')[i%2])
q.block(-.55,-.05,.12,.2,.2,.24,'Bois')
assis(q,-.55,-.05,.24,'2f3e50',1.5)                        # the accordion player
for i in range(7):
    q.block(-.55+(i-3)*.045,-.2,.4+.006*(i-3)**2*.3,.04,.12,.2,'c9483a' if i%2 else 'f4efe4')
for s in (-1,1):
    q.block(-.55+s*.185,-.2,.405,.05,.13,.22,'2b2f33')
debout(q,.2,.12,.04,'7a3b3b',.52,((.1,-.12,.4),(.02,-.14,.24)))
for z0,r in ((.1,.13),(.3,.09),(.44,.11)):                 # the double bass
    q.tube((.24,-.1,z0+.04),(.24,-.03,z0+.045),r,'8f4a2a',n=10)
q.tube((.24,-.06,.5),(.24,-.03,.86),.022,'Bois brun',n=5)
debout(q,.72,0.,.04,'f1c84a',.5,((.02,-.14,.27),(.2,-.1,.33)))
q.tube((.68,-.13,.3),(.72,-.1,.31),.08,'c98a4a',n=8)
q.tube((.74,-.12,.31),(.98,-.1,.4),.016,'Bois brun',n=4)
guirlande(p,q.point(-1.1,-.72,1.42),q.point(1.1,-.72,1.42),.06,9,3)
# The bar: a painted hut, a counter under a striped awning, barrels of Vouvray beside it.
BAR = 6.05,-45.4
q = Cadre(p,*BAR,EAU+lit(*BAR)+.02,-.42)
q.block(0,.1,.55,2.,1.2,1.1,'3f7f95')
for i in range(9):
    q.block((i-4)*.23,-.505,.5,.02,.012,.98,'35697c')
batiere(Cadre(q,0,.1),2.,1.2,1.1,.42,'Zinc','3f7f95',.12,.08)
plat(q,0,-.512,.5,1.5,.46,'honey')
q.block(0,-.6,.47,1.66,.24,.05,'Plancher')
for i in range(8):
    a, b = -.92+1.84*i/8, -.92+1.84*(i+1)/8
    for v in ([(a,-1.18,.92),(b,-1.18,.92),(b,-.5,1.12),(a,-.5,1.12)],[(a,-1.18,.83),(b,-1.18,.83),(b,-1.18,.92),(a,-1.18,.92)]):
        q.face(v,('d3963a','Toile')[i%2])
for u in (-.45,.1,.55):
    lathe(q,u,-.6,[(.495,.03),(.58,.03),(.63,.012)],('4d6b45','8c2f3c','4d6b45')[int(2*u)%3],6)
debout(q,.0,-.3,.1,'f4efe4',.52)
for i,(u,v,z) in enumerate(((1.5,-.45,0.),(1.5,-.08,0.),(1.5,.29,0.),(1.5,-.265,.31),(1.5,.105,.31),(1.5,-.08,.62))):
    tonneau_couche(q,u,v,z,.18,.46)
p.draw('Guinguette',0,0,0)

p = city_parts()
tables = [(-1.7,-47.5,4,.2),(-.5,-48.1,4,.9),(.8,-48.4,3,.3),(2.2,-48.2,4,.6),(3.4,-47.7,4,.1),(-2.6,-46.3,4,.5),(-3.4,-48.4,3,.1),(-1.4,-49.4,4,.4),(.4,-49.8,4,.8),(2.,-49.7,3,.2),(4.,-42.6,4,.7),(5.2,-42.9,3,.3),(-.4,-41.9,3,.4)]
for i,(a,b,n,t) in enumerate(tables):
    table(p,a,b,EAU+lit(a,b),n,t,.8,('Toile','c9483a','Toile','f1c84a')[i%4])
for i,(a,b) in enumerate(((4.5,-46.4),(4.1,-48.9),(5.4,-47.7),(-3.9,-45.2),(7.7,-46.6))):  # barrels to stand at
    z = EAU+lit(a,b)
    tonneau(p,a,b,z,.17,.42)
    p.vertical(a+.05,b,z+.42,z+.52,.018,'8c2f3c',.008,5)
    for k in range(3):
        c = tau*k/3+i
        debout(p,a+.36*cos(c),b+.36*sin(c),z,eau.choice(habits),.52,((-.14*cos(c),-.14*sin(c),.36),),jupe=k == 1)


def velo(p, x, d, z, a, ton, cycliste=True):
    """A bicycle, with somebody on it if it rolls."""
    q = Cadre(p,x,d,z,a)
    for u in (-.2,.2):
        archivolt(q,u,-.008,.12,.105,.105,.014,.016,'2b2f33',12,0.,tau)
    for a_,b_ in (((-.2,0,.12),(-.07,0,.3)),((-.07,0,.3),(.15,0,.3)),((.15,0,.33),(.2,0,.12)),((-.2,0,.12),(-.02,0,.12)),((-.02,0,.12),(.15,0,.3)),((-.02,0,.12),(-.07,0,.33))):
        q.tube(a_,b_,.012,ton,n=4)
    q.tube((.14,-.07,.36),(.14,.07,.36),.012,'2b2f33',n=4)
    if cycliste:
        t = eau.choice(habits)
        q.tube((-.07,0,.33),(.02,0,.55),.06,t,.055,6)
        q.tube((.02,0,.55),(.14,.03,.37),.02,t,n=4)
        q.tube((-.06,.03,.33),(.03,.03,.24),.028,'293445',n=4)
        q.tube((.03,.03,.24),(-.02,.03,.08),.022,'c1845a',n=4)
        lathe(q,.05,0,[(.58,.03),(.64,.045),(.7,.02)],'c1845a',6)
        lathe(q,.045,0,[(.65,.05),(.71,.03)],eau.choice(('f1ece0','c9483a','3f6c93')),6)
    else:
        q.tube((-.05,0,.1),(-.1,.1,0),.01,'2b2f33',n=3)


for i,t in enumerate((6,13,20,27,31,38,45,52,60)):
    (a,b), (c,e) = chemin[t], chemin[t+1]
    k = (-1,1)[i%2]
    o = .22*k
    s = atan2(e-b,c-a)
    velo(p,a-o*sin(s),b+o*cos(s),EAU+lit(a,b)+.01,s+(0. if k > 0 else pi),('c9483a','3f6c93','e6a63c','4f7862')[i%4])
for i in range(7):
    velo(p,7.4+.26*i,-49.7-.05*i,EAU+lit(7.4+.26*i,-49.7-.05*i),1.2+.1*(i%2),('c9483a','3f6c93','e6a63c','4f7862')[i%4],False)
for x,d,a in ((-8.2,-50.6,0.),(-13.6,-49.8,0.),(10.8,-51.,0.),(16.4,-51.7,-.2),(-17.6,-47.2,.1),(13.9,-44.6,-.3)):
    q = Cadre(p,x,d,EAU+lit(x,d),a+pi)
    q.block(0,0,.16,.9,.26,.04,'Bois')
    q.block(0,.14,.32,.9,.03,.18,'Bois')
    for s in (-1,1):
        q.block(s*.34,0,.07,.05,.22,.16,'Pierre du quai')
for i in range(11):                                        # a post and rail fence along the meadow
    a, b = -26.+1.5*i, -54.4-.1*i
    z = EAU+lit(a,b)
    p.vertical(a,b,z-.05,z+.42,.035,'Bois flotté',n=5)
    for h in (.18,.36):
        p.tube((a,b,z+h),(a+1.5,b-.1,EAU+lit(a+1.5,b-.1)+h),.022,'Bois flotté',n=4)
p.draw('Tables et promeneurs',0,0,0)

# Life on the quays: stairs down to the water, bollards, wine waiting for the barges, a terrace at the foot of the bridge.
def au_quai(x, o, z=0.):
    """A frame on the quay, o metres inland, with u along the river."""
    return Cadre(p,*front(x,o),z,atan2(float(sud(x+.5)-sud(x-.5)),1.))


p = city_parts()
for x,s in ((-22.,1),(-14.4,-1),(-6.6,1),(5.4,1),(13.,-1),(19.,1)):
    q = au_quai(x,QUAI-.18,BAS)
    for i in range(8):
        q.block(s*.17*i,0,.034*(i+1)-.05,.17,.4,.068*(i+1)+.1,'Pavé clair')
    q.block(s*1.55,0,.23,.46,.4,.62,'Pavé clair')
    q.tube((-s*.1,-.18,.3),(s*1.4,-.18,.86),.014,'Fonte',n=4)
for i in range(24):
    q = au_quai(-27.4+2.4*i,.16,BAS)
    if abs(q.at[0]-.6) > 1.6:
        lathe(q,0,0,[(0.,.05),(.12,.045),(.13,.075),(.18,.07)],'Fonte',8)
for x,n in ((3.5,5),(9.7,6),(-4.6,4),(-11.4,4)):
    for i in range(n):
        q = au_quai(x+.3*(i%3)-.1*(i//3),.62+.3*(i//3),BAS+.02)
        tonneau(q,0,0,0,.12,.32)
for x,m in ((4.7,'b98a5a'),(10.9,'c9a273'),(-12.4,'b98a5a')):
    for i in range(3):
        au_quai(x+.27*(i%2),.95,BAS+.02).block(0,0,.12+.24*(i//2),.24,.24,.23,m)
for i in range(9):
    q = au_quai(6.5+.62*i-(3.1 if i > 4 else 0.),.62+(.55 if i > 4 else 0.),BAS+.02)
    table(q,0,0,0,3,.5*i,.8)
    if i%2 == 0:
        q.vertical(0,0,0,.84,.015,'Bois',n=5)
        lathe(q,0,0,[(.66,.44),(.7,.44),(.86,.02)],('Toile','3f7f95')[i//2%2],8,pi/8)
p.draw('Quai • vie du port',0,0,0)

# --- Trees --------------------------------------------------------------------------------
group('20  •  Arbres')
crowns = Batch([foliage('Feuillage '+h,h) for h in
                ('38552f','4a6d3a','678a42','86a552','a9bd5e','54764c','8aa35f','adbd74','cdd08a','456a42','6f9a4a','d8503f','f2f0e4','e8c84a','8f76b8','b9b48a')])
twigs, wood = city_parts(), Random(1099)
tilleul, platane, saule, peuplier, sombre = (0,1,2,3), (5,2,6,7), (5,6,7,8), (9,1,10,4), (0,0,1,5)


def rameau(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            k = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (k-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(k,.6)+up*.05*r*leaf
            crowns.face([q,m-w,k,m+w],wood.choice(shade[1:] if u > -.1 else shade[:2]))


def arbre(x, d, z, h, large=1., shade=tilleul, sprigs=17, n=8, leaf=1.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = large*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        rameau(xyz(*c),k*large,k,shade,n,leaf)
    span.finish()


def peuplier_(x, d, z, h, shade=peuplier, sprigs=120, n=7, large=1.):
    """A tall poplar: branches climb steeply along the whole stem."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x+.012*h,d,z+.9*h),.015*h,'Bark',.004*h,7)
    k0 = .042*h*(120/sprigs)**.4
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.25,.25)
        w = large*h*.088*sin(pi*(.12+.84*t**.85))**.75*(1. if j%3 else .3)*wood.uniform(.8,1.12)
        c = x+w*cos(a), d+w*sin(a), z+h*(.13+.82*t)
        if j%4 == 1:
            twigs.tube((x,d,c[2]-.08*h),c,.005*h,'Bark',.002*h,4)
        k = k0*wood.uniform(.85,1.15)*(1.1-.4*t)
        rameau(xyz(*c),k,1.5*k,shade,n,1.05)
    span.finish()


def saule_(x, d, z, h, large=1., n=22, shade=saule):
    """A willow: round heads in two tiers, from which thin twigs hang almost to the ground."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.12),(x+.02*h,d,z+.4*h),.045*h,'Bark',.03*h,6)
    turn = wood.uniform(0.,tau)
    tetes = [(0.,.03,1.)]+[(turn+tau*i/4+wood.uniform(-.3,.3),wood.uniform(.15,.22),wood.uniform(.8,.94)) for i in range(4)]
    tetes += [(turn+.6+tau*i/6+wood.uniform(-.25,.25),wood.uniform(.28,.38),wood.uniform(.56,.74)) for i in range(6)]
    for w,o,k in tetes:
        cx, cd, R = x+o*h*large*cos(w), d+o*h*large*sin(w), h*wood.uniform(.14,.19)*large
        twigs.tube((x+.02*h,d,z+.3*h),(cx,cd,z+(k-.12)*h),.02*h,'Bark',.006*h,4)
        rameau(xyz(cx,cd,z+(k-.1)*h),R,.13*h,shade,9)
        for j in range(n):
            a, t = 2.4*j+wood.uniform(-.2,.2), (j+.5)/n
            r = R*sqrt(t)*wood.uniform(.9,1.15)
            out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
            top = z+h*(k-.12*t*t)*wood.uniform(.95,1.02)
            long = max(.12*h,min(top-z-.04*h,h*wood.uniform(.26,.5) if t > .4 else h*wood.uniform(.14,.3)))
            q, b = xyz(cx,cd,top)+out*r, h*wood.uniform(.011,.02)
            row = [(q+out*s*h-up*e*long,m*b) for e,s,m in ((0.,-.05,.5),(.25,.02,1.),(.65,.04,.85),(1.,.03,.12))]
            pale = wood.random()
            for i,((g,m),(s,l)) in enumerate(zip(row,row[1:])):
                crowns.face([g-side*m,g+side*m,s+side*l,s-side*l],shade[max(0,min(3,(3,2,1)[i]-(pale < .35)+(pale > .86)))])
    span.finish()


def buisson(x, d, z, r, shade=tilleul):
    span = TreeSpan(x,d,z,crowns,twigs)
    for i in range(3):
        a = 2.1*i+x
        rameau(xyz(x+.45*r*cos(a),d+.45*r*sin(a),z+.45*r),.75*r,.7*r,shade,9,.62)
    span.finish()


def herbes(x, d, h, n, shade=(6,3,4,15), fleurs=()):
    """A tuft of tall grass, with a few flowers if asked."""
    z = EAU+float(lit(x,d))-.02
    span = TreeSpan(x,d,z,crowns,twigs)
    for i in range(n):
        a, r = wood.uniform(0.,tau), wood.uniform(0.,.35*h)
        base = xyz(x+r*cos(a),d+.6*r*sin(a),z)
        side = xyz(cos(a+1.2),sin(a+1.2),0)*.022
        tip = base+up*h*wood.uniform(.6,1.1)+xyz(cos(a),sin(a),0)*h*wood.uniform(.1,.42)
        crowns.face([base-side,base+side,tip],wood.choice(shade))
        if fleurs and i%2 == 0:
            s, t = xyz(.045,0,0), xyz(0,.028,.036)
            crowns.face([tip-s,tip-t,tip+s,tip+t],wood.choice(fleurs))
    span.finish()


def planter(x, d, h, z=None, **look):
    """A tree where there is room for its crown."""
    if plots.fits(x,d,.4*h,.4*h):
        arbre(x,d,sol(x,d) if z is None else z,h,**look)
        plots.reserve(x,d,.5*h,.5*h)


rive_ = lambda x,d: EAU+float(lit(x,d))
for x,d,h in ((-8.7,-45.,6.2),(-9.9,-45.9,7.),(-16.6,-46.4,6.6),(-18.,-45.8,7.2),(9.3,-43.6,6.),(10.5,-44.9,7.),(11.9,-45.4,6.3),(17.6,-47.4,7.1),(19.,-48.4,6.4)):
    peuplier_(x,d,rive_(x,d),h,large=wood.uniform(.92,1.12))
for x,d,h in ((-20.6,-7.2,1.9),(-18.9,-6.2,2.3),(-17.5,-7.6,2.6),(-15.9,-7.6,2.1),(-14.6,-9.,2.4),(-13.,-9.8,1.8),(-12.,-10.7,1.4),
              (13.4,-10.,1.5),(14.6,-11.2,2.1),(16.3,-11.1,2.5),(17.8,-12.6,2.2),(19.4,-13.2,2.7),(21.2,-14.6,2.2),(22.4,-16.,1.8)):
    saule_(x,d,rive_(x,d),h,1.15,38)
for x,d,h in ((-16.8,-6.4,3.3),(-19.8,-5.6,3.),(15.6,-10.2,3.2),(17.,-11.4,3.6),(18.6,-12.,3.3),(20.4,-13.4,3.4)):
    peuplier_(x,d,rive_(x,d),h,sprigs=40,n=6)
for x,d,h in ((-20.4,-41.,3.),(-24.,-42.2,3.4),(20.8,-45.8,2.9),(24.6,-47.4,3.3),(-12.4,-43.7,1.9)):
    saule_(x,d,rive_(x,d),h,1.1,60)
for line,h,_ in bancs[7:]:                                # scrub along the edges of the islets
    for x,d,w in line[2:-2:2]:
        for s in (-1,1):
            a, b = x+wood.uniform(-.3,.3), d+s*w*wood.uniform(.55,.8)
            buisson(a,b,rive_(a,b)-.05,wood.uniform(.22,.42),(saule,tilleul)[wood.randrange(2)])
for i in range(33):                                       # planes along the promenade, none before the castle, the bridge and the square
    x = -26.6+1.7*i
    if not (-3.9 < x < 2.9 or 5.9 < x < 12.7):
        planter(*front(x,2.75),wood.uniform(1.55,1.9),shade=(platane,tilleul)[i%3 == 1],large=1.12,sprigs=20,leaf=.82)
for x,d,h,look in ((-4.7,8.3,1.3,tilleul),(-3.9,7.1,1.2,platane),(.55,8.3,1.35,tilleul),(.75,6.5,1.25,platane),(6.4,5.1,1.2,tilleul),(8.4,7.5,1.1,tilleul),(10.1,7.4,1.15,platane),(3.5,8.,1.3,tilleul)):
    planter(x,d,h,shade=look,sprigs=18,leaf=.82)
def cedre(x, d, z, h):
    """The great cedar beside the cathedral: flat dark tiers."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.8*h),.05*h,'Bark',.02*h,7)
    for t,w,n in ((.34,.44,9),(.5,.42,9),(.66,.34,8),(.8,.24,6),(.92,.12,4)):
        for i in range(n):
            a = tau*i/n+3.*t
            for k in (.45,.9):
                rameau(xyz(x+k*w*h*cos(a),d+k*w*h*sin(a),z+t*h+.03*h*k),.17*h,.05*h,sombre,7)
    span.finish()
cedre(-.35,10.9,0.,2.7)
for i in range(150):                                      # tufts at the water's edge and in the meadow
    x = wood.uniform(-24.,24.)
    d = float(nord(x))-wood.uniform(.7,1.7)
    if not (-7.6 < x < -3.4) and pres_de(sentiers,np.array([x]),np.array([d]))[0] > 1.3:
        herbes(x,d,wood.uniform(.3,.55),7,(5,6,7,15))
for i in range(420):
    x, d = wood.uniform(-26.,26.), wood.uniform(-68.,-49.5)
    if pres_de(sentiers,np.array([x]),np.array([d]))[0] > 1.35 and not (-4.4 < x < 7.6 and d > -51.):
        herbes(x,d,wood.uniform(.22,.44),7,fleurs=((11,12,13),(12,13),(14,12),())[wood.randrange(4)])
for i in range(46):                                       # hedges below the path, willow scrub on the sand
    x = -27.+1.2*i
    d = -58.6-.045*abs(x-2.)**1.25+wood.uniform(-.7,.7)
    buisson(x,d,rive_(x,d)-.04,wood.uniform(.4,.75),(tilleul,platane,peuplier)[i%3])
for i in range(90):
    line = bancs[wood.choice((0,0,2,3,5))][0]
    x, d, w = line[wood.randrange(4,len(line)-4)]
    x, d = x+wood.uniform(-.4,.4), d+wood.uniform(-.55,.55)*w
    if lit(x,d) > .1:
        (herbes(x,d,wood.uniform(.2,.4),6,(5,6,7,15)) if i%4 else buisson(x,d,rive_(x,d)-.05,wood.uniform(.14,.28),saule))
for x,d,h in ((-21.5,-62.,4.4),(-25.5,-59.5,5.),(22.6,-61.5,4.6),(26.5,-60.,5.)):   # crowns in the lower corners
    arbre(x,d,rive_(x,d),h,1.1,(tilleul,platane)[int(10*h)%2],34,9,.8)
twigs.draw('Crown clusters • Rameaux',0,0,0)
crowns.flush('Crown clusters')['breeze'] = .34

# --- People and lights ----------------------------------------------------------------------
group('21  •  Passants et lumières')
r = Random(9)


def gens(points, nombre=(1,2,2,3), dessus=.02):
    """Small groups of people at these points on the ground."""
    return [(x,d,sol(x,d)+dessus,r.choice(nombre)) for x,d in points]


def sur_le_pont(us, cote):
    return [(*pont.point(u+r.uniform(-.3,.3),cote*r.uniform(.8,1.))[:2],tablier(u)+.055,r.choice((1,2,2,3))) for u in us]


strollers('Pont • passants',1,sur_le_pont((1.4,5.,8.6,12.4,15.8,19.4,23.,26.2,29.8,33.4,36.4,39.8,43.4,46.6),-1)+sur_le_pont((3.,7.8,13.6,20.6,27.4,31.6,35.,41.6,45.),1),habits,.4)
strollers('Quai • passants',2,gens([front(x+r.uniform(-.5,.5),2.3+r.uniform(-.4,.6)) for x in range(-24,26,2)]),habits,.36)
strollers('Bas quai • passants',3,gens([front(x+r.uniform(-.5,.5),.8+r.uniform(-.3,.3)) for x in (-15.,-11.,-7.4,-4.,2.6,4.6,6.6,9.4,12.,15.6,19.)],(1,2,2)),habits,.36)
strollers('Places • passants',4,gens([(-3.1,8.9),(-2.4,9.6),(-1.9,8.9),(-4.3,9.9),(.3,5.4),(1.5,6.9),(2.4,7.6),(1.7,8.9),(2.6,9.9),(2.2,11.6),(2.7,13.4),(3.,5.2),(7.6,5.2),(9.2,5.6),(10.9,5.4),(8.6,6.9)],(1,2,2,3)),habits,.36)
strollers('Chemin • promeneurs',5,gens([(x+r.uniform(-.3,.3),d+r.uniform(-.2,.2)) for x,d in [chemin[i] for i in (9,16,23,34,41,48,56)]]
                        +[(5.2,-50.6),(4.8,-51.6),(-8.7,-48.2),(12.9,-48.4),(7.2,-41.4),(9.4,-41.3),(-13.,-44.2),(-1.2,-50.8),(3.1,-51.2)],(1,2,2,3)),habits,.42)

p = city_parts()                                          # the tables of the old quarter
for i,(a,b) in enumerate(((7.2,5.6),(7.9,5.9),(8.6,5.5),(9.4,6.1),(10.2,5.6),(11.,5.9),(8.2,6.6),(9.,6.9),(9.8,7.),(10.5,6.6),(7.7,7.),(11.5,5.3))):
    if i%2 == 0:
        p.vertical(a,b,0.,.86,.016,'Bois',n=5)
        lathe(p,a,b,[(.68,.5),(.72,.5),(.9,.02)],('Toile','c9483a','Toile','d3963a')[i//2%4],8,pi/8)
    table(p,a,b,.01,4 if i%3 else 3,.4*i,.7,'Toile')
for u,v in ((1.,4.95),(3.1,4.85)):                          # the two statues at the landing of the bridge
    p.block(u,v,.22,.34,.34,.44,'Tuffeau ancien')
    lathe(p,u,v,[(.44,.1),(.72,.075),(.84,.1),(.92,.04)],'Tuffeau',8)
    lathe(p,u,v,[(.91,.03),(.97,.05),(1.04,.02)],'Tuffeau',8)
q = Cadre(p,-2.9,9.15)                                      # a fountain and lawns between the castle and the cathedral
lathe(q,0,0,[(-.02,.52),(.14,.52),(.14,.44),(.1,.44)],'Tuffeau',20)
lathe(q,0,0,[(.05,.43),(.115,.43)],'cool',20)
lathe(q,0,0,[(.1,.09),(.34,.06),(.4,.2),(.43,.2)],'Tuffeau',10)
for a,b,w,l in ((-3.95,7.9,1.5,1.1),(-.1,8.9,1.1,1.5)):
    p.block(a,b,.03,w,l,.09,'Herbe')
    for u,v,g,h in ((0,-l/2,w+.1,.1),(0,l/2,w+.1,.1),(-w/2,0,.1,l-.1),(w/2,0,.1,l-.1)):
        p.block(a+u,b+v,.08,g,h,.2,'Buis')
p.draw('Places et terrasses',0,0,0)


def lanterne(p, x, d, z, w=1., h=.72, vrai=True):
    p.vertical(x,d,z,z+h,.02,'Fonte',.012,6)
    p.vertical(x,d,z,z+.08,.04,'Fonte',.022,6)
    lathe(p,x,d,[(z+h,.02),(z+h+.1,.055),(z+h+.115,.055)],'Verre de lanterne',6)
    lathe(p,x,d,[(z+h+.115,.066),(z+h+.17,.006)],'Fonte',6)
    if vrai:
        feu('Lanterne',xyz(x,d,z+h+.36),30.*w,.08,'ffc47c')


p = city_parts()
for i,x in enumerate((-25.,-21.5,-18.,-14.5,-11.,-7.5,-4.4,3.6,6.4,9.4,12.8,16.4,20.,23.6)):
    lanterne(p,*front(x,2.15),0.,1.1)
for x,d in ((-1.75,9.3),(1.35,8.2),(2.35,11.8),(2.75,15.),(8.9,8.),(10.9,6.9),(7.3,6.4)):
    lanterne(p,x,d,0.,.9)
for x,d in ((-15.8,-50.2),(-10.,-51.),(-4.4,-51.9),(4.4,-51.6),(10.,-51.6),(17.,-52.4)):
    lanterne(p,x,d,rive_(x,d),1.4,.95)
p.draw('Lanternes',0,0,0)
for i in (1,3,5,7,9,11):                                    # the lamps of the bridge
    for v in (-1,1) if i%4 == 1 else (-1,):
        x, d, _ = pont.point(2.2+4.2*i,1.06*v)
        feu('Pont • lampadaire',xyz(x+.1,d-.15,tablier(2.2+4.2*i)+1.5),46.,.1,'ffc47c')
for u in (9.,21.,33.,44.):                                  # floodlights on the arches
    x, d, _ = pont.point(u,-3.6)
    feu('Pont • projecteur',xyz(x,d,1.),30.,.9,'ffd2a0',xyz(*pont.point(u+1.2,-1.2)[:2],.2))
for a in (.6,2.7,4.8):
    feu('Guinguette • lampions',xyz(PISTE[0]+1.5*cos(a),PISTE[1]+1.5*sin(a),SOL+1.5),44.,.3,'ffbb66')
feu('Guinguette • comptoir',xyz(*Cadre(city_parts(),*BAR,0.,-.42).point(0.,-1.)[:2],SOL+.75),20.,.2,'ffbb66')
feu('Guinguette • scène',xyz(*Cadre(city_parts(),-2.15,-43.7,0.,.5).point(0.,-.3)[:2],SOL+1.15),16.,.2,'ffbb66')
feu('Guinguette • tables',xyz(-.9,-48.6,SOL+1.5),24.,.3,'ffbb66')
feu('Guinguette • tables',xyz(2.4,-48.8,SOL+1.5),24.,.3,'ffbb66')
for u,w,z,g,h,e in ((-11.,-15.,1.5,0.,20.,60.),(11.,-15.,1.5,2.,22.,60.),(0.,-22.,2.,0.,30.,70.),(-11.,-9.,44.,-11.,56.,16.),(11.,-9.,44.,11.,56.,16.),(-30.,22.,1.,-15.,16.,44.),(-34.,44.,1.,-18.,18.,40.)):
    feu('Cathédrale • projecteur',xyz(*eglise.point(u,w,z)),e,.3,'ffd9ac',xyz(*eglise.point(g,2. if w < 0 else w,h)))
for (x,d),e in ((GUISE,26.),(MARS,20.)):
    feu('Château • projecteur',xyz(x+.7,d-1.7,.3),e,.2,'ffd2a0',xyz(x,d,1.6))
feu('Tour Charlemagne • projecteur',xyz(6.4,11.6,1.6),40.,.3,'ffd2a0',xyz(5.7,13.2,4.4))
for x,d in ((7.,13.4),(10.4,13.6)):
    feu('Saint-Martin • projecteur',xyz(x,d,2.6),44.,.3,'ffd9ac',xyz(8.7,16.6,5.))
p = city_parts()                                           # two flags at the head of the bridge
for x,d in ((.35,4.6),(3.75,4.5)):
    p.vertical(x,d,-.02,2.3,.03,'Coque blanche',.016,6)
p.draw('Hampes',0,0,0)
for x,d in ((.35,4.6),(3.75,4.5)):
    tricolour('Drapeau',x,d,2.24,.9,('2b4a8b','f4f1ea','c8313a'),2.9,vertical=True)

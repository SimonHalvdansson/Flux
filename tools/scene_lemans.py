"""Le Mans. The red Roman wall and the cathedral of Saint-Julien, seen from high above the right bank of the Sarthe.

The camera looks east (85 degrees), so the evening sun stands on the left. One unit is about five metres for the houses and nine for
the cathedral. The Sarthe comes from behind the hill on the left and runs to the right. From left to right: the cathedral at 74
degrees, the wall with its eleven towers from 75 to 115 degrees, the old town above it on the ridge. The cathedral has its choir in
the east, away from us and to the right. Its axis is turned some 25 degrees further than it should be, which opens the south side with
the flying buttresses, and the nave is a third shorter. Moved in: the lock and its weir from downstream, the race track and the
stadium from the south, the abbey church of La Couture from beyond the right edge. The drivers really parade through the centre.
Drawn from memory: which figures stand on which tower, the garden, the stairs, the bridge and all houses are only plausible.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import TreeSpan, aim_camera, color, focus, foliage, key, moments

pitch, cible = 13.4, 5.9
pente = radians(pitch)
aim_camera(xyz(0.,-focus*cos(pente),cible+focus*sin(pente)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,cible))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, lathe, rings, strollers, tricolour

plots, sort = Plots(), Random(1026)


def feu(name, x, d, z, watt, size=.08, ton='ffc47c', vers=None):
    """A light that the river does not mirror as a white blot."""
    foyer = lamp(name,xyz(x,d,z),watt,size,ton,vers and xyz(*vers))
    foyer.visible_glossy = False


EAU, AVAL = -.8, -1.12                                   # the river above and below the weir
MUR, VILLE = 3.2, 1.3                                    # top of the Roman wall, and the streets of the newer town

# --- Materials ---------------------------------------------------------------------------
for name,tone,shade in (
        ('Enduit crème','f3e6ca','d9c49e'), ('Enduit blanc','f6f0e3','dacfbd'), ('Enduit sable','ead5ae','c9ad7e'), ('Enduit rose','e3bfa6','c4937d'),
        ('Enduit gris','d8d3c8','b3aca0'), ('Pavé','b5a695','8d8174'), ('Pavé clair','cdbda2','ab9a80'), ('Asphalte','7c787a','605c5f'),
        ('Herbe','86a04f','5d7a3a'), ('Pré','93aa58','6d8840'), ('Pré fauché','abb768','87974b'), ('Sable','dccba8','bba57e'), ('Terre','8d7052','66503a'),
        ('Buis','55763a','3a572a'), ('Béton','e4dfd4','c3bbad'), ('Torchis crème','f4e6c9','dac49b'), ('Torchis blanc','f7f1e4','ddd1bb'),
        ('Torchis ocre','e6b26a','c48a48'), ('Torchis rose','dfa98c','bf8064')):
    surface(name,tone,.8,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Tuffeau','f4ead6','dccbab'), ('Tuffeau patiné','e2d4b9','c2b08d'), ('Pierre du quai','c2b49c','9a8c74'), ('Grès','a8998a','7f7268'), ('Roussard','a9674a','7c4433')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.6,2.8,3.1),.013)),True)
# The small stones of the Roman wall lie in courses of ten centimetres, like the cells of its patterns.
for name,tone,shade in (('Mortier rouge','a15948','7b3f33'), ('Brique romaine','b7654b','8f4936')):
    nt = city_bond(surface(name,tone,.85,texture=(shade,(3.1,3.3,3.7),.016)),True).node_tree
    joints = next(n for n in nt.nodes if n.type == 'TEX_BRICK')
    joints.inputs['Brick Width'].default_value, joints.inputs['Row Height'].default_value = .2,.1
    joints.inputs['Mortar Size'].default_value = .009
for name,tone,shade in (('Moellon blanc','e4d3b8','c1a988'), ('Moellon noir','5b4039','40302b')):
    surface(name,tone,.8,texture=(shade,(5.1,5.3,5.7),.012))
for name,tone,shade in (('Ardoise','55637a','39445a'), ('Ardoise bleue','607292','42526e'), ('Ardoise sombre','475166','313b4d'), ('Ardoise claire','6f7c92','515d72')):
    city_bond(surface(name,tone,.56,texture=(shade,(1.4,1.6,2.3),.013)),course=.07)
for name,tone,shade in (('Tuile plate','9c5a41','70392a'), ('Tuile brune','8a5846','5d382c'), ('Tuile rousse','b36b48','864730')):
    city_bond(surface(name,tone,.75,texture=(shade,(1.6,1.8,2.6),.014)),course=.06)
for name,tone,shade in (('Brique','b3614a','86402f'), ('Bois rouge','8b2f28','641f1a'), ('Bois brun','64452f','42291b'), ('Bois bleu','3f6d92','2a4c6b'), ('Bois ocre','b07a35','845620'),
                        ('Bois vert','4d7560','34543f'), ('Bois','8a5f41','593a26'), ('Planches','b08a63','855f3f')):
    surface(name,tone,.68,texture=(shade,(3.1,3.3,2.2),.008))
for name,tone,rough,metal in (('Plomb','8d9aa8',.42,.35), ('Fonte','3f4a4c',.45,.3), ('Acier','c3cacf',.4,.35), ('Or','e6b553',.3,.65), ('Laiton','f0c04e',.25,.7), ('Toile','fbf4e2',.75,0.),
                              ('Coque blanche','f8f5ec',.4,0.), ('Pneu','2a2a2c',.6,0.)):
    surface(name,tone,rough,metal)
surface('Baie','2c2527',.8)
surface('Bassin','6fa7a6',.12)
surface('Verre de lanterne','ffd795',.3,glow=2.4)
shader = surface('Vitrail','46556d',.22,.2,glow=.3).node_tree.nodes['Principled BSDF']
shader.inputs['Emission Color'].default_value = color('ffb464')
for frame,phase in moments:                              # church windows, dark by day
    key(shader.inputs['Emission Strength'],'default_value',dict(night=1.1,dusk=.7,evening=.24,dawn=.2).get(phase,.02),frame)
ardoises = 'Ardoise','Ardoise bleue','Ardoise sombre','Ardoise','Ardoise claire'
toits = *ardoises,'Tuile plate','Tuile brune','Tuile plate','Tuile rousse'
enduits = 'Tuffeau','Enduit crème','Tuffeau patiné','Enduit blanc','Enduit sable','Enduit gris','Enduit rose','Tuffeau'
colombes = (('Bois rouge','Torchis crème'), ('Bois bleu','Torchis blanc'), ('Bois ocre','Torchis blanc'), ('Bois brun','Torchis ocre'),
            ('Bois rouge','Torchis blanc'), ('Bois brun','Torchis crème'), ('Bois bleu','Torchis crème'), ('Bois rouge','Torchis rose'))


# --- Geometry ----------------------------------------------------------------------------
class Cadre(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up. lean tips it over, as old houses do."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1., lean=(0.,0.)):
        super().__init__()
        self.into, self.at, self.lean, self.turn = into, (x,d,z), lean, turn
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        u, v = u+self.lean[0]*w, v+self.lean[1]*w
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Cadre) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        a, b = self.lean
        self.into.add([(x+self.c*(u+a*w)-self.s*(v+b*w),d+self.s*(u+a*w)+self.c*(v+b*w),z+self.k*w) for u,v,w in vs],fs,m)


class Ligne:
    """A smooth line through points (x, d). Offsets to its left are positive, here always away from the viewer."""
    def __init__(self, points, n=9):
        q, out = [points[0],*points,points[-1]], []
        for a,b,c,e in zip(q,q[1:],q[2:],q[3:]):
            for t in (i/n for i in range(n)):
                out.append([.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in (0,1)])
        self.p = np.array([*out,points[-1]],float)
        v = np.diff(self.p,axis=0)
        self.l = np.hypot(*v.T)
        self.e, self.s = v/self.l[:,None], np.concatenate(([0.],np.cumsum(self.l)))
        self.long = float(self.s[-1])

    def at(self, s, o=0.):
        """x, d and the bearing at s metres along the line and o metres to its left."""
        x, d = (float(np.interp(s,self.s,self.p[:,k])) for k in (0,1))
        a, b = (float(np.interp(s,.5*(self.s[1:]+self.s[:-1]),self.e[:,k])) for k in (0,1))
        n = hypot(a,b)
        return x-o*b/n, d+o*a/n, atan2(b,a)

    def near(self, x, d):
        """Offset to the left and the distance along the line of its nearest point. Takes arrays."""
        q = np.stack(np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float)),-1)
        flat, o, s = q.reshape(-1,2), [], []
        for part in np.array_split(flat,max(1,len(flat)//4000)):
            r = part[:,None]-self.p[None,:-1]
            t = np.clip((r*self.e).sum(-1),0.,self.l)
            g = r-t[...,None]*self.e
            far = np.hypot(g[...,0],g[...,1])
            i, n = np.argmin(far,1), np.arange(len(part))
            o.append(far[n,i]*np.where(self.e[i,0]*r[n,i,1]-self.e[i,1]*r[n,i,0] < 0,-1.,1.))
            s.append(self.s[i]+t[n,i])
        o, s = (np.concatenate(v).reshape(q.shape[:-1]) for v in (o,s))
        return (float(o),float(s)) if o.ndim == 0 else (o,s)

    def ou(self, x):
        """How far along the line it passes x, measured in the part before us."""
        i = np.nonzero(self.p[:,1] < 14.)[0]
        return float(np.interp(x,self.p[i,0],self.s[i]))


def doux(t):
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


def ogive(f, u, y, z, w, h, m, n=5):
    """A pointed pane, h to its tip."""
    r, side = h-.87*w, []
    for i in range(n+1):
        a = pi/3*i/n
        side.append((u+w/2-w*(1-cos(a)),z+r+w*sin(a)))
    f.face([(u-w/2,y,z),(u+w/2,y,z),*[(a,y,b) for a,b in side],*[(2*u-a,y,b) for a,b in side[-2::-1]]],m)


# --- The lie of the land -------------------------------------------------------------------
PEINT = 72.                                              # from here on the distance is painted, and all modelled ground ends
ville = bd.City('Le Mans',1026,near=17.,far=96.,top=.418,level=VILLE,turn=.34,shrink=.4,cell=(8.6,7.2),storey=.5,pitch=.4,street=.55,
                haze=(.03,.44),paint=PEINT,start=8.)
# The foot of the Roman wall. It comes round the hill from behind on the left.
REMPART = Ligne([(-41.,86.),(-32.,78.),(-24.6,68.),(-18.4,56.),(-14.8,43.),(-13.6,33.),(-15.,24.),(-16.2,15.),(-16.4,10.5),(-15.2,7.2),(-11.2,4.9),(-7.,3.3),(-3.,2.2),(1.,1.3),(5.,.3),(9.,-1.),(13.,-2.6),(17.,-4.5),(21.,-6.8),(26.,-10.1),(34.,-16.2),(44.,-24.4),(60.,-38.)])
fond_ = lambda d, ligne=REMPART: float(np.interp(-d,-ligne.p[:,1],ligne.s))   # how far along a line it passes d
COIN = REMPART.ou(-15.2)                                 # the corner tower. Ten more follow
TOURS = [COIN+3.6*i+e for i,e in enumerate((0.,.12,-.16,.08,.16,-.12,.14,-.14,.1,-.06,0.))]
BOUT = TOURS[-1]
LARGE = 8.6                                              # from the wall to the river
QUAI = Ligne([(-46.,80.),(-37.6,72.6),(-30.4,63.6),(-23.6,53.),(-19.4,41.),(-17.6,30.),(-18.2,22.),(-18.9,15.),(-18.8,9.),(-17.8,4.2),(-15.5,.2),(-12.4,-2.7)]
             +[REMPART.at(s,-LARGE)[:2] for s in np.linspace(REMPART.ou(-6.6),REMPART.long,16)])
PRES = Ligne([(-60.,72.),(-48.,64.),(-38.,54.),(-32.4,43.),(-30.2,32.),(-30.8,22.),(-32.,12.),(-32.6,2.),(-30.4,-8.),(-26.,-16.6),(-21.4,-22.4),(-16.,-26.6),(-10.,-30.4),(-5.5,-33.3),
              (-2.,-35.4),(1.78,-37.04),(5.84,-38.44),(9.91,-39.84),(13.6,-41.7),(18.,-44.7),(24.,-49.),(32.,-55.5),(44.,-66.),(58.,-79.)])
val = lambda d: ville.base(float(d))-VILLE               # the valley sinks towards the horizon with everything in it
_d = np.linspace(-120.,130.,900)
_v = np.array([val(d) for d in _d])
vallee = lambda d: np.interp(d,_d,_v)


def sol(x, d):
    """The town's side: the quay, the hill on its Roman wall, the streets behind."""
    o, s = REMPART.near(x,d)
    crete = .72-.5*doux((s-COIN-10.)/16.)
    haut = MUR+crete*doux((o-1.4)/3.2)
    pente_ = np.where(s > COIN-.1,1.,doux(o/3.4))*doux((s-COIN+9.)/7.)*(1.-doux((o-12.)/4.))
    bas = VILLE*doux((o-.4)/8.)
    z = vallee(d)+np.where(o > 0,bas+(haut-bas)*pente_,0.)
    return float(z) if np.ndim(z) == 0 else z


# The lock beside the near bank, and the island between it and the river.
ECLUSE, CAP = (6.2,-37.4), radians(-19.)
LONG, DEMI, PLATE = 4.3, .85, -.54                       # half the length and half the width of the chamber, and the height of its sides
ILE = Ligne([(6.56,-36.36),(2.49,-34.96),(.3,-34.2),(-.9,-32.7),(1.4,-31.1),(5.,-30.3),(9.,-31.1),(13.,-33.4),(16.4,-36.3),(18.6,-39.1),(15.,-39.2),(10.63,-37.76),(6.56,-36.36)],5)


def sas(u, v=0.):
    """u metres down the lock from its middle and v metres across, towards the island."""
    return ECLUSE[0]+u*cos(CAP)-v*sin(CAP), ECLUSE[1]+u*sin(CAP)+v*cos(CAP)


# The weir runs across the river to the island and, below ground, on to the lower gate of the lock. Left of it is downstream.
SEUIL = Ligne([REMPART.at(REMPART.ou(17.8),-LARGE)[:2],(12.3,-15.),(9.3,-19.4),(5.8,-24.4),(2.6,-29.2),(1.7,-31.4),(3.2,-33.4),(6.8,-35.1),(9.6,-36.6),sas(LONG-.45),(9.3,-40.6),(8.9,-43.)])


def berge(x, d):
    """The bank on our side, a meadow that slopes into the river."""
    o, _ = PRES.near(x,d)
    u = (x-ECLUSE[0])*cos(CAP)+(d-ECLUSE[1])*sin(CAP)
    haut = np.interp(-o,[-1.6,-.5,0.,.7,2.4,7.,18.],[-1.9,-1.,-.86,-.5,-.18,.02,.12])
    haut = haut+(np.interp(-o,[-1.6,-.2,0.,.8,1.2,1.7,3.2,5.4,8.,18.],[-1.9,-1.9,PLATE-.3,PLATE-.3,PLATE-.01,PLATE+.03,-.3,-.05,.02,.12])-haut)*doux((LONG+2.4-np.abs(u))/1.5)
    z = vallee(d)+haut+.05*bd._fractal(np.asarray(x)*.23,np.asarray(d)*.23,5,2)*doux((-o-3.)/3.)
    return float(z) if np.ndim(z) == 0 else z


def dans_ile(x, d):
    """Distance inside the shore of the island. Its outline runs clockwise, so the inside is on its right."""
    return -ILE.near(x,d)[0]


def ile(x, d):
    e = dans_ile(x,d)
    z = np.interp(e,[-1.4,-.4,0.,.5,1.2,2.4],[-2.2,-1.5,-1.16,-.76,PLATE-.05,PLATE+.06])
    return float(z) if np.ndim(z) == 0 else z


def terrain(name, xs, ds, z, seen, mat, smooth=True):
    """Ground over a grid of lines, where seen(x, d) is true. mat names one finish or gives a slot for each cell."""
    X, D = np.meshgrid(np.asarray(xs,float),np.asarray(ds,float),indexing='ij')
    Z = z(X,D)
    a, b = .5*(X[1:,1:]+X[:-1,:-1]), .5*(D[1:,1:]+D[:-1,:-1])
    i, j = np.nonzero(seen(a,b))
    n = X.shape[1]
    f = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, f = np.unique(f,return_inverse=True)
    vs = [tuple(xyz(*p)) for p in np.stack((X,D,Z),-1).reshape(-1,3)[used].tolist()]
    slots, pick = ([mat],None) if isinstance(mat,str) else (mat[0],np.broadcast_to(mat[1](a,b),a.shape)[i,j].astype(int).tolist())
    return mesh(name,vs,f.reshape(-1,4).tolist(),slots,smooth,pick)


vue = lambda x, d, mas=3.: np.abs(x) < np.interp(d,_d,_portee)+mas
_portee = np.array([bd.Lens().reach(float(d)) for d in _d])

# --- The river ----------------------------------------------------------------------------
# What is under way: x, d, bearing, length, beam and how much water it stirs up.
routes = [(-4.6,-17.6,2.86,4.6,1.05,1.), (-.6,-23.6,.5,1.3,.42,.25), (2.7,-15.4,-.5,1.3,.42,.25), (-8.4,-23.,2.6,1.3,.42,.25), (8.6,-13.6,-.35,1.3,.42,.2)]
group('09  •  La Sarthe')


FIN = SEUIL.near(1.75,-31.2)[1]                           # where the weir meets the island


def niveau(x, d):
    """The height of the river. It drops at the weir."""
    return EAU-(EAU-AVAL)*doux((SEUIL.near(x,d)[0]+.12)/.5)+vallee(d)


def ecume(x, d):
    """Where the water is white: in the race below the weir, and round the boats under way."""
    o, s = SEUIL.near(x,d)
    f = np.where(o < 0.,np.exp(-(o/.08)**2),np.maximum(.95*np.exp(-np.maximum(0.,o-.55)/1.1),.5*np.exp(-np.maximum(0.,o-.6)/2.8)))*(s < FIN)
    for X,D,a,l,b,force in routes:
        e, t = .5*l-(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))   # behind the bow, and off the axis
        etrave = np.exp(-((t-.5*b-.17*np.maximum(e,0.))/(.08+.03*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(.9+.5*l))*(e > -.1)
        suite = np.exp(-(t/(.42*b+.07*np.maximum(0.,e-l)))**2)*np.exp(-np.maximum(0.,e-l)/(.9+.7*l))*(e > .97*l)
        f = np.maximum(f,force*np.maximum(.85*etrave,suite))
    return f


w = bd._Graph(material('Fjord'))
rampe = w.bs.inputs['Base Color'].links[0].from_node.color_ramp
rampe.elements[0].color, rampe.elements[1].color = color('1d5140'),color('6aa07a')
w.bs.inputs['Roughness'].default_value = .1
w.nt.nodes['Bump'].inputs['Distance'].default_value = .03
champ = lambda k: w.node('Attribute',attribute_name=k).outputs['Fac']
w.set(w.bs.inputs['Base Color'],w.blend(w.math('MULTIPLY',champ('Rive'),.5),w.bs.inputs['Base Color'].links[0].from_socket,color('9aa36a')))
blanc = w.math('MULTIPLY_ADD',champ('Ecume'),1.4,w.math('SUBTRACT',w.node('MapRange',w.noise(3.1,2.6),.3,.62).outputs[0],.95))
blanc = w.math('MINIMUM',w.math('DIVIDE',blanc,.36,clamp=True),w.math('MULTIPLY',champ('Ecume'),6.,clamp=True))
w.nt.links.new(w.node('MixShader',blanc,w.bs.outputs[0],w.node('BsdfDiffuse',color('eef4ee')).outputs[0]).outputs[0],w.nt.nodes['Material Output'].inputs['Surface'])
mouille = lambda x,d: (QUAI.near(x,d)[0] < .3)&(PRES.near(x,d)[0] > -1.)&vue(x,d,5.)&(dans_ile(x,d) < .8)
sarthe = terrain('La Sarthe',np.arange(-46.,50.,.42),np.concatenate((np.arange(-76.,24.,.42),np.linspace(24.,PEINT+2.,46))),
                 lambda x,d: niveau(x,d)+.007*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.005*np.sin(2.9*x+2.3*d),mouille,'Fjord')
co = np.empty(3*len(sarthe.data.vertices),np.float32)
sarthe.data.vertices.foreach_get('co',co)
co = co.reshape(-1,3)
x, d = C*co[:,0]-S*co[:,1], S*co[:,0]+C*co[:,1]
rive = np.exp(-np.maximum(0.,np.minimum(PRES.near(x,d)[0]-.1,-dans_ile(x,d)-.1))/.6)
for nom,valeur in (('Ecume',ecume(x,d)),('Rive',rive)):
    sarthe.data.attributes.new(nom,'FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(valeur,np.float32))

# --- Quays and ground -----------------------------------------------------------------------
group('10  •  Les quais')


def ruban(name, ligne, ss, os, mat, z=lambda x,d: vallee(d)):
    """Ground along a line. ss are its stations and os the offsets, mat(s, o) names the finish of a cell or None for a hole."""
    pts = [ligne.at(s,o)[:2] for s in ss for o in os]
    n, fs, ids, slots = len(os), [], [], {}
    for i in range(len(ss)-1):
        for j in range(n-1):
            if (k := mat(.5*(ss[i]+ss[i+1]),.5*(os[j]+os[j+1]))):
                fs.append((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1))
                ids.append(slots.setdefault(k,len(slots)))
    X, D = np.array(pts).T
    return mesh(name,[tuple(xyz(x,d,float(h))) for (x,d),h in zip(pts,z(X,D))],fs,list(slots),indices=ids)


def profil(p, ligne, s0, s1, rows, m, pas=1.2, z=val):
    """Extrude a cross section of (offset, height) along a line. It faces to the left of its own direction."""
    n = max(1,round((s1-s0)/pas))
    bord = [[(*ligne.at(s0+(s1-s0)*i/n,o)[:2],h) for o,h in rows] for i in range(n+1)]
    for a,b in zip(bord,bord[1:]):
        for j in range(len(rows)-1):
            p.face([(x,d,h+z(d)) for x,d,h in (a[j],b[j],b[j+1],a[j+1])],m)


CHAUSSEE = -4.95,-7.2                                     # the street between the garden and the promenade, metres from the wall
S0 = REMPART.ou(-6.6)                                    # from here on the quay runs along with the wall
ESCALIER = .5*(TOURS[4]+TOURS[5])                        # the stairs that lead through the wall


def pavage(s, o):
    if CHAUSSEE[1] < o < CHAUSSEE[0]:
        return 'Asphalte'
    if o > -.9 or o < -4.3 or s > BOUT+1.:
        return 'Pavé clair'
    return 'Sable' if -2.5 < o < -1.7 or abs(s-ESCALIER) < .6 else 'Herbe'


ss = sorted([s for i in range(int((REMPART.long-S0)/1.1)+1) if abs((s := S0+i*1.1)-ESCALIER) > .9]+[ESCALIER-.6,ESCALIER+.6])
ruban('Road bed',REMPART,ss,[.2,-.45,-.9,-1.7,-2.5,-3.4,-4.3,CHAUSSEE[0],-5.7,-6.45,CHAUSSEE[1],-7.8,-LARGE+.24],pavage)
# On the left the quay narrows and follows the river round the hill.
S1 = QUAI.near(*REMPART.at(S0,-LARGE)[:2])[1]             # the same place along the river


def largeur(s):
    """The two edges of the quay at s, and where the street begins and ends between them (0 to 1)."""
    a = QUAI.at(s,.24)[:2]
    b = REMPART.at(min(REMPART.near(*a)[1],S0) if s < S1 else S0,.2)[:2]
    w = hypot(b[0]-a[0],b[1]-a[1])
    return a, b, .1355, .1355+min(2.25/w,.62), w


fs, vs, ids, tons = [], [], [], ('Pavé clair','Asphalte','Herbe','Sable')
DEBUT = fond_(PEINT-2.,QUAI)
for i in range(61):
    a, b, lo, hi, w = largeur(DEBUT+(S1-DEBUT)*i/60)
    for f in (0.,lo,hi,*(hi+(1.-hi)*k for k in (.126,.477,.631,.786,1.))):
        q = entre(a,b,f)
        vs.append(xyz(*q,val(q[1])))
    if i:
        for j,k in enumerate((0,1,0,2,3,2,0) if w > 6. else (0,1,0,2,2,2,0)):
            fs.append((i*8-8+j,i*8+j,i*8+j+1,i*8-7+j))
            ids.append(k)
mesh('Road bed',vs,fs,list(tons),indices=ids)
p = city_parts()
profil(p,QUAI,DEBUT,QUAI.long,[(0.,EAU-1.6),(0.,-.1)],'Pierre du quai')
profil(p,QUAI,DEBUT,QUAI.long,[(-.05,-.1),(-.05,.05),(.3,.05),(.3,-.02)],'Tuffeau patiné')
p.draw('Quai Louis-Blanc',0,0,0)



def limite(s):
    """How far behind the foot of the wall the newer town begins."""
    return np.where(s > COIN-8.6,15.8,4.6)


def colline(x, d):
    """The hill, which slips under the pavement along the wall and under the streets of the newer town."""
    o, s = REMPART.near(x,d)
    return sol(x,d)-.02*(o < 1.4)-.2*doux((o-limite(s)-.3)/1.2)


def pente_douce(x, d):
    o, s = REMPART.near(x,d)
    vert = (s < COIN-.4)&(o < 5.4)|(o > 11.6)&(o < 15.)&(s < TOURS[4])
    return np.where(vert,1,np.where(o > limite(s)-2.5,2,0))


def sur_la_colline(x, d):
    o, s = REMPART.near(x,d)
    return (o > .9)&(o < limite(s)+2.4)&vue(x,d,6.)


terrain('Castle hill',np.arange(-34.,62.,.62),np.concatenate((np.arange(-34.,36.,.62),np.linspace(36.,PEINT,24))),colline,sur_la_colline,(['Pavé clair','Pré','Pavé'],pente_douce))
ruban('Castle hill',REMPART,[COIN-1.2+i*.7 for i in range(int((REMPART.long-COIN)/.7))],[.1,.62,1.5],lambda s,o: 'Pavé clair' if o < .62 else 'Herbe',sol)
ruban('Castle hill',REMPART,np.linspace(fond_(PEINT),COIN-1.2,48),[.18,.62,1.5],lambda s,o: 'Pré',sol)


# --- The Roman wall ------------------------------------------------------------------------
group('11  •  Enceinte romaine')
C8 = lambda c,k=8: c%k-(k-1)/2                            # columns from the middle of a figure
MOTIFS = (
    lambda c,r: 'B' if (e := abs(C8(c))+abs(r-3)) == 3.5 else 'N' if e < 1. else None,                         # diamonds
    lambda c,r: ('B',None,'N',None)[(r-abs(c%8-4))%4],                                                       # zigzags
    lambda c,r: 'B' if abs(C8(c)) == abs(r-3)+.5 or r in (0,6) else 'N' if abs(C8(c)) > 3. and r == 3 else None,   # hourglasses
    lambda c,r: 'B' if c%6 in ((0,1,2,3) if r in (0,6) else (1,2)) else None,                                # columns
    lambda c,r: 'B' if abs(C8(c)) == abs(r-3)+.5 else 'N' if abs(C8(c))+abs(r-3) > 5. or abs(C8(c)) > 3. and r == 3 else None,   # lattice
    lambda c,r: 'B' if r == 0 or abs(C8(c,7)) == (7-r)//2 else 'N' if r < 3 and abs(C8(c,7)) < 1 else None,    # triangles
    lambda c,r: 'B' if r == 4 or (r == 5 and abs(C8(c,9)) in (2,3)) or (r == 6 and abs(C8(c,9)) < 2) or (r < 4 and abs(C8(c,9)) in (1,3)) else None,   # little temples
    lambda c,r: ('B',None,None,'N',None,None)[(c+(r if c//4%2 else -r))%6],                                  # herringbone
    lambda c,r: 'B' if c%4 == 1 else 'N' if c%4 == 3 else None,                                              # single stones
)
PIERRE = {'B':'Moellon blanc', 'N':'Moellon noir', None:'Mortier rouge'}


def rangs(haut, motifs):
    """The courses of a stretch of wall up to its height: large blocks, then bands of figures and plain bands between courses of brick."""
    rows = [(-.2,.24,.05,'Grès'), (.24,.7,.045,'Grès'), (.7,.8,0.,'Brique romaine')]   # from, to, how far it stands out, finish or a cell of a figure
    z = .8
    for m in motifs:
        if z+.75 > haut:
            break
        rows += [(z+.1*r,z+.1*r+.1,0.,(m,r)) for r in range(7)]+[(z+.7,z+.8,0.,'Brique romaine')]
        z += .8
        if z+.45 < haut:
            rows += [(z,z+.1,0.,'Mortier rouge'),(z+.1,z+.2,0.,(8,0)),(z+.2,z+.3,0.,'Mortier rouge'),(z+.3,z+.4,0.,'Brique romaine')]
            z += .4
    if haut-z > .16:
        rows += [(z,haut-.1,0.,'Mortier rouge'),(haut-.1,haut,0.,'Brique romaine')]
    elif haut-z > .01:
        rows.append((z,haut,0.,'Brique romaine'))
    return rows


def parement(p, colonnes, rows, z=0., decale=0):
    """The face of a wall over columns of (x, d, nx, nd) from left to right, where n points outwards."""
    for i,((x,d,a,b),(u,v,e,f)) in enumerate(zip(colonnes,colonnes[1:])):
        for k,(z0,z1,o,m) in enumerate(rows):
            if not isinstance(m,str):
                m = PIERRE[MOTIFS[m[0]](i+decale,m[1])]
            p.face([(x+o*a,d+o*b,z+z0),(u+o*e,v+o*f,z+z0),(u+o*e,v+o*f,z+z1),(x+o*a,d+o*b,z+z1)],m)
            if o and (k+1 == len(rows) or rows[k+1][2] < o):
                q = rows[k+1][2] if k+1 < len(rows) else 0.
                p.face([(x+o*a,d+o*b,z+z1),(u+o*e,v+o*f,z+z1),(u+q*e,v+q*f,z+z1),(x+q*a,d+q*b,z+z1)],m)


# height, sides that show (0 for a round one), figures from the ground up, arched windows
tours = ((3.7,0,(0,2),0), (3.55,5,(3,0),2), (3.95,0,(1,4),0), (3.6,0,(5,0),3), (4.05,5,(2,1),2), (3.65,0,(4,3),0), (4.,0,(6,0),3), (3.6,5,(1,5),2),
         (3.85,0,(3,2),3), (3.55,0,(0,6),0), (3.9,0,(4,1),3))
RAYONS = .92,.9,1.,.88,.95,.9,.98,.9,.94,.9,.96


def pied_tour(i):
    x, d, a = REMPART.at(TOURS[i],-.16)
    return x, d, a-pi/2                                   # and the bearing it looks to


ob = []
for rond in (True,False):
    p = city_parts()
    for i,(h,pans,motifs,baies) in enumerate(tours):
        if bool(pans) == rond:
            continue
        x, d, face = pied_tour(i)
        rows, r = rangs(h-.12,motifs), RAYONS[i]
        if pans:
            k = [face+radians(-112.5+45.*j) for j in range(pans+1)]
            r *= .98/cos(radians(22.5))
            cs = []
            for j,(a,b) in enumerate(zip(k,k[1:])):
                m = .5*(a+b)
                for t in range(8 if j < pans-1 else 9):
                    cs.append((*entre((x+r*cos(a),d+r*sin(a)),(x+r*cos(b),d+r*sin(b)),t/8),cos(m),sin(m)))
        else:
            cs = [(x+r*cos(a),d+r*sin(a),cos(a),sin(a)) for a in (face+radians(-114.+228.*j/34) for j in range(35))]
        parement(p,cs,rows,0.,3*i)
        for lo,hi,a,b,m in ((h-.12,h-.12,0.,.07,'Tuffeau patiné'),(h-.12,h,.07,.07,'Tuffeau patiné'),(h,h,.07,-.16,'Tuffeau patiné'),(h,h-.14,-.16,-.16,'Mortier rouge')):
            for (u,v,e,f),(g,q,s,t) in zip(cs,cs[1:]):
                p.face([(u+a*e,v+a*f,lo),(g+a*s,q+a*t,lo),(g+b*s,q+b*t,hi),(u+b*e,v+b*f,hi)],m)
        p.face([(u-.16*e,v-.16*f,h-.14) for u,v,e,f in cs],'Pavé clair')
        for k in range(baies):                             # the arched windows that later centuries broke through
            a = (k-(baies-1)/2)*radians(45. if pans else 40.)
            if baies == 2 and pans:
                a *= 2.
            f = Cadre(p,x,d,0.,face+a+pi/2)
            y = -(RAYONS[i]*(.98 if pans else 1.)+.012)
            arch(f,0,y,2.1,.36,.58,.18,'Tuffeau patiné',8)
            arch(f,0,y-.012,2.13,.25,.49,.125,'Baie',8)
    ob.append(p.draw('Enceinte • tours'+(' rondes' if rond else ' à pans'),0,0,0))
ob[0].data.polygons.foreach_set('use_smooth',[len(f.vertices) == 4 for f in ob[0].data.polygons])
p = city_parts()
COURTINES = []
for i in range(10):
    s0, s1 = TOURS[i]+.74, TOURS[i+1]-.74
    n = max(6,round((s1-s0)/.1))
    cs = [(*(q := REMPART.at(s0+(s1-s0)*j/n))[:2],sin(q[2]),-cos(q[2])) for j in range(n+1)]
    parement(p,cs,rangs(MUR,((i*3+1)%8,(i*5+3)%8)),0.,i)
    for lo,hi,a,b in ((MUR,MUR,0.,.06),(MUR,MUR+.09,.06,.06),(MUR+.09,MUR+.09,.06,-.2),(MUR+.09,MUR-.06,-.2,-.2)):
        for (u,v,e,f),(g,q,s,t) in zip(cs,cs[1:]):
            p.face([(u+a*e,v+a*f,lo),(g+a*s,q+a*t,lo),(g+b*s,q+b*t,hi),(u+b*e,v+b*f,hi)],'Tuffeau patiné')
    COURTINES.append((s0,s1))
# It runs on behind the houses on the right.
cs = [(*(q := REMPART.at(BOUT+.74+.8*j))[:2],sin(q[2]),-cos(q[2])) for j in range(24)]
parement(p,cs,[(-.2,.7,.045,'Grès'),(.7,.8,0.,'Brique romaine'),(.8,2.,0.,'Mortier rouge'),(2.,2.1,0.,'Brique romaine'),(2.1,MUR,0.,'Mortier rouge'),(MUR,MUR+.09,.06,'Tuffeau patiné')])
p.draw('Enceinte • courtines',0,0,0)

# The stairs from the garden up to the gate in the wall.
p = city_parts()
q = Cadre(p,*(e := REMPART.at(ESCALIER))[:2],0.,e[2])
n, bas_, haut_, seuil = 17, -3.5, -.44, 1.96
for i in range(n):
    a, b, z = bas_+(haut_-bas_)*i/n, bas_+(haut_-bas_)*(i+1)/n, seuil*(i+1)/n
    q.face([(-.6,a,z-seuil/n),(.6,a,z-seuil/n),(.6,a,z),(-.6,a,z)],'Pierre du quai')
    q.face([(-.6,a,z),(.6,a,z),(.6,b,z),(-.6,b,z)],'Tuffeau patiné')
q.face([(-.6,haut_,seuil),(.6,haut_,seuil),(.6,.02,seuil),(-.6,.02,seuil)],'Tuffeau patiné')
for s in (-1,1):                                          # its side walls
    v = [(bas_-.12,-.1),(bas_-.12,.3),(haut_,seuil+.3),(.02,seuil+.3),(.02,-.1)]
    for u in (.6,.76):
        f = [(s*u,a,b) for a,b in v]
        q.face(f if (s > 0) == (u < .7) else f[::-1],'Grès')
    q.face([(s*.6,v[0][0],-.1),(s*.76,v[0][0],-.1),(s*.76,v[0][0],.3),(s*.6,v[0][0],.3)][::s],'Grès')
    for (a,b),(c,e) in zip(v[1:],v[2:4]):
        planche(q,[(s*.68-.11,a-.02,b),(s*.68+.11,a-.02,b),(s*.68-.11,c,e),(s*.68+.11,c,e)],'Tuffeau patiné',.05)
    lathe(q,s*.68,bas_-.06,[(-.1,.17),(.44,.17),(.46,.2),(.52,.2),(.56,.05)],'Tuffeau patiné',4,pi/4)
arch(q,0,-.03,seuil,.84,1.12,.42,'Baie',12)
archivolt(q,0,-.055,seuil+.7,.42,.42,.13,.05,'Tuffeau patiné',12)
for s in (-1,1):
    q.block(s*.485,-.03,seuil+.35,.13,.05,.7,'Tuffeau patiné')
p.draw('Escalier du rempart',0,0,0)

# --- The cathedral -------------------------------------------------------------------------
group('12  •  Cathédrale Saint-Julien')


def cintre(f, u, y, z, w, h, m, n=8):
    """A round-arched pane, h to its crown."""
    arch(f,u,y,z,w,h,w/2,m,n)


def pignon(f, w, l, z, rise, m, mur, o=.05, faite='Plomb', bouts=(-1,1)):
    """A gabled roof with its ridge along v, over walls w wide and l long."""
    a, b, e = w/2+o, l/2+.03, z-rise*o/(w/2)
    for s in (-1,1):
        q = [(s*a,-b,e),(s*a,b,e),(0,b,z+rise),(0,-b,z+rise)]
        f.face(q if s > 0 else q[::-1],m)
        if s in bouts:
            q = [(-w/2,s*l/2,z),(w/2,s*l/2,z),(0,s*l/2,z+rise)]
            f.face(q if s < 0 else q[::-1],mur)
            for k in (-1,1):                              # the coping of the gable
                f.tube((k*w/2,s*(l/2+.02),z),(0,s*(l/2+.02),z+rise+.03),.035,mur,n=4)
    f.tube((0,-b,z+rise),(0,b,z+rise),.03,faite,n=5)


def pinacle(f, u, v, z, w, h, m='Tuffeau patiné'):
    """A square shaft with a tall pyramid."""
    lathe(f,u,v,[(z,.7*w),(z+.34*h,.7*w)],m,4,pi/4)
    lathe(f,u,v,[(z+.34*h,.92*w),(z+.4*h,.86*w),(z+h,.02)],m,4,pi/4)


def arc_boutant(f, v0, z0, v1, z1, w=.075, fleche=.24, m='Tuffeau', n=5):
    """A flying buttress in the plane u = 0, from (v0, z0) up to (v1, z1). Its lower edge is a quarter of an arch."""
    pts = []
    for i in range(n+1):
        t = i/n
        v, z = v0+(v1-v0)*t, z0+(z1-z0)*t
        pts.append((v,z,z-.1-fleche*(1.-t)**2*1.1))
    for (a,z,b),(c,y,e) in zip(pts,pts[1:]):
        f.add([(s*w/2,v,h) for v,h in ((a,b),(a,z),(c,e),(c,y)) for s in (-1,1)],((2,3,7,6),(1,0,4,5),(0,2,6,4),(3,1,5,7)),m)


NEF, CHOEUR, ABSIDE = 4.7, .72, 3.55                      # where the nave ends in the west, where the choir begins and where it turns
HAUT, FAITE = 4.05, 5.3                                   # eaves and ridge of the choir


def rayon(q, u, a):
    """An axis that leaves the vault of the choir: v runs inwards, so -v is out. a = 0 looks south, pi/2 east."""
    return Cadre(q,u,0,0,a)


def cathedrale(q):
    """u runs east along the nave, v north. The front of this frame is the south side. One unit is nine metres."""
    m, vieux = 'Tuffeau', 'Tuffeau patiné'
    # The low Romanesque nave with its aisles, and the west front.
    lon, mil = NEF-.7, -(NEF+.7)/2
    q.block(mil,0,1.,lon,1.24,3.,m)
    pignon(Cadre(q,mil,0,0,-pi/2),1.24,lon,2.5,.95,'Ardoise',m,bouts=(-1,))
    for s in (-1,1):
        q.block(mil,s*.96,.35,lon,.68,1.7,m)
        v = [(mil-lon/2-.02,s*1.36,1.17),(mil+lon/2,s*1.36,1.17),(mil+lon/2,s*.6,1.72),(mil-lon/2-.02,s*.6,1.72)]
        q.face(v if s < 0 else v[::-1],'Ardoise bleue')
        g = [(mil-lon/2-.002,s*.62,1.2),(mil-lon/2-.002,s*1.3,1.2),(mil-lon/2-.002,s*.62,1.7)]
        q.face(g if s > 0 else g[::-1],m)
    for i in range(6):
        u = -NEF+.42+.66*i
        if i not in (2,3):
            cintre(q,u,-1.31,.45,.22,.55,'Vitrail')
        cintre(q,u,-.63,1.86,.2,.48,'Vitrail')
        archivolt(q,u,-.65,2.24,.1,.1,.04,.03,vieux,7)
    for i in range(7):
        q.block(-NEF+.09+.66*i,-1.36,.56,.12,.14,1.12,vieux)
        q.block(-NEF+.09+.66*i,-.64,2.06,.08,.05,.8,vieux)
    # The south porch with its royal portal.
    q.block(-NEF+1.75,-1.62,.25,.86,.66,1.5,m)
    pignon(Cadre(q,-NEF+1.75,-1.62,0),.86,.66,1.,.42,'Ardoise bleue',m,.03,bouts=(-1,))
    cintre(q,-NEF+1.75,-1.96,0.,.56,.84,'Baie')
    archivolt(q,-NEF+1.75,-1.985,.56,.28,.28,.08,.03,vieux,10)
    f = Cadre(q,-NEF,0,0,-pi/2)                            # the front looks west
    cintre(f,0,-.015,0.,.44,.78,'Bois brun')
    for r in (.24,.31):
        archivolt(f,0,-.05+.02*(r > .3),.56,r,r,.05,.045,vieux,10)
    cintre(f,0,-.015,1.12,.62,1.08,'Vitrail')
    archivolt(f,0,-.045,1.89,.31,.31,.06,.045,vieux,10)
    for u in (-.22,0.,.22):
        cintre(f,u,-.015,2.56,.12,.26 if u else .46,'Baie')
    for u in (-.95,.95):
        cintre(f,u,-.015,.48,.2,.46,'Vitrail')
        cintre(f,u,-.02,0.,.26,.4,'Bois brun')
    for u,h in ((-.6,2.35),(.6,2.35),(-1.27,1.02),(1.27,1.02)):
        f.block(u,-.05,h/2,.16,.18,h,vieux)
        planche(f,[(u-.08,-.14,h),(u+.08,-.14,h),(u-.08,.0,h+.16),(u+.08,.0,h+.16)],vieux,.02)
    f.block(0,-.02,1.02,1.24,.07,.05,vieux)
    lathe(f,1.62,-.18,[(0.,.13),(.28,.14),(.52,.09),(.6,.03)],'Roussard',6,.4,stretch=.6)     # the old standing stone at its corner
    # The transept, as high as the choir.
    q.block(0,.3,HAUT/2,1.34,4.6,HAUT,m)
    pignon(Cadre(q,0,.3,0),1.34,4.6,HAUT,FAITE-HAUT,'Ardoise',m,.06)
    f = Cadre(q,-.67,0,0,-pi/2)
    for v in (-1.35,1.2,2.):
        ogive(f,-v,-.02,2.15,.52,1.7,'Vitrail')
        for o in (-.09,.09):
            plat(f,-v+o,-.03,2.15,.025,1.32,vieux)
        for o in (-.36,.36):
            f.block(-v+o,-.06,2.6,.1,.14,2.8,vieux)
    # The square tower at the end of the south arm.
    t = Cadre(q,0,-2.68,0)
    a = 1.42
    for z0,z1,w in ((0.,2.3,a),(2.3,4.2,a-.06),(4.2,6.02,a-.12)):
        t.block(0,0,(z0+z1)/2,w,w,z1-z0,m)
        t.block(0,0,z1,w+.12,w+.12,.07,vieux)
    for k in range(4):
        f = Cadre(t,0,0,0,k*pi/2)
        for u in (-.62,.62):                              # stepped buttresses at the corners
            for z0,z1,y in ((0.,2.5,.2),(2.5,4.3,.14),(4.3,5.5,.08)):
                f.block(u,-a/2-y/2+.04,(z0+z1)/2,.2,y+.08,z1-z0,m)
                planche(f,[(u-.1,-a/2-y,z1),(u+.1,-a/2-y,z1),(u-.1,-a/2+.06,z1+.18),(u+.1,-a/2+.06,z1+.18)],vieux,.02)
        for u in (-.24,.24):                              # blind arcades below, the louvres of the belfry above
            cintre(f,u,-a/2-.015,1.1,.3,.95,vieux)
            cintre(f,u,-a/2-.025,1.16,.18,.8,'Baie')
            cintre(f,u,-a/2+.015,2.62,.34,1.3,vieux)
            cintre(f,u,-a/2+.005,2.68,.2,1.12,'Baie')
            ogive(f,u,-a/2+.045,4.42,.36,1.4,vieux)
            ogive(f,u,-a/2+.035,4.48,.24,1.24,'Baie')
            for z in (4.62,4.8,4.98,5.16,5.34):
                plat(f,u,-a/2+.025,z,.23,.05,vieux)
        for i in range(9):                                # the pierced balustrade
            f.block((i-4)*.155,-.68,6.17,.05,.05,.22,vieux)
        f.block(0,-.68,6.3,1.42,.09,.06,vieux)
        c, s = cos(pi/4+k*pi/2), sin(pi/4+k*pi/2)
        pinacle(t,.95*c,.95*s,6.02,.13,.85)
    lathe(t,0,0,[(6.05,.42),(6.42,.42),(6.44,.47)],m,8,pi/8)
    lathe(t,0,0,[(6.44,.5),(6.62,.43),(6.76,.26),(6.84,.13),(6.98,.12),(7.02,.16),(7.2,.01)],'Plomb',8,pi/8)
    # The choir: the high vault, two ambulatories that step down, a crown of chapels.
    bays, pas = 3, (ABSIDE-CHOEUR)/3
    apse = [pi*i/7 for i in range(8)]                     # from the south round to the north
    def tour_de_choeur(r):
        """The outline at distance r from the axis, from the transept round the east end and back."""
        return [(CHOEUR-.2,-r),*((ABSIDE+r*sin(b),-r*cos(b)) for b in apse),(CHOEUR-.2,r)]
    def anneau(r0, z0, r1, z1, mat):
        lo, hi = tour_de_choeur(r0), tour_de_choeur(r1)
        for (a_,b_),(c_,e_),(g_,h_),(i_,j_) in zip(lo,lo[1:],hi[1:],hi):
            q.face([(a_,b_,z0),(c_,e_,z0),(g_,h_,z1),(i_,j_,z1)],mat)
    ext, int_, nef = 1.78, 1.18, .66                      # outer and inner ambulatory, and the vault
    for r,z0,z1 in ((ext,0.,1.42),(int_,1.6,2.42),(nef,2.7,HAUT)):
        anneau(r,z0,r,z1,m)
        anneau(r+.05,z1-.07,r+.05,z1,vieux)
        anneau(r,z1-.07,r+.05,z1-.07,vieux)
    anneau(ext+.05,1.42,int_,1.68,'Ardoise bleue')
    anneau(int_+.05,2.42,nef,2.78,'Ardoise bleue')
    toit = tour_de_choeur(nef+.05)
    bout = (ABSIDE+.06,0.,FAITE)
    for (a_,b_),(c_,e_) in list(zip(toit,toit[1:]))[1:-1]:
        q.face([(a_,b_,HAUT),(c_,e_,HAUT),bout],'Ardoise')
    q.face([(.1,-nef-.05,HAUT),(ABSIDE,-nef-.05,HAUT),bout,(.1,0.,FAITE)],'Ardoise')
    q.face([(ABSIDE,nef+.05,HAUT),(.1,nef+.05,HAUT),(.1,0.,FAITE),bout],'Ardoise')
    q.tube((0.,0.,FAITE),bout,.035,'Plomb',n=5)
    q.vertical(*bout[:2],FAITE-.03,FAITE+.42,.03,'Or',.012,6)
    q.block(bout[0],0.,FAITE+.3,.03,.18,.03,'Or')
    # Every support is the point where an upper flying buttress lands. It splits in two on its way out.
    appuis = [(CHOEUR+pas*(i+1),0.) for i in range(bays)]+[(ABSIDE,b) for b in apse[1:-1]]+[(CHOEUR+pas*(i+1),pi) for i in range(bays)]
    for u,b in appuis:
        f = rayon(q,u,b)
        f.block(0,-nef-.05,3.36,.13,.12,1.44,vieux)
        pinacle(f,0,-nef-.03,HAUT-.02,.075,.52)
        f.block(0,-int_-.02,2.62,.15,.24,2.,m)
        pinacle(f,0,-int_-.02,3.6,.1,.58)
        arc_boutant(f,-int_+.08,3.3,-nef,3.86,.085,.2)
        arc_boutant(f,-int_+.08,2.78,-nef,3.22,.085,.16)
        droit, out = b in (0.,pi), 2.5
        for s in (-1,1):
            e, t = (s*.17,0.) if droit else (0.,s*radians(5.))
            g = Cadre(f,e,0,0,t)
            g.block(0,-out,1.06,.13,.26,2.12,m)
            planche(g,[(-.075,-out-.15,2.1),(.075,-out-.15,2.1),(-.075,-out+.14,2.24),(.075,-out+.14,2.24)],vieux,.03)
            g.block(0,-out-.05,.5,.17,.3,1.,m)
            pinacle(g,0,-out+.02,2.18,.085,.62)
            x, y = e+sin(t)*(out-.1), -cos(t)*(out-.1)     # from here to the inner pier, on the axis of the pair
            l = hypot(x,y+int_+.1)
            h = Cadre(f,x,y,0,atan2(-int_-.1-y,-x)-pi/2)
            for lo,hi in ((2.12,3.06),(1.62,2.46)):
                arc_boutant(h,0.,lo,l,hi,.08,.24)
    baies = [(CHOEUR+pas*(i+.5),0.) for i in range(bays)]+[(ABSIDE,.5*(b+c)) for b,c in zip(apse,apse[1:])]+[(CHOEUR+pas*(i+.5),pi) for i in range(bays)]
    for u,b in baies:
        f, k = rayon(q,u,b), 1. if b in (0.,pi) else cos(pi/14)
        ogive(f,0,-nef*k-.012,2.86,.36 if k == 1. else .2,1.08,'Vitrail')
        plat(f,.009,-nef*k-.022,2.86,.022,.8,vieux)
        for i in (-.16,0.,.16):                           # the parapet of the eaves
            f.block(i*(1.6 if k == 1. else .62),-nef*k-.05,HAUT+.09,.03,.035,.16,vieux)
        f.block(0,-nef*k-.05,HAUT+.19,pas if k == 1. else .33,.05,.04,vieux)
        for i in (-.2,.2) if k == 1. else (-.13,.13):
            ogive(f,i,-int_*k-.012,1.74,.2,.58,'Vitrail')
        l = 1.02 if b == pi/2 else .74                     # a chapel with a round end. The one on the axis is longer
        f.block(0,-ext*k-l/2,.52,.44,l,1.04,m)
        lathe(f,0,-ext*k-l,[(0.,.22),(1.04,.22)],m,10)
        lathe(f,0,-ext*k-l,[(1.0,.26),(1.045,.26)],vieux,10)
        lathe(f,0,-ext*k-l,[(1.045,.25),(1.46,.02)],'Ardoise bleue',10)
        for s in (-1,1):
            v = [(s*.25,-ext*k-l,1.045),(s*.25,-ext*k+.02,1.045),(0.,-ext*k+.02,1.46),(0.,-ext*k-l,1.46)]
            f.face(v if s > 0 else v[::-1],'Ardoise bleue')
        for i in (-1,0,1):
            ogive(Cadre(f,0,-ext*k-l,0,i*radians(62.)),0,-.224,.28,.13,.6,'Vitrail')


p = city_parts()
CROISEE, AXE, PARVIS = (-4.5,10.7), radians(34.), MUR+.72
cathedrale(Cadre(p,*CROISEE,PARVIS,AXE))
p.draw('Cathédrale Saint-Julien',0,0,0)
saint_julien = Cadre(city_parts(),*CROISEE,PARVIS,AXE)
for u,v,w,l in ((-2.6,0.,4.6,3.),(-NEF+1.75,-1.6,1.2,1.2),(0.,-.4,1.8,6.4),(3.1,0.,5.6,5.8)):
    plots.reserve(*saint_julien.point(u,v)[:2],w,l,AXE,fixed=True)

# --- Houses ---------------------------------------------------------------------------------
group('13  •  La Cité Plantagenêt')
vitres = 'cool','cool','smoke','curtain','cool','honey','smoke','amber','cool','cool'
peintures = '5c7f95','8a4a3c','6d7f6a','c9c3b5','4f6379','9a6f4a','7c8f9b'
stores = 'b8402f','2f6b52','d3963a','34608a','8c2f3c','c8693a','5b7f4b','ddd0b4'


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
                trait(f,y-.01-.003*s,(u-s*a,b),(u+s*a,c),.026,bois)
        elif motif == 'losange':
            m = (b+c)/2
            for k,(e,g) in enumerate((((u-a,m),(u,b)),((u,b),(u+a,m)),((u+a,m),(u,c)),((u,c),(u-a,m)))):
                trait(f,y-.009-.003*(k%2),e,g,.026,bois)
        else:
            s = 1 if i < n/2 else -1
            trait(f,y-.01,(u-s*a,b),(u+s*a,c),.03,bois)


def batiere(q, w, l, h, rise, m, mur, over=.08, rive_=.03, trim='Plomb', dick=.035):
    """A gabled roof over a body w x l, its ridge along u and its wall plate at h."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+rive_, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,-s*B,e-dick),(s*A,-s*B,e-dick),(s*A,-s*B,e),(-s*A,-s*B,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],mur)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-dick),(s*A,0,top-dick),(s*A,0,top),(s*A,-t*s*B,e)]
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
    q.block(u,v,(z0+z1)/2,w,l,z1-z0,m or sort.choice(('Brique','Tuffeau','Brique','Tuffeau patiné')))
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


def tourelle(q, u, v, z0, z1, r=.3, pointe=1.05, toit='Ardoise', m='Tuffeau', n=8):
    """A stair turret with a candle-snuffer roof."""
    lathe(q,u,v,[(z0,r),(z1,r)],m,n,pi/n)
    lathe(q,u,v,[(z1-.06,r+.05),(z1,r+.05)],'Tuffeau patiné',n,pi/n)
    lathe(q,u,v,[(z1,r+.07),(z1+.3*pointe,.62*r),(z1+pointe,.012)],toit,n,pi/n)
    q.vertical(u,v,z1+pointe-.03,z1+pointe+.16,.01,'Or',n=4)
    for k,z in enumerate((z0+.3*(z1-z0),z0+.62*(z1-z0),z1-.3)):
        f = Cadre(q,u,v,0,(k-1)*2*pi/n)
        plat(f,0,-r*cos(pi/n)-.01,z,.1,.2,sort.choice(vitres))


def maison(p, x, d, w, l, n, turn=0., *, bois=None, mur='Enduit crème', toit='Ardoise', forme='batiere', raide=.62, lucarnes=0,
           boutique=False, souches=1, motif='croix', soin=1, volet=None, z=None, s=.5, lean=(0.,0.), cadre='Tuffeau', flancs=True, fond=.6):
    """A town house, w wide and l deep, with n storeys of s. Its front looks to -v. bois paints a timber front."""
    q = Cadre(p,x,d,sol(x,d) if z is None else z,turn,1.,lean)
    a, b, h, jut = w/2, l/2, n*s, .045 if bois else 0.
    q.block(0,0,h/2-fond/2,w,l,h+fond,mur)
    for k in range(4):
        if cos(turn+k*pi/2) < .08 or k%2 and not flancs:
            continue
        f = Cadre(q,0,0,0,k*pi/2)
        span, out = (l,a) if k%2 else (w,b)
        baies = max(1 if k%2 else 2,round(span/(.62 if k%2 else .47)))
        pas = span/baies
        plat(f,0,-out-.006,-fond+.02,span,fond+.04,'Grès')
        for j in range(n):
            front, y = k%2 == 0, -out-(jut*j if k == 0 else 0.)
            if front and j == 0 and boutique and k == 0:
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
                    croisee(f,(i+.5)*pas-span/2,y,(j+.22)*s,.44*pas,.58*s,cadre,soin if front else 1,volet if j and front else None)
        if soin > 1 and not k%2 and not bois:
            for j in range(1,n):
                plat(f,0,-out-.008,j*s-.02,w,.035,cadre)
    q.block(0,-jut*(n-1)/2,h-.03,w+.03,l+.06+jut*(n-1),.06,cadre if not bois else bois)
    q, l = Cadre(q,0,-jut*(n-1)/2), l+jut*(n-1)           # the roof covers the jetties too
    b = l/2
    if forme == 'pignon':                                 # the gable faces the street
        rise = raide*w*1.2
        batiere(Cadre(q,0,0,0,pi/2),l,w,h,rise,toit,mur,.05,.05,bois or 'Plomb')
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
    if forme == 'croupe':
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


def rang(p, seed, s0, s1, o, large=(1.05,1.6), fond=(1.5,1.95), etages=(2,2,3), *, bois=.0, boutique=.0, soin=1,
         formes=('batiere','batiere','pignon','croupe','batiere'), vide=0., murs=None, s=(.44,.5), ligne=REMPART, dos=False, tourelles=0.):
    """Houses side by side along a line, with their fronts o metres to its left. They look to the right of the line, or away from it."""
    r = Random(seed)
    parts = [r.uniform(*large)]
    while sum(parts) < s1-s0-.5*large[0]:
        parts.append(r.uniform(*large))
    k, u, avant = (s1-s0)/sum(parts), s0, None
    for i,w in enumerate(parts):
        w *= k
        l, n = r.uniform(*fond), r.choice(etages)
        x, d, t = ligne.at(u+w/2,o+(-l/2 if dos else l/2)+r.uniform(-.06,.06))
        u += w
        if dos:
            t += pi
        if r.random() < vide or not plots.fits(x,d,.8*w,.8*l,t):
            continue
        plots.reserve(x,d,w,l,t,fixed=True)
        forme = r.choice(formes)
        look = dict(toit=r.choice(toits),forme=forme,raide=r.uniform(.6,.8),lucarnes=r.choice((0,1,2,2)),souches=r.choice((1,1,2)),
                    boutique=r.random() < boutique,soin=soin,s=r.uniform(*s),flancs=i in (0,len(parts)-1) or vide > 0.)
        if r.random() < bois:
            tone, mur = r.choice([c for c in colombes if c[0] != avant])
            avant = tone
            q = maison(p,x,d,w-.01,l,n,t,bois=tone,mur=mur,motif=r.choice(('croix','losange','echarpe','croix')),
                       lean=(r.uniform(-.02,.02),r.uniform(-.01,.01)),**dict(look,forme=r.choice(('pignon','batiere','pignon'))))
        else:
            avant = r.choice([m for m in murs or enduits if m != avant])
            q = maison(p,x,d,w-.01,l,n,t,mur=avant,volet=r.choice(peintures) if r.random() < .4 else None,cadre=r.choice(('Tuffeau','Tuffeau','Enduit blanc')),**look)
            if r.random() < tourelles:
                tourelle(q,r.choice((-1,1))*(w/2-.3),-l/2-.06,-.6,n*look['s']+r.uniform(.3,.6),toit=r.choice(ardoises))


T = REMPART.ou
p = city_parts()
rang(p,41,T(-4.6),T(1.2),2.1,etages=(2,2,2),bois=.65,soin=2,tourelles=.6,formes=('batiere','pignon'),s=(.42,.46))
rang(p,42,T(2.),T(7.4),2.1,etages=(2,3,2),bois=.6,soin=2,tourelles=.5)
rang(p,43,T(12.6),T(17.6),2.1,etages=(2,2,3),bois=.5,soin=2,tourelles=.4)
rang(p,53,T(18.1),T(28.),2.1,etages=(2,3,2),bois=.4,soin=2,tourelles=.3)
# The palace of the counts of Maine: a long hall, a stair turret and the round tower of its chapel.
x, d, t = REMPART.at(.5*(T(7.7)+T(12.4)),3.1)
q = maison(p,x,d,4.4,1.9,2,t,mur='Tuffeau',raide=.82,lucarnes=4,souches=2,soin=2,s=.58)
plots.reserve(x,d,4.5,2.,t,fixed=True)
tourelle(q,-.42,-1.08,-.6,2.15,.33,1.25)
tourelle(q,1.72,-1.06,-.6,1.5,.42,.95,n=12)
p.draw('Cité • sur le rempart',0,0,0)
p = city_parts()
rang(p,51,BOUT+1.35,BOUT+17.,-1.8,large=(1.2,1.7),fond=(1.5,1.6),etages=(3,3,4),bois=.15,boutique=.6,soin=2,formes=('batiere','croupe','batiere'))
rang(p,56,fond_(37.),fond_(15.6),.55,large=(1.2,1.7),fond=(1.5,1.8),etages=(2,2,3),bois=.12,vide=.12,formes=('batiere','croupe','batiere'))
p.draw('Maisons du quai',0,0,0)
p = city_parts()
rang(p,44,T(1.4),T(7.6),5.1,etages=(2,3,3),bois=.45,tourelles=.3)
rang(p,45,T(8.4),T(17.4),5.1,etages=(2,3,2),bois=.4,tourelles=.3)
rang(p,54,T(18.),T(28.),5.1,etages=(2,3,3),bois=.35,tourelles=.3)
rang(p,55,T(18.4),T(26.),8.3,etages=(2,3),bois=.3)
rang(p,46,T(4.),T(10.4),8.3,etages=(2,3),bois=.35)
rang(p,47,T(11.2),T(17.6),8.3,etages=(2,3),bois=.35)
rang(p,48,T(-14.2),T(-11.4),6.4,etages=(2,2),bois=.4)
rang(p,49,T(7.),T(17.),13.4,etages=(2,3),bois=.2,dos=True)
p.draw('Cité • Grande Rue',0,0,0)

# --- The newer town, the race track and the horizon -------------------------------------------
group('14  •  La ville')
CIRCUIT = ville.spot(16.4,.4375)                          # the middle of the race track
anneau_ = lambda x,d: ((x-CIRCUIT[0])/11.2)**2+((d-CIRCUIT[1]-.5)/12.6)**2


def verger(x, d):
    """The orchards between the race track and the edge of the town."""
    return abs(x-CIRCUIT[0]-3.) < 13. and CIRCUIT[1]+12.5 < d < CIRCUIT[1]+21.


def bati(x, d):
    """Where the newer town may stand."""
    o, s = REMPART.near(x,d)
    return QUAI.near(x,d)[0] > 2.7 and o > limite(s) and anneau_(x,d) > 1. and not verger(x,d)


def la_couture(h):
    """The abbey church of La Couture: two unequal towers before a wide nave."""
    b = city_parts()
    w = .3*h
    b.block(0,1.6*w,.26*h,2.*w,3.4*w,.52*h,'Tuffeau patiné')
    pignon(Cadre(b,0,1.6*w,0),2.*w,3.4*w,.52*h,.26*h,'Ardoise','Tuffeau patiné')
    ogive(b,0,-.12*w,0.,.62*w,.4*h,'Baie')
    ogive(b,0,-.12*w,.46*h,.5*w,.2*h,'Vitrail')
    for s,top in ((-1,.86),(1,.74)):
        q = Cadre(b,s*1.06*w,.1*w,0)
        q.block(0,0,.5*top*h,.94*w,.94*w,top*h,'Tuffeau')
        for z in (.4,.62,top):
            q.block(0,0,z*h,1.04*w,1.04*w,.02*h,'Tuffeau patiné')
        for k in range(4):
            f = Cadre(q,0,0,0,k*pi/2)
            for u in (-.2,.2):
                ogive(f,u*w,-.49*w,(top-.2)*h,.24*w,.17*h,'Baie')
        rings(q,[[(u*r,v*r,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in (((top+.01)*h,.52*w),((top+.17)*h,.02))],'Ardoise')
    return b


ville.put(la_couture(4.4),*ville.spot(6.4,.448),.5,name='La Couture',haze=.1,flood=.3)
for u,t,h,look in ((-14.2,.437,4.4,dict(head='needle')),(10.6,.43,4.3,dict(head='spire')),(2.6,.4205,3.4,dict(head='needle')),(-19.4,.424,3.6,dict(head='spire')),(16.8,.421,3.6,dict(head='needle'))):
    ville.put(bd.church(h,spires=1,wall='cream',trim='stone',roof='slate',cap='slate',clock=False,**look),*ville.spot(u,t),.6,flood=.25)
stade = bd.stadium(5.8,4.2,1.9,masts=4)
lathe(stade,0,0,[(-.5,2.95),(0.,2.95)],'Béton',28,stretch=.725)   # on its terrace
ville.put(stade,CIRCUIT[0]-6.3,CIRCUIT[1]-.6,.12,name='Stade',sink=-.42)
for u,t,h,w_,l,a,style in ((-17.,.4185,2.2,2.2,.9,.4,'slab'),(-11.4,.4175,2.6,1.1,1.,.3,'slab'),(4.6,.4175,2.4,.95,.9,.4,'ribbon'),(8.7,.4175,2.1,2.,.9,.35,'slab'),(13.9,.4175,2.7,1.1,1.,.3,'slab'),(19.6,.4185,2.2,2.2,.9,.5,'slab')):
    ville.put(bd.skyscraper(h,w_,l,style=style,tone='e9e2d6',pitch=.27,storey=.27,podium=False,lit=.24),*ville.spot(u,t),a,name='Les Sablons')


def quartier(x, d):
    if d < 30.:
        return ville.rng.choices(('old','quarter'),(3,2))[0]
    if d > 74.:                                            # the town ends in gardens and fields
        return ville.rng.choices(('villas','park','field','copse'),(3,2,3,2))[0]
    return ville.rng.choices(('quarter','old','villas','park'),(6,2,2,1.4))[0]


def pose(name, b, x, d, z, voile_=0.):
    """Parts in a frame parallel to the camera's, with the haze of their distance. Unlike ville.put it keeps no plot free."""
    return bd.put(b,name,x,d,z,0.,haze=voile_ or ville.air(d))


def circuit():
    """A race track with a white grandstand, small cars and a crowd. Local axes are the camera's."""
    X, D = CIRCUIT
    h = lambda u,v: ville.base(D+v)-ville.base(D)
    g = city_parts()                                      # the lawn below it all
    us, vs = np.linspace(-13.,13.,14), np.linspace(-13.,21.,18)
    for a,b in zip(us,us[1:]):
        for c,e in zip(vs,vs[1:]):
            g.face([(x,y,h(x,y)-.05) for x,y in ((a,c),(b,c),(b,e),(a,e))],'Pré' if int((c+13.)/2.) % 3 else 'Pré fauché')
    pose('Field',g,X,D,ville.base(D))
    piste = Ligne([(3.7+.58*u,v) for u,v in ((0.,-5.6),(4.4,-5.5),(7.6,-4.6),(8.8,-2.2),(7.9,.4),(5.4,1.2),(4.,3.),(5.4,5.2),(7.6,6.8),(6.2,9.),(2.2,9.2),(-.6,7.),(-3.4,6.6),(-5.8,8.4),(-8.4,7.4),(-9.,3.8),
                                             (-7.2,1.6),(-7.8,-1.4),(-8.8,-3.6),(-6.6,-5.4),(-3.,-5.6),(0.,-5.6))],7)
    g, k = city_parts(), city_parts()
    n = 120
    ring = [piste.at(piste.long*i/n) for i in range(n+1)]
    for i,((a,b,s),(c,e,t)) in enumerate(zip(ring,ring[1:])):
        def bord(o, z):
            return [(a-o[0]*sin(s),b+o[0]*cos(s),h(a,b)+z),(c-o[0]*sin(t),e+o[0]*cos(t),h(c,e)+z),(c-o[1]*sin(t),e+o[1]*cos(t),h(c,e)+z),(a-o[1]*sin(s),b+o[1]*cos(s),h(a,b)+z)]
        g.face(bord((-.72,.72),0.),'Asphalte')
        if abs((t-s+pi)%tau-pi) > .035:                   # kerbs where it turns
            for o in ((.72,.95),(-.95,-.72)):
                k.face(bord(o,.015),('c8443a','Enduit blanc')[i%2])
    pose('Road bed',g,X,D,ville.base(D))
    r = Random(24)
    for i in range(5):                                    # the starting grid
        q = Cadre(k,3.2+.62*i,-5.6+(-.3,.3)[i%2],h(0.,-5.6)+.02,pi)
        q.block(0,0,.1,.5,.24,.12,('c23a30','2f5f96','3d7a4e','c9ced4','e0b040')[i])
        q.block(-.03,0,.19,.2,.17,.08,'smoke')
    for i in (18,31,47,66,83,101):
        a, b, s = ring[i]
        q = Cadre(k,a,b,h(a,b)+.02,s)
        q.block(0,0,.1,.52,.25,.12,('2f5f96','c23a30','c9ced4','3d7a4e','e0b040','8b2f28')[i%6])
        q.block(-.04,0,.19,.22,.18,.08,'smoke')
    f = Cadre(k,2.7,-3.7,h(0.,-3.7))                       # the grandstand, open towards us
    for i in range(7):
        f.block(0,.24*i,.14+.12*i,7.,.24,.28+.24*i,'Enduit blanc')
        for j in range(48):
            if r.random() < .8:
                f.block((j-23.5)*.143,.24*i,.36+.24*i,.09,.09,.16,r.choice(('c9483a','3f6c93','e6dcc8','4f7a4d','d9a441','2f3e50','8fa9b8','e9e4da')))
    planche(f,[(-3.7,-.5,2.62),(3.7,-.5,2.62),(-3.7,1.9,2.36),(3.7,1.9,2.36)],'Coque blanche',.09)
    for i in range(8):
        f.block(-3.4+i*6.8/7,1.62,1.2,.09,.09,2.4,'Coque blanche')
    for u in (-2.6,2.2):
        f.block(u,0.,2.86,.05,.05,.5,'Acier')
        f.face([(u,-.02,3.1),(u+.7,-.02,3.06),(u+.7,-.02,2.76),(u,-.02,2.78)],'2f5f96' if u < 0 else 'c23a30')
    q = Cadre(k,7.4,-3.6,h(7.4,-3.6))                      # the tower of the race control
    q.block(0,0,1.1,1.,.9,2.2,'Enduit blanc')
    q.block(0,-.02,1.86,1.04,.92,.34,'smoke')
    q.block(0,0,2.24,1.2,1.1,.09,'Coque blanche')
    q = Cadre(k,2.2,-8.,h(2.2,-8.))                      # a hall for the cars
    q.block(0,0,.4,3.2,1.2,.8,'Enduit blanc')
    planche(q,[(-1.7,-.7,.8),(1.7,-.7,.8),(-1.7,.7,.98),(1.7,.7,.98)],'Ardoise claire',.05)
    pose('Circuit',k,X,D,ville.base(D))
    for i in range(46):
        a = tau*i/46
        u, v = (9.9+r.uniform(-.2,1.2))*cos(a), 1.4+(9.6+r.uniform(0.,1.4))*sin(a)
        if v > -6.8 or abs(u) > 7.:
            ville.tree(X+u,D+v,r.uniform(.5,.8))
    for u,v in ((3.4,2.4),(4.4,3.4),(3.2,4.4),(2.,2.6),(1.,3.4),(.4,1.),(5.,.2),(-.4,3.8),(7.4,-1.)):
        ville.tree(X+u,D+v,r.uniform(.45,.7))
    for i in range(16):                                   # the apple trees of the orchards
        for j in range(5):
            if r.random() < .93:
                ville.tree(X-9.5+1.55*i,D+13.4+1.45*j,.42)


circuit()
r = Random(31)
for i in range(150):                                      # gardens on the slope behind the cathedral and along the river
    s, o = r.uniform(fond_(PEINT-1.),fond_(37.)), 2.2+14.*r.random()**1.5
    x, d, _ = REMPART.at(s,o)
    ville.tree(x,d,r.uniform(.5,.85),sol(x,d)-.05)
for i in range(66):                                       # woods where the river comes out of the distance
    x, d = -55.+.38*i+r.uniform(-.2,.2), PEINT+1.4+4.*(i%3)+r.uniform(-.6,.6)
    ville.tree(x,d,r.uniform(.9,1.25),val(d)-1.1+.6*(i%3))
for i in range(5):
    x, d, _ = QUAI.at(DEBUT+.7*i-.6,.3-.35*(i%2))
    ville.tree(x,d,1.,val(d)-1.+.5*(i%2))
ville.fill(quartier,walls=('f3ead8','ebdfc6','f6f1e6','e2d5b8','ead6ba','dcd2c2','e6c9b0'),roofs=('4d586b','586476','424c5e','667185','536074','8a5a49'),
           roof=('gable','hip','mansard'),old=('gable','gabled','hip','gable'),lit=.3,lamps=0,where=bati,fit=True,leafy=1.15,lawn='7f9455',crops=('8a9d55','a3a95e','6f8d4c','bcae66'),
           trees=('4a6638','63803f','3b5733','7d9149'))
ville.stats()

group('15  •  L’horizon')
bd.plain('Bocage',72,near=88.,far=168.,level=ville.base(88.)-.05,top=.4015,turn=.42,shrink=.34,cell=(8.4,6.),haze=(.24,.44),paint=60.,
         crops=('8a9d55','a3a95e','6f8d4c','bcae66','7d9450'),woods=.24,villages=.06,leafy=1.1)
bd.hills('Perche',[(-34,1.6),(-25,1.28),(-17,1.66),(-11,1.2),(-5,.98),(0,1.1),(5,1.5),(10,1.24),(16,1.74),(24,1.2),(34,1.5)],206.,.402,haze=.6,sky=.2,seed=4,detail=.6)
bd.hills('Forêt de Bonnétable',[(-34,.7),(-26,1.12),(-19,.62),(-13,.9),(-7,.5),(-1,.56),(4,.46),(9,.92),(14,.56),(20,1.04),(34,.6)],184.,.4025,haze=.4,sky=.1,seed=6,detail=.6)
bd.hills('Changé',[(-34,.24),(-24,.52),(-18,.26),(-11,.44),(-5,.16),(0,.12),(5,.42),(10,.22),(16,.52),(22,.28),(34,.42)],158.,.403,haze=.22,sky=.05,seed=8,detail=.7)

# --- Our own bank ----------------------------------------------------------------------------
group('16  •  La rive droite')


def pre(s, o):
    """The meadow, mown in bands along the river."""
    x, d, _ = PRES.at(s,o)
    if abs(x) > np.interp(d,_d,_portee)+9. or d < -86.:
        return None
    return 'Herbe' if o > -1.2 else 'Pré' if o > -5. or round((o+5.65)/1.3) % 2 else 'Pré fauché'


ruban('Field',PRES,[i*.8 for i in range(int(PRES.long/.8)+1)],[1.4,.8,.3,.0,-.35,-.75,-1.2,-1.75,-2.4,-3.2,-4.1,*(-5.-1.3*i for i in range(16)),-27.,-31.,-36.,-42.],pre,berge)
terrain('Field',np.arange(-2.4,20.,.45),np.arange(-41.,-28.6,.45),ile,lambda x,d: dans_ile(x,d) > -1.1,'Herbe')
CHEMIN = -2.55,-3.25                                      # the towpath


def chemin(s, o):
    x, d, _ = PRES.at(s,o)
    return 'Sable' if abs(x) < np.interp(d,_d,_portee)+6. else None


ruban('Gravel',PRES,[i*.8 for i in range(int(PRES.long/.8)+1)],[*CHEMIN],chemin,lambda x,d: berge(x,d)+.02)

# --- The lock -----------------------------------------------------------------------------------
group('17  •  L’écluse')
p, dalles = city_parts(), city_parts()
e, g = Cadre(p,*ECLUSE,0.,CAP), Cadre(dalles,*ECLUSE,0.,CAP)
for s in (-1,1):
    mur = [(-LONG-1.2,s*1.7),(-LONG-.4,s*DEMI),(LONG+.4,s*DEMI),(LONG+1.2,s*1.7)]
    for (a,b),(c,f) in zip(mur,mur[1:]):
        v = [(a,b,-2.1),(c,f,-2.1),(c,f,PLATE),(a,b,PLATE)]
        e.face(v if s > 0 else v[::-1],'Pierre du quai')
        (b,k), (f,n) = (sorted((v-s*.03,v+s*.3)) for v in (b,f))
        planche(e,[(a,b,PLATE-.02),(c,f,PLATE-.02),(a,k,PLATE-.02),(c,n,PLATE-.02)],'Tuffeau patiné',.05)
    v = [(-LONG-.4,s*(DEMI+.3)),(LONG+.4,s*(DEMI+.3)),(LONG+.4,s*(DEMI+1.35)),(-LONG-.4,s*(DEMI+1.35))]
    for i in range(6):
        a, c = -LONG-.4+(2*LONG+.8)*i/6, -LONG-.4+(2*LONG+.8)*(i+1)/6
        v = [(a,s*(DEMI+.28),PLATE),(c,s*(DEMI+.28),PLATE),(c,s*(DEMI+1.35),PLATE),(a,s*(DEMI+1.35),PLATE)]
        g.face(v if s > 0 else v[::-1],'Pavé clair')
dalles.draw('Canal bank',0,0,0)


def porte(e, u):
    """A pair of mitre gates with their footboards and the long white balance beams."""
    for s in (-1,1):
        (a,b), (c,f) = (u-.42,s*.02), (u,s*DEMI)
        l = hypot(c-a,f-b)
        q = Cadre(e,a,b,0.,atan2(f-b,c-a))
        q.block(l/2,0,-.72,l,.09,1.96+2*PLATE-.02,'Bois vert')
        for z in (-1.02,PLATE-.06):
            q.block(l/2,0,z,l,.14,.09,'Bois vert')
        q.block(l/2,-.13*s,PLATE+.13,l,.17,.03,'Planches')
        q.block(l/2+.72,0,PLATE+.3,l+1.5,.13,.14,'Enduit blanc')
        q.block(l+1.4,0,PLATE+.3,.22,.15,.16,'Fonte')
        for i in (.12,.55,.9):
            q.vertical(l*i,-.2*s,PLATE+.14,PLATE+.5,.012,'Acier',n=4)
        q.tube((l*.1,-.2*s,PLATE+.5),(l*.95,-.2*s,PLATE+.5),.014,'Acier',n=4)
        q.vertical(l*.5,0,PLATE+.14,PLATE+.62,.025,'Fonte',n=5)


porte(e,-LONG+.45)
porte(e,LONG-.15)
for u in (-2.6,0.,2.6):
    for s in (-1,1):
        lathe(e,u,s*(DEMI+.2),[(PLATE,.05),(PLATE+.12,.045),(PLATE+.14,.07),(PLATE+.18,.05)],'Fonte',7)
for u in (-1.3,1.6):                                      # ladders in the far wall
    for s in (-.09,.09):
        e.vertical(u+s,DEMI-.02,-1.3,PLATE+.02,.014,'Fonte',n=4)
p.draw('Écluse',0,0,0)
p = city_parts()
GARDE = 4.1,-32.9
q = maison(p,*GARDE,1.6,1.1,1,radians(-12.),mur='Enduit crème',toit='Tuile plate',raide=.78,lucarnes=2,souches=2,soin=2,volet='5c7f95',z=ile(*GARDE)+.06,s=.52,cadre='Brique',fond=.4)
for a,b in (((-1.25,-1.05),(-.3,-1.05)),((.3,-1.05),(1.25,-1.05)),((-1.25,-1.05),(-1.25,.3)),((1.25,-1.05),(1.25,.3))):   # its garden fence
    n = max(2,round(hypot(b[0]-a[0],b[1]-a[1])/.12))
    for i in range(n+1):
        u, v = (a[k]+(b[k]-a[k])*i/n for k in (0,1))
        q.block(u,v,.09,.03,.03,.26,'Enduit blanc')
    q.tube((*a,.15),(*b,.15),.012,'Enduit blanc',n=4)
p.draw('Maison de l’éclusier',0,0,0)
plots.reserve(*GARDE,2.2,1.8,radians(-12.),fixed=True)

# --- The old bridge on the left ------------------------------------------------------------------
group('18  •  Le pont')
a_, b_ = QUAI.at(fond_(16.,QUAI))[:2], PRES.at(fond_(13.2,PRES),-.8)[:2]
PORTEE, BORD = hypot(a_[0]-b_[0],a_[1]-b_[1]), .82         # its length and half its width
p = city_parts()
pont = Cadre(p,*entre(a_,b_,.5),0.,atan2(a_[1]-b_[1],a_[0]-b_[0]))
dos_dane = lambda u: .05+.8*(1.-(2*u/PORTEE)**2)
ouvertures = [(m-1.72,m+1.72) for m in (-4.1,0.,4.1)]
for a,c in ouvertures:
    m, r, top = (a+c)/2, (c-a)/2, dos_dane((a+c)/2)-.3
    arc = [(m-r*cos(pi*i/12),-.6+(top+.6)*sin(pi*i/12)) for i in range(13)]
    for (x0,y0),(x1,y1) in zip(arc,arc[1:]):
        for s in (-1,1):
            f = [(x0,s*BORD,y0),(x1,s*BORD,y1),(x1,s*BORD,dos_dane(x1)),(x0,s*BORD,dos_dane(x0))]
            pont.face(f if s < 0 else f[::-1],'Pierre du quai')
        pont.face([(x0,-BORD,y0),(x0,BORD,y0),(x1,BORD,y1),(x1,-BORD,y1)],'Pierre du quai')
        o = lambda x,y: (m+(x-m)*1.07,-.6+(y+.6)*(1.+.13/(top+.6)))
        pont.face([(x0,-BORD-.02,y0),(x1,-BORD-.02,y1),(o(x1,y1)[0],-BORD-.02,o(x1,y1)[1]),(o(x0,y0)[0],-BORD-.02,o(x0,y0)[1])],'Tuffeau patiné')
    for x,s in ((a,1),(c,-1)):
        f = [(x,-BORD,-2.),(x,BORD,-2.),(x,BORD,-.6),(x,-BORD,-.6)]
        pont.face(f if s > 0 else f[::-1],'Pierre du quai')
for a,c in ((-PORTEE/2-.4,ouvertures[0][0]),(ouvertures[0][1],ouvertures[1][0]),(ouvertures[1][1],ouvertures[2][0]),(ouvertures[2][1],PORTEE/2+.4)):
    for s in (-1,1):
        f = [(a,s*BORD,-2.),(c,s*BORD,-2.),(c,s*BORD,dos_dane(c)),(a,s*BORD,dos_dane(a))]
        pont.face(f if s < 0 else f[::-1],'Pierre du quai')
    if c-a < 1.5:                                         # cutwaters
        m = (a+c)/2
        for z0,z1,k in ((-2.,.02,1.),(.02,.34,.1)):
            rings(pont,[[(m-.3*e,-BORD+.01,z),(m,-BORD-.01-.42*e,z),(m+.3*e,-BORD+.01,z)] for z,e in ((z0,1.),(z1,k))],'Tuffeau patiné')
n = 16
for i in range(n):
    u, v = (-PORTEE/2-.4+(PORTEE+.8)*k/n for k in (i,i+1))
    a, c = dos_dane(u), dos_dane(v)
    pont.face([(u,-BORD,a),(v,-BORD,c),(v,BORD,c),(u,BORD,a)],'Pavé clair')
    for s in (-1,1):
        lo, hi = sorted((s*(BORD+.05),s*(BORD-.1)))
        planche(pont,[(u,lo,a-.03),(v,lo,c-.03),(u,hi,a-.03),(v,hi,c-.03)],'Pierre du quai',.29)
        planche(pont,[(u,lo-.03,a+.26),(v,lo-.03,c+.26),(u,hi+.03,a+.26),(v,hi+.03,c+.26)],'Tuffeau patiné',.05)
p.draw('Vieux pont',0,0,0)

# --- Boats -----------------------------------------------------------------------------------------
group('19  •  Bateaux')
eau = Random(77)
habits = 'c9483a','3f6c93','e6dcc8','4f7a4d','d9a441','6b4a63','2f3e50','b98a5a','8fa9b8','e9e4da','7a3b3b','d07f4a'
peau = 'c1845a','a36643','ebad87','49342a'


def bateau(p, x, d, cap=0., z=0., **options):
    return Cadre(p,x,d,float(niveau(x,d))+z,cap,**options)


def amarre(p, x, o, cap=0., z=0.):
    """A berth at the quay, o metres from its edge."""
    x, d, a = QUAI.at(QUAI.ou(x),-o)
    return bateau(p,x,d,a+cap,z)


def carene(q, stations, m, pont_=None):
    """A hull lofted from the bow: (u, half beam, height of the keel, height of the rail)."""
    c = [[(u,b,o),(u,-b,o),(u,-.82*b,k),(u,.82*b,k)] for u,b,k,o in stations]
    for i,(r,s) in enumerate(zip(c,c[1:])):
        for j in (1,3) if pont_ else (0,1,3):
            q.face([s[j],s[(j+1)%4],r[(j+1)%4],r[j]],m)
        if pont_:
            (u,b,_,o), (v,e,_,h) = stations[i], stations[i+1]
            q.face([(v,.9*e,h-.05),(v,-.9*e,h-.05),(u,-.9*b,o-.05),(u,.9*b,o-.05)],pont_)
            for k in (-1,1):
                for f in ([(u,k*b,o),(u,k*.9*b,o),(v,k*.9*e,h),(v,k*e,h)],[(u,k*.9*b,o),(u,k*.9*b,o-.05),(v,k*.9*e,h-.05),(v,k*.9*e,h)]):
                    q.face(f if k < 0 else f[::-1],m)
    q.face(c[-1][::-1],m)


def assis(q, u, v, z, ton, k=1.):
    """Somebody sitting."""
    lathe(q,u,v,[(z,.034*k),(z+.1*k,.044*k),(z+.13*k,.02*k)],ton,6)
    lathe(q,u,v,[(z+.12*k,.016*k),(z+.15*k,.026*k),(z+.185*k,.012*k)],eau.choice(peau),6)


def parasol(q, u, v, z, ton, r=.42, h=.66):
    q.vertical(u,v,z,z+h,.013,'Bois',n=5)
    lathe(q,u,v,[(z+h-.16,r),(z+h-.12,r),(z+h+.04,.02)],ton,8,pi/8)


def table(q, u, v, z, chaises=4, phase=0., plein=.75):
    q.vertical(u,v,z,z+.13,.014,'Fonte',n=5)
    lathe(q,u,v,[(z+.13,.13),(z+.15,.13)],'Toile',10)
    for i in range(chaises):
        a = phase+tau*i/chaises
        f = Cadre(q,u+.24*cos(a),v+.24*sin(a),z,a-pi/2)
        f.block(0,0,.08,.1,.1,.014,'Bois')
        f.block(0,.05,.14,.1,.016,.12,'Bois')
        for k in (-.04,.04):
            f.vertical(k,0,0.,.08,.01,'Fonte',n=3)
        if eau.random() < plein:
            assis(f,0,0,.09,eau.choice(habits),1.15)


def guirlande(q, a, b, creux=.16, n=9, r=.028):
    """Bulbs on a wire."""
    avant = None
    for i in range(n+1):
        t = i/n
        v = [a[k]+(b[k]-a[k])*t for k in range(3)]
        v[2] -= 4*creux*t*(1-t)
        if avant:
            q.tube(avant,tuple(v),.006,'Fonte',n=3)
        avant = tuple(v)
        lathe(q,v[0],v[1],[(v[2]-.06,.007),(v[2]-.035,r),(v[2]-.005,.007)],'Verre de lanterne',6)


def restaurant(q, L=7., w=1.36):
    """A barge that has become a restaurant, with a terrace on its roof."""
    a = L/2
    plan = [(-a,-.2),(-a+.2,-.42),(-a+.7,-.5),(a-1.1,-.5),(a-.45,-.36),(a-.06,-.1),(a-.06,.1),(a-.45,.36),(a-1.1,.5),(-a+.7,.5),(-a+.2,.42),(-a,.2)]
    for z0,z1,k0,k1,m in ((-.3,.1,.93,.995,'27454b'),(.1,.17,1.02,1.02,'c4553c'),(.17,.3,.995,1.01,'27454b')):
        rings(q,[[(u*(1+(k-1)*.3),v*w*k,h) for u,v in plan] for h,k in ((z0,k0),(z1,k1))],m)
    q.face([(u*.985,v*w*.96,.306) for u,v in plan],'Planches')
    l, c = .66*L, -.02*L                                  # the saloon
    q.block(c,0,.56,l,.74*w,.52,'Enduit blanc')
    for t in (0.,pi):
        f, m = Cadre(q,c,0,0,t), 14
        for i in range(m):
            plat(f,((i+.5)/m-.5)*l,-.37*w-.008,.43,.74*l/m,.28,('honey','amber','honey','honey')[i%4])
        plat(f,0,-.37*w-.006,.34,.98*l,.05,'c4553c')
    for s in (-1,1):
        f = Cadre(q,c,0,0,s*pi/2)
        for u in (-.24,.24):
            plat(f,u,-l/2-.008,.4,.32,.32,'honey')
    q.block(c,0,.845,l+.3,.92*w,.05,'Planches')            # its roof is the terrace
    z = .872
    for s in (-1,1):
        n = 13
        for i in range(n+1):
            q.vertical(c-l/2-.1+(l+.2)*i/n,s*.44*w,z,z+.21,.01,'Enduit blanc',n=4)
        for h in (.11,.21):
            q.tube((c-l/2-.1,s*.44*w,z+h),(c+l/2+.1,s*.44*w,z+h),.011,'Enduit blanc',n=4)
    for i in range(5):
        u = c-l/2+.5+i*(l-1.)/4
        table(q,u,(-.1,.1)[i%2],z,4,.5*i,.8)
        if i in (0,2,4):
            parasol(q,u,(-.1,.1)[i%2],z,('Toile','c4553c','Toile')[i//2],.44,.62)
    m = [c-l/2-.06+i*(l+.12)/3 for i in range(4)]
    for u in m:
        for s in (-1,1):
            q.vertical(u,s*.44*w,z,z+.86,.016,'Bois',n=5)
    for s in (-1,1):
        for u,v in zip(m,m[1:]):
            guirlande(q,(u,s*.44*w,z+.85),(v,s*.44*w,z+.85),.12,8)
    for k,(u,v) in enumerate(zip(m,m[1:])):
        guirlande(q,(u,(-1)**k*-.44*w,z+.85),(v,(-1)**k*.44*w,z+.85),.14,9)
    q.block(-a+.86,0,.6,.72,.66*w,.6,'Enduit blanc')       # the old wheelhouse aft
    q.block(-a+.86,0,.92,.86,.8*w,.05,'c4553c')
    for t in range(4):
        plat(Cadre(q,-a+.86,0,0,t*pi/2),0,-(.36 if t%2 else .33*w)-.008,.62,.5,.2,'cool' if t%2 else 'honey')
    for v in (-.2,.2):                                    # tubs with bay trees on the foredeck
        lathe(q,a-1.02,v*w,[(.3,.09),(.44,.11)],'c4553c',8)
        lathe(q,a-1.02,v*w,[(.44,.03),(.52,.03),(.54,.12),(.66,.14),(.78,.05)],'Buis',8)
    q.vertical(a-.3,0,.3,.95,.014,'Enduit blanc',n=5)
    for i in range(3):
        assis(q,-a+.35+.3*i if i else a-.7,.12*(-1)**i,.31,eau.choice(habits),1.15)
    # fenders and the gangway to the quay
    for u in (-2.2,-.7,.9,2.2):
        lathe(q,u,.53*w,[(-.02,.05),(.1,.07),(.22,.05)],'Pneu',7)


def vedette(q, L=4.6):
    """The small white excursion boat with its flat awning."""
    carene(q,[(L/2,.04,.04,.4),(.44*L,.27,-.1,.36),(.33*L,.46,-.12,.31),(.12*L,.53,-.12,.28),(-.38*L,.52,-.12,.28),(-.5*L,.42,-.08,.31)],'Coque blanche','Planches')
    cote = [(.33*L,.462),(.12*L,.532),(-.38*L,.522),(-.5*L,.422)]
    for (a,b),(c,e) in zip(cote,cote[1:]):
        for k in (-1,1):
            f = [(c,k*(e+.004),.12),(a,k*(b+.004),.12),(a,k*(b+.004),.19),(c,k*(e+.004),.19)]
            q.face(f if k < 0 else f[::-1],'2f7a5c')
    q.block(.17*L,0,.47,.17*L,.72,.42,'Coque blanche')     # the cabin of the skipper
    for k in range(4):
        f = Cadre(q,.17*L,0,0,k*pi/2)
        for u in (-.17,.17):
            plat(f,u,-(.085*L if k%2 else .36)-.008,.47,.28,.17,'cool')
    q.block(-.07*L,0,.92,.72*L,1.02,.045,'Coque blanche')   # the awning over the benches
    q.block(-.07*L,0,.89,.74*L,1.06,.025,'2f7a5c')
    for u in (-.41*L,-.21*L,.02*L,.27*L):
        for k in (-1,1):
            q.vertical(u,k*.47,.26,.89,.014,'Acier',n=4)
    for i in range(7):
        u = -.4*L+.075*L*i
        for k in (-1,1):
            q.block(u,k*.24,.31,.09,.36,.03,'Planches')
            for v in (.14,.34):
                if eau.random() < .74:
                    assis(q,u,k*v,.33,eau.choice(habits),1.3)
    q.vertical(-.48*L,0,.28,.86,.012,'Acier',n=4)
    for i,ton in enumerate(('2b4a8b','f4f1ea','c8313a')):
        for f in ([(-.48*L-.12*i,-.004,.6),(-.48*L-.12*(i+1),-.004,.58),(-.48*L-.12*(i+1),-.004,.8),(-.48*L-.12*i,-.004,.82)],):
            q.face(f,ton)
            q.face(f[::-1],ton)
    assis(q,.36*L,.1,.29,'c9483a',1.3)
    assis(q,.39*L,-.1,.29,'e6dcc8',1.2)


def rames(q, tone, L=1.35, seul=False):
    """A rowing boat with a couple. The blades are in the water."""
    carene(q,[(L/2,.02,.03,.21),(.27*L,.16,-.04,.16),(-.1*L,.205,-.05,.14),(-.38*L,.18,-.04,.16),(-.5*L,.13,-.02,.18)],tone,'Planches')
    for u in (.1*L,-.28*L):
        q.block(u,0,.11,.09,.32,.02,'Bois')
    assis(q,.09*L,0,.12,'e6dcc8',1.35)
    if not seul:
        assis(q,-.29*L,0,.12,eau.choice(('c9483a','d9a441','8fa9b8')),1.3)
    for k in (-1,1):
        q.tube((.02*L,k*.06,.25),(-.16*L,k*.62,.02),.011,'Planches',n=4)
        q.tube((.09*L,k*.05,.24),(.02*L,k*.06,.25),.014,'c1845a',n=4)
        f = [(-.15*L,k*.58,.03),(-.19*L,k*.74,.0),(-.13*L,k*.75,.0),(-.1*L,k*.59,.03)]
        q.face(f,tone)
        q.face(f[::-1],tone)


def barque(q, tone, L=.95):
    """An open boat at its mooring."""
    carene(q,[(L/2,.02,.02,.17),(.25*L,.14,-.04,.13),(-.1*L,.18,-.04,.12),(-.4*L,.16,-.04,.13),(-.5*L,.12,-.02,.15)],tone,'Planches')
    for u in (.12*L,-.14*L,-.38*L):
        q.block(u,0,.1,.07,.28,.02,'Bois')


def croiseur(q, L=2.5):
    """A hire cruiser on holiday."""
    carene(q,[(L/2,.03,.04,.34),(.38*L,.24,-.08,.31),(.12*L,.34,-.1,.27),(-.38*L,.34,-.1,.26),(-.5*L,.29,-.06,.28)],'Coque blanche','Planches')
    q.block(-.02*L,0,.4,.5*L,.5,.3,'Coque blanche')
    for k in range(4):
        f = Cadre(q,-.02*L,0,0,k*pi/2)
        for u in ((-.38,0.,.38) if k%2 == 0 else (0.,)):
            plat(f,u,-(.25*L if k%2 else .25)-.008,.4,.3 if k%2 == 0 else .4,.13,'cool')
    q.block(-.04*L,0,.565,.54*L,.56,.03,'2f5f96')
    assis(q,-.12*L,.08,.58,'c9483a',1.25)
    assis(q,-.12*L,-.12,.58,'e6dcc8',1.25)
    assis(q,-.42*L,.0,.27,'3f6c93',1.3)
    assis(q,.36*L,.05,.28,'d9a441',1.25)


def cygne(q, g=1.):
    lathe(q,0,0,[(-.01,.03),(.02,.07),(.05,.075),(.08,.045),(.095,.01)],'Coque blanche',8)
    q.tube((-.03,0,.05),(-.13,0,.09),.04,'Coque blanche',tip=.008,n=6)
    q.tube((.05,0,.05),(.095,0,.12),.022,'Coque blanche',tip=.014,n=5)
    q.tube((.095,0,.12),(.08,0,.175),.014,'Coque blanche',tip=.012,n=5)
    q.tube((.075,0,.18),(.13,0,.17),.017,'Coque blanche',tip=.008,n=5)


p = city_parts()
(x,d,a,l,_,_), *petites = routes
vedette(bateau(p,x,d,a),l)
for (x,d,a,l,_,_),ton,seul in zip(petites,('c9483a','3f7fa8','e0a63c','5b9a6a'),(False,False,False,True)):
    rames(bateau(p,x,d,a,.01),ton,l,seul)
BARGE = 4.4
q = amarre(p,BARGE,.86)
restaurant(q)
planche(q,[(-1.52,.62,.86),(-1.08,.62,.86),(-1.52,1.05,.86),(-1.08,1.05,.86)],'Planches',.03)   # the gangway
for u in (-1.52,-1.08):
    q.tube((u,.6,1.06),(u,1.06,1.06),.011,'Enduit blanc',n=4)
croiseur(bateau(p,*sas(-1.5,-.12),CAP+pi,.01))
for i,(x,o) in enumerate(((-13.4,.4),(-12.1,.42),(-10.7,.38),(-1.4,.4),(9.9,.4),(11.2,.42))):
    barque(amarre(p,x,o,(.06,-.08,.1)[i%3]),('3f7fa8','c9483a','5b9a6a','f1e3c8')[i%4])
for i,(s,o,cap) in enumerate(((-12.6,.62,2.4),(-11.4,.66,2.2),(-9.2,.7,2.5))):
    x, d, a = PRES.at(PRES.near(s,-29.5)[1],o)
    barque(bateau(p,x,d,a+.2*(i-1)),('5b9a6a','f1e3c8','c9483a')[i])
for x,d in ((-3.6,-29.3),(-3.1,-28.7),(-2.5,-29.5),(-4.4,-28.6),(-11.6,-20.4),(-12.3,-21.),(-13.,-19.9)):
    cygne(bateau(p,x,d,eau.uniform(0.,tau),.01),1.2)
# The landing stage of the excursion boat.
q = amarre(p,-7.4,.62)
q.block(0,0,.1,3.,.78,.24,'Pierre du quai')
q.block(0,0,.235,3.02,.8,.03,'Planches')
for u in (-1.35,1.35):
    q.vertical(u,-.3,-1.2,.85,.04,'Bois brun',n=6)
planche(q,[(-.9,.1,.25),(-.5,.1,.25),(-.9,.72,.84),(-.5,.72,.84)],'Planches',.03)
p.draw('Bateaux',0,0,0)

# --- Leaves ------------------------------------------------------------------------------------------
crowns = Batch([foliage('Feuillage '+h,h) for h in
                ('2f4a2c','3f6235','56803b','749847','98ae50','4d7049','7f9f58','a6b768','c5c97b','38603c','5b8540','d8556a','edc04f','f1e3e0','a26bb0','8fae6a','b9cb86')])
twigs, wood = city_parts(), Random(3501)
tilleul, marronnier, frene, saule_, peuplier_ = (0,1,2,3), (0,1,10,3), (5,1,6,7), (15,6,7,16), (1,2,10,4)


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


def peuplier(x, d, z, h):
    """A Lombardy poplar."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.7*h),.02*h,'Bark',.006*h,6)
    n = 44
    for j in range(n):
        t, a = (j+.5)/n, 2.4*j
        w = .06*h*sin(pi*(.14+.8*t))**.8
        rameau(xyz(x+w*cos(a),d+w*sin(a),z+h*(.1+.83*t)),.088*h*(1.12-.6*t),.1*h,peuplier_,7,1.1)
    span.finish()


def saule(x, d, z, h):
    """A weeping willow over the water."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x+.05*h,d,z+.55*h),.05*h,'Bark',.028*h,7)
    for j in range(12):
        a, t = 2.4*j, (j+.5)/12
        w = .3*h*sqrt(t)
        c = x+w*cos(a), d+w*sin(a), z+h*(.92-.2*t)
        twigs.tube((x+.05*h,d,z+.52*h),c,.014*h,'Bark',.005*h,4)
        rameau(xyz(*c),.17*h,.13*h,saule_,7)
    for j in range(46):                                    # its hanging twigs
        a, t = 2.4*j, sqrt((j+.5)/46)
        r, top, low = .47*h*t, h*(.95-.27*t*t), h*wood.uniform(.1,.3)*(.4+.6*t)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        n = 6
        for i in range(n):
            s = i/n
            q = xyz(x,d,z)+out*(r+.07*h*sin(1.6*s))+up*(top+(low-top)*s)
            k = q+out*.012*h+up*((low-top)/n*1.12)+side*wood.uniform(-.02,.02)*h
            crowns.face([q,q.lerp(k,.5)-side*.026*h,k,q.lerp(k,.5)+side*.026*h],wood.choice(saule_[:3] if i > 2 else saule_[1:]))
    span.finish()


def planter(x, d, h, z=None, **look):
    """A tree where there is room for its crown."""
    if plots.fits(x,d,.42*h,.42*h):
        arbre(x,d,sol(x,d) if z is None else z,h,**look)
        plots.reserve(x,d,.5*h,.5*h)


def buisson(x, d, z, r, shade=tilleul):
    span = TreeSpan(x,d,z,crowns,twigs)
    for i in range(3):
        a = 2.1*i+x
        rameau(xyz(x+.45*r*cos(a),d+.45*r*sin(a),z+.45*r),.75*r,.7*r,shade,9,.62)
    span.finish()


def massif(x, d, z, r, tons=(11,12,13,14)):
    """A clump of summer flowers."""
    span = TreeSpan(x,d,z,crowns,twigs)
    rameau(xyz(x,d,z+.03),r,.07,(1,2),6)
    for i in range(8):
        a, t = 2.4*i, r*sqrt((i+.5)/8)
        rameau(xyz(x+t*cos(a),d+t*sin(a),z+.15),.15,.05,(wood.choice(tons),)*2,3,.9)
    span.finish()


def lierre(s, o, z, l, large=.5):
    """Greenery that hangs over the wall, l long."""
    x, d, a = REMPART.at(s,o)
    span = TreeSpan(x,d,z,crowns,twigs)
    u, n = xyz(cos(a),sin(a),0), xyz(sin(a),-cos(a),0)
    for i in range(round(34*l*large/.5)):
        k = wood.random()**1.4
        q = xyz(x,d,z)+u*wood.uniform(-.5,.5)*large*(1.2-.7*k)+up*(.12-l*k)+n*wood.uniform(.02,.09)
        r = wood.uniform(.07,.12)
        crowns.face([q,q+u*.55*r-up*.6*r+n*.02,q-up*1.35*r,q-u*.55*r-up*.6*r+n*.02],wood.choice(tilleul))
    span.finish()


# --- The garden below the wall ---------------------------------------------------------------------------
group('20  •  Le jardin et la parade')
p = city_parts()
x, d, a = REMPART.at(T(-4.7),-3.4)
q = Cadre(p,x,d,0.,a)                                      # the pond with its fountain
lathe(q,0,0,[(-.05,1.12),(.13,1.12),(.13,.98),(.02,.98)],'Tuffeau patiné',22,stretch=.62,caps=False)
lathe(q,0,0,[(.02,.99),(.09,.99)],'Bassin',22,stretch=.62)
lathe(q,0,0,[(.05,.16),(.24,.1),(.36,.09),(.42,.36),(.47,.38)],'Tuffeau',10)
lathe(q,0,0,[(.45,.33),(.475,.33)],'Bassin',10)
lathe(q,0,0,[(.46,.07),(.66,.05),(.7,.17),(.74,.18)],'Tuffeau',9)
lathe(q,0,0,[(.72,.03),(.82,.05),(.9,.01)],'Tuffeau',8)
for s0,s1 in ((-8.4,-6.4),(-3.,-1.),(1.1,3.1),(3.6,5.6),(6.1,8.1),(8.6,10.6),(11.1,13.1),(13.6,15.6)):   # beds with box hedges
    x, d, a = REMPART.at(.5*(T(s0)+T(s1)),-3.4)
    q, l = Cadre(p,x,d,0.,a), .5*(T(s1)-T(s0))
    for s in (-1,1):
        q.block(0,s*.42,.08,2*l,.11,.2,'Buis')
        q.block(s*(l-.055),0,.075,.11,.73,.19,'Buis')
        lathe(q,s*(l-.05),-.42,[(0.,.15),(.5,.02)],'Buis',7)
    q.block(0,0,.02,2*l-.22,.73,.1,'Terre')
    tons = (11,13) if int(s0+9)%2 else (12,14)
    for i in range(5):
        u, v = (i-2)*.36*l, (-.16,.16)[i%2]
        massif(*q.point(u,v)[:2],.05,.24,tons)


def banc(p, x, d, turn, z=None):
    q = Cadre(p,x,d,(sol(x,d) if z is None else z)+.015,turn)
    q.block(0,0,.09,.42,.13,.022,'Bois')
    q.block(0,.065,.165,.42,.02,.1,'Bois')
    for s in (-1,1):
        q.block(s*.16,0,.04,.03,.1,.08,'Fonte')
    for u in (-.1,.1):
        if eau.random() < .6:
            assis(q,u,-.01,.1,eau.choice(habits),1.2)


for x in (-7.6,-5.9,-3.3,2.2,4.6,7.1,9.6,12.1,14.6):
    x, d, a = REMPART.at(T(x),-1.55)
    banc(p,x,d,a)

p.draw('Jardin du rempart',0,0,0)

# --- The parade ----------------------------------------------------------------------------------------------
# The middle of the street, from behind the hill on the left to the right edge.
axe = []
for s in np.linspace(DEBUT,S1,34)[:-1]:
    a, b, lo, hi, _ = largeur(s)
    axe.append(entre(a,b,.5*(lo+hi)))
RUE = Ligne([*axe,*(REMPART.at(s,-6.075)[:2] for s in np.linspace(S0+.3,REMPART.long-1.,30))],5)
CHIFFRES = {'0':((0,.15),(0,.85),(.5,1),(1,.85),(1,.15),(.5,0),(0,.15)), '1':((.15,.75),(.6,1),(.6,0)), '2':((0,.8),(.45,1),(.95,.8),(0,0),(1,0)),
            '3':((0,.95),(.7,1),(.9,.75),(.4,.53),(.95,.3),(.6,0),(0,.06)), '4':((.72,0),(.72,1),(0,.3),(1,.3)), '5':((.95,1),(.1,1),(.05,.55),(.65,.6),(1,.3),(.6,0),(0,.05)),
            '6':((.85,1),(.15,.6),(0,.25),(.5,0),(1,.25),(.6,.55),(.1,.42)), '7':((0,1),(1,1),(.35,0)), '8':((.5,.54),(.05,.78),(.5,1),(.95,.78),(.5,.54),(0,.26),(.5,0),(1,.26),(.5,.54)),
            '9':((.2,0),(.85,.4),(1,.75),(.5,1),(0,.75),(.4,.45),(.9,.6))}


def numero(f, u, y, z, r, n):
    """A race number on a white disc."""
    f.face([(u+r*cos(tau*i/14),y,z+r*sin(tau*i/14)) for i in range(14)],'Enduit blanc')
    n = str(n)
    h, w = 1.15*r, .56*r
    for k,c in enumerate(n):
        x = u+(k-(len(n)-1)/2)*.8*r-w/2
        pts = [(x+a*w,z-h/2+b*h) for a,b in CHIFFRES[c]]
        for a,b in zip(pts,pts[1:]):
            trait(f,y-.004,a,b,.2*r,'Pneu')


def lofte(q, st, m):
    """A rounded body lofted from the tail: (u, half width, sill, shoulder, top)."""
    c = [[(u,-b,s),(u,-b,e),(u,-.72*b,h),(u,.72*b,h),(u,b,e),(u,b,s)] for u,b,s,e,h in st]
    for r,s in zip(c,c[1:]):
        for j in range(5):
            q.face([r[j],s[j],s[j+1],r[j+1]],m)
    q.face(c[0],m)
    q.face(c[-1][::-1],m)


def roue(q, u, v, r, jante='Acier'):
    """A wheel. v is its outer side."""
    s = 1 if v > 0 else -1
    q.tube((u,v-s*.075,r),(u,v,r),r,'Pneu',n=12)
    k = [(u+.64*r*cos(tau*i/12),v+s*.004,r+.64*r*sin(tau*i/12)) for i in range(12)]
    q.face(k if s < 0 else k[::-1],jante)
    k = [(u+.2*r*cos(tau*i/6),v+s*.009,r+.2*r*sin(tau*i/6)) for i in range(6)]
    q.face(k if s < 0 else k[::-1],'Pneu')


def pilote(q, u, v, z, ton, casque, salut=0):
    lathe(q,u,v,[(z,.052),(z+.12,.064),(z+.15,.03)],ton,6)
    lathe(q,u,v,[(z+.14,.024),(z+.185,.041),(z+.215,.034)],eau.choice(peau[:3]),6)
    lathe(q,u,v,[(z+.195,.044),(z+.228,.04),(z+.252,.012)],casque,6)
    if salut:
        q.tube((u,v+salut*.05,z+.12),(u-.02,v+salut*.12,z+.3),.015,ton,n=4)
        lathe(q,u-.02,v+salut*.12,[(z+.29,.012),(z+.32,.02),(z+.345,.008)],eau.choice(peau[:3]),5)


def torpedo(q, ton, n):
    """The twenties: an upright radiator, a strap over the bonnet, open to the sky."""
    lofte(q,[(-.62,.1,.17,.3,.33),(-.5,.17,.14,.34,.38),(-.02,.175,.13,.34,.38),(.04,.145,.13,.31,.355),(.5,.105,.14,.31,.355)],ton)
    q.block(.52,0,.255,.05,.21,.27,'Laiton')
    q.block(.548,0,.25,.01,.17,.22,'Fonte')
    q.face([(-.46,-.125,.386),(-.06,-.125,.386),(-.06,.125,.386),(-.46,.125,.386)],'Baie')
    plat(Cadre(q,-.02,0,0,pi/2),0,0.,.37,.27,.13,'cool')
    plat(Cadre(q,-.02,0,0,-pi/2),0,-.004,.37,.27,.13,'cool')
    q.block(.28,0,.36,.03,.17,.012,'Bois')
    for s in (-1,1):
        q.block(-.02,s*.2,.13,.4,.08,.022,ton)
        for u,r in ((.38,.118),(-.4,.118)):
            roue(q,u,s*.25,r)
            for i in range(4):                            # the wings over the wheels
                a, b = (radians(168.-37.*k) for k in (i,i+1))
                v = [(u+1.24*r*cos(k),r+1.24*r*sin(k)) for k in (a,b)]
                f = [(v[0][0],s*.25-.05,v[0][1]),(v[1][0],s*.25-.05,v[1][1]),(v[1][0],s*.25+.05,v[1][1]),(v[0][0],s*.25+.05,v[0][1])]
                q.face(f,ton)
                q.face(f[::-1],ton)
        q.tube((.5,s*.14,.36),(.56,s*.14,.36),.042,'Laiton',n=8)
    q.tube((.3,.185,.2),(-.6,.2,.18),.018,'Acier',n=5)
    q.tube((-.69,0,.28),(-.62,0,.28),.115,'Pneu',n=12)
    numero(Cadre(q,0,0,0,pi),.24,-.181,.25,.085,n)
    pilote(q,-.13,-.06,.29,'e6dcc8','8a5f41')
    pilote(q,-.15,.07,.29,'3f4a55','e6dcc8',1)
    pilote(q,-.37,.0,.31,'c9483a','2f3e50',(-1,1)[n%2])


def spider(q, ton, n):
    """The thirties: a long louvred bonnet between flowing wings."""
    lofte(q,[(-.68,.03,.17,.2,.22),(-.52,.125,.12,.27,.32),(-.2,.17,.1,.3,.35),(.05,.155,.1,.3,.35),(.42,.105,.11,.28,.32),(.61,.075,.13,.26,.29)],ton)
    q.block(.62,0,.21,.02,.12,.15,'Acier')
    for s in (-1,1):
        for u in (.4,-.4):
            lofte(Cadre(q,u,s*.2,0),[(-.23,.012,.1,.12,.135),(-.12,.05,.11,.2,.26),(.02,.056,.12,.22,.275),(.14,.046,.11,.17,.21),(.21,.014,.1,.12,.13)],ton)
            roue(q,u,s*.262,.105)
        q.tube((.5,s*.12,.3),(.57,s*.12,.3),.036,'Acier',n=8)
        for i in range(5):
            q.block(.12+.055*i,s*.142,.25,.02,.012,.07,'Fonte')
    q.face([(-.3,-.1,.356),(-.02,-.1,.356),(-.02,.1,.356),(-.3,.1,.356)],'Baie')
    plat(Cadre(q,0.,0,0,pi/2),0,0.,.345,.24,.08,'cool')
    plat(Cadre(q,0.,0,0,-pi/2),0,-.004,.345,.24,.08,'cool')
    numero(Cadre(q,0,0,0,pi),.12,-.176,.2,.082,n)
    pilote(q,-.13,.05,.25,'e9e4da','e6dcc8',1)
    pilote(q,-.13,-.06,.25,'3f6c93','c9483a')


def barquette(q, ton, n):
    """The fifties: wheels in the body and a fin behind the driver's head."""
    lofte(q,[(-.7,.09,.13,.2,.24),(-.54,.2,.08,.23,.29),(-.2,.222,.07,.23,.285),(.1,.217,.07,.22,.275),(.44,.205,.08,.21,.26),(.62,.14,.1,.17,.21),(.68,.05,.12,.15,.17)],ton)
    for s in (-1,1):
        for u,h in ((.42,.31),(-.42,.33)):
            lofte(Cadre(q,u,s*.15,0),[(-.2,.015,.2,.23,.24),(-.08,.05,.2,.27,h),(.06,.05,.2,.26,h-.005),(.19,.015,.18,.21,.22)],ton)
            roue(q,u,s*.232,.1)
        q.tube((.55,s*.12,.2),(.6,s*.12,.2),.034,'cool',n=8)
        v = [(-.17,.27),(-.2,.42),(-.34,.43),(-.66,.32),(-.68,.2)]
        f = [(a,s*.022,b) for a,b in v]
        q.face(f if s > 0 else f[::-1],ton)
    for (a,b),(c,e) in zip(v,v[1:]):
        q.face([(a,-.022,b),(a,.022,b),(c,.022,e),(c,-.022,e)][::-1],ton)
    q.face([(-.16,-.12,.291),(.04,-.12,.291),(.04,.12,.291),(-.16,.12,.291)],'Baie')
    lathe(q,.02,0,[(.27,.13),(.34,.11)],'cool',10,caps=False)
    q.block(.635,0,.145,.05,.1,.05,'Baie')
    numero(Cadre(q,0,0,0,pi),.02,-.228,.155,.078,n)
    pilote(q,-.07,.01,.21,'e9e4da','f4f1ea',1)


def berlinette(q, ton, n):
    """The sixties: a long nose, a low cabin and a stripe."""
    lofte(q,[(-.68,.15,.13,.24,.265),(-.52,.21,.08,.24,.29),(-.15,.222,.07,.23,.275),(.15,.217,.07,.22,.26),(.46,.2,.08,.19,.235),(.64,.13,.1,.15,.18),(.7,.05,.11,.13,.145)],ton)
    lofte(q,[(-.5,.12,.26,.285,.295),(-.26,.165,.25,.31,.385),(-.02,.165,.25,.31,.385),(.2,.14,.24,.26,.268)],'smoke')
    q.face([(-.27,-.12,.39),(-.01,-.12,.39),(-.01,.12,.39),(-.27,.12,.39)],ton)
    raie = 'Enduit blanc' if ton != 'f1efe6' else 'b8281f'
    for v in ([(-.27,.396),(-.01,.396)],[(.21,.262),(.46,.241),(.64,.187)],[(-.66,.273),(-.52,.297)]):
        for (a,b),(c,e) in zip(v,v[1:]):
            q.face([(a,-.045,b),(c,-.045,e),(c,.045,e),(a,.045,b)],raie)
    for s in (-1,1):
        for u in (.43,-.42):
            roue(q,u,s*.234,.1)
        q.tube((.56,s*.13,.17),(.62,s*.13,.17),.03,'cool',n=8)
    q.block(.655,0,.12,.05,.12,.045,'Baie')
    numero(Cadre(q,0,0,0,pi),.05,-.229,.155,.078,n)
    q.tube((-.1,.16,.3),(-.12,.33,.42),.016,'e9e4da',n=4)
    lathe(q,-.12,.33,[(.41,.012),(.44,.02),(.465,.008)],'ebad87',5)


VERT, BLEU, ROUGE, ARGENT = '2c6140','2f62a8','b8281f','c5ccd3'
cortege = ((-15.4,spider,BLEU,17),(-13.2,torpedo,VERT,10),(-11.2,torpedo,BLEU,15),(-9.3,torpedo,VERT,1),(-3.5,torpedo,BLEU,3),(-1.75,torpedo,VERT,8),(.05,spider,ROUGE,2),(1.85,spider,BLEU,32),(3.6,spider,ARGENT,21),
           (5.4,barquette,VERT,6),(7.15,barquette,ARGENT,20),(8.9,barquette,BLEU,35),(10.7,barquette,ROUGE,14),(12.5,berlinette,ROUGE,19),(14.3,berlinette,'f1efe6',5),(16.1,berlinette,BLEU,7),(17.9,berlinette,VERT,23),(19.8,berlinette,ROUGE,27),(21.8,berlinette,ARGENT,9))
p = city_parts()
for i,(x,genre,ton,n) in enumerate(cortege):
    x, d, a = RUE.at(RUE.ou(x),(-.12,.1,.02)[i%3])
    genre(Cadre(p,x,d,.012,a+pi,1.06),ton,n)
p.draw('Parade • voitures',0,0,0)


def musicien(q, ton, instrument, k=1.):
    """A bandsman in uniform who walks along +u."""
    for s in (-1,1):
        q.tube((s*.045*k,s*.022,0.),(0.,s*.018,.16*k),.022,'f1eee4',n=4)
    lathe(q,0,0,[(.14*k,.052),(.27*k,.06),(.3*k,.03)],ton,6)
    lathe(q,0,0,[(.29*k,.022),(.325*k,.037),(.355*k,.03)],eau.choice(peau[:3]),6)
    lathe(q,0,0,[(.34*k,.042),(.385*k,.042),(.39*k,.02)],'b8281f',6)
    if instrument == 'trompette':
        q.tube((.04,.0,.3*k),(.17,.0,.31*k),.01,'Laiton',.034,6)
    elif instrument == 'trombone':
        q.tube((.03,.03,.29*k),(.27,.03,.26*k),.012,'Laiton',n=5)
        q.tube((.05,-.02,.3*k),(.16,-.02,.33*k),.012,'Laiton',.045,6)
    elif instrument == 'tuba':
        q.tube((.05,.05,.17*k),(.03,.06,.42*k),.03,'Laiton',.1,8)
        q.tube((.07,-.03,.2*k),(.07,.09,.22*k),.03,'Laiton',n=6)
    elif instrument == 'caisse':
        q.tube((.12,-.06,.23*k),(.12,.08,.23*k),.105,'f1eee4',n=12)
        for v in (-.06,.065):
            q.tube((.12,v,.23*k),(.12,v+.02,.23*k),.112,'b8281f',n=12)
    elif instrument == 'tambour':
        lathe(q,.1,0,[(.15*k,.055),(.22*k,.055)],'f1eee4',9)
        lathe(q,.1,0,[(.21*k,.06),(.235*k,.06)],'b8281f',9)
    else:                                                  # the drum major
        q.tube((.05,.07,.27*k),(.1,.1,.52*k),.01,'Laiton',n=5)
        lathe(q,.1,.1,[(.5*k,.01),(.535*k,.03),(.57*k,.008)],'Laiton',6)


p = city_parts()
fanfare = [('canne',)]+[('trompette',)*4,('trombone','trompette','trompette','trombone'),('tambour','tambour','tambour','tambour'),('tuba','caisse','caisse','tuba'),('tuba',)*4]
for i,ligne in enumerate(fanfare):
    for j,instrument in enumerate(ligne):
        x, d, a = RUE.at(RUE.ou(-7.4+.46*i),(j-(len(ligne)-1)/2)*.36)
        musicien(Cadre(p,x,d,.012,a+pi),'2a4480' if i else 'b8281f',instrument,1.12 if i else 1.25)
p.draw('Parade • fanfare',0,0,0)

# Barriers, spectators with little flags, bunting from mast to mast.
r = Random(9)
p = city_parts()
for x0,x1,o in ((-8.6,20.5,-4.86),(-8.6,20.5,-7.3)):
    s = T(x0)
    while s < T(x1):
        if abs(s-ESCALIER) > .9 or o < -6.:
            x, d, a = REMPART.at(s,o)
            q = Cadre(p,x,d,0.,a)
            for u in (-.56,.56):
                q.vertical(u,0,0.,.25,.012,'Acier',n=4)
            for z in (.09,.25):
                q.tube((-.56,0,z),(.56,0,z),.01,'Acier',n=3)
            for i in range(6):
                q.vertical(-.4+.16*i,0,.09,.25,.006,'Acier',n=3)
        s += 1.22
fanions = 'b8281f','f4f1ea','2b4a8b','e0b040','2c6140'
public = []
for o,n in ((-4.62,56),(-7.54,58),(-7.86,30)):
    for i in range(n):
        x = -8.8+29.6*(i+r.uniform(.2,.8))/n
        if o > -5. and abs(T(x)-ESCALIER) < .7:
            continue
        x, d, _ = REMPART.at(T(x),o+r.uniform(-.1,.1))
        public.append((x,d,.012,r.choice((1,2,2,3))))
        if r.random() < .5:                                # a hand with a paper flag
            u, z, ton = x+r.uniform(-.1,.1), r.uniform(.36,.42), r.choice(fanions)
            p.vertical(u,d,.2,z+.12,.007,'e6dcc8',n=3)
            f = [(u,d,z),(u+.13,d,z),(u+.13,d,z+.09),(u,d,z+.09)]
            p.face(f,ton)
            p.face(f[::-1],ton)
mats = []
for i,x in enumerate((-8.7,-4.9,-1.1,2.7,6.5,10.3,14.1,17.9,21.6)):
    pair = []
    for o,h in ((-8.05,1.5),(-4.5,1.5)):
        x_, d, _ = REMPART.at(T(x)+(1.9 if o > -5. else 0.),o)
        p.vertical(x_,d,0.,h+(.55 if o < -5. else 0.),.022,'Enduit blanc',.014,6)
        pair.append((x_,d,h))
    mats.append(pair)
zigzag = [q for pair in mats for q in pair]
for a,b in zip(zigzag,zigzag[1:]):
    n, avant = 13, None
    for i in range(n+1):
        t = i/n
        v = [a[k]+(b[k]-a[k])*t for k in range(3)]
        v[2] -= .9*t*(1-t)
        if avant:
            p.tube(avant,tuple(v),.005,'Enduit blanc',n=3)
            m = entre(avant,v,.5)
            f = [tuple(avant),(m[0],m[1],m[2]-.17),tuple(v)]
            p.face(f,fanions[i%5])
            p.face(f[::-1],fanions[i%5])
        avant = tuple(v)
p.draw('Parade • barrières et fanions',0,0,0)
strollers('Parade • spectateurs',1,public,habits,.34)
pavillons = (('2b4a8b','f4f1ea','c8313a'),True),(('2c6140','f4f1ea','c8313a'),True),(('2b4a8b','f4f1ea','c8313a'),True),(('2a2a2c','c8313a','e0b040'),False),(('2b4a8b','f4f1ea','c8313a'),True)
for (pair,(tons,debout)) in zip(mats[::2],pavillons):
    (x,d,h) = pair[0]
    tricolour('Drapeau',x,d,h+.52,.66,tons,.25,vertical=debout)

# --- Trees -----------------------------------------------------------------------------------------------------
group('21  •  Arbres')
for i,(s,look) in enumerate(((58.,frene),(62.,tilleul),(66.5,tilleul),(77.5,tilleul),(80.4,frene),(83.3,tilleul),(86.2,tilleul),(89.1,frene),(92.,tilleul))):   # limes along the bend
    x, d, _ = QUAI.at(s,.62)
    arbre(x,d,val(d)+.0,1.75+.12*(i%3),1.05,look,14)
for x in (15.05,23.3):
    x, d, _ = REMPART.at(T(x),-8.02)
    arbre(x,d,0.,1.6,1.05,tilleul,13)
reverberes = [REMPART.at(T(x),o)[:2] for x,o in ((-12.2,1.8),(-8.9,1.9),(-5.2,1.8),(1.6,4.4),(5.9,4.4),(10.4,4.5),(14.6,4.4),(19.4,4.4))]
for x,d in reverberes:
    plots.reserve(x,d,1.7,1.7,0.,fixed=True)
# The square before the cathedral, the walk on the wall and the yards behind it.
for x,d,h,look in ((-13.7,9.4,1.75,tilleul),(-12.5,7.9,1.6,tilleul),(-14.,12.4,1.9,marronnier),(-12.6,14.4,1.8,tilleul),(-10.6,15.4,1.7,frene),(-9.,16.4,1.6,tilleul)):
    planter(x,d,h,shade=look,sprigs=14)
for x,h in ((-9.7,1.45),(-8.3,1.35),(-3.75,1.2)):
    x, d, _ = REMPART.at(T(x),2.5)
    planter(x,d,h,shade=tilleul,sprigs=13,large=1.1)
for i in range(120):
    s, o = wood.uniform(T(-13.),T(27.)), wood.uniform(3.9,14.6)
    x, d, _ = REMPART.at(s,o)
    planter(x,d,wood.uniform(1.05,1.5),shade=(tilleul,marronnier,frene)[i%3],sprigs=11)
for i in range(46):                                        # the green slope behind the cathedral
    s, o = wood.uniform(fond_(40.),COIN-1.), wood.uniform(2.4,6.6)
    x, d, _ = REMPART.at(s,o)
    planter(x,d,wood.uniform(1.4,2.),shade=(tilleul,frene,marronnier)[i%3],sprigs=12)
for i in range(30):
    s = T(-14.6)+(T(27.)-T(-14.6))*(i+wood.uniform(.1,.9))/30
    x, d, _ = REMPART.at(s,1.05)
    if abs(s-ESCALIER) > .8:
        buisson(x,d,sol(x,d)-.03,wood.uniform(.16,.27),(tilleul,frene,marronnier)[i%3])
for x,l in ((-13.5,1.),(-10.6,1.5),(-7.1,.9),(-3.7,1.3),(3.3,1.7),(6.9,1.),(10.6,1.4),(14.,.9),(17.2,1.5)):
    lierre(T(x),-.07,MUR+.06,l,.62)
for i,things in ((1,((0.,.1,.95),)),(3,((-.3,.2,.6),(.35,.1,.7))),(6,((-.35,.25,.75),)),(8,((.1,.1,1.),)),(10,((-.2,.2,.7),(.4,0.,.55)))):   # small gardens on the towers
    x, d, a = pied_tour(i)
    for u,v,h in things:
        arbre(x+u,d+v,tours[i][0]-.15,h,1.15,tilleul,9)
# The island and our own bank.
for x,d,h in ((7.5,-33.,4.3),(9.4,-33.9,5.),(11.2,-34.9,5.5),(13.,-36.,5.1),(14.8,-37.1,4.6)):
    peuplier(x,d,float(ile(x,d)),h)
saule(1.2,-32.7,float(ile(1.2,-32.7)),1.75)
bord_ = lambda x,o: PRES.at(PRES.ou(x),o)[:2]
for x,h in ((-20.6,5.4),(-18.5,6.2),(-16.4,5.8),(-14.2,6.4),(-12.1,5.7)):
    x, d = bord_(x,-1.7)
    peuplier(x,d,berge(x,d),h)
for x,o,h in ((-7.3,-.9,2.4),(-9.6,-1.2,2.1)):
    x, d = bord_(x,o)
    saule(x,d,berge(x,d),h)
for x,o,r in ((-5.9,-.5,.2),(-4.9,-.55,.24),(-1.6,-.6,.22),(-10.8,-.7,.3),(-13.2,-.7,.26),(-15.4,-.8,.3),(-17.6,-.7,.26),(-19.6,-.8,.3),(12.4,-.9,.3),(14.4,-1.,.34),(17.,-1.,.3)):
    x, d = bord_(x,o)
    buisson(x,d,berge(x,d)-.04,r,(saule_,tilleul,frene)[int(3*wood.random())])
for x,o in ((-5.4,-.45),(-3.9,-.4),(-2.6,-.42),(-8.6,-.45),(-11.9,-.5),(-16.6,-.5),(13.4,-.6)):   # yellow flags at the water's edge
    x, d = bord_(x,o)
    massif(x,d,berge(x,d)-.03,.2,(12,12,8))
for u,v in ((-1.1,-.75),(-.6,-.8),(.55,-.8),(1.05,-.7),(1.4,.2),(-1.45,.1)):   # the garden of the lock-keeper
    c, s = cos(radians(-12.)), sin(radians(-12.))
    x, d = GARDE[0]+u*c-v*s, GARDE[1]+u*s+v*c
    massif(x,d,float(ile(x,d)),.17)

# --- Our own bank: picnics, anglers, cyclists ----------------------------------------------------------------------
group('22  •  Sur l’herbe')
p = city_parts()


def pique_nique(p, x, d, turn, tons, n):
    """A checked cloth with a basket and people round it."""
    q = Cadre(p,x,d,berge(x,d),turn)
    a, b = .98, .72
    for i in range(6):
        for j in range(4):
            q.block((i-2.5)*a/6,(j-1.5)*b/4,.022,a/6,b/4,.012,tons[(i+j)%2])
    lathe(q,.16,.1,[(.03,.09),(.13,.11),(.135,.02)],'Planches',8)
    q.tube((.05,.1,.13),(.27,.1,.13),.012,'Bois',n=4)
    lathe(q,-.12,.04,[(.03,.022),(.12,.022),(.15,.009),(.18,.009)],'2c6140',6)
    lathe(q,-.02,-.14,[(.03,.075),(.04,.08)],'Enduit blanc',10)
    lathe(q,-.02,-.14,[(.04,.045),(.075,.05),(.09,.02)],'Bois ocre',8)
    for i in range(n):
        t = tau*(i+.3)/n
        u, v = .64*cos(t), .5*sin(t)
        assis(q,u,v,.02,eau.choice(habits),1.45)
        q.tube((u*.93,v*.93,.05),(u*.55,v*.55,.045),.032,eau.choice(('293445','594236','4a595f')),n=5)


for i,(x,o,turn,n) in enumerate(((-6.6,-5.8,.5,4),(-2.9,-6.2,-.2,5),(.9,-6.6,.3,3),(-4.7,-9.9,.1,4),(3.4,-9.4,-.4,4),(-10.4,-6.4,-.3,4),(-14.6,-6.2,.4,5),(-18.4,-5.8,0.,3),(7.4,-5.6,.2,4),(-.9,-11.4,.6,4))):
    x, d = bord_(x,o)
    pique_nique(p,x,d,turn,(('b8281f','f4f1ea'),('2f62a8','f4f1ea'),('2c6140','f4f1ea'),('d9a441','f4f1ea'))[i%4],n)


def velo(p, x, d, z, turn, ton, cadre):
    """Somebody on a bicycle, heading along +u."""
    q = Cadre(p,x,d,z,turn)
    for u in (-.2,.2):
        k = [(u+.125*cos(tau*i/12),0.,.13+.125*sin(tau*i/12)) for i in range(12)]
        for a,b in zip(k,k[1:]+k[:1]):
            q.tube(a,b,.011,'Pneu',n=3)
    for a,b in (((-.2,0,.13),(-.06,0,.13)),((-.06,0,.13),(-.1,0,.32)),((-.06,0,.13),(.14,0,.3)),((-.1,0,.3),(.14,0,.3)),((.2,0,.13),(.13,0,.36)),((-.2,0,.13),(-.1,0,.3))):
        q.tube(a,b,.012,cadre,n=4)
    q.tube((-.1,.03,.35),(.01,.04,.24),.026,'293445',n=5)
    q.tube((.01,.04,.24),(-.04,.04,.09),.02,'293445',n=5)
    q.tube((-.1,-.03,.35),(.04,-.04,.29),.026,'293445',n=5)
    q.tube((-.11,0,.34),(-.02,0,.52),.05,ton,.045,6)
    q.tube((-.01,0,.49),(.12,0,.39),.016,ton,n=4)
    lathe(q,.02,0,[(.52,.02),(.565,.038),(.6,.026)],eau.choice(peau[:3]),6)
    lathe(q,.02,0,[(.585,.041),(.62,.026)],cadre,6)


for x,sens,ton,cadre in ((-4.6,0.,'d9a441','b8281f'),(-3.9,0.,'e6dcc8','2f62a8'),(.7,pi,'c9483a','2c6140'),(-13.4,pi,'3f6c93','b8281f')):
    x, d, a = PRES.at(PRES.ou(x),-2.9)
    velo(p,x,d,berge(x,d)+.02,a+sens,ton,cadre)
for x,o,t in ((-8.2,-.62,.2),(-3.3,-.66,-.1),(-2.2,-.64,.1),(-12.8,-.66,.1)):   # anglers on their stools
    x, d, a = PRES.at(PRES.ou(x),o)
    q = Cadre(p,x,d,berge(x,d),a+t)
    q.block(0,0,.06,.13,.11,.12,'Bois')
    assis(q,0,0,.12,eau.choice(('4f7a4d','3f6c93','b98a5a')),1.4)
    lathe(q,0,0,[(.355,.075),(.365,.075),(.42,.03)],'d8c08a',8)
    q.tube((.03,.05,.24),(.12,1.25,.52),.01,'Bois',.004,4)
    lathe(q,.2,-.04,[(0.,.05),(.1,.06)],'3f6c93',7)
for x,o,turn in ((-7.9,-3.6,0.),(1.6,-3.7,0.),(5.1,-3.7,0.),(-15.7,-3.6,0.)):
    x, d, a = PRES.at(PRES.ou(x),o)
    banc(p,x,d,a+pi+turn,berge(x,d))
p.draw('Pique-niques et pêcheurs',0,0,0)
p = city_parts()                                           # café tables beside the cathedral
for i,(x,o) in enumerate(((-7.9,3.6),(-6.9,3.1),(-5.9,2.7),(-6.3,3.9))):
    x, d, _ = REMPART.at(T(x),o)
    table(p,x,d,sol(x,d),4,.6*i,.8)
    if i < 3:
        parasol(p,x,d,sol(x,d),('c4553c','Toile','c4553c')[i])
x, d, a = pied_tour(6)
table(p,x+.25,d-.1,tours[6][0]-.14,4,.3,.9)
parasol(p,x+.25,d-.1,tours[6][0]-.14,'Toile')
p.draw('Terrasses',0,0,0)

# --- People and lights ---------------------------------------------------------------------------------------------------
group('23  •  Passants et lumières')
r = Random(12)


def gens(points, z=sol, nombre=(1,2,2,3), dessus=.012):
    return [(x,d,float(z(x,d))+dessus,r.choice(nombre)) for x,d in points]


le_long = lambda ligne, a, b, o, n, e=.18: [ligne.at(a+(b-a)*(i+r.uniform(.1,.9))/n,o+r.uniform(-e,e))[:2] for i in range(n)]
marche = [(*REMPART.at(ESCALIER+u,v)[:2],seuil*(int((v-bas_)/(haut_-bas_)*17)+1)/17+.005,k) for u,v,k in ((-.25,-2.9,2),(.22,-2.,1),(-.2,-1.35,2),(.1,-.3,2))]
strollers('Cité • passants',2,marche+gens(le_long(REMPART,T(-14.),T(27.),.4,26,.06))+gens(le_long(REMPART,T(1.4),T(26.),4.45,16,.2))
          +gens([(-7.2,6.5),(-5.8,6.3),(-8.8,6.5),(-10.4,7.2),(-10.9,8.8),(-9.7,6.4),(-12.2,9.7),(-11.6,11.4),(-4.6,6.6),(-6.4,5.9)],nombre=(2,2,3)),habits,.34)
strollers('Jardin • promeneurs',3,gens(le_long(REMPART,T(-8.),T(17.),-2.1,20),nombre=(1,2,2))+gens(le_long(REMPART,T(-14.),T(20.),-.5,16,.15),nombre=(1,2,2)),habits,.34)
bord = []
for s in np.linspace(46.,S1-1.,34):
    a, b, lo, hi, w = largeur(s)
    for f in (lo*w-.3,hi*w+.3):
        if r.random() < .75:
            bord.append(entre(a,b,f/w))
strollers('Quai • promeneurs',4,gens(bord,lambda x,d: val(d),(1,2,2,3)),habits,.34)
strollers('Rive • promeneurs',5,gens([bord_(x,-2.9+r.uniform(-.15,.15)) for x in (-19.,-15.2,-11.4,-9.,-6.2,-1.7,2.4,4.2,9.4,13.)],lambda x,d: berge(x,d)+.01,(2,2,3,1))
          +gens([sas(u,v) for u,v in ((-3.2,-1.5),(-.4,-1.45),(2.4,-1.5),(-2.4,1.4),(1.2,1.5))],lambda x,d: PLATE,(1,2,2)),habits,.35)
x, d, _ = pont.point(0.,0.)
strollers('Vieux pont • passants',6,[(*pont.point(u,v)[:2],dos_dane(u)+.01,k) for u,v,k in ((5.,-.45,2),(3.4,.3,2),(1.6,-.4,3),(.2,.3,1),(-1.4,-.4,2))],habits,.34)


def lanterne(p, x, d, z, w=1., h=.66):
    p.vertical(x,d,z,z+h,.018,'Fonte',.011,6)
    p.vertical(x,d,z,z+.07,.036,'Fonte',.02,6)
    lathe(p,x,d,[(z+h,.02),(z+h+.1,.05),(z+h+.115,.05)],'Verre de lanterne',6)
    lathe(p,x,d,[(z+h+.115,.06),(z+h+.165,.006)],'Fonte',6)
    feu('Lanterne',x,d,z+h+.34,30.*w)


p = city_parts()
for x in (-6.8,-3.,.8,4.6,8.4,12.2,16.,19.8):
    x, d, _ = REMPART.at(T(x),-8.12)
    lanterne(p,x,d,0.,1.,.9)
for s in (52.,61.,71.,79.,87.6):
    x, d, _ = QUAI.at(s,.45)
    lanterne(p,x,d,val(d),1.1,.8)
for u in (4.9,.9,-3.):
    x, d, _ = pont.point(u,BORD-.05)
    lanterne(p,x,d,dos_dane(u)+.3,.8,.5)
for x in (-7.,-3.5,3.5,7.,10.4,13.8):
    x, d, _ = REMPART.at(T(x),-1.3)
    lanterne(p,x,d,0.,.7)
for x,d in reverberes:
    lanterne(p,x,d,sol(x,d),.9)
for u,v in ((-3.3,1.9),(1.8,1.9),(-3.6,-1.9),(2.2,-1.9)):
    lanterne(p,*sas(u,v),PLATE,.8)
p.draw('Lanternes',0,0,0)
for i,(s0,s1) in enumerate(COURTINES):                     # floodlights at the foot of the Roman wall
    x, d, _ = REMPART.at(.5*(s0+s1),-1.35)
    u, v, _ = REMPART.at(.5*(s0+s1),0.)
    feu('Enceinte • projecteur',x,d,.35,34.,.35,'ffc489',(u,v,1.9))
for u,v,z,w,(a,b,c) in ((-6.6,-.9,.3,40.,(-4.7,-.2,2.2)),(-3.9,-3.4,.3,34.,(-3.6,-1.2,1.4)),(-1.9,-4.4,.4,40.,(-.4,-3.1,4.)),(1.2,-5.2,.4,40.,(.4,-3.,4.4)),(3.2,-4.6,.6,46.,(2.6,-1.2,3.)),(6.8,-3.2,.6,46.,(4.4,-.8,3.))):
    feu('Cathédrale • projecteur',*saint_julien.point(u,v,z),w,.3,'ffd9ac',saint_julien.point(a,b,c))
q = amarre(city_parts(),BARGE,.86)
for u in (-1.5,1.3):
    feu('Restaurant • lampions',*q.point(u,-.1,1.62),20.,.3,'ffc070')
twigs.draw('Crown clusters • Rameaux',0,0,0)
crowns.flush('Crown clusters')['breeze'] = .34

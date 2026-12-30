"""Amiens. The hortillonnages, market gardens afloat in the Somme, below the cathedral of Notre-Dame on a mild day in early September.

The camera looks south-west (235 degrees) from the gardens, so the evening sun stands on the right. One unit is about eleven metres for
the cathedral, five for the houses of Saint-Leu and the park, and two for the gardens in front. From left to right: the Tour Perret by the
station, the cathedral with its choir nearest to us on the left and the unequal west towers behind on the right, the town's belfry, the
church of Saint-Leu, the citadel beyond the river.
Moved: the Tour Perret, the belfry and the citadel stand nearer the middle than they should, and the citadel is drawn small. The Somme runs
away on the right along a course of its own, below an invented bridge, and the canals are wider than the real ones, so that they show from
here. The café on the island, the market stalls, the villages and the wind farms are invented too.
Drawn from memory: the bearing of the cathedral's axis, the towers, the houses, the plan of the islands and the edge of the plateau.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from hillside import Batch, TreeSpan, aim_camera, color, focus, foliage, key, moments

pente, cible = 16., 4.7
angle = radians(pente)
aim_camera(xyz(0.,-focus*cos(angle),cible+focus*sin(angle)),pente,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,cible))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import archivolt, lathe, rings, strollers, tricolour

plots, sort = Plots(), Random(80)
EAU, JARDIN, QUAI_H, HAUT = -.55, -.1, .25, 1.1            # the water, the gardens, the quay and the square round the cathedral
PEINT = 72.                                              # from here on the distance is painted, and all modelled ground ends


def feu(name, x, d, z, watt, size=.08, ton='ffc47c', vers=None):
    """A light that the water does not mirror as a white blot."""
    foyer = lamp(name,xyz(x,d,z),watt,size,ton,vers and xyz(*vers))
    foyer.visible_glossy = False


# --- Materials ---------------------------------------------------------------------------
for name,tone,shade in (
        ('Enduit crème','f3e4c6','d8c199'), ('Enduit blanc','f7f1e4','dccfbc'), ('Enduit gris','d9d2c5','b5ab9d'), ('Pavé','b3a596','8c8175'),
        ('Pavé clair','cbbda6','a99a83'), ('Herbe','7f9c48','567437'), ('Pré','93aa58','6d8840'), ('Allée','c9b68d','a48f68'), ('Terre','6e543d','4b3828'),
        ('Terre fraîche','5b4433','3d2d22'), ('Béton','dcd3c3','b7ab99'), ('Toile de jute','c2a676','9a7f54')):
    surface(name,tone,.82,texture=(shade,(2.4,2.6,2.9),.014))
for name,tone,shade in (('Craie','f1e5cd','d4c3a2'), ('Craie patinée','dccfb5','b8a684'), ('Pierre du quai','bdb09a','938570'), ('Grès','a79a8b','7f7367')):
    city_bond(surface(name,tone,.82,texture=(shade,(2.6,2.8,3.1),.013)),True)
for name,tone,shade in (('Ardoise','566379','3a455a'), ('Ardoise bleue','617290','43526c'), ('Ardoise claire','74829a','55627a'), ('Ardoise sombre','495467','333d4e')):
    city_bond(surface(name,tone,.56,texture=(shade,(1.4,1.6,2.3),.013)),course=.07)
surface('Couverture','7f8a9b',.5,.12,texture=('616c7e',(1.2,1.4,2.),.012))       # the high roof of the cathedral, slate paled by lead
for name,tone,shade in (('Brique','b0573f','83392a'), ('Brique rose','c2735a','95503d'), ('Brique sombre','8f4635','64301f')):
    city_bond(surface(name,tone,.82,texture=(shade,(2.2,2.4,2.8),.013)))
city_pantiles('Tuile rouge','bf553d','93392a',rib=.1)
city_pantiles('Tuile brune','8f4f3c','6a392e',rib=.1)
# The painted boards of Saint-Leu, grooved from side to side.
for name,tone,shade in (('Bois jaune','eec04d','d0982f'), ('Bois bleu','4f86b0','376488'), ('Bois rouge','b93d31','8c2a23'), ('Bois vert','5c8a62','416847'), ('Bois blanc','f3ede0','d6ccba'),
                        ('Bois ocre','d88f42','b26c2a'), ('Bois turquoise','6fb0a8','4e8a83'), ('Bois rose','dd9a90','bd766c'), ('Bois crème','f1dfb4','d5bd89'), ('Bois lie-de-vin','7c3440','58222c')):
    surface(name,tone,.66,texture=(shade,(1.4,1.5,17.),.012))
for name,tone,shade in (('Colombage','5a4030','3b291f'), ('Bois','8d6546','5f412b'), ('Planche','a98a66','7b6146'), ('Planche grise','9a8c79','6b5f50'), ('Pieu','7a6653','4f4135'),
                        ('Goudronné','3d3531','241f1d'), ('Coque noire','2d2a2a','191818'), ('Fond de barque','6b563f','483929'), ('Cageot','c79d63','9a7341')):
    surface(name,tone,.7,texture=(shade,(3.1,3.3,2.2),.008))
for name,tone,rough,metal in (('Plomb','8b97a6',.42,.35), ('Fonte','3c4549',.45,.3), ('Acier','c3cacf',.4,.35), ('Or','e6b553',.3,.65), ('Toile','fbf4e2',.75,0.), ('Paille','e8cf8c',.85,0.),
                              ('Peinture blanche','f5f1e6',.45,0.), ('Plat-bord','a88b66',.6,0.), ('Zinc clair','aab6bf',.4,.4)):
    surface(name,tone,rough,metal)
surface('Baie','2c2829',.8)
surface('Verre de lanterne','ffd795',.3,glow=2.4)
for name,tone,forces in (('Vitrail','4b5a70',dict(night=1.05,dusk=.7,evening=.22,dawn=.2)), ('Rosace','6a5f86',dict(night=1.5,dusk=.9,evening=.3,dawn=.25))):
    shader = surface(name,tone,.22,.2,glow=.3).node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value = color('ffb464')
    for frame,phase in moments:                              # church windows, dark by day
        key(shader.inputs['Emission Strength'],'default_value',forces.get(phase,.02),frame)
ardoises = 'Ardoise','Ardoise bleue','Ardoise sombre','Ardoise','Ardoise claire'
vitres = 'cool','cool','smoke','curtain','cool','honey','smoke','amber','cool','cool'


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
    """A smooth line through points (x, d). Offsets to its left are positive."""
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

    def ramener(self, o0):
        """Pull points that lie less than o0 to the left of the line back to that distance."""
        def f(x, d):
            o, s = self.near(x,d)
            a, b = (np.interp(s,.5*(self.s[1:]+self.s[:-1]),self.e[:,k]) for k in (0,1))
            n = np.hypot(a,b)
            return np.where(o < o0,np.interp(s,self.s,self.p[:,0])-o0*b/n,x), np.where(o < o0,np.interp(s,self.s,self.p[:,1])+o0*a/n,d)
        return f

    def ou(self, x):
        """How far along the line it passes x, in the part before us."""
        i = np.nonzero(self.p[:,1] < 6.)[0]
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


def trait(f, y, a, b, e, m):
    """A flat bar on the wall, from a to b in (u, z)."""
    k = .5*e/hypot(b[0]-a[0],b[1]-a[1])
    n = -(b[1]-a[1])*k, (b[0]-a[0])*k
    f.face([(a[0]-n[0],y,a[1]-n[1]),(b[0]-n[0],y,b[1]-n[1]),(b[0]+n[0],y,b[1]+n[1]),(a[0]+n[0],y,a[1]+n[1])],m)


def pinacle(f, u, v, z, w, h, m='Craie patinée'):
    """A square shaft with a tall pyramid."""
    lathe(f,u,v,[(z,.7*w),(z+.34*h,.7*w)],m,4,pi/4)
    lathe(f,u,v,[(z+.34*h,.92*w),(z+.4*h,.86*w),(z+h,.02)],m,4,pi/4)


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


_d = np.linspace(-120.,130.,900)
_portee = np.array([bd.Lens().reach(float(d)) for d in _d])
vue = lambda x, d, mas=3.: np.abs(x) < np.interp(d,_d,_portee)+mas


def terrain(name, xs, ds, z, seen, mat, smooth=True, bord=None):
    """Ground over a grid of lines, where seen(x, d) is true. mat names one finish or gives a slot for each cell. bord may move the corners."""
    X, D = np.meshgrid(np.asarray(xs,float),np.asarray(ds,float),indexing='ij')
    a, b = .5*(X[1:,1:]+X[:-1,:-1]), .5*(D[1:,1:]+D[:-1,:-1])
    i, j = np.nonzero(seen(a,b))
    if bord:
        X, D = bord(X,D)
    Z = z(X,D)
    n = X.shape[1]
    f = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, f = np.unique(f,return_inverse=True)
    vs = [tuple(xyz(*p)) for p in np.stack((X,D,Z),-1).reshape(-1,3)[used].tolist()]
    slots, pick = ([mat],None) if isinstance(mat,str) else (mat[0],np.broadcast_to(mat[1](a,b),a.shape)[i,j].astype(int).tolist())
    return mesh(name,vs,f.reshape(-1,4).tolist(),slots,smooth,pick)


# --- The lie of the land -------------------------------------------------------------------
ville = bd.City('Amiens',80,near=15.,far=100.,top=.4655,level=HAUT,turn=.32,shrink=.46,cell=(7.8,6.4),storey=.37,pitch=.31,street=.46,
                haze=(.03,.5),paint=PEINT,start=6.4)
_v = np.array([ville.base(float(d))-HAUT for d in _d])
vallee = lambda d: np.interp(d,_d,_v)                     # the ground sinks towards the horizon with everything on it
# The quay of Saint-Leu, then the town's bank of the Somme where it runs away from us. The town lies on its left.
QUAI = Ligne([(-48.,8.),(-37.,3.2),(-28.,.2),(-20.,-1.9),(-12.,-3.1),(-4.,-3.6),(4.,-3.6),(8.6,-3.1),(11.8,-1.6),(13.6,1.2),(14.2,5.6),(14.4,11.),(14.9,18.),(16.4,25.),(19.4,31.5),(24.,37.),(31.,42.),(40.,46.5),(52.,51.)])
# The other bank of that reach, with the park and the citadel on its right.
PARC = Ligne([(62.,-15.),(36.,-13.4),(26.,-12.3),(20.8,-10.4),(18.3,-7.2),(17.6,-2.6),(17.7,3.4),(17.9,10.),(18.5,16.4),(20.3,22.4),(23.6,27.6),(28.6,32.),(36.,36.),(45.,39.4),(54.,42.)])


def sol(x, d):
    """The town's side: the quay and the slope up to the cathedral."""
    o, _ = QUAI.near(x,d)
    z = vallee(d)+QUAI_H+(HAUT-QUAI_H)*doux((o-1.8)/6.)
    return float(z) if np.ndim(z) == 0 else z


ETANG, ETANG_H = (21.9,1.9,2.1,3.3), .05                   # the pond in the park: middle, half axes and height


def rive_droite(x, d):
    """The park beyond the Somme, which rises to the ramparts of the citadel. It is level round the pond and hollow below it."""
    o, _ = PARC.near(x,d)
    z = vallee(d)+np.interp(-o,[-1.2,-.2,0.,.6,2.,8.,20.],[-1.6,-.9,-.5,-.2,-.05,.2,.6])
    r = np.hypot((x-ETANG[0])/ETANG[2],(d-ETANG[1])/ETANG[3])
    z = z+(ETANG_H-z)*(1.-doux((r-1.12)/.45))-.4*(1.-doux((r-.8)/.2))
    return float(z) if np.ndim(z) == 0 else z


# --- The floating gardens --------------------------------------------------------------------
group('09  •  Les hortillonnages')
hasard = np.random.default_rng(1220)


def arrondi(points, r=1.1, n=4):
    """A closed outline with rounded corners, evenly cut up and a little uneven, anticlockwise."""
    out, m = [], len(points)
    for i,p in enumerate(points):
        a, b = points[i-1], points[(i+1)%m]
        A, B = (entre(p,q,min(.45,r/hypot(q[0]-p[0],q[1]-p[1]))) for q in (a,b))
        out += [tuple((1-t)**2*A[k]+2*t*(1-t)*p[k]+t*t*B[k] for k in (0,1)) for t in (j/n for j in range(n+1))]
    q = np.array(out)
    if np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]) < 0:
        q = q[::-1]
    ring = np.vstack((q,q[:1]))
    s = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(ring,axis=0).T))))
    k = max(12,round(s[-1]/.78))
    at = s[-1]*np.arange(k)/k
    q = np.stack([np.interp(at,s,ring[:,i]) for i in (0,1)],1)
    v = np.roll(q,-1,0)-np.roll(q,1,0)
    v /= np.hypot(*v.T)[:,None]
    return q+np.stack((v[:,1],-v[:,0]),1)*(.07*np.sin(at*.9+points[0][0])+.05*np.sin(at*2.3))[:,None]


class Ile:
    """An island between the canals. Its outline is held by boards."""
    def __init__(self, *points, r=1.1):
        self.p = arrondi(points,r)
        self.q = np.roll(self.p,-1,0)
        v = np.roll(self.p,-1,0)-np.roll(self.p,1,0)
        self.n = np.stack((v[:,1],-v[:,0]),1)/np.hypot(*v.T)[:,None]     # outwards

    def dedans(self, x, d):
        """Distance inside the shore, negative over the water. Takes arrays."""
        w = np.stack(np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float)),-1)
        flat, out = w.reshape(-1,2), []
        e = self.q-self.p
        for part in np.array_split(flat,max(1,len(flat)//6000)):
            r = part[:,None]-self.p[None]
            t = np.clip((r*e).sum(-1)/(e*e).sum(-1),0.,1.)
            g = r-t[...,None]*e
            far = np.sqrt((g*g).sum(-1).min(1))
            y0, y1 = self.p[None,:,1], self.q[None,:,1]
            cross = ((y0 > part[:,None,1]) != (y1 > part[:,None,1]))&(part[:,None,0] < (self.q[None,:,0]-self.p[None,:,0])*(part[:,None,1]-y0)/np.where(y1 == y0,1e-9,y1-y0)+self.p[None,:,0])
            out.append(np.where(cross.sum(1)%2,far,-far))
        o = np.concatenate(out).reshape(w.shape[:-1])
        return float(o) if o.ndim == 0 else o

    def rentre(self, o):
        """The outline moved inwards by o."""
        return self.p-self.n*o


ILES = dict(
    # Along the Somme, below the houses.
    A=Ile((-9.4,-10.),(-4.7,-10.3),(-4.5,-12.8),(-5.8,-15.),(-9.3,-15.7)),
    B=Ile((-1.5,-10.5),(5.2,-10.3),(5.5,-13.1),(3.2,-14.7),(-.3,-14.5),(-1.7,-12.8)),
    C=Ile((7.4,-10.),(12.4,-9.3),(13.1,-13.6),(7.6,-14.7)),
    D=Ile((-16.6,-9.4),(-11.4,-9.9),(-11.2,-15.9),(-16.9,-15.7)),
    E=Ile((-25.4,-7.9),(-18.6,-9.2),(-18.9,-15.5),(-26.2,-14.4)),
    F=Ile((-36.,-4.4),(-27.4,-7.4),(-28.2,-13.9),(-38.,-11.)),
    G=Ile((14.4,-8.8),(16.3,-7.6),(17.3,-10.4),(19.2,-12.5),(19.4,-14.),(15.,-13.7)),
    # Round the basin.
    H=Ile((-12.4,-18.9),(-7.9,-18.6),(-6.5,-22.6),(-6.4,-30.),(-7.,-38.4),(-12.6,-38.8),(-13.,-29.)),
    I=Ile((-4.7,-25.8),(-1.3,-26.3),(1.6,-28.4),(2.2,-33.),(-.4,-38.2),(-4.9,-41.),(-5.2,-33.)),
    J=Ile((7.1,-17.8),(12.2,-17.),(12.9,-26.),(12.4,-36.2),(6.4,-37.6),(5.7,-30.),(6.5,-24.4)),
    # Outside the upright picture.
    K=Ile((-23.8,-18.),(-15.,-18.2),(-15.2,-28.2),(-24.6,-28.8)),
    L=Ile((-15.3,-31.),(-15.4,-41.),(-25.4,-42.),(-25.,-31.6)),
    M=Ile((-15.4,-43.6),(-15.4,-68.),(-27.,-68.),(-26.,-44.6)),
    N=Ile((15.2,-15.9),(24.6,-15.2),(25.,-25.2),(15.4,-25.8)),
    O=Ile((15.2,-28.3),(25.,-27.8),(24.4,-38.),(14.8,-37.6)),
    P=Ile((14.9,-40.),(25.,-40.8),(26.,-68.),(15.,-68.)),
    R=Ile((-38.,-14.6),(-28.6,-17.),(-27.2,-30.),(-40.,-30.)),
    S=Ile((27.6,-14.8),(40.,-16.),(40.,-30.),(27.4,-29.)),
    # Nearest to us.
    T=Ile((2.8,-41.8),(6.4,-40.4),(12.6,-39.2),(12.9,-50.),(12.6,-68.),(1.8,-68.),(1.4,-52.)),
    U=Ile((-12.8,-41.6),(-7.,-41.3),(-4.7,-45.),(-4.9,-55.),(-5.4,-68.),(-13.,-68.)),
)


def ile_de(x, d):
    """The island at a point, or None."""
    for nom,ile in ILES.items():
        if ile.dedans(x,d) > 0:
            return nom


p = city_parts()
for nom,ile in ILES.items():
    xs, ds = ile.p.T
    X, D = np.meshgrid(np.arange(xs.min(),xs.max(),1.1),np.arange(ds.min(),ds.max(),1.1))
    x, d = (X+hasard.uniform(-.25,.25,X.shape)).ravel(), (D+hasard.uniform(-.25,.25,X.shape)).ravel()
    ok = ile.dedans(x,d) > .75
    n = len(ile.p)
    pts = np.vstack((ile.p,ile.rentre(.32),np.stack((x[ok],d[ok]),1)))
    z = np.concatenate((np.full(n,JARDIN),np.full(n,JARDIN+.05),JARDIN+.055+.012*np.sin(.9*x[ok])*np.cos(.8*d[ok])))
    co, _, tri, *rest = delaunay_2d_cdt([Vector(v) for v in pts.tolist()],[(i,(i+1)%n) for i in range(n)],[],1,1e-5)
    src = rest[0]
    mesh('Field',[tuple(xyz(v.x,v.y,float(z[s[0]]) if s else JARDIN)) for v,s in zip(co,src)],[tuple(f) for f in tri],'Herbe',True)
    # Two courses of old boards round the shore, nailed to stakes.
    dehors, m = ile.p+ile.n*.035, hasard.choice(('Planche grise','Planche','Pieu','Planche grise'),n)
    for i in range(n):
        (a,b), (c,e) = dehors[i], dehors[(i+1)%n]
        (g,h), (k,l) = ile.p[i]-ile.n[i]*.03, ile.p[(i+1)%n]-ile.n[(i+1)%n]*.03
        top, mid = JARDIN+.045, .5*(JARDIN+EAU)+.05
        p.face([(a,b,mid),(c,e,mid),(c,e,top),(a,b,top)],m[i])
        o, u = ile.n[i]*.012, ile.n[(i+1)%n]*.012             # the lower course stands a little farther out
        p.face([(a+o[0],b+o[1],EAU-.4),(c+u[0],e+u[1],EAU-.4),(c+u[0],e+u[1],mid+.02),(a+o[0],b+o[1],mid+.02)],m[i-3])
        p.face([(a+o[0],b+o[1],mid+.02),(c+u[0],e+u[1],mid+.02),(c,e,mid+.03),(a,b,mid+.03)],m[i-3])
        p.face([(a,b,top),(c,e,top),(k,l,top),(g,h,top)],m[i])
        if i%2 == 0:
            o = ile.n[i]*.03
            p.vertical(a+o[0],b+o[1],EAU-.4,top+float(hasard.uniform(.03,.14)),.036,'Pieu',.03,5)
p.draw('Berges en planches',0,0,0)

# --- The water ----------------------------------------------------------------------------
group('10  •  La Somme et les rieux')
w = bd._Graph(material('Fjord'))
rampe = w.bs.inputs['Base Color'].links[0].from_node.color_ramp
rampe.elements[0].color, rampe.elements[1].color = color('43502a'),color('6d7538')
w.bs.inputs['Roughness'].default_value, w.bs.inputs['Metallic'].default_value = .06,0.
w.bs.inputs['Specular IOR Level'].default_value = .22
w.nt.nodes['Bump'].inputs['Distance'].default_value = .004
for noeud in w.nt.nodes:                                   # broad, calm patches instead of the ripples of a fjord
    if noeud.type == 'VECT_MATH':
        noeud.inputs[1].default_value = .55,.8,1.
toutes = list(ILES.values())


def mouille(x, d):
    """Where there is open water, and a little way under the boards."""
    ok = (QUAI.near(x,d)[0] < .3)&(PARC.near(x,d)[0] > -.7)&vue(x,d,5.)&(d < PEINT-1.)
    for ile in toutes:
        lo, hi = ile.p.min(0), ile.p.max(0)
        i = ok&(x > lo[0])&(x < hi[0])&(d > lo[1])&(d < hi[1])
        ok[i] = ile.dedans(x[i],d[i]) < .55
    return ok


terrain('La Somme',np.arange(-44.,31.,.5),np.concatenate((np.arange(-70.,0.,.5),np.linspace(0.,PEINT,56))),
        lambda x,d: EAU+vallee(d)+.004*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.003*np.sin(2.9*x+2.3*d),mouille,'Fjord')


# --- Notre-Dame ------------------------------------------------------------------------------
# Its own axes: u runs east along the nave from the crossing, v north, towards us. One unit is ten metres.
group('11  •  Notre-Dame')
CROISEE, AXE, ECHELLE = (.35,6.4), radians(218.), .9       # the crossing, the bearing of the axis on the page, and units per ten metres
FACADE, BRAS, ABSIDE = -7.1, 1.42, 3.95                   # the west front, half the width of the transept, the middle of the apse
MUR_, BAS = .82, 2.2                                      # outer faces of the high vessel and of the chapels, from the axis
BASSE, HAUTE, FAITE = 2.05, 4.42, 5.74                    # height of the chapels, of the high walls and of the ridge


def arc_boutant(f, v0, z0, v1, z1, w=.075, fleche=.24, m='Craie', n=5):
    """A flying buttress in the plane u = 0, from (v0, z0) up to (v1, z1). Its lower edge is a quarter of an arch."""
    pts = []
    for i in range(n+1):
        t = i/n
        pts.append((v0+(v1-v0)*t,z0+(z1-z0)*t,z0+(z1-z0)*t-.1-fleche*(1.-t)**2*1.1))
    for (a,z,b),(c,y,e) in zip(pts,pts[1:]):
        f.add([(s*w/2,v,h) for v,h in ((a,b),(a,z),(c,e),(c,y)) for s in (-1,1)],((2,3,7,6),(1,0,4,5),(0,2,6,4),(3,1,5,7)),m)


def volee(f, v0, v1, m='Craie'):
    """The two flights of one buttress. In the choir open tracery stands between the arch and its rail."""
    arc_boutant(f,v0,2.46,v1,3.02,.085,.2,m)
    arc_boutant(f,v0,3.02,v1,3.92,.085,.26,m)


def baie(f, u, y, z, w, h, n=4, m='Vitrail', cadre='Craie patinée'):
    """A traceried window: lights below a rose, in a moulded arch."""
    ogive(f,u,y-.005,z-.03,w+.09,h+.09,cadre)
    ogive(f,u,y-.014,z,w,h,m)
    haut = h-.95*w
    for i in range(1,n):
        plat(f,u+(i/n-.5)*w+.004,y-.022,z,.022,haut,'Craie')
    f.face([(u-w/2,y-.024,z+haut-.015),(u+w/2,y-.024,z+haut-.015),(u+w/2,y-.024,z+haut+.015),(u-w/2,y-.024,z+haut+.015)],'Craie')
    r = .27*w
    if r > .06:
        c = z+haut+.33*w
        k = 8
        for i in range(k):
            a, b = tau*i/k, tau*(i+1)/k
            f.face([(u+r*cos(a),y-.024,c+r*sin(a)),(u+r*cos(b),y-.024,c+r*sin(b)),(u+(r-.022)*cos(b),y-.024,c+(r-.022)*sin(b)),(u+(r-.022)*cos(a),y-.024,c+(r-.022)*sin(a))][::-1],'Craie')


def balustrade(f, u0, u1, y, z, h=.15, pas=.12, m='Craie'):
    """An openwork parapet along u."""
    f.block((u0+u1)/2,y,z+h,u1-u0,.04,.035,m)
    n = max(1,round((u1-u0)/pas))
    for i in range(n):
        f.block(u0+(i+.5)*(u1-u0)/n,y,z+h/2,.03,.03,h,m)


def gable(f, u, y, z, w, h):
    """A steep openwork gable over a window, with a finial."""
    for t in (-1,1):
        f.tube((u+t*w/2,y,z),(u,y,z+h),.03,'Craie',n=4)
    f.face([(u-.3*w,y+.012,z+.16),(u+.3*w,y+.012,z+.16),(u,y+.012,z+.8*h)],'Craie patinée')
    f.block(u,y,z+h+.03,.05,.05,.14,'Craie')


def culee(f, y, haut, w=.17, l=.42, pointe=.72):
    """A buttress pier that steps back and ends in a pinnacle. Its outer face is at v = y."""
    f.block(0,y+l/2,.9,w+.03,l+.06,1.8,'Craie')
    f.block(0,y+l/2+.03,.5*(1.8+haut),w,l-.06,haut-1.8,'Craie')
    planche(f,[(-w/2-.02,y-.02,1.8),(w/2+.02,y-.02,1.8),(-w/2-.02,y+.08,1.9),(w/2+.02,y+.08,1.9)],'Craie patinée',.02)
    pinacle(f,0,y+.16,haut-.02,.17,pointe)
    pinacle(f,0,y+l-.08,haut-.02,.11,.6*pointe)


def cathedrale(q):
    m, vieux = 'Craie', 'Craie patinée'
    pas = (FACADE+1.1+BRAS)/-6                            # six bays of the nave between the towers and the transept
    ouest = FACADE+1.1
    # Aisles and side chapels, with their flat leads and the slope up to the triforium.
    for u0,u1 in ((ouest,-BRAS),(BRAS,ABSIDE)):
        for s in (-1,1):
            q.block((u0+u1)/2,s*(MUR_+BAS)/2,BASSE/2-.3,u1-u0,BAS-MUR_,BASSE+.6,m)
            a, b = (u0,s*(BAS+.03)), (u1,s*(BAS+.03))
            e = [(*a,BASSE+.02),(*b,BASSE+.02),(u1,s*1.5,BASSE+.1),(u0,s*1.5,BASSE+.1)]
            q.face(e if s < 0 else e[::-1],'Plomb')
            e = [(u0,s*1.5,BASSE+.1),(u1,s*1.5,BASSE+.1),(u1,s*(MUR_-.01),2.66),(u0,s*(MUR_-.01),2.66)]
            q.face(e if s < 0 else e[::-1],'Couverture')
        q.block((u0+u1)/2,0,HAUTE/2,u1-u0+.1,2*MUR_,HAUTE,m)
    nord = Cadre(q,0,0,0,pi)                               # looks north: its u runs west
    sud = Cadre(q,0,0,0,0)
    for f,sens in ((nord,-1),(sud,1)):
        for i in range(6):
            u = sens*(ouest+pas*(i+.5))
            baie(f,u,-BAS,.42,.5,1.3)
            baie(f,u,-MUR_,2.76,.5,1.5)
            balustrade(f,u-pas/2+.09,u+pas/2-.09,-BAS-.02,BASSE+.03)
            f.block(u,-BAS-.02,BASSE,pas,.07,.05,vieux)
        for i in range(7):
            u = sens*(ouest+pas*i)
            g = Cadre(f,u,0,0)
            if 0 < i < 6:                                  # the first pier is that of the tower
                culee(g,-BAS-.24,2.94)
                volee(g,-BAS+.12,-MUR_)
            g.block(0,-MUR_-.03,3.5,.1,.08,1.8,vieux)
            pinacle(g,0,-MUR_-.05,HAUTE,.09,.42)
        for i in range(3):                                # the straight bays of the choir
            k = (ABSIDE-BRAS)/3
            u = sens*(BRAS+k*(i+.5))
            baie(f,u,-BAS,.42,.54,1.3)
            baie(f,u,-MUR_,2.76,.54,1.5)
            balustrade(f,u-k/2+.09,u+k/2-.09,-BAS-.02,BASSE+.03)
            f.block(u,-BAS-.02,BASSE,k,.07,.05,vieux)
            gable(f,u,-MUR_-.05,HAUTE-.12,.62,.78)
            g = Cadre(f,u+sens*k/2,0,0)
            culee(g,-BAS-.24,3.,.18,.46,.8)
            volee(g,-BAS+.12,-MUR_)
            for t in (.2,.42,.64):
                g.block(0,-BAS+.12+t*(BAS-.12-MUR_),2.92+t*.72,.05,.04,.22,m)
            g.block(0,-MUR_-.03,3.5,.1,.08,1.8,vieux)
            pinacle(g,0,-MUR_-.05,HAUTE,.1,.62)
        balustrade(f,min(sens*ouest,sens*-BRAS),max(sens*ouest,sens*-BRAS),-MUR_-.04,HAUTE+.02)
        a, b = sorted((sens*ouest,sens*ABSIDE))
        f.block((a+b)/2,-MUR_-.03,HAUTE,b-a,.09,.06,vieux)
    # The apse: seven sides of the high vessel, the ambulatory and a crown of seven chapels.
    cotes = [pi*i/7-pi/2 for i in range(8)]                # bearings from the axis, from the south round to the north
    def tour(r):
        return [(ABSIDE+r*cos(b),r*sin(b)) for b in cotes]
    def anneau(r0, z0, r1, z1, mat):
        lo, hi = tour(r0), tour(r1)
        for (a_,b_),(c_,e_),(g_,h_),(i_,j_) in zip(lo,lo[1:],hi[1:],hi):
            q.face([(a_,b_,z0),(c_,e_,z0),(g_,h_,z1),(i_,j_,z1)],mat)
    for r,z0,z1 in ((1.95,-.5,BASSE),(MUR_,2.,HAUTE)):
        anneau(r,z0,r,z1,m)
        anneau(r+.05,z1-.07,r+.05,z1,vieux)
        anneau(r,z1-.07,r+.05,z1-.07,vieux)
    anneau(2.,BASSE,1.5,BASSE+.1,'Plomb')
    anneau(1.5,BASSE+.1,MUR_,2.66,'Couverture')
    bout = (ABSIDE+.05,0.,FAITE)
    toit = tour(MUR_+.05)
    for (a_,b_),(c_,e_) in zip(toit,toit[1:]):
        q.face([(a_,b_,HAUTE+.03),(c_,e_,HAUTE+.03),bout],'Couverture')
    for b in cotes[1:-1]:                                  # flying buttresses round the apse
        f = Cadre(q,ABSIDE,0,0,b+pi/2)
        culee(f,-2.2,3.,.17,.44,.8)
        volee(f,-1.86,-MUR_)
        for t in (.2,.42,.64):
            f.block(0,-1.86+t*(1.86-MUR_),2.92+t*.72,.045,.04,.22,m)
        f.block(0,-MUR_-.03,3.5,.1,.08,1.8,vieux)
        pinacle(f,0,-MUR_-.05,HAUTE,.1,.62)
    for i,(b,c) in enumerate(zip(cotes,cotes[1:])):
        f, k = Cadre(q,ABSIDE,0,0,.5*(b+c)+pi/2), cos(pi/14)
        baie(f,0,-MUR_*k,2.76,.24,1.5,2)
        gable(f,0,-MUR_*k-.05,HAUTE-.12,.33,.78)
        l = 1.5 if i == 3 else .52                         # the chapel of the Virgin on the axis is a small church of its own
        f.block(0,-1.7-l/2,BASSE/2-.25,.86,l+.3,BASSE+.5,m)
        g = Cadre(f,0,-1.8-l,0)
        lathe(g,0,0,[(-.5,.5),(BASSE,.5)],m,8,pi/8)
        lathe(g,0,0,[(BASSE-.04,.54),(BASSE+.03,.54)],vieux,8,pi/8)
        lathe(g,0,0,[(BASSE+.03,.52),(BASSE+.62,.02)],'Couverture',8,pi/8)
        g.vertical(0,0,BASSE+.58,BASSE+.86,.014,'Or',.006,5)
        for s in (-1,1):
            e = [(s*.45,-1.8-l,BASSE+.03),(s*.45,-1.6,BASSE+.03),(0.,-1.6,BASSE+.62),(0.,-1.8-l,BASSE+.62)]
            f.face(e if s > 0 else e[::-1],'Couverture')
        for j in (-1,0,1):
            h = Cadre(g,0,0,0,j*pi/4)
            baie(h,0,-.5*cos(pi/8),.46,.25,1.28,2)
        for j in range(-2,2):                              # a buttress at every corner
            h = Cadre(g,0,0,0,(j+.5)*pi/4)
            h.block(0,-.53,1.,.075,.12,2.,vieux)
            pinacle(h,0,-.53,2.,.08,.34)
        if l > 1.:
            for s in (-1,1):
                h = Cadre(f,0,-1.7-l/2,0,s*pi/2)
                for j in (-.4,.2):
                    baie(h,s*j*-1.,-.43,.46,.34,1.28,3)
    # The high roof, the transept and its rose.
    for s in (-1,1):
        e = [(ouest-.95,s*(MUR_+.05),HAUTE+.03),(ABSIDE,s*(MUR_+.05),HAUTE+.03),bout,(ouest-.95,0.,FAITE)]
        q.face(e if s < 0 else e[::-1],'Couverture')
    q.tube((ouest-.95,0.,FAITE),bout,.035,'Plomb',n=5)
    q.vertical(*bout[:2],FAITE-.03,FAITE+.5,.03,'Or',.012,6)
    BOUT = 3.5
    q.block(0,0,HAUTE/2,1.64,2*BOUT,HAUTE,m)
    for s in (-1,1):
        q.block(0,s*(BAS+.55)/1.,BASSE/2-.3,2*BRAS,1.1,BASSE+.6,m)
        for t in (-1,1):                                  # leads over the aisles of the transept
            e = [(t*(BRAS+.03),s*BOUT-s*.18,BASSE+.02),(t*(BRAS+.03),s*MUR_,BASSE+.02),(t*.8,s*MUR_,2.66),(t*.8,s*BOUT-s*.18,2.66)]
            q.face(e if s*t > 0 else e[::-1],'Couverture')
            e = [(t*(MUR_+.04),s*MUR_,HAUTE+.03),(t*(MUR_+.04),s*(BOUT+.02),HAUTE+.03),(0.,s*(BOUT+.02),FAITE),(0.,s*.0,FAITE)]
            q.face(e if s*t > 0 else e[::-1],'Couverture')
            f = Cadre(q,0,0,0,t*pi/2)                     # the clerestory of the arms, seen from the side
            for v in (1.3,2.05,2.8):
                w_ = s*v*t
                baie(f,w_,-.82,2.76,.5,1.5)
                f.block(w_+.37,-.86,3.5,.1,.09,1.8,vieux)
                balustrade(f,w_-.37,w_+.37,-.86,HAUTE+.02)
        q.tube((0.,0.,FAITE),(0.,s*(BOUT+.02),FAITE),.035,'Plomb',n=5)
        f = Cadre(q,0,0,0,pi if s > 0 else 0.)
        y = -BOUT
        f.face([(-.82,y,HAUTE),(.82,y,HAUTE),(0.,y,FAITE+.06)],m)
        for t in (-1,1):                                  # coping of the gable, and the stair turrets beside it
            f.tube((t*.84,y-.01,HAUTE),(0.,y-.01,FAITE+.1),.045,vieux,n=4)
            lathe(f,t*.92,y+.06,[(-.4,.2),(4.3,.2)],m,8,pi/8)
            for z in (1.3,2.62,4.24):
                lathe(f,t*.92,y+.06,[(z,.225),(z+.07,.225)],vieux,8,pi/8)
            lathe(f,t*.92,y+.06,[(4.3,.17),(4.86,.17)],m,8,pi/8)
            lathe(f,t*.92,y+.06,[(4.86,.21),(5.7,.012)],vieux,8,pi/8)
            baie(f,t*1.2,y+.38,.46,.26,1.2,2)
        f.block(0,y-.03,2.5,1.5,.09,.05,vieux)
        ogive(f,0,y-.03,0.,.86,1.46,vieux)                # the portal
        ogive(f,0,y-.045,0.,.72,1.32,'Craie')
        ogive(f,0,y-.06,0.,.56,1.12,'Colombage')
        plat(f,.004,y-.07,0.,.05,.72,vieux)
        for t in (-.3,0.,.3):
            baie(f,t,y,1.62,.2,.8,2)
        r, c = .64, 3.42
        for i in range(24):                               # the rose
            a, b = tau*i/24, tau*(i+1)/24
            f.face([(r*1.13*cos(a),y-.02,c+r*1.13*sin(a)),(r*1.13*cos(b),y-.02,c+r*1.13*sin(b)),(0.,y-.02,c)],vieux)
        f.face([(r*cos(tau*i/28),y-.03,c+r*sin(tau*i/28)) for i in range(28)],'Rosace')
        for i in range(10):
            a = tau*i/10+.1
            trait(f,y-.04-.0015*(i%2),(.13*cos(a),c+.13*sin(a)),(.63*cos(a),c+.63*sin(a)),.024,'Craie')
            for t in (-1,1):
                b = a+t*.21
                trait(f,y-.043-.0015*(t > 0),(.38*cos(a),c+.38*sin(a)),(.62*cos(b),c+.62*sin(b)),.018,'Craie')
        for ro in (.14,.4):
            for i in range(16):
                a, b = tau*i/16, tau*(i+1)/16
                f.face([(ro*cos(b),y-.046,c+ro*sin(b)),(ro*cos(a),y-.046,c+ro*sin(a)),((ro+.026)*cos(a),y-.046,c+(ro+.026)*sin(a)),((ro+.026)*cos(b),y-.046,c+(ro+.026)*sin(b))][::-1],'Craie')
        ogive(f,0,y-.02,4.62,.2,.66,'Baie')
        for t in (-.32,.32):
            ogive(f,t,y-.02,4.56,.13,.36,'Baie')
        balustrade(f,-.74,.74,y-.05,4.4,.13,.1)
    # The flèche: a tall timber spire under lead, on eight posts.
    lathe(q,0,0,[(5.2,.46),(5.78,.46),(5.84,.52),(5.9,.52)],'Couverture',8,pi/8)
    lathe(q,0,0,[(5.9,.3),(6.72,.28)],'Baie',8,pi/8)
    for i in range(8):
        a = pi/8+i*pi/4
        q.tube((.42*cos(a),.42*sin(a),5.88),(.37*cos(a),.37*sin(a),6.76),.05,'Zinc clair',n=4)
        pinacle(q,.47*cos(a),.47*sin(a),5.9,.07,.86,'Zinc clair')
        q.tube((.32*cos(a),.32*sin(a),6.82),(.27*cos(a),.27*sin(a),7.42),.034,'Zinc clair',n=4)
        pinacle(q,.37*cos(a),.37*sin(a),6.84,.05,.6,'Zinc clair')
    lathe(q,0,0,[(6.72,.43),(6.84,.43)],'Zinc clair',8,pi/8)
    lathe(q,0,0,[(6.84,.21),(7.42,.2)],'Baie',8,pi/8)
    lathe(q,0,0,[(7.4,.32),(7.5,.32),(7.56,.235),(8.6,.15),(8.63,.185),(8.68,.185),(8.72,.135),(9.8,.068),(9.83,.1),(9.87,.1),(9.9,.058),(10.86,.014)],'Couverture',8,pi/8)
    for z,r in ((7.9,.215),(8.3,.18),(9.1,.12),(9.5,.09)):
        for i in range(8):
            a = pi/8+i*pi/4
            q.block(r*cos(a),r*sin(a),z,.035,.035,.05,'Zinc clair')
    q.vertical(0,0,10.8,11.3,.016,'Or',.008,5)
    q.block(0,0,11.12,.16,.02,.022,'Or')
    # The two west towers, unlike and only half as deep as they are wide, with the bell ringers' gallery between them.
    for s,haut,l in ((1,6.62,1.52),(-1,6.16,1.56)):
        t = Cadre(q,FACADE+.62,s*1.52,0)
        for z0,z1,e in ((-.5,2.3,.06),(2.3,4.5,.03),(4.5,haut,0.)):
            t.block(0,0,(z0+z1)/2,1.16+e,l+e,z1-z0,m)
            t.block(0,0,z1,1.24+e,l+.08+e,.06,vieux)
        for k in range(4):
            f = Cadre(t,0,0,0,k*pi/2)
            large, y = (1.16,-l/2) if k%2 == 0 else (l,-.58)
            for u in (-large/2+.1,large/2-.1):            # stepped buttresses at the corners
                for z0,z1,e in ((-.5,2.6,.24),(2.6,4.6,.17),(4.6,haut-.3,.1)):
                    f.block(u,y-e/2+.02,(z0+z1)/2,.2,e+.04,z1-z0,m)
                    planche(f,[(u-.1,y-e,z1),(u+.1,y-e,z1),(u-.1,y+.03,z1+.16),(u+.1,y+.03,z1+.16)],vieux,.02)
            for u in (-.2*large,.2*large):                # tall belfry openings
                ogive(f,u,y-.012,4.72,.3*large,haut-4.95,vieux)
                ogive(f,u,y-.02,4.78,.2*large,haut-5.08,'Baie')
                for z in np.arange(4.9,haut-.6,.19):
                    plat(f,u,y-.028,float(z),.19*large,.05,vieux)
                baie(f,u,y,2.8,.24*large,1.45,2)
            balustrade(f,-large/2,large/2,y-.03,haut+.03,.2,.11,vieux)
            pinacle(t,(1 if k in (0,1) else -1)*.6,(1 if k in (1,2) else -1)*(l/2+.02),haut,.15,.78 if s > 0 else .5)
        coque(t,1.16,l,[(haut+.03,.1),(haut+(.62 if s > 0 else .4),.56)],'Couverture')
        if s > 0:                                         # the northern tower has a second crown of stone
            for k in range(4):
                f = Cadre(t,0,0,0,k*pi/2)
                large, y = (1.16,-l/2) if k%2 == 0 else (l,-.58)
                gable(f,0,y-.03,haut+.02,.34*large,.5)
    q.block(FACADE+.62,0,4.6,.5,1.6,2.6,m)                # the front between the towers
    for u in (FACADE+.36,FACADE+.88):
        for i in range(7):
            q.block(u,(i-3)*.24,6.02,.06,.05,.56,m)
        q.block(u,0,6.32,.1,1.7,.07,vieux)


p = city_parts()
notre_dame = Cadre(p,*CROISEE,HAUT,AXE,ECHELLE)
cathedrale(notre_dame)
p.draw('Cathédrale Notre-Dame',0,0,0)
for u,v,w_,l in ((-4.2,0.,5.8,4.6),(0.,0.,2.9,7.2),(2.7,0.,2.8,4.6),(5.,0.,3.4,5.6),(6.8,0.,1.4,1.6)):
    x, d, _ = notre_dame.point(u,v)
    plots.reserve(x,d,ECHELLE*w_,ECHELLE*l,AXE,fixed=True)
EGLISE, ORIENT = (8.45,6.45), radians(145.)                 # Saint-Leu: the foot of its tower, and the way its nave runs
plots.reserve(EGLISE[0]-1.2*sin(ORIENT),EGLISE[1]+1.2*cos(ORIENT),2.2,4.4,ORIENT,fixed=True)

# --- Saint-Leu ---------------------------------------------------------------------------------
group('12  •  Saint-Leu')
stores = 'b8402f','2f6b52','d3963a','34608a','8c2f3c','c8693a','5b7f4b','ddd0b4'
# Boards, frames and shutters of the painted houses.
PEINTES = (('Bois jaune','Bois blanc','Bois vert'), ('Bois bleu','Bois blanc','Bois blanc'), ('Bois rouge','Bois blanc','Bois crème'), ('Bois blanc','Bois bleu','Bois bleu'), ('Bois vert','Bois blanc','Bois jaune'),
           ('Brique','Bois blanc','Bois blanc'), ('Bois ocre','Bois blanc','Bois lie-de-vin'), ('Bois turquoise','Bois blanc','Bois blanc'), ('Bois crème','Bois lie-de-vin','Bois lie-de-vin'), ('Bois rose','Bois blanc','Bois turquoise'))


def croisee(f, u, y, z, w, h, cadre, soin=1, volet=None):
    """A casement. soin 2 adds the sill, the mullion and a transom."""
    plat(f,u,y-.01,z-.025,w+.05,h+.05,cadre)
    plat(f,u,y-.018,z,w,h,sort.choice(vitres))
    if volet:
        for s in (-1,1):
            plat(f,u+s*(.5*w+.02+.21*w),y-.02,z-.01,.4*w,h+.02,volet)
    if soin > 1:
        f.block(u,y-.03,z-.035,w+.1,.05,.028,cadre)
        plat(f,u+.004,y-.024,z,.014,h,cadre)
        plat(f,u,y-.024,z+.66*h,w,.014,cadre)


def colombage(f, w, y, z, h, n, bois, motif):
    """A storey of timber framing: windows over a row of crosses or struts."""
    for t,e in ((.056,.045),(.41,.03),(.955,.04)):
        f.block(0,y-.008,z+t*h,w,.024,e,bois)
    pas = w/n
    for i in range(n+1):
        plat(f,(i/n-.5)*(w-.04),y-.012,z,.036,h,bois)
    for i in range(n):
        u, a, b, c = (i+.5)*pas-w/2, .5*pas-.03, z+.06*h, z+.39*h
        croisee(f,u,y-.004,z+.46*h,.58*pas,.44*h,'Bois blanc')
        if motif == 'croix':
            for s in (-1,1):
                trait(f,y-.01-.003*s,(u-s*a,b),(u+s*a,c),.026,bois)
        else:
            s = 1 if i < n/2 else -1
            trait(f,y-.01,(u-s*a,b),(u+s*a,c),.03,bois)


def lucarne(q, u, b, h, k, t, w, f, mur, toit, cadre='Bois blanc'):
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


def souche(q, u, v, z0, z1, w=.13, l=.28):
    """A brick chimney stack with its pots."""
    q.block(u,v,(z0+z1)/2,w,l,z1-z0,sort.choice(('Brique','Brique sombre','Brique')))
    q.block(u,v,z1,w+.05,l+.05,.03,'Craie patinée')
    for i in (-1,1):
        q.vertical(u,v+i*.24*l,z1,z1+.09,.03,'b5694a',.024,5)


def devanture(f, u, y, w, h, tone, store=True):
    """The front of a café with its awning."""
    plat(f,u,y-.012,.02,w,h,tone)
    plat(f,u,y-.02,.1,.86*w,.62*h,sort.choice(('honey','amber','honey','cool')))
    for t in (-.215,.23):
        plat(f,u+t*w,y-.026,.1,.03,.62*h,tone)
    f.block(u,y-.03,.86*h,w,.06,.1*h,tone)
    if store:
        f.face([(u-.48*w,y-.3,.6*h),(u+.48*w,y-.3,.6*h),(u+.48*w,y-.03,.82*h),(u-.48*w,y-.03,.82*h)],tone)
        f.face([(u-.48*w,y-.3,.54*h),(u+.48*w,y-.3,.54*h),(u+.48*w,y-.3,.6*h),(u-.48*w,y-.3,.6*h)],'Toile')


def maison(p, x, d, w, l, n, turn=0., *, mur='Enduit crème', cadre='Bois blanc', volet=None, bois=None, motif='croix', toit='Ardoise', forme='batiere', raide=.75, lucarnes=0,
           cafe=None, souches=1, soin=1, z=None, s=.5, lean=(0.,0.), flancs=True, fond=.7, socle='Grès'):
    """A town house, w wide and l deep, with n storeys of s. Its front looks to -v. bois paints a timber front."""
    q = Cadre(p,x,d,sol(x,d) if z is None else z,turn,1.,lean)
    a, b, h = w/2, l/2, n*s
    q.block(0,0,h/2-fond/2,w,l,h+fond,mur)
    for k in range(4):
        if cos(turn+k*pi/2) < .08 or k%2 and not flancs:
            continue
        f = Cadre(q,0,0,0,k*pi/2)
        span, out = (l,a) if k%2 else (w,b)
        baies = max(1 if k%2 else 2,round(span/(.66 if k%2 else .5)))
        pas = span/baies
        plat(f,0,-out-.006,-fond+.02,span,fond+.05,socle)
        for j in range(n):
            if k == 0 and j == 0 and cafe:
                m = max(1,round(w/.85))
                for i in range(m):
                    devanture(f,(i+.5)*w/m-w/2,-out,.92*w/m,s,cafe,sort.random() < .75)
            elif bois and k == 0 and j:
                colombage(f,w,-out,j*s,s,baies,bois,motif)
            else:
                porte = sort.randrange(baies) if k == 0 and j == 0 else -1
                for i in range(baies):
                    u = (i+.5)*pas-span/2
                    if k%2 and sort.random() < .35:
                        continue
                    if i == porte:
                        plat(f,u,-out-.012,.0,.52*pas,.8*s,cadre)
                        plat(f,u,-out-.02,.0,.4*pas,.74*s,volet or 'Bois lie-de-vin')
                    else:
                        croisee(f,u,-out,(j+.24)*s,.42*pas,.56*s,cadre,soin if k == 0 else 1,volet if k == 0 else None)
        if soin > 1 and k == 0 and not bois:
            for j in range(1,n):
                plat(f,0,-out-.008,j*s-.015,w,.03,cadre)
            for t in (-1,1):                              # corner boards
                plat(f,t*(w/2-.02),-out-.009,0.,.04,h,cadre)
    q.block(0,0,h-.03,w+.03,l+.07,.06,cadre if not bois else bois)
    if forme == 'pignon':                                 # the gable faces the water
        rise = raide*w*.92
        batiere(Cadre(q,0,0,0,pi/2),l,w,h,rise,toit,mur,.05,.05,cadre)
        f, y = q, -b-.012
        croisee(f,0.,y+.008,h+.16*rise,.26*w,.34*rise,cadre)
        for t in (-1,1):
            trait(f,y-.012-.004*(t > 0),(t*(.5*w-.01),h+.01),(0.,h+rise-.02),.05,cadre)
        if souches:
            souche(q,sort.choice((-.3,.3))*w,sort.uniform(-.1,.3)*l,h+.2*rise,h+rise+.12)
        return q
    rise = raide*l
    if forme == 'croupe' and w > l+.15:
        coque(q,w,l,[(h-.03,-.07),(h,-.06),(h+rise,b-.02)],toit)
        k = rise/b
    else:
        batiere(q,w,l,h,rise,toit,mur)
        k = 2*rise/l
        if flancs:
            for t in (1,3):
                if cos(turn+t*pi/2) > .2:
                    croisee(Cadre(q,0,0,0,t*pi/2),0,-a,h+.2*rise,.15*l,.26*rise,cadre)
    if lucarnes:
        reste = w-(1.1*b if forme == 'croupe' else .2)
        m = max(1,min(lucarnes,int(reste/.4))) if reste > .3 else 0
        for i in range(m):
            lucarne(q,((i+.5)/m-.5)*reste,b,h,k,.1,.28,.32,mur,toit,cadre)
    for i in range(souches):
        t = (-1,1)[i%2]
        souche(q,t*(a-.09),sort.uniform(-.1,.2)*l,h+.4*rise,h+rise+sort.uniform(.08,.2))
    return q


def rang(p, seed, s0, s1, o, large=(1.05,1.5), fond=(1.4,1.8), etages=(2,3,3), *, peint=0., cafes=0., soin=1, bois=.2, formes=('batiere','batiere','pignon','croupe','batiere'),
         vide=0., murs=('Brique','Brique rose','Enduit crème','Brique','Enduit blanc','Brique sombre','Enduit gris'), s=(.44,.5), ligne=QUAI, dos=False, sauf=()):
    """Houses side by side along a line, their fronts o metres to its left. They look back at the line, or away from it."""
    r = Random(seed)
    parts = [r.uniform(*large)]
    while sum(parts) < s1-s0-.5*large[0]:
        parts.append(r.uniform(*large))
    k, u, avant = (s1-s0)/sum(parts), s0, None
    for i,w in enumerate(parts):
        w *= k
        l, n = r.uniform(*fond), r.choice(etages)
        x, d, t = ligne.at(u+w/2,o+l/2+r.uniform(-.05,.05))
        u += w
        if dos:
            t += pi
        if r.random() < vide or any(a < x < b for a,b in sauf) or not plots.fits(x,d,.8*w,.8*l,t):
            continue
        plots.reserve(x,d,w,l,t,fixed=True)
        look = dict(toit=r.choice(ardoises) if r.random() < .8 else r.choice(('Tuile rouge','Tuile brune')),forme=r.choice(formes),raide=r.uniform(.62,.85),lucarnes=r.choice((0,1,1,2)),souches=r.choice((1,1,2)),
                    cafe=r.choice(stores) if r.random() < cafes else None,soin=soin,s=r.uniform(*s),flancs=i in (0,len(parts)-1) or vide > 0. or bool(sauf))
        if r.random() < peint:
            avant = r.choice([c for c in PEINTES if c != avant])
            m, cadre, volet = avant
            maison(p,x,d,w-.01,l,n,t,mur=m,cadre=cadre,volet=volet if r.random() < .6 else None,lean=(r.uniform(-.015,.015),0.),**look)
        elif r.random() < bois:
            maison(p,x,d,w-.01,l,n,t,mur=r.choice(('Enduit crème','Enduit blanc','Bois jaune','Bois rose')),bois=r.choice(('Colombage','Bois rouge','Bois bleu','Colombage')),motif=r.choice(('croix','echarpe')),
                   lean=(r.uniform(-.02,.02),0.),**look)
        else:
            maison(p,x,d,w-.01,l,n,t,mur=r.choice(murs),cadre=r.choice(('Craie','Bois blanc','Craie')),**look)


T = QUAI.ou
RUELLE = 2.3,3.9                                          # an alley leads up to the north door of the cathedral
COIN = QUAI.near(14.,4.)[1]                               # from here on the quay runs away from us
p = city_parts()
rang(p,41,T(-16.),T(RUELLE[0]),1.75,large=(.98,1.36),etages=(2,3,3,2),peint=.86,cafes=.6,soin=2,formes=('batiere','batiere','pignon','batiere'))
rang(p,42,T(RUELLE[1]),T(11.2),1.75,large=(.98,1.36),etages=(3,2,3,2),peint=.86,cafes=.6,soin=2,formes=('batiere','pignon','batiere'))
p.draw('Quai Bélu',0,0,0)
p = city_parts()
rang(p,43,T(-33.),T(-16.4),1.75,large=(1.2,1.9),fond=(1.5,1.9),etages=(2,3,3),peint=.35,cafes=.15)
rang(p,44,T(-22.),T(-5.6),4.7,etages=(2,3,3),peint=.4,bois=.3)
rang(p,45,T(-5.2),T(1.8),4.5,etages=(2,2,3),peint=.4,bois=.3)
rang(p,46,T(4.6),T(7.2),4.6,etages=(2,2,3),peint=.4,bois=.3)
rang(p,47,T(-30.),T(-7.4),7.7,etages=(2,3,3),peint=.15,vide=.05)
rang(p,48,T(11.2),COIN+2.4,4.9,etages=(2,3,2),peint=.3,vide=.1)
rang(p,49,COIN+3.4,COIN+15.,2.3,large=(1.1,1.7),etages=(2,3,3),peint=.4,cafes=.3)
rang(p,50,COIN+17.,COIN+44.,2.2,large=(1.3,2.),etages=(3,3,2),peint=.2,vide=.12)
rang(p,51,COIN+5.,COIN+42.,5.4,large=(1.2,1.9),etages=(2,3,3),peint=.15,vide=.14)
p.draw('Maisons de Saint-Leu',0,0,0)

# The ground of the quarter: paved streets, a little lower than the floors of the houses.
def a_nous(x, d):
    """Ground we lay ourselves: the quarter, the place round the cathedral and the quay along the Somme."""
    o, s = QUAI.near(x,d)
    return (o > .1)&((d < 6.9)|(((x+.4)/11.6)**2+((d-5.6)/8.8)**2 < 1.)|(o < 7.8)&(s > COIN)&(d < 50.))&vue(x,d,4.)


terrain('Road bed',np.arange(-40.,34.,.55),np.arange(-4.4,51.,.55),sol,a_nous,'Pavé clair',bord=QUAI.ramener(.16))
q = city_parts()                                           # the wall of the quay and its coping
ss = np.arange(0.,QUAI.long,.9)
for s,t in zip(ss,ss[1:]):
    (a,b,_), (c,e,_), (g,h,_), (k,l,_) = QUAI.at(s), QUAI.at(t), QUAI.at(s,.34), QUAI.at(t,.34)
    if b > PEINT-2.:
        break
    z0, z1 = float(vallee(b)), float(vallee(e))
    q.face([(a,b,z0+EAU-.5),(c,e,z1+EAU-.5),(c,e,z1+QUAI_H+.02),(a,b,z0+QUAI_H+.02)],'Pierre du quai')
    q.add([(x,d,z) for x,d,z in ((a,b,z0+QUAI_H+.02),(c,e,z1+QUAI_H+.02),(k,l,z1+QUAI_H+.02),(g,h,z0+QUAI_H+.02),(a,b,z0+QUAI_H+.09),(c,e,z1+QUAI_H+.09),(k,l,z1+QUAI_H+.09),(g,h,z0+QUAI_H+.09))],
          ((4,5,6,7),(0,1,5,4),(2,3,7,6)),'Craie patinée')
for x,w,h in ((3.1,1.15,.62),(-12.3,1.,.56),(-21.5,1.1,.6)):   # where the streams of the quarter come out below the houses
    a, b, r = QUAI.at(T(x))
    f = Cadre(q,a,b,EAU,r)
    f.face([(-w/2,-.012,-.1),(w/2,-.012,-.1),*[(w/2*cos(pi*i/12),-.012,h-.42*w+.42*w*sin(pi*i/12)) for i in range(13)]],'Baie')
    archivolt(f,0,-.05,h-.42*w,w/2,.42*w,.1,.06,'Craie patinée',10)
    for s in (-1,1):
        f.block(s*(w/2+.05),-.02,.5*(h-.42*w)-.05,.1,.06,h-.42*w+.1,'Craie patinée')
a, b, r = QUAI.at(T(-4.6))                                   # steps down to the boats
f = Cadre(q,a,b,EAU,r)
for i in range(8):
    f.block(-.8+.2*i,-.26,.36-.05*i-.2,.2,.5,.8-.1*i+.4,'Craie patinée')
f.block(1.1,-.3,-.14,1.,.58,.42,'Craie patinée')
q.draw('Quai',0,0,0)

# --- The town and its towers --------------------------------------------------------------------
group('13  •  La ville')


def saint_leu(q):
    """The church of the quarter: a wide slate roof and a square tower at its west end. One unit is ten metres, v runs along the nave."""
    m, vieux = 'Craie', 'Craie patinée'
    q.block(0,1.5,.55,1.7,3.,1.5,m)
    batiere(Cadre(q,0,1.5,0,pi/2),3.,1.7,1.3,1.15,'Ardoise',m,.05,.03)
    for s in (-1,1):
        f = Cadre(q,0,0,0,s*pi/2)
        for i in range(5):
            u = s*(.34+.58*i)
            baie(f,u,-.85,.3,.3,.84,3)
            f.block(u+s*.29,-.9,.5,.1,.16,1.4,vieux)
    f = Cadre(q,0,3.,0,pi)
    baie(f,0,0.,.4,.6,1.3)
    t = Cadre(q,0,-.42,0)
    for z0,z1,w_ in ((-.3,1.3,1.02),(1.3,2.2,.96),(2.2,3.05,.9)):
        t.block(0,0,(z0+z1)/2,w_,w_,z1-z0,m)
        t.block(0,0,z1,w_+.08,w_+.08,.06,vieux)
    for k in range(4):
        f = Cadre(t,0,0,0,k*pi/2)
        for u in (-.45,.45):
            f.block(u,-.5,1.05,.16,.16,2.4,m)
        for u in (-.2,.2):
            ogive(f,u,-.462,2.32,.22,.6,'Baie')
            for z in (2.4,2.52,2.64):
                plat(f,u,-.47,z,.2,.045,vieux)
        ogive(f,0,-.495,1.44,.24,.6,'Vitrail')
        pinacle(t,(1 if k in (0,1) else -1)*.42,(1 if k in (1,2) else -1)*.42,3.08,.1,.44)
    ogive(Cadre(t,0,0,0),0,-.52,0.,.42,.72,'Colombage')
    coque(t,.9,.9,[(3.08,.02),(3.86,.44)],'Ardoise')
    q.vertical(0,-.42,3.8,4.2,.014,'Or',.006,5)


p = city_parts()
eglise = Cadre(p,*EGLISE,sol(*EGLISE),ORIENT,.98)
saint_leu(eglise)
p.draw('Église Saint-Leu',0,0,0)


def beffroi(h):
    """The town's belfry: a squat medieval base, and on it the round bell tower of the 18th century under a bell-shaped dome."""
    b = city_parts()
    m, vieux = 'Craie', 'Craie patinée'
    a = .3*h
    b.block(0,0,.2*h,a,a,.42*h,m)
    for k in range(4):
        f = Cadre(b,0,0,0,k*pi/2)
        f.block(-.5*a,-.5*a,.19*h,.2*a,.2*a,.4*h,vieux)
        cintre = [(.13*a*cos(pi*i/8),-.51*a,.13*h+.13*a*sin(pi*i/8)) for i in range(9)]
        f.face([(-.13*a,-.51*a,.0),(.13*a,-.51*a,.0),*cintre],'Baie')
        for u in (-.22,.22):
            plat(f,u*a,-.51*a,.27*h,.09*a,.07*h,'Baie')
        balustrade(f,-.52*a,.52*a,-.5*a,.42*h,.03*h,.13*a,vieux)
    b.block(0,0,.41*h,1.12*a,1.12*a,.02*h,vieux)
    lathe(b,0,0,[(.42*h,.4*a),(.47*h,.4*a),(.475*h,.34*a),(.64*h,.33*a),(.645*h,.42*a),(.665*h,.42*a)],m,12,pi/12)
    for i in range(8):
        f = Cadre(b,0,0,0,i*pi/4)
        ogive(f,0,-.345*a,.49*h,.14*a,.13*h,'Baie')
        g = Cadre(b,0,0,0,(i+.5)*pi/4)
        g.block(0,-.36*a,.555*h,.06*a,.06*a,.17*h,vieux)
    lathe(b,0,0,[(.665*h,.37*a),(.7*h,.36*a),(.75*h,.31*a),(.79*h,.2*a),(.81*h,.13*a)],'Ardoise',12,pi/12)
    lathe(b,0,0,[(.81*h,.11*a),(.875*h,.1*a),(.88*h,.15*a),(.89*h,.15*a)],m,8)
    for i in range(4):
        plat(Cadre(b,0,0,0,i*pi/2),0,-.108*a,.82*h,.07*a,.045*h,'Baie')
    lathe(b,0,0,[(.89*h,.13*a),(.92*h,.1*a),(.95*h,.03*a),(1.*h,.006*a)],'Ardoise',8)
    b.block(.02*a,0,.985*h,.1*a,.012*a,.03*h,'Or')
    return b


def tour_perret(h):
    """The concrete tower by Auguste Perret: a slim square shaft of ribs and slots that steps back to an octagon, with a glass cube for the light."""
    b = city_parts()
    m, joint = 'Béton', 'Craie patinée'
    a = .125*h
    b.block(0,0,.07*h,1.5*a,1.5*a,.14*h,m)
    b.block(0,0,.14*h,1.6*a,1.6*a,.01*h,joint)
    b.block(0,0,.42*h,a,a,.6*h,m)
    for k in range(4):
        f = Cadre(b,0,0,0,k*pi/2)
        for u in (-.42,.42):
            f.block(u*a,-.5*a,.425*h,.17*a,.1*a,.59*h,m)
        for u in (-.2,.0,.2):
            for i in range(17):
                plat(f,u*a,-.505*a,(.152+.0335*i)*h,.12*a,.024*h,sort.choice(('smoke','cool','smoke','honey')))
        for u in (-.1,.1):
            f.block(u*a,-.5*a,.425*h,.045*a,.05*a,.59*h,m)
    b.block(0,0,.725*h,1.14*a,1.14*a,.012*h,joint)
    lathe(b,0,0,[(.73*h,.52*a),(.83*h,.5*a),(.832*h,.57*a),(.842*h,.57*a)],m,8,pi/8)
    lathe(b,0,0,[(.842*h,.38*a),(.92*h,.36*a),(.922*h,.43*a),(.93*h,.43*a)],m,8,pi/8)
    for i in range(8):
        f = Cadre(b,0,0,0,i*pi/4)
        plat(f,0,-.485*a,.745*h,.13*a,.07*h,'smoke')
        plat(f,0,-.355*a,.852*h,.1*a,.055*h,'smoke')
    b.block(0,0,.957*h,.42*a,.42*a,.05*h,'Verre de lanterne')
    for x in (-1,1):
        for y in (-1,1):
            b.block(.21*a*x,.21*a*y,.957*h,.035*a,.035*a,.054*h,m)
    b.block(0,0,.985*h,.5*a,.5*a,.008*h,m)
    b.vertical(0,0,.985*h,1.02*h,.02*a,'Acier',.008*a,5)
    return b


def gare(h):
    """The station beside the tower, long and low, with its glass roof over the square."""
    b = city_parts()
    b.block(0,0,h/2,5.2*h,1.2*h,h,'Béton')
    b.block(0,-.1*h,.98*h,5.4*h,1.5*h,.07*h,'Craie patinée')
    for i in range(13):
        plat(b,(i-6)*.38*h,-.61*h,.16*h,.22*h,.62*h,'honey' if i%3 else 'cool')
    return b


x, d = ville.spot(-8.3,.476)
ville.put(tour_perret(6.),x,d,.36,name='Tour Perret',haze=.09,flood=.2)
ville.put(gare(.62),x+2.4,d+1.4,.36,name='Gare',haze=.1)
ville.put(beffroi(5.2),*ville.spot(7.75,.4795),.3,name='Beffroi',haze=.07,flood=.4)
for u,t,h,look in ((-14.2,.476,3.5,dict(head='spire',wall='redbrick')),(-3.7,.4715,2.9,dict(head='needle',wall='stone')),(3.2,.471,2.6,dict(head='spire',wall='redbrick')),(12.4,.4735,3.2,dict(head='needle',wall='redbrick')),
                   (-19.,.4705,2.9,dict(head='spire',wall='stone')),(17.4,.4705,2.5,dict(head='spire',wall='redbrick'))):
    ville.put(bd.church(h,spires=1,trim='stone',roof='slate',cap='slate',clock=False,**look),*ville.spot(u,t),.6,flood=.25)
for u,t,h,w_,l,a,style in ((-20.6,.4682,2.,2.2,.8,.4,'slab'),(-16.4,.4678,2.4,1.,.9,.3,'slab'),(1.4,.4678,1.9,.85,.8,.4,'ribbon'),(10.6,.4678,1.8,1.8,.8,.35,'slab'),(15.,.4678,2.2,1.,.9,.3,'slab')):
    ville.put(bd.skyscraper(h,w_,l,style=style,tone='e4ddd1',pitch=.24,storey=.24,podium=False,lit=.24),*ville.spot(u,t),a,name='Quartiers sud')


def bati(x, d):
    """Where the kit may build: on the town's side of the river, behind the ground we lay ourselves."""
    return QUAI.near(x,d)[0] > (7.6 if QUAI.near(x,d)[1] > COIN else 1.9) and not a_nous(np.array([x]),np.array([d]))[0]


def quartier(x, d):
    if d < 34.:
        return ville.rng.choices(('old','quarter','park'),(3,3,.5))[0]
    if d > 70.:                                            # the town ends in gardens and fields
        return ville.rng.choices(('villas','park','field','copse'),(3,2,4,2))[0]
    return ville.rng.choices(('quarter','old','villas','park'),(6,2,2,1.4))[0]


# --- The other bank: the park and the citadel ------------------------------------------------------
terrain('Field',np.arange(17.,40.,.7),np.concatenate((np.arange(-16.,20.,.7),np.arange(20.,44.,.9))),rive_droite,lambda x,d: (PARC.near(x,d)[0] < .9)&vue(x,d,5.),'Pré')
ville.fill(quartier,walls=('f0e4cc','c98a6e','b8694f','ead9bd','c67f63','ddd2c0','a95f48','f3ead8'),roofs=('4f5a6d','5b677a','454f61','687488','566279','8a4f3c'),
           roof=('gable','hip','mansard'),old=('gable','gabled','hip','gable'),lit=.3,lamps=0,where=bati,fit=True,apron=.4,leafy=1.1,cypress=.12,floors=None,lawn='7f9455',crops=('8a9d55','a3a95e','6f8d4c','bcae66'),
           trees=('4a6638','63803f','3b5733','7d9149'),paving='bdae97')
ville.stats()

group('14  •  L’horizon')
plaine = bd.plain('Plateau picard',72,near=86.,far=176.,level=ville.base(86.)-.05,top=.4215,turn=.42,shrink=.38,cell=(10.5,7.2),haze=(.1,.4),paint=60.,fill=False)
plaine.river([(-62.,118.),(-44.,127.),(-30.,131.),(-17.,126.),(-7.,133.),(1.,139.),(-6.,148.),(-20.,152.)],3.4)   # ponds of the valley, with their poplars
bourgs = []
for u,t,h in ((-17.4,.4335,2.6),(-6.1,.4295,2.3),(-11.6,.4262,1.9),(2.6,.4285,2.2),(9.4,.431,2.5),(13.9,.4268,2.),(18.8,.4325,2.5),(-20.8,.4262,1.9)):
    x, d = plaine.spot(u,t)
    plaine.put(bd.church(h,wall='redbrick' if h > 2.1 else 'stone',trim='stone',roof='slate',cap='slate',head='spire',clock=False,storeys=2),x,d,.8,name='Clocher',flood=.25)
    bourgs.append((x,d))
champs = Random(1220)


def campagne(x, d):
    if any(((x-a)/5.)**2+((d-b-1.)/5.)**2 < 1. for a,b in bourgs):
        return 'villas'
    return champs.choices(('field','copse'),(10,1))[0]


plaine.fill(campagne,paving='8d9058',lamps=0,glow=.12,roofs=('4f5a6d','6b4f48','566279','7d4a3c'),walls=('efe6d6','c98a6e','b8694f'),leafy=.5,cypress=.3,
            crops=('ecc75c','dcb044','7c9c46','587f3a','bd9058','f0d886','8fa845','d2bd5a'),trees=('46643a','5c7a40','3a5535','71884a'))
poix = bd.hills('Plaine de Poix',[(-34,.34),(-26,.5),(-18,.3),(-11,.46),(-4,.3),(2,.4),(8,.28),(15,.5),(22,.32),(34,.44)],200.,.4225,haze=.32,sky=.08,seed=6,detail=.6,woods=('5f7d40','d3b856'),canopy=.03)
santerre = bd.hills('Santerre',[(-34,.42),(-24,.3),(-15,.44),(-8,.3),(0,.42),(7,.3),(14,.46),(22,.34),(34,.46)],232.,.4155,haze=.52,sky=.16,seed=4,detail=.6,woods=('768a58','cdb56c'),canopy=.02)
bd.hills('Vimeu',[(-34,.3),(-20,.42),(-9,.3),(3,.4),(12,.3),(24,.42),(34,.3)],262.,.4095,haze=.7,sky=.3,seed=9,detail=.5,woods=('9aa58c','b9b39a'),canopy=.01)
for k,(u,h) in enumerate(((-20.6,2.3),(-18.4,2.),(-16.6,2.3),(-14.4,2.1),(-12.4,2.3),(-6.7,1.9),(-5.1,2.1),(-3.5,1.9),(10.7,2.1),(12.6,2.3),(14.7,2.),(16.6,2.3),(18.7,2.1),(20.9,2.4))):
    x, d, z = (poix if k%2 == 0 else santerre).crest(u)     # the wind farms of the plateau
    bd.put(bd.turbine(h,angle=.3+.9*k,tone='fbf8f2'),f'Éoliennes {k}',x,d-.05,z-.08,.2,haze=.16 if k%2 == 0 else .3,paint=True,sky=.05)

# --- The crops -----------------------------------------------------------------------------------
group('15  •  Les cultures')
TONS = dict(ombre='35502c',vert='4d7438',tendre='74a04a',salade='a3c456',coeur='d0de8a',pourpre='6d2d3e',vin='96495b',poireau='4f7f73',glauque='8aae9a',ivoire='f1eeda',jaune='f8d03f',orange='f0902f',
            rouge='d93a2e',rose='e76b92',pâle='f6c3cf',violet='8f52a2',magenta='b22e6e',brun='5d3a22',paille='dcc385',blanc='fdf7ec')
CLE = {nom:i for i,nom in enumerate(TONS)}
feuilles = [foliage('Potager '+nom,ton) for nom,ton in TONS.items()]
basses, hautes = Batch(feuilles), Batch(feuilles)         # low crops painted on the soil, tall ones that stand free
TERRE = JARDIN+.125                                       # the top of a bed


class Plant:
    """A plant as a stencil of flat leaves, each in one tone. semer() copies it by the hundred."""
    def __init__(self):
        self.v, self.f, self.t = [], [], []

    def face(self, pts, ton):
        k = len(self.v)
        self.v += [tuple(p) for p in pts]
        self.f.append(tuple(range(k,len(self.v))))
        self.t.append(CLE[ton])

    def feuille(self, a, b, w, ton, creux=0., milieu=.55):
        """A leaf from a to b, w wide, its middle raised by creux."""
        a, b = Vector(a), Vector(b)
        s = (b-a).cross(up)
        s = s.normalized()*w/2 if s.length > 1e-5 else Vector((w/2,0,0))
        m = a.lerp(b,milieu)+up*creux
        self.face((a,m-s,b,m+s),ton)

    def fleur(self, c, r, ton, coeur=None, n=6, vers=(0.,-.7,.7), pointe=1., part=.5):
        """A blossom that looks towards vers. pointe < 1 cuts it into petals."""
        o = Vector(vers).normalized()
        e = o.cross(up).normalized()
        g, c = e.cross(o), Vector(c)
        ronde = lambda r, n, p, h: [c+o*h+(e*cos(-tau*i/n)+g*sin(-tau*i/n))*r*(1. if i%2 else p) for i in range(n)]
        self.face(ronde(r,n,pointe,0.),ton)
        if coeur:
            self.face(ronde(part*r,6,1.,.012),coeur)


def semer(lot, moules, x, d, z, taille=1., tour=None):
    """Copies of the stencils at the points (x, d, z), each turned and sized a little differently."""
    n = len(x)
    lequel, t = hasard.integers(len(moules),size=n), hasard.uniform(0.,tau,n) if tour is None else tour+hasard.normal(0.,.2,n)
    k, z = taille*hasard.uniform(.85,1.15,n), np.broadcast_to(z,n)
    for i,m in enumerate(moules):
        j = np.nonzero(lequel == i)[0]
        v, c, s, g = np.array(m.v), np.cos(t[j])[:,None], np.sin(t[j])[:,None], k[j][:,None]
        X, D, Z = x[j][:,None]+g*(c*v[:,0]-s*v[:,1]), d[j][:,None]+g*(s*v[:,0]+c*v[:,1]), z[j][:,None]+g*v[:,2]
        first = len(lot.vs)
        lot.vs.extend(map(tuple,np.stack((C*X+S*D,-S*X+C*D,Z),-1).reshape(-1,3).tolist()))
        for a in range(first,len(lot.vs),len(v)):
            lot.fs.extend(tuple(a+b for b in f) for f in m.f)
            lot.ids.extend(m.t)


def autour(n, ecart=.16):
    return [tau*i/n+hasard.uniform(-ecart,ecart) for i in range(n)]


def laitue(dehors, dedans, coeur):
    p = Plant()
    for n,r,z,h,w,ton in ((7,.17,.02,.05,.15,dehors),(5,.11,.05,.13,.12,dedans),(3,.05,.08,.17,.08,coeur)):
        for a in autour(n):
            e = r*hasard.uniform(.88,1.1)
            p.feuille((.02*cos(a),.02*sin(a),z),(e*cos(a),e*sin(a),h),w,ton,.03)
    return p


def chou(dehors, dessous, pomme):
    p = Plant()
    for i,a in enumerate(autour(7)):
        r = hasard.uniform(.19,.23)
        p.feuille((.03*cos(a),.03*sin(a),.03),(r*cos(a),r*sin(a),.15),.18,(dehors,dessous)[i%2],.02,.62)
    tours = [[(r*cos(tau*i/6),r*sin(tau*i/6),z) for i in range(6)] for r,z in ((.07,.06),(.1,.12),(.055,.185))]
    for a,b in zip(tours,tours[1:]):
        for i in range(6):
            p.face((a[i],a[(i+1)%6],b[(i+1)%6],b[i]),pomme)
    p.face(tours[-1],pomme)
    return p


def poireau():
    p = Plant()
    p.face([(-.022,0,0),(.022,0,0),(.022,0,.1),(-.022,0,.1)],'ivoire')
    for i in range(6):                                     # a fan of long blades
        s, h = (-1,1)[i%2], .2+.05*i
        a, b, c = Vector((0,0,.08+.012*i)), Vector((s*(.13-.018*i),0,h)), Vector((s*(.25-.034*i),hasard.uniform(-.04,.04),h+.03*(i-2)))
        w = Vector((.02,.014,.012))
        p.face((a-w,a+w,b+w,b-w),('poireau','glauque')[i%2])
        p.face((b-w,b+w,c),('glauque','poireau')[i%3 == 0])
    return p


def fanes(ton, clair, h=.26):
    """Carrots, parsley and the like: a feathery tuft."""
    p = Plant()
    for i,a in enumerate(autour(9)):
        r = (.06,.13,.1)[i%3]
        p.feuille((0,0,.02),(r*cos(a),r*sin(a),h*(.7,.85,1.)[i%3]),.06,(ton,clair)[i%2],.03,.7)
    return p


def dahlia(tons, h=.4, feuillage=('ombre','vert','vert'), n=6, r=.078):
    p = Plant()
    for i,a in enumerate(autour(8)):
        e, z = hasard.uniform(.1,.18), h*(.14+.6*i/8)
        p.feuille((0,0,z*.7),(e*cos(a),e*sin(a),z+.05),.13,feuillage[i%3],.03)
    for i,a in enumerate(autour(n)):
        e = (.05,.13)[i%2]
        c = e*cos(a), e*sin(a)-.03, h*hasard.uniform(.78,1.1)
        ton, coeur = tons[i%len(tons)]
        p.fleur(c,r*hasard.uniform(.85,1.12),ton,coeur,7,(hasard.normal(0.,.35),-.75,hasard.uniform(.35,.95)))
    return p


def souci(tons, h=.17):
    """A low cushion of flowers."""
    p = Plant()
    for i,a in enumerate(autour(6)):
        p.feuille((0,0,.03),(.12*cos(a),.12*sin(a),h*.6),.1,('vert','tendre')[i%2],.02)
    for i,a in enumerate(autour(6)):
        e = (.045,.11)[i%2]
        p.fleur((e*cos(a),e*sin(a),h*hasard.uniform(.8,1.1)),.045,*tons[i%len(tons)],5,(hasard.normal(0.,.3),-.6,.8))
    return p


def tournesol(h):
    p = Plant()
    for a in (.4,.4+pi/2):
        w = Vector((.016*cos(a),.016*sin(a),0))
        p.face((-w,w,w+up*h,-w+up*h),'vert')
    for i,a in enumerate(autour(6)):
        z, e = h*(.22+.1*i), .24-.02*i
        p.feuille((0,0,z),(e*cos(a),e*sin(a),z+.02),.17,('vert','ombre','tendre')[i%3],.05)
    vers, c = (hasard.normal(0.,.22),-.9,hasard.uniform(.12,.4)), (0.,-.04,h)
    r = hasard.uniform(.15,.19)
    p.fleur(c,r,'jaune','brun',26,vers,.74,.5)
    return p


def courge():
    """The leaves of a pumpkin on their stalks."""
    p = Plant()
    for i,a in enumerate(autour(4,.4)):
        e, z, r = hasard.uniform(.06,.24), hasard.uniform(.07,.2), hasard.uniform(.11,.15)
        p.fleur((e*cos(a),e*sin(a),z),r,('vert','ombre','tendre','vert')[i],None,7,(hasard.normal(0.,.3),hasard.normal(-.35,.25),1.))
    if hasard.random() < .4:
        p.fleur((.05,-.06,.17),.06,'jaune','orange',5)
    return p


def tuteur(h, fruits, vert_='vert'):
    """Tomatoes or beans on a stake."""
    p = Plant()
    w = Vector((.012,0,0))
    p.face((-w,w,w+up*(h+.1),-w+up*(h+.1)),'paille')
    for i,a in enumerate(autour(12,.5)):
        z = h*(.1+.85*i/12)
        p.feuille((0,0,z),(.15*cos(a),.15*sin(a),z+.02),.12,(vert_,'ombre','tendre')[i%3],.03)
    for i in range(6):
        a = hasard.uniform(-2.8,-.3)
        p.fleur((.1*cos(a),.1*sin(a),h*(.16+.13*i)),.042,fruits[i%len(fruits)],None,6,(0.,-1.,.3))
    return p


def herbe(h, tons=('tendre','vert','paille')):
    p = Plant()
    for i,a in enumerate(autour(6,.4)):
        e = h*hasard.uniform(.15,.5)
        w = Vector((-.012*sin(a),.012*cos(a),0))
        p.face((-w,w,Vector((e*cos(a),e*sin(a),h*hasard.uniform(.65,1.)))),tons[i%len(tons)])
    return p


ROUGES, JAUNES, ROSES = (('rouge','orange'),('magenta','rose')), (('jaune','blanc'),('orange','jaune')), (('rose','pâle'),('pâle','blanc'),('magenta','pâle'))
# Each crop: its stencils, the distance of the plants across and along, the batch, and whether they keep facing us.
CULTURES = dict(
    laitue=([laitue('salade','salade','coeur') for _ in range(4)],.36,basses,None), pâle=([laitue('salade','coeur','ivoire') for _ in range(4)],.36,basses,None),
    batavia=([laitue('pourpre','vin','tendre') for _ in range(4)],.36,basses,None), chou=([chou('poireau','glauque','coeur') for _ in range(3)],.46,basses,None),
    choufleur=([chou('vert','glauque','ivoire') for _ in range(3)],.46,basses,None), chourouge=([chou('poireau','violet','pourpre') for _ in range(3)],.46,basses,None),
    poireau=([poireau() for _ in range(4)],.34,hautes,0.), carotte=([fanes('vert','tendre') for _ in range(4)],.27,basses,None), persil=([fanes('tendre','salade',.2) for _ in range(4)],.25,basses,None),
    rouges=([dahlia(ROUGES) for _ in range(5)],.37,hautes,0.), jaunes=([dahlia(JAUNES) for _ in range(5)],.37,hautes,0.), roses=([dahlia(ROSES) for _ in range(5)],.37,hautes,0.),
    violets=([dahlia((('violet','pâle'),('blanc','jaune'),('magenta','rose'))) for _ in range(5)],.37,hautes,0.), bouquet=([dahlia((a,b)) for a in ROUGES+JAUNES for b in ROSES[:2]],.37,hautes,0.),
    souci=([souci((('orange','jaune'),('jaune','orange'))) for _ in range(4)],.27,basses,0.), zinnia=([souci((('rouge','jaune'),('rose','jaune'),('blanc','jaune'),('magenta','orange')),.2) for _ in range(5)],.27,basses,0.),
    tournesol=([tournesol(h) for h in (.92,1.02,1.1,1.16,1.24)],.5,hautes,0.), courge=([courge() for _ in range(5)],.4,basses,0.),
    tomate=([tuteur(.62,('rouge','orange','rouge')) for _ in range(4)],.4,hautes,0.), haricot=([tuteur(.9,('rouge','blanc'),'tendre') for _ in range(4)],.36,hautes,0.))


def coupe(p, a, b, c):
    """The part of a polygon where a*x+b*y <= c."""
    out = []
    for q,r in zip(p,p[1:]+p[:1]):
        s, t = a*q[0]+b*q[1]-c, a*r[0]+b*r[1]-c
        if s <= 0.:
            out.append(q)
        if s*t < 0.:
            out.append(entre(q,r,s/(s-t)))
    return out


couches = ([],[],[])


def lit(nom, x0, x1, d0, d1, culture=None, taille=1., rang=1., manque=.04, terre=0, bord=.5):
    """A bed of soil on an island, with a crop in rows. rang widens the distance between the rows."""
    ile = ILES[nom]
    p = [tuple(q) for q in ile.rentre(bord).tolist()]
    for cote in ((1.,0.,x1),(-1.,0.,-x0),(0.,1.,d1),(0.,-1.,-d0)):
        p = coupe(p,*cote) if p else p
    if len(p) < 3:
        return
    q = np.array(p)
    v = np.roll(q,-1,0)-np.roll(q,1,0)
    out = q+np.stack((v[:,1],-v[:,0]),1)/np.maximum(1e-6,np.hypot(*v.T))[:,None]*.09
    vs, fs, ids = couches
    k, n = len(vs), len(q)
    vs += [tuple(xyz(a,b,TERRE)) for a,b in q.tolist()]+[tuple(xyz(a,b,JARDIN+.01)) for a,b in out.tolist()]
    fs += [tuple(range(k,k+n))]+[(k+n+i,k+n+(i+1)%n,k+(i+1)%n,k+i) for i in range(n)]
    ids += [terre]*(n+1)
    if culture:
        moules, pas, lot, tour = CULTURES[culture]
        pas *= taille
        large = max(1,round((x1-x0-.1)/(pas*rang)))
        xs, ds = x0+(x1-x0)*(np.arange(large)+.5)/large, np.arange(d0+.5*pas,d1,pas)
        X, D = (g.ravel() for g in np.meshgrid(xs,ds,indexing='ij'))
        X, D = X+hasard.normal(0.,.025,X.shape), D+hasard.normal(0.,.04,X.shape)
        ok = (ile.dedans(X,D) > bord+.1)&(hasard.random(X.shape) > manque)&(vue(X,D,1.5)|(X > 0.)&vue(X,D,3.6))&(D > -53.5)
        semer(lot,moules,X[ok],D[ok],TERRE-.005,taille,tour)


# In the middle of the picture, round the basin.
lit('I',-4.8,2.,-40.6,-34.2,'courge',1.15,1.05,.3)
for x0,x1,quoi in ((-4.8,-3.7,'laitue'),(-3.35,-2.25,'batavia'),(-1.9,-.8,'pâle'),(-.45,.65,'chourouge'),(1.,1.9,'souci')):
    lit('I',x0,x1,-33.3,-26.6,quoi,1.12)
for x0,x1,quoi in ((-7.9,-6.8,'roses'),(-9.3,-8.25,'laitue'),(-10.75,-9.65,'poireau'),(-12.4,-11.1,'tournesol')):
    lit('H',x0,x1,-38.1,-31.1,quoi,1.1)
for x0,x1,quoi in ((-7.7,-6.8,'zinnia'),(-9.1,-8.05,'poireau'),(-10.5,-9.45,'batavia'),(-12.5,-10.85,'tomate')):
    lit('H',x0,x1,-30.6,-23.9,quoi,1.08)
for x0,x1,quoi in ((6.2,7.6,'jaunes'),(7.95,9.05,'batavia'),(9.4,10.45,'choufleur'),(10.8,12.2,'courge')):
    lit('J',x0,x1,-37.,-31.3,quoi,1.1)
for x0,x1,quoi in ((6.1,7.3,'rouges'),(7.65,8.7,'laitue'),(9.05,10.1,'poireau'),(10.45,12.6,'tournesol')):
    lit('J',x0,x1,-30.8,-24.8,quoi,1.08)
# Below the houses, with the rows across.
for d0,d1,quoi in ((-14.3,-13.5,'souci'),(-13.1,-12.3,'laitue'),(-11.9,-11.1,'bouquet')):
    lit('B',-1.4,3.1,d0,d1,quoi,.95,1.)
for d0,d1,quoi in ((-15.2,-14.4,'zinnia'),(-14.,-13.2,'poireau'),(-12.8,-12.,'batavia')):
    lit('A',-9.,-4.8,d0,d1,quoi,.95)
lit('C',7.8,12.8,-14.2,-13.5,'zinnia',.95)
for x0,x1,quoi in ((-16.5,-15.5,'chou'),(-15.1,-14.1,'violets')):
    lit('D',x0,x1,-15.4,-10.3,quoi)
# The outer islands.
for x0,x1,quoi in ((-25.4,-24.2,'carotte'),(-23.8,-22.6,'jaunes'),(-22.2,-21.,'laitue')):
    lit('E',x0,x1,-14.6,-9.2,quoi)
for x0,x1,quoi in ((-24.2,-22.9,'tomate'),(-22.5,-21.3,'poireau'),(-20.9,-19.7,'rouges'),(-19.3,-18.3,'batavia')):
    lit('K',x0,x1,-28.2,-18.8,quoi,1.05)
lit('L',-24.8,-15.8,-41.4,-38.6,'courge',1.15,1.05,.3)
for x0,x1,quoi in ((15.7,17.4,'roses'),(17.8,19.,'chou'),(19.4,21.1,'jaunes'),(21.5,22.7,'laitue'),(23.1,24.4,'violets')):
    lit('O',x0,x1,-37.3,-29.,quoi,1.1)
for x0,x1,quoi in ((-37.,-35.6,'laitue'),(-35.2,-33.8,'jaunes'),(-33.4,-32.,'poireau'),(-31.6,-30.2,'roses'),(-29.8,-28.4,'chou')):
    lit('R',x0,x1,-29.4,-16.,quoi,1.2)
for x0,x1,quoi in ((28.2,29.6,'jaunes'),(30.,31.4,'poireau'),(31.8,33.2,'rouges'),(33.6,35.,'laitue'),(35.4,36.8,'violets')):
    lit('S',x0,x1,-29.,-16.,quoi,1.2)
for x0,x1,quoi in ((-36.6,-35.,'persil'),(-34.4,-32.8,'roses'),(-32.2,-30.6,'chou'),(-30.,-28.4,'jaunes')):
    lit('F',x0,x1,-13.6,-5.6,quoi,1.1)
# Nearest to us: at the lower edge of wide and square screens.
for x0,x1,quoi in ((2.2,3.7,'laitue'),(4.1,5.5,'rouges'),(5.9,7.3,'choufleur'),(7.7,9.1,'roses'),(9.5,10.8,'batavia'),(11.2,12.5,'jaunes')):
    lit('T',x0,x1,-55.5,-42.,quoi,1.25)
for x0,x1,quoi in ((-12.6,-11.3,'jaunes'),(-10.9,-9.6,'chou'),(-9.2,-7.9,'zinnia'),(-7.5,-6.1,'laitue')):
    lit('U',x0,x1,-55.5,-42.1,quoi,1.2)
for x0,x1,quoi in ((-26.4,-24.6,'tournesol'),(-24.2,-22.6,'laitue'),(-22.2,-20.4,'roses'),(-20.,-18.4,'poireau'),(-18.,-16.,'rouges')):
    lit('M',x0,x1,-55.5,-45.2,quoi,1.25)
for x0,x1,quoi in ((15.6,17.,'poireau'),(17.4,19.,'violets'),(19.4,20.8,'laitue'),(21.2,22.8,'jaunes'),(23.2,25.,'tournesol')):
    lit('P',x0,x1,-55.5,-41.2,quoi,1.25)
mesh('Worked earth',couches[0],couches[1],['Terre','Terre fraîche'],False,couches[2])

# Long grass and weeds along the shores.
haut, ras = [herbe(h) for h in (.24,.3,.36,.44)], [herbe(h,('tendre','salade','vert')) for h in (.12,.15,.18)]
for nom,ile in ILES.items():
    for lot,moules,n,o0,o1 in ((hautes,haut,1.1,.05,.32),(basses,ras,3.4,.12,.5)):
        s = hasard.uniform(0.,len(ile.p),round(n*len(ile.p)))
        i, f = s.astype(int), (s%1.)[:,None]
        p = ile.p[i]*(1-f)+ile.q[i]*f-ile.n[i]*hasard.uniform(o0,o1,len(s))[:,None]
        ok = (p[:,1] > -54.)&(vue(p[:,0],p[:,1],1.5)|(p[:,0] > 0.)&vue(p[:,0],p[:,1],3.6))
        semer(lot,moules,p[ok,0],p[ok,1],JARDIN+.045,1.)
basses.flush('Ground cover • potager')
hautes.flush('Terrace flowers • potager')

# --- Gardeners, sheds, footbridges and tools ----------------------------------------------------------
group('16  •  Cabanes et passerelles')
for name,tone,shade in (('Citrouille','e8822a','bd5a14'), ('Potimarron','d4552a','a63c1a'), ('Courge bleue','a3b3a2','7c8f80'), ('Pâtisson','f0c750','cf9c2c')):
    surface(name,tone,.5,texture=(shade,(5.,5.,3.),.004))
habits = '4a6fa5','c9483a','f0e7d6','56805a','e0a53f','7b4f73','35506e','d98a62','a9c0cc','f5efe2'
peaux = 'eebb92','d79c70','f2c9a6','a36a45'
vie = Random(1220)


def boule(q, u, v, z, r, ton, n=6, plat_=.85):
    lathe(q,u,v,[(z-plat_*.8*r,.55*r),(z,r),(z+plat_*.72*r,.66*r),(z+plat_*r,.16*r)],ton,n,vie.random())


def citrouille(q, u, v, z, r, ton='Citrouille', cotes=9, haut=.72):
    """A ribbed pumpkin with its stalk."""
    t = vie.random()
    rings(q,[[(u+r*f*(1. if i%2 else .87)*cos(t+pi*i/cotes),v+r*f*(1. if i%2 else .87)*sin(t+pi*i/cotes),z+haut*r*h) for i in range(2*cotes)]
             for h,f in ((0.,.5),(.4,.93),(1.,1.),(1.55,.82),(1.85,.42),(1.8,.1))],ton)
    q.tube((u,v,z+1.75*haut*r),(u+.2*r,v-.1*r,z+2.3*haut*r),.1*r,'Planche',.07*r,5)


def personne(p, x, d, z, turn=0., h=.9, mains=((-.3,-.06,.95),(.3,-.06,.95)), haut=None, bas=None, chapeau='Paille', pose='debout', tablier=None):
    """Somebody who looks to -v, h tall. mains are the places of the hands, for a person of 1.75."""
    q = Cadre(p,x,d,z,turn,h/1.75)
    haut, bas, peau = haut or vie.choice(habits), bas or vie.choice(('35456b','4a4038','5d5a49','2f3f54')), vie.choice(peaux)
    buste, av = 0., 0.
    if pose == 'assis':
        for s in (-1,1):
            q.tube((s*.1,.02,.0),(s*.11,-.42,.04),.09,bas,.08,5)
            q.tube((s*.11,-.42,.04),(s*.11,-.45,-.42),.075,bas,.06,5)
        buste = -.86
    else:
        for s in (-1,1):
            q.tube((s*.12,.03*s,0.),(s*.09,0.,.9),.08,bas,.1,5)
            q.block(s*.12,.03*s-.05,.035,.1,.24,.07,'Goudronné')
    if pose == 'penché':
        av = -.5
    lathe_ = [(.84,.17,0.),(1.02,.175,.1),(1.3,.2,.6),(1.44,.12,.95),(1.5,.07,1.05)]
    rings(q,[[(r*1.12*cos(tau*i/8),av*f*.9+r*.8*sin(tau*i/8),w+buste-(.32*f if av else 0.)) for i in range(8)] for w,r,f in lathe_],haut)
    if tablier:
        q.face([(-.15,-.16,.45),(.15,-.16,.45),(.12,-.165,1.28),(-.12,-.165,1.28)],tablier)
    epaule, tete = 1.38+buste-(.24 if av else 0.), (av*1.12,1.62+buste-(.36 if av else 0.))
    for s,(a,b,c) in zip((-1,1),mains):
        coude = .5*(s*.24+a)+s*.09, .5*(av*.8+b)+.03, .5*(epaule+c)-.05
        q.tube((s*.2,av*.8,epaule),coude,.06,haut,.052,5)
        q.tube(coude,(a,b,c),.05,haut,.036,5)
        lathe(q,a,b,[(c-.045,.03),(c,.05),(c+.045,.03)],peau,5)
    v, w = tete
    lathe(q,0.,v,[(w-.13,.055),(w-.04,.1),(w+.05,.105),(w+.12,.07)],peau,8)
    if chapeau:
        lathe(q,0.,v,[(w+.035,.27),(w+.06,.26),(w+.075,.125),(w+.17,.1),(w+.185,.04)],chapeau,10)
        lathe(q,0.,v,[(w+.066,.135),(w+.1,.128)],'Bois lie-de-vin',10,caps=False)
    else:
        lathe(q,0.,v+.02,[(w+.0,.115),(w+.08,.12),(w+.14,.06)],vie.choice(('4a3427','2c2420','c39a6a','8a5a3a')),7)
    return q


def cageot(q, u, v, z, w=.44, l=.36, h=.17, quoi='salade', turn=0.):
    """A slatted crate and what is in it."""
    f = Cadre(q,u,v,z,turn)
    f.block(0,0,h/2,w,l,h,'Cageot')
    for k in range(4):
        g, (a,b) = Cadre(f,0,0,0,k*pi/2), ((l,w) if k%2 else (w,l))
        plat(g,0,-b/2-.004,.3*h,.9*a,.09*h,'Fond de barque')
        plat(g,0,-b/2-.004,.62*h,.9*a,.09*h,'Fond de barque')
    r = vie
    if quoi == 'citrouille':
        for i,s in enumerate((-1,1)):
            citrouille(f,s*.24*w,r.uniform(-.03,.03),h-.03,.23*w,('Citrouille','Potimarron')[i],7)
    elif quoi in ('tomate','pomme','aubergine'):
        tons = dict(tomate=('d8352b','e0482f'),pomme=('c93a34','d8c04a'),aubergine=('4b2a55','5b3466'))[quoi]
        for i in range(4):
            for j in range(3):
                boule(f,(i-1.5)*.22*w,(j-1)*.29*l,h+.02+.02*((i+j)%2),.052,tons[(i+j)%2],5)
    elif quoi in ('salade','batavia','choufleur'):
        dehors, coeur = dict(salade=('8fb84a','c9dc80'),batavia=('7a3345','a2566a'),choufleur=('6f9a5a','f3efdc'))[quoi]
        for i in (-1,1):
            for j in (-1,1):
                a, b = i*.24*w, j*.24*l
                lathe(f,a,b,[(h-.03,.05),(h+.05,.115),(h+.07,.085)],dehors,7,r.random())
                lathe(f,a,b,[(h+.02,.08),(h+.1,.07),(h+.125,.02)],coeur,7,r.random())
    elif quoi == 'poireau':
        for i in range(5):
            a = (i-2)*.19*w
            f.tube((a,-.62*l,h+.03),(a,-.1*l,h+.05),.03,'f1eeda',.032,5)
            f.tube((a,-.1*l,h+.05),(a+r.uniform(-.05,.05),.85*l,h+.12),.036,'5c8a78',.075,4)
    elif quoi in ('carotte','radis'):
        ton = dict(carotte='e8792a',radis='d63a63')[quoi]
        for i in range(6):
            a = (i-2.5)*.16*w
            f.tube((a,-.55*l,h+.02),(a,.02,h+.05),.008,ton,.036,5)
            f.tube((a,.02,h+.05),(a+r.uniform(-.05,.05),.7*l,h+.13),.02,'5f8f45',.07,4)


def seau(q, u, v, z, tons, n=9, h=.36, soleil=False):
    """A bucket of cut flowers."""
    lathe(q,u,v,[(z,.085),(z+.2,.115),(z+.215,.115)],'Zinc clair',8)
    lathe(q,u,v,[(z+.2,.1),(z+.3,.15),(z+.36,.09)],'4f7c3c',7)
    for i in range(n):
        a, e = 2.4*i, .17*sqrt((i+.6)/n)
        x, y, w = u+e*cos(a), v+e*sin(a), z+h+.12*(1-e/.17)+vie.uniform(-.02,.03)
        ton = tons[i%len(tons)]
        if soleil:
            r = .085
            q.face([(x+r*(1. if j%2 else .72)*cos(tau*j/18),y-.03+.012*sin(tau*j/18),w+.07+r*(1. if j%2 else .72)*sin(tau*j/18)) for j in range(18)],ton)
            q.face([(x+.045*cos(tau*j/7),y-.042,w+.07+.045*sin(tau*j/7)) for j in range(7)],'5d3a22')
        else:
            lathe(q,x,y,[(w-.03,.02),(w+.01,.062),(w+.04,.05),(w+.055,.015)],ton,7)


def cabane(p, x, d, turn, w=1.9, l=1.45, h=1.1, porte='Bois vert', toit='Tuile rouge', mur='Goudronné', lampe=True):
    """A tarred garden shed under red tiles."""
    q = Cadre(p,x,d,JARDIN+.05,turn)
    q.block(0,0,h/2-.1,w,l,h+.2,mur)
    for k in range(4):
        f, (a,b) = Cadre(q,0,0,0,k*pi/2), ((l,w) if k%2 else (w,l))
        n = round(a/.17)
        for i in range(n+1):                               # cover strips over the joints
            f.block((i/n-.5)*(a-.03),-b/2-.006,h/2-.04,.028,.02,h+.06,'Coque noire')
    batiere(q,w,l,h,.56*l,toit,mur,.16,.12,'Planche grise',.05)
    f = Cadre(q,0,0,0,0)
    y = -l/2
    plat(f,-.24*w,y-.02,0.,.46,.86,'Bois blanc')
    plat(f,-.24*w,y-.026,0.,.38,.8,porte)
    croisee(f,.2*w,y-.012,.42,.44,.4,'Bois blanc',2,porte)
    f.block(.2*w,y-.07,.36,.62,.1,.09,'Planche')            # a box of geraniums
    for i in range(7):
        boule(f,.2*w+(i-3)*.085,y-.08,.44+.02*(i%2),.05,('d8352b','e76b92')[i%2],5)
    f.tube((-.46*w,y-.16,0.),(-.44*w,y-.02,1.02),.014,'Planche',n=4)   # a spade and a rake
    f.block(-.46*w,y-.165,.06,.13,.02,.17,'Acier')
    f.tube((.47*w,y-.2,0.),(.45*w,y-.05,.84),.012,'Planche',n=4)
    f.block(.45*w,y-.05,.84,.24,.025,.03,'Acier')
    lathe(f,.0,y-.06,[(.78,.045),(.86,.05),(.88,.02)],'Verre de lanterne',6)
    if lampe:
        a, b, c = q.point(0.,y-.3,.7)
        feu('Cabane • lampe',a,b,c,24.,.08,'ffc07a')
    plots.reserve(x,d,w+.7,l+.9,turn,fixed=True)
    return q


def passerelle(p, a, b, large=.78, fleche=.8, ton='Peinture blanche', n=20):
    """A humped footbridge between two gardens, high enough for the boats."""
    L = hypot(b[0]-a[0],b[1]-a[1])
    q = Cadre(p,.5*(a[0]+b[0]),.5*(a[1]+b[1]),JARDIN+.03,atan2(b[1]-a[1],b[0]-a[0]))
    z = lambda u: fleche*(1-(2*u/L)**2)+.05
    us = np.linspace(-L/2,L/2,n+1)
    for u,v in zip(us,us[1:]):
        planche(q,[(u+.012,-large/2,z(u)),(v-.012,-large/2,z(v)),(u+.012,large/2,z(u)),(v-.012,large/2,z(v))],('Planche','Planche grise')[round(7*u)%2],.035)
    for s in (-1,1):
        y = s*(large/2-.05)
        for u,v in zip(us,us[1:]):
            q.tube((u,y,z(u)-.05),(v,y,z(v)-.05),.05,'Pieu',n=4)
            for h,r in ((.27,.016),(.52,.024)):
                q.tube((u,s*large/2,z(u)+h),(v,s*large/2,z(v)+h),r,ton,n=4)
        for u in us[1:-1:3]:
            q.vertical(u,s*large/2,z(u)-.06,z(u)+.56,.024,ton,n=5)
        for u in (-.24*L,.24*L):                           # two pairs of posts in the water
            q.vertical(u,y,-1.4,z(u)-.04,.045,'Pieu',n=6)
    return q, z


def brouette(p, x, d, turn):
    """A wheelbarrow full of pumpkins."""
    q = Cadre(p,x,d,JARDIN+.05,turn)
    q.tube((.42,-.03,.15),(.42,.03,.15),.15,'Goudronné',n=10)
    rings(q,[[(s*a+.02,t*b,h) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,a,b in ((.2,.24,.17),(.42,.36,.25))],'Bois vert')
    for s in (-1,1):
        q.tube((.42,s*.07,.15),(-.72,s*.22,.36),.018,'Planche',n=4)
        q.tube((-.2,s*.18,.0),(-.2,s*.18,.26),.018,'Planche',n=4)
    for u,v,r in ((-.14,-.07,.14),(.14,.03,.15),(-.02,.12,.12),(.02,-.06,.12)):
        citrouille(q,u,v,.3+.14*(r < .13),r,vie.choice(('Citrouille','Potimarron','Citrouille')),7)


def epouvantail(p, x, d):
    """A scarecrow with a straw hat."""
    q = Cadre(p,x,d,TERRE,.2)
    q.vertical(0,0,0,1.24,.025,'Pieu',n=5)
    q.tube((-.44,0,.92),(.44,0,.92),.022,'Pieu',n=4)
    rings(q,[[(r*1.25*cos(tau*i/8),r*.75*sin(tau*i/8),h) for i in range(8)] for h,r in ((.36,.24),(.62,.17),(.94,.16),(1.,.06))],'3f6f9a')
    for s in (-1,1):
        q.tube((s*.12,0,.92),(s*.4,0,.88),.075,'3f6f9a',.06,6)
        q.tube((s*.4,0,.88),(s*.54,0,.82),.04,'Paille',.07,5)
    lathe(q,0,0,[(1.02,.05),(1.08,.095),(1.17,.09),(1.22,.05)],'Toile de jute',8)
    lathe(q,0,0,[(1.15,.23),(1.17,.22),(1.19,.11),(1.3,.07)],'Paille',9)


def tonneau(q, u, v, z, r=.2, h=.5, ton='3f6f9a'):
    lathe(q,u,v,[(z,.9*r),(z+.33*h,r),(z+.66*h,r),(z+h,.9*r),(z+h,.78*r),(z+h-.05,.76*r)],ton,10)
    for t in (.3,.7):
        lathe(q,u,v,[(z+t*h-.02,1.03*r),(z+t*h+.02,1.03*r)],'Fonte',10,caps=False)


def arrosoir(q, u, v, z, ton='Zinc clair'):
    lathe(q,u,v,[(z,.08),(z+.17,.075)],ton,8)
    q.tube((u+.05,v,z+.04),(u+.24,v,z+.2),.018,ton,.012,4)
    q.tube((u+.24,v,z+.2),(u+.27,v,z+.23),.018,ton,.045,6)
    q.tube((u-.07,v,z+.06),(u,v,z+.26),.012,ton,n=4)


def banc(q, u, v, z, turn=0., ton='Planche', w=1.):
    f = Cadre(q,u,v,z,turn)
    f.block(0,0,.24,w,.24,.035,ton)
    f.block(0,.13,.42,w,.03,.14,ton)
    for s in (-.4,.4):
        f.block(s*w,.02,.12,.05,.22,.24,'Pieu')
        f.block(s*w,.135,.34,.04,.025,.3,'Pieu')


def ruche(q, u, v, z, ton):
    for s in (-.1,.1):
        q.block(u+s,v,z+.06,.04,.24,.14,'Pieu')
    q.block(u,v,z+.26,.32,.3,.28,ton)
    q.block(u,v,z+.45,.3,.28,.12,'Toile')
    q.block(u,v,z+.53,.37,.35,.04,'Zinc clair')
    q.block(u,v-.155,z+.15,.2,.02,.03,'Baie')


def poule(p, x, d, a, ton, k=.34):
    q = Cadre(p,x,d,JARDIN+.06,a,k)
    rings(q,[[(u+r*1.3*cos(tau*i/7),r*sin(tau*i/7),z) for i in range(7)] for z,r,u in ((.16,.1,0.),(.32,.24,0.),(.52,.2,-.04),(.62,.06,-.1))],ton)
    q.tube((.18,0,.42),(.32,0,.72),.12,ton,.08,6)
    q.block(.33,0,.82,.14,.03,.1,'d8352b')
    q.block(.43,0,.71,.1,.04,.04,'e0a13a')
    q.tube((-.2,0,.5),(-.42,0,.78),.1,ton,.05,5)
    for s in (-1,1):
        q.tube((0,s*.08,0),(0,s*.08,.2),.02,'e0a13a',n=3)


def serre(p, x, d, turn, l=3.6, r=.78):
    """A tunnel of white sheeting over hoops."""
    q = Cadre(p,x,d,JARDIN+.04,turn)
    arc = [(r*cos(pi*i/12),1.12*r*sin(pi*i/12)) for i in range(13)]
    for (a,b),(c,e) in zip(arc,arc[1:]):
        q.face([(a,-l/2,b),(a,l/2,b),(c,l/2,e),(c,-l/2,e)],'Toile')
    q.face([(a,-l/2,b) for a,b in arc],'Toile')
    for i in range(7):
        v = -l/2+.0+i*l/6
        for (a,b),(c,e) in zip(arc,arc[1:]):
            q.tube((1.012*a,v,1.012*b),(1.012*c,v,1.012*e),.016,'Acier',n=4)
    plat(q,0,-l/2-.012,.0,.62,.66,'Bois vert')
    plat(q,0,-l/2-.018,.34,.46,.26,'cool')


def ponton(p, x, d, turn, l=1.8, w=.8):
    """A landing stage of old boards. It runs out from the shore towards -v."""
    q = Cadre(p,x,d,JARDIN,turn)
    n = round(l/.16)
    for i in range(n):
        q.block(0,.35-(i+.5)*l/n,.06,w,.9*l/n,.035,('Planche grise','Planche','Pieu','Planche grise')[i*7%4])
    for s in (-1,1):
        q.block(s*.38*w,.35-l/2,.0,.06,l-.04,.08,'Pieu')
        for v in (.1-l,.3-l/2):
            q.vertical(s*.46*w,v+.35,-1.2,.3,.04,'Pieu',.034,6)
    return q


p = city_parts()
cabanes = [cabane(p,-11.1,-21.3,.22,2.,1.5,1.15,'Bois bleu'), cabane(p,10.4,-20.6,-.2,2.05,1.5,1.15,'Bois vert'), cabane(p,4.05,-12.3,-.12,1.5,1.15,.92,'Bois jaune',lampe=True),
           cabane(p,-12.75,-12.4,.3,1.7,1.35,1.05,'Bois rouge'), cabane(p,-22.2,-11.,.1,1.7,1.3,1.,'Bois turquoise',lampe=False), cabane(p,-17.4,-20.2,.5,1.9,1.45,1.1,'Bois blanc'),
           cabane(p,22.6,-17.4,-.35,1.9,1.4,1.1,'Bois bleu'), cabane(p,-18.2,-33.4,.35,1.9,1.45,1.1,'Bois vert',lampe=False)]
PONTS = [passerelle(p,(-5.35,-12.5),(-1.,-12.7)), passerelle(p,(1.2,-31.1),(6.9,-30.7),.86,.95,'Bois vert',24), passerelle(p,(12.,-22.4),(16.2,-22.),.78,.7,'Peinture blanche'),
         passerelle(p,(-16.,-24.3),(-12.2,-24.),.78,.6,'Bois bleu')]
for q,z in PONTS:
    for u in (-1.,1.):
        a, b, _ = q.point(u*1.9,0.)
        plots.reserve(a,b,1.,1.2,q.turn,fixed=True)
q = Cadre(p,-1.5,-33.75,JARDIN+.05,0.)                      # between the beds of the island in front
brouette(p,1.05,-33.8,2.7)
epouvantail(p,-2.6,-30.4)
arrosoir(q,-1.9,.02,0.)
cageot(q,-2.75,.0,0.,.5,.36,.18,'batavia',.2)
cageot(q,-2.2,.06,0.,.46,.36,.18,'salade',-.15)
for x,d,r,ton in ((-3.9,-34.9,.27,'Citrouille'),(-2.9,-35.5,.33,'Citrouille'),(-1.8,-34.8,.24,'Potimarron'),(-.7,-35.3,.3,'Citrouille'),(.35,-34.8,.25,'Citrouille'),(1.2,-35.4,.22,'Pâtisson'),(-4.1,-36.3,.31,'Citrouille'),
                  (-3.3,-37.,.25,'Potimarron'),(-2.2,-36.5,.35,'Citrouille'),(-1.2,-36.7,.24,'Courge bleue'),(-.2,-36.3,.31,'Citrouille'),(.4,-36.9,.21,'Potimarron'),(-4.3,-37.9,.27,'Citrouille'),(-2.9,-38.2,.34,'Citrouille'),
                  (-1.7,-37.9,.29,'Citrouille'),(-.9,-38.3,.22,'Pâtisson'),(-3.8,-39.3,.3,'Citrouille'),(-2.6,-39.4,.24,'Courge bleue'),(-4.5,-40.1,.22,'Potimarron')):
    if ILES['I'].dedans(x,d) > .5:
        citrouille(p,x,d,TERRE-.02,r,ton,10)
for x0,x1,d0,d1,n,nom in ((10.9,12.1,-36.4,-31.6,9,'J'),(-24.4,-16.2,-41.1,-38.9,20,'L')):
    for i in range(n):
        x, d = vie.uniform(x0,x1), vie.uniform(d0,d1)
        if ILES[nom].dedans(x,d) > .6:
            citrouille(p,x,d,TERRE-.02,vie.uniform(.18,.3),vie.choice(('Citrouille','Citrouille','Potimarron','Pâtisson')),8)
# Odds and ends beside the sheds.
q = cabanes[1]
banc(q,.5,-1.02,0.,0.,'Planche',.9)
tonneau(q,-1.25,-.6,0.)
q = cabanes[0]
tonneau(q,1.3,-.55,0.,.2,.5,'5c7a52')
arrosoir(q,1.62,-.8,0.)
for i,quoi in enumerate(('poireau','carotte','tomate')):
    cageot(q,-.75+.52*i,-1.25,0.,.46,.36,.17,quoi,.1*(i-1))
for i,ton in enumerate(('Bois jaune','Bois bleu','Bois blanc','Bois rose')):
    ruche(p,7.75+.55*i,-18.75+.09*i,JARDIN+.05,ton)
    ruche(p,-23.6+.62*i,-35.2,JARDIN+.05,ton)
serre(p,-17.1,-26.,-.03)
for x,d,a,ton in ((-19.,-22.6,.4,'f3ead8'),(-18.4,-23.,2.2,'9a5a34'),(-17.6,-22.5,1.2,'f3ead8'),(-16.9,-23.,3.,'c98a4e'),(8.6,-22.4,2.6,'9a5a34'),(9.1,-22.9,.6,'f3ead8'),(9.6,-22.5,1.9,'c98a4e'),(-14.6,-11.,.5,'f3ead8'),(-14.1,-14.6,2.,'9a5a34')):
    poule(p,x,d,a,ton)
q = Cadre(p,17.9,-22.9,JARDIN+.05,.5)                       # the apple harvest
for s in (-1,1):
    q.tube((s*.2,0,0),(s*.11,.42,1.45),.022,'Planche',n=4)
for i in range(6):
    q.tube((-.19+.013*i,.06+.065*i,.2+.22*i),(.19-.013*i,.06+.065*i,.2+.22*i),.015,'Planche',n=4)
for u,v,t in ((-.7,-.3,.2),(-.75,.15,-.1),(.72,-.35,.4)):
    cageot(q,u,v,0.,.48,.38,.2,'pomme',t)
p.draw('Cabanes et passerelles',0,0,0)

# --- Boats, gardeners and birds -----------------------------------------------------------------------
group('17  •  Barques à cornet')


def barque(p, x, d, cap, L=6.8, b=.62, bancs=(), usure='Coque noire'):
    """The flat-bottomed boat of the gardeners: tarred boards, a long sloping bow with a square nose. It points to +u."""
    q = Cadre(p,x,d,EAU,cap)
    ts = np.linspace(-1.,1.,19)
    large = lambda t: b*(1.-(.6 if t > 0 else .42)*abs(t)**2.6)
    quille = lambda t: -.14+(.56 if t > 0 else .36)*max(0.,(abs(t)-.42)/.58)**1.5
    bord_ = lambda t: .27+(.42 if t > 0 else .2)*abs(t)**3.
    st = [(t*L/2,large(t),quille(t),bord_(t)) for t in ts]
    for (u,w,k,o),(v,e,g,h) in zip(st,st[1:]):
        for s in (-1,1):
            for f,m in (([(u,s*w,o),(v,s*e,h),(v,s*.84*e,g),(u,s*.84*w,k)],usure),                                # outside
                        ([(u,s*(w-.05),o),(v,s*(e-.05),h),(v,s*.8*e,max(.03,g+.05)),(u,s*.8*w,max(.03,k+.05))][::-1],'Fond de barque'),
                        ([(u,s*(w+.02),o+.012),(u,s*(w-.06),o+.012),(v,s*(e-.06),h+.012),(v,s*(e+.02),h+.012)],'Plat-bord'),
                        ([(u,s*(w+.02),o+.012),(v,s*(e+.02),h+.012),(v,s*(e+.02),h-.045),(u,s*(w+.02),o-.045)],'Plat-bord')):
                q.face(f if s > 0 else f[::-1],m)
        q.face([(u,-.84*w,k),(u,.84*w,k),(v,.84*e,g),(v,-.84*e,g)],usure)
        q.face([(u,-.8*w,max(.03,k+.05)),(v,-.8*e,max(.03,g+.05)),(v,.8*e,max(.03,g+.05)),(u,.8*w,max(.03,k+.05))],'Fond de barque')
    for t,s in ((-1.,-1),(1.,1)):                          # square ends, a deck at the bow and a ring for the rope
        u, w, k, o = t*L/2, large(t), quille(t), bord_(t)
        f = [(u,-w,o),(u,-.84*w,k),(u,.84*w,k),(u,w,o)]
        q.face(f if s > 0 else f[::-1],usure)
        v, e, h = .8*u, large(.8*t), bord_(.8*t)
        f = [(v,-e+.05,h-.06),(u,-w+.05,o-.05),(u,w-.05,o-.05),(v,e-.05,h-.06)]
        q.face(f if s > 0 else f[::-1],'Planche grise')
    for u in bancs:
        q.block(u,0,.22,.2,1.7*large(2*u/L),.04,'Planche')
    return q


def canard(p, x, d, a, k=.36, corps='b9b0a2', tete='2f6b4a', z=EAU):
    q = Cadre(p,x,d,z,a,k)
    tour = ((-.5,0.),(-.3,-.2),(.12,-.25),(.4,-.13),(.48,0.),(.4,.13),(.12,.25),(-.3,.2))
    rings(q,[[(s*u+v,s*w,z) for u,w in tour] for z,s,v in ((-.06,.8,0.),(.1,1.,0.),(.24,.78,-.03),(.32,.3,-.1))],corps)
    q.tube((.3,0.,.12),(.45,0.,.42),.13,'6d4a34' if tete != 'f7f3ea' else corps,.08,6)
    lathe(q,.47,0.,[(.36,.05),(.44,.12),(.54,.105),(.6,.03)],tete,6)
    q.block(.63,0.,.46,.15,.09,.045,'e0a13a')


def cygne(p, x, d, a, k=.62, z=EAU):
    q = Cadre(p,x,d,z,a,k)
    tour = ((-.55,0.),(-.3,-.19),(.1,-.22),(.36,-.12),(.45,0.),(.36,.12),(.1,.22),(-.3,.19))
    rings(q,[[(s*u+v,s*w,z) for u,w in tour] for z,s,v in ((-.05,.8,0.),(.09,1.,0.),(.24,.84,-.03),(.36,.5,-.12),(.4,.14,-.22))],'f7f3ea')
    cou = [(.36,.12),(.5,.32),(.45,.55),(.42,.72),(.5,.84),(.6,.82)]
    for (a_,z0),(c,z1),r in zip(cou,cou[1:],(.075,.06,.052,.05,.055)):
        q.tube((a_,0.,z0),(c,0.,z1),r,'f7f3ea',r-.004,6)
    q.tube((.6,0.,.82),(.74,0.,.77),.034,'e08a35',.014,5)


def heron(p, x, d, z, a, h=.95):
    q = Cadre(p,x,d,z,a,h)
    for s in (-1,1):
        q.tube((.02,.04*s,-.2),(0.,.03*s,.44),.014,'b08a4e',n=4)
    q.tube((-.34,0.,.4),(-.1,0.,.52),.035,'9fb0bd',.1,6)
    q.tube((-.1,0.,.52),(.14,0.,.63),.1,'9fb0bd',.05,6)
    for (u,z0),(v,z1) in zip(((.12,.62),(.24,.72),(.13,.84),(.18,.95)),((.24,.72),(.13,.84),(.18,.95),(.3,.98))):
        q.tube((u,0.,z0),(v,0.,z1),.036,'f1ece0',.03,5)
    q.tube((.3,0.,.98),(.55,0.,.93),.02,'e0a23e',.004,4)
    q.tube((.22,0.,.985),(.02,0.,.95),.02,'2f3640',.004,4)


def chien(q, u, v, z, turn, k=.5):
    """The gardener's dog, on the lookout."""
    f = Cadre(q,u,v,z,turn,k)
    f.tube((0,.16,.06),(0,-.04,.44),.17,'f3ead8',.13,7)
    f.tube((0,-.04,.42),(0,-.1,.62),.11,'f3ead8',.1,6)
    boule(f,0,-.13,.68,.14,'9a5f3a',7)
    f.tube((0,-.2,.66),(0,-.36,.62),.065,'f3ead8',.045,5)
    for s in (-1,1):
        f.tube((s*.07,-.1,0.),(s*.07,-.06,.3),.045,'f3ead8',n=5)
        f.tube((s*.1,-.1,.76),(s*.17,-.1,.64),.05,'6d4028',.03,4)
    f.tube((0,.2,.06),(0,.42,.2),.045,'9a5f3a',.02,4)


p = city_parts()
# The large boat in the basin, on its way to the market on the quay.
L = 6.8
grande = q = barque(p,.35,-20.4,pi+.12,L)
for u,v,z,r,ton in ((2.3,.02,.2,.2,'Citrouille'),(2.05,-.24,.16,.2,'Citrouille'),(2.03,.25,.17,.21,'Potimarron'),(1.72,.02,.16,.2,'Citrouille'),(2.12,.02,.42,.19,'Potimarron'),(1.84,-.17,.4,.17,'Citrouille'),(1.82,.2,.4,.18,'Citrouille')):
    citrouille(q,u,v,z,r,ton,9)
for i,quoi in enumerate((('salade','batavia'),('tomate','carotte'),('choufleur','salade'),('radis','tomate'),('batavia','pomme'))):
    u = 1.32-.5*i
    for v,s in ((-.27,0),(.27,1)):
        cageot(q,u,v,.05,.47,.5,.2,None)
        cageot(q,u,v,.26,.47,.5,.2,quoi[s],0. if s else pi)
for i in range(6):                                         # leeks across the crates behind them
    u = -1.14-.07*i
    z = .42+.03*(i%2)
    q.tube((u,.5,z),(u,.12,z+.02),.036,'f3f0dd',.038,5)
    q.tube((u,.12,z+.02),(u-.04+.05*(i%3),-.5,z+.1+.02*(i%3)),.042,'5a8a78',.075,5)
q.block(-1.32,0,.24,.5,1.02,.32,'Cageot')
for u,v,tons,soleil in ((-1.78,.3,('e8517e','f6b9c8','fbf3e6'),False),(-1.78,-.26,('f6c93a','f08d2d','fbe08a'),False),(-2.12,.27,('d9362c','f08d2d','e8517e'),False),(-2.12,-.27,('f6c833','f3bb2a'),True)):
    seau(q,u,v,.08,tons,11 if not soleil else 7,.4 if not soleil else .52,soleil)
personne(q,-2.74,.0,.06,pi/2,1.12,((.16,-.32,1.14),(.24,-.24,.8)),'4a6fa5','35456b',tablier='Toile de jute')
q.tube((-3.1,.46,-.5),(-2.42,.0,1.9),.024,'Planche',n=5)
chien(q,2.86,0.,.42,pi/2,.52)
q.vertical(-3.16,-.2,.3,.95,.014,'Fonte',n=4)
lathe(q,-3.16,-.2,[(.95,.05),(1.06,.06),(1.09,.02)],'Verre de lanterne',6)
a, b, c = q.point(-2.9,.35,1.15)
feu('Barque • lanterne',a,b,c+.25,42.,.1,'ffc07a')
# Visitors on a round trip, in front of the painted houses.
q = barque(p,-5.9,-7.1,.05,5.,.54,(1.45,.85,.25,-.35,-.95))
for i,u in enumerate((1.45,.85,.25,-.35,-.95)):
    for s in (-1,1):
        personne(q,u,s*.2,.24,pi/2+vie.uniform(-.5,.5),.62,((-.12,-.32,.62),(.12,-.32,.62)),pose='assis',chapeau='Paille' if vie.random() < .5 else None)
personne(q,-1.8,0.,.08,pi/2,.68,((.16,-.34,1.2),(.24,-.26,.86)),'f0e7d6','35456b')
q.tube((-2.06,.34,-.4),(-1.62,.0,1.35),.018,'Planche',n=5)
# Smaller boats: at work, and at their moorings.
q = barque(p,9.7,-16.05,pi-.06,3.9,.48,(-.9,))
personne(q,-1.1,0.,.24,pi/2,.84,((-.2,-.4,.7),(.2,-.4,.7)),'c9483a','4a4038',pose='assis')
for u,v,quoi in ((.75,0.,'choufleur'),(.25,0.,'carotte'),(-.25,0.,'pomme')):
    cageot(q,u,v,.1,.46,.6,.2,quoi)
for s in (-1,1):
    q.tube((-.86,s*.1,.5),(-.35,s*1.05,.0),.016,'Planche',n=4)
q = barque(p,5.75,-24.1,1.62,3.6,.46,(-.6,.5))
cageot(q,-.05,0.,.08,.5,.5,.18,'salade')
q = barque(p,-20.4,-16.75,.04,4.2,.5,(-.8,))
personne(q,-1.35,0.,.08,pi/2,.86,((.16,-.34,1.2),(.24,-.26,.86)),'f0e7d6','2f3f54')
q.tube((-1.75,.4,-.4),(-1.15,.0,1.6),.02,'Planche',n=5)
for u,quoi in ((.9,'poireau'),(.4,'batavia'),(-.1,'tomate')):
    cageot(q,u,0.,.1,.46,.56,.2,quoi)
q = barque(p,19.4,-26.8,.03,4.,.5,(-.9,.3))
for u in (-.35,1.):
    citrouille(q,u,.05,.12,.2)
barque(p,1.15,-45.6,1.62,4.6,.56,(-.9,.6))
barque(p,-13.95,-34.6,1.55,3.8,.46,(-.6,.6))
for x,cap in ((-11.6,.02),(-1.2,-.03),(1.4,.04),(9.7,.36)):       # along the quay
    x, d, a = QUAI.at(T(x),-.62)
    barque(p,x,d,a+cap,2.7,.36,(-.5,.4))
for x,d,a,ton in ((16.1,-4.4,1.9,'d9a23a'),(15.6,1.6,1.7,'c8432f')):   # canoes on the Somme
    q = Cadre(p,x,d,EAU,a)
    st = [(t*1.15,.2*(1.-abs(t)**2.2),.13+.12*abs(t)**3) for t in np.linspace(-1.,1.,11)]
    for (u,w,h),(v,e,k) in zip(st,st[1:]):
        for s in (-1,1):
            f = [(u,s*w,h),(v,s*e,k),(v,s*.6*e,-.04),(u,s*.6*w,-.04)]
            q.face(f if s > 0 else f[::-1],ton)
        q.face([(u,-.9*w,.07),(v,-.9*e,.07),(v,.9*e,.07),(u,.9*w,.07)],'Planche')
    for u,haut in ((-.45,'f0e7d6'),(.4,'3f7f8a')):
        personne(q,u,0.,.12,pi/2,.54,((-.3,-.35,.75),(.25,-.3,.5)),haut,pose='assis',chapeau=None)
        q.tube((u+.12,-.32,.02),(u+.08,.22,.46),.012,'Planche',n=4)
for x,d,a in ((-3.9,-17.1,.4),(-3.35,-16.75,.9),(-4.4,-16.7,.2),(-3.6,-17.6,.6),(3.3,-24.5,2.6),(3.9,-24.1,2.9),(13.9,-15.1,1.2),(-14.3,-17.3,.3),(-14.9,-17.,.5),(-.6,-43.3,2.),(.1,-43.6,2.3)):
    canard(p,x,d,a,.4,*(('b9b0a2','2f6b4a') if round(10*x)%2 else ('a58a68','7a5c40')))
for x,d,a,k in ((6.5,-7.2,2.8,.5),(7.4,-6.8,2.5,.46),(-17.6,-7.4,.4,.48),(-26.6,-16.9,.2,.6)):
    cygne(p,x,d,a,k)
for x,d,a in ((15.6,-10.6,.4),(16.2,-11.1,1.),(15.9,-11.7,.2),(17.,-11.4,2.8)):   # geese on the grass
    cygne(p,x,d,a,.42,JARDIN+.08)
heron(p,-6.55,-16.15,EAU+.06,-.5)
heron(p,13.95,-28.4,EAU+.06,2.6)
# The angler on his landing stage, and those who work in the gardens.
q = ponton(p,6.95,-21.4,-pi/2-.1,1.7,.95)
personne(q,.05,-.5,.3,.25,.95,((-.08,-.46,.82),(.1,-.4,.72)),'6f8a5a','4a4038',pose='assis')
q.block(.05,-.42,.2,.34,.3,.2,'Bois')
q.tube((0.,-.62,.68),(-.25,-2.7,1.42),.014,'Planche',.005,4)
q.tube((-.25,-2.7,1.42),(-.27,-2.82,-.42),.004,'Toile',n=3)
boule(q,-.27,-2.82,-.44,.035,'d8352b',5)
seau(q,.36,-.2,.08,('5c7a52',),0)
sol_ile = JARDIN+.055
personne(p,1.77,-34.2,sol_ile,2.7+pi/2,.95,((-.22,-.4,.72),(.22,-.4,.72)),'f0e7d6','35456b')
personne(p,-4.0,-33.75,sol_ile,.35,.92,((-.16,-.75,.3),(.16,-.75,.24)),'c9483a','4a4038',pose='penché')
personne(p,-8.1,-30.85,sol_ile,-.9,.95,((-.1,-.4,1.05),(.16,-.45,.8)),'4a6fa5','35456b')
p.tube((-7.62,-30.7,sol_ile+.68),(-7.25,-31.45,sol_ile+.02),.014,'Planche',n=4)
personne(p,7.75,-31.1,sol_ile,.5,.92,((-.3,-.3,.9),(.2,-.38,.95)),'e0a53f','7b4f73')
seau(p,8.25,-31.05,sol_ile,('e8517e','f6b9c8','d9362c'),9,.34)
personne(p,-10.4,-30.8,sol_ile,1.2,.94,((-.2,-.4,.7),(.2,-.4,.7)),'56805a',chapeau=None)
cageot(p,-10.05,-30.95,sol_ile+.32,.44,.34,.16,'tomate',1.2)
personne(p,11.6,-21.95,sol_ile,.4,.94,haut='7b4f73')
personne(p,9.9,-21.85,sol_ile+.27,.1,.94,((-.15,-.4,.6),(.15,-.4,.6)),'f0e7d6',pose='assis')
personne(p,19.2,-28.5,sol_ile,.3,.95,((-.16,-.75,.3),(.16,-.75,.24)),'4a6fa5',pose='penché')
personne(p,-21.1,-18.3,sol_ile,.6,.92,haut='c9483a')
personne(p,17.8,-23.5,sol_ile,.5,.92,((-.2,-.3,1.9),(.18,-.34,1.8)),'56805a')
personne(p,19.4,-22.6,sol_ile,-.8,.9,((-.2,-.4,.7),(.2,-.4,.7)),'f0e7d6')
(q,z), (g,h) = PONTS[0], PONTS[1]                            # on the footbridges
for u,v,t,haut in ((-.5,.05,pi/2,'d98a62'),(-.05,.12,pi/2,'f0e7d6')):
    personne(q,u,v,z(u)+.03,t,.74 if u < -.2 else .5,haut=haut,chapeau='Paille' if u < -.2 else None)
for u,t,haut in ((-.35,-.15,'c9483a'),(.2,.2,'a9c0cc'),(1.2,2.8,'e0a53f')):
    personne(g,u,-.22 if u < 1. else .1,h(u)+.03,t,.93,((-.24,-.3,.98),(.24,-.3,.98)) if u < 1. else ((-.3,-.06,.95),(.3,-.06,.95)),haut,chapeau=None if u else 'Paille')
p.draw('Barques et jardiniers',0,0,0)

# --- The citadel and the park on the other bank ----------------------------------------------------------
group('18  •  La citadelle')


def citadelle(q, R=6.2, h=1.25):
    """The brick fortress of Henri IV: five bastions, stone at the edges and turf on the ramparts."""
    trace = []
    for k in range(5):
        a = tau*k/5
        trace += [(.72*R,a-.4),(.76*R,a-.17),(1.*R,a),(.76*R,a+.17),(.72*R,a+.4)]
    tour = lambda e: [(max(.1,r-e)*cos(a),max(.1,r-e)*sin(a)) for r,a in trace]
    def anneau(e0, z0, e1, z1, m):
        lo, hi = tour(e0), tour(e1)
        for (a,b),(c,d),(g,h_),(i,j) in zip(lo,lo[1:]+lo[:1],hi[1:]+hi[:1],hi):
            q.face([(a,b,z0),(c,d,z0),(g,h_,z1),(i,j,z1)],m)
    anneau(-.12,-1.6,0.,h-.16,'Brique')
    anneau(-.05,h-.16,-.05,h-.06,'Craie patinée')           # the cordon
    anneau(-.05,h-.06,.0,h-.06,'Craie patinée')
    anneau(0.,h-.06,.02,h+.12,'Brique')
    anneau(.02,h+.12,.3,h+.14,'Craie patinée')
    anneau(.3,h+.14,.62,h+.34,'Pré')
    anneau(.62,h+.34,1.05,h+.32,'Allée')
    anneau(1.05,h+.32,1.9,h-.4,'Pré')
    q.face([(u,v,h-.4) for u,v in tour(1.9)],'Pré')
    for r,a in trace[2::5]:                                 # quoins of pale stone at the salients
        for i in range(6):
            q.block((r+.09-.02*i)*cos(a),(r+.09-.02*i)*sin(a),.02+i*.2,.2 if i%2 else .28,.2 if i%2 else .28,.11,'Craie patinée')


def caserne(p, x, d, z, turn, w, l=1.15, n=3):
    """Barracks: brick with stone bands under a long slate roof."""
    q = Cadre(p,x,d,z,turn)
    h = .42*n
    q.block(0,0,h/2-.3,w,l,h+.6,'Brique rose')
    for k in range(4):
        f, (a,b) = Cadre(q,0,0,0,k*pi/2), ((l,w) if k%2 else (w,l))
        if cos(turn+k*pi/2) < .08:
            continue
        m = max(1,round(a/.42))
        for j in range(n):
            plat(f,0,-b/2-.008,(j+1)*.42-.03,a,.04,'Craie')
            for i in range(m):
                croisee(f,((i+.5)/m-.5)*a,-b/2,(j+.22)*.42,.17,.24,'Craie')
    coque(q,w,l,[(h-.02,-.06),(h+.02,-.06),(h+.62,l/2-.04)],'Ardoise')
    for i in range(round(w/1.1)):
        lucarne(q,((i+.5)/round(w/1.1)-.5)*(w-1.),l/2+.06,h,.62/(l/2+.02),.1,.24,.24,'Craie','Ardoise')
    for s in (-1,1):
        souche(q,s*.28*w,0.,h+.3,h+.86,.16,.22)
    plots.reserve(x,d,w+.4,l+.4,turn,fixed=True)


FORT = 25.6,18.
p = city_parts()
z = rive_droite(20.5,14.)
q = Cadre(p,*FORT,z,.23)
citadelle(q)
caserne(p,23.4,18.6,z+.85,.23+pi/2,4.4)
caserne(p,26.2,21.2,z+.85,.23,4.6)
f = Cadre(q,0,0,0,-pi/2)                                     # the gate, between two bastions
f.block(0,-4.4,.55,1.5,.5,1.9,'Craie')
f.block(0,-4.42,1.5,1.7,.6,.1,'Craie patinée')
batiere(Cadre(f,0,-4.42,0,pi/2),.6,1.7,1.55,.42,'Ardoise','Craie',.02,.02)
f.face([(-.27,-4.66,-.3),(.27,-4.66,-.3),*[(.27*cos(pi*i/8),-4.66,.5+.27*sin(pi*i/8)) for i in range(9)]],'Baie')
for s in (-1,1):
    f.block(s*.52,-4.68,.6,.2,.08,1.7,'Craie patinée')
p.draw('Citadelle',0,0,0)
plots.reserve(*FORT,11.,11.,.23,fixed=True)

# Paths and a pond in the park.
etang = material('Fjord').copy()
etang.name = 'Étang'
q = city_parts()
rive_etang = lambda k: [(ETANG[0]+k*ETANG[2]*cos(a)*(1+.05*sin(2*a)),ETANG[1]+k*ETANG[3]*sin(a)*(1+.04*cos(3*a))) for a in (tau*i/30 for i in range(30))]
bord_etang, dehors = rive_etang(1.), rive_etang(1.09)
q.face([(x,d,ETANG_H-.05) for x,d in bord_etang],etang)
for x,d,a in ((21.1,.3,.4),(21.5,.05,.9),(22.6,1.3,2.6),(21.4,2.7,-.5)):
    canard(q,x,d,a,.24,z=ETANG_H-.05)
for i in range(30):
    j = (i+1)%30
    q.face([(*bord_etang[i],ETANG_H-.08),(*bord_etang[j],ETANG_H-.08),(*bord_etang[j],ETANG_H+.05),(*bord_etang[i],ETANG_H+.05)][::-1],'Pierre du quai')
    q.face([(*bord_etang[i],ETANG_H+.05),(*bord_etang[j],ETANG_H+.05),(*dehors[j],ETANG_H+.05),(*dehors[i],ETANG_H+.05)][::-1],'Craie patinée')
    q.face([(*dehors[i],ETANG_H-.06),(*dehors[j],ETANG_H-.06),(*dehors[j],ETANG_H+.05),(*dehors[i],ETANG_H+.05)],'Craie patinée')
q.draw('Étang du parc',0,0,0)


def chemin(name, points, w, z, mat='Allée', haut=.03):
    """A gravel walk that follows the ground."""
    l = Ligne(points)
    ss = np.linspace(0.,l.long,round(l.long/.5)+1)
    q = [[l.at(s,o)[:2] for o in (w/2,-w/2)] for s in ss]
    vs = [tuple(xyz(x,d,z(x,d)+haut)) for r in q for x,d in r]
    return mesh(name,vs,[(2*i+1,2*i+3,2*i+2,2*i) for i in range(len(ss)-1)],mat,True)


# An old bridge leads from the quay to the gate of the citadel.
RIVE_A, RIVE_B = (14.1,14.05), (19.3,13.3)
PONT = QUAI.near(14.6,14.)[1]                              # where it leaves the quay
PORTEE = hypot(RIVE_B[0]-RIVE_A[0],RIVE_B[1]-RIVE_A[1])
_bouts = sol(*RIVE_A)+.11, rive_droite(*RIVE_B)+.04


def tablier(u):
    """The height of its road, u from the end in the town."""
    t = min(1.,max(0.,u/PORTEE))
    return _bouts[0]+(_bouts[1]-_bouts[0])*t+.24*sin(pi*t)


def pont_de_pierre(f, w, arches, naissance=EAU+.1, pied=EAU-.4, mur='Pierre du quai', taille='Craie patinée'):
    """Arches (centre, half width) between piers with cutwaters, a cornice and parapets. w is half the width of the road."""
    def joue(a, b, za, zb):                                   # both faces of the bridge between a and b, from za and zb up to the road
        f.face([(a,-w,za),(b,-w,zb),(b,-w,tablier(b)),(a,-w,tablier(a))],mur)
        f.face([(b,w,zb),(a,w,za),(a,w,tablier(a)),(b,w,tablier(b))],mur)
        f.face([(a,-w,tablier(a)),(b,-w,tablier(b)),(b,w,tablier(b)),(a,w,tablier(a))],'Pavé')
    us, bord_ = [.1], .1
    for c,h in arches:
        a, b, haut = c-h, c+h, min(.92*h,tablier(c)-.2-naissance)
        joue(bord_,a,pied,pied)
        for x,s in ((a,1),(b,-1)):                          # the sides of the piers
            v = [(x,w,pied),(x,-w,pied),(x,-w,naissance),(x,w,naissance)]
            f.face(v if s < 0 else v[::-1],mur)
        arc = [(c-h*cos(pi*i/10),naissance+haut*sin(pi*i/10)) for i in range(11)]
        for (x,z),(y,e) in zip(arc,arc[1:]):
            joue(x,y,z,e)
            f.face([(x,-w,z),(x,w,z),(y,w,e),(y,-w,e)],mur)
        archivolt(f,c,-w-.03,naissance,h,haut,.085,.05,taille,10)
        us += [a]+[x for x,_ in arc[1:]]
        bord_ = b
    fin = [bord_+(PORTEE-.05-bord_)*i/4 for i in range(5)]
    for a,b in zip(fin,fin[1:]):
        joue(a,b,pied,pied)
    us += fin[1:]
    for (c,h),(e,g) in zip(arches,arches[1:]):              # cutwaters
        m, r, z = .5*(c+h+e-g), .5*(e-g-c-h)+.02, naissance+.3
        A, B, C, S = (m-r,-w), (m,-w-.3), (m+r,-w), (m,-w-.01,z+.2)
        f.face([(*A,pied),(*B,pied),(*B,z),(*A,z)],mur)
        f.face([(*B,pied),(*C,pied),(*C,z),(*B,z)],mur)
        f.face([(*A,z),(*B,z),S],taille)
        f.face([(*B,z),(*C,z),S],taille)
    def bande(v0, v1, z0, z1, m):                            # a moulding that follows the road
        for a,b in zip(us,us[1:]):
            p, q = tablier(a), tablier(b)
            f.face([(a,v0,p+z0),(b,v0,q+z0),(b,v0,q+z1),(a,v0,p+z1)],m)
            f.face([(b,v1,q+z0),(a,v1,p+z0),(a,v1,p+z1),(b,v1,q+z1)],m)
            f.face([(a,v0,p+z1),(b,v0,q+z1),(b,v1,q+z1),(a,v1,p+z1)],m)
    for s in (-1,1):
        v0, v1 = sorted((s*(w+.035),s*(w-.05)))
        bande(v0,v1,-.035,.02,taille)
        v0, v1 = sorted((s*(w+.004),s*(w-.07)))
        bande(v0,v1,.02,.17,mur)
        v0, v1 = sorted((s*(w+.02),s*(w-.09)))
        bande(v0,v1,.17,.205,taille)
        for u in (us[0]+.05,us[-1]-.05):
            f.block(u,s*(w-.035),tablier(u)+.06,.15,.15,.4,taille)
            lathe(f,u,s*(w-.035),[(tablier(u)+.26,.13),(tablier(u)+.35,.02)],taille,4,pi/4)


q = city_parts()
PONT_ = Cadre(q,*RIVE_A,0.,atan2(RIVE_B[1]-RIVE_A[1],RIVE_B[0]-RIVE_A[0]))
pont_de_pierre(PONT_,.46,((1.13,.49),(2.42,.57),(3.69,.47)))
q.draw('Pont de la citadelle',0,0,0)

chemin('Allée',[(33.,-11.7),(26.4,-10.7),(22.2,-9.2),(19.8,-6.9),(18.85,-2.8),(18.8,3.),(19.,8.6),(19.6,13.),(21.2,17.)],.62,rive_droite)
chemin('Allée',[(18.9,8.),(20.6,8.2),(22.6,8.6),(24.8,8.2),(27.5,6.5)],.55,rive_droite,haut=.022)

# --- Trees ---------------------------------------------------------------------------------------------------
group('19  •  Arbres')
FEUILLES = '2f4a2c','3f6235','56803b','749847','98ae50','4d7049','7f9f58','a6b768','c5c97b','38603c','5b8540','d23a2c','edc04f','b9cb86'
couronnes = Batch([foliage('Feuillage '+h,h) for h in FEUILLES])
rameaux, bois = city_parts(), Random(3501)
tilleul, platane, frene, saule_, peuplier_, fruitier = (0,1,2,3), (1,2,3,4), (5,1,6,7), (3,6,4,7), (1,2,10,4), (1,2,6,3)


def rameau(p, r, h, tons, n, feuille=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+bois.uniform(-.4,.4), bois.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-feuille)
        mid, t = base.lerp(tip,.52)+up*.1*h*feuille, side*r*feuille*bois.uniform(.2,.33)
        couronnes.face([base,mid-t,tip,mid+t],bois.choice(tons[1:] if u > .15 else tons[:2]))
        for _ in range(3):
            q = p.lerp(tip,bois.uniform(.35,1.05))
            k = q+(out*.3+side*bois.choice((-.42,.42))+up*bois.uniform(-.3,.24))*r*feuille
            w = (k-q).cross(up).normalized()*r*feuille*bois.uniform(.1,.17)
            m = q.lerp(k,.6)+up*.05*r*feuille
            couronnes.face([q,m-w,k,m+w],bois.choice(tons[1:] if u > -.1 else tons[:2]))


def arbre(x, d, z, h, large=1., tons=tilleul, touffes=17, n=8, feuille=1., fruits=0):
    t_ = TreeSpan(x,d,z,couronnes,rameaux)
    rameaux.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(touffes):
        t, a = (j+.5)/touffes, 2.4*j+bois.uniform(-.2,.2)
        w = large*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            rameaux.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*bois.uniform(.16,.2)*(18/touffes)**.36
        rameau(xyz(*c),k*large,k,tons,n,feuille)
    for i in range(fruits):
        t, a = bois.uniform(.1,.9), bois.uniform(0,tau)
        w = large*h*.45*sin(pi*(.24+.7*t))
        c = xyz(x+w*cos(a),d+w*sin(a),z+h*(.3+.54*t))
        r = .045*(1.3 if h > 2. else 1.)
        e = xyz(1,0,0)*r
        couronnes.face([c-e,c-up*r,c+e,c+up*r],11)
    t_.finish()


def peuplier(x, d, z, h):
    """A Lombardy poplar."""
    t_ = TreeSpan(x,d,z,couronnes,rameaux)
    rameaux.tube((x,d,z-.05),(x,d,z+.7*h),.02*h,'Bark',.006*h,6)
    n = 40
    for j in range(n):
        t, a = (j+.5)/n, 2.4*j
        w = .06*h*sin(pi*(.14+.8*t))**.8
        rameau(xyz(x+w*cos(a),d+w*sin(a),z+h*(.1+.83*t)),.088*h*(1.12-.6*t),.1*h,peuplier_,7,1.1)
    t_.finish()


def saule(x, d, z, h):
    """A weeping willow over the water."""
    t_ = TreeSpan(x,d,z,couronnes,rameaux)
    rameaux.tube((x,d,z-.05),(x+.05*h,d,z+.55*h),.05*h,'Bark',.028*h,7)
    for j in range(14):
        a, t = 2.4*j, (j+.5)/14
        w = .3*h*sqrt(t)
        c = x+w*cos(a), d+w*sin(a), z+h*(.92-.2*t)
        rameaux.tube((x+.05*h,d,z+.52*h),c,.014*h,'Bark',.005*h,4)
        rameau(xyz(*c),.2*h,.15*h,saule_,9)
    for j in range(76):                                    # its hanging twigs
        a, t = 2.4*j, sqrt((j+.5)/76)
        r, haut, bas = .47*h*t, h*(.95-.27*t*t), h*bois.uniform(.08,.3)*(.4+.6*t)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        n = 8
        for i in range(n):
            s = i/n
            q = xyz(x,d,z)+out*(r+.07*h*sin(1.6*s))+up*(haut+(bas-haut)*s)+side*bois.uniform(-.012,.012)*h
            k = q+out*.012*h+up*((bas-haut)/n*1.7)+side*bois.uniform(-.03,.03)*h
            couronnes.face([q,q.lerp(k,.4)-side*.017*h,k,q.lerp(k,.4)+side*.017*h],bois.choice(saule_[:3] if i > 2 else saule_[1:]))
    t_.finish()


def tetard(x, d, z, h):
    """A pollard willow: a stout trunk with a head of young rods."""
    t_ = TreeSpan(x,d,z,couronnes,rameaux)
    tete = z+.42*h
    lathe(rameaux,x,d,[(z-.1,.085*h),(z+.05*h,.066*h),(z+.24*h,.056*h),(z+.36*h,.07*h),(z+.42*h,.098*h),(z+.47*h,.09*h),(z+.5*h,.05*h)],'Bark',8,x)
    for j in range(34):
        a, t = 2.4*j, sqrt((j+.5)/34)
        out = xyz(cos(a),sin(a),0)
        q = xyz(x,d,tete)
        k = q+out*.4*h*t+up*h*(.58-.3*t*t)*bois.uniform(.85,1.1)
        rameaux.tube((x,d,tete),(x+.2*h*t*cos(a),d+.2*h*t*sin(a),tete+.26*h*(1-.4*t)),.012*h,'Bark',.006*h,3)
        side = xyz(-sin(a),cos(a),0)
        for i in range(7):
            s = .3+.7*i/6
            m = q.lerp(k,s)
            e = m+out*.1*h*bois.uniform(.2,1.)+side*bois.uniform(-.1,.1)*h+up*.05*h
            w = side*.03*h
            couronnes.face([m,m.lerp(e,.5)-w,e,m.lerp(e,.5)+w],bois.choice(saule_[:3]))
    t_.finish()


def buisson(x, d, z, r, tons=tilleul):
    t_ = TreeSpan(x,d,z,couronnes,rameaux)
    for i in range(3):
        a = 2.1*i+x
        rameau(xyz(x+.45*r*cos(a),d+.45*r*sin(a),z+.45*r),.75*r,.7*r,tons,9,.62)
    t_.finish()


def roseaux(x, d, n=14, h=.8, r=.35):
    """Reeds at the edge of the water."""
    t_ = TreeSpan(x,d,EAU,couronnes)
    for i in range(n):
        a, e = 2.4*i, r*sqrt((i+.5)/n)
        q = xyz(x+e*cos(a),d+.6*e*sin(a),EAU-.05)
        k = q+up*h*bois.uniform(.7,1.1)+xyz(bois.uniform(-.16,.2),bois.uniform(-.08,.08),0)*h
        w = xyz(.018,0,0)
        couronnes.face([q-w,q+w,q.lerp(k,.6)+w,k,q.lerp(k,.6)-w],bois.choice((2,3,6,7)))
    t_.finish()


def planter(x, d, h, z=sol, genre=arbre, **options):
    """A tree where there is room for it."""
    if plots.fits(x,d,.34*h,.34*h):
        genre(x,d,float(z(x,d)),h,**options)
        plots.reserve(x,d,.42*h,.42*h)


sur_ile = lambda x, d: JARDIN+.05
saule(-8.75,-20.,JARDIN,3.3)
saule(24.4,-12.9,rive_droite(24.4,-12.9),3.6)
for x,d,h in ((-16.1,-10.1,4.7),(-15.3,-10.5,4.1),(-25.2,-8.6,5.),(-24.2,-8.7,4.4),(-28.6,-8.4,5.2),(-30.2,-7.2,5.4),(-33.,-6.4,5.)):
    peuplier(x,d,JARDIN,h)
for x,d,h in ((14.9,-9.4,1.9),(16.4,-9.3,1.7),(17.4,-12.2,1.9),(-26.,-19.2,2.),(-24.9,-39.6,2.1),(14.9,-13.1,1.7),(24.7,-29.2,2.1)):
    tetard(x,d,JARDIN,h)
for x,d,h in ((-8.7,-11.,1.7),(12.1,-18.5,2.1),(-20.,-10.3,1.9),(-19.6,-13.2,2.),(-24.3,-32.8,2.3),(-22.,-33.4,2.2),(-23.6,-35.9,2.2),(-20.9,-35.6,2.4),(-16.6,-36.8,2.1),(-18.9,-37.3,2.2)):
    arbre(x,d,JARDIN,h,1.15,fruitier,14,7,1.05,18)
for i in range(4):                                         # the orchard
    for j in range(3):
        x, d = 16.6+2.25*i+.3*(j%2)+bois.uniform(-.15,.15), -24.2+3.*j+bois.uniform(-.2,.2)
        if plots.fits(x,d,.8,.8):
            arbre(x,d,JARDIN,bois.uniform(1.9,2.3),1.15,fruitier,14,7,1.05,20)
for x,d,h in ((12.3,-10.1,2.2),(8.1,-10.6,1.9)):
    arbre(x,d,JARDIN,h,1.1,tilleul,15,8)
for x,d,n in ((-4.75,-26.3,12),(1.9,-32.4,12),(-11.9,-38.6,14),(5.8,-31.9,12),(12.8,-34.9,12),(-9.1,-15.9,10),(5.3,-13.9,10),(13.1,-13.9,12),(14.5,-14.,14),(19.3,-13.6,16),(-16.9,-13.,12),(-12.9,-33.6,14),(15.3,-20.8,14),
              (2.,-49.6,12),(-4.8,-49.2,12),(7.4,-14.4,10),(17.9,-5.4,16),(18.6,-8.4,14),(20.6,-10.9,16),(17.9,2.6,14),(18.1,8.6,12)):
    roseaux(x,d,n,bois.uniform(.7,1.))
# Round the cathedral and along the quay.
for x,d,h in ((-8.6,7.3,1.9),(-7.2,8.6,2.1),(-5.9,7.,1.8),(-8.9,9.8,2.),(-6.6,10.6,2.1),(-4.9,9.2,1.9),(-3.9,11.6,2.),(-9.6,8.2,1.8),(-5.2,12.2,2.),(-7.9,11.8,2.1),(-10.4,6.6,1.8),(-1.8,12.6,1.9),(.6,13.2,1.9),
              (5.35,2.6,1.7),(6.6,2.4,1.6),(4.7,3.7,1.7),(6.,4.4,1.8),(3.,1.9,1.5),(8.9,3.7,1.7),(9.9,4.9,1.8),(10.9,6.6,1.9),(10.4,8.4,1.9),(11.2,10.2,1.9),(7.4,1.4,1.5),(9.4,1.6,1.6),(6.6,10.4,1.8),(8.4,10.6,1.8)):
    planter(x,d,h,tons=platane if round(7*x)%2 else tilleul,touffes=15)
for s in np.arange(COIN+1.2,COIN+46.,2.1):                    # planes above the Somme
    if abs(s-PONT) < 1.:
        continue
    x, d, _ = QUAI.at(s,.95)
    planter(x,d,1.75-.012*(s-COIN),tons=platane,touffes=14)
for x in (-14.4,-8.4,3.1,7.9,10.6):
    x, d, _ = QUAI.at(T(x),1.05)
    planter(x,d,1.35,tons=platane,touffes=13)
# The park and the glacis of the citadel.
for x,d,h,quoi in ((19.9,-4.4,2.6,arbre),(21.6,-6.8,3.,arbre),(23.8,-5.2,2.8,arbre),(23.,6.4,2.3,arbre),(25.,-1.4,3.,arbre),(24.9,3.,2.7,arbre),(20.1,5.8,2.4,arbre),(23.4,-8.8,2.8,arbre),(26.6,-6.4,3.,arbre),(20.2,10.4,2.3,arbre),
                   (22.,10.2,2.4,arbre),(24.6,10.,2.6,arbre),(19.4,-6.9,4.4,peuplier),(20.4,-8.2,4.9,peuplier),(26.8,1.6,4.6,peuplier),(20.2,20.4,2.4,arbre),(21.6,24.,2.5,arbre),(24.,27.,2.6,arbre),(27.,29.4,2.6,arbre),(19.95,4.2,2.1,saule),(27.4,9.,2.8,arbre)):
    planter(x,d,h,rive_droite,quoi,**(dict(tons=(tilleul,platane,frene)[round(3*x)%3]) if quoi is arbre else {}))
for a in (-2.2,-1.5,-.7,.1,.9,2.6,3.4):                       # on the ramparts
    arbre(*Cadre(city_parts(),*FORT,rive_droite(20.5,14.),.23).point(3.6*cos(a),3.6*sin(a),.8),2.,1.,tilleul,14)
for x,d,r in ((18.6,-6.6,.4),(19.2,-9.9,.5),(24.1,-1.8,.35),(24.2,4.9,.4),(12.7,-20.2,.35),(-12.2,-19.5,.35),(-15.6,-27.6,.4),(16.1,-37.,.4),(23.6,-15.9,.4),(10.6,-9.6,.3)):
    buisson(x,d,rive_droite(x,d) if x > 18. and d > -12. else JARDIN+.03,r)
couronnes.flush('Crown clusters')['breeze'] = .34
rameaux.draw('Crown clusters • Rameaux',0,0,0)

# --- Life on the quay, and the lights --------------------------------------------------------------------
group('20  •  Terrasses, passants et lumières')


def chaise(q, u, v, z, turn, ton='Bois'):
    f = Cadre(q,u,v,z,turn)
    f.block(0,0,.45,.42,.42,.05,ton)
    f.block(0,.2,.68,.42,.05,.42,ton)
    for a in (-.17,.17):
        for b in (-.17,.17):
            f.block(a,b,.22,.04,.04,.44,'Fonte')


def table(p, x, d, z, k, ton=None, chaises=4, phase=0., plein=.8, nappe='Toile', parasol=True):
    """A round table with its guests, in metres and drawn at the scale k."""
    q = Cadre(p,x,d,z,phase,k)
    q.vertical(0,0,0,.72,.05,'Fonte',n=5)
    lathe(q,0,0,[(.72,.46),(.76,.46)],nappe,10)
    if parasol:
        q.vertical(0,0,.7,2.5,.035,'Planche',n=5)
        lathe(q,0,0,[(1.98,1.32),(2.08,1.3),(2.56,.06)],ton or 'Toile',8,pi/8)
    for i in range(chaises):
        a = tau*i/chaises+.4
        chaise(q,.82*cos(a),.82*sin(a),0.,a-pi/2)
        if vie.random() < plein:
            personne(q,.8*cos(a),.8*sin(a),.5,a-pi/2,1.7,((-.16,-.42,.62),(.16,-.42,.62)),pose='assis',chapeau='Paille' if vie.random() < .2 else None)


def guirlande(q, a, b, creux=.16, n=9, r=.03):
    """Bulbs on a wire."""
    avant = None
    for i in range(n+1):
        t = i/n
        v = [a[k]+(b[k]-a[k])*t for k in range(3)]
        v[2] -= 4*creux*t*(1-t)
        if avant:
            q.tube(avant,tuple(v),.006,'Fonte',n=3)
        avant = tuple(v)
        if 0 < i < n:
            lathe(q,v[0],v[1],[(v[2]-.065,.008),(v[2]-.035,r),(v[2]-.005,.008)],'Verre de lanterne',6)


def lanterne(p, x, d, z, watt=0., h=.8, k=1.):
    p.vertical(x,d,z,z+h,.02*k,'Fonte',.012*k,6)
    p.vertical(x,d,z,z+.08,.04*k,'Fonte',.022*k,6)
    lathe(p,x,d,[(z+h,.022*k),(z+h+.1*k,.055*k),(z+h+.12*k,.055*k)],'Verre de lanterne',6)
    lathe(p,x,d,[(z+h+.12*k,.066*k),(z+h+.175*k,.006)],'Fonte',6)
    if watt:
        feu('Réverbère',x,d,z+h+.3,watt)


# A garden café on the island below the church.
p = city_parts()
sol_ile = JARDIN+.055
for i,(x,d,ton) in enumerate(((8.75,-12.5,'c8432f'),(10.35,-12.3,'Toile'),(11.9,-12.1,'2f6b52'),(9.7,-10.9,'d3963a'))):
    table(p,x,d,sol_ile,.4,ton,4,.5*i)
q = Cadre(p,11.3,-10.4,sol_ile,-.12)
q.block(0,0,.42,1.35,.8,.9,'Bois bleu')
batiere(q,1.35,.8,.86,.34,'Tuile rouge','Bois bleu',.2,.1,'Bois blanc')
plat(q,0,-.41,.36,1.05,.36,'honey')
q.block(0,-.47,.33,1.15,.2,.05,'Planche')
personne(q,.2,-.1,-.14,0.,.72,((-.2,-.4,1.),(.2,-.4,1.)),'f0e7d6')
mats_ = [(7.9,-13.1),(8.2,-10.4),(10.2,-9.9),(12.7,-11.3),(12.5,-13.3)]
for x,d in mats_:
    p.vertical(x,d,JARDIN,1.5,.03,'Planche',.022,5)
for (a,b),(c,e) in zip(mats_,mats_[1:]+mats_[:1]):
    guirlande(p,(a,b,1.46),(c,e,1.46),.16,9)
guirlande(p,(*mats_[0],1.46),(*mats_[3],1.46),.24,14)
guirlande(p,(*mats_[1],1.46),(*mats_[4],1.46),.24,14)
ponton(p,7.55,-12.2,-pi/2,1.4,.85)
p.draw('Guinguette',0,0,0)
feu('Guinguette',10.3,-12.4,1.15,46.,.4,'ffc070')

# Café tables, flower boxes and lamps along the houses.
p = city_parts()
K = .205                                                  # people here are a good third of a unit tall
for i,x in enumerate((-15.4,-13.1,-12.1,-10.7,-9.6,-7.3,-6.4,-5.3,-3.4,-2.5,-1.2,-.3,.9,1.7,4.4,5.3,6.2,9.2)):
    x, d, a = QUAI.at(T(x),.98+.1*(i%3))
    table(p,x,d,sol(x,d),K,('c8432f','Toile','2f6b52','d3963a','Toile','34608a')[i%6],(3,4)[i%2],a+.7*i,.75)
for i in range(3):
    x, d, a = QUAI.at(COIN+4.2+1.3*i,1.55)
    table(p,x,d,sol(x,d),K,('Toile','c8432f','d3963a')[i],4,a+i,.75)
for s in np.arange(T(-21.),COIN+30.,1.45):                  # geraniums on the parapet
    if abs(s-PONT) < .85:
        continue
    x, d, a = QUAI.at(s,.17)
    f = Cadre(p,x,d,float(vallee(d))+QUAI_H+.09,a)
    f.block(0,0,.04,.5,.1,.08,'Zinc clair')
    for i in range(6):
        boule(f,(i-2.5)*.08,0.,.12+.015*(i%2),.045,('d8352b','e76b92','d8352b','f3ead8')[(i+round(s))%4],5)
for i,s in enumerate(np.arange(T(-20.5),COIN+40.,1.9)):
    if abs(s-PONT) < .7:
        s = PONT-.75 if s < PONT else PONT+.75
    x, d, _ = QUAI.at(s,.42)
    lanterne(p,x,d,sol(x,d),24. if s < COIN+22. and i%2 == 0 else 0.,.82)
for i,(x,d) in enumerate(((3.1,1.2),(5.3,3.2),(7.4,3.),(10.,3.4),(12.1,8.),(-6.3,8.2),(-4.6,10.6),(6.9,9.6),(8.8,9.4))):
    lanterne(p,x,d,sol(x,d),30. if i < 6 else 0.,.9)
for i,(x,d) in enumerate(((18.95,-6.2),(18.55,.4),(19.2,6.),(21.2,8.6),(24.,8.8))):
    lanterne(p,x,d,rive_droite(x,d),24. if i%2 == 0 else 0.,.85)
for x,d,t in ((5.9,3.2,.4),(7.1,3.6,-.3),(9.7,2.6,.2),(-6.9,9.6,.5)):
    banc(Cadre(p,x,d,sol(x,d),0.,.42),0,0,0,t)
for x,d,t in ((19.6,-2.,-1.4),(19.7,4.4,-1.6),(21.,7.5,.1),(20.8,-3.2,.5)):
    banc(Cadre(p,x,d,rive_droite(x,d),0.,.5),0,0,0,t)
def etal(p, x, d, turn, tons, quoi):
    """A stall of the gardeners' market."""
    q = Cadre(p,x,d,sol(x,d),turn,K)
    q.block(0,0,.42,2.9,1.,.84,'Toile de jute')
    for i in range(6):
        for s in (0,1):
            ton = quoi[(i+3*s)%len(quoi)]
            boule(q,(i-2.5)*.46,-.28+.5*s,.98+.1*s,.21,ton,6)
            boule(q,(i-2.5)*.46+.16,-.12+.5*s,1.06+.1*s,.16,ton,5)
    for u in (-1.5,1.5):
        for v,h in ((-1.1,2.1),(.7,2.6)):
            q.vertical(u,v,0.,h,.04,'Bois blanc',n=4)
    for i in range(6):
        a, b = -1.65+.55*i, -1.1+.55*i
        q.face([(a,-1.35,2.02),(b,-1.35,2.02),(b,.9,2.68),(a,.9,2.68)],tons[i%2])
        q.face([(a,-1.35,1.8),(b,-1.35,1.8),(b,-1.35,2.02),(a,-1.35,2.02)],tons[i%2])
    personne(q,.4,.8,0.,0.,1.75)
    for u in (-.9,.3):
        personne(q,u+vie.uniform(-.2,.2),-1.6,0.,pi+vie.uniform(-.4,.4),1.7)


legumes = ('e8822a','7fae45','d8352b'), ('f3efdc','7a3345','8fb84a'), ('f6c93a','e8517e','b22e6e'), ('4b2a55','d8352b','8fb84a')
for i,(x,d,t) in enumerate(((9.3,-.9,.3),(10.6,.1,.5),(11.6,1.5,.85),(9.4,1.,.35))):
    etal(p,x,d,t,(('c8432f','Toile'),('2f6b52','Toile'),('d3963a','Toile'),('34608a','Toile'))[i],legumes[i])
for x,d,w in ((-2.05,-33.72,18.),(-6.72,-30.85,14.),(-9.55,-23.3,12.),(7.82,-24.5,12.),(6.3,-31.05,12.),(-9.4,-41.75,14.),(5.7,-41.5,16.),(10.9,-41.,12.),(17.6,-28.7,14.),(-17.8,-28.4,12.),(16.2,-21.,12.),(-7.3,-14.9,10.),(-4.75,-38.7,15.)):
    q = Cadre(p,x,d,JARDIN+.05)                           # lanterns on posts between the beds
    q.vertical(0,0,0,1.02,.03,'Pieu',.024,5)
    q.tube((0,0,.98),(.2,0,1.),.014,'Fonte',n=4)
    lathe(q,.2,0,[(.78,.03),(.8,.065),(.92,.06),(.95,.02)],'Verre de lanterne',6)
    feu('Jardin • lanterne',x+.35,d-.35,1.35,5.*w,.1,'ffbf78')
for u,v in ((1.77,-.39),(3.1,.39)):                         # two lamps and a few walkers on the bridge
    x, d = PONT_.point(u,v)[:2]
    lanterne(p,x,d,tablier(u)+.2,0.,.62)
p.draw('Terrasses du quai',0,0,0)
r = Random(12)


def gens(points, z=sol, nombre=(1,2,2,3)):
    return [(x,d,float(z(x,d))+.012,r.choice(nombre)) for x,d in points]


le_long = lambda ligne, a, b, o, n, e=.12: [ligne.at(a+(b-a)*(i+r.uniform(.1,.9))/n,o+r.uniform(-e,e))[:2] for i in range(n)]
strollers('Quai • passants',2,gens(le_long(QUAI,T(-20.),T(12.),.62,22,.08))+gens(le_long(QUAI,COIN,COIN+34.,1.5,18,.4)),habits,.37)
strollers('Place • passants',3,gens([(3.1,-.4),(2.8,.9),(3.3,2.2),(2.6,3.4),(4.3,2.9),(5.4,1.9),(6.6,3.4),(7.9,2.3),(8.7,2.7),(10.2,1.2),(11.2,3.),(12.2,5.4),(11.9,7.4),(6.9,4.6),(5.2,5.),(9.6,-.6),(3.6,4.3),(2.4,4.1),(1.9,2.9),(12.1,9.8),(-5.4,8.2),(-7.6,10.4)]),habits,.37)
strollers('Parc • promeneurs',4,gens([(18.8,-4.6),(18.6,-1.2),(18.9,2.4),(18.9,6.6),(19.2,10.8),(20.8,8.3),(23.2,8.6),(21.2,-3.8),(23.,6.9),(20.4,-6.6)],rive_droite),habits,.42)
strollers('Pont • passants',5,[(*PONT_.point(u,v)[:2],tablier(u)+.012,n) for u,v,n in ((.9,.12,2),(2.1,-.14,1),(2.9,.1,2),(4.2,-.05,1))],habits,.37)

# Floodlights on Notre-Dame, on Saint-Leu and on the ramparts.
for u,v,z,w,(a,b,c) in ((7.6,2.5,.3,34.,(4.6,.7,2.6)),(5.6,4.1,.3,36.,(3.4,.9,3.2)),(3.,4.4,.3,36.,(2.3,.9,3.4)),(.3,5.6,.3,46.,(.1,2.4,4.4)),(-2.5,4.2,.3,40.,(-2.6,.8,3.4)),(-4.8,4.2,.3,42.,(-4.6,.8,3.6)),(-7.4,4.4,.4,46.,(-6.4,1.6,4.8)),
                        (2.68,1.7,3.6,5.,(2.4,.6,4.6)),(-3.1,1.7,3.6,5.,(-3.,.6,4.6)),(1.1,1.1,5.6,16.,(0.,0.,8.6)),(-5.4,.2,6.1,14.,(-6.6,.9,5.8))):
    feu('Notre-Dame • projecteur',*notre_dame.point(u,v,z),w,.3,'ffd9ac',notre_dame.point(a,b,c))
for u,v,z,w,(a,b,c) in ((1.9,-.6,.3,26.,(.4,-.4,2.6)),(1.7,2.6,.3,24.,(.5,1.8,1.))):
    feu('Saint-Leu • projecteur',*eglise.point(u,v,z),w,.25,'ffd9ac',eglise.point(a,b,c))
for a in (-2.6,-1.6):
    f = Cadre(city_parts(),*FORT,rive_droite(20.5,14.),.23)
    feu('Citadelle • projecteur',*f.point(7.6*cos(a),7.6*sin(a),.4),34.,.3,'ffc890',f.point(5.4*cos(a),5.4*sin(a),.8))

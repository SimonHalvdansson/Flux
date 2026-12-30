"""Huelva. The old ore pier of the Río Tinto mines on the Odiel, from above the riverside promenade towards the south-west (bearing about 225 degrees).

The evening sun stands on the right, in the west. From left to right: the point of land with the monument to Columbus, the wood and the lighthouse behind it,
the mouth of the river with the open Atlantic, the pier in the middle, the salt marshes of the Odiel with the road on its dam, the salt works and Punta Umbría.
Drawn from memory, without research notes. Liberties: the monument (154 degrees), the lighthouse and the three ships of Columbus, which lie at La Rábida, are
moved into the picture. The monument is turned towards the viewer and larger than its distance allows. The pier is shorter, higher and more sharply curved than
the real one, and its upper deck climbs from the shore. Invented: everything on the promenade, the jetty, the small craft and what lies where in the marsh.
"""
from math import atan2, ceil, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from civic import tricolour
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 14., 4.
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 480.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
marea, linea, mar = -1., .405, 100.                 # height of the tide, the horizon in the frame, depth of the last water that is modelled
_caida = lens.recede(4., marea, mar, linea)


# --- Places and scale ------------------------------------------------------------------------

def ease(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


_ds = np.arange(-90.,150.,.2)
_agua = np.array([_caida(float(d)) for d in _ds])
_filas = np.array([lens.see(0.,float(d),float(z))[1] for d,z in zip(_ds,_agua)])


def agua(d):
    """Level of the water at a depth. It falls away towards the horizon."""
    return np.interp(d,_ds,_agua) if np.ndim(d) else float(np.interp(d,_ds,_agua))


def hondo(top):
    """Depth of the water that shows at a height in the frame."""
    n = int((mar+90.)/.2)+1
    d = np.interp(-np.asarray(top,float),-_filas[:n],_ds[:n])
    return d if np.ndim(top) else float(d)


def sitio(u, top):
    """The point of the water (x, d) that shows at u, top."""
    d = hondo(top)
    return lens.x+u/lens.scale(d,agua(d)), d


def medida(d):
    """Metres of the model for a real metre at a depth. Things shrink faster than the lens would have them."""
    return float(np.interp(d,(-60.,-30.,-10.,5.,15.,25.,35.,45.,60.,80.,100.),(.40,.38,.33,.28,.225,.165,.125,.10,.075,.055,.045)))


def aire(d):
    """Share of haze on something at a depth."""
    return .44*max(0.,min(1.,(d-10.)/88.))**.8


class Escala(Frame):
    """A frame laid out in real metres, each k metres of the model."""
    def __init__(self, name, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__(name,x,d,z,turn)
        self.k = k
        self.x, self.d, self.z = self.x*k, self.d*k, self.z*k

    def p(self, x, d, z):
        return super().p(float(x),float(d),float(z))

    def child(self, x=0., d=0., z=0., turn=0., name=None, k=1.):
        other = super().child(x,d,z,turn,name)
        other.__class__ = Escala
        other.x, other.d, other.z, other.k = other.x*k, other.d*k, other.z*k, self.k*k
        return other

    def tube(self, a, b, radius, mat, end=None, n=6):
        p, q = self.p(*a), self.p(*b)
        along = (q-p).normalized()
        side = along.cross(self.d if abs(along.dot(self.z)) > .72*self.k else self.z).normalized()
        other = along.cross(side)
        v = [base+(cos(2*pi*i/n)*side+sin(2*pi*i/n)*other)*w*self.k for base,w in ((p,radius),(q,radius if end is None else end)) for i in range(n)]
        self.parts.add(v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],mat)

    def beam(self, a, b, width, depth, mat):
        super().beam(a,b,width*self.k,depth,mat)


def en_agua(name, u, top, turn=0., k=None, z=0.):
    """A frame on the water at a place in the frame."""
    x, d = sitio(u,top)
    return Escala(name,x,d,agua(d)+z,turn,k or medida(d))


def lugar(f, x, d, z=0.):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,z)
    return C*p.x-S*p.y, S*p.x+C*p.y, p.z


def virado(f, points):
    """The points of a face, turned so that it looks at the camera."""
    a, b, c = (f.p(*p) for p in points[:3])
    return points if (b-a).cross(c-a).dot(xyz(0.,-1.,.25)) > 0. else points[::-1]


def prisma(f, loop, z0, z1, mat, top=None):
    """Upright walls over a counterclockwise outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def loft(f, rings, mat, lid=True):
    """Join rings of points, given from the bottom up and counterclockwise."""
    n = len(rings[0])
    f.shape([p for r in rings for p in r],[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(rings)-1) for i in range(n)]
            +([tuple(range(n*len(rings)-n,n*len(rings)))] if lid else []),mat)


def torno(f, levels, mat, n=8, x=0., d=0., lid=True, fase=None):
    """Stack regular polygons given as (height, radius)."""
    fase = pi/n if fase is None else fase
    loft(f,[[(x+r*cos(fase+2*pi*i/n),d+r*sin(fase+2*pi*i/n),z) for i in range(n)] for z,r in levels],mat,lid)


def curva(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(16):
            t = j/16.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(tuple(points[-1][:2]))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out


def contorno(points, rough=0., seed=1, step=.3):
    """A closed, smooth outline. rough breaks up the line as the tide does."""
    p = np.array(curva(list(points)+[points[0]],step))
    out = rough*bd._fractal(.6*p[:,0],.6*p[:,1],seed,4,.6)
    return np.stack((p[:,0]+out*np.sin(p[:,2]),p[:,1]-out*np.cos(p[:,2])),1)


def dentro(loop, X, Y):
    """Distance from a closed outline, positive inside."""
    X, Y = np.asarray(X,float), np.asarray(Y,float)
    px, py = np.asarray(loop,float).T
    qx, qy = np.roll(px,-1), np.roll(py,-1)
    level = np.where(np.abs(qy-py) < 1e-9,1e-9,qy-py)
    out = np.empty(X.size)
    for k in range(0,X.size,4000):
        x, y = X.ravel()[k:k+4000,None], Y.ravel()[k:k+4000,None]
        u, v = qx-px, qy-py
        t = np.clip(((x-px)*u+(y-py)*v)/np.maximum(1e-12,u*u+v*v),0.,1.)
        near = np.sqrt(np.min((x-px-t*u)**2+(y-py-t*v)**2,axis=1))
        inside = np.count_nonzero(((py > y) != (qy > y)) & (x < px+(qx-px)*(y-py)/level),axis=1)%2
        out[k:k+4000] = np.where(inside,near,-near)
    return out.reshape(X.shape)


def a_linea(line, X, Y, wide=None):
    """Distance from a polyline, less its half width, which may taper from wide[0] to wide[1]."""
    X, Y = np.asarray(X,float), np.asarray(Y,float)
    best = np.full(X.shape,1e9)
    for i,(p,q) in enumerate(zip(line,line[1:])):
        u, v = q[0]-p[0], q[1]-p[1]
        t = np.clip(((X-p[0])*u+(Y-p[1])*v)/(u*u+v*v+1e-12),0.,1.)
        best = np.minimum(best,np.hypot(X-p[0]-t*u,Y-p[1]-t*v)-(0. if wide is None else wide[0]+(wide[1]-wide[0])*(i+t)/(len(line)-1)))
    return best


def luz(f, name, at, watts, radius, tone, toward=None, **share):
    """A lamp with its own hours, given as shares of its power by phase."""
    ob = lamp(name,f.p(*at),watts,radius,tone,f.p(*toward) if toward else None)
    ob.visible_glossy = False
    for frame,phase in moments:
        key(ob.data,'energy',watts*(dict(dawn=.3,day=0.,evening=.14,dusk=.8,night=1.)|share)[phase],frame)


def malla(name, points, faces, mat, campos, smooth=True):
    """A mesh from arrays, with fields for its material. Drops the points that no face uses."""
    used, back = np.unique(faces,return_inverse=True)
    ob = mesh(name,[xyz(*p) for p in points[used].tolist()],back.reshape(-1,4).tolist(),mat,smooth)
    for label,values in campos.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.asarray(values,np.float32).ravel()[used])
    return ob, used


def cuadros(n, m, use):
    """The cells of an n x m grid that are in use, as quads that look up when rows run away and columns to the right."""
    i, j = np.nonzero(use)
    return np.stack((i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1),1)


def esquinas(mask, how=np.logical_or):
    """Whether any (or all) corners of the cells of a grid are marked."""
    return how(how(mask[:-1,:-1],mask[1:,:-1]),how(mask[1:,1:],mask[:-1,1:]))


def filas(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round(abs(b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Cal','f8f4ea','ddd6c6'), ('Crema','f1e2c0','d5c096'), ('Ocre','e6b45a','bf8a3a'), ('Piedra','cdbfa4','a39478'), ('Sillar','ddcfb3','b7a888'), 
        ('Mampuesto','b4a084','8a765c'), ('Madera','a3744c','70492f'), ('Viga','6b4f3a','453226'), ('Travesaño','7d614a','553f30'), ('Barandal','8d6b4d','644a35'),
        ('Tablón 0','c2a988','a08667'), ('Tablón 1','b59b7b','94795b'), ('Tablón 2','ccb596','ab9272'), ('Tablón 3','a98e70','866c51'), ('Corteza','7d5f47','503c2d'), ('Estípite','a08263','6d543e'),
        ('Roble','8c5c38','633d25'), ('Roble claro','ab7748','7d5230'), ('Roble oscuro','5f3d28','3f281a'), ('Brea','33291f','1f1914'), ('Cubierta','c9a274','9a7650'), 
        ('Toldo crudo','f3ead6','ddd0b4'), ('Obra viva','8f3a2a','65281f'), ('Mimbre','b98d58','8b6539'), ('Mineral','94503a','66332a')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.01))
for name,tone,shade,rough,metal in (('Hierro','39322e','241f1d',.5,.32), ('Hierro viejo','4b3a31','2e2420',.62,.2), ('Marea','4d4a3a','322f26',.7,0.), ('Raíl','75604f','503f34',.42,.55), ('Caldera','2a2d30','1a1c1f',.36,.4)):
    surface(name,tone,rough,metal,(shade,(3.,3.,2.2),.004))
for name,tone in (
        ('Blanco','fcf9f2'), ('Rojo','cf2f28'), ('Azul','2168b0'), ('Azul claro','6cb6dc'), ('Azul marino','1f3b62'), ('Verde','1f8055'), ('Verde claro','7cc08a'), ('Verde oscuro','23493b'), ('Amarillo','f8c531'), ('Naranja','f07d2a'),
        ('Rosa','e0628a'), ('Lila','9e8fc6'), ('Turquesa','3ab4ae'), ('Negro','26262b'), ('Gris','b8b7b1'), ('Gris oscuro','5b5f66'), ('Piel','dba078'), ('Piel morena','ab7350'), ('Piel clara','edbb98'), ('Pelo','3a2a22'), ('Pelo claro','a8804e'),
        ('Paja','e6cd92'), ('Goma','2a2a2e'), ('Sombra','3b332d'), ('Cabo','b9a37c'), ('Jarcia','4a3b2e'), ('Flamenco','f8a6ae'), ('Flamenco vivo','ee5d70'), ('Pluma','fbf7ef'), ('Pluma negra','2c2a2e'), ('Latón','d9a548'), ('Cruz','c22a26')):
    surface(name,tone,.55)
surface('Acero','c8cdce',.28,.6)
surface('Farola','2f3638',.42,.4)
surface('Farol','ffd693',.32,glow=6.)
surface('Luz blanca','fff0cc',.3,glow=8.)
surface('Luz roja','ff3a2c',.32,glow=6.)
for name,tone,shade in (('Lona 0','f8f0dd','e5d7b9'), ('Lona 1','f0e5cb','dccba6'), ('Lona 2','fcf6e8','ece0c6'), ('Lona 3','eadcbd','d2c099'), ('Vela roja','d9483a','bc372c'), ('Vela blanca','fbf8f0','e9e3d4')):
    foliage(name,tone,(shade,(1.4,1.4,.7),.004))              # sails let some of the light through

cristales = []
for i,(base,shade,tint,gain) in enumerate((
        ('56748a','33475b','986549',.02), ('64737f','353e4c','c78747',.05), ('4b6277','2c3444','ffc065',.6),
        ('4a4b4f','232329','ffbe73',1.6), ('584b44','2b2328','ef9340',1.2), ('656060','2d2b34','ffd291',2.))):
    cristales.append('Cristal %d'%i)
    bs = surface(cristales[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',dict(dawn=.5,day=.02,evening=.5,dusk=.95,night=1.05)[phase]*gain,frame)

for family,tones in (
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78')),
        ('Pino',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a')),
        ('Árbol',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Olivo',('3f4f38','55664a','6d7d5c','85946f','9faa84','b7be9a','ccd0b2')),
        ('Buganvilla',('7c2350','a3246a','c42f82','dc4a9a','ea74b4','f29bc9','f7c1dc')),
        ('Naranjo',('1f4530','285a37','35703f','4a8648','679b52','86b062','a8c57c')),
        ('Margarita',('c98f1e','e0a828','f0bd35','f7cf55','fadf85','fcebb0','fdf4d4')),
        ('Clavel',('8a1f2a','ad2830','cc3536','e04a44','ea6a5c','f28f7e','f7b3a4')),
        ('Jacaranda',('5a4a8c','6f5aa8','8670bf','9d88d0','b5a2de','cbbbe9','ded3f1')),
        ('Marisma',('4a5a38','5d7040','74884a','8c9a52','a5a85a','bfb668','d4c884')),
        ('Salicornia',('5e2f2c','7f3c33','a04c3b','bb6246','cf7d58','dd9c78','e6b99a'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


lejos = 12.,.02,100.,.46                                 # haze over the low land, by depth
for name,tone,shade in (('Asfalto','8b8a88','777675'), ('Arcén','dcd2bc','c4b79c'), ('Piedra lejana','a89c89','8a7f6e'), ('Piedra oscura','85796a','675d51'), ('Ribera seca','bda780','a08b64'), ('Sal','fdfaf4','ebe5db'), ('Camino','dcc498','c9ae80'), ('Corteza lejana','7d5f47','5d4633')):
    bd._fade(surface(name,tone,.8,texture=(shade,(1.8,1.8,1.8),.01)),lejos,.12)
for i,tone in enumerate(('e8a7b4','f4e9e3','a3c4d2','d98698','cbd9dd')):
    bd._fade(surface('Balsa %d'%i,tone,.16,.12),lejos,.12)
for family,tones in (
        ('Pino lejano',('2c4a35','375c3e','466f45','5b8449','749a54','8fb064','a9c27c')),
        ('Marisma lejana',('55683c','667a43','7c8f4c','98a558','b3b364','d0c47c','dfd59a')),
        ('Salicornia lejana',('6e362f','8c4031','a94f3b','c4674a','d58560','e2a581','ecbf9f'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(7.,7.,7.),.02))
        bd._fade(material('%s %d'%(family,i)),lejos,.12)


def lejano(tone, d, glow=0., shade=.86):
    """A tone seen through the air at a depth. glow is the floodlight on it at night."""
    share = round(aire(d)*20.)/20.
    if not glow:
        return bd._matter(tone,share,.1,shade=shade,grain=1.4)
    label = 'Lejos • %s %.2f %.2f'%(tone,share,glow)
    if label not in bpy.data.materials:
        bs = surface(label,tone,.85).node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value = color('%02x%02x%02x'%tuple(round(int(tone[i:i+2],16)*k) for i,k in ((0,1.),(2,.84),(4,.62))))
        for frame,phase in moments:
            key(bs.inputs['Emission Strength'],'default_value',glow*dict(dawn=.2,day=0.,evening=.05,dusk=.6,night=1.)[phase],frame)
        bd._fade(bpy.data.materials[label],share,.1)
    return bpy.data.materials[label]


def dato(g, label):
    return g.node('Attribute',attribute_name=label).outputs['Fac']


def filo(g, value, edge, soft=.02):
    """1 where a value lies below an edge, with a narrow transition."""
    return g.node('MapRange',value,edge-soft,edge+soft,1.,0.).outputs[0]


def matices(g, a, b, scale):
    """Two tones mottled into each other."""
    return g.blend(g.node('MapRange',g.noise(1.,5.,(scale,)*3),.36,.64).outputs[0],color(a),color(b))


def terreno(name, low, high, looks, wet=None, grain=1.7, veil=None):
    """Natural ground of two tones. Others grow over it where a number of the mesh says so."""
    g = bd._Graph(surface(name,low,.92))
    def cover(label, scale, soft=.3, wild=.9):
        share = g.math('MULTIPLY_ADD',g.noise(1.,5.,(scale,)*3),wild,g.math('MULTIPLY_ADD',g.noise(1.,3.,(6.*scale,)*3),.5,dato(g,label)))
        return g.node('MapRange',share,.5*wild+.75-soft,.5*wild+.75+soft).outputs[0]
    out = matices(g,low,high,grain)
    for label,a,b,scale in looks:
        out = g.blend(cover(label,scale),out,matices(g,a,b,2.3*scale))
    if wet:
        share = cover('Mojado',1.6)
        out = g.blend(share,out,color(wet))
        g.set(g.bs.inputs['Roughness'],g.math('MULTIPLY_ADD',share,-.6,.9))
    g.set(g.bs.inputs['Base Color'],out)
    if veil:
        bd._fade(material(name),veil,.12)


# --- The near bank ---------------------------------------------------------------------------

# The edge of the quay from the right to the left, with the land on its left-hand side. The pier crosses it at s = 0.
paso = .25
orilla = curva([(64.,-64.6),(40.,-51.),(24.,-42.3),(10.,-35.2),(0.,-30.2),(-8.,-26.4),(-16.,-23.),(-24.,-20.2),(-34.,-17.6),(-64.,-12.)],paso)
cero = min(range(len(orilla)),key=lambda i: abs(orilla[i][0]+8.))
_borde = np.array([p[:2] for p in orilla[::-1]])


def paseo(s, r=0.):
    """The point s metres along the quay, to the right of the pier, and r metres inland, with the bearing of the quay in degrees."""
    i, r = min(len(orilla)-1.001,max(0.,cero-float(s)/paso)), float(r)
    a, b, t = orilla[int(i)], orilla[int(i)+1], i-int(i)
    x, d, h = (a[k]+t*(b[k]-a[k]) for k in range(3))
    return x-r*sin(h), d+r*cos(h), degrees(h)-180.


def tierra_adentro(X, D):
    """Metres inland from the quay, roughly."""
    return .89*(np.interp(X,_borde[:,0],_borde[:,1])-D)


def en_paseo(name, s, r, turn=0., k=None, z=0.):
    """A frame on the promenade. It looks towards the viewer, square to the quay."""
    x, d, h = paseo(s,r)
    return Escala(name,x,d,z,h+turn,k or medida(d))


# Paths of yellow sand, paved places, beds and the playground, all in (s, r).
sendas = [([p[:2] for p in curva(points,.5)],half) for points,half in (
    ([(-60.,17.),(-46.,16.),(-34.,17.6),(-22.,15.4),(-12.,17.4),(-3.,20.6),(4.,21.6),(10.2,20.6),(16.,18.2),(22.,18.6),(30.,16.6),(40.,18.4),(54.,16.4),(70.,17.)],.72),
    ([(12.2,5.4),(11.9,8.6),(13.6,11.),(17.3,12.2)],.5), ([(17.3,12.2),(18.,15.2),(16.6,18.4)],.5), ([(24.4,5.4),(25.4,9.),(24.7,13.),(24.4,18.6)],.5), ([(36.,5.4),(35.,9.6),(37.4,16.6)],.5),
    ([(1.,5.4),(.4,9.),(1.8,13.4),(.4,18.6)],.5))]
plazas = ((11.4,18.4,2.5), (17.3,12.2,1.6), (1.7,13.4,1.7), (29.,10.6,1.9))
terraza = 14.8,20.8,5.3,10.3                       # of the café: s0, s1, r0, r1
recreo = contorno([(18.4,13.4),(19.8,11.),(22.4,10.6),(23.7,12.4),(22.6,14.8),(19.8,15.2)],0.,1,.2)
arriates = ((9.8,7.7,1.3,.65,.2), (10.8,10.8,1.,.5,-.5), (14.3,17.,2.2,.6,.02), (19.4,17.,1.2,.55,.3), (21.6,17.2,1.8,.6,.2), (23.,8.,.8,.5,.3), (31.2,7.4,1.5,.6,.1), (33.6,10.6,1.5,.7,.3), (27.2,13.2,1.3,.6,.4), (38.6,7.,1.4,.55,.1),
            (4.2,11.2,1.2,.6,.6), (4.8,15.4,1.5,.65,-.2), (-1.9,8.8,1.5,.65,.2), (-2.4,12.8,1.2,.7,.8), (3.4,18.2,1.7,.6,.2), (6.8,21.6,1.6,.6,.2), (-6.,7.,1.3,.55,.1))


def en_arriate(S, R):
    out = np.full(np.shape(S),9.)
    for s,r,a,b,t in arriates:
        u, v = (S-s)*cos(t)+(R-r)*sin(t), (R-r)*cos(t)-(S-s)*sin(t)
        out = np.minimum(out,(np.hypot(u/a,v/b)-1.)*b)
    return out


def en_senda(S, R):
    return np.min([a_linea(line,S,R,(half,half)) for line,half in sendas],0)


def en_plaza(S, R):
    s0, s1, r0, r1 = terraza
    return np.min([np.hypot(S-s,R-r)-q for s,r,q in plazas]+[np.maximum(np.maximum(s0-S,S-s1),np.maximum(r0-R,R-r1))],0)


def libre(s, r, margin=.3):
    """True if a point of the garden lies on the lawn."""
    p, q = np.array([s]), np.array([r])
    return r > 5.9+margin and en_senda(p,q)[0] > margin and en_plaza(p,q)[0] > margin and dentro(recreo,p,q)[0] < -margin


def pavimento():
    """The ground of the promenade: a walk of pale slabs along the water, a red cycle way, lawns and paths of yellow sand. All lines are drawn by the shader."""
    g = bd._Graph(surface('Paseo','7f9a4f',.93))
    s, r, senda, plaza, juego, arriate = (dato(g,label) for label in ('S','R','Senda','Plaza','Juego','Arriate'))
    def raya(value, pitch, wide):
        return g.math('LESS_THAN',g.math('FRACT',g.math('ADD',g.math('DIVIDE',value,pitch),400.)),wide/pitch)
    def dentro_de(value, a, b):
        return g.math('MULTIPLY',g.math('GREATER_THAN',value,a),g.math('LESS_THAN',value,b))
    stone = color('d8cbb0')
    out = matices(g,'6b8a42','9cb35f',1.1)
    out = g.blend(g.node('MapRange',g.noise(1.,4.,(.34,)*3),.56,.7).outputs[0],out,color('b9b26c'))
    out = g.blend(filo(g,arriate,.05),out,stone)
    out = g.blend(filo(g,arriate,0.),out,matices(g,'5f4634','7d5f46',3.))
    out = g.blend(filo(g,senda,.06),out,stone)
    out = g.blend(filo(g,senda,0.),out,matices(g,'d9a95f','ecc684',1.6))
    slabs = matices(g,'dfd0b4','eee3cd',2.4)
    joints = g.math('MAXIMUM',raya(s,.62,.022),raya(r,.62,.022))
    floor = g.blend(g.math('MULTIPLY',joints,.5),slabs,color('a8977a'))
    out = g.blend(filo(g,plaza,.07),out,stone)
    out = g.blend(filo(g,plaza,0.),out,floor)
    cell = g.node('TexVoronoi',g.node('NewGeometry').outputs['Position'],None,.62)
    hue = g.node('ValToRGB',g.node('SeparateXYZ',cell.outputs['Color']).outputs[0])
    hue.color_ramp.interpolation = 'CONSTANT'
    for e,(at,tone) in zip([hue.color_ramp.elements[0],hue.color_ramp.elements[1],hue.color_ramp.elements.new(.55),hue.color_ramp.elements.new(.8)],((0.,'5bb7b4'),(.3,'f2b25a'),(.55,'e98d6a'),(.8,'f5d77c'))):
        e.position, e.color = at, color(tone)
    out = g.blend(filo(g,juego,.08),out,stone)
    out = g.blend(filo(g,juego,0.),out,hue.outputs[0])
    out = g.blend(filo(g,r,5.72),out,stone)                                                   # the cycle way
    out = g.blend(filo(g,r,5.64),out,matices(g,'b2563f','c66a50',2.))
    dash = g.math('MULTIPLY',raya(s,1.3,.62),dentro_de(r,5.02,5.07))
    out = g.blend(g.math('MAXIMUM',dash,g.math('MAXIMUM',dentro_de(r,4.5,4.54),dentro_de(r,5.54,5.58))),out,color('f6eee0'))
    out = g.blend(filo(g,r,4.42),out,stone)
    out = g.blend(filo(g,r,4.34),out,matices(g,'7b9a4a','a3b765',1.4))                         # the strip with the palms
    out = g.blend(filo(g,r,3.52),out,color('b9a88b'))
    band = g.math('MAXIMUM',raya(s,4.96,.31),g.math('MAXIMUM',dentro_de(r,.62,.78),dentro_de(r,3.1,3.26)))
    out = g.blend(filo(g,r,3.44),out,g.blend(g.math('MULTIPLY',band,.75),floor,color('c98f6c')))
    g.set(g.bs.inputs['Base Color'],out)


def suelo_del_paseo():
    pavimento()
    ss = np.arange(-58.,76.,.45)
    rs = filas((.1,6.1,.4),(6.1,30.,.5),(30.,56.,1.3))
    at = np.array([[paseo(float(s),0.)[k] for k in range(3)] for s in ss])
    S, R = np.meshgrid(ss,rs,indexing='ij')
    h = np.radians(at[:,2]+180.)[:,None]
    X, D = at[:,:1]-R*np.sin(h), at[:,1:2]+R*np.cos(h)
    use = esquinas((np.abs(X) < np.interp(D,_ds,[lens.reach(float(d))+4. for d in _ds]))&(D > -76.))
    # Columns run to the right and rows towards the viewer, so the cells are turned over.
    faces = cuadros(len(ss),len(rs),use)[:,::-1]
    clip = lambda v: np.clip(v,-3.,3.)
    malla('Road bed',np.stack((X.ravel(),D.ravel(),np.zeros(X.size)),1),faces,'Paseo',dict(S=S,R=R,Senda=clip(en_senda(S,R)),Plaza=clip(en_plaza(S,R)),Juego=clip(-dentro(recreo,S,R)),Arriate=clip(en_arriate(S,R))))
    f = Frame('Pretil del muelle')                                                            # coping and handrail along the water
    line = [(s,*paseo(s,0.)) for s in np.arange(-56.,74.1,1.)]
    for (s,x,d,h),(t,p,q,e) in zip(line,line[1:]):
        ring = [[(a-r*sin(radians(b+180.)),c+r*cos(radians(b+180.)),z) for r,z in ((-.26,-.3),(.24,-.3),(.24,.07),(-.26,.07))] for a,c,b in ((x,d,h),(p,q,e))]
        f.shape(ring[0]+ring[1],[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],'Sillar')
    f = Frame('Barandilla del paseo')
    line = [paseo(s,-.02) for s in np.arange(-46.,60.1,1.24)]
    for i,((x,d,h),(p,q,e)) in enumerate(zip(line,line[1:])):
        f.tube((x,d,.05),(x,d,.46),.021,'Acero',n=5)
        for z,r in ((.45,.02),(.31,.009),(.19,.009)):
            f.tube((x,d,z),(p,q,z),r,'Acero',n=4)


# --- Shores across the water -----------------------------------------------------------------

def plano(top):
    """Height in the frame as metres on a map. Shapes on the flat land are laid out in (u, plano) as the picture shows them, 2.2 times as high."""
    return (np.asarray(top,float)-.4)*98.3


def mapa(points):
    return [(u,float(plano(t))) for u,t in points]


def cuadricula(us, tops):
    """A grid that is even in the frame, from the front to the back: u, plano, x and d."""
    d = hondo(tops)
    U, Q = np.meshgrid(us,plano(tops),indexing='ij')
    D = np.broadcast_to(d,U.shape)
    return U, Q, lens.x+U/lens.scale(d,agua(d))[None,:], D


punta = contorno(mapa([(-40.,.4965),(-26.,.4925),(-20.,.4855),(-15.5,.4775),(-11.8,.4695),(-8.8,.4625),(-6.4,.4582),(-5.4,.4538),(-6.,.4495),(-9.,.4475),(-14.,.446),(-22.,.445),(-40.,.4445)]),.12,3)
marjal = contorno(mapa([(-1.5,.4505),(.2,.4605),(1.7,.4745),(3.6,.4925),(6.,.5075),(8.4,.5165),(11.4,.5195),(15.,.5185),(19.,.5155),(24.,.5125),(40.,.509),(40.,.4435),(16.,.4445),(6.,.4445),(.6,.4448),(-1.3,.4468)]),.2,5)
umbria = contorno(mapa([(-2.,.4325),(-.4,.4358),(3.5,.4385),(9.,.4395),(16.,.4395),(40.,.4392),(40.,.4215),(16.,.4218),(6.,.4222),(1.2,.4238),(-.8,.4265),(-1.9,.4292)]),.1,7)
mazagon = contorno(mapa([(-40.,.4382),(-20.,.4375),(-12.,.4362),(-7.8,.4342),(-5.6,.4315),(-4.9,.4292),(-5.8,.4268),(-9.,.4248),(-16.,.4238),(-40.,.4236)]),.1,9)
esteros = [([p[:2] for p in curva(mapa(points),.12)],wide) for points,wide in (
    ([(4.6,.5075),(5.8,.5025),(4.7,.4975),(6.9,.4935),(9.2,.4912),(8.,.4868),(5.4,.4835),(3.7,.4785),(5.2,.4735),(8.4,.4715)],(.36,.13)),
    ([(9.6,.521),(10.8,.5145),(9.2,.5088),(11.4,.5038),(14.8,.5045),(17.2,.4998),(15.,.4942),(12.2,.4905),(13.8,.4862),(18.4,.4848),(24.,.4872)],(.42,.15)),
    ([(16.4,.5195),(18.2,.5128),(21.4,.5088),(26.,.5098)],(.34,.2)), ([(17.2,.4998),(20.6,.4962),(23.,.4992),(27.,.4968)],(.24,.14)), ([(11.4,.5038),(12.9,.5088),(15.6,.5108)],(.2,.08)),
    ([(6.9,.4935),(6.2,.4888),(4.1,.4902)],(.2,.08)), ([(1.6,.4738),(3.1,.4682),(2.2,.4632),(4.4,.4592),(7.4,.4568)],(.26,.1)), ([(8.4,.4715),(11.6,.4742),(14.,.4718),(19.,.4728),(26.,.4708)],(.2,.12)), ([(9.2,.4912),(11.,.4938)],(.18,.07)))]
carretera = [p[:2] for p in curva(mapa([(40.,.4905),(26.,.4868),(18.,.4818),(12.2,.4776),(7.2,.4722),(3.4,.4652),(.8,.4578),(-1.,.4512),(-2.1,.4478),(-2.7,.4458)]),.25)]
balsas = mapa([(6.4,.4662),(16.6,.4702),(20.4,.4588),(8.2,.4542)])      # the corners of the salt pans: front left, front right, back right, back left


def costa(name, loop, mat, box, alto, campos):
    """Low land across the water, as a grid that is even in the frame. alto gives its height in frame metres from the distance to the shore."""
    u0, u1, front, back, step = box
    us, tops = np.arange(u0,u1+step,step), np.arange(front,back,-step/145.)
    U, Q, X, D = cuadricula(us,tops)
    w = dentro(loop,U,Q)
    h = alto(w,U,Q)
    ob, _ = malla(name,np.stack((X.ravel(),D.ravel(),(agua(D)+h/lens.scale(D,agua(D))).ravel()),1),cuadros(len(us),len(tops),esquinas(w > -.3)),mat,campos(w,U,Q,h))
    return ob


def salvaje(U, Q, seed, scale):
    return np.clip(.5+1.2*bd._fractal(scale*U,scale*Q,seed,4),0.,1.)


def en_estero(U, Q):
    return np.min([a_linea(line,U,Q,wide) for line,wide in esteros],0)+.07*bd._fractal(1.6*U,1.6*Q,31,3)


def relieve(w, U, Q):
    """The marsh in frame metres above the water: a flat table, cut by creeks and pools."""
    creek = np.minimum(en_estero(U,Q),np.where(a_linea(carretera,U,Q) < .5,9.,1.)*9.)
    pool = ease((bd._fractal(.8*U,.8*Q,37,3)-.3)/.08)*(w > .7)
    pan = dentro(balsas,U,Q)
    table = .07+.045*bd._fractal(1.4*U,1.4*Q,33,3)-.13*pool*(pan < -.3)
    h = -.09+(table+.09)*ease((w+.12)/.34)
    h = -.1+(h+.1)*ease((creek+.02)/.2)
    road = a_linea(carretera,U,Q)
    h = np.where(pan > -.25,.05,h)
    return np.where(road < .32,np.minimum(h,.05),h)


def marismas():
    terreno('Marjal','667a43','8d9c56',(('Paja','bba660','d8c582',.9),('Rojo','8a4a38','b96f50',1.2),('Barro','6d5c49','8f7b62',1.6)),'574b3d',1.5,lejos)
    terreno('Bajío','cdb68e','e0cda8',(('Barro','a08d70','b8a585',.8),),'93836a',1.4,lejos)
    terreno('Ribera','8b9a56','a9ae6c',(('Arena','d9c08e','e8d4a8',.9),),'9a8a6c',1.2,lejos)
    terreno('Dunas','e8d6ae','dcc594',(('Matorral','6f8456','8f9c66',1.),),'c4ad82',1.3,lejos)
    def fields(w, U, Q, h):
        creek = en_estero(U,Q)
        near = np.exp(-np.maximum(0.,np.minimum(creek,w))/.34)
        return dict(Paja=.9*ease((salvaje(U,Q,41,.5)-.52)/.2),Rojo=np.maximum(.95*ease((salvaje(U,Q,43,.42)-.5)/.16),.75*near*salvaje(U,Q,45,1.)),Barro=1.15*np.exp(-(np.maximum(0.,creek)/.12)**2)+.7*np.exp(-(np.maximum(0.,w)/.16)**2),
                    Mojado=1.2*ease((.035-h)/.05))
    costa('Bank',marjal,'Marjal',(-2.6,27.8,.5235,.4405,.125),relieve,fields)
    costa('Canal bank',punta,'Ribera',(-27.6,-5.,.5,.442,.17),lambda w,U,Q: -.1+.24*ease((w+.15)/.8)+.03*salvaje(U,Q,51,.7),lambda w,U,Q,h: dict(Arena=1.1*np.exp(-(np.maximum(0.,w)/.35)**2),Mojado=ease((.03-h)/.05)))
    costa('Fine shingle',umbria,'Dunas',(-2.6,27.8,.4425,.4195,.17),lambda w,U,Q: -.1+.15*ease((w+.1)/.4)+.2*ease((w-.2)/1.)*salvaje(U,3.*Q,53,.8)*np.exp(-((Q-2.55)/.4)**2),
          lambda w,U,Q,h: dict(Matorral=1.1*ease((w-.15)/.4)*salvaje(U,Q,55,.9),Mojado=ease((.02-h)/.05)))
    costa('Fine shingle',mazagon,'Dunas',(-27.6,-4.4,.441,.4215,.17),lambda w,U,Q: -.1+.15*ease((w+.1)/.4)+.2*ease((w-.2)/1.)*salvaje(U,3.*Q,57,.8)*np.exp(-((Q-2.65)/.4)**2),
          lambda w,U,Q,h: dict(Matorral=1.15*ease((w-.15)/.4)*salvaje(U,Q,59,.9),Mojado=ease((.02-h)/.05)))


# Sandbanks in the river, as (x, d, half length, half width, bearing).
bajios = ((4.4,-9.6,4.6,.85,.12), (9.6,-12.4,2.6,.6,-.1), (1.8,17.6,2.9,1.2,.2), (-17.,6.2,3.4,1.2,-.05), (15.4,3.6,4.2,1.1,.05))


def bajio(X, D):
    """Height of the sandbanks over the water."""
    out = np.full(np.shape(X),-.4)
    for i,(x,d,a,b,t) in enumerate(bajios):
        u, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)-.35*b*np.sin(1.1*(X-x)+i)
        q = np.hypot(u/a,v/b)+.16*bd._fractal(.7*X,1.3*D,61+i,3)
        out = np.maximum(out,np.where(q < 1.9,.075*(1.-q*q),-.4))
    return out


def bancos_de_arena():
    for i,(x,d,a,b,t) in enumerate(bajios):
        xs, ds = np.arange(x-1.45*a,x+1.45*a,.2), np.arange(d-2.2*b-.3*a,d+2.2*b+.3*a,.14)
        X, D = np.meshgrid(xs,ds,indexing='ij')
        h = bajio(X,D)
        malla('Shore',np.stack((X.ravel(),D.ravel(),(agua(D)+h).ravel()),1),cuadros(len(xs),len(ds),esquinas(h > -.12)),'Bajío',dict(Barro=salvaje(X,D,63+i,.8),Mojado=1.1*ease((.045-h)/.05)))


# --- The river and the sea -------------------------------------------------------------------

# What is under way, as (x, d, heading, length, strength of the wake).
rumbos = []


def agua_material():
    """Silver and rose in the evening: calm lanes mirror the sky, ruffled ones take its low colours. Foam, shallows and the path of the low sun come from the mesh."""
    g = bd._Graph(material('Fjord'))
    tree, bs = g.nt, g.bs
    tree.nodes['Bump'].inputs['Distance'].default_value = .016
    for slot,value in (('Roughness',.12),('Metallic',.3),('Specular IOR Level',.42)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('2c6480'), color('5590ab')
    grain = lambda scale,low,high: g.node('MapRange',g.noise(1.,2.8,scale),low,high).outputs[0]
    place = g.node('NewGeometry').outputs['Position']
    along = [g.node('VectorMath',place,tuple(k*v for v in xyz(*axis)),operation='DOT_PRODUCT').outputs['Value'] for axis,k in (((1.,0.,0.),1.4),((0.,1.,0.),4.4))]
    glint = g.node('MapRange',g.node('TexNoise',g.node('CombineXYZ',*along).outputs[0],None,1.,2.2,.55).outputs[0],.47,.66).outputs[0]
    # The sheet falls towards the horizon but mirrors the sky as level water does.
    level = g.node('VectorMath',g.node('Attribute',attribute_name='Caida').outputs['Vector'],tuple(xyz(0.,1.,0.)),g.node('NewGeometry').outputs['Normal'],operation='MULTIPLY_ADD')
    g.set(tree.nodes['Bump'].inputs['Normal'],g.node('VectorMath',level.outputs[0],operation='NORMALIZE').outputs[0])
    out = g.blend(dato(g,'Bajo'),ramp.outputs[0],color('b3b493'))
    low = g.node('RGB')
    for frame,phase in moments:
        key(low.outputs[0],'default_value',color(dict(dawn='e6bcc0',day='a4cbdb',evening='efbfae',dusk='9a83ad',night='33466f')[phase]),frame)
    out = g.blend(dato(g,'Viento'),out,low.outputs[0])
    g.set(bs.inputs['Base Color'],out)
    path = g.node('MixRGB',None,dato(g,'Sol'),dato(g,'Alba'))           # below the setting sun, and at dawn below the rising one
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
        key(bs.inputs['Emission Color'],'default_value',color('ffcb92',dict(dawn=.5,evening=1.2,dusk=.16).get(phase,0.)),frame)
    g.set(bs.inputs['Emission Strength'],g.math('MULTIPLY',path.outputs[0],glint))
    foam = dato(g,'Espuma')
    lace = g.math('SMOOTH_MIN',g.math('MULTIPLY',foam,grain((3.2,3.2,1.),.2,.5)),g.math('MULTIPLY',foam,grain((6.5,6.5,1.),.24,.46)),.1)
    white = g.node('BsdfDiffuse',color('f4fbfa'))
    g.set(tree.nodes['Material Output'].inputs['Surface'],g.node('MixShader',lace,bs.outputs[0],white.outputs[0]).outputs[0])
    bd._fade(material('Fjord'),(30.,0.,mar,.62),.55)


def estelas(X, D):
    """White water behind whatever is under way."""
    out = np.zeros(X.shape)
    for x,d,turn,l,power in rumbos:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        back = np.maximum(0.,-s-.3*l)
        arms = np.exp(-((np.abs(v)-.11*l-.15*(back+.2*l))/(.07+.03*back))**2)*np.exp(-back/(.7*l))*(s < .42*l)
        trail = np.exp(-(v/(.05+.06*l+.05*back))**2)*np.exp(-back/(1.1*l))*(s < -.4*l)
        out = np.maximum(out,power*np.maximum(.75*arms,trail))
    return out


def ria():
    """One sheet of water from the quay to the horizon, with its shallows, lanes of wind and the path of the sun."""
    agua_material()
    rows = filas((-76.,-40.,.9),(-40.,8.,.4),(8.,44.,.5),(44.,mar+3.,.9))
    t = np.linspace(-1.,1.,141)[:,None]
    X = np.array([lens.reach(d)+3. for d in rows])*t
    D = np.broadcast_to(rows,X.shape)
    calm = np.interp(D,(-20.,20.,50.),(1.,.5,.12))
    Z = calm*(.011*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.007*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    scale = np.array([lens.scale(d,agua(d)) for d in rows])
    U, Q = X*scale, np.broadcast_to(plano(np.array([lens.see(0.,d,agua(d))[1] for d in rows])),X.shape)
    far = D > 4.
    shore = np.full(X.shape,-9.)
    for loop in (punta,marjal,umbria,mazagon):
        shore = np.where(far,np.maximum(shore,dentro(loop,U,Q)),shore)
    wild = np.clip(.5+.9*bd._fractal(.5*X,.5*D,41,3),0.,1.)
    bank = bajio(X,D)
    low = np.maximum(np.maximum(.75*np.exp(np.minimum(0.,shore)/.35)*far,.9*ease((bank+.42)/.42)),.35*np.exp(-np.maximum(0.,-tierra_adentro(X,D))/1.4))
    edge = np.maximum(np.exp(-((bank+.03)/.03)**2),np.exp(-((shore+.07)/.05)**2)*far)
    tide = bd._fractal(.06*X+.02*D,.4*D-.06*X,47,4)
    away = np.clip((D+2.)/60.,0.,1.)
    fields = dict(Espuma=np.maximum(.32*wild*edge,estelas(X,D)),Bajo=np.clip(low*(.6+.4*wild),0.,.92),Viento=np.clip(.1+.62*np.clip(.5+1.4*tide,0.,1.)*(.55+.45*away)+.14*away,0.,.8),
                  **{label:np.exp(-((U-at)/(.75+.028*np.maximum(0.,-10.-D)))**2)*np.interp(D,(-70.,-30.,-8.,30.),(.25,.8,1.,1.)) for label,at in (('Sol',sunset),('Alba',sunrise))})
    use = ~esquinas(tierra_adentro(X,D) > .9,np.logical_and)
    ob, used = malla('Ría de Huelva',np.stack((X.ravel(),D.ravel(),(agua(D)+Z).ravel()),1),cuadros(*X.shape,use),'Fjord',{label:np.clip(v,0.,1.) for label,v in fields.items()})
    slope = np.array([(agua(d+.2)-agua(d-.2))/.4 for d in rows])
    fall = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3)).reshape(-1,3)[used]
    ob.data.attributes.new('Caida','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())
    bd.water('Atlántico',near=mar-.5,far=150.,level=agua(mar)-.25,top=linea+.0004,haze=(.58,.78),glitter=1.)


# --- People, birds and plants ----------------------------------------------------------------

ropa = 'Blanco','Blanco','Rojo','Azul','Azul claro','Verde','Amarillo','Naranja','Rosa','Turquesa','Lila','Azul marino','Crema'


def persona(f, rng, h=1.7, sentada=False, gorro=None, camisa=None, brazo=None):
    """Somebody in real metres, looking towards -d. brazo raises the arms towards a point."""
    h *= rng.uniform(.92,1.06)
    cloth, legs = camisa or rng.choice(ropa), rng.choice(('Azul marino','Azul marino','Crema','Sombra','Azul'))
    skin, step = rng.choice(('Piel','Piel','Piel clara','Piel morena')), rng.uniform(.02,.1)*h
    if sentada:
        f = f.child(0.,0.,-.24*h)
    for s in (-1,1):
        if sentada:
            f.line([(s*.06*h,0.,.5*h),(s*.07*h,-.24*h,.48*h),(s*.07*h,-.25*h,.24*h)],.05*h,legs,n=4)
        else:
            f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.47*h),.045*h,legs,.055*h,n=4)
        hand = brazo or (s*.15*h,-.06*h-s*step,.5*h)
        f.tube((s*.11*h,0.,.78*h),hand,.032*h,cloth if h > 1.6 else skin,.026*h,n=4)
    f.tube((0.,0.,.44*h),(0.,0.,.81*h),.1*h,cloth,.125*h,n=6)
    f.lump(0.,0.,.905*h,.062*h,.068*h,.085*h,skin,n=6,bands=3)
    if gorro or rng.random() < .28:
        f.tube((0.,0.,.94*h),(0.,0.,.955*h),.13*h,gorro or 'Paja',n=8)
        f.tube((0.,0.,.95*h),(0.,0.,1.02*h),.075*h,gorro or 'Paja',.06*h,n=7)
    else:
        f.lump(0.,.03*h,.935*h,.066*h,.058*h,.07*h,rng.choice(('Pelo','Pelo','Pelo claro','Cal')),n=6,bands=3)


def flamenco(f, comiendo=False, h=1.5):
    f.lump(0.,0.,.6*h,.19*h,.085*h,.1*h,'Flamenco',n=6,bands=3)
    f.lump(-.09*h,0.,.6*h,.15*h,.09*h,.07*h,'Flamenco vivo',n=5,bands=2)
    for s in (-1,1):
        f.tube((.01*h,s*.03*h,.54*h),(.03*h+s*.03*h,s*.035*h,-.06*h),.016*h,'Flamenco vivo',n=3)
    neck = [(.15*h,0.,.62*h),(.26*h,0.,.55*h),(.3*h,0.,.34*h),(.27*h,0.,.14*h),(.33*h,0.,.06*h)] if comiendo else [(.14*h,0.,.63*h),(.25*h,0.,.68*h),(.21*h,0.,.82*h),(.21*h,0.,.96*h),(.28*h,0.,1.02*h)]
    f.line(neck,.03*h,'Flamenco',n=4)
    x, _, z = neck[-1]
    f.lump(x,0.,z,.05*h,.035*h,.035*h,'Flamenco',n=5,bands=2)
    f.tube((x+.03*h,0.,z-.005*h),(x+.1*h,0.,z-.05*h),.022*h,'Pluma negra',.008*h,n=4)


def gaviota(f, l, giro):
    """A gliding gull."""
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Pluma',n=6,bands=3)
    for s in (-1,1):
        a, b, c, e, g = (.07*l,0.,.02*l), (-.09*l,0.,.02*l), (.08*l,s*.3*l,(.12+giro*s)*l), (-.05*l,s*.3*l,(.12+giro*s)*l), (-.06*l,s*.62*l,(.04+2.*giro*s)*l)
        f.face(virado(f,[a,b,e,c]),'Pluma')
        f.face(virado(f,[c,e,g]),'Gris')
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Pluma',n=5,bands=2)


def posada(f, h=.34):
    """A gull on its feet."""
    f.lump(0.,0.,.6*h,.42*h,.17*h,.19*h,'Pluma',n=6,bands=3)
    f.lump(-.12*h,0.,.68*h,.36*h,.15*h,.12*h,'Gris',n=5,bands=2)
    f.lump(.34*h,0.,.92*h,.13*h,.11*h,.12*h,'Pluma',n=5,bands=2)
    f.tube((.42*h,0.,.92*h),(.62*h,0.,.86*h),.04*h,'Amarillo',.012*h,n=3)
    for s in (-1,1):
        f.tube((0.,s*.06*h,.46*h),(0.,s*.06*h,0.),.025*h,'Naranja',n=3)


def palmera(f, h, rng, canaria=False, cerca=True):
    """A slim fan palm of the promenade, or a stout Canary palm with a full round head. In metres of the model."""
    f = Frame.child(f,0.,0.,0.,rng.uniform(0.,360.),name='Palmeras • troncos') if type(f) is Frame else f
    lean, r = rng.uniform(-.04,.04)*h, (.062 if canaria else .03)*h**.7
    f.tube((0.,0.,-.05),(lean*.4,0.,h*.5),r*1.25,'Estípite',r*.9,n=7)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.9,'Estípite',r*(1.3 if canaria else .95),n=7)
    crown = f.child(lean,0.,h,name='Crown clusters • palmeras')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,-.02,r*1.7,r*1.7,r*1.9,'Palma 1',rng,n=6)
    count, steps = (34 if canaria else 28) if cerca else 15, 6 if cerca else 4
    for i in range(count):
        a, y = 2.39996*i+rng.uniform(-.12,.12), i/(count-1.)
        length = (.74 if canaria else .6)*h**.5*rng.uniform(.88,1.12)*(1.-.2*y)
        mat = 'Palma %d'%min(6,int(.9+3.6*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),length*((.44+.8*y)*t-(1.14-.55*y)*t*t)
        spine = [at(j/steps) for j in range(steps+1)]
        for j in range(steps):
            p, q = spine[j], spine[j+1]
            u, v = [(.07 if cerca else .13)*length*sin(pi*(.08+.9*k/steps)) for k in (j,j+1)]
            for s in (-1,1):
                edge = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                crown.face([p,q,edge[1],edge[0]][::s],mat)
                if cerca and j:
                    leaf(crown,p,length*(.3-.023*j),length*.048,a+s*(1.15-.075*j),-length*(.1+.02*j),mat)
    crown.finish_crown(first)


def arbol(f, name, family, h, r, rng, count=7, flat=.65, tonos=(2,4), denso=True):
    """A crown of sprays on a short trunk, in metres of the model."""
    f.tube((0.,0.,-.05),(.03*h,0.,h*.62),.045*h**.7,'Corteza',.028*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.7*sqrt((i+.3)/count)
        s = r*rng.uniform(.36,.48)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.36-q*.5)*flat+rng.uniform(-.04,.04)*h,s,s,s*(flat+.1),'%s %d'%(family,rng.randint(*tonos)),rng,n=6,close=denso)
    crown.finish_crown(first)


def pino(f, h, rng, count=6):
    """An umbrella pine: a bare trunk that forks below a wide flat crown."""
    for s in (-1,1):
        f.tube((.02*h,0.,.5*h),(.02*h+s*.2*h,.08*s*h,.76*h),.022*h**.7,'Corteza',.012*h**.7,n=4)
    arbol(f,'Pinus pinea • paseo','Pino',h,.45*h,rng,count,.34)


def mata(name, x, d, z, r, family, rng, tonos=(1,2,2,3,4), low=.62, denso=False):
    """A cushion of plants."""
    f = Frame(name,x,d,z-.12*r,rng.uniform(0.,360.))
    first = len(f.parts.faces)
    f.spray(0.,0.,.4*r,r,r*rng.uniform(.7,1.),low*r,'%s %d'%(family,rng.choice(tonos)),rng,n=5,close=denso)
    f.finish_crown(first)


# --- The ore pier ----------------------------------------------------------------------------

eje = curva([(-5.5,-46.),(-5.9,-40.),(-6.35,-33.),(-6.6,-26.),(-6.3,-19.4),(-4.95,-13.3),(-2.2,-8.5),(1.4,-5.2),(4.9,-3.55),(8.45,-2.3)],.1)
eje = eje[:-1]
fin = (len(eje)-1)*.1
vuela = 9.6                                         # where the ramp of masonry ends and the trestle begins
orilla_s = next(i for i,p in enumerate(eje) if tierra_adentro(np.array([p[0]]),np.array([p[1]]))[0] < 0.)*.1
frente, fondo, lado = -1.42, 1.42, .1               # edges of the lower deck, and the near edge of the upper one, in metres to the left of the line


def en_eje(s, y=0.):
    """The point s metres along the pier and y metres to the left of its line, with its bearing."""
    i = min(len(eje)-1.001,max(0.,s*10.))
    a, b, t = eje[int(i)], eje[int(i)+1], i-int(i)
    x, d, h = (a[k]+t*(b[k]-a[k]) for k in range(3))
    return x-y*sin(h), d+y*cos(h), h


def bajo(s):
    """Height of the lower deck. It climbs from the garden over the promenade."""
    return .04+1.24*float(ease(s/10.4))


def alto(s):
    """Height of the upper deck, which rises out of the lower one."""
    return bajo(s)+1.62*float(ease((s-11.2)/14.5))


def tira(name, s0, s1, y0, y1, z0, z1, mat, step=.5):
    """A beam that follows the line of the pier between two offsets and two heights, which may depend on s."""
    n = max(1,ceil((s1-s0)/step-1e-6))
    points = []
    for i in range(n+1):
        s = s0+(s1-s0)*i/n
        a, b = (v(s) if callable(v) else v for v in (z0,z1))
        for y,z in ((y0,a),(y1,a),(y1,b),(y0,b)):
            x, d, _ = en_eje(s,y)
            points.append((float(x),float(d),float(z)))
    f = Frame(name)
    f.shape(points,[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(n) for j in range(4)]+[(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)],mat)


def barra(name, s, y, z, t, w, q, r, mat, n=5, end=None):
    """A round bar between two points given along, beside and above the line."""
    a, b = en_eje(s,y), en_eje(t,w)
    Frame(name).tube((a[0],a[1],z),(b[0],b[1],q),r,mat,end,n=n)


def muelle(rng):
    """The trestle of iron columns, its two decks of timber, the rails and the buffers."""
    iron, wood = 'Muelle • hierro', 'Muelle • vigas'
    # The ramp: a bank of rubble with a coping, up to the first columns.
    for y0,y1 in ((frente-.12,frente+.16),(fondo-.16,fondo+.12)):
        tira('Muelle • rampa',0.,vuela,y0,y1,-.12,lambda s: bajo(s)+.1,'Mampuesto')
        tira('Muelle • rampa',-.0,vuela+.06,y0-.04,y1+.04,lambda s: bajo(s)+.1,lambda s: bajo(s)+.17,'Sillar')
    tira('Muelle • rampa',vuela-.3,vuela+.02,frente+.1,fondo-.1,-.12,lambda s: bajo(s)-.06,'Mampuesto')
    x, d, h = en_eje(.0)
    f = Frame('Muelle • rampa',x,d,0.,degrees(h))
    for y in (frente+.02,fondo-.02):                                                             # gate posts at the foot
        f.box(-.12,y,.42,.42,.42,.86,'Sillar')
        f.box(-.12,y,.88,.52,.52,.08,'Piedra')
        f.lump(-.12,y,1.03,.15,.15,.15,'Hierro',n=8,bands=4)
    n = int((fin-.12)/.17)                                                                       # boards of the lower deck
    for i in range(n):
        s = .1+.17*i
        tira('Muelle • tablas',s,s+.158,frente+(.18 if s < vuela else 0.),fondo-(.18 if s < vuela else 0.),lambda s: bajo(s)-.05,bajo,'Tablón %d'%rng.choice((0,0,1,1,2,2,3)),1.)
    for y in (-1.22,-.6,0.,.6,1.22):                                                             # beams below it
        tira(wood,vuela+.02,fin-.04,y-.06,y+.06,lambda s: bajo(s)-.21,lambda s: bajo(s)-.054,'Viga')
    tira(wood,vuela,fin,frente-.07,frente-.004,lambda s: bajo(s)-.2,lambda s: bajo(s)+.05,'Barandal')
    tira(wood,vuela,fin,fondo+.004,fondo+.07,lambda s: bajo(s)-.2,lambda s: bajo(s)+.05,'Barandal')
    bents = [vuela+.55+1.42*i for i in range(int((fin-vuela-.6)/1.42)+1)]
    bents[-1] = fin-.22
    rows = (-1.2,-.42,.42,1.2)
    for i,s in enumerate(bents):
        wet = s > orilla_s+.2
        foot, top = (-1.9 if wet else -.12), bajo(s)-.34
        for y in rows:
            x, d, _ = en_eje(s,y)
            f = Frame(iron)
            f.tube((x,d,foot),(x,d,top),.068,'Hierro',n=8)
            if wet:
                f.tube((x,d,-1.3),(x,d,-.72),.078,'Marea',.074,n=8)
            else:
                f.tube((x,d,-.1),(x,d,.07),.17,'Sillar',.15,n=8)
            for z in (top-.02,.5*(top-.6)) if wet else (top-.02,):
                f.tube((x,d,z-.03),(x,d,z+.03),.105,'Hierro viejo',n=8)
        tira(iron,s-.05,s+.05,-1.36,1.36,top,top+.055,'Hierro',1.)
        tira(wood,s-.1,s+.1,-1.4,1.4,top+.055,top+.13,'Viga',1.)
        low = -.58 if wet else .16
        for y0,y1 in zip(rows,rows[1:]):                                                         # bracing across
            barra(iron,s-.02,y0,low+.05,s-.02,y1,top-.1,.02,'Hierro',4)
            barra(iron,s+.02,y1,low+.05,s+.02,y0,top-.1,.02,'Hierro',4)
        barra(iron,s,rows[0],low,s,rows[-1],low,.034,'Hierro',5)
        if i:
            r = bents[i-1]
            low = low if wet and r > orilla_s+.2 else max(low,.16)
            if not (r < orilla_s < s or r < orilla_s-4.6 < s or r < orilla_s-3. < s):          # the walk and the cycle way pass below
                for y in (rows[0],rows[-1]):
                    barra(iron,r,y-.022,low,s,y-.022,top-.1,.02,'Hierro',4)
                    barra(iron,s,y+.022,low,r,y+.022,top-.1,.02,'Hierro',4)
                    barra(iron,r,y,low,s,y,low,.032,'Hierro',5)
    # The upper deck on its own columns along the far side.
    first = next(s for s in bents if alto(s)-bajo(s) > .3)
    start = next(s for s in np.arange(vuela,fin,.1).tolist() if alto(s)-bajo(s) > .1)
    tira(wood,start,first,lado+.06,fondo-.06,bajo,lambda s: alto(s)-.06,'Viga')
    for y in (lado+.12,.76,fondo-.12):
        tira(wood,first-.05,fin-.04,y-.055,y+.055,lambda s: alto(s)-.2,lambda s: alto(s)-.062,'Viga')
    for i,s in enumerate(bents):
        if s < first:
            continue
        z, top = bajo(s), alto(s)-.32
        for y in (lado+.12,fondo-.12):
            x, d, _ = en_eje(s,y)
            f = Frame(iron)
            f.tube((x,d,z-.01),(x,d,top),.055,'Hierro',n=8)
            f.tube((x,d,z),(x,d,z+.05),.1,'Hierro viejo',n=8)
            f.tube((x,d,top-.05),(x,d,top),.088,'Hierro viejo',n=8)
        tira(wood,s-.085,s+.085,lado-.04,fondo+.06,top,top+.12,'Viga',1.)
        if top-z > .45:
            barra(iron,s-.02,lado+.12,z+.12,s-.02,fondo-.12,top-.08,.018,'Hierro',4)
            barra(iron,s+.02,fondo-.12,z+.12,s+.02,lado+.12,top-.08,.018,'Hierro',4)
            if i and bents[i-1] >= first:
                r = bents[i-1]
                barra(iron,r,fondo-.142,bajo(r)+.12,s,fondo-.142,top-.08,.018,'Hierro',4)
                barra(iron,s,fondo-.098,z+.12,r,fondo-.098,alto(r)-.4,.018,'Hierro',4)
            reach = min(.42,.6*(top-z))
            for side in (-1,1):                                                                 # knee braces towards the viewer
                if vuela < s+side*reach < fin:
                    barra(iron,s,lado+.1,top-reach,s+side*reach,lado+.1,top+.02,.022,'Hierro',4)
    for i in range(int((fin-start)/.21)):                                                        # sleepers and boards
        s = start+.21*i
        tira('Muelle • traviesas',s,s+.1,lado-(.06 if i%4 else .14),fondo+(.06 if i%4 else .14),lambda s: alto(s)-.06,alto,'Travesaño' if i%3 else 'Viga',1.)
    tira('Muelle • traviesas',start,fin-.05,1.13,1.33,alto,lambda s: alto(s)+.022,'Tablón 1')
    for y in (.4,.76):
        tira('Muelle • raíles',start-1.2,fin-.36,y-.018,y+.018,lambda s: alto(s)+.001,lambda s: alto(s)+.05,'Raíl')
    tira(wood,start+1.4,fin,lado+.005,lado+.085,lambda s: alto(s)+.001,lambda s: alto(s)+.09,'Barandal')
    x, d, h = en_eje(fin-.3)                                                                     # the buffers at the end of the line
    f = Frame('Muelle • topes',x,d,alto(fin),degrees(h))
    for y in (.34,.82):
        f.box(0.,y,.2,.1,.1,.4,'Madera')
        f.beam((-.42,y,.03),(-.03,y,.32),.08,.09,'Madera')
        f.tube((-.05,y,.33),(-.17,y,.33),.045,'Hierro',.06,n=8)
    f.box(-.02,.58,.33,.12,.86,.16,'Travesaño')
    f.box(-.082,.58,.33,.006,.8,.07,'Rojo')


bancos = [14.6+5.7*i for i in range(int((fin-16.)/5.7)+1)]


def barandilla_del_muelle(rng):
    """Railings, lamps, benches and life buoys of the lower deck."""
    name = 'Muelle • barandilla'
    for y in (frente-.03,fondo+.03):
        s0 = vuela-.4 if y < 0. else vuela+.1
        posts = np.linspace(s0,fin-.03,round((fin-s0)/.71)+1).tolist()
        for s in posts:
            x, d, _ = en_eje(s,y)
            Frame(name).tube((x,d,bajo(s)-.02),(x,d,bajo(s)+.36),.019,'Hierro',n=5)
        for z,r in ((.13,.0085),(.24,.0085)):
            for a,b in zip(posts,posts[1:]):
                barra(name,a,y,bajo(a)+z,b,y,bajo(b)+z,r,'Hierro',4)
        tira(name,s0,fin,y-.032,y+.032,lambda s: bajo(s)+.355,lambda s: bajo(s)+.395,'Barandal')
    x, d, h = en_eje(fin-.03)
    f = Frame(name,x,d,bajo(fin),degrees(h))
    for z,r in ((.13,.0085),(.24,.0085),(.37,.022)):
        f.tube((0.,frente,z),(0.,fondo,z),r,'Hierro' if r < .01 else 'Barandal',n=5)
    for y in (-.7,0.,.7):
        f.tube((0.,y,-.02),(0.,y,.36),.019,'Hierro',n=5)
    spots = [1.2+2.84*i for i in range(int((fin-1.)/2.84)+1)]
    for i,s in enumerate(spots):
        x, d, h = en_eje(s,frente+.13)
        f = Frame('Muelle • farolas',x,d,bajo(s),degrees(h))
        f.tube((0.,0.,-.01),(0.,0.,.16),.05,'Farola',.036,n=8)
        f.tube((0.,0.,.16),(0.,0.,1.22),.024,'Farola',.018,n=7)
        f.line([(0.,0.,1.2),(0.,.09,1.3),(0.,.2,1.3)],.014,'Farola',n=5)
        torno(f,((1.16,.03),(1.19,.062),(1.29,.074)),'Farol',8,0.,.22)
        torno(f,((1.29,.1),(1.35,.05),(1.38,.012)),'Farola',8,0.,.22)
        luz(f,'Muelle • farola',(0.,.24,1.1),30.,.1,'ffb868')
    for s in bancos:                                                                             # benches with their backs to the upper deck
        x, d, h = en_eje(s,-.12)
        f = Frame('Muelle • bancos',x,d,bajo(s),degrees(h))
        for j in range(3):
            f.box(0.,-.02-.075*j,.17,.72,.062,.025,'Madera')
        for j in range(2):
            f.box(0.,.055+.012*j,.25+.08*j,.72,.02,.06,'Madera')
        for u in (-.28,.28):
            f.box(u,-.08,.078,.03,.2,.156,'Hierro')
            f.tube((u,.03,.15),(u,.08,.37),.013,'Hierro',n=4)


def gente_del_muelle(rng):
    """Strollers, anglers and children on the lower deck."""
    def at(s, y, turn):
        x, d, h = en_eje(s,y)
        return Escala('Muelle • gente',x,d,bajo(s),degrees(h)+turn,medida(d)*.98)
    for i in range(24):
        s = 3.4+(fin-4.6)*(i+rng.uniform(.0,.7))/24.
        if min(abs(s-q) for q in bancos) < .55:
            continue
        way = rng.choice((90.,-90.))
        y = rng.uniform(-.8,-.5)
        for k in range(rng.choice((1,2,2,3))):
            small = k == 2 or rng.random() < .15
            persona(at(s+rng.uniform(-.06,.06),y+.24*k-.1,way+rng.uniform(-14.,14.)),rng,1.15 if small else 1.7)
    for i in range(13):                                                                          # anglers lean over the rail
        s = orilla_s+3.+(fin-orilla_s-3.7)*(i+rng.uniform(0.,.6))/13.
        f = at(s,frente+.2,rng.uniform(-24.,24.))
        persona(f,rng,1.72,brazo=(.05,-.52,1.24))
        tip = (rng.uniform(-.5,.5),-3.5,2.9)
        f.line([(.03,-.3,1.05),(.04,-1.4,1.95),(tip[0]*.6,-2.6,2.62),tip],.024,'Jarcia',n=3)
        f.tube(tip,(tip[0],tip[1]-.35,-(bajo(s)-marea)/f.k),.008,'Blanco',n=3)
        f.tube((.6,.1,0.),(.6,.1,.34),.15,rng.choice(('Azul claro','Blanco','Rojo')),.17,n=7)
    for s in bancos:
        for u in rng.sample((-.62,0.,.62),rng.choice((1,2,2))):
            x, d, h = en_eje(s,-.16)
            f = Escala('Muelle • gente',x,d,bajo(s),degrees(h),medida(d)*.98)
            persona(f.child(u,-.06,.6),rng,sentada=True)


# --- Ships and boats -------------------------------------------------------------------------

class Casco:
    """A hull in real metres, its bow towards +x and the water at z = 0. piel() maps t from stern to bow and v from the water to the rail onto the planking."""
    def __init__(self, f, l, beam, mid, stern, bow, rake=.09, transom=.62, n=16, fondo=.5, lleno=2.6):
        self.f, self.l, self.beam, self.mid, self.stern, self.bow, self.rake, self.transom, self.fondo, self.lleno = f, l, beam, mid, stern, bow, rake, transom, fondo, lleno
        self.ts = [1.-(1.-i/n)**1.3 for i in range(n+1)]

    def borda(self, t):
        """Height of the rail."""
        return self.mid+self.stern*max(0.,(.42-t)/.42)**1.7+self.bow*max(0.,(t-.5)/.5)**2.2

    def manga(self, t):
        """Half the beam at the rail."""
        aft, fore = max(0.,(.42-t)/.42), max(0.,(t-.48)/.52)
        return .5*self.beam*(1.-(1.-self.transom)*aft**2.2)*max(0.,1.-fore**self.lleno)**.72

    def piel(self, t, v, s=-1, out=0.):
        aft, fore = max(0.,(.34-t)/.34), max(0.,(t-.48)/.52)
        q = max(0.,min(1.,v))
        b = self.manga(t)
        w = b*(.88-.34*fore**1.5-.2*aft**1.6)
        return (self.l*(t-.5)-self.rake*self.l*(1.-q)**1.6*fore**2.2+.045*self.l*aft**2*(1.-q)+out*.8*fore**3,s*(w+(b-w)*q**.7+out),v*self.borda(t))

    def traca(self, t0, t1, v0, v1, mat, out=.02, s=-1, n=None):
        """A strip on the planking."""
        n = n or max(1,round((t1-t0)*len(self.ts)))
        for i in range(n):
            a, b = t0+(t1-t0)*i/n, t0+(t1-t0)*(i+1)/n
            self.f.face(virado(self.f,[self.piel(a,v0,s,out),self.piel(b,v0,s,out),self.piel(b,v1,s,out),self.piel(a,v1,s,out)]),mat)

    def casco(self, tracas, regala='Roble oscuro', cubierta='Cubierta', dentro_=None):
        """Planking, rail, deck and stern. tracas are (v, material) from the bottom up, each up to its v."""
        f, wide = self.f, .024*self.beam+.03
        for s in (-1,1):
            for a,b in zip(self.ts,self.ts[1:]):
                low = -.4
                for v,mat in tracas:
                    quad = [self.piel(a,low,s),self.piel(b,low,s),self.piel(b,v,s),self.piel(a,v,s)]
                    f.face(quad if s < 0 else quad[::-1],mat)
                    low = v
                p, q = self.piel(a,1.,s,.3*wide), self.piel(b,1.,s,.3*wide)
                e, g = ((x,y-s*min(abs(y),wide),z) for x,y,z in (p,q))
                top = [p,q,(*g[:2],g[2]+.3*wide),(*e[:2],e[2]+.3*wide)]
                f.face(top if s < 0 else top[::-1],regala)
                inner = [e,g,(g[0],g[1],g[2]-self.fondo-.05),(e[0],e[1],e[2]-self.fondo-.05)]
                f.face(inner if s < 0 else inner[::-1],dentro_ or tracas[-1][1])
        for a,b in zip(self.ts[:-1],self.ts[1:]):
            y, w = max(0.,self.manga(a)-.7*wide), max(0.,self.manga(b)-.7*wide)
            u, v = self.piel(a,1.)[0], self.piel(b,1.)[0]
            f.face([(u,-y,self.borda(a)-self.fondo),(v,-w,self.borda(b)-self.fondo),(v,w,self.borda(b)-self.fondo),(u,y,self.borda(a)-self.fondo)],cubierta)
        for (v,mat),low in zip(tracas,[-.4]+[v for v,_ in tracas]):
            a, b = self.piel(0.,low), self.piel(0.,v)
            f.face([(a[0],-a[1],a[2]),(a[0],a[1],a[2]),(b[0],b[1],b[2]),(b[0],-b[1],b[2])],mat)
        rows = [self.piel(1.,v)[::2] for v in (-.3,0.,.25,.5,.75,1.)]                            # the stem
        r = .018*self.beam+.02
        for (a,b),(c,e) in zip(rows,rows[1:]):
            f.shape([(p,y,q) for p,q in ((a-.05,b),(a+1.6*r,b),(c+1.6*r,e+(.1 if e == rows[-1][1] else 0.)),(c-.05,e)) for y in (-r,r)],((0,2,4,6),(7,5,3,1),(0,1,3,2),(2,3,5,4),(4,5,7,6)),regala)

    def castillo(self, t0, t1, z0, z1, mat, out=.0, n=6, cubierta='Cubierta', lances=.62, puntal=.95):
        """An upper work between two stations, from height z0(t) to a deck at z1, with an open rail above."""
        f = self.f
        ts = [t0+(t1-t0)*i/n for i in range(n+1)]
        low = [z0(t) if callable(z0) else z0 for t in ts]
        side = lambda t,s,z: (self.l*(t-.5),s*(max(.12*self.beam,self.manga(min(t,.985)))+out),z)
        for s in (-1,1):
            for i in range(n):
                quad = [side(ts[i],s,low[i]),side(ts[i+1],s,low[i+1]),side(ts[i+1],s,z1),side(ts[i],s,z1)]
                f.face(quad if s < 0 else quad[::-1],mat)
        for i,flip in ((0,False),(n,True)):
            quad = [side(ts[i],1,low[i]),side(ts[i],-1,low[i]),side(ts[i],-1,z1),side(ts[i],1,z1)]
            f.face(quad[::-1] if flip else quad,mat)
        for i in range(n):
            f.face([side(ts[i],-1,z1),side(ts[i+1],-1,z1),side(ts[i+1],1,z1),side(ts[i],1,z1)],cubierta)
        def rail(a, b, first=0):
            m = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/lances))
            for k in range(first,m):
                x, y = a[0]+(b[0]-a[0])*k/m, a[1]+(b[1]-a[1])*k/m
                f.box(x,y,z1+.5*puntal,.13,.13,puntal,'Roble oscuro')
            for z,w in ((z1+puntal,.16),(z1+.52*puntal,.09)):
                f.tube((a[0],a[1],z),(b[0],b[1],z),w*.62,'Roble claro',n=4)
        for s in (-1,1):
            for a,b in zip(ts,ts[1:]):
                rail(side(a,s,z1),side(b,s,z1))
        rail(side(ts[0],-1,z1),side(ts[0],1,z1),1)
        rail(side(ts[-1],1,z1),side(ts[-1],-1,z1))


def cabo(f, *points, r=.035, mat='Jarcia'):
    """A rope between points."""
    for a,b in zip(points,points[1:]):
        f.tube(a,b,r,mat,n=3)


def vela_redonda(f, x, z0, z1, w0, w1, belly, brace, tones, cruz=None, r=.17, yard=1.1):
    """A square sail on a braced yard, sewn from upright cloths. The wind fills it towards the bow. cruz is the height of a red cross on it."""
    c, s = cos(brace), sin(brace)
    front = 1. if (c*f.x-s*f.d).dot(xyz(0.,-1.,0.)) > 0. else -1.                                 # which side the viewer sees
    def at(p, q, out=0.):
        """p runs from -1 to 1 along the yard, q from foot to head."""
        w = .5*(w0+(w1-w0)*q)
        full = belly*(1.-.62*p*p)*sin(pi*(.1+.8*(1.-q)**.8))+out
        lift = .5*belly*(1.-p*p)*(1.-q)**4
        return x+c*full+s*w*p,-s*full+c*w*p,z0+(z1-z0)*q+lift
    cols, rows = 8, 7
    for i in range(cols):
        for j in range(rows):
            f.face(virado(f,[at(2.*a/cols-1.,b/rows) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]),tones[(i*3+1)%len(tones)])
    f.line([at(-1.+k/4,0.) for k in range(9)],.05,'Cabo',n=3)
    for p in (-1.,1.):
        f.line([at(p,k/4) for k in range(5)],.045,'Cabo',n=3)
    e = .5*yard*w1
    f.tube((x-.42*c-s*e,.42*s-c*e,z1+.1),(x-.42*c,.42*s,z1+.12),.5*r,'Roble claro',r,n=6)
    f.tube((x-.42*c,.42*s,z1+.12),(x-.42*c+s*e,.42*s+c*e,z1+.1),r,'Roble claro',.5*r,n=6)
    if cruz:
        h, wide = .5*cruz/(z1-z0), .5*(w0+w1)*.5
        def mancha(points):
            f.face(virado(f,[at(u/wide,.5+v*h/(.5*cruz),front*.09) for u,v in points]),'Cruz')
        a, b = .5*cruz, .085*cruz                                                                # arms that widen towards their ends
        for turn in range(4):
            q = turn*pi/2.
            for lo,hi,p0,p1 in ((b*.9,.55*a,b,1.25*b),(.55*a,a,1.25*b,2.5*b)):
                mancha([(u*cos(q)-v*sin(q),u*sin(q)+v*cos(q)) for u,v in ((lo,-p0),(hi,-p1),(hi,p1),(lo,p0))])
        mancha([(-b,-b),(b,-b),(b,b),(-b,b)])
    return at


def vela_latina(f, x, y, foot, peak, clew, belly, tones, n=6, r=.12):
    """A lateen sail between the foot and the peak of its yard and the clew."""
    a, b, c = (np.array(p,float) for p in (foot,peak,clew))
    side = np.cross(b-a,c-a)
    side /= np.linalg.norm(side)
    def at(p, q):
        return tuple((a+(b-a)*p+(c-a-(b-a)*p)*q+side*belly*sin(pi*p)*sin(pi*min(1.,q*.9+.06))).tolist())
    for i in range(n):
        for j in range(4):
            quad = [at(i/n,j/4),at((i+1)/n,j/4),at((i+1)/n,(j+1)/4),at(i/n,(j+1)/4)]
            f.face(virado(f,quad if j < 3 else quad[:3]),tones[(3*i+1)%len(tones)])
    u = (b-a)/np.linalg.norm(b-a)
    f.tube(tuple((a-.5*u).tolist()),tuple(((a+b)*.5).tolist()),.6*r,'Roble claro',r,n=6)
    f.tube(tuple(((a+b)*.5).tolist()),tuple((b+.6*u).tolist()),r,'Roble claro',.5*r,n=6)


def gallardete(f, x, z, l, tones, bearing):
    """A long pennant that streams from a masthead."""
    p = lugar(f,x,0.,z)
    tricolour('Naves • gallardetes',*p,l*f.k,tones,radians(bearing))


def obenques(f, x, z, foot, width, count, spread):
    """Shrouds on both sides of a mast, with ratlines."""
    for s in (-1,1):
        feet = [(x-spread*(i+.3),s*width,foot) for i in range(count)]
        for p in feet:
            cabo(f,p,(x-.05,s*.12,z),r=.032)
            f.lump(p[0],p[1],p[2]+.25,.09,.06,.16,'Roble oscuro',n=5,bands=2)
        for k in range(1,8):
            t = k/9.
            a, b = (tuple(q[j]+((x-.05,s*.12,z)[j]-q[j])*t for j in range(3)) for q in (feet[0],feet[-1]))
            cabo(f,a,b,r=.02)


def guirnalda(f, *points):
    """Small lamps along the stays, lit after dark."""
    for a,b in zip(points,points[1:]):
        n = max(2,round(hypot(b[0]-a[0],b[2]-a[2])/1.5))
        for i in range(n):
            t = (i+.5)/n
            f.lump(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t-.16,.11,.11,.13,'Farol',n=5,bands=3)


def ancla(f, x, z, reach):
    """The cable of an anchor that runs from the bow into the water."""
    cabo(f,(x,.25,z),(x+.55*reach,.3,.42*z),(x+reach,.35,-.3),r=.055,mat='Cabo')


def nao(f, rng):
    """The Santa María: a broad dark carrack with high castles, three masts and a red cross on her great sail."""
    b = Casco(f,23.6,7.9,2.7,2.3,2.3,.1,.62,18,.7)
    b.casco(((.06,'Obra viva'),(.34,'Brea'),(.62,'Roble oscuro'),(1.,'Roble')))
    for s in (-1,1):
        for v in (.4,.64,.86):                                                                   # wales and upright skids
            b.traca(0.,.985,v,v+.055,'Brea',.1,s,18)
        for i in range(10):
            t = .3+.05*i
            b.traca(t,t+.011,.3,.98,'Roble oscuro',.17,s,1)
    rail = lambda t: b.borda(t)-.05
    b.castillo(.0,.36,rail,5.7,'Roble',.02,7)
    b.castillo(.0,.165,5.75,7.7,'Roble claro',-.1,4)
    b.castillo(.79,1.045,rail,6.5,'Roble',.05,5)
    f.box(-.5*23.6+8.9,0.,4.2,.12,3.,2.,'Sombra')
    for s in (-1,1):                                                                             # ports in the sterncastle, a stripe of colour below its rail
        for t in (.06,.14,.22,.3):
            b.traca(t,t+.026,1.12,1.32,'Sombra',.09,s,1)
        b.traca(.0,.355,1.02,1.055,'Ocre',.07,s,8)
    for i in range(5):                                                                           # gallery windows of the stern
        f.box(-11.82,-2.+i,4.6,.1,.55,.7,'Cristal 4')
    m1, m2, m3 = -.9, 8.4, -9.2
    f.tube((m1,0.,1.),(m1,0.,18.2),.44,'Roble claro',.3,n=9)
    f.tube((m1,0.,18.),(m1,0.,25.2),.2,'Roble claro',.1,n=7)
    f.tube((m2,0.,5.),(m2-.1,0.,16.4),.3,'Roble claro',.15,n=8)
    f.tube((m3,0.,6.5),(m3-.2,0.,15.6),.26,'Roble claro',.13,n=8)
    f.tube((9.4,0.,6.1),(19.4,0.,10.6),.27,'Roble claro',.12,n=7)
    torno(f,((17.1,.55),(17.6,1.05),(18.7,1.3),(18.72,1.08),(17.8,.9)),'Roble',10,m1,0.,False)
    lona = ('Lona 0','Lona 2','Lona 1','Lona 0','Lona 3')
    vela_redonda(f,m1+.5,5.9,15.9,12.6,14.8,2.,.72,lona,6.6)
    vela_redonda(f,m1+.3,19.3,22.8,8.6,5.6,.8,.72,lona,r=.11)
    vela_redonda(f,m2+.4,8.,14.,8.2,7.6,1.3,.72,lona,3.4,.13)
    vela_latina(f,m3,0.,(m3+4.4,-1.5,7.6),(m3-4.6,1.,18.2),(m3-6.2,1.2,8.2),.7,lona)
    obenques(f,m1,17.,3.1,3.8,5,.85)
    obenques(f,m2,13.6,5.6,2.6,3,.7)
    obenques(f,m3,13.,5.7,2.6,3,.7)
    cabo(f,(m1,0.,17.4),(m2,0.,15.6),(18.8,0.,10.4))
    cabo(f,(m1,0.,17.),(m2-.6,0.,6.6))
    guirnalda(f,(m3-3.,0.,9.),(m1,0.,17.4),(m2,0.,15.6),(18.8,0.,10.4))
    luz(f,'Naves • luz',(1.6,-7.,3.6),90.,.4,'ffcf94',(m1+.8,0.,11.),evening=.0)
    luz(f,'Naves • luz',(-7.2,-1.2,9.4),26.,.3,'ffb86a')
    luz(f,'Naves • luz',(4.,.4,4.4),30.,.3,'ffb86a')
    cabo(f,(m3,0.,14.6),(m1,0.,13.4))
    torno(f,((8.6,.05),(8.75,.3),(9.35,.36),(9.6,.05)),'Farol',7,-11.9,0.)                        # the stern lantern
    f.tube((-11.7,0.,7.6),(-11.9,0.,8.65),.06,'Hierro',n=4)
    ancla(f,11.3,3.6,7.)
    f.box(.2,1.2,2.55,4.6,1.7,.9,'Roble claro')                                                 # the ship's boat on the waist, casks and people
    for x,y in ((3.6,-1.6),(4.4,-1.9),(4.1,1.9),(5.2,1.4)):
        f.tube((x,y,2.),(x,y,3.05),.4,'Roble claro',n=8)
    for x,y,z in ((-10.6,-1.2,7.75),(-8.8,1.3,7.75),(-6.2,-2.4,5.75),(-4.6,-1.9,5.75),(-4.1,1.,5.75),(10.,-1.2,6.55),(11.2,.7,6.55),(1.8,-2.9,2.1),(5.6,-2.4,2.2)):
        persona(f.child(x,y,z,rng.uniform(-60.,60.)),rng,1.75)
    gallardete(f,m1,25.1,4.2,('c9302a','f4c64a'),18.)
    gallardete(f,m2-.1,16.3,2.8,('f6f0e2','2f8a55','f6f0e2'),20.)
    gallardete(f,m3-.2,15.6,2.4,('f4c64a','cf2f28'),20.)


def carabela(f, rng, stripe, tones, l=19.5):
    """One of the caravels: lower and slimmer than the carrack, with a quarterdeck and three masts."""
    b = Casco(f,l,6.1,2.,2.,1.7,.12,.6,16,.6)
    b.casco(((.07,'Obra viva'),(.4,'Brea'),(.7,'Roble'),(.8,stripe),(1.,'Roble claro')))
    for s in (-1,1):
        for v in (.44,.66):
            b.traca(0.,.985,v,v+.05,'Brea',.08,s,16)
    rail = lambda t: b.borda(t)-.05
    b.castillo(.0,.32,rail,4.7,'Roble',.02,5)
    b.castillo(.86,1.02,rail,4.4,'Roble',.02,3)
    m1, m2, m3 = -.6, 6.6, -7.6
    f.tube((m1,0.,1.),(m1,0.,18.6),.34,'Roble claro',.13,n=8)
    f.tube((m2,0.,3.2),(m2,0.,13.2),.24,'Roble claro',.1,n=7)
    f.tube((m3,0.,4.6),(m3-.15,0.,12.4),.2,'Roble claro',.09,n=7)
    f.tube((8.,0.,4.4),(14.8,0.,7.2),.2,'Roble claro',.08,n=6)
    vela_redonda(f,m1+.4,4.6,14.6,10.6,12.2,1.7,.72,tones,5.6,.14)
    vela_redonda(f,m2+.3,5.6,11.4,6.8,6.4,1.1,.72,tones,2.8,.11)
    vela_latina(f,m3,0.,(m3+3.6,-1.2,5.6),(m3-3.4,.8,14.2),(m3-4.8,1.,6.),.5,tones,5,.1)
    obenques(f,m1,14.8,2.6,2.9,4,.75)
    obenques(f,m2,11.2,3.4,2.1,3,.55)
    cabo(f,(m1,0.,16.4),(m2,0.,12.4),(14.3,0.,7.))
    cabo(f,(m3,0.,11.6),(m1,0.,11.))
    guirnalda(f,(m3-2.,0.,7.),(m1,0.,16.4),(m2,0.,12.4),(14.3,0.,7.))
    luz(f,'Naves • luz',(1.2,-6.,2.8),62.,.4,'ffcf94',(m1+.6,0.,9.4),evening=.0)
    luz(f,'Naves • luz',(2.6,.2,3.6),26.,.3,'ffb86a')
    ancla(f,.485*l,2.6,6.)
    for x,y,z in ((-8.6,-1.,4.75),(-6.,1.3,4.75),(-4.4,-1.6,4.75),(2.6,-2.1,1.5),(4.4,1.6,1.6)):
        persona(f.child(x,y,z,rng.uniform(-60.,60.)),rng,1.75)
    gallardete(f,m1,18.5,3.2,('cf2f28','f4c64a'),20.)
    gallardete(f,m2,13.1,2.2,('f6f0e2','2f8a55','f6f0e2'),20.)


def pesquero(f, paint, stripe, rng, l=8.6, crew=1, cabin=True, defensa=True):
    """A small fishing boat: open aft, a wheelhouse forward, a mast with its lights, boxes and nets."""
    b = Casco(f,l,.35*l,.085*l,.03*l,.12*l,.1,.72,11,.05*l)
    b.casco(((.14,'Obra viva'),(.22,'Blanco'),(.76,paint),(.86,stripe),(1.,'Blanco')),'Madera',dentro_='Azul claro')
    z = b.mid-b.fondo
    if cabin:
        x, w, h = .13*l, .24*l, 1.75
        f.box(x,0.,z+.5*h,w,.2*l,h,'Blanco')
        for s in (-1,1):
            for k in (-1,1):
                f.box(x+k*.25*w,s*.1005*l,z+.72*h,.36*w,.02,.32*h,'Cristal 1')
        f.box(x+.501*w,0.,z+.72*h,.02,.15*l,.34*h,'Cristal 0')
        f.box(x-.501*w,.03*l,z+.45*h,.02,.07*l,.78*h,stripe)
        f.box(x-.01*l,0.,z+h+.05,1.24*w,.25*l,.1,stripe)
        f.tube((x-.2*w,0.,z+h),(x-.2*w,0.,z+h+.24*l),.045,'Blanco',.025,n=5)
        f.box(x-.2*w,0.,z+h+.15*l,.08,.7,.06,'Blanco')
        f.lump(x-.2*w,0.,z+h+.25*l,.09,.09,.1,'Luz blanca',n=6,bands=3)
        cabo(f,(x-.2*w,0.,z+h+.22*l),(.46*l,0.,b.borda(.97)),r=.018)
        cabo(f,(x-.2*w,0.,z+h+.22*l),(-.47*l,0.,b.borda(.02)),r=.018)
    for x,y,mat in ((-.2*l,-.07*l,'Azul claro'),(-.2*l,.07*l,'Blanco'),(-.3*l,.0,'Naranja'),(-.13*l,.09*l,'Azul claro')):
        f.box(x,y,z+.2,.62,.42,.34,mat)
    f.lump(-.38*l,.03*l,z+.2,.55,.6,.34,rng.choice(('Verde','Turquesa','Naranja')),rng,n=7,bands=3)
    for i in range(4):
        f.lump(-.4*l+.22*i,-.1*l,z+.42,.13,.13,.13,'Naranja' if i%2 else 'Amarillo',n=6,bands=3)
    if defensa:
        for t in (.3,.5,.7):
            for s in (-1,1):
                p = b.piel(t,.62,s,.1)
                f.lump(*p,.12,.12,.24,'Azul marino' if s < 0 else 'Blanco',n=6,bands=3)
    for i in range(crew):
        persona(f.child((-.08-.16*i)*l,(-1)**i*.05*l,z,rng.uniform(-50.,50.)),rng,1.75,gorro='Azul marino' if i else 'Paja')
    return b


def bote(f, l, paint, stripe, rng, remos=False, crew=0):
    """An open boat with its thwarts."""
    b = Casco(f,l,.37*l,.5,.1,.32,.08,.7,9,.3)
    b.casco(((.16,'Obra viva'),(.7,paint),(.84,'Blanco'),(1.,stripe)),'Madera')
    for u in (-.26,.02,.27):
        f.box(u*l,0.,.38,.26,1.75*b.manga(.5+u),.05,'Madera')
    if remos:
        for s in (-1,1):
            f.tube((-.05*l,s*.1,.72),(-.02*l,s*(b.manga(.5)+1.5),.02),.035,'Madera',n=4)
    for i in range(crew):
        persona(f.child((.02,-.26,.27)[i]*l,0.,.4,90.),rng,sentada=True)
    return b


def mariscadora(f, rng, l=8.8):
    """A flat boat for clams on the edge of a sandbank, with crates, sieves and rakes."""
    outline = lambda k,z: [(x*l,y*k,z) for x,y in ((-.5,-1.15),(.3,-1.2),(.47,-.7),(.5,.0),(.47,.7),(.3,1.2),(-.5,1.15))]
    loft(f,[outline(.86,-.2),outline(.94,.12)],'Obra viva',False)
    loft(f,[outline(.94,.12),outline(1.,.46)],'Verde',False)
    loft(f,[outline(1.,.46),outline(1.03,.62)],'Blanco',False)
    f.face([(x,y,.36) for x,y,_ in outline(1.,0.)],'Cubierta')
    loft(f,[outline(1.03,.62),outline(.94,.62),outline(.94,.36)],'Madera',False)
    for i in range(7):
        x, y = -.32*l+.75*(i%4), -.5+.95*(i//4)
        f.box(x,y,.56,.64,.44,.38,('Azul claro','Naranja','Azul claro','Verde claro')[i%4])
        f.lump(x,y,.76,.26,.18,.08,('Gris','Sombra')[i%2],rng,n=6,bands=2)
    f.box(-.5*l-.14,0.,.5,.34,.3,.78,'Gris oscuro')
    f.box(-.5*l-.14,0.,.96,.44,.34,.26,'Azul marino')
    for y in (-.4,.1,.5):
        f.tube((.12*l,y,.42),(.44*l,y-.1,1.5),.03,'Madera',n=4)
        f.box(.44*l,y-.1,1.5,.06,.5,.22,'Hierro viejo')
    persona(f.child(.02*l,-.5,.36,20.),rng,1.7,gorro='Paja')


def marisquero(f, rng, camisa):
    """A clam digger who bends over a rake at the edge of the water."""
    for s in (-1,1):
        f.tube((s*.11,.02,-.1),(s*.1,.08,.8),.09,'Verde oscuro',.1,n=5)
    f.tube((0.,.08,.76),(0.,-.42,1.2),.17,camisa,.2,n=6)
    f.lump(0.,-.58,1.28,.11,.12,.14,'Piel morena',n=6,bands=3)
    f.tube((0.,-.6,1.33),(0.,-.63,1.37),.24,'Paja',n=8)
    for s in (-1,1):
        f.tube((s*.2,-.36,1.14),(s*.05,-.7,.72),.055,camisa,n=4)
    f.tube((0.,-.45,1.02),(.05,-1.5,-.04),.028,'Madera',n=4)
    f.box(.05,-1.5,.02,.44,.05,.12,'Hierro viejo')


def piragua(f, l, paint, rng, crew=1, camisas=('Naranja','Amarillo')):
    """A kayak with people who paddle."""
    rings = []
    for t in (0.,.08,.25,.5,.75,.92,1.):
        w = .33*sin(pi*(.04+.92*t))**.75
        rings.append([(l*(t-.5),w*cos(a),.12+(.17 if a < pi else .13)*sin(a)*(.35+.65*sin(pi*(.06+.88*t)))+.16*abs(2.*t-1.)**3) for a in (0.,.8,1.57,2.34,pi,4.1,5.3)])
    f.shape([p for r in rings for p in r],[(7*j+i,7*j+(i+1)%7,7*j+7+(i+1)%7,7*j+7+i) for j in range(6) for i in range(7)],paint)
    for i in range(crew):
        x = (.0 if crew == 1 else .17-.36*i)*l
        q = f.child(x,0.,-.02,90.)
        persona(q,rng,sentada=True,camisa=camisas[i%2],brazo=(0.,-.34,1.08))
        s = 1. if i%2 else -1.
        f.tube((x+.34,-1.15*s,.12),(x+.3,1.15*s,1.12),.03,'Gris oscuro',n=4)
        for k,z in ((-1.,.12),(1.,1.12)):
            f.lump(x+.32,1.18*s*k,z,.05,.24,.1,'Blanco',n=5,bands=2)


def velero(f, l, paint, tones, rng):
    """A sailing dinghy under way: mainsail and jib, with its crew on the high side."""
    b = Casco(f,l,.36*l,.48,.06,.26,.06,.8,9,.22)
    b.casco(((.12,'Obra viva'),(.6,'Blanco'),(.8,paint),(1.,'Blanco')),'Madera')
    s = 1. if f.d.dot(xyz(0.,1.,0.)) > 0. else -1.
    lean = -.1*s
    top = (.02*l,lean*1.35*l,1.42*l)
    f.tube((.12*l,0.,.2),top,.05,'Acero',.03,n=6)
    along = lambda t: tuple((.12*l,0.,.2)[k]*(1.-t)+top[k]*t for k in range(3))
    tack, clew = along(.14), (-.44*l,-s*.12*l,.23*l)
    cloth = lambda p,q,a,b_,c,belly: tuple(a[k]*(1.-p)*(1.-q)+b_[k]*p*(1.-q)+c[k]*q+(0.,-s*belly*sin(pi*(.1+.8*p))*(1.-q)**.7*(.4+.6*sin(pi*(q+.15))),0.)[k] for k in range(3))
    for (a,b_,c),belly,m in (((tack,clew,along(.985)),.07*l,7),(((.5*l,0.,.4),(.1*l,-s*.13*l,.22*l),along(.8)),.05*l,5)):
        for i in range(5):
            for j in range(m):
                quad = [cloth(p,q,a,b_,c,belly) for p,q in ((i/5,j/m),((i+1)/5,j/m),((i+1)/5,(j+1)/m),(i/5,(j+1)/m))]
                f.face(virado(f,quad if j < m-1 else quad[:3]),tones[(j if m == 7 else j+1)%len(tones)])
    f.tube(tack,clew,.035,'Acero',n=5)
    cabo(f,(.5*l,0.,.42),top,r=.014)
    for x in (-.2,-.34):
        persona(f.child(x*l,s*.12*l,.34,90.+90.*s-90.),rng,sentada=True,camisa=rng.choice(('Naranja','Rojo','Azul')))


def yate(f, l, stripe, rng, funda='Azul marino'):
    """A yacht at her mooring, her sails stowed."""
    b = Casco(f,l,.3*l,.095*l,.02*l,.045*l,.1,.66,12,.02*l)
    b.casco(((.12,'Azul marino'),(.7,'Blanco'),(.8,stripe),(1.,'Blanco')),'Blanco','Crema')
    z = b.mid-b.fondo
    f.box(-.27*l,0.,z+.012*l,.26*l,.15*l,.02*l,'Madera')
    f.box(-.27*l,0.,z+.024*l,.2*l,.07*l,.012*l,'Sombra')
    loft(f,[[(x*l,y*l,h) for x,y in ((-.12,-.085),(.18,-.07),(.28,-.02),(.28,.02),(.18,.07),(-.12,.085))] for h in (z,z+.035*l)]+[[(x*l,y*l,z+.055*l) for x,y in ((-.1,-.06),(.13,-.05),(.2,-.01),(.2,.01),(.13,.05),(-.1,.06))]],'Blanco')
    for s in (-1,1):
        f.box(.03*l,s*.081*l,z+.022*l,.2*l,.01*l,.014*l,'Cristal 1')
    f.tube((.08*l,0.,z),(.07*l,0.,1.28*l),.009*l,'Acero',.006*l,n=6)
    for h,w in ((.62,.1),(.95,.07)):
        f.tube((.075*l,-w*l,h*l),(.075*l,w*l,h*l),.004*l,'Acero',n=4)
    f.tube((.06*l,0.,.19*l),(-.34*l,0.,.2*l),.008*l,'Acero',n=5)
    f.tube((.04*l,0.,.212*l),(-.33*l,0.,.216*l),.019*l,funda,.012*l,n=6)
    for p in ((.49*l,0.,b.borda(.98)),(-.48*l,0.,b.borda(.02)),(.05*l,-.13*l,b.mid),(.05*l,.13*l,b.mid)):
        f.tube(p,(.07*l,0.,1.27*l),.0022*l,'Acero',n=3)
    f.tube((.47*l,0.,b.borda(.96)+.02*l),(.1*l,0.,1.18*l),.009*l,'Lona 0',.004*l,n=5)
    return b


# --- The promenade ---------------------------------------------------------------------------

def aro(f, x, d, z, r, thick, mat, n=12, flat=False):
    """A ring that stands along x, or lies flat."""
    at = lambda a: (x+r*cos(a),d+r*sin(a),z) if flat else (x+r*cos(a),d,z+r*sin(a))
    for i in range(n):
        f.tube(at(2*pi*i/n),at(2*pi*(i+1)/n),thick,mat,n=4)


def farola(f, brazos=2, h=4.3, encendida=False, watts=40.):
    """A lamp post of the promenade with white globes."""
    f.tube((0.,0.,0.),(0.,0.,.5),.13,'Farola',.09,n=8)
    f.tube((0.,0.,.5),(0.,0.,h),.06,'Farola',.045,n=7)
    f.lump(0.,0.,h+.02,.09,.09,.12,'Farola',n=6,bands=3)
    for i in range(brazos):
        s = 1-2*i
        f.line([(0.,0.,h-.5),(s*.38,0.,h-.36),(s*.62,0.,h-.02)],.035,'Farola',n=5)
        f.lump(s*.62,0.,h+.18,.2,.2,.22,'Farol',n=8,bands=5)
        f.tube((s*.62,0.,h+.36),(s*.62,0.,h+.46),.12,'Farola',.02,n=7)
    if encendida:
        luz(f,'Paseo • farola',(0.,-.3,h-.35),watts,.18,'ffc684')


def banco(f):
    for z,y,t in ((.45,-.1,0.),(.45,.08,0.),(.45,.26,0.),(.66,.4,1.),(.84,.44,1.)):
        f.box(0.,y,z,1.8,.05 if t else .15,.13 if t else .05,'Madera')
    for x in (-.7,.7):
        f.box(x,.08,.21,.07,.46,.42,'Hierro')
        f.tube((x,.36,.4),(x,.46,.92),.03,'Hierro',n=4)


def bicicleta(f, mat):
    for x in (-.52,.52):
        aro(f,x,0.,.34,.33,.022,'Goma',12)
        for a in range(3):
            f.tube((x+.31*cos(a*pi/3.),0.,.34+.31*sin(a*pi/3.)),(x-.31*cos(a*pi/3.),0.,.34-.31*sin(a*pi/3.)),.007,'Acero',n=3)
    for a,b in (((-.52,.34),(-.08,.32)),((-.08,.32),(-.2,.8)),((-.52,.34),(-.2,.78)),((-.18,.72),(.34,.78)),((-.08,.32),(.35,.7)),((.52,.34),(.32,.92))):
        f.tube((a[0],0.,a[1]),(b[0],0.,b[1]),.024,mat,n=4)
    f.tube((.3,-.24,.96),(.3,.24,.96),.018,'Hierro',n=4)
    f.box(-.22,0.,.83,.24,.13,.05,'Sombra')


def ciclista(f, rng):
    """A cyclist who rides towards +x."""
    bicicleta(f,rng.choice(('Rojo','Azul','Verde','Turquesa','Amarillo','Blanco')))
    cloth, skin = rng.choice(('Rojo','Azul','Amarillo','Blanco','Turquesa','Naranja','Rosa')), rng.choice(('Piel','Piel clara','Piel morena'))
    f.tube((-.2,0.,.86),(.04,0.,1.38),.15,cloth,.18,n=6)
    f.lump(.12,0.,1.6,.11,.1,.14,skin,n=6,bands=3)
    f.lump(.1,0.,1.68,.15,.12,.09,rng.choice(('Rojo','Blanco','Azul','Negro')),n=6,bands=3)
    for s in (-1,1):
        f.line([(.04,s*.18,1.3),(.18,s*.23,1.08),(.32,s*.22,.98)],.045,cloth,n=4)
        f.line([(-.18,s*.09,.86),(.16,s*.12,.72+.06*s),(-.04+.12*s,s*.13,.32+.09*s)],.065,'Azul marino',n=4)


def sombrilla(f, x, d, mat, r=1.45, h=2.35):
    """A square parasol of eight cloths over a table with chairs."""
    f.tube((x,d,0.),(x,d,h+.3),.035,'Blanco',n=5)
    rim = [(x+r*cos(pi*i/4+pi/8),d+r*sin(pi*i/4+pi/8),h) for i in range(8)]
    for i in range(8):
        p, q = rim[i], rim[(i+1)%8]
        f.face([p,q,(x,d,h+.52)],mat if i%2 else 'Blanco')
        f.face([(x,d,h+.44),q,p],'Toldo crudo')
        f.face([(p[0],p[1],h-.16),(q[0],q[1],h-.16),q,p],mat if i%2 else 'Blanco')
    f.tube((x,d,.7),(x,d,.74),.42,'Blanco',n=10)


def silla(f, x, d, turn, mat):
    q = f.child(x,d,0.,turn)
    q.box(0.,0.,.44,.4,.4,.05,mat)
    q.box(0.,.2,.68,.4,.04,.34,mat)
    for u in (-.17,.17):
        for v in (-.17,.17):
            q.box(u,v,.21,.035,.035,.42,'Hierro')


def mesa(f, x, d, mat, rng, gente=2, toldo=True):
    if toldo:
        sombrilla(f,x,d,mat)
    else:
        f.tube((x,d,0.),(x,d,.7),.04,'Hierro',n=5)
        f.tube((x,d,.7),(x,d,.74),.42,'Blanco',n=10)
    seats = list(range(4))
    rng.shuffle(seats)
    for i in range(4):
        a = pi/4+i*pi/2
        u, v = x+.78*cos(a), d+.78*sin(a)
        silla(f,u,v,degrees(a)-90.,'Azul claro' if (i+int(3.*x))%2 else 'Blanco')
        if i in seats[:gente]:
            persona(f.child(u-.04*cos(a),v-.04*sin(a),.06,degrees(a)-90.),rng,sentada=True)
    for i in range(2):
        f.tube((x+.18*cos(2.6*i+x),d+.18*sin(2.6*i+x),.74),(x+.18*cos(2.6*i+x),d+.18*sin(2.6*i+x),.9),.035,('Amarillo','Naranja')[i],n=6)


def cafe(f, rng):
    """The glass café: a slab roof on slim columns with a garden on top. Its glass walls stand open towards the gardens."""
    w, l, h = 13., 6., 3.5
    f.box(0.,0.,.07,w+.4,l+.4,.14,'Piedra')
    f.box(-3.9,.9,.14+.5*h,3.2,2.7,h-.02,'Madera')                                               # kitchen core
    f.box(.5,1.5,.72,4.4,.7,1.16,'Turquesa')                                                    # the bar
    f.box(.5,1.5,1.33,4.6,.86,.07,'Blanco')
    for i in range(9):
        f.tube((-1.3+.46*i,1.5,1.36),(-1.3+.46*i,1.5,1.7),.06,('Verde','Amarillo','Rojo','Naranja')[i%4],.03,n=6)
    for i in range(4):
        f.tube((-1.2+1.2*i,.2,h-.72),(-1.2+1.2*i,.2,h+.12),.014,'Hierro',n=3)
        torno(f,((h-.98,.24),(h-.7,.05)),'Farol',7,-1.2+1.2*i,.2)
    persona(f.child(.9,2.25,.14),rng,1.75,camisa='Blanco')
    for x,y in ((4.9,-.4),(5.2,1.7),(-1.2,-1.2),(1.7,-1.1)):
        mesa(f.child(0.,0.,.14),x,y,'Blanco',rng,2,False)
    z = .14+h
    for i in range(10):                                                                          # mullions. The bays in the middle are folded open
        x = -.5*w+w*i/9.
        for y in (-.5*l,.5*l):
            f.box(x,y,.14+.5*h,.1,.13,h,'Acero')
        if i in (0,1,7,8):
            f.box(x+w/18.,-.5*l+.02,.14+.5*h,w/9.-.1,.03,h-.04,'Cristal 2' if i%3 else 'Cristal 5')
            f.box(x+w/18.,-.5*l,1.12,w/9.-.1,.06,.06,'Acero')
        if i in (2,3,6):                                                                          # leaves of glass that stand at an angle
            f.beam((x+.06,-.5*l-.02,.62),(x+.42,-.5*l-.86,.62),.02,.03,'Acero')
    for y in (-.5*l,.5*l):
        f.box(0.,y,z-.42,w-.1,.09,.08,'Acero')
    for i in range(1,5):
        for x in (-.5*w,.5*w):
            f.box(x,-.5*l+l*i/5.,.14+.5*h,.13,.1,h,'Acero')
    for i in range(5):
        for x in (-.5*w+.02,.5*w-.02):
            f.box(x,-.5*l+l*(i+.5)/5.,.14+.5*h,.03,l/5.-.1,h-.04,'Cristal %d'%(0,1,2,5,1)[i])
    f.box(0.,-.35,z+.03,w+1.9,l+2.3,.06,'Madera')                                                # soffit and roof
    f.box(0.,-.35,z+.21,w+2.1,l+2.5,.3,'Blanco')
    f.box(0.,-.35,z+.385,w+1.7,l+2.1,.05,'Paja')
    for x in (-.5*w-.75,.5*w+.75):
        for y in (-.5*l-1.2,.5*l+.45):
            f.tube((x,y,0.),(x,y,z),.06,'Blanco',n=6)
    f.box(3.6,.9,z+.65,2.4,1.5,.5,'Gris')
    f.box(3.6,.13,z+.65,2.1,.03,.34,'Gris oscuro')
    for i in range(30):                                                                          # rosemary and lavender on the roof
        x, y = rng.uniform(-.5*w-.4,1.8), rng.uniform(-.5*l-1.,.5*l+.2)
        mata('Terrace flowers • azotea',*lugar(f,x,y,z+.42),rng.uniform(.15,.25),rng.choice(('Olivo','Jacaranda','Árbol','Jacaranda')),rng)
    for x in (-5.6,-3.6,5.2):                                                                    # planters along the front
        f.box(x,-.5*l-.6,.3,1.5,.45,.45,'Crema')
        for i in range(4):
            mata('Terrace flowers • café',*lugar(f,x-.5+.33*i,-.5*l-.6,.52),.11,rng.choice(('Buganvilla','Árbol','Clavel')),rng)
    luz(f,'Café • luz',(.6,-.9,2.8),60.,.7,'ffbf7a')
    luz(f,'Café • luz',(4.7,.6,2.8),36.,.5,'ffc88c')


def heladeria(f, rng):
    """An ice-cream stand below a striped awning, with a cone on its roof that can be seen from afar."""
    n = 8
    torno(f,((0.,1.42),(.12,1.42)),'Piedra',n)
    torno(f,((.12,1.2),(1.08,1.2)),'Rosa',n)
    torno(f,((1.08,1.34),(1.18,1.34)),'Blanco',n)
    for i in range(n):
        a = pi/n+2*pi*i/n
        f.tube((1.16*cos(a),1.16*sin(a),1.18),(1.16*cos(a),1.16*sin(a),2.35),.05,'Blanco',n=5)
        b = a+pi/n
        c = 1.12*cos(pi/n)
        q = f.child(1.21*cos(pi/n)*cos(b),1.21*cos(pi/n)*sin(b),0.,degrees(b)+90.)
        for k in range(4):                                                                       # upright stripes below the counter
            q.box(-.36+.24*k,-.012,.6,.11,.02,.86,'Blanco')
    torno(f,((1.18,.5),(1.9,.5)),'Turquesa',n)
    for i in range(7):
        f.lump(.72*cos(.9*i),.72*sin(.9*i),1.26,.15,.15,.12,('Rosa','Amarillo','Verde claro','Blanco','Naranja')[i%5],n=6,bands=3)
    persona(f.child(.12,-.55,.14),rng,1.7,camisa='Blanco',gorro='Blanco')
    for i in range(16):                                                                          # awning
        a, b = 2*pi*i/16+pi/8, 2*pi*(i+1)/16+pi/8
        r = lambda t,q: (q*cos(t),q*sin(t))
        mat = 'Blanco' if i%2 else 'Rosa'
        f.face([(*r(a,2.05),2.16),(*r(b,2.05),2.16),(*r(b,.9),2.72),(*r(a,.9),2.72)],mat)
        f.face([(*r(a,2.05),1.94),(*r(b,2.05),1.94),(*r(b,2.05),2.16),(*r(a,2.05),2.16)],mat)
        f.face([(*r(b,2.03),2.13),(*r(a,2.03),2.13),(*r(a,.9),2.66),(*r(b,.9),2.66)],'Toldo crudo')
    torno(f,((2.7,.94),(2.86,.94)),'Blanco',12)
    torno(f,((2.84,.12),(3.75,.44)),'Mimbre',10)                                                  # the cone
    for k in range(5):
        a = 2*pi*k/5.
        f.tube((.13*cos(a),.13*sin(a),2.86),(.45*cos(a+1.2),.45*sin(a+1.2),3.74),.018,'Madera',n=3)
        f.tube((.13*cos(a),.13*sin(a),2.86),(.45*cos(a-1.2),.45*sin(a-1.2),3.74),.018,'Madera',n=3)
    f.lump(-.17,-.04,3.98,.36,.36,.34,'Rosa',n=10,bands=6)
    f.lump(.2,.03,3.98,.35,.35,.34,'Toldo crudo',n=10,bands=6)
    f.lump(.02,0.,4.36,.35,.35,.34,'Verde claro',n=10,bands=6)
    f.lump(.03,0.,4.72,.09,.09,.09,'Rojo',n=7,bands=4)
    luz(f,'Heladería • luz',(0.,-1.5,2.),20.,.3,'ffd6a0')


def locomotora(f, rng):
    """A small tank engine of the ore line with one wagon, on a length of old track over a plinth."""
    f.box(-1.4,0.,.22,13.6,3.5,.44,'Mampuesto')
    f.box(-1.4,0.,.49,13.9,3.8,.12,'Sillar')
    f.box(-1.4,0.,.57,13.1,2.9,.05,'Gris')
    for i in range(19):
        f.box(-7.5+.68*i,0.,.62,.26,2.3,.12,'Travesaño')
    for y in (-.6,.6):
        f.box(-1.4,y,.73,12.9,.08,.12,'Raíl')
    z = .79
    def rueda(x, y, r, mat='Rojo', n=14):
        s = -1 if y < 0 else 1
        f.tube((x,y-.05,z+r),(x,y+.05,z+r),r,'Hierro',n=n)
        f.tube((x,y+s*.052,z+r),(x,y+s*.075,z+r),.8*r,mat,n=n)
        f.tube((x,y+s*.07,z+r),(x,y+s*.13,z+r),.22*r,'Hierro',n=8)
        for a in range(5):
            b = 2*pi*a/5.+x
            f.tube((x+.2*r*cos(b),y+s*.084,z+r+.2*r*sin(b)),(x+.78*r*cos(b),y+s*.084,z+r+.78*r*sin(b)),.035,'Hierro',n=3)
    for y in (-.66,.66):
        s = -1 if y < 0 else 1
        for x in (.1,1.55,3.):
            rueda(x,y,.52)
        f.box(1.55,y+s*.17,z+.34,3.1,.05,.12,'Acero')                                            # coupling rod and cylinder
        f.box(1.6,s*.88,z+1.02,6.6,.42,.07,'Caldera')
        f.box(1.6,s*1.095,z+1.02,6.6,.02,.1,'Rojo')
        f.tube((3.55,y+s*.22,z+.62),(4.45,y+s*.22,z+.62),.25,'Caldera',n=9)
        f.tube((2.95,y+s*.23,z+.52),(3.6,y+s*.23,z+.62),.035,'Acero',n=5)
        f.box(1.35,s*.72,z+1.55,3.,.46,.98,'Verde')                                               # side tanks with a pale line
        for u,v,p,q in ((1.35,2.,2.8,.04),(1.35,1.13,2.8,.04),(-.02,1.565,.04,.83),(2.72,1.565,.04,.83)):
            f.box(u,s*.957,z+v,p,.02,q,'Ocre')
    f.box(1.6,0.,z+.72,6.6,1.1,.3,'Caldera')
    f.tube((-.4,0.,z+1.78),(3.6,0.,z+1.78),.62,'Verde',n=14)
    for x in (.9,2.3,3.55):
        f.tube((x-.04,0.,z+1.78),(x+.04,0.,z+1.78),.64,'Latón',n=14)
    f.tube((3.58,0.,z+1.78),(4.5,0.,z+1.78),.66,'Caldera',n=14)
    f.tube((4.5,0.,z+1.78),(4.6,0.,z+1.78),.58,'Caldera',.5,n=12)
    f.lump(4.62,0.,z+1.78,.07,.1,.1,'Latón',n=7,bands=3)
    torno(f,((z+2.36,.3),(z+2.5,.2),(z+3.2,.23),(z+3.24,.31),(z+3.4,.31)),'Caldera',10,4.05)
    torno(f,((z+2.36,.36),(z+2.62,.34),(z+2.86,.24),(z+2.95,.06)),'Latón',10,2.3)
    torno(f,((z+2.36,.28),(z+2.6,.26),(z+2.72,.1)),'Verde',9,1.1)
    f.box(-1.05,0.,z+1.6,1.5,2.04,1.12,'Verde')                                                  # cab
    for x in (-1.75,-.35):
        for y in (-.98,.98):
            f.box(x,y,z+2.56,.09,.09,.82,'Verde')
    f.box(-.32,0.,z+2.56,.05,.5,.8,'Verde')
    for y in (-.66,.66):
        f.tube((-.3,y,z+2.6),(-.26,y,z+2.6),.2,'Cristal 1',n=10)
    f.box(-1.05,0.,z+3.,1.9,2.3,.09,'Caldera')
    f.box(-1.05,0.,z+3.08,1.6,1.7,.08,'Caldera')
    f.box(-2.05,0.,z+1.5,.5,1.9,.9,'Verde')
    f.lump(-2.05,0.,z+1.97,.24,.85,.2,'Negro',rng,n=8,bands=3)
    f.box(4.95,0.,z+.72,.14,2.1,.42,'Rojo')                                                      # buffer beam with its lamps
    for y in (-.7,.7):
        f.tube((4.95,y,z+.76),(5.3,y,z+.76),.08,'Hierro',n=7)
        f.tube((5.3,y,z+.76),(5.35,y,z+.76),.2,'Hierro',n=9)
        torno(f,((z+1.08,.13),(z+1.34,.13),(z+1.42,.05)),'Latón',7,4.83,y)
        f.tube((4.95,y,z+1.22),(4.99,y,z+1.22),.09,'Luz blanca',n=8)
    for y in (-.62,.62):                                                                           # an ore wagon
        for x in (-6.4,-4.4):
            rueda(x,y,.36,'Hierro viejo',11)
    f.box(-5.4,0.,z+.68,3.7,1.3,.2,'Caldera')
    loft(f,[[(-5.4+a*.5*w,b*.5*l,h) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,w,l in ((z+.8,2.9,1.2),(z+1.75,3.9,2.1))],'Hierro viejo',False)
    f.box(-5.4,-1.06,z+1.76,3.98,.07,.1,'Hierro')
    f.box(-5.4,1.06,z+1.76,3.98,.07,.1,'Hierro')
    for x in (-7.36,-3.44):
        f.box(x,0.,z+1.76,.07,2.05,.1,'Hierro')
    f.lump(-5.4,0.,z+1.62,1.86,.98,.5,'Mineral',rng,n=10,bands=4)
    for i in range(12):                                                                            # posts with a chain around the plinth
        for y in (-2.3,2.3):
            f.tube((-8.5+1.27*i,y,0.),(-8.5+1.27*i,y,.8),.05,'Farola',n=5)
            if i < 11:
                f.line([(-8.5+1.27*i,y,.76),(-8.5+1.27*(i+.5),y,.56),(-8.5+1.27*(i+1),y,.76)],.02,'Farola',n=3)


def parque(f, rng):
    """The playground: a climbing tower built like a little caravel, with a slide, swings and a net."""
    q = f.child(-.8,.3,0.,8.)
    b = Casco(q,5.6,2.3,1.,.5,.65,.05,.75,9,.12)
    b.casco(((.3,'Turquesa'),(.45,'Blanco'),(1.,'Naranja')),'Madera','Cubierta')
    for x,y in ((-2.2,-.7),(-2.2,.7),(-.9,-.8),(-.9,.8)):
        q.tube((x,y,.9),(x,y,2.9),.06,'Amarillo',n=6)
    q.box(-1.55,0.,1.72,1.4,1.7,.09,'Madera')
    for s in (-1,1):
        q.box(-1.55,s*.82,2.02,1.3,.05,.46,'Turquesa')
    prisma(q,[(-2.45,-1.05),(-.65,-1.05),(-.65,1.05),(-2.45,1.05)],2.88,2.95,'Rojo')
    q.shape([(-2.45,-1.05,2.95),(-.65,-1.05,2.95),(-.65,1.05,2.95),(-2.45,1.05,2.95),(-2.2,0.,3.6),(-.9,0.,3.6)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],'Rojo')
    q.tube((.75,0.,.8),(.75,0.,3.7),.07,'Madera',.045,n=7)
    vela_redonda(q,.8,1.75,3.2,1.7,1.5,.3,.75,('Blanco','Toldo crudo'),None,.05)
    p = [(-3.,0.,1.78),(-3.7,0.,1.3),(-4.6,0.,.55),(-5.3,0.,.24)]                                 # slide
    for a,c in zip(p,p[1:]):
        for s in (-1,1):
            q.beam((a[0],s*.3,a[2]+.1),(c[0],s*.3,c[2]+.1),.24,.06,'Amarillo')
        q.face([(a[0],.28,a[2]),(c[0],.28,c[2]),(c[0],-.28,c[2]),(a[0],-.28,a[2])],'Amarillo')
    q.beam((-2.3,0.,1.76),(-3.,0.,1.78),.5,.06,'Amarillo')
    persona(q.child(-3.5,0.,1.24,-90.),rng,1.15,sentada=True,camisa='Rojo')
    persona(q.child(-1.6,-.2,1.78,-20.),rng,1.15,camisa='Amarillo')
    persona(q.child(1.7,.1,1.1,40.),rng,1.2,camisa='Azul')
    g = f.child(5.4,-.6,0.,-24.)                                                                   # swings
    for x in (-1.9,1.9):
        for s in (-1,1):
            g.tube((x,s*.85,0.),(x*.97,0.,2.3),.055,'Azul',n=6)
    g.tube((-1.95,0.,2.3),(1.95,0.,2.3),.06,'Amarillo',n=6)
    for x,a in ((-.95,.05),(.0,-.03),(.95,.02)):
        for s in (-.2,.2):
            g.tube((x+s,0.,2.28),(x+s,1.75*sin(a),2.28-1.75*cos(a)),.013,'Acero',n=3)
        g.box(x,1.75*sin(a),2.27-1.75*cos(a),.48,.2,.05,'Rojo')
        if x < .5:
            persona(g.child(x,1.75*sin(a),1.88-1.75*cos(a),0. if a > 0 else 180.),rng,1.15,sentada=True)
    n = f.child(2.7,2.7,0.)                                                                        # a pyramid of ropes
    n.tube((0.,0.,0.),(0.,0.,2.9),.06,'Azul',n=6)
    base = [(1.7*cos(2*pi*i/6),1.7*sin(2*pi*i/6)) for i in range(6)]
    for i in range(6):
        for t in (.2,.45,.7):
            c, e = base[i], base[(i+1)%6]
            n.tube((c[0]*(1-t),c[1]*(1-t),2.8*t),(e[0]*(1-t),e[1]*(1-t),2.8*t),.022,'Rojo',n=3)
        n.tube((*base[i],0.),(0.,0.,2.8),.024,'Rojo',n=3)
    for x,y,mat in ((-6.2,-2.2,'Verde'),(-4.3,-2.7,'Rosa')):                                         # springers
        f.tube((x,y,0.),(x,y,.42),.1,'Gris oscuro',n=6)
        f.lump(x,y,.6,.5,.16,.2,mat,n=8,bands=4)
        f.lump(x+.42,y,.92,.18,.13,.17,mat,n=7,bands=3)


def perro(f, mat, h=.55):
    """A dog that trots towards +x."""
    f.lump(0.,0.,.72*h,.62*h,.22*h,.24*h,mat,n=7,bands=3)
    f.lump(.68*h,0.,1.06*h,.24*h,.15*h,.17*h,mat,n=6,bands=3)
    f.tube((.42*h,0.,.8*h),(.62*h,0.,1.02*h),.13*h,mat,n=5)
    f.tube((-.55*h,0.,.8*h),(-.85*h,0.,1.15*h),.05*h,mat,.02*h,n=4)
    for x,s,a in ((.36,-1,.12),(.36,1,-.1),(-.42,-1,-.12),(-.42,1,.1)):
        f.tube((x*h,s*.12*h,.62*h),((x+a)*h,s*.12*h,0.),.06*h,mat,n=4)


def globos(f, rng):
    """A balloon seller."""
    persona(f,rng,1.75,camisa='Rojo',gorro='Paja',brazo=(.3,-.2,1.3))
    for i in range(13):
        a, q = 2.39996*i, .17*sqrt(i+.4)
        x, y, z = .3+q*cos(a)*1.25, -.2+q*sin(a), 3.15+.26*cos(1.7*i)-.5*q
        f.tube((.3,-.2,1.32),(x,y,z-.3),.008,'Gris oscuro',n=3)
        f.lump(x,y,z,.2,.2,.26,('Rojo','Amarillo','Azul','Rosa','Verde claro','Naranja','Turquesa')[i%7],n=8,bands=5)


def carrito(f, mat):
    """A pram that is pushed towards +x."""
    loft(f,[[(x*a,y*b,z) for x,y in ((-.42,-.24),(.42,-.24),(.42,.24),(-.42,.24))] for z,a,b in ((.46,.7,.8),(.84,1.,1.))],mat)
    f.lump(-.2,0.,.86,.3,.25,.32,mat,n=8,bands=4)
    for x in (-.3,.3):
        for y in (-.22,.22):
            f.tube((x,y-.02,.16),(x,y+.02,.16),.16,'Goma',n=9)
        f.tube((x,0.,.2),(-x*.6,0.,.5),.025,'Acero',n=4)
    f.line([(-.4,0.,.8),(-.75,0.,1.05)],.025,'Acero',n=4)


def pergola(f, n, rng, family='Buganvilla'):
    """White columns with beams, grown over with bougainvillea, and benches in its shade."""
    for i in range(n+1):
        x = (i-.5*n)*2.2
        for y in (-1.2,1.2):
            torno(f,((0.,.24),(.18,.24),(.2,.17),(2.35,.15),(2.4,.24),(2.5,.24)),'Cal',8,x,y)
        f.box(x,0.,2.72,.14,3.4,.16,'Madera')
    for y in (-1.2,1.2):
        f.box(0.,y,2.57,2.2*n+1.,.18,.14,'Madera')
    for i in range(3*n):
        f.box((i-1.5*n+.5)*.73,0.,2.83,.07,3.2,.07,'Madera')
    for i in range(int(3.2*n)):
        x, y = rng.uniform(-1.1*n-.3,1.1*n+.3), rng.choice((-1.35,-1.25,1.2,0.,-.6))
        p = lugar(f,x,y,2.86+rng.uniform(-.1,.12))
        mata('Bougainvillea • pérgola',*p,rng.uniform(.3,.46),family if rng.random() < .8 else 'Árbol',rng,(1,2,2,3,3,4),.55)
    for i in range(n):
        if i%2 == 0:
            for k in range(3):                                                                     # flowers that hang down over the front
                x = (i-.5*n+.12*(k-1))*2.2
                mata('Bougainvillea • pérgola',*lugar(f,x,-1.42,2.5-.42*k),.26-.05*k,family,rng,(1,2,3,3),.9)
        banco(f.child((i-.5*n+.5)*2.2,.45,0.))


def parterres(rng):
    """Flowers in the beds of the lawn."""
    kinds = (('Buganvilla',(2,3,4)),('Jacaranda',(1,2,3)),('Naranjo',(1,2,3)),('Margarita',(2,3,4)),('Clavel',(1,2,3)))
    for i,(s,r,a,b,t) in enumerate(arriates):
        x, d, _ = paseo(s,r)
        if abs(x) > lens.reach(d)+1.5 or d < -60.:
            continue
        one, two = kinds[i%5], kinds[(i+2)%5]
        for j in range(int(34*a*b)):
            q, p = sqrt((j+.5)/int(34*a*b)), 2.39996*j
            u, v = .88*a*q*cos(p), .84*b*q*sin(p)
            x, d, _ = paseo(s+u*cos(t)-v*sin(t),r+u*sin(t)+v*cos(t))
            family, tones = one if q > .6 else two
            mata('Terrace flowers • arriates',x,d,.0,rng.uniform(.13,.19),family,rng,tones,.8)
        if i%3 == 0:
            f = en_paseo('Palmitos',s,r)
            arbol(Frame('Palmitos',*paseo(s,r)[:2],0.),'Crown clusters • palmitos','Palma',.62,.42,rng,5,.8)


def gente_del_paseo(rng):
    """People on the walk, on the grass and on wheels."""
    for i in range(56):                                                                           # strollers along the water
        s, r = rng.uniform(-9.,42.), rng.choice((rng.uniform(1.,2.6),rng.uniform(1.,2.6),rng.uniform(.35,.8)))
        if abs(s-2.3) < 2.4:
            continue
        way = rng.choice((90.,-90.)) if r > .8 else 180.
        for k in range(rng.choice((1,1,2,2,3))):
            persona(en_paseo('Gente del paseo',s+.02*k,r+.3*k-.2 if r > .8 else r,way+rng.uniform(-16.,16.)),rng,1.15 if k == 2 else 1.7)
    for s,r,way in ((-6.4,5.3,180.),(5.2,4.8,0.),(7.,5.3,180.),(9.6,4.78,0.),(10.6,4.82,0.),(14.4,5.32,180.),(18.4,4.8,0.),(23.,5.3,180.),(24.2,5.34,180.),(28.6,4.8,0.),(35.,5.3,180.)):
        ciclista(en_paseo('Ciclistas',s,r,way,medida(-34.)*1.08),rng)
    globos(en_paseo('Gente del paseo',18.9,11.5),rng)
    for s,r,way,mat in ((6.9,1.9,0.,'Madera'),(-6.3,2.2,180.,'Blanco'),(23.6,1.6,0.,'Negro'),(9.9,19.4,160.,'Mimbre'),(30.2,2.1,180.,'Paja')):
        f = en_paseo('Gente del paseo',s,r,way)
        perro(f,mat)
        persona(f.child(-1.5,.4,0.,90.),rng,1.7)
        f.tube((.2,0.,.55),(-1.3,.3,.9),.012,'Rojo',n=3)
    for s,r,way,mat in ((8.2,2.6,0.,'Azul marino'),(26.2,2.4,180.,'Rojo'),(17.8,17.2,-60.,'Turquesa')):
        f = en_paseo('Gente del paseo',s,r,way)
        carrito(f,mat)
        persona(f.child(-1.,0.,0.,90.),rng,1.7,brazo=(0.,-.36,1.02))
    walks = [(7.4,18.6),(9.6,20.),(13.6,19.6),(17.7,16.6),(12.7,10.4),(12.1,7.4),(18.6,13.4),(24.9,7.),(25.2,10.4),(24.6,14.6),(1.3,12.),(.6,7.4),(.7,16.6),(3.4,20.9),(-3.,19.4),(35.6,7.8),(30.8,12.2),(26.6,16.4),(22.8,16.2),(14.2,18.2)]
    for s,r in walks:
        way = rng.uniform(0.,360.)
        for k in range(rng.choice((1,2,2))):
            persona(en_paseo('Gente del paseo',s+.24*k,r+.05*k,way),rng,1.7)
    for s,r in ((9.8,9.6),(-3.2,7.1),(21.,16.2),(26.6,11.),(16.6,16.7),(32.4,8.9),(13.6,7.2)):   # on blankets
        if not libre(s,r,.45):
            continue
        f = en_paseo('Gente del césped',s,r,rng.uniform(-40.,40.))
        f.box(0.,0.,.03,2.1,1.6,.04,rng.choice(('Rojo','Turquesa','Amarillo','Azul claro')))
        for k in range(rng.choice((2,3))):
            persona(f.child(-.6+.6*k,.1*(-1)**k,-.36,rng.uniform(-70.,70.)),rng,sentada=True)
        f.box(.75,-.4,.17,.4,.3,.24,'Mimbre')
    for s,r in ((13.8,8.4),(14.3,8.9),(13.5,9.1),(-1.6,10.4),(-1.1,10.9)):                                # children with a ball
        if libre(s,r,.2):
            persona(en_paseo('Gente del césped',s,r,rng.uniform(0.,360.)),rng,1.2)
    x, d, _ = paseo(13.9,8.8)
    Frame('Gente del césped',x,d).lump(0.,0.,.06,.06,.06,.06,'Rojo',n=7,bands=4)


def paseo_de_la_ria(rng):
    """Everything along the promenade."""
    for i,s in enumerate(np.arange(-12.9,44.,4.4).tolist()):                                        # palms between the walk and the cycle way
        if abs(s-3.8) > 2.4:
            x, d, _ = paseo(s,3.94)
            palmera(Frame('Palmeras • troncos',x,d,0.),rng.uniform(3.,3.9),rng,False,True)
    for i,s in enumerate(np.arange(-10.8,43.,4.4).tolist()):
        if abs(s-2.) > 2.:
            farola(en_paseo('Farolas del paseo',s,.92,90.),2,4.4,i in (0,1,3,4,5,6,7,8,9),42.)
            for t in (-1.35,1.35):
                f = en_paseo('Bancos del paseo',s+t,3.02,180.)                                    # benches look at the river
                banco(f)
                if rng.random() < .62:
                    for k in rng.sample((-.55,0.,.55),rng.choice((1,2))):
                        persona(f.child(k,-.06,0.),rng,sentada=True)
    s0, s1, r0, r1 = terraza
    k = .385
    cafe(en_paseo('Café',.5*(s0+s1)+.1,6.98,0.,k),rng)
    for i,(s,r) in enumerate(((15.4,9.5),(16.65,9.2),(17.9,9.55),(19.15,9.2),(20.3,9.6))):
        mesa(en_paseo('Terraza del café',s,r,0.,k),0.,0.,('Turquesa','Naranja','Amarillo','Turquesa','Naranja')[i],rng,rng.choice((2,3)))
    heladeria(en_paseo('Heladería',17.3,12.2,0.,.44),rng)
    for i in range(6):                                                                             # the queue
        persona(en_paseo('Gente del paseo',16.3-.31*i,12.3+.1*i+.05*(i%2),-90.+rng.uniform(-20.,20.)),rng,(1.7,1.2,1.7,1.7,1.15,1.7)[i])
    locomotora(en_paseo('Locomotora',14.95,14.75,0.,.375),rng)
    parque(en_paseo('Juegos',21.1,12.9,10.,.4),rng)
    pergola(en_paseo('Pérgolas',29.,10.6,6.,.4),4,rng)
    pergola(en_paseo('Pérgolas',1.7,13.4,10.,.4),3,rng)
    parterres(rng)
    for s,r,mat in ((13.4,7.3,'Rojo'),(13.55,7.32,'Azul'),(13.7,7.3,'Verde'),(13.86,7.34,'Amarillo'),(6.2,6.35,'Turquesa'),(6.36,6.33,'Blanco'),(6.52,6.36,'Rojo')):
        bicicleta(en_paseo('Bicicletas',s,r,78.),mat)
    # Trees of the garden: jacarandas in flower, orange trees, pines at the edges.
    for s,r,kind,h in ((2.7,8.9,'Jacaranda',2.2),(-1.,16.4,'Jacaranda',2.4),(5.4,18.6,'Jacaranda',2.3),(26.8,7.6,'Jacaranda',2.2),(32.6,13.,'Jacaranda',2.4),(-3.6,10.6,'Árbol',1.9),(37.2,9.8,'Árbol',1.9),
                       (-1.4,6.7,'Naranjo',1.35),(.0,6.8,'Naranjo',1.3),(2.4,6.6,'Naranjo',1.35),(10.6,6.7,'Naranjo',1.3),(22.6,6.7,'Naranjo',1.3),(27.4,6.4,'Naranjo',1.3),(29.6,6.6,'Naranjo',1.35),(33.4,6.8,'Naranjo',1.3)):
        x, d, _ = paseo(s,r)
        f = Frame('Árboles del paseo',x,d)
        if kind == 'Naranjo':
            arbol(f,'Crown clusters • naranjos','Árbol',h,.52*h,rng,6,.8,(1,3))
            for i in range(9):
                a, q = 2.4*i, .36*h
                f.lump(q*cos(a),q*sin(a),h*(.72+.05*(i%4)),.05,.05,.05,'Naranja',n=5,bands=3)
        else:
            arbol(f,'Crown clusters • '+('jacarandas' if kind == 'Jacaranda' else 'paseo'),kind,h,.58*h,rng,13,.62,(1,4))
    for s,r,h in ((40.4,7.6,3.),(36.,12.8,3.2),(-5.4,12.2,3.),(2.6,21.4,3.2)):
        x, d, _ = paseo(s,r)
        pino(Frame('Árboles del paseo',x,d),h,rng,8)
    for i,(tones,vertical) in enumerate(((('1d7a4a','f7f4ea','1d7a4a'),False),(('c9302a','f3c13a','f3c13a','c9302a'),False),(('2b4da0','2b4da0'),False))):  # flags at the foot of the pier
        f = en_paseo('Mástiles',12.4+.8*i,12.5-.1*i)
        f.tube((0.,0.,0.),(0.,0.,8.2),.07,'Blanco',.04,n=6)
        f.lump(0.,0.,8.25,.1,.1,.1,'Latón',n=6,bands=3)
        tricolour('Paseo • banderas',*lugar(f,.06,0.,8.05),2.5*f.k,tones,radians(18.))
    for s,r in ((8.6,17.6),(18.7,16.2),(14.4,9.6),(24.,11.),(10.9,8.9),(.9,10.6),(33.,8.9),(21.6,18.),(2.6,16.4),(28.,13.6)):                 # lamps in the garden
        farola(en_paseo('Farolas del paseo',s,r),1 if r > 17. else 2,3.8,True,36.)
    for i in range(64):                                                                            # oleanders along the lower edge
        s = -4.+.62*i+rng.uniform(-.2,.2)
        r = (26.4-.456*s+rng.uniform(-1.1,.9))/.89
        x, d, _ = paseo(s,r)
        if en_senda(np.array([s]),np.array([r]))[0] > .5:
            for _ in range(3):
                mata('Terrace flowers • adelfas',x+rng.uniform(-.3,.3),d+rng.uniform(-.3,.3),rng.uniform(.0,.3),rng.uniform(.3,.44),('Árbol','Buganvilla','Clavel','Árbol')[(i//3)%4],rng,(1,2,3,3,4),.9,True)
    for x,d,h,kind in ((-13.2,-54.6,2.5,'Árbol'),(-10.2,-57.4,2.7,'Jacaranda'),(-16.4,-51.,2.6,'Árbol'),(12.2,-55.4,2.6,'Árbol'),(15.4,-53.8,2.7,'Jacaranda'),(8.8,-58.4,2.6,'Árbol')):   # crowns that rise into the corners
        arbol(Frame('Árboles del paseo',x,d),'Crown clusters • '+('jacarandas' if kind == 'Jacaranda' else 'paseo'),kind,h,.6*h,rng,13,.62,(1,4))
    for i in range(150):                                                                           # daisies and poppies in the grass
        x, d = rng.uniform(-15.,15.), -49.5-6.5*rng.random()**1.3
        s, r = .89*(x+8.)-.456*(d+26.4), -.456*(x+8.)-.89*(d+26.4)
        if en_senda(np.array([s]),np.array([r]))[0] > .12 and en_plaza(np.array([s]),np.array([r]))[0] > .2:
            mata('Terrace flowers • pradera',x,d,0.,rng.uniform(.07,.13),rng.choice(('Margarita','Margarita','Clavel','Árbol')),rng,(3,4,5),.7)
    gente_del_paseo(rng)


# --- Life on the river -----------------------------------------------------------------------

# Everything on the water, as (kind, u, height in the frame, bearing, wake). A wake makes it part of the water.
flotilla = (('nao',-.3,.5335,-46.,0.), ('niña',-4.6,.5085,-42.,0.), ('pinta',3.9,.5115,-50.,0.),
            ('pesquero 0',-13.2,.556,-14.,1.), ('pesquero 1',6.4,.688,14.,0.), ('pesquero 2',13.2,.6,196.,.9), ('pesquero 3',-17.4,.527,160.,0.), ('mariscadora',4.7,.652,8.,0.),
            ('velero 0',12.2,.553,170.,.55), ('velero 1',-11.6,.6045,20.,.5), ('velero 2',17.4,.5385,12.,.4), ('pesquero 4',18.4,.6525,186.,1.), ('piragua 0',-.2,.7205,12.,.5), ('piragua 1',2.3,.7365,16.,.5), ('piragua 2',11.4,.6745,168.,.4), ('bote',-.6,.688,24.,0.), ('bote 1',16.4,.626,-20.,0.))
largos = dict(nao=23.6,pesquero=8.6,velero=4.6,piragua=4.2,bote=4.6)


def rutas():
    """Tell the water what is under way."""
    for kind,u,top,turn,wake in flotilla:
        if wake:
            x, d = sitio(u,top)
            rumbos.append((x,d,turn,largos[kind.split()[0]]*medida(d),wake))


def flota(rng):
    for kind,u,top,turn,wake in flotilla:
        what, _, number = kind.partition(' ')
        i = int(number or 0)
        k = medida(hondo(top))
        if what == 'nao':
            nao(en_agua('Santa María',u,top,turn,1.1*k),rng)
        elif what == 'niña':
            carabela(en_agua('Niña',u,top,turn,1.08*k),rng,'Ocre',('Lona 2','Lona 0','Lona 2','Lona 1'))
        elif what == 'pinta':
            carabela(en_agua('Pinta',u,top,turn,1.08*k),rng,'Rojo',('Lona 1','Lona 3','Lona 0','Lona 1'))
        elif what == 'pesquero':
            pesquero(en_agua('Pesqueros',u,top,turn,1.15*k),*(('Azul','Blanco'),('Blanco','Azul'),('Azul claro','Rojo'),('Verde claro','Blanco'),('Rojo','Blanco'))[i],rng,crew=2)
        elif what == 'mariscadora':
            mariscadora(en_agua('Mariscadora',u,top,turn,1.1*k),rng)
        elif what == 'velero':
            velero(en_agua('Veleros',u,top,turn,1.35*k),4.6,('Rojo','Azul','Turquesa')[i],(('Vela blanca','Vela blanca','Vela roja'),('Vela blanca',),('Vela roja','Vela blanca'))[i],rng)
        elif what == 'piragua':
            piragua(en_agua('Piraguas',u,top,turn,1.1*k),4.2 if i else 5.4,('Rojo','Amarillo','Verde')[i],rng,1 if i else 2)
        else:
            bote(en_agua('Botes',u,top,turn,1.1*k),4.6,('Blanco','Azul claro')[i],('Azul','Rojo')[i],rng,not i,0 if i else 2)


def marisqueo(rng):
    """Clam diggers and gulls on the sandbank below the head of the pier."""
    x0, d0, a, b, t = bajios[0]
    def on(u, v):
        x, d = x0+u*cos(t)-v*sin(t), d0+u*sin(t)+v*cos(t)
        return x, d, agua(d)+max(-.02,float(bajio(np.array([x]),np.array([d]))[0]))
    for i,(u,v) in enumerate(((-3.1,-.25),(-2.3,.15),(-1.1,-.3),(3.1,-.1),(3.7,.2))):
        x, d, z = on(u,v)
        marisquero(Escala('Mariscadores',x,d,z,rng.uniform(-50.,50.),1.1*medida(d)),rng,('Azul','Rojo','Naranja','Azul claro','Amarillo')[i])
        if i%2 == 0:
            f = Escala('Mariscadores',x+.34,d-.05,z,20.,1.1*medida(d))
            f.tube((0.,0.,0.),(0.,0.,.4),.2,('Naranja','Azul claro','Verde')[i//2],.25,n=8)
    for i,where in enumerate((0,0,0,1,1,1,2,2,3,3,3,3,4,4,4,4)):
        x0, d0, a, b, t = bajios[where]
        u, v = rng.uniform(-.7,.7)*a, rng.uniform(-.3,.3)*b
        x, d, z = on(u,v)
        posada(Escala('Gaviotas',x,d,z,rng.uniform(0.,360.),2.*medida(d)),.36)


def embarcaderos(rng):
    """A jetty on the right with the boats of the fishermen, and a pontoon with yachts on the left."""
    f = en_paseo('Embarcadero',19.6,0.,180.,.385)
    f.box(0.,-3.4,-.62,2.2,6.4,.12,'Tablón 1')                                                   # gangway from the quay
    for u in (-1.05,1.05):
        f.tube((u,-.2,.7),(u,-6.4,.42),.04,'Acero',n=5)
        for v in (-.4,-2.4,-4.4,-6.4):
            f.tube((u,v,-.6),(u,v,.66),.035,'Acero',n=5)
    far = 26.
    f.box(0.,-.5*(6.4+far),-1.9,2.6,far-6.4,.5,'Gris')
    for i in range(int((far-6.4)/.34)):
        f.box(0.,-6.55-.34*i,-1.62,2.66,.3,.06,'Tablón %d'%rng.randint(0,3))
    for v in (-8.,-14.,-20.,-25.6):
        for u in (-1.55,1.55):
            f.tube((u,v,-4.),(u,v,1.),.17,'Hierro viejo',n=8)
            f.tube((u,v,1.),(u,v,1.16),.2,'Blanco',.05,n=8)
    for v in (-9.6,-17.,-24.4):
        f.tube((1.,v,-1.6),(1.,v,.6),.05,'Farola',n=5)
        f.lump(1.,v,.72,.16,.16,.16,'Farol',n=7,bands=4)
    for v in (-9.6,-17.,-24.4):
        luz(f,'Embarcadero • luz',(.6,v,.5),24.,.15,'ffc684')
    tones = (('Azul','Blanco'),('Blanco','Azul'),('Rojo','Blanco'),('Verde claro','Blanco'),('Azul claro','Azul'),('Blanco','Verde'),('Amarillo','Azul'),('Blanco','Rojo'))
    level = (marea-0.)/f.k
    for i,(u,v,turn) in enumerate(((-6.,-10.2,184.),(-6.2,-14.6,176.),(-5.8,-19.2,183.),(-6.2,-23.6,178.),(6.2,-9.2,-4.),(6.,-13.4,3.),(6.2,-17.8,-2.),(5.8,-22.4,4.))):
        q = f.child(u,v,level,turn,'Pesqueros')
        pesquero(q,*tones[i],rng,rng.uniform(7.2,9.),0,i%3 != 2)
        near = -3.6 if abs(turn) < 90. else 3.6
        cabo(q,(near,.5,1.),(near-.9 if near < 0. else near+.9,.9,.6),r=.03)
    for v in (-10.6,-11.2,-19.4):
        persona(f.child(rng.uniform(-.6,.6),v,-1.58,rng.uniform(0.,360.)),rng)
    for v in (-7.4,-15.6,-21.8):                                                                  # nets and boxes on the boards
        f.lump(-.75,v,-1.52,.42,.7,.34,('Verde','Naranja','Turquesa')[int(-v)%3],rng,n=7,bands=3)
        f.box(-.7,v+1.2,-1.42,.6,.42,.34,'Azul claro')
    x, d = sitio(-20.8,.653)
    k = medida(d)
    p = Escala('Club náutico',x,d,agua(d),6.,k)
    long = 27.
    p.box(.5*long-1.,0.,.14,long+2.,1.9,.5,'Gris')
    for i in range(int((long+2.)/.4)):
        p.box(-1.8+.4*i,0.,.42,.35,1.96,.06,'Tablón %d'%rng.randint(0,3))
    for u in np.arange(1.,long+.1,6.5).tolist():
        p.tube((u,1.15,-2.),(u,1.15,2.6),.15,'Hierro viejo',n=7)
        p.tube((u,1.15,2.6),(u,1.15,2.74),.18,'Blanco',.05,n=7)
        p.tube((u+.8,-.8,.4),(u+.8,-.8,1.5),.05,'Farola',n=5)
        p.lump(u+.8,-.8,1.6,.13,.13,.13,'Farol',n=7,bands=4)
    for i in range(12):
        near = i%2 == 0
        u = 2.6+4.35*(i//2)+(0. if near else 1.8)
        l = rng.uniform(8.2,11.)
        yate(p.child(u,(-1.4 if near else 1.4)+(-.5 if near else .5)*l,0.,(-90. if near else 90.)+rng.uniform(-2.,2.),'Yates'),l,('Azul','Rojo','Verde','Azul marino')[i%4],rng,('Azul marino','Azul','Blanco','Verde oscuro')[(i*5)%4])
    for u in (5.,5.7,14.,21.4):
        persona(p.child(u,rng.uniform(-.5,.5),.45,rng.uniform(0.,360.)),rng)
    for u in (1.8,8.3,14.8,21.3):
        luz(p,'Club náutico • luz',(u,-.6,1.4),20.,.15,'ffc684')


# --- Marshes ---------------------------------------------------------------------------------

def en_tierra(name, u, top, alto=.06, turn=0., k=None):
    """A frame on the low land across the water. alto is its height in frame metres."""
    x, d = sitio(u,top)
    return Escala(name,x,d,agua(d)+alto/lens.scale(d,agua(d)),turn,k or medida(d))


def en_mapa(u, q):
    x, d = sitio(u,.4+q/98.3)
    return x, d


def dique(rng):
    """The road on its dam, with stones at its foot, cars and lamps, and the beacon at its end."""
    line = [en_mapa(u,q) for u,q in carretera]
    line = [p for p in line if abs(p[0]) < lens.reach(p[1])+3.]
    head = [atan2(b[1]-a[1],b[0]-a[0]) for a,b in zip([line[0]]+line[:-1],line[1:]+[line[-1]])]
    f = Frame('Dique • calzada')
    def row(offsets):
        return [[(x-y*sin(h),d+y*cos(h),float(agua(d+y*cos(h)))+z) for y,z in offsets] for (x,d),h in zip(line,head)]
    for offsets,mat in ((((.62,.27),(-.62,.27)),'Asfalto'),(((.78,.262),(.62,.262)),'Arcén'),(((-.62,.262),(-.78,.262)),'Arcén'),(((-.78,.262),(-1.5,-.12)),'Piedra lejana'),(((1.5,-.12),(.78,.262)),'Piedra lejana')):
        rings = row(offsets)
        for a,b in zip(rings,rings[1:]):
            f.face([a[0],a[1],b[1],b[0]],mat)
    f = Frame('Dique • piedras')
    for i in range(0,len(line),1):
        x, d = line[i]
        for _ in range(5):
            y = rng.choice((-1.,-1.,-1.,1.))*rng.uniform(.84,1.5)
            r = rng.uniform(.08,.17)
            f.lump(x-y*sin(head[i])+rng.uniform(-.14,.14),d+y*cos(head[i]),float(agua(d+y*cos(head[i])))+.24-.38*(abs(y)-.78),r,.8*r,.5*r,rng.choice(('Piedra lejana','Piedra lejana','Piedra oscura')),rng,n=5,bands=3)
    for i,at in enumerate((9,15,17,24,33,39,48,52,60,71,78,88,96)):
        if at < len(line):
            x, d = line[at]
            side = 1 if i%2 else -1
            q = Escala('Dique • coches',x-side*.3*sin(head[at]),d+side*.3*cos(head[at]),float(agua(d))+.275,degrees(head[at])+(180. if side > 0 else 0.),1.12*medida(d))
            mat = lejano(('f4f1ea','c8372f','2f6aa8','f0efe9','3b4148','f2c33a')[i%6],d)
            q.box(0.,0.,.55,4.2,1.75,.62,mat)
            q.box(-.2,0.,1.12,2.3,1.6,.55,lejano('3c4a57',d))
            q.box(-.2,0.,1.42,2.,1.5,.06,mat)
            for u in (-1.3,1.3):
                q.box(u,0.,.24,.66,1.8,.48,lejano('2b2b30',d))
            for v in (-.55,.55):
                q.box(2.11,v,.62,.04,.3,.16,'Luz blanca')
                q.box(-2.11,v,.66,.04,.3,.16,'Luz roja')
    for at in range(4,len(line),7):
        x, d = line[at]
        y = .74
        q = Escala('Dique • farolas',x-y*sin(head[at]),d+y*cos(head[at]),float(agua(d+y*cos(head[at])))+.25,degrees(head[at])-90.,medida(d))
        q.tube((0.,0.,0.),(0.,0.,7.),.12,lejano('6b7076',d),.08,n=5)
        q.tube((0.,0.,6.95),(1.5,0.,7.15),.07,lejano('6b7076',d),n=4)
        q.box(1.6,0.,7.1,.8,.36,.16,'Farol')
    x, d = line[-1]
    q = Escala('Dique • baliza',x,d,float(agua(d)),0.,medida(d))
    torno(q,((-1.,6.6),(1.,6.2),(2.6,5.)),'Piedra lejana',11)
    for (z,r),(w,s),mat in (((2.5,1.8),(5.6,1.62),'f4efe4'),((5.6,1.62),(8.6,1.46),'c9352c'),((8.6,1.46),(11.4,1.3),'f4efe4'),((11.4,1.3),(12.6,1.24),'c9352c')):
        torno(q,((z,r),(w,s)),lejano(mat,d),12,lid=False)
    torno(q,((12.6,1.9),(12.9,1.9)),lejano('f4efe4',d),12)
    torno(q,((12.9,.85),(14.4,.85)),'Luz roja',9)
    torno(q,((14.4,1.1),(15.2,.2)),lejano('c9352c',d),10)


def salinas(rng):
    """The salt works: square pans in white, rose and blue, and the white heaps."""
    a, b, c, e = balsas
    at = lambda s,t: en_mapa(*((a[k]*(1.-s)+b[k]*s)*(1.-t)+(e[k]*(1.-s)+c[k]*s)*t for k in (0,1)))
    f = Frame('Salinas • balsas')
    for i in range(7):
        for j in range(3):
            if (i,j) in ((0,2),(1,2),(4,2)):
                continue
            corners = [at((i+s)/7.,(j+t)/3.) for s,t in ((.05,.1),(.95,.1),(.95,.9),(.05,.9))]
            z = lambda d, up: float(agua(d))+(.05+up)/lens.scale(d,agua(d))
            f.face([(x,d,z(d,.03)) for x,d in corners],'Balsa %d'%((i*2+3*j+i*j)%5))
            for (x,d),(p,q) in zip(corners,corners[1:]+corners[:1]):                              # low banks around each pan
                n = max(1e-6,hypot(p-x,q-d))
                u, v = -(q-d)/n*.09, (p-x)/n*.09
                f.shape([(x+u,d+v,z(d+v,.01)),(x-u*1.4,d-v*1.4,z(d,.045)),(p-u*1.4,q-v*1.4,z(q,.045)),(p+u,q+v,z(q,.01))],[(0,1,2,3)],'Ribera seca')
    heaps = ((6.5,.4588,17.,10.5,0.),(8.6,.4574,24.,12.5,10.),(7.4,.4632,9.,5.,-10.),(12.6,.4562,26.,12.,-6.),(14.6,.4575,14.,8.,12.),(17.8,.4568,20.,9.5,0.),(10.6,.4625,8.,4.4,0.))
    for i,(u,top,l,h,turn) in enumerate(heaps):
        monton(en_tierra('Salinas • sal',u,top,.04,turn),l,h,i)
    for u,top,turn,l,h in ((7.6,.4602,170.,20.,11.),(13.6,.4588,12.,22.,11.)):                      # conveyors
        q = en_tierra('Salinas • cintas',u,top,.05,turn)
        d = hondo(top)
        mat = lejano('5c7f97',d)
        for y in (-.7,.7):
            q.beam((-.5*l,y,.6),(.5*l,y,h),.5,.2,mat)
        q.beam((-.5*l,0.,.9),(.5*l,0.,h+.3),.25,1.2,lejano('c9b79c',d))
        for x in (-.1,.3):
            q.tube((x*l,-.8,0.),(x*l+.6,0.,h*(x+.5)),.18,mat,n=4)
            q.tube((x*l+1.6,.8,0.),(x*l+.6,0.,h*(x+.5)),.18,mat,n=4)
    for u,top,w,l,h,roof in ((10.2,.4568,15.,8.,5.,'b9654a'),(15.9,.4566,18.,9.,5.6,'c0c4c2')):         # sheds
        q = en_tierra('Salinas • naves',u,top,.05,rng.uniform(-10.,10.))
        d = hondo(top)
        nave(q,w,l,h,2.2,lejano('f2ece0',d),lejano(roof,d),d)


def monton(q, l, h, seed):
    """A heap of salt, furrowed by the rain."""
    n, m = 34, 9
    ridge = .16*l if l > 12. else 0.                                                              # long heaps end in a ridge
    points = []
    for j in range(m+1):
        s = (1.-j/m)**.92
        for k in range(n):
            a = 2*pi*k/n
            rough = 1.+(.06*sin(3.*a+seed)+.045*sin(5.*a+2.1*seed)+.05*sin(11.*a+4.*s+seed)*s)*(.35+.65*s)
            r = (.5*l-ridge)*s*rough
            points.append(q.p(r*cos(a)+ridge*cos(a),r*sin(a)*.86,h*(1.-s**1.12)+.02*h*sin(4.*a+seed)*s*(1.-s)*4.-.3*(j == 0)))
    points.append(q.p(0.,0.,1.012*h))
    faces = [(n*j+k,n*j+(k+1)%n,n*j+n+(k+1)%n,n*j+n+k) for j in range(m) for k in range(n)]+[(n*m+k,n*m+(k+1)%n,n*m+n) for k in range(n)]
    mesh('Salinas • sal',points,faces,'Sal',True)


def nave(q, w, l, h, rise, wall, roof, d, windows=3):
    """A plain building under a gabled roof."""
    q.box(0.,0.,.5*h-.4,w,l,h+.8,wall)
    a, b = .5*w+.3, .5*l+.4
    q.shape([(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h),(-a,0.,h+rise),(a,0.,h+rise)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],roof)
    for i in range(windows):
        q.box(w*((i+.5)/windows-.5),-.5*l-.02,.52*h,.42*w/windows,.08,.3*h,lejano('ffc983',d,1.3) if i%2 else lejano('5a6a76',d))


def observatorio(rng):
    """A hide for bird watchers on stilts, with a boardwalk along the edge of the marsh."""
    f = en_tierra('Observatorio',7.6,.4985,.06,-14.,1.5*medida(hondo(.4985)))
    for x in (-1.7,1.7):
        for y in (-1.3,1.3):
            f.tube((x,y,-.6),(x,y,4.3),.11,'Madera',n=6)
    for s in (-1,1):
        f.beam((-1.7,-1.3,.3) if s > 0 else (1.7,-1.3,.3),(1.7,-1.3,1.9) if s > 0 else (-1.7,-1.3,1.9),.12,.1,'Madera')
    f.box(0.,0.,2.1,4.3,3.4,.14,'Tablón 2')
    for y in (-1.45,1.45):
        f.box(0.,y,2.72,3.8,.1,1.1,'Madera')
        f.box(0.,y,4.02,3.8,.1,.42,'Madera')
    for x in (-1.85,1.85):
        f.box(x,0.,2.72,.1,2.8,1.1,'Madera')
        f.box(x,0.,4.02,.1,2.8,.42,'Madera')
    for x in (-1.8,-.6,.6,1.8):
        f.box(x,-1.46,3.5,.12,.12,.7,'Madera')
    f.box(0.,0.,3.52,3.3,2.5,.5,'Sombra')
    f.shape([(-2.4,-2.,4.2),(2.4,-2.,4.2),(2.4,2.,4.2),(-2.4,2.,4.2),(-.5,0.,5.9),(.5,0.,5.9)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4),(3,2,1,0)],'Mimbre')
    for i in range(7):                                                                            # stairs
        f.box(2.3+.3*i,.9,2.05-.3*i,.32,1.,.08,'Madera')
    for y in (.4,1.4):
        f.beam((2.1,y,2.9),(4.3,y,.7),.08,.06,'Madera')
    for i in range(20):
        f.box(4.6+.62*i,.9+.05*i*sin(.3*i),.12,.58,1.3,.08,'Tablón %d'%rng.randint(0,3))
        if i%3 == 0:
            for y in (-.6,.6):
                f.tube((4.6+.62*i,.9+.05*i*sin(.3*i)+y,-.6),(4.6+.62*i,.9+.05*i*sin(.3*i)+y,.9),.06,'Madera',n=5)
    for x,y in ((6.4,1.),(7.2,1.2),(12.4,1.)):
        persona(f.child(x,y,.16,rng.uniform(-60.,60.)),rng)
    persona(f.child(-.9,-1.75,1.36,10.),rng)


frontera = [(3.4,.4925),(5.4,.5025),(6.6,.5085),(8.6,.5165),(11.4,.5195),(15.,.5185),(19.,.5155),(24.,.5125)]


def vida_de_la_marisma(rng):
    """Flamingos in the shallows and bushes of glasswort on the islands."""
    edge = lambda u: float(np.interp(u,*zip(*frontera)))
    for u0,count,wide,back in ((7.,24,.95,.0055),(9.7,20,.9,.0045),(14.2,24,1.3,.006),(18.6,14,.9,.004)):
        for i in range(count):
            u = u0+rng.gauss(0.,.5)*wide
            top = edge(u)+.0025+back*rng.random()
            x, d = sitio(u,top)
            f = Escala('Flamencos',x,d,float(agua(d)),rng.choice((0.,180.))+rng.uniform(-35.,35.),2.1*medida(d))
            flamenco(f,rng.random() < .42,rng.uniform(1.25,1.6))
    n = 0
    for _ in range(9000):
        if n == 420:
            break
        u, top = rng.uniform(1.6,21.6), rng.uniform(.448,.5185)
        q = float(plano(top))
        p = np.array([u]), np.array([q])
        w = dentro(marjal,*p)[0]
        if w < .12 or dentro(balsas,*p)[0] > -.2 or a_linea(carretera,*p)[0] < .5 or en_estero(*p)[0] < .1:
            continue
        x, d = sitio(u,top)
        size = lens.scale(d,agua(d))
        z = float(agua(d))+float(relieve(np.array([w]),*p)[0])/size
        if z-float(agua(d)) < .02:
            continue
        red = salvaje(np.array([u]),np.array([q]),43,.42)[0] > .56
        family = 'Salicornia lejana' if red else 'Marisma lejana'
        mata('Crown clusters • marisma',x,d,z,rng.uniform(.1,.19)/size,family,rng,(1,2,2,3,4),.6)
        n += 1


# --- The mouth of the river ------------------------------------------------------------------

def monumento(rng):
    """The monument to Columbus: a colossal hooded figure of grey stone that leans on a cross, its arms laid over the beam. It looks up the river, towards the viewer."""
    u, top = -7.05,.4525
    f = en_tierra('Monumento a Colón',u,top,.12,6.,.115)
    d = hondo(top)
    robe, fold, cross, stone, floor = (lejano(tone,d,.95) for tone in ('a59e92','8a8378','cbc3b4','b3ab9d','d0c5b0'))
    square = lambda a,b,z: [(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z)]
    for (a,z),(b,w) in (((12.,-.8),(12.,.7)),((9.8,.7),(9.8,1.5)),((8.,1.5),(8.,2.3))):
        loft(f,[square(a,a,z),square(b,b,w)],floor)
    loft(f,[square(6.,5.6,2.3),square(6.,5.6,3.4),square(5.4,5.,3.6),square(5.,4.7,10.6)],stone)
    loft(f,[square(5.7,5.4,10.6),square(5.7,5.4,11.5),square(5.,4.7,11.7)],cross)
    for s in (-1,1):                                                                             # reliefs between corner pillars
        f.box(s*4.5,-4.95,7.,1.2,.7,7.,cross)
        f.box(s*5.35,0.,7.,.7,3.2,6.,cross)
    for i in range(4):
        f.box(-2.5+1.66*i,-4.95,6.2+.5*(i%2),.8,.5,4.2,fold)
        f.lump(-2.5+1.66*i,-5.08,8.8+.5*(i%2),.46,.4,.55,fold,n=6,bands=3)
    n = 22                                                                                       # the robe falls in deep folds
    rows = [(11.7,4.2,3.4,.1),(15.,4.05,3.2,.1),(20.,3.7,2.8,.09),(25.,3.5,2.5,.07),(28.6,3.7,2.3,.05),(30.4,3.5,2.1,.03),(31.6,2.5,1.7,.02),(32.3,1.3,1.2,0.)]
    rings = [[(a*(1.+k*(-1)**i)*cos(2*pi*i/n),b*(1.+k*(-1)**i)*sin(2*pi*i/n),z) for i in range(n)] for z,a,b,k in rows]
    for lower,upper in zip(rings,rings[1:]):
        for i in range(n):
            f.face([lower[i],lower[(i+1)%n],upper[(i+1)%n],upper[i]],fold if i%4 == 1 and lower[i][2] < 26. else robe)
    f.box(0.,-3.75,19.8,1.25,1.2,16.2,cross)                                                       # the cross in front of him
    f.box(0.,-3.75,28.4,14.4,1.25,1.25,cross)
    for s in (-1,1):                                                                             # arms over the beam, hands and hanging sleeves
        f.tube((s*2.6,-.4,30.5),(s*4.7,-3.3,29.7),1.05,robe,.78,n=8)
        f.tube((s*4.5,-3.4,29.6),(s*6.6,-3.9,29.4),.66,robe,.5,n=7)
        f.tube((s*6.5,-3.9,29.4),(s*7.1,-4.7,28.3),.36,stone,.24,n=6)
        a, b = [(s*2.5,-1.7,30.),(s*5.4,-3.,29.8),(s*5.,-2.9,24.6),(s*3.2,-2.4,21.6)], [(s*2.5,-.2,30.),(s*5.4,-2.2,29.8),(s*5.,-2.1,24.6),(s*3.2,-.9,21.6)]
        f.shape(a+b,[(0,1,2,3),(7,6,5,4),(1,5,6,2),(3,2,6,7)] if s < 0 else [(3,2,1,0),(4,5,6,7),(2,6,5,1),(7,6,2,3)],fold)
    f.lump(0.,.1,34.2,1.75,1.75,2.3,robe,n=10,bands=6)                                             # hood, face and beard
    f.lump(0.,-.95,33.8,1.12,1.15,1.6,cross,n=9,bands=6)
    f.lump(0.,-1.35,32.5,.8,.75,1.1,fold,n=7,bands=4)
    f.beam((0.,-2.1,34.2),(0.,-2.3,33.5),.36,.4,cross)
    for s in (-1,1):
        f.lump(s*.46,-1.96,34.25,.24,.18,.16,fold,n=5,bands=2)
        f.shape([(s*1.3,-1.4,35.3),(s*1.95,-.7,31.8),(s*1.2,.3,31.8),(s*1.,.2,35.9)],[(0,1,2,3)] if s < 0 else [(3,2,1,0)],fold)
    luz(f,'Monumento • luz',(-9.,-16.,2.6),150.,.5,'ffe2b0',(0.,-1.,20.),evening=.05)
    luz(f,'Monumento • luz',(9.,-16.,2.6),150.,.5,'ffe2b0',(0.,-1.,22.),evening=.05)


def bosque(name, places, rng, high):
    """Umbrella pines on low land across the water."""
    for u,top,alto,h in places:
        f = en_tierra('Pinos lejanos',u,top,alto,rng.uniform(0.,360.),1.)
        size = lens.scale(hondo(top),agua(hondo(top)))
        h = h*high/size
        f.tube((0.,0.,-.05),(.04*h,0.,.66*h),.04*h,'Corteza lejana',.026*h,n=5)
        crown = f.child(name=name)
        first = len(crown.parts.faces)
        for i in range(4):
            a, q = 2.4*i+rng.random(), .3*h*(i > 0)
            crown.spray(q*cos(a),q*sin(a),.8*h-.05*h*(i > 0),.36*h,.36*h,.17*h,'Pino lejano %d'%rng.randint(1,4),rng,n=5)
        crown.finish_crown(first)


def desembocadura(rng):
    """The point of the monument with its pines, the lighthouse on the dunes, and the houses of Punta Umbría."""
    inner = lambda loop,u,top: dentro(loop,np.array([u]),np.array([plano(top)]))[0]
    places = []
    while len(places) < 74:
        u, top = rng.uniform(-21.6,-6.), rng.uniform(.4465,.4835)
        w = inner(punta,u,top)
        if w < .32 or abs(u+7.05) < 1.75 and top > .4465 or a_linea(sendero,np.array([u]),np.array([plano(top)]))[0] < .22:
            continue
        places.append((u,top,.12,rng.uniform(.62,1.)))
    bosque('Pinus pinea • punta',sorted(places,key=lambda p: p[1]),rng,.92)
    line = [en_mapa(u,q) for u,q in sendero]                                                         # a road to the monument
    f = Frame('Punta • camino')
    for (x,d),(p,q) in zip(line,line[1:]):
        h = atan2(q-d,p-x)
        f.face([(a-y*sin(h),b+y*cos(h),float(agua(b+y*cos(h)))+.185/lens.scale(b,agua(b))) for a,b,y in ((x,d,-.42),(p,q,-.42),(p,q,.42),(x,d,.42))],'Camino')
    d = hondo(.4318)
    x, _ = sitio(-8.75,.4318)
    bd.put(bd.lighthouse(1.5),'Faro',x,d,agua(d)+.18/lens.scale(d,agua(d)),.2,haze=aire(d),flood=.3)
    places = [(rng.uniform(-21.4,-5.4),rng.uniform(.4262,.4312),.16,rng.uniform(.5,.9)) for _ in range(120)]
    bosque('Pinus pinea • costa',[p for p in places if inner(mazagon,p[0],p[1]) > .22 and abs(p[0]+8.75) > .4][:58],rng,.5)
    rows = []
    for i in range(150):                                                                              # white houses, taller ones in the middle
        u, top = rng.uniform(.2,19.8), rng.choice((.4362,.4345,.4325))+rng.uniform(-.0006,.0006)
        if inner(umbria,u,top) < .2 or any(abs(u-p) < .2 and abs(top-q) < .0012 for p,q in rows):
            continue
        rows.append((u,top))
        d = hondo(top)
        q = en_tierra('Punta Umbría',u,top,.12,rng.uniform(-14.,14.),1.12*medida(d))
        tall = rng.random() < .07+.13*(abs(u-11.) < 2.6)
        w, l, h = rng.uniform(7.,11.), rng.uniform(6.,8.), rng.uniform(10.,14.) if tall else rng.uniform(3.6,7.)
        wall = lejano(rng.choice(('fbf6ea','fbf6ea','f6e8d0','f1dcbf','f3efe6')),d)
        if tall or rng.random() < .35:
            q.box(0.,0.,.5*h-.6,w,l,h+1.2,wall)
            q.box(0.,0.,h+.15,w+.3,l+.3,.3,lejano('e4d8c2',d))
            q.box(.2*w,0.,h+.9,.3*w,.4*l,1.3,wall)
        else:
            nave(q,w,l,h,1.7,wall,lejano(rng.choice(('c56b47','b95f40','cf7f57')),d),d,0)
        for z in np.arange(1.9,h-.6,2.9).tolist():
            for j in range(3):
                q.box(w*((j+.5)/3.-.5),-.5*l-.03,z,1.3,.08,1.5,lejano('ffc983',d,1.5) if rng.random() < .4 else lejano('617382',d))
    places = [(rng.uniform(-.6,20.4),rng.choice((.4372,.4335,.431,.4295)),.14,rng.uniform(.5,1.)) for _ in range(150)]
    bosque('Pinus pinea • umbría',[p for p in places if inner(umbria,p[0],p[1]) > .12][:70],rng,.42)
    for u,top in ((1.8,.4415),(4.4,.4418),(6.8,.4415),(10.4,.4412),(14.2,.4416),(-5.2,.4205),(-3.4,.4385),(-11.4,.4418),(-1.2,.4235)):   # small boats off the beach and in the mouth
        x, d = sitio(u,top)
        bd.put(bd.ship(.62,'sail'),'Veleros lejanos',x,d,agua(d),rng.uniform(-.5,.5)+pi*(rng.random() < .5),haze=aire(d))


sendero = [p[:2] for p in curva(mapa([(-22.,.4755),(-17.,.4715),(-13.4,.4648),(-10.4,.4592),(-8.4,.4545)]),.2)]


def horizonte(rng):
    """Ships off the bar, and low hills far on the right."""
    for u,d,l,kind,hull,turn in ((-3.1,88.,3.6,'cargo','8a3a30',.12),(-12.6,93.,3.,'container','2f5570',pi-.1),(2.1,95.,1.5,'cargo','35576e',pi+.2)):
        bd.put(bd.ship(l,kind,hull=hull),'Atlántico • barcos',lens.x+u/lens.scale(d,agua(d)),d,agua(d)-.02,turn,haze=aire(d)+.05)
    bd.hills('Aljaraque',[(-31.,-3.),(7.6,-3.),(9.6,-.6),(11.6,.12),(14.,.3),(16.6,.36),(19.,.52),(21.4,.6),(25.,.72),(31.,.6)],188.,linea+.0006,haze=.6,woods=('62756a','94a07c'),canopy=.03,seed=7,detail=.6,mist=.3)


def gaviotas(rng):
    """Gulls that glide around the pier and over the boats."""
    for u,top,d,l,turn in ((-6.2,.476,-14.,.5,24.),(-7.6,.5,-15.,.46,40.),(1.9,.602,-20.,.5,150.),(6.6,.632,-19.,.48,20.),(8.6,.468,-6.,.4,165.),(-11.4,.47,-10.,.46,10.),(-15.2,.5,-8.,.42,30.),(12.6,.49,-9.,.44,170.),(15.6,.56,-12.,.5,200.),
                           (.8,.443,6.,.32,20.),(-9.7,.425,12.,.3,160.),(5.7,.43,10.,.3,150.),(10.4,.44,8.,.32,10.),(18.4,.46,-2.,.36,150.),(-18.6,.44,2.,.34,20.)):
        lo, hi = -2., 14.
        for _ in range(30):                                                                        # the height at which it shows at top
            z = .5*(lo+hi)
            lo, hi = (z,hi) if lens.see(0.,d,z)[1] > top else (lo,z)
        gaviota(Frame('Gaviotas',lens.x+u/lens.scale(d,z),d,z,turn),l,rng.uniform(-.2,.2))
    for s,y,z in ((fin-.05,1.39,alto(fin)+.09),(fin-1.6,.18,None),(24.,1.46,None),(29.6,1.46,None)):
        x, d, h = en_eje(min(s,fin-.02),y)
        posada(Escala('Gaviotas',x,d,z or alto(s)+.01,rng.uniform(0.,360.),1.6*medida(d)),.36)


# --- Build -----------------------------------------------------------------------------------

rutas()
group('09  •  Horizonte')
horizonte(Random(1))
ria()
group('10  •  Marismas del Odiel')
marismas()
bancos_de_arena()
salinas(Random(12))
dique(Random(13))
observatorio(Random(14))
vida_de_la_marisma(Random(15))
group('11  •  La desembocadura')
monumento(Random(16))
desembocadura(Random(17))
group('12  •  Las naves y los barcos')
flota(Random(21))
marisqueo(Random(22))
embarcaderos(Random(23))
group('13  •  Muelle del mineral')
muelle(Random(31))
barandilla_del_muelle(Random(32))
gente_del_muelle(Random(33))
gaviotas(Random(34))
group('14  •  Paseo de la Ría')
suelo_del_paseo()
paseo_de_la_ria(Random(41))
finish()

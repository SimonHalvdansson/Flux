"""Getafe. The monument of the Sacred Heart on the Cerro de los Ángeles, looking north-west by north (bearing 325 degrees).

The evening sun stands on the left. The lens covers 13 degrees and the picture 120, so the horizon is squeezed, in its true order:
air base (246 degrees, 3.7 km), cathedral (264), stadium (307), the monument on the axis, Peñalara (339), the Royal Palace (348),
the towers of the north (359), Torrespaña (8). The air base and the cathedral are pulled in from beyond the left edge.
The convent of the Carmelites stands 160 m north of the monument, here a little nearer.
Which way the monument faces is not known for certain. It shows its front, as the ruins of the first one lie before it.
Free are the widths of the pedestal and the figure, the place of the octagon, the forecourt, the car park, the paths, the halls
and the olive grove. The ruins and their place opposite are drawn from memory.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_parts
from country_homes import Frame, finish, leaf
from civic import lathe, rings, tricolour
from hillside import aim_camera, color, focus, foliage, key, lamp, material, mesh, moments, surface

pitch, target = 16., 5.
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
llano, horizonte = -7.6, .42            # the plain at the foot of the hill, and where it ends in the frame
cima, giro = (1.2,0.), -16.             # the monument and its turn
horas = 'dawn','day','evening','dusk','night'


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade,rough,bump in (
        ('Caliza','ece2cf','cfc2a8',.88,.012), ('Caliza clara','f5efe0','ddd2bb',.86,.01), ('Estatua','f4eee0','d6cab4',.84,.008),
        ('Granito','c9c3b7','a29b8f',.86,.014), ('Losa','dccfb8','c6b69a',.9,.008), ('Losa clara','eae1ce','d6c9b1',.9,.008),
        ('Losa rosa','cda68a','b38a6f',.9,.008), ('Ruina','d3c19c','a18b66',.94,.03), ('Ruina lisa','dccba8','ab956f',.94,.03), ('Roca','d8ccb2','a89a7e',.95,.04), ('Revoco','ecd9b6','d1b78e',.92,.016),
        ('Cal','f2ecde','dccfb8',.92,.014), ('Ladrillo','b96a4b','8f4e38',.88,.02), ('Imposta','e9dfcc','cbbda2',.84,.01),
        ('Albero','e2c591','caa670',.95,.012), ('Asfalto','6a686d','57555b',.93,.008), ('Tierra','b39161','8a6a42',.96,.03),
        ('Corteza pino','9a6a4b','63402c',.92,.04), ('Corteza gris','8d7d6c','5d5045',.92,.03), ('Madera','a87a50','73502f',.72,.012),
        ('Tablas','b8946a','8c6a47',.72,.012)):
    surface(name,tone,rough,texture=(shade,(2.6,2.8,3.2),bump))
for name,tone in (
        ('Blanco','f7f3ea'), ('Rojo','c8332b'), ('Azul','2f69a8'), ('Celeste','7db4d4'), ('Marino','28384f'), ('Verde','3f7f55'),
        ('Amarillo','efbf42'), ('Naranja','e67d30'), ('Rosa','dd8098'), ('Lila','9c8cc4'), ('Gris','b6b4ae'), ('Gris oscuro','5f6166'),
        ('Beige','d9c8a6'), ('Piel','d9a07a'), ('Piel oscura','a56d49'), ('Pelo','392a22'), ('Pelo claro','a67f50'), ('Goma','29292d'),
        ('Negro','2b2b30'), ('Hábito','6e5340'), ('Persiana','7d9a72'), ('Sombra','3a302a')):
    surface(name,tone,.6)
surface('Hierro','2f3438',.42,.4)
surface('Aluminio','d8dbda',.34,.3)
surface('Bronce','7d6238',.4,.6)
surface('Luna','2c3743',.16,.2)
surface('Farol','ffd693',.32,glow=6.)
surface('Piloto','d8342a',.4,glow=1.2)
city_pantiles('Teja','c9764e','96502f',rib=.12,course=.07)


def luz(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[horas.index(phase)],frame)


def foco(f, name, at, watts, radius, tone, toward=None, **share):
    """A lamp with its own hours, given as shares of its power by phase."""
    ob = lamp(name,f.p(*at),watts,radius,tone,f.p(*toward) if toward else None)
    for frame,phase in moments:
        key(ob.data,'energy',watts*(dict(dawn=.25,day=0.,evening=.05,dusk=.8,night=1.)|share)[phase],frame)


def aparejo(name, largo, alto, junta, segundo, mortero, share=.7):
    """Courses of cut stone that keep their length on a wall of any bearing."""
    tree = material(name).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    place, split, side, unit, run, high, uv, bond, mix, bump = [add('ShaderNode'+k) for k in (
        'NewGeometry','SeparateXYZ','CombineXYZ','VectorMath','VectorMath','SeparateXYZ','CombineXYZ','TexBrick','MixRGB','Bump')]
    minus = add('ShaderNodeMath')
    minus.operation, minus.inputs[1].default_value = 'MULTIPLY', -1.
    link(place.outputs['True Normal'],split.inputs[0])
    link(split.outputs[1],minus.inputs[0])
    link(minus.outputs[0],side.inputs[0])
    link(split.outputs[0],side.inputs[1])
    unit.operation, run.operation = 'NORMALIZE', 'DOT_PRODUCT'
    link(side.outputs[0],unit.inputs[0])
    link(place.outputs['Position'],run.inputs[0])
    link(unit.outputs[0],run.inputs[1])
    link(place.outputs['Position'],high.inputs[0])
    link(run.outputs['Value'],uv.inputs[0])
    link(high.outputs[2],uv.inputs[1])
    link(uv.outputs[0],bond.inputs['Vector'])
    for slot,value in (('Scale',1.),('Brick Width',largo),('Row Height',alto),('Mortar Size',junta),('Mortar Smooth',.6)):
        bond.inputs[slot].default_value = value
    for slot,tone in (('Color1','fffdf5'),('Color2',segundo),('Mortar',mortero)):
        bond.inputs[slot].default_value = color(tone)
    mix.blend_type, mix.inputs[0].default_value = 'MULTIPLY', share
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(bond.outputs['Color'],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    bump.invert = True
    bump.inputs['Distance'].default_value, bump.inputs['Strength'].default_value = .012, .5
    link(bond.outputs['Fac'],bump.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],bs.inputs['Normal'])


aparejo('Caliza',.46,.17,.009,'ece4d3','a89a80')
aparejo('Granito',.54,.2,.012,'e6e0d6','857c6f')
aparejo('Ruina',.31,.13,.012,'e8dcc2','8a7857')
aparejo('Ladrillo',.25,.09,.008,'cfae9f','b7a294')
vidrios = []
for i,(tone,shade,tint,gain) in enumerate((('4b5f70','2b3a4b','986549',.02), ('525f6a','303943','c78747',.05), ('445666','2a3342','ffc065',.6),
                                           ('454447','232329','ffbe73',1.6), ('4d4039','2c2428','f0a258',1.), ('5a534f','2d2b32','ffd291',2.1))):
    vidrios.append(f'Vidrio {i}')
    surface(vidrios[-1],tone,.24,.2,(shade,(6.,6.,2.),.001))
    luz(vidrios[-1],tint,gain,(.4,.02,.27,.95,1.05))

for family,tones in (
        ('Pino',('223d29','315233','436739','577c41','6f914b','8ba655','a8b966')),
        ('Carrasco',('44592f','5a7038','748a45','8f9f51','a8b35f','bfc472','d4d58d')),
        ('Olivo',('465641','5a6a50','728163','8b9878','a3ad8f','b9c2a6','cdd3bd')),
        ('Seto',('2b4829','3a5c33','4d723d','638849','7c9f57','97b568','b2c97f')),
        ('Ciprés',('213b29','2b4c31','3a5f3b','4b7145','5f8450','77985d','8fab6b'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d3344a','ee7f94','f6c2c4','f7efe0','f2b84a','e2572f','8d6fc0')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def vidrio(rng, warm=False):
    return vidrios[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- The hill --------------------------------------------------------------------------------

meseta = np.array([(-2.4,7.4),(-4.3,1.8),(-7.7,-9.8),(-11.,-21.3),(-12.4,-28.),(-10.6,-32.4),(-6.,-34.),(2.,-34.5),(14.,-36.),(33.,-37.),(40.,-22.),
                   (31.,-9.),(27.,3.),(25.6,14.),(23.6,17.4),(14.6,23.4),(12.,20.6),(8.6,15.2),(10.,9.),(9.4,5.),(8.3,3.6),(7.6,4.6),(1.4,8.2)])


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def borde(X, D):
    """Distance to the edge of the flat top, negative on it, and how far the slope there turns towards the viewer (-1)."""
    X, D = np.broadcast_arrays(np.asarray(X,float),np.asarray(D,float))
    a, b = meseta, np.roll(meseta,-1,0)-meseta
    u, v = X[...,None]-a[:,0], D[...,None]-a[:,1]
    t = np.clip((u*b[:,0]+v*b[:,1])/(b*b).sum(1),0.,1.)
    p, q = u-t*b[:,0], v-t*b[:,1]
    r = np.hypot(p,q)
    k = r.argmin(-1)[...,None]
    near, way = np.take_along_axis(r,k,-1)[...,0], np.take_along_axis(q,k,-1)[...,0]
    across = ((v < 0.) != (v < b[:,1]))&(u < v*b[:,0]/np.where(b[:,1] == 0.,1e-9,b[:,1]))
    return np.where(across.sum(-1)%2,-near,near), way/np.maximum(near,1e-6)


def relieve(X, D):
    """Height of the hill: flat on top, steep to the left and behind, a gentle slope towards the viewer."""
    s, way = borde(X,D)
    out = np.maximum(s,0.)
    fall = (.17+.36*suave((way+1.)/.7))*(np.sqrt(out**2+1.4)-1.1832)
    low = .4-llano
    waves = .28*np.sin(.37*X+.21*D)*np.cos(.29*D-.17*X)+.12*np.sin(.9*X-.7*D)
    return -low*np.tanh(fall/low)+waves*suave((s-1.)/5.)


suelos = [*np.meshgrid(np.linspace(-38.,38.,153),np.linspace(-54.,28.,165),indexing='ij')]
suelos += [borde(*suelos)[0],relieve(*suelos)]


def en_malla(field, x, d):
    """A value of the ground mesh at any point."""
    i, j = min(151.99,max(0.,(x+38.)*2.)), min(163.99,max(0.,(d+54.)*2.))
    a, b, u, v = int(i), int(j), i%1., j%1.
    q = suelos[field]
    return float((q[a,b]*(1.-u)+q[a+1,b]*u)*(1.-v)+(q[a,b+1]*(1.-u)+q[a+1,b+1]*u)*v)


def suelo(x, d):
    return en_malla(3,x,d)


def curva(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(tuple(points[-1][:2]))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        while walked < l:
            t = walked/l
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= l
    return out+[(*fine[-1],out[-1][2])]


def al_lado(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def lejos_de(line, x, d):
    return min(hypot(x-p[0],d-p[1]) for p in line)


def en_plaza(x, d):
    """Camera-local position of a point of the forecourt, measured from the monument along its axes."""
    c, s = cos(radians(giro)), sin(radians(giro))
    return cima[0]+x*c-d*s, cima[1]+x*s+d*c


def de_plaza(x, d):
    c, s = cos(radians(giro)), sin(radians(giro))
    return (x-cima[0])*c+(d-cima[1])*s, (d-cima[1])*c-(x-cima[0])*s


fondo, ancho = -27.4, 5.5                # where the forecourt ends, and half its width
senda = curva([(-19.,-46.),(-14.,-42.),(-9.4,-38.4),(-6.,-34.4),(-5.3,-30.),(-5.2,-27.)],.6)
ladera = curva([(-16.,-43.),(-17.4,-37.),(-16.6,-30.),(-14.8,-23.),(-12.6,-15.4),(-10.2,-8.),(-8.2,-1.6),(-6.4,4.),(-3.4,9.)],.6)
bajada = curva([(-5.6,-33.),(-1.,-37.),(4.,-39.6),(9.,-43.6),(12.,-49.)],.6)
subida = curva([(36.,-33.4),(27.,-33.2),(19.,-32.2),(12.6,-29.8),(8.,-26.4),(5.6,-21.8),(5.8,-20.4)],.6)
camino = curva([(10.,-8.8),(11.2,-4.2),(12.6,.4),(14.6,4.6),(16.9,8.4)],.6)
convento = 16.4, 14.6, -35.               # the Carmelites: middle and turn, its walls run north and south


def hundido(X, D):
    """How far the ground gives way below the paths and slabs, so that they lie clear of it."""
    out = np.zeros(X.shape)
    for line,w in ((senda,1.3),(ladera,1.),(bajada,1.1),(subida,2.1),(camino,1.4)):
        a = np.array([p[:2] for p in line])
        b = a[1:]-a[:-1]
        u, v = X[...,None]-a[:-1,0], D[...,None]-a[:-1,1]
        t = np.clip((u*b[:,0]+v*b[:,1])/(b*b).sum(1),0.,1.)
        out = np.maximum(out,suave((w/2+.55-np.hypot(u-t*b[:,0],v-t*b[:,1]).min(-1))/.3))
    x, d = de_plaza(X,D)
    out = np.maximum(out,(np.abs(x) < ancho-.4)&(d < 5.4)&(d > fondo+2.))
    return .07*np.maximum(out,(x > ancho-.4)&(x < 11.5)&(d < -5.6)&(d > -19.6))


def pradera():
    """The dry grass of the hill, with needles below the pines, bare earth beside the paths and a little green."""
    tree = surface('Pradera','c3b377',.94,texture=('a3985c',(1.6,1.6,1.6),.03)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for label,scale,low,high in (('Verde',1.9,'8f9c4e','b3b264'),('Florido',5.2,'b0a552','e8cf62'),('Tierra',3.,'a98658','cfaa74'),('Pinaza',2.4,'8d6c46','b58f5e')):
        share, noise, shade, mix, size = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','ValToRGB','MixRGB','VectorMath')]
        share.attribute_name = label
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = (scale,)*3
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 4.
        for e,at,tone in zip(shade.color_ramp.elements,(.34,.66),(low,high)):
            e.position, e.color = at, color(tone)
        link(noise.outputs['Fac'],shade.inputs[0])
        link(share.outputs['Fac'],mix.inputs[0])
        link(out,mix.inputs[1])
        link(shade.outputs[0],mix.inputs[2])
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])


def malla(name, X, D, Z, use, mat, fields):
    """A mesh over the marked cells of a grid, with fields for its material."""
    n = X.shape[1]
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = np.stack([np.broadcast_to(q,X.shape).ravel()[used] for q in (X,D,Z)],1)
    ob = mesh(name,[xyz(*p) for p in points.tolist()],back.reshape(-1,4).tolist(),mat,True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',
            np.clip(np.broadcast_to(values,X.shape),0.,1.).astype(np.float32).ravel()[used])
    return ob


def esquinas(mask, how=np.logical_or):
    """Whether any (or all) corners of the cells of a grid are marked."""
    return how(how(mask[:-1,:-1],mask[1:,:-1]),how(mask[1:,1:],mask[:-1,1:]))


def en_cuadro(X, D, spare=2.):
    """Whether a point of the ground can come into the picture."""
    return np.abs(X) < 21.12*(focus+D*cos(angle)+1.)/focus*1.24+spare


pinar = []                                # every pine of the hill: x, d, height


def cerro():
    pradera()
    X, D, s, Z = suelos
    pinaza = np.zeros(X.shape)
    for x,d,h in pinar:
        pinaza += np.exp(-((X-x)**2+(D-d)**2)/(.5*h)**2)
    pasos = np.min([np.hypot(X[...,None]-a[:,0],D[...,None]-a[:,1]).min(-1) for a in
                    (np.array([p[:2] for p in line[::2]]) for line in (senda,ladera,bajada,subida,camino))],0)
    malla('Shore',X,D,Z-hundido(X,D),esquinas(Z > llano-.25)&esquinas(en_cuadro(X,D),np.logical_and),'Pradera',
          dict(Verde=np.clip(bd._fractal(X/7.,D/9.,31,3)*3.2+.25,0.,1.),Florido=.7*np.clip(bd._fractal(X/4.,D/6.,8,3)*3.4-.3,0.,1.),
               Pinaza=.85*np.clip(pinaza,0.,1.),Tierra=.8*np.clip(1.6-pasos,0.,1.)))


# --- Building blocks -------------------------------------------------------------------------

def placa(f, x, d, z, w, h, mat):
    """An upright pane facing the front, its middle at z."""
    f.face([(x-w/2,d,z-h/2),(x+w/2,d,z-h/2),(x+w/2,d,z+h/2),(x-w/2,d,z+h/2)],mat)


def vano(f, x, d, z, w, h, mat, n=8):
    """An arched pane facing the front, its sill at z."""
    r = w/2
    f.face([(x-r,d,z),(x+r,d,z)]+[(x+r*cos(pi*i/n),d,z+h-r+r*sin(pi*i/n)) for i in range(n+1)],mat)


def arquivolta(f, x, d, z, w, h, b, out, mat, n=8):
    """A moulded frame of width b round an arched opening."""
    r = w/2
    line = [(x+r,z)]+[(x+r*cos(pi*i/n),z+h-r+r*sin(pi*i/n)) for i in range(n+1)]+[(x-r,z)]
    edge = [(x+r+b,z)]+[(x+(r+b)*cos(pi*i/n),z+h-r+(r+b)*sin(pi*i/n)) for i in range(n+1)]+[(x-r-b,z)]
    for p,q,s,t in zip(line,edge,edge[1:],line[1:]):
        f.face([(p[0],d-out,p[1]),(q[0],d-out,q[1]),(s[0],d-out,s[1]),(t[0],d-out,t[1])],mat)
        f.face([(q[0],d-out,q[1]),(q[0],d,q[1]),(s[0],d,s[1]),(s[0],d-out,s[1])],mat)
        f.face([(t[0],d-out,t[1]),(t[0],d,t[1]),(p[0],d,p[1]),(p[0],d-out,p[1])],mat)


def anillos(f, filas, mat, tapa=True, base=False):
    """Loft rings of (x, d, z) points, each counterclockwise from above."""
    n = len(filas[0])
    sides = [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    for p,q in zip(filas,filas[1:]):
        f.shape([*p,*q],sides,mat)
    if tapa:
        f.face(filas[-1],mat)
    if base:
        f.face(filas[0][::-1],mat)


def sillar(f, niveles, mat, x=0., d=0., tapa=True):
    """Square courses on top of each other: (height, half width, half depth)."""
    anillos(f,[[(x-a,d-b,z),(x+a,d-b,z),(x+a,d+b,z),(x-a,d+b,z)] for z,a,b in niveles],mat,tapa)


def torno(f, niveles, mat, n=8, fase=0., x=0., d=0., tapa=True, k=1.):
    """Round or many-sided courses: (height, radius)."""
    anillos(f,[[(x+r*cos(fase+2*pi*i/n),d+k*r*sin(fase+2*pi*i/n),z) for i in range(n)] for z,r in niveles],mat,tapa)


def cuatro_aguas(f, w, l, z, rise, teja='Teja', alero=.12):
    """A tiled hip roof, its ridge along the longer side."""
    a, b, foot = w/2+alero, l/2+alero, z-.02
    r = max(0.,a-b), max(0.,b-a)
    p, q = (-r[0],-r[1],z+rise), (r[0],r[1],z+rise)
    c = [(-a,-b,foot),(a,-b,foot),(a,b,foot),(-a,b,foot)]
    if w >= l:
        for face in ([c[0],c[1],q,p],[c[2],c[3],p,q],[c[1],c[2],q],[c[3],c[0],p]):
            f.face(face,teja)
    else:
        for face in ([c[1],c[2],q,p],[c[3],c[0],p,q],[c[0],c[1],p],[c[2],c[3],q]):
            f.face(face,teja)
    f.box(0.,0.,z-.06,2*a,2*b,.07,'Imposta')


def dos_aguas(f, w, l, z, rise, muro, teja='Teja', alero=.1):
    """A tiled saddle roof with its ridge along d, and the gables below it."""
    a, b = w/2+alero, l/2+alero
    k = rise/(w/2)
    foot = z-alero*k
    for s in (-1,1):
        face = [(s*a,-b,foot),(s*a,b,foot),(0.,b,z+rise),(0.,-b,z+rise)]
        f.face(face if s > 0 else face[::-1],teja)
        under = [(s*a,-b,foot-.05),(0.,-b,z+rise-.05),(0.,b,z+rise-.05),(s*a,b,foot-.05)]
        f.face(under if s > 0 else under[::-1],'Imposta')
        rim = [(s*a,-b,foot-.05),(s*a,b,foot-.05),(s*a,b,foot),(s*a,-b,foot)]
        f.face(rim if s > 0 else rim[::-1],'Imposta')
        for e in (-1,1):
            verge = [(s*a,e*b,foot-.05),(s*a,e*b,foot),(0.,e*b,z+rise),(0.,e*b,z+rise-.05)]
            f.face(verge if s*e > 0 else verge[::-1],'Imposta')
    f.face([(-w/2,-l/2,z-.02),(w/2,-l/2,z-.02),(0.,-l/2,z+rise-.05)],muro)
    f.face([(w/2,l/2,z-.02),(-w/2,l/2,z-.02),(0.,l/2,z+rise-.05)],muro)


# --- The monument ----------------------------------------------------------------------------

terraza, techo, aguja, corona = 1.72, 3.2, 4.22, 8.36      # heights of the terrace, the chapel roof, the pyramid and the feet
arriba = 11.34


def cristo(f, h):
    """The Sacred Heart in a long robe, welcoming with lowered arms. It looks towards -d."""
    vs, fs = [], []
    def piel(filas, tapa=True, base=False):
        n, k, m = len(filas[0]), len(vs), len(filas)
        vs.extend(f.p(float(h*x),float(h*d),float(h*z)) for r in filas for x,d,z in r)
        fs.extend((k+n*j+i,k+n*j+(i+1)%n,k+n*j+n+(i+1)%n,k+n*j+n+i) for j in range(m-1) for i in range(n))
        if tapa:
            fs.append(tuple(range(k+n*m-n,k+n*m)))
        if base:
            fs.append(tuple(range(k,k+n))[::-1])
    def ovo(x, d, z, a, b, c, n=16, m=9):
        piel([[(x+a*cos(p)*cos(2*pi*i/n),d+b*cos(p)*sin(2*pi*i/n),z+c*sin(p)) for i in range(n)] for p in (pi*((j+.5)/m-.5) for j in range(m))],True,True)
    zs, half, deep = zip(*((0.,.15,.128),(.04,.146,.122),(.15,.134,.11),(.3,.124,.1),(.45,.12,.094),(.56,.123,.09),(.66,.128,.087),(.73,.128,.08),
                           (.775,.112,.07),(.803,.078,.056),(.826,.046,.044)))
    n, robe = 60, []
    for j in range(36):
        z = .826*j/35
        a, b = np.interp(z,zs,half), np.interp(z,zs,deep)
        k = .035+.1*(1.-z/.826)**.8
        ring = []
        for i in range(n):
            t = 2*pi*i/n
            r = 1.+k*(.6*sin(8*t+.8*sin(3.6*z+t))+.4*sin(15*t+2.2*z))
            ring.append((a*r*cos(t),b*r*sin(t),z))
        robe.append(ring)
    piel(robe,True,True)
    for s in (-1,1):
        def eje(u):                                        # the arm from the shoulder to the wrist
            return .075+.355*u, -.012-.085*u*u, .758-.052*u-.018*u*u
        arm = []
        for j in range(15):
            u = j/14
            x, d, z = eje(u)
            top, low = np.interp(u,(0.,.3,1.),(.046,.036,.027)), np.interp(u,(0.,.1,.24,.5,.8,1.),(.22,.14,.085,.07,.082,.098))
            y = np.interp(u,(0.,.4,1.),(.066,.052,.046))
            ring = []
            for i in range(18):
                t = 2*pi*i/18
                q = sin(t)
                fold = 1.+.17*sin(3.1*pi*(.5+.5*q)+8.*u)*abs(cos(t))
                ring.append((s*(x+.25*(q < 0)*q*low*u),d+y*fold*np.sign(cos(t))*abs(cos(t))**.7*(1.-.3*max(0.,q)),z+(top if q > 0 else low)*q))
            arm.append(ring[::-1] if s < 0 else ring)
        piel(arm,True)
        x, d, z = eje(1.)
        way = ((-.02,.024,.026),(.012,.021,.024),(.03,.0185,.023),(.05,.0175,.029),(.072,.015,.031),(.094,.0125,.028),(.114,.0095,.02),(.128,.005,.009))
        piel([[(s*(x+u),d-.16*u+a*cos(2*pi*i/12)*s,z-.02-.22*u+b*sin(2*pi*i/12)) for i in range(12)] for u,a,b in way])
        piel([[(s*(x+.05+.03*t),d-.018-.006*t+(.0068-.003*t)*cos(2*pi*i/7)*s,z-.006+.018*t+(.0068-.003*t)*sin(2*pi*i/7)) for i in range(7)] for t in (0.,.5,1.)])
    # Head, hair and beard, the mantle across the breast and over the left arm, the heart.
    ovo(0.,-.006,.84,.028,.03,.032)
    ovo(0.,-.018,.908,.037,.043,.055)
    ovo(0.,.008,.914,.046,.046,.053)
    for s in (-1,1):
        ovo(s*.038,.003,.872,.017,.03,.046)
    ovo(0.,.03,.862,.043,.024,.052)
    ovo(0.,-.044,.868,.024,.021,.032)
    ovo(0.,-.058,.905,.0055,.006,.014,8,6)
    ovo(0.,-.049,.928,.025,.012,.007,10,6)
    def frente(x, z):
        a, b = np.interp(z,zs,half), np.interp(z,zs,deep)
        return -b*sqrt(max(.02,1.-(x/a)**2))
    for k in range(7):                                     # folds that fall from the left shoulder to the right hip and down
        line = []
        for i in range(16):
            t = i/15
            z = .79-.012*k-(.33+.05*k)*t**1.2
            x = .1-.012*k-(.215-.013*k)*t
            line.append((x,frente(x,z)-.005,z))
        piel([[(x+.0095*cos(2*pi*i/7),d+.0095*sin(2*pi*i/7)-.002,z) for i in range(7)] for x,d,z in line[::-1]],True,True)
    for k in range(4):
        line = [(-.1+.035*k,z) for z in np.linspace(.44-.03*k,.05,9)]
        piel([[(x+.0085*cos(2*pi*i/7),frente(x,z)-.006+.0085*sin(2*pi*i/7),z) for i in range(7)] for x,z in line[::-1]],True,True)
    ovo(.004,-.097,.7,.017,.014,.019,10,7)
    mesh('Sagrado Corazón • figura',vs,fs,'Estatua',True)


def santo(f, h, rng, emblema='', rodillas=False):
    """One stone figure of a group: robe, mantle, head and arms, with a cross, a staff, a banner or a book."""
    k = .72 if rodillas else 1.
    rows = [(0.,.2,.17),(.1,.18,.15),(.34,.135,.115),(.56,.115,.1),(.7,.14,.105),(.79,.12,.085),(.83,.05,.05)]
    turn = rng.uniform(0.,1.)
    anillos(f,[[(h*a*(1.+.1*sin(3*t+turn+4*z))*cos(t),h*b*sin(t)-(.08*h*(1.-z) if rodillas else 0.),h*z*k) for t in (2*pi*i/9 for i in range(9))] for z,a,b in rows],'Estatua')
    head = h*(.83*k+.075)
    f.lump(0.,-.01*h,head,.062*h,.07*h,.085*h,'Estatua',n=7,bands=4)
    for s in (-1,1):
        lift = rng.choice((-.2,-.1,.05,.24)) if emblema not in ('cruz','bandera') or s < 0 else .16
        elbow = s*.2*h, -.06*h, h*(.6*k+.4*lift)
        hand = s*rng.uniform(.1,.24)*h, -rng.uniform(.14,.2)*h, h*(.64*k+lift)
        f.tube((s*.11*h,0.,h*.75*k),elbow,.05*h,'Estatua',.045*h,n=5)
        f.tube(elbow,hand,.042*h,'Estatua',.022*h,n=5)
        if s > 0 and emblema:
            x, d, z = hand
            if emblema == 'libro':
                f.box(x-.06*h,d,z,.14*h,.05*h,.17*h,'Estatua')
                continue
            f.tube((x,d,.0),(x,d,h*(1.42 if emblema != 'báculo' else 1.16)),.016*h,'Estatua',n=5)
            if emblema == 'cruz':
                f.box(x,d,1.24*h,.34*h,.04*h,.05*h,'Estatua')
            elif emblema == 'bandera':
                f.shape([(x,d,1.38*h),(x+.2*h,d+.05*h,1.33*h),(x+.42*h,d-.02*h,1.35*h),(x+.4*h,d,1.08*h),(x+.2*h,d+.05*h,1.05*h),(x,d,1.1*h)],
                        [(0,5,4,1),(1,4,3,2),(1,4,5,0),(2,3,4,1)],'Estatua')
            else:
                torno(f.child(x,d,1.18*h),[(-.05*h,.03*h),(0.,.06*h),(.06*h,.05*h),(.09*h,.01*h)],'Estatua',7)
    if emblema == 'báculo':
        torno(f,[(head+.03*h,.07*h),(head+.12*h,.075*h),(head+.24*h,.012*h)],'Estatua',6,k=.6)


def grupo(f, rng, emblemas, h=.8):
    """A sculptured group on its rock: the tallest figure behind, the others round it, one on its knees in front."""
    sillar(f,[(0.,.86,.74),(.09,.84,.72),(.16,.72,.62),(.16,.68,.58),(.3,.62,.5)],'Estatua')
    sillar(f,[(.3,.4,.3),(.5,.34,.26)],'Estatua',0.,.18)
    santo(f.child(0.,.16,.5,rng.uniform(-10.,10.)),1.06*h,rng,emblemas[0])
    for i,(x,d,z,k) in enumerate(((-.36,.12,.3,.96),(.38,.1,.3,.98),(-.2,-.16,.3,.9),(.22,-.18,.3,.92),(-.56,-.14,.16,.94),(.56,-.16,.16,.9))):
        santo(f.child(x,d,z,-55.*x+rng.uniform(-16.,16.)),k*h,rng,emblemas[1+i%(len(emblemas)-1)])
    santo(f.child(.02,-.48,.16,rng.uniform(-20.,20.)),.86*h,rng,'',True)
    santo(f.child(-.42,-.5,.09,24.),.8*h,rng,'',True)


def monumento(rng):
    f = Frame('Monumento',*cima,0.,giro)
    sillar(f,[(-.3,4.5,4.3),(.09,4.5,4.3)],'Granito')
    sillar(f,[(.09,4.24,4.04),(.18,4.24,4.04)],'Granito')
    a, b = 3.86, 3.66                                      # the great block with the terrace on top
    sillar(f,[(.18,a+.12,b+.12),(.42,a+.12,b+.12),(.48,a,b),(terraza-.2,a,b)],'Caliza',tapa=False)
    sillar(f,[(terraza-.2,a+.04,b+.04),(terraza-.12,a+.16,b+.16),(terraza-.04,a+.16,b+.16),(terraza,a+.1,b+.1)],'Caliza clara')
    for s in (-1,1):                                       # panels between pilasters on the flanks
        g = f.child(s*a,0.,0.,90.*s)
        for i in range(5):
            x = (i-2)*1.44
            placa(g,x,-.012,.98,1.02,.72,'Granito')
            if i < 4:
                g.box(x+.72,-.03,.99,.26,.08,1.02,'Caliza clara')
    # The stairs between two blocks with groups of figures.
    w, y0, y1, n = 1.55, -b-2.75, -b+.35, 15
    for i in range(n):
        p, q, z, t = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n, terraza*i/n+.012, terraza*(i+1)/n+.012
        f.face([(-w,p,z),(w,p,z),(w,p,t),(-w,p,t)],'Losa clara')
        f.face([(-w,p,t),(w,p,t),(w,q,t),(-w,q,t)],'Granito' if i%5 == 4 else 'Losa clara')
    for s in (-1,1):
        x, y = s*(w+.98), -b-1.18
        sillar(f,[(0.,1.06,1.26),(.24,1.06,1.26),(.3,.96,1.16),(1.16,.96,1.16),(1.16,1.04,1.24),(1.24,1.1,1.3),(1.32,1.06,1.26)],'Caliza',x,y)
        placa(f,x,y-1.172,.73,1.3,.54,'Granito')
        g = f.child(x,y,1.32,-9.*s)
        grupo(g,rng,('cruz','libro','báculo','','libro') if s < 0 else ('bandera','','cruz','libro',''))
        g = f.child(s*3.02,2.86,terraza)                   # the other two stand at the back
        sillar(g,[(0.,.86,.74),(.3,.86,.74),(.36,.8,.68)],'Caliza')
        grupo(g.child(0.,0.,.36,-24.*s),rng,('bandera','báculo','','libro') if s < 0 else ('cruz','','libro','báculo'),.74)
        for q in (-1,1):                                   # parapet of the terrace
            f.box(s*(w+.2+.5*(a-w-.2)),-b+.0,terraza+.13,a-w-.2,.12,.26,'Caliza clara') if q < 0 else f.box(s*.9,b,terraza+.13,1.8,.12,.26,'Caliza clara')
        f.box(s*a,-.55,terraza+.13,.12,2*b-1.1,.26,'Caliza clara')
    # The chapel with its portal, a flat roof and the low octagon.
    a, b = 2.4, 2.3
    g = f.child(0.,.1)
    sillar(g,[(terraza,a+.1,b+.1),(terraza+.2,a+.1,b+.1),(terraza+.24,a,b),(techo-.2,a,b)],'Caliza',tapa=False)
    sillar(g,[(techo-.2,a+.03,b+.03),(techo-.12,a+.14,b+.14),(techo-.05,a+.14,b+.14),(techo,a+.08,b+.08)],'Caliza clara')
    for k in range(4):
        h = g.child(*((0.,-b),(a,0.),(0.,b),(-a,0.))[k],0.,90.*k)
        m = (a,b)[k%2]
        for s in (-1,1):
            h.box(s*(m-.2),-.04,(terraza+techo)/2,.36,.1,techo-terraza-.2,'Caliza clara')
        if k == 0:
            continue
        for i in (-1,0,1):
            vano(h,i*1.02,-.02,terraza+.42,.42,.78,vidrios[3 if i else 5])
            arquivolta(h,i*1.02,-.0,terraza+.42,.42,.78,.07,.05,'Caliza clara')
    h = g.child(0.,-b)
    h.box(0.,-.14,terraza+.66,1.62,.3,1.32,'Caliza clara')
    h.box(0.,-.15,terraza+1.36,1.8,.4,.1,'Caliza clara')
    h.shape([(-.86,-.34,terraza+1.41),(.86,-.34,terraza+1.41),(0.,-.34,terraza+1.78),(-.86,.02,terraza+1.41),(.86,.02,terraza+1.41),(0.,.02,terraza+1.78)],
            [(0,1,2),(1,4,5,2),(3,0,2,5)],'Caliza clara')
    vano(h,0.,-.3,terraza+.01,.72,1.1,'Sombra')
    arquivolta(h,0.,-.29,terraza+.01,.72,1.1,.09,.05,'Granito')
    placa(h,0.,-.305,terraza+.4,.6,.76,'Bronce')
    placa(h,0.,-.31,terraza+.9,.46,.2,vidrios[5])
    for s in (-1,1):
        vano(h,s*1.36,-.02,terraza+.42,.4,.78,vidrios[4])
        arquivolta(h,s*1.36,0.,terraza+.42,.4,.78,.07,.05,'Caliza clara')
    e = pi/8
    torno(g,[(techo,2.12),(techo+.3,2.12)],'Caliza',8,e,tapa=False)
    torno(g,[(techo+.3,2.2),(techo+.38,2.24),(techo+.44,2.16)],'Caliza clara',8,e,tapa=False)
    domo = [(techo+.44+.6*sin(t),1.2+.96*cos(t)) for t in (0.,.3,.6,.9,1.2,1.5)]
    torno(g,domo,'Caliza clara',8,e)
    for i in range(8):
        a = e+i*pi/4
        for (z,r),(y,s) in zip(domo,domo[1:]):
            g.tube((r*cos(a),r*sin(a),z+.01),(s*cos(a),s*sin(a),y+.01),.045,'Caliza',n=4)
        t = a+pi/8
        q = g.child(2.12*cos(e)*cos(t),2.12*cos(e)*sin(t),0.,degrees(t)+90.)
        placa(q,0.,-.012,techo+.16,.9,.14,vidrios[4])
    # The truncated pyramid.
    z0, z1, foot, head = aguja, corona-.5, 1.3, .9
    sillar(g,[(z0-.32,1.62,1.62),(z0-.12,1.62,1.62),(z0-.06,1.42,1.42),(z0,foot+.06,foot+.06),(z0+.02,foot,foot),(z1,head,head)],'Caliza',tapa=False)
    def lado(z):
        return foot+(head-foot)*(z-z0)/(z1-z0)
    for k in range(4):
        c, s = ((-1,-1),(1,-1),(1,1),(-1,1))[k]
        rows = []
        for z in (z0+.02,z1):                              # raised strips at the corners
            q = lado(z)+.035
            rows.append([(c*q-(.34 if c > 0 else 0.)*1.,s*q-(.34 if s > 0 else 0.),z),(c*q+(.34 if c < 0 else 0.),s*q-(.34 if s > 0 else 0.),z),
                         (c*q+(.34 if c < 0 else 0.),s*q+(.34 if s < 0 else 0.),z),(c*q-(.34 if c > 0 else 0.),s*q+(.34 if s < 0 else 0.),z)])
        anillos(g,rows,'Caliza clara',False)
    for z in (z0+.68,z1-.5):
        q = lado(z)
        sillar(g,[(z,q+.05,q+.05),(z+.09,q+.045,q+.045)],'Caliza clara')
    def cara(points, out, mat):                            # a relief that lies on the sloping front
        m, y = len(points), lambda z,o: -lado(z)-o
        vs = [(x,y(z,out),z) for x,z in points]+[(x,y(z,0.),z) for x,z in points]
        g.shape(vs,[tuple(range(m))]+[(i,m+i,m+(i+1)%m,(i+1)%m) for i in range(m)],mat)
    c = z0+1.86
    cara([(-.07,c-.9),(.07,c-.9),(.07,c+.1),(.36,c+.1),(.36,c+.24),(.07,c+.24),(.07,c+.62),(-.07,c+.62),(-.07,c+.24),(-.36,c+.24),(-.36,c+.1),(-.07,c+.1)],.05,'Caliza clara')
    cara([(-.5,z0+.16),(.5,z0+.16),(.5,z0+.58),(-.5,z0+.58)],.04,'Granito')
    sillar(g,[(z1,head+.02,head+.02),(z1+.08,head+.03,head+.03),(z1+.18,head+.2,head+.2),(z1+.27,head+.2,head+.2),(z1+.31,head+.1,head+.1)],'Caliza clara')
    sillar(g,[(z1+.31,.62,.62),(corona-.08,.6,.6),(corona-.05,.66,.66),(corona,.62,.62)],'Caliza')
    cristo(g.child(0.,0.,corona-.02),arriba-corona)
    for s in (-1,1):                                       # floodlights
        foco(f,'Monumento • pirámide',(3.4*s,-3.9,terraza+.5),150.,.3,'fff0d8',(.5*s,-.8,6.2),evening=.02)
        foco(f,'Monumento • figura',(3.*s,-4.8,6.2),170.,.25,'fdf6ff',(.2*s,0.,10.2),evening=.02)
        foco(f,'Monumento • escalinata',(1.2*s,-8.2,2.4),46.,.3,'ffd9a0',(1.6*s,-4.,1.4),evening=.1)
    foco(f,'Monumento • costado',(5.3,-.4,.9),84.,.3,'ffe9c8',(1.6,0.,4.6),evening=.02)
    foco(f,'Monumento • portal',(0.,-3.3,terraza+1.1),14.,.1,'ffcf8c')


# --- The ruins of the first monument ---------------------------------------------------------

def muñón(f, x, d, w, l, top, rng, step=.17, hilada=.13):
    """A block of masonry whose upper part is torn off along its courses."""
    nx, ny = round(w/step), round(l/step)
    us = [(i/nx-.5)*w+rng.uniform(-.03,.03)*(0 < i < nx) for i in range(nx+1)]
    vs = [(j/ny-.5)*l+rng.uniform(-.03,.03)*(0 < j < ny) for j in range(ny+1)]
    z = {(i,j): hilada*max(1,round((top((us[i]+us[i+1])/2,(vs[j]+vs[j+1])/2)+rng.gauss(0.,.09))/hilada)) for i in range(nx) for j in range(ny)}
    g = f.child(x,d,.2)
    for (i,j),h in z.items():
        a, b, p, q = us[i], us[i+1], vs[j], vs[j+1]
        g.face([(a,p,h),(b,p,h),(b,q,h),(a,q,h)],'Ruina lisa')
        for i1,j1,(e,k) in ((i,j-1,((a,p),(b,p))),(i+1,j,((b,p),(b,q))),(i,j+1,((b,q),(a,q))),(i-1,j,((a,q),(a,p)))):
            low = z.get((i1,j1),0.)
            if low < h-1e-6:
                g.face([(*e,low),(*k,low),(*k,h),(*e,h)],'Ruina')


def resto(f, h, rng, corte=.84, cabeza=False):
    """A figure of the first monument as it was left: a robe in deep folds, mostly without head and hands."""
    t0 = rng.uniform(0.,6.)
    rows = [(0.,.25,.2),(.12,.21,.17),(.34,.165,.135),(.55,.135,.11),(.7,.16,.115),(.84,.1,.075)]
    rows = [r for r in rows if r[0] < corte-.04]+[next(((corte,a,b) for z,a,b in rows if z >= corte-.04),(corte,.1,.075))]
    anillos(f,[[(h*a*(1.+.15*sin(4*t+t0+3*z))*cos(t),h*b*(1.+.12*sin(5*t+t0))*sin(t),h*(z+.045*sin(2*t+t0)*(z == corte))) for t in (2*pi*i/11 for i in range(11))]
               for z,a,b in rows],'Ruina lisa')
    if corte > .7:
        for s in (-1,1):
            f.tube((s*.11*h,0.,.74*h),(s*.21*h,-.07*h,rng.uniform(.52,.66)*h),.055*h,'Ruina lisa',.045*h,n=5)
    if cabeza:
        f.lump(0.,-.015*h,.92*h,.065*h,.07*h,.085*h,'Ruina lisa',n=7,bands=4)


def ruina(rng):
    """What the war left of the monument of 1919: the stump of its pedestal between broken groups, kept as it fell."""
    f = Frame('Ruina',*en_plaza(0.,fondo+4.2),0.,giro+4.)
    sillar(f,[(-.1,2.9,1.9),(.1,2.9,1.9),(.1,2.74,1.74),(.2,2.7,1.7)],'Granito')
    muñón(f,-.1,.25,1.9,1.36,lambda x,d: 1.86-.62*abs(x+.3)-.75*max(0.,-d-.2)-.42*max(0.,x),rng)
    muñón(f,-.1,-.66,1.2,.5,lambda x,d: .52-.3*abs(x),rng)
    for s in (-1,1):
        muñón(f,s*1.62,.2,1.3,1.06,lambda x,d: .74-.34*s*x-.3*max(0.,-d),rng)
    resto(f.child(-.42,.32,1.92,20.),1.1,rng,.42)          # the hem of the robe, all that is left of the first Christ
    for x,d,z,h,head,turn,corte in ((-1.32,-.04,.7,.92,False,20.,.84),(-1.78,.16,.56,.86,True,38.,.84),(-2.08,-.12,.4,.74,False,58.,.7),(1.28,-.02,.7,.9,False,-16.,.84),
                                    (1.7,.18,.56,.88,False,-30.,.84),(2.1,-.06,.42,.7,True,-60.,.84),(.36,-.72,.34,.74,False,-6.,.72),(-.55,-.76,.34,.66,True,14.,.84)):
        resto(f.child(x,d,.2+z-.1,turn),h,rng,corte,head)
    for i in range(46):                                    # blocks that lie where they fell
        a = rng.uniform(-.5,3.6)
        x, d = rng.uniform(1.2,2.55)*cos(a), -.2-rng.uniform(.8,1.4)*abs(sin(a))
        w = rng.uniform(.1,.27)
        g = f.child(x,d,.2,rng.uniform(0.,90.))
        t = [rng.uniform(.8,1.12)*w for _ in range(12)]
        g.shape([(-.5*t[0],-.4*t[1],0.),(.5*t[2],-.4*t[3],0.),(.5*t[4],.4*t[5],0.),(-.5*t[6],.4*t[7],0.),
                 (-.42*t[1],-.36*t[2],.6*t[8]),(.42*t[3],-.36*t[4],.6*t[9]),(.42*t[5],.36*t[6],.6*t[10]),(-.42*t[7],.36*t[0],.6*t[11])],
                [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6),(4,6,7)],'Ruina lisa')
    g = f.child(0.,-1.42,.2)                               # a plate with the story, without words
    g.shape([(-.29,-.08,0.),(.29,-.08,0.),(.29,.1,.32),(-.29,.1,.32),(-.29,.15,0.),(.29,.15,0.)],[(0,1,2,3),(1,5,2),(4,0,3)],'Caliza clara')
    for i in range(3):
        g.shape([(-.22,-.075+.05*i-.012,.03+.084*i),(.22-.08*(i == 2),-.075+.05*i-.012,.03+.084*i),(.22-.08*(i == 2),-.064+.05*i-.012,.06+.084*i),(-.22,-.064+.05*i-.012,.06+.084*i)],
                [(0,1,2,3)],'Bronce')
    posts = [(3.1*cos(t),2.1*sin(t)) for t in (pi*2*i/16 for i in range(16))]
    for (x,d),(p,q) in zip(posts,posts[1:]+posts[:1]):
        f.tube((x,d,0.),(x,d,.34),.03,'Hierro',n=5)
        f.line([(x,d,.3),((x+p)/2,(d+q)/2,.2),(p,q,.3)],.012,'Hierro',n=3)
    foco(f,'Ruina',(1.6,-3.,.3),26.,.2,'ffd49a',(0.,0.,1.),evening=.1)


# --- Planting --------------------------------------------------------------------------------

def mechón(f, x, d, z, rx, rz, family, tone, rng, n=20, k=1.):
    """A tuft of a crown: a shaded core inside loose leaves, the palest on top."""
    f.lump(x,d,z,.74*rx,.74*rx,.7*rz,'%s %d'%(family,max(0,tone-1)),rng,n=7,bands=4)
    start = rng.uniform(0.,2.*pi)
    for i in range(n):
        a, v, r = start+2.39996*i, 1.84*(i+rng.uniform(.1,.9))/n-.84, rng.uniform(.68,.94)
        u, hue = r*sqrt(max(0.,1.-v*v)), tone+round(1.5*v)+rng.choice((-1,0,0,1))
        for j in (-1,0,1):
            leaf(f,(x+rx*u*cos(a),d+rx*u*sin(a),z+rz*v*r),k*rx*rng.uniform(.24,.4),.16*k*rx,a+.8*j,rz*(.26*v+rng.uniform(-.2,.2)),
                 '%s %d'%(family,max(0,min(6,hue+(j == 0)))))


def cojín(f, x, d, z, rx, rz, family, tone, rng, n):
    """A cushion of needles: dark below, with short upright tufts on top."""
    f.lump(x,d,z,.92*rx,.92*rx,.8*rz,'%s %d'%(family,max(0,tone-2)),rng,n=8,bands=4)
    for i in range(round(.4*n)):
        a = 2*pi*(i+rng.random())/round(.4*n)
        leaf(f,(x+.84*rx*cos(a),d+.84*rx*sin(a),z+rng.uniform(-.3,.2)*rz),rx*rng.uniform(.18,.3),.065*rx,a+rng.uniform(-.7,.7),
             -rz*rng.uniform(.0,.3),'%s %d'%(family,max(0,min(6,tone-rng.choice((0,1,1,2))))))
    for i in range(n):
        a, q = 2.39996*i+rng.uniform(-.2,.2), rx*sqrt((i+.5)/n)
        h = rz*.74*sqrt(max(0.,1.-(q/rx)**2))
        for j in (-1,0,1):
            leaf(f,(x+q*cos(a),d+q*sin(a),z+h-.05*rx),rx*rng.uniform(.17,.31),.072*rx,a+1.1*j+rng.uniform(-.4,.4),rz*rng.uniform(.12,.42),
                 '%s %d'%(family,max(0,min(6,tone+round(1.9*h/rz-.8)+rng.choice((-1,0,0,1))))))


def pino(x, d, h, rng, carrasco, fine):
    """A stone pine with its flat umbrella, or an Aleppo pine: paler, taller, in loose clumps on a crooked trunk."""
    f = Frame('Troncos',x,d,suelo(x,d),rng.uniform(0.,360.))
    crown = f.child(name='Crown clusters • pinar %d'%round((d+56.)/7.))
    first = len(crown.parts.faces)
    lean, bark = rng.uniform(.04,.15)*h, 'Corteza gris' if carrasco else 'Corteza pino'
    if carrasco:
        r, family, count = h*rng.uniform(.31,.38), 'Carrasco', round(8*fine)
        way = [(0.,0.,-.1),(.5*lean,.03*h,.2*h),(.1*lean,-.02*h,.42*h),(lean,.01*h,.7*h)]
    else:
        r, family, count = h*rng.uniform(.42,.52), 'Pino', round(9*fine)
        way = [(0.,0.,-.1),(.12*lean,.02*h,.2*h),(.42*lean,.03*h,.4*h),(.8*lean,0.,.6*h)]
    for i,(a,b) in enumerate(zip(way,way[1:])):
        f.tube(a,b,h*(.04-.006*i),bark,h*(.034-.006*i),n=6)
    for i in range(count):
        a, t = 2.39996*i+rng.uniform(-.3,.3), (i+.15)/count
        if carrasco:
            q, s, z = r*(.1+.8*sqrt(t))*rng.uniform(.8,1.08), r*rng.uniform(.42,.58), h*(.92-.44*t**1.15+rng.uniform(-.05,.05))
            flat = .8
        else:
            q, s, z = .72*r*sqrt(t), r*rng.uniform(.38,.5), h*(.9-.15*t**1.3+rng.uniform(-.015,.015))
            flat = .55
        x1, y1 = lean+q*cos(a), q*sin(a)
        if i%2 == 0:
            f.tube(way[2] if carrasco and t > .5 else way[3],(x1,y1,z-.3*s),.014*h,bark,.006*h,n=4)
        cojín(crown,x1,y1,z,s,flat*s,family,rng.choice((3,3,4,4,5)),rng,round(16*fine))
    crown.finish_crown(first)


def retama(x, d, r, rng, tone=4):
    """A bush of broom in flower, or of white rockrose."""
    f = Frame('Crown clusters • matas',x,d,suelo(x,d))
    first = len(f.parts.faces)
    for i in range(3):
        a = 2.4*i+rng.random()
        mechón(f,.4*r*cos(a)*(i > 0),.4*r*sin(a)*(i > 0),r*(.5 if i else .64),.66*r,.5*r,'Seto',rng.choice((3,4,4)),rng,8,1.1)
    for i in range(26):
        a, c = 2.39996*i, rng.uniform(-.1,1.)
        q = r*1.03*sqrt(1.-c*c)
        leaf(f,(q*cos(a),q*sin(a),r*(.42+.76*c)),.22*r,.17*r,a+rng.uniform(-1.,1.),.05*r,'Flor %d'%tone)
    f.finish_crown(first)


def matas(rng):
    """Dry grass in tufts, broom, rockrose and pale outcrops in the clearings and on the open slopes."""
    f = Frame('Ground cover • hierbas')
    for i in range(5400):
        x, d = rng.uniform(-26.,28.), rng.uniform(-50.,16.)
        if not libre(x,d,.3) or suelo(x,d) < llano+.7 or not en_cuadro(x,d,0.):
            continue
        z, h = suelo(x,d), rng.uniform(.09,.22)
        tone = rng.choice((('Carrasco',4),('Carrasco',5),('Carrasco',6),('Seto',5),('Flor',4)))
        for k in range(5):
            a = 2.4*k+rng.random()
            f.face([(x+.02*cos(a+1.6),d+.02*sin(a+1.6),z-.02),(x-.02*cos(a+1.6),d-.02*sin(a+1.6),z-.02),(x+.55*h*cos(a),d+.55*h*sin(a),z+h*rng.uniform(.7,1.2))],'%s %d'%tone)
    zonas = [(30,4.,17.,-4.,14.),(38,-25.,-5.,-26.,12.),(18,-26.,-13.,-13.,7.),(60,-24.,28.,-48.,12.)]
    for count,x0,x1,d0,d1 in zonas:
        placed = tries = 0
        while placed < count and tries < 4000:
            tries += 1
            x, d, r = rng.uniform(x0,x1), rng.uniform(d0,d1), rng.uniform(.24,.5)
            if not libre(x,d,.8) or suelo(x,d) < llano+.7 or not en_cuadro(x,d,0.) or hypot(x-7.2,d+2.1) < 2.8 or any(hypot(x-a,d-b) < .24*h for a,b,h in pinar):
                continue
            for i in range(rng.choice((1,1,2,3))):         # they grow in company
                u, v = x+i*r*1.5*cos(9.*r+2.*i), d+i*r*1.5*sin(9.*r+2.*i)
                if libre(u,v,.8) and en_cuadro(u,v,0.):
                    retama(u,v,r*(1.-.2*i),rng,rng.choice((4,4,4,3,6)))
            placed += 1
    g = Frame('Rocas')
    for i in range(260):
        x, d, r = rng.uniform(-25.,28.), rng.uniform(-50.,14.), rng.uniform(.1,.36)
        if libre(x,d,.7) and suelo(x,d) > llano+.7 and en_cuadro(x,d,0.):
            g.lump(x,d,suelo(x,d)+.05*r,r,.75*r,.5*r,'Roca',rng,n=6,bands=3)


def olivar(rng):
    """Olive trees in rows on the field at the foot of the hill, before the motorway."""
    c, s = cos(.3), sin(.3)
    for i in range(-14,15):
        for j in range(-14,15):
            x, d = -23.+1.7*(i*c-j*s)+rng.uniform(-.16,.16), 18.+1.7*(i*s+j*c)+rng.uniform(-.16,.16)
            z = max(suelo(x,d),ciudad.base(d)) if d > 18. else suelo(x,d)
            u, top = lens.see(x,d,z)
            if not (-24.6 < u < -12.4 and .612 < top < .69) or not libre(x,d,.8) or any(hypot(x-a,d-b) < .62*h for a,b,h in pinar):
                continue
            r = rng.uniform(.42,.58)
            f = Frame('Troncos',x,d,z,rng.uniform(0.,360.))
            f.tube((0.,0.,-.1),(.06,.03,.62*r),.1*r+.03,'Corteza gris',.07*r+.02,n=5)
            crown = f.child(name='Crown clusters • olivar')
            first = len(crown.parts.faces)
            for k in range(3):
                a = 2.1*k+rng.random()
                mechón(crown,.42*r*cos(a),.42*r*sin(a),r*(1.16+.12*(k == 0)),.7*r,.58*r,'Olivo',rng.choice((2,3,3,4)),rng,8,1.15)
            crown.finish_crown(first)


def ciprés(name, x, d, h, rng, z=None):
    f = Frame('Troncos',x,d,suelo(x,d) if z is None else z)
    f.tube((0.,0.,-.06),(0.,0.,.3*h),.024*h,'Corteza gris',.016*h,n=5)
    crown = f.child(name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    for i in range(11):
        t = (i+.5)/11
        s = h*(.105*sin(pi*min(1.,.2+.8*t))**.75+.012)
        mechón(crown,.02*h*cos(2.4*i),.02*h*sin(2.4*i),h*(.1+.88*t),s,.085*h,'Ciprés',rng.choice((1,2,2,3)),rng,12,1.05)
    crown.finish_crown(first)


# --- People ----------------------------------------------------------------------------------

ropa = 'Blanco','Blanco','Azul','Rojo','Amarillo','Verde','Celeste','Rosa','Lila','Marino','Naranja','Beige','Gris'


def persona(f, rng, h=.4, monja=False):
    h *= rng.uniform(.9,1.08)
    coat, legs, skin = rng.choice(ropa), rng.choice(('Marino','Marino','Gris oscuro','Beige','Sombra','Azul')), rng.choice(('Piel','Piel','Piel oscura'))
    if monja:
        f.tube((0.,0.,0.),(0.,0.,.8*h),.16*h,'Hábito',.09*h,n=7)
        f.tube((0.,0.,.4*h),(0.,0.,.83*h),.15*h,'Blanco',.07*h,n=7)
        f.lump(0.,-.015*h,.9*h,.06*h,.06*h,.075*h,'Piel',n=6)
        f.tube((0.,.045*h,.66*h),(0.,.03*h,.99*h),.1*h,'Negro',.055*h,n=6)
        return
    step = rng.uniform(.02,.1)*h
    if rng.random() < .22:
        f.tube((0.,0.,.2*h),(0.,0.,.5*h),.15*h,coat,.08*h,n=6)
        legs = skin
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.032*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,coat,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6)
    f.lump(0.,.018*h,.935*h,.072*h,.072*h,.07*h,rng.choice(('Pelo','Pelo','Pelo','Pelo claro','Gris','Beige')),n=6)


def gente(name, spots, rng, h=.4, z=None):
    """Couples and small groups around (x, d, how many)."""
    f = Frame('Gente • '+name)
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        for i in range(count):
            r = (i-(count-1)*.5)*.62*h
            u, v = x+r*cos(a)+rng.uniform(-.1,.1)*h, d+r*sin(a)+rng.uniform(-.1,.1)*h
            persona(f.child(u,v,suelo(u,v)+.05 if z is None else z,rng.uniform(0.,360.)),rng,h if i < 2 or rng.random() < .5 else .68*h)


# --- The forecourt ---------------------------------------------------------------------------

def farola(f, h=1.3, watts=0., brazos=1):
    f.tube((0.,0.,0.),(0.,0.,.14),.05,'Hierro',.035,n=6)
    f.tube((0.,0.,.14),(0.,0.,h),.022,'Hierro',.016,n=5)
    for s in (0,) if brazos == 1 else (-1,1):
        x = .2*s
        if s:
            f.line([(0.,0.,h-.1),(.12*s,0.,h+.02),(x,0.,h)],.012,'Hierro',n=4)
        f.tube((x,0.,h),(x,0.,h+.14),.042,'Farol',.065,n=6)
        f.tube((x,0.,h+.14),(x,0.,h+.21),.08,'Hierro',.015,n=6)
    if watts:
        f.light('Farola',(0.,-.18,h-.08),watts,.08,'ffc583')


def faroles():
    """Lanterns along the paths, the road and the lane to the convent."""
    for line,side,at,watts in ((senda,.95,(.16,.44,.74),15.),(ladera,-.8,(.13,.36,.58,.8),13.),(bajada,.85,(.14,.42,.72),15.),(subida,-1.35,(.3,.47,.64,.84),16.),(camino,.95,(.34,.8),12.)):
        for t in at:
            p = line[round(t*(len(line)-1))]
            x, d = al_lado(p,side)
            farola(Frame('Faroles',x,d,suelo(x,d)-.04,degrees(p[2])+(180. if side < 0. else 0.)),1.25,watts)
    g = Frame('Faroles',*cima,.04,giro)
    for x,d,t in ((11.55,-17.6,-90.),(11.55,-11.6,-90.),(-4.6,-26.2,0.),(4.6,-26.2,0.)):
        farola(g.child(x,d,0.,t),1.3,15.)


def banco(f, k=.7):
    """A slatted park bench, seen from its front."""
    for i in range(3):
        f.box(0.,k*(-.09+.085*i),k*.24,k*.98,k*.065,k*.03,'Madera')
    for i in range(2):
        f.box(0.,k*.13,k*(.36+.1*i),k*.98,k*.025,k*.075,'Madera')
    for s in (-1,1):
        f.box(s*k*.38,k*.01,k*.12,k*.04,k*.24,k*.23,'Hierro')


def seto(f, points, w, h, rng):
    """A clipped hedge along local points."""
    first = len(f.parts.faces)
    for a,b in zip(points,points[1:]):
        l = hypot(b[0]-a[0],b[1]-a[1])
        n = max(1,round(l/.34))
        for i in range(n):
            t = (i+.5)/n
            x, d = a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])
            f.lump(x,d,.5*h,.6*w+.05,.6*w+.05,.56*h,'Seto %d'%rng.choice((1,2,2,3)),rng,n=6)
            for j in range(9):
                u = rng.uniform(0.,2*pi)
                leaf(f,(x+.5*w*cos(u),d+.5*w*sin(u),h*rng.uniform(.5,1.)),.12,.07,u,.03,'Seto %d'%rng.choice((2,3,4,5)))
    f.finish_crown(first)


def parterre(f, x, d, w, l, rng, tone):
    """A bed of lawn and roses inside a low hedge."""
    f.child(name='Parterres').box(x,d,.09,w,l,.1,'Losa clara')
    f.child(name='Parterres').box(x,d,.13,w-.24,l-.24,.06,'Césped')
    g = f.child(x,d,.14,name='Crown clusters • setos')
    a, b = w/2-.26, l/2-.26
    seto(g,[(-a,-b),(a,-b),(a,b),(-a,b),(-a,-b)],.2,.2,rng)
    first = len(g.parts.faces)
    for i in range(round(26*w*l/3.)):
        u, v = rng.uniform(-a+.24,a-.24), rng.uniform(-b+.24,b-.24)
        if abs(v)%1.7 < .8:
            for j in range(4):
                t = rng.uniform(0.,2*pi)
                leaf(g,(u+.06*cos(t),v+.06*sin(t),.05+.05*j),.12,.09,t,.05,'Seto 3' if j < 2 else 'Flor %d'%tone)
    g.finish_crown(first)


def explanada(rng):
    surface('Césped','7f9a4a',.94,texture=('66823c',(3.,3.,3.),.03))
    f = Frame('Explanada',*cima,0.,giro)
    far, n = 5.6, 16
    apse = [(ancho*cos(t),fondo+ancho*.9*sin(t)) for t in (pi+pi*i/n for i in range(n+1))]
    rim = [(ancho,far)]+[(-ancho,far)]+apse
    f.face([(x,d,.05) for x,d in rim],'Losa')
    for a,b in zip(rim,rim[1:]+rim[:1]):
        f.face([(*a,.05),(*a,-.5),(*b,-.5),(*b,.05)],'Granito')
    g = f.child(name='Explanada • pasillo')
    for x,w,mat in ((0.,3.2,'Losa clara'),(-1.72,.18,'Losa rosa'),(1.72,.18,'Losa rosa')):
        g.face([(x-w/2,fondo+.8,.062),(x+w/2,fondo+.8,.062),(x+w/2,-6.6,.062),(x-w/2,-6.6,.062)],mat)
    for i in range(9):
        d = -8.2-2.2*i
        g.face([(-1.62,d,.07),(1.62,d,.07),(1.62,d+.16,.07),(-1.62,d+.16,.07)],'Losa rosa')
    for i,d in enumerate((-10.7,-15.3,-19.9)):
        for s in (-1,1):
            parterre(f,s*3.35,d,2.3,4.,rng,(0,3,4)[i])
    # The parapet along the slope, with the view over the plain, and the lamps.
    for i in range(15):
        d = -26.+2.1*i
        if d < 5.:
            f.box(-ancho+.1,d+1.05,.22,.16,1.9,.34,'Losa clara')
            f.box(-ancho+.1,d,.26,.26,.26,.46,'Granito')
    for i,d in enumerate((-22.4,-17.6,-13.,-8.4)):
        for s in (-1,1):
            farola(f.child(s*1.98,d,.06),1.3,9. if (i+s)%2 else 0.,2)
    for d in (-24.,-17.6,-13.,-8.4,-1.,3.):
        banco(f.child(-ancho+.55,d+.9,.05,90.))
    gente('explanada',[(*en_plaza(x,d),k) for x,d,k in (
        (-.6,-9.2,4),(.9,-8.2,3),(-1.3,-12.6,2),(1.3,-14.6,2),(.3,-20.4,3),(-1.2,-20.4,2),(-3.4,-7.6,4),(3.6,-8.,3),
        (-4.6,-5.6,2),(4.7,-6.,3),(-4.7,-12.,2),(-4.75,-15.6,2),(-4.8,-3.,3),(-4.7,1.6,2),(4.9,-1.,2),(-2.4,-24.4,3),(2.6,-24.8,4),(.3,-28.6,3),(-2.8,-28.8,2),
        (4.6,-17.6,2),(4.7,-22.6,3),(0.,-7.4,3))],rng,z=.06)
    h = Frame('Gente • escalinata',*cima,0.,giro)
    for i in range(16):                                    # on the stairs, the terrace and at the door
        t = rng.random()
        persona(h.child(rng.uniform(-1.3,1.3),-6.41+3.1*t,terraza*(int(15*t)+1)/15+.02,rng.uniform(0.,360.)),rng)
    for x,d in ((-2.,-3.2),(-2.7,-3.1),(2.3,-3.15),(2.9,-3.2),(.5,-2.95),(-.6,-3.05),(3.4,-.6),(3.3,.6),(-3.4,-.8),(-3.3,.9),(1.4,-3.1)):
        persona(h.child(x,d,terraza+.01,rng.uniform(0.,360.)),rng)
    for i in range(6):                                     # nuns beside the stairs
        persona(h.child(-3.2+.36*(i%3)+rng.uniform(-.05,.05),-7.1-.4*(i//3),.06,150.+rng.uniform(-30.,30.)),rng,.4,True)
    # A pilgrimage on its way up the walk: the cross in front, a banner, two long files.
    persona(h.child(0.,-11.,.075,180.),rng,.42)
    h.tube((.06,-10.9,.2),(.06,-10.9,.95),.012,'Bronce',n=4)
    h.box(.06,-10.9,.82,.2,.02,.02,'Bronce')
    for d,cloth,rim in ((-12.,'Blanco','Amarillo'),(-15.8,'Celeste','Blanco')):
        persona(h.child(-.05,d,.075,180.),rng,.42)
        h.tube((.05,d+.1,.2),(.05,d+.1,1.02),.012,'Madera',n=4)
        h.box(.05,d+.1,.98,.44,.02,.02,'Madera')
        h.face([(-.15,d+.08,.96),(-.15,d+.08,.58),(.05,d+.08,.5),(.25,d+.08,.58),(.25,d+.08,.96)],cloth)
        h.face([(-.03,d+.07,.86),(-.03,d+.07,.66),(.13,d+.07,.66),(.13,d+.07,.86)],rim)
    for i in range(13):
        for s in (-1,1):
            if rng.random() < .93:
                persona(h.child(s*(.52+rng.uniform(-.07,.07)),-11.5-.58*i+rng.uniform(-.1,.1),.075,180.+rng.uniform(-16.,16.)),rng,.4 if rng.random() < .85 else .28)


def mástiles():
    f = Frame('Mástiles',*cima,0.,giro)
    for s,palette,upright in ((-1,('c8332b','efbf42','efbf42','c8332b'),False),(1,('efc84a','f7f3ea'),True)):
        x, d = 4.9*s, -6.9
        f.tube((x,d,0.),(x,d,3.7),.035,'Aluminio',.022,n=6)
        f.lump(x,d,3.74,.05,.05,.05,'Bronce',n=6)
        u, v = en_plaza(x,d)
        tricolour('Bandera '+('del Vaticano' if upright else 'de España'),u,v,3.62,1.15,palette,radians(-14.),vertical=upright)


# --- Vehicles --------------------------------------------------------------------------------

def coche(f, l, tono, furgón=False):
    """A small car, its nose towards +x."""
    f.box(0.,0.,.155*l,l,.42*l,.13*l,tono)
    top = .42*l if furgón else .36*l
    a, b, c, e = (-.48,.3,-.46,.18) if furgón else (-.4,.26,-.28,.1)
    low = [(a*l,-.2*l),(b*l,-.2*l),(b*l,.2*l),(a*l,.2*l)]
    up = [(c*l,-.165*l),(e*l,-.165*l),(e*l,.165*l),(c*l,.165*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*l),(*low[j],.22*l),(*up[j],top),(*up[i],top)],tono if furgón and i != 1 else 'Luna')
    f.box((c+e)*.5*l,0.,top+.008*l,(e-c)*l+.02*l,.35*l,.025*l,tono)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*l,s*.16*l,.085*l),(u*l,s*.216*l,.085*l),.085*l,'Goma',n=8)
    for s in (-1,1):
        f.box(.5*l,s*.14*l,.17*l,.02*l,.09*l,.06*l,'Farol')
        f.box(-.5*l,s*.15*l,.18*l,.02*l,.08*l,.05*l,'Piloto')


def autocar(f, l, tono, franja='Blanco'):
    """A coach for pilgrims, its nose towards +x: a high body, a raked windscreen, a coloured sweep on its flank."""
    w, h = .105*l, .3*l
    side = [(-.5*l,.05*l),(.485*l,.05*l),(.5*l,.1*l),(.47*l,h-.02*l),(.44*l,h),(-.48*l,h),(-.5*l,h-.03*l)]
    n = len(side)
    f.shape([(x,s*w,z) for s in (-1,1) for x,z in side],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],tono)
    for s in (-1,1):
        g = f.child(0.,s*w,0.,0. if s < 0 else 180.)
        k = -s
        g.face([(-.47*l,-.006,.165*l),(.475*l*1. if s < 0 else .47*l,-.006,.165*l),(.455*l if s < 0 else .47*l,-.006,.268*l),(-.47*l if s < 0 else -.455*l,-.006,.268*l)],'Luna')
        for i in range(8):
            placa(g,(i-3.5)*.115*l,-.009,.2165*l,.007*l,.103*l,tono)
        g.face([(-.47*l,-.008,.07*l),(.3*l,-.008,.07*l),(-.05*l,-.008,.15*l),(-.47*l,-.008,.15*l)],franja)
        placa(g,k*.4*l,-.012,.155*l,.055*l,.2*l,'Luna')
        for u in (-.3,.31):
            g.tube((u*l*k,-.012,.045*l),(u*l*k,.05*l,.045*l),.045*l,'Goma',n=10)
            g.tube((u*l*k,-.016,.045*l),(u*l*k,-.01,.045*l),.022*l,'Gris',n=8)
    f.face([(.499*l,-.9*w,.13*l),(.499*l,.9*w,.13*l),(.477*l,.9*w,.265*l),(.477*l,-.9*w,.265*l)],'Luna')
    f.box(-.12*l,0.,h+.012*l,.2*l,1.3*w,.03*l,'Gris')
    for s in (-1,1):
        f.box(.496*l,s*.7*w,.085*l,.012*l,.03*l,.02*l,'Farol')
        f.box(-.5*l,s*.75*w,.1*l,.01*l,.025*l,.03*l,'Piloto')
        f.beam((.46*l,s*w,.27*l),(.51*l,s*1.25*w,.23*l),.012*l,.02*l,'Negro')


tintas = 'Blanco','Blanco','Gris','Gris oscuro','Rojo','Azul','Marino','Negro','Beige','Celeste'


def cinta(name, line, w, mat, lift=.035, o=0.):
    """A ribbon over the ground along a sampled line."""
    f = Frame(name)
    fine = [q for a,b in zip(line,line[1:]) for q in (a,((a[0]+b[0])/2,(a[1]+b[1])/2,atan2(sin(a[2])+sin(b[2]),cos(a[2])+cos(b[2]))))]+[line[-1]]
    n = 4 if w > .5 else 1
    edges = [[al_lado(p,o+(k/n-.5)*w) for k in range(n+1)] for p in fine]
    for a,b in zip(edges,edges[1:]):
        for i in range(n):
            f.face([(*q,suelo(*q)+lift) for q in (a[i+1],b[i+1],b[i],a[i])],mat)
        if w > .5:                                         # the ground gives way below, so the sides reach down to it
            for p,q in ((a[0],b[0]),(b[n],a[n])):
                f.face([(*p,suelo(*p)+lift),(*p,suelo(*p)-.12),(*q,suelo(*q)-.12),(*q,suelo(*q)+lift)],mat)


def aparcamiento(rng):
    """The car park beside the forecourt, where the coaches wait, the road up the hill and the lane to the convent."""
    f = Frame('Aparcamiento',*cima,.004,giro)      # above the end of the road that leads to it
    x0, x1, d0, d1 = ancho+.06, 11.4, -19.4, -5.7
    f.face([(x0,d0,.035),(x1,d0,.035),(x1,d1,.035),(x0,d1,.035)],'Asfalto')
    for a,b in (((x1,d0),(x1,d1)),((x1,d1),(x0,d1)),((x0+2.6,d0),(x1,d0))):
        l = hypot(b[0]-a[0],b[1]-a[1])
        f.child(*a,0.,degrees(atan2(b[1]-a[1],b[0]-a[0]))).box(l/2,0.,.03,l,.12,.16,'Granito')
    for i in range(6):                                     # bays for coaches, at a slant
        d = -18.4+2.1*i
        f.face([(x0+.3,d,.045),(x0+3.1,d+1.1,.045),(x0+3.1,d+1.15,.045),(x0+.3,d+.05,.045)],'Blanco')
    for i,(tono,franja) in enumerate((('Blanco','Azul'),('Rojo','Blanco'),('Blanco','Verde'),('Celeste','Blanco'),('Blanco','Naranja'))):
        autocar(f.child(x0+1.72,-16.85+2.1*i,.045,21.4+180.),2.7,tono,franja)
    for i in range(13):
        d = -18.9+1.02*i
        f.face([(x1-1.25,d,.045),(x1-.15,d,.045),(x1-.15,d+.04,.045),(x1-1.25,d+.04,.045)],'Blanco')
        if i%5 != 2 and i < 12:
            coche(f.child(x1-.7,d+.5,.045,rng.choice((0.,180.))),.92,rng.choice(tintas),i%5 == 4)
    gente('viajeros',[(*en_plaza(x,d),k) for x,d,k in ((x0-.5,-15.7,4),(x0-.45,-11.4,5),(x0-.6,-9.2,3),(x0+3.9,-13.,2),(x0+3.7,-8.,3))],rng,z=.07)
    cinta('Subida',subida,2.1,'Asfalto')
    for r in (-.94,.94):
        cinta('Subida • líneas',subida,.04,'Blanco',.047,r)
    for i in range(0,len(subida)-2,4):
        cinta('Subida • líneas',subida[i:i+3],.04,'Blanco',.047)
    cinta('Subida',camino,1.4,'Albero')
    g = Frame('Coches de la subida')
    for t,side,kind in ((.16,1,'coche'),(.34,-1,'autocar'),(.56,1,'coche'),(.7,-1,'coche')):
        p = subida[round(t*(len(subida)-1))]
        x, d = al_lado(p,-.5*side)
        h = g.child(x,d,suelo(x,d)+.05,degrees(p[2])+(0. if side < 0 else 180.))
        autocar(h,2.7,'Blanco','Rojo') if kind == 'autocar' else coche(h,.92,rng.choice(tintas))


def merendero(x, d, turn, rng, guests=3):
    """A picnic table of planks with its two benches."""
    f = Frame('Merenderos',x,d,suelo(x,d)+.02,turn)
    k = .72
    for i in range(5):
        f.box(0.,k*(-.24+.12*i),k*.42,k*1.3,k*.1,k*.035,'Tablas')
    for s in (-1,1):
        f.box(0.,s*k*.5,k*.25,k*1.3,k*.16,k*.035,'Tablas')
        for q in (-1,1):
            f.beam((s*k*.45,q*k*.46,-.04),(s*k*.45,q*k*.16,k*.41),.04,.04,'Madera')
    for i,(u,v) in enumerate(((-.34,-.5),(.3,.5),(-.1,.5),(.38,-.5))[:guests]):
        g, coat = f.child(k*u,k*v,k*.27,0. if v > 0 else 180.), rng.choice(ropa)
        g.tube((0.,0.,0.),(0.,0.,k*.26),k*.09,coat,k*.08,n=6)
        for s in (-1,1):
            g.line([(s*k*.05,0.,k*.03),(s*k*.06,-k*.18,k*.04),(s*k*.06,-k*.2,-k*.22)],k*.035,'Marino',n=4)
        g.lump(0.,0.,k*.34,k*.055,k*.06,k*.07,'Piel',n=6)
        g.lump(0.,k*.015,k*.37,k*.062,k*.062,k*.055,rng.choice(('Pelo','Pelo claro','Pelo')),n=6)
    f.box(-.07,0.,k*.47,.15,.1,.07,rng.choice(('Rojo','Azul','Beige')))


# --- The convent -----------------------------------------------------------------------------

def carmelitas(rng):
    """The convent of the Discalced Carmelites: wings round a cloister, a church with a bell gable, a walled garden."""
    x, d, turn = convento
    f = Frame('Convento',x,d,.04,turn)
    def ala(x, d, w, l, h, floors, seed, turn=0.):
        g = f.child(x,d,0.,turn)
        draw = Random(seed)
        g.box(0.,0.,h/2-.1,w,l,h+.2,'Revoco')
        g.box(0.,0.,.1,w+.05,l+.05,.26,'Granito')
        cuatro_aguas(g,w,l,h+.03,.26*min(w,l),alero=.13)
        for k in range(4):
            q = g.child(*((0.,-l/2),(w/2,0.),(0.,l/2),(-w/2,0.))[k],0.,90.*k)
            m = (w,l)[k%2]
            n = max(1,round(m/.72))
            for i in range(n):
                for j in range(floors):
                    z = h*(j+.56)/floors
                    placa(q,(i+.5)*m/n-m/2,-.012,z,.3,.42,'Imposta')
                    placa(q,(i+.5)*m/n-m/2,-.018,z,.2,.32,vidrio(draw))
            for s in (-1,1):                               # brick quoins
                q.box(s*(m/2-.07),-.005,h/2,.17,.05,h-.04,'Ladrillo')
    ala(-.2,-2.7,6.,1.5,1.45,2,1)
    ala(-2.6,.2,1.5,4.4,1.45,2,2)
    ala(.2,2.9,7.,1.5,1.45,2,3)
    # The church, its front to the south beside the entrance.
    g = f.child(3.5,-1.3)
    w, l, h = 2., 5.2, 2.1
    g.box(0.,0.,h/2-.1,w,l,h+.2,'Ladrillo')
    dos_aguas(g,w,l,h,.62,'Ladrillo')
    for s in (-1,1):
        q = g.child(s*w/2,0.,0.,90.*s)
        for i in range(4):
            vano(q,(i-1.5)*1.16,-.015,1.05,.3,.62,vidrios[4])
            arquivolta(q,(i-1.5)*1.16,0.,1.05,.3,.62,.06,.04,'Imposta')
            q.box((i-1.5)*1.16+.58,-.06,.8,.18,.14,1.6,'Ladrillo')
    q = g.child(0.,-l/2)
    q.prism([(-1.04,-.1),(1.04,-.1),(1.04,h+.12),(.62,h+.5),(.62,h+1.02),(0.,h+1.42),(-.62,h+1.02),(-.62,h+.5),(-1.04,h+.12)],-.16,.2,'Ladrillo')
    q.box(0.,-.12,h+.06,2.18,.2,.07,'Imposta')
    vano(q,0.,-.175,.02,.62,1.02,'Madera')
    arquivolta(q,0.,-.16,.02,.62,1.02,.1,.05,'Imposta')
    vano(q,0.,-.175,h-.62,.3,.46,vidrios[5])
    for s in (-1,1):                                       # two bells under a cross
        vano(q,s*.27,-.175,h+.46,.3,.48,'Sombra')
        vano(q,s*.27,.055,h+.46,.3,.48,'Sombra')
        q.tube((s*.27,-.19,h+.56),(s*.27,-.19,h+.76),.1,'Bronce',.05,n=8)
    q.box(0.,-.06,h+1.62,.04,.04,.42,'Hierro')
    q.box(0.,-.06,h+1.68,.22,.05,.04,'Hierro')
    # The garden wall.
    way = [(-6.2,-4.),(-6.2,5.2),(5.6,5.2),(5.6,1.6)]
    for i,(a,b) in enumerate(list(zip(way,way[1:]))+[((-6.2,-4.),(-3.4,-4.))]):
        l = hypot(b[0]-a[0],b[1]-a[1])
        g = f.child(*a,0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
        g.box(l/2,0.,.34,l,.14,.8,'Cal')
        g.box(l/2,0.,.77+.006*(i%2),l+.05,.22,.06,'Teja')
    for u,v,h in ((-4.9,-2.6,2.7),(-5.2,.4,2.4),(-4.8,3.4,2.6),(-.3,.4,2.2),(.6,.9,1.9)):
        ciprés('cipreses',*[(x+u*cos(radians(turn))-v*sin(radians(turn)),d+u*sin(radians(turn))+v*cos(radians(turn)))[i] for i in (0,1)],h,rng,.03)
    f.light('Convento',(3.5,-4.6,1.5),16.,.12,'ffc583')


# --- The plain: motorway, railway, air base --------------------------------------------------

group('15  •  Getafe')
ciudad = bd.City('Getafe',62,near=18.,far=108.,top=horizonte,level=llano-.04,turn=.24,shrink=.36,cell=(7.4,6.2),storey=.38,pitch=.3,
                 street=.44,haze=(.03,.46),start=5.)


def vista(*points):
    """A line over the plain that shows as (u, top) points in the frame, sampled as (x, d, heading)."""
    return curva([ciudad.spot(u,top) for u,top in points],1.)


autovía = vista((-27.,.584),(-18.,.577),(-9.,.566),(-3.6,.553),(1.6,.534),(5.4,.513),(8.4,.492),(11.,.472),(12.8,.456),(13.8,.443))
vía = vista((-27.,.563),(-18.,.557),(-9.,.547),(-3.6,.534),(1.6,.515),(5.2,.495),(8.,.476),(10.2,.46),(11.6,.447),(12.2,.438))
pista = -29., -3.3, .531, .477            # the airfield: left and right edge (u), its front and its back (top)


def lejos(tone, **look):
    """A colour of the plain that fades with its distance."""
    return bd._matter(tone,ciudad.haze,ciudad.sky,**look).name


def tira(f, line, r0, r1, mat, lift):
    """A strip along a line of the plain, between two offsets that shrink with the distance."""
    for p,q in zip(line,line[1:]):
        a, b = ciudad.size(p[1]), ciudad.size(q[1])
        u, v, s, t = al_lado(p,r1*a), al_lado(q,r1*b), al_lado(q,r0*b), al_lado(p,r0*a)
        f.face([(*w,ciudad.ground(*w)+lift) for w in (u,v,s,t)],mat)


def autopista(rng):
    """The A-4 to Madrid: two carriageways, a barrier, lamps and traffic."""
    f = Frame('A-4')
    asphalt, line, grey = lejos('77757c',shade=.9), lejos('f4efe2'), lejos('b9b3a6')
    tira(f,autovía,-3.7,3.7,lejos('9aa05e'),.05)
    for s in (-1,1):
        tira(f,autovía,s*1.75-1.4,s*1.75+1.4,asphalt,.1)
        for r in (.42,3.02):
            tira(f,autovía,s*r-.03,s*r+.03,line,.115)
        for r in (1.28,2.16):
            for i in range(0,len(autovía)-1,2):
                tira(f,autovía[i:i+2],s*r-.025,s*r+.025,line,.115)
    for p,q in zip(autovía,autovía[1:]):
        a, b = ciudad.size(p[1]), ciudad.size(q[1])
        z, y = ciudad.ground(p[0],p[1]), ciudad.ground(q[0],q[1])
        f.face([(p[0],p[1]-.05*a,z+.1),(q[0],q[1]-.05*b,y+.1),(q[0],q[1]-.05*b,y+.1+.18*b),(p[0],p[1]-.05*a,z+.1+.18*a)],grey)
        f.face([(p[0],p[1]-.05*a,z+.1+.18*a),(q[0],q[1]-.05*b,y+.1+.18*b),(q[0],q[1]+.05*b,y+.1+.18*b),(p[0],p[1]+.05*a,z+.1+.18*a)],grey)
    lights, spark = city_parts(), bd._spark('ffcf8a',5.,ciudad.haze,ciudad.sky)
    for i,p in enumerate(autovía[::4]):
        k, z = ciudad.size(p[1]), ciudad.ground(p[0],p[1])
        lights.vertical(p[0],p[1],z,z+1.9*k,.03*k,'Aluminio',n=4)
        for s in (-1,1):
            x, d = al_lado(p,s*.55*k)
            lights.tube((p[0],p[1],z+1.86*k),(x,d,z+1.96*k),.022*k,'Aluminio',n=3)
            lights.block(x,d,z+1.95*k,.18*k,.14*k,.05*k,spark)
    ob = lights.draw('A-4 • farolas',0.,0.,0.)
    ob.rotation_euler.z = 0.
    ob.data.transform(bd._to_world)
    body, glass = [lejos(t) for t in ('f3efe6','d9dadb','c4c6c8','7d8288','b8433a','3d6ea6','2f3a4c','ddd0b4','e0a040')], lejos('39434e')
    front, back = bd._spark('fff0c8',7.,ciudad.haze,ciudad.sky).name, bd._spark('ff4a36',5.,ciudad.haze,ciudad.sky).name
    for s in (-1,1):                                       # traffic keeps to the right
        for r in (.86,1.72,2.6):
            t = rng.uniform(0.,3.)
            while t < len(autovía)-2:
                p = autovía[int(t)]
                k = ciudad.size(p[1])
                x, d = al_lado(p,s*r*k)
                g = f.child(x,d,ciudad.ground(x,d)+.12,degrees(p[2])+(0. if s > 0 else 180.),name='Tráfico')
                heavy = r > 2.5 and rng.random() < .3
                l, tone = (2.5 if heavy else 1.05)*k, rng.choice(body)
                if heavy:
                    cab = rng.choice(body)
                    g.box(-.08*l,0.,.19*l,.8*l,.17*l,.23*l,rng.choice(body[1:2]+body[4:6]+body[7:]))
                    g.box(.42*l,0.,.145*l,.13*l,.16*l,.19*l,cab)
                    g.box(.487*l,0.,.17*l,.012*l,.14*l,.08*l,glass)
                    g.box(0.,0.,.045*l,.94*l,.13*l,.05*l,glass)
                    h, w = .1*l, .06*l
                else:
                    g.box(0.,0.,.16*l,l,.42*l,.17*l,tone)
                    g.box(-.05*l,0.,.3*l,.52*l,.37*l,.14*l,glass)
                    g.box(-.06*l,0.,.375*l,.42*l,.34*l,.02*l,tone)
                    h, w = .17*l, .14*l
                for e in (-1,1):
                    g.box(.5*l,e*w,h,.02*l,.1*l if not heavy else .03*l,.06*l if not heavy else .02*l,front)
                    g.box(-.5*l,e*w,h,.02*l,.1*l if not heavy else .03*l,.06*l if not heavy else .02*l,back)
                t += rng.uniform(1.3,5.2)+(2.4*k if heavy else 0.)


def ferrocarril(rng):
    """The line from Atocha to Aranjuez with a white and red suburban train."""
    f = Frame('Ferrocarril')
    tira(f,vía,-1.7,1.7,lejos('a79b82'),.16)
    for s in (-1,1):
        tira(f,vía,s*.72-.34,s*.72+.34,lejos('8d8076'),.2)
        for r in (-.17,.17):
            tira(f,vía,s*.72+r-.025,s*.72+r+.025,lejos('d9d6d0'),.225)
    pole = lejos('8f9498')
    for p in vía[2::5]:
        k, z = ciudad.size(p[1]), ciudad.ground(p[0],p[1])
        for s in (-1,1):
            x, d = al_lado(p,1.5*s*k)
            f.tube((x,d,z),(x,d,z+1.5*k),.035*k,pole,n=4)
        a, b = al_lado(p,1.5*k), al_lado(p,-1.5*k)
        f.tube((*a,z+1.44*k),(*b,z+1.44*k),.022*k,pole,n=3)
    white, red, dark = lejos('f6f3ec'), lejos('c9352c'), lejos('2d3239')
    lit = bd._spark('ffd79a',1.6,ciudad.haze,ciudad.sky).name
    i, n = 24, 0                                           # three cars, coupled along the bend
    while n < 3:
        p = vía[i]
        k = ciudad.size(p[1])
        l = 3.5*k
        q = vía[i+round(l)]
        mid, head = ((p[0]+q[0])/2,(p[1]+q[1])/2), atan2(q[1]-p[1],q[0]-p[0])
        x, d = al_lado((*mid,head),.72*k)
        g = f.child(x,d,ciudad.ground(x,d)+.26,degrees(head),name='Cercanías')
        a = hypot(q[0]-p[0],q[1]-p[1])-.12*k
        w, h = .3*k, .76*k
        nose = (n == 2)-(n == 0)
        side = [(-a/2+(.1*k if nose < 0 else 0.),.06*k),(a/2-(.1*k if nose > 0 else 0.),.06*k),(a/2,.3*k),(a/2-(.34*k if nose > 0 else 0.),h),(-a/2+(.34*k if nose < 0 else 0.),h),(-a/2,.3*k)]
        g.shape([(u,s*w,z) for s in (-1,1) for u,z in side],[tuple(range(6)),tuple(range(11,5,-1))]+[(j,6+j,6+(j+1)%6,(j+1)%6) for j in range(6)],white)
        g.box(0.,0.,.14*k,a-.3*k,2*w+.02,.1*k,red)
        g.box(0.,0.,h+.03*k,.8*a,1.3*w,.07*k,pole)
        for s in (-1,1):
            e = g.child(0.,s*w,0.,0. if s < 0 else 180.)
            m = 7
            for j in range(m):
                u = ((j+.5)/m-.5)*(a-.9*k)
                if j in (1,5):
                    placa(e,u,-.014,.42*k,.36*k,.6*k,red)
                    placa(e,u,-.02,.5*k,.24*k,.26*k,lit)
                else:
                    placa(e,u,-.014,.5*k,.36*k,.24*k,lit if j%2 else dark)
        if nose:
            g.face([(nose*(a/2-.02*k),-.8*w,.36*k),(nose*(a/2-.02*k),.8*w,.36*k),(nose*(a/2-.26*k),.8*w,.68*k),(nose*(a/2-.26*k),-.8*w,.68*k)][::nose],dark)
            g.box(nose*(a/2-.03*k),0.,.2*k,.05*k,1.9*w,.16*k,red)
        i, n = i+round(l), n+1


def transporte(l, motores=1, tono='9aa3a8'):
    """A military transport on its wheels, nose towards -y: high wings with propellers, an upswept tail. l is its length."""
    b = city_parts()
    dark, blade = '6d767d', '3a3f45'
    def cuerpo(rows, mat, n=10):
        rings(b,[[(l*q*cos(t),l*y,l*(z+q*1.04*sin(t))) for t in (2*pi*i/n for i in range(n))][::-1] for y,z,q in rows],mat)
    cuerpo([(-.5,.088,.006),(-.485,.09,.026),(-.45,.095,.045),(-.38,.1,.058),(.1,.1,.058),(.24,.112,.047),(.38,.13,.03),(.5,.145,.008)],tono)
    b.block(0.,-.462*l,.113*l,.062*l,.03*l,.02*l,blade)
    def ala(points, t, mat):
        b.add([(l*x,l*y,l*z+e*t*l) for e in (0,1) for x,y,z in points],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],mat)
    for s in (-1,1):
        wing = [(0.,-.15,.156),(s*.52,-.1,.164),(s*.52,-.045,.164),(0.,-.02,.156)]
        tail = [(0.,.38,.15),(s*.2,.43,.152),(s*.2,.49,.152),(0.,.5,.15)]
        ala(wing if s > 0 else wing[::-1],.014,dark)
        ala(tail if s > 0 else tail[::-1],.009,dark)
        for m in range(motores):
            x = s*(.155+.15*m)*l
            b.tube((x,-.235*l,.15*l),(x,-.04*l,.155*l),.022*l,tono,.014*l,n=7)
            b.tube((x,-.25*l,.15*l),(x,-.235*l,.15*l),.008*l,blade,.02*l,n=6)
            for a in (.3,1.35,2.4):
                b.tube((x-.066*l*cos(a),-.244*l,.15*l-.066*l*sin(a)),(x+.066*l*cos(a),-.244*l,.15*l+.066*l*sin(a)),.006*l,blade,n=3)
        b.block(s*.058*l,-.06*l,.05*l,.03*l,.15*l,.045*l,tono)
        for y in (-.1,-.02):
            b.tube((s*.05*l,y*l,.02*l),(s*.07*l,y*l,.02*l),.02*l,'2b2b30',n=7)
    fin = [(.33,.15),(.36,.17),(.45,.345),(.53,.345),(.5,.15)]
    b.add([(e*.007*l,l*y,l*z) for e in (-1,1) for y,z in fin],[tuple(range(5))[::-1],tuple(range(5,10))]+[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)],tono)
    for e in (-1,1):                                       # the national marks
        for r,m in ((.03,'c8332b'),(.02,'efbf42'),(.01,'c8332b')):
            disc = [(e*(.0600+.0012*(3-r*100))*l,l*(.16+r*cos(t)),l*(.108+r*sin(t))) for t in (2*pi*i/8 for i in range(8))]
            b.face(disc[::-1] if e > 0 else disc,m)
    b.tube((0.,-.36*l,.02*l),(0.,-.36*l,.05*l),.008*l,dark,n=4)
    b.tube((-.012*l,-.36*l,.016*l),(.012*l,-.36*l,.016*l),.016*l,'2b2b30',n=7)
    return b


def cisterna(l, tono='c3cacf'):
    """An airliner turned tanker outside the factory: low swept wings with two engines. Nose towards -y."""
    b = city_parts()
    rings(b,[[(l*q*cos(t),l*y,l*(z+q*sin(t))) for t in (2*pi*i/10 for i in range(10))][::-1] for y,z,q in
             ((-.5,.085,.005),(-.485,.087,.02),(-.44,.092,.038),(-.36,.095,.046),(.18,.095,.046),(.36,.108,.03),(.5,.122,.007))],tono)
    b.block(0.,-.47*l,.105*l,.05*l,.02*l,.013*l,'3a3f45')
    for s in (-1,1):
        for points,t,m in (([(0.,-.12,.07),(s*.46,.12,.1),(s*.46,.16,.1),(0.,.08,.07)],.012,'a7b0b6'),([(0.,.36,.112),(s*.17,.45,.12),(s*.17,.49,.12),(0.,.46,.112)],.008,'a7b0b6')):
            points = points if s > 0 else points[::-1]
            b.add([(l*x,l*y,l*z+e*t*l) for e in (0,1) for x,y,z in points],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],m)
        b.tube((s*.16*l,-.09*l,.052*l),(s*.16*l,.02*l,.055*l),.026*l,'e8ebec',.018*l,n=8)
        b.tube((s*.05*l,.03*l,.02*l),(s*.075*l,.03*l,.02*l),.02*l,'2b2b30',n=7)
        b.block(s*.055*l,.03*l,.04*l,.012*l,.012*l,.05*l,'6d767d')
    fin = [(.32,.13),(.44,.29),(.5,.29),(.47,.12)]
    b.add([(e*.006*l,l*y,l*z) for e in (-1,1) for y,z in fin],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],'2f6fa6')
    b.block(0.,-.37*l,.03*l,.012*l,.012*l,.06*l,'6d767d')
    b.tube((-.012*l,-.37*l,.016*l),(.012*l,-.37*l,.016*l),.016*l,'2b2b30',n=7)
    return b


def nave(w, l, h, doors=4):
    """A white assembly hall: a low vault, a pale blue band and tall sliding doors that face the apron."""
    b = city_parts()
    b.block(0.,0.,.4*h,w,l,.8*h,'f4f4f0')
    arc = [(.51*w*cos(pi*k/8),.8*h+.2*h*sin(pi*k/8)) for k in range(9)]
    b.add([(x,y,z) for y in (-.51*l,.51*l) for x,z in arc],[tuple(range(9)),tuple(range(17,8,-1))]+[(k,k+9,k+10,k+1) for k in range(8)],'e3e7e9')
    b.block(0.,-.5*l,.74*h,1.004*w,.03*h,.09*h,'6d9cc4')
    for i in range(doors):
        b.block(((i+.5)/doors-.5)*.9*w,-.505*l,.33*h,.9*w/doors-.02*w,.03*h,.64*h,('cfd7dc','bcc7ce')[i%2] if i != doors//2 else 'honey')
    for i in range(5):
        b.block(.502*w,((i+.5)/5-.5)*l,.55*h,.02*h,.13*l,.12*h,'cool')
        b.block(-.502*w,((i+.5)/5-.5)*l,.55*h,.02*h,.13*l,.12*h,'cool')
    return b


def base_aérea(rng):
    """The air base and the aircraft factory: a runway, an apron with parked transports, white halls behind them."""
    left, right, front, back = pista
    f = Frame('Plain')
    def en(u, top):
        d = ciudad.spot(0.,top)[1]
        return u/lens.scale(d,ciudad.base(d)), d
    def franja(u0, u1, t0, t1, mat, lift, name='Pista', n=5):
        g, rows = f.child(name=name), []
        a, b = en(0.,t0)[1], en(0.,t1)[1]
        for i in range(n+1):
            d = a+(b-a)*i/n
            k, z = lens.scale(d,ciudad.base(d)), ciudad.base(d)+lift
            rows.append(((u0/k,d,z),(u1/k,d,z)))
        for p,q in zip(rows,rows[1:]):
            g.face([p[0],p[1],q[1],q[0]],mat)
    franja(left-1.,right+4.6,front+.0145,back-.007,lejos('aeae70',shade=.84),-.1,'Plain',12)      # below the gaps between the blocks of the town
    franja(left,right,front,back,lejos('b3b06c',shade=.84),.07,'Plain',8)
    concrete, asphalt, white, yellow = lejos('d6d1c4',shade=.92), lejos('86858a',shade=.92), lejos('f7f4ea'), lejos('e2b43c')
    franja(left,right-.9,.5262,.5174,asphalt,.1)           # the runway
    for i in range(24):
        u = left+1.+i*1.12
        if u < right-1.6:
            franja(u,u+.6,.5222,.5214,white,.12)
    for t0,t1 in ((.5259,.5255),(.5181,.5177)):
        franja(left,right-.9,t0,t1,white,.12)
    for i in range(5):
        franja(right-1.4,right-1.02,.5252-.0015*i,.5245-.0015*i,white,.12)
    franja(left,right-.5,.5092,.4836,concrete,.1)          # the apron, with its yellow lines
    franja(left,right-.5,.5064,.5058,yellow,.12)
    for u in (-6.,-13.,-21.):
        franja(u-.35,u+.35,.5174,.5092,asphalt,.1)
    for u,top,l,turn,kind in ((-4.95,.5005,3.5,38.,1),(-7.75,.4985,3.5,34.,1),(-10.6,.5005,3.5,38.,1),(-13.5,.4985,3.5,35.,1),(-17.3,.4995,4.8,30.,2),(-22.2,.4995,5.4,-32.,0)):
        x, d = en(u,top)
        k = ciudad.size(d)/.8
        parts = transporte(l*k,kind) if kind else cisterna(l*k)
        bd.put(parts,'Aviones',x,d,ciudad.base(d)+.12,radians(turn),haze=.75*ciudad.air(d))
    for u,w,h,n in ((-7.95,3.1,1.1,3),(-11.3,3.6,1.3,4),(-15.4,4.4,1.5,5),(-20.4,4.8,1.6,5)):
        x, d = en(u,.4815)
        d += 1.6
        bd.put(nave(w,3.2,h,n),'Factoría',x,d,ciudad.base(d)+.03,.1,haze=.8*ciudad.air(d),flood=.12)
        ciudad.reserve(x,d,w+.6,3.8,.1)
    x, d = en(-13.3,.482)
    b = city_parts()                                       # the control tower
    lathe(b,0.,0.,[(0.,.26),(1.7,.2)],'ece9e0',8)
    lathe(b,0.,0.,[(1.7,.3),(1.78,.44),(2.06,.48)],'cool',8)
    lathe(b,0.,0.,[(2.06,.52),(2.14,.5),(2.3,.06)],'c8463a',8)
    bd.put(b,'Torre de control',x,d,ciudad.base(d)+.05,0.,haze=.7*ciudad.air(d))
    spark, blue = bd._spark('fff0c0',4.,ciudad.haze,ciudad.sky), bd._spark('5f9dff',5.,ciudad.haze,ciudad.sky)
    b = city_parts()
    for t,m,step in ((.5264,spark,1.1),(.517,spark,1.1),(.5096,blue,1.3)):
        u = left+.5
        while u < right-1.:
            x, d = en(u,t)
            b.block(x,d,ciudad.base(d)+.14,.05,.05,.04,m)
            u += step
    ob = b.draw('Balizas',0.,0.,0.)
    ob.rotation_euler.z = 0.
    ob.data.transform(bd._to_world)


# --- Landmarks of the town ---------------------------------------------------------------------

def saledizo(b, x, y, w, l, eave, ridge, mat):
    """A saddle roof along the longer side."""
    if w > l:
        rows = [(x+i*w/2,y+j,z) for i in (-1,1) for j,z in ((l/2,eave),(-l/2,eave),(0.,ridge))]
    else:
        rows = [(x+j,y+i*l/2,z) for i in (-1,1) for j,z in ((-w/2,eave),(w/2,eave),(0.,ridge))]
    b.add(rows,[(0,3,5,2),(4,1,2,5),(0,2,1),(3,4,5)],mat)


def magdalena(h):
    """The cathedral of Santa María Magdalena from the east: the choir in front, the Mudejar tower with its slate spire behind."""
    b = city_parts()
    brick, stone, tile, slate, trim = 'c07a55', 'd9c7a6', 'b5603f', '5b6779', 'efdcbc'
    w, l, e = .52*h, .8*h, .42*h
    b.block(0.,0.,.5*e,w,l,e,stone)
    b.block(0.,0.,.93*e,w+.012*h,l+.012*h,.1*e,brick)
    saledizo(b,0.,0.,w+.05*h,l+.05*h,e,e+.13*h,tile)
    b.block(0.,-.5*l-.08*h,.44*e,.34*h,.18*h,.88*e,stone)          # the choir
    rings(b,[[(-.19*h,-.5*l-.19*h,.88*e),(.19*h,-.5*l-.19*h,.88*e),(.19*h,-.5*l+.02*h,.88*e),(-.19*h,-.5*l+.02*h,.88*e)],
             [(-.03*h,-.5*l-.08*h,.88*e+.11*h),(.03*h,-.5*l-.08*h,.88*e+.11*h),(.03*h,-.5*l+.02*h,.88*e+.11*h),(-.03*h,-.5*l+.02*h,.88*e+.11*h)]],tile)
    for s in (-1,1):
        for i in range(5):
            y = ((i+.5)/5-.5)*l
            b.block(s*(.5*w+.02*h),y-.08*l,.4*e,.05*h,.035*h,.8*e,brick)
            bd._pane(b,0.,0.,s*pi/2,.502*w,y*s,.5*e,.05*h,.3*e,'honey' if i%2 else 'cool')
        bd._pane(b,0.,0.,0.,.5*l+.172*h,s*.09*h,.36*e,.045*h,.32*e,'honey')
    lathe(b,0.,-.16*l,[(e+.02*h,.11*h),(e+.17*h,.11*h),(e+.17*h,.125*h),(e+.22*h,.085*h),(e+.28*h,.02*h)],brick,8,pi/8)
    x, y, t = .06*h, .5*l+.02*h, .19*h                       # the tower, brick with blind arches
    bd._shaft(b,x,y,0.,.66*h,t,brick,trim,4)
    bd._square(b,x,y,[(.66*h,1.2*t),(.69*h,1.06*t),(.75*h,.62*t),(.8*h,.4*t)],slate)
    bd._square(b,x,y,[(.8*h,.36*t),(.85*h,.36*t)],trim)
    bd._square(b,x,y,[(.85*h,.46*t),(.88*h,.2*t),(1.*h,.02*t)],slate)
    b.vertical(x,y,.98*h,1.06*h,.008*h,'bronze',n=4)
    return b


def coliseum(w):
    """The Coliseum: blue seats on four sides of the pitch, a white roof over the main stand, four masts."""
    b = city_parts()
    l, h = .76*w, .15*w
    b.block(0.,0.,.012*w,.64*w,.42*w,.024*w,'5f8a48')
    for x in (-.2,0.,.2):
        b.block(x*w,0.,.0245*w,.1*w,.42*w,.002*w,'6f9a52')
    for a,q,c,out in ((0.,w,.42*w,.38*w),(pi,w,.42*w,.38*w),(pi/2,l,.64*w,.5*w),(-pi/2,l,.64*w,.5*w)):
        c_, s_ = cos(a), sin(a)
        def at(u, v, z):
            return u*c_-v*s_, u*s_+v*c_, z
        back, front = -out, -out+.16*w
        tall = h if a != pi else 1.25*h
        b.face([at(-q/2,back,0.),at(q/2,back,0.),at(q/2,back,tall),at(-q/2,back,tall)],'eeebe3')
        b.face([at(-q/2,back-.004*w,.58*tall),at(q/2,back-.004*w,.58*tall),at(q/2,back-.004*w,.74*tall),at(-q/2,back-.004*w,.74*tall)],'2f5fa8')
        for i in range(9):
            b.face([at((i/9-.485)*q,back-.006*w,.05*w*0.+.01*w),at((i/9-.42)*q,back-.006*w,.01*w),at((i/9-.42)*q,back-.006*w,.45*tall),at((i/9-.485)*q,back-.006*w,.45*tall)],'honey' if i%3 else 'cool')
        for i in range(3):                                 # the tiers, blue with white steps
            t0, t1 = i/3, (i+1)/3
            m = lambda t: (front+(back-front)*t, .03*w+(tall-.03*w)*t, (c+(q-c)*t)/2)
            (y0,z0,x0), (y1,z1,x1) = m(t0), m(t1)
            b.face([at(-x0,y0,z0),at(x0,y0,z0),at(x1,y1,z1),at(-x1,y1,z1)],('3f74bd','3567ae','2f5fa8')[i])
    b.block(0.,.36*w,1.62*h,.94*w,.22*w,.05*h,'f3f3ef')
    for i in range(8):
        b.vertical((i/7-.5)*.88*w,.4*w,h,1.62*h,.006*w,'d8d4cc',n=4)
    for i in (-1,1):
        for j in (-1,1):
            b.vertical(i*.53*w,j*.42*w,0.,3.*h,.01*w,'cfd2d4',n=5)
            b.block(i*.52*w,j*.41*w,3.*h,.08*w,.02*w,.055*w,bd._spark('fff0d0',7.))
    return b


# --- Madrid and the Guadarrama -------------------------------------------------------------------

def torre_madrid(kind, h, w):
    """One of the towers of the north, by its crown."""
    b = city_parts()
    glass, bright, stone = bd._matter('54738a',shade=.8), bd._matter('8fb0c0',shade=.85), bd._matter('bdb8ae',shade=.85)
    if kind == 'pórtico':                                  # glass bodies hung between two cores
        for s in (-1,1):
            b.block(s*.42*w,0.,h/2,.16*w,.8*w,h,stone)
        for k in range(3):
            b.block(0.,0.,h*(.17+.29*k),.68*w,.7*w,.26*h,glass)
        b.block(0.,0.,.975*h,w,.8*w,.05*h,stone)
    elif kind == 'escamas':
        lathe(b,0.,0.,[(0.,.5*w),(.97*h,.5*w),(h,.4*w)],bright,16)
        for k in range(8):
            lathe(b,0.,0.,[(h*(.1+.11*k),.52*w),(h*(.115+.11*k),.52*w)],glass,16)
    elif kind == 'cristal':
        for x,z,a in ((-.24*w,h,-1),(.24*w,.93*h,1)):
            b.add([(x+u*.24*w,v*.4*w,q+(.05*h*a*u if q else 0.)) for q in (0.,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],
                  [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],glass if a < 0 else bright)
    elif kind == 'espacio':
        lathe(b,0.,0.,[(h*t,w*(.52-.16*t*t)) for t in (0.,.25,.5,.75,.9,1.)],glass,4,pi/4+.3)
    else:
        b.block(0.,0.,h/2,.62*w,.8*w,h,bright)
        b.block(0.,0.,.06*h,1.6*w,w,.12*h,stone)
    for k in range(round(h/.16)):
        b.block(.12*w*sin(5.*k),-.45*w,.12+.16*k,.34*w,.02,.03,('honey','cool','amber')[k%3])
    return b


def palacio(w):
    """The Royal Palace above the Manzanares, the dome of its chapel and the towers of the cathedral beside it."""
    b = city_parts()
    stone, white, lead = 'eee3d0', 'fdf7ea', '7e8896'
    h = .24*w
    b.block(0.,0.,.06*w,1.22*w,.5*w,.12*w,'cdbfa6')
    b.block(0.,0.,.12*w+h/2,w,.4*w,h,stone)
    b.block(0.,0.,.12*w+.97*h,1.02*w,.42*w,.05*h,white)
    for i in range(13):
        for z,t in ((.12,.2),(.5,.34)):
            bd._pane(b,0.,0.,0.,.203*w,(i/12-.5)*.92*w,.12*w+z*h,.034*w,t*h,'honey' if (3*i)%5 < 2 and z > .3 else 'cool',steps=2)
    lathe(b,.1*w,.1*w,[(.12*w+h,.07*w),(.12*w+1.25*h,.07*w)],stone,12)
    lathe(b,.1*w,.1*w,[(.12*w+1.25*h+.08*w*sin(t),.075*w*cos(t)) for t in (0.,.4,.8,1.2)]+[(.12*w+1.25*h+.13*w,.004*w)],lead,12)
    x = .78*w                                              # the Almudena
    b.block(x,0.,.13*w,.36*w,.3*w,.26*w,stone)
    lathe(b,x,0.,[(.26*w,.1*w),(.38*w,.1*w)],stone,12)
    lathe(b,x,0.,[(.38*w+.12*w*sin(t),.105*w*cos(t)) for t in (0.,.4,.8,1.2)]+[(.55*w,.004*w)],lead,12)
    for s in (-1,1):
        bd._shaft(b,x+s*.13*w,-.13*w,0.,.36*w,.07*w,stone,white,2)
        bd._head(b,x+s*.13*w,-.13*w,.36*w,.07*w,.14*w,'helm',lead,white)
    return b


def madrid(rng):
    """Madrid, 10 to 19 km away: the southern districts in front, the centre, the towers of the north and Torrespaña."""
    k, pie = 1.24/lens.scale(131.), horizonte-.007
    def en(u, parts, name, turn=0., haze=.24, top=pie):
        x, z = lens.at(u,top,131.)
        bd.put(parts,name,x,131.,z,turn,haze=haze,paint=True,scale=k)
    en(5.05,palacio(1.15),'Palacio Real',.12,.16,pie+.001)
    en(6.02,bd.skyscraper(.95,.26,.22,style='stone',crown='steps',tone='dccbab',pitch=.075,storey=.09),'Telefónica',.2,.24)
    for u,h,w,kind in ((6.5,1.5,.36,'caleido'),(6.96,2.02,.4,'espacio'),(7.46,2.24,.4,'cristal'),(7.94,2.1,.38,'escamas'),(8.42,2.2,.43,'pórtico')):
        en(u,torre_madrid(kind,h,w),'Cuatro Torres',.25,.2)
    en(9.35,bd.tv_tower(2.55,pod=.66,wide=1.9,mast='d9d4cc'),'Torrespaña',0.,.16)
    en(10.3,bd.skyscraper(1.36,.3,.24,style='fins',crown='flat',tone='e4e0d6',pitch=.075,storey=.09),'Torre',.2,.3)
    en(11.2,bd.skyscraper(1.02,.34,.24,style='glass',crown='flat',tone='6a5a50',pitch=.08,storey=.09),'Torre',.2,.3)
    b = city_parts()
    walls = [bd._matter(t,shade=.86) for t in ('d9c8ae','c98f70','b9765a','e3dccd','a9b1b6')]
    for i in range(210):
        u = 3.2+20.*(i+rng.random())/210
        h, w = rng.uniform(.2,.5)*(1.6 if i%9 == 4 else 1.)*(1. if u < 13. else .72), rng.uniform(.12,.28)
        b.block(u,rng.uniform(-.2,.2),h/2,w,.12,h,rng.choice(walls))
        if rng.random() < .6:
            b.block(u,-.34,rng.uniform(.3,.85)*h,.5*w,.01,.03,rng.choice(('honey','amber','cool')))
    en(0.,b,'Madrid',0.,.32)


# -------------------------------------------------------------------------------------------------

rng = Random(1965)
group('09  •  Cerro de los Ángeles')
mesas = [(-12.6,-34.,20.,3),(-10.4,-39.6,-14.,4),(-15.6,-25.6,60.,2),(-3.4,-40.6,8.,3),(1.6,-37.4,-30.,4),(7.4,-38.6,25.,3),(15.4,-37.6,-10.,2),(13.6,-24.,15.,3),(16.6,-15.,-25.,2)]


def libre(x, d, r):
    """Whether a pine of radius r may stand here."""
    u, v = de_plaza(x,d)
    if abs(u) < ancho+.3+.5*r and fondo-5.-.4*r < v < 5.7+.4*r or ancho-.4 < u < 11.7+.5*r and -20.-.5*r < v < -5.5+.4*r:
        return False
    if any(lejos_de(line[::2],x,d) < w+.45*r for line,w in ((senda,.9),(ladera,.7),(bajada,.8),(subida,1.4),(camino,1.))):
        return False
    c, s = cos(radians(convento[2])), sin(radians(convento[2]))
    p, q = x-convento[0], d-convento[1]
    if -6.5-.6*r < p*c+q*s < 6.+.6*r and -5.2-.6*r < q*c-p*s < 5.5+.6*r:
        return False
    return all(hypot(x-a,d-b) > 1.2+.45*r for a,b,*_ in mesas)


draw = Random(41)
for _ in range(9000):
    x, d = draw.uniform(-32.,32.), draw.uniform(-51.,24.)
    h = draw.uniform(2.3,3.3)
    if not en_cuadro(x,d,1.) or suelo(x,d) < llano+1.2 or not libre(x,d,.45*h):
        continue
    u, top = lens.see(x,d,suelo(x,d)+h)
    if top < (.588 if -14. < u < .6 else .54 if u < -14. or u < 9. else .515 if u < 17. else .48) or -9.5 < u < 1.5 and d < -30. and top < .795:
        continue                                           # keep the view of the plain, and of the forecourt
    if any(hypot(x-a,d-b) < .33*(h+k)*(1.12 if d < -26. else .96) for a,b,k in pinar):
        continue
    pinar.append((x,d,h))
cerro()
for x,d,h in pinar:
    pino(x,d,h,rng,draw.random() < .48,1.05 if d < -20. else .88 if d < 0. else .66)
print('PINES',len(pinar),flush=True)
matas(rng)
olivar(rng)
for line,w in ((senda,1.3),(ladera,1.),(bajada,1.1)):
    cinta('Sendas',line,w,'Albero')
for m in mesas:
    merendero(*m[:3],rng,m[3])
group('10  •  Monumento al Sagrado Corazón')
monumento(rng)
group('11  •  Explanada')
explanada(rng)
mástiles()
ruina(rng)
group('12  •  Aparcamiento')
aparcamiento(rng)
faroles()
group('13  •  Carmelitas')
carmelitas(rng)
group('14  •  Llano')
autopista(rng)
ferrocarril(rng)
base_aérea(rng)
group('15  •  Getafe')
ciudad.roads += [([p[:2] for p in autovía[::3]],7.6,False,False),([p[:2] for p in vía[::3]],3.8,False,False)]
ciudad._avenue = lambda *_: None                           # drawn above, in more detail
árbol = ciudad.tree
ciudad.tree = lambda x,d,r,z=None: lens.see(x,d,ciudad.base(d))[1] < .556 and árbol(x,d,r,z)      # nearer ones would show their few faces
hitos = []
for parts,name,u,top,turn,flood,half in ((magdalena(4.1),'Catedral',-5.2,.4655,.42,.3,1.),(coliseum(5.4),'Coliseum',-2.05,.4605,.3,.25,2.)):
    x, d = ciudad.spot(u,top)
    ciudad.put(parts,x,d,turn,name=name,flood=flood)
    hitos.append((u,d,half))


def en_base(x, d):
    u, top = lens.see(x,d,ciudad.base(d))
    return u < pista[1]+.1 and pista[3]+.001 < top < pista[2]-.001


def barrio(x, d):
    r, (u, top) = ciudad.rng.random(), lens.see(x,d,ciudad.base(d))
    if top > .54 or u < -3. and top > .528:                                         # the foot of the hill: wheat, olive trees, a few halls by the motorway
        return 'field' if r < .55 else 'copse' if r < .8 else 'park'
    for v,far,half in hitos:                               # low ground before the landmarks
        if abs(u-v) < half and far-16. < d < far:
            return 'square' if d > far-4. else 'villas' if r < .5 else 'park'
    if u < -9.6 and top < .478:                            # the plains to the west
        return 'field' if r < .8 else 'village' if r < .86 else 'copse' if r < .94 else 'estate'
    if hypot(u+5.4,.25*(d-74.)) < 2.6:
        return 'old' if r < .9 else 'square'
    if top > .515:
        return 'estate' if r < .4 else 'park' if r < .8 else 'field'
    return 'quarter' if r < .46 else 'estate' if r < .76 else 'villas' if r < .84 else 'park' if r < .94 else 'industry'


ciudad.fill(barrio,walls=('c9754a','b8643f','a85a3e','cf8a5e','bf7552','d9b48c','e6dcc8'),roofs=('b5653f','a3573a','c27c55','a9a39a'),
            roof=('hip','flat','flat'),rise=.17,pines=.26,slabs=(5,6,7,8),crops=('cdb86c','d8c27a','b8ab5c','a9a85a','c2a864'),
            lit=.34,lamps=5,floors=(3,4,4,5),where=lambda x,d: not en_base(x,d) and float(relieve(x,d)) < llano+1.4,fit=True,leafy=.62)
ciudad.stats()
group('16  •  Madrid y Guadarrama')
bd.air(day='c3d3e6')
madrid(Random(28))
bd.hills('Campos',[(-40,.5),(-25,.42),(-19,.5),(-14,.36),(-9.6,.42),(-6.,.3),(-2.,.4),(2.,.5),(6.,.5),(12.,.55),(17.,.7),(22.,.62),(40,.6)],
         d=122.,foot=horizonte+.001,haze=.26,sky=.08,woods=('8b8a5a','b5a86e'),seed=5,lights=(30,-22.,22.),detail=.55)
bd.hills('Monte de El Pardo',[(-40,.5),(-25,.6),(-18.,.72),(-12.,.6),(-7.,.7),(-3.4,.9),(0.,1.),(4.,.9),(8.,.8),(12.6,.86),(17.,.9),(22.,.8),(40,.7)],
         d=150.,foot=horizonte-.001,haze=.4,sky=.1,woods=('4c6655','7f8d6c'),mist=.5,seed=12,detail=.55)
bd.mountains('Guadarrama',[(-40,.3),(-26,.45),(-18.,.6),(-13.,.7),(-9.4,.85),(-7.,.95),(-5.2,1.2),(-4.,1.55),(-3.2,1.4),(-2.2,1.75),(-1.2,1.6),(0.,1.85),(1.2,1.8),
                           (2.2,2.1),(2.9,1.95),(3.5,2.35),(4.2,2.95),(4.8,2.6),(5.5,2.3),(6.4,2.25),(7.6,1.95),(8.6,1.7),(9.8,1.75),(11.4,1.3),(13.,1.4),(15.,1.05),
                           (18.,.95),(22.,.7),(40,.4)],
             d=205.,foot=horizonte-.002,haze=.36,sky=.18,rugged=.6,snow=1.5,treeline=.42,rock=('8f90a4','666a88'),
             cover=('55667a','7a8696'),seed=23,detail=.8)
finish()

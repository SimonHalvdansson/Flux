"""Alcorcón. The Valderas castles above their rose garden, looking north-east (bearing 50 degrees).

The evening sun stands on the left. The lens covers 13 degrees and the picture about 60, so the horizon is squeezed, in its true
order from left to right: the snow of the Guadarrama, which ends at 14 degrees, is pulled in by 12; then come the air museum (28),
the towers of the north (38), the fairground, the lake of the Casa de Campo and the signal tower of Cuatro Vientos (42), the
Plaza de España (47) and the Royal Palace (49), all within 4 degrees of their bearing. Torrespaña (59) is pushed out by 6 to the
right of the castles. The railway, the airfield (37) and the A-5 lie on their left and end behind them.
The big castle is oblong, with round turrets at its corners, two floors and a mansard. The small one was the chapel: square, with
four towers. The third building was pulled down in 1985. Which way the fronts face is not known for certain, so they look down
the garden. Free are the roses, the pergola, the basin, the glass and all measures.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_parts
from country_homes import Frame, finish, leaf
from civic import lathe, rings, tricolour
from hillside import aim_camera, color, focus, foliage, key, lamp, material, mesh, moments, surface

pitch, target = 17., 5.
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
centro, giro = 3.65, -10.                 # the axis of the big castle and its garden
bajo, valle, horizonte = -1.25, -4.6, .4345  # the garden, the valley behind the hill, and where the city ends in the frame
horas = 'dawn','day','evening','dusk','night'


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade,rough,bump in (
        ('Ladrillo','b8714f','8f4f37',.88,.016), ('Ladrillo oscuro','83452f','62301f',.88,.016), ('Ladrillo pálido','dcb08a','bd8a63',.88,.014),
        ('Ladrillo claro','c98257','a55f3c',.88,.016), ('Ladrillo rojo','b5583a','87402b',.88,.016),
        ('Piedra','e8dcc4','cbbb9b',.86,.012), ('Piedra clara','f4ebd9','dccfb6',.84,.01), ('Granito','c6bfb2','9c9487',.86,.014),
        ('Imposta','e9dfcc','cbbda2',.84,.01), ('Losa','d8ccb6','bcae95',.88,.01), ('Losa clara','e8dfcd','d0c4ad',.88,.01),
        ('Gravilla','e0c9a2','c8ac80',.95,.012), ('Albero','e2c698','cbaa78',.95,.014), ('Tierra','8f6c4a','6d5036',.96,.03),
        ('Terraza','bd7453','985438',.84,.014),
        ('Grava','b8b0a3','948c80',.92,.016), ('Hormigón','c5bfb3','9d968b',.86,.014), ('Corteza pino','9a6a4b','63402c',.92,.04),
        ('Corteza','74604c','4c3d30',.92,.03), ('Madera','a5764b','714c2d',.74,.012), ('Tablas','b8946a','8c6a47',.74,.012),
        ('Roble','6b4529','45290f',.6,.012)):
    surface(name,tone,rough,texture=(shade,(2.6,2.8,3.2),bump))
for name,tone in (
        ('Blanco','f7f3ea'), ('Rojo','c8332b'), ('Azul','2f69a8'), ('Celeste','7db4d4'), ('Marino','28384f'), ('Verde','3f7f55'),
        ('Toldo','2f7a4c'), ('Amarillo','efbf42'), ('Naranja','e67d30'), ('Rosa','dd8098'), ('Lila','9c8cc4'), ('Gris','b6b4ae'),
        ('Gris oscuro','5f6166'), ('Beige','d9c8a6'), ('Piel','d9a07a'), ('Piel oscura','a56d49'), ('Pelo','392a22'),
        ('Pelo claro','a67f50'), ('Goma','29292d'), ('Persiana','cfc7b6'), ('Sombra','3a302a')):
    surface(name,tone,.6)
city_pantiles('Teja','c9764e','96502f',rib=.12,course=.07)
city_pantiles('Teja vieja','b56a49','83452e',rib=.12,course=.07)
city_bond(surface('Pizarra','5d6a79',.5,.12,('414c5a',(2.,2.,2.),.01)),course=.085)
surface('Hierro','2f3438',.42,.4)
surface('Plomo','3c3f45',.5,.3)
surface('Marfil','e9e0cd',.6)
surface('Zinc','a9b1b5',.36,.5)
surface('Aluminio','d8dbda',.34,.3)
surface('Bronce','7c6a4d',.36,.5)
surface('Farol','ffd693',.32,glow=6.)
surface('Espuma','f4fbff',.3)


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
    """Courses of brick or cut stone that keep their length on a wall of any bearing."""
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


for name in ('Ladrillo','Ladrillo oscuro','Ladrillo pálido','Ladrillo claro','Ladrillo rojo'):
    aparejo(name,.25,.09,.008,'cfae9f','b7a294')
aparejo('Piedra',.42,.19,.007,'ece4d3','b0a288')
aparejo('Granito',.54,.2,.012,'e6e0d6','857c6f')
vidrios = []
for i,(tone,shade,tint,gain) in enumerate((('4b5f70','2b3a4b','986549',.02), ('525f6a','303943','c78747',.05), ('445666','2a3342','ffb455',.5),
                                           ('454447','232329','ffae5a',1.1), ('4d4039','2c2428','f09a4a',.85), ('5a534f','2d2b32','ffc273',1.4))):
    vidrios.append(f'Vidrio {i}')
    surface(vidrios[-1],tone,.24,.2,(shade,(6.,6.,2.),.001))
    luz(vidrios[-1],tint,gain,(.3,.02,.13,.92,1.05))
luz('Espuma','eaf4ff',1.,(.2,.1,.16,.7,.9))
# Blown glass for the garden and leaded panes for the castles. Both are lit from inside after dark.
cristales = {}
for name,tone,shade,tint,gain in (('azul','2f6fd0','1f49a4','3f86ff',1.5), ('turquesa','38b8c4','1f8a9c','45e0ee',1.3), ('verde','4fb46a','2c8650','62e88a',1.1),
                                  ('ámbar','f2ab3a','d07f1f','ffb238',1.5), ('naranja','ee6a2c','c4461c','ff7a30',1.6), ('rojo','d8323c','a51c30','ff4048',1.5),
                                  ('violeta','8b5bc8','6038a0','a468ff',1.5), ('rosa','ea77b0','c84c8c','ff7cc0',1.3)):
    cristales[name] = 'Cristal '+name
    surface('Cristal '+name,tone,.08,.1,(shade,(1.6,1.6,1.2),.002))
    luz('Cristal '+name,tint,gain,(.4,.1,.2,.95,1.1))
    surface('Vidriera '+name,shade,.2,.1,(shade,(5.,5.,3.),.001))
    luz('Vidriera '+name,tint,.62*gain,(.35,.03,.2,.95,1.1))

for family,tones in (
        ('Pino',('26402b','355433','456a3a','597f42','70944c','8ca957','a9bb68')),
        ('Encina',('2a3a2a','37492f','485c39','5c7045','728552','8c9b64','a7b17b')),
        ('Plátano',('33512c','456632','587c39','6f9144','88a653','a3bb62','bdcc78')),
        ('Ciprés',('213b29','2b4c31','3a5f3b','4b7145','5f8450','77985d','8fab6b')),
        ('Boj',('2b4a2c','386038','4a7743','5e8c4e','76a15c','8fb46f','a9c786')),
        ('Rosal',('35522d','466a36','5a8240','70974a','88aa58','a0ba6c','b8ca86')),
        ('Almendro',('a3627e','c07f9b','d79cb4','e8b6c8','f3cdd8','f9e0e5','fdf0f0'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
flores = dict(rojo='d3283f',rosa='ee7f9e',pálido='f7c6cc',blanco='f9f3e6',amarillo='f4c344',coral='f0744a',granate='9c1f3c',lila='a07acb',melocotón='f6b183',naranja='f58a3c')
for name,tone in flores.items():
    foliage('Flor '+name,tone,(tone,(9.,9.,9.),.02))


def vidrio(rng, warm=False):
    return vidrios[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- Ground ----------------------------------------------------------------------------------

def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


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


ejes = cos(radians(giro)), sin(radians(giro))


def al_eje(x, d):
    """Position beside and along the axis of the castle, away from the viewer."""
    c, s = ejes
    return (x-centro)*c+d*s, d*c-(x-centro)*s


def del_eje(p, q):
    c, s = ejes
    return centro+p*c-q*s, p*s+q*c


izquierda, derecha = -12.4, 9.           # where the terrace wall ends, beside the axis


def cresta(X):
    """Depth at which the hill begins to fall away behind the castles."""
    return 12.6-6.4*suave((-X-4.6)/3.4)-4.6*suave((X-10.)/4.)


def relieve(X, D):
    """Height of the ground: the hill of the castles, the garden at its foot, lawns that roll beside it, the valley behind."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    p, q = al_eje(X,D)
    lado = suave(np.maximum(izquierda-p,p-derecha)/4.5)
    z = bajo*suave((-q-7.1+3.6*lado)/(.2+9.*lado))-.35*suave((-q-39.)/8.)
    fuera = suave((np.maximum(-p,p)-8.4)/5.)*suave((-q-8.)/4.)
    z = z+fuera*(.2*np.sin(.3*X+.2*D)*np.cos(.24*D-.13*X)+.28*np.exp(-((X+13.5)/4.)**2-((D+27.)/6.)**2)+.3*np.exp(-((X-13.)/4.)**2-((D+22.)/7.)**2))
    t = suave((D-cresta(X))/12.)
    return z*(1.-t)+valle*t


def suelo(x, d):
    return float(relieve([x],[d])[0])


def pradera():
    """Lawn with drier patches, daisies and earth below the pines."""
    tree = surface('Pradera','7f9f4b',.94,texture=('5f8239',(1.6,1.6,1.6),.03)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for label,scale,low,high in (('Seco',1.7,'a3a354','c4b468'),('Florido',5.2,'94a856','e9dfa0'),('Pinaza',2.4,'94764b','b9995f')):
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


def esquinas(mask):
    """Whether all corners of the cells of a grid are marked."""
    return mask[:-1,:-1]&mask[1:,:-1]&mask[1:,1:]&mask[:-1,1:]


def en_cuadro(X, D, spare=2.):
    """Whether a point of the ground can come into the picture."""
    return np.abs(X) < 21.12*(focus+D*cos(angle)+1.)/focus*1.24+spare


pinar = []                                # what the needles lie under: x, d, radius


def colina():
    """The lawns, on a grid that follows the terrace wall."""
    pradera()
    P, Q = np.meshgrid(np.linspace(-37.,37.,124),np.concatenate((np.linspace(-56.,-12.,64),np.linspace(-11.4,-7.9,7),(-7.3,-7.1),np.linspace(-6.5,34.,60))),
                       indexing='ij')
    c, s = ejes
    X, D = centro+P*c-Q*s, P*s+Q*c
    pinaza = sum(np.exp(-((X-x)**2+(D-d)**2)/r**2) for x,d,r in pinar)
    malla('Shore',X,D,relieve(X,D),esquinas(en_cuadro(X,D)&(D < fondo(X)+.7)),'Pradera',
          dict(Pinaza=.8*pinaza,Seco=.7*np.clip(bd._fractal(X/8.,D/11.,31,3)*3.+.05,0.,1.),Florido=.7*np.clip(bd._fractal(X/4.,D/6.,8,3)*3.4-.2,0.,1.)))


def fondo(X):
    """Where the hill ends and the ground of the town begins."""
    return cresta(X)+12.


# --- Building blocks -------------------------------------------------------------------------

def placa(f, x, d, z, w, h, mat):
    """An upright pane facing the front, its middle at z."""
    f.face([(x-w/2,d,z-h/2),(x+w/2,d,z-h/2),(x+w/2,d,z+h/2),(x-w/2,d,z+h/2)],mat)


def anillos(f, filas, mat, tapa=True):
    """Loft rings of (x, d, z) points, each counterclockwise from above."""
    n = len(filas[0])
    sides = [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    for p,q in zip(filas,filas[1:]):
        f.shape([*p,*q],sides,mat)
    if tapa:
        f.face(filas[-1],mat)


def torno(f, niveles, mat, n=8, fase=0., x=0., d=0., tapa=True):
    """Round or many-sided courses: (height, radius)."""
    anillos(f,[[(x+r*cos(fase+2*pi*i/n),d+r*sin(fase+2*pi*i/n),z) for i in range(n)] for z,r in niveles],mat,tapa)


def tejado(f, a0, a1, b0, b1, z, k, zk, zr, mat='Pizarra'):
    """A mansard over the rectangle a0..a1 x b0..b1: steep to the knee, k further in at zk, then a low hip up to zr."""
    a, b = (a1-a0)/2-k, (b1-b0)/2-k
    x, d = (a0+a1)/2, (b0+b1)/2
    r = max(.03,a-.8*b)
    pie = [(a0,b0,z),(a1,b0,z),(a1,b1,z),(a0,b1,z)]
    knee = [(x+i*a,d+j*b,zk) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    anillos(f,[pie,knee],mat,False)
    p, q = (x-r,d,zr), (x+r,d,zr)
    for face in ([knee[0],knee[1],q,p],[knee[2],knee[3],p,q],[knee[1],knee[2],q],[knee[3],knee[0],p]):
        f.face(face,mat)
    f.tube(p,q,.035,'Zinc',n=5)
    for u,v in zip(knee,knee[1:]+knee[:1]):
        f.tube(u,v,.04,'Zinc',n=5)
    for u,v in ((knee[0],p),(knee[1],q),(knee[2],q),(knee[3],p)):
        f.tube(u,v,.03,'Zinc',n=4)


def cuatro_aguas(f, w, l, z, rise, teja='Teja', alero=.12):
    """A tiled hip roof, its ridge along the longer side."""
    a, b, foot = w/2+alero, l/2+alero, z-.02
    r = (max(.03,a-.8*b),0.) if w >= l else (0.,max(.03,b-.8*a))
    p, q = (-r[0],-r[1],z+rise), (r[0],r[1],z+rise)
    c = [(-a,-b,foot),(a,-b,foot),(a,b,foot),(-a,b,foot)]
    for face in (([c[0],c[1],q,p],[c[2],c[3],p,q],[c[1],c[2],q],[c[3],c[0],p]) if w >= l else
                 ([c[1],c[2],q,p],[c[3],c[0],p,q],[c[0],c[1],p],[c[2],c[3],q])):
        f.face(face,teja)
    f.box(0.,0.,z-.06,2*a,2*b,.07,'Imposta')


def toldo(f, x, d, z, w, l, drop, tela):
    """An awning of w x l that hangs out of the wall at (x, d, z)."""
    a, b = x-.5*w, x+.5*w
    f.shape([(a,d,z),(b,d,z),(b,d-l,z-drop),(a,d-l,z-drop),(b,d-l,z-drop-.05),(a,d-l,z-drop-.05)],[(3,2,1,0),(5,4,2,3)],tela)
    for x in (a,b):
        f.face([(x,d,z),(x,d-l,z-drop),(x,d-l,z-drop-.05)][::1 if x == a else -1],tela)


def arco(w, s, forma='ojiva', n=5, b=0.):
    """The outline of an opening, from the right foot over the top to the left one, as (x, z) above its sill.

    s is the height of the springing and b widens the outline on all sides but the lowest.
    """
    r = w/2+b
    if forma == 'plano':
        return [(r,0.),(r,s+b),(-r,s+b),(-r,0.)]
    if forma == 'ojiva':
        top = [(2*r*cos(pi/3*i/n)-r,s+2*r*sin(pi/3*i/n)) for i in range(n+1)]
        top += [(-x,z) for x,z in top[-2::-1]]
    elif forma == 'herradura':                             # drawn in below the springing
        top = [(1.155*r*cos(t),s+1.155*r*(sin(t)+.5)) for t in (pi*(2*i/(3*n)-1/6) for i in range(2*n+1))]
    else:
        top = [(r*cos(pi*i/(2*n)),s+r*sin(pi*i/(2*n))) for i in range(2*n+1)]
    return [(r,0.)]+top+[(-r,0.)]


def luna(f, x, d, z, contorno, mat):
    f.face([(x+u,d,z+v) for u,v in contorno],mat)


acorde = dict(azul=('ámbar','rojo'),ámbar=('rojo','azul'),verde=('ámbar','violeta'),turquesa=('rosa','ámbar'),rojo=('azul','ámbar'),
              violeta=('ámbar','turquesa'),naranja=('azul','ámbar'),rosa=('turquesa','ámbar'))


def plomos(f, x, d, z, w, h, mat):
    """What divides a pane of w x h: leaded lozenges in two more colours on stained glass, wooden bars on clear glass."""
    if mat.startswith('Vidriera '):
        uno, dos = acorde[mat[9:]]
        n = max(1,round(h/(1.05*w)))
        a, b = .4*w, .44*h/n
        for i in range(n):
            m = z+h*(i+.5)/n
            for k,(r,tone) in enumerate(((1.,'Plomo'),(.86,'Vidriera '+uno),(.5,'Plomo'),(.4,'Vidriera '+dos))):
                f.face([(x-r*a,d-.003*(k+1),m),(x,d-.003*(k+1),m-r*b),(x+r*a,d-.003*(k+1),m),(x,d-.003*(k+1),m+r*b)],tone)
    elif w > .2:
        f.box(x+.03*w,d-.006,z+.5*h,.018,.012,h,'Marfil')
        for t in ((.36,.68) if h > 1.5*w else (.46,)):
            f.box(x,d-.007,z+t*h,w,.012,.016,'Marfil')


def marco(f, x, d, z, w, s, forma, b, sale, mat, n=5, hondo=.03):
    """A moulded frame of width b round an opening. It stands out by sale."""
    line, edge = arco(w,s,forma,n), arco(w,s,forma,n,b)
    line, edge = [[(x+u,z+v) for u,v in way] for way in (line,edge)]
    for p,q,t,o in zip(line,edge,edge[1:],line[1:]):
        f.face([(p[0],d-sale,p[1]),(q[0],d-sale,q[1]),(t[0],d-sale,t[1]),(o[0],d-sale,o[1])],mat)
        f.face([(q[0],d-sale,q[1]),(q[0],d+hondo,q[1]),(t[0],d+hondo,t[1]),(t[0],d-sale,t[1])],mat)
        f.face([(o[0],d-sale,o[1]),(o[0],d,o[1]),(p[0],d,p[1]),(p[0],d-sale,p[1])],mat)


def hueco(f, x, z, w, s, mat, forma='ojiva', b=.06, sale=.05, piedra='Piedra', pie=True, n=4):
    """A single window: a pane behind a stone frame with a sill."""
    luna(f,x,-.014,z,arco(w,s,forma,n),mat)
    plomos(f,x,-.014,z,w,s+(.5*w if forma != 'plano' else 0.),mat)
    marco(f,x,0.,z,w,s,forma,b,sale,piedra,n)
    if pie:
        f.box(x,-.03,z-.03,w+2*b+.06,.14,.06,piedra)


def gemela(f, x, z, w, s, paños, luces=2, piedra='Piedra', n=5):
    """A traceried window: lancets and a round eye in a pointed sheet of stone below a hood."""
    luna(f,x,-.03,z,arco(w,s,'ojiva',n),piedra)
    marco(f,x,0.,z,w,s,'ojiva',.07,.09,piedra,n)
    p = .92*w/luces
    for i in range(luces):
        u = x+(i-(luces-1)/2)*p
        alto = s-.36*p+(.3*w if luces == 3 and i == 1 else 0.)
        luna(f,u,-.038,z+.05,arco(.74*p,alto,'ojiva',4),paños[i%len(paños)])
        plomos(f,u,-.038,z+.05,.74*p,alto+.24*p,paños[i%len(paños)])
    for u in ((0.,) if luces == 2 else (-.21*w,.21*w)):
        r, h = (.15 if luces == 2 else .085)*w, z+s+(.36 if luces == 2 else .2)*w
        f.face([(x+u+r*cos(2*pi*i/10),-.038,h+r*sin(2*pi*i/10)) for i in range(10)],paños[-1])
    f.box(x,-.05,z-.035,w+.2,.2,.07,piedra)


def cruzada(f, x, z, w, h, paño, piedra='Piedra'):
    """A cross window of the French Renaissance: four panes between a mullion and a transom, a hood on brackets."""
    placa(f,x,-.03,z+h/2,w,h,piedra)
    marco(f,x,0.,z,w,h,'plano',.06,.07,piedra)
    m, t = .09*w, .62*h
    for s in (-1,1):
        for lo,hi in ((.03,t-.035),(t+.035,h-.03)):
            placa(f,x+s*(w/4+m/4-.01),-.038,z+(lo+hi)/2,w/2-m-.02,hi-lo,paño(s))
            plomos(f,x+s*(w/4+m/4-.01),-.038,z+lo,w/2-m-.02,hi-lo,paño(s))
    f.box(x,-.06,z+h+.1,w+.26,.2,.07,piedra)
    f.box(x,-.04,z-.035,w+.2,.18,.07,piedra)
    for s in (-1,1):
        f.box(x+s*(w/2+.06),-.07,z+h+.02,.07,.12,.1,piedra)


def esquinillas(f, w, d, z, h, n, mat):
    """A Mudejar sawtooth frieze: bricks laid with a corner outwards."""
    e = .5*w/n
    for i in range(n):
        x = -.5*w+e*(2*i+1)
        f.shape([(x-e,d,z),(x,d-.8*e,z),(x+e,d,z),(x-e,d,z+h),(x,d-.8*e,z+h),(x+e,d,z+h)],[(0,1,4,3),(1,2,5,4),(3,4,5),(2,1,0)],mat)


def almenas(f, w, z, n, alto=.32, grueso=.17, ladrillo='Ladrillo'):
    """The top of a wall that faces the front: sawtooth and corbels, a parapet on them, merlons with stone caps."""
    esquinillas(f,w-.02,-.02,z-.3,.1,round(w/.17),'Ladrillo pálido')
    k = round(w/.3)
    for i in range(k):
        f.box(w*((i+.5)/k-.5),-.07,z-.1,.1,.18,.17,'Piedra')
    f.box(0.,-.07,z+.01,w,.24,.05,'Piedra')
    f.box(0.,-.07,z+.15,w,grueso,.24,ladrillo)
    f.box(0.,-.07,z+.29,w,grueso+.05,.045,'Piedra')
    p = w/n
    for i in range(n):
        x = p*(i+.5)-w/2
        f.box(x,-.07,z+.31+alto/2,.56*p,grueso-.02,alto,ladrillo)
        f.box(x,-.07,z+.33+alto,.56*p+.05,grueso+.04,.05,'Piedra')


def aguja(f, z, r, h, n=20, x=0., d=0., veleta=0.):
    """A slate cap that flares at the eaves, with its zinc finial and a weathercock."""
    torno(f,[(z-.02,r),(z+.1*h,.86*r),(z+.55*h,.42*r),(z+h,.03)],'Pizarra',n,x=x,d=d)
    f.lump(x,d,z+h+.02,.055,.055,.07,'Zinc',n=7)
    f.tube((x,d,z+h),(x,d,z+h+.3+veleta),.016,'Hierro',n=4)
    if veleta:
        f.shape([(x-.2,d,z+h+.26+veleta),(x+.06,d,z+h+.2+veleta),(x+.22,d,z+h+.27+veleta),(x+.06,d,z+h+.36+veleta)],[(0,1,2,3),(3,2,1,0)],'Bronce')


def torreón(f, r, alto, h, n=28, bandas=(), ventanas=(), almenas_=11, zócalo=.7, rombos_=()):
    """A round tower: a battered foot, a drum with bands, corbels under the battlements and a slate cap inside them."""
    torno(f,[(-.4,r+.13),(.1,r+.11),(zócalo,r+.03)],'Granito',n)
    torno(f,[(zócalo-.02,r),(alto-.66,r)],'Ladrillo',n,tapa=False)
    for z,h_,sale,mat in bandas:
        torno(f,[(z,r-.02),(z,r+sale),(z+h_,r+sale),(z+h_,r-.02)],mat,n,tapa=False)
    k = round(2*pi*r/.3)
    for i in range(k):
        g = f.child(0.,0.,0.,360.*(i+.5)/k).child(0.,-r)
        g.box(0.,-.06,alto-.56,.11,.2,.22,'Piedra')
        g.box(0.,-.02,alto-.72,.09,.1,.12,'Piedra')
    out = r+.16
    torno(f,[(alto-.46,r-.05),(alto-.46,out+.03),(alto-.4,out+.03),(alto-.4,out)],'Piedra',n,tapa=False)
    torno(f,[(alto-.4,out),(alto-.04,out)],'Ladrillo',n,tapa=False)
    torno(f,[(alto-.04,out-.16),(alto-.04,out+.03),(alto+.01,out+.03),(alto+.01,out-.16)],'Piedra',n,tapa=False)
    torno(f,[(alto-.16,out-.02)],'Losa',n)
    w = 2*pi*out/almenas_
    for i in range(almenas_):
        g = f.child(0.,0.,0.,360.*(i+.5)/almenas_).child(0.,-out+.075)
        g.box(0.,0.,alto+.16,.56*w,.13,.32,'Ladrillo')
        g.box(0.,0.,alto+.335,.56*w+.05,.19,.05,'Piedra')
    for z,h_,a,vueltas in rombos_:                         # lozenges of dark and pale brick between the windows
        for v in vueltas:
            g = f.child(0.,0.,0.,v).child(0.,-r)
            for k,(share,mat) in enumerate(((1.,'Ladrillo oscuro'),(.5,'Ladrillo pálido'))):
                y = -.007-.004*k
                g.face([(-share*a,y,z),(0.,y,z-share*h_),(share*a,y,z),(0.,y,z+share*h_)],mat)
    if h:
        torno(f,[(alto-.2,r-.13),(alto+.12,r-.13)],'Ladrillo pálido',n,tapa=False)
        aguja(f,alto+.12,r-.02,h,n)
    for z,w,s,forma,vueltas,mats in ventanas:
        for j,v in enumerate(vueltas):
            hueco(f.child(0.,0.,0.,v).child(0.,-r-.004),0.,z,w,s,mats[j%len(mats)],forma,.055,.045)


def cadena(f, x, z0, z1, lado, hondo=.3):
    """Quoins of cut stone, long and short, on a corner that looks to the front."""
    n = round((z1-z0)/.24)
    for i in range(n):
        w = .34 if i%2 else .2
        f.box(x-lado*(w/2-.025),hondo/2-.025,z0+(z1-z0)*(i+.5)/n,w,hondo,.92*(z1-z0)/n,'Piedra')


def rombos(f, x0, x1, z0, z1, n, m, mat='Ladrillo oscuro'):
    """Diaper work: lozenges of dark brick, each a single face just clear of the wall."""
    a, b = (x1-x0)/n, (z1-z0)/m
    for i in range(n):
        for j in range(m):
            x, z = x0+a*(i+.5), z0+b*(j+.5)
            for u,v in ((0.,0.),(.5*a,.5*b)):
                if x+u < x1-.1*a and z+v < z1-.1*b:
                    f.face([(x+u,-.006,z+v-.3*b),(x+u+.3*a,-.006,z+v),(x+u,-.006,z+v+.3*b),(x+u-.3*a,-.006,z+v)],mat)




# --- The big castle ----------------------------------------------------------------------------

media, largo, tambor = 3.65, 6.2, .86     # half the distance between the turrets, the depth, and their radius
planta, noble, cornisa = .95, 2.75, 4.45  # heights of the floors and of the eaves


def buharda(f, w, h):
    """A stone dormer with a pointed gable in the foot of the mansard."""
    f.box(0.,.3,h/2,w,.6,h,'Piedra')
    f.face([(-w/2-.05,-.02,h),(w/2+.05,-.02,h),(0.,-.02,h+.8*w)],'Piedra')
    for s in (-1,1):
        face = [(s*(w/2+.07),-.05,h-.04),(0.,-.05,h+.84*w),(0.,.8,h+.84*w),(s*(w/2+.07),.8,h-.04)]
        f.face(face[::-1] if s > 0 else face,'Pizarra')
    f.lump(0.,-.03,h+.93*w,.045,.045,.08,'Piedra clara',n=6)
    hueco(f.child(0.,-.004),0.,.3*h,.5*w,.3*h,vidrios[3],'ojiva',.045,.05,'Piedra clara',n=4)


def chimenea(f, x, d, z, h, n=2):
    """A clustered chimney in the English manner: linked flues on a base, bands of pale brick, pots."""
    f.box(x,d,z+.25*h,.3*n+.08,.36,.5*h,'Ladrillo')
    f.box(x,d,z+.51*h,.3*n+.16,.44,.06,'Piedra')
    for i in range(n):
        u = x+.3*(i-(n-1)/2)
        torno(f,[(z+.5*h,.125),(z+.92*h,.125)],'Ladrillo oscuro' if i%2 else 'Ladrillo',8,pi/8,u,d,False)
        torno(f,[(z+.72*h,.12),(z+.72*h,.145),(z+.78*h,.145),(z+.78*h,.12)],'Ladrillo pálido',8,pi/8,u,d,False)
        torno(f,[(z+.9*h,.13),(z+.96*h,.17),(z+h,.17)],'Piedra',8,pi/8,u,d)
        f.tube((u,d,z+h),(u,d,z+1.12*h),.06,'Teja vieja',.05,n=7)


def reja(f, x, z, w, h):
    """The iron guard before a basement window."""
    n = round(w/.1)
    for i in range(n+1):
        f.box(x+w*(i/n-.5),-.06,z+h/2,.012,.012,h,'Hierro')
    for t in (.1,.9):
        f.box(x,-.06,z+t*h,w,.012,.014,'Hierro')


def balcón(f, x, z, w, sale=.3):
    """A stone slab on brackets with a wrought-iron railing."""
    f.box(x,-sale/2,z-.05,w,sale,.08,'Piedra')
    for s in (-1,1):
        f.box(x+s*.38*w,-.09,z-.17,.1,.18,.18,'Piedra')
    n = round(w/.11)
    for i in range(n+1):
        f.box(x+w*(i/n-.5)*.96,-sale+.03,z+.17,.016,.016,.34,'Hierro')
    for h in (.06,.34):
        f.box(x,-sale+.03,z+h,.98*w,.026,.022,'Hierro')
    for s in (-1,1):
        f.box(x+s*.475*w,-sale/2,z+.34,.022,sale-.06,.022,'Hierro')


def aplique(f, x, z, watts=0.):
    """A lantern on a scrolled bracket."""
    f.line([(x,0.,z+.1),(x,-.16,z+.2),(x,-.27,z+.12)],.012,'Hierro',n=4)
    f.tube((x,-.27,z-.1),(x,-.27,z+.06),.045,'Farol',.07,n=6)
    f.tube((x,-.27,z+.06),(x,-.27,z+.14),.09,'Hierro',.015,n=6)
    if watts:
        f.light('Aplique',(x,-.42,z),watts,.08,'ffc07a')


def escudo(f, x, z, w):
    """The arms of the marquis: a stone shield below a coronet."""
    f.prism([(x-w/2,z+.6*w),(x-w/2,z-.1*w),(x,z-.6*w),(x+w/2,z-.1*w),(x+w/2,z+.6*w)],-.08,.09,'Piedra clara')
    f.prism([(x-.36*w,z+.47*w),(x-.36*w,z-.06*w),(x,z-.42*w),(x,z+.47*w)],-.1,.03,'Rojo')
    f.prism([(x+.01*w,z+.47*w),(x+.01*w,z-.42*w),(x+.36*w,z-.06*w),(x+.36*w,z+.47*w)],-.1,.03,'Bronce')
    for i in range(5):
        f.box(x+.2*w*(i-2),-.06,z+.78*w,.1*w,.08,.26*w,'Bronce')
    f.box(x,-.06,z+.66*w,w,.09,.08*w,'Bronce')


def portada(f):
    """The gate tower: steps, a pointed doorway, a balcony below the great window, bartizans and battlements."""
    ancho, alto = 2.4, 5.45
    f.box(0.,.55,alto/2-.15,ancho,1.1,alto+.3,'Ladrillo')
    f.box(0.,.52,.32,ancho+.12,1.16,.86,'Granito')
    for z,h in ((planta-.1,.1),(noble-.24,.09),(4.98,.07)):
        f.box(0.,.52,z,ancho+.1,1.16,h,'Piedra')
    for s in (-1,1):
        cadena(f,s*ancho/2,planta,noble-.3,s)
        cadena(f,s*ancho/2,noble-.18,3.85,s)
        rombos(f.child(s*.86),-.2,.2,noble+.15,3.8,1,3)
        aplique(f,s*.84,2.05,7.)
    # The doorway: leaves of oak below leaded glass, inside three orders of stone and brick.
    z, w, s = planta, .84, .86
    puerta = arco(w,s,'ojiva',5)
    placa(f,-.212,-.014,z+s/2,.416,s,'Roble')
    placa(f,.212,-.014,z+s/2,.416,s,'Roble')
    luna(f,0.,-.014,z+s+.02,[(u,v-s) for u,v in puerta[1:-1]],'Vidriera ámbar')
    for k,(r,tone) in enumerate(((.21,'Plomo'),(.19,'Vidriera azul'),(.11,'Plomo'),(.095,'Vidriera rojo'))):
        f.face([(r*cos(pi*i/7),-.018-.003*k,z+s+.3+r*sin(pi*i/7)) for i in range(14)],tone)
    for a,b,sale,mat in ((0.,.08,.03,'Piedra clara'),(.08,.09,.075,'Piedra'),(.17,.07,.12,'Ladrillo pálido')):
        marco(f,0.,0.,z,w+2*a,s,'ojiva',b,sale,mat,6)
    f.box(0.,-.05,z+s+.03,w,.05,.05,'Piedra')
    # The great window over it, and the arms.
    balcón(f,0.,noble+.04,1.7,.36)
    gemela(f,0.,noble+.1,1.16,.72,('Vidriera azul','Vidriera ámbar','Vidriera turquesa','Vidriera violeta'),3)
    escudo(f,0.,4.98,.36)
    almenas(f,ancho+.14,alto,5)
    for s in (-1,1):
        almenas(f.child(s*(ancho/2),.55,0.,90.*s),1.1,alto,2)
    f.box(0.,.5,alto+.05,ancho-.2,1.,.06,'Losa')
    for s in (-1,1):                                       # slender turrets on corbels
        g = f.child(s*ancho/2,0.)
        torno(g,[(3.72,.03),(3.95,.13),(4.05,.17),(4.05,.21),(4.16,.21),(4.28,.27),(4.36,.27)],'Piedra',14)
        torno(g,[(4.35,.24),(6.5,.24)],'Ladrillo',14,tapa=False)
        for z in (4.9,5.4,5.9):
            torno(g,[(z,.23),(z,.262),(z+.05,.262),(z+.05,.23)],'Ladrillo pálido',14,tapa=False)
        torno(g,[(6.38,.24),(6.46,.31),(6.55,.31)],'Piedra',14)
        aguja(g,6.55,.33,1.3,14)
        for v in (-50.,0.,50.):
            hueco(g.child(0.,0.,0.,v).child(0.,-.243),0.,5.96,.1,.22,vidrios[3],'medio',.025,.025,n=3)
    # Steps up from the forecourt between low walls, with lanterns on their piers.
    for i in range(6):
        f.box(0.,-.17-.3*(5-i),planta-.158*(5-i)-.3,1.5,.34,.6,'Piedra' if i%2 else 'Piedra clara')
    f.box(0.,.03,planta-.3,1.5,.12,.592,'Piedra clara')
    for s in (-1,1):
        for i in range(3):
            f.box(s*.86,-.3-.56*i,.62-.23*i-.28,.2-.012*i,.6,1.1,'Ladrillo')
            f.box(s*.86,-.3-.56*i,1.19-.23*i-.28,.27,.62,.06,'Piedra')
        f.box(s*.86,-1.98,.36,.34,.34,.72,'Piedra')
        f.box(s*.86,-1.98,.74,.42,.42,.06,'Piedra clara')
        farola(f.child(s*.86,-1.98,.76),.85,0.)


def castillo_grande():
    f = Frame('Castillo grande',*del_eje(0.,0.),0.,giro)
    a, l, r = media, largo, tambor
    f.box(0.,l/2,cornisa/2-.1,2*a,l,cornisa+.2,'Ladrillo')
    f.box(0.,l/2,.2,2*a+.12,l+.12,1.1,'Granito')
    for z,h,o in ((planta-.1,.1,.1),(noble-.24,.09,.09)):
        f.box(0.,l/2,z,2*a+o,l+o,h,'Piedra')
    for z in (1.5,1.95,2.32,3.28,3.72):
        f.box(0.,l/2,z,2*a+.012,l+.012,.05,'Ladrillo pálido')
    f.box(0.,l/2,cornisa+.1,2*a-.3,l-.3,.1,'Losa')
    muro = 2*(a-r)-2.4                                     # front: one bay either side of the gate tower
    for s in (-1,1):
        g = f.child(s*(1.2+muro/4))
        w = muro/2
        hueco(g.child(0.,-.06),0.,.18,.46,.28,vidrios[4],'medio',.05,.04,'Piedra',False,3)
        reja(g.child(0.,-.06),0.,.2,.46,.44)
        cruzada(g,0.,planta+.2,.84,1.12,lambda q: 'Vidriera '+('verde','azul','turquesa','ámbar')[(q+1)//2+(s+1)])
        balcón(g,0.,noble+.02,1.16,.26)
        gemela(g,0.,noble+.08,.8,.52,(vidrios[5],vidrios[3],vidrios[2]))
        almenas(g,w,cornisa,3)
    g = f.child(a,l/2,0.,90.)                              # the right flank
    w = l-2*r
    for i in (-1,0,1):
        x = 1.36*i
        hueco(g.child(x,-.06),0.,.18,.42,.26,vidrios[3+i%2],'medio',.05,.04,'Piedra',False,3)
        cruzada(g,x,planta+.2,.76,1.12,lambda q: vidrios[(q+i)%5])
        gemela(g,x,noble+.08,.74,.52,(vidrios[(i+3)%6],vidrios[3],vidrios[4]))
    almenas(g,w,cornisa,8)
    almenas(f.child(-a,l/2,0.,-90.),w,cornisa,8)
    almenas(f.child(0.,l,0.,180.),2*(a-r),cornisa,9)
    portada(f.child(0.,-.7))
    tejado(f,-a+.42,a-.42,.42,l-.42,cornisa+.1,.56,6.35,6.95)
    for s in (-1,1):
        buharda(f.child(s*(1.2+muro/4),.5,cornisa+.12),.66,.98)
    for i in (-1,1):
        buharda(f.child(a-.5,l/2+1.*i,cornisa+.12,90.),.62,.94)
    chimenea(f,1.85,2.1,5.6,2.,3)
    chimenea(f,-2.15,4.3,5.6,2.05,2)
    chimenea(f,2.3,4.7,5.6,1.9,2)
    # The four turrets. The windows look round the drum, narrower towards the top.
    piedra, pálido = 'Piedra', 'Ladrillo pálido'
    bandas = [(planta-.157,.115,.05,piedra),(noble-.292,.105,.05,piedra),(cornisa-.02,.09,.05,piedra)]
    bandas += [(z,.055,.012,pálido) for z in (1.36,1.72,2.08,3.02,3.36,3.7,4.04,4.84,5.12)]
    for i,(x,d) in enumerate(((-a,0.),(a,0.),(-a,l),(a,l))):
        g = f.child(x,d)
        vueltas = (-62.,0.,62.)
        torreón(g,r,6.05,2.05,bandas=bandas,ventanas=(
            (planta+.32,.3,.66,'ojiva',vueltas,(vidrios[4],'Vidriera '+('azul','ámbar','verde','turquesa')[i],vidrios[5])),
            (noble+.22,.26,.62,'herradura',vueltas,(vidrios[3],vidrios[5],vidrios[3])),
            (4.72,.17,.26,'medio',(-62.,-31.,0.,31.,62.),(vidrios[2],vidrios[3],vidrios[1])))[0 if i < 2 else 1:],
            rombos_=[(z,.125,.12,(-88.,-31.,31.,88.)) for z in (1.215,1.57,1.93,2.29,3.2,3.555,3.895)])
    # A stair turret that rises through the roof, higher than all the rest.
    g = f.child(-1.42,1.7)
    torno(g,[(4.6,.46),(7.7,.46)],'Ladrillo',20,tapa=False)
    for z,h,o,mat in ((6.95,.08,.05,piedra),(7.2,.05,.012,pálido),(7.38,.05,.012,pálido)):
        torno(g,[(z,.44),(z,.46+o),(z+h,.46+o),(z+h,.44)],mat,20,tapa=False)
    torno(g,[(7.6,.45),(7.74,.56),(7.8,.56),(7.8,.54),(8.02,.54),(8.02,.57),(8.07,.57)],'Piedra',20)
    for i in range(8):
        e = g.child(0.,0.,0.,45.*i+22.5).child(0.,-.49)
        e.box(0.,0.,8.17,.22,.1,.22,'Ladrillo')
        e.box(0.,0.,8.3,.26,.14,.04,'Piedra')
    aguja(g,8.06,.43,1.9,16,veleta=.32)
    for v in (-40.,30.):
        hueco(g.child(0.,0.,0.,v).child(0.,-.464),0.,7.08,.13,.3,vidrios[5],'ojiva',.035,.035,n=3)
    # Lamps: the front glows from the foot, the windows from within.
    for x,d,z,w,a in ((-4.4,-5.3,.5,150.,-2.9),(4.5,-5.3,.5,150.,3.1),(0.,-5.6,.4,120.,0.),(-1.9,-1.5,.2,26.,-2.1),(1.9,-1.5,.2,26.,2.1)):
        foco(f,'Foco del castillo',(x,d,z),w,.3,'ffb46a',(a,.2,3.9))
    foco(f,'Foco del castillo',(8.,1.6,.9),62.,.3,'ffb46a',(3.9,2.8,3.4))
    foco(f,'Foco del castillo',(1.6,2.2,7.3),16.,.2,'ffb46a',(-1.2,1.7,8.4))
    x, d = del_eje(a,0.)
    f.tube((a,0.,8.1),(a,0.,10.35),.028,'Aluminio',.018,n=6)
    f.lump(a,0.,10.38,.045,.045,.045,'Bronce',n=6)
    tricolour('Bandera',x+.02,d,10.3,1.25,['c60b1e']*2+['ffc400']*5+['c60b1e']*2,.12)


# --- The small castle ----------------------------------------------------------------------------

def castillo_pequeño():
    """The former chapel of San José: square, with a turret at every corner and a belfry over its door."""
    f = Frame('Castillo pequeño',*capilla)
    a, l, r, h = 1.32, 2.64, .43, 3.05
    f.box(0.,l/2,h/2-.2,2*a,l,h+.4,'Ladrillo')
    f.box(0.,l/2,0.,2*a+.1,l+.1,.9,'Granito')
    f.box(0.,l/2,1.98,2*a+.08,l+.08,.08,'Piedra')
    for z in (.8,1.12,1.44,1.76,2.3,2.56):
        f.box(0.,l/2,z,2*a+.012,l+.012,.045,'Ladrillo pálido')
    w = 2*(a-r)
    for x,d,v in ((0.,0.,0.),(a,l/2,90.),(0.,l,180.),(-a,l/2,-90.)):
        almenas(f.child(x,d,0.,v),w,h,5,.24,.14)
    f.box(0.,l/2,h+.04,2*a-.3,l-.3,.08,'Losa')
    tejado(f,-a+.3,a-.3,.3,l-.3,h+.06,.34,3.95,4.25)
    # The front: a pointed door in two orders, a rose of coloured glass, the bell gable.
    puerta = arco(.56,.56,'ojiva',5)
    luna(f,0.,-.064,.45,puerta,'Roble')
    for o,b,sale,mat in ((0.,.07,.09,'Piedra clara'),(.07,.07,.13,'Piedra')):
        marco(f,0.,0.,.45,.56+2*o,.56,'ojiva',b,sale,mat,5)
    for i in range(3):
        f.box(0.,-.2-.2*(2-i),.45-.15*(2-i)-.2,.9+.16*(2-i),.4,.4,'Piedra')
    f.face([(.33*cos(2*pi*i/16),-.03,2.42+.33*sin(2*pi*i/16)) for i in range(16)],'Piedra')
    for i in range(6):
        u, v = .2*cos(pi*i/3+pi/6), .2*sin(pi*i/3+pi/6)
        f.face([(u+.085*cos(pi*j/4),-.038,2.42+v+.085*sin(pi*j/4)) for j in range(8)],'Vidriera '+('azul','rojo','ámbar','verde','violeta','turquesa')[i])
    f.face([(.075*cos(pi*j/4),-.038,2.42+.075*sin(pi*j/4)) for j in range(8)],'Vidriera ámbar')
    for i in range(16):
        u, v = [(cos(2*pi*(i+k)/16),sin(2*pi*(i+k)/16)) for k in (0,1)]
        for p,q,y in ((.33,.42,-.09),):
            f.face([(p*u[0],y,2.42+p*u[1]),(q*u[0],y,2.42+q*u[1]),(q*v[0],y,2.42+q*v[1]),(p*v[0],y,2.42+p*v[1])],'Piedra')
            f.face([(q*u[0],y,2.42+q*u[1]),(q*u[0],0.,2.42+q*u[1]),(q*v[0],0.,2.42+q*v[1]),(q*v[0],y,2.42+q*v[1])],'Piedra')
            f.face([(p*v[0],y,2.42+p*v[1]),(p*v[0],0.,2.42+p*v[1]),(p*u[0],0.,2.42+p*u[1]),(p*u[0],y,2.42+p*u[1])],'Piedra')
    for x in (-.62,.62):
        hueco(f,x,.95,.17,.5,'Vidriera azul','ojiva',.04,.045,n=4)
    g = f.child(0.,.06)
    for x in (-.4,.4):
        g.box(x,0.,h+.62,.26,.3,.8,'Ladrillo')
    g.box(0.,0.,h+.3,1.09,.32,.16,'Ladrillo')
    g.box(0.,0.,h+1.08,1.16,.36,.08,'Piedra')
    g.prism([(-.56,h+1.12),(.56,h+1.12),(0.,h+1.52)],-.16,.32,'Ladrillo')
    for s in (-1,1):
        g.beam((s*.62,0.,h+1.1),(0.,0.,h+1.56),.07,.38,'Piedra')
    for (p,z0),(q,z1) in zip(((.07,.98),(.12,.9),(.14,.68)),((.12,.9),(.14,.68),(.2,.56))):
        g.tube((0.,0.,h+z0),(0.,0.,h+z1),p,'Bronce',q,n=9)
    g.box(0.,0.,h+1.02,.5,.08,.06,'Roble')
    g.box(0.,0.,h+1.78,.035,.035,.5,'Hierro')
    g.box(0.,0.,h+1.86,.2,.035,.035,'Hierro')
    g = f.child(a,l/2,0.,90.)
    for x in (-.52,0.,.52):
        hueco(g,x,.95,.2,.6,'Vidriera '+('verde','ámbar','rojo')[round(x/.52)+1],'ojiva',.045,.045,n=4)
    bandas = [(.62,.07,.04,'Piedra'),(1.94,.08,.04,'Piedra'),(3.06,.07,.03,'Piedra')]+[(z,.045,.01,'Ladrillo pálido') for z in (.96,1.28,1.6,2.28,2.6)]
    for x,d in ((-a,0.),(a,0.),(-a,l),(a,l)):
        torreón(f.child(x,d),r,3.98,1.3,18,bandas,((1.1,.14,.36,'ojiva',(-50.,0.,50.),(vidrios[4],'Vidriera ámbar',vidrios[3])),
                                                   (2.4,.12,.3,'herradura',(-50.,0.,50.),(vidrios[3],vidrios[5],vidrios[2]))),7,.5,[(z,.1,.085,(-25.,25.,80.)) for z in (1.142,1.462,1.79,2.46)])
    foco(f,'Foco de la capilla',(-1.6,-2.6,.95),46.,.25,'ffb870',(-.6,.2,2.4))
    foco(f,'Foco de la capilla',(1.6,-2.4,.95),36.,.25,'ffb870',(.7,.2,2.2))


capilla = -3.35, 8.1, 0., -14.            # the small castle: place and turn


# --- Planting --------------------------------------------------------------------------------------

def mechón(f, x, d, z, rx, rz, family, tone, rng, n=20, k=1., core=.74):
    """A tuft of a crown: a shaded core inside loose leaves, the palest on top."""
    f.lump(x,d,z,core*rx,core*rx,.95*core*rz,'%s %d'%(family,max(0,tone-1)),rng,n=7,bands=4)
    start = rng.uniform(0.,2.*pi)
    for i in range(n):
        a, v, r = start+2.39996*i, 1.84*(i+rng.uniform(.1,.9))/n-.84, rng.uniform(.68,.94)
        u, hue = r*sqrt(max(0.,1.-v*v)), tone+round(1.5*v)+rng.choice((-1,0,0,1))
        for j in (-1,0,1):
            leaf(f,(x+rx*u*cos(a),d+rx*u*sin(a),z+rz*v*r),k*rx*rng.uniform(.24,.4),.16*k*rx,a+.8*j,rz*(.26*v+rng.uniform(-.2,.2)),
                 '%s %d'%(family,max(0,min(6,hue+(j == 0)))))


def almohada(f, x, d, z, rx, rz, tone, rng, n):
    """A cushion of pine needles: dark below, with short upright tufts on top."""
    f.lump(x,d,z,.92*rx,.92*rx,.8*rz,'Pino %d'%max(0,tone-2),rng,n=11,bands=6)
    for i in range(round(.4*n)):
        a = 2*pi*(i+rng.random())/round(.4*n)
        leaf(f,(x+.84*rx*cos(a),d+.84*rx*sin(a),z+rng.uniform(-.3,.2)*rz),rx*rng.uniform(.16,.27),.055*rx,a+rng.uniform(-.7,.7),
             -rz*rng.uniform(.0,.3),'Pino %d'%max(0,min(6,tone-rng.choice((0,1,1,2)))))
    for i in range(n):
        a, q = 2.39996*i+rng.uniform(-.2,.2), rx*sqrt((i+.5)/n)
        h = rz*.74*sqrt(max(0.,1.-(q/rx)**2))
        for j in (-1,0,1):
            leaf(f,(x+q*cos(a),d+q*sin(a),z+h-.05*rx),rx*rng.uniform(.13,.24),.05*rx,a+1.1*j+rng.uniform(-.4,.4),rz*rng.uniform(.12,.42),
                 'Pino %d'%max(0,min(6,tone+round(1.9*h/rz-.8)+rng.choice((-1,0,0,1)))))


def pino(name, x, d, h, r, rng, fine=70):
    """An umbrella pine: a bare, slightly bent trunk that forks high up under a flat, dense crown."""
    f = Frame(name+' • troncos',x,d,suelo(x,d),rng.uniform(-50.,50.))
    lean = rng.uniform(.05,.14)*h
    way = [(0.,0.,-.1),(.12*lean,.02*h,.2*h),(.42*lean,.03*h,.4*h),(.8*lean,.0,.58*h)]
    for i,(a,b) in enumerate(zip(way,way[1:])):
        f.tube(a,b,h*(.043-.006*i),'Corteza pino',h*(.037-.006*i),n=8)
    crown = f.child(name='Pinus pinea • '+name)
    first, count = len(crown.parts.faces), 15
    for i in range(count):
        a, t = 2.39996*i+rng.uniform(-.2,.2), (i+.12)/count
        q, s = .72*r*sqrt(t), r*rng.uniform(.34,.42)
        x, y, z = lean+q*cos(a), q*sin(a), h*(.9-.17*t**1.3)+rng.uniform(-.015,.015)*h
        if i%2 == 0:
            mid = lean*.9+.45*q*cos(a), .45*q*sin(a), .7*h
            f.tube(way[-1],mid,.019*h,'Corteza pino',.013*h,n=5)
            f.tube(mid,(x,y,z-.2*s),.013*h,'Corteza pino',.006*h,n=4)
        almohada(crown,x,y,z,s,.62*s,rng.choice((3,4,4,5,5)),rng,fine)
    crown.finish_crown(first)


def arbol(name, x, d, h, r, family, rng, count=6, flat=.85, corteza='Corteza', leaves=30, z=None, k=.82, tone=(2,2,3,3,4), core=.74):
    """A broadleaf tree: a forked trunk under a crown of tufts."""
    f = Frame(name+' • troncos',x,d,suelo(x,d) if z is None else z)
    lean, middle = rng.uniform(-.03,.03)*h, h-r*flat*.9
    fork = lean, 0., .4*h
    f.tube((0.,0.,-.06),fork,.026*h+.006,corteza,.018*h,n=6)
    for i in range(3):
        a = 2.1*i+rng.random()
        f.tube(fork,(lean+.4*r*cos(a),.4*r*sin(a),middle),.014*h,corteza,.006*h,n=3)
    crown = f.child(lean,0.,0.,name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.15)/count)
        s = r*rng.uniform(.48,.6)
        mechón(crown,q*cos(a),q*sin(a),middle+(.36*r-.74*q)*flat+rng.uniform(-.06,.06)*r,s,s*flat*1.05,family,rng.choice(tone),rng,leaves,k,core)
    crown.finish_crown(first)


def ciprés(name, x, d, h, rng, z=None):
    f = Frame(name+' • troncos',x,d,suelo(x,d) if z is None else z)
    f.tube((0.,0.,-.06),(0.,0.,.3*h),.024*h,'Corteza',.016*h,n=5)
    crown = f.child(name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    for i in range(17):
        t = (i+.5)/17
        s = h*(.098*sin(pi*min(1.,.2+.8*t))**.75+.014)
        mechón(crown,.016*h*cos(2.4*i),.016*h*sin(2.4*i),h*(.06+.91*t),s,.078*h,'Ciprés',rng.choice((1,2,2,3)),rng,20,.8,.66)
    crown.finish_crown(first)


def rosal(g, x, d, z, r, rng, tono, n=5):
    """A bush rose: a low mound of leaves with open blossoms on top."""
    g.lump(x,d,z+.55*r,r,r,.62*r,'Rosal %d'%rng.choice((2,3,3,4)),rng,n=6,bands=3)
    for i in range(n):
        a, q = 2.39996*i+rng.random(), r*(.18+.8*sqrt((i+.5)/n))
        g.lump(x+q*cos(a),d+q*sin(a),z+r*(1.24-.5*(q/r)**2)+rng.uniform(-.02,.03),.41*r,.41*r,.26*r,'Flor '+tono,rng,n=5,bands=2)


def boj(g, points, w, h, rng):
    """A clipped hedge of box along local points."""
    for a,b in zip(points,points[1:]):
        l = hypot(b[0]-a[0],b[1]-a[1])
        n, turn = max(1,round(l/.3)), degrees(atan2(b[1]-a[1],b[0]-a[0]))
        for i in range(n):
            t = (i+.5)/n
            e = g.child(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),0.,turn)
            e.box(0.,0.,.5*h,l/n+.004,w*rng.uniform(.9,1.),h*rng.uniform(.93,1.),'Boj %d'%rng.choice((1,2,2)))
            for _ in range(4):
                e.lump(rng.uniform(-.13,.13),rng.uniform(-.36,.36)*w,h*rng.uniform(.86,.98),.3*w+.02,.3*w,.22*h+.01,'Boj %d'%rng.choice((2,3,3,4,5)),rng,n=5,bands=2)


def trepadora(g, x, d, z, rx, rz, rng, tono, n=11, m=15):
    """A tuft of a climbing rose: leaves over a shaded core, thick with blossom."""
    g.lump(x,d,z,.72*rx,.72*rx,.7*rz,'Rosal 1',rng,n=6,bands=3)
    for i in range(n):
        a, v = 2.39996*i+rng.random(), 1.8*(i+.5)/n-.8
        u = sqrt(max(0.,1.-v*v))*rng.uniform(.7,.95)
        for j in (-1,1):
            leaf(g,(x+rx*u*cos(a),d+rx*u*sin(a),z+.85*rz*v),.46*rx,.2*rx,a+.6*j,rz*rng.uniform(-.2,.3),'Rosal %d'%rng.choice((2,3,3,4,5)))
    for i in range(m):
        a, v = 2.39996*i+1., 1.7*(i+rng.random())/m-.7
        u = sqrt(max(0.,1.-v*v))
        s = rng.uniform(.13,.2)*rx+.012
        g.lump(x+rx*u*cos(a),d+rx*u*sin(a),z+rz*v,s,s,.8*s,'Flor '+tono,rng,n=5,bands=2)


def rosal_alto(f, g, x, d, h, rng, tono):
    """A standard rose: a bare stem with a ball of blossom."""
    f.tube((x,d,0.),(x,d,h),.018,'Corteza',.014,n=4)
    trepadora(g,x,d,h+.1,.24,.21,rng,tono,8,16)


# --- People and street furniture ---------------------------------------------------------------------

ropa = 'Blanco','Blanco','Azul','Rojo','Amarillo','Verde','Celeste','Rosa','Lila','Marino','Naranja','Beige','Gris'


def persona(f, rng, h=.55):
    h *= rng.uniform(.9,1.08)
    coat = rng.choice(ropa)
    legs, skin = rng.choice(('Marino','Marino','Gris oscuro','Beige','Sombra','Azul')), rng.choice(('Piel','Piel','Piel oscura'))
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


def sentado(f, rng, h=.55):
    """Somebody on a bench or a rim, with the legs to the front."""
    coat, legs, skin = rng.choice(ropa), rng.choice(('Marino','Gris oscuro','Beige','Azul')), rng.choice(('Piel','Piel','Piel oscura'))
    for s in (-1,1):
        f.tube((s*.05*h,0.,.05*h),(s*.06*h,-.24*h,.06*h),.05*h,legs,n=4)
        f.tube((s*.06*h,-.24*h,.06*h),(s*.06*h,-.27*h,-.24*h),.036*h,skin,n=3)
    f.tube((0.,0.,.0),(0.,.03*h,.4*h),.1*h,coat,.11*h,n=6)
    f.lump(0.,.02*h,.5*h,.065*h,.07*h,.085*h,skin,n=6)
    f.lump(0.,.04*h,.535*h,.072*h,.072*h,.07*h,rng.choice(('Pelo','Pelo','Pelo claro','Gris')),n=6)


def gente(name, spots, rng, h=.55, z=None):
    """Couples and small groups around (x, d, how many)."""
    f = Frame('Gente • '+name)
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        for i in range(count):
            r = (i-(count-1)*.5)*.62*h
            u, v = x+r*cos(a)+rng.uniform(-.1,.1)*h, d+r*sin(a)+rng.uniform(-.1,.1)*h
            persona(f.child(u,v,suelo(u,v)+.04 if z is None else z,rng.uniform(0.,360.)),rng,h if i < 2 or rng.random() < .5 else .68*h)


def farola(f, h=1.5, watts=0., arms=1):
    """A wrought-iron lamp post with a lantern, or with two on scrolls."""
    f.tube((0.,0.,0.),(0.,0.,.14),.055,'Hierro',.035,n=6)
    f.tube((0.,0.,.14),(0.,0.,h),.022,'Hierro',.016,n=5)
    for s in (-1,1) if arms == 2 else (0,):
        x, z = s*.2, h-(.04 if s else 0.)
        if s:
            f.line([(0.,0.,h-.26),(.12*s,0.,h-.14),(x,0.,z)],.012,'Hierro',n=4)
        f.tube((x,0.,z),(x,0.,z+.15),.045,'Farol',.07,n=6)
        f.tube((x,0.,z+.15),(x,0.,z+.23),.085,'Hierro',.015,n=6)
    if arms == 2:
        f.tube((0.,0.,h),(0.,0.,h+.12),.016,'Hierro',.004,n=5)
    if watts:
        f.light('Farola',(0.,-.18,h-.08),watts,.08,'ffc583')


def banco(f, rng=None, k=.86):
    """A slatted park bench, seen from its front, now and then with somebody on it."""
    for i in range(3):
        f.box(0.,k*(-.09+.085*i),k*.24,k*.98,k*.065,k*.03,'Madera')
    for i in range(2):
        f.box(0.,k*.13,k*(.36+.1*i),k*.98,k*.025,k*.075,'Madera')
    for s in (-1,1):
        f.box(s*k*.38,k*.01,k*.12,k*.04,k*.24,k*.23,'Hierro')
    for s in (-1,1):
        if rng and rng.random() < .5:
            sentado(f.child(.2*s,-.02,.215,0.,'Gente • bancos'),rng)


def ciclista(f, h, rng):
    """A cyclist riding towards +x."""
    for x in (-.32,.32):
        f.tube((x*h,-.012*h,.2*h),(x*h,.012*h,.2*h),.2*h,'Goma',n=12)
        f.tube((x*h,-.022*h,.2*h),(x*h,.022*h,.2*h),.155*h,'Gris',n=12)
    f.line([(-.32*h,0.,.2*h),(-.08*h,0.,.55*h),(.26*h,0.,.57*h),(.32*h,0.,.2*h)],.02*h,rng.choice(('Rojo','Azul','Naranja')),n=4)
    for s in (-1,1):
        f.line([(-.1*h,s*.05*h,.68*h),(.1*h,s*.06*h,.52*h),(.02*h,s*.06*h,(.26-.08*s)*h)],.045*h,'Marino',n=5)
        f.tube((.04*h,s*.09*h,h),(.25*h,s*.1*h,.7*h),.03*h,'Piel',n=4)
    f.tube((-.1*h,0.,.64*h),(.02*h,0.,1.06*h),.1*h,rng.choice(('Blanco','Amarillo','Rojo')),.12*h,n=7)
    f.lump(.05*h,0.,1.17*h,.075*h,.07*h,.085*h,'Piel',n=7)
    f.lump(.04*h,0.,1.22*h,.09*h,.08*h,.06*h,rng.choice(('Blanco','Rojo','Amarillo')),n=7)


def cinta(name, line, w, mat, lift=.04):
    """A path over the ground along a sampled line, with an edge on both sides."""
    f = Frame(name)
    n = 4 if w > .5 else 1
    edges = [[al_lado(p,(k/n-.5)*w) for k in range(n+1)] for p in line]
    for a,b in zip(edges,edges[1:]):
        for i in range(n):
            f.face([(*q,suelo(*q)+lift) for q in (a[i+1],b[i+1],b[i],a[i])],mat)
        for p,q in ((a[0],b[0]),(b[n],a[n])):
            f.face([(*p,suelo(*p)+lift),(*p,suelo(*p)-.08),(*q,suelo(*q)-.08),(*q,suelo(*q)+lift)],mat)


# --- The terrace -------------------------------------------------------------------------------------

muro_q, escalera = -7.05, 1.75            # the back of the terrace wall, and half the width of its stairs


def copa(f, g, x, d, z, k, rng, tono):
    """A stone vase with roses."""
    torno(f,[(z,.13*k),(z+.05*k,.13*k),(z+.1*k,.05*k),(z+.16*k,.05*k),(z+.3*k,.17*k),(z+.4*k,.2*k),(z+.42*k,.2*k)],'Piedra clara',12,x=x,d=d)
    trepadora(g,x,d,z+.54*k,.22*k,.17*k,rng,tono,7,14)


def terraza_alta(rng):
    """The forecourt between the castles and the wall: gravel, roses along the front, clipped yews, benches and lanterns."""
    f, g = Frame('Terraza',*del_eje(0.,0.),0.,giro), Frame('Terrace flowers • terraza',*del_eje(0.,0.),0.,giro)
    f.shape([(p,q,z) for z in (-.1,.035) for p,q in ((-6.6,-6.3),(7.6,-6.3),(7.6,-1.05),(-6.6,-1.05))],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(3,0,4,7),(2,3,7,6)],'Gravilla')
    f.box(0.,-6.675,-.034,3.9,.75,.13,'Gravilla')
    for s in (-1,1):                                       # lawns with a border of roses, one on each side of the steps
        x, w = s*3.95, 4.3
        f.box(x,-3.1,.05,w,2.1,.16,'Losa clara')
        f.box(x,-3.1,.09,w-.2,1.9,.12,'Pradera')
        b = g.child(x,-3.1,.14)
        for i in range(12):
            for j in (-1,1):
                rosal(b,(i-5.5)*.33,.78*j,0.,.16,rng,('blanco','pálido')[i%2] if s < 0 else ('pálido','blanco')[i%2])
        for u in (-1.35,0.,1.35):
            h = 1.02 if u else 1.34
            torno(b.child(name='Clipped hedges • tejos'),[(0.,.3),(.06,.36),(.5*h,.23),(h,.02)],'Boj 1',12,x=u,d=0.)
            for i in range(26):
                t = (i+.5)/26
                r = .36*(1.-t)+.02
                b.child(name='Clipped hedges • tejos').lump(u+r*cos(2.4*i),r*sin(2.4*i),h*t*.96+.05,.09,.09,.08,'Boj %d'%rng.choice((2,2,3,4)),rng,n=5,bands=2)
    for i in range(20):                                    # against the walls
        p = (i-9.5)*.38
        if abs(p) > 1.6 and not 2.6 < abs(p) < 4.6:
            rosal(g,p,-.35 if abs(p) < 2.6 else -.5,.0,.19,rng,'rojo' if i%3 else 'coral',6)
    # The wall towards the garden: piers, a stone balustrade, panels of brick, climbing roses.
    q, alto = muro_q, .42
    for a,b in ((izquierda,-escalera),(escalera,derecha)):
        n = round((b-a)/2.12)
        f.box((a+b)/2,q-.15,bajo/2-.12,b-a,.3,-bajo+.24,'Ladrillo')
        f.box((a+b)/2,q-.15,bajo+.1,b-a,.4,.34,'Granito')
        f.box((a+b)/2,q-.15,.03,b-a,.42,.07,'Piedra')
        f.box((a+b)/2,q-.15,alto+.03,b-a,.24,.07,'Piedra')
        for i in range(n+1):
            x = a+(b-a)*i/n
            f.box(x,q-.17,-.35,.34,.4,1.85,'Ladrillo')
            f.box(x,q-.17,.61,.44,.5,.07,'Piedra')
            if i%2 == (0 if a > 0 else n%2):
                copa(f,g,x,q-.17,.645,.9,rng,('rosa','blanco','coral')[i%3])
            else:
                f.lump(x,q-.17,.76,.13,.13,.13,'Piedra clara',n=9,bands=5)
        k = round((b-a)/.155)
        for i in range(k):
            x = a+(b-a)*(i+.5)/k
            if min(abs(x-a-(b-a)*j/n) for j in range(n+1)) > .2:
                f.tube((x,q-.15,.06),(x,q-.15,alto),.038,'Piedra',.026,n=5)
        for i in range(n):
            x, w = a+(b-a)*(i+.5)/n, (b-a)/n-.7
            marco(f.child(0.,q-.3),x,0.,bajo+.34,w,.42,'rebajado',.06,.03,'Ladrillo pálido')
            tono = ('rosa','rojo','blanco','rosa','melocotón')[(i+(a > 0))%5]
            for j in range(6):
                trepadora(g,x+w*(rng.random()-.5),q-.4,bajo+.2+rng.uniform(.1,1.35),.27,.22,rng,tono,9,13)
    # The stairs, with glass globes on their lower piers.
    for i in range(9):
        f.box(0.,q-.15-.3*i,-.139*i-.308,2*escalera-.2,.32,.64,'Piedra clara' if i%2 else 'Piedra')
    for s in (-1,1):
        x = s*(escalera+.02)
        for i in range(5):
            f.box(x,q-.42-.5*i,-.25*i-.32,.26,.5,1.1,'Ladrillo')
            f.box(x,q-.42-.5*i,-.25*i+.26,.34,.52,.07,'Piedra')
        f.box(x,q-2.92,bajo+.42,.42,.42,1.,'Piedra')
        f.box(x,q-2.92,bajo+.95,.5,.5,.07,'Piedra clara')
        f.lump(x,q-2.92,bajo+1.24,.27,.27,.27,cristales['turquesa' if s < 0 else 'ámbar'],n=16,bands=9)
    for x in (-9.4,-4.6,5.4):
        foco(f,'Foco del muro',(x,-9.6,bajo+.25),26.,.25,'ffb870',(x,-7.4,-.2),evening=.02,dawn=.1)
    for x,d,w in ((-1.95,-5.85,14.),(1.95,-5.85,14.),(-6.1,-5.6,12.),(6.9,-5.4,12.)):
        farola(f.child(x,d,.035),1.6,w,2)
    for x in (-5.1,-3.4,3.6,5.3):
        banco(f.child(x,-5.75,.035,180.),rng)


# --- The rose garden -----------------------------------------------------------------------------------

plaza, radio = -14.55, 4.45               # the round square: its middle on the axis, and its radius
canal = -20.9, -34.5, .74                 # the long basin: both ends and half its width
filas = [-22.05-3.95*i for i in range(4)] # the beds beside it


def jardín(name):
    return Frame(name,*del_eje(0.,0.),bajo,giro)


def arriate(x, d, w, l, dibujo, tonos, rng):
    """A bed of roses inside a low hedge of box. dibujo gives the colour at a place in the bed, from -1 to 1 both ways."""
    f, g = jardín('Arriates').child(x,d), jardín('Terrace flowers • rosaleda').child(x,d)
    f.box(0.,0.,.06,w,l,.14,'Losa clara')
    f.box(0.,0.,.1,w-.14,l-.14,.1,'Tierra')
    a, b = w/2-.16, l/2-.16
    boj(jardín('Clipped hedges • boj').child(x,d,.14),[(-a,-b),(a,-b),(a,b),(-a,b),(-a,-b)],.17,.2,rng)
    n, m = round((2*a-.2)/.345), round((2*b-.2)/.345)
    for i in range(n):
        for j in range(m):
            u, v = 2*(i+.5)/n-1, 2*(j+.5)/m-1
            rosal(g,(a-.1)*u+rng.uniform(-.03,.03),(b-.1)*v+rng.uniform(-.03,.03),.15,rng.uniform(.15,.185),rng,tonos[dibujo(u,v)%len(tonos)],6)
    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
        rosal_alto(f.child(z=.15),g.child(z=.15),(a-.34)*u,(b-.34)*v,.62,rng,tonos[-1])


def rosaleda(rng):
    """The beds in eight colours beside the long basin, and four curved ones round the fountain."""
    f = jardín('Paseos')
    rim = [(radio*cos(2*pi*i/56),plaza+radio*sin(2*pi*i/56)) for i in range(56)]
    f.face([(p,q,.04) for p,q in rim],'Gravilla')
    for a,b in zip(rim,rim[1:]+rim[:1]):
        f.face([(*b,.04),(*a,.04),(*a,-.12),(*b,-.12)],'Losa clara')
    for z,loop in ((.048,((-7.1,-36.2),(7.1,-36.2),(7.1,-18.7),(-7.1,-18.7))),):
        f.face([(p,q,z) for p,q in loop],'Gravilla')
        for a,b in zip(loop,loop[1:]+loop[:1]):
            f.face([(*a,z),(*a,-.12),(*b,-.12),(*b,z)],'Losa clara')
    diagonal, rombo, aspa, orla = (lambda u,v: int((u+v+4.)/.72)), (lambda u,v: int(abs(u)+abs(v) < .78)), (lambda u,v: int(abs(abs(u)-abs(v)) > .3)), (lambda u,v: int(max(abs(u),abs(v)) < .62))
    colores = ((rombo,('rojo','blanco')),(orla,('amarillo','rojo')),(diagonal,('rosa','blanco')),(aspa,('blanco','rojo')),
               (orla,('lila','blanco')),(diagonal,('naranja','blanco')),(rombo,('granate','rosa')),(aspa,('amarillo','lila')))
    for i,q in enumerate(filas):
        for s in (-1,1):
            arriate(s*3.72,q,2.72,3.25,*colores[2*i+(s > 0)],rng)
    g = jardín('Crown clusters • naranjos')
    for p,q in ((5.62,-20.05),(5.62,-24.02),(5.62,-27.98),(5.62,-31.92),(5.62,-35.75),(1.8,-19.7),(-1.8,-19.7),(1.8,-35.75),(-1.8,-35.75)):
        naranjo(f,g,p,q,rng)
    for q in (-24.02,-27.98,-31.92):
        for p in (-2.05,2.05):
            farola(f.child(p,q,.05),1.3,15.)
    # Four arcs of roses round the fountain, each in two rings of colour.
    s, g, h = jardín('Arriates').child(0.,plaza), jardín('Terrace flowers • rosaleda').child(0.,plaza), jardín('Clipped hedges • boj').child(0.,plaza,.12)
    r0, r1, medio = 2.62, 3.72, radians(31.)
    for k,(uno,dos) in enumerate((('blanco','rosa'),('amarillo','rojo'),('pálido','lila'),('melocotón','coral'))):
        mid = pi/4+k*pi/2
        way = [mid+medio*(2*i/10-1) for i in range(11)]
        for a,b in zip(way,way[1:]):
            c = [(r*cos(t),r*sin(t)) for r,t in ((r0,a),(r1,a),(r1,b),(r0,b))]
            s.shape([(*p,z) for z in (-.02,.14) for p in c],[(4,5,6,7),(0,3,7,4),(1,5,6,2)][:1]+[(3,0,4,7),(1,2,6,5)],'Losa clara')
        for t in (way[0],way[-1]):
            c = [(r*cos(t),r*sin(t)) for r in (r0,r1)]
            face = [(*c[0],-.02),(*c[1],-.02),(*c[1],.14),(*c[0],.14)]
            s.face(face if t == way[0] else face[::-1],'Losa clara')
        ring = [((r0+.1)*cos(t),(r0+.1)*sin(t)) for t in way]+[((r1-.1)*cos(t),(r1-.1)*sin(t)) for t in way[::-1]]
        boj(h,ring+ring[:1],.15,.17,rng)
        for r,n,tono in ((r0+.36,9,uno),(r0+.7,11,dos)):
            for i in range(n):
                t = mid+(medio-.1)*(2*(i+.5)/n-1)
                rosal(g,r*cos(t),r*sin(t),.14,.165,rng,tono,6)


def contorno(q0, q1, r, n=7):
    """The outline of a basin with round ends, counterclockwise."""
    return [(r*cos(t),q0-r+r*sin(t)) for t in (pi*i/n for i in range(n+1))]+[(r*cos(t),q1+r+r*sin(t)) for t in (pi+pi*i/n for i in range(n+1))]


def brocal(f, dentro, fuera, lo, hi, mat='Piedra'):
    """A stone rim between two outlines."""
    n = len(dentro)
    for i in range(n):
        j = (i+1)%n
        f.face([(*dentro[i],hi),(*fuera[i],hi),(*fuera[j],hi),(*dentro[j],hi)],mat)
        f.face([(*fuera[i],hi),(*fuera[i],lo),(*fuera[j],lo),(*fuera[j],hi)],mat)
        f.face([(*dentro[j],hi),(*dentro[j],lo),(*dentro[i],lo),(*dentro[i],hi)],mat)


def chorro(f, a, b, h, r, rng, gotas=6):
    """An arc of water from a to b, h metres high, that breaks into drops."""
    def at(t):
        return a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1]), a[2]+t*(b[2]-a[2])+4.*h*t*(1.-t)
    ts = (0.,.14,.28,.42,.56,.7,.82)
    for p,q in zip(ts,ts[1:]):
        f.tube(at(p),at(q),r*(1.-.4*p),'Espuma',r*(1.-.4*q),n=4)
    for i in range(gotas):
        x, d, z = at(.8+.2*(i+rng.random())/gotas)
        f.lump(x+rng.gauss(0.,.4*r),d+rng.gauss(0.,.4*r),z,.8*r,.8*r,1.6*r,'Espuma',n=4,bands=2)


def agua():
    """The water of the garden: turquoise tiles below, the sky on top."""
    tree = material('Fjord').node_tree
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.12),('Metallic',.25),('Specular IOR Level',.4)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('1f7480'), color('57b1b4')


def estanques(rng):
    """The round fountain with its bowls, and the long basin below two rows of crossing jets."""
    agua()
    f, w, e = jardín('Fuentes'), jardín('Estanques'), jardín('Surtidores')
    c = f.child(0.,plaza)
    n = 36
    dentro, fuera = [[(r*cos(2*pi*i/n),r*sin(2*pi*i/n)) for i in range(n)] for r in (1.72,2.)]
    brocal(c,dentro,fuera,-.05,.36)
    brocal(c,[(1.985*u/2.,1.985*v/2.) for u,v in fuera],[(2.07*u/2.,2.07*v/2.) for u,v in fuera],.3,.375,'Piedra clara')
    w.child(0.,plaza).face([(1.73*u/1.72,1.73*v/1.72,.27) for u,v in dentro],'Fjord')
    torno(c,[(.1,.3),(.42,.24),(.5,.13),(.86,.1),(.92,.2),(1.,.62),(1.08,.72),(1.12,.72),(1.09,.6)],'Piedra',20)
    torno(c,[(1.09,.12),(1.5,.08),(1.55,.12),(1.62,.34),(1.67,.38),(1.7,.38),(1.68,.3)],'Piedra',16)
    for z,r in ((1.1,.6),(1.69,.3)):
        c.face([(r*cos(2*pi*i/16),r*sin(2*pi*i/16),z) for i in range(16)],'Espuma')
    s = e.child(0.,plaza)
    for i in range(9):                                     # the plume
        a = 2.4*i
        chorro(s,(0.,0.,1.7),(.2*cos(a),.2*sin(a),1.72),rng.uniform(.62,.95),.024,rng,5)
    for r0,r1,z0,z1,k in ((.37,.52,1.7,1.12,12),(.71,.98,1.12,.3,20)):
        for i in range(k):                                 # what runs over the bowls
            a = 2*pi*(i+.3*rng.random())/k
            chorro(s,(r0*cos(a),r0*sin(a),z0),(r1*cos(a),r1*sin(a),z1),.05,.017,rng,3)
    for i in range(12):                                    # low jets from the rim
        a = 2*pi*(i+.5)/12
        chorro(s,(1.6*cos(a),1.6*sin(a),.28),(.86*cos(a),.86*sin(a),.29),.62,.015,rng,4)
    q0, q1, r = canal
    dentro, fuera, borde = contorno(q0,q1,r), contorno(q0+.18,q1-.18,r+.18), contorno(q0+.23,q1-.23,r+.23)
    brocal(f,dentro,fuera,-.05,.26)
    brocal(f,[(p*.99,q) for p,q in fuera],borde,.2,.275,'Piedra clara')
    a, b = q0-r, q1+r                                      # quads between the round ends, for the ripples of the phone
    k = 14
    for i in range(k):
        u, v = b+(a-b)*i/k, b+(a-b)*(i+1)/k
        w.face([(-r-.01,u,.17),(r+.01,u,.17),(r+.01,v,.17),(-r-.01,v,.17)],'Fjord')
    for loop in (dentro[:8],dentro[8:]):
        w.face([(p,q,.17) for p,q in loop],'Fjord')
    for i in range(14):
        q = q0-1.05-.92*i
        for s in (-1,1):
            chorro(e,(s*(r+.05),q+.1*s,.27),(-s*.42*r,q+.1*s,.18),1.02,.017,rng,5)
    for q,z in ((plaza-1.1,.5),(plaza+1.,.5)):
        foco(f,'Foco de la fuente',(.7*(1 if q < plaza else -1),q,z),7.,.15,'cfe8ff',evening=.02)
    for q in (-22.6,-27.7,-32.8):
        foco(f,'Foco del canal',(0.,q,.42),5.,.2,'a8e4ff',evening=.02)


def pérgola(rng):
    """The long pergola on the left: pillars of brick, beams of chestnut, climbing roses."""
    f, g = jardín('Pérgola'), jardín('Crown clusters • rosales')
    p0, p1, q0, q1, n = -7.05, -5.62, -20.4, -35.4, 9
    for i in range(n):
        q = q0+(q1-q0)*i/(n-1)
        for p in (p0,p1):
            torno(f,[(.2,.13),(1.44,.105)],'Piedra clara',12,x=p,d=q,tapa=False)
            f.box(p,q,.12,.33,.33,.24,'Ladrillo')
            f.box(p,q,1.52,.34,.34,.07,'Piedra')
    for p in (p0,p1):
        f.box(p,(q0+q1)/2,1.63,.12,q0-q1+.5,.15,'Marfil')
    k = 34
    for i in range(k):
        q = q0+(q1-q0)*i/(k-1)
        f.box((p0+p1)/2,q,1.755,p1-p0+.62,.07,.1,'Marfil')
    tonos = 'rosa','blanco','rosa','pálido','rosa','blanco','rosa','pálido'
    first = len(g.parts.faces)
    for i in range(n-1):
        for j in range(7):
            t = (i+(j+rng.random())/7)/(n-1)
            side = rng.random()
            trepadora(g,p0+(p1-p0)*(rng.uniform(-.1,.25) if side < .6 else rng.uniform(.3,1.1)),q0+(q1-q0)*t,1.88+rng.uniform(-.06,.1),rng.uniform(.27,.37),.2,rng,tonos[i],11,15)
        q = q0+(q1-q0)*i/(n-1)
        for z in ((.45,.85,1.22) if i%2 else (.4,)):
            trepadora(g,p1+rng.uniform(-.06,.1),q+rng.uniform(-.08,.08),z,.2,.24,rng,tonos[i],8,8)
        g.finish_crown(first)
        first = len(g.parts.faces)
    for i in range(0,n-1,2):
        q = q0+(q1-q0)*(i+.5)/(n-1)
        banco(f.child(p0+.3,q,.05,90.),rng)
    for q in (-24.2,-31.6):
        f.light('Pérgola',((p0+p1)/2,q,1.45),16.,.1,'ffc583')
        f.tube(((p0+p1)/2,q,1.5),((p0+p1)/2,q,1.7),.05,'Farol',n=6)


# --- Glass --------------------------------------------------------------------------------------------

def peana(f, r):
    torno(f,[(-.1,r),(.16,r),(.2,.92*r)],'Losa clara',20)
    return f.child(0.,0.,.2)


def espiral(f, h, r, tonos, n=17):
    """Plates of glass in a stack that turns as it rises."""
    f = peana(f,1.25*r)
    for i in range(n):
        t = i/(n-1)
        k = r*(1.05-.55*t+.12*sin(7.*t))
        g = f.child(.16*r*cos(9.*t),.16*r*sin(9.*t),h*(i+.5)/n,degrees(4.4*t))
        g.box(0.,0.,0.,1.9*k,1.05*k,.72*h/n,cristales[tonos[min(len(tonos)-1,int(t*len(tonos)))]])


def llamas(f, h, tonos, rng, n=26):
    """Tongues of blown glass that curl out of one root."""
    f = peana(f,.32*h)
    for i in range(n):
        a, t = 2.39996*i, (i+.5)/n
        out, high = h*(.1+.52*t**.8)*rng.uniform(.85,1.1), h*(1.-.62*t)*rng.uniform(.85,1.08)
        way = [(0.,0.,0.),(.3*out*cos(a),.3*out*sin(a),.42*high),(.72*out*cos(a+.24),.72*out*sin(a+.24),.8*high),(out*cos(a+.52),out*sin(a+.52),high),
               (1.16*out*cos(a+.7),1.16*out*sin(a+.7),.93*high)]
        mat = cristales[tonos[min(len(tonos)-1,int((t+rng.uniform(-.1,.1))*len(tonos))) if t > .1 else 0]]
        for j,(p,q) in enumerate(zip(way,way[1:])):
            f.tube(p,q,h*(.03-.006*j),mat,h*(.03-.006*(j+1)) if j < 3 else .004,n=6)


def esferas(f, r, tonos, rng):
    """Globes of all sizes on the grass."""
    for i,tono in enumerate(tonos):
        a, q = 2.39996*i+.6, r*.95*sqrt(i)
        s = r*(.95 if i == 0 else rng.uniform(.32,.62))
        x, d = q*cos(a), q*sin(a)
        f.lump(x,d,.94*s,s,s,s,cristales[tono],n=16,bands=10)


def abanico(f, h, tonos):
    """Blades of glass on a curve, in the order of the rainbow."""
    n = len(tonos)
    peana(f,.62)
    for i,tono in enumerate(tonos):                        # blades that open like a fan, each before the next
        a = radians(74.)*(1.-2.*i/(n-1))
        c, s = cos(a), sin(a)
        leaf_ = [(-.03,0.),(.03,0.),(.17,.42*h),(.2,.72*h),(.08,.95*h),(-.02,h),(-.1,.93*h),(-.17,.7*h),(-.15,.4*h)]
        f.prism([(u*c-v*s,.24+u*s+v*c) for u,v in leaf_],-.2+.055*i,.045,cristales[tono])


def lirios(f, h, tonos, rng, n=7):
    """Great lilies: open bowls of glass on steel stems."""
    for i in range(n):
        a, q = 2.39996*i, .3*h*sqrt(i)
        x, d, z, r = q*cos(a), q*sin(a), h*rng.uniform(.55,1.), h*rng.uniform(.14,.2)
        f.tube((x,d,-.05),(x,d,z),.018,'Aluminio',.012,n=5)
        ring = [[(x+k*r*(1.+.12*cos(5*t)*(k > .8))*cos(t),d+k*r*(1.+.12*cos(5*t)*(k > .8))*sin(t),z+up*r) for t in (2*pi*j/15 for j in range(15))]
                for k,up in ((.06,0.),(.42,.12),(.8,.42),(1.05,.86))]
        mat = cristales[tonos[i%len(tonos)]]
        anillos(f,ring,mat,False)
        anillos(f,[[(u,v,w+.02) for u,v,w in r_][::-1] for r_ in ring],mat,False)


def aro(f, r, tonos):
    """An upright ring of wedges, every one in another colour."""
    f = peana(f,.5*r)
    n = len(tonos)*2
    for i in range(n):
        a, b = 2*pi*(i+.04)/n-pi/2, 2*pi*(i+.96)/n-pi/2
        f.prism([(p*cos(t),r+.02+p*sin(t)) for p,t in ((.7*r,a),(r,a),(r,b),(.7*r,b))],-.11,.22,cristales[tonos[i%len(tonos)]])


def vidrio_al_aire(rng):
    """The sculptures of glass in the park, with their glow on the grass after dark."""
    def en(x, d, turn=0.):
        return Frame('Esculturas de vidrio',x,d,suelo(x,d),turn)
    espiral(en(7.35,-17.6,20.),3.1,.52,('azul','azul','turquesa','turquesa','verde','verde'))
    llamas(en(-6.9,-12.6),2.35,('ámbar','ámbar','naranja','naranja','rojo'),rng)
    esferas(en(7.55,-24.6),.56,('violeta','rosa','azul','turquesa','rosa','violeta','ámbar','azul'),rng)
    abanico(en(7.1,-31.4,-14.),2.2,('rojo','naranja','ámbar','verde','turquesa','azul','violeta'))
    lirios(en(-10.6,-24.6),2.3,('rosa','violeta','rojo','rosa'),rng)
    aro(en(13.4,-13.6,-12.),1.45,('ámbar','naranja','rojo','violeta','azul','turquesa'))
    espiral(en(-15.2,-15.4,-30.),3.4,.56,('ámbar','naranja','rojo','rosa','violeta'))
    llamas(en(14.6,-30.),2.2,('turquesa','azul','violeta'),rng)
    for x,d,z,tono,w in ((7.35,-18.5,1.2,'58b8ff',9.),(-6.9,-13.6,1.,'ff8a3c',11.),(7.55,-25.7,.9,'c070ff',8.),(7.1,-32.2,.9,'ffd070',7.),
                         (-10.6,-25.4,1.,'ff70b8',7.),(13.4,-14.4,1.,'ffb050',7.),(-15.2,-16.3,1.2,'ff9050',8.),(14.6,-30.9,.9,'5090ff',7.)):
        foco(Frame('Esculturas de vidrio',x,d,suelo(x,d)),'Resplandor',(0.,0.,z),w,.3,tono,evening=.03,dawn=.15)


# --- The park on both sides ------------------------------------------------------------------------------

frente = curva([del_eje(p,-37.3) for p in (-36.,-24.,-12.,0.,12.,24.,36.)],.5)          # the walk along the front
izquierdo = curva([del_eje(-4.36,-14.55),(-7.6,-15.1),(-12.6,-16.4),(-19.,-15.2),(-31.,-17.4)],.5)
derecho = curva([del_eje(4.36,-14.55),(9.6,-16.),(14.,-17.4),(19.6,-16.4),(31.,-18.8)],.5)
bajada_i = curva([(-12.6,-16.4),(-14.2,-22.4),(-13.5,-28.6),(-15.,-34.5)],.5)
bajada_d = curva([(14.,-17.4),(13.2,-24.),(11.6,-31.),(11.9,-39.3)],.5)
subida = curva([(-12.6,-16.4),(-14.4,-10.6),(-12.6,-4.2),(-8.8,-.7),(-3.4,-.2)],.5)
ermita = curva([(-3.7,.1),(-5.,2.8),(-4.3,5.2),(-3.62,7.05)],.5)
sendas = izquierdo, derecho, bajada_i, bajada_d, subida, ermita


def paseos(rng):
    """Paths of ochre earth, their lamps and benches."""
    cinta('Paseo delantero',frente,1.7,'Gravilla')
    jardín('Paseos').box(0.,-36.32,-.02,14.3,.2,.19,'Losa clara')
    for i,(line,w) in enumerate(((izquierdo,1.3),(derecho,1.3),(bajada_i,1.),(bajada_d,1.),(subida,1.),(ermita,1.1))):
        cinta('Paseos %d'%i,line,w,'Albero',.034+.005*i)
    for line,i,s,w in ((izquierdo,17,1.,16.),(derecho,12,1.,16.),(bajada_i,18,-.85,15.),(bajada_d,18,.85,15.),(subida,20,.85,15.),(frente,38,1.2,16.),(frente,70,1.2,16.),(frente,104,1.2,16.)):
        x, d = al_lado(line[i],-s)
        farola(Frame('Farolas',x,d,suelo(x,d)),1.7,w)
    for line,i,s in ((izquierdo,11,1),(izquierdo,24,1),(derecho,17,1),(derecho,26,1),(bajada_i,12,-1),(bajada_d,24,-1),(frente,52,1),(frente,64,1),(frente,82,1),(frente,94,1)):
        x, d = al_lado(line[i],-1.05*s)
        turn = degrees(line[i][2])+(0. if abs(cos(line[i][2])) > .7 else 0. if line is bajada_i else 180.)
        banco(Frame('Bancos',x,d,suelo(x,d)+.02,turn),rng)


def merienda(x, d, rng, tela):
    """A picnic on a chequered cloth."""
    f = Frame('Meriendas',x,d,suelo(x,d)+.05,rng.uniform(-30.,30.))
    for i in range(4):
        for j in range(3):
            a, b = -.8+.4*i, -.6+.4*j
            f.face([(a,b,.0),(a+.4,b,.0),(a+.4,b+.4,.0),(a,b+.4,.0)],tela if (i+j)%2 else 'Blanco')
    f.box(.1,0.,.12,.32,.2,.2,'Tablas')
    f.tube((-.3,.1,0.),(-.3,.1,.16),.04,'Toldo',.025,n=6)
    for u,v in ((-.75,-.35),(.72,.3),(-.55,.62),(.7,-.5))[:rng.randint(3,4)]:
        sentado(f.child(u,v,.02,degrees(atan2(v,u))-90.),rng,.62)


def juegos(x, d, turn):
    """A small playground on sand."""
    f = Frame('Juegos',x,d,suelo(x,d),turn)
    f.tube((0.,0.,-.3),(0.,0.,.05),2.,'Albero',n=26)
    for u in (-.3,.3):
        for v in (-.3,.3):
            f.tube((u-.4,v,0.),(u-.4,v,1.5),.04,'Azul',n=6)
    f.box(-.4,0.,.72,.72,.72,.06,'Madera')
    f.tube((-.4,0.,1.42),(-.4,0.,1.95),.58,'Rojo',.03,n=4)
    f.shape([(-.05,-.2,.74),(-.05,.2,.74),(.95,.2,.06),(.95,-.2,.06)],[(0,3,2,1)],'Amarillo')
    for v in (-.21,.21):
        f.beam((-.05,v,.8),(.95,v,.12),.1,.03,'Rojo')
    for i in range(4):
        f.box(-.86-.08*(3-i),0.,.15*(i+1),.12,.5,.04,'Naranja')
    for u in (-1.3,.5):                                    # swings
        for s in (-1,1):
            f.tube((u,1.+.3*s,0.),(u,1.,1.25),.03,'Rojo',n=5)
    f.tube((-1.3,1.,1.25),(.5,1.,1.25),.03,'Rojo',n=5)
    for u in (-.85,-.05):
        for s in (-.1,.1):
            f.tube((u+s,1.,1.25),(u+s,.86,.4),.008,'Hierro',n=3)
        f.box(u,.86,.4,.24,.12,.03,'Goma')


def juegos_de_agua(x, d, rng):
    """Jets that rise straight from the paving, with children between them."""
    z = suelo(x,d)
    f, e, g = Frame('Juegos de agua',x,d,z), Frame('Surtidores',x,d,z), Frame('Gente • agua',x,d,z)
    f.tube((0.,0.,-.3),(0.,0.,.06),2.1,'Losa clara',n=30)
    f.tube((0.,0.,.0),(0.,0.,.072),1.72,'Losa',n=30)
    f.tube((0.,0.,.0),(0.,0.,.084),1.36,'Azul',n=26)
    f.tube((0.,0.,.0),(0.,0.,.096),1.2,'Celeste',n=26)
    for i in range(8):
        a, r = 2*pi*i/7, .84 if i < 7 else 0.
        u, v, h = r*cos(a), r*sin(a), rng.uniform(.5,.95) if i < 7 else 1.25
        e.tube((u,v,.09),(u,v,.09+h),.035,'Espuma',.02,n=5)
        for k in range(5):
            b = 2.4*k
            e.lump(u+.05*cos(b),v+.05*sin(b),.09+h*(1.02-.12*k),.03,.03,.05,'Espuma',rng,n=4,bands=2)
    for u,v in ((-.42,-.5),(.5,.36),(-1.4,.7),(1.5,-.5),(.3,-1.6)):
        persona(g.child(u,v,.1,rng.uniform(0.,360.)),rng,.4)


def lavanda(x, d, r, rng):
    """A cushion of lavender in flower."""
    f, g, z = Frame('Clipped hedges • lavanda'), Frame('Terrace flowers • lavanda'), suelo(x,d)
    f.lump(x,d,z+.3*r,.8*r,.8*r,.42*r,'Encina %d'%rng.choice((4,5)),rng,n=6)
    for i in range(20):
        a, q = 2.39996*i, r*sqrt((i+.5)/20)
        p, w = x+1.12*q*cos(a), d+1.12*q*sin(a)
        h = z+r*(1.02-.42*(q/r)**2)*rng.uniform(.88,1.1)
        g.face([(p-.08*r,w,h-.28*r),(p+.08*r,w,h-.28*r),(p+.04*r,w,h+.1*r),(p-.04*r,w,h+.1*r)],'Flor lila')


def alfombra(rng):
    """Ribbons of flowers in front of the lowest walk, and lavender below the terrace."""
    g = Frame('Terrace flowers • alfombra')
    for j,(q0,tono) in enumerate(((-38.75,'rojo'),(-39.13,'naranja'),(-39.5,'amarillo'),(-39.86,'blanco'),(-40.22,'rosa'),(-43.3,'lila'),(-43.66,'blanco'),(-44.02,'rosa'))):
        for i in range(136):
            p = -21.+42.*(i+rng.random())/136
            x, d = del_eje(p,q0+.3*sin(.5*p)+.1*sin(1.7*p))
            if abs(x) > 20.5:
                continue
            z = suelo(x,d)
            g.lump(x,d,z+.08,.17,.17,.11,'Rosal %d'%rng.choice((3,4,4)),rng,n=5,bands=2)
            for _ in range(3):
                g.lump(x+rng.uniform(-.14,.14),d+rng.uniform(-.11,.11),z+rng.uniform(.17,.24),.095,.095,.06,'Flor '+tono,rng,n=5,bands=2)
    for s in (-1,1):
        for i in range(17):
            lavanda(*del_eje(s*(2.5+.34*i),-8.15),.2,rng)


def macizo(x, d, rx, rd, tonos, rng, turn=0.):
    """An oval bed on the lawn, in rings of colour round a small tree of roses."""
    z = suelo(x,d)
    f, g = Frame('Arriates',x,d,z,turn), Frame('Terrace flowers • macizos',x,d,z,turn)
    n = 28
    for k,mat,lo,hi in ((1.,'Losa clara',-.2,.1),(.93,'Tierra',.05,.12)):
        rim = [(k*rx*cos(2*pi*i/n),k*rd*sin(2*pi*i/n)) for i in range(n)]
        anillos(f,[[(*p,h) for p in rim] for h in (lo,hi)],mat)
    for j,tono in enumerate(tonos):
        t = .82-.8*j/len(tonos)
        m = max(3,round(2*pi*t*sqrt(.5*(rx*rx+rd*rd))/.33))
        for i in range(m):
            a = 2*pi*(i+.5*(j%2))/m
            rosal(g,t*rx*cos(a),t*rd*sin(a),.1,.18+.03*j,rng,tono,5)
    rosal_alto(f,g,0.,0.,.75,rng,tonos[-1])


def naranjo(f, g, x, d, rng):
    """An orange tree in a white box."""
    f.box(x,d,.2,.42,.42,.36,'Blanco')
    f.box(x,d,.39,.48,.48,.05,'Marfil')
    f.tube((x,d,.38),(x,d,.8),.03,'Corteza',n=5)
    first = len(g.parts.faces)
    mechón(g,x,d,1.06,.36,.34,'Boj',3,rng,22,.8)
    for i in range(11):
        a, v = 2.39996*i, 1.5*(i+.5)/11-.7
        u = sqrt(1.-v*v)
        g.lump(x+.33*u*cos(a),d+.33*u*sin(a),1.06+.3*v,.05,.05,.05,'Flor naranja',n=6,bands=4)
    g.finish_crown(first)


def pradera_florida(rng, n=1700):
    """Tufts of grass on the lawns, with poppies and daisies."""
    f, g = Frame('Crown clusters • hierbas'), Frame('Terrace flowers • pradera')
    clumps = [(rng.uniform(-20.,20.),rng.uniform(-45.,-8.),rng.choice(('rojo','blanco','amarillo','lila','blanco'))) for _ in range(46)]
    for i in range(n):
        x, d, tone = clumps[i%46]
        x, d = x+rng.gauss(0.,.95), d+rng.gauss(0.,.75)
        p, q = al_eje(x,d)
        if (-7.5 < p < 7.4 and q > -38.4) or q > -7.8 and p > izquierda-.4 or q < -38.3 or not en_cuadro(x,d,.5) or any(lejos_de(line[::2],x,d) < 1. for line in sendas+(frente,)):
            continue
        z, h, first = suelo(x,d), rng.uniform(.09,.2), len(f.parts.faces)
        for k in range(5):
            a = 2.4*k+rng.random()
            f.face([(x+.02*cos(a+1.6),d+.02*sin(a+1.6),z-.02),(x-.02*cos(a+1.6),d-.02*sin(a+1.6),z-.02),
                    (x+.55*h*cos(a),d+.55*h*sin(a),z+h*rng.uniform(.7,1.2))],'%s %d'%rng.choice((('Plátano',3),('Plátano',4),('Encina',5),('Boj',5))))
        f.finish_crown(first)
        if i%4:
            g.lump(x,d,z+1.1*h,.055,.055,.042,'Flor '+tone,rng,n=5,bands=2)


pinos = [(-15.8,-2.6,5.7,2.5),(-20.2,-6.8,6.3,2.8),(-19.2,4.,5.4,2.4),(15.8,-1.6,5.9,2.6),(20.4,-5.6,6.4,2.8),(13.6,5.4,5.2,2.2),(19.4,5.2,5.6,2.4),
         (18.6,-31.6,6.2,2.7),(-19.4,-31.4,6.4,2.8)]
almendros = [(-7.2,1.,2.5,1.05),(-10.,3.,2.7,1.15),(-11.9,1.,3.,1.25),(-10.6,-8.2,3.1,1.3),(-17.4,-11.4,3.3,1.45),(-17.,-20.6,3.4,1.5),(-11.4,-20.8,3.,1.3),
             (-16.6,-27.6,3.3,1.45),(10.6,-10.8,3.,1.3),(14.4,-12.6,3.2,1.4),(10.5,-20.9,3.,1.3),(17.6,-20.6,3.4,1.5),(9.9,-34.8,3.1,1.35),(14.6,-35.6,3.3,1.45),(-12.2,-31.8,3.1,1.35)]


def retama(x, d, r, rng):
    """A bush of broom in flower."""
    f = Frame('Crown clusters • matas %d'%int(x > 0.),x,d,suelo(x,d))
    first = len(f.parts.faces)
    for i in range(4):
        a = 2.4*i+rng.random()
        mechón(f,.42*r*cos(a)*(i > 0),.42*r*sin(a)*(i > 0),r*(.62 if i else .8),.62*r,.56*r,'Encina',rng.choice((3,4,4)),rng,22,.72)
    for i in range(110):
        a, c = 2.39996*i, rng.uniform(-.1,1.)
        q = r*1.01*sqrt(1.-c*c)
        leaf(f,(q*cos(a),q*sin(a),r*(.5+.86*c)),.13*r,.09*r,a+rng.uniform(-1.,1.),.05*r,'Flor amarillo')
    f.finish_crown(first)


def arboleda(rng):
    """Stone pines, almonds in blossom, cypresses, and the planes and holm oaks on the slope behind."""
    for x,d,r in ((-13.2,2.6,.62),(-14.6,-.4,.7),(-17.4,-4.6,.75),(-21.6,-1.4,.8),(-18.6,7.,.8),(-10.9,5.8,.5),(12.9,-1.8,.6),(14.4,1.4,.7),(17.6,-4.2,.75),(18.2,1.8,.75),(21.6,1.4,.8),(11.4,6.6,.6),
                  (-19.2,-9.,.7),(-15.6,-13.2,.55),(15.6,-14.6,.6),(20.8,-13.,.7),(-20.2,-21.6,.65),(-18.6,-36.4,.7),(16.8,-23.4,.6),(17.2,-36.8,.7),(13.6,-29.6,.5),(-10.7,-27.6,.55)):
        retama(x,d,r,rng)
    for i,(x,d,h,r) in enumerate(pinos):
        pino('Pino %d'%i,x,d,h,r,rng,76)
    for i,(x,d,h,r) in enumerate(almendros):
        arbol('Almendro %d'%i,x,d,h,r,'Almendro',rng,10,.8,leaves=62,k=.5,tone=(3,3,4,4,5),core=.6)
    for i,(x,d,h) in enumerate(((10.7,1.8,4.3),(11.7,3.4,4.8),(12.,-.6,3.9),(-1.62,7.4,4.2),(-5.95,7.2,3.3),(-11.,-3.7,3.4),(12.5,-7.3,3.5),(-12.2,-5.6,2.9),(13.9,-6.1,3.),
                                (*del_eje(-6.1,-17.5),2.7),(*del_eje(6.1,-17.5),2.7))):
        ciprés('Cipreses %d'%i,x,d,h,rng)
    for i,(x,d,h,r,family) in enumerate(((-14.,5.4,3.,1.3,'Encina'),(-16.6,8.8,3.2,1.35,'Plátano'),(-22.,8.6,3.4,1.5,'Encina'),(-19.4,12.4,3.4,1.5,'Plátano'),
                                         (-12.6,12.4,2.4,1.1,'Encina'),(-9.9,14.6,2.2,1.05,'Plátano'),(-7.7,14.4,3.3,1.3,'Encina'),(12.4,9.4,3.2,1.3,'Encina'),(16.4,10.4,3.6,1.5,'Plátano'),(21.4,9.6,3.7,1.5,'Encina'),
                                         (10.8,13.6,3.8,1.5,'Plátano'),(14.4,14.4,3.8,1.5,'Encina'),(19.,14.6,3.8,1.6,'Plátano'),(-24.6,2.6,3.6,1.5,'Encina'),(24.4,1.8,3.7,1.5,'Encina'),
                                         (-23.6,-13.,3.6,1.5,'Encina'),(23.,-13.4,3.6,1.5,'Plátano'))):
        arbol('Arboleda %d'%i,x,d,h,r,family,rng,7,.84,leaves=34)


# --- The brick blocks ---------------------------------------------------------------------------------------

def terraza(f, x, z, p, s, tono, rng, tela):
    """One balcony of a block: open below an awning, or glazed in by its owners."""
    f.box(x,-.19*s,z+.05*s,.98*p,.4*s,.08*s,'Imposta')
    placa(f,x,-.008,z+.5*s,.84*p,.82*s,vidrio(rng))
    kind = rng.random()
    if kind < .24:
        f.box(x,-.19*s,z+.24*s,.96*p,.38*s,.32*s,tono)
        f.box(x,-.19*s,z+.66*s,.95*p,.37*s,.54*s,rng.choice(vidrios[:4]))
        for i in range(5):
            f.box(x+.95*p*(i/4-.5)*.98,-.375*s,z+.66*s,.035*s,.03*s,.54*s,'Blanco')
        f.box(x,-.19*s,z+.955*s,.98*p,.41*s,.06*s,'Blanco')
        return
    f.box(x,-.37*s,z+.22*s,.98*p,.045*s,.3*s,tono)
    f.box(x,-.37*s,z+.42*s,.98*p,.03*s,.03*s,'Aluminio')
    for q in (-1,1):
        f.box(x+q*.47*p,-.2*s,z+.22*s,.045*s,.36*s,.3*s,tono)
    if kind < .88:
        toldo(f,x,-.02,z+.99*s,.96*p,rng.choice((.46,.52,.4))*s,rng.choice((.24,.32,.38))*s,tela if rng.random() < .93 else rng.choice(('Beige','Azul','Naranja')))
    else:                                                  # washing
        for i in range(4):
            placa(f,x+p*(-.3+.2*i),-.4*s,z+(.62-.03*(i%2))*s,.14*p,.26*s,rng.choice(('Blanco','Blanco','Celeste','Rojo','Amarillo','Rosa')))


def bloque(f, w, l, n, rng, s=.5, tono='Ladrillo', techo='teja', tela='Toldo'):
    """A long brick block of the seventies, its front full of windows and green awnings."""
    low = 1.05*s
    top = low+n*s
    f.box(0.,l/2,top/2-.3,w,l,top+.6,tono)
    m = max(3,3*round(w/(3.5*s)))
    p = w/m
    for i in range(m):                                     # shops and doorways
        x = w*((i+.5)/m-.5)
        if i%6 == 4:
            placa(f,x,-.012,.45*s,.62*p,.88*s,'Imposta')
            placa(f,x,-.02,.42*s,.4*p,.8*s,vidrios[3])
            f.box(x,-.12*s,.94*s,.9*p,.36*s,.07*s,'Hormigón')
            continue
        placa(f,x,-.012,.42*s,.86*p,.7*s,vidrio(rng,True))
        f.box(x,-.03,.86*s,.9*p,.06,.17*s,rng.choice(('Rojo','Azul','Verde','Blanco','Amarillo','Gris oscuro','Naranja')))
        if rng.random() < .4:
            toldo(f,x,-.06,.8*s,.88*p,.5*s,.18*s,rng.choice(('Rojo','Verde','Beige','Azul','Toldo')))
    for j in range(n):
        z = low+j*s
        f.box(0.,l/2,z,w+.03,l+.03,.09*s,'Imposta')
        for i in range(m):
            x = w*((i+.5)/m-.5)
            if i%3 == 1:
                terraza(f,x,z,p,s,tono,rng,tela)
                continue
            placa(f,x,-.02,z+.53*s,.56*p,.62*s,'Imposta')
            placa(f,x,-.026,z+.53*s,.46*p,.52*s,vidrio(rng))
            shut = rng.choice((0.,0.,.2,.3,.52))*s
            if shut:
                placa(f,x,-.032,z+.79*s-shut/2,.46*p,shut,'Persiana')
            if rng.random() < .3:
                toldo(f,x,-.03,z+.86*s,.6*p,.3*s,.24*s,tela)
    for q in (-1,1):                                       # the ends: brick, with one line of small windows
        g = f.child(q*w/2,l/2,0.,90.*q)
        for j in range(n):
            for x in (-.22*l,.2*l):
                placa(g,x,-.02,low+(j+.55)*s,.3*s,.46*s,'Imposta')
                placa(g,x,-.026,low+(j+.55)*s,.22*s,.38*s,vidrio(rng))
    if techo == 'teja':
        cuatro_aguas(f.child(0.,l/2),w,l,top+.04,.15*l,rng.choice(('Teja','Teja vieja')),.14)
        lift = top+.12*l
    else:
        f.box(0.,l/2,top+.02,w-.06,l-.06,.05,rng.choice(('Grava','Terraza')))
        for x,d,a,b in ((0.,.04,w-.02,.06),(0.,l-.04,w-.02,.06),(-w/2+.04,l/2,.06,l-.14),(w/2-.04,l/2,.06,l-.14)):
            f.box(x,d,top+.12,a,b,.26,tono)
        for x,d,a,b in ((0.,.03,w+.03,.09),(0.,l-.03,w+.03,.09),(-w/2+.03,l/2,.09,l-.15),(w/2-.03,l/2,.09,l-.15)):
            f.box(x,d,top+.265,a,b,.03,'Imposta')
        lift = top
    k = max(2,round(w/2.4))
    for i in range(k):
        x = w*((i+.5)/k-.5)
        f.box(x,.6*l,lift+.25*s,.9*s,.7*s,.9*s,tono)
        f.box(x,.6*l,lift+.72*s,s,.8*s,.05,'Imposta')
        a = x+.75*s
        f.tube((a,.55*l,lift),(a,.55*l,lift+1.5*s),.012,'Aluminio',n=3)
        for j in range(4):
            f.tube((a-.16*s,.55*l,lift+(1.16+.09*j)*s),(a+.16*s,.55*l,lift+(1.16+.09*j)*s),.008,'Aluminio',n=3)


bloques = ((-22.4,21.6,8.4,2.4,4,6.,'Ladrillo claro','plano'),(-13.1,21.8,7.6,2.4,3,3.,'Ladrillo rojo','teja'),(-5.2,22.4,6.4,2.4,3,-2.,'Ladrillo claro','plano'),
           (13.4,22.,7.,2.4,4,-4.,'Ladrillo rojo','teja'),(22.2,22.6,8.,2.4,4,-7.,'Ladrillo claro','plano'))


# --- What lies on the plain -----------------------------------------------------------------------------------

ciudad = bd.City('Alcorcón',52,near=26.,far=106.,top=horizonte,level=valle-.04,turn=.3,shrink=.38,cell=(8.4,7.),storey=.46,pitch=.36,street=.5,haze=(.02,.46),start=17.)
hondos = np.linspace(12.,106.,1900)
altos = np.array([-lens.see(0.,d,ciudad.base(d))[1] for d in hondos])


def en(u, top):
    """The place on the plain that shows at u and top in the frame."""
    d = float(np.interp(-top,altos,hondos))
    return u/lens.scale(d,ciudad.base(d)), d


raíl = (-28.,.5155),(-24.,.5135),(-17.,.507),(-10.,.4993),(-5.5,.4902),(-2.,.477),(1.,.4625),(3.,.4505),(4.2,.441)
carretera = (-28.,.4655),(-24.,.4635),(-17.,.46),(-11.,.456),(-7.,.452),(-3.,.448),(0.,.444),(2.,.44)
vía, autovía = [curva([en(*p) for p in line],1.) for line in (raíl,carretera)]


estación = -12.4, -3.6                    # between these u nothing stands before the train


def al_raíl(u):
    return float(np.interp(u,[p[0] for p in raíl[:7]],[p[1] for p in raíl[:7]]))


orilla = 5.                               # the airfield lies left of the castles and ends behind them


def bordes(u):
    """Front and back of the airfield at u: from the railway to the motorway."""
    f = float(np.interp(u,[p[0] for p in raíl[:7]]+[3.,9.],[p[1]-.0045 for p in raíl[:7]]+[.476,.488]))
    b = float(np.interp(u,[p[0] for p in carretera[:7]]+[4.],[p[1]+.0035 for p in carretera[:7]]+[.4475]))
    return f, b


def lejos(tone, **look):
    """A colour of the plain that fades with its distance."""
    return bd._matter(tone,ciudad.haze,ciudad.sky,**look).name


def tira(f, line, r0, r1, mat, lift):
    """A strip along a line of the plain, between two offsets that shrink with the distance."""
    for p,q in zip(line,line[1:]):
        a, b = ciudad.size(p[1]), ciudad.size(q[1])
        u, v, s, t = al_lado(p,r1*a), al_lado(q,r1*b), al_lado(q,r0*b), al_lado(p,r0*a)
        f.face([(*w,ciudad.base(w[1])+lift) for w in (u,v,s,t)],mat)


def autopista(rng):
    """The A-5 to Madrid: two carriageways, a barrier, lamps and traffic."""
    f = Frame('A-5')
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
        z, y = ciudad.base(p[1]), ciudad.base(q[1])
        f.face([(p[0],p[1]-.05*a,z+.1),(q[0],q[1]-.05*b,y+.1),(q[0],q[1]-.05*b,y+.1+.18*b),(p[0],p[1]-.05*a,z+.1+.18*a)],grey)
    lights, spark = city_parts(), bd._spark('ffcf8a',5.,ciudad.haze,ciudad.sky)
    for p in autovía[::4]:
        k, z = ciudad.size(p[1]), ciudad.base(p[1])
        lights.vertical(p[0],p[1],z,z+1.9*k,.03*k,'Aluminio',n=4)
        for s in (-1,1):
            x, d = al_lado(p,s*.55*k)
            lights.tube((p[0],p[1],z+1.86*k),(x,d,z+1.96*k),.022*k,'Aluminio',n=3)
            lights.block(x,d,z+1.95*k,.18*k,.14*k,.05*k,spark)
    ob = lights.draw('A-5 • farolas',0.,0.,0.)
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
                g = f.child(x,d,ciudad.base(d)+.12,degrees(p[2])+(0. if s > 0 else 180.),name='Tráfico')
                heavy = r > 2.5 and rng.random() < .16
                l, tone = (2.1 if heavy else 1.05)*k, rng.choice(body)
                if heavy:
                    g.box(-.08*l,0.,.19*l,.8*l,.17*l,.23*l,rng.choice(body[1:2]+body[4:6]+body[7:]))
                    g.box(.42*l,0.,.145*l,.13*l,.16*l,.19*l,tone)
                    h, w = .1*l, .06*l
                else:
                    g.box(0.,0.,.16*l,l,.42*l,.17*l,tone)
                    g.box(-.05*l,0.,.3*l,.52*l,.37*l,.14*l,glass)
                    h, w = .17*l, .14*l
                for e in (-1,1):
                    g.box(.5*l,e*w,h,.02*l,.1*l if not heavy else .03*l,.06*l if not heavy else .02*l,front)
                    g.box(-.5*l,e*w,h,.02*l,.1*l if not heavy else .03*l,.06*l if not heavy else .02*l,back)
                t += rng.uniform(1.3,5.2)+(2.4*k if heavy else 0.)


def ferrocarril():
    """The suburban line to Móstoles with a white and red train."""
    f = Frame('Ferrocarril')
    tira(f,vía,-1.8,1.8,lejos('a79b82'),.12)
    for s in (-1,1):
        tira(f,vía,s*.72-.34,s*.72+.34,lejos('8d8076'),.16)
        for r in (-.17,.17):
            tira(f,vía,s*.72+r-.025,s*.72+r+.025,lejos('d9d6d0'),.185)
    pole = lejos('8f9498')
    for p in vía[2::5]:
        k, z = ciudad.size(p[1]), ciudad.base(p[1])
        for s in (-1,1):
            x, d = al_lado(p,1.5*s*k)
            f.tube((x,d,z),(x,d,z+1.5*k),.035*k,pole,n=4)
        a, b = al_lado(p,1.5*k), al_lado(p,-1.5*k)
        f.tube((*a,z+1.44*k),(*b,z+1.44*k),.022*k,pole,n=3)
    white, red, dark = lejos('f6f3ec'), lejos('c9352c'), lejos('2d3239')
    lit = bd._spark('ffd79a',1.6,ciudad.haze,ciudad.sky).name
    i, n = next(i for i,p in enumerate(vía) if lens.see(p[0],p[1],ciudad.base(p[1]))[0] > -11.4), 0
    while n < 4:                                           # four cars, coupled along the bend
        p = vía[i]
        k = 1.12*ciudad.size(p[1])
        l = 3.6*k
        q = vía[i+round(l)]
        mid, head = ((p[0]+q[0])/2,(p[1]+q[1])/2), atan2(q[1]-p[1],q[0]-p[0])
        x, d = al_lado((*mid,head),.72*k)
        g = f.child(x,d,ciudad.base(d)+.2,degrees(head),name='Cercanías')
        a = hypot(q[0]-p[0],q[1]-p[1])-.12*k
        w, h = .3*k, .78*k
        nose = (n == 3)-(n == 0)
        side = [(-a/2+(.1*k if nose < 0 else 0.),.06*k),(a/2-(.1*k if nose > 0 else 0.),.06*k),(a/2,.3*k),(a/2-(.34*k if nose > 0 else 0.),h),(-a/2+(.34*k if nose < 0 else 0.),h),(-a/2,.3*k)]
        g.shape([(u,s*w,z) for s in (-1,1) for u,z in side],[tuple(range(6)),tuple(range(11,5,-1))]+[(j,6+j,6+(j+1)%6,(j+1)%6) for j in range(6)],white)
        g.box(0.,0.,.14*k,a-.3*k,2*w+.02,.1*k,red)
        g.box(0.,0.,h+.03*k,.8*a,1.3*w,.07*k,pole)
        for s in (-1,1):
            e = g.child(0.,s*w,0.,0. if s < 0 else 180.)
            for j in range(7):
                u = ((j+.5)/7-.5)*(a-.9*k)
                if j in (1,5):
                    placa(e,u,-.014,.42*k,.36*k,.6*k,red)
                    placa(e,u,-.02,.5*k,.24*k,.26*k,lit)
                else:
                    placa(e,u,-.014,.5*k,.36*k,.24*k,lit if j%2 else dark)
        if nose:
            g.face([(nose*(a/2-.02*k),-.8*w,.36*k),(nose*(a/2-.02*k),.8*w,.36*k),(nose*(a/2-.26*k),.8*w,.68*k),(nose*(a/2-.26*k),-.8*w,.68*k)][::nose],dark)
            g.box(nose*(a/2-.03*k),0.,.2*k,.05*k,1.9*w,.16*k,red)
        i, n = i+round(l), n+1


def andén():
    """The platform of San José de Valderas, in front of the train."""
    f, stone = Frame('Estación'), lejos('d4cdbf',shade=.92)
    part = [p for p in vía if estación[0]+.6 < lens.see(p[0],p[1],ciudad.base(p[1]))[0] < -6.4]
    tira(f,part,1.62,2.7,stone,.24)
    for p,q in zip(part,part[1:]):
        a, b = ciudad.size(p[1]), ciudad.size(q[1])
        u, v = al_lado(p,2.7*a), al_lado(q,2.7*b)
        z, y = ciudad.base(p[1]), ciudad.base(q[1])
        f.face([(*u,z),(*v,y),(*v,y+.24),(*u,z+.24)],stone)


# --- Cuatro Vientos ----------------------------------------------------------------------------------------------

def ala(b, points, t, mat):
    """A flat wing: its outline (x, y, z) counterclockwise from above, and its thickness."""
    n = len(points)
    b.add([(x,y,z+e*t) for e in (0,1) for x,y,z in points],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat)


def alas(b, points, t, mat):
    """The same wing on both sides."""
    ala(b,points,t,mat)
    ala(b,[(-x,y,z) for x,y,z in points[::-1]],t,mat)


def fuselaje(b, l, rows, mat, n=8, x=0.):
    """A round body along y: rows of (y, z, half width, half height), in lengths."""
    rings(b,[[(x+l*q*cos(t),l*y,l*(z+r*sin(t))) for t in (2*pi*i/n for i in range(n))][::-1] for y,z,q,r in rows],mat)


def rueda(b, x, y, r):
    b.tube((x-.35*r,y,r),(x+.35*r,y,r),r,'2b2b30',n=8)


def cola(b, l, y, z, h, mat, bands=True):
    """The fin, with red, yellow and red on its rudder."""
    b.add([(e*.008*l,l*(y+u),l*(z+v)) for e in (-1,1) for u,v in ((-.13,0.),(-.02,h),(.05,h),(.05,0.))],[(0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7)],mat)
    for i,m in enumerate(('c8332b','efbf42','c8332b') if bands else ()):
        b.block(0.,l*(y+.075),l*(z+h*(i+.5)/3),.02*l,.05*l,.32*h*l,m)


def hélice(b, x, y, z, r, a=.5):
    for s in (0.,pi/2):
        c, q = r*cos(a+s), r*sin(a+s)
        b.tube((x-c,y,z-q),(x+c,y,z+q),.05*r,'4a3a2c',n=3)
    b.tube((x,y-.03,z),(x,y+.03,z),.12*r,'d8dbda',n=6)


def biplano(l, tono, ala_, motores=1):
    """A biplane on its wheels, tail down, nose towards -y."""
    b = city_parts()
    fuselaje(b,l,((-.47,.2,.03,.03),(-.45,.2,.062,.066),(-.2,.21,.07,.08),(.1,.2,.055,.066),(.46,.14,.012,.026)),tono)
    b.tube((0.,-.49*l,.2*l),(0.,-.43*l,.2*l),.055*l,'c9a25a',n=8)
    for z,span,y in ((.13,.52,-.17),(.37,.6,-.22)):
        alas(b,[(0.,(y-.085)*l,z*l),(span*l,(y-.075)*l,(z+.025)*l),(span*l,(y+.085)*l,(z+.025)*l),(0.,(y+.095)*l,z*l)],.018*l,ala_)
    for s in (-1,1):
        for u in ((.1,.46) if motores == 1 else (.2,.5)):
            for y in (-.25,-.13):
                b.tube((s*u*l,y*l,.15*l),(s*u*l,(y-.04)*l,.39*l),.009*l,'6a4a32',n=3)
        b.tube((s*.03*l,-.24*l,.16*l),(s*.11*l,-.26*l,.06*l),.012*l,'4a4d52',n=3)
        rueda(b,s*.115*l,-.26*l,.055*l)
        for r,m in ((.05,'c8332b'),(.034,'efbf42'),(.018,'c8332b')):       # the national marks on the wings
            x, k = s*.42*l, .396+.0016*(5-100*r)
            b.face([(x+r*l*cos(t),-.215*l+r*l*sin(t),k*l+.01*l) for t in (2*pi*i/10 for i in range(10))],m)
        if motores == 2:
            fuselaje(b,l,((-.4,.17,.02,.02),(-.38,.17,.045,.05),(-.12,.16,.03,.04),(0.,.15,.006,.006)),tono,7,s*.17*l)
            hélice(b,s*.17*l,-.415*l,.17*l,.11*l,.4)
    if motores == 1:
        hélice(b,0.,-.5*l,.2*l,.17*l,.7)
        b.block(0.,-.04*l,.285*l,.05*l,.07*l,.03*l,'3a3f45')
    else:
        b.block(0.,-.3*l,.27*l,.1*l,.12*l,.05*l,'39434e')
    alas(b,[(0.,.34*l,.17*l),(.19*l,.37*l,.17*l),(.19*l,.46*l,.17*l),(0.,.47*l,.17*l)],.012*l,ala_)
    cola(b,l,.42,.16,.17,tono)
    return b


def bimotor(l, tono='d3d8da', alto='f4f2ea'):
    """The old airliner: low wings, two radial engines, tail on the ground."""
    b = city_parts()
    rows = (-.5,.205,.012,.012),(-.485,.205,.034,.034),(-.43,.21,.055,.06),(-.3,.21,.066,.074),(.05,.185,.066,.074),(.3,.15,.036,.046),(.5,.125,.006,.014)
    fuselaje(b,l,rows,tono,10)
    b.block(0.,-.42*l,.262*l,.075*l,.03*l,.03*l,'39434e')
    for i in range(6):
        for s in (-1,1):
            b.block(s*.0665*l,(-.24+.07*i)*l,(.216-.007*i)*l,.006*l,.034*l,.03*l,'39434e')
    alas(b,[(0.,-.26*l,.15*l),(.16*l,-.27*l,.15*l),(.7*l,-.1*l,.2*l),(.7*l,-.04*l,.2*l),(.16*l,.02*l,.15*l),(0.,.02*l,.15*l)],.02*l,tono)
    for s in (-1,1):
        fuselaje(b,l,((-.38,.165,.03,.03),(-.36,.165,.05,.05),(-.24,.165,.046,.046),(-.02,.165,.01,.02)),tono,8,s*.17*l)
        hélice(b,s*.17*l,-.395*l,.165*l,.12*l,.9)
        b.tube((s*.17*l,-.25*l,.14*l),(s*.17*l,-.26*l,.06*l),.014*l,'4a4d52',n=3)
        rueda(b,s*.17*l,-.26*l,.055*l)
    alas(b,[(0.,.34*l,.15*l),(.24*l,.4*l,.155*l),(.24*l,.46*l,.155*l),(0.,.48*l,.15*l)],.014*l,tono)
    cola(b,l,.42,.15,.2,tono)
    return b


def reactor(l, tono, vientre):
    """A fighter with delta wings."""
    b = city_parts()
    fuselaje(b,l,((-.55,.15,.004,.004),(-.42,.155,.022,.024),(-.24,.16,.045,.05),(.1,.16,.055,.055),(.42,.16,.045,.045),(.44,.16,.03,.03)),tono)
    b.add([(x*l,y*l,z*l) for x,y,z in ((-.022,-.33,.195),(.022,-.33,.195),(0.,-.22,.245),(-.022,-.06,.208),(.022,-.06,.208))],[(0,1,2),(1,4,2),(4,3,2),(3,0,2)],'39434e')
    alas(b,[(0.,-.12*l,.135*l),(.3*l,.33*l,.13*l),(.3*l,.37*l,.13*l),(0.,.38*l,.135*l)],.012*l,vientre)
    b.add([(e*.007*l,l*y,l*z) for e in (-1,1) for y,z in ((.08,.2),(.33,.42),(.42,.42),(.42,.2))],[(0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7)],tono)
    for i,m in enumerate(('c8332b','efbf42','c8332b')):
        b.block(0.,(.37+.016*i)*l,.37*l,.02*l,.016*l,.05*l,m)
    for x,y in ((-.09,.12),(.09,.12),(0.,-.3)):
        b.tube((x*l,y*l,.14*l),(x*l,y*l,.04*l),.01*l,'4a4d52',n=3)
        rueda(b,x*l,y*l,.032*l)
    return b


def helicóptero(l, tono, banda):
    """A helicopter with four drooping blades."""
    b = city_parts()
    fuselaje(b,l,((-.42,.16,.02,.02),(-.38,.165,.075,.07),(-.26,.18,.1,.1),(-.02,.185,.1,.1),(.1,.2,.05,.05),(.56,.24,.02,.022),(.6,.25,.01,.01)),tono,10)
    b.block(0.,-.335*l,.21*l,.15*l,.09*l,.075*l,'39434e')
    for s in (-1,1):
        b.block(s*.1*l,-.13*l,.2*l,.012*l,.13*l,.07*l,'39434e')
        b.block(s*.098*l,-.12*l,.13*l,.012*l,.3*l,.028*l,banda)
        b.tube((s*.05*l,-.2*l,.12*l),(s*.12*l,-.2*l,.02*l),.01*l,'4a4d52',n=3)
        b.tube((s*.05*l,.0*l,.12*l),(s*.12*l,.0*l,.02*l),.01*l,'4a4d52',n=3)
        b.tube((s*.12*l,-.36*l,.015*l),(s*.12*l,.1*l,.015*l),.012*l,'4a4d52',n=4)
    b.block(0.,-.08*l,.3*l,.09*l,.2*l,.05*l,tono)
    b.vertical(0.,-.1*l,.3*l,.39*l,.018*l,'4a4d52',n=5)
    for i in range(4):
        a = .5+pi/2*i
        b.tube((0.,-.1*l,.385*l),(.62*l*cos(a),-.1*l+.62*l*sin(a),.36*l),.014*l,'3a3f45',.01*l,n=3)
    b.add([(e*.007*l,l*y,l*z) for e in (-1,1) for y,z in ((.5,.24),(.57,.38),(.63,.38),(.62,.24))],[(0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7)],banda)
    for a in (.6,2.2):
        b.tube((.022*l,.6*l-.08*l*cos(a),.36*l-.08*l*sin(a)),(.022*l,.6*l+.08*l*cos(a),.36*l+.08*l*sin(a)),.007*l,'3a3f45',n=3)
    return b


def autogiro(l):
    """The autogiro of Juan de la Cierva: an aeroplane's body below three free blades."""
    b = city_parts()
    fuselaje(b,l,((-.46,.2,.03,.03),(-.44,.2,.06,.062),(-.2,.21,.065,.075),(.1,.2,.05,.06),(.48,.15,.01,.024)),'c9ccc8')
    hélice(b,0.,-.49*l,.2*l,.17*l,.3)
    for s in (-1,1):
        b.tube((s*.03*l,-.2*l,.27*l),(0.,-.13*l,.5*l),.01*l,'4a4d52',n=3)
        b.tube((s*.03*l,-.24*l,.16*l),(s*.15*l,-.24*l,.06*l),.012*l,'4a4d52',n=3)
        rueda(b,s*.155*l,-.24*l,.05*l)
    for i in range(3):
        a = .9+2*pi/3*i
        b.tube((0.,-.13*l,.51*l),(.72*l*cos(a),-.13*l+.72*l*sin(a),.47*l),.016*l,'6d767d',.012*l,n=3)
    alas(b,[(0.,.36*l,.17*l),(.18*l,.38*l,.18*l),(.18*l,.46*l,.18*l),(0.,.47*l,.17*l)],.012*l,'c9ccc8')
    cola(b,l,.43,.16,.14,'c9ccc8')
    return b


def avioneta(l, banda):
    """A white light aircraft with high wings."""
    b = city_parts()
    fuselaje(b,l,((-.44,.19,.02,.02),(-.42,.19,.055,.05),(-.2,.21,.075,.085),(.05,.21,.066,.075),(.48,.2,.012,.02)),'f2f1ec')
    b.block(0.,-.17*l,.262*l,.13*l,.15*l,.06*l,'39434e')
    alas(b,[(0.,-.2*l,.3*l),(.6*l,-.18*l,.315*l),(.6*l,-.06*l,.315*l),(0.,-.02*l,.3*l)],.02*l,'f2f1ec')
    for s in (-1,1):
        b.block(s*.5*l,-.12*l,.338*l,.16*l,.13*l,.006*l,banda)
        b.block(s*.07*l,.02*l,.2*l,.01*l,.4*l,.02*l,banda)
        b.tube((s*.05*l,-.12*l,.15*l),(s*.13*l,-.12*l,.05*l),.012*l,'d8d8d4',n=3)
        rueda(b,s*.135*l,-.12*l,.045*l)
    rueda(b,0.,-.36*l,.04*l)
    hélice(b,0.,-.45*l,.19*l,.13*l,1.1)
    alas(b,[(0.,.36*l,.2*l),(.18*l,.38*l,.2*l),(.18*l,.46*l,.2*l),(0.,.47*l,.2*l)],.012*l,'f2f1ec')
    cola(b,l,.43,.2,.17,banda,False)
    return b


def hangar(w, l, h, tone, doors=5):
    """An old hangar: a low vault over whitewashed walls, sliding doors under a band."""
    b = city_parts()
    b.block(0.,0.,.36*h,w,l,.72*h,tone)
    arc = [(.51*w*cos(pi*k/8),.72*h+.28*h*sin(pi*k/8)) for k in range(9)]
    b.add([(x,y,z) for y in (-.51*l,.51*l) for x,z in arc],[tuple(range(9)),tuple(range(17,8,-1))]+[(k,k+9,k+10,k+1) for k in range(8)],'a9b0ad')
    b.block(0.,-.512*l,.7*h,1.005*w,.03*h,.06*h,'b0583c')
    for i in range(doors):
        b.block(((i+.5)/doors-.5)*.88*w,-.505*l,.32*h,.86*w/doors-.02*w,.03*h,.62*h,('7e9a8e','6f8b80')[i%2] if i != doors//2 else 'honey')
    b.face([(.13*h*cos(t),-.512*l-.01*h,.84*h+.13*h*sin(t)) for t in (2*pi*i/10 for i in range(10))],'39434e')
    return b


def torre_de_señales(h):
    """The signal tower of 1919: whitewashed, eight-sided, with a gallery below a glazed lantern."""
    b = city_parts()
    b.block(0.,0.,.1*h,.5*h,.42*h,.2*h,'efe9dc')
    b.block(0.,0.,.215*h,.55*h,.47*h,.03*h,'b0583c')
    lathe(b,0.,0.,[(0.,.17*h),(.7*h,.13*h),(.71*h,.2*h),(.74*h,.2*h),(.74*h,.12*h)],'f4efe3',8,pi/8)
    for z in (.33,.45,.57):
        b.block(0.,-.146*h+.03*(z-.33)*h,z*h,.05*h,.03*h,.06*h,'honey')
    lathe(b,0.,0.,[(.74*h,.12*h),(.88*h,.12*h)],'honey',8,pi/8)
    for i in range(8):
        a = pi/4*i
        b.vertical(.125*h*cos(a),.125*h*sin(a),.74*h,.88*h,.01*h,'f4efe3',n=3)
        b.vertical(.19*h*cos(a),.19*h*sin(a),.74*h,.79*h,.006*h,'4a4d52',n=3)
    lathe(b,0.,0.,[(.88*h,.16*h),(.9*h,.16*h),(1.*h,.02*h)],'b0583c',8,pi/8)
    b.vertical(0.,0.,h,1.24*h,.008*h,'4a4d52',n=3)
    return b


def cuatro_vientos():
    """The airfield: the old aeroplanes on the grass of the museum, the signal tower and the hangars, all left of the castles."""
    f = Frame('Plain')
    hierba, us, n = lejos('a3ab62',shade=.84), [-28.+i for i in range(round(29.+orilla))], 8
    for u in us[:-1]:
        for i in range(n):
            c = []
            for v,j in ((u,i),(u+1.,i),(u+1.,i+1),(u,i+1)):
                a, b = bordes(v)
                x, d = en(v,a+(b-a)*j/n)
                c.append((x,d,ciudad.base(d)+.03))
            f.face(c,hierba)
    a, b = estación
    m = 18
    for lo,hi,mat,lift in ((.0024,.0165,lejos('9aa860',shade=.84),.03),(.0095,.0125,lejos('86858a',shade=.92),.06)):
        for i in range(m):
            c = []
            for v,far in ((i,hi),(i+1,hi),(i+1,lo),(i,lo)):
                v = a+(b-a)*v/m
                x, d = en(v,al_raíl(v)+far)
                c.append((x,d,ciudad.base(d)+lift))
            f.face(c,mat)
    def franja(u0, u1, t0, t1, mat, lift, name='Pista', m=4):
        g, rows = f.child(name=name), []
        a, b = en(0.,t0)[1], en(0.,t1)[1]
        for i in range(m+1):
            d = a+(b-a)*i/m
            k, z = lens.scale(d,ciudad.base(d)), ciudad.base(d)+lift
            rows.append(((u0/k,d,z),(u1/k,d,z)))
        for p,q in zip(rows,rows[1:]):
            g.face([p[0],p[1],q[1],q[0]],mat)
    for t in range(24):                                    # what shows between the blocks of the town
        franja(-28.,27.,.556-.0049*t,.5511-.0049*t,hierba,-.2,'Plain',2)
    concrete = lejos('d6d1c4',shade=.92)
    franja(-28.,-9.6,.4712,.4672,concrete,.07)             # before the hangars of the museum
    flota = ((-8.35,.4808,1.95,30.,biplano,('b8433a','f0e2c0')),(-6.2,.4765,1.95,-28.,biplano,('e3b13c','f0e2c0')),(-9.65,.4712,2.3,36.,bimotor,()),(-7.2,.4676,2.,24.,helicóptero,('eceae2','d8502c')),
             (-10.7,.4845,2.1,-30.,reactor,('8a9298','a9b1b6')),(-13.,.4875,2.,32.,autogiro,()),(-15.3,.4905,2.2,-26.,reactor,('7b8458','a9a987')),(-17.7,.4935,2.1,30.,biplano,('d7d9d6','d7d9d6',2)),(-20.2,.4965,2.,-28.,biplano,('6f7d4c','e8dcb8')),
             (-11.8,.4745,2.,34.,helicóptero,('6d7a4e','4d5a38')),(-14.1,.477,1.95,-28.,biplano,('3f6ea3','efe4c8')),(-16.4,.4795,2.4,36.,bimotor,('b9c0b4',)),(-18.9,.4825,2.2,-30.,reactor,('9aa3a8','b9c1c5')),(-21.2,.485,2.1,34.,helicóptero,('eceae2','3d6ea6')),
             (-4.,.468,1.9,30.,avioneta,('c8433a',)))
    for u,top,l,turn,tipo,args in flota:
        x, d = en(u,top)
        bd.put(tipo(l*ciudad.size(d)/.66,*args),'Aviones',x,d,ciudad.base(d)+.1,radians(turn),haze=.6*ciudad.air(d),flood=.1)
        ciudad.reserve(x,d,2.,2.)
    for u,w,h,top,tone in ((-22.6,2.7,.92,.4685,'e6dcc6'),(-19.7,2.7,.92,.4675,'d9c3a2'),(-16.8,2.7,.92,.4665,'efe6d4'),(-13.9,2.7,.92,.4655,'d9c3a2'),(-11.2,2.4,.86,.4645,'e6dcc6')):
        x, d = en(u,top)
        k = ciudad.size(d)/.6
        bd.put(hangar(w*k,3.*k,h*k,tone),'Hangares',x,d+1.5*k,ciudad.base(d)+.02,.06,haze=.72*ciudad.air(d),flood=.14)
    x, d = en(-5.55,.4585)
    bd.put(torre_de_señales(1.85*ciudad.size(d)/.6),'Torre de Señales',x,d,ciudad.base(d)+.03,.2,haze=.55*ciudad.air(d),flood=.22)


# --- Casa de Campo, Madrid -----------------------------------------------------------------------------------------

def casa_de_campo():
    """Holm oaks over the hills, the lake at their foot, the cable car and the fairground above."""
    bd.hills('Casa de Campo',[(-40,1.2),(-27,1.1),(-21,1.24),(-16.4,1.06),(-12.,1.2),(-8.4,1.04),(-6.,1.14),(-3.6,.96),(-1.,1.06),(2.2,1.12),(5.8,.96),(9.6,1.1),(13.4,.94),(18.,1.08),(24.,.96),(40,1.04)],
             d=118.,foot=horizonte+.0005,haze=.27,woods=('46603f','7c9358'),canopy=.1,seed=5,lights=(26,-20.,20.),detail=.8)
    k = 1./lens.scale(112.)
    def poner(u, top, parts, name, d=112., haze=.2):
        x, z = lens.at(u,top,d)
        bd.put(parts,name,x,d,z,0.,haze=haze,paint=True,scale=k)
    def encina(b, u, z, r, rng):
        lathe(b,u,0.,[(z-.2*r,.55*r),(z+.3*r,r),(z+.85*r,.9*r),(z+1.25*r,.5*r),(z+1.4*r,.06*r)],rng.choice(('4b653f','5c7748','3f5a3a','6d8650')),6,rng.random())
    b = city_parts()                                       # the lake, a lens of light between the trees
    n = 30
    b.face([(1.75*cos(2*pi*i/n)*(1.+.07*sin(3*2*pi*i/n)),0.,.2*sin(2*pi*i/n)) for i in range(n)],bd._matter('a5d2e6',shade=.94))
    for i in range(8):
        b.block(-1.2+.34*i,-.02,-.02+.09*sin(2.1*i),.36,.004,.014,'eef7f8')
    poner(-5.,.4243,b,'Lago',112.,.1)
    rng, b = Random(4), city_parts()
    for i in range(300):                                   # holm oaks over the hills, thicker towards the foot
        u, t = -22.+44.*(i+rng.random())/300, rng.random()**.8
        z, r = .02+.86*t, rng.uniform(.085,.13)*(1.-.25*t)
        if abs(u+5.) < 1.95 and .16 < z < .72 or -7.2 < u < -5.2 and z > .7:
            continue
        encina(b,u,z,r,rng)
    poner(0.,horizonte,b,'Encinas',113.4,.24)
    b = city_parts()
    for i in range(34):                                    # and along the near shore of the lake
        encina(b,-2.+4.*(i+rng.random())/34,rng.uniform(-.03,.03),rng.uniform(.08,.12),rng)
    poner(-5.,.4283,b,'Encinas',111.4,.2)
    b = city_parts()                                       # the coaster and the drop tower of the fairground
    line, white = [], bd._matter('f3f1ea',shade=.9)
    for i in range(61):
        t = i/60
        line.append((-.8+1.6*t,.0,.1+.62*abs(cos(2.1*pi*t))**1.5*(1.-.55*t)+.03))
    for p,q in zip(line,line[1:]):
        b.tube(p,q,.02,'e0552f',n=4)
    for p in line[::3]:
        b.tube((p[0],0.,-.3),p,.008,white,n=3)
        b.tube((p[0]+.06,.05,-.3),p,.007,white,n=3)
    b.vertical(-1.02,0.,-.3,.86,.024,'3d6ea6',n=5)
    lathe(b,-1.02,0.,[(.5,.02),(.5,.08),(.57,.08),(.57,.02)],'efbf42',8)
    b.block(-1.02,-.05,.88,.07,.03,.04,bd._spark('ff5a40',6.))
    for i in range(6):
        b.block(-.7+.28*i,-.05,.1+.05*(i%3),.05,.02,.04,bd._spark(('ffd070','ff70a0','70c8ff')[i%3],6.))
    poner(-6.1,.4135,b,'Parque de Atracciones',117.,.2)
    b = city_parts()                                       # the cable car
    for u,h in ((-1.6,.5),(1.9,.42)):
        b.vertical(u,0.,-.3,h,.022,white,.014,n=4)
    way = [(-3.4,.1),(-1.6,.5),(1.9,.42),(4.2,.1)]
    for (u,z),(v,w) in zip(way,way[1:]):
        for i in range(8):
            s, t = i/8, (i+1)/8
            b.tube((u+(v-u)*s,0.,z+(w-z)*s-.36*s*(1-s)),(u+(v-u)*t,0.,z+(w-z)*t-.36*t*(1-t)),.007,'4a4d52',n=3)
        for s in (.3,.7):
            x, y = u+(v-u)*s, z+(w-z)*s-.36*s*(1-s)
            b.block(x,0.,y-.09,.1,.06,.1,('d8402f','3d6ea6')[int(10*s)%2])
            b.vertical(x,0.,y-.05,y,.006,'4a4d52',n=3)
    poner(-10.8,.412,b,'Teleférico',117.,.2)


def torre_del_norte(kind, h, w):
    """One of the towers of the north, by its crown."""
    b = city_parts()
    glass, bright, stone = bd._matter('54738a',shade=.8), bd._matter('8fb0c0',shade=.85), bd._matter('bdb8ae',shade=.85)
    if kind == 'pórtico':                                  # glass bodies hung between two cores
        for s in (-1,1):
            b.block(s*.42*w,0.,h/2,.16*w,.8*w,h,stone)
        for k in range(3):
            b.block(0.,0.,h*(.17+.29*k),.68*w,.7*w,.26*h,glass)
        b.block(0.,0.,.975*h,1.01*w,.82*w,.052*h,stone)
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


def edificio_españa(h):
    """The stepped slab of the Plaza de España, brick with white trim, and the slender tower next to it."""
    b = city_parts()
    brick, white, pale = bd._matter('b57a62',shade=.86), bd._matter('f0e6d6',shade=.9), bd._matter('d9cdbd',shade=.88)
    for w,t in ((.98,.5),(.74,.74),(.46,.93)):
        b.block(0.,0.,.5*h*t,w*h,(.34-.1*t)*h,h*t,brick)
        b.block(0.,0.,h*t,1.03*w*h,(.36-.1*t)*h,.022*h,white)
    b.block(0.,0.,.965*h,.24*h,.18*h,.09*h,brick)
    for s in (-1,1):
        for w,t in ((.47,.5),(.35,.74),(.21,.93)):
            b.vertical(s*w*h,-.1*h,h*t,h*(t+.07),.02*h,white,.004*h,n=4)
    for j in range(9):
        for i in range(11):
            x, t = .088*(i-5)*h, (j+.7)/9.6
            if abs(x) < (.45 if t < .48 else .34 if t < .72 else .2)*h and t < .92:
                b.block(x,-.19*h+.045*h*t,t*h,.034*h,.03*h,.05*h,('honey','cool','cool','amber')[(3*i+5*j)%4])
    for w,z0,z1 in ((.24,0.,.86),(.19,.86,1.08),(.12,1.08,1.2)):
        b.block(.78*h,.05*h,.5*(z0+z1)*h,w*h,.9*w*h,(z1-z0)*h,pale)
    for j in range(12):
        b.block(.78*h,-.062*h,(.08+.063*j)*h,.18*h,.01*h,.02*h,('cool','honey')[j%2])
    b.vertical(.78*h,.05*h,1.2*h,1.42*h,.012*h,white,.004*h,n=4)
    return b


def palacio(w):
    """The Royal Palace above the Manzanares, the dome of its chapel and the towers of the cathedral beside it."""
    b = city_parts()
    stone, white, lead = 'eee3d0', 'fdf7ea', '7e8896'
    h = .24*w
    b.block(0.,0.,.06*w,1.22*w,.5*w,.12*w,'cdbfa6')
    b.block(0.,0.,.12*w+h/2,w,.4*w,h,stone)
    b.block(0.,0.,.12*w+.97*h,1.02*w,.42*w,.05*h,white)
    for s in (-1,1):                                       # the corner pavilions
        b.block(s*.45*w,-.02*w,.12*w+.52*h,.13*w,.42*w,1.04*h,white)
    for i in range(13):
        for z,t in ((.12,.2),(.5,.34)):
            bd._pane(b,0.,0.,0.,.235*w,(i/12-.5)*.92*w,.12*w+z*h,.034*w,t*h,'honey' if (3*i)%5 < 2 and z > .3 else 'cool',steps=2)
    lathe(b,.1*w,.1*w,[(.12*w+h,.07*w),(.12*w+1.25*h,.07*w)],stone,12)
    lathe(b,.1*w,.1*w,[(.12*w+1.25*h+.08*w*sin(t),.075*w*cos(t)) for t in (0.,.4,.8,1.2)]+[(.12*w+1.25*h+.13*w,.004*w)],lead,12)
    x = .74*w                                              # the Almudena
    b.block(x,0.,.13*w,.34*w,.3*w,.26*w,stone)
    lathe(b,x,0.,[(.26*w,.1*w),(.38*w,.1*w)],stone,12)
    lathe(b,x,0.,[(.38*w+.12*w*sin(t),.105*w*cos(t)) for t in (0.,.4,.8,1.2)]+[(.55*w,.004*w)],lead,12)
    for s in (-1,1):
        bd._shaft(b,x+s*.13*w,-.13*w,0.,.36*w,.07*w,stone,white,2)
        bd._head(b,x+s*.13*w,-.13*w,.36*w,.07*w,.14*w,'helm',lead,white)
    return b


def madrid(rng):
    """Madrid, 9 to 15 km away: the towers of the north, the Plaza de España, the palace, the roofs of the south and Torrespaña."""
    k, pie = 1./lens.scale(131.), horizonte-.0215
    def poner(u, parts, name, turn=0., haze=.22, top=pie):
        x, z = lens.at(u,top,131.)
        bd.put(parts,name,x,131.,z,turn,haze=haze,paint=True,scale=k)
    for u,h,w,kind in ((-9.35,1.3,.32,'caleido'),(-8.86,1.66,.34,'espacio'),(-8.4,1.86,.34,'cristal'),(-7.94,1.74,.32,'escamas'),(-7.46,1.84,.38,'pórtico')):
        poner(u,torre_del_norte(kind,h,w),'Cuatro Torres',.25,.24)
    poner(-4.5,edificio_españa(1.16),'Plaza de España',.1,.2)
    poner(-2.35,palacio(1.66),'Palacio Real',.1,.13,pie+.0012)
    poner(10.6,bd.tv_tower(2.1,pod=.66,wide=1.9,mast='d9d4cc'),'Torrespaña',0.,.18)
    b = city_parts()
    walls = [bd._matter(t,shade=.86) for t in ('d9c8ae','c98f70','b9765a','e3dccd','a9b1b6')]
    for i in range(250):
        u = -5.4+31.*(i+rng.random())/250
        h, w = rng.uniform(.14,.36)*(1.7 if i%11 == 4 else 1.)*(.8 if -3.6 < u < -.6 else 1.), rng.uniform(.12,.28)
        b.block(u,rng.uniform(-.2,.2)+(.4 if u < -.6 else 0.),h/2,w,.12,h,rng.choice(walls))
        if rng.random() < .6:
            b.block(u,-.34,rng.uniform(.3,.85)*h,.5*w,.01,.03,rng.choice(('honey','amber','cool')))
    poner(0.,b,'Madrid',0.,.3)


# ---------------------------------------------------------------------------------------------------------------------

rng = Random(1917)
pinar.extend((x,d,1.1*r) for x,d,h,r in pinos)
group('09  •  Parque')
colina()
paseos(rng)
group('10  •  Castillo grande')
castillo_grande()
group('11  •  Castillo pequeño')
castillo_pequeño()
group('12  •  Terraza')
terraza_alta(rng)
group('13  •  Rosaleda')
rosaleda(rng)
estanques(rng)
pérgola(rng)
alfombra(rng)
group('14  •  Vidrio')
vidrio_al_aire(rng)
group('15  •  Paseantes')
gente('terraza',[(*del_eje(-2.6,-1.9),2),(*del_eje(1.2,-4.6),3),(*del_eje(6.8,-3.4),2),(*del_eje(-5.4,-1.7),1),(*del_eje(5.,-1.6),2)],rng,z=.045)
gente('escalera',[(*del_eje(-.7,-8.6),1)],rng,z=-.62)
gente('plaza',[(*del_eje(p,q),n) for p,q,n in ((-3.,-11.9,2),(2.4,-11.6,3),(3.9,-14.2,2),(-4.,-13.6,1),(-2.3,-17.2,3),(1.4,-18.1,2),(3.3,-16.6,1))],rng,z=bajo+.05)
gente('rosaleda',[(*del_eje(p,q),n) for p,q,n in ((1.5,-20.6,2),(-1.6,-23.6,1),(1.7,-25.6,2),(-1.55,-28.6,2),(1.6,-31.2,1),(-1.5,-34.4,2),(5.9,-21.6,2),(6.,-28.4,2),(5.9,-34.2,1),(-5.3,-24.8,1),
                                                  (-6.3,-27.6,2),(-6.3,-32.8,1),(.6,-35.8,2),(3.7,-24.,1),(-3.7,-31.9,1))],rng,z=bajo+.055)
gente('parque',[(x,d,n) for x,d,n in ((-10.,-15.6,2),(-15.6,-16.2,2),(-14.,-24.,2),(-13.8,-30.,1),(12.,-16.7,2),(17.2,-17.2,3),(12.6,-27.4,2),(-13.2,-8.,2),(-10.4,-1.8,1),
                                      (-4.7,3.2,2),(-6.,-35.8,2),(1.4,-37.3,2),(7.,-38.2,2),(-13.6,-34.5,2),(15.2,-39.4,2),(-17.8,-15.2,1),(17.6,-23.4,1))],rng)
x, d = del_eje(4.4,-37.45)
ciclista(Frame('Ciclistas',x,d,suelo(x,d)+.04,giro),.62,rng)
x, d = del_eje(-7.4,-37.1)
ciclista(Frame('Ciclistas',x,d,suelo(x,d)+.04,giro+180.),.44,rng)
for x,d,tela in ((-8.6,-10.6,'Rojo'),(-17.8,-23.8,'Azul'),(10.4,-27.6,'Verde'),(-18.6,-18.6,'Amarillo')):
    merienda(x,d,rng,tela)
for x,d,rx,rd,tonos,turn in ((-12.9,-12.6,1.25,.85,('rojo','amarillo','blanco'),12.),(10.6,-13.6,1.2,.8,('lila','blanco','rosa'),-14.),(-16.6,-7.6,1.3,.85,('naranja','amarillo','blanco'),20.),
                             (15.4,-7.2,1.3,.85,('rosa','blanco','rojo'),-18.),(-9.6,-24.6,1.1,.8,('amarillo','naranja','rojo'),0.),(-16.6,-34.,1.2,.8,('blanco','rosa','granate'),10.),
                             (9.2,-29.4,1.1,.75,('blanco','lila','rosa'),0.),(14.8,-31.8,1.2,.8,('amarillo','rojo','blanco'),-8.),(-9.2,-2.4,1.1,.7,('blanco','rosa','rojo'),24.),(12.4,-4.4,1.,.65,('naranja','blanco','amarillo'),-20.)):
    macizo(x,d,rx,rd,tonos,rng,turn)
macizo(-1.75,3.5,.95,.8,('rosa','blanco','granate'),rng)
macizo(-6.9,4.3,1.05,.75,('amarillo','naranja','rojo'),rng,-16.)
for line,i,j,s in ((ermita,3,13,-1),(ermita,2,13,1),(subida,30,38,1)):
    way = [al_lado(p,.86*s) for p in line[i:j]]
    boj(Frame('Clipped hedges • setos',0.,0.,.02),way,.24,.3,rng)
juegos(17.8,-11.4,-16.)
gente('juegos',[(17.6,-13.2,2),(19.,-10.4,2)],rng,.42)
juegos_de_agua(17.4,-27.4,rng)
group('16  •  Arboleda')
arboleda(rng)
pradera_florida(rng)
group('17  •  Bloques')
for x,d,w,l,n,turn,tono,techo in bloques:
    bloque(Frame('Bloques',x,d,valle-.03,turn),w,l,n,rng,.5,tono,techo)
group('18  •  Cercanías y A-5')
autopista(rng)
ferrocarril()
andén()
group('19  •  Cuatro Vientos')
cuatro_vientos()
group('20  •  Alcorcón')
ciudad.roads += [([p[:2] for p in autovía[::3]],7.6,False,False),([p[:2] for p in vía[::3]],3.8,False,False)]
ciudad._avenue = lambda *_: None                           # drawn above, in more detail
for x,d,w,l,_,turn,*_ in bloques:
    a = radians(turn)
    ciudad.reserve(x-.5*l*sin(a),d+.5*l*cos(a),w+.8,l+1.2,a)


def libre(x, d):
    """Where the town may stand: behind the hill, outside the airfield."""
    if d < fondo(x)-.4:
        return False
    u, top = lens.see(x,d,ciudad.base(d))
    if estación[0] < u < estación[1] and al_raíl(u)-.002 < top < al_raíl(u)+.0165:
        return False
    a, b = bordes(u)
    return u > orilla or not b < top < a


def barrio(x, d):
    r, (u, top) = ciudad.rng.random(), lens.see(x,d,ciudad.base(d))
    if -13. < u < -3. and top > .48:                       # nor before the train
        return 'park' if r < .7 else 'square'
    if -8. < u < -2.4 and top < .4445:                     # nothing high before the lake
        return 'park' if r < .7 else 'villas'
    if top > .47:
        return 'quarter' if r < .5 else 'estate' if r < .82 else 'park'
    return 'quarter' if r < .4 else 'estate' if r < .78 else 'villas' if r < .84 else 'park'


ciudad.fill(barrio,walls=('b9694b','a85a3e','c98b63','d9b48c','e6dcc8','9a5540','bf7552'),roofs=('b5653f','a3573a','c27c55','a9a39a'),
            roof=('hip','flat','hip'),rise=.17,pines=.2,slabs=(4,5,6,7),lit=.34,lamps=5,floors=(3,4,4),where=libre,fit=True,leafy=1.1)
ciudad.stats()
group('21  •  Madrid y Guadarrama')
bd.air(day='c3d3e6')
casa_de_campo()
madrid(Random(28))
bd.hills('Monte de El Pardo',[(-40,1.3),(-25,1.5),(-19.6,1.2),(-14.6,1.42),(-10.,1.15),(-6.,1.),(-2.4,.9),(1.4,.96),(5.4,.88),(9.,.95),(12.6,.86),(17.,.96),(22.,.9),(40,1.)],
         d=148.,foot=horizonte-.001,haze=.36,sky=.08,woods=('45604c','7a8a66'),mist=.5,seed=12,detail=.55)
bd.mountains('Guadarrama',[(-40,2.4),(-26,2.9),(-22.4,3.3),(-20.4,2.8),(-18.2,3.5),(-16.4,3.),(-14.8,3.3),(-13.2,2.7),(-11.8,2.9),(-10.4,2.3),(-9.,2.35),(-7.4,1.8),(-5.6,1.65),(-3.8,1.3),(-1.6,1.2),
                           (1.,1.05),(4.,.95),(8.,.9),(14.,.85),(22.,.8),(40,.7)],
             d=205.,foot=horizonte-.002,haze=.44,sky=.18,rugged=.6,snow=1.95,treeline=.45,rock=('8f90a4','666a88'),
             cover=('55667a','7a8696'),seed=23,detail=.8)
finish()

"""Algeciras. The bay and the Rock of Gibraltar on a windy June evening, from the rocky point of San García.

The camera hangs over the path on the point and looks north-north-east, bearing 20 degrees. From the left: the town with the church of Our Lady
of the Palm (328 degrees), the cranes of the container port (0), the refinery and the white houses of San Roque (20) and the Rock of Gibraltar (62).
Behind them the cork-oak hills with their wind turbines and three ranges of the mountains of Ronda, each paler than the one before it, run out
into the open sea on the right. The evening sun stands on the left.

Moved: all angles are squeezed and the Rock is pulled in from the right. It is turned some 17 degrees, because its northern cliff would show almost
edge-on from here, and its crest falls to the right, though the southern summit is really the highest. The market hall and the Moorish walls have come
down to the road by the water. The boats, the beach and the people are much too large for the town, and the town for the mountains.
Drawn from memory, without notes or pictures: the tower and the dome of the church, the square with its tiled fountain, the shell of the market hall,
what is left of the walls, the moles, the colours of the cranes and of the two lighthouses, the works across the bay and the lines of the mountains.
Made up: every ship, house and garden, the control tower, the beach bar, the lamps and the rock pools.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import bmesh
import bpy
import numpy as np

from city_kit import city_bond, city_pantiles
from civic import tricolour
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

inclina, mira = 11.5, 5.6
aim_camera(xyz(0.,-focus*cos(radians(inclina)),mira+focus*sin(radians(inclina))),inclina,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,mira))

import backdrop as bd  # reads the camera

lens = bd.Lens()
linea = .424                            # the open horizon on the right, in the frame


def punto(u, top, z=0.):
    """The place (x, d) at height z that appears at u and top in the frame."""
    v, b = (.5-top)*lens.rise, z-lens.z
    a = b*(focus*lens.c+v*lens.s)/(v*lens.c-focus*lens.s)
    return lens.x+u*(a*lens.c-b*lens.s)/focus, lens.d+a


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def tramos(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def lejos_de(X, D, line):
    """Distance of every point of a grid from a polyline."""
    best = np.full(np.shape(X),1e9)
    for (a,b),(p,q) in zip(line,line[1:]):
        u, v = p-a, q-b
        t = np.clip(((X-a)*u+(D-b)*v)/(u*u+v*v),0.,1.)
        best = np.minimum(best,np.hypot(X-a-t*u,D-b-t*v))
    return best


def dentro(X, D, loop):
    """Whether the points of a grid lie inside an outline."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    odd = np.zeros(X.shape,bool)
    for (a,b),(p,q) in zip(loop,loop[1:]+loop[:1]):
        odd ^= ((b > D) != (q > D)) & (X < a+(p-a)*(D-b)/((q-b) or 1e-9))
    return odd


# --- Materials ---------------------------------------------------------------------------------

for name,tone,shade in (
        ('Cal','fbf6ea','e2d8c4'), ('Cal fría','f2f2ee','d4d5d2'), ('Cal crema','f6e8cd','dcc7a2'), ('Albero','e2ae5c','bb8238'), ('Albero claro','efcf95','cfa766'), ('Salmón','eab99a','c98f70'),
        ('Hormigón','cdc6b9','a9a193'), ('Hormigón claro','e2dccf','c3bbac'), ('Hormigón viejo','aaa294','857d70'), ('Losa','e0d0b2','c1ae8b'), ('Terrazo','dbcfba','bbad96'), ('Baldosín','c98f6b','a56e50'),
        ('Piedra','d9c297','b3966a'), ('Mármol','f1eadd','d8cebb'), ('Asfalto','75767b','5b5c62'), ('Explanada','b9b3a8','958f85'), ('Corteza','8a7058','5c4735'), ('Estípite','a08464','715a42'),
        ('Madera','a9764c','7a5034'), ('Cubierta','c59a68','9a7146'), ('Tabla','d8b98c','b0905f'), ('Barro','c17a52','96553a'), ('Esparto','c9a566','97743f')):
    surface(name,tone,.82,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone,shade,course in (
        ('Sillar','dcc598','b49a6c',.17), ('Mampostería','cda878','9b7748',.15), ('Muelle','bdb3a1','8d8372',.36)):
    city_bond(surface(name,tone,.84,texture=(shade,(2.6,2.8,3.1),.016)),course=course)
for name,tone in (
        ('Blanco','fdfaf2'), ('Rojo','d5382c'), ('Azul','2566b4'), ('Azul marino','1d3560'), ('Celeste','74b8de'), ('Verde','2f8f63'), ('Verde oscuro','1f5a48'), ('Amarillo','f7c936'), ('Naranja','f07a2c'),
        ('Turquesa','3bb0ab'), ('Rosa','e58aa0'), ('Lila','a497cc'), ('Granate','8c2f34'), ('Óxido','a5482f'), ('Negro','25262b'), ('Gris','8d9499'), ('Gris claro','cbcfd0'), ('Patente','9c382c'),
        ('Piel','dfa27a'), ('Piel morena','a46d4a'), ('Piel clara','eebc98'), ('Pelo','392a22'), ('Pelo claro','a9814f'), ('Lona','f7f0e0'), ('Lona cruda','ead9b6'), ('Corcho','f2a23a'),
        ('Red azul','2d5f8c'), ('Red ocre','b98a4e'), ('Red verde','3f8a72'), ('Goma','2b2b30'), ('Puerta','70462f'), ('Persiana verde','5f8d70'), ('Marco','f7f2e6'), ('Sombra','4b4038'), ('Azul grúa','2f6da8'), ('Naranja grúa','e2622c')):
    surface(name,tone,.55)
for name,tone,shade in (('Roca','c99a5e','946a3c'),('Roca clara','dfb77c','b0834f'),('Roca mojada','6f5334','4a3622')):
    surface(name,tone,.8 if name != 'Roca mojada' else .35,texture=(shade,(3.4,3.4,9.),.03))


def piedras(name, tone, shade, largo, alto):
    """Rubble masonry: stones of uneven size and tone between dark joints."""
    mat = surface(name,tone,.88,texture=(shade,(2.6,2.8,3.1),.012))
    g = bd._Graph(mat)
    at = g.node('VectorMath',g.node('NewGeometry').outputs['Position'],(1./largo,1./largo,1./alto),operation='MULTIPLY').outputs[0]
    cell = g.node('SeparateColor',g.node('TexVoronoi',at,None,1.).outputs['Color']).outputs[0]
    edge = g.node('TexVoronoi',at,None,1.,feature='DISTANCE_TO_EDGE').outputs['Distance']
    face = g.node('MapRange',edge,.01,.13,0.,1.).outputs[0]
    shown = g.math('MULTIPLY',g.node('MapRange',cell,0.,1.,.8,1.16).outputs[0],g.node('MapRange',face,0.,1.,.56,1.).outputs[0])
    out = g.node('VectorMath',g.bs.inputs['Base Color'].links[0].from_socket,None,operation='SCALE')
    g.set(out.inputs['Scale'],shown)
    g.set(g.bs.inputs['Base Color'],out.outputs[0])
    relief = g.node('Bump')
    relief.inputs['Distance'].default_value, relief.inputs['Strength'].default_value = .02, .6
    g.set(relief.inputs['Height'],face)
    g.set(relief.inputs['Normal'],g.bs.inputs['Normal'].links[0].from_socket)
    g.set(g.bs.inputs['Normal'],relief.outputs[0])


piedras('Muralla','cdbb98','94805f',.17,.1)
piedras('Mampuesto','d9b684','a17f50',.27,.16)
surface('Hierro','2c3034',.45,.4)
surface('Inox','cfd4d6',.25,.7)
surface('Cristal','26404f',.16,.35)
surface('Azulejo','3f6fa8',.35,0.,('e9efe9',(9.,9.,9.),.002))
surface('Bombilla','ffe7b2',.32,glow=7.)
surface('Mercado • cáscara','f4efe4',.7,texture=('dcd3c2',(1.4,1.4,1.4),.006))
tejas = [city_pantiles('Teja '+name,tone,shade,rib=.17,course=.1) for name,tone,shade in
         (('roja','c97a50','8d4c33'), ('vieja','bb7c56','825238'), ('clara','d99a6c','a66a45'))]


def luminoso(name, tone, rough, glow, share):
    """A surface with a light of its own that follows the hours."""
    bs = surface(name,tone,rough).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(glow)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',share.get(phase,0.),frame)


luminoso('Linterna','fff0c8',.25,'ffe09a',dict(dawn=1.2,day=.1,evening=1.1,dusk=5.,night=9.))
luminoso('Foco','f4f1ea',.3,'fff1d2',dict(dawn=.8,evening=.6,dusk=5.,night=8.))
luminoso('Baliza roja','d8322b',.35,'ff2a1c',dict(dawn=.7,day=.1,evening=.45,dusk=3.,night=5.))
luminoso('Baliza verde','1f9a5c',.35,'22ff86',dict(dawn=.7,day=.1,evening=.45,dusk=3.,night=5.))
luminoso('Ventanal','2b3d49',.16,'ffc98a',dict(dawn=.35,evening=.14,dusk=1.2,night=1.7))

vidrios = []
for i,(base,shade,tint,gain) in enumerate((
        ('4a6a82','2a3d52','986549',.02), ('55656f','2e3440','c78747',.05), ('41576a','252c3c','ffc065',.6),
        ('45464c','202128','ffbe73',1.6), ('52463f','292227','ef8b35',1.2), ('57534f','2a2830','ffd291',2.1))):
    vidrios.append('Vidrio %d'%i)
    bs = surface(vidrios[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.3,'day':.015,'evening':.3,'dusk':.85,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Palma',('2f4d2c','3f6233','4f7539','648a42','7d9e4b','97b25a','b3c470')),
        ('Pino',('203b28','2b4d2f','3a6035','4c733c','638746','7d9b52','9db063')),
        ('Ficus',('23422a','2f5631','3e6b38','52803f','6b964a','86aa57','a6bf6a')),
        ('Monte',('33492d','445c33','576f3b','6d8446','87994f','a2ac5f','c1c37d')),
        ('Pita',('4a675c','5d7d6d','72917d','8aa68e','a3b99f','bccbb0','d3dcc4')),
        ('Retama',('7a8a2e','a89a1f','d6b11c','f2c71e','fbd93a','fde566','fef0a0')),
        ('Buganvilla',('7d1f52','9c2963','b93774','cf4d88','dd6b9c','e98fb2','f2b2c8'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d3322f','e85f7d','f6c83a','f6f1e6')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def vidrio(rng, calido=False):
    return vidrios[rng.choice((2,3,3,4,4,5) if calido else (0,0,1,1,2,2,3,3,4,5))]


# --- The lie of the land ------------------------------------------------------------------------

lejos = punto(0.,linea)[1]              # where the modelled sea ends
q_muelle = radians(65.6)                # the quay of the container port runs away from us
muelle = (-7.8,9.)                      # its near corner
qx, qd = cos(q_muelle), sin(q_muelle)


def en_muelle(s, t):
    """s metres along the container quay from its near corner, t metres out over the water."""
    return muelle[0]+s*qx+t*qd, muelle[1]+s*qd-t*qx


ancho_muelle = 4.3
largo_muelle = 17.4
explanada = [muelle,en_muelle(largo_muelle,0.),en_muelle(largo_muelle,-ancho_muelle),en_muelle(0.,-ancho_muelle)]     # the apron of the container port
dique = [(1.,18.4),(-.4,14.2),(-2.1,9.2),(-2.9,6.5)]                                              # the detached breakwater, with its light at the near end
# The shore of the town: ferry quay on the left, behind the port, then the inner bay.
tierra = [(-48.,48.),(-48.,6.2),(-17.,8.4),explanada[3],explanada[2],(-4.,30.8),(-4.2,36.),(-7.,40.6),(-12.,43.),(-17.,45.4),(-24.,48.)]
# The far shore of the bay, up to the foot of the Rock.
ribera = [(-48.,46.4),(-22.,44.8),(-13.,43.6),(-7.6,44.2),(-5.2,44.6),(-4.4,42.4),(-3.7,39.),(-3.,36.),(-2.3,33.6),(-1.,31.2),(.6,29.6)]
norte_ = ribera+[(3.2,31.),(3.6,38.),(3.6,99.),(-48.,99.)]


def encogido(loop, by):
    """An outline moved inwards by a few centimetres."""
    n, out = len(loop), []
    area = sum(a*q-p*b for (a,b),(p,q) in zip(loop,loop[1:]+loop[:1]))
    for i in range(n):
        (a,b),(c,d),(e,f) = loop[i-1], loop[i], loop[(i+1)%n]
        u, v = np.array((c-a,d-b)), np.array((e-c,f-d))
        u, v = u/np.hypot(*u), v/np.hypot(*v)
        m = np.array((-u[1]-v[1],u[0]+v[0]))*(1. if area > 0. else -1.)
        m = m/max(.3,m@m*.5)*by
        out.append((c+m[0],d+m[1]))
    return out


explanada_corta, tierra_corta = encogido(explanada,.5), encogido(tierra,.5)


# The waterline of the near shore from left to right, then the feet of the two banks behind the rocks.
orilla = [(-40.,-27.),(-21.4,-29.4),(-17.8,-30.9),(-15.2,-33.1),(-13.3,-37.4),(-11.5,-41.8),(-9.3,-44.1),(-7.,-45.1),(-5.1,-44.6),(-4.1,-43.1),(-2.8,-44.9),(-1.1,-47.),(.6,-45.7),(2.,-43.1),
          (3.5,-40.6),(4.8,-39.1),(6.2,-35.7),(7.8,-31.),(9.3,-25.8),(10.9,-21.8),(13.1,-19.1),(15.4,-19.8),(18.4,-17.),(23.2,-15.2),(40.,-12.)]
talud = [(-40.,-31.),(-20.,-33.8),(-17.2,-36.4),(-15.4,-41.),(-14.7,-47.),(-14.2,-53.),(-11.5,-58.6),(-6.,-60.5),(-1.,-58.4),(3.4,-53.8),(6.2,-48.4),(8.2,-42.6),(9.7,-37.),
            (10.9,-31.4),(12.2,-26.6),(14.6,-24.4),(18.,-23.),(23.,-20.),(40.,-17.)]
charcas = [(3.4,-45.6,1.15,.62,-28.),(6.1,-41.3,.95,.6,-40.),(.3,-49.3,1.2,.55,-20.),(8.6,-34.4,.8,.5,-55.),(-2.6,-47.6,.8,.42,-10.),(4.9,-48.6,.7,.4,-35.),
            (11.6,-23.7,.75,.4,-30.)]       # rock pools: x, d, half axes, turn
nivel_charca = .15
rumbo_estrato = radians(118.)           # the beds of sandstone run out into the sea


def costa(X, D):
    """The near shore: tilted beds of sandstone cut flat by the sea, a cove with sand and the banks behind them.
    Returns the height and the shares of sand and of plants."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    px, pd = np.array(orilla).T
    tx, td = np.array(talud).T
    fuera = lejos_de(X,D,orilla)*np.where(D < np.interp(X,px,pd),1.,-1.)
    alto = lejos_de(X,D,talud)*np.where(D < np.interp(X,tx,td),1.,-1.)
    arena = suave((X+13.6)/1.3)*suave((-5.3-X-.25*(D+45.))/1.1)*suave((fuera+4.)/2.)
    along, across = X*cos(rumbo_estrato)+D*sin(rumbo_estrato), X*sin(rumbo_estrato)-D*cos(rumbo_estrato)
    fase = across/.74+.55*bd._fractal(across*.23+1.,along*.09,5,3)+.12*bd._noise(across*.5,along*.7,8)
    capa, r = np.floor(fase), fase-np.floor(fase)
    dura = bd._hash(capa,capa*0.+3.,2)[0]                                              # how hard each bed is
    roto = np.clip(.72+1.3*bd._noise(along*.42+capa*3.7,capa*1.9,17),.05,1.25)
    lomo = np.where(r < .84,(r/.84)**.75,(1.-r)/.16)                                   # a gentle back and a broken front
    fino = bd._fractal(X*1.9,D*1.9,29,3)
    base = np.where(fuera > 0.,.02+.24*(1.-np.exp(-fuera/2.6))+.012*fuera,.02+.2*fuera)
    roca = base+(.1+.36*dura**1.6)*roto*(lomo-.36)*np.clip(1.15+.22*fuera,0.,1.)+.035*fino
    playa = np.where(fuera > 0.,.075*fuera+.18*(1.-np.exp(-fuera/2.2)),.13*fuera)+.02*bd._noise(X*.9,D*.9,33)
    z = roca*(1.-arena)+playa*arena
    for x,d,a,b,giro in charcas:
        t = radians(giro)
        u, v = ((X-x)*cos(t)+(D-d)*sin(t))/a, ((D-d)*cos(t)-(X-x)*sin(t))/b
        q = np.hypot(u,v)+.42*bd._fractal(along*.8+x,across*1.9,41,3)+.16*bd._noise(X*2.6,D*2.6,43)
        vaso = nivel_charca+np.clip(.4*(q-1.),-.22,.055)                                # the basin and its rim
        z = np.where(q < 1.7,vaso+(z-vaso)*np.where(z > vaso,suave((q-1.)/.5),suave((q-1.2)/.5)),z)
    terraza = 1.28+.5*suave(alto/6.)+.16*bd._fractal(X*.22,D*.22,51,3)
    sube = suave((alto+.35+.35*bd._noise(X*.8,D*.8,53))/1.25)
    z = z+np.maximum(0.,terraza-z)*sube
    planta = suave((alto-.35)/.9)*np.clip(.7+1.5*bd._fractal(X*.45,D*.45,57,3),0.,1.)
    return z, arena*(1.-sube), planta, capa, np.clip(sube*(1.-sube)*4.,0.,1.)


_mapa = {}


def _costa(que, x, d):
    """Height ('z'), sand or the distance from the path at one point of the near shore, read from a fine grid."""
    if not _mapa:
        a, b = np.arange(-34.,34.05,.1), np.arange(-72.,-9.95,.1)
        X, D = np.meshgrid(a,b,indexing='ij')
        z, arena, *_ = costa(X,D)
        _mapa.update(z=z,arena=arena,camino=lejos_de(X,D,sendero))
    g = _mapa[que]
    u, v = min(max((x+34.)/.1,0.),g.shape[0]-1.001), min(max((d+72.)/.1,0.),g.shape[1]-1.001)
    i, j = int(u), int(v)
    u, v = u-i, v-j
    return float((1.-u)*(1.-v)*g[i,j]+u*(1.-v)*g[i+1,j]+u*v*g[i+1,j+1]+(1.-u)*v*g[i,j+1])


def costa_en(x, d):
    return _costa('z',x,d)


def en_charca(x, d):
    """Whether a point lies in one of the rock pools."""
    for a,b,p,q,giro in charcas:
        t = radians(giro)
        if hypot(((x-a)*cos(t)+(d-b)*sin(t))/p,((d-b)*cos(t)-(x-a)*sin(t))/q) < 1.6:
            return True
    return False


def campo(ob, label, values):
    ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.asarray(values,np.float32).ravel())


def tejido(name, X, D, Z, keep, mat, campos=None, suaves=True):
    """A sheet over a grid. Only quads with a corner in `keep` are drawn."""
    n, m = X.shape
    whole = keep[:-1,:-1]|keep[1:,:-1]|keep[1:,1:]|keep[:-1,1:]
    used = np.zeros((n,m),bool)
    for a,b in ((0,0),(1,0),(1,1),(0,1)):
        used[a:n-1+a,b:m-1+b] |= whole
    index = np.cumsum(used.ravel()).reshape(n,m)-1
    W = np.stack((C*X+S*D,-S*X+C*D,Z),-1)[used]
    fs = np.stack((index[:-1,:-1],index[1:,:-1],index[1:,1:],index[:-1,1:]),2)[whole]
    ob = mesh(name,W.tolist(),fs.tolist(),mat,suaves)
    for label,values in (campos or {}).items():
        if values.ndim == 3:
            rgba = np.ones((int(used.sum()),4),np.float32)
            rgba[:,:3] = values[used]
            ob.data.attributes.new(label,'FLOAT_COLOR','POINT').data.foreach_set('color',rgba.ravel())
        else:
            campo(ob,label,values[used])
    return ob


def tono(h):
    return np.array(color(h)[:3])


def funde(a, b, t):
    return a*(1.-t[...,None])+b*t[...,None]


def pintado(name, rugoso=.9, grano=((7.,7.,7.),.16), relieve=.02, niebla=None, brillo=None, grietas=None, matas=8.):
    """A material that takes its colour from the vertices of a mesh, with a fine grain."""
    mat = surface(name,'b0a080',rugoso)
    g = bd._Graph(mat)
    tint = g.node('Attribute')
    tint.attribute_name = 'Tinte'
    noise = g.noise(1.,4.,grano[0])
    shade = g.node('MapRange',noise,.3,.7,1.-grano[1],1.+grano[1]).outputs[0]
    out = g.node('VectorMath',tint.outputs['Color'],None,operation='SCALE')
    g.set(out.inputs['Scale'],shade)
    tinta, alto_ = out.outputs[0], noise
    if grietas:
        # Joints in the bare rock: broken dark lines between tall blocks.
        dato, tamano, hondo = grietas
        bare = g.node('Attribute')
        bare.attribute_name = dato
        at = g.node('VectorMath',g.node('NewGeometry').outputs['Position'],tamano,operation='MULTIPLY').outputs[0]
        warp = g.node('VectorMath',at,g.node('VectorMath',g.node('TexNoise',at,None,1.3,2.).outputs[1],None,operation='SCALE').outputs[0],operation='ADD').outputs[0]
        cell = g.node('TexVoronoi',warp,None,1.,feature='DISTANCE_TO_EDGE')
        line_ = g.node('MapRange',cell.outputs['Distance'],0.,.07,1.,0.).outputs[0]
        line_ = g.math('MULTIPLY',line_,g.node('MapRange',g.noise(1.,2.,(1.5,1.5,.8)),.4,.62,.1,1.).outputs[0])      # they come and go
        block = g.node('TexVoronoi',warp,None,1.).outputs['Color']
        tone = g.node('MapRange',g.node('SeparateColor',block).outputs[0],0.,1.,.88,1.1).outputs[0]
        shade_ = g.math('SUBTRACT',tone,g.math('MULTIPLY',line_,.3))
        at = g.node('VectorMath',g.node('NewGeometry').outputs['Position'],(matas,)*3,operation='MULTIPLY').outputs[0]
        at = g.node('VectorMath',at,g.node('VectorMath',g.node('TexNoise',at,None,.7,2.).outputs[1],(2.2,)*3,operation='MULTIPLY').outputs[0],operation='ADD').outputs[0]
        scrub = g.node('TexVoronoi',at,None,1.).outputs['Distance']                                                # round bushes, dark between them
        bush = g.node('MapRange',scrub,.15,.75,1.16,.66).outputs[0]
        k = g.node('MapRange',bare.outputs['Fac'],0.,1.,bush,shade_).outputs[0]
        cracked = g.node('VectorMath',tinta,None,operation='SCALE')
        g.set(cracked.inputs['Scale'],k)
        tinta = cracked.outputs[0]
        alto_ = g.math('SUBTRACT',noise,g.node('MapRange',bare.outputs['Fac'],0.,1.,g.math('MULTIPLY',scrub,1.1),g.math('MULTIPLY',line_,hondo)).outputs[0])
    g.set(g.bs.inputs['Base Color'],tinta)
    if brillo:
        wet = g.node('Attribute')
        wet.attribute_name = brillo
        g.set(g.bs.inputs['Roughness'],g.node('MapRange',wet.outputs['Fac'],0.,1.,rugoso,.18).outputs[0])
    bump = g.node('Bump')
    bump.inputs['Distance'].default_value, bump.inputs['Strength'].default_value = relieve, .6
    g.set(bump.inputs['Height'],alto_)
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    if niebla:
        bd._fade(mat,*niebla)
    return mat


def litoral():
    """Ledges of golden sandstone with pools between them, the sand of the cove and dry banks with thyme."""
    pintado('Arenisca',.86,((5.,5.,7.),.2),.03,brillo='Mojada')
    x, d = tramos((-31.,-16.,.38),(-16.,11.6,.165),(11.6,31.,.3)), tramos((-70.,-54.,.6),(-54.,-34.,.165),(-34.,-12.,.24))
    X, D = np.meshgrid(x,d,indexing='ij')
    Z, arena, planta, capa, corte = costa(X,D)
    ancho = np.array([lens.reach(v) for v in d])+3.6
    keep = (Z > -.42)&(np.abs(X) < ancho)
    h1, h2 = bd._hash(capa,capa*0.+7.,3)
    veta = bd._fractal(X*.6+capa*.7,D*.6,61,3)
    piedra = funde(tono('c79655'),tono('e2bb7e'),np.clip(h1+.5*veta,0.,1.))
    piedra = funde(piedra,tono('8f6338'),np.clip(1.5*(h2-.62)+.35*veta,0.,.8))
    piedra = funde(piedra,tono('a89a78'),.6*np.clip(3.*(h1-.82),0.,1.))                                        # a grey bed of marl
    piedra = funde(piedra,tono('d9a968'),.7*corte)
    algas = np.clip((.2-Z)/.14,0.,1.)*np.clip(.5+1.4*bd._fractal(X*1.1,D*1.1,63,3),0.,1.)
    piedra = funde(piedra,tono('6d7440'),.55*algas)
    mojada = np.clip((.13+.05*bd._noise(X*1.5,D*1.5,65)-Z)/.12,0.,1.)
    piedra = piedra*(1.-.52*mojada[...,None])
    suelo_ = funde(tono('eed5a6'),tono('dcbd86'),np.clip(.5+1.2*bd._fractal(X*1.6,D*1.6,67,3),0.,1.))
    humeda = np.clip((.17+.04*np.sin(.9*X)-Z)/.12,0.,1.)
    suelo_ = suelo_*(1.-.34*humeda[...,None])
    seco = funde(tono('a99356'),tono('6f7c3e'),np.clip(.5+1.4*bd._fractal(X*.9,D*.9,69,4),0.,1.))
    tinte = funde(funde(piedra,suelo_,arena),seco,.85*planta)
    camino = np.clip(1.-lejos_de(X,D,sendero)/.42,0.,1.)
    tinte = funde(tinte,tono('e3c391'),suave(1.8*camino))
    bandas = np.clip(.5+.9*np.sin(17.*Z+2.6*bd._fractal(X*.35,D*.35,71,3)+.4*X),0.,1.)
    tinte = funde(tinte,tono('f2cd8e'),.55*corte*bandas*(1.-arena))
    tinte = funde(tinte,tono('94683a'),.45*corte*(1.-bandas)*(1.-arena))
    tejido('Shore',X,D,Z,keep,'Arenisca',dict(Tinte=tinte,Mojada=np.maximum(mojada*(1.-arena),.8*humeda*arena)))
    # Still water in the pools.
    agua = surface('Charca','3c7680',.05,.1,('24545c',(1.6,1.6,1.6),.0015))
    agua.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .7
    f = Frame('Charcas')
    for x,d,a,b,giro in charcas:
        g = f.child(x,d,nivel_charca-.012,giro)
        g.face([(1.42*a*cos(2*pi*i/26),1.42*b*sin(2*pi*i/26),0.) for i in range(26)],'Charca')


sendero = [(7.6,-66.),(10.4,-58.),(12.4,-50.),(12.7,-42.),(14.3,-35.5),(14.,-31.),(16.8,-28.6),(20.5,-26.),(28.,-23.)]


# --- The Rock ------------------------------------------------------------------------------------

giro_penon = radians(17.)
rx, rd = cos(giro_penon), sin(giro_penon)
talla = 1.2                             # metres of the scene for one of the tables below
norte = (1.6,36.6)                      # the crest above the northern cliff
cresta = ((0.,4.58),(.28,4.93),(.6,5.09),(1.,4.99),(1.6,4.8),(2.2,4.72),(2.7,4.62),(3.2,4.78),(3.6,4.92),(4.05,4.78),(4.6,4.52),(5.2,4.42),(5.7,4.5),(6.15,4.72),(6.5,4.74),
            (6.85,4.5),(7.2,4.02),(7.6,3.3),(8.1,2.55),(8.6,1.95),
          (9.2,1.52),(10.1,1.32),(10.7,1.1),(11.1,.72),(11.8,.52),(12.7,.44),(13.1,.2),(13.5,-.3))
falda = ((0.,6.1),(7.,5.7),(8.5,4.9),(10.,4.),(11.4,3.2),(12.7,2.1),(13.5,1.3))          # how far the western shore lies from the crest
perfil = ((0.,-.05),(.012,.02),(.05,.05),(.2,.075),(.32,.15),(.46,.3),(.6,.47),(.71,.6),(.77,.7),(.84,.82),(.92,.92),(1.,1.))
acantilado = ((0.,-2.3,-.02),(.1,-1.5,.05),(.22,-.85,.13),(.3,-.56,.22),(.36,-.46,.3),(.88,-.1,.93),
            (1.,.1,1.))      # the northern face: share, metres out from the crest, share of the height
penon = {}


def levanta_penon():
    """The Rock as a grid: the northern cliff first, then the long western flank down to Europa Point."""
    b = np.linspace(0.,1.,50)
    cs, cv = np.interp(b,[p[0] for p in acantilado],[p[1] for p in acantilado]), np.interp(b,[p[0] for p in acantilado],[p[2] for p in acantilado])
    ss = np.arange(.19,13.55,.062)
    s = np.concatenate((cs,ss))
    v = np.concatenate((cv,np.ones(ss.size)))
    q = np.concatenate((np.linspace(0.,1.,112)[:-1],1.+np.array((0.,.04,.1,.18,.28,.4,.55,.75,1.))))
    SS, Q = np.meshgrid(s,q,indexing='ij')
    V = np.repeat(v[:,None],q.size,1)
    inside = np.maximum(SS,.1)
    ks, kz = np.array(cresta).T
    alto = np.interp(inside,ks,kz)+np.clip(np.interp(inside,ks,kz)/4.,0.,1.)*(.09*bd._fractal(inside*2.6,inside*0.+3.,5,4,.6)+.035*np.abs(bd._noise(inside*7.,inside*0.+1.,6)))
    fs, fw = np.array(falda).T
    west = np.interp(inside,fs,fw)
    pq, pz = np.array(perfil).T
    borde = Q+.05*bd._noise(inside*.6,Q*2.,7)*np.sin(pi*np.clip(Q,0.,1.))
    P = np.interp(np.clip(borde,0.,1.),pq,pz)
    este = np.clip(Q-1.,0.,1.)
    P = np.where(Q > 1.,np.interp(este,(0.,.04,.1,.28,.55,1.),(1.,.97,.9,.6,.25,-.06)),P)
    H = alto*P
    W = np.where(Q > 1.,este*2.4,(Q-1.)*west)
    grande = np.clip(alto/4.,.1,1.)
    media = np.sin(pi*np.clip(1.08*Q-.12,0.,1.))**.7*(Q < 1.)
    # Ribs and gullies run down the flank, beds of limestone break off in steps near the crest.
    fase = inside/.92+.35*W/(1.+.3*np.abs(W))+1.5*bd._noise(inside*.42,W*.36,39)+.5*bd._noise(inside*1.2,W*.9,40)
    rib = 1.-np.abs(2.*(fase-np.floor(fase))-1.)
    fuerte = np.clip(.5+1.3*bd._noise(inside*.6+2.,W*.4,41),.1,1.)
    H = H+.2*(rib**.8-.5)*fuerte*media*grande+.36*bd._fractal(inside*.6,W*.62,45,4,.56)*media*grande
    lecho = .4
    k = (H+.12*inside+.2*bd._fractal(inside*.5,W*.4,51,3))/lecho
    n, r = np.floor(k), k-np.floor(k)
    escarpe = np.clip((H/np.maximum(alto,.3)-.42)/.25,0.,1.)*np.clip(.55+1.5*bd._fractal(inside*.6+2.7*n,n*1.3,57,3),0.,1.)*(Q <= 1.)*np.clip(alto/3.,0.,1.)
    H = H+lecho*.7*escarpe*(np.clip((r-.5)*3.2,-.5,.5)-(r-.5))*np.clip((1.-Q)*9.,0.,1.)
    canto = lambda f1, f2, seed: .5-np.abs(bd._noise(inside*f1+.35*W,W*f2,seed))*1.4                       # sharp edges instead of soft bumps
    H = H+(.085*canto(3.1,2.6,71)+.045*canto(6.6,5.4,73))*media*np.clip(.35+.9*escarpe,0.,1.)
    Z = V*H
    # The face: buttresses, chimneys and beds that dip to the west.
    cara = np.clip((1.-V)*8.,0.,1.)*np.clip((V-.12)*7.,0.,1.)*np.clip(H/1.2,0.,1.)*(SS < .15)
    pilar = bd._fractal(W*1.15+.4,Z*.22,83,3)+.6*np.abs(bd._noise(W*2.7,Z*.5,85))
    capa = (Z+.55*W+.18*bd._fractal(W*.8,Z*.8,87,3))/.42
    m = capa-np.floor(capa)
    SS = SS-cara*(.42*pilar+.1*(m-.5)+.07*bd._fractal(W*3.1,Z*3.1,89,3))
    SS = np.where((V < 1.)&(SS < .15),.1+(SS-.1)*np.clip(H/2.4,.25,1.),SS)            # towards the sea the cliff turns into a slope
    X, D, Z = norte[0]+talla*(SS*rx-W*rd), norte[1]+talla*(SS*rd+W*rx), talla*Z
    # Light and shade of its hollows, then the colours.
    hueco = np.clip((bd._blur(Z,4)-Z)/.16,-1.,1.)
    gs, gw = np.gradient(Z,axis=0)/np.maximum(.02,np.abs(np.gradient(SS,axis=0))), np.gradient(Z,axis=1)/np.maximum(.01,np.abs(np.gradient(W,axis=1)))
    pendiente = np.hypot(gs,gw)
    mancha, fina = bd._fractal(inside*1.1,W*1.3,61,4), bd._fractal(inside*4.6,W*5.1,63,3,.6)
    # Noise on the scree can dip below the shoreline. Keep those vertices
    # in the cliff but use sea level for the fractional vegetation falloff.
    rel = np.maximum(H,0.)/np.maximum(alto,.3)
    monte = np.clip(2.42-1.72*rel**1.25+1.35*mancha+1.1*fina+.5*np.clip(hueco,0.,.6)-.34*np.clip(pendiente-1.15,0.,2.2),0.,1.)*(V > .98)
    monte = np.maximum(monte,np.clip((.27-V)/.1+.9*mancha,0.,1.)*(V < .5))                                  # the scree below the cliff
    llano = np.clip((inside-8.8)/.6,0.,1.)
    monte = monte*(1.-.62*llano)
    piedra = funde(tono('f1e7d4'),tono('b7a996'),np.clip(.42+.95*bd._fractal(inside*1.5+W*.6,Z*2.6,81,4)+.35*hueco,0.,1.))
    surco = np.clip(1.7*bd._fractal(W*3.4+SS*1.2,Z*.42,91,3)+.05,0.,1.)
    piedra = funde(piedra,tono('8e867e'),.62*surco*np.clip(cara+.55*escarpe,0.,1.))                           # dark streaks where the water runs
    piedra = funde(piedra,tono('d8a673'),.5*np.clip(1.8*bd._fractal(W*1.3+7.,Z*.9,93,3)-.12,0.,1.)*np.clip(cara+.4*escarpe,0.,1.))
    piedra = piedra*(1.-.4*np.clip(hueco,0.,1.)*np.clip(cara+escarpe,0.,1.))[...,None]
    monte = np.maximum(monte,np.clip((1.62-Z/talla+.7*mancha+.35*fina)/.4,0.,1.)*(V <= .98))
    verde = funde(tono('3a5636'),tono('6f7f43'),np.clip(.5+1.3*bd._noise(inside*2.1,W*2.3,87)+.4*fina,0.,1.))
    verde = funde(verde,tono('9a9a5c'),.55*llano)
    tinte = funde(piedra,verde,suave((monte-.22)/.46))
    tinte = tinte*(1.-.3*np.clip(hueco,0.,1.)[...,None]*(1.-cara)[...,None])
    pintado('Caliza',.92,((8.,8.,8.),.2),.035,niebla=(.1,.05),grietas=('Desnuda',(3.,3.,1.2),1.2))
    # The first rows belong to the foot of the cliff, so the outside of the sheet looks up and to the left.
    ob = tejido('Castle hill',X,D,Z,np.full(X.shape,True),'Caliza',dict(Tinte=tinte,Desnuda=np.clip(1.-1.6*monte,0.,1.)))
    penon.update(s=s,q=q,X=X,D=D,Z=Z,monte=monte)
    return ob


def en_penon(s, q):
    """The point of the flank at s metres south of the cliff and the share q of the way up from the shore."""
    i = float(np.interp(s,penon['s'][50:],np.arange(50,penon['s'].size)))
    j = float(np.interp(q,penon['q'],np.arange(penon['q'].size)))
    a, b = min(int(i),penon['s'].size-2), min(int(j),penon['q'].size-2)
    u, v = i-a, j-b
    return tuple(float((1.-u)*(1.-v)*g[a,b]+u*(1.-v)*g[a+1,b]+u*v*g[a+1,b+1]+(1.-u)*v*g[a,b+1]) for g in (penon['X'],penon['D'],penon['Z']))


# --- Small parts ----------------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    """A rectangle in the plane of a front, given by its middle."""
    f.face([(x-w*.5,d,z-h*.5),(x+w*.5,d,z-h*.5),(x+w*.5,d,z+h*.5),(x-w*.5,d,z+h*.5)],mat)


def plano(f, x, d, z, w, l, mat):
    f.face([(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisma(f, loop, z0, z1, mat, tapa=None):
    """An upright solid over an anticlockwise outline (x, d)."""
    for (a,b),(c,d) in zip(loop,loop[1:]+loop[:1]):
        f.face([(a,b,z0),(c,d,z0),(c,d,z1),(a,b,z1)],mat)
    f.face([(a,b,z1) for a,b in loop],tapa or mat)


def torno(f, levels, mat, n=8, fase=None, tapa=True, x=0., d=0.):
    """Stack regular polygons given as (height, radius)."""
    fase = pi/n if fase is None else fase
    ring = [(cos(fase+2*pi*i/n),sin(fase+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if tapa else []),mat)


def arco(f, x, z, w, h, mat, d=0., n=8, marco=None, borde=.05):
    """A round-arched opening. h is the height of the springing above the sill z."""
    def line(e):
        return [(x-w*.5-e,z-(e > 0.)*.02)]+[(x-(w*.5+e)*cos(pi*i/n),z+h+(w*.5+e)*sin(pi*i/n)) for i in range(n+1)]+[(x+w*.5+e,z-(e > 0.)*.02)]
    if marco:
        f.face([(u,d-.008,v) for u,v in reversed(line(borde))],marco)
    f.face([(u,d-.014,v) for u,v in reversed(line(0.))],mat)


def entre(a, b, t):
    return tuple(p+(q-p)*t for p,q in zip(a,b))


def nube(name, X, D, Z, normal, share, haze, tint=(.9,.89,.9), brillo=None):
    """A soft body of vapour on a grid: shaded by its normals, open where `share` is low."""
    suns = bd._suns()
    sun = [np.clip(.5+.62*(normal@np.array(suns[p])),.08,1.)**1.3 for p in ('evening','dawn','day')]
    mat = bd._painted(name,haze,.3,(4.,.04),'f0eef0')
    nt = mat.node_tree
    glow = next(n for n in nt.nodes if n.type == 'EMISSION' and n.inputs[0].is_linked)
    for frame,phase in moments:
        key(glow.inputs[1],'default_value',(brillo or dict(night=1.7,dusk=1.3,dawn=1.15,evening=1.1)).get(phase,1.),frame)
    end = nt.nodes['Material Output'].inputs['Surface']
    shown, clear, cover = (nt.nodes.new('ShaderNode'+k) for k in ('MixShader','BsdfTransparent','Attribute'))
    cover.attribute_name = 'Cover'
    nt.links.new(cover.outputs['Fac'],shown.inputs[0])
    nt.links.new(clear.outputs[0],shown.inputs[1])
    nt.links.new(end.links[0].from_socket,shown.inputs[2])
    nt.links.new(shown.outputs[0],end)
    n, m = X.shape
    world = np.stack((C*X+S*D,-S*X+C*D,Z),-1).reshape(-1,3)
    i, j = np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij')
    k = (i*m+j).ravel()
    ob = mesh(name,world.tolist(),np.stack((k,k+m,k+m+1,k+1),1).tolist(),mat,True)
    ones = np.ones(X.shape)
    for label,kind,slot,data in (
            ('Sunlight','FLOAT_COLOR','color',np.stack((*sun,ones),-1)),('Tint','FLOAT_COLOR','color',np.stack((*(t*ones for t in tint),ones),-1)),
            ('Openness','FLOAT','value',.8+.35*normal[...,2]),('Mist','FLOAT','value',haze*ones),('Cover','FLOAT','value',share)):
        ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    return ob


# --- Hulls and flags ---------------------------------------------------------------------------------

def casco(f, l, b, secciones, bandas, cubierta='Cubierta', *, lanza=.05, calado=.05, regala=None, n_regala=4):
    """A hull along x with its bow towards +x. secciones: (position, share of the half beam, height of the deck) in hull lengths,
    bandas: (share of the height, colour) from the waterline up. Returns the point of the skin at (position, share of the height, side)."""
    us, ks, hs = zip(*secciones)
    def piel(u, q, s, fuera=0.):
        k, h = float(np.interp(u,us,ks)), float(np.interp(u,us,hs))
        pie = .88-.5*max(0.,(u-.1)/.42)**1.3
        w = k*(pie+(1.-pie)*max(0.,q)**.8) if q >= 0. else .55*k*pie
        return float(u-lanza*max(0.,(u-.2)/.31)*(1.-max(0.,q)))*l, s*(b*.5*w+fuera), h*l*q if q >= 0. else -calado*l
    cortes = [-1.,0.]+[q for q,_ in bandas]
    tonos = [bandas[0][1]]+[m for _,m in bandas]
    for u0,u1 in zip(us,us[1:]):
        for s in (-1,1):
            for q0,q1,m in zip(cortes,cortes[1:],tonos):
                f.face([piel(u0,q0,s),piel(u1,q0,s),piel(u1,q1,s),piel(u0,q1,s)][::-s],m)
        f.face([piel(u0,1.,-1),piel(u1,1.,-1),piel(u1,1.,1),piel(u0,1.,1)],cubierta)
    f.face([piel(us[0],q,-1) for q in reversed(cortes)]+[piel(us[0],q,1) for q in cortes],bandas[-1][1])
    if regala:
        for s in (-1,1):
            f.line([piel(u,1.,s) for u in us],.008*l,regala,n=n_regala)
    return piel


def caseta(f, abajo, z0, arriba, z1, mat, tapa=None):
    """A deckhouse between two outlines, each given from aft to the bow as (x, half width)."""
    def loop(line):
        return [(x,-w) for x,w in line]+[(x,w) for x,w in reversed(line)]
    a, b = loop(abajo), loop(arriba)
    for i in range(len(a)):
        j = (i+1)%len(a)
        f.face([(*a[i],z0),(*a[j],z0),(*b[j],z1),(*b[i],z1)],mat)
    f.face([(*p,z1) for p in b],tapa or mat)


def cubierta_(f, x0, x1, w, z0, z1, mat, tapa=None, proa=0.):
    """A plain deck of a ship: a box whose front end may be cut to a blunt point."""
    loop = [(x0,w),(x1-proa,w),(x1,w*(.45 if proa else 1.))]
    caseta(f,loop,z0,loop,z1,mat,tapa)


def ventanas(f, x0, x1, w, z, alto_, n, mat='Ventanal', hueco=.62, fuera=.006):
    """A row of windows along both sides of a deck."""
    p = (x1-x0)/n
    for s in (-1,1):
        for i in range(n):
            x, q = x0+(i+.5)*p, .5*p*hueco
            f.face([(x-q,s*(w+fuera),z-.5*alto_),(x+q,s*(w+fuera),z-.5*alto_),(x+q,s*(w+fuera),z+.5*alto_),(x-q,s*(w+fuera),z+.5*alto_)][::-s],mat)


def bandera(name, x, d, z, w, rot=0.):
    """The flag of Spain. The yellow band is as wide as the two red ones."""
    tricolour(name,x,d,z,w,('c8322c','f2bf33','f2bf33','c8322c'),rot)


contenedores = ('Rojo','Azul','Naranja','Verde','Óxido','Granate','Gris claro','Blanco','Celeste','Azul marino','Óxido','Verde oscuro','Amarillo','Lona cruda')


# --- The bay --------------------------------------------------------------------------------------

def a_flote(u, top, rumbo, l, estela):
    """A ship at a place in the picture: (x, d, heading, length, strength of the wake)."""
    return (*punto(u,top),rumbo,l,estela)


flota = {
    'catamaran': a_flote(4.1,.604,-22.,7.2,1.5), 'ferry': a_flote(5.2,.545,174.,7.8,.8), 'pesquero': a_flote(-.8,.703,163.,6.4,.45), 'practico': a_flote(-5.,.634,152.,2.5,1.2), 'remolcador': a_flote(-8.6,.607,38.,3.1,.7),
    'granelero': a_flote(14.8,.507,28.,9.4,0.), 'petrolero': a_flote(19.2,.458,24.,8.,0.), 'mercante': a_flote(15.9,.4365,27.,4.4,0.),
    'vela 1': a_flote(7.4,.7,152.,2.8,.4), 'vela 2': a_flote(-7.6,.735,158.,3.,.4), 'vela 3': a_flote(17.4,.606,150.,2.6,.4), 'vela 4': a_flote(-17.2,.70,20.,2.7,.4), 'vela 5': a_flote(11.2,.482,155.,1.6,.2)}


# Position on the water, heading, length and phase of the leap. The foam and
# the animals share the same marks, even at a different camera aspect ratio.
manada = [(*punto(u,t),rumbo,l,h,cabeceo) for u,t,rumbo,l,h,cabeceo in (
    (-4.02,.795,197.,1.31,.044,-.06),(-1.38,.782,194.,1.77,.284,.126),
    (.36,.806,201.,1.22,.143,-.09),(2.26,.771,188.,1.37,-.042,.12))]


def material_del_mar():
    """Deep blue water with silky lanes, crests that break in the wind, foam and the path of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .026
    for slot,value in (('Roughness',.14),('Metallic',.26),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('07366b'), color('1364a6')
    out = ramp.outputs[0]
    def dato(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def calculo(op, *values):
        node = add('ShaderNodeMath')
        node.operation = op
        for socket,v in zip(node.inputs,values):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node
    for label,tone in (('Bajos','46b7b4'),('Brisa','559fcb')):
        mix = add('ShaderNodeMixRGB')
        link(dato(label),mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])
    def grano(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.7
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The sun sets on the left and rises on the right. Each has a path of its own.
    parts = []
    for label,share in (('Poniente',dict(evening=1.3,dusk=.16)),('Levante',dict(dawn=.85))):
        node = calculo('MULTIPLY',dato(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    link(calculo('MULTIPLY',calculo('ADD',*parts).outputs[0],grano((3.2,3.2,1.),.5,.68)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f5fbfa')
    def roto(out, gain, low, soft):
        """Foam closes where the field is high and breaks up into flecks where it is low."""
        whole, cut = calculo('MULTIPLY_ADD',dato('Espuma'),gain,out), add('ShaderNodeMapRange')
        cut.inputs['From Min'].default_value, cut.inputs['From Max'].default_value = low, low+soft
        link(whole.outputs[0],cut.inputs[0])
        return cut.outputs[0]
    encaje = calculo('SMOOTH_MIN',roto(grano((2.6,2.6,1.),.22,.62),1.45,1.1,.4),roto(grano((7.5,7.5,1.),.25,.5),1.6,.85,.4),.1)
    link(encaje.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def estelas(X, D):
    """White water behind and beside whatever is under way."""
    out, sube = np.zeros(X.shape), np.zeros(X.shape)
    for name,(x,d,rumbo,l,fuerza) in flota.items():
        if not fuerza:
            continue
        t, w = radians(rumbo), {'catamaran': .15, 'ferry': .09, 'pesquero': .15}.get(name,.14)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), np.abs((D-d)*cos(t)-(X-x)*sin(t))
        back, q = np.maximum(0.,-s-.36*l), .47*l-s
        arms = np.exp(-((v-.03*l-.27*q)/(.09+.05*np.maximum(0.,q)))**2)*np.exp(-np.maximum(0.,q)/(1.15*l))*(q > 0.)*(v > w*l)
        lado = w*l*(1.-np.clip((s/l-.1)/.42,0.,1.)**1.6)
        borde = np.exp(-(np.maximum(0.,v-lado)/.11)**2)*np.clip(q/.1,0.,1.)*(s > -.52*l)
        ancho = .05+.8*w*l+(.085 if name == 'catamaran' else .06)*back
        largo = (1.7 if name == 'catamaran' else 1.4)*l
        trail = np.exp(-(v/ancho)**2)*np.exp(-(back/largo)**1.4)*(s < -.4*l)
        if name == 'catamaran':                                             # two jets of white water that run into one
            trail = np.maximum(trail,1.2*np.exp(-((v-.6*w*l)/(.16+.05*back))**2)*np.exp(-back/(1.1*l))*(s < -.4*l))
        out = np.maximum(out,fuerza*np.maximum(np.maximum(.8*arms,.66*borde),trail))
        sube += .03*fuerza*arms
    for x,d,rumbo,l,h,_ in manada:
        t = radians(rumbo)
        back = -(X-x)*cos(t)-(D-d)*sin(t)-(.36 if h>.1 else .15)*l
        side = (D-d)*cos(t)-(X-x)*sin(t)
        wash = np.exp(-((np.abs(side)-.105*l-.34*back)/.124)**2-(back/(.78*l))**2)
        out = np.maximum(out,wash*(back>-.18))
    return out, sube


def bahia():
    """The sheet of water, from the ledges in front to the open horizon beyond Europa Point."""
    material_del_mar()
    filas = tramos((-68.,-20.,.3),(-20.,14.,.42),(14.,lejos,.62))
    n = 178
    D = np.broadcast_to(filas,(n,filas.size)).copy()
    X = np.linspace(-1.,1.,n)[:,None]*np.array([lens.reach(d)+4.5 for d in filas])
    suelo_, *_ = costa(X,D)
    cerca = D < -11.
    fondo = np.where(cerca,suelo_,-9.)
    Z = .017*np.sin(.8*X+3.1*D+.7*np.sin(.746*X+.681*D))+.011*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D))
    # The easterly blows from the right and a little from behind the scene: crests stand across it.
    viento = radians(200.)
    a, b = X*cos(viento)+D*sin(viento), D*cos(viento)-X*sin(viento)
    calles = bd._fractal(.09*X+.05*D,.26*D-.08*X,49,4)
    rizo = suave((bd._fractal(1.25*a,.62*b,47,3)-.47)/.15)*np.clip(.62+1.5*calles,.15,1.)
    abrigo = np.clip(1.-lejos_de(X,D,[en_muelle(-1.,2.),en_muelle(17.,2.)])/5.5,0.,1.)                     # still water behind the breakwater
    abrigo = np.maximum(abrigo,np.clip((-8.-X)/5.,0.,1.)*np.clip((D+10.)/10.,0.,1.))
    foam = .62*rizo*(1.-abrigo)*np.clip((44.-D)/34.,.25,1.)*np.clip((-.5-fondo)/1.2,0.,1.)
    estela, sube = estelas(X,D)
    foam = np.maximum(foam,estela)
    Z = Z*(1.-.7*abrigo)+sube
    lame = .05*bd._noise(X*1.3,D*1.3,51)
    foam = np.maximum(foam,1.15*np.exp(-((fondo+.05+lame)/.085)**2)*cerca)
    for k,(z0,share) in enumerate(((-.42,.7),(-.8,.45))):                    # low surf that comes in over the shallows
        cresta = np.clip(.45+1.5*bd._fractal(.23*X+k,.23*D,71+k,3),0.,1.)
        foam = np.maximum(foam,share*cresta*np.exp(-((fondo-z0-.25*bd._noise(X*.35,D*.35,75+k))/.075)**2)*cerca)
    for line,r in ((dique,.75),(ribera,.3),([penon_en(s) for s in np.linspace(.3,13.2,24)],.25)):
        foam = np.maximum(foam,.8*np.exp(-((lejos_de(X,D,line)-r-.1*np.sin(3.*X+2.*D))/.2)**2))
    k = np.array([lens.scale(d) for d in filas])
    vista = X*k
    fields = dict(Espuma=np.clip(foam,0.,1.5), Bajos=np.clip(.92*np.exp((fondo+.06)/.55),0.,.92)*cerca,
                  Brisa=np.clip(.06+.5*suave(.5+2.4*calles)*(.5+.5*np.clip((D+20.)/50.,0.,1.))+.16*np.clip((D-10.)/40.,0.,1.),0.,.7),
                  **{label: np.exp(-((vista-at)/(.62+.016*np.maximum(0.,lejos-D)))**2)*np.interp(D,(-50.,-30.,0.,26.),(0.,.35,.8,1.)) for label,at in (('Poniente',sunset),
                              ('Levante',sunrise))})
    tapado = (fondo > .3)|dentro(X,D,explanada_corta)|dentro(X,D,tierra_corta)|dentro(X,D,[penon_en(s,.35) for s in np.linspace(.6,12.6,16)]+[penon_en(s,1.) for s in np.linspace(12.6,.6,9)])|dentro(X,D,norte_)
    ob = tejido('Bahía de Algeciras',X,D,Z,~tapado,'Fjord',fields)
    return ob


def penon_en(s, q=.03):
    return en_penon(s,q)[:2]


# --- Across the bay -------------------------------------------------------------------------------

alto = linea+.0055                      # foot of the ranges behind the far shore


def oltre():
    """Water behind the horizon. It only shows when a tilt lifts the eye over the near sea."""
    d = 150.
    z = lens.at(0.,linea+.0008,d)[1]
    tree = surface('Mar abierto','000000',1.).node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value = 0.
    bs.inputs['Emission Strength'].default_value = 1.
    place, split, rise, mix = (tree.nodes.new('ShaderNode'+k) for k in ('NewGeometry','SeparateXYZ','MapRange','MixRGB'))
    rise.inputs['From Min'].default_value, rise.inputs['From Max'].default_value = z-2.7, z
    for out,into in ((place.outputs['Position'],split.inputs[0]),(split.outputs[2],rise.inputs[0]),(rise.outputs[0],mix.inputs[0]),(mix.outputs[0],bs.inputs['Emission Color'])):
        tree.links.new(out,into)
    tones = dict(dawn=('4a6d97','747f98'),day=('5f97c4','93b4c9'),evening=('4f7fae','8297ac'),dusk=('384c78','3a4a75'),night=('143a69','0d345f'))
    for frame,phase in moments:
        for slot,tone in zip((1,2),tones[phase]):
            key(mix.inputs[slot],'default_value',color(tone),frame)
    f = Frame('Valley • Mar abierto')
    (a,p), (b,q), (c,r), (e,s) = [lens.at(u,top,d) for u,top in ((-40.,linea+.0008),(40.,linea+.0008),(40.,.62),(-40.,.62))]
    f.face([(e,d,s),(c,d,r),(b,d,q),(a,d,p)],'Mar abierto')


def pueblo(name, rng, sierra, haze, casas, k, torre=None):
    """White houses in steps on a painted hill. casas: (u, how far down the slope 0-1)."""
    f = Frame('Valley • '+name)
    muros = [bd._matter(t,haze,.08) for t in ('f7f1e6','fbf7ee','f1e4d0')]
    tejados = [bd._matter(t,haze,.08) for t in ('b9785a','c98c6c','a86b50')]
    hueco = bd._matter('5a5560',haze,.08)
    for u,t in sorted(casas,key=lambda p: p[1]):
        x, d, z = sierra.slope(u,t)
        w, l, h = (k*rng.uniform(*q) for q in ((.8,1.5),(.8,1.1),(.55,1.05)))
        g = f.child(x,d-.3,z,rng.uniform(-24.,24.))
        g.box(0.,0.,.5*h-.2*k,w,l,h+.4*k,rng.choice(muros))
        r = rng.choice(tejados)
        if rng.random() < .7:
            for s in (-1,1):
                g.face([(-w*.54,s*l*.56,h),(w*.54,s*l*.56,h),(w*.54,0.,h+.3*l),(-w*.54,0.,h+.3*l)][::-s],r)
            for s in (-1,1):
                g.face([(s*w*.5,-l*.5*s,h),(s*w*.5,l*.5*s,h),(s*w*.5,0.,h+.28*l)],muros[0])
        for i in range(rng.choice((1,2,3))):
            g.box(w*rng.uniform(-.36,.36),-l*.5,h*rng.uniform(.4,.7),.1*k,.03*k,.17*k,hueco)
    if torre:
        u, t, h = torre
        x, d, z = sierra.slope(u,t)
        g = f.child(x,d-.5,z,20.)
        g.box(0.,0.,.5*h,.3*h,.3*h,h+.1,muros[0])
        torno(g,[(h,.23*h),(1.32*h,.02*h)],tejados[0],4)
        g.box(0.,-.16*h,.8*h,.1*h,.02,.17*h,hueco)
    return f


def cabo(name, sierra, u0, largo=0.):
    """The range runs out into the sea and nothing of it stays beyond u0. With `largo` its foot rises there to a low
    cape. Without, it goes on falling behind the horizon, so a tilt over the near sea shows no end that hangs in the air."""
    mesh_ = bpy.data.objects['Valley • '+name].data
    n = len(mesh_.vertices)//len(sierra.us)
    w = np.empty(3*len(mesh_.vertices))
    mesh_.vertices.foreach_get('co',w)
    w = w.reshape(-1,n,3)
    U, D = np.array(sierra.us)[:,None], S*w[...,0]+C*w[...,1]
    a, b = D-lens.d, w[...,2]-lens.z
    v = (a*lens.s+b*lens.c)*focus/(a*lens.c-b*lens.s)
    if largo:
        top = v.max(1,keepdims=True)
        v = top+(v-top)*np.clip((u0-U)/largo,0.,1.)**.8
    else:
        v = np.where(U > 9.,np.minimum(v,v[:,:1]),v)
    b = a*(v*lens.c-focus*lens.s)/(focus*lens.c+v*lens.s)
    X = lens.x+U*(a*lens.c-b*lens.s)/focus
    mesh_.vertices.foreach_set('co',np.stack((C*X+S*D,-S*X+C*D,lens.z+b),-1).ravel())
    bm = bmesh.new()
    bm.from_mesh(mesh_)
    bmesh.ops.delete(bm,geom=[p for p in bm.verts if sierra.us[p.index//n] > u0],context='VERTS')
    bm.to_mesh(mesh_)
    bm.free()


def aerogeneradores(rng, sierra, haze, sitios):
    """White wind turbines along a ridge, all turned into the east wind."""
    f = Frame('Valley • Aerogeneradores')
    blanco, sombra_ = bd._matter('f6f4f0',haze,.05,shade=.94), bd._matter('dcdcdc',haze,.05,shade=.94)
    for u,h in sitios:
        x, d, z = sierra.crest(u)
        g = f.child(x,d-.2,z-.12*h,rng.uniform(20.,44.))
        g.tube((0.,0.,0.),(0.,0.,1.12*h),.026*h,sombra_,.014*h,n=5)
        g.box(0.,.02*h,1.135*h,.04*h,.12*h,.04*h,blanco)
        a0 = rng.uniform(0.,2.)
        for i in range(3):
            a = a0+2*pi*i/3
            r = .56*h
            p, q = (cos(a),sin(a)), (-sin(a),cos(a))
            at = lambda t, w: (r*t*p[0]+w*h*q[0],-.055*h,1.135*h+r*t*p[1]+w*h*q[1])
            for s in (-1,1):
                g.face([at(0.,-.012),at(.22,-.028),at(1.,-.006),at(1.,.006),at(.22,.014),at(0.,.012)][::s],blanco)
        g.lump(0.,-.055*h,1.135*h,.022*h,.03*h,.022*h,blanco,n=5,bands=2)


def horizonte(rng):
    """Five ranges, each paler than the one before it. All of them end where the open sea begins on the right."""
    cero = lambda u: 1.6*min(1.,max(0.,(9.-u)/4.))
    ronda = bd.mountains('Serranía de Ronda',[(-31.,2.5),(-27.4,2.9),(-24.4,2.55),(-21.6,3.05),(-19.2,2.7),(-16.6,3.3),(-14.4,2.85),(-12.2,3.15),(-10.4,2.75),(-8.6,3.2),
                (-7.2,2.8),(-5.5,3.05),(-4.1,2.65),(-2.6,3.),(-1.2,2.55),(.4,2.5),(2.4,2.),(5.,1.6),(8.,1.1),(10.4,.7),(12.4,.2),(13.4,-.3),(15.,-1.2),(17.2,-2.6),(31.,-4.)],
                 236.,alto,haze=.64,sky=.3,rugged=1.05,rock=('8f8aa6','5f5a80'),cover=('76789a','8a8aa6'),treeline=.2,seed=5,detail=.8,skirt=cero)
    bermeja = bd.mountains('Sierra Bermeja',[(-31.,2.1),(-26.,2.4),(-22.8,2.05),(-20.,2.45),(-17.8,2.),(-15.,2.3),(-12.8,1.95),(-9.9,2.5),(-7.8,2.05),(-6.2,2.3),(-4.6,1.95),
                (-3.1,2.1),(-1.3,2.3),(.8,1.8),(3.2,1.4),(6.,1.1),(9.,.75),(11.6,.3),(13.,-.2),(14.6,-1.1),(16.6,-2.4),(31.,-4.)],
                 205.,alto,haze=.47,sky=.18,rugged=.9,rock=('80657a','514162'),cover=('565f78','6a7080'),treeline=.4,seed=12,detail=.85,skirt=cero)
    caliza = bd.mountains('Sierra Crestellina',[(-31.,1.5),(-28.,1.85),(-25.,1.55),(-22.,1.9),(-19.6,1.6),(-17.4,1.75),(-14.8,1.45),(-12.2,1.8),(-9.8,1.55),(-7.4,1.8),
                (-6.,1.4),(-4.2,1.66),(-2.4,1.3),(-.4,1.6),(1.6,1.2),(4.4,.95),(7.6,.7),(10.2,.4),(12.,.05),(13.2,-.4),(14.6,-1.2),(16.,-2.2),(31.,-4.)],
                 172.,alto,haze=.31,sky=.08,rugged=1.2,rock=('b9adab','6f667c'),cover=('4f6160','68785f'),treeline=.6,seed=21,detail=.95,skirt=cero)
    alcornoques = bd.hills('Los Alcornocales',[(-31.,1.3),(-27.6,1.1),(-24.6,1.35),(-21.,1.1),(-17.8,1.3),(-15.,1.05),(-12.4,1.2),(-9.6,1.),(-7.,1.18),(-4.6,.92),(-2.2,1.08),
                (.2,.86),(2.6,.82),(5.6,.6),(8.6,.5),(11.,.22),(12.6,-.1),(14.,-.5),(31.,-1.)],
                          140.,alto,haze=.19,woods=('2f4c38','5f7646'),canopy=.12,seed=31,detail=.9,skirt=cero,lights=(40,-21.,6.))
    lomas = bd.hills('San Roque',[(-31.,.7),(-26.,.62),(-22.,.76),(-18.,.5),(-14.,.6),(-10.6,.42),(-7.,.5),(-4.2,.36),(-2.4,.5),(-1.,.9),(.2,1.02),(1.4,.82),(2.8,.42),
                (5.,.36),(8.,.26),(10.4,.05),(12.,-.3),(31.,-.9)],
                    110.,alto,haze=.1,woods=('56703f','a3a05e'),canopy=.08,seed=43,detail=.9,skirt=cero,lights=(50,-21.,-3.))
    for name,sierra,u in (('Serranía de Ronda',ronda,17.2),('Sierra Bermeja',bermeja,16.6),('Sierra Crestellina',caliza,16.)):
        cabo(name,sierra,u)
    cabo('Los Alcornocales',alcornoques,12.2,4.)
    cabo('San Roque',lomas,10.7,4.)
    # The wind farm on the cork-oak hills, two loose lines of it.
    sitios = [(u+rng.uniform(-.12,.12),rng.uniform(1.15,1.5)) for u in np.linspace(-21.6,-9.4,17)]+[(u+rng.uniform(-.1,.1),rng.uniform(1.1,1.35)) for u in np.linspace(-6.,3.6,14)]
    aerogeneradores(rng,alcornoques,.24,sitios)
    # San Roque, white on its hill, and a village on the rocks far behind it.
    pueblo('San Roque • casas',rng,lomas,.14,[(rng.gauss(.15,.62),min(.6,abs(rng.gauss(.12,.17)))) for _ in range(74)],.72,(.25,.02,1.35))
    pueblo('Pueblo blanco',rng,caliza,.36,[(rng.gauss(-9.1,.42),abs(rng.gauss(0.,.07))) for _ in range(34)],.85,(-9.35,.0,1.7))
    oltre()


def bandera_de_nubes(rng):
    """The small cloud that the east wind hangs on the crest."""
    T, W = np.meshgrid(np.linspace(0.,1.,130),np.linspace(-1.,1.,40),indexing='ij')
    i = np.argmin(np.abs(penon['s']-3.6))
    j = np.argmin(np.abs(penon['q']-1.))
    x, d, z = penon['X'][i,j], penon['D'][i,j]-.25, penon['Z'][i,j]
    # It clings to the ridge and thins out downwind, to the left.
    along = 2.6-7.6*T
    half = .16+.44*np.sin(pi*np.clip(T,0.,1.)**.7)**.8
    X = x+along*.93
    Z = z+.2+.34*T**1.2+.1*np.sin(5.*T)+W*half
    D = np.full(X.shape,d)+along*.26
    billow = lambda a, b: bd._fractal(1.5*a+3.,2.6*b,5,5,.56)
    puffs = billow(X,Z)
    a, c = (billow(X+.05,Z)-puffs)*3., (billow(X,Z+.05)-puffs)*3.
    normal = np.stack((-a,np.sqrt(np.maximum(0.,1.-W*W))+.3,.75*W-c),-1)
    normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
    share = np.clip((1.-np.abs(W)**1.6)*(1.25-.85*T)+1.25*puffs-.42,0.,1.)
    share = share*share*(3.-2.*share)*np.clip(T/.14,0.,1.)*(1.-T**2.2)*.9
    nube('Nube de levante • steam',X,D,Z,normal,share,.16)


# --- The far shore ---------------------------------------------------------------------------------

def lado(s, fuera):
    """The point `fuera` out from the western shore of the Rock, s along it. Before 0 it lies north of the cliff."""
    x, d = penon_en(max(s,.2),0.)
    q = talla*min(0.,s-.2)
    return x+q*rx+talla*fuera*rd, d+q*rd-talla*fuera*rx


pista_ = (1.1,25.6), (-2.,35.6)         # the runway, from its end in the bay


def en_pista(x, d):
    (a,b), (p,q) = pista_
    t = ((x-a)*(p-a)+(d-b)*(q-b))/((p-a)**2+(q-b)**2)
    return -.1 < t < 1.1 and hypot(x-a-t*(p-a),d-b-t*(q-b)) < 1.05


def orilla_norte(rng):
    """Beach, scrub and works on the north side of the bay, and the sandy neck that ties the Rock to the land."""
    pintado('Vega',.92,((2.,2.,2.),.16),.02,niebla=(.12,.05))
    x, d = np.arange(-46.,4.4,.34), np.concatenate((np.arange(28.6,46.,.3),np.arange(46.,54.5,.6)))
    X, D = np.meshgrid(x,d,indexing='ij')
    dentro_ = dentro(X,D,norte_)
    lejos_ = np.where(dentro_,1.,-1.)*lejos_de(X,D,ribera)
    Z = np.clip(.16*lejos_,-.4,.16)+.3*suave((lejos_-1.6)/5.)*np.clip(.8+bd._fractal(X*.3,D*.3,5,3),0.,1.6)*suave((D-41.)/3.)
    arena = np.clip(1.-lejos_/.95+.4*bd._noise(X*.8,D*.8,3),0.,1.)
    campo_ = funde(tono('8c9559'),tono('c2a86c'),np.clip(.5+1.4*bd._fractal(X*.5,D*1.1,9,3),0.,1.))
    tinte = funde(campo_,tono('ead2a2'),arena)
    tinte = funde(tinte,tono('b7ada0'),np.clip((42.-D)/2.,0.,1.)*(1.-arena))
    tejido('Bank',X,D,Z,(lejos_ > -.4)&(D < 52.)&~((X > -46.)&(X < -44.)&(D < 40.)),'Vega',dict(Tinte=tinte))


def suelo_norte(x, d):
    a = np.array([[x]]), np.array([[d]])
    e = float(lejos_de(*a,ribera)[0,0])*(1. if dentro(*a,norte_)[0,0] else -1.)
    t = min(1.,max(0.,(e-1.6)/5.))
    return min(.16,.16*e)+.3*t*t*(3.-2.*t)*min(1.6,max(0.,.8+float(bd._fractal(np.array([x*.3]),np.array([d*.3]),5,3)[0])))*float(suave((d-41.)/3.))


def refineria(rng):
    """Tanks, columns and slim chimneys of the refinery between the port and the Rock."""
    f = Frame('Refinería')
    m = lambda t, s=.86: bd._matter(t,.13,.05,shade=s,grain=2.6)
    crema, blanco, gris, acero, rojo, hierro = m('efe6d4'), m('f7f3ea'), m('b4b4b4'), m('cfd3d6'), m('c8503a'), m('77777c')
    luz = bd._spark('ffc37c',4.6,.1)
    def en(u, top):
        x, d = punto(u,top,.2)
        return x, d, suelo_norte(x,d)
    for u,top,r,h in ((-5.4,.4398,.52,.56),(-4.2,.4375,.55,.6),(-3.2,.4402,.42,.52),(-2.5,.4372,.5,.58),(-1.7,.4405,.4,.5),(-1.1,.4378,.46,.62),(-6.6,.4372,.5,.6),
                (-7.8,.4395,.46,.56),(-.9,.4462,.5,.66),(-.12,.444,.46,.62),(-.5,.4412,.44,.66),(.2,.4408,.4,.6)):
        g = f.child(*en(u,top))
        t = rng.choice((crema,blanco,blanco))
        torno(g,[(-.2,r),(h,r),(h+.08,.05)],t,18)
        torno(g,[(h-.05,r*1.02),(h,r*1.02)],hierro,18,tapa=False)
        g.tube((r*.75,-r*.7,0.),(r*.2,-r*1.02,h),.018,hierro,n=3)
    for u,top,h,r in ((-4.75,.4362,2.45,.09),(-2.05,.4365,2.75,.1),(-1.5,.4358,2.2,.085),(-6.,.436,1.9,.085),(.25,.4366,2.05,.08)):
        g = f.child(*en(u,top))
        for i in range(8):
            g.tube((0.,0.,h*i/8-.15*(i == 0)),(0.,0.,h*(i+1)/8),r*(1.35-.055*i),rojo if i in (5,7) else blanco,r*(1.35-.055*(i+1)),n=8)
        g.lump(0.,-.1,h*1.01,.05,.05,.05,bd._spark('ff3a22',7.,.1),n=5,bands=2)
    for u,top,h,r in ((-3.7,.4385,1.3,.12),(-3.45,.438,1.65,.1),(-2.85,.4388,1.15,.13),(-2.25,.4392,1.45,.1),(-1.35,.4386,1.2,.12),(-.75,.4385,1.5,.1),(-5.05,.4388,1.2,.1),
                (-.62,.4448,1.25,.12),(.42,.4425,1.05,.11)):
        g = f.child(*en(u,top))
        torno(g,[(-.1,r),(h*.55,r),(h*.58,r*.7),(h,r*.7),(h*1.05,r*.2)],rng.choice((acero,gris,blanco)),9)
        for q in (.3,.52,.8):
            torno(g,[(h*q,r*1.5),(h*q+.03,r*1.5)],hierro,8)
        g.lump(0.,-r*1.4,h*.82,.045,.045,.045,luz,n=5,bands=2)
    for u0,u1,top in ((-5.6,-.2,.4412),(-3.9,-1.2,.4395)):
        a, b = en(u0,top), en(u1,top)
        n = round((b[0]-a[0])/.5)
        for z in (.26,.36):
            f.tube((a[0],a[1],a[2]+z),(b[0],b[1],b[2]+z),.035,gris,n=4)
        for i in range(n+1):
            p = entre(a,b,i/n)
            f.box(p[0],p[1],p[2]+.15,.04,.1,.4,hierro)
            if i%3 == 0:
                f.lump(p[0],p[1]-.08,p[2]+.42,.04,.04,.04,luz,n=5,bands=2)
    for u,top,w,h in ((-3.05,.4405,.9,.4),(-.95,.4409,.8,.36),(-4.6,.4407,1.,.38),(-6.9,.4404,1.2,.42)):
        g = f.child(*en(u,top),rng.uniform(-14.,14.))
        g.box(0.,0.,.5*h-.1,w,.5,h+.2,rng.choice((crema,gris,m('8fb0c6'))))
    x, d, z = en(-2.05,.4365)
    for u,top in ((-4.4,.4392),(-2.4,.4395),(-.9,.439)):
        a, b, c = en(u,top)
        lamp('Refinería • luz',xyz(a,b-.7,c+1.1),20.,.4,'ffca8c')
    bd.plume('Refinería',x,d,z+2.74,1.5,mouth=.1,lean=-1.5,wide=.13,haze=.24,seed=4,paint=False)


def pueblos_de_la_orilla(rng):
    """Low white houses and blocks along the far shore: Palmones behind the cranes, La Línea on the neck of sand."""
    f = Frame('Orilla norte • casas')
    muros = [bd.facade(t,.24,.27,haze=.12,sky=.05,lit=.34,glass=('45525c','93a4ac')) for t in ('fbf5ea','f4e6cf','eccfae','f7ead8','e8d9c4')]
    lisos = [bd._matter(t,.12,.05,shade=.9) for t in ('fbf5ea','f4e6cf','eccfae')]
    teja_ = [bd._matter(t,.12,.05) for t in ('b9714f','c88460')]
    casas = []
    for _ in range(420):
        u = rng.choice((rng.uniform(-23.,-7.5),rng.uniform(-23.,-7.5),rng.uniform(-3.8,.8)))
        top = rng.uniform(.4345,.4462) if u < -4. else rng.uniform(.436,.474)
        x, d = punto(u,top,.2)
        if x > norte[0]-2.6+.3*max(0.,d-37.) or en_pista(x,d) or float(lejos_de(np.array([[x]]),np.array([[d]]),ribera)[0,0]) < .7 or not dentro(np.array([[x]]),np.array([[d]]),norte_)[0,0]:
            continue
        if any(hypot((x-a)*1.,(d-b)*.8) < .75 for a,b in casas):
            continue
        libre = -4. < u < .45                                                  # low roofs only in front of the tanks
        if libre and top < .456:
            continue
        casas.append((x,d))
        alto_ = not libre and rng.random() < (.55 if u > -4. else .12)
        w, l, h = rng.uniform(.5,.95), rng.uniform(.45,.7), .27*rng.choice((4,5,6) if alto_ else (1,2,2,3))+.06
        g = f.child(x,d,suelo_norte(x,d),rng.uniform(-22.,22.))
        for s in range(4):
            a = [(-w*.5,-l*.5),(w*.5,-l*.5),(w*.5,l*.5),(-w*.5,l*.5)]
            (p,q), (e,r) = a[s], a[(s+1)%4]
            g.face([(p,q,-.2),(e,r,-.2),(e,r,h),(p,q,h)],muros[(len(casas)+(s%2))%5] if s in (0,1,3) else lisos[0])
        if alto_ or rng.random() < .45:
            plano(g,0.,0.,h,w,l,lisos[1])
            g.box(.1*w,.1*l,h+.05,.24,.2,.12,lisos[0])
        else:
            r = rng.choice(teja_)
            for s in (-1,1):
                g.face([(-w*.54,s*l*.56,h-.01),(w*.54,s*l*.56,h-.01),(w*.54,0.,h+.24*l),(-w*.54,0.,h+.24*l)][::-s],r)
                g.face([(s*w*.5,-l*.5*s,h),(s*w*.5,l*.5*s,h),(s*w*.5,0.,h+.22*l)],lisos[0])
    for u,top in ((-19.,.4415),(-12.5,.4415),(-1.8,.452),(-.6,.466)):
        x, d = punto(u,top,.2)
        lamp('Orilla norte • luz',xyz(x,d-.4,suelo_norte(x,d)+1.3),22.,.4,'ffb469')
    copas = f.child(name='Crown clusters • orilla norte')
    verdes = [bd._matter(t,.12,.05,shade=.6,grain=4.) for t in ('46603a','5d7545','7d8c50')]
    for _ in range(150):
        u = rng.uniform(-23.,1.)
        x, d = punto(u,rng.uniform(.434,.4475),.2)
        if x > norte[0]-2.6+.3*max(0.,d-37.) or en_pista(x,d) or any(hypot(x-a,d-b) < .5 for a,b in casas) or float(lejos_de(np.array([[x]]),np.array([[d]]),ribera)[0,0]) < .8 or suelo_norte(x,d) < .1:
            continue
        r = rng.uniform(.14,.3)
        copas.lump(x,d,suelo_norte(x,d)+.8*r,r,r,.8*r,rng.choice(verdes),rng,n=6,bands=3)


# --- Gibraltar -----------------------------------------------------------------------------------------

def gibraltar(rng):
    """The town on the lower slope, blocks and moles in front of it, the castle, the runway and the lighthouse of Europa Point."""
    aire = .09
    muros = [bd.facade(t,.13,.145,haze=aire,sky=.05,lit=.36,glass=('3f4c58','8b9ca8')) for t in ('fbf4e8','f6e2c2','f0c8a8','f4d9da','dfe6ea','f3e2a8','fbf6ee')]
    lisos = [bd._matter(t,aire,.05,shade=.9) for t in ('fbf4e8','f6e2c2','f0c8a8','e9e6df')]
    tejas_ = [bd._matter(t,aire,.05) for t in ('b8694a','c67d5a','a85f45','d0cbc2')]
    piedra, hormigon = bd._matter('cdb48e',aire,.05,grain=4.), bd._matter('bcb6ab',aire,.05,shade=.86)
    luz = bd._spark('ffc37c',4.8,.06)
    f = Frame('Gibraltar • casas')
    puestas, faroles = [], []
    def casa_(x, d, z, w, l, h, giro, plana):
        g = f.child(x,d,z,giro)
        a = [(-w*.5,-l*.5),(w*.5,-l*.5),(w*.5,l*.5),(-w*.5,l*.5)]
        m = rng.choice(muros)
        for s in (0,1,3):
            (p,q), (e,r) = a[s], a[(s+1)%4]
            g.face([(p,q,-.5),(e,r,-.5),(e,r,h),(p,q,h)],m)
        if plana:
            plano(g,0.,0.,h,w,l,lisos[3])
            g.box(-.15*w,.1*l,h+.03,.12,.12,.08,lisos[0])
            return
        r, b = rng.choice(tejas_[:3]), min(.46*w,.42*l)
        ring = [(u*1.08,v*1.1,h-.015) for u,v in a]
        p, q = (-w*.5+b,0.,h+.26*l), (w*.5-b,0.,h+.26*l)
        for face in ([ring[0],ring[1],q,p],[ring[2],ring[3],p,q],[ring[1],ring[2],q],[ring[3],ring[0],p]):
            g.face(face,r)
    for _ in range(2600):
        s = rng.uniform(.6,9.4) if rng.random() < .7 else rng.uniform(.6,5.)
        q = rng.triangular(.012,.4 if s < 5.4 else .25,.04)
        x, d, z = en_penon(s,q)
        w = rng.uniform(.24,.5)
        if any(abs(x-a) < .5*(w+e)+.03 and abs(d-b) < .3 for a,b,e in puestas):
            continue
        puestas.append((x,d,w))
        casa_(x,d,z,w,rng.uniform(.22,.3),.145*rng.choice((2,2,3,3,4))+.03,degrees(giro_penon)+rng.uniform(-9.,9.),rng.random() < .3)
        if rng.random() < .16:
            faroles.append((x+.5*w,d-.2,z+.14))
    # Level ground won from the bay, with blocks of flats and the harbour in front.
    llano = [lado(.4,-.6),lado(.5,.95),lado(2.4,1.3),lado(5.4,1.25),lado(7.2,.75),lado(7.9,-.5)]
    p = Frame('Gibraltar • puerto')
    prisma(p,llano,-.5,.24,hormigon,bd._matter('b9b0a2',aire,.05,pools=.6))
    for s,fuera,w,h in ((.95,.72,.5,6),(1.35,.4,.62,5),(1.75,.82,.42,9),(2.2,.5,.7,6),(2.65,.86,.46,8),(3.05,.52,.64,5),(3.45,.8,.4,11),(3.9,.5,.72,6),(4.35,.82,.44,9),
                (4.8,.5,.6,6),(5.2,.74,.44,8),(5.65,.46,.66,5),(6.1,.42,.5,6),(6.55,.34,.5,4),(7.,.3,.42,5)):
        x, d = lado(s,fuera)
        casa_(x,d,.24,w,.34,.145*h+.03,degrees(giro_penon)+rng.uniform(-5.,5.),True)
        faroles.append((x+.6*w,d-.24,.42))
    def muelle_(a, b, w, z):
        t = atan2(b[1]-a[1],b[0]-a[0])
        g = p.child(*entre(a,b,.5),0.,degrees(t))
        g.box(0.,0.,.5*z-.25,hypot(b[0]-a[0],b[1]-a[1]),w,z+.5,hormigon)
        return g
    muelle_(lado(.9,.8),lado(.7,2.7),.34,.3)
    muelle_(lado(.72,2.55),lado(2.1,2.75),.3,.32)
    muelle_(lado(2.7,2.8),lado(4.6,2.75),.3,.32)
    muelle_(lado(6.9,.6),lado(6.5,2.6),.34,.3)
    muelle_(lado(6.6,2.45),lado(5.3,2.75),.3,.32)
    for s in (2.1,2.72,4.6,5.3):
        x, d = lado(s,2.76)
        torno(p.child(x,d,.3),[(0.,.09),(.42,.06),(.44,.1),(.47,.1),(.48,.05),(.6,.05),(.66,.01)],lisos[0],8)
        p.lump(x,d-.05,.86,.05,.05,.05,luz,n=5,bands=2)
    for i in range(24):                                                                             # masts in the marina
        x, d = lado(1.12+.44*(i%3)+rng.uniform(-.03,.03),1.25+.155*(i//3))
        g = p.child(x,d,0.,rng.uniform(-20.,20.))
        g.box(0.,0.,.05,.36,.12,.1,lisos[0])
        g.tube((.03,0.,.05),(.03,0.,rng.uniform(.42,.62)),.009,lisos[3],n=3)
    # The runway crosses the sandy neck and runs out into the bay.
    pista = Frame('Gibraltar • pista')
    a, b = pista_
    t = atan2(b[1]-a[1],b[0]-a[0])
    g = pista.child(*a,0.,degrees(t))
    largo_ = hypot(b[0]-a[0],b[1]-a[1])
    g.box(.5*largo_,0.,-.12,largo_,1.15,.6,hormigon)
    plano(g,.5*largo_,0.,.186,largo_-.2,.72,bd._matter('85837f',aire,.05,shade=.92))
    for i in range(14):
        plano(g,.5+i*.62,0.,.192,.3,.045,lisos[0])
    v = pista.child(*entre(a,b,.34),.19,degrees(t)+180.)
    v.tube((-.42,0.,.14),(.4,0.,.14),.07,lisos[0],n=8)                                            # a plain white aeroplane
    v.tube((.4,0.,.14),(.52,0.,.12),.07,lisos[0],.02,n=8)
    v.tube((-.42,0.,.14),(-.62,0.,.2),.07,lisos[0],.02,n=8)
    for s in (-1,1):
        v.face([(.1,s*.06,.12),(-.06,s*.06,.12),(-.2,s*.52,.15),(-.12,s*.52,.15)][::s],lisos[0])
        v.tube((.06,s*.22,.09),(-.08,s*.22,.09),.032,lisos[3],n=6)
        v.face([(-.5,s*.03,.2),(-.6,s*.03,.2),(-.66,s*.2,.22),(-.6,s*.2,.22)][::s],lisos[0])
    v.face([(-.46,.0,.18),(-.6,.0,.18),(-.68,.0,.4),(-.6,.0,.4)],'Azul')
    v.face([(-.46,.0,.18),(-.6,.0,.4),(-.68,.0,.4),(-.6,.0,.18)],'Azul')
    # The keep of the Moorish castle on the north-west shoulder.
    x, d, z = en_penon(.75,.42)
    g = Frame('Gibraltar • castillo',x,d,z,degrees(giro_penon)-8.)
    g.box(0.,0.,.16,.4,.4,.92,piedra)
    for i in range(5):
        for e in (-1,1):
            g.box(-.17+.085*i,e*.18,.65,.045,.04,.07,piedra)
    g.box(-.34,.06,.02,.3,.24,.5,piedra)
    x2, d2, z2 = en_penon(.55,.2)
    muralla = Frame('Gibraltar • castillo')
    for i in range(7):
        a, b = entre((x-.3,d-.2,z+.1),(x2,d2,z2+.12),i/7), entre((x-.3,d-.2,z+.1),(x2,d2,z2+.12),(i+1)/7)
        muralla.face([(a[0],a[1],a[2]-.4),(b[0],b[1],b[2]-.4),b,a],piedra)
    # Europa Point: a white tower with one red band.
    x, d, z = en_penon(12.4,.55)
    g = Frame('Punta Europa',x,d,z)
    torno(g,[(-.3,.13),(.46,.11)],lisos[0],10)
    torno(g,[(.46,.11),(.76,.1)],bd._matter('c8402f',aire,.05),10)
    torno(g,[(.76,.1),(1.1,.09),(1.12,.14),(1.15,.14)],lisos[0],10)
    torno(g,[(1.15,.075),(1.33,.075)],bd._spark('fff0c0',9.,.03),8)
    torno(g,[(1.33,.1),(1.44,.02)],lisos[3],8)
    for i in range(7):
        x, d, z = en_penon(11.2+.3*i,.5+.12*(i%3))
        casa_(x,d,z,.34,.26,.2,degrees(giro_penon),i%2 == 0)
    q = Frame('Gibraltar • faroles')
    for x,d,z in faroles:
        q.lump(x,d,z,.034,.034,.034,luz,n=5,bands=2)
    copas = f.child(name='Crown clusters • Gibraltar')
    verdes = [bd._matter(t,aire,.05,shade=.6,grain=4.) for t in ('3f5a38','56703f','78884c')]
    for _ in range(330):
        s, q_ = rng.uniform(.8,9.8), rng.uniform(.01,.34)
        x, d, z = en_penon(s,q_)
        if any(abs(x-a) < .5*w and abs(d-b) < .18 for a,b,w in puestas):
            continue
        r = rng.uniform(.07,.16)
        copas.lump(x,d,z+.7*r,r,r,.8*r,rng.choice(verdes),rng,n=6,bands=3)
    for s,q in ((1.3,.08),(2.5,.16),(3.6,.08),(4.8,.16),(6.,.08),(7.6,.06)):
        x, d, z = en_penon(s,q)
        lamp('Gibraltar • luz',xyz(x,d-.6,z+1.),26.,.5,'ffb469')
    # The northern cliff stands in floodlight at night.
    for x,d,z,a in ((-1.4,33.2,.8,(1.,36.,3.6)),(-2.6,36.4,.8,(.6,37.6,4.))):
        lamp('Gibraltar • acantilado',xyz(x,d,z),90.,.6,'ffe3b8',xyz(*a))


# --- The container port -----------------------------------------------------------------------------

nivel = .45                             # height of every quay and street by the water
giro_grua = degrees(q_muelle)-90.       # local x of a crane points out over the water


def grua(s, rng, pluma=80., k=1., trabaja=False):
    """A gantry crane on rails along the quay, blue with a white engine house. pluma is the angle of the boom."""
    x, d = en_muelle(s,-.32)
    f = Frame('Grúas del puerto',x,d,nivel,giro_grua)
    v = 'Azul grúa'
    ancho, medio, h, punta = 1.9*k, .74*k, 3.62*k, 5.95*k
    def viga(a, b, w, t=None, mat=v):
        """A box girder between two points, upright in section."""
        p, q = (np.array(c,float) for c in (a,b))
        e = (q-p)/np.linalg.norm(q-p)
        lado_ = np.cross(e,(0.,1.,0.) if abs(e[1]) < .8 else (0.,0.,1.))
        lado_ = lado_/np.linalg.norm(lado_)
        otro = np.cross(lado_,e)
        t = t or w
        c = [tuple((r+i*lado_*w*.5+j*otro*t*.5).tolist()) for r in (p,q) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        f.shape(c,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(3,2,1,0),(4,5,6,7)],mat)
    for r in (0.,-ancho):
        for e in (-1,1):
            viga((r,e*medio,.16),(r+(.02*k if r else -.12*k),e*medio*.94,h),.13*k,.12*k)
            for q in (-.17,0.,.17):
                f.box(r,e*medio+q*k,.05,.07*k,.13*k,.1,'Negro')
            f.box(r,e*medio,.13,.12*k,.5*k,.08,v)
        viga((r,-medio,.2*k),(r,medio,.2*k),.1*k)
        viga((r,-medio*.97,1.42*k),(r,medio*.97,1.42*k),.11*k)
    for e in (-1,1):
        viga((0.,e*medio*.97,1.42*k),(-ancho,e*medio*.97,1.42*k),.11*k,.09*k)
        viga((-.02,e*medio*.96,1.5*k),(-ancho,e*medio*.95,h-.15*k),.055*k)
        viga((0.,e*medio*.94,h),(-ancho,e*medio*.94,h),.13*k,.09*k)
        # The pylon over the water side, stayed to the back of the girder.
        viga((-.12*k,e*medio*.94,h),(-.42*k,e*.16*k,punta),.1*k,.08*k)
        viga((-ancho*.98,e*medio*.9,h),(-.46*k,e*.16*k,punta-.06*k),.05*k)
        f.tube((-.46*k,e*.16*k,punta),(-3.3*k,e*.21*k,h+.16*k),.018*k,v,n=4)
        # Girder and boom, each a pair of beams.
        viga((-3.5*k,e*.21*k,h+.09*k),(.1*k,e*.21*k,h+.09*k),.17*k,.075*k)
    for x_ in (-3.5,-2.6,-1.75,-.85,.05):
        viga((x_*k,-.21*k,h+.09*k),(x_*k,.21*k,h+.09*k),.08*k)
    viga((-.42*k,-.2*k,punta),(-.42*k,.2*k,punta),.11*k)
    a, largo_ = radians(pluma), 5.2*k
    ex, ez = cos(a), sin(a)
    def boom(t, e, o=0.):
        return (.16*k+largo_*t*ex-o*ez, e*.2*k, h+.09*k+largo_*t*ez+o*ex)
    tonos = v, v, v, v, v, v, 'Rojo', 'Blanco', 'Rojo'
    for e in (-1,1):
        for i,m in enumerate(tonos):
            viga(boom(i/9,e),boom((i+1)/9,e),.16*k,.07*k,m)
        f.line([boom(t/8,e,.17*k) for t in range(9)],.008*k,'Blanco',n=3)
    for t in (.04,.24,.44,.64,.84,.985):
        viga(boom(t,-1),boom(t,1),.075*k,mat='Rojo' if t > .9 else v)
    for t in (.14,.34,.54,.74):
        viga(boom(t-.1,-1),boom(t+.1,1),.03*k)
    for e in (-1,1):                                                         # the stays fold up with the boom
        nudo = boom(.52,e,.05*k)
        cima = (-.42*k,e*.16*k,punta)
        if pluma > 40.:
            medio_ = tuple(.5*(p+q) for p,q in zip(nudo,cima))
            f.line([cima,(medio_[0]-.3*k,medio_[1],medio_[2]+.2*k),nudo],.018*k,v,n=4)
        else:
            f.tube(cima,nudo,.018*k,v,n=4)
            f.tube(cima,boom(.9,e,.05*k),.018*k,v,n=4)
    # Engine house, cabin, stairs and floodlights.
    f.box(-2.72*k,0.,h+.38*k,.86*k,.56*k,.38*k,'Blanco')
    f.box(-2.72*k,0.,h+.58*k,.91*k,.61*k,.03*k,'Gris claro')
    for e in (-1,1):
        for i in range(3):
            f.box(-2.97*k+.25*k*i,e*.283*k,h+.4*k,.12*k,.01,.14*k,'Gris')
    u = 2.1*k if trabaja else -.62*k
    f.box(u+.34*k,-.02,h-.2*k,.24*k,.26*k,.27*k,'Blanco')
    f.box(u+.47*k,-.02,h-.17*k,.02,.22*k,.16*k,'Ventanal')
    f.box(u,0.,h-.02*k,.4*k,.5*k,.09*k,'Gris')
    baja = 1.5*k if not trabaja else h-2.05*k
    for e in (-1,1):
        for q in (-1,1):
            f.tube((u+q*.12*k,e*.1*k,h-.05*k),(u+q*.12*k,e*.2*k,h-baja+.02),.007*k,'Hierro',n=3)
    f.box(u,0.,h-baja,.18*k,.6*k,.05*k,'Amarillo')
    if trabaja:
        f.box(u,0.,h-baja-.16*k,.25,.62,.25,'Naranja')
    for i in range(7):
        z0, z1 = (.25+.47*i)*k, (.25+.47*(i+1))*k
        e0, e1 = (-.3,.3) if i%2 else (.3,-.3)
        f.beam((-ancho-.12*k+e0*.0,0.,z0),(-ancho-.12*k,0.,z0+.001),.02,.6*k,'Gris')
        f.tube((-ancho-.12*k,e0*k,z0),(-ancho-.12*k,e1*k,z1),.022*k,'Gris',n=4)
    f.lump(-.42*k,0.,punta+.1*k,.05*k,.05*k,.05*k,'Baliza roja',n=6)
    f.lump(*boom(1.,0.,.1*k),.045*k,.045*k,.045*k,'Baliza roja',n=6)
    for q,e in ((-3.3,0.),(-1.6,-.3),(-1.6,.3),(-.05,-.3),(-.05,.3)):
        f.box(q*k,e*k,h-.04*k,.09*k,.1*k,.05*k,'Foco')
    f.light('Grúas • focos',(-1.*k,-.2,h-.3*k),24.,.3,'ffe2b4')
    return f


def contenedor(f, x, d, z, l, w, h, mat):
    """One steel box with darker posts at its ends."""
    f.box(x,d,z+.5*h,l,w,h-.008,mat)


def pilas(name, s0, s1, t0, filas, rng, alturas=(2,3,3,4)):
    """A block of stacked containers, long side along the quay."""
    f = Frame(name,*en_muelle(s0,t0),nivel,degrees(q_muelle))
    l, w, h = .64, .255, .262
    n = int((s1-s0)/(l+.05))
    for i in range(n):
        for j in range(filas):
            m = rng.choice(alturas) if rng.random() < .93 else 1
            for c in range(m):
                if j not in (0,filas-1) and c < m-2 and 0 < i < n-1:
                    continue                                                 # hidden inside the block
                contenedor(f,(i+.5)*(l+.05),(j+.5)*(w+.012),c*h,l,w,h,rng.choice(contenedores))


def portico(s, t, ancho, rng, alto_=1.75):
    """A yard crane on tyres that straddles a block."""
    f = Frame('Pórticos del patio',*en_muelle(s,t),nivel,degrees(q_muelle))
    m = 'Naranja grúa'
    for d in (0.,ancho):
        for e in (-.36,.36):
            f.box(e,d,.5*alto_+.06,.08,.09,alto_-.1,m)
            f.lump(e,d,.08,.09,.05,.08,'Goma',n=7)
        f.box(0.,d,.2,.86,.1,.1,m)
        f.box(0.,d,alto_,.86,.1,.09,m)
    for e in (-.32,.32):
        f.box(e,.5*ancho,alto_+.08,.1,ancho+.24,.13,m)
    q = ancho*rng.uniform(.3,.7)
    f.box(0.,q,alto_+.17,.8,.3,.1,'Blanco')
    f.box(.3,q+.16,alto_-.13,.17,.17,.2,'Ventanal')
    for e in (-.2,.2):
        f.tube((e,q,alto_+.1),(e,q,alto_-.32),.007,'Hierro',n=3)
    f.box(0.,q,alto_-.34,.6,.2,.04,'Amarillo')


def camion(f, rng, carga=True):
    """A lorry with one container, its cab towards +x."""
    m = rng.choice(('Blanco','Rojo','Azul','Amarillo','Blanco'))
    f.box(-.1,0.,.1,.74,.17,.04,'Negro')
    f.box(.36,0.,.17,.16,.22,.2,m)
    f.box(.405,0.,.22,.08,.2,.08,'Cristal')
    for x in (-.4,-.28,.2,.37):
        for e in (-1,1):
            f.tube((x,e*.07,.055),(x,e*.115,.055),.052,'Goma',n=8)
    if carga:
        contenedor(f,-.12,0.,.125,.62,.23,.23,rng.choice(contenedores))


def mastil(f, h=3.4, luz=None):
    """A tall mast with a ring of floodlights."""
    f.tube((0.,0.,-.05),(0.,0.,h),.045,'Gris claro',.022,n=6)
    torno(f,[(h-.06,.15),(h-.02,.15)],'Gris',8)
    for i in range(4):
        a = pi*(.25+.5*i)
        f.box(.16*cos(a),.16*sin(a),h-.06,.09,.09,.05,'Foco')
    if luz:
        f.light('Puerto • focos',(0.,0.,h-.15),luz,.3,'ffe2b4')


def muelle_de_contenedores(rng):
    f = Frame('Quay coping')
    prisma(f,explanada,-.9,nivel,'Muelle','Explanada')
    e = Frame('Muelle • defensas',*muelle,0.,degrees(q_muelle))              # local x along the quay, water at negative d
    for i in range(24):
        e.box(.4+.72*i,-.07,.12,.12,.16,.42,'Goma')
    e.box(.5*largo_muelle,.058,nivel+.02,largo_muelle-.02,.1,.06,'Amarillo')
    for t in (.32,2.22):
        e.box(.5*largo_muelle,t,nivel+.006,largo_muelle-.4,.035,.012,'Hierro')
    for i in range(12):
        e.tube((.9+1.45*i,.17,nivel),(.9+1.45*i,.17,nivel+.13),.045,'Negro',.06,n=6)
    for t in (.62,.98,1.34,1.7):                                             # the lanes below the cranes
        for i in range(18):
            plano(e,.7+.95*i,t,nivel+.005,.5,.03,'Blanco')
    # The near end of the apron carries low things only, so the town stays in sight behind it.
    for s,k,a,obra in ((5.7,1.05,81.,False),(8.4,1.03,79.,False),(11.,1.01,3.,True),(13.5,.99,80.,False),(16.1,.97,82.,False)):
        grua(s,rng,a,k,obra)
    pilas('Contenedores 1',2.6,8.3,-4.12,6,rng,(2,2,3,3))
    pilas('Contenedores 2',9.1,17.1,-4.12,6,rng,(3,3,4,4))
    portico(5.2,-4.25,1.85,rng)
    portico(12.6,-4.25,1.85,rng,2.)
    p = Frame('Puerto • camiones',*muelle,nivel,degrees(q_muelle))
    for s,t,r in ((1.1,1.,0.),(4.9,1.5,180.),(7.9,1.1,0.),(10.6,1.55,180.),(13.6,1.05,0.),(1.9,3.1,90.)):
        camion(p.child(s,t,0.,r),rng,rng.random() < .8)
    for s,t,w in ((.35,-3.9,None),(2.1,-2.5,34.),(8.7,-2.45,40.),(8.7,-4.2,None),(16.9,-2.45,34.)):
        x, d = en_muelle(s,t)
        mastil(Frame('Puerto • mástiles',x,d,nivel),3.3,w)
    # Port office and the slim control tower with its glass cabin.
    x, d = en_muelle(1.25,-1.9)
    g = Frame('Torre de control',x,d,nivel,giro_grua+8.)
    torno(g,[(0.,.27),(.3,.2),(2.7,.16),(2.86,.34),(2.96,.36)],'Hormigón claro',12)
    torno(g,[(2.96,.33),(3.3,.4)],'Ventanal',12)
    for i in range(12):
        a = 2*pi*(i+.5)/12+pi/12
        g.tube((.335*cos(a),.335*sin(a),2.96),(.405*cos(a),.405*sin(a),3.3),.012,'Blanco',n=3)
    torno(g,[(3.3,.45),(3.37,.45),(3.42,.2)],'Blanco',12)
    g.tube((0.,0.,3.4),(0.,0.,4.05),.02,'Blanco',.008,n=4)
    g.box(0.,0.,3.55,.36,.03,.05,'Gris claro')
    g.lump(0.,0.,4.08,.035,.035,.035,'Baliza roja',n=6)
    for i in range(6):
        g.box(0.,-.21+.012*i,.55+.36*i,.09,.03,.14,'Ventanal')
    g = Frame('Puerto • oficinas',*en_muelle(.95,-3.35),nivel,giro_grua)
    prisma(g,[(-.7,-.45),(.7,-.45),(.7,.45),(-.7,.45)],0.,.92,'Hormigón claro','Terrazo')
    for z in (.28,.7):
        for i in range(6):
            panel(g,-.575+.23*i,-.456,z,.16,.2,'Ventanal')
    for i in range(3):
        k = g.child(.706,-.24+.26*i,0.,90.)
        for z in (.28,.7):
            panel(k,0.,0.,z,.17,.2,'Ventanal')


def portacontenedores(rng):
    """One very large container ship alongside, her bow towards us."""
    l, b = 14.2, 2.05
    x, d = en_muelle(9.3,1.42)
    f = Frame('Portacontenedores',x,d,0.,degrees(q_muelle)+180.)
    sec = ((-.5,.8,.082),(-.46,.95,.08),(-.4,1.,.079),(0.,1.,.079),(.26,1.,.08),(.35,.9,.083),(.42,.66,.09),(.47,.36,.098),(.512,.03,.106))
    piel = casco(f,l,b,sec,((.12,'Patente'),(.94,'Verde oscuro'),(1.,'Blanco')),'Gris',lanza=.035,calado=.05)
    f.lump(.485*l,0.,.02,.36,.12,.13,'Patente',n=8,bands=4)
    z0, w, q, h = .083*l, .282, .62, .262
    n = 7
    puente, chimenea_ = .2, -.27
    for i in range(18):
        u = .405-.0475*i
        if abs(u-puente) < .03 or abs(u-chimenea_) < .03:
            continue
        cols = n if u < .36 else 5 if u < .39 else 3
        base = rng.choice((3,4,4,5)) if -.44 < u < .33 else rng.choice((2,3))
        for j in range(cols):
            m = max(1,base-(rng.random() < .3))
            for c in range(m):
                if 0 < j < cols-1 and c < m-1 and i not in (0,17) and abs(u-puente) > .075 and abs(u-chimenea_) > .075:
                    continue
                contenedor(f,u*l,(j-.5*(cols-1))*w,z0+c*h,q,w-.012,h,rng.choice(contenedores))
        for s in (-1,1):                                                     # lashing bridges
            f.box((u+.024)*l,s*.5*(cols*w)+s*.03,z0+.4,.035,.05,.9,'Blanco')
    # Bridge forward, funnel aft.
    f.box(puente*l,0.,z0+1.,.36,1.72,2.05,'Blanco')
    f.box(puente*l+.03,0.,z0+2.12,.42,2.3,.24,'Blanco')
    f.box(puente*l+.243,0.,z0+2.14,.012,2.2,.13,'Ventanal')
    for z in (.95,1.3,1.65):
        for j in range(6):
            f.box(puente*l+.184,(-.62+.25*j),z0+z,.012,.13,.13,'Ventanal')
    f.tube((puente*l,0.,z0+2.24),(puente*l,0.,z0+2.85),.035,'Blanco',.015,n=5)
    f.box(puente*l,0.,z0+2.5,.04,.5,.03,'Gris claro')
    f.lump(puente*l,0.,z0+2.88,.04,.04,.04,'Baliza roja',n=6)
    f.box(chimenea_*l,0.,z0+.8,.4,1.4,1.6,'Blanco')
    f.box(chimenea_*l,0.,z0+1.85,.36,.6,.6,'Verde oscuro')
    f.box(chimenea_*l,0.,z0+1.9,.37,.61,.12,'Blanco')
    for s in (-1,1):
        f.tube((chimenea_*l,s*.14,z0+2.1),(chimenea_*l-.05,s*.14,z0+2.3),.05,'Negro',n=6)
    f.tube((.485*l,0.,z0+.15),(.485*l,0.,z0+1.),.025,'Blanco',.012,n=5)
    f.lump(.485*l,0.,z0+1.02,.035,.035,.035,'Linterna',n=6)
    for s in (-1,1):
        f.box(.455*l,s*.1,z0+.13,.16,.09,.12,'Gris')
        p = piel(.43,.62,s,.02)
        f.lump(*p,.1,.03,.1,'Negro',n=6,bands=2)
    f.light('Portacontenedores',(.4*l,1.75,z0+.9),16.,.3,'ffe2b4')
    f.light('Portacontenedores',(puente*l+.8,.0,z0+2.5),14.,.3,'ffe2b4')
    for i in range(9):
        p = piel(-.4+.085*i,.9,1,.02)
        f.lump(p[0],p[1],p[2]+.12,.028,.028,.028,'Foco',n=5,bands=2)


def rompeolas(rng):
    """The detached breakwater: a bank of concrete blocks with a wall on top and the small harbour light at its end."""
    way = bd._walk(dique,.5)
    f = Frame('Dique')
    perfil_ = ((-1.,-.55),(-.36,.42),(-.17,.46),(-.17,.62),(.1,.62),(.1,.46),(.36,.4),(1.,-.55))
    cortes = [[(x-t*q,d+t*p,z) for t,z in perfil_] for x,d,p,q in way]
    for a,b in zip(cortes,cortes[1:]):
        for i in range(len(perfil_)-1):
            f.face([a[i],a[i+1],b[i+1],b[i]],'Hormigón viejo' if i in (0,6) else 'Hormigón')
    f.face(cortes[0],'Hormigón viejo')
    f.face(cortes[-1][::-1],'Hormigón viejo')
    for i in range(210):
        x, d, p, q = rng.choice(way)
        s = rng.choice((-1,-1,1))
        t = rng.uniform(.34,.98)
        r = rng.uniform(.13,.2)
        g = f.child(x-s*t*q+rng.uniform(-.25,.25)*p,d+s*t*p+rng.uniform(-.25,.25)*q,.5-.85*(t-.2)+rng.uniform(-.04,.06),rng.uniform(0.,90.))
        a, b = rng.uniform(-.5,.5), rng.uniform(-.5,.5)
        c = [(r*(i_*cos(a)),r*j_,r*(k_+i_*sin(a)*.6+j_*b*.5)) for k_ in (-1,1) for j_ in (-1,1) for i_ in (-1,1)]
        g.shape(c,[(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6),(4,5,7,6),(2,3,1,0)],rng.choice(('Hormigón','Hormigón viejo','Hormigón claro')))
    x, d, *_ = way[-1]
    g = Frame('Faro del dique',x,d,.4)
    torno(g,[(-.9,.95),(-.1,.8),(.16,.74)],'Hormigón claro',14)
    torno(g,[(.16,.3),(.3,.27)],'Muelle',12)
    torno(g,[(.3,.2),(.95,.165)],'Blanco',12)
    torno(g,[(.95,.166),(1.35,.148)],'Verde',12)
    torno(g,[(1.35,.147),(1.62,.137),(1.66,.23),(1.71,.23)],'Blanco',12)
    torno(g,[(1.71,.115),(1.96,.115)],'Baliza verde',8)
    torno(g,[(1.96,.15),(2.1,.03),(2.24,.01)],'Verde',10)
    for i in range(8):
        a = 2*pi*i/8
        g.tube((.215*cos(a),.215*sin(a),1.71),(.215*cos(a),.215*sin(a),1.85),.008,'Blanco',n=3)
    panel(g,0.,-.207,.5,.11,.24,'Verde')
    g.light('Faro del dique',(0.,-.32,1.8),6.,.08,'9dffc4')


# --- The town --------------------------------------------------------------------------------------------

frente = [(-48.,6.2),(-17.,8.4),explanada[3],explanada[2],(-4.,30.8),(-4.2,36.),(-7.,40.6)]   # its waterfront from left to right
alta = -10.3, 27.5, 4.8, 3.4, -11.      # the high square: middle, width, depth, turn
nivel_alto = 2.3
iglesia_ = -7.9, 30.5, -16.            # the foot of the church tower and the turn of its front
mercado_ = -15.7, 15.1, 2.05            # the market hall and its radius


def plataforma(X, D):
    """How far a point lies outside the terrace of the high square and the church, in metres."""
    x, d, w, l, giro = alta
    t = radians(giro)
    u, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
    a = np.hypot(np.maximum(0.,np.abs(u)-.5*w),np.maximum(0.,np.abs(v)-.5*l))
    x, d, giro = iglesia_
    t = radians(giro)
    u, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
    b = np.hypot(np.maximum(0.,np.abs(u)-1.7),np.maximum(0.,np.abs(v-2.4)-3.2))
    return np.minimum(a,b)


def villa(X, D):
    """Height of the ground in the town: level by the water, then a low hill with the high square on its shoulder."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    e = lejos_de(X,D,frente)
    sube = suave((e-2.2)/9.)
    loma = .62*suave((D-11.)/12.)+.78*suave((D-20.)/13.)-.9*suave((D-36.)/9.)+.35*np.exp(-((X+23.)/6.)**2-((D-27.)/8.)**2)
    z = nivel+sube*loma+.05*bd._fractal(X*.22,D*.22,91,2)*sube
    fuera = plataforma(X,D)
    k = 1.-suave((fuera-.25)/2.1)
    z = z*(1.-k)+nivel_alto*k
    return np.where(e < 1.6,nivel,np.maximum(nivel,z))


def suelo(x, d):
    return float(villa(np.array([[x]]),np.array([[d]]))[0,0])


def borde(d):
    """Where the ground of the town ends on the right, at depth d."""
    ps = frente[1:]
    return float(np.interp(d,[p[1] for p in ps],[p[0] for p in ps]))


def terreno():
    f = Frame('Quay coping')
    prisma(f,tierra,-.9,nivel,'Muelle','Losa')
    pintado('Suelo de la villa',.9,((3.,3.,3.),.14),.015)
    x, d = tramos((-46.,-28.,.8),(-28.,-4.,.36)), tramos((8.,38.,.36),(38.,46.,.8))
    X, D = np.meshgrid(x,d,indexing='ij')
    Z = villa(X,D)
    dentro_ = dentro(X,D,encogido(tierra,.35))
    verde = np.clip(1.6*bd._fractal(X*.5,D*.5,93,3)-.1,0.,1.)*np.clip((Z-nivel-.1)*4.,0.,1.)*(plataforma(X,D) > .3)
    tinte = funde(funde(tono('d9c8a9'),tono('c7b492'),np.clip(.5+bd._fractal(X*.9,D*.9,95,3),0.,1.)),tono('8f9a5c'),.75*verde)
    keep = (Z > nivel+.004)&dentro_
    tejido('Worn stone',X,D,np.where(keep,Z,nivel-.07),keep,'Suelo de la villa',dict(Tinte=tinte))
    # The road along the quays, behind the fence of the port, with its white lines.
    calle = Frame('Road bed')
    way = bd._walk([(-47.,8.)]+[(-17.4,10.15)]+[(explanada[3][0]-1.05,explanada[3][1]+.9)]+[(explanada[2][0]-1.05,explanada[2][1]+.3),(-5.3,30.8)],.8)
    for (x,d,p,q),(a,b,r,s) in zip(way,way[1:]):
        k = .46
        calle.face([(x+k*q,d-k*p,nivel+.005),(a+k*s,b-k*r,nivel+.005),(a-k*s,b+k*r,nivel+.005),(x-k*q,d+k*p,nivel+.005)],'Asfalto')
    for (x,d,p,q),(a,b,r,s) in zip(way[::2],way[1::2]):
        k = .018
        calle.face([(x+k*q,d-k*p,nivel+.009),(a+k*s,b-k*r,nivel+.009),(a-k*s,b+k*r,nivel+.009),(x-k*q,d+k*p,nivel+.009)],'Blanco')
    valla = Frame('Puerto • valla')
    a, b = explanada[3], explanada[2]
    n = 34
    for i in range(n+1):
        p = entre(a,b,i/n)
        valla.tube((p[0]+.08,p[1]-.03,nivel),(p[0]+.08,p[1]-.03,nivel+.3),.012,'Gris claro',n=3)
    for z in (.1,.29):
        valla.tube((a[0]+.08,a[1]-.03,nivel+z),(b[0]+.08,b[1]-.03,nivel+z),.007,'Gris claro',n=3)
    return way


def cuatro_aguas(f, w, l, z, pendiente, mat, vuelo=.07, x=0., d=0.):
    """A hipped roof over a rectangle whose front stands at depth d."""
    a, b = w*.5+vuelo, l*.5+vuelo
    m = min(a,b)
    p, q, low, h = max(.03,a-m), max(.03,b-m), z-pendiente*vuelo, pendiente*m
    c = d+l*.5
    ring = [(x-a,c-b,low),(x+a,c-b,low),(x+a,c+b,low),(x-a,c+b,low)]
    if a > b:
        r, s = (x-p,c,low+h), (x+p,c,low+h)
        sides = ([ring[0],ring[1],s,r],[ring[1],ring[2],s],[ring[2],ring[3],r,s],[ring[3],ring[0],r])
        hips = ((0,r),(1,s),(2,s),(3,r))
    else:
        r, s = (x,c-q,low+h), (x,c+q,low+h)
        sides = ([ring[0],ring[1],r],[ring[1],ring[2],s,r],[ring[2],ring[3],s],[ring[3],ring[0],r,s])
        hips = ((0,r),(1,r),(2,s),(3,s))
    for side in sides:
        f.face(side,mat)
    for i in range(4):
        a_, b_ = ring[i], ring[(i+1)%4]
        f.face([(*a_[:2],low-.035),(*b_[:2],low-.035),b_,a_],'Barro')
    f.tube(r,s,.024,mat,n=5)
    for i,e in hips:
        f.tube(ring[i],e,.02,mat,n=4)
    return low+h


def dos_aguas(f, w, l, z, pendiente, mat, muro, vuelo=.06, d=0.):
    """A ridge along the front, with gables on both sides."""
    a, b, c = w*.5+.03, l*.5+vuelo, d+l*.5
    top, low = z+pendiente*l*.5, z-pendiente*vuelo
    f.face([(-a,c-b,low),(a,c-b,low),(a,c,top),(-a,c,top)],mat)
    f.face([(a,c+b,low),(-a,c+b,low),(-a,c,top),(a,c,top)],mat)
    f.face([(-a,c-b,low-.035),(a,c-b,low-.035),(a,c-b,low),(-a,c-b,low)],'Barro')
    for s in (-1,1):
        f.face([(s*w*.5,d,z-.01),(s*w*.5,d+l,z-.01),(s*w*.5,c,top-.02)][::s],muro)
    f.tube((-a,c,top),(a,c,top),.024,mat,n=5)
    return top


# --- Trees -------------------------------------------------------------------------------------------------

def palmera(f, h, rng, cerca=True, datil=False):
    """A slim fan palm of the seafront, or a stout date palm. Feathered fronds, the lowest ones hang, all of them pushed to the left by the wind."""
    lean, r = rng.uniform(-.07,.02)*h, (.044 if datil else .032)*h**.7
    f.tube((0.,0.,-.05),(lean*.4,0.,h*.5),r*1.2,'Estípite',r*.86,n=7 if cerca else 5)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.86,'Estípite',r*(1.2 if datil else .95),n=7 if cerca else 5)
    crown = f.child(lean,0.,h,name='Crown clusters • palmeras')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,-.02,r*1.8,r*1.8,r*2.,'Palma 1',rng,n=6)
    count, steps = (21,6) if cerca else (14,4)
    for i in range(count):
        a, y = 2.39996*i+rng.uniform(-.12,.12), i/(count-1.)
        length = (.6 if datil else .5)*h**.5*rng.uniform(.86,1.12)*(1.-.2*y)
        mat = 'Palma %d'%min(6,int(.9+3.6*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a)-.16*length*t*t,q*sin(a),length*((.44+.8*y)*t-(1.14-.55*y)*t*t)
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


def arbol(f, name, family, h, r, rng, count=7, flat=.65, tronco=True, tonos=(2,4)):
    """A crown made of sprays around a short trunk."""
    if tronco:
        f.tube((0.,0.,-.05),(.03*h,0.,h*.62),.05*h**.7,'Corteza',.03*h**.7,n=6)
    crown = f.child(name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.42,.58)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*(flat+.05),'%s %d'%(family,rng.randint(*tonos)),rng,n=6)
    crown.finish_crown(first)


def macetas(f, puntos, rng, k=1.):
    """Pots with geraniums on a parapet or a wall, given as (x, z)."""
    g = f.child(name='Terrace flowers • geranios')
    for x,z in puntos:
        f.box(x,-.035,z,.07*k,.06*k,.06*k,'Barro')
        g.lump(x,-.045,z+.06*k,.06*k,.05*k,.05*k,rng.choice(('Flor 0','Flor 0','Flor 1','Flor 3')),rng,n=5,bands=2)
        g.lump(x+.02*k,-.03,z+.035*k,.065*k,.04*k,.03*k,'Ficus 4',rng,n=5,bands=2)


# --- Houses -------------------------------------------------------------------------------------------------

PISO = .52
tapan = []                              # what stands in front: (from x, to x, depth and height of the top)
cales = ('Cal','Cal','Cal','Cal','Cal fría','Cal fría','Cal crema','Cal crema','Albero claro','Albero','Salmón')
contras = ('Persiana verde','Madera','Azul','Verde oscuro',None,None)


def visible_desde(x, d):
    """The lowest point of a front at depth d that shows above the roofs before it."""
    return max([-9.]+[z-(d-q)*.2235 for a,b,q,z in tapan if q < d and a < x < b])


def ventana(f, x, z, w, h, rng, *, marco='Marco', reja=False, persiana=None, calido=False, d=0.):
    """A window: two leaves in a painted surround, with shutters or an iron grille."""
    panel(f,x,d-.008,z+h*.5,w+.08,h+.08,marco)
    for s in (-1,1):
        panel(f,x+s*w*.245,d-.014,z+h*.5,w*.43,h*.93,vidrio(rng,calido))
    if reja:
        for k in range(4):
            panel(f,x+w*(.62*k/1.5-.62),d-.05,z+h*.5,.012,h+.05,'Hierro')
        for k in (.14,.86):
            panel(f,x,d-.046,z+h*k,w*1.3,.012,'Hierro')
    elif persiana:
        for s in (-1,1):
            f.box(x+s*w*.82,d-.016,z+h*.5,w*.44,.022,h*1.03,persiana)


def balcon(f, x, z, w, rng, *, hondo=.17, d=0., flores=.6):
    """A shallow balcony with an iron rail and flowers on it."""
    f.box(x,d-hondo*.5,z-.02,w,hondo,.04,'Marco')
    f.box(x,d-hondo,z+.22,w,.016,.016,'Hierro')
    n = max(4,round(w/.085))
    for i in range(n+1):
        panel(f,x+w*(i/n-.5)*.98,d-hondo-.002,z+.11,.011,.22,'Hierro')
    for s in (-1,1):
        f.box(x+s*w*.5,d-hondo*.5,z+.22,.014,hondo,.014,'Hierro')
    if rng.random() < flores:
        macetas(f.child(0.,d-hondo-.01),[(x+w*u,z+.12) for u in ((-.3,.3) if w < .4 else (-.36,0.,.36))],rng,.95)


def cierro(f, x, z, w, h, rng, d=0.):
    """The glazed bay of the towns round Cádiz: white, on a stone foot."""
    f.box(x,d-.09,z-.03,w+.03,.18,.06,'Marco')
    f.box(x,d-.08,z+.5*h,w,.16,h,'Blanco')
    f.box(x,d-.09,z+h+.02,w+.04,.19,.04,'Marco')
    for i in range(3):
        for e in (.28,.72):
            panel(f,x+w*((i+.5)/3-.5),d-.163,z+h*e,w*.25,h*.36,vidrio(rng))


def puerta(f, x, z, rng, *, w=.22, h=.4, marco='Marco', d=0.):
    panel(f,x,d-.008,z+h*.5+.02,w+.12,h+.08,marco)
    panel(f,x,d-.014,z+h*.5,w,h,rng.choice(('Puerta','Puerta','Madera','Azul','Verde oscuro')))


def sombrilla(f, r, tela, otra='Lona', h=.6, lados=8):
    """A sunshade in two colours on a white pole."""
    f.tube((0.,0.,-.05),(0.,0.,h+.1),.012,'Blanco',n=4)
    ring = [(r*cos(2*pi*i/lados),r*sin(2*pi*i/lados),h) for i in range(lados)]
    for i in range(lados):
        m = tela if i%2 else otra
        f.face([ring[i],ring[(i+1)%lados],(0.,0.,h+.32*r)],m)
        f.face([(*ring[i][:2],h-.05),(*ring[(i+1)%lados][:2],h-.05),ring[(i+1)%lados],ring[i]],m)


def azotea(f, w, l, z, muro, rng, cerca=True):
    """A flat roof behind a parapet: stair hut, tanks, washing in the wind, aerials, pots and the odd sunshade."""
    t, h = .07, .17
    for x,d,p,q in ((0.,t*.5,w,t),(0.,l-t*.5,w,t),(-w*.5+t*.5,l*.5,t,l-2*t),(w*.5-t*.5,l*.5,t,l-2*t)):
        f.box(x,d,z+h*.5,p,q,h,muro)
    f.box(0.,t*.5,z+h+.012,w+.03,t+.03,.024,'Marco')
    plano(f,0.,l*.5,z+.012,w-2*t,l-2*t,rng.choice(('Baldosín','Baldosín','Terrazo','Terrazo')))
    s = rng.choice((-1,1))
    if w > 1.2:
        f.box(s*(w*.5-.32),l*.68,z+.23,.46,.46,.46,muro)
        f.box(s*(w*.5-.32),l*.68,z+.475,.53,.53,.03,rng.choice(('Barro','Hormigón claro')))
        panel(f,s*(w*.5-.32),l*.68-.236,z+.18,.16,.34,rng.choice(('Puerta','Azul','Gris')))
        if rng.random() < .5:
            f.tube((s*(w*.5-.44),l*.68,z+.49),(s*(w*.5-.44),l*.68,z+.66),.07,rng.choice(('Gris claro','Azul','Blanco')),n=8)
    k = rng.random()
    x0, d0 = -s*.12*w, l*.4
    if k < .42:                                                              # washing on a line
        m = min(.42,.3*w)
        for e in (-1,1):
            f.tube((x0+e*m,d0,z),(x0+e*m,d0,z+.36),.01,'Hierro',n=3)
        f.tube((x0-m,d0,z+.35),(x0+m,d0,z+.35),.004,'Hierro',n=3)
        for i in range(5):
            if rng.random() < .86:
                a, q = x0+2*m*((i+.5)/5-.5), rng.uniform(.13,.23)
                e = .13*m
                f.face([(a-e,d0-.004,z+.345),(a-e-.03,d0-.05,z+.345-q),(a+e-.03,d0-.05,z+.345-q),(a+e,d0-.004,z+.345)],rng.choice(('Blanco','Blanco','Celeste','Rojo','Amarillo','Rosa')))
    elif k < .6 and cerca:
        sombrilla(f.child(x0,d0,z+.01,rng.uniform(0.,90.)),.32,rng.choice(('Lona','Lona cruda','Celeste','Naranja')),'Lona',.42)
        for e in (-1,1):
            f.box(x0+e*.2,d0,z+.08,.1,.1,.02,'Madera')
    if rng.random() < .55:                                                   # an aerial
        a, b = -s*.36*w, .72*l
        f.tube((a,b,z),(a,b,z+.66),.008,'Gris',n=3)
        for v,u in ((.62,.1),(.56,.15),(.5,.19)):
            f.box(a,b,z+v,u,.007,.007,'Gris')
    if rng.random() < .45:
        f.box(-s*.3*w,.6*l,z+.09,.2,.13,.18,'Gris claro')
    if cerca:
        macetas(f.child(0.,0.,z),[(w*rng.uniform(-.42,.42),h-.0) for _ in range(rng.choice((1,2,3)))],rng)


def toldo(f, x, d, z, w, sale, cae, mat, otra='Lona', tiras=4):
    """A striped awning that slopes down from a wall, with a valance."""
    for i in range(tiras):
        a, b, m = x+w*(i/tiras-.5), x+w*((i+1)/tiras-.5), otra if i%2 else mat
        f.face([(a,d-sale,z-cae),(b,d-sale,z-cae),(b,d,z),(a,d,z)],m)
        f.face([(a,d-sale-.003,z-cae-.045),(b,d-sale-.003,z-cae-.045),(b,d-sale,z-cae),(a,d-sale,z-cae)],m)
    f.face([(x+w*.5,d-sale,z-cae),(x+w*.5,d,z-cae),(x+w*.5,d,z)],mat)
    f.face([(x-w*.5,d,z-cae),(x-w*.5,d-sale,z-cae),(x-w*.5,d,z)],mat)


def costado(f, w, l, h, rng, ver):
    """A few windows in the wall on the right, which stands in the shade in the evening."""
    g = f.child(w*.5,0.,0.,90.)
    for z in np.arange(h-.42,max(ver,.1),-PISO).tolist():
        for u in ((.3*l,.7*l) if l > 1.1 else (.5*l,)):
            if rng.random() < .7:
                panel(g,u,-.006,z,.19,.27,'Marco')
                panel(g,u,-.012,z,.14,.22,vidrio(rng))


def vivienda(f, w, l, pisos, rng, *, techo='plano', ver=-9., muro=None, cerca=True):
    """A white or ochre house. ver is the height from which its front shows above the roofs before it."""
    muro = muro or rng.choice(cales)
    h = .56+PISO*(pisos-1)+.1
    prisma(f,[(-w*.5,0.),(w*.5,0.),(w*.5,l),(-w*.5,l)],-.9,h,muro,'Terrazo')
    marco = 'Marco' if muro not in ('Cal','Cal fría') else rng.choice(('Marco','Marco','Albero','Cal crema','Hormigón'))
    zocalo = rng.choice(('Albero','Albero','Hormigón','Azul',None,None))
    if zocalo and ver < .2:
        f.face([(-w*.5,-.006,-.6),(w*.5,-.006,-.6),(w*.5,-.006,.17),(-w*.5,-.006,.17)],zocalo)
    n = max(1,round(w/.55))
    entra, contra, clase = rng.randrange(n), rng.choice(contras), rng.random()
    for i in range(pisos):
        z = .02 if i == 0 else .56+PISO*(i-1)
        if z+.4 < ver:
            continue
        for j in range(n):
            x = w*((j+.5)/n-.5)
            if i == 0:
                if j == entra:
                    puerta(f,x,.02,rng,marco=marco)
                elif rng.random() < .3 and cerca:
                    panel(f,x,-.012,.2,.36,.36,'Ventanal')
                    toldo(f,x,-.01,.46,.42,.16,.1,rng.choice(('Rojo','Verde','Azul','Naranja','Albero')),tiras=5)
                else:
                    ventana(f,x,.17,.17,.23,rng,marco=marco,reja=cerca)
            elif clase < .3 and (j+i)%2 == 0 and cerca:
                cierro(f,x,z+.03,min(.34,.8*w/n),.36,rng)
            elif clase < .75 and (j+i)%2 == 0:
                panel(f,x,-.008,z+.21,.26,.44,marco)
                for s in (-1,1):
                    panel(f,x+s*.05,-.014,z+.21,.085,.38,vidrio(rng))
                balcon(f,x,z+.02,min(.42,w/n*.86),rng,flores=.6 if cerca else .3)
            else:
                ventana(f,x,z+.12,.16,.24,rng,marco=marco,persiana=contra)
    costado(f,w,l,h,rng,ver)
    f.box(0.,-.015,h-.03,w,.05,.045,marco)
    if techo == 'plano':
        azotea(f,w,l,h,muro,rng,cerca)
        return h+.17
    teja = rng.choice(tejas)
    if techo == 'cuatro':
        return cuatro_aguas(f,w,l,h,.38,teja)
    top = dos_aguas(f,w,l,h,rng.uniform(.33,.42),teja,muro)
    if rng.random() < .5:
        x = rng.uniform(-.3,.3)*w
        f.box(x,.4*l,h+.3,.13,.13,.4,'Cal')
        f.box(x,.4*l,h+.52,.18,.18,.025,'Barro')
    return top


def bloque(f, w, l, pisos, rng, ver=-9.):
    """A block of flats with a balcony to every living room, awnings and machines on the roof."""
    muro, peto = rng.choice((('Cal','Cal crema'),('Cal crema','Cal'),('Cal fría','Celeste'),('Cal','Albero'),('Cal fría','Salmón'),('Cal','Cal fría')))
    q = .44
    h = .5+q*pisos
    prisma(f,[(-w*.5,0.),(w*.5,0.),(w*.5,l),(-w*.5,l)],-.9,h,muro,'Terrazo')
    n = max(2,round(w/.62))
    tela = rng.choice(('Verde','Naranja','Azul','Verde oscuro','Albero'))
    for j in range(n):                                                        # shops on the ground floor
        x = w*((j+.5)/n-.5)
        if ver < .2:
            panel(f,x,-.01,.21,w/n*.82,.38,'Ventanal')
            if rng.random() < .6:
                toldo(f,x,-.01,.47,w/n*.86,.2,.11,rng.choice(('Rojo','Verde','Azul','Naranja')),tiras=5)
    for i in range(pisos):
        z = .5+q*i
        if z+.36 < ver:
            continue
        f.box(0.,-.13,z-.0,w+.02,.27,.04,muro)
        f.box(0.,-.255,z+.1,w+.02,.025,.17,peto)
        for j in range(n):
            x = w*((j+.5)/n-.5)
            panel(f,x-.12,-.01,z+.2,.26,.36,'Marco')
            panel(f,x-.12,-.016,z+.2,.22,.32,vidrio(rng))
            panel(f,x+.17,-.01,z+.22,.16,.22,'Marco')
            panel(f,x+.17,-.016,z+.22,.12,.18,vidrio(rng))
            if rng.random() < .38:
                toldo(f,x,-.02,z+q-.05,w/n*.9,.26,.14,tela,tiras=4)
            elif rng.random() < .3:
                f.box(x+.2,-.21,z+.29,.16,.08,.12,'Gris claro')
        for j in range(n+1):
            f.box(w*(j/n-.5)*.99,-.13,z+.21,.025,.25,.4,muro)
    costado(f,w,l,h,rng,ver)
    azotea(f,w,l,h,muro,rng,False)
    f.box(.0,.62*l,h+.24,.62,.5,.48,muro)
    f.box(.0,.62*l,h+.5,.7,.58,.04,'Hormigón claro')
    f.tube((.1,.62*l,h+.5),(.1,.62*l,h+1.05),.012,'Gris claro',n=4)
    return h+.5


def reservado(x, d, w):
    """Whether a house of width w would stand on the square, by the church, at the market or among the old walls."""
    p = np.array([[x-.5*w,x,x+.5*w]]*2), np.array([[d]*3,[d+1.3]*3])
    if float(plataforma(*p).min()) < .75:
        return True
    if min(hypot(a-mercado_[0],b-mercado_[1]) for a in (x-.5*w,x,x+.5*w) for b in (d,d+1.3)) < mercado_[2]+.7:
        return True
    return -24.8 < x < -17.8 and d < 15.6                                    # the garden with the Moorish walls


def barrio(rng):
    """Rows of houses that climb from the quays to the high square."""
    filas = [12.6+2.05*i for i in range(13)]
    for i,d0 in enumerate(filas):
        x = -30.+rng.uniform(0.,1.)
        giro_fila = 4.*sin(1.7*i)-3.
        while True:
            grande = rng.random() < (.2 if d0 > 17. else .12) and x < -13.5
            w = rng.uniform(1.7,2.5) if grande else rng.uniform(.95,1.75)
            m = x+.5*w
            d = d0+.12*sin(.9*m+i)-.05*(m+18.)*(.5 if i < 2 else .25)
            if m+.5*w > borde(d)-1.72:
                break
            x += w+(rng.uniform(.25,.6) if rng.random() < .22 else .03)
            if reservado(m,d,w):
                continue
            zs = [suelo(m+a,d+b) for a in (-.5*w,.5*w) for b in (0.,1.2)]
            z = sum(zs)/4.
            ver = visible_desde(m,d)-z
            f = Frame('Villa %d • casas'%(i//3+1),m,d,z,giro_fila+rng.uniform(-3.,3.))
            cerca = d0 < 21. or m > -13.
            if grande:
                h = bloque(f,w,1.35,rng.choice((3,4,4,5) if d0 < 30. else (3,3,4)),rng,ver)
            else:
                bajo = -14.8 < m < -5. and 21. < d < 26.5                      # low houses below the square
                h = vivienda(f,w,rng.uniform(1.2,1.45),2 if bajo else rng.choice((2,2,3,3,3)),rng,techo=rng.choice(('plano','plano','plano','plano','plano','dos','cuatro')),ver=ver,cerca=cerca)
            tapan.append((m-.5*w,m+.5*w,d+.6,z+h-.1))


# --- The high square, the church, the market hall and the old walls ----------------------------------------

def iglesia(rng):
    """Our Lady of the Palm: three naves under tiles behind a tall square bell tower, white with yellow edges."""
    x, d, giro = iglesia_
    f = Frame('Iglesia de la Palma',x,d,nivel_alto,giro)
    b, a = 'Cal', 'Albero'
    def pilastras(z0, z1, w, g, fondo=0.):
        """Yellow strips on the corners of a square stage."""
        for i in (-1,1):
            for j in (-1,1):
                f.box(i*(w*.5-g*.42),fondo+j*(w*.5-g*.42),.5*(z0+z1),g,g,z1-z0,a)
    def cornisa(z, w, h=.06, sale=.07, mat='Marco', fondo=0.):
        f.box(0.,fondo,z+.5*h,w+2*sale,w+2*sale,h,mat)
        f.box(0.,fondo,z-.02,w+sale,w+sale,.04,a)
    # The naves.
    prisma(f,[(-1.62,.5),(1.62,.5),(1.62,5.7),(-1.62,5.7)],-1.2,1.18,b)
    f.box(0.,3.1,1.45,1.72,5.2,1.1,b)
    teja = tejas[1]
    for s in (-1,1):
        f.face([(s*1.7,.42,1.16),(s*1.7,5.78,1.16),(s*.86,5.78,1.62),(s*.86,.42,1.62)][::s],teja)
        f.face([(s*.94,.42,1.98),(s*.94,5.78,1.98),(0.,5.78,2.42),(0.,.42,2.42)][::s],teja)
        f.face([(s*1.7,.42,1.12),(s*1.7,5.78,1.12),(s*1.7,5.78,1.16),(s*1.7,.42,1.16)][::s],'Barro')
        f.box(s*.88,3.1,1.93,.05,5.3,.05,a)
        f.box(s*1.64,3.1,1.08,.05,5.24,.05,a)
        g = f.child(s*1.62,0.,0.,90.*s)
        for i in range(5):
            u = (1.05+1.02*i)*s
            arco(g,u,.42,.24,.3,'Vidrio 3',n=6,marco=a)
            g.box((1.05+1.02*(i+.5))*s,-.05,.5,.12,.12,1.15,b)
        g = f.child(s*.86,0.,0.,90.*s)
        for i in range(5):
            arco(g,(1.05+1.02*i)*s,1.66,.17,.1,'Vidrio 3',n=5,marco=a)
    for d_ in (.5,5.7):
        f.face([(-.86,d_,1.98),(.86,d_,1.98),(0.,d_,2.4)][::1 if d_ < 1 else -1],b)
    f.tube((0.,.42,2.43),(0.,5.78,2.43),.03,teja,n=5)
    torno(f,[(1.9,.62),(2.75,.62),(2.8,.68),(2.85,.68)],b,8,d=4.7)                                              # the lantern over the crossing
    torno(f,[(2.85,.64),(3.05,.52),(3.2,.3),(3.28,.06),(3.45,.02)],'Azulejo',8,d=4.7)
    # The front on both sides of the tower, with a curved gable.
    for s in (-1,1):
        f.box(s*1.1,.42,.62,1.06,.16,1.24+1.2,b)
        f.box(s*1.1,.33,1.86,1.1,.05,.05,a)
        f.box(s*1.58,.33,.6,.1,.05,2.4,a)
        voluta = [(s*.56,1.86)]+[(s*(.56+.98*sin(.5*pi*t/7)),1.86+.62*(1.-sin(.5*pi*t/7))) for t in range(8)]
        f.prism(voluta[1:]+[(s*.56,1.86)] if s < 0 else [(s*.56,1.86)]+voluta[1:][::-1],.36,.12,b)
        arco(f.child(0.,.34),s*1.1,0.,.26,.5,'Puerta',n=6,marco=a)
        panel(f,s*1.1,.33,1.2,.3,.3,a)
        panel(f,s*1.1,.324,1.2,.22,.22,'Vidrio 3')
        f.lump(s*1.5,.42,1.98,.06,.06,.1,'Marco',n=6)
    # The tower.
    f.box(0.,0.,-.4,1.24,1.24,1.3,'Piedra')
    f.box(0.,0.,1.,1.14,1.14,1.6,b)
    pilastras(.25,1.8,1.16,.15)
    arco(f.child(0.,-.575),0.,.0,.42,.62,'Puerta',n=8,marco='Piedra',borde=.09)
    f.box(0.,-.62,1.12,.72,.09,.05,'Piedra')
    arco(f.child(0.,-.575),0.,1.24,.2,.2,'Vidrio 3',n=6,marco=a)
    cornisa(1.8,1.14)
    f.box(0.,0.,2.28,1.02,1.02,.86,b)
    pilastras(1.86,2.7,1.04,.13)
    for giro_ in (0.,90.,-90.,180.):
        g = f.child(0.,0.,0.,giro_).child(0.,-.516)
        if giro_ == 0.:
            torno_ = [(.17*cos(2*pi*i/14),-.012,2.3+.17*sin(2*pi*i/14)) for i in range(14)]
            g.face([(1.22*u,-.006,2.3+1.22*(v-2.3)) for u,_,v in torno_],a)                                     # the clock
            g.face(torno_,'Lona')
            g.beam((0.,-.02,2.3),(0.,-.02,2.42),.018,.008,'Negro')
            g.beam((0.,-.02,2.3),(.075,-.02,2.26),.018,.008,'Negro')
        else:
            arco(g,0.,2.08,.18,.24,'Vidrio 3',n=6,marco=a)
    cornisa(2.7,1.02)
    # The belfry is open: four piers, arches and a bell in each of them.
    w = .96
    for i in (-1,1):
        for j in (-1,1):
            f.box(i*(.5*w-.13),j*(.5*w-.13),3.14,.26,.26,.76,b)
            f.box(i*(.5*w-.06),j*(.5*w-.06),3.14,.14,.14,.77,a)
    for giro_ in (0.,90.,-90.,180.):
        g = f.child(0.,0.,0.,giro_).child(0.,-.5*w)
        r, n = .22, 8
        for i in range(n):
            p, q = pi*i/n, pi*(i+1)/n
            o = [(-r*cos(p),3.2+r*sin(p)),(-r*cos(q),3.2+r*sin(q))]
            g.face([(o[0][0],0.,o[0][1]),(o[1][0],0.,o[1][1]),(o[1][0],0.,3.54),(o[0][0],0.,3.54)][::-1],b)
        g.tube((0.,.16,3.3),(0.,.16,3.1),.05,'Óxido',.1,n=8)
        g.tube((-.24,.16,3.31),(.24,.16,3.31),.02,'Madera',n=4)
        g.box(0.,.04,2.86,.46,.03,.14,'Hierro')
    f.box(0.,0.,3.6,w,w,.14,b)
    f.box(0.,0.,2.79,w-.1,w-.1,.03,'Hormigón')
    cornisa(3.66,w,.07,.09)
    for i in (-1,1):
        for j in (-1,1):
            f.box(i*.44,j*.44,3.82,.12,.12,.18,b)
            f.lump(i*.44,j*.44,3.98,.065,.065,.085,a,n=6)
    torno(f,[(3.73,.4),(3.98,.4),(4.02,.44),(4.05,.44)],b,8)
    torno(f,[(4.05,.41),(4.42,.17),(4.6,.05)],'Azulejo',8)
    f.tube((0.,0.,4.58),(0.,0.,4.98),.016,'Hierro',n=4)
    f.beam((-.085,0.,4.86),(.085,0.,4.86),.02,.02,'Hierro')
    f.light('Iglesia de la Palma',(-1.5,-1.3,.5),26.,.35,'ffcf8c',(0.,0.,2.8))
    f.light('Iglesia de la Palma',(1.6,-1.1,.5),18.,.35,'ffcf8c',(0.,0.,3.2))
    f.light('Iglesia de la Palma',(0.,0.,3.05),2.4,.1,'ffc27c')


def farola(f, h=1.15, brazos=2, luz=True, watt=4.):
    """A lamp post with one or two lanterns on curved arms."""
    torno(f,[(-.03,.06*h),(.05*h,.06*h),(.08*h,.034*h),(.22*h,.02*h),(.86*h,.014*h)],'Hierro',6)
    for s in ((-1,1) if brazos == 2 else (1,)):
        q = s*.16*h
        f.line([(0.,0.,.8*h),(.5*q,0.,.93*h),(q,0.,.95*h)],.011*h,'Hierro',n=4)
        f.lump(q,0.,.87*h,.045*h,.045*h,.05*h,'Bombilla',n=6)
        torno(f,[(.91*h,.06*h),(.94*h,.04*h),(.96*h,.01*h)],'Hierro',6,x=q)
    if luz:
        f.light('Farola',(0.,-.03,.8*h),watt*h*h,.1*h,'ffc27c')


ropas = ('Blanco','Blanco','Azul','Rojo','Amarillo','Celeste','Verde','Rosa','Lila','Azul marino','Naranja','Turquesa','Lona')
trajes = ('Rojo','Azul','Amarillo','Turquesa','Naranja','Rosa','Verde','Azul marino','Negro','Blanco','Lila')
pieles = ('Piel','Piel','Piel clara','Piel morena')
pelos = ('Pelo','Pelo','Pelo claro','Negro')


def cabeza(f, rng, x, d, z, h, piel, gorro=None):
    f.lump(x,d,z,.065*h,.07*h,.085*h,piel,n=6,bands=2)
    if gorro or rng.random() < .16:
        torno(f,[(z+.05*h,.14*h),(z+.065*h,.14*h),(z+.07*h,.075*h),(z+.13*h,.06*h)],gorro or 'Esparto',7,x=x,d=d)
    else:
        f.tube((x,d+.012*h,z+.02*h),(x,d+.012*h,z+.1*h),.077*h,rng.choice(pelos),.045*h,n=6)


def persona(f, rng, h=.33, pesca=False):
    """Someone on a stroll, in trousers, shorts or a summer dress."""
    h *= rng.uniform(.88,1.08)
    piel, ropa = rng.choice(pieles), rng.choice(ropas)
    paso, vestido, corto = rng.uniform(.03,.11)*h, rng.random() < .3 and not pesca, rng.random() < .5
    bajo = piel if vestido or corto else rng.choice(('Azul marino','Lona cruda','Gris claro','Blanco'))
    for s in (-1,1):
        f.tube((s*.05*h,s*paso,0.),(s*.045*h,0.,.46*h),.036*h,bajo,.055*h,n=4)
        if not pesca:
            f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*paso,.46*h),.028*h,piel,n=3)
        else:
            f.tube((s*.11*h,0.,.76*h),(s*.05*h,-.24*h,.6*h),.028*h,piel,n=3)
    if vestido:
        f.tube((0.,0.,.27*h),(0.,0.,.56*h),.15*h,ropa,.085*h,n=6)
    elif corto:
        f.tube((0.,0.,.32*h),(0.,0.,.52*h),.115*h,rng.choice(trajes),.1*h,n=6)
    f.tube((0.,0.,.5*h),(0.,0.,.8*h),.09*h,ropa,.118*h,n=6)
    cabeza(f,rng,0.,0.,.9*h,h,piel,'Lona cruda' if pesca and rng.random() < .6 else None)


def gente(f, grupos, rng, h=.33):
    """Couples and small groups around (x, d, z, how many) of a frame."""
    for x,d,z,n in grupos:
        a = rng.uniform(0.,2*pi)
        for k in range(n):
            r = (k-(n-1)*.5)*.18
            persona(f.child(x+r*cos(a)+rng.uniform(-.03,.03),d+r*sin(a)+rng.uniform(-.03,.03),z,rng.uniform(0.,360.)),rng,h)


def sentado(f, rng, h=.34, z=.1, ropa=None, brazos=0.):
    """Someone on a seat whose top is at z, looking towards negative depth. brazos stretches the arms forward."""
    piel, ropa = rng.choice(pieles), ropa or rng.choice(ropas)
    f.tube((0.,.02*h,z),(0.,.04*h,z+.36*h),.1*h,ropa,.118*h,n=6)
    for s in (-1,1):
        f.tube((s*.055*h,.0,z+.05*h),(s*.07*h,-.24*h,z+.05*h),.055*h,rng.choice((piel,'Azul marino','Lona cruda')),.045*h,n=4)
        f.tube((s*.07*h,-.24*h,z+.05*h),(s*.07*h,-.24*h,max(.0,z-.2*h)),.042*h,piel,n=3)
        f.tube((s*.115*h,.03*h,z+.32*h),(s*.1*h,(-.12-brazos)*h,z+.16*h+.1*brazos*h),.028*h,piel,n=3)
    cabeza(f,rng,0.,.03*h,z+.46*h,h,piel)


def plaza_alta(rng):
    """The high square: a tiled fountain with a lantern, tiled benches, palms and lamps above a low wall."""
    x, d, w, l, giro = alta
    f = Frame('Plaza Alta',x,d,nivel_alto,giro)
    plano(f,0.,0.,.012,w,l,'Terrazo')
    for i in range(9):
        plano(f,-.5*w+.27+.53*i,0.,.016,.06,l-.2,'Baldosín')
    for s in (-1,1):
        plano(f,0.,s*.46*l,.016,w-.1,.1,'Baldosín')
    # A white wall holds the square above the street below it.
    f.box(0.,-.5*l-.06,-.42,w+.2,.16,1.3,'Mampostería')
    f.box(0.,-.5*l-.06,.25,w+.2,.12,.09,'Cal')
    f.box(0.,-.5*l-.06,.31,w+.26,.18,.03,'Albero')
    for i in range(7):
        f.box(-.5*w+w*i/6,-.5*l-.06,.2,.17,.2,.34,'Cal')
        f.lump(-.5*w+w*i/6,-.5*l-.06,.44,.07,.07,.075,'Marco',n=6)
    torno(f,[(0.,.98),(.07,.98),(.08,.9)],'Piedra',16)
    torno(f,[(.08,.74),(.32,.74),(.34,.78),(.37,.78),(.37,.66)],'Azulejo',12,tapa=False)
    torno(f,[(.37,.68),(.3,.66)],'Turquesa',12)
    torno(f,[(.3,.2),(.62,.18),(.66,.34),(.72,.36)],'Azulejo',10)
    torno(f,[(.72,.32),(.7,.3)],'Turquesa',10)
    torno(f,[(.7,.12),(1.15,.09),(1.18,.15),(1.22,.15),(1.24,.05),(1.75,.03)],'Mármol',8)
    for i in range(4):
        a = pi*(.25+.5*i)
        f.line([(0.,0.,1.5),(.16*cos(a),.16*sin(a),1.6),(.26*cos(a),.26*sin(a),1.56)],.014,'Hierro',n=4)
        f.lump(.26*cos(a),.26*sin(a),1.48,.055,.055,.07,'Bombilla',n=6)
    f.lump(0.,0.,1.84,.065,.065,.085,'Bombilla',n=6)
    f.light('Plaza Alta',(0.,-.2,1.5),12.,.2,'ffc27c')
    for i in range(8):
        a = pi*(i+.5)/4
        g = f.child(1.42*cos(a),1.18*sin(a),.012,degrees(a)-90.)
        g.box(0.,0.,.09,.42,.14,.03,'Azulejo')
        for s in (-1,1):
            g.box(s*.17,0.,.04,.05,.12,.09,'Cal')
        g.box(0.,.07,.19,.42,.03,.17,'Azulejo')
        if i%3 == 0:
            sentado(g.child(-.1,-.03,0.,180.),rng,.33,.1)
    for u,v,h in ((-2.05,-1.2,1.9),(-2.1,1.15,2.1),(2.05,-1.2,2.),(-.75,1.35,1.8),(.85,1.4,2.05),(-1.25,-1.35,1.75)):
        torno(f,[(.0,.16),(.07,.16)],'Piedra',8,x=u,d=v)
        palmera(f.child(u,v,.02,rng.uniform(0.,360.)),h,rng,u < 0.,True)
    for u,v in ((-1.75,0.),(1.75,.1)):
        farola(f.child(u,v,.012),1.2,2,u < 0.)
    gente(f,[(-1.6,-.75,.012,2),(-.2,-1.2,.012,3),(1.25,-.9,.012,2),(1.7,-.35,.012,1),(-1.1,.9,.012,2),(.9,-1.35,.012,2),(-.6,-.95,.012,1)],rng)


def mercado(rng):
    """The market hall of 1935: a shallow white shell of concrete on eight piers, its rim folded into eight low vaults."""
    x, d, r0 = mercado_
    f = Frame('Mercado',x,d,suelo(x,d),11.)
    n, m = 8*6, 9
    cima, alero, clave = 1.5, .62, .98
    def at(i, j):
        a = 2*pi*i/n
        q = (i%6)/6.
        ola = sin(pi*q)
        r = (r0-.02+.2*ola)*(j/m)
        t = (j/m)**2.3
        return r*cos(a), r*sin(a), cima-(cima-(alero+(clave-alero)*ola))*t
    for j in range(1,m):
        for i in range(n):
            f.face([at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)],'Mercado • cáscara')
    for i in range(n):                                                         # the edge of the shell and its underside
        p, q = at(i,m), at(i+1,m)
        f.face([(*p[:2],p[2]-.05),(*q[:2],q[2]-.05),q,p],'Mercado • cáscara')
        a, b = [(u*.84,v*.84,w_-.02) for u,v,w_ in (p,q)]
        f.face([a,b,(*q[:2],q[2]-.05),(*p[:2],p[2]-.05)],'Hormigón claro')
    torno(f,[(cima-.03,.4),(cima+.05,.4),(cima+.05,.36)],'Hormigón claro',8,tapa=False)      # the skylight in the crown
    torno(f,[(cima+.04,.36),(cima+.13,.05)],'Ventanal',8)
    for k in range(8):
        a, b = 2*pi*k/8, 2*pi*(k+1)/8
        c, s = cos(a), sin(a)
        f.child(1.86*c,1.86*s,0.,degrees(a)).box(0.,0.,.3,.24,.26,.72,'Hormigón claro')
        p, q = (1.7*c,1.7*s), (1.7*cos(b),1.7*sin(b))
        g = f.child(*entre(p,q,.5),0.,degrees(atan2(q[1]-p[1],q[0]-p[0])))
        w = hypot(q[0]-p[0],q[1]-p[1])
        g.face([(-.5*w,0.,-.4),(.5*w,0.,-.4),(.5*w,0.,.3),(-.5*w,0.,.3)],'Cal')
        borde_ = [(-.5*w*cos(pi*t/8),0.,.55+.42*sin(pi*t/8)) for t in range(9)]
        g.face([(-.5*w,0.,.3),(.5*w,0.,.3)]+[(.5*w*cos(pi*t/8),0.,.55+.42*sin(pi*t/8)) for t in range(9)],'Ventanal')
        for t in (-.3,-.1,.1,.3):
            g.box(t*w,-.012,.6,.02,.02,.62,'Blanco')
        g.box(0.,-.012,.55,w,.02,.025,'Blanco')
        if k%2 == 0:
            panel(g,0.,-.02,.2,.42,.4,'Puerta')
    lados_ = [(a,1.) for a in (195.,222.,250.,278.,306.,334.)]
    for i,(a,_) in enumerate(lados_):                                          # stalls outside, with striped roofs
        t = radians(a)
        g = f.child(2.62*cos(t),2.62*sin(t),0.,a-270.)
        toldo(g,0.,.24,.47,.5,.4,.1,('Verde','Rojo','Naranja','Azul','Verde','Rojo')[i],tiras=4)
        for s in (-.22,.22):
            g.tube((s,-.15,0.),(s,-.15,.38),.01,'Blanco',n=3)
        g.box(0.,.0,.11,.44,.24,.2,'Madera')
        for u in (-.14,0.,.14):
            g.lump(u,-.02,.225,.065,.09,.04,rng.choice(('Naranja','Amarillo','Rojo','Verde','Flor 0')),rng,n=6,bands=2)
        persona(g.child(rng.uniform(-.1,.1),.2,0.,180.),rng)
        persona(g.child(rng.uniform(-.2,.2),-.36,0.,rng.uniform(-40.,40.)),rng)
    f.light('Mercado',(0.,-1.2,.9),22.,.5,'ffd9a0')


def murallas(rng):
    """What is left of the Moorish walls: a moat garden with the feet of two towers, a bridge and broken curtain walls."""
    f = Frame('Murallas meriníes')
    def lienzo(a, b, alturas, w=.34, mat='Muralla'):
        """A curtain wall that is broken off at uneven heights."""
        n = len(alturas)-1
        a, b = (a[0]+1.9,a[1]), (b[0]+1.9,b[1])
        t = atan2(b[1]-a[1],b[0]-a[0])
        g = f.child(*a,suelo(*entre(a,b,.5)),degrees(t))
        l = hypot(b[0]-a[0],b[1]-a[1])
        for i in range(n):
            u, v, h0, h1 = l*i/n, l*(i+1)/n, alturas[i], alturas[i+1]
            for s in (-1,1):
                g.face([(u,s*.5*w,-.5),(v,s*.5*w,-.5),(v,s*.5*w,h1),(u,s*.5*w,h0)][::-s],mat)
            g.face([(u,-.5*w,h0),(v,-.5*w,h1),(v,.5*w,h1),(u,.5*w,h0)],'Muralla')
        for u,h,s in ((0.,alturas[0],-1),(l,alturas[-1],1)):
            g.face([(u,-.5*w,-.5),(u,.5*w,-.5),(u,.5*w,h),(u,-.5*w,h)][::s],mat)
    lienzo((-26.2,13.9),(-24.3,13.75),(.35,.62,.95,.8,1.12,1.05,1.2))
    lienzo((-23.2,13.65),(-21.4,13.5),(1.18,1.05,.86,.92,.6,.72,.5))
    lienzo((-26.,12.2),(-23.4,12.05),(.2,.32,.26,.4,.3,.36,.28),.26)
    lienzo((-22.4,12.),(-20.4,11.9),(.3,.24,.36,.22,.3,.18),.26)
    for x,d,w,h in ((-21.85,13.75,1.05,1.75),(-19.,13.5,.95,.95)):
        g = f.child(x,d,suelo(x,d),-3.)
        g.box(0.,0.,.5*h-.3,w,w,h+.6,'Muralla')
        g.box(0.,0.,.5*h-.02,w*.99,w*.99,.05,'Muralla')
        for i in range(5):                                                      # the crown has crumbled
            g.box(rng.uniform(-.34,.34)*w,rng.uniform(-.34,.34)*w,h+.03+rng.uniform(0.,.07),rng.uniform(.2,.4)*w,rng.uniform(.2,.4)*w,.16,'Muralla')
        for z in (.5,.9,1.3):
            if z < h-.2:
                for u in (-.28,0.,.28):
                    g.box(u*w,-.5*w-.004,z,.05,.02,.05,'Sombra')
    x, d = -21., 12.75                                                          # the bridge to the gate
    g = f.child(x,d,suelo(x,d),86.)
    for s in (-1,1):
        o = [(-.75,-.4),(-.75,.42)]+[(.75,.42),(.75,-.4)]
        hueco = [(.36*cos(pi*i/9),-.25+.42*sin(pi*i/9)) for i in range(10)]
        for i in range(9):
            p, q = hueco[i], hueco[i+1]
            g.face([(p[0],s*.24,p[1]),(q[0],s*.24,q[1]),(q[0],s*.24,.42),(p[0],s*.24,.42)][::s],'Sillar')
        for u,v in ((-.75,-.36),(.36,.75)):
            g.face([(u,s*.24,-.4),(v,s*.24,-.4),(v,s*.24,.42),(u,s*.24,.42)][::-s],'Sillar')
        g.box(0.,s*.24,.5,1.5,.07,.16,'Muralla')
    plano(g,0.,0.,.424,1.5,.44,'Losa')
    j = f.child(name='Crown clusters • jardín')
    for i in range(26):
        x, d = rng.uniform(-24.5,-18.1),rng.uniform(12.4,13.2)
        if abs(x+21.) > .5:
            j.lump(x,d,suelo(x,d)+.05,rng.uniform(.1,.22),rng.uniform(.1,.2),rng.uniform(.06,.14),'Ficus %d'%rng.randint(2,4),rng,n=6,bands=2)
    for x,d,h in ((-23.5,13.05,1.9),(-20.,12.75,2.1),(-18.1,12.7,1.7),(-22.5,11.6,1.8)):
        palmera(Frame('Paseo • troncos',x,d,suelo(x,d),rng.uniform(0.,360.)),h,rng,False)
    gente(f,[(-21.5,11.55,nivel,2),(-19.3,11.5,nivel,3),(-23.3,11.45,nivel,2)],rng)
    f.light('Murallas',(-20.7,11.7,1.1),20.,.4,'ffc58a',(-21.5,13.6,.9))


def jardines(rng):
    """Steps, trees and bougainvillea on the slope below the high square, and trees along the streets behind the port."""
    x, d, w, l, giro = alta
    f = Frame('Plaza Alta • escalera',x,d,0.,giro)
    abajo, arriba = suelo(x+.4,d-.5*l-2.),nivel_alto
    n = 11
    for i in range(n):
        z = abajo+(arriba-abajo)*(i+1)/n
        f.box(-.35,-.5*l-1.95+1.8*(i+.5)/n,z-.22,.95,1.8/n+.02,.44,'Hormigón claro' if i%2 else 'Losa')
    for s in (-1,1):
        a, b = (-.35+s*.52,-.5*l-1.98), (-.35+s*.52,-.5*l-.1)
        f.face([(*a,abajo-.4),(*b,abajo-.4),(*b,arriba+.26),(*a,abajo+.26)][::s],'Cal')
        f.face([(a[0]+s*.09,a[1],abajo-.4),(b[0]+s*.09,b[1],abajo-.4),(b[0]+s*.09,b[1],arriba+.26),(a[0]+s*.09,a[1],abajo+.26)][::-s],'Cal')
        f.face([(*a,abajo+.26),(*b,arriba+.26),(b[0]+s*.09,b[1],arriba+.26),(a[0]+s*.09,a[1],abajo+.26)][::s],'Albero')
        f.face([(*a,abajo-.4),(*a,abajo+.26),(a[0]+s*.09,a[1],abajo+.26),(a[0]+s*.09,a[1],abajo-.4)][::s],'Cal')
    g = f.child(name='Bougainvillea • plaza')
    for i in range(30):                                                         # it hangs over the wall
        u = rng.uniform(-.5*w,.5*w)
        if -1.05 < u < .4:
            continue
        r = rng.uniform(.12,.2)
        g.spray(u,-.5*l-.2-rng.uniform(0.,.12),arriba+.1-rng.uniform(0.,.55),r,.7*r,1.2*r,'Buganvilla %d'%rng.randint(1,4),rng,n=5)
    troncos = Frame('Villa • arboleda')
    for u,v,h,r in ((-2.05,-1.15,1.25,.55),(-1.45,-1.55,1.05,.45),(.85,-1.2,1.2,.52),(1.55,-1.0,1.3,.56),(2.3,-1.25,1.15,.5),(3.05,-.6,1.35,.58),(3.2,.7,1.4,.55),(-2.75,-.6,1.3,.55)):
        t = radians(giro)
        a, b = x+u*cos(t)-(v-.5*l)*sin(t), d+u*sin(t)+(v-.5*l)*cos(t)
        arbol(troncos.child(a,b,suelo(a,b)),'plaza','Ficus',h,r,rng,5,.8)
    n = 0
    for _ in range(600):
        b = rng.uniform(12.,37.)
        a = rng.uniform(-27.,borde(b)-.5)
        if n > 44 or reservado(a,b,.4) or any(p < a+.5 and q > a-.5 and abs(b-c) < 1.05 for p,q,c,_ in tapan) or suelo(a,b) < nivel+.03:
            continue
        n += 1
        h = rng.uniform(.8,1.35)
        if rng.random() < .3:
            palmera(troncos.child(a,b,suelo(a,b),rng.uniform(0.,360.)),h*1.7,rng,False,rng.random() < .5)
        else:
            arbol(troncos.child(a,b,suelo(a,b)),'villa',rng.choice(('Ficus','Ficus','Pino')),h,.42*h,rng,4,.85)
    puntos = 0
    for _ in range(400):                                                        # lamps in the lanes between the rows
        b = rng.uniform(13.5,35.)
        a = rng.uniform(-25.,borde(b)-1.)
        if puntos > 13 or any(p < a+.2 and q > a-.2 and abs(b-c) < .85 for p,q,c,_ in tapan):
            continue
        puntos += 1
        lamp('Villa • farol',xyz(a,b,suelo(a,b)+.95),11.,.15,'ffb765')


# --- Ships and boats ---------------------------------------------------------------------------------------

def catamaran(rng):
    """The fast ferry to Africa: two knife-sharp hulls under one white deck, a raked bridge and long dark windows."""
    x, d, rumbo, l, _ = flota['catamaran']
    f = Frame('Catamarán',x,d,.02,rumbo)
    b = .245*l
    for s in (-1,1):
        g = f.child(0.,s*.4*b)
        casco(g,l,.25*b,((-.5,.92,.07),(-.3,1.,.072),(0.,1.,.074),(.2,.86,.076),(.36,.55,.074),(.46,.22,.064),(.515,.02,.05)),((.16,'Azul marino'),(.62,'Blanco'),
                    (1.,'Blanco')),'Blanco',lanza=-.02,calado=.03)
        for u0,u1,z0,z1,m in ((-.46,.3,.018,.034,'Turquesa'),(-.46,.22,.038,.05,'Azul')):                  # two stripes that rise towards the bow
            e = .126*b
            g.face([(u0*l,s*(e+.004),z0*l),(u1*l,s*(e*.93+.004),(z0+.012)*l),((u1+.05)*l,s*(e*.74+.006),(z1+.012)*l),(u0*l,s*(e+.004),z1*l)][::-s],m)
    # The deck between the hulls ends in a sharp raised nose.
    nariz = [(-.5,.49),(-.2,.5),(.16,.5),(.3,.42),(.42,.22),(.49,.02)]
    def capa(z0, z1, line0, line1, mat, tapa=None):
        caseta(f,[(u*l,w*b) for u,w in line0],z0*l,[(u*l,w*b) for u,w in line1],z1*l,mat,tapa)
    capa(.052,.082,[(u-.02*(u > .1),w*.97) for u,w in nariz],nariz,'Blanco')
    capa(.082,.098,[(-.47,.47),(-.2,.48),(.16,.48),(.29,.38),(.38,.19)],[(-.47,.465),(-.2,.475),(.155,.475),(.278,.37),(.362,.18)],'Azul marino')
    capa(.098,.122,[(-.46,.47),(-.2,.48),(.16,.48),(.285,.375),(.37,.185)],[(-.455,.455),(-.2,.465),(.14,.465),(.255,.36),(.33,.17)],'Blanco')
    capa(.122,.146,[(-.4,.44),(-.2,.45),(.12,.45),(.23,.34),(.3,.16)],[(-.4,.42),(-.2,.43),(.1,.43),(.195,.32),(.255,.15)],'Ventanal')
    capa(.146,.16,[(-.44,.45),(-.2,.46),(.115,.46),(.21,.35),(.272,.17)],[(-.44,.44),(-.2,.45),(.1,.45),(.18,.34),(.235,.16)],'Blanco')
    for s in (-1,1):
        for i in range(17):                                                   # slim posts divide the glass
            u = -.385+.03*i
            f.box(u*l,s*.436*b,.134*l,.006*l,.012*l,.025*l,'Blanco')
        for i in range(13):
            u = -.44+.048*i
            f.face([(u*l,s*.4785*b,.086*l),((u+.032)*l,s*.4785*b,.086*l),((u+.032)*l,s*.4755*b,.0945*l),(u*l,s*.4755*b,.0945*l)][::-s],'Ventanal')
    capa(.16,.184,[(.0,.3),(.09,.3),(.16,.24),(.19,.1)],[(.005,.28),(.075,.28),(.135,.22),(.16,.09)],'Cristal')
    capa(.184,.193,[(-.01,.32),(.085,.32),(.155,.25),(.185,.11)],[(-.01,.3),(.07,.3),(.13,.24),(.155,.1)],'Blanco')
    f.box(-.05*l,0.,.172*l,.1*l,.5*b,.024*l,'Blanco')
    for s in (-1,1):
        f.box(-.3*l,s*.3*b,.178*l,.08*l,.13*b,.036*l,'Azul')
        f.box(-.3*l,s*.3*b,.198*l,.082*l,.135*b,.006*l,'Blanco')
        for k in (-.02,.02):
            f.tube(((-.3+k)*l,s*.3*b,.198*l),((-.315+k)*l,s*.3*b,.213*l),.007*l,'Negro',n=6)
    f.beam((-.01*l,0.,.19*l),(-.05*l,0.,.262*l),.02*l,.03*l,'Blanco')
    f.box(-.045*l,0.,.236*l,.012*l,.16*b,.008*l,'Gris claro')
    f.lump(-.05*l,0.,.268*l,.007*l,.007*l,.007*l,'Linterna',n=6)
    f.box(-.43*l,0.,.151*l,.1*l,.8*b,.004*l,'Gris')
    for s in (-1,1):
        for k in (.157,.166,.175):
            f.tube((-.47*l,s*.43*b,k*l),(-.36*l,s*.43*b,k*l),.0016*l,'Gris claro',n=3)
        for i in range(6):
            f.tube(((-.47+.022*i)*l,s*.43*b,.153*l),((-.47+.022*i)*l,s*.43*b,.175*l),.0016*l,'Gris claro',n=3)
    g = f.child(name='Catamarán • gente')
    for i in range(12):
        persona(g.child(rng.uniform(-.46,-.38)*l,rng.uniform(-.38,.38)*b,.153*l,rng.uniform(0.,360.)),rng,.21)
    f.box(-.498*l,0.,.055*l,.01*l,.5*b,.055*l,'Gris')
    bandera_en(f,'Bandera • catamarán',-.485*l,0.,.153*l,.4,.34)
    f.light('Catamarán',(.3*l,-.9*b,.1*l),5.,.15,'ffe2b0')


def bandera_en(f, name, x, d, z, asta, w):
    """A flagstaff on a boat, the flag blown to the left of the picture by the east wind."""
    f.tube((x,d,z),(x,d,z+asta),.01,'Blanco',.006,n=4)
    p = f.p(x,d,z+asta-.01)
    bandera(name,C*p.x-S*p.y,S*p.x+C*p.y,p.z,w,2.75)


def transbordador(name, x, d, rumbo, l, rng, franja='Azul', torre='Rojo', gente_=True, vivo=True):
    """A car ferry with a high white hull, three rows of windows, lifeboats and a funnel aft."""
    f = Frame(name,x,d,.0,rumbo)
    b = .2*l
    piel = casco(f,l,b,((-.5,.9,.1),(-.42,1.,.1),(.12,1.,.1),(.26,.9,.102),(.37,.62,.108),(.45,.3,.115),(.51,.02,.122)),((.14,'Patente'),(.4,'Blanco'),(.56,franja),
                (1.,'Blanco')),'Verde oscuro',calado=.03)
    for u,s in ((u_,s_) for u_ in np.linspace(-.44,.3,20).tolist() for s_ in (-1,1)):                       # portholes
        p, q = piel(u,.74,s,.006), piel(u+.014,.86,s,.006)
        f.face([p,(q[0],p[1],p[2]),q,(p[0],q[1],q[2])][::-s],'Ventanal')
    w = .485*b
    cubierta_(f,-.44*l,.3*l,w,.1*l,.135*l,'Blanco','Gris',.12*l)
    ventanas(f,-.42*l,.17*l,w,.118*l,.014*l,22,hueco=.7)
    cubierta_(f,-.36*l,.27*l,w*.96,.135*l,.166*l,'Blanco','Gris',.1*l)
    ventanas(f,-.2*l,.16*l,w*.96,.151*l,.014*l,14,hueco=.72)
    cubierta_(f,-.26*l,.24*l,w*.9,.166*l,.192*l,'Blanco','Verde oscuro',.08*l)
    ventanas(f,-.24*l,.14*l,w*.9,.18*l,.011*l,14,hueco=.6)
    f.box(.2*l,0.,.204*l,.075*l,1.02*b,.024*l,'Blanco')                                                    # the bridge from side to side
    f.box(.239*l,0.,.206*l,.004*l,.98*b,.013*l,'Ventanal')
    for s in (-1,1):
        f.box(.205*l,s*.512*b,.206*l,.05*l,.004*l,.013*l,'Ventanal')
        for i in range(4):                                                                                  # lifeboats
            u = (-.31+.075*i)*l
            f.lump(u,s*(w*.96+.022*l),.153*l,.028*l,.014*l,.012*l,'Naranja',n=8,bands=4)
            for k in (-.018,.018):
                f.line([(u+k*l,s*w*.94,.166*l),(u+k*l,s*(w*.96+.022*l),.172*l),(u+k*l,s*(w*.96+.022*l),.162*l)],.0022*l,'Blanco',n=3)
        for k in (.172,.18):
            f.tube((-.36*l,s*w*.94,k*l),(-.26*l,s*w*.94,k*l),.0014*l,'Blanco',n=3)
    f.box(-.17*l,0.,.222*l,.085*l,.46*b,.06*l,torre)                                                       # the funnel
    f.box(-.17*l,0.,.234*l,.087*l,.47*b,.012*l,'Blanco')
    f.box(-.17*l,0.,.254*l,.09*l,.48*b,.006*l,'Negro')
    for k in (-.02,.02):
        f.tube(((-.17+k)*l,0.,.255*l),((-.176+k)*l,0.,.27*l),.008*l,'Negro',n=6)
    f.tube((.17*l,0.,.216*l),(.15*l,0.,.28*l),.006*l,'Blanco',.003*l,n=5)
    f.box(.158*l,0.,.256*l,.006*l,.3*b,.005*l,'Gris claro')
    f.lump(.15*l,0.,.284*l,.006*l,.006*l,.006*l,'Linterna',n=6)
    f.box(-.502*l,0.,.058*l,.008*l,.62*b,.07*l,'Gris')                                                     # the stern gate
    f.tube((.44*l,0.,.116*l),(.44*l,0.,.16*l),.004*l,'Blanco',n=4)
    for s in (-1,1):
        f.lump(*piel(.4,.62,s,.01),.014*l,.006*l,.014*l,'Negro',n=6,bands=2)
    if gente_:
        g = f.child(name=name+' • gente')
        for i in range(12):
            persona(g.child(rng.uniform(-.35,-.27)*l,rng.uniform(-.42,.42)*b,.166*l,rng.uniform(0.,360.)),rng,.2)
    if vivo:
        f.light(name,(0.,-1.*b,.17*l),6.,.2,'ffe2b0')
    bandera_en(f,'Bandera • '+name.lower(),-.49*l,0.,.1*l,.42,.34)


def granelero(rng):
    """A bulk carrier that waits at anchor, rust red, with four deck cranes and her chain down to the water."""
    x, d, rumbo, l, _ = flota['granelero']
    f = Frame('Granelero',x,d,0.,rumbo)
    b = .165*l
    casco(f,l,b,((-.5,.78,.082),(-.44,.96,.078),(-.3,1.,.076),(.26,1.,.076),(.36,.86,.08),(.44,.5,.092),(.49,.16,.1),(.512,.02,.104)),((.34,'Óxido'),(.4,'Blanco'),
                (1.,'Negro')),'Óxido',calado=.03)
    for i in range(5):
        u = .33-.135*i
        f.box(u*l,0.,.083*l,.1*l,.62*b,.02*l,'Verde oscuro')
        f.box(u*l,0.,.094*l,.104*l,.66*b,.005*l,'Verde')
    for i in range(4):
        u = .262-.135*i
        f.tube((u*l,0.,.07*l),(u*l,0.,.15*l),.011*l,'Amarillo',n=7)
        f.box(u*l,0.,.153*l,.03*l,.036*l,.026*l,'Blanco')
        a = 3.08+.05*i                                                          # the jibs rest, all of them turned aft
        f.tube((u*l,0.,.158*l),((u+.1*cos(a))*l,.1*sin(a)*l,.171*l),.005*l,'Amarillo',n=4)
        f.tube((u*l,0.,.185*l),((u+.1*cos(a))*l,.1*sin(a)*l,.171*l),.0016*l,'Hierro',n=3)
        f.tube((u*l,0.,.165*l),(u*l,0.,.186*l),.004*l,'Blanco',n=4)
    f.box(-.415*l,0.,.115*l,.09*l,.86*b,.09*l,'Blanco')
    for k in range(4):
        z = (.087+.02*k)*l
        for i in range(7):
            f.box(-.3685*l,(i-3)*.115*b,z,.002*l,.05*b,.009*l,'Ventanal')
        ventanas(f,-.455*l,-.375*l,.43*b,z,.009*l,5,hueco=.5)
    f.box(-.41*l,0.,.17*l,.07*l,1.02*b,.022*l,'Blanco')
    f.box(-.374*l,0.,.172*l,.002*l,.98*b,.012*l,'Ventanal')
    f.box(-.455*l,0.,.185*l,.035*l,.24*b,.05*l,'Azul')
    f.box(-.455*l,0.,.2*l,.036*l,.25*b,.012*l,'Blanco')
    f.tube((-.4*l,0.,.18*l),(-.4*l,0.,.235*l),.004*l,'Blanco',n=4)
    f.tube((.47*l,0.,.1*l),(.47*l,0.,.165*l),.004*l,'Blanco',n=4)
    f.lump(.44*l,0.,.142*l,.008*l,.008*l,.008*l,'Negro',n=8,bands=4)                                        # the black ball of a ship at anchor
    f.line([(.47*l,0.,.165*l),(.44*l,0.,.148*l),(.4*l,0.,.1*l)],.001*l,'Hierro',n=3)
    f.lump(.47*l,0.,.168*l,.006*l,.006*l,.006*l,'Linterna',n=6)
    f.lump(-.4*l,0.,.238*l,.006*l,.006*l,.006*l,'Linterna',n=6)
    f.line([(.468*l,-.017*l,.071*l),(.5*l,-.026*l,.04*l),(.545*l,-.034*l,-.03*l)],.0032*l,'Hierro',n=4)
    f.light('Granelero',(-.36*l,-.62*b,.16*l),8.,.2,'ffe2b0')


def petrolero(name, rng, franja='Azul marino'):
    """A tanker or a coaster far out: long low hull, pipes along the deck, white house aft."""
    x, d, rumbo, l, _ = flota[name]
    f = Frame(name.capitalize(),x,d,0.,rumbo)
    b = .17*l
    casco(f,l,b,((-.5,.8,.066),(-.4,1.,.062),(.3,1.,.062),(.42,.62,.07),(.49,.18,.08),(.51,.02,.082)),((.3,'Patente'),(1.,franja)),'Óxido',calado=.03)
    f.box(-.41*l,0.,.1*l,.1*l,.84*b,.075*l,'Blanco')
    f.box(-.4*l,0.,.144*l,.06*l,1.*b,.018*l,'Blanco')
    f.box(-.369*l,0.,.146*l,.002*l,.94*b,.01*l,'Ventanal')
    for k in range(3):
        ventanas(f,-.455*l,-.365*l,.42*b,(.077+.02*k)*l,.008*l,5,hueco=.5)
    f.box(-.45*l,0.,.16*l,.04*l,.3*b,.05*l,franja)
    if name == 'petrolero':
        for q in (-.1,0.,.1):
            f.tube((-.34*l,q*b,.07*l),(.38*l,q*b,.07*l),.005*l,'Gris claro',n=4)
        f.box(.02*l,0.,.076*l,.03*l,.8*b,.014*l,'Gris claro')
        f.tube((.03*l,0.,.07*l),(.03*l,0.,.13*l),.006*l,'Blanco',n=5)
        f.tube((.03*l,0.,.13*l),(.11*l,0.,.115*l),.003*l,'Blanco',n=4)
    else:
        for i in range(8):
            for j in range(3):
                for c in range(rng.choice((1,2,2))):
                    f.box((.3-.075*i)*l,(j-1)*.27*b,(.08+.03*c)*l,.068*l,.25*b,.029*l,rng.choice(contenedores))
    f.tube((.44*l,0.,.07*l),(.44*l,0.,.135*l),.004*l,'Blanco',n=4)
    f.lump(.44*l,0.,.138*l,.006*l,.006*l,.006*l,'Linterna',n=6)
    f.light(name.capitalize(),(-.33*l,-.7*b,.13*l),6.,.2,'ffe2b0')
    f.lump(-.4*l,0.,.16*l,.006*l,.006*l,.006*l,'Linterna',n=6)


def remolcador(x, d, rumbo, l, rng, tono='Azul', name='Remolcador'):
    """A stout harbour tug with tyres all round."""
    f = Frame(name,x,d,.02,rumbo)
    b = .36*l
    piel = casco(f,l,b,((-.5,.74,.115),(-.36,.95,.11),(-.1,1.,.115),(.14,.98,.13),(.32,.78,.155),(.44,.42,.178),(.5,.1,.19)),((.12,'Patente'),(.86,tono),
                (1.,'Blanco')),'Óxido',lanza=.02,calado=.05,regala='Negro',n_regala=5)
    cubierta_(f,-.12*l,.24*l,.105*l,.12*l,.25*l,'Blanco','Gris',.05*l)
    ventanas(f,-.1*l,.18*l,.105*l,.2*l,.045*l,5,hueco=.45)
    caseta(f,[(-.02*l,.082*l),(.12*l,.082*l),(.17*l,.045*l)],.25*l,[(-.02*l,.09*l),(.13*l,.09*l),(.19*l,.05*l)],.36*l,'Ventanal','Blanco')
    f.box(.075*l,0.,.37*l,.22*l,.2*l,.02*l,'Blanco')
    for s in (-1,1):
        f.tube((-.085*l,s*.075*l,.25*l),(-.085*l,s*.075*l,.42*l),.028*l,'Rojo',n=8)
        f.tube((-.085*l,s*.075*l,.42*l),(-.085*l,s*.075*l,.45*l),.029*l,'Negro',n=8)
        for i in range(7):
            f.lump(*piel(-.42+.13*i,.78,s,.012*l),.034*l,.014*l,.036*l,'Goma',n=8)
    f.lump(.485*l,0.,.13*l,.04*l,.1*l,.05*l,'Goma',n=8)
    f.tube((.05*l,0.,.38*l),(.02*l,0.,.66*l),.011*l,'Blanco',.006*l,n=5)
    f.box(.03*l,0.,.54*l,.015*l,.16*l,.012*l,'Gris claro')
    for z in (.5,.58,.67):
        f.lump((.05-.07*(z-.38)/.28)*l,0.,z*l,.013*l,.013*l,.013*l,'Linterna',n=5,bands=2)
    f.tube((-.24*l,-.05*l,.13*l),(-.24*l,.05*l,.13*l),.035*l,'Gris',n=8)
    g = f.child(name=name+' • gente')
    persona(g.child(-.36*l,.04*l,.112*l,40.),rng,.26)
    f.light(name,(-.1*l,-.24*l,.4*l),2.4,.1,'ffe2b0')


def practico(rng):
    """The pilot boat, orange above a dark hull, at speed."""
    x, d, rumbo, l, _ = flota['practico']
    f = Frame('Lancha del práctico',x,d,.05,rumbo)
    casco(f,l,.32*l,((-.5,.86,.11),(-.2,1.,.115),(.12,.94,.13),(.32,.62,.155),(.44,.26,.175),(.51,.02,.185)),((.2,'Patente'),(.86,'Azul marino'),
                (1.,'Blanco')),'Gris',lanza=.09,calado=.03,regala='Negro')
    caseta(f,[(-.26*l,.11*l),(.1*l,.11*l),(.24*l,.06*l)],.12*l,[(-.25*l,.1*l),(.02*l,.1*l),(.11*l,.055*l)],.27*l,'Naranja')
    ventanas(f,-.22*l,.05*l,.108*l,.215*l,.055*l,4,'Cristal',.75)
    f.face([(.105*l,-.085*l,.2*l),(.16*l,-.05*l,.2*l),(.12*l,-.045*l,.25*l),(.075*l,-.08*l,.25*l)],'Cristal')
    f.face([(.18*l,-.045*l,.19*l),(.18*l,.045*l,.19*l),(.135*l,.04*l,.25*l),(.135*l,-.04*l,.25*l)],'Cristal')
    f.box(-.07*l,0.,.278*l,.34*l,.2*l,.016*l,'Blanco')
    f.tube((-.1*l,0.,.285*l),(-.14*l,0.,.5*l),.01*l,'Blanco',n=4)
    f.box(-.12*l,0.,.4*l,.03*l,.14*l,.012*l,'Gris claro')
    f.lump(-.14*l,0.,.51*l,.013*l,.013*l,.013*l,'Linterna',n=5,bands=2)
    for s in (-1,1):
        f.line([(-.48*l,s*.12*l,.2*l),(.1*l,s*.14*l,.21*l),(.36*l,s*.08*l,.25*l),(.47*l,0.,.27*l)],.005*l,'Inox',n=3)
        for u,w in ((-.46,.12),(-.2,.13),(.1,.14),(.34,.085)):
            f.tube((u*l,s*w*l,.11*l),(u*l,s*w*l,.215*l),.004*l,'Inox',n=3)
    persona(f.child(-.36*l,0.,.112*l,120.,name='Práctico • gente'),rng,.3)


def vela(f, esquinas, bolsa, mat, m=9, k=6):
    """A bellied sail over four corners (tack, clew, peak, throat). bolsa is the draught along each axis."""
    a, b, c, d = [np.array(p,float) for p in esquinas]
    v = np.array(bolsa,float)
    def at(u, t):
        return tuple(((a*(1-u)+b*u)*(1-t)+(d*(1-u)+c*u)*t+v*sin(pi*u**.85)*(.25+.75*sin(pi*(.12+.8*t)))*(1.-.35*t)).tolist())
    grid = [[at(i/k,j/m) for i in range(k+1)] for j in range(m+1)]
    for j in range(m):
        for i in range(k):
            f.face([grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]],mat)


def velero(name, rng, tono='Blanco', liston='Azul marino', cerca=True, lado_=-1., foque='Lona'):
    """A sailing boat heeling in the easterly, main and jib full, two or three people in the cockpit."""
    x, d, rumbo, l, _ = flota[name]
    f = Frame('Veleros',x,d,.01,rumbo)
    # The whole boat leans away from the wind.
    q = radians(13.)*lado_
    e = f.d*cos(q)+f.z*sin(q)
    f.z = f.z*cos(q)-f.d*sin(q)
    f.d = e
    casco(f,l,.28*l,((-.5,.74,.12),(-.36,.92,.115),(-.16,1.,.112),(.06,.98,.115),(.25,.78,.128),(.4,.43,.145),(.51,.02,.165)),((.1,'Patente'),(.2,liston),(.86,tono),(1.,liston)),'Cubierta')
    caseta(f,[(-.1*l,.075*l),(.2*l,.06*l),(.29*l,.024*l)],.112*l,[(-.095*l,.062*l),(.14*l,.048*l),(.2*l,.02*l)],.16*l,'Blanco')
    mx, alto_ = .08*l, 1.28*l
    f.tube((mx,0.,.1*l),(mx,0.,alto_),.012*l,'Inox',.008*l,n=5)
    for s in (-1,1):
        f.line([(mx-.02*l,s*.13*l,.12*l),(mx,s*.08*l,.6*l),(mx,0.,1.22*l)],.0028*l,'Gris',n=3)
        f.tube((mx,0.,.6*l),(mx,s*.08*l,.6*l),.004*l,'Inox',n=3)
    v = -lado_
    f.tube((mx,0.,.23*l),(-.4*l,-.09*v*l,.24*l),.01*l,'Inox',n=5)
    m, k = (12,7) if cerca else (6,4)
    vela(f,((mx-.012*l,0.,.255*l),(-.39*l,-.09*v*l,.265*l),(mx-.05*l,-.01*v*l,1.25*l),(mx-.012*l,0.,1.25*l)),(-.01*l,-.07*v*l,0.),'Lona',m,k)
    vela(f,((.48*l,0.,.18*l),(-.02*l,-.12*v*l,.2*l),(mx+.03*l,-.01*v*l,1.1*l),(mx+.035*l,0.,1.1*l)),(0.,-.08*v*l,0.),foque,m-1,k-1)
    g = f.child(name='Veleros • gente')
    for i in range(3 if cerca else 2):
        sentado(g.child((-.22-.09*i)*l,(.07*v if i%2 else .03*v)*l,.1*l,90.+90.*v),rng,.3 if cerca else .24,.06)


def gaviota(f, w, batir=0.):
    """A gull on stiff wings."""
    f.lump(0.,0.,0.,.085*w,.23*w,.07*w,'Blanco',n=6)
    f.tube((0.,-.2*w,.01*w),(0.,-.31*w,-.005*w),.032*w,'Amarillo',.01*w,n=4)
    f.face([(-.05*w,.18*w,.0),(.05*w,.18*w,.0),(.075*w,.32*w,.0),(-.075*w,.32*w,.0)],'Blanco')
    a, b = .13+batir, .09+1.6*batir
    for s in (-1,1):
        f.face([(s*.05*w,-.1*w,.03*w),(s*.3*w,-.14*w,a*w),(s*.3*w,.03*w,(a-.01)*w),(s*.05*w,.1*w,.03*w)][::s],'Gris claro')
        f.face([(s*.3*w,-.14*w,a*w),(s*.44*w,-.05*w,b*w),(s*.42*w,.045*w,b*w),(s*.3*w,.03*w,(a-.01)*w)][::s],'Gris claro')
        f.face([(s*.44*w,-.05*w,b*w),(s*.55*w,.04*w,(b-.02)*w),(s*.42*w,.045*w,b*w)][::s],'Negro')


def redes(f, x, d, z, w, l, h, red, rng):
    """A heap of netting with its string of corks."""
    n, m = 12, 7
    ola = lambda a, b: .75+.5*float(bd._noise(np.array([a*2.3+x*3.]),np.array([b*2.7+d*5.]),17)[0])
    rows = [[(x+.5*w*cos(2*pi*i/n)*r*(1.+.12*sin(3*2*pi*i/n+x*9.)),d+.5*l*sin(2*pi*i/n)*r,z+h*(1.-r**2.2)*ola(cos(2*pi*i/n)*r,sin(2*pi*i/n)*r)) for i in range(n)] for r in [1.-j/m for j in range(m)]]
    for a,b in zip(rows,rows[1:]):
        for i in range(n):
            f.face([a[i],a[(i+1)%n],b[(i+1)%n],b[i]],red)
    c = rows[-1]
    f.face(c,red)
    for i in range(26):
        t = i/25
        a, r = 9.2*t, .88-.62*t
        p = (x+.5*w*r*cos(a),d+.5*l*r*sin(a))
        q = r
        f.lump(p[0],p[1],z+h*(1.-q**2.2)*ola(cos(a)*q,sin(a)*q)+.012,.035*(w/.9+.4)*.7,.035*(w/.9+.4)*.7,.026,'Corcho',n=6,bands=2)


def marinero(f, rng, h=.42, faena=True):
    """One of the crew in yellow or orange oilskins, bent over the work."""
    piel, ropa, bajo = rng.choice(('Piel','Piel morena')), rng.choice(('Amarillo','Naranja','Azul','Blanco')), rng.choice(('Amarillo','Naranja','Azul marino'))
    for s in (-1,1):
        f.tube((s*.07*h,.02*h,0.),(s*.055*h,.02*h,.46*h),.05*h,bajo,.06*h,n=5)
        f.box(s*.07*h,-.01*h,.02*h,.07*h,.13*h,.05*h,'Negro')
    e = -.13*h if faena else 0.
    f.tube((0.,.02*h,.44*h),(0.,e,.79*h),.1*h,bajo if ropa == 'Blanco' else ropa,.12*h,n=7)
    for s in (-1,1):
        f.tube((s*.12*h,e,.75*h),(s*.12*h,e-.16*h,.58*h),.034*h,ropa,n=4)
        f.tube((s*.12*h,e-.16*h,.58*h),(s*.06*h,e-.28*h,.6*h),.028*h,piel,n=4)
    cabeza(f,rng,0.,e*1.25,.88*h,h,piel,rng.choice(('Azul marino','Lona cruda','Rojo',None)))


def pesquero(rng):
    """The wooden fishing boat in blue and white, coming home with her nets heaped on deck and the crew at work."""
    x, d, rumbo, l, _ = flota['pesquero']
    f = Frame('Pesquero',x,d,.03,rumbo)
    b = .35*l
    sec = ((-.5,.6,.165),(-.44,.78,.158),(-.34,.92,.15),(-.2,1.,.143),(-.05,1.03,.141),(.1,1.,.146),(.22,.9,.16),(.32,.72,.182),(.41,.45,.212),(.47,.2,.24),(.52,.03,.262))
    piel = casco(f,l,b,sec,((.12,'Patente'),(.3,'Azul'),(.46,'Azul'),(.62,'Azul'),(.7,'Blanco'),(.86,'Blanco'),(1.,'Azul')),'Tabla',calado=.05,regala='Madera',n_regala=6)
    us = [p[0] for p in sec]
    for s in (-1,1):
        for q in (.2,.3,.4,.5,.62):                                           # the seams of the planks
            f.line([piel(u,q,s,.004) for u in us],.006,'Azul marino' if q < .6 else 'Rojo',n=3)
        # The bulwark goes on above the deck.
        for u0,u1 in zip(us,us[1:]):
            a, c = piel(u0,1.,s), piel(u1,1.,s)
            k = .034*l
            f.face([a,c,(c[0],c[1],c[2]+k),(a[0],a[1],a[2]+k)][::-s],'Blanco')
            f.face([a,c,(c[0],c[1]*.965,c[2]+k),(a[0],a[1]*.965,a[2]+k)][::s],'Blanco')
        f.line([(p[0],p[1],p[2]+.034*l) for p in (piel(u,1.,s) for u in us)],.0085*l,'Madera',n=6)
        for i in range(5):
            f.lump(*piel(-.36+.15*i,.62,s,.03),.032*l,.013*l,.034*l,'Goma',n=9,bands=4)
            p = piel(-.36+.15*i,1.,s,.03)
            f.tube((p[0],p[1],p[2]-.055*l),(p[0],p[1],p[2]+.03*l),.004*l,'Esparto',n=3)
        o = piel(.4,.78,s,.012)                                               # the hawse with its anchor
        f.lump(*o,.02*l,.008*l,.02*l,'Hierro',n=7,bands=2)
    # Wheelhouse abaft the middle, white with blue edges.
    z = .146*l
    caseta(f,[(-.36*l,.088*l),(-.13*l,.088*l),(-.1*l,.07*l)],z,[(-.36*l,.085*l),(-.13*l,.085*l),(-.108*l,.068*l)],.345*l,'Blanco')
    f.box(-.235*l,0.,.352*l,.3*l,.205*l,.016*l,'Azul')
    f.box(-.24*l,0.,.364*l,.26*l,.17*l,.01*l,'Blanco')
    for s in (-1,1):
        for u in (-.31,-.235,-.16):
            g = f.child(u*l,s*.0885*l,0.,90.+90.*s)
            panel(g,0.,-.004,.285*l,.056*l,.068*l,'Azul')
            panel(g,0.,-.01,.285*l,.045*l,.056*l,'Vidrio 3')
        f.box(-.24*l,s*.091*l,.215*l,.2*l,.006*l,.012*l,'Azul')
        f.lump(-.335*l,s*.1*l,.235*l,.026*l,.01*l,.026*l,'Naranja',n=9,bands=4)
        f.tube((-.36*l,s*.075*l,.37*l),(-.12*l,s*.075*l,.37*l),.0035*l,'Blanco',n=4)
    g = f.child(-.104*l,0.,0.,90.)
    for i in (-1,0,1):
        panel(g,i*.045*l,-.008,.29*l,.036*l,.055*l,'Vidrio 5')
    f.box(-.366*l,0.,.235*l,.006*l,.06*l,.165*l,'Azul')
    f.tube((-.3*l,.0,.37*l),(-.3*l,0.,.45*l),.02*l,'Rojo',n=8)
    f.tube((-.3*l,.0,.45*l),(-.31*l,0.,.47*l),.021*l,'Negro',n=8)
    f.lump(-.2*l,-.045*l,.385*l,.03*l,.03*l,.018*l,'Blanco',n=9,bands=4)
    # Foremast with its derrick, lamps and stays.
    f.tube((.06*l,0.,z),(.05*l,0.,.78*l),.014*l,'Madera',.009*l,n=7)
    f.box(.05*l,0.,.6*l,.012*l,.16*l,.012*l,'Madera')
    f.tube((.056*l,0.,.27*l),(-.12*l,.05*l,.6*l),.009*l,'Madera',.007*l,n=6)
    f.tube((.052*l,0.,.72*l),(-.12*l,.05*l,.6*l),.0025*l,'Hierro',n=3)
    f.tube((-.12*l,.05*l,.6*l),(-.06*l,.05*l,.33*l),.003*l,'Esparto',n=3)
    f.lump(-.06*l,.05*l,.32*l,.018*l,.012*l,.022*l,'Hierro',n=7)
    for a in ((.5*l,0.,.262*l),(-.36*l,.06*l,.36*l),(-.36*l,-.06*l,.36*l),(.02*l,.16*l,.18*l),(.02*l,-.16*l,.18*l)):
        f.tube((.05*l,0.,.76*l),a,.0025*l,'Hierro',n=3)
    for q in (-.07,.0,.07):
        f.lump(.05*l,q*l,.585*l,.011*l,.011*l,.014*l,'Linterna',n=6)
    f.lump(.05*l,0.,.79*l,.011*l,.011*l,.013*l,'Linterna',n=6)
    for i,t in enumerate((.18,.34,.5,.66,.82)):                               # small pennants along the forestay
        p = entre((.05*l,0.,.76*l),(.5*l,0.,.262*l),t)
        f.face([p,(p[0]-.02*l,p[1]-.05*l,p[2]-.012*l),(p[0]+.022*l,p[1],p[2]-.03*l)],('Rojo','Amarillo','Blanco','Celeste','Verde')[i])
    # Nets, corks, crates of fish, buoys and rope.
    r = f.child(name='Pesquero • redes')
    redes(r,.195*l,.01*l,.155*l,.21*l,.23*l,.115*l,'Red azul',rng)
    redes(r,-.425*l,0.,.15*l,.12*l,.2*l,.115*l,'Red ocre',rng)
    r.lump(-.04*l,-.09*l,z+.01*l,.05*l,.035*l,.025*l,'Red verde',rng,n=9,bands=4)
    for i in range(7):
        u, v, c = ((.075,-.105,0),(.02,-.115,0),(.02,-.115,1),(.075,.11,0),(.02,.115,0),(.02,.115,1),(-.035,.1,0))[i]
        r.box(u*l,v*l,z+.013*l+c*.026*l,.05*l,.036*l,.024*l,('Celeste','Blanco','Celeste','Naranja','Celeste','Blanco','Azul')[i])
        if c or i in (0,3):
            r.box(u*l,v*l,z+.0265*l+c*.026*l,.043*l,.029*l,.004*l,'Gris claro')
    for u,v,m in ((.33,.05,'Naranja'),(.345,-.04,'Rojo'),(.365,.015,'Amarillo'),(.31,-.075,'Naranja')):
        r.lump(u*l,v*l,.2*l,.02*l,.02*l,.024*l,m,n=8,bands=4)
    for k in range(3):
        torno(r,[(.185*l+.008*l*k,.028*l),(.193*l+.008*l*k,.028*l)],'Esparto',10,x=.4*l,d=0.)
    m = f.child(name='Pesquero • gente')
    marinero(m.child(.085*l,.04*l,z+.02*l,-92.),rng,.68)
    marinero(m.child(.3*l,-.075*l,.18*l,38.),rng,.66)
    marinero(m.child(.3*l,.085*l,.18*l,150.),rng,.66)
    marinero(m.child(-.03*l,-.035*l,z+.02*l,-150.),rng,.68)
    persona(m.child(.42*l,.0,.225*l,-70.),rng,.66)
    f.light('Pesquero',(.05*l,-.06*l,.5*l),7.,.1,'ffd9a0')
    f.light('Pesquero',(.2*l,.32*l,.4*l),7.,.12,'ffd9a0',(0.,0.,.15*l))
    bandera_en(f,'Bandera • pesquero',-.49*l,0.,.18*l,.62,.42)
    return f


def barca(f, l, rng, tonos=('Azul','Blanco','Rojo'), casetas=True, lejos_=False):
    """A small fishing boat at her berth."""
    a, b_, c = tonos
    casco(f,l,.36*l,((-.5,.66,.165),(-.35,.88,.152),(-.1,1.,.146),(.12,.98,.152),(.28,.78,.175),(.4,.48,.208),(.48,.18,.24),(.52,.03,.258)),((.12,'Patente'),(.6,a),(.8,b_),
                (1.,c)),'Tabla',calado=.04,regala='Madera',n_regala=4)
    if casetas:
        u = rng.choice((-.2,-.24,.12))
        caseta(f,[((u-.12)*l,.085*l),((u+.1)*l,.085*l)],.15*l,[((u-.115)*l,.08*l),((u+.085)*l,.08*l)],.35*l,'Blanco')
        f.box((u-.01)*l,0.,.36*l,.27*l,.2*l,.018*l,a)
        for s in (-1,1):
            panel(f.child((u-.01)*l,s*.086*l,0.,90.+90.*s),0.,-.004,.285*l,.13*l,.06*l,'Vidrio 3')
        k = f.child((u+.093)*l,0.,0.,90.)
        panel(k,0.,-.006,.285*l,.12*l,.06*l,'Vidrio 5')
        m = .16 if u < 0. else -.12
        f.tube((m*l,0.,.15*l),(m*l,0.,.72*l),.012*l,'Madera',.008*l,n=5)
        f.tube((m*l,0.,.3*l),((m-.2)*l,.03*l,.56*l),.007*l,'Madera',n=4)
        f.lump(m*l,0.,.73*l,.012*l,.012*l,.014*l,'Linterna',n=5,bands=2)
        for q in (.5,-.36):
            f.tube((m*l,0.,.7*l),(q*l,0.,.24*l),.0026*l,'Hierro',n=3)
    f.lump(-.4*l,0.,.18*l,.07*l,.1*l,.05*l,rng.choice(('Red azul','Red ocre','Red verde')),rng,n=8,bands=3)
    for i in range(3):
        f.lump((.26+.05*i)*l,(-.05,.05,0.)[i]*l,.2*l,.02*l,.02*l,.022*l,rng.choice(('Naranja','Amarillo','Rojo')),n=6)
    f.box(.02*l,.06*l,.165*l,.08*l,.06*l,.03*l,rng.choice(('Celeste','Blanco','Naranja')))


def delfines():
    """A small pod surfacing in the bay. Horizontal flukes, swept fins and a pale hourglass on each flank."""
    rng = Random(192)
    surface('Lomo','334559',.33)
    surface('Costado','84a4ad',.36)
    surface('Vientre','ead5aa',.41)
    # Stations along the spine, from the tail stock to the tip of the beak.
    estaciones = ((-.49,.012),(-.365,.028),(-.24,.052),(-.095,.083),(.038,.1),
                  (.176,.107),(.285,.096),(.336,.073),(.38,.038),(.47,.022),(.49,.005))
    for x,d,rumbo,l,h,cabeceo in manada:
        f = Frame('Delfines',x,d,0.,rumbo)
        def p(u,v,z=0.):
            return l*u,l*v,l*(z+h+cabeceo*u-.88*(u-.053)**2)
        def anillo(u,r):
            return [p(u,.87*r*cos(a),r*sin(a)) for a in (i*pi/6 for i in range(12))]
        for (u,r),(v,w) in zip(estaciones,estaciones[1:]):
            a,b = anillo(u,r),anillo(v,w)
            for i in range(12):
                j = (i+1)%12
                m = 'Lomo'
                if i in (7,8,9,10):
                    m = 'Blanco'
                elif i in (11,6,0,5) and v<.38:
                    m = 'Vientre' if u>.03 else 'Costado'
                f.face([a[i],a[j],b[j],b[i]],m)
        for s in (-1,1):
            f.lump(*p(.33,.061*s,.021),.012*l,.012*l,.011*l,'Negro',n=5,bands=2)
            f.face([p(.231,.062*s,-.03),p(.154,.091*s,-.033),p(.052,.216*s,-.125),
                    p(.148,.19*s,-.087)][::-s],'Lomo')
            f.face([p(-.42,0.),p(-.551,.16*s,-.032),p(-.542,.069*s,-.025),
                    p(-.489,0.,-.012)][::s],'Lomo')
            f.face([p(.066,0.,.077),p(-.024,.018*s,.135),p(-.132,0.,.218),
                    p(-.101,.017*s,.122),p(-.135,0.,.034)][::s],'Lomo')
        # A broken line of white spray at the entry and trailing drops.
        for i in range(17):
            t = rng.random()
            a = (-.38 if h>.1 else -.18)-t*.46
            b = rng.choice((-1,1))*(.06+t*.175)*rng.uniform(.6,1.4)
            r = rng.uniform(.012,.044)
            f.lump(a*l,b*l,.03+rng.random()**3*.19*(1.-t),r*1.35,r,r,'Blanco',n=5,bands=2)


def en_la_bahia(rng):
    delfines()
    catamaran(rng)
    x, d, rumbo, l, _ = flota['ferry']
    transbordador('Transbordador',x,d,rumbo,l,rng,'Azul','Azul')
    granelero(rng)
    petrolero('petrolero',rng)
    petrolero('mercante',rng,'Verde oscuro')
    x, d, rumbo, l, _ = flota['remolcador']
    remolcador(x,d,rumbo,l,rng)
    practico(rng)
    pesquero(rng)
    velero('vela 1',rng,'Blanco','Azul marino')
    velero('vela 2',rng,'Blanco','Rojo',foque='Lona cruda')
    velero('vela 3',rng,'Celeste','Azul marino')
    velero('vela 4',rng,'Blanco','Turquesa',lado_=1.)
    velero('vela 5',rng,'Blanco','Azul marino',False)
    g = Frame('Gaviotas')
    x, d, *_ = flota['pesquero']
    for i in range(17):                                                       # the gulls follow the fishing boat
        a = rng.uniform(.2,3.3)
        r = rng.uniform(.8,5.2)
        g_ = g.child(x+r*cos(a)*.95+1.4,d+rng.uniform(-1.2,1.6),rng.uniform(1.6,4.),rng.uniform(20.,110.))
        gaviota(g_,rng.uniform(.66,.84),rng.uniform(-.1,.12))
    for u,top,z,w in ((-3.4,.76,2.4,.8),(-6.6,.67,2.8,.7),(6.2,.77,1.9,.8),(8.2,.74,2.2,.75),(11.6,.62,3.,.7),(16.2,.66,2.6,.7),(-12.6,.66,2.7,.7),(-15.4,.75,2.1,.75),
                (-10.4,.79,1.7,.8),(4.4,.8,1.6,.85),(13.2,.58,2.6,.65),
                      (-1.6,.81,1.8,.9),(.9,.835,1.5,.95),(-4.8,.835,1.7,.9),(-12.2,.7,2.4,.7),(18.8,.6,3.,.65)):
        x, d = punto(u,top,z)
        gaviota(g.child(x,d,z,rng.uniform(20.,130.)),w*rng.uniform(.9,1.05),rng.uniform(-.1,.12))


# --- The quays of the town and the fishing harbour -------------------------------------------------------------

def coche(f, rng, tono=None):
    """A small car, its front towards +x."""
    m = tono or rng.choice(('Blanco','Blanco','Gris claro','Rojo','Azul','Negro','Celeste','Granate'))
    f.box(0.,0.,.105,.62,.26,.11,m)
    caseta(f,[(-.24,.12),(.16,.12)],.16,[(-.17,.1),(.06,.1)],.25,'Cristal',m)
    for x in (-.19,.19):
        for e in (-1,1):
            f.tube((x,e*.1,.06),(x,e*.137,.06),.06,'Goma',n=8)
    for e in (-.08,.08):
        f.box(.311,e,.12,.01,.05,.035,'Linterna')
        f.box(-.311,e,.12,.01,.05,.035,'Baliza roja')


def paseo(way, rng):
    """Palms, lamps, cars and people along the road by the water, the ferry at her berth and the pier of the fishing boats."""
    linea_ = [p for p in way if p[0] > -28.]
    palmas = Frame('Paseo • troncos')
    ultimo = -99.
    for i,(x,d,p,q) in enumerate(linea_):
        s = .8*i
        if x < -12.9 and i%3 == 1:
            a, b = x+.8*q, d-.8*p                                              # palms on the side of the water
            torno(palmas,[(nivel,.15),(nivel+.05,.15)],'Piedra',8,x=a,d=b)
            palmera(palmas.child(a,b,nivel,rng.uniform(0.,360.)),rng.uniform(1.9,2.6),rng,x > -19.,i%2 == 0)
        if x < -12.9 and i%6 == 4:
            farola(Frame('Paseo • farolas',x+.72*q,d-.72*p,nivel,degrees(atan2(q,p))),1.35,2,True,6.)
        if d > 14. and i%4 == 0 and d < 30.:                                   # and along the fence of the port
            a, b = x-.78*q, d+.78*p
            palmera(palmas.child(a,b,nivel,rng.uniform(0.,360.)),rng.uniform(1.6,2.3),rng,False,i%8 == 0)
    k = Frame('Paseo • coches')
    for i in range(1,len(linea_)-1,3):
        x, d, p, q = linea_[i]
        s = rng.choice((-1,1))
        coche(k.child(x+s*.22*q,d-s*.22*p,nivel+.006,degrees(atan2(q,p))+(0. if s > 0 else 180.)),rng)
    b = k.child(-19.8,10.18,nivel+.006,4.)                                      # a town bus
    b.box(0.,0.,.3,1.5,.36,.46,'Blanco')
    b.box(0.,0.,.17,1.51,.365,.12,'Verde')
    b.box(0.,0.,.38,1.505,.366,.17,'Cristal')
    for x in (-.5,-.25,0.,.25,.5):
        b.box(x,0.,.38,.03,.37,.17,'Blanco')
    for x in (-.45,.48):
        for e in (-1,1):
            b.tube((x,e*.13,.08),(x,e*.187,.08),.08,'Goma',n=8)
    g = Frame('Paseo • gente')
    grupos = []
    for x,d,p,q in linea_[::2]:
        if x < -12.6 and rng.random() < .8:
            t = rng.choice((.72,1.02,-.85))
            grupos.append((x+t*q,d-t*p,nivel,rng.choice((1,2,2,3))))
    gente(g,grupos,rng)
    m = Frame('Muelle • bolardos')
    for x in np.arange(-28.6,-12.4,1.45).tolist():
        d = float(np.interp(x,[p[0] for p in frente[:4]],[p[1] for p in frente[:4]]))
        m.tube((x,d+.2,nivel),(x,d+.2,nivel+.13),.05,'Negro',.065,n=7)
    f = Frame('Quay coping')
    f.face([(-48.,6.2,nivel+.004),(-17.,8.4,nivel+.004),(-17.02,8.58,nivel+.004),(-48.,6.38,nivel+.004)],'Sillar')
    f.face([(-17.,8.4,nivel+.004),(*explanada[3],nivel+.004),(explanada[3][0]-.08,explanada[3][1]+.17,nivel+.004),(-17.02,8.58,nivel+.004)],'Sillar')
    # The ferry at the quay, with cars that wait for her.
    transbordador('Transbordador del muelle',-14.05,8.86,204.3,5.7,rng,'Rojo','Rojo',False)
    for i in range(5):
        coche(k.child(-13.6+.33*i,10.62+.15*i-.33,nivel,114.),rng)


def darsena(rng):
    """The fishing harbour: a wooden pier with boats on both sides, huts, nets and crates on the quay."""
    f = Frame('Pantalán')
    a, b = (-21.9,8.0), (-20.9,1.5)
    t = degrees(atan2(b[1]-a[1],b[0]-a[0]))
    g = f.child(*a,0.,t)
    l = hypot(b[0]-a[0],b[1]-a[1])
    g.box(.5*l,0.,nivel-.03,l,.72,.06,'Madera')
    for i in range(27):
        g.box((i+.5)*l/27,0.,nivel+.006,l/27-.05,.76,.02,'Tabla' if i%4 else 'Cubierta')
    for i in range(7):
        for e in (-.34,.34):
            g.tube((.4+i*(l-.6)/6,e,-.6),(.4+i*(l-.6)/6,e,nivel+.2),.05,'Madera',n=6)
    tonos = (('Azul','Blanco','Rojo'),('Blanco','Azul','Azul'),('Verde','Blanco','Amarillo'),('Rojo','Blanco','Azul'),('Celeste','Blanco','Azul marino'),
                ('Blanco','Verde','Verde'),('Azul marino','Blanco','Amarillo'),('Blanco','Rojo','Rojo'),('Azul','Amarillo','Blanco'))
    puestos = []
    for i in range(3):
        for e in (-1,1):
            u = 1.35+2.*i
            puestos.append((*(entre(a,b,u/l)),e,rng.uniform(1.7,2.15)))
    for i,(x,d,e,q) in enumerate(puestos):
        # Moored stern to the pier.
        r = t+90.*e
        x, d = x+cos(radians(r))*(.5+.5*q), d+sin(radians(r))*(.5+.5*q)
        barca(Frame('Barcas • amarradas',x,d,.0,r+rng.uniform(-5.,5.)),q,rng,tonos[i],i != 3)
    barca(Frame('Barcas • amarradas',-20.8,.05,.0,t+100.),2.5,rng,tonos[6])
    for i,(x,q) in enumerate(((-26.6,2.),(-17.9,1.9))):
        d = float(np.interp(x,[p[0] for p in frente[:4]],[p[1] for p in frente[:4]]))
        barca(Frame('Barcas • amarradas',x,d-.52,.0,184.+rng.uniform(-3.,3.)),q,rng,tonos[7+i])
    k = Frame('Muelle pesquero')
    for i in range(4):                                                          # the huts of the boat owners
        h = k.child(-20.4+.62*i,8.98+.045*i,nivel,4.)
        h.box(0.,0.,.27,.54,.46,.54,'Cal')
        panel(h,0.,-.236,.2,.2,.36,('Azul','Verde','Rojo','Azul')[i])
        dos_aguas(h,.54,.46,.54,.5,tejas[i%3],'Cal',.05,-.23)
    r = Frame('Muelle pesquero • redes')
    for x,d,w,m in ((-23.4,8.5,.95,'Red azul'),(-24.7,8.4,.8,'Red ocre'),(-18.5,8.75,.7,'Red verde'),(-25.8,8.25,.7,'Red azul')):
        redes(r.child(0.,0.,nivel),x,d,0.,w,.6*w,.2,m,rng)
    for i in range(16):
        x = rng.uniform(-26.4,-17.4)
        d = float(np.interp(x,[-48.,-17.],[6.2,8.4]))+rng.uniform(.4,.75)
        for c in range(rng.choice((1,2,3))):
            r.box(x,d,nivel+.045+.085*c,.22,.15,.08,rng.choice(('Celeste','Blanco','Azul','Naranja')))
    for x,d,giro in ((-23.2,8.02,60.),(-24.5,7.98,200.),(-21.6,5.6,100.),(-21.2,3.2,-60.),(-18.9,8.45,150.)):
        persona(Frame('Muelle pesquero • gente',x,d,nivel,giro),rng,.34)
    farola(Frame('Paseo • farolas',-21.15,3.4,nivel,90.),1.3,1,True,5.)


# --- The rocky point of San García --------------------------------------------------------------------------------

torre_ = 12.4, -28.2                    # the stump of the watch-tower
pescadores_ = (-1.5,-47.),(1.5,-45.7),(3.6,-42.2),(6.2,-37.5),(8.7,-29.4),(10.3,-24.3),(14.6,-21.),(-16.2,-33.2),(-18.6,-31.8)


def pita(f, r, rng, flor=False):
    """An agave: a rosette of thick grey-green leaves with dark tips, sometimes with its tall stem of yellow plates."""
    g = f.child(name='Terrace flowers • pitas')
    n = 19
    for i in range(n):
        a, y = 2.39996*i+rng.uniform(-.1,.1), i/(n-1.)
        u, v = cos(a), sin(a)
        l, sube, w = r*(1.05-.42*y), .22+1.15*y, .15*r*(1.-.3*y)
        cae = .3*(1.-y)
        def at(t, e, hondo=0.):
            q = l*t*(1.-.12*y)
            z = .03+l*(sube*t-cae*t*t)-hondo*w*.42
            return q*u-e*w*v, q*v+e*w*u, z
        tono_ = 'Pita %d'%min(6,int(.6+3.4*y+rng.random()*1.5))
        for s in (-1,1):
            g.face([at(0.,0.,1.),at(.45,0.,1.),at(.45,s,0.),at(0.,.7*s,0.)][::s],tono_)
            g.face([at(.45,0.,1.),at(1.,0.),at(.45,s,0.)][::s],tono_)
    if flor:
        h = 4.3*r
        ladeo = -.06*h
        g.tube((0.,0.,0.),(ladeo*.3,0.,.6*h),.05*r,'Pita 1',.036*r,n=6)
        g.tube((ladeo*.3,0.,.6*h),(ladeo,0.,h),.036*r,'Pita 2',.015*r,n=5)
        for i in range(13):
            a, t = 2.39996*i, .5+.5*i/13
            k = r*(.72-.5*(t-.5)*1.7)
            x, z = ladeo*(.3+.7*(t-.6)/.4 if t > .6 else .5*t), h*t
            p = (x+k*cos(a),k*sin(a),z+.24*r)
            g.tube((x,0.,z),p,.016*r,'Pita 2',n=3)
            g.lump(*p[:2],p[2]+.05*r,.2*r,.2*r,.075*r,rng.choice(('Retama 2','Retama 3','Retama 1','Pita 5')),rng,n=7,bands=3)


def chumbera(f, r, rng):
    """A prickly pear: flat pads that grow out of each other, with red and yellow fruit along their edges."""
    g = f.child(name='Terrace flowers • chumberas')
    def pala(x, d, z, a, tilt, s, depth):
        c, q, n = cos(a), sin(a), 9
        up = (sin(tilt)*c,sin(tilt)*q,cos(tilt))
        ring = []
        for i in range(n):
            t = 2*pi*i/n
            u, w = .6*s*sin(t), s*(1.-cos(t))*.92
            ring.append((x-u*q+w*up[0],d+u*c+w*up[1],z+w*up[2]))
        o = (.09*s*cos(tilt)*c,.09*s*cos(tilt)*q,-.09*s*sin(tilt))
        front, back = [tuple(p+e for p,e in zip(v,o)) for v in ring], [tuple(p-e for p,e in zip(v,o)) for v in ring]
        g.shape(front+back,[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],rng.choice(('Pita 0','Pita 0','Pita 1','Monte 2','Ficus 5')))
        for i in range(2,n-1):
            if depth == 0 and rng.random() < .6:
                g.lump(*ring[i],.1*s,.1*s,.15*s,rng.choice(('Rojo','Naranja','Flor 0','Amarillo')),n=5,bands=3)
        if depth:
            for k in rng.sample((3,4,5,6),2):
                pala(*ring[k],a+rng.uniform(-.7,.7),tilt+rng.uniform(-.5,.5),s*rng.uniform(.72,.92),depth-1)
    for i in range(7):
        a = 2.39996*i+rng.uniform(-.3,.3)
        q = .75*r*sqrt((i+.4)/7.)
        pala(q*cos(a),q*sin(a),-.03,a,rng.uniform(.1,.5),r*rng.uniform(.2,.25),2)


def retama(f, r, rng, flor=True):
    """A bush of broom: a sheaf of thin green shoots with small yellow flowers along their ends."""
    g = f.child(name='Crown clusters • retamas')
    first = len(g.parts.faces)
    for i in range(3):
        a = 2.4*i+rng.random()
        s = r*rng.uniform(.4,.5)
        g.spray(.34*r*cos(a),.34*r*sin(a),.42*r,s,s,.8*s,'Monte %d'%rng.randint(2,3),rng,n=6)
    n = 96
    for i in range(n):
        a, c = 2.39996*i, sqrt((i+.5)/n)
        lean, l = 1.22*c, r*rng.uniform(.98,1.24)
        o, u, h = .2*r*c, l*sin(lean), l*cos(lean)*1.02
        x, d = o*cos(a), o*sin(a)
        leaf(g,(x,d,.04*r),u,.022*r,a,h,'Monte %d'%rng.randint(3,5))
        for t in (.52,.66,.8,.92,1.):
            q = u*t+rng.uniform(-.04,.04)*r
            leaf(g,(x+q*cos(a)-.04*r,d+q*sin(a),.04*r+h*t),.125*r,.046*r,rng.uniform(0.,6.28),rng.uniform(-.03,.06)*r,'%s %d'%(('Retama',rng.choice((2,3,3,4,4,5))) if flor or t > .95 and i%3 == 0 else ('Monte',rng.randint(4,6))))
    g.finish_crown(first)


def palmito(f, r, rng):
    """A dwarf fan palm, the only palm that grows wild on this coast."""
    g = f.child(name='Terrace flowers • palmitos')
    for i in range(12):
        a, y = 2.39996*i, i/11.
        k, z = r*(.75-.5*y), r*(.25+.75*y)
        c, s = cos(a), sin(a)
        f.tube((0.,0.,.02),(.6*k*c,.6*k*s,z*.8),.012*r,'Palma 2',n=3)
        o = (.6*k*c,.6*k*s,z*.8)
        for j in range(7):
            b = a+(j-3)*.34
            l = .52*r*(1.-.04*(j-3)**2)
            u, v = cos(b), sin(b)
            w = .055*r
            g.face([o,(o[0]+.55*l*u-w*v,o[1]+.55*l*v+w*u,o[2]+.2*l),(o[0]+l*u,o[1]+l*v,o[2]+.12*l),(o[0]+.55*l*u+w*v,o[1]+.55*l*v-w*u,o[2]+.2*l)],'Palma %d'%rng.randint(2,5))


def torre_vigia(rng):
    """What is left of a round watch-tower of golden rubble, its crown broken off at a slant."""
    x, d = torre_
    f = Frame('Torre vigía',x,d,costa_en(x,d))
    n, r = 26, 1.02
    alto_ = [1.72+.34*sin(2*pi*i/n+2.6)+.1*sin(3*2*pi*i/n)+rng.uniform(-.09,.09) for i in range(n)]
    def at(i, z, q):
        a = 2*pi*i/n
        return q*cos(a), q*sin(a), z
    for i in range(n):
        j = (i+1)%n
        for (z0,q0),(z1,q1) in (((-.8,1.2),(.18,1.14)),((.18,1.14),(.2,1.08))):
            f.face([at(i,z0,q0*r),at(j,z0,q0*r),at(j,z1,q1*r),at(i,z1,q1*r)],'Mampuesto')
        f.face([at(i,.2,1.08*r),at(j,.2,1.08*r),at(j,alto_[j],.98*r),at(i,alto_[i],.98*r)],'Mampuesto')
        f.face([at(j,-.2,.66*r),at(i,-.2,.66*r),at(i,alto_[i]-.04,.66*r),at(j,alto_[j]-.04,.66*r)],'Mampuesto')
        f.face([at(i,alto_[i],.98*r),at(j,alto_[j],.98*r),at(j,alto_[j]-.04,.66*r),at(i,alto_[i]-.04,.66*r)],'Mampuesto')
    f.face([at(i,.35,.68*r) for i in range(n)],'Mampuesto')
    g = f.child(0.,0.,0.,14.).child(0.,-1.075*r)
    arco(g,0.,.62,.26,.36,'Sombra',n=6,marco='Sillar',borde=.07)
    for a,z in ((62.,1.1),(-48.,.95)):
        f.child(0.,0.,0.,a).box(0.,-1.05*r,z,.09,.08,.22,'Sombra')
    p = Frame('Torre vigía • sillares')
    for i in range(26):                                                         # fallen stones round its foot
        a, q = rng.uniform(0.,2*pi), rng.uniform(1.25,2.4)
        u, v, s = x+q*cos(a), d+q*sin(a), rng.uniform(.09,.22)
        p.child(u,v,costa_en(u,v)+.25*s,rng.uniform(0.,90.)).box(0.,0.,0.,1.4*s,s,.9*s,rng.choice(('Sillar','Mampuesto','Roca')))
    f.light('Torre vigía',(-1.9,-1.9,.4),24.,.4,'ffc58a',(0.,0.,1.3))


def pescador(x, d, giro, rng, h=.6, silla=False, cana=2.1, sedal=(2.6,-.2), farol=False):
    """An angler with a long rod over the water, a bucket and a box at the feet. giro: the way the angler looks."""
    z = costa_en(x,d)
    f = Frame('San García • pescadores',x,d,z,giro)                            # local -d is towards the water
    if silla:
        f.box(0.,.1,.2*h/.6,.26,.26,.03,rng.choice(('Azul','Verde','Rojo')))
        for a in (-.11,.11):
            for b in (0.,.2):
                f.tube((a,b,0.),(a,b,.2*h/.6),.01,'Inox',n=3)
        f.box(0.,.24,.34*h/.6,.26,.02,.2,'Azul')
        sentado(f.child(0.,.12,0.),rng,h,.21*h/.6,None,.1)
        mano = (.05,-.16*h/.6,.42*h/.6)
    else:
        persona(f,rng,h,True)
        mano = (.03,-.25*h,.6*h)
    punta = (mano[0]+rng.uniform(-.1,.1),mano[1]-.74*cana,mano[2]+.62*cana)
    cola = (mano[0],mano[1]+.12*cana,mano[2]-.11*cana)
    medio_ = tuple(p+(q-p)*.55 for p,q in zip(mano,punta))
    medio_ = (medio_[0],medio_[1],medio_[2]+.035*cana)
    f.tube(cola,mano,.014,'Negro',n=4)
    f.tube(mano,medio_,.012,'Naranja grúa',.009,n=4)
    f.tube(medio_,punta,.009,'Blanco',.004,n=3)
    f.lump(mano[0],mano[1]+.02,mano[2]-.05,.035,.035,.035,'Gris',n=6)
    agua_ = (punta[0],punta[1]-sedal[0]*.35,-z)
    f.tube(punta,agua_,.0035,'Blanco',n=3)
    f.lump(*agua_[:2],agua_[2]+.03,.035,.035,.045,'Rojo',n=6)
    if farol:                                                                   # a lantern for the night
        torno(f,[(0.,.07),(.03,.07)],'Gris',8,x=-.34,d=-.08)
        torno(f,[(.03,.05),(.15,.05)],'Linterna',8,x=-.34,d=-.08)
        torno(f,[(.15,.065),(.2,.03)],'Gris',8,x=-.34,d=-.08)
        f.light('San García • farol',(-.34,-.3,.34),4.5,.08,'ffcf8c')
    # The bucket and the box stand on dry rock beside the angler.
    t, e = radians(giro), rng.uniform(.0,.2)
    def junto(a, b):
        u, v = x+a*cos(t)-b*sin(t), d+a*sin(t)+b*cos(t)
        return f.child(a,b,costa_en(u,v)-z), en_charca(u,v)
    for c in rng.sample((-1,1),2):
        (g,_), (k,mojado) = junto(c*.42,e), junto(c*.7,e+.12)
        if mojado:
            continue
        torno(g,[(-.05,.07),(.17,.1)],rng.choice(('Azul','Blanco','Rojo','Verde')),9)
        k.box(0.,0.,.07,.34,.2,.22,rng.choice(('Verde oscuro','Azul marino','Naranja')))
        k.box(0.,0.,.19,.35,.21,.03,'Blanco')
        break


def rocas(rng):
    """Slabs and blocks broken from the beds, dark and wet at the waterline."""
    f = Frame('San García • rocas')
    px, pd = np.array(orilla).T
    n = 0
    while n < 120:
        x = rng.uniform(-21.,21.)
        d = float(np.interp(x,px,pd))+rng.uniform(-1.5,.75)
        z = costa_en(x,d)
        if -12.6 < x < -4.4 or z > .55 or z < -.75 or any(hypot(x-a,d-b) < .75 for a,b in pescadores_):
            continue
        n += 1
        # A slab lies in the direction of the beds and dips like them.
        r = rng.choice((.13,.17,.2,.26,.36))*rng.uniform(.85,1.2)
        g = f.child(x,d,z-.1,degrees(rumbo_estrato)+rng.uniform(-24.,24.))
        a, b, h = r*rng.uniform(1.3,2.3), r*rng.uniform(.7,1.05), r*rng.uniform(.45,.95)
        m, dip, cae = 7, rng.uniform(.1,.34), rng.uniform(-.14,.14)
        base_ = [(a*cos(2*pi*(i+.5)/m)*rng.uniform(.8,1.15),b*sin(2*pi*(i+.5)/m)*rng.uniform(.8,1.15)) for i in range(m)]
        k = [rng.uniform(.74,.94) for _ in range(m)]
        abajo = [(u*1.1,v*1.1,-.25) for u,v in base_]
        medio_ = [(u,v,.13) for u,v in base_]
        arriba = [(u*q,v*q,.13+h+dip*v+cae*u) for (u,v),q in zip(base_,k)]
        c = abajo+medio_+arriba
        seca = rng.choice(('Roca','Roca','Roca clara'))
        g.shape(c,[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)],'Roca mojada')
        g.shape(c,[(m+i,m+(i+1)%m,2*m+(i+1)%m,2*m+i) for i in range(m)]+[tuple(range(2*m,3*m))],seca if z > -.3 else 'Roca mojada')


def cornisa_de_roca(rng):
    """The broken edge of the terrace: beds of sandstone that stand out of the bank above the ledges and the beach."""
    f = Frame('San García • rocas')
    px, pd = np.array(talud).T
    n = 0
    for _ in range(1500):
        x = rng.uniform(-24.,24.)
        d = float(np.interp(x,px,pd))+rng.uniform(-.45,1.05)
        if n > 104 or not en_cuadro(x,d,1.5) or abs(float(lejos_de(np.array([[x]]),np.array([[d]]),talud)[0,0])) > .75 or hypot(x-torre_[0],d-torre_[1]) < 1.6 or _costa('camino',x,d) < .8:
            continue
        if -12.6 < x < -3. and d < -55. and rng.random() < .6:
            continue
        n += 1
        r = rng.choice((.22,.28,.36,.48))*rng.uniform(.85,1.15)
        z = costa_en(x,d)
        g = f.child(x,d,z-.16,degrees(rumbo_estrato)+rng.uniform(-30.,30.))
        a, b, h, m = r*rng.uniform(1.2,2.1), r*rng.uniform(.7,1.05), r*rng.uniform(.5,.95), 7
        dip, cae = rng.uniform(.05,.3), rng.uniform(-.12,.12)
        base_ = [(a*cos(2*pi*(i+.5)/m)*rng.uniform(.8,1.15),b*sin(2*pi*(i+.5)/m)*rng.uniform(.8,1.15)) for i in range(m)]
        k = [rng.uniform(.76,.95) for _ in range(m)]
        c = [(u*1.08,v*1.08,-.3) for u,v in base_]+[(u,v,.1+.5*h) for u,v in base_]+[(u*q,v*q,.1+h+dip*v+cae*u) for (u,v),q in zip(base_,k)]
        g.shape(c,[(m*j+i,m*j+(i+1)%m,m*j+m+(i+1)%m,m*j+m+i) for j in (0,1) for i in range(m)]+[tuple(range(2*m,3*m))],rng.choice(('Roca','Roca','Roca clara')))


def chiringuito(rng):
    """A small beach bar with a thatched roof, three tables and a string of lamps."""
    x, d = -11.6, -55.2
    f = Frame('Cala • chiringuito',x,d,costa_en(x,d)+.05,14.)
    prisma(f,[(-.95,-.5),(.95,-.5),(.95,.5),(-.95,.5)],-.4,.1,'Madera','Cubierta')
    prisma(f,[(-.8,-.05),(.8,-.05),(.8,.42),(-.8,.42)],.1,1.05,'Blanco')
    f.box(0.,-.07,.72,1.3,.03,.44,'Sombra')
    f.box(0.,-.16,.48,1.5,.24,.05,'Madera')
    f.box(0.,-.08,.3,1.56,.02,.34,'Celeste')
    for u in (-.45,-.1,.25,.55):
        f.lump(u,-.12,.6,.05,.05,.08,rng.choice(('Naranja','Amarillo','Verde','Rojo')),n=6)
    cuatro_aguas(f,1.9,1.15,1.12,.62,'Esparto',.18,0.,-.55)
    for s in (-1,1):
        f.tube((s*.9,-.48,0.),(s*.9,-.48,1.12),.035,'Madera',n=6)
    persona(f.child(.1,.1,.12,0.),rng,.56)
    persona(f.child(-.5,-.62,0.,170.),rng,.56)
    for u,v in ((-1.9,-.7),(1.9,-.9),(.3,-1.7)):
        z = costa_en(x+u,d+v)-costa_en(x,d)-.05
        g = f.child(u,v,z)
        g.tube((0.,0.,-.1),(0.,0.,1.02),.025,'Madera',n=5)
        torno(g,[(.86,.62),(1.06,.34),(1.24,.03)],'Esparto',12)
        torno(g,[(.3,.24),(.33,.24)],'Blanco',10)
        for a in (30.,150.,270.):
            h = g.child(0.,0.,0.,a+rng.uniform(-15.,15.))
            h.box(0.,-.42,.1,.17,.17,.2,'Azul')
            if rng.random() < .7:
                sentado(h.child(0.,-.42,0.,180.),rng,.54,.2)
    filo = [(-.95,-.62,1.2),(-1.9,-.7,1.3),(-.8,-1.35,1.12),(.3,-1.7,1.3),(1.2,-1.4,1.12),(1.9,-.9,1.3),(.95,-.62,1.2)]
    for p,q in zip(filo,filo[1:]):
        way = [(p[0]+(q[0]-p[0])*t/6,p[1]+(q[1]-p[1])*t/6,p[2]+(q[2]-p[2])*t/6-.16*sin(pi*t/6)) for t in range(7)]
        f.line(way,.008,'Negro',n=3)
        for o in way[1:-1]:
            f.lump(o[0],o[1],o[2]-.04,.035,.035,.045,'Bombilla',n=5,bands=2)
    f.light('Cala • luces',(-.9,-1.3,1.05),14.,.3,'ffc27c')
    f.light('Cala • luces',(1.1,-1.3,1.05),14.,.3,'ffc27c')


def playa(rng):
    """The small sandy cove with bathers and parasols."""
    f = Frame('Cala • sombrillas')
    g = Frame('Cala • gente')
    puestos = []
    telas = (('Rojo','Lona'),('Azul','Lona'),('Amarillo','Lona'),('Turquesa','Lona'),('Naranja','Amarillo'),('Verde','Lona'),('Celeste','Lona'),('Rosa','Lona'),
                ('Lila','Lona'),('Azul','Amarillo'),('Rojo','Lona'))
    sitios = [(-6.7,-46.9),(-8.5,-46.3),(-10.3,-46.),(-7.6,-48.6),(-9.5,-48.4),(-11.5,-47.6),(-6.5,-50.5),(-8.6,-51.),(-10.7,-50.4),(-12.3,-51.3),(-7.4,-53.4)]
    for (x,d),t in zip(sitios,telas):
        x, d = x+rng.uniform(-.2,.2), d+rng.uniform(-.2,.2)
        z = costa_en(x,d)
        s = f.child(x,d,z,rng.uniform(0.,90.))
        q = radians(rng.uniform(4.,11.))
        s.x, s.z = s.x*cos(q)+s.z*sin(q), s.z*cos(q)-s.x*sin(q)                # stuck into the sand at a slant
        sombrilla(s,.72,*t,1.02,10)
        puestos.append((x,d))
        for k in range(rng.choice((1,2,2,3))):
            a = rng.uniform(.4,2.7)+2.1*k
            u, v = x+.78*cos(a), d+.62*sin(a)
            banista(g.child(u,v,costa_en(u,v),rng.uniform(-60.,60.)+(180. if rng.random() < .4 else 0.)),rng,rng.choice(('tumbado','sentado','tumbado','sentado')),.56)
        if rng.random() < .7:
            u, v = x+rng.uniform(.3,.5), d-rng.uniform(.2,.5)
            f.child(u,v,costa_en(u,v),rng.uniform(0.,90.)).box(0.,0.,.09,.26,.18,.18,rng.choice(('Azul','Rojo','Verde','Celeste')))
    for x,d,p in ((-7.6,-45.5,'pie'),(-9.6,-44.7,'pie'),(-9.9,-44.85,'pie'),(-6.2,-45.3,'pie'),(-11.4,-45.6,'pie'),(-8.6,-43.4,'agua'),(-10.2,-42.5,'agua'),(-6.8,-43.,'agua'),
                (-9.1,-41.7,'agua'),(-7.6,-42.3,'agua'),(-5.6,-42.5,'agua')):
        banista(g.child(x,d,costa_en(x,d) if p == 'pie' else -.02,rng.uniform(0.,360.)),rng,p,.58)
    b = Frame('Cala • barca',-12.9,-48.9,costa_en(-12.9,-48.9)+.1,62.)          # a small boat pulled up on the sand
    casco(b,1.9,.72,((-.5,.7,.2),(-.3,.92,.19),(0.,1.,.19),(.25,.8,.21),(.42,.42,.25),(.52,.03,.29)),((.55,'Celeste'),(.75,'Blanco'),(1.,'Rojo')),'Tabla',calado=.04,regala='Madera')
    b.box(-.2,0.,.36,.12,.62,.03,'Madera')
    b.box(.3,0.,.38,.12,.52,.03,'Madera')
    for s in (-1,1):
        b.tube((-.6,s*.12,.42),(.75,s*.2,.44),.016,'Madera',n=4)


def banista(f, rng, pose, h=.4, toalla=True):
    """Someone in a swimsuit: lying or sitting on a towel, standing, or up to the waist in the sea."""
    if pose != 'tumbado':
        h *= rng.choice((.66,.92,1.,1.,1.06))
    k = h/.4
    piel, traje, ella = rng.choice(pieles), rng.choice(trajes), rng.random() < .5
    if pose in ('tumbado','sentado') and toalla:
        f.box(0.,0.,.012,.27*k,.6*k,.02,rng.choice(trajes))
        for d in (-.19,.19):
            f.box(0.,d*k,.016,.28*k,.05*k,.02,rng.choice(('Blanco','Lona cruda','Amarillo')))
    if pose == 'tumbado':
        f.lump(0.,.06*k,.05*k,.07*k,.12*k,.04*k,traje if ella else piel,n=6)
        f.lump(0.,-.06*k,.045*k,.065*k,.06*k,.036*k,traje,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.033*k,-.08*k,.04*k),(s*.045*k,-.25*k,.03*k),.024*k,piel,.017*k,n=4)
            f.tube((s*.065*k,.14*k,.042*k),(s*.1*k,.0,.028*k),.014*k,piel,n=3)
        f.lump(0.,.215*k,.052*k,.037*k,.042*k,.04*k,rng.choice(pelos),n=6,bands=2)
        return
    if pose == 'sentado':
        f.tube((0.,.12*h,.06*h),(0.,.22*h,.46*h),.115*h,traje if ella else piel,.135*h,n=6)
        f.lump(0.,.1*h,.11*h,.155*h,.15*h,.095*h,traje,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.075*h,.06*h,.11*h),(s*.095*h,-.21*h,.27*h),.062*h,piel,.052*h,n=4)
            f.tube((s*.095*h,-.21*h,.27*h),(s*.095*h,-.43*h,.06*h),.05*h,piel,.036*h,n=4)
            f.tube((s*.14*h,.2*h,.4*h),(s*.125*h,-.1*h,.25*h),.034*h,piel,n=3)
        cabeza(f,rng,0.,.22*h,.56*h,h,piel)
        return
    paso = rng.uniform(.03,.13)*h
    f = f.child(0.,0.,-.42*h if pose == 'agua' else 0.)
    for s in (-1,1):
        if pose != 'agua':
            f.tube((s*.05*h,s*paso,0.),(s*.045*h,0.,.46*h),.036*h,piel,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.17*h,-s*paso,.46*h) if pose != 'agua' else (s*.3*h,-.08*h,.62*h),.03*h,piel,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.56*h),.095*h,traje,.09*h,n=6)
    f.tube((0.,0.,.56*h),(0.,0.,.8*h),.085*h,traje if ella and rng.random() < .5 else piel,.115*h,n=6)
    if ella:
        f.tube((0.,0.,.68*h),(0.,0.,.75*h),.108*h,traje,.118*h,n=6)
    cabeza(f,rng,0.,0.,.9*h,h,piel)


def en_cuadro(x, d, extra=1.2):
    return abs(x) < lens.reach(d)+extra


def libre_(x, d, r=.4):
    """Whether the bank is dry ground here, away from the path, the tower and the beach."""
    if costa_en(x,d) < .95 or _costa('arena',x,d) > .05 or _costa('camino',x,d) < .45+r:
        return False
    return hypot(x-torre_[0],d-torre_[1]) > 1.3+r


def monte_bajo(rng):
    """Dry grass, thyme, broom, agaves, prickly pears, dwarf palms and a few umbrella pines on the banks."""
    f = Frame('San García • plantas')
    puestos = []
    def poner(x, d, r):
        puestos.append((x,d,r))
        return f.child(x,d,costa_en(x,d)-.02,rng.uniform(0.,360.))
    def cabe(x, d, r):
        return libre_(x,d,r) and all(hypot(x-a,d-b) > .75*(r+c) for a,b,c in puestos)
    for x,d,r,flor in ((6.9,-47.2,.72,True),(8.9,-43.4,.62,True),(5.4,-51.6,.66,False),(10.2,-34.8,.6,True),(11.5,-39.4,.66,False),(15.6,-26.2,.56,True),(17.6,-24.6,.6,False),
                (9.2,-48.6,.6,False),(-16.4,-44.6,.62,True),(-17.7,-37.6,.6,True),(-19.4,-35.6,.5,False),(-16.1,-51.2,.68,False),(3.2,-56.,.7,False),(20.4,-23.4,.55,True),
                (-13.6,-58.4,.7,True),(15.9,-56.6,.7,True),(18.6,-50.4,.64,False)):
        pita(poner(x,d,r),r,rng,flor)
    for x,d,r in ((8.1,-45.4,.95),(10.8,-36.6,.9),(16.6,-31.3,1.05),(-17.3,-41.4,1.),(-19.2,-39.6,.85),(18.9,-28.2,.9),(4.6,-54.4,.95),(-15.9,-47.9,.9),(13.6,-46.,1.05),
                (16.4,-51.6,1.),(20.4,-41.2,.95)):
        chumbera(poner(x,d,.75*r),r,rng)
    for x,d,r in ((7.4,-50.2,.7),(9.6,-40.9,.72),(10.4,-46.2,.66),(11.4,-32.2,.66),(15.2,-29.7,.62),(14.9,-38.2,.75),(17.4,-26.4,.6),(19.6,-24.9,.62),(16.4,-34.,.72),
                (-18.1,-34.9,.6),(-18.4,-43.6,.7),(-16.6,-54.6,.75),(-9.,-61.2,.75),(-3.4,-61.6,.7),(2.,-58.8,.7),(6.2,-56.6,.72),(12.8,-53.,.8),(15.4,-43.2,.75),
                (18.8,-31.6,.66),(21.8,-25.6,.6),(14.9,-59.6,.8),(17.8,-54.4,.75),(19.6,-46.8,.75),(18.,-39.6,.7)):
        retama(poner(x,d,.8*r),r,rng,rng.random() < .84)
    for x,d,r in ((8.4,-41.6,.62),(5.9,-49.9,.6),(12.9,-34.2,.6),(17.2,-29.6,.6),(-16.2,-42.6,.6),(-15.,-55.,.66),(10.6,-50.8,.62),(14.,-49.4,.66),(20.4,-29.,.6)):
        palmito(poner(x,d,.7*r),r,rng)
    for x,d,h in ((19.4,-34.6,3.6),(21.2,-30.2,3.),(-20.8,-38.4,3.3),(-20.2,-46.2,3.8),(17.6,-45.,3.9)):
        g = poner(x,d,.5)
        for s in (-1,1):
            g.tube((.02*h,0.,.5*h),(.02*h+s*.2*h,.08*s*h,.76*h),.022*h**.7,'Corteza',.012*h**.7,n=4)
        arbol(g,'pinos','Pino',h,.45*h,rng,8,.34)
    for _ in range(1100):                                                       # cushions of thyme and mastic
        x, d = rng.uniform(-22.,24.), rng.uniform(-64.,-18.)
        r = rng.uniform(.15,.34)
        if len(puestos) > 235 or not en_cuadro(x,d) or not cabe(x,d,r):
            continue
        g = poner(x,d,r).child(name='Terrace flowers • tomillares')
        g.spray(0.,0.,.5*r,r,r,.62*r,'Monte %d'%rng.randint(1,4),rng,n=6)
        if rng.random() < .35:
            for i in range(7):
                a = 2.4*i
                g.lump(.7*r*cos(a),.7*r*sin(a),.9*r,.2*r,.2*r,.12*r,rng.choice(('Flor 1','Buganvilla 4','Flor 3','Retama 4')),rng,n=5,bands=2)
    h_ = Frame('Ground cover • hierbas')
    n = 0
    for _ in range(24000):
        x, d = rng.uniform(-24.,27.), rng.uniform(-66.,-15.)
        if n > 6400 or not en_cuadro(x,d,.6) or not libre_(x,d,.02):
            continue
        n += 1
        z, h = costa_en(x,d), rng.uniform(.1,.26)
        tono_ = rng.choice(('Monte 5','Monte 6','Monte 6','Retama 6','Monte 4','Monte 3'))
        for k in range(5):
            a = 2.4*k+rng.random()
            c, s = cos(a), sin(a)
            h_.face([(x-.022*s,d+.022*c,z-.03),(x+.022*s,d-.022*c,z-.03),(x+.5*h*c-.25*h,d+.5*h*s,z+h*rng.uniform(.75,1.2))],tono_)


def en_la_punta(rng):
    """Anglers on the ledges, walkers on the path, a fence and a bench with a view."""
    for (x,d),(giro,silla,cana) in zip(pescadores_,((8.,False,2.3),(-14.,True,2.2),(-24.,False,2.5),(-58.,False,2.3),(-62.,True,2.1),(-48.,False,2.3),(6.,False,2.2),
                (24.,False,2.2),(8.,True,2.1))):
        pescador(x,d,180.+giro,rng,.6,silla,cana,farol=(x,d) in (pescadores_[1],pescadores_[3],pescadores_[4],pescadores_[8]))
    g = Frame('San García • paseantes')
    way = bd._walk(sendero,1.)
    for t,n in ((.3,2),(.42,1),(.5,3),(.6,2),(.69,2),(.77,1),(.86,2)):
        x, d, p, q = way[int(t*(len(way)-1))]
        for k in range(n):
            u, v = x+(k-.5*(n-1))*.34*q+rng.uniform(-.08,.08), d-(k-.5*(n-1))*.34*p+rng.uniform(-.1,.1)
            persona(g.child(u,v,costa_en(u,v),degrees(atan2(q,p))+(90. if rng.random() < .6 else -90.)+rng.uniform(-14.,14.)),rng,.56)
    f = Frame('San García • valla')
    borde_ = [(x+.75*q*-1.,d+.75*p,p,q) for x,d,p,q in way[14:-4]]
    for a,b in zip(borde_,borde_[1:]):
        z0, z1 = costa_en(*a[:2]), costa_en(*b[:2])
        f.tube((a[0],a[1],z0-.1),(a[0],a[1],z0+.44),.035,'Madera',n=6)
        for h in (.2,.38):
            m = .5*(a[0]+b[0]),.5*(a[1]+b[1]),.5*(z0+z1)+h-.05
            f.line([(a[0],a[1],z0+h),m,(b[0],b[1],z1+h)],.012,'Esparto',n=4)
    x, d = 13.35, -36.9
    b = Frame('San García • banco',x,d,costa_en(x,d),64.)
    b.box(0.,0.,.2,1.1,.3,.05,'Madera')
    b.box(0.,.16,.4,1.1,.04,.18,'Madera')
    for s in (-.42,.42):
        b.box(s,.02,.09,.07,.28,.2,'Hierro')
    sentado(b.child(-.25,-.02,0.),rng,.58,.23)
    sentado(b.child(.16,-.02,0.),rng,.56,.23)
    for x,d in ((13.4,-32.4),(13.6,-38.6),(13.3,-44.4),(18.4,-27.),(11.7,-54.)):
        farola(Frame('San García • farolas',x+.55,d,costa_en(x+.55,d),20.),1.7,1,True,11.)
    for x,d in ((-13.4,-45.6),(-4.4,-50.6)):                                     # two lamps above the beach
        farola(Frame('Cala • farolas',x,d,costa_en(x,d),0.),1.9,1,True,9.)


# ---------------------------------------------------------------------------------------------------

group('01  •  Horizonte')
horizonte(Random(1190))
group('02  •  Peñón')
levanta_penon()
gibraltar(Random(1704))
bandera_de_nubes(Random(5))
group('03  •  Orilla norte')
orilla_norte(Random(3))
refineria(Random(4))
pueblos_de_la_orilla(Random(6))
group('04  •  Bahía')
bahia()
group('05  •  Puerto')
muelle_de_contenedores(Random(7))
portacontenedores(Random(8))
rompeolas(Random(9))
group('06  •  Villa')
way = terreno()
barrio(Random(1760))
iglesia(Random(1736))
plaza_alta(Random(12))
mercado(Random(1935))
murallas(Random(1279))
jardines(Random(18))
paseo(way,Random(21))
darsena(Random(22))
group('07  •  Barcos')
en_la_bahia(Random(17))
group('08  •  San García')
litoral()
rocas(Random(31))
cornisa_de_roca(Random(36))
torre_vigia(Random(32))
playa(Random(33))
chiringuito(Random(37))
monte_bajo(Random(34))
en_la_punta(Random(35))
finish()

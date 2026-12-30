"""San Sebastián. The bay of La Concha from the old funfair on Monte Igueldo, looking east (bearing about 98 degrees).

The Torreón stands in front on the left, with the open Bay of Biscay behind it. Then follow, from left to right as the compass has them,
Monte Urgull with its castle and the Christ (76), the Kursaal (81), the island of Santa Clara in the mouth of the bay (85), the town hall,
La Rhune (92), the Buen Pastor (102) with the beach of La Concha before it (104), Peñas de Aya (106), Ondarreta (125) and the palace of
Miramar on its headland (128). The angles are squeezed into the frame, their order is kept. The evening sun comes from the right.
"""
from bisect import bisect
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from country_homes import Frame, finish, haze
from hillside import TreeSpan, aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 15., 7.
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 480.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sea, town = -9., -8.2
skyline = .385                      # where the open sea ends in the picture, as a share from the top


def sitio(u, top, z=sea):
    """The point (x, d) of a level that the picture shows at u and top."""
    v, b = (.5-top)*lens.rise, z-lens.z
    a = b*(focus*lens.c+v*lens.s)/(v*lens.c-focus*lens.s)
    return lens.x+u*(a*lens.c-b*lens.s)/focus, lens.d+a


horizon = sitio(0.,skyline)[1]


# --- Materials -------------------------------------------------------------------------------

def silleria(name, warm, cool, mortar, course, ways, blend=.6):
    """Coursed stone. The blocks run along the horizontal direction ways."""
    mat = surface(name,warm,.82,texture=(cool,(2.3,2.6,3.4),.014))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    where = add('ShaderNodeNewGeometry').outputs['Position']
    along = add('ShaderNodeVectorMath')
    along.operation = 'DOT_PRODUCT'
    along.inputs[1].default_value = ways
    link(where,along.inputs[0])
    split, uv = add('ShaderNodeSeparateXYZ'), add('ShaderNodeCombineXYZ')
    link(where,split.inputs[0])
    link(along.outputs['Value'],uv.inputs[0])
    link(split.outputs[2],uv.inputs[1])
    bond = add('ShaderNodeTexBrick')
    link(uv.outputs[0],bond.inputs[0])
    for slot,value in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(mortar)),('Scale',1.),
                       ('Brick Width',2.2*course),('Row Height',course),('Mortar Size',.05*course),('Mortar Smooth',.7)):
        bond.inputs[slot].default_value = value
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = blend
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])


torre = Frame('Torreón de Igueldo',-6.35,-1.3,.0,-27.)
silleria('Sillería','cdb793','a18a67','786448',.165,torre.x+torre.d)
silleria('Mampostería','b9a688','8f7c60','6b5b45',.13,xyz(1.,.7,0.))
silleria('Muro de costa','c6b799','9d8d72','776a54',.12,xyz(1.,.8,0.))
silleria('Ladrillo','b56a4c','8d4a35','c4a288',.05,xyz(1.,.7,0.))
for name,tone,shade in (
        ('Piedra','d9c6a3','b19b77'), ('Piedra lisa','e3d3b2','bfa982'), ('Piedra oscura','a08d70','78674e'), ('Arenisca','d8b986','b08f5f'), ('Dorada','e2c391','ba9763'),
        ('Crema','f0e0bd','cdb78d'), ('Marfil','f3e9d5','d2c3a6'), ('Cal','f2ede1','cfc7b5'), ('Rosa','dfae93','b8826a'), ('Ocre','dcab68','ad7d42'), ('Celeste','a9c4cd','7c99a7'),
        ('Verde agua','a9c4ae','7f9c86'), ('Terracota','c67a55','965438'), ('Teja','bf6546','8d432e'), ('Teja vieja','a4604a','723e30'), ('Pizarra','4a5668','303a49'), ('Pizarra clara','5d697b','414c5c'),
        ('Zinc','aeb6ba','7f898f'), ('Cobre','6fa08d','477463'), ('Losa','cdbd9e','a89674'), ('Losa gris','b8b0a2','8f877a'), ('Losa roja','bd7f63','935c47'), ('Asfalto','6a6a70','4d4d54'), ('Senda','d3bf96','ac9568'),
        ('Hormigón','c9c4b6','9d978a'), ('Hormigón blanco','eae7de','c1bdb1'), ('Muelle','b5ab96','877d69'), ('Azotea','b7aa99','8d8171'),
        ('Peñasco','b9a182','7d6a50'), ('Peñasco claro','d0be9e','9b865f'), ('Roca mojada','675d4e','3d372e'), ('Césped','84a653','5c7f3b'), ('Jardín','74a24d','4f7d36'),
        ('Corteza','7a6450','4f3e2e'), ('Madera','9a7350','674933'), ('Corten','a35a36','6d3620'), ('Entramado','5a4334','3c2c22')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Blanco','fbf8f0'), ('Rojo','cb3429'), ('Azul','2766ab'), ('Azul claro','63a8d2'), ('Azul donostiarra','2f7cc4'), ('Verde','2f8159'), ('Amarillo','f5c13f'), ('Naranja','ec762d'), ('Marino','253a58'),
        ('Rosa fuerte','de6d8d'), ('Lila','9d8fc4'), ('Turquesa','3fb3ae'), ('Vino','7e2b2b'), ('Piel','dba078'), ('Piel morena','ae7450'), ('Piel clara','edbb98'), ('Pelo','3a2a22'), ('Pelo claro','a8804e'),
        ('Goma','2a2a2e'), ('Quilla','8f3b2e'), ('Bronce','5b4a34'), ('Puerta','5d4030'), ('Sombra','40382f'), ('Tierra','8a6a4c')):
    surface(name,tone,.6)
surface('Laca roja','b8231d',.32,texture=('8f1712',(4.,4.,4.),.002))
surface('Raíl rojo','d8392c',.4,.15)
surface('Hierro','2e3335',.42,.4)
surface('Acero','c3c9cb',.28,.65)
surface('Cristal','36495a',.2,.3)
surface('Oro','d9a441',.3,.7)
surface('Farol','ffd693',.32,glow=6.)
surface('Bombilla','ffe2a4',.32,glow=9.)
surface('Señal roja','ff3a2c',.32,glow=6.)
surface('Señal verde','36e79a',.32,glow=5.)

vidrios = []
for i,(base,shade,tint,gain) in enumerate((
        ('5b7a90','35485c','986549',.02), ('697a86','37404f','c78747',.05), ('4e657a','2d3445','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.6), ('5a4d45','2c2428','ef9340',1.2), ('676260','2d2b34','ffd291',2.1))):
    vidrios.append('Vidrio %d'%i)
    bs = surface(vidrios[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)
for name,tone,shade,tint,hours in (
        ('Linterna','d8dcd2','9fb0b4','ffe3a0',dict(dawn=2.2,day=.12,evening=2.4,dusk=6.,night=7.)),
        ('Cristal del mirador','5d8597','35566a','ffc677',dict(dawn=.16,day=0.,evening=.14,dusk=1.1,night=1.6)),
        ('Miradores','c3d4d8','7f98a2','ffc57c',dict(dawn=.16,day=0.,evening=.2,dusk=.5,night=.62)),
        ('Vidrio del Kursaal','bad4d3','97b8bb','e2ecd4',dict(dawn=.1,day=0.,evening=.18,dusk=.26,night=.24)),
        ('Vidrio claro del Kursaal','dcebe8','b9d2d3','ecf2dc',dict(dawn=.13,day=0.,evening=.24,dusk=.32,night=.33))):
    bs = surface(name,tone,.2,.12,(shade,(5.,5.,3.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',hours[phase],frame)

for family,tones in (
        ('Pino',('223d2b','2f5134','3f6839','54793f','6b8f49','84a355','9fb567')),
        ('Roble',('2d4b2c','3e6033','52763b','698d44','82a351','9cb75f','b9ca75')),
        ('Tamarindo',('4a6a4a','5e7f58','749566','8aa974','a1bc84','b7cd97','ccdcae')),
        ('Hortensia',('2c4f30','3c6439','4d7a42','62904d','7ba65c','94b96e','aecb84'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('5a83d6','7d9fe6','9b8fdc','dd86b4','efb1cb','f3eef2')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))
for i,(tone,shade) in enumerate((('46703f','23422a'), ('5b8547','2f5432'), ('3a6240','1d3a28'), ('70964f','3f6237'), ('8aa85a','54733c'), ('9ab774','62845a'))):
    surface('Copa %d'%i,tone,.95,texture=(shade,(4.2,4.2,4.2),.09))


def brillo(f, name, at, watts, radius, tone, toward=None, **share):
    """A lamp that follows its own hours, given as share of its power by phase."""
    ob = lamp(name,f.p(*at),watts,radius,tone,f.p(*toward) if toward else None)
    for frame,phase in moments:
        key(ob.data,'energy',watts*(dict(dawn=.3,day=0.,evening=.2,dusk=.8,night=1.)|share)[phase],frame)


def vidrio(rng, warm=False):
    return vidrios[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def ease(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def suave(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def curve(points, step, extra=False):
    """Even samples of a smooth line through the points, as (x, d, heading). extra adds the place along the points."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append((*(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                               +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)),i+t))
    fine.append((*points[-1][:2],float(len(points)-1)))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n and n > 1e-9:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0]),p[2]+t*(q[2]-p[2])))
            walked += step
        walked -= n
    out.append((*fine[-1][:2],out[-1][2],fine[-1][2]))
    return out if extra else [p[:3] for p in out]


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def desplazada(line, r, rounds=6):
    """The line r metres to its right, smoothed. r may be a list with one offset for every sample."""
    r = r if hasattr(r,'__len__') else [r]*len(line)
    pts = [beside(p,o) for p,o in zip(line,r)]
    for _ in range(rounds):
        pts = [pts[0]]+[tuple((a[i]+2*b[i]+c[i])/4 for i in (0,1)) for a,b,c in zip(pts,pts[1:],pts[2:])]+[pts[-1]]
    return [(*p,atan2(q[1]-o[1],q[0]-o[0])) for o,p,q in zip([pts[0]]+pts,pts,pts[1:]+[pts[-1]])]


def world(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def lathe(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def lejos(d):
    """How much smaller things are drawn at this depth than on the hilltop: the forced perspective of the bay."""
    return exp(-max(0.,d)/58.)


# --- The coast -------------------------------------------------------------------------------

# From the Zurriola and the mouth of the Urumea round Urgull, the port, La Concha, the Pico del Loro and Ondarreta to the foot of Igueldo, with the sea on the right.
# Each point has its place in the picture, what the shore is made of up to the next one, the width of the sand and how open it lies to the swell.
borde = [
    (2.6,.3862,'arena',1.2,.5), (1.9,.3885,'arena',1.3,.5), (1.2,.3905,'arena',1.2,.5), (.55,.3917,'muelle',0,.5), (-.2,.3921,'muelle',0,.5), (-1.,.3926,'muelle',0,.5),
    (-1.12,.3952,'muelle',0,.3), (-.2,.3963,'muelle',0,.1), (1.,.3972,'muelle',0,0.), (2.05,.3982,'muelle',0,0.), (2.2,.4045,'muelle',0,0.), (1.,.4058,'muelle',0,0.), (0.,.4066,'muelle',0,.1), (-.72,.4076,'muelle',0,.2),
    (-.98,.4095,'roca',0,.4), (-1.35,.4135,'roca',0,.6), (-2.,.4175,'roca',0,.8), (-3.1,.4195,'roca',0,1.), (-4.4,.422,'roca',0,1.), (-5.5,.4265,'roca',0,1.),
    (-6.05,.433,'roca',0,1.), (-6.15,.4415,'roca',0,1.), (-5.85,.4495,'roca',0,1.), (-5.1,.456,'roca',0,.9), (-4.,.4595,'roca',0,.75), (-2.8,.46,'roca',0,.55), (-1.7,.458,'roca',0,.35),
    (-.95,.4545,'muelle',0,.1), (-.4,.4495,'muelle',0,.0), (.15,.4452,'muelle',0,.0), (.7,.4432,'muelle',0,.0), (1.2,.4438,'muelle',0,.0), (1.6,.4455,'muelle',0,.1),
    (2.05,.4445,'arena',1.6,.3), (3.,.444,'arena',2.6,.3), (4.2,.446,'arena',2.7,.3), (5.4,.4495,'arena',2.6,.3), (6.5,.4545,'arena',2.3,.3), (7.45,.4615,'arena',2.1,.3), (7.95,.47,'arena',2.,.3),
    (8.,.4795,'arena',1.8,.3), (7.6,.489,'arena',1.4,.3), (6.9,.4965,'roca',.6,.35), (6.1,.5025,'roca',0,.4), (5.3,.507,'roca',0,.45), (4.6,.512,'roca',0,.6), (4.35,.518,'roca',0,.65),
    (4.7,.5235,'roca',0,.6), (5.3,.5275,'roca',0,.45), (5.9,.532,'arena',1.4,.4), (6.5,.539,'arena',2.2,.4), (6.85,.549,'arena',2.7,.4), (6.8,.562,'arena',3.,.4), (6.3,.577,'arena',3.2,.45),
    (5.5,.592,'arena',3.1,.5), (4.4,.607,'arena',2.8,.5), (3.2,.622,'roca',1.6,.6)]
igueldo_foot = [(-.6,25.5), (-5.,21.4), (-9.,17.2), (-12.4,11.6), (-14.4,5.), (-15.6,-4.), (-16.8,-14.), (-17.6,-26.), (-18.6,-40.), (-19.8,-64.)]
isla_at = [(-2.35,.488), (-1.65,.4795), (-0.45,.4748), (0.85,.4745), (2.05,.478), (2.95,.4835), (3.30,.4905), (2.65,.4968), (1.55,.5005), (0.35,.502), (-0.85,.4995), (-1.85,.4948), (-2.35,.488)]

_line = curve([sitio(*p[:2]) for p in borde]+igueldo_foot,.2,True)
_kind = [min(len(borde)-1,int(p[3])) for p in _line]
costa_soft = np.array([float(borde[k][2] == 'arena') for k in _kind])
costa_soft = np.convolve(np.pad(costa_soft,4,'edge'),np.ones(9)/9.,'valid')
costa_quay = np.array([float(borde[k][2] == 'muelle') for k in _kind])
_at = np.clip([p[3] for p in _line],0.,len(borde)-1.)
costa_wide = np.interp(_at,np.arange(len(borde)),[p[3] for p in borde])
costa_open = np.where(np.array([p[3] for p in _line]) > len(borde)-1.,1.,np.interp(_at,np.arange(len(borde)),[p[4] for p in borde]))
costa = [p[:3] for p in _line]


def tramo(a, b):
    """The part of the coast between two numbered points of the outline, as samples and their beach widths."""
    use = [i for i,p in enumerate(_line) if a <= p[3] <= b]
    return [costa[i] for i in use], [float(costa_wide[i]) for i in use]


def shoreline():
    """Closed outlines of the land and the island. Rocks break up the line, sand and quays keep it smooth."""
    x, d, h = np.array(costa).T
    s = .2*np.arange(x.size)
    rough = np.clip(1.-costa_soft-costa_quay,0.,1.)*np.where(d < 28.,1.,.5)
    out = rough*(.6*bd._fractal(.45*s,0.*s+.5,11,4,.62)-.05)
    x, d = x+out*np.sin(h), d-out*np.cos(h)
    main = np.concatenate((np.stack((x,d),1),[(48.,-64.),(48.,113.),(x[0],113.)]))
    n = len(main)-x.size
    loops = [(main,*(np.concatenate((v,[v[-1]]*(n-1)+[v[0]])) for v in (costa_soft,costa_quay,costa_wide,costa_open,h)))]
    p, q, g, _ = np.array(curve([sitio(*p) for p in isla_at],.2,True)).T
    s = .2*np.arange(p.size)
    out = (.34*bd._fractal(.6*s,0.*s+2.5,17,4,.62))*np.minimum(1.,np.minimum(s,s[-1]-s)/1.2)
    p, q = (p+out*np.sin(g))[:-1], (q-out*np.cos(g))[:-1]
    zero = 0.*p
    loops.append((np.stack((p,q),1),zero,zero,zero,np.interp(p,(-3.1,.5,4.4),(.85,.45,.2)),g[:-1]))
    return loops


_loops = shoreline()
_p = np.concatenate([l[0] for l in _loops])
_q = np.concatenate([np.roll(l[0],-1,0) for l in _loops])
_soft, _quay, _wide, _open, _head = (np.concatenate([l[k] for l in _loops]) for k in range(1,6))


def offshore(X, D):
    """How far points lie out at sea, negative on land, and the number of the nearest sample of the coast."""
    (px,pd), (qx,qd) = _p.T, _q.T
    level = np.where(np.abs(qd-pd) < 1e-9,1e-9,qd-pd)
    off, along = np.empty(X.size), np.empty(X.size,int)
    for k in range(0,X.size,5000):
        x, d = X.ravel()[k:k+5000,None], D.ravel()[k:k+5000,None]
        u, v = qx-px, qd-pd
        t = np.clip(((x-px)*u+(d-pd)*v)/np.maximum(1e-9,u*u+v*v),0.,1.)
        far = (x-px-t*u)**2+(d-pd-t*v)**2
        i = np.argmin(far,axis=1)
        near = np.sqrt(far[np.arange(len(i)),i])
        inside = np.count_nonzero(((pd > d) != (qd > d)) & (x < px+(qx-px)*(d-pd)/level),axis=1)%2
        off[k:k+5000] = np.where(inside,-near,near)
        along[k:k+5000] = i
    return off.reshape(X.shape), along.reshape(X.shape)


# --- The lie of the land ----------------------------------------------------------------------

# The edge of the hilltop, with the steepness of the slope below it: cliffs to the open sea on the left, woods towards Ondarreta.
cumbre = [(-13.2,-64.,1.6), (-12.8,-44.,1.6), (-12.2,-28.,1.7), (-11.5,-14.,1.75), (-10.7,-4.,1.8), (-9.8,1.6,1.6), (-7.8,4.6,1.), (-4.,5.9,.7), (0.,6.2,.66), (2.9,5.1,.64), (4.7,2.6,.66),
          (5.7,-.8,.74), (6.2,-4.6,.8), (7.3,-9.,.82), (9.4,-14.5,.8), (11.2,-21.,.8), (12.5,-29.,.76), (13.7,-44.,.74), (14.4,-64.,.74)]
_edge = curve([p[:2] for p in cumbre],.5,True)
_ex, _ed = np.array([p[:2] for p in _edge]).T
_steep = np.interp([p[3] for p in _edge],np.arange(len(cumbre)),[p[2] for p in cumbre])


def ladera(X, D):
    """Metres outside the hilltop of Igueldo, negative on it, and the steepness of the slope there."""
    out, steep = np.empty(X.size), np.empty(X.size)
    px, pd = np.append(_ex,_ex[0]), np.append(_ed,_ed[0])
    a, b, c, e = px[:-1], pd[:-1], px[1:], pd[1:]
    level = np.where(np.abs(e-b) < 1e-9,1e-9,e-b)
    for k in range(0,X.size,8000):
        x, d = X.ravel()[k:k+8000,None], D.ravel()[k:k+8000,None]
        far = (x-_ex)**2+(d-_ed)**2
        i = np.argmin(far,axis=1)
        near = np.sqrt(far[np.arange(len(i)),i])
        inside = np.count_nonzero(((b > d) != (e > d)) & (x < a+(c-a)*(d-b)/level),axis=1)%2
        out[k:k+8000] = np.where(inside,-near,near)
        steep[k:k+8000] = _steep[i]
    return out.reshape(X.shape), steep.reshape(X.shape)


_far = 108.
_recede = lens.recede(81.,town,_far,skyline+.0015)
_floor = np.array([(d,_recede(d)) for d in np.arange(-66.,115.,1.)])


def llano(D):
    """The level of the town. Behind La Concha it follows the line of sight, so that its last roofs end on the horizon."""
    return np.interp(D,*_floor.T)


rellano = -.95                      # the garden below the square of the funfair
muelle = sea+.24                    # the quay of the old port
urgull = -4.75, 76.6            # summit of Monte Urgull
isla = .22, 62.9                # and of Santa Clara
lomas = [(9.9,57.4,4.3,3.1,1.2), (20.,75.,8.,9.,3.1), (31.,62.,9.,13.,3.9), (37.,38.,9.,15.,4.6), (15.5,95.,9.,7.,.7), (30.,94.,12.,9.,2.2)]


def parte_vieja(X, D):
    """Share of the old town, which lies low between the port and the river."""
    return ease((1.9+.28*np.maximum(0.,D-78.5)-X)/.9)*ease((89.-D)/2.)


def relieve(X, D, off, i):
    """Height of the ground: the hilltop and its slopes, the town, Miramar, Urgull and the island."""
    r = np.maximum(0.,-off)
    z = llano(D)-.45*parte_vieja(X,D)
    rise = ease((r-_wide[i]-2.6)/3.4)
    for k,(a,b,p,q,h) in enumerate(lomas):
        z = z+h*np.exp(-((X-a)/p)**2-((D-b)/q)**2)*(rise if k else 1.)
    # Monte Urgull: a round summit, steep towards the sea, with a long shoulder that runs down to the old town.
    a = np.where(X < urgull[0],3.75,3.6)
    q = ((X-urgull[0])/a)**2+((D-urgull[1])/6.4)**2
    w = ((X+3.3)/3.1)**2+((D-75.6)/5.8)**2
    e = ((X+6.6)/2.3)**2+((D-75.4)/4.6)**2
    dome = np.maximum(3.2*np.clip(1.-q,0.,1.)**1.02,np.maximum(1.75*np.clip(1.-w,0.,1.)**.75,1.35*np.clip(1.-e,0.,1.)**.7))
    flat = np.exp(-((X-urgull[0])/.75)**2-((D-urgull[1])/1.2)**2)
    dome = sea+.3+dome*(1.-flat)+3.06*flat+.2*bd._fractal(.8*X,.8*D,23,4)*np.clip(dome,0.,1.)*(1.-flat)
    z = np.where(X < 0.,np.maximum(z*(X > -1.7)+(X <= -1.7)*dome,dome),z)
    # Santa Clara: a cliff on the side of the open sea, a gentle slope to the bay.
    u = X-isla[0]
    q = (u/np.where(u < 0.,3.35,4.2))**2+((D-isla[1])/3.55)**2
    z = np.where((np.abs(X-isla[0]) < 5.)&(D < 69.)&(D > 56.),sea+.1+1.78*np.clip(1.-q,0.,1.)**np.where(u < 0.,.6,.85)+.07*bd._fractal(1.1*X,1.1*D,29,3),z)
    # Monte Igueldo.
    out, steep = ladera(X,D)
    e = np.maximum(0.,out)
    hill = -steep*(np.sqrt(e*e+.3)-.55)*(e > 0.)+(rellano*ease((-22.-D)/.2)-.045*np.maximum(0.,-24.-D))*ease(1.-e/3.)
    hill = hill+.3*bd._fractal(.33*X,.33*D,5,4)*ease(out/2.5)
    z = np.maximum(z,np.where(D < 34.,hill,-99.))
    # The spit of the Kursaal, between the Zurriola and the river, stands clear of the water.
    z = np.where((D > 86.6)&(D < 91.2),np.maximum(z,sea+.3-.7*ease((X-2.8)/1.4)),z)
    # The shore: a face of rock, a quay wall or a slope of sand that ends at the promenade.
    soft, quay, wide = _soft[i], _quay[i], _wide[i]
    low = (quay > .5)&(D < 78.)
    z = np.where(low,np.minimum(z,muelle+(np.maximum(z,muelle)-muelle)*ease((r-.78)/.2)),z)
    high = np.where(quay > .5,.05,np.where(D < 28.,.8,.42))
    t = np.clip(r/high,0.,1.)
    rock = sea-.5+(z-sea+.5)*t**.72
    sand = sea+.02+.19*np.minimum(r,wide)
    sand = sand+(z-sand)*np.clip((r-wide-.12)/.5,0.,1.)
    z = np.where(D > 91.2,z,rock+(sand-rock)*soft)
    return np.where((off > 0.)&(D < 91.2),sea-.35-.4*off*(1.-.7*soft),z)


grid, west, south = .28, -21., -58.
_x, _d = np.meshgrid(np.arange(west,40.,grid),np.arange(south,110.,grid),indexing='ij')
_off, _i = offshore(_x,_d)
altura, afora, tierra = relieve(_x,_d,_off,_i).tolist(), _off.tolist(), (-_off-_wide[_i]).tolist()


def raster(field, x, d):
    u, v = min(len(field)-1.001,max(0.,(x-west)/grid)), min(len(field[0])-1.001,max(0.,(d-south)/grid))
    i, j = int(u), int(v)
    u, v = u-i, v-j
    return (1.-u)*((1.-v)*field[i][j]+v*field[i][j+1])+u*((1.-v)*field[i+1][j]+v*field[i+1][j+1])


def suelo(x, d):
    """The ground under a point."""
    return raster(altura,x,d)


def fondo(x, d):
    """Metres from the shore, positive on land."""
    return -raster(afora,x,d)


def detras(x, d):
    """Metres behind the sand, or behind the shore where there is none."""
    return raster(tierra,x,d)


def exacto(points):
    """Ground heights straight from the formula, for places where the raster is too coarse."""
    X, D = (np.array([p[k] for p in points],float) for k in (0,1))
    off, i = offshore(X,D)
    return relieve(X,D,off,i).tolist()


# --- Ground ----------------------------------------------------------------------------------

def shaded(tree, out, label, scale, low, high, span=(.34,.66), detail=4.):
    """Blend a mottled tone over a colour where a field of the mesh says so."""
    add, link = tree.nodes.new, tree.links.new
    share, noise, shade, mix, size = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','ValToRGB','MixRGB','VectorMath')]
    share.attribute_name = label
    size.operation = 'MULTIPLY'
    size.inputs[1].default_value = scale
    link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
    link(size.outputs[0],noise.inputs[0])
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., detail
    for e,(at,tone) in zip(shade.color_ramp.elements,((span[0],low),(span[1],high))):
        e.position, e.color = at, color(tone)
    link(noise.outputs['Fac'],shade.inputs[0])
    link(share.outputs['Fac'],mix.inputs[0])
    link(out,mix.inputs[1])
    link(shade.outputs[0],mix.inputs[2])
    return mix.outputs[0]


def ground_material(name, tone, shade, fine=1.):
    """Lawn, with bracken and wood, sandstone in ledges, paving and sand where the fields of the mesh ask for them."""
    tree = surface(name,tone,.9,texture=(shade,(1.3,1.3,1.3),.03)).node_tree
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for look in (('Bosque',(2.4,2.4,2.4),'2f4c2c','5d7d3f'), ('Peña',(1.5*fine,1.5*fine,4.2*fine),'8c7352' if fine == 1. else '806748','ddc79f',(.3,.62) if fine == 1. else (.36,.6),6.), ('Pavimento',(2.,2.,2.),'b5a88f','cbbea2'),
                 ('Arena',(1.4,1.4,1.4),'d8b676','efd59f'), ('Mojada',(5.,5.,5.),'2a2620','5d5140')):
        out = shaded(tree,out,*look)
    tree.links.new(out,bs.inputs['Base Color'])


def spaced(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def terreno(name, xs, ds, keep, mat, look, rough=0., sink=0.):
    """A piece of ground over uneven rows and columns. look(X, D, Z, off, i) gives what grows there."""
    X, D = np.meshgrid(xs,ds,indexing='ij')
    off, i = offshore(X,D)
    Z = relieve(X,D,off,i)-sink
    fields = look(X,D,Z,off,i)
    U, V = X, D
    if rough:
        # Broken rock: push the cliff faces about.
        push = rough*fields['Peña']*ease((-off+.5)/.4)
        a, b, c = [bd._fractal(1.15*X+7.*k,1.15*D,20+k,3) for k in range(3)]
        U, V, Z = X+push*a, D+push*b, Z+.8*push*c
    n = len(ds)
    use = np.zeros((len(xs)-1,n-1),bool)
    near = off < .9
    for a,b in ((0,0),(1,0),(1,1),(0,1)):
        use |= near[a:len(xs)-1+a,b:n-1+b]
    mx, md = .25*(X[1:,1:]+X[:-1,1:]+X[1:,:-1]+X[:-1,:-1]), .25*(D[1:,1:]+D[:-1,1:]+D[1:,:-1]+D[:-1,:-1])
    use &= keep(mx,md)
    a, b = np.nonzero(use)
    faces = np.stack((a*n+b,(a+1)*n+b,(a+1)*n+b+1,a*n+b+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = [xyz(*p) for p in np.stack((U.ravel()[used],V.ravel()[used],Z.ravel()[used]),1).tolist()]
    ob = mesh(name,points,back.reshape(-1,4).tolist(),mat,True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel()[used])
    return ob


def monte_look(X, D, Z, off, i):
    """Igueldo: lawns on the top, cliffs over the sea, woods on the other slopes."""
    out, steep = ladera(X,D)
    patch, wild = bd._fractal(.42*X,.42*D,31,4), bd._fractal(1.2*X,1.2*D,32,3)
    cliff = ease((steep-1.05)/.4)*ease((out-.35+.5*wild)/.6)
    rock = cliff*ease((patch+.32+.5*wild)/.3)
    rock = np.maximum(rock,ease((sea+.95+.5*wild-Z)/.3)*(D < 30.)*(X < 0.))
    wood = ease((out-.1+.3*wild)/.9)*(1.-rock)
    return dict(Bosque=wood*(.75+.25*patch),Peña=rock,Pavimento=0.*X,Arena=0.*X,Mojada=ease((sea+.5+.3*wild-Z)/.2))


def costa_look(woods, crest=0.):
    """Urgull, Santa Clara and Miramar: a wooded back over a rim of pale, tilted sandstone."""
    def look(X, D, Z, off, i):
        wild = bd._fractal(1.3*X,1.3*D,34,3)
        soft = _soft[i]
        rim = ease((.62+.5*wild+off)/.28)*(1.-soft)
        wood = woods(X,D)*ease((-off-.5+.4*wild)/.4)*(1.-soft)
        return dict(Bosque=wood*(1.-rim),Peña=rim,Pavimento=0.*X,Arena=soft*ease((-off+.6)/.3)*ease((_wide[i]+.05+off)/.2),Mojada=(1.-soft)*ease((sea+.2+.12*wild-Z)/.1))
    return look


def ciudad_look(X, D, Z, off, i):
    """Streets between the houses, meadows on the hills behind."""
    up = Z-llano(D)
    green = np.maximum(ease((up-.12)/.4),ease((np.hypot((X-9.9)/4.4,(D-57.4)/3.4)-1.15)/-.25))
    return dict(Bosque=.7*green*ease((bd._fractal(.35*X,.35*D,37,3)+.12)/.25),Peña=0.*X,Pavimento=1.-green,Arena=_soft[i]*ease((-off+.6)/.3)*ease((_wide[i]+.05+off)/.2),Mojada=0.*X)


def tierras():
    ground_material('Monte','90b05a','658743')
    ground_material('Ladera','8dab5c','5f8145',3.)
    every = lambda x,d: np.full(x.shape,True)
    terreno('Headland',spaced((-19.6,-9.6,.25),(-9.6,5.6,.9),(5.6,26.,.55)),spaced((-58.,-26.,.9),(-26.,10.,.4),(10.,27.,.7)),
            lambda x,d: ~((d > 13.)&(x > -11.)&(x < 4.)),'Monte',monte_look,.26)
    terreno('Bank',spaced((-2.4,-.9,.25),(-.9,3.9,.24),(3.9,14.,.5),(14.,26.,1.),(26.,46.,1.)),spaced((-8.,27.,1.4),(27.,60.,.8),(60.,84.6,.55),(84.6,91.2,.2),(91.2,_far+1.,1.)),
            lambda x,d: (d > 27.)&~((x < 13.)&(d > 53.)&(d < 61.6))&~((x < 11.4)&(d > 50.2)&(d < 61.6))&((x > -.9)|(d > 83.8))|(x > 26.),'Ladera',ciudad_look,0.,.035)
    terreno('Castle hill',spaced((-9.6,-.4,.2)),spaced((68.6,84.8,.22)),lambda x,d: x < -.8+0.*d,'Ladera',costa_look(lambda X,D: 1.+0.*X),.12)
    terreno('Keeper’s island',spaced((-4.2,5.3,.17)),spaced((58.2,67.4,.17)),every,'Ladera',costa_look(lambda X,D: ease((bd._fractal(.8*X,.8*D,41,3)+.35)/.2)),.12)
    terreno('Castle slopes and paving',spaced((4.6,14.2,.24)),spaced((49.4,63.2,.24)),lambda x,d: (d > 51.4)|(x < 11.8),'Ladera',
            costa_look(lambda X,D: ease((bd._fractal(.7*X,.7*D,43,3)-.02)/.16)*ease((np.hypot((X-10.6)/2.2,(D-57.6)/1.4)-1.)/.3)),.1)


def sand_material():
    """Golden sand, dark and shining where the last wave has left it."""
    tree = surface('Arena de la playa','f5c986',.9,texture=('e8b573',(1.2,1.2,1.2),.012)).node_tree
    bs = tree.nodes['Principled BSDF']
    wet, mix, gloss = [tree.nodes.new('ShaderNode'+k) for k in ('Attribute','MixRGB','MapRange')]
    wet.attribute_name = 'Mojada'
    tree.links.new(wet.outputs['Fac'],mix.inputs[0])
    tree.links.new(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = color('a7835a')
    tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
    tree.links.new(wet.outputs['Fac'],gloss.inputs[0])
    gloss.inputs['To Min'].default_value, gloss.inputs['To Max'].default_value = .92, .18
    tree.links.new(gloss.outputs[0],bs.inputs['Roughness'])
    # In the evening the hills put the beaches in the shade. The sand still gives back the warmth of the day.
    bs.inputs['Emission Color'].default_value = color('f3b56c')
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'evening':.2,'dawn':.03,'dusk':.05}.get(phase,0.),frame)


def playa(name, a, b):
    """One beach, with rows across it that follow the waterline. Its ends and its back edge turn down into the ground."""
    line, wide = tramo(a,b)
    line = desplazada(line,0.,3)
    t = np.concatenate((np.linspace(-.8,.6,9),np.linspace(.75,1.,7)*0.+np.linspace(.85,3.4,7)))
    points, damp = [], []
    for k,(p,w) in enumerate(zip(line,wide)):
        end = .35*(k in (0,len(line)-1))
        for q in (*t,None):
            r = r+.02 if q is None else q if q < .7 else .6+(q-.6)/2.8*(w+.12-.6) if w > .7 else min(q,w+.1)
            x, d = beside(p,-r)
            points.append(xyz(x,d,sea+.04+.19*r-max(end,.35*(q is None))))
            damp.append(float(ease((.5-r+.13*sin(.9*k)+.07*sin(2.3*k))/.26)))
    n = len(t)+1
    ob = mesh(name,points,[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(line)-1) for j in range(n-1)],'Arena de la playa',True)
    ob.data.attributes.new(name='Mojada',type='FLOAT',domain='POINT').data.foreach_set('value',damp)


# --- The sea ---------------------------------------------------------------------------------

# Lines of surf: distance from the shore, height, share of foam and phase.
breakers = ((.42,.05,1.,.4),(1.1,.09,1.,2.1),(2.1,.12,.9,4.4),(3.6,.14,.65,.9),(5.8,.13,.4,3.3))


def sea_material():
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.26),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0b4a70')
    ramp.color_ramp.elements[1].color = color('1c78a4')
    out = ramp.outputs[0]
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def product(a, b):
        node = add('ShaderNodeMath')
        node.operation = 'MULTIPLY'
        link(a,node.inputs[0])
        link(b,node.inputs[1])
        return node.outputs[0]
    for label,tone in (('Bahía','2b9fb0'),('Bajío','66cdb9'),('Viento','6aa9c6')):
        mix = add('ShaderNodeMixRGB')
        link(field(label),mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])
    def grain(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.8
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The path of light lies below the setting sun, and at dawn below the rising one.
    path = add('ShaderNodeMixRGB')
    link(field('Sol'),path.inputs[1])
    link(field('Alba'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
    link(product(path.outputs[0],grain((2.6,2.6,1.),.5,.66)),bs.inputs['Emission Strength'])
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.6,'evening':1.2,'dusk':.16}.get(phase,0.)),frame)
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f4fbfa')
    lace = add('ShaderNodeMath')
    lace.operation = 'SMOOTH_MIN'
    lace.inputs[2].default_value = .1
    link(product(field('Espuma'),grain((2.9,2.9,1.),.2,.5)),lace.inputs[0])
    link(product(field('Espuma'),grain((7.5,7.5,1.),.24,.44)),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def waters(name, X, D):
    """The sea with its swell, the surf on the beaches and the rocks, the shallows and the path of the sun."""
    off, i = offshore(X,D)
    s = .2*i
    soft, open_to = _soft[i], _open[i]
    # Foam lines lie flat in the picture where the shore faces the viewer, so they have to be broader there.
    flat = np.abs(np.cos(_head[i]))
    k = np.exp(-np.maximum(0.,D)/58.)
    wild = np.clip(.5+.9*bd._fractal(.32*X,.32*D,41,3),0.,1.)
    Z = (.012*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.007*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))*(.4+.6*k)
    wash = np.where(soft > .5,1.6*(.11+.13*flat),(.2+.42*wild)*np.where(D < 24.,1.9,1.))*(.45+.55*k)
    foam = np.where(soft > .5,.95,open_to)*np.exp(-(np.maximum(0.,off-.06)/wash)**2)
    drift = bd._fractal(.8*X+.3*D,1.7*D-.2*X,43,4)
    foam = np.maximum(foam,.8*open_to*(1.-soft)*ease((drift-.1)/.2)*np.exp(-np.maximum(0.,off)/(.5+1.5*k)))
    for r,h,share,phase in breakers:
        small = np.where(soft > .5,.75,1.)*(.35+.65*k)
        bend = r*small*(1.+.16*np.sin(.31*s+phase)+.09*np.sin(.83*s+2.3*phase)+.05*np.sin(2.1*s))
        q = (off-bend)/small**.5
        whole = np.clip(.45+.85*np.sin(.36*s+1.7*phase)+.4*np.sin(.79*s+phase),0.,1.)*np.where(soft > .5,1.,ease((open_to-.35)/.4))
        whole = whole*np.where(D > 60.,(r < 3.),1.)
        crest = np.where(q < 0.,np.exp(-(q/.2)**2),np.exp(-(q/.55)**2))
        Z += h*small*open_to*crest*(.4+.6*whole)*(off > 0.)
        band = .1+.13*flat*(D > 30.)
        foam = np.maximum(foam,share*whole*np.maximum(np.exp(-((q+.1)/band)**2),.55*np.exp(-np.maximum(0.,q)/(.3+.4*k))*(q > -.1)))
    # The long swell comes in from the north-west, from the left.
    outer = np.clip(ease((-X-3.)/7.)+ease((D-83.)/5.),0.,1.)*ease((off-1.5)/5.)
    swell = np.sin(1.7*(-.8*X+.6*D)+.7*np.sin(.2*X+.3*D))
    Z += .035*swell*outer*np.clip((70.-D)/50.,0.,1.)
    caps = ease((bd._fractal(1.1*X+.5*D,2.3*D,47,3)-.6)/.16)*ease((bd._fractal(.16*X,.2*D,48,2)-.1)/.2)*ease((swell+.1)/.6)
    foam = np.maximum(foam,.55*caps*outer*np.clip((40.-D)/30.,0.,1.))
    away = np.clip((D-30.)/60.,0.,1.)
    u = X*np.array([lens.scale(d,sea) for d in D[0]])
    bay = ease((X+4.5)/6.)*ease((82.-D)/6.)*ease((D-26.)/8.)
    fields = dict(
        Espuma=np.clip(foam,0.,1.),
        Bahía=np.clip(bay*(.72+.2*drift),0.,1.),
        Bajío=np.clip(.92*soft*np.exp(-np.maximum(0.,off)/np.where(D > 56.,2.,2.9))+.34*(1.-soft)*np.exp(-np.maximum(0.,off)/.8),0.,1.),
        Viento=np.clip((.06+.4*away)*(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.31*D-.05*X+1.))+.12*away+.1*np.maximum(0.,swell)*outer,0.,.55),
        **{label: np.exp(-((u-at)/(.55+.022*np.maximum(0.,horizon-D)))**2)*np.clip((D-20.)/30.,0.,1.) for label,at in (('Sol',sunset),('Alba',sunrise))})
    n = X.shape[1]
    points = [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(sea+Z).ravel()),1).tolist()]
    used = np.zeros((X.shape[0]-1,n-1),bool)
    for a,b in ((0,0),(1,0),(1,1),(0,1)):
        used |= off[a:X.shape[0]-1+a,b:n-1+b] > -.7
    a, b = np.nonzero(used)
    ob = mesh(name,points,np.stack((a*n+b,(a+1)*n+b,(a+1)*n+b+1,a*n+b+1),1).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel())


def mar():
    sea_material()
    rows = spaced((13.,34.,.6),(34.,60.,.29),(60.,79.,.21),(79.,horizon,.45))
    reach = np.array([lens.reach(d)+3. for d in rows])
    right = np.interp(rows,(13.,20.,26.,33.,37.,42.,48.,52.,55.,58.,61.,65.,70.,74.,76.,78.,horizon),(-10.,-5.,1.,5.,7.4,9.4,10.,9.2,7.6,8.6,10.6,12.2,11.8,9.6,6.6,4.6,4.6))
    t = np.concatenate((np.linspace(0.,.5,38,endpoint=False),np.linspace(.5,1.,90)))[:,None]
    middle = np.interp(rows,(13.,34.,60.,horizon),(-14.,-11.,-9.,-9.5))
    X = np.where(t < .5,-reach+(middle+reach)*2.*t,middle+(right-middle)*(2.*t-1.))
    waters('Bahía de La Concha',X,np.broadcast_to(rows,X.shape))
    rows = spaced((-58.,13.,.36))
    reach = np.array([lens.reach(d)+3. for d in rows])
    foot = np.interp(rows,(-58.,-40.,-26.,-14.,-4.,5.,13.),(-17.,-16.2,-15.4,-14.8,-13.8,-12.6,-10.))
    t = np.linspace(0.,1.,34)[:,None]
    waters('Mar Cantábrico',-reach+(foot+reach)*t,np.broadcast_to(rows,(34,rows.size)))


def mar_abierto():
    """Water behind the horizon. It only shows when a tilt lifts the eye over the near sea."""
    d = 146.
    (x,z), (y,_) = lens.at(-46.,skyline+.0008,d), lens.at(6.,skyline+.0008,d)
    tree = surface('Mar abierto','000000',1.).node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value = 0.
    bs.inputs['Emission Strength'].default_value = 1.
    place, split, rise, mix = (tree.nodes.new('ShaderNode'+k) for k in ('NewGeometry','SeparateXYZ','MapRange','MixRGB'))
    rise.inputs['From Min'].default_value, rise.inputs['From Max'].default_value = z-2.7, z
    for out,into in ((place.outputs['Position'],split.inputs[0]),(split.outputs[2],rise.inputs[0]),
                     (rise.outputs[0],mix.inputs[0]),(mix.outputs[0],bs.inputs['Emission Color'])):
        tree.links.new(out,into)
    tones = dict(dawn=('56749a','62799a'),day=('90b3cb','98b5c8'),evening=('7094b3','7896b0'),dusk=('404a74','384976'),night=('0b3663','07305a'))
    for frame,phase in moments:
        for slot,tone in zip((1,2),tones[phase]):
            key(mix.inputs[slot],'default_value',color(tone),frame)
    Frame('Valley • Mar abierto').face([(x,d,z-14.),(y,d,z-14.),(y,d,z),(x,d,z)],'Mar abierto')


# --- The horizon -----------------------------------------------------------------------------

def cabo(name, left, right=99.):
    """Let a painted range slope down to the horizon and stop at its cape instead of running on."""
    import bmesh, bpy
    data = bpy.data.objects['Valley • '+name].data
    bm = bmesh.new()
    bm.from_mesh(data)
    gone = [v for v in bm.verts if not left < lens.see(C*v.co.x-S*v.co.y,S*v.co.x+C*v.co.y,v.co.z)[0] < right]
    bmesh.ops.delete(bm,geom=gone,context='VERTS')
    for v in bm.verts:
        x, d = C*v.co.x-S*v.co.y, S*v.co.x+C*v.co.y
        u = lens.see(x,d,v.co.z)[0]
        foot = lens.at(u,skyline,d)[1]
        k = suave(min(u-left,right-u)/1.7)
        v.co.z = min(v.co.z,foot+(v.co.z-foot)*k)-1.3*(1.-k)            # below the horizon at its end, also for a tilted phone
    bm.to_mesh(data)
    bm.free()


def horizonte():
    """Jaizkibel along the sea, Ulía behind Urgull, La Rhune, Peñas de Aya and the green hills of Gipuzkoa."""
    bd.mountains('Pirineos',[(-1.9,-.5),(-1.3,-.1),(-.4,.35),(.6,.8),(1.6,1.05),(2.6,.95),(3.4,1.2),(4.3,1.),(5.2,1.1),(6.2,.8),(7.4,.72),(9.,1.),(10.6,1.35),(12.2,1.1),(13.8,1.5),(15.4,1.2),(17.,1.4),(19.,1.),(21.,1.2),(24.,.9),(30.,.7)],
                 205.,skyline,haze=.56,snow=.72,rugged=.9,detail=.55,seed=5,sky=.2,skirt=lambda u: 0. if u < 3. else 2.6)
    bd.hills('Jaizkibel',[(-10.6,-.5),(-10.,-.2),(-9.2,.08),(-8.2,.3),(-6.8,.45),(-5.2,.7),(-3.8,.9),(-2.7,.97),(-1.4,.88),(-.2,.66),(1.,.48),(2.2,.25),(3.2,-.1)],
             168.,skyline,haze=.44,woods=('55715f','7f9468'),detail=.75,seed=3,skirt=0)
    bd.mountains('Larrún',[(-1.8,-.5),(-1.2,-.1),(-.4,.25),(.5,.7),(1.1,1.2),(1.62,1.72),(2.2,1.3),(3.,.86),(3.8,.62),(4.6,.42),(5.6,.2),(6.4,-.1)],
                 176.,skyline,haze=.4,rugged=.55,snow=1.3,cover=('5c7a5e','7f9660'),treeline=.7,detail=.62,seed=11,skirt=lambda u: 0. if u < 3. else 2.6)
    bd.mountains('Peñas de Aya',[(2.,-.5),(2.6,-.1),(3.3,.35),(4.,.8),(4.5,1.3),(4.75,1.22),(5.05,1.6),(5.3,1.4),(5.6,1.48),(6.,1.02),(6.5,.66),(7.2,.5),(8.4,.55),(9.6,.8),(11.,.72),(12.4,.98),(14.,.8),(16.,1.05),(18.,.9),(20.,1.1),(23.,.9),(30.,.8)],
                 160.,skyline,haze=.33,rugged=.8,cover=('55765a','7c9458'),treeline=.55,detail=.66,seed=7)
    bd.hills('Ulía',[(-6.8,-.5),(-6.3,-.2),(-5.6,.12),(-4.8,.42),(-3.8,.6),(-2.8,.66),(-1.7,.6),(-.7,.48),(.4,.34),(1.5,.2),(2.6,.1),(3.4,-.1)],
             126.,skyline,haze=.24,woods=('3f6746','6f9150'),detail=.75,seed=9,skirt=0)
    bd.hills('Ametzagaina',[(1.2,-.5),(1.8,-.1),(2.8,.12),(4.,.24),(5.4,.3),(6.6,.24),(7.8,.3),(9.2,.62),(10.8,.86),(12.6,.72),(14.4,1.),(16.6,.86),(18.6,1.12),(21.,1.),(24.,1.2),(30.,1.1)],
             124.,skyline,haze=.2,woods=('4a7048','86a556'),detail=.62,seed=13,lights=(60,4.,22.))
    for name,left,right in (('Pirineos',-1.8,99.), ('Jaizkibel',-10.5,5.), ('Larrún',-1.7,8.), ('Peñas de Aya',2.1,99.), ('Ulía',-6.7,5.), ('Ametzagaina',1.3,99.)):
        cabo(name,left,right)


# --- Placing things ---------------------------------------------------------------------------

def camino(line):
    """Places at a distance s along a sampled line and r metres to its right, and the length of the line."""
    cum = [0.]
    for p,q in zip(line,line[1:]):
        cum.append(cum[-1]+hypot(q[0]-p[0],q[1]-p[1]))
    def at(s, r=0.):
        i = min(len(line)-2,max(0,bisect(cum,s)-1))
        p, q, t = line[i], line[i+1], (s-cum[i])/max(1e-6,cum[i+1]-cum[i])
        h = p[2]+t*((q[2]-p[2]+pi)%(2*pi)-pi)
        return p[0]+t*(q[0]-p[0])+r*sin(h), p[1]+t*(q[1]-p[1])-r*cos(h), h
    return at, cum[-1]


def cinta(f, line, r0, r1, z, mat):
    """A strip between two offsets to the right of a line. z is a height or a function of (x, d)."""
    level = z if callable(z) else lambda x,d: z
    for p,q in zip(line,line[1:]):
        quad = [beside(p,r0),beside(p,r1),beside(q,r1),beside(q,r0)]
        f.face([(x,d,level(x,d)) for x,d in (quad if r1 > r0 else quad[::-1])],mat)


def pared(f, line, r, z0, z1, mat):
    """An upright wall along a line, seen from its right-hand side."""
    low, high = [z if callable(z) else (lambda x,d,z=z: z) for z in (z0,z1)]
    for p,q in zip(line,line[1:]):
        a, b = beside(p,r), beside(q,r)
        f.face([(*a,low(*a)),(*b,low(*b)),(*b,high(*b)),(*a,high(*a))],mat)


_blobs = {}


def blob(n, bands):
    """Unit ball for a crown, as vertices and triangles."""
    if (n,bands) not in _blobs:
        points = [(0.,0.,-1.)]+[(cos(2*pi*(i+.5*(j%2))/n)*sin(pi*j/bands),sin(2*pi*(i+.5*(j%2))/n)*sin(pi*j/bands),-cos(pi*j/bands)) for j in range(1,bands) for i in range(n)]+[(0.,0.,1.)]
        faces = [(0,1+(i+1)%n,1+i) for i in range(n)]
        for j in range(bands-2):
            a, b = 1+j*n, 1+(j+1)*n
            for i in range(n):
                k = (i+1)%n
                faces += [(a+i,a+k,b+k),(a+i,b+k,b+i)] if j%2 else [(a+i,a+k,b+i),(a+k,b+k,b+i)]
        a = 1+(bands-2)*n
        faces += [(a+i,a+(i+1)%n,a+n) for i in range(n)]
        _blobs[n,bands] = np.array(points), np.array(faces)
    return _blobs[n,bands]


class Bosque:
    """Many crowns in few meshes: far woods, rows of tamarisks and garden shrubs."""
    def __init__(self, name, seed, n=6, bands=4, rough=.22):
        self.name, self.noise, self.ball, self.crowns, self.rough = name, np.random.default_rng(seed), blob(n,bands), {}, rough

    def add(self, x, d, z, r, h=None, tone=0):
        self.crowns.setdefault(tone,[]).append((x,d,z,r,h or r))

    def plant(self):
        points, faces = self.ball
        n = len(points)
        for tone,crowns in sorted(self.crowns.items()):
            c = np.array(crowns)
            turn = self.noise.uniform(0.,2*pi,len(c))[:,None]
            size = self.noise.uniform(.98-self.rough,.98+self.rough,(len(c),n))
            x, d = points[:,0]*np.cos(turn)-points[:,1]*np.sin(turn), points[:,0]*np.sin(turn)+points[:,1]*np.cos(turn)
            P = np.stack((c[:,:1]+x*size*c[:,3:4],c[:,1:2]+d*size*c[:,3:4],c[:,2:3]+points[:,2]*size*c[:,4:5]),2).reshape(-1,3)
            F = (faces[None]+n*np.arange(len(c))[:,None,None]).reshape(-1,3)
            ob, k = mesh(f'Crown clusters • {self.name} {tone}',[xyz(*p) for p in P.tolist()],F.tolist(),'Copa %d'%tone,True), len(faces)
            TreeSpan.save(ob,[(k*i,k*(i+1),xyz(*p)) for i,p in enumerate(c[:,:3].tolist())])     # the baker keeps crowns whole


def figura(f, x, d, z, h, rng, beach=False):
    """Someone far away: legs, body and head."""
    skin = rng.choice(('Piel','Piel','Piel clara','Piel morena'))
    a, b = (skin,rng.choice(telas)) if beach else (rng.choice(('Marino','Cal','Azul','Piel')),rng.choice(telas))
    f.tube((x,d,z),(x,d,z+.48*h),.085*h,a,.1*h,n=4)
    f.tube((x,d,z+.46*h),(x,d,z+.82*h),.12*h,b,.13*h,n=4)
    f.lump(x,d,z+.92*h,.08*h,.08*h,.1*h,rng.choice((skin,'Pelo','Pelo claro')),n=4,bands=2)


telas = ('Blanco','Blanco','Azul','Rojo','Amarillo','Azul claro','Verde','Rosa fuerte','Lila','Marino','Naranja','Turquesa')
pinturas = ('Blanco','Blanco','Zinc','Zinc','Rojo','Azul','Marino','Amarillo','Celeste','Hierro')


def coche(f, l, paint):
    """A car far away, along x."""
    f.box(0.,0.,.17*l,l,.42*l,.2*l,paint)
    f.box(-.04*l,0.,.32*l,.54*l,.37*l,.14*l,'Cristal')
    f.box(-.04*l,0.,.4*l,.46*l,.34*l,.025*l,paint)
    for x in (-.3,.3):
        f.box(x*l,0.,.08*l,.18*l,.44*l,.16*l,'Goma')


# --- Belle-époque houses ----------------------------------------------------------------------

def mansarda(f, w, l, z, h, rng, roof='Pizarra', trim='Marfil', dormers=True, d=0.):
    """A steep slate roof with a flat zinc top. The front stands at d and faces the viewer."""
    k = min(.3*h,.3*w,.3*l)
    top = 'Pizarra clara' if roof == 'Pizarra' else 'Pizarra'
    rings = [[(-(w*.5+o),d-o,y),(w*.5+o,d-o,y),(w*.5+o,d+l+o,y),(-(w*.5+o),d+l+o,y)] for o,y in ((.02,z),(-.72*k,z+.66*h),(-1.05*k,z+.8*h),(-min(.32*w,.32*l),z+h))]
    for a,b,mat in zip(rings,rings[1:],(roof,'Zinc',top)):
        f.shape(a+b,[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],mat)
    f.face(rings[-1],top)
    if dormers:
        n = max(1,round(w/.3))
        for i in range(n):
            x, s = w*.92*((i+.5)/n-.5), .3*h
            f.box(x,d+.3*k,z+.34*h,1.05*s,.7*k,1.3*s,trim)
            panel(f,x,d-.05*k-.004,z+.34*h,.6*s,.85*s,vidrio(rng))
            f.shape([(x-.66*s,d-.1*k,z+.55*h),(x+.66*s,d-.1*k,z+.55*h),(x+.66*s,d+.7*k,z+.55*h),(x-.66*s,d+.7*k,z+.55*h),(x,d-.1*k,z+.7*h),(x,d+.7*k,z+.7*h)],[(0,1,4),(1,2,5,4),(3,0,4,5)],roof)


def cupula(f, x, d, z, r, h, roof='Pizarra', n=8):
    """A small slate dome with its finial, on a corner of a house."""
    g = f.child(x,d,z)
    lathe(g,[(0.,r*1.08),(.05*h,r*1.08),(.05*h,r),(.3*h,.97*r),(.52*h,.76*r),(.7*h,.4*r),(.78*h,.16*r),(.86*h,.13*r),(1.05*h,.01)],roof,n)


def casa(f, w, l, floors, s, rng, tone='Crema', trim='Marfil', look='balcones', roof='Pizarra', side=0, attic=1.3):
    """A town house of the bourgeois quarter: arcade, balconies or glazed bays, a cornice and a mansard.

    The front faces the viewer, side +1 or -1 also gives windows to one flank. Returns the height of the ridge.
    """
    base = 1.2*s
    top = base+s*floors
    f.box(0.,l*.5,top*.5-.15,w,l,top+.3,tone)
    bays = max(2,round(w/(.86*s)))
    step = w/bays
    glass = [0,bays-1] if look == 'miradores' and bays > 3 else [bays//2] if look == 'miradores' else []
    for i in range(bays):
        x = w*((i+.5)/bays-.5)
        panel(f,x,-.006,base*.44,step*.62,base*.74,vidrio(rng,True) if i%3 else 'Puerta')
    f.box(0.,-.012,base-.015,w+.02,.05,.035,trim)
    for j in range(floors):
        z = base+s*j
        for i in range(bays):
            x = w*((i+.5)/bays-.5)
            if i in glass:
                continue
            panel(f,x,-.004,z+.48*s,.56*step,.8*s,trim)
            panel(f,x,-.009,z+.46*s,.36*step,.64*s,vidrio(rng))
            if look == 'balcones' and (i+j)%2 == 0:
                f.box(x,-.03,z+.09*s,.62*step,.06,.1*s,'Hierro')
        if j in (0,floors-1):
            f.box(0.,-.03,z+.02*s,w*.98,.07,.06*s,trim)
    for i in glass:
        x, h = w*((i+.5)/bays-.5), s*(floors-.35)
        f.box(x,-.05,base+.12*s+h*.5,.8*step,.1,h,'Blanco')
        for j in range(floors-(floors > 4)):
            for k in (-1,0,1):
                panel(f,x+.25*step*k,-.104,base+s*(j+.56),.2*step,.56*s,'Miradores')
            for q in (-1,1):
                panel(f.child(x+q*.4*step,-.05,0.,90.*q),0.,-.004,base+s*(j+.56),.07,.56*s,'Miradores')
    f.box(0.,-.025,top-.01,w+.03,.1,.05,trim)
    if side:
        g = f.child(side*w*.5,l*.5,0.,90.*side)
        n = max(2,round(l/(.95*s)))
        for j in range(floors):
            for i in range(n):
                panel(g,l*((i+.5)/n-.5),-.005,base+s*(j+.48),.3*l/n,.6*s,vidrio(rng))
        g.box(0.,-.012,base-.015,l,.05,.035,trim)
    if attic:
        mansarda(f,w,l,top+.015,attic*s,rng,roof,trim)
    return top+attic*s


# --- The promenade and the beaches ------------------------------------------------------------

_concha, _ancho = tramo(32.75,42.3)
concha = desplazada(_concha,[-(w+.1) for w in _ancho],14)        # the sea wall of La Concha, from the yacht club to the tunnel
en_concha, largo_concha = camino(concha)
_onda, _ancha = tramo(48.4,56.)
ondarreta = desplazada(_onda,[-(w+.1) for w in _ancha],10)       # and the garden wall of Ondarreta, from Miramar to Igueldo
en_ondarreta, largo_ondarreta = camino(ondarreta)
acera = town+.07


def sobre(x, d):
    return suelo(x,d)+.02


def tamarindo(woods, f, x, d, z, h, rng):
    """One of the pruned tamarisks of the promenade."""
    f.tube((x,d,z),(x+.06*h*rng.uniform(-1.,1.),d,z+.62*h),.05*h,'Corteza',.03*h,n=4)
    for k in range(3):
        a = 2.1*k+rng.random()
        woods.add(x+.2*h*cos(a),d+.2*h*sin(a),z+(.74+.1*rng.random())*h,.27*h,.2*h,rng.choice((3,4,4,5)))


def farola_lejana(f, x, d, z, h, light=None):
    """The lamps of La Concha: a white post with two lanterns."""
    f.tube((x,d,z),(x,d,z+h),.022*h**.5,'Blanco',.012*h**.5,n=4)
    f.box(x,d,z+.92*h,.34*h,.03*h,.03*h,'Blanco')
    for s in (-1,1):
        f.lump(x+s*.17*h,d,z+.99*h,.06*h,.06*h,.08*h,'Bombilla',n=5,bands=2)
    if light:
        brillo(f,'Farola de La Concha',(x,d-.02,z+.94*h),light,.06,'ffc483')


def paseo_de_la_concha(rng):
    """Sea wall with its arches, the white railing, tamarisks, lamps, walkers and traffic."""
    f = Frame('Paseo de La Concha')
    sand = lambda x,d: suelo(x,d)-.4
    pared(f,concha,.02,sand,acera,'Muro de costa')
    cinta(f,concha,-.1,.05,acera+.012,'Piedra lisa')
    cinta(f,concha,-.72,-.1,acera,'Losa')
    cinta(f,concha,-.44,-.36,acera+.006,'Losa roja')
    pared(f,concha,-.72,town-.02,acera,'Piedra')
    cinta(f,concha,-1.36,-.72,town+.045,'Asfalto')
    cinta(f,concha,-1.72,-1.36,acera,'Losa gris')
    pared(f,concha,-1.36,town,acera,'Piedra')
    g = Frame('Arcos del paseo')
    s = .5
    while s < largo_concha-1.6:
        x, d, h = en_concha(s,.028)
        q = Frame('Arcos del paseo',x,d,0.,degrees(h))
        z = suelo(*en_concha(s,.3)[:2])
        high = acera-.05-z
        if high > .1:
            q.face([(-.1,0.,z-.02),(.1,0.,z-.02),(.1,0.,z+.62*high),(.05,0.,z+.88*high),(-.05,0.,z+.88*high),(-.1,0.,z+.62*high)],'Sombra')
        s += .31
    rail = Frame('Barandilla de La Concha')
    n = int(largo_concha/.17)
    post = [en_concha(largo_concha*i/n,.0) for i in range(n+1)]
    for a,b in zip(post,post[1:]):
        rail.box(a[0],a[1],acera+.075,.018,.018,.13,'Blanco')
        for z in (.05,.13):
            rail.tube((*a[:2],acera+z),(*b[:2],acera+z),.007,'Blanco',n=3)
        x, d = .5*(a[0]+b[0]), .5*(a[1]+b[1])
        rail.lump(x,d,acera+.09,.028,.012,.028,'Blanco',n=5,bands=2)
    woods, trunks = Bosque('tamarindos de La Concha',3), Frame('Tamarindos • troncos')
    s, i = .35, 0
    while s < largo_concha-.3:
        for r in (-.24,-.6):
            x, d, _ = en_concha(s+rng.uniform(-.05,.05),r)
            tamarindo(woods,trunks,x,d,acera,rng.uniform(.27,.34),rng)
        s += .44
    woods.plant()
    lights = Frame('Farolas de La Concha')
    s, i = .9, 0
    while s < largo_concha-.4:
        farola_lejana(lights,*en_concha(s,-.1)[:2],acera,.42,4.2 if i%2 == 0 else None)
        s, i = s+1.02, i+1
    folk = Frame('Paseantes de La Concha')
    for _ in range(120):
        x, d, _ = en_concha(rng.uniform(.2,largo_concha-.2),rng.uniform(-.68,-.12))
        figura(folk,x,d,acera,rng.uniform(.115,.135),rng)
    cars = Frame('Tráfico')
    s = .4
    while s < largo_concha-.4:
        for r,way in ((-.88,0.),(-1.18,180.)):
            if rng.random() < .62:
                x, d, h = en_concha(s+rng.uniform(-.1,.1),r)
                g = cars.child(x,d,town+.05,degrees(h)+way)
                if rng.random() < .1:
                    g.box(0.,0.,.1,.46,.12,.15,'Azul donostiarra')
                    g.box(0.,0.,.12,.44,.124,.06,'Cristal')
                else:
                    coche(g,.21,rng.choice(pinturas))
        s += rng.uniform(.34,.8)


def toldos(f, at, s0, s1, rows, step, size, rng, z, block=0):
    """Rows of striped awnings and deck chairs at the back of a beach, with a passage after every block."""
    for j,(r,cloth) in enumerate(rows):
        s, i = s0+.5*step*(j%2), 3*j
        while s < s1:
            x, d, h = at(s,r)
            i += 1
            if fondo(x,d) > .45 and rng.random() < .94 and not (block and i%(block+2) > block-1):
                g = f.child(x,d,z(x,d),degrees(h)+rng.uniform(-5.,5.))
                w, y = size, .92*size
                for a in (-.5,.5):
                    g.tube((a*w,-.36*w,0.),(a*w,-.36*w,y),.018*w,'Blanco',n=3)
                    g.tube((a*w,.4*w,0.),(a*w,.4*w,.78*y),.018*w,'Blanco',n=3)
                for k in range(6):
                    a, b = w*(k/6-.5)*1.04, w*((k+1)/6-.5)*1.04
                    tone = cloth if k%2 else 'Blanco'
                    g.face([(a,-.42*w,y),(b,-.42*w,y),(b,.44*w,.78*y),(a,.44*w,.78*y)],tone)
                    g.face([(a,-.42*w,.86*y),(b,-.42*w,.86*y),(b,-.42*w,y),(a,-.42*w,y)],tone)
                if rng.random() < .7:
                    g.box(rng.uniform(-.2,.2)*w,-.1*w,.16*w,.24*w,.5*w,.05*w,rng.choice(telas))
            s += step


def sombrillas(f, at, long, low, high, count, size, rng, z):
    """Parasols in twos and threes on the open sand, each with its towels."""
    spots = []
    for _ in range(12*count):
        s = rng.choice(spots)[0]+rng.uniform(-1.4,1.4)*size if spots and rng.random() < .45 else rng.uniform(.4,long-.4)
        r = low+(high-low)*rng.random()
        x, d, _ = at(min(long-.3,max(.3,s)),r)
        if len(spots) == count or fondo(x,d) < .75 or any(hypot(x-p[1],d-p[2]) < 1.25*size for p in spots):
            continue
        spots.append((s,x,d))
        g, r, y = f.child(x,d,z(x,d),rng.uniform(0.,360.)), .52*size, .86*size
        g.tube((0.,0.,0.),(0.,0.,1.12*y),.03*size,'Blanco',n=3)
        ring, tone = [(r*cos(pi*k/4),r*sin(pi*k/4),y) for k in range(8)], rng.choice(('Rojo','Azul donostiarra','Amarillo','Azul claro','Naranja','Verde','Rosa fuerte'))
        for k in range(8):
            g.face([ring[k],ring[(k+1)%8],(0.,0.,1.32*y)],tone if k%2 else 'Blanco')
        for a in (-.34,.3):
            g.box(a*size,-.3*size,.025*size,.24*size,.56*size,.05*size,rng.choice(telas))


def banistas(name, at, long, low, high, count, h, rng):
    """Bathers on the sand and in the shallows: standing, lying on towels, wading."""
    f = Frame(name)
    for _ in range(count):
        t = rng.random()**.8
        x, d, turn = at(rng.uniform(.3,long-.3),low+(high-low)*t)
        out = -fondo(x,d)
        if out > .55:
            continue
        if out > .02:
            skin = rng.choice(('Piel','Piel clara','Piel morena'))
            f.tube((x,d,sea-.02),(x,d,sea+.36*h),.12*h,rng.choice(telas+(skin,)*6),.13*h,n=4)
            f.lump(x,d,sea+.46*h,.08*h,.08*h,.1*h,rng.choice(('Pelo','Pelo claro',skin)),n=4,bands=2)
        elif rng.random() < .55:
            figura(f,x,d,suelo_playa(x,d),h*rng.choice((.7,.95,1.,1.05)),rng,True)
        else:
            z = suelo_playa(x,d)
            g = f.child(x,d,z,rng.uniform(0.,180.))
            g.box(0.,0.,.03*h,.55*h,1.15*h,.05*h,rng.choice(telas))
            g.box(0.,.05*h,.11*h,.22*h,.8*h,.12*h,rng.choice(('Piel','Piel clara','Piel morena')))
        if rng.random() < .07 and out < -.3:
            z, r = suelo_playa(x,d), .62*h
            a, b = x+.5*h, d+.2*h
            f.tube((a,b,z),(a,b,z+1.05*h),.03*h,'Blanco',n=3)
            cloth = rng.choice(telas)
            for i in range(6):
                u, v = 2*pi*i/6, 2*pi*(i+1)/6
                f.face([(a+r*cos(u),b+r*sin(u),z+.92*h),(a+r*cos(v),b+r*sin(v),z+.92*h),(a,b,z+1.2*h)],cloth if i%2 else 'Blanco')


def suelo_playa(x, d):
    return sea+.045+.19*max(0.,fondo(x,d))


def playas(rng):
    banistas('Bañistas de La Concha',en_concha,largo_concha-1.,.15,2.9,330,.125,rng)
    banistas('Bañistas de Ondarreta',en_ondarreta,largo_ondarreta,.7,3.5,190,.2,rng)
    f = Frame('Toldos de La Concha')
    toldos(f,en_concha,4.2,largo_concha-3.8,((.36,'Azul donostiarra'),(.8,'Rojo')),.34,.2,rng,suelo_playa)
    f = Frame('Toldos de Ondarreta')
    toldos(f,en_ondarreta,2.2,largo_ondarreta-.5,((.4,'Azul donostiarra'),(.92,'Verde')),.5,.31,rng,suelo_playa,7)
    sombrillas(Frame('Sombrillas de Ondarreta'),en_ondarreta,largo_ondarreta,1.5,3.1,46,.42,rng,suelo_playa)
    # Bathing rafts, anchored in front of both beaches.
    f = Frame('Gabarrones')
    for x,d,turn in ((6.3,68.6,12.),(6.2,46.6,-20.)):
        g = f.child(x,d,sea+.02,turn)
        k = 1.25 if d < 50. else .85
        g.box(0.,0.,.05*k,.62*k,.42*k,.1*k,'Blanco')
        g.box(0.,0.,.108*k,.58*k,.38*k,.012*k,'Azul claro')
        g.box(.2*k,.1*k,.22*k,.14*k,.14*k,.22*k,'Blanco')
        for i in range(6):
            figura(f,x+rng.uniform(-.24,.16)*k,d+rng.uniform(-.14,.14)*k,sea+.13*k,.15*k,rng,True)


def la_perla(rng):
    """The bath house of La Perla on the sand, white, with its arcades and corner pavilions."""
    x, d, h = en_concha(largo_concha*.5,.42)
    f = Frame('La Perla',x,d,acera-.02,degrees(h))
    f.box(0.,0.,-.2,2.5,.62,.5,'Marfil')
    f.box(0.,-.02,.06,2.56,.7,.03,'Blanco')
    for i in range(15):
        a = -1.17+2.34*i/14
        panel(f,a,-.316,-.17,.1,.24,vidrios[(1,2,3,4)[i%4]])
    f.box(0.,.06,.2,1.1,.42,.27,'Blanco')
    for i in range(8):
        panel(f,-.48+.96*i/7,-.156,.2,.09,.17,vidrios[(2,3,4)[i%3]])
    for s in (-1,1):
        f.box(s*1.03,0.,.19,.36,.44,.27,'Marfil')
        panel(f,s*1.03,-.224,.18,.2,.18,vidrios[4])
        cupula(f,s*1.03,0.,.325,.2,.3,'Pizarra clara')
    f.shape([(-.58,-.18,.335),(.58,-.18,.335),(.58,.3,.335),(-.58,.3,.335),(-.44,.06,.47),(.44,.06,.47)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Pizarra')
    # The two clocks at the ramp to the beach.
    for s in (.33,.375):
        x, d, h = en_concha(largo_concha*s,-.05)
        g = Frame('Relojes de La Concha',x,d,acera,degrees(h))
        lathe(g,[(0.,.05),(.06,.05),(.06,.032),(.42,.026),(.42,.05),(.45,.05)],'Blanco',6)
        g.box(0.,0.,.53,.15,.07,.15,'Blanco')
        panel(g,0.,-.038,.53,.11,.11,'Farol')
        g.lump(0.,0.,.64,.03,.03,.05,'Blanco',n=5,bands=2)


ocupado = []        # plots of the houses that stand in the open, as (x, d, width, length, turn)


def en_paseo(name, s, r, w, l):
    """A frame for a building whose front stands r metres behind the sea wall."""
    x, d, h = en_concha(s,-r)
    f = Frame(name,x,d,town+.02,degrees(h))
    a, b = world(f,0.,l*.5)
    ocupado.append((a,b,w+.1,l+.3,h))
    return f


def ayuntamiento(rng):
    """The town hall, once the Grand Casino: two towers over the gardens of Alderdi Eder."""
    f = Frame('Ayuntamiento',2.35,77.45,town+.03,-14.)
    ocupado.append((*world(f,0.,.5),2.5,1.8,radians(-14.)))
    f.box(0.,.55,.42,2.1,1.05,.95,'Arenisca')
    for i in range(4):
        x = -.36+.24*i
        for z,h in ((.17,.24),(.47,.24),(.74,.17)):
            panel(f,x,.021,z,.13,h+.04,'Marfil')
            panel(f,x,.016,z,.085,h,vidrio(rng))
    for z in (.32,.62,.88):
        f.box(0.,.02,z,2.14,.06,.035,'Marfil')
    f.box(0.,-.05,.2,1.0,.22,.34,'Marfil')
    for i in range(5):
        panel(f,-.4+.2*i,-.164,.18,.12,.26,'Sombra')
    f.shape([(-1.06,.02,.9),(1.06,.02,.9),(1.06,1.08,.9),(-1.06,1.08,.9),(-.8,.36,1.12),(.8,.36,1.12),(.8,.74,1.12),(-.8,.74,1.12)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Pizarra')
    for s in (-1,1):
        g = f.child(s*.62,.05,0.)
        g.box(0.,.12,.72,.32,.34,1.5,'Arenisca')
        for z in (.2,.5,.78,1.12):
            panel(g,0.,-.055,z,.12,.2,vidrio(rng,True))
        for z in (.96,1.3,1.46):
            g.box(0.,.12,z,.38,.4,.035,'Marfil')
        lathe(g.child(0.,.12,1.47),[(0.,.15),(.17,.14),(.17,.18),(.21,.18),(.3,.17),(.42,.1),(.46,.04),(.66,.008)],'Pizarra',8)
        for z,k in ((1.55,.05),):
            for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
                g.box(a*.17,.12+b*.18,z,.04,.04,.18,'Marfil')
        g = f.child(s*1.0,.1,0.)
        g.box(0.,.1,.5,.36,.4,1.06,'Arenisca')
        for z in (.18,.48,.78):
            panel(g,0.,-.105,z,.16,.2,vidrio(rng))
        g.shape([(-.2,-.12,1.03),(.2,-.12,1.03),(.2,.32,1.03),(-.2,.32,1.03),(-.09,.02,1.26),(.09,.02,1.26),(.09,.18,1.26),(-.09,.18,1.26)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Pizarra')
    f.light('Luz del Ayuntamiento',(0.,-1.1,.25),13.,.2,'ffc684',(0.,.2,.7))
    # Alderdi Eder: tamarisks and flower beds between the town hall and the beach.
    woods, trunks = Bosque('Alderdi Eder',8), Frame('Tamarindos • troncos')
    beds = Frame('Parterres de Alderdi Eder')
    for i in range(26):
        x, d = 1.9+2.4*rng.random(), 76.75+.55*rng.random()
        if fondo(x,d) > 1.75:
            tamarindo(woods,trunks,x,d,town+.03,rng.uniform(.24,.32),rng)
    for i in range(7):
        x, d = 1.7+.36*i, 76.62+.03*i
        if fondo(x,d) > 1.7:
            lathe(beds.child(x,d,town+.02),[(0.,.12),(.03,.11)],rng.choice(('Rojo','Amarillo','Rosa fuerte','Césped')),7)
    woods.plant()


def hotel_de_londres(rng):
    """The Hotel de Londres y de Inglaterra: white, with bays, a tall mansard and corner domes."""
    w, l, s = 2.1, 1.15, .225
    f = en_paseo('Hotel de Londres',largo_concha*.185,1.74,w,l)
    top = casa(f,w,l,5,s,rng,'Cal','Blanco','miradores','Pizarra',0,1.2)
    for x in (-1,1):
        f.box(x*.93,.1,.72,.3,.3,1.46,'Cal')
        for j in range(5):
            panel(f,x*.93,-.055,.38+s*j,.17,.15,vidrio(rng))
        cupula(f,x*.93,.1,1.45,.2,.46)
    f.box(0.,-.02,top-.13,.44,.1,.3,'Blanco')
    f.box(0.,-.075,top-.1,.34,.012,.07,'Farol')
    f.light('Luz del hotel',(0.,-.9,.3),8.,.2,'ffd09a',(0.,0.,.8))


def frente(rng):
    """The row of cream fronts and slate roofs along the bay."""
    looks = (('Crema','Marfil','miradores'),('Arenisca','Marfil','balcones'),('Marfil','Blanco','miradores'),('Dorada','Marfil','balcones'),('Cal','Blanco','miradores'),('Crema','Blanco','balcones'),('Rosa','Marfil','miradores'))
    s, k = .75, 0
    while s < largo_concha*.68:
        w = rng.choice((.98,1.12,1.25,1.4))
        if abs(s+.5*w-largo_concha*.185) < .5*w+1.1:
            s += .1
            continue
        if abs(s+.5*w-largo_concha*.265) < .55*w+.22:
            s += .1
            continue                                                    # the avenue
        x, d, _ = en_concha(s+w*.5,-2.4)
        if suelo(x,d) > town+.5:
            s += .2
            continue
        tone, trim, look = looks[k%len(looks)]
        l = 1.05
        floors = rng.choice((4,5,5,5)) if s < largo_concha*.56 else rng.choice((3,4,4))
        f = en_paseo('Frente de La Concha',s+w*.5,1.74+rng.uniform(0.,.03),w,l)
        top = casa(f,w,l,floors,.225,rng,tone,trim,look,rng.choice(('Pizarra','Pizarra','Pizarra clara')),0,1.3)
        if k%3 == 1:
            cupula(f,(-1)**k*(w*.5-.16),.14,top-.28,.16,.42)
        s, k = s+w+(.02 if k%3 else .24), k+1
    # Miraconcha: villas among trees where the hill comes down to the bay.
    woods, trunks = Bosque('Miraconcha',29,7,4), Frame('Tamarindos • troncos')
    s, k = max(s+.3,largo_concha*.69), 0
    while s < largo_concha-.5:
        w = rng.choice((.72,.82,.94))
        tone, trim = (('Cal','Blanco'),('Ladrillo','Piedra lisa'),('Crema','Blanco'),('Verde agua','Blanco'),('Rosa','Marfil'))[k%5]
        f = en_paseo('Villas de Miraconcha',s+.5*w,2.35+.25*(k%2),w,.72)
        x, d = world(f,0.,.36)
        lift = max(0.,suelo(x,d)-town)
        f = f.child(0.,0.,lift)
        casa(f,w,.72,2+(k%3 == 0),.25,rng,tone,trim,'miradores' if k%2 else 'balcones','Pizarra',0,1.5)
        f.box(0.,.36,-.3,w+.1,.8,.6,'Piedra')
        for _ in range(9):
            a, r = s+rng.uniform(-.3,w+.5), rng.uniform(-3.7,-1.85)
            if s-.08 < a < s+w+.08 and r < -2.25+.0:
                continue
            x, d, _h = en_concha(min(largo_concha-.05,a),r)
            h = rng.uniform(.36,.62)
            trunks.tube((x,d,suelo(x,d)-.05),(x,d,suelo(x,d)+.5*h),.03*h,'Corteza',n=3)
            woods.add(x,d,suelo(x,d)+.72*h,.36*h,.36*h,rng.choice((0,1,1,2,3)))
            woods.add(x+.18*h,d-.1*h,suelo(x,d)+.6*h,.27*h,.24*h,rng.choice((0,1,2)))
        s, k = s+w+rng.uniform(.5,.8), k+1
    woods.plant()


# --- Urgull and the old port ------------------------------------------------------------------

def cristo(f, h):
    """The Sacred Heart on its chapel."""
    lathe(f,[(0.,.17*h),(.05*h,.16*h),(.3*h,.12*h),(.55*h,.12*h),(.74*h,.135*h),(.82*h,.07*h),(.84*h,.045*h)],'Cal',8)
    f.lump(0.,0.,.92*h,.068*h,.075*h,.09*h,'Cal',n=7,bands=4)
    f.tube((-.12*h,-.01*h,.74*h),(-.24*h,-.1*h,.6*h),.045*h,'Cal',.03*h,n=5)
    f.line([(.12*h,0.,.74*h),(.21*h,-.06*h,.7*h),(.18*h,-.12*h,.9*h)],.04*h,'Cal',n=5)


def urgull_monte(rng):
    """Castle, chapel and Christ on the summit, batteries and paths in the woods and the Paseo Nuevo round the foot."""
    x, d = urgull
    z = min(exacto([(x+a,d+b) for a in (-.7,0.,.7) for b in (-.7,0.,.7)]))
    f = Frame('Castillo de la Mota',x,d,z,-12.)
    outline = [(-1.05,-.5),(-.5,-.86),(.45,-.8),(1.05,-.36),(1.1,.4),(.5,.8),(-.6,.8),(-1.1,.34)]
    prism(f,outline,-.55,.2,'Muro de costa','Césped')
    for (a,b),(c,e) in zip(outline,outline[1:]+outline[:1]):
        n = max(2,round(hypot(c-a,e-b)/.15))
        for i in range(n):
            t = (i+.5)/n
            f.child(a+t*(c-a),b+t*(e-b),0.,degrees(atan2(e-b,c-a))).box(0.,0.,.24,.09,.05,.1,'Muro de costa')
    prism(f,[(-.52,-.34),(.42,-.34),(.42,.36),(-.52,.36)],.1,.44,'Piedra oscura','Losa')
    for i in range(6):
        panel(f,-.44+.16*i,-.345,.3,.05,.09,'Sombra')
    g = f.child(-.02,.02,.42)
    g.box(0.,0.,.22,.4,.4,.44,'Piedra')
    for a in (-1,1):
        g.box(a*.2,-.2,.24,.05,.05,.5,'Piedra lisa')
    panel(g,0.,-.205,.17,.12,.26,'Sombra')
    lathe(g.child(0.,0.,.44),[(0.,.21),(.04,.21),(.04,.13),(.1,.12)],'Piedra lisa',8)
    cristo(g.child(0.,0.,.53),.68)
    f.tube((-.86,.1,.2),(-.86,.1,.95),.012,'Blanco',n=4)
    for i in range(3):
        f.face([(-.86+.11*i,.1,.72),(-.86+.11*(i+1),.1+.02*(i%2),.72),(-.86+.11*(i+1),.1+.02*(i%2),.92),(-.86+.11*i,.1,.92)],'Blanco' if i != 1 else 'Azul donostiarra')
    f.light('Luz de la Mota',(-1.6,-2.4,-.2),26.,.25,'ffcb8c',(0.,0.,.3))
    f.light('Luz del Cristo',(.9,-1.3,.35),11.,.08,'f4f2ff',(-.02,.02,1.1))
    # Batteries lower on the slope.
    b = Frame('Baterías de Urgull')
    for a,e,turn,w in ((-7.1,74.9,-58.,1.5),(-6.2,72.9,-34.,1.5),(-4.1,72.6,2.,1.7),(-2.4,73.4,28.,1.3),(-7.6,77.2,-80.,1.4)):
        g = b.child(a,e,suelo(a,e),turn)
        g.box(0.,0.,.0,w,.12,.5,'Muro de costa')
        for i in range(int(w/.16)):
            g.box(-w*.5+.08+.16*i,0.,.28,.09,.12,.08,'Muro de costa')
        g.box(0.,.3,.16,w,.5,.06,'Losa')
    # Paths, and trees everywhere else.
    ways = [curve(p,.16) for p in ([(-2.1,71.9),(-3.6,71.6),(-5.6,72.),(-6.9,73.3),(-7.2,75.2),(-6.5,76.2)],[(-1.7,73.4),(-3.1,73.3),(-4.8,73.6),(-5.9,74.7),(-5.9,75.9),(-5.2,76.)])]
    way = Frame('Caminos de Urgull')
    for line in ways:
        for p,q in zip(line,line[1:]):
            way.face([(a,e,suelo(a,e)+.07) for a,e in (beside(p,-.09),beside(p,.09),beside(q,.09),beside(q,-.09))],'Senda')
    paths = np.array([p[:2] for line in ways for p in line])
    woods = Bosque('Urgull',7)
    n = 0
    while n < 900:
        a, e = rng.uniform(-8.9,-1.3), rng.uniform(69.8,82.5)
        inland = fondo(a,e)
        if inland < .72+.25*rng.random() or hypot((a-x)/1.35,(e-d)/1.15) < 1. or suelo(a,e) < sea+.55 or np.min((paths[:,0]-a)**2+(paths[:,1]-e)**2) < .03:
            continue
        n += 1
        r = rng.uniform(.14,.27)*(1. if e < 78. else 1.2)
        patch = float(bd._fractal(np.array([.55*a]),np.array([.55*e]),51,3)[0])
        woods.add(a,e,suelo(a,e)+.55*r,r,.92*r,rng.choice((0,0,1,2) if patch < 0. else (1,1,3,2,3)))
    woods.plant()


def paseo_nuevo(rng):
    """The promenade cut into the foot of Urgull, with its white parapet over the rocks."""
    line = desplazada(tramo(14.2,26.6)[0],-.5,24)
    z = sea+.5
    f = Frame('Paseo Nuevo')
    pared(f,line,.17,sea+.0,z+.05,'Muro de costa')
    cinta(f,line,-.2,.17,z,'Losa')
    pared(f,line,-.2,z-.02,z+.22,'Peñasco claro')
    for p,q in zip(line[::2],line[2::2]):
        a, b = beside(p,.15), beside(q,.15)
        f.tube((*a,z+.09),(*b,z+.09),.012,'Blanco',n=3)
        f.box(*a,z+.05,.02,.02,.1,'Blanco')
    for i in range(5,len(line)-4,9):
        a = beside(line[i],-.12)
        f.tube((*a,z),(*a,z+.3),.01,'Hierro',n=3)
        f.lump(*a,z+.31,.025,.025,.03,'Bombilla',n=5,bands=2)
    for _ in range(26):
        p = rng.choice(line)
        figura(f,*beside(p,rng.uniform(-.14,.1)),z,.12,rng)


def puerto(rng):
    """The little fishing port below Urgull: moles, coloured houses, moored boats, the Aquarium and the Náutico."""
    z = muelle+.02
    f = Frame('Puerto')
    line = desplazada(tramo(26.9,33.1)[0],0.,4)
    pared(f,line,.03,sea-.3,z,'Muelle')
    cinta(f,line,-.82,.03,z,'Losa')
    cinta(f,line,-.06,.03,z+.012,'Piedra lisa')
    pared(f,line,-.8,z-.02,town-.38,'Piedra')
    at, long = camino(line)
    for i in range(24):
        x, d, h = at(long*(i+.5)/24,-.77)
        q = f.child(x,d,z,degrees(h))
        if i%3 == 1:                                                    # parasols of the fish restaurants
            for k in range(6):
                a, b = 2*pi*k/6, 2*pi*(k+1)/6
                q.face([(.11*cos(a),-.2+.11*sin(a),.17),(.11*cos(b),-.2+.11*sin(b),.17),(0.,-.2,.22)],('Rojo','Azul','Verde')[i%3 if i%2 else 2] if k%2 else 'Blanco')
            q.tube((0.,-.2,0.),(0.,-.2,.18),.006,'Blanco',n=3)
        elif i%3 == 2:                                                  # nets and crates
            q.lump(.0,-.42,.03,.09,.06,.05,('Verde','Azul','Naranja')[(i//3)%3],n=6,bands=3)
            q.box(.13,-.45,.03,.07,.06,.06,'Madera')
    for _ in range(46):
        x, d, _h = at(rng.uniform(.1,long-.1),rng.uniform(-.66,-.08))
        figura(f,x,d,z,.125,rng)
    def mole(points, w, parapet=False):
        line = curve(points,.2)
        for r in (-w*.5,w*.5):
            for p,q in zip(line,line[1:]):
                a, b = beside(p,r), beside(q,r)
                quad = [(*a,sea-.3),(*b,sea-.3),(*b,z+.02),(*a,z+.02)]
                f.face(quad if r > 0 else quad[::-1],'Muelle')
        cinta(f,line,-w*.5,w*.5,z+.02,'Losa')
        p = line[-1]
        lathe(f.child(p[0],p[1],0.),[(sea-.3,w*.62),(z+.025,w*.62)],'Muelle',8)
        if parapet:
            pared(f,line,w*.5-.03,z,z+.12,'Piedra')
            pared(f,[(*q[:2],q[2]+pi) for q in line[::-1]],-(w*.5-.09),z,z+.12,'Piedra')
        return line
    mole([(-1.45,71.6),(-.7,71.2),(.2,71.25),(1.05,71.7)],.3,True)
    mole([(2.45,74.1),(2.1,73.2),(1.75,72.65)],.26)
    mole([(.35,74.4),(.45,73.4),(.4,72.7)],.2)
    for (x,d),tone in (((1.05,71.7),'Señal verde'),((1.75,72.65),'Señal roja')):
        g = Frame('Balizas del puerto',x,d,z)
        lathe(g,[(0.,.07),(.05,.06),(.26,.045),(.26,.07),(.29,.07)],'Verde' if tone.endswith('verde') else 'Rojo',7)
        g.lump(0.,0.,.33,.035,.035,.045,tone,n=6,bands=3)
    # Fishermen's houses in a row along the quay, over their arcade.
    tones = ('Celeste','Crema','Rosa','Verde agua','Ocre','Cal','Terracota','Celeste','Crema')
    for i in range(9):
        t = i/8
        x, d = -1.3+1.95*t, 73.4+2.2*t
        g = Frame('Casas del puerto',x,d,town-.44,54.+2.*(i%3))
        ocupado.append((*world(g,0.,.25),.36,.62,radians(54.)))
        h = .52+.1*((i*5)%3)
        g.box(0.,.25,h*.5-.15,.29,.5,h+.3,tones[i])
        panel(g,0.,-.005,.07,.2,.14,'Sombra')
        for j in range(3 if h > .6 else 2):
            for s in (-1,1):
                panel(g,s*.075,-.005,.25+.15*j,.066,.105,'Blanco')
                panel(g,s*.075,-.009,.25+.15*j,.04,.08,vidrio(rng))
            g.box(0.,-.02,.185+.15*j,.25,.045,.012,rng.choice(('Verde','Azul','Blanco')))
        g.shape([(-.16,-.05,h),(.16,-.05,h),(.16,.52,h),(-.16,.52,h),(-.16,.235,h+.15),(.16,.235,h+.15)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],rng.choice(('Teja','Teja vieja')))
    # Aquarium: an oceanographic palace on the rocks at the end of the port.
    g = Frame('Aquarium',-1.95,71.62,sea+.42,22.)
    g.box(0.,.4,.3,1.3,.7,.9,'Crema')
    for i in range(7):
        for zz in (.2,.48):
            panel(g,-.54+.18*i,.045,zz,.09,.16,vidrio(rng))
    g.box(0.,.4,.77,1.36,.76,.05,'Marfil')
    lathe(g.child(.62,.3,0.),[(-.2,.27),(.86,.27),(.86,.3),(.92,.3)],'Marfil',10)
    for k in range(5):
        a = -1.9+.5*k
        panel(g.child(.62+.262*sin(a+.9),.3-.262*cos(a+.9),0.,degrees(a+.9)),0.,-.004,.45,.09,.5,vidrio(rng,True))
    # The Real Club Náutico, a white ship of a building moored beside the beach.
    g = Frame('Real Club Náutico',2.0,74.42,muelle+.5,-24.)
    outline = [(-.62,-.2),(.45,-.24),(.68,-.1),(.72,.08),(.55,.24),(-.62,.24)]
    prism(g,outline,-.5,.16,'Blanco')
    prism(g,[(.9*a-.02,.82*b) for a,b in outline],.16,.36,'Blanco')
    prism(g,[(.6*a-.12,.6*b) for a,b in outline],.36,.5,'Blanco')
    for zz,k,m in ((-.2,1.,9),(.05,1.,9),(.27,.9,8),(.44,.6,5)):
        for i in range(m):
            panel(g,(-.55+1.*i/(m-1))*k-.02*(k < 1.)-.1*(k < .7),-.236*(k if k < 1. else 1.)-.006,zz,.085*k,.09,vidrio(rng,True))
    g.tube((-.2,0.,.5),(-.2,0.,.95),.012,'Blanco',n=4)
    # Boats along the moles.
    for i in range(34):
        x, d = rng.uniform(-.9,2.),rng.uniform(71.7,74.)
        if fondo(x,d) > -.2 or hypot(x-1.4,d-72.1) < .3 or min(abs(x-.43),1.) < .16:
            continue
        bote(Frame('Barcas del puerto',x,d,sea+.01,rng.choice((60.,240.))+rng.uniform(-8.,8.)),rng.uniform(.22,.32),rng.choice(('Blanco','Azul','Rojo','Verde','Celeste')),rng.random() < .3)


def kursaal():
    """Two leaning cubes of milky glass, lit from within, on their platform at the mouth of the Urumea."""
    f = Frame('Kursaal',-.35,88.5,town-.56,0.)
    f.box(.05,.3,-.02,2.6,1.5,.3,'Hormigón')
    for x,d,w,l,h,turn,lean in ((-.64,.2,1.06,.9,1.16,-20.,.13),(.8,.42,.82,.74,.93,14.,-.14)):
        g, n = f.child(x,d,.12,turn), 15
        rings = [[(.5*u*w+lean*h*t,.5*v*l-.05*h*t,h*t) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for t in (i/n for i in range(n+1))]
        for i,(low,high) in enumerate(zip(rings,rings[1:])):                # ribs of curved glass
            for j in range(4):
                g.face([low[j],low[(j+1)%4],high[(j+1)%4],high[j]],'Vidrio del Kursaal' if i%2 else 'Vidrio claro del Kursaal')
        g.face(rings[-1],'Vidrio claro del Kursaal')
        g.box(.12*w,-.5*l-.025,.3*h,.24*w,.03,.2*h,'Cristal')


def urumea(rng):
    """The mouth of the Urumea behind the old town, with the Zurriola and the María Cristina bridges."""
    f = Frame('Puentes del Urumea')
    z = sea+.42
    for (x0,d0),(x1,d1),w,grand in (((-.75,84.95),(.75,88.2),.42,False),((1.35,85.3),(2.75,88.),.36,True)):
        l, h = hypot(x1-x0,d1-d0), atan2(d1-d0,x1-x0)
        g = f.child(.5*(x0+x1),.5*(d0+d1),z,degrees(h))
        g.box(0.,0.,0.,l+.3,w,.07,'Marfil')
        g.box(0.,0.,.042,l+.3,.62*w,.012,'Asfalto')
        n = 3
        for s in (-1,1):
            g.box(0.,s*(.5*w-.012),.1,l+.2,.02,.02,'Blanco')
            for i in range(17):
                g.box((i/16-.5)*(l+.1),s*(.5*w-.012),.065,.018,.018,.07,'Blanco')
            for k in range(n):                                          # round arches with darkness below
                a, b = (k/n-.5)*l, ((k+1)/n-.5)*l
                arc = [(a+.05+(b-a-.1)*.5*(1.-cos(pi*i/10)),-.36+.31*sin(pi*i/10)) for i in range(11)]
                g.face([(p,s*.5*w,q) for p,q in [(a,-.45),*arc[:1],*arc,(b,-.45),(b,-.02),(a,-.02)]][::s],'Marfil')
            for i in range(4):
                a = (i/3-.5)*(l-.2)
                if grand:                                               # the obelisks of María Cristina
                    if i in (0,3):
                        g.box(a,s*(.5*w+.02),.17,.15,.15,.3,'Piedra lisa')
                        lathe(g.child(a,s*(.5*w+.02),.32),[(0.,.075),(.62,.045),(.72,.004)],'Cal',4)
                        g.lump(a,s*(.5*w+.02),1.08,.045,.045,.06,'Oro',n=6,bands=3)
                else:
                    g.tube((a,s*.5*w,.04),(a,s*.5*w,.42),.022,'Blanco',n=5)
                    g.lump(a,s*.5*w,.47,.05,.05,.075,'Farol',n=6,bands=3)
        for i in range(5):
            coche(g.child(rng.uniform(-.45,.45)*l,rng.choice((-.07,.07)),.05,rng.choice((0.,180.))),.2,rng.choice(pinturas))


# --- The island -------------------------------------------------------------------------------

def santa_clara(rng):
    """The wooded island in the mouth of the bay, its white lighthouse, the jetty and the small beach."""
    x, d = -.48, 62.75
    z = min(exacto([(x+a,d+b) for a in (-.3,.3) for b in (-.25,.25)]))
    f = Frame('Faro de Santa Clara',x,d,z,-14.)
    k = 1.35
    f.box(0.,.02*k,.02*k,.66*k,.52*k,.12*k,'Piedra')
    f.box(.02*k,.12*k,.2*k,.5*k,.3*k,.27*k,'Cal')
    f.shape([(a*k,b*k,c*k) for a,b,c in ((-.26,-.05,.33),(.3,-.05,.33),(.3,.29,.33),(-.26,.29,.33),(-.1,.12,.45),(.14,.12,.45))],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Teja')
    for i in range(3):
        panel(f,(-.13+.16*i)*k,-.035*k,.2*k,.06*k,.12*k,vidrios[3])
    g = f.child(-.18*k,-.08*k,0.)
    lathe(g,[(.02*k,.115*k),(.62*k,.09*k),(.62*k,.135*k),(.66*k,.135*k)],'Cal',10)
    lathe(g,[(.66*k,.078*k),(.81*k,.078*k)],'Linterna',8)
    lathe(g,[(.81*k,.105*k),(.85*k,.095*k),(.93*k,.03*k),(1.*k,.008*k)],'Zinc',8)
    for i in range(8):
        a = 2*pi*i/8
        g.tube((.125*k*cos(a),.125*k*sin(a),.66*k),(.125*k*cos(a),.125*k*sin(a),.73*k),.006,'Blanco',n=3)
    brillo(g,'Faro de Santa Clara',(0.,-.17*k,.76*k),9.,.06,'ffe2a6',dusk=.9)
    f.light('Luz del faro',(-.4,-.95,.1),6.,.1,'ffd9a0',(-.2,0.,.5))
    # Jetty, landing stage and the kiosk above the beach.
    g = Frame('Embarcadero de Santa Clara')
    line = curve([(3.57,62.2),(4.27,61.5),(4.97,61.1)],.2)
    for r in (-.1,.1):
        pared(g,line if r > 0. else [(*p[:2],p[2]+pi) for p in line[::-1]],.1,sea-.2,sea+.14,'Muelle')
    cinta(g,line,-.1,.1,sea+.146,'Losa')
    lathe(g.child(4.97,61.1,0.),[(sea-.2,.13),(sea+.14,.13)],'Muelle',8)
    for _ in range(9):
        figura(g,*beside(rng.choice(line),rng.uniform(-.06,.06)),sea+.14,.15,rng)
    k = Frame('Kiosko de la isla',2.82,62.1,suelo(2.82,62.1)+.02,18.)
    k.box(0.,.12,.12,.5,.26,.28,'Cal')
    k.shape([(-.3,-.06,.25),(.3,-.06,.25),(.3,.3,.25),(-.3,.3,.25),(-.14,.12,.36),(.14,.12,.36)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Teja')
    for i in range(3):
        panel(k,-.15+.15*i,-.012,.13,.08,.12,vidrios[4])
    ways = curve([(3.57,62.2),(2.97,61.7),(1.87,61.7),(.87,62.),(-.03,62.4)],.14)
    way = Frame('Senda de Santa Clara')
    for p,q in zip(ways,ways[1:]):
        way.face([(a,e,suelo(a,e)+.06) for a,e in (beside(p,-.07),beside(p,.07),beside(q,.07),beside(q,-.07))],'Senda')
    paths = np.array([p[:2] for p in ways])
    woods = Bosque('Santa Clara',19)
    n = 0
    while n < 430:
        a, e = rng.uniform(-3.2,4.5),rng.uniform(59.3,66.4)
        patch = float(bd._fractal(np.array([.7*a+3.]),np.array([.7*e]),53,3)[0])
        if fondo(a,e) < .42+.3*rng.random() or hypot(a-x,(e-d-.02)*1.2) < .8 or hypot(a-2.82,e-62.) < .5 or np.min((paths[:,0]-a)**2+(paths[:,1]-e)**2) < .03 or patch < -.28:
            continue
        if abs(a-x-.05) < .62 and d-1.5 < e < d:
            continue
        n += 1
        r = rng.uniform(.13,.26)
        woods.add(a,e,suelo(a,e)+.6*r,r,.95*r,rng.choice((0,1,1,2,3) if patch < .15 else (0,0,2,1)))
    woods.plant()


# --- Miramar ----------------------------------------------------------------------------------

def miramar(rng):
    """The English palace on its lawn: brick, sandstone and half-timbered gables under tiled roofs."""
    x, d = 9.75, 57.55
    z = min(exacto([(x+a,d+b) for a in (-1.3,0.,1.3) for b in (-.4,.3)]))
    f = Frame('Palacio de Miramar',x,d,z,-16.)
    def wing(x, d, w, l, h, gable=True, tone='Ladrillo'):
        g = f.child(x,d,0.)
        g.box(0.,l*.5,h*.5-.2,w,l,h+.4,tone)
        n = max(2,round(w/.25))
        for i in range(n):
            a = w*((i+.5)/n-.5)
            for zz in (.2,.52):
                if zz < h-.1:
                    panel(g,a,-.005,zz,.58*w/n,.23,'Piedra lisa')
                    panel(g,a,-.01,zz,.4*w/n,.18,vidrio(rng,True))
        g.box(0.,-.012,.37,w+.02,.04,.03,'Piedra lisa')
        r = (.62*w if gable else .4*l)
        if gable:                                                       # the gable faces the viewer
            g.shape([(-w*.5,-.03,h),(w*.5,-.03,h),(0.,-.03,h+r)],[(0,1,2)],'Marfil')
            for a,b in (((-w*.5,h),(0.,h+r)),((w*.5,h),(0.,h+r)),((-w*.25,h),(-w*.25,h+.5*r)),((w*.25,h),(w*.25,h+.5*r)),((0.,h),(0.,h+r)),((-w*.5,h+.01),(w*.5,h+.01)),((-w*.27,h+.45*r),(w*.27,h+.45*r))):
                g.tube((a[0],-.035,a[1]),(b[0],-.035,b[1]),.013,'Entramado',n=3)
            g.shape([(-w*.56,-.08,h-.06),(0.,-.08,h+r+.03),(w*.56,-.08,h-.06),(-w*.56,l+.05,h-.06),(0.,l+.05,h+r+.03),(w*.56,l+.05,h-.06)],[(0,1,4,3),(1,2,5,4)],'Teja')
        else:
            g.shape([(-w*.5-.04,-.06,h-.03),(w*.5+.04,-.06,h-.03),(w*.5+.04,l+.06,h-.03),(-w*.5-.04,l+.06,h-.03),(-w*.5-.04,l*.5,h+r),(w*.5+.04,l*.5,h+r)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],'Teja')
    wing(0.,.3,2.7,.62,.68,False)
    wing(-1.02,0.,.66,1.,.72)
    wing(.92,-.05,.74,1.05,.74)
    wing(-.05,.1,.5,.7,.76)
    g = f.child(.42,.16,0.)
    g.box(0.,.1,.5,.32,.32,1.26,'Ladrillo')
    for zz in (.25,.6,.95):
        panel(g,0.,-.065,zz,.12,.18,vidrio(rng,True))
    lathe(g.child(0.,.1,1.13),[(0.,.24),(.03,.24),(.4,.02),(.5,.008)],'Pizarra',4,pi/4)
    for a,b in ((-1.02,.62),(-.55,.6),(.12,.62),(.92,.6),(1.25,.62)):
        f.box(a,b,1.18,.09,.09,.36,'Ladrillo')
        f.box(a,b,1.37,.12,.12,.03,'Piedra lisa')
    f.box(0.,-.32,-.06,3.1,.7,.16,'Losa')
    for i in range(16):
        f.box(-1.5+.2*i,-.66,.07,.04,.04,.1,'Piedra lisa')
    f.box(0.,-.66,.13,3.1,.05,.025,'Piedra lisa')
    f.light('Luz de Miramar',(-.3,-1.9,.2),12.,.2,'ffc684',(0.,.2,.6))
    # Garden: gravel walks, beds of hydrangeas and trees round the lawn.
    way = Frame('Sendas de Miramar')
    line = curve([(8.7,56.75),(7.9,56.7),(7.2,56.),(6.9,55.2),(7.6,54.4),(8.7,54.1),(10.,54.4)],.14)
    for p,q in zip(line,line[1:]):
        way.face([(a,e,suelo(a,e)+.045) for a,e in (beside(p,-.08),beside(p,.08),beside(q,.08),beside(q,-.08))],'Senda')
    woods = Bosque('jardín de Miramar',23)
    paths = np.array([p[:2] for p in line])
    n = 0
    while n < 250:
        a, e = rng.uniform(5.6,14.4),rng.uniform(53.,61.6)
        u, v = a-x, e-d
        edge = hypot(u/3.,v/2.5)
        if fondo(a,e) < .5 or np.min((paths[:,0]-a)**2+(paths[:,1]-e)**2) < .035 or abs(u) < 1.85 and -3.4 < v < 1.3 and not (v > 1.15) or edge < 1. and rng.random() < .9 or v < 0. and u < -.8 and edge < 1.4 and rng.random() < .8:
            continue
        n += 1
        r = rng.uniform(.14,.33)
        woods.add(a,e,suelo(a,e)+.62*r,r,1.05*r,rng.choice((0,1,1,2,3,3)))
    woods.plant()
    f = Frame('Hydrangea • Miramar')
    for _ in range(46):
        a, e = x+rng.uniform(-1.6,1.4), d-1.05-.12*rng.random()
        f.lump(a,e,suelo(a,e)+.05,.07,.06,.06,'Flor %d'%rng.randint(0,5),n=5,bands=2)


def jardines_de_ondarreta(rng):
    """Behind the near beach: a promenade with a white railing, lawns with flower beds, an avenue with trees and cars."""
    f = Frame('Paseo de Ondarreta')
    pared(f,ondarreta,.02,lambda x,d: suelo(x,d)-.4,acera,'Muro de costa')
    cinta(f,ondarreta,-.1,.05,acera+.012,'Piedra lisa')
    cinta(f,ondarreta,-.95,-.1,acera,'Losa')
    cinta(f,ondarreta,-.58,-.48,acera+.006,'Losa roja')
    pared(f,ondarreta,-3.32,town-.02,acera,'Piedra')
    cinta(f,ondarreta,-3.32,-.95,acera-.004,'Senda')
    cinta(f,ondarreta,-4.5,-3.32,town+.03,'Asfalto')
    cinta(f,ondarreta,-5.1,-4.5,acera,'Losa gris')
    for i in range(0,len(ondarreta)-3,4):
        cinta(f,ondarreta[i:i+3],-3.94,-3.9,town+.036,'Blanco')
    rail = Frame('Barandilla de Ondarreta')
    n = int(largo_ondarreta/.26)
    post = [en_ondarreta(largo_ondarreta*i/n,.0) for i in range(n+1)]
    for a,b in zip(post,post[1:]):
        rail.box(a[0],a[1],acera+.11,.026,.026,.2,'Blanco')
        for z in (.07,.2):
            rail.tube((*a[:2],acera+z),(*b[:2],acera+z),.01,'Blanco',n=3)
        rail.lump(.5*(a[0]+b[0]),.5*(a[1]+b[1]),acera+.135,.044,.018,.044,'Blanco',n=5,bands=2)
    beds, woods, trunks, flowers = Frame('Parterres de Ondarreta'), Bosque('Ondarreta',37,7,4), Frame('Tamarindos • troncos'), Frame('Terrace flowers • Ondarreta')
    s = .5
    while s < largo_ondarreta-2.4:
        e = s+2.35
        arriate(beds,[en_ondarreta(a,r)[:2] for a,r in ((s,-1.15),(.5*(s+e),-1.15),(e,-1.15),(e,-3.1),(.5*(s+e),-3.1),(s,-3.1))],.07,'Jardín',z=acera)
        x, d, _ = en_ondarreta(.5*(s+e),-2.1)
        lathe(beds.child(x,d,acera+.07),[(0.,.44),(.06,.42)],'Tierra',12)
        tones = rng.choice((('Rojo','Amarillo'),('Rosa fuerte','Blanco'),('Flor 0','Flor 5'),('Naranja','Amarillo')))
        for i in range(26):
            a, q = 2.39996*i, .4*sqrt((i+.5)/26)
            flowers.lump(x+q*cos(a),d+q*sin(a),acera+.17,.055,.055,.05,tones[q > .25],rng,n=5,bands=2)
        for a,r in ((s+.35,-1.45),(e-.35,-1.45),(s+.35,-2.8),(e-.35,-2.8)):
            tamarindo(woods,trunks,*en_ondarreta(a,r)[:2],acera+.07,rng.uniform(.55,.7),rng)
        for i in range(9):
            for r in (-1.27,-2.99):
                x, d, _ = en_ondarreta(s+.12+(e-s-.24)*i/8,r)
                woods.add(x,d,acera+.12,.11,.09,0)
        s = e+.42
    s = .6
    while s < largo_ondarreta-.3:                                       # plane trees along the avenue
        for r in (-3.2,-4.75):
            x, d, _ = en_ondarreta(s+rng.uniform(-.1,.1),r)
            h = rng.uniform(.8,1.)
            trunks.tube((x,d,acera),(x,d,acera+.6*h),.04*h,'Corteza',n=5)
            for k in range(4):
                a = 2.1*k+rng.random()
                woods.add(x+.2*h*cos(a)*(k > 0),d+.2*h*sin(a)*(k > 0),acera+h*(.8-.12*(k > 0)),.3*h,.28*h,rng.choice((0,1,1,2,3)))
        s += 1.5
    woods.plant()
    cars = Frame('Tráfico')
    s = .5
    while s < largo_ondarreta-.5:
        for r,way in ((-3.62,0.),(-4.2,180.)):
            if rng.random() < .6:
                x, d, h = en_ondarreta(s+rng.uniform(-.15,.15),r)
                coche(cars.child(x,d,town+.035,degrees(h)+way),.44,rng.choice(pinturas))
        s += rng.uniform(.7,1.6)
    lights, folk = Frame('Farolas de Ondarreta'), Frame('Paseantes de Ondarreta')
    s, i = .9, 0
    while s < largo_ondarreta-.4:
        farola_lejana(lights,*en_ondarreta(s,-.16)[:2],acera,.7,5. if i%3 == 1 else None)
        s, i = s+1.7, i+1
    for _ in range(74):
        x, d, _ = en_ondarreta(rng.uniform(.2,largo_ondarreta-.2),rng.choice((rng.uniform(-.9,-.15),rng.uniform(-.9,-.15),-4.8)))
        figura(folk,x,d,acera,rng.uniform(.2,.235),rng)


def escollos(rng):
    """Blocks of sandstone at the foot of Urgull, the island and the Pico del Loro."""
    f = Frame('Escollos')
    x, d = _loops[1][0].T.tolist()
    isla_line = [(a,b,atan2(q-b,p-a)) for a,b,p,q in zip(x,d,x[1:]+x[:1],d[1:]+d[:1])]
    for line,size in ((tramo(14.4,26.8)[0],.17),(isla_line,.15),(tramo(42.2,48.2)[0],.2),(tramo(55.8,57.)[0],.26)):
        for p in line:
            for _ in range(rng.choice((1,1,2))):
                r = rng.gauss(.0,.13)
                s = size*rng.uniform(.4,1.)*(1.5 if rng.random() < .1 else 1.)
                u, v = beside(p,r)
                wet = r > .0
                f.child(u,v,sea+(.0 if wet else .14)*rng.random()+.02,rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*rng.uniform(.6,.95),s*rng.uniform(.45,.8),'Roca mojada' if wet and rng.random() < .6 else rng.choice(('Peñasco','Peñasco claro')),rng,n=5,bands=3)


# --- The city ---------------------------------------------------------------------------------

def ciudad():
    """The old town below Urgull, the Ensanche behind La Concha and the Buen Pastor, down to the horizon."""
    base = lambda d: float(np.interp(d,*_floor.T))
    old = bd.City('Parte Vieja',1813,near=75.4,far=_far,top=skyline+.0015,level=town,turn=.62,shrink=.66,cell=(1.6,1.35),storey=.2,pitch=.15,street=.18,haze=(.13,.33),start=74.4)
    old.base, old.ground = (lambda d: base(d)-.45), lambda x,d: suelo(x,d)+.02
    for plot in ocupado:
        old.reserve(*plot)
    old.put(bd.church(1.75,2,wall='stone',trim='cream',roof='redtile',cap='stone',head='dome',clock=False),-.75,77.6,1.15,name='Santa María del Coro',flood=.4)
    old.put(bd.church(1.2,1,wall='stone',trim='cream',roof='redtile',cap='stone'),1.55,81.4,.7,name='San Vicente',flood=.3)
    old.fill(('old','old'),walls=('f0e2c4','e6d3ad','e9c9a0','f3ecdc','dcc6a6','d9b68c'),roofs=('b5593c','a34f36','c06a48','97523d'),lamps=2,lit=.34,leafy=.15,squares=.05,parks=0.,trees=('5b7d45','6d8d4c'),
             where=lambda x,d: d < 82.6 and x < min(3.,1.35+.28*(d-77.5)) and fondo(x,d) > .7 and suelo(x,d) < town-.2)
    new = bd.City('Ensanche',1864,near=79.5,far=_far,top=skyline+.0015,level=town,turn=.3,shrink=.6,cell=(2.9,2.4),storey=.215,pitch=.165,street=.34,haze=(.14,.34),start=78.9)
    new.base, new.ground = base, lambda x,d: suelo(x,d)+.02
    for plot in ocupado:
        new.reserve(*plot)
    new.put(bd.church(2.95,1,wall='stone',trim='cream',roof='slate',cap='stone',head='spire',slim=.95),5.15,91.2,-1.35,name='Buen Pastor',flood=.55)
    def kinds(x, d):
        if hypot((x-8.6)/1.9,(d-90.6)/2.1) < 1.:
            return 'park'
        return 'quarter'
    new.fill(kinds,walls=('f3e8cf','ecdcb8','e8d3a8','f5efe2','dfcaa2','e5cfb4'),roofs=('566070','4b5563','66707e','8e5a48','5d6674'),roof=('mansard','mansard','hip'),floors=(4,5,5,6),lamps=5,lit=.36,leafy=.5,
             trees=('44623f','547347','6b8650'),
             where=lambda x,d: fondo(x,d) > .75 and (x > max(2.6,1.75+.28*(d-77.5)) and d < 85. or d >= 85. and x > 3.4 or d > 88.2 and x > 1.3) and suelo(x,d) < base(d)+.9 and x < 13.6+.35*(d-79.))
    hill = bd.City('Aiete',1887,near=56.,far=_far,top=skyline+.0015,level=town,turn=.4,shrink=.5,cell=(3.6,3.),storey=.3,pitch=.24,street=.3,haze=(.09,.33),start=18.)
    hill.base, hill.ground = base, lambda x,d: suelo(x,d)+.02
    for plot in ocupado:
        hill.reserve(*plot)
    def hillside(x, d):
        return x > 11. and (suelo(x,d) >= base(d)+.22 and x > 12.4 and detras(x,d) > 3.9 and d > 55. or x > 13.6+.35*(d-79.) and d > 79. or suelo(x,d) > town+.3 and x > 20. and 19. < d <= 58.)
    def slopes(x, d):
        n = float(bd._noise(np.array([.3*x]),np.array([.36*d]),77)[0])
        return None if n > .08 else 'field' if n < -.44 and x > 15. else 'villas'
    hill.fill(slopes,walls=('f3ecdc','ecdcb8','f6f1e6','e2c9a6'),roofs=('b5593c','a34f36','c06a48','5d6674'),floors=(2,3,3),lamps=3,lit=.32,leafy=.25,drape=True,apron=.35,trees=('3a5c37','4c7044','62854a','7d9a55'),
              crops=('9db565','86a556','b3bd6f','7b9a50'),
              where=hillside)
    near = bd.City('Antiguo',1890,near=30.,far=78.,top=.44,level=town,turn=.36,shrink=.55,cell=(4.6,3.8),storey=.36,pitch=.27,street=.46,haze=(.03,.16),start=-15.)
    near.base, near.ground = (lambda d: town), lambda x,d: suelo(x,d)+.02
    for plot in ocupado:
        near.reserve(*plot)
    def quarter(x, d):
        n = float(bd._noise(np.array([.24*x]),np.array([.3*d]),71)[0])
        return 'villas' if detras(x,d) < 8.4 or n > .62 or d < 14. else 'park' if n < -.66 else 'quarter'
    near.fill(quarter,walls=('f1eadc','ece1cc','e6d6b6','d9c3a0','c98a66','f5efe2'),roofs=('b5593c','a34f36','c06a48','8c6a58','5d6674'),roof=('hip','hip','gable'),floors=(4,4,5,5,6),lamps=5,lit=.34,leafy=1.1,
              trees=('3a5c37','4c7044','62854a'),
              where=lambda x,d: x > 11.4 and d < 57. and (d > 26. or x > 17.6+.11*(26.-d)) and detras(x,d) > 5.7 and suelo(x,d) < town+.3)
    for part in (old,new,hill,near):
        part.stats()
    woods, rng = Bosque('Aiete',47,5,4), Random(77)
    X, D = np.meshgrid(np.arange(11.,46.,.62),np.arange(18.,107.,.62),indexing='ij')
    X, D = X+.3*bd._fractal(3.1*X,3.1*D,81,2), D+.3*bd._fractal(3.1*X+9.,3.1*D,82,2)
    N = bd._noise(.3*X,.36*D,77)
    for x,d,n in zip(X.ravel().tolist(),D.ravel().tolist(),N.ravel().tolist()):
        if n < .13 or not hillside(x,d) or abs(x*lens.scale(d,town)) > 24. or any(hypot(x-p[0],d-p[1]) < .55*max(p[2:4])+.2 for p in ocupado):
            continue
        k = .62 if d < 56. else max(.3,.62*exp(-(d-56.)/68.))
        r = k*rng.uniform(.7,1.15)
        woods.add(x,d,suelo(x,d)+.6*r,r,1.05*r,rng.choice((0,0,1,1,2,3)))
    woods.plant()


# --- Boats ------------------------------------------------------------------------------------

def bote(f, l, paint, mast=False):
    """A small boat at its buoy: hull, thwart or cabin, sometimes a mast."""
    f.shape([(-.5*l,-.13*l,0.),(.2*l,-.15*l,0.),(.52*l,0.,0.),(.2*l,.15*l,0.),(-.5*l,.13*l,0.),
             (-.5*l,-.16*l,.13*l),(.2*l,-.18*l,.14*l),(.58*l,0.,.18*l),(.2*l,.18*l,.14*l),(-.5*l,.16*l,.13*l)],
            [(0,1,6,5),(1,2,7,6),(2,3,8,7),(3,4,9,8),(4,0,5,9),(5,6,7,8,9)],paint)
    f.box(.02*l,0.,.2*l,.34*l,.2*l,.12*l,'Blanco' if paint != 'Blanco' else 'Azul claro')
    if mast:
        f.tube((.08*l,0.,.14*l),(.08*l,0.,1.3*l),.018*l,'Acero',n=3)
        f.tube((.06*l,0.,.34*l),(-.4*l,0.,.35*l),.03*l,'Azul',n=3)


def casco(f, l, beam, paint, stripe, sheer=1., transom=False, deck='Madera'):
    """Swept hull along x with a sheer stripe, a gunwale and an inboard side."""
    last = None
    for u,b,h in ((-.49,.72 if transom else .3,.97),(-.4,.9 if transom else .66,.87),(-.2,.99,.8),(0.,1.,.76),
                  (.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.72,-.035*l),(.95,.4*top),(1.02,.88*top),(1.05,top),(.9,top),(.86,.76*top))
        flanks = [[((u*.98 if j < 2 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,part in enumerate(flanks):
                for j,tone in enumerate(('Quilla',paint,paint,stripe,stripe,'Madera')):
                    quad = [last[k][j],part[j],part[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],paint)
        last = flanks


def velero(f, l, stripe, wind=1.):
    """A yacht under sail, heeling a little."""
    casco(f,l,.32*l,'Blanco',stripe,.8,True)
    f.tube((.1*l,0.,.08*l),(.06*l,.04*l*wind,1.3*l),.011*l,'Acero',.006*l,n=4)
    for start,end,foot,head in ((.08,-.44,.2,1.26),(.48,.12,.16,1.)):
        rows = [[((start+(end-start)*u)*(1.-t)*l+.07*l*t,wind*l*(.14*sin(pi*u)*(1.-.5*t)+.05*u*(1.-t)+.04*t),(foot+(head-foot)*t)*l)
                 for u in (0.,.33,.66,1.)] for t in (0.,.14,.36,.6,.82,1.)]
        for j,(low,up) in enumerate(zip(rows,rows[1:])):
            for i in range(3):
                f.face([low[i],low[i+1],up[i+1],up[i]],stripe if j == 1 else 'Blanco')
    for x in (-.18,-.02):
        f.lump(x*l,-.1*l*wind,.24*l,.05*l,.06*l,.09*l,'Naranja',n=5,bands=2)
        f.lump(x*l,-.1*l*wind,.36*l,.035*l,.035*l,.04*l,'Piel',n=5,bands=2)


def trainera(f, l, paint, crew):
    """A racing trainera: thirteen oars in time and a cox standing in the stern."""
    casco(f,l,.13*l,paint,'Blanco',.55)
    for i in range(6):
        x = (-.3+.115*i)*l
        for s in (-1,1):
            f.tube((x,s*.02*l,.05*l),(x-.03*l,s*.02*l,.12*l),.019*l,crew,.022*l,n=5)
            f.lump(x-.034*l,s*.02*l,.14*l,.013*l,.013*l,.016*l,'Piel',n=5,bands=2)
            f.tube((x-.02*l,s*.03*l,.085*l),(x+.05*l,s*.27*l,.012*l),.0045*l,'Madera',n=3)
            f.box(x+.056*l,s*.29*l,.008*l,.03*l,.05*l,.008*l,'Blanco')
    f.tube((-.42*l,0.,.06*l),(-.42*l,0.,.17*l),.02*l,crew,.024*l,n=5)
    f.lump(-.42*l,0.,.195*l,.014*l,.014*l,.017*l,'Piel',n=5,bands=2)
    f.tube((-.4*l,0.,.13*l),(-.6*l,.05*l,.01*l),.005*l,'Madera',n=3)


def motora(f, l, paint, stripe):
    """The launch to the island: hull, a long glazed cabin with a white roof and passengers astern."""
    casco(f,l,.3*l,paint,stripe,1.05,True)
    f.box(.02*l,0.,.2*l,.5*l,.2*l,.14*l,'Blanco')
    f.box(.02*l,0.,.22*l,.47*l,.206*l,.07*l,'Cristal')
    f.box(0.,0.,.285*l,.6*l,.25*l,.025*l,'Blanco')
    f.tube((.1*l,0.,.3*l),(.1*l,0.,.52*l),.01*l,'Blanco',n=4)
    f.face([(.1*l,0.,.42*l),(-.02*l,.02*l,.42*l),(-.02*l,.02*l,.51*l),(.1*l,0.,.51*l)],stripe)


def gaviota(f, l, bank):
    """Wings spread, seen from the hill."""
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Blanco',n=6,bands=3)
    for s in (-1,1):
        f.shape([(.07*l,0.,.02*l),(-.09*l,0.,.02*l),(.08*l,s*.3*l,(.12+bank*s)*l),(-.05*l,s*.3*l,(.12+bank*s)*l),(-.06*l,s*.62*l,(.04+2.*bank*s)*l)],[(0,1,3,2),(2,3,4)],'Zinc')
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Blanco',n=5,bands=2)


def estela(x, d, turn, l, w):
    """The wake of a boat, laid on the water behind it."""
    f = Frame('Estelas',x,d,sea+.035,turn)
    for s in (-1,1):
        rows = [(-(.3+t)*l,s*(.12+.16*t)*w*l,(.05+.05*t)*w*l*(1.-.75*t)) for t in (0.,.4,.8,1.2,1.6)]
        for (a,b,c),(p,q,r) in zip(rows,rows[1:]):
            f.face([(a,b-c,0.),(a,b+c,0.),(p,q+r,0.),(p,q-r,0.)][::-s],'Blanco')


def barcos(rng):
    """Rows of boats at their buoys, sails in the bay and outside it, a trainera, the island launch and ships on the horizon."""
    n = 0
    for j in range(7):
        for i in range(9):
            x, d = 3.7+.78*i+.36*(j%2), 64.9+1.12*j-.06*i
            if -fondo(x,d) < 1.15 or hypot(x-6.3,d-68.6) < .75 or rng.random() < .1 or hypot(x-.7,(d-62.8)*1.1) < 4.6:
                continue
            n += 1
            bote(Frame('Barcas de La Concha',x+rng.uniform(-.08,.08),d+rng.uniform(-.08,.08),sea+.01,24.+rng.uniform(-9.,9.)),rng.uniform(.27,.4),rng.choice(('Blanco','Blanco','Blanco','Azul','Rojo','Verde','Celeste')),rng.random() < .3)
    for x,d,l,turn,stripe,wind in ((-4.5,54.6,.9,18.,'Azul donostiarra',1.),(1.3,52.4,.95,156.,'Rojo',1.),(4.2,55.2,.8,30.,'Azul',-1.),(-4.9,43.4,1.1,164.,'Verde',1.),(3.4,43.4,1.1,24.,'Naranja',-1.),(-9.6,61.6,.95,160.,'Azul',1.),
                                   (-13.6,71.,.85,20.,'Rojo',1.),(-9.,40.4,1.35,150.,'Azul donostiarra',1.),(-15.6,51.,1.1,158.,'Amarillo',1.),(-20.5,60.,1.,26.,'Azul',-1.),(-19.6,36.,1.35,152.,'Rojo',1.),(-23.4,23.,1.5,160.,'Verde',1.),(-17.,80.,.7,150.,'Naranja',1.),(-23.,-4.,1.7,158.,'Azul',1.)):
        velero(Frame('Veleros',x,d,sea+.02,turn),l,stripe,wind)
    for i in range(7):
        a, r = 2.39996*i, 1.15*sqrt((i+.4)/7.)
        velero(Frame('Optimist',5.7+r*cos(a),49.6+1.2*r*sin(a),sea+.02,150.+rng.uniform(-26.,26.)),.42,('Rojo','Amarillo','Azul claro','Naranja')[i%4])
    for x,d,turn,paint,crew in ((-2.7,48.2,160.,'Azul donostiarra','Azul claro'),(-.4,46.2,163.,'Vino','Blanco')):
        trainera(Frame('Traineras',x,d,sea+.02,turn),1.45,paint,crew)
        estela(x,d,turn,1.45,.5)
    motora(Frame('Motora de la isla',5.9,64.4,sea+.02,205.),.85,'Azul donostiarra','Blanco')
    estela(5.9,64.4,205.,.85,1.)
    f = Frame('Gaviotas')
    for a,b,z in ((-12.8,-6.,-3.4),(-13.8,-3.5,-4.2),(-14.6,-15.,-3.8),(-9.4,9.5,-1.),(-3.2,12.,-1.6),(1.4,14.5,-2.4),(-13.,12.,-3.2),(-15.6,4.,-5.),(.8,19.,-3.5),(9.6,14.,-1.8)):
        gaviota(f.child(a,b,z,rng.uniform(0.,360.)),.46,rng.uniform(-.12,.12))
    bd.put(bd.ship(2.6,'cargo',hull='35506b'),'Mercante en el horizonte',-12.4,88.6,sea,.12,haze=.3)
    bd.put(bd.ship(1.9,'container',hull='7a3b30'),'Portacontenedores en el horizonte',-20.6,90.2,sea,3.,haze=.36)
    f = Frame('Pesqueros')
    for x,d,turn,paint in ((-11.4,28.,152.,'Verde'),(-17.4,68.,20.,'Rojo')):
        g = f.child(x,d,sea+.02,turn)
        l = 1.6 if d < 50. else .95
        casco(g,l,.34*l,paint,'Blanco',1.15,True)
        g.box(.1*l,0.,.24*l,.24*l,.2*l,.22*l,'Blanco')
        g.box(.12*l,0.,.29*l,.22*l,.208*l,.07*l,'Cristal')
        g.box(.1*l,0.,.36*l,.3*l,.24*l,.02*l,'Rojo')
        g.tube((-.04*l,0.,.34*l),(-.04*l,0.,.74*l),.012*l,'Blanco',n=4)
        g.tube((-.04*l,0.,.5*l),(-.4*l,0.,.6*l),.009*l,'Blanco',n=4)
        g.lump(-.3*l,0.,.13*l,.1*l,.1*l,.06*l,'Verde',n=6,bands=3)


# --- The hilltop of Igueldo: ground -----------------------------------------------------------

def enlosado(name, warm, cool, joint, wide, deep, turn=0.):
    """Paving in slabs, laid along a direction of the plan."""
    mat = surface(name,warm,.84,texture=(cool,(1.4,1.4,1.4),.008))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    where, uv = add('ShaderNodeNewGeometry').outputs['Position'], add('ShaderNodeCombineXYZ')
    for slot,(a,b) in enumerate(((cos(turn),sin(turn)),(-sin(turn),cos(turn)))):
        dot = add('ShaderNodeVectorMath')
        dot.operation = 'DOT_PRODUCT'
        dot.inputs[1].default_value = xyz(a,b,0.)
        link(where,dot.inputs[0])
        link(dot.outputs['Value'],uv.inputs[slot])
    bond = add('ShaderNodeTexBrick')
    link(uv.outputs[0],bond.inputs[0])
    for slot,value in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(joint)),('Scale',1.),
                       ('Brick Width',wide),('Row Height',deep),('Mortar Size',.022),('Mortar Smooth',.5)):
        bond.inputs[slot].default_value = value
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = .7
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])


enlosado('Baldosa','d8c7a8','c2ad8b','9b876a',.62,.62,.3)
enlosado('Baldosa rosada','c99a80','b78468','8f6852',.42,.42,.3)
surface('Tarima','a9764c',.7,texture=('86582f',(1.2,9.,9.),.01))
surface('Pista','3f4a57',.28,.2)
surface('Toldo crema','f7ecd2',.7)

# Everything paved on the hilltop lies inside this outline, half a metre from the edge.
explanada = [(-11.1,-21.9), (-10.9,-14.), (-10.1,-4.2), (-9.25,1.2), (-7.45,4.1), (-3.9,5.4), (0.,5.68), (2.65,4.65), (4.25,2.4), (5.2,-.9), (5.7,-4.7), (6.8,-9.2), (8.9,-14.7), (10.65,-21.9)]
parque = [(-3.4,-10.9), (2.6,-10.9), (3.8,-9.7), (4.05,-6.9), (4.,-3.9), (3.6,-1.2), (2.75,1.4), (1.1,2.9), (-1.2,3.1), (-2.9,2.2), (-3.8,.3), (-3.95,-3.), (-4.05,-6.), (-4.1,-9.7)]
muro_d = -22.25


def arriate(f, outline, h, soil='Césped', kerb='Piedra lisa', z=0.):
    """A raised bed with a stone kerb."""
    prism(f,outline,z-.05,z+h,kerb,kerb)
    x, d = sum(p[0] for p in outline)/len(outline), sum(p[1] for p in outline)/len(outline)
    inner = [(p[0]+.09*(x-p[0])/max(.2,hypot(x-p[0],d-p[1])),p[1]+.09*(d-p[1])/max(.2,hypot(x-p[0],d-p[1]))) for p in outline]
    f.face([(*p,z+h+.012) for p in inner],soil)


def redondo(x, d, r, n=14, stretch=1., turn=0.):
    return [(x+r*cos(2*pi*i/n)*cos(turn)-r*stretch*sin(2*pi*i/n)*sin(turn),d+r*cos(2*pi*i/n)*sin(turn)+r*stretch*sin(2*pi*i/n)*cos(turn)) for i in range(n)]


def dentro(outline, x, d):
    inside = False
    for (a,b),(c,e) in zip(outline,outline[1:]+outline[:1]):
        if (b > d) != (e > d) and x < a+(c-a)*(d-b)/(e-b):
            inside = not inside
    return inside


def hortensias(f, x, d, z, s, rng, tones=(0,1,2,3,4,5), flowers=None):
    """A hydrangea bush: dark leaves under domes of blue, violet and pink."""
    leaves = Frame('Crown clusters • hortensias')
    first = len(leaves.parts.faces)
    g = leaves.child(x,d,z+.42*s)
    g.spray(0.,0.,0.,1.02*s,1.02*s,.62*s,'Hortensia %d'%rng.randint(1,3),rng,n=5)
    g.finish_crown(first)
    tone = rng.choice(tones)
    n = flowers or rng.randint(7,10)
    for i in range(n):
        a, q = 2.39996*i+rng.random(), .84*s*sqrt((i+.5)/n)
        r = s*rng.uniform(.17,.25)
        f.lump(x+q*cos(a),d+q*sin(a),z+.52*s+.52*s*sqrt(max(0.,1.-(q/s)**2)),r,r,.72*r,'Flor %d'%(tone if rng.random() < .75 else rng.choice(tones)),rng,n=5,bands=3)


def balaustrada(f, line, r, z, h=.5, step=.2, pier=8, mat='Cal', lamps=()):
    """A stone balustrade along a line, with piers at even distances."""
    at, long = camino(line)
    n = max(2,round(long/step))
    last = None
    for i in range(n+1):
        x, d, turn = at(min(long-1e-4,long*i/n),r)
        g = f.child(x,d,z,degrees(turn))
        if i%pier == 0 or i == n:
            g.box(0.,0.,.5*h+.02,.17,.17,h+.04,mat)
            g.box(0.,0.,h+.05,.22,.22,.05,mat)
            if i//pier in lamps:
                g.lump(0.,0.,h+.15,.085,.085,.085,'Farol',n=8,bands=4)
        else:
            lathe(g,[(.06,.04),(.12,.062),(.24*h/.5+.02,.036),(h-.06,.05)],mat,5,lid=False)
        if last:
            (a,b), (c,e) = last, (x,d)
            u, v = e-b, a-c
            k = .075/max(1e-6,hypot(u,v))
            for lo,hi,q in ((0.,.07,1.),(h-.07,h+.02,1.15)):
                p = [(a-u*k*q,b-v*k*q),(a+u*k*q,b+v*k*q),(c+u*k*q,e+v*k*q),(c-u*k*q,e-v*k*q)]
                f.shape([(*s,z+lo) for s in p]+[(*s,z+hi) for s in p],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],mat)
        last = x, d


def persona(f, rng, h=.46, arms=False):
    """A visitor in summer clothes."""
    h *= rng.uniform(.88,1.1)
    cloth, legs, skin = rng.choice(telas), rng.choice(('Marino','Marino','Cal','Azul','Piel')), rng.choice(('Piel','Piel','Piel clara','Piel morena'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.2*h,-.04*h,1.02*h) if arms else (s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Pelo','Pelo','Pelo claro','Cal','Rojo')),.045*h,n=6)


def sentado(f, rng, h=.46):
    """Someone on a seat .2 m high, facing -d."""
    cloth, skin = rng.choice(telas), rng.choice(('Piel','Piel clara','Piel morena'))
    f.tube((0.,.02,.2),(0.,.04,.4),.05,cloth,.056,n=6)
    for s in (-1,1):
        f.tube((s*.03,.01,.21),(s*.035,-.14,.2),.028,'Marino',n=4)
        f.tube((s*.035,-.14,.2),(s*.035,-.15,0.),.024,'Marino',n=4)
        f.tube((s*.055,.03,.37),(s*.05,-.1,.29),.015,skin,n=3)
    f.lump(0.,.035,.46,.034,.036,.042,skin,n=6,bands=2)
    f.tube((0.,.045,.465),(0.,.045,.51),.038,rng.choice(('Pelo','Pelo claro','Cal')),.024,n=6)


def banco(f, rng, people=0):
    """A park bench of white slats on iron legs."""
    for s in (-1,1):
        f.box(s*.3,.0,.1,.03,.24,.2,'Hierro')
        f.box(s*.3,.13,.28,.03,.03,.32,'Hierro')
    for y in (-.08,0.,.08):
        f.box(0.,y,.21,.72,.065,.025,'Blanco')
    for z in (.3,.39):
        f.box(0.,.12,z,.72,.022,.065,'Blanco')
    for i in range(people):
        sentado(f.child(-.2+.4*i,0.,0.),rng)


def farola(f, watts=9., h=1.5, tone='Hierro'):
    """A cast-iron lamp with a globe."""
    lathe(f,[(0.,.075),(.1,.07),(.13,.045),(.3,.03),(h-.12,.02),(h-.1,.045),(h-.05,.045)],tone,7)
    f.lump(0.,0.,h+.05,.09,.09,.1,'Farol',n=9,bands=5)
    f.tube((0.,0.,h+.13),(0.,0.,h+.2),.05,tone,.005,n=6)
    if watts:
        brillo(f,'Farola del parque',(0.,-.03,h-.12),watts,.1,'ffc77f')


# --- The Torreón ------------------------------------------------------------------------------

def ochavado(a, c, b=None):
    """A square of half width a with its corners cut by c."""
    return [(-a+c,-a),(a-c,-a),(a,-a+c),(a,a-c),(a-c,a),(-a+c,a),(-a,a-c),(-a,-a+c)]


def cara(f, a, k, z=0.):
    """A frame on side k of a tower, half a turn for k = 2. Its front looks outwards."""
    t = radians(90.*k)
    return f.child(a*sin(t),-a*cos(t),z,90.*k)


def vano(g, x, z, w, h, arch=False, trim='Piedra lisa', glass=None, sill=True):
    """A window in a stone surround, with a round head if asked. Two panes of unequal width."""
    t = .06
    def head(w, h, d, mat):
        pts = [(x-w*.5,d,z-h*.5),(x+w*.5,d,z-h*.5),(x+w*.5,d,z+h*.5)]
        if arch:
            pts += [(x+w*.5*cos(pi*i/8),d,z+h*.5+w*.5*sin(pi*i/8)) for i in range(1,8)]
        g.face(pts+[(x-w*.5,d,z+h*.5)],mat)
    head(w+2*t,h+t,-.03,trim)
    for a,b in ((x-w*.5-t,x+w*.5+t),):
        rim = [(a,z-h*.5-t*.5),(a,z+h*.5)]+([(x-(w*.5+t)*cos(pi*i/8),z+h*.5+(w*.5+t)*sin(pi*i/8)) for i in range(1,8)] if arch else [(a,z+h*.5+t*.5),(b,z+h*.5+t*.5)])+[(b,z+h*.5),(b,z-h*.5-t*.5)]
        g.shape([(p,-.03,q) for p,q in rim]+[(p,.0,q) for p,q in rim],[(i,i+1,len(rim)+i+1,len(rim)+i) for i in range(len(rim)-1)],trim)
    head(w,h,-.036,'Hierro')
    cut = .44*w
    for a,b in ((x-w*.5+.016,x-w*.5+cut-.008),(x-w*.5+cut+.008,x+w*.5-.016)):
        for q in ((-.5*h+.016,.17*h-.01),(.17*h+.01,.5*h-(.016 if not arch else -.12*w))):
            g.face([(a,-.041,z+q[0]),(b,-.041,z+q[0]),(b,-.041,z+q[1]),(a,-.041,z+q[1])],glass or 'Vidrio 2')
    if sill:
        g.box(x,-.06,z-h*.5-t*.6,w+2.6*t,.1,.05,trim)


def bandera(label, x, d, z, width, rot, paint):
    """A flag in the breeze. paint(u, v) names the colour of a cell."""
    from city_kit import city_parts
    cols, rows = 16, 9
    b = city_parts()
    vertices = []
    for i in range(cols+1):
        u = i/cols
        for j in range(rows+1):
            v = j/rows
            curl = sin(u*7.7+.7*v)+.26*sin(u*14.6-v*1.3)
            vertices.append((width*(.945+.022*curl)*u,.13*width*u*curl,-width*(v*.64+u*(.09+.075*curl))))
    cells = {}
    for i in range(cols):
        for j in range(rows):
            t = i*(rows+1)+j
            cells.setdefault(paint((i+.5)/cols,(j+.5)/rows),[]).append((t,t+1,t+rows+2,t+rows+1))
    for tint,faces in cells.items():
        used = sorted(set(v for quad in faces for v in quad))
        local = {v:i for i,v in enumerate(used)}
        b.add([vertices[i] for i in used],[tuple(local[k] for k in quad) for quad in faces],tint)
    b.draw(label,x,d,z,rot)['breeze'] = 1.


def torreon(rng):
    """The tower of Igueldo, a lighthouse of 1778: cut corners above the ground floor, a glazed gallery and battlements."""
    f = torre
    prism(f,ochavado(2.05,.35),-.05,.1,'Piedra lisa','Losa')
    prism(f,ochavado(1.85,.3),.1,.22,'Piedra lisa','Losa')
    # Ground floor, square, with a balcony all round on its cornice.
    a, z1 = 1.52, 1.95
    prism(f,ochavado(a,.001),.2,z1,'Sillería')
    prism(f,ochavado(a+.05,.001),.2,.42,'Piedra')
    for s,t in ((-1,-1),(1,-1),(1,1),(-1,1)):
        for i in range(7):
            w = .3 if i%2 else .2
            f.box(s*(a-w*.5+.025),t*(a-(.5-w)*.5+.025),.54+.2*i,w,.5-w,.18,'Piedra lisa')
    for k in range(4):
        g = cara(f,a,k)
        if k == 0:
            vano(g,0.,.78,.62,.86,True,glass='Puerta',sill=False)
            g.box(0.,-.16,.26,.9,.3,.08,'Piedra lisa')
            for s in (-1,1):
                vano(g,s*.92,.98,.3,.5,True,glass=vidrios[3])
                g.tube((s*.5,-.06,1.36),(s*.5,-.12,1.4),.012,'Hierro',n=4)
                g.lump(s*.5,-.14,1.35,.04,.04,.065,'Farol',n=6,bands=3)
        else:
            for x in (-.74,0.,.74):
                vano(g,x,.98,.34,.52,True,glass=vidrios[(3,2,4)[(k+round(x*2))%3]])
    prism(f,ochavado(a+.12,.001),z1-.06,z1+.07,'Piedra lisa','Losa')
    prism(f,ochavado(a+.2,.001),z1+.04,z1+.1,'Piedra lisa','Losa')
    for k in range(4):
        g = cara(f,a+.12,k,z1+.1)
        n = 12
        for i in range(n):
            x = 2*(a+.12)*((i+.5)/n-.5)
            lathe(g.child(x,0.,0.),[(0.,.04),(.06,.055),(.14,.03),(.24,.045)],'Piedra lisa',5,lid=False)
        g.box(0.,0.,.27,2*(a+.12)+.12,.13,.06,'Piedra lisa')
        g.box(a+.12,0.,.17,.17,.17,.34,'Piedra lisa')
        g.lump(a+.12,0.,.42,.07,.07,.08,'Piedra lisa',n=7,bands=4)
    # The shaft with its cut corners.
    b, c, z2 = 1.3, .42, 6.2
    prism(f,ochavado(b,c),z1,z2,'Sillería')
    prism(f,ochavado(b+.05,c+.02),z1+.08,z1+.3,'Piedra')
    for z,o in ((3.3,.045),(4.72,.045)):
        prism(f,ochavado(b+o,c+.02),z,z+.09,'Piedra lisa')
    for k in range(4):
        g = cara(f,b,k)
        for j,z in enumerate((2.72,4.02,5.42)):
            vano(g,0.,z,.42,.66,j == 2,glass=vidrios[(3,1,2,4,0,3)[(k+2*j)%6]])
            if j == 1:
                g.box(0.,-.13,z-.36,.7,.2,.05,'Piedra lisa')
                for i in range(8):
                    g.box(-.315+.09*i,-.22,z-.2,.012,.012,.28,'Hierro')
                g.box(0.,-.22,z-.06,.66,.018,.018,'Hierro')
        t = radians(45.+90.*k)
        q = (b-c*.5)*sqrt(2.)
        h = f.child(q*sin(t),-q*cos(t),0.,45.+90.*k)
        for z in (2.9,4.15,5.5):
            h.box(0.,-.012,z,.2,.03,.5,'Piedra lisa')
            panel(h,0.,-.03,z,.09,.38,'Sombra')
        # Rounded buttress stones where the corners are cut.
        h.shape([(-.32,.0,z1+.1),(.32,.0,z1+.1),(0.,-.3,z1+.1),(0.,.0,z1+.62)],[(0,2,3),(2,1,3)],'Piedra lisa')
    # Brackets carry the gallery.
    e, m = 1.5, .47
    prism(f,ochavado(e-.06,m),z2-.05,z2+.07,'Piedra lisa')
    for k in range(8):
        t = radians(45.*k)
        q = b if k%2 == 0 else (b-c*.5)*sqrt(2.)
        g = f.child(q*sin(t),-q*cos(t),0.,45.*k)
        for i in range(7 if k%2 == 0 else 2):
            x = (-.78+.26*i) if k%2 == 0 else (-.13+.26*i)
            g.shape([(x-.05,0.,z2-.32),(x+.05,0.,z2-.32),(x+.05,0.,z2),(x-.05,0.,z2),(x-.05,-.17,z2-.08),(x+.05,-.17,z2-.08),(x+.05,-.17,z2),(x-.05,-.17,z2)],[(0,1,5,4),(4,5,6,7),(1,2,6,5),(3,0,4,7)],'Piedra lisa')
    prism(f,ochavado(e+.06,m),z2+.05,z2+.17,'Piedra lisa','Losa')
    # The gallery: panes of unequal width between stone posts, under a deep cornice.
    z3, z4 = z2+.42, z2+1.22
    prism(f,ochavado(e-.06,m),z2+.17,z3,'Sillería')
    prism(f,ochavado(e-.1,m),z3,z4,'Bronce')
    prism(f,ochavado(e-.02,m),z3-.02,z3+.05,'Piedra lisa')
    for k in range(8):
        t, wide = radians(45.*k), 2*(e-.1-m) if k%2 == 0 else m*sqrt(2.)
        q = e-.1 if k%2 == 0 else (e-.1-m*.5)*sqrt(2.)
        g = f.child(q*sin(t),-q*cos(t),0.,45.*k)
        cuts = (-.5,-.31,-.06,.21,.5) if k%2 == 0 else (-.5,.09,.5)
        for x0,x1 in zip(cuts,cuts[1:]):
            panel(g,wide*(x0+x1)*.5,-.006,.5*(z3+z4)+.02,wide*(x1-x0)-.05,z4-z3-.13,'Cristal del mirador')
        for x in cuts[1:-1]:
            g.box(wide*x,-.012,.5*(z3+z4),.045,.03,z4-z3,'Cal')
        if k%2 == 0:
            g.box(0.,-.012,z3+.58,wide,.024,.03,'Cal')
        for s in (-1,1):
            g.box(s*wide*.5,.02,.5*(z3+z4),.13,.13,z4-z3,'Piedra')
    prism(f,ochavado(e,m),z4,z4+.16,'Sillería')
    prism(f,ochavado(e+.16,m+.05),z4+.16,z4+.27,'Piedra lisa','Losa')
    # Battlements round the terrace.
    z5 = z4+.27
    for k in range(8):
        t, wide = radians(45.*k), 2*(e+.06-m) if k%2 == 0 else m*sqrt(2.)+.02
        q = e+.06 if k%2 == 0 else (e+.06-m*.5)*sqrt(2.)
        g = f.child(q*sin(t),-q*cos(t),z5,45.*k)
        g.box(0.,.08,.13-.004*(k%2),wide,.15,.28,'Sillería')
        n = 5 if k%2 == 0 else 1
        for i in range(n):
            x = wide*((i+.5)/n-.5)
            g.box(x,.08,.44,.25,.17,.36,'Sillería')
            g.box(x,.08,.64,.31,.23,.05,'Piedra lisa')
    f.box(.15,.35,z5+.32,.72,.72,.66,'Mampostería')
    f.box(.15,.35,z5+.67,.84,.84,.06,'Piedra lisa')
    panel(f,.15,-.016,z5+.28,.3,.5,'Puerta')
    for x,d in ((-.85,-.8),(-.5,-.95),(.75,-.9),(1.05,-.35),(-1.1,.1),(.95,.7)):
        persona(f.child(x,d,z5+.06,rng.uniform(0.,360.)),rng)
    f.tube((-.35,.2,z5),(-.35,.2,z5+2.25),.03,'Blanco',.014,n=6)
    f.lump(-.35,.2,z5+2.28,.035,.035,.035,'Oro',n=6,bands=3)
    x, d = world(f,-.34,.2)
    bandera('Bandera de Donostia',x,d,z5+2.2,.86,.1,lambda u,v: '2d6fb7' if u < .42 and v < .5 else 'faf7ee')
    for at,watts in (((-2.9,-2.7,.2),46.),((2.9,-2.5,.2),52.),((2.6,2.2,.2),20.)):
        f.light('Luz del Torreón',at,watts,.35,'ffc27a',(.25*at[0],.25*at[1],4.4))
    f.light('Luz del mirador',(0.,-2.6,z3+.4),7.,.3,'ffd19a',(0.,0.,z3+.4))


def mirador(rng):
    """The terrace over the bay: paving, balustrade, telescopes and hydrangeas."""
    f = Frame('Explanada de Igueldo')
    f.face([(*p,.02) for p in explanada],'Baldosa')
    # Bands of rose stone along the balustrade and round the tower.
    rim = [(p[0],p[1],p[2]) for p in _edge]
    first = next(i for i,p in enumerate(rim) if p[1] > -12.)
    last = max(i for i,p in enumerate(rim) if p[1] > -5.6 and p[0] > 0.)
    top = rim[first:last+1]
    cinta(f,top,.78,1.02,.034,'Baldosa rosada')
    x, d = world(torre,0.,0.)
    ring = [(x+3.05*cos(a),d+3.05*sin(a),a+pi/2) for a in [2*pi*i/40 for i in range(41)]]
    cinta(f,[p for p in ring],-.12,.12,.036,'Baldosa rosada')
    balaustrada(Frame('Balaustrada del mirador'),top,.42,.02,.46,.2,8,'Cal',(3,5,7,9,11,13,15,17))
    at, long = camino(top)
    f = Frame('Catalejos')
    for s in (.44,.53,.62,.71,.8):
        x, d, h = at(long*s,.85)
        g = f.child(x,d,.03,degrees(h)+180.)
        lathe(g,[(0.,.1),(.05,.09),(.07,.035),(.5,.03)],'Azul',7)
        g.tube((0.,.12,.52),(0.,-.17,.6),.06,'Zinc',.075,n=7)
        g.box(0.,.03,.45,.1,.1,.08,'Zinc')
        persona(f.child(*at(long*s,1.12)[:2],.03,degrees(h)+rng.uniform(-20.,20.)),rng)
    # Hydrangeas between the balustrade and the drop.
    flowers = Frame('Hydrangea • mirador')
    s = 1.2
    while s < long-.4:
        x, d, _ = at(s,rng.uniform(.0,.12))
        hortensias(flowers,x,d,-.22+.06*rng.random(),rng.uniform(.27,.38),rng,(0,0,1,1,2,3,4,5))
        s += rng.uniform(.62,.86)
    folk = Frame('Visitantes')
    for _ in range(26):
        x, d, h = at(rng.uniform(.18,.99)*long,rng.uniform(.8,1.7))
        if not dentro(parque,x,d) and hypot(x+6.35,d+1.3) > 2.8:
            persona(folk.child(x,d,.03,rng.uniform(0.,360.)),rng)
    g = Frame('Bancos')
    for s in (.5,.58,.67,.76,.85):
        x, d, h = at(long*s,1.62)
        if not dentro(parque,x,d+.1):
            banco(g.child(x,d,.03,degrees(h)),rng,rng.choice((0,1,2)))
    # Beds round the foot of the tower.
    beds = Frame('Parterres del Torreón')
    for a,b,r,turn in ((-8.75,-3.6,.62,.7),(-4.55,-4.35,.7,-.4),(-8.35,2.25,.62,.9)):
        arriate(beds,redondo(a,b,r,12,1.7 if a < -8. else .8,turn),.13)
        for i in range(5):
            t = (i-2)*.42*r
            q = (a-t*1.5*sin(turn),b+t*1.5*cos(turn)) if a < -8. else (a+t*cos(turn),b+t*sin(turn))
            hortensias(flowers,*q,.12,rng.uniform(.27,.36),rng)


# --- The funfair ------------------------------------------------------------------------------

via = [(-2.6,-9.9,.62), (-.8,-10.05,.62), (1.1,-9.9,.7), (2.65,-8.9,1.), (3.3,-6.9,1.55), (3.25,-4.4,2.15), (2.85,-1.9,2.7), (1.85,.5,3.05), (0.,1.85,3.05), (-1.8,1.5,2.35), (-2.95,-.1,1.25),
       (-2.75,-2.2,.8), (-1.3,-3.5,1.35), (.3,-3.1,2.), (1.55,-3.9,1.65), (1.6,-5.7,.9), (.3,-6.8,.8), (-1.3,-6.4,1.4), (-2.7,-6.9,1.15), (-3.3,-8.3,.72)]


def lazo(points, step):
    """Even samples of a closed curve in space."""
    fine = []
    n = len(points)
    for i in range(n):
        p = [points[(i+k)%n] for k in (-1,0,1,2)]
        for j in range(16):
            t = j/16
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t+(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in range(3)))
    fine.append(fine[0])
    cum = np.concatenate(([0.],np.cumsum(np.linalg.norm(np.diff(np.array(fine),axis=0),axis=1))))
    count = round(cum[-1]/step)
    s = np.linspace(0.,cum[-1],count,endpoint=False)
    return np.stack([np.interp(s,cum,np.array(fine)[:,a]) for a in range(3)],1)


def montana_suiza(rng):
    """The Montaña Suiza of 1928: red rails on white trestles over artificial rocks."""
    garden = Frame('Parque de la Montaña Suiza')
    arriate(garden,parque,.14)
    way = lazo(via,.125)
    n = len(way)
    T = np.roll(way,-1,0)-np.roll(way,1,0)
    T /= np.linalg.norm(T,axis=1)[:,None]
    bend = np.roll(T,-4,0)-np.roll(T,4,0)
    side = np.cross(T,(0.,0.,1.))
    side /= np.linalg.norm(side,axis=1)[:,None]
    lean = np.clip((bend*side).sum(1)*.75,-.42,.42)                     # the inside of a curve lies lower
    side = side-lean[:,None]*np.array((0.,0.,1.))
    side /= np.linalg.norm(side,axis=1)[:,None]
    up = np.cross(side,T)
    f = Frame('Montaña Suiza')
    loop = lambda pts: [tuple(p) for p in pts.tolist()]+[tuple(pts[0].tolist())]
    for s in (-1,1):
        f.line(loop(way+s*.19*side),.026,'Raíl rojo',n=5)
    f.line(loop(way-.12*up),.036,'Blanco',n=5)
    for i in range(0,n,3):
        a, b, c = way[i]-.21*side[i]-.02*up[i], way[i]+.21*side[i]-.02*up[i], way[i]-.12*up[i]
        for p,q in ((a,c),(b,c),(a,b)):
            f.tube(p.tolist(),q.tolist(),.013,'Blanco',n=3)
    ground = .15
    for i in range(0,n,8):
        p = way[i]
        high = float(p[2])-.14-ground
        if high < .16:
            continue
        flat = np.array((T[i][1],-T[i][0]))
        flat /= hypot(*flat)
        feet = [(p[:2]+s*(.17+.07*high)*flat).tolist() for s in (-1,1)]
        tops = [(p+s*.17*side[i]-.05*up[i]).tolist() for s in (-1,1)]
        for foot,head in zip(feet,tops):
            f.tube((*foot,ground-.03),head,.026,'Blanco',n=5)
            f.box(*foot,ground+.02,.12,.12,.07,'Hormigón')
        levels = [ground+high*k/max(1,round(high/.62)) for k in range(1,max(1,round(high/.62)))]
        def leg(j, z):
            t = (z-ground)/(tops[j][2]-ground)
            return feet[j][0]+t*(tops[j][0]-feet[j][0]), feet[j][1]+t*(tops[j][1]-feet[j][1]), z
        for k,z in enumerate(levels):
            f.tube(leg(0,z),leg(1,z),.014,'Blanco',n=3)
            low = levels[k-1] if k else ground+.08
            f.tube(leg(k%2,low),leg(1-k%2,z),.011,'Blanco',n=3)
    # Rocks under the track, with their heads below the rails.
    stones = Frame('Peñas de la Montaña Suiza')
    track = way.tolist()
    clear = lambda x,d,r: min((q[2]-.2 for q in track if (q[0]-x)**2+(q[1]-d)**2 < (r+.36)**2),default=2.1)
    for x,d,r,h in ((.55,.35,1.45,2.5),(1.75,-1.,1.1,2.2),(-.85,.15,1.2,2.),(2.55,-2.9,.9,1.6),(.5,-1.2,1.1,1.5),(-1.7,-.4,.8,1.15),(-1.6,-4.9,.85,1.),(.25,-5.05,.95,1.15),(2.5,-5.6,.75,1.2),(-.2,-8.3,1.05,1.),(1.6,-7.9,.8,1.),(-2.1,-8.2,.55,.5),(-1.,-1.9,.8,.95)):
        for k in range(15):
            a, q = 2.39996*k+rng.random(), r*sqrt((k+.4)/15)*.92
            s = r*rng.uniform(.3,.46)
            u, v = x+q*cos(a), d+q*sin(a)
            if not dentro(parque,u,v):
                continue
            top = min(h*(1.-.62*(q/r)**1.6)*rng.uniform(.82,1.08),clear(u,v,s*.8))
            z = max(.1,top-.62*s)
            stones.child(u,v,z,rng.uniform(0.,360.)).lump(0.,0.,0.,s*rng.uniform(.9,1.25),s*rng.uniform(.75,1.),.66*s,rng.choice(('Peñasco','Peñasco','Peñasco claro')),rng,n=7,bands=4)
            if z > .5:                                                  # the core below
                stones.child(u,v,.5*z,rng.uniform(0.,360.)).lump(0.,0.,0.,s*1.05,s*1.05,.62*z+.1,'Peñasco',rng,n=7,bands=4)
    greens = Frame('Hydrangea • Montaña Suiza')
    spots = 0
    while spots < 34:
        x, d = rng.uniform(-3.9,3.9), rng.uniform(-10.6,2.9)
        r = rng.uniform(.24,.36)
        if not dentro(parque,x,d) or not all(dentro(parque,x+q*cos(a),d+q*sin(a)) for q in (.3,) for a in (0.,1.57,3.14,4.71)) or min((q[2] for q in track if (q[0]-x)**2+(q[1]-d)**2 < (r+.3)**2),default=9.) < .95 or d < -9. and abs(x+.6) < 2.4:
            continue
        spots += 1
        hortensias(greens,x,d,.14,r,rng)
    # Trains: one over the summit, one in the station.
    def carro(i, tone, riders=True):
        o, t, s, u = way[i%n], T[i%n], side[i%n], up[i%n]
        at = lambda a,b,c: (o+a*t+b*s+(c+.05)*u).tolist()
        def solid(pts, faces, mat):
            f.shape([at(*p) for p in pts],faces,mat)
        def block(a0, a1, b, c0, c1, mat, taper=0.):
            solid([(a0,-b,c0),(a1,-b+taper,c0),(a1,b-taper,c0),(a0,b,c0),(a0,-b,c1),(a1,-b+taper,c1),(a1,b-taper,c1),(a0,b,c1)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
        block(-.34,.22,.21,.03,.24,tone)
        block(.22,.4,.21,.03,.17,tone,.07)
        block(-.36,-.3,.21,.24,.42,tone)
        block(-.35,.38,.215,.02,.055,'Oro',.01)
        block(-.06,-.02,.2,.24,.4,'Blanco')
        block(.16,.21,.17,.24,.3,'Blanco')
        for a in (-.22,.22):
            for b in (-.2,.2):
                f.tube(at(a,b*.86,-.02),at(a,b*1.06,-.02),.045,'Goma',n=6)
        if riders:
            for a in (-.18,.08):
                for b in (-.1,.1):
                    if rng.random() < .9:
                        cloth, skin = rng.choice(telas), rng.choice(('Piel','Piel clara','Piel morena'))
                        f.tube(at(a,b,.18),at(a,b,.4),.055,cloth,.05,n=5)
                        f.lump(*at(a,b,.47),.042,.042,.05,skin,n=6,bands=3)
                        f.tube(at(a-.01,b,.49),at(a-.01,b,.53),.045,rng.choice(('Pelo','Pelo claro')),.025,n=5)
                        for q in (-1,1):
                            f.tube(at(a,b+.05*q,.37),at(a+.07,b+.08*q,.62),.015,skin,n=3)
    crest = int(np.argmin((way[:,0]-.75)**2+(way[:,1]-1.55)**2))
    for k in range(4):
        carro(crest-7*k,('Laca roja','Laca roja','Laca roja','Laca roja')[k])
    dock = int(np.argmin((way[:,0]+.1)**2+(way[:,1]+10.05)**2))
    for k in range(4):
        carro(dock-7*k,'Azul donostiarra',k%2 == 0)
    for i in range(4,n,7):                                              # a string of bulbs along the outer rail
        f.lump(*(way[i]+.27*side[i]*(1 if i < .62*n else -1)-.03*up[i]).tolist(),.032,.032,.036,'Bombilla',n=5,bands=2)
    brillo(f,'Luz de las peñas',(-3.,-3.4,.7),12.,.2,'ffbf7a',(.6,-.4,1.3),dusk=.9)
    # Station: a platform under a striped canopy with bulbs along the edge.
    g = Frame('Estación de la Montaña Suiza')
    g.box(-.75,-10.62,.36,3.9,.62,.44,'Piedra lisa')
    g.box(-.75,-10.62,.59,3.94,.66,.03,'Tarima')
    g.box(1.42,-10.62,.2,.36,.5,.36,'Piedra lisa')
    for x in (-2.5,-1.35,-.15,1.):
        for d in (-10.86,-9.52):
            g.tube((x,d,.55 if d < -10. else .12),(x,d,1.86),.035,'Blanco',n=6)
    m = 12
    for i in range(m):
        x0, x1 = -2.85+4.2*i/m, -2.85+4.2*(i+1)/m
        rows = [(-11.05,1.78),(-10.62,1.98),(-10.2,2.05),(-9.75,1.98),(-9.34,1.8)]
        for (a,p),(b,q) in zip(rows,rows[1:]):
            g.face([(x0,a,p),(x1,a,p),(x1,b,q),(x0,b,q)],'Rojo' if i%2 else 'Toldo crema')
        g.shape([(x0,-11.05,1.78),(x1,-11.05,1.78),(x1,-11.06,1.64),(.5*(x0+x1),-11.06,1.59),(x0,-11.06,1.64)],[(0,4,3,2,1)],'Rojo' if i%2 else 'Toldo crema')
    for i in range(15):
        g.lump(-2.8+4.1*i/14,-11.09,1.8,.028,.028,.034,'Bombilla',n=5,bands=2)
    for z,w in ((2.16,1.7),):
        g.shape([(-1.65,-11.02,1.9),(.15,-11.02,1.9),(.15,-11.02,2.2),(-.35,-11.02,2.32),(-.75,-11.02,2.46),(-1.15,-11.02,2.32),(-1.65,-11.02,2.2)],[tuple(range(7))],'Laca roja')
        g.shape([(-1.56,-11.03,1.96),(.06,-11.03,1.96),(.06,-11.03,2.15),(-.4,-11.03,2.26),(-.75,-11.03,2.38),(-1.1,-11.03,2.26),(-1.56,-11.03,2.15)],[tuple(range(7))],'Toldo crema')
        for i in range(9):
            g.box(-1.32+.142*i,-11.04,2.07,.085,.012,.11,'Laca roja')
    brillo(g,'Luz de la estación',(-.75,-10.9,1.6),13.,.15,'ffc67a',dusk=.9)
    for i in range(9):
        persona(g.child(rng.uniform(-2.4,1.),rng.uniform(-10.82,-10.42),.61,rng.uniform(-60.,60.)),rng)
    # A white fence keeps the visitors off the lawn.
    fence = Frame('Valla de la Montaña Suiza')
    pts = parque+parque[:1]
    for (a,b),(c,e) in zip(pts,pts[1:]):
        if b < -10.5 and e < -10.5:
            continue
        m = max(1,round(hypot(c-a,e-b)/.36))
        for i in range(m):
            t = i/m
            fence.box(a+t*(c-a),b+t*(e-b),.33,.035,.035,.42,'Blanco')
        for z in (.3,.5):
            fence.tube((a,b,z),(c,e,z),.013,'Blanco',n=4)


def tiovivo(rng):
    """A carousel with two rings of horses under a striped tent."""
    f = Frame('Tiovivo',-7.55,-9.1,.02)
    lathe(f,[(0.,1.45),(.1,1.45),(.1,1.36),(.2,1.36)],'Laca roja',24)
    lathe(f,[(.2,1.34),(.215,1.34)],'Tarima',24)
    lathe(f,[(.2,.34),(1.66,.34)],'Toldo crema',10)
    for k in range(10):
        g = f.child(.336*cos(pi/10)*sin(2*pi*k/10),-.336*cos(pi/10)*cos(2*pi*k/10),0.,36.*k)
        panel(g,0.,-.006,.95,.15,.9,'Miradores' if k%2 else 'Laca roja')
        g.box(0.,-.01,1.5,.2,.03,.08,'Oro')
    n = 20
    ring = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n+1)]
    for i in range(n):
        (a,b), (c,e) = ring[i], ring[i+1]
        tone = 'Rojo' if i%2 else 'Toldo crema'
        rows = [(1.5,1.72),(1.02,2.02),(.5,2.26),(.09,2.62)]
        for (p,z),(q,y) in zip(rows,rows[1:]):
            f.face([(p*a,p*b,z),(p*c,p*e,z),(q*c,q*e,y),(q*a,q*b,y)],tone)
        f.face([(1.5*a,1.5*b,1.72),(1.5*a,1.5*b,1.56),(1.5*.5*(a+c)*1.01,1.5*.5*(b+e)*1.01,1.48),(1.5*c,1.5*e,1.56),(1.5*c,1.5*e,1.72)],tone if i%2 else 'Oro')
        f.lump(1.53*a,1.53*b,1.74,.035,.035,.04,'Bombilla',n=5,bands=3)
    lathe(f,[(2.6,.1),(2.68,.12),(2.76,.05),(2.95,.008)],'Oro',8)
    f.face([(0.,0.,2.95),(.28,.02,2.9),(0.,0.,2.8)],'Azul donostiarra')
    horse = ('Cal','Cal','Pelo claro','Marino','Cal')
    for k in range(18):
        outer = k < 11
        a, r = 2*pi*(k/11 if outer else (k-11)/7+.05), 1.14 if outer else .72
        x, d, z = r*cos(a), r*sin(a), .42+.09*sin(3.*k)
        f.tube((x,d,.2),(x,d,1.72),.014,'Oro',n=4)
        g = f.child(x,d,z,degrees(a)+90.)
        s, tone, cloth = 1. if outer else .84, rng.choice(horse), rng.choice(('Rojo','Azul','Verde','Lila','Amarillo'))
        g.lump(0.,0.,.1*s,.17*s,.062*s,.075*s,tone,n=7,bands=4)
        g.tube((.12*s,0.,.13*s),(.21*s,0.,.29*s),.05*s,tone,.032*s,n=5)
        g.tube((.19*s,0.,.29*s),(.29*s,0.,.23*s),.034*s,tone,.02*s,n=5)
        for u,q in ((.12,.2),(-.12,-.2)):
            for v in (-.035,.035):
                g.line([(u*s,v*s,.07*s),((u+.35*q)*s,v*s,-.02*s),((u+.12*q)*s,v*s,-.12*s)],.014*s,tone,n=3)
        g.tube((-.16*s,0.,.13*s),(-.24*s,0.,.01*s),.022*s,cloth,.01*s,n=4)
        g.box(-.01*s,0.,.165*s,.13*s,.13*s,.03*s,cloth)
        if k%3 != 1:
            g.tube((-.01*s,0.,.18*s),(-.01*s,0.,.36*s),.042,rng.choice(telas),.045,n=5)
            g.lump(-.01*s,0.,.42*s,.034,.034,.04,rng.choice(('Piel','Piel clara')),n=6,bands=2)
            g.tube((-.01*s,0.,.44*s),(-.01*s,0.,.475*s),.036,rng.choice(('Pelo','Pelo claro')),.02,n=5)
    brillo(f,'Luz del tiovivo',(0.,-1.05,1.45),15.,.2,'ffcf86',dusk=.95,evening=.35)
    for _ in range(9):
        a = rng.uniform(-2.9,.2)
        persona(f.child(1.95*cos(a),1.95*sin(a),.01,rng.uniform(0.,360.)),rng)


def caseta(f, w, roof, goods, rng, light=True):
    """A stall of the fair: a wooden box with a counter, a striped awning and a painted board."""
    f.box(0.,.45,.5,w,.9,1.,'Toldo crema')
    f.box(0.,-.006,.22,w+.02,.03,.44,roof)
    f.face([(-w*.46,-.004,.46),(w*.46,-.004,.46),(w*.46,-.004,.93),(-w*.46,-.004,.93)],'Sombra')
    f.box(0.,-.08,.46,w,.22,.04,'Tarima')
    for i in range(int(w/.13)):
        x = -w*.43+.13*i
        f.lump(x,-.03,.54,.045,.045,.055,rng.choice(goods),n=6,bands=2)
        f.lump(x,-.012,.78,.045,.02,.05,rng.choice(goods),n=6,bands=2)
    n = max(6,2*round(w/.32))
    for i in range(n):
        x0, x1 = w*1.06*(i/n-.5), w*1.06*((i+1)/n-.5)
        tone = roof if i%2 else 'Blanco'
        f.face([(x0,-.5,.86),(x1,-.5,.86),(x1,.02,1.06),(x0,.02,1.06)],tone)
        f.face([(x0,-.5,.77),(x1,-.5,.77),(x1,-.5,.86),(x0,-.5,.86)],tone)
        f.face([(x0,.02,1.06),(x1,.02,1.06),(x1,.48,1.26),(x0,.48,1.26)],tone)
        f.face([(x0,.48,1.26),(x1,.48,1.26),(x1,.94,1.02),(x0,.94,1.02)],tone)
    f.box(0.,-.02,1.24,w*.72,.05,.24,roof)
    f.box(0.,-.05,1.24,w*.66,.02,.17,'Toldo crema')
    for i in range(6):
        f.box(w*.56*((i+.5)/6-.5),-.063,1.24,.06,.012,.1,roof)
    for i in range(7):
        f.lump(w*1.04*(i/6-.5),-.52,.875,.024,.024,.03,'Bombilla',n=5,bands=2)
    if light:
        brillo(f,'Luz de la caseta',(0.,-.36,.74),5.,.08,'ffc77a',dusk=.95)


def autos_de_choque(rng):
    """The bumper cars on their dark floor under a wide striped roof."""
    f = Frame('Autos de choque',6.35,-16.9,.02,-9.)
    w, l = 3.7, 2.7
    f.box(0.,0.,.07,w+.3,l+.3,.16,'Laca roja')
    f.box(0.,0.,.155,w,l,.02,'Pista')
    for x in (-1.85,-.62,.62,1.85):
        for d in (-l*.5,l*.5):
            f.box(x,d,.86,.09,.09,1.44,'Blanco')
            f.box(x,d,1.5,.16,.16,.1,'Oro')
    f.box(0.,l*.5,.42,w,.04,.4,'Azul claro')
    for s in (-1,1):
        f.box(s*w*.5,.3,.42,.04,l*.7,.4,'Azul claro')
    n = 14
    a, b = w*.5+.28, l*.5+.28
    for i in range(n):
        x0, x1 = -a+2*a*i/n, -a+2*a*(i+1)/n
        tone = 'Azul donostiarra' if i%2 else 'Toldo crema'
        for (d0,z0),(d1,z1) in (((-b,1.6),(-.55,1.98)),((-.55,1.98),(.55,1.98)),((.55,1.98),(b,1.6))):
            f.face([(x0,d0,z0),(x1,d0,z0),(x1,d1,z1),(x0,d1,z1)],tone)
        f.face([(x0,-b,1.42),(x1,-b,1.42),(x1,-b,1.6),(x0,-b,1.6)],tone)
        f.lump(.5*(x0+x1),-b-.02,1.62,.034,.034,.04,'Bombilla',n=5,bands=3)
    for s in (-1,1):
        f.shape([(s*a,-b,1.6),(s*a,-.55,1.98),(s*a,.55,1.98),(s*a,b,1.6)],[(0,1,2,3)],'Azul donostiarra')
    for x,d,turn,tone in ((-1.2,-.5,30.,'Rojo'),(-.35,.35,160.,'Amarillo'),(.6,-.65,-40.,'Verde'),(1.25,.45,210.,'Azul'),(-1.35,.65,-70.,'Naranja'),(.35,.2,80.,'Lila')):
        g = f.child(x,d,.17,turn)
        prism(g,[(-.3,-.17),(.12,-.19),(.3,-.1),(.34,0.),(.3,.1),(.12,.19),(-.3,.17)],.03,.1,'Goma')
        prism(g,[(-.27,-.15),(.1,-.165),(.27,-.08),(.3,0.),(.27,.08),(.1,.165),(-.27,.15)],.1,.24,tone)
        g.box(-.25,0.,.3,.05,.28,.18,tone)
        g.tube((-.28,0.,.3),(-.28,0.,1.4),.01,'Acero',n=3)
        g.tube((-.1,0.,.2),(-.1,0.,.42),.055,rng.choice(telas),.05,n=5)
        g.lump(-.1,0.,.49,.04,.04,.048,'Piel',n=6,bands=2)
    for x in (-1.,1.):
        brillo(f,'Luz de los autos de choque',(x,-.3,1.4),9.,.2,'cfe2ff',dusk=.95,evening=.3)
    for _ in range(7):
        persona(f.child(rng.uniform(-1.7,1.7),rng.uniform(-1.95,-1.65),0.,rng.uniform(-50.,50.)),rng)


# --- The funicular ----------------------------------------------------------------------------

funi = 6.05, -7.45, 30.             # upper end of the line and its bearing from the x axis


linea = []                          # the funicular as the picture shows it, as (u, top)


def funicular(rng):
    """The funicular of 1912: the upper station, the inclined track with its passing loop and two wooden cars."""
    a = radians(funi[2])
    along = lambda s,r=0.: (funi[0]+s*cos(a)-r*sin(a),funi[1]+s*sin(a)+r*cos(a))
    S_ = [-1.6+.2*i for i in range(92)]
    raw = np.array(exacto([along(s) for s in S_]))
    level = np.minimum(.02,raw+.16)
    for _ in range(26):
        level[1:-1] = .25*level[:-2]+.5*level[1:-1]+.25*level[2:]
    level = np.maximum(level,np.minimum(.02,raw+.06))
    rail = lambda s: float(np.interp(s,S_,level))
    linea.extend(lens.see(*along(s),rail(s)) for s in S_)
    f = Frame('Funicular de Igueldo')
    half = lambda s: .46+.36*suave((s-6.6)/1.2)*suave((10.8-s)/1.2)
    for s0,s1 in zip(S_,S_[1:]):
        if s0 < .3:
            continue
        w0, w1 = half(s0), half(s1)
        rows = [[(*along(s,r),rail(s)+z) for r,z in ((-w-.1,-.9),(-w,0.),(w,0.),(w+.1,-.9))] for s,w in ((s0,w0),(s1,w1))]
        for k,mat in enumerate(('Mampostería','Hormigón','Mampostería')):
            f.face([rows[0][k],rows[1][k],rows[1][k+1],rows[0][k+1]],mat)
    offset = lambda s: .34*suave((s-6.6)/1.2)*suave((10.8-s)/1.2)
    for way in (-1,1):
        for g in (-.17,.17):
            f.line([(*along(s,way*offset(s)+g),rail(s)+.05) for s in S_ if s > -1.4 and (way > 0 or offset(s) > .012)],.018,'Acero',n=4)
    for s in [-1.3+.34*i for i in range(51)]:
        for way in ((-1,1) if offset(s) > .05 else (1,)):
            p, q = along(s,way*offset(s)-.27), along(s,way*offset(s)+.27)
            f.tube((*p,rail(s)+.02),(*q,rail(s)+.02),.03,'Madera',n=4)
    f.line([(*along(s,.0 if s < 6. or s > 11. else offset(s)),rail(s)+.09) for s in [1.4+.4*i for i in range(21)]],.008,'Hierro',n=3)
    def coche_funicular(s, lane):
        """Three compartments in steps, red outside and cream round the windows."""
        slope = (rail(s-.6)-rail(s+.6))/1.2
        for k in (-1,0,1):
            x, d = along(s+.56*k,lane)
            z = rail(s+.56*k)
            g = Frame('Coches del funicular',x,d,z,funi[2])
            g.box(0.,0.,.16+.14*slope,.58,.62,.16+.24*slope,'Hierro')
            g.box(0.,0.,.44+.2*slope,.575,.66,.36,'Laca roja')
            g.box(0.,0.,.64+.2*slope,.58,.67,.035,'Oro')
            for u in (-.27,0.,.27):
                for v in (-.31,.31):
                    g.box(u,v,.82+.2*slope,.045,.045,.36,'Laca roja')
            for v in (-.3,.3):
                for u in (-.135,.135):
                    g.face([(u-.1,v*1.03,.66+.2*slope),(u+.1,v*1.03,.66+.2*slope),(u+.1,v*1.03,.96+.2*slope),(u-.1,v*1.03,.96+.2*slope)],'Miradores')
            g.box(0.,0.,1.03+.2*slope,.62,.74,.07,'Toldo crema')
            g.box(0.,0.,1.08+.2*slope,.5,.5,.05,'Blanco')
            for u in (-.13,.13):
                g.lump(u,-.12,.78+.2*slope,.045,.045,.055,rng.choice(('Piel','Piel clara','Pelo')),n=5,bands=2)
        x, d = along(s+.9,lane)
        g = Frame('Coches del funicular',x,d,rail(s+.9),funi[2])
        for v in (-.2,.2):
            g.lump(-.02,v,.5+.2*slope,.03,.045,.045,'Farol',n=6,bands=3)
    coche_funicular(2.5,0.)
    coche_funicular(9.3,-.34)
    # The station: a white hall with a red-tiled roof, a clock and a canopy over the platform.
    f = Frame('Estación del funicular',funi[0],funi[1],.02,funi[2])
    f.box(-.3,.98,.62,2.5,1.05,1.3,'Cal')
    f.box(-.3,.98,.12,2.56,1.11,.3,'Piedra')
    for i,x in enumerate((-1.3,-.8,-.3,.2,.7)):
        vano(f.child(x,.455,0.),0.,.62,.3,.56,True,'Piedra lisa',vidrios[3] if i%2 else 'Puerta',False)
    g = f.child(-1.55,.98,0.,-90.)
    vano(g,0.,.66,.5,.62,True,'Piedra lisa','Puerta',False)
    f.shape([(-1.72,.3,1.25),(1.12,.3,1.25),(1.12,1.66,1.25),(-1.72,1.66,1.25),(-1.72,.98,1.86),(1.12,.98,1.86)],[(0,1,5,4),(2,3,4,5)],'Teja')
    for x in (-1.6,1.):
        f.shape([(x,.46,1.25),(x,1.5,1.25),(x,.98,1.74)],[(0,1,2)],'Cal')
    f.box(-.3,.98,1.88,2.86,.08,.05,'Teja vieja')
    f.box(-.3,.42,1.56,.5,.1,.5,'Cal')
    f.shape([(-.6,.33,1.8),(0.,.33,1.8),(-.3,.33,2.04),(-.6,.75,1.8),(0.,.75,1.8),(-.3,.75,2.04)],[(0,1,2),(1,4,5,2),(3,0,2,5)],'Teja')
    f.face([(-.3+.16*cos(2*pi*i/14),.365,1.58+.16*sin(2*pi*i/14)) for i in range(14)],'Farol')
    f.box(-.3,.36,1.62,.02,.012,.11,'Hierro')
    f.box(-.26,.36,1.58,.09,.012,.02,'Hierro')
    f.box(-.35,-.62,.14,2.3,.3,.3,'Losa')
    f.box(-.35,.36,.14,2.3,.18,.3,'Losa')
    for x in (-1.4,-.3,.8):
        f.tube((x,-.7,.2),(x,-.7,1.12),.03,'Rojo',n=5)
    f.shape([(-1.6,-.86,1.1),(.95,-.86,1.1),(.95,.45,1.3),(-1.6,.45,1.3)],[(0,1,2,3),(3,2,1,0)],'Rojo')
    for i in range(12):
        f.box(-1.5+.215*i,-.87,1.05,.1,.02,.1,'Toldo crema')
    for x in (-1.1,.4):
        persona(f.child(x,-.6,.29,rng.uniform(-40.,40.)),rng)
    brillo(f,'Luz de la estación del funicular',(-.35,-.35,1.02),9.,.12,'ffc77f',dusk=.95)
    # Lower station and its little square.
    x, d = along(16.9)
    g = Frame('Estación inferior',x,d,town+.02,funi[2])
    ocupado.append((*world(g,.9,0.),2.6,1.9,a))
    g.box(.9,0.,.55,2.1,1.5,1.3,'Cal')
    g.shape([(-.25,-.86,1.15),(2.05,-.86,1.15),(2.05,.86,1.15),(-.25,.86,1.15),(.2,0.,1.7),(1.6,0.,1.7)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Teja')
    for i in range(4):
        vano(g.child(.2+.48*i,-.75,0.),0.,.56,.26,.5,True,'Piedra lisa',vidrios[3],False)


def cafe(rng):
    """Tables under white and blue parasols, and an ice-cream kiosk."""
    f = Frame('Terraza del café')
    for i,(x,d) in enumerate(((-8.6,-13.5),(-7.1,-12.7),(-7.3,-14.5),(-5.6,-13.6),(-5.8,-15.3),(-8.6,-15.5))):
        g = f.child(x,d,.02,30.*i)
        g.tube((0.,0.,0.),(0.,0.,1.02),.017,'Blanco',n=5)
        tone = ('Azul donostiarra','Rojo')[i%2]
        for k in range(8):
            a, b = 2*pi*k/8, 2*pi*(k+1)/8
            g.face([(.58*cos(a),.58*sin(a),.86),(.58*cos(b),.58*sin(b),.86),(0.,0.,1.06)],tone if k%2 else 'Blanco')
            g.face([(.58*cos(a),.58*sin(a),.8),(.58*cos(b),.58*sin(b),.8),(.58*cos(b),.58*sin(b),.86),(.58*cos(a),.58*sin(a),.86)],tone if k%2 else 'Blanco')
        lathe(g,[(.3,.24),(.33,.24)],'Blanco',10)
        for k in range(4):
            a = 90.*k+20.
            q = g.child(.4*sin(radians(a)),-.4*cos(radians(a)),0.,a+180.)
            q.box(0.,0.,.1,.2,.2,.2,'Azul claro')
            q.box(0.,.1,.3,.2,.025,.2,'Azul claro')
            if rng.random() < .72:
                sentado(q,rng)
        for k in range(3):
            g.tube((.12*cos(2.*k),.12*sin(2.*k),.33),(.12*cos(2.*k),.12*sin(2.*k),.4),.02,('Vino','Amarillo','Blanco')[k],n=5)
    g = Frame('Quiosco de helados',3.,-13.6,.02,-12.)
    lathe(g,[(0.,.72),(.12,.72),(.12,.6),(1.02,.6)],'Toldo crema',8)
    for k in range(8):
        q = g.child(.6*cos(pi/8)*sin(k*pi/4),-.6*cos(pi/8)*cos(k*pi/4),0.,45.*k)
        q.box(0.,-.01,.3,.42,.03,.36,'Azul claro' if k%2 else 'Blanco')
        panel(q,0.,-.012,.76,.36,.4,'Miradores')
        q.box(0.,-.09,.52,.44,.16,.03,'Blanco')
    for i in range(16):
        a, b = 2*pi*i/16, 2*pi*(i+1)/16
        tone = 'Azul donostiarra' if i%2 else 'Blanco'
        g.face([(.98*cos(a),.98*sin(a),.98),(.98*cos(b),.98*sin(b),.98),(.3*cos(b),.3*sin(b),1.38),(.3*cos(a),.3*sin(a),1.38)],tone)
        g.face([(.98*cos(a),.98*sin(a),.87),(.98*cos(b),.98*sin(b),.87),(.98*cos(b),.98*sin(b),.98),(.98*cos(a),.98*sin(a),.98)],tone)
    lathe(g,[(1.36,.3),(1.44,.26),(1.52,.1),(1.72,.012)],'Azul donostiarra',10)
    brillo(g,'Luz del quiosco',(0.,-.88,.8),6.,.08,'ffd08c',dusk=.95)
    for x,d in ((-.4,-1.2),(0.,-1.25),(.25,-1.5),(.6,-1.15)):
        persona(g.child(x,d,0.,rng.uniform(-30.,30.)),rng)


def arbol(f, family, h, r, rng, count=7, flat=.8, tone=(1,4), trunk='Corteza'):
    """A broadleaf tree: a short trunk with two limbs and a full crown made of sprays."""
    mid = h-.95*r*flat
    f.tube((0.,0.,-.05),(.02*h,0.,mid),.045*h**.7,trunk,.03*h**.7,n=6)
    for t in (.6,3.4):
        f.tube((.015*h,0.,.62*mid),(.45*r*cos(t),.45*r*sin(t),mid+.1*r),.022*h**.7,trunk,.012*h**.7,n=4)
    crown = f.child(name='Crown clusters • parque')
    first = len(crown.parts.faces)
    for i in range(count):
        v = 1.-1.75*(i+.35)/count
        a, q = 2.39996*i+rng.random(), .6*r*sqrt(max(0.,1.-v*v))
        s = r*rng.uniform(.46,.58)
        crown.spray(q*cos(a),q*sin(a),mid+.62*r*flat*v,s,s,s*flat,'%s %d'%(family,max(tone[0],min(tone[1],round(tone[0]+(tone[1]-tone[0])*(.5+.45*v)+rng.uniform(-.6,.6))))),rng,n=6)
    crown.finish_crown(first)


def pino(f, h, rng):
    """A maritime pine: a leaning trunk and flat clouds of needles."""
    lean = rng.uniform(-.12,.12)*h
    f.line([(0.,0.,-.1),(.3*lean,.02*h,.4*h),(lean,.03*h,.86*h)],.045*h**.8,'Corteza',n=6)
    crown = f.child(name='Crown clusters • pinos')
    first = len(crown.parts.faces)
    for i in range(8):
        a, t = 2.39996*i+rng.random(), i/7
        q = h*(.27-.17*t)*rng.uniform(.8,1.15)
        z = h*(.62+.38*t)
        x, d = lean*(z/h)+q*cos(a), .03*h+q*sin(a)
        f.tube((lean*z/h*.94,.03*h,z-.1*h),(x,d,z-.02*h),.016*h,'Corteza',.008*h,n=4)
        s = h*rng.uniform(.17,.23)*(1.-.25*t)
        crown.spray(x,d,z,s,s,.5*s,'Pino %d'%rng.randint(1,4),rng,n=6)
    crown.finish_crown(first)


def plaza(rng):
    """The square of the fair: stalls, benches, lamps, flower beds, trees and visitors."""
    f = Frame('Casetas de la feria')
    for d,roof,goods in ((-12.6,'Rojo',('Amarillo','Rosa fuerte','Naranja','Blanco')),(-14.6,'Verde',('Rojo','Amarillo','Azul','Lila')),(-16.6,'Azul donostiarra',('Rosa fuerte','Blanco','Azul claro')),(-18.6,'Amarillo',('Rojo','Naranja','Verde'))):
        g = f.child(-10.35-.035*(d+12.6)*-1.,d,.02,87.)
        caseta(g,1.45,roof,goods,rng,d > -17.)
        for _ in range(3):
            persona(g.child(rng.uniform(-.5,.5),rng.uniform(-1.15,-.72),0.,rng.uniform(-40.,220.)),rng)
    beds, flowers = Frame('Parterres de la plaza'), Frame('Hydrangea • plaza')
    arriate(beds,redondo(-.5,-16.6,1.55,24),.16)
    for r,m,tones in ((1.12,11,(0,1)),(.5,5,(3,4))):
        for i in range(m):
            a = 2*pi*i/m+r
            hortensias(flowers,-.5+r*cos(a),-16.6+r*sin(a),.15,.34,rng,tones)
    lathe(beds.child(-.5,-16.6,.16),[(0.,.26),(.16,.24),(.2,.12),(.5,.09),(.54,.3),(.6,.34),(.66,.3)],'Piedra lisa',12)
    f = Frame('Terrace flowers • copa')
    for i in range(9):
        a = 2.4*i
        f.lump(-.5+.17*cos(a)*sqrt(i/9),-16.6+.17*sin(a)*sqrt(i/9),.9,.085,.085,.075,('Rojo','Amarillo','Rosa fuerte')[i%3],rng,n=6,bands=3)
    for x,d,r,k in ((-4.6,-18.6,.95,.55),(3.1,-18.9,.95,.55),(3.6,-11.9,.7,.5),(-4.7,-11.6,.62,.6)):
        arriate(beds,redondo(x,d,r,16,k),.15)
        arbol(Frame('Árboles de la plaza',x,d,.15),'Tamarindo',1.75,.72,rng,8,.8,(2,5))
        for i in range(4):
            a = 2*pi*i/4+.6
            hortensias(flowers,x+.68*r*cos(a),d+.68*r*k*sin(a),.14,.22,rng)
    g = Frame('Bancos')
    for i in range(8):
        a = 2*pi*i/8+.2
        banco(g.child(-.5+2.15*cos(a),-16.6+2.15*sin(a),.02,degrees(a)-90.),rng,rng.choice((0,1,2)))
    g = Frame('Farolas del parque')
    for i,(x,d,w) in enumerate(((-3.1,-14.1,10.),(2.1,-15.3,10.),(-3.,-19.6,10.),(1.9,-20.4,9.),(-6.6,-17.4,10.),(8.35,-20.2,9.),(-6.3,-6.6,9.),(4.75,-3.2,8.),(4.7,-11.3,8.),(-9.35,-7.3,8.))):
        farola(g.child(x,d,.02),w)
    folk = Frame('Visitantes')
    count = 0
    while count < 92:
        x, d = rng.uniform(-10.,9.8), rng.uniform(-21.4,-4.)
        if not dentro(explanada,x,d) or dentro(parque,x,d) or hypot(x+.5,d+16.6) < 1.75 or hypot(x+7.55,d+9.1) < 1.9 or hypot(x+6.35,d+1.3) < 2.9 or abs(x-6.35) < 2.3 and abs(d+16.9) < 1.9 or hypot(x-3.,d+13.6) < 1.1 or -9.3 < x < -5. and -16.1 < d < -12.1 \
           or hypot(x-5.2,d+6.6) < 2. or x < -9.4 and d < -11.6 or any(hypot(x-a,(d-b)/.6) < 1.2 for a,b in ((-4.6,-18.6),(3.1,-18.9),(3.6,-11.9),(-4.7,-11.6))):
            continue
        for k in range(rng.choice((1,1,2,2,3))):
            persona(folk.child(x+.2*k,d+rng.uniform(-.12,.12),.02,rng.uniform(0.,360.)),rng,.46*(.68 if k == 2 else 1.))
            count += 1


def jardin(rng):
    """The garden below the square: a retaining wall, a flight of steps, walks, hydrangeas and pines."""
    f = Frame('Muro del jardín')
    gate = -.5, 1.15                                                    # middle and half width of the steps
    for a,b in ((-12.,gate[0]-gate[1]),(gate[0]+gate[1],11.6)):
        f.box(.5*(a+b),muro_d+.17,.5*(rellano-.3),b-a,.34,-rellano+.34,'Mampostería')
        f.box(.5*(a+b),muro_d+.17,.045,b-a+.04,.44,.09,'Piedra lisa')
        n = round((b-a)/1.7)
        for i in range(n):
            x = a+(b-a)*(i+.5)/n
            f.box(x-.85*(b-a)/n/1.7*1.7*.5,muro_d-.04,.5*rellano,.2,.1,-rellano,'Piedra')
        line = [(a+(b-a)*i/20,muro_d+.17,0.) for i in range(21)]
        balaustrada(Frame('Balaustrada del jardín'),line,0.,.08,.42,.21,8,'Cal')
    f.box(gate[0],muro_d+.16,-.07,2*gate[1]-.16,.52,.18,'Piedra lisa')    # the landing
    steps = 8
    for i in range(steps):
        z = rellano*(i+1)/(steps+1)
        f.box(gate[0],muro_d+.2-.24*i-.12+.0,.5*(z+rellano)-.02,2*gate[1]-.24,.24,z-rellano+.04,'Piedra lisa')
    for s in (-1,1):
        x = gate[0]+s*(gate[1]-.04)
        f.shape([(x-.09,muro_d+.3,rellano-.1),(x+.09,muro_d+.3,rellano-.1),(x+.09,muro_d-2.,rellano-.1),(x-.09,muro_d-2.,rellano-.1),(x-.09,muro_d+.3,.34),(x+.09,muro_d+.3,.34),(x+.09,muro_d-2.,rellano+.3),(x-.09,muro_d-2.,rellano+.3)],
                [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Piedra lisa')
        f.lump(x,muro_d-1.95,rellano+.42,.13,.13,.14,'Piedra lisa',n=8,bands=5)
    walks = [curve(p,.3) for p in ([(-.5,-24.1),(-.4,-26.4),(1.2,-29.2),(.9,-32.4),(-1.6,-35.4),(-2.2,-39.),(-.6,-43.),(.6,-48.),(.2,-64.)],[(-.4,-26.4),(-3.4,-27.6),(-6.6,-26.9),(-9.2,-29.),(-10.2,-34.),(-10.6,-44.),(-10.9,-64.)],
                                   [(1.2,-29.2),(4.2,-28.4),(7.2,-29.6),(9.2,-33.),(9.9,-39.),(10.6,-46.),(11.,-64.)],[(-1.6,-35.4),(-5.4,-37.),(-10.3,-38.4)])]
    f = Frame('Sendas del jardín')
    widths = (1.15,.72,.72,.6)
    for line,w,lift in zip(walks,widths,(.045,.035,.04,.03)):
        cinta(f,line,-w*.5,w*.5,lambda x,d,lift=lift: suelo(x,d)+lift,'Senda')
        for s in (-1,1):
            cinta(f,line,*sorted((s*w*.5,s*(w*.5+.07))),lambda x,d,lift=lift: suelo(x,d)+lift+.02,'Piedra lisa')
    spots = np.array([p[:2] for line in walks for p in line])
    room = np.concatenate([[w]*len(line) for line,w in zip(walks,widths)])*.5
    def free(x, d, gap):
        return np.min(np.hypot(spots[:,0]-x,spots[:,1]-d)-room) > gap
    flowers = Frame('Hydrangea • jardín')
    x = -11.
    while x < 10.9:                                                     # along the foot of the wall
        if abs(x-gate[0]) > gate[1]+.4:
            hortensias(flowers,x,muro_d-.45-.1*rng.random(),rellano-.02,rng.uniform(.36,.5),rng,(0,0,1,1,2) if int(x+20)%6 < 3 else (3,4,4,5))
        x += rng.uniform(.62,.84)
    for line,w in zip(walks[:3],widths):
        for i in range(8,len(line)-1,5):
            for s in (-1,1):
                x, d = beside(line[i],s*(w*.5+.48))
                if d > -52. and rng.random() < .62 and free(x,d,.22):
                    hortensias(flowers,x,d,suelo(x,d)-.03,rng.uniform(.3,.46),rng)
    for x,d,kind in ((-9.9,-24.7,'p'),(10.2,-25.4,'p'),(5.2,-34.6,'t'),(-5.4,-32.4,'t'),(-7.9,-34.6,'p'),(3.3,-38.2,'r'),(7.3,-37.6,'p'),(-4.4,-41.4,'r'),(-8.4,-42.4,'p'),(4.2,-43.6,'t'),(7.8,-43.4,'r'),(-3.,-48.8,'p'),(3.8,-50.4,'p'),(-7.2,-50.6,'r'),
                     (8.2,-50.4,'t'),(11.1,-33.6,'r'),(12.1,-43.,'p'),(-11.3,-32.4,'t'),(-11.8,-46.,'r')):
        g = Frame('Árboles del jardín',x,d,suelo(x,d))
        if kind == 'p':
            pino(g,rng.uniform(2.6,3.2),rng)
        else:
            arbol(g,'Tamarindo' if kind == 't' else 'Roble',rng.uniform(1.9,2.4),rng.uniform(.85,1.1),rng,10,.85,(2,5) if kind == 't' else (1,5))
        for i in range(rng.randint(2,4)):                               # hydrangeas in the shade
            t = rng.uniform(0.,2*pi)
            a, b = x+.72*cos(t), d+.72*sin(t)
            if free(a,b,.35) and abs(a) < 11.4:
                hortensias(flowers,a,b,suelo(a,b)-.03,rng.uniform(.26,.38),rng)
    # A formal parterre on both sides of the steps: clipped box round bands of annuals.
    box, annual, soil = Frame('Clipped hedges'), Frame('Terrace flowers • jardín'), Frame('Macizos del jardín')
    for k,(x0,x1,d0,d1) in enumerate(((-9.,-5.9,-25.6,-23.7),(-5.4,-2.3,-25.6,-23.7),(1.4,4.7,-26.6,-23.7),(5.2,8.6,-26.6,-23.7))):
        z = min(suelo(a,b) for a in (x0,x1) for b in (d0,d1))-.02
        xm, dm = .5*(x0+x1), .5*(d0+d1)
        soil.box(xm,dm,z+.04,x1-x0-.1,d1-d0-.1,.1,'Tierra')
        for a,b,w,l in ((xm,d0,x1-x0+.18,.18),(xm,d1,x1-x0+.18,.18),(x0,dm,.18,d1-d0-.18),(x1,dm,.18,d1-d0-.18)):
            box.box(a,b,z+.13,w,l,.34,'Copa 1')
        lathe(box.child(xm,dm,z),[(0.,.3),(.12,.34),(.34,.3),(.38,.1),(.46,.1),(.54,.24),(.74,.22),(.86,.05)],'Copa 0',10)
        tones = (('Rojo','Amarillo'),('Flor 3','Blanco'),('Lila','Amarillo'),('Naranja','Blanco'))[k]
        for i in range(int((x1-x0-.36)/.17)+1):
            for j in range(int((d1-d0-.36)/.17)+1):
                a, b = x0+.18+.17*i, d0+.18+.17*j
                q = max(abs(a-xm)/(x1-x0),abs(b-dm)/(d1-d0))
                if hypot(a-xm,b-dm) < .42:
                    continue
                annual.lump(a+rng.uniform(-.03,.03),b+rng.uniform(-.03,.03),z+.16+.03*rng.random(),.075,.075,.065,'Césped' if .27 < q < .33 else tones[q < .27],rng,n=5,bands=2)
    for x,d,r in ((-3.4,-29.9,.72),(4.9,-31.2,.74),(-.6,-38.2,.62),(2.9,-34.,.6),(-7.2,-39.8,.7),(1.9,-45.6,.6)):
        z = suelo(x,d)
        lathe(soil.child(x,d,z-.06),[(0.,r),(.12,r),(.15,.8*r),(.2,.4*r)],'Tierra',14)
        tone = rng.choice((('Rojo','Amarillo'),('Rosa fuerte','Blanco'),('Lila','Amarillo'),('Naranja','Blanco')))
        for i in range(34):
            a, q = 2.39996*i, .9*r*sqrt((i+.5)/34)
            annual.lump(x+q*cos(a),d+q*sin(a),z+.13+.08*(1.-q/r),.075,.075,.06,tone[q > .6*r],rng,n=5,bands=2)
    # Daisies in the grass.
    for _ in range(520):
        x, d = rng.uniform(-11.,11.), rng.uniform(-52.,-27.)
        if float(bd._fractal(np.array([.5*x]),np.array([.5*d]),57,3)[0]) > .02 and free(x,d,.25):
            annual.lump(x,d,suelo(x,d)+.02,.035,.035,.025,rng.choice(('Blanco','Blanco','Amarillo')),n=4,bands=2)
    # A pergola with a table in the bend of the right-hand walk.
    x, d = 6.9, -32.8
    g = Frame('Pérgola del jardín',x,d,suelo(x,d),-14.)
    g.box(0.,0.,-.1,3.,1.9,.3,'Losa')
    for a in (-1.25,-.42,.42,1.25):
        for b in (-.72,.72):
            lathe(g.child(a,b,.05),[(0.,.09),(.08,.09),(.1,.055),(1.3,.048),(1.32,.085),(1.4,.085)],'Piedra lisa',8)
    for b in (-.72,.72):
        g.box(0.,b,1.5,3.1,.08,.1,'Blanco')
    for i in range(12):
        g.box(-1.43+.26*i,0.,1.585,.05,1.95,.06,'Blanco')
    vine = Frame('Crown clusters • pérgola',x,d,suelo(x,d),-14.)
    for i in range(9):
        first = len(vine.parts.faces)
        a, b = -1.3+.33*i, rng.uniform(-.6,.6)
        q = vine.child(a,b,1.66)
        q.spray(0.,0.,0.,.36,.4,.13,'Hortensia %d'%rng.randint(2,4),rng,n=6)
        q.finish_crown(first)
    blooms = Frame('Terrace flowers • pérgola',x,d,suelo(x,d),-14.)
    for i in range(34):
        blooms.lump(rng.uniform(-1.5,1.5),rng.choice((rng.uniform(-.95,-.6),rng.uniform(-.8,.8))),1.66+rng.uniform(-.14,.12),.075,.075,.12,rng.choice(('Flor 2','Flor 2','Flor 3')),rng,n=5,bands=3)
    lathe(g.child(0.,0.,.05),[(0.,.12),(.03,.05),(.3,.04),(.3,.34),(.34,.34)],'Piedra lisa',12)
    for k in range(4):
        q = g.child(.55*sin(1.57*k+.5),-.55*cos(1.57*k+.5),.05,degrees(1.57*k+.5)+180.)
        q.box(0.,0.,.1,.22,.22,.2,'Blanco')
        if k != 2:
            sentado(q,rng)
    # Picnics on the lawns.
    g = Frame('Meriendas')
    for x,d in ((-2.7,-32.3),(-6.6,-30.),(3.7,-41.),(.9,-36.6),(9.2,-28.4)):
        q = g.child(x,d,suelo(x,d)+.015,rng.uniform(0.,360.))
        cloth = rng.choice(('Rojo','Azul claro','Amarillo','Lila'))
        for i in range(4):
            for j in range(4):
                q.face([(-.4+.2*i,-.4+.2*j,0.),(-.2+.2*i,-.4+.2*j,0.),(-.2+.2*i,-.2+.2*j,0.),(-.4+.2*i,-.2+.2*j,0.)],cloth if (i+j)%2 else 'Blanco')
        q.box(.08,.02,.07,.2,.14,.13,'Madera')
        for k in range(3):
            t = 2.1*k+.4
            m = q.child(.34*cos(t),.34*sin(t),-.17,degrees(t)+90.)
            sentado(m,rng)
    g = Frame('Bancos')
    for line,i,s in ((walks[0],12,1),(walks[0],26,-1),(walks[1],16,1),(walks[2],14,-1),(walks[1],34,1)):
        p = line[i]
        x, d = beside(p,s*.78)
        banco(g.child(x,d,suelo(x,d),degrees(p[2])+(0. if s < 0 else 180.)+0.),rng,rng.choice((0,1,2)))
    g = Frame('Farolas del parque')
    for line,i in ((walks[0],10),(walks[0],30),(walks[1],22),(walks[2],20),(walks[0],50)):
        x, d = beside(line[i],-.85 if line is walks[0] else .6)
        farola(g.child(x,d,suelo(x,d)),12.)
    folk = Frame('Visitantes')
    for _ in range(38):
        line = rng.choice(walks)
        p = rng.choice(line[:80])
        x, d = beside(p,rng.uniform(-.25,.25))
        if d > -56.:
            persona(folk.child(x,d,suelo(x,d)+.05,rng.uniform(0.,360.)),rng)
    # A parapet along the cliff and a clipped hedge on the side of the woods.
    f = Frame('Pretil del acantilado')
    left = [p for p in _edge if p[1] < -12.2 and p[0] < 0.]
    for p,q in zip(left,left[1:]):
        a, b, c, e = beside(p,.2), beside(p,.44), beside(q,.44), beside(q,.2)
        z0, z1 = [min(0.,suelo(*beside(s,.7))) if s[1] < muro_d else 0. for s in (p,q)]
        f.shape([(*a,z0-.4),(*b,z0-.4),(*c,z1-.4),(*e,z1-.4),(*a,z0+.34),(*b,z0+.34),(*c,z1+.34),(*e,z1+.34)],[(0,3,7,4),(1,5,6,2)],'Mampostería')
        f.shape([(*beside(p,.15),z0+.34),(*beside(p,.49),z0+.34),(*beside(q,.49),z1+.34),(*beside(q,.15),z1+.34),(*beside(p,.15),z0+.41),(*beside(p,.49),z0+.41),(*beside(q,.49),z1+.41),(*beside(q,.15),z1+.41)],
                [(0,3,7,4),(4,7,6,5),(1,5,6,2)],'Piedra lisa')
    hedge = Frame('Clipped hedges')
    right = [p for p in _edge if p[1] < -9.4 and p[0] > 0.]
    for p,q in zip(right,right[1:]):
        z0, z1 = [min(0.,suelo(*beside(s,.8))) if s[1] < muro_d else 0. for s in (p,q)]
        lo = [(*beside(p,.12),z0-.3),(*beside(p,.5),z0-.3),(*beside(q,.5),z1-.3),(*beside(q,.12),z1-.3)]
        hi = [(x,d,z+.8) for x,d,z in lo]
        hedge.shape(lo+hi,[(0,3,7,4),(1,5,6,2),(4,7,6,5)],'Copa %d'%rng.choice((0,1,2)))


# --- Slopes of Igueldo ------------------------------------------------------------------------

def bosque_de_igueldo(rng):
    """Oaks and pines on the side of Ondarreta, bracken and rock over the open sea."""
    a = radians(funi[2])
    far, near = Bosque('laderas',31,8,5,.12), Frame('Árboles de la ladera')
    n = tries = 0
    while n < 300 and tries < 9000:
        tries += 1
        x, d = rng.uniform(4.5,23.), rng.uniform(-50.,24.)
        u, top = lens.see(x,d,suelo(x,d))
        if abs(u) > 23.5 or top > 1.08 or dentro([p[:2] for p in cumbre],x,d):
            continue
        out = float(ladera(np.array([x]),np.array([d]))[0][0])
        if out < .7 or suelo(x,d) < town+.3 and rng.random() < .75:
            continue
        s, r = (x-funi[0])*cos(a)+(d-funi[1])*sin(a), -(x-funi[0])*sin(a)+(d-funi[1])*cos(a)
        if -1.8 < s < 19.5 and -3.6 < r < 1.35 or any(hypot(x-p[0],d-p[1]) < .5*max(p[2:4])+.6 for p in ocupado):
            continue
        if d > 8. and x < 9.5 or suelo(x,d) < sea+.3:
            continue
        n += 1
        z = suelo(x,d)
        h = rng.uniform(1.1,1.8)*(.8 if out < 1.6 else 1.)
        if linea[0][0] < u < linea[-1][0]+.4:
            limit = float(np.interp(u,*np.array(linea).T))+.012
            if top > limit-.006:
                h = min(h,(lens.at(u,limit,d)[1]-z)/1.3)
                if h < .35:
                    continue
        if u < 12. and out < 6. and n%2:
            if rng.random() < .3:
                pino(near.child(x,d,z),1.25*h,rng)
            else:
                arbol(near.child(x,d,z),'Roble',h,.52*h,rng,5,.95,(1,4))
        else:
            tone = rng.choice((0,0,1,1,2,3))
            near.tube((x,d,z-.1),(x,d,z+.5*h),.05*h,'Corteza',n=5)
            for k in range(3 if u > 15. else 5):
                t = 1.7*k+rng.random()
                q = .32*h*(k > 0)
                far.add(x+q*cos(t),d+q*sin(t),z+h*(.72-.14*(k > 0)+.1*rng.random()),h*rng.uniform(.32,.44),h*rng.uniform(.3,.38),tone if rng.random() < .7 else max(0,tone-1))
    # Bracken, brambles and hydrangeas in the clearing along the funicular.
    flowers = Frame('Hydrangea • funicular')
    for _ in range(300):
        s, r = rng.uniform(.8,17.), -rng.uniform(.75,5.6)
        x, d = funi[0]+s*cos(a)-r*sin(a), funi[1]+s*sin(a)+r*cos(a)
        if dentro([p[:2] for p in cumbre],x,d) or float(ladera(np.array([x]),np.array([d]))[0][0]) < .3:
            continue
        q = rng.uniform(.14,.36)
        if r > -1.3 and rng.random() < .3:
            hortensias(flowers,x,d,suelo(x,d)-.04,.26,rng)
        else:
            far.add(x,d,suelo(x,d)+.35*q,q,.7*q,rng.choice((1,2,3,4,4,5)))
    # Shrubs hold the edge, so that no bare rim shows.
    for p in _edge[::2]:
        for k in range(2):
            x, d = beside(p,-rng.uniform(.2,1.5))
            if p[0] < -9.4 and rng.random() < .55 or d > 5. and abs(x) < 3.5 and rng.random() < .4:
                continue
            s, r = (x-funi[0])*cos(a)+(d-funi[1])*sin(a), -(x-funi[0])*sin(a)+(d-funi[1])*cos(a)
            if -1. < s < 19.5 and -1.5 < r < .9 or not lens.see(x,d,0.)[1] < 1.08:
                continue
            q = rng.uniform(.2,.4)
            far.add(x,d,suelo(x,d)+.4*q,q,.75*q,rng.choice((0,1,2,3,4)))
    far.plant()


def acantilado(rng):
    """The cliffs over the open sea: jointed sandstone, ledges with grass and blocks in the surf."""
    f = Frame('Acantilado de Igueldo')
    line = [p for p in costa if p[1] < 21. and p[0] < -4.]
    for p in line[::2]:
        if not (abs(lens.see(*p[:2],sea)[0]) < 23.5 and lens.see(*p[:2],sea)[1] < 1.06):
            continue
        for _ in range(2):
            r = rng.gauss(-.05,.34)
            s = rng.uniform(.16,.42)*(1.6 if rng.random() < .1 else 1.)
            x, d = beside(p,r)
            wet = r > -.05
            f.child(x,d,sea+(.03 if wet else .3)*rng.random(),rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*rng.uniform(.62,.95),s*rng.uniform(.5,.85),'Roca mojada' if wet and rng.random() < .8 else rng.choice(('Peñasco','Peñasco claro')),rng,n=6)
        for j in range(4):
            x, d = beside(p,-(.5+1.2*j+rng.uniform(-.45,.45)))
            z = suelo(x,d)
            if z > -.7 or z < sea+.2 or rng.random() < .28:
                continue
            s = rng.uniform(.22,.55)
            f.child(x,d,z-.1*s,degrees(p[2])+rng.gauss(0.,20.)).lump(0.,0.,0.,s*rng.uniform(.9,1.5),s*rng.uniform(.5,.8),s*rng.uniform(.5,.9),rng.choice(('Peñasco','Peñasco','Peñasco claro')),rng,n=6)
    for x,d,s in ((-14.9,1.6,.7),(-16.3,-9.,.6),(-17.3,-19.5,.75),(-13.4,9.2,.55),(-18.2,-31.,.7)):
        for k in range(6):
            t, q = 2.4*k, s*(.3+.12*k)
            f.child(x+q*cos(t),d+q*sin(t),sea-.05,rng.uniform(0.,360.)).lump(0.,0.,0.,.5*s,.42*s,.38*s,'Roca mojada',rng,n=6)


# -------------------------------------------------------------------------------------------------

rng = Random(1863)
group('09  •  Horizonte')
horizonte()
mar_abierto()
mar()
group('10  •  Tierras')
tierras()
sand_material()
playa('Playa de la Zurriola',.0,2.9)
playa('Playa de La Concha',32.6,42.4)
playa('Playa de Ondarreta',48.5,56.6)
group('11  •  Bahía')
paseo_de_la_concha(rng)
playas(rng)
la_perla(rng)
ayuntamiento(rng)
hotel_de_londres(rng)
frente(rng)
urgull_monte(rng)
paseo_nuevo(rng)
puerto(rng)
kursaal()
urumea(rng)
santa_clara(rng)
miramar(rng)
jardines_de_ondarreta(rng)
escollos(rng)
barcos(rng)
group('13  •  Igueldo')
mirador(rng)
torreon(rng)
montana_suiza(rng)
tiovivo(rng)
autos_de_choque(rng)
funicular(rng)
cafe(rng)
plaza(rng)
jardin(rng)
bosque_de_igueldo(rng)
acantilado(rng)
group('12  •  Ciudad')
ciudad()
haze(['Sillería','Mampostería','Muro de costa','Ladrillo','Piedra','Piedra lisa','Piedra oscura','Arenisca','Dorada','Crema','Marfil','Cal','Rosa','Ocre','Celeste','Verde agua','Terracota','Teja','Teja vieja',
      'Pizarra','Pizarra clara','Zinc','Losa','Losa gris','Losa roja','Asfalto','Senda','Hormigón','Hormigón blanco','Muelle','Peñasco','Peñasco claro','Roca mojada','Césped','Corteza','Madera','Entramado',
      'Blanco','Rojo','Azul','Azul claro','Azul donostiarra','Verde','Amarillo','Naranja','Marino','Hierro','Acero','Cristal','Miradores','Puerta','Sombra','Vidrio del Kursaal','Vidrio claro del Kursaal',
      *['Copa %d'%i for i in range(6)],*vidrios],22.,104.,.3)
haze(['Ladera'],22.,104.,.3)
finish()

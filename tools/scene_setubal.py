"""Setúbal. The star fort of São Filipe on its hill above the mouth of the Sado, from over the fishing dock towards the west (bearing about 262 degrees).

South is on the left. From there to the right: the sand spit of Tróia, the bar of the Sado and the open Atlantic, the fort of Outão on its cape, the
Arrábida falling to the sea, the fort, the town with its market hall and the monastery of Jesus, and the castle of Palmela on its ridge.

The frame holds some 60 degrees of the horizon. Liberties: Tróia (208 degrees), the town (305) and Palmela (345) are moved into the picture, the west side of
the dock with the market hall lies square to the viewer, the convent of the Arrábida shows although its real slope faces the sea to the south, and the fort is
drawn far too large for the town below it. Everything is drawn from memory: the outline of the star, where its chapel, houses and road lie, the front of the
market hall, the plan of the monastery, the fort of Outão, the towers of Tróia and the paint of the boats are guesses. The near quay with its sheds and
the boat on chocks is invented.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import bmesh
import bpy
import numpy as np

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 14., 5.2
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
offing, skyline = 96., .405                     # where the sea ends, and its horizon in the frame
_mar = lens.recede(16.,0.,offing,skyline)
_ds = np.arange(-90.,150.,.2)
_nivel = np.array([_mar(float(d)) for d in _ds])


def mar(d):
    """Level of the water at a depth. It falls away towards the horizon."""
    return np.interp(d,_ds,_nivel) if np.ndim(d) else float(np.interp(d,_ds,_nivel))


def no_mar(u, d):
    """The point on the water that appears at u in the frame."""
    return u/lens.scale(d,mar(d)), d


vila = bd.City('Setúbal',1082,near=-4.,far=94.,top=.3995,level=.6,turn=.33,shrink=.3,cell=(7.2,6.),storey=.52,pitch=.37,street=.5,haze=(.0,.4),start=13.)


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Cal','f9f5ea','dfd8c8'), ('Cal velha','efe6d4','c9bca2'), ('Creme','f4e4bd','d8bf8f'), ('Ocre','ebba58','c4913d'), ('Rosa','f0bda9','d39580'), ('Rosa velho','dd9a86','b67361'), ('Azul pálido','c3d8e2','97b5c6'),
        ('Verde água','c4d9c2','94b198'), ('Terracota','cc7550','a2543a'), ('Lioz','efe5cf','cbbb9b'), ('Beiral','f4ebd9','cfc0a4'), ('Cais','c4b69a','8a7a62'), ('Cais molhado','6d6a50','434433'), ('Lancil','e2d8c2','bbad93'),
        ('Terrapleno','e8d8b0','c9b283'), ('Casca','7d5e46','4e3a2b'), ('Madeira','a5764f','6c4830'), ('Tábua','c9a273','987654'), ('Convés','d0a878','a07d4f'), ('Obra viva','8f3a2b','632619'), ('Ferrugem','a4583c','6f3524'),
        ('Barro','c2714a','8c4a30'), ('Granito','c9c1b1','9a9080'), ('Brecha','d8c19a','ac9068'), ('Rocha clara','eadfc4','bba985'), ('Rocha escura','a8977a','74664f'), ('Sal','fdfdfb','e3e8ec')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.01))
surface('Cordão','f6e8c6',.8,texture=('d8c090',(3.,3.,3.),.01))
city_paving(surface('Lajedo','ddd1b9',.85,texture=('bbab8d',(1.3,1.3,1.3),.01)),.62,.42,radians(28.))
for name,tone,shade in (('Telha','cb6a43','9b482c'), ('Telha clara','da8759','b05e3b'), ('Telha velha','ad5e41','7e3f2c')):
    city_pantiles(name,tone,shade,rib=.11,course=.08)
for name,tone in (
        ('Branco','fcf9f1'), ('Encarnado','d2322a'), ('Azul','1f6cba'), ('Azul claro','62b5e0'), ('Azul escuro','1e3a62'), ('Verde','1f8a58'), ('Verde claro','7fcf92'), ('Verde escuro','214a3a'), ('Amarelo','fac833'), ('Laranja','f17c28'),
        ('Rosa forte','e0628a'), ('Lilás','9e8fc6'), ('Turquesa','2fb5b0'), ('Preto','26262b'), ('Cinza','b9b8b2'), ('Cinza escuro','5b5f66'), ('Pele','dba078'), ('Pele morena','ab7350'), ('Pele clara','edbb98'), ('Cabelo','3a2a22'),
        ('Cabelo claro','a8804e'), ('Palha','e6cd92'), ('Borracha','2a2a2e'), ('Porta','6a4631'), ('Sombra','3b332d'), ('Cabo','d1bd92'), ('Pena branca','fbf7ef'), ('Vidro escuro','27384a')):
    surface(name,tone,.55)
surface('Golfinho','4b6076',.24)
surface('Golfinho flanco','8297a6',.28)
surface('Golfinho claro','dfe3df',.3)
surface('Ferro','2e3335',.42,.4)
surface('Bronze','5b4a34',.4,.5)
surface('Inox','c8cdce',.28,.6)
surface('Mastro','cf8f50',.45,texture=('ae7238',(5.,5.,.8),.003))
surface('Lanterna','ffd693',.32,glow=6.)
surface('Luz branca','fff0cc',.3,glow=8.)
surface('Luz vermelha','ff3a2c',.32,glow=6.)
surface('Luz verde','36e79a',.32,glow=5.)
surface('Brasa','ff7a2e',.5,glow=5.)
# Sails let some of the light through. The strips of cloth differ a little.
for name,tone,shade in (('Vela tinta','9a5a35','7f4527'), ('Vela tinta 2','8c4f2d','743d22'), ('Vela tinta 3','a8663d','8a5030'), ('Vela crua','f7efdc','e6d9bd'), ('Vela crua 2','efe4cb','dccdae')):
    foliage(name,tone,(shade,(1.4,1.4,.7),.004))

vidros = []
for i,(base,shade,tint,gain) in enumerate((
        ('56748a','33475b','986549',.02), ('64737f','353e4c','c78747',.05), ('4b6277','2c3444','ffc065',.6),
        ('4a4b4f','232329','ffbe73',1.6), ('584b44','2b2328','ef9340',1.2), ('656060','2d2b34','ffd291',2.))):
    vidros.append('Vidro %d'%i)
    bs = surface(vidros[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',dict(dawn=.5,day=.02,evening=.5,dusk=.95,night=1.05)[phase]*gain,frame)

for family,tones in (
        ('Pinheiro',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a')),
        ('Mato',('33482b','42592f','566f38','6c8443','839750','9fa85e','bcb872')),
        ('Vinha',('3b5a2a','4a6e30','5c8437','71993f','8aad4b','a4bf5c','bccd76')),
        ('Plátano',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Buganvília',('7c2350','a02c62','c23b78','d95592','e87bab','f0a0c2','f6c3d8')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


def azulejo(name, base, tint, size=.15):
    """A tiled front: a star and a ring that repeat along any upright wall."""
    g = bd._Graph(surface(name,base,.3))
    geo = g.node('NewGeometry')
    P, N = geo.outputs['Position'], geo.outputs['True Normal']
    along = g.node('SeparateXYZ',g.node('VectorMath',N,P,operation='CROSS_PRODUCT').outputs[0]).outputs[2]
    a, b = (g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',v,size)),.5)) for v in (along,g.node('SeparateXYZ',P).outputs[2]))
    star, ring = g.math('ADD',a,b), g.math('SQRT',g.math('ADD',g.math('MULTIPLY',a,a),g.math('MULTIPLY',b,b)))
    mark = g.math('MAXIMUM',g.math('LESS_THAN',star,.17),g.math('LESS_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',ring,.4)),.07))
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',mark,.85),color(base),color(tint)))


def cantaria(name, tone, shade, course=.15, long=.4, worn=.3):
    """Squared stone. The courses follow every wall whatever its bearing, no two blocks have quite the same tone, and rain has left streaks."""
    g = bd._Graph(surface(name,tone,.88,texture=(shade,(1.3,1.3,2.2),.012)))
    geo = g.node('NewGeometry')
    P, N = geo.outputs['Position'], geo.outputs['True Normal']
    z = g.math('DIVIDE',g.node('SeparateXYZ',P).outputs[2],course)
    row = g.math('FLOOR',z)
    x = g.math('DIVIDE',g.node('SeparateXYZ',g.node('VectorMath',N,P,operation='CROSS_PRODUCT').outputs[0]).outputs[2],long)
    x = g.math('ADD',x,g.math('MULTIPLY',g.math('SINE',g.math('MULTIPLY',row,2.4)),.9))
    own = g.node('TexWhiteNoise',g.node('CombineXYZ',g.math('FLOOR',x),row,0.).outputs[0]).outputs['Value']
    def rim(v, size):
        f = g.math('FRACT',v)
        return g.math('MULTIPLY',g.math('MINIMUM',f,g.math('SUBTRACT',1.,f)),size)
    joint = g.node('MapRange',g.math('MINIMUM',rim(x,long),rim(z,course)),.002,.011,.7,1.).outputs[0]
    streak = g.node('MapRange',g.noise(1.,4.,(2.8,2.8,.4)),.5,.74,1.,1.-worn).outputs[0]
    look = g.math('MULTIPLY',g.math('MULTIPLY',joint,streak),g.math('MULTIPLY_ADD',own,.2,.86))
    g.set(g.bs.inputs['Base Color'],g.blend(1.,g.bs.inputs['Base Color'].links[0].from_socket,look,'MULTIPLY'))


def malha(name, tone, shade, size=.125):
    """Fishing net: a lattice of twine over its own shadow."""
    g = bd._Graph(surface(name,tone,.92))
    P = g.node('NewGeometry').outputs['Position']
    lines = [g.math('LESS_THAN',g.math('FRACT',g.math('DIVIDE',g.node('VectorMath',P,axis,operation='DOT_PRODUCT').outputs['Value'],size)),.3) for axis in ((.7,.42,.62),(-.62,.5,.6))]
    fold = g.node('MapRange',g.noise(1.,3.,(3.2,3.2,3.2)),.38,.62).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY_ADD',g.math('MAXIMUM',*lines),.62,g.math('MULTIPLY',fold,.3)),color(shade),color(tone)))


for name,tone,shade in (('Rede laranja','ee8a3c','98451b'), ('Rede verde','43ab90','16504a'), ('Rede azul','5a9ccb','234c74'), ('Rede castanha','b98659','583827')):
    malha(name,tone,shade)
cantaria('Muralha','f3dfb2','d8b982')
cantaria('Muralha baixa','ead2a0','c8a468',.14,.36)
cantaria('Pedra do mosteiro','cdc6b6','a59b89',.2,.44,.25)
cantaria('Pedra dourada','e2c896','bd9860',.2,.3,.2)
azulejo('Azulejo azul','e9eef0','3c78b4')
azulejo('Azulejo verde','e6eee0','3f8f66')
azulejo('Azulejo amarelo','f4e9c8','d69a2e')


def vidro(rng, warm=False):
    return vidros[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


def luz(f, name, at, watts, radius, tone, toward=None, **share):
    """A lamp with its own hours, given as shares of its power by phase."""
    ob = lamp(name,f.p(*at),watts,radius,tone,f.p(*toward) if toward else None)
    ob.visible_glossy = False
    for frame,phase in moments:
        key(ob.data,'energy',watts*(dict(dawn=.3,day=0.,evening=.14,dusk=.8,night=1.)|share)[phase],frame)


# --- Small geometry --------------------------------------------------------------------------

def ease(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def loft(f, rings, mat, lid=True):
    """Join rings of points, given from the bottom up and counterclockwise."""
    n = len(rings[0])
    f.shape([p for r in rings for p in r],[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(rings)-1) for i in range(n)]
            +([tuple(range(n*len(rings)-n,n*len(rings)))] if lid else []),mat)


def lathe(f, levels, mat, n=8, phase=None, lid=True, x=0., d=0.):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    loft(f,[[(x+r*cos(phase+2*pi*i/n),d+r*sin(phase+2*pi*i/n),z) for i in range(n)] for z,r in levels],mat,lid)


def pele(f, points, faces, mats):
    """Faces of several materials over shared points, so that the skin can be shaded smoothly."""
    parts, start = f.parts, len(f.parts.points)
    parts.points.extend(f.p(*p) for p in points)
    for face,mat in zip(faces,mats):
        parts.faces.append(tuple(start+i for i in face))
        parts.slots.append(parts.materials.setdefault(mat,len(parts.materials)))


def curve(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in range(len(p[1]))))
    fine.append(tuple(points[-1]))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0]),*(a+t*(b-a) for a,b in zip(p[2:],q[2:]))))
            walked += step
        walked -= n
    return out+[(*fine[-1][:2],out[-1][2],*fine[-1][2:])]


def beside(p, r):
    """A point r metres to the left of a sampled line."""
    return p[0]-r*sin(p[2]), p[1]+r*cos(p[2])


def inset(loop, r):
    """Move the sides of a counterclockwise outline inwards by r, outwards if r is negative."""
    out = []
    for k in range(len(loop)):
        (a,b), (c,e), (g,h) = loop[k-1], loop[k], loop[(k+1)%len(loop)]
        u, v = (c-a,e-b), (g-c,h-e)
        m, n = hypot(*u), hypot(*v)
        p, q = (-u[1]/m,u[0]/m), (-v[1]/n,v[0]/n)
        s = r/max(.3,1.+p[0]*q[0]+p[1]*q[1])
        out.append((c+s*(p[0]+q[0]),e+s*(p[1]+q[1])))
    return out


def dentro(loop, X, D):
    """Metres from an outline, positive inside."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    px, pd = np.asarray(loop,float).T
    qx, qd = np.roll(px,-1), np.roll(pd,-1)
    level = np.where(np.abs(qd-pd) < 1e-9,1e-9,qd-pd)
    out = np.empty(X.size)
    for k in range(0,X.size,5000):
        x, d = X.ravel()[k:k+5000,None], D.ravel()[k:k+5000,None]
        u, v = qx-px, qd-pd
        t = np.clip(((x-px)*u+(d-pd)*v)/np.maximum(1e-9,u*u+v*v),0.,1.)
        near = np.sqrt(np.min((x-px-t*u)**2+(d-pd-t*v)**2,axis=1))
        inside = np.count_nonzero(((pd > d) != (qd > d)) & (x < px+u*(d-pd)/level),axis=1)%2
        out[k:k+5000] = np.where(inside,near,-near)
    return out.reshape(X.shape)


def ao_longo(line, X, D):
    """Distance from a sampled line, and which sample lies nearest."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    p = np.array([q[:2] for q in line])
    a, b = p[:-1], p[1:]
    e = b-a
    far, at = np.empty(X.size), np.empty(X.size)
    for k in range(0,X.size,5000):
        x, d = X.ravel()[k:k+5000,None], D.ravel()[k:k+5000,None]
        t = np.clip(((x-a[:,0])*e[:,0]+(d-a[:,1])*e[:,1])/np.maximum(1e-9,(e*e).sum(1)),0.,1.)
        q = np.hypot(x-a[:,0]-t*e[:,0],d-a[:,1]-t*e[:,1])
        i = np.argmin(q,axis=1)
        far[k:k+5000], at[k:k+5000] = q[np.arange(len(i)),i], i+t[np.arange(len(i)),i]
    return far.reshape(X.shape), at.reshape(X.shape)


def fileiras(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


# --- The lie of the land ---------------------------------------------------------------------

forte_at, coroa = (1.7,9.6), 4.4                 # middle of the fort and the ground at the foot of its walls
nivel = .62                                     # all paving round the dock lies at one height
estrela = [(forte_at[0]+r*cos(radians(a)),forte_at[1]+r*sin(radians(a))) for a,r in (
    (-86,7.3),(-57,3.8),(-25,7.2),(6,4.),(36,6.6),(66,3.9),(95,6.3),(122,3.8),(150,6.6),(180,4.),(206,7.2),(240,3.8))]
# The shore from the last cape past the coves to the hill, then the quay on the far side of the dock and its right end.
baixo = [no_mar(u,d) for u,d in ((-10.7,92.),(-11.,87.),(-9.7,81.),(-9.1,76.),(-10.,70.),(-11.,66.),(-10.3,61.),(-9.,56.5),(-8.7,52.5),(-9.7,48.5),(-11.2,45.4),(-11.1,42.4),(-9.5,40.),(-7.4,38.6),(-5.9,36.),(-5.2,31.5),(-5.9,27.),(-7.4,23.),(-8.6,20.))]+[
    (-8.9,16.),(-8.9,11.),(-8.6,6.),(-7.3,1.4),(-4.7,-2.5),(-.9,-4.7),(3.,-5.7),(5.7,-7.),(7.2,-9.6)]
cais_norte = curve([(7.2,-10.7),(9.,-10.9),(12.,-10.9),(15.4,-11.2),(18.6,-13.),(20.8,-17.),(21.6,-23.),(21.6,-29.)],.25)
cais_oeste = curve([(7.2,-10.75),(7.12,-9.9),(6.8,-8.9),(6.3,-7.9)],.25)                                 # its short west end
areais = ((-2.2,-4.2,3.),(*no_mar(-6.6,35.6),4.4),(*no_mar(-8.7,54.6),3.8),(*no_mar(-9.2,78.),4.4))       # beaches as (x, d, radius)
troia = curve([no_mar(u,d) for u,d in ((-31.,23.),(-25.,24.5),(-18.6,27.),(-15.,30.6),(-13.4,34.6),(-13.7,38.6),(-16.2,43.),(-20.4,48.),(-26.4,56.),(-33.,61.),(-40.,45.),(-31.,23.))],.4)[:-1]
bancos = ((-12.6,55.,3.2,1.1),(-14.6,64.,4.2,1.2),(-11.6,71.,2.6,.9),(-17.5,74.,4.,1.1))                    # sandbanks on the bar as (u, d, half length, half width)
# Streets with their level: along the shore, up to the gate of the fort, and the avenue behind the quay.
marginal = curve([(8.8,-7.7,.6),(6.4,-5.6,.64),(3.2,-3.8,.72),(-.6,-2.6,.8),(-4.,-.6,.9),(-6.4,3.,1.),(-7.4,8.4,1.1),(-7.,14.5,1.2),(-5.6,20.,1.)],.25)
subida = curve([(9.8,-4.8,.8),(6.6,-3.1,1.3),(2.6,-1.6,1.85),(-1.4,-.1,2.4),(-3.7,1.5,2.7),(-3.7,2.8,2.9),(-1.8,2.3,3.15),(.6,.9,3.45),(3.2,.9,3.7),(5.3,2.6,4.05),(6.1,4.4,4.33),(6.,6.,4.42)],.25)
avenida = curve([(7.4,-7.9,.6),(12.,-8.,.6),(16.,-8.4,.6),(19.6,-10.4,.6),(22.4,-14.,.6),(23.9,-19.,.6),(24.6,-26.,.6),(24.6,-36.,.6)],.25)
ruas = (marginal,.4), (subida,.34), (avenida,.8)


def areal(X, D):
    """Share of sand along the shore, 0 on the rocks."""
    return np.clip(2.6*np.max([1.2-((X-a)**2+(D-b)**2)/r/r for a,b,r in areais],axis=0),0.,1.)


def recortada(points):
    """The shore as a sampled line. Rocks break it up, sand keeps it smooth."""
    x, d, h = np.array(curve(points,.3)).T
    out = (1.-areal(x,d))*bd._fractal(.42*np.arange(x.size)*.3,0.*x+.5,11,4,.62)*np.interp(d,(-9.,-4.,20.,60.),(.1,.8,1.,.9))
    return list(zip((x+out*np.sin(h)).tolist(),(d-out*np.cos(h)).tolist()))


terra = np.array(recortada(baixo)+[p[:2] for p in cais_norte]+[(75.,-29.),(75.,112.),(baixo[0][0],112.)])
_chao = np.array([vila.base(float(d)) for d in _ds])


def da_rua(X, D):
    """Metres from the middle of the nearest street as a share of its half width, signed, with the way along it and its level."""
    best = tuple(np.full(np.shape(X),v) for v in (999.,0.,0.,999.,1.))
    for line,half in ruas:
        far, at = ao_longo(line,X,D)
        i = np.clip(at.astype(int),0,len(line)-2)
        p = np.array([q[:3] for q in line])
        side = np.sign((np.asarray(D)-p[i,1])*np.cos(p[i,2])-(np.asarray(X)-p[i,0])*np.sin(p[i,2]))
        z = np.interp(at,np.arange(len(line)),[q[3] for q in line])
        mine = far/half < np.abs(best[0])
        best = tuple(np.where(mine,new,old) for new,old in zip((side*far/half,.25*at,z,far,np.full(np.shape(X),half)),best))
    return best


def relevo(X, D, w):
    """Height of the ground w metres inland: bluffs along the sea, the level town, and the hill of the fort rising from both."""
    X, D, w = (np.asarray(v,float) for v in (X,D,w))
    sea, inland = mar(D), np.maximum(w,0.)
    rough = bd._fractal(.55*X,.55*D,5,4)
    soft = areal(X,D)
    far = np.interp(D,(16.,60.,92.),(1.,.8,.62))
    bluff = sea+far*np.interp(inland+.35*rough,(0.,.2,.6,1.2,2.4,4.5,8.,14.,30.),(0.,.45,.85,1.05,1.5,2.05,2.8,3.4,4.2))
    sand = sea+.03+.17*np.minimum(inland,2.3)
    sand = sand+(bluff-sand)*ease((inland-2.3)/1.3)
    coast = bluff+(sand-bluff)*soft
    town = np.interp(D,_ds,_chao)
    low = town+(coast-town)*ease((3.-X)/8.)*ease((D-9.)/8.)
    # In front of the hill the low ground is a narrow strip along the water.
    strip = np.where(X > 6.9,1.,ease((inland+.12*rough)/(.5+1.3*soft)))
    low = np.where(D < 17.,sea+(low-sea)*(strip+(1.-strip)*ease((D-9.)/8.)),low)
    q = np.hypot(X-forte_at[0],D-forte_at[1])-5.9
    t = np.clip((q-.5)/(np.minimum(q+inland,9.5+3.*ease((X-6.)/6.))-.5),0.,1.)
    crag = 1.+.16*np.sin(pi*t)*rough*2.
    z = low+(coroa-low)*(1.-t)**1.05*crag
    # The streets are cut into the slope.
    s, _, level, away, half = da_rua(X,D)
    z = z+(level-z)*ease((.75-(away-half))/.7)*(w > -.2)
    return np.where(w > 0.,z,sea-.3-.45*np.maximum(0.,-w)*(1.-.6*soft))


_grade, _oeste, _sul = .25, -34., -14.
_x, _d = np.meshgrid(np.arange(_oeste,36.,_grade),np.arange(_sul,100.,_grade),indexing='ij')
_w = dentro(terra,_x,_d)
_altura, _dentro = relevo(_x,_d,_w), _w


def raster(field, x, d):
    u, v = min(field.shape[0]-1.001,max(0.,(x-_oeste)/_grade)), min(field.shape[1]-1.001,max(0.,(d-_sul)/_grade))
    i, j = int(u), int(v)
    u, v = u-i, v-j
    return float((1.-u)*((1.-v)*field[i,j]+v*field[i,j+1])+u*((1.-v)*field[i+1,j]+v*field[i+1,j+1]))


def chao(x, d):
    """The ground under a point."""
    return raster(_altura,x,d)


def fundo(x, d):
    """Metres from the shore, positive on land."""
    return raster(_dentro,x,d)


def tinta(name, low, high, looks, wet=None, grain=(1.7,1.7,1.7)):
    """Ground of two tones mottled into each other. Others grow over it where a number of the mesh says so."""
    g = bd._Graph(surface(name,low,.92))
    field = lambda label: g.node('Attribute',attribute_name=label).outputs['Fac']
    def tones(a, b, scale):
        return g.blend(g.node('MapRange',g.noise(1.,5.,scale),.36,.64).outputs[0],color(a),color(b))
    def cover(label, scale, soft=.13, wild=.9):
        share = g.math('MULTIPLY_ADD',g.noise(1.,4.,scale),wild,field(label))
        return g.node('MapRange',share,.5*wild+.5-soft,.5*wild+.5+soft).outputs[0]
    out = tones(low,high,grain)
    for label,a,b,scale in looks:
        tone = tones(a,b,tuple(2.3*s for s in scale))
        if label == 'Rocha':                    # the beds and cracks of the limestone
            for stretch,low_,high_,dark in (((.7,.7,5.5),.44,.52,.7),((2.6,2.6,.9),.36,.44,.8)):
                tone = g.blend(1.,tone,g.node('MapRange',g.noise(1.,7.,stretch),low_,high_,dark,1.).outputs[0],'MULTIPLY')
        elif label == 'Mato':                   # single tufts
            tone = g.blend(1.,tone,g.node('MapRange',g.noise(1.,3.,(7.,7.,7.)),.42,.6,.78,1.12).outputs[0],'MULTIPLY')
        out = g.blend(cover(label,scale),out,tone)
    if wet:
        share = cover('Molhado',(1.6,1.6,1.6))
        out = g.blend(share,out,color(wet))
        g.set(g.bs.inputs['Roughness'],g.math('MULTIPLY_ADD',share,-.5,.9))
    return g, out, field, tones


def material_da_encosta():
    """Dry grass and scrub on pale limestone. The streets are painted by their distance from the middle, so that their edges stay sharp."""
    g, out, field, tones = tinta('Encosta','8f9a55','b3ad69',(('Mato','4a6136','74864a',(1.4,1.4,1.4)),('Terra','cfae74','e2c994',(.9,.9,.9)),('Rocha','f1e7cf','bfab86',(1.3,1.3,3.2)),
                                 ('Areia','f3e0b4','e5cb95',(.8,.8,.8)),('Rua','dfd3bb','c9bb9f',(1.,1.,1.))),'7d6b52')
    via, eixo, corrida = (field(k) for k in ('Via','Eixo','Corrida'))
    out = g.blend(g.math('LESS_THAN',via,1.16),out,color('e6dcc6'))
    out = g.blend(g.math('LESS_THAN',via,1.),out,tones('827d79','958e86',(2.2,2.2,2.2)))
    dash = g.math('MULTIPLY',g.math('MULTIPLY',g.math('LESS_THAN',via,.5),g.math('LESS_THAN',g.math('ABSOLUTE',eixo),.022)),g.math('LESS_THAN',g.math('FRACT',g.math('DIVIDE',corrida,.7)),.55))
    g.set(g.bs.inputs['Base Color'],g.blend(dash,out,color('f1ead9')))


def encostar(X, D, w, reach):
    """Move the points just off the quay in below its coping, so that the ground ends behind the wall. Returns what moved and what stays outside."""
    line = np.array([p[:3] for p in cais_oeste])
    edge = np.interp(D,line[:,1],line[:,0])+.16
    moved = (D < -9.4) & (D > -12.) & (X < edge) & (X > edge-reach)
    out = (D < -9.4) & (D > -12.) & (X <= edge-reach) & (X > edge-2.)
    X = np.where(moved,edge,X)
    far, at = ao_longo(cais_norte,X,D)
    x, d, h = (np.interp(at,np.arange(len(cais_norte)),[p[k] for p in cais_norte]) for k in range(3))
    inland = (D-d)*np.cos(h)-(X-x)*np.sin(h)
    near = (far < 2.) & (X > 7.3)
    south = near & (inland < .16) & (inland > -reach)
    out |= near & (inland <= -reach)
    return np.where(south,x-.16*np.sin(h),X), np.where(south,d+.16*np.cos(h),D), moved | south, out


def solo(name, xs, ds, sunk=0., keep=None):
    """A piece of ground over even rows, with what covers it as numbers for the material."""
    X, D = np.meshgrid(xs,ds,indexing='ij')
    w = dentro(terra,X,D)
    Z = relevo(X,D,w)-sunk
    n = len(ds)
    X, D, moved, out = encostar(X,D,w,1.1*hypot(xs[1]-xs[0],ds[1]-ds[0]))
    Z = np.where(moved,nivel-.02-sunk,Z)
    use = np.zeros((len(xs)-1,n-1),bool)
    corners = [(slice(i,len(xs)-1+i),slice(j,n-1+j)) for i,j in ((0,0),(1,0),(1,1),(0,1))]
    for c in corners:
        use |= w[c] > -.7
    use &= ~np.logical_and.reduce([moved[c] for c in corners])
    use &= ~np.logical_or.reduce([out[c] for c in corners])
    use &= np.abs(X[1:,1:]) < np.array([lens.reach(d)+3. for d in ds[1:]])
    if keep:
        use &= keep(.5*(X[1:,1:]+X[:-1,1:]),.5*(D[1:,1:]+D[1:,:-1]))
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    ob = mesh(name,[xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],Z.ravel()[used]),1).tolist()],back.reshape(-1,4).tolist(),'Encosta',True)
    steep = np.hypot(np.gradient(Z,axis=0)/np.gradient(xs)[:,None],np.gradient(Z,axis=1)/np.gradient(ds)[None,:])
    wild = lambda seed,scale: bd._fractal(scale*X,scale*D,seed,4)
    soft, sea = areal(X,D), mar(D)
    s, run, _, away, half = da_rua(X,D)
    hill = np.hypot(X-forte_at[0],D-forte_at[1])
    rua = np.maximum(ease((X-7.2)/1.6)*ease((13.-D)/4.)*ease((2.6-Z)/.8),ease((7.4-hill)/.8)*ease((X-2.4)/1.2)*ease((8.-D)/2.))
    rua = np.maximum(rua,ease((X-6.7)/.4)*ease((-8.6-D)/.4))
    rock = np.clip(ease((steep-.72)/.4)*(.75+.9*wild(31,.8)),0.,1.)*(D < 20.)+np.clip(ease((steep-.6)/.4)*1.2,0.,1.)*(D >= 20.)
    rock = np.maximum(rock,ease((.55-w)/.3)*(X < 7.))*(1.-soft*(w < 2.4))
    fields = dict(Mato=ease((wild(33,.5)+.3+.28*ease((D-20.)/6.))/.3)*(1.-soft*(w < 2.9)),Terra=.9*ease((wild(35,.42)+.05)/.25)*(1.-.75*ease((D-20.)/6.)),Rocha=rock,Areia=soft*ease((2.6-w)/.5),Rua=rua*(1.-rock),Molhado=ease((sea+.09+.08*wild(37,1.)-Z)/.09)*ease((3.4-w)/.8))
    numbers = {k:np.clip(v,0.,1.) for k,v in fields.items()} | dict(Via=np.clip(away/half,0.,3.),Eixo=np.clip(s*half,-3.,3.),Corrida=run)
    for label,values in numbers.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel()[used].astype(np.float32))
    return ob


def terras():
    material_da_encosta()
    solo('Castle hill',np.arange(-10.6,14.21,.2),np.arange(-11.,22.01,.2))
    solo('Bank',np.arange(-17.,9.1,.4),np.arange(21.8,94.6,.45),sunk=.02)
    solo('Worked earth',np.arange(14.2,46.,.5),np.arange(-30.,22.1,.4),sunk=.0)
    solo('Gravel',np.arange(9.,52.,1.),np.arange(21.8,94.,1.),sunk=.05)


def duna(X, D, w):
    """Tróia: low dunes behind a flat beach."""
    k = np.interp(D,(20.,60.),(1.,.75))
    return mar(D)+np.where(w > 0.,k*(.05+.1*np.minimum(w,1.2)+ease((w-1.2)/2.4)*(.4+.55*np.clip(.5+1.1*bd._fractal(.42*X,.7*D,71,4),0.,1.))),-.25+.3*w)


def restinga():
    """The sand spit of Tróia with its dunes and pines."""
    g, out, _, _ = tinta('Duna','f3e2b8','e4cb96',(('Mato','7f8f52','a8ab68',(1.1,1.1,1.1)),('Pinhal','4d6a3d','6d8449',(.9,.9,.9))),'c4a878')
    g.set(g.bs.inputs['Base Color'],out)
    xs, ds = np.arange(-46.,-10.,.4), np.arange(20.,64.,.35)
    X, D = np.meshgrid(xs,ds,indexing='ij')
    w = dentro([p[:2] for p in troia],X,D)
    Z, n = duna(X,D,w), len(ds)
    use = np.zeros((len(xs)-1,n-1),bool)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= w[i:len(xs)-1+i,j:n-1+j] > -.7
    use &= np.abs(X[1:,1:]) < np.array([lens.reach(d)+3. for d in ds[1:]])
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    ob = mesh('Shore',[xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],Z.ravel()[used]),1).tolist()],back.reshape(-1,4).tolist(),'Duna',True)
    wild = lambda seed,scale: bd._fractal(scale*X,scale*D,seed,4)
    for label,values in dict(Mato=ease((w-1.8)/1.4)*ease((wild(73,.6)+.12)/.3),Pinhal=ease((w-3.4)/1.5)*ease((wild(75,.3)+.2)/.3),Molhado=ease((mar(D)+.06-Z)/.05)).items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel()[used].astype(np.float32))


# --- The Sado and the open sea ---------------------------------------------------------------

cais_sul = curve([(-6.4,-76.),(-4.9,-62.),(-3.8,-51.),(-2.3,-44.6),(1.4,-39.6),(7.,-35.),(14.,-31.2),(21.6,-28.),(34.,-24.)],.25)
molhe = np.array([p[:2] for p in cais_sul]+[(60.,-24.),(60.,-76.)])
# What is under way, as (x, d, heading, length, strength of the wake).
rota = [(-4.6,-18.,204.,6.8,.75), (-14.8,-3.,176.,8.4,.8), (3.6,-22.4,197.,3.6,.8), (-12.,12.6,20.,1.6,.5), (-16.5,17.,200.,1.4,.4), (-11.4,-26.4,26.,4.1,.5)]
golfinhos = [(-7.,-32.4,14.,2.6,.46,.03,1.25), (-4.6,-30.4,18.,2.7,.8,-.06,1.65), (-3.65,-33.2,8.,2.5,.4,.34,1.1), (-5.1,-36.1,16.,2.75,.7,0.,1.6), (-2.9,-28.4,22.,1.9,.62,.08,1.45)]       # (x, d, heading, length, how far out, head up, how round)


def material_do_rio():
    """Blue-green over the channel, turquoise in the coves, with lanes of wind, foam and the path of the low sun."""
    g = bd._Graph(material('Fjord'))
    tree, bs = g.nt, g.bs
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.26),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('14566f'), color('35869c')
    field = lambda label: g.node('Attribute',attribute_name=label).outputs['Fac']
    grain = lambda scale,low,high: g.node('MapRange',g.noise(1.,2.8,scale),low,high).outputs[0]
    place = g.node('NewGeometry').outputs['Position']
    along = [g.node('VectorMath',place,tuple(k*v for v in xyz(*axis)),operation='DOT_PRODUCT').outputs['Value'] for axis,k in (((1.,0.,0.),1.5),((0.,1.,0.),4.6))]
    glint = g.node('MapRange',g.node('TexNoise',g.node('CombineXYZ',*along).outputs[0],None,1.,2.2,.55).outputs[0],.5,.68).outputs[0]
    # The sheet falls towards the horizon but mirrors the sky as level water does.
    level = g.node('VectorMath',g.node('Attribute',attribute_name='Queda').outputs['Vector'],tuple(xyz(0.,1.,0.)),g.node('NewGeometry').outputs['Normal'],operation='MULTIPLY_ADD')
    g.set(tree.nodes['Bump'].inputs['Normal'],g.node('VectorMath',level.outputs[0],operation='NORMALIZE').outputs[0])
    out = ramp.outputs[0]
    for label,tone in (('Vento','62b0cf'),('Baixio','3fd6c6'),('Banco','d9d2a6')):
        out = g.blend(field(label),out,color(tone))
    g.set(bs.inputs['Base Color'],out)
    path = g.node('MixRGB',None,field('Sol'),field('Alba'))           # below the setting sun, and at dawn below the rising one
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',dict(dawn=.5,evening=1.1,dusk=.16).get(phase,0.)),frame)
    g.set(bs.inputs['Emission Strength'],g.math('MULTIPLY',path.outputs[0],glint))
    foam = field('Espuma')
    lace = g.math('SMOOTH_MIN',g.math('MULTIPLY',foam,grain((3.2,3.2,1.),.2,.5)),g.math('MULTIPLY',foam,grain((6.5,6.5,1.),.24,.46)),.1)
    white = g.node('BsdfDiffuse',color('f4fbfa'))
    g.set(tree.nodes['Material Output'].inputs['Surface'],g.node('MixShader',lace,bs.outputs[0],white.outputs[0]).outputs[0])


def esteiras(X, D):
    """White water behind whatever is under way, and round the dolphins."""
    out = np.zeros(X.shape)
    for x,d,turn,l,power in rota:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        back = np.maximum(0.,-s-.3*l)
        arms = np.exp(-((np.abs(v)-.11*l-.15*(back+.2*l))/(.07+.03*back))**2)*np.exp(-back/(.7*l))*(s < .42*l)
        trail = np.exp(-(v/(.05+.07*l+.05*back))**2)*np.exp(-back/(.95*l))*(s < -.38*l)
        bow = np.exp(-(((np.hypot((s-.4*l)/.12,v/.1))/l)-.4)**2/.05)*(s > .3*l)
        out = np.maximum(out,power*np.maximum(np.maximum(.8*arms,trail),.8*bow))
    for x,d,turn,l,*_ in golfinhos:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        r = np.hypot(s/(.5*l),v/(.17*l))
        out = np.maximum(out,.95*np.exp(-((r-1.05)/.24)**2)*(.72+.28*np.sin(9.*s/l+x)))
        out = np.maximum(out,.7*np.exp(-(v/(.05+.1*np.maximum(0.,-s-.4*l)))**2)*np.exp(-np.maximum(0.,-s-.4*l)/(.7*l))*(s < -.4*l))
    return out


def enseadas(X, D):
    """Clear shallow water off the beaches."""
    return np.clip(1.9*np.max([k*(1.9-np.hypot(X-a,D-b)/r) for (a,b,r),k in zip(areais,(.75,1.,1.,1.))],axis=0),0.,1.)


def baixios(X, D):
    """Distance from the sandbanks on the bar, as a share of their size."""
    out = np.full(X.shape,9.)
    ragged = .3*bd._fractal(.35*X,.35*D,17,3)
    for u,d,a,b in bancos:
        x = no_mar(u,d)[0]
        out = np.minimum(out,np.hypot((X-x)/(a*1.3),(D-d)/(b*3.))+ragged)
    return out


def sado():
    """One sheet of water from the viewer to the horizon, with its shallows and the path of the sun."""
    material_do_rio()
    rows = fileiras((-72.,-46.,.8),(-46.,14.,.25),(14.,44.,.4),(44.,offing+1.6,.7))
    t = np.linspace(-1.,1.,181)[:,None]
    X = np.array([lens.reach(d)+3. for d in rows])*t
    D = np.broadcast_to(rows,X.shape)
    open_to = np.interp(D,(-20.,10.,40.),(.5,.8,1.))
    calm = np.interp(D,(-20.,20.,50.),(1.,.6,.2))
    Z = calm*(.013*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.008*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    w = {name:dentro(loop,X,D) for name,loop in dict(terra=terra,troia=[p[:2] for p in troia],molhe=molhe).items()}
    natural = 1.-ease((X-6.4)/1.5)*(D < 0.)
    soft, bar = areal(X,D), baixios(X,D)
    wild = np.clip(.5+.9*bd._fractal(.5*X,.5*D,41,3),0.,1.)
    off, out = np.maximum(0.,-w['terra']), np.maximum(0.,-w['troia'])
    low = np.maximum(np.exp(-off/np.where(D > 20.,2.3,1.6))*(.5+.5*soft)*natural,.85*np.exp(-out/2.4))
    swell = .5+.5*np.sin(1.35*off+.6*np.sin(.5*X)+.9*np.sin(.31*D))
    foam = natural*open_to*np.maximum(np.exp(-((off-.05)/(.14+.22*wild))**2),.5*np.exp(-((off-.75)/.2)**2)*wild*(D > 18.))
    foam = np.maximum(foam,.8*np.exp(-((out-.1)/(.18+.2*wild))**2)*open_to)
    surf = np.exp(-((bar-1.25-.18*np.sin(.9*X))/.16)**2)+.8*np.exp(-((bar-1.75-.2*np.sin(.7*X+1.))/.13)**2)
    foam = np.maximum(np.maximum(foam,np.clip(surf,0.,1.)*(.55+.45*wild)),esteiras(X,D))
    tide = bd._fractal(.07*X+.02*D,.42*D-.06*X,47,4)
    away = np.clip((D-4.)/50.,0.,1.)
    scale = np.array([lens.scale(d,mar(d)) for d in rows])
    fields = dict(Espuma=foam,Baixio=np.maximum(.9*low*(.6+.4*wild),.95*enseadas(X,D)*(.8+.2*wild))+.55*np.clip(1.9-bar,0.,1.)*(bar > .8),Banco=.85*ease((1.05-bar)/.3),
                  Vento=np.clip(.06+.5*np.clip(.5+1.3*tide,0.,1.)*(.35+.65*away)+.24*away+.0*swell,0.,.72),
                  **{label:np.exp(-((X*scale-at)/(.8+.03*np.maximum(0.,-14.-D)))**2)*np.interp(D,(-70.,-30.,-8.,30.),(.3,.8,1.,1.)) for label,at in (('Sol',sunset),('Alba',sunrise))})
    dry = (w['terra'] > 1.6)|(w['troia'] > 1.6)|(w['molhe'] > 1.)     # no water below the ground that stays well above it
    n = X.shape[1]
    use = np.zeros((X.shape[0]-1,n-1),bool)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= ~dry[i:X.shape[0]-1+i,j:n-1+j]
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = np.stack((X.ravel(),D.ravel(),(mar(D)+Z).ravel()),1)[used].tolist()
    ob = mesh('Sado',[xyz(*p) for p in points],back.reshape(-1,4).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel()[used].astype(np.float32))
    slope = np.array([(mar(d+.2)-mar(d-.2))/.4 for d in rows])
    fall = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3)).reshape(-1,3)[used]
    ob.data.attributes.new('Queda','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())


# --- Mountains and the far shore -------------------------------------------------------------

def moinho(h):
    """A Portuguese windmill: a white tower, a dark cone and four sails of cloth."""
    b = city_parts()
    b.vertical(0.,0.,-.2*h,.6*h,.2*h,'f8f4ea',.165*h,n=10)
    b.vertical(0.,0.,.6*h,.82*h,.19*h,'5d4a40',.01*h,n=10)
    b.block(0.,-.19*h,.18*h,.09*h,.03*h,.2*h,'4a6f9a')
    for i in range(4):
        a = .5+pi*i/2
        b.tube((0.,-.24*h,.62*h),(.46*h*cos(a),-.24*h,.62*h+.46*h*sin(a)),.012*h,'6a4c38',n=4)
        c = a+.55
        b.face([(.08*h*cos(a),-.25*h,.62*h+.08*h*sin(a)),(.32*h*cos(c),-.25*h,.62*h+.32*h*sin(c)),(.45*h*cos(a),-.25*h,.62*h+.45*h*sin(a))],'f7efdf')
    return b


def recortar(name, left=-99., right=99., cliffs=None, cape=None, detail=1.):
    """Let a painted range stop at its cape instead of running on along the horizon, and turn the slopes over the sea to white cliffs.

    Left of `cape` the ground falls steeply and goes on below the horizon. The last tab looks at it from higher up, over the edge
    of the sea. The foot shows there too, so it gets one soft tone instead of the stripes of the slope above it.
    """
    ob = sc.objects['Valley • '+name]
    co = np.empty(3*len(ob.data.vertices),np.float32)
    ob.data.vertices.foreach_get('co',co)
    co = co.reshape(-1,3)@np.array(ob.matrix_basis.to_3x3()).T+np.array(ob.matrix_basis.translation)
    x, d = C*co[:,0]-S*co[:,1], S*co[:,0]+C*co[:,1]
    a, b = d-lens.d, co[:,2]-lens.z
    k = focus/(a*lens.c-b*lens.s)
    u, v = (x-lens.x)*k, .5-(a*lens.s+b*lens.c)*k/lens.rise
    if cape:
        t = np.maximum(0.,cape-u)
        co[:,2] -= 2.2*t*t/(t+.3)/lens.scale(float(np.median(d)))
        back = (co-np.array(ob.matrix_basis.translation))@np.linalg.inv(np.array(ob.matrix_basis.to_3x3())).T
        ob.data.vertices.foreach_set('co',back.astype(np.float32).ravel())
    kernel = np.hanning(93)[1:-1]
    for label,slot,k in (('Tint','color',4),('Sunlight','color',4),('Openness','value',1),('Mist','value',1)):
        data = np.empty(k*len(u),np.float32)
        ob.data.attributes[label].data.foreach_get(slot,data)
        grid = data.reshape(round(62.*detail/.084)+1,-1,k)
        soft = np.stack([np.convolve(np.pad(grid[:,-2,c],45,mode='edge'),kernel/kernel.sum(),'valid') for c in range(k)],1)
        for j in range(1,8):
            grid[:,-j] += (soft-grid[:,-j])*min(1.,(8-j)/5.)
        ob.data.attributes[label].data.foreach_set(slot,data)
    if cliffs:
        tint = np.empty(4*len(u),np.float32)
        ob.data.attributes['Tint'].data.foreach_get('color',tint)
        tint = tint.reshape(-1,4)
        share = ease((cliffs-u)/1.6)*np.clip(.55+1.5*bd._fractal(1.6*u,60.*v,29,4),0.,1.)
        tint[:,:3] += (np.array(color('f2e8d6')[:3])-tint[:,:3])*(.9*share)[:,None]
        ob.data.attributes['Tint'].data.foreach_set('color',tint.ravel())
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero((u < left)|(u > right))[0].tolist()],context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()


def convento(serra, rng):
    """The white convent of the Arrábida: rows of cells stepped up the slope, with a chapel above them."""
    b, k = city_parts(), 1./lens.scale(154.)
    for t,u0,n in ((.66,-7.05,4),(.58,-6.9,6),(.5,-6.75,6),(.42,-6.4,5),(.34,-6.2,3)):
        for i in range(n):
            x, d, z = serra.slope(u0+.25*i+rng.uniform(-.04,.04),t+rng.uniform(-.015,.015))
            w, h = rng.uniform(.2,.28)*k, rng.uniform(.15,.25)*k
            b.block(x,d-.3,z+.2*h,w,.6*w,1.6*h,'fdfaf2')
            b.block(x,d-.3,z+1.08*h,1.08*w,.7*w,.2*h,'cf8260')
            b.block(x,d-.3-.31*w,z+.5*h,.2*w,.02,.32*h,'46525c')
    x, d, z = serra.slope(-5.95,.24)
    b.block(x,d-.2,z+.12*k,.22*k,.2*k,.44*k,'fdfaf2')
    b.vertical(x,d-.2,z+.34*k,z+.5*k,.12*k,'f3ead9',.01,n=6)
    bd.put(b,'Convento da Arrábida',0.,0.,0.,0.,haze=.16,flood=.4,paint=True)


def serras(rng):
    """Each plane of the Arrábida a step paler than the one before, and the ridge of Palmela on the right."""
    foot = skyline-.001
    bd.hills('Serra do Risco',[(-12.9,-.9),(-12.4,-.5),(-11.9,-.08),(-11.2,.36),(-10.2,.66),(-9.,.86),(-7.8,1.),(-6.,1.3),(-2.,1.5),(8.,.8),(31.,.5)],212.,foot,haze=.6,woods=('5f7a68','8b9477'),seed=31,detail=.9)
    recortar('Serra do Risco',-13.1,-4.,cliffs=-10.4,cape=-11.3,detail=.9)
    bd.mountains('Formosinho',[(-9.1,-.35),(-8.6,.05),(-7.9,.55),(-7.3,1.15),(-6.7,1.95),(-6.,2.7),(-5.2,3.25),(-4.4,3.45),(-3.3,3.25),(-2.,3.12),(-.4,2.98),(1.4,2.74),(3.2,2.25),(4.6,1.6),(6.,.9),(7.4,.5),(31.,.4)],184.,foot,haze=.48,
                 rugged=.5,rock=('e2dbcd','aaa08f'),cover=('4d6a50','7a8b5e'),treeline=1.12,canopy=.04,seed=17)
    recortar('Formosinho',-10.,8.,cliffs=-6.9,cape=-8.3)
    serra = bd.mountains('Serra da Arrábida',[(-8.6,-.35),(-8.1,0.),(-7.4,.6),(-6.7,1.15),(-5.9,1.62),(-5.,1.9),(-4.,2.02),(-3.,1.9),(-2.,2.08),(-.8,2.22),(.6,2.1),(2.,1.9),(3.2,1.7),(4.4,1.35),(5.4,.95),(6.4,.62),(7.6,.45),(9.,.5),(12.,.6),(31.,.4)],154.,foot,
                         haze=.21,rugged=.5,rock=('efe7d8','b3a994'),cover=('355a3a','6b8749'),treeline=1.15,canopy=.06,seed=23)
    recortar('Serra da Arrábida',-9.5,10.5,cliffs=-6.6,cape=-7.8)
    bd.hills('Serra de São Luís',[(6.2,-.2),(7.4,.12),(8.4,.52),(9.4,1.08),(10.4,1.58),(11.4,1.85),(12.6,1.76),(14.,1.42),(16.,1.12),(18.,.92),(31.,.6)],136.,.3985,haze=.2,woods=('3c5c3e','6f8650'),seed=37,lights=(50,8.,18.))
    recortar('Serra de São Luís',6.1)
    louro = bd.hills('Serra do Louro',[(9.,-.1),(11.5,.35),(13.4,.8),(15.,1.12),(16.4,1.24),(17.6,1.5),(18.7,1.86),(19.8,1.8),(21.,1.4),(23.,1.1),(31.,.9)],119.,.3985,haze=.13,woods=('56713f','93a05a'),seed=41,lights=(80,13.,25.))
    recortar('Serra do Louro',8.9)
    convento(serra,rng)
    k = 1./lens.scale(119.)
    x, d, z = louro.crest(18.8)
    castle = bd.castle(1.9,3.2,wall='d8b98c',towers=4,keep=True,style='fort')
    bd.put(castle,'Castelo de Palmela',x,d-.4,z-.16,.12,haze=.1,flood=.5,paint=True,scale=.62*k)
    houses = city_parts()
    for _ in range(46):
        u, t = rng.gauss(18.9,1.3), rng.uniform(.12,.62)
        x, d, z = louro.slope(u,t)
        w, h = rng.uniform(.17,.3)*k, rng.uniform(.13,.2)*k
        houses.block(x,d-.1,z+.3*h,w,.7*w,1.4*h,rng.choice(('faf6ec','f3ead6','f6efe0')))
        houses.block(x,d-.1,z+1.12*h,1.1*w,.8*w,.3*h,'b9674a')
    bd.put(houses,'Palmela',0.,0.,0.,0.,haze=.13,paint=True)
    for u,s in ((12.6,.72),(13.7,.8),(14.9,.86),(16.1,.8)):
        x, d, z = louro.crest(u)
        bd.put(moinho(1.15*k*s),'Moinho %.0f'%(10*u),x,d-.3,z-.04,rng.uniform(-.3,.3),haze=.1,paint=True)


def ao_largo():
    """A cargo ship on the horizon and a few sails on the bar."""
    x, d = no_mar(-15.4,90.)
    bd.put(bd.ship(3.6,'cargo',hull='8a3a2c'),'Cargueiro',x,d,mar(d)-.05,.08,haze=.3)
    for u,d,l,turn in ((-12.4,49.,1.15,.3),(-11.7,64.,1.,2.8),(-19.6,66.,1.,.2)):
        x, d = no_mar(u,d)
        bd.put(bd.ship(l,'sail'),'Vela na barra',x,d,mar(d)-.02,turn,haze=.16)


# --- Forte de São Filipe ---------------------------------------------------------------------

def topo(d):
    """The top of the walls below the parapet. The fort climbs a little with its hill."""
    return 6.5+.08*(d-forte_at[1])


patio = 7.6                                     # level of the upper battery with the chapel
cavaleiro = [(forte_at[0]+.15+k*.53*cos(radians(a+9.)),forte_at[1]+1.+k*.53*sin(radians(a+9.))) for k,a in (
    (6.6,-86),(5.1,-57),(6.8,-25),(5.3,6),(6.4,36),(5.1,66),(6.1,95),(5.1,122),(6.4,150),(5.3,180),(6.8,206),(5.1,240))]


def parapeito(f, loop, top, mat, *, high=.44, sill=.15, thick=.32, bay=.86, gap=.2, coping='Cordão'):
    """A parapet with embrasures. top gives its foot at a depth, thick reaches inwards."""
    inner = inset(loop,thick)
    for i in range(len(loop)):
        a, b, p, q = loop[i], loop[(i+1)%len(loop)], inner[i], inner[(i+1)%len(loop)]
        def spot(t, k):
            e, g = ((a[j]+(b[j]-a[j])*t) for j in (0,1)), ((p[j]+(q[j]-p[j])*t) for j in (0,1))
            return tuple(u+(v-u)*k for u,v in zip(e,g))
        def wall(t0, t1, z0, z1, cheeks):
            o0, o1, n1, n0 = spot(t0,0.), spot(t1,0.), spot(t1,1.), spot(t0,1.)
            f.face([(*o0,top(o0[1])+z0),(*o1,top(o1[1])+z0),(*o1,top(o1[1])+z1),(*o0,top(o0[1])+z1)],mat)
            f.face([(*n1,top(n1[1])+z0),(*n0,top(n0[1])+z0),(*n0,top(n0[1])+z1),(*n1,top(n1[1])+z1)],mat)
            f.face([(*o0,top(o0[1])+z1),(*o1,top(o1[1])+z1),(*n1,top(n1[1])+z1),(*n0,top(n0[1])+z1)],coping)
            for (s,e),yes in (((o1,n1),cheeks[1]),((n0,o0),cheeks[0])):
                if yes:
                    f.face([(*s,top(s[1])+z0),(*e,top(e[1])+z0),(*e,top(e[1])+z1),(*s,top(s[1])+z1)],mat)
        long = hypot(b[0]-a[0],b[1]-a[1])
        n = max(1,round(long/bay))
        wall(0.,1.,0.,sill,(False,False))
        for k in range(n):
            t0, t1 = k/n+(.5*gap/long if k else 0.), (k+1)/n-(.5*gap/long if k < n-1 else 0.)
            wall(t0,t1,sill,high,(k > 0,k < n-1))


def guarita(f, x, d, z, k=1.):
    """A sentry box on a corbel, round, with a cap and a stone ball."""
    lathe(f,[(z+k*a,k*r) for a,r in ((-.62,.05),(-.36,.2),(-.08,.37),(.02,.42),(.1,.42),(.14,.36))],'Cordão',12,lid=False,x=x,d=d)
    lathe(f,[(z+k*a,k*r) for a,r in ((.14,.35),(.98,.34))],'Muralha',12,lid=False,x=x,d=d)
    lathe(f,[(z+k*a,k*r) for a,r in ((.98,.42),(1.07,.44),(1.1,.37),(1.28,.33),(1.45,.22),(1.56,.07),(1.58,.045))],'Cordão',12,x=x,d=d)
    f.lump(x,d,z+1.64*k,.075*k,.075*k,.085*k,'Cordão',n=8,bands=4)
    for a in (-150.,-90.,-30.):
        g = f.child(x,d,z,a+90.)
        g.box(0.,-.345*k,.62*k,.07*k,.03*k,.26*k,'Sombra')


def escudo(f, x, d, z, s):
    """A crowned shield above the gate, without any device."""
    f.prism([(x+s*u,z+s*v) for u,v in ((-.4,.5),(-.4,-.1),(0.,-.6),(.4,-.1),(.4,.5))],d-.05,.05,'Cordão')
    f.prism([(x+s*u,z+s*v) for u,v in ((-.36,.56),(.36,.56),(.46,.9),(.2,.72),(0.,.98),(-.2,.72),(-.46,.9))],d-.06,.06,'Cordão')


def arco(f, x, z, w, h, mat, d=0., n=9, moldura=None, borda=.07):
    """A round-headed opening springing at h, with a surround."""
    line = [(x-w*.5,z)]+[(x-w*.5*cos(pi*i/n),z+h+w*.5*sin(pi*i/n)) for i in range(n+1)]+[(x+w*.5,z)]
    f.face([(a,d-.012,b) for a,b in reversed(line)],mat)
    if moldura:
        k = (w*.5+borda)/(w*.5)
        wide = [(x+(a-x)*k,z+h+(b-z-h)*k if b > z+h else b) for a,b in line]
        for (a,b),(c,e),(p,q),(r,s) in zip(line,line[1:],wide,wide[1:]):
            f.shape([(a,d-.012,b),(c,d-.012,e),(a,d-.05,b),(c,d-.05,e),(p,d-.05,q),(r,d-.05,s),(p,d,q),(r,d,s)],[(0,2,3,1),(2,4,5,3),(4,6,7,5)],moldura)


def telhado(f, w, l, h, rise, mat, kind='duas', over=.12, x=0., d=0., empena='Cal', beiral='Beiral'):
    """Clay tiles over a plan, with a pale moulding below the eaves. duas has its ridge along x, frente along d, quatro is hipped."""
    a, b, t = w*.5+over, l*.5+over, .06
    f.box(x,d,h-.5*t,w+.9*over,l+.9*over,t,beiral)
    z, top = h+.004, h+rise
    c = [(x-a,d-b,z),(x+a,d-b,z),(x+a,d+b,z),(x-a,d+b,z)]
    if kind == 'duas':
        c = [(x-w*.5-.03,d-b,z),(x+w*.5+.03,d-b,z),(x+w*.5+.03,d+b,z),(x-w*.5-.03,d+b,z)]
        p, q = (c[0][0],d,top), (c[1][0],d,top)
        faces = [((c[0],c[1],q,p),mat),((c[2],c[3],p,q),mat),((c[1],c[2],q),empena),((c[3],c[0],p),empena)]
    elif kind == 'frente':
        c = [(x-a,d-l*.5-.03,z),(x+a,d-l*.5-.03,z),(x+a,d+l*.5+.03,z),(x-a,d+l*.5+.03,z)]
        p, q = (x,c[0][1],top), (x,c[2][1],top)
        faces = [((c[1],c[2],q,p),mat),((c[3],c[0],p,q),mat),((c[0],c[1],p),empena),((c[2],c[3],q),empena)]
    elif a >= b:
        m = max(.03,a-.85*b)
        p, q = (x-m,d,top), (x+m,d,top)
        faces = [((c[0],c[1],q,p),mat),((c[2],c[3],p,q),mat),((c[1],c[2],q),mat),((c[3],c[0],p),mat)]
    else:
        m = max(.03,b-.85*a)
        p, q = (x,d-m,top), (x,d+m,top)
        faces = [((c[1],c[2],q,p),mat),((c[3],c[0],p,q),mat),((c[0],c[1],p),mat),((c[2],c[3],q),mat)]
    for face,tone in faces:
        f.face(face,tone)
    f.tube((p[0],p[1],top+.01),(q[0],q[1],top+.01),.035,mat,n=5)


def janela(f, x, z, w, h, rng, *, d=0., moldura='Lioz', warm=False, sill=True, sash='Branco'):
    """A window in its surround, with a cross of bars in front of the glass."""
    t = .16*w
    panel(f,x,d-.012,z,w+2.*t,h+2.*t,moldura)
    panel(f,x,d-.018,z,w,h,sash)
    glass = vidro(rng,warm)
    for i in (-1,1):
        for j,k,e in ((.2,.5,.56),(-.32,.28,.3)):
            panel(f,x+i*.235*w,d-.023,z+j*h,.38*w,.98*e*h,glass)
    if sill:
        f.box(x,d-.03,z-.5*h-1.2*t,w+3.*t,.06,.7*t,moldura)


def bandeira(f, h, l, mat='Branco'):
    """The flag of Portugal on its pole: green at the hoist, red at the fly, and the golden sphere."""
    f.tube((0.,0.,0.),(0.,0.,h),.028,mat,.016,n=6)
    f.lump(0.,0.,h+.03,.04,.04,.04,'Amarelo',n=6,bands=3)
    g = f.child(name='Bandeira de Portugal')
    n, m, top = 42, 26, h-.06
    points = []
    for i in range(n+1):
        for j in range(m+1):
            u, v = i/n, j/m
            wave = sin(u*8.3+.7*v)+.26*sin(15.1*u-1.3*v)
            points.append((l*(.95+.02*wave)*u,.12*l*u*wave,top-l*(v*.66+u*(.1+.07*wave))))
    def tom(p, q):
        """Two fifths green, three red, and across the seam the sphere with the shield of five escutcheons."""
        a, b = abs(p-.4), abs(q-.5)*.66
        r = hypot(a,b)
        if a < .075 and b < .085 and a+.6*max(0.,.66*(q-.5)) < .1:
            return ('Azul' if a < .012 and b < .05 or b < .012 and a < .036 else 'Branco') if a < .045 and b < .058 else 'Encarnado'
        return 'Amarelo' if .125 < r < .165 or r < .14 and (b < .016 or abs(a-.095) < .012) else 'Verde' if p < .4 else 'Encarnado'
    pele(g,points,[((m+1)*i+j+1,(m+1)*(i+1)+j+1,(m+1)*(i+1)+j,(m+1)*i+j) for i in range(n) for j in range(m)],[tom((i+.5)/n,(j+.5)/m) for i in range(n) for j in range(m)])


def forte(rng):
    f = Frame('Forte de São Filipe')
    # Curtains and bastions, battered, with a rounded string course below the parapet.
    loop, n = estrela, len(estrela)
    low = [min(chao(*p),chao(*q))-.45 for p,q in zip(loop,inset(loop,-.5))]
    foot = inset(loop,-.3)
    for i in range(n):
        j = (i+1)%n
        a, b, p, q = loop[i], loop[j], foot[i], foot[j]
        f.face([(*p,low[i]),(*q,low[j]),(*b,topo(b[1])),(*a,topo(a[1]))],'Muralha')
    ring = inset(loop,-.03)
    f.line([(*p,topo(p[1])) for p in ring+ring[:1]],.075,'Cordão',n=6)
    parapeito(f,[tuple(p) for p in loop],lambda d: topo(d)+.05,'Muralha')
    floor = inset(loop,.3)
    c = (*forte_at,topo(forte_at[1])+.02)
    for i in range(n):
        a, b = floor[i], floor[(i+1)%n]
        f.face([c,(*a,topo(a[1])+.02),(*b,topo(b[1])+.02)],'Terrapleno')
    for i in range(0,n,2):
        x, d = loop[i]
        k = 1.-.16/hypot(x-forte_at[0],d-forte_at[1])
        guarita(f,forte_at[0]+k*(x-forte_at[0]),forte_at[1]+k*(d-forte_at[1]),topo(d)+.02,1.12)
    # The upper battery.
    up, m = cavaleiro, len(cavaleiro)
    base = inset(up,-.1)
    for i in range(m):
        j = (i+1)%m
        f.face([(*base[i],topo(base[i][1])-.1),(*base[j],topo(base[j][1])-.1),(*up[j],patio),(*up[i],patio)],'Muralha baixa')
    f.line([(*p,patio) for p in up+up[:1]],.05,'Cordão',n=5)
    parapeito(f,up,lambda d: patio+.03,'Muralha baixa',high=.27,sill=.1,thick=.2,bay=.8,gap=.17)
    floor, c = inset(up,.18), (forte_at[0]+.15,forte_at[1]+1.,patio+.01)
    for i in range(m):
        f.face([c,(*floor[i],patio+.01),(*floor[(i+1)%m],patio+.01)],'Terrapleno')
    capela(f.child(-.15,10.75,patio+.01,-8.),rng)
    governador(f.child(2.35,11.3,patio+.01,5.),rng)
    bandeira(f.child(2.5,7.85,patio+.01,-24.),2.5,1.15)
    porta(f,rng)
    escadas(f)
    visitantes(f,rng)
    # Guns behind the embrasures, and life on the terrace.
    for x,d,a in ((-3.1,6.9,232.),(.35,6.6,215.),(3.2,6.4,-35.),(5.2,7.5,-80.),(6.6,7.3,-60.)):
        g = f.child(x,d,topo(d)+.02,a)
        g.tube((-.2,0.,.2),(.42,0.,.26),.07,'Preto',.05,n=8)
        g.box(-.06,0.,.11,.34,.17,.1,'Madeira')
        for s in (-1,1):
            for u in (-.16,.08):
                g.tube((u,s*.09,.06),(u,s*.13,.06),.06,'Madeira',n=8)
    for x,d in ((4.1,8.1),(3.4,7.5),(5.1,8.3)):
        g = f.child(x,d,topo(d)+.02,rng.uniform(0.,90.))
        g.tube((0.,0.,0.),(0.,0.,.62),.012,'Inox',n=4)
        lathe(g,[(.5,.36),(.64,.02)],'Vela crua',8)
        g.tube((0.,0.,.2),(0.,0.,.22),.12,'Branco',n=8)


def visitantes(f, rng):
    """People who look out over the parapets."""
    for x,d,a in ((-3.5,7.6,-30.),(-3.2,7.3,20.),(-1.6,6.9,-10.),(1.5,3.9,10.),(1.9,3.8,-25.),(3.5,6.9,160.),(5.6,8.6,30.),(6.1,8.3,-60.),(4.6,7.4,200.)):
        pessoa(f.child(x,d,topo(d)+.03,a),rng,.34)
    for x,d,a in ((-1.2,8.1,0.),(.5,8.1,-20.),(3.7,8.2,30.),(1.2,8.7,140.),(4.6,9.4,40.)):
        pessoa(f.child(x,d,patio+.02,a),rng,.33)


def capela(f, rng):
    """The chapel of São Filipe, whitewashed, with stone corners and a bell over the gable."""
    w, l, h = 1.25, 2.1, .98
    prism(f,[(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)],0.,h,'Cal')
    telhado(f,w,l,h,.4,'Telha','frente',.07)
    for s in (-1,1):
        f.box(s*w*.5,-l*.5,h*.5,.13,.06,h+.02,'Lioz')
        f.tube((s*.5*w,-l*.5-.01,h+.02),(s*.5*w,-l*.5-.01,h+.24),.04,'Lioz',.012,n=4)
        f.beam((s*(w*.5+.06),-l*.5-.05,h+.03),(0.,-l*.5-.05,h+.46),.07,.06,'Lioz')
    arco(f,0.,.0,.34,.4,'Porta',-l*.5,9,'Lioz',.07)
    f.box(0.,-l*.5-.04,.66,.62,.05,.05,'Lioz')
    f.tube((0.,-l*.5-.03,.86),(0.,-l*.5+.01,.86),.13,'Lioz',n=14)
    f.tube((0.,-l*.5-.036,.86),(0.,-l*.5-.03,.86),.085,vidros[4],n=14)
    for s in (-1,1):
        panel(f,s*.38,-l*.5-.008,.22,.24,.4,'Azulejo azul')
    # Bell-cote.
    z, d = h+.4, -l*.5+.03
    for s in (-1,1):
        f.box(s*.15,d,z+.18,.1,.13,.4,'Cal')
    f.box(0.,d,z+.41,.46,.16,.07,'Lioz')
    f.prism([(-.21,z+.45),(.21,z+.45),(0.,z+.62)],d-.06,.12,'Cal')
    f.lump(0.,d,z+.22,.07,.07,.09,'Bronze',n=7,bands=3)
    f.box(0.,d,z+.74,.025,.025,.24,'Ferro')
    f.box(0.,d,z+.76,.13,.025,.025,'Ferro')
    for s,u in ((1,-.4),(1,.45),(-1,-.4),(-1,.45)):
        janela(f.child(s*w*.5,u,0.,90.*s),0.,.62,.16,.3,rng,warm=True)


def governador(f, rng):
    """The house of the governor: white, on two floors, hipped roofs and a loggia towards the sea."""
    for x,d,w,l,h in ((.35,.1,2.7,1.25,1.),(1.2,-.95,1.05,1.1,.86)):
        prism(f,[(x-w/2,d-l/2),(x+w/2,d-l/2),(x+w/2,d+l/2),(x-w/2,d+l/2)],0.,h,'Cal')
        telhado(f,w,l,h,.3,'Telha' if x < 1. else 'Telha clara','quatro',.1,x,d)
        g = f.child(x,d-l/2,0.)
        m = 5 if w > 2. else 2
        for i in range(m):
            u = ((i+.5)/m-.5)*w*.92
            if w > 2. and u > .62:
                continue
            janela(g,u,.72*h,.2,.27,rng,warm=i%2 == 0,moldura='Ocre')
            if i%2:
                arco(g,u,0.,.22,.24,'Verde escuro',0.,7,'Ocre',.04)
            else:
                janela(g,u,.27,.18,.22,rng,moldura='Ocre')
    for x,d,h in ((-.6,.3,1.34),(1.1,.25,1.36),(1.45,-.9,1.2)):
        f.box(x,d,h,.16,.16,.4,'Cal')
        f.box(x,d,h+.22,.22,.22,.05,'Telha')
    for i in range(5):                          # pergola with a vine
        f.tube((-1.3+.42*i,-1.15,0.),(-1.3+.42*i,-1.15,.56),.03,'Cal',n=6)
        f.box(-1.3+.42*i,-.82,.58,.04,.74,.04,'Madeira')
    f.box(-.46,-1.15,.6,1.86,.05,.05,'Madeira')


def porta(f, rng):
    """The gate in the re-entrant wall towards the town, with the paved forecourt where the road ends."""
    a, b = estrela[1], estrela[2]
    t = .5
    x, d = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
    g = f.child(x,d-.24,chao(x,d-1.)-.02,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    prism(g,[(-.52,-.1),(.52,-.1),(.52,.3),(-.52,.3)],-.4,1.42,'Lioz')
    g.box(0.,.08,1.46,1.2,.5,.09,'Cordão')
    g.prism([(-.5,1.5),(.5,1.5),(0.,1.86)],-.1,.3,'Lioz')
    arco(g,0.,0.,.5,.6,'Porta',-.1,9,'Cordão',.09)
    escudo(g,0.,-.1,1.24,.22)
    for s in (-1,1):
        g.box(s*.44,-.12,.62,.09,.06,1.2,'Cordão')


def escadas(f):
    """Broad steps from the lower to the upper battery, between low walls."""
    x, d, n, w = .75, 6.5, 11, 1.05
    z0, z1 = topo(d)-.05, patio
    for i in range(n):
        h = (z1-z0)*(i+1)/n
        f.box(x,d+.135*i+.01,z0+.5*h-.02,w,.134,h,'Terrapleno')
        f.box(x,d+.135*i,z0+h,w+.02,.155,.03,'Cordão' if i%2 else 'Creme')
    for s in (-1,1):
        u, a, b = x+s*(.5*w+.09), (d-.12,z0+.2), (d+.135*n,z1+.18)
        f.shape([(u+i*.08,v,z) for v,z in ((a[0],z0-.1),(b[0],z0-.1),(b[0],b[1]),(a[0],a[1])) for i in (-1,1)],[(0,1,7,6),(1,3,5,7),(2,0,6,4)],'Muralha baixa')
        f.shape([(u+i*.1,v,z+k) for v,z in (a,b) for k in (.004,.054) for i in (-1,1)],[(2,3,7,6),(0,1,3,2),(1,5,7,3),(4,0,2,6)],'Cordão')


# --- People, birds and trees -----------------------------------------------------------------

roupa = 'Branco','Branco','Encarnado','Azul','Azul claro','Verde','Amarelo','Laranja','Rosa forte','Turquesa','Lilás','Azul escuro','Creme'


def medida(d):
    """Model metres for a real metre at a depth. The hill and the town behind the dock are drawn smaller than the boats in front."""
    return float(np.interp(d,(-60.,-32.,-11.,10.,30.,60.,90.),(.38,.31,.225,.18,.14,.1,.07)))


def pessoa(f, rng, h=1.72, sit=False, hat=None, cloth=None, legs=None):
    """Somebody h tall, looking towards -d. Two of five wear a hat or a cap."""
    h *= rng.uniform(.93,1.06)
    cloth, legs = cloth or rng.choice(roupa), legs or rng.choice(('Azul escuro','Azul escuro','Creme','Porta','Azul'))
    skin, step = rng.choice(('Pele','Pele','Pele clara','Pele morena')), rng.uniform(.02,.1)*h
    if sit:
        f = f.child(0.,0.,-.24*h)
    for s in (-1,1):
        if sit:
            f.line([(s*.06*h,0.,.5*h),(s*.07*h,-.24*h,.48*h),(s*.07*h,-.25*h,.24*h)],.05*h,legs,n=5)
        else:
            f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.47*h),.045*h,legs,.055*h,n=5)
        f.line([(s*.11*h,0.,.78*h),(s*.15*h,-.03*h-.5*s*step,.63*h),(s*(.07 if sit else .14)*h,-(.2 if sit else .07)*h-s*step,(.56 if sit else .5)*h)],.03*h,cloth,n=4)
    f.tube((0.,0.,.44*h),(0.,0.,.81*h),.1*h,cloth,.125*h,n=7)
    f.lump(0.,0.,.905*h,.062*h,.068*h,.085*h,skin,n=7,bands=4)
    if hat or rng.random() < .3:
        f.tube((0.,0.,.94*h),(0.,0.,.955*h),.13*h,hat or 'Palha',n=9)
        f.tube((0.,0.,.95*h),(0.,0.,1.02*h),.075*h,hat or 'Palha',.06*h,n=8)
    else:
        f.lump(0.,.03*h,.935*h,.066*h,.058*h,.07*h,rng.choice(('Cabelo','Cabelo','Cabelo claro','Cal')),n=7,bands=3)


def gaivota(f, l, bank):
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Pena branca',n=6,bands=3)
    for s in (-1,1):
        a, b, c, e, g = (.07*l,0.,.02*l), (-.09*l,0.,.02*l), (.08*l,s*.3*l,(.12+bank*s)*l), (-.05*l,s*.3*l,(.12+bank*s)*l), (-.06*l,s*.62*l,(.04+2.*bank*s)*l)
        for quad,mat in (([a,b,e,c],'Pena branca'),([c,e,g],'Cinza')):
            f.face(quad if s < 0 else quad[::-1],mat)
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Pena branca',n=5,bands=2)
    f.tube((.25*l,0.,.03*l),(.31*l,0.,.02*l),.014*l,'Amarelo',.004*l,n=3)


def pinheiro(x, d, z, h, rng, name='Pinus pinea • Encosta', count=7, tones=(2,3,3,4)):
    """An umbrella pine: a leaning trunk that forks high up under a flat, dense crown."""
    f = Frame('Troncos',x,d,z-.05,rng.uniform(0.,360.))
    r, lean = h*rng.uniform(.42,.54), rng.uniform(.02,.14)*h
    fork = (lean*.5,0.,.55*h)
    f.tube((0.,0.,0.),fork,.036*h**.8,'Casca',.026*h**.8,n=6)
    for i in range(4):
        a = 1.57*i+rng.random()
        f.tube(fork,(lean+.52*r*cos(a),.52*r*sin(a),.8*h),.02*h**.8,'Casca',.009*h**.8,n=4)
    crown = f.child(lean,0.,0.,name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.72*sqrt((i+.2)/count)
        s = r*rng.uniform(.4,.52)
        crown.spray(q*cos(a),q*sin(a),h*(.9-.06*(q/r)**2)+rng.uniform(-.02,.02)*h,s,s,s*.42,'Pinheiro %d'%rng.choice(tones),rng,n=6)
    crown.finish_crown(first)


def arvore(x, d, z, h, rng, family='Plátano', name='Crown clusters • Setúbal', count=5):
    """A round, open crown on a short trunk."""
    f = Frame('Troncos',x,d,z-.04,rng.uniform(0.,360.))
    f.tube((0.,0.,0.),(.04*h,0.,.55*h),.036*h,'Casca',.024*h,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), .27*h*sqrt((i+.2)/count)
        s = h*rng.uniform(.2,.27)*(6./count)**.3
        crown.spray(q*cos(a),q*sin(a),h*(.48+.36*(i+.5)/count),s,s,.85*s,'%s %d'%(family,rng.choice((1,2,3,4))),rng,n=6)
    crown.finish_crown(first)


def palmeira(x, d, z, h, rng, name='Crown clusters • palmeiras', fronds=19):
    """A date palm of the avenue: a tall trunk under a round head of arching fronds."""
    f = Frame('Troncos',x,d,z-.03,rng.uniform(0.,360.))
    f.tube((0.,0.,0.),(0.,0.,.76*h),.032*h**.7,'Casca',.026*h**.7,n=7)
    g = f.child(0.,0.,.76*h,name=name)
    first = len(g.parts.faces)
    for i in range(fronds):
        a, lift = 2.39996*i, .8-1.25*(i/fronds)
        r, mat = .36*h*rng.uniform(.85,1.1), 'Palma %d'%rng.choice((1,2,3,3,4))
        spine = [(r*t*cos(a)*cos(lift*.7),r*t*sin(a)*cos(lift*.7),r*(t*sin(lift)+.2*t-.75*t*t)) for t in (0.,.3,.6,.85,1.)]
        for k,(p,q) in enumerate(zip(spine,spine[1:])):
            u, v = (.04,.075,.066,.04,.006)[k]*h, (.04,.075,.066,.04,.006)[k+1]*h
            s, c = -sin(a), cos(a)
            for m in (-1,1):
                quad = [p,q,(q[0]+m*s*v,q[1]+m*c*v,q[2]-.45*v),(p[0]+m*s*u,p[1]+m*c*u,p[2]-.45*u)]
                g.face(quad if m < 0 else quad[::-1],mat)
    g.finish_crown(first)


def moita(name, x, d, z, r, family, rng, tones=(1,2,2,3,4), low=.62):
    """A cushion of plants."""
    f = Frame(name,x,d,z-.12*r,rng.uniform(0.,360.))
    first = len(f.parts.faces)
    f.spray(0.,0.,.4*r,r,r*rng.uniform(.7,1.),low*r,'%s %d'%(family,rng.choice(tones)),rng,n=5)
    f.finish_crown(first)


def na_rua(x, d, gap=.16):
    """Whether a point lies on a street or beside it."""
    return any(ao_longo(line,np.array([x]),np.array([d]))[0][0] < half+gap for line,half in ruas)


def encosta(rng):
    """Pines and scrub on the hill, thinner towards the walls so that the star stays free."""
    fx, fd = forte_at
    placed = []
    def clear(x, d, r):
        return fundo(x,d) > .5 and not na_rua(x,d,.1+.6*r) and all(hypot(x-a,d-b) > .62*(r+c) for a,b,c in placed) and not any(hypot(x-a,d-b) < .9*c for a,b,c in areais[:1])
    n = 0
    for _ in range(2600):
        x, d = rng.uniform(-10.,13.4), rng.uniform(-6.,17.)
        q = hypot(x-fx,d-fd)
        wood = float(bd._noise(np.array([.42*x+3.]),np.array([.42*d]),61)[0])
        tall = 1.2*min(1.,.62+.12*(q-7.))
        if q < 8.1 or q > 15.5 or wood < -.05 or d > 13.5 and abs(x-fx) < 6. or (x > 9.4 and d < -1.):
            continue
        h = tall*rng.uniform(.8,1.2)
        if not clear(x,d,.42*h):
            continue
        placed.append((x,d,.42*h))
        pinheiro(x,d,chao(x,d),h,rng,count=5 if h < 1. else 6)
        n += 1
        if n >= 96:
            break
    n = 0
    for _ in range(2400):
        x, d = rng.uniform(-10.,13.4), rng.uniform(-6.2,14.)
        q, r = hypot(x-fx,d-fd), rng.uniform(.12,.32)
        if q < 7.5 or q > 15.5 or d > 11. and abs(x-fx) < 7. or not clear(x,d,.5*r) or (x > 9.4 and d < -1.) or fundo(x,d) < .9:
            continue
        placed.append((x,d,.5*r))
        moita('Macchia canopy • Encosta',x,d,chao(x,d),r,'Mato',rng)
        n += 1
        if n >= 230:
            break
    f, n = Frame('Afloramentos'), 0
    for _ in range(3000):                          # rocks that break through the slope
        x, d = rng.uniform(-9.6,11.), rng.uniform(-5.6,12.)
        q, r = hypot(x-fx,d-fd), rng.uniform(.16,.42)
        drop = hypot(chao(x+.3,d)-chao(x-.3,d),chao(x,d+.3)-chao(x,d-.3))/.6
        if q < 7.6 or q > 15. or drop < .42 or fundo(x,d) < .45 or hypot(x-areais[0][0],d-areais[0][1]) < areais[0][2]+.7 or na_rua(x,d,.1+.8*r) or any(hypot(x-a,d-b) < .7*(r+c) for a,b,c in placed):
            continue
        placed.append((x,d,.8*r))
        g = f.child(x,d,chao(x,d)+.02*r,rng.uniform(-25.,25.))
        g.lump(0.,0.,0.,r*1.25,r*.8,r*rng.uniform(.5,.8),rng.choice(('Rocha clara','Rocha clara','Rocha escura')),rng,n=9,bands=5)
        n += 1
        if n >= 90:
            break
    # Capers and other plants in the joints of the walls.
    for i in (9,10,11,0,1,1,2,3):
        a, b = estrela[i], estrela[(i+1)%len(estrela)]
        long = hypot(b[0]-a[0],b[1]-a[1])
        for _ in range(2):
            t, h = rng.uniform(.08,.92), rng.uniform(.15,.8)
            x, d = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
            low = chao(x+.5*(b[1]-a[1])/long,d-.5*(b[0]-a[0])/long)
            r = rng.uniform(.06,.11)
            out = .3*(1.-h)-.1*r
            f = Frame('Macchia canopy • Muralha',x+out*(b[1]-a[1])/long,d-out*(b[0]-a[0])/long,low+h*(topo(d)-low))
            first = len(f.parts.faces)
            f.spray(0.,0.,0.,r,r,.8*r,'Mato %d'%rng.choice((3,4,5)),rng,n=5)
            f.finish_crown(first)
    # White stones along the outer edge of the road, and two cars.
    f = Frame('Marcos da estrada')
    for line,side,step in ((subida,-.42,4),(marginal,.48,4)):
        for i in range(6,len(line)-3,step):
            x, d = beside(line[i],side)
            if line is marginal and d > 19.:
                break
            f.child(x,d,chao(x,d),degrees(line[i][2])).box(0.,0.,.06,.07,.05,.24,'Cal')
    for line,k,side,turn,paint in ((subida,.72,-.16,0.,'Encarnado'),(marginal,.3,.17,180.,'Azul claro')):
        p = line[int(k*(len(line)-1))]
        x, d = beside(p,side)
        carro(f.child(x,d,chao(x,d)+.02,degrees(p[2])+turn),.68,paint)


# --- Boats -----------------------------------------------------------------------------------

def casco(f, l, b, secs, bands, *, fundo_=.66, conves='Convés', borda='Branco', dentro_='Branco', rake=.09, keel=.06, gume=.035, fim=1.):
    """A hull along x with its bow towards +x. secs: (place, share of the half beam, height of the rail) in hull lengths, bands: (share of the height, paint) upwards.
    Returns the point of the skin at (place, share of the height, side)."""
    us, ks, hs = zip(*secs)
    def skin(u, q, s, out=0.):
        k, h = float(np.interp(u,us,ks)), float(np.interp(u,us,hs))
        low = .9-.55*max(0.,(u-.02)/.48)**1.2
        w = k*(low+(1.-low)*max(0.,q)**.85) if q >= 0. else .55*k*low
        return (u-rake*max(0.,(u-.15)/.35)*(1.-max(0.,q)))*l, s*max(.004*l,.5*b*w+out), h*l*q if q >= 0. else -keel*l
    cuts, tones = [-1.,0.]+[q for q,_ in bands], [bands[0][1]]+[m for _,m in bands]
    for u,v in zip(us,us[1:]):
        for s in (-1,1):
            def side(points, mat):
                f.face(points if s < 0 else points[::-1],mat)
            for q0,q1,m in zip(cuts,cuts[1:],tones):
                side([skin(u,q0,s),skin(v,q0,s),skin(v,q1,s),skin(u,q1,s)],m)
            side([skin(u,1.,s,.012*l),skin(v,1.,s,.012*l),skin(v,1.,s,-gume),skin(u,1.,s,-gume)],borda)
            a, b_ = skin(u,1.,s,-gume), skin(v,1.,s,-gume)
            z0, z1 = float(np.interp(u,us,hs))*l*fundo_, float(np.interp(v,us,hs))*l*fundo_
            side([(b_[0],b_[1],z1),(a[0],a[1],z0),a,b_],dentro_)
        a, c = skin(u,1.,-1,-gume), skin(v,1.,-1,-gume)
        z0, z1 = float(np.interp(u,us,hs))*l*fundo_, float(np.interp(v,us,hs))*l*fundo_
        f.face([(a[0],a[1],z0),(c[0],c[1],z1),(c[0],-c[1],z1),(a[0],-a[1],z0)],conves)
    # The stern, and a rubbing strake.
    u = us[0]
    f.face([skin(u,q,-1) for q in cuts]+[skin(u,q,1) for q in reversed(cuts)],bands[-1][1])
    a = skin(u,1.,-1,-gume)
    z0 = hs[0]*l*fundo_
    f.face([(a[0]+gume,-a[1],z0),(a[0]+gume,a[1],z0),(a[0]+gume,a[1],a[2]),(a[0]+gume,-a[1],a[2])][::-1],dentro_)
    f.face([(a[0]-.01,a[1]-gume,a[2]+.004),(a[0]+gume,a[1]-gume,a[2]+.004),(a[0]+gume,-a[1]+gume,a[2]+.004),(a[0]-.01,-a[1]+gume,a[2]+.004)],borda)
    for s in (-1,1):
        f.line([skin(v,.62,s,.004*l) for v in us[:-1]],.009*l,borda,n=4)
    return skin


def casota(f, x, w, l, z, h, rng, *, mat='Branco', faixa='Azul', warm=True, janelas=3):
    """A wheelhouse with raked windows in front, bow towards +x. x is its middle, w across, l along."""
    a, b, c = l*.5, w*.5, .06*l
    low = [(x-a,-b,z),(x+a,-b,z),(x+a,b,z),(x-a,b,z)]
    top = [(x-a,-.94*b,z+h),(x+a-c,-.94*b,z+h),(x+a-c,.94*b,z+h),(x-a,.94*b,z+h)]
    loft(f,[low,top],mat)
    f.box(x-.4*c,0.,z+h+.02*l,l*1.16,w*1.12,.045*l,faixa)
    f.box(x-.4*c,0.,z+.09*h,l*1.02,w*1.02,.07*h,faixa)
    k0, k1 = .56, .88                             # the band of windows as a share of the height
    glass = lambda: vidros[rng.choice((2,3,3,4) if warm else (0,1,2))]
    for s in (-1,1):
        for i in range(janelas):
            u0, u1 = x-a+l*(i+.14)/janelas, x-a+(l-c)*(i+.86)/janelas
            y = lambda k: s*(b*(1.-.06*k)+.006)
            quad = [(u0,y(k0),z+k0*h),(u1,y(k0),z+k0*h),(u1,y(k1),z+k1*h),(u0,y(k1),z+k1*h)]
            f.face(quad if s < 0 else quad[::-1],glass())
    front = lambda k: x+a-c*k+.006
    for i in range(3):
        v0, v1 = (-1.+2.*(i+.12)/3.)*.92*b, (-1.+2.*(i+.88)/3.)*.92*b
        f.face([(front(k0),v0,z+k0*h),(front(k0),v1,z+k0*h),(front(k1),v1,z+k1*h),(front(k1),v0,z+k1*h)],glass())
    f.face([(x-a-.006,.3*b,z),(x-a-.006,-.3*b,z),(x-a-.006,-.3*b,z+.8*h),(x-a-.006,.3*b,z+.8*h)],faixa)


pesca = ((-.5,.74,.172),(-.44,.88,.162),(-.3,.98,.15),(-.1,1.,.148),(.08,.98,.156),(.2,.88,.172),(.3,.71,.194),(.39,.48,.222),(.46,.23,.252),(.515,.015,.284))


def monte_de_rede(f, x, d, z, r, h, mat, rng, boias='Amarelo'):
    """A heap of net with its floats."""
    for i in range(5):
        a, q = 2.4*i+rng.random(), .42*r*sqrt(i/5.)
        f.lump(x+q*cos(a),d+q*sin(a),z+h*rng.uniform(.28,.42),r*rng.uniform(.48,.66),r*rng.uniform(.42,.6),h*rng.uniform(.45,.6),mat,rng,n=8,bands=4)
    for i in range(9):
        a, q = rng.uniform(0.,2*pi), r*rng.uniform(.2,.75)
        f.lump(x+q*cos(a),d+q*sin(a),z+h*(1.-.55*(q/r)**2)*rng.uniform(.82,.98),.05*r+.02,.05*r+.02,.05*r+.02,boias,n=5,bands=2)


def traineira(f, l, paint, stripe, rng, *, casa_='frente', gente=1, rede='Rede verde', baixo='Obra viva', luzes=True):
    """An inshore fishing boat, painted in two colours, with a white wheelhouse, a mast, nets and boxes on deck and tyres along her side."""
    b = .36*l
    skin = casco(f,l,b,pesca,((.2,baixo),(.27,'Branco'),(.66,paint),(.74,'Branco'),(1.,stripe)),borda='Branco' if stripe != 'Branco' else paint)
    z = .1*l
    x = .07*l if casa_ == 'frente' else -.2*l
    casota(f,x,.21*l,.25*l,z,.215*l,rng,faixa=paint)
    top = z+.215*l+.045*l
    # Mast with its cross-tree, stays, lamps and a derrick.
    m = x-.09*l
    f.tube((m,0.,z),(m,0.,.78*l),.014*l,'Amarelo' if paint != 'Amarelo' else 'Branco',.009*l,n=6)
    f.tube((m,-.1*l,.62*l),(m,.1*l,.62*l),.007*l,'Branco',n=4)
    f.lump(m,0.,.79*l,.015*l,.015*l,.018*l,'Luz branca',n=6,bands=3)
    for s in (-1,1):
        f.lump(m,s*.1*l,.605*l,.012*l,.012*l,.012*l,'Lanterna',n=5,bands=2)
        f.tube((m,0.,.7*l),(x-.02*l,s*.17*l,.15*l),.0035*l,'Cinza escuro',n=3)
    f.tube((m,0.,.72*l),(.49*l,0.,.275*l),.0035*l,'Cinza escuro',n=3)
    far = -.42*l if casa_ == 'frente' else .3*l
    f.tube((m,0.,.32*l),(far,0.,.5*l),.011*l,'Branco',.008*l,n=5)
    f.tube((m,0.,.7*l),(far,0.,.5*l),.003*l,'Cinza escuro',n=3)
    f.tube((far,0.,.5*l),(far,0.,.24*l),.003*l,'Cinza escuro',n=3)
    # On the roof: a raft, the radar and a lifebuoy at the side.
    f.tube((x-.06*l,-.045*l,top+.02*l),(x-.06*l,.045*l,top+.02*l),.025*l,'Laranja',n=8)
    f.tube((x+.05*l,0.,top),(x+.05*l,0.,top+.05*l),.007*l,'Branco',n=4)
    f.tube((x+.05*l,-.035*l,top+.055*l),(x+.05*l,.035*l,top+.055*l),.01*l,'Branco',n=5)
    # Work deck: winch, net, boxes.
    if casa_ == 'frente':
        f.tube((-.13*l,-.08*l,z+.05*l),(-.13*l,.08*l,z+.05*l),.04*l,'Ferrugem',n=9)
        monte_de_rede(f,-.35*l,0.,z,.115*l,.12*l,rede,rng)
        for s in (-1,1):                          # the arch at the stern
            f.tube((-.47*l,s*.12*l,z),(-.47*l,s*.09*l,.39*l),.012*l,stripe,n=5)
        f.tube((-.47*l,-.1*l,.385*l),(-.47*l,.1*l,.385*l),.012*l,stripe,n=5)
        caixas = ((-.215,.11),(-.215,-.11),(-.285,.11),(.28,.03),(.28,-.06))
    else:
        monte_de_rede(f,.2*l,0.,z+.02*l,.11*l,.1*l,rede,rng)
        f.tube((.06*l,-.07*l,z+.05*l),(.06*l,.07*l,z+.05*l),.036*l,'Ferrugem',n=9)
        caixas = ((-.4,.06),(-.4,-.05),(-.02,.11),(-.02,-.11),(.3,0.))
    for u,v in caixas:
        k = rng.choice(('Azul claro','Amarelo','Laranja','Branco'))
        for j in range(rng.choice((1,2,2,3))):
            f.box(u*l,v*l,z+.02*l+.034*l*j+.01*l,.062*l,.044*l,.03*l,k)
    for s in (-1,1):                              # tyres
        for u in (-.34,-.14,.06,.24):
            p = skin(u,.6,s,.012*l)
            for i in range(8):
                a, c = 2*pi*i/8, 2*pi*(i+1)/8
                f.tube((p[0]+.03*l*cos(a),p[1],p[2]+.03*l*sin(a)),(p[0]+.03*l*cos(c),p[1],p[2]+.03*l*sin(c)),.0105*l,'Borracha',n=4)
    for i in range(gente):
        u, v, a = ((-.26,.0,20.),(.3,-.02,200.),(-.2,.06,130.))[i]
        pessoa(f.child(u*l,v*l,z+(.03*l if i == 1 else 0.),a),rng,.155*l,cloth=rng.choice(('Amarelo','Laranja','Azul escuro','Encarnado')))
    if luzes:
        f.lump(.3*l,-.0*l,z+.05*l,.012*l,.012*l,.016*l,'Lanterna',n=5,bands=2)
    return skin


def bote(f, l, paint, stripe, rng, *, crew=0, remos=False, motor=False, baixo='Obra viva'):
    """An open boat with its thwarts."""
    casco(f,l,.36*l,((-.5,.6,.13),(-.38,.84,.12),(-.12,1.,.112),(.14,.94,.118),(.3,.7,.14),(.42,.36,.17),(.5,.03,.2)),((.2,baixo),(.72,paint),(1.,stripe)),fundo_=.42,conves='Tábua',borda=stripe,dentro_='Branco',gume=.028*l)
    for u in (-.26,.02,.26):
        f.box(u*l,0.,.086*l,.055*l,.27*l,.012*l,'Tábua')
    if motor:
        f.box(-.53*l,0.,.13*l,.06*l,.06*l,.15*l,'Cinza escuro')
    if remos:
        for s in (-1,1):
            f.tube((-.06*l,s*.05*l,.15*l),(.02*l,s*.5*l,.03*l),.009*l,'Tábua',n=4)
            f.box(.02*l,s*.5*l,.03*l,.03*l,.12*l,.01*l,stripe)
    for i in range(crew):
        pessoa(f.child((.02,-.27,.27)[i]*l,0.,.09*l,(90.,-90.,90.)[i]),rng,.4*l,sit=True)


def vela(f, tack, clew, peak, throat, belly, tones, strips=9, n=7, foot=.1, side=(0.,-1.,0.), reefs=(), rope='Cabo', r=.02):
    """A sail between four corners, sewn from cloths that run along the leech. The wind fills it to one side."""
    a, b, c, e = (np.array(p,float) for p in (tack,clew,peak,throat))
    side = np.array(side)
    def at(p, q, out=0.):
        base = (a+(b-a)*p)*(1.-q)+(e+(c-e)*p)*q
        full = sin(pi*min(1.,p*.92+.04))**.85*(1.-.5*q**2.2)*(.6+.4*sin(pi*min(1.,q+.25)))
        return (base+side*(belly*full+out)+np.array((0.,0.,foot*sin(pi*p)*(1.-q)**3))).tolist()
    def out(points):
        m = (np.array(points[1])-np.array(points[0])), (np.array(points[2])-np.array(points[0]))
        return points if np.dot(np.cross(*m),side) > 0 else points[::-1]
    for i in range(strips):
        for j in range(n):
            quad = [tuple(at(p,q)) for p,q in ((i/strips,j/n),((i+1)/strips,j/n),((i+1)/strips,(j+1)/n),(i/strips,(j+1)/n))]
            f.face(out(quad[:3] if j == n-1 and np.allclose(c,e) else quad),tones[i*7%len(tones)])
    f.line([tuple(at(k/12,0.)) for k in range(13)]+[tuple(at(1.,k/8)) for k in range(1,9)],r,rope,n=4)
    f.line([tuple(at(0.,k/6)) for k in range(7)],r,rope,n=4)
    for q in reefs:
        for i in range(2*strips):
            p = (i+.5)/(2.*strips)
            f.tube(tuple(at(p,q,r)),tuple(at(p+.002,q-.045,2.*r)),.5*r,rope,n=3)
    return at


def galeao(rng):
    """A salt boat of the Sado under way with her gaff sail: a broad hull in painted bands, a high pointed bow and a white load of salt."""
    x, d, turn, l, _ = rota[0]
    f = Frame('Galeão do sal',x,d,mar(d)-.02,turn)
    secs = ((-.5,.5,.2),(-.46,.72,.188),(-.36,.92,.17),(-.18,1.,.152),(.02,1.,.15),(.16,.95,.16),(.27,.82,.18),(.36,.62,.21),(.43,.4,.245),(.485,.17,.285),(.52,.015,.325))
    skin = casco(f,l,.33*l,secs,((.16,'Obra viva'),(.22,'Branco'),(.46,'Verde'),(.52,'Amarelo'),(.76,'Azul'),(.83,'Branco'),(1.,'Encarnado')),fundo_=.7,borda='Amarelo',rake=.12,keel=.05,gume=.05)
    # The stem stands high above the rail. Painted flowers and an eye on either bow.
    tip = skin(.52,1.,1)
    f.line([(tip[0]-.12*l,0.,-.03*l),(tip[0]-.05*l,0.,.15*l),(tip[0],0.,.325*l),(tip[0]+.022*l,0.,.41*l)],.017*l,'Encarnado',n=6)
    f.lump(tip[0]+.024*l,0.,.42*l,.022*l,.022*l,.026*l,'Amarelo',n=7,bands=4)
    for s in (-1,1):
        for u,q,r,mat in ((.4,.66,.026,'Branco'),(.33,.64,.021,'Amarelo'),(.265,.64,.021,'Encarnado'),(.2,.64,.018,'Branco')):
            p = skin(u,q,s,.006*l)
            for i in range(6):
                a = pi*i/3
                f.lump(p[0]+.62*r*l*cos(a),p[1],p[2]+.62*r*l*sin(a),.42*r*l,.006*l,.42*r*l,mat,n=6,bands=2)
            f.lump(p[0],p[1]+s*.004*l,p[2],.36*r*l,.008*l,.36*r*l,'Amarelo' if mat != 'Amarelo' else 'Encarnado',n=6,bands=2)
    z = .108*l
    # Salt in the open hold, between coamings.
    for s in (-1,1):
        f.box(-.03*l,s*.125*l,z+.02*l,.33*l,.018*l,.045*l,'Azul')
    for u in (-.195,.135):
        f.box(u*l,0.,z+.022*l,.02*l,.27*l,.046*l,'Azul')
    for x,r,h in ((-.105,.105,.115),(.04,.09,.095)):
        n = 18
        rings = [(1.,-.02),(.97,.03),(.78,.3),(.52,.62),(.28,.88),(.1,.985)]
        pele(f,[((x+r*k*(1.+.05*sin(3.*i+7.*k))*cos(2*pi*i/n))*l,1.12*r*k*l*(1.+.04*cos(2.*i+5.*k))*sin(2*pi*i/n),z+h*v*l) for k,v in rings for i in range(n)]+[(x*l,0.,z+h*l)],
             [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(rings)-1) for i in range(n)]+[(n*len(rings)-n+i,n*len(rings)-n+(i+1)%n,n*len(rings)) for i in range(n)],['Sal']*(n*len(rings)))
    casota(f,-.315*l,.2*l,.17*l,z,.105*l,rng,mat='Branco',faixa='Verde',janelas=2)
    # Mast, boom, gaff and the brown sail to leeward.
    head = (.1*l,0.,1.1*l)
    f.tube((.17*l,0.,z),head,.017*l,'Mastro',.01*l,n=8)
    f.lump(head[0],0.,head[2]+.01*l,.014*l,.014*l,.014*l,'Encarnado',n=6,bands=3)
    v = 1. if f.d.dot(xyz(0.,1.,0.)) > 0. else -1.          # away from the viewer
    boom, peak, throat = (-.52*l,v*.17*l,.3*l), (-.36*l,v*.13*l,1.09*l), (.128*l,v*.012*l,.74*l)
    f.tube((.15*l,0.,.27*l),boom,.011*l,'Mastro',.008*l,n=6)
    f.tube((.125*l,0.,.75*l),(peak[0]-.03*l,peak[1]+v*.01*l,peak[2]+.02*l),.01*l,'Mastro',.006*l,n=6)
    vela(f,(.14*l,v*.01*l,.29*l),(boom[0]+.03*l,boom[1],.315*l),peak,throat,.075*l,('Vela tinta','Vela tinta 2','Vela tinta 3'),9,8,.03*l,side=(0.,v,0.),reefs=(.2,.34),r=.0045*l)
    vela(f,(.53*l,0.,.35*l),(.2*l,v*.13*l,.28*l),(.112*l,v*.012*l,.98*l),(.112*l,v*.012*l,.98*l),.05*l,('Vela tinta 3','Vela tinta'),6,8,.03*l,side=(0.,v,0.),r=.004*l)
    for p in ((.53*l,0.,.37*l),(.16*l,-.15*l,.16*l),(.16*l,.15*l,.16*l),(-.49*l,0.,.21*l)):
        f.tube((.105*l,0.,1.02*l),p,.0032*l,'Sombra',n=3)
    # Rudder and tiller, and the crew.
    f.box(-.53*l,0.,.06*l,.05*l,.02*l,.2*l,'Encarnado')
    f.tube((-.53*l,0.,.2*l),(-.41*l,0.,.24*l),.007*l,'Mastro',n=4)
    pessoa(f.child(-.43*l,.03*l,z+.02*l,100.),rng,.125*l,cloth='Branco',hat='Encarnado')
    pessoa(f.child(.25*l,-.03*l,z+.02*l,190.),rng,.125*l,cloth='Azul')
    pessoa(f.child(-.2*l,-.1*l,z+.02*l,160.),rng,.12*l,cloth='Encarnado')
    f.lump(-.49*l,0.,.24*l,.012*l,.012*l,.016*l,'Lanterna',n=6,bands=3)


def veleiro(rng):
    """A white sloop on her way in."""
    x, d, turn, l, _ = rota[5]
    f = Frame('Veleiro',x,d,mar(d)-.02,turn)
    secs = ((-.5,.55,.118),(-.4,.74,.112),(-.2,.96,.106),(0.,1.,.106),(.18,.86,.112),(.32,.56,.122),(.43,.25,.133),(.5,.015,.144))
    casco(f,l,.29*l,secs,((.24,'Azul escuro'),(.88,'Branco'),(1.,'Azul')),fundo_=.88,conves='Tábua',rake=.1,gume=.03)
    ring = lambda k,z: [((u-.02*(1.-k))*l,v*k*l,z*l) for u,v in ((-.12,-.082),(.17,-.075),(.24,-.03),(.24,.03),(.17,.075),(-.12,.082))]
    loft(f,[ring(1.,.09),ring(.86,.148)],'Branco')
    for s in (-1,1):
        for u in (-.07,.0,.07):
            quad = [((u+i*.024)*l,s*(.0765-.0035*j)*l,(.12+.011*j)*l) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
            f.face(quad if s < 0 else quad[::-1],'Vidro escuro')
    v = 1. if f.d.dot(xyz(0.,1.,0.)) > 0. else -1.
    f.tube((.06*l,0.,.1*l),(.06*l,0.,1.3*l),.011*l,'Branco',.007*l,n=7)
    f.tube((.05*l,0.,.205*l),(-.42*l,v*.09*l,.2*l),.009*l,'Branco',n=6)
    vela(f,(.05*l,0.,.22*l),(-.4*l,v*.09*l,.215*l),(.055*l,0.,1.27*l),(.055*l,0.,1.27*l),.05*l,('Vela crua','Vela crua','Vela crua 2'),7,9,.01*l,side=(0.,v,0.),rope='Azul',r=.003*l)
    vela(f,(.46*l,0.,.165*l),(.08*l,v*.1*l,.185*l),(.07*l,0.,1.12*l),(.07*l,0.,1.12*l),.055*l,('Vela crua 2','Vela crua'),6,8,.015*l,side=(0.,v,0.),rope='Azul',r=.003*l)
    for p in ((.49*l,0.,.15*l),(-.48*l,0.,.13*l),(.04*l,-.13*l,.12*l),(.04*l,.13*l,.12*l)):
        f.tube((.06*l,0.,1.28*l),p,.0022*l,'Cinza escuro',n=3)
    f.lump(.06*l,0.,1.32*l,.01*l,.01*l,.012*l,'Luz branca',n=6,bands=3)
    for u,w,a in ((-.36,.03,100.),(-.26,-.07,200.),(-.24,.06,170.)):
        pessoa(f.child(u*l,w*l,.092*l,a),rng,.15*l,sit=True)


def ferry(rng):
    """The white car ferry to Tróia: open car deck, a gallery on either side, two decks and a wheelhouse that looks both ways."""
    x, d, turn, l, _ = rota[1]
    f = Frame('Ferry de Tróia',x,d,mar(d)-.03,turn)
    hull = [(-.5,-.09),(-.4,-.14),(-.2,-.155),(.2,-.155),(.4,-.14),(.5,-.09),(.5,.09),(.4,.14),(.2,.155),(-.2,.155),(-.4,.14),(-.5,.09)]
    ring = lambda k,z: [(u*l*(1.-.05*(k < 1.)),v*l*k,z*l) for u,v in hull]
    loft(f,[ring(.86,-.03),ring(.95,.012)],'Azul escuro',False)
    loft(f,[ring(.951,.012),ring(1.,.05)],'Branco',False)
    loft(f,[ring(1.02,.05),ring(1.02,.062)],'Azul')
    for s in (-1,1):                              # ramps
        f.shape([(s*.5*l,-.085*l,.062*l),(s*.5*l,.085*l,.062*l),(s*.6*l,.08*l,.15*l),(s*.6*l,-.08*l,.15*l)],[(0,1,2,3),(3,2,1,0)],'Cinza')
        # Side galleries with openings.
        for i in range(9):
            f.box((-.32+.08*i)*l,s*.142*l,.108*l,.022*l,.012*l,.094*l,'Branco')
        f.box(0.,s*.142*l,.077*l,.7*l,.013*l,.03*l,'Branco')
        f.box(0.,s*.142*l,.148*l,.7*l,.013*l,.018*l,'Branco')
    for i,u in enumerate((-.3,-.2,-.1,.0,.1,.2,.3)):
        for v in (-.07,0.,.07):
            if (i*3+round(10*v))%5:
                carro(f.child(u*l,v*l,.062*l,rng.choice((0.,180.))),.075*l,rng.choice(('Encarnado','Branco','Azul','Cinza','Amarelo','Cinza escuro','Verde')))
    f.box(0.,0.,.164*l,.74*l,.31*l,.014*l,'Branco')
    f.box(0.,0.,.203*l,.5*l,.24*l,.064*l,'Branco')
    f.box(0.,0.,.242*l,.62*l,.3*l,.013*l,'Azul')
    f.box(0.,0.,.27*l,.17*l,.17*l,.05*l,'Branco')
    f.box(0.,0.,.302*l,.21*l,.21*l,.012*l,'Azul')
    for s in (-1,1):
        for i in range(11):
            panel(f.child((-.22+.044*i)*l,s*.1206*l,0.,90.-90.*-s),0.,0.,.207*l,.03*l,.03*l,vidros[rng.choice((2,3,3,4,5))])
        for i in range(4):
            panel(f.child((-.06+.04*i)*l,s*.0856*l,0.,90.+90.*s),0.,0.,.276*l,.032*l,.026*l,vidros[3])
            panel(f.child(s*.0856*l,(-.06+.04*i)*l,0.,90.*s),0.,0.,.276*l,.032*l,.026*l,vidros[5])
        f.line([(-.31*l,s*.148*l,.278*l),(.31*l,s*.148*l,.278*l)],.003*l,'Branco',n=4)
        for i in range(13):
            f.tube(((-.31+.0517*i)*l,s*.148*l,.246*l),((-.31+.0517*i)*l,s*.148*l,.278*l),.0025*l,'Branco',n=3)
        f.tube((.16*l,s*.08*l,.25*l),(.16*l,s*.08*l,.35*l),.022*l,'Azul',.02*l,n=9)
        for u in (-.26,-.18,.24):
            pessoa(f.child(u*l,s*.12*l,.249*l,90.+90.*s+rng.uniform(-40.,40.)),rng,.042*l)
    f.tube((0.,0.,.305*l),(0.,0.,.43*l),.007*l,'Branco',.004*l,n=5)
    f.lump(0.,0.,.435*l,.008*l,.008*l,.01*l,'Luz branca',n=6,bands=3)


def carro(f, l, paint):
    """A small car along x."""
    w, z = .42*l, .1*l
    loft(f,[[(-.5*l,-.5*w,z),(.5*l,-.5*w,z),(.5*l,.5*w,z),(-.5*l,.5*w,z)],[(-.5*l,-.5*w,.26*l),(.5*l,-.5*w,.24*l),(.5*l,.5*w,.24*l),(-.5*l,.5*w,.26*l)]],paint)
    loft(f,[[(-.4*l,-.46*w,.25*l),(.2*l,-.46*w,.25*l),(.2*l,.46*w,.25*l),(-.4*l,.46*w,.25*l)],[(-.3*l,-.4*w,.37*l),(.06*l,-.4*w,.37*l),(.06*l,.4*w,.37*l),(-.3*l,.4*w,.37*l)]],'Vidro escuro',False)
    f.box(-.12*l,0.,.378*l,.38*l,.82*w,.022*l,paint)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*l,s*.4*w,z),(u*l,s*.52*w,z),.1*l,'Borracha',n=8)
    for s in (-1,1):
        f.box(.5*l,s*.33*w,.19*l,.02*l,.16*w,.05*l,'Luz branca')
        f.box(-.5*l,s*.33*w,.2*l,.02*l,.16*w,.05*l,'Luz vermelha')


def golfinho(f, l, out, tilt, arch, rng):
    """A bottlenose dolphin that rolls at the surface: the dark back, the fin and the head are clear of the water, the rest stays below."""
    n = 16
    ring = [(cos(2*pi*(i+.5)/n),sin(2*pi*(i+.5)/n)) for i in range(n)]
    ts = (0.,.04,.1,.18,.27,.37,.47,.57,.66,.74,.81,.865,.895,.915,.945,.975,1.)
    size = (.012,.018,.03,.05,.072,.092,.103,.103,.096,.084,.07,.054,.04,.027,.023,.018,.006)
    lift = (.13+.2*out)*l
    spine = [((t-.5)*.97*l,lift*(1.-(2.*t-1.05)**2*(arch-.5*tilt*(t > .5)))-.075*l+tilt*l*max(0.,t-.5)) for t in ts]
    m = len(spine)-1
    pele(f,[(x,r*l*u,z+1.12*r*l*v) for (x,z),r in zip(spine,size) for u,v in ring],[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(m) for i in range(n)],
         ['Golfinho' if i in (2,3,4,5) or i in (1,6) and j < 11 else 'Golfinho flanco' if i in (0,1,6,7) else 'Golfinho claro' for _ in range(1) for j in range(m) for i in range(n)])
    x, z = spine[6]
    # The fin, thick at its root and swept back.
    fin = [(x+.07*l,0.,z+.1*l),(x-.02*l,-.017*l,z+.103*l),(x-.12*l,0.,z+.09*l),(x-.02*l,.017*l,z+.103*l),(x-.015*l,0.,z+.165*l),(x-.07*l,-.009*l,z+.155*l),(x-.115*l,0.,z+.145*l),(x-.07*l,.009*l,z+.155*l),(x-.13*l,0.,z+.222*l)]
    pele(f,fin,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,8),(5,6,8),(6,7,8),(7,4,8)],['Golfinho']*8)
    x, z = spine[9]
    for s in (-1,1):                              # flippers and the eye
        f.shape([(x+.02*l,s*.07*l,z-.035*l),(x-.06*l,s*.074*l,z-.045*l),(x-.11*l,s*.16*l,z-.115*l)],[(0,1,2),(0,2,1)],'Golfinho')
        x1, z1 = spine[11]
        f.lump(x1+.006*l,s*.05*l,z1+.012*l,.009*l,.006*l,.009*l,'Preto',n=6,bands=3)
    x, z = spine[0]
    f.shape([(x+.05*l,0.,z+.012*l),(x-.07*l,-.13*l,z+.02*l),(x-.02*l,0.,z+.004*l),(x-.07*l,.13*l,z+.02*l)],[(0,2,1),(0,3,2),(0,1,2),(0,2,3)],'Golfinho')
    drops = f.child(name='Salpicos')
    for _ in range(18):                           # drops where the back breaks the water
        a, r = rng.uniform(0.,2*pi), rng.uniform(.8,1.25)
        k = rng.uniform(.008,.016)*l
        drops.lump(.42*l*r*cos(a),.13*l*r*sin(a),rng.uniform(0.,.075)*l,k,k,k,'Branco',n=4,bands=2)


barcos = ((-.2,-36.6,126.,5.2,'Azul','Encarnado','frente','Rede laranja'), (2.7,-34.3,124.,4.9,'Encarnado','Branco','atrás','Rede verde'), (5.5,-32.4,121.,5.4,'Verde','Amarelo','frente','Rede azul'),
          (8.7,-30.8,119.,5.,'Amarelo','Azul','atrás','Rede laranja'), (11.9,-29.2,117.,5.3,'Azul claro','Encarnado','frente','Rede verde'), (15.2,-27.6,116.,4.9,'Encarnado','Verde','frente','Rede castanha'))
docas = ((8.7,2.7,'Encarnado','Branco'), (10.3,2.9,'Azul','Amarelo'), (12.1,2.6,'Verde','Branco'), (13.8,3.,'Amarelo','Encarnado'), (15.7,2.7,'Turquesa','Branco'), (17.4,2.8,'Azul','Encarnado'))


def frota(rng):
    """Boats at the two quays, one on her way home with gulls behind her, rowing boats, dolphins and sails."""
    f = Frame('Traineiras')
    for i,(x,d,turn,l,paint,stripe,house,net) in enumerate(barcos):
        g = f.child(x,d,mar(d)-.04,turn)
        traineira(g,l,paint,stripe,rng,casa_=house,rede=net,gente=(1,2,1,0,1,1)[i])
        k = cais_sul[int(np.argmin([hypot(x-p[0],d-p[1]) for p in cais_sul]))]
        for s in (-1,1):
            a, b = g.p(-.48*l,s*.13*l,.17*l), f.p(k[0]-s*.9*cos(k[2])+.25*sin(k[2]),k[1]-s*.9*sin(k[2])-.25*cos(k[2]),.72)
            line = [a.lerp(b,t/5)-xyz(0.,0.,.5*(t/5)*(1-t/5)) for t in range(6)]
            for p,q in zip(line,line[1:]):
                f.tube(*[(v.x*C-v.y*S,v.x*S+v.y*C,v.z) for v in (p,q)],.018,'Cabo',n=3)
    for x,l,paint,stripe in docas:
        d = -11.1-.5*l+(-.55 if x > 15. else 0.)-(1. if x > 17. else 0.)
        traineira(f.child(x,d,-.03,90.+rng.uniform(-4.,4.)),l,paint,stripe,rng,casa_=rng.choice(('frente','atrás')),rede=rng.choice(('Rede verde','Rede laranja','Rede azul')),gente=rng.choice((0,1)),luzes=False)
    x, d, turn, l, _ = rota[2]
    traineira(f.child(x,d,mar(d)-.04,turn),l,'Laranja','Azul',rng,rede='Rede azul',gente=2)
    galeao(rng)
    veleiro(rng)
    ferry(rng)
    for k in (3,4):
        x, d, turn, l, _ = rota[k]
        bd.put(bd.ship(l,'sail'),'Vela no rio',x,d,mar(d)-.02,radians(turn))
    f = Frame('Botes')
    bote(f.child(-7.6,-41.,0.,32.),2.5,'Azul claro','Branco',rng,crew=2,remos=True)
    bote(f.child(6.6,-15.2,0.,160.),1.7,'Encarnado','Amarelo',rng,crew=1,remos=True)
    bote(f.child(-15.4,-34.,0.,205.),2.3,'Verde','Branco',rng,crew=2,motor=True)
    for x,d,a,paint,stripe in ((-3.2,-3.,70.,'Azul','Amarelo'),(-2.1,-3.3,82.,'Encarnado','Branco'),(-1.,-3.6,64.,'Verde','Encarnado')):
        bote(f.child(x,d,chao(x,d)-.02,a),1.05,paint,stripe,rng)
    f = Frame('Golfinhos')
    for x,d,turn,l,out,tilt,arch in golfinhos:
        golfinho(f.child(x,d,mar(d),turn),l,out,tilt,arch,rng)
    f = Frame('Boias')
    for x,d,mat,top in ((-9.6,-13.,'Encarnado','Luz vermelha'),(-7.9,-27.4,'Verde','Luz verde')):
        lathe(f,[(-.1,.3),(.12,.33),(.22,.3)],mat,12,x=x,d=d)
        lathe(f,[(.22,.16),(.82,.07)],mat,8,x=x,d=d)
        f.lump(x,d,.9,.07,.07,.09,top,n=8,bands=4)
    for x,d in ((-9.4,-36.),(-8.2,-45.5),(.4,-26.),(-10.4,-30.)):          # marks of the pots
        f.lump(x,d,.04,.1,.1,.09,rng.choice(('Laranja','Amarelo')),n=8,bands=4)
        f.tube((x,d,.08),(x,d,.5),.012,'Madeira',n=4)
        f.face([(x,d,.36),(x+.18,d,.4),(x+.18,d,.52),(x,d,.5)],'Encarnado')
    f = Frame('Gaivotas')
    for x,d,z in ((2.,-21.4,1.9),(1.3,-22.6,2.5),(2.5,-20.4,2.8),(.6,-21.,2.1),(1.7,-23.4,1.5),(4.4,-37.4,3.4),(5.6,-36.6,3.9),(3.4,-38.6,3.7),(-6.8,-25.6,1.9),(-8.4,-29.,2.6),(10.4,-33.4,3.6),(-2.6,-41.5,2.4),(-11.,-6.,3.),(7.2,-14.,2.8),(-6.4,-14.,5.2),(-7.6,-15.4,6.1),(-1.2,-8.6,3.6),(-14.6,-24.,2.2),(-9.8,-32.,2.6)):
        gaivota(f.child(x,d,z,rng.uniform(140.,240.)),.72 if d < -25. else .56,rng.uniform(-.14,.14))


# --- The two quays ---------------------------------------------------------------------------

def muro(name, line, top=nivel, low=-.8, fender=1.6):
    """A quay wall along a sampled line with the water on its left, a pale coping and rubber fenders."""
    f = Frame(name)
    for p,q in zip(line,line[1:]):
        a, b, c, e = beside(p,0.), beside(q,0.), beside(p,-.42), beside(q,-.42)
        g, h = beside(p,.05), beside(q,.05)
        z = top+.035
        f.face([(*b,low),(*a,low),(*a,.02),(*b,.02)],'Cais molhado')
        f.face([(*b,.02),(*a,.02),(*a,top-.12),(*b,top-.12)],'Cais')
        f.face([(*h,top-.12),(*g,top-.12),(*g,z),(*h,z)],'Lancil')
        f.face([(*g,z),(*c,z),(*e,z),(*h,z)],'Lancil')
        f.face([(*c,z),(*c,top-.1),(*e,top-.1),(*e,z)],'Lancil')
    step = max(1,round(fender/.25))
    for i in range(step//2,len(line)-1,step):
        x, d = beside(line[i],.09)
        f.tube((x,d,-.12),(x,d,top-.16),.055,'Borracha',n=6)
    return f


def cabeco(f, x, d, z=nivel+.03, k=1.):
    """A cast-iron bollard."""
    lathe(f,[(z,.13*k),(z+.05*k,.09*k),(z+.2*k,.07*k),(z+.25*k,.13*k),(z+.31*k,.12*k),(z+.34*k,.05*k)],'Ferro',9,x=x,d=d)


def chao_do_molhe():
    """The paving of the near quay from its edge down past the lower corner of the picture."""
    edge = cais_sul
    points, rows = [], (.4,1.,2.,3.5,6.,10.,16.,26.)
    for p in edge:
        # Rows run towards the viewer and to the right, so that they never cross.
        t = (p[0]+6.4)/40.4
        far = (4.+70.*t,-80.)
        x0, d0 = beside(p,-.4)
        n = hypot(far[0]-x0,far[1]-d0)
        for r in (*[(r-.4)/n if (r-.4) < n else 1. for r in rows[:-1]],1.):
            points.append(xyz(x0+(far[0]-x0)*r,d0+(far[1]-d0)*r,nivel))
    n = len(rows)
    mesh('Open forum',points,[(i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j) for i in range(len(edge)-1) for j in range(n-1)],'Lajedo')


def candeeiro(f, h=2.6, watts=0., braco=True):
    f.tube((0.,0.,0.),(0.,0.,.12*h),.028*h,'Ferro',.02*h,n=8)
    f.tube((0.,0.,.12*h),(0.,0.,h),.014*h,'Ferro',.009*h,n=6)
    for s in (-1,1) if braco else (1,):
        x = s*.2*h if braco else 0.
        if braco:
            f.line([(0.,0.,.93*h),(.5*x,0.,1.02*h),(x,0.,.99*h)],.007*h,'Ferro',n=4)
        lathe(f,[(.85*h,.024*h),(.95*h,.045*h)],'Lanterna',6,x=x)
        lathe(f,[(.95*h,.06*h),(.99*h,.012*h)],'Ferro',6,x=x)
    if watts:
        luz(f,'Candeeiro do cais',(0.,-.12*h,.84*h),watts,.12,'ffc27c')


def covo(f, l=.42, mat='Rede verde'):
    """A trap for crabs and octopus: a frame of rods round a dark net."""
    w, h = .72*l, .5*l
    f.box(0.,0.,.5*h+.01,.94*l,.92*w,.92*h,mat)
    for i in (-1,1):
        for j in (-1,1):
            f.tube((i*.5*l,j*.5*w,0.),(i*.5*l,j*.5*w,h),.014,'Ferrugem',n=4)
            f.tube((-.5*l,j*.5*w,(.5+.5*i)*h),(.5*l,j*.5*w,(.5+.5*i)*h),.013,'Ferrugem',n=4)
            f.tube((i*.5*l,-.5*w,(.5+.5*j)*h),(i*.5*l,.5*w,(.5+.5*j)*h),.013,'Ferrugem',n=4)
    f.tube((0.,-.02*l,.86*h),(0.,-.02*l,1.06*h),.11*l,'Branco',.08*l,n=8)


def pilha_de_covos(f, n, m, k, rng):
    for z in range(k):
        for i in range(n-(1 if z == k-1 and n > 2 else 0)):
            for j in range(m):
                covo(f.child((i-.5*(n-1))*.47+.1*(z%2),(j-.5*(m-1))*.35,.235*z,rng.uniform(-5.,5.)),mat=('Rede verde','Rede azul','Rede castanha')[(i+z)%3])


def alcatruzes(f, n, m, k):
    """Clay pots for octopus, stacked on their sides."""
    for z in range(k):
        for i in range(n-z):
            for j in range(m):
                x, d, h = (i-.5*(n-1-z))*.25, (j-.5*(m-1))*.4, .12+.215*z
                rings = [(-.17,.07),(-.1,.115),(.04,.12),(.12,.085),(.17,.1)]
                pts = [[(x+r*cos(2*pi*q/9),d-u,h+r*sin(2*pi*q/9)) for q in range(9)] for u,r in rings]
                loft(f,pts,'Barro')
                f.face([(x+.075*cos(2*pi*q/9),d-.171,h+.075*sin(2*pi*q/9)) for q in range(9)],'Sombra')


def rede_estendida(f, w, l, mat, rng, boias='Amarelo'):
    """A net laid out on the ground in folds, with its line of floats."""
    n, m = 18, 9
    a = rng.uniform(0.,6.)
    def at(i, j):
        u, v = i/n, j/m
        rim = min(1.,6.*min(u,1.-u),5.*min(v,1.-v))
        return ((u-.5)*w+.06*sin(9.*v+a),(v-.5)*l*(1.+.18*sin(5.*u+a)),.025+rim*(.05+.05*sin(11.*u+3.*sin(7.*v+a))+.03*cos(13.*v+5.*u)))
    f.shape([at(i,j) for i in range(n+1) for j in range(m+1)],[(i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1) for i in range(n) for j in range(m)],mat)
    for i in range(n+1):
        x, d, _ = at(i,m)
        f.lump(x,d+.05,.07,.055,.045,.045,boias,n=7,bands=4)


def caixote(f, x, d, z, turn, cheio=None, k=1.):
    """A fish box, with sardines on ice."""
    g = f.child(x,d,z,turn)
    w, l, h, t = .5*k, .33*k, .13*k, .02*k
    mat = cheio or 'Azul claro'
    g.box(0.,0.,.016*k,w-.02*k,l-.02*k,.02*k,mat)
    for s in (-1,1):
        g.box(0.,s*(.5*l-.5*t),.5*h+.01,w,t,h,mat)
        g.box(s*(.5*w-.5*t),0.,.5*h+.012,t,l-2.05*t,h-.004,mat)
    g.box(0.,0.,.075*k,w-2.2*t,l-2.2*t,.05*k,'Sal')
    for i in range(6):
        g.lump((-.18+.07*i)*k,.01*k*(-1)**i,.108*k,.022*k,.115*k,.016*k,'Inox' if i%2 else 'Azul pálido',n=5,bands=3)


def remendar(f, rng, mat, n=3):
    """Men on low stools who mend a net between them. The part they work on lies over their knees."""
    rede_estendida(f,3.1,1.35,mat,rng)
    for i in range(n):
        x = (i-.5*(n-1))*1.04
        g = f.child(x,.92+.05*(i%2),0.,rng.uniform(-18.,18.))
        g.box(0.,.03,.155,.28,.26,.05,'Tábua')
        for u in (-1,1):
            for v in (-1,1):
                g.tube((u*.11,.03+v*.1,0.),(u*.09,.03+v*.08,.14),.017,'Tábua',n=4)
        pessoa(g,rng,.8,sit=True,hat=('Azul escuro','Palha','Encarnado')[i%3],cloth=('Azul','Branco','Amarelo')[i%3])
        rows = ((-.1,.225,.13),(-.22,.24,.16),(-.31,.15,.19),(-.42,.09,.24),(-.6,.06,.3))
        m = 6
        pele(g,[((c/m*2.-1.)*w,v+.02*sin(3.*c+i),z+.018*sin(2.3*c+4.*v)) for v,z,w in rows for c in range(m+1)],[((m+1)*r+c+1,(m+1)*r+c,(m+1)*(r+1)+c,(m+1)*(r+1)+c+1) for r in range(len(rows)-1) for c in range(m)],[mat]*(m*(len(rows)-1)))


def estendal(f, w, mat, rng, h=1.5, boias='Amarelo'):
    """A net hung over a rail to dry. It sags between the trestles."""
    n = max(2,round(w/1.6))
    for i in range(n+1):
        x = (i/n-.5)*w
        for s in (-1,1):
            f.tube((x,s*.36,0.),(x,-s*.03,h+.06),.035,'Madeira',.03,n=5)
    f.tube((-.5*w-.2,0.,h),(.5*w+.2,0.,h),.03,'Madeira',n=6)
    m, p = 14*n, rng.uniform(0.,6.)
    rows = (-1.,-.82,-.6,-.35,-.12,.12,.35,.6,.8)
    def at(c, v):
        x = (c/m-.5)*(w+.1)
        low = h*(.16+.42*abs(cos(pi*n*c/m))**1.6+.05*sin(1.3*c+p))
        fold = .075*sin(1.45*c+p)*abs(v)+.03*sin(3.1*c)*abs(v)
        return x, (.07+.2*abs(v)**.7)*(1. if v > 0. else -1.)+fold, h+.05-(h-low*(1. if v < 0. else 1.25))*max(0.,abs(v)-.08)/.92
    k = len(rows)
    pele(f,[at(c,v) for v in rows for c in range(m+1)],[((m+1)*r+c,(m+1)*r+c+1,(m+1)*(r+1)+c+1,(m+1)*(r+1)+c) for r in range(k-1) for c in range(m)],[mat]*(m*(k-1)))
    for c in range(0,m+1,2):
        x, d, z = at(c,-1.)
        f.lump(x,d-.02,z,.055,.045,.045,boias,n=6,bands=3)


def corda(f, r, mat='Cabo', turns=4):
    """A coil of rope."""
    for k in range(turns):
        q = r*(1.-.05*(k%2))
        f.line([(q*cos(2*pi*i/14),q*sin(2*pi*i/14),.035+.06*k) for i in range(15)],.034,mat,n=5)


def gato(f, mat, sit=True):
    """A quay cat that hopes for a sardine."""
    f.lump(0.,.02,.09 if sit else .1,.055,.075,.09 if sit else .05,mat,n=8,bands=5)
    f.lump(0.,-.035,.2 if sit else .15,.045,.045,.042,mat,n=8,bands=5)
    for s in (-1,1):
        f.shape([(s*.012,-.035,.23 if sit else .18),(s*.042,-.035,.225 if sit else .175),(s*.034,-.02,.275 if sit else .225),(s*.027,-.05,.23 if sit else .18)],[(0,1,2),(0,2,3),(1,3,2)][::1],mat)
        f.tube((s*.025,-.045,0.),(s*.025,-.04,.1),.014,mat,n=4)
    f.line([(0.,.09,.03),(.06,.13,.03),(.12,.1,.035)],.012,mat,n=4)


def carrinha(f, paint, k=1.):
    """A small delivery van with an open box, loaded with fish."""
    f.box(-.42*k,0.,.36*k,1.02*k,.71*k,.08*k,paint)
    for s in (-1,1):
        f.box(-.42*k,s*.35*k,.47*k,1.05*k,.04*k,.16*k,paint)
    f.box(-.93*k,0.,.465*k,.04*k,.655*k,.16*k,paint)
    loft(f,[[(u*k,v*k,z*k) for u,v in ((.12,-.36),(a,-.36),(a,.36),(.12,.36))] for z,a in ((.2,.72),(.52,.74),(.56,.7),(.88,.48))],paint)
    f.face([((.707+.0)*k,-.31*k,.57*k),((.707+.0)*k,.31*k,.57*k),(.505*k,.29*k,.86*k),(.505*k,-.29*k,.86*k)],'Vidro escuro')
    for s in (-1,1):
        quad = [(.2*k,s*.364*k,.56*k),(.62*k,s*.364*k,.56*k),(.47*k,s*.364*k,.83*k),(.2*k,s*.364*k,.83*k)]
        f.face(quad if s < 0 else quad[::-1],'Vidro escuro')
        for u in (-.62,.46):
            f.tube((u*k,s*.3*k,.16*k),(u*k,s*.39*k,.16*k),.16*k,'Borracha',n=12)
            f.tube((u*k,s*.39*k,.16*k),(u*k,s*.395*k,.16*k),.08*k,'Cinza',n=10)
        f.box(.735*k,s*.26*k,.42*k,.03*k,.12*k,.08*k,'Luz branca')
    for i in range(5):
        caixote(f,(-.78+.24*(i%4))*k,(-.16 if i < 4 else .16)*k,(.4+.0*i)*k,90.,('Azul claro','Amarelo','Laranja')[i%3],.62*k)


def grua(f, h, turn, mat='Amarelo'):
    """The small jib crane that lands the catch."""
    lathe(f,[(0.,.34),(.1,.34)],'Cais',10)
    f.tube((0.,0.,.1),(0.,0.,h),.1,mat,.08,n=8)
    g = f.child(0.,0.,0.,turn)
    g.beam((-.1,0.,h),(2.3,0.,h+.5),.1,.09,mat)
    g.tube((0.,0.,.52*h),(1.25,0.,h+.24),.045,mat,n=6)
    g.tube((2.26,0.,h+.46),(2.26,0.,.95),.012,'Ferro',n=4)
    g.box(2.26,0.,.9,.09,.07,.12,'Encarnado')
    g.box(-.05,0.,.5*h,.3,.26,.34,mat)


def molhe_sul(rng):
    """The near quay: men who mend nets, traps, pots, boxes and the van for the market."""
    chao_do_molhe()
    f = muro('Molhe dos pescadores',cais_sul)
    for i in range(6,len(cais_sul)-8,12):
        cabeco(f,*beside(cais_sul[i],-.24),k=1.2)
    g = Frame('Vida no molhe')
    remendar(g.child(1.3,-43.5,nivel+.01,24.),rng,'Rede laranja')
    remendar(g.child(8.6,-37.5,nivel+.01,20.),rng,'Rede verde',2)
    for x,d,r,h,mat,boias in ((-1.7,-46.8,.74,.64,'Rede azul','Branco'),(4.1,-40.2,.66,.56,'Rede verde','Amarelo'),(11.6,-34.9,.74,.62,'Rede laranja','Branco'),(4.9,-46.4,.8,.62,'Rede castanha','Laranja'),(-2.9,-51.4,.72,.56,'Rede verde','Amarelo'),(16.4,-32.6,.7,.6,'Rede azul','Amarelo')):
        monte_de_rede(g.child(x,d,nivel+.02),0.,0.,0.,r,h,mat,rng,boias)
    pilha_de_covos(g.child(6.1,-38.4,nivel+.01,28.),4,2,3,rng)
    pilha_de_covos(g.child(-1.2,-50.2,nivel+.01,60.),3,2,3,rng)
    pilha_de_covos(g.child(13.9,-34.4,nivel+.01,18.),4,2,4,rng)
    alcatruzes(g.child(2.2,-47.6,nivel+.01,22.),6,2,3)
    alcatruzes(g.child(10.8,-37.9,nivel+.01,22.),5,2,3)
    carrinha(g.child(7.5,-42.4,nivel+.01,203.),'Branco',1.3)
    grua(g.child(5.2,-37.7,nivel+.01),2.5,112.)
    estendal(g.child(14.8,-39.4,nivel+.01,16.),6.4,'Rede castanha',rng)
    estendal(g.child(5.6,-52.6,nivel+.01,14.),4.8,'Rede verde',rng,boias='Branco')
    for i,(x,d) in enumerate(((3.5,-38.7),(4.1,-38.4),(3.7,-39.3),(9.7,-34.7),(10.3,-34.4),(-.9,-43.5),(-.4,-43.1),(5.4,-43.5),(5.9,-43.2),(-.2,-48.4),(12.3,-38.),(12.8,-37.7))):
        for j in range((1,2,1,3,2,1,2,2,1,2,3,1)[i]):
            caixote(g,x,d,nivel+.02+.135*j,28.+rng.uniform(-6.,6.),('Azul claro','Amarelo','Laranja','Azul claro','Branco')[(i+j)%5])
    for x,d,a,h in ((2.9,-41.2,-60.,.8),(3.3,-40.8,130.,.78),(6.5,-40.9,-20.,.8),(-.3,-45.3,40.,.8),(9.6,-40.,200.,.78),(12.9,-35.9,10.,.78),(.6,-49.6,-70.,.8),(11.4,-41.4,40.,.8)):
        pessoa(g.child(x,d,nivel+.01,a),rng,h)
    for x,d,r in ((-3.2,-48.6,.26),(6.,-35.9,.24),(3.3,-44.9,.27),(17.7,-32.4,.25)):
        corda(g.child(x,d,nivel+.01),r)
    for x,d,a,mat in ((.4,-46.6,30.,'Laranja'),(-.6,-42.7,-40.,'Preto'),(4.7,-42.6,120.,'Pena branca'),(7.9,-39.2,60.,'Cinza escuro')):
        gato(g.child(x,d,nivel+.01,a),mat)
    for x,d,a in ((1.1,-41.4,30.),(4.6,-41.9,100.),(7.5,-39.6,-50.)):                            # gulls that wait for their share
        b = g.child(x,d,nivel+.02,a)
        b.lump(0.,0.,.13,.13,.06,.065,'Pena branca',n=7,bands=4)
        b.lump(.12,0.,.2,.045,.04,.045,'Pena branca',n=6,bands=3)
        b.tube((.15,0.,.2),(.22,0.,.185),.014,'Amarelo',.005,n=4)
        for s in (-1,1):
            b.tube((0.,s*.025,0.),(0.,s*.025,.09),.008,'Laranja',n=3)
            b.face([(.06,s*.062,.15),(-.2,s*.03,.13),(-.02,s*.066,.1)][::s],'Cinza')
    for x,d,a,w in ((-2.6,-46.3,60.,16.),(10.4,-35.5,25.,16.),(17.,-34.4,22.,14.),(9.6,-46.8,22.,14.)):
        candeeiro(g.child(x,d,nivel+.01,a),2.9,7.*w)


def lata(f, x, d, z, tone, k=1.):
    """An open pot of paint."""
    lathe(f,[(z,.062*k),(z+.12*k,.066*k)],'Cinza',9,x=x,d=d)
    lathe(f,[(z+.12*k,.054*k),(z+.126*k,.054*k)],tone,9,x=x,d=d)


def barracao(f, w, l, h, paint, rng, *, aberto=False, boia=False):
    """A shed for nets and gear: a painted base, double doors, a small window and a roof of clay tiles."""
    a, b, x = .5*w, .5*l, -.17*w
    prism(f,[(-a,-b),(a,-b),(a,b),(-a,b)],-.05,h,'Cal')
    f.box(0.,0.,.1,w+.03,l+.03,.24,paint)
    panel(f,x,-b-.024,.44,.84,.92,'Lioz')
    if aberto:
        panel(f,x,-b-.03,.42,.7,.8,'Sombra')
    for s in (-1,1):
        g = f.child(x+s*.35,-b-.041,0.,s*104. if aberto else 0.)
        g.box(-s*.173,0.,.42,.34,.022,.8,paint)
        for z in (.17,.66):
            g.box(-s*.173,-.017,z,.3,.012,.055,paint)
    if boia:
        for i in range(12):
            q, r = 2*pi*i/12, 2*pi*(i+1)/12
            f.tube((.31*w+.13*cos(q),-b-.036,.66+.13*sin(q)),(.31*w+.13*cos(r),-b-.036,.66+.13*sin(r)),.034,('Encarnado','Branco')[i//3%2],n=6)
    else:
        janela(f,.31*w,.66,.27,.27,rng,d=-b,warm=True)
    f.box(x,-b-.05,.985,.02,.1,.02,'Ferro')
    f.lump(x,-b-.1,.945,.034,.034,.045,'Lanterna',n=6,bands=3)
    telhado(f,w,l,h,.31*l,rng.choice(('Telha','Telha velha','Telha clara')),'duas',.1)
    return x, b


def em_seco(f, l, rng):
    """A fishing boat on chocks. One man paints her side from a plank, another her stern."""
    skin = casco(f,l,.36*l,pesca,((.2,'Obra viva'),(.27,'Branco'),(.66,'Verde'),(.74,'Branco'),(1.,'Amarelo')))
    casota(f,.07*l,.21*l,.25*l,.1*l,.215*l,rng,faixa='Verde',warm=False)
    low = -.06*l-.24                              # the quay
    f.box(-.02*l,0.,-.06*l-.05,.88*l,.07,.1,'Obra viva')
    for u in (-.37,-.08,.22):
        f.box(u*l,0.,low+.07,.15,1.5,.136,'Madeira')
        for s in (-1,1):
            f.tube((u*l,s*.7,low+.13),skin(u,.14,s,.02),.034,'Madeira',n=5)
    x, y, z = skin(-.27,1.,-1,.03)
    for e in (-.1,.1):
        f.tube((x+e,y-.5,low),(x+e,y+.02,z+.14),.016,'Tábua',n=4)
    for i in range(1,8):
        t = i/8.
        f.tube((x-.1,y-.5+.52*t,low+(z+.14-low)*t),(x+.1,y-.5+.52*t,low+(z+.14-low)*t),.012,'Tábua',n=4)
    y, plank = -.18*l-.36, low+.44
    f.box(.13*l,y,plank,1.6,.22,.035,'Tábua')
    for e in (-.62,.62):
        for u in (-1,1):
            for v in (-1,1):
                f.tube((.13*l+e+u*.12,y+v*.15,low),(.13*l+e+u*.02,y+v*.07,plank-.018),.018,'Madeira',n=4)
    pessoa(f.child(.13*l,y,plank+.018,176.),rng,.8,cloth='Branco',hat='Azul',legs='Branco')
    f.tube((.13*l-.1,y+.1,plank+.42),skin(.13,.6,-1,.03),.011,'Tábua',n=4)
    lata(f,.13*l+.5,y,plank+.018,'Verde')
    pessoa(f.child(-.5*l-.5,-.12,low,90.),rng,.8,cloth='Azul',hat='Palha')
    f.tube((-.5*l-.36,-.02,low+.42),(-.5*l-.02,.02,.09*l),.011,'Tábua',n=4)
    f.face([(-.12*l,-.6*l,low+.007),(.4*l,-.56*l,low+.007),(.39*l,-.22*l,low+.007),(-.13*l,-.24*l,low+.007)],'Azul pálido')
    for x,d,tone in ((-.5*l-.55,-.5,'Verde'),(-.5*l-.36,-.62,'Amarelo'),(.02*l,-.5*l,'Branco'),(.34*l,-.48*l,'Encarnado')):
        lata(f,x,d,low+.008,tone,1.15)


def aprestos(rng):
    """The right-hand corner of the near quay: sheds where the crews keep their gear, and a boat out of the water."""
    f, z = Frame('Aprestos'), nivel+.01
    l = 4.4
    em_seco(f.child(12.7,-47.2,z+.06*l+.24,17.),l,rng)
    along = radians(-62.)
    for i,(paint,h) in enumerate((('Azul',1.08),('Encarnado',1.16),('Verde',1.08),('Amarelo',1.15))):
        s = .95+1.95*i
        g = f.child(15.7+s*cos(along),-43.9+s*sin(along),z,-62.)
        x, b = barracao(g,1.9,1.7,h,paint,rng,aberto=i == 1,boia=i == 2)
        if i == 1:
            monte_de_rede(g,x+.05,-b-.3,0.,.34,.3,'Rede laranja',rng)
        if i == 0:                                # two old hands on the bench
            g.box(.5,-b-.26,.162,.86,.22,.036,'Tábua')
            for e in (-.36,.36):
                g.box(.5+e,-b-.26,.07,.05,.18,.14,'Tábua')
            pessoa(g.child(.32,-b-.26,0.,8.),rng,.8,sit=True,hat='Azul escuro',cloth='Creme')
            pessoa(g.child(.7,-b-.26,0.,-14.),rng,.8,sit=True,hat='Palha',cloth='Azul')
        if i == 2:
            for e in (0.,.09):
                g.tube((.86+e,-b-.24,0.),(.8+e,-b-.03,1.02),.013,'Tábua',n=4)
                g.box(.8+e,-b-.035,1.08,.07,.014,.2,'Tábua')
    luz(f,'Luz dos barracões',(15.5,-46.3,z+1.25),9.,.15,'ffc27c')
    for x,d,tone in ((14.5,-50.3,'Azul'),(14.88,-50.5,'Azul'),(14.62,-50.72,'Encarnado')):
        lathe(f,[(z+a,r) for a,r in ((0.,.15),(.02,.165),(.15,.165),(.16,.175),(.18,.175),(.19,.165),(.31,.165),(.32,.175),(.34,.175),(.35,.165),(.48,.165),(.5,.15))],tone,12,x=x,d=d)
    pilha_de_covos(f.child(11.3,-51.4,z,10.),4,2,3,rng)
    g = f.child(16.9,-42.1,z,14.)                # empty boxes in stacks
    for i in range(3):
        for j in range((4,5,3)[i]):
            g.box((i-1)*.53,0.,.065+.13*j,.5,.34,.12,('Azul claro','Amarelo','Laranja','Branco')[(i+2*j)%4])
    caixote(f,13.4,-51.9,z,20.,'Laranja')
    caixote(f,13.35,-51.9,z+.135,14.,'Azul claro')
    caixote(f,14.,-52.1,z,34.,'Amarelo')
    corda(f.child(13.6,-44.4,z),.27)
    corda(f.child(16.2,-51.4,z),.25)
    gato(f.child(14.9,-46.9,z,-70.),'Cinza')
    for x,d,a in ((10.7,-44.6,-30.),(15.4,-49.1,-100.)):
        pessoa(f.child(x,d,z,a),rng,.8)
    for i in range(9):                            # a string of floats
        f.lump(12.2+.17*i,-52.6+.1*sin(1.7*i),z+.07,.07,.07,.07,('Laranja','Branco')[i%2],n=7,bands=4)
    carrinha(f.child(19.4,-41.3,z,197.),'Azul claro',1.3)


# --- The town on the far side of the dock ----------------------------------------------------

fachadas = 'Cal','Cal','Cal velha','Creme','Ocre','Rosa','Cal','Azulejo azul','Rosa velho','Azulejo verde','Cal','Azul pálido','Azulejo amarelo'


def toldo(f, x, d, z, w, out, tones, drop=.12):
    """A striped awning that hangs from a wall."""
    n = max(4,round(w/.13))
    for i in range(n):
        a, b, mat = x+(i/n-.5)*w, x+((i+1)/n-.5)*w, tones[i%len(tones)]
        f.face([(a,d-out,z-drop),(b,d-out,z-drop),(b,d-.01,z),(a,d-.01,z)],mat)
        f.face([(a,d-out,z-drop-.06),(b,d-out,z-drop-.06),(b,d-out,z-drop),(a,d-out,z-drop)],mat)
        f.face([(b,d-out,z-drop-.004),(a,d-out,z-drop-.004),(a,d-.01,z-.004),(b,d-.01,z-.004)],mat)


def varanda(f, x, d, z, w, out=.17):
    """A balcony: a stone slab with an iron rail."""
    f.box(x,d-.5*out,z,w,out,.035,'Lioz')
    f.box(x,d-out+.015,z+.2,w-.02,.016,.016,'Ferro')
    n = max(3,round(w/.075))
    for i in range(n+1):
        a = x+(i/n-.5)*(w-.03)
        f.tube((a,d-out+.015,z+.017),(a,d-out+.015,z+.193),.006,'Ferro',n=3)
    for s in (-1,1):
        f.box(x+s*(.5*w-.012),d-.5*out,z+.2,.014,out-.03,.014,'Ferro')


def casa(f, w, l, floors, rng, wall, *, andar=.54, kind='duas', telha='Telha', rise=None, loja=None, moldura='Lioz', lados=(), base=1.):
    """A house of the town with its front towards -d: stone corners, a door, windows in pale surrounds, balconies and a roof of clay tiles."""
    h, a, b = andar*floors+.09, .5*w, .5*l
    prism(f,[(-a,-b),(a,-b),(a,b),(-a,b)],-base,h,wall)
    f.box(0.,-b,.06,w+.02,.03,.26,'Lioz')
    for s in (-1,1):
        f.box(s*(a-.025),-b,.5*h+.09,.062,.022,h-.2,moldura)
    n = max(1,round(w/.42))
    door = rng.randrange(n)
    grand = rng.random() < .5
    for k in range(floors):
        for i in range(n):
            x, z = ((i+.5)/n-.5)*.92*w, k*andar
            if k == 0 and loja:
                continue
            if k == 0 and i == door:
                panel(f,x,-b-.018,.24,.29,.46,moldura)
                panel(f,x,-b-.024,.225,.21,.41,rng.choice(('Verde escuro','Porta','Encarnado','Azul','Porta')))
            elif k and grand and (k == 1 or i == door):
                janela(f,x,z+.27,.19,.36,rng,d=-b,moldura=moldura,sill=False)
                varanda(f,x,-b,z+.07,.34)
            else:
                janela(f,x,z+.3,.19,.27,rng,d=-b,moldura=moldura)
        if k == 0 and loja:
            m = max(2,round(w/.5))
            for i in range(m):
                x = ((i+.5)/m-.5)*.94*w
                panel(f,x,-b-.018,.24,.4,.44,'Madeira')
                panel(f,x,-b-.024,.23,.34,.38,vidros[rng.choice((3,4,5))])
            toldo(f,0.,-b,.53,.96*w,.4,loja)
    for s in lados:
        g = f.child(s*a,0.,0.,90.*s)
        m = max(1,round(l/.62))
        for k in range(floors):
            for i in range(m):
                if rng.random() < .75:
                    janela(g,((i+.5)/m-.5)*.9*l,k*andar+.3,.17,.25,rng,moldura=moldura)
    rise = rise or .24*l
    telhado(f,w,l,h,rise,telha,kind,.07,empena=wall)
    if rng.random() < .7:
        s = rng.choice((-1,1))
        x, d, z = s*(a-.2), rng.uniform(-.1,.25)*l, h+rise*.72
        f.box(x,d,z,.15,.12,.42,'Cal')
        f.box(x,d,z+.225,.19,.16,.035,telha)
    return h


def correnteza(name, a, b, rng, *, floors=(2,2,3), l=1.35, andar=.54, wide=(.85,1.3), lojas=None, kinds=('duas',), ends=True, skip=0.):
    """A terrace along the line from a to b with its fronts on the right-hand side of that line."""
    f = Frame(name)
    long, turn = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
    s, k, last = 0., 0, None
    while s < long-.4:
        w = rng.uniform(*wide)
        w = long-s if long-s-w < .7*wide[0] else w
        x, d = a[0]+(s+.5*w)*cos(turn), a[1]+(s+.5*w)*sin(turn)
        s += w
        k += 1
        if rng.random() < skip:
            continue
        depth = l*rng.uniform(.9,1.1)
        g = f.child(x,d,0.,degrees(turn))
        corners = [chao(x+u*cos(turn)-v*sin(turn),d+u*sin(turn)+v*cos(turn)) for u in (-.5*w,0.,.5*w) for v in (-.5*depth,.5*depth)]
        z = max(corners[0],corners[2],corners[4])
        wall = rng.choice([m for m in fachadas if m != last])
        last = wall
        side = () if not ends else (-1,) if k == 1 else (1,) if s >= long-.01 else ()
        casa(g.child(0.,0.,z+.01),w-.012,depth,rng.choice(floors),rng,wall,andar=andar*rng.uniform(.95,1.06),kind=rng.choice(kinds),telha=rng.choice(('Telha','Telha','Telha clara','Telha velha')),
             loja=lojas[k%len(lojas)] if lojas else None,moldura=rng.choice(('Lioz','Lioz','Branco')),lados=side,base=z-min(corners)+.3)


def mercado(rng):
    """The market hall: a long white front with tall arched windows, a raised middle under a curved gable, two pavilions and a red roof."""
    f = Frame('Mercado do Livramento',16.9,-5.2,.6)
    w, l, h = 8.4, 3., 1.5
    a, b = .5*w, .5*l
    prism(f,[(-a,-b),(a,-b),(a,b),(-a,b)],-.4,h,'Cal')
    telhado(f,w-.5,l,h,.62,'Telha','quatro',.1)
    # A row of windows below its own small roof lets light into the hall.
    prism(f,[(-2.6,-.42),(2.6,-.42),(2.6,.42),(-2.6,.42)],h+.3,h+.92,'Cal')
    telhado(f,5.2,.84,h+.92,.24,'Telha clara','quatro',.08)
    for i in range(13):
        panel(f,-2.4+.4*i,-.436,h+.73,.27,.17,vidros[(3,4,3,5)[i%4]])
    f.box(0.,-b,.12,w+.03,.05,.26,'Lioz')
    f.box(0.,-b-.02,h-.12,w+.05,.09,.07,'Lioz')
    def alta(x, d, w_, h_, z=.36, n=9):
        """A tall arched window behind bars."""
        arco(f,x,z,w_,h_,vidros[rng.choice((3,4,4,5,2))],d,n,'Lioz',.05)
        f.box(x+.04*w_,d-.022,z+.55*h_+.1*w_,.018,.012,h_+.42*w_,'Branco')
        for k in (.36,.72,1.):
            f.box(x,d-.022,z+k*h_,w_-.01,.01,.018,'Branco')
    for s in (-1,1):
        for i in range(4):
            x = s*(1.72+.52*i)
            alta(x,-b,.34,.62)
            f.box(x+s*.26,-b-.012,.72,.07,.05,1.3,'Branco')
        # The corner pavilions.
        c = s*(a-.42)
        prism(f,[(c-.5,-b-.1),(c+.5,-b-.1),(c+.5,-b+1.1),(c-.5,-b+1.1)],-.4,h+.24,'Cal')
        telhado(f,1.,1.2,h+.24,.36,'Telha','quatro',.1,c,-b+.5)
        alta(c,-b-.1,.42,.8)
        f.box(c,-b-.1,.12,1.03,.05,.26,'Lioz')
        panel(f,c,-b-.108,1.5,.62,.13,'Azulejo azul')
    # The middle, with three doors below one great window and the gable above.
    d = -b-.24
    prism(f,[(-1.3,d),(1.3,d),(1.3,-b+.3),(-1.3,-b+.3)],-.4,1.62,'Cal')
    gable = [(-1.3,1.62),(1.3,1.62),(1.3,1.78),(.98,1.8)]+[(.98*cos(pi*i/10),1.84+.42*sin(pi*i/10)) for i in range(1,10)]+[(-.98,1.8),(-1.3,1.78)]
    f.prism(gable,d,.3,'Cal')
    f.box(0.,d,1.62,2.68,.09,.07,'Lioz')
    f.line([(u,d,v) for u,v in gable[2:]],.032,'Lioz',n=5)
    for x in (-.82,0.,.82):
        arco(f,x,0.,.44,.42,'Verde escuro' if x else vidros[4],d,9,'Lioz',.06)
        panel(f,x,d-.008,.92,.56,.2,'Azulejo azul')
    alta(0.,d,.9,.24,1.08,13)
    for s in (-1,1):
        alta(s*.86,d,.32,.22,1.12)
        f.box(s*1.25,d-.012,.82,.1,.05,1.52,'Branco')
        f.lump(s*1.2,d+.12,1.9,.07,.07,.1,'Lioz',n=7,bands=4)
    f.tube((0.,d+.15,2.2),(0.,d+.15,2.95),.016,'Branco',n=5)
    toldo(f,0.,d,.62,2.5,.42,('Encarnado','Cal'))
    # Stalls along the front.
    for i,x in enumerate((-3.6,-2.72,-1.84,1.86,2.74,3.6)):
        g = f.child(x,-b-.72,0.)
        tone = ('Azul','Encarnado','Verde','Amarelo','Encarnado','Azul')[i]
        for u in (-.33,.33):
            for v in (-.2,.2):
                g.tube((u,v,0.),(u,v,.46),.012,'Madeira',n=4)
        for s in (-1,1):
            for k in range(6):
                p, q, mat = (k/6-.5)*.8, ((k+1)/6-.5)*.8, ('Cal',tone)[k%2]
                quad = [(p,s*.3,.42),(q,s*.3,.42),(q,0.,.56),(p,0.,.56)]
                g.shape(quad,[(0,1,2,3) if s < 0 else (3,2,1,0),(3,2,1,0) if s < 0 else (0,1,2,3)],mat)
        g.box(0.,-.05,.17,.66,.34,.05,'Madeira')
        for k in range(5):
            g.lump(-.26+.13*k,-.08,.22,.055,.1,.045,('Laranja','Encarnado','Amarelo','Verde claro','Inox')[(k+i)%5],n=6,bands=3)
        if i%2 == 0:
            pessoa(g.child(.05,.2,.0,0.),rng,.36,cloth='Branco')
    return f


def torcido(f, x, d, z, h, r, mat='Lioz', turns=.9, n=6):
    """A twisted pinnacle like a rope drawn to a point."""
    m = 9
    rings = []
    for j in range(m+1):
        t, k = j/m, r*(1.-.86*(j/m)**1.3)
        rings.append([(x+k*(1.+.22*(i%2))*cos(2*pi*i/(2*n)+turns*2*pi*t),d+k*(1.+.22*(i%2))*sin(2*pi*i/(2*n)+turns*2*pi*t),z+h*t) for i in range(2*n)])
    loft(f,rings,mat)
    lathe(f,[(z-.05,1.35*r),(z,1.45*r),(z+.03,1.1*r)],mat,8,x=x,d=d)
    f.lump(x,d,z+h+.03,.045,.045,.055,mat,n=6,bands=3)


def mosteiro(rng):
    """The monastery of Jesus from the east: the tall choir in front, the nave with its buttresses and twisted pinnacles behind it, the portal on the left and the cloister on the right."""
    f = Frame('Mosteiro de Jesus',*mosteiro_at,chao(*mosteiro_at)+.02,mosteiro_turn)
    def corpo(x0, x1, d0, d1, h, mat, crown=True):
        prism(f,[(x0,d0),(x1,d0),(x1,d1),(x0,d1)],-.8,h,mat)
        f.box(.5*(x0+x1),.5*(d0+d1),.1,x1-x0+.1,d1-d0+.1,.3,'Brecha')
        f.box(.5*(x0+x1),.5*(d0+d1),h-.02,x1-x0+.12,d1-d0+.12,.07,'Lioz')
        if crown:
            for (ax,ad),(bx,bd_) in (((x0,d0),(x1,d0)),((x1,d0),(x1,d1)),((x0,d1),(x0,d0))):
                n = max(3,round(hypot(bx-ax,bd_-ad)/.24))
                for i in range(n):
                    t = (i+.5)/n
                    f.box(ax+(bx-ax)*t,ad+(bd_-ad)*t,h+.1,.12 if ad == bd_ else .07,.07 if ad == bd_ else .12,.18,'Lioz')
    corpo(-.95,.95,-1.7,.1,2.75,'Granito')                    # choir
    corpo(-1.2,1.2,.1,3.9,2.25,'Granito')                     # nave
    for d0,d1,w,h,r in ((-1.62,.02,1.7,2.78,.42),(.18,3.82,2.2,2.28,.5)):
        f.shape([(-.5*w,d0,h),(.5*w,d0,h),(0.,d0,h+r),(-.5*w,d1,h),(.5*w,d1,h),(0.,d1,h+r)],[(0,3,5,2)[::-1],(1,4,5,2),(0,1,2),(4,3,5)],'Telha')
    # Buttresses with their pinnacles.
    for s in (-1,1):
        for x,d,h in ((s*1.03,-1.74,2.5),(s*1.3,.95,2.05),(s*1.3,2.05,2.05),(s*1.3,3.15,2.05),(s*1.3,3.95,2.05)):
            f.box(x,d,.5*h-.4,.3,.3,h+.8,'Brecha')
            f.box(x,d,h+.02,.36,.36,.06,'Lioz')
            f.box(x,d,.62*h,.35,.35,.05,'Lioz')
            torcido(f,x,d,h+.09,.85,.105,'Lioz',.9*s)
    # The great pointed window of the choir and the smaller ones of the nave.
    def ogiva(g, x, z, w, h, lights):
        line = [(-.5*w,0.),(-.5*w,h)]+[(.5*w-w*cos(pi/3*i/5),h+w*sin(pi/3*i/5)) for i in range(1,6)]
        line += [(-u,v) for u,v in line[-2::-1]]
        big = [(1.2*u,1.09*v-.05) for u,v in line]
        g.face([(x+u,-.012,z+v) for u,v in reversed(big)],'Lioz')
        g.face([(x+u,-.022,z+v) for u,v in reversed(line)],vidros[4])
        for i in range(1,lights):
            g.box(x+(i/lights-.5+.02)*w,-.03,z+.5*h+.12*w,.028,.016,h+.24*w,'Lioz')
        g.tube((x,-.024,z+h+.32*w),(x,-.036,z+h+.32*w),.17*w,'Lioz',n=12)
        g.tube((x,-.03,z+h+.32*w),(x,-.042,z+h+.32*w),.11*w,vidros[5],n=10)
    ogiva(f.child(0.,-1.7,0.),0.,.95,.62,.95,3)
    for s in (-1,1):
        g = f.child(s*.95,-.8,0.,90.*s)
        ogiva(g,0.,1.05,.34,.8,2)
        g = f.child(s*1.2,2.,0.,90.*s)
        for x in (-1.6,-.5,.55,1.6)[:4]:
            ogiva(g,x*s,1.0,.26,.55,2)
    # The portal on the south side below a flat arch.
    g = f.child(-1.2,1.5,0.,-90.)
    g.box(0.,-.1,.55,.9,.2,1.3,'Brecha')
    arco(g,0.,0.,.46,.56,'Porta',-.2,9,'Lioz',.12)
    for s in (-1,1):
        torcido(g,s*.42,-.18,1.2,.42,.05,'Lioz',.8)
    # Bell gable.
    f.box(.55,.1,3.05,.62,.2,.8,'Cal velha')
    f.prism([(.24,3.45),(.86,3.45),(.55,3.75)],0.,.2,'Cal velha')
    for x in (.42,.68):
        arco(f,x,2.98,.15,.2,'Sombra',0.,7)
        f.lump(x,-.03,3.08,.045,.045,.06,'Bronze',n=7,bands=3)
    # The cloister: two floors round a garden, white with stone arches.
    for x,d,w,l in ((3.4,-.5,3.6,1.),(4.7,1.6,1.,3.2),(3.,3.5,2.6,1.)):
        g = f.child(x,d-.5*l,0.)
        prism(g,[(-.5*w,0.),(.5*w,0.),(.5*w,l),(-.5*w,l)],-.8,1.28,'Cal')
        telhado(g,w,l,1.28,.28,'Telha','quatro',.1,0.,.5*l)
        n = max(2,round(w/.42))
        for i in range(n):
            u = ((i+.5)/n-.5)*.94*w
            arco(g,u,.02,.24,.3,'Sombra',0.,7,'Brecha',.04)
            janela(g,u,.94,.17,.26,rng,warm=i%3 == 0,moldura='Brecha')
    # A cross and orange trees on the square in front.
    f.tube((-2.6,-3.,-.1),(-2.6,-3.,1.),.05,'Brecha',.04,n=8)
    f.box(-2.6,-3.,.02,.6,.6,.24,'Lioz')
    f.box(-2.6,-3.,1.12,.04,.04,.3,'Lioz')
    f.box(-2.6,-3.,1.16,.18,.04,.04,'Lioz')


mosteiro_at, mosteiro_turn = (15.6,9.4), -9.


def grelha(f, rng, seed):
    """Sardines on a charcoal grill, with somebody who turns them."""
    for s in (-1,1):
        for v in (-.09,.09):
            f.tube((s*.24,v,0.),(s*.21,v,.2),.011,'Ferro',n=4)
    f.box(0.,0.,.22,.56,.24,.07,'Ferro')
    panel(f.child(0.,0.,.258,0.),0.,0.,0.,.5,.0,'Brasa')
    f.box(0.,0.,.25,.5,.18,.02,'Brasa')
    for i in range(9):
        f.lump(-.21+.052*i,0.,.278,.016,.085,.012,'Inox',n=5,bands=3)
    pessoa(f.child(.08,.24,0.,rng.uniform(-15.,15.)),rng,.4,cloth='Branco',hat='Branco')
    ob = bd.plume('Sardinhas %d'%seed,*local(f,0.,0.,.3),2.4,mouth=.08,lean=.7,wide=.13,haze=.04,seed=seed,paint=False)
    # Thin grey smoke. The kit brightens a plume for the night, which would turn it bright blue here.
    tint = ob.data.attributes['Tint'].data
    tint.foreach_set('color',np.tile(np.array((.52,.53,.56,1.),np.float32),len(tint)))
    glow = next(n for n in ob.data.materials[0].node_tree.nodes if n.type == 'EMISSION' and n.inputs[0].is_linked)
    for frame,phase in moments:
        key(glow.inputs[1],'default_value',dict(night=1.2,dusk=1.15,dawn=1.1).get(phase,1.),frame)


def local(f, x, d, z):
    """A point of a frame as (x, d, z)."""
    v = f.p(x,d,z)
    return v.x*C-v.y*S, v.x*S+v.y*C, v.z


def mesa(f, rng, tone, guests=3):
    """A tavern table below its parasol."""
    f.tube((0.,0.,0.),(0.,0.,.76),.012,'Branco',n=5)
    n = 8
    for i in range(n):
        a, b = 2*pi*i/n, 2*pi*(i+1)/n
        f.shape([(.46*cos(a),.46*sin(a),.58),(.46*cos(b),.46*sin(b),.58),(0.,0.,.74)],[(0,1,2),(2,1,0)],(tone,'Cal')[i%2])
    f.tube((0.,0.,.18),(0.,0.,.2),.17,'Branco',n=10)
    for i in range(guests):
        a = 2*pi*i/guests+.5
        g = f.child(.27*cos(a),.27*sin(a),0.,degrees(a)+90.+180.*0.)
        g = f.child(.27*cos(a),.27*sin(a),0.,degrees(a)-90.)
        g.box(0.,.02,.09,.11,.11,.018,'Tábua')
        g.box(0.,.075,.16,.11,.016,.14,'Tábua')
        pessoa(g,rng,.36,sit=True)


def frente_de_agua(rng):
    """The quay below the town: taverns with their terrace and grills, palms, lamps, cars and people on the avenue."""
    muro('Cais do norte',[(x,d,h+pi) for x,d,h,*_ in reversed(cais_norte)])
    muro('Cais do norte',cais_oeste,nivel+.004)
    f = Frame('Vida no cais')
    for i in range(6,len(cais_norte)-4,9):
        cabeco(f,*beside(cais_norte[i],.24),k=.7)
    # Taverns behind the avenue.
    correnteza('Tabernas',(8.5,-6.35),(12.2,-6.5),rng,floors=(2,2,3),l=1.25,wide=(.9,1.15),lojas=(('Encarnado','Cal'),('Verde','Cal'),('Amarelo','Cal'),('Azul','Cal')))
    z = nivel-.01
    for x,d,tone,n in ((8.35,-9.95,'Encarnado',3),(9.25,-9.55,'Amarelo',2),(9.55,-10.25,'Azul claro',3),(10.6,-9.7,'Encarnado',3),(11.35,-10.2,'Verde',2),(12.1,-9.6,'Amarelo',3)):
        mesa(f.child(x,d,z),rng,tone,n)
    for i,(x,d) in enumerate(((7.85,-9.35),(10.05,-9.),(13.,-9.8))):
        grelha(f.child(x,d,z,(-20.,10.,0.)[i]),rng,i+3)
    for x,h in ((13.6,1.75),(14.9,1.95),(16.2,1.8),(17.4,1.9),(18.4,1.75)):
        d = -9.75 if x < 16. else -10.3 if x < 17. else -11.
        palmeira(x,d,z,h,rng)
    for x,d,h in ((9.9,-5.4,1.9),(12.45,-7.3,1.7),(20.6,-8.4,1.9),(21.6,-9.8,1.7),(7.55,-7.05,1.7)):
        palmeira(x,d,chao(x,d),h,rng)
    for x,d,w in ((8.8,-9.05,9.),(11.4,-9.05,9.),(14.2,-9.1,9.),(17.,-9.6,9.),(19.6,-11.9,7.)):
        candeeiro(f.child(x,d,z,0.),1.15,w,braco=False)
    # Strings of lamps over the terrace.
    for a,b in (((7.75,-9.75,1.),(10.1,-9.3,1.)),((10.1,-9.3,1.),(12.6,-9.25,1.)),((7.75,-9.75,1.),(9.9,-10.45,1.)),((9.9,-10.45,1.),(12.7,-10.35,1.))):
        line = [(a[0]+(b[0]-a[0])*i/9,a[1]+(b[1]-a[1])*i/9,z+a[2]-.2*sin(pi*i/9)) for i in range(10)]
        f.line(line,.006,'Ferro',n=3)
        for p in line[1:-1]:
            f.lump(p[0],p[1],p[2]-.03,.026,.026,.034,'Lanterna',n=6,bands=3)
        for p in (a,b):
            f.tube((p[0],p[1],z),(p[0],p[1],z+1.02),.014,'Ferro',n=4)
    luz(f,'Luz da esplanada',(9.,-9.9,z+.85),6.,.2,'ffc07a')
    luz(f,'Luz da esplanada',(11.4,-9.9,z+.85),6.,.2,'ffc07a')
    for k,turn,paint in ((.08,0.,'Encarnado'),(.2,180.,'Branco'),(.3,0.,'Azul'),(.42,180.,'Amarelo'),(.53,0.,'Branco'),(.66,180.,'Encarnado')):
        p = avenida[int(k*len(avenida))]
        x, d = beside(p,-.38 if turn == 0. else .38)
        carro(f.child(x,d,chao(x,d)+.02,degrees(p[2])+turn),.86,paint)
    for _ in range(34):                                        # strollers
        i = rng.randrange(10,int(.7*len(avenida)))
        x, d = beside(avenida[i],rng.choice((-1.,-1.2,-1.45,1.,1.15)))
        if d > -7.3 and x < 12.6 or not terra_firme(x,d):
            continue
        pessoa(f.child(x,d,z,rng.uniform(0.,360.)),rng,.38)


def terra_firme(x, d):
    return fundo(x,d) > .55


def bairro(rng):
    """The old quarters: terraces on the quay, up the right flank of the hill and round the monastery."""
    # Up the flank, below and above the road to the gate.
    correnteza('Troino',(6.3,-4.2),(8.9,-5.05),rng,floors=(2,2),l=1.05,wide=(.75,.95),andar=.5)
    correnteza('Troino',(6.4,-1.55),(9.6,-3.1),rng,floors=(1,2,2),l=1.05,wide=(.75,1.),andar=.48,kinds=('duas','quatro'))
    correnteza('Troino',(8.2,.55),(11.9,-1.4),rng,floors=(1,2,2),l=1.1,wide=(.75,1.),andar=.46)
    correnteza('Troino',(9.4,3.),(13.,1.2),rng,floors=(1,2),l=1.1,wide=(.75,1.),andar=.44,kinds=('duas','quatro'))
    correnteza('Troino',(10.6,5.8),(13.2,4.6),rng,floors=(1,2),l=1.05,wide=(.7,.95),andar=.42)
    # Behind the market hall.
    correnteza('Baixa',(12.6,-2.2),(20.6,-1.9),rng,floors=(3,3,4),l=1.4,wide=(1.,1.4))
    correnteza('Baixa',(13.6,2.4),(18.4,2.),rng,floors=(3,3,4),l=1.4,wide=(1.,1.4),andar=.5)
    correnteza('Baixa',(21.6,-5.6),(25.,-7.4),rng,floors=(3,3,4),l=1.4,wide=(1.,1.4))
    correnteza('Baixa',(22.,-1.2),(26.6,-2.),rng,floors=(3,4),l=1.4,wide=(1.,1.4),andar=.5)
    k = 3.5
    bd.put(bd.church(k,2,wall='f6f1e6',trim='stone',roof='redtile',cap='stone',head='pyramid',nave=.8),'Santa Maria da Graça',21.4,6.4,chao(21.4,6.4)-.05,pi-.3,flood=.3)
    for x,d,r in ((6.05,-4.55,.3),(9.05,-5.5,.26),(6.15,-1.9,.3),(9.75,-3.45,.32),(8.05,.2,.3),(12.05,-1.75,.34),(9.2,2.7,.3),(13.1,.9,.32),(12.5,-6.2,.3),(8.35,-5.75,.24)):
        moita('Bougainvillea • Setúbal',x,d,chao(x,d)+.1,r,'Buganvília',rng,(2,3,3,4,5),.9)
    # Trees on the squares.
    for x,d in ((12.6,5.7),(13.6,6.1),(17.6,5.6),(18.6,5.9),(19.6,4.4),(11.3,8.8),(12.3,10.8),(18.9,11.4),(20.6,10.4),(23.6,4.2)):
        arvore(x,d,chao(x,d),rng.uniform(.9,1.25),rng)


def cidade(rng):
    """The rest of the town as far as the foot of the hills, with vineyards towards Palmela."""
    t = vila
    t.ground = lambda x,d: chao(x,d)+.025
    t.reserve(16.2,10.6,8.4,8.6,0.)
    t.reserve(21.4,6.6,3.,5.,0.)
    for x,d,w,l,_ in vinhas:
        t.reserve(x,d,w+.6,l+.6,0.)
    def land(x, d):
        return fundo(x,d) > .7 and x > 5.5 and hypot(x-forte_at[0],d-forte_at[1]) > 13.7 and (d > 12.6 or x > 21.) and not (x < 14.6 and d < 13.) and not na_rua(x,d,.3)
    def kinds(x, d):
        n = float(bd._noise(np.array([.19*x]),np.array([.2*d]),77)[0])
        u = x*lens.scale(d)
        if x < 7.5 or d < 24. and x < 9.5:
            return 'field' if n < .6 or d > 60. else 'villas'
        if d > 66. and u > 11.:
            return 'field'
        if d > 58.:
            return 'villas' if n < .5 else 'field'
        if d > 27. and n > .64:
            return 'estate'
        return 'old' if d < 24. else 'quarter' if n > .3 else 'villas'
    def within(p, middle):
        """Pull a corner back inside, but never quite to the middle, or two corners would meet there."""
        q = bd.City._within(t,p,middle)
        return q if hypot(q[0]-middle[0],q[1]-middle[1]) > .06*hypot(p[0]-middle[0],p[1]-middle[1]) else tuple(m+.06*(v-m) for m,v in zip(middle,p))
    t._within = within
    t.fill(kinds,walls=('faf6ec','f5efe2','f8f3e8','f2e4c6','eec98c','ecc0a8','d6e0e2','f6f2ea','e9ae94'),roofs=('c4683f','b85c39','cf7a4e','ab563a','bb6a49'),roof=('hip','hip','flat','gable'),old=('hip','gabled','gable'),
           rise=.2,floors=(2,3,3,4),slabs=(5,6,7,8),where=land,fit=True,lamps=0,lit=.42,leafy=.5,pines=.4,cypress=.1,trees=('3f5f3c','4f7347','688b50','365239'),lawn='8a9a5e',paving='cdbf9f',crops=('7f9456','93a25c','a9a85a','6f8a4c','b9ac66'))
    t.stats()


vinhas = ((19.4,64.,6.4,5.6,8.), (26.6,65.,6.6,5.2,-12.), (17.2,73.6,6.,7.4,-16.), (24.4,74.4,6.6,8.2,14.), (31.4,74.6,5.6,8.,-6.), (21.,85.,7.4,8.,-9.), (29.,85.,7.,8.,10.))      # (x, d, width, length, bearing of the rows)


def vinhedo(rng):
    """Vineyards on the plain before Palmela: green rows on warm earth."""
    for x,d,w,l,turn in vinhas:
        k = medida(d)/medida(30.)
        n = round(w/(.62*k**.5))
        for i in range(n):
            u = (i+.5)/n*w-.5*w
            f = Frame('Macchia canopy • Vinhas',x,d,0.,turn)
            g = f.child(u,0.,0.)
            first, m, r = len(g.parts.faces), 6, .17
            tone = rng.choice((2,3,3,4))
            ring = lambda v, e: [(a*r*e,v,chao(*local(g,0.,v,0.)[:2])+z*e) for a,z in ((-.8,-.02),(-1.,.12),(0.,.27),(1.,.12),(.8,-.02))]
            rows = [ring((j/m-.5)*l,rng.uniform(.8,1.1)) for j in range(m+1)]
            g.shape([p for r_ in rows for p in r_],[(5*j+c+1,5*j+c,5*j+c+5,5*j+c+6) for j in range(m) for c in range(4)]+[(0,1,2,3,4),tuple(5*m+c for c in (4,3,2,1,0))],'Vinha %d'%tone)
            g.finish_crown(first)


# --- The far left ----------------------------------------------------------------------------

def outao():
    """The fort of Outão on its cape with a small lighthouse."""
    x, d = no_mar(-10.25,43.6)
    z = chao(x,d)
    b = city_parts()
    for u,v,w,l,h,tone in ((0.,0.,2.4,1.5,.62,'e8d6ae'),(-.3,.2,1.5,.9,1.05,'f6f0e2'),(.95,.3,.7,.7,.92,'f6f0e2')):
        b.block(u,v,.5*h-.4,w,l,h+.8,tone)
        b.block(u,v,h+.03,w+.08,l+.08,.07,'f3e7cb' if tone[0] == 'e' else 'c0694a')
    for i in range(6):
        b.block(-.88+.24*i,-.26,.74,.09,.03,.15,'3f4a55')
    for u in (-1.2,1.2):                          # round corner towers of the old fort
        b.vertical(u,-.72,-.6,.72,.27,'e0cba0',.24,n=10)
        b.vertical(u,-.72,.72,.98,.29,'f3e7cb',.03,n=10)
    b.vertical(.32,.1,.9,1.95,.17,'f8f5ee',.14,n=10)
    b.vertical(.32,.1,1.95,2.03,.22,'b8402e',.22,n=10)
    b.vertical(.32,.1,2.03,2.24,.1,'ffe2a0',.1,n=8)
    b.vertical(.32,.1,2.24,2.4,.15,'b8402e',.02,n=10)
    bd.put(b,'Forte do Outão',x,d,z-.1,-.1,haze=.12,flood=.35,scale=.95)


def costa(rng):
    """Macchia and pines on the slopes above the coves, and rocks in the water below them."""
    n = 0
    for _ in range(2600):
        d = rng.uniform(17.,88.)
        x = no_mar(rng.uniform(-11.,3. if d > 34. else -3.),d)[0]
        w = fundo(x,d)
        wood = float(bd._noise(np.array([.3*x+7.]),np.array([.3*d]),67)[0])
        if w < .8 or wood < .1 or float(areal(np.array([x]),np.array([d]))[0]) > .3 and w < 2.4 or hypot(x-forte_at[0],d-forte_at[1]) < 14. and d < 22.:
            continue
        k = medida(d)/medida(16.)
        if rng.random() < .3:
            pinheiro(x,d,chao(x,d),k*rng.uniform(.8,1.15),rng,'Pinus pinea • Arrábida',count=4)
        else:
            moita('Macchia canopy • Arrábida',x,d,chao(x,d),k*rng.uniform(.3,.55),'Mato',rng)
        n += 1
        if n >= 340:
            break
    f = Frame('Rochedos')
    for u,d,s in ((-11.4,65.6,.5),(-11.6,45.,.55),(-11.5,42.,.4),(-11.3,87.,.6),(-10.3,69.,.4),(-8.9,21.5,.35)):
        x, d = no_mar(u,d)
        f.lump(x,d,mar(d)+.02,s,.7*s,.6*s,'Rocha clara',rng,n=9,bands=5)
    for x,d,s in ((-9.1,9.,.32),(-9.2,12.8,.4),(-8.6,3.2,.3),(-5.9,-1.9,.26),(-7.9,1.2,.24),(1.4,-6.1,.26),(4.6,-6.9,.24),(5.4,-7.6,.3)):
        f.lump(x,d,mar(d)+.04,s,.8*s,.62*s,rng.choice(('Rocha clara','Rocha escura')),rng,n=9,bands=5)


def pinhal(rng):
    """Tróia: umbrella pines on the dunes, a few white towers and the masts of the marina."""
    loop, n = [p[:2] for p in troia], 0
    for _ in range(3000):
        d = rng.uniform(24.,56.)
        x = no_mar(rng.uniform(-24.,-13.4),d)[0]
        w = float(dentro(loop,np.array([x]),np.array([d]))[0])
        if w < 2.6 or float(bd._noise(np.array([.3*x]),np.array([.3*d]),75)[0]) < .1:
            continue
        z = float(duna(np.array([x]),np.array([d]),np.array([w]))[0])
        pinheiro(x,d,z,medida(d)/medida(16.)*rng.uniform(.85,1.2),rng,'Pinus pinea • Tróia',count=4)
        n += 1
        if n >= 90:
            break
    for u,d,h,w in ((-20.2,42.,2.9,1.5),(-18.6,43.,2.5,1.3),(-17.4,41.,2.1,1.2),(-21.6,39.,1.6,2.)):
        x, d = no_mar(u,d)
        w0 = float(dentro(loop,np.array([x]),np.array([d]))[0])
        bd.put(bd.skyscraper(h,w,.8,style='slab',tone='f8f4ea',pitch=.17,storey=.2),'Tróia • torre',x,d,float(duna(np.array([x]),np.array([d]),np.array([w0]))[0])-.1,.25,haze=.12)
    b = city_parts()
    b.block(0.,.55,.06,4.6,.12,.05,'cdb58c')
    b.block(0.,-.9,-.02,5.4,.42,.36,'d9cbae')               # the mole, with a light at its end
    b.block(-2.48,-.1,-.04,.42,1.9,.36,'d9cbae')
    b.vertical(2.45,-.9,.16,.62,.1,'f4f0e6',n=8)
    b.vertical(2.45,-.9,.62,.8,.12,'3a9a62',.03,n=8)
    for i in range(18):
        u, v = -2.1+.25*i, .3+.5*(i%2)
        b.tube((u,v,0.),(u,v,.9+.25*sin(1.7*i)),.016,'f7f3ea',n=4)
        b.block(u,v,.06,.13,.42,.13,('fbf8f2','fbf8f2','4a7fb0')[i%3])
    x, d = no_mar(-18.2,24.6)
    bd.put(b,'Marina de Tróia',x,d,mar(d)-.02,.1,haze=.05)


# --- Light at night --------------------------------------------------------------------------

def holofotes():
    """Floodlights on the walls of the fort, on the market hall and on the monastery, and small lamps along the road up the hill."""
    f = Frame('Holofotes')
    for i,w in ((8,34.),(9,44.),(10,54.),(11,56.),(0,60.),(1,54.),(2,44.),(3,30.)):
        # One lamp for every wall that shows, near its foot and turned up.
        a, b = estrela[i], estrela[(i+1)%len(estrela)]
        long = hypot(b[0]-a[0],b[1]-a[1])
        n = (b[1]-a[1])/long, (a[0]-b[0])/long
        x, d = .5*(a[0]+b[0]), .5*(a[1]+b[1])
        at = x+2.5*n[0], d+2.5*n[1]
        luz(f,'Holofote do forte',(*at,max(chao(*at),chao(x+n[0],d+n[1]))+.75),w,.4,'ffbe78',(x,d,5.9),evening=0.)
    for x,d,tx,td,w in ((-2.6,5.6,-1.4,8.2,12.),(2.1,4.5,2.1,7.2,12.),(6.2,7.2,3.6,9.4,14.)):
        luz(f,'Holofote da bateria',(x,d,topo(d)+.3),w,.25,'ffbe78',(tx,td,patio-.2),evening=0.)
    luz(f,'Luz da porta',(6.05,5.35,5.1),4.,.12,'ffc27c')
    luz(f,'Luz da capela',(-.2,8.3,patio+.75),8.,.15,'ffd094',(-.15,9.7,patio+.65))
    luz(f,'Luz do governador',(2.2,9.6,patio+.95),7.,.15,'ffc987',(2.4,10.8,patio+.55))
    luz(f,'Luz da bandeira',(2.2,7.4,patio+.25),8.,.1,'fff0d0',(2.6,7.8,patio+2.05),evening=0.)
    for x in (13.8,16.9,20.):
        luz(f,'Luz do mercado',(x,-8.1,.9),12.,.25,'ffc27c',(x,-6.7,1.7))
    x, d = mosteiro_at
    luz(f,'Luz do mosteiro',(x-.9,d-4.3,1.9),44.,.4,'ffc684',(x-.1,d-1.7,2.3))
    luz(f,'Luz do mosteiro',(x-4.6,d+.4,2.2),36.,.4,'ffc684',(x-1.2,d+1.4,2.1))
    luz(f,'Luz do claustro',(x+3.2,d-4.,1.6),16.,.3,'ffcf96',(x+3.4,d-1.4,1.5))
    f = Frame('Candeeiros da subida')
    for line,ks,side in ((subida,(.1,.27,.43,.6,.76,.9),-.52),(marginal,(.16,.34,.52,.72),.58)):
        for k in ks:
            x, d = beside(line[int(k*(len(line)-1))],side)
            g = f.child(x,d,chao(x,d)-.02)
            g.tube((0.,0.,0.),(0.,0.,.78),.016,'Ferro',.012,n=5)
            g.lump(0.,0.,.82,.045,.045,.055,'Lanterna',n=7,bands=4)
            luz(g,'Candeeiro da subida',(0.,-.05,.7),3.4,.08,'ffc27c')


# ---------------------------------------------------------------------------------------------

rng = Random(1082)
group('09  •  Arrábida')
serras(rng)
ao_largo()
group('10  •  Rio Sado')
sado()
terras()
restinga()
group('11  •  Forte de São Filipe')
forte(rng)
encosta(rng)
group('12  •  Doca dos Pescadores')
frota(rng)
molhe_sul(rng)
aprestos(Random(613))
frente_de_agua(rng)
group('13  •  Setúbal')
mercado(rng)
mosteiro(rng)
bairro(rng)
cidade(rng)
vinhedo(rng)
group('14  •  Costa')
outao()
costa(rng)
pinhal(rng)
holofotes()
haze(['Encosta','Duna'],18.,96.,.34)
haze(['%s %d'%(k,i) for k in ('Mato','Vinha') for i in range(7)],30.,96.,.3)
finish()
sc.objects['Bandeira de Portugal']['breeze'] = 1.
for name in ('Golfinhos',):
    sc.objects[name].data.shade_smooth()

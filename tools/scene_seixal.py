"""Seixal. The painted sailing barges of the Tagus in the bay, from above the boatyard of Arrentela towards the north-north-west (bearing about 337 degrees).

West is on the left, with the evening sun. From there to the right: the marsh of Corroios with its tide mill, the sand spit of Ponta dos Corvos,
Almada with Cristo Rei and the 25 de Abril bridge, the hills of Lisbon beyond the Tagus, old Seixal on its point of land, the windmills of Barreiro
and the Vasco da Gama bridge. The blast furnace of Paio Pires lies behind the viewer.

The frame holds some 80 degrees of the horizon, a little over half a metre to the degree: São Jorge 6 degrees right of the axis, the dome of Santa Engrácia 11,
the Praça do Comércio 3, Estrela 6 left, Cacilhas 10, Cristo Rei 26. Liberties: the red bridge stands 4 degrees nearer to the middle and is seen
more from the side, the mill (45 left), the Vasco da Gama bridge (42 right) and the windmills (50 right) are moved into the frame, the waterfront of
Seixal is turned some 20 degrees towards the viewer, and heights on the horizon are drawn about three times too large. Guesses, because no source
was found: the size of the church, where it faces and which side its belfry is on, the height of the mill, and the colours of houses, hulls and sails.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_details import ground_patch
from city_kit import city_pantiles, city_paving
from civic import tricolour
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 12.5, 4.4
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
mare, linha, norte = -.95, .442, 64.          # height of the tide, where the Tagus ends in the frame, depth of the far bank
_queda = lens.recede(6.,mare,norte,linha)


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Cal','f9f5ec','e0d9ca'), ('Cal velha','efe7d8','cabfaa'), ('Creme','f3e2ba','d6bd8b'), ('Ocre','e9b54c','c28d38'), ('Rosa velho','e2a090','bb7a69'), ('Rosa','f0bcab','d29483'), ('Azul pálido','bdd5e2','92b3c6'),
        ('Azul anil','5d93c4','40709d'), ('Verde água','bdd4bf','8fae95'), ('Terracota','cf7450','a4533a'), ('Lioz','ece1cb','c7b697'), ('Muralha','b0a188','7b6d55'), ('Muralha molhada','625f49','3e4031'),
        ('Lajedo','ddd0b7','baa988'), ('Empedrado','b3a792','877b69'), ('Terra','c9a876','9c7a4e'), ('Relva','8ca657','63813e'), ('Casca','7d5e46','4e3a2b'), ('Madeira','a5764f','6c4830'), ('Tábua','c39c6d','92703f'),
        ('Tábua velha','a08f79','72634f'), ('Beiral','f2e8d5','cbbb9e'), ('Ferrugem','a4583c','6f3524'), ('Chapa','bcc2c3','8d9598'), ('Breu','2b2a2e','18181b'), ('Obra viva','943c2c','65281f'), ('Convés','cba372','9a7543'),
        ('Tijolo','b86b4f','8c4c38')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.01))
city_paving(material('Lajedo'),.34,.34,radians(40.))
city_paving(material('Muralha'),.5,.2)
for name,tone,shade in (('Telha','c96540','9b472c'), ('Telha clara','d98658','b05d3b'), ('Telha velha','aa5b3f','7d3e2b')):
    city_pantiles(name,tone,shade,rib=.12,course=.09)
for name,tone in (
        ('Branco','fcf9f2'), ('Encarnado','cf2f28'), ('Azul','2168b0'), ('Azul claro','6cb6dc'), ('Azul escuro','1f3b62'), ('Verde','1f8055'), ('Verde claro','7cc08a'), ('Verde escuro','23493b'), ('Amarelo','f8c531'),
        ('Laranja','f07d2a'), ('Rosa forte','e0628a'), ('Lilás','9e8fc6'), ('Turquesa','3ab4ae'), ('Preto','26262b'), ('Cinza','b8b7b1'), ('Cinza escuro','5b5f66'), ('Pele','dba078'), ('Pele morena','ab7350'), ('Pele clara','edbb98'),
        ('Cabelo','3a2a22'), ('Cabelo claro','a8804e'), ('Palha','e6cd92'), ('Borracha','2a2a2e'), ('Porta','6a4631'), ('Sombra','3b332d'), ('Cabo','c9b48c'), ('Flamingo','f6b2aa'), ('Flamingo vivo','ec6f6b'), ('Pena branca','fbf7ef'),
        ('Pena preta','2c2a2e')):
    surface(name,tone,.55)
surface('Ferro','2e3335',.42,.4)
surface('Inox','c8cdce',.28,.6)
surface('Mastro','d08f4e',.45,texture=('b17238',(5.,5.,.8),.003))
surface('Lanterna','ffd693',.32,glow=6.)
surface('Luz branca','fff0cc',.3,glow=8.)
surface('Luz vermelha','ff3a2c',.32,glow=6.)
surface('Luz verde','36e79a',.32,glow=5.)
# Sails let some of the light through. The strips of cloth differ a little.
for name,tone,shade in (('Vela tinta','a14a32','8b3c28'), ('Vela tinta 2','934029','7f3522'), ('Vela tinta 3','ab553a','95442d'), ('Vela crua','f7efdc','e6d9bd'), ('Vela crua 2','efe4cb','dccdae'), ('Vela crua 3','fbf6ea','ebe0c9')):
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
        ('Oliveira',('3f4f38','55664a','6d7d5c','85946f','9faa84','b7be9a','ccd0b2')),
        ('Plátano',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Sapal',('48523a','5d6a42','78824a','929054','ab9b5c','c0a96a','d5bf88')),
        ('Buganvília',('7c2350','a02c62','c23b78','d95592','e87bab','f0a0c2','f6c3d8')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


def azulejo(name, base, tint, size=.17):
    """A tiled front: a star and a ring that repeat along any upright wall."""
    g = bd._Graph(surface(name,base,.3))
    geo = g.node('NewGeometry')
    P, N = geo.outputs['Position'], geo.outputs['True Normal']
    along = g.node('SeparateXYZ',g.node('VectorMath',N,P,operation='CROSS_PRODUCT').outputs[0]).outputs[2]
    a, b = (g.math('ABSOLUTE',g.math('SUBTRACT',g.math('FRACT',g.math('DIVIDE',v,size)),.5)) for v in (along,g.node('SeparateXYZ',P).outputs[2]))
    star, ring = g.math('ADD',a,b), g.math('SQRT',g.math('ADD',g.math('MULTIPLY',a,a),g.math('MULTIPLY',b,b)))
    mark = g.math('MAXIMUM',g.math('LESS_THAN',star,.17),g.math('LESS_THAN',g.math('ABSOLUTE',g.math('SUBTRACT',ring,.4)),.07))
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',mark,.85),color(base),color(tint)))


azulejo('Azulejo azul','e9eef0','3c78b4')
azulejo('Azulejo verde','e6eee0','3f8f66')
azulejo('Azulejo amarelo','f4e9c8','d69a2e')


def mar_largo():
    """Portuguese pavement with waves of dark stone. The mesh says how far along and across a point lies."""
    g = bd._Graph(surface('Calçada portuguesa','efe7d6',.75))
    s, r = (g.node('Attribute',attribute_name=label).outputs['Fac'] for label in ('Corrida','Largura'))
    wave = g.math('MULTIPLY',g.math('SINE',g.math('MULTIPLY',s,2*pi/.86)),.1)
    dark = g.math('LESS_THAN',g.math('FRACT',g.math('DIVIDE',g.math('ADD',r,wave),.36)),.36)
    g.set(g.bs.inputs['Base Color'],g.blend(dark,color('efe7d6'),color('6f6a68')))


mar_largo()


def vidro(rng, warm=False):
    return vidros[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- Scale and frames ------------------------------------------------------------------------

def ease(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


_ds = np.arange(-90.,150.,.2)
_rio = np.array([_queda(float(d)) for d in _ds])


def rio(d):
    """Level of the water at a depth. It falls away towards the horizon."""
    return np.interp(d,_ds,_rio) if np.ndim(d) else float(np.interp(d,_ds,_rio))


def medida(d):
    """Metres of the model for a real metre at a depth. Things shrink faster than the lens would have them."""
    return float(np.interp(d,(-60.,-20.,6.,13.,20.,30.,40.,52.,64.),(.43,.43,.42,.33,.28,.2,.15,.1,.072)))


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

    def tube(self, a, b, radius, mat, end=None, n=7):
        p, q = self.p(*a), self.p(*b)
        along = (q-p).normalized()
        side = along.cross(self.d if abs(along.dot(self.z)) > .72*self.k else self.z).normalized()
        other = along.cross(side)
        v = [base+(cos(2*pi*i/n)*side+sin(2*pi*i/n)*other)*w*self.k for base,w in ((p,radius),(q,radius if end is None else end)) for i in range(n)]
        self.parts.add(v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],mat)

    def beam(self, a, b, width, depth, mat):
        super().beam(a,b,width*self.k,depth,mat)


def lugar(f, x, d, z=0.):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,z)
    return C*p.x-S*p.y, S*p.x+C*p.y, p.z


def visivel(f):
    """True if the front of a frame can be seen from the camera."""
    return -f.d.normalized().dot(xyz(0.,1.,0.)) < .06


def virado(f, points):
    """The points of a face, turned so that it looks at the camera."""
    a, b, c = (f.p(*p) for p in points[:3])
    return points if (b-a).cross(c-a).dot(xyz(0.,-1.,.22)) > 0. else points[::-1]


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


def lathe(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    loft(f,[[(r*cos(phase+2*pi*i/n),r*sin(phase+2*pi*i/n),z) for i in range(n)] for z,r in levels],mat,lid)


def curve(points, step):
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
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


def beside(p, r):
    """A point r metres to the left of a sampled line. Along the quay of Seixal that is inland."""
    return p[0]-r*sin(p[2]), p[1]+r*cos(p[2])


def luz(f, name, at, watts, radius, tone, toward=None, **share):
    """A lamp with its own hours, given as shares of its power by phase."""
    ob = lamp(name,f.p(*at),watts,radius,tone,f.p(*toward) if toward else None)
    ob.visible_glossy = False
    for frame,phase in moments:
        key(ob.data,'energy',watts*(dict(dawn=.3,day=0.,evening=.14,dusk=.8,night=1.)|share)[phase],frame)


# --- Shores ----------------------------------------------------------------------------------

def contorno(points, rough=0., seed=1, step=.35):
    """A closed, smooth outline. rough breaks up the line as tide and rain do."""
    p = np.array(curve(list(points)+[points[0]],step)[:-1])
    out = rough*bd._fractal(.55*p[:,0],.55*p[:,1],seed,4,.6)
    return np.stack((p[:,0]+out*np.sin(p[:,2]),p[:,1]-out*np.cos(p[:,2])),1)


def dentro(loop, X, D):
    """Metres from an outline, positive inside."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    px, pd = loop.T
    qx, qd = np.roll(px,-1), np.roll(pd,-1)
    level = np.where(np.abs(qd-pd) < 1e-9,1e-9,qd-pd)
    out = np.empty(X.size)
    for k in range(0,X.size,5000):
        x, d = X.ravel()[k:k+5000,None], D.ravel()[k:k+5000,None]
        i = np.argmin((x-px)**2+(d-pd)**2,axis=1)
        near = np.full(len(x),1e9)
        for j in (i-1,i):
            u, v = qx[j]-px[j], qd[j]-pd[j]
            t = np.clip(((x[:,0]-px[j])*u+(d[:,0]-pd[j])*v)/np.maximum(1e-9,u*u+v*v),0.,1.)
            near = np.minimum(near,np.hypot(x[:,0]-px[j]-t*u,d[:,0]-pd[j]-t*v))
        inside = np.count_nonzero(((pd > d) != (qd > d)) & (x < px+(qx-px)*(d-pd)/level),axis=1)%2
        out[k:k+5000] = np.where(inside,near,-near)
    return out.reshape(X.shape)


# The quay of Seixal from the point to the ferry, with the land on the left of the line.
cais = curve([(3.1,17.6),(2.2,15.9),(2.1,14.2),(3.3,12.2),(5.6,10.4),(9.8,7.5),(15.2,1.8),(22.2,-6.2),(30.4,-15.2),(42.,-26.)],.25)
vila = np.array([p[:2] for p in cais]+[p[:2] for p in curve([(62.,-26.),(60.,-14.),(46.,-3.4),(37.,4.),(29.6,10.8),(23.4,16.4),(17.,20.2),(11.,21.6),(6.4,21.),(4.2,19.6),(3.2,17.9)],.35)[1:-1]])
arrentela = contorno([(64.,-70.),(-3.4,-70.),(-3.6,-60.),(-2.2,-51.),(.6,-43.),(4.6,-35.6),(9.4,-29.6),(15.,-25.),(22.,-21.6),(31.,-19.4),(64.,-19.)],.22,3)
lodo = contorno([(-40.,-70.),(-5.6,-70.),(-5.,-60.),(-4.4,-50.),(-6.2,-40.),(-4.8,-33.),(-6.6,-26.),(-8.4,-20.),(-6.6,-14.),(-5.2,-8.6),(-4.7,-4.4),(-5.7,-1.5),(-8.4,.4),(-12.5,2.6),(-17.,4.2),(-40.,4.6)],.75,5)
amora = contorno([(-44.,-21.),(-25.,-17.5),(-19.5,-13.5),(-17.6,-8.5),(-17.9,-3.),(-19.4,1.6),(-23.,3.6),(-44.,4.4)],.2,7)
sapal = contorno([(-44.,8.),(-26.,7.2),(-21.,7.9),(-19.4,10.2),(-18.8,12.9),(-15.5,13.4),(-12.3,12.8),(-11.9,10.2),(-10.8,9.7),(-9.9,12.),(-10.9,15.),(-9.6,18.),(-11.,21.),(-16.,22.5),(-44.,23.)],.9,9)
corvos = contorno([(-46.,25.),(-20.,25.4),(-13.,26.2),(-8.,26.6),(-4.,26.4),(-1.7,26.8),(-.9,27.6),(-1.8,28.7),(-5.,29.2),(-9.,29.6),(-13.,30.4),(-15.,31.2),(-46.,33.)],.3,11)

barreiro = contorno([(20.4,50.4),(21.4,48.4),(24.,46.8),(30.,45.6),(52.,45.),(52.,54.),(28.,53.6),(23.,52.8)],.25,13)


def ao_cais(X, D):
    """Metres inland from the quay of Seixal."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    p = np.array(cais)
    i = np.argmin((X.reshape(-1,1)-p[:,0])**2+(D.reshape(-1,1)-p[:,1])**2,axis=1).reshape(X.shape)
    return (D-p[i,1])*np.cos(p[i,2])-(X-p[i,0])*np.sin(p[i,2])


def terreiro(X, D):
    """The ground of the old town: level behind the quay, rising a little, then down to the strand on the other side."""
    return -.05+.05*np.clip(ao_cais(X,D)-2.6,0.,8.)*ease((dentro(vila,X,D)-.2)/3.)-.55*ease(1.-dentro(vila,X,D)/1.6)*(ao_cais(X,D) > 3.)


def largo(x, d):
    return float(terreiro(np.array([x]),np.array([d]))[0])


# Tidal creeks of the flats as (points, width at the mouth).
regos = [(curve(points,.4),wide) for points,wide in (
    ([(-4.4,-21.4),(-7.6,-19.4),(-10.4,-22.),(-13.8,-19.8),(-17.8,-22.6),(-22.,-20.6),(-27.,-23.)],.62),
    ([(-10.4,-22.),(-11.8,-26.2),(-15.4,-28.4),(-20.,-27.4)],.36), ([(-13.8,-19.8),(-14.6,-16.4),(-18.2,-15.2),(-23.,-17.2)],.32),
    ([(-4.6,-37.4),(-8.6,-35.4),(-12.,-38.6),(-16.8,-35.6),(-24.,-38.4)],.7), ([(-8.6,-35.4),(-9.4,-31.6),(-13.4,-31.)],.3),
    ([(-4.6,-7.4),(-7.6,-9.4),(-11.2,-7.9),(-15.2,-10.2),(-20.4,-8.6)],.42), ([(-11.2,-7.9),(-12.,-4.6),(-15.6,-3.2)],.26))]


def fundura(X, D):
    """1 in the middle of a creek, 0 beside it."""
    out = np.zeros(X.shape)
    for line,wide in regos:
        for i,(x,d,_) in enumerate(line):
            out = np.maximum(out,np.exp(-((X-x)**2+(D-d)**2)/(wide*(1.-.62*i/len(line)))**2))
    return out


def raso(loop, high, wide, seed, creeks=0., scale=.3):
    """Ground that rises out of the water, high metres over its outline after wide metres. Creeks wind through it."""
    def height(X, D):
        w = dentro(loop,X,D)
        z = high*ease(w/wide)+.25*high*bd._fractal(.8*X,.8*D,seed,4)*ease(w/wide)+.5*np.minimum(0.,w)
        if creeks:
            line = np.abs(bd._fractal(scale*X+.4*bd._fractal(.6*X,.6*D,seed+2,3),scale*D,seed+1,2))
            z -= creeks*ease(1.-line/.055)*ease((w+.3)/1.)
        if loop is lodo:
            z -= .34*fundura(X,D)
        return rio(D)+z
    return height


altura = dict(arrentela=raso(arrentela,.75,3.2,21),lodo=raso(lodo,.085,1.2,23,.2,.16),amora=raso(amora,.8,2.4,25),sapal=raso(sapal,.13,.6,27,.3,.24),corvos=raso(corvos,.3,1.6,29),barreiro=raso(barreiro,.16,1.2,31))


def chao(land, x, d):
    return float(altura[land](np.array([float(x)]),np.array([float(d)]))[0])


def tinta(name, low, high, looks, wet=None, grain=(1.7,1.7,1.7)):
    """Ground of two tones mottled into each other. Others grow over it where a number of the mesh says so."""
    g = bd._Graph(surface(name,low,.92))
    def tones(a, b, scale):
        return g.blend(g.node('MapRange',g.noise(1.,5.,scale),.36,.64).outputs[0],color(a),color(b))
    def cover(label, scale, soft=.13, wild=.9):
        share = g.math('MULTIPLY_ADD',g.noise(1.,4.,scale),wild,g.node('Attribute',attribute_name=label).outputs['Fac'])
        return g.node('MapRange',share,.5*wild+.5-soft,.5*wild+.5+soft).outputs[0]
    out = tones(low,high,grain)
    for label,a,b,scale in looks:
        out = g.blend(cover(label,scale),out,tones(a,b,tuple(2.3*s for s in scale)))
    if wet:
        share = cover('Molhado',(1.6,1.6,1.6))
        out = g.blend(share,out,color(wet))
        g.set(g.bs.inputs['Roughness'],g.math('MULTIPLY_ADD',share,-.62,.9))
    g.set(g.bs.inputs['Base Color'],out)


def solo(name, land, loop, mat, box, step, fields):
    """A piece of natural ground as an even grid. It runs on below the water round its outline."""
    x0, x1, d0, d1 = box
    xs, ds = np.arange(x0,x1+step,step), np.arange(d0,d1+step,step)
    X, D = np.meshgrid(xs,ds,indexing='ij')
    w, Z = dentro(loop,X,D), altura[land](X,D)
    n = len(ds)
    use = np.zeros((len(xs)-1,n-1),bool)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= w[i:len(xs)-1+i,j:n-1+j] > -.45
    use &= np.abs(X[1:,1:]) < np.array([lens.reach(d)+2.5 for d in ds[1:]])
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    ob = mesh(name,[xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],Z.ravel()[used]),1).tolist()],back.reshape(-1,4).tolist(),mat,True)
    for label,values in fields(X,D,w,Z-rio(D)).items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel()[used].astype(np.float32))


def terras():
    """The flats at low tide, the marsh, the sand spit and the two near banks."""
    tinta('Lodo','8d7f69','a5957a',(('Verde','6f7b45','98985a',(1.1,1.1,1.1)),('Areia','cdb488','e2cda3',(.8,.8,.8))),'5a5449')
    tinta('Prado do sapal','8a8a4e','ab9a5a',(('Verde','65753f','87954c',(.8,.8,.8)),('Salicórnia','a8614a','c08a5c',(1.4,1.4,1.4))),'6b6048',(2.6,2.6,2.6))
    tinta('Areal','ecd6a6','dcc08a',(('Verde','8d9654','b0ac6a',(1.2,1.2,1.2)),),'b99c70')
    tinta('Margem','c4a878','a98f66',(('Verde','74904a','98a75a',(.7,.7,.7)),('Laje','c9bda6','b3a58c',(.5,.5,.5))),'6a5e4c')
    wild = lambda X,D,seed,scale: np.clip(.5+1.2*bd._fractal(scale*X,scale*D,seed,4),0.,1.)
    solo('Shore','lodo',lodo,'Lodo',(-40.,-3.,-66.,6.),.3,
         lambda X,D,w,h: dict(Verde=.95*ease((w-3.2)/4.)*wild(X,D,41,.3)+.5*ease((D+2.)/3.)*ease((-13.-X)/4.),Areia=.75*ease((h-.05)/.08)*wild(X,D,43,.22),Molhado=ease((.055-h)/.05)))
    solo('Bank','sapal',sapal,'Prado do sapal',(-44.,-8.,6.,24.),.3,
         lambda X,D,w,h: dict(Verde=wild(X,D,45,.35),Salicórnia=.9*ease((1.5-w)/1.5)*wild(X,D,47,.6),Molhado=ease((.04-h)/.05)))
    solo('Fine shingle','corvos',corvos,'Areal',(-46.,0.,24.,34.),.3,
         lambda X,D,w,h: dict(Verde=.9*ease((w-.9)/.9)*wild(X,D,49,.6),Molhado=ease((.06-h)/.06)))
    solo('Gravel','barreiro',barreiro,'Areal',(19.,52.,44.,55.),.4,
         lambda X,D,w,h: dict(Verde=.8*ease((w-1.2)/1.)*wild(X,D,57,.6),Molhado=ease((.04-h)/.04)))
    solo('Canal bank','amora',amora,'Margem',(-44.,-16.,-23.,6.),.4,
         lambda X,D,w,h: dict(Verde=.9*ease((w-1.2)/1.5)*wild(X,D,51,.4),Laje=0.*w,Molhado=ease((.1-h)/.08)))
    solo('Worked earth','arrentela',arrentela,'Margem',(-6.,58.,-66.,-17.),.4,
         lambda X,D,w,h: dict(Verde=1.1*ease((w-1.6)/2.)*(.45+.55*wild(X,D,53,.35))*np.maximum(ease((X-25.)/3.),ease((-36.5-D)/2.5)),Laje=.8*ease((w-1.5)/1.)*wild(X,D,55,.3)*(D > -37.),Molhado=ease((.12-h)/.1)))


# --- The bay and the Tagus -------------------------------------------------------------------

# What is under way, as (x, d, heading, length, strength of the wake).
rota = [(-4.75,4.6,-28.,8.6,.8), (.85,19.4,157.,4.2,.6), (23.4,43.4,196.,2.4,.8), (4.6,55.,8.,1.8,.6), (4.4,.4,196.,2.1,.3), (3.75,37.,18.,1.35,.5), (-2.4,50.,165.,1.05,.4)]
treino = ((2.65,-8.3,24.,'Amarelo','Azul escuro',1),(.54,-12.1,26.,'Turquesa','Branco',-1),
          (-1.44,-16.3,23.,'Encarnado','Amarelo',1))


def tejo_material():
    """Deep blue in the channel, green over the flats, with lanes of wind, foam and the path of the low sun."""
    g = bd._Graph(material('Fjord'))
    tree, bs = g.nt, g.bs
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.26),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('174f6b'), color('38809c')
    field = lambda label: g.node('Attribute',attribute_name=label).outputs['Fac']
    grain = lambda scale,low,high: g.node('MapRange',g.noise(1.,2.8,scale),low,high).outputs[0]
    place = g.node('NewGeometry').outputs['Position']
    along = [g.node('VectorMath',place,tuple(k*v for v in xyz(*axis)),operation='DOT_PRODUCT').outputs['Value'] for axis,k in (((1.,0.,0.),1.5),((0.,1.,0.),4.6))]
    glint = g.node('MapRange',g.node('TexNoise',g.node('CombineXYZ',*along).outputs[0],None,1.,2.2,.55).outputs[0],.5,.68).outputs[0]
    # The sheet falls towards the horizon but mirrors the sky as level water does.
    level = g.node('VectorMath',g.node('Attribute',attribute_name='Queda').outputs['Vector'],tuple(xyz(0.,1.,0.)),g.node('NewGeometry').outputs['Normal'],operation='MULTIPLY_ADD')
    g.set(tree.nodes['Bump'].inputs['Normal'],g.node('VectorMath',level.outputs[0],operation='NORMALIZE').outputs[0])
    out = ramp.outputs[0]
    for label,tone in (('Baixio','8fae8c'),('Vento','6bb4d8')):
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
    """White water behind whatever is under way."""
    out = np.zeros(X.shape)
    for x,d,turn,l,power in rota:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        back = np.maximum(0.,-s-.3*l)
        arms = np.exp(-((np.abs(v)-.11*l-.15*(back+.2*l))/(.07+.03*back))**2)*np.exp(-back/(.6*l))*(s < .42*l)
        trail = np.exp(-(v/(.05+.06*l+.05*back))**2)*np.exp(-back/(.9*l))*(s < -.4*l)
        bow = np.exp(-(((np.hypot((s-.4*l)/.12,v/.1))/l)-.4)**2/.05)*(s > .3*l)
        out = np.maximum(out,power*np.maximum(np.maximum(.75*arms,trail),.7*bow))
    # Long narrow wakes widening behind the racing shells.
    for x,d,turn,*_ in treino:
        a = radians(turn)
        back = -(X-x)*cos(a)-(D-d)*sin(a)
        across = abs((D-d)*cos(a)-(X-x)*sin(a))
        astern = np.maximum(0.,back-2.1)
        foam = np.exp(-((across-.17-.15*astern)/(.15+.025*astern))**2)
        out = np.maximum(out,.93*foam*np.exp(-astern/3.)*(back > -1.9))
    return out


def fileiras(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def tejo():
    """One sheet of water from the viewer to the quays of Lisbon, with its shallows and the path of the sun."""
    tejo_material()
    rows = fileiras((-70.,-34.,.8),(-34.,14.,.3),(14.,40.,.5),(40.,norte+.9,.8))
    t = np.linspace(-1.,1.,171)[:,None]
    X = np.array([lens.reach(d)+3. for d in rows])*t
    D = np.broadcast_to(rows,X.shape)
    calm = np.interp(D,(-20.,20.,50.),(1.,.5,.15))
    Z = calm*(.012*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.008*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    w = {name:dentro(loop,X,D) for name,loop in dict(vila=vila,arrentela=arrentela,lodo=lodo,amora=amora,sapal=sapal,corvos=corvos,barreiro=barreiro).items()}
    low = np.max([np.exp(-np.maximum(0.,-w[name])/reach)*share for name,reach,share in (('lodo',1.5,.85),('sapal',1.2,.7),('corvos',1.1,.7),('barreiro',1.,.6),('amora',1.,.6),('arrentela',1.2,.6),('vila',.7,.25))],0)
    wild = np.clip(.5+.9*bd._fractal(.5*X,.5*D,41,3),0.,1.)
    edge = np.max([np.exp(-((w[name]+.12)/.1)**2) for name in ('lodo','corvos','arrentela')],0)
    foam = np.maximum(.35*wild*edge,esteiras(X,D))
    tide = bd._fractal(.07*X+.02*D,.42*D-.06*X,47,4)
    away = np.clip((D-4.)/50.,0.,1.)
    scale = np.array([lens.scale(d,rio(d)) for d in rows])
    fields = dict(Espuma=foam,Baixio=.8*low*(.6+.4*wild),Vento=np.clip(.08+.5*np.clip(.5+1.3*tide,0.,1.)*(.35+.65*away)+.2*away,0.,.7),
                  **{label:np.exp(-((X*scale-at)/(.8+.03*np.maximum(0.,-14.-D)))**2)*np.interp(D,(-70.,-26.,-8.,30.),(.3,.9,1.,1.)) for label,at in (('Sol',sunset),('Alba',sunrise))})
    dry = np.zeros(X.shape,bool)                                       # no water below the ground that stays well above it
    for name,margin in (('vila',.7),('arrentela',2.2),('amora',2.),('corvos',1.2)):
        dry |= w[name] > margin
    n = X.shape[1]
    use = np.zeros((X.shape[0]-1,n-1),bool)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= ~dry[i:X.shape[0]-1+i,j:n-1+j]
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = np.stack((X.ravel(),D.ravel(),(rio(D)+Z).ravel()),1)[used].tolist()
    ob = mesh('Tejo',[xyz(*p) for p in points],back.reshape(-1,4).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel()[used].astype(np.float32))
    slope = np.array([(rio(d+.2)-rio(d-.2))/.4 for d in rows])
    fall = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3)).reshape(-1,3)[used]
    ob.data.attributes.new('Queda','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())


# --- People, birds and trees -----------------------------------------------------------------

roupa = 'Branco','Branco','Encarnado','Azul','Azul claro','Verde','Amarelo','Laranja','Rosa forte','Turquesa','Lilás','Azul escuro','Creme'


def pessoa(f, rng, h=1.72, sit=False, hat=None, cloth=None):
    """Somebody in real metres, looking towards -d."""
    h *= rng.uniform(.92,1.06)
    cloth, legs = cloth or rng.choice(roupa), rng.choice(('Azul escuro','Azul escuro','Creme','Porta','Azul'))
    skin, step = rng.choice(('Pele','Pele','Pele clara','Pele morena')), rng.uniform(.02,.1)*h
    if sit:
        f = f.child(0.,0.,-.24*h)
    for s in (-1,1):
        if sit:
            f.line([(s*.06*h,0.,.5*h),(s*.07*h,-.24*h,.48*h),(s*.07*h,-.25*h,.24*h)],.05*h,legs,n=4)
        else:
            f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.47*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.78*h),(s*.15*h,-.06*h-s*step,.5*h),.032*h,cloth if h > 1.6 else skin,.026*h,n=4)
    f.tube((0.,0.,.44*h),(0.,0.,.81*h),.1*h,cloth,.125*h,n=6)
    f.lump(0.,0.,.905*h,.062*h,.068*h,.085*h,skin,n=6,bands=3)
    if hat or rng.random() < .25:
        f.tube((0.,0.,.94*h),(0.,0.,.955*h),.13*h,hat or 'Palha',n=8)
        f.tube((0.,0.,.95*h),(0.,0.,1.02*h),.075*h,hat or 'Palha',.06*h,n=7)
    else:
        f.lump(0.,.03*h,.935*h,.066*h,.058*h,.07*h,rng.choice(('Cabelo','Cabelo','Cabelo claro','Cal')),n=6,bands=3)


def flamingo(f, feeding=False, h=1.45):
    f.lump(0.,0.,.6*h,.19*h,.085*h,.1*h,'Flamingo',n=7,bands=4)
    f.lump(-.09*h,0.,.6*h,.15*h,.09*h,.07*h,'Flamingo vivo',n=6,bands=3)
    for s in (-1,1):
        f.tube((.01*h,s*.03*h,.54*h),(.03*h+s*.03*h,s*.035*h,-.04*h),.016*h,'Flamingo vivo',n=3)
    neck = [(.15*h,0.,.62*h),(.26*h,0.,.55*h),(.3*h,0.,.34*h),(.27*h,0.,.14*h),(.33*h,0.,.06*h)] if feeding else [(.14*h,0.,.63*h),(.25*h,0.,.68*h),(.21*h,0.,.82*h),(.21*h,0.,.96*h),(.28*h,0.,1.02*h)]
    f.line(neck,.03*h,'Flamingo',n=4)
    x, _, z = neck[-1]
    f.lump(x,0.,z,.05*h,.035*h,.035*h,'Flamingo',n=5,bands=2)
    f.tube((x+.03*h,0.,z-.005*h),(x+.1*h,0.,z-.05*h),.022*h,'Pena preta',.008*h,n=4)


def garca(f, h=.62):
    """A little egret."""
    f.lump(0.,0.,.55*h,.24*h,.1*h,.12*h,'Pena branca',n=6,bands=3)
    for s in (-1,1):
        f.tube((0.,s*.03*h,.46*h),(.03*h,s*.04*h,-.04*h),.018*h,'Pena preta',n=3)
    f.line([(.18*h,0.,.6*h),(.27*h,0.,.78*h),(.31*h,0.,.94*h)],.04*h,'Pena branca',n=4)
    f.tube((.33*h,0.,.96*h),(.58*h,0.,.92*h),.03*h,'Pena preta',.008*h,n=3)


def gaivota(f, l, bank):
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Pena branca',n=6,bands=3)
    for s in (-1,1):
        a, b, c, e, g = (.07*l,0.,.02*l), (-.09*l,0.,.02*l), (.08*l,s*.3*l,(.12+bank*s)*l), (-.05*l,s*.3*l,(.12+bank*s)*l), (-.06*l,s*.62*l,(.04+2.*bank*s)*l)
        f.face(virado(f,[a,b,e,c]),'Pena branca')
        f.face(virado(f,[c,e,g]),'Cinza')
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Pena branca',n=5,bands=2)


def pinheiro(x, d, z, h, rng, name='Pinus pinea • Ponta dos Corvos', count=7):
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
        crown.spray(q*cos(a),q*sin(a),h*(.9-.06*(q/r)**2)+rng.uniform(-.02,.02)*h,s,s,s*.42,'Pinheiro %d'%rng.choice((2,3,3,4)),rng,n=6)
    crown.finish_crown(first)


def arvore(x, d, z, h, rng, family='Plátano', name='Crown clusters • Seixal', count=6, slim=1., fruit=None):
    """A round, open crown on a short trunk."""
    f = Frame('Troncos',x,d,z-.04,rng.uniform(0.,360.))
    f.tube((0.,0.,0.),(.04*h,0.,.55*h),.036*h,'Casca',.024*h,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), .27*slim*h*sqrt((i+.2)/count)
        s = h*rng.uniform(.2,.27)*(6./count)**.3
        crown.spray(q*cos(a),q*sin(a),h*(.48+.36*(i+.5)/count),s*slim,s*slim,.85*s,'%s %d'%(family,rng.choice((1,2,3,4))),rng,n=6)
        for k in range(5 if fruit else 0):
            b = 2.4*k+a
            crown.lump(q*cos(a)+.88*s*cos(b),q*sin(a)+.88*s*sin(b),h*(.48+.36*(i+.5)/count)+rng.uniform(-.4,.4)*s,.06,.06,.06,fruit,n=5,bands=2)
    crown.finish_crown(first)


def palmeira(x, d, z, h, rng, name='Crown clusters • palmeiras', near=False):
    """A Canary palm: a stout trunk under a round head of arching fronds. Close by every leaflet is drawn."""
    f = Frame('Troncos',x,d,z-.03,rng.uniform(0.,360.))
    f.tube((0.,0.,0.),(0.,0.,.76*h),.04*h**.7,'Casca',.034*h**.7,n=7)
    g = f.child(0.,0.,.76*h,name=name)
    first = len(g.parts.faces)
    for i in range(34 if near else 0):
        a, lift = 2.39996*i, .95-1.5*(i/34.)
        r, tone = .42*h*rng.uniform(.9,1.1), rng.choice((1,2,3,3,4))
        at = lambda t: (r*t*cos(a)*cos(lift*.7),r*t*sin(a)*cos(lift*.7),r*(t*sin(lift)+.25*t-.8*t*t))
        for k in range(13):
            t, u = k/13., (k+1)/13.
            p, q = at(t), at(u)
            g.face([(p[0]-.008*h*sin(a),p[1]+.008*h*cos(a),p[2]),(p[0]+.008*h*sin(a),p[1]-.008*h*cos(a),p[2]),q],'Palma 1')
            if k < 2:
                continue
            n = .15*h*sin(pi*(.16+.78*t))**.7
            for m in (-1,1):
                tip = (p[0]-m*n*sin(a)+.55*n*cos(a),p[1]+m*n*cos(a)+.55*n*sin(a),p[2]-.42*n)
                e = tuple(p[j]+.8*(q[j]-p[j]) for j in range(3))
                g.face([p,e,tip] if m > 0 else [e,p,tip],'Palma %d'%min(6,tone+(k%3 == 0)))
    for i in range(0 if near else 19):
        a, lift = 2.39996*i, .8-1.25*(i/19.)
        r, mat = .4*h*rng.uniform(.85,1.1), 'Palma %d'%rng.choice((1,2,3,3,4))
        spine = [(r*t*cos(a)*cos(lift*.7),r*t*sin(a)*cos(lift*.7),r*(t*sin(lift)+.2*t-.75*t*t)) for t in (0.,.3,.6,.85,1.)]
        for k,(p,q) in enumerate(zip(spine,spine[1:])):
            u, v = (.04,.08,.07,.042,.006)[k]*h, (.04,.08,.07,.042,.006)[k+1]*h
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


# --- The barges of the Tagus -----------------------------------------------------------------

# Strokes of the painted letters, from point to point of a grid of 7 by 3.
traços = dict(A='00-32 32-60 11-51', B='00-02 02-52 52-51 01-61 61-60 60-00', D='00-02 02-42 42-61 61-40 40-00', E='60-00 00-02 02-62 01-41', I='30-32', L='02-00 00-60', M='00-02 02-31 31-62 62-60',
              O='10-50 50-61 61-52 52-12 12-01 01-10', R='00-02 02-62 62-61 61-01 31-60', S='00-60 60-61 61-01 01-02 02-62', X='00-62 02-60')


def letreiro(f, text, size, at, mat):
    """Painted capitals. at maps metres along and up to a point of the surface."""
    x = 0.
    for ch in text:
        if ch == ' ':
            x += .5*size
            continue
        for stroke in traços[ch].split():
            (a,b), (c,e) = [(x+int(q[0])*.11*size,int(q[1])*.5*size) for q in stroke.split('-')]
            n = max(1e-6,hypot(c-a,e-b))
            p, q = -(e-b)/n*.075*size, (c-a)/n*.075*size
            f.face(virado(f,[at(a-p,b-q),at(c-p,e-q),at(c+p,e+q),at(a+p,b+q)]),mat)
        x += .9*size
    return x


class Barca:
    """The hull of a barge in real metres, its bow towards +x and its water line at z = 0.

    pele() maps t from the stern to the bow and v from the water to the rail onto the planking.
    """
    def __init__(self, f, l, beam, mid=1.2, stern=.9, bow=2.9, rake=1.7, curl=.9, transom=.5, n=30, deep=.55):
        self.f, self.l, self.beam, self.mid, self.stern, self.bow, self.rake, self.curl, self.transom, self.deep = f, l, beam, mid, stern, bow, rake, curl, transom, deep
        self.ts = [1.-(1.-i/n)**1.35 for i in range(n+1)]

    def borda(self, t):
        """Height of the rail."""
        return self.mid+self.stern*max(0.,(.36-t)/.36)**2.+self.bow*max(0.,(t-.48)/.52)**2.5

    def meia(self, t):
        """Half the beam at the rail."""
        aft, fore = max(0.,(.4-t)/.4), max(0.,(t-.46)/.54)
        return .5*self.beam*(1.-(1.-self.transom)*aft**2.6)*max(0.,1.-fore**2.7)**.8

    def pele(self, t, v, s=-1, out=0.):
        aft, fore = max(0.,(.3-t)/.3), max(0.,(t-.46)/.54)
        z, b = self.borda(t), self.meia(t)
        w = b*(.9-.3*fore**1.6-.2*aft**1.5)
        q = max(0.,min(1.,v))
        y = w+(b-w)*q**.75
        x = self.l*(t-.5)-self.rake*(1.-q)**1.7*fore**2.2-self.curl*q**5*fore**5+.5*aft**2*(1.-q)
        return x+out*.8*fore**3, s*(y+out), v*z

    def faixa(self, t0, t1, v0, v1, mat, out=0., s=-1, n=None):
        """A painted strip on the planking."""
        n = n or max(1,round((t1-t0)*26))
        for i in range(n):
            a, b = t0+(t1-t0)*i/n, t0+(t1-t0)*(i+1)/n
            self.f.face(virado(self.f,[self.pele(a,v0,s,out),self.pele(b,v0,s,out),self.pele(b,v1,s,out),self.pele(a,v1,s,out)]),mat)

    def casca(self, strakes):
        """Planking, rail, deck and stem. strakes are (v, material) from the bottom up, each up to its v."""
        f = self.f
        for s in (-1,1):
            for a,b in zip(self.ts,self.ts[1:]):
                low = -.35
                for v,mat in strakes:
                    quad = [self.pele(a,low,s),self.pele(b,low,s),self.pele(b,v,s),self.pele(a,v,s)]
                    f.face(quad if s < 0 else quad[::-1],mat)
                    low = v
                p, q = self.pele(a,1.,s,.06), self.pele(b,1.,s,.06)
                e, g = ((x,y-s*min(abs(y),.2),z) for x,y,z in (p,q))
                top = [p,q,(*g[:2],g[2]+.04),(*e[:2],e[2]+.04)]
                f.face(top if s < 0 else top[::-1],'Tábua')
                inner = [e,g,(g[0],g[1],g[2]-self.deep-.07),(e[0],e[1],e[2]-self.deep-.07)]
                f.face(inner if s < 0 else inner[::-1],strakes[-1][1])
        for a,b in zip(self.ts[:-1],self.ts[1:]):
            y, w = max(0.,self.meia(a)-.12), max(0.,self.meia(b)-.12)
            u, v = self.pele(a,1.)[0], self.pele(b,1.)[0]
            z, q = self.borda(a)-self.deep, self.borda(b)-self.deep
            f.face([(u,-y,z),(v,-w,q),(v,w,q),(u,y,z)],'Convés')
        y = self.meia(0.)                                               # the stern
        for (v,mat),low in zip(strakes,[-.35]+[v for v,_ in strakes]):
            a, b = self.pele(0.,low), self.pele(0.,v)
            f.face([(a[0],-a[1],a[2]),(a[0],a[1],a[2]),(b[0],b[1],b[2]),(b[0],-b[1],b[2])],mat)

    def roda(self, tones, above=1.05, back=.5, wide=.17):
        """The stem post: it follows the planking and ends in a painted head above the rail."""
        line = [self.pele(1.,v)[::2] for v in (-.3,-.1,.1,.3,.5,.7,.85,1.)]
        x, z = line[-1]
        line += [(x-back*(k/3)**1.6,z+above*k/3) for k in (1,2,3)]
        for i,((a,b),(c,e)) in enumerate(zip(line,line[1:])):
            mat = tones[max(0,i-6)] if i > 5 else 'Breu'
            self.f.shape([(p,y,q) for p,q in ((a-.1,b),(a+.2,b),(c+.2,e),(c-.1,e)) for y in (-wide,wide)],((0,2,4,6),(7,5,3,1),(0,1,3,2),(2,3,5,4),(4,5,7,6),(6,7,1,0)),mat)

    def rosa(self, t, v, r, petal, s=-1):
        """A painted flower with its leaves."""
        def disc(dx, dz, r, mat, out, n=8):
            z = self.borda(t)
            self.f.face(virado(self.f,[self.pele(t+(dx+r*cos(2*pi*i/n))/self.l,v+(dz+r*sin(2*pi*i/n))/z,s,out) for i in range(n)]),mat)
        for a in (.5,2.6,3.9):
            disc(1.25*r*cos(a),1.1*r*sin(a),.5*r,'Verde',.03,5)
        for i in range(5):
            disc(.55*r*cos(1.257*i+.3),.55*r*sin(1.257*i+.3),.5*r,petal,.045,6)
        disc(0.,0.,.32*r,'Amarelo',.06,6)

    def verga(self, points, wide, mat, s=-1, out=.035):
        """A brush stroke through points (t, v)."""
        for (a,b),(c,e) in zip(points,points[1:]):
            za, zb = self.borda(a), self.borda(c)
            n = max(1e-6,hypot((c-a)*self.l,e*zb-b*za))
            p, q = -(e*zb-b*za)/n*wide*.5, (c-a)*self.l/n*wide*.5
            self.f.face(virado(self.f,[self.pele(a-p/self.l,b-q/za,s,out),self.pele(c-p/self.l,e-q/zb,s,out),self.pele(c+p/self.l,e+q/zb,s,out),self.pele(a+p/self.l,b+q/za,s,out)]),mat)


def vela(f, tack, clew, peak, throat, belly, tones, strips=9, n=7, foot=.35, reefs=(), rope='Cabo', side=(0.,-1.,0.)):
    """A sail between four corners, sewn from cloths that run along the leech. The wind fills it to one side."""
    a, b, c, e = (np.array(p,float) for p in (tack,clew,peak,throat))
    side, up = np.array(side), np.array((0.,0.,1.))
    def at(p, q, out=0.):
        base = (a+(b-a)*p)*(1.-q)+(e+(c-e)*p)*q
        full = sin(pi*min(1.,p*.92+.04))**.85*(1.-.55*q**2.2)*(.62+.38*sin(pi*min(1.,q+.25)))
        return base+side*(belly*full+out)+up*foot*sin(pi*p)*(1.-q)**3
    for i in range(strips):
        for j in range(n):
            quad = [tuple(at(p,q)) for p,q in ((i/strips,j/n),((i+1)/strips,j/n),((i+1)/strips,(j+1)/n),(i/strips,(j+1)/n))]
            if j == n-1 and np.allclose(c,e):
                quad = quad[:3]
            f.face(virado(f,quad),tones[i*7%len(tones)])
    edge = [at(k/12,0.) for k in range(13)]+[at(1.,k/8) for k in range(1,9)]
    f.line([tuple(p) for p in edge],.035,rope,n=4)
    f.line([tuple(at(0.,k/6)) for k in range(7)],.03,rope,n=4)
    for q in reefs:                                                    # reef bands with their points
        for i in range(2*strips):
            p0, p1 = i/(2.*strips), (i+1)/(2.*strips)
            f.face(virado(f,[tuple(at(p,r,.03)) for p,r in ((p0,q-.008),(p1,q-.008),(p1,q+.008),(p0,q+.008))]),tones[-1])
            f.tube(tuple(at(p0+.02,q,.05)),tuple(at(p0+.022,q-.035,.07)),.022,rope,n=3)
    return at


def cabo(f, *points, r=.028, mat='Cabo', sag=0.):
    """A rope between points."""
    for a,b in zip(points,points[1:]):
        if sag:
            line = [tuple(a[k]+(b[k]-a[k])*i/6-(k == 2)*sag*4*(i/6)*(1-i/6) for k in range(3)) for i in range(7)]
            f.line(line,r,mat,n=3)
        else:
            f.tube(a,b,r,mat,n=4)


def boia(f, x, d, z, r=.36):
    """A lifebuoy that hangs on something and looks towards -d."""
    for i in range(12):
        a, b = 2*pi*i/12, 2*pi*(i+1)/12
        f.tube((x+r*cos(a),d,z+r*sin(a)),(x+r*cos(b),d,z+r*sin(b)),.085,'Encarnado' if i%3 else 'Branco',n=5)


def amoroso(rng):
    """The varino Amoroso under full sail: a black hull, painted bands and a high bow with roses."""
    x, d, turn, _, _ = rota[0]
    f = Escala('Amoroso',x,d,rio(d)-.03,turn,.48)
    b = Barca(f,18.4,5.1)
    b.casca(((.12,'Obra viva'),(.17,'Branco'),(.5,'Breu'),(.55,'Amarelo'),(.76,'Verde'),(.8,'Branco'),(1.,'Encarnado')))
    b.roda(('Encarnado','Branco','Azul','Amarelo','Encarnado'))
    # The bow: a blue field with a yellow border, roses, scrolls and a star. The name stands behind it.
    b.faixa(.705,.955,.5,.985,'Amarelo',.02,n=9)
    b.faixa(.715,.945,.535,.95,'Azul claro',.032,n=9)
    b.faixa(.955,.992,.34,.985,'Encarnado',.03,n=2)
    for i in range(4):
        b.faixa(.664+.01*i,.674+.01*i,.5,.985,('Encarnado','Branco')[i%2],.025,n=1)
    for t,v,r,mat in ((.755,.735,.3,'Encarnado'),(.825,.76,.33,'Rosa forte'),(.893,.79,.3,'Encarnado')):
        b.rosa(t,v,r,mat)
    for t0,t1,k in ((.728,.79,1),(.79,.86,-1),(.86,.935,1)):
        b.verga([(t0+(t1-t0)*i/6,.735+.02*(t0-.72)/.2+k*.13*sin(pi*i/3)) for i in range(7)],.07,'Branco',out=.026)
    for i in range(14):
        b.verga([(.722+.0158*i,.575),(.73+.0158*i,.62),(.738+.0158*i,.575)],.05,'Encarnado' if i%2 else 'Branco',out=.04)
    letreiro(f,'AMOROSO',.4,lambda u,w: b.pele(.44+u/b.l,.585+w/b.borda(.5),-1,.03),'Branco')
    for t in np.linspace(.03,.41,9):                                   # diamonds along the side
        for k,mat,r in ((0,'Amarelo',.17),(1,'Encarnado',.09)):
            z = b.borda(t)
            f.face(virado(f,[b.pele(t+p*r*1.5/b.l,.655+q*r/z,-1,.02+.012*k) for p,q in ((-1,0),(0,-1),(1,0),(0,1))]),mat)
    # Rudder and tiller.
    f.shape([(x,y,z) for x,z in ((-9.1,-.5),(-10.5,-.5),(-10.35,.9),(-9.75,2.7),(-9.35,2.7)) for y in (-.09,.09)],((8,6,4,2,0),(1,3,5,7,9),(0,2,3,1),(2,4,5,3),(4,6,7,5),(6,8,9,7),(8,0,1,9)),'Breu')
    f.shape([(x,y,z) for x,z in ((-10.42,.35),(-10.28,1.2),(-9.3,1.2),(-9.2,.35)) for y in (-.1,.1)],((6,4,2,0),(1,3,5,7),(0,2,3,1),(2,4,5,3),(4,6,7,5),(6,0,1,7)),'Encarnado')
    f.line([(-9.5,0.,2.62),(-8.6,0.,2.95),(-7.4,0.,2.85),(-6.4,0.,2.7)],.075,'Madeira',n=6)
    # Deck: the long hatch with its benches, the cabin aft, the windlass, coils and an anchor.
    z = b.mid-.55
    f.box(-1.6,0.,z+.3,6.2,2.5,.6,'Tábua')
    for i in range(10):
        f.box(-4.4+.62*i,0.,z+.63,.56,2.62,.06,'Madeira' if i%2 else 'Tábua')
    f.box(-6.4,0.,z+.75,1.7,2.4,1.3,'Branco')
    f.box(-6.4,0.,z+1.44,2.,2.7,.1,'Azul')
    f.box(-6.4,-1.215,z+.45,1.7,.02,.2,'Azul')
    for u in (-6.85,-5.95):
        panel(f,u,-1.225,z+.98,.5,.42,'Azul')
        panel(f,u,-1.24,z+.98,.38,.3,vidros[3])
    boia(f,-6.4,-1.28,z+.62,.3)
    f.box(4.2,0.,z+.75,.5,1.7,.45,'Madeira')
    f.tube((4.2,-1.1,z+.8),(4.2,1.1,z+.8),.17,'Tábua',n=8)
    for u,y in ((3.2,-1.2),(5.4,-.6)):
        for i in range(8):
            a, c = 2*pi*i/8, 2*pi*(i+1)/8
            f.tube((u+.32*cos(a),y+.32*sin(a),z+.12+.1*(u > 5)),(u+.32*cos(c),y+.32*sin(c),z+.12+.1*(u > 5)),.09,'Cabo',n=4)
    f.line([(8.1,-.75,3.2),(8.0,-1.05,1.9)],.05,'Ferro',n=5)           # the anchor at the bow
    f.line([(7.55,-1.24,2.2),(7.75,-1.2,1.85),(8.05,-1.08,1.75),(8.35,-.9,1.9),(8.5,-.8,2.25)],.06,'Ferro',n=5)
    f.beam((7.8,-1.05,3.05),(8.4,-.55,3.05),.07,.07,'Madeira')
    # Mast, gaff and sails. The wind comes over the far side.
    foot, head = (1.9,0.,.4), (-1.75,0.,15.7)
    at = lambda t: tuple(foot[k]+(head[k]-foot[k])*t for k in range(3))
    f.tube(foot,at(.86),.2,'Mastro',.12,n=9)
    for a,c,mat in ((.86,.9,'Branco'),(.9,.94,'Azul'),(.94,.98,'Branco'),(.98,1.,'Encarnado')):
        f.tube(at(a),at(c),.13,mat,.12,n=9)
    f.lump(*head[:2],head[2]+.16,.2,.2,.2,'Amarelo',n=8,bands=4)
    for t in (.12,.16,.2,.62,.65):
        f.tube(at(t),at(t+.008),.24-.1*t,'Ferro',n=9)
    throat, peak = (-.75,-.12,10.5), (-7.1,-1.35,18.5)
    end = tuple(p+(p-q)*.05 for p,q in zip(peak,throat))
    f.tube((-.3,-.05,9.95),end,.1,'Mastro',.055,n=7)
    tones = 'Vela tinta','Vela tinta 2','Vela tinta 3','Vela tinta','Vela tinta 2'
    vela(f,(1.42,-.2,2.75),(-8.3,-2.3,2.9),(-6.95,-1.4,18.15),(-.72,-.2,10.3),1.35,tones,10,8,.55,(.2,.36))
    vela(f,(9.55,-.02,5.),(1.1,-1.95,3.),(-1.02,-.1,13.7),(-1.02,-.1,13.7),.95,tones,8,8,.4,(.16,))
    for i in range(6):                                                 # hoops of the luff
        t = .22+.075*i
        p = at(t)
        for k in range(6):
            a, c = 2*pi*k/6, 2*pi*(k+1)/6
            f.tube((p[0]+.24*cos(a),p[1]+.24*sin(a),p[2]),(p[0]+.24*cos(c),p[1]+.24*sin(c),p[2]),.025,'Cabo',n=3)
    cabo(f,(9.6,0.,4.9),at(.985),r=.03,mat='Preto')
    for t,u in ((.89,-3.6),(.89,-5.2)):                                # halyards of the gaff
        cabo(f,at(t),(u,-.6-.1*(u+3.6),10.5+8.*(u+.75)/-6.35+.1))
    for s in (-1,1):
        for u in (-1.4,.2,1.7):
            t = .5+u/b.l
            rail = b.pele(t,1.,s)
            cabo(f,(rail[0],rail[1],rail[2]+.25),at(.8),r=.024,mat='Preto')
            f.tube((rail[0],rail[1],rail[2]-.05),(rail[0],rail[1]-s*.03,rail[2]+.42),.07,'Madeira',n=6)
    cabo(f,(-8.3,-2.3,2.9),(-8.55,-.9,2.15))
    cabo(f,(1.1,-1.95,3.),(-1.6,-2.3,1.3))
    cabo(f,(-6.95,-1.4,18.2),(-8.7,1.3,2.2),r=.022)
    f.line([(-1.75,0.,15.8),(-1.75,0.,17.1)],.03,'Mastro',n=5)         # the long pennant
    for i in range(6):
        u, v = i/6, (i+1)/6
        w = lambda t: (-1.8-2.3*t,-.45*t+.12*sin(6.*t),16.95-.25*t+.1*sin(7.*t))
        (a,c,e), (g,h,k) = w(u), w(v)
        f.face(virado(f,[(a,c,e-.24*(1.-u)),(g,h,k-.24*(1.-v)),(g,h,k+.02),(a,c,e+.02)]),'Encarnado')
    # Crew and passengers.
    pessoa(f.child(-7.35,-.75,z+.72,60.),rng,1.75,hat='Preto',cloth='Branco')
    for u,y in ((5.6,.5),(6.4,-.35)):
        pessoa(f.child(u,y,b.borda(.5+u/b.l)-.55,rng.uniform(-60.,60.)),rng,1.75,hat=rng.choice(('Preto','Palha')),cloth=rng.choice(('Azul claro','Encarnado')))
    for i,u in enumerate(np.linspace(-4.4,2.6,11)):
        y = -1.72+.1*sin(5.*i)
        if i%4 == 3:
            pessoa(f.child(float(u),y,z+.02,rng.uniform(-50.,50.)),rng)
        else:
            pessoa(f.child(float(u),y+.25,z+.55,rng.uniform(-25.,25.)),rng,sit=True)
    for u in (-3.6,-1.2,.3):
        pessoa(f.child(u,1.5,z+.02,rng.uniform(140.,220.)),rng)
    g = f.child(-9.25,.4,2.6)
    g.tube((0.,0.,-.7),(-.62,0.,1.85),.035,'Mastro',.025,n=5)
    p = lugar(g,-.61,0.,1.82)
    tricolour('Amoroso • bandeira',*p,.62,('2f7d4c','2f7d4c','c5322f','c5322f','c5322f'),radians(205.),vertical=True)
    for s,mat in ((-1,'Luz verde'),(1,'Luz vermelha')):
        f.lump(5.,s*2.05,2.3,.1,.1,.12,mat,n=6,bands=3)
    f.lump(-6.4,0.,z+1.66,.13,.13,.18,'Lanterna',n=7,bands=3)
    luz(f,'Amoroso • convés',(-2.6,-3.,3.2),15.,.25,'ffcf94',(-2.,0.,1.6),evening=.05)
    luz(f,'Amoroso • velas',(-1.,-11.,3.),260.,.6,'ffdcae',(-2.6,-1.,9.),evening=0.,dawn=.06)


def baia_do_seixal(rng):
    """The Baía do Seixal, with a straight stem, a broad stern and white sails."""
    x, d, turn, _, _ = rota[1]
    f = Escala('Baía do Seixal',x,d,rio(d)-.02,turn,.29)
    b = Barca(f,14.6,4.4,1.15,.55,1.15,.5,.0,.72,22)
    b.casca(((.14,'Obra viva'),(.2,'Branco'),(.55,'Verde escuro'),(.62,'Branco'),(.84,'Encarnado'),(1.,'Amarelo')))
    b.roda(('Encarnado','Branco','Encarnado','Branco','Amarelo'),.5,.05,.12)
    b.faixa(.76,.95,.63,.83,'Branco',.02,1)
    for t,mat in ((.8,'Azul'),(.86,'Encarnado'),(.915,'Azul')):
        b.rosa(t,.73,.17,mat,1)
    z = b.mid-.55
    f.box(-.8,0.,z+.3,4.6,2.1,.6,'Tábua')
    f.box(-4.9,0.,z+.65,1.6,2.1,1.1,'Encarnado')
    f.box(-4.9,0.,z+1.25,1.85,2.4,.1,'Branco')
    for u in (-5.3,-4.5):
        panel(f.child(u,1.06,0.,180.),0.,-.01,z+.9,.42,.34,vidros[3])
    f.line([(-7.5,0.,1.8),(-6.4,0.,2.2),(-5.6,0.,2.1)],.07,'Madeira',n=5)
    f.box(-7.6,0.,.5,.7,.14,2.2,'Verde escuro')
    foot, head = (1.7,0.,.4), (-.2,0.,13.2)
    at = lambda t: tuple(foot[k]+(head[k]-foot[k])*t for k in range(3))
    f.tube(foot,head,.17,'Mastro',.09,n=7)
    f.lump(*head,.16,.16,.18,'Encarnado',n=6,bands=3)
    tones = 'Vela crua','Vela crua 2','Vela crua 3','Vela crua','Vela crua 2'
    f.tube((.25,.05,8.6),(-5.6,1.9,14.7),.085,'Mastro',.05,n=6)
    vela(f,(1.35,.15,2.5),(-6.5,3.,2.6),(-5.35,1.85,14.3),(.12,.2,8.8),1.3,tones,9,7,.5,(.2,.36),side=(0.,1.,0.))
    vela(f,(7.3,.02,2.9),(1.,2.2,2.6),(.15,.1,11.6),(.15,.1,11.6),.85,tones,7,7,.35,(),side=(0.,1.,0.))
    cabo(f,(7.35,0.,2.8),at(.95),r=.03,mat='Preto')
    for s in (-1,1):
        for u in (-1.,.6):
            rail = b.pele(.5+u/b.l,1.,s)
            cabo(f,rail,at(.8),r=.025,mat='Preto')
    cabo(f,(-6.5,3.,2.6),(-6.6,1.2,1.6))
    pessoa(f.child(-6.,.6,z+.5,200.),rng,1.75,cloth='Azul escuro')
    for u in (-3.,-1.8,-.6,.7,2.6,4.6):
        pessoa(f.child(u,1.45,z+.25,rng.uniform(150.,210.)),rng,sit=u < 2.)
    f.lump(-4.9,0.,z+1.5,.14,.14,.2,'Lanterna',n=6,bands=3)
    luz(f,'Baía do Seixal • velas',(-1.,7.5,3.2),62.,.38,'ffc17b',(-2.2,1.,7.6),evening=0.,dawn=.05)


def bote(f, l, paint, stripe, rng, crew=0, oars=False, engine=False):
    """An open boat with its thwarts."""
    b = Barca(f,l,.36*l,.5,.12,.42,.3,0.,.74,9,.34)
    b.casca(((.16,'Obra viva'),(.6,paint),(.74,'Branco'),(1.,stripe)))
    for u in (-.26,.02,.26):
        f.box(u*l,0.,.4,.24,1.7*b.meia(.5+u),.05,'Tábua')
    if engine:
        f.box(-.5*l-.1,0.,.45,.3,.28,.75,'Cinza escuro')
    if oars:
        for s in (-1,1):
            f.tube((-.05*l,s*.1,.72),(-.02*l,s*(b.meia(.5)+1.5),.05),.035,'Tábua',n=4)
            f.box(-.02*l,s*(b.meia(.5)+1.4),.08,.14,.6,.04,stripe)
    for i in range(crew):
        pessoa(f.child((.02,-.26,.26)[i]*l,0.,.42,90.),rng,sit=True)


def canoa(f, l, paint, stripe, tones, rng):
    """A small sailing boat of the river with a sprit sail and a jib."""
    bote(f,l,paint,stripe,rng,2)
    s = -1. if f.d.dot(xyz(0.,1.,0.)) > 0. else 1.
    f.tube((.12*l,0.,.3),(.04*l,0.,1.05*l),.05,'Mastro',.03,n=5)
    f.tube((.1*l,s*.05,.4*l),(-.42*l,s*.22*l,1.12*l),.035,'Mastro',.02,n=4)
    vela(f,(.1*l,s*.04,.24*l),(-.44*l,s*.26*l,.25*l),(-.4*l,s*.21*l,1.08*l),(.05*l,s*.03,.84*l),.1*l,tones,6,5,.02*l,side=(0.,s,0.))
    vela(f,(.52*l,0.,.18*l),(.14*l,s*.16*l,.2*l),(.05*l,s*.02,.9*l),(.05*l,s*.02,.9*l),.06*l,tones,5,5,.02*l,side=(0.,s,0.))


# --- The old town ----------------------------------------------------------------------------

def telhado(f, w, l, h, rise, mat, kind='gable', over=.35):
    """Clay tiles over a plan centred on the frame, with a pale moulding below the eaves."""
    a, b = w*.5+over, l*.5+over
    f.box(0.,0.,h-.08,w+.7*over,l+.7*over,.2,'Beiral')
    c = [(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h)]
    if kind == 'gable':
        p, q = (-w*.5-.05,0.,h+rise), (w*.5+.05,0.,h+rise)
        c = [(-w*.5-.05,-b,h),(w*.5+.05,-b,h),(w*.5+.05,b,h),(-w*.5-.05,b,h)]
    elif a >= b:
        p, q = (-max(.1,a-.8*b),0.,h+rise), (max(.1,a-.8*b),0.,h+rise)
    else:
        p, q = (0.,-max(.1,b-.8*a),h+rise), (0.,max(.1,b-.8*a),h+rise)
    if w >= l or kind == 'gable':
        faces = (c[0],c[1],q,p), (c[2],c[3],p,q), (c[1],c[2],q), (c[3],c[0],p)
    else:
        faces = (c[1],c[2],q,p), (c[3],c[0],p,q), (c[0],c[1],p), (c[2],c[3],q)
    for i,face in enumerate(faces):
        f.face(face,'Cal velha' if kind == 'gable' and i > 1 else mat)
    f.tube(p,q,.13,mat,n=5)


fachadas = (('Cal','Lioz'),('Cal','Amarelo'),('Cal','Azul'),('Rosa','Branco'),('Azul pálido','Branco'),('Ocre','Branco'),('Cal','Lioz'),('Creme','Lioz'),('Azulejo azul','Lioz'),('Verde água','Branco'),('Terracota','Lioz'),('Cal','Terracota'),
            ('Azulejo verde','Lioz'),('Rosa velho','Branco'),('Cal','Verde'),('Azulejo amarelo','Lioz'),('Azul anil','Branco'),('Cal','Lioz'))


def janela(e, u, z, w, h, trim, rng, warm=False, bars=True):
    """A sash window in its surround."""
    panel(e,u,-.05,z,w+.34,h+.34,trim)
    panel(e,u,-.08,z,w,h,'Branco')
    glass = vidro(rng,warm)
    if bars:
        for i in (-1,1):
            for j in (-1,0,1):
                panel(e,u+i*.25*w,-.1,z+j*.32*h,.4*w,.27*h,glass)
    else:
        panel(e,u,-.1,z,.84*w,.88*h,glass)


def casa(f, w, l, floors, look, rng, *, kind='gable', roof=None, shop=False, plain=False, low=1.5, attic=False, wash=False):
    """A town house in real metres, its front at d = 0 towards -d. plain leaves out the ground floor, which others hide."""
    wall, trim = look
    h, top = 3.05, 3.05*floors+.35
    f.box(0.,.5*l,.5*(top-low),w,l,top+low,wall)
    roof = roof or rng.choice(('Telha','Telha','Telha clara','Telha velha'))
    side = 'Cal velha' if wall.startswith('Azulejo') else wall
    if wall.startswith('Azulejo'):
        f.box(0.,.5*l+.06,.5*(top-low),w+.03,l-.05,top+low,side)
    if kind == 'flat':                                                 # a parapet with its balusters
        telhado(f.child(0.,.5*l+.3),w-.5,l-1.,top+.1,1.4,roof,'hip',.05)
        f.box(0.,.12,top+.4,w+.1,.24,.8,wall)
        f.box(0.,.1,top+.86,w+.3,.42,.14,trim)
        for i in (-1,0,1):
            f.lump(i*.46*w,.1,top+1.2,.2,.2,.3,trim,n=6,bands=3)
        f.box(0.,-.03,top,w+.16,.26,.18,trim)
    else:
        telhado(f.child(0.,.5*l),w,l,top+.1,rng.uniform(.24,.3)*l,roof,kind)
    chimney = f.child(rng.uniform(-.36,.36)*w,rng.uniform(.3,.7)*l,top+.1)
    chimney.box(0.,0.,1.5,.95,.6,3.,'Cal')
    chimney.box(0.,0.,3.05,1.15,.8,.14,'Lioz')
    for i in (-1,1):
        chimney.tube((i*.25,0.,3.1),(i*.25,0.,3.5),.15,'Telha',.12,n=6)
    if attic and kind == 'gable':
        g = f.child(rng.uniform(-.15,.15)*w,.14*l,top+.7)
        g.box(0.,.9,.55,1.5,1.9,1.6,wall)
        janela(g.child(0.,-.07),0.,.72,.8,.95,trim,rng,True,False)
        g.shape([(x,d,z) for d in (-.2,2.1) for x,z in ((-1.,1.32),(1.,1.32),(0.,1.95))],((0,1,2),(1,4,5,2),(3,0,2,5)),roof)
    for i in (-1,1):                                                   # edges, plinth and bands of stone or colour
        f.box(i*(.5*w-.16),-.02,.5*(top-low),.34,.1,top+low,trim)
    f.box(0.,-.03,.35-.5*low,w+.02,.12,.8+low,trim)
    f.box(0.,-.04,3.12,w,.12,.16,trim)
    ironwork = rng.random() < .75
    shutter = rng.choice((None,None,None,'Verde escuro','Azul','Encarnado','Porta'))
    for x,d,a,m in ((0.,0.,0.,w),(.5*w,.5*l,90.,l),(-.5*w,.5*l,-90.,l)):
        e = f.child(x,d,0.,a)
        if not visivel(e):
            continue
        n = max(1,round((m-.6)/1.9))
        leaf = min(.5,.5*(m-.7)/n-.67)
        door = rng.randrange(n)
        for j in range(1 if plain else 0,floors):
            for i in range(n):
                u, z = ((i+.5)/n-.5)*(m-.7), j*h
                if a and rng.random() < .25:
                    continue
                if j == 0 and a == 0. and (shop or i == door):
                    if shop and i != door:
                        panel(e,u,-.1,1.35,1.55,2.4,trim)
                        panel(e,u,-.13,1.42,1.25,2.1,rng.choice((vidros[5],vidros[4],vidros[3])))
                        continue
                    panel(e,u,-.1,1.35,1.4,2.7,trim)
                    panel(e,u,-.12,1.15,1.02,2.25,rng.choice(('Porta','Verde escuro','Encarnado','Azul','Azul escuro')))
                    panel(e,u,-.12,2.46,1.02,.3,vidros[4])
                elif j == 0:
                    janela(e,u,1.75,.95,1.25,trim,rng,bars=a == 0.)
                elif j == 1 and a == 0. and ironwork:                  # a door onto the balcony
                    janela(e,u,z+1.4,.98,2.05,trim,rng)
                    e.box(u,-.34,z+.24,1.7,.66,.14,'Lioz')
                    for k in range(9):
                        e.box(u-.76+.19*k,-.64,z+.76,.035,.035,.9,'Ferro')
                    for k in (-1,1):
                        e.box(u+k*.78,-.34,z+.76,.035,.6,.9,'Ferro')
                    e.box(u,-.64,z+1.22,1.62,.07,.06,'Ferro')
                    if rng.random() < .3:
                        for k in range(5):
                            e.lump(u-.6+.3*k,-.7,z+.6,.2,.16,.2,rng.choice(('Rosa forte','Encarnado','Verde','Branco')),rng,n=5,bands=2)
                else:
                    janela(e,u,z+1.62,.95,1.45,trim,rng,bars=a == 0. or not plain)
                    if shutter and leaf > .2:
                        for k in (-1,1):
                            panel(e,u+k*(.65+.5*leaf),-.07,z+1.62,leaf,1.5,shutter)
        if shop and a == 0.:                                           # an awning over tables
            tone = rng.choice(('Encarnado','Verde','Amarelo','Azul','Branco'))
            for i in range(8):
                u, v = -.46*m+.92*m*i/8, -.46*m+.92*m*(i+1)/8
                e.face([(u,-1.7,2.55),(v,-1.7,2.55),(v,-.06,3.05),(u,-.06,3.05)],tone if i%2 else 'Branco')
                e.face([(u,-1.7,2.32),(v,-1.7,2.32),(v,-1.7,2.55),(u,-1.7,2.55)],tone if i%2 else 'Branco')
        if wash and a == 0. and floors > 1:
            z = (floors-1)*h+.52
            e.tube((-.4*m,-.42,z),(.1*m,-.42,z),.02,'Ferro',n=3)
            for k in range(6):
                x0 = -.39*m+.08*m*k
                e.face([(x0,-.43,z-rng.uniform(.5,1.)),(x0+.06*m,-.43,z-rng.uniform(.5,1.)),(x0+.06*m,-.43,z),(x0,-.43,z)],rng.choice(('Branco','Branco','Azul claro','Encarnado','Amarelo','Rosa forte')))
    return top


def tamanho(d):
    """Metres of the model for a real metre in the old town."""
    return float(np.interp(d,(-18.,0.,11.,20.),(.38,.33,.27,.245)))


def comprido(line):
    return sum(hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(line,line[1:]))


def passo(line, s):
    """The point s metres along a line."""
    for a,b in zip(line,line[1:]):
        n = hypot(b[0]-a[0],b[1]-a[1])
        if s <= n:
            return a[0]+(b[0]-a[0])*s/n, a[1]+(b[1]-a[1])*s/n
        s -= n
    return line[-1][:2]


feitas = []                 # what stands in the old town, as (x, d, radius)


def fila(name, r, deep, floors, rng, *, wide=(4.8,7.2), clear=(), plain=False, shops=0., first=0., last=1e9, kinds=('gable','gable','hip','flat')):
    """A row of houses r metres behind the quay, their fronts towards the water."""
    line = [beside(p,r) for p in cais[20:]]
    s, end, i = first, min(last,comprido(line)), rng.randrange(18)
    while s < end:
        k = tamanho(passo(line,s)[1])
        w = rng.uniform(*wide)
        a, b = passo(line,s), passo(line,s+w*k)
        x, d = .5*(a[0]+b[0]), .5*(a[1]+b[1])
        s += w*k+.012
        n = hypot(b[0]-a[0],b[1]-a[1])
        turn = degrees(atan2(b[1]-a[1],b[0]-a[0]))
        if any(p-.5*n < x < q+.5*n for p,q in clear) or abs(x) > lens.reach(d)-1. or any(hypot(x-p,d-q) < e for p,q,e in feitas):
            continue
        g = Escala(name,x,d,0.,turn,k)
        l = deep*rng.uniform(.92,1.08)
        if dentro(vila,*zip(*(lugar(g,e*w*.5,l+1.)[:2] for e in (-1,1)))).min() < .8:
            continue
        back = lugar(g,0.,l)
        z = min(largo(x,d),largo(*back[:2]))
        g.origin = xyz(x,d,z)
        i += rng.choice((1,1,2,5))
        casa(g,n/k,l,rng.choice(floors),fachadas[i%len(fachadas)],rng,kind=rng.choice(kinds),shop=rng.random() < shops,plain=plain,low=.6+(max(largo(x,d),largo(*back[:2]))-z)/k,attic=rng.random() < .3,wash=rng.random() < .3)


def cruz(f, x, d, z, h, mat='Lioz'):
    f.box(x,d,z+.5*h,.12*h,.1*h,h,mat)
    f.box(x,d,z+.66*h,.62*h,.1*h,.13*h,mat)


def igreja():
    """Nossa Senhora da Conceição on its square: a white front with stone edges and one belfry."""
    x, d = 7.42,14.9
    f = Escala('Igreja da Conceição',x,d,largo(x,d)-.02,-17.,.27)
    w, h, l = 9.2, 8.6, 21.
    f.box(0.,.5*l,.5*h-1.,w,l,h+2.,'Cal')
    telhado(f.child(0.,.5*l+.6),w,l-.6,h,2.6,'Telha','gable',.3)
    # The front rises over the roof in a curved gable.
    crest = [(-.5*w-.2,h),(-.44*w,h+.5),(-.3*w,h+.8),(-.2*w,h+1.7),(-.1*w,h+2.7),(0.,h+3.05)]
    crest += [(-u,v) for u,v in crest[-2::-1]]
    f.prism([(-.5*w-.2,-1.),(.5*w+.2,-1.)]+crest[::-1],-.35,.6,'Cal')
    for a,b in zip(crest,crest[1:]):
        f.beam((a[0],-.12,a[1]+.05),(b[0],-.12,b[1]+.05),.3,.9,'Lioz')
    for s in (-1,1):
        f.box(s*.5*w,-.3,.5*h-.5,.75,.35,h+1.,'Lioz')
    f.box(0.,-.36,h-.05,w+.9,.45,.35,'Lioz')
    f.box(0.,-.36,.25,w+.4,.2,.9,'Lioz')
    f.box(0.,-.42,1.8,2.7,.3,3.9,'Lioz')                               # the portal under its pediment
    panel(f,0.,-.6,1.6,1.75,3.1,'Verde escuro')
    panel(f,0.,-.62,1.6,.07,3.1,'Preto')
    f.prism([(-1.7,3.75),(1.7,3.75),(0.,4.6)],-.62,.4,'Lioz')
    for u,v,a,b in ((0.,6.3,1.5,2.3),(-2.9,5.9,1.05,1.8),(2.9,5.9,1.05,1.8)):
        panel(f,u,-.38,v,a+.5,b+.5,'Lioz')
        panel(f,u,-.41,v,a,b,vidros[2])
        for k in (-1,1):
            panel(f,u,-.43,v+k*.18*b,a,.06,'Branco')
        panel(f,u,-.43,v,.07,b,'Branco')
    for k,r,mat in ((0,.95,'Lioz'),(1,.66,vidros[4])):                 # the round window in the gable
        f.face(virado(f,[(r*cos(2*pi*i/16),-.38-.03*k,h+1.35+r*sin(2*pi*i/16)) for i in range(16)]),mat)
    cruz(f,0.,-.1,h+3.05,1.4)
    t = f.child(.5*w+2.1,1.8)                                          # the belfry
    t.box(0.,0.,5.5,3.9,3.9,13.,'Cal')
    for a in range(4):
        g = t.child(0.,0.,0.,90.*a)
        for s in (-1,1):
            g.box(s*(1.82-.02*(a%2)),-1.92-.02*(a%2),5.5,.44,.25,13.,'Lioz')
        if visivel(g):
            for z,mat in ((3.4,vidros[2]),(6.9,vidros[2])):
                panel(g,0.,-1.98,z,1.05,1.75,'Lioz')
                panel(g,0.,-2.01,z,.6,1.3,mat)
            loop = [(-.72,10.),(.72,10.)]+[(.72*cos(pi*i/8),12.1+.72*sin(pi*i/8)) for i in range(9)]
            f_ = [(u*1.35,-1.97,10.95+(z-10.95)*1.2) for u,z in loop]
            g.face(virado(g,f_),'Lioz')
            g.face(virado(g,[(u,-2.,z) for u,z in loop]),'Sombra')
            g.lump(0.,-1.95,11.7,.36,.12,.42,'Ferrugem',n=8,bands=4)
            if a == 0:
                g.face(virado(g,[(.72*cos(2*pi*i/16),-2.,8.75+.72*sin(2*pi*i/16)) for i in range(16)]),'Branco')
                for u,v in ((0.,.5),(.36,-.1)):
                    g.beam((0.,-2.04,8.75),(u,-2.04,8.75+v),.08,.03,'Preto')
    t.box(0.,0.,9.6,4.3,4.3,.3,'Lioz')
    t.box(0.,0.,12.2,4.5,4.5,.4,'Lioz')
    for a in range(4):
        t.child(0.,0.,0.,90.*a+45.).lump(0.,-2.75,13.,.28,.28,.65,'Lioz',n=6,bands=3)
    loft(t,[[(r*cos(pi/8+pi*i/4),r*sin(pi/8+pi*i/4),z) for i in range(8)] for z,r in ((12.4,2.1),(13.2,2.),(14.2,1.65),(15.,1.05),(15.5,.6),(16.1,.5),(16.6,.05))],'Cal')
    cruz(t,0.,0.,16.5,1.5,'Ferro')
    for s in (-1,1):
        luz(f,'Igreja • fachada',(s*3.6,-4.4,.6),38.,.25,'ffd6a0',(s*1.6,0.,6.5),evening=.05)
    luz(f,'Igreja • torre',(.5*w+4.,-5.2,2.),34.,.25,'ffd6a0',(.5*w+2.1,0.,12.),evening=.05)
    for q in (0.,1.6,3.2,4.8):
        feitas.append((*lugar(f,.9,q/.27+.8)[:2],1.9))


def candeeiro(f, h=4.2):
    f.tube((0.,0.,0.),(0.,0.,h),.09,'Ferro',.06,n=6)
    f.box(0.,0.,h+.12,.5,.5,.06,'Ferro')
    f.lump(0.,0.,h+.42,.2,.2,.28,'Lanterna',n=6,bands=3)
    f.tube((0.,0.,h+.7),(0.,0.,h+.92),.28,'Ferro',.04,n=6)


def carro(f, paint):
    """A parked car in real metres along x."""
    f.box(0.,0.,.62,4.1,1.72,.62,paint)
    f.shape([(x,y,z) for z,a,b,w in ((.92,-1.7,1.05,.82),(1.46,-1.2,.45,.68)) for y in (-w,w) for x in (a,b)],((0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),'Azul escuro')
    f.box(-.38,0.,1.47,1.62,1.34,.05,paint)
    for u in (-1.28,1.28):
        for s in (-1,1):
            f.tube((u,s*.72,.33),(u,s*.89,.33),.33,'Borracha',n=8)


def frente_ribeirinha():
    """Quay wall, promenade, street and square."""
    f = Frame('Cais do Seixal')
    zc = -.05
    for a,b in zip(cais,cais[1:]):
        (p,q), (r,s) = beside(a,-.02), beside(b,-.02)
        for z0,z1,mat in ((rio(q)-.35,rio(q)+.36,'Muralha molhada'),(rio(q)+.36,zc-.1,'Muralha')):
            f.face([(p,q,z0),(r,s,z0),(r,s,z1),(p,q,z1)],mat)
        (p,q), (r,s) = beside(a,-.07), beside(b,-.07)
        f.face([(p,q,zc-.12),(r,s,zc-.12),(r,s,zc+.03),(p,q,zc+.03)],'Lioz')
    def tira(r0, r1, z, mat, line=cais):
        for a,b in zip(line,line[1:]):
            f.face([(*beside(a,r0),z),(*beside(b,r0),z),(*beside(b,r1),z),(*beside(a,r1),z)],mat)
    tira(-.07,.12,zc+.03,'Lioz')
    pts, faces, along, across = [], [], [], []
    for i,p in enumerate(cais):
        for r in (.12,1.15):
            pts.append(xyz(*beside(p,r),zc+.025))
            along.append(.25*i)
            across.append(r)
        if i:
            faces.append((2*i-2,2*i,2*i+1,2*i-1))
    ob = mesh('Cais do Seixal • calçada',pts,faces,'Calçada portuguesa')
    for label,values in (('Corrida',along),('Largura',across)):
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)
    tira(1.15,1.2,zc+.03,'Lioz')
    tira(1.2,1.95,zc-.005,'Empedrado')
    tira(1.95,2.3,zc+.02,'Lajedo')
    # The ground of the town as a grid whose rim is drawn onto the outline.
    X, D = np.meshgrid(np.arange(1.6,46.,.4),np.arange(-26.,22.4,.4),indexing='ij')
    w = dentro(vila,X,D)
    gx, gd = (dentro(vila,X+.02,D)-w)/.02, (dentro(vila,X,D+.02)-w)/.02
    out = np.where(w < 0.,-w,0.)*(w > -.62)
    X, D = X+out*gx, D+out*gd
    r, n = ao_cais(X,D), X.shape[1]
    good = (w > -.62) & (r > 2.05)
    use = good[1:,1:] & good[:-1,1:] & good[1:,:-1] & good[:-1,:-1] & ((w[1:,1:] > 0.)|(w[:-1,1:] > 0.)|(w[1:,:-1] > 0.)|(w[:-1,:-1] > 0.))
    i, j = np.nonzero(use)
    keep, back = np.unique(np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1),return_inverse=True)
    Z = terreiro(X,D)+.012
    ob = mesh('Seixal • chão',[xyz(*p) for p in np.stack((X.ravel()[keep],D.ravel()[keep],Z.ravel()[keep]),1).tolist()],back.reshape(-1,4).tolist(),'Margem',True)
    for label,values in dict(Laje=ease((12.8-r)/1.2),Verde=ease((r-13.)/1.)*ease((w-.5)/.6),Molhado=0.*r).items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel()[keep].astype(np.float32))
    # Carry a stone bed underneath the two staggered house corners at
    # the right edge. It must survive the last half-pixel of sensor travel.
    ground_patch('Empedrado', (20.,26.), (-8.,6.), 0., cells=(6,14))
    g = f.child(name='Mobiliário do cais')
    for i in range(18,len(cais)-6,13):                                 # lamps, benches and bollards
        p = cais[i]
        k = tamanho(p[1])
        x, d = beside(p,1.02)
        e = Escala('Mobiliário do cais',x,d,zc,degrees(p[2]),k)
        candeeiro(e)
        e = Escala('Mobiliário do cais',*beside(cais[i+5],.95),zc,degrees(cais[i+5][2]),k)
        e.box(0.,0.,.45,1.8,.5,.08,'Madeira')
        e.box(0.,.24,.8,1.8,.07,.5,'Madeira')
        for s in (-1,1):
            e.box(s*.7,0.,.22,.1,.45,.44,'Ferro')
    for p in cais[4::7]:
        x, d = beside(p,.06)
        f.tube((x,d,zc+.03),(x,d,zc+.13),.035,'Ferro',.05,n=7)
    for i,s in enumerate((34,86,140)):                                 # steps down to the water
        p = cais[s]
        k = tamanho(p[1])
        e = Escala('Cais do Seixal',*beside(p,-.07),0.,degrees(p[2]),k)
        zw = rio(p[1])
        for j in range(9):
            z = zc-(j+1)*(zc-zw)/9.
            e.box(-2.4+.42*j,-.6,.5*(z+zw-.3)/k,.44,1.2,(z-zw+.3)/k,'Muralha' if j < 6 else 'Muralha molhada')
    return g


def casario(rng):
    """The houses of old Seixal in rows behind the waterfront."""
    for x,d,turn,w,floors,look,kind in ((4.05,13.62,-27.,4.9,2,5,'gable'),(5.36,12.98,-25.,4.9,2,16,'gable'),(4.9,16.7,-22.,6.4,2,3,'gable'),(6.,19.,-14.,6.6,2,10,'hip')):
        f = Escala('Seixal • ponta',x,d,largo(x,d)-.01,turn,.265)
        casa(f,w,8.6,floors,fachadas[look],rng,kind=kind,shop=look == 16)
        feitas.append((*lugar(f,0.,4.3)[:2],1.5))
    fila('Seixal • marginal',2.32,9.6,(2,3,3,3),rng,clear=((0.,8.35),(23.9,25.)),shops=.45)
    fila('Seixal • segunda fila',6.,9.4,(2,3,3,3,4),rng,clear=((0.,8.6),),first=.4)
    fila('Seixal • terceira fila',9.6,9.2,(2,2,3,3),rng,plain=True,first=1.4)
    fila('Seixal • quarta fila',13.2,9.,(2,2,3),rng,plain=True,first=.7,kinds=('gable','hip'))


def outra_margem(rng):
    """The strand behind the old town: planes and pines, sheds of the fishermen and their boats."""
    line = [beside(p,1.) for p in cais[44:-8]]
    for x0,d0 in line[::3]:
        for _ in range(3):
            p = min(cais,key=lambda p: (p[0]-x0)**2+(p[1]-d0)**2)
            x, d = beside(p,rng.uniform(12.6,19.))
            if .9 < dentro(vila,[x],[d])[0] < 4. and ao_cais(x,d) > 12.4 and all(hypot(x-a,d-b) > e+.2 for a,b,e in feitas) and abs(x) < lens.reach(d):
                h = rng.uniform(1.1,1.7)
                if rng.random() < .3:
                    pinheiro(x,d,largo(x,d),h*1.15,rng,'Pinus pinea • Seixal',4)
                else:
                    arvore(x,d,largo(x,d),h,rng,rng.choice(('Oliveira','Plátano')),'Crown clusters • outra margem',4)
                feitas.append((x,d,.4))


def vida_do_cais(rng):
    """Trees, people, cars and a kiosk along the waterfront."""
    for i in range(20,len(cais)-4,11):
        p = cais[i]
        x, d = beside(p,.62)
        k = tamanho(d)
        if i%33 == 20:
            palmeira(x,d,-.02,7.4*k,rng,near=True)
        else:
            arvore(x,d,-.02,rng.uniform(4.6,5.8)*k,rng,count=5,slim=.8)
    for u,v,h in ((-3.9,-3.6,4.4),(5.,-3.4,4.6)):                      # the square before the church
        x, d, _ = lugar(Escala('Mobiliário do cais',7.42,14.9,0.,-17.,.27),u,v)
        arvore(x,d,largo(x,d),h*.27,rng,'Oliveira','Crown clusters • largo da Igreja',5)
    for i in range(16,len(cais)-4,3):
        if rng.random() < .62:
            p = cais[i]
            x, d = beside(p,rng.uniform(.25,1.05) if rng.random() < .8 else rng.uniform(1.98,2.22))
            pessoa(Escala('Gente do cais',x,d,-.02,rng.uniform(0.,360.),tamanho(d)),rng)
    for i in range(34,len(cais)-4,9):
        if rng.random() < .5:
            p = cais[i]
            x, d = beside(p,1.78)
            carro(Escala('Carros',x,d,-.05,degrees(p[2])+rng.choice((0.,180.)),tamanho(d)),rng.choice(('Branco','Cinza','Encarnado','Azul','Preto','Azul claro','Cinza escuro')))
    p = cais[46]
    f = Escala('Quiosque',*beside(p,.62),-.03,degrees(p[2]),tamanho(p[1]))
    lathe(f,((0.,1.15),(2.5,1.15)),'Verde escuro',8)
    lathe(f,((1.05,1.2),(2.2,1.2)),vidros[5],8,lid=False)
    lathe(f,((2.5,1.7),(2.65,1.7),(3.2,.9),(3.9,.12)),'Verde escuro',8)
    f.lump(0.,0.,4.05,.14,.14,.2,'Amarelo',n=6,bands=3)
    for i in (38,72,104,136,168):
        if i < len(cais):
            p = cais[i]
            f = Escala('Mobiliário do cais',*beside(p,1.1),-.02,degrees(p[2]),tamanho(p[1]))
            luz(f,'Cais • candeeiro',(0.,-.6,4.4),30.,.25,'ffc27c')


def nauticos(rng):
    """The pontoon of the Estação Náutica with its yachts, and open boats along the quay."""
    f = Frame('Estação Náutica')
    line = [p for p in cais if 10.6 < p[0] < 19.]
    for a,b in zip(line,line[1:]):
        (p,q), (r,s) = beside(a,-2.4), beside(b,-2.4)
        t = degrees(a[2])
        g = f.child(.5*(p+r),.5*(q+s),rio(q)+.12,t)
        g.box(0.,0.,0.,.235,.5,.14,'Tábua velha')
        g.box(0.,0.,-.1,.2,.44,.1,'Cinza escuro')
    p = line[3]
    a, b = beside(p,-.02), beside(p,-2.2)
    f.beam((*a,-.02),(*b,rio(b[1])+.22),.34,.05,'Chapa')
    for s in (-1,1):
        o = s*.16
        f.tube((a[0]+o*cos(p[2]),a[1]+o*sin(p[2]),.3),(b[0]+o*cos(p[2]),b[1]+o*sin(p[2]),rio(b[1])+.52),.018,'Inox',n=4)
    for i,p in enumerate(line[2:-2:6]):
        k = tamanho(p[1])*.92
        for s,r in ((-1,-2.4-4.2*k-.3),(1,-2.4+4.*k*.6+.3)):
            if s > 0 and i%2:
                continue
            x, d = beside(p,r)
            l = rng.uniform(7.,9.5) if s < 0 else rng.uniform(4.6,5.6)
            g = Escala('Iates',x,d,rio(d)-.02,degrees(p[2])+90.*s*-1.,k)
            iate(g,l,rng.choice(('Azul','Encarnado','Azul escuro','Verde','Preto'))) if s < 0 else bote(g,l,rng.choice(('Azul','Encarnado','Verde')),'Branco',rng,engine=True)
    for x,d,turn,l,paint,stripe in ((4.9,9.5,-20.,4.4,'Azul claro','Encarnado'),(6.8,7.9,-38.,4.8,'Encarnado','Amarelo'),(8.4,6.7,-28.,4.2,'Verde','Branco'),(9.9,5.,-60.,4.6,'Amarelo','Azul'),(2.3,10.7,-70.,4.,'Branco','Verde')):
        bote(Escala('Botes',x,d,rio(d)-.01,turn,.3),l,paint,stripe,rng)
        p = min(cais,key=lambda p: (p[0]-x)**2+(p[1]-d)**2)
        cabo(Frame('Botes'),(x,d,rio(d)+.16),(*beside(p,.05),.03),r=.01,sag=.1)


def iate(f, l, band):
    """A yacht at its berth with a covered boom."""
    b = Barca(f,l,.33*l,.95,.1,.3,.7,0.,.8,10,.12)
    b.casca(((.1,'Obra viva'),(.72,'Branco'),(.84,band),(1.,'Branco')))
    f.shape([(x,y,z) for z,a,c,w in ((.8,-.12*l,.27*l,.1*l),(1.45,-.08*l,.16*l,.075*l)) for y in (-w,w) for x in (a,c)],((0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6),(4,5,7,6)),'Branco')
    for s in (-1,1):
        f.face(virado(f,[(-.09*l,s*.098*l,1.),(.2*l,s*.098*l,1.),(.15*l,s*.085*l,1.3),(-.07*l,s*.085*l,1.3)]),'Azul escuro')
    f.tube((.1*l,0.,1.2),(.1*l,0.,1.32*l),.07,'Inox',.045,n=5)
    f.tube((.1*l,0.,.24*l),(-.36*l,0.,.24*l),.2,band,.13,n=6)
    for a in ((.49*l,0.,1.2),(-.49*l,0.,1.),(.08*l,-.15*l,1.),(.08*l,.15*l,1.)):
        f.tube((.1*l,0.,1.28*l),a,.018,'Inox',n=3)
    f.box(.1*l,0.,.86*l,.05,.16*l,.05,'Inox')


# --- Arrentela, the flats and the west bank --------------------------------------------------

def inclina(f, a):
    """Lay a frame over to one side."""
    a = radians(a)
    f.d, f.z = f.d*cos(a)+f.z*sin(a), f.z*cos(a)-f.d*sin(a)
    return f


def telheiro(f, w, l, h, wall, roof):
    """An open shed of the boatyard, its gable towards -d."""
    for s in (-1,1):
        f.box(s*.5*w,.5*l,.5*h,.2,l,h,wall)
        for i in range(4):
            f.box(s*.42*w,.1+(l-.2)*i/3,.5*h,.3,.3,h,'Madeira')
    f.box(0.,l,.5*h,w,.2,h,wall)
    f.prism([(-.5*w,h),(.5*w,h),(0.,h+.27*w)],.05,.2,wall)
    for i in range(7):
        f.box((-.4+.8*i/6)*w,0.,h+.06+.27*w*(1.-abs(-.8+1.6*i/6))*.42,.08,.06,.54*w*(1.-abs(-.8+1.6*i/6))*.42,'Madeira')
    f.box(0.,0.,h,w+.4,.3,.35,'Madeira')
    f.box(0.,.5*l,.05,w,l,.1,'Terra')
    e, g = .5*w+.6, h+.27*w+.1
    for s in (-1,1):
        quad = [(s*e,-.6,h-.3),(s*e,l+.4,h-.3),(0.,l+.4,g),(0.,-.6,g)]
        f.face(quad if s > 0 else quad[::-1],roof)
        f.face([(p[0],p[1],p[2]-.12) for p in (quad[::-1] if s > 0 else quad)],'Madeira')
    f.tube((0.,-.6,g),(0.,l+.4,g),.14,roof,n=5)


def estaleiro(rng):
    """The boatyard of Arrentela: a barge under the brush, sheds, timber and a jetty."""
    k = .43
    def at(name, x, d, turn=0., lift=0.):
        return Escala(name,x,d,chao('arrentela',x,d)+lift,turn,k)
    f = at('Estaleiro • barcaça',16.1,-29.2,-14.,.52)
    b = Barca(f,14.8,4.4,1.5,.7,2.2,1.4,.7,.5,22)
    b.casca(((-.1,'Obra viva'),(.24,'Obra viva'),(.3,'Branco'),(.62,'Azul claro'),(.68,'Branco'),(1.,'Encarnado')))
    b.roda(('Azul','Branco','Azul','Branco','Encarnado'),.9,.4,.14)
    b.faixa(.73,.94,.36,.62,'Amarelo',.02)
    for t,mat in ((.78,'Encarnado'),(.85,'Azul'),(.91,'Encarnado')):
        b.rosa(t,.49,.2,mat)
    f.box(0.,0.,-.55,13.,2.4,1.,'Obra viva')
    for u in (-5.,-2.5,0.,2.5,5.):
        f.box(u,0.,-1.2,.4,3.6,.34,'Madeira')
        for s in (-1,1):
            f.beam((u,s*2.6,-1.25),(u,s*1.9,.9),.16,.16,'Tábua')
    f.box(-.6,0.,1.95,7.,2.4,.5,'Tábua')
    for u,h in ((-4.4,2.6),(1.6,2.4)):                                 # trestles with a plank for the painters
        for v in (u,u+2.6):
            f.beam((v,-3.4,-1.3),(v,-2.9,h-1.6),.1,.1,'Madeira')
            f.beam((v,-2.5,-1.3),(v,-2.8,h-1.6),.1,.1,'Madeira')
        f.box(u+1.3,-2.85,h-1.55,3.4,.55,.08,'Tábua')
        pessoa(f.child(u+.7,-2.85,h-1.5,190.),rng,1.75,hat='Palha',cloth='Branco')
        f.tube((u+2.2,-2.9,h-1.5),(u+2.2,-2.9,h-1.15),.16,'Encarnado' if u > 0 else 'Azul claro',n=8)
    for x,d,w,l,h,turn,wall,roof in ((10.7,-33.4,6.6,9.2,3.8,-20.,'Terracota','Telha'),(24.4,-29.,9.5,14.,4.6,-34.,'Ferrugem','Telha velha')):
        telheiro(at('Estaleiro • telheiros',x,d,turn),w,l,h,wall,roof)
    f = at('Estaleiro • madeira',13.9,-33.6,-12.)
    for j,n in enumerate((5,4,3)):
        for i in range(n):
            f.tube((-2.6,(i-.5*n)*.5,.24+.42*j),(2.6+.3*sin(3.*i+j),(i-.5*n)*.5,.24+.42*j),.23,'Tábua' if (i+j)%2 else 'Madeira',n=7)
    f = at('Estaleiro • madeira',19.4,-33.,-24.)
    for i in range(6):
        f.box(0.,0.,.1+.17*i,4.6-.2*(i%2),1.1,.09,'Tábua')
    for x,d,turn,l,paint,stripe,roll in ((7.9,-34.2,62.,4.6,'Verde','Amarelo',0.),(16.4,-34.8,-24.,4.2,'Branco','Encarnado',0.),(19.4,-24.1,20.,4.4,'Azul claro','Amarelo',8.)):
        bote(inclina(at('Estaleiro • botes',x,d,turn,.03),roll),l,paint,stripe,rng)
    for x,d in ((13.2,-31.4),(18.4,-32.),(20.9,-29.6),(9.8,-34.6),(10.9,-33.),(21.4,-24.4)):
        pessoa(at('Estaleiro • gente',x,d,rng.uniform(0.,360.)),rng)
    # A jetty of planks into the bay.
    f = Frame('Pontão')
    a, b = (4.,-36.8), (-.9,-31.2)
    n, t = hypot(b[0]-a[0],b[1]-a[1]), atan2(b[1]-a[1],b[0]-a[0])
    g = f.child(*a,-.42,degrees(t))
    for i in range(int(n/.17)):
        g.box(.17*i,0.,0.,.15,.95,.05,'Tábua' if i%3 else 'Tábua velha')
    for i in range(8):
        for s in (-1,1):
            g.tube((n*i/7,s*.46,-1.),(n*i/7,s*.46,.34 if i%2 else .1),.06,'Madeira',n=6)
    g.tube((n,-.4,0.),(n,-.4,1.5),.035,'Ferro',n=5)
    g.lump(n,-.4,1.6,.08,.08,.11,'Lanterna',n=6)
    # A lifebuoy on the outer post and a short ladder down to the red dinghy.
    for i in range(16):
        u, v = 2*pi*i/16,2*pi*(i+1)/16
        g.tube((n-.16*cos(u),-.47,.55+.16*sin(u)),(n-.16*cos(v),-.47,.55+.16*sin(v)),
               .045,'Branco' if not i%4 else 'Laranja',n=6)
    for u in (.32,.78):
        g.line([(n-u,.36,.014),(n-u,.36,.27),(n-u,.6,.27),(n-u,.6,-.63)],.025,'Inox',n=5)
    for z in (-.05,-.2,-.35,-.5):
        g.tube((n-.32,.6,z),(n-.78,.6,z),.027,'Inox',n=5)
    pessoa(Escala('Pontão',a[0]+.86*(b[0]-a[0]),a[1]+.86*(b[1]-a[1]),-.38,120.,k),rng)
    pessoa(Escala('Pontão',a[0]+.6*(b[0]-a[0]),a[1]+.6*(b[1]-a[1]),-.38,60.,k),rng,1.2)
    for x,d,turn,l,paint,stripe in ((-1.9,-33.3,142.,4.8,'Encarnado','Branco'),(2.6,-32.9,128.,4.6,'Azul','Amarelo'),(6.4,-29.4,30.,4.2,'Amarelo','Verde')):
        bote(Escala('Botes',x,d,rio(d)-.01,turn,k),l,paint,stripe,rng)
    luz(f,'Estaleiro • telheiro',(10.9,-31.8,1.2),26.,.25,'ffb566')
    luz(f,'Estaleiro • barcaça',(14.6,-32.6,3.),46.,.3,'ffc98e',(16.,-29.6,.4),evening=.02)
    luz(f,'Pontão • farol',(-.6,-31.4,1.),14.,.15,'ffc27c')


def quintal(x, d, turn, w, l, rng):
    """A walled garden with orange trees, beds of cabbage and a well."""
    z = chao('arrentela',x,d)
    f = Escala('Arrentela • quintais',x,d,z-.05,turn,.43)
    for a,b,p,q in ((0.,-.5*l,w+.26,.26),(0.,.5*l,w+.26,.26),(-.5*w,0.,.26,l-.26),(.5*w,0.,.26,l-.26)):
        f.box(a,b,.7,p,q,2.,'Cal')
        f.box(a,b,1.76,p+.18,q+(.18 if p > q else -.18),.14,'Telha clara')
    f.box(0.,0.,.06,w-.3,l-.3,.2,'Terra')
    for i in range(5):
        u = (i-2)*.17*w
        f.box(u,-.1*l,.2,.09*w,.66*l,.18,'Relva')
        for j in range(6):
            f.lump(u,(-.4+.12*j)*l,.36,.3,.3,.24,'Verde claro' if (i+j)%3 else 'Verde',rng,n=5,bands=2)
    lathe(f.child(-.32*w,.36*l),((0.,.7),(1.1,.7)),'Lioz',10)
    for u,v in ((.36,.34),(-.02,.38),(.38,-.36)):
        p = lugar(f,u*w,v*l)
        arvore(*p,rng.uniform(1.35,1.75),rng,'Plátano','Laranjeiras • Arrentela',8,fruit='Laranja')


def arrentela_alta(rng):
    """Houses, walled gardens and a lane above the boatyard, up to the corner of the frame."""
    plots = [(5.9,-43.2,16.,6.4,1,1),(10.9,-42.4,4.,6.6,1,5),(20.4,-42.2,-4.,7.,1,3),(25.6,-41.4,-10.,6.4,2,8),(31.6,-39.4,-16.,7.,1,2),(36.6,-37.,-20.,6.6,2,0),
             (1.7,-51.8,20.,6.6,2,10),(6.6,-50.2,10.,6.2,1,0),(16.2,-49.6,0.,6.8,2,6),(21.4,-50.,-4.,6.4,1,4),(31.,-47.6,-12.,7.,2,1),(36.6,-45.4,-16.,6.4,1,5),
             (.2,-60.,18.,6.8,1,3),(5.2,-58.6,10.,6.4,2,9),(10.2,-58.,4.,6.6,1,1),(20.,-58.4,-4.,7.,2,2)]
    for x,d,turn,w,floors,look in plots:
        f = Escala('Arrentela • casas',x,d,chao('arrentela',x,d)-.05,turn,.43)
        casa(f,w,rng.uniform(7.4,8.4),floors,fachadas[look],rng,kind=rng.choice(('gable','hip')),low=1.,attic=rng.random() < .3,wash=rng.random() < .5)
    for x,d,turn,w,l in ((15.7,-40.8,0.,9.,8.),(11.4,-49.,4.,8.4,8.6),(26.2,-49.,-8.,8.8,8.4),(15.2,-57.6,0.,8.6,8.4)):
        quintal(x,d,turn,w,l,rng)
    greens = ((3.,-45.6,2.6,'Oliveira'),(8.6,-46.2,2.9,'Plátano'),(13.6,-45.4,2.5,'Oliveira'),(18.6,-46.2,3.1,'Plátano'),(23.2,-46.4,2.6,'Oliveira'),(28.8,-43.8,2.9,'Plátano'),(-1.4,-55.8,2.6,'Oliveira'),(3.6,-54.6,3.,'Plátano'),(8.8,-54.4,2.5,'Oliveira'),(13.4,-53.4,2.8,'Plátano'),
              (18.8,-53.8,2.7,'Oliveira'),(28.,-31.6,3.1,'Plátano'),(32.6,-29.,2.8,'Oliveira'),(27.2,-24.8,2.5,'Oliveira'),(30.6,-23.8,3.2,'Plátano'),(24.6,-37.2,2.5,'Oliveira'),(30.2,-35.4,2.7,'Plátano'),(7.4,-38.4,2.1,'Oliveira'),(-.6,-49.2,2.1,'Plátano'))
    for x,d,h,family in greens:
        arvore(x,d,chao('arrentela',x,d),h,rng,family,'Crown clusters • Arrentela',14)
    for x,d,h in ((26.8,-35.2,4.2),(3.4,-40.6,3.4),(22.8,-37.8,3.7),(33.,-33.,4.)):
        palmeira(x,d,chao('arrentela',x,d),h,rng,near=True)
    for x,d in ((8.4,-45.4),(18.3,-44.6),(29.2,-45.4),(3.6,-52.6),(13.4,-55.),(24.4,-53.8)):
        f = Escala('Arrentela • candeeiros',x,d,chao('arrentela',x,d)-.03,0.,.43)
        candeeiro(f,4.6)
        luz(f,'Arrentela • candeeiro',(0.,-.7,4.9),34.,.25,'ffc27c')
    for x,d,r in ((8.4,-42.4,.8),(4.2,-49.4,.75),(18.2,-41.2,.7),(23.6,-41.,.75),(13.9,-49.4,.7),(28.6,-41.6,.8)):
        moita('Bougainvillea • Arrentela',x,d,chao('arrentela',x,d)+.35,r,'Buganvília',rng,(1,2,3,3,4),.95)
    for _ in range(90):
        x, d = rng.uniform(-3.,33.), rng.uniform(-62.,-21.)
        if dentro(arrentela,[x],[d])[0] > .9 and not (8.6 < x < 25. and -36. < d < -23.):
            moita('Bank scrub • Arrentela',x,d,chao('arrentela',x,d),rng.uniform(.3,.6),rng.choice(('Oliveira','Plátano','Plátano')),rng,(3,4,4,5),.8)


def baixa_mar(rng):
    """Low tide: flamingos and egrets, boats aground, stakes, and people digging for clams."""
    flock = [(-6.1,-2.6),(-6.7,-1.9),(-7.3,-2.5),(-7.6,-1.4),(-8.3,-1.9),(-8.6,-.9),(-6.5,-3.6),(-9.3,-1.5)]
    for x,d,n,spread in ((-13.6,-1.6,13,1.9),(-19.5,-6.4,11,2.2),(-11.4,-9.6,8,1.6),(-24.5,-1.,9,2.4)):
        done = 0
        while done < n:
            p, q = rng.gauss(x,spread), rng.gauss(d,.55*spread)
            if dentro(lodo,[p],[q])[0] > .25 and all(hypot(p-a,q-b) > .42 for a,b in flock):
                flock.append((p,q))
                done += 1
    for i,(x,d) in enumerate(flock):
        z = max(rio(d)-.02,chao('lodo',x,d))
        flamingo(Escala('Flamingos',x,d,z,rng.choice((0.,180.))+rng.uniform(-35.,35.),.47),rng.random() < .45)
    for x,d in ((-5.4,-5.6),(-6.2,-7.4),(-10.4,-4.4),(-14.8,-8.2),(-17.,.6),(-7.6,-17.),(-6.6,-30.)):
        garca(Escala('Garças',x,d,max(rio(d)-.02,chao('lodo',x,d)),rng.uniform(0.,360.),.62))
    aground = ((-8.4,-6.6,24.,5.,'Azul claro','Encarnado',13.),(-12.2,-13.4,-18.,5.4,'Encarnado','Amarelo',-12.),(-16.4,-11.,40.,4.6,'Verde','Branco',10.),(-9.4,-24.6,12.,5.2,'Amarelo','Azul',11.),(-15.,-22.4,150.,5.6,'Branco','Verde',12.),
               (-7.4,-37.,60.,5.,'Azul','Branco',-10.),(-22.,-14.6,8.,5.2,'Rosa forte','Branco',12.))
    for x,d,turn,l,paint,stripe,roll in aground:
        z = chao('lodo',x,d)
        bote(inclina(Escala('Botes no lodo',x,d,z-.06,turn,.43),roll),l,paint,stripe,rng)
        a = radians(turn)
        p = (x+3.3*cos(a),d+3.3*sin(a))
        f = Frame('Botes no lodo')
        cabo(f,(x+.21*l*cos(a),d+.21*l*sin(a),z+.36),(*p,z+.03),r=.014)
        f.tube((*p,z-.1),(*p,z+.35),.035,'Madeira',n=5)
    f = Frame('Estacas')
    for i in range(11):
        x, d = -5.1-.55*i-.2*sin(3.*i), -11.4-.5*i
        f.tube((x,d,-1.2),(x+.05*sin(5.*i),d,-.95+rng.uniform(.5,.95)),.045,'Madeira',n=5)
    for x,d in ((-9.8,-16.2),(-11.,-17.6),(-18.4,-3.4),(-13.4,-28.)):
        g = Escala('Mariscadores',x,d,chao('lodo',x,d)-.03,rng.uniform(0.,360.),.43)
        pessoa(g,rng,hat='Palha')
        g.tube((.3,-.2,1.2),(.75,-.7,0.),.025,'Madeira',n=4)
        g.tube((-.6,.1,0.),(-.6,.1,.34),.2,'Azul',.24,n=8)
        g.tube((-1.1,0.,-.1),(-1.1,0.,1.),.03,'Madeira',n=4)
        g.lump(-1.1,0.,1.1,.09,.09,.13,'Lanterna',n=6,bands=3)
        luz(g,'Mariscadores • lanterna',(-1.1,-.3,1.3),7.,.12,'ffc27c')
    for i in range(26):                                                # cordgrass and glasswort in tufts
        x, d = rng.uniform(-26.,-8.), rng.uniform(-56.,2.)
        if dentro(lodo,[x],[d])[0] < 2.4:
            continue
        for _ in range(rng.randint(3,7)):
            p, q = rng.gauss(x,.8), rng.gauss(d,.6)
            if any(hypot(p-a[0],q-a[1]) < 1.7 for a in aground):
                continue
            moita('Bank scrub • sapal',p,q,chao('lodo',p,q)+.04,rng.uniform(.16,.34),'Sapal',rng,(4,5,5,6),.42)


def carcaça(rng):
    """The ribs of an old barge in the mud, with a cormorant on the stern post and more birds in the pools."""
    x, d = -12.4, -34.7
    f = inclina(Escala('Barco velho',x,d,chao('lodo',x,d)-.1,14.,.43),13.)
    b = Barca(f,10.4,3.5,1.25,.5,1.7,1.2,0.,.55)
    for i in range(14):
        t = .06+.064*i
        for s in (-1,1):
            top = rng.choice((1.02,1.,.96,.72,.5) if s > 0 else (1.,.8,.62,.45,.3))
            u = b.pele(t,0.)[0]
            f.line([(u,0.,-.16),(u,s*.55*b.meia(t),-.12)]+[b.pele(t,v*top,s) for v in (.12,.4,.7,1.)],.075,'Casca',n=4)
    for t0,t1,v0,v1,s,mat in ((.04,.7,.8,.97,1,'Tábua velha'),(.3,.95,.5,.68,1,'Azul anil'),(.02,.5,.2,.38,1,'Tábua velha'),(.0,.34,.06,.24,-1,'Obra viva'),(.55,.97,.08,.26,-1,'Tábua velha'),(.78,1.,.34,.52,-1,'Azul anil')):
        b.faixa(t0,t1,v0,v1,mat,.05,s)
    f.beam((-4.9,0.,.04),(4.2,0.,.04),.3,.22,'Tábua velha')
    f.beam((-5.1,0.,-.2),(-5.35,0.,1.9),.24,.2,'Casca')
    f.line([(p,0.,q) for p,_,q in (b.pele(1.,v) for v in (-.1,.2,.5,.8,1.,1.2))],.13,'Casca',n=5)
    for u,v,turn,l in ((-1.6,-2.9,12.,2.6),(2.4,-2.6,-24.,1.9),(5.6,1.4,60.,2.2)):
        f.child(u,v,.0,turn).box(0.,0.,.06,l,.24,.07,'Tábua velha')
    g = f.child(-5.35,0.,1.9,205.)                                     # the cormorant dries its wings
    g.lump(0.,0.,.36,.13,.12,.27,'Pena preta',n=7,bands=4)
    g.line([(0.,-.04,.56),(0.,-.02,.72),(0.,-.12,.82)],.045,'Pena preta',n=5)
    g.tube((0.,-.13,.82),(0.,-.3,.84),.025,'Amarelo',.01,n=4)
    for s in (-1,1):
        g.face(virado(g,[(s*.08,0.,.54),(s*.42,.03,.66),(s*.56,.06,.34),(s*.3,.03,.16),(s*.08,0.,.2)]),'Pena preta')
    for x,d in ((-15.6,-30.7),(-16.5,-31.3),(-17.3,-30.5),(-16.2,-29.8),(-18.4,-31.2),(-14.9,-31.5)):
        flamingo(Escala('Flamingos',x,d,max(rio(d)-.02,chao('lodo',x,d)),rng.choice((0.,180.))+rng.uniform(-35.,35.),.47),rng.random() < .5)
    for x,d in ((-9.7,-42.9),(-15.4,-47.6),(-9.2,-49.8)):
        garca(Escala('Garças',x,d,max(rio(d)-.02,chao('lodo',x,d)),rng.uniform(0.,360.),.62))


def outra_banda(rng):
    """Amora on the west bank, the marsh and the tide mill of Corroios."""
    for x,d,turn,w,floors,look in ((-19.6,-9.6,64.,6.4,2,1),(-19.9,-6.6,70.,6.,2,3),(-20.2,-3.7,78.,6.6,3,0),(-20.9,-.8,72.,6.4,2,5),(-23.2,-10.8,58.,6.6,3,8),(-23.4,-7.4,64.,7.,2,2),(-23.8,-4.,74.,6.6,3,4),(-24.6,-.6,70.,6.8,2,10),(-21.8,-13.4,40.,6.4,2,6),(-26.8,-12.6,50.,7.,3,0),(-27.4,-8.6,60.,6.8,3,7),(-27.6,-4.6,70.,6.8,3,1)):
        f = Escala('Amora • casas',x,d,chao('amora',x,d)-.04,turn,.34)
        casa(f,w*1.25,9.,floors,fachadas[look],rng,kind=rng.choice(('gable','hip')),low=1.)
    for i in range(26):
        x, d = rng.uniform(-31.,-18.4), rng.uniform(-17.,2.6)
        if dentro(amora,[x],[d])[0] > .8 and all(hypot(x-a,d-b) > 2.2 for a,b in ((-19.6,-9.6),(-19.9,-6.6),(-20.2,-3.7),(-20.9,-.8),(-23.2,-10.8),(-23.4,-7.4),(-23.8,-4.),(-24.6,-.6),(-21.8,-13.4),(-26.8,-12.6),(-27.4,-8.6),(-27.6,-4.6))):
            arvore(x,d,chao('amora',x,d),rng.uniform(1.6,2.5),rng,rng.choice(('Oliveira','Plátano')),'Crown clusters • Amora',5)
    # The mill: a long white house on arches where the tide runs back into the bay.
    d = 13.3
    f = Escala('Moinho de maré',-15.5,d,rio(d),2.,.25)
    w, l, h = 25., 8.4, 6.2
    f.box(0.,.5*l,.5*h,w,l,h,'Cal')
    telhado(f.child(0.,.5*l),w,l,h,2.5,'Telha clara','hip',.35)
    f.box(-8.6,.5*l,.5*h+1.5,7.8,l+.3,h+3.,'Cal')
    telhado(f.child(-8.6,.5*l),7.8,l+.3,h+3.,2.2,'Telha','hip',.35)
    for i in range(5):                                                 # the wheels turn behind the arches
        u = -3.+3.2*i
        for r,y,mat in ((1.28,-.04,'Lioz'),(1.02,-.08,'Sombra')):
            f.face(virado(f,[(u-r,y,-.4),(u+r,y,-.4)]+[(u+r*cos(pi*k/10),y,.95+r*sin(pi*k/10)) for k in range(11)]),mat)
        janela(f,u,4.3,.95,1.15,'Azul',rng,bars=False)
    e = f.child(0.,-.16)
    for u,z in ((-10.8,4.3),(-8.6,4.3),(-6.4,4.3),(-10.8,7.4),(-8.6,7.4),(-6.4,7.4)):
        janela(e,u,z,.95,1.3,'Azul',rng,z < 5.,False)
    panel(e,-8.6,-.06,1.35,1.7,2.7,'Lioz')
    panel(e,-8.6,-.09,1.25,1.3,2.4,'Azul')
    e.box(-8.6,-.03,2.95,7.8,.1,.2,'Azul')
    f.box(0.,-.05,2.72,w,.12,.2,'Azul')
    f.box(0.,-.12,.0,w+.4,.3,.9,'Muralha molhada')
    e = f.child(.5*w,.5*l,0.,90.)
    if visivel(e):
        for u in (-2.2,2.2):
            janela(e,u,4.3,.95,1.15,'Azul',rng,bars=False)
    for a,b in (((.5*w,2.),(.5*w+13.,.5)),((-.5*w,3.),(-.5*w-15.,1.))):   # the dam of the mill pond
        n, t = hypot(b[0]-a[0],b[1]-a[1]), degrees(atan2(b[1]-a[1],b[0]-a[0]))
        g = f.child(*a,0.,t if b[0] > a[0] else t+180.)
        s = 1. if b[0] > a[0] else -1.
        g.box(s*.5*n,0.,.55,n,1.5,2.1,'Muralha')
        g.box(s*.5*n,0.,1.65,n,1.7,.16,'Lioz')
    for x,q,l_,paint,turn in ((-13.4,10.6,5.,'Encarnado',196.),(-17.2,9.4,4.6,'Verde',12.)):
        bote(Escala('Botes',x,q,rio(q)-.01,turn,.29),l_,paint,'Branco',rng)
    for x,q,h_ in ((-20.6,14.6,2.),(-22.4,13.2,1.7),(-24.6,15.4,2.2),(-19.6,17.4,1.8),(-27.4,13.6,2.1),(-30.,16.,2.3),(-26.,19.,1.9),(-22.4,20.,1.7)):
        (pinheiro if h_ > 1.9 else arvore)(x,q,chao('sapal',x,q),h_,rng,**(dict(name='Pinus pinea • Corroios') if h_ > 1.9 else dict(family='Oliveira',name='Crown clusters • Corroios',count=5)))
    for i in range(110):
        x, q = rng.uniform(-32.,-9.8), rng.uniform(7.2,22.4)
        if dentro(sapal,[x],[q])[0] > .2 and not (-19.6 < x < -11.8 and 12.4 < q < 16.):
            moita('Bank scrub • Corroios',x,q,chao('sapal',x,q)+.02,rng.uniform(.2,.42),'Sapal',rng,low=.45)
    for x,q in ((-10.6,10.9),(-10.4,14.2),(-11.6,17.6),(-10.2,18.4),(-20.4,8.8),(-22.6,8.4)):
        garca(Escala('Garças',x,q,max(rio(q)-.02,chao('sapal',x,q)),rng.uniform(0.,360.),.5))


def ponta_dos_corvos(rng):
    """The sand spit between the bay and the Tagus: dunes, umbrella pines and the walls of the old cod works."""
    stand = [(-2.7,27.9,.95),(-3.2,28.3,1.2),(-3.9,27.8,1.35),(-4.6,28.3,1.25),(-5.4,27.9,1.45),(-6.3,28.4,1.3),(-7.1,27.9,1.5),(-8.1,28.4,1.35),(-9.2,28.,1.5)]
    for i in range(60):
        x = rng.uniform(-28.,-10.)
        d = rng.uniform(26.6,31.)
        if dentro(corvos,[x],[d])[0] > .8 and all(hypot(x-a,d-b) > .8 for a,b,_ in stand):
            stand.append((x,d,rng.uniform(1.05,1.6)))
    for x,d,h in stand:
        if dentro(corvos,[x],[d])[0] > .25:
            pinheiro(x,d,chao('corvos',x,d),h,rng,count=5)
    f = Escala('Seca do bacalhau',-16.6,27.8,chao('corvos',-16.6,27.8)-.03,4.,.2)
    for u,w,h in ((-14.,9.,4.2),(-3.5,10.,3.2),(8.,9.,4.6),(17.,6.,3.)):
        f.box(u,2.,.5*h,w,4.,h,rng.choice(('Cal velha','Cal')))
        f.box(u,2.,h+.02,w-.8,3.2,.05,'Sombra')
        for i in range(3):
            panel(f,u+(i-1)*.3*w,-.03,.5*h,1.2,1.7,'Sombra')
    f.tube((12.6,4.,0.),(12.6,4.,9.5),.7,'Tijolo',.45,n=9)
    for i in range(46):
        x, d = rng.uniform(-32.,-1.5), rng.uniform(26.2,31.6)
        if dentro(corvos,[x],[d])[0] > .45 and d > 27.4:
            moita('Bank scrub • dunas',x,d,chao('corvos',x,d),rng.uniform(.14,.3),'Sapal',rng,low=.5)
    for x,d,turn,l,paint in ((-6.2,26.75,14.,5.4,'Encarnado'),(-10.8,26.55,-10.,5.,'Azul claro'),(-2.4,27.2,40.,4.8,'Amarelo')):
        bote(Escala('Botes',x,d,chao('corvos',x,d)-.02,turn,.21),l,paint,'Branco',rng)
    for i in range(9):
        x, d = rng.uniform(-18.,-1.8), rng.uniform(26.8,27.3)
        if dentro(corvos,[x],[d])[0] > .2:
            pessoa(Escala('Banhistas',x,d,chao('corvos',x,d),rng.uniform(0.,360.),.21),rng)


# --- Across the Tagus ------------------------------------------------------------------------

def longe(u, h, d, foot=None):
    """The point that appears at u, h metres of the frame above the far bank."""
    x, z = lens.at(u,(linha if foot is None else foot)-h/lens.rise,d)
    return float(x), float(z)


def ar(tone, share, glow=0., shade=.88):
    """A tone seen through the air. glow is the floodlight on it at night."""
    if not glow:
        return bd._matter(tone,share,.1,shade=shade,grain=1.4)
    label = 'Longe • %s %.2f %.2f'%(tone,share,glow)
    if label not in bpy.data.materials:
        bs = surface(label,tone,.85).node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value = color('%02x%02x%02x'%tuple(round(int(tone[i:i+2],16)*k) for i,k in ((0,1.),(2,.84),(4,.62))))
        for frame,phase in moments:
            key(bs.inputs['Emission Strength'],'default_value',glow*dict(dawn=.2,day=0.,evening=.05,dusk=.6,night=1.)[phase],frame)
        bd._fade(bpy.data.materials[label],share,.1)
    return bpy.data.materials[label]


def luzes(town, name, seen, share):
    """Keep the street lamps of a distant town and draw them as specks that are pale by day. Call the result after fill()."""
    found = []
    town.spark = lambda x,d,height=1.: found.append((x,d,town.ground(x,d)+1.1*town.storey*town.size(d))) if seen(x,d) else None
    def draw():
        label = 'Luz longe %.2f'%share
        bs = surface(label,'dccbad',.6).node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value = color('ffbf72')
        for frame,phase in moments:
            key(bs.inputs['Emission Strength'],'default_value',dict(dawn=1.6,day=0.,evening=.25,dusk=4.,night=7.)[phase],frame)
        bd._fade(bpy.data.materials[label],share,.1)
        f = Frame(name)
        for x,d,z in town._visible(found):
            f.lump(x,d,z,.028,.012,.028,label,n=4,bands=2)
        for ob in sc.objects:                                          # the panes of the dormers belong in the haze too
            if ob.name.startswith(town.name+' • blocks'):
                for slot in ob.material_slots:
                    if slot.material.name == 'Town • cool':
                        slot.material = bd._veiled('cool',1.6*share+.1)
    return draw


# Hills of Lisbon as (u, depth, reach to the side, reach in depth, height in the frame).
colinas = ((3.4,78.,1.35,7.,1.3), (4.9,84.,1.3,6.,1.15), (7.,88.,2.2,6.,1.3), (5.7,73.,.95,5.,.5), (.2,75.,1.2,7.,.8), (-.9,82.,1.6,7.,1.05), (-2.9,88.,2.,6.,1.3), (-4.6,78.,1.7,7.,.95), (-7.4,84.,2.2,7.,1.), (-10.5,80.,2.5,7.,1.1), (9.6,80.,2.2,7.,.9),
           (12.8,84.,2.6,7.,.75), (16.4,88.,2.4,5.,.5), (-14.6,84.,2.6,7.,.9))
ares_lisboa, ares_almada = (norte,.17,93.,.34), (24.,.05,57.,.17)


def serrania(u, d):
    """Height of Lisbon over the line of its bank, in metres of the frame."""
    u, d = np.asarray(u,float), np.asarray(d,float)
    return ease((d-norte-.6)/7.)*sum(h*np.exp(-((u-a)/p)**2-((np.minimum(d,b)-b)/q)**2) for a,b,p,q,h in colinas)


_us, _ls = np.arange(-34.,24.,.25), np.arange(norte,94.,.5)
_alto = serrania(*np.meshgrid(_us,_ls,indexing='ij'))
_visto = _alto >= np.maximum.accumulate(_alto,1)-.05
_fora = {}


def lisboa(x, d):
    """The ground of Lisbon."""
    d = max(norte,d)
    where = round(x,3), round(d,3)
    if where not in _fora:
        u = x*lens.scale(d,rio(norte))
        _fora[where] = longe(u,float(serrania(u,d)),d)[1]
    return _fora[where]


def a_vista(x, d):
    """True where hills in front do not hide the ground."""
    u = x*lens.scale(d,rio(norte))
    if not (-18. < u < 17.6 and norte+.4 < d < 93.):
        return False
    return bool(_visto[int((u+34.)/.25),int((d-norte)/.5)])


def marco(name, u, d, turn=0., lift=0., k=1.):
    """A frame on the ground of Lisbon whose metre is k metres of the picture."""
    s = lens.scale(d,rio(norte))
    x = u/s
    return Escala('Lisboa • '+name,x,d,lisboa(x,d)+lift/s,turn,k/s)


def torre_lisboeta(f, x, d, w, h, wall, cap, dark):
    """A bell tower with its lantern."""
    f.box(x,d,.5*h,w,w,h,wall)
    f.box(x,d,h,1.2*w,1.2*w,.05*h,wall)
    panel(f,x,d-.54*w,.8*h,.4*w,.2*h,dark)
    lathe(f.child(x,d,1.02*h),((0.,.5*w),(.12*h,.44*w),(.2*h,.22*w),(.3*h,.03*w)),cap,8)


def santa_engracia():
    """The National Pantheon: a white dome over a body with rounded walls and four square corners."""
    share = .22
    white, pale, dark, dome = ar('fbf5e8',share,.42), ar('efe4cf',share,.36), ar('7d8593',share), ar('fffaf0',share,.5)
    f = marco('Santa Engrácia',5.75,73.4,8.,.07,1.08)
    lathe(f,((0.,.44),(.36,.44),(.36,.47),(.39,.47),(.39,.43),(.43,.42)),white,20)
    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
        f.box(i*.37,j*.37,.23,.22,.22,.46,white)
        f.box(i*.37,j*.37,.47,.25,.25,.03,pale)
    for u in (-.22,0.,.22):
        panel(f,u,-.445+.12*abs(u),.17,.06,.2,dark)
    panel(f,0.,-.45,.1,.11,.2,dark)
    lathe(f,((.4,.31),(.45,.31),(.45,.27),(.66,.27),(.66,.3),(.69,.3)),white,20)
    for i in range(16):
        a = 2*pi*i/16
        g = f.child(0.,0.,0.,degrees(a))
        if visivel(g):
            panel(g,0.,-.272,.55,.05,.13,dark)
    lathe(f,[(.69+.27*sin(a),.285*cos(a)) for a in (0.,.25,.5,.75,1.,1.22)],dome,20)
    lathe(f,((.94,.085),(1.04,.08),(1.04,.1),(1.06,.1),(1.11,.03)),white,10)
    f.tube((0.,0.,1.1),(0.,0.,1.18),.012,'Ferro',n=4)


def sao_vicente():
    """São Vicente de Fora: a white front with two towers and the long monastery."""
    share = .24
    white, pale, dark, roof = ar('fbf5e8',share,.36), ar('efe4cf',share,.3), ar('828a98',share), ar('c8694a',share)
    f = marco('São Vicente de Fora',4.72,75.6,-6.,.05,1.1)
    f.box(0.,.3,.24,.42,.7,.52,white)
    f.box(0.,.3,.51,.46,.74,.03,pale)
    f.box(.68,.36,.15,.95,.5,.34,white)
    f.box(.68,.36,.34,1.,.56,.05,roof)
    for s in (-1,1):
        torre_lisboeta(f,s*.2,-.04,.13,.62,white,pale,dark)
    for i in range(3):
        panel(f,(i-1)*.12,-.055,.1,.06,.13,dark)
        panel(f,(i-1)*.12,-.055,.34,.055,.1,dark)
    for i in range(6):
        for z in (.1,.24):
            panel(f,.32+.14*i,.105,z,.045,.07,vidros[2+(i+int(9*z))%3])


def castelo_de_sao_jorge(rng):
    """The Moorish castle on its hill: ten square towers, walls with battlements, pines and the flag."""
    share = .2
    stone, light, dark = ar('d9bd8c',share,.62), ar('e9d3a6',share,.62), ar('7d6a55',share)
    f = marco('Castelo de São Jorge',3.38,77.4,4.,.06,1.12)
    plan = [(-.92,-.3),(-.55,-.42),(-.1,-.46),(.34,-.44),(.74,-.34),(.86,.05),(.6,.36),(.1,.42),(-.4,.4),(-.84,.18)]
    heights = .3,.42,.36,.46,.38,.34,.42,.5,.4,.34
    for (a,b),(c,e),h in zip(plan,plan[1:]+plan[:1],heights):
        n = hypot(c-a,e-b)
        g = f.child(a,b,0.,degrees(atan2(e-b,c-a)))
        g.box(.5*n,0.,.1,n,.05,.34,stone)
        k = max(3,round(n/.055))
        for i in range(k):
            g.box((i+.5)*n/k,0.,.285,.028,.05,.035,light)
    for (a,b),h in zip(plan,heights):
        f.box(a,b,.5*h-.05,.17,.17,h+.1,stone)
        f.box(a,b,h+.005,.19,.19,.02,light)
        for i,j in ((-1,-1),(0,-1),(1,-1),(-1,0),(1,0),(-1,1),(0,1),(1,1)):
            f.box(a+i*.072,b+j*.072,h+.035,.042,.042,.045,light)
        panel(f,a,b-.087,.62*h,.02,.07,dark)
    f.box(.02,0.,.2,.6,.3,.4,light)
    f.tube((.1,.42,.5),(.1,.42,.98),.012,'Inox',.008,n=4)
    tricolour('Lisboa • bandeira do castelo',*lugar(f,.1,.42,.97),.2*f.k,('2f7d4c','2f7d4c','c5322f','c5322f','c5322f'),radians(200.),vertical=True)
    for i in range(34):                                                # umbrella pines below and inside the walls
        u, q = rng.uniform(-1.25,1.25), rng.choice((-.62,-.75,-.95,-1.2,-1.45,-1.7,.05))
        x, d, _ = lugar(f,u,q)
        pinheiro(x,d,lisboa(x,d)-.03,rng.uniform(.3,.44)*f.k,rng,'Pinus pinea • Castelo',2)


def baixa_pombalina():
    """The Praça do Comércio: yellow arcades round the square, two towers at the river and the white arch behind."""
    share = .17
    yellow, white, roof, dark = ar('f3c55b',share,.42), ar('fbf3e2',share,.44), ar('c8694a',share), ar('6d6a72',share)
    f = marco('Praça do Comércio',1.72,norte+.75,3.,.01)
    f.box(0.,.5,.012,2.1,1.7,.03,ar('dccdb0',share))
    for s in (-1,1):
        for x,d,w,l in ((s*.82,.75,.16,1.3),(s*.5,1.42,.62,.16)):
            f.box(x,d,.11,w,l,.2,yellow)
            f.box(x,d,.225,w+.03,l+.03,.03,white)
            f.box(x,d,.25,.7*w,.9*l if l > w else .7*l,.05,roof)
        f.box(s*.82,.1,.17,.22,.22,.32,yellow)
        f.box(s*.82,.1,.335,.25,.25,.025,white)
        lathe(f.child(s*.82,.1,.35),((0.,.13),(.08,.05)),roof,4)
        for i in range(3):
            panel(f,s*.82+(i-1)*.065,-.013,.07,.036,.09,dark)
            panel(f,s*.82+(i-1)*.065,-.013,.22,.032,.06,vidros[(i+2)%5])
        for i in range(8):
            panel(f,s*(.25+.07*i),1.335,.065,.036,.085,dark)
            panel(f,s*(.25+.07*i),1.335,.16,.03,.05,vidros[(2*i+1)%5])
        for i in range(14):                                           # the inner sides of the wings
            g = f.child(s*.738,.22+.09*i,0.,-90.*s)
            if visivel(g):
                panel(g,0.,-.004,.065,.05,.085,dark)
    f.box(0.,1.42,.2,.36,.2,.38,white)
    f.box(0.,1.42,.4,.4,.23,.03,white)
    f.box(0.,1.38,.46,.13,.1,.1,white)
    f.face(virado(f,[(-.075,1.315,.02),(.075,1.315,.02)]+[(.075*cos(pi*k/8),1.315,.18+.08*sin(pi*k/8)) for k in range(9)]),dark)
    f.box(0.,.72,.07,.07,.07,.12,white)
    f.lump(0.,.72,.17,.05,.03,.05,ar('5f8f7b',share),n=6)
    for s in (-1,1):                                                   # the two columns at the landing
        f.tube((s*.12,-.1,-.05),(s*.12,-.1,.14),.014,white,n=6)
    g = marco('Sé',2.72,70.6,-10.,-.03)
    stone = ar('ddc7a0',share,.44)
    for s in (-1,1):
        g.box(s*.13,0.,.17,.13,.13,.4,stone)
        for i in (-1,0,1):
            g.box(s*.13+i*.045,-.05,.385,.025,.025,.035,stone)
        panel(g,s*.13,-.07,.27,.045,.08,dark)
    g.box(0.,.03,.12,.16,.12,.3,stone)
    g.face(virado(g,[(.05*cos(2*pi*i/12),-.035,.17+.05*sin(2*pi*i/12)) for i in range(12)]),vidros[4])
    g.box(0.,.4,.1,.3,.7,.26,stone)
    g.box(0.,.4,.24,.32,.72,.04,roof)


def outros_marcos():
    """Graça, Estrela, Amoreiras, the Carmo, the cranes of Alcântara and the towers of the Parque das Nações."""
    white, pale, dark, roof = ar('faf3e4',.27,.34), ar('ecdfc8',.27,.28), ar('7f8795',.27), ar('c56a4c',.27)
    f = marco('Graça',4.2,82.6,-4.,-.03)
    f.box(0.,.2,.13,.95,.3,.32,white)
    f.box(0.,.2,.3,1.,.36,.05,roof)
    torre_lisboeta(f,-.36,-.02,.11,.46,white,pale,dark)
    f = marco('Basílica da Estrela',-4.5,77.2,6.,-.03)
    f.box(0.,.3,.16,.42,.8,.38,white)
    for s in (-1,1):
        torre_lisboeta(f,s*.24,-.02,.12,.42,white,white,dark)
    f.prism([(-.2,.3),(.2,.3),(0.,.4)],-.12,.1,white)
    lathe(f.child(0.,.42,.3),((0.,.17),(.2,.17),(.2,.19),(.22,.19)),white,14)
    lathe(f.child(0.,.42,.52),[(.2*sin(a),.18*cos(a)) for a in (0.,.3,.6,.9,1.2)],white,14)
    lathe(f.child(0.,.42,.7),((0.,.05),(.09,.045),(.14,.01)),white,8)
    glass = 'c7d3de','d9c3c6','b9cdd6'
    f = marco('Amoreiras',-2.7,87.,-8.,-.04)
    for i,(x,h) in enumerate(((-.42,.52),(0.,.6),(.42,.54))):
        f.box(x,0.,.5*h,.3,.3,h,bd.facade(glass[i],.055,.05,pane=(.7,.7),lit=.3,haze=.28))
        f.box(x,0.,h+.03,.2,.2,.08,ar(glass[i],.28))
    f = marco('Alcântara',-7.6,norte+.5,4.,0.)
    for i in range(3):
        x = -1.1+.55*i
        for s in (-1,1):
            f.beam((x-.1,s*.05,0.),(x-.06,s*.05,.42),.022,.022,ar('d2553c',.18))
            f.beam((x+.1,s*.05,0.),(x+.06,s*.05,.42),.022,.022,ar('d2553c',.18))
        f.beam((x,-.36,.34),(x,.3,.36),.02,.035,ar('d2553c',.18))
        f.tube((x,.0,.36),(x,0.,.5),.014,ar('d2553c',.18),n=4)
        f.tube((x,0.,.5),(x,-.34,.35),.008,ar('d2553c',.18),n=3)
    for i in range(16):
        f.box(-1.4+.12*i,.2,.045+.05*(i%3),.105,.05,.09+.1*(i%3),ar(('c95a3f','4f86b2','e0b64a','5d9a72','d9d6cd')[i%5],.18))
    glassy = ar('cfe0ea',.27)
    f = marco('Torre Vasco da Gama',14.4,norte+.8,0.,0.)
    f.tube((0.,0.,0.),(0.,0.,1.2),.028,white,.018,n=7)
    pts = [(.02+.3*sin(pi*i/10)**.9,1.02*i/10+.06) for i in range(11)]
    for (a,b),(c,e) in zip(pts,pts[1:]):
        f.tube((a,0.,b),(c,0.,e),.016,white,n=5)
        f.face(virado(f,[(.0,-.01,b),(a,-.01,b),(c,-.01,e),(.0,-.01,e)]),glassy)
    f.lump(0.,0.,1.02,.1,.07,.05,white,n=9,bands=4)
    f.lump(0.,0.,1.23,.02,.02,.03,'Luz vermelha',n=5,bands=2)
    for i,(u,d) in enumerate(((13.1,68.),(13.62,68.4))):
        f = marco('Torres de São Gabriel e São Rafael',u,d,0.,-.03)
        s = 1 if i else -1
        loft(f,[[(-.11,-.09,z),(.11,-.09,z),(.13*(1.+.2*s*t),.02,z),(.11,.11,z),(-.11,.11,z),(-.13*(1.-.2*s*t),.02,z)] for z,t in ((0.,0.),(.4,.5),(.78,1.))],bd.facade('c9d6de',.05,.045,pane=(.8,.7),lit=.42,haze=.25))
        f.prism([(-.13,.78),(.13,.78),(.13*s,1.02)],-.09,.2,white)


def cidade_de_lisboa(rng):
    """The town on its hills, from the docks of Alcântara to the Parque das Nações."""
    t = bd.City('Lisboa',1755,near=norte,far=93.,top=linha,level=mare,turn=.3,shrink=.82,cell=(2.5,2.05),storey=.15,pitch=.115,street=.12,haze=ares_lisboa[1::2],start=norte+.35)
    t.ground = lambda x,d: lisboa(x,d)+.012
    for u,d,w,l in ((5.75,72.9,2.,3.),(4.9,75.2,2.2,2.4),(3.38,76.4,3.3,3.8),(1.72,norte+1.45,3.2,2.9),(2.72,70.9,.9,1.6),(4.2,82.8,1.6,.9),(-4.5,77.5,1.1,1.5),(-2.7,87.,1.9,.9),(-8.,norte+.6,3.4,1.),(14.4,norte+.8,1.2,.9),(13.36,68.2,1.7,1.)):
        t.reserve(u/lens.scale(d,rio(norte)),d,w,l,.05)
    def kinds(x, d):
        u, h = x*lens.scale(d,rio(norte)), float(serrania(x*lens.scale(d,rio(norte)),d))
        n = float(bd._noise(np.array([.3*x]),np.array([.3*d]),77)[0])
        if hypot((u-3.38)/1.6,(d-74.)/4.) < 1. and h > .6:
            return 'copse'                                             # the slope below the castle
        if u > 10.5 or u < -12.:
            return 'estate' if n > -.1 else 'quarter'
        if 2.2 < u < 6.2 and d < 82.:
            return 'old'
        return 'park' if n > .42 else 'quarter'
    lamps = luzes(t,'Lisboa • candeeiros',a_vista,.12)
    t.fill(kinds,walls=('fdf8ee','fbf3e4','fdf8ee','f8e8c9','f5dcab','f2cfb4','efbfa9','d5e1e5','fbf5e9'),roofs=('cf8a6b','c67d60','d99a78','bd7359','cd8f72'),roof=('hip','gable','hip'),rise=.17,floors=(4,5,5,6,6),slabs=(6,8,9,11),where=a_vista,fit=True,
           lamps=0,lit=.36,leafy=.9,pines=.3,cypress=.1,trees=('4d6a45','5c7d4e','769656','466242'),lawn='8f9c66',paving='d3c5a8',drape=True)
    lamps()
    t.stats()
    # The hillsides between the houses, seen through the same air.
    # Continue the shoreline through the gap behind the Barreiro sails.
    us, ds = np.arange(-31.,25.6,.5), np.array(list(np.arange(norte+.2,93.,1.2))+[93.])
    U, D = np.meshgrid(us,ds,indexing='ij')
    points = []
    for u,d in zip(U.ravel(),D.ravel()):
        x, z = longe(u,float(serrania(u,d))-.012,d)
        points.append(xyz(x,float(d),z))
    n = len(ds)
    mesh('Plain',points,[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(us)-1) for j in range(n-1)],bd._matter('b7ab88',ares_lisboa,.1,shade=.8,grain=1.2),True)
    # Quays, warehouses and planes along the river.
    f = Frame('Lisboa • frente ribeirinha')
    quay, tree = ar('e6d9bf',.17), bd._matter('6f8b57',ares_lisboa,.1,shade=.6,grain=3.)
    s = lens.scale(norte,rio(norte))
    f.box(-8.*.5/s*1.,norte+.28,rio(norte)+.02,46./s,.5,.16,quay)
    livre = -99.
    for i in range(70):
        u = -17.+.5*i+rng.uniform(-.12,.12)
        if .6 < u < 2.8 or u > 17.4:
            continue
        x = u/s
        if rng.random() < .4 and x-.3 > livre:
            w = min(rng.uniform(.5,.95),2.*(x-livre)-.12)
            livre = x+.5*w
            f.box(x,norte+.62,rio(norte)+.2,w,.3,.24,rng.choice((ar('f6ecd8',.18),ar('eec27a',.18),ar('dfe4e2',.18))))
            f.box(x,norte+.62,rio(norte)+.34,w+.05,.36,.05,ar('c8694a',.18))
        elif rng.random() < .8:
            f.lump(x,norte+.5,rio(norte)+.24,.2,.14,.17,tree,rng,n=6)
        f.lump(x+.2,norte+.06,rio(norte)+.24,.035,.02,.035,'Lanterna',n=5,bands=2)


# Outline of Almada in the frame: (u, depth of the shore, depth of the ridge, height of the ridge).
almada = np.array(((-40.,22.,56.,.05),(-30.,24.5,56.,.12),(-22.,27.,55.,.2),(-18.6,28.,55.,.3),(-17.2,28.6,55.,.66),(-16.2,29.,55.,.92),(-15.2,29.5,55.,.8),(-14.2,30.,54.6,.36),(-12.6,31.,54.,.02),(-9.6,36.,52.5,-.24),(-7.6,41.,50.5,-.46),(-5.4,45.,48.6,-.78),(-4.7,46.2,47.4,-.88))).T


def outeiro(u, d):
    """Height of Almada over the line of the far bank, in metres of the frame."""
    shore, ridge, high = (np.interp(u,almada[0],row) for row in almada[1:])
    low = (linha-lens.see(0.,shore,rio(shore))[1])*lens.rise
    t = np.clip((d-shore)/np.maximum(.5,ridge-shore),0.,1.)
    return low+(high-low)*t**.72+.07*bd._fractal(.9*np.asarray([u]),.25*np.asarray([d]),61,3)[0]*min(1.,3.*t)


def banda_sul(x, d):
    where = -1000.+round(x,3), round(d,3)
    if where not in _fora:
        u = x*lens.scale(d,rio(d))
        _fora[where] = longe(u,float(outeiro(u,d)),d)[1]
    return _fora[where]


def em_terra(x, d):
    u = x*lens.scale(d,rio(d))
    return u < -4.9 and np.interp(u,almada[0],almada[1])+.4 < d < np.interp(u,almada[0],almada[2])


def almada_e_ponte():
    """Almada on its ridge, Cristo Rei above the strait, and the red bridge."""
    t = bd.City('Almada',1834,near=24.,far=57.,top=linha,level=rio(24.),turn=.34,shrink=.42,cell=(3.7,3.),storey=.235,pitch=.18,street=.2,haze=ares_almada[1::2],start=22.)
    t.ground = lambda x,d: banda_sul(x,d)+.01
    xr = -16.1/lens.scale(54.4,rio(54.4))
    t.reserve(xr,53.4,3.,4.6)
    def kinds(x, d):
        u = x*lens.scale(d,rio(d))
        n = float(bd._noise(np.array([.17*x]),np.array([.2*d]),71)[0])
        if hypot((u+16.1)/1.5,(d-53.)/6.) < 1. or u < -21.+2.*n and d > 36.:
            return 'copse'
        return 'copse' if n > .34 else 'estate' if n > .16 and u < -11. else 'quarter' if n > -.16 else 'villas'
    lamps = luzes(t,'Almada • candeeiros',em_terra,.06)
    t.fill(kinds,walls=('faf5ea','f6efe0','f3e2c4','efcf9c','edbfa0','cfdbe0','f8f3e8'),roofs=('c8714f','bd6447','d38460'),roof=('hip','hip','flat'),rise=.2,floors=(2,3,3,4),slabs=(5,6,7,8),where=em_terra,fit=True,lamps=0,lit=.36,leafy=1.1,pines=.5,cypress=.05,
           trees=('43613e','55794a','6e9150','3a563b'),lawn='8b9b60',paving='c0b194',drape=True)
    lamps()
    t.stats()
    us, ts = np.arange(-40.,-4.6,.6), np.linspace(-.06,1.,16)
    points = []
    for u in us:
        shore, ridge = np.interp(u,almada[0],almada[1]), np.interp(u,almada[0],almada[2])
        for q in ts:
            d = shore+(ridge-shore)*q
            x, z = longe(u,float(outeiro(u,d))-.02-.5*(q < 0.),d)
            points.append(xyz(x,float(d),z))
    n = len(ts)
    mesh('Channel',points,[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(len(us)-1) for j in range(n-1)],bd._matter('a89f74',ares_almada,.1,shade=.8,grain=1.1),True)
    # Cristo Rei with open arms on his four piers.
    d = 54.4
    share = .16
    pale, robe = ar('e9dcc4',share,.5), ar('f1e7d2',share,.6)
    f = Escala('Cristo Rei',xr,d,banda_sul(xr,d)-.03,30.,1.32/lens.scale(d,rio(d)))
    f.box(0.,0.,.03,.5,.44,.08,pale)
    for i in (-1,1):
        for j in (-1,1):
            loft(f,[[(i*a+p*b,j*a*.85+q*b,z) for p,q in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,a,b in ((.06,.135,.045),(.45,.1,.034),(.68,.09,.034))],pale)
    f.box(0.,0.,.69,.28,.25,.08,pale)
    f.box(0.,0.,.75,.33,.29,.035,pale)
    f.box(0.,0.,.79,.12,.11,.05,pale)
    z0, h = .81, .36
    rings = [[(a*h*cos(2*pi*i/12),b*h*sin(2*pi*i/12),z0+z*h) for i in range(12)] for z,a,b in ((0.,.135,.115),(.3,.115,.095),(.6,.115,.088),(.74,.125,.08),(.8,.075,.06),(.83,.04,.04))]
    loft(f,rings,robe)
    f.lump(0.,-.01*h,z0+.9*h,.042*h,.046*h,.062*h,robe,n=8,bands=5)
    for s in (-1,1):
        for (x,z,r),(y,w,q) in zip(((.05,.74,.05),(.2,.735,.05),(.38,.735,.034)),((.2,.735,.05),(.38,.735,.034),(.5,.755,.012))):
            f.tube((s*x*h,0.,z0+z*h),(s*y*h,0.,z0+w*h),r*h,robe,q*h,n=7)
        f.shape([(s*.08*h,y,z0+.79*h) for y in (-.03*h,.03*h)]+[(s*.4*h,y,z0+.76*h) for y in (-.02*h,.02*h)]+[(s*.38*h,y,z0+.64*h) for y in (-.02*h,.02*h)]+[(s*.1*h,y,z0+.5*h) for y in (-.04*h,.04*h)],
                ((0,2,4,6),(7,5,3,1),(0,1,3,2),(2,3,5,4),(4,5,7,6)),robe)
    ponte_25_de_abril()


def ponte_25_de_abril():
    """The suspension bridge between Almada and Alcântara."""
    red, pier = ar('c4472f',.13,.3), ar('d9d0c0',.13)
    (xa,za), (xb,zb) = longe(-14.9,.8,55.4), longe(-6.2,.84,65.4)
    a, b = np.array((xa,55.4)), np.array((xb,65.4))
    n = float(np.hypot(*(b-a)))
    f = Frame('Ponte 25 de Abril',xa,55.4,0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    deck = lambda s: za+(zb-za)*s/n
    s1, s2 = .27*n, .76*n
    half = .17
    top = {}
    for s in (s1,s2):
        x, d, _ = lugar(f,s,0.)
        u = x*lens.scale(d,rio(d))
        top[s] = z = longe(u,2.02,d)[1]
        w = rio(d)
        f.box(s,0.,w+.05,.42,.62,.34,pier)
        for q in (-1,1):
            f.box(s,q*half,.5*(w+z),.085,.075,z-w,red)
            f.lump(s,q*half,z+.06,.03,.03,.04,'Luz vermelha',n=5,bands=2)
        hs = [w+.25,deck(s)-.12]+[deck(s)+(z-deck(s))*k for k in (.34,.67,1.)]
        for p,q in zip(hs,hs[1:]):
            f.beam((s,-half,p),(s,half,q),.035,.03,red)
            f.beam((s,half,p),(s,-half,q),.035,.03,red)
            f.box(s,0.,q,.06,2*half,.05,red)
    k = 60
    for i in range(k):
        p, q = n*i/k, n*(i+1)/k
        for y in (-half,half):
            for low in (0.,-.13):
                f.tube((p,y,deck(p)+low),(q,y,deck(q)+low),.022,red,n=4)
            f.tube((p,y,deck(p)-(.13 if i%2 else 0.)),(q,y,deck(q)-(0. if i%2 else .13)),.012,red,n=3)
    f.shape([(s,y,deck(s)+z) for s in (0.,n) for z in (-.02,.02) for y in (-half-.03,half+.03)],((0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)),ar('a7685a',.13))
    def cable(s):
        if s < s1:
            return deck(0.)+.02+(top[s1]-deck(0.)-.02)*max(0.,s/s1)**1.12
        if s > s2:
            return deck(n)+.02+(top[s2]-deck(n)-.02)*max(0.,(n-s)/(n-s2))**1.12
        t = (s-s1)/(s2-s1)
        low = deck(.5*n)+.1
        return (top[s1]*(1.-t)+top[s2]*t)*(2*t-1)**2+low*(1.-(2*t-1)**2)
    line = [n*i/72 for i in range(73)]
    line = sorted(line+[s1,s2])
    for y in (-half,half):
        f.line([(s,y,cable(s)) for s in line],.02,red,n=5)
        for i in range(1,48):
            s = n*i/48
            if cable(s) > deck(s)+.06:
                f.tube((s,y,deck(s)),(s,y,cable(s)),.006,red,n=3)
    for i in range(26):
        s = n*(i+.5)/26
        f.lump(s,-half-.02,deck(s)+.07,.02,.02,.02,'Lanterna',n=5,bands=2)
    for s,w in ((.06*n,.7),(.93*n,.8),(.98*n,.8)):                     # viaduct at both ends
        x, d, _ = lugar(f,s,0.)
        f.box(s,0.,deck(s)-.13-.5*w,.07,.24,w,pier)


def ponte_vasco_da_gama():
    """The long white bridge upstream, with its cable-stayed main span."""
    white, stay = ar('fbf6ea',.12,.42), ar('f1ece0',.12)
    a, b = (14.9/lens.scale(63.4,rio(63.4)),63.4), (35./lens.scale(56.,rio(56.)),56.)
    n = hypot(b[0]-a[0],b[1]-a[1])
    f = Frame('Ponte Vasco da Gama',*a,0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    towers = .27*n, .43*n
    def deck(s):
        return rio(lugar(f,s,0.)[1])+.26+.4*exp(-((s-.35*n)/(.17*n))**2)
    k = 90
    for i in range(k):
        p, q = n*i/k, n*(i+1)/k
        f.shape([(s,y,deck(s)+z) for s in (p,q) for z in (-.05,.03) for y in (-.14,.14)],((0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)),white)
        if i%2 == 0 and not towers[0]+.2 < p < towers[1]-.2:
            x, d, _ = lugar(f,p,0.)
            f.box(p,0.,.5*(deck(p)+rio(d))-.1,.05,.2,deck(p)-rio(d)+.1,white)
        if i%4 == 0:
            f.lump(p,-.13,deck(p)+.08,.022,.022,.022,'Lanterna',n=5,bands=2)
    for s in towers:
        x, d, _ = lugar(f,s,0.)
        z = longe(x*lens.scale(d,rio(d)),1.75,d)[1]
        for q in (-1,1):
            f.tube((s,q*.09,rio(d)-.1),(s,q*.2,deck(s)),.075,white,.065,n=6)
            f.tube((s,q*.2,deck(s)),(s,q*.05,z),.065,white,.045,n=6)
        f.lump(s,0.,z+.04,.03,.03,.04,'Luz vermelha',n=5,bands=2)
        for i in range(1,10):
            for m in (-1,1):
                f.tube((s,-.05,z-.05*i),(s+m*.17*i,-.12,deck(s+m*.17*i)),.009,stay,n=3)


def moinhos_de_alburrica(rng):
    """The white windmills on the sand point of Barreiro."""
    for u,d,h in ((21.7,49.4,1.),(24.3,48.3,1.),(27.4,47.6,1.05)):
        z = chao('barreiro',u,d)
        f = Escala('Moinhos de Alburrica',u,d,z-.03,-14.,.17*h)
        lathe(f,((0.,2.7),(7.2,2.1),(7.2,2.35),(7.5,2.35)),ar('faf5e9',.1,.2),14)
        lathe(f,((7.5,2.3),(10.,.15)),ar('8d5a42',.1),14)
        panel(f,0.,-2.7,1.1,1.1,2.,ar('3d78b4',.1))
        panel(f,.2,-2.42,4.8,.7,.9,ar('6b7c90',.1))
        f.tube((0.,0.,8.4),(0.,-3.2,8.7),.16,ar('7a5a42',.1),n=6)
        for i in range(8):
            a = 2*pi*i/8+.2
            tip = (5.4*cos(a),-3.1,8.7+5.4*sin(a))
            f.tube((0.,-3.1,8.7),tip,.07,ar('7a5a42',.1),n=4)
            if i%2 == 0:
                e = a+.62
                f.face(virado(f,[(1.2*cos(a),-3.15,8.7+1.2*sin(a)),(5.2*cos(a),-3.15,8.7+5.2*sin(a)),(4.4*cos(e),-3.05,8.7+4.4*sin(e))]),ar('f8f1e0',.1))
    white, roof = ar('f4ebda',.1), ar('c9694a',.1)
    for i in range(24):
        x, d = rng.uniform(28.,47.), rng.uniform(47.2,52.4)
        if dentro(barreiro,[x],[d])[0] > .6:
            w, h = rng.uniform(.8,1.5), rng.uniform(.45,1.1)
            f = Frame('Barreiro',x,d,chao('barreiro',x,d)-.03,rng.choice((8.,-8.,14.)))
            f.box(0.,0.,.5*h,w,.7,h,white)
            f.box(0.,0.,h+.06,w+.08,.78,.13,roof)
            for k in range(3):
                panel(f,(k-1)*.3*w,-.36,.6*h,.12,.17,vidro(rng))
    for x,d,h in ((23.2,49.6,.9),(26.2,50.,1.1),(29.4,48.6,1.),(31.6,50.4,1.2),(34.6,48.,1.)):
        pinheiro(x,d,chao('barreiro',x,d),h,rng,'Pinus pinea • Barreiro',4)


# --- Afloat ----------------------------------------------------------------------------------

def catamara(f, l, rng):
    """A ferry of the line Seixal to Lisbon, in real metres."""
    w = .27*l
    for s in (-1,1):
        loft(f,[[(-.5*l,s*.34*w-a,z),(.36*l+c,s*.34*w-a,z),(.5*l+c,s*.34*w,z),(.36*l+c,s*.34*w+a,z),(-.5*l,s*.34*w+a,z)] for z,a,c in ((-.5,.07*w,-.04*l),(1.9,.15*w,0.))],'Azul escuro')
    f.box(-.03*l,0.,2.5,.94*l,w,1.3,'Branco')
    prism(f,[(-.47*l,-.48*w),(.36*l,-.48*w),(.45*l,-.2*w),(.45*l,.2*w),(.36*l,.48*w),(-.47*l,.48*w)],3.1,5.7,'Branco')
    prism(f,[(-.38*l,-.44*w),(.2*l,-.44*w),(.28*l,-.2*w),(.28*l,.2*w),(.2*l,.44*w),(-.38*l,.44*w)],5.7,8.,'Branco')
    f.box(-.02*l,0.,3.,.96*l,1.01*w,.35,'Laranja')
    for s,turn in ((-1,0.),(1,180.)):
        g = f.child(0.,s*.482*w,0.,turn)
        if visivel(g):
            for z,a,b in ((4.6,-.44,.34),(6.9,-.35,.18)):
                n = 15
                for i in range(n):
                    panel(g,(a+(b-a)*(i+.5)/n)*l*(1. if s < 0 else -1.),(-.03 if z < 5. else .035*w),z,.8*(b-a)*l/n,1.1,vidro(rng,True))
    f.box(.14*l,0.,8.8,.1*l,.5*w,1.5,'Branco')
    f.box(.15*l,0.,9.,.1*l,.51*w,.7,'Azul escuro')
    f.tube((.1*l,0.,9.),(.08*l,0.,13.),.12,'Branco',.06,n=5)
    f.lump(.08*l,0.,13.2,.2,.2,.24,'Luz branca',n=5,bands=2)
    f.box(-.32*l,0.,8.8,.06*l,.3*w,1.8,'Laranja')


def navio(f, l):
    """A cruise ship at the terminal below Alfama."""
    white, navy = ar('fbf7ee',.16,.3), ar('28456b',.16)
    w = .13*l
    prism(f,[(-.5*l,-.5*w),(.38*l,-.5*w),(.5*l,0.),(.38*l,.5*w),(-.5*l,.5*w)],-.02,.055*l,navy)
    for i in range(5):
        a, b, z = -.47+.012*i, .36-.035*i, (.055+.02*i)*l
        f.box(.5*(a+b)*l,0.,z+.009*l,(b-a)*l,.94*w,.018*l,white)
        for k in range(26):
            panel(f,(a+(b-a)*(k+.5)/26)*l,-.475*w,z+.009*l,.019*l,.009*l,vidros[(3*k+i)%6])
    f.box(-.2*l,0.,.18*l,.07*l,.4*w,.06*l,ar('d4503a',.16))
    f.tube((.2*l,0.,.15*l),(.2*l,0.,.21*l),.004*l,white,n=4)


def caiaque(x, d, turn, paint, shirt, side):
    """A K4 crew in mid-stroke, training between the moorings."""
    f = Escala('Canoagem • treino',x,d,rio(d),turn,.47)
    previous = None
    for u,b,r in ((-5.5,.012,.25),(-4.,.192,.17),(-2.5,.29,.16),(1.8,.3,.17),(4.,.19,.23),(5.5,.01,.32)):
        ring = [(u,0.,-.18),(u,b,.02),(u,b,r),(u,-b,r),(u,-b,.02)]
        if previous:
            for k,m in enumerate(('Branco',paint,paint,paint,'Branco')):
                j = (k+1)%len(ring)
                f.face([previous[k],previous[j],ring[j],ring[k]],m)
        previous = ring
    # The hands meet the same shaft. The lower blade enters the water.
    def shaft(t):
        return .426+.15*t,.83*side*t,.414-.64*t

    for i in range(4):
        c = f.child(-2.38+1.5*i,0.,.17)
        skin = ('Pele morena','Pele clara','Pele','Pele morena')[i]
        c.lump(.09,0,0,.42,.233,.068,'Azul escuro',n=7)
        c.tube((-.09,0,0),(.02,0,.3),.146,paint,.18,n=7)
        c.tube((.02,0,.3),(.09,0,.55),.18,shirt,.212,n=7)
        c.lump(.128,0,.726,.124,.114,.15,skin,n=7)
        cap = 'Branco' if shirt != 'Branco' else 'Encarnado'
        c.lump(.114,0,.819,.148,.123,.094,cap,n=7)
        c.box(.238,0,.81,.151,.17,.016,cap)
        c.tube(shaft(-.84),shaft(.84),.035,'Preto',n=5)
        for s in (-1,1):
            c.line([(.084,.157*side*s,.497),(.2-.12*s,.31*side*s,.5-.142*s),shaft(.36*s)],.05,skin,n=5)
            c.tube(shaft(.74*s),shaft(1.15*s),.064,paint,.117,n=5)
        c.lump(.58,.88*side,-.152,.21,.082,.047,'Branco',n=6,bands=2)
        for j in range(3):
            c.lump(.39-.09*j,(.94+.06*j)*side,-.12+.14*sin(.85*(i+j)),.041,.026,.044,'Branco',n=4,bands=2)
    f.lump(-5.,0.,.26,.073,.068,.078,'Luz branca',n=5,bands=2)
    luz(f,'Canoagem • proa',(3.4,0.,.56),1.4,.1,'ffdba6')


def no_rio(rng):
    """Everything under way, from the same list that draws the wakes."""
    def at(i, name, real):
        x, d, turn, l, _ = rota[i]
        return Escala(name,x,d,rio(d)-.01,turn,l/real)
    for crew in treino:
        caiaque(*crew)
    catamara(at(2,'Catamarã',30.),30.,rng)
    f = at(3,'Cacilheiro',28.)
    b = Barca(f,28.,7.4,1.7,.2,.5,1.,0.,.7,12,.1)
    b.casca(((.2,'Azul escuro'),(.8,'Laranja'),(1.,'Branco')))
    for z,a,c,w in ((1.6,-.44,.34,6.6),(4.1,-.36,.26,5.8)):
        f.box(.5*(a+c)*28.,0.,z+1.2,(c-a)*28.,w,2.4,'Branco')
        f.box(.5*(a+c)*28.,0.,z+2.45,(c-a)*28.+.6,w+.5,.25,'Laranja')
        for s in (-1,1):
            for i in range(9):
                f.box((a+(c-a)*(i+.5)/9)*28.,s*.5*w,z+1.4,1.6,.08,1.1,vidros[(2*i+1)%5])
    f.box(3.6,0.,7.4,3.2,3.4,2.,'Branco')
    f.box(3.7,0.,7.6,3.2,3.5,.9,'Azul escuro')
    f.tube((-3.,0.,6.6),(-3.5,0.,9.6),1.,'Laranja',.9,n=8)
    f = at(4,'Botes',5.)
    bote(f,5.,'Azul claro','Encarnado',rng,2,True)
    for i,paint,stripe,tones in ((5,'Encarnado','Branco',('Vela tinta','Vela tinta 2')),(6,'Verde','Amarelo',('Vela crua','Vela crua 3'))):
        canoa(at(i,'Canoas do Tejo',7.5),7.5,paint,stripe,tones,rng)
    s = lens.scale(norte-.9,rio(norte))
    navio(Frame('Navio de cruzeiro',5.75/s,norte-.7,rio(norte)-.02,2.),2.5)
    for x,d,z,turn,span,bank in ((1.4,-3.,1.3,24.,.8,.1),(-.2,2.2,2.2,38.,.72,-.06),(-10.4,-.6,1.7,10.,.75,.05),(2.8,-1.6,1.1,150.,.8,.1),(4.,-.8,1.5,168.,.7,-.08),(12.6,3.,3.4,200.,.8,.05),(14.2,1.6,3.9,190.,.72,-.05),(-14.8,3.2,1.6,30.,.7,.08),(6.4,-9.,.8,20.,.85,.1),(20.4,-9.,1.6,170.,.8,.06),(-19.6,7.6,2.4,340.,.62,.1)):
        gaivota(Frame('Gaivotas',x,d,z,turn),span,bank)
    for x,d,mat in ((3.4,3.8,'Encarnado'),(8.6,1.2,'Verde'),(-2.,-9.,'Encarnado'),(1.4,-20.,'Verde'),(9.8,-15.,'Amarelo'),(17.6,-11.6,'Encarnado'),(-1.7,24.4,'Verde')):
        k = medida(d)
        f = Escala('Boias',x,d,rio(d)-.05,0.,k)
        f.lump(0.,0.,.25,.42,.42,.4,mat,n=8,bands=4)
        f.tube((0.,0.,.5),(.05,0.,1.3),.06,'Ferro',.03,n=4)
    for x,d,turn,l,paint,stripe in ((8.8,-7.9,24.,4.8,'Encarnado','Branco'),(11.6,-9.4,40.,5.2,'Azul','Amarelo'),(15.4,-13.4,28.,4.8,'Branco','Azul'),(9.6,-19.4,60.,5.,'Verde','Encarnado'),(5.8,-15.7,34.,4.6,'Amarelo','Verde'),(-2.2,-23.4,50.,4.8,'Azul claro','Branco'),(5.6,-25.4,20.,4.6,'Rosa forte','Branco')):
        bote(Escala('Botes',x,d,rio(d)-.01,turn,.43),l,paint,stripe,rng)


# --- The horizon -----------------------------------------------------------------------------

def horizonte():
    """Sintra far away on the left, the woods of Monsanto behind Lisbon, and the hills of Loures on the right."""
    serra = [(-34.,.5),(-31.,.6),(-28.4,.7),(-26.4,.9),(-24.8,1.25),(-23.4,1.75),(-22.4,2.05),(-21.6,1.9),(-20.8,2.2),(-20.2,2.34),(-19.6,2.1),(-18.8,2.16),(-17.9,1.8),(-16.8,1.45),(-15.6,1.2),(-14.,.95),(-12.2,.8),(-10.4,.66),(-8.,.55),(-4.,.5),(0.,.5)]
    crest = bd.mountains('Serra de Sintra',serra,150.,linha,haze=.44,sky=.12,rugged=.42,rock=('a5a0a0','7f7c84'),cover=('55705f','74886a'),treeline=1.5,canopy=.03,mist=.16,seed=23,detail=.9)
    x, d, z = (float(v) for v in crest.crest(-20.2))
    f = Escala('Valley • Palácio da Pena',x,d-.1,z-.03,0.,1./lens.scale(d,z))
    for u,w,h,tone in ((-.1,.12,.12,'e0a24c'),(.02,.1,.19,'c4604a'),(.13,.14,.1,'e0a24c')):
        f.box(u,0.,.5*h,w,.05,h,ar(tone,.42))
    f.lump(.02,0.,.2,.045,.03,.04,ar('e8c078',.42),n=7)
    f.box(-.12,0.,.15,.03,.05,.09,ar('e0a24c',.42))
    monsanto = [(-32.,.2),(-24.,.3),(-18.,.45),(-15.,.72),(-12.6,1.05),(-10.4,1.4),(-8.4,1.62),(-6.6,1.7),(-4.8,1.52),(-3.,1.28),(-1.2,1.1),(1.,1.02),(4.,1.05),(7.,.95),(10.,.8),(13.,.62),(16.,.4),(18.,.2)]
    bd.hills('Monsanto',monsanto,122.,linha,haze=.3,woods=('46664d','6d8757'),detail=.9,seed=9)
    loures = [(-2.,.2),(2.,.9),(5.,1.25),(8.,1.2),(11.,1.42),(14.,1.3),(17.,1.5),(20.,1.2),(23.,.95),(26.,.8),(29.,.62),(33.,.5)]
    bd.hills('Montachique',loures,144.,linha,haze=.45,woods=('56716a','86966f'),detail=.8,seed=12,lights=(60,8.,31.))
    leziria = [(12.,.05),(15.,.16),(18.,.2),(22.,.17),(26.,.24),(30.,.2),(34.,.22)]
    bd.hills('Lezíria',leziria,112.,linha,haze=.32,woods=('5e7a58','93a26c'),detail=.7,seed=14)


# --- Build -----------------------------------------------------------------------------------

group('09  •  Horizonte')
horizonte()
group('10  •  Tejo')
tejo()
terras()
group('11  •  Lisboa')
santa_engracia()
sao_vicente()
castelo_de_sao_jorge(Random(11))
baixa_pombalina()
outros_marcos()
cidade_de_lisboa(Random(12))
ponte_vasco_da_gama()
group('12  •  Almada e a ponte')
almada_e_ponte()
group('13  •  Seixal')
frente_ribeirinha()
igreja()
casario(Random(16))
outra_margem(Random(28))
vida_do_cais(Random(17))
nauticos(Random(18))
group('14  •  Barcos do Tejo')
amoroso(Random(19))
baia_do_seixal(Random(20))
no_rio(Random(21))
group('15  •  Margens')
ponta_dos_corvos(Random(22))
outra_banda(Random(23))
baixa_mar(Random(24))
carcaça(Random(28))
estaleiro(Random(25))
arrentela_alta(Random(26))
moinhos_de_alburrica(Random(27))
finish()

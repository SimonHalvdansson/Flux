"""Oviedo. Santa María del Naranco on its meadow, the city in its bowl below and the Sierra del Aramo behind.

The view looks south-south-east, at 160 degrees, down the slope of Monte Naranco. West is on the right, and so is the
evening sun. The hall runs from east to west: the long north side with the double stair faces up the slope to the
viewer, the west loggia looks to the right. It is turned 30 degrees further than the compass asks, to open that loggia
to the eye. The bearings of the city and of the mountains are drawn together, their order is kept. San Miguel de Lillo
stands 240 metres away up the slope and has come closer, and the congress palace has stepped out from behind the hall.
The farm with its granary, the orchard and the spring are typical, not real ones.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from hillside import Batch, TreeSpan, aim_camera, color, foliage, key, moments

pitch, target = 14., 4.8
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import archivolt, lathe, polygon, rings, saloon, strollers, tyre_offset

lens = bd.Lens()
azar = Random(812)
sede, nivel, giro, masa = (0.,1.5), 2., -radians(51.), .57      # the hall: place, ground, turn, frame metres per metre
lillo, finca, horreo = (13.8,-25.), (-15.6,-22.4), (-10.2,-27.6)


# --- Materials ---------------------------------------------------------------------------

def silleria(name, warm, cool, mortar, course, turn, blend=.6):
    """Coursed stone for walls that stand at a right angle to each other."""
    mat = surface(name,warm,.84,texture=(cool,(2.3,2.6,3.4),.014))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    where = add('ShaderNodeNewGeometry').outputs['Position']
    along, split, uv, bond, body = (add('ShaderNode'+k) for k in ('VectorMath','SeparateXYZ','CombineXYZ','TexBrick','MixRGB'))
    along.operation = 'DOT_PRODUCT'
    along.inputs[1].default_value = xyz(cos(turn)-sin(turn),sin(turn)+cos(turn),0.)
    link(where,along.inputs[0])
    link(where,split.inputs[0])
    link(along.outputs['Value'],uv.inputs[0])
    link(split.outputs[2],uv.inputs[1])
    link(uv.outputs[0],bond.inputs[0])
    for slot,value in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(mortar)),('Scale',1.),
                       ('Brick Width',2.1*course),('Row Height',course),('Mortar Size',.05*course),('Mortar Smooth',.7)):
        bond.inputs[slot].default_value = value
    bs = tree.nodes['Principled BSDF']
    body.inputs[0].default_value = blend
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])


giro_casa, giro_horreo = radians(38.), radians(21.)
silleria('Sillar','dfc08d','b99865','8d7350',.19,giro)
silleria('Mampuesto','c9ab7b','977c5b','75614a',.085,giro,.7)
silleria('Piedra de Lillo','ccb48d','9c8767','7a684f',.09,giro,.7)
silleria('Piedra de casa','b9aa92','84785f','6a604e',.12,giro_casa,.7)
silleria('Muro seco','b9b09a','807862','4f4a3d',.13,0.,.8)
silleria('Muro seco oscuro','9a927d','6a6350','45402f',.12,.4,.8)
for name,tone,shade in (
        ('Sillar claro','ead0a0','c7a46f'), ('Fondo','8d7352','5f4c36'), ('Losa','c0b08f','93856a'), ('Senda','cbb78d','a58e66'),
        ('Musgo','8a9458','5f6b3a'), ('Roca','b4ac9b','7f7868'), ('Roca oscura','948d7e','645e53'), ('Cal','f3ebdb','d7c8ad'), ('Asfalto','77767a','5b5a5e'), ('Tierra','a98a5e','7a6242'), ('Heno','d9b765','ad8a40'), ('Maíz','ecb63a','c4851f')):
    surface(name,tone,.82,texture=(shade,(2.6,2.8,3.1),.014))
for name,tone,shade in (('Castaño','7c5236','4d3121'), ('Castaño claro','a3764c','73502f'), ('Castaño viejo','8c7862','5d4d3d')):
    surface(name,tone,.7,texture=(shade,(5.,5.,.7),.01))
for name,tone,shade in (('Teja','d2865a','9c5839'), ('Teja vieja','bb734b','824a32'), ('Teja clara','d9996c','ad6b4a')):
    city_bond(surface(name,tone,.8,texture=(shade,(1.5,1.7,2.2),.018)),course=.085)
for name,tone in (('Morro','e6d3b8'), ('Cuerno','e7dcc0'), ('Pezuña','3b3029'), ('Ubre','d9a58c'), ('Lana','ece3d2'), ('Lana negra','4a4038'), ('Geranio','d23b3b'), ('Agua','6f9aa5')):
    surface(name,tone,.7,texture=(tone,(3.,3.,3.),.004))
for name,tone,shade in (('Vaca rubia','a97a50','7d5437'), ('Vaca parda','785440','4f3629'), ('Vaca clara','c6a27c','a07a55')):
    surface(name,tone,.75,texture=(shade,(1.6,1.6,1.2),.006))
surface('Acero blanco','f2f1ec',.34,.1)
surface('Costilla','d3dade',.4,.1)
surface('Hierro','33383a',.45,.4)
surface('Farol','ffd693',.32,glow=6.)
for i,(tone,shade,glow) in enumerate((('4a3a2c','2b221b',.05), ('ffb763','c9722e',1.1), ('6b6257','3b3530',.02))):
    surface('Vano %d'%i,tone,.5,texture=(shade,(4.,4.,3.),.004),glow=glow)


class Marco(city_parts):
    """Local axes inside a shared mesh: u to the right, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Marco) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def caja(self, u0, u1, v0, v1, w0, w1, m):
        self.block((u0+u1)/2,(v0+v1)/2,(w0+w1)/2,u1-u0,v1-v0,w1-w0,m)

    def bulto(self, u, v, w, ru, rv, rw, m, n=8, capas=5, rng=None):
        """A closed round body, uneven if it gets a random source."""
        vs, fs = [(u,v,w-rw)], []
        for j in range(1,capas):
            a = pi*(j/capas-.5)
            for i in range(n):
                k = rng.uniform(.82,1.16) if rng else 1.
                vs.append((u+k*ru*cos(a)*cos(2*pi*i/n),v+k*rv*cos(a)*sin(2*pi*i/n),w+k*rw*sin(a)))
        vs.append((u,v,w+rw))
        last = 1+(capas-2)*n
        for i in range(n):
            k = (i+1)%n
            fs += [(0,1+k,1+i),(last+i,last+k,len(vs)-1)]
            fs += [(1+j*n+i,1+j*n+k,1+j*n+n+k,1+j*n+n+i) for j in range(capas-2)]
        self.add(vs,fs,m)

    def piramide(self, u, v, rows, m):
        """Square outlines (height, half width) on top of each other."""
        rings(self,[[(u+a*k,v+c*k,z) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,k in rows],m)

    def arco(self, u, v, z, w, h, m, n=8):
        """A round-headed pane in a wall."""
        self.add([(u-w/2,v,z),(u+w/2,v,z)]+[(u+w/2*cos(pi*i/n),v,z+h-w/2+w/2*sin(pi*i/n)) for i in range(n+1)],[tuple(range(n+3))],m)


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def curva(points, step=.3):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    q, fina = [points[0],*points,points[-1]], []
    for a,b,c,e in zip(q,q[1:],q[2:],q[3:]):
        for j in range(12):
            t = j/12
            fina.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in (0,1)))
    fina.append(points[-1])
    out, walked = [], 0.
    for (a,b),(c,e) in zip(fina,fina[1:]):
        n = hypot(c-a,e-b)
        while walked <= n:
            t = walked/max(n,1e-9)
            out.append((a+t*(c-a),b+t*(e-b),atan2(e-b,c-a)))
            walked += step
        walked -= n
    return out+[(*fina[-1],out[-1][2])]


# --- The slope ---------------------------------------------------------------------------
group('09  •  Ladera del Naranco')
filo = np.array([(-36.,-17.),(-22.,-12.),(-14.,-8.),(-10.4,-5.),(-8.2,-.6),(-6.4,5.2),(-4.4,9.4),(-1.8,10.),(1.2,7.4),(4.4,3.4),(7.2,-.8),(10.,-5.),(14.,-8.4),(22.,-12.),(36.,-17.)]).T


def borde(x):
    """The brow, where the meadow breaks away towards the city."""
    return sum(np.interp(x+o,*filo) for o in np.linspace(-1.1,1.1,7))/7.


def cuesta(x, d):
    z = nivel+.052*np.maximum(0.,-6.-d)+.02*np.maximum(0.,x-6.)
    return z+.5*bd._fractal(.075*x,.075*d,41,3)*suave((-9.-d)/9.)


rellanos = [(x,d,r,s,float(cuesta(x,d))) for (x,d),r,s in ((lillo,4.6,3.4),(finca,5.2,3.),(horreo,2.6,2.6))]    # levelled ground


def ladera(x, d):
    x, d = np.asarray(x,float), np.asarray(d,float)
    z = cuesta(x,d)
    for a,b,r,s,h in rellanos:
        w = 1.-suave((np.hypot(x-a,d-b)-r)/s)
        z = z*(1.-w)+w*h
    t = np.maximum(0.,d-borde(x))
    return z-.62*(np.sqrt(t*t+5.)-sqrt(5.))


def suelo(x, d):
    return float(ladera(x,d))


def pradera():
    """Pasture in patches of mown and rough grass, bracken on the bank and earth where feet and hooves go."""
    tree = surface('Prado','6d8f38',.9,texture=('50752f',(.7,.7,.7),.03)).node_tree
    bs = tree.nodes['Principled BSDF']
    add, link = tree.nodes.new, tree.links.new
    out = bs.inputs['Base Color'].links[0].from_socket
    for label,scale,low,high in (('Siega',(1.1,1.1,1.1),'7b953f','98a24d'), ('Umbría',(1.6,1.6,1.6),'3a622a','4f782f'), ('Monte',(3.2,3.2,3.2),'5a6a31','8f8a47'),
                                 ('Pisado',(2.6,2.6,2.6),'97804f','bfa676')):
        share, noise, shade, mix, size = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','ValToRGB','MixRGB','VectorMath')]
        share.attribute_name = label
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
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


caminos = {       # paths: points and width
    'subida': ([(-5.8,-80.),(-6.6,-68.),(-8.8,-57.),(-8.,-47.),(-4.4,-38.),(-2.2,-29.),(-3.6,-20.),(-5.4,-12.),(-4.6,-6.2),(-2.6,-3.6)],1.2),
    'explanada': ([(-5.6,1.6),(-4.4,-1.8),(-2.4,-3.9),(.8,-5.2),(4.2,-5.4),(6.4,-3.6)],1.1),
    'lillo': ([(-2.6,-28.),(1.4,-25.4),(5.6,-23.8),(9.6,-23.4)],.75),
    'finca': ([(-2.8,-24.6),(-6.4,-23.2),(-9.8,-22.2),(-12.4,-22.6)],.85),
    'fuente': ([(5.4,-23.9),(7.5,-25.6),(8.5,-29.),(8.2,-34.),(8.8,-41.),(8.4,-48.),(7.2,-54.2),(5.7,-60.6),(5.5,-61.6)],.6),
}
trazas = {k: curva(p) for k,(p,_) in caminos.items()}
muros = [         # dry-stone walls: points, with gaps where a path passes
    [(-20.,-13.6),(-15.6,-13.2),(-11.8,-14.4),(-8.6,-13.8),(-6.6,-11.8)],
    [(-4.2,-33.6),(-6.,-38.),(-10.2,-46.4),(-10.8,-56.6),(-8.6,-67.),(-7.6,-80.)],
    [(-1.4,-32.4),(3.,-33.8),(6.8,-34.2)], [(9.6,-34.),(14.4,-33.4),(19.,-33.8),(26.,-34.6)],
    [(-3.,-39.4),(-6.2,-47.4),(-6.9,-56.4),(-4.8,-67.),(-4.,-80.)],
    [(-5.8,-52.6),(-.6,-54.4),(5.6,-53.4)], [(8.4,-54.4),(11.4,-55.4),(17.,-55.)],
    [(7.6,-19.6),(10.6,-17.),(15.,-16.6),(20.6,-18.4),(26.,-22.)],
]
tapias = [curva(q,.34) for q in muros]


def paso(x, d):
    """Metres to the edge of the nearest path."""
    return min(min(hypot(x-a,d-b) for a,b,_ in trazas[k][::2])-w/2 for k,(_,w) in caminos.items())


def terreno():
    pradera()
    xs, ds = np.arange(-33.,33.01,.38), np.arange(-80.,27.,.38)
    X, D = np.meshgrid(xs,ds,indexing='ij')
    Z = ladera(X,D)
    n = len(ds)
    i, j = np.meshgrid(np.arange(len(xs)-1),np.arange(n-1),indexing='ij')
    k = (i*n+j).ravel()
    cerca, tapia = np.full(X.shape,99.), np.full(X.shape,99.)
    for name,(_,w) in caminos.items():
        for a,b,_ in trazas[name][::2]:
            cerca = np.minimum(cerca,np.hypot(X-a,D-b)-w/2)
    ob = mesh('Sloping meadow',[xyz(*p) for p in np.stack((X,D,Z-.03*suave((.05-cerca)/.2)),-1).reshape(-1,3).tolist()],
              np.stack((k,k+n,k+n+1,k+1),1).tolist(),'Prado',True)
    for linea in tapias:
        for a,b,_ in linea[::2]:
            tapia = np.minimum(tapia,np.hypot(X-a,D-b))
    llano = np.minimum(np.hypot(X-finca[0],D-finca[1])-4.4,np.hypot(X-horreo[0],D-horreo[1])-2.2)
    llano = np.minimum(llano,np.hypot(X-lillo[0],D-lillo[1])-3.6)
    # Each field has its own green. The walls and the lane part them.
    lane = np.interp(D,*np.array([(b,a) for a,b,_ in trazas['subida']]).T)
    medio = np.interp(X,*np.array([(a,b) for q in (muros[2],muros[3]) for a,b in q]).T)
    bajo = np.interp(X,*np.array([q for k in (5,6) for q in muros[k]]).T)
    siega = np.where(X < lane,np.where(D < -36.,.75,.1),np.where(D < bajo,.2,np.where(D < medio,.9,np.where(X > 6.8,.35,.05))))
    siega = siega*suave((np.abs(X-lane)-.8)/1.2)*suave((tapia-.3)/.9)
    campos = dict(Siega=siega+.3*bd._fractal(.4*X,.4*D,51,3),
                  Umbría=.75*suave((bd._fractal(.3*X+3.,.34*D,52,4)-.12)/.25)*(1.-.6*siega)+.6*suave((.7-tapia)/.6),
                  Monte=suave((D-borde(X)+1.2+1.8*bd._fractal(.5*X,.5*D,53,3))/1.6)*.9,
                  Pisado=np.maximum(suave((.34+.6*bd._fractal(1.2*X,1.2*D,54,3)-cerca)/.45)*.7,suave((.5+2.4*bd._fractal(.6*X,.6*D,55,3)-llano)/1.6)*.4))
    for label,values in campos.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel())


terreno()
for name,(_,w) in caminos.items():
    p = city_parts()
    for i,(a,b) in enumerate(zip(trazas[name],trazas[name][1:])):
        orilla = [w*.5*(1.+.1*sin(1.9*j)+.07*sin(4.3*j)) for j in (i,i+1)]
        for l,r in ((-1.,-.33),(-.33,.33),(.33,1.)):
            esquinas = [(q[0]+k*sin(q[2]),q[1]-k*cos(q[2])) for q,k in ((a,l*orilla[0]),(a,r*orilla[0]),(b,r*orilla[1]),(b,l*orilla[1]))]
            p.face([(x,d,suelo(x,d)+.012+.003*list(caminos).index(name)) for x,d in esquinas][::-1],'Senda')
    p.draw('Ground cover • '+name,0,0,0)
p = city_parts()
for k,linea in enumerate(tapias):
    corte = []                           # outlines across the wall: foot and top on the left, top and foot on the right
    for i,(x,d,t) in enumerate(linea):
        z, h, r = suelo(x,d), .46+.045*sin(1.3*i+k)+.03*sin(3.7*i), .15+.012*sin(2.9*i)
        corte.append([(x+o*q*sin(t),d-o*q*cos(t),z+w) for o,q,w in ((-1,r+.03,-.2),(-1,r,h),(1,r,h),(1,r+.03,-.2))])
        for u in (-.09,.08):
            Marco(p,x,d,z,t).bulto(u+azar.uniform(-.02,.02),azar.uniform(-.03,.03),h,azar.uniform(.09,.13),.165,azar.uniform(.05,.08),azar.choice(('Muro seco','Muro seco oscuro','Musgo','Muro seco')),6,3,azar)
    for e,f in zip(corte,corte[1:]):
        p.add(e+f,[(4,0,1,5),(5,1,2,6),(6,2,3,7)],'Muro seco')
    p.add(corte[0]+corte[-1],[(0,3,2,1),(4,5,6,7)],'Muro seco')
p.draw('Muros de piedra seca',0,0,0)


# --- Santa María del Naranco -------------------------------------------------------------
group('10  •  Santa María del Naranco')


def vanos(b, u0, u1, w0, w1, v, grueso, huecos, m, pasos=9):
    """A wall between u0 and u1 with round-headed openings (centre, width, sill, springing), reveals included."""
    left = u0
    for u,w,sill,spring in sorted(huecos):
        if u-w/2-left > .001:
            b.caja(left,u-w/2,v,v+grueso,w0,w1,m)
        if sill-w0 > .001:
            b.caja(u-w/2,u+w/2,v,v+grueso,w0,sill,m)
        arco = [(u-w/2*cos(pi*i/pasos),spring+w/2*sin(pi*i/pasos)) for i in range(pasos+1)]
        for (a,h),(c,k) in zip(arco,arco[1:]):
            b.add([(q,y,z) for y in (v,v+grueso) for q,z in ((a,h),(c,k),(c,w1),(a,w1))],
                  [(0,1,2,3),(7,6,5,4),(1,0,4,5),(3,2,6,7)],m)
        left = u+w/2
    if u1-left > .001:
        b.caja(left,u1,v,v+grueso,w0,w1,m)


def tejado(b, largo, ancho, z, alto, m='Teja', vuelo=.3, testa=.2, grueso=.14, paso=.4):
    """A gabled roof with its ridge along u, centred on the origin of b. Ribs stand for the rows of barrel tiles."""
    a, q = largo/2+testa, ancho/2
    k = alto/q
    for s in (-1,1):
        (v0,z0), (v1,z1) = (s*(q+vuelo),z-vuelo*k+grueso), (0.,z+alto+grueso)
        orden = (0,1,2,3) if s < 0 else (3,2,1,0)
        b.add([(-a,v0,z0),(a,v0,z0),(a,v1,z1),(-a,v1,z1)],[orden],m)
        b.add([(-a,v0,z0-grueso),(a,v0,z0-grueso),(a,v1,z1-grueso),(-a,v1,z1-grueso)],[orden[::-1]],'Castaño')
        b.add([(-a,v0,z0-grueso),(a,v0,z0-grueso),(a,v0,z0),(-a,v0,z0)],[orden],m)
        for e in (-1,1):
            b.add([(e*a,v0,z0-grueso),(e*a,v1,z1-grueso),(e*a,v1,z1),(e*a,v0,z0)],[(0,1,2,3) if e*s < 0 else (3,2,1,0)],m)
        n = max(2,round(2*a/paso))
        for i in range(n):
            u, r = -a+(i+.5)*2*a/n, .3*paso
            b.add([(u-r,v0,z0),(u,v0,z0+.42*r),(u+r,v0,z0),(u-r,v1,z1),(u,v1,z1+.42*r),(u+r,v1,z1)],
                  [(0,1,4,3),(1,2,5,4)] if s < 0 else [(3,4,1,0),(4,5,2,1)],m)
    n = max(1,round(2*a/.62))
    for i in range(n):
        u0, u1 = -a+2*a*i/n, min(a,-a+2*a*(i+1.06)/n)
        b.add([(u,v,z+alto+grueso+h) for u,f in ((u0,1.),(u1,.86)) for v,h in ((-.17*f,-.02),(-.09*f,.13*f),(.09*f,.13*f),(.17*f,-.02))],
              [(4,5,1,0),(5,6,2,1),(6,7,3,2),(0,1,2,3),(7,6,5,4)],m)


def faldon(b, u0, u1, v0, v1, z0, z1, m='Teja', vuelo=.25, grueso=.13, paso=.4):
    """A lean-to roof that rises from z0 at v0 to z1 at the wall v1."""
    k = (z1-z0)/abs(v1-v0)
    s = 1. if v1 > v0 else -1.
    q = Marco(b,(u0+u1)/2,v1,0.,0. if s > 0 else pi)
    a, f, z = (u1-u0)/2+.16, -abs(v1-v0)-vuelo, z0-k*vuelo
    q.add([(-a,f,z),(a,f,z),(a,0.,z1),(-a,0.,z1),(-a,f,z+grueso),(a,f,z+grueso),(a,0.,z1+grueso),(-a,0.,z1+grueso)],
          [(4,5,6,7),(3,2,1,0),(0,1,5,4),(1,2,6,5),(3,0,4,7)],m)
    n = max(2,round(2*a/paso))
    for i in range(n):
        u, r = -a+(i+.5)*2*a/n, .3*paso
        q.add([(u-r,f,z+grueso),(u,f,z+grueso+.42*r),(u+r,f,z+grueso),(u-r,0.,z1+grueso),(u,0.,z1+grueso+.42*r),(u+r,0.,z1+grueso)],[(0,1,4,3),(1,2,5,4)],m)


def hastial(b, ancho, z, alto, v, grueso, m):
    """The triangle of a gable. It stands on the wall below."""
    polygon(b,[(-ancho/2,z),(ancho/2,z),(0.,z+alto)],v,grueso,m)


def estribo(b, u, v, ancho, salida, z0, z1, m='Sillar', estrias=True):
    """A buttress strip with a sloping head and flutes. It stands out from the wall at v."""
    b.caja(u-ancho/2,u+ancho/2,v-salida,v,z0,z1,m)
    b.add([(u+s*ancho/2,y,z) for s in (-1,1) for y,z in ((v-salida,z1),(v,z1),(v,z1+.32))],[(0,3,5,2),(0,2,1),(3,4,5)],m)
    b.caja(u-ancho/2-.05,u+ancho/2+.05,v-salida-.06,v,z0,z0+.34,m)
    for i in range(4 if estrias else 0):
        a = u-ancho/2+ancho*(i+.5)/4
        b.caja(a-.075*ancho,a+.075*ancho,v-salida-.055,v-salida+.01,z0+.5,z1-.06,m)


def columna(b, u, v, z0, z1, r=.125):
    """A rope-twisted shaft on a round base under a flaring capital."""
    b.caja(u-1.5*r,u+1.5*r,v-1.5*r,v+1.5*r,z0,z0+.12,'Sillar claro')
    lathe(b,u,v,[(z0+.12,1.4*r),(z0+.2,1.4*r),(z0+.26,1.05*r)],'Sillar claro',10)
    n = 10
    rings(b,[[(u+r*(1.+.16*(j%2))*cos(j*pi/5+2.6*i/n),v+r*(1.+.16*(j%2))*sin(j*pi/5+2.6*i/n),z0+.24+(z1-z0-.62)*i/n) for j in range(10)] for i in range(n+1)],'Sillar claro')
    b.piramide(u,v,((z1-.4,1.05*r),(z1-.13,1.8*r),(z1-.1,1.95*r),(z1,1.95*r)),'Sillar claro')


def testero(b, a, medio, alero, cumbre):
    """An end of the hall: a door below, the loggia with three stilted arches, and a small triple window in the gable."""
    q = Marco(b,a,0.,0.,pi/2)
    piso, corona, imposta = 3.75, 7.7, 5.78
    vanos(q,-medio,medio,.5,piso,0.,.8,[(0.,1.5,.5,2.15)],'Mampuesto')
    archivolt(q,0.,-.05,2.15,.75,.75,.24,.12,'Sillar claro',12)
    for s in (-1,1):
        q.caja(.87*s-.12,.87*s+.12,-.05,.1,.5,2.15,'Sillar claro')
    q.caja(-.9,.9,.62,.74,.5,3.1,'Vano 0')
    q.caja(-medio-.08,medio+.08,-.12,.1,piso-.05,piso+.17,'Sillar claro')
    # The loggia stands on a low sill. Above the capitals the wall comes down to thin imposts between the arches.
    luces = [(-1.42,1.14,imposta,5.98),(0.,1.44,imposta,6.05),(1.42,1.14,imposta,5.98)]
    q.caja(-medio,medio,0.,.72,piso+.17,4.3,'Sillar')
    q.caja(-medio+.55,medio-.55,-.08,.76,4.25,4.38,'Sillar claro')
    for s in (-1,1):
        q.caja(*sorted((s*1.99,s*medio)),0.,.72,4.3,imposta,'Sillar')
    vanos(q,-medio,medio,imposta,corona,0.,.72,luces,'Sillar')
    for u,w,_,spring in luces:
        archivolt(q,u,-.045,spring,w/2,w/2,.13,.1,'Sillar claro',12)
    for u in (-1.86,-.785,.785,1.86):
        columna(q,u,.3,4.38,imposta)
    for u in (-.785,.785):
        q.caja(u-.12,u+.12,-.06,.02,6.95,corona,'Sillar claro')
        q.tube((u,.02,6.84),(u,-.1,6.84),.27,'Sillar claro',.25,14)
        q.tube((u,-.09,6.84),(u,-.13,6.84),.1,'Sillar claro',n=8)
    q.caja(-medio-.05,medio+.05,-.1,.1,corona,corona+.16,'Sillar claro')
    # The gable. Its triple window lights the vault above the loggia.
    q.caja(-medio,medio,0.,.72,corona+.16,alero,'Mampuesto')
    hastial(q,2*medio,alero,cumbre-alero,0.,.72,'Mampuesto')
    z = corona+.75
    for u,w,h in ((-.52,.36,.95),(0.,.44,1.4),(.52,.36,.95)):
        q.arco(u,-.012,z,w,h,'Vano 0',6)
        archivolt(q,u,-.05,z+h-w/2,w/2,w/2,.09,.07,'Sillar claro',8)
        for s in (-1,1):
            q.caja(u+s*(w/2+.045)-.045,u+s*(w/2+.045)+.045,-.05,.02,z,z+h-w/2,'Sillar claro')
    q.caja(-.85,.85,-.07,.02,z-.11,z,'Sillar claro')
    for s in (-1,1):
        estribo(q,s*(medio-.3),0.,.6,.36,.5,7.35)
    # Behind the arches: floor, back wall with its door, and the vault.
    q.caja(-medio+.7,medio-.7,.7,3.1,piso-.1,piso+.17,'Losa')
    q.caja(-medio+.7,medio-.7,2.9,3.1,piso+.17,alero,'Sillar')
    q.arco(0.,2.87,piso+.17,1.2,2.6,'Vano 1')
    archivolt(q,0.,2.8,6.09,.6,.6,.16,.1,'Sillar claro',10)
    q.caja(-medio+.7,medio-.7,.7,2.95,7.35,7.7,'Fondo')


def escalera(b, medio):
    """The double stair in the middle of the north side, with the porch on its landing."""
    v0, v1, alto = -medio-3., -medio, 3.55
    vanos(b,-1.65,1.65,0.,alto,v0,.7,[(0.,1.15,.0,1.5)],'Mampuesto')
    b.caja(-1.65,1.65,v0+.7,v1,0.,alto,'Mampuesto')
    b.caja(-.62,.62,v0+.6,v0+.72,0.,2.2,'Vano 0')
    archivolt(b,0.,v0-.05,1.5,.575,.575,.2,.1,'Sillar claro',10)
    b.caja(-1.75,1.75,v0-.1,v1,alto-.02,alto+.14,'Losa')
    z = alto+.14
    vanos(b,-1.6,1.6,z,6.2,v0,.5,[(0.,1.75,z,4.95)],'Sillar')
    archivolt(b,0.,v0-.05,4.95,.875,.875,.2,.12,'Sillar claro',12)
    for s in (-1,1):
        q = Marco(b,1.6*s,(v0+v1)/2+.25,0.,pi/2*s)
        vanos(q,-1.25,1.25,z,6.2,0.,.45,[(0.,1.5,z,4.85)],'Sillar')
        archivolt(q,0.,-.05,4.85,.75,.75,.18,.1,'Sillar claro',10)
    b.arco(0.,v1-.02,z,1.1,2.25,'Vano 1')
    archivolt(b,0.,v1-.07,z+1.7,.55,.55,.16,.08,'Sillar claro',10)
    hastial(b,3.2,6.2,1.25,v0,.5,'Sillar')
    tejado(Marco(b,0.,(v0+v1)/2,0.,pi/2),3.,3.2,6.2,1.25,vuelo=.28,testa=.18)
    pasos, huella = 17, .31
    for s in (-1,1):
        for i in range(pasos):
            u, h = s*(1.65+huella*(i+.5)), alto*(1.-(i+1)/(pasos+1))+.05
            b.block(u,v1-1.45,h/2,huella,2.,h,'Losa')
            b.block(u,v0+.62,h/2+.13,huella,.26,h+.26,'Sillar')


def nave_real():
    p = city_parts()
    b = Marco(p,*sede,nivel,giro,masa)
    largo, medio, alero, cumbre = 10.3, 2.95, 8.55, 10.95
    b.caja(-largo-.75,largo+.75,-medio-.75,medio+.75,-1.2,.26,'Losa')
    b.caja(-largo-.42,largo+.42,-medio-.42,medio+.42,.2,.52,'Sillar')
    b.caja(-largo+3.,largo-3.,-medio,medio,.5,alero,'Mampuesto')
    for s in (-1,1):                     # the bays of the loggias have a solid ground floor and open ends
        u0, u1 = sorted((s*(largo-3.),s*(largo-.8)))
        b.caja(u0,u1,-medio,medio,.5,3.7,'Mampuesto')
        for t in (-1,1):
            b.caja(*sorted((s*(largo-3.),s*(largo-.7))),*sorted((t*medio,t*(medio-.7))),3.7,alero,'Mampuesto')
        testero(Marco(b,0.,0.,0.,0. if s > 0 else pi),largo,medio,alero,cumbre)
    for t in (0.,pi):
        q = Marco(b,0.,0.,0.,t)
        for u in (3.05,5.35,7.6,9.95):
            for s in (-1,1):
                estribo(q,s*u,-medio,.62,.36,.5,7.7)
        q.caja(-largo-.02,largo+.02,-medio-.14,-medio+.1,alero-.3,alero-.05,'Sillar claro')
        for i in range(27):              # corbels under the eaves
            u = -largo+.3+.79*i
            q.caja(u-.07,u+.07,-medio-.24,-medio,alero-.5,alero-.28,'Sillar claro')
        for u in (4.2,6.48,8.78):
            for s in (-1,1):
                q.caja(s*u-.26,s*u+.26,-medio-.05,-medio+.02,1.35,2.45,'Sillar claro')
                q.caja(s*u-.14,s*u+.14,-medio-.065,-medio-.03,1.5,2.3,'Vano 0')
    escalera(b,medio)
    tejado(b,2*largo,2*medio,alero,cumbre-alero,vuelo=.42,testa=.28)
    p.draw('Santa María del Naranco',0,0,0)
    return b


real = nave_real()


# --- San Miguel de Lillo -----------------------------------------------------------------
group('11  •  San Miguel de Lillo')


def celosia(b, u, v, z, w, h):
    """A window cut from one slab: small arches on colonnettes and a rose above them."""
    b.arco(u,v-.012,z,w,h,'Vano 0',8)
    k = z+h-w/2
    archivolt(b,u,v-.08,k,w/2,w/2,.17,.12,'Sillar claro',10)
    for s in (-1,1):
        b.caja(*sorted((u+s*w/2,u+s*(w/2+.17))),v-.08,v+.02,z,k,'Sillar claro')
    b.caja(u-w/2-.25,u+w/2+.25,v-.12,v+.02,z-.16,z,'Sillar claro')
    n = 3
    for i in range(n+1):
        a = u-w/2+w*i/n
        b.caja(a-.035,a+.035,v-.06,v-.01,z,z+.42*h,'Sillar claro')
    for i in range(n):
        archivolt(b,u-w/2+w*(i+.5)/n,v-.06,z+.42*h,w/n/2-.03,w/n/2-.03,.06,.05,'Sillar claro',6)
    r = .3*w
    archivolt(b,u,v-.06,k-.02,r,r,.07,.05,'Sillar claro',14,0.,2*pi)
    for i in range(4):
        a = pi*i/4
        b.tube((u-r*cos(a),v-.035,k-.02-r*sin(a)),(u+r*cos(a),v-.035,k-.02+r*sin(a)),.028,'Sillar claro',n=4)


def san_miguel():
    """What is left of the church: a tall, short nave behind the west porch, and roofs in steep steps on both flanks."""
    p = city_parts()
    b = Marco(p,*lillo,rellanos[0][4],giro,masa)
    muro = 'Piedra de Lillo'
    b.caja(-6.6,5.7,-4.5,4.5,-1.,.2,'Losa')
    b.caja(-4.2,2.2,-1.9,1.9,.1,7.7,muro)
    tejado(Marco(b,-1.,0.),6.4,3.8,7.7,1.6,'Teja vieja')
    for s in (-1,1):
        hastial(Marco(b,-1.+3.2*s,0.,0.,pi/2*s),3.8,7.7,1.6,0.,.3,muro)
    b.caja(2.2,4.9,-1.95,1.95,.1,6.5,muro)               # the west porch with its gallery
    tejado(Marco(b,3.6,0.),2.6,3.9,6.5,1.45,'Teja vieja')
    o = Marco(b,4.9,0.,0.,pi/2)
    hastial(o,3.9,6.5,1.45,0.,.3,muro)
    o.arco(0.,-.012,.2,1.5,2.9,'Vano 0')
    for r,y in ((.75,-.06),(.98,-.11)):
        archivolt(o,0.,y,2.35,r,r,.21,.12,'Sillar claro',12)
        for s in (-1,1):
            o.caja(*sorted((s*r,s*(r+.21))),y,.02,.2,2.35,'Sillar claro')
    celosia(o,0.,0.,4.1,1.05,1.7)
    for s in (-1,1):
        estribo(o,1.7*s,0.,.5,.38,.2,5.6,estrias=False)
    for t in (0.,pi):                                    # flanks: stair bay, tall window bay and aisle
        q = Marco(b,0.,0.,0.,t)
        k = 1. if t == 0. else -1.
        a, c = sorted((2.3*k,4.5*k))
        q.caja(a,c,-3.7,-1.9,.1,5.,muro)
        faldon(q,a,c,-3.7,-1.93,5.,5.9,'Teja vieja')
        q.arco((a+c)/2,-3.712,3.3,.42,.95,'Vano 0',6)
        archivolt(q,(a+c)/2,-3.75,4.04,.21,.21,.11,.07,'Sillar claro',8)
        a, c = sorted((-.5*k,2.3*k))
        q.caja(a,c,-3.5,-1.9,.1,6.3,muro)
        faldon(q,a,c,-3.5,-1.9,6.3,7.05,'Teja vieja')
        celosia(q,(a+c)/2,-3.5,2.9,1.15,2.3)
        a, c = sorted((-4.2*k,-.5*k))
        q.caja(a,c,-3.35,-1.9,.1,4.6,muro)
        faldon(q,a,c,-3.35,-1.9,4.6,5.4,'Teja vieja')
        q.arco((a+c)/2,-3.362,2.4,.45,1.05,'Vano 0',6)
        archivolt(q,(a+c)/2,-3.4,3.225,.225,.225,.12,.07,'Sillar claro',8)
        for u,w in ((4.35,4.2),(2.28,4.6),(-.45,4.2),(-3.95,3.7)):
            estribo(q,u*k,-3.5 if u < 4 else -3.7,.5,.42,.2,w,estrias=False)
        for u in (-3.,-1.4):
            q.arco(u*k,-1.912,6.2,.36,.85,'Vano 0',6)
    b.caja(-6.1,-4.2,-1.45,1.45,.1,3.7,muro)              # the later chancel
    tejado(Marco(b,-5.1,0.),2.1,2.9,3.7,1.1,'Teja vieja')
    hastial(Marco(b,-6.1,0.,0.,-pi/2),2.9,3.7,1.1,0.,.3,muro)
    p.draw('San Miguel de Lillo',0,0,0)
    return b


san_miguel()


# --- The farm ----------------------------------------------------------------------------
group('12  •  Caserío')


def ventana(b, u, v, z, w, h, luz, marco='Castaño claro', hojas=2):
    """A casement in a timber frame."""
    b.caja(u-w/2-.09,u+w/2+.09,v-.06,v+.02,z-.09,z+h+.09,marco)
    b.caja(u-w/2,u+w/2,v-.075,v-.05,z,z+h,'Vano %d'%luz)
    for i in range(1,hojas):
        a = u-w/2+w*i/hojas
        b.caja(a-.03,a+.03,v-.095,v-.06,z,z+h,marco)
    b.caja(u-w/2,u+w/2,v-.095,v-.06,z+.62*h-.025,z+.62*h+.025,marco)


def casa_de_labor():
    """A farmhouse: rubble below, limewash above, and a chestnut gallery between two side walls, hung with maize."""
    p = city_parts()
    b = Marco(p,*finca,rellanos[1][4],giro_casa,masa)
    a, fondo, alero, alto = 5.6, 6.6, 5.2, 1.9
    b.caja(-a-.4,a+.4,-1.9,fondo+.4,-1.,.12,'Losa')
    b.caja(-a,a,0.,fondo,0.,2.65,'Piedra de casa')
    b.caja(-a,a,0.,fondo,2.65,alero,'Cal')
    for s in (-1,1):                     # side walls that shelter the gallery
        b.caja(s*(a-.25)-.25,s*(a-.25)+.25,-1.5,0.,0.,alero-.1,'Piedra de casa')
        hastial(Marco(b,s*a,fondo/2-.05,0.,pi/2*s),fondo+.1,alero,alto,0.,.3,'Cal')
        for i in range(12):
            b.caja(*sorted((s*(a-.22-.14*(i%2)),s*(a+.035))),fondo-.4-.16*(i%2),fondo+.035,.12+.42*i,.5+.42*i,'Sillar claro')
    t = Marco(b,0.,fondo/2-.45,0.)
    tejado(t,2*a,fondo+2.3,alero-.12,alto+.35,'Teja vieja',vuelo=.35,testa=.35)
    b.caja(-a+.5,a-.5,-1.45,0.,2.55,2.75,'Castaño')
    for i in range(23):
        b.caja(-a+.62+.44*i,-a+.74+.44*i,-1.62,-1.3,2.4,2.56,'Castaño')
    for u in (-2.4,2.4):
        b.caja(u-.1,u+.1,-1.4,-1.2,.1,alero-.3,'Castaño')
        for s in (-1,1):
            b.tube((u,-1.3,4.3),(u+.6*s,-1.3,4.95),.06,'Castaño',n=4)
    for z in (3.62,2.9):
        b.caja(-a+.5,a-.5,-1.42,-1.32,z,z+.09,'Castaño claro')
    for i in range(44):
        u = -a+.62+.232*i
        b.caja(u-.035,u+.035,-1.4,-1.34,2.95,3.64,'Castaño claro')
    for i in range(30):                  # strings of maize under the eaves
        u = -a+.85+.335*i
        if min(abs(u-s*2.4) for s in (-1,1)) > .25:
            h = azar.uniform(.55,.95)
            b.tube((u,-1.18,4.88),(u,-1.18,4.88-h),.1,'Maíz',.07,6)
    for u,luz in ((-3.6,1),(0.,0),(3.6,1)):
        ventana(b,u,0.,2.8,1.05,1.95,luz)
    b.caja(-1.62,-.38,-.05,.02,.1,2.32,'Sillar claro')
    b.caja(-1.5,-.5,-.08,-.03,.1,2.2,'Castaño')
    ventana(b,-3.4,0.,1.,.9,1.05,1)
    b.caja(1.05,3.2,-.05,.02,.1,2.42,'Sillar claro')
    for s in (-1,1):
        b.caja(2.12+.5*s-.47,2.12+.5*s+.47,-.08,-.03,.1,2.3,'Castaño claro')
    for s in (-1,1):
        q = Marco(b,s*a,fondo/2,0.,pi/2*s)
        for u,z,luz in ((-1.6,1.,0),(1.5,1.,1),(-1.6,3.4,1),(1.5,3.4,0),(0.,5.7,0)):
            ventana(q,u,0.,z,.8 if z < 5. else .5,.95 if z < 5. else .5,luz)
    b.caja(2.5,3.3,2.2,2.95,alero+1.,alero+3.,'Piedra de casa')
    b.caja(2.38,3.42,2.08,3.07,alero+3.,alero+3.12,'Losa')
    for i in range(3):                   # firewood
        for j in range(9-i):
            b.tube((3.5+.17*j+.08*i,-1.25,.24+.15*i),(3.5+.17*j+.08*i,-.35,.24+.15*i),.08,'Castaño claro' if (i+j)%3 else 'Castaño viejo',n=6)
    b.caja(-4.6,-3.,-.75,-.4,.5,.6,'Castaño viejo')
    for u in (-4.4,-3.2):
        b.caja(u-.08,u+.08,-.72,-.43,.1,.5,'Castaño viejo')
    p.draw('Caserío',0,0,0)
    f = city_parts()
    q = Marco(f,*finca,rellanos[1][4],giro_casa,masa)
    for u in (-3.9,-3.1,-1.6,-.7,.6,1.5,3.2,4.1):
        q.caja(u-.3,u+.3,-1.62,-1.42,3.35,3.56,'Teja')
        for i in range(9):
            q.bulto(u+azar.uniform(-.32,.32),-1.55+azar.uniform(-.12,.1),3.7+azar.uniform(-.1,.14),.09,.09,.09,'Geranio' if i%3 else 'Musgo',5,3)
    f.draw('Terrace flowers • geranios',0,0,0)


def granero():
    """The horreo: a square chestnut granary on four stone posts, each with a flat stone against the mice."""
    p = city_parts()
    b = Marco(p,*horreo,rellanos[2][4],giro_horreo,masa)
    k, piso, alero = 2.75, 2.5, 4.75
    b.caja(-3.3,3.3,-3.3,3.3,-.8,.08,'Losa')
    for s in (-1,1):
        for t in (-1,1):
            b.piramide(2.2*s,2.2*t,((.05,.36),(.35,.34),(1.75,.17)),'Losa')
            b.caja(2.2*s-.52,2.2*s+.52,2.2*t-.52,2.2*t+.52,1.75,1.9,'Losa')
            b.caja(k*s-.13,k*s+.13,k*t-.13,k*t+.13,piso-.1,alero,'Castaño')
    for s in (-1,1):
        b.caja(-3.15,3.15,2.2*s-.17,2.2*s+.17,1.9,2.2,'Castaño')
        b.caja(2.2*s-.17,2.2*s+.17,-3.05,3.05,2.2,2.46,'Castaño')
    b.caja(-k,k,-k,k,piso-.06,alero,'Castaño claro')
    for t in range(4):
        q = Marco(b,0.,0.,0.,pi/2*t)
        for i in range(17):              # upright planks
            u = -k+.17+.324*i
            q.caja(u-.02,u+.02,-k-.03,-k+.01,piso+.1,alero-.1,'Castaño')
        q.caja(-k-.1,k+.1,-k-.09,-k+.02,piso-.12,piso+.12,'Castaño')
        q.caja(-k-.1,k+.1,-k-.09,-k+.02,alero-.22,alero,'Castaño')
        for i in range(15):
            if t in (0,1) and i not in (6,7,8):
                q.tube((-k+.3+.36*i,-k-.24,alero-.12),(-k+.3+.36*i,-k-.24,alero-.12-azar.uniform(.5,.9)),.09,'Maíz',.06,6)
        # One face of the pyramid roof, with its rows of tiles.
        r, z, h = k+.75, alero-.1, 2.15
        q.add([(-r,-r,z),(r,-r,z),(0.,0.,z+h)],[(0,1,2)],'Teja')
        q.add([(-r,-r,z-.14),(r,-r,z-.14),(r,-r,z),(-r,-r,z)],[(0,1,2,3)],'Teja vieja')
        n = 17
        for i in range(n):
            u = -r+2*r*(i+.5)/n
            f = 1.-abs(u)/r
            q.add([(u-.1,-r,z),(u,-r,z+.06),(u+.1,-r,z),(u,-r+f*r,z+f*h)],[(0,1,3),(1,2,3)],'Teja')
        q.tube((-r,-r,z+.02),(0.,0.,z+h+.03),.1,'Teja clara',.08,6)
    b.add([(s*(k+.75),t*(k+.75),alero-.24) for s,t in ((-1,-1),(-1,1),(1,1),(1,-1))],[(0,1,2,3)],'Castaño')
    b.piramide(0.,0.,((alero+2.,.16),(alero+2.2,.2),(alero+2.5,.02)),'Losa')
    b.caja(-.45,.45,-k-.12,-k-.02,piso+.12,piso+1.85,'Castaño viejo')
    for i in range(6):                   # the stair stops short of the door
        b.caja(-.75,.75,-k-2.35+.27*i,-k-(2.08-.27*i if i < 5 else .75),0.,.2+.31*i,'Losa')
    for i,(u,v) in enumerate(((.9,-.6),(1.5,.1),(.8,.5),(-.5,1.1))):
        lathe(b,u,v,[(.08,.27),(.45,.35),(.85,.27)],'Castaño claro',10)
    for i in range(3):
        b.bulto(-1.2+.5*i,-.7+.25*i,.35,.42,.36,.3,'Heno',7,4,azar)
    p.draw('Hórreo',0,0,0)


def vara_de_yerba(b, x, d, k=1.):
    """Hay stacked around a pole."""
    q = Marco(b,x,d,suelo(x,d)-.05,0.,masa*k)
    lathe(q,0.,0.,[(0.,1.35),(.7,1.6),(1.6,1.35),(2.8,.72),(3.5,.16)],'Heno',11,azar.random())
    q.vertical(0.,0.,3.3,4.3,.05,'Castaño viejo',.03,5)


casa_de_labor()
granero()
p = city_parts()
for x,d,k in ((-19.4,-27.2,1.),(-16.8,-29.4,.85),(-12.4,-31.8,.9)):
    vara_de_yerba(p,x,d,k)
p.draw('Varas de yerba',0,0,0)


def vaca(b, x, d, turn, pelo, modo):
    """Cattle of the Asturian valleys, fawn with a pale muzzle: grazing, head up or lying down."""
    q = Marco(b,x,d,suelo(x,d)-(0. if modo != 'echada' else .3),turn,masa*1.16)
    cuello = {'pasta': ((1.12,.98,.15,.27),(1.32,.7,.12,.17)),'mira': ((1.1,1.24,.16,.27),(1.24,1.38,.12,.18)),'echada': ((1.12,1.22,.15,.26),(1.3,1.4,.11,.17))}[modo]
    tramos = ((-1.06,1.16,.1,.14),(-.98,1.1,.27,.31),(-.62,1.06,.34,.4),(-.1,1.,.4,.46),(.4,1.02,.36,.45),(.74,1.08,.29,.41),(.95,1.12,.21,.35),*cuello)
    rings(q,[[(u,a*cos(2*pi*i/10),w+h*sin(2*pi*i/10)) for i in range(10)] for u,w,a,h in tramos],pelo)
    u, w = cuello[-1][:2]
    baja = modo == 'pasta'
    p1, p2, p3 = ((u-.02,0.,w+.06),(u+.2,0.,w-.34),(u+.24,0.,w-.46)) if baja else ((u-.04,0.,w+.08),(u+.36,0.,w-.14),(u+.47,0.,w-.19))
    q.tube(p1,p2,.17,pelo,.105,8)
    q.tube(p2,p3,.12,'Morro',.09,8)
    for s in (-1,1):
        q.tube((u-.03,.12*s,w+.16),(u-.02,.34*s,w+.24),.036,'Cuerno',.028,5)
        q.tube((u-.02,.34*s,w+.24),(u+.08,.36*s,w+.42),.028,'Cuerno',.008,5)
        q.tube((u-.04,.14*s,w+.08),(u-.1,.36*s,w+.06),.055,pelo,.02,4)
        for a,c in ((-.76,.14),(.66,.13)):
            if modo == 'echada':
                q.tube((a,.3*s,.62),(a+.42,.4*s,.36),.11,pelo,.06,6)
                continue
            o = azar.uniform(-.13,.13)
            q.tube((a,.2*s,.86),(a+.5*o,.22*s,.42),c,pelo,.075,7)
            q.tube((a+.5*o,.22*s,.44),(a+o,.22*s,.06),.07,pelo,.06,6)
            q.tube((a+o,.22*s,.1),(a+o,.22*s,-.02),.08,'Pezuña',n=6)
    if modo != 'echada':
        q.bulto(-.52,0.,.58,.2,.17,.14,'Ubre',7,4)
    q.tube((-1.05,0.,1.24),(-1.15,.03,.62),.035,pelo,.03,5)
    q.tube((-1.15,.03,.64),(-1.15,.03,.42),.05,'Pezuña',.03,5)


p = city_parts()
for x,d,t,pelo,modo in ((1.6,-15.6,.3,'Vaca rubia','pasta'),(3.6,-17.2,2.7,'Vaca rubia','pasta'),(-.6,-18.4,-.5,'Vaca parda','mira'),(5.4,-14.,3.4,'Vaca clara','echada'),(2.4,-12.4,-.2,'Vaca rubia','pasta'),
                        (2.,-41.6,2.9,'Vaca rubia','pasta'),(4.6,-43.8,.2,'Vaca clara','pasta'),(.4,-46.4,.7,'Vaca rubia','mira'),(6.4,-47.8,3.5,'Vaca parda','pasta'),(3.6,-49.4,-.4,'Vaca rubia','echada'),
                        (-8.1,-10.2,.4,'Vaca clara','pasta'),(-15.6,-41.,.4,'Vaca rubia','pasta'),(-13.4,-43.6,3.,'Vaca parda','pasta'),(18.4,-40.6,2.6,'Vaca rubia','pasta'),(16.2,-37.8,.3,'Vaca clara','mira')):
    vaca(p,x,d,t,pelo,modo)
p.draw('Vacas',0,0,0)


def fuente(x, d, turn):
    """A mountain spring: a gabled stone with a spout, and a long trough for the cattle."""
    p = city_parts()
    b = Marco(p,x,d,0.,turn,masa)
    alto = max(suelo(*b.point(u,v)[:2]) for u in (-2.6,-1.3,0.,1.3,2.6) for v in (-2.2,-.75,.7))
    b.at = x, d, alto
    b.caja(-2.6,2.6,-2.2,.7,-1.,.06,'Losa')
    b.caja(-1.,1.,0.,.5,0.,1.75,'Piedra de casa')
    polygon(b,[(-1.12,1.75),(1.12,1.75),(0.,2.45)],-.06,.62,'Losa')
    b.arco(0.,-.012,.75,.62,.8,'Sillar claro',8)
    b.tube((0.,-.02,1.05),(0.,-.42,.98),.06,'Hierro',n=6)
    b.tube((0.,-.42,.98),(0.,-.55,.5),.035,'Agua',.05,5)
    for u0,u1,v0,v1 in ((-2.1,2.1,-1.35,-1.17),(-2.1,2.1,-.38,-.2),(-2.1,-1.9,-1.2,-.35),(1.9,2.1,-1.2,-.35)):
        b.caja(u0,u1,v0,v1,0.,.66,'Sillar claro')
    b.caja(-1.9,1.9,-1.17,-.38,.3,.52,'Agua')
    p.draw('Fuente',0,0,0)


def oveja(b, x, d, turn, negra):
    """The small native xalda sheep, black or white."""
    q = Marco(b,x,d,suelo(x,d),turn,masa*1.25)
    lana = 'Lana negra' if negra else 'Lana'
    q.bulto(0.,0.,.56,.46,.24,.26,lana,9,6,azar)
    q.bulto(-.3,0.,.6,.2,.2,.2,lana,7,4,azar)
    baja = azar.random() < .6
    q.tube((.36,0.,.66),(.52,0.,.42 if baja else .82),.13,lana,.1,7)
    q.tube((.5,0.,.44 if baja else .86),(.7,0.,.18 if baja else .76),.085,'Pezuña' if negra else 'Morro',.055,6)
    for u in (-.27,.27):
        for s in (-1,1):
            q.tube((u,.12*s,.38),(u,.12*s,0.),.04,'Pezuña' if negra else 'Morro',n=5)


def penas(b, x, d, r):
    """A few boulders, half sunk and mossy on top."""
    for i in range(azar.randint(2,4)):
        a, k = azar.uniform(0.,2*pi), r*(1. if i == 0 else azar.uniform(.35,.65))
        u, v = x+(0. if i == 0 else 1.25*r*cos(a)), d+(0. if i == 0 else .9*r*sin(a))
        q = Marco(b,u,v,suelo(u,v),a)
        q.bulto(0.,0.,.06*k,k,.76*k,.56*k,azar.choice(('Roca','Roca oscura')),11,8,azar)
        if azar.random() < .7:
            q.bulto(-.08*k,.05*k,.24*k,.66*k,.48*k,.4*k,'Musgo',9,6,azar)


fuente(5.2,-62.4,radians(-12.))
p = city_parts()
for x,d,t,negra in ((-1.6,-61.4,.4,0),(-.2,-62.6,2.6,1),(.6,-60.4,-.5,0),(-2.4,-64.2,3.4,0),(1.2,-65.2,.9,1),(-.9,-66.6,-.2,0),(2.4,-67.6,2.8,0),(-2.2,-68.8,.2,1)):
    oveja(p,x,d,t,negra)
p.draw('Oveyes xaldes',0,0,0)
rocas = ((9.4,-64.6,.75),(-12.8,-68.4,.8),(14.6,-36.8,.6),(-13.8,-36.2,.7),(7.6,-71.6,.85),(-1.8,-72.8,.6),(17.4,-49.6,.7),(-6.8,-15.6,.45),(11.6,-20.,.5))
p = city_parts()
for x,d,r in rocas:
    penas(p,x,d,r)
p.draw('Peñas',0,0,0)


# --- Planting ----------------------------------------------------------------------------
group('14  •  Castaños y pomarada')
copas = Batch([foliage('Hoja '+h,h) for h in
               ('2f4a2c','3f6235','56803b','749847','98ae50','4d7049','7f9f58','a6b768','c5c97b','38603c','5b8540','f7e3e6','f1c4cf','fff6f0','e9cf4f','8f7a3c','b98a4a')])
ramas, brote, plots = city_parts(), Random(1457), Plots()
castano, roble, fresno, manzano, laurel, helecho, tojo = (1,10,3,4), (0,1,2,3), (5,2,6,7), (11,12,13,3), (0,9,1,5), (10,3,4,15), (1,10,14,14)
for x,d,w,l,t in ((*sede,15.4,8.4,giro),(*lillo,8.,6.4,giro),(finca[0],finca[1]+1.4,7.6,6.4,giro_casa),(*horreo,4.6,5.4,giro_horreo)):
    plots.reserve(x,d,w,l,t,fixed=True)
for x,d,r in rocas:
    plots.reserve(x,d,2.*r,2.*r,fixed=True)
plots.reserve(5.2,-63.,3.4,2.6,fixed=True)


def ramo(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+brote.uniform(-.4,.4), brote.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*brote.uniform(.2,.33)
        copas.face([base,mid-t,tip,mid+t],brote.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,brote.uniform(.35,1.05))
            e = q+(out*.3+side*brote.choice((-.42,.42))+up*brote.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*brote.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            copas.face([q,m-w,e,m+w],brote.choice(shade[1:] if u > -.1 else shade[:2]))


def arbol(x, d, h, shade=roble, spread=1., sprigs=17, n=8, leaf=1., z=None):
    z = suelo(x,d) if z is None else z
    span = TreeSpan(x,d,z,copas,ramas)
    lean = x+.03*h*brote.uniform(-1.,1.), d+.03*h*brote.uniform(-1.,1.)
    ramas.tube((x,d,z-.1),(x,d,z+.05*h),.05*h,'Bark',.031*h,7)
    ramas.tube((x,d,z+.05*h),(*lean,z+.42*h),.031*h,'Bark',.016*h,7)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+brote.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            ramas.tube((*lean,z+.38*h),c,.011*h,'Bark',.004*h,4)
        k = h*brote.uniform(.16,.2)*(18/sprigs)**.36
        ramo(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()
    plots.reserve(x,d,.4*h,.4*h,fixed=True)


def mata(x, d, r, shade=roble, n=14):
    z = suelo(x,d)
    span = TreeSpan(x,d,z,copas,ramas)
    for i in range(4):
        a = 1.57*i+x
        ramo(xyz(x+.42*r*cos(a),d+.42*r*sin(a),z+.4*r+.1*r*(i%2)),.72*r,.75*r,shade,n,.5)
    span.finish()


def libre(x, d, gap=.3):
    return paso(x,d) > gap and plots.fits(x,d,2*gap,2*gap) and all(min(hypot(x-a,d-b) for a,b,_ in q[::2]) > .3+gap for q in tapias)


def en_cuadro(x, d, margin=1.5):
    u, top = lens.see(x,d,suelo(x,d))
    return abs(u) < 21.1+margin and top < 1.07


for x,d,h,shade,extra in (
        (14.6,-65.,8.2,castano,dict(sprigs=84,n=13,leaf=.56)), (-14.8,-61.,9.2,castano,dict(sprigs=96,n=13,leaf=.54)), (18.4,-58.,6.4,fresno,dict(sprigs=56,n=11,leaf=.6)),
        (-19.8,-14.4,6.6,castano,dict(sprigs=52,n=11,leaf=.68)), (-22.4,-18.8,7.4,roble,dict(sprigs=56,n=11,leaf=.66)), (-20.8,-34.6,6.6,castano,dict(sprigs=60,n=11,leaf=.62)),
        (-17.8,-46.4,6.6,roble,dict(sprigs=64,n=11,leaf=.6)), (20.,-22.4,6.8,castano,dict(sprigs=56,n=11,leaf=.66)), (21.8,-30.4,7.2,roble,dict(sprigs=60,n=11,leaf=.62)),
        (19.4,-13.6,5.6,castano,dict(sprigs=44,n=10,leaf=.7)), (23.,-13.,6.2,roble,dict(sprigs=44,n=10,leaf=.7)), (-10.6,-16.8,4.4,roble,dict(sprigs=40,n=10,leaf=.7)),
        (9.2,-15.,3.9,fresno,dict(sprigs=36,n=10,leaf=.7)), (20.6,-45.,6.2,castano,dict(sprigs=56,n=11,leaf=.62)), (-16.4,-75.,7.,laurel,dict(sprigs=60,n=11,leaf=.6)),
        (12.4,-77.,6.4,roble,dict(sprigs=56,n=11,leaf=.6))):
    arbol(x,d,h,shade,**extra)
for i in range(3):                       # an apple orchard in flower
    for j in range(5):
        x, d = 11.2+2.3*j-.6*i+brote.uniform(-.25,.25), -38.4-3.1*i-.25*j+brote.uniform(-.25,.25)
        if paso(x,d) > .9:
            arbol(x,d,brote.uniform(2.1,2.7),manzano,spread=1.25,sprigs=20,n=9,leaf=.58)
for _ in range(1500):                    # the wood on the bank below the brow. Only the crowns look over it
    x, t = brote.uniform(-27.,27.), brote.uniform(2.4,13.)
    filo_ = float(borde(x))
    d, asoma = filo_+t, brote.uniform(.15,1.)*(.5+.5*float(suave((abs(x)-9.)/8.)))
    if abs(x-.8) < 7.6 or not plots.fits(x,d,1.7,1.7):
        continue
    h = suelo(x,filo_)-suelo(x,d)-.27*t+asoma
    if 1.5 < h < 5.:
        arbol(x,d,h,brote.choice((roble,castano,laurel,fresno)),spread=1.2,sprigs=20,n=8,leaf=.72)
        plots.reserve(x,d,1.7,1.7,fixed=True)
ramas.draw('Crown clusters • ramas',0,0,0)
for linea in tapias:                     # brambles and ferns along the walls
    for x,d,t in linea[::3]:
        if brote.random() < .5 and en_cuadro(x,d):
            s = brote.choice((-1,1))*brote.uniform(.34,.6)
            if paso(x-s*sin(t),d+s*cos(t)) > .3:
                mata(x-s*sin(t),d+s*cos(t),brote.uniform(.26,.56),brote.choice((helecho,laurel,castano,helecho)),11)
n = 0
while n < 130:                           # gorse and bracken along the brow
    x = brote.uniform(-24.,24.)
    d = float(borde(x))+brote.gauss(-.2,.8)
    if hypot(x-sede[0],d-sede[1]) > 7.2 and libre(x,d,.4):
        mata(x,d,brote.uniform(.35,.8),brote.choice((helecho,tojo,laurel,castano)))
        n += 1
copas.flush('Crown clusters')['breeze'] = .34

hierba = Batch([material('Hoja '+h) for h in ('749847','98ae50','a6b768','c5c97b','5b8540')])
n = 0
while n < 5200:                          # longer tufts keep the meadow from looking mown
    x, d = brote.uniform(-25.,25.), brote.uniform(-72.,8.)
    if d > float(borde(x)) or not en_cuadro(x,d,.5) or paso(x,d) < .1:
        n += .02
        continue
    if float(bd._fractal(np.array([.4*x]),np.array([.5*d]),71,3)[0]) < brote.uniform(-.55,.45) or not plots.fits(x,d,.2,.2):
        continue
    n += 1
    z, s = suelo(x,d)-.01, brote.uniform(.07,.15)
    span = TreeSpan(x,d,z,hierba)
    tone = brote.randrange(5)
    for k in range(5):
        t = 2*pi*k/5+brote.random()
        a, b = cos(t), sin(t)
        hierba.face([xyz(x-.16*s*b,d+.16*s*a,z),xyz(x+.16*s*b,d-.16*s*a,z),xyz(x+.75*s*a,d+.75*s*b,z+s*brote.uniform(.8,1.3))],tone)
    span.finish()
hierba.flush('Crown clusters • hierba')

p = city_parts()
for tones,count,seed in ((('f6d23e','f9e27a'),900,81),(('fbf6ea','f7efe0'),900,82),(('b48ad0','d9a3cf'),420,83)):      # buttercups, daisies, clover
    n = 0
    while n < count:
        x, d = brote.uniform(-24.,24.), brote.uniform(-72.,2.)
        n += .02
        if float(bd._fractal(np.array([.33*x]),np.array([.33*d]),seed,3)[0]) < .12 or not en_cuadro(x,d,.3) or not libre(x,d,.15) or d > float(borde(x))-1.:
            continue
        n += 1
        for _ in range(4):
            a, b, s, t = x+brote.gauss(0.,.16), d+brote.gauss(0.,.16), brote.uniform(.028,.05), brote.random()*pi
            p.face([(a+s*cos(t+pi/2*k),b+s*sin(t+pi/2*k),suelo(a+s*cos(t+pi/2*k),b+s*sin(t+pi/2*k))+.012) for k in range(4)],brote.choice(tones))
p.draw('Ground cover • flores',0,0,0)


# --- The city ----------------------------------------------------------------------------
group('15  •  Oviedo')
horizonte = .454
oviedo = bd.City('Oviedo',1521,near=27.,far=112.,top=horizonte,level=-9.4,turn=.32,shrink=.42,cell=(7.6,6.2),storey=.37,pitch=.29,haze=(.04,.42))


def catedral():
    """San Salvador in tens of metres: long nave, transept, and one Gothic tower with an openwork spire on the south side of the front."""
    p = city_parts()
    b = Marco(p)
    muro, claro = 'Sillar', 'Sillar claro'
    b.caja(-3.4,2.1,-.65,.65,0.,1.9,muro)
    tejado(Marco(b,-.65,0.),5.5,1.3,1.9,.6,'Teja',vuelo=.08,testa=.02,grueso=.05,paso=.3)
    b.caja(-2.6,2.1,-1.5,1.5,0.,1.05,muro)
    for s in (-1,1):
        faldon(b,-2.6,2.1,1.5*s,.65*s,1.05,1.4,'Teja',.06,.05,.3)
    b.caja(-1.7,-.5,-1.75,1.75,0.,1.9,muro)
    tejado(Marco(b,-1.1,0.,0.,pi/2),3.5,1.2,1.9,.55,'Teja',vuelo=.08,testa=.02,grueso=.05,paso=.3)
    lathe(b,-3.4,0.,[(0.,1.35),(1.1,1.35),(1.4,.75),(1.9,.72),(2.4,.04)],muro,10)
    for s in (-1,1):                     # flying buttresses and clerestory
        q = Marco(b,0.,0.,0.,0. if s < 0 else pi)
        for i in range(6):
            u = (-.1+.42*i)*(1 if s < 0 else -1)
            q.caja(u-.06,u+.06,-1.72,-1.5,0.,1.45,claro)
            q.piramide(u,-1.61,((1.45,.08),(1.9,.005)),claro)
            q.add([(u+a,v,z) for a in (-.035,.035) for v,z in ((-1.55,1.2),(-.65,1.62),(-.65,1.78),(-1.55,1.36))],[(0,1,2,3),(7,6,5,4),(3,2,6,7),(1,0,4,5)],claro)
            q.arco(u+.21,-.66,1.45,.16,.36,'curtain',4)
            q.arco(u+.21,-1.51,.35,.18,.5,'Vano 0',4)
        q.arco((-1.1)*(1 if s < 0 else -1),-1.76,.7,.55,.95,'curtain',6)
    f = Marco(b,2.1,0.,0.,pi/2)          # the west front with its three-arched portico
    f.caja(-1.65,.85,-.7,0.,0.,1.6,muro)
    f.caja(-1.7,1.55,-.76,-.68,1.52,1.62,claro)
    for u,w,h in ((-1.12,.62,1.),(-.3,.82,1.28),(.5,.6,1.)):
        f.arco(u,-.712,0.,w,h,'Vano 0',8)
        archivolt(f,u,-.75,h-w/2,w/2,w/2,.08,.06,claro,8)
    for u in (-1.6,-.75,.14):
        f.piramide(u,-.62,((1.6,.07),(1.95,.06),(2.35,.005)),claro)
    f.caja(-.65,.65,-.1,0.,1.9,2.6,muro)
    f.arco(0.,-.11,1.75,.45,.55,'curtain',8)
    f.caja(-1.6,-.8,-.4,.3,1.6,2.2,muro)
    x, h = 1.42, 5.2                     # the tower at the south end of the front
    for z0,z1,k in ((0.,2.1,.56),(2.1,3.65,.52),(3.65,h,.48)):
        f.caja(x-k,x+k,-.7-k+.45,-.7+k+.45,z0,z1,muro)
        f.caja(x-k-.05,x+k+.05,-.75-k+.45,-.65+k+.45,z1-.07,z1+.03,claro)
        for a in (-1,1):
            for c in (-1,1):
                f.caja(x+a*k-.08,x+a*k+.08,-.25+c*k-.08,-.25+c*k+.08,z0,z1+.1,claro)
                f.piramide(x+a*k,-.25+c*k,((z1+.1,.09),(z1+.62,.005)),claro)
        for t in range(4):
            q = Marco(f,x,-.25,0.,pi/2*t)
            if z0 > 0.:
                for u in (-.2,.2) if z0 < 3. else (-.19,.19):
                    q.arco(u,-k-.012,z0+.35,.24,(z1-z0)*.66,'Vano 0',5)
                    archivolt(q,u,-k-.04,z0+.35+(z1-z0)*.66-.12,.12,.12,.05,.04,claro,6)
    c = Marco(f,x,-.25,h)
    lathe(c,0.,0.,[(0.,.46),(.22,.46),(.24,.4)],claro,8,pi/8)
    alto = 2.75
    for i in range(8):                   # eight crocketed ribs with rings between them. The sky shows through
        a = pi/8+pi/4*i
        c.tube((.4*cos(a),.4*sin(a),.2),(.02*cos(a),.02*sin(a),alto),.05,claro,.022,4)
        for j in range(1,8):
            t = j/8
            c.bulto(.44*(1-t)*cos(a),.44*(1-t)*sin(a),.2+t*(alto-.2),.035,.035,.05,claro,4,3)
        e = a+pi/4
        for j in range(8):
            t = j/8
            r = .4*(1-t)
            c.tube((r*cos(a),r*sin(a),.2+t*(alto-.2)),(r*cos(e),r*sin(e),.2+t*(alto-.2)),.026,claro,n=4)
            if j < 6:
                g, s = .4*(1-t-.125), .2+(t+.125)*(alto-.2)
                c.tube((r*cos(a),r*sin(a),.2+t*(alto-.2)),(g*cos(e),g*sin(e),s),.017,claro,n=3)
    c.bulto(0.,0.,alto+.05,.06,.06,.07,claro,6,3)
    c.vertical(0.,0.,alto+.05,alto+.42,.02,'Hierro',n=4)
    c.caja(-.1,.1,-.012,.012,alto+.25,alto+.29,'Hierro')
    return p


def san_juan():
    """San Juan el Real, pink and white: two towers with little temples and a glazed red dome over the crossing."""
    p = city_parts()
    b = Marco(p)
    rosa, blanco, cupula = 'd9a08c', 'f1e6d6', 'a8452f'
    b.caja(-2.,1.4,-.55,.55,0.,1.7,rosa)
    tejado(Marco(b,-.3,0.),3.4,1.1,1.7,.4,'Teja',vuelo=.06,testa=.02,grueso=.05,paso=.3)
    b.caja(-1.9,1.4,-1.05,1.05,0.,1.05,rosa)
    b.caja(-1.35,-.15,-1.3,1.3,0.,1.7,rosa)
    for z in (.35,.75,1.02,1.45,1.68):
        b.caja(-1.37,-.13,-1.32,1.32,z,z+.07,blanco)
    lathe(b,-.75,0.,[(1.6,.66),(2.2,.66)],blanco,16)
    for i in range(12):
        q = Marco(b,-.75,0.,0.,2*pi*i/12)
        q.arco(0.,-.655,1.72,.16,.36,'curtain',4)
    lathe(b,-.75,0.,[(2.2,.7),(2.26,.7)]+[(2.26+.72*sin(pi/2*i/6),.66*cos(pi/2*i/6)+.04) for i in range(7)],cupula,16)
    lathe(b,-.75,0.,[(2.95,.14),(3.2,.14),(3.25,.17),(3.45,.02)],blanco,8)
    f = Marco(b,1.4,0.,0.,pi/2)
    f.caja(-.5,.5,-.2,0.,0.,2.2,blanco)
    f.arco(0.,-.21,0.,.5,.95,'Vano 0',8)
    f.arco(0.,-.21,1.25,.5,.5,'curtain',8)
    for s in (-1,1):
        f.caja(.82*s-.32,.82*s+.32,-.35,.29,0.,2.6,rosa)
        for z in (.7,1.4,2.05,2.56):
            f.caja(.82*s-.35,.82*s+.35,-.38,.32,z,z+.07,blanco)
        for t in range(4):
            q = Marco(f,.82*s,-.03,0.,pi/2*t)
            q.arco(0.,-.33,2.15,.2,.36,'Vano 0',5)
        lathe(f,.82*s,-.03,[(2.63,.24),(3.1,.24),(3.14,.3),(3.2,.28),(3.42,.17),(3.5,.02)],blanco,8)
        for i in range(8):
            q = Marco(f,.82*s,-.03,0.,2*pi*i/8)
            q.arco(0.,-.235,2.7,.1,.32,'Vano 0',4)
        f.vertical(.82*s,-.03,3.48,3.75,.02,'Hierro',n=4)
    return p


def congresos():
    """Calatrava's congress palace: a ribbed white shell under a raised visor, between two long wings on slanting legs."""
    p = city_parts()
    b = Marco(p)
    a, c, h, blanco, nervio = 3.3, 2.8, 4., 'Costilla', 'Acero blanco'
    n = 28
    lomo = [(a*sin(pi*(i/n-.5)),cos(pi*(i/n-.5))) for i in range(n+1)]
    for (u0,k0),(u1,k1) in zip(lomo,lomo[1:]):
        for j in range(12):
            t0, t1 = pi*j/12, pi*(j+1)/12
            b.add([(u,-.95*c*k*cos(t),.95*h*k*sin(t)) for u,k,t in ((u0,k0,t0),(u1,k1,t0),(u1,k1,t1),(u0,k0,t1))],[(0,1,2,3)],blanco)
    for u,k in lomo[1:-1]:
        arco = [(u,-c*k*cos(pi*j/12),h*k*sin(pi*j/12)) for j in range(13)]
        for q,r in zip(arco,arco[1:]):
            b.tube(q,r,.07,nervio,n=4)
    for i in range(23):                  # the visor: ribs that rise from the brow of the shell and lean out over the entrance
        t = .9*(i/22*2.-1.)
        u, k = a*t, sqrt(1.-t*t)
        q, m, r = (u,-c*k*.5,h*k*.86), (u*1.05,-c*(.42+.8*k),h*(.5+.7*k)), (u*1.1,-c*(.55+1.05*k),h*(.42+.95*k))
        b.tube(q,m,.09,nervio,.075,4)
        b.tube(m,r,.075,nervio,.02,4)
    b.caja(-1.4,1.4,-c-.35,-c*.7,0.,1.,'cool')
    q0, q1 = 1.75, 2.55
    for s in (-1,1):                     # the wings reach towards the viewer like claws
        e = Marco(b,s*4.9,0.,0.,-.06*s)
        for w0,w1,k,m in ((q0,q0+.16,.62,nervio),(q0+.16,q1-.2,.57,'cool'),(q1-.2,q1,.66,nervio)):
            e.caja(-k,k,-4.4,4.6,w0,w1,m)
        for i in range(19):
            e.caja(-.64,.64,-4.3+.48*i,-4.22+.48*i,q0,q1+.05,nervio)
        for v in (-3.2,.1,3.4):          # slanting triangular legs
            for o in (-1,1):
                for g in (-1,1):
                    e.tube((0.,v,0.),(.5*o,v+.8*g,q0+.05),.07,nervio,.13,4)
    b.caja(-4.6,4.6,4.3,5.3,q0,q1,nervio)
    b.caja(-6.2,6.2,-5.4,5.9,-.3,.06,'Losa')
    return p


def tartiere():
    """Estadio Carlos Tartiere: a rectangular bowl with a blue roof and four corner towers under pyramid caps."""
    p = city_parts()
    b = Marco(p)
    azul, w, l = '2f62a8', 4.4, 3.9
    for t in range(4):
        q = Marco(b,0.,0.,0.,pi/2*t)
        a, c = (w,l) if t%2 == 0 else (l,w)
        q.caja(-a/2,a/2,-c/2,-c/2+.12,0.,1.05,'e8ebee')
        for i in range(12):
            q.caja(-a/2+.2+(a-.4)*i/11-.05,-a/2+.2+(a-.4)*i/11+.05,-c/2-.03,-c/2,.05,1.,azul)
        q.add([(-a/2,-c/2-.1,1.12),(a/2,-c/2-.1,1.12),(a/2-.95,-c/2+.95,1.3),(-a/2+.95,-c/2+.95,1.3)],[(0,1,2,3)],azul)
        q.add([(-a/2,-c/2-.1,1.12),(a/2,-c/2-.1,1.12),(a/2-.95,-c/2+.95,1.2),(-a/2+.95,-c/2+.95,1.2)],[(3,2,1,0)],'c8d0d8')
        q.add([(-a/2+.2,-c/2+.2,.95),(a/2-.2,-c/2+.2,.95),(a/2-1.05,-c/2+1.05,.12),(-a/2+1.05,-c/2+1.05,.12)],[(0,1,2,3)],'3d73b8')
    b.caja(-w/2+1.,w/2-1.,-l/2+1.,l/2-1.,.05,.13,'5f9a45')
    for s in (-1,1):
        for t in (-1,1):
            b.caja(s*w/2-.28,s*w/2+.28,t*l/2-.28,t*l/2+.28,0.,1.75,'f0f1f0')
            b.piramide(s*w/2,t*l/2,((1.75,.34),(2.15,.02)),azul)
            b.caja(s*w/2-.2,s*w/2+.2,t*l/2-.29,t*l/2+.29,1.5,1.66,'opal')
    return p


def teatro():
    """Teatro Campoamor: a cream hall with an arcaded front."""
    p = city_parts()
    b = Marco(p)
    b.caja(-1.7,1.7,0.,2.6,0.,1.5,'Cal')
    tejado(Marco(b,0.,1.3,0.,pi/2),2.6,3.4,1.5,.5,'Teja',vuelo=.08,testa=.02,grueso=.05,paso=.3)
    b.caja(-1.8,1.8,-.06,.02,1.44,1.54,'Sillar claro')
    for i in range(5):
        for z,h in ((.05,.65),(.85,.45)):
            b.arco(-1.3+.65*i,-.012,z,.38,h,'honey' if z > .5 else 'Vano 0',5)
    return p


def en_ciudad(name, parts, u, top, turn, scale, flood, frente=0.):
    """Stand a landmark where it appears at (u, top), with a stretch of low ground before it."""
    x, d = oviedo.spot(u,top)
    oviedo.put(parts,x,d,turn,name=name,scale=scale,flood=flood)
    if frente:
        claros.append((x,d,frente))
    return x, d


claros = []                              # open ground in front of the landmarks: place and half width
plaza = en_ciudad('Catedral de San Salvador',catedral(),-9.2,.53,giro+.1,.8,.5)
en_ciudad('San Juan el Real',san_juan(),-5.9,.506,giro+.3,.74,.35)
en_ciudad('Teatro Campoamor',teatro(),-8.7,.556,.42,.6,.3)
en_ciudad('Palacio de Congresos',congresos(),8.3,.534,-.16,.54,.4,4.6)
en_ciudad('Estadio Carlos Tartiere',tartiere(),13.8,.487,-.2,1.15,.3,3.4)
parque = oviedo.spot(-6.1,.533)          # Campo de San Francisco
oviedo.reserve(*parque,4.4,5.6,.3)
for _ in range(130):
    a, r = oviedo.rng.uniform(0.,2*pi), sqrt(oviedo.rng.random())
    oviedo.tree(parque[0]+2.*r*cos(a),parque[1]+2.6*r*sin(a),oviedo.rng.uniform(.26,.46))
oviedo.avenue([(-8.8,27.),(-8.2,34.),(-7.3,40.)],1.15)                   # Calle Uría
oviedo.avenue([(4.9,27.),(5.2,40.),(5.8,56.),(7.4,76.),(9.8,100.)],1.)
oviedo.avenue([(-24.,34.),(-15.5,41.),(-10.4,46.)],1.)
oviedo.avenue([(14.4,27.),(14.2,44.),(15.4,60.)],1.05)
oviedo.avenue([(-16.,27.),(-15.5,41.),(-15.8,60.),(-18.4,92.)],.95)


def barrio(x, d):
    u = x*lens.scale(d)
    r = oviedo.rng.random()
    for a,b,w in claros:
        if abs(x-a) < w and b-9. < d < b:
            return 'park' if r < .5 else 'square' if r < .75 else 'villas'
    if hypot(x-plaza[0],(d-plaza[1])*.6) < 6.5:
        return 'old' if r < .9 else 'square'
    if d > 98. or abs(u) > 18.5 and d > 82.:
        return 'field' if r < .4 else 'villas' if r < .75 else 'copse'
    if d < 33.:
        return 'villas' if r < .3 else 'quarter' if r < .8 else 'park'
    return 'quarter' if r < .78 else 'estate' if r < .86 else 'old' if r < .92 else 'park'


oviedo.fill(barrio,walls=('efe0c2','e3c592','d6a978','e9dfcd','c98f68','b98a68','d9d2c4','cdb394','a9694c'),roofs=('b5623f','9f5238','bd7550','8d5640','a9694c'),roof=('hip','hip','hip','gable','flat'),
            old=('gable','hip','gabled'),rise=.24,slabs=(6,7,8,10),lit=.34,lamps=6,leafy=1.)
oviedo.stats()


# --- Hills and mountains -----------------------------------------------------------------
group('16  •  Aramo')
bd.air(day='c3d3e6')
bd.hills('Lomas',[(-40,1.1),(-27,1.25),(-21,.9),(-17,1.2),(-13,.65),(-9,1.),(-4,.6),(0,.95),(4,.55),(8,.95),(12,.6),(16,1.15),(21,.85),(27,1.2),(40,1.)],
         d=121.,foot=horizonte-.0005,haze=.14,woods=('3d6338','86a354'),seed=5,lights=(80,-22.,22.),detail=.62)
bd.hills('Morcín',[(-40,1.9),(-26,2.2),(-20,1.55),(-15,2.05),(-10.5,1.35),(-6,1.75),(-2,1.3),(2.4,1.65),(6,1.35),(9.4,1.75),(13,1.4),(17.5,2.1),(22,1.7),(40,2.1)],
         d=139.,foot=horizonte-.001,haze=.26,woods=('3f6741','86a263'),mist=.5,seed=11,lights=(50,-22.,22.),detail=.58)
bd.hills('Riosa',[(-40,2.4),(-25,2.5),(-19,2.1),(-14.5,2.55),(-9,2.05),(-4,2.35),(0,1.9),(3.4,2.15),(7,1.95),(11,2.45),(15,2.15),(19.5,2.8),(24,2.5),(40,2.6)],
         d=153.,foot=horizonte-.0012,haze=.38,sky=.08,woods=('4a6f50','86a07a'),mist=.55,seed=14,detail=.52)
bd.mountains('Monsacro',[(-40,.2),(-3,.8),(.6,1.7),(2.6,2.7),(3.9,3.45),(4.7,3.6),(5.9,3.),(7.7,2.3),(10.4,1.9),(15,1.8),(40,1.4)],
             d=167.,foot=horizonte-.0015,haze=.4,rugged=.7,treeline=.6,mist=.4,seed=17,detail=.55)
bd.mountains('Sierra del Aramo',[(-40,.1),(-1.4,.8),(1.2,1.9),(2.9,3.),(4.2,3.8),(5.6,4.25),(6.9,4.7),(8.,4.3),(9.3,4.55),(10.8,4.15),(12.4,4.35),(14.4,3.8),(16.8,3.95),(19.4,3.2),(23.4,2.8),(40,2.2)],
             d=186.,foot=horizonte-.002,haze=.46,sky=.14,rugged=.95,treeline=.36,snow=3.15,rock=('a5a3ab','7c7b88'),mist=.4,seed=23,detail=.62)
bd.mountains('Cordillera',[(-40,1.9),(-24,2.2),(-13,2.1),(-10.4,2.6),(-8.2,2.3),(-5.6,2.95),(-3.4,2.6),(-1.2,3.),(1.2,2.6),(3.6,2.6),(6,1.9),(40,.8)],
             d=206.,foot=horizonte-.002,haze=.58,sky=.18,rugged=1.,treeline=.2,snow=2.15,mist=.3,seed=31,detail=.5)
bd.mountains('Picos de Europa',[(-40,1.4),(-24.6,2.2),(-22.4,2.9),(-21.,3.5),(-20.2,3.),(-19.,3.95),(-18.2,3.2),(-17.2,3.6),(-16.,2.8),(-14.6,2.3),(-12,1.7),(40,.5)],
             d=218.,foot=horizonte-.002,haze=.66,sky=.22,rugged=1.1,treeline=.05,snow=1.5,seed=37,detail=.5)


# --- Visitors and light ------------------------------------------------------------------
group('17  •  Gente y luces')
ropa = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
gente = Random(1985)


def en_real(u, v, w=0.):
    """A point given in metres along and across the hall."""
    x, d, _ = real.point(u,v)
    return x, d, nivel+masa*w


grupos = [(x+gente.uniform(-.3,.3),d+gente.uniform(-.2,.2),0.,gente.choice((1,2,2,3))) for k,i0,i1,step in (('subida',150,300,16),('explanada',5,46,15),('lillo',10,40,12),('finca',12,30,14)) for x,d,_ in trazas[k][i0:i1:step]]
grupos += [(*en_real(u,v)[:2],0.,n) for u,v,n in ((14.2,.2,4),(12.6,-5.8,2),(2.2,-10.4,4),(-4.2,-12.6,2),(17.4,-6.4,3),(-9.6,-13.8,2),(7.4,-14.6,3))]
grupos += [(3.6,-60.4,0.,2),(7.2,-57.2,0.,1),(-6.6,-63.4,0.,2),(-9.2,-52.6,0.,3),(8.7,-44.6,0.,2)]
strollers('Visitantes',61,grupos,ropa,.88*masa*1.75,ground=lambda x,d,z: suelo(x,d)+.02)
strollers('Escalera',62,[(*en_real(u,-4.4,w),1) for u,w in ((3.35,2.45),(5.2,1.25),(-3.7,2.25))]+[(*en_real(-.6,-5.3,3.72),1),(*en_real(-1.2,1.,.0)[:2],nivel-5.,1)],ropa,.88*masa*1.75)
p = city_parts()                         # couples come here for their wedding pictures
x, d, _ = en_real(8.6,-8.2)
for o,ancho,tela,piel in ((-.2,.36,'fbf7f0','ebad87'),(.2,.13,'2b2f3a','c1845a')):
    b = Marco(p,x+o,d,suelo(x+o,d)+.02,0.,masa*1.02)
    b.vertical(0.,0.,0.,.98,ancho,tela,.13,9)
    b.vertical(0.,0.,.96,1.42,.13,tela,.19,7)
    b.vertical(0.,0.,1.42,1.56,.07,piel,n=6)
    b.bulto(0.,0.,1.64,.11,.12,.14,piel,7,4)
    b.bulto(0.,.04,1.69,.125,.12,.12,'49342a',7,4)
    b.tube((-.2,-.02,1.36),(-.12,-.22,1.),.05,tela,n=5)
    b.tube((.2,-.02,1.36),(.12,-.22,1.),.05,tela,n=5)
p.draw('Boda',0,0,0)
p = city_parts()                         # visitor signs and benches
for u,v,t in ((13.,-7.,.5),(-8.,-9.4,-.3)):
    x, d, _ = en_real(u,v)
    b = Marco(p,x,d,suelo(x,d),t,masa)
    for s in (-1,1):
        b.caja(.55*s-.05,.55*s+.05,-.05,.05,0.,1.3,'Castaño')
    b.add([(-.75,-.1,.95),(.75,-.1,.95),(.75,.22,1.45),(-.75,.22,1.45)],[(0,1,2,3),(3,2,1,0)],'Cal')
for x,d,t in ((8.6,-6.6,-.5),(-7.2,-7.,.5),(6.2,-21.8,2.9)):
    b = Marco(p,x,d,suelo(x,d),t,masa)
    b.caja(-.95,.95,-.25,.25,.42,.52,'Losa')
    for s in (-1,1):
        b.caja(.65*s-.12,.65*s+.12,-.2,.2,-.1,.42,'Losa')
p.draw('Bancos y paneles',0,0,0)


def farol(p, x, d, h=.62):
    """A low bollard light along the path."""
    z = suelo(x,d)
    p.vertical(x,d,z-.05,z+h,.03,'Hierro',.024,6)
    lathe(p,x,d,[(z+h,.05),(z+h+.09,.06)],'Farol',7)
    lathe(p,x,d,[(z+h+.09,.09),(z+h+.13,.02)],'Hierro',7)


def luz(name, at, power, size, tint='ffcf93', toward=None):
    return lamp(name,xyz(*at),power,size,tint,xyz(*toward) if toward else None)


p = city_parts()
for k,i0,i1,step,s in (('subida',28,330,25,1),('explanada',6,50,14,-1),('lillo',14,40,14,1),('finca',9,30,13,-1),('fuente',26,120,25,1)):
    for j,(x,d,t) in enumerate(trazas[k][i0:i1:step]):
        r = caminos[k][1]/2+.22
        x, d = x+s*r*sin(t), d-s*r*cos(t)
        farol(p,x,d)
        luz('Camino',(x,d,suelo(x,d)+1.25),14.,.1,'ffc67e')
p.draw('Faroles',0,0,0)
for u,v,w,watt,tu,tv,tw in ((-8.6,-8.8,2.2,56.,-6.4,-2.9,5.),(-2.6,-9.8,2.2,32.,0.,-5.9,4.6),(6.8,-8.6,2.2,56.,6.4,-2.9,5.),(15.8,-2.6,2.4,54.,10.4,-.4,5.),(15.8,2.8,2.4,44.,10.4,.6,6.)):
    luz('Santa María • proyector',en_real(u,v,w),watt,.3,'ffcd8e',en_real(tu,tv,tw))
for u,v,w,watt in ((8.9,0.,5.4,9.),(0.,-4.4,5.4,7.),(9.4,0.,2.2,2.5)):
    luz('Santa María • interior',en_real(u,v,w),watt,.12,'ffb866')
x, d = lillo
z = rellanos[0][4]
for a,b_,watt in ((-6.6,-3.4,44.),(-1.6,-7.4,52.),(5.6,-3.8,32.)):
    luz('San Miguel • proyector',(x+a,d+b_,z+2.2),watt,.26,'ffcd8e',(x+.1*a,d,z+3.3))
x, d = finca
z = rellanos[1][4]
luz('Caserío • corredor',(x+2.7,d-.9,z+2.5),13.,.12,'ffb560')
luz('Caserío • portal',(x+2.4,d-2.8,z+1.2),6.,.1,'ffb560')
x, d = horreo
luz('Hórreo',(x+2.6,d-3.4,rellanos[2][4]+1.5),13.,.2,'ffc27a',(x,d,rellanos[2][4]+2.))
luz('Fuente',(6.9,-64.6,suelo(6.9,-64.6)+1.5),12.,.15,'ffc67e',(5.2,-62.4,suelo(5.2,-62.4)+.6))
hx, hd, _ = Marco(city_parts(),*finca,0.,giro_casa,masa).point(2.9,2.6)
humo = bd.plume('Caserío',hx,hd,rellanos[1][4]+masa*8.25,3.4,mouth=.13,lean=-.55,wide=.15,haze=.1,seed=4,paint=False)
brillo = next(n for n in humo.data.materials[0].node_tree.nodes if n.type=='EMISSION' and n.inputs[0].is_linked)
for frame,phase in moments:              # wood smoke, not steam over a lit city
    key(brillo.inputs[1],'default_value',dict(night=1.1,dusk=1.1).get(phase,1.),frame)

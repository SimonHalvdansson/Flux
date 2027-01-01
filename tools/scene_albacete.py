"""Albacete. The September fair, seen from above the promenade that leads to it, looking west by north (bearing 282 degrees).

The fairground of 1783 is called the frying pan. Its round body lies in the west and its long handle in the east, so the Puerta de Hierros
at the end of the promenade looks towards the viewer: 36 m wide and 25 m high. Behind it a short street of galleries leads to two rings of white
galleries round the bandstand of 1912. The Molino de la Feria, two mills of 1979 with a water wheel between them and a pond in front, really stands at
the town end of the promenade: it is drawn beside it at the lower left, before the garden. The bullring of 1917 lies north of the promenade, far to
the right of this view (359 degrees): it has moved up to the right side of the gate. The rides stand on the common land around the rings, most of them
left of the gate. Heights are about 1:4, the plan is squeezed more.
The cathedral (96 degrees) and the Pasaje de Lodares (117) lie behind the viewer. The evening sun of September sets six degrees left of the middle,
and the Sierra de Alcaraz (236 degrees) is pulled in from the left.
From memory only: the towers, tiles and arches of the gate, the sides on which the mills and the rides stand, the colours of the galleries.
Saffron is in flower in late October, the violet fields are a liberty.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_pantiles, city_parts, city_paving
from civic import lathe, tricolour
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, material, mesh, moments, surface

pitch, target = 16., 2.
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
horizonte = .392                                   # where the plain ends in the frame
horas = 'dawn','day','evening','dusk','night'


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade,rough,bump in (
        ('Ladrillo','bd6540','9a4b2e',.86,.012), ('Ladrillo claro','cf8e66','b06f4b',.86,.012), ('Ladrillo oscuro','9c5238','763a28',.86,.012), ('Ladrillo naranja','c97645','a55731',.86,.012), ('Piedra','e8dbc1','cdbd9f',.84,.008),
        ('Cal','f3ecde','ddd0ba',.88,.008), ('Revoco','ebdcbe','d1be99',.86,.012), ('Revoco blanco','f2ebde','dacfbd',.86,.01), ('Revoco ocre','e0b678','c19354',.86,.012), ('Imposta','ebe1ce','cfc1a8',.84,.008), ('Añil','4f78b4','3c5f98',.84,.006),
        ('Asfalto','69676e','544f58',.9,.01), ('Acera','cdbfaa','b0a08b',.88,.01), ('Losa','dccbae','c2ad8c',.86,.008), ('Losa roja','c48060','a76548',.86,.008), ('Losa clara','efe4cd','dccdb0',.86,.006), ('Albero','dfbb82','c49c62',.94,.012),
        ('Tierra de feria','d3b184','b8925f',.95,.02), ('Arena','ecc584','d8aa62',.94,.01), ('Terraza','bf7553','98563c',.86,.012), ('Grava','bbb4a8','988f83',.92,.014), ('Corteza','5c4940','3d302a',.92,.03), ('Corteza clara','a8987c','7c6c56',.92,.03),
        ('Madera','a5744c','6f452b',.72,.01), ('Tablas','6d4a34','4a3024',.8,.012), ('Mimbre','d2a363','a87539',.85,.014), ('Barro','c4693f','a04f2c',.8,.01), ('Cobre','b5714a','8d5236',.5,.006), ('Zinc','8fa6a0','6d847f',.42,.004)):
    surface(name,tone,rough,texture=(shade,(2.6,2.8,3.2),bump))
for name,tone in (
        ('Blanco','f7f3ea'), ('Rojo','cc352c'), ('Granate','8c2434'), ('Azul','2f69a8'), ('Celeste','7db4d4'), ('Marino','28384f'), ('Verde','3c7d52'), ('Toldo','2c6a47'), ('Toldo naranja','d9803c'), ('Amarillo','f0c040'), ('Naranja','e67b2e'), ('Rosa','e07fa2'),
        ('Lila','9c8cc4'), ('Turquesa','3fa9a4'), ('Gris','b6b4ae'), ('Gris oscuro','5f6166'), ('Beige','d9c8a6'), ('Piel','d9a07a'), ('Piel oscura','a56d49'), ('Pelo','392a22'), ('Pelo claro','a67f50'), ('Goma','29292d'), ('Negro','2b2b30'),
        ('Persiana','dcd2c0'), ('Persiana verde','6f8a6d'), ('Sombra','3a302a'), ('Queso','e8c25a'), ('Caballo','7a4a30'), ('Caballo gris','d5cec2')):
    surface(name,tone,.6)
for name,tone in (('Azulejo azul','1f59a6'),('Azulejo blanco','f4f1e6'),('Azulejo amarillo','eab63a'),('Azulejo verde','2f8f78')):
    surface(name,tone,.26)
city_paving(material('Losa'),.5,.5,radians(20.))
city_paving(material('Losa roja'),.36,.36,radians(48.))
city_paving(material('Acera'),.34,.34,radians(8.))
city_pantiles('Teja','c9764e','96502f',rib=.11,course=.06)
city_pantiles('Teja vieja','b5694a','82442e',rib=.11,course=.06)
city_pantiles('Teja ferial','cf7a50','a05634',rib=.13,course=.07)
surface('Hierro','23333a',.42,.4)
surface('Forja','1f3f3c',.42,.35)
surface('Acero','d5dadc',.24,.6)
surface('Aluminio','d8dbda',.34,.3)
surface('Oro','e2ae48',.32,.55)
surface('Placa solar','2a3a5a',.2,.35)
surface('Farol','ffd693',.32,glow=6.)
surface('Piloto','ff4030',.32,glow=3.)
surface('Espuma','f4fbff',.3)


def luz(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[horas.index(phase)],frame)


vidrios, interiores = [], []
for names,name,rough,metal,scale,tones,panes in (
        (vidrios,'Vidrio',.24,.2,(6.,6.,2.),(.4,.02,.27,.95,1.05),
         (('5b7488','35485a','986549',.02), ('66747e','37404d','c78747',.05), ('4e6274','2d3445','ffc065',.6), ('4c4b4e','232329','ffbe73',1.6), ('5a4c43','2c2428','f0a258',1.), ('67605c','2d2b32','ffd291',2.1))),
        (interiores,'Interior',.7,0.,(4.6,4.6,5.2),(.3,.0,.25,1.2,1.5),
         (('8a5a3c','4a2f24','ffb765',1.6), ('a8563c','563026','ffa85a',1.3), ('7c6a4a','40372a','ffcb80',1.9), ('5f6e72','2f3638','ffc274',1.2), ('9a7a3e','4e3a22','ffd08a',2.)))):
    for i,(tone,shade,tint,gain) in enumerate(panes):
        names.append(f'{name} {i}')
        surface(names[-1],tone,rough,metal,(shade,scale,.001))
        luz(names[-1],tint,gain,tones)
bombillas = 'Bombilla roja','Bombilla amarilla','Bombilla azul','Bombilla verde','Bombilla rosa'
for name,tone,tint,gain in (('Bombilla','fff3da','ffcb7e',1.),('Bombilla roja','e8402f','ff3826',1.25),('Bombilla amarilla','f6c21f','ffb21e',1.),('Bombilla azul','3f8fe0','3b9bff',1.35),('Bombilla verde','4fb860','44f07a',.95),('Bombilla rosa','ef6fb0','ff58b4',1.15)):
    surface(name,tone,.3)
    luz(name,tint,gain,(1.1,.0,.8,4.4,5.2))
luz('Espuma','eaf4ff',1.,(.2,.06,.14,.6,.75))

for family,tones in (
        ('Plátano',('33512c','456632','587c39','6f9144','88a653','a3bb62','bdcc78')),
        ('Morera',('3a5a2a','4e7030','658838','7fa043','9bb552','b6c867','cfd888')),
        ('Encina',('22382a','2e4a30','3d5d38','4f7142','64864e','7d9b5e','9bb277')),
        ('Pino',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a'))):
    for i,tone in enumerate(tones):
        foliage(f'{family} {i}',tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d42f3f','ef7f9a','f7c9cd','f9f3e6','f4bf45','e2572f','8a5bb0')):
    foliage(f'Flor {i}',tone,(tone,(9.,9.,9.),.02))
surface('Césped','86a24a',.95,texture=('5d7c37',(2.6,2.8,3.2),.02))


def agua():
    """The pond and the fountain: turquoise below, the sky on top."""
    tree = material('Fjord').node_tree
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .016
    for slot,value in (('Roughness',.12),('Metallic',.25),('Specular IOR Level',.4)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('1f6f7c'), color('55abb2')


agua()


def vidrio(rng, warm=False):
    return vidrios[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- Plan ------------------------------------------------------------------------------------

def curva(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    n, fine = len(points), []
    for i in range(n-1):
        p = [points[max(0,min(n-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t+(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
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


def lejos(line, x, d):
    """Distance from (x, d) to a line of points."""
    best = np.full(np.shape(x),1e9)
    for p,q in zip(line,line[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = np.clip(((x-p[0])*u+(d-p[1])*v)/(u*u+v*v+1e-12),0.,1.)
        best = np.minimum(best,np.hypot(x-p[0]-t*u,d-p[1]-t*v))
    return best


def redondo(a, b, r=1.1):
    """The smaller of two distances, with a rounded corner."""
    h = np.maximum(r-np.abs(a-b),0.)/r
    return np.minimum(a,b)-h*h*r*.25


portal, giro = (.9,-9.3), .6                       # the Puerta de Hierros, and the turn of the fairground's axis
sesgo = radians(3.6)                               # the promenade comes in at a slight angle
medio = 14.9                                       # from the gate to the bandstand
centro = portal[0]-medio*sin(radians(giro)), portal[1]+medio*cos(radians(giro))
patio, corral = (3.35,4.3), (7.2,8.5)               # inner and outer ring: from, to
ancho = 4.25                                       # half the width of the promenade
ruedo = 11.,-10.,4.05                              # the bullring: middle and radius
fondo = 16.4                                       # the scene's own ground ends here, the town begins


def paseo(v, u):
    """The axes of the promenade: v to the right, u away from the viewer, from the gate."""
    return portal[0]+v*cos(sesgo)-u*sin(sesgo), portal[1]+v*sin(sesgo)+u*cos(sesgo)


def en_paseo(x, d):
    x, d = x-portal[0], d-portal[1]
    return x*cos(sesgo)+d*sin(sesgo), d*cos(sesgo)-x*sin(sesgo)


derecha = curva([paseo(5.95,-58.),paseo(5.95,-42.),paseo(5.95,-24.),paseo(6.5,-15.6),(11.,-20.4),(17.,-18.6),(32.,-16.6)],.6)
izquierda = curva([(-11.6,-66.),(-11.4,-46.),(-11.5,-30.),(-12.6,-21.),(-15.3,-15.),(-16.3,-8.),(-16.2,2.),(-15.6,17.)],.6)
traviesa = curva([(9.4,-38.8),(16.,-39.8),(34.,-41.6)],.6)
lateral = curva([(-11.5,-38.2),(-18.,-39.),(-34.,-40.)],.6)
trasera = curva([(-12.2,-22.6),(-18.,-21.6),(-34.,-20.4)],.6)
calles = [(derecha,1.),(izquierda,.95),(traviesa,.8),(lateral,.8),(trasera,.8)]
estanque = *paseo(-7.3,-32.3),2.75,1.75            # the pond before the mills: middle and radii
molinos = paseo(-8.75,-28.2), paseo(-5.75,-28.2)
pista = -7.,-25.,1.75                              # a round dance floor in the garden
sendas = [(curva([(-4.8,-16.5),(-5.2,-19.4),(-6.2,-22.6),(-7.,-25.),(-8.4,-28.6),(-9.,-34.),(-9.1,-40.),(-7.9,-44.2),(-4.8,-46.),(-1.,-46.8)],.5),.4),
          (curva([(-2.,-29.6),(-4.6,-27.6),(-7.,-25.),(-10.,-23.),(-13.,-21.8)],.5),.38),
          (curva([(-1.4,-35.2),(-4.6,-34.6),(-8.9,-33.4),(-12.,-33.)],.5),.34),
          (curva([(-9.1,-40.),(-12.,-41.2)],.5),.34), (curva([(-6.4,-45.6),(-6.,-51.),(-5.,-57.),(-4.6,-66.)],.5),.4)]

town = bd.City('Albacete',1783,near=fondo,far=38.,top=.434,level=-.03,turn=.22,shrink=.42,cell=(7.6,5.6),storey=.36,pitch=.3,street=.45,haze=(.05,.2),sky=.1,start=fondo)
solares = []                                       # plots with a building: x, d, width, length, turn


def solar(x, d, u, v, w, l, turn):
    c, n = cos(radians(turn)), sin(radians(turn))
    solares.append((x+u*c-v*n,d+u*n+v*c,w,l,turn))


def fuera(x, d):
    """Metres to the nearest plot with a building, negative inside."""
    s = np.full(np.shape(x),99.)
    for a,b,w,l,turn in solares:
        c, n = cos(radians(turn)), sin(radians(turn))
        u, v = np.abs((x-a)*c+(d-b)*n)-w/2, np.abs((d-b)*c-(x-a)*n)-l/2
        s = np.minimum(s,np.hypot(np.maximum(u,0.),np.maximum(v,0.))+np.minimum(np.maximum(u,v),0.))
    return s


def bordillo(x, d):
    """Metres from the nearest kerb, positive on the pavements."""
    out = np.full(np.shape(x),99.)
    for line,half in calles:
        out = redondo(out,lejos(line,x,d)-half)
    return out


def verde(x, d):
    """Lawns: the Jardinillos and the garden of the mills on the left, and the yards between the blocks."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    v, u = en_paseo(x,d)
    s = np.minimum(np.minimum(bordillo(x,d)-.75,-ancho-.12-v),np.minimum(-7.4-u,fuera(x,d)-.4))
    s = np.minimum(s,np.where(d > -14.,-16.-x,99.))
    for line,half in sendas:
        s = np.minimum(s,lejos(line,x,d)-half)
    s = np.minimum(s,np.hypot(x-pista[0],d-pista[1])-pista[2])
    a, b, p, q = estanque
    s = np.minimum(s,(np.hypot((x-a)/p,(d-b)/q)-1.)*q-.12)
    m = np.abs(v+7.25), np.abs(u+28.1)
    s = np.minimum(s,np.maximum(m[0]-2.75,m[1]-1.05))
    yard = np.minimum(np.minimum(bordillo(x,d)-1.05,fuera(x,d)-.75),np.where(x > 0.,np.minimum(x-11.4,-22.4-d),-13.6-x))
    return np.where(x > 6.,yard,np.where(x < -12.4,yard,s))


def ferial(x, d):
    """The common land with the rides, trodden and sandy, on three sides of the rings, up to the paving round the bullring."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    lado = np.maximum(np.maximum(np.minimum(x-6.9,d+30.),np.minimum(-4.5-x,d+15.9)),d+3.9)
    lado = np.minimum(lado,np.hypot(x-ruedo[0],d-ruedo[1])-ruedo[2]-1.05)
    return np.minimum(np.minimum(np.minimum(bordillo(x,d)-.8,np.hypot(x-centro[0],d-centro[1])-corral[1]-1.45),lado),fuera(x,d)-.7)


def senderos(x, d):
    """Gravel paths through the garden."""
    v, u = en_paseo(x,d)
    s = np.full(np.shape(x),-99.)
    for line,half in sendas:
        s = np.maximum(s,half-lejos(line,x,d))
    s = np.maximum(s,pista[2]-np.hypot(x-pista[0],d-pista[1]))
    return np.minimum(np.minimum(s,-ancho-.1-v),bordillo(x,d)-.72)


def nivel(x, d):
    """Height of the ground at one point."""
    if d > fondo:
        return town.base(d)+.03
    v, u = en_paseo(x,d)
    if abs(v) < ancho and u < -6.4:
        return .083
    if hypot(x-centro[0],d-centro[1]) < corral[1]:
        return .082
    if float(bordillo(x,d)) < 0.:
        return 0.
    return .1 if float(verde(x,d)) > 0. else .075 if float(ferial(x,d)) > 0. else .06


def zona(name, campo, area, paso, z, mat, canto=None, baja_=.1):
    """A floor wherever campo(x, d) is positive, cut out along smooth curves, with an upright edge in another finish."""
    x0, d0, x1, d1 = area
    X, D = np.meshgrid(np.arange(x0,x1+paso,paso),np.arange(d0,d1+paso*.5,paso),indexing='ij')
    S = campo(X,D)
    points, faces, slots, index = [], [], [], {}
    def vertex(k, x, d, h=z):
        if k not in index:
            index[k] = len(points)
            points.append(tuple(xyz(float(x),float(d),h)))
        return index[k]
    on = S > 0.
    full = on[:-1,:-1]&on[1:,:-1]&on[1:,1:]&on[:-1,1:]
    some = on[:-1,:-1]|on[1:,:-1]|on[1:,1:]|on[:-1,1:]
    for i in range(full.shape[0]):
        j = 0
        while j < full.shape[1]:
            if full[i,j]:
                k = j
                while k+1 < full.shape[1] and full[i,k+1]:
                    k += 1
                faces.append(tuple(vertex(p,X[p],D[p]) for p in ((i,j),(i+1,j),(i+1,k+1),(i,k+1))))
                slots.append(0)
                j = k+1
                continue
            if some[i,j]:
                c = [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                loop, out, back = [], None, None
                for k in range(4):
                    p, q = c[k], c[(k+1)%4]
                    a, b = S[p], S[q]
                    if a > 0.:
                        loop.append(vertex(p,X[p],D[p]))
                    if (a > 0.) != (b > 0.):
                        t = a/(a-b)
                        e = (min(p,q),max(p,q)), X[p]+t*(X[q]-X[p]), D[p]+t*(D[q]-D[p])
                        loop.append(vertex(*e))
                        out, back = (e,back) if a > 0. else (out,e)
                if len(loop) > 2:
                    faces.append(tuple(loop))
                    slots.append(0)
                if canto and out and back:
                    faces.append((vertex(('k',*out[0]),*out[1:],z-baja_),vertex(('k',*back[0]),*back[1:],z-baja_),vertex(*back),vertex(*out)))
                    slots.append(1)
            j += 1
    return mesh(name,points,faces,[mat]+([canto] if canto else []),False,slots)


def franja(f, line, a, b, z, mat):
    """The strip between two offsets to the right of a sampled line. z is a height or a function of (x, d)."""
    h = z if callable(z) else lambda x,d: z
    for p,q in zip(line,line[1:]):
        c = al_lado(p,b), al_lado(q,b), al_lado(q,a), al_lado(p,a)
        f.face([(*e,h(*e)) for e in c],mat)


def rayas(f, line, off, dash, gap, width=.045, z=.02):
    """Broken lines of paint on the road."""
    step = hypot(line[1][0]-line[0][0],line[1][1]-line[0][1])
    n, k = max(1,round(dash/step)), max(2,round((dash+gap)/step))
    for i in range(0,len(line)-n,k):
        franja(f,line[i:i+n+1],off-width/2,off+width/2,z,'Blanco')


def cebra(f, x, d, turn, width, length, z=.02):
    """A zebra crossing: bars of the given length, side by side over the width."""
    g, n = f.child(x,d,z,turn), max(3,round(width/.26))
    for i in range(n):
        u = width*((i+.5)/n-.5)
        g.face([(u-.065,-length/2,0.),(u+.065,-length/2,0.),(u+.065,length/2,0.),(u-.065,length/2,0.)],'Blanco')


# --- Small parts -----------------------------------------------------------------------------

def placa(f, x, d, z, w, h, mat):
    """An upright pane facing the front."""
    f.face([(x-w/2,d,z-h/2),(x+w/2,d,z-h/2),(x+w/2,d,z+h/2),(x-w/2,d,z+h/2)],mat)


def suelo_llano(f, x0, d0, x1, d1, z, mat):
    f.face([(x0,d0,z),(x1,d0,z),(x1,d1,z),(x0,d1,z)],mat)


def losa(f, loop, z, mat, canto=None, baja_=.1):
    """A flat slab with an upright edge."""
    area = sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(loop,loop[1:]+loop[:1]))
    loop = loop if area > 0 else loop[::-1]
    f.face([(x,d,z) for x,d in loop],mat)
    for (x,d),(u,v) in zip(loop,loop[1:]+loop[:1]):
        f.face([(x,d,z-baja_),(u,v,z-baja_),(u,v,z),(x,d,z)],canto or mat)


def torno(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def corona(f, r0, r1, z, mat, n=24, a0=0., a1=2*pi):
    """A flat ring, a part of one, or a disc if r0 is zero."""
    if not r0:
        f.face([(r1*cos(2*pi*i/n),r1*sin(2*pi*i/n),z) for i in range(n)],mat)
        return
    for i in range(n):
        a, b = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n
        f.face([(r0*cos(a),r0*sin(a),z),(r1*cos(a),r1*sin(a),z),(r1*cos(b),r1*sin(b),z),(r0*cos(b),r0*sin(b),z)],mat)


def cilindro(f, x, d, z0, z1, r, mat, tip=None, n=6):
    f.tube((x,d,z0),(x,d,z1),r,mat,tip,n)


def toldo(f, x, d, z, w, l, drop, tela, n=1):
    """A sun blind of w x l that hangs out of the wall at (x, d, z), in one colour or in n stripes."""
    for i in range(n):
        a, b = x-.5*w+w*i/n, x-.5*w+w*(i+1)/n
        f.shape([(a,d,z),(b,d,z),(b,d-l,z-drop),(a,d-l,z-drop),(b,d-l,z-drop-.045),(a,d-l,z-drop-.045)],[(3,2,1,0),(5,4,2,3)],tela if i%2 == 0 else 'Blanco')


def luces(f, a, b, paso=.17, mat='Bombilla', r=.027, ends=True):
    """Light bulbs along a line. mat may be a list of colours in turn."""
    n = max(1,round(sqrt(sum((q-p)**2 for p,q in zip(a,b)))/paso))
    for i in range(0 if ends else 1,n+1 if ends else n):
        t = i/n
        f.lump(*(p+t*(q-p) for p,q in zip(a,b)),r,r,r,mat if isinstance(mat,str) else mat[i%len(mat)],n=4,bands=2)


def guirnalda(f, a, b, sag, n, mats, wire='Hierro', r=.034, banderines=False):
    """A string of bulbs or of pennants that sags between two points."""
    at = lambda t: (a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),a[2]+t*(b[2]-a[2])-4.*sag*t*(1.-t))
    m = max(3,min(8,n//2))
    for i in range(m):
        f.tube(at(i/m),at((i+1)/m),.006,wire,n=3)
    l = hypot(b[0]-a[0],b[1]-a[1])
    u, v = (b[0]-a[0])/l, (b[1]-a[1])/l
    for i in range(n):
        x, d, z = at((i+.5)/n)
        mat = mats[i%len(mats)]
        if banderines:
            w = .34*l/n
            f.face([(x-w*u,d-w*v,z),(x,d,z-2.6*w),(x+w*u,d+w*v,z)],mat)
        else:
            f.lump(x,d,z-.03,r,r,1.2*r,mat,n=4,bands=2)


def vano(g, w, h, r, s, mat, pane, deep=.1, n=6, x=0.):
    """One bay of an arcade: a round arch with its reveal, and what lies behind it."""
    arc = [(r*cos(pi*k/n),s+r*sin(pi*k/n)) for k in range(n+1)]            # from the right to the left
    half = n//2
    g.face([(x+a,0.,z) for a,z in arc[:half+1][::-1]+[(r,0.),(w/2,0.),(w/2,h),(0.,h)]],mat)
    g.face([(x+a,0.,z) for a,z in [(0.,h),(-w/2,h),(-w/2,0.),(-r,0.)]+arc[half:][::-1]],mat)
    line = [(-r,0.)]+arc[::-1]+[(r,0.)]
    for (a,z),(b,y) in zip(line,line[1:]):
        g.face([(x+a,0.,z),(x+a,deep,z),(x+b,deep,y),(x+b,0.,y)],mat)
    g.face([(x+a,deep,z) for a,z in line[::-1]],pane)


def herradura(g, x, z, w, h, pane, marco=None, borde=.05, d=0.):
    """A horseshoe arch as a pane in a wall, with a rim of another finish around it."""
    def line(e, up):
        a = w/2+e
        r = a/cos(.42)
        c = h-r+e+up
        return [(-a,-0.),(a,-0.)]+[(r*cos(t),c+r*sin(t)) for t in [-.42+(pi+.84)*k/8 for k in range(9)]]
    if marco:
        g.face([(x+a,d-.006,z+b) for a,b in line(borde,0.)],marco)
    g.face([(x+a,d-.013,z+b) for a,b in line(0.,0.)],pane)


def azulejos(f, x, d, z, w, h, n, m, seed=0):
    """A panel of glazed tiles, n wide and m high, around the point (x, z)."""
    a, b = w/n, h/m
    for i in range(n):
        for j in range(m):
            p, q = abs(2*i-n+1), abs(2*((j+seed)%4)-3)
            k = (p+q)//2%3
            placa(f,x-w/2+a*(i+.5),d,z-h/2+b*(j+.5),a,b,('Azulejo azul','Azulejo blanco','Azulejo amarillo' if (j//4)%2 else 'Azulejo azul')[k] if k != 2 or p else 'Azulejo amarillo')


def chapitel(f, x, d, z, a, h, bandas=6, tones=('Azulejo azul','Azulejo blanco'), remate=.6):
    """A steep roof of glazed tiles in bands of two colours, with a gilded ball and a vane."""
    g = f.child(x,d,z)
    r = lambda t: sqrt(2.)*a*(1.-t)*(1.+.16*(1.-t)**2)+.02
    for i in range(bandas):
        torno(g,[(h*i/bandas,r(i/bandas)),(h*(i+1)/bandas,r((i+1)/bandas))],tones[i%len(tones)],4,lid=i == bandas-1)
    cilindro(g,0.,0.,h-.02,h+remate,.02,'Hierro',.008,5)
    g.lump(0.,0.,h+.09,.07,.07,.07,'Oro',n=8,bands=4)
    g.lump(0.,0.,h+.62*remate,.035,.035,.035,'Oro',n=6)
    g.face([(0.,0.,h+.72*remate),(.2,0.,h+.76*remate),(.14,0.,h+.86*remate),(.2,0.,h+.96*remate),(0.,0.,h+.94*remate)],'Oro')


# --- Planting --------------------------------------------------------------------------------

def mechón(f, x, d, z, rx, rz, family, tone, rng, fans=9, fine=1.):
    """A tuft of a crown: a shaded core inside loose leaves, the palest on top. fine is the size of the leaves."""
    core = .8 if fine > .8 else .72
    f.lump(x,d,z,core*rx,core*rx,core*rz,f'{family} {max(0,tone-1)}',rng,n=6)
    start = rng.uniform(0.,2.*pi)
    for i in range(fans):
        a, v, r = start+2.39996*i, 1.8*(i+rng.uniform(.1,.9))/fans-.8, rng.uniform(.66,.94)
        u, hue = r*sqrt(max(0.,1.-v*v)), tone+round(1.5*v)+rng.choice((-1,0,0,1))
        for j in (-1,1):
            leaf(f,(x+rx*u*cos(a),d+rx*u*sin(a),z+rz*v*r),fine*rx*rng.uniform(.38,.6),fine*.26*rx,a+.62*j,rz*(.3*v+rng.uniform(-.24,.2)),f'{family} {max(0,min(6,hue+(j > 0)))}')


def árbol(f, h, r, rng, family='Plátano', count=9, flat=.85, bark='Corteza clara', fans=15, tone=(2,2,3,3,4), fine=.72, fork=.36):
    """A broadleaf tree: a forked trunk under a crown of tufts."""
    lean = rng.uniform(-.04,.04)*h
    knee = (lean,0.,fork*h)
    f.tube((0.,0.,-.03),knee,.03*h+.006,bark,.02*h,n=5)
    middle = h-r*flat*.9
    for i in range(3):
        a = 2.1*i+rng.random()
        f.tube(knee,(lean+.46*r*cos(a),.46*r*sin(a),middle),.015*h,bark,.006*h,n=3)
    crown = f.child(lean,0.,0.,name='Crown clusters • árboles')
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.64*sqrt((i+.15)/count)
        s = r*rng.uniform(.44,.57)
        mechón(crown,q*cos(a),q*sin(a),middle+(.36*r-.74*q)*flat+rng.uniform(-.07,.07)*r,s,s*flat*1.05,family,rng.choice(tone),rng,fans,fine)
    crown.finish_crown(first)


def pino(f, h, r, rng, count=8):
    """An umbrella pine: a leaning trunk that forks high up under a flat, dense crown."""
    lean = rng.uniform(.02,.1)*h
    fork = (lean*.5,0.,.58*h)
    f.tube((0.,0.,-.03),fork,.034*h,'Corteza clara',.024*h,n=6)
    for i in range(4):
        a = 1.6*i+rng.random()
        f.tube(fork,(lean+.56*r*cos(a),.56*r*sin(a),.82*h),.018*h,'Corteza clara',.008*h,n=4)
    crown = f.child(lean,0.,0.,name='Pinus pinea • parque')
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.72*sqrt((i+.2)/count)
        s = r*rng.uniform(.42,.52)
        mechón(crown,q*cos(a),q*sin(a),h*(.91-.07*(q/r)**2)+rng.uniform(-.02,.02)*h,s,.54*s,'Pino',rng.choice((2,3,3,4)),rng,12,.8)
    crown.finish_crown(first)


def ciprés(f, h, rng):
    """A slender cypress: a dark spindle under upright sprays."""
    crown = f.child(name='Crown clusters • cipreses')
    first = len(crown.parts.faces)
    way = [(.05,.03),(.12,.085),(.34,.105),(.6,.085),(.82,.045),(1.,.006)]
    torno(crown,[(t*h,.86*r*h) for t,r in way],'Encina 2',7)
    for i in range(96):
        t = .06+.9*(i+rng.random())/96
        r = float(np.interp(t,[e[0] for e in way],[e[1] for e in way]))*h
        a = 2.39996*i
        leaf(crown,(.8*r*cos(a),.8*r*sin(a),t*h),.075*h*rng.uniform(.6,1.),.026*h,a+rng.uniform(-.5,.5),.085*h,f'Encina {min(6,2+round(1.6*t)+rng.choice((0,0,1,2)))}')
    crown.finish_crown(first)


def mata(f, r, rng, family='Encina', bloom=None, count=2):
    """A shrub, some of them in flower."""
    crown = f.child(name='Crown clusters • matas')
    first = len(crown.parts.faces)
    for i in range(count):
        a = 2.1*i+rng.random()
        mechón(crown,.4*r*cos(a),.4*r*sin(a),.6*r,.72*r,.64*r,family,rng.choice((2,3,3)),rng,7)
    if bloom is not None:
        for i in range(14):
            a, z = 2.39996*i, rng.uniform(.25,1.)
            q = r*1.02*sqrt(max(.05,1.-(1.35*z-.5)**2))
            leaf(crown,(q*cos(a),q*sin(a),1.15*r*z+.1*r),.36*r,.24*r,a+rng.uniform(-1.,1.),.12*r,f'Flor {bloom}')
    crown.finish_crown(first)


def flores(f, x, d, z, rng, tone, k=1.):
    """One clump of bedding plants: leaves below, blossom on top."""
    f.lump(x,d,z+.045*k,.085*k,.085*k,.06*k,f'Plátano {rng.choice((2,3,4))}',rng,n=5,bands=2)
    for _ in range(2):
        f.lump(x+rng.gauss(0.,.035)*k,d+rng.gauss(0.,.035)*k,z+(.1+.02*rng.random())*k,.062*k,.062*k,.042*k,f'Flor {tone}',rng,n=5,bands=2)


# --- People and street furniture -------------------------------------------------------------

telas = 'Blanco','Blanco','Azul','Rojo','Amarillo','Verde','Celeste','Rosa','Lila','Marino','Naranja','Beige','Turquesa'
pintura = 'Blanco','Blanco','Gris','Gris','Gris oscuro','Rojo','Azul','Marino','Beige','Celeste'


def persona(f, rng, h=.36, traje=None, baile=False):
    """A visitor in summer clothes, or in the dress of La Mancha: a white blouse, a black sash and a striped skirt. baile lifts the arms."""
    h *= rng.uniform(.88,1.1)
    coat = 'Blanco' if traje else rng.choice(telas)
    legs, skin = 'Negro' if traje else rng.choice(('Marino','Marino','Gris oscuro','Beige','Sombra','Azul')), rng.choice(('Piel','Piel','Piel oscura'))
    step = rng.uniform(.02,.1)*h
    if traje == 'ella':
        cloth, band = rng.choice((('Granate','Amarillo'),('Verde','Rojo'),('Marino','Amarillo'),('Rojo','Negro'),('Amarillo','Granate'),('Azul','Rojo')))
        for a,b,r,q,mat in ((.02,.1,.25,.23,'Negro'),(.1,.15,.23,.21,band),(.15,.52,.21,.09,cloth)):
            f.tube((0.,0.,a*h),(0.,0.,b*h),r*h,mat,q*h,n=7)
        legs = 'Negro'
    elif not traje and rng.random() < .24:
        f.tube((0.,0.,.2*h),(0.,0.,.5*h),.15*h,coat,.08*h,n=6)
        legs = skin
    for s in (-1,1):
        if traje != 'ella':
            f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.05*h,legs,.06*h,n=3)
        if baile:
            f.line([(s*.11*h,0.,.77*h),(s*.27*h,-.06*h,.86*h),(s*.19*h,-.1*h,1.13*h)],.034*h,coat,n=3)
        else:
            f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.032*h,coat if traje else skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,coat,.12*h,n=6)
    if traje:
        f.tube((0.,0.,.45*h),(0.,0.,.55*h),.115*h,'Negro',n=6)
    f.lump(0.,0.,.9*h,.068*h,.072*h,.085*h,skin,n=5)
    f.lump(0.,.02*h,.945*h,.08*h,.078*h,.068*h,'Pelo' if traje else rng.choice(('Pelo','Pelo','Pelo','Pelo claro','Gris','Beige')),n=5,bands=2)
    if traje == 'él':
        f.tube((0.,0.,.97*h),(0.,0.,1.*h),.13*h,'Negro',n=7)


def sentado(f, rng, h=.36, traje=None):
    """Somebody on a bench or on a step, with the legs to the front."""
    h *= rng.uniform(.88,1.08)
    coat, legs, skin = 'Blanco' if traje else rng.choice(telas), 'Rojo' if traje else rng.choice(('Marino','Gris oscuro','Beige','Azul')), rng.choice(('Piel','Piel','Piel oscura'))
    for s in (-1,1):
        f.tube((s*.05*h,0.,.05*h),(s*.07*h,-.24*h,.1*h),.05*h,legs,n=3)
        f.tube((s*.07*h,-.24*h,.1*h),(s*.06*h,-.3*h,-.16*h),.036*h,legs if traje else skin,n=3)
    f.tube((0.,0.,.02*h),(0.,.03*h,.4*h),.11*h,coat,.11*h,n=6)
    f.lump(0.,.02*h,.5*h,.068*h,.072*h,.085*h,skin,n=5)
    f.lump(0.,.04*h,.545*h,.08*h,.078*h,.068*h,rng.choice(('Pelo','Pelo','Pelo claro','Gris')),n=5,bands=2)


def gente(spots, rng, name='Gente', h=.36):
    """Couples and small groups around (x, d, how many)."""
    f = Frame(name)
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        dressed = rng.random() < .13
        for i in range(count):
            r = (i-(count-1)*.5)*.2
            u, v = x+r*cos(a)+rng.uniform(-.04,.04), d+r*sin(a)+rng.uniform(-.04,.04)
            persona(f.child(u,v,nivel(u,v)+.008,rng.uniform(0.,360.)),rng,h if i < 2 or rng.random() < .5 else .7*h,('ella','él')[i%2] if dressed else None)


def coche(f, l, tono, furgón=False, taxi=False):
    """A small car, nose towards +x."""
    f.box(0.,0.,.155*l,l,.42*l,.13*l,tono)
    top = .42*l if furgón else .35*l
    a, b, c, e = (-.48,.32,-.46,.2) if furgón else (-.42,.28,-.3,.1)
    low = [(a*l,-.2*l),(b*l,-.2*l),(b*l,.2*l),(a*l,.2*l)]
    up = [(c*l,-.165*l),(e*l,-.165*l),(e*l,.165*l),(c*l,.165*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*l),(*low[j],.22*l),(*up[j],top),(*up[i],top)],tono if furgón and i != 1 else 'Vidrio 1')
    f.box((c+e)*.5*l,0.,top+.008*l,(e-c)*l+.02*l,.35*l,.025*l,tono)
    if taxi:
        f.box(-.1*l,0.,top+.05*l,.06*l,.16*l,.05*l,'Verde')
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*l,s*.17*l,.085*l),(u*l,s*.216*l,.085*l),.085*l,'Goma',n=7)
    for s in (-1,1):
        for u,mat in ((.504,'Farol'),(-.504,'Piloto')):
            f.face([(u*l,s*.14*l-.04*l,.155*l),(u*l,s*.14*l+.04*l,.155*l),(u*l,s*.14*l+.04*l,.2*l),(u*l,s*.14*l-.04*l,.2*l)][::1 if u > 0. else -1],mat)


def banco(f):
    """A slatted bench, seen from its front."""
    for i in range(3):
        f.box(0.,-.05+.05*i,.13,.6,.038,.02,'Madera')
    f.box(0.,.09,.23,.6,.018,.08,'Madera')
    for s in (-1,1):
        f.box(s*.22,.018,.06,.027,.15,.12,'Hierro')
        f.tube((s*.22,.082,.12),(s*.22,.098,.26),.01,'Hierro',n=3)


def farol(f, h=1.45, brazos=(-1,1), watts=0., tone='ffc583'):
    """A cast-iron lamp post with globes. Only some carry a real lamp."""
    torno(f,[(0.,.075),(.06,.075),(.12,.045),(.3,.026),(h,.018)],'Forja',6)
    for s in brazos or (0,):
        if s:
            f.line([(0.,0.,h-.12),(s*.1,0.,h-.14),(s*.2,0.,h-.02)],.012,'Forja',n=4)
        x = .2*s
        z = h-.02 if s else h
        f.lump(x,0.,z+.09,.07,.07,.085,'Farol',n=7)
        f.lump(x,0.,z+.19,.045,.045,.03,'Forja',n=6,bands=2)
    if watts:
        f.light('Farol',(0.,-.1,h+.02),watts,.1,tone)


def farola(f, h=1.5, arms=(1,), watts=0., tone='ffc583'):
    """A slim street lamp with flat heads over the road."""
    f.tube((0.,0.,0.),(0.,0.,h),.024,'Hierro',.014,5)
    for s in arms:
        f.tube((0.,0.,h-.03),(s*.26,0.,h+.03),.01,'Hierro',n=3)
        f.box(s*.31,0.,h+.042,.2,.08,.024,'Hierro')
        f.box(s*.31,0.,h+.02,.16,.06,.018,'Farol')
    if watts:
        f.light('Farola',(arms[0]*.31,0.,h-.06),watts,.1,tone)


def sombrilla(f, tela, r=.42, h=.64):
    """A parasol over a small table and chairs."""
    f.tube((0.,0.,0.),(0.,0.,h+.1),.012,'Blanco',n=4)
    rim = [(r*cos(pi*i/4),r*sin(pi*i/4)) for i in range(8)]
    for i,(p,q) in enumerate(zip(rim,rim[1:]+rim[:1])):
        f.face([(*p,h),(*q,h),(0.,0.,h+.13)],tela if i%2 else 'Blanco')
        f.face([(*p,h-.035),(*q,h-.035),(*q,h),(*p,h)],tela)
    f.tube((0.,0.,.2),(0.,0.,.218),.14,'Blanco',n=8)
    for a in (.5,2.6,4.4):
        u, v = .28*cos(a), .28*sin(a)
        f.box(u,v,.11,.11,.11,.02,'Madera')
        f.box(u*1.2,v*1.2,.17,.03,.11,.14,'Madera')


def globos(f, rng, n=16, h=1.05):
    """A bunch of balloons over their seller."""
    persona(f,rng)
    for i in range(n):
        a, r = 2.39996*i, .27*sqrt((i+.4)/n)
        x, d, z = r*cos(a), r*sin(a), h+.17*rng.uniform(-1.,1.)
        f.tube((.05,0.,.3),(x,d,z-.07),.004,'Blanco',n=3)
        f.lump(x,d,z,.075,.075,.095,rng.choice(('Rojo','Amarillo','Azul','Rosa','Verde','Naranja','Turquesa','Lila')),n=7,bands=4)


# --- Puerta de Hierros -----------------------------------------------------------------------

principal, extrema = (1.62,.9,4.35), (4.3,.66,2.95)  # towers beside the middle arch and at the ends: distance, width, height of the shaft
arco_mayor = 1.02, 2.3                             # half width of the middle arch, and where it springs


def torre_de_la_puerta(f, x, w, h, pisos, techo):
    """A square brick tower with panels of tiles, a lantern stage under the roof and glazed bands on the roof."""
    a = w/2
    y = a-.12                                      # the middle of the shaft. Its front stands before the wall
    f.box(x,y,.24,w+.1,w+.1,.48,'Piedra')
    f.box(x,y,.52,w+.04,w+.04,.08,'Imposta')
    f.box(x,y,h/2+.2,w-.06,w-.06,h-.4,'Ladrillo')
    for i in (-1,1):                               # corner strips
        for j in (-1,1):
            f.box(x+i*(a-.07),y+j*(a-.07),h/2+.28,.14,.14,h-.56,'Ladrillo oscuro')
    for z in pisos:
        f.box(x,y,z,w+.05,w+.05,.07,'Piedra')
    f.box(x,y,h+.03,w+.08,w+.08,.1,'Piedra')
    f.box(x,y,h+.13,w+.18,w+.18,.1,'Ladrillo claro')
    f.box(x,y,h+.22,w+.28,w+.28,.08,'Piedra')
    chapitel(f,x,y,h+.26,a+.09,techo,6 if w > .8 else 5,remate=.62 if w > .8 else .45)
    niveles = [.56,*pisos,h-.02]
    for q in (0.,-90.,90.):                        # front and sides
        g = f.child(x,y,0.,q).child(0.,-a+.03)
        for i,(z0,z1) in enumerate(zip(niveles,niveles[1:])):
            z0, z1 = z0+.04, z1-.04
            m = (z0+z1)/2
            if i == len(niveles)-2:                # the lantern stage
                for u in ((-.16*w,.16*w) if w > .8 else (0.,)):
                    herradura(g,u,z0+.1,.2*w if w > .8 else .3*w,z1-z0-.2,interiores[4],'Piedra',.035)
            elif q == 0. or i == len(niveles)-3:
                azulejos(g,0.,-.008,m,w-.36,z1-z0-.12,max(3,round((w-.36)/.115)),max(3,round((z1-z0-.12)/.115)),i)
    for i in (-1,1):                               # lights up the front corners, round the cornice and up the roof
        for z0,z1 in zip([.6]+list(pisos),list(pisos)+[h]):
            luces(f,(x+i*(a+.01),y-a-.02,z0+.12),(x+i*(a+.01),y-a-.02,z1-.12),.16)
        luces(f,(x+i*(a+.12),y-a-.12,h+.27),(x+i*.03,y-.04,h+.26+techo),.17,'Bombilla amarilla')
    luces(f,(x-a-.13,y-a-.16,h+.22),(x+a+.13,y-a-.16,h+.22),.13,bombillas[:3])
    for i in (-1,1):
        luces(f,(x+i*(a+.16),y-a-.05,h+.22),(x+i*(a+.16),y+a,h+.22),.16,bombillas[:3])


def reja(f, x, r, s, d, abierta=0.):
    """Wrought iron under a round arch: uprights with gilded tips, rails, scrolls and a fan. A gate of twice abierta stands open."""
    n = 2*round(r/.13)+1                           # odd, so that no bar stands in the middle of a pane
    for i in range(1,n):
        a = r*(2.*i/n-1.)
        if abs(a) < abierta+.01:
            continue
        f.tube((x+a,d,.02),(x+a,d,s),.0135,'Forja',n=4)
    for z in (.1,.62,1.24,s):
        if z > s+.01:
            continue
        for lo,hi in ((-r,-abierta),(abierta,r)) if abierta and z < s else ((-r,r),):
            f.box(x+(lo+hi)/2,d,z,hi-lo,.035,.035,'Forja')
    m = max(5,round(r/.14))
    for i in range(1,m):                           # the fan
        t = pi*i/m
        f.tube((x+.24*r*cos(t),d,s+.24*r*sin(t)),(x+.98*r*cos(t),d,s+.98*r*sin(t)),.0125,'Forja',n=4)
    for q in (.24,.62):
        ring = [(x+q*r*cos(pi*k/10),d,s+q*r*sin(pi*k/10)) for k in range(11)]
        f.line(ring,.0135,'Forja' if q > .3 else 'Oro',n=4)
    for i in range(m):                             # scrolls between the spokes
        t = pi*(i+.5)/m
        f.lump(x+.8*r*cos(t),d-.01,s+.8*r*sin(t),.05*r+.012,.012,.05*r+.012,'Oro',n=6,bands=2)
    if abierta:                                    # the two leaves, folded back
        for i in (-1,1):
            g = f.child(x+i*abierta,d,0.,i*74.)
            for k in range(5):
                g.tube((-i*(.03+.13*k),0.,.02),(-i*(.03+.13*k),0.,s-.12-.04*k),.0135,'Forja',n=4)
            for z in (.1,.62,1.24,s-.2):
                g.box(-i*.29,0.,z,.56,.03,.03,'Forja')


def escudo(f, x, d, z, k=1.):
    """The arms of the city: three towers on silver, under a crown."""
    loop = [(-.26,.3),(-.26,-.06),(-.18,-.24),(0.,-.34),(.18,-.24),(.26,-.06),(.26,.3)]
    f.prism([(x+1.16*k*a,z+1.12*k*b) for a,b in loop],d,.06,'Oro')
    f.face([(x+k*a,d-.008,z+k*b) for a,b in loop],'Azulejo blanco')
    for u,w in ((-.13,.1),(0.,.1),(.13,.1)):
        v = -.09 if u else .04
        f.box(x+k*u,d-.02,z+k*v,k*w,.03,k*.15,'Granate')
        for i in (-1,0,1):
            f.box(x+k*(u+.034*i),d-.02,z+k*(v+.095),k*.022,.03,k*.035,'Granate')
    f.box(x,d+.02,z+.42*k,.5*k,.07,.07*k,'Oro')
    for i in range(5):
        f.lump(x+k*.11*(i-2),d+.02,z+.5*k,.035*k,.035,.05*k,'Oro',n=6)


def puerta():
    """The gate at the end of the promenade."""
    f = Frame('Puerta de Hierros',*portal,.06,giro)
    c, w, h = principal
    e, q, _ = extrema
    for s in (-1,1):
        torre_de_la_puerta(f,s*c,w,h,(1.62,3.02),1.55)
        torre_de_la_puerta(f,s*e,q,extrema[2],(1.42,2.08),1.05)
    # The middle arch, a curved gable above it and the arms of the city.
    r, spring = arco_mayor
    alto, deep = spring+r+.34, .34
    n = 14
    arc = [(r*cos(pi*k/n),spring+r*sin(pi*k/n)) for k in range(n+1)]
    lado = c-w/2+.02
    top = [(lado*(1.-2.*k/n),alto+.42*sin(pi*k/n)**1.5) for k in range(n+1)]
    for d,s in ((0.,1),(deep,-1)):
        for k in range(n):
            f.face([(arc[k][0],d,arc[k][1]),(top[k][0],d,top[k][1]),(top[k+1][0],d,top[k+1][1]),(arc[k+1][0],d,arc[k+1][1])][::s],'Ladrillo')
        for i in (-1,1):
            a, b = sorted((i*r,i*lado))
            f.face([(a,d,0.),(b,d,0.),(b,d,spring),(a,d,spring)][::s],'Ladrillo')
            f.face([(i*r,d,spring),(i*lado,d,spring),(i*lado,d,alto)][::s*i],'Ladrillo')
    for k in range(n):
        f.face([(arc[k][0],0.,arc[k][1]),(arc[k+1][0],0.,arc[k+1][1]),(arc[k+1][0],deep,arc[k+1][1]),(arc[k][0],deep,arc[k][1])],'Piedra')
        f.face([(top[k][0],-.05,top[k][1]+.02),(top[k][0],deep+.05,top[k][1]+.02),(top[k+1][0],deep+.05,top[k+1][1]+.02),(top[k+1][0],-.05,top[k+1][1]+.02)],'Piedra')
        f.face([(top[k][0],-.05,top[k][1]-.07),(top[k][0],-.05,top[k][1]+.02),(top[k+1][0],-.05,top[k+1][1]+.02),(top[k+1][0],-.05,top[k+1][1]-.07)],'Piedra')
        p, o, lo, hi = arc[k], arc[k+1], 1.02, 1.17                # voussoirs
        f.face([(q*c_[0],-.012,spring+q*(c_[1]-spring)) for q,c_ in ((lo,p),(hi,p),(hi,o),(lo,o))],('Piedra','Ladrillo oscuro')[k%2])
    for i in (-1,1):
        f.box(i*(r+.06),deep/2-.02,spring/2,.15,deep+.06,spring,'Piedra')
        f.box(i*(r+.05),deep/2-.02,spring,.24,deep+.1,.1,'Imposta')
    reja(f,0.,r-.02,spring,.17,.72)
    escudo(f,0.,-.1,alto+.36,1.05)
    g = f.child(0.,.1)                             # iron cresting beside the arms
    for i in (-1,1):
        for k in range(5):
            x = i*(.4+.14*k)
            z = float(np.interp(-x if x < 0 else x,[p[0] for p in top[:n//2+1]][::-1],[p[1] for p in top[:n//2+1]][::-1]))
            g.tube((x,0.,z),(x,0.,z+.42-.05*k),.012,'Forja',n=4)
            g.lump(x,0.,z+.44-.05*k,.03,.02,.045,'Oro',n=5,bands=2)
    for k in range(n+7):                           # bulbs round the arch and along the gable
        t = pi*k/(n+6)
        f.lump(1.24*r*cos(t),-.05,spring+1.24*r*sin(t),.028,.028,.028,bombillas[k%2],n=4,bands=2)
    for k in range(17):
        t = k/16.
        f.lump(lado*(1.-2.*t),-.08,alto+.42*sin(pi*t)**1.5+.05,.028,.028,.028,'Bombilla',n=4,bands=2)
    for i in (-1,1):
        luces(f,(i*(r+.15),-.05,.2),(i*(r+.15),-.05,spring),.17,'Bombilla')
    # The wings: two arches each, a frieze of tiles and a stepped parapet.
    x0, x1, alt = c+w/2-.02, e-q/2+.02, 2.3
    m, half = (x0+x1)/2, (x1-x0)/2
    for i in (-1,1):
        g = f.child(i*m,.06)
        for j in (-1,1):
            k = g.child(j*half/2)
            vano(k,half,1.86,.37,1.2,'Ladrillo',interiores[3],.3,10)
            corona_de_dovelas(k,.37,1.2)
            reja(k,0.,.36,1.2,.1)
            luces(k,(-.44,-.03,.2),(-.44,-.03,1.2),.17,'Bombilla')
            luces(k,(.44,-.03,.2),(.44,-.03,1.2),.17,'Bombilla')
            for t in range(9):
                k.lump(.47*cos(pi*t/8),-.04,1.2+.47*sin(pi*t/8),.027,.027,.027,bombillas[1+t%2],n=4,bands=2)
        g.box(0.,.2,alt-.22,2*half,.4,.44,'Ladrillo')
        g.box(0.,.19,1.84,2*half,.44,.06,'Piedra')
        azulejos(g,0.,-.012,2.05,2*half-.1,.3,20,3,1)
        g.box(0.,.19,alt+.03,2*half,.5,.08,'Piedra')
        for j in range(6):                         # merlons
            u = 2*half*((j+.5)/6-.5)
            g.box(u,.1,alt+.16,.2,.18,.18,'Ladrillo')
            g.box(u,.1,alt+.28,.11,.16,.07,'Ladrillo')
            g.box(u,.1,alt+.325,.14,.18,.025,'Piedra')
        luces(g,(-half+.05,-.09,alt+.06),(half-.05,-.09,alt+.06),.15,bombillas)
        g.box(0.,.42,.16,2*half,.2,.32,'Piedra')
    for x,y,z,watts,to in ((-3.,-2.2,.15,34.,(-2.6,0.,1.6)),(3.,-2.2,.15,34.,(2.6,0.,1.6)),(-.9,-2.6,.12,44.,(-1.3,0.,3.4)),(.9,-2.6,.12,44.,(1.3,0.,3.4))):
        f.light('Puerta',(x,y,z),watts,.2,'ffcf94',to)
    f.light('Puerta • paso',(0.,.7,1.9),34.,.2,'ffcf94')
    f.light('Calle de la feria',(0.,4.4,1.2),24.,.2,'ffc98a')


def corona_de_dovelas(k, r, s):
    """Alternating wedges round a small arch."""
    for t in range(9):
        a, b = pi*t/9, pi*(t+1)/9
        k.face([(1.04*r*cos(a),-.01,s+1.04*r*sin(a)),(1.24*r*cos(a),-.01,s+1.24*r*sin(a)),(1.24*r*cos(b),-.01,s+1.24*r*sin(b)),(1.04*r*cos(b),-.01,s+1.04*r*sin(b))],('Piedra','Ladrillo oscuro')[t%2])


# --- The rings of the fairground -------------------------------------------------------------

def galería(f, r0, r1, n, h, rise, fuera_, dentro, libres=()):
    """A ring of galleries around the origin of f: n bays between r0 and r1, eaves at h. fuera_ and dentro draw the bays that can be seen."""
    step, mid = 2*pi/n, (r0+r1)/2
    for k in range(n):
        a, b = -pi/2+k*step, -pi/2+(k+1)*step
        if k in libres:
            continue
        m = (a+b)/2
        for r,out,draw in ((r1,1,fuera_),(r0,-1,dentro)):
            w, q = 2*r*sin(step/2), r*cos(step/2)
            g = f.child(q*cos(m),q*sin(m),0.,degrees(m)+90.*out)
            if sin(m+radians(giro))*out < .16:
                draw(g,w,k)
            else:
                placa(g,0.,0.,h/2,w,h,'Cal')
        p = [(r*cos(t),r*sin(t),z) for r,z in ((r1+.1,h-.01),(mid,h+rise),(r0-.1,h-.01)) for t in (a,b)]
        f.face([p[0],p[1],p[3],p[2]],'Teja ferial')
        f.face([p[2],p[3],p[5],p[4]],'Teja ferial')
        f.tube((*p[2][:2],p[2][2]+.005),(*p[3][:2],p[3][2]+.005),.032,'Teja vieja',n=4)
        for r,s in ((r1+.1,1),(r0-.1,-1)):         # the edge of the eaves
            c = [(r*cos(t),r*sin(t),z) for t,z in ((a,h-.07),(b,h-.07),(b,h-.01),(a,h-.01))]
            f.face(c[::s],'Imposta')
        for i in (0,n-1):
            if libres and (k-1)%n in libres and i == 0 or libres and (k+1)%n in libres and i:
                t, s = (a,1) if i == 0 else (b,-1)
                f.face([(r*cos(t),r*sin(t),z) for r,z in ((r0,0.),(r1,0.),(r1,h),(mid,h+rise-.01),(r0,h))][::-s],'Cal')


def feria_interior(rng):
    """The two rings with their spokes, the courts between them and the bandstand in the middle."""
    f = Frame('Recinto Ferial',*centro,0.,giro)
    s = Frame('Recinto • suelo',*centro,0.,giro)
    corona(s,2.1,corral[0]+.2,.078,'Losa',60)
    corona(s,1.3,2.1,.078,'Losa roja',40)
    corona(s,0.,1.3,.078,'Losa clara',24)
    for k in range(24):                            # rays in the paving of the inner court
        a = 2*pi*k/24
        c = s.child(0.,0.,.084,degrees(a))
        c.face([(2.15,-.03,0.),(3.25,-.03,0.),(3.25,.03,0.),(2.15,.03,0.)],'Losa roja')
    toldos = 'Rojo','Toldo','Amarillo','Azul','Toldo naranja','Granate','Turquesa'

    def fachada(g, w, k):
        """The outer wall: whitewash over a blue base, with small doors and windows."""
        placa(g,0.,0.,.41,w,.62,'Cal')
        placa(g,0.,-.012,.05,w,.1,'Añil')
        if k%4 == 1:
            placa(g,0.,-.014,.25,.3,.5,'Añil')
            placa(g,0.,-.02,.24,.22,.46,interiores[k%5])
        elif k%2 == 0:
            placa(g,0.,-.014,.44,.21,.25,'Añil')
            placa(g,0.,-.02,.44,.14,.18,vidrios[(0,2,5,3)[k//2%4]])

    def pórtico(h, r, s, awning):
        def draw(g, w, k):
            vano(g,w,h,r*w,s,'Cal',interiores[(k*3+k//5)%5],.13)
            for j in range(4):                     # the goods on the counter
                g.box(w*(-.21+.14*j),.05,.2,.1*w,.08,.07,rng.choice(('Rojo','Amarillo','Barro','Verde','Azul','Mimbre','Rosa','Queso')))
            g.box(0.,.05,.09,2*r*w-.01,.1,.16,'Madera')
            if awning and k%2 == 0:
                toldo(g,0.,-.01,s+.27,.96*w,.26,.12,toldos[(k//2)%7],5)
        return draw

    n = 72
    puerta_ = {0,1,n-1,n-2}
    galería(f,*corral,n,.7,.33,fachada,pórtico(.7,.32,.35,True),puerta_)
    galería(f,*patio,36,.66,.27,pórtico(.66,.3,.33,False),pórtico(.66,.32,.33,True),{0,35})
    for a in (-38.,0.,40.,90.,140.,180.,218.):     # the spokes
        g = f.child(0.,0.,0.,a-90.)
        d0, d1, w, h, top = patio[1]-.32, corral[0]+.36, .46, .64, .86
        e = w+.09
        g.face([(-e,d0,h-.01),(0.,d0,top),(0.,d1,top),(-e,d1,h-.01)][::-1],'Teja ferial')
        g.face([(e,d0,h-.01),(e,d1,h-.01),(0.,d1,top),(0.,d0,top)],'Teja ferial')
        g.tube((0.,d0,top+.005),(0.,d1,top+.005),.03,'Teja vieja',n=4)
        for i in (-1,1):
            k = g.child(i*w,(patio[1]+corral[0])/2,0.,90.*i)
            long, bays = corral[0]-patio[1], 4
            for j in range(bays):
                x = long*((j+.5)/bays-.5)
                vano(k,long/bays,h,.23,.3,'Cal',interiores[(j+int(a))%5],.1,x=x)
            k.box(0.,-.07,h-.04,long,.02,.06,'Imposta')
    # The handle: two galleries along the street from the gate.
    for i in (-1,1):
        u0, u1, x0, x1 = -medio+.75, -corral[1]+.75, 1.75, 3.05
        h, top, m = .7, 1.,(1.75+3.05)/2
        f.face([(i*(x0-.1),u0,h),(i*(x0-.1),u1,h),(i*m,u1,top),(i*m,u0,top)][::-i],'Teja ferial')
        f.face([(i*(x1+.1),u0,h),(i*(x1+.1),u1,h),(i*m,u1,top),(i*m,u0,top)][::i],'Teja ferial')
        f.tube((i*m,u0,top+.005),(i*m,u1,top+.005),.032,'Teja vieja',n=4)
        for x,q in ((x0,-i),(x1,i)):
            k = f.child(i*x,(u0+u1)/2,0.,90.*q)
            for j in range(9):
                vano(k,(u1-u0)/9,h,.21,.34,'Cal',interiores[j%5],.1,x=(u1-u0)*((j+.5)/9-.5))
        f.face([(i*x0,u0,0.),(i*x1,u0,0.),(i*x1,u0,h),(i*m,u0,top-.01),(i*x0,u0,h)][::i],'Cal')


def templete(rng):
    """The bandstand of 1912: a stone base, eight slim columns, arches of ironwork and a swept dome with a lantern."""
    f = Frame('Templete',*centro,.078,giro)
    torno(f,[(0.,1.2),(.1,1.2),(.1,1.08),(.2,1.08)],'Piedra',8)
    torno(f,[(.2,.98),(.46,.98),(.5,1.05),(.55,1.05)],'Imposta',8)
    q = .94
    for i in range(8):
        a = pi*(i+.5)/4.
        f.tube((q*cos(a),q*sin(a),.55),(q*cos(a),q*sin(a),1.62),.036,'Cal',.03,n=6)
        f.lump(q*cos(a),q*sin(a),1.6,.06,.06,.04,'Oro',n=6,bands=2)
        k = f.child(0.,0.,0.,45.*i).child(0.,-q*cos(pi/8))
        w = 2.*q*sin(pi/8)
        placa(k,0.,.05-.98*cos(pi/8)+q*cos(pi/8)-.055,.36,.42,.18,'Azulejo azul' if i%2 else 'Azulejo verde')
        if i:
            k.box(0.,0.,.8,w,.025,.03,'Forja')
            for j in range(6):
                k.tube((w*((j+.5)/6-.5),0.,.55),(w*((j+.5)/6-.5),0.,.8),.009,'Forja',n=3)
        arc = [(.5*w*cos(pi*t/8)*.94,1.42+.2*sin(pi*t/8)) for t in range(9)]
        k.line([(x,0.,z) for x,z in arc],.017,'Forja',n=4)
        k.box(0.,0.,1.66,w+.05,.08,.1,'Cal')
        luces(k,(-w/2,-.07,1.69),(w/2,-.07,1.69),.16,'Bombilla',ends=False)
    torno(f,[(1.7,1.14),(1.74,1.16),(1.84,.98),(1.98,.84),(2.14,.74),(2.32,.58),(2.45,.36),(2.5,.24)],'Zinc',16)
    for i in range(8):                             # ribs
        a = pi*(i+.5)/4.
        f.line([(1.02*r*cos(a),1.02*r*sin(a),z+.005) for z,r in ((1.74,1.16),(1.84,.98),(1.98,.84),(2.14,.74),(2.32,.58),(2.45,.36))],.016,'Oro',n=4)
        luces(f,(1.*cos(a),1.*sin(a),1.85),(.62*cos(a),.62*sin(a),2.32),.16,'Bombilla amarilla')
    torno(f,[(2.48,.2),(2.74,.2)],interiores[4],8)
    torno(f,[(2.74,.27),(2.77,.27),(2.86,.17),(2.98,.05)],'Zinc',8)
    f.lump(0.,0.,3.03,.05,.05,.06,'Oro',n=6)
    f.tube((0.,0.,3.05),(0.,0.,3.3),.012,'Oro',.004,4)
    for i in range(7):                             # the town band
        a = 2*pi*i/7+.3
        g = f.child(.6*cos(a),.6*sin(a),.56,degrees(a)+90.)
        persona(g,rng,.34)
        g.lump(0.,-.09,.2,.05,.05,.06,'Oro',n=6)
    for a in (-60.,-120.,60.,120.):
        x, d = 1.7*cos(radians(a)), 1.7*sin(radians(a))
        f.light('Templete',(x,d,.12),15.,.15,'ffd9a0',(.4*x,.4*d,1.9))
    f.light('Templete • techo',(0.,0.,1.55),12.,.2,'ffcf8e')


def patios(rng):
    """Life between the rings: trees, stalls, tables, strings of lights and people."""
    f, t = Frame('Recinto • vida',*centro,.082,giro), Frame('Troncos',*centro,.08,giro)
    luzes = Frame('Recinto • guirnaldas',*centro,0.,giro)
    for k in range(18):                            # a tent of bulbs over the inner court
        a = 2*pi*(k+.5)/18
        guirnalda(luzes,(1.13*cos(a),1.13*sin(a),1.74),(3.22*cos(a),3.22*sin(a),.74),.1,8,(('Bombilla',) if k%2 else bombillas),r=.03)
    for k in range(30):                            # and zigzags across the outer court
        a, b = 2*pi*(k+.2)/30, 2*pi*(k+.2+(.8 if k%2 else -.4))/30
        guirnalda(luzes,(4.45*cos(a),4.45*sin(a),.72),(6.9*cos(b),6.9*sin(b),.78),.08,8,bombillas if k%3 else ('Bombilla',),r=.03)
    libre = []
    for a in (-19.,20.,64.,116.,160.,199.,-60.,238.):
        for j,r in enumerate((5.1,6.3)):
            b = radians(a+(7. if j else -7.))
            x, d = r*cos(b), r*sin(b)
            árbol(t.child(x,d,0.,rng.uniform(0.,360.)),rng.uniform(1.3,1.55),.44,rng,'Morera',6,fans=11,fine=.8)
            libre.append((x,d,.35))
    telas_ = 'Rojo','Toldo','Azul','Toldo naranja'
    for a in (-28.,-9.,9.,30.,52.,76.,104.,128.,150.,171.,189.,208.):
        b = radians(a)
        x, d = 5.7*cos(b), 5.7*sin(b)
        if a%2:
            for u in (-.42,.42):
                sombrilla(f.child(x-u*sin(b),d+u*cos(b)),telas_[int(abs(a))%4],.36,.58)
        else:
            puesto(f.child(x,d,0.,rng.choice((-20.,0.,15.))),rng.choice(('dulces','cerámica','mimbre','queso')),rng,.95)
        libre.append((x,d,.62))
    count = 0
    while count < 150:
        a, r = rng.uniform(0.,2*pi), rng.choice((rng.uniform(1.4,3.1),rng.uniform(1.4,3.1),rng.uniform(4.6,6.8),rng.uniform(4.6,6.8),rng.uniform(4.6,6.8)))
        x, d = r*cos(a), r*sin(a)
        if any(hypot(x-u,d-v) < q for u,v,q in libre) or r > 4. and any(abs((degrees(a)-b+180.)%360.-180.)*r/57. < .62 for b in (-38.,0.,40.,90.,140.,180.,218.)):
            continue
        if sin(a) < -.6 and r > 3.2:               # hidden behind the outer ring
            continue
        libre.append((x,d,.17))
        persona(f.child(x,d,0.,rng.uniform(0.,360.)),rng,.34,rng.choice((None,None,None,None,None,None,None,'ella','él')))
        count += 1
    for a,r,w in ((-90.,2.4,20.),(0.,2.4,20.),(180.,2.4,20.),(90.,2.5,20.),(20.,5.7,22.),(-19.,5.8,22.),(64.,5.8,20.),(116.,5.8,20.),(160.,5.7,22.),(199.,5.8,22.)):
        f.light('Patio',(r*cos(radians(a)),r*sin(radians(a)),1.),w,.15,'ffc47c')


# --- Ground ----------------------------------------------------------------------------------

def suelo():
    """Roads, pavements, lawns, the trodden ground of the fair, and the paving in front of the gate."""
    zona('Road bed',lambda x,d: np.ones(np.shape(x)),(-37.,-66.,37.,fondo),8.24,0.,'Asfalto')
    zona('Open forum',bordillo,(-36.,-66.,36.,fondo),.4,.06,'Acera','Imposta',.08)
    zona('Continuous park',verde,(-36.,-66.,36.,fondo),.4,.1,'Césped','Imposta',.06)
    zona('Gravel',ferial,(-36.,-24.,36.,fondo),.4,.075,'Tierra de feria')
    zona('Compacted gravel',senderos,(-14.,-66.,2.,-10.),.25,.075,'Albero')
    f = Frame('Plaza de la Puerta',*portal,0.,degrees(sesgo))
    suelo_llano(f,-4.6,-6.4,4.9,-.9,.075,'Losa')
    c = f.child(0.,-3.35)
    corona(c,1.7,1.95,.081,'Losa clara',36)
    corona(c,.75,1.7,.081,'Losa roja',36)
    corona(c,0.,.75,.081,'Losa clara',24)
    for k in range(12):
        g = c.child(0.,0.,.086,30.*k)
        g.face([(.8,0.,0.),(1.2,-.13,0.),(1.66,0.,0.),(1.2,.13,0.)],'Losa clara')
    h = Frame('Calle de la feria',*portal,0.,giro)        # from the gate into the ring
    suelo_llano(h,-1.74,.95,1.74,medio-corral[1]+.4,.078,'Losa')
    suelo_llano(h,-.5,.95,.5,medio-corral[1]+.4,.084,'Losa roja')


def marcas():
    """Paint on the roads, crossings and the kerbs of the promenade."""
    f = Frame('Marcas')
    for line,_ in calles:
        rayas(f,line,0.,.6,.9)
    for line,half in calles[:2]:
        for s in (-1,1):
            franja(f,line,s*(half-.09)-.02,s*(half-.09)+.02,.02,'Blanco')
    for line,i,half in ((derecha,16,1.),(derecha,58,1.),(derecha,82,1.),(izquierda,20,.95),(izquierda,62,.95),(traviesa,6,.8),(lateral,6,.8),(trasera,8,.8)):
        p = line[min(i,len(line)-2)]
        cebra(f,p[0],p[1],degrees(p[2])-90.,2*half-.2,.62,.024)


# --- The promenade ---------------------------------------------------------------------------

fuente_u = -15.2                                   # the round fountain in the middle of the walk


def paseo_suelo():
    """The paved walk: a red middle strip with pale lozenges, paler flags beside it, and a kerb."""
    f = Frame('Paseo • losas',*portal,0.,degrees(sesgo))
    n, u0, u1 = 18, -56.2, -6.4
    step = (u1-u0)/n
    for i in range(n):
        a, b = u0+step*i, u0+step*(i+1)
        for s in (-1,1):
            for p,q,mat in ((1.72,ancho,'Losa'),(1.46,1.72,'Losa clara')):
                suelo_llano(f,min(s*p,s*q),a,max(s*p,s*q),b,.075,mat)
            f.box(s*(ancho+.04),(a+b)/2,.08,.1,step,.08,'Piedra')
        suelo_llano(f,-1.46,a,1.46,b,.075,'Losa roja')
        if abs((a+b)/2-fuente_u) < 2.9:
            continue
        suelo_llano(f,-1.46,a,1.46,a+.13,.081,'Losa clara')
        c = (a+b)/2+.06
        f.face([(-1.05,c,.081),(0.,c-1.05,.081),(1.05,c,.081),(0.,c+1.05,.081)],'Losa clara')
        f.face([(-.62,c,.087),(0.,c-.62,.087),(.62,c,.087),(0.,c+.62,.087)],'Losa roja')
    c = f.child(0.,fuente_u)
    corona(c,0.,2.5,.083,'Losa',40)
    corona(c,2.22,2.42,.089,'Losa clara',40)


def puesto(f, kind, rng, w=1.05, cartel=False):
    """A stall: a counter with goods, a seller and a striped gable of canvas with bulbs along its eaves."""
    tela = {'navajas':('Rojo','Granate'),'dulces':('Rosa','Toldo naranja','Rojo'),'cerámica':('Azul','Turquesa'),'mimbre':('Toldo','Amarillo'),'queso':('Amarillo','Toldo naranja'),'juguetes':('Turquesa','Azul','Rojo')}[kind]
    tela = rng.choice(tela)
    f.box(0.,-.13,.16,w,.34,.32,'Imposta')
    f.box(0.,-.305,.16,w+.02,.02,.3,tela)
    f.box(0.,-.13,.335,w+.05,.42,.03,'Madera')
    f.box(0.,.34,.4,w,.03,.8,'Tablas')
    for x in (-w/2,w/2):
        for d in (-.4,.38):
            f.tube((x,d,0.),(x,d,.78),.014,'Blanco',n=4)
    n = 7
    for i in range(n):                             # the canvas
        a, b = (w+.16)*(i/n-.5), (w+.16)*((i+1)/n-.5)
        mat = tela if i%2 == 0 else 'Blanco'
        f.face([(a,-.52,.74),(b,-.52,.74),(b,-.02,.98),(a,-.02,.98)],mat)
        f.face([(b,.48,.76),(a,.48,.76),(a,-.02,.98),(b,-.02,.98)],mat)
        f.face([(a,-.52,.66),(b,-.52,.66),(b,-.52,.74),(a,-.52,.74)],mat)
    e = (w+.16)/2
    f.face([(-e,-.52,.74),(-e,-.02,.98),(-e,.48,.76)],'Blanco')
    f.face([(e,-.52,.74),(e,.48,.76),(e,-.02,.98)],'Blanco')
    luces(f,(-e,-.54,.755),(e,-.54,.755),.19,'Bombilla')
    luces(f,(-e,-.02,1.0),(e,-.02,1.0),.24,bombillas if rng.random() < .5 else 'Bombilla')
    placa(f,0.,.318,.53,w-.04,.42,interiores[rng.randrange(5)])   # lit cloth behind the seller
    if kind == 'navajas':
        f.box(0.,-.16,.355,w-.1,.3,.015,'Marino')
        for i in range(7):
            x = (w-.2)*(i/6-.5)
            f.beam((x-.03,-.24,.375),(x+.03,-.1,.375),.026,.02,rng.choice(('Madera','Blanco','Tablas')))
            f.beam((x+.03,-.1,.375),(x+.085,.02,.375),.02,.012,'Acero')
        for i in range(5):
            f.beam(((w-.3)*(i/4-.5),.3,.46),((w-.3)*(i/4-.5)+.05,.3,.68),.03,.014,'Acero' if i%2 else 'Madera')
    elif kind == 'dulces':
        for i in range(6):
            x, tone = (w-.16)*(i/5-.5), ('Rosa','Amarillo','Madera','Rojo','Blanco','Queso','Naranja')[(i+rng.randrange(7))%7]
            f.box(x,-.14,.36,.14,.3,.03,'Blanco')
            for d in (-.24,-.14,-.04):
                f.lump(x,d,.4,.06,.05,.04,tone,n=5,bands=2)
        for i in range(4):
            f.lump((w-.2)*(i/3-.5),-.43,.62,.055,.055,.075,('Rosa','Blanco','Celeste')[i%3],n=6)
    elif kind == 'cerámica':
        for i in range(8):
            x, d = (w-.14)*((i+.5)/8-.5), -.22+.17*(i%2)
            r = rng.uniform(.045,.065)
            torno(f.child(x,d,.35),[(0.,.6*r),(1.1*r,r),(2.1*r,.5*r),(2.6*r,.62*r)],rng.choice(('Barro','Barro','Azulejo azul','Azulejo blanco','Azulejo verde')),6)
        for i in range(5):
            x = (w-.24)*(i/4-.5)
            f.tube((x,.31,.6),(x,.295,.605),.075,('Azulejo azul','Azulejo blanco','Azulejo amarillo','Azulejo verde')[i%4],n=8)
    elif kind == 'mimbre':
        for i in range(6):
            x, r = (w-.2)*(i/5-.5), rng.uniform(.06,.085)
            torno(f.child(x,-.16+.06*(i%2),.35),[(0.,.7*r),(1.3*r,r)],'Mimbre',7)
            if i%2:
                f.line([(x+r*cos(pi*k/5),-.1,.36+1.3*r+r*sin(pi*k/5)) for k in range(6)],.009,'Mimbre',n=3)
        for i in range(4):
            f.lump((w-.24)*(i/3-.5),-.42,.6,.075,.07,.07,'Mimbre',n=6,bands=3)
    elif kind == 'queso':
        for i in range(5):
            x = (w-.24)*(i/4-.5)
            for j in range(1+(i+rng.randrange(2))%3):
                f.tube((x,-.15,.352+.062*j),(x,-.15,.408+.062*j),.085,('Queso','Tablas')[(i+j)%2],n=9)
        for i in range(5):
            x = (w-.2)*(i/4-.5)
            f.lump(x,.2,.6,.045,.045,.1,'Granate',n=6)
    else:
        for i in range(9):
            f.lump((w-.12)*(i/8-.5),-.24+.09*(i%3),.4,.05,.05,.05,rng.choice(('Rojo','Amarillo','Azul','Verde','Rosa','Naranja','Turquesa')),n=6)
        for i in range(4):
            x, z = (w-.2)*(i/3-.5), .62
            for k in range(4):
                a = pi*k/2.+.4*i
                f.face([(x,-.44,z),(x+.075*cos(a),-.44,z+.075*sin(a)),(x+.075*cos(a+.8),-.45,z+.075*sin(a+.8))],('Rojo','Amarillo','Azul','Blanco')[k])
    persona(f.child(rng.uniform(-.2,.2),.14,.02,rng.uniform(-15.,15.)),rng,.36,rng.choice((None,None,'él','ella')))
    if cartel:                                     # a wooden penknife as a shop sign, half open
        g = f.child(0.,-.06,1.)
        g.tube((-.26,0.,0.),(-.26,0.,.16),.012,'Hierro',n=3)
        g.tube((.1,0.,0.),(.1,0.,.16),.012,'Hierro',n=3)
        g.prism([(-.4,.17),(-.34,.12),(.08,.13),(.16,.17),(.16,.24),(.08,.27),(-.32,.25),(-.4,.23)],0.,.07,'Madera')
        for x in (-.35,.12):
            g.box(x,.0,.19,.06,.085,.12,'Oro')
        g.prism([(.13,.2),(.2,.17),(.5,.36),(.56,.47),(.42,.41),(.14,.27)],.02,.03,'Acero')


def arco_de_luces(f, w, h, tonos, navaja=False):
    """A light arch over the walk: two white lattice frames with scrolls of coloured bulbs, bright as lines at night."""
    r = w/2
    s = h-r*.8
    out = [(-r,0.),(-r,s)]+[(-r*cos(pi*k/14),s+.8*r*sin(pi*k/14)) for k in range(1,14)]+[(r,s),(r,0.)]
    k_ = .84
    ins = [(-r*k_,0.),(-r*k_,s)]+[(-r*k_*cos(pi*k/14),s+.8*r*k_*sin(pi*k/14)) for k in range(1,14)]+[(r*k_,s),(r*k_,0.)]
    for loop in (out,ins):
        f.line([(x,0.,z) for x,z in loop],.017,'Blanco',n=4)
    for i,((a,b),(c,e)) in enumerate(zip(out,ins)):
        f.tube((a,0.,b),(c,0.,e),.01,'Blanco',n=3)
        if 1 <= i < len(out)-2:
            f.tube((a,0.,b),(ins[i+1][0],0.,ins[i+1][1]),.008,'Blanco',n=3)
    def corre(loop, paso, mats, d=-.03, r_=.032):
        rest = 0.
        n = 0
        for (a,b),(c,e) in zip(loop,loop[1:]):
            l = hypot(c-a,e-b)
            t = rest
            while t < l:
                f.lump(a+(c-a)*t/l,d,b+(e-b)*t/l,r_,r_,r_,mats[n%len(mats)],n=4,bands=2)
                n += 1
                t += paso
            rest = t-l
    corre(out,.13,('Bombilla',))
    corre(ins,.13,tonos)
    mid = [((a+c)/2,(b+e)/2) for (a,b),(c,e) in zip(out,ins)]
    for i,(x,z) in enumerate(mid[1:-1]):           # flowers of light
        for j in range(5):
            a = 2*pi*j/5+i
            f.lump(x+.062*cos(a),-.03,z+.062*sin(a),.026,.026,.026,bombillas[(i+(j == 0))%5],n=4,bands=2)
    g = f.child(0.,0.,h)
    if navaja:                                     # the penknife of Albacete, half open
        mango = [(-.78,.3),(-.7,.17),(-.3,.12),(.1,.17),(.2,.27),(.14,.38),(-.28,.33),(-.66,.42)]
        hoja = [(.12,.24),(.3,.2),(.66,.5),(.84,.92),(.52,.72),(.16,.38)]
        g.prism(mango,0.,.06,'Madera')
        g.prism(hoja,.012,.03,'Acero')
        for x,z in ((-.68,.29),(.1,.28)):
            g.box(x,.02,z,.09,.09,.2,'Oro')
        for loop,mat in ((mango,'Bombilla amarilla'),(hoja[1:],'Bombilla')):
            for (a,b),(c,e) in zip(loop,loop[1:]+(loop[:1] if loop is mango else [])):
                luces(g,(a,-.03,b),(c,-.03,e),.13,mat,.03,False)
                g.lump(a,-.03,b,.03,.03,.03,mat,n=4,bands=2)
        for x in (-.5,.0):
            g.tube((x,.02,-.03),(x,.02,.16),.014,'Hierro',n=3)
        return
    for j in range(8):
        a = 2*pi*j/8+pi/2
        l = .36 if j%2 == 0 else .2
        g.tube((0.,0.,.2),(l*cos(a),0.,.2+l*sin(a)),.012,'Blanco',n=3)
        for t in (.35,.7,1.):
            g.lump(t*l*cos(a),-.03,.2+t*l*sin(a),.03,.03,.03,'Bombilla amarilla' if j%2 == 0 else 'Bombilla roja',n=4,bands=2)


def fuente_del_paseo(rng):
    """The round fountain in the walk, in a ring of flowers."""
    x, d = paseo(0.,fuente_u)
    f = Frame('Fuente del Paseo',x,d,.08,0.)
    torno(f,[(0.,1.24),(.2,1.2),(.24,1.26),(.3,1.26)],'Piedra',24,lid=False)
    corona(f,1.04,1.26,.3,'Piedra',24)
    w = Frame('Agua • fuente',x,d,.08,0.)
    corona(w,0.,1.05,.24,'Fjord',24)
    torno(f,[(.0,.2),(.2,.18),(.3,.1),(.62,.08),(.68,.12)],'Piedra',10)
    torno(f,[(.66,.2),(.76,.46),(.8,.48)],'Piedra',16)
    corona(w,0.,.44,.806,'Fjord',16)
    torno(f,[(.8,.09),(1.05,.06),(1.1,.1)],'Piedra',8)
    torno(f,[(1.08,.12),(1.14,.25),(1.17,.26)],'Piedra',12)
    f.lump(0.,0.,1.24,.07,.07,.1,'Piedra',n=8,bands=4)
    for i in range(10):                            # threads from the bowls and jets from the rim
        a = 2*pi*i/10
        chorro(f,(.25*cos(a),.25*sin(a),1.15),(.4*cos(a),.4*sin(a),.8),.03,.016,rng,2)
        chorro(f,(.46*cos(a+.3),.46*sin(a+.3),.8),(.7*cos(a+.3),.7*sin(a+.3),.24),.04,.018,rng,3)
        chorro(f,(1.*cos(a+.15),1.*sin(a+.15),.25),(.56*cos(a+.15),.56*sin(a+.15),.24),.2,.016,rng,3)
    b = Frame('Terrace flowers • fuente',x,d,.08,0.)
    for i in range(56):
        a = 2*pi*i/56
        for r,tone in ((1.44,(0,4)[i%2]),(1.6,2 if i%3 else 3),(1.76,(5,1)[i%2])):
            flores(b,r*cos(a+r),r*sin(a+r),.02,rng,tone,1.)
    corona(f,1.27,1.92,.02,'Césped',40)
    for i in range(40):
        a, c = 2*pi*i/40, 2*pi*(i+1)/40
        f.face([(1.92*cos(a),1.92*sin(a),.0),(1.92*cos(c),1.92*sin(c),.0),(1.92*cos(c),1.92*sin(c),.05),(1.92*cos(a),1.92*sin(a),.05)],'Imposta')


def chorro(f, a, b, h, r, rng, gotas=6):
    """An arc of water from a to b, h metres high, that breaks into drops."""
    def at(t):
        return a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1]), a[2]+t*(b[2]-a[2])+4.*h*t*(1.-t)
    ts = (0.,.16,.34,.52,.7,.84)
    for p,q in zip(ts,ts[1:]):
        f.tube(at(p),at(q),r*(1.-.4*p),'Espuma',r*(1.-.4*q),n=4)
    for i in range(gotas):
        x, d, z = at(.8+.2*(i+rng.random())/gotas)
        f.lump(x+rng.gauss(0.,.4*r),d+rng.gauss(0.,.4*r),z,.8*r,.8*r,1.6*r,'Espuma',n=4,bands=2)


def caballo(f, tono, crin='Pelo', k=1.):
    """A horse at a walk, nose to the front (-d)."""
    f.lump(0.,0.,.4*k,.085*k,.2*k,.095*k,tono,n=8,bands=4)
    f.tube((0.,-.15*k,.43*k),(0.,-.27*k,.64*k),.068*k,tono,.045*k,6)
    f.tube((0.,-.24*k,.65*k),(0.,-.38*k,.55*k),.045*k,tono,.028*k,6)
    f.tube((0.,-.12*k,.5*k),(0.,-.24*k,.69*k),.022*k,crin,.016*k,4)
    f.tube((0.,.19*k,.44*k),(0.,.27*k,.2*k),.026*k,crin,.014*k,5)
    for s in (-1,1):
        f.lump(s*.025*k,-.25*k,.71*k,.012*k,.012*k,.03*k,tono,n=4,bands=2)
        for d,q in ((-.12,.07),(.13,-.06)):
            q *= s
            f.line([(s*.05*k,d*k,.36*k),(s*.05*k,(d-.6*q)*k,.2*k),(s*.05*k,(d-.4*q)*k,.02*k)],.022*k,tono,n=4)


def coche_de_caballos(f, rng, tono):
    """An open carriage behind two horses, nose to the front (-d)."""
    for s,t in ((-1,tono),(1,tono)):
        caballo(f.child(s*.15,-.72),t)
        f.tube((s*.05,-.95,.42),(s*.05,.0,.3),.01,'Tablas',n=3)
        f.line([(s*.15,-.98,.6),(s*.12,-.5,.52),(s*.06,.06,.66)],.006,'Granate',n=3)
    f.box(0.,.5,.3,.42,.82,.05,'Granate')
    for d in (.12,.86):
        f.box(0.,d+.05,.4,.42,.24,.17,'Granate')
        f.box(0.,d+.05,.5,.38,.2,.03,'Beige')
    f.box(0.,.99,.52,.42,.05,.28,'Granate')
    f.box(0.,.02,.42,.36,.16,.06,'Tablas')
    f.shape([(-.23,.78,.72),(.23,.78,.72),(.23,1.06,.62),(-.23,1.06,.62),(-.23,1.1,.44),(.23,1.1,.44)],[(0,1,2,3),(3,2,5,4)],'Negro')
    for d,r in ((.16,.17),(.86,.21)):
        for s in (-1,1):
            loop = [(s*.25,d+r*cos(pi*k/6),r+.01+r*sin(pi*k/6)) for k in range(13)]
            f.line(loop,.016,'Amarillo',n=4)
            for k in range(6):
                f.tube(loop[k],loop[k+6],.008,'Amarillo',n=3)
    persona(f.child(0.,.04,.4),rng,.34,'él')
    for x,d in ((-.1,.86),(.1,.86)):
        sentado(f.child(x,d,.5),rng,.34,'ella' if x < 0. else None)


def cabalgata(f):
    """An imagined float at the end of the opening parade, drawn towards the open iron gate."""
    rng = Random(1710)
    for s in (-1,1):
        caballo(f.child(s*.204,1.1,0.,180.),'Caballo gris',k=1.12)
        f.tube((s*.26,.43,.31),(s*.31,1.23,.456),.015,'Tablas',n=4)
        f.line([(s*.19,1.4,.68),(s*.33,.93,.48),(s*.24,.47,.62)],.01,'Granate',n=3)
        for v in (-.48,.42):
            f.tube((s*.37,v,.177),(s*.43,v,.177),.171,'Forja',n=10)
            f.tube((s*.43,v,.177),(s*.455,v,.177),.09,'Oro',n=8)
        for i in range(7):
            persona(f.child(s*.817,-.84+.38*i,.015,180.+s*18.),rng,.424,'ella' if i%2 else 'él',i%2==1)
    # The skirt is fringed in gold, with red and white flowers round the deck.
    f.box(0.,0.,.33,.93,1.42,.228,'Granate')
    f.box(0.,0.,.246,.951,1.438,.05,'Oro')
    f.box(0.,0.,.464,1.,1.47,.058,'Amarillo')
    for s in (-1,1):
        for x,v in [(s*.44,(k-5)*.13) for k in range(11)]+[((k-3)*.127,s*.68) for k in range(7)]:
            f.lump(x,v,.54,.085,.082,.074,rng.choice(('Rojo','Blanco','Rojo','Rosa')),n=6,bands=3)
        for j in (-1,1):
            f.tube((s*.316,j*.411,.5),(s*.316,j*.411,1.482),.026,'Oro',n=6)
            f.lump(s*.396,j*.621,.738,.063,.063,.092,'Bombilla',n=6)
            f.tube((s*.396,j*.621,.54),(s*.396,j*.621,.7),.021,'Forja',n=4)
        luces(f,(s*.428,-.56,1.388),(s*.428,.56,1.388),.156,'Bombilla',r=.03)
    # Embroidered mantle and gilded sunburst under the canopy.
    f.tube((0.,0.,.5),(0.,0.,.644),.265,'Oro',.218,n=10)
    f.tube((0.,0.,.635),(0.,0.,1.052),.246,'Marino',.084,n=10)
    f.lump(0.,-.013,1.094,.084,.086,.098,'Piel',n=7)
    f.tube((0.,0.,1.154),(0.,0.,1.269),.062,'Oro',.109,n=8)
    for i in range(21):
        a = pi*i/20
        f.tube((.154*cos(a),.082,1.035+.142*sin(a)),(.258*cos(a),.082,1.035+.253*sin(a)),.017,'Oro',.006,n=4)
    f.box(0.,0.,1.466,.872,1.177,.096,'Granate')
    f.box(0.,0.,1.52,.9,1.206,.035,'Oro')
    for s in (-1,1):
        f.face([(-.431,s*.58,1.54),(.431,s*.58,1.54),(.212,s*.28,1.68),(-.212,s*.28,1.68)][::-s],'Granate')
        f.face([(s*.431,-.58,1.54),(s*.431,.58,1.54),(s*.212,.28,1.68),(s*.212,-.28,1.68)][::s],'Granate')
    f.box(0.,0.,1.68,.47,.61,.047,'Oro')
    f.light('Carroza',(0.,-.31,1.277),2.4,.074,'ffe4a1',(0.,0.,.812))


def paseo_de_la_feria(rng):
    """Trees, stalls, garlands, light arches, beds, benches and the crowd between the mills and the gate."""
    p, t = Frame('Paseo',*portal,.076,degrees(sesgo)), Frame('Troncos',*portal,.06,degrees(sesgo))
    b = Frame('Terrace flowers • paseo',*portal,.076,degrees(sesgo))
    libre = []
    kinds = 'navajas','dulces','cerámica','navajas','mimbre','juguetes','navajas','queso','dulces','cerámica','juguetes','mimbre'
    for k in range(20):
        u = -5.6-2.62*k
        for s in (-1,1):
            if abs(u-fuente_u) < 2.2:
                continue
            árbol(t.child(s*3.4,u+rng.uniform(-.14,.14),.02,rng.uniform(0.,360.)),rng.uniform(2.05,2.4),rng.uniform(.76,.9),rng,'Plátano' if (k+(s > 0))%3 else 'Morera',13 if u < -17. else 11,fans=24 if u < -17. else 20,fine=.56)
            suelo_llano(p,s*3.4-.3,u-.3,s*3.4+.3,u+.3,.012,'Tierra de feria')
            for i in range(11):                    # fairy lights in the crown
                a, z = 2.39996*i, rng.uniform(-.35,.8)
                q = .86*sqrt(1.-z*z)
                if q*sin(a) < .35:
                    p.lump(s*3.4+q*cos(a),u+q*sin(a),1.62+.66*z,.03,.03,.03,bombillas[i%5] if k%2 else 'Bombilla',n=4,bands=2)
    for k in range(19):                            # beds between the trees
        u = -6.9-2.62*k
        for s in (-1,1):
            if abs(u-fuente_u) < 2.:
                continue
            p.box(s*3.72,u,.035,.52,1.5,.09,'Imposta')
            p.box(s*3.72,u,.07,.42,1.4,.04,'Césped')
            tone = rng.choice(((0,3),(4,5),(1,2),(6,3),(5,4)))
            for i in range(8):
                for j in range(2):
                    flores(b,s*3.72+(j-.5)*.2,u-.6+1.2*i/7,.09,rng,tone[(i+j)%2],1.05)
    n = 0
    for k in range(33):                            # stalls in two rows with their fronts to the walk
        u = -7.9-1.45*k
        for s in (-1,1):
            if abs(u-fuente_u) < 2.7 or any(abs(u-a) < .8 for a in arcos_u):
                continue
            kind = kinds[n%12]
            puesto(p.child(s*2.28,u+rng.uniform(-.05,.05),0.,-90.*s),kind,rng,1.08,kind == 'navajas' and n%2 == 0)
            n += 1
    for i,u in enumerate(arcos_u):
        arco_de_luces(p.child(0.,u),3.7,2.5,(bombillas,('Bombilla roja','Bombilla amarilla'),('Bombilla azul','Bombilla rosa'),bombillas)[i%4],i in (1,3))
    poles = [-6.9-3.*k for k in range(17)]
    for i,u in enumerate(poles):                   # garlands from post to post
        near = abs(u-fuente_u) < 2.4
        for s in (-1,1):
            p.tube((s*1.62,u,0.),(s*1.62,u,2.02),.02,'Blanco',.014,5)
            p.lump(s*1.62,u,2.04,.035,.035,.04,'Oro',n=5,bands=2)
            if i+1 < len(poles):
                guirnalda(p,(s*1.62,u,1.96),(s*1.62,poles[i+1],1.96),.2,13,bombillas if s > 0 else bombillas[::-1],r=.034)
        if not near:
            guirnalda(p,(-1.62,u,1.96),(1.62,u,1.96),.24,14,(bombillas,('Bombilla',))[i%2],r=.036)
            guirnalda(p,(-1.62,u,1.74),(1.62,u,1.74),.16,15,('Rojo','Amarillo','Verde','Blanco','Azul'),banderines=True)
        if i+1 < len(poles):
            guirnalda(p,(-1.62,u,1.96),(1.62,poles[i+1],1.96),.26,15,(('Bombilla',),bombillas)[i%2],r=.034)
    for i,u in enumerate((-8.2,-13.,-18.6,-24.,-29.5,-35.,-40.5,-46.,-51.)):    # the light under the garlands
            p.light('Paseo',((-.5,.5)[i%2],u,1.75),58.,.35,'ffc37a')
    fuente_del_paseo(rng)
    f = Frame('Fuente • luz',*paseo(0.,fuente_u),.08)
    f.light('Fuente',(0.,-.8,.3),12.,.12,'cfe6ff',(0.,0.,.9))
    libre.append((0.,fuente_u,2.05))
    cabalgata(p.child(0.,-1.98,.012))
    libre += [(0.,-2.83+i*.56,1.109) for i in range(6)]
    for u,v,a in ((-10.6,-.75,176.),(-31.4,.7,8.)):  # carriages going both ways
        coche_de_caballos(p.child(v,u,0.,a),rng,'Caballo gris' if v < 0. else 'Caballo')
        libre += [(v,u+.5,.62),(v,u-.5,.62),(v,u,.62)]
    for u,v in ((-5.2,-2.8),(-19.2,1.1),(-37.,-1.)):
        globos(p.child(v,u,0.,rng.uniform(-30.,30.)),rng)
        libre.append((v,u,.35))
    count = tries = 0
    while count < 470 and tries < 14000:            # the crowd, thickest towards the gate
        tries += 1
        u = -.9-54.*rng.random()**1.15
        v = rng.uniform(-1.5,1.5) if u < -6.6 else rng.uniform(-4.2,4.4)
        if any(hypot(v-a,u-c) < r for a,c,r in libre) or any(abs(u-a) < .12 for a in arcos_u) or u > -1.1 and abs(v) > .7:
            continue
        party = rng.choice((1,1,2,2,2,3))
        dress, a = rng.random() < .15, rng.uniform(0.,2.*pi)
        for i in range(party):
            x, y = v+.19*(i-(party-1)/2)*cos(a), u+.19*(i-(party-1)/2)*sin(a)
            if abs(x) > (1.52 if u < -6.6 else 4.3) or any(hypot(x-e,y-c) < r for e,c,r in libre):
                continue
            libre.append((x,y,.15))
            persona(p.child(x,y,.012,rng.choice((0.,180.))+rng.uniform(-50.,50.)),rng,.36 if i < 2 or rng.random() < .5 else .25,('ella','él')[i%2] if dress else None)
            count += 1
    for s in (-1,1):                               # benches near the gate
        g = p.child(s*2.95,-3.,0.,-90.*s)
        banco(g)
        sentado(g.child(.12,0.,.15),rng)
    e = Frame('Paseo • acera',*portal,.06,degrees(sesgo))
    for i in range(17):                            # the pavement on the right: benches, planters and passers-by
        u = -8.2-2.62*i
        if i%2:
            banco(e.child(4.62,u,0.,90.))
            if i%4 == 1:
                sentado(e.child(4.62,u,.15,90.),rng)
        else:
            e.box(4.66,u,.09,.34,.8,.18,'Barro')
            mata(Frame('Matas',*portal,.2,degrees(sesgo)).child(4.66,u),.2,rng,'Encina',(0,1,4,5)[i//2%4],2)
        persona(e.child(4.95+.12*(i%3),u+1.1,0.,rng.choice((0.,180.))+rng.uniform(-30.,30.)),rng)
        if i%3 == 0:
            persona(e.child(-4.75,u+.7,.0,rng.choice((0.,180.))),rng) if float(verde(*paseo(-4.75,u+.7))) < 0. else None
    for s in (-1,1):
        for u in (-1.9,-5.):
            farol(p.child(s*3.9,u),1.5,(-1,1))


arcos_u = -11.6,-21.4,-32.8,-44.2                  # the light arches over the walk


# --- Molino de la Feria ----------------------------------------------------------------------

def molino(f, rng, giro_aspas):
    """A white tower mill of La Mancha: blue foot, dark cap and four lattice sails. The sails look to the front."""
    torno(f,[(0.,.76),(.2,.735)],'Añil',20,lid=False)
    torno(f,[(.2,.728),(1.62,.58)],'Cal',20,lid=False)
    torno(f,[(1.58,.62),(1.64,.66),(1.68,.66)],'Imposta',20,lid=False)
    torno(f,[(1.66,.7),(1.78,.58),(2.22,.17),(2.36,.03)],'Tablas',20)
    for i in range(20):                            # battens on the cap
        a = 2*pi*i/20
        f.line([(1.015*r*cos(a),1.015*r*sin(a),z+.006) for z,r in ((1.66,.7),(1.78,.58),(2.22,.17))],.011,'Madera',n=3)
    f.lump(0.,0.,2.4,.05,.05,.06,'Tablas',n=6)
    herradura(f,.0,0.,.3,.56,'Añil','Piedra',.05,-.752)
    placa(f,.0,-.772,.27,.012,.5,'Tablas')
    f.box(0.,-.86,.03,.5,.24,.06,'Piedra')
    for a in (-62.,-31.,0.,31.,62.):               # the small windows under the eaves
        g = f.child(.595*sin(radians(a)),-.595*cos(radians(a)),0.,a)
        placa(g,0.,-.012,1.4,.17,.19,'Añil')
        placa(g,0.,-.018,1.4,.11,.13,vidrios[3])
    placa(f.child(.655*sin(radians(24.)),-.655*cos(radians(24.)),0.,24.),0.,-.016,.9,.13,.17,vidrios[2])
    f.box(0.,-.62,1.9,.3,.5,.26,'Tablas')          # the dormer of the axle
    c = (0.,-1.0,1.94)
    f.tube((0.,-.4,1.9),(0.,-1.07,1.945),.055,'Madera',n=8)
    f.lump(0.,-1.08,1.945,.08,.05,.08,'Hierro',n=8)
    for k in range(4):
        a = radians(giro_aspas+90.*k)
        u, w = (cos(a),sin(a)), (-sin(a),cos(a))
        at = lambda t,s: (c[0]+t*u[0]+s*w[0],c[1],c[2]+t*u[1]+s*w[1])
        f.tube(at(0.,0.),at(1.42,0.),.022,'Madera',.014,5)
        for s in (-.17,.17):
            f.tube(at(.3,s),at(1.4,s),.012,'Madera',n=4)
        for i in range(10):
            f.tube(at(.3+1.1*i/9,-.17),at(.3+1.1*i/9,.17),.009,'Madera',n=3)
        x0, x1 = .34, 1.36                         # canvas on one half of each sail
        q = [at(x0,.012),at(x1,.012),at(x1,.162),at(x0,.162)]
        f.face([(x,d-.014,z) for x,d,z in q],'Blanco')
    f.line([(0.,.5,1.86),(.1,1.1,.9),(.14,1.42,.04)],.03,'Madera',n=5)


def molinos_de_la_feria(rng):
    """The two mills of 1979 with the water wheel between them, and the pond in front."""
    for i,(x,d) in enumerate(molinos):
        molino(Frame('Molino de la Feria',x,d,.08,(13.,-3.)[i]),rng,(24.,58.)[i])
    f = Frame('Noria del molino',*paseo(-7.25,-28.35),.07,degrees(sesgo))
    r, z = .66, .86
    f.box(0.,.42,.42,1.5,.4,.84,'Piedra')          # the wall that carries wheel and spout
    f.box(0.,.42,.86,1.6,.48,.05,'Imposta')
    f.box(0.,.42,.96,.26,.6,.14,'Madera')
    for d in (-.13,.13):
        for q in (r,.8*r):
            loop = [(q*cos(2*pi*k/16),d,z+q*sin(2*pi*k/16)) for k in range(17)]
            f.line(loop,.018,'Madera',n=4)
        for k in range(8):
            a = 2*pi*k/8
            f.tube((0.,d,z),(r*cos(a),d,z+r*sin(a)),.014,'Madera',n=4)
    for k in range(16):
        a = 2*pi*(k+.5)/16
        f.beam((.78*r*cos(a),0.,z+.78*r*sin(a)),(1.02*r*cos(a),0.,z+1.02*r*sin(a)),.018,.26,'Tablas')
    f.tube((0.,-.24,z),(0.,.3,z),.04,'Hierro',n=8)
    for x in (-.1,0.,.1):
        chorro(f,(x+.1,.1,1.02),(x+.62,-.05,.78),.03,.02,rng,3)
        chorro(f,(x+.3,-.3,.42),(x+.1,-1.6,.09),.09,.022,rng,4)
    x, d, p, q = estanque
    e = Frame('Estanque',x,d,0.,degrees(sesgo))
    w = Frame('Agua • estanque',x,d,0.,degrees(sesgo))
    n = 48
    ring = [(cos(2*pi*i/n)*(1.+.05*sin(4*pi*i/n)),sin(2*pi*i/n)) for i in range(n)]
    w.face([(p*u,q*v,.125) for u,v in ring],'Fjord')
    for (u,v),(s,t) in zip(ring,ring[1:]+ring[:1]):
        for k,mat in ((1.,'Piedra'),):
            a, b = 1.075, 1.11
            e.face([(p*u*.985,q*v*.985,.19),(p*a*u,q*b*v,.19),(p*a*s,q*b*t,.19),(p*s*.985,q*t*.985,.19)],mat)
            e.face([(p*a*u,q*b*v,.05),(p*a*s,q*b*t,.05),(p*a*s,q*b*t,.19),(p*a*u,q*b*v,.19)],mat)
            e.face([(p*s*.985,q*t*.985,.06),(p*u*.985,q*v*.985,.06),(p*u*.985,q*v*.985,.19),(p*s*.985,q*t*.985,.19)],mat)
    for i in range(9):                             # jets in the middle
        a = 2*pi*i/9
        chorro(e,(.12*cos(a),.12*sin(a),.13),(.78*cos(a),.62*sin(a),.13),.42,.024,rng,4)
    e.tube((0.,0.,.1),(0.,0.,.24),.05,'Piedra',n=8)
    for x_,d_,a in ((-1.5,-.5,30.),(-1.15,-.72,10.),(-1.75,-.1,60.),(1.35,.55,200.),(1.6,.2,150.)):                       # ducks
        g = e.child(x_,d_,.14,a)
        g.lump(0.,0.,.035,.05,.095,.05,'Blanco',n=7)
        g.tube((0.,-.06,.05),(0.,-.085,.135),.02,'Blanco',.018,5)
        g.lump(0.,-.095,.15,.026,.03,.026,'Blanco',n=6)
        g.tube((0.,-.115,.148),(0.,-.155,.142),.012,'Naranja',.006,4)
    b = Frame('Terrace flowers • molino',x,d,.1,degrees(sesgo))
    for i in range(70):                            # reeds, irises and roses round the pond
        a = 2*pi*i/70+rng.uniform(-.03,.03)
        r = rng.uniform(1.18,1.34)
        u, v = p*r*cos(a), q*r*1.04*sin(a)
        if .9 < a < 2.2 and rng.random() < .7:
            continue
        flores(b,u,v,0.,rng,(0,1,6,4,3)[(i//5)%5],1.25)
    m = Frame('Matas',x,d,.1,degrees(sesgo))
    for a,k,bloom in ((3.35,.3,None),(3.9,.36,1),(4.5,.27,None),(5.15,.33,0),(5.75,.3,None),(.12,.32,4),(2.75,.34,None),(.62,.3,None)):
        mata(m.child(1.46*p*cos(a),1.52*q*sin(a)),k,rng,'Encina' if bloom is None else 'Morera',bloom,3)
    for a in (2.3,2.42,2.54,.72,.84):              # reeds
        for k in range(7):
            f_ = b.child(p*1.12*cos(a)+rng.gauss(0.,.06),q*1.16*sin(a)+rng.gauss(0.,.05))
            leaf(f_,(0.,0.,0.),.2,.03,rng.uniform(0.,6.),rng.uniform(.4,.7),'Morera 3')
    for x,d in molinos:
        Frame('Molino de la Feria',x,d,.08).light('Molinos',(-.3,-2.,.1),26.,.15,'ffd9a0',(0.,0.,1.5))


# --- The bullring ----------------------------------------------------------------------------

def plaza_de_toros(rng):
    """The bullring of 1917: brick, horseshoe arches in two storeys, stepped cornices, and the main gate between two towers."""
    x, d, r = ruedo
    f = Frame('Plaza de toros',x,d,.06,0.)
    n, h = 32, 2.3
    torno(f,[(0.,r+.12),(.16,r+.12)],'Piedra',n,lid=False)
    corona(f,r-.1,r+.12,.16,'Piedra',n)
    portada = -128.
    for k in range(n):
        m = 2*pi*(k+.5)/n
        w, q = 2*r*sin(pi/n), r*cos(pi/n)
        g = f.child(q*cos(m),q*sin(m),0.,degrees(m)+90.)
        placa(g,0.,0.,h/2,w,h,'Ladrillo')
        for z,b,t,mat in ((1.14,.05,.07,'Piedra'),(1.98,.05,.06,'Piedra'),(2.1,.07,.1,'Ladrillo oscuro'),(2.2,.12,.09,'Ladrillo claro'),(2.29,.17,.08,'Piedra')):
            g.box(0.,-b/2+.01+.003*(k%2),z+.005*(k%2),w+2.*b*sin(pi/n)+.01,b+.02,t,mat)
        if sin(m) > .22:
            continue
        g.box(-w/2,-.02,h/2-.1,.1,.1,h-.2,'Ladrillo oscuro')
        herradura(g,0.,.2,.36,.76,('Tablas',vidrios[3],vidrios[2])[k%3],'Piedra',.055)
        for u in (-.16,.16):
            herradura(g,u,1.27,.19,.5,vidrios[(3,2,5,0)[k%4]],'Piedra',.035)
        placa(g,0.,-.008,1.06,w-.12,.06,'Azulejo azul' if k%2 else 'Azulejo verde')
        for u in (-.26,0.,.26):                    # pinnacles on the cornice
            g.box(u,-.05,2.38,.07,.07,.1,'Ladrillo')
        g.tube((-w/2,-.05,2.32),(-w/2,-.05,2.56),.04,'Ladrillo oscuro',.012,5)
    a_, b_ = r-.02, r-.92                          # the roof over the upper gallery
    for k in range(n):
        s, t = 2*pi*k/n, 2*pi*(k+1)/n
        f.face([(a_*cos(s),a_*sin(s),2.33),(a_*cos(t),a_*sin(t),2.33),(b_*cos(t),b_*sin(t),2.66),(b_*cos(s),b_*sin(s),2.66)],'Teja')
        f.face([(b_*cos(t),b_*sin(t),2.56),(b_*cos(s),b_*sin(s),2.56),(b_*cos(s),b_*sin(s),2.66),(b_*cos(t),b_*sin(t),2.66)],'Imposta')
        if sin(s) > -.3:
            f.tube((b_*cos(s),b_*sin(s),1.5),(b_*cos(s),b_*sin(s),2.58),.028,'Imposta',n=5)
        f.face([(r*.99*cos(t),r*.99*sin(t),1.5),(r*.99*cos(s),r*.99*sin(s),1.5),(r*.99*cos(s),r*.99*sin(s),2.3),(r*.99*cos(t),r*.99*sin(t),2.3)],interiores[k%5])
    rows = 9                                       # the seats, coloured by the crowd
    for j in range(rows):
        q0, q1 = r-.95-1.16*j/rows, r-.95-1.16*(j+1)/rows
        z = 1.5-1.02*(j+1)/rows
        for k in range(n):
            s, t = 2*pi*k/n, 2*pi*(k+1)/n
            if sin((s+t)/2) < -.35:
                continue
            f.face([(q0*cos(s),q0*sin(s),z),(q1*cos(s),q1*sin(s),z),(q1*cos(t),q1*sin(t),z),(q0*cos(t),q0*sin(t),z)],'Piedra')
            e = z+1.02/rows
            f.face([(q0*cos(t),q0*sin(t),z),(q0*cos(t),q0*sin(t),e),(q0*cos(s),q0*sin(s),e),(q0*cos(s),q0*sin(s),z)],'Imposta')
    corona(f,r-.98,r-.0,1.5,'Terraza',n)
    q = r-2.11
    corona(f,0.,q,.24,'Arena',n)
    torno(f,[(.24,q),(.5,q)],'Rojo',n,lid=False)
    for _ in range(150):                           # people on the seats
        a, j = rng.uniform(.05,pi-.05), rng.randrange(rows)
        q = r-.95-1.16*(j+.55)/rows
        z = 1.5-1.02*(j+1)/rows
        c = f.child(q*cos(a),q*sin(a),z,degrees(a)+90.+180.)
        c.lump(0.,0.,.08,.05,.05,.09,rng.choice(telas),n=5,bands=2)
        c.lump(0.,0.,.19,.032,.032,.04,rng.choice(('Piel','Piel oscura')),n=5,bands=2)
    # The main gate.
    a = radians(portada)
    g = f.child((r+.1)*cos(a),(r+.1)*sin(a),0.,portada+90.)
    g.box(0.,.1,1.32,1.5,.5,2.64,'Ladrillo')
    g.box(0.,.1,.09,1.6,.6,.18,'Piedra')
    herradura(g,0.,.0,.78,1.62,'Tablas','Piedra',.09,-.152)
    for i in range(6):                             # two leaves of planks under a lit fanlight
        g.box(.62*((i+.5)/6-.5),-.172,.5,.09,.02,.98,'Madera')
    for z in (.2,.6,.9):
        g.box(0.,-.186,z,.62,.016,.045,'Forja')
    herradura(g,0.,1.05,.6,.47,interiores[2],None,.0,-.158)
    for i in range(1,5):
        g.tube((0.,-.18,1.08),(.3*cos(pi*i/5),-.18,1.2+.3*sin(pi*i/5)),.012,'Forja',n=3)
    for i in range(9):                             # voussoirs in two colours
        t = -.35+(pi+.7)*i/8
        g.beam((.46*cos(t),-.17,1.17+.46*sin(t)),(.6*cos(t),-.17,1.17+.6*sin(t)),.1,.02,('Piedra','Ladrillo oscuro')[i%2])
    placa(g,0.,-.16,2.12,1.2,.24,'Azulejo azul')
    placa(g,0.,-.166,2.12,1.08,.14,'Azulejo blanco')
    for z,b,t,mat in ((2.4,.05,.08,'Piedra'),(2.6,.1,.08,'Ladrillo claro'),(2.7,.14,.08,'Piedra')):
        g.box(0.,.1,z,1.5+2*b,.5+2*b,t,mat)
    for i in range(7):                             # a stepped gable
        k = 1.-abs(i-3)/3.
        g.box(.2*(i-3),-.02,2.74+.17*k+.05,.18,.16,.1+.34*k,'Ladrillo')
        g.box(.2*(i-3),-.02,2.8+.34*k+.05,.2,.18,.035,'Piedra')
    for s in (-1,1):
        t = g.child(s*.96,.06)
        t.box(0.,0.,1.5,.5,.5,3.,'Ladrillo')
        t.box(0.,0.,.1,.58,.58,.2,'Piedra')
        for z in (1.14,2.3,3.):
            t.box(0.,0.,z,.57,.57,.07,'Piedra')
        herradura(t,0.,.3,.2,.6,vidrios[3],'Piedra',.04,-.252)
        herradura(t,0.,1.3,.2,.68,vidrios[5],'Piedra',.04,-.252)
        for q_ in (0.,90.,-90.):
            herradura(t.child(0.,0.,0.,q_),0.,2.42,.2,.42,interiores[4],'Piedra',.035,-.252)
        t.box(0.,0.,3.08,.64,.64,.08,'Ladrillo claro')
        chapitel(t,0.,0.,3.12,.29,.62,4,('Azulejo verde','Azulejo blanco'),.3)
    g.light('Plaza de toros',(0.,-1.7,.12),26.,.15,'ffc98a',(0.,0.,1.8))
    for a in (-92.,-158.):
        x_, d_ = (r+1.2)*cos(radians(a)), (r+1.2)*sin(radians(a))
        f.light('Plaza de toros',(x_,d_,.12),20.,.15,'ffc98a',(.86*x_,.86*d_,1.6))
    f.light('Plaza de toros • ruedo',(0.,0.,2.2),46.,.4,'ffdcaa')
    for i,a in enumerate((-30.,-62.,-88.,-156.,176.)):
        tricolour('Bandera • plaza de toros',x+(r-.2)*cos(radians(a)),d+(r-.2)*sin(radians(a)),3.3,.42,(('c60b1e','ffc400','ffc400','c60b1e'),('9b1c31','f7f3ea'))[i%2],.12*i,vertical=bool(i%2))
        f.tube(((r-.2)*cos(radians(a)),(r-.2)*sin(radians(a)),2.3),((r-.2)*cos(radians(a)),(r-.2)*sin(radians(a)),3.34),.016,'Blanco',n=4)


# --- Rides, tents and the big wheel ----------------------------------------------------------

def gran_noria(f, h=4.7, n=20):
    """The big wheel: every spoke is a line of coloured light."""
    r, z = .43*h, .545*h
    f.box(0.,0.,.06,2.9,1.3,.12,'Azul')
    f.box(0.,0.,.13,2.8,1.2,.03,'Tablas')
    for d in (-.13,.13):
        for q,t,mat in ((1.,.026,'Rojo'),(.93,.012,'Blanco'),(.6,.014,'Blanco')):
            f.line([(q*r*cos(2*pi*k/(2*n)),d,z+q*r*sin(2*pi*k/(2*n))) for k in range(2*n+1)],t,mat,n=4)
        for k in range(n):
            a = 2*pi*k/n
            f.tube((0.,d,z),(r*cos(a),d,z+r*sin(a)),.012,'Blanco',n=3)
        for s in (-1,1):
            f.tube((s*1.2,2.6*d,.1),(0.,1.3*d,z),.05,'Azul',.04,6)
            luces(f,(s*1.14,2.6*d-.06,.35),(s*.1,1.3*d-.06,z-.15),.17,'Bombilla') if d < 0. else None
        f.tube((-.62,2.2*d,1.38),(.62,2.2*d,1.38),.025,'Azul',n=5)
    for k in range(n):
        a = 2*pi*k/n
        mat = bombillas[k%5]
        f.beam((.16*r*cos(a),-.165,z+.16*r*sin(a)),(.97*r*cos(a),-.165,z+.97*r*sin(a)),.034,.02,mat)
        b = a+pi/n                                 # zigzag of light between the rims
        f.beam((.62*r*cos(b),-.16,z+.62*r*sin(b)),(.92*r*cos(a),-.16,z+.92*r*sin(a)),.016,.012,'Bombilla')
        x, y = (r+.02)*cos(b), z+(r+.02)*sin(b)
        tone = ('Rojo','Amarillo','Azul','Rosa','Verde')[k%5]
        f.tube((x,-.16,y),(x,.16,y),.012,'Acero',n=3)
        f.box(x,0.,y-.2,.27,.24,.13,tone)          # a cabin
        f.box(x,0.,y-.005,.31,.28,.025,tone)
        for s in (-1,1):
            f.tube((x+s*.12,-.1,y-.14),(x+s*.12,-.1,y),.007,'Blanco',n=3)
        for s in (-.06,.06):
            f.lump(x+s,0.,y-.11,.032,.032,.04,'Piel',n=5,bands=2)
    for k in range(3*n):
        a = 2*pi*k/(3*n)
        f.lump(1.012*r*cos(a),-.17,z+1.012*r*sin(a),.036,.03,.036,bombillas[(k//3)%5] if k%3 else 'Bombilla',n=5,bands=2)
    f.tube((0.,-.24,z),(0.,.24,z),.13,'Amarillo',n=10)
    for k in range(10):
        a = 2*pi*k/10
        f.lump(.24*cos(a),-.2,z+.24*sin(a),.035,.03,.035,'Bombilla amarilla',n=4,bands=2)
    f.box(-1.0,-.42,.34,.5,.36,.5,'Amarillo')
    toldo(f,-1.,-.6,.66,.6,.24,.08,'Rojo',5)


def tiovivo(f, rng, r=1.35):
    """The carousel: two rings of horses under a striped tent."""
    torno(f,[(0.,r),(.1,r)],'Granate',24)
    torno(f,[(.1,.94*r),(.18,.94*r)],'Tablas',24)
    torno(f,[(.18,.24*r),(1.5,.24*r)],'Amarillo',10,lid=False)
    for k in range(10):
        g = f.child(0.,0.,0.,36.*k).child(0.,-.24*r*cos(pi/10))
        placa(g,0.,-.012,.9,.14,.95,interiores[4] if k%2 else 'Rojo')
    n = 20
    ring = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n+1)]
    rows = [(1.05*r,1.55),(.72*r,1.83),(.36*r,2.06),(.07*r,2.4)]
    for i in range(n):
        (a,b), (c,e) = ring[i], ring[i+1]
        tone = 'Rojo' if i%2 else 'Blanco'
        for (p,z),(q,y) in zip(rows,rows[1:]):
            f.face([(p*a,p*b,z),(p*c,p*e,z),(q*c,q*e,y),(q*a,q*b,y)],tone)
        m = 1.05*r
        f.face([(m*a,m*b,1.36),(m*(a+c)/2,m*(b+e)/2,1.29),(m*c,m*e,1.36),(m*c,m*e,1.55),(m*a,m*b,1.55)],'Oro' if i%2 else 'Azul')
        f.lump(1.08*r*a,1.08*r*b,1.57,.036,.036,.04,'Bombilla',n=5,bands=2)
        f.lump(1.08*r*(a+c)/2,1.08*r*(b+e)/2,1.36,.03,.03,.03,bombillas[i%5],n=4,bands=2)
        for (p,z),(q,y) in zip(rows,rows[1:]):
            f.lump((p+q)/2*a,(p+q)/2*b,(z+y)/2+.02,.026,.026,.026,'Bombilla amarilla',n=4,bands=2)
    torno(f,[(2.38,.09),(2.46,.11),(2.54,.05),(2.7,.008)],'Oro',8)
    for k in range(17):
        outer = k < 11
        a, q = 2*pi*(k/11 if outer else (k-11)/6+.05), .8*r if outer else .5*r
        x, d, z = q*cos(a), q*sin(a), .06*sin(3.*k)
        f.tube((x,d,.18),(x,d,1.55),.013,'Oro',n=4)
        g = f.child(x,d,.22+z,degrees(a)+180.)
        caballo(g,('Caballo gris','Caballo','Blanco','Caballo','Negro')[k%5],('Pelo','Oro')[k%2],.62 if outer else .52)
        f.child(x,d,.22+z,degrees(a)+180.).box(0.,.01,.31 if outer else .26,.11,.13,.03,('Rojo','Azul','Verde','Amarillo')[k%4])
    f.light('Tiovivo',(0.,-.9*r,1.2),20.,.2,'ffcf86')


def autos_de_choque(f, rng):
    """Bumper cars on a dark floor under a wide roof, edged with light."""
    w, l = 3.9, 2.7
    f.box(0.,0.,.07,w+.4,l+.4,.14,'Azul')
    f.box(0.,0.,.15,w,l,.02,'Gris oscuro')
    for x in (-w/2,-w/6,w/6,w/2):
        for d in (-l/2,l/2):
            f.box(x,d,.78,.08,.08,1.28,'Blanco')
    for i in range(12):
        a, b = (w+.5)*(i/12-.5), (w+.5)*((i+1)/12-.5)
        mat = 'Amarillo' if i%2 else 'Rojo'
        f.face([(a,-l/2-.25,1.42),(b,-l/2-.25,1.42),(b,0.,1.78),(a,0.,1.78)],mat)
        f.face([(b,l/2+.25,1.42),(a,l/2+.25,1.42),(a,0.,1.78),(b,0.,1.78)],mat)
        f.box((a+b)/2,-l/2-.26,1.5,b-a-.02,.05,.3,'Azul' if i%2 else 'Turquesa')
        for z in (1.38,1.62):
            f.lump((a+b)/2,-l/2-.3,z,.036,.03,.036,bombillas[i%5],n=4,bands=2)
        f.lump((a+b)/2,-l/2-.3,1.5,.05,.03,.05,'Bombilla amarilla',n=5,bands=2)
    for i in range(9):
        x, d = rng.uniform(-.42,.42)*w, l*(-.4+.8*((i*4)%9)/8.)
        g = f.child(x,d,.16,rng.uniform(0.,360.))
        torno(g.child(),[(0.,.17),(.07,.18),(.09,.16)],'Goma',8)
        g.box(0.,0.,.13,.2,.27,.1,rng.choice(('Rojo','Azul','Verde','Amarillo','Naranja','Rosa')))
        g.tube((0.,.1,.12),(0.,.1,1.3),.007,'Acero',n=3)
        sentado(g.child(0.,.05,.14),rng,.24)
    f.light('Autos de choque',(0.,-.3,1.3),30.,.4,'ffe0b8')


def sillas_voladoras(f, rng):
    """The chair ride, at rest."""
    torno(f,[(0.,1.3),(.1,1.3)],'Turquesa',20)
    torno(f,[(.1,.3),(.34,.24),(2.1,.14)],'Amarillo',10,lid=False)
    n = 16
    rows = [(1.02,2.1),(1.12,2.34),(.6,2.7),(.1,2.95)]
    for i in range(n):
        a, b = 2*pi*i/n, 2*pi*(i+1)/n
        for j,((p,z),(q,y)) in enumerate(zip(rows,rows[1:])):
            f.face([(p*cos(a),p*sin(a),z),(p*cos(b),p*sin(b),z),(q*cos(b),q*sin(b),y),(q*cos(a),q*sin(a),y)],('Turquesa','Rosa')[i%2] if j == 0 else ('Rosa','Blanco')[i%2])
        f.lump(1.15*cos(a),1.15*sin(a),2.34,.036,.036,.036,'Bombilla',n=4,bands=2)
        f.lump(1.05*cos(a),1.05*sin(a),2.1,.032,.032,.032,bombillas[i%5],n=4,bands=2)
        for q in (.98,.72):
            if i%2 and q < .8:
                continue
            x, d = q*cos(a+.1), q*sin(a+.1)
            for s in (-.05,.05):
                f.tube((x+s,d,2.1),(x+s,d,.72),.006,'Acero',n=3)
            f.box(x,d,.68,.13,.11,.03,('Rojo','Amarillo','Azul')[i%3])
            f.box(x,d+.05,.75,.13,.02,.12,('Rojo','Amarillo','Azul')[i%3])
            if i%3:
                sentado(f.child(x,d,.7,degrees(a)+180.),rng,.27)
    torno(f,[(2.92,.1),(3.02,.12),(3.2,.01)],'Oro',8)
    f.light('Sillas voladoras',(0.,-.75,1.95),20.,.25,'ffd2a0')


def torre_de_caída(f, rng, h=5.6):
    """The drop tower with its ring of seats half way up."""
    f.box(0.,0.,.08,1.7,1.7,.16,'Granate')
    for s in (-1,1):
        for t in (-1,1):
            f.tube((s*.17,t*.17,.1),(s*.17,t*.17,h-.4),.028,'Blanco',n=4)
    for i in range(18):
        z = .2+(h-.8)*i/18
        s = (-1)**i
        f.tube((-s*.17,-.17,z),(s*.17,-.17,z+(h-.8)/18),.013,'Rojo',n=3)
        f.beam((-.1,-.2,z+.05),(.1,-.2,z+.05),.05,.02,bombillas[i%5])
        for t in (-1,1):
            f.lump(t*.2,-.2,z+.14,.032,.03,.032,'Bombilla',n=4,bands=2)
    z = .52*h
    torno(f,[(z,.36),(z+.42,.36)],'Azul',10)
    torno(f,[(z-.02,.52),(z+.06,.52)],'Amarillo',12)
    for k in range(10):
        a = 2*pi*k/10
        g = f.child(.47*cos(a),.47*sin(a),z+.08,degrees(a)+90.)
        sentado(g,rng,.28)
    torno(f,[(h-.4,.42),(h-.22,.5),(h-.1,.42)],'Rojo',10)
    torno(f,[(h-.1,.3),(h+.25,.02)],'Amarillo',8)
    for k in range(10):
        a = 2*pi*k/10
        f.lump(.52*cos(a),.52*sin(a),h-.22,.036,.036,.036,bombillas[k%5],n=4,bands=2)


def tobogán(f, rng, h=2.9):
    """The helter-skelter: a striped tower with a slide wound round it."""
    n = 14
    r = lambda z: .5-.16*z/h
    for i in range(n):                             # stripes climb round the tower
        for j in range(6):
            a, b = 2*pi*i/n, 2*pi*(i+1)/n
            z0, z1 = h*j/6, h*(j+1)/6
            f.face([(r(z0)*cos(a),r(z0)*sin(a),z0),(r(z0)*cos(b),r(z0)*sin(b),z0),(r(z1)*cos(b),r(z1)*sin(b),z1),(r(z1)*cos(a),r(z1)*sin(a),z1)],('Rojo','Blanco','Amarillo','Blanco')[(i+j)%4])
    steps = 46
    way = [(.62-.14*k/steps,-pi/2+.4-2*pi*2.35*k/steps,.12+(h-.35)*k/steps) for k in range(steps+1)]
    for (q,a,z),(p,b,y) in zip(way,way[1:]):
        o, i = .16, -.1
        c = [((q+i)*cos(a),(q+i)*sin(a),z),((q+o)*cos(a),(q+o)*sin(a),z),((p+o)*cos(b),(p+o)*sin(b),y),((p+i)*cos(b),(p+i)*sin(b),y)]
        f.face(c[::-1],'Azul')
        f.face([c[1],(c[1][0],c[1][1],z+.09),(c[2][0],c[2][1],y+.09),c[2]],'Turquesa')
    for k in range(0,steps,2):
        q, a, z = way[k]
        f.lump((q+.18)*cos(a),(q+.18)*sin(a),z+.1,.03,.03,.03,bombillas[(k//2)%5],n=4,bands=2)
    torno(f,[(h,.5),(h+.05,.52)],'Azul',n)
    for i in range(8):
        a = 2*pi*i/8
        f.tube((.42*cos(a),.42*sin(a),h+.05),(.42*cos(a),.42*sin(a),h+.42),.014,'Blanco',n=4)
        f.lump(.56*cos(a),.56*sin(a),h+.46,.034,.034,.034,'Bombilla',n=4,bands=2)
    for i in range(12):
        a, b = 2*pi*i/12, 2*pi*(i+1)/12
        f.face([(.56*cos(a),.56*sin(a),h+.42),(.56*cos(b),.56*sin(b),h+.42),(0.,0.,h+.95)],('Rojo','Amarillo')[i%2])
    f.tube((0.,0.,h+.9),(0.,0.,h+1.25),.012,'Oro',n=4)
    f.face([(0.,0.,h+1.24),(.26,0.,h+1.16),(0.,0.,h+1.08)],'Azul')


def dragón(f, rng, a=2.3, b=1.35):
    """A small roller coaster for children: an oval over two humps, with a dragon for a train."""
    n = 40
    pts = []
    for k in range(n+1):
        t = 2*pi*k/n
        pts.append((a*cos(t),b*sin(t),.62+.36*cos(2.*t+.6)+.16*sin(t)))
    for q in (-.1,.1):
        f.line([((a+q)*cos(2*pi*k/n),(b+q)*sin(2*pi*k/n),pts[k][2]) for k in range(n+1)],.022,'Naranja',n=5)
    for k in range(n):
        t = 2*pi*k/n
        x, d, z = pts[k]
        f.tube(((a-.1)*cos(t),(b-.1)*sin(t),z),((a+.1)*cos(t),(b+.1)*sin(t),z),.012,'Naranja',n=3)
        if k%4 == 0:
            f.tube((x,d,0.),(x,d,z),.026,'Blanco',n=5)
        if k%2 == 0:
            f.lump((a+.17)*cos(t),(b+.17)*sin(t),z+.02,.032,.032,.032,bombillas[(k//2)%5],n=4,bands=2)
    for i in range(7):
        k = 27+2*i
        x, d, z = pts[k%n]
        u, v, y = pts[(k+1)%n]
        h = degrees(atan2(v-d,u-x))
        g = f.child(x,d,z+.03,h+90.)
        if i < 6:
            g.box(0.,0.,.1,.2,.19,.14,('Verde','Amarillo')[i%2])
            sentado(g.child(0.,.02,.12),rng,.24)
        else:
            g.lump(0.,0.,.16,.13,.2,.13,'Verde',n=8,bands=4)
            for s in (-1,1):
                g.lump(s*.07,-.1,.26,.035,.035,.04,'Amarillo',n=5)
                g.tube((s*.05,.05,.26),(s*.08,.14,.38),.02,'Naranja',.006,4)


def tómbola(f, rng, w, tela, fondo_=4):
    """A long booth with prizes: a lit back wall, a striped canopy and a row of bulbs."""
    f.box(0.,.5,.62,w,.9,1.24,'Imposta')
    placa(f,0.,.042,.74,w-.12,.84,interiores[fondo_])
    f.box(0.,-.07,.17,w,.24,.34,tela)
    f.box(0.,-.07,.35,w+.04,.3,.03,'Blanco')
    n = max(6,round(w/.2))
    for i in range(n):
        x = (w-.2)*(i/(n-1)-.5)
        for z in (.62,.86,1.04):
            f.lump(x,.0,z,.066,.05,.066,rng.choice(('Rojo','Amarillo','Azul','Rosa','Blanco','Verde','Mimbre','Naranja','Turquesa')),n=5,bands=3)
        if i%3 == 0:
            f.lump(x,-.08,.42,.06,.05,.06,rng.choice(('Rosa','Amarillo','Blanco')),n=5,bands=2)
    toldo(f,0.,-.0,1.3,w+.1,.46,.14,tela,2*round(w/.36)+1)
    f.box(0.,-.02,1.46,w+.06,.07,.3,tela)
    f.box(0.,-.065,1.46,w-.1,.02,.2,'Imposta')
    for i in range(round(w/.3)):                   # shapes instead of lettering
        x = (w-.36)*((i+.5)/round(w/.3)-.5)
        f.lump(x,-.08,1.46,.06,.02,.07,('Rojo','Azul','Amarillo','Verde')[i%4],n=(4,6,5)[i%3],bands=2)
    luces(f,(-w/2,-.08,1.64),(w/2,-.08,1.64),.15,bombillas)
    luces(f,(-w/2,-.48,1.15),(w/2,-.48,1.15),.2,'Bombilla')
    f.box(0.,.5,1.27,w+.04,.95,.04,'Zinc')
    persona(f.child(rng.uniform(-.3,.3)*w,-.01,.02),rng)


def carpa(f, rng, w, l, tela, h=1.05):
    """A fair marquee with a striped gable roof, open to the front, tables and light inside."""
    f.box(0.,l/2,.03,w,l,.06,'Tablas')
    top = 1.62*h
    n = max(5,2*round(l/.7)+1)
    e = w/2+.08
    for i in range(n):                             # stripes from eave to ridge
        a, b = l*i/n, l*(i+1)/n
        mat = tela if i%2 == 0 else 'Blanco'
        f.face([(-e,a,h),(0.,a,top),(0.,b,top),(-e,b,h)][::-1],mat)
        f.face([(e,a,h),(e,b,h),(0.,b,top),(0.,a,top)],mat)
        for s in (-1,1):
            f.face([(s*e,a,h-.12),(s*e,b,h-.12),(s*e,b,h),(s*e,a,h)][::s],mat)
            placa(f.child(s*w/2,(a+b)/2,0.,90.*s),0.,0.,h/2,b-a,h,'Blanco' if i%2 else 'Imposta')
    m = 2*max(3,round(w/.6))
    for i in range(m):                             # the gable, striped too
        a, b = e*(2.*i/m-1.), e*(2.*(i+1)/m-1.)
        y = lambda x: h+(top-h)*(1.-abs(x)/e)
        f.face([(a,-.01,h-.12),(b,-.01,h-.12),(b,-.01,y(b)),(a,-.01,y(a))],tela if i%2 else 'Blanco')
    placa(f,0.,.55*l,h/2,w-.06,h,interiores[(0,2,4)[round(10*w)%3]])
    for i in range(max(2,round(w/.85))):
        x = w*((i+.5)/max(2,round(w/.85))-.5)
        f.tube((x,.2,.06),(x,.2,.3),.02,'Madera',n=4)
        f.tube((x,.2,.3),(x,.2,.32),.17,'Blanco',n=8)
        for s in (-1,1):
            sentado(f.child(x+s*.25,.24,.2,90.*s),rng,.34,rng.choice((None,None,'ella','él')))
    luces(f,(-e,-.04,h-.1),(e,-.04,h-.1),.17,bombillas)
    luces(f,(-e,-.04,h+.04),(0.,-.04,top+.03),.17,'Bombilla')
    luces(f,(e,-.04,h+.04),(0.,-.04,top+.03),.17,'Bombilla',ends=False)
    f.tube((0.,.02,top-.02),(0.,.02,top+.5),.014,'Blanco',n=4)
    f.face([(0.,.02,top+.5),(.3,.02,top+.42),(0.,.02,top+.34)],tela)


def atracciones(rng):
    """The rides left of the gate, the booths before them and the marquees on both sides of the rings."""
    x, d = rueda
    gran_noria(Frame('Gran noria',x,d,.07,8.))
    tiovivo(Frame('Tiovivo',-6.3,-10.7,.08),rng)
    autos_de_choque(Frame('Autos de choque',-10.9,-11.8,.08,6.),rng)
    sillas_voladoras(Frame('Sillas voladoras',-8.8,-7.5,.08),rng)
    torre_de_caída(Frame('Torre de caída',-12.6,-7.9,.08),rng)
    tobogán(Frame('Tobogán',7.,-5.5,.08),rng)
    dragón(Frame('Dragón',-11.3,-3.7,.08,-6.),rng)
    for i,(x,d,w,a,tela) in enumerate(((-6.8,-15.1,2.3,4.,'Rojo'),(-9.4,-15.2,2.5,3.,'Azul'),(-12.05,-15.1,2.3,2.,'Granate'),(16.7,-14.9,2.4,4.,'Toldo'),(-9.7,.3,1.9,12.,'Toldo naranja'),(-11.9,.8,1.7,12.,'Turquesa'))):
        g = Frame('Tómbolas',x,d,.08,a)
        tómbola(g,rng,w,tela,(4,2,1,4,2,4)[i])
        if i < 4:
            g.light('Tómbolas',(0.,-.75,1.15),18.,.3,'ffc27a')
    for i,(x,d,w,l,a,tela) in enumerate(((11.6,3.4,2.5,3.2,-8.,'Toldo'),(14.6,3.1,2.6,3.2,-6.,'Rojo'),(17.5,3.2,2.4,3.2,-4.,'Azul'),(12.3,9.2,2.6,3.2,-8.,'Toldo naranja'),(15.4,9.,2.6,3.2,-6.,'Granate'),(18.4,9.,2.5,3.2,-4.,'Turquesa'),
                                         (12.8,-2.6,2.3,3.,-8.,'Rojo'),(15.7,-2.4,2.4,3.,-7.,'Toldo'),(-10.2,3.2,2.4,3.,8.,'Azul'),(-13.,3.6,2.4,3.,7.,'Toldo naranja'),(-10.9,8.8,2.5,3.,9.,'Granate'),(-13.7,9.2,2.4,3.,8.,'Turquesa'))):
        g = Frame('Casetas',x,d,.08,a)
        carpa(g,rng,w,l,tela)
        if i in (0,1,3,6,7,9):
            g.light('Casetas',(0.,-.3,.95),20.,.3,'ffc27a')
    g = Frame('Churrería',-5.6,-7.5,.08,18.)      # a fryer with a little steam
    g.box(0.,.3,.42,1.3,.7,.7,'Amarillo')
    placa(g,0.,-.056,.55,1.1,.34,interiores[4])
    toldo(g,0.,-.05,.86,1.36,.34,.1,'Rojo',7)
    g.box(0.,.3,.79,1.36,.76,.05,'Zinc')
    g.tube((.36,.42,.8),(.36,.42,1.12),.06,'Acero',n=8)
    luces(g,(-.66,-.4,.74),(.66,-.4,.74),.16,bombillas)
    a = Frame('Ferial • gente',0.,0.,.08)
    taken = [(-6.3,-10.7,1.55),(-10.9,-11.8,2.4),(-8.8,-7.5,1.45),(-12.6,-7.9,1.1),(7.,-5.5,.9),(-11.3,-3.7,2.6),(-5.6,-7.5,.95),(-6.8,-14.7,1.3),(-9.4,-14.8,1.4),(-12.05,-14.7,1.3),(16.7,-14.5,1.3),(-9.7,.6,1.1),(-11.9,1.1,1.),
             (ruedo[0],ruedo[1],ruedo[2]+1.),(12.8,-1.1,1.9),(15.7,-.9,1.9),(19.3,-12.4,1.5),(20.3,-7.6,1.),(19.,-7.4,1.),(20.6,-4.6,1.),(19.3,-4.2,1.),(18.,-3.6,.9),(20.9,-1.4,1.),(19.6,-.9,1.),(18.3,.2,1.),(17.2,-6.9,.9)]
    count = tries = 0
    while count < 215 and tries < 8000:
        tries += 1
        x, d = rng.uniform(6.2,20.6),rng.uniform(-16.9,2.6)
        if rng.random() < .62:
            x, d = rng.uniform(-14.2,-4.6), rng.uniform(-16.6,2.6)
        if float(bordillo(x,d)) < .3 or any(hypot(x-u,d-v) < r for u,v,r in taken) or hypot(x-centro[0],d-centro[1]) < corral[1]+.3:
            continue
        taken.append((x,d,.17))
        persona(a.child(x,d,0.,rng.uniform(0.,360.)),rng,.36 if rng.random() < .8 else .25,rng.choice((None,)*8+('ella','él')))
        count += 1


rueda = 7.,14.7                                    # the big wheel, behind the rings


# --- Flats on both sides ---------------------------------------------------------------------

def azotea(f, w, l, z, rng, tono, k=1.):
    """A flat roof in use: tiles, parapet, stair heads, washing, sun blinds, tanks, panels and plants."""
    f.box(0.,l/2,z+.006,w-.13,l-.13,.02,rng.choice(('Terraza','Terraza','Grava')))
    for x,d,a,b in ((0.,.03,w,.06),(0.,l-.03,w,.06),(-w/2+.03,l/2,.06,l-.12),(w/2-.03,l/2,.06,l-.12)):
        f.box(x,d,z+.08*k,a,b,.16*k,tono)
        f.box(x,d,z+.17*k,a+.02,b+.02,.022,'Imposta')
    parts = max(1,round(w/1.7))
    for i in range(parts):
        c, p, s = w*((i+.5)/parts-.5), w/parts, rng.choice((-1,1))
        x, d = c+.22*p*s, l*rng.uniform(.62,.74)
        if i%2 == 0:
            f.box(x,d,z+.22*k,.46*k,.5*k,.44*k,tono)
            f.box(x,d,z+.45*k,.53*k,.57*k,.03,'Imposta')
            placa(f,x-.04,d-.252*k,z+.18*k,.15*k,.3*k,'Persiana verde')
            f.tube((x,d,z+.4*k),(x,d,z+.96*k),.008,'Aluminio',n=3)
            for j in range(4):
                f.tube((x-.11,d,z+(.78+.05*j)*k),(x+.11,d,z+(.78+.05*j)*k),.005,'Aluminio',n=3)
        kind = rng.random()
        if kind < .32:                             # washing
            y = l*.32
            for q in (-1,1):
                f.tube((c+q*p*.36,y,z),(c+q*p*.36,y,z+.32*k),.008,'Hierro',n=3)
            for j in range(5):
                h = (.17-.03*(j%3))*k
                placa(f,c+p*(-.27+.135*j),y-.004,z+.31*k-h/2,p*.11,h,rng.choice(('Blanco','Blanco','Celeste','Rojo','Amarillo','Rosa')))
        elif kind < .54:                           # a blind over a table
            y = l*.5
            for q in (-1,1):
                f.tube((c+q*p*.36,y-.5*k,z),(c+q*p*.36,y-.5*k,z+.32*k),.008,'Blanco',n=3)
            toldo(f,c,y,z+.42*k,p*.78,.52*k,.1*k,rng.choice(('Toldo','Naranja','Beige','Azul','Rojo')),rng.choice((1,1,6)))
            f.box(c,y-.26*k,z+.1*k,.24*k,.16*k,.016,'Blanco')
        elif kind < .74:                           # tanks
            for j in range(2):
                f.tube((c+p*(-.2+.34*j),l*.34,z),(c+p*(-.2+.34*j),l*.34,z+.3*k),.12*k,rng.choice(('Gris','Blanco','Celeste')),.12*k,8)
        else:                                      # solar panels
            for j in range(3):
                a = c+p*(-.27+.27*j)
                f.shape([(a-.12*k,l*.26,z+.04),(a+.12*k,l*.26,z+.04),(a+.12*k,l*.26+.24*k,z+.2*k),(a-.12*k,l*.26+.24*k,z+.2*k)],[(0,1,2,3)],'Placa solar')
        f.box(c-.2*p*s,l*.86,z+.09*k,.2*k,.13*k,.15*k,'Blanco')
        if rng.random() < .55:
            g = f.child(name='Terrace flowers • azoteas')
            for j in range(rng.randint(2,4)):
                u, y = c+p*rng.uniform(-.4,.4), rng.choice((.2,l-.2))
                f.tube((u,y,z+.02),(u,y,z+.1*k),.04*k,'Barro',.052*k,6)
                g.lump(u,y,z+.17*k,.085*k,.08*k,.1*k,f'Encina {rng.choice((2,3,4))}',rng,n=5)


def tejado(f, w, l, z, rise, tono, tile, over=.12):
    """Four slopes of clay tiles."""
    a, b = w/2+over, l/2+over
    r = max(.03,a-.95*b)
    f.box(0.,l/2,z+.02,2*a-.04,2*b-.04,.05,'Imposta')
    e = [(-a,l/2-b),(a,l/2-b),(a,l/2+b),(-a,l/2+b)]
    p, q = (-r,l/2,z+rise), (r,l/2,z+rise)
    f.face([(*e[0],z+.05),(*e[1],z+.05),q,p],tile)
    f.face([(*e[2],z+.05),(*e[3],z+.05),p,q],tile)
    f.face([(*e[1],z+.05),(*e[2],z+.05),q],tile)
    f.face([(*e[3],z+.05),(*e[0],z+.05),p],tile)
    f.tube(p,q,.03,'Teja vieja',n=5)
    for i in range(max(1,round(w/2.6))):
        x = w*((i+.5)/max(1,round(w/2.6))-.5)*.72
        f.box(x,.66*l,z+.3+.4*rise,.17,.15,.44,tono)
        f.box(x,.66*l,z+.53+.4*rise,.22,.2,.03,'Imposta')


def balcón(f, x, z, p, s, tono, rng, tela):
    """One terrace: open below a blind, or glazed in by its owners."""
    f.box(x,-.17*s,z+.05*s,.98*p,.36*s,.08*s,'Imposta')
    placa(f,x,-.008,z+.5*s,.84*p,.82*s,vidrio(rng))
    kind = rng.random()
    if kind < .2:
        f.box(x,-.17*s,z+.24*s,.96*p,.34*s,.32*s,tono)
        f.box(x,-.17*s,z+.66*s,.95*p,.33*s,.54*s,rng.choice(vidrios[:3]))
        for i in range(4):
            f.box(x+.95*p*(i/3-.5),-.34*s,z+.66*s,.04*s,.03*s,.54*s,'Blanco')
        f.box(x,-.17*s,z+.955*s,.98*p,.37*s,.06*s,'Blanco')
        return
    f.box(x,-.33*s,z+.22*s,.98*p,.045*s,.3*s,tono if kind < .7 else 'Hierro')
    f.box(x,-.33*s,z+.4*s,.98*p,.03*s,.03*s,'Aluminio')
    if kind < .8:
        toldo(f,x,-.02,z+.99*s,.96*p,rng.choice((.46,.5,.36))*s,rng.choice((.2,.3,.36))*s,tela if rng.random() < .88 else rng.choice(('Beige','Azul','Naranja','Blanco')),rng.choice((1,1,1,5)))
    elif kind < .9:                                # washing
        for i in range(4):
            placa(f,x+p*(-.3+.2*i),-.36*s,z+(.62-.03*(i%2))*s,.14*p,.26*s,rng.choice(('Blanco','Blanco','Celeste','Rojo','Amarillo','Rosa')))
    else:                                          # flowers
        g = f.child(name='Terrace flowers • balcones')
        for i in range(4):
            g.lump(x+p*(-.33+.22*i),-.36*s,z+.46*s,.1*s,.08*s,.09*s,f'Flor {rng.choice((0,1,4))}' if i%2 else 'Encina 3',rng,n=5,bands=2)


def bloque(f, w, l, n, rng, s=.5, tono='Ladrillo', techo='azotea', tela='Toldo', fine=True):
    """A block of flats with shops, its front at -d: terraces with blinds, a tiled or a lived-in roof."""
    low = 1.08*s
    top = low+n*s
    f.box(0.,l/2,(top+low)/2,w,l,top-low,tono)
    f.box(0.,l/2,low/2-.2,w,l,low+.4,tono)
    m = max(3,3*round(w/(3.6*s)))
    p = w/m
    for i in range(m):
        x = w*((i+.5)/m-.5)
        if i%6 == 4:
            placa(f,x,-.012,.45*s,.62*p,.88*s,'Imposta')
            placa(f,x,-.02,.42*s,.4*p,.8*s,vidrios[3])
            continue
        placa(f,x,-.012,.42*s,.86*p,.7*s,vidrio(rng,True))
        f.box(x,-.03,.86*s,.9*p,.06,.17*s,rng.choice(('Rojo','Azul','Verde','Blanco','Amarillo','Gris oscuro','Naranja')))
        if fine and rng.random() < .5:
            toldo(f,x,-.06,.8*s,.88*p,.5*s,.18*s,rng.choice(('Rojo','Verde','Beige','Azul','Toldo')),rng.choice((1,5)))
    for j in range(n):
        z = low+j*s
        f.box(0.,l/2,z,w+.03,l+.03,.08*s,'Imposta')
        for i in range(m):
            x = w*((i+.5)/m-.5)
            if i%3 == 1:
                balcón(f,x,z,p,s,tono,rng,tela)
                continue
            placa(f,x,-.02,z+.53*s,.56*p,.62*s,'Imposta')
            placa(f,x,-.026,z+.53*s,.46*p,.52*s,vidrio(rng))
            shut = rng.choice((0.,0.,.2,.3,.52))*s
            if shut:
                placa(f,x,-.032,z+.79*s-shut/2,.46*p,shut,'Persiana')
            if fine and rng.random() < .14:
                f.box(x+.1*p,-.08*s,z+.13*s,.3*p,.14*s,.17*s,'Blanco')
    for q in (-1,1):                               # the ends, with two lines of windows
        g = f.child(q*w/2,l/2,0.,90.*q)
        for j in range(n):
            for x in (-.24*l,.22*l):
                placa(g,x,-.02,low+(j+.55)*s,.3*s,.46*s,'Imposta')
                placa(g,x,-.026,low+(j+.55)*s,.22*s,.38*s,vidrio(rng))
    if techo == 'teja':
        tejado(f,w,l,top,.2*l,tono,rng.choice(('Teja','Teja vieja')))
    else:
        azotea(f,w,l,top,rng,tono,s/.5)
    return top


# Every block: x, d of the middle of the front, turn, width, depth, storeys, wall, roof, blinds.
casas = [(14.3,-52.6,3.,5.2,2.7,5,'Ladrillo','azotea','Toldo'), (20.3,-52.4,3.,5.6,2.7,4,'Revoco ocre','teja','Naranja'), (14.4,-45.9,3.,5.4,2.7,4,'Revoco blanco','teja','Toldo'), (20.6,-46.2,3.,5.8,2.7,5,'Ladrillo claro','azotea','Toldo'), (26.8,-46.4,3.,5.4,2.7,5,'Ladrillo naranja','teja','Azul'),
         (13.7,-37.3,-5.,5.4,2.7,5,'Ladrillo claro','teja','Toldo'), (19.8,-37.9,-5.,5.6,2.7,5,'Ladrillo','azotea','Toldo naranja'), (26.2,-38.5,-5.,5.6,2.7,4,'Revoco','teja','Toldo'), (13.6,-30.9,-5.,5.2,2.7,4,'Revoco','azotea','Toldo naranja'), (19.6,-31.4,-5.,5.8,2.7,5,'Ladrillo oscuro','teja','Toldo'), (26.,-31.9,-5.,5.4,2.7,5,'Ladrillo claro','azotea','Toldo'),
         (17.4,-25.2,6.,5.4,2.6,4,'Ladrillo naranja','azotea','Toldo'), (23.6,-24.5,6.,5.6,2.6,5,'Revoco blanco','teja','Azul'), (29.8,-23.8,6.,5.4,2.6,5,'Ladrillo','azotea','Toldo'),
         (-16.1,-53.,2.,5.6,2.7,5,'Ladrillo claro','azotea','Toldo'), (-22.4,-52.8,2.,5.4,2.7,4,'Revoco','teja','Toldo'), (-16.,-46.2,2.,5.8,2.7,4,'Ladrillo naranja','teja','Toldo naranja'), (-22.4,-46.4,2.,5.6,2.7,5,'Ladrillo','azotea','Toldo'),
         (-16.3,-36.5,3.,5.8,2.7,5,'Ladrillo','teja','Toldo'), (-22.8,-36.9,3.,5.8,2.7,4,'Revoco ocre','azotea','Azul'), (-29.,-37.3,3.,5.2,2.7,5,'Ladrillo claro','teja','Toldo'), (-17.1,-29.9,-4.,5.6,2.7,4,'Revoco blanco','azotea','Toldo'), (-23.4,-29.5,-4.,5.6,2.7,5,'Ladrillo oscuro','teja','Toldo naranja'), (-29.4,-29.1,-4.,5.,2.7,5,'Ladrillo naranja','azotea','Toldo'),
         (-21.2,-18.4,-3.,5.4,2.6,5,'Ladrillo claro','azotea','Toldo'), (-27.4,-18.2,-3.,5.6,2.6,4,'Revoco','teja','Toldo'), (-21.7,-10.6,2.,5.6,2.6,4,'Ladrillo','teja','Toldo'), (-28.,-10.8,2.,5.6,2.6,5,'Ladrillo naranja','azotea','Azul'),
         (-22.,-2.4,4.,5.8,2.6,5,'Revoco ocre','azotea','Toldo naranja'), (-28.6,-2.8,4.,5.6,2.6,5,'Ladrillo claro','teja','Toldo'), (-21.7,6.2,6.,5.6,2.6,4,'Ladrillo oscuro','teja','Toldo'), (-28.2,5.8,6.,5.6,2.6,5,'Ladrillo','azotea','Toldo'),
         (24.4,-9.4,-4.,5.6,2.6,5,'Ladrillo claro','teja','Toldo'), (30.6,-10.,-4.,5.4,2.6,4,'Revoco ocre','azotea','Toldo'), (25.2,-.6,-6.,5.8,2.6,4,'Revoco blanco','azotea','Azul'), (31.8,-1.2,-6.,5.6,2.6,5,'Ladrillo','teja','Toldo'), (25.8,8.,-7.,5.8,2.6,5,'Ladrillo naranja','azotea','Toldo naranja'), (32.4,7.4,-7.,5.6,2.6,5,'Ladrillo claro','teja','Toldo')]
for x,d,turn,w,l,*_ in casas:
    solar(x,d,0.,l/2,w,l,turn)


def manzanas(rng):
    for i,(x,d,turn,w,l,n,tono,techo,tela) in enumerate(casas):
        if abs(x)-w/2 > lens.reach(d)+.6:
            continue
        bloque(Frame(f'Pisos {i:02d}',x,d,.06,turn),w,l,n,rng,.5,tono,techo,tela,d < -16.)


# --- Gardens, traffic and people on the streets -----------------------------------------------

def corro(rng):
    """Couples in regional dress dance in a ring, with a few musicians and lights over them."""
    x, d, r = pista
    f = Frame('Corro manchego',x,d,.076,0.)
    corona(f,1.32,r-.06,.008,'Losa roja',32)
    corona(f,.5,1.32,.008,'Losa',32)
    corona(f,0.,.5,.008,'Losa clara',20)
    for k in range(8):
        a = 2*pi*k/8+.2
        for s,traje in ((-1,'ella'),(1,'él')):
            u, v = 1.02*cos(a+.2*s), 1.02*sin(a+.2*s)
            persona(f.child(u,v,.014,degrees(a+.2*s)+(180. if s > 0 else 0.)),rng,.37,traje,True)
    for i in range(5):                             # guitars, a lute and a tambourine
        g = f.child(-.8+.4*i,1.5-.12*abs(i-2),.014,rng.uniform(-12.,12.))
        g.box(0.,.02,.07,.16,.15,.14,'Madera')
        sentado(g.child(0.,0.,.14),rng,.34,('él','ella')[i%2])
        g.lump(.03,-.1,.26,.075,.03,.06,'Madera' if i%2 == 0 else 'Queso',n=7)
        g.tube((-.02,-.11,.27),(-.17,-.13,.35),.012,'Tablas',n=3)
    posts = [((r+.12)*cos(pi*(k+.5)/4),(r+.12)*sin(pi*(k+.5)/4)) for k in range(8)]
    for i,(p,q) in enumerate(zip(posts,posts[1:]+posts[:1])):
        f.tube((*p,0.),(*p,1.5),.018,'Blanco',.012,5)
        guirnalda(f,(*p,1.47),(*q,1.47),.15,8,bombillas,r=.034)
        if i < 4:
            guirnalda(f,(*p,1.47),(*posts[i+4],1.47),.2,18,('Bombilla',),r=.032)
    for k in range(26):
        a = -2.9+5.9*k/25+rng.uniform(-.05,.05)
        q = r+rng.uniform(.28,.6)
        if sin(a) < -.75:
            continue
        persona(f.child(q*cos(a),q*sin(a),.02,degrees(a)-90.),rng,.36 if k%4 else .25)
    f.light('Corro',(0.,-.4,1.35),30.,.3,'ffc37a')


def alrededores(rng):
    """What stands round the outer gallery: a paved ring with trees and lamps, the trucks of the showmen and a swinging ship."""
    s = Frame('Recinto • paseo',*centro,0.,giro)
    corona(s,corral[1]+.03,corral[1]+1.4,.081,'Losa',66,radians(-66.),radians(246.))
    t, f = Frame('Troncos',*centro,.08,giro), Frame('Recinto • alrededor',*centro,.084,giro)
    for i in range(25):
        a = -48.+11.5*i
        if 40. < a < 72. or 74. < a < 106.:
            continue
        x, d = 9.42*cos(radians(a)), 9.42*sin(radians(a))
        if -36. < a < 216. and i%4 != 3:
            árbol(t.child(x,d,0.,rng.uniform(0.,360.)),rng.uniform(1.45,1.7),rng.uniform(.46,.54),rng,'Morera',7,fans=12,fine=.78)
        else:
            farol(f.child(x,d,0.,a+90.),1.4,(-1,1),24.)
        b = radians(a+5.7)
        g = f.child(9.5*cos(b),9.5*sin(b),0.,degrees(b)+90.)
        if -40. < a < 40. or a > 140.:
            banco(g)
            if i%2:
                sentado(g.child(.1,0.,.15),rng)
    for _ in range(74):                            # strollers on the ring
        a = radians(rng.uniform(-62.,242.))
        r = rng.uniform(8.75,9.2)
        persona(f.child(r*cos(a),r*sin(a),0.,degrees(a)+rng.choice((0.,180.))+rng.uniform(-25.,25.)),rng,.36 if rng.random() < .8 else .25)
    barco(Frame('Barco pirata',19.3,-12.4,.08,4.),rng)
    g = Frame('Feriantes',0.,0.,.08)
    for i,(x,d,a,kind) in enumerate(((20.3,-7.6,84.,0),(19.,-7.4,86.,1),(20.6,-4.6,80.,1),(19.3,-4.2,84.,0),(18.,-3.6,82.,1),(20.9,-1.4,78.,0),(19.6,-.9,82.,1),(18.3,.2,80.,0),(17.2,-6.9,88.,1),(21.6,4.6,84.,1),(21.8,8.2,86.,0),(8.9,16.,4.,0),(-8.6,14.8,-8.,1),(-7.1,15.6,-6.,0),(12.4,15.,2.,1),(15.,15.2,3.,0),(18.,15.,2.,1))):
        if float(fuera(x,d)) > .5 and float(bordillo(x,d)) > .5:
            (camión if kind == 0 else caravana)(g.child(x,d,0.,a),rng)
    for x,d in ((17.6,-1.4),(22.,-5.6),(21.6,1.6),(17.9,-13.9),(21.9,-13.2),(-6.6,-3.2),(-5.4,-4.8),(-8.2,-1.9),(16.4,1.6),(-4.8,-1.6),(6.3,-13.2)):
        if float(fuera(x,d)) > .6 and hypot(x-centro[0],d-centro[1]) > corral[1]+.5:
            árbol(Frame('Troncos',x,d,.08),rng.uniform(1.7,2.1),rng.uniform(.56,.66),rng,rng.choice(('Plátano','Morera')),9,fans=15,fine=.66)


def camión(f, rng):
    """A showman's truck: a painted box behind a cab, nose to +x."""
    tone, trim = rng.choice((('Rojo','Amarillo'),('Azul','Blanco'),('Amarillo','Rojo'),('Turquesa','Naranja'),('Blanco','Azul')))
    f.box(-.16,0.,.44,1.3,.5,.56,tone)
    for i in range(5):
        for s in (-1,1):
            f.box(-.66+.25*i,s*.253,.46,.1,.012,.4,trim)
    f.box(-.16,0.,.73,1.34,.54,.03,'Blanco')
    f.box(.7,0.,.36,.32,.46,.4,trim)
    f.box(.76,0.,.46,.21,.48,.15,'Vidrio 1')
    for u in (-.6,-.36,.68):
        for s in (-1,1):
            f.tube((u,s*.18,.1),(u,s*.262,.1),.1,'Goma',n=8)


def caravana(f, rng):
    """A white caravan with an awning."""
    f.box(0.,0.,.34,.98,.46,.44,'Blanco')
    f.box(0.,0.,.575,.9,.42,.03,'Gris')
    for s in (-1,1):
        f.box(0.,s*.232,.24,.98,.012,.05,rng.choice(('Azul','Rojo','Verde')))
        for u in (-.28,.24):
            placa(f.child(u,s*.232,0.,0. if s < 0 else 180.),0.,-.008,.42,.24,.15,vidrios[4])
        f.tube((-.05,s*.2,.1),(-.05,s*.246,.1),.09,'Goma',n=8)
    toldo(f,-.02,-.235,.54,.7,.4,.07,rng.choice(('Rojo','Azul','Toldo','Naranja')),5)


def barco(f, rng):
    """The swinging ship, at rest."""
    f.box(0.,0.,.1,2.7,1.2,.2,'Azul')
    for d in (-.42,.42):
        for s in (-1,1):
            f.tube((s*1.15,d,.2),(s*.06,d,2.5),.05,'Amarillo',n=5)
        luces(f,(-1.1,d-.06,.35),(-.1,d-.06,2.4),.17,bombillas)
        luces(f,(1.1,d-.06,.35),(.1,d-.06,2.4),.17,bombillas)
    f.tube((0.,-.5,2.48),(0.,.5,2.48),.07,'Rojo',n=8)
    hull = [(-1.2,1.02),(-1.02,.62),(-.6,.4),(.6,.4),(1.02,.62),(1.26,1.12),(1.,.9),(-1.,.86)]
    f.prism(hull,-.24,.48,'Madera')
    f.prism([(-1.04,.72),(1.08,.76),(1.1,.83),(-1.08,.79)],-.26,.02,'Oro')
    for i in range(6):
        for d in (-.12,.12):
            sentado(f.child(-.75+.3*i,d,.86,90. if i < 3 else -90.),rng,.28)
    for s in (-1,1):
        f.tube((s*.8,0.,.8),(0.,0.,2.45),.022,'Hierro',n=4)
    for i in range(14):
        f.lump(-1.02+2.04*i/13,-.3,.86,.03,.03,.03,bombillas[i%5],n=4,bands=2)

def jardinillos(rng):
    """The park left of the promenade: trees and paths, beds, benches, and a kiosk with parasols."""
    f, t, b = Frame('Jardinillos',0.,0.,.1), Frame('Troncos',0.,0.,.1), Frame('Terrace flowers • jardinillos',0.,0.,.1)
    taken = [(*m,1.5) for m in molinos]+[(estanque[0],estanque[1],3.6),(pista[0],pista[1],pista[2]+.2)]
    def libre(x, d, r, edge=.35):
        return float(verde(x,d)) > edge and all(hypot(x-u,d-v) > r+q for u,v,q in taken)
    tries = n = 0
    while tries < 3400 and n < 92:
        tries += 1
        x, d = rng.uniform(-30.,30.), rng.uniform(-62.,14.)
        if abs(x) > lens.reach(d)+1.4:
            continue
        near = x > -11. and x < 0.
        r = rng.uniform(.6,.84)
        if near and (-49. < d < -37. and x > -8.7 or d > -18.8 and x < -5.4 or -33. < d < -23. and abs(x-pista[0]) < 1.9):
            continue                               # an open view of the mills, the pond, the dance floor and the booths
        if not libre(x,d,r,.42):
            continue
        taken.append((x,d,r*.8))
        kind = rng.random()
        c = t.child(x,d,0.,rng.uniform(0.,360.))
        if kind < .3 and near:
            pino(c,rng.uniform(2.2,2.7),r*1.15,rng)
        elif kind < .4 and near:
            ciprés(c,rng.uniform(1.8,2.3),rng)
        else:
            árbol(c,rng.uniform(1.9,2.4),r,rng,'Morera' if kind > .72 else 'Plátano',11 if near else 8,fans=20 if near else 13,fine=.6 if near else .72)
        n += 1
    for x,d,a,b_,tones in ((-7.9,-48.6,1.2,.5,(0,3)),(-9.6,-46.6,.6,.7,(4,5)),(-3.4,-48.4,1.5,.42,(1,2)),(-9.9,-37.,.6,.8,(6,3)),(-3.4,-33.9,1.,.34,(0,4)),(-4.,-18.6,.7,.34,(0,3)),(-8.2,-18.7,1.5,.36,(4,5)),(-9.2,-52.4,1.3,.5,(1,6)),(-3.2,-51.6,1.4,.5,(5,4)),(-7.8,-50.6,.9,.3,(3,6)),(-10.9,-29.6,.6,.8,(5,3)),(-4.2,-24.,.7,.6,(1,3)),(-9.6,-20.9,1.,.3,(0,1))):
        if float(verde(x,d)) < .2:
            continue
        for i in range(round(26*a)):
            q, k = 2.39996*i, sqrt((i+.5)/round(26*a))
            u, v = x+a*k*cos(q), d+b_*k*sin(q)
            if float(verde(u,v)) > .1 and hypot((u-estanque[0])/estanque[2],(v-estanque[1])/estanque[3]) > 1.3:
                flores(b,u,v,0.,rng,tones[int(k > .72)],1.25)
        taken.append((x,d,a))
    for line,half in sendas:
        for i,p in enumerate(line[5::8]):
            for q in (-1,1):
                x, d = al_lado(p,q*(half+.24))
                if libre(x,d,.1,.05):
                    taken.append((x,d,.55))
                    if (i+(q > 0))%2:
                        g = f.child(x,d,0.,degrees(p[2])+(90. if q > 0 else -90.))
                        banco(g)
                        if rng.random() < .7:
                            sentado(g.child(rng.uniform(-.14,.14),0.,.15),rng)
                    else:
                        farol(f.child(x,d),1.3,(-1,1),24. if i%2 == 0 else 0.)
    for x,d in ((-9.4,-26.4),(-10.4,-27.3),(-10.3,-25.7),(-4.6,-22.8),(-3.8,-21.8)):   # tables under the trees
        if libre(x,d,.3,.1):
            sombrilla(f.child(x,d),('Rojo','Toldo naranja')[int(10*x)%2])
    spots = [(-5.4,-20.6,2),(-9.,-31.,2),(-8.6,-29.2,3),(-9.1,-36.6,2),(-4.9,-17.4,2),(-6.3,-16.2,3),(-4.9,-13.4,2),(-8.4,-16.4,2),(8.3,-14.9,3),(6.7,-11.6,2),(10.4,-15.4,2),(7.3,-13.6,2),(13.4,-15.,2),(15.9,-11.6,2),(-3.4,-46.4,2),(-7.6,-44.6,2),(-9.1,-41.8,3),(-6.2,-49.,2),(-5.6,-53.,2),(-3.,-34.9,2),(-7.4,-33.8,2),(-10.6,-22.8,2),(-3.4,-28.7,2),(-5.4,-46.,2),(-11.,-40.9,2),(-11.2,-16.5,3),(-4.7,-8.9,2),(-5.,-5.9,2),(-6.4,-4.6,3),(-7.4,-3.9,2)]
    gente(spots,rng)
    for x,d,tela in ((-2.6,-49.9,'Rojo'),(-8.8,-50.8,'Azul'),(-10.,-44.,'Amarillo'),(-2.7,-25.8,'Turquesa'),(-10.8,-31.2,'Rojo'),(-4.4,-31.2,'Azul'),(-2.6,-38.3,'Naranja'),(-6.9,-36.2,'Lila')):   # picnics
        if float(verde(x,d)) < .3 or any(hypot(x-u,d-v) < q*.4 for u,v,q in taken):
            continue
        g = f.child(x,d,.008,rng.uniform(-40.,40.))
        g.face([(-.42,-.3,.004),(.42,-.3,.004),(.42,.3,.004),(-.42,.3,.004)],tela)
        g.face([(-.3,-.2,.01),(.3,-.2,.01),(.3,.2,.01),(-.3,.2,.01)],'Blanco')
        g.box(.05,.02,.07,.16,.11,.11,'Mimbre')
        for u,v,a in ((-.4,.05,-70.),(.42,.0,80.),(0.,.34,170.)):
            sentado(g.child(u,v,.03,a),rng,.34 if v < .3 else .27)
    h = Frame('Clipped hedges • paseo',*portal,.1,degrees(sesgo))
    for i in range(330):                           # a low hedge along the promenade
        u = -7.8-.148*i
        x, d = paseo(-ancho-.4,u)
        if float(verde(x,d)) > .1:
            h.lump(-ancho-.4,u,.12,.13,.1,.13,f'Encina {rng.choice((3,3,4,4,5))}',rng,n=6,bands=3)
    corro(rng)
    r = Frame('Terrace flowers • césped',0.,0.,.1)
    for _ in range(420):                           # daisies in the grass
        x, d = rng.uniform(-11.,-1.4), rng.uniform(-58.,-15.)
        if float(verde(x,d)) > .1 and abs(x) < lens.reach(d):
            r.lump(x,d,.02,.03,.03,.022,f'Flor {rng.choice((3,3,4,2))}',n=4,bands=2)


def tráfico(rng):
    f, taken = Frame('Coches'), []
    def calle(line, off, ts, van=.14):
        for t in ts:
            p = line[max(0,min(len(line)-1,round(t*(len(line)-1))))]
            x, d = al_lado(p,off)
            if any(hypot(x-a,d-b) < c for a,b,c in taken) or abs(x) > lens.reach(d)+1.5:
                continue
            taken.append((x,d,1.3))
            coche(f.child(x,d,.02,degrees(p[2])+(180. if off < 0 else 0.)),rng.uniform(.98,1.08),rng.choice(pintura),rng.random() < van,rng.random() < .1)
    p = derecha[round(.3*len(derecha))]
    autobús(f.child(*al_lado(p,.48),.02,degrees(p[2])),2.2,'Rojo')
    taken.append((*al_lado(p,.48),2.1))
    calle(derecha,.48,(.06,.12,.18,.24,.4,.47,.56,.66,.77,.88))
    calle(derecha,-.48,(.08,.15,.21,.28,.34,.44,.52,.62,.72,.84))
    calle(izquierda,.46,(.08,.15,.24,.33,.42,.52,.63,.74,.86))
    calle(izquierda,-.46,(.05,.12,.2,.29,.38,.47,.58,.69,.8,.93))
    for line in (traviesa,lateral,trasera):
        calle(line,.38,(.2,.36,.55,.74))
        calle(line,-.38,(.28,.46,.64,.84))
    for i in range(7):                             # parked beside the fair
        x, d = 11.6+1.2*i, -17.1+.36*i
        if float(bordillo(x,d)) > .5:
            coche(f.child(x,d,.08,104.),1.,rng.choice(pintura),rng.random() < .3)


def autobús(f, l, tono):
    """A town bus, nose to +x."""
    h, w = .36*l, .27*l
    f.box(0.,0.,.2*l+.03,l,w,.27*l,tono)
    f.box(0.,0.,.27*l,.97*l,w+.016,.11*l,'Vidrio 1')
    f.box(0.,0.,h+.02,.98*l,.94*w,.03,'Blanco')
    f.box(-.1*l,0.,h+.06,.3*l,.6*w,.06,'Blanco')
    placa(f.child(l/2,0.,0.,90.),0.,-.01,.25*l,.8*w,.14*l,'Vidrio 2')
    for i in range(6):
        for s in (-1,1):
            f.box(l*(-.4+.16*i),s*(w/2+.012),.27*l,.02,.012,.11*l,tono)
    for u in (-.3,.32):
        for s in (-1,1):
            f.tube((u*l,s*.4*w,.07*l),(u*l,s*.515*w,.07*l),.07*l,'Goma',n=9)
    for s in (-1,1):
        for u,mat in ((.506,'Farol'),(-.506,'Piloto')):
            f.face([(u*l,s*.34*w-.05,.12*l),(u*l,s*.34*w+.05,.12*l),(u*l,s*.34*w+.05,.155*l),(u*l,s*.34*w-.05,.155*l)][::1 if u > 0. else -1],mat)


def farolas(rng):
    """Street lamps. About every other one is a real light."""
    f, t, n = Frame('Farolas'), Frame('Troncos',0.,0.,.06), 0
    for line,half,sides in ((derecha,1.,(1,-1)),(izquierda,.95,(1,-1)),(traviesa,.8,(1,-1)),(lateral,.8,(1,-1)),(trasera,.8,(-1,1))):
        for i,p in enumerate(line[4::8]):
            s = sides[i%2]
            x, d = al_lado(p,s*(half+.24))
            if abs(x) > lens.reach(d)+1. or float(bordillo(x,d)) < .1 or float(fuera(x,d)) < .2:
                continue
            farola(f.child(x,d,.06,degrees(p[2])+90.*s),1.55,(1,),44. if n%3 == 0 else 0.)
            n += 1
        for i,p in enumerate(line[1::4]):          # street trees
            for s in sides:
                x, d = al_lado(p,s*(half+.42))
                v, u = en_paseo(x,d)
                if abs(x) > lens.reach(d)+1.2 or float(bordillo(x,d)) < .3 or float(fuera(x,d)) < .5 or abs(v) < ancho+.5 or d > fondo-.6 or rng.random() < .2:
                    continue
                árbol(t.child(x,d,0.,rng.uniform(0.,360.)),rng.uniform(1.35,1.7),rng.uniform(.44,.54),rng,rng.choice(('Morera','Plátano')),6,fans=11,fine=.8)


def paseantes(rng):
    spots = []
    for line,half in calles:
        for p in line[2::5]:
            for s in (-1,1):
                x, d = al_lado(p,s*(half+rng.uniform(.5,.75)))
                if abs(x) < lens.reach(d)+.5 and float(bordillo(x,d)) > .3 and float(fuera(x,d)) > .2 and rng.random() < .42:
                    spots.append((x,d,rng.choice((1,2,2,3))))
    gente(spots,rng,'Gente • calles')


def banderas(rng):
    """Flags in front of the gate."""
    f = Frame('Mástiles',*portal,.075,degrees(sesgo))
    for i,(v,u,palette,w,vertical) in enumerate(((-3.55,-1.3,('c60b1e','ffc400','ffc400','c60b1e'),.74,False),(-2.95,-1.3,('9b1c31','f7f3ea'),.74,True),(3.35,-1.3,('7a1f3a','7a1f3a'),.74,False),(3.95,-1.3,('c60b1e','ffc400','ffc400','c60b1e'),.74,False))):
        f.tube((v,u,0.),(v,u,3.7),.026,'Blanco',.015,6)
        f.lump(v,u,3.73,.04,.04,.04,'Oro',n=6)
        x, d = paseo(v,u)
        tricolour('Bandera • puerta',x+.02,d,3.68,w,palette,.1*i,vertical=vertical)


# --- The town and the plain ------------------------------------------------------------------

def frontera(x):
    """Where the town begins behind the fair."""
    return 17.4 if abs(x-rueda[0]) > 2.6 else 18.4


def ciudad():
    """The last streets of the town: flats at both sides, low houses and trees behind the rings, so that the plain shows."""
    t = town
    t.avenue([(-15.6,17.),(-15.9,24.),(-16.8,31.),(-18.2,39.)],1.9)
    def barrio(x, d):
        r, u = t.rng.random(), x*lens.scale(d)
        if abs(u+.5) < 8.6:                        # keep the middle low
            return 'villas' if r < .5 else 'park' if r < .7 else 'old'
        if d > 32.:
            return 'villas' if r < .46 else 'park' if r < .66 else 'industry' if r < .8 else 'quarter'
        return 'quarter' if r < .46 else 'estate' if r < .66 else 'villas' if r < .84 else 'park'
    t.fill(barrio,walls=('c9754a','e6dcc8','d9b48c','f0e8da','cf8a5e','e0b678','f4eee2'),roofs=('b5653f','a3573a','c27c55','c8bca8'),roof=('hip','flat','hip','gable'),old=('gable','gabled','hip'),
           rise=.17,floors=(2,2,3,3),slabs=(4,5,6),trees=('4d6638','6b8245','3c5736','7f8f4d'),paving='c2ad90',crops=('d8b66a','e2c67c','b98a5a'),lit=.36,lamps=5,leafy=.8,pines=.3,apron=.5,
           where=lambda x,d: d > frontera(x),fit=True)
    t.stats()


def molino_lejano(h):
    """A white tower mill far away."""
    b = city_parts()
    lathe(b,0.,0.,[(0.,.24*h),(.52*h,.18*h)],'f6f1e6',10)
    lathe(b,0.,0.,[(.52*h,.21*h),(.72*h,.02*h)],'4a3a34',10)
    for k in range(4):
        a = .5+pi*k/2
        b.tube((0.,-.24*h,.6*h),(.46*h*cos(a),-.24*h,.6*h+.46*h*sin(a)),.012*h,'5a4438',n=3)
        c, s = cos(a), sin(a)
        b.face([(.1*h*c-.0*h*s,-.25*h,.6*h+.1*h*s),(.44*h*c,-.25*h,.6*h+.44*h*s),(.44*h*c-.1*h*s,-.25*h,.6*h+.44*h*s+.1*h*c),(.1*h*c-.1*h*s,-.25*h,.6*h+.1*h*s+.1*h*c)],'e9e0d0')
    return b


def tren_lejano(l, h):
    """A white high-speed train with a violet band."""
    b, n = city_parts(), 9
    for i in range(n):
        x, w = l*((i+.5)/n-.5), l/n*.97
        b.block(x,0.,.62*h,w,.5*h,.8*h,'f4f3ee')
        b.block(x,-.02*h,.42*h,w*1.002,.5*h,.13*h,'7a3f8c')
        for j in range(4):
            b.block(x+w*(.24*j-.36),-.03*h,.74*h,.18*w,.5*h,.2*h,'honey')
    for s in (-1,1):
        b.add([(s*l/2,-.25*h,.22*h),(s*l/2,.25*h,.22*h),(s*l/2,.25*h,1.02*h),(s*l/2,-.25*h,1.02*h),(s*(l/2+.9*h),0.,.34*h)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'f4f3ee')
    return b


def cortijo(h):
    """A white farmhouse of La Mancha: two wings, a gate and a pigeon tower."""
    b = city_parts()
    def ala(x, y, w, l, e):
        b.block(x,y,e/2,w,l,e,'f6f1e6')
        b.add([(x-.53*w,y-.56*l,e),(x+.53*w,y-.56*l,e),(x+.53*w,y+.56*l,e),(x-.53*w,y+.56*l,e),(x-.5*w,y,e+.32*l),(x+.5*w,y,e+.32*l)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],'redtile')
    ala(0.,.5*h,2.4*h,.7*h,.62*h)
    ala(-1.5*h,-.1*h,.9*h,.6*h,.46*h)
    ala(1.4*h,-.2*h,.8*h,.56*h,.42*h)
    b.block(.7*h,.55*h,.6*h,.42*h,.42*h,1.2*h,'f6f1e6')
    b.add([(.45*h,.3*h,1.2*h),(.95*h,.3*h,1.2*h),(.95*h,.8*h,1.2*h),(.45*h,.8*h,1.2*h),(.7*h,.55*h,1.44*h)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'redtile')
    b.block(0.,.12*h,.22*h,.3*h,.06*h,.42*h,'4f78b4')
    for x in (-.8,-.45,.4):
        b.block(x*h,.12*h,.36*h,.14*h,.05*h,.17*h,'honey')
    return b


def horizonte_manchego():
    """The plain of La Mancha: vineyards in rows, stubble, saffron and the green circles of the pivots, white farms, a train,
    mills on a low rise, wind turbines, and the Sierra de Alcaraz far on the left."""
    near = 37.
    land = bd.plain('Llanos de Albacete',9,near=near,far=150.,level=town.base(near)-.03,top=horizonte+.0005,turn=.2,shrink=.42,cell=(12.,7.),haze=(.14,.36),fill=False,woods=0.,villages=0.)
    land.fill(kinds=lambda x,d: 'field',paving='b79a6a',lamps=0,leafy=.05,glow=.06,crops=('f0cd72','e4ba58','f4d98a','ecc564','c9703f','bb5f38','98a24a','8a55b0'))
    r = Random(77)
    b = city_parts()
    for u0,d0,w,rows,turn in ((-13.,41.,7.,6,.2),(-4.6,41.,5.6,6,.12),(3.4,41.,5.4,6,.16),(10.6,42.,6.,6,.1),(18.,41.,7.,6,.18),(-21.,42.,7.,6,.14),(-9.,60.,6.4,5,.16),(12.8,62.,7.,5,.12),(22.,58.,7.,5,.14),(-17.4,63.,7.,5,.1),(5.2,66.,6.,4,.1)):
        x0 = u0/lens.scale(d0,land.base(d0))       # vines, in lines that run away from us
        for i in range(round(w/.56)):
            for j in range(rows):
                u, v = .56*i-.5*w, 1.9*j
                x, d = x0+u*cos(turn)-v*sin(turn)+r.gauss(0.,.03), d0+u*sin(turn)+v*cos(turn)+r.gauss(0.,.08)
                s, z = .15*r.uniform(.85,1.15), land.base(d)
                lathe(b,x,d,[(z-.02,.7*s),(z+.6*s,s),(z+1.2*s,.3*s)],r.choice(('5f7f3a','6f8f42','4f6f34','86a04c')),5,r.random())
    bd.put(b,'Viñas',0.,0.,0.,haze=.14,paint=True)
    b = city_parts()
    for u0,d0,q,tone in ((-2.2,51.,4.8,'6f9a48'),(-14.6,56.,5.4,'86aa52'),(12.2,52.,5.,'7aa24c'),(22.,60.,6.,'6f9a48'),(-9.4,84.,8.,'86aa52'),(9.4,92.,9.,'7aa24c')):   # irrigation circles with their long arms
        x0, n = u0/lens.scale(d0,land.base(d0)), 14
        cut = [d0+q*sin(pi*(k/n-.5)) for k in range(n+1)]
        for p,e in zip(cut,cut[1:]):
            m, o = (sqrt(max(0.,q*q-(t-d0)**2)) for t in (p,e))
            b.face([(x0-m,p,land.base(p)+.07),(x0+m,p,land.base(p)+.07),(x0+o,e,land.base(e)+.07),(x0-o,e,land.base(e)+.07)][:4] if m > .01 and o > .01 else [(x0-m,p,land.base(p)+.07),(x0+m,p,land.base(p)+.07),(x0,e,land.base(e)+.07)] if m > .01 else [(x0,p,land.base(p)+.07),(x0+o,e,land.base(e)+.07),(x0-o,e,land.base(e)+.07)],tone)
        z = land.base(d0)+.07
        b.tube((x0-.96*q,d0,z+.4),(x0+.1*q,d0,z+.4),.022,'c9cdc6',n=3)
        for i in range(7):
            x = x0-.96*q+1.06*q*i/6
            b.tube((x,d0,z),(x,d0,z+.4),.02,'c9cdc6',n=3)
    bd.put(b,'Pivotes',0.,0.,0.,haze=.2,paint=True)
    for i,(u,d,h) in enumerate(((-6.4,52.,.46),(2.6,56.,.42),(8.9,51.,.46),(-15.6,54.,.48),(15.4,53.,.46),(-1.6,100.,.4),(12.,104.,.4),(-9.6,108.,.4))):
        k = 1./lens.scale(d,land.base(d))
        bd.put(cortijo(h*k),f'Cortijo {i}',u*k,d,land.base(d),.1-.05*i,haze=.14+.002*(d-50.),flood=.2,paint=True)
        g = city_parts()
        for _ in range(7):
            x, s = r.choice((-1,1))*r.uniform(1.5,2.6)*h*k, r.uniform(.24,.42)*h*k
            lathe(g,x,r.uniform(-.3,.6)*h*k,[(0.,.3*s),(.9*s,s),(1.9*s,.8*s),(2.5*s,.1*s)],r.choice(('4f6f3c','5f7f44','3f5f38')),6,r.random())
        bd.put(g,f'Cortijo {i} • árboles',u*k,d,land.base(d)-.02,.0,haze=.14+.002*(d-50.),paint=True)
    d = 74.
    k = 1./lens.scale(d,land.base(d))
    bd.put(tren_lejano(6.4*k,.3*k),'Tren',-2.2*k,d,land.base(d)+.14,.03,haze=.14,paint=True)
    bd.put(_talud(66.*k),'Vía',0.,d+.5,land.base(d)-.02,.03,haze=.18,paint=True)
    pie = horizonte
    loma = bd.hills('Loma de los molinos',[(-31.,.1),(-14.,.12),(-6.,.12),(-2.6,.16),(-.4,.32),(1.4,.42),(3.2,.36),(5.,.2),(9.,.14),(16.,.22),(24.,.3),(31.,.24)],118.,pie+.0004,haze=.26,woods=('b99a62','9a9558'),canopy=.03,seed=6,detail=.6)
    for i,u in enumerate((-.7,.3,1.3,2.3,3.2)):
        x, e, z = loma.crest(u)
        bd.put(molino_lejano(.56*(1.+.06*(i%2))/lens.scale(118.,-5.)),f'Molino {i}',x,e-.2,z-.03,.2+.1*i,haze=.12,flood=.5,paint=True)
    for i,(u,h,a) in enumerate(((-8.6,1.2,.3),(-7.3,1.1,1.1),(-6.1,1.16,.8),(9.9,1.3,.2),(11.4,1.44,1.),(12.9,1.3,.6),(14.6,1.4,1.3),(16.2,1.3,.1),(18.4,1.4,.8),(20.4,1.3,.5))):
        x, e, z = loma.crest(u)
        bd.put(bd.turbine(h/lens.scale(120.,-5.),angle=a),f'Aerogenerador {i}',x,e+1.,z-.05,.15,haze=.26,paint=True)
    bd.mountains('Sierra de Alcaraz',[(-31.,2.05),(-27.6,2.35),(-24.6,2.1),(-21.6,2.5),(-18.8,2.2),(-16.2,2.32),(-13.6,1.9),(-11.6,1.72),(-9.2,1.3),(-7.2,.98),(-5.,.58),(-2.6,.3),(0.,.16),(8.,.12),(31.,.16)],
                 190.,pie-.0006,haze=.44,sky=.12,rugged=.7,rock=('8f93a8','6d7290'),cover=('6a7a92','7c88a0'),treeline=.6,mist=.22,seed=15,detail=.8)


def _talud(l):
    b = city_parts()
    b.block(0.,0.,.03,l,.5,.16,'b3a184')
    return b


# ---------------------------------------------------------------------------------------------

rng = Random(1783)
group('09  •  Puerta de Hierros')
puerta()
banderas(rng)
group('10  •  Recinto Ferial')
feria_interior(rng)
templete(rng)
patios(rng)
group('11  •  Suelo')
suelo()
marcas()
paseo_suelo()
group('12  •  Paseo de la Feria')
paseo_de_la_feria(rng)
group('13  •  Molino y Jardinillos')
molinos_de_la_feria(rng)
jardinillos(rng)
group('14  •  Plaza de toros')
plaza_de_toros(rng)
group('15  •  Atracciones')
atracciones(rng)
alrededores(rng)
group('16  •  Pisos y calles')
manzanas(rng)
tráfico(rng)
farolas(rng)
paseantes(rng)
group('17  •  Albacete')
ciudad()
group('18  •  La Mancha')
bd.air(day='c9d8ea')
horizonte_manchego()
finish()

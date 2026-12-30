"""Castellón de la Plana. El Fadrí on Plaza Mayor, from above the orange groves, looking north-east (bearing 38 degrees).

The plan is drawn in steps of 5.5 m east and north of the tower (`plano`) and turned by the bearing, so the streets run diagonally.
The co-cathedral shows its west front and its south side. From here the town hall would turn its back: it stands on the north side
of the square instead of the west side, a quarter turn from its true place, and shows its arcade. Ribalta park, the bullring and
the groves really begin some streets farther west, the harbour of the Grau lies 70 degrees to the right, outside the true frame,
and the coast begins six degrees farther to the right. Bartolo with its masts (28 degrees), Castell Vell and the white hermitage
in front of it (27), the needles of Santa Àgueda (31) and the Lledó basilica (42) keep their order. The compass sides of the
square, the elevations in detail and the colours of the trolleybus are drawn from memory.
"""
from math import asin, atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_paving
from civic import tricolour
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments

pitch, target = 15., 2.
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
rumbo = 38.                                             # the bearing of the view, and so the turn of the street grid
cb, sb = cos(radians(rumbo)), sin(radians(rumbo))
torre_d = -5.                                           # the tower stands this far in front of the middle of the picture


def plano(e, n):
    """A place on the city plan, in steps of 5.5 m east and north of the tower."""
    return e*cb-n*sb, e*sb+n*cb+torre_d


def brujula(x, d):
    """The same, the other way round."""
    d -= torre_d
    return x*cb+d*sb, d*cb-x*sb


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Piedra del Fadrí','e6d5b3','c7ae83'), ('Piedra clara','f3e8d0','dac8a6'), ('Piedra de la concatedral','ecdcbb','cfb98f'), ('Piedra gastada','cdb78f','a68c63'),
        ('Losa','bfae98','9d8b74'), ('Losa clara','d6c8b2','b7a68c'), ('Losa roja','bd8469','9a6450'), ('Losa gris','a9a5a0','86827d'), ('Acera','c5bbac','a69b8b'), ('Asfalto','6f6e73','525056'),
        ('Plataforma','a5614d','84483a'), ('Tierra roja','a8603c','834529'), ('Tierra','c08d60','9b6c46'), ('Camino','d3ad7e','b18a5e'), ('Hormigón','c8c2b7','9d968c'),
        ('Baldosín','bb6b4d','904b35'), ('Baldosín claro','cf9f7c','a77854'), ('Terrazo','d2c7b4','aca08c'), ('Tela asfáltica','938f8a','716d68'),
        ('Cal','f8f3e8','ded5c3'), ('Césped','7f9d4e','5a7a39'), ('Hierba','b59f6c','967f50'), ('Corteza','7c644e','51402f'), ('Madera','9a6b47','6b4630'), ('Tablas','ba9d76','8d7251'), ('Ladrillo','b8694a','8d4a33'),
        ('Ladrillo claro','cf8f69','a96b49'), ('Arena','e0b878','c0955a'), ('Zinc tejado','aab7bc','88969d')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Blanco','fbf8ef'), ('Rojo','c8382d'), ('Azul','2766a5'), ('Azul claro','74aecb'), ('Azul marino','22365c'), ('Verde','2f7a58'), ('Verde botella','2d5546'), ('Amarillo','f0bb3f'),
        ('Naranja','e97832'), ('Negro','26272c'), ('Piel','d99c72'), ('Piel morena','a06a48'), ('Pelo','382921'), ('Goma','2b2b30'), ('Rosa fuerte','dc7290'), ('Lila','9f90c2'),
        ('Turquesa','42afab'), ('Puerta','6a4631'), ('Persiana verde','4f7a5d'), ('Persiana parda','7d5842'), ('Moldura','f3e8d0'), ('Sombra','413833'), ('Barro','bf7a57'), ('Fuelle','3a3d44'),
        ('Fruta','ee7d1c'), ('Limón','f2c53d'), ('Tomate','cf3a2a'), ('Azul tranvía','1f5fae')):
    surface(name,tone,.55)
surface('Zinc','a4b0b7',.46,.2,('78868f',(2.4,2.4,1.2),.006))
surface('Zinc claro','c3ccd0',.42,.2)
surface('Hierro','2c3033',.42,.4)
surface('Inox','c8ced0',.25,.7)
surface('Bronce','6b5b3c',.42,.5)
surface('Dorado','d9a441',.3,.7)
surface('Cristal','2f4553',.2,.3)
surface('Acequia','4f7f88',.16,.2,('355d68',(1.2,1.2,1.),.01))
surface('Farol','ffd693',.32,glow=6.)
surface('Bombilla','ffe7b2',.32,glow=7.)
surface('Esfera','fff3d6',.4,glow=1.5)
surface('Luz roja','ff3a2c',.32,glow=6.)
surface('Luz verde','35e596',.32,glow=6.)
# The gaiatas are built of coloured light: a few saturated panes in white and golden ribs.
for name,tone,glow in (('ámbar','ff9d14',1.25), ('rubí','f4122e',1.3), ('esmeralda','0fb560',1.05), ('zafiro','1f55f5',1.5), ('violeta','8d2cf0',1.4), ('turquesa','0fb9cf',1.1), ('rosa','f23a98',1.25), ('blanca','fff0cf',2.6)):
    bs = surface('Gaiata '+name,tone,.3).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tone)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.55,'day':.34,'evening':.86,'dusk':.7,'night':.5}[phase]*glow,frame)
city_bond(material('Piedra del Fadrí'),True)
city_bond(material('Piedra de la concatedral'),True)
city_bond(material('Ladrillo'))
city_bond(material('Ladrillo claro'))
city_paving(material('Losa'),.62,.42,radians(rumbo))
city_paving(material('Losa clara'),.56,.56,radians(rumbo))
city_paving(material('Acera'),.34,.34,radians(rumbo))
city_pantiles('Azulejo','2f6fb8','1d4783',rib=.1,course=.055)


def enlucido(name, tone, shade, bajo, gasto):
    """Painted plaster that has come off in patches."""
    mat = surface(name,tone,.84,texture=(shade,(1.6,1.8,2.9),.01))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    noise, band, mix = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeMixRGB')
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1.3, 6.
    link(add('ShaderNodeNewGeometry').outputs['Position'],noise.inputs['Vector'])
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = .7-gasto, .725-gasto
    link(noise.outputs['Fac'],band.inputs[0])
    link(band.outputs[0],mix.inputs[0])
    bs = tree.nodes['Principled BSDF']
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = color(bajo)
    link(mix.outputs[0],bs.inputs['Base Color'])

tonos = []
for name,tone,shade,bajo,gasto in (
        ('Blanco roto','f6f0e2','dacfb8','cbb68f',.05), ('Vainilla','f2e3b6','d0bb8b','c9b48d',.07), ('Crema','eed9b0','caae7f','bd9f73',.08), ('Ocre','e2b26a','b98645','cdb58a',.09), ('Salmón','e8b090','c08464','cdb593',.08),
        ('Rosa','e8bcac','c0907f','c7ac87',.08), ('Verde agua','c5d6bf','99ae92','cbb893',.08), ('Celeste','bdd3de','8fabb9','cdbb99',.08), ('Teja','c8755a','9c5140','d0b48a',.09), ('Gris perla','d8d6ce','aeaca4','b9a585',.06)):
    tonos.append('Fachada '+name)
    enlucido(tonos[-1],tone,shade,bajo,gasto)
tejas = [city_pantiles('Teja '+name,tone,shade) for name,tone,shade in
         (('común','c2714a','8d4a32'), ('vieja','ad6b4a','794730'), ('clara','cd8559','9d5c3b'), ('parda','9e6c50','714837'))]

ventanas = []
for i,(base,shade,tint,gain) in enumerate((
        ('56758c','33465a','986549',.02), ('647581','353a48','c78747',.05), ('4a6174','2b3142','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.7), ('5a4d45','2c2428','ef8b35',1.3), ('676260','2d2b34','ffd291',2.2))):
    ventanas.append('Ventana %d'%i)
    bs = surface(ventanas[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',
            {'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Naranjo',('14301e','1c4025','24512c','2f6334','3f7a3c','5a9147','83ad58')),
        ('Pino',('223d2b','2d4c30','3d5e3a','517244','698a4b','8a9f55','a8b468')),
        ('Ficus',('1f3a26','2b4c2c','3b6034','50783c','6b9147','8aa956','a9bf6a')),
        ('Olivo',('55654c','667658','798968','8d9c7a','a2ae8e','b8c2a4','ccd3ba')),
        ('Ciprés',('1c3426','27432c','335335','42643c','557645','6d8a50','88a05f')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c22f6a','d9488a','ea7fb0','f1efe4')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def cristal(rng, calido=False):
    return ventanas[rng.choice((2,3,3,4,4,5) if calido else (0,0,0,1,1,2,2,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def mundo(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


def corta(loop, u, v, c):
    """The part of a convex outline with x*u + d*v below c."""
    out = []
    for a,b in zip(loop,loop[1:]+loop[:1]):
        p, q = a[0]*u+a[1]*v-c, b[0]*u+b[1]*v-c
        if p <= 0:
            out.append(a)
        if p*q < 0:
            t = p/(p-q)
            out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
    return out


def lados(loop):
    """Every side of a counterclockwise outline as (u, v, c). A point lies u*x+v*d-c metres inside it."""
    out = []
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        n = hypot(c-a,e-b)
        out.append(((b-e)/n,(c-a)/n,((b-e)*a+(c-a)*b)/n))
    return out


def encoge(loop, t):
    """Move every side of a convex outline inwards."""
    out = loop
    for u,v,c in lados(loop):
        out = corta(out,-u,-v,-c-t) if out else out
    return out


def area(loop):
    return .5*sum(a*e-c*b for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))


def centro(loop):
    return sum(p[0] for p in loop)/len(loop), sum(p[1] for p in loop)/len(loop)


def dentro(loop, x, d, margen=0.):
    return all(u*x+v*d-c >= margen for u,v,c in lados(loop))


def flaco(loop, least=.5):
    """Whether a plot is too thin for a house."""
    return 4*pi*area(loop) < least*sum(hypot(p[0]-q[0],p[1]-q[1]) for p,q in zip(loop,loop[1:]+loop[:1]))**2


def limpia(loop, least=.04):
    """Drop the short sides that clipping leaves behind."""
    out = list(loop)
    while len(out) > 2:
        n, i = min((hypot(q[0]-p[0],q[1]-p[1]),i) for i,(p,q) in enumerate(zip(out,out[1:]+out[:1])))
        if n > least:
            return out
        del out[i]
    return []


def parte(loop, rng, hueco, sesgo=.06):
    """Cut a block across its longer side and leave a lane between the parts."""
    a, b = max(zip(loop,loop[1:]+loop[:1]), key=lambda e: hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]))
    way = atan2(b[1]-a[1],b[0]-a[0])
    def span(t):
        s = [x*cos(t)+d*sin(t) for x,d in loop]
        return max(s)-min(s)
    if span(way+pi/2) > span(way):
        way += pi/2
    size = span(way)
    way += rng.gauss(0.,sesgo)
    u, v = cos(way), sin(way)
    x, d = centro(loop)
    c = x*u+d*v+rng.uniform(-.13,.13)*size
    return corta(loop,u,v,c-hueco/2), corta(loop,-u,-v,-c-hueco/2)


def solares(loop, rng, plot=6., callejones=True):
    """Divide a quarter into blocks along narrow lanes and each block into houses."""
    if len(loop) < 3:
        return []
    size = area(loop)
    if size < plot*rng.uniform(.72,1.5):
        return [loop]
    hueco = 0. if not callejones else rng.uniform(1.,1.35) if size > 110 else rng.uniform(.75,1.) if size > 44 else 0.
    return [house for part in parte(loop,rng,hueco) for house in solares(part,rng,plot,callejones)]


def curva(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(points[-1])
    return reparte(fine,step)


def reparte(fine, step):
    """Even samples of a polyline, as (x, d, heading)."""
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/max(1e-9,n)
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1][:2],out[-1][2])]


def junto(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def interpola(line, x):
    for (a,p),(b,q) in zip(line,line[1:]):
        if x <= b:
            return p+(q-p)*(x-a)/(b-a)
    return line[-1][1]

def terreno(x, d):
    """The Plana lives up to its name."""
    return 0.


# --- Masonry ---------------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisma(f, loop, z0, z1, mat, top=None):
    """Upright walls over a counterclockwise outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def torno(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)

def linea(w, h, rise, n=8, punta=False):
    """The outline of an arched opening from the left sill over the top to the right one. It springs at h."""
    if punta:
        a = w*.5
        r = (a*a+rise*rise)/(2.*a)
        stop = asin(min(1.,rise/r)) if rise <= r else pi-asin(rise/r)
        half = [(r-a-r*cos(stop*i/n),h+r*sin(stop*i/n)) for i in range(n+1)]
        arc = half+[(-x,z) for x,z in reversed(half[:-1])]
    else:
        arc = [(-w*.5*cos(pi*i/n),h+rise*sin(pi*i/n)) for i in range(n+1)]
    return [(-w*.5,0.)]+arc+[(w*.5,0.)]


def arco(f, w, h, rise, frame, mat, glass=None, n=8, depth=.94, punta=False):
    """An arched opening with a moulded reveal, springing at h. The sill is at zero."""
    line = linea(w,h,rise,n,punta)
    if glass:
        f.face([(x,-.011,z) for x,z in reversed(line)],glass)
    if frame:
        points, faces = [], []
        for i,(x,z) in enumerate(line):
            a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
            u, v = b[0]-a[0], b[1]-a[1]
            s = frame/max(1e-5,hypot(u,v))
            points += [(x-v*s*e,-.004-frame*k,z+u*s*e) for e,k in ((0.,0.),(0.,depth),(1.,depth*.66),(1.,0.))]
            if i:
                k = 4*(i-1)
                faces += [(k+j,k+j+1,k+j+5,k+j+4) for j in range(3)]
        f.shape(points,faces,mat)


def dintel(f, width, head, rise, thickness, mat, top, n=9, punta=False):
    """Solid stone above a passable opening, including the curved soffit. top is a height or a function of x."""
    high = top if callable(top) else lambda x: top
    points, faces = [], []
    for i,(x,z) in enumerate(linea(width,head,rise,n,punta)[1:-1]):
        points += [(x,0.,z),(x,0.,high(x)),(x,thickness,high(x)),(x,thickness,z)]
        if i:
            faces += [(4*i-4+j,4*i+j,4*i+(j+1)%4,4*i-4+(j+1)%4) for j in range(4)]
    f.shape(points,faces,mat)


def roseton(f, r, mat, glass, petalos=8, fuera=.06):
    """A round window with a moulded rim, a hub and spokes that keep clear of the quarter lines of the glass."""
    ring = [(cos(2*pi*(i+.5)/24),sin(2*pi*(i+.5)/24)) for i in range(24)]
    f.face([(r*x,-.012,r*z) for x,z in ring],glass)
    for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
        f.face([(r*a,-fuera,r*b),(r*c,-fuera,r*e),(1.2*r*c,-fuera*.8,1.2*r*e),(1.2*r*a,-fuera*.8,1.2*r*b)][::-1],mat)
        f.face([(r*a,-.004,r*b),(r*c,-.004,r*e),(r*c,-fuera,r*e),(r*a,-fuera,r*b)],mat)
        f.face([(1.2*r*a,-fuera*.8,1.2*r*b),(1.2*r*c,-fuera*.8,1.2*r*e),(1.2*r*c,-.0,1.2*r*e),(1.2*r*a,-.0,1.2*r*b)],mat)
    for i in range(petalos):
        a = 2*pi*(i+.31)/petalos
        f.beam((.2*r*cos(a),-.028,.2*r*sin(a)),(r*cos(a),-.028,r*sin(a)),.075*r,.03,mat)
    f.lump(0.,-.028,0.,.24*r,.03,.24*r,mat,n=8)


def anillo(f, r0, r1, z, mat, n=20):
    """A flat ring of paving, or a disc if r0 is zero."""
    ring = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    if not r0:
        f.face([(r1*u,r1*v,z) for u,v in ring],mat)
        return
    for (a,b),(c,e) in zip(ring,ring[1:]+ring[:1]):
        f.face([(r0*a,r0*b,z),(r1*a,r1*b,z),(r1*c,r1*e,z),(r0*c,r0*e,z)],mat)


def tejado(f, loop, z, slope, hastiales=(), mat=None, vuelo=.1):
    """A tiled roof. Every side rises inwards at the same pitch, except the ones listed as gables."""
    mat = mat or tejas[0]
    lines = lados(loop)
    rising = [i for i in range(len(loop)) if i not in hastiales]
    wide = [(-1e3,-1e3),(1e3,-1e3),(1e3,1e3),(-1e3,1e3)]
    for i,(u,v,c) in enumerate(lines):
        wide = corta(wide,-u,-v,(vuelo if i in rising else .05)-c)
    for i in rising:
        u, v, c = lines[i]
        part = wide
        for j in rising:
            if j != i:
                p, q, r = lines[j]
                part = corta(part,u-p,v-q,c-r)
        part = limpia(part,.02)
        if len(part) < 3:
            continue
        top = [(x,d,z+slope*(u*x+v*d-c)) for x,d in part]
        f.face(top,mat)
        for (a,b),(p,q) in zip(zip(part,part[1:]+part[:1]),zip(top,top[1:]+top[:1])):
            x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
            t = u*x+v*d-c
            if any(j > i and abs(p1*x+q1*d-r1-t) < 1e-4 and abs(p1*a[0]+q1*a[1]-r1-u*a[0]-v*a[1]+c) < 1e-4 for j,(p1,q1,r1) in enumerate(lines) if j in rising):
                f.tube((p[0],p[1],p[2]+.012),(q[0],q[1],q[2]+.012),.036,mat,n=5)
            elif abs(t+vuelo) < 1e-3:
                # The eaves: a thin edge of tiles in shadow.
                f.face([(p[0],p[1],p[2]-.045),(q[0],q[1],q[2]-.045),q,p],'Barro')


def hastial(lines, rising, a, b):
    """Breaks in the roof line above an upright side, as (x, d, height at unit pitch)."""
    ends = [[u*p[0]+v*p[1]-c for p in (a,b)] for u,v,c in (lines[i] for i in rising)]
    out = []
    for i,(p,q) in enumerate(ends):
        for r,s in ends[i+1:]:
            k = (q-p)-(s-r)
            t = (r-p)/k if abs(k) > 1e-6 else -1.
            if .02 < t < .98 and all(e+(g-e)*t > p+(q-p)*t-1e-6 for e,g in ends):
                out.append((t,p+(q-p)*t))
    return [(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,h) for t,h in sorted(out)]


# --- What hides what -------------------------------------------------------------------------

grid, oeste, sur = .2, -42., -92.
alturas = np.full((430,700),-9.)


def marca(loop, h):
    """Remember how tall the town is here, so nothing is drawn behind it."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(429,int((v-oeste)/grid))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(699,int((v-sur)/grid))) for v in (min(ds),max(ds))]
    x = oeste+grid*(np.arange(i0,i1+1)+.5)[:,None]
    d = sur+grid*(np.arange(j0,j1+1)+.5)[None,:]
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for u,v,c in lados(loop):
        mask &= u*x+v*d-c >= 0.
    part = alturas[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def altura(x, d):
    i, j = int((x-oeste)/grid), int((d-sur)/grid)
    return alturas[i,j] if 0 <= i < 430 and 0 <= j < 700 else -9.


def visto(x, d, z, holgura=.3):
    """Whether the camera sees a point over the houses in front of it."""
    u, v = lens.x-x, lens.d-d
    n = hypot(u,v)
    rise = (lens.z-z)/n
    return all(z+rise*s+holgura > altura(x+u/n*s,d+v/n*s) for s in (.3,.6,.9,1.3,1.8,2.4,3.2,4.2,5.5,7.,9.))


def en_cuadro(x, d, z=1., margen=1.6, bajo=1.07):
    """Inside the full frame, with room for the camera to move."""
    u, top = lens.see(x,d,z)
    return abs(u) < 22.6+margen and top < bajo


def de_frente(a, b):
    """How squarely a wall looks at the camera."""
    x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    u, v = lens.x-x, lens.d-d
    return ((b[1]-a[1])*u-(b[0]-a[0])*v)/max(1e-6,hypot(b[0]-a[0],b[1]-a[1])*hypot(u,v))


def pared(f, a, b, z=0.):
    """A frame on a side of an outline, and its length."""
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])


# --- Street life -----------------------------------------------------------------------------

def farola(f, h=1., globos=2, luz=True, watts=4.):
    torno(f,[(0.,.085*h),(.05*h,.085*h),(.08*h,.05*h),(.24*h,.022*h),(.8*h,.016*h)],'Hierro',6)
    spread = .15*h if globos == 2 else 0.
    for s in ((-1,1) if globos == 2 else (0,)):
        if s:
            f.line([(0.,0.,.7*h),(s*.1*h,0.,.72*h),(s*spread,0.,.82*h)],.012*h,'Hierro',n=4)
        f.tube((s*spread,0.,.8*h),(s*spread,0.,.85*h),.02*h,'Hierro',.045*h,n=6)
        f.lump(s*spread,0.,.92*h,.066*h,.066*h,.075*h,'Farol',n=7)
    if luz:
        f.light('Farola',(0.,-.02,.8*h),watts*h*h,.12*h,'ffc27c')


def persona(f, rng, h=.33):
    h *= rng.uniform(.88,1.1)
    ropa = rng.choice(('Blanco','Blanco','Azul','Rojo','Amarillo','Azul claro','Verde','Rosa fuerte','Lila','Azul marino','Naranja','Turquesa'))
    legs, skin = rng.choice(('Azul marino','Azul marino','Cal','Puerta','Zinc')), rng.choice(('Piel','Piel','Piel','Piel morena'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,ropa,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Pelo','Pelo','Madera','Arena','Blanco')),.045*h,n=6)


def gente(name, spots, rng, h=.33):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.19
            persona(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


pinturas = ('Blanco','Blanco','Blanco','Zinc','Rojo','Azul','Azul marino','Zinc claro','Amarillo','Zinc claro')


def coche(f, l, paint, furgon=False):
    """A small car or van, nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,paint)
    top = .42*k if furgon else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if furgon else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],paint if furgon and i != 1 else 'Cristal')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,paint)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Goma',n=8)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Bombilla')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Luz roja')


def sombrilla(f, r, tela, h=.5, mesa=True):
    f.tube((0.,0.,0.),(0.,0.,h+.12),.012,'Madera',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a),r*sin(a),h),(r*cos(b),r*sin(b),h),(0.,0.,h+.13)],tela if i%2 or tela in ('Blanco','Moldura') else 'Blanco')
    if mesa:
        f.tube((0.,0.,.14),(0.,0.,.16),.12,'Inox',n=8)
        for i in range(3):
            a = 2.1*i+.4
            x, d = .21*cos(a), .21*sin(a)
            f.box(x,d,.075,.08,.08,.02,'Madera')
            f.box(x*1.2,d*1.2,.14,.06+.02*abs(sin(a)),.06+.02*abs(cos(a)),.13,'Madera')


def banco(f, w=.6):
    f.box(0.,0.,.12,w,.2,.05,'Piedra clara')
    for s in (-1,1):
        f.box(s*w*.36,0.,.05,.09,.17,.1,'Piedra gastada')


# --- Planting --------------------------------------------------------------------------------

def palmera(f, h, rng, cerca=True):
    """Feathered fronds close by, plain folded ones farther off."""
    lean = rng.uniform(-.05,.05)*h
    r = .042*h**.6
    f.tube((0.,0.,-.02),(lean*.4,0.,h*.5),r*1.15,'Corteza',r*.9,n=7 if cerca else 5)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.9,'Corteza',r*.85,n=7 if cerca else 5)
    crown = f.child(lean,0.,h,name='Crown clusters • palmeras'+('' if cerca else ' del puerto'))
    first = len(crown.parts.faces)
    crown.lump(0.,0.,0.,r*1.6,r*1.6,r*1.8,'Palma 1',rng,n=6)
    count = 22 if cerca else 14
    for i in range(count):
        a, y = 2.39996*i, i/(count-1.)
        length = .62*h**.55*rng.uniform(.86,1.12)*(1.-.22*y)
        mat = 'Palma %d'%min(6,int(1.2+3.4*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),length*((.5+.75*y)*t-(1.15-.55*y)*t*t)
        steps = 7 if cerca else 4
        spine = [at(j/steps) for j in range(steps+1)]
        for j in range(steps):
            p, q = spine[j], spine[j+1]
            u, v = [(.07 if cerca else .15)*length*sin(pi*(.08+.9*k/steps)) for k in (j,j+1)]
            for s in (-1,1):
                edge = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                crown.face([p,q,edge[1],edge[0]][::s],mat)
                if cerca and j:
                    leaf(crown,p,length*(.3-.022*j),length*.045,a+s*(1.15-.07*j),-length*(.1+.02*j),mat)
    crown.finish_crown(first)


def arbol(f, name, family, h, r, rng, count=7, flat=.62, trunk=True):
    """Broadleaf, olive or pine crown made of sprays around a short trunk."""
    if trunk:
        f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Corteza',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.4,.56)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*flat,
                    '%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


def cipres(f, h, rng):
    """A slender Italian cypress: a dark spindle with sprays that point upwards."""
    f.tube((0.,0.,-.02),(0.,0.,.14*h),.022*h,'Corteza',n=5)
    crown = f.child(name='Crown clusters • cipreses')
    first = len(crown.parts.faces)
    r, m, giro = .078*h*rng.uniform(.9,1.12), 7, rng.uniform(0.,2*pi)
    perfil = ((.05,.42),(.18,.84),(.38,1.),(.6,.86),(.8,.55),(1.,.03))
    aros = [[(r*k*w*cos(a),r*k*w*sin(a),h*t) for a,w in ((giro+2*pi*(i+.5*(j%2))/m,rng.uniform(.88,1.1)) for i in range(m))] for j,(t,k) in enumerate(perfil)]
    for p,q in zip(aros,aros[1:]):
        for i in range(m):
            crown.face([p[i],p[(i+1)%m],q[(i+1)%m],q[i]],'Ciprés %d'%rng.choice((1,1,2,2)))
    for i in range(30):
        a, t = giro+2.39996*i, .06+.86*(i+.5)/30.
        k = r*interpola(perfil,t)*.9
        leaf(crown,(k*cos(a),k*sin(a),h*t),.34*r,.4*r,a+rng.uniform(-.5,.5),h*rng.uniform(.07,.12),'Ciprés %d'%rng.choice((1,2,2,3,4)))
    crown.finish_crown(first)


def mata(f, r, rng, flor=None):
    """A clipped or flowering bush."""
    g = f.child(name='Terrace flowers • jardines')
    familia, tone = rng.choice((('Ficus',3),('Ficus',4),('Pino',4),('Olivo',2)))
    g.spray(0.,0.,r*.55,r,r,r*.75,'%s %d'%(familia,tone),rng,n=5,shades=['%s %d'%(familia,i) for i in range(7)])
    if flor is not None:
        for i in range(6):
            a = 2.4*i+rng.random()
            g.lump(r*.72*cos(a),r*.72*sin(a),r*rng.uniform(.8,1.5),r*.26,r*.26,r*.24,'Flor %d'%flor,rng,n=5,bands=2)


# --- Houses ----------------------------------------------------------------------------------

def ventana(g, u, z, w, h, rng, marco, persiana, fino=True):
    """A tall window in a moulded frame, with a roller blind or folding shutters."""
    if not fino:
        panel(g,u,-.011,z+h*.5,w+.07,h+.07,marco)
        panel(g,u,-.016,z+h*.5,w*.88,h*.92,cristal(rng))
        return
    g.box(u,-.008,z+h*.5,w+.11,.036,h+.11,marco)
    panel(g,u,-.029,z+h*.5,w,h,'Blanco')
    vidrio, como = cristal(rng), rng.random()
    bajada = 0. if como < .5 else rng.uniform(.25,.7)
    for s in (-1,1):
        panel(g,u+s*w*.235,-.032,z+h*(1.-bajada)*.5,w*.4,h*(1.-bajada)*.94,vidrio)
        if como < .26:
            g.box(u+s*w*.74,-.036,z+h*.5,w*.42,.022,h*.98,persiana)
    if bajada:
        panel(g,u,-.036,z+h*(1.-bajada*.5),w*.94,h*bajada*.96,persiana)
    g.box(u,-.03,z+h+.075,w+.17,.07,.04,marco)


def balcon(g, u, z, w, rng, flores=True, hondo=.2):
    g.box(u,-hondo*.5-.01,z-.025,w,hondo+.04,.05,'Piedra clara')
    g.box(u,-hondo,z+.23,w,.018,.018,'Hierro')
    n = max(4,round(w/.08))
    for i in range(n+1):
        panel(g,u+w*(i/n-.5),-hondo,z+.115,.012,.23,'Hierro')
    for s in (-1,1):
        g.box(u+s*w*.5,-hondo*.5,z+.23,.016,hondo,.016,'Hierro')
        g.box(u+s*w*.5,-hondo,z+.12,.02,.02,.25,'Hierro')
    if flores:
        h = g.child(name='Terrace flowers • balcones')
        for i in range(rng.randint(2,4)):
            h.lump(u+w*rng.uniform(-.4,.4),-hondo-.01,z+.19,.06,.05,.06,rng.choice(('Ficus 4','Flor 0','Flor 1','Ficus 3','Flor 3')),rng,n=5,bands=2)


def moldura(g, planta, z0, z1, vuelo, mat):
    """A slab that follows the plan of a bay window and overhangs it."""
    w = max(p[0] for p in planta)*2.
    fuera = [(x*(1.+2.*vuelo/w),d-(vuelo if d < 0. else 0.)) for x,d in planta]
    for p,q in zip(fuera,fuera[1:]):
        g.face([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],mat)
    g.face([(*p,z1) for p in fuera],mat)
    g.face([(*p,z0) for p in reversed(fuera)],mat)


def mirador(g, u, z, paso, pisos, w, mat, rng, hondo=.2, remate='Zinc'):
    """A stack of glazed bay windows with a curved front."""
    g = g.child(u)
    n = 6 if w > .5 else 5
    planta = [(-w*.5,0.),(-w*.5,-.05)]+[(-w*.5*cos(pi*i/n),-.05-hondo*sin(pi*i/n)) for i in range(1,n)]+[(w*.5,-.05),(w*.5,0.)]
    pie = [(x*.5,d*.3) for x,d in planta]
    for (a,b),(p,q) in zip(zip(pie,pie[1:]),zip(planta,planta[1:])):
        g.face([(*a,z-.24),(*b,z-.24),(*q,z-.02),(*p,z-.02)],mat)
    for j in range(pisos):
        low = z+paso*j
        moldura(g,planta,low-.03,low+.03,.035,mat)
        for p,q in zip(planta,planta[1:]):
            l = hypot(q[0]-p[0],q[1]-p[1])
            u0, v0 = (q[1]-p[1])/l*.006, -(q[0]-p[0])/l*.006
            g.face([(*p,low),(*q,low),(*q,low+paso),(*p,low+paso)],mat)
            if l < .045:
                continue
            a, b = [(p[0]+(q[0]-p[0])*t+u0,p[1]+(q[1]-p[1])*t+v0) for t in (.09,.91)]
            vidrio = cristal(rng)
            for lo,hi in ((.3,.7),(.75,.9)):
                g.face([(*a,low+paso*lo),(*b,low+paso*lo),(*b,low+paso*hi),(*a,low+paso*hi)],vidrio)
    top = z+paso*pisos
    moldura(g,planta,top-.03,top+.035,.05,mat)
    if remate:
        for (p,q) in zip(planta,planta[1:]):
            g.face([(*p,top+.03),(*q,top+.03),(q[0]*.45,q[1]*.5,top+.2),(p[0]*.45,p[1]*.5,top+.2)],remate)
        g.face([(x*.45,d*.5,top+.2) for x,d in planta],remate)


def toldo(g, u, z, w, tono, hondo=.3):
    n = max(3,round(w/.09))
    for i in range(n):
        a, b = u+w*(i/n-.5), u+w*((i+1)/n-.5)
        g.face([(a,-hondo,z-.15),(b,-hondo,z-.15),(b,-.02,z),(a,-.02,z)],tono if i%2 else 'Blanco')
        g.face([(a,-hondo,z-.21),(b,-hondo,z-.21),(b,-hondo,z-.15),(a,-hondo,z-.15)],tono if i%2 else 'Blanco')


def fachada(f, a, b, alero, rng, estilo, cerca):
    """Doors, windows, balconies and bay windows on the part of a wall that the camera sees."""
    mira = de_frente(a,b)
    if mira < .12:
        return
    g, w = pared(f,a,b)
    if w < .55:
        return
    ox, od = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    ux, ud = (b[0]-a[0])/w, (b[1]-a[1])/w
    pie = terreno(ox+ud*.25,od-ux*.25)
    pisos = max(1,round((alero-pie-.05)/.64))
    paso, fino = (alero-pie-.08)/pisos, cerca and mira > .27
    vanos = max(1,int(w/(.56 if mira > .27 else .85)))
    marco, carpinteria, persiana = estilo
    def libre(u, z):
        x, d = ox+ux*u+ud*.14, od+ud*u-ux*.14
        return altura(x,d) < z and visto(x,d,z+.3)
    ocupado = []
    if fino and w > 1.05 and pisos > 2 and rng.random() < .2:
        wide = min(.72,w*(.34 if w < 2.3 else .26))
        at = (0.,) if w < 2.3 or rng.random() < .3 else (-.3*w,.3*w)
        alto = pisos-1 if rng.random() < .6 else max(2,pisos-2)
        if any(libre(u,pie+paso*(1+alto)-.4) for u in at):
            for u in at:
                mirador(g,u,pie+paso+.05,paso,alto,wide,carpinteria,rng,.1+.09*wide,rng.choice(('Zinc','Zinc',carpinteria,None)))
                ocupado.append((u,wide*.5+.2,alto))
    for j in range(pisos):
        z = pie+paso*j
        for i in range(vanos):
            u = w*((i+.5)/vanos-.5)
            if not libre(u,z+.3) or any(abs(u-o) < k and 0 < j <= h for o,k,h in ocupado):
                continue
            if not j:
                k = rng.random()
                if k < .36:
                    arco(g.child(u,0.,z),.32,.36,.13,.045,marco,rng.choice(('Puerta',persiana,ventanas[4],ventanas[3],ventanas[5])),n=6)
                else:
                    g.box(u,-.006,z+.27,.4,.034,.58,marco)
                    panel(g,u,-.026,z+.25,.31,.48,rng.choice(('Puerta',ventanas[4],ventanas[5],ventanas[3],ventanas[5])))
                    if fino and k > .8:
                        toldo(g,u,z+.6,.48,rng.choice(('Verde','Rojo','Azul','Naranja')))
            elif fino and rng.random() < (.62 if w/vanos > .5 else .3):
                ventana(g,u,z+.05,.21,.44,rng,marco,persiana)
                balcon(g,u,z+.03,min(.48,w/vanos*.86),rng,rng.random() < .42)
            else:
                ventana(g,u,z+.17,.2,.32,rng,marco,persiana,fino)
        if fino and j and rng.random() < .5:
            g.box(0.,-.012,z-.015,w,.035,.035,marco)
    if fino:
        g.box(0.,-.035,alero-.035,w,.11,.06,marco)
        g.box(0.,-.02,alero-.09,w,.07,.05,marco)
        for i in range(int(w/.13)):
            g.box(w*((i+.5)/int(w/.13)-.5),-.05,alero-.09,.04,.06,.045,marco)
        if rng.random() < .35:
            u = rng.choice((-1,1))*(w*.5-.05)
            g.tube((u,-.03,pie),(u,-.03,alero-.1),.015,'Zinc',n=4)


def tendido(f, w, rng):
    """Washing between two poles."""
    for s in (-1,1):
        f.tube((s*w*.5,0.,0.),(s*w*.5,0.,.42),.011,'Hierro',n=4)
    f.line([(-w*.5,0.,.41),(0.,0.,.37),(w*.5,0.,.41)],.005,'Hierro',n=3)
    n = max(3,int(w/.17))
    for i in range(n):
        if rng.random() < .12:
            continue
        x, k = w*((i+.5)/n-.5), w/n*.42
        z, h = .375+.09*abs(x)/w, rng.uniform(.13,.27)
        f.face([(x-k,0.,z),(x-k,-.02,z-h),(x+k,.015,z-h),(x+k,0.,z)],
               rng.choice(('Blanco','Blanco','Blanco','Rojo','Azul claro','Amarillo','Rosa fuerte','Turquesa','Azul','Lila')))


def pergola(f, w, l, rng, flor):
    for x in (-w*.5,w*.5):
        for d in (-l*.5,l*.5):
            f.box(x,d,.24,.035,.035,.48,'Madera')
        f.box(x,0.,.49,.04,l+.08,.04,'Madera')
    n = round(l/.09)
    for i in range(n):
        f.box(0.,l*((i+.5)/n-.5),.52,w+.1,.045,.018,'Tablas')
    f.box(0.,0.,.17,.32,.22,.025,'Madera')
    for x,d in ((-.25,0.),(.25,0.)):
        f.box(x,d,.1,.1,.12,.03,'Blanco')
        f.box(x*1.2,d,.17,.02,.12,.15,'Blanco')
    if flor:
        g = f.child(name='Bougainvillea • azoteas')
        tone = [f'Flor {i}' for i in range(4)]
        for i in range(4):
            g.spray(-w*.5+rng.uniform(-.02,.16),l*rng.uniform(-.5,.5),rng.uniform(.3,.6),.17,.17,.15,tone[rng.randint(0,2)],rng,n=5,shades=tone)


def maceta(f, r, rng):
    f.tube((0.,0.,0.),(0.,0.,1.8*r),.8*r,'Barro',r,n=7)
    f.child(name='Terrace flowers • macetas').lump(0.,0.,2.9*r,1.4*r,1.4*r,1.5*r,rng.choice(('Ficus 2','Ficus 3','Olivo 3','Flor 0','Flor 2','Ficus 4')),rng,n=6,bands=3)


def lucernario(f, w, l):
    """A glazed light well, common over the stairs of the old houses."""
    f.box(0.,0.,.07,w,l,.14,'Cal')
    r = min(w,l)*.46
    for a,b,c in (((-w*.5,-l*.5),(w*.5,-l*.5),0),((w*.5,-l*.5),(w*.5,l*.5),1),((w*.5,l*.5),(-w*.5,l*.5),2),((-w*.5,l*.5),(-w*.5,-l*.5),3)):
        p, q = [(x*(1.-2.*r/w*.98),d*(1.-2.*r/l*.98)) for x,d in (a,b)]
        f.face([(*a,.14),(*b,.14),(*q,.14+r*.7),(*p,.14+r*.7)],ventanas[2] if c%2 else ventanas[0])
        f.tube((*a,.145),(*p,.145+r*.7),.012,'Blanco',n=4)


def vida(f, techo, z, rng, cerca):
    """What stands on the flat roofs: washing, tanks, aerials, awnings, chairs and pots."""
    sala = encoge(techo,.2)
    if len(sala) < 3 or area(sala) < .25:
        return
    xs, ds = [p[0] for p in sala], [p[1] for p in sala]
    taken = []
    def sitio(r):
        for _ in range(16):
            x, d = rng.uniform(min(xs),max(xs)), rng.uniform(min(ds),max(ds))
            if dentro(sala,x,d) and altura(x,d) < z+.4 and all(hypot(x-a,d-b) > r+q for a,b,q in taken):
                taken.append((x,d,r))
                return f.child(x,d,z,rng.uniform(-24.,24.))
    size = area(sala)
    for chance,r,draw in (
            (.42*(size > .9),.5,lambda g: tendido(g,rng.uniform(.8,1.2),rng)),
            (.3*(size > 1.3 and cerca),.5,lambda g: pergola(g,.8,.66,rng,rng.random() < .55)),
            (.26*(size > 1.2),.3,lambda g: lucernario(g,.5,.4)),
            (.2*cerca,.34,lambda g: sombrilla(g,.34,rng.choice(('Blanco','Rojo','Turquesa','Amarillo','Verde')))),
            (.42,.17,lambda g: deposito(g,rng)),
            (.42,.1,lambda g: antena(g)),
            (.36,.12,lambda g: parabolica(g)),
            (.34,.13,lambda g: climatizador(g)),
            (.4,.13,lambda g: chimenea(g,rng))):
        if rng.random() < chance:
            g = sitio(r)
            if g:
                draw(g)
    if cerca:
        for _ in range(rng.choice((0,1,2,3,4))):
            g = sitio(.09)
            if g:
                maceta(g,.06,rng)


def deposito(g, rng):
    tone = rng.choice(('Blanco','Blanco','Azul claro','Zinc'))
    if rng.random() < .6:
        g.tube((0.,0.,.05),(0.,0.,.27),.1,tone,n=8)
        g.box(0.,0.,.025,.2,.2,.05,'Piedra gastada')
    else:
        g.tube((-.14,0.,.15),(.14,0.,.15),.09,tone,n=8)
        g.box(0.,0.,.04,.16,.12,.08,'Piedra gastada')


def antena(g):
    g.tube((0.,0.,0.),(0.,0.,.62),.008,'Zinc',n=3)
    for k,w in ((.6,.12),(.55,.17),(.5,.22)):
        g.box(0.,0.,k,w,.008,.008,'Zinc')


def parabolica(g):
    g.tube((0.,0.,0.),(0.,0.,.13),.009,'Zinc',n=3)
    g.tube((0.,0.,.15),(.035,-.05,.18),.09,'Blanco',.085,n=8)


def climatizador(g):
    g.box(0.,0.,.1,.2,.12,.17,'Blanco')
    panel(g,-.02,-.062,.1,.12,.12,'Zinc')


def chimenea(g, rng):
    g.box(0.,0.,.16,.15,.15,.32,rng.choice(('Cal','Cal','Ladrillo')))
    g.box(0.,0.,.34,.21,.21,.04,'Barro')


def pretil(f, loop, z, h, muro, suelo, rail=.17, edge=.075):
    """A flat-roofed block. Its parapet hides a paved terrace. Returns the outline of the terrace."""
    inner = encoge(loop,edge)
    if len(inner) != len(loop):
        prisma(f,loop,z,h,muro,suelo)
        return []
    for a,b,c,e in zip(loop,loop[1:]+loop[:1],inner,inner[1:]+inner[:1]):
        f.face([(*a,z),(*b,z),(*b,h+rail),(*a,h+rail)],muro)
        f.face([(*a,h+rail),(*b,h+rail),(*e,h+rail),(*c,h+rail)],'Moldura')
        f.face([(*e,h),(*c,h),(*c,h+rail),(*e,h+rail)],muro)
    f.face([(*p,h) for p in inner],suelo)
    return inner


carpinterias = ('Blanco','Blanco','Blanco','Moldura','Moldura','Madera','Persiana verde','Persiana parda')


def casa(f, solar, alero, rng, tono, cerca=True, plana=None):
    """One house: a painted front with balconies and bay windows below a lived-in terrace or a tiled roof."""
    x, d = centro(solar)
    low = min(terreno(*p) for p in solar)-.4
    plana = rng.random() < .7 if plana is None else plana
    estilo = rng.choice(('Moldura','Moldura','Piedra clara','Blanco')), rng.choice(carpinterias), rng.choice(('Persiana verde','Persiana parda','Persiana verde','Blanco','Azul marino'))
    lines = lados(solar)
    slope = rng.uniform(.34,.42)
    if plana:
        techo = pretil(f,solar,low,alero,tono,rng.choice(('Baldosín','Baldosín','Baldosín claro','Terrazo','Cal','Tela asfáltica','Baldosín')))
        rising = []
    else:
        span = [hypot(b[0]-a[0],b[1]-a[1])*(.4 if altura((a[0]+b[0])*.5-u*.4,(a[1]+b[1])*.5-v*.4) > alero-.8 else 1.)
                for (a,b),(u,v,_) in zip(zip(solar,solar[1:]+solar[:1]),lines)]
        main = max(range(len(solar)),key=span.__getitem__)
        gables = {i for i,(u,v,_) in enumerate(lines) if abs(u*lines[main][0]+v*lines[main][1]) < .55} if rng.random() < .4 else set()
        rising = [i for i in range(len(solar)) if i not in gables]
        if len(rising) < 2:
            gables, rising = set(), list(range(len(solar)))
        for i,(a,b) in enumerate(zip(solar,solar[1:]+solar[:1])):
            crest = [(p,q,alero+slope*h) for p,q,h in hastial(lines,rising,a,b)] if i in gables else []
            f.face([(*a,low),(*b,low),(*b,alero),*reversed(crest),(*a,alero)],tono)
        tejado(f,solar,alero,slope,gables,rng.choice(tejas),.088+.005*(round(31*x+17*d)%7))
    if not en_cuadro(x,d,alero,5.5,1.15):
        return
    for a,b in zip(solar,solar[1:]+solar[:1]):
        fachada(f,a,b,alero,rng,estilo,cerca)
    if plana:
        if not techo:
            return
        if rng.random() < .62 and area(techo) > 1.7:
            # The stairs end in a small room on the roof.
            part = limpia(encoge(parte(techo,rng,0.)[rng.randrange(2)],.012))
            if part and area(part) > .4:
                rise = alero+rng.uniform(.5,.62)
                marca(part,rise)
                upper = pretil(f,part,alero,rise,rng.choice((tono,'Cal','Cal')),rng.choice(('Baldosín','Terrazo','Baldosín claro')),.07,.05)
                for a,b in zip(part,part[1:]+part[:1]):
                    if de_frente(a,b) > .35 and altura((a[0]+b[0])*.5+(b[1]-a[1])*.12,(a[1]+b[1])*.5-(b[0]-a[0])*.12) < rise-.2:
                        g, w = pared(f,a,b)
                        if w > .5:
                            panel(g,-w*.2,-.008,alero+.21,.17,.38,rng.choice((estilo[2],'Puerta',cristal(rng,True))))
                            if w > .9:
                                ventana(g,w*.22,alero+.17,.2,.2,rng,'Moldura',estilo[2],False)
                if upper and rng.random() < .5:
                    vida(f,upper,rise,rng,False)
        vida(f,techo,alero,rng,cerca)
        return
    ridge = alero+slope*min(u*x+v*d-c for i,(u,v,c) in enumerate(lines) if i in rising)
    if rng.random() < .75:
        px, pd = x+rng.uniform(-.4,.4), d+rng.uniform(-.4,.4)
        if dentro(solar,px,pd,.3):
            f.box(px,pd,ridge+.05,.2,.18,.56,rng.choice(('Cal','Cal','Ladrillo')))
            f.box(px,pd,ridge+.34,.27,.25,.05,'Moldura')
            f.box(px,pd,ridge+.41,.13,.11,.09,'Barro')
    if cerca and rng.random() < .3:
        antena(f.child(x,d,ridge))


def cinta_suelo(f, line, r0, r1, lift, mat):
    """A strip of paving between two offsets to the right of a line, laid over the ground."""
    for p,q in zip(line,line[1:]):
        quad = [junto(p,r0),junto(p,r1),junto(q,r1),junto(q,r0)]
        f.face([(x,d,terreno(x,d)+lift) for x,d in (quad if r1 > r0 else quad[::-1])],mat)


# --- El Fadrí --------------------------------------------------------------------------------

def campana(f, r):
    torno(f,[(-1.15*r,1.02*r),(-1.02*r,.92*r),(-.5*r,.62*r),(-.12*r,.52*r),(0.,.2*r)],'Bronce',10)
    f.box(0.,0.,.1*r,1.9*r,.34*r,.34*r,'Madera')
    f.tube((0.,0.,-1.3*r),(0.,0.,-1.02*r),.09*r,'Hierro',n=5)


def fadri():
    """The free-standing bell tower: a plain octagon in four storeys, open bell arches, a balustrade and the triangular templet."""
    f = Frame('El Fadrí',0.,torre_d,0.,rumbo-45.)
    f.x, f.d, f.z = 1.05*f.x, 1.05*f.d, 1.015*f.z
    piedra, clara = 'Piedra del Fadrí', 'Piedra clara'
    octavo = cos(pi/8)
    def cara(k, r):
        """The wall of side k at a circumradius r. Side 0 looks at the viewer."""
        return f.child(0.,0.,0.,45.*k).child(0.,-r*octavo)
    torno(f,[(-.1,1.52),(.09,1.52)],'Losa gris')
    torno(f,[(.09,1.37),(.18,1.37)],clara)
    torno(f,[(.18,1.2),(.6,1.2),(.7,1.11)],piedra)
    pisos = ((.7,2.74,1.1),(2.92,4.86,1.08),(5.02,6.5,1.06))
    for z0,z1,r in pisos:
        torno(f,[(z0-.02,r),(z1+.02,r)],piedra)
    # String courses with a drip between the storeys, a stronger one below the bells.
    for z,r,s in ((2.74,1.1,1.),(4.86,1.08,.9),(6.5,1.06,1.35)):
        torno(f,[(z,r),(z+.05*s,r+.07*s),(z+.12*s,r+.09*s),(z+.14*s,r+.09*s),(z+.18*s,r)],clara)
    # The door towards the square, and small windows, one above the other.
    g = cara(0,1.2)
    g.box(0.,-.02,.5,.6,.1,1.02,clara)
    panel(g,0.,-.075,.44,.36,.78,'Puerta')
    g.prism([(-.38,1.),(.38,1.),(.38,1.06),(0.,1.24),(-.38,1.06)],-.1,.16,clara)
    for k,z,r,w,h,luz in ((0,1.95,1.1,.2,.4,3),(-1,1.6,1.1,.17,.3,1),(1,3.6,1.08,.2,.38,1),(0,3.5,1.08,.24,.46,5),(-2,3.8,1.08,.18,.3,1),(1,5.6,1.06,.22,.4,2),(2,2.1,1.1,.18,.3,1),(-2,5.6,1.06,.2,.34,4)):
        g = cara(k,r)
        g.box(0.,-.012,z+h*.5,w+.12,.05,h+.12,clara)
        panel(g,0.,-.042,z+h*.5,w,h,ventanas[luz])
        g.box(0.,-.03,z-.07,w+.18,.09,.05,clara)
    # The clock looks out over the square on two sides.
    for k in (0,-1):
        g = cara(k,1.06).child(0.,0.,5.78)
        ring = [(cos(2*pi*(i+.5)/20),sin(2*pi*(i+.5)/20)) for i in range(20)]
        for r0,d,mat in ((.345,-.03,clara),(.3,-.04,'Hierro'),(.268,-.05,'Esfera')):
            g.face([(r0*x,d,r0*z) for x,z in ring],mat)
        for i in range(20):
            (a,b), (c,e) = ring[i], ring[(i+1)%20]
            g.face([(.345*a,0.,.345*b),(.345*c,0.,.345*e),(.345*c,-.03,.345*e),(.345*a,-.03,.345*b)],clara)
        for i in range(12):
            a = pi*i/6
            g.beam((.2*cos(a),-.057,.2*sin(a)),(.25*cos(a),-.057,.25*sin(a)),.024,.006,'Hierro')
        g.beam((-.03,-.064,-.02),(.13,-.064,.09),.034,.006,'Hierro')
        g.beam((0.,-.072,-.05),(-.045,-.072,.2),.024,.006,'Hierro')
    # The bell chamber: eight open arches between strong corner piers.
    z0, alto, r = 6.72, 1.86, 1.05
    w = 2.*r*sin(pi/8)
    hueco = .43
    torno(f,[(z0-.04,r-.02),(z0+.03,r-.02)],piedra)
    for k in range(8):
        g = cara(k,r).child(0.,0.,z0)
        for s in (-1,1):
            u = s*(hueco*.5+(w-hueco)*.25)
            g.box(u,.1,alto*.5,(w-hueco)*.5,.2,alto,piedra)
            g.box(u,.09,1.16,(w-hueco)*.5+.04,.25,.055,clara)
            g.box(s*w*.5,.035,alto*.5,.07,.07,alto,clara)
        dintel(g,hueco,1.18,hueco*.5,.2,piedra,alto,10)
        arco(g.child(0.,0.,1.18),hueco,0.,hueco*.5,.05,clara,None,9,.6)
        g.box(0.,.1,.15,hueco,.09,.05,clara)
        for i in range(4):
            g.box(hueco*((i+.5)/4-.5),.1,.07,.04,.05,.14,clara)
        campana(g.child(0.,.24,1.12),.155 if k%2 else .185)
    torno(f,[(z0+.03,.34),(z0+alto,.34)],piedra)
    torno(f,[(z0+alto-.03,r-.03),(z0+alto,r-.03)],piedra)
    # Cornice, terrace and balustrade.
    z = z0+alto
    torno(f,[(z-.02,r+.01),(z+.06,r+.06),(z+.09,r+.17),(z+.2,r+.24),(z+.27,r+.24),(z+.3,r+.12)],clara)
    z += .3
    r = 1.13
    for k in range(8):
        g = cara(k,r).child(0.,0.,z)
        w = 2.*r*sin(pi/8)
        g.box(0.,.05,.03,w,.13,.06,clara)
        g.box(0.,.05,.315,w,.12,.055,clara)
        for i in range(7):
            u = w*((i+.5)/7-.5)
            g.tube((u,.05,.05),(u,.05,.17),.026,clara,.04,n=5)
            g.tube((u,.05,.17),(u,.05,.3),.04,clara,.022,n=5)
        g = f.child(0.,0.,z,45.*k+22.5).child(0.,-r+.03)
        g.box(0.,0.,.19,.15,.15,.4,clara)
        g.box(0.,0.,.4,.19,.19,.05,clara)
        g.lump(0.,0.,.51,.075,.075,.085,clara,n=7)
    # The templet of 1735 is a triangle: three piers, three arches and a steep cap of blue tiles.
    r, alto = .74, .92
    lado = r*sqrt(3.)
    for k in range(3):
        g = f.child(0.,0.,z,120.*k+16.).child(0.,-r*.5)
        hueco = .56
        for s in (-1,1):
            u = s*(hueco*.5+(lado-hueco)*.25)
            g.box(u-s*.04,.09,alto*.5,(lado-hueco)*.5-.08,.17,alto,piedra)
            g.box(u-s*.04,.08,.56,(lado-hueco)*.5-.04,.21,.05,clara)
        dintel(g,hueco,.56,hueco*.42,.17,piedra,alto,9)
        g = f.child(0.,0.,z,120.*k+76.).child(0.,-r+.12)
        g.box(0.,0.,alto*.5,.24,.18,alto,piedra)
        g.box(0.,0.,alto+.13,.13,.13,.16,clara)
        g.lump(0.,0.,alto+.26,.06,.06,.075,clara,n=6)
    campana(f.child(0.,0.,z+.7),.14)
    fase = radians(76.-90.)
    torno(f,[(z+alto-.02,.72),(z+alto+.03,.8),(z+alto+.09,.83),(z+alto+.11,.78)],clara,3,fase)
    torno(f,[(z+alto+.1,.76),(z+alto+.34,.5),(z+alto+.98,.045)],'Azulejo',3,fase)
    for k in range(3):
        a = fase+2*pi*k/3
        f.line([(q*cos(a),q*sin(a),z+alto+h) for h,q in ((.1,.77),(.34,.51),(.98,.055))],.022,'Piedra clara',n=4)
    f.lump(0.,0.,z+alto+1.02,.07,.07,.07,'Dorado',n=8)
    f.tube((0.,0.,z+alto+1.05),(0.,0.,z+alto+1.34),.013,'Hierro',n=4)
    f.face([(.02,0.,z+alto+1.24),(.2,-.02,z+alto+1.2),(.17,-.02,z+alto+1.27),(.2,-.02,z+alto+1.34),(.02,0.,z+alto+1.3)],'Dorado')
    # Light: from the paving up the shaft, and among the bells.
    for x,d,watts in ((-1.5,-2.6,52.),(1.4,-2.7,52.),(-2.7,-.7,32.),(2.3,-1.7,24.)):
        f.light('El Fadrí',(x,d,.2),watts,.22,'ffd9a0',(.18*x,-.75,4.6))
    for x,d,z,watts,alto in ((-2.3,-2.6,2.6,44.,7.7),(2.1,-2.9,2.6,44.,8.),(-.4,-3.1,4.6,42.,9.6)):
        f.light('El Fadrí',(x,d,z),watts,.2,'ffd9a0',(.1*x,-.6,alto))
    f.light('El Fadrí • campanas',(0.,-.62,z0+.5),14.,.2,'ffbf70')
    f.light('El Fadrí • templete',(0.,-.1,z+.4),4.5,.12,'ffc987')
    f.light('El Fadrí • templete',(-.5,-3.9,z+.1),30.,.2,'ffd9a0',(0.,0.,z+.85))
    marca([mundo(f,1.1*cos(pi*(i+.5)/4),1.1*sin(pi*(i+.5)/4)) for i in range(8)],9.)


# --- The co-cathedral of Santa María -----------------------------------------------------------

iglesia = plano(1.5,-5.45)
def pinaculo(f, x, d, z, w, h, mat='Piedra clara'):
    """A square shaft with a gablet and a slim crocketed spire."""
    f.box(x,d,z+.17*h,w,w,.34*h,mat)
    f.box(x,d,z+.35*h,1.3*w,1.3*w,.05*h,mat)
    torno(f.child(x,d,z),[(.37*h,.62*w),(.94*h,.07*w)],mat,4)
    f.lump(x,d,z+.95*h,.17*w,.17*w,.05*h,mat,n=5,bands=2)


def portada(g, w, h, rise, ordenes, fondo, hondo=.34):
    """A stepped Gothic portal that stands out from the wall, with a door on either side of the middle post."""
    piedra, clara = 'Piedra de la concatedral', 'Piedra clara'
    ancho = w+2.*.13*ordenes
    gablete = h+rise+.13*ordenes
    cumbre = gablete+.42*w
    top = lambda x: cumbre-(cumbre-h-.2*rise)*abs(x)/(ancho*.5+.1)
    dintel(g.child(0.,-hondo),ancho,h,rise+.13*ordenes,.1,piedra,lambda x: max(top(x),h+.02),16,True)
    for s in (-1,1):
        g.box(s*(ancho*.5+.09),-hondo*.5,h*.5+.06,.18,hondo,h+.12,piedra)
        pinaculo(g,s*(ancho*.5+.09),-hondo+.08,h+.12,.17,rise+.42*w)
        g.beam((s*(ancho*.5+.1),-hondo-.03,top(ancho*.5+.1)),(0.,-hondo-.03,cumbre+.03),.07,.1,clara)
    g.lump(0.,-hondo,cumbre+.12,.07,.05,.12,clara,n=6)
    for i in range(ordenes):
        k = i/ordenes
        q = w+2.*.13*(ordenes-1-i)
        m = g.child(0.,-hondo*(1.-k)*.86)
        arco(m,q,h,rise+.13*(ordenes-1-i),.13,clara if i%2 else piedra,None,8,.45,True)
    arco(g,w,h,rise,0.,piedra,fondo,8,punta=True)
    g.box(0.,-.05,h*.5,.07,.07,h,clara)
    g.box(0.,-.05,h+.01,w,.07,.07,clara)
    for s in (-1,1):
        panel(g,s*w*.262,-.03,h*.48,w*.4,h*.93,'Puerta')
    g.lump(0.,-.09,h*.68,.05,.05,.17,clara,n=6)


def ventanal(g, w, h, rise, luz, partes=2):
    """A pointed window with a moulded frame and slim tracery."""
    clara = 'Piedra clara'
    arco(g,w,h,rise,.075,clara,luz,7,.9,True)
    for i in range(1,partes):
        g.box(w*(i/partes-.5)+.012,-.03,h*.5,.032,.03,h,clara)
    r = min(.3*w,.36*rise)
    for i in range(10):
        a, b = 2*pi*i/10, 2*pi*(i+1)/10
        g.beam((r*cos(a),-.03,h+.42*rise+r*sin(a)),(r*cos(b),-.03,h+.42*rise+r*sin(b)),.03,.03,clara)
    g.box(0.,-.05,-.03,w+.2,.12,.06,clara)


def concatedral(rng):
    """Three portals to the west, a buttressed south side with a plain old door, transept and an octagonal lantern."""
    f = Frame('Concatedral',*iglesia,0.,rumbo-90.)
    piedra, clara = 'Piedra de la concatedral', 'Piedra clara'
    m, w, largo = 1.62, 3.25, 9.6                  # half the nave, half the front, length to the apse
    bajo, alto = 2.75, 4.2
    f.box(0.,largo*.5-.1,.05,2.*w+.7,largo+.9,.14,'Piedra gastada')
    # Aisles with chapels, and the nave above them.
    prisma(f,[(-w,.3),(w,.3),(w,largo),(-w,largo)],0.,bajo,piedra)
    prisma(f,[(-m,.3),(m,.3),(m,largo),(-m,largo)],bajo-.1,alto,piedra)
    for s in (-1,1):
        q = [(s*w,.3,bajo+.05),(s*w,largo,bajo+.05),(s*m,largo,bajo+.42),(s*m,.3,bajo+.42)]
        f.face(q if s > 0 else q[::-1],tejas[2])
        f.box(s*(w+.03),largo*.5+.15,bajo,.12,largo-.3,.11,clara)
        f.box(s*(m+.03),largo*.5+.15,alto-.02,.12,largo-.3,.11,clara)
        q = [(s*(m+.12),.3,alto+.03),(s*(m+.12),largo+.05,alto+.03),(0.,largo+.05,alto+.52),(0.,.3,alto+.52)]
        f.face(q if s > 0 else q[::-1],tejas[0])
    f.tube((0.,.3,alto+.53),(0.,largo,alto+.53),.045,tejas[0],n=5)
    f.face([(m+.12,largo+.04,alto+.03),(-m-.12,largo+.04,alto+.03),(0.,largo+.04,alto+.52)],piedra)
    # The transept reaches the line of the chapels.
    t0, t1 = 5.9, 7.9
    tc = .5*(t0+t1)
    prisma(f,[(-w-.1,t0),(w+.1,t0),(w+.1,t1),(-w-.1,t1)],0.,alto,piedra)
    for s in (-1,1):
        a, b = (t0-.1,t1+.1)
        for e,(p,q) in ((-1,(a,tc)),(1,(tc,b))):
            low, high = (alto+.03,alto+.5) if e < 0 else (alto+.5,alto+.03)
            quad = [(0.,p,low),(s*(w+.16),p,low),(s*(w+.16),q,high),(0.,q,high)]
            f.face(quad if s > 0 else quad[::-1],tejas[1])
        f.face([(s*(w+.1),a+.1,alto),(s*(w+.1),b-.1,alto),(s*(w+.1),tc,alto+.47)][::s],piedra)
    # Lantern over the crossing.
    g = f.child(0.,tc,alto)
    torno(g,[(-.1,1.24),(.4,1.24),(.45,1.18),(1.12,1.18)],piedra)
    torno(g,[(1.1,1.2),(1.16,1.3),(1.24,1.3)],clara)
    torno(g,[(1.23,1.28),(1.72,.1)],tejas[0])
    g.tube((0.,0.,1.7),(0.,0.,2.),.02,'Hierro',n=4)
    g.box(0.,0.,1.9,.14,.02,.02,'Hierro')
    for k in range(8):
        arco(g.child(0.,0.,.5,45.*k).child(0.,-1.18*cos(pi/8)),.24,.26,.18,.05,clara,ventanas[(5,3,2)[k%3]],5,.8,True)
    # Apse in five sides.
    torno(f.child(0.,largo),[(0.,1.72),(alto-.3,1.72)],piedra,10)
    torno(f.child(0.,largo),[(alto-.32,1.84),(alto-.2,1.84),(alto+.3,.05)],tejas[1],10)
    # The west front. A tall middle part with the great portal and the round window, lower wings.
    f.box(0.,.17,2.42,2.*m+.3,.42,4.86,piedra)
    f.box(0.,.13,4.86,2.*m+.46,.56,.1,clara)
    f.box(0.,.13,3.02,2.*m+.32,.52,.08,clara)
    for i in range(9):
        u = 3.3*((i+.5)/9-.5)
        f.box(u,.13,4.99,.2,.3,.18,piedra)
    for s in (-1,1):
        f.box(s*(m+w)*.5,.19,1.52,w-m+.06,.38,3.06,piedra)
        f.box(s*(m+w)*.5,.16,3.08,w-m+.2,.5,.1,clara)
        for i in range(4):
            f.box(s*(m+.2+(w-m)*(i+.35)/4),.16,3.2,.19,.28,.16,piedra)
        for u,h in ((m+.09,5.06),(w+.02,3.3)):
            f.box(s*u,.02,h*.5,.34,.66,h,piedra)
            f.box(s*u,.02,h*.44,.4,.72,.06,clara)
            pinaculo(f,s*u,.02,h,.27,1.05 if h > 4. else .8)
    portada(f.child(0.,-.04,.12),.98,1.08,.92,3,'Puerta')
    for s in (-1,1):
        portada(f.child(s*2.52,0.,.12),.56,.8,.52,2,'Puerta',.24)
        ventanal(f.child(s*2.48,0.,2.16),.3,.34,.24,ventanas[3],1)
    roseton(f.child(0.,-.04,3.92),.52,clara,ventanas[2],10)
    # The south and north sides: buttresses, chapel windows, clerestory, flying arches and the old door.
    pasos = [.3+1.4*i for i in range(5)]
    for s in (-1,1):
        for i,d in enumerate(pasos[1:]):
            f.box(s*(w+.17),d,1.1,.4,.27,2.2,piedra)
            quad = [(s*(w+.37),d-.135,2.2),(s*(w+.37),d+.135,2.2),(s*w,d+.135,2.62),(s*w,d-.135,2.62)]
            f.face(quad if s > 0 else quad[::-1],clara)
            for e in (-1,1):
                f.face([(s*(w+.37),d+e*.135,2.2),(s*w,d+e*.135,2.62),(s*w,d+e*.135,2.2)][::s*e],piedra)
            f.box(s*(m+.13),d,alto*.5+.3,.3,.24,alto+.05,piedra)
            pinaculo(f,s*(m+.13),d,alto+.3,.19,.62)
            f.beam((s*(w-.1),d,bajo+.12),(s*(m+.18),d,bajo+.82),.12,.16,clara)
        if s < 0:
            continue
        for i in range(4):
            d = pasos[i]+.7
            g = f.child(s*w,d,0.,90.)
            if i == 2:
                # The plain door of the old church.
                portada(g.child(0.,0.,.12),.6,.78,.54,3,'Puerta',.26)
            else:
                ventanal(g.child(0.,0.,.92),.44,.72,.42,ventanas[(3,5,3,4)[i]])
            ventanal(f.child(s*m,d,3.32,90.),.42,.28,.32,ventanas[(5,3,2,5)[i]])
        g = f.child(w+.1,tc,0.,90.)
        ventanal(g.child(0.,0.,1.7),.78,1.16,.72,ventanas[5],3)
        g.box(0.,-.02,1.45,2.,.08,.07,clara)
        for e in (-1,1):
            g.box(e*.96,-.08,alto*.5,.26,.3,alto,piedra)
            pinaculo(g,e*.96,-.08,alto,.21,.8)
        ventanal(f.child(m,8.75,3.32,90.),.42,.28,.32,ventanas[3])
        f.box(w+.1,8.8,1.2,.7,1.3,2.4,piedra)
        tejado(f,[(w-.3,8.1),(w+.5,8.1),(w+.5,9.5),(w-.3,9.5)],2.4,.3,(3,),tejas[1])
        panel(f.child(w+.45,8.8,0.,90.),0.,-.012,1.3,.26,.5,ventanas[4])
    for at,watts,to in (((-.1,-3.1,.2),34.,(0.,.2,3.4)),((-2.7,-2.2,.2),12.,(-2.5,.2,1.8)),((2.8,-2.2,.2),12.,(2.5,.2,1.8)),
                        ((5.6,2.2,.2),18.,(3.3,2.4,2.2)),((5.8,5.6,.2),20.,(3.2,6.2,2.6))):
        f.light('Concatedral',at,watts,.24,'ffdcaa',to)
    f.light('Concatedral • cimborrio',(1.9,4.7,alto+.5),9.,.2,'ffd9a0',(0.,tc,alto+1.1))
    planta = [(-w,-.2),(w,-.2),(w,largo+1.6),(-w,largo+1.6)]
    marca([mundo(f,*p) for p in planta],bajo)
    marca([mundo(f,*p) for p in ((-m,0.),(m,0.),(m,largo+1.6),(-m,largo+1.6))],alto+.3)
    marca([mundo(f,*p) for p in ((-w,t0),(w,t0),(w,t1),(-w,t1))],alto+.3)


# --- The town hall, the market and the squares ----------------------------------------------------

casa_e, casa_n = -4.5, 2.95                    # the middle of the town hall's front


def balaustrada(g, w, d, z, h=.3, paso=.13, mat='Piedra clara'):
    g.box(0.,d,z+.03,w,.12,.06,mat)
    g.box(0.,d,z+h,w,.11,.05,mat)
    n = round(w/paso)
    for i in range(n):
        g.tube((w*((i+.5)/n-.5),d,z+.05),(w*((i+.5)/n-.5),d,z+h),.034,mat,.024,n=4)


def ayuntamiento():
    """The town hall of 1716: a porch of five round arches, a tall main floor with three balconies, a low upper one, and a balustrade."""
    f = Frame('Ayuntamiento',*plano(casa_e,casa_n),0.,rumbo)
    muro, clara = 'Fachada Vainilla', 'Piedra clara'
    a, l = 5.9, 4.1                             # width and depth
    z1, z2, z3 = 1.24, 2.42, 3.2                # the floors and the main cornice
    porche = .95
    paso = a/5.
    f.box(0.,l*.5,.04,a+.3,l+.3,.12,'Piedra gastada')
    prisma(f,[(-a*.5,porche),(a*.5,porche),(a*.5,l),(-a*.5,l)],0.,z3,muro)
    f.box(0.,porche*.5,(z1+z3)*.5,a,porche,z3-z1,muro)
    f.box(0.,porche*.5+.135,z1-.03,a-.7,porche-.3,.05,'Cal')
    for i in range(6):
        f.box(a*(i/5-.5)*.955,.13,.5*z1,.3 if 0 < i < 5 else .34,.27,z1,clara)
        f.box(a*(i/5-.5)*.955,-.02,.62,.13,.05,1.24,clara)
        f.box(a*(i/5-.5)*.955,-.03,.09,.24,.08,.18,clara)
    for i in range(5):
        u = .955*a*((i+.5)/5-.5)
        g = f.child(u,0.)
        dintel(g,paso*.955-.3,.62,.36,.26,clara,z1,9)
        g.box(0.,-.01,1.06,.11,.07,.2,clara)
        g = f.child(u,porche)
        arco(g.child(0.,0.,.05),.5,.62,.22,.05,clara,('Puerta',ventanas[5],'Puerta',ventanas[4],ventanas[5])[i],7)
    for s in (-1,1):
        # One arch at either end of the porch.
        g = f.child(s*a*.5,porche*.5,0.,90.*s)
        dintel(g.child(0.,-.02),.56,.62,.28,.2,clara,z1,8)
        for e in (-1,1):
            g.box(e*.37,.08,.5*z1,.18,.2,z1,clara)
    # Main and upper floor in five bays between flat pilasters.
    for z,h,q in ((z1,.1,.09),(z2-.02,.07,.06)):
        f.box(0.,l*.5,z+h*.5,a+2.*q,l+2.*q,h,clara)
    for i in range(6):
        u = a*(i/5-.5)*.955
        f.box(u,-.03,(z1+z2)*.5+.04,.15,.07,z2-z1-.12,clara)
        f.box(u,-.045,z2-.12,.21,.1,.13,clara)
        f.box(u,-.045,z1+.15,.2,.1,.1,clara)
        f.box(u,-.025,(z2+z3)*.5,.13,.06,z3-z2-.06,clara)
    for i in range(5):
        g = f.child(.955*a*((i+.5)/5-.5),0.)
        g.box(0.,-.012,z1+.58,.42,.05,.86,clara)
        panel(g,0.,-.042,z1+.53,.29,.7,ventanas[(5,3,4,3,5)[i]])
        if i%2:
            g.prism([(-.27,z1+1.),(.27,z1+1.),(0.,z1+1.13)],-.09,.1,clara)
        else:
            g.prism([(.27*cos(pi*k/8),z1+.99+.13*sin(pi*k/8)) for k in range(9)],-.09,.1,clara)
            balcon(g,0.,z1+.16,.62,Random(i),i != 2,.24)
        g.box(0.,-.012,z2+.36,.36,.045,.56,clara)
        panel(g,0.,-.038,z2+.34,.24,.46,ventanas[(3,2,5,0,3)[i]])
        balcon(g,0.,z2+.09,.44,Random(i+7),False,.13)
    # The side and the back towards the viewer's left.
    g = f.child(-a*.5,l*.5+.35,0.,-90.)
    for i in range(3):
        u = 1.02*(i-1)
        for z,h,w,luz in ((.2,.6,.3,(4,5,0)[i]),(z1+.22,.7,.28,(0,3,2)[i]),(z2+.12,.46,.24,(2,0,3)[i])):
            g.box(u,-.012,z+h*.5,w+.12,.045,h+.12,clara)
            panel(g,u,-.038,z+h*.5,w,h,ventanas[luz])
            if z > 1.:
                g.box(u,-.04,z+h+.1,w+.2,.09,.05,clara)
        if i != 1:
            balcon(g,u,z1+.14,.5,Random(i+11),True,.18)
    for u in (-1.54,1.54):
        g.box(u,-.02,z3*.5,.16,.06,z3,clara)
    # Projecting cornice, balustrade with finials, and the flags over the middle bay.
    for z,h,q in ((z3-.05,.07,.06),(z3+.02,.07,.14),(z3+.09,.06,.21)):
        f.box(0.,l*.5,z+h*.5,a+2.*q,l+2.*q,h,clara)
    z = z3+.15
    f.box(0.,l*.5,z+.01,a-.08,l-.08,.03,'Baldosín')
    balaustrada(f,a,.06,z)
    balaustrada(f.child(-a*.5+.06,l*.5,0.,-90.),l,0.,z)
    balaustrada(f.child(a*.5-.06,l*.5,0.,90.),l,0.,z)
    for x,d in [(a*(i/5-.5)*.98,.06) for i in range(6)]+[(-a*.49,l*.5),(-a*.49,l-.06)]:
        f.box(x,d,z+.18,.17,.17,.36,clara)
        torno(f.child(x,d,z+.36),[(0.,.05),(.05,.09),(.13,.1),(.2,.05),(.25,.015)],clara,7)
    f.box(.7,2.6,z+.34,1.6,1.4,.66,'Cal')
    f.box(.7,2.6,z+.69,1.72,1.52,.06,clara)
    panel(f.child(.7,1.9),-.3,-.012,z+.3,.3,.4,'Puerta')
    panel(f.child(.7,1.9),.36,-.012,z+.36,.3,.26,ventanas[3])
    for i,(x,tonos_) in enumerate(((-.5,('f0bb3f','c8382d','f0bb3f','c8382d','f0bb3f','c8382d')),(0.,('c8382d','f0bb3f','c8382d')),(.5,('2458a6','f0bb3f','2458a6')))):
        alto = 1.02 if i == 1 else .9
        f.tube((x,.06,z+.3),(x,.06,z+alto),.013,'Blanco',n=4)
        tricolour('Ayuntamiento • bandera %d'%(i+1),*mundo(f,x,.06),z+alto-.02,.4,tonos_,.5+.1*i)
    for x,w in ((-1.9,15.),(0.,15.),(1.9,15.)):
        f.light('Ayuntamiento',(x,-2.,.2),w,.2,'ffe0b0',(x,0.,2.2))
    f.light('Ayuntamiento • porche',(0.,.5,1.),6.,.2,'ffc47c')
    marca([mundo(f,*p) for p in ((-a*.5,0.),(a*.5,0.),(a*.5,l),(-a*.5,l))],z3+.4)


mercado_e, mercado_n = -3.5, -17.5            # the middle of the market's south front


def mercado(rng):
    """The central market: a low brick hall with big round windows, a raised middle nave and fruit under the awnings."""
    f = Frame('Mercado Central',*plano(mercado_e,mercado_n),0.,rumbo)
    lad, clara = 'Ladrillo claro', 'Piedra clara'
    a, l, h = 5.3, 3.7, 1.36
    prisma(f,[(-a*.5,0.),(a*.5,0.),(a*.5,l),(-a*.5,l)],0.,h,lad,'Terrazo')
    f.box(0.,l*.5,.1,a+.1,l+.1,.24,clara)
    f.box(0.,l*.5,h+.04,a+.2,l+.2,.09,clara)
    # The nave: a gabled middle part with a lunette in each end and a long clerestory.
    n, alto = 2.3, 1.86
    prisma(f,[(-n*.5,-.12),(n*.5,-.12),(n*.5,l+.12),(-n*.5,l+.12)],0.,alto,lad)
    curva_ = [(-n*.5-.1,alto)]+[((n*.5+.1)*-cos(pi*i/12),alto+.55*sin(pi*i/12)) for i in range(1,12)]+[(n*.5+.1,alto)]
    for (p,q),(r,s) in zip(curva_,curva_[1:]):
        f.face([(p,-.2,q),(r,-.2,s),(r,l+.2,s),(p,l+.2,q)],'Zinc tejado')
        f.beam((p,-.2,q),(r,-.2,s),.09,.1,clara)
    f.face([(x*.98,-.13,z) for x,z in reversed(curva_)],lad)
    for i in range(5):
        k = .4+(l-.8)*i/4.
        f.line([(p*1.01,k,q+.015) for p,q in curva_],.018,'Zinc claro',n=4)
    g = f.child(0.,-.12)
    arco(g.child(0.,-.01,alto-.02),1.5,0.,.42,.07,clara,ventanas[5],12)
    for i in (-1,1):
        g.box(i*.27,-.04,alto+.16,.04,.03,.34,clara)
    arco(g.child(0.,0.,.1),1.05,.74,.34,.1,clara,ventanas[5],10,1.2)
    for i in (-1,1):
        g.box(i*.21,-.03,.5,.04,.03,.8,'Persiana verde')
    g.box(0.,-.03,.86,1.05,.04,.05,'Persiana verde')
    g.box(0.,-.02,1.6,n+.14,.1,.07,clara)
    for s in (-1,1):
        g.box(s*(n*.5-.08),-.03,alto*.5,.2,.1,alto,clara)
        # Two wide arched windows and a striped awning over the stalls on either side of the door.
        for i in range(2):
            u = s*(n*.5+.42+.74*i)
            k = f.child(u,0.)
            arco(k.child(0.,0.,.52),.5,.26,.25,.06,clara,ventanas[(4,3,5,4)[i+(s > 0)*2]],8)
            k.box(.014,-.03,.86,.03,.03,.62,clara)
        puesto(f.child(s*(n*.5+.8),-.3),1.3,rng,('Verde','Rojo')[s > 0])
    g = f.child(-a*.5,l*.5,0.,-90.)
    for i in range(4):
        u = .88*(i-1.5)
        arco(g.child(u,0.,.46),.52,.3,.26,.06,clara,ventanas[(5,3,4,2)[i]],8)
        g.box(u+.014,-.03,.8,.03,.03,.66,clara)
        g.box(u+.44,-.02,h*.5,.13,.076,h,clara)
    for s in (-1,1):
        k = f.child(s*n*.5,l*.5,0.,90.*s)
        for i in range(6):
            panel(k,(l-.2)*((i+.5)/6-.5),-.012,1.6,.44,.24,ventanas[(5,2,3,5,0,3)[i]])
    for x in (-1.9,1.9):
        f.light('Mercado Central',(x,-1.3,.9),8.,.2,'ffcf92',(x,0.,.6))
    f.light('Mercado Central • puerta',(0.,-.9,1.),7.,.15,'ffc27c')
    marca([mundo(f,*p) for p in ((-a*.5,0.),(a*.5,0.),(a*.5,l),(-a*.5,l))],h+.1)
    marca([mundo(f,*p) for p in ((-n*.5,0.),(n*.5,0.),(n*.5,l),(-n*.5,l))],alto+.4)


def puesto(f, w, rng, tono='Verde'):
    """A market stall: crates of oranges, lemons and greens below an awning."""
    toldo(f,0.,.84,w,tono,.42)
    for s in (-1,1):
        f.tube((s*w*.48,-.4,0.),(s*w*.48,-.4,.7),.014,'Inox',n=4)
    f.box(0.,-.16,.14,w*.94,.36,.28,'Tablas')
    n = max(3,round(w/.24))
    for i in range(n):
        u = w*.92*((i+.5)/n-.5)
        fruta = ('Fruta','Limón','Fruta','Tomate','Verde','Fruta')[(i+rng.randrange(6))%6]
        f.box(u,-.2,.31,.2,.3,.07,'Madera')
        for k in range(7):
            f.lump(u+rng.uniform(-.07,.07),-.2+rng.uniform(-.11,.11),.365,.042,.042,.036,fruta,n=5,bands=2)


def gaiata(f, h, esquema, rng):
    """One of the light monuments of the Magdalena festival: storeys of coloured panes in golden ribs below a shepherd's crook."""
    a, b, c, e = ['Gaiata '+t for t in esquema]
    blanca, oro = 'Gaiata blanca', 'Dorado'
    k = h/2.6
    f = f.child()
    f.x, f.d, f.z = .86*k*f.x, .86*k*f.d, k*f.z
    torno(f,[(0.,.74),(.1,.74)],'Blanco',16)
    torno(f,[(.1,.62),(.2,.62)],'Moldura',16)
    for i in range(16):
        t = 2*pi*i/16
        f.lump(.68*cos(t),.68*sin(t),.13,.028,.028,.028,blanca,n=5,bands=2)
    def cuerpo(z, r0, r1, alto, n, tonos_, arcos=True):
        """One storey: leaning panes between ribs with a string of small lights."""
        torno(f,[(z-.02,r0*1.08),(z+.03,r0*1.08)],oro,n)
        torno(f,[(z+alto-.02,r1*1.14),(z+alto+.03,r1*1.14)],oro,n)
        torno(f,[(z,r0*.8),(z+alto,r1*.8)],'Moldura',n)
        for i in range(n):
            t, u = [2*pi*(i+q)/n+pi/n for q in (0.,1.)]
            def en(s, q, out=1.):
                r = (r0+(r1-r0)*q)*out
                return (r*(cos(t)*(1-s)+cos(u)*s),r*(sin(t)*(1-s)+sin(u)*s),z+alto*q)
            mat = tonos_[i%len(tonos_)]
            if arcos:
                borde = [en(.12,.07),en(.88,.07),en(.88,.6),en(.76,.8),en(.5,.93),en(.24,.8),en(.12,.6)]
                f.face(borde,mat)
                f.line([en(.2,.1,1.03),en(.2,.62,1.03),en(.5,.86,1.04),en(.8,.62,1.03),en(.8,.1,1.03)],.012,blanca,n=4)
            else:
                f.face([en(.1,.06),en(.9,.06),en(.9,.94),en(.1,.94)],mat)
            f.tube(en(0.,0.,1.04),en(0.,1.,1.04),.026,oro,n=5)
            f.lump(*en(0.,1.,1.12),.032,.032,.032,blanca,n=5,bands=2)
    cuerpo(.2,.5,.44,.62,8,(a,b))
    # Four crooks of light sweep outwards from the first storey and carry a star each.
    for i in range(4):
        t = pi*.5*i+pi/4
        u, v = cos(t), sin(t)
        linea_ = [(.48,.24),(.6,.5),(.62,.8),(.55,1.02),(.42,1.1),(.33,1.02),(.36,.93),(.43,.94)]
        f.line([(r*u,r*v,z) for r,z in linea_],.03,(c,e)[i%2],n=5)
        f.line([(1.07*r*u,1.07*r*v,z+.035) for r,z in linea_[:5]],.012,blanca,n=4)
        f.lump(.62*u,.62*v,.86,.05,.05,.05,blanca,n=6,bands=2)
    cuerpo(.86,.36,.3,.52,8,(c,a))
    for i in range(8):
        t = 2*pi*i/8
        f.face([(.4*cos(t-.12),.4*sin(t-.12),1.4),(.4*cos(t+.12),.4*sin(t+.12),1.4),(.5*cos(t),.5*sin(t),1.62)],(b,e)[i%2])
    cuerpo(1.42,.23,.18,.4,6,(e,b),False)
    torno(f,[(1.84,.19),(1.9,.12),(2.02,.05)],oro,8)
    # The shepherd's crook, and the rays behind it.
    gancho = [(0.,2.),(0.,2.34),(.03,2.46),(.12,2.52),(.21,2.46),(.22,2.36),(.15,2.31)]
    f.line([(x,0.,z) for x,z in gancho],.028,blanca,n=5)
    for i in range(9):
        t = pi*(i+.5)/9
        q = .5 if i%2 else .38
        f.beam((.1*cos(t),.02,2.06+.1*sin(t)),(q*cos(t),.02,2.06+q*sin(t)),.035,.02,(a,c,e)[i%3])
        f.lump(q*cos(t),.02,2.06+q*sin(t),.026,.026,.026,blanca,n=5,bands=2)


def gaiatas(rng):
    f = Frame('Gaiatas')
    for (x,d,h,turn),esquema,brillo in (((-2.75,-11.4,3.3,12.),('ámbar','rubí','turquesa','rosa'),('ff5a4a','ffa63c')),
                                     ((2.45,-13.4,2.8,-14.),('zafiro','violeta','esmeralda','ámbar'),('6a5cff','3fd0e0'))):
        g = f.child(x,d,.03,turn)
        gaiata(g,h,esquema,rng)
        for (u,v),tone in zip(((-1.,-1.1),(1.2,-.5)),brillo):
            g.light('Gaiatas',(u,v,.5),15.,.3,tone)
        # People stand around them in the evening.
        spots = []
        for i in range(8):
            a = 2*pi*i/8+rng.uniform(-.25,.25)
            r = rng.uniform(1.25,1.9)
            spots.append((x+r*cos(a),d+r*sin(a),.03,rng.randint(1,3)))
        gente('Plaza Mayor • gente',spots,rng)


def pavimento():
    """Plaza Mayor and Plaza Santa Clara: pale slabs in a frame of darker bands along the street grid."""
    f = Frame('Plaza Mayor',*plano(0.,0.),0.,rumbo)
    f.face([(-12.3,-17.4,.022),(1.2,-17.4,.022),(1.2,2.8,.022),(-12.3,2.8,.022)],'Losa clara')
    for i in range(7):
        e = -10.9+1.95*i
        f.face([(e-.1,-17.2,.028),(e+.1,-17.2,.028),(e+.1,2.6,.028),(e-.1,2.6,.028)],'Losa roja')
    for i in range(11):
        n = -16.9+1.95*i
        for k in range(6):
            e = -10.8+1.95*k
            f.face([(e,n-.1,.028),(e+1.75,n-.1,.028),(e+1.75,n+.1,.028),(e,n+.1,.028)],'Losa roja')
    # A star of bands around the foot of the tower.
    anillo(f,1.55,1.75,.034,'Losa gris',24)
    anillo(f,2.3,2.42,.034,'Losa gris',24)
    f.face([(-10.4,-21.9,.022),(1.4,-21.9,.022),(1.4,-17.6,.022),(-10.4,-17.6,.022)],'Losa clara')
    for n in (-21.6,-19.7,-17.9):
        f.face([(-10.2,n-.09,.028),(1.2,n-.09,.028),(1.2,n+.09,.028),(-10.2,n+.09,.028)],'Losa gris')


def plaza(rng):
    """Palms, café tables, lamps and people on both squares."""
    f = Frame('Plaza Mayor • vida')
    for e,n in ((-11.6,.6),(-11.6,-3.1),(-11.6,-6.8),(-11.6,-10.4),(.4,-15.4),(-8.8,-20.2),(-5.9,-20.9),(-3.1,-20.9),(-.2,-20.2)):
        g = f.child(*plano(e,n),.02)
        torno(g,[(0.,.34),(.13,.34)],'Piedra clara',12)
        g.child(name='Terrace flowers • plazas').lump(0.,0.,.15,.27,.27,.08,rng.choice(('Ficus 4','Flor 0','Ficus 5','Flor 2')),rng,n=7,bands=3)
        palmera(g,rng.uniform(1.75,2.25),rng)
    for i in range(12):
        e, n = -10.3+1.15*(i%2), -11.6+1.2*(i//2)
        sombrilla(f.child(*plano(e+rng.uniform(-.1,.1),n),.025,rng.uniform(0.,360.)),.4,('Moldura','Rojo','Moldura','Azul')[(i//4)%4])
    for i in range(6):
        e, n = -8.1+1.15*i, -18.7
        if -5.4 < e < -3.:
            continue
        sombrilla(f.child(*plano(e,n),.025,rng.uniform(0.,360.)),.38,('Verde','Moldura')[i%2])
    for e,n,a in ((-7.6,-5.4,90.),(-7.6,-9.6,90.),(-6.4,-1.,0.),(-3.4,-1.,0.),(-6.,-11.6,0.),(-2.4,-11.4,0.),(-7.4,-20.,0.),(-1.6,-20.,0.)):
        banco(f.child(*plano(e,n),.025,a+rumbo),.66)
    for e,n in ((-8.6,-2.),(-8.6,-9.2),(-1.2,-9.8),(-6.6,-12.6),(-9.4,-17.),(-7.3,-21.2),(-1.4,-21.2),(-5.2,1.4)):
        farola(f.child(*plano(e,n),.025,rng.uniform(0.,90.)),1.2,2,watts=22.)
    def libre(e, n):
        x, d = plano(e,n)
        return hypot(e,n) > 1.9 and hypot(x+2.75,d+11.4) > 1.2 and hypot(x-2.35,d+13.6) > 1.1
    gente('Plaza Mayor • gente',[(*plano(e,n),.028,rng.randint(1,3)) for e,n in ((rng.uniform(-8.4,.9),rng.uniform(-13.,2.2)) for _ in range(64)) if libre(e,n)],rng)
    gente('Plaza Santa Clara • gente',[(*plano(rng.uniform(-9.4,.8),rng.uniform(-21.3,-18.2)),.028,rng.randint(1,3)) for _ in range(17)],rng)
    # Pigeons keep to the edge of the slabs around the tower.
    for i in range(26):
        a, r = rng.uniform(0.,2*pi), rng.uniform(1.9,3.4)
        g = f.child(r*cos(a),torre_d+r*sin(a),.03,rng.uniform(0.,360.))
        g.lump(0.,0.,.045,.055,.028,.03,rng.choice(('Zinc','Zinc','Blanco')),n=5,bands=2)
        g.lump(.05,0.,.085,.02,.018,.02,'Zinc',n=4,bands=2)


# --- The old town ----------------------------------------------------------------------------

ronda = -21.2                                  # the avenue around the old town runs north and south, this far west of the tower
acera_villa, acera_huerta = ronda+2.1, ronda-1.8
calle = curva([(-.6,-22.2),(-.3,-26.),(.3,-31.6),(.8,-36.),(1.15,-39.6)],.45)             # the street that leads from the viewer to the square


def recta(e0, n0, e1, n1):
    """A rectangle of the plan as an outline in the frame."""
    return [plano(e0,n0),plano(e1,n0),plano(e1,n1),plano(e0,n1)]


def al_lado(loop, lado, hueco):
    """Keep the part of a block on one side of the street (-1 left, 1 right)."""
    for (a,b,_),(c,e,_) in zip(calle[::9],calle[9::9]):
        n = hypot(c-a,e-b)
        # Points to the right of the line have x*u + d*v > w.
        u, v = -(e-b)/n, (c-a)/n
        w = a*u+b*v
        loop = corta(loop,-lado*u,-lado*v,-lado*w-hueco) if len(loop) > 2 else loop
    return loop


def cuadras(e0, n0, e1, n1, pe, pn, rng, paso=1.35):
    """Blocks between streets that run north and south, east and west."""
    ne, nn = max(1,round((e1-e0+paso)/pe)), max(1,round((n1-n0+paso)/pn))
    we, wn = (e1-e0+paso)/ne, (n1-n0+paso)/nn
    out = []
    for i in range(ne):
        for j in range(nn):
            o = [rng.uniform(-.16,.16) for _ in range(4)]
            out.append(recta(e0+we*i+o[0]*(i > 0),n0+wn*j+o[1]*(j > 0),e0+we*(i+1)-paso+o[2]*(i < ne-1),n0+wn*(j+1)-paso+o[3]*(j < nn-1)))
    return out


def barrios(rng):
    """All blocks of the scene's own houses as (name, outline, range of storeys, close to the viewer)."""
    out = []
    # Between the avenue, the park and the square, on both sides of the street.
    for q in cuadras(acera_villa,-30.6,-12.2,-15.,9.6,7.2,rng):
        out += [('Calle Mayor',al_lado(q,s,1.32),(2,2,3) if s < 0 else (2,3,3),True) for s in (-1,1)]
    for q in cuadras(acera_villa,-69.,-10.6,-31.9,5.8,7.4,rng):
        out.append(('Calle Enmedio',al_lado(q,1,1.32),(2,3,3,4),True))
    for q in cuadras(-9.4,-60.,17.,-23.6,7.,7.6,rng):
        out.append(('Santa Clara',q,(2,2,3) if centro(q)[0] < 13. else (3,4,4,5),True))
    # South of the co-cathedral, beyond a small square with orange trees.
    for q in cuadras(5.6,-21.8,21.,-11.6,7.,5.2,rng):
        out.append(('Plaza de la Hierba',q,(2,2,3) if centro(q)[0] < 17. else (3,3,4),True))
    # Behind the town hall, the tower and the co-cathedral.
    for q in cuadras(-12.4,8.3,1.,15.,6.4,6.4,rng):
        out.append(('Calle Alloza',q,(3,3,4),False))
    for q in cuadras(15.8,-9.8,22.,-1.2,6.,4.6,rng):
        out.append(('Calle Caballeros',q,(2,3,3),True))
    for q in cuadras(2.4,.2,22.,12.6,6.2,5.6,rng):
        out.append(('Calle Caballeros',q,(2,3,3,4),False))
    for q in cuadras(acera_villa,5.6,-13.8,22.,7.2,6.4,rng):
        out.append(('Calle Zaragoza',q,(3,4,5),True))
    return [(name,loop,pisos,cerca) for name,loop,pisos,cerca in out if len(loop) > 2 and area(loop) > 3.]


def casco(rng):
    """Painted houses with washing and pots on their terraces, some with clay tiles."""
    homes = []
    for name,loop,pisos,cerca in barrios(rng):
        for solar in solares(loop,rng,8.4,False):
            solar = limpia(encoge(solar,.012),.5)
            if not solar or area(solar) < 1.7 or flaco(solar,.55):
                continue
            x, d = centro(solar)
            alero = .64*rng.choice(pisos)+rng.uniform(.04,.28)
            if not en_cuadro(x,d,alero,5.5,1.15):
                continue
            homes.append((name,solar,alero,rng.choice(tonos+tonos[1:6]),cerca))
            marca(solar,alero)
    print('CASAS',len(homes),flush=True)
    for name,solar,alero,tono,cerca in homes:
        x, d = centro(solar)
        casa(Frame('Casco antiguo • '+name),solar,alero,Random(round(97*x+13*d)),tono,cerca and en_cuadro(x,d,alero,-.4),True if name == 'Calle Mayor' and x < 4. else None)


def suelo():
    """Paved ground under the town. It ends at the avenue, and where the distant city begins."""
    f = Frame('Road bed')
    def tablero(e0, n0, e1, n1, mat, z):
        """A floor in squares, so its haze and its light change gradually."""
        ne, nn = max(1,round((e1-e0)/4.)), max(1,round((n1-n0)/4.))
        for i in range(ne):
            for j in range(nn):
                q = recta(e0+(e1-e0)*i/ne,n0+(n1-n0)*j/nn,e0+(e1-e0)*(i+1)/ne,n0+(n1-n0)*(j+1)/nn)
                if any(en_cuadro(*p,0.,6.) for p in q):
                    f.face([(*p,z) for p in q],mat)
    tablero(ronda+1.3,-75.,22.8,13.4,'Losa',0.)
    tablero(ronda+1.3,13.4,1.8,23.,'Losa',0.)


def avenida(rng):
    """The avenue around the old town: two lanes, the reserved track of the guided trolleybus with its painted double line, trees and masts."""
    f = Frame('Avenida • calzada',*plano(0.,0.),0.,rumbo)
    n0, n1 = -76., 30.
    def franja(e0, e1, z, mat, paso=6.):
        m = round((n1-n0)/paso)
        for i in range(m):
            a, b = n0+(n1-n0)*i/m, n0+(n1-n0)*(i+1)/m
            if en_cuadro(*plano(ronda,.5*(a+b)),0.,7.):
                f.face([(e0,a,z),(e1,a,z),(e1,b,z),(e0,b,z)],mat)
    franja(ronda-1.3,ronda+.12,.012,'Asfalto')
    franja(ronda+.12,ronda+1.3,.014,'Plataforma')
    for e0,e1 in ((ronda+1.3,acera_villa),(acera_huerta,ronda-1.3)):
        franja(e0,e1,.05,'Acera')
        m = round((n1-n0)/6.)
        for i in range(m):
            a, b = n0+(n1-n0)*i/m, n0+(n1-n0)*(i+1)/m
            if en_cuadro(*plano(ronda,.5*(a+b)),0.,7.):
                e, s = (e0,1) if e0 > ronda else (e1,-1)
                f.face([(e,a,.0),(e,b,.0),(e,b,.056),(e,a,.056)][::-s],'Piedra clara')
                f.face([(e,a,.056),(e+.07*s,a,.056),(e+.07*s,b,.056),(e,b,.056)][::s],'Piedra clara')
    for i in range(18):
        a, b = n0+(n1-n0)*i/18., n0+(n1-n0)*(i+1)/18.
        if en_cuadro(*plano(ronda,.5*(a+b)),0.,7.):
            f.face([(acera_huerta,b,-.2),(acera_huerta,a,-.2),(acera_huerta,a,.05),(acera_huerta,b,.05)],'Piedra gastada')
    franja(ronda+.09,ronda+.15,.02,'Blanco')
    # The double broken line that the camera of the bus follows.
    n = n0
    while n < n1:
        if en_cuadro(*plano(ronda,n),0.,2.):
            for e in (ronda+.66,ronda+.76):
                f.face([(e-.022,n,.021),(e+.022,n,.021),(e+.022,n+.32,.021),(e-.022,n+.32,.021)],'Blanco')
            f.face([(ronda-.62,n,.019),(ronda-.57,n,.019),(ronda-.57,n+.3,.019),(ronda-.62,n+.3,.019)],'Blanco')
        n += .56
    # Zebra crossings where the street and the lane through the groves meet the avenue.
    cruce = (ronda*cb-1.25)/sb
    for c in (cruce,-15.):
        for i in range(9):
            e = ronda-1.2+.3*i
            f.face([(e,c-.42,.024),(e+.16,c-.42,.024),(e+.16,c+.42,.024),(e,c+.42,.024)],'Blanco')
    vida_ = Frame('Avenida • arbolado')
    luces = Frame('Avenida • postes')
    for i in range(38):
        n = n0+1.4+2.8*i
        if abs(n-cruce) < 1.5 or not en_cuadro(*plano(ronda,n),0.,2.4) or -5.6 < n-(ronda*cb+4.9)/sb < 2.6:
            continue
        g = vida_.child(*plano(ronda-1.56,n),.05)
        if i%2:
            palmera(g,rng.uniform(1.7,2.2),rng)
        g.box(0.,0.,.004,.36,.36,.012,'Tierra roja')
        if not i%2:
            arbol(g,'Plane trees • avenida','Ficus',rng.uniform(1.25,1.5),rng.uniform(.5,.6),rng,7,.8)
        # Masts carry the lamps and the two wires of the trolleybus.
        if i%2:
            h = luces.child(*plano(ronda+1.5,n),.05,rumbo)
            h.tube((0.,0.,0.),(0.,0.,1.5),.034,'Verde botella',.024,n=6)
            h.line([(0.,0.,1.24),(-.5,0.,1.29),(-.98,0.,1.27)],.016,'Verde botella',n=4)
            h.line([(0.,0.,1.46),(-.18,0.,1.56),(-.36,0.,1.55)],.018,'Verde botella',n=4)
            h.lump(-.4,0.,1.52,.09,.055,.03,'Farol',n=7,bands=2)
            if en_cuadro(*plano(ronda,n),0.,-1.):
                h.light('Avenida',(-.42,0.,1.44),19.,.12,'ffc27c')
    for e in (ronda+.62,ronda+.8):
        pts = []
        for i in range(19):
            n = n0+1.4+2.8*(2*i+1)
            pts += [(*plano(e,n),1.305),(*plano(e,n+2.8),1.28)]
        luces.line([p for p in pts if en_cuadro(*p[:2],0.,4.)],.0085,'Hierro',n=3)
    # Traffic.
    cerca_ = Frame('Avenida • tráfico')
    for i in range(30):
        n = n0+1.2+3.4*i+rng.uniform(-.7,.7)
        if rng.random() < .34 or abs(n-cruce) < 1.6 or not en_cuadro(*plano(ronda,n),0.,1.):
            continue
        lado = rng.random() < .5
        coche(cerca_.child(*plano(ronda-(.95 if lado else .27),n),.014,rumbo+(-90. if lado else 90.)),.8,rng.choice(pinturas),rng.random() < .2)
    n = (ronda*cb+4.9)/sb
    g = cerca_.child(*plano(ronda+.7,n),.016,rumbo-90.)
    g.x, g.d, g.z = 1.12*g.x, 1.12*g.d, 1.12*g.z
    trolebus(g)
    for m in (n+15.,n-22.):
        parada(cerca_.child(*plano(ronda+1.72,m),.05,rumbo-90.),rng)
    gente('Avenida • gente',[(*plano(rng.choice((ronda+1.72,ronda-1.62)),rng.uniform(-62.,18.)),.055,rng.randint(1,2)) for _ in range(54)],rng)


def trolebus(f):
    """The guided trolleybus: a long white and blue articulated bus with two poles on its roof, nose towards +x."""
    azul, blanco = 'Azul tranvía', 'Blanco'
    for x0,x1 in ((-1.62,.12),(.3,1.72)):
        w = x1-x0
        c = .5*(x0+x1)
        f.box(c,0.,.13,w,.44,.14,azul)
        f.box(c,0.,.225,w,.45,.06,blanco)
        f.box(c,0.,.35,w-.03,.435,.2,ventanas[3])
        f.box(c,0.,.485,w,.45,.08,blanco)
        f.box(c,0.,.54,w*.8,.32,.05,'Zinc claro')
        m = 5
        for i in range(m+1):
            f.box(x0+.02+(w-.04)*i/m,0.,.35,.035,.448,.2,blanco if i in (0,m) else 'Negro')
        for s in (-1,1):
            f.box(c+.12*w,s*.224,.3,.19,.012,.36,azul)
            f.box(c+.12*w,s*.229,.34,.14,.012,.24,ventanas[5])
    for i in range(4):
        f.box(.15+.04*i,0.,.31,.022,.42-.03*(i%2),.42,'Fuelle')
    # A sloping glass nose, lights and a lit line sign without words.
    f.prism([(1.7,.1),(1.93,.12),(1.95,.27),(1.7,.27)],-.215,.43,azul)
    f.prism([(1.7,.27),(1.95,.27),(1.84,.46),(1.7,.46)],-.21,.42,'Cristal')
    f.prism([(1.7,.46),(1.84,.46),(1.78,.525),(1.7,.525)],-.215,.43,blanco)
    f.box(1.84,0.,.49,.02,.3,.045,'Farol')
    for s in (-1,1):
        f.box(1.945,s*.15,.2,.02,.08,.045,'Bombilla')
        f.box(-1.63,s*.17,.2,.015,.05,.07,'Luz roja')
        for x in (-1.2,-.36,.66,1.36):
            f.tube((x,s*.17,.085),(x,s*.232,.085),.088,'Goma',n=9)
            f.tube((x,s*.2,.085),(x,s*.236,.085),.04,'Zinc claro',n=7)
        f.tube((.06,s*.07,.56),(-1.26,s*.09,1.17),.011,'Hierro',n=4)
    f.box(.06,0.,.575,.2,.26,.04,'Hierro')


def parada(f, rng):
    """A glass shelter with a bench."""
    for x in (-.66,.66):
        for d in (-.13,.13):
            f.tube((x,d,0.),(x,d,.62),.014,'Inox',n=4)
    f.box(0.,0.,.64,1.5,.42,.035,'Zinc claro')
    f.box(0.,.14,.35,1.28,.012,.42,ventanas[2])
    f.box(0.,.06,.15,.9,.12,.03,'Madera')
    f.box(.76,0.,.36,.05,.26,.6,'Azul tranvía')
    f.box(.79,0.,.36,.012,.2,.44,'Esfera')
    for x in (-.4,.1,.36):
        persona(f.child(x,-.12,0.,rng.uniform(0.,360.)),rng)


def calle_mayor(rng):
    """The street from the avenue up to the tower: slabs, café tables, lamps, bulbs and festival arches of light."""
    f = Frame('Calle Mayor')
    cinta_suelo(f,calle,-1.22,1.22,.016,'Losa clara')
    for r in (-.86,.86):
        cinta_suelo(f,calle,r-.05,r+.05,.026,'Losa roja')
    cinta_suelo(f,calle,-.13,.13,.026,'Losa gris')
    luces = Frame('Calle Mayor • luces')
    for i,p in enumerate(calle):
        s = 1 if i%16 < 8 else -1
        if i%8 == 5:
            farola(luces.child(*junto(p,1.02*s),.02,degrees(p[2])),1.05,1,luz=True,watts=17.)
        if i%9 == 5 and p[1] > -38.:
            # A festival arch: two slim posts and three curls of bulbs across the street.
            g = luces.child(p[0],p[1],.02,degrees(p[2])+90.)
            for e in (-1,1):
                g.tube((e*1.14,0.,0.),(e*1.14,0.,1.86),.02,'Blanco',n=4)
            arco_ = [(-1.14*cos(pi*k/14),0.,1.86+.34*sin(pi*k/14)) for k in range(15)]
            g.line(arco_,.014,'Blanco',n=4)
            for k,(x,_,z) in enumerate(arco_):
                g.lump(x,0.,z,.036,.036,.036,('Gaiata ámbar','Gaiata blanca','Gaiata turquesa')[k%3],n=5,bands=2)
            for e in (-1,0,1):
                q = .24 if e else .31
                for k in range(9):
                    a = 2*pi*k/9
                    g.lump(.62*e+q*cos(a),0.,1.86+(.02 if e else .1)+q*.72*sin(a),.027,.027,.027,('Gaiata rosa','Gaiata blanca')[k%2] if e else ('Gaiata ámbar','Gaiata zafiro')[k%2],n=5,bands=2)
        if i%6 == 1 and p[1] < -24.:
            g = f.child(*junto(p,-.94*s),.02)
            if i%12 == 1:
                sombrilla(g,.32,('Moldura','Verde','Rojo')[(i//6)%3])
            else:
                maceta(g,.12,rng)
    gente('Calle Mayor • gente',[(*junto(p,rng.uniform(-.8,.8)),.03,rng.randint(1,3)) for p in calle if rng.random() < .5],rng)


def callejeo(rng):
    """People and lamps in the side streets that open towards the viewer, orange trees by the co-cathedral."""
    f = Frame('Callejeo')
    for e,n in ((3.6,-11.3),(5.2,-10.7),(7.2,-10.7),(9.2,-10.7),(11.2,-10.7),(3.,-13.6),(3.,-16.)):
        g = f.child(*plano(e,n))
        torno(g,[(0.,.26),(.1,.26)],'Piedra clara',8)
        naranjo(g.child(0.,0.,.08),1.15,rng,'Courtyard trees • plaza de la Hierba',.42)
    for e,n in ((4.4,-12.),(2.4,-18.6),(10.4,-10.4)):
        farola(f.child(*plano(e,n)),1.1,1,watts=18.)
    spots = []
    for _ in range(420):
        x, d = rng.uniform(-16.,20.), rng.uniform(-56.,6.)
        e, n = brujula(x,d)
        if len(spots) < 40 and e > acera_villa+.4 and altura(x,d) < 0. and visto(x,d,.2) and not (-13. < e < 1.4 and -22. < n < 3.) and not (e < -11. and -14. < n < 5.):
            spots.append((x,d,.01,rng.randint(1,2)))
    gente('Callejeo • gente',spots,rng)


# --- Orange groves ---------------------------------------------------------------------------

camino = curva([(1.5,-43.),(2.1,-47.),(2.5,-53.),(2.1,-60.),(1.4,-72.)],.45)               # the lane through the groves
alqueria_e, alqueria_n = -30.9, -27.4          # the farmhouse among the orange trees


def naranjo(f, h, rng, name='Orchards • naranjos', ancho=.52, hojas=40, frutos=12, fruta='Fruta'):
    """A round, dense orange tree. Its fruit sits in the outer leaves, all around the crown."""
    r = ancho*h*rng.uniform(.93,1.08)
    zc, rz = .57*h, .43*h
    f.tube((0.,0.,-.02),(0.,0.,.34*h),.05*h**.7,'Corteza',n=5)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    tono = rng.choice((0,0,1))
    crown.lump(0.,0.,zc,.9*r,.9*r,.92*rz,'Naranjo %d'%(1+tono),rng,n=8,bands=4)
    giro = rng.uniform(0.,2*pi)
    for i in range(hojas):
        a, v = giro+2.39996*i, 1.86*(i+.5)/hojas-.86
        s = sqrt(max(0.,1.-v*v))
        p = .84*r*s*cos(a),.84*r*s*sin(a),zc+.86*rz*v
        size = r*rng.uniform(.3,.44)
        leaf(crown,p,size,.7*size,a+rng.uniform(-.9,.9),rz*(.3*v+rng.uniform(-.1,.2)),'Naranjo %d'%min(6,max(1,round(2.7+1.8*v+tono+rng.uniform(-.8,.9)))))
    for i in range(frutos):
        a, v = giro+1.1+2.39996*i, rng.uniform(-.5,.75)
        s = sqrt(1.-v*v)
        crown.lump(1.04*r*s*cos(a),1.04*r*s*sin(a),zc+1.02*rz*v,.05,.05,.05,fruta,n=5,bands=2)
    crown.finish_crown(first)


def huertos(rng):
    """Squares of orange trees between ditches, farm tracks and cypress hedges, on red earth."""
    tierra = Frame('Worked earth')
    pe, pn = 8.4, 9.4
    e1 = acera_huerta-.95
    borde = lambda x, d: interpola(sorted((b,a) for a,b,_ in camino),d)
    arboles, setos, obra = Frame('Huerto • troncos'), Frame('Huerto • setos'), Frame('Huerto • acequias')
    casa_x, casa_d = plano(alqueria_e,alqueria_n)
    total = 0
    for i in range(6):
        for j in range(12):
            a, b = e1-pe*(i+1)+1.05, e1-pe*i
            c, d = -76.+pn*j, -76.+pn*(j+1)-1.05
            q = recta(a,c,b,d)
            if not any(en_cuadro(*p,0.,2.4) for p in q+[centro(q)]):
                continue
            limones, joven = (3*i+j)%7 == 4, (i+3*j)%11 == 5
            # Earth in a raised bed, darker where it has just been watered.
            tierra.face([(*p,.03) for p in q],'Tierra roja')
            for p,r in zip(q,q[1:]+q[:1]):
                tierra.face([(*p,-.06),(*r,-.06),(*r,.03),(*p,.03)],'Tierra')
            for k in range(9):
                n = c+(d-c)*(k+.5)/9.
                tierra.face([(*plano(a+.2,n-.12),.036),(*plano(b-.2,n-.12),.036),(*plano(b-.2,n+.12),.036),(*plano(a+.2,n+.12),.036)],'Tierra')
            for u in range(8):
                for v in range(9):
                    e, n = a+(b-a)*(u+.5)/8.+rng.uniform(-.04,.04), c+(d-c)*(v+.5)/9.+rng.uniform(-.04,.04)
                    x, y = plano(e,n)
                    if not en_cuadro(x,y,.6,.5) or abs(x-borde(x,y)) < 1.1 and y < -40. or hypot((x-casa_x)/3.7,(y-casa_d)/3.) < 1. or rng.random() < .025:
                        continue
                    cerca = y < -24.
                    naranjo(arboles.child(x,y,.03),rng.uniform(.68,.82)*(.62 if joven else 1.),rng,hojas=(28 if joven else 40) if cerca else 26,frutos=(5 if joven else 13) if cerca else 9,fruta='Limón' if limones else 'Fruta')
                    total += 1
            # A clipped row of cypresses breaks the wind on the north side of some squares.
            if (i+2*j)%3 == 0:
                for k in range(20):
                    x, y = plano(a+(b-a)*(k+.5)/20.,d+.3)
                    if en_cuadro(x,y,.6,.4) and abs(x-borde(x,y)) > 1.2 and hypot((x-casa_x)/3.7,(y-casa_d)/3.) > 1.:
                        cipres_bajo(setos.child(x,y),rng.uniform(.95,1.2),rng)
            # Concrete ditches lead water along two sides.
            for p,r in ((plano(b+.42,c),plano(b+.42,d)),) if i else ():
                acequia(obra,p,r)
    print('NARANJOS',total,flush=True)
    # The ditch along the avenue, and the ground between the squares.
    for j in range(24):
        p, r = plano(acera_huerta-.42,-76.+4.4*j), plano(acera_huerta-.42,-76.+4.4*(j+1))
        if en_cuadro(*p,0.,6.) and abs(p[0]-1.6) > 2.4:
            acequia(obra,p,r,.2)
    suelo_ = Frame('Farm parcels')
    for i in range(16):
        for j in range(27):
            q = recta(acera_huerta-4.*(i+1),-78.+4.*j,acera_huerta-4.*i,-78.+4.*(j+1))
            if any(en_cuadro(*p,0.,6.) for p in q):
                suelo_.face([(*p,-.045) for p in q],'Camino')
    cinta = Frame('Camino de los huertos')
    for p,q in zip(camino,camino[1:]):
        quad = [junto(p,-.66),junto(p,.66),junto(q,.66),junto(q,-.66)]
        cinta.face([(*r,.043) for r in quad],'Camino')
        cinta.face([(*r,.0475) for r in (junto(p,-.09),junto(p,.09),junto(q,.09),junto(q,-.09))],'Hierba')
        for s in (-1,1):
            a, b = junto(p,.66*s), junto(q,.66*s)
            cinta.face([(*a,-.05),(*b,-.05),(*b,.043),(*a,.043)][::s],'Tierra')


def cipres_bajo(f, h, rng):
    crown = f.child(name='Orchards • setos')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,.5*h,.24,.24,.52*h,'Ciprés 1',rng,n=6,bands=4)
    for i in range(12):
        a, t = 2.39996*i+rng.random(), (i+.5)/12.
        p = .2*cos(a)*(1.2-.8*t),.2*sin(a)*(1.2-.8*t),h*(.1+.78*t)
        leaf(crown,p,.12,.1,a,.2*h,'Ciprés %d'%rng.choice((1,2,2,3,4)))
    crown.finish_crown(first)


def acequia(f, p, q, w=.16):
    """An irrigation ditch: water between two low concrete lips."""
    g, l = pared(f,p,q)
    g.face([(-l*.5,-w*.5,.01),(l*.5,-w*.5,.01),(l*.5,w*.5,.01),(-l*.5,w*.5,.01)],'Acequia')
    for s in (-1,1):
        g.box(0.,s*(w*.5+.035),.025,l,.07,.1,'Hormigón')


def alqueria(rng):
    """A white farmhouse with a clay roof, a vine-covered porch, a palm, a water tank and crates full of oranges."""
    x, d = plano(alqueria_e,alqueria_n)
    f = Frame('Alquería',x,d,0.,rumbo-8.)
    f.face([(-3.6,-2.7,.045),(3.5,-2.7,.045),(3.5,2.5,.045),(-3.6,2.5,.045)],'Arena')
    for a,b in (((-3.6,-2.7),(3.5,-2.7)),((3.5,-2.7),(3.5,2.5)),((3.5,2.5),(-3.6,2.5)),((-3.6,2.5),(-3.6,-2.7))):
        f.face([(*a,-.06),(*b,-.06),(*b,.045),(*a,.045)],'Tierra')
    def cuerpo(x0, x1, d0, d1, alto, teja, hastiales=(1,3)):
        loop = [(x0,d0),(x1,d0),(x1,d1),(x0,d1)]
        lines = lados(loop)
        rising = [i for i in range(4) if i not in hastiales]
        for i,(a,b) in enumerate(zip(loop,loop[1:]+loop[:1])):
            crest = [(p,q,alto+.36*h) for p,q,h in hastial(lines,rising,a,b)] if i in hastiales else []
            f.face([(*a,0.),(*b,0.),(*b,alto),*reversed(crest),(*a,alto)],'Cal')
        tejado(f,loop,alto,.36,hastiales,teja,.1)
        marca([mundo(f,*p) for p in loop],alto+.3)
    cuerpo(-1.7,1.5,-.2,1.75,1.36,tejas[2])
    cuerpo(1.5,2.9,.1,1.6,.78,tejas[1])
    f.box(-.95,.95,2.,.24,.24,.5,'Cal')
    f.box(-.95,.95,2.27,.32,.32,.05,'Barro')
    g = f.child(-.1,-.2)
    arco(g.child(-.1,0.,.04),.44,.46,.2,.05,'Piedra clara','Puerta',8)
    for u,z,w,h in ((-1.1,.3,.24,.36),(.95,.3,.24,.36),(-1.1,.86,.2,.3),(-.1,.88,.2,.3),(.95,.86,.2,.3)):
        ventana(g,u,z,w,h,rng,'Piedra clara','Persiana verde')
    g = f.child(-1.7,.8,0.,-90.)
    ventana(g,.2,.8,.2,.3,rng,'Piedra clara','Persiana verde')
    g = f.child(2.2,.1)
    panel(g,0.,-.01,.32,.62,.6,'Persiana verde')
    # The porch, shaded by a vine and a bougainvillea.
    for u in (-1.6,-.5,.6,1.45):
        f.box(u,-1.05,.45,.07,.07,.9,'Cal')
    f.box(-.07,-1.05,.92,3.3,.07,.06,'Madera')
    for i in range(12):
        f.box(-1.62+3.1*i/11.,-.62,.955,.05,1.,.03,'Tablas')
    vid = f.child(name='Bougainvillea • alquería')
    flor = ['Flor %d'%i for i in range(4)]
    for i in range(7):
        vid.spray(-1.5+.36*i,-.66+rng.uniform(-.3,.3),1.02,.26,.26,.13,'Ficus %d'%rng.randint(3,5),rng,n=5)
    for z,x_ in ((.4,-1.66),(.8,-1.62),(1.1,-1.5),(1.,-1.1)):
        vid.spray(x_,-.98,z,.22,.2,.24,flor[rng.randint(0,2)],rng,n=5,shades=flor)
    f.box(.3,-.75,.24,.62,.3,.03,'Madera')
    for u in (0.,.6):
        f.box(u,-.75,.12,.05,.26,.24,'Madera')
    palmera(f.child(-2.6,.9,.04),2.5,rng)
    cipres(f.child(3.1,2.,.04),2.3,rng)
    cipres(f.child(2.55,2.15,.04),2.,rng)
    # Water tank, tractor with a trailer, crates.
    f.box(-2.7,-1.5,.17,1.3,.9,.34,'Hormigón')
    f.box(-2.7,-1.5,.345,1.1,.7,.02,'Acequia')
    t = f.child(1.4,-2.,.045,12.)
    t.box(.1,0.,.24,.46,.17,.15,'Rojo')
    t.box(-.2,0.,.32,.18,.2,.1,'Rojo')
    t.box(-.2,0.,.56,.24,.26,.03,'Rojo')
    for s in (-1,1):
        for u in (-.28,-.1):
            t.tube((u,s*.1,.36),(u,s*.1,.56),.012,'Negro',n=4)
        t.tube((-.2,s*.1,.17),(-.2,s*.2,.17),.17,'Goma',n=10)
        t.tube((.24,s*.08,.1),(.24,s*.15,.1),.1,'Goma',n=8)
        t.tube((-.98,s*.14,.09),(-.98,s*.2,.09),.09,'Goma',n=8)
    t.box(-.95,0.,.2,.86,.42,.05,'Madera')
    t.box(-.44,0.,.18,.2,.04,.03,'Negro')
    cajas = [(1.4+.98*cos(radians(192.))+u*.27*cos(radians(12.))-v*.2*sin(radians(12.)),-2.+.98*sin(radians(192.))+u*.27*sin(radians(12.))+v*.2*cos(radians(12.)),.27) for u in (-1,0,1) for v in (-.5,.5)]
    cajas += [(-.9+.26*i,-1.6,.045) for i in range(4)]+[(-.78+.26*i,-1.6,.2) for i in range(3)]
    for x_,d_,z in cajas:
        f.box(x_,d_,z+.06,.23,.18,.12,'Tablas')
        for k in range(5):
            f.lump(x_+rng.uniform(-.07,.07),d_+rng.uniform(-.05,.05),z+.13,.04,.04,.034,'Fruta',n=5,bands=2)
    for u,v in ((-.2,-1.9),(.55,-1.5),(-2.1,-.4),(2.7,-1.1)):
        persona(f.child(u,v,.045,rng.uniform(0.,360.)),rng)
    f.light('Alquería',(-.1,-.8,.8),15.,.14,'ffc27c')
    f.light('Alquería',(1.5,-1.5,1.),9.,.14,'ffc27c')


def camino_vida(rng):
    """Cyclists, walkers and a small van on the lane between the trees."""
    f = Frame('Camino de los huertos • vida')
    p = camino[24]
    x, d = junto(p,.36)
    coche(f.child(x,d,.056,degrees(p[2])+180.),.82,'Blanco',True)
    gente('Camino de los huertos • gente',[(*junto(camino[i],s),.058,k) for i,s,k in ((8,-.45,2),(15,.4,1),(36,-.4,3))],rng)
    for i,s in ((4,-1.2),(4,1.2)):
        cipres(f.child(*junto(camino[i],s),0.),2.2,rng)
    # Pickers with ladders among the first rows.
    for e,n in ((-28.2,-23.4),(-29.6,-45.2),(-31.2,-20.1)):
        g = f.child(*plano(e,n),.03,rng.uniform(0.,360.))
        for s in (-1,1):
            g.tube((s*.09,-.2,0.),(s*.05,.08,.74),.012,'Tablas',n=4)
        for k in range(5):
            g.box(0.,-.17+.055*k,.1+.13*k,.16,.02,.015,'Tablas')
        persona(g.child(.3,-.2),rng)
        g.box(-.3,-.24,.06,.24,.18,.12,'Tablas')
        for k in range(5):
            g.lump(-.3+rng.uniform(-.07,.07),-.24+rng.uniform(-.05,.05),.135,.04,.04,.034,'Fruta',n=5,bands=2)


# --- Ribalta park and the bullring --------------------------------------------------------------

quiosco_e, quiosco_n = -15.7, -8.4
ruedo = -10.6, 12.6                            # the middle of the bullring in the frame


def parque(rng):
    """Ribalta park: palms and pines around the bandstand, clipped beds and sandy walks."""
    e0, n0, e1, n1 = acera_villa+.1, -13.4, -12.9, 4.6
    f = Frame('Parque Ribalta',*plano(0.,0.),0.,rumbo)
    prisma(f,[(e0,n0),(e1,n0),(e1,n1),(e0,n1)],-.05,.05,'Piedra clara','Arena')
    ce, cn = quiosco_e, quiosco_n
    # Beds of lawn around a round place, bordered by low hedges.
    camas = []
    for a,b,c,d in ((e0+.6,n0+.6,ce-1.9,cn+1.4),(ce+1.75,n0+.6,e1-.4,cn+2.2),(e0+.6,cn+2.6,ce-1.2,cn+6.8),(ce,cn+3.3,e1-.5,cn+7.),(e0+.6,cn+7.9,ce-.6,n1-.5),(ce+.6,cn+8.,e1-.5,n1-.5)):
        if c-a < .4 or d-b < .4:
            continue
        camas.append((a,b,c,d))
        prisma(f,[(a,b),(c,b),(c,d),(a,d)],.0,.085,'Piedra gastada','Césped')
        seto = f.child(name='Clipped hedges • Ribalta')
        for u,v,w,l in ((.5*(a+c),b+.12,c-a-.1,.16),(.5*(a+c),d-.12,c-a-.1,.16),(a+.12,.5*(b+d),.16,d-b-.4),(c-.12,.5*(b+d),.16,d-b-.4)):
            m = max(1,round(max(w,l)/.3))
            for k in range(m):
                t = (k+.5)/m-.5
                seto.lump(u+(w*t if w > l else 0.),v+(l*t if l > w else 0.),.17,.17 if w > l else .1,.1 if w > l else .17,.12,'Ficus %d'%rng.choice((2,3,3,4)),rng,n=6,bands=3)
    for a,b,c,d in camas:
        for _ in range(max(3,round((c-a)*(d-b)/2.7))):
            e, n = rng.uniform(a+.5,c-.5) if c-a > 1.1 else .5*(a+c), rng.uniform(b+.5,d-.5) if d-b > 1.1 else .5*(b+d)
            g = f.child(e,n,.08)
            (x,y), (u,v) = mundo(f,e,n), mundo(f,ce,cn)
            if hypot(e-ce,n-cn) < 2.7 or abs(x-u) < 1.7 and v-7. < y < v:
                continue                        # the view of the bandstand stays open
            k = rng.random()
            if k < .55:
                palmera(g,rng.uniform(1.6,2.6),rng)
            elif k < .8:
                arbol(g,'Evergreen canopy • Ribalta','Ficus',rng.uniform(1.5,1.9),rng.uniform(.75,.95),rng,9,.75)
            else:
                arbol(g,'Pinus pinea • Ribalta','Pino',rng.uniform(1.9,2.4),rng.uniform(.8,1.),rng,9,.42)
        for _ in range(3):
            mata(f.child(rng.uniform(a+.4,c-.4),rng.uniform(b+.4,d-.4),.08),rng.uniform(.16,.24),rng,rng.randrange(4))
    # The bandstand: a stone base, eight slim iron columns and a low scalloped roof.
    g = f.child(ce,cn,.05,-rumbo)
    torno(g,[(0.,1.42),(.12,1.42)],'Piedra gastada',8)
    torno(g,[(.12,1.24),(.52,1.24),(.56,1.32),(.62,1.32)],'Piedra clara',8)
    for i in range(8):
        a = pi*(i+.5)/4.
        g.tube((1.17*cos(a),1.17*sin(a),.6),(1.17*cos(a),1.17*sin(a),1.72),.032,'Verde botella',n=6)
        k = g.child(0.,0.,0.,45.*i).child(0.,-1.17*cos(pi/8))
        w = 2.*1.17*sin(pi/8)
        if i:
            k.box(0.,0.,.86,w,.025,.03,'Verde botella')
            for q in range(6):
                k.tube((w*((q+.5)/6-.5),0.,.6),(w*((q+.5)/6-.5),0.,.86),.009,'Verde botella',n=3)
        arco(k.child(0.,0.,1.46),w-.08,0.,.24,.035,'Blanco',None,8,.5)
        k.box(0.,0.,1.74,w+.03,.07,.08,'Blanco')
    torno(g,[(1.76,1.36),(1.8,1.38),(1.98,1.02),(2.14,.62),(2.2,.34)],'Zinc tejado',8)
    torno(g,[(2.18,.3),(2.42,.3)],'Blanco',8)
    torno(g,[(2.4,.4),(2.44,.4),(2.6,.2),(2.74,.03)],'Zinc tejado',8)
    g.lump(0.,0.,2.8,.05,.05,.07,'Dorado',n=6)
    for i in range(5):
        a = 2*pi*i/5+.3
        persona(g.child(.62*cos(a),.62*sin(a),.62,degrees(a)+90.),rng)
    g.light('Quiosco de la música',(0.,0.,1.6),10.,.2,'ffcf8e')
    marca([mundo(g,1.3*cos(pi*(i+.5)/4),1.3*sin(pi*(i+.5)/4)) for i in range(8)],1.9)
    for i in range(7):
        a = pi*(.08+.3*i)
        banco(f.child(ce+2.1*cos(a),cn+2.1*sin(a),.05,degrees(a)+90.),.6)
    for e,n in ((ce+1.75,cn-1.9),(ce-2.1,cn-1.2),(ce-.6,cn+3.),(e1-.3,cn+4.6),(ce-.9,cn+7.4)):
        farola(f.child(e,n,.05),1.15,2,watts=17.)
    gente('Parque Ribalta • gente',[(*mundo(f,ce+r*cos(a),cn+r*sin(a)),.055,rng.randint(1,3)) for r,a in ((rng.uniform(1.7,2.6),rng.uniform(0.,2*pi)) for _ in range(14))]
          +[(*mundo(f,rng.uniform(e0+.4,e1-.4),cn+rng.choice((2.95,7.4))+rng.uniform(-.15,.15)),.055,rng.randint(1,2)) for _ in range(10)],rng)


def plaza_de_toros(x, d, r, h):
    """The bullring of 1887: two storeys of arches in brick and stone around a ring of sand."""
    f = Frame('Plaza de toros',x,d,0.,7.)
    n = 28
    torno(f,[(0.,r),(h,r)],'Ladrillo',n,lid=False)
    for z,q in ((.02,.05),(.47*h,.04),(h-.04,.08)):
        torno(f,[(z,r+q),(z+.07,r+q)],'Piedra clara',n,lid=False)
        anillo(f,r-.02,r+q,z+.07,'Piedra clara',n)
    anillo(f,r-.16,r+.08,h+.04,'Piedra clara',n)
    filas = 7
    for i in range(filas):
        r0, r1 = r-.16-(r*.5)*i/filas, r-.16-(r*.5)*(i+1)/filas
        z0 = h*(1.-.86*(i+1)/filas)
        anillo(f,r1,r0,z0,('Piedra gastada','Baldosín claro')[i%2],n)
        torno(f,[(z0,r0),(z0+.86*h/filas,r0)],'Piedra gastada',n,lid=False)
    q = r*.5-.16
    torno(f,[(.05,q+.02),(.3,q+.02)],'Rojo',n,lid=False)
    anillo(f,0.,q+.05,.06,'Arena',n)
    for k in range(n):
        a = 360.*k/n
        g = f.child(0.,0.,0.,a+180./n*0.).child(0.,-r*cos(pi/n))
        if de_frente(mundo(g,-.1,0.),mundo(g,.1,0.)) < .1:
            continue
        for z,w,s in ((.1,.36,.3),(.55*h,.32,.24)):
            arco(g.child(0.,0.,z),w,s,.5*w,.05,'Piedra clara',ventanas[(4,3,5,1)[(k+int(9*z))%4]],6)
    g = f.child(0.,0.,0.,-20.).child(0.,-r)
    g.box(0.,-.02,.5*h+.12,1.1,.24,h+.24,'Ladrillo claro')
    arco(g.child(0.,-.14,.05),.52,.62,.26,.07,'Piedra clara','Puerta',8)
    g.prism([(-.62,h+.24),(.62,h+.24),(0.,h+.54)],-.16,.24,'Piedra clara')
    f.light('Plaza de toros',(-1.3,-r-1.3,.2),16.,.2,'ffcf98',(-.5,-r,.8*h))
    marca([mundo(f,r*cos(2*pi*i/12),r*sin(2*pi*i/12)) for i in range(12)],h)


# --- The plain, the coast and the mountains -----------------------------------------------------

skyline = .39
orilla = [(-90.,300.),(5.4,300.),(5.8,104.),(6.6,92.),(7.6,80.),(8.8,69.),(10.6,58.),(13.4,48.),(17.6,40.),(24.,33.5),(34.,28.),(60.,20.)]     # where the land ends, as (x, d)


def propio(x, d):
    """The part of the plan that is drawn house by house above."""
    e, n = brujula(x,d)
    return n < 13.2 and e < 22.4 or n < 22.8 and e < 1.6 or e < acera_villa


def en_tierra(x, d, margen=.6):
    return d < interpola(orilla,x)-margen


def distrito(x, d):
    """City blocks around the centre and to the left, orange groves in dark squares with farmhouses towards the mountains and the sea."""
    trama = sin(1.7*x+.9*d)+cos(.8*x-1.3*d)
    if interpola(orilla,x)-d < 5. and x > 9.:
        return 'villas' if trama > -.7 else 'quarter'
    borde = 46. if x < -8. else 34. if x < 0. else 21.-.12*x
    if d < borde:
        return 'estate' if trama > 1.35 and x < -6. else 'park' if trama < -1.62 else 'quarter'
    if d < borde+9.:
        return 'villas' if trama > .1 else 'field'
    return 'villas' if trama > 1.4 else 'copse' if trama < -1.1 else 'field'


def tinte(tone, shade=.6):
    return bd._matter(tone,ciudad.haze,ciudad.sky,shade=shade)


def junta(p, q, x=0., y=0., z=0.):
    """Add one batch of parts to another."""
    k, names = len(p.vs), list(q.slots)
    p.vs.extend((x+u,y+v,z+h) for u,v,h in q.vs)
    p.fs.extend(tuple(k+i for i in face) for face in q.fs)
    p.ids.extend(p.slots.setdefault(names[i],len(p.slots)) for i in q.ids)
    return p


def basilica(h):
    """The basilica of Lledó among the groves: pale walls, a blue tiled dome and a small bell gable."""
    b = bd.domed(h,.62*h,wall='f4ead2',cap='2f6fb8',wings=1.5,portico=False,drum=.16)
    azul, teja = b.slots['2f6fb8'], b.slots.setdefault('b9694a',len(b.slots))
    # Only the dome is glazed. The lower roofs have ordinary tiles.
    b.ids = [teja if i == azul and max(b.vs[v][2] for v in face) < .46*h else i for i,face in zip(b.ids,b.fs)]
    return junta(b,bd.tower(.86*h,.17*h,wall='f4ead2',trim='e2cfa6',head='pyramid',cap='2f6fb8',share=.8,storeys=3),.42*h,-.22*h)


def auditori():
    """The concert hall of 2004: white cubes around a dark glass hall."""
    b = bd.city_parts()
    for x,y,w,l,h,mat in ((0.,0.,3.4,2.2,1.1,'f5f3ee'),(-1.1,.2,1.3,1.7,2.,'f8f6f1'),(1.5,.3,1.1,1.5,1.5,'efece4'),(.35,-.9,1.5,.7,.7,'cool')):
        b.block(x,y,h/2,w,l,h,mat)
    return b


def ermita():
    """The white hermitage of the Magdalena, built onto an old watch tower."""
    b = bd.city_parts()
    b.block(0.,0.,.42,2.,.8,.84,'white')
    bd.polygon(b,[(-1.06,.84),(1.06,.84),(.9,1.12),(-.9,1.12)],-.45,.9,'c98a63')
    b.block(-1.2,0.,.72,.62,.7,1.44,'white')
    b.block(-1.2,0.,1.5,.74,.82,.1,'e8dcc4')
    b.block(.35,-.05,1.35,.4,.3,.5,'white')
    b.block(1.35,.1,.3,.8,.6,.6,'white')
    return b


def castillo_viejo():
    """What is left of Castell Vell: broken curtain walls and a stump of the keep in red stone."""
    b = bd.city_parts()
    tono = 'b9714f'
    for i,(x,w,h) in enumerate(((-2.2,.7,.5),(-1.5,.9,.9),(-.75,.7,.55),(.75,.8,.62),(1.5,.8,1.),(2.25,.8,.46))):
        b.block(x,.1*(i%2),h/2,w,.34,h,tono)
    b.vertical(0.,0.,0.,1.7,.42,tono,.38,n=8)
    b.block(.12,0.,1.75,.3,.4,.3,tono)
    b.block(-1.95,-.3,.62,.3,.3,1.24,'c5825e')
    return b


def montes():
    """The red and green mountains of the Desert de les Palmes, down to the sea on the right."""
    def cresta(*points):
        return [(u,(pie-top)*lens.rise) for u,top in points]
    pie = skyline+.0045                         # below the horizon of the sea, which hides the empty right end of both ranges
    rojo = dict(rock=('c06a4b','8f4a38'),cover=('4c6a42','75804c'))
    sierra = bd.mountains('Desert de les Palmes',
                          cresta((-31.,.358),(-27.,.349),(-23.5,.3555),(-20.,.3465),(-17.,.352),(-13.8,.343),(-11.4,.3475),(-9.7,.3375),(-8.2,.3295),(-7.2,.325),(-6.4,.3285),(-5.7,.340),
                                 (-5.1,.3495),(-4.5,.3565),(-3.7,.3555),(-3.,.3505),(-2.5,.355),(-2.,.3515),(-1.3,.3595),(-.4,.3585),(.5,.3625),(1.3,.3625),(2.1,.3695),(2.9,.3765),(3.5,.381),(4.2,.3902),(5.,.409),(31.,.42)),
                          150.,pie,haze=.25,sky=.1,treeline=.62,rugged=1.05,seed=29,detail=.95,skirt=lambda u: 0. if u > 3.2 else 2.6,**rojo)
    colinas = bd.mountains('Serra de la Magdalena',
                           cresta((-31.,.377),(-28.,.372),(-24.,.3765),(-20.,.3705),(-17.,.3745),(-13.6,.3695),(-10.8,.3755),(-9.1,.3685),(-8.1,.3625),(-7.3,.366),(-6.4,.3735),(-5.5,.3695),
                                  (-4.8,.3665),(-3.9,.3735),(-2.2,.3795),(-.6,.381),(1.,.3845),(2.4,.3875),(3.4,.3902),(4.2,.408),(31.,.42)),
                           126.,pie,haze=.13,sky=.08,treeline=.74,rugged=.62,seed=12,detail=.9,mist=.12,skirt=lambda u: 0. if u > 2.6 else 2.6,**rojo)
    # Bartolo carries the masts and a tall white cross.
    for i,(u,h) in enumerate(((-7.75,1.3),(-7.4,1.9),(-7.05,1.5),(-6.7,1.1))):
        bd.put(bd.tv_tower(h,lattice=True,pods=0,mast='c8503c',tone='d8d4cc'),'Bartolo • antena %d'%i,*sierra.crest(u),0.,haze=.2,paint=True)
    cruz = bd.city_parts()
    cruz.block(0.,0.,.42,.1,.1,.84,'white')
    cruz.block(0.,0.,.6,.44,.1,.1,'white')
    bd.put(cruz,'Bartolo • cruz',*sierra.crest(-6.15),0.,haze=.15,flood=.5,paint=True)
    bd.put(castillo_viejo(),'Castell Vell',*colinas.crest(-8.1),.12,haze=.1,flood=.45,paint=True,scale=.68)
    bd.put(ermita(),'Ermita de la Magdalena',*colinas.crest(-4.8),-.32,haze=.04,flood=.5,paint=True,scale=.72)


def grau():
    """The harbour of the Grau with its cranes, the lighthouse on the breakwater and ships off the coast."""
    muelle = [(7.9,72.),(10.9,57.),(13.6,58.8),(10.8,74.4)]
    b = ciudad.batch(60.,'muelle')
    z = lambda x, d: ciudad.ground(x,d)+.05
    piedra = tinte('cfc6b6')
    b.face([(x,d,z(x,d)) for x,d in muelle],piedra)
    for (x,d),(p,q) in zip(muelle,muelle[1:]+muelle[:1]):
        b.face([(x,d,z(x,d)-1.),(p,q,z(p,q)-1.),(p,q,z(p,q)),(x,d,z(x,d))],piedra)
    for i,(x,d,h,giro,alzada) in enumerate(((9.5,70.6,3.1,-.5,True),(10.9,65.4,3.2,-.4,False),(12.4,60.4,3.3,-.5,True))):
        ciudad.put(bd.crane(h,'harbour',tone=('2f6fae','d0573a','2f6fae')[i],raised=alzada),x,d,giro,name='Grau • grúa %d'%i,haze=.12,clear=0.)
    for k in range(3):
        x, d = 9.2+1.2*k, 68.4-4.*k
        cajas = bd.city_parts()
        for i in range(4):
            for j in range((k+i)%3+1):
                cajas.block(.62*i-.9,0.,.14+.27*j,.58,.3,.26,('c8402f','2f6fae','e2a33a','3f8a62','d8d4c8')[(i+2*j+k)%5])
        ciudad.put(cajas,x,d,-.5,name='Grau • contenedores %d'%k,haze=.13,clear=0.)
    # The breakwater, with the lighthouse at its end.
    p, q = (13.6,58.8), (11.6,84.)
    for i in range(18):
        t = (i+.5)/18
        x, d = p[0]+(q[0]-p[0])*t+2.*sin(pi*t), p[1]+(q[1]-p[1])*t
        b.block(x,d,mar.base(d)+.12,.62,1.7,.5,tinte('a99c88'))
    mar.put(bd.lighthouse(2.7),q[0]+.1,q[1],0.,name='Grau • faro',haze=.14,flood=.5)
    for name,parts,u,top,giro,niebla in (('mercante',bd.ship(4.6,'cargo'),6.2,.3945,.1,.2),('portacontenedores',bd.ship(6.4,'container'),14.2,.394,-.12,.24),
                                         ('velero 1',bd.ship(1.8,'sail'),13.2,.4035,.4,.12),('velero 2',bd.ship(1.7,'sail'),16.4,.4075,-.3,.12),('velero 3',bd.ship(1.6,'sail'),19.2,.402,.2,.14),('pesquero',bd.ship(1.5,'tug'),17.6,.4125,-.4,.12)):
        mar.put(parts,*mar.spot(u,top),giro,name='Grau • '+name,haze=niebla)


def playa():
    """A thin line of pale sand between the groves and the sea."""
    pts = [p for p in orilla if p[1] < 110.]
    arena, seca = tinte('e8d5ab'), tinte('d8c08e')
    for (x,d),(p,q) in zip(pts,pts[1:]):
        m = max(1,round(hypot(p-x,q-d)/4.))
        for i in range(m):
            a, b = [(x+(p-x)*t/m,d+(q-d)*t/m) for t in (i,i+1)]
            if abs(lens.see(*a,0.)[0]) > 27.:
                continue
            k = ciudad.batch(a[1],'playa')
            for lo,hi,lift,mat in ((-1.5,.35,.03,seca),(-.7,.75,.045,arena)):
                k.face([(r[0]+o,r[1]+.45*o,ciudad.ground(*r)+lift-(.12 if o > .6 else 0.)) for r,o in ((a,lo),(a,hi),(b,hi),(b,lo))],mat)


def ciudad_lejana():
    """What rises over the roofs behind the old town, from left to right."""
    ciudad.put(bd.stadium(4.6,3.4,1.25,masts=0),*ciudad.spot(-17.,.4335),.5,name='Castalia',haze=.08)
    ciudad.put(auditori(),*ciudad.spot(-5.9,.4215),.34,name='Auditori',haze=.08,flood=.2)
    ciudad.put(basilica(3.5),*ciudad.spot(2.75,.4225),-.3,name='Basílica del Lledó',haze=.06,flood=.35)
    for i,(u,top,h,giro) in enumerate(((-12.4,.4335,3.6,.5),(7.6,.441,2.9,.4))):
        torre = bd.church(h,1,wall=('f1e4c8','e9d2a4')[i],trim='f5ecd8',roof='b9694a',cap='2f6fb8',head='dome' if i else 'pyramid')
        ciudad.put(torre,*ciudad.spot(u,top),giro,name='Parroquia %d'%(i+1),haze=.07,flood=.25)
    for i,(u,top,h,w) in enumerate(((-20.6,.434,3.1,1.5),(-15.,.4305,2.9,1.4),(-10.,.429,2.6,1.3),(-3.4,.4275,2.3,1.2),(14.8,.4375,2.4,1.4),(20.8,.4445,2.8,1.5))):
        ciudad.put(bd.skyscraper(h,w,.8*w,style='slab',tone=('efe6d6','d9b48f','f4f0e6','c98a66')[i%4],storey=.3),*ciudad.spot(u,top),rumbo*pi/180.+(.0,pi/2)[i%2],name='Torre de pisos %d'%i,haze=.07)


# -------------------------------------------------------------------------------------------------

haze([*tonos,*tejas,'Losa','Piedra clara','Moldura','Baldosín','Baldosín claro','Terrazo','Cal','Tela asfáltica','Ladrillo','Blanco','Césped','Persiana verde','Persiana parda'],1.,26.,.12)
group('09  •  La Plana')
bd.air(evening='c3a4ae',day='a8c6e0')
ciudad = bd.City('Castelló',670,start=-14.,near=10.,far=104.,top=skyline,level=-.03,turn=radians(rumbo),shrink=.42,cell=(9.2,7.8),storey=.56,pitch=.44,street=.5,warp=.14,haze=(.02,.34),sky=.09)
mar = bd.water('Mediterráneo',near=6.,far=112.,level=-.12,top=skyline+.0003,deep='2b7a9e',haze=(.03,.34),glitter=1.6,left=1.2)
montes()
ciudad_lejana()
grau()
playa()
ciudad.fill(distrito,where=lambda x,d: not propio(x,d) and en_tierra(x,d),fit=True,apron=1.3,walls=('efe6d3','ecdab4','e8c99c','e0b293','d3cdc0','d2946f','eadfc4'),roofs=('bb6b4d','c9876a','b86a48','d2c7b4','a55c3f'),
            roof=('flat','flat','hip'),floors=(3,3,4,5),slabs=(5,6,7,8),trees=('2f5a35','3d6b3c','52773f','6d8a49'),crops=('2f5d38','3a6b3c','4a7a40','35603a','6f8248'),lawn='5f8346',paving='b9a999',
            cypress=.1,pines=.12,lit=.3,lamps=5,leafy=.95)
ciudad.stats()
group('10  •  El Fadrí')
fadri()
group('11  •  Plaza Mayor')
concatedral(Random(1409))
ayuntamiento()
mercado(Random(1949))
pavimento()
gaiatas(Random(1945))
group('12  •  Parque Ribalta')
parque(Random(1868))
plaza_de_toros(*ruedo,3.3,2.)
group('13  •  Casco antiguo')
suelo()
casco(Random(1251))
calle_mayor(Random(1252))
plaza(Random(1716))
callejeo(Random(1253))
group('14  •  Ronda')
avenida(Random(2008))
group('15  •  Huertos')
huertos(Random(1781))
alqueria(Random(1782))
camino_vida(Random(1783))
finish()

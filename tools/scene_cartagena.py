"""Cartagena. The Roman theatre below Concepción hill, from above the northern slope of the castle looking south-south-west (bearing 200 degrees).

The quay runs from east (left) to west (right), 20 degrees off the frame. The horizon is squeezed to .3 frame metres to a degree
and keeps its true order from left to right: San Julián (141 degrees), the breakwaters and the open sea (185), Galeras (221),
which stands five degrees too far to the right to leave the sun its place over the harbour mouth.
The town hall (237 degrees) and the arsenal (283) are pulled in towards the theatre, and so are the castle, which really stands
twice as far to the left, and the Gran Hotel, moved to the corner of the square. The rows of seats open towards the viewer.
Their true bearing, the number of columns, the ruined cathedral, the forts and the streets in front are drawn from memory.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_pantiles, city_paving
from civic import tricolour
from country_homes import Frame, finish, haze, leaf, wall
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

# A low view past the theatre opens the harbour mouth at dawn and sunset.
pitch, target = 13.21, 2.36
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
mar, horizonte = -.35, 55.              # the quay is at zero. The sea ends in a crisp line at this depth
skyline = lens.see(0.,horizonte,mar)[1]
nivel = .9                              # the orchestra and the streets around it


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Caliza blanca','f3ebda','d9ccb3'), ('Caliza','e7dbc3','c8b899'), ('Caliza gastada','cfbd9b','a48d69'), ('Contrahuella','d2c2a2','b09c78'), ('Arenisca','cda66d','9b7746'), ('Arenisca clara','dec294','b2935f'),
        ('Roca','b68f60','84623d'), ('Tierra','bd9a6d','92714a'), ('Mármol','f7f3e9','dcd3c4'), ('Mármol gris','a2a2a3','78797c'), ('Travertino rojo','bf5341','8c352b'),
        ('Losa','cdc1ad','a99b85'), ('Losa clara','dfd5c3','beb19b'), ('Losa gris','aaa7a2','85827e'), ('Asfalto','717076','525157'), ('Hormigón','c6c0b5','9a938b'),
        ('Muralla','cbb58c','9d865d'), ('Baldosín','b9674a','8e4833'), ('Baldosín claro','cd9b77','a3754f'), ('Terrazo','d0c5b2','aa9e8a'), ('Tela asfáltica','918d88','6f6b66'),
        ('Cal','f6f0e4','dbd1bd'), ('Césped','809c4f','5b783a'), ('Grava','dcc79f','b9a177'), ('Corteza','7c644e','51402f'), ('Madera','9a6b47','6b4630'), ('Pantalán','ba9d76','8d7251'),
        ('Gris naval','aab3b8','8d989e'), ('Gris cubierta','7c868d','616b72'), ('Escollera','a59a89','776d5f'), ('Ladrillo','b3674a','894733'), ('Espuma','d8b077','b58c52'),
        ('Nave industrial','d8d8d4','b4b6b5'), ('Teja lejana','b9694a','8f4a33')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Blanco','fbf8ef'), ('Rojo','c8382d'), ('Azul','2766a5'), ('Azul claro','74aecb'), ('Azul marino','22365c'), ('Verde','2f7a58'), ('Verde botella','2d5546'), ('Amarillo','f0bb3f'),
        ('Naranja','e97832'), ('Negro','26272c'), ('Piel','d99c72'), ('Piel morena','a06a48'), ('Pelo','382921'), ('Goma','2b2b30'), ('Rosa fuerte','dc7290'), ('Lila','9f90c2'),
        ('Turquesa','42afab'), ('Puerta','6a4631'), ('Persiana verde','4f7a5d'), ('Persiana parda','7d5842'), ('Moldura','f3e8d0'), ('Sombra','413833'), ('Obra viva','8a3b2f'), ('Barro','bf7a57')):
    surface(name,tone,.55)
surface('Zinc','a4b0b7',.46,.2,('78868f',(2.4,2.4,1.2),.006))
surface('Zinc claro','c3ccd0',.42,.2)
surface('Hierro','2c3033',.42,.4)
surface('Inox','c8ced0',.25,.7)
surface('Acero','8f9a9f',.4,.5)
surface('Bronce','6b5b3c',.42,.5)
surface('Dorado','d9a441',.3,.7)
surface('Cristal','2f4553',.2,.3)
surface('Farol','ffd693',.32,glow=6.)
surface('Bombilla','ffe7b2',.32,glow=7.)
surface('Luz roja','ff3a2c',.32,glow=6.)
surface('Luz verde','35e596',.32,glow=6.)
city_paving(material('Losa'),.62,.42,radians(24.))
city_paving(material('Losa clara'),.5,.34,radians(-8.))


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
        ('Blanco roto','f4eddd','d5c9b1','cbb68f',.06), ('Vainilla','f0e0b2','cdb786','c9b48d',.08), ('Crema','ecd5a8','c6a877','bd9f73',.1), ('Ocre','e0ae63','b5803f','cdb58a',.11), ('Salmón','e6aa88','bd7c5d','cdb593',.09),
        ('Rosa','e3b5a5','bb8878','c7ac87',.1), ('Verde agua','c0d2ba','94a98d','cbb893',.09), ('Celeste','b7cdd6','8aa4b0','cdbb99',.09), ('Almagra','c36f50','964b34','d0b48a',.1), ('Gris perla','d3d1c9','a9a79f','b9a585',.07)):
    tonos.append('Fachada '+name)
    enlucido(tonos[-1],tone,shade,bajo,gasto)
tejas = [city_pantiles('Teja '+name,tone,shade) for name,tone,shade in
         (('común','c0714b','8b4932'), ('vieja','ab694a','77462f'), ('clara','cb8359','9b5b3b'), ('parda','9c6b50','6f4736'))]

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


def suave(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def interpola(line, x):
    for (a,p),(b,q) in zip(line,line[1:]):
        if x <= b:
            return p+(q-p)*(x-a)/(b-a)
    return line[-1][1]


# --- The lie of the land ---------------------------------------------------------------------

giro, escala = 30., 1.15                # the stage is turned this far from the frame, and its plan is enlarged
centro_x, centro_d = -.45, -2.8
teatro = Frame('Teatro • Escena',centro_x,centro_d,nivel,giro)      # local d runs from the stage up to the seats
teatro.x, teatro.d, teatro.z = [escala*v for v in (teatro.x,teatro.d,teatro.z)]
ct, st = cos(radians(giro)), sin(radians(giro))
primera, borde = 1.95, 7.75             # the first row, and the outer wall of the seats
zonas = ((6,.2,.098,.2,.13),(7,.2,.098,.22,.13),(11,.2,.098,.58,.0))        # rows, tread, riser, walk behind them, step up to the next zone

# Concepción hill winds from the castle around the seats, as (x, d, height above the streets, flat top, fall).
loma = [(-27.,-54.,3.4,3.,9.),(-18.4,-34.,4.3,2.6,7.6),(-12.4,-19.,4.9,2.5,5.8),(-11.9,-11.8,4.1,1.4,4.8),(-10.8,-6.2,3.2,1.,4.2),(-10.2,1.2,3.,.9,4.6),(-6.4,6.9,2.9,.9,5.4),(.4,8.3,2.1,.6,5.4),(7.2,5.7,.6,.4,4.)]
cuesta = [(-10.4,2.5,2.7,1.6,5.),(-16.6,8.4,1.4,2.,4.4),(-30.,3.6,.8,2.4,4.6)]
huerta = [(-32.,-26.,1.9,4.,8.),(-23.,-13.,1.7,3.6,7.),(-19.,.5,1.2,2.6,6.)]             # gardens east of the castle
orilla = [(-60.,6.),(-36.,14.6),(-26.,17.8),(-16.,21.3),(-8.,24.2),(0.,27.),(8.6,30.1),(16.,32.8),(26.,36.4),(40.,41.6),(60.,49.)]      # the edge of the quay


def en_teatro(x, d):
    """A point in the axes and the measure of the theatre."""
    x, d = (x-centro_x)/escala, (d-centro_d)/escala
    return x*ct+d*st, d*ct-x*st


def monte(x, d):
    """How far the hill rises above the streets."""
    best = 0.
    for line in (loma,cuesta,huerta):
        for (a,b,h,r,w),(c,e,k,s,v) in zip(line,line[1:]):
            p, q = c-a, e-b
            t = min(1.,max(0.,((x-a)*p+(d-b)*q)/(p*p+q*q)))
            away = hypot(x-a-t*p,d-b-t*q)
            best = max(best,(h+(k-h)*t)*(1.-suave((away-r-(s-r)*t)/(w+(v-w)*t))))
    return best


def terreno(x, d):
    """Streets, the hill with the theatre cut into it, and the quay."""
    z = nivel*suave((interpola(orilla,x)-d-5.4)/9.)+monte(x,d)
    u, v = en_teatro(x,d)
    r = hypot(u,v)
    # The stage and its portico lie on a level floor.
    away = max(abs(u)-6.,v-.3,-7.4-v,0.)
    z += (nivel-.03-z)*suave(1.-away/1.7)
    if r < borde-.15 and v > -.3:
        z = min(z,nivel-.4)
    return z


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


def arco(f, w, h, rise, frame, mat, glass=None, n=8, depth=.94):
    """An arched opening with a moulded reveal, springing at h. The sill is at zero."""
    line = [(-w*.5,0.)]+[(-w*.5*cos(pi*i/n),h+rise*sin(pi*i/n)) for i in range(n+1)]+[(w*.5,0.)]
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


def dintel(f, width, head, rise, thickness, mat, top, n=9):
    """Solid stone above a passable opening, including the curved soffit. top may slope as (left, right)."""
    left, right = top if isinstance(top,tuple) else (top,top)
    points, faces = [], []
    for i in range(n+1):
        x, z = -width*.5*cos(pi*i/n), head+rise*sin(pi*i/n)
        high = left+(right-left)*(x/width+.5)
        points += [(x,0.,z),(x,0.,high),(x,thickness,high),(x,thickness,z)]
        if i:
            faces += [(4*i-4+j,4*i+j,4*i+(j+1)%4,4*i-4+(j+1)%4) for j in range(4)]
    f.shape(points,faces,mat)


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


def en_cuadro(x, d, z=1., margen=1.6):
    """Inside the full frame, with room for the camera to move."""
    u, top = lens.see(x,d,z)
    return abs(u) < 22.6+margen and top < 1.07


def de_frente(a, b):
    """How squarely a wall looks at the camera."""
    x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    u, v = lens.x-x, lens.d-d
    return ((b[1]-a[1])*u-(b[0]-a[0])*v)/max(1e-6,hypot(b[0]-a[0],b[1]-a[1])*hypot(u,v))


def pared(f, a, b, z=0.):
    """A frame on a side of an outline, and its length."""
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])

# --- The Roman theatre -----------------------------------------------------------------------

def polo(r, a):
    """A point of the round plan. The middle of the seats is at zero, the right end at a quarter turn."""
    return r*sin(a), r*cos(a)


def anillo(g, r0, r1, z, mat, a0=-pi/2, a1=pi/2, n=30):
    for i in range(n):
        p, q = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n
        g.face([(*polo(r0,p),z),(*polo(r0,q),z),(*polo(r1,q),z),(*polo(r1,p),z)] if r0 else [(0.,0.,z),(*polo(r1,q),z),(*polo(r1,p),z)],mat)


def ruina(a, fila):
    """Where the upper seats have crumbled to the rock."""
    return fila > (3.4 if .12 < a < 1.02 else 6.4 if -.5 < a < .3 else 8.3)+1.5*sin(7.*a+1.)+1.1*sin(17.*a)


def cavea(rng):
    """Three banks of limestone. The original upper courses fade into bare rock."""
    g = teatro.child(name='Worn stone')
    verde = teatro.child(name='Terrace flowers • cávea')
    r, z = primera, .12
    for zona,(filas,fondo,alto,paso,salto) in enumerate(zonas):
        cuneos = (4,4,8)[zona]
        # Give every seat in a wedge the same radial seams. A worn
        # front edge is also the back of the preceding tread.
        count = round((pi*(r+.5*filas*fondo)/cuneos-.3)/(.422 if zona<2 else .306))
        for k in range(cuneos):
            left, right = -pi/2+pi*k/cuneos, -pi/2+pi*(k+1)/cuneos

            def row(j):
                radius = r+fondo*j
                a,b = left+.15/radius*(k>0), right-.15/radius*(k<cuneos-1)
                points = []
                for i in range(count+1):
                    u = i/count
                    t = a+(b-a)*u
                    loss = zona==2 and ruina(t,j)
                    shift = .033*sin(22.*t+2.7*j)*sin(u*pi) if loss and j<filas else 0.
                    wear = rng.uniform(.019,.078) if loss else rng.uniform(.001,.006)
                    points.append((*polo(radius+shift,t),z+(j+1)*alto-wear))
                return points

            edge = row(0)
            foot = [(x,y,z-.024) for x,y,_ in edge]
            for j in range(filas):
                following = row(j+1)
                # Round off some of the broken edges without lowering
                # the fronts past their footings or opening up the sides.
                lift = .004 if j<filas-1 else 0.
                back = [(x,y,edge[i][2]+lift) for i,(x,y,_) in enumerate(following)]
                for i in range(count):
                    angle = left+(right-left)*(i+.5)/count
                    if zona==2 and ruina(angle,j):
                        mat = rng.choice(('Arenisca clara','Caliza gastada','Arenisca','Arenisca clara'))
                        front = 'Arenisca' if mat!='Arenisca' else 'Roca'
                        if rng.random()<.038:
                            verde.lump(*polo(r+(j+.5)*fondo,angle),edge[i][2]+.027,.095,.071,.052,
                                       'Olivo %d'%rng.randint(1,4),rng,n=6,bands=3)
                    else:
                        mat = rng.choice(('Caliza blanca',)*9+('Caliza',)*4+('Caliza gastada',)*(1+zona))
                        front = 'Contrahuella'
                    g.face([foot[i],foot[i+1],edge[i+1],edge[i]],front)
                    g.face([edge[i],edge[i+1],back[i+1],back[i]],mat)
                for side in (0,-1):
                    if (side==0 and not k) or (side==-1 and k==cuneos-1):
                        continue
                    a,b = edge[side],back[side]
                    g.face([(*a[:2],a[2]-.179),(*b[:2],b[2]-.179),b,a][::1 if side else -1],'Caliza gastada')
                foot,edge = back,following
            # Return the worn top step to the level of the circular walk.
            for a,b in zip(foot,foot[1:]):
                g.face([a,b,(*b[:2],z+filas*alto),(*a[:2],z+filas*alto)],'Caliza gastada')
        # Separate, half-height steps for the narrow radial aisles.
        for k in range(1,cuneos):
            a = -pi/2+pi*k/cuneos
            for j in range(2*filas):
                s,t,h = r+fondo*j*.5,r+fondo*(j+1)*.5,z+alto*(j+1)*.5
                u,v,c,b = polo(s,a-.156/s),polo(s,a+.156/s),polo(t,a+.156/t),polo(t,a-.156/t)
                g.face([(*u,h-alto*.5-.016),(*v,h-alto*.5-.016),(*v,h),(*u,h)],'Caliza gastada')
                g.face([(*u,h),(*v,h),(*c,h),(*b,h)],'Caliza' if zona<2 else 'Caliza gastada')
                # Where the rock is worn down a stair rises above the
                # seats. Carry the exposed cheeks past the seating edge.
                for m,o in ((b,u),(v,c)):
                    g.face([(*m,h-.115),(*o,h-.115),(*o,h),(*m,h)],'Contrahuella')
        r += filas*fondo
        z += filas*alto
        anillo(g,r-.014,r+paso+.018,z+.001,'Caliza' if zona<2 else 'Arenisca clara',n=64)
        r += paso
        if salto:
            for i in range(64):
                a, b = -pi/2+pi*i/64, -pi/2+pi*(i+1)/64
                g.face([(*polo(r,a),z-.02),(*polo(r,b),z-.02),(*polo(r,b),z+salto),(*polo(r,a),z+salto)],'Caliza')
            z += salto
    return z


def coronas(z, rng):
    """The outer wall, the two walls that end the fan, and the vaulted side entrances."""
    f = teatro.child(name='Teatro • Muros')
    n = 40
    for i in range(n):
        a = -pi/2+pi*(i+.5)/n
        h = (.34 if a < -.7 else .1 if a < .9 else .24)+.1*sin(9.*a)+rng.uniform(-.06,.1)
        w = f.child(*polo(borde-.14,a),0.,-degrees(a))
        w.box(0.,0.,(z+h-.9)*.5,borde*pi/n+.03,.3,z+h+.9,rng.choice(('Arenisca','Arenisca clara','Arenisca')))
        if h > .2:
            w.box(0.,0.,z+h+.02,borde*pi/n+.05,.36,.05,'Caliza')
    line = [(primera,.14),(3.15,.75),(3.35,.86),(4.75,1.56),(4.97,1.68),(7.2,2.78),(borde,2.86)]
    for s in (-1,1):
        loop = [(s*primera,-.4),(s*borde,-.4)]+[(s*x,h) for x,h in reversed(line)]
        f.prism(loop[::s],-.24,.24,'Arenisca clara')
        for a,b in zip(line,line[1:]):
            f.beam((s*a[0],-.12,a[1]+.02),(s*b[0],-.12,b[1]+.02),.06,.3,'Caliza blanca')
        # Buttresses, courses and the vaults that carry the seats.
        for x in (3.72,4.78,5.84,6.9,7.62):
            h = interpola(line,x)-.13
            f.box(s*x,-.31,h*.5-.2,.2,.18,h+.4,'Caliza gastada')
        for x,h in ((3.72,.86),(5.3,1.68),(6.96,2.46)):
            f.box(s*(x+borde)*.5,-.25,h,borde-x,.07,.05,'Caliza')
        for x,h in ((4.25,.1),(5.31,.1),(5.31,.94),(6.37,.1),(6.37,.94),(7.26,.1),(7.26,.94),(7.26,1.78)):
            arco(f.child(s*x,-.24,h),.46,.32,.22,.06,'Caliza','Sombra',n=8)
        # The walls of the passage that leads to the orchestra.
        f.box(s*3.1,-.46,.1,1.1,.12,.34,'Arenisca')


def orquesta():
    """Bands of pale and red marble, and three low steps for the seats of honour."""
    g = teatro.child(name='Worn stone')
    g.face([(-5.2,-.5,-.012),(5.2,-.5,-.012),(5.2,0.,-.012),(-5.2,0.,-.012)],'Losa clara')
    anillo(g,0.,.42,.004,'Mármol gris')
    anillo(g,.42,.5,.004,'Travertino rojo')
    for i in range(18):
        anillo(g,.5,1.02,.004,('Mármol','Caliza','Mármol','Losa clara')[i%4],-pi/2+pi*i/18,-pi/2+pi*(i+1)/18,2)
    anillo(g,1.02,1.1,.004,'Travertino rojo')
    anillo(g,1.1,1.36,.004,'Mármol')
    for r0,r1,z in ((1.36,1.56,.05),(1.56,1.76,.09),(1.76,primera+.02,.13)):
        anillo(g,r0,r1,z,'Caliza blanca')
        for i in range(30):
            a, b = -pi/2+pi*i/30, -pi/2+pi*(i+1)/30
            g.face([(*polo(r0,a),-.02),(*polo(r0,b),-.02),(*polo(r0,b),z),(*polo(r0,a),z)],'Caliza')


alas = ((-2.85,.95),(0.,1.12),(2.85,.95))       # three shallow bays in the front of the stage


def frente():
    """The line on which the columns stand, sampled from left to right."""
    fine = []
    for i in range(241):
        x = -4.4+8.8*i/240
        d = -1.55
        for c,r in alas:
            if abs(x-c) < r:
                d -= .62*cos(.5*pi*(x-c)/r)
        fine.append((x,d))
    return fine


def cinta(g, line, r0, r1, z0, z1, mat):
    """A bar that follows a sampled line between two offsets to its right."""
    for p,q in zip(line,line[1:]):
        a, b, c, e = junto(p,r1), junto(q,r1), junto(q,r0), junto(p,r0)
        g.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
        g.face([(*c,z0),(*e,z0),(*e,z1),(*c,z1)],mat)
        g.face([(*a,z1),(*b,z1),(*c,z1),(*e,z1)],mat)
        g.face([(*e,z0),(*c,z0),(*b,z0),(*a,z0)],mat)
    for p,s in ((line[0],1),(line[-1],-1)):
        a, e = junto(p,r1), junto(p,r0)
        g.face([(*e,z0),(*a,z0),(*a,z1),(*e,z1)][::s],mat)


def columna(f, h, r, rota=None):
    """A red shaft between white marble, or its broken stump."""
    f.box(0.,0.,.02,2.7*r,2.7*r,.04,'Mármol')
    torno(f,[(.03,1.34*r),(.06,1.34*r),(.075,1.12*r),(.1,1.22*r),(.115,1.02*r)],'Mármol',12)
    if rota:
        torno(f,[(.11,r),(rota,.95*r)],'Travertino rojo',12)
        return
    top = h-.2*(h**.5)
    torno(f,[(.11,r),(.45*h,.98*r),(top,.84*r)],'Travertino rojo',12,lid=False)
    torno(f,[(top-.042,.88*r),(top-.024,1.02*r),(top-.004,.914*r)],'Mármol',10)
    c = h-top
    torno(f,[(top-.01,.98*r),(top+.12*c,.92*r),(top+.5*c,1.22*r),(top+.8*c,1.62*r),(h-.03,1.7*r)],'Mármol',12)
    for i in range(8):
        a = pi*i/4
        u,v = cos(a),sin(a)
        f.tube((.9*r*u,.9*r*v,top+.09*c),(1.52*r*u,1.52*r*v,top+.624*c),
               .176*r,'Caliza blanca',.344*r,5)
        if i%2:
            f.lump(1.71*r*u,1.71*r*v,top+.733*c,.381*r,.381*r,.129*c,'Mármol',n=6,bands=2)
    f.box(0.,0.,h-.018,3.3*r,3.3*r,.036,'Mármol')


def muro_roto(f, a, b, alto, rng, mat, grueso=.24, paso=.2):
    """What is left of a wall: one solid with an uneven top."""
    g, l = pared(f,a,b)
    n, t, pie = max(2,round(l/paso)), grueso*.5, -.1
    altos, h = [], alto*rng.uniform(.8,1.1)
    for _ in range(n):
        h = min(1.2*alto,max(.45*alto,h+alto*rng.choice((0.,0.,-.17,.15,-.3,.24))))
        altos.append(h)
    xs = [l*(i/n-.5) for i in range(n+1)]
    for i,h in enumerate(altos):
        p, q = xs[i], xs[i+1]
        g.face([(p,-t,pie),(q,-t,pie),(q,-t,h),(p,-t,h)],mat)
        g.face([(q,t,pie),(p,t,pie),(p,t,h),(q,t,h)],mat)
        g.face([(p,-t,h),(q,-t,h),(q,t,h),(p,t,h)],'Caliza gastada')
        antes = altos[i-1] if i else pie
        if antes != h:
            low, high, e = min(antes,h), max(antes,h), 1. if h > antes else -1.
            g.face([(p,e*t,low),(p,-e*t,low),(p,-e*t,high),(p,e*t,high)],mat)
    g.face([(xs[-1],-t,pie),(xs[-1],t,pie),(xs[-1],t,altos[-1]),(xs[-1],-t,altos[-1])],mat)


def estatua(f, h):
    """A robed figure on its plinth."""
    f.box(0.,0.,.05,.17,.17,.1,'Mármol gris')
    torno(f,[(.1,.07),(.3*h,.06),(.6*h,.062),(.8*h,.075),(.86*h,.03)],'Mármol',8)
    f.lump(0.,0.,.93*h,.036,.036,.05,'Mármol',n=7)


def escena(rng):
    """The restored stage: its floor, the grey podium, red columns in two orders, and what is left of the wall behind them."""
    f = teatro.child(name='Teatro • Escena')
    f.box(0.,-1.05,.1,9.2,1.24,.34,'Caliza')
    for i in range(23):
        f.box(-4.4+.4*i,-1.05,.276,.385,1.2,.02,rng.choice(('Pantalán','Pantalán','Madera')))
    fine = frente()
    line = reparte(fine,.09)
    suelo, zocalo = .28, .58
    cinta(f,line,-.2,.2,-.05,zocalo,'Mármol gris')
    cinta(f,line,-.23,.23,suelo,suelo+.05,'Mármol')
    cinta(f,line,-.23,.23,zocalo-.035,zocalo+.012,'Mármol')
    n = 21
    size = sum(hypot(q[0]-p[0],q[1]-p[1]) for p,q in zip(fine,fine[1:]))
    row = reparte(fine,size/n*.9999)
    bajo, alto = 1.06, .8
    for i in range(n):
        a, b = row[i], row[min(len(row)-1,i+1)]
        x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
        g = f.child(x,d,zocalo+.01,degrees(a[2]))
        columna(g,bajo,.062,{0:.52,1:.8,2:.34}.get(i))
        if abs(x) < 1.2 or 1.86 < x < 3.84:
            columna(f.child(x,d,zocalo+bajo+.36,degrees(a[2])),alto,.047)
    z = zocalo+bajo+.01
    entera = [p for p in line if p[0] > -3.02]
    cinta(f,entera,-.1,.1,z,z+.13,'Mármol gris')
    cinta(f,entera,-.085,.085,z+.13,z+.21,'Mármol')
    cinta(f,entera,-.17,.17,z+.21,z+.27,'Mármol')
    for part in ([p for p in line if abs(p[0]) < 1.24],[p for p in line if 1.84 < p[0] < 3.9]):
        cinta(f,part,-.13,.13,z+.27,z+.355,'Mármol gris')
        cinta(f,part,-.08,.08,z+.345+alto,z+.455+alto,'Mármol gris')
        cinta(f,part,-.14,.14,z+.455+alto,z+.52+alto,'Mármol')
    for x,d,a in entera[1:-1:2]:
        g = f.child(x,d,z,degrees(a))
        g.box(0,-.108,.068,.073,.047,.103,'Caliza blanca')
        g.box(0,-.132,.172,.082,.063,.052,'Mármol')
    for x,d in ((-.34,-1.72),(.36,-1.72),(2.6,-1.74),(-2.84,-1.76)):
        estatua(f.child(x,d,suelo),.62)
    # The ashlar wall behind the columns stands no higher than a man. Its doors lead to the garden.
    g = teatro.child(name='Teatro • Muros')
    for a,b,h in ((-4.6,-3.1,.5),(-2.3,-.45,.36),(.45,2.3,.42),(3.1,4.6,.6)):
        muro_roto(g,(a,-2.72),(b,-2.72),h,rng,'Arenisca clara',.26)
    # Two ruined halls on either side of the stage.
    for e in (-1,1):
        for a,b,h in (((4.8,-.62),(4.8,-1.5),.7),((4.8,-2.1),(4.8,-2.9),.6),((5.86,-.62),(5.86,-2.9),.95),((4.72,-2.98),(5.94,-2.98),.62),((4.72,-.54),(5.94,-.54),.86)):
            muro_roto(g,(e*a[0],a[1]),(e*b[0],b[1]),h,rng,'Arenisca' if a[0] == b[0] else 'Arenisca clara',.2)


def portico(rng):
    """The garden behind the stage, once a covered walk: stumps of columns, clipped myrtle and laurels."""
    f = teatro.child(name='Teatro • Pórtico')
    f.face([(-4.6,-6.5,.0),(4.6,-6.5,.0),(4.6,-3.05,.0),(-4.6,-3.05,.0)],'Grava')
    f.face([(-3.4,-5.6,.016),(3.4,-5.6,.016),(3.4,-3.9,.016),(-3.4,-3.9,.016)],'Césped')
    for x,d,w,l in ((0.,-6.5,9.4,.2),(-4.6,-4.8,.2,3.4),(4.6,-4.8,.2,3.4)):
        f.box(x,d,.08,w,l,.24,'Arenisca')
    for x,d,w,l in ((0.,-5.68,7.1,.14),(0.,-3.82,7.1,.14),(-3.48,-4.75,.14,1.8),(3.48,-4.75,.14,1.8)):
        f.box(x,d,.04,w,l,.12,'Caliza gastada')
    for i in range(12):
        for d in (-5.68,-3.82):
            h = rng.choice((.2,.26,.34,.5,.62,.3))
            torno(f.child(-3.4+6.8*i/11,d,.08),[(0.,.075),(.05,.075),(.06,.056),(h,.053)],rng.choice(('Caliza','Travertino rojo','Mármol gris','Caliza')),9)
    seto = teatro.child(name='Clipped hedges • Teatro')
    for x in (-2.5,-.85,.85,2.5):
        seto.box(x,-4.75,.07,1.2,.2,.13,'Ciprés 3')
        seto.box(x,-4.75,.13,1.12,.13,.05,'Ciprés 4')


def visitantes(rng):
    """People on the seats, in the orchestra and on the walk above."""
    spots = []
    def pon(x, d, z, n):
        spots.append((*mundo(teatro,x,d),nivel+escala*z,n))
    for _ in range(26):
        a, zona = rng.uniform(-1.45,1.4), rng.choice((0,0,1,1,1,2))
        r0, z0 = ((primera,.12),(3.35,.838),(4.97,1.654))[zona]
        fila = rng.randrange((6,7,4)[zona])
        pon(*polo(r0+fila*.2+.12,a),z0+(fila+1)*.098,rng.choice((1,1,2,2,3)))
    for a,r in ((-1.,3.24),(.4,3.24),(.9,4.86),(-.6,4.86),(-1.3,7.4),(-.2,7.42),(.7,7.4),(1.2,7.42)):
        pon(*polo(r,a),.71 if r < 4. else 1.525 if r < 6. else 2.735,rng.choice((1,2,2)))
    for x,d,n in ((-.7,.5,2),(.5,.3,1),(.2,.85,2),(-3.,-.2,2),(3.4,-.22,1)):
        pon(x,d,.01,n)
    for x,n in ((-3.2,1),(-1.6,2),(1.7,1),(3.6,2)):
        pon(x,-1.,.29,n)
    gente('Teatro • visitantes',spots,rng,.31)
    spots = [(*mundo(teatro,rng.uniform(-4.2,4.2),rng.choice((-6.05,-3.4))),nivel+.02,rng.choice((1,2,2,3))) for _ in range(9)]
    gente('Teatro • jardín',spots,rng,.31)


def focos():
    """Warm light on the seats and on the back of the columns."""
    for x,at in ((-1.1,-1.),(0.,0.),(1.1,.9)):
        teatro.light('Teatro • Gradas',(x,.1,.5),64.,.3,'ffd7a0',(*polo(5.6,at),1.5))
    for x in (-3.7,-1.25,1.25,3.7):
        teatro.light('Teatro • Columnas',(x,-3.2,.2),17.,.16,'ffc98c',(x,-1.6,1.7))
    for x in (-2.,2.):
        teatro.light('Teatro • Escena',(x,-.7,.4),12.,.16,'ffdcab',(x*1.2,-1.8,1.5))
    # Small shaded lights pick out the walk at the base of the upper tier.
    for i in range(-3,4):
        a = i*pi/8 + .081
        x,d = polo(4.937,a)
        g = teatro.child(x,d,1.581,-degrees(a),name='Teatro • Luz de paso')
        g.box(0,0,0,.137,.075,.098,'Bronce')
        g.box(0,-.042,-.013,.092,.013,.028,'Bombilla')
        g.light('Teatro • Paseo',(0,-.116,.005),1.23,.106,'ffc68b',(0,-.426,-.18))

# --- People, traffic and street furniture ------------------------------------------------------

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
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Pelo','Pelo','Madera','Grava','Blanco')),.045*h,n=6)


def gente(name, spots, rng, h=.33):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.19
            persona(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


pinturas = ('Blanco','Blanco','Blanco','Zinc','Rojo','Azul','Azul marino','Gris cubierta','Amarillo','Zinc claro')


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


def autobus(f, l, tono='Rojo'):
    f.box(0.,0.,.19*l,l,.24*l,.24*l,tono)
    f.box(0.,0.,.225*l,l*.985,.245*l,.085*l,ventanas[4])
    for i in range(6):
        f.box((i/5-.5)*.95*l,0.,.225*l,.014*l,.25*l,.09*l,tono)
    f.box(0.,0.,.315*l,.96*l,.23*l,.014*l,'Blanco')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.1*l,.05*l),(u*l,s*.124*l,.05*l),.05*l,'Goma',n=8)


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
    f.box(0.,0.,.12,w,.2,.05,'Mármol')
    for s in (-1,1):
        f.box(s*w*.36,0.,.05,.09,.17,.1,'Caliza')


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
    f.tube((0.,0.,-.02),(0.,0.,.2*h),.03*h**.7,'Corteza',n=5)
    crown = f.child(name='Crown clusters • cipreses')
    first = len(crown.parts.faces)
    for i in range(5):
        t = (i+.4)/5
        r = .115*h*(1.12-.86*t)
        crown.spray(0.,0.,h*(.12+.84*t),r,r,.15*h,'Ciprés %d'%(1+i//2),rng,n=6)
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


def pita(f, r, rng):
    """An agave: a rosette of stiff grey leaves."""
    g = f.child(name='Terrace flowers • pitas')
    for i in range(13):
        a, y = 2.39996*i, i/12.
        u, v = cos(a), sin(a)
        l, z, w = r*(1.-.35*y), r*(.25+1.05*y), .13*r
        g.face([(-w*v,w*u,.02),(w*v,-w*u,.02),(l*u,l*v,z)],'Olivo %d'%rng.randint(1,4))
        g.face([(l*u,l*v,z),(w*v,-w*u,.02),(-w*v,w*u,.02)],'Olivo %d'%rng.randint(1,4))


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
    g.box(u,-hondo*.5-.01,z-.025,w,hondo+.04,.05,'Mármol')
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
    """A stack of glazed bay windows with a curved front, the mark of Cartagena around 1900."""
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
    if fino and w > 1.05 and pisos > 2 and rng.random() < .72:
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
        f.box(0.,l*((i+.5)/n-.5),.52,w+.1,.045,.018,'Pantalán')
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
        g.box(0.,0.,.025,.2,.2,.05,'Arenisca')
    else:
        g.tube((-.14,0.,.15),(.14,0.,.15),.09,tone,n=8)
        g.box(0.,0.,.04,.16,.12,.08,'Arenisca')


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


carpinterias = ('Blanco','Blanco','Blanco','Blanco','Moldura','Moldura','Moldura','Madera','Persiana verde')


def casa(f, solar, alero, rng, tono, cerca=True, plana=None):
    """One house: a painted front with balconies and bay windows below a lived-in terrace or a tiled roof."""
    x, d = centro(solar)
    low = min(terreno(*p) for p in solar)-.4
    plana = rng.random() < .64 if plana is None else plana
    estilo = rng.choice(('Moldura','Moldura','Caliza blanca','Blanco')), rng.choice(carpinterias), rng.choice(('Persiana verde','Persiana parda','Persiana verde','Blanco','Verde botella'))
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
    if not en_cuadro(x,d,alero):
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

# --- The old town ----------------------------------------------------------------------------

aire = curva([(1.65,-74.),(1.6,-70.),(1.1,-52.),(.3,-38.),(-.5,-27.),(-1.1,-19.2)],.45)         # the lane up to the theatre
mayor = curva([(11.1,-74.),(10.9,-60.),(10.4,-34.),(10.,-14.),(9.6,2.),(8.8,11.6)],.5)         # leads to the town hall


def eje(line, d):
    """Where a street runs at this depth."""
    return interpola([(q,p) for p,q,_ in line],d)


def manzana(d0, d1, left, right):
    """A block between two streets, or between a street and a fixed x."""
    a, b = [(lambda d, v=v: v) if isinstance(v,float) else (lambda d, v=v: eje(v[0],d)+v[1]) for v in (left,right)]
    return [(a(d0),d0),(b(d0),d0),(b(d1),d1),(a(d1),d1)]


izq, der, may, sig = (aire,-1.1), (aire,1.1), (mayor,-1.05), (mayor,1.05)
manzanas = {
    'Calle Gisbert': (manzana(-72.,-55.6,-20.,izq),),
    'San Francisco': (manzana(-43.6,-32.4,-9.6,izq),),
    'Cuesta de la Baronesa': (manzana(-31.,-21.2,-7.8,izq),),
    'Cuatro Santos': (manzana(-72.,-56.6,der,may),manzana(-55.4,-43.4,der,may),manzana(-33.2,-25.4,der,may),manzana(-25.3,-21.2,der,5.1)),
    'Calle Mayor': (manzana(-72.,-54.8,sig,23.),manzana(-53.6,-42.2,sig,23.),manzana(-41.,-30.2,sig,23.),manzana(-29.,-18.2,sig,23.),
                    manzana(-17.,-6.6,sig,23.),manzana(-5.4,3.6,sig,24.)),
    'Calle Real': (manzana(5.,10.4,12.4,25.),),
}


def cinta_suelo(f, line, r0, r1, lift, mat):
    """A strip of paving between two offsets to the right of a line, laid over the ground."""
    for p,q in zip(line,line[1:]):
        quad = [junto(p,r0),junto(p,r1),junto(q,r1),junto(q,r0)]
        f.face([(x,d,terreno(x,d)+lift) for x,d in (quad if r1 > r0 else quad[::-1])],mat)


def plantas(x, d, rng):
    """Storeys: low in front of the theatre, higher towards the viewer and along Calle Mayor."""
    if x > eje(mayor,d):
        return rng.choice((3,3,4,4,5)) if d < -7. else rng.choice((3,3,4)) if d < 4. else rng.choice((2,3,3))
    if d > -32.2:
        return rng.choice((2,2,3) if d < -25. else (2,2,2,3))
    if d > -45.:
        return rng.choice((3,4,4))
    return rng.choice((2,3,3,4,4,5))


def casco(rng):
    """Painted houses with bay windows along the lanes north of the theatre."""
    homes = []
    for name,loops in manzanas.items():
        for loop in loops:
            for solar in solares(loop,rng,8.6):
                solar = limpia(encoge(solar,.012),.5)
                if not solar or area(solar) < 1.6 or flaco(solar):
                    continue
                x, d = centro(solar)
                alero = terreno(x,d)+.64*plantas(x,d,rng)+rng.uniform(.04,.3)
                homes.append((name,solar,alero,rng.choice(tonos+tonos[:5])))
                marca(solar,alero)
    for name,solar,alero,tono in homes:
        x, d = centro(solar)
        casa(Frame('Casco antiguo • '+name),solar,alero,Random(round(97*x+13*d)),tono,-66. < d and en_cuadro(x,d,alero,-.6))


def suelo():
    """Paving in the streets, dry grass and rock on the hill, closed by the quay wall."""
    tree = material('Losa').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    share, mix, wild = add('ShaderNodeAttribute'), add('ShaderNodeMixRGB'), add('ShaderNodeValToRGB')
    noise = add('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = .9, 6.
    link(add('ShaderNodeNewGeometry').outputs['Position'],noise.inputs['Vector'])
    link(noise.outputs['Fac'],wild.inputs[0])
    for t,tone in ((.36,'5f7440'),(.46,'82884a'),(.55,'a99c5c'),(.64,'bfa269'),(.76,'a07d53')):
        e = wild.color_ramp.elements.new(t)
        e.color = color(tone)
    for e in (wild.color_ramp.elements[0],wild.color_ramp.elements[-1]):
        e.color = color('55693c' if e.position < .5 else '9c7a52')
    share.attribute_name = 'Ladera'
    link(share.outputs['Fac'],mix.inputs[0])
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(wild.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    ladera = []
    nx, ny = 132, 176
    def vertex(i, j):
        x = -43.+86.*i/nx
        end = interpola(orilla,x)
        d = -94.+(end+94.)*(1.-(1.-j/ny)**1.25)
        z = terreno(x,d)
        ladera.append(suave((monte(x,d)-.16)/.5))
        return xyz(x,d,z)
    ob = grid_mesh('Road bed',nx,ny,vertex,'Losa')
    ob.data.attributes.new(name='Ladera',type='FLOAT',domain='POINT').data.foreach_set('value',ladera)
    f = Frame('Quay coping')
    for i,((a,b),(c,e)) in enumerate(zip(orilla,orilla[1:])):
        n = hypot(c-a,e-b)
        u, v = (e-b)/n*.42, -(c-a)/n*.42        # towards the town
        z = .03+.008*(i%2)
        f.face([(c,e,mar-.5),(a,b,mar-.5),(a,b,z),(c,e,z)],'Hormigón')
        f.face([(a+u,b+v,z),(c+u,e+v,z),(c,e,z),(a,b,z)],'Caliza')
        f.face([(a+u,b+v,z-.08),(c+u,e+v,z-.08),(c+u,e+v,z),(a+u,b+v,z)],'Caliza')


def calles(rng):
    f = Frame('Calles')
    for line,half_width in ((aire,1.02),(mayor,.98)):
        cinta_suelo(f,line,-half_width,half_width,.016,'Losa clara')
        cinta_suelo(f,line,-.16,.16,.026,'Losa gris')
        for s in (-1,1):
            cinta_suelo(f,line,s*(half_width-.2),s*(half_width-.13),.026,'Losa gris')
    luces = Frame('Farolas')
    for i,p in enumerate(aire):
        if i%12 == 5 and p[1] > -66.:
            x, d = junto(p,.86 if i%24 == 5 else -.86)
            farola(luces.child(x,d,terreno(x,d)),1.05,1,luz=True,watts=13.)
        if i%7 == 2 and -64. < p[1] < -23.:
            # Strings of bulbs over the lane.
            (a,b), (c,e) = junto(p,-1.2), junto(p,1.2)
            line = [(a+(c-a)*t,b+(e-b)*t,terreno(*p[:2])+1.95-1.3*t*(1.-t)) for t in (k/8. for k in range(9))]
            luces.line(line,.007,'Hierro',n=3)
            for q in line[1:-1]:
                luces.lump(q[0],q[1],q[2]-.05,.034,.034,.045,'Bombilla',n=5,bands=2)
    for i,p in enumerate(mayor):
        if i%13 == 6 and -64. < p[1] < 9.:
            x, d = junto(p,.8 if i%26 == 6 else -.8)
            farola(luces.child(x,d,terreno(x,d)),1.1,1,luz=i%26 == 6 or d > -20.,watts=12.)
    # Sheets of canvas shade Calle Mayor in summer, a few between every two crossings.
    lonas = Frame('Calle Mayor • lonas')
    for start in (-62.,-48.6,-37.4,-25.4,-14.4):
        first = min(range(len(mayor)),key=lambda i: abs(mayor[i][1]-start))
        for k in range(3):
            p, q = mayor[first+5*k], mayor[first+5*k+4]
            z = terreno(*p[:2])+2.02
            for i in range(4):
                u, v = [(t-.5)*2.06 for t in (i/4,(i+1)/4)]
                a, b = [z-.075*cos(1.45*w) for w in (u,v)]
                quad = [(*junto(p,u),a),(*junto(p,v),b),(*junto(q,v),b+.02),(*junto(q,u),a+.02)]
                lonas.face(quad,('Moldura','Blanco','Moldura')[k])
                lonas.face([(x,d,h-.014) for x,d,h in reversed(quad)],'Moldura')
                for e in (p,q):
                    lonas.beam((*junto(e,u),a+.01),(*junto(e,v),b+.01),.03,.03,'Hierro')
    gente('Calle del Aire • gente',[(*junto(p,rng.uniform(-.7,.7)),terreno(*p[:2])+.03,rng.randint(1,3)) for p in aire if p[1] > -62. and rng.random() < .34],rng)
    gente('Calle Mayor • gente',[(*junto(p,rng.uniform(-.7,.7)),terreno(*p[:2])+.03,rng.randint(1,3)) for p in mayor if p[1] > -60. and rng.random() < .3],rng)


def calle_gisbert(rng):
    """The street that rounds the foot of the hill, with parked cars and young trees."""
    f = Frame('Calle Gisbert')
    calle = curva([(-11.2,-62.),(-11.4,-50.),(-11.3,-44.),(-10.9,-36.),(-10.1,-32.9),(-8.2,-31.7),(-1.6,-31.7)],.5)
    cinta_suelo(f,calle,-.55,.6,.014,'Asfalto')
    for r in (-.85,.6):
        cinta_suelo(f,calle,r,r+.3,.03,'Losa clara')
    for i,p in enumerate(calle):
        if i%3 == 1 and p[1] < -34. and rng.random() < .66:
            x, d = junto(p,.3)
            coche(f.child(x,d,terreno(x,d)+.015,degrees(p[2])+rng.choice((0.,180.))),.8,rng.choice(pinturas),rng.random() < .25)
        if i%5 == 2 and p[1] < -33.:
            x, d = junto(p,-.95)
            arbol(f.child(x,d,terreno(x,d)),'Plane trees • Calle Gisbert','Ficus',rng.uniform(1.3,1.7),rng.uniform(.6,.75),rng,7,.8)
        if i%13 == 6:
            x, d = junto(p,.78)
            farola(f.child(x,d,terreno(x,d)),1.1,1,luz=i%26 == 6,watts=12.)
    gente('Calle Gisbert • gente',[(*junto(p,rng.choice((-.7,.76))),terreno(*p[:2])+.04,rng.randint(1,2)) for p in calle if rng.random() < .22],rng)


plazuela = [(-9.6,-54.4),(-.05,-54.4),(-.15,-44.8),(-9.6,-44.8)]


def plaza_san_francisco(rng):
    """Two old rubber trees, a kiosk and café tables."""
    f = Frame('Plaza de San Francisco')
    z = nivel+.03
    prisma(f,plazuela,nivel-.2,z,'Losa clara')
    for x,d,r in ((-6.6,-49.6,1.35),(-2.5,-49.2,1.25)):
        g = f.child(x,d,z)
        torno(g,[(0.,r),(.16,r)],'Caliza',16,lid=False)
        anillo(g,r-.16,r,.16,'Caliza',-pi,pi,18)
        anillo(g,0.,r-.16,.1,'Tierra',-pi,pi,18)
        for i in range(6):
            a = 1.05*i+rng.random()*.4
            g.line([(.1*cos(a),.1*sin(a),.06),(.16*cos(a),.16*sin(a),.7),(.62*cos(a),.62*sin(a),1.35)],.1,'Corteza',n=6)
            g.tube((.1*cos(a+.4),.1*sin(a+.4),.45),(.5*cos(a+.4),.5*sin(a+.4),.04),.06,'Corteza',.03,n=5)
        arbol(g,'Evergreen canopy • San Francisco','Ficus',2.35,1.9,rng,17,.62,False)
    k = f.child(-4.5,-52.6,z)
    torno(k,[(0.,.42),(.66,.42)],'Persiana verde',8)
    torno(k,[(.26,.43),(.56,.43)],ventanas[5],8)
    torno(k,[(.66,.62),(.71,.62),(.96,.16),(1.06,.02)],'Zinc',8)
    for i in range(11):
        x, d = -8.6+.74*(i%6)+.2*(i//6), -46.-.74*(i//6)
        sombrilla(f.child(x,d,z,rng.uniform(0.,360.)),.36,('Moldura','Verde','Moldura','Rojo')[i%4])
    for x,d,a in ((-4.55,-49.8,90.),(-8.8,-51.4,90.),(-1.,-47.2,0.),(-6.4,-53.6,0.)):
        banco(f.child(x,d,z,a))
    for x,d,luz in ((-8.8,-53.6,0),(-4.6,-47.4,1),(-.7,-53.2,1),(-8.9,-47.6,1)):
        farola(f.child(x,d,z),1.15,2,luz=bool(luz),watts=13.)
    gente('Plaza de San Francisco • gente',[(rng.uniform(-9.,-.6),rng.choice((rng.uniform(-53.8,-51.4),rng.uniform(-47.6,-45.2))),z,rng.randint(1,3)) for _ in range(20)],rng)


solar_foro = [(eje(aire,-42.2)+1.1,-42.2),(eje(mayor,-42.2)-1.05,-42.2),(eje(mayor,-34.4)-1.05,-34.4),(eje(aire,-34.4)+1.1,-34.4)]


def solar_romano(rng):
    """An empty plot: Roman walls under the open sky, and an old front that is held up by steel props."""
    z = nivel
    f = Frame('Solar del foro')
    f.face([(*p,z+.012) for p in solar_foro],'Tierra')
    x0, x1 = solar_foro[0][0]+.3, solar_foro[1][0]-.3
    d0 = solar_foro[0][1]
    muros = [((.4,1.5),(4.1,1.7)),((.4,1.5),(.55,5.8)),((.55,5.8),(4.2,6.)),((4.1,1.7),(4.2,6.)),((2.2,1.6),(2.3,3.8)),((.5,3.7),(4.15,3.9)),
             ((5.2,1.2),(5.35,5.)),((5.35,4.),(x1-x0-.2,4.2)),((6.6,1.3),(6.7,3.2))]
    for a,b in muros:
        g, w = pared(f,(x0+a[0],d0+a[1]),(x0+b[0],d0+b[1]),z)
        n = max(2,round(w/.34))
        for i in range(n):
            h = rng.uniform(.1,.34)
            g.box(w*((i+.5)/n-.5),0.,h*.5,w/n+.01,.2,h,rng.choice(('Arenisca','Arenisca','Arenisca clara','Roca','Caliza gastada')))
    # A floor of small tiles, and column stumps along a paved street.
    f.face([(x0+.7,d0+1.8,z+.03),(x0+2.1,d0+1.9,z+.03),(x0+2.2,d0+3.5,z+.03),(x0+.75,d0+3.4,z+.03)],'Moldura')
    for i in range(5):
        for j in range(5):
            if (i+j)%2:
                a, b = x0+.86+.25*i, d0+1.98+.27*j
                f.face([(a,b,z+.036),(a+.2,b,z+.036),(a+.2,b+.2,z+.036),(a,b+.2,z+.036)],'Travertino rojo' if (i*j)%3 else 'Azul marino')
    for i in range(5):
        g = f.child(x0+4.7,d0+1.5+.92*i,z)
        torno(g,[(0.,.12),(.06,.12),(.07,.09),(rng.choice((.3,.5,.75,1.05)),.085)],rng.choice(('Caliza','Travertino rojo','Caliza gastada')),9)
    # The front of a house that is gone. Slanted props of grey steel stand in the plot before it.
    g = f.child(x0+4.4,d0+7.2,z)
    ancho, alto, pisos = 4.1, 2.62, 4
    huecos = [(u,.12+.63*j,.27,.42) for j in range(pisos) for u in (-1.6,-.8,0.,.8,1.6)]
    wall(g,ancho,alto,huecos,'Fachada Rosa',.12)
    for u,h,w,q in huecos:
        for e in (-1,1):
            g.box(u+e*(w*.5+.025),-.012,h+q*.5,.05,.03,q+.1,'Moldura')
        g.box(u,-.02,h+q+.035,w+.14,.06,.05,'Moldura')
        if h > .5:
            g.box(u,-.09,h-.03,w+.16,.2,.04,'Mármol')
            g.box(u,-.18,h+.18,w+.16,.016,.016,'Hierro')
            for i in range(6):
                panel(g,u+(w+.14)*(i/5-.5),-.18,h+.09,.012,.18,'Hierro')
    g.box(0.,.04,alto+.03,ancho+.12,.24,.08,'Moldura')
    for u in (-1.2,1.2):
        g.box(u,-1.25,.09,.34,.5,.18,'Hormigón')
        g.box(u,-.2,1.36,.06,.06,2.4,'Acero')
        g.beam((u,-1.2,.16),(u,-.22,2.2),.055,.055,'Acero')
        g.beam((u,-1.05,.16),(u,-.22,1.1),.045,.045,'Acero')
    for h in (.66,1.93):
        g.box(0.,-.26,h,3.7,.045,.045,'Acero')
    # A hoarding with a gate and wild flowers.
    h, w = pared(f,solar_foro[0],solar_foro[1],z)
    n = round(w/.3)
    for i in range(n):
        h.box(w*((i+.5)/n-.5),.06,.16,.27,.02,.32,'Zinc claro' if i%7 else 'Verde')
    for _ in range(30):
        x, d = rng.uniform(x0,x1), d0+rng.uniform(.4,6.)
        k = f.child(x,d,z)
        if rng.random() < .2:
            pita(k,rng.uniform(.16,.26),rng)
        else:
            k.child(name='Terrace flowers • solar').lump(0.,0.,.06,rng.uniform(.1,.24),rng.uniform(.1,.2),.1,rng.choice(('Olivo 2','Olivo 3','Ficus 5','Olivo 4')),rng,n=6,bands=3)
    palmera(f.child(x0+6.,d0+2.5,z),2.3,rng)
    gente('Solar del foro • gente',[(x0+3.2,d0+2.8,z+.02,2),(x0+1.6,d0+5.,z+.02,1),(x0+5.9,d0+3.4,z+.02,2)],rng,.31)


def plaza_teatro(rng):
    """The small square in front of the ruins, with trees, tables and a railing above the portico."""
    f = Frame('Plaza del Teatro')
    z = nivel+.02
    line = [mundo(teatro,x,d) for x,d in ((-5.2,-7.1),(-1.7,-7.1),(1.7,-7.1),(4.95,-7.1),(4.95,-3.2))]
    for k,(a,b) in enumerate(zip(line,line[1:])):
        g, w = pared(f,a,b,z)
        g.box(0.,0.,.05,w,.12,.1,'Caliza')
        g.box(0.,0.,.42,w,.03,.03,'Acero')
        for i in range(k > 0,round(w/.42)+1):
            g.box(w*(i/round(w/.42)-.5),0.,.25,.025,.025,.34,'Acero')
        panel(g,0.,-.004,.24,w-.05,.26,'Cristal')
    for x,d in ((-5.4,-16.4),(-2.7,-17.4),(1.4,-15.9),(4.1,-13.),(7.2,-10.2)):
        g = f.child(x,d,z)
        torno(g,[(0.,.34),(.12,.34)],'Caliza',10)
        arbol(g.child(0.,0.,.08),'Plane trees • Plaza del Teatro','Ficus' if x > 0. else 'Olivo',rng.uniform(1.4,1.7),.78,rng,8,.8)
    for i in range(10):
        x, d = 1.2+.76*(i%5)+.16*(i//5), -19.4+.78*(i//5)
        sombrilla(f.child(x,d,z,rng.uniform(0.,360.)),.37,('Moldura','Rojo','Moldura')[i%3])
    for x,d,a in ((-4.4,-14.6,30.),(-.8,-14.4,30.),(2.2,-12.9,30.),(7.9,-13.2,90.)):
        banco(f.child(x,d,z,a))
    for x,d,luz in ((-6.4,-14.2,1),(-2.4,-14.7,1),(1.9,-14.4,1),(5.4,-11.9,1),(8.4,-8.9,1),(7.9,-16.2,1)):
        farola(f.child(x,d,z,30.),1.2,2,luz=bool(luz),watts=12.)
    # A stele with the name of the site.
    g = f.child(-.6,-17.6,z,12.)
    g.box(0.,0.,.42,.52,.1,.84,'Travertino rojo')
    for k,w in ((.7,.34),(.62,.26),(.5,.36),(.43,.3)):
        g.box(0.,-.054,k,w,.012,.03,'Mármol')
    gente('Plaza del Teatro • gente',[(x,d,z+.01,rng.randint(1,3)) for x,d in ((rng.uniform(-6.,8.6),rng.uniform(-18.6,-9.)) for _ in range(40)) if en_teatro(x,d)[1] < -7.4],rng)


# --- The castle and its park -----------------------------------------------------------------

castillo = -12.4, -19.4


def fortaleza(rng):
    """What is left of Concepción castle: the keep with its vaults, and a wall around the top of the hill."""
    x0, d0 = castillo
    z = terreno(x0,d0)
    f = Frame('Castillo de la Concepción',x0,d0,z,16.)
    planta = [(-2.7,-2.),(-1.2,-2.5),(1.4,-2.3),(2.5,-1.2),(2.4,1.4),(.6,2.2),(-2.2,1.9)]
    for a,b in zip(planta,planta[1:]+planta[:1]):
        g, w = pared(f,a,b)
        g.face([(-w*.5-.04,-.12,-1.5),(w*.5+.04,-.12,-1.5),(w*.5,0.,.34),(-w*.5,0.,.34)],'Muralla')
        g.box(0.,.1,.36,w+.1,.26,.08,'Caliza gastada')
        for i in range(round(w/.34)):
            if rng.random() < .82:
                g.box(w*((i+.5)/round(w/.34)-.5),.08,.48,.2,.16,.18,'Muralla')
    f.face([(*p,.3) for p in planta],'Losa clara')
    # The keep. Its battlements were rebuilt.
    k = f.child(-.3,.2)
    k.box(0.,0.,1.55,2.05,1.9,3.1,'Muralla')
    k.box(0.,0.,.42,2.2,2.05,.3,'Caliza gastada')
    k.box(0.,0.,2.62,2.13,1.98,.07,'Caliza gastada')
    for a,m,n in ((0.,2.05,1.9),(90.,1.9,2.05),(180.,2.05,1.9),(270.,1.9,2.05)):
        g = k.child(0.,0.,0.,a).child(0.,-n*.5)
        for i in (range(5) if a%180. == 0. else range(1,4)):
            g.box(m*(i/4-.5)*.88,.1,3.2,.24,.2,.24,'Muralla')
        for u in (-.5,.5):
            arco(g.child(u,0.,.72),.34,.46,.17,.05,'Caliza','Sombra',n=7)
            arco(g.child(u,0.,1.86),.2,.3,.1,.04,'Caliza','Sombra',n=6)
    k.box(.5,.42,3.35,.62,.62,.6,'Muralla')
    k.box(.5,.42,3.68,.7,.7,.07,'Caliza gastada')
    f.box(1.7,.5,.72,.9,1.3,.9,'Arenisca')
    tejado(f,[(1.25,-.15),(2.15,-.15),(2.15,1.15),(1.25,1.15)],1.18,.4)
    tricolour('Castillo • Bandera',*mundo(k,-.55,.4),z+3.1,.5,('c8382d','f0bb3f','c8382d'),.2)
    f.light('Castillo',(-.4,-1.9,.5),20.,.2,'ffcb90',(-.3,-.7,2.2))
    f.light('Castillo',(1.7,-1.4,.5),12.,.2,'ffcb90',(.6,0.,2.2))
    return [mundo(f,*p) for p in planta]


def nivelada(h, d0, d1, paso=.5):
    """The line at height h on the side of the hill that looks at the square, from back to front."""
    eje_loma = [p for p in curva([(x,d) for x,d,*_ in loma[3::-1]],.4) if d1 < p[1] < d0]
    out = []
    for p in eje_loma:
        a, b = 0., 15.
        for _ in range(24):
            r = (a+b)*.5
            a, b = (r,b) if monte(*junto(p,-r)) > h else (a,r)
        out.append(junto(p,-a))
    return reparte([tuple(sum(q[k] for q in out[max(0,i-2):i+3])/len(out[max(0,i-2):i+3]) for k in (0,1)) for i in range(len(out))],paso)


def bancales(f, rng):
    """Terraces: walls of rubble along the slope, each with a gravel walk behind a low parapet."""
    lines = []
    for h,d0,d1,alto in ((1.,-13.,-46.,.62),(2.3,-13.6,-44.,.62),(3.5,-22.4,-41.,.55)):
        line = nivelada(h,d0,d1)
        lines.append(line)
        for i,(p,q) in enumerate(zip(line,line[1:])):
            z = [terreno(*r[:2]) for r in (p,q)]
            top = [v+alto*.62 for v in z]
            a, b, c, e = p[:2], q[:2], junto(q,.17), junto(p,.17)
            f.face([(*a,z[0]-.5),(*b,z[1]-.5),(*b,top[1]+.12),(*a,top[0]+.12)][::-1],'Muralla')
            f.face([(*a,top[0]+.12),(*b,top[1]+.12),(*c,top[1]+.12),(*e,top[0]+.12)][::-1],'Caliza')
            f.face([(*e,top[0]-.1),(*c,top[1]-.1),(*c,top[1]+.12),(*e,top[0]+.12)],'Muralla')
            g, k = junto(q,.95), junto(p,.95)
            f.face([(*e,top[0]),(*c,top[1]),(*g,top[1]+.02),(*k,top[0]+.02)][::-1],'Losa clara')
            if i%4 == 1:
                w, l = pared(f,p[:2],q[:2],top[0]+.12)
                w.box(0.,0.,.03,.26,.26,.24,'Caliza')
                if i%8 == 1:
                    maceta(w.child(0.,0.,.14),.08,rng)
        for p,q,e in ((line[0],line[1],-1.),(line[-2],line[-1],1.)):
            w, l = pared(f,p[:2],q[:2],terreno(*(p if e < 0. else q)[:2])+alto*.62)
            w.box(e*l*.5,-.46,-.32,.3,1.24,1.,'Muralla')
            w.box(e*l*.5,-.46,.21,.38,1.32,.07,'Caliza')
    return lines


def parque(rng, planta):
    """Parque Torres: terraces, walks, stone pines, palms and agaves on the slope."""
    f = Frame('Parque Torres')
    andenes = bancales(f,rng)
    # Stairs join the terraces.
    for i,k in ((0,16),(1,26),(0,40)):
        a, b = junto(andenes[i][k],.5), junto(andenes[i+1][min(k,len(andenes[i+1])-1)],-.05)
        g, w = pared(f,a,b)
        z0, z1 = terreno(*a)+.3, terreno(*b)+.36
        n = max(4,round((z1-z0)/.13))
        for j in range(n):
            g.box(w*((j+.5)/n-.5),0.,z0+(z1-z0)*(j+1)/n-.3,w/n+.01,.62+.012*(j%2),.6,'Caliza')
        for e in (-1,1):
            g.beam((-w*.5,e*.36,z0+.1),(w*.5,e*.36,z1+.1),.2,.09,'Muralla')
    ways = [curva([(-11.4,-14.8),(-11.6,-10.8),(-10.9,-5.6),(-10.6,.6),(-8.8,4.4)],.4),
            curva([(-15.6,-20.4),(-17.4,-24.6),(-19.8,-28.6),(-20.6,-35.),(-23.,-42.)],.4)]
    for line in ways:
        cinta_suelo(f,line,-.3,.3,.07,'Losa clara')
        for p,q in zip(line,line[1:]):
            for e in (-1,1):
                a, b = junto(p,e*.35), junto(q,e*.35)
                f.beam((*a,terreno(*a)+.05),(*b,terreno(*b)+.05),.12,.08,'Caliza')
    for line,k,first in ((andenes[0],15,3),(andenes[1],15,9),(ways[0],14,8),(ways[1],15,6)):
        for i,p in enumerate(line):
            if i%k == first:
                x, d = junto(p,.42)
                farola(f.child(x,d,terreno(x,d)+(.34 if line in andenes else 0.)),.95,1,luz=i%(2*k) == first,watts=13.)
    # A pergola with roses on the terrace before the castle.
    g = f.child(-9.6,-24.6,terreno(-9.6,-24.6)+.3,64.)
    for i in range(6):
        for e in (-1,1):
            g.tube((.5*(i-2.5),e*.34,-.6),(.5*(i-2.5),e*.34,.62),.045,'Cal',n=7)
        g.box(.5*(i-2.5),0.,.68,.05,.95,.05,'Madera')
    for e in (-1,1):
        g.box(0.,e*.34,.63,2.9,.06,.06,'Madera')
    rosas = g.child(name='Bougainvillea • Parque Torres')
    tone = [f'Flor {i}' for i in range(4)]
    for i in range(8):
        rosas.spray(rng.uniform(-1.3,1.3),rng.uniform(-.34,.34),.74,.24,.2,.13,tone[rng.randint(0,2)],rng,n=5,shades=tone)
    puestos = []
    def libre(x, d, r):
        return (all(hypot(x-p[0],d-p[1]) > .46+.3*r for line in ways for p in line) and not dentro(planta,x,d,-.7-.3*r)
                and all(hypot(x-junto(p,.45)[0],d-junto(p,.45)[1]) > .62+.2*r for line in andenes for p in line)
                and all(hypot(x-a,d-b) > .62*(r+q) for a,b,q in puestos) and hypot(x+9.6,d+24.6) > 1.1+.4*r)
    for _ in range(2600):
        x, d = rng.uniform(-25.,-5.4), rng.uniform(-52.,5.)
        h = monte(x,d)
        u, v = en_teatro(x,d)
        if h < .3 or hypot(u,v) < borde+.8 and v > -2. or max(abs(u)-6.3,v,-7.8-v) < .4 or altura(x,d) > -5. or -55. < d < -44.2 and x > -10.2:
            continue
        kind = rng.random()
        r = .95 if kind < .3 else .8 if kind < .48 else .34
        if not libre(x,d,r):
            continue
        puestos.append((x,d,r))
        g, z = f.child(x,d,terreno(x,d),rng.uniform(0.,360.)), terreno(x,d)
        bajo = d > -14.                      # nothing tall in front of the seats
        if kind < .3:
            arbol(g,'Pinus pinea • Parque Torres','Pino',rng.uniform(1.,1.3) if bajo else rng.uniform(1.7,2.4),rng.uniform(.7,.8) if bajo else rng.uniform(.95,1.25),rng,8,.46)
        elif kind < .4 and not bajo:
            palmera(g,rng.uniform(1.8,2.7),rng)
        elif kind < .48 and not bajo:
            cipres(g,rng.uniform(1.7,2.4),rng)
        elif kind < .62:
            pita(g,rng.uniform(.2,.36),rng)
        elif kind < .72:
            f.child(name='Worn stone').child(x,d,z).lump(0.,0.,.02,rng.uniform(.14,.34),rng.uniform(.12,.26),rng.uniform(.1,.2),rng.choice(('Roca','Arenisca')),rng,n=6)
        else:
            mata(g,rng.uniform(.15,.3),rng,rng.choice((None,None,0,1,3)))
    spots = [(*junto(p,rng.uniform(-.15,.15)),terreno(*p[:2])+.09,rng.choice((1,2,2,3))) for line in ways for p in line if rng.random() < .12]
    spots += [(*junto(p,.55),terreno(*p[:2])+.4,rng.choice((1,2,2,3))) for line in andenes for p in line if rng.random() < .16]
    gente('Parque Torres • gente',spots,rng,.31)


# --- Santa María la Vieja ----------------------------------------------------------------------

vieja = -7.9, 8.6


def catedral_vieja(rng):
    """The roofless old cathedral on top of the seats, in ruins since 1939."""
    z = terreno(*vieja)-.05
    f = Frame('Santa María la Vieja',*vieja,z,16.)
    f.x, f.d, f.z = [.88*v for v in (f.x,f.d,f.z)]
    piedra = lambda: rng.choice(('Arenisca','Arenisca','Arenisca clara','Muralla'))
    f.box(0.,1.2,-.4,6.4,3.4,.9,'Muralla')
    f.box(0.,1.2,.06,6.2,3.2,.04,'Losa')
    # Two arcades. The front one has lost its wall, the far one still stands to the eaves.
    for d,n,alto,caido in ((-.2,5,1.55,(0,1)),(1.15,5,1.75,(3,)),(2.6,6,2.3,())):
        paso = 6./n
        for i in range(n+1):
            h = alto*(.52 if i in caido or i-1 in caido and i-1 == 0 else 1.)
            f.box(-3.+paso*i,d,h*.5-.05,.26,.28,h+.1,piedra())
            f.box(-3.+paso*i,d,alto*.52,.34,.36,.06,'Caliza')
        for i in range(n):
            if i in caido:
                continue
            g = f.child(-3.+paso*(i+.5),d-.12)
            dintel(g,paso-.24,alto*.52,min(.5*paso-.12,alto*.3),.24,piedra(),(alto*rng.uniform(.95,1.05),alto*rng.uniform(.95,1.05)),8)
            if d > 2.:
                for u in (-.0,):
                    f.box(-3.+paso*(i+.5),d,alto+.02+.08*(i%2),paso*.8,.26,.16+.14*(i%2),piedra())
    # The end wall with a round window, the stump of the tower and a neo-Romanesque porch.
    g = f.child(-3.1,1.2,0.,90.)
    dintel(g.child(0.,-.12),1.1,.9,.55,.26,'Arenisca',(2.5,2.2),10)
    for u,h in ((-.98,2.54),(.98,2.24)):
        g.box(u,0.,h*.5-.05,.88,.27,h+.1,'Arenisca')
    t = f.child(3.5,2.2)
    t.box(0.,0.,1.5,1.05,1.05,3.1,'Arenisca clara')
    for q in (1.1,2.2,3.05):
        t.box(0.,0.,q,1.15,1.15,.07,'Caliza')
    for a in range(4):
        e = t.child(0.,0.,0.,90.*a).child(0.,-.525)
        arco(e.child(0.,0.,2.3),.36,.32,.18,.05,'Caliza','Sombra',n=7)
        arco(e.child(0.,0.,1.3),.2,.32,.1,.04,'Caliza','Sombra',n=6)
    for x,d,h in ((-.36,-.36,.5),(.34,-.36,.22),(.36,.36,.36),(-.36,.36,.62)):
        t.box(x,d,3.08+h*.5,.32,.32,h,piedra())
    p = f.child(-.9,-.75)
    p.prism([(-.62,0.),(.62,0.),(.62,1.05),(0.,1.5),(-.62,1.05)],-.1,.45,'Caliza gastada')
    arco(p.child(0.,-.1),.52,.5,.26,.1,'Arenisca','Sombra',n=8)
    for x,d in ((1.2,.5),(-1.1,1.9),(-2.3,.6),(2.4,1.8)):
        torno(f.child(x,d,.06),[(0.,.16),(.08,.16),(.1,.11),(rng.uniform(.4,.9),.1)],'Caliza gastada',10)
    f.light('Santa María la Vieja',(1.,.5,.4),20.,.25,'ffc88a',(1.4,2.6,1.6))
    f.light('Santa María la Vieja',(-2.,.5,.4),14.,.25,'ffc88a',(-1.8,2.6,1.4))
    marca([mundo(f,*q) for q in ((-3.3,-.5),(4.,-.5),(4.,2.9),(-3.3,2.9))],z+1.6)


# --- The town hall and its neighbours --------------------------------------------------------

def redondea(loop, r, n=6):
    """Round the corners of a convex outline. Returns the points and the straight sides between them."""
    out, rectos = [], []
    m = len(loop)
    for i in range(m):
        a, b, c = loop[i-1], loop[i], loop[(i+1)%m]
        u = atan2(b[1]-a[1],b[0]-a[0])
        v = atan2(c[1]-b[1],c[0]-b[0])
        w = (v-u)%(2*pi)
        t = r*sin(w*.5)/cos(w*.5)
        cx, cy = b[0]-t*cos(u)-r*sin(u), b[1]-t*sin(u)+r*cos(u)
        for k in range(n+1):
            q = u+w*k/n
            out.append((cx+r*sin(q),cy-r*cos(q)))
    for i in range(m):
        rectos.append((out[i*(n+1)+n],out[((i+1)%m)*(n+1)]))
    return out, rectos


def cupula(f, r, h, mat='Zinc', costillas=8, linterna=True):
    """A tall ribbed zinc dome with round windows, a lantern and a finial."""
    line = [(0.,1.06*r),(.05*h,1.06*r),(.06*h,.98*r),(.26*h,.97*r),(.46*h,.86*r),(.62*h,.68*r),(.74*h,.46*r),(.8*h,.3*r)]
    torno(f,line,mat,16)
    for i in range(costillas):
        a = 2*pi*(i+.5)/costillas
        pts = [((s+.012)*cos(a),(s+.012)*sin(a),z) for z,s in line[2:]]
        f.line(pts,.022*r**.5,'Zinc claro',n=4)
        g = f.child(0.,0.,.22*h,degrees(a+pi/costillas)+90.).child(0.,-.98*r)
        torno_plano(g,.13*r**.5,.02)
    if linterna:
        torno(f,[(.8*h,.32*r),(.83*h,.32*r)],'Zinc claro',10)
        torno(f,[(.83*h,.2*r),(.92*h,.2*r)],ventanas[5],8)
        torno(f,[(.92*h,.28*r),(.94*h,.28*r),(1.02*h,.1*r),(1.06*h,.03*r)],mat,10)
        f.tube((0.,0.,1.04*h),(0.,0.,1.2*h),.016,'Dorado',n=4)


def torno_plano(g, r, out):
    """A round window in a raised rim, facing the front of the frame."""
    ring = [(r*cos(2*pi*i/12),r*sin(2*pi*i/12)) for i in range(12)]
    g.face([(1.4*x,-out,1.4*z) for x,z in ring],'Zinc claro')
    g.face([(x,-out-.006,z) for x,z in ring],ventanas[3])


ayuntamiento = 7.9, 19.8


def consistorio():
    """The town hall of 1907: a triangle of white marble with rounded corners and zinc domes."""
    x0, d0 = ayuntamiento
    z = terreno(x0,d0)
    f = Frame('Palacio Consistorial',x0,d0,z-.02,4.)
    planta = [(-3.3,-1.7),(3.1,-1.7),(.5,3.7)]
    loop, rectos = redondea(planta,.8)
    alto, pisos = 2.75, (.0,.98,1.86)
    prisma(f,loop,-.4,alto,'Mármol')
    fuera, _ = redondea([(-3.62,-1.86),(3.42,-1.86),(.5,4.14)],.9)
    fuera2, _ = redondea([(-3.44,-1.78),(3.24,-1.78),(.5,3.92)],.84)
    prisma(f,fuera2,-.4,.14,'Mármol gris')
    for h0,h1,q in ((.9,.96,fuera2),(1.8,1.84,fuera2),(alto-.16,alto-.06,fuera2),(alto-.06,alto+.02,fuera)):
        prisma(f,q,h0,h1,'Mármol')
        f.face([(*p,h0) for p in reversed(q)],'Mármol')
    # Bays between pilasters on the three fronts, then a window on each facet of the round corners.
    for a,b in rectos:
        g, w = pared(f,a,b)
        n = max(2,round(w/.56))
        for i in range(n+1):
            g.box(w*(i/n-.5),-.03,1.72,.085,.06,1.7,'Mármol')
            g.box(w*(i/n-.5),-.04,2.5,.13,.08,.09,'Caliza blanca')
        for i in range(n):
            u = w*((i+.5)/n-.5)
            arco(g.child(u,0.,.12),.3,.4,.15,.05,'Caliza blanca',ventanas[(4,5,3)[i%3]],n=7)
            arco(g.child(u,0.,1.),.25,.44,.125,.045,'Caliza blanca',ventanas[(3,0,5,1)[i%4]],n=6)
            g.box(u,-.08,1.0,.42,.16,.04,'Mármol')
            g.box(u,-.15,1.17,.42,.02,.02,'Hierro')
            for k in range(6):
                panel(g,u+.4*(k/5-.5),-.15,1.09,.012,.16,'Hierro')
            g.box(u,-.012,2.18,.3,.05,.56,'Caliza blanca')
            panel(g,u,-.04,2.18,.21,.46,ventanas[(0,3,1,4)[(i+1)%4]])
    m = 7
    for c in range(3):
        for k in range(6):
            a, b = loop[c*m+k], loop[c*m+k+1]
            g, w = pared(f,a,b)
            if k in (1,2,3,4):
                arco(g.child(0.,0.,.12),w*.6,.42,.09,.03,'Caliza blanca',ventanas[(5,4)[k%2]],n=6)
                for h,q in ((1.02,.52),(1.92,.46)):
                    g.box(0.,-.012,h+q*.5,w*.8,.04,q+.08,'Caliza blanca')
                    panel(g,0.,-.034,h+q*.5,w*.58,q,ventanas[(3,5,0,4)[(k+int(h*2))%4]])
            else:
                g.box(0.,-.02,1.72,w*.5,.06,1.7,'Mármol')
    # A balustrade, the mansard behind it and three domes over the corners.
    for a,b in rectos:
        g, w = pared(f,a,b,alto)
        g.box(0.,.02,.28,w+.1,.09,.05,'Mármol')
        for i in range(round(w/.1)):
            g.box(w*((i+.5)/round(w/.1)-.5),.02,.14,.035,.04,.24,'Mármol')
        for i in range(round(w/1.1)+1):
            g.box(w*(i/round(w/1.1)-.5),.02,.18,.13,.13,.36,'Mármol')
            g.lump(w*(i/round(w/1.1)-.5),.02,.43,.06,.06,.08,'Mármol',n=6)
    dentro_, _ = redondea([(-2.95,-1.5),(2.8,-1.5),(.46,3.3)],.7)
    arriba, _ = redondea([(-2.3,-1.12),(2.2,-1.12),(.44,2.5)],.5)
    for i in range(len(dentro_)):
        j = (i+1)%len(dentro_)
        f.face([(*dentro_[i],alto),(*dentro_[j],alto),(*arriba[j],alto+.62),(*arriba[i],alto+.62)],'Zinc')
    f.face([(*p,alto+.62) for p in arriba],'Zinc claro')
    for x in (-1.5,-.75,.75,1.5):
        g = f.child(x,-1.36,alto+.24)
        g.box(0.,.06,.08,.34,.3,.36,'Mármol')
        torno_plano(g.child(0.,-.09,.1),.09,.012)
    # Centre of the front: a clock in a curved gable.
    g = f.child(0.,-1.72,alto)
    g.prism([(-.72,.0),(.72,.0),(.66,.3),(.42,.56),(.2,.86),(0.,.93),(-.2,.86),(-.42,.56),(-.66,.3)],-.1,.34,'Mármol')
    ring = [(.23*cos(2*pi*i/16),.46+.23*sin(2*pi*i/16)) for i in range(16)]
    g.face([(x*1.2,-.112,.46+(q-.46)*1.2) for x,q in ring],'Zinc')
    g.face([(x,-.12,q) for x,q in ring],'Bombilla')
    g.beam((0.,-.128,.46),(0.,-.128,.62),.028,.01,'Hierro')
    g.beam((0.,-.128,.46),(.1,-.128,.42),.028,.01,'Hierro')
    for (x,d),r,h in zip(((-2.42,-.98),(2.3,-.98),(.48,2.48)),(.86,.66,.66),(2.05,1.5,1.5)):
        g = f.child(x,d,alto)
        torno(g,[(0.,r*1.1),(.34,r*1.1)],'Mármol',16)
        torno(g,[(.34,r*1.2),(.4,r*1.2)],'Mármol',16)
        cupula(g.child(0.,0.,.4),r,h)
    tricolour('Ayuntamiento • Bandera',*mundo(f,0.,-1.4),z+alto+.9,.62,('c8382d','f0bb3f','c8382d'),.3)
    for x,w in ((-2.2,26.),(.1,18.),(2.3,22.)):
        f.light('Palacio Consistorial',(x,-3.4,.3),w,.25,'ffe0b0',(x,-1.4,2.1))
    marca([mundo(f,*p) for p in planta],z+alto)


def pabellon(name, x, d, z, turn, w, l, h, pisos, tono, rng, *, vano=.56, teja=None, slope=.36, arcos=False, marco='Moldura', cerca=True):
    """A long regular building below a hipped roof: barracks, warehouses, naval offices."""
    f = Frame(name,x,d,z,turn)
    loop = [(-w*.5,-l*.5),(w*.5,-l*.5),(w*.5,l*.5),(-w*.5,l*.5)]
    prisma(f,loop,-1.2,h,tono)
    f.box(0.,0.,h-.03,w+.14,l+.14,.09,marco)
    f.box(0.,0.,.06,w+.06,l+.06,.2,'Caliza gastada')
    tejado(f,loop,h+.02,slope,(),teja or tejas[0],.12)
    paso = h/pisos
    for a,b in ((loop[0],loop[1]),(loop[1],loop[2]),(loop[3],loop[0])):
        g, n = pared(f,a,b)
        p, q = mundo(f,*a), mundo(f,*b)
        if de_frente(p,q) < .1:
            continue
        m = max(1,round(n/vano))
        for j in range(pisos):
            for i in range(m):
                u = n*((i+.5)/m-.5)
                if not j and arcos:
                    arco(g.child(u,0.,.1),.34,paso*.42,.17,.05,marco,rng.choice(('Puerta',ventanas[4],ventanas[5])),n=6)
                elif cerca:
                    g.box(u,-.008,paso*(j+.5),.28,.03,paso*.62,marco)
                    panel(g,u,-.026,paso*(j+.5),.18,paso*.52,cristal(rng))
                else:
                    panel(g,u,-.01,paso*(j+.5),.2,paso*.5,cristal(rng))
    marca([mundo(f,*p) for p in loop],z+h)
    return f


def frente_maritimo(rng):
    """The old naval barracks, now a university, above the sea wall, and the houses between the theatre and the harbour."""
    for x,d,w,l,h in ((-14.4,14.9,10.8,2.3,2.),(-19.2,11.4,2.3,5.4,2.),(-10.,16.2,2.4,4.,2.)):
        z = terreno(x,d)-.1
        pabellon('Antiguo cuartel de Antigones',x,d,z,20.,w,l,h,3,'Fachada Vainilla',rng,arcos=True,vano=.52)
    homes = []
    for x,d,w,l,p in ((-3.4,14.6,2.1,2.,2),(-1.1,15.4,1.9,2.1,2),(.9,14.2,2.,2.,2),(2.9,12.6,2.,2.3,2),(4.9,11.4,1.8,2.2,2),(-5.4,16.2,1.7,1.9,2)):
        c, s = cos(radians(20.)), sin(radians(20.))
        loop = [(x+a*w*.5*c-b*l*.5*s,d+a*w*.5*s+b*l*.5*c) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        alero = terreno(x,d)+.6*p+rng.uniform(.05,.2)
        homes.append((loop,alero,rng.choice(tonos)))
        marca(loop,alero)
    for loop,alero,tono in homes:
        casa(Frame('Casas del puerto'),loop,alero,rng,tono)


def calle_real(rng):
    """The shady avenue between the old town and the arsenal, and the square before the town hall."""
    f = Frame('Calle Real')
    calle = curva([(11.6,14.2),(17.,15.),(24.,17.4),(31.,20.4)],.5)
    cinta_suelo(f,calle,-.9,.9,.014,'Asfalto')
    for r in (-1.2,.9):
        cinta_suelo(f,calle,r,r+.3,.03,'Losa clara')
    for p,q in list(zip(calle,calle[1:]))[::3]:
        cinta_suelo(f,[p,q],-.02,.02,.02,'Cal')
    for i,p in enumerate(calle):
        for r in (-1.75,1.75):
            x, d = junto(p,r+rng.uniform(-.08,.08))
            if i%4 == 1 and altura(x,d) < 0.:
                arbol(f.child(x,d,terreno(x,d)),'Plane trees • Calle Real','Ficus',rng.uniform(1.6,2.),rng.uniform(.74,.9),rng,7,.8)
        for r,flip in ((-.45,0.),(.45,180.)):
            if i%3 == 1 and rng.random() < .55:
                x, d = junto(p,r)
                coche(f.child(x,d,terreno(x,d)+.015,degrees(p[2])+flip),.78,rng.choice(pinturas),rng.random() < .25)
        if i%9 == 4:
            x, d = junto(p,1.2)
            farola(f.child(x,d,terreno(x,d),degrees(p[2])),1.2,2,luz=i%18 == 4,watts=12.)
    # The paved square with a fountain and palms.
    for x,d in ((3.4,15.6),(11.8,16.6),(12.2,12.2),(5.9,13.4)):
        g = f.child(x,d,terreno(x,d))
        torno(g,[(0.,.3),(.14,.3)],'Caliza',10)
        palmera(g,rng.uniform(1.4,1.7),rng,False)
    x, d = 8.8, 14.2
    g = f.child(x,d,terreno(x,d)-.02)
    torno(g,[(0.,.86),(.16,.86)],'Mármol',18,lid=False)
    anillo(g,.76,.86,.16,'Mármol',-pi,pi,18)
    anillo(g,0.,.76,.1,'Turquesa',-pi,pi,18)
    torno(g,[(.06,.14),(.4,.09),(.44,.32),(.5,.32)],'Mármol',12)
    for x,d,a in ((7.2,13.,20.),(10.4,13.4,-20.),(7.,15.4,-20.)):
        banco(f.child(x,d,terreno(x,d),a))
    gente('Plaza del Ayuntamiento • gente',[(x,d,terreno(x,d)+.02,rng.randint(1,3)) for x,d in ((rng.uniform(5.8,12.6),rng.uniform(11.4,17.4)) for _ in range(18)) if hypot(x-8.8,d-14.2) > 1.1],rng)


def gran_hotel(rng):
    """The corner of the Gran Hotel of 1916, with its curved bays and ornate dome."""
    x, d = 7.1, -22.9
    z = terreno(x,d)
    f = Frame('Gran Hotel',x,d,z,-1.)
    planta = [(-1.7,-1.6),(1.85,-1.6),(1.85,1.75),(-1.7,1.75)]
    loop, rectos = redondea(planta,.72)
    alto, pisos = 3.75, 6
    prisma(f,loop,-.4,alto,'Fachada Crema')
    marca([mundo(f,*p) for p in planta],z+alto)
    ancha, _ = redondea([(-1.86,-1.76),(2.01,-1.76),(2.01,1.91),(-1.86,1.91)],.84)
    for h0,h1 in ((.66,.72),(alto-.1,alto+.03),(2.5,2.55)):
        prisma(f,ancha,h0,h1,'Moldura')
        f.face([(*p,h0) for p in reversed(ancha)],'Moldura')
    paso = alto/pisos
    for (a,b),n in zip((rectos[0],rectos[3]),(4,3)):
        g, w = pared(f,a,b)
        for i in range(n):
            u = w*((i+.5)/n-.5)
            arco(g.child(u,0.,.06),.36,.34,.18,.05,'Moldura',ventanas[(5,4,5)[i%3]],n=7)
            if i%2:
                mirador(g,u,paso+.08,paso*.97,4,.56,'Moldura',rng,.16,'Zinc')
            else:
                for j in range(1,pisos):
                    ventana(g,u,paso*j+.1,.2,.4,rng,'Moldura','Persiana verde')
                    if j < 5:
                        balcon(g,u,paso*j+.08,.44,rng,False)
    for k in range(6):
        g, w = pared(f,loop[k],loop[k+1])
        for j in range(pisos):
            g.box(0.,-.01,paso*(j+.52),w*.86,.04,paso*.74,'Moldura')
            panel(g,0.,-.034,paso*(j+.52),w*.62,paso*.6,cristal(rng,True))
    g = f.child(-.86,-.78,alto)
    torno(g,[(0.,.82),(.5,.82)],'Moldura',16)
    for i in range(8):
        torno_plano(g.child(0.,0.,.26,45.*i).child(0.,-.82),.1,.014)
    torno(g,[(.5,.92),(.56,.92)],'Moldura',16)
    cupula(g.child(0.,0.,.56),.8,1.5)
    for a,b in rectos:
        h, w = pared(f,a,b,alto)
        h.box(0.,.06,.1,w,.1,.22,'Moldura')
        for i in range(round(w/.9)+1):
            h.box(w*(i/round(w/.9)-.5),.06,.2,.16,.14,.42,'Moldura')
    f.box(.95,.7,alto+.3,1.2,1.3,.6,'Cal')
    f.box(.95,.7,alto+.63,1.3,1.4,.06,'Zinc')
    f.light('Gran Hotel',(-2.6,-3.,.3),16.,.2,'ffd9a0',(-1.,-1.2,2.8))

# --- Quay ------------------------------------------------------------------------------------

muelle = curva(orilla[1:-1],.5)          # along the edge of the quay, from left to right


def paseo(rng):
    """Paseo Alfonso XII: a road, two rows of palms, lawns and the monument to the heroes of Cavite."""
    f = Frame('Paseo Alfonso XII')
    tramo = [p for p in muelle if -27. < p[0] < 24.]
    calzada = [p for p in tramo if p[0] < 12.6]
    cinta_suelo(f,calzada,3.9,5.5,.012,'Asfalto')
    for r in (3.6,5.5):
        cinta_suelo(f,calzada,r,r+.3,.03,'Losa clara')
    for p,q in list(zip(calzada,calzada[1:]))[::3]:
        cinta_suelo(f,[p,q],4.68,4.72,.02,'Cal')
    cinta_suelo(f,tramo,.45,1.35,.014,'Losa clara')
    for i in range(len(tramo)//7):
        part = tramo[i*7+1:i*7+7]
        x, d = part[len(part)//2][:2]
        if hypot(x-monumento[0],d-monumento[1]) > 2.2:
            cinta_suelo(f,part,1.6,3.3,.03,'Césped' if i%4 else 'Grava')
    for i,p in enumerate(tramo):
        if i%4 == 1:
            for r in (1.75,3.1):
                x, d = junto(p,r+rng.uniform(-.1,.1))
                if hypot(x-monumento[0],d-monumento[1]) > 1.9:
                    palmera(f.child(x,d,terreno(x,d),rng.uniform(0.,360.)),rng.uniform(1.4,1.85),rng,False)
        if i%8 == 3:
            x, d = junto(p,1.45)
            farola(f.child(x,d,terreno(x,d),degrees(p[2])),1.25,2,luz=i%24 == 3,watts=12.)
        if i%8 == 7:
            banco(f.child(*junto(p,1.42),terreno(*p[:2])+.02,degrees(p[2])))
        for r,flip in ((4.3,0.),(5.1,180.)):
            if p[0] < 12. and rng.random() < .26 and i%2:
                x, d = junto(p,r)
                g = f.child(x,d,terreno(x,d)+.015,degrees(p[2])+flip)
                if rng.random() < .07 and p[0] > -14.:
                    autobus(g,2.)
                else:
                    coche(g,.8,rng.choice(pinturas),rng.random() < .3)
    gente('Paseo Alfonso XII • gente',[(*junto(p,rng.uniform(.5,1.3)),terreno(*p[:2])+.03,rng.randint(1,3)) for p in tramo if rng.random() < .34],rng)


monumento = 2.1, 24.2


def cavite():
    """The obelisk to the crews lost in Cavite and Santiago in 1898, with bronze sailors at its foot."""
    f = Frame('Héroes de Cavite',*monumento,terreno(*monumento),20.)
    for w,h0,h1 in ((3.,0.,.08),(2.3,.08,.18),(1.5,.18,.36),(1.,.36,1.1)):
        f.box(0.,0.,(h0+h1)*.5,w,w,h1-h0,'Mármol')
    f.shape([(s*x,t*x,z) for x,z in ((.36,1.1),(.2,3.2)) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Caliza blanca')
    f.shape([(s*.2,t*.2,3.2) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(0.,0.,3.5)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Dorado')
    f.box(0.,0.,1.14,.86,.86,.08,'Mármol')
    for s in (-1,1):
        for i in range(3):
            g = f.child(s*.72,.36*(i-1),.36,90.*s)
            g.tube((0.,0.,0.),(.04,-.03,.34),.07,'Bronce',.1,n=6)
            g.lump(.05,-.04,.43,.05,.05,.06,'Bronce',n=6)
            g.tube((.05,0.,.3),(.2,-.1,.4+.06*i),.03,'Bronce',n=4)
    f.light('Héroes de Cavite',(-1.6,-1.8,.3),14.,.2,'ffe0b4',(0.,0.,1.9))


# --- Boats -----------------------------------------------------------------------------------

def casco_barco(f, l, beam, paint, band, sheer=1., espejo=False, deck='Madera'):
    """Swept hull along x with a sheer stripe and a gunwale."""
    last = None
    for u,b,h in ((-.49,.72 if espejo else .3,.97),(-.4,.9 if espejo else .66,.87),(-.2,.99,.8),(.05,1.,.76),(.27,.8,.86),(.42,.42,1.06),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.95,.3*top),(1.02,.85*top),(1.05,top))
        flanks = [[((u*.98 if j < 1 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate((paint,paint,band)):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],paint)
        last = flanks


def velero(f, l, band, viento=1., velas=True):
    """A sailing yacht, under sail or with a covered boom at her berth."""
    casco_barco(f,l,.29*l,'Blanco',band,.85,True)
    f.box(-.04*l,0.,.13*l,.38*l,.18*l,.075*l,'Blanco')
    f.box(-.02*l,0.,.14*l,.27*l,.186*l,.03*l,'Cristal')
    f.tube((.06*l,0.,.1*l),(.06*l,0.,1.24*l),.014*l,'Blanco',.009*l,n=4)
    f.tube((.06*l,0.,.24*l),(-.4*l,.05*l*viento,.26*l),.012*l,'Inox',n=4)
    if not velas:
        f.tube((.05*l,0.,.27*l),(-.36*l,.045*l*viento,.285*l),.024*l,band,n=5)
        for s in (-1,1):
            f.tube((.06*l,0.,1.2*l),(.5*l if s > 0 else -.48*l,0.,.13*l),.004*l,'Inox',n=3)
        return
    for start,end,foot,head,mat in ((.05,-.4,.28,1.2,'Blanco'),(.48,.09,.18,1.1,'Blanco')):
        rows = [[((start+(end-start)*u)*(1.-t)*l+.06*l*t,viento*l*(.12*sin(pi*u)*(1.-.5*t)+.05*u*(1.-t)),(foot+(head-foot)*t)*l)
                 for u in (0.,.25,.5,.75,1.)] for t in (0.,.12,.3,.5,.7,.88,1.)]
        for j,(low,up) in enumerate(zip(rows,rows[1:])):
            for i in range(4):
                f.face([low[i],low[i+1],up[i+1],up[i]],band if j == 1 else mat)


def yate(f, l, band):
    """A motor yacht with a raked wheelhouse."""
    casco_barco(f,l,.31*l,'Blanco',band,1.05,True)
    prisma(f,[(-.32*l,-.11*l),(.16*l,-.11*l),(.24*l,0.),(.16*l,.11*l),(-.32*l,.11*l)],.12*l,.24*l,'Blanco')
    prisma(f,[(-.31*l,-.113*l),(.17*l,-.113*l),(.25*l,0.),(.17*l,.113*l),(-.31*l,.113*l)],.165*l,.215*l,'Cristal','Blanco')
    prisma(f,[(-.24*l,-.09*l),(.04*l,-.09*l),(.08*l,0.),(.04*l,.09*l),(-.24*l,.09*l)],.24*l,.31*l,'Cristal','Blanco')
    f.tube((-.14*l,0.,.31*l),(-.18*l,0.,.44*l),.008*l,'Blanco',n=4)


def golondrina(f, l):
    """The tourist catamaran that tours the bay."""
    for s in (-1,1):
        casco_barco(f.child(0.,s*.11*l),l,.1*l,'Blanco','Azul',.8)
    f.box(-.04*l,0.,.1*l,.82*l,.3*l,.05*l,'Blanco')
    f.box(-.06*l,0.,.165*l,.72*l,.27*l,.08*l,'Blanco')
    f.box(-.09*l,0.,.21*l,.68*l,.29*l,.014*l,'Azul')
    f.box(.2*l,0.,.25*l,.13*l,.2*l,.07*l,'Blanco')
    for s in (-1,1):
        g = f.child(-.06*l,s*.135*l,0.,90.+90.*s)
        for i in range(10):
            panel(g,(i/9-.5)*.64*l,-.005*l,.172*l,.05*l,.042*l,ventanas[(3,4,5)[i%3]])
        f.box(-.12*l,s*.14*l,.262*l,.56*l,.006*l,.006*l,'Inox')
    f.box(-.2*l,0.,.33*l,.3*l,.27*l,.01*l,'Turquesa')
    for u in (-.33,-.07):
        for s in (-1,1):
            f.box(u*l,s*.125*l,.272*l,.008*l,.008*l,.11*l,'Blanco')
    f.tube((.16*l,0.,.28*l),(.14*l,0.,.44*l),.007*l,'Blanco',n=4)
    f.lump(.14*l,0.,.44*l,.01*l,.01*l,.01*l,'Bombilla',n=5,bands=2)


def crucero(f, l):
    """A cruise ship, bow towards +x: raked bow, tiers of lit balconies, lifeboats, bridge and funnel."""
    media = .066*l
    stations = [(-.5,.8,.98),(-.46,.94,1.),(-.3,1.,1.),(.2,1.,1.),(.3,.93,1.02),(.38,.72,1.08),(.44,.45,1.16),(.485,.18,1.24),(.52,.01,1.32)]
    last = None
    for u,b,h in stations:
        rails = [(b*q,z) for q,z in ((.86,-.02*l),(.93,.006*l),(.96,.012*l),(1.,.05*l*h),(1.,.06*l*h))]
        lean = max(0.,u-.3)
        flanks = [[((u-lean*(.34*(1.-min(1.,z/(.06*l)))))*l,s*w*media,z) for w,z in rails] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate(('Obra viva','Azul marino','Blanco','Turquesa')):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],'Verde' if u > .3 else 'Blanco')
        else:
            f.face(flanks[0]+flanks[1][::-1],'Blanco')
        last = flanks
    step, tall = .0205*l, .06*l
    for k in range(8):
        a, b = -.478+.006*max(0,k-3)*2.2, .335-.004*k-.03*max(0,k-5)
        w, z = media*(1.96 if k else 1.84), tall+step*k
        f.box((a+b)*.5*l,0.,z+step*.5,(b-a)*l,w,step,'Blanco')
        f.box((a+b)*.5*l,0.,z+step-.006,(b-a)*l+.05,w+.07,.026,'Blanco')
        n = round((b-a)*l/.21)
        for s in (-1,1):
            g = f.child((a+b)*.5*l,s*w*.5,0.,90.+90.*s)
            if k == 1:
                panel(g,0.,-.004,z+step*.45,(b-a)*l*.94,step*.62,ventanas[4])
                for i in range(9):
                    g.lump(((i+.5)/9-.5)*(b-a)*l*.86,-.07,z+step*.42,.026*l,.0062*l,.0066*l,'Naranja',n=8,bands=4)
                    g.box(((i+.5)/9-.5)*(b-a)*l*.86,-.07,z+step*.48,.036*l,.009*l,.0036*l,'Blanco')
                continue
            for i in range(n):
                panel(g,((i+.5)/n-.5)*(b-a)*l,-.005,z+step*.46,(b-a)*l/n*.76,step*.6,ventanas[(5,3,0,4,2,3,1,4,5,0)[(i*7+3*k+i//9)%10]])
        g = f.child(b*l,0.,0.,90.)
        for i in range(6):
            panel(g,(i-2.5)*w/6.6,-.005,z+step*.46,w/8.4,step*.52,ventanas[(1,3,0,4,2,5)[(i+k)%6]])
    top = tall+8*step
    f.box(.262*l,0.,tall+6.5*step,.045*l,media*2.36,step*.9,'Blanco')
    panel(f.child(.285*l,0.,0.,90.),0.,-.006,tall+6.6*step,media*2.3,step*.5,'Cristal')
    f.box(-.02*l,0.,top+.012,.22*l,media*1.7,.03,'Pantalán')
    f.box(-.01*l,0.,top+.034,.1*l,media*.9,.02,'Turquesa')
    for x,w,h in ((.17,.1,.8),(-.36,.12,.8),(-.17,.05,1.2)):
        f.box(x*l,0.,top+h*step*.5,w*l,media*1.5,h*step,'Blanco')
        f.box(x*l,0.,top+h*step,w*l+.06,media*1.56,.03,'Turquesa')
    f.prism([(-.31*l,top),(-.2*l,top),(-.235*l,top+.062*l),(-.315*l,top+.062*l)],-.036*l,.072*l,'Azul marino')
    f.prism([(-.316*l,top+.062*l),(-.234*l,top+.062*l),(-.24*l,top+.074*l),(-.318*l,top+.074*l)],-.037*l,.074*l,'Negro')
    f.box(-.262*l,0.,top+.034*l,.05*l,.0745*l,.018*l,'Turquesa')
    f.tube((.2*l,0.,top),(.185*l,0.,top+.075*l),.008*l,'Blanco',.004*l,n=6)
    f.box(.192*l,0.,top+.05*l,.012*l,.06*l,.006*l,'Blanco')
    for x,r in ((.225,.014),(.13,.018),(-.1,.018)):
        f.lump(x*l,0.,top+step*.8+r*l,r*l,r*l,r*l,'Blanco',n=9,bands=5)
    for i in range(27):
        f.lump((-.46+.029*i)*l,-media*.99,top+.03,.02,.02,.02,'Bombilla',n=4,bands=2)


def bloque(f, x0, x1, w0, w1, z0, z1, mat, talud=.0, top=None):
    """A deckhouse with sloping sides: w0 wide at the foot and w1 at the top, its ends leaning in by talud."""
    low = [(x0,-w0*.5,z0),(x1,-w0*.5,z0),(x1,w0*.5,z0),(x0,w0*.5,z0)]
    up = [(x0+talud,-w1*.5,z1),(x1-talud,-w1*.5,z1),(x1-talud,w1*.5,z1),(x0+talud,w1*.5,z1)]
    for i in range(4):
        j = (i+1)%4
        f.face([low[i],low[j],up[j],up[i]],mat)
    f.face(up,top or mat)


def casco_gris(f, l, b, h, proa=1.25):
    """The flared hull of a warship."""
    last = None
    for u,k,t in ((-.5,.8,.92),(-.42,.94,.92),(-.2,1.,.93),(.08,1.,.96),(.26,.78,1.02),(.38,.48,1.1),(.46,.2,1.18),(.515,.01,proa)):
        rails = [(k*q*b*.5,z*h*t) for q,z in ((.8 if u < .3 else .5,-.3),(.86 if u < .3 else .62,.05),(1.,1.))]
        flanks = [[((u-.05*max(0.,u-.2)*(1.-max(0.,z)/h)*3.)*l,s*w,z) for w,z in rails] for s in (-1,1)]
        if last:
            for m,side in enumerate(flanks):
                for j,tone in enumerate(('Negro','Gris naval')):
                    quad = [last[m][j],side[j],side[j+1],last[m][j+1]]
                    f.face(quad[::-1] if m else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],'Gris cubierta')
        else:
            f.face(flanks[0]+flanks[1][::-1],'Gris naval')
        last = flanks


def fragata(f, l, rng):
    """A grey frigate, bow towards +x: gun, bridge, the tall faceted radar house, two funnels, hangar and flight deck."""
    b, h = .128*l, .052*l
    casco_gris(f,l,b,h)
    g = 'Gris naval'
    torno(f.child(.33*l,0.,h*1.05),[(0.,.02*l),(.02*l,.018*l),(.026*l,.008*l)],g,8)
    f.tube((.34*l,0.,h*1.05+.014*l),(.405*l,0.,h*1.05+.024*l),.0035*l,'Gris cubierta',n=5)
    f.box(.265*l,0.,h+.006*l,.07*l,.06*l,.014*l,'Gris cubierta')
    bloque(f,-.02*l,.225*l,b*.98,b*.86,h*.98,h+.04*l,g,.006*l,'Gris cubierta')
    bloque(f,.075*l,.215*l,b*.84,b*.72,h+.04*l,h+.066*l,g,.008*l,'Gris cubierta')
    for s in (-1,1):
        k = f.child(.145*l,s*b*.39,0.,90.+90.*s)
        for i in range(6):
            panel(k,(i-2.5)*.019*l,-.004,h+.055*l,.013*l,.01*l,ventanas[(4,3,5)[i%3]])
    k = f.child(.208*l,0.,0.,90.)
    for i in range(5):
        panel(k,(i-2.)*.017*l,-.004,h+.055*l,.013*l,.01*l,ventanas[(5,4,3)[i%3]])
    # The radar house with its flat eight-sided arrays.
    bloque(f,.09*l,.185*l,b*.74,b*.5,h+.066*l,h+.125*l,g,.016*l)
    for a,x,y in ((0.,.137,-b*.315),(90.,.1785,0.),(180.,.137,b*.315),(270.,.0965,0.)):
        k = f.child(x*l,y,h+.095*l,a)
        ring = [(.021*l*cos(pi/8+pi*i/4),-.004*l if abs(a%180) < 1. else -.002*l,.019*l*sin(pi/8+pi*i/4)) for i in range(8)]
        k.face(ring,'Zinc claro')
    torno(f.child(.137*l,0.,h+.125*l),[(0.,.011*l),(.03*l,.007*l),(.05*l,.004*l)],g,6)
    f.box(.137*l,0.,h+.15*l,.006*l,.07*l,.004*l,g)
    f.lump(.137*l,0.,h+.18*l,.004*l,.004*l,.005*l,'Luz roja',n=5,bands=2)
    for x in (.115,.16):
        f.lump(x*l,-.012*l,h+.132*l,.008*l,.008*l,.009*l,'Blanco',n=7)
    for x in (.015,-.115):
        bloque(f,(x-.03)*l,(x+.03)*l,b*.52,b*.3,h+.03*l,h+.088*l,g,.008*l,'Negro')
    bloque(f,-.26*l,-.02*l,b*.94,b*.84,h*.96,h+.028*l,g,.0,'Gris cubierta')
    bloque(f,-.31*l,-.17*l,b*.9,b*.78,h*.96,h+.052*l,g,.004*l,'Gris cubierta')
    f.tube((-.075*l,0.,h+.028*l),(-.075*l,0.,h+.135*l),.005*l,g,.003*l,n=5)
    f.box(-.075*l,0.,h+.1*l,.005*l,.05*l,.004*l,g)
    k = f.child(-.31*l,0.,0.,-90.)
    panel(k,0.,-.004,h+.022*l,b*.5,.04*l,'Gris cubierta')
    for s in (-1,1):
        casco_barco(f.child(-.06*l,s*b*.42,h+.03*l),.05*l,.018*l,'Naranja','Negro',.9)
        for i in range(12):
            f.box((-.49+.09*i)*l,s*b*.49*(1. if i < 8 else .72),h+.007*l,.0016*l,.0016*l,.014*l,g)
    ring = [(-.41*l+.036*l*cos(2*pi*i/20),.036*l*sin(2*pi*i/20)) for i in range(20)]
    for (a,c),(p,q) in zip(ring,ring[1:]+ring[:1]):
        f.beam((a,c,h*.93+.004),(p,q,h*.93+.004),.0036*l,.003,'Blanco')
    tricolour('Armada • Bandera',*mundo(f,-.485*l,0.),mar+h+.085*l,.05*l,('c8382d','f0bb3f','c8382d'),.3)
    f.tube((-.485*l,0.,h*.9),(-.485*l,0.,h+.09*l),.002*l,g,n=4)


def cazaminas(f, l, rng):
    """A minehunter: high forecastle, wheelhouse, crane and an orange float."""
    b, h = .22*l, .1*l
    casco_gris(f,l,b,h,1.4)
    g = 'Gris naval'
    bloque(f,-.12*l,.22*l,b*.86,b*.78,h*.96,h+.1*l,g,.01*l,'Gris cubierta')
    bloque(f,-.02*l,.19*l,b*.8,b*.66,h+.1*l,h+.17*l,g,.016*l,'Gris cubierta')
    for s in (-1,1):
        k = f.child(.09*l,s*b*.37,0.,90.+90.*s)
        for i in range(4):
            panel(k,(i-1.5)*.04*l,-.004*l,h+.142*l,.028*l,.028*l,ventanas[(4,3,0)[i%3]])
    f.tube((.02*l,0.,h+.17*l),(.0,0.,h+.46*l),.013*l,g,.006*l,n=5)
    f.box(.01*l,0.,h+.36*l,.01*l,.14*l,.008*l,g)
    f.lump(0.,0.,h+.47*l,.01*l,.01*l,.012*l,'Luz roja',n=5,bands=2)
    bloque(f,-.16*l,-.06*l,b*.4,b*.3,h+.05*l,h+.21*l,g,.012*l,'Negro')
    f.tube((-.3*l,0.,h*.9),(-.3*l,0.,h+.14*l),.014*l,'Amarillo',n=5)
    f.tube((-.3*l,0.,h+.14*l),(-.44*l,.04*l,h+.17*l),.01*l,'Amarillo',n=4)
    f.tube((-.38*l,-.06*l,h+.02*l),(-.26*l,-.06*l,h+.02*l),.022*l,'Naranja',n=6)
    f.tube((.33*l,0.,h+.03*l),(.42*l,0.,h+.06*l),.007*l,'Gris cubierta',n=5)


def submarino(f, l):
    """A black submarine on the surface, with its sail, rudder and the duty watch on the casing."""
    n = 12
    rows = []
    for u,r in ((-.5,.004),(-.46,.022),(-.36,.05),(-.2,.064),(.3,.064),(.42,.056),(.475,.036),(.5,.008)):
        rows.append([(u*l,r*l*cos(2*pi*i/n),.008*l+r*l*sin(2*pi*i/n)) for i in range(n)])
    f.shape([p for row in rows for p in row],[(n*j+i,n*j+n+i,n*j+n+(i+1)%n,n*j+(i+1)%n) for j in range(len(rows)-1) for i in range(n)],'Negro')
    f.box(-.02*l,0.,.068*l,.7*l,.05*l,.02*l,'Negro')
    f.shape([(x*l,s*y*l,z*l) for z in (.06,.17) for x,y in ((-.02,.0),(.02,.022),(.1,.024),(.145,.0)) for s in ((-1,1) if y else (1,))],
            [(0,1,7,6),(1,3,9,7),(3,5,11,9),(5,4,10,11),(4,2,8,10),(2,0,6,8),(6,7,9,11,10,8)],'Negro')
    for x,h in ((.05,.06),(.07,.045),(.09,.05)):
        f.tube((x*l,0.,.16*l),(x*l,0.,.17*l+h*l),.004*l,'Gris cubierta',n=5)
    f.shape([(-.47*l,0.,.02*l),(-.42*l,0.,.04*l),(-.44*l,0.,.13*l),(-.475*l,0.,.13*l),(-.445*l,.007*l,.07*l),(-.445*l,-.007*l,.07*l)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)],'Negro')
    f.tube((-.47*l,0.,.13*l),(-.47*l,0.,.2*l),.003*l,'Inox',n=4)


# --- Harbour ---------------------------------------------------------------------------------

nave, eslora = 20., 10.8                # the bearing of the quay in the frame, and the length of the liner
ce, se = cos(radians(nave)), sin(radians(nave))


def desde_muelle(x, away):
    """A point away metres off the quay, and x metres to the right along the frame."""
    return x-away*se, interpola(orilla,x)+away*ce


def puerto(rng):
    """The cruise pier with its liner, the marina, and pontoons in front of the town hall."""
    f = Frame('Muelle de cruceros')
    # A jetty leads to the long berth.
    x, d = desde_muelle(-4.6,3.6)
    g = f.child(x,d,-.02,nave)
    g.box(0.,0.,-.42,1.1,7.4,.84,'Hormigón')
    x, d = desde_muelle(1.2,7.6)
    g = f.child(x,d,0.,nave)
    g.box(0.,0.,-.42,12.,1.4,.84,'Hormigón')
    g.box(0.,-.66,.02,12.,.1,.05,'Caliza')
    g.box(0.,.66,.02,12.,.1,.05,'Caliza')
    for i in range(7):
        coche(g.child(-4.2+.9*i+rng.uniform(-.1,.1),-.3,.0,rng.choice((0.,180.))),.74,rng.choice(pinturas),i%3 == 0)
    autobus(g.child(3.2,-.3),1.9,'Blanco')
    autobus(g.child(5.3,-.3),1.9,'Azul claro')
    g.box(-4.9,.05,.4,1.7,.9,.8,'Nave industrial')
    g.box(-4.9,.05,.83,1.9,1.1,.06,'Turquesa')
    panel(g,-4.9,-.41,.36,1.4,.44,ventanas[5])
    for i in range(5):
        farola(g.child(-5.6+2.8*i,-.56),1.15,1,luz=i in (1,3),watts=12.)
    gente('Muelle de cruceros • pasajeros',[(*mundo(g,rng.uniform(-3.8,5.8),rng.uniform(.1,.55)),.01,rng.randint(1,3)) for _ in range(13)],rng,.3)
    x, d = desde_muelle(1.6,9.2)
    barco = Frame('Crucero',x,d,mar,nave)
    crucero(barco,eslora)
    for u in (-.28,.12):
        barco.light('Crucero',(u*eslora,-1.6,1.5),8.,.4,'ffe3b4')
    p = Frame('Marina de Cartagena')
    for k,x in enumerate((1.6,4.,6.4,8.8)):
        largo = (4.9,5.6,6.2,5.6)[k]
        a, b = desde_muelle(x,.1), desde_muelle(x,largo)
        g, w = pared(p,a,b,mar)
        g.box(0.,0.,.13,w,.24,.08,'Pantalán')
        n = int((w-.5)/.5)
        for i in range(n):
            u = -w*.5+.6+.5*i
            for s in (-1,1):
                if i%2 == 0:
                    g.tube((u+.25,s*.16,.1),(u+.25,s*.16,.5),.02,'Blanco',n=5)
                if rng.random() < .88:
                    l = rng.uniform(.82,1.12)
                    y = g.child(u,s*(.18+l*.5),.02,90.*s+rng.uniform(-3.,3.))
                    if rng.random() < .68:
                        velero(y,l,rng.choice(('Azul','Azul marino','Azul','Rojo','Verde')),velas=False)
                    else:
                        yate(y,l,rng.choice(('Azul marino','Negro','Azul')))
    # Larger yachts lie stern to the quay.
    for x,l in ((-15.6,2.),(-13.9,1.7),(-12.3,2.2),(-10.7,1.8)):
        x, d = desde_muelle(x,.3+l*.5)
        yate(p.child(x,d,mar+.02,nave+90.),l,rng.choice(('Azul marino','Negro')))


def arsenal(rng):
    """The naval arsenal on the right: its gate with the clock, long stores, frigates and minehunters."""
    for x,d,w,l,h,p in ((18.4,27.6,9.,2.2,1.55,2),(28.2,31.2,9.4,2.2,1.55,2),(20.6,23.6,7.4,2.1,1.55,2),(14.4,21.2,2.2,4.4,1.7,2)):
        pabellon('Arsenal • almacenes',x,d,terreno(x,d)-.05,nave,w,l,h,p,rng.choice(('Fachada Ocre','Fachada Vainilla')),rng,arcos=True,vano=.62,cerca=False)
    # The gate of 1865.
    x, d = 12.4, 24.6
    f = Frame('Puerta del Arsenal',x,d,terreno(x,d),nave-12.)
    f.box(0.,0.,.8,3.4,.7,1.6,'Fachada Ocre')
    f.box(0.,0.,1.62,3.56,.86,.09,'Moldura')
    for u in (-1.6,-.9,.9,1.6):
        f.box(u,-.37,.8,.13,.06,1.6,'Moldura')
    arco(f.child(0.,-.35),.74,.6,.37,.1,'Moldura','Sombra',n=9)
    for u in (-1.25,1.25):
        arco(f.child(u,-.35,.1),.3,.5,.15,.05,'Moldura',ventanas[4],n=7)
    t = f.child(0.,0.,1.66)
    t.box(0.,0.,.62,1.05,.82,1.24,'Fachada Ocre')
    for h in (.02,1.24):
        t.box(0.,0.,h+.03,1.2,.96,.07,'Moldura')
    ring = [(.27*cos(2*pi*i/16),.74+.27*sin(2*pi*i/16)) for i in range(16)]
    t.face([(1.18*a,-.418,.74+(b-.74)*1.18) for a,b in ring],'Moldura')
    t.face([(a,-.426,b) for a,b in ring],'Bombilla')
    t.beam((0.,-.434,.74),(0.,-.434,.93),.03,.01,'Hierro')
    t.beam((0.,-.434,.74),(-.13,-.434,.8),.03,.01,'Hierro')
    torno(t.child(0.,0.,1.3),[(0.,.3),(.4,.3),(.42,.38),(.46,.38),(.62,.2),(.7,.04)],'Moldura',8)
    f.tube((0.,0.,1.98),(0.,0.,2.5),.014,'Hierro',n=4)
    f.light('Puerta del Arsenal',(0.,-1.9,.4),13.,.2,'ffd9a0',(0.,-.3,1.6))
    # A long pier for the frigates, and the basin behind it.
    q = Frame('Arsenal • muelles')
    a, b = desde_muelle(10.8,6.4), desde_muelle(34.,6.4)
    g, w = pared(q,a,b)
    g.box(0.,0.,-.41,w,1.,.84,'Hormigón')      # its end lies on the shore, a centimetre above it
    g.box(0.,-.47,.02,w,.08,.05,'Caliza')
    for i in range(7):
        farola(g.child(-w*.5+1.2+3.4*i,0.),1.1,1,luz=i in (0,2),watts=12.)
    for i in range(5):
        coche(g.child(-w*.5+3.+2.1*i,.12),.7,'Gris cubierta',i%2 == 0)
    for i,(x,away,l,kind) in enumerate(((14.2,7.9,9.2,fragata),(24.6,7.9,8.6,fragata),(18.6,4.7,3.6,cazaminas),(23.4,4.7,3.6,cazaminas))):
        x, d = desde_muelle(x,away)
        kind(Frame('Armada • %d'%i,x,d,mar,nave+(180. if kind is fragata else 0.)),l,rng)


def mole(name, points, w, rng, luz, h=.12):
    """A breakwater: a concrete crown between slopes of rock, with a light on its head."""
    line = curva(points,.6)
    f, k = Frame(name), Frame(name+' • Escollera')
    for a,b in zip(line,line[1:]):
        c, e, g, i = junto(a,-w*.5), junto(b,-w*.5), junto(a,w*.5), junto(b,w*.5)
        f.face([(*c,h),(*g,h),(*i,h),(*e,h)],'Hormigón')
        f.face([(*g,mar-.5),(*i,mar-.5),(*i,h),(*g,h)],'Hormigón')
        f.face([(*e,mar-.5),(*c,mar-.5),(*c,h),(*e,h)],'Hormigón')
        for s in (-1.,1.):
            for _ in range(3):
                t, o = rng.random(), w*.5+rng.uniform(.02,.5)
                x, d = junto((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]),s*o)
                r = rng.uniform(.13,.26)
                k.lump(x,d,mar+.3*(w*.5+.6-o)+rng.uniform(-.08,.05),r*rng.uniform(.9,1.4),r*rng.uniform(.8,1.2),r*.8,rng.choice(('Escollera','Escollera','Roca')),rng,n=5)
    x, d = line[-1][:2]
    g = Frame(name+' • Faro',x,d,h)
    roja = luz == 'Luz roja'
    tono = 'Rojo' if roja else 'Verde'
    torno(g,[(-.9,w*.8),(.05,w*.75)],'Hormigón',14)
    torno(g,[(.05,.27),(.2,.25),(.22,.155),(1.02,.12)],'Blanco',12)
    torno(g,[(.42,.152),(.66,.14)],tono,12)
    torno(g,[(1.02,.2),(1.07,.2)],tono,12)
    torno(g,[(1.07,.09),(1.25,.09)],luz,10)
    torno(g,[(1.25,.14),(1.37,.03)],tono,10)
    g.light(name,(0.,-.5,1.3),5.,.12,'ff5a48' if roja else '5af0b0')


barcos = (('golondrina',4.4,40.2,-160.,2.,1.),('submarino',6.4,46.6,163.,4.7,.9),('yate',-3.6,46.8,205.,1.5,.8),('velero',-9.6,33.6,24.,1.1,.5),('velero',12.8,45.8,20.,1.2,.5),('velero',-13.6,30.4,196.,1.2,.5),('velero',-.6,44.4,28.,1.15,.5))     # heading, length, wake


def travesia():
    """Boats under way, and a submarine on its way out to sea with the watch on her casing."""
    f = Frame('Barcos en la bahía')
    for i,(que,x,d,yaw,l,_) in enumerate(barcos):
        g = f.child(x,d,mar+.02,yaw)
        if que == 'golondrina':
            golondrina(g,l)
        elif que == 'yate':
            yate(g,l,'Azul marino')
        elif que == 'submarino':
            submarino(g,l)
            gente('Armada • guardia',[(*mundo(g,u*l,0.),mar+.02+.078*l,1) for u in (-.27,-.2,.24,.3)],Random(5),.24)
        else:
            velero(g,l,('Azul','Rojo','Azul marino','Verde')[i%4],1. if i%2 else -1.)


def agua():
    """The bay: deep, calm water with lanes of wind, wakes and the light of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0e4867')
    ramp.color_ramp.elements[1].color = color('23759a')
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def math(op, a, b):
        node = add('ShaderNodeMath')
        node.operation = op
        for socket,v in zip(node.inputs,(a,b)):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node
    mix = add('ShaderNodeMixRGB')
    link(field('Viento'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('74b1c9')
    link(mix.outputs[0],bs.inputs['Base Color'])
    def grain(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.6
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The sun sets on one side and rises on the other. Each has a path of its own.
    parts = []
    for label,share in (('Ocaso',dict(evening=1.4,dusk=.16)),('Alba',dict(dawn=.8))):
        node = math('MULTIPLY',field(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    sun = math('ADD',*parts).outputs[0]
    link(math('MULTIPLY',sun,grain((2.4,2.4,1.),.5,.67)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(math('MULTIPLY',field('Espuma'),grain((5.2,5.2,1.),.2,.6)).outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    fields = {'Espuma':[],'Viento':[],'Ocaso':[],'Alba':[]}
    def swell(i, j):
        # Behind the horizon line the sea falls away with the painted one, for the tabs that look over it.
        d = 9.+(horizonte-9.)*(j/150.) if j <= 150 else horizonte+47.*((j-150)/24.)**1.25
        half = 31.+.5*max(0.,d-horizonte)
        x = -half+2.*half*i/190.
        roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        froth = 0.
        for _,a,b,yaw,l,power in barcos:
            c, s = cos(radians(yaw)), sin(radians(yaw))
            back, side = -((x-a)*c+(d-b)*s)-.2*l, abs((d-b)*c-(x-a)*s)
            if back > -.6*l and side < 2.*l:
                k = max(0.,back)
                rim = exp(-((side-.13*l-.2*k)/(.07+.03*k))**2)*(back > 0. or side > .1*l)
                froth = max(froth,power*(rim+.9*exp(-(side/(.1*l+.04*k))**2)*(back > 0.))*exp(-k/(1.8*l+1.)))
        away = min(1.,max(0.,(d-20.)/34.))
        u = x*lens.scale(d)
        fields['Espuma'].append(min(1.,froth))
        fields['Viento'].append(max(0.,min(.6,(.08+.4*away)*(.5+.5*sin(.62*d+.9*sin(.11*x+.4)+.07*x)*cos(.31*d-.05*x+1.))+.12*away)))
        for label,place in (('Ocaso',sunset),('Alba',sunrise)):
            fields[label].append(exp(-((u-place)/(.6+.035*max(0.,horizonte-d)+.02*max(0.,d-horizonte)))**2)*min(1.,max(0.,(d-22.)/16.)))
        z = .011*sin(.8*x+3.3*d+roll)+.007*cos(.947*x-5.2*d+.67*roll)+.02*fields['Espuma'][-1]
        if d < interpola(orilla,x)-1.2:
            z -= 2.6                        # below the streets, which fall away as well
        return xyz(x,d,(mar if d <= horizonte else min(mar,abierto.base(d)+.03))+z)
    ob = grid_mesh('Dársena de Cartagena',190,174,swell,'Fjord')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


def gaviotas(rng):
    f = Frame('Gaviotas')
    for i in range(26):
        x, d, z = ((rng.uniform(-10.,8.),rng.uniform(28.,40.),rng.uniform(.8,4.)) if i < 16 else (rng.uniform(-9.,9.),rng.uniform(6.,20.),rng.uniform(4.6,7.)))
        g, lift, k = f.child(x,d,z,rng.uniform(0.,360.)), rng.uniform(-.03,.09), .95
        g.lump(0.,0.,0.,.085*k,.03*k,.032*k,'Blanco',n=5)
        for s in (-1,1):
            g.face([(.045*k,s*.02*k,.01),(.02*k,s*.13*k,.02+lift),(-.03*k,s*.13*k,.02+lift),(-.045*k,s*.02*k,.01)][::s],'Blanco')
            g.face([(.02*k,s*.13*k,.02+lift),(-.05*k,s*.27*k,.01+.6*lift),(-.03*k,s*.13*k,.02+lift)][::s],'Zinc')

# --- The far shores and the horizon ------------------------------------------------------------

levante = [(-44.,11.8),(-36.,14.68),(-26.6,17.7),(-22.4,29.),(-17.6,37.),(-13.6,43.6),(-10.,49.4),(-9.2,51.6),(-11.,54.6),(-44.,54.6)]       # Santa Lucía and the container quay
poniente = [(4.4,52.2),(5.2,50.6),(9.4,49.6),(15.,48.),(22.,45.4),(33.,43.6),(46.,45.),(46.,54.6),(6.,54.6)]                    # the foot of Galeras


def en_loop(loop, x, d):
    """Whether a point lies inside any simple outline."""
    inside = False
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        if (b > d) != (e > d) and x < a+(c-a)*(d-b)/(e-b):
            inside = not inside
    return inside


def riberas(rng):
    """Santa Lucía with its cranes on the left, the shipyard and naval base below Galeras on the right."""
    f = Frame('Northern shore')
    for loop in (levante,poniente):
        for a,b in zip(loop,loop[1:]+loop[:1]):
            f.face([(*a,mar-.5),(*b,mar-.5),(*b,.0),(*a,.0)],'Hormigón')
        f.face([(*p,.0) for p in loop],'Tierra')
    villa = bd.City('Santa Lucía y Algameca',57,near=28.,far=54.6,top=skyline+.0012,level=.03,turn=.36,shrink=.52,cell=(6.4,5.4),storey=.42,pitch=.32,haze=(.08,.4),start=16.)
    for i,(x,d,raised) in enumerate(((-19.6,33.4,False),(-17.,38.,True),(-14.6,41.8,True),(-12.4,45.4,False))):
        villa.put(bd.crane(3.4-.2*i,'harbour',tone='2f6fae',raised=raised),x-.7,d+.6,-.95,name='Santa Lucía • grúa %d'%i,haze=.1+.03*i)
    villa.put(bd.gantry(3.,4.6,tone='d9b04a',trolley='c9402f'),19.4,47.6,-.3,name='Astillero • pórtico',haze=.2)
    for i,(x,d) in enumerate(((14.6,49.2),(24.6,46.2))):
        villa.put(bd.crane(2.8,'slewing',tone='c98a3c'),x,d,.6,name='Astillero • grúa %d'%i,haze=.2)
    # The container yard: rows along the quay with a lane between every two.
    cajas = Frame('Santa Lucía • contenedores')
    ce, se = cos(radians(59.)), sin(radians(59.))
    for i in range(17):
        for j in range(6):
            if rng.random() < .3 or i%6 == 5:
                continue
            u, v = 3.4+1.08*i, 1.75+.38*j+.42*(j//2)
            x, d = -22.4+u*ce-v*se, 29.+u*se+v*ce
            g = cajas.child(x,d,0.,59.)
            for k in range(rng.choice((1,1,2,2,3,4))):
                g.box(0.,0.,.13+.25*k,.98,.32,.24,rng.choice(('Rojo','Azul','Naranja','Verde','Gris cubierta','Obra viva','Turquesa')))
            villa.reserve(x,d,1.4,.8,1.)
    for x,d,w,l,h,p in ((10.8,50.6,3.4,1.5,1.,'Nave industrial'),(17.2,48.6,3.6,1.7,1.2,'Nave industrial'),(21.8,47.2,2.6,1.5,1.3,'Azul claro')):
        g = Frame('Astillero • naves',x,d,0.,-14.)
        g.box(0.,0.,h*.5,w,l,h,p)
        for i in range(4):
            u = w*((i+.5)/4-.5)
            g.prism([(u-w*.125,h),(u+w*.125,h),(u+w*.125,h+.34)],-l*.5,l,'Zinc claro')
        villa.reserve(x,d,w+.6,l+.6,radians(-14.))
    villa.fill(lambda x,d: 'industry' if x < -10. and d > 34.+1.2*(x+20.) and x > -26. or x > 12. and d > 47. else 'quarter',where=lambda x,d: (d > 24. and all(en_loop(levante,x+a,d+b) for a,b in ((1.2,0.),(-1.2,0.),(0.,1.2),(0.,-1.2)))) or en_loop(poniente,x,d),fit=True,
               walls=('f1e8d8','ead7b4','dcb58c','cfcabf','e3b59f','d8c8a4'),roofs=('b0633f','9c553a','c07a55','8f6a58'),roof=('flat','flat','hip'),floors=(2,2,3,4),lamps=0,lit=.32,leafy=.6,trees=('4a6440','5b7748','708a54'))
    villa.stats()


def lonja(rng):
    """The fishing quay of Santa Lucía: a market shed, vans and small boats along the wall."""
    f = Frame('Santa Lucía • lonja',-26.6,17.7,0.,degrees(atan2(11.3,4.2)))
    for x,d,w,l,h in ((8.6,2.1,3.4,1.5,1.05),(4.4,2.3,3.2,1.5,.95)):
        g = f.child(x,d)
        prisma(g,[(-w*.5,-l*.5),(w*.5,-l*.5),(w*.5,l*.5),(-w*.5,l*.5)],-.1,h,'Nave industrial')
        tejado(g,[(-w*.5,-l*.5),(w*.5,-l*.5),(w*.5,l*.5),(-w*.5,l*.5)],h,.36,(1,3),'Teja lejana')
        for e in (-1,1):
            k = g.child(0.,e*l*.5,0.,90.-90.*e)
            for i in range(4):
                panel(k,w*((i+.5)/4-.5),-.01,.36,.5,.62,rng.choice(('Azul',ventanas[4],'Persiana verde','Azul claro')))
    for i in range(5):
        coche(f.child(3.2+1.9*i+rng.uniform(-.2,.2),.9,.01,rng.choice((0.,180.))),.8,rng.choice(pinturas),i%2 == 0)
    b = Frame('Santa Lucía • pesqueros')
    for i in range(7):
        x, d = mundo(f,2.6+1.55*i,-.46)
        l = rng.uniform(1.05,1.4)
        g = b.child(x,d,mar+.03,degrees(atan2(11.3,4.2))+rng.choice((0.,180.)))
        paint = rng.choice(('Blanco','Azul','Verde','Blanco','Turquesa'))
        casco_barco(g,l,.34*l,paint,rng.choice(('Rojo','Azul marino','Naranja')),1.2,True)
        g.box(-.16*l,0.,.24*l,.24*l,.2*l,.22*l,'Blanco')
        g.box(-.16*l,0.,.28*l,.246*l,.206*l,.07*l,'Cristal')
        g.tube((.12*l,0.,.1*l),(.12*l,0.,.66*l),.014*l,'Madera',n=4)
        g.tube((.12*l,0.,.34*l),(-.34*l,0.,.6*l),.01*l,'Madera',n=4)


def fuerte_navidad(rng):
    """The low Navidad battery at the root of the western breakwater, facing the harbour mouth."""
    f = Frame('Fuerte de Navidad',4.9,51.4,-.02,-14.)
    arc = [(-1.9*cos(pi*i/12),-1.1*sin(pi*i/12)) for i in range(13)]
    loop = arc+[(1.9,.9),(-1.9,.9)]
    prisma(f,loop,-.4,.72,'Arenisca clara','Césped')
    for a,b in zip(arc,arc[1:]):
        g, w = pared(f,a,b)
        panel(g,0.,-.01,.34,.2,.16,'Sombra')
        g.box(0.,.06,.74,w-.004,.2,.1,'Arenisca')
    f.box(.6,.3,.95,1.2,.5,.5,'Arenisca')
    f.light('Fuerte de Navidad',(0.,-2.2,.2),9.,.2,'ffcf98',(0.,-.6,.5))


def horizonte_montes():
    """Bare ochre headlands on either side of the mouth, each with its fort, and paler ranges behind them."""
    def crest(*points):
        # The profiles were drawn against a horizon at .3068 of the frame.
        # Hold their height above the sea when changing the camera pitch.
        return [(u,(.3068-top)*lens.rise) for u,top in points]
    seca = dict(rock=('b8906a','93705a'),cover=('8c8558','a3935f'),treeline=.55,rugged=.55,detail=.8)
    bd.mountains('Sierra de la Fausilla',crest((-31.,.262),(-27.,.2575),(-23.5,.264),(-20.,.2685),(-16.6,.2655),(-14.,.272),(-11.6,.2815),(-9.4,.2905),(-7.6,.2965),(-6.2,.3006)),
                 165.,skyline,haze=.56,sky=.12,skirt=lambda u: 0. if u > -7.4 else 2.6,seed=4,**seca)
    bd.mountains('Sierra de la Muela',crest((9.,.3006),(10.6,.291),(12.8,.2785),(15.4,.2685),(18.,.2605),(20.6,.2555),(23.4,.262),(27.,.2575),(31.,.263)),
                 165.,skyline,haze=.52,sky=.12,skirt=2.6,seed=8,**seca)
    julian = bd.mountains('Monte de San Julián',crest((-31.,.283),(-26.6,.2765),(-23.,.2655),(-20.,.2565),(-17.8,.2525),(-16.,.2575),(-14.2,.2665),(-12.4,.2745),(-10.8,.284),(-9.4,.2905),(-8.,.2965),(-6.9,.3012)),
                          132.,skyline,haze=.24,skirt=lambda u: 0. if u > -7.6 else 2.6,seed=11,**seca)
    galeras = bd.mountains('Monte Galeras',crest((1.,.3012),(1.8,.2975),(3.,.2915),(4.4,.2825),(5.8,.271),(7.,.261),(7.9,.2575),(9.2,.2605),(10.8,.2675),(12.6,.2735),(14.8,.2725),(17.,.2675),(19.4,.271),(22.6,.278),(26.,.281),(31.,.286)),
                           128.,skyline,haze=.2,skirt=lambda u: 0. if u < 2. else 2.6,seed=15,**seca)
    bd.put(bd.castle(.62,2.,style='fort',wall='sandstone'),'Castillo de San Julián',*julian.crest(-17.8),.1,haze=.24,flood=.5,paint=True)
    bd.put(bd.castle(.62,2.1,style='fort',wall='sandstone'),'Castillo de Galeras',*galeras.crest(7.9),-.15,haze=.2,flood=.5,paint=True)
    for where,u,t,w in ((galeras,3.4,.5,.9),(galeras,11.8,.35,1.1),(julian,-11.6,.45,.9)):
        x, d, z = where.slope(u,t)
        bd.put(bd.castle(.3,w,style='fort',wall='sandstone',towers=0,keep=False),'Batería %.0f'%u,x,d,z,.1,haze=.24,flood=.4,paint=True)


# -------------------------------------------------------------------------------------------------

haze(['Caliza','Caliza blanca','Arenisca','Arenisca clara','Roca','Tierra','Hormigón','Escollera','Blanco','Césped','Losa clara','Nave industrial','Fachada Ocre','Fachada Vainilla','Gris naval','Gris cubierta','Zinc claro',
      'Turquesa','Rojo','Azul','Naranja','Verde','Obra viva','Moldura',tejas[0]],26.,58.,.3)
group('09  •  Bahía')
abierto = bd.water('Mar abierto',near=horizonte-1.,far=112.,level=mar-.03,top=skyline+.0004,deep='2a6680',haze=(.04,.4))
horizonte_montes()
agua()
travesia()
riberas(Random(1907))
mole('Dique de la Curra',[(-9.6,50.4),(-8.2,51.2),(-6.4,51.5)],1.1,Random(1908),'Luz verde')
mole('Dique de Navidad',[(4.6,50.8),(2.6,50.7),(.4,50.3)],1.1,Random(1909),'Luz roja')
fuerte_navidad(Random(1910))
lonja(Random(1932))
bd.put(bd.ship(2.6,'cargo'),'Mercante',-9.4+3.2,54.4,mar,.12,haze=.3)
group('10  •  Teatro romano')
alto = cavea(Random(1911))
coronas(alto,Random(1912))
orquesta()
escena(Random(1913))
portico(Random(1914))
visitantes(Random(1915))
focos()
group('11  •  Monte de la Concepción')
suelo()
planta_castillo = fortaleza(Random(1916))
catedral_vieja(Random(1917))
group('12  •  Casco antiguo')
gran_hotel(Random(1918))
casco(Random(1919))
calles(Random(1920))
calle_gisbert(Random(1921))
plaza_san_francisco(Random(1922))
solar_romano(Random(1923))
plaza_teatro(Random(1924))
parque(Random(1925),planta_castillo)
group('13  •  Puerto')
consistorio()
frente_maritimo(Random(1926))
calle_real(Random(1927))
paseo(Random(1928))
cavite()
puerto(Random(1929))
arsenal(Random(1930))
gaviotas(Random(1931))
finish()

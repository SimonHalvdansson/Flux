"""Messina. The golden Madonna on the tip of the sickle that closes the harbour, from the slope above the city looking between east-north-east and east (bearing 78 degrees).

The full frame stands for about 88 degrees of the horizon. From left to right it keeps the true order: Capo Peloro with the pylon of Torre Faro
(bearing 50, drawn 12 degrees farther right), the open sea of the northern narrows, the pylon of Santa Trada, Villa San Giovanni, the column (76, drawn 4 degrees
farther left), Aspromonte (96) and Reggio (133, pulled in by 20 degrees). The temple of Cristo Re stands on the left (63) and the cathedral on the right (92),
its front towards the viewer and turned to the left, with the clock tower before it on the same side. The harbour opens to the left.
Heights are about 1:5.2 and the plan is squeezed much more. The shape of the column and its statue, the fort, the fronts of the churches, the figures of the clock,
the harbour station and its lettering, ships, colours and all streets are drawn from memory. The market below Cristo Re, the belvedere and the villas are invented.
"""
from math import atan2, ceil, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from civic import tricolour
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 15., 2.
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
mare, orizzonte = -1., 29.              # the quays are at zero. The strait ends at the Calabrian shore
linea = lens.see(0.,orizzonte,mare)[1]


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Pietra chiara','f3ead9','d9ccb4'), ('Pietra','e4d6bc','c3b18f'), ('Pietra dorata','d8b47c','ab8650'), ('Bastione','b98f63','86643f'), ('Bastione scuro','9a7753','6d5338'), ('Bastione chiaro','cfa97a','a17f55'),
        ('Marmo','f8f4ea','ded5c6'), ('Marmo grigio','b9b7b3','8f8d8b'), ('Marmo rosa','d79c8c','b27568'), ('Marmo verde','74917d','53705e'), ('Basalto','66656b','4a4a51'), ('Lastrico','b8b0a2','958c7e'),
        ('Lastrico chiaro','dcd2c0','bcb09b'), ('Asfalto','74747a','55555c'), ('Cemento','c6c0b5','9c958a'), ('Banchina','d3cabb','ada28f'), ('Scogliera','a39a8c','766d60'), ('Sabbia','e6d5b0','c9b488'),
        ('Terra','b8976b','8f714a'), ('Prato','86a256','5f7f3d'), ('Prato di collina','99a55c','6f8445'), ('Prato secco','b3ac68','8c8649'), ('Ghiaia','dccba7','baa47f'), ('Corteccia','7d6550','534231'), ('Legno','98694a','6a4731'),
        ('Cotto','ba694b','8f4934'), ('Cotto chiaro','cf9b79','a5774f'), ('Graniglia','d3c8b6','ada18d'), ('Guaina','939089','716d68'), ('Calce','f6f0e4','dcd2be'), ('Intonaco grigio','c9c7c0','a4a19a'),
        ('Cupola','e9e4d8','c4bdae'), ('Grigio navale','9aa5ad','7f8b94'), ('Grigio ponte','737e86','59636b'), ('Ruggine','a8603f','7c432c')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Smalto','fcf9f1'), ('Rosso','c63b30'), ('Blu','2862a4'), ('Blu notte','22365c'), ('Celeste','7db3d2'), ('Verde','3a8560'), ('Verde scuro','2e5848'), ('Giallo','f1bd42'), ('Arancio','e8773a'),
        ('Nero','27282d'), ('Pelle','d99c72'), ('Pelle scura','a06a48'), ('Capelli','382921'), ('Gomma','2b2b30'), ('Rosa','de8196'), ('Lavanda','a193c4'), ('Turchese','45b1ad'), ('Porta','6c4732'),
        ('Persiana verde','4d7c5c'), ('Persiana bruna','7c5842'), ('Stucco','f6ecd6'), ('Ombra','453b33'), ('Carena','8d3b30'), ('Vaso','c17b57')):
    surface(name,tone,.55)
surface('Zinco','a5b1b8',.46,.2,('798790',(2.4,2.4,1.2),.006))
surface('Ghisa','2d3134',.42,.4)
surface('Inox','c9cfd1',.25,.7)
surface('Bronzo','6d5c3d',.42,.5)
surface('Cristallo','304654',.2,.3)
surface('Lampada','ffd693',.32,glow=6.)
surface('Lampadina','ffe7b2',.32,glow=7.)
surface('Rossa di via','ff3a2c',.32,glow=6.)
surface('Verde di via','35e596',.32,glow=6.)
for name,course in (('Bastione',.15),('Bastione scuro',.15),('Bastione chiaro',.13),('Pietra dorata',.13),('Pietra',.15)):
    city_bond(material(name),course=course)
city_paving(material('Lastrico chiaro'),.52,.36,radians(5.3))
city_paving(material('Lastrico'),.6,.42,radians(-14.))


def luminoso(name, tone, rough, metal, glow, share):
    """A surface with a light of its own that follows the hours."""
    bs = surface(name,tone,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(glow)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',share.get(phase,0.),frame)


luminoso('Oro','f2b233',.3,.45,'ffb432',dict(dawn=.16,day=.1,evening=.2,dusk=.42,night=.5))
luminoso('Oro in ombra','b87a22',.36,.45,'d98a20',dict(dawn=.08,day=.04,evening=.1,dusk=.24,night=.28))
luminoso('Lettere','fffaf0',.5,0.,'fff0d0',dict(dawn=.3,day=.12,evening=.3,dusk=.9,night=1.1))
luminoso('Stele','f6eedd',.7,0.,'ffe2b0',dict(dawn=.04,evening=.03,dusk=.12,night=.14))


def intonaco(name, tone, shade, sotto, usura):
    """Painted plaster that has come off in patches."""
    mat = surface(name,tone,.84,texture=(shade,(1.6,1.8,2.9),.01))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    noise, band, mix = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeMixRGB')
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1.3, 6.
    link(add('ShaderNodeNewGeometry').outputs['Position'],noise.inputs['Vector'])
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = .7-usura, .73-usura
    link(noise.outputs['Fac'],band.inputs[0])
    link(band.outputs[0],mix.inputs[0])
    bs = tree.nodes['Principled BSDF']
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = color(sotto)
    link(mix.outputs[0],bs.inputs['Base Color'])


toni = []
for name,tone,shade,sotto,usura in (
        ('Panna','f6ebcf','d9c7a0','d2bd95',.05), ('Paglia','f1dca4','cfb274','cdb68c',.06), ('Ocra','e4b566','ba8743','cdb58a',.08), ('Albicocca','eec39a','c79468','d2b896',.07), ('Rosa antico','e6b3a0','bd8571','ceb398',.07),
        ('Corallo','d58f70','aa6549','d3b893',.07), ('Salvia','c9d3ba','a0ad90','cfc09c',.06), ('Perla','dcd8cc','b4aea1','c0ad8e',.05), ('Avorio','f8f2e2','dbd0b9','cdbd9d',.04), ('Miele','dda25c','ae7638','d0b88e',.08)):
    toni.append('Intonaco '+name)
    intonaco(toni[-1],tone,shade,sotto,usura)
coppi = [city_pantiles('Coppi '+name,tone,shade) for name,tone,shade in
         (('rossi','c4744c','8e4b33'), ('vecchi','ae6c4b','79482f'), ('chiari','cf8a5e','9e5d3c'), ('bruni','a06e52','724a38'))]

vetri = []
for i,(base,shade,tint,gain) in enumerate((
        ('56758c','33465a','986549',.02), ('647581','353a48','c78747',.05), ('4a6174','2b3142','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.7), ('5a4d45','2c2428','ef8b35',1.3), ('676260','2d2b34','ffd291',2.2))):
    vetri.append('Vetro %d'%i)
    bs = surface(vetri[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',
            {'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Pino',('223d2b','2d4c30','3d5e3a','517244','698a4b','8a9f55','a8b468')),
        ('Ficus',('1f3a26','2b4c2c','3b6034','50783c','6b9147','8aa956','a9bf6a')),
        ('Olivo',('55654c','667658','798968','8d9c7a','a2ae8e','b8c2a4','ccd3ba')),
        ('Cipresso',('1c3426','27432c','335335','42643c','557645','6d8a50','88a05f')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78')),
        ('Tiglio',('2f4d2c','3f6233','55793b','6f9244','8caa50','a9bf62','c4d17a'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c22f6a','d9488a','ea7fb0','f1efe4')):
    foliage('Fiore %d'%i,tone,(tone,(9.,9.,9.),.02))


def vetro(rng, caldo=False):
    return vetri[rng.choice((2,3,3,4,4,5) if caldo else (0,0,1,1,2,2,3,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def mondo(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


def taglia(loop, u, v, c):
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


def lati(loop):
    """Every side of a counterclockwise outline as (u, v, c). A point lies u*x+v*d-c metres inside it."""
    out = []
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        n = hypot(c-a,e-b)
        out.append(((b-e)/n,(c-a)/n,((b-e)*a+(c-a)*b)/n))
    return out


def restringi(loop, t):
    """Move every side of a convex outline inwards."""
    out = loop
    for u,v,c in lati(loop):
        out = taglia(out,-u,-v,-c-t) if out else out
    return out


def area(loop):
    return .5*sum(a*e-c*b for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))


def centro(loop):
    return sum(p[0] for p in loop)/len(loop), sum(p[1] for p in loop)/len(loop)


def dentro(loop, x, d, margine=0.):
    return all(u*x+v*d-c >= margine for u,v,c in lati(loop))


def pulisci(loop, least=.04):
    """Drop the short sides that clipping leaves behind."""
    out = list(loop)
    while len(out) > 2:
        n, i = min((hypot(q[0]-p[0],q[1]-p[1]),i) for i,(p,q) in enumerate(zip(out,out[1:]+out[:1])))
        if n > least:
            return out
        del out[i]
    return []


def dividi(loop, rng, sbieco=.0):
    """Cut a block across its longer side."""
    a, b = max(zip(loop,loop[1:]+loop[:1]), key=lambda e: hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]))
    way = atan2(b[1]-a[1],b[0]-a[0])
    def span(t):
        s = [x*cos(t)+d*sin(t) for x,d in loop]
        return max(s)-min(s)
    if span(way+pi/2) > span(way):
        way += pi/2
    size = span(way)
    way += rng.gauss(0.,sbieco) if sbieco else 0.
    u, v = cos(way), sin(way)
    x, d = centro(loop)
    c = x*u+d*v+rng.uniform(-.1,.1)*size
    return taglia(loop,u,v,c), taglia(loop,-u,-v,-c)


def lotti(loop, rng, plot=6.):
    """Divide a block into houses that stand wall to wall."""
    if len(loop) < 3:
        return []
    if area(loop) < plot*rng.uniform(.78,1.5):
        return [loop]
    return [house for part in dividi(loop,rng) for house in lotti(part,rng,plot)]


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
    return passi(fine,step)


def passi(fine, step):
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


def accanto(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def liscia(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def interpola(line, x):
    for (a,p),(b,q) in zip(line,line[1:]):
        if x <= b:
            return p+(q-p)*(x-a)/max(1e-9,b-a)
    return line[-1][1]


def in_giro(loop, x, d):
    """Whether a point lies inside any simple outline."""
    inside = False
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        if (b > d) != (e > d) and x < a+(c-a)*(d-b)/(e-b):
            inside = not inside
    return inside


def lontano(line, x, d):
    """Distance from a polyline of (x, d, ...) points."""
    best = 1e9
    for p,q in zip(line,line[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = min(1.,max(0.,((x-p[0])*u+(d-p[1])*v)/max(1e-9,u*u+v*v)))
        best = min(best,hypot(x-p[0]-t*u,d-p[1]-t*v))
    return best


# --- The lie of the land ---------------------------------------------------------------------

punta = -2.9, -4.8                      # the round bastion with the column
falce = curva([(-2.9,-4.8),(-2.3,-1.2),(-.9,2.7),(1.6,6.9),(5.1,9.6),(8.7,9.2),(11.8,6.),(14.,.4),(15.5,-6.8),(16.4,-15.)],.45)      # the sickle from its tip to its root
lunga = len(falce)-1
suolo_falce = -.3
porto = curva([(-60.,14.),(-30.,-2.),(-24.,-6.4),(-19.,-10.4),(-14.,-14.2),(-9.5,-17.2),(-5.,-19.4),(0.,-20.6),(6.,-21.),(10.8,-20.5),(13.2,-18.6),(13.95,-14.6)],.5)     # the quays of the city
mezzogiorno = curva([(18.9,-14.6),(20.4,-17.6),(24.4,-20.4),(32.,-23.4),(60.,-31.)],.6)         # the shore south of the harbour
viale = curva([(4.4,-82.),(2.5,-62.),(.8,-45.),(-1.2,-23.4)],.5)                               # the avenue that runs down to the water, towards the column
giro = 5.3                              # the streets of 1911 follow it


def mezza(i):
    """Half the width of the spit at sample i of its middle line."""
    t = i/lunga
    return interpola([(0.,1.5),(.07,1.15),(.16,1.5),(.3,2.),(.5,2.3),(.72,2.4),(1.,2.5)],t)


bordo_porto = [p[:2] for p in porto]
bordo_sud = [p[:2] for p in mezzogiorno]


def riva(x):
    """The edge of the city's ground at x."""
    if x <= bordo_porto[-1][0]:
        return interpola(bordo_porto,x)
    return interpola(bordo_sud,x) if x >= bordo_sud[0][0] else bordo_porto[-1][1]


# Hills as (x, d, height, flat top, fall): the spur of Cristo Re, the hill of Montalto and the slope the viewer stands on.
colli = ([(-5.9,-43.4,2.45,2.5,2.7),(-10.4,-52.,2.3,2.4,4.6),(-15.,-66.,3.2,4.,8.)],
         [(14.6,-51.4,2.3,2.4,4.2),(18.6,-66.,3.4,4.,8.)],
         [(-60.,-74.,2.4,3.,17.),(-14.,-74.,2.2,3.,17.),(4.,-78.,1.8,3.,18.),(20.,-74.,2.2,3.,16.),(60.,-74.,2.6,3.,17.)])


# The upper ring road, and a terrace in its bend.
anello = curva([(-36.,-60.),(-24.,-57.4),(-15.,-56.4),(-9.6,-56.8),(-4.6,-55.),(1.6,-54.6),(7.,-55.6),(12.,-57.4),(20.,-58.6),(36.,-60.)],.5)
belvedere = -2.9, -53.1, 0.


def rilievo(x, d):
    best = 0.
    for line in colli:
        for (a,b,h,r,w),(c,e,k,s,v) in zip(line,line[1:]):
            p, q = c-a, e-b
            t = min(1.,max(0.,((x-a)*p+(d-b)*q)/(p*p+q*q)))
            away = hypot(x-a-t*p,d-b-t*q)
            best = max(best,(h+(k-h)*t)*(1.-liscia((away-r-(s-r)*t)/(w+(v-w)*t))))
    return best


def terreno(x, d):
    """Height of the ground on the city side of the water."""
    return max(0.,rilievo(x,d)-.12)


# --- Masonry ---------------------------------------------------------------------------------

def pannello(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisma(f, loop, z0, z1, mat, top=None):
    """Upright walls over a counterclockwise outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def tornio(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def rettangolo(w, l, x=0., d=0.):
    return [(x-w*.5,d-l*.5),(x+w*.5,d-l*.5),(x+w*.5,d+l*.5),(x-w*.5,d+l*.5)]


def arco(f, w, h, rise, frame, mat, glass=None, n=8, depth=.94, acuto=False):
    """An arched opening with a moulded reveal, springing at h. The sill is at zero. acuto draws a pointed one."""
    if acuto:
        # Two arcs struck from beyond the middle.
        r = (w*w*.25+rise*rise)/w
        line = [(-w*.5,0.)]
        for i in range(n+1):
            t = i/n
            s = -1. if t <= .5 else 1.
            z = rise*sin(pi*.5*min(1.,2.*t if t <= .5 else 2.-2.*t))
            line.append((s*(sqrt(max(0.,r*r-z*z))-(r-w*.5)),h+z))
        line.append((w*.5,0.))
    else:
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
    return line


def tetto(f, loop, z, slope, timpani=(), mat=None, gronda=.1):
    """A tiled roof. Every side rises inwards at the same pitch, except the ones listed as gables."""
    mat = mat or coppi[0]
    lines = lati(loop)
    rising = [i for i in range(len(loop)) if i not in timpani]
    wide = [(-1e3,-1e3),(1e3,-1e3),(1e3,1e3),(-1e3,1e3)]
    for i,(u,v,c) in enumerate(lines):
        wide = taglia(wide,-u,-v,(gronda if i in rising else .05)-c)
    for i in rising:
        u, v, c = lines[i]
        part = wide
        for j in rising:
            if j != i:
                p, q, r = lines[j]
                part = taglia(part,u-p,v-q,c-r)
        part = pulisci(part,.02)
        if len(part) < 3:
            continue
        top = [(x,d,z+slope*(u*x+v*d-c)) for x,d in part]
        f.face(top,mat)
        for (a,b),(p,q) in zip(zip(part,part[1:]+part[:1]),zip(top,top[1:]+top[:1])):
            x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
            t = u*x+v*d-c
            if any(j > i and abs(p1*x+q1*d-r1-t) < 1e-4 and abs(p1*a[0]+q1*a[1]-r1-u*a[0]-v*a[1]+c) < 1e-4 for j,(p1,q1,r1) in enumerate(lines) if j in rising):
                f.tube((p[0],p[1],p[2]+.012),(q[0],q[1],q[2]+.012),.036,mat,n=5)
            elif abs(t+gronda) < 1e-3:
                # The eaves: a thin edge of tiles in shadow.
                f.face([(p[0],p[1],p[2]-.045),(q[0],q[1],q[2]-.045),q,p],'Vaso')


def timpano(lines, rising, a, b):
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

griglia, ovest, sud = .2, -42., -92.
altezze = np.full((430,700),-9.)


def segna(loop, h):
    """Remember how tall the town is here, so nothing is drawn behind it."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(429,int((v-ovest)/griglia))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(699,int((v-sud)/griglia))) for v in (min(ds),max(ds))]
    x = ovest+griglia*(np.arange(i0,i1+1)+.5)[:,None]
    d = sud+griglia*(np.arange(j0,j1+1)+.5)[None,:]
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for u,v,c in lati(loop):
        mask &= u*x+v*d-c >= 0.
    part = altezze[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def altezza(x, d):
    i, j = int((x-ovest)/griglia), int((d-sud)/griglia)
    return altezze[i,j] if 0 <= i < 430 and 0 <= j < 700 else -9.


def visto(x, d, z, gioco=.3):
    """Whether the camera sees a point over the houses in front of it."""
    u, v = lens.x-x, lens.d-d
    n = hypot(u,v)
    rise = (lens.z-z)/n
    return all(z+rise*s+gioco > altezza(x+u/n*s,d+v/n*s) for s in (.3,.6,.9,1.3,1.8,2.4,3.2,4.2,5.5,7.,9.))


def in_quadro(x, d, z=1., margine=1.6):
    """Inside the full frame, with room for the camera to move."""
    u, top = lens.see(x,d,z)
    return abs(u) < 22.6+margine and top < 1.07


def di_fronte(a, b):
    """How squarely a wall looks at the camera."""
    x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    u, v = lens.x-x, lens.d-d
    return ((b[1]-a[1])*u-(b[0]-a[0])*v)/max(1e-6,hypot(b[0]-a[0],b[1]-a[1])*hypot(u,v))


def muro(f, a, b, z=0.):
    """A frame on a side of an outline, and its length."""
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])

# --- The Madonna on her column ----------------------------------------------------------------

glifi = {'A':((0,0,1,4),(1,4,2,0),(.45,1.5,1.55,1.5)), 'B':((0,0,0,4),(0,4,1.4,4),(1.4,4,1.8,3),(1.8,3,1.3,2.1),(0,2.1,1.3,2.1),(1.3,2.1,2,1.1),(2,1.1,1.4,0),(1.4,0,0,0)),
         'C':((2,3.2,1.4,4),(1.4,4,.5,4),(.5,4,0,3.2),(0,3.2,0,.8),(0,.8,.5,0),(.5,0,1.4,0),(1.4,0,2,.8)), 'D':((0,0,0,4),(0,4,1.2,4),(1.2,4,2,3),(2,3,2,1),(2,1,1.2,0),(1.2,0,0,0)),
         'E':((0,0,0,4),(0,0,1.9,0),(0,2,1.5,2),(0,4,1.9,4)), 'I':((1,0,1,4),), 'M':((-.35,0,-.35,4),(-.35,4,1,1.),(1,1.,2.35,4),(2.35,4,2.35,0)), 'N':((0,0,0,4),(0,4,2,0),(2,0,2,4)),
         'O':((0,.8,0,3.2),(2,.8,2,3.2),(.6,0,1.4,0),(.6,4,1.4,4),(0,.8,.6,0),(1.4,0,2,.8),(2,3.2,1.4,4),(.6,4,0,3.2)), 'P':((0,0,0,4),(0,4,1.4,4),(1.4,4,2,3.1),(2,3.1,1.4,1.9),(1.4,1.9,0,1.9)),
         'R':((0,0,0,4),(0,4,1.4,4),(1.4,4,2,3.1),(2,3.1,1.4,2.),(1.4,2.,0,2.),(1.,2.,2.1,0)), 'S':((2,3.3,1.4,4),(1.4,4,.5,4),(.5,4,0,3.1),(0,3.1,2,1.),(2,1.,1.5,0),(1.5,0,.5,0),(.5,0,0,.7)), 'T':((1,0,1,4),(0,4,2,4)), 'U':((0,4,0,.8),(0,.8,.6,0),(.6,0,1.4,0),(1.4,0,2,.8),(2,.8,2,4)), 'V':((0,4,1,0),(1,0,2,4))}

passo = {'I':.52, ' ':.62, 'M':1.27}      # how far each letter takes the line on, the others count 1


def scritta(put, text, h, wide, bold, mat):
    """Flat capitals. Pass each stroke and its index within the letter to the wall."""
    k = h/4.
    x = -wide*sum(passo.get(c,1.) for c in text)*.5
    for c in text:
        w, largo = wide*.36, wide*passo.get(c,1.)
        x += largo*.5
        for i,(a,b,p,q) in enumerate(glifi.get(c,())):
            ax, az, px, pz = x+(a-1.)*w, b*k, x+(p-1.)*w, q*k
            n = hypot(px-ax,pz-az)
            u, v = (px-ax)/n*bold, (pz-az)/n*bold
            put([(ax-u*.8+v,az-v*.8-u),(px+u*.8+v,pz+v*.8-u),(px+u*.8-v,pz+v*.8+u),(ax-u*.8-v,az-v*.8+u)],mat,i)
        x += largo*.5


def madonna(f, h):
    """The Virgin of the Letter: crowned, in a long mantle, the right hand raised in blessing, the letter in the left."""
    n = 26
    def guscio(levels, a0, a1, m, mat, waves):
        pts = []
        for t,rx,rd,fold,d in levels:
            for i in range(m+1):
                a = a0+(a1-a0)*i/m
                r = 1.+fold*cos(waves*a+.6)
                pts.append((h*rx*r*cos(a),h*(d+rd*r*sin(a)),h*t))
        f.shape(pts,[(j*(m+1)+i,j*(m+1)+i+1,(j+1)*(m+1)+i+1,(j+1)*(m+1)+i) for j in range(len(levels)-1) for i in range(m)],mat)
    guscio(((0.,.185,.15,.13,0.),(.05,.18,.148,.13,0.),(.2,.155,.13,.11,0.),(.36,.135,.115,.09,0.),(.48,.12,.102,.05,0.),(.56,.108,.092,.02,0.),(.64,.12,.098,.01,0.),(.72,.128,.09,0.,0.),(.775,.11,.075,0.,0.),(.81,.052,.05,0.,0.),(.85,.036,.036,0.,0.)),0.,2*pi,n,'Oro',9)
    # The mantle falls from the crown of the head down her back and swings out at the hem.
    guscio(((.02,.27,.21,.1,.02),(.16,.235,.19,.1,.02),(.34,.2,.165,.08,.015),(.52,.17,.14,.05,.01),(.68,.158,.122,.03,.005),(.77,.135,.1,.0,.005),(.83,.082,.074,0.,.008),(.9,.07,.068,0.,.008),(.95,.05,.052,0.,.006),(.965,.01,.01,0.,.004)),
           -.32*pi+.0,1.32*pi,n,'Oro in ombra',8)
    guscio(((.02,.262,.2,.1,.02),(.16,.227,.18,.1,.02),(.34,.192,.155,.08,.015),(.52,.162,.13,.05,.01),(.68,.15,.112,.03,.005),(.77,.127,.09,.0,.005),(.83,.074,.066,0.,.008),(.9,.062,.06,0.,.008),(.95,.042,.044,0.,.006))[::-1],
           -.32*pi+.0,1.32*pi,n,'Oro in ombra',8)
    f.lump(0.,-.006*h,.885*h,.047*h,.05*h,.058*h,'Oro',n=12,bands=7)
    tornio(f,[(.93*h,.056*h),(.95*h,.058*h),(.985*h,.07*h)],'Oro',12)
    for i in range(6):
        a = 2*pi*i/6
        f.lump(.066*h*cos(a),.066*h*sin(a),.997*h,.011*h,.011*h,.016*h,'Oro',n=5,bands=3)
    f.tube((-.118*h,-.01*h,.745*h),(-.205*h,-.055*h,.665*h),.044*h,'Oro',.036*h,n=8)
    f.tube((-.205*h,-.055*h,.665*h),(-.215*h,-.13*h,.8*h),.034*h,'Oro',.02*h,n=8)
    f.lump(-.216*h,-.138*h,.83*h,.02*h,.016*h,.034*h,'Oro',n=7,bands=4)
    f.tube((.118*h,-.01*h,.745*h),(.185*h,-.045*h,.62*h),.044*h,'Oro',.036*h,n=8)
    f.tube((.185*h,-.045*h,.62*h),(.115*h,-.155*h,.6*h),.034*h,'Oro',.022*h,n=8)
    f.lump(.108*h,-.165*h,.6*h,.022*h,.018*h,.022*h,'Oro',n=7,bands=4)
    f.box(.1*h,-.178*h,.635*h,.075*h,.012*h,.1*h,'Lettere')


cima = 10.55                            # the crown of the statue


def stele():
    """The column on its stepped base, a ring of lamps round the capital, a globe and the gilded statue."""
    f = Frame('Madonna della Lettera',*punta,0.)
    top = 1.62
    for (z0,z1,r) in ((top-.1,top+.26,1.62),(top+.26,top+.5,1.3),(top+.5,top+.7,1.05)):
        tornio(f,[(z0,r),(z1-.04,r),(z1-.04,r+.04),(z1,r+.04)],'Pietra chiara',24)
    z = top+.7
    tornio(f,[(z,.86),(z+.1,.86),(z+.14,.76),(z+1.02,.72),(z+1.06,.82),(z+1.14,.86),(z+1.18,.86)],'Stele',24)
    for i in range(8):
        a = 2*pi*(i+.5)/8
        g = f.child(.745*cos(a),.745*sin(a),z+.22,degrees(a)+90.)
        g.box(0.,0.,.32,.3,.05,.62,'Pietra')
        pannello(g,0.,-.03,.32,.2,.5,'Pietra chiara')
    z += 1.18
    end = cima-1.62-.98
    tornio(f,[(z,.62),(z+.12,.62),(z+.2,.52),(end-.1,.385),(end-.02,.44)],'Stele',8)
    for i in range(8):
        a = 2*pi*(i+.5)/8
        f.tube((.5*cos(a),.5*sin(a),z+.24),(.372*cos(a),.372*sin(a),end-.12),.03,'Pietra chiara',.022,n=5)
    tornio(f,[(end-.02,.42),(end+.06,.46),(end+.2,.66),(end+.26,.76),(end+.34,.76)],'Stele',24)
    for i in range(18):
        a = 2*pi*i/18
        f.lump(.79*cos(a),.79*sin(a),end+.3,.045,.045,.05,'Lampadina',n=6,bands=3)
        f.box(.7*cos(a),.7*sin(a),end+.42,.02,.02,.16,'Pietra chiara')
    ring = [(.7*cos(2*pi*i/18),.7*sin(2*pi*i/18),end+.5) for i in range(19)]
    f.line(ring,.018,'Pietra chiara',n=4)
    tornio(f,[(end+.34,.42),(end+.46,.4),(end+.5,.24)],'Pietra chiara',16)
    f.lump(0.,0.,end+.72,.25,.25,.25,'Oro',n=18,bands=10)
    madonna(f.child(0.,0.,end+.95),cima-end-.95)
    for a,w in ((-64.,60.),(-116.,60.)):
        x, d = 2.3*cos(radians(a)), 2.3*sin(radians(a))
        f.light('Stele • Faro',(x,d,top+.35),w,.2,'ffdca6',(0.,0.,6.4))
    f.light('Stele • Madonna',(-.35,-2.6,top+.6),64.,.12,'ffd68e',(0.,0.,cima-.7))


def bandiera(label, x, d, z, width, rot=0., campo='Rosso', croce='Giallo'):
    """The city's own flag, a golden cross on red, in the breeze."""
    cols, rows = 18, 10
    b = city_parts()
    vertices = []
    for i in range(cols+1):
        u = i/cols
        for j in range(rows+1):
            v = j/rows
            curl = sin(u*8.3+.692*v)+.26*sin(u*15.1-v*1.324)
            vertices.append((width*(.942+.024*curl)*u,.138*width*u*curl,-width*(v*2/3+u*(.104+.082*curl))))
    for tint in (campo,croce):
        faces = []
        for i in range(cols):
            for j in range(rows):
                if (i in (8,9) or j in (4,5)) == (tint == croce):
                    t = i*(rows+1)+j
                    faces.append((t,t+1,t+rows+2,t+rows+1))
        used = sorted(set(v for quad in faces for v in quad))
        local = {v:i for i,v in enumerate(used)}
        b.add([vertices[i] for i in used],[tuple(local[k] for k in quad) for quad in faces],tint)
    b.draw(label,x,d,z,rot)['breeze'] = 1.


def asta(f, x, d, z, h, chi='italia', width=.5, rot=.15):
    """A flagstaff with its flag, at a point of a frame."""
    f.tube((x,d,z),(x,d,z+h),.02,'Smalto',.012,n=6)
    f.lump(x,d,z+h+.02,.026,.026,.026,'Oro',n=6)
    p = mondo(f,x,d)
    top = f.p(x,d,z+h-.02).z
    if chi == 'italia':
        tricolour('Bandiere • Italia',*p,top,width,('3a8560','fcf9f1','c63b30'),rot,vertical=True)
    else:
        bandiera('Bandiere • Messina',*p,top,width,rot)


def forte(rng):
    """San Salvatore: the round bastion with its inscription, and what is left of the fort behind it."""
    f = Frame('Forte San Salvatore',*punta,0.)
    n = 72
    tornio(f,[(-1.6,3.13),(-1.03,3.1),(-.98,3.1),(1.36,2.86)],'Bastione',n,lid=False)
    tornio(f,[(1.32,2.94),(1.4,2.97),(1.48,2.94),(1.48,2.84)],'Pietra chiara',n,lid=False)
    tornio(f,[(1.46,2.86),(1.72,2.84),(1.72,2.6),(1.6,2.6)],'Bastione chiaro',n,lid=False)
    tornio(f,[(1.6,2.62),(1.62,2.62)],'Lastrico chiaro',n)
    tornio(f,[(-1.05,3.16),(-.86,3.13),(-.82,3.06)],'Bastione scuro',n,lid=False)
    # Broad merlons with splayed gaps for the old guns.
    m = 20
    for i in range(m):
        a0, a1 = 2*pi*(i+.13)/m, 2*pi*(i+.87)/m
        pts = []
        for z,r0,r1 in ((1.72,2.62,2.85),(1.98,2.63,2.83)):
            for k in range(4):
                a = a0+(a1-a0)*k/3
                pts += [(r1*cos(a),r1*sin(a),z),(r0*cos(a),r0*sin(a),z)]
        faces = []
        for k in range(3):
            o = 2*k
            faces += [(o,o+2,o+10,o+8),(o+3,o+1,o+9,o+11),(o+8,o+10,o+11,o+9)]
        faces += [(1,0,8,9),(6,7,15,14)]
        f.shape(pts,faces,'Bastione chiaro')
        am = .5*(a0+a1)
        g = f.child(2.74*cos(am),2.74*sin(am),1.98,degrees(am)+90.)
        g.box(0.,0.,.02,5.48*sin(pi*.37/m)*1.03,.28,.045,'Pietra chiara')
    def lettera(points, mat, stroke):
        # The line runs round the wall. Its middle looks at the city.
        def at(u, z):
            r = 3.1-.1026*(z+.98)+.022+.003*stroke
            a = -pi/2+.02+u/2.98
            return (r*cos(a),r*sin(a),z)
        f.face([at(u,.42+z) for u,z in points],mat)
    scritta(lettera,'VOS ET IPSAM CIVITATEM BENEDICIMUS',.44,.222,.021,'Lettere')
    for i in range(20):
        a = radians(-164.+8.2*i)
        if i%3 == 1:
            g = f.child(2.99*cos(a),2.99*sin(a),0.,degrees(a)+90.)
            g.box(0.,-.02,-.12,.24,.1,.28,'Pietra chiara')
            pannello(g,0.,-.075,-.12,.14,.18,'Ombra')
    # Warm floodlights on the rocks bring out the wall and its inscription at night.
    for a in (-140.,-104.,-68.,-34.):
        x, d = 3.95*cos(radians(a)), 3.95*sin(radians(a))
        lamp('Faro del bastione',f.p(x,d,-.55),13.,.25,'ffb566').visible_glossy = False
        f.box(3.5*cos(radians(a)),3.5*sin(radians(a)),-.86,.12,.1,.1,'Ghisa')
    # The gate, a landing stage and steps down to the water.
    g = f.child(3.02*cos(radians(-28.)),3.02*sin(radians(-28.)),0.,62.)
    arco(g.child(0.,-.02,-.84),.36,.5,.18,.07,'Pietra chiara','Porta',8)
    g.box(0.,-.34,-.92,1.,.7,.14,'Lastrico chiaro')
    for i in range(3):
        g.box(0.,-.72-.09*i,-.98-.05*i,.8,.1,.1,'Lastrico chiaro')
    # A sentry box with a stone cap, lamps, tubs and visitors on the platform.
    a = radians(-8.)
    k = f.child(2.86*cos(a),2.86*sin(a),1.4)
    tornio(k,[(-.3,.08),(0.,.26),(.62,.25),(.64,.3),(.7,.3),(.86,.2),(.98,.03)],'Bastione chiaro',12)
    k.lump(0.,0.,1.02,.04,.04,.05,'Pietra chiara',n=6)
    for a in (-60.,-100.,-140.):
        pannello(k.child(0.,0.,0.,a+90.).child(0.,-.255),0.,-.006,.34,.07,.2,'Ombra')
    for i in range(10):
        a = radians(-162.+16.*i)
        if i%3 == 0:
            lampione(f.child(2.42*cos(a),2.42*sin(a),1.62),.62,1,i in (3,6),3.)
        elif i%3 == 1:
            vaso(f.child(2.4*cos(a),2.4*sin(a),1.62),.075,rng)
        else:
            g = f.child(2.36*cos(a),2.36*sin(a),1.62,degrees(a)+90.)
            panchina(g,.42)
    spots = []
    for a,r,c in ((-52.,2.1,2),(-74.,2.0,1),(-96.,2.15,2),(-120.,2.05,3),(-143.,2.1,2),(-25.,2.1,2),(12.,2.1,1),(-168.,2.15,1)):
        spots.append((punta[0]+r*cos(radians(a)),punta[1]+r*sin(radians(a)),1.62,c))
    gente('Forte San Salvatore • Visitatori',spots,rng,.3)
    # Rocks at the foot of the wall.
    k = Frame('Forte San Salvatore • Scogli')
    for i in range(64):
        a = radians(rng.uniform(-205.,25.))
        r = rng.uniform(3.1,3.62)
        s = rng.uniform(.1,.27)
        if abs(degrees(a)+28.) < 12.:
            continue
        k.lump(punta[0]+r*cos(a),punta[1]+r*sin(a),mare+rng.uniform(-.05,.1),s*rng.uniform(.9,1.4),s*rng.uniform(.8,1.2),s*.7,rng.choice(('Scogliera','Scogliera','Bastione scuro')),rng,n=6)
    # The fort proper, lower than the bastion.
    corpo = [(.9,-4.3),(2.05,-1.9),(1.3,.5),(-1.7,.8),(-3.3,-.8),(-3.9,-3.4)]
    g = Frame('Forte San Salvatore • Corpo',punta[0]+1.6,0.)
    prisma(g,corpo,-1.5,.92,'Bastione','Lastrico')
    for a,b in zip(corpo,corpo[1:]+corpo[:1]):
        w, l = muro(g,a,b)
        w.box(0.,.06,1.02,l+.1,.2,.24,'Bastione chiaro')
        w.box(0.,-.03,.84,l+.06,.08,.07,'Pietra chiara')
        for i in range(int(l/.52)):
            u = l*((i+.5)/int(l/.52)-.5)
            pannello(w,u,-.008,.2,.13,.2,'Ombra')
            w.box(u,.06,1.2,.3,.2,.14,'Bastione chiaro')
    h = g.child(.55,-.9,.92,58.)
    capannone(h,1.7,.7,.62,'Intonaco Albicocca',coppi[0],rng)
    h = g.child(-1.6,-.2,.92,20.)
    capannone(h,1.5,.7,.6,'Intonaco Panna',coppi[2],rng)
    pino(g.child(.2,.1,.92),1.5,rng,'Coastal woodland • Falce',7)
    pino(g.child(-2.75,-1.1,.92),1.35,rng,'Coastal woodland • Falce',6)
    asta(g,1.55,-2.1,.92,2.1,'italia',.62)
    asta(g,-3.3,-2.6,.92,2.,'messina',.6)


# --- The sickle ------------------------------------------------------------------------------

arsenale_da = .6                        # share of the spit where the yard begins


def terra_falce(rng):
    """The spit: a quay and a road on the side of the harbour, gardens, a sea wall and a beach on the side of the strait."""
    f, b, k, g = Frame('Shore'), Frame('Bank'), Frame('Scogli della falce'), Frame('Falce • Muri')
    s0, z = 3, suolo_falce
    for i in range(s0,lunga):
        p, q = falce[i], falce[i+1]
        w, v = mezza(i), mezza(i+1)
        t = i/lunga
        # Heading runs from the tip to the root, so the harbour lies on the right.
        a, c = accanto(p,w), accanto(q,v)
        f.face([(*a,mare-.5),(*c,mare-.5),(*c,z),(*a,z)],'Banchina')
        g.beam((*accanto(p,w-.06),z+.02),(*accanto(q,v-.06),z+.02),.16,.09,'Pietra chiara')
        def striscia(r0, r1, h, mat, frame=f):
            # Distances from the edge of the quay.
            frame.face([(*accanto(p,w-r0),z+h),(*accanto(q,v-r0),z+h),(*accanto(q,v-r1),z+h),(*accanto(p,w-r1),z+h)],mat)
        striscia(0.,.55,0.,'Banchina')
        if t < arsenale_da:
            striscia(.55,1.2,.012,'Asfalto')
            striscia(1.2,1.36,.03,'Lastrico chiaro')
            striscia(1.36,2*w-.2 if i == s0 else 2*w-.2,0.,'Prato')
        else:
            striscia(.55,2*w-.2,0.,'Lastrico')
        for r0,z0,r1,z1,mat in ((.3,z,-.12,z-.1,'Prato secco'),(-.12,z-.1,-.75,z-.45,'Sabbia'),(-.75,z-.45,-1.3,mare-.02,'Sabbia'),(-1.3,mare-.02,-2.2,mare-.5,'Sabbia')):
            b.face([(*accanto(p,-w+r0),z0),(*accanto(q,-v+r0),z0),(*accanto(q,-v+r1),z1),(*accanto(p,-w+r1),z1)],mat)
        g.beam((*accanto(p,-w+.18),z+.1),(*accanto(q,-v+.18),z+.1),.13,.24,'Pietra')
        if rng.random() < .6:
            r = rng.uniform(.1,.22)
            k.lump(*accanto(p,-w-rng.uniform(.8,1.45)),mare+.02,r*1.3,r,r*.8,'Scogliera',rng,n=5)
        if i%3 == 0:
            g.tube((*accanto(p,w-.2),z),(*accanto(p,w-.2),z+.13),.035,'Ghisa',.045,n=6)
    for i in range(s0+1,int(lunga*arsenale_da),4):
        x, d = accanto(falce[i],mezza(i)-1.28)
        lampione(g.child(x,d,z,degrees(falce[i][2])),.8,1,i%8 == (s0+1)%8)
    for t,s in ((.2,1),(.27,-1),(.335,1),(.42,-1),(.45,1),(.56,1)):
        x, d, a = sulla_falce(t,0.)
        i = int(t*lunga)
        x, d = accanto(falce[i],mezza(i)-.88-.16*s)
        auto(g.child(x,d,z+.02,a+(0. if s > 0 else 180.)),.56,rng.choice(('Grigio ponte','Smalto','Blu notte','Rosso')),rng.random() < .4)
    spots = []
    for t,n in ((.17,2),(.22,1),(.31,2),(.38,2),(.44,1),(.5,3),(.55,2)):
        i = int(t*lunga)
        spots.append((*accanto(falce[i],mezza(i)-rng.uniform(.25,.5)),z+.01,n))
    gente('Falce • Persone',spots,rng,.3)


def sulla_falce(t, r=0.):
    """Position on the spit: t from the tip to the root, r metres towards the harbour. Returns x, d and the heading in degrees."""
    i = min(lunga-1,int(t*lunga))
    p, q = falce[i], falce[i+1]
    s = t*lunga-i
    x, d = accanto((p[0]+s*(q[0]-p[0]),p[1]+s*(q[1]-p[1]),p[2]),r)
    return x, d, degrees(p[2])


def capannone(f, w, l, h, pareti, copertura, rng, slope=.42, luci=True):
    """A long low building with a ridge along x, windows with shutters and a door in the middle."""
    prisma(f,rettangolo(w,l),-.05,h,pareti)
    tetto(f,rettangolo(w,l),h,slope,(1,3),copertura,.1)
    for x in (-w*.5,w*.5):
        s = 1 if x > 0 else -1
        f.face([(x,-l*.5,h),(x,l*.5,h),(x,0.,h+slope*l*.5)][::s],pareti)
        g = f.child(x,0.,0.,90.*s)
        finestra(g,0.,.2*h/.62,.18,.26,rng,'Stucco','Persiana verde')
    f.box(0.,-l*.5-.02,.05,w+.03,.05,.1,'Pietra')
    f.box(0.,-l*.5-.03,h-.03,w+.04,.07,.05,'Stucco')
    for s in (-1,1):
        f.box(s*(w*.5-.05),-l*.5-.012,h*.5,.1,.04,h,'Stucco')
    if luci:
        n = max(3,int(w/.4))
        for i in range(n):
            u = (w-.16)*((i+.5)/n-.5)
            if i == n//2:
                arco(f.child(u,-l*.5,0.),.22,.3,.11,.04,'Stucco','Porta',6)
            else:
                finestra(f.child(0.,-l*.5),u,h*.32,.17,h*.42,rng,'Stucco','Persiana verde')
    f.box(-w*.28,.05,h+slope*l*.5,.14,.14,.34,'Calce')
    f.box(-w*.28,.05,h+slope*l*.5+.18,.19,.19,.04,'Vaso')


def base_navale(rng):
    """Low barracks of the navy in their gardens, and pines along the sea wall."""
    f = Frame('Base navale')
    for t,r,w,l,h,wall,roof in ((.205,-.42,1.5,.74,.66,'Intonaco Panna',1),(.275,-.62,1.9,.8,.84,'Intonaco Corallo',0),(.345,-.8,1.6,.84,.7,'Intonaco Paglia',2),(.418,-.86,2.2,.9,.98,'Intonaco Avorio',0),
                                (.495,-.95,1.8,.86,.76,'Intonaco Rosa antico',1)):
        x, d, a = sulla_falce(t,r)
        g = f.child(x,d,suolo_falce,a)
        capannone(g,w,l,h,wall,coppi[roof],rng)
        segna([mondo(g,*p) for p in rettangolo(w,l)],suolo_falce+h)
    for t,r,h in ((.165,-.3,1.15),(.238,-.75,1.4),(.24,.25,.95),(.308,-1.2,1.45),(.312,.2,1.),(.38,-1.35,1.5),(.383,.25,1.05),(.455,-1.5,1.45),(.458,.35,1.),(.535,-1.55,1.5),(.533,.1,1.1),(.575,-1.7,1.35),(.58,.3,1.05)):
        x, d, a = sulla_falce(t,r)
        g = f.child(x,d,suolo_falce,rng.uniform(0.,360.))
        if r < 0.:
            pino(g,h,rng,'Coastal woodland • Falce',7)
        else:
            albero(g,'Coastal woodland • Falce','Ficus',h,.52,rng,6)
    for t in (.19,.225,.262,.292,.33,.365,.4,.436,.47,.515,.55):
        x, d, a = sulla_falce(t,rng.choice((-1.3,.42)) if t > .3 else .3)
        cespuglio(f.child(x,d,suolo_falce),rng.uniform(.16,.24),rng,rng.choice((None,0,2,1)))
    x, d, a = sulla_falce(.448,.62)
    asta(f,x,d,suolo_falce,2.2,'italia',.6)


def lanterna(rng):
    """Montorsoli's square lighthouse of 1555 on the side of the strait."""
    x, d, a = sulla_falce(.575,-1.4)
    f = Frame('Lanterna di San Raineri',x,d,suolo_falce,a+14.)
    w = .52
    def quadro(z0, z1, a0, a1, mat):
        f.shape([(i*a0,j*a0,z0) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(i*a1,j*a1,z1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
                [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],mat)
    quadro(-.05,.16,w*1.16,w*1.12,'Bastione scuro')
    quadro(.16,1.05,w,w*.96,'Pietra dorata')
    quadro(1.05,1.14,w*1.06,w*1.06,'Pietra chiara')
    quadro(1.14,2.3,w*.92,w*.87,'Pietra dorata')
    quadro(2.3,2.42,w*1.04,w*1.04,'Pietra chiara')
    for s in range(4):
        g = f.child(0.,0.,0.,90.*s)
        for z,out in ((.55,w*.985),(1.62,w*.905)):
            g.box(0.,-out,z,.2,.04,.32,'Pietra chiara')
            pannello(g,0.,-out-.024,z,.12,.23,vetri[3])
        for e in (-1,1):
            for i in range(9):
                g.box(e*w*(.9 if i > 3 else .955),-w*(.9 if i > 3 else .955),.26+.225*i+.008*(s%2),.13 if i%2 else .1,.09,.15,'Pietra chiara')
        for i in range(5):
            g.box((i-2)*w*.46,-w*.97,2.49,.12,.08,.15,'Pietra chiara')
        lump = g.child((-1 if s%2 else 1)*w*.7,-w*.95,.98)
        lump.lump(0.,0.,0.,.06,.07,.08,'Marmo',n=6)
    tornio(f,[(2.42,.26),(2.82,.24),(2.84,.33),(2.89,.33)],'Smalto',14)
    tornio(f,[(2.89,.17),(3.14,.17)],'Lampada',12)
    for i in range(6):
        a1 = pi*i/3
        f.box(.175*cos(a1),.175*sin(a1),3.01,.02,.02,.26,'Verde scuro')
    tornio(f,[(3.14,.23),(3.18,.23),(3.32,.05),(3.4,.03)],'Verde scuro',12)
    f.light('Lanterna',(0.,-.45,3.),9.,.12,'ffe0a0')


def cittadella(rng):
    """What the sea and the yard have left of the star fort of 1680: a pointed bastion with grass on top."""
    x, d, a = sulla_falce(.685,-1.6)
    f = Frame('Real Cittadella',x,d,suolo_falce,a)
    out = [(-2.1,-.8),(2.1,-.8),(2.5,.5),(0.,2.3),(-2.5,.5)]
    up = [(p*.9,q*.88) for p,q in out]
    for (p,q),(r,s) in zip(zip(out,out[1:]+out[:1]),zip(up,up[1:]+up[:1])):
        f.face([(*p,-.7),(*q,-.7),(*s,.8),(*r,.8)],'Bastione')
        g, w = muro(f,r,s)
        g.box(0.,.03,.82,w+.04,.16,.1,'Pietra chiara')
        g.box(0.,.12,.95,w-.36,.22,.2,'Bastione chiaro')
    f.face([(*p,.8) for p in up],'Prato secco')
    g = f.child(0.,-.8*.88)
    arco(g.child(0.,-.05,.0),.5,.42,.25,.09,'Pietra chiara','Ombra',8)
    for u,v,h in ((-1.3,.3,1.25),(1.2,.4,1.1),(.1,1.1,1.3)):
        pino(f.child(u,v,.8),h,rng,'Coastal woodland • Falce',6)


def gru_portale(f, h, raggio, turn, tono):
    """A slewing dock crane on its portal."""
    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
        f.beam((i*.3,j*.3,0.),(i*.2,j*.2,.42*h),.06,.06,tono)
    f.box(0.,0.,.43*h,.5,.5,.06,tono)
    g = f.child(0.,0.,.45*h,turn)
    g.box(-.08,0.,.09,.5,.3,.2,tono)
    g.box(.16,-.09,.1,.12,.1,.16,'Cristallo')
    top = (-.05,0.,.42*h)
    for s in (-1,1):
        g.beam((.05,s*.1,.16),(raggio,s*.02,.5*h),.05,.045,tono)
        g.beam((-.2,s*.1,.16),top,.04,.04,tono)
        g.beam((.12,s*.1,.16),top,.04,.04,tono)
    for t in (.25,.5,.75):
        g.tube((.05+(raggio-.05)*t,-.08*(1-t)-.02,.16+(.5*h-.16)*t),(.05+(raggio-.05)*(t+.12),.08*(1-t)+.02,.16+(.5*h-.16)*(t+.12)),.012,tono,n=3)
    g.tube(top,(raggio,0.,.5*h),.009,'Ghisa',n=3)
    g.tube((raggio,0.,.5*h),(raggio,0.,.12*h),.006,'Ghisa',n=3)
    g.box(-.26,0.,.14,.16,.26,.16,'Grigio ponte')


def arsenale(rng):
    """The yard and the floating dock with a ship in it, where the sickle turns back to the city."""
    f = Frame('Arsenale')
    for t,r,w,l,h,wall,roof in ((.775,-1.3,2.5,1.3,1.1,'Celeste','Zinco'),(.85,-1.4,2.2,1.2,.9,'Intonaco Panna','Zinco')):
        x, d, a = sulla_falce(t,r)
        g = f.child(x,d,suolo_falce,a)
        capannone(g,w,l,h,wall,roof,rng,.36)
        segna([mondo(g,*p) for p in rettangolo(w,l)],suolo_falce+h)
    for i,(t,r,h,reach,turn,tone) in enumerate(((.655,1.6,2.7,1.6,150.,'Giallo'),(.73,1.7,3.,1.8,40.,'Celeste'),(.81,1.8,2.6,1.5,110.,'Giallo'))):
        x, d, a = sulla_falce(t,r)
        gru_portale(f.child(x,d,suolo_falce,a),h,reach,turn,tone)
    for i in range(12):
        x, d, a = sulla_falce(rng.uniform(.64,.88),rng.uniform(-.2,1.1))
        if altezza(x,d) < -5.:
            f.child(x,d,suolo_falce,a+rng.choice((0.,90.))).box(0.,0.,.12,rng.uniform(.3,.7),rng.uniform(.2,.4),.24,rng.choice(('Ruggine','Blu','Rosso','Zinco','Arancio','Grigio ponte')))
    # The floating dock lies beside the quay with a small ship standing dry in it.
    x, d, a = sulla_falce(.735,mezza(int(.735*lunga))+1.35)
    g = Frame('Arsenale • Bacino galleggiante',x,d,mare,a)
    g.box(0.,0.,.1,4.4,1.7,.34,'Grigio ponte')
    for s in (-1,1):
        g.box(0.,s*.78,.72,4.3,.2,1.,'Carena' if s > 0 else 'Grigio ponte')
        g.box(0.,s*.78,1.24,4.4,.26,.05,'Zinco')
        for i in range(8):
            for e in (-1,1):
                k = g.child(0.,s*.78,0.,90.-90.*e)
                pannello(k,(i/7-.5)*4.,-.106,.95,.16,.1,'Ombra')
    scafo(g.child(.1,0.,.62),3.3,.86,'Blu','Smalto',1.25)
    g.box(-.8,0.,1.2,.8,.6,.5,'Smalto')
    g.box(-.8,0.,1.52,.6,.5,.16,'Cristallo')
    g.box(-.8,0.,1.63,.7,.56,.05,'Smalto')


def stazione(rng):
    """The long, curved front of the harbour station with its slips for the train ferries."""
    f = Frame('Stazione Marittima')
    line = [(15.1,-15.4),(14.6,-13.),(14.2,-10.6),(13.8,-8.2),(13.4,-5.8)]
    for j,(a,b) in enumerate(zip(line,line[1:])):
        g, l = muro(f,b,a,suolo_falce)
        loop, e = rettangolo(l+.03,1.5,0.,.75), .012*(j%2)
        prisma(g,loop,-.05,1.5+e,'Intonaco Avorio','Graniglia')
        g.box(0.,-e*.5,1.52+e,l+.04,.12,.08,'Stucco')
        g.box(0.,-.02-e*.5,.72+e*.5,l+.04,.06,.05,'Stucco')
        n = int(l/.34)
        for i in range(n):
            u = l*((i+.5)/n-.5)
            pannello(g,u,-.008,.38,.22,.5,vetri[(3,4,5,2)[i%4]])
            pannello(g,u,-.008,1.12,.22,.46,vetro(rng))
        segna([mondo(g,*p) for p in loop],1.2)
    # The end towards the city: three tall doors, the name, a clock and a flag.
    g = Frame('Stazione Marittima • testata',15.95,-16.2,0.)
    w, l, h = 2.7, 1.5, 2.05
    prisma(g,rettangolo(w,l,0.,l*.5),-.1,h,'Intonaco Avorio','Graniglia')
    g.box(0.,l*.5,h+.03,w+.14,l+.14,.09,'Stucco')
    g.box(0.,-.02,1.36,w+.05,.07,.06,'Stucco')
    g.box(0.,-.02,.06,w+.05,.08,.14,'Pietra')
    for u in (-.82,0.,.82):
        arco(g.child(u,-.01,.02),.46,.82,.23,.05,'Stucco',vetri[4 if u else 3],8)
    scritta(lambda pts,mat,i: g.face([(u,-.02-.003*i,1.56+z) for u,z in pts],mat),'MESSINA MARITTIMA',.26,.142,.0145,'Porta')
    for s in (-1,1):
        k, _ = muro(g,*(((w*.5,0.),(w*.5,l)) if s > 0 else ((-w*.5,l),(-w*.5,0.))))
        for u in (-.36,.36):
            pannello(k,u,-.008,.3,.26,.72,vetri[2])
            pannello(k,u,-.008,1.5,.26,.34,vetri[1])
    asta(g,0.,l*.5,h+.07,1.15,'italia',.5)
    segna([mondo(g,*p) for p in rettangolo(w,l,0.,l*.5)],h)
    # Platform roofs and tracks between the station and the strait.
    for k,x in enumerate((16.3,17.2,18.1)):
        f.box(x,-10.6,suolo_falce+.52,.55,8.6,.05,'Cemento')
        for i in range(10):
            f.box(x,-14.6+.9*i,suolo_falce+.25,.06,.06,.5,'Ghisa')
    for x,tone in ((16.75,'Verde'),(17.65,'Rosso')):
        for i in range(4):
            g = f.child(x,-13.+1.9*i,suolo_falce)
            g.box(0.,0.,.2,.27,1.8,.3,'Smalto')
            g.box(0.,0.,.24,.28,1.78,.1,'Cristallo')
            g.box(0.,0.,.12,.28,1.78,.06,tone)
            g.box(0.,0.,.37,.24,1.76,.04,'Grigio ponte')


# --- Ships and boats -------------------------------------------------------------------------

def scafo(f, l, beam, paint, band, sheer=1., specchio=False, deck='Legno'):
    """Swept hull along x with a sheer stripe and a gunwale."""
    last = None
    for u,b,h in ((-.49,.72 if specchio else .3,.97),(-.4,.9 if specchio else .66,.87),(-.2,.99,.8),(.05,1.,.76),(.27,.8,.86),(.42,.42,1.06),(.512,.013,1.34)):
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


def barca_a_vela(f, l, band, vento=1., vele=True):
    """A sailing yacht, under sail or with a covered boom at her berth."""
    scafo(f,l,.29*l,'Smalto',band,.85,True)
    f.box(-.04*l,0.,.13*l,.38*l,.18*l,.075*l,'Smalto')
    f.box(-.02*l,0.,.14*l,.27*l,.186*l,.03*l,'Cristallo')
    f.tube((.06*l,0.,.1*l),(.06*l,0.,1.24*l),.014*l,'Smalto',.009*l,n=4)
    f.tube((.06*l,0.,.24*l),(-.4*l,.05*l*vento,.26*l),.012*l,'Inox',n=4)
    if not vele:
        f.tube((.05*l,0.,.27*l),(-.36*l,.045*l*vento,.285*l),.024*l,band,n=5)
        return
    for start,end,foot,head,mat in ((.05,-.4,.28,1.2,'Smalto'),(.48,.09,.18,1.1,'Smalto')):
        rows = [[((start+(end-start)*u)*(1.-t)*l+.06*l*t,vento*l*(.12*sin(pi*u)*(1.-.5*t)+.05*u*(1.-t)),(foot+(head-foot)*t)*l)
                 for u in (0.,.25,.5,.75,1.)] for t in (0.,.12,.3,.5,.7,.88,1.)]
        for j,(low,up) in enumerate(zip(rows,rows[1:])):
            for i in range(4):
                f.face([low[i],low[i+1],up[i+1],up[i]],band if j == 1 else mat)


def gozzo(f, l, paint, rng):
    """A small open boat."""
    scafo(f,l,.36*l,paint,rng.choice(('Smalto','Rosso','Giallo')),1.15,deck='Celeste')
    for u in (-.24,.02,.24):
        f.box(u*l,0.,.115*l,.07*l,.3*l,.022*l,'Legno')


def motoscafo(f, l, band):
    scafo(f,l,.32*l,'Smalto',band,1.,True,'Smalto')
    f.box(-.02*l,0.,.2*l,.3*l,.2*l,.1*l,'Cristallo')
    f.box(-.04*l,0.,.255*l,.34*l,.23*l,.02*l,'Smalto')


def finestrini(f, l, w, x, z, n, h, scelta=(3,4,5,2)):
    """Rows of windows on both sides of a deckhouse of length l and width w, centred on x."""
    for s in (-1,1):
        g = f.child(x,s*w*.5,0.,90.+90.*s)
        for i in range(n):
            pannello(g,((i+.5)/n-.5)*l,-.006,z,l/n*.66,h,vetri[scelta[(i*3+int(z*50))%len(scelta)]])


def caronte(f, l, tono='Blu', lampade=True):
    """A double-ended ferry of the strait: ramps fore and aft, cars on the open deck, the bridge in the middle."""
    b, last = .215*l, None
    for u,k,t in ((-.5,.6,1.1),(-.455,.8,1.04),(-.36,1.,1.),(.36,1.,1.),(.455,.8,1.04),(.5,.6,1.1)):
        rails = [(k*q*b*.5,z*l*t) for q,z in ((.88,-.03),(.95,.012),(.99,.05),(1.,.088))]
        lean = -.03*u if abs(u) > .45 else 0.
        flanks = [[((u+lean*(1.-z/(.09*l)))*l,s*w,z) for w,z in rails] for s in (-1,1)]
        if last:
            for m,side in enumerate(flanks):
                for j,tone in enumerate(('Carena',tono,'Smalto')):
                    quad = [last[m][j],side[j],side[j+1],last[m][j+1]]
                    f.face(quad[::-1] if m else quad,tone)
            f.face([(p[0],p[1],.055*l) for p in (last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1])],'Grigio ponte')
        else:
            f.face(flanks[0]+flanks[1][::-1],'Smalto')
        last = flanks
    f.face((last[0]+last[1][::-1])[::-1],'Smalto')
    for s in (-1,1):
        f.beam((s*.5*l,0.,.05*l),(s*.545*l,0.,.125*l),b*.5,.012*l,'Zinco')
        for i in range(3):
            for j in (-1,0,1):
                auto(f.child(s*(.4-.075*i)*l,j*b*.27,.056*l,0.),.05*l,('Rosso','Smalto','Blu','Zinco','Giallo','Smalto')[(i*2+j+s)%6],i == 1)
    f.box(0.,0.,.1*l,.52*l,b*1.,.09*l,'Smalto')
    f.box(0.,0.,.148*l,.58*l,b*1.08,.008*l,'Smalto')
    finestrini(f,.5*l,b,0.,.118*l,14,.022*l)
    for s in (-1,1):
        f.box(0.,s*b*.503,.078*l,.5*l,.006,.012*l,tono)
        f.box(0.,s*b*.503,.091*l,.5*l,.006,.005*l,'Rosso')
    f.box(0.,0.,.168*l,.36*l,b*.78,.034*l,'Smalto')
    finestrini(f,.34*l,b*.78,0.,.17*l,9,.018*l,(4,3,5,1))
    f.box(0.,0.,.188*l,.4*l,b*.9,.006*l,'Smalto')
    f.box(0.,0.,.206*l,.1*l,b*1.12,.032*l,'Smalto')
    f.box(0.,0.,.21*l,.103*l,b*1.13,.014*l,'Cristallo')
    f.box(0.,0.,.225*l,.115*l,b*1.16,.007*l,'Smalto')
    f.tube((0.,0.,.225*l),(0.,0.,.315*l),.007*l,'Smalto',.004*l,n=5)
    f.box(0.,0.,.27*l,.012*l,.075*l,.005*l,'Smalto')
    f.lump(0.,0.,.318*l,.008*l,.008*l,.009*l,'Lampadina',n=5,bands=2)
    for s in (-1,1):
        f.prism([(s*.13*l-.026*l,.19*l),(s*.13*l+.026*l,.19*l),(s*.13*l+.02*l,.262*l),(s*.13*l-.02*l,.262*l)],-b*.13,b*.26,tono)
        f.box(s*.13*l,0.,.243*l,.05*l,b*.272,.012*l,'Smalto')
        f.box(s*.13*l,0.,.265*l,.034*l,b*.2,.008*l,'Nero')
        for e in (-1,1):
            f.lump(s*.215*l,e*b*.43,.166*l,.03*l,.012*l,.012*l,'Arancio',n=7)
    if lampade:
        for i in range(8):
            for s in (-1,1):
                f.lump((i/7-.5)*.54*l,s*b*.54,.142*l,.0045*l,.0045*l,.0045*l,'Lampadina',n=4,bands=2)


def nave_dei_treni(f, l, band='Verde'):
    """The train ferry: high white sides, the bridge far forward and one broad funnel."""
    scafo(f,l,.17*l,'Smalto','Smalto',.62,True,'Smalto')
    for s in (-1,1):
        g = f.child(-.02*l,s*.0835*l,0.,90.+90.*s)
        g.box(0.,-.002*l,.05*l,.74*l,.012*l,.014*l,band)
        g.box(0.,-.002*l,.034*l,.74*l,.012*l,.006*l,'Rosso')
    for k,(a,b,z,w,h) in enumerate(((-.45,.36,.075,.166,.05),(-.44,.33,.12,.158,.034),(-.3,.3,.152,.15,.034),(.02,.27,.184,.142,.034))):
        x, n = (a+b)*.5*l, max(3,round((b-a)*l/.2))
        f.box(x,0.,(z+h*.5)*l,(b-a)*l,w*l,h*l,'Smalto')
        f.box(x,0.,(z+h)*l,(b-a+.012)*l,(w+.012)*l,.006*l,'Smalto')
        finestrini(f,(b-a)*l*.97,w*l,x,(z+h*.52)*l,n,.36*h*l)
    # The bridge projects over the upper promenade on both sides.
    f.box(.255*l,0.,.196*l,.05*l,.2*l,.026*l,'Smalto')
    f.box(.254*l,0.,.206*l,.055*l,.202*l,.014*l,'Blu notte')
    f.box(.254*l,0.,.215*l,.062*l,.214*l,.005*l,'Smalto')
    for i in range(-4,5):
        f.box(.282*l,.022*i*l,.206*l,.003*l,.003*l,.014*l,'Smalto')
    for s in (-1,1):
        f.box(-.065*l,s*.081*l,.149*l,.49*l,.012*l,.009*l,'Blu notte')
        for i in range(7):
            f.box((-.295+.078*i)*l,s*.079*l,.15*l,.006*l,.018*l,.016*l,'Smalto')
        for i in range(4):
            u = (-.24+.1*i)*l
            f.lump(u,s*.084*l,.17*l,.036*l,.014*l,.012*l,'Arancio',n=8)
            f.box(u,s*.084*l,.18*l,.044*l,.019*l,.004*l,'Smalto')
            for k in (-1,1):
                f.tube((u+k*.027*l,s*.076*l,.187*l),(u+k*.027*l,s*.092*l,.18*l),.002*l,'Grigio navale',n=4)
    f.prism([(-.24*l,.184*l),(-.12*l,.184*l),(-.14*l,.258*l),(-.25*l,.258*l)],-.045*l,.09*l,'Smalto')
    f.prism([(-.253*l,.225*l),(-.13*l,.225*l),(-.136*l,.246*l),(-.254*l,.246*l)],-.046*l,.092*l,band)
    f.prism([(-.251*l,.258*l),(-.139*l,.258*l),(-.142*l,.27*l),(-.256*l,.27*l)],-.046*l,.092*l,'Nero')
    f.tube((.2*l,0.,.21*l),(.18*l,0.,.32*l),.006*l,'Smalto',n=5)
    f.box(.186*l,0.,.285*l,.007*l,.085*l,.007*l,'Smalto')
    for i in (-1,1):
        f.lump(.087*l,i*.048*l,.227*l,.011*l,.011*l,.014*l,'Smalto',n=7)
        f.box(.187*l,i*.04*l,.29*l,.006*l,.008*l,.005*l,'Lampadina')
    f.lump(.18*l,0.,.32*l,.007*l,.007*l,.007*l,'Lampadina',n=5,bands=2)
    for i in range(12):
        f.lump((-.42+.066*i)*l,-.084*l,.127*l,.004*l,.004*l,.004*l,'Lampadina',n=4,bands=2)


def aliscafo(f, l):
    """A hydrofoil up on her foils, bow towards +x."""
    z0 = .1*l
    rows = []
    for u,b,lo,hi in ((-.5,.062,.0,.06),(-.4,.085,-.02,.066),(-.1,.092,-.032,.07),(.2,.088,-.03,.075),(.36,.062,-.012,.084),(.46,.028,.022,.094),(.53,.002,.07,.1)):
        rows.append([(u*l,-b*l*.55,z0+lo*l),(u*l,-b*l,z0+(lo*.4+hi*.6)*l),(u*l,-b*l,z0+hi*l),(u*l,b*l,z0+hi*l),(u*l,b*l,z0+(lo*.4+hi*.6)*l),(u*l,b*l*.55,z0+lo*l)])
    for a,c in zip(rows,rows[1:]):
        for i,tone in enumerate(('Blu','Smalto','Smalto','Smalto','Blu','Blu')):
            j = (i+1)%6
            f.face([a[i],c[i],c[j],a[j]][::1],tone)
    f.face(rows[0][::-1],'Smalto')
    f.prism([(-.4*l,z0+.066*l),(.26*l,z0+.07*l),(.16*l,z0+.118*l),(-.4*l,z0+.108*l)],-.075*l,.15*l,'Smalto')
    f.prism([(-.385*l,z0+.078*l),(.232*l,z0+.082*l),(.196*l,z0+.099*l),(-.385*l,z0+.096*l)],-.0765*l,.153*l,vetri[4])
    for i in range(9):
        f.box((-.36+.063*i)*l,0.,z0+.088*l,.01*l,.156*l,.024*l,'Smalto')
    f.prism([(.02*l,z0+.112*l),(.15*l,z0+.116*l),(.1*l,z0+.155*l),(.02*l,z0+.155*l)],-.055*l,.11*l,'Smalto')
    f.prism([(.045*l,z0+.128*l),(.138*l,z0+.128*l),(.116*l,z0+.146*l),(.045*l,z0+.146*l)],-.0562*l,.1124*l,'Cristallo')
    f.box(-.3*l,0.,z0+.118*l,.1*l,.1*l,.025*l,'Rosso')
    f.tube((.02*l,0.,z0+.15*l),(-.02*l,0.,z0+.24*l),.005*l,'Smalto',n=4)
    f.lump(-.02*l,0.,z0+.245*l,.008*l,.008*l,.009*l,'Lampadina',n=5,bands=2)
    for u in (-.34,.27):
        for s in (-1,1):
            f.beam((u*l,s*.05*l,z0),(u*l-.02*l,s*.13*l,-.01*l),.02*l,.012*l,'Zinco')
        f.box(u*l-.02*l,0.,.004*l,.03*l,.27*l,.008*l,'Zinco')


def feluca(f, l, paint):
    """The swordfish boat of the strait: a look-out on a tall lattice mast, the harpooner at the end of a long gangway."""
    scafo(f,l,.3*l,paint,'Smalto',1.1)
    f.box(-.12*l,0.,.18*l,.3*l,.2*l,.12*l,'Smalto')
    f.box(-.12*l,0.,.245*l,.34*l,.24*l,.02*l,paint)
    h, reach = 2.15*l, 2.05*l
    legs = [(.05*l+.07*l*cos(a),.07*l*sin(a)) for a in (.5,2.6,4.7)]
    top = [(.05*l+.022*l*cos(a),.022*l*sin(a)) for a in (.5,2.6,4.7)]
    def at(i, t):
        return tuple(p+(q-p)*t for p,q in zip(legs[i],top[i]))+(.12*l+(h-.12*l)*t,)
    for i in range(3):
        f.tube(at(i,0.),at(i,1.),.011*l,'Smalto',n=4)
    for k in range(16):
        a, b = k/16., (k+1)/16.
        for i in range(3):
            f.tube(at(i,a),at((i+1)%3,b),.006*l,'Smalto',n=3)
    f.tube((.05*l,0.,h),(.05*l,0.,h+.09*l),.06*l,'Arancio',.066*l,n=8)
    f.lump(.05*l,0.,h+.17*l,.03*l,.03*l,.05*l,'Blu notte',n=5)
    foot = .17*l
    def bridge(i, t):
        w = .055*l*(1.-.6*t)
        return (.42*l+(reach-.42*l)*t,(-w,w,0.)[i],foot+(.0,.0,-.07*l*(1.-.7*t))[i]+.1*l*t)
    for i in range(3):
        f.tube(bridge(i,0.),bridge(i,1.),.009*l,'Smalto',n=4)
    for k in range(12):
        a, b = k/12., (k+1)/12.
        for i,j in ((0,1),(1,2),(2,0)):
            f.tube(bridge(i,a),bridge(j,b),.005*l,'Smalto',n=3)
    f.lump(reach,0.,foot+.2*l,.03*l,.03*l,.075*l,'Rosso',n=5)
    for t in (.45,1.):
        f.tube((.05*l,0.,h*.98),bridge(0,t),.004*l,'Zinco',n=3)
    for s in (-1,1):
        f.tube((.05*l,0.,h*.98),(-.48*l,s*.08*l,.14*l),.004*l,'Zinco',n=3)


def blocco(f, x0, x1, w0, w1, z0, z1, mat, talud=.0, top=None):
    """A deckhouse with sloping sides: w0 wide at the foot and w1 at the top, its ends leaning in by talud."""
    low = [(x0,-w0*.5,z0),(x1,-w0*.5,z0),(x1,w0*.5,z0),(x0,w0*.5,z0)]
    up = [(x0+talud,-w1*.5,z1),(x1-talud,-w1*.5,z1),(x1-talud,w1*.5,z1),(x0+talud,w1*.5,z1)]
    for i in range(4):
        j = (i+1)%4
        f.face([low[i],low[j],up[j],up[i]],mat)
    f.face(up,top or mat)


def fregata(f, l, numero=True):
    """A grey frigate of the navy, bow towards +x."""
    b, h, g = .13*l, .054*l, 'Grigio navale'
    last = None
    for u,k,t in ((-.5,.8,.92),(-.42,.94,.92),(-.2,1.,.93),(.08,1.,.96),(.26,.78,1.02),(.38,.48,1.1),(.46,.2,1.18),(.515,.01,1.25)):
        rails = [(k*q*b*.5,z*h*t) for q,z in ((.8 if u < .3 else .5,-.3),(.86 if u < .3 else .62,.05),(1.,1.))]
        flanks = [[((u-.05*max(0.,u-.2)*(1.-max(0.,z)/h)*3.)*l,s*w,z) for w,z in rails] for s in (-1,1)]
        if last:
            for m,side in enumerate(flanks):
                for j,tone in enumerate(('Nero',g)):
                    quad = [last[m][j],side[j],side[j+1],last[m][j+1]]
                    f.face(quad[::-1] if m else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],'Grigio ponte')
        else:
            f.face(flanks[0]+flanks[1][::-1],g)
        last = flanks
    tornio(f.child(.33*l,0.,h*1.05),[(0.,.02*l),(.02*l,.018*l),(.026*l,.008*l)],g,8)
    f.tube((.34*l,0.,h*1.05+.014*l),(.405*l,0.,h*1.05+.024*l),.0035*l,'Grigio ponte',n=5)
    f.box(.265*l,0.,h+.006*l,.07*l,.06*l,.014*l,'Grigio ponte')
    blocco(f,-.02*l,.225*l,b*.98,b*.86,h*.98,h+.04*l,g,.006*l,'Grigio ponte')
    blocco(f,.075*l,.215*l,b*.84,b*.72,h+.04*l,h+.07*l,g,.008*l,'Grigio ponte')
    finestrini(f,.115*l,b*.79,.145*l,h+.057*l,6,.011*l,(4,3,5))
    k = f.child(.21*l,0.,0.,90.)
    for i in range(5):
        pannello(k,(i-2.)*.017*l,-.004,h+.057*l,.013*l,.011*l,vetri[(5,4,3)[i%3]])
    # A tall faceted mast with a round radar on top, a second lattice mast and two funnels.
    blocco(f,.09*l,.165*l,b*.5,b*.24,h+.07*l,h+.15*l,g,.02*l)
    tornio(f.child(.128*l,0.,h+.15*l),[(0.,.014*l),(.012*l,.02*l),(.034*l,.02*l),(.046*l,.01*l)],'Zinco',10)
    f.tube((.128*l,0.,h+.19*l),(.128*l,0.,h+.235*l),.004*l,g,n=4)
    f.lump(.128*l,0.,h+.24*l,.005*l,.005*l,.006*l,'Rossa di via',n=5,bands=2)
    f.box(.128*l,0.,h+.13*l,.008*l,.09*l,.005*l,g)
    for x in (.02,-.12):
        blocco(f,(x-.035)*l,(x+.035)*l,b*.54,b*.3,h+.03*l,h+.092*l,g,.01*l,'Nero')
    blocco(f,-.26*l,-.02*l,b*.94,b*.84,h*.96,h+.028*l,g,.0,'Grigio ponte')
    blocco(f,-.32*l,-.17*l,b*.92,b*.8,h*.96,h+.056*l,g,.004*l,'Grigio ponte')
    f.tube((-.06*l,0.,h+.028*l),(-.06*l,0.,h+.15*l),.006*l,g,.003*l,n=5)
    f.box(-.06*l,0.,h+.115*l,.006*l,.06*l,.005*l,g)
    tornio(f.child(-.21*l,0.,h+.056*l),[(0.,.013*l),(.012*l,.012*l),(.018*l,.004*l)],g,8)
    pannello(f.child(-.32*l,0.,0.,-90.),0.,-.004,h+.024*l,b*.5,.042*l,'Grigio ponte')
    for s in (-1,1):
        scafo(f.child(-.05*l,s*b*.42,h+.03*l),.05*l,.018*l,'Arancio','Nero',.9)
        for i in range(12):
            f.box((-.49+.09*i)*l,s*b*.49*(1. if i < 8 else .72),h+.007*l,.0016*l,.0016*l,.014*l,g)
    ring = [(-.415*l+.036*l*cos(2*pi*i/20),.036*l*sin(2*pi*i/20)) for i in range(20)]
    for (a,c),(p,q) in zip(ring,ring[1:]+ring[:1]):
        f.beam((a,c,h*.93+.004),(p,q,h*.93+.004),.0036*l,.003,'Smalto')
    if numero:
        # The pennant number on the bow.
        for s in (-1,1):
            g2 = f.child(.36*l,s*b*.3,0.,90.+90.*s-7.*s)
            for i,c in enumerate('594'[::1]):
                for p,q,w,t in {'5':((0,1,1,0),(-.5,.5,0,1),(0,0,1,0),(.5,-.5,0,1),(0,-1,1,0)),'9':((0,1,1,0),(-.5,.5,0,1),(0,0,1,0),(.5,.5,0,1),(.5,-.5,0,1),(0,-1,1,0)),'4':((-.5,.5,0,1),(0,0,1,0),(.5,.5,0,1),(.5,-.5,0,1))}[c]:
                    pannello(g2,((i-1)*1.6+p)*.011*l,-.02*l,h*.62+q*.012*l,(.012 if w else .0035)*l,(.0035 if w else .0135)*l,'Smalto')


def rimorchiatore(f, l, tono):
    """A harbour tug with a tall wheelhouse and tyres along her sides."""
    scafo(f,l,.38*l,tono,'Smalto',1.7,True)
    f.box(.02*l,0.,.27*l,.42*l,.25*l,.16*l,'Smalto')
    f.box(.06*l,0.,.41*l,.24*l,.22*l,.14*l,'Smalto')
    f.box(.06*l,0.,.43*l,.25*l,.23*l,.07*l,'Cristallo')
    f.box(.06*l,0.,.49*l,.28*l,.26*l,.02*l,tono)
    for s in (-1,1):
        f.tube((-.14*l,s*.07*l,.34*l),(-.15*l,s*.07*l,.52*l),.035*l,tono,n=8)
        f.tube((-.15*l,s*.07*l,.52*l),(-.152*l,s*.07*l,.56*l),.036*l,'Nero',n=8)
        for i in range(6):
            f.lump((-.34+.12*i)*l,s*.2*l*(1. if i < 5 else .8),.15*l,.035*l,.014*l,.035*l,'Gomma',n=7)
    f.tube((.0,0.,.5*l),(-.02*l,0.,.82*l),.012*l,'Smalto',n=4)
    f.lump(-.02*l,0.,.83*l,.014*l,.014*l,.016*l,'Lampadina',n=5,bands=2)
    f.box(-.32*l,0.,.2*l,.07*l,.1*l,.08*l,'Giallo')


def darsena(rng):
    """The yacht harbour below Neptune: floating piers with boats on both sides."""
    f, b = Frame('Marina del Nettuno'), Frame('Marina del Nettuno • barche')
    k = 0
    for x0 in (-13.4,-10.7,-8.1):
        i = min(range(len(porto)),key=lambda j: abs(porto[j][0]-x0))
        p = porto[i]
        g = f.child(p[0],p[1],0.,degrees(p[2]))
        long = 3.5
        g.box(0.,long*.5,mare+.12,.34,long,.1,'Legno')
        g.beam((0.,.05,-.02),(0.,.7,mare+.17),.3,.05,'Legno')
        for j in range(5):
            g.tube((-.2,.5+.72*j,mare-.2),(-.2,.5+.72*j,mare+.42),.03,'Smalto',n=6)
            for s in (-1,1):
                k += 1
                h = b.child(*mondo(g,s*.86,.66+.66*j),mare+.02,degrees(p[2])+(180. if s < 0 else 0.)+rng.uniform(-3.,3.))
                l = rng.uniform(1.02,1.3)
                if rng.random() < .62:
                    barca_a_vela(h,l,('Blu','Blu notte','Rosso','Verde')[k%4],1.,False)
                else:
                    motoscafo(h,l*.94,('Blu','Rosso')[k%2])


def ancora_navi(rng):
    """Everything afloat. Heading, length and strength of the wake are shared with the sea."""
    for i,(kind,x,d,yaw,l,_) in enumerate(rotte):
        z = mare+.02
        f = Frame('Navi • %s %d'%(kind,i) if l > 3. else 'Barche dello Stretto',x,d,z,yaw)
        if kind == 'caronte':
            caronte(f,l,('Blu','Blu notte','Blu','Verde')[i%4])
        elif kind == 'treni':
            nave_dei_treni(f,l)
        elif kind == 'aliscafo':
            aliscafo(f,l)
        elif kind == 'feluca':
            feluca(f,l,'Blu' if i%2 else 'Verde')
        elif kind == 'vela':
            barca_a_vela(f,l,('Blu','Rosso','Blu notte','Turchese')[i%4],1. if i%2 else -1.)
        elif kind == 'rimorchiatore':
            rimorchiatore(f,l,('Rosso','Verde scuro')[i%2])
        elif kind == 'gozzo':
            gozzo(f,l,('Blu','Turchese','Verde','Rosso')[i%4],rng)
        else:
            motoscafo(f,l,('Blu','Rosso')[i%2])


# kind, x, d, heading, length, wake
rotte = [('caronte',-6.9,6.4,205.,4.9,1.),('rimorchiatore',4.5,-9.7,28.,1.3,.7),('rimorchiatore',11.4,-8.9,170.,1.3,.4),('treni',6.1,-4.3,166.,6.3,.8),('caronte',3.4,16.4,28.,4.,1.),('caronte',-1.6,24.4,206.,2.7,1.),
         ('aliscafo',-7.6,-9.4,-12.,3.1,1.1),('feluca',-8.2,14.6,196.,1.25,.3),('feluca',9.6,19.6,14.,1.05,.3),
         ('vela',-12.6,-4.4,24.,1.5,.4),('vela',-5.6,20.2,28.,1.05,.4),('vela',13.6,14.6,24.,1.1,.4),('vela',-14.6,9.4,200.,1.1,.4),('vela',8.4,15.2,24.,1.1,.4),('vela',-9.4,-1.6,30.,1.35,.5),
         ('gozzo',-3.6,-13.4,150.,.9,.2),('gozzo',1.4,-12.,20.,.85,.2),('gozzo',-.4,-15.6,200.,.8,.2),('motoscafo',10.4,-.6,118.,.95,.9),('motoscafo',-17.6,-1.6,40.,1.05,.9)]


def ormeggi(rng):
    """The frigate at the quay of the naval base, tugs, and yachts along the city side."""
    x, d, a = sulla_falce(.478,mezza(int(.478*lunga))+.62)
    f = Frame('Marina militare • Fregata',x,d,mare+.02,a+180.)
    fregata(f,7.)
    tricolour('Fregata • Bandiera',*mondo(f,-3.4,0.),mare+.95,.42,('3a8560','fcf9f1','c63b30'),.3,vertical=True)
    x, d, a = sulla_falce(.285,mezza(int(.285*lunga))+.42)
    g = Frame('Marina militare • Corvetta',x,d,mare+.02,a+180.)
    fregata(g,3.6,False)


# --- People, traffic and street furniture ------------------------------------------------------

def lampione(f, h=1., globi=2, luce=True, watt=4.):
    tornio(f,[(0.,.085*h),(.05*h,.085*h),(.08*h,.05*h),(.24*h,.022*h),(.8*h,.016*h)],'Ghisa',6)
    spread = .15*h if globi == 2 else 0.
    for s in ((-1,1) if globi == 2 else (0,)):
        if s:
            f.line([(0.,0.,.7*h),(s*.1*h,0.,.72*h),(s*spread,0.,.82*h)],.012*h,'Ghisa',n=4)
        f.tube((s*spread,0.,.8*h),(s*spread,0.,.85*h),.02*h,'Ghisa',.045*h,n=6)
        f.lump(s*spread,0.,.92*h,.066*h,.066*h,.075*h,'Lampada',n=7)
    if luce:
        f.light('Lampione',(0.,-.02,.8*h),watt*h*h,.12*h,'ffc27c')


def persona(f, rng, h=.33):
    h *= rng.uniform(.88,1.1)
    panni = rng.choice(('Smalto','Smalto','Blu','Rosso','Giallo','Celeste','Verde','Rosa','Lavanda','Blu notte','Arancio','Turchese'))
    legs, skin = rng.choice(('Blu notte','Blu notte','Calce','Porta','Zinco')), rng.choice(('Pelle','Pelle','Pelle','Pelle scura'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,panni,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Capelli','Capelli','Legno','Ghiaia','Smalto')),.045*h,n=6)


def gente(name, spots, rng, h=.33):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.19
            persona(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


vernici = ('Smalto','Smalto','Smalto','Zinco','Rosso','Blu','Blu notte','Grigio ponte','Giallo','Celeste')


def auto(f, l, paint, furgone=False):
    """A small car or van, nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,paint)
    top = .42*k if furgone else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if furgone else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],paint if furgone and i != 1 else 'Cristallo')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,paint)
    if k < .4:
        return
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Gomma',n=7)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Lampadina')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Rossa di via')


def camion(f, cabina, telo):
    """An articulated lorry on its way to the ferry, nose towards +x."""
    f.box(-.24,0.,.34,1.2,.37,.42,telo)
    f.box(-.2,0.,.11,1.1,.24,.05,'Ghisa')
    f.box(.53,0.,.24,.27,.35,.33,cabina)
    f.box(.64,0.,.31,.07,.31,.11,'Cristallo')
    for u in (-.66,-.47,.22,.56):
        for s in (-1,1):
            f.tube((u,s*.13,.085),(u,s*.19,.085),.085,'Gomma',n=7)


def bancarella(f, tela, rng):
    """A market stall, its counter towards local -d."""
    for i in (-1,1):
        for j in (-1,1):
            f.tube((i*.44,j*.27,0.),(i*.44,j*.27,.56+.06*j),.013,'Legno',n=4)
    n = 7
    for k in range(n):
        a, b = 1.04*(k/n-.5), 1.04*((k+1)/n-.5)
        tint = 'Smalto' if k%2 else tela
        f.face([(a,-.42,.45),(b,-.42,.45),(b,.31,.64),(a,.31,.64)],tint)
        f.face([(a,-.42,.37),(b,-.42,.37),(b,-.42,.45),(a,-.42,.45)],tint)
    f.box(0.,-.1,.17,.88,.4,.05,'Legno')
    f.box(0.,-.29,.1,.86,.02,.13,'Smalto')
    for k in range(4):
        for j in range(2):
            f.box((k-1.5)*.21,-.2+.19*j,.215,.18,.16,.05,rng.choice(('Arancio','Giallo','Rosso','Verde','Arancio','Rosa')))


def tram(f, l=1.5, n=4):
    """Line 28: low cars in white and green, coupled in a row along +x."""
    for i in range(n):
        g = f.child((i-(n-1)*.5)*l*.98)
        g.box(0.,0.,.2,l*.93,.36,.3,'Smalto')
        g.box(0.,0.,.27,l*.935,.366,.15,vetri[4 if i%2 else 3])
        g.box(0.,0.,.11,l*.94,.37,.07,'Verde')
        g.box(0.,0.,.38,l*.9,.3,.05,'Zinco')
        for k in range(4):
            g.box((k/3-.5)*l*.86,0.,.27,.05,.372,.16,'Smalto')
        if i:
            g.box(-l*.49,0.,.22,.08,.3,.26,'Nero')
    f.line([(-.1,0.,.4),(.1,0.,.5),(-.02,0.,.62)],.01,'Ghisa',n=3)


def ombrellone(f, r, tela, h=.5, tavolo=True):
    f.tube((0.,0.,0.),(0.,0.,h+.12),.012,'Legno',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a),r*sin(a),h),(r*cos(b),r*sin(b),h),(0.,0.,h+.13)],tela if i%2 or tela in ('Smalto','Stucco') else 'Smalto')
    if tavolo:
        f.tube((0.,0.,.14),(0.,0.,.16),.12,'Inox',n=8)
        for i in range(3):
            a = 2.1*i+.4
            x, d = .21*cos(a), .21*sin(a)
            f.box(x,d,.075,.08,.08,.02,'Legno')
            f.box(x*1.2,d*1.2,.14,.06+.02*abs(sin(a)),.06+.02*abs(cos(a)),.13,'Legno')


def panchina(f, w=.6):
    f.box(0.,0.,.12,w,.2,.05,'Marmo')
    for s in (-1,1):
        f.box(s*w*.36,0.,.05,.09,.17,.1,'Pietra')


# --- Planting --------------------------------------------------------------------------------

def palma(f, h, rng, vicino=True):
    """Feathered fronds close by, plain folded ones farther off."""
    lean = rng.uniform(-.05,.05)*h
    r = .042*h**.6
    f.tube((0.,0.,-.02),(lean*.4,0.,h*.5),r*1.15,'Corteccia',r*.9,n=7 if vicino else 5)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.9,'Corteccia',r*.85,n=7 if vicino else 5)
    crown = f.child(lean,0.,h,name='Crown clusters • palme'+('' if vicino else ' del porto'))
    first = len(crown.parts.faces)
    crown.lump(0.,0.,0.,r*1.6,r*1.6,r*1.8,'Palma 1',rng,n=6)
    count = 20 if vicino else 12
    for i in range(count):
        a, y = 2.39996*i, i/(count-1.)
        length = .62*h**.55*rng.uniform(.86,1.12)*(1.-.22*y)
        mat = 'Palma %d'%min(6,int(1.2+3.4*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),length*((.5+.75*y)*t-(1.15-.55*y)*t*t)
        steps = 6 if vicino else 4
        spine = [at(j/steps) for j in range(steps+1)]
        for j in range(steps):
            p, q = spine[j], spine[j+1]
            u, v = [(.07 if vicino else .15)*length*sin(pi*(.08+.9*k/steps)) for k in (j,j+1)]
            for s in (-1,1):
                edge = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                crown.face([p,q,edge[1],edge[0]][::s],mat)
                if vicino and j:
                    leaf(crown,p,length*(.3-.022*j),length*.045,a+s*(1.15-.07*j),-length*(.1+.02*j),mat)
    crown.finish_crown(first)


def albero(f, name, family, h, r, rng, count=7, flat=.62, trunk=True):
    """Broadleaf, olive or pine crown made of sprays around a short trunk."""
    if trunk:
        f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Corteccia',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.5,.68)
        crown.spray(q*cos(a),q*sin(a),h*.76+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*(flat+.08),
                    '%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


def pino(f, h, rng, name='Pinus pinea', count=7):
    """An umbrella pine: a bare trunk that forks below a wide flat crown."""
    r = .45*h
    for s in (-1,1):
        f.tube((.02*h,0.,.5*h),(.02*h+s*.2*h,.08*s*h,.76*h),.022*h**.7,'Corteccia',.012*h**.7,n=5)
    albero(f,name,'Pino',h,r,rng,count,.34)


def cipresso(f, h, rng):
    f.tube((0.,0.,-.02),(0.,0.,.2*h),.03*h**.7,'Corteccia',n=5)
    crown = f.child(name='Crown clusters • cipressi')
    first = len(crown.parts.faces)
    for i in range(5):
        t = (i+.4)/5
        r = .115*h*(1.12-.86*t)
        crown.spray(0.,0.,h*(.12+.84*t),r,r,.15*h,'Cipresso %d'%(1+i//2),rng,n=6)
    crown.finish_crown(first)


def cespuglio(f, r, rng, fiore=None):
    """A clipped or flowering bush."""
    g = f.child(name='Terrace flowers • giardini')
    famiglia, tone = rng.choice((('Ficus',3),('Ficus',4),('Pino',4),('Olivo',2)))
    g.spray(0.,0.,r*.55,r,r,r*.75,'%s %d'%(famiglia,tone),rng,n=5,shades=['%s %d'%(famiglia,i) for i in range(7)])
    if fiore is not None:
        for i in range(6):
            a = 2.4*i+rng.random()
            g.lump(r*.72*cos(a),r*.72*sin(a),r*rng.uniform(.8,1.5),r*.26,r*.26,r*.24,'Fiore %d'%fiore,rng,n=5,bands=2)


def agave(f, r, rng, fiorita=False):
    """A rosette of stiff grey leaves, some with a tall flowering stem."""
    g = f.child(name='Terrace flowers • agavi')
    for i in range(13):
        a, y = 2.39996*i, i/12.
        u, v = cos(a), sin(a)
        l, z, w = r*(1.-.35*y), r*(.25+1.05*y), .13*r
        tone = 'Olivo %d'%rng.randint(1,4)
        g.face([(-w*v,w*u,.02),(w*v,-w*u,.02),(l*u,l*v,z)],tone)
        g.face([(l*u,l*v,z),(w*v,-w*u,.02),(-w*v,w*u,.02)],tone)
    if fiorita:
        g.tube((0.,0.,0.),(0.,0.,3.4*r),.045*r,'Olivo 1',.03*r,n=5)
        for i in range(7):
            a, z = 2.4*i, r*(2.1+.2*i)
            k = r*(.62-.06*i)
            g.tube((0.,0.,z),(k*cos(a),k*sin(a),z+.14*r),.02*r,'Olivo 1',n=3)
            g.lump(k*cos(a),k*sin(a),z+.2*r,.17*r,.17*r,.08*r,'Olivo 5',rng,n=5,bands=2)


def fico_dindia(f, r, rng):
    """A prickly pear: flat pads that grow out of each other, with red fruit along their edges."""
    g = f.child(name='Terrace flowers • fichi d India')
    def pala(x, d, z, a, tilt, s, depth):
        c, q = cos(a), sin(a)
        n = 7
        up = (sin(tilt)*c,sin(tilt)*q,cos(tilt))
        ring = []
        for i in range(n):
            t = 2*pi*i/n
            u, w = .62*s*sin(t), s*(1.-cos(t))*.92
            ring.append((x-u*q+w*up[0],d+u*c+w*up[1],z+w*up[2]))
        o = (.09*s*cos(tilt)*c,.09*s*cos(tilt)*q,-.09*s*sin(tilt))
        front = [tuple(p+e for p,e in zip(v,o)) for v in ring]
        back = [tuple(p-e for p,e in zip(v,o)) for v in ring]
        tone = 'Olivo %d'%rng.choice((0,1)) if depth else 'Olivo 0'
        g.shape(front+back,[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],rng.choice(('Ficus 4','Ficus 5',tone)))
        for i in range(2,n-1):
            if depth == 0 and rng.random() < .55:
                g.lump(*ring[i],.12*s,.12*s,.17*s,rng.choice(('Rosso','Arancio','Fiore 0')),n=5,bands=3)
        if depth:
            for k in rng.sample((2,3,4,5),2):
                pala(*ring[k],a+rng.uniform(-.7,.7),tilt+rng.uniform(-.5,.5),s*rng.uniform(.72,.9),depth-1)
    for i in range(3):
        a = 2.09*i+rng.uniform(-.4,.4)
        pala(.3*r*cos(a),.3*r*sin(a),-.02,a,rng.uniform(.1,.5),r*.4,2)


# --- Houses ----------------------------------------------------------------------------------

def finestra(g, u, z, w, h, rng, cornice, persiana, fine=True, frontone=False):
    """A tall window in a moulded frame with louvred shutters."""
    if not fine:
        pannello(g,u,-.011,z+h*.5,w+.07,h+.07,cornice)
        pannello(g,u,-.016,z+h*.5,w*.88,h*.92,vetro(rng))
        return
    g.box(u,-.008,z+h*.5,w+.11,.036,h+.11,cornice)
    pannello(g,u,-.029,z+h*.5,w,h,'Smalto')
    lastra, come = vetro(rng), rng.random()
    if come < .3:
        # Closed shutters with a line of light between them.
        for s in (-1,1):
            pannello(g,u+s*w*.245,-.033,z+h*.5,w*.44,h*.94,persiana)
    else:
        for s in (-1,1):
            pannello(g,u+s*w*.235,-.032,z+h*.5,w*.4,h*.94,lastra)
            if come < .72:
                g.box(u+s*w*.74,-.036,z+h*.5,w*.42,.022,h*.98,persiana)
    g.box(u,-.03,z+h+.075,w+.17,.07,.04,cornice)
    if frontone:
        g.prism([(u-w*.5-.09,z+h+.095),(u+w*.5+.09,z+h+.095),(u,z+h+.17)],-.055,.05,cornice)


def balcone(g, u, z, w, rng, fiori=True, fondo=.2, pietra=False):
    g.box(u,-fondo*.5-.01,z-.025,w,fondo+.04,.05,'Marmo')
    for s in (-1,1):
        g.box(u+s*w*.36,-fondo*.32,z-.08,.045,fondo*.6,.07,'Stucco')
    if pietra:
        g.box(u,-fondo,z+.215,w,.05,.03,'Stucco')
        n = max(4,round(w/.085))
        for i in range(n+1):
            g.box(u+w*(i/n-.5)*.96,-fondo,z+.1,.034,.034,.2,'Stucco')
    else:
        g.box(u,-fondo,z+.23,w,.018,.018,'Ghisa')
        n = max(4,round(w/.08))
        for i in range(n+1):
            pannello(g,u+w*(i/n-.5),-fondo,z+.115,.012,.23,'Ghisa')
        for s in (-1,1):
            g.box(u+s*w*.5,-fondo*.5,z+.23,.016,fondo,.016,'Ghisa')
            g.box(u+s*w*.5,-fondo,z+.12,.02,.02,.25,'Ghisa')
    if fiori:
        h = g.child(name='Terrace flowers • balconi')
        for i in range(rng.randint(2,4)):
            h.lump(u+w*rng.uniform(-.4,.4),-fondo-.01,z+.19,.06,.05,.06,rng.choice(('Ficus 4','Fiore 0','Fiore 1','Ficus 3','Fiore 3')),rng,n=5,bands=2)


def tenda(g, u, z, w, tono, fondo=.3):
    n = max(3,round(w/.09))
    for i in range(n):
        a, b = u+w*(i/n-.5), u+w*((i+1)/n-.5)
        g.face([(a,-fondo,z-.15),(b,-fondo,z-.15),(b,-.02,z),(a,-.02,z)],tono if i%2 else 'Smalto')
        g.face([(a,-fondo,z-.21),(b,-fondo,z-.21),(b,-fondo,z-.15),(a,-fondo,z-.15)],tono if i%2 else 'Smalto')


def facciata(f, a, b, gronda, rng, stile, vicino, nobile=False):
    """Doors, windows, balconies and string courses on the part of a wall that the camera sees."""
    mira = di_fronte(a,b)
    if mira < .12:
        return
    g, w = muro(f,a,b)
    if w < .55:
        return
    ox, od = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    ux, ud = (b[0]-a[0])/w, (b[1]-a[1])/w
    pie = terreno(ox+ud*.25,od-ux*.25)
    piani = max(1,round((gronda-pie-.05)/.62))
    passo, fine = (gronda-pie-.08)/piani, vicino and mira > .27
    assi = max(1,int(w/(.58 if mira > .27 else .85)))
    cornice, persiana, zoccolo = stile
    def libero(u, z):
        x, d = ox+ux*u+ud*.14, od+ud*u-ux*.14
        return altezza(x,d) < z and visto(x,d,z+.3)
    mezzo = assi//2 if assi%2 else -1
    for j in range(piani):
        z = pie+passo*j
        for i in range(assi):
            u = w*((i+.5)/assi-.5)
            if not libero(u,z+.3):
                continue
            if not j:
                k = rng.random()
                if k < .4 or nobile:
                    arco(g.child(u,0.,z),.32,.34,.13,.045,cornice,rng.choice(('Porta',persiana,vetri[4],vetri[3],vetri[5])),n=6)
                else:
                    g.box(u,-.006,z+.27,.4,.034,.56,cornice)
                    pannello(g,u,-.034,z+.25,.31,.48,rng.choice(('Porta',vetri[4],vetri[5],vetri[3],vetri[5])))
                    if fine and k > .78:
                        tenda(g,u,z+.58,.48,rng.choice(('Verde','Rosso','Blu','Arancio')))
            elif fine and ((nobile and j == 1) or i == mezzo or rng.random() < .26):
                finestra(g,u,z+.05,.21,.42,rng,cornice,persiana,True,nobile and j == 1)
                balcone(g,u,z+.03,min(.5,w/assi*.88),rng,rng.random() < .4,pietra=nobile)
            else:
                finestra(g,u,z+.16,.2,.31,rng,cornice,persiana,fine)
        if fine and j:
            g.box(0.,-.012,z-.015,w,.035,.035,cornice)
    if fine:
        # The plinth, corner stones and a heavy cornice on dentils.
        g.box(0.,-.012,pie+.05,w,.03,.12,zoccolo)
        for s in (-1,1):
            for i in range(int((gronda-pie-.2)/.2)):
                if libero(s*(w*.5-.06),pie+.1+.2*i):
                    g.box(s*(w*.5-(.06 if i%2 else .045)),-.012,pie+.2+.2*i,.12 if i%2 else .09,.03,.13,cornice)
        g.box(0.,-.045,gronda-.03,w,.13,.06,cornice)
        g.box(0.,-.038,gronda-.09,w,.08,.05,cornice)
        for i in range(int(w/.13)):
            g.box(w*((i+.5)/int(w/.13)-.5),-.055,gronda-.09,.045,.07,.045,cornice)


def bucato(f, w, rng):
    """Washing between two poles."""
    for s in (-1,1):
        f.tube((s*w*.5,0.,0.),(s*w*.5,0.,.42),.011,'Ghisa',n=4)
    f.line([(-w*.5,0.,.41),(0.,0.,.37),(w*.5,0.,.41)],.005,'Ghisa',n=3)
    n = max(3,int(w/.17))
    for i in range(n):
        if rng.random() < .12:
            continue
        x, k = w*((i+.5)/n-.5), w/n*.42
        z, h = .375+.09*abs(x)/w, rng.uniform(.13,.27)
        f.face([(x-k,0.,z),(x-k,-.02,z-h),(x+k,.015,z-h),(x+k,0.,z)],
               rng.choice(('Smalto','Smalto','Smalto','Rosso','Celeste','Giallo','Rosa','Turchese','Blu','Lavanda')))


def pergolato(f, w, l, rng, fiore):
    for x in (-w*.5,w*.5):
        for d in (-l*.5,l*.5):
            f.box(x,d,.24,.035,.035,.48,'Legno')
        f.box(x,0.,.49,.04,l+.08,.04,'Legno')
    n = round(l/.09)
    for i in range(n):
        f.box(0.,l*((i+.5)/n-.5),.52,w+.1,.045,.018,'Ghiaia')
    f.box(0.,0.,.17,.32,.22,.025,'Legno')
    if fiore:
        g = f.child(name='Bougainvillea • terrazze')
        tone = [f'Fiore {i}' for i in range(4)]
        for i in range(4):
            g.spray(-w*.5+rng.uniform(-.02,.16),l*rng.uniform(-.5,.5),rng.uniform(.3,.6),.17,.17,.15,tone[rng.randint(0,2)],rng,n=5,shades=tone)


def vaso(f, r, rng):
    f.tube((0.,0.,0.),(0.,0.,1.8*r),.8*r,'Vaso',r,n=7)
    f.child(name='Terrace flowers • vasi').lump(0.,0.,2.9*r,1.4*r,1.4*r,1.5*r,rng.choice(('Ficus 2','Ficus 3','Olivo 3','Fiore 0','Fiore 2','Ficus 4')),rng,n=6,bands=3)


def lucernario(f, w, l):
    """A glazed light over a stair well."""
    f.box(0.,0.,.07,w,l,.14,'Calce')
    r = min(w,l)*.46
    for a,b,c in (((-w*.5,-l*.5),(w*.5,-l*.5),0),((w*.5,-l*.5),(w*.5,l*.5),1),((w*.5,l*.5),(-w*.5,l*.5),2),((-w*.5,l*.5),(-w*.5,-l*.5),3)):
        p, q = [(x*(1.-2.*r/w*.98),d*(1.-2.*r/l*.98)) for x,d in (a,b)]
        f.face([(*a,.14),(*b,.14),(*q,.14+r*.7),(*p,.14+r*.7)],vetri[2] if c%2 else vetri[0])
        f.tube((*a,.145),(*p,.145+r*.7),.012,'Smalto',n=4)


def cisterna(g, rng):
    tone = rng.choice(('Smalto','Smalto','Celeste','Zinco'))
    if rng.random() < .6:
        g.tube((0.,0.,.05),(0.,0.,.27),.1,tone,n=8)
        g.box(0.,0.,.025,.2,.2,.05,'Pietra')
    else:
        g.tube((-.14,0.,.15),(.14,0.,.15),.09,tone,n=8)
        g.box(0.,0.,.04,.16,.12,.08,'Pietra')


def antenna(g):
    g.tube((0.,0.,0.),(0.,0.,.62),.008,'Zinco',n=3)
    for k,w in ((.6,.12),(.55,.17),(.5,.22)):
        g.box(0.,0.,k,w,.008,.008,'Zinco')


def parabola(g):
    g.tube((0.,0.,0.),(0.,0.,.13),.009,'Zinco',n=3)
    g.tube((0.,0.,.15),(.035,-.05,.18),.09,'Smalto',.085,n=8)


def pannelli_solari(g):
    for s in (-1,1):
        g.face([(s*.17-.15,-.12,.05),(s*.17+.15,-.12,.05),(s*.17+.15,.12,.2),(s*.17-.15,.12,.2)],'Blu notte')
        g.box(s*.17,.12,.1,.28,.02,.18,'Zinco')


def comignolo(g, rng):
    g.box(0.,0.,.16,.15,.15,.32,rng.choice(('Calce','Calce','Cotto')))
    g.box(0.,0.,.34,.21,.21,.04,'Vaso')


def vita(f, sala, z, rng, vicino):
    """What stands on the flat roofs: washing, tanks, aerials, awnings, chairs and pots."""
    sala = restringi(sala,.2)
    if len(sala) < 3 or area(sala) < .25:
        return
    xs, ds = [p[0] for p in sala], [p[1] for p in sala]
    preso = []
    def posto(r):
        for _ in range(16):
            x, d = rng.uniform(min(xs),max(xs)), rng.uniform(min(ds),max(ds))
            if dentro(sala,x,d) and altezza(x,d) < z+.4 and all(hypot(x-a,d-b) > r+q for a,b,q in preso):
                preso.append((x,d,r))
                return f.child(x,d,z,rng.uniform(-24.,24.))
    size = area(sala)
    for chance,r,draw in (
            (.36*(size > .9),.5,lambda g: bucato(g,rng.uniform(.8,1.2),rng)),
            (.28*(size > 1.3 and vicino),.5,lambda g: pergolato(g,.8,.66,rng,rng.random() < .55)),
            (.26*(size > 1.2),.3,lambda g: lucernario(g,.5,.4)),
            (.2*vicino,.34,lambda g: ombrellone(g,.34,rng.choice(('Smalto','Rosso','Turchese','Giallo','Verde')))),
            (.4,.17,lambda g: cisterna(g,rng)),
            (.4,.1,lambda g: antenna(g)),
            (.36,.12,lambda g: parabola(g)),
            (.26,.36,lambda g: pannelli_solari(g)),
            (.4,.13,lambda g: comignolo(g,rng))):
        if rng.random() < chance:
            g = posto(r)
            if g:
                draw(g)
    if vicino:
        for _ in range(rng.choice((0,1,2,3,4))):
            g = posto(.09)
            if g:
                vaso(g,.06,rng)


def terrazza(f, loop, z, h, muro_mat, suolo_mat, rail=.17, edge=.075):
    """A flat-roofed block. Its parapet hides a paved terrace. Returns the outline of the terrace."""
    inner = restringi(loop,edge)
    if len(inner) != len(loop):
        prisma(f,loop,z,h,muro_mat,suolo_mat)
        return []
    for a,b,c,e in zip(loop,loop[1:]+loop[:1],inner,inner[1:]+inner[:1]):
        f.face([(*a,z),(*b,z),(*b,h+rail),(*a,h+rail)],muro_mat)
        f.face([(*a,h+rail),(*b,h+rail),(*e,h+rail),(*c,h+rail)],'Stucco')
        f.face([(*e,h),(*c,h),(*c,h+rail),(*e,h+rail)],muro_mat)
    f.face([(*p,h) for p in inner],suolo_mat)
    return inner


pavimenti = ('Cotto','Cotto','Cotto chiaro','Graniglia','Calce','Guaina','Cotto')
persiane = ('Persiana verde','Persiana verde','Persiana bruna','Persiana verde','Verde scuro','Smalto')


def casa(f, lotto, gronda, rng, tono, vicino=True, piana=None, nobile=False, tegola=None):
    """One house: a painted front with balconies below a lived-in terrace or a tiled roof."""
    x, d = centro(lotto)
    low = min(terreno(*p) for p in lotto)-.4
    piana = rng.random() < .55 if piana is None else piana
    stile = rng.choice(('Stucco','Stucco','Pietra chiara','Smalto')), rng.choice(persiane), rng.choice(('Pietra','Marmo grigio','Pietra chiara'))
    lines = lati(lotto)
    slope = rng.uniform(.34,.42)
    if piana:
        tetti = terrazza(f,lotto,low,gronda,tono,rng.choice(pavimenti))
        rising = []
    else:
        span = [hypot(b[0]-a[0],b[1]-a[1])*(.4 if altezza((a[0]+b[0])*.5-u*.4,(a[1]+b[1])*.5-v*.4) > gronda-.8 else 1.)
                for (a,b),(u,v,_) in zip(zip(lotto,lotto[1:]+lotto[:1]),lines)]
        main = max(range(len(lotto)),key=span.__getitem__)
        gables = {i for i,(u,v,_) in enumerate(lines) if abs(u*lines[main][0]+v*lines[main][1]) < .55} if rng.random() < .3 and not nobile else set()
        rising = [i for i in range(len(lotto)) if i not in gables]
        if len(rising) < 2:
            gables, rising = set(), list(range(len(lotto)))
        for i,(a,b) in enumerate(zip(lotto,lotto[1:]+lotto[:1])):
            crest = [(p,q,gronda+slope*h) for p,q,h in timpano(lines,rising,a,b)] if i in gables else []
            f.face([(*a,low),(*b,low),(*b,gronda),*reversed(crest),(*a,gronda)],tono)
        tetto(f,lotto,gronda,slope,gables,tegola or rng.choice(coppi),.088+.005*(round(31*x+17*d)%7))
    if not in_quadro(x,d,gronda):
        return
    for a,b in zip(lotto,lotto[1:]+lotto[:1]):
        facciata(f,a,b,gronda,rng,stile,vicino,nobile)
    if piana:
        if not tetti:
            return
        if rng.random() < .55 and area(tetti) > 1.7:
            # The stairs end in a small room on the roof.
            part = pulisci(restringi(dividi(tetti,rng)[rng.randrange(2)],.012))
            if part and area(part) > .4:
                rise = gronda+rng.uniform(.48,.6)
                segna(part,rise)
                upper = terrazza(f,part,gronda,rise,rng.choice((tono,'Calce','Calce')),rng.choice(('Cotto','Graniglia','Cotto chiaro')),.07,.05)
                for a,b in zip(part,part[1:]+part[:1]):
                    if di_fronte(a,b) > .35 and altezza((a[0]+b[0])*.5+(b[1]-a[1])*.12,(a[1]+b[1])*.5-(b[0]-a[0])*.12) < rise-.2:
                        g, w = muro(f,a,b)
                        if w > .5:
                            pannello(g,-w*.2,-.008,gronda+.21,.17,.38,rng.choice((stile[1],'Porta',vetro(rng,True))))
                            if w > .9:
                                finestra(g,w*.22,gronda+.17,.2,.2,rng,'Stucco',stile[1],False)
                if upper and rng.random() < .5:
                    vita(f,upper,rise,rng,False)
        vita(f,tetti,gronda,rng,vicino)
        return
    ridge = gronda+slope*min(u*x+v*d-c for i,(u,v,c) in enumerate(lines) if i in rising)
    if rng.random() < .75:
        px, pd = x+rng.uniform(-.4,.4), d+rng.uniform(-.4,.4)
        if dentro(lotto,px,pd,.3):
            f.box(px,pd,ridge+.05,.2,.18,.56,rng.choice(('Calce','Calce','Cotto')))
            f.box(px,pd,ridge+.34,.27,.25,.05,'Stucco')
            f.box(px,pd,ridge+.41,.13,.11,.09,'Vaso')


# --- The cathedral square ----------------------------------------------------------------------

duomo_at = 5.9, -35.6, -17.             # the middle of the front, and its turn


def cuspide(f, x, z0, w, h, mat, spessore=.1, d=-.02):
    """A steep Gothic gable with a finial and crockets, standing in front of a wall."""
    f.prism([(x-w*.5,z0),(x+w*.5,z0),(x,z0+h)],d-spessore,spessore,mat)
    for s in (-1,1):
        f.beam((x+s*w*.52,d-spessore*.5,z0-.02),(x,d-spessore*.5,z0+h+.03),.05,spessore+.05,'Marmo')
        for i in range(1,5):
            t = i/5.
            f.lump(x+s*w*.54*(1-t),d-spessore*.5,z0+h*t+.03,.026,.03,.034,'Marmo',n=5,bands=2)
    f.lump(x,d-spessore*.5,z0+h+.09,.035,.035,.075,'Marmo',n=6)


def pinnacolo(f, x, d, z0, w, h, mat='Marmo'):
    f.box(x,d,z0+h*.3,w,w,h*.6,mat)
    f.box(x,d,z0+h*.61,w*1.3,w*1.3,h*.04,mat)
    g = f.child(x,d,z0+h*.63)
    tornio(g,[(0.,w*.62),(h*.37,.006)],mat,4,pi/4)


def bifora(f, x, z, w, h, luce=3):
    """Two pointed lights under one arch."""
    g = f.child(x,0.,z)
    arco(g,w,h,w*.62,.045,'Marmo',vetri[luce],8,acuto=True)
    for s in (-1,1):
        arco(g.child(s*w*.25),w*.44,h*.92,w*.26,.022,'Marmo',None,6,acuto=True)
    g.box(0.,-.02,h*.5,.03,.04,h,'Marmo')


def duomo(rng):
    """The rebuilt Norman cathedral: bands of coloured marble and three Gothic portals below a plain gabled front."""
    x0, d0, turn = duomo_at
    f = Frame('Duomo di Messina',x0,d0,0.,turn)
    L = 11.4
    m, a, hn, ha, colmo = 1.34, 2.42, 3.7, 2.5, 4.5
    f.box(0.,-.35,.05,6.,1.2,.1,'Marmo grigio')
    f.box(0.,-.2,.13,5.6,.8,.08,'Marmo')
    # The body behind the front.
    prisma(f,[(-a,.2),(a,.2),(a,L-2.6),(-a,L-2.6)],-.1,ha,'Pietra')
    prisma(f,[(-m,.2),(m,.2),(m,L-1.),(-m,L-1.)],ha,hn,'Pietra')
    prisma(f,[(-a-.35,L-3.),(a+.35,L-3.),(a+.35,L-1.),(-a-.35,L-1.)],-.1,hn-.1,'Pietra')
    for s in (-1,1):
        q = [(s*(a+.1),.25,ha+.02),(s*(a+.1),L-3.05,ha+.02),(s*(m-.02),L-3.05,ha+.5),(s*(m-.02),.25,ha+.5)]
        f.face(q[::s],coppi[1])
        r = [(s*(m+.12),.28,hn),(s*(m+.12),L-1.,hn),(0.,L-1.,colmo),(0.,.28,colmo)]
        f.face(r[::s],coppi[0])
        f.box(s*(m+.06),L*.5,hn-.05,.16,L-1.6,.09,'Marmo')
        f.box(s*(a+.05),L*.5-1.4,ha-.05,.14,L-3.2,.09,'Marmo')
        t = [(-a-.45,L-3.-.0,hn-.08),(a+.45,L-3.,hn-.08),(a+.45,L-2.,colmo-.06),(-a-.45,L-2.,colmo-.06)]
        if s > 0:
            f.face(t,coppi[0])
            f.face([(a+.45,L-1.,hn-.08),(-a-.45,L-1.,hn-.08),(-a-.45,L-2.,colmo-.06),(a+.45,L-2.,colmo-.06)],coppi[0])
        g = f.child(s*a,0.,0.,90.*s)
        # Windows and buttresses along the flank.
        for i in range(8):
            u = s*(.95+.95*i)
            arco(g.child(u,0.,.95),.24,.6,.12,.035,'Marmo',vetri[(2,4,3)[i%3]],6)
            g.box(u+s*.475,-.05,1.15,.14,.12,2.3,'Pietra chiara')
        g2 = f.child(s*m,0.,0.,90.*s)
        for i in range(9):
            u = s*(.9+.95*i)
            arco(g2.child(u,0.,ha+.6),.16,.3,.08,.028,'Marmo',vetri[(3,2,4)[i%3]],6)
        k = f.child(s*(a+.35),0.,0.,90.*s)
        arco(k.child(s*(L-2.),0.,1.4),.4,1.,.2,.05,'Marmo',vetri[4],8)
    f.tube((0.,.2,colmo),(0.,L-1.,colmo),.05,coppi[0],n=5)
    for x in (-1.25,0.,1.25):
        g = f.child(x,L-1.)
        tornio(g,[(-.1,.62 if x else .9),(ha if x else hn-.5,.62 if x else .9)],'Pietra',14)
        tornio(g,[(ha if x else hn-.5,.7 if x else .98),((ha if x else hn-.5)+.45,.05)],coppi[1],14)
    # The front.
    front = [(-2.62,0.),(2.62,0.),(2.62,2.72),(1.5,3.2),(1.5,4.05),(0.,4.78),(-1.5,4.05),(-1.5,3.2),(-2.62,2.72)]
    f.prism(front,0.,.3,'Pietra chiara')
    for (a0,z0),(a1,z1) in (((2.7,2.7),(1.5,3.21)),((1.56,4.03),(0.,4.8)),((-1.56,4.03),(0.,4.8)),((-2.7,2.7),(-1.5,3.21))):
        f.beam((a0,.12,z0+.03),(a1,.12,z1+.03),.09,.42,'Marmo')
        for i in range(8):
            t = (i+.5)/8
            f.box(a0+(a1-a0)*t,-.025,z0+(z1-z0)*t-.09,.06,.05,.1,'Marmo')
    fasce = ('Marmo rosa','Marmo','Marmo verde','Marmo','Marmo rosa','Marmo','Marmo verde','Marmo')
    for i in range(13):
        f.box(0.,-.008,.2+.155*i,5.22,.02,.1 if i%2 else .125,fasce[i%8])
        if i%4 == 1:
            # A course of inlaid diamonds.
            for k in range(26):
                x, z = (k-12.5)*.2, .2+.155*i
                f.face([(x-.055,-.021,z),(x,-.021,z-.042),(x+.055,-.021,z),(x,-.021,z+.042)],('Marmo rosa','Marmo verde')[k%2])
    f.box(0.,-.056,2.2,5.32,.1,.08,'Marmo')
    for s in (-1,1):
        for x in (1.5,2.58):
            f.box(s*x,-.03,1.36,.12,.1,2.72 if x > 2. else 3.2,'Marmo')
    # The great portal with its gable, and one on either side.
    g = f.child(0.,-.02)
    for i,(w,h,r) in enumerate(((1.12,.86,.66),(.96,.84,.56),(.8,.82,.46))):
        arco(g.child(0.,-.06+.03*i),w,h,r,.07,('Marmo','Marmo rosa','Marmo')[i],None,10,acuto=True)
    arco(g.child(0.,-.02),.66,.8,.38,.03,'Marmo','Ombra',10,acuto=True)
    for s in (-1,1):
        pannello(g,s*.13,-.045,.42,.23,.8,'Bronzo')
        pinnacolo(f,s*.72,-.12,0.,.15,2.5)
    cuspide(f,0.,1.42,1.3,1.5,'Marmo')
    tornio(f.child(0.,-.13,1.62),[(0.,.075),(.3,.05),(.36,.04)],'Pietra chiara',8)
    f.lump(0.,-.13,2.04,.04,.04,.05,'Pietra chiara',n=6)
    for s in (-1,1):
        g = f.child(s*1.98,-.02)
        for i,(w,h,r) in enumerate(((.66,.62,.4),(.52,.6,.32))):
            arco(g.child(0.,-.04+.03*i),w,h,r,.06,('Marmo','Marmo rosa')[i],None,8,acuto=True)
        arco(g.child(0.,-.01),.38,.58,.24,.025,'Marmo','Porta',8,acuto=True)
        cuspide(f,s*1.98,1.06,.74,.86,'Marmo',.08)
        for e in (-1,1):
            pinnacolo(f,s*1.98+e*.4,-.08,0.,.09,1.5)
    for s in (-1,1):
        bifora(f,s*.82,2.62,.34,.5,4)
        arco(f.child(s*2.05,0.,2.36),.18,.2,.1,.03,'Marmo',vetri[2],6)
    ring = [(.27*cos(2*pi*i/20),3.62+.27*sin(2*pi*i/20)) for i in range(20)]
    f.face([(x,-.012,z) for x,z in ring],vetri[5])
    for (p,q),(r,s) in zip(ring,ring[1:]+ring[:1]):
        f.beam((p,-.03,q),(r,-.03,s),.06,.06,'Marmo')
    for i in range(6):
        a1 = pi*i/6
        f.beam((.26*cos(a1),-.02,3.62+.26*sin(a1)),(-.26*cos(a1),-.02,3.62-.26*sin(a1)),.02,.02,'Marmo')
    f.tube((0.,.12,4.8),(0.,.12,5.18),.02,'Ghisa',n=4)
    f.box(0.,.12,5.06,.2,.03,.03,'Ghisa')
    segna([mondo(f,*p) for p in ((-2.6,0.),(2.6,0.),(2.6,L),(-2.6,L))],2.6)
    segna([mondo(f,*p) for p in ((-1.4,0.),(1.4,0.),(1.4,L),(-1.4,L))],4.4)
    f.light('Duomo',(-1.6,-2.6,.5),42.,.3,'ffd39a',(-.6,0.,2.4))
    f.light('Duomo',(1.8,-2.6,.5),42.,.3,'ffd39a',(.8,0.,2.4))


def leone(f, h):
    """The gilded lion that roars at noon, rampant with a banner."""
    f.lump(0.,0.,.42*h,.17*h,.13*h,.26*h,'Oro',n=9,bands=5)
    f.lump(-.1*h,-.03*h,.74*h,.17*h,.15*h,.17*h,'Oro in ombra',n=9,bands=5)
    f.lump(-.18*h,-.09*h,.76*h,.1*h,.1*h,.11*h,'Oro',n=8,bands=4)
    for s in (-1,1):
        f.tube((-.05*h,s*.07*h,.5*h),(-.32*h,s*.07*h,.56*h+.08*h*s),.05*h,'Oro',.035*h,n=6)
        f.tube((.08*h,s*.08*h,.26*h),(.02*h,s*.09*h,0.),.07*h,'Oro',.05*h,n=6)
    f.line([(.14*h,0.,.26*h),(.34*h,0.,.3*h),(.38*h,0.,.6*h),(.3*h,0.,.74*h)],.028*h,'Oro',n=5)
    f.tube((-.36*h,-.06*h,.3*h),(-.36*h,-.06*h,1.24*h),.016*h,'Ghisa',n=4)
    f.face([(-.36*h,-.065*h,1.2*h),(-.36*h,-.065*h,.92*h),(.02*h,-.065*h,.96*h),(.02*h,-.065*h,1.16*h)],'Rosso')
    f.face([(-.36*h,-.055*h,1.2*h),(.02*h,-.055*h,1.16*h),(.02*h,-.055*h,.96*h),(-.36*h,-.055*h,.92*h)],'Rosso')


def gallo(f, h):
    """The gilded rooster that crows after the lion."""
    f.lump(0.,0.,.42*h,.24*h,.14*h,.2*h,'Oro',n=8,bands=4)
    f.tube((-.14*h,0.,.5*h),(-.24*h,0.,.86*h),.1*h,'Oro',.07*h,n=6)
    f.lump(-.26*h,0.,.9*h,.08*h,.07*h,.08*h,'Oro',n=6)
    f.lump(-.25*h,0.,1.01*h,.07*h,.02*h,.05*h,'Rosso',n=5,bands=2)
    for i in range(4):
        f.line([(.16*h,0.,.46*h),(.36*h,.02*h*(i-1.5),(.6+.08*i)*h),(.46*h,.03*h*(i-1.5),(.42+.12*i)*h)],.028*h,'Oro',n=4)
    for s in (-1,1):
        f.tube((0.,s*.05*h,.26*h),(-.02*h,s*.06*h,0.),.022*h,'Oro',n=4)


def figura(f, h, mat='Oro'):
    """A small gilded person of the clock."""
    tornio(f,[(0.,.15*h),(.5*h,.1*h),(.74*h,.13*h),(.82*h,.05*h)],mat,8)
    f.lump(0.,0.,.9*h,.075*h,.075*h,.1*h,mat,n=7)


def campanile(rng):
    """The clock tower beside the cathedral, with the largest mechanical clock of its kind: dials, a carousel of figures, rooster and lion."""
    x0, d0, turn = duomo_at
    x, d = mondo(Frame('Duomo di Messina',x0,d0,0.,turn),-3.95,-.72)
    f = Frame('Campanile del Duomo',x,d,0.,turn)
    w = .78
    def quadro(z0, z1, r, mat):
        f.box(0.,0.,(z0+z1)*.5,2*r,2*r,z1-z0,mat)
    quadro(-.1,.3,w+.1,'Pietra')
    quadro(.3,6.55,w,'Pietra chiara')
    for z,r in ((.32,.13),(1.98,.08),(3.5,.08),(4.98,.09),(6.5,.12)):
        quadro(z,z+.06,w+r,'Marmo')
        quadro(z-.05,z,w+r*.5,'Pietra')
    for s in (-1,1):
        for e in (-1,1):
            f.box(s*w,e*w,3.42,.2,.2,6.2,'Pietra')
            for z in (2.7,4.2,5.7):
                f.box(s*(w+.02),e*(w+.02),z,.2,.2,.05,'Marmo')
    for s in range(4):
        g = f.child(0.,0.,0.,90.*s)
        p = g.child(0.,-w)
        cerca = s in (0,1,3)
        if cerca and s != 1:
            # A dial with the hours, the zodiac behind it and a gilded sun.
            for r,out,mat in ((.52,.03,'Marmo'),(.46,.045,'Blu notte'),(.33,.055,'Marmo'),(.3,.065,'Celeste')):
                ring = [(r*cos(2*pi*i/28),r*sin(2*pi*i/28)) for i in range(28)]
                p.shape([(u,-out,2.76+z) for u,z in ring]+[(u,0.,2.76+z) for u,z in ring],[tuple(range(28))]+[(i,28+i,28+(i+1)%28,(i+1)%28) for i in range(28)],mat)
            for i in range(12):
                a = pi*i/6
                p.beam((.36*cos(a),-.05,2.76+.36*sin(a)),(.43*cos(a),-.05,2.76+.43*sin(a)),.026,.01,'Oro')
            p.beam((-.03,-.075,2.7),(.14,-.075,3.08),.035,.012,'Oro')
            p.beam((.03,-.08,2.79),(-.2,-.08,2.62),.045,.012,'Oro')
            p.lump(0.,-.08,2.76,.05,.02,.05,'Oro',n=8)
        # Door and the carousel of the days.
        if s == 0:
            arco(p.child(0.,-.0,.3),.36,.42,.18,.05,'Marmo','Porta',8)
        for u in ((-.42,.42) if s == 0 else (-.4,0.,.4)):
            arco(p.child(u,0.,1.18),.26,.36,.12,.03,'Marmo','Ombra',7)
            figura(p.child(u,-.05,1.19),.34)
        # Scenes above the dial: the Virgin with her letter, the procession, Dina and Clarenza at the bell.
        for u,k in ((-.44,0),(0.,1),(.44,0)):
            arco(p.child(u,0.,3.62),.3 if k else .24,.5,.15,.03,'Marmo','Ombra',7)
            figura(p.child(u,-.05,3.63),.46 if k else .36)
        p.box(0.,-.06,4.28,1.3,.1,.05,'Marmo')
        gallo(p.child(.02,-.1,4.33),.42)
        for e in (-1,1):
            figura(p.child(e*.48,-.08,4.31),.5,'Bronzo')
        # The lion in his open loggia.
        for u in (-.44,0.,.44):
            arco(p.child(u,0.,5.1),.36,.72,.2,.045,'Marmo','Ombra',8)
        p.box(0.,-.07,5.08,1.36,.14,.05,'Marmo')
        leone(p.child(.08,-.13,5.11),.74)
        # Bells, and the open arches of the top floor.
        for u in (-.44,0.,.44):
            arco(p.child(u,.12,6.64),.3,.5,.17,.04,'Marmo','Ombra',8)
    quadro(6.56,7.5,w-.12,'Pietra chiara')
    for z,r in ((7.44,.02),(7.5,.08)):
        quadro(z,z+.06,w+r,'Marmo')
    # A tall spire between four little ones.
    tornio(f.child(0.,0.,7.56),[(0.,.86),(.12,.8),(1.95,.03)],'Zinco',4,pi/4)
    for s in range(4):
        a = pi/4+pi*s/2
        g = f.child(.98*cos(a),.98*sin(a),7.5)
        tornio(g,[(0.,.16),(.42,.16),(.46,.2),(.5,.17),(.95,.01)],'Marmo',4,pi/4)
        f.beam((.66*cos(a),.66*sin(a),7.62),(.02*cos(a),.02*sin(a),9.5),.035,.035,'Marmo')
    for s in range(4):
        g = f.child(0.,0.,7.56,90.*s)
        g.prism([(-.16,.12),(.16,.12),(0.,.62)],-.62,.3,'Marmo')
        pannello(g,0.,-.63,.25,.1,.16,'Ombra')
    f.lump(0.,0.,9.56,.055,.055,.055,'Oro',n=8)
    f.tube((0.,0.,9.56),(0.,0.,9.92),.014,'Oro',n=4)
    f.box(0.,0.,9.8,.16,.02,.025,'Oro')
    segna([mondo(f,*p) for p in rettangolo(1.6,1.6)],7.4)
    f.light('Campanile',(-1.5,-2.1,.5),46.,.2,'ffd39a',(0.,-.3,4.4))


def fontana(f, r):
    """Montorsoli's fountain of Orion: a twelve-sided basin with river gods, two bowls and the founder with his dog on top."""
    tornio(f,[(0.,r*1.18),(.06,r*1.18),(.06,r*1.08),(.12,r*1.08)],'Marmo grigio',12)
    tornio(f,[(.12,r),(.16,r*1.02),(.36,r*.98),(.4,r*1.04),(.44,r*1.04),(.44,r*.92),(.36,r*.9)],'Marmo',12,lid=False)
    tornio(f,[(.34,r*.91),(.352,r*.91)],'Acqua di fontana',12)
    for i in range(4):
        a = pi/4+pi*i/2
        g = f.child(r*.98*cos(a),r*.98*sin(a),.44,degrees(a)+90.)
        g.lump(0.,0.,.07,.15,.07,.07,'Marmo',n=7)
        g.tube((.05,0.,.1),(.12,0.,.24),.045,'Marmo',.03,n=6)
        g.lump(.13,0.,.28,.035,.035,.045,'Marmo',n=6)
    tornio(f,[(.3,.3),(.56,.24),(.6,.16),(.78,.12)],'Marmo',10)
    tornio(f,[(.78,.12),(.86,.5),(.92,.52),(.92,.46),(.89,.1)],'Marmo',16,lid=False)
    tornio(f,[(.9,.46),(.908,.46)],'Acqua di fontana',16)
    tornio(f,[(.88,.1),(1.18,.08),(1.26,.3),(1.31,.31),(1.31,.27)],'Marmo',14)
    tornio(f,[(1.3,.08),(1.42,.1),(1.46,.06)],'Marmo',10)
    figura(f.child(0.,0.,1.45),.46,'Marmo')
    f.lump(.09,-.02,1.53,.06,.03,.05,'Marmo',n=6)


def piazza_duomo(rng):
    """Marble bands in the paving, the fountain, cafés, plane trees and people waiting for the clock."""
    x0, d0, turn = duomo_at
    f = Frame('Piazza Duomo',x0,d0,0.,turn)
    loop = [(-5.1,-8.6),(5.4,-8.6),(5.4,.4),(-5.1,.4)]
    f.face([(*p,.02) for p in loop],'Lastrico chiaro')
    for i in range(6):
        f.box(.15,-1.4-1.3*i,.026,10.,.09,.016,'Basalto')
    for i in range(7):
        f.box(-4.1+1.4*i,-4.2,.027,.07,7.6,.016,'Basalto')
    fontana(f.child(-1.5,-3.9,.03),.92)
    for i in range(9):
        ombrellone(f.child(3.1+.72*(i%3),-1.6-.95*(i//3),.03),.34,('Stucco','Rosso','Stucco')[i//3],.52)
    for x,d in ((4.9,-6.6),(4.9,-5.),(4.9,-3.4)):
        albero(f.child(x,d,.02),'Plane trees • Piazza Duomo','Tiglio',1.25,.62,rng,6)
    for x,d in ((-4.6,-2.),(1.6,-5.6),(-3.6,-6.4),(4.3,-3.9)):
        lampione(f.child(x,d,.03),1.05,watt=17.)
    spots = []
    for x,d,n in ((-3.6,-2.4,3),(-4.3,-2.7,2),(-2.9,-2.9,3),(-3.8,-3.4,2),(-4.8,-3.2,1),(-.2,-1.7,2),(.8,-2.6,2),(1.8,-3.4,1),(-.1,-5.3,2),(-2.6,-5.4,1),(2.2,-6.2,2),(.6,-6.6,2),(-4.2,-5.6,2),(-3.1,-1.9,2),(.3,-.95,1)):
        spots.append((*mondo(f,x,d),.03,n))
    gente('Piazza Duomo • Persone',spots,rng,.33)


# --- Cristo Re ---------------------------------------------------------------------------------

tempio = -5.9, -43.4, 8.


def cupola_a_spicchi(f, r, h, mat, nervature, n=8, passi_v=9):
    """An eight-sided dome with a pointed profile and ribs on its corners."""
    line = [(h*sin(pi*.5*i/passi_v)**.96,r*cos(pi*.5*i/passi_v)**.86+.0) for i in range(passi_v)]+[(h,.12*r)]
    line = [(z,max(s,.13*r)) for z,s in line]
    tornio(f,line,mat,n)
    for i in range(n):
        a = pi/n+2*pi*i/n
        f.line([((s+.01)*cos(a),(s+.01)*sin(a),z) for z,s in line],.055,nervature,n=5)
    return line


def cristo_re(rng):
    """The votive temple of Cristo Re above the city: eight sides, a ribbed dome with bronze virtues, the tower with the great bell."""
    x0, d0, turn = tempio
    z0 = terreno(x0,d0)
    f = Frame('Sacrario di Cristo Re',x0,d0,z0,turn)
    f.box(0.,0.,-.2,5.,4.6,.5,'Pietra')
    f.box(0.,0.,.06,5.1,4.7,.04,'Marmo grigio')
    r, h = 2.02, 1.72
    tornio(f,[(0.,r+.12),(.24,r+.12),(.26,r)],'Pietra',8)
    tornio(f,[(.2,r),(h,r)],'Cupola',8)
    tornio(f,[(h-.16,r+.03),(h-.1,r+.08),(h-.02,r+.16),(h+.05,r+.16)],'Marmo',8)
    tornio(f,[(h,r-.06),(h+.26,r-.08),(h+.26,r-.02),(h+.31,r-.02)],'Cupola',8)
    for i in range(8):
        a = 45.*i
        g = f.child(0.,0.,0.,a).child(0.,-r*cos(pi/8))
        w = 2*r*sin(pi/8)
        for s in (-1,1):
            g.box(s*(w*.5-.09),-.02,.94,.14,.09,1.44,'Marmo')
            g.box(s*(w*.5-.09),-.03,1.56,.18,.12,.08,'Marmo')
        if i in (0,1,7,2,6):
            if i in (0,2,6):
                arco(g.child(0.,-.02,.24),.42,.6,.22,.06,'Marmo','Porta' if i == 0 else vetri[3],8)
                g.prism([(-.4,1.2),(.4,1.2),(0.,1.42)],-.08,.08,'Marmo')
            else:
                arco(g.child(0.,0.,.5),.3,.5,.15,.05,'Marmo',vetri[4],8)
    top = h+.3
    tornio(f,[(top,1.74),(top+.72,1.72)],'Cupola',8)
    tornio(f,[(top+.66,1.78),(top+.72,1.86),(top+.8,1.86)],'Marmo',8)
    for i in range(8):
        g = f.child(0.,0.,top,45.*i).child(0.,-1.73*cos(pi/8))
        arco(g.child(0.,0.,.14),.3,.26,.15,.04,'Marmo',vetri[(5,3,4)[i%3]],8)
        a = pi/8+pi*i/4
        # The bronze virtues stand on the corners at the foot of the ribs.
        k = f.child(1.84*cos(a),1.84*sin(a),top-.02)
        k.box(0.,0.,.1,.2,.2,.2,'Marmo')
        figura(k.child(0.,0.,.2),.6,'Bronzo')
    z = top+.8
    cupola_a_spicchi(f.child(0.,0.,z),1.72,1.86,'Cupola','Marmo')
    tornio(f,[(z+1.8,.34),(z+1.9,.36),(z+1.92,.24),(z+2.4,.24),(z+2.42,.32),(z+2.48,.32)],'Marmo',8)
    for i in range(8):
        g = f.child(0.,0.,z+1.96,45.*i).child(0.,-.24*cos(pi/8))
        pannello(g,0.,-.006,.22,.1,.34,vetri[5])
    tornio(f,[(z+2.48,.27),(z+2.72,.06)],'Cupola',8)
    f.lump(0.,0.,z+2.8,.08,.08,.08,'Oro',n=8)
    f.tube((0.,0.,z+2.84),(0.,0.,z+3.24),.018,'Oro',n=4)
    f.box(0.,0.,z+3.1,.2,.03,.03,'Oro')
    # The medieval tower of the castle carries a bell cast from enemy guns.
    g = Frame('Torre di Cristo Re',*mondo(f,2.9,.9),z0-.3,turn+10.)
    tornio(g,[(-.4,.78),(2.5,.68)],'Pietra dorata',8)
    tornio(g,[(2.5,.76),(2.58,.8),(2.72,.8),(2.72,.66)],'Pietra',8,lid=False)
    tornio(g,[(2.56,.7),(2.58,.7)],'Lastrico chiaro',8)
    for i in range(8):
        a = pi/8+pi*i/4
        g.box(.62*cos(a),.62*sin(a),2.98,.1,.1,.6,'Pietra')
    tornio(g,[(3.26,.76),(3.34,.76),(3.36,.62),(3.44,.62)],'Pietra',8)
    tornio(g.child(0.,0.,2.7),[(0.,.36),(.06,.34),(.3,.24),(.42,.16),(.48,.05)],'Bronzo',14)
    pannello(g.child(0.,0.,0.,22.5).child(0.,-.7),0.,-.02,1.1,.16,.4,'Ombra')
    # Steps and a terrace with a balustrade on the side of the viewer.
    for i in range(9):
        f.box(0.,-2.62-.17*i,-.02-.09*i,2.4,.2,.12,'Marmo')
    balaustra(f,[(-2.5,-2.36),(-1.3,-2.36)],.08)
    balaustra(f,[(1.3,-2.36),(2.5,-2.36),(2.5,.0)],.08)
    segna([mondo(f,1.9*cos(pi/8+pi*i/4),1.9*sin(pi/8+pi*i/4)) for i in range(8)],z0+h+.6)
    f.light('Cristo Re',(-2.6,-2.8,.4),40.,.24,'ffd9a4',(0.,0.,3.2))
    f.light('Cristo Re',(2.8,-2.6,.4),34.,.24,'ffd9a4',(0.,0.,3.4))


def balaustra(f, line, z, h=.26):
    """Stone balusters between posts along (x, d) points of a frame."""
    for j,(a,b) in enumerate(zip(line,line[1:])):
        g, w = muro(f,a,b,z)
        g.box(0.,0.,h-.02+.003*(j%2),w,.09,.05,'Marmo')
        g.box(0.,0.,.03,w,.1,.06,'Pietra chiara')
        n = max(2,round(w/.13))
        for i in range(n):
            u = w*((i+.5)/n-.5)
            g.box(u,0.,h*.5,.045,.045,h-.08,'Marmo')
        for s in ((-1,1) if j == len(line)-2 and line[-1] != line[0] else (-1,)):
            g.box(s*w*.5,0.,h*.5+.02,.12,.12,h+.06,'Marmo')


# --- Streets and blocks --------------------------------------------------------------------------

def sul_viale(a, b):
    """A point a metres up the avenue from the water and b metres to its right as the viewer sees it."""
    t = (len(viale)-1)-a/.5
    i = max(0,min(len(viale)-2,int(t)))
    p, q, s = viale[i], viale[i+1], t-i
    h = p[2]+(q[2]-p[2])*min(1.,max(0.,s))
    return p[0]+s*(q[0]-p[0])+b*sin(h), p[1]+s*(q[1]-p[1])-b*cos(h)


# The street along the harbour. It leaves the quay where the sickle begins and goes on along the southern shore.
strada = curva([accanto(p,2.15) for p in porto if -29. < p[0] < 7.6][::6]+[(10.6,-23.),(14.5,-22.6),(18.5,-22.3),(22.,-22.3),(26.,-23.4),(32.,-25.9),(46.,-31.8)],.5)


def nastro(f, line, r0, r1, z, mat, passo=1):
    """A strip along a sampled line, from r0 to r1 metres on its right, draped over the ground."""
    pts = line[::passo]
    for p,q in zip(pts,pts[1:]):
        quad = [accanto(p,r0),accanto(p,r1),accanto(q,r1),accanto(q,r0)]
        quad = [(x,d,terreno(x,d)+z) for x,d in quad]
        f.face(quad if r1 > r0 else quad[::-1],mat)


def suolo():
    """The city's ground, its quay wall, and the green hills that rise out of it."""
    f = Frame('Road bed')
    for (x,d),(y,e) in zip(bordo_porto,bordo_porto[1:]):
        f.face([(x,-88.,0.),(y,-88.,0.),(y,e,0.),(x,d,0.)],'Lastrico')
        f.face([(x,d,mare-.6),(x,d,0.),(y,e,0.),(y,e,mare-.6)],'Banchina')
    x0, d0 = bordo_porto[-1]
    x1, d1 = bordo_sud[0]
    f.face([(x0,-88.,0.),(x1,-88.,0.),(x1,d1,0.),(x0,d0,0.)],'Lastrico')
    f.face([(x0,d0,suolo_falce),(x0,d0,0.),(x1,d1,0.),(x1,d1,suolo_falce)],'Banchina')
    for (x,d),(y,e) in zip(bordo_sud,bordo_sud[1:]):
        f.face([(x,-88.,0.),(y,-88.,0.),(y,e,0.),(x,d,0.)],'Lastrico')
        f.face([(x,d,mare-.6),(x,d,0.),(y,e,0.),(y,e,mare-.6)],'Scogliera')
    def colle(i, j):
        x, d = -44.+88.*i/176, -84.+50.*j/100
        z = rilievo(x,d)-.12
        return xyz(x,d,z-.14 if z > 0. and lontano(anello,x,d) < 1.12 else z)
    grid_mesh('Continuous park',176,100,colle,'Prato di collina')


def lungomare(rng):
    """The promenade along the harbour, the street behind it with the tram, palms and lamps."""
    f = Frame('Lungomare • strada')
    line = [p for p in porto if -29. < p[0] < 13.6]
    nastro(f,line,.0,.3,.03,'Pietra chiara')
    nastro(f,line,.3,1.25,.022,'Lastrico chiaro')
    nastro(f,strada,-.9,.9,.012,'Asfalto')
    nastro(f,strada,.9,1.35,.022,'Lastrico chiaro')
    nastro(f,[p for p in strada if p[0] > 10.8],-1.35,-.9,.022,'Lastrico chiaro')
    for r in (-.73,-.49,-.23,.01):
        nastro(f,strada,r-.015,r+.015,.022,'Zinco')
    palms = Frame('Lungomare • palme')
    for i in range(4,len(line)-3,5):
        p = line[i]
        x, d = accanto(p,.95)
        if in_quadro(x,d) and abs(x+1.2) > .9:
            palma(palms.child(x,d,.02),rng.uniform(1.15,1.45),rng,False)
        if i%10 == 4:
            x, d = accanto(line[i+2],.42)
            if in_quadro(x,d):
                lampione(f.child(x,d,.03,degrees(p[2])),.95,luce=abs(x) < 23.,watt=12.)
    p = line[len(line)*52//100]
    x, d = accanto(p,1.8)
    tram(f.child(x,d,.03,degrees(p[2])),1.25,4)
    for i in range(16):
        p = strada[rng.randrange(6,len(strada)-30)]
        x, d = accanto(p,rng.choice((.3,.66)))
        if in_quadro(x,d):
            auto(f.child(x,d,.02,degrees(p[2])+rng.choice((0.,180.))),.62,rng.choice(vernici),rng.random() < .2)
    spots = []
    for _ in range(26):
        p = line[rng.randrange(6,len(line)-6)]
        spots.append((*accanto(p,rng.uniform(.4,1.15)),.03,rng.choice((1,2,2,3))))
    gente('Lungomare • Persone',[s for s in spots if in_quadro(*s[:2])],rng,.32)


def piazzale(rng):
    """The square before the harbour station: palms on a lawn, buses and taxis, lorries waiting for the ferry, trees along the southern shore."""
    f = Frame('Stazione Marittima • piazzale')
    aiuola = [(12.3,-21.15),(17.1,-20.85),(17.1,-19.95),(14.7,-19.75),(13.9,-20.05)]
    prisma(f,aiuola,-.1,.09,'Pietra chiara','Prato')
    for x,d in ((13.7,-20.65),(15.2,-20.35),(16.5,-20.4)):
        palma(Frame('Lungomare • palme',x,d,.09),rng.uniform(1.2,1.45),rng,False)
    for i in range(9):
        cespuglio(f.child(12.9+.48*i,-20.85+rng.uniform(-.06,.12),.09),rng.uniform(.13,.2),rng,rng.choice((0,1,2,3)))
    for k,(x,n) in enumerate(((17.95,3),(18.7,3),(19.45,2))):
        f.box(x-.37,-18.8,.012,.03,4.4-.5*k,.012,'Smalto')
        for i in range(n):
            d = -20.4+1.62*i+.3*k
            g = f.child(x,d,.0,90.)
            if (i+k)%3 != 1:
                camion(g,rng.choice(('Blu','Rosso','Smalto','Arancio')),rng.choice(('Smalto','Celeste','Zinco','Giallo','Verde')))
            else:
                for e in (-.42,.36):
                    auto(g.child(e,0.),.62,rng.choice(vernici))
    for x,tone in ((14.95,'Arancio'),(16.75,'Celeste')):
        g = f.child(x,-18.95,0.,2.)
        g.box(0.,0.,.28,1.45,.38,.4,tone)
        g.box(0.,0.,.35,1.46,.39,.16,'Cristallo')
        g.box(0.,0.,.5,1.36,.34,.04,'Smalto')
        for u in (-.45,.45):
            for s in (-1,1):
                g.tube((u,s*.14,.085),(u,s*.2,.085),.085,'Gomma',n=7)
    for i in range(4):
        auto(f.child(14.7+.78*i,-17.55,0.,rng.uniform(-4.,4.)),.6,'Smalto')
    for x,d in ((13.9,-18.6),(17.4,-17.1),(17.45,-19.6)):
        lampione(f.child(x,d,.0),1.05,2,x < 17.42,12.)
    gente('Stazione Marittima • Viaggiatori',[(15.1,-16.8,.0,2),(16.,-16.75,.0,3),(16.9,-16.9,.0,2),(15.6,-18.2,.0,2),(14.2,-19.3,.0,1),(16.4,-19.5,.0,2),(17.3,-18.2,.0,1)],rng,.32)
    riva_sud = Frame('Lungomare • palme')
    for i in range(12,len(mezzogiorno)-1,3):
        p = mezzogiorno[i]
        x, d = accanto(p,.85)
        if in_quadro(x,d):
            if i%2:
                palma(riva_sud.child(x,d,.0),rng.uniform(1.2,1.5),rng,False)
            else:
                albero(f.child(x,d,.0),'Avenue foliage • riva sud','Ficus',1.05,.5,rng,6)
    nastro(f,mezzogiorno,.0,.26,.05,'Pietra chiara')


def mercato(rng):
    """Stalls with striped awnings on the little square between the avenue and the hill of Cristo Re."""
    f, n = Frame('Mercato • banchi'), 0
    spots = []
    for j,b in enumerate((-2.62,-3.95,-5.28)):
        for i in range(12):
            a = 17.6+1.22*i+.3*j
            x, d = sul_viale(a,b)
            if any(rilievo(x+u,d+v) > .1 for u,v in ((-.5,0.),(0.,0.),(0.,.6),(0.,-.6))) or hypot(x-belvedere[0],d-belvedere[1]) < 2.3 or lontano(anello,x,d) < 1.75 or altezza(x,d) > -5. or not visto(x,d,.5):
                continue
            g = f.child(x,d,terreno(x,d)+.02,90.+giro*.5+rng.uniform(-3.,3.))
            bancarella(g,rng.choice(('Rosso','Verde','Blu','Arancio','Giallo','Celeste')),rng)
            segna([mondo(g,*p) for p in rettangolo(1.1,.9)],.5)
            n += 1
            if rng.random() < .8:
                spots.append((*mondo(g,rng.uniform(-.3,.3),-.66),terreno(x,d)+.02,rng.choice((1,2,2))))
    gente('Mercato • Persone',spots,rng,.32)
    print('MERCATO',n,flush=True)


def corso(rng):
    """The avenue: two rows of trees, traffic, lamps, and people under the leaves."""
    f = Frame('Viale • strada')
    line = [p for p in viale if p[1] < -24.2]
    nastro(f,line,-1.7,-1.05,.03,'Lastrico chiaro',2)
    nastro(f,line,1.05,1.7,.03,'Lastrico chiaro',2)
    nastro(f,line,-1.05,1.05,.014,'Asfalto',2)
    for i in range(2,len(line)-3,2):
        nastro(f,line[i:i+2],-.02,.02,.022,'Smalto')
    trees = Frame('Viale • alberi')
    for i in range(8,len(line)-4,5):
        for s in (-1,1):
            x, d = accanto(line[i],s*1.34)
            if in_quadro(x,d,1.,.4) and not (s > 0 and -44.2 < d < -34.8):
                albero(trees.child(x,d,terreno(x,d)),'Avenue foliage • viale','Tiglio' if rng.random() < .7 else 'Ficus',rng.uniform(1.,1.25),rng.uniform(.46,.58),rng,6)
    for k,i in enumerate(range(10,len(line)-4,10)):
        for s in (-1,1):
            x, d = accanto(line[i+2],s*1.12)
            if in_quadro(x,d,1.,.0):
                lampione(f.child(x,d,terreno(x,d)+.02,90.),1.,1,watt=17.)
    for i in range(18):
        p = line[rng.randrange(8,len(line)-4)]
        s = rng.choice((-1,1))
        x, d = accanto(p,s*rng.choice((.36,.4,.84)))
        if in_quadro(x,d):
            auto(f.child(x,d,terreno(x,d)+.02,degrees(p[2])+(0. if s > 0 else 180.)),.62,rng.choice(vernici),rng.random() < .16)
    spots = []
    for _ in range(24):
        p = line[rng.randrange(8,len(line)-4)]
        x, d = accanto(p,rng.choice((-1,1))*rng.uniform(1.15,1.6))
        spots.append((x,d,terreno(x,d)+.03,rng.choice((1,2,2))))
    gente('Viale • Persone',[s for s in spots if in_quadro(*s[:2])],rng,.32)


riservati = []                          # outlines kept free of ordinary houses


def riserva(loop, margine=.0):
    x, d = centro(loop)
    riservati.append([(x+(p-x)*(1.+margine/max(.1,hypot(p-x,q-d))),d+(q-d)*(1.+margine/max(.1,hypot(p-x,q-d)))) for p,q in loop])


def libero(loop, passo=.7):
    """Whether a plot is clear of the monuments, the hills and the water front."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    x = min(xs)
    while x <= max(xs)+.01:
        d = min(ds)
        while d <= max(ds)+.01:
            if dentro(loop,x,d,-.05):
                if any(in_giro(r,x,d) for r in riservati) or rilievo(x,d) > .5 or lontano(anello,x,d) < 1.6 or hypot(x-belvedere[0],d-belvedere[1]) < 2.2:
                    return False
                if d > riva(x)-3.5 or lontano(strada,x,d) < 1.5:
                    return False
            d += passo
        x += passo
    return True


davanti = [(-9.,-64.),(-1.1,-64.),(-1.1,-55.8),(-9.,-55.8)]       # a low garden in front of the belvedere


def isolati(rng):
    """Blocks of the plan of 1911 on both sides of the avenue: two to four floors, cornices, terraces and tiled roofs."""
    walk, houses = Frame('Marciapiedi'), 0
    riservati.append(davanti)
    righe, a = [], 2.6
    for k in range(10):
        deep = (4.4,4.8,4.3,4.9,4.5,4.7)[k%6]
        righe.append((a,a+deep))
        a += deep+1.1
    colonne = []
    for s in (-1,1):
        b = 1.72
        for k in range(8):
            wide = ((4.9,5.4,4.6,5.2),(5.2,4.7,5.3,4.9))[s > 0][k%4]
            colonne.append((s*b,s*(b+wide)))
            b += wide+1.08
    plots = []
    for a0,a1 in righe:
        for b0,b1 in colonne:
            b0, b1 = min(b0,b1), max(b0,b1)
            loop = [sul_viale(a1,b0),sul_viale(a1,b1),sul_viale(a0,b1),sul_viale(a0,b0)]
            x, d = centro(loop)
            if in_quadro(x,d,0.,7. if x > 0. else 4.6):         # the camera swings to the right on the last tab
                plots.append((loop,a0,b0))
    # From near to far, so every house knows what stands before it.
    todo = []
    for loop,a0,b0 in sorted(plots,key=lambda p: centro(p[0])[1]):
        x, d = centro(loop)
        nobile = rng.random() < .2
        tall = 1.95+rng.uniform(-.2,.35)
        if near_piazza(x,d):
            tall, nobile = 1.38, False
        whole = libero(loop)
        parts = [loop] if whole and nobile else lotti(loop,rng,5.4)
        kept = [p for p in parts if len(p) > 2 and (whole or libero(p))]
        for p in kept:
            # Neighbours overlap at the corners, so they end at different heights.
            prisma(walk,gonfia(p,.22),-.1,.05+.0035*(len(todo)%7),'Lastrico chiaro')
            h = max(terreno(*q) for q in p)+max(1.25,tall+(0. if whole and nobile else rng.uniform(-.34,.34)))
            todo.append((p,h,nobile and whole))
    for p,h,_ in todo:
        segna(p,h)
    tint = None
    for p,h,nobile in todo:
        x, d = centro(p)
        tint = rng.choice([t for t in toni if t != tint])
        casa(Frame('Isolati %02d • case'%(int((d+70.)/6.))),p,h,rng,tint,d < -25.,False if nobile else None,nobile)
        houses += 1
    print('CASE',houses,flush=True)


def gonfia(loop, t):
    """An outline moved outwards by t metres."""
    lines = lati(loop)
    wide = [(-1e3,-1e3),(1e3,-1e3),(1e3,1e3),(-1e3,1e3)]
    for u,v,c in lines:
        wide = taglia(wide,-u,-v,t-c)
    return wide


def near_piazza(x, d):
    """The row in front of the cathedral square stays low, so the square can be seen."""
    x0, d0, turn = duomo_at
    a = radians(turn)
    u, v = (x-x0)*cos(a)+(d-d0)*sin(a), (d-d0)*cos(a)-(x-x0)*sin(a)
    return -7.5 < u < 6.5 and -15.5 < v < -8.


def palazzo_zanca(rng):
    """The town hall at the end of the avenue: a long classical block with corner pavilions."""
    x, d = sul_viale(4.4,-5.1)
    f = Frame('Palazzo Zanca',x,d,0.,giro)
    w, l, h = 6.3, 3.2, 1.95
    blocco_classico(f,w,l,h,rng,'Avorio')
    segna([mondo(f,*p) for p in rettangolo(w,l)],h)
    riserva([mondo(f,*p) for p in rettangolo(w+1.6,l+1.4)])


def blocco_classico(f, w, l, h, rng, tono, avancorpi=(-1,0,1), tetto_mat='Coppi vecchi', piani=2):
    """A public palace: rusticated ground floor, tall windows between pilasters, balustrade and a low roof."""
    muro_mat = 'Intonaco '+tono
    prisma(f,rettangolo(w,l),-.3,h,muro_mat,'Graniglia')
    for x,ww,dd in ((-w*.5+.55,1.2,.12),(0.,1.9,.18),(w*.5-.55,1.2,.12)):
        prisma(f,rettangolo(ww,l+2*dd,x),-.3,h+.12,muro_mat,'Graniglia')
    for d,s in ((-l*.5,0.),(l*.5,180.)):
        g = f.child(0.,d,0.,s)
        for i in range(5):
            g.box(0.,-.012,.1+.13*i,w,.03,.1,'Pietra chiara')
        g.box(0.,-.04,.74,w+.06,.1,.06,'Marmo')
        g.box(0.,-.06,h-.03,w+.1,.16,.08,'Marmo')
        n = int(w/.46)
        for i in range(n):
            u = w*((i+.5)/n-.5)
            arco(g.child(u,-.02,.06),.22,.34,.11,.035,'Marmo',vetro(rng),6)
            out = -.18 if abs(u) < .95 else -.12 if abs(u) > w*.5-1.15 else 0.
            k = g.child(u,out)
            finestra(k,0.,.92,.2,.44,rng,'Marmo','Persiana verde',True,True)
            g.box(u+w/n*.5,out-.025,1.3,.07,.06,1.04,'Marmo')
    for s in (-1,1):
        g = f.child(s*w*.5,0.,0.,90.*s)
        n = max(2,int(l/.5))
        g.box(0.,-.04,.74,l+.06,.1,.06,'Marmo')
        g.box(0.,-.06,h-.03,l+.1,.16,.08,'Marmo')
        for i in range(n):
            u = l*((i+.5)/n-.5)
            arco(g.child(u,-.01,.06),.22,.34,.11,.035,'Marmo',vetro(rng),6)
            finestra(g,u,.92,.2,.44,rng,'Marmo','Persiana verde',True,True)
    tetto(f,rettangolo(w-.5,l-.5),h+.02,.3,(),tetto_mat,.05)
    balaustra(f,[(-w*.5+1.2,-l*.5-.02),(-.98,-l*.5-.02)],h+.02,.2)
    balaustra(f,[(.98,-l*.5-.02),(w*.5-1.2,-l*.5-.02)],h+.02,.2)


def teatro_vittorio(rng):
    """The Vittorio Emanuele theatre on the other side of the avenue."""
    x, d = sul_viale(6.4,-11.6)
    f = Frame('Teatro Vittorio Emanuele',x,d,0.,giro+180.)
    w, l, h = 4.6, 5.2, 1.7
    prisma(f,rettangolo(w,l),-.3,h,'Intonaco Panna','Graniglia')
    prisma(f,rettangolo(w-1.1,l-1.2,0.,.3),h,h+.7,'Intonaco Panna')
    tetto(f,rettangolo(w-1.1,l-1.2,0.,.3),h+.7,.34,(),'Coppi rossi',.12)
    for s in range(4):
        ww, ll = (w,l) if s%2 == 0 else (l,w)
        g = f.child(0.,0.,0.,90.*s).child(0.,-ll*.5)
        g.box(0.,-.05,h-.03,ww+.1,.14,.08,'Marmo')
        g.box(0.,-.03,.86,ww+.04,.08,.05,'Marmo')
        n = int(ww/.56)
        for i in range(n):
            u = ww*((i+.5)/n-.5)
            arco(g.child(u,-.01,.05),.28,.42,.14,.04,'Marmo',vetri[(4,5,3)[i%3]],7)
            finestra(g,u,1.,.22,.42,rng,'Marmo','Persiana bruna',True,True)
    segna([mondo(f,*p) for p in rettangolo(w,l)],h+.4)
    riserva([mondo(f,*p) for p in rettangolo(w+1.2,l+1.2)])


def prefettura(rng):
    """The government palace on the northern promenade and Montorsoli's Neptune, who looks to the city."""
    p = min(porto,key=lambda q: abs(q[0]+11.2))
    x, d = accanto(p,5.7)
    a = degrees(p[2])
    f = Frame('Palazzo del Governo',x,d,0.,a)
    blocco_classico(f,5.6,2.8,1.9,rng,'Miele')
    segna([mondo(f,*q) for q in rettangolo(5.6,2.8)],1.9)
    riserva([mondo(f,*q) for q in rettangolo(7.2,4.2)])
    x, d = accanto(min(porto,key=lambda q: abs(q[0]+7.4)),2.2)
    g = Frame('Fontana del Nettuno',x,d,.02)
    g.box(0.,0.,.02,2.6,1.9,.05,'Lastrico chiaro')
    tornio(g,[(.0,.72),(.16,.72),(.2,.76),(.24,.76),(.24,.66),(.16,.64)],'Marmo',8,lid=False)
    tornio(g,[(.17,.66),(.18,.66)],'Acqua di fontana',8)
    tornio(g,[(.1,.3),(.62,.26),(.66,.32),(.72,.32)],'Marmo',8)
    figura(g.child(0.,0.,.72),.78,'Marmo')
    g.tube((.12,-.1,.8),(.16,-.12,1.62),.015,'Bronzo',n=4)
    for s in (-1,1):
        g.lump(s*.48,-.1,.34,.16,.1,.14,'Marmo',n=7)
        g.tube((s*.48,-.1,.42),(s*.56,-.14,.68),.05,'Marmo',.03,n=6)


def villa_mazzini(rng):
    """The old public garden behind the promenade."""
    p = min(porto,key=lambda q: abs(q[0]+16.4))
    x, d = accanto(p,6.2)
    a = degrees(p[2])
    f = Frame('Villa Mazzini',x,d,0.,a)
    loop = rettangolo(5.6,4.4)
    prisma(f,loop,-.1,.1,'Pietra chiara','Prato')
    riserva([mondo(f,*q) for q in rettangolo(6.8,5.6)])
    f.box(0.,0.,.108,.5,4.3,.02,'Ghiaia')
    f.box(0.,0.,.11,5.5,.5,.02,'Ghiaia')
    for i in range(10):
        u, v = rng.uniform(-2.4,2.4), rng.uniform(-1.8,1.8)
        if abs(u) > .45 and abs(v) > .45:
            if rng.random() < .35:
                palma(f.child(u,v,.1),rng.uniform(1.3,1.7),rng,False)
            else:
                albero(f.child(u,v,.1),'Garden trunks • Villa Mazzini','Ficus',rng.uniform(1.1,1.5),rng.uniform(.6,.8),rng,7)
    tornio(f,[(.1,.5),(.24,.5),(.26,.44)],'Marmo',12)
    tornio(f,[(.24,.42),(.25,.42)],'Acqua di fontana',12)


def dogana(rng):
    """The Liberty customs house at the root of the sickle."""
    p = min(porto,key=lambda q: abs(q[0]-9.9))
    x, d = accanto(p,5.0)
    f = Frame('Palazzo della Dogana',x,d,0.,degrees(p[2]))
    blocco_classico(f,5.4,2.4,1.55,rng,'Paglia')
    for s in (-1,1):
        g = f.child(s*2.2,0.,1.6)
        tornio(g,[(0.,.46),(.3,.46),(.34,.52),(.4,.5)],'Intonaco Paglia',8)
        tornio(g,[(.4,.48),(.62,.4),(.82,.22),(.94,.05)],'Verde scuro',8)
    segna([mondo(f,*q) for q in rettangolo(5.4,2.4)],1.6)
    riserva([mondo(f,*q) for q in rettangolo(6.8,3.8)])


def montalto(rng):
    """The sanctuary of Montalto on its hill, white with two pointed towers."""
    x, d = 14.4, -50.9
    z = terreno(x,d)
    f = Frame('Santuario di Montalto',x,d,z,-14.)
    f.box(0.,1.,-.2,5.4,5.6,.5,'Pietra')
    w, l, h = 2.3, 4.2, 1.9
    prisma(f,rettangolo(w,l,0.,l*.5),0.,h,'Calce')
    tetto(f,rettangolo(w,l,0.,l*.5),h,.62,(0,2),'Coppi rossi',.08)
    f.face([(-w*.5,0.,h),(w*.5,0.,h),(0.,0.,h+.62*w*.5+.03)],'Calce')
    for s in (-1,1):
        g = f.child(s*(w*.5+.28),.3)
        g.box(0.,0.,1.3,.66,.66,2.6,'Calce')
        for z in (.9,1.75,2.58):
            g.box(0.,0.,z,.76,.76,.06,'Pietra dorata')
        for a in (0.,90.,-90.):
            k = g.child(0.,0.,0.,a).child(0.,-.33)
            arco(k.child(0.,0.,1.9),.24,.36,.16,.03,'Pietra dorata','Ombra',7,acuto=True)
            arco(k.child(0.,0.,1.05),.18,.34,.12,.025,'Pietra dorata',vetri[2],6,acuto=True)
        tornio(g.child(0.,0.,2.6),[(0.,.46),(1.25,.02)],'Pietra dorata',4,pi/4)
        g.tube((0.,0.,3.8),(0.,0.,4.06),.012,'Ghisa',n=4)
        g.box(0.,0.,3.98,.12,.02,.02,'Ghisa')
        for a in (45.,135.,225.,315.):
            k = g.child(.31*sqrt(2)*cos(radians(a)),.31*sqrt(2)*sin(radians(a)),2.6)
            tornio(k,[(0.,.07),(.34,.005)],'Pietra dorata',4,pi/4)
    arco(f.child(0.,-.01),.5,.62,.34,.07,'Pietra dorata','Porta',8,acuto=True)
    ring = [(.3*cos(2*pi*i/16),1.62+.3*sin(2*pi*i/16)) for i in range(16)]
    f.face([(u,-.012,z) for u,z in ring],vetri[5])
    for (p,q),(r,s) in zip(ring,ring[1:]+ring[:1]):
        f.beam((p,-.02,q),(r,-.02,s),.05,.05,'Pietra dorata')
    for s in (-1,1):
        arco(f.child(s*.72,-.01,.0),.28,.42,.18,.05,'Pietra dorata','Porta',7,acuto=True)
        g = f.child(s*w*.5,0.,0.,90.*s)
        for i in range(4):
            arco(g.child(s*(.7+.95*i),0.,.7),.22,.5,.16,.035,'Pietra dorata',vetri[(3,4,2,5)[i]],6,acuto=True)
    balaustra(f,[(-2.6,3.6),(-2.6,-1.7),(2.6,-1.7),(2.6,3.6)],.05)
    segna([mondo(f,*p) for p in rettangolo(3.4,4.2,0.,2.)],z+2.2)
    f.light('Montalto',(-.4,-1.5,.3),26.,.2,'ffd9a4',(0.,0.,1.8))


def strada_in_collina(rng):
    """The upper ring road with its parapet and lamps, and a belvedere in the bend above the avenue."""
    line = anello
    f, g = Frame('Circonvallazione'), Frame('Circonvallazione • parapetto')
    nastro(f,line,-.95,.95,.05,'Asfalto')
    nastro(f,line,-1.3,-.95,.075,'Lastrico chiaro')
    nastro(f,line,.95,1.3,.075,'Lastrico chiaro')
    # Give both pavements a kerb and an outer face. The verge is cut down
    # beneath the bend, so the gaps between flat ribbons exposed unlit grass.
    for p, q in zip(line,line[1:]):
        for side in (-1.,1.):
            for r, bottom in ((.95,.05),(1.3,-.24)):
                (x,d),(y,e) = accanto(p,side*r),accanto(q,side*r)
                h, k = terreno(x,d),terreno(y,e)
                edge = [(x,d,h+bottom),(y,e,k+bottom),(y,e,k+.075),(x,d,h+.075)]
                outside = side if r > 1. else -side
                f.face(edge if outside > 0. else edge[::-1],'Pietra')
    for i in range(2,len(line)-3,2):
        nastro(f,line[i:i+2],-.02,.02,.058,'Smalto')
    bx, bd_, _ = belvedere
    for i in range(6,len(line)-8,2):
        p, q = line[i], line[i+2]
        for s in (-1.36,1.36):
            (x,d), (y,e) = accanto(p,s), accanto(q,s)
            mx, md = (x+y)*.5, (d+e)*.5
            if lontano(viale,mx,md) < 1.9 or not in_quadro(x,d,1.) or (s < 0. and hypot(mx-bx,md-bd_) < 1.5):
                continue
            z0, z1 = terreno(x,d)+.05, terreno(y,e)+.05
            if s < 0.:
                g.beam((x,d,z0+.1),(y,e,z1+.1),.1,.32,'Pietra')
                g.beam((x,d,z0+.28),(y,e,z1+.28),.14,.05,'Marmo')
            else:
                g.beam((x,d,z0+.04),(y,e,z1+.04),.12,.2,'Pietra')
    for k,i in enumerate(range(16,len(line)-16,9)):
        x, d = accanto(line[i],1.14)
        if in_quadro(x,d,1.,0.) and lontano(viale,x,d) > 2.2:
            lampione(f.child(x,d,terreno(x,d)+.07),1.05,1,watt=13.)
    for i in range(11):
        p = line[rng.randrange(20,len(line)-20)]
        s = rng.choice((-1,1))
        x, d = accanto(p,.45*s)
        if in_quadro(x,d):
            auto(f.child(x,d,terreno(x,d)+.06,degrees(p[2])+(0. if s > 0 else 180.)),.66,rng.choice(vernici),i == 2)
    # The belvedere: a half-round terrace, benches, a telescope and people looking at the harbour.
    z = terreno(bx,bd_)+.12
    h = Frame('Belvedere',bx,bd_,z)
    arc = [(1.55*cos(pi*(1.-i/12)),.05+1.35*sin(pi*(1.-i/12))) for i in range(13)]
    prisma(h,arc[::-1]+[(-1.55,-.5),(1.55,-.5)],-1.6,0.,'Pietra','Lastrico chiaro')
    balaustra(h,[arc[k] for k in range(0,13,2)][::-1],.0,.27)
    for u in (-.75,.75):
        panchina(h.child(u,-.02,0.,0.),.5)
    h.tube((0.,.9,0.),(0.,.9,.22),.03,'Ghisa',n=6)
    h.tube((-.1,.82,.27),(.1,1.02,.31),.045,'Verde scuro',.055,n=8)
    gente('Belvedere • Persone',[(bx-.95,bd_+.55,z,2),(bx-.3,bd_+.95,z,1),(bx+.55,bd_+.85,z,2),(bx+1.05,bd_+.25,z,1),(bx+.1,bd_+.2,z,2)],rng,.33)


def colline(rng):
    """Dry-stone terraces with lemon trees below Cristo Re, steps up to the temple, and villas in their gardens."""
    w = Frame('Colline • muretti')
    tx, td, _ = tempio
    # What is left of the castle of Matagrifone holds up the hilltop.
    for k,(r,a0,a1,h) in enumerate(((2.86,-206.,26.,.62),(3.95,-196.,-6.,.2),(4.85,-186.,-52.,.2))):
        n = round((a1-a0)/9.)
        for i in range(n):
            p, q = [(tx+.1+r*cos(radians(a0+(a1-a0)*t/n)),td+r*sin(radians(a0+(a1-a0)*t/n))) for t in (i,i+1)]
            if k and (abs((p[0]+q[0])*.5-tx-.1) < .62 or lontano(anello,*p) < 1.6 or lontano(viale,*p) < 2.1):
                continue
            if not k and abs((p[0]+q[0])*.5-tx-.1) < .62 and p[1] < td:
                continue
            z0, z1 = terreno(*p), terreno(*q)
            if k:
                w.beam((*p,z0+h*.3),(*q,z1+h*.3),.13,h*1.5,'Pietra dorata')
            else:
                zt = terreno(tx,td)-.02
                g, l = muro(w,p,q)
                g.box(0.,.06,(zt-1.3)*.5+.65,l+.05,.2,zt+1.3-.2+.016*(i%2),'Pietra dorata')
                g.box(0.,.03,zt+.04,l+.07,.26,.07,'Pietra chiara')
                if i%3 == 1:
                    g.box(0.,-.06,(zt-.9)*.5+.3,.16,.16,zt-.2,'Pietra dorata')
    # The long stair climbs from the ring road to the door.
    s = Frame('Colline • scalinata')
    steps = 26
    d0, d1 = td-2.75, td-9.7
    for i in range(steps):
        d = d0+(d1-d0)*(i+.5)/steps
        if lontano(anello,tx+.1,d) < 1.35:
            break
        passo = (d0-d1)/steps
        alto, basso = [max(terreno(tx+.1+e*.6,d+v*passo) for e in (-1,-.5,0,.5,1)) for v in (.5,-.5)]
        z = (alto+basso)*.5
        s.box(tx+.1,d,z-.03,1.,passo+.03,.22,'Marmo' if i%6 else 'Lastrico chiaro')
        for e in (-1,1):
            s.beam((tx+.1+e*.56,d+passo*.52,alto+.03),(tx+.1+e*.56,d-passo*.52,basso+.03),.12,.34,'Pietra chiara')
    # Villas on the slopes.
    ville = []
    for k,(x,d,b,l,turn,h,tone,flat) in enumerate(((-12.7,-50.6,2.9,2.3,14.,1.35,'Rosa antico',False),(-17.9,-52.7,3.,2.4,-8.,1.5,'Paglia',False),(-22.6,-53.4,2.6,2.2,6.,1.4,'Avorio',True),
                                                   (-10.6,-60.2,2.8,2.2,8.,1.35,'Panna',False),(-17.2,-60.9,3.1,2.4,-4.,1.4,'Corallo',False),(-23.4,-61.6,2.8,2.4,4.,1.4,'Miele',False),
                                                   (9.6,-60.4,2.8,2.3,-6.,1.4,'Albicocca',False),(19.4,-55.2,2.6,2.2,-10.,1.4,'Paglia',False),(16.2,-61.8,2.9,2.3,-12.,1.4,'Avorio',True),(22.6,-61.4,2.7,2.3,8.,1.35,'Rosa antico',False))):
        f = Frame('Ville • case')
        g = f.child(x,d,0.,turn)
        loop = [mondo(g,*p) for p in rettangolo(b,l)]
        if not in_quadro(x,d,1.):
            continue
        z = max(terreno(*p) for p in loop)
        segna(loop,z+h)
        ville.append((loop,z+h,tone,flat,x,d,turn,b,l))
    for loop,top,tone,flat,x,d,turn,b,l in ville:
        casa(Frame('Ville • case'),loop,top,rng,'Intonaco '+tone,True,flat,not flat)
        g = Frame('Ville • giardini',x,d,0.,turn)
        for e in (-1,1):
            u, v = e*(b*.5+.62), -.3*e
            p = mondo(g,u,v)
            if lontano(anello,*p) > 1.7:
                (palma if rng.random() < .55 else lambda f,h,r: albero(f,'Garden trunks • ville','Ficus',h,.6,r,6))(Frame('Ville • alberi',*p,terreno(*p)),rng.uniform(1.2,1.6),rng)
    return ville


def verde(rng):
    """Pines, cypresses, lemons and southern scrub on the hills and in the corners of the picture."""
    trees, cover = Frame('Colline • alberi'), Frame('Hillside scrub • macchia')
    presi = []
    tx, td, _ = tempio
    def posto(x, d, r):
        if not in_quadro(x,d,1.,1.) or lontano(viale,x,d) < 2.1+r*.5 or lontano(anello,x,d) < 1.42+r*.45:
            return False
        if any(hypot(x-a,d-b) < r+q for a,b,q in presi) or altezza(x,d) > -5.:
            return False
        presi.append((x,d,r))
        return True
    presi += [(tx,td,2.95),(tx+2.7,td+.9,1.),(tx+.1,td-3.4,.8),(tx+.1,td-4.6,.8),(tx+.1,td-5.8,.8),(tx+.1,td-7.,.8),(tx+.1,td-8.2,.8),(14.4,-49.6,3.1),(belvedere[0],belvedere[1]+.3,1.7)]
    # Lemons in rows on the terraces, prickly pears and agaves along their walls.
    for r,step in ((3.45,.9),(4.4,.88),(5.25,.86)):
        n = int(pi*1.05*r/step)
        for i in range(n):
            a = radians(-190.+190.*(i+.5)/n)
            x, d = tx+.1+r*cos(a), td+r*sin(a)
            if rilievo(x,d) > .3 and posto(x,d,.3):
                k = rng.random()
                g = trees.child(x,d,terreno(x,d))
                if k < .62:
                    albero(g,'Orchards • limoni','Ficus',.72,.4,rng,5,.8)
                    c = g.child(name='Terrace flowers • limoni')
                    for j in range(7):
                        b, q = 2.4*j, rng.uniform(.24,.36)
                        c.lump(q*cos(b),q*sin(b),.55+.1*rng.uniform(-1.4,1.8),.04,.04,.048,'Giallo',n=5,bands=3)
                elif k < .82:
                    fico_dindia(g,rng.uniform(.5,.66),rng)
                else:
                    agave(g,rng.uniform(.28,.38),rng,rng.random() < .35)
    for _ in range(2600):
        x, d = rng.uniform(-24.5,24.5), rng.uniform(-66.,-36.)
        z = rilievo(x,d)
        if z < .3 and d > -54.5:
            continue
        if in_giro(davanti,x,d) and x > -8.:
            continue
        k = rng.random()
        g = trees.child(x,d,terreno(x,d))
        vicino = hypot(x-tx,d-td) < 6.4
        if k < .2 and not vicino:
            if posto(x,d,.62):
                pino(g,rng.uniform(1.6,2.2),rng)
        elif k < .34 and not vicino:
            if posto(x,d,.26):
                cipresso(g,rng.uniform(1.2,1.8),rng)
        elif k < .5 and not vicino:
            if posto(x,d,.42):
                albero(g,'Olive crowns • colline','Olivo',rng.uniform(.8,1.05),rng.uniform(.48,.6),rng,6)
        elif k < .66 and not vicino:
            if posto(x,d,.4):
                albero(g,'Garden trunks • colline','Ficus',rng.uniform(.85,1.15),rng.uniform(.46,.6),rng,6)
        elif k < .76:
            if posto(x,d,.24):
                agave(g,rng.uniform(.24,.36),rng,rng.random() < .2)
        elif k < .84:
            if posto(x,d,.34):
                fico_dindia(g,rng.uniform(.5,.7),rng)
        else:
            if posto(x,d,.2):
                cespuglio(g,rng.uniform(.2,.32),rng,rng.choice((None,None,0,1,2)))
    print('VERDE',len(presi),flush=True)
    # Beds of flowers, agaves and prickly pears between the viewer and the belvedere, low enough to look over.
    for _ in range(900):
        x, d = rng.uniform(-8.6,-1.),rng.uniform(-62.5,-56.)
        if not posto(x,d,.23):
            continue
        g, k = trees.child(x,d,terreno(x,d)), rng.random()
        if k < .2:
            agave(g,rng.uniform(.26,.38),rng,rng.random() < .3)
        elif k < .34:
            fico_dindia(g,rng.uniform(.5,.62),rng)
        else:
            cespuglio(g,rng.uniform(.22,.34),rng,rng.choice((None,0,0,1,2,3)))
    # Dry grass, stones and yellow broom, painted into the slope.
    for _ in range(5200):
        x, d = rng.uniform(-25.,25.), rng.uniform(-68.,-37.)
        z = rilievo(x,d)-.12
        if z < .06 or not in_quadro(x,d,1.,1.2) or lontano(anello,x,d) < 1.4 or lontano(viale,x,d) < 1.85 or altezza(x,d) > -5. or hypot(x-tx,d-td) < 2.9:
            continue
        k = rng.random()
        r = rng.uniform(.04,.13)
        if k < .3:
            cover.lump(x,d,z,r*1.3,r,r*.5,rng.choice(('Olivo 3','Olivo 4','Pino 4','Pino 5')),rng,n=5,bands=2)
        elif k < .42:
            cover.lump(x,d,z,r*.8,r*.7,r*.45,rng.choice(('Pietra dorata','Scogliera','Pietra')),rng,n=5,bands=2)
        elif k < .5:
            cover.lump(x,d,z,r*.9,r*.9,r*.6,'Giallo' if rng.random() < .7 else 'Fiore 1',rng,n=5,bands=2)
        else:
            for j in range(3):
                a = rng.uniform(0.,6.3)
                leaf(cover,(x,d,z),r*1.6,r*.35,a,r*1.2,rng.choice(('Pino 4','Pino 5','Pino 6','Olivo 4')))


def vie_minori(rng):
    """Trees, cars and people in the streets between the blocks, and the garden beside the cathedral."""
    f, t = Frame('Vie • auto'), Frame('Vie • alberi')
    x0, d0, turn = duomo_at
    g = Frame('Duomo di Messina',x0,d0,0.,turn)
    spots, presi = [], []
    def posto(x, d, r):
        if altezza(x,d) > -5. or any(altezza(x+a,d+b) > -5. for a,b in ((r,0.),(-r,0.),(0.,r),(0.,-r))) or not in_quadro(x,d,1.,.3):
            return False
        if any(hypot(x-a,d-b) < r+q for a,b,q in presi) or rilievo(x,d) > .1 or d > riva(x)-3.6 or lontano(viale,x,d) < 2.1 or lontano(strada,x,d) < 1.75 or (x > 11. and d > -22.):
            return False
        presi.append((x,d,r))
        return True
    for v in (-.2,1.1,2.4,3.7,5.,6.3,7.6,8.9):
        for u in (3.35,-3.35):
            x, d = mondo(g,u,v+.4)
            if posto(x,d,.4):
                (palma(t.child(x,d,.0),rng.uniform(1.3,1.6),rng,False) if int(v*10)%3 else albero(t.child(x,d,0.),'Courtyard trees • Duomo','Ficus',1.15,.6,rng,6))
    for _ in range(900):
        x, d = rng.uniform(-23.,23.), rng.uniform(-57.,-24.)
        k = rng.random()
        if in_giro(riservati[0],x,d):
            continue
        if k < .34:
            if visto(x,d,.9) and posto(x,d,.42):
                albero(t.child(x,d,0.),'Courtyard trees • vie',rng.choice(('Ficus','Tiglio')),rng.uniform(.95,1.2),rng.uniform(.46,.58),rng,5)
        elif k < .74:
            if visto(x,d,.3) and posto(x,d,.36):
                auto(f.child(x,d,.02,giro+90.+rng.choice((0.,180.))),.6,rng.choice(vernici),rng.random() < .18)
        elif visto(x,d,.3) and posto(x,d,.2):
            spots.append((x,d,.02,rng.choice((1,2,2,3))))
    gente('Vie • Persone',spots,rng,.32)


# --- The strait ------------------------------------------------------------------------------

def acqua():
    """Deep water with the pale streaks of the tidal current, shallows along the beach, wakes and the light of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0a3e5e')
    ramp.color_ramp.elements[1].color = color('197899')
    out = ramp.outputs[0]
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
    for label,tone in (('Secca','45c4ba'),('Corrente','62b5c6')):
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
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.6
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The sun sets on one side and rises on the other. Each has a path of its own.
    parts = []
    for label,share in (('Tramonto',dict(evening=1.4,dusk=.16)),('Alba',dict(dawn=.8))):
        node = math('MULTIPLY',field(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    sun = math('ADD',*parts).outputs[0]
    link(math('MULTIPLY',sun,grain((2.4,2.4,1.),.5,.67)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(math('MULTIPLY',field('Schiuma'),grain((5.2,5.2,1.),.2,.6)).outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    fields = {'Schiuma':[],'Secca':[],'Corrente':[],'Tramonto':[],'Alba':[]}
    esterno = [accanto(p,-mezza(i)-.75) for i,p in enumerate(falce) if i > 3]
    interno = [accanto(p,mezza(i)) for i,p in enumerate(falce) if i > 3]
    recinto = esterno+interno[::-1]
    capo = [(d,x) for x,d in peloro]
    def onda(i, j):
        # Behind the horizon line the sea falls away with the painted one, for the tabs that look over it.
        d = -23.+(orizzonte+23.)*(j/180.) if j <= 180 else orizzonte+16.*((j-180)/20.)**1.25
        half = 33.+.42*max(0.,d)
        # End each water row beneath the beach at Faro. Without this cut the
        # grid reappears from behind the low headland on the outer tabs.
        # Behind the point, stay in the channel. Widening the grid there
        # carries the shadow under the beach back out to sea at full tilt.
        overlap = .85-.96*liscia((d-27.)/3.2)
        left = max(-half,interpola(capo,min(d,orizzonte))-overlap)
        x = left+(half-left)*i/220.
        roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        froth = 0.
        for _,a,b,yaw,l,power in rotte:
            c, s = cos(radians(yaw)), sin(radians(yaw))
            back, side = -((x-a)*c+(d-b)*s)-.2*l, abs((d-b)*c-(x-a)*s)
            if back > -.6*l and side < 2.*l:
                k = max(0.,back)
                rim = exp(-((side-.13*l-.23*k)/(.13+.03*k))**2)*(back > 0. or side > .1*l)
                wash = exp(-(side/(.11*l+.062*k))**2)*(back > 0.)*(.82+.18*sin(5.*k+roll))
                froth = max(froth,power*(rim+wash)*exp(-k/(2.1*l+1.3)))
        beach = lontano(esterno,x,d)
        sea_side = d > 0. or x < -5.2 or x > 16.8
        surf_line = (exp(-((beach-.55-.1*sin(1.9*x+.8*d))/.12)**2)+.5*exp(-((beach-1.05-.16*sin(1.3*x+.7*d))/.14)**2))*sea_side*(beach < 3.)
        round_fort = hypot(x-punta[0],d-punta[1])
        froth = max(froth,.8*surf_line*(round_fort > 3.),.9*exp(-((round_fort-3.45-.06*sin(9.*atan2(d-punta[1],x-punta[0])))/.13)**2))
        shore = lontano(peloro[:-1],x,d) if x < -7. and d > 5. else 50.
        froth = max(froth,.52*exp(-((shore-.38-.06*roll)/.14)**2))
        # The current runs through the narrows in long threads that bend round the point.
        strait = liscia((d-6.)/9.)*(1.-.0*x) if x > -6. else liscia((d+9.)/9.)
        bend = .36*x+2.2*exp(-((x+3.)/7.)**2)
        thread = (.5+.5*sin(.95*(d-bend)+.8*sin(.21*x+.6)))*(.5+.5*cos(.23*(d-bend)-.31*x+1.2))
        u = x*lens.scale(d)
        away = min(1.,max(0.,(d-6.)/22.))
        fields['Schiuma'].append(min(1.,froth))
        fields['Secca'].append(min(1.,.85*exp(-max(0.,beach-.5)/1.1)*sea_side+.4*exp(-max(0.,round_fort-3.)/.8)+.87*exp(-shore/1.18)))
        fields['Corrente'].append(max(0.,min(.66,.6*thread*strait+.1*away+.06)))
        for label,place in (('Tramonto',sunset),('Alba',sunrise)):
            fields[label].append(exp(-((u-place)/(.55+.035*max(0.,orizzonte-d)))**2)*min(1.,max(0.,(d+6.)/16.)))
        z = .011*sin(.8*x+3.3*d+roll)+.007*cos(.947*x-5.2*d+.67*roll)+.02*fields['Schiuma'][-1]
        if d < riva(x)-1.2 or (in_giro(recinto,x,d) and beach > .9 and lontano(interno,x,d) > .9):
            z -= 2.4                    # below the ground
        return xyz(x,d,(mare if d <= orizzonte else min(mare,aperto.base(d)+.03))+z)
    ob = grid_mesh('Stretto di Messina',220,200,onda,'Fjord')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


# --- The far shores and the horizon ------------------------------------------------------------

peloro = [(-62.,2.),(-34.,5.4),(-25.,8.6),(-20.4,12.4),(-16.6,16.6),(-13.,20.8),(-10.4,24.6),(-8.8,27.2),(-8.3,29.),(-9.,30.6),(-13.,33.),(-62.,33.4)]        # the low tip of Sicily
calabria = [(-6.3,31.6),(-5.,30.2),(-1.,29.),(4.,28.6),(9.,28.8),(14.,28.4),(20.,27.6),(28.,26.6),(60.,24.),(60.,42.8),(-1.,42.8),(-4.6,34.)]


def traliccio(f, h, w, mat, bande=None, braccio=0.):
    """A lattice pylon of the old power line across the strait."""
    livelli = [h*(1.-(1.-i/13.)**1.18) for i in range(14)]
    def mezzo(z):
        t = z/h
        return w*.5*((1.-t)**1.5*.86+.14)
    for k,(a,b) in enumerate(zip(livelli,livelli[1:])):
        tone = bande[(k//2)%2] if bande else mat
        p, q = mezzo(a), mezzo(b)
        corners = lambda r, z: [(-r,-r,z),(r,-r,z),(r,r,z),(-r,r,z)]
        low, up = corners(p,a), corners(q,b)
        for i in range(4):
            j = (i+1)%4
            f.tube(low[i],up[i],.034*h/4.,tone,n=4)
            f.tube(low[i],up[j],.018*h/4.,tone,n=3)
            f.tube(low[j],up[i],.018*h/4.,tone,n=3)
            f.tube(up[i],up[j],.018*h/4.,tone,n=3)
    if braccio:
        z = h*.93
        for s in (-1,1):
            f.tube((0.,0.,z+.05*h),(s*braccio,0.,z),.02*h/4.,bande[0] if bande else mat,n=3)
            f.tube((0.,0.,z-.03*h),(s*braccio,0.,z),.026*h/4.,bande[0] if bande else mat,n=3)
    f.lump(0.,0.,h+.02*h,.016*h,.016*h,.02*h,'Rossa di via',n=5,bands=2)
    f.lump(0.,-.03*h,h*.55,.014*h,.014*h,.018*h,'Rossa di via',n=5,bands=2)


def terra_lontana(site, loop, passo=.8):
    """Low ground inside an outline, on the receding level of the houses that stand on it, with a beach at the water."""
    f = Frame('Northern shore')
    ds = [p[1] for p in loop]
    n = ceil((max(ds)-min(ds))/passo)
    def tratto(d):
        xs = sorted(a+(d-b)*(c-a)/(e-b) for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]) if (b > d) != (e > d))
        return (xs[0],xs[-1]) if xs else None
    rows = [(min(ds)+(max(ds)-min(ds))*min(.9999,max(.0001,i/n))) for i in range(n+1)]
    for d,e in zip(rows,rows[1:]):
        p, q = tratto(d), tratto(e)
        if p and q:
            a, b = site.base(d)-.03, site.base(e)-.03
            f.face([(p[0],d,a),(p[1],d,a),(q[1],e,b),(q[0],e,b)],'Terra lontana')
    for a,b in zip(loop,loop[1:]+loop[:1]):
        n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/2.))
        for i in range(n):
            p, q = [(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in (i/n,(i+1)/n)]
            # Follow the falling sea level behind the horizon. The mainland
            # at Santa Trada lies below the harbour datum but above the sea.
            u, v = (q[1]-p[1]), -(q[0]-p[0])
            k = .28/hypot(u,v)
            skirt = [(x+u*k,d+v*k,min(aperto.base(d),site.base(d),mare)-.25) for x,d in (p,q)]
            f.face([*skirt,(*q,site.base(q[1])),(*p,site.base(p[1]))],'Sabbia lontana')


class Costa(bd.City):
    """A town of the kit with street lamps in proportion to its small houses."""
    def _lights(self):
        warm = bd._spark('ffb765',6.,self.haze,self.sky)
        for x,d,z in self._visible(self.sparks):
            if self.start < d < self.far and self.plots.fits(x,d,.08,.08):
                r = .04*self.size(d)**.5
                self.batch(d,'lamps').face([(x-r,d,z-r),(x+r,d,z-r),(x+r,d,z+r),(x-r,d,z+r)],warm)


def coste(rng):
    """Capo Peloro on the left and the shore of Calabria behind the strait, both built up along the water."""
    capo = Costa('Capo Peloro',61,street=.24,near=8.,far=33.,top=linea-.0035,level=-.72,turn=.5,shrink=.5,cell=(3.5,2.9),storey=.26,pitch=.21,haze=(.1,.3),start=4.)
    # The low tongue of land stays above the water until the horizon, then falls away with it.
    capo.base = lambda d: -.72-.17*liscia((d-8.)/20.) if d < orizzonte else min(-.89,lens.at(0.,linea-.0012*(d-orizzonte),d)[1])
    terra_lontana(capo,peloro)
    x, d = -9.4, 27.6
    p = Frame('Torre Faro • Pilone',x,d,-.8,24.)
    traliccio(p,3.9,1.,'Zinco',('Rosso lontano','Smalto lontano'),1.05)
    capo.reserve(x,d,1.2,1.2)
    f = Frame('Capo Peloro • Lago di Ganzirri')
    g = Frame('Capo Peloro • Faro',-12.2,27.4,-.75)
    tornio(g,[(0.,.16),(1.2,.11),(1.22,.17),(1.27,.17)],'Smalto lontano',10)
    tornio(g,[(1.27,.09),(1.42,.09)],'Lampada',8)
    tornio(g,[(1.42,.13),(1.52,.02)],'Nero',8)
    capo.reserve(-12.2,27.4,.8,.8)
    # One of the two salt lakes behind the beach.
    lago = [(-17.4+2.5*cos(2*pi*i/22),23.2+1.7*sin(2*pi*i/22)) for i in range(22)]
    f.face([(x,d,capo.base(d)+.015) for x,d in lago],'Lago')
    def tipo(x, d):
        n = sin(1.7*x+.6*d)+cos(.9*x-1.4*d)
        return 'old' if x > -14.6 or lontano(peloro[2:8],x,d) < 2.2 else 'villas' if n > -.5 else 'copse' if n > -1.2 else 'field'
    capo.fill(tipo,where=lambda x,d: all(in_giro(peloro,x+a,d+b) and not in_giro(lago,x+a,d+b) for a,b in ((.5,0.),(-.5,0.),(0.,.4),(0.,-.4))),fit=True,paving='9c9c74',lawn='768a4c',crops=('9da065','b3a870','86955a'),
              walls=('f4ead8','ecd6ae','e5b995','d9d2c4','eac7a8'),roofs=('b8674a','a35c43','c47d58'),roof=('flat','hip','flat'),old=('hip','hip','gable'),rise=.17,floors=(2,2,3),lamps=0,lit=.4,leafy=.9,cypress=.1,pines=.3)
    capo.stats()
    costa = Costa('Costa di Calabria',73,street=.2,near=28.,far=43.,top=linea-.0165,level=-.8,turn=.12,shrink=.66,cell=(2.6,2.1),storey=.215,pitch=.18,haze=(.18,.42),start=25.)
    terra_lontana(costa,calabria)
    def tipo(x, d):
        n = sin(1.3*x+.8*d)+cos(.7*x-1.9*d)
        return 'quarter' if (x > 12.5 or -1.4 < x < 6.4) and d < 36.5 else 'villas' if n > -.7 else 'copse'
    costa.fill(tipo,where=lambda x,d: all(in_giro(calabria,x+a,d+b) for a,b in ((.4,0.),(-.4,0.),(0.,-.3))),fit=True,paving='989a72',lawn='768a4c',crops=('9da065','b3a870','86955a'),
               walls=('f7eedd','f0d9ac','e8b48e','ddd6c8','eec5a4'),roofs=('b8674a','a35c43','c47d58','b8674a'),roof=('hip','flat','hip'),rise=.17,floors=(2,3,3,4),lamps=0,lit=.5,leafy=.8,cypress=.06,pines=.2,parks=.04)
    costa.stats()
    x, d = -5.5, 32.2
    p = Frame('Santa Trada • Pilone',x,d,costa.base(d),10.)
    p.box(0.,0.,-.16,1.08,1.08,.43,'Pietra chiara')
    traliccio(p,4.25,1.,'Zinco lontano',None,1.05)
    # Rock armour under the anchorage follows the two sides of the point.
    reef = Frame('Santa Trada • Scogliera')
    for a,b in zip(calabria,calabria[1:3]):
        nx, nd = b[1]-a[1], a[0]-b[0]
        steps = round(hypot(nx,nd)/.16)
        for i in range(steps):
            t, k = i/steps, rng.uniform(.16,.38)/hypot(nx,nd)
            u, v = a[0]-t*nd+nx*k, a[1]+t*nx+nd*k
            r = rng.uniform(.15,.3)
            reef.lump(u,v,min(mare,aperto.base(v))+.04,r,1.21*r,rng.uniform(.64,1.34)*r,
                      rng.choice(('Scogliera','Pietra','Pietra chiara')),rng,6,3)


def monti():
    """The long wall of Calabria: the slopes above Villa San Giovanni, the plateau, and Aspromonte behind."""
    def crest(*points):
        return [(u,(linea-top)*lens.rise) for u,top in points]
    foot = linea-.0125
    sk = lambda u: 0. if u < -5.2 else 2.6
    bd.mountains('Aspromonte',crest((-31.,.43),(-6.,.43),(-3.6,.4),(-.6,.3855),(3.,.3735),(6.,.3645),(8.4,.3525),(10.4,.3445),(12.8,.346),(15.6,.3575),(19.,.3695),(23.,.3795),(31.,.389)),
                 188.,foot,haze=.6,sky=.2,mist=.3,skirt=sk,seed=5,detail=.8,rock=('9a90a2','757089'),cover=('6a7a78','7f8a7c'),treeline=.75,rugged=.75)
    bd.mountains('Piani d Aspromonte',crest((-31.,.44),(-6.2,.44),(-5.2,.404),(-3.4,.3925),(-1.,.3885),(2.,.3895),(5.,.381),(8.,.3755),(11.,.374),(14.4,.378),(18.,.386),(23.,.3915),(31.,.396)),
                 160.,foot,haze=.4,sky=.13,mist=.34,skirt=sk,seed=9,detail=.8,rock=('a08d7c','7f7068'),cover=('5f7259','79845c'),treeline=.85,rugged=.65)
    bd.mountains('Colline di Villa San Giovanni',crest((-31.,.45),(-6.6,.45),(-5.8,.409),(-4.6,.3995),(-2.6,.3985),(0.,.4),(3.,.3985),(6.,.3945),(9.4,.394),(13.,.3965),(17.,.3995),(23.,.402),(31.,.404)),
                 132.,foot,haze=.2,sky=.06,skirt=sk,seed=14,detail=.8,lights=(80,-4.,23.),rock=('a88f70','88725a'),cover=('4f6a45','7d8a4e'),treeline=.95,rugged=.6)
    # The end of the Peloritani behind the cape.
    bd.mountains('Peloritani',crest((-31.,.367),(-26.,.3745),(-22.6,.3815),(-19.,.3915),(-16.,.4005),(-13.6,.407),(-12.,.414),(-11.,.43),(31.,.45)),
                 120.,linea-.002,haze=.2,skirt=lambda u: 0. if u > -11.5 else 2.6,seed=21,detail=.6,lights=(30,-23.,-14.),rock=('a88f70','88725a'),cover=('4f6a45','7d8a4e'),treeline=.95,rugged=.5)


def nubi():
    """A bank of cloud that leans on the summit of Aspromonte: flat below, billowing above."""
    def banco(name, u0, u1, low, high, d, seed, forza=1.):
        m, n = 150, 44
        T, V = np.meshgrid(np.linspace(0,1,m+1),np.linspace(0,1,n+1),indexing='ij')
        rise = (low-high)*lens.rise
        U = u0+(u1-u0)*T
        H = rise*V
        puffs = bd._fractal(U*.62+seed,H*1.05+seed*.3,seed,5,.56)
        fine = bd._fractal(U*1.9+seed,H*2.6,seed+3,4,.55)
        hull = np.sin(pi*T)**.55*(1.-.35*np.cos(2*pi*(1.6*T+.2*seed)))/1.35
        body = 1.05*hull-V*1.2+.42*puffs+.13*fine-.06
        share = np.clip(body/.62,0,1)
        share = share*share*(3-2*share)*np.clip(V/.16,0,1)**1.2*forza
        share[0], share[-1], share[:,-1] = 0., 0., 0.
        gu, gv = np.gradient(.55*puffs+.2*fine,U[:,0],H[0])
        normal = np.stack((-1.5*gu,np.ones_like(U)*.8,.55*V+.2-1.5*gv),-1)
        normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
        suns = bd._suns()
        sun = [np.clip(.6+.36*(normal@np.array(suns[p])),.1,1) for p in ('evening','dawn','day')]
        mat = bd._painted(name,.3,.35,(3.,.03),'f0e6e6')
        nt = mat.node_tree
        end = nt.nodes['Material Output'].inputs['Surface']
        shown, clear, cover = (nt.nodes.new('ShaderNode'+k) for k in ('MixShader','BsdfTransparent','Attribute'))
        cover.attribute_name = 'Cover'
        nt.links.new(cover.outputs['Fac'],shown.inputs[0])
        nt.links.new(clear.outputs[0],shown.inputs[1])
        nt.links.new(end.links[0].from_socket,shown.inputs[2])
        nt.links.new(shown.outputs[0],end)
        points = []
        for i in range(m+1):
            for j in range(n+1):
                x, z = lens.at(float(U[i,j]),low-float(H[i,j])/lens.rise,d)
                points.append(xyz(x,d,z))
        k = (np.arange(m)[:,None]*(n+1)+np.arange(n)[None,:]).ravel()
        ob = mesh('Valley • '+name,points,np.stack((k,k+n+1,k+n+2,k+1),1).tolist(),mat,True)
        ones = np.ones(U.shape)
        for label,kind,slot,data in (
                ('Sunlight','FLOAT_COLOR','color',np.stack((*sun,ones),-1)),('Tint','FLOAT_COLOR','color',np.stack((.86*ones,.8*ones,.82*ones,ones),-1)),
                ('Openness','FLOAT','value',.78+.3*V+.25*np.clip(puffs,-1,1)),('Mist','FLOAT','value',.3*ones),('Cover','FLOAT','value',share)):
            ob.data.attributes.new(label,kind,'POINT').data.foreach_set(slot,data.astype(np.float32).ravel())
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    banco('Nubi sull Aspromonte',7.6,17.2,.3535,.3205,176.,4,.86)
    banco('Nubi piu lontane',14.6,27.,.3665,.3445,182.,9,.7)


# -------------------------------------------------------------------------------------------------

surface('Sabbia lontana','cfc19e',.9)
surface('Terra lontana','949a68',.9,texture=('75854f',(1.4,1.4,1.4),.01))
surface('Rosso lontano','cf6a58',.6)
surface('Smalto lontano','eef0ee',.6)
surface('Zinco lontano','8d9aa8',.6)
surface('Acqua di fontana','6fb7c6',.12,.2)
surface('Lago','5f9dbb',.2,.2)
haze(['Pietra dorata','Sabbia','Scogliera','Lastrico','Banchina','Asfalto','Intonaco Panna','Intonaco Corallo','Intonaco Paglia','Intonaco Avorio','Intonaco Perla','Intonaco Rosa antico','Celeste','Giallo',
      'Zinco','Smalto','Blu','Rosso','Verde','Grigio ponte','Grigio navale','Pietra','Pietra chiara','Bastione','Bastione chiaro','Stucco','Prato','Ghisa','Arancio','Carena',*coppi],6.,40.,.24)
group('09  •  Stretto')
aperto = bd.water('Mar Tirreno',near=orizzonte-1.,far=112.,level=mare-.03,top=linea+.0004,deep='2a6680',haze=(.04,.4))
monti()
nubi()
coste(Random(1783))
acqua()
group('10  •  Madonna della Lettera')
stele()
forte(Random(1547))
terra_falce(Random(1548))
base_navale(Random(1549))
cittadella(Random(1680))
lanterna(Random(1555))
arsenale(Random(1556))
stazione(Random(1557))
group('11  •  Navi')
ancora_navi(Random(1571))
ormeggi(Random(1572))
darsena(Random(1573))
group('12  •  Duomo e Cristo Re')
suolo()
duomo(Random(1197))
campanile(Random(1933))
piazza_duomo(Random(1553))
cristo_re(Random(1937))
montalto(Random(1294))
group('13  •  Città')
x0, d0, turn = duomo_at
riserva([mondo(Frame('Duomo di Messina',x0,d0,0.,turn),*p) for p in ((-6.4,-8.9),(5.6,-8.9),(5.6,.5),(3.6,.8),(3.6,12.4),(-3.4,12.4),(-3.4,.8),(-6.4,.5))])
palazzo_zanca(Random(1914))
teatro_vittorio(Random(1852))
prefettura(Random(1920))
villa_mazzini(Random(1832))
dogana(Random(1915))
isolati(Random(1911))
lungomare(Random(1922))
piazzale(Random(1948))
corso(Random(1923))
strada_in_collina(Random(1925))
colline(Random(1926))
mercato(Random(1928))
vie_minori(Random(1927))
verde(Random(1924))
finish()

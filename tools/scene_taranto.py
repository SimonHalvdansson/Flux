"""Taranto. A grey destroyer leaves the Mar Piccolo through the open swing bridge and passes the Aragonese Castle, from above the Mar Grande looking north-north-east (bearing 30 degrees).

The canal runs up the picture, five to nine degrees to the left of the line of sight, with the castle and the old town on its left bank and the new town on its right.
The horizon is squeezed and keeps its true order from left to right: the steelworks (bearing 330), the Murge with Martina Franca (17), Punta Penna
with its bridge (52) and the naval arsenal (55 to 85). Heights are about 1:6.5 and the plan is squeezed much more. The shore of the new town really bends south beyond the
government palace. Here it bends towards the viewer, and Villa Peripato and Gio Ponti's cathedral stand much closer than they do.
The castle keeps its four round towers (San Cristoforo, the widest, at the mouth of the canal, then clockwise Bandiera, Annunziata and San Lorenzo)
and the pointed ravelin towards the Mar Grande. The arm of the bridge on the side of the old town turns 45 degrees, the other one 90.
The ship and her number are invented. Bearings, colours, the town hall, the churches, the mole and the streets are drawn from memory.
"""
from math import atan2, ceil, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_pantiles, city_parts, city_paving
from civic import tricolour
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 18., 2.
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
mare, sponda = -1.15, 29.2              # the promenades are at zero. The inland sea ends at this depth
linea = lens.see(0.,sponda,mare)[1]


# --- Materials -------------------------------------------------------------------------------

def conci(name, warm, cool, joint, height, long=2.3, blend=.6, gap=.05, stain=None):
    """Coursed stone on walls of any bearing: the rows are level, the joints follow the wall."""
    mat = surface(name,warm,.84,texture=(cool,(1.6,1.8,2.6),.012))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    place, cross, split, rise, uv, bond = [add('ShaderNode'+k) for k in ('NewGeometry','VectorMath','SeparateXYZ','SeparateXYZ','CombineXYZ','TexBrick')]
    cross.operation = 'CROSS_PRODUCT'
    link(place.outputs['True Normal'],cross.inputs[0])
    link(place.outputs['Position'],cross.inputs[1])
    link(cross.outputs[0],split.inputs[0])
    link(place.outputs['Position'],rise.inputs[0])
    link(split.outputs[2],uv.inputs[0])
    link(rise.outputs[2],uv.inputs[1])
    link(uv.outputs[0],bond.inputs[0])
    for slot,value in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(joint)),('Scale',1.),
                       ('Brick Width',long*height),('Row Height',height),('Mortar Size',gap*height),('Mortar Smooth',.7)):
        bond.inputs[slot].default_value = value
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = blend
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    out = body.outputs[0]
    if stain:
        # Weather: dark and green at the water, streaked by the rain above it.
        low, high, tone = stain
        size, noise, band, both, mix = [add('ShaderNode'+k) for k in ('VectorMath','TexNoise','MapRange','Math','MixRGB')]
        size.operation, both.operation = 'MULTIPLY', 'MULTIPLY'
        size.inputs[1].default_value = 2.6, 2.6, .5
        link(place.outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 3.
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = high, low
        link(rise.outputs[2],band.inputs[0])
        link(band.outputs[0],both.inputs[0])
        link(noise.outputs['Fac'],both.inputs[1])
        link(both.outputs[0],mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])


conci('Muro del castello','f0dcb0','d8bb86','a98d5e',.17,blend=.5,stain=(-1.3,.9,'7d6a48'))
conci('Muro interno','ecd9b2','d6bd8c','a98d5e',.17,blend=.5)
conci('Muraglia','dccba6','bda883','8d7a59',.19,blend=.6,stain=(-1.3,.2,'665b45'))
conci('Conci','d9d0bd','b9ae98','857b68',.21,blend=.6,stain=(-1.3,-.2,'5f5a4b'))
conci('Carparo','deb679','c1945a','93703f',.15,blend=.5)
conci('Tufo','ead9b6','d2ba8c','a68e62',.16,blend=.45)
conci('Mattone','b9704f','9a5640','cdb291',.075,2.6,.7,.09)
for name,tone,shade in (
        ('Pietra','e6d9bc','c6b38e'), ('Pietra chiara','f4ebd8','dbcdb1'), ('Pietra grigia','b9b4a8','918b7e'), ('Basolato','cdc4b2','aaa08d'), ('Basolato chiaro','e2d9c6','c2b69e'), ('Asfalto','6d6d73','515157'),
        ('Cemento','c9c4b9','9f998d'), ('Scoglio','b49d74','806c4b'), ('Scoglio chiaro','d0bd93','9d875c'), ('Scoglio bagnato','6d5e49','43382b'), ('Marmo','f8f4ea','ded5c6'),
        ('Prato','86a256','5f7f3d'), ('Prato secco','b3ac68','8c8649'), ('Ghiaia','dccba7','baa47f'), ('Corteccia','7d6550','534231'), ('Legno','98694a','6a4731'), ('Palo','6f5844','463728'),
        ('Cotto','ba694b','8f4934'), ('Cotto chiaro','cf9b79','a5774f'), ('Graniglia','d3c8b6','ada18d'), ('Guaina','939089','716d68'), ('Calce','f8f3e8','dfd6c4'), 
        ('Grigio navale','a9b3b9','929da4'), ('Grigio navale chiaro','b9c2c7','a1abb1'), ('Grigio ponte','68747d','525d66'), ('Ruggine','a8603f','7c432c'), ('Acciaio del ponte','b9cccb','93a9a9'), ('Acciaio in ombra','7f9596','647879')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Smalto','fcf9f1'), ('Rosso','c63b30'), ('Blu','2862a4'), ('Blu notte','22365c'), ('Celeste','7db3d2'), ('Verde','3a8560'), ('Verde scuro','2e5848'), ('Giallo','f1bd42'), ('Arancio','e8773a'),
        ('Nero','27282d'), ('Pelle','d99c72'), ('Pelle scura','a06a48'), ('Capelli','382921'), ('Gomma','2b2b30'), ('Rosa','de8196'), ('Lavanda','a193c4'), ('Turchese','45b1ad'), ('Porta','6c4732'),
        ('Persiana verde','4d7c5c'), ('Persiana bruna','7c5842'), ('Stucco','f6ecd6'), ('Ombra','453b33'), ('Vaso','c17b57'), ('Grigio scuro','343c43')):
    surface(name,tone,.55)
surface('Zinco','a5b1b8',.46,.2,('798790',(2.4,2.4,1.2),.006))
surface('Ghisa','2d3134',.42,.4)
surface('Inox','c9cfd1',.25,.7)
surface('Bronzo','6d6a4a',.4,.5,('4a5a4a',(5.,5.,5.),.004))
surface('Tavolato','b39c80',.8,texture=('8c755c',(5.,1.2,2.),.01))
surface('Bronzo antico','4f7668',.42,.45,('2f4c44',(6.,6.,6.),.004))
surface('Oro','e0a93c',.3,.6)
surface('Cristallo','304654',.2,.3)
surface('Lampada','ffd693',.32,glow=6.)
surface('Lampadina','ffe7b2',.32,glow=7.)
surface('Rossa di via','ff3a2c',.32,glow=6.)
surface('Verde di via','35e596',.32,glow=6.)
city_paving(material('Basolato chiaro'),.52,.36,radians(-9.))
city_paving(material('Basolato'),.6,.42,radians(-9.))


def luminoso(name, tone, rough, metal, glow, share):
    """A surface with a light of its own that follows the hours."""
    bs = surface(name,tone,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(glow)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',share.get(phase,0.),frame)


luminoso('Numeri','fdfaf2',.5,0.,'f4f2ea',dict(dawn=.18,day=.05,evening=.1,dusk=.3,night=.36))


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


borgo, vecchia = [], []                 # plaster of the new town, and the worn walls of the old one
for name,tone,shade,sotto,usura in (
        ('Panna','f8efd8','ddcdaa','d2bd95',.03), ('Paglia','f3dfaa','d2b87a','cdb68c',.04), ('Rosa antico','ecbfab','c79482','ceb398',.04), ('Perla','e2dfd4','bab4a7','c0ad8e',.03),
        ('Avorio','faf5e8','e0d6c0','cdbd9d',.03), ('Albicocca','f1cda4','cd9d72','d2b896',.04), ('Celestino','ccd9d9','a1b3b5','cfc09c',.04)):
    borgo.append('Intonaco '+name)
    intonaco(borgo[-1],tone,shade,sotto,usura)
for name,tone,shade,sotto,usura in (
        ('Tufo chiaro','ecdcb8','cdb688','b79f72',.1), ('Ocra','e2b56c','b88645','cdb58a',.1), ('Corallo','d49472','a96b4d','d3b893',.1), ('Calcina','f3ecdc','d5c9b0','c4b08a',.09),
        ('Miele','dba564','ad783c','d0b88e',.1), ('Rosa spento','dcae9b','b48371','cdb79a',.1), ('Salvia','cbd0b8','a3aa8e','cfc09c',.09)):
    vecchia.append('Intonaco '+name)
    intonaco(vecchia[-1],tone,shade,sotto,usura)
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
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78'))):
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


def liscio(t):
    t = np.clip(t,0.,1.)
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


def dentro_tutti(X, D, loop):
    """Whether each of many points lies in an outline."""
    hit = np.zeros(X.shape,bool)
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        if b != e:
            hit ^= ((b > D) != (e > D)) & (X < a+(c-a)*(D-b)/(e-b))
    return hit


def dalla_linea(X, D, line):
    """Distance of many points from a polyline."""
    best = np.full(X.shape,1e9)
    for p,q in zip(line,line[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = np.clip(((X-p[0])*u+(D-p[1])*v)/max(1e-9,u*u+v*v),0.,1.)
        best = np.minimum(best,np.hypot(X-p[0]-t*u,D-p[1]-t*v))
    return best


def lontano(line, x, d):
    """Distance from a polyline of (x, d, ...) points."""
    best = 1e9
    for p,q in zip(line,line[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = min(1.,max(0.,((x-p[0])*u+(d-p[1])*v)/max(1e-9,u*u+v*v)))
        best = min(best,hypot(x-p[0]-t*u,d-p[1]-t*v))
    return best


# --- The lie of the land ---------------------------------------------------------------------

inclina = radians(8.9)                  # the right bank and the streets of the new town lean this far to the left
foce = 6.6, -6.5                        # where the right bank meets the Mar Grande
perno_sx, perno_dx = (-1.77,9.8), (4.12,9.5)        # the pivots of the swing bridge
raggio = 1.12                           # the pits in which the tails of its arms turn
fronte = 5.                             # the ground behind the castle starts here


def sinistra(d):
    """The left bank of the canal."""
    return -.2-.096*(d+6.)


def destra(d):
    return foce[0]-.157*(d-foce[1])


def orlo_sx(d):
    """The edge of the paving on the left bank, with the round pit of the bridge."""
    x, e = perno_sx
    return min(sinistra(d),x-sqrt(raggio**2-(d-e)**2)) if abs(d-e) < raggio else sinistra(d)


def orlo_dx(d):
    x, e = perno_dx
    return max(destra(d),x+sqrt(raggio**2-(d-e)**2)) if abs(d-e) < raggio else destra(d)


rotonda = 13.3, -16.4, 2.7              # the terrace in front of the government palace as (x, d, radius)
lungomare = curva([(26.,-62.),(21.6,-47.),(18.,-36.),(15.9,-28.),(14.8,-22.),(13.9,-17.5),(12.6,-13.6),(10.8,-10.9),(8.8,-9.1),(7.3,-7.8),foce],.4)     # the shore of the new town, from the viewer to the canal
costa_est = [(d,x) for x,d,_ in lungomare]


def riva_est(d):
    """The edge of the new town, on the Mar Grande and along the canal."""
    if d > foce[1]:
        return destra(d)
    x, r, e = interpola(costa_est,d), rotonda[2], rotonda[1]
    return min(x,rotonda[0]-sqrt(r*r-(d-e)**2)) if abs(d-e) < r else x


costa_sud = [(-60.,5.),(-28.,-1.2),(-21.,-2.9),(-16.,-3.9),(-12.6,-4.5),(-9.6,-4.8)]       # the old town on the Mar Grande
costa_nord = [(-60.,10.4),(-30.,12.8),(-20.,13.7),(-14.,14.3),(-9.,15.),(-5.,16.2),(-2.45,17.5)]     # and on the Mar Piccolo
arsenale_nord = [(2.6,19.),(4.4,19.8),(30.,20.4),(60.,21.4)]
basso = -.62                            # the quays of the arsenal


def quota(x, d):
    """Height of the ground. The old town stands a little higher than the bridge."""
    return .32*liscia((-2.6-x)/2.6) if x < sinistra(d)+.6 and d < 18. else 0.


def terreno(x, d):
    return quota(x,d)


torri = {'San Cristoforo':(-2.,-3.95,1.62), 'San Lorenzo':(-2.2,2.6,1.06), 'Annunziata':(-7.1,3.5,1.06), 'Bandiera':(-7.25,-3.2,1.06)}       # x, d, radius
quadro = [(-7.75,-3.7),(-1.35,-4.55),(-1.6,3.25),(-7.65,4.05)]          # the curtains between them
rivellino = [(-6.5,-4.9),(-5.05,-7.7),(-3.55,-5.4),(-3.9,-4.75),(-6.2,-4.45)]
molo_castello = curva([(-3.2,-6.05),(-2.,-6.1),(-.7,-5.7),(.12,-4.7),(.2,-3.6),(-.12,-2.4),(-.42,-1.),(-.62,1.),(-.72,2.8),(-1.04,4.3),(-1.26,fronte)],.3)       # the low walk at the foot of the walls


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


glifi = {'4':((1.5,0,1.5,4),(1.5,4,0,1.3),(0,1.3,2.1,1.3)), '5':((2,4,.1,4),(.1,4,0,2.3),(0,2.3,1.4,2.3),(1.4,2.3,2,1.7),(2,1.7,2,.6),(2,.6,1.4,0),(1.4,0,0,0)), '7':((0,4,2,4),(2,4,.7,0))}


def scritta(put, text, h, wide, bold, mat):
    """Flat numerals. put(points, material) takes distances along the line and heights above its foot."""
    k = h/4.
    x = -wide*len(text)*.5
    for c in text:
        w = wide*.36
        x += wide*.5
        for a,b,p,q in glifi.get(c,()):
            ax, az, px, pz = x+(a-1.)*w, b*k, x+(p-1.)*w, q*k
            n = hypot(px-ax,pz-az)
            u, v = (px-ax)/n*bold, (pz-az)/n*bold
            put([(ax-u*.8+v,az-v*.8-u),(px+u*.8+v,pz+v*.8-u),(px+u*.8-v,pz+v*.8+u),(ax-u*.8-v,az-v*.8+u)],mat)
        x += wide*.5


def asta(f, x, d, z, h, width=.5, rot=.15, name='Bandiere • Italia'):
    """A flagstaff with the tricolour, at a point of a frame."""
    f.tube((x,d,z),(x,d,z+h),.02,'Smalto',.012,n=6)
    f.lump(x,d,z+h+.02,.026,.026,.026,'Oro',n=6)
    tricolour(name,*mondo(f,x,d),f.p(x,d,z+h-.02).z,width,('3a8560','fcf9f1','c63b30'),rot,vertical=True)


# --- Both seas -------------------------------------------------------------------------------

# kind, x, d, heading, length, beam, wake
nave = 2.36, 5.6, -82.1, 12.3, 1.74      # the destroyer: x, d, heading, length, beam
rotte = [('cacciatorpediniere',*nave,1.),('pilotina',2.7,-12.4,-70.,1.35,.46,.9),('peschereccio',-7.6,-15.6,16.,2.3,.8,.6),
         ('vela',9.3,-22.6,204.,2.1,.56,.45),('vela',-3.4,-24.6,18.,2.4,.64,.5),('vela',-12.6,-14.6,200.,1.9,.5,.4),('vela',3.6,-36.6,12.,2.7,.7,.5),
         ('palio',-1.4,-18.2,14.,2.5,.42,.35),('palio',.5,-20.2,14.,2.5,.42,.35),('gozzo',6.7,-15.2,150.,.95,.34,.15),('gozzo',-11.6,-22.4,30.,.95,.34,.15),
         ('motoscafo',-13.6,-29.4,28.,1.5,.48,1.),('motoscafo',10.6,-31.4,104.,1.4,.46,.9),('gozzo',12.,-40.,200.,1.,.36,.1),
         ('gozzo',-6.8,18.9,160.,.9,.32,.25),('gozzo',.4,20.4,20.,.85,.3,.25),('gozzo',-12.8,19.4,190.,.9,.32,.2),('gozzo',7.4,26.2,190.,.8,.28,.2),('gozzo',-1.4,25.1,170.,.8,.28,.25),('gozzo',12.4,24.4,14.,.85,.3,.2),
         ('motoscafo',.9,16.4,-84.,1.1,.36,.8)]


def materia_del_mare():
    """The water. Shallows, the green of the inland sea, wind, foam and the path of the sun are fields on the sheet."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .021
    for slot,value in (('Roughness',.14),('Metallic',.26),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node.color_ramp
    ramp.elements[0].color, ramp.elements[1].color = color('0b4a74'), color('1f7dab')
    out = bs.inputs['Base Color'].links[0].from_socket
    def campo(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    for label,tone in (('Interno','2f8288'),('Basso','58c2b2'),('Vento','74aecb')):
        mix = add('ShaderNodeMixRGB')
        link(campo(label),mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])
    def grana(scale, low, high):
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
    path, glint = add('ShaderNodeMixRGB'), add('ShaderNodeMath')
    link(campo('Sole'),path.inputs[1])
    link(campo('Alba'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase == 'dawn'),frame)
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.3,'dusk':.16}.get(phase,0.)),frame)
    glint.operation = 'MULTIPLY'
    link(path.outputs[0],glint.inputs[0])
    link(grana((2.6,2.6,1.),.5,.66),glint.inputs[1])
    link(glint.outputs[0],bs.inputs['Emission Strength'])
    white, surf, lace = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader'), add('ShaderNodeMath')
    white.inputs[0].default_value = color('f4fbfa')
    lace.operation = 'SMOOTH_MIN'
    lace.inputs[2].default_value = .1
    for k,(scale,low,high,gain,short) in enumerate((((2.9,2.9,1.),.22,.62,1.45,1.1),((8.5,8.5,1.),.25,.5,1.6,.85))):
        # Foam closes where the field is high and breaks up into flecks where it is low.
        whole, cut = add('ShaderNodeMath'), add('ShaderNodeMapRange')
        whole.operation = 'MULTIPLY_ADD'
        whole.inputs[1].default_value = gain
        link(campo('Schiuma'),whole.inputs[0])
        link(grana(scale,low,high),whole.inputs[2])
        cut.inputs['From Min'].default_value, cut.inputs['From Max'].default_value = short, short+.4
        link(whole.outputs[0],cut.inputs[0])
        link(cut.outputs[0],lace.inputs[k])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def scie(X, D):
    """White water at the bow and behind the boats under way."""
    out = np.zeros(X.shape)
    for kind,x,d,turn,l,b,power in rotte:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), np.abs((D-d)*cos(t)-(X-x)*sin(t))
        q = .5*l-s                                                          # behind the bow
        fine = l**.6
        arms = np.exp(-((v-.5*b*np.clip(q/(.22*l),0.,1.)-.16*np.maximum(0.,q-.12*l))/(.07+.03*np.maximum(0.,q)))**2)*np.exp(-np.maximum(0.,q)/(1.5*fine))*(q > -.06)
        trail = np.exp(-(v/(.42*b+.09*np.maximum(0.,q-l)))**2)*np.exp(-np.maximum(0.,q-l)/(1.9*fine))*(q > .97*l)
        bow = np.exp(-((v-.5*b*np.clip(q/(.22*l),0.,1.))/.13)**2)*np.exp(-np.maximum(0.,q)/(.8*fine))*(q > -.2)
        out = np.maximum(out,power*np.maximum(np.maximum(.9*arms,1.1*bow),trail))
    return out


isola = [(-60.,5.),*costa_sud[1:],(-9.3,-4.7),(-8.4,-4.3),(-7.4,-4.9),(-6.7,-5.2),(-5.05,-7.95),(-3.6,-5.9),*[p[:2] for p in molo_castello][2:],
         *[(sinistra(d),d) for d in (6.,9.,12.,15.,17.5)],*[(x,d) for x,d in costa_nord[::-1]]]
borgo_nuovo = [(60.,-62.),*[(riva_est(d),d) for d in np.arange(-62.,19.,.5).tolist()],*[(x,d) for x,d in arsenale_nord],(60.,21.4)][::-1]
borgo_nuovo = [borgo_nuovo[0]]+[p for p in borgo_nuovo[1:]]
molo = [(-24.6,-3.2),(-23.9,-6.4),(-22.2,-9.2),(-19.2,-10.6),(-15.4,-11.)]    # the mole of the yacht harbour
scogli = [(-9.9,-5.),(-8.6,-4.9),(-7.2,-5.3),(-6.4,-6.4),(-5.1,-8.3),(-4.,-7.),(-3.2,-6.4)]     # broken stone at the foot of the walls


def spazia(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def mari():
    """The Mar Grande with its waves, the canal and the calm Mar Piccolo, in one sheet that ends at the far shore."""
    materia_del_mare()
    rows = spazia((-64.,-40.,.5),(-40.,-6.,.23),(-6.,20.,.27),(20.,sponda,.4))
    n = 197
    X = np.array([lens.reach(d)+3. for d in rows])*np.linspace(-1.,1.,n)[:,None]
    D = np.broadcast_to(rows,X.shape)
    land = dentro_tutti(X,D,isola)|dentro_tutti(X,D,borgo_nuovo)
    off = np.minimum(dalla_linea(X,D,isola[1:-1]),dalla_linea(X,D,borgo_nuovo[1:-1]))
    rough = np.minimum(dalla_linea(X,D,scogli),dalla_linea(X,D,molo)-.45)
    fuori = liscio((-3.-D)/6.)                                              # 1 on the Mar Grande, 0 behind the bridge
    dentro_ = liscio((D-13.)/5.)
    wild = np.clip(.5+.9*bd._fractal(.32*X,.32*D,41,3),0.,1.)
    lap = .5*bd._fractal(1.2*X,1.2*D,44,4)
    swell = np.sin(1.7*(.8*X+.6*D)+.8*np.sin(.23*X-.3*D))
    Z = (.35+.65*fuori)*(1.-.45*dentro_)*(.013*np.sin(.9*X+3.2*D+.7*np.sin(.746*X+.681*D))+.008*np.cos(1.1*X-5.1*D+.5*np.cos(1.413*X-.841*D)))
    Z += .042*swell*fuori*liscio((off-.4)/3.)
    foam = (.2+.8*fuori)*.85*np.exp(-(np.maximum(0.,off-.06+.5*lap)/(.1+.42*wild*fuori))**2)*(D > -46.)
    foam = np.maximum(foam,fuori*np.exp(-(np.maximum(0.,rough-.16+lap)/(.24+.5*wild))**2))
    foam = np.maximum(foam,.8*fuori*liscio((bd._fractal(.8*X+.3*D,1.7*D-.2*X,43,4)-.1)/.2)*np.exp(-np.maximum(0.,np.minimum(off,rough))/1.5))
    caps = liscio((bd._fractal(1.1*X+.5*D,2.3*D,47,3)-.5)/.16)*liscio((bd._fractal(.16*X,.2*D,48,2)-.02)/.2)*liscio((swell+.1)/.6)
    foam = np.maximum(foam,.6*caps*fuori*liscio((off-1.)/3.))
    foam = np.maximum(foam,scie(X,D))
    tide = bd._fractal(.07*X+.02*D,.4*D-.05*X,49,4)
    u = X*np.array([lens.scale(d,mare) for d in rows])
    fields = dict(
        Schiuma=np.clip(foam,0.,1.4), Interno=.75*liscio((D-7.)/11.),
        Basso=np.clip((.55*np.exp(-off/1.5)+.35*np.exp(-rough/1.6))*(.35+.65*fuori),0.,1.),
        Vento=np.clip(.04+.5*np.clip(.45+1.3*tide,0.,1.)*(.35+.65*np.maximum(dentro_,liscio((-8.-D)/30.)))+.16*dentro_+.1*np.maximum(0.,swell)*fuori,0.,.62),
        **{label: np.exp(-((u-at)/(.5+.03*np.maximum(0.,sponda-D)))**2)*np.interp(D,(-50.,-30.,sponda),(.16,.45,1.)) for label,at in (('Sole',sunset),('Alba',sunrise))})
    use = np.zeros((n-1,rows.size-1),bool)
    wet = ~land|(off < .5)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= wet[i:n-1+i,j:rows.size-1+j]
    i, j = np.nonzero(use)
    m = rows.size
    used, back = np.unique(np.stack((i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1),1),return_inverse=True)
    points = [xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],(mare+Z).ravel()[used]),1).tolist()]
    ob = mesh('Mar Grande e Mar Piccolo',points,back.reshape(-1,4).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel()[used])


# --- Ground and quays ------------------------------------------------------------------------

def nastro(f, line, r0, r1, z, mat, passo=1):
    """A strip along a sampled line, from r0 to r1 metres on its right, draped over the ground."""
    pts = line[::passo]+([line[-1]] if (len(line)-1)%passo else [])
    for p,q in zip(pts,pts[1:]):
        quad = [(x,d,terreno(x,d)+z) for x,d in (accanto(p,r0),accanto(p,r1),accanto(q,r1),accanto(q,r0))]
        f.face(quad if r1 > r0 else quad[::-1],mat)


def parete(f, line, low, mat, top=None, cap=.16):
    """A quay wall below a line, land on its left, with a coping of pale stone."""
    for (a,b),(c,e) in zip(line,line[1:]):
        h, k = top if top is not None else terreno(a,b), top if top is not None else terreno(c,e)
        f.face([(a,b,low),(c,e,low),(c,e,k),(a,b,h)],mat)
        if cap:
            n = hypot(c-a,e-b)
            u, v = (e-b)/n, (a-c)/n                                          # towards the water
            o, i = .035, cap
            f.face([(a+o*u,b+o*v,h-.09),(c+o*u,e+o*v,k-.09),(c+o*u,e+o*v,k+.02),(a+o*u,b+o*v,h+.02)],'Pietra chiara')
            f.face([(a+o*u,b+o*v,h+.02),(c+o*u,e+o*v,k+.02),(c-i*u,e-i*v,k+.02),(a-i*u,b-i*v,h+.02)],'Pietra chiara')


riva_sx = [(orlo_sx(d),d) for d in spazia((fronte,8.62,.6),(8.62,10.98,.1),(10.98,17.5,.8)).tolist()]
tacche = [d for d in spazia((-62.,-20.,.5),(-20.,-13.2,.1),(-13.2,foce[1],.4)).tolist()[:-1]]
riva_borgo = [(riva_est(d),d) for d in tacche]                              # with the terrace of the Rotonda
riva_dx = [(orlo_dx(d),d) for d in spazia((foce[1],6.3,.8),(6.3,8.3,.4),(8.3,10.7,.1),(10.7,12.6,.6)).tolist()]


def suolo():
    """The ground of both towns up to their quay walls."""
    f, g = Frame('Road bed'), Frame('Banchine')
    # The old town stands .32 m above the quays. West of the moat it reaches the Mar Grande, behind the castle it starts at `fronte`.
    xs = [-60.,-44.,-36.,-30.,-26.,-22.,-20.,-18.,-16.,-14.,-12.6,-11.,-9.9]
    def nord(x):
        return interpola(costa_nord,x)
    for a,b in zip(xs,xs[1:]):
        f.face([(a,interpola(costa_sud,a),.32),(b,interpola(costa_sud,b),.32),(b,nord(b),.32),(a,nord(a),.32)],'Basolato')
    for a,b in zip((-9.9,-9.,-7.,-5.2),(-9.,-7.,-5.2)):
        f.face([(a,fronte,.32),(b,fronte,.32),(b,nord(b),.32),(a,nord(a),.32)],'Basolato chiaro')
    for (x,d),(y,e) in zip(riva_sx,riva_sx[1:]):
        for k in range(6):
            def at(k, x, d):
                p = -5.2+2.6*k/5. if k < 6 else x
                p = max(min(p,x),next((a for a in (-5.2+.1*i for i in range(40)) if nord(a) >= d),x))
                return p, d, terreno(p,d)
            f.face([at(k,x,d),at(k+1,x,d),at(k+1,y,e),at(k,y,e)],'Basolato chiaro')
    parete(g,riva_sx[::-1],mare-.35,'Conci')
    parete(g,[(x,d) for x,d in costa_nord][::-1],mare-.35,'Muraglia',.32)
    # The new town, and the lower ground of the arsenal behind it.
    est = riva_borgo+riva_dx
    for (x,d),(y,e) in zip(est,est[1:]):
        f.face([(x,d,0.),(lens.reach(d)+4.,d,0.),(lens.reach(e)+4.,e,0.),(y,e,0.)],'Basolato chiaro')
    parete(g,riva_borgo+riva_dx,mare-.35,'Conci',0.)
    d0 = riva_dx[-1][1]
    f.face([(destra(d0),d0,basso),(60.,d0,basso),(60.,21.4,basso),(30.,20.4,basso),(4.4,19.8,basso),(2.6,19.,basso)],'Cemento')
    parete(g,[(destra(d0),d0),(2.6,19.),*arsenale_nord[1:]],mare-.35,'Conci',basso)


# --- The castle ------------------------------------------------------------------------------

spalto, cresta = 1.3, 1.52              # the terraces over the curtains and the platforms of the towers


def parapetto_tondo(f, r, z, n, fase=0., spesso=.3, alto=.3, bocca=.11):
    """The thick crown of a round tower, cut by embrasures."""
    mat, q, m = 'Muro del castello', r-spesso, 40
    low = .09
    tornio(f,[(z,r),(z+low,r)],mat,m,lid=False)
    ring = lambda s,h: [(s*cos(2*pi*i/m),s*sin(2*pi*i/m),h) for i in range(m)]
    f.shape(ring(r,z+low)+ring(q,z+low)+ring(q,z),[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)]+[(m+i,m+(i+1)%m,2*m+(i+1)%m,2*m+i) for i in range(m)],'Pietra')
    for k in range(n):
        a, b = fase+2*pi*k/n+bocca/r, fase+2*pi*(k+1)/n-bocca/r
        p, e = fase+2*pi*k/n+.45*bocca/r, fase+2*pi*(k+1)/n-.45*bocca/r     # the openings are narrower inside
        s = max(2,round((b-a)*r/.28))
        points = []
        for i in range(s+1):
            t, w = a+(b-a)*i/s, p+(e-p)*i/s
            points += [(r*cos(t),r*sin(t),z+low),(r*cos(t),r*sin(t),z+alto-.05),(q*cos(w),q*sin(w),z+alto),(q*cos(w),q*sin(w),z+low)]
        f.shape(points,[(4*i,4*i+4,4*i+5,4*i+1) for i in range(s)]+[(4*i+2,4*i+6,4*i+7,4*i+3) for i in range(s)]+[(0,1,2,3),(4*s+3,4*s+2,4*s+1,4*s)],mat)
        f.shape(points,[(4*i+1,4*i+5,4*i+6,4*i+2) for i in range(s)],'Pietra chiara')


def parapetto(f, a, b, z, n, spesso=.28, alto=.28, bocca=.1):
    """The same crown on a straight wall from a to b, land on its left."""
    g, w = muro(f,a,b,z)
    mat, low = 'Muro del castello', .09
    g.face([(-w*.5,0.,0.),(w*.5,0.,0.),(w*.5,0.,low),(-w*.5,0.,low)],mat)
    g.face([(-w*.5,0.,low),(w*.5,0.,low),(w*.5,spesso,low),(-w*.5,spesso,low)],'Pietra')
    g.face([(w*.5,spesso,0.),(-w*.5,spesso,0.),(-w*.5,spesso,low),(w*.5,spesso,low)],mat)
    for k in range(n+1):
        p, q = -w*.5+w*(k-.5)/n+bocca, -w*.5+w*(k+.5)/n-bocca
        c, e = p-.55*bocca, q+.55*bocca
        p, q, c, e = [max(-w*.5,min(w*.5,v)) for v in (p,q,c,e)]
        v = [(p,0.,low),(q,0.,low),(q,0.,alto-.05),(p,0.,alto-.05),(c,spesso,low),(e,spesso,low),(e,spesso,alto),(c,spesso,alto)]
        g.shape(v,[(0,1,2,3),(5,4,7,6),(1,5,6,2),(4,0,3,7)],mat)
        g.shape(v,[(3,2,6,7)],'Pietra chiara')


def scarpa(f, a, b, top, foot=mare-.35, spinta=.26, cordone=.62):
    """A battered curtain with a cordon, from a to b with the land on its left."""
    g, w = muro(f,a,b)
    m = 'Muro del castello'
    g.face([(-w*.5,-spinta,foot),(w*.5,-spinta,foot),(w*.5,0.,cordone),(-w*.5,0.,cordone)],m)
    g.face([(-w*.5,0.,cordone+.1),(w*.5,0.,cordone+.1),(w*.5,0.,top),(-w*.5,0.,top)],m)
    g.tube((-w*.5,-.01,cordone+.05),(w*.5,-.01,cordone+.05),.062,'Pietra chiara',n=8)
    return g, w


def torre(nome, piano, bocche, rng):
    """A round tower: battered foot, cordon, gun ports, crown and platform."""
    x, d, r = torri[nome]
    f = Frame('Castello Aragonese • Torre '+nome,x,d)
    m = 'Muro del castello'
    tornio(f,[(mare-.35,1.17*r),(-.2,1.075*r),(.62,1.*r)],m,52,lid=False)
    tornio(f,[(.61,r),(.635,r+.05),(.67,r+.065),(.705,r+.05),(.73,r)],'Pietra chiara',52,lid=False)
    tornio(f,[(.73,r),(piano,r)],m,52,lid=False)
    f.face([((r-.29)*cos(2*pi*i/28),(r-.29)*sin(2*pi*i/28),piano) for i in range(28)],'Basolato chiaro')
    parapetto_tondo(f,r,piano,bocche,.2)
    # Gun ports in two rows, with a splayed frame of paler stone.
    for z,s,n in ((-.02,.12,4),(1.04,.085,5)):
        for i in range(n):
            a = -90.+(i-(n-1)*.5)*(158./n)+rng.uniform(-6.,6.)
            q = r*(1.+.075*max(0.,(.62-z)/.82)) if z < .6 else r
            g = f.child(0.,0.,z,a+90.)
            g.box(0.,-q+.012,0.,s*1.9,.05,s*1.55,'Pietra')
            pannello(g,0.,-q-.016,0.,s*1.35,s*.95,'Ombra')
    segna([(x+r*cos(2*pi*i/16),d+r*sin(2*pi*i/16)) for i in range(16)],piano+.2)
    return f


def cannone(f):
    """An old iron gun on its carriage, its muzzle towards -d."""
    for s in (-1,1):
        f.box(s*.06,.05,.07,.03,.24,.09,'Legno')
        for d in (-.03,.13):
            f.tube((s*.07,d,.04),(s*.1,d,.04),.04,'Ghisa',n=6)
    f.tube((0.,.17,.14),(0.,-.26,.17),.045,'Ghisa',.03,n=7)


def castello(rng):
    """The castle of Ferdinand of Aragon: four round towers, thick curtains round a court, and the ravelin."""
    f = Frame('Castello Aragonese • Cortine')
    m = 'Muro del castello'
    a, b, c, e = quadro
    corte = [(-6.25,-2.05),(-3.25,-2.4),(-3.25,1.75),(-6.2,2.05)]
    for p,q,n in ((a,b,7),(b,c,7),(c,e,6),(e,a,7)):
        scarpa(f,p,q,spalto)
        parapetto(f,p,q,spalto,n)
    for i in range(4):
        j = (i+1)%4
        f.face([(*quadro[i],spalto),(*quadro[j],spalto),(*corte[j],spalto),(*corte[i],spalto)],'Basolato chiaro')
        p, q = corte[j], corte[i]                                          # the walls of the court look inwards
        g, w = muro(f,p,q)
        g.face([(-w*.5,0.,.1),(w*.5,0.,.1),(w*.5,0.,spalto+.12),(-w*.5,0.,spalto+.12)],'Muro interno')
        g.box(0.,.06,spalto+.06,w,.1,.12,'Muro interno')
        g.box(0.,.05,spalto+.13,w+.04,.15,.03,'Pietra chiara')
        if i == 2:
            for k in range(5):
                u = w*((k+.5)/5-.5)
                arco(g.child(u,-.006,.12),.4,.38,.2,.07,'Pietra chiara','Ombra' if k != 3 else vetri[4],9)
                g.box(u,-.012,1.02,.15,.03,.22,'Pietra chiara')
                pannello(g,u,-.032,1.02,.1,.17,vetri[(3,4,2,5,3)[k]])
            g.box(0.,-.02,.84,w,.05,.045,'Pietra chiara')
    f.face([(*p,.1) for p in corte],'Basolato chiaro')
    segna(quadro,spalto)
    # An open stair climbs to the terrace on the left of the court.
    for i in range(11):
        f.box(-6.0+.13*i,1.46,.1+.055*(i+1),.13,.4,.11*(i+1),'Pietra')
    # The ravelin points at the Mar Grande.
    r = Frame('Castello Aragonese • Rivellino')
    alto = .98
    for i in range(3):
        p, q = rivellino[i], rivellino[i+1]
        if i < 2:
            scarpa(r,p,q,alto,spinta=.24,cordone=.42)
            parapetto(r,p,q,alto,4,.24,.25)
        else:
            r.face([(*p,mare),(*q,mare),(*q,alto),(*p,alto)],m)
    r.face([(*p,alto) for p in rivellino],'Prato secco')
    r.tube((rivellino[1][0],rivellino[1][1]-.13,mare-.35),(rivellino[1][0],rivellino[1][1]+.03,.5),.13,'Pietra',.075,n=12)
    k = r.child(*rivellino[1],alto)
    tornio(k,[(-.42,.03),(-.3,.11),(-.12,.2),(-.06,.25),(0.,.25),(.02,.21),(.62,.21),(.64,.27),(.69,.27),(.8,.2),(.9,.09),(.93,.05),(1.,.05),(1.04,.01)],'Pietra',16)
    for a in (-60.,0.,60.):
        pannello(k.child(0.,0.,0.,a),0.,-.216,.38,.06,.2,'Ombra')
    for nome,piano,n in (('San Cristoforo',cresta+.04,9),('San Lorenzo',cresta+.12,7),('Annunziata',cresta+.12,7),('Bandiera',cresta+.12,7)):
        torre(nome,piano,n,rng)
    # The signal station of the harbour on San Cristoforo, and the flag on the tower that is named after it.
    x, d, _ = torri['San Cristoforo']
    s = Frame('Castello Aragonese • Semaforo',x-.35,d+.45,cresta+.04)
    s.box(0.,0.,.19,.72,.5,.38,'Calce')
    s.box(0.,0.,.4,.8,.58,.04,'Smalto')
    s.box(.02,0.,.55,.44,.36,.26,vetri[4])
    s.box(.02,0.,.7,.52,.44,.04,'Smalto')
    for u in (-.2,.2):
        s.box(.02+u,-.16,.55,.03,.05,.26,'Smalto')
    pannello(s,-.2,-.254,.15,.14,.28,'Porta')
    s.tube((.5,.1,0.),(.5,.1,1.9),.024,'Smalto',.014,n=6)
    s.tube((.16,.1,1.3),(.84,.1,1.3),.013,'Smalto',n=5)
    for u in (.18,.82):
        s.tube((u,.1,1.3),(.5,.1,1.72),.005,'Ghisa',n=3)
    for k,(u,t) in enumerate(((.24,'Giallo'),(.33,'Blu'),(.68,'Rosso'),(.77,'Smalto'))):
        s.child(name='Bandiere • segnali').face([(u-.035,.1,1.26-.02*k),(u+.035,.1,1.26-.02*k),(u+.035,.08,1.13-.02*k),(u-.035,.12,1.13-.02*k)][::-1],t)
    s.lump(.5,.1,1.92,.03,.03,.04,'Rossa di via',n=6)
    x, d, _ = torri['Bandiera']
    asta(Frame('Castello Aragonese • Asta',x,d,cresta+.12),0.,.1,0.,1.75,.95,.2)
    for nome,angoli in (('Bandiera',(-122.,-75.,-30.)),('San Cristoforo',(-140.,-60.,-20.)),('Annunziata',(-100.,-30.))):
        x, d, r = torri[nome]
        for a in angoli:
            t = radians(a)
            cannone(Frame('Castello Aragonese • Cannoni',x+(r-.5)*cos(t),d+(r-.5)*sin(t),cresta+(.04 if nome == 'San Cristoforo' else .12),a+90.))


def piede_castello(rng):
    """The walk between the walls and the canal, the dry moat towards the old town, and the rocks."""
    f, g = Frame('Banchine'), Frame('Castello Aragonese • Fossato')
    z = -.76
    x0, x1 = [accanto(p,-.95) for p in molo_castello], molo_castello
    for p,q,a,b in zip(molo_castello,molo_castello[1:],x0,x0[1:]):
        f.face([(p[0],p[1],z),(q[0],q[1],z),(*b,z),(*a,z)],'Basolato')
        f.face([(p[0],p[1],mare-.35),(q[0],q[1],mare-.35),(q[0],q[1],z),(p[0],p[1],z)],'Conci')
        u, v = accanto(p,.035), accanto(q,.035)
        i, k = accanto(p,-.11), accanto(q,-.11)
        f.face([(*u,z-.08),(*v,z-.08),(*v,z+.02),(*u,z+.02)],'Pietra chiara')
        f.face([(*u,z+.02),(*v,z+.02),(*k,z+.02),(*i,z+.02)],'Pietra chiara')
    p = molo_castello[0]
    f.face([(p[0],p[1],mare-.35),(p[0],p[1],z),(*x0[0],z),(*x0[0],mare-.35)],'Conci')
    # The moat is a lawn now. A stone bridge crosses it.
    g.face([(-9.9,-4.75,-.55),(-7.6,-4.3,-.55),(-7.6,2.4,-.55),(sinistra(2.4)-.9,2.4,-.55),(sinistra(fronte)-.0,fronte,-.55),(-9.9,fronte,-.55)],'Prato secco')
    for a,b in zip((-9.9,-5.2,-3.9,-2.6),(-5.2,-3.9,-2.6,sinistra(fronte))):
        g.face([(a,fronte,-.55),(b,fronte,-.55),(b,fronte,terreno(b,fronte)),(a,fronte,terreno(a,fronte))],'Muraglia')
    for x,d,r_ in ((-9.3,-3.4,.2),(-8.7,-1.2,.16),(-9.4,2.6,.22),(-9.2,4.2,.18),(-8.6,3.4,.15)):
        cespuglio(g.child(x,d,-.55),r_,rng,rng.choice((None,0,2)))
    parete(g,[(-10.02,-4.8),(-7.2,-4.3)],mare-.35,'Muraglia',-.4)
    g.box(-9.98,-4.62,(mare+.5)*.5-.1,.36,.42,1.75,'Muraglia')
    g.box(-9.98,-4.62,.5,.44,.5,.07,'Pietra chiara')
    g.face([(-9.9,fronte,-.55),(-9.9,-4.75,-.55),(-9.9,-4.75,.32),(-9.9,fronte,.32)][::-1],'Muraglia')
    g.box(-8.8,1.1,.194,2.5,.8,.24,'Muraglia')
    for s in (-1,1):
        g.box(-8.8,1.1+s*.37,.4,2.48,.08,.2,'Pietra chiara')
    r = Frame('Scogli del castello')
    for a,b in zip(scogli,scogli[1:]):
        n = round(hypot(b[0]-a[0],b[1]-a[1])*11)
        for i in range(n):
            t, o = rng.random(), rng.gauss(.04,.22)
            w = hypot(b[0]-a[0],b[1]-a[1])
            u, v = (b[1]-a[1])/w, (a[0]-b[0])/w
            s = rng.uniform(.1,.25)*(1.5 if rng.random() < .14 else 1.)
            wet = o > .08
            r.child(a[0]+t*(b[0]-a[0])+o*u,a[1]+t*(b[1]-a[1])+o*v,mare+(.02 if wet else .16)*rng.random(),rng.uniform(0.,360.)).lump(
                0.,0.,0.,s,s*rng.uniform(.6,.95),s*rng.uniform(.5,.75),'Scoglio bagnato' if wet and rng.random() < .7 else rng.choice(('Scoglio','Scoglio chiaro')),rng,n=6)


# --- The swing bridge ------------------------------------------------------------------------

def braccio(nome, x, d, verso, rng):
    """One arm of the bridge along +x from its pivot, on a round pier, with the short tail that balances it."""
    p = Frame('Ponte Girevole • Pile',x,d)
    tornio(p,[(mare-.35,1.13),(-.86,1.1),(-.8,1.1)],'Conci',40,lid=False)
    p.face([(1.1*cos(2*pi*i/40),1.1*sin(2*pi*i/40),-.8) for i in range(40)],'Cemento')
    tornio(p,[(-.8,.78),(-.73,.78),(-.73,.62),(-.62,.62)],'Grigio ponte',28)
    f = Frame('Ponte Girevole • '+nome,x,d,0.,verso)
    long, coda, w = 2.95, 1., .95
    A, B = 'Acciaio del ponte', 'Acciaio in ombra'
    def orlo(u):
        """The lower edge of the girders: deep over the pivot, slender at the tip."""
        t = u/long if u > 0. else -u/coda
        return -.62+(.42 if u > 0. else .2)*t**(.75 if u > 0. else 1.2)
    us = [-coda+coda*i/3 for i in range(3)]+[long*i/9 for i in range(10)]
    for s in (-1,1):
        y = s*.37
        for a,b in zip(us,us[1:]):
            g = [(a,y,orlo(a)),(b,y,orlo(b)),(b,y,-.07),(a,y,-.07)]
            f.face(g if s < 0 else g[::-1],B)
            g = [(a,y-s*.05,orlo(a)),(b,y-s*.05,orlo(b)),(b,y-s*.05,-.07),(a,y-s*.05,-.07)]
            f.face(g if s > 0 else g[::-1],B)
            f.beam((a,y,orlo(a)),(b,y,orlo(b)),.05,.13,A)
        for u in us:
            f.box(u,y+s*.012,(orlo(u)-.07)*.5,.05,.05,abs(orlo(u))-.07,A)
        f.box((long-coda)*.5,y+s*.01,-.1,long+coda,.07,.06,A)
    for u in us[::2]+[long]:
        f.box(u,0.,(orlo(u)*.8-.07)*.5,.04,.74,abs(orlo(u)*.8)-.05,B)
    f.box((long-coda)*.5,0.,-.035,long+coda,w,.07,A)
    f.box((long-coda)*.5,0.,.006,long+coda-.04,.6,.016,'Asfalto')
    for i in range(9):
        f.box(-coda+.24+.44*i,0.,.017,.2,.026,.006,'Smalto')
    for s in (-1,1):
        f.box((long-coda)*.5,s*.39,.018,long+coda,.16,.04,'Graniglia')
        f.box((long-coda)*.5,s*.3,.018,long+coda,.02,.042,'Pietra chiara')
        for z in (.12,.21):
            f.tube((-coda,s*.46,z),(long,s*.46,z),.01 if z < .2 else .014,'Smalto',n=5)
        for i in range(19):
            f.box(-coda+(long+coda)*i/18.,s*.46,.12,.018,.018,.2,'Smalto')
        for u in (.35,1.55,2.75):
            f.tube((u,s*.45,0.),(u,s*.45,.86),.016,'Zinco',.011,n=5)
            f.line([(u,s*.45,.86),(u,s*.3,.93)],.011,'Zinco',n=4)
            f.lump(u,s*.27,.92,.05,.04,.022,'Lampada',n=6)
    # The tip: the locks, a striped gate and its red lamps. The control cabin stands over the pivot.
    f.box(long+.015,0.,-.12,.04,w*.94,.17,'Grigio ponte')
    for i in range(7):
        f.box(long-.06,(i-3)*.12,.15,.03,.122,.07,'Rosso' if i%2 == 0 else 'Smalto')
    for s in (-1,1):
        f.lump(long-.06,s*.43,.27,.032,.032,.036,'Rossa di via',n=6)
    f.box(-.1,-.56,.12,.44,.3,.44,'Smalto')
    f.box(-.1,-.56,.42,.42,.28,.2,vetri[4])
    f.box(-.1,-.56,.55,.52,.38,.05,A)
    for u in (-.3,.1):
        for s in (-.42,-.7):
            f.box(u,s,.42,.03,.03,.21,'Smalto')


def ponte(rng):
    """The bridge stands open: 45 degrees on the side of the old town, 90 on the other."""
    braccio('Braccio della città vecchia',*perno_sx,-43.3,rng)
    braccio('Braccio del borgo',*perno_dx,-81.1,rng)


# --- Small boats ------------------------------------------------------------------------------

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


# --- The destroyer ---------------------------------------------------------------------------

def volume(f, x0, x1, w0, w1, z0, z1, mat='Grigio navale', testa=0., coda=0., top=None):
    """A deckhouse with sloping sides: w0 wide at its foot and w1 at its top. The front leans back by testa, the rear in by coda."""
    low = [(x0,-w0*.5,z0),(x1,-w0*.5,z0),(x1,w0*.5,z0),(x0,w0*.5,z0)]
    up = [(x0+coda,-w1*.5,z1),(x1-testa,-w1*.5,z1),(x1-testa,w1*.5,z1),(x0+coda,w1*.5,z1)]
    for i in range(4):
        j = (i+1)%4
        f.face([low[i],low[j],up[j],up[i]],mat)
    f.face(up,top or mat)


def scafo_grigio(f, sezioni, l, b, tono='Grigio navale'):
    """A flared hull from (u, beam at the deck, beam at the water, height of the deck) sections, bow towards +x."""
    last = None
    for u,k,q,h in sezioni:
        rake = .05*l*max(0.,u-.36)/.15
        flanks = [[((u*l-rake*(1.-z/h) if z < h else u*l),s*b*.5*(q+(k-q)*(max(0.,z)/h)**1.4),z) for z in (-.16,.07,.52*h,h)] for s in (-1,1)]
        if last:
            for m,side in enumerate(flanks):
                for j,tone in enumerate(('Nero',tono,tono)):
                    quad = [last[m][j],side[j],side[j+1],last[m][j+1]]
                    f.face(quad[::-1] if m else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],'Grigio ponte')
        else:
            f.face(flanks[0]+flanks[1][::-1],tono)
        last = flanks


def cannoncino(f, r, giro=0.):
    """A round gun turret with its barrel towards +x."""
    g = f.child(turn=giro)
    tornio(g,[(0.,r),(.55*r,.94*r),(.95*r,.66*r),(1.1*r,.25*r)],'Grigio navale chiaro',14)
    g.tube((.6*r,0.,.55*r),(2.6*r,0.,.85*r),.13*r,'Grigio ponte',.09*r,n=6)


def elicottero(f, k=1.):
    f.lump(.06*k,0.,.17*k,.27*k,.12*k,.13*k,'Grigio navale chiaro',n=10,bands=6)
    f.lump(.22*k,0.,.17*k,.13*k,.1*k,.1*k,'Cristallo',n=8,bands=4)
    f.tube((-.12*k,0.,.2*k),(-.62*k,0.,.25*k),.055*k,'Grigio navale chiaro',.022*k,n=6)
    f.face([(-.56*k,0.,.24*k),(-.67*k,0.,.24*k),(-.72*k,0.,.42*k),(-.65*k,0.,.42*k)],'Grigio navale')
    f.tube((0.,0.,.28*k),(0.,0.,.37*k),.02*k,'Grigio ponte',n=5)
    for i in range(4):
        a = pi/4+pi*i/2
        f.beam((0.,0.,.37*k),(.52*k*cos(a),.52*k*sin(a),.36*k),.035*k,.01*k,'Grigio ponte')
    for s in (-1,1):
        f.tube((.12*k,s*.11*k,.04*k),(-.1*k,s*.11*k,.04*k),.03*k,'Gomma',n=5)


def marinaio(f, rng, h=.2):
    """A sailor in white. Some of them wave their caps."""
    f.tube((0.,0.,0.),(0.,0.,.47*h),.085*h,'Calce',.1*h,n=5)
    f.tube((0.,0.,.45*h),(0.,0.,.82*h),.11*h,'Smalto',.13*h,n=6)
    f.box(0.,0.,.76*h,.3*h,.2*h,.1*h,'Blu notte')
    f.lump(0.,0.,.92*h,.075*h,.075*h,.09*h,'Pelle',n=6,bands=2)
    f.tube((0.,0.,.97*h),(0.,0.,1.03*h),.1*h,'Smalto',n=6)
    if rng.random() < .3:
        f.tube((0.,-.12*h,.76*h),(.03*h,-.2*h,1.16*h),.032*h,'Smalto',n=4)


def cacciatorpediniere(rng):
    """The destroyer in the canal, bow towards the open sea, her crew in white along the rails."""
    x, d, verso, l, b = nave
    f = Frame('Marina Militare • Cacciatorpediniere',x,d,mare+.03,verso)
    G, P = 'Grigio navale', 'Grigio ponte'
    ponte_ = [(-.5,.8,.62,.74),(-.42,.92,.76,.73),(-.28,.99,.88,.73),(-.05,1.,.94,.74),(.12,1.,.92,.78),(.23,.93,.8,.84),(.32,.78,.6,.92),(.4,.56,.34,1.01),(.46,.32,.13,1.09),(.5,.1,.02,1.15),(.513,.012,.004,1.17)]
    scafo_grigio(f,ponte_,l,b)
    def orlo(u):
        """Half beam and height of the deck."""
        for p,q in zip(ponte_,ponte_[1:]):
            if u <= q[0]:
                t = max(0.,(u-p[0])/(q[0]-p[0]))
                return (p[1]+(q[1]-p[1])*t)*b*.5, p[3]+(q[3]-p[3])*t
        return .01, 1.17
    # Foredeck: breakwater, windlass, missile hatches and two guns side by side.
    f.box(5.05,0.,1.08,.16,.18,.12,P)
    for s in (-1,1):
        f.lump(5.35,s*.09,1.12,.05,.035,.04,'Ghisa',n=6)
        f.beam((4.7,0.,1.1),(4.45,s*.4,1.06),.02,.1,G)
        g = f.child(.44*l,s*orlo(.44)[0]*.72,.72,90.+90.*s-9.*s)
        g.lump(0.,-.03,0.,.05,.03,.08,'Ghisa',n=6)
    f.box(3.72,0.,.98,.98,.74,.1,G)
    for i in range(6):
        for j in range(4):
            f.box(3.72+(i-2.5)*.15,(j-1.5)*.17,1.035,.125,.14,.012,'Grigio navale chiaro')
    for s in (-1,1):
        cannoncino(f.child(2.78,s*.42,.9),.2,s*5.)
    # Bridge, the tall mast with its white dome, funnels, the long-range radar and the hangar.
    volume(f,-.1,2.52,b*.99,b*.9,.74,1.24,testa=.12,top=P)
    volume(f,.36,2.32,b*.9,b*.76,1.24,1.7,testa=.16,coda=.06,top=P)
    volume(f,.5,1.95,b*.66,b*.52,1.7,1.93,testa=.08,coda=.05,top=P)
    volume(f,.72,1.68,.86,.36,1.93,3.02,testa=.34,coda=.26)
    k = f.child(2.32-.105,0.,1.53,90.)
    k.box(0.,.0,0.,b*.76,.05,.17,G)
    for i in range(9):
        pannello(k,(i-4)*.138,-.032,0.,.116,.125,vetri[(5,4,3,4,5,4,3,4,5)[i]])
    for s in (-1,1):
        h = f.child(1.35,s*b*.405,1.53,90.+90.*s)
        for i in range(7):
            pannello(h,(i-3)*.2,-.012,.0,.15,.115,vetri[(4,3,5,2)[(i+s)%4]])
        for i in range(8):
            pannello(f.child(1.2,s*b*.474,1.02,90.+90.*s),(i-3.5)*.28,-.012,0.,.06,.06,vetri[(4,3)[i%2]])
        f.box(2.02,s*b*.42,1.6,.4,.16,.04,P)                               # wings of the bridge
        f.box(1.2,s*.24,2.35,.2,.03,.2,'Grigio navale chiaro')
        f.lump(.62,s*.5,1.83,.13,.13,.15,'Smalto',n=10,bands=6)
    f.lump(1.17,0.,3.24,.29,.29,.3,'Smalto',n=28,bands=16)
    tornio(f.child(1.17,0.,2.98),[(0.,.24),(.06,.24),(.1,.2)],G,14)
    f.tube((.82,0.,2.7),(.74,0.,4.1),.032,G,.014,n=6)
    for z,w in ((3.35,.62),(3.62,.42)):
        f.box(.78,0.,z,.03,w,.025,G)
    f.lump(.74,0.,4.13,.03,.03,.04,'Rossa di via',n=6)
    for x0,h in ((-.72,2.2),(-2.35,2.05)):
        volume(f,x0-.36,x0+.36,.82,.5,1.2,h,testa=.12,coda=.08,top='Nero')
        volume(f,x0-.27,x0+.24,.5,.44,h-.002,h+.1,'Nero',testa=.02,coda=.02)
        for s in (-1,1):
            h2 = f.child(x0,s*.3,1.62,90.+90.*s)
            for i in range(4):
                h2.box(0.,-.055,(i-1.5)*.07,.42,.03,.03,P)
    volume(f,-2.95,-.1,b*.94,b*.86,.74,1.22,top=P)
    volume(f,-3.72,-2.82,b*.96,b*.86,.74,1.72,testa=.05,coda=.03,top=P)
    tornio(f.child(-3.02,0.,1.72),[(0.,.26),(.3,.17),(.52,.15)],G,12)
    r = f.child(-3.02,0.,2.26,58.)
    r.shape([(-.62,-.02,.0),(.62,-.02,.0),(.62,.1,.46),(-.62,.1,.46),(-.62,.07,-.02),(.62,.07,-.02),(.62,.19,.44),(-.62,.19,.44)],[(0,1,2,3),(5,4,7,6),(1,5,6,2),(4,0,3,7),(3,2,6,7),(4,5,1,0)],'Grigio scuro')
    for i in range(6):
        r.beam((-.5+.2*i,-.03,.0),(-.5+.2*i,.09,.46),.02,.03,P)
    r.box(0.,.13,-.06,.3,.16,.1,G)
    pannello(f.child(-3.69,0.,1.2,-90.),0.,-.03,0.,1.02,.8,P)
    cannoncino(f.child(-3.45,0.,1.72),.15,180.)
    for s in (-1,1):
        scafo(f.child(-1.55,s*b*.41,1.3,0.),.74,.24,'Arancio','Nero',.95)
        f.line([(-1.8,s*b*.3,1.22),(-1.8,s*b*.45,1.62),(-1.8,s*b*.52,1.6)],.018,G,n=4)
        f.line([(-1.25,s*b*.3,1.22),(-1.25,s*b*.45,1.62),(-1.25,s*b*.52,1.6)],.018,G,n=4)
        for i in range(4):
            f.tube((-.5+.2*i,s*b*.46,1.3),(-.36+.2*i,s*b*.46,1.3),.05,'Smalto',n=7)
    # Flight deck with its circle, and the helicopter that is lashed down on it.
    ring = [(-4.88+.62*cos(2*pi*i/32),.62*sin(2*pi*i/32)) for i in range(32)]
    for p,q in zip(ring,ring[1:]+ring[:1]):
        f.beam((*p,.746),(*q,.746),.045,.008,'Smalto')
    for u,v,w,t in ((-4.88,0.,.36,.05),(-4.7,0.,.05,.42),(-5.06,0.,.05,.42)):
        f.box(u,v,.746,w,t,.006,'Smalto')
    elicottero(f.child(-4.75,0.,.75,4.),1.)
    # Rails and the men who stand along them.
    e = Frame('Marina Militare • Equipaggio')
    for s in (-1,1):
        spots = [(-.49+.02*i) for i in range(50) if not (-.3 < -.49+.02*i < .205)]
        for u in spots[::2]:
            y, z = orlo(u)
            f.tube((u*l,s*(y-.03),z),(u*l,s*(y-.03),z+.13),.007,'Grigio navale chiaro',n=3)
        for group_ in ([u for u in spots if u < 0.],[u for u in spots if u > 0.]):
            f.line([(u*l,s*(orlo(u)[0]-.03),orlo(u)[1]+.13) for u in group_[::2]],.006,'Grigio navale chiaro',n=3)
        for i,u in enumerate(spots):
            if i%2 or u > .47:
                continue
            y, z = orlo(u)
            px, pd = mondo(f,u*l,s*(y-.1))
            marinaio(e.child(px,pd,mare+.03+z,verso+90.*s-90.),rng)
        for i in range(5):
            px, pd = mondo(f,(-.5-.55*i),s*b*.4)
            marinaio(e.child(px,pd,mare+.03+1.22,verso+90.*s-90.),rng)
        # The number on both bows.
        a, h = (.315*l,orlo(.315)[0]), .3
        c = (.425*l,orlo(.425)[0])
        g, w = muro(f,(a[0],-a[1]),(c[0],-c[1])) if s < 0 else muro(f,(c[0],c[1]),(a[0],a[1]))
        def su(points, mat, g=g):
            g.face([(u,.072-.13*(z/.96)**1.4*1.02,z) for u,z in points],mat)
        scritta(lambda points,mat: su([(u-.02,z+.46) for u,z in points],mat),'547',.3,.24,.026,'Numeri')
    asta(f,-6.02,0.,.74,.72,.56,.25,'Bandiere • nave')
    f.tube((6.12,0.,1.15),(6.16,0.,1.62),.012,'Smalto',n=4)
    tricolour('Bandiere • bompresso',*mondo(f,6.15,0.),f.p(0.,0.,1.62).z,.26,('3a8560','fcf9f1','c63b30'),.2,vertical=True)
    segna([mondo(f,*p) for p in rettangolo(l*.9,b)],mare+1.3)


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


def cespuglio(f, r, rng, fiore=None):
    """A clipped or flowering bush."""
    g = f.child(name='Terrace flowers • giardini')
    famiglia, tone = rng.choice((('Ficus',3),('Ficus',4),('Pino',4),('Olivo',2)))
    g.spray(0.,0.,r*.55,r,r,r*.75,'%s %d'%(famiglia,tone),rng,n=5,shades=['%s %d'%(famiglia,i) for i in range(7)])
    if fiore is not None:
        for i in range(6):
            a = 2.4*i+rng.random()
            g.lump(r*.72*cos(a),r*.72*sin(a),r*rng.uniform(.8,1.5),r*.26,r*.26,r*.24,'Fiore %d'%fiore,rng,n=5,bands=2)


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
    alza = .004 if abs(ux) > .7 else 0.                                    # the mouldings of two walls meet at the corner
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
            g.box(0.,-.012,z-.015+alza,w,.035,.035,cornice)
    if fine:
        # The plinth, corner stones and a heavy cornice on dentils.
        g.box(0.,-.012,pie+.05+alza,w,.03,.12,zoccolo)
        for s in (-1,1):
            for i in range(int((gronda-pie-.2)/.2)):
                if libero(s*(w*.5-.06),pie+.1+.2*i):
                    g.box(s*(w*.5-(.06 if i%2 else .045)),-.012-.5*alza,pie+.2+.2*i+alza,.12 if i%2 else .09,.03,.13,cornice)
        g.box(0.,-.045,gronda-.03+alza,w,.13,.06,cornice)
        g.box(0.,-.029,gronda-.09+alza,w,.08,.05,cornice)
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
    low = min(terreno(*p) for p in lotto)-.2
    piana = rng.random() < .55 if piana is None else piana
    stile = rng.choice(('Stucco','Stucco','Pietra chiara','Smalto')), rng.choice(persiane), rng.choice(('Pietra','Pietra grigia','Pietra chiara'))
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


# --- The old town ----------------------------------------------------------------------------

riservati = []


def riserva(loop, margine=.0):
    """Keep a plot free of houses."""
    x, d = centro(loop)
    riservati.append([(x+(p-x)*(1.+margine/max(.1,hypot(p-x,q-d))),d+(q-d)*(1.+margine/max(.1,hypot(p-x,q-d)))) for p,q in loop])


def libero(loop, passo=.35):
    """Whether a plot is clear of the monuments."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    for x in np.arange(min(xs),max(xs)+.01,passo).tolist():
        for d in np.arange(min(ds),max(ds)+.01,passo).tolist():
            if dentro(loop,x,d,-.02) and any(in_giro(r,x,d) for r in riservati):
                return False
    return True


def vicoli(loop, rng, blocco, strada):
    """Cut a quarter into blocks with narrow lanes between them."""
    if len(loop) < 3:
        return []
    if area(loop) < blocco*rng.uniform(.8,1.5):
        return [loop]
    a, b = max(zip(loop,loop[1:]+loop[:1]), key=lambda e: hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]))
    way = atan2(b[1]-a[1],b[0]-a[0])
    def span(t):
        s = [x*cos(t)+d*sin(t) for x,d in loop]
        return max(s)-min(s)
    if span(way+pi/2) > span(way):
        way += pi/2
    size = span(way)
    way += rng.gauss(0.,.1)
    u, v = cos(way), sin(way)
    x, d = centro(loop)
    c = x*u+d*v+rng.uniform(-.12,.12)*size
    return vicoli(taglia(loop,u,v,c-strada*.5),rng,blocco,strada)+vicoli(taglia(loop,-u,-v,-c-strada*.5),rng,blocco,strada)


def schiera(parts, alto, rng, name, toni, vicino, piana=.8, terra=.32):
    """Build houses from near to far, so that every one knows what stands before it."""
    todo, tint = [], None
    for p in sorted(parts,key=lambda p: centro(p)[1]):
        x, d = centro(p)
        if not in_quadro(x,d,terra,4.):
            continue
        todo.append((p,terra+alto(x,d)+rng.uniform(-.24,.24)))
    for p,h in todo:
        segna(p,h)
    for p,h in todo:
        x, d = centro(p)
        tint = rng.choice([t for t in toni if t != tint])
        casa(Frame('%s %d'%(name,int((d+70.)/6.))),p,h,rng,tint,vicino(x,d),rng.random() < piana)
    print('CASE',name,len(todo),flush=True)


duomo_at = -15.4, 6.6, 6.               # the crossing of the cathedral, and its turn
municipio_at = -9.0, 9.9, 12.
domenico_at = -20.8, 4.9, 24.


def citta_vecchia(rng):
    """The island town: palaces along the Mar Grande, lanes and flat roofs behind them."""
    costa = [(x,interpola(costa_sud,x)+1.72) for x in (-34.,-28.,-21.,-16.,-12.6,-10.35)]
    fronte_mare = [*costa,(-10.35,-.7),(-12.6,-.35),(-16.,.3),(-21.,1.25),(-28.,2.9),(-34.,4.4)]
    dietro = [(-34.,4.85),(-28.,3.35),(-21.,1.7),(-16.,.75),(-10.35,-.25),(-10.35,5.3),(-12.4,7.4),(-12.4,13.),(-20.,12.2),(-34.,10.8)]
    file = []
    # The first row looks at the sea in one line, broken by a few lanes.
    line = curva([(x,d) for x,d in costa],.3)
    i = 0
    while i < len(line)-4:
        n = rng.choice((6,7,8,9))
        j = min(len(line)-1,i+n)
        p, q = line[i], line[j]
        file.append([p[:2],q[:2],accanto(q,-2.25),accanto(p,-2.25)])
        i = j+(1 if rng.random() < .3 else 0)
    schiera([p for p in file if libero(p) and area(p) > .8],lambda x,d: 2.35,rng,'Città vecchia • mare',vecchia[:1]+vecchia[1:],lambda x,d: True,.75)
    convex = [[(-34.,4.85),(-28.,3.35),(-21.,1.75),(-21.,12.1),(-34.,10.8)],[(-20.6,1.65),(-16.,.8),(-10.35,-.2),(-10.35,5.3),(-20.6,5.3)],[(-20.6,5.7),(-12.5,5.7),(-12.5,13.),(-20.6,12.1)],[(-11.6,12.),(-8.,12.),(-8.,14.),(-11.6,13.4)]]
    lots = [h for loop in convex for b in vicoli(loop,rng,8.5,.4) for h in lotti(b,rng,2.7)]
    lots = [h for h in lots if len(h) > 2 and area(h) > .5 and libero(h)]
    schiera(lots,lambda x,d: 1.95 if d < 5. else 1.95-.11*(d-5.),rng,'Città vecchia • case',vecchia,lambda x,d: d < 7.)


def colonna(f, h, r, name='Marmo'):
    """A fluted Doric column of stone drums, with its swelling, echinus and slab."""
    n, m = 18, 8
    rows = []
    for j in range(m+1):
        t = j/m
        q = r*(1.-.24*t+.05*sin(pi*t))
        rows.append([(q*(1. if i%2 else .9)*cos(pi*i/n),q*(1. if i%2 else .9)*sin(pi*i/n),h*t) for i in range(2*n)])
    f.shape([p for row in rows for p in row],[(2*n*j+i,2*n*j+(i+1)%(2*n),2*n*(j+1)+(i+1)%(2*n),2*n*(j+1)+i) for j in range(m) for i in range(2*n)],'Tufo')
    for j in range(1,5):
        q = r*(1.-.24*j/5.+.05*sin(pi*j/5.))
        tornio(f,[(h*j/5.-.008,q*1.005),(h*j/5.+.008,q*1.005)],'Pietra',24,lid=False)
    tornio(f,[(h,.76*r),(h+.05,.8*r),(h+.16,1.2*r),(h+.19,1.2*r)],'Tufo',24)
    f.box(0.,0.,h+.26,2.6*r,2.6*r,.14,'Tufo')


def piazza_castello(rng):
    """The square before the castle, the columns of the temple of Poseidon and the town hall."""
    f = Frame('Tempio di Poseidone')
    z = .32
    f.box(-5.15,8.25,z+.05,3.3,1.75,.1,'Pietra')
    f.box(-5.15,8.25,z+.13,3.05,1.5,.08,'Tufo')
    for x in (-5.75,-4.55):
        colonna(f.child(x,8.1,z+.17),2.0,.29)
    g = f.child(-6.35,8.62,z+.17)
    tornio(g,[(0.,.3),(.34,.29)],'Tufo',20)
    for i in range(9):
        a = 2*pi*i/9
        f.box(-5.15+2.0*cos(a),8.25+1.25*sin(a),z+.1,.03,.03,.2,'Ghisa')
    # The town hall: three storeys, a balcony and a clock.
    x, d, turn = municipio_at
    m = Frame('Palazzo di Città',x,d,z,turn)
    w, l, h = 3.9, 2.4, 2.15
    prisma(m,rettangolo(w,l),-.05,h,'Intonaco Avorio','Graniglia')
    s = m.child(0.,-l*.5)
    for u in (0.,):
        prisma(m,rettangolo(1.3,l+.16,u),-.05,h+.1,'Intonaco Avorio','Graniglia')
    for i in range(5):
        s.box(0.,-.012,.08+.12*i,w,.03,.09,'Pietra chiara')
    for zz,o in ((.7,.05),(h-.03,.08)):
        s.box(0.,-o*.5,zz,w+.08,.04+o,.07,'Marmo')
        s.box(0.,-.08-o*.5,zz,1.34,.04+o,.07,'Marmo')
    for i in range(7):
        u = w*((i+.5)/7-.5)
        o = -.08 if i == 3 else 0.
        arco(s.child(u,o-.014,.03),.24,.34,.12,.04,'Marmo',vetri[(3,4,5,4,3,4,5)[i]],7)
        finestra(s.child(0.,o),u,.84,.22,.42,rng,'Marmo','Persiana verde',True,True)
        finestra(s.child(0.,o),u,1.5,.2,.3,rng,'Marmo','Persiana verde',True)
    balcone(s.child(0.,-.08),0.,.82,1.1,rng,False,.2,True)
    top = s.child(0.,-.03,h+.1)
    top.box(0.,.14,.27,.9,.3,.54,'Intonaco Avorio')
    top.box(0.,.14,.56,1.06,.42,.06,'Marmo')
    top.prism([(-.5,.59),(.5,.59),(0.,.8)],-.05,.38,'Marmo')
    ring = [(.19*cos(2*pi*i/20),.3+.19*sin(2*pi*i/20)) for i in range(20)]
    top.face([(1.18*a,-.024,.3+(b-.3)*1.18) for a,b in ring],'Pietra')
    top.face([(a,-.034,b) for a,b in ring],'Lampadina')
    top.beam((0.,-.042,.3),(0.,-.042,.44),.022,.008,'Ghisa')
    top.beam((0.,-.042,.3),(.09,-.042,.34),.022,.008,'Ghisa')
    asta(s,0.,-.36,.86,.62,.42,.2)
    tetto(m,rettangolo(w-.34,l-.34),h+.02,.28,(),coppi[1],.04)
    balaustra(m,[(-w*.5+.05,-l*.5+.04),(-.66,-l*.5+.04)],h,.17)
    balaustra(m,[(.66,-l*.5+.04),(w*.5-.05,-l*.5+.04)],h,.17)
    for x,d,tone in ((-8.05,7.15,'Rosso'),(-7.35,7.5,'Smalto'),(-7.75,6.45,'Rosso'),(-6.9,6.7,'Smalto'),(-8.7,6.5,'Smalto')):
        ombrellone(f.child(x,d,z),.33,tone,.5)
    for x,d in ((-7.7,8.5),(-3.55,11.05),(-6.4,11.75),(-3.3,13.4),(-5.4,13.6),(-7.9,12.4)):
        lampione(f.child(x,d,z-.02),1.1,2,luce=x in (-7.7,-3.55,-5.4),watt=5.)
    for x,d,a in ((-4.7,12.9,20.),(-6.1,13.8,10.),(-3.7,11.8,95.)):
        panchina(f.child(x,d,z,a),.5)
    for x,d,s_ in ((-4.9,14.6,.95),(-6.9,13.6,.8)):                          # flower beds
        prisma(f,[(x+s_*cos(2*pi*i/18),d+.55*s_*sin(2*pi*i/18)) for i in range(18)],z-.02,z+.06,'Pietra chiara','Prato')
        for i in range(7):
            cespuglio(f.child(x+.72*s_*cos(.9*i),d+.38*s_*sin(.9*i),z+.06),.12,rng,i%4)
    segna([mondo(m,*p) for p in rettangolo(w,l)],z+h)
    riserva([mondo(m,*p) for p in rettangolo(w+.6,l+.7)])
    m.light('Palazzo di Città',(-1.,-3.,.7),16.,.3,'ffd8a0',(0.,-1.2,1.5))
    f.light('Tempio di Poseidone',(-5.1,6.4,.6),14.,.25,'ffd190',(-5.1,8.1,1.6))


def balaustra(f, line, z, h=.26):
    """Stone balusters between posts along (x, d) points of a frame."""
    for j,(a,b) in enumerate(zip(line,line[1:])):
        g, w = muro(f,a,b,z)
        g.box(0.,0.,h-.02+.003*(j%2),w,.08,.045,'Marmo')
        g.box(0.,0.,.025,w,.09,.05,'Pietra chiara')
        n = max(2,round(w/.14))
        for i in range(n):
            g.box(w*((i+.5)/n-.5),0.,h*.5,.045,.045,h-.07,'Marmo')
        g.box(-w*.5,0.,h*.5+.015,.11,.11,h+.05,'Marmo')


def cattedrale(rng):
    """San Cataldo: a long nave, the arcaded drum of its dome under a low tiled cone, and the bell tower."""
    x, d, turn = duomo_at
    f = Frame('San Cataldo',x,d,.32,turn)
    nave_ = rettangolo(5.4,1.9,-1.6)
    prisma(f,nave_,-.05,1.75,'Tufo')
    tetto(f,nave_,1.75,.42,(1,3),coppi[1],.06)
    for s in (-1,1):
        a = rettangolo(5.,.8,-1.7,s*1.3)
        prisma(f,a,-.05,1.05,'Tufo','Tufo')
        tetto(f,a,1.05,.3,(),coppi[2],.05)
    t = rettangolo(1.8,3.6)
    prisma(f,t,-.05,1.8,'Tufo')
    tetto(f,t,1.8,.42,(0,2),coppi[1],.06)
    fronte_ = f.child(0.,-1.8)
    for i in range(7):
        g = f.child(-4.05+.68*i,-1.7)
        arco(g.child(0.,-.01,.5),.16,.22,.08,.035,'Pietra chiara',vetri[(3,4,2,5,3,4,2)[i]],6)
    arco(fronte_.child(0.,-.01,1.02),.26,.4,.13,.05,'Pietra chiara',vetri[4],8)
    arco(fronte_.child(0.,-.01,.02),.42,.4,.21,.06,'Pietra chiara','Porta',8)
    # Blind arcade round the drum.
    r = .98
    z = f.child(0.,0.,2.0)
    tornio(z,[(-.35,r+.05),(.02,r+.05),(.02,r),(1.0,r),(1.02,r+.08),(1.1,r+.08)],'Tufo',32,lid=False)
    for i in range(16):
        a = 360.*i/16
        g = z.child(0.,0.,0.,a+90.).child(0.,-r)
        g.tube((0.,-.03,.06),(0.,-.03,.72),.032,'Pietra chiara',n=6)
        g.box(0.,-.03,.75,.1,.09,.06,'Pietra chiara')
        k = z.child(0.,0.,0.,a+101.25).child(0.,-r*cos(pi/16)-.004)
        arco(k.child(0.,0.,.76),.27,.0,.13,.035,'Pietra chiara',None,6,1.2)
        if i%2 == 0:
            arco(k.child(0.,-.012,.2),.12,.3,.06,.025,'Pietra chiara',vetri[(4,3)[i%4 == 0]],5)
    tornio(z,[(1.1,r+.1),(1.5,.34),(1.52,.3)],coppi[0],32)
    tornio(z,[(1.5,.2),(1.8,.18),(1.82,.26),(1.86,.26),(2.04,.03)],'Pietra chiara',10)
    z.tube((0.,0.,2.),(0.,0.,2.3),.014,'Ghisa',n=4)
    z.box(0.,0.,2.22,.13,.015,.015,'Ghisa')
    c = f.child(2.3,1.3)
    w = .98
    prisma(c,rettangolo(w,w),-.05,3.55,'Tufo')
    for h in (1.75,2.62,3.52):
        c.box(0.,0.,h,w+.12,w+.12,.07,'Pietra chiara')
    for a in (0.,90.,180.,270.):
        g = c.child(0.,0.,0.,a).child(0.,-w*.5)
        for u in (-.2,.2):
            arco(g.child(u,-.008,2.8),.2,.34,.1,.035,'Pietra chiara','Ombra',7)
        arco(g.child(0.,-.008,1.95),.22,.3,.11,.04,'Pietra chiara','Ombra',7)
    tornio(c.child(0.,0.,3.55),[(0.,.56),(.22,.52),(.62,.05)],coppi[1],8)
    c.tube((0.,0.,4.1),(0.,0.,4.42),.012,'Ghisa',n=4)
    segna([mondo(f,*p) for p in rettangolo(8.,3.5,-1.)],2.1)
    riserva([mondo(f,*p) for p in rettangolo(8.2,4.7,-1.2,-.35)])
    f.light('San Cataldo',(0.,-3.2,1.1),20.,.3,'ffd49a',(0.,0.,2.6))


def san_domenico(rng):
    """San Domenico Maggiore on its height, with a rose window and the double stair before it."""
    x, d, turn = domenico_at
    f = Frame('San Domenico',x,d,.32,turn)
    a = rettangolo(1.9,4.2,0.,2.1)
    prisma(f,a,-.05,2.1,'Tufo')
    tetto(f,a,2.1,.62,(0,2),coppi[0],.04)
    f.prism([(-1.0,0.),(1.0,0.),(1.0,2.15),(0.,2.95),(-1.0,2.15)],-.12,.14,'Tufo')
    for s in (-1,1):
        f.beam((s*1.04,-.09,2.13),(0.,-.09,2.98),.09,.16,'Pietra chiara')
        f.box(s*.93,-.14,1.05,.13,.06,2.1,'Pietra chiara')
    ring = [(cos(2*pi*i/18),sin(2*pi*i/18)) for i in range(18)]
    f.face([(.36*u,-.128,1.88+.36*v) for u,v in ring],'Pietra chiara')
    f.face([(.27*u,-.136,1.88+.27*v) for u,v in ring],vetri[4])
    for i in range(6):
        t = pi*i/6
        f.beam((-.27*cos(t),-.142,1.88-.27*sin(t)),(.27*cos(t),-.142,1.88+.27*sin(t)),.026,.012,'Pietra chiara')
    arco(f.child(0.,-.125,.62),.4,.42,.2,.08,'Pietra chiara','Porta',9)
    f.box(0.,-.5,.3,1.7,.76,.62,'Tufo')
    for s in (-1,1):
        for i in range(8):
            f.box(s*(.92+.1*i),-.5,.3*(1.-i/8.)+.02,.1,.6,.6*(1.-i/8.),'Pietra')
    c = f.child(1.35,2.6)
    prisma(c,rettangolo(.7,.7),-.05,3.1,'Tufo')
    for g in (c.child(0.,-.35),c.child(-.35,0.,0.,-90.)):
        arco(g.child(0.,-.008,2.4),.28,.3,.14,.04,'Pietra chiara','Ombra',7)
    c.box(0.,0.,3.1,.84,.84,.07,'Pietra chiara')
    tornio(c.child(0.,0.,3.13),[(0.,.36),(.22,.3),(.36,.06)],'Tufo',10)
    segna([mondo(f,*p) for p in rettangolo(2.,4.2,0.,2.1)],2.4)
    riserva([mondo(f,*p) for p in rettangolo(3.6,6.2,0.,1.5)])


def ponte_di_pietra():
    """The low stone bridge of Porta Napoli ties the island to the mainland."""
    a, b = (-23.4,13.3), (-20.7,28.4)
    f = Frame('Ponte di Porta Napoli')
    g, w = muro(f,a,b,mare)
    n, k, top, side = 8, 8, .98, .52
    s = w/n
    for i in range(n):
        x0 = -w*.5+s*i
        for e in (-1,1):
            line = [(x0+s*.5-s*.4*cos(pi*j/k),.12+.58*sin(pi*j/k)) for j in range(k+1)]
            pts = [(x0,-.4),(line[0][0],-.4),*line,(line[-1][0],-.4),(x0+s,-.4)]
            for (p,h),(q,r) in zip(pts,pts[1:]):
                if q-p > 1e-6:
                    quad = [(p,e*side,h),(q,e*side,r),(q,e*side,top),(p,e*side,top)]
                    g.face(quad if e < 0 else quad[::-1],'Muraglia')
            for (p,h),(q,r) in zip(line,line[1:]):
                g.beam((p,e*(side+.015),h),(q,e*(side+.015),r),.07,.05,'Pietra chiara')
        for (p,h),(q,r) in zip(line,line[1:]):
            g.face([(p,-side,h),(p,side,h),(q,side,r),(q,-side,r)],'Muraglia')
        if i:
            g.tube((x0,-side-.02,-.4),(x0,-side-.02,.42),.13,'Muraglia',.05,n=6)
            g.tube((x0,side+.02,-.4),(x0,side+.02,.42),.13,'Muraglia',.05,n=6)
    g.face([(-w*.5,-side,top),(w*.5,-side,top),(w*.5,side,top),(-w*.5,side,top)],'Asfalto')
    for e in (-1,1):
        g.box(0.,e*side,top+.07,w,.09,.16,'Pietra chiara')
        for i in range(6):
            lampione(g.child(-w*.5+w*(i+.5)/6,e*side,top+.12),.8,1,luce=False)
    for i in range(6):
        auto(g.child(-w*.42+w*.16*i,.2 if i%2 else -.2,top+.01,180.*(i%2)),.42,vernici[(3*i+2)%len(vernici)])


def molo_foraneo(rng):
    """The mole of the yacht harbour: a concrete crown on broken rock, with a green light at its head."""
    f, k = Frame('Molo Sant Eligio'), Frame('Molo Sant Eligio • scogliera')
    line, w = curva(molo,.5), .62
    for a,b in zip(line,line[1:]):
        (p,q), (r,s) = [(accanto(v,-w*.5),accanto(v,w*.5)) for v in (a,b)]
        f.face([(*p,-.5),(*q,-.5),(*s,-.5),(*r,-.5)],'Cemento')
        f.face([(*q,mare-.4),(*s,mare-.4),(*s,-.5),(*q,-.5)],'Cemento')
        f.face([(*r,mare-.4),(*p,mare-.4),(*p,-.5),(*r,-.5)],'Cemento')
    for a in curva(molo,.13):
        for s in (-1,1):
            for _ in range(2):
                o = w*.5+abs(rng.gauss(.05,.24))
                x, d = accanto(a,s*o)
                r = rng.uniform(.1,.23)
                k.child(x,d,mare+.42*max(0.,w*.5+.42-o)+rng.uniform(-.05,.05),rng.uniform(0.,360.)).lump(0.,0.,0.,r*1.15,r*rng.uniform(.7,1.),r*.75,
                    'Scoglio bagnato' if o > w*.5+.34 and rng.random() < .7 else rng.choice(('Scoglio','Scoglio chiaro','Pietra grigia')),rng,n=5)
    x, d = line[-1][:2]
    g = Frame('Molo Sant Eligio • fanale',x,d,-.5)
    tornio(g,[(-1.05,.52),(.04,.48)],'Cemento',16)
    tornio(g,[(.04,.2),(.12,.2),(.14,.12),(.85,.085),(.87,.17),(.92,.17)],'Verde',12)
    tornio(g,[(.92,.075),(1.06,.075)],'Verde di via',10)
    tornio(g,[(1.06,.12),(1.16,.03)],'Verde',10)
    g.light('Molo Sant Eligio',(0.,-.4,1.1),4.,.12,'6af0b4')
    for i in range(3,len(line)-2,6):
        lampione(f.child(*line[i][:2],-.5),.8,1,luce=False)


def ringhiera(f, line, r, z, step=1, h=.22, mat='Ghisa'):
    """Iron rails along a sampled line, r metres to its right."""
    pts = [(*accanto(p,r),terreno(*accanto(p,r))+z) for p in line[::step]]
    for a,b in zip(pts,pts[1:]):
        for k,q in ((h,.013),(.55*h,.008)):
            f.tube((a[0],a[1],a[2]+k),(b[0],b[1],b[2]+k),q,mat,n=4)
    for x,d,k in pts:
        f.tube((x,d,k),(x,d,k+h),.014,mat,n=4)


def corso_di_mezzo(rng):
    """The street on the wall of the old town above the Mar Grande, with its parapet, cars, lamps and palms."""
    line = curva([(x,d) for x,d in costa_sud if x > -40.][:-1]+[(-9.95,-4.77)],.4)
    f, w = Frame('Banchine'), Frame('Muraglia della città vecchia')
    parete(w,[p[:2] for p in line],mare-.35,'Muraglia',.32,.0)
    nastro(f,line,-.16,-.0,.0,'Pietra chiara')
    s = Frame('Lungomare vecchio')
    nastro(s,line,-1.36,-.72,.014,'Asfalto')
    for a,b in zip(line,line[1:]):
        g, n = muro(s,accanto(a,-.07),accanto(b,-.07),.32)
        g.box(0.,0.,.09,n,.13,.18,'Muraglia')
        g.box(0.,0.,.19,n+.01,.17,.035,'Pietra chiara')
    for i in range(3,len(line),6):                                         # buttresses of the wall
        g, n = muro(w,accanto(line[i-1],.0),accanto(line[i],.0),0.)
        g.shape([(-.22,-.34,mare-.35),(.22,-.34,mare-.35),(.22,.02,mare-.35),(-.22,.02,mare-.35),(-.22,-.02,.12),(.22,-.02,.12),(.22,.02,.12),(-.22,.02,.12)],[(0,1,5,4),(1,2,6,5),(3,0,4,7),(4,5,6,7)],'Muraglia')
    for i in range(5,len(line)-1,7):
        p = line[i]
        x, d = accanto(p,-.42)
        if in_quadro(x,d):
            lampione(s.child(x,d,.32,degrees(p[2])),1.05,2,watt=5.)
    for i in range(2,len(line)-1,6):
        p = line[i]
        x, d = accanto(p,-1.2 if i%4 else -.88)
        if in_quadro(x,d) and rng.random() < .8:
            auto(s.child(x,d,.334,degrees(p[2])+(180. if i%4 else 0.)),.52,rng.choice(vernici),rng.random() < .2)
    r = Frame('Scogli della città vecchia')
    for p in curva([(x,d) for x,d in costa_sud if x > -40.],.16):
        for _ in range(rng.choice((1,1,2,2,3))):
            o = abs(rng.gauss(.0,.3))
            x, d = accanto(p,o+.1)
            if in_quadro(x,d):
                s_ = rng.uniform(.1,.24)
                r.child(x,d,mare+(.02 if o > .3 else .14)*rng.random(),rng.uniform(0.,360.)).lump(0.,0.,0.,s_,s_*rng.uniform(.6,.95),s_*.65,'Scoglio bagnato' if o > .3 and rng.random() < .7 else rng.choice(('Scoglio','Scoglio chiaro')),rng,n=5)


# --- The new town ----------------------------------------------------------------------------

ci, si = cos(inclina), sin(inclina)
argine = foce[0]*ci+foce[1]*si           # the right bank in the plan of the streets


def pianta(a, b):
    """A point of the street plan of the new town: a metres to the right of the canal, b metres along it."""
    return (a+argine)*ci-b*si, (a+argine)*si+b*ci


def in_pianta(x, d):
    return x*ci+d*si-argine, d*ci-x*si


costa_dx = lungomare[:-1]+[(destra(d),d,pi/2+inclina) for d in np.arange(foce[1],12.5,.4).tolist()]
strada = curva([accanto(p,1.35) for p in costa_dx[::7]],.4)      # the middle of the road along the water
largo = 1.95                             # from the edge of the quay to the houses


def dietro_la_riva(loop):
    """The part of a plot that lies behind the promenade."""
    for _ in range(7):
        if len(loop) < 3:
            return []
        worst = (largo-.02,None)
        n = len(loop)
        for i in range(n):
            for t in (0.,.25,.5,.75):
                x, d = loop[i][0]+t*(loop[(i+1)%n][0]-loop[i][0]), loop[i][1]+t*(loop[(i+1)%n][1]-loop[i][1])
                p = min(costa_dx,key=lambda q: (q[0]-x)**2+(q[1]-d)**2)
                r = (x-p[0])*sin(p[2])-(d-p[1])*cos(p[2])
                if r < worst[0]:
                    worst = r, p
        if worst[1] is None:
            return loop
        p = worst[1]
        u, v = sin(p[2]), -cos(p[2])
        loop = taglia(loop,-u,-v,-(p[0]*u+p[1]*v)-largo)
    return []


righe = [(4.05,8.28)]                    # the blocks between the cross streets. The road from the bridge runs at 8.75
while righe[-1][0] > -66.:
    righe.append((righe[-1][0]-.88-(4.2,4.6,4.)[len(righe)%3],righe[-1][0]-.88))
colonne = [(largo+4.95*k,largo+4.95*k+4.05) for k in range(8)]


def isolati(rng):
    """The regular blocks of the nineteenth century: cornices, balconies, terraces and tiled roofs."""
    walk, road = Frame('Marciapiedi'), Frame('Strade del borgo')
    lots = []
    for b0,b1 in righe:
        for k,(a0,a1) in enumerate(colonne):
            if k == 0:
                a1 += .0
            loop = dietro_la_riva([pianta(a0-6.*(b1 < -7.)*(k == 0),b0),pianta(a1,b0),pianta(a1,b1),pianta(a0-6.*(b1 < -7.)*(k == 0),b1)])
            loop = pulisci(loop,.3) if loop else []
            if len(loop) < 3 or area(loop) < 1.2:
                continue
            x, d = centro(loop)
            if not in_quadro(x,d,0.,5.):
                continue
            prisma(walk,gonfia(loop,.17) if area(loop) > 3. else loop,-.1,.045,'Pietra')
            lots += [p for p in (pulisci(q,.12) for q in lotti(loop,rng,5.6)) if len(p) > 2 and area(p) > .6 and libero(p)]
    def alto(x, d):
        a, b = in_pianta(x,d)
        return 2.75 if b < -1. else 2.55-.09*max(0.,b+1.)
    schiera(lots,alto,rng,'Borgo • case',borgo,lambda x,d: d < 6.,.62,0.)
    # Asphalt between the kerbs.
    for i,(b0,b1) in enumerate(righe):
        for k in range(8):
            a = colonne[k][1]+.45
            p, q = pianta(a-.27,b0-.45), pianta(a+.27,b0-.45)
            r, s = pianta(a+.27,b1+.45), pianta(a-.27,b1+.45)
            if all(riva_ok(*v) for v in (p,q,r,s)):
                road.face([(*v,.012) for v in (p,q,r,s)],'Asfalto')
        for k in range(8):
            a0, a1 = colonne[k][0]-.72, colonne[k][1]+.18
            loop = [pianta(a0,b1+.17),pianta(a1,b1+.17),pianta(a1,b1+.71),pianta(a0,b1+.71)]
            if all(riva_ok(*v) for v in loop):
                road.face([(*v,.016) for v in loop],'Asfalto')


def riva_ok(x, d, r=1.02):
    p = min(costa_dx,key=lambda q: (q[0]-x)**2+(q[1]-d)**2)
    return (x-p[0])*sin(p[2])-(d-p[1])*cos(p[2]) > r and -64. < d < 13.


def gonfia(loop, t):
    """An outline moved outwards by t metres."""
    wide = [(-1e3,-1e3),(1e3,-1e3),(1e3,1e3),(-1e3,1e3)]
    for u,v,c in lati(loop):
        wide = taglia(wide,-u,-v,t-c)
    return wide


palazzo_at = 17.3, -11.9, -40.           # the government palace, turned towards the Rotonda


def palazzo_del_governo(rng):
    """Brasini's palace: carparo and brick, a tall arcade between two towers with bells, and bronze eagles."""
    x, d, turn = palazzo_at
    f = Frame('Palazzo del Governo',x,d,0.,turn)
    w, l, h = 5.8, 3.4, 3.1
    prisma(f,rettangolo(w,l),-.1,h,'Mattone','Graniglia')
    g = f.child(0.,-l*.5)
    g.box(0.,-.03,.42,w+.06,.08,.86,'Carparo')
    for i in range(6):
        g.box(0.,-.075,.12+.14*i,w+.07,.02,.105,'Carparo')
    g.box(0.,-.07,.88,w+.12,.18,.07,'Tufo')
    for z,o in ((2.42,.06),(h-.02,.12),(h+.1,.16)):
        g.box(0.,-o,z,w+.1,.12+o,.09,'Tufo')
    for i in range(5):                                                     # the loggia of the middle
        u = (i-2)*.6
        arco(g.child(u,-.05,.02),.36,.42,.18,.06,'Tufo','Ombra' if i != 2 else 'Porta',9)
        arco(g.child(u,-.02,1.),.4,.95,.2,.07,'Tufo',vetri[(3,4,5,4,3)[i]],9)
    for i in range(6):
        u = (i-2.5)*.6
        g.box(u,-.09,1.66,.13,.14,1.44,'Carparo')
        g.box(u,-.1,2.35,.18,.18,.08,'Tufo')
        g.box(u,-.1,.97,.18,.18,.08,'Tufo')
    for i in range(5):
        finestra(g,(i-2)*.6,2.55,.24,.32,rng,'Tufo','Persiana bruna',True)
    for s in (-1,1):
        t = f.child(s*(w*.5-.55),-l*.5+.5)
        q = 1.36
        prisma(t,rettangolo(q,q),-.1,4.35,'Mattone','Carparo')
        for a in (0.,-90.,90.):
            k = t.child(0.,0.,0.,a).child(0.,-q*.5)
            k.box(0.,-.03,.42,q+.05,.08,.86,'Carparo')
            for z in (.9,2.44,3.2,4.3):
                k.box(0.,-.04,z,q+.12,.1,.08,'Tufo')
            for e in (-1,1):
                for i in range(12):
                    k.box(e*(q*.5-.08),-.012,1.02+.115*i,.16 if i%2 else .11,.03,.095,'Carparo')
            arco(k.child(0.,-.012,.1),.34,.36,.17,.05,'Tufo',vetri[4],8)
            finestra(k,0.,1.2,.3,.56,rng,'Tufo','Persiana bruna',True,True)
            finestra(k,0.,2.58,.26,.36,rng,'Tufo','Persiana bruna',True)
            arco(k.child(0.,-.012,3.36),.52,.42,.26,.08,'Tufo','Ombra',10)
        t.box(0.,0.,4.42,q+.24,q+.24,.12,'Tufo')
        for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
            t.box(i*q*.46,j*q*.46,4.6,.16,.16,.26,'Tufo')
            t.lump(i*q*.46,j*q*.46,4.78,.07,.07,.09,'Tufo',n=7)
        t.lump(0.,-q*.36,3.62,.12,.12,.13,'Bronzo',n=9,bands=4)
        # An eagle over each end of the loggia.
        e = g.child(s*1.62,-.12,2.48)
        e.lump(0.,0.,.2,.09,.09,.18,'Bronzo',n=7,bands=4)
        e.lump(0.,-.05,.42,.05,.07,.05,'Bronzo',n=6)
        for r in (-1,1):
            e.shape([(r*.04,0.,.32),(r*.32,.03,.5),(r*.28,.03,.12),(r*.06,0.,.06)],[(0,1,2,3),(3,2,1,0)],'Bronzo')
    for a in (-90.,90.):                                                   # the sides
        k = f.child(0.,0.,0.,a).child(0.,-w*.5)
        k.box(.3,-.03,.42,l-.7,.08,.86,'Carparo')
        for z in (.88,2.42,h-.02):
            k.box(0.,-.05,z,l,.12,.08,'Tufo')
        for i in range(3):
            u = (.75-.72*i)*(1. if a > 0. else -1.)
            finestra(k,u,1.2,.26,.52,rng,'Tufo','Persiana bruna',True,True)
            finestra(k,u,2.56,.22,.3,rng,'Tufo','Persiana bruna',True)
    tetto(f,rettangolo(w-1.6,l-.9,0.,.3),h+.08,.3,(),coppi[1],.05)
    asta(g,0.,-.2,h+.14,.9,.6,.2)
    segna([mondo(f,*p) for p in rettangolo(w,l)],h+.3)
    riserva([mondo(f,*p) for p in rettangolo(w+1.5,l+1.7,0.,-.35)])
    for u in (-2.,2.):
        f.light('Palazzo del Governo',(u,-4.2,.4),24.,.3,'ffcf94',(u*.8,-1.7,2.2))
    # The Rotonda in front of it, a round terrace above the sea.
    x, d, r = rotonda
    t = Frame('Rotonda Marinai d Italia',x,d)
    t.face([(1.7*cos(2*pi*i/36)+.35,1.7*sin(2*pi*i/36)+.2,.02) for i in range(36)],'Basolato')
    t.face([(1.1*cos(2*pi*i/36)+.35,1.1*sin(2*pi*i/36)+.2,.026) for i in range(36)],'Pietra chiara')
    t.face([(.95*cos(2*pi*i/36)+.35,.95*sin(2*pi*i/36)+.2,.032) for i in range(36)],'Prato')
    fontana = t.child(.35,.2)
    tornio(fontana,[(.0,.62),(.17,.62),(.2,.66),(.23,.66),(.23,.57),(.14,.55)],'Marmo',20,lid=False)
    tornio(fontana,[(.16,.57),(.17,.57)],'Acqua di fontana',20)
    for i in range(8):
        a = 2*pi*i/8
        cespuglio(t.child(.35+.82*cos(a),.2+.82*sin(a),.03),.09,rng,i%4)


monumento = pianta(.6,-7.35)


def marinai(rng):
    """The monument to the sailor: two bronze men who greet the ships in the canal."""
    x, d = monumento
    f = Frame('Monumento al Marinaio',x,d,0.,-28.)
    f.box(0.,0.,.05,.94,.94,.1,'Pietra')
    f.box(0.,0.,.14,.76,.76,.1,'Pietra chiara')
    f.shape([(-.31,-.31,.19),(.31,-.31,.19),(.31,.31,.19),(-.31,.31,.19),(-.24,-.24,.62),(.24,-.24,.62),(.24,.24,.62),(-.24,.24,.62)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Marmo')
    f.box(0.,-.29,.4,.3,.02,.16,'Bronzo')
    B = 'Bronzo antico'
    for s,a in ((-1,12.),(1,-10.)):
        m = f.child(s*.13,s*.03,.62,a)
        for e in (-1,1):
            m.tube((e*.073,.037*e,0.),(e*.055,0.,.512),.063,B,.076,n=7)
        m.tube((0.,0.,.488),(0.,0.,.805),.11,B,.14,n=9)
        m.tube((0.,0.,.805),(0.,0.,.927),.14,B,.055,n=9)
        m.lump(0.,0.,1.049,.071,.078,.095,B,n=9,bands=5)
        m.tube((0.,0.,1.11),(0.,0.,1.165),.095,B,.102,n=9)
        m.tube((s*.134,0.,.854),(s*.268,-.061,1.122),.041,B,n=6)                  # the raised arm with the cap
        m.tube((s*.268,-.061,1.122),(s*.244,-.11,1.16),.037,B,.029,n=6)
        m.lump(s*.244,-.122,1.21,.073,.073,.03,B,n=8)
        m.tube((-s*.134,0.,.854),(-s*.207,-.024,.586),.041,B,.034,n=6)
    f.light('Monumento al Marinaio',(-.7,-1.1,.12),5.,.12,'ffdcae',(0.,0.,1.))


def lungocanale(rng):
    """The promenade of the new town: rails, palms, lamps, the road with its cars, and the lower quay on the canal."""
    f, s = Frame('Banchine'), Frame('Lungomare • strada')
    line = [p for p in costa_dx if p[1] > -60.]
    nastro(s,strada,-.33,.33,.014,'Asfalto')
    for i in range(0,len(strada)-1,3):
        nastro(s,strada[i:i+2],-.015,.015,.02,'Smalto')
    mare_ = [p for p in line if p[1] < foce[1]+.2 and hypot(p[0]-rotonda[0],p[1]-rotonda[1]) > rotonda[2]+.0]
    x, d, r = rotonda
    giro = [(x+(r-.09)*cos(t),d+(r-.09)*sin(t)) for t in np.linspace(radians(118.),radians(262.),17).tolist()]
    b = Frame('Lungomare • balaustra')
    balaustra(b,giro[::-1],.0,.24)
    for part in ([p for p in mare_ if p[1] < rotonda[1]],[p for p in mare_ if p[1] > rotonda[1]]):
        balaustra(b,[accanto(p,.09) for p in part][::2]+[accanto(part[-1],.09)],0.,.24)
    canale = [p for p in line if foce[1]+.1 < p[1] < 6.2]
    ringhiera(Frame('Ringhiere'),canale,.08,0.,2)
    # The low quay below the wall, where the mussel boats tie up.
    z = -.76
    bassa = [p for p in line if foce[1]+.6 < p[1] < 6.2]
    nastro(f,bassa,-.42,0.,z,'Basolato')
    for p,q in zip(bassa,bassa[1:]):
        (a,b_), (c,e) = accanto(p,-.42), accanto(q,-.42)
        f.face([(c,e,mare-.35),(a,b_,mare-.35),(a,b_,z),(c,e,z)],'Conci')
    nastro(f,bassa,-.45,-.34,z+.02,'Pietra chiara')
    p = bassa[0]
    f.face([(*accanto(p,-.42),mare-.35),(p[0],p[1],mare-.35),(p[0],p[1],z),(*accanto(p,-.42),z)],'Conci')
    for i in range(9):                                                     # stairs down to it
        x, d = accanto(bassa[-6],-.12)
        f.child(x,d,0.,degrees(bassa[-6][2])).box(-.13*i,0.,-.42-.042*i,.13,.22,.76-.084*i,'Pietra')
    palms = Frame('Lungomare • palme')
    for i in range(3,len(line)-2,5):
        p = line[i]
        x, d = accanto(p,.62)
        if in_quadro(x,d,1.) and hypot(x-rotonda[0],d-rotonda[1]) > 2.2 and hypot(x-monumento[0],d-monumento[1]-.6) > 1.7 and not 5.6 < d < 11.:
            palma(palms.child(x,d,.0),rng.uniform(1.15,1.45),rng)
            tornio(s.child(x,d),[(.0,.17),(.05,.17)],'Pietra',8)
    for i in range(1,len(line)-2,8):
        p = line[i]
        x, d = accanto(p,.88)
        if in_quadro(x,d,1.) and not 8. < d < 11.:
            lampione(s.child(x,d,0.,degrees(p[2])+90.),1.1,2,watt=5.)
    for i in range(2,len(strada)-2,5):
        p = strada[i]
        if rng.random() < .8:
            left = i%2
            x, d = accanto(p,-.17 if left else .17)
            if in_quadro(x,d,1.):
                auto(s.child(x,d,.016,degrees(p[2])+(180. if left else 0.)),.54,rng.choice(vernici),rng.random() < .16)
    for i in range(6,len(line)-3,9):
        p = line[i]
        x, d = accanto(p,.4)
        if in_quadro(x,d) and not 7. < d < 11.:
            panchina(s.child(x,d,0.,degrees(p[2])+90.+90.),.5)


peripato = [pianta(9.6,9.35),pianta(22.4,9.35),pianta(22.4,12.),pianta(9.6,12.)]
ponti_at = 19.7, 2.2, -20.


def villa_peripato(rng):
    """The public garden above the inland sea: umbrella pines, palms and a small bandstand."""
    f = Frame('Continuous park')
    prisma(f,peripato,-.05,.05,'Pietra','Prato')
    for a,b in ((9.6,22.4),):
        f.face([(*pianta(a,10.5),.056),(*pianta(b,10.5),.056),(*pianta(b,10.85),.056),(*pianta(a,10.85),.056)],'Ghiaia')
    g = Frame('Villa Peripato • alberi')
    for i in range(34):
        a, b = 9.95+12.2*((i*.618034)%1.), 9.6+2.2*((i*.754878)%1.)
        if 10.35 < b < 11. or abs(a-15.6) < .8 and b < 10.6:
            continue
        x, d = pianta(a,b)
        k = g.child(x,d,.05)
        if i%4 == 0:
            palma(k,rng.uniform(1.5,1.9),rng,False)
        elif i%4 == 1:
            albero(k,'Courtyard trees',rng.choice(('Ficus','Pino')),rng.uniform(1.1,1.5),.62,rng,6)
        else:
            pino(k,rng.uniform(1.6,2.1),rng,count=8)
    x, d = pianta(15.6,9.95)
    k = Frame('Villa Peripato • cassa armonica',x,d,.05)
    tornio(k,[(0.,.62),(.16,.62)],'Pietra chiara',8)
    for i in range(8):
        a = pi/8+pi*i/4
        k.tube((.54*cos(a),.54*sin(a),.16),(.54*cos(a),.54*sin(a),.86),.022,'Ghisa',n=5)
    tornio(k,[(.86,.7),(.9,.7),(1.08,.42),(1.2,.08),(1.3,.03)],'Verde scuro',8)


def concattedrale():
    """Gio Ponti's Gran Madre di Dio: a white sail of two pierced walls above a low church."""
    x, d, turn = ponti_at
    f = Frame('Concattedrale',x,d,0.,turn)
    f.box(0.,1.9,.75,3.6,3.2,1.5,'Calce')
    f.box(0.,.4,.55,4.6,.5,1.1,'Calce')
    for i in range(9):
        arco(f.child(-1.92+.48*i,.14,.05),.24,.5,.0,.035,'Smalto',vetri[(3,4,5,2)[i%4]],2)
    def cella(u, z, w, h, y, spesso):
        """One bay of the sail: a panel with a tall hexagonal opening."""
        a, b = w*.5, h*.5
        ring = [(-.56*a,-.3*b),(0.,-.78*b),(.56*a,-.3*b),(.56*a,.3*b),(0.,.78*b),(-.56*a,.3*b)]
        rim = [(-a,-b),(0.,-b),(a,-b),(a,b),(0.,b),(-a,b)]
        points = [(u+p,y+e,z+q) for e in (0.,spesso) for part in (rim,ring) for p,q in part]
        quads = []
        for k in range(6):
            m = (k+1)%6
            quads += [(k,m,6+m,6+k),(6+k,6+m,18+m,18+k),(12+m,12+k,18+k,18+m)]
        f.shape(points,quads,'Smalto')
    for y,alti,w in ((.55,(5,7,8,8,7,5),3.7),(.98,(4,6,7,7,6,4),3.4)):       # two sails of three bays, with a slot between them
        c, h = (w-.22)/6, .42
        for i,n in enumerate(alti):
            u = (i-2.5)*c+(.11 if i > 2 else -.11)
            for k in range(n):
                cella(u,1.05+h*(k+.5),c,h,y,.1)
            z = 1.05+h*n
            f.prism([(u-c*.5,z),(u+c*.5,z),(u+c*.5,z+(.28 if i < 3 else .06)),(u-c*.5,z+(.06 if i < 3 else .28))],y,.1,'Smalto')
    f.box(0.,.76,1.18,3.6,.44,.12,'Calce')
    f.face([(-2.6,-1.9,.02),(2.6,-1.9,.02),(2.6,-.3,.02),(-2.6,-.3,.02)],'Pietra chiara')
    for i in range(3):
        f.face([(-2.3+1.6*i,-1.7,.03),(-.9+1.6*i,-1.7,.03),(-.9+1.6*i,-.6,.03),(-2.3+1.6*i,-.6,.03)],'Acqua di fontana')
    segna([mondo(f,*p) for p in rettangolo(3.6,3.2,0.,1.9)],1.6)
    riserva([mondo(f,*p) for p in rettangolo(5.4,6.4,0.,.9)])
    f.light('Concattedrale',(-1.2,-2.2,.3),22.,.3,'fff0d8',(0.,.6,2.6))
    f.light('Concattedrale',(1.2,-2.2,.3),22.,.3,'fff0d8',(0.,.6,3.))


def scogliera(rng):
    """Blocks of stone at the foot of the sea wall of the new town."""
    f = Frame('Lungomare • scogliera')
    for p in curva([q[:2] for q in lungomare if q[1] < -19.4][::3],.2):
        for _ in range(rng.choice((1,2,2,3))):
            o = abs(rng.gauss(.1,.3))
            x, d = accanto(p,-o)
            if in_quadro(x,d,mare):
                s = rng.uniform(.12,.28)
                f.child(x,d,mare+(.02 if o > .35 else .16)*rng.random(),rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*rng.uniform(.65,.95),s*.68,'Scoglio bagnato' if o > .35 and rng.random() < .7 else rng.choice(('Scoglio','Scoglio chiaro','Pietra grigia')),rng,n=5)


def giardini(rng):
    """The square behind the bridge with its trees, and the low palace of the admiral at the wall of the arsenal."""
    f = Frame('Continuous park')
    loop = [pianta(1.9,9.35),pianta(6.4,9.35),pianta(6.4,11.7),pianta(1.9,11.7)]
    prisma(f,loop,-.05,.05,'Pietra','Prato')
    cross = [pianta(*p) for p in ((3.9,9.35),(4.4,9.35),(4.4,11.7),(3.9,11.7))]
    f.face([(*p,.056) for p in cross],'Ghiaia')
    trees = Frame('Giardini • alberi')
    for a,b in ((2.4,9.9),(3.3,10.9),(2.5,11.3),(4.9,9.9),(5.7,10.8),(5.,11.4),(3.4,9.8),(6.,9.8)):
        x, d = pianta(a+rng.uniform(-.1,.1),b+rng.uniform(-.1,.1))
        if rng.random() < .3:
            palma(trees.child(x,d,.05),1.5,rng,False)
        else:
            albero(trees.child(x,d,.05),'Courtyard trees',rng.choice(('Ficus','Ficus','Pino')),rng.uniform(.95,1.25),.52,rng,5)
    x, d = pianta(5.9,14.2)
    a = Frame('Ammiragliato',x,d,basso,degrees(inclina))
    w, l, h = 4., 1.8, 1.32
    prisma(a,rettangolo(w,l),-.05,h,'Intonaco Rosa antico','Graniglia')
    tetto(a,rettangolo(w,l),h,.3,(),coppi[0],.1)
    g = a.child(0.,-l*.5)
    for z in (.72,h-.04):
        g.box(0.,-.03,z,w+.06,.08,.06,'Marmo')
    for i in range(7):
        u = w*((i+.5)/7-.5)
        finestra(g,u,.3,.2,.32,rng,'Stucco','Persiana verde',True)
        finestra(g,u,.84,.2,.34,rng,'Stucco','Persiana verde',True)
    asta(a,0.,0.,h+.24,.9,.5,.2)
    segna([mondo(a,*p) for p in rettangolo(w,l)],basso+h)
    f = Frame('Muro dell Arsenale')                                        # the wall of the arsenal
    p, q = pianta(1.2,12.35), pianta(40.,12.35)
    f_, w = muro(f,p,q)
    f_.box(0.,0.,.22,w,.12,.95,'Intonaco Paglia')
    f_.box(0.,0.,.72,w,.2,.06,'Pietra')


# --- The arsenal and the inland sea --------------------------------------------------------------

def nave_grigia(f, l, rng, numero=None):
    """A smaller grey ship of the fleet, bow towards +x."""
    b, G, P = .135*l, 'Grigio navale', 'Grigio ponte'
    h = .06*l
    scafo_grigio(f,[(-.5,.8,.7,h),(-.3,.98,.9,h),(.1,1.,.9,1.05*h),(.27,.86,.7,1.15*h),(.4,.5,.3,1.3*h),(.47,.24,.08,1.42*h),(.505,.012,.004,1.5*h)],l,b)
    cannoncino(f.child(.32*l,0.,1.2*h),.022*l)
    volume(f,-.05*l,.22*l,b*.94,b*.84,h,h+.045*l,testa=.01*l,top=P)
    volume(f,.03*l,.2*l,b*.8,b*.66,h+.045*l,h+.085*l,testa=.012*l,top=P)
    k = f.child(.2*l-.006*l,0.,h+.071*l,90.)
    for i in range(5):
        pannello(k,(i-2)*.018*l,-.004,0.,.014*l,.013*l,vetri[(5,4,3,4,5)[i]])
    volume(f,.06*l,.14*l,.055*l,.025*l,h+.085*l,h+.17*l,testa=.022*l,coda=.018*l)
    f.lump(.1*l,0.,h+.185*l,.022*l,.022*l,.023*l,'Smalto',n=9,bands=5)
    f.tube((.075*l,0.,h+.16*l),(.07*l,0.,h+.27*l),.003*l,G,n=4)
    for x in (-.03,-.17):
        volume(f,(x-.03)*l,(x+.03)*l,.06*l,.04*l,h+.03*l,h+.1*l,testa=.008*l,top='Nero')
    volume(f,-.3*l,-.05*l,b*.88,b*.78,h,h+.05*l,top=P)
    volume(f,-.33*l,-.24*l,b*.9,b*.8,h,h+.08*l,top=P)
    f.tube((-.12*l,0.,h+.05*l),(-.12*l,0.,h+.2*l),.004*l,G,n=4)
    f.box(-.12*l,0.,h+.17*l,.007*l,.08*l,.02*l,'Grigio scuro')


def capannone(f, w, l, h, rng, tono, naves=1):
    """A long workshop with gabled naves, glazed under the eaves."""
    s = w/naves
    for i in range(naves):
        x = (i+.5)*s-w*.5
        loop = rettangolo(s,l,x)
        for a,b in zip(loop,loop[1:]+loop[:1]):
            gable = a[1] == b[1]
            f.face([(*a,-.05),(*b,-.05),(*b,h),*([((a[0]+b[0])*.5,a[1],h+.17*s)] if gable else []),(*a,h)],tono)
        for e in (-1,1):
            quad = [(x+e*(s*.5+.03),-l*.5-.04,h-.006),(x+e*(s*.5+.03),l*.5+.04,h-.006),(x,l*.5+.04,h+.17*s),(x,-l*.5-.04,h+.17*s)]
            f.face(quad if e > 0 else quad[::-1],rng.choice((coppi[2],'Zinco','Zinco')))
        g = f.child(x,-l*.5)
        arco(g.child(0.,-.01,.0),s*.42,h*.5,s*.18,.05,'Pietra chiara',vetri[(3,4,5)[i%3]],8)
        for e in (-1,1):
            pannello(g,e*s*.36,-.01,h*.55,s*.12,h*.4,vetri[(2,3)[i%2]])


def arsenale(rng):
    """The naval arsenal along the Mar Piccolo: workshops, cranes, a floating dock and grey ships at the piers."""
    z = basso
    f = Frame('Arsenale • Officine')
    for a,b,w,l,h,n in ((9.6,17.7,3.,2.1,.72,3),(13.6,15.6,4.2,3.,1.1,3),(18.6,15.4,3.2,3.6,.95,2),(23.4,16.,4.2,3.2,1.1,3)):
        x, d = a, b
        capannone(f.child(x,d,z,degrees(inclina)*.6),w,l,h,rng,rng.choice(('Intonaco Paglia','Mattone','Intonaco Perla')),n)
        segna([(x-w*.5,d-l*.5),(x+w*.5,d-l*.5),(x+w*.5,d+l*.5),(x-w*.5,d+l*.5)],z+h+.1)
    p = Frame('Arsenale • Moli')
    for x,l in ((6.55,3.4),(13.2,3.6),(18.4,2.6)):
        d0 = interpola(arsenale_nord,x)-.3
        p.box(x,d0+l*.5,(z+mare-.35)*.5,.62,l,z-mare+.35,'Conci')
        p.box(x,d0+l*.5,z+.012,.66,l+.04,.03,'Cemento')
        for i in range(3):
            lampione(p.child(x-.2,d0+.7+i*l*.33,z+.02),.8,1,luce=False)
    for i,(x,d,l,yaw) in enumerate(((5.75,21.9,4.7,-93.),(7.4,22.1,4.9,-86.),(12.4,22.1,5.,86.),(17.6,21.7,4.3,-94.))):
        nave_grigia(Frame('Marina Militare • ormeggi %d'%i,x,d,mare+.02,yaw),l,rng)
    # A floating dock with a ship high and dry in it.
    b = Frame('Arsenale • Bacino galleggiante',15.6,22.4,mare,84.)
    b.box(0.,0.,.02,4.2,1.9,.34,'Ruggine')
    for s in (-1,1):
        b.box(0.,s*.86,.75,4.2,.2,1.3,'Ruggine')
        b.box(0.,s*.86,1.42,4.24,.26,.05,'Zinco')
        for i in range(8):
            b.box(-1.85+.53*i,s*.745,.75,.05,.03,1.1,'Porta')
    nave_grigia(b.child(-.1,0.,.36),3.5,rng)
    for i,(x,d,h,yaw) in enumerate(((4.55,18.2,2.5,.5),(9.1,19.4,2.7,2.4),(14.2,19.5,2.5,2.1),(19.8,19.6,2.8,2.6),(22.8,19.4,2.4,.8))):
        bd.put(bd.crane(h,'slewing',tone=('d9a83c','7f949c','c9853a')[i%3]),'Arsenale • gru %d'%i,x,d,z,yaw,haze=.08)
    for i in range(3):
        x = (6.,11.,17.)[i]
        p.light('Arsenale',(x,18.4,z+1.7),14.,.3,'ffd9a4')


def mitili(rng):
    """The mussel farms of the Mar Piccolo: rows of poles tied together with ropes, and lines of floats."""
    f, g = Frame('Mitili • pali'), Frame('Mitili • galleggianti')
    for x,d,m,n,a in ((-5.6,20.6,9,5,8.),(-10.6,18.2,8,5,14.),(-16.4,18.6,9,6,10.),(-9.4,23.4,10,5,5.),(-2.3,23.6,8,5,-6.),(-15.6,24.6,9,5,8.),(4.9,24.,7,4,-10.),(-26.4,20.,8,6,12.),(-6.6,26.6,9,3,4.),(9.6,27.2,8,3,-6.),(-17.4,26.6,7,3,6.)):
        k = f.child(x,d,mare,a)
        s, t = .4, .52
        tops = {}
        for i in range(m):
            for j in range(n):
                p, q, h = (i-(m-1)*.5)*s+rng.gauss(0.,.02), (j-(n-1)*.5)*t+rng.gauss(0.,.02), rng.uniform(.26,.42)
                lean = rng.gauss(0.,.02), rng.gauss(0.,.02)
                k.tube((p,q,-.25),(p+lean[0],q+lean[1],h),.021,'Palo',.017,n=5)
                tops[i,j] = p+lean[0]*.7, q+lean[1]*.7, h*.62
        for (i,j),p in tops.items():
            for q in (tops.get((i+1,j)),tops.get((i,j+1))):
                if q:
                    c = (p[0]+q[0])*.5, (p[1]+q[1])*.5, min(p[2],q[2])-.07
                    k.line([p,c,q],.007,'Corteccia',n=3)
    for x,d,l,a in ((-.2,22.,4.6,12.),(-12.6,21.4,4.4,8.),(6.6,22.6,1.6,-20.),(1.6,26.6,3.4,0.),(14.6,26.4,5.,-8.)):
        k = g.child(x,d,mare,a)
        for j in range(3):
            for i in range(int(l/.17)):
                k.lump(-l*.5+.17*i,(j-1)*.5+.03*sin(1.3*i+j),.02,.045,.045,.045,'Blu notte' if (i+j)%7 else 'Arancio',n=6)


def punta_penna(rng):
    """The long bridge over the narrows of the Mar Piccolo: haunched concrete girders on tall piers."""
    f = Frame('Ponte Punta Penna')
    (x0,d0), (x1,d1) = (22.4,20.6), (3.3,28.3)
    n, w = 14, .52
    z0, z1 = mare+.98, mare+.86
    long = hypot(x1-x0,d1-d0)
    g = f.child((x0+x1)*.5,(d0+d1)*.5,0.,degrees(atan2(d0-d1,x0-x1)))      # +x runs back to the arsenal
    s = long/n
    m = 8
    level = lambda x: z1+(z0-z1)*(x/long+.5)
    for i in range(n):
        a = -long*.5+s*i
        for e in (-1,1):
            line = []
            for j in range(m+1):
                t = j/m
                line.append((a+s*t,e*w*.4,level(a+s*t)-.1-.26*(2.*t-1.)**2))
            upper = [(p[0],p[1],level(p[0])-.03) for p in line]
            quads = [[line[j],line[j+1],upper[j+1],upper[j]] for j in range(m)]
            for q in quads:
                g.face(q if e < 0 else q[::-1],'Cemento')
        if i:
            for e in (-1,1):
                h = level(a)-.34
                g.tube((a,e*.13,mare-.35),(a,e*.13,h),.075,'Cemento',.06,n=8)
            g.box(a,0.,mare+.03,.46,.6,.16,'Conci')
    for e in (-1,1):
        g.box(0.,e*w*.5,.0+(z0+z1)*.5,long,.03,.13,'Smalto')
    g.face([(-long*.5,-w*.5,z1),(long*.5,-w*.5,z0),(long*.5,w*.5,z0),(-long*.5,w*.5,z1)],'Asfalto')
    for i in range(13):
        a = -long*.5+s*(i+.5)
        g.tube((a,w*.4,level(a)),(a,w*.4,level(a)+.42),.011,'Zinco',n=4)
        g.lump(a,w*.32,level(a)+.42,.045,.03,.022,'Lampada',n=5)
    for i in range(14):
        a = rng.uniform(-.49,.49)*long
        auto(g.child(a,.1 if i%2 else -.1,level(a)+.004,180.*(i%2)),.24,rng.choice(vernici),i%4 == 0)


# --- The far shore ---------------------------------------------------------------------------

def terra_lontana(site, loop, passo=.8):
    """Ground inside an outline, on the receding level of what stands on it, with a beach at the water."""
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
        if max(a[1],b[1]) < 31.:
            f.face([(*a,mare-.2),(*b,mare-.2),(*b,site.base(b[1])-.03),(*a,site.base(a[1])-.03)],'Sabbia lontana')


class Costa(bd.City):
    """A town of the kit with street lamps in proportion to its small houses."""
    def _lights(self):
        warm = bd._spark('ffb765',6.,self.haze,self.sky)
        for x,d,z in self._visible(self.sparks):
            if self.start < d < self.far and self.plots.fits(x,d,.08,.08):
                r = .035
                self.batch(d,'lamps').face([(x-r,d,z-r),(x+r,d,z-r),(x+r,d,z+r),(x-r,d,z+r)],warm)


riva_nord = [(-36.,28.2),(-27.,28.5),(-22.6,27.9),(-19.,28.6),(-15.4,28.1),(-13.,27.5),(-11.4,28.3),(-8.,28.7),(-4.6,28.2),(-2.6,28.6),(.8,28.8),(2.3,27.9),(3.3,27.4),(4.4,27.9),(5.4,28.8),(9.,28.4),(12.6,28.9),(16.,28.3),(20.,28.7),(25.,28.2),(36.,28.6),(36.,42.),(-36.,42.)]


def riva_lontana(rng):
    """Tamburi and the steelworks on the left, olive groves and the houses of Paolo VI behind the Mar Piccolo."""
    costa = Costa('Riva del Mar Piccolo',73,near=29.5,far=41.5,top=linea-.0075,level=mare+.09,turn=.14,shrink=.62,cell=(2.5,2.),street=.2,storey=.2,pitch=.17,haze=(.2,.46),start=27.)
    terra_lontana(costa,riva_nord)
    acciaieria(costa,rng)
    for p in curva(riva_nord[:-2],.3):                                     # tamarisks and reeds along the water
        if rng.random() < .62 and abs(p[0]) < 30.:
            costa.tree(p[0]+rng.uniform(-.1,.1),p[1]+rng.uniform(.12,.5),rng.uniform(.07,.17))
    def tipo(x, d):
        n = sin(1.3*x+.8*d)+cos(.7*x-1.9*d)
        if x < -4.5:
            return 'quarter' if d < 31.2 and n > -1.1 else 'industry' if 31. < d < 38. else 'copse' if n > -.6 else 'field'
        return 'quarter' if 11. < x < 19. and d < 32. and n > -.6 else 'villas' if n > .75 else 'copse' if n > -.9 else 'field'
    costa.fill(tipo,where=lambda x,d: all(in_giro(riva_nord,x+a,d+b) for a,b in ((.3,0.),(-.3,0.),(0.,-.25))),fit=True,paving='a59d80',lawn='7f8c58',crops=('a3a468','b9a873','8c9a62'),
               trees=('66774c','7f8c5e','929d72','56683f'),walls=('f7eedd','f0dcb4','e8c49e','ddd6c8'),roofs=('c9b9a2','b8a28a','bd7a58'),roof=('flat','flat','hip'),rise=.17,floors=(2,3,3),lamps=0,lit=.45,leafy=.6,pines=.25,parks=.04)
    costa.stats()


def acciaieria(sito, rng):
    """The steelworks: striped stacks with their plumes, blast furnaces, gasholders and the arched halls over the ore."""
    def posa(parts, name, x, d, turn=0., haze_=.16):
        bd.put(parts,'Acciaieria • '+name,x,d,sito.base(d)-.05,turn,haze=haze_)
    # The two halls that keep the dust of the ore from the town.
    f = Frame('Acciaieria • Parchi minerali')
    for x,d,w,l in ((-17.2,34.6,6.2,3.),(-10.9,35.6,6.,3.)):
        z, n, h = sito.base(d)-.05, 16, 1.02
        ring = [(w*.5*-cos(pi*i/n),h*sin(pi*i/n)**.74) for i in range(n+1)]
        for a,b in zip(ring,ring[1:]):
            f.face([(x+a[0],d-l*.5,z+a[1]),(x+b[0],d-l*.5,z+b[1]),(x+b[0],d+l*.5,z+b[1]),(x+a[0],d+l*.5,z+a[1])],'Capannone lontano')
        f.face([(x+a,d-l*.5,z+b) for a,b in ring][::-1],'Capannone lontano')
        for i in range(1,n):
            f.box(x+ring[i][0],d-l*.5-.02,z+ring[i][1]*.5,.05,.03,ring[i][1],'Zinco lontano')
        sito.reserve(x,d,w+.4,l+.5)
    # x, depth, height, bands, plume
    pile = [(-6.75,31.7,2.02,1,1.05),(-8.35,32.6,1.6,1,.85),(-9.75,31.9,1.32,1,0.),(-12.7,32.2,1.62,1,.95),(-14.4,32.8,1.2,0,.7),(-18.4,32.4,1.55,1,.9),(-20.4,33.2,1.2,1,0.),(-5.5,32.4,1.12,0,0.)]
    for i,(x,d,h,bands,smoke) in enumerate(pile):
        r = .042*h+.022
        posa(bd.chimney(h,r=r,tone='ddd5c9',bands='c63d2c' if bands else None),'ciminiera %d'%i,x,d)
        sito.reserve(x,d,.5,.5)
        if smoke:
            bd.plume('Acciaieria • ciminiera %d'%i,x,d,sito.base(d)-.05+.98*h,smoke,mouth=.8*r,lean=-1.5,wide=.2,haze=.26,seed=i+3,paint=False)
    g = Frame('Acciaieria • Altiforni')
    for x,d,s in ((-8.9,30.7,1.3),(-11.5,30.9,1.2),(-14.9,31.,1.25)):
        k, h = g.child(x,d,sito.base(d)-.05), s
        tornio(k,[(0.,.22*s),(.3*h,.26*s),(.62*h,.17*s),(.8*h,.14*s)],'Ruggine lontana',12)
        for a in (-1,1):
            for b in (-1,1):
                k.tube((a*.26*s,b*.22*s,0.),(a*.17*s,b*.15*s,1.02*h),.022*s,'Zinco lontano',n=4)
        for u in (.34,.62,.86,1.02):
            k.box(0.,0.,u*h,(.56-.18*u)*s,(.48-.14*u)*s,.03,'Zinco lontano')
        k.tube((.05,0.,.98*h),(.66*s,-.1,.3*h),.045*s,'Ruggine lontana',n=6)
        k.beam((-.95*s,-.13,0.),(-.08,-.13,h),.1*s,.06,'Zinco lontano')
        for e in range(3):
            tornio(k.child((.55+.26*e)*s,.16),[(0.,.1*s),(.5*h,.1*s),(.6*h,.02*s)],'Zinco lontano',10)
        k.box(-.55*s,.22,.17*s,.66*s,.4,.34*s,'Capannone lontano')
        k.lump(0.,-.26*s,.2*h,.045*s,.02,.05*s,'Colata',n=6)
        sito.reserve(x,d,2.2*s,.9)
    posa(bd.gasometer(1.05,tone='b08f78'),'gasometro',-16.9,31.4)
    posa(bd.gasometer(.8,tone='8f9ba1'),'gasometro b',-6.0,30.9)
    sito.reserve(-16.9,31.4,1.,.9)
    sito.reserve(-6.,30.9,.8,.8)
    for i,(x,d,w,l,h,n) in enumerate(((-19.4,31.2,3.2,1.3,.6,3),(-7.2,30.4,1.5,.9,.42,2),(-13.1,30.4,1.7,.8,.44,2))):
        posa(bd.hall(w,l,h,naves=n,wall='c4b096',roof='8f9ba1'),'laminatoio %d'%i,x,d)
        sito.reserve(x,d,w+.3,l+.3)


murge_piani = [((-31.,.3672),(-24.,.3656),(-19.,.3668),(-14.,.3652),(-9.,.3678),(-5.6,.3712),(-2.8,.3726),(.6,.3724),(3.4,.3712),(5.6,.3672),(8.,.3626),(10.4,.3606),(13.,.3612),(15.4,.3634),(18.4,.3628),(22.,.3648),(31.,.367)),
               ((-31.,.3752),(-24.,.3738),(-18.,.3746),(-12.,.3736),(-7.,.3752),(-3.,.3764),(1.,.3762),(4.4,.3744),(7.4,.3712),(10.6,.3688),(13.4,.3698),(17.,.3712),(21.,.3704),(26.,.3724),(31.,.374)),
               ((-31.,.3812),(-22.,.3806),(-14.,.3812),(-8.,.381),(-3.,.3806),(1.,.38),(5.,.3782),(9.,.3764),(13.,.3772),(17.,.3784),(21.,.3776),(26.,.3788),(31.,.38))]      # (u, top) of the crests, from far to near


def murge():
    """The Murge step up from the plain in olive terraces, with white towns along their edges."""
    for i,(name,d,hz,sky_,mist,seed,rock,cover) in enumerate((
            ('Murge lontane',182.,.6,.2,.3,5,('b3a489','938a78'),('6f8062','8c936c')),
            ('Murge di Martina Franca',160.,.42,.13,.3,9,('c0ad8c','a09379'),('66794f','929863')),
            ('Colline degli ulivi',138.,.24,.07,.24,14,('cbb68f','a9987a'),('5f7348','8a9359')))):
        foot = linea+(.004,.009,.014)[i]                                   # below the shore, for the last tab looks over it
        bd.mountains(name,[(u,(foot-top+.005)*lens.rise) for u,top in murge_piani[i]],d,foot,haze=hz,sky=sky_,mist=mist,soft=True,seed=seed,detail=.75,
                     lights=(0,(50,-26.,26.),(70,-26.,26.))[i],rock=rock,cover=cover,treeline=.92,rugged=(.32,.28,.26)[i],spread=(4.2,4.,3.8)[i])
    rng = Random(1310)
    for name,u,n,piano in (('Martina Franca',8.4,30,1),('Crispiano',-9.6,15,1),('Montemesola',5.6,17,2),('Grottaglie',15.6,26,2),('San Giorgio',20.4,14,1),('Statte',-20.,13,2),('Villa Castelli',12.4,12,1)):
        b = city_parts()
        for i in range(n):
            x, h, w = rng.gauss(0.,.5), rng.uniform(.1,.2), rng.uniform(.1,.19)
            b.block(x*1.5,rng.uniform(-.3,.3),-.05-.1*abs(x)-rng.random()*.16+h*.5,w,w,h,rng.choice(('f6efe0','efe2c8','e9dcc6','f8f4ea')))
        b.block(.1,0.,.12,.08,.08,.44,'efe2c8')
        depth = (182.,157.,135.)[piano]
        x, z = lens.at(u,interpola(murge_piani[piano],u)-.0046,depth)
        bd.put(b,name,x,depth,z,0.,haze=(.6,.36,.2)[piano],paint=True,sky=.1)


# --- Boats and people ------------------------------------------------------------------------------

def peschereccio(f, l, rng):
    """A blue trawler with her gallows, nets and boxes."""
    scafo(f,l,.35*l,'Blu','Smalto',1.35,True)
    f.box(.08*l,0.,.3*l,.24*l,.2*l,.22*l,'Smalto')
    f.box(.1*l,0.,.45*l,.2*l,.19*l,.13*l,'Smalto')
    f.box(.105*l,0.,.46*l,.205*l,.198*l,.06*l,'Cristallo')
    f.box(.1*l,0.,.525*l,.26*l,.24*l,.018*l,'Blu')
    f.tube((.02*l,0.,.5*l),(.0,0.,.86*l),.013*l,'Smalto',.008*l,n=5)
    f.lump(0.,0.,.87*l,.015*l,.015*l,.018*l,'Lampadina',n=5,bands=2)
    for s in (-1,1):
        f.tube((-.36*l,s*.12*l,.14*l),(-.33*l,s*.07*l,.52*l),.015*l,'Arancio',n=5)
        f.tube((-.33*l,s*.07*l,.52*l),(0.,0.,.8*l),.004*l,'Ghisa',n=3)
        f.tube((.0,0.,.82*l),(.48*l,0.,.22*l),.003*l,'Ghisa',n=3)
        for i in range(4):
            f.lump((-.2+.16*i)*l,s*.172*l,.12*l,.03*l,.014*l,.03*l,'Gomma',n=7)
    f.beam((-.33*l,-.08*l,.52*l),(-.33*l,.08*l,.52*l),.03*l,.03*l,'Arancio')
    f.tube((-.24*l,-.1*l,.2*l),(-.24*l,.1*l,.2*l),.055*l,'Verde',n=8)
    for i in range(5):
        f.box((-.14+.03*(i%2))*l,(i-2)*.045*l,.185*l,.07*l,.04*l,.04*l,rng.choice(('Arancio','Smalto','Celeste')))
    for x,s in ((-.2,.06),(-.3,-.07),(.38,0.)):
        persona(f.child(x*l,s*l,.13*l if x < 0. else .19*l,90.),rng,.3)


def pilotina(f, l):
    scafo(f,l,.34*l,'Nero','Arancio',1.25,True,'Arancio')
    f.box(-.02*l,0.,.27*l,.34*l,.24*l,.2*l,'Smalto')
    f.box(.0,0.,.3*l,.345*l,.246*l,.08*l,'Cristallo')
    f.box(-.02*l,0.,.38*l,.38*l,.27*l,.025*l,'Arancio')
    f.tube((-.06*l,0.,.38*l),(-.07*l,0.,.68*l),.012*l,'Smalto',n=4)
    f.lump(-.07*l,0.,.7*l,.02*l,.02*l,.024*l,'Rossa di via',n=5,bands=2)
    for s in (-1,1):
        for i in range(5):
            f.lump((-.4+.18*i)*l,s*.17*l*(1. if i < 4 else .9),.13*l,.03*l,.014*l,.03*l,'Gomma',n=6)


def palio(f, l, panni, rng):
    """A rowing boat of the Palio di Taranto: ten oars, a helmsman, and the colours of a quarter."""
    scafo(f,l,.17*l,'Smalto',panni,.62,deck='Legno')
    for i in range(5):
        x = (-.26+.13*i)*l
        for s in (-1,1):
            g = f.child(x,s*.035*l,.055*l)
            g.tube((0.,0.,0.),(-.05,0.,.17),.045,panni,.052,n=6)
            g.lump(-.06,0.,.225,.032,.032,.04,'Pelle',n=6,bands=3)
            g.tube((-.05,s*.03,.14),(.1,s*.07,.1),.014,'Pelle',n=4)
            f.tube((x+.09,s*.05*l,.055*l+.09),(x-.14,s*.27*l,-.0),.009,'Legno',n=4)
            f.beam((x-.13,s*.255*l,.005),(x-.165,s*.3*l,-.012),.035,.012,panni)
    g = f.child(-.4*l,0.,.055*l)
    g.tube((0.,0.,0.),(0.,0.,.24),.05,'Smalto',.055,n=6)
    g.lump(0.,0.,.3,.035,.035,.045,'Pelle',n=6,bands=3)


def gabbiano(f, l, bank):
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Smalto',n=6,bands=3)
    for s in (-1,1):
        f.shape([(.07*l,0.,.02*l),(-.09*l,0.,.02*l),(.08*l,s*.3*l,(.12+bank*s)*l),(-.05*l,s*.3*l,(.12+bank*s)*l),(-.06*l,s*.62*l,(.04+2.*bank*s)*l)],[(0,1,3,2),(2,3,4),(2,3,1,0),(4,3,2)],'Smalto')
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Smalto',n=5,bands=2)


def luci(f, l, alto=.0):
    """Side lights, a stern light, and a lamp at the masthead."""
    for s,tono in ((-1,'Verde di via'),(1,'Rossa di via')):
        f.lump(.36*l,s*.075*l,.16*l,.026,.026,.026,tono,n=5,bands=2)
    f.lump(-.47*l,0.,.16*l,.026,.026,.026,'Lampadina',n=5,bands=2)
    if alto:
        f.lump(.06*l,0.,alto*l,.03,.03,.035,'Lampadina',n=5,bands=2)


def boa(f, h, tono, luce):
    tornio(f,[(-.12,.2*h),(.06*h,.26*h),(.2*h,.22*h),(.24*h,.08*h)],tono,10)
    tornio(f,[(.24*h,.09*h),(.82*h,.05*h)],tono,6)
    f.lump(0.,0.,.9*h,.07*h,.07*h,.09*h,luce,n=7)


def in_mare(rng):
    """Everything afloat apart from the destroyer. The sea draws the wakes from the same list."""
    vele = 0
    for i,(kind,x,d,yaw,l,b,_) in enumerate(rotte[1:]):
        f = Frame('Barche • %s'%kind,x,d,mare+.015,yaw)
        if kind == 'pilotina':
            pilotina(f,l)
        elif kind == 'peschereccio':
            peschereccio(f,l,rng)
            for k in range(9):
                gabbiano(Frame('Gabbiani',x-1.6+rng.uniform(-1.3,1.2),d-.3+rng.uniform(-1.,1.),mare+rng.uniform(.9,2.1),rng.uniform(-40.,60.)),.46,rng.uniform(-.12,.12))
        elif kind == 'vela':
            vele += 1
            barca_a_vela(f,l,('Blu','Rosso','Blu notte','Turchese')[vele%4],1. if yaw < 90. else -1.)
            luci(f,l,1.26)
            f.box(-.02*l,0.,.14*l,.24*l,.188*l,.018*l,vetri[5])
            for u,s in ((-.3,.05),(-.36,-.05)):
                persona(f.child(u*l,s*l,.11*l,60.),rng,.26)
        elif kind == 'palio':
            palio(f,l,('Rosso','Verde')[i%2],rng)
        elif kind == 'gozzo':
            gozzo(f,l,('Blu','Turchese','Verde','Rosso','Celeste')[i%5],rng)
            persona(f.child(-.2*l,0.,.1*l,60.),rng,.27)
        else:
            motoscafo(f,l,('Blu','Rosso')[i%2])
            luci(f,l,.0)
    for x,d,tono,luce in ((1.,-9.6,'Rosso','Rossa di via'),(6.1,-10.4,'Verde','Verde di via'),(-2.6,-31.,'Giallo','Lampadina')):
        boa(Frame('Boe',x,d,mare),.85,tono,luce)


def darsena(rng):
    """The yacht harbour below the old town: floating piers with boats on both sides, behind a mole of rock."""
    f, b = Frame('Marina • pontili'), Frame('Marina • barche')
    k = 0
    for x0 in (-20.4,-17.2,-14.):
        d0 = interpola(costa_sud,x0)
        g = f.child(x0,d0-.4,0.,-10.)
        g.box(0.,-2.1,mare+.12,.34,4.2,.1,'Tavolato')
        for i in range(13):
            g.box(0.,-.14-.33*i,mare+.174,.345,.018,.01,'Palo')
        g.box(0.,.34,.3,.46,.5,.05,'Tavolato')
        g.beam((0.,.12,.3),(0.,-1.05,mare+.18),.24,.04,'Tavolato')
        for s in (-1,1):
            g.tube((s*.12,.12,.5),(s*.12,-1.05,mare+.38),.01,'Smalto',n=4)
            for q in (0.,.5,1.):
                z = .3+(mare-.12)*q
                g.tube((s*.12,.12-1.17*q,z),(s*.12,.12-1.17*q,z+.2),.01,'Smalto',n=4)
        for j in range(6):
            g.tube((-.2,-.6-.7*j,mare-.2),(-.2,-.6-.7*j,mare+.42),.03,'Smalto',n=6)
            for s in (-1,1):
                k += 1
                h = b.child(*mondo(g,s*.86,-.8-.66*j),mare+.02,-10.+(180. if s < 0 else 0.)+rng.uniform(-3.,3.))
                l = rng.uniform(1.,1.3)
                if rng.random() < .6:
                    barca_a_vela(h,l,('Blu','Blu notte','Rosso','Verde')[k%4],1.,False)
                else:
                    motoscafo(h,l*.94,('Blu','Rosso')[k%2])


def barche_dei_mitili(rng):
    """Small working boats along the low quay of the new town and below the castle."""
    f = Frame('Barche • ormeggiate')
    bassa = [p for p in costa_dx if foce[1]+1. < p[1] < 5.6]
    for i in range(1,len(bassa)-1,3):
        p = bassa[i]
        x, d = accanto(p,-.68)
        l = rng.uniform(.85,1.1)
        g = f.child(x,d,mare+.015,degrees(p[2])+(0. if i%2 else 180.)+rng.uniform(-3.,3.))
        if rng.random() < .75:
            gozzo(g,l,rng.choice(('Blu','Turchese','Verde','Rosso','Celeste','Giallo')),rng)
            if rng.random() < .5:
                g.box(-.05*l,0.,.16*l,.22*l,.2*l,.07*l,rng.choice(('Nero','Blu notte','Arancio')))
        else:
            motoscafo(g,l,'Blu')


def folla(rng):
    """People along the rails of the canal, on the castle and on the squares. Many wave at the ship."""
    f = Frame('Gente • canale')
    def lungo(line, r, passo, z=0., prob=.85, giro=0.):
        for i in range(0,len(line)-1):
            p, q = line[i], line[i+1]
            for t in np.arange(0.,1.,passo/hypot(q[0]-p[0],q[1]-p[1])).tolist():
                if rng.random() > prob:
                    continue
                x, d = accanto((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),p[2]),r+rng.uniform(-.03,.05))
                g = f.child(x,d,terreno(x,d)+z,degrees(p[2])+giro+rng.uniform(-30.,30.))
                h = .29*rng.uniform(.85,1.1)
                persona(g,rng,h/1.)
                if rng.random() < .35:
                    s = rng.choice((-1,1))
                    g.tube((s*.11*h,0.,.76*h),(s*.22*h,-.08*h,1.2*h),.032*h,'Pelle',n=4)
    canale = [p for p in costa_dx if foce[1] < p[1] < 6.4]
    lungo(canale,.24,.2,0.,.72,90.)
    lungo([(sinistra(d),d,pi/2+.096) for d in (11.2,12.2,13.2,14.2,15.2,16.2)],-.22,.24,0.,.7,-90.)
    lungo([(sinistra(d),d,pi/2+.096) for d in (5.2,6.,6.8,7.6,8.4)],-.2,.2,0.,.8,-90.)
    lungo([p for p in molo_castello if -4.6 < p[1] < 4.8],-.24,.34,-.76,.6,-90.)
    x, d, r = torri['San Cristoforo']
    for a in range(-66,60,15):
        t = radians(a)
        persona(f.child(x+(r-.4)*cos(t),d+(r-.4)*sin(t),cresta+.04,a+90.),rng,.29)
    spots = [(-4.6,-3.35,spalto,2),(-6.2,-2.9,spalto,2),(-2.9,1.,spalto,2),(-4.4,2.5,spalto,3),(-5.1,-5.3,.98,2),(-7.2,3.6,cresta+.12,2)]
    gente('Gente • castello',spots,rng,.29)
    gente('Gente • piazze',[(-3.7,10.2,.3,3),(-3.4,11.6,.28,4),(-7.,7.2,.32,2),(-6.8,11.,.32,3),(-4.6,12.6,.32,3),(-7.4,12.,.32,2),(5.9,8.9,0.,3),(6.4,10.2,0.,2),(13.1,-15.2,0.,3),(12.2,-17.,0.,2),(14.6,-17.,0.,3),(7.8,-7.6,0.,3),(9.5,-9.,0.,2)],rng,.3)


def davanti_al_ponte(rng):
    """Cars and people wait at the barriers until the bridge closes again."""
    f = Frame('Strada del ponte')
    z = .02
    f.face([(-2.95,9.35,terreno(-2.95,9.35)+z),(-2.95,10.3,terreno(-2.95,10.3)+z),(-5.4,11.4,.34),(-5.4,10.45,.34)][::-1],'Asfalto')
    f.face([(-5.4,10.45,.34),(-5.4,11.4,.34),(-7.6,11.9,.34),(-7.6,11.,.34)][::-1],'Asfalto')
    a = pianta(1.05,8.72)
    b = pianta(7.,8.72)
    g, w = muro(f,a,b,.02)
    g.face([(-w*.5,-.3,0.),(w*.5,-.3,0.),(w*.5,.3,0.),(-w*.5,.3,0.)],'Asfalto')
    for i in range(4):
        auto(g.child(-w*.5+.75+.72*i,.15,0.,180.),.54,vernici[(i*3+4)%len(vernici)],i == 2)
    for i in range(3):
        t = (i+.6)/3.4
        x, d = -3.3-2.1*t, 9.9+.95*t
        auto(f.child(x,d,terreno(x,d)+z+.005,-23.),.54,vernici[(i*2+5)%len(vernici)],i == 1)
    for x,d,a in ((-3.02,9.05,90.),(5.4,8.2,96.)):
        k = f.child(x,d,terreno(x,d),a)
        k.box(0.,0.,.14,.1,.1,.28,'Rosso')
        for i in range(7):
            k.tube((.05+.17*i,0.,.24),(.22+.17*i,0.,.24),.018,'Smalto' if i%2 else 'Rosso',n=5)
        k.lump(0.,0.,.34,.04,.04,.05,'Rossa di via',n=6)


def verde(rng):
    """Palms and trees of the old town, and a garden at the foot of the castle."""
    f = Frame('Giardini • città vecchia')
    for x,d,h in ((-7.6,7.4,1.5),(-3.4,12.6,1.5),(-4.6,13.4,1.6),(-6.4,13.2,1.5),(-8.1,6.6,1.4)):
        palma(f.child(x,d,terreno(x,d)),h,rng,False)
    for x,d in ((-3.1,14.),(-3.4,15.4),(-5.6,14.6),(-7.2,14.4)):
        albero(f.child(x,d,terreno(x,d)),'Avenue foliage',rng.choice(('Ficus','Pino')),1.05,.5,rng,5)
    c = Frame('Castello Aragonese • Corte')
    palma(c.child(-4.1,.5,.1),1.75,rng)
    for x,d in ((-5.5,.9),(-3.7,-.5)):
        albero(c.child(x,d,.1),'Courtyard trees','Ficus',.95,.4,rng,4)


def fari(rng):
    """Floodlights on the castle and the bridge, and lamps on the quays."""
    f = Frame('Castello Aragonese • Fari')
    for at,watts,to in (((-5.2,-10.2,-.6),46.,(-5.2,-6.,.4)),((-.9,-8.2,-.7),46.,(-2.,-4.4,.6)),((-8.6,-7.4,-.7),34.,(-7.3,-3.6,.6)),((.6,-5.,-.6),20.,(-1.2,-3.6,.5)),((-.6,.9,-.5),18.,(-2.,2.4,.8)),((-4.7,-.6,.6),12.,(-4.7,2.,.8))):
        f.light('Castello Aragonese',at,watts,.3,'ffcb8a',to)
    for x,d in ((-1.,6.9),(4.2,5.6)):
        f.light('Ponte Girevole',(x,d,.9),10.,.25,'dff0ff',(x+.4,d+2.,-.2))
    x, d, verso, l, b = nave
    s = Frame('Marina Militare • Fari',x,d,mare,verso)
    for u,z in ((4.2,2.6),(.4,3.2),(-4.6,2.4)):
        s.light('Cacciatorpediniere',(u,-.2,z),7.,.2,'ffe6c4',(u+.1,0.,.8))


# -------------------------------------------------------------------------------------------------

surface('Sabbia lontana','b3a57e',.9)
surface('Terra lontana','7f8b57',.9,texture=('63744a',(1.4,1.4,1.4),.01))
surface('Zinco lontano','8d9aa8',.6)
surface('Capannone lontano','9fa9ad',.6,texture=('808b91',(2.,2.,2.),.004))
surface('Ruggine lontana','a26a50',.7)
surface('Colata','ff8a3a',.4,glow=5.)
surface('Acqua di fontana','6fb7c6',.12,.2)
haze(['Cemento','Conci','Asfalto','Zinco','Smalto','Lampada','Grigio navale','Grigio navale chiaro','Grigio ponte','Grigio scuro','Nero','Palo','Corteccia','Blu notte','Arancio','Ruggine','Porta','Pietra chiara','Mattone','Intonaco Paglia','Intonaco Perla',
      'Cristallo','Blu','Rosso','Verde','Turchese','Celeste','Giallo','Legno','Graniglia','Guaina','Cotto','Cotto chiaro','Calce','Stucco',*vecchia,*coppi],9.,40.,.26)
haze(['Capannone lontano','Zinco lontano','Ruggine lontana','Sabbia lontana','Terra lontana'],-6.,44.,.34)
group('01  •  Mari')
mari()
group('02  •  Rive')
suolo()
piede_castello(Random(1486))
group('03  •  Castello Aragonese')
castello(Random(1492))
group('04  •  Ponte Girevole')
ponte(Random(1887))
group('05  •  Marina Militare')
cacciatorpediniere(Random(1958))
group('06  •  Città vecchia')
piazza_castello(Random(706))
cattedrale(Random(1071))
san_domenico(Random(1302))
corso_di_mezzo(Random(967))
ponte_di_pietra()
citta_vecchia(Random(968))
group('07  •  Borgo nuovo')
palazzo_del_governo(Random(1934))
marinai(Random(1974))
concattedrale()
isolati(Random(1865))
lungocanale(Random(1866))
giardini(Random(1867))
villa_peripato(Random(1936))
scogliera(Random(1937))
davanti_al_ponte(Random(1888))
group('08  •  Arsenale e Mar Piccolo')
arsenale(Random(1889))
mitili(Random(1700))
punta_penna(Random(1977))
group('09  •  Orizzonte')
murge()
riva_lontana(Random(1965))
group('10  •  Barche e gente')
in_mare(Random(1571))
darsena(Random(1573))
molo_foraneo(Random(1572))
barche_dei_mitili(Random(1574))
folla(Random(1575))
group('11  •  Verde e luci')
verde(Random(1924))
fari(Random(1925))
finish()

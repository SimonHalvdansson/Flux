"""Reggio Calabria. The Lungomare Falcomatà and the Arena dello Stretto, looking south-west (bearing 220 degrees) along the seafront.

The promenade runs away from the viewer on two levels: the walk with its palms above the beach, then lawns with old fig trees, then the Corso Vittorio Emanuele III with
its Liberty villas. The arena lies where a pier used to be, a half round of steps between two broad ramps that opens to the strait on the right. On the marble monument at the
water's edge stands the bronze Athena, who has faced the town since 2001. The lawn in front carries Opera, 46 columns of wire mesh.
On the left the town climbs in terraces, with the cathedral (212 degrees) and the castle (201), whose two towers stand on its far, southern edge. Beyond the strait follow Etna (235) and the hills of north-eastern Sicily.
Moved: Etna stands about twelve degrees nearer the middle than it does from here, and the cathedral was drawn closer to the sea and turned towards the viewer. The museum of the
bronzes lies behind the viewer and is left out. The monument is about twice as tall as it should be beside the people.
Drawn by eye: the villas, the squares, the town hall and all streets, the arrangement of the columns, the shapes of the monument and its statue, boats and colours.
Made up: the beach with its cabins, the bronze figures on the lawns, the church beside the main street.
"""
from math import atan2, ceil, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from civic import tricolour
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 22., 3.9
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
mare, largo, orizzonte = -1.1, 96., .434          # the lower walk is at zero
cala = lens.recede(13.,mare,largo,orizzonte)      # behind the arena sea and land fall away, so that the horizon climbs the frame


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Marmo','f8f4ea','ded5c6'), ('Marmo grigio','bdbab4','94918d'), ('Travertino','efe5d0','d3c3a4'), ('Travertino chiaro','f7f0e0','e0d3b9'), ('Travertino scuro','c9b591','a08a66'), ('Pietra','e4d6bc','c3b18f'),
        ('Lastrico','b8b0a2','958c7e'), ('Lastrico chiaro','e0d6c4','c0b49e'), ('Lastrico rosa','d6b09a','b58b75'), ('Cordolo','ece4d4','cdc2ad'), ('Asfalto','6d6e75','505159'), ('Marciapiede','d2c8b7','b0a594'),
        ('Muro del lungomare','e6dac2','bfae90'), ('Muro bagnato','877c69','5c5345'), ('Prato','86ab4d','5f8537'), ('Siepe','4f7436','345225'), ('Ghiaia','dccba7','baa47f'), ('Terra','b8976b','8f714a'),
        ('Corteccia','7d6550','534231'), ('Corteccia grigia','938677','6a5f53'), ('Legno','a0714c','6f4d33'), ('Tavolato','c09a6c','94714a'),
        ('Cotto','ba694b','8f4934'), ('Cotto chiaro','cf9b79','a5774f'), ('Graniglia','d3c8b6','ada18d'), ('Guaina','939089','716d68'), ('Calce','f6f0e4','dcd2be'), ('Duomo','fbf7ee','e2dac9'), ('Duomo in ombra','d9d0bf','b5aa96')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone,shade,course in (
        ('Bugnato','dcc9a3','b49b72',.2), ('Bugnato chiaro','ece0c8','c9b896',.2), ('Pietra dorata','d3ae78','a68049',.13), ('Pietra dorata scura','b58e5c','86643c',.13)):
    city_bond(surface(name,tone,.82,texture=(shade,(2.6,2.8,3.1),.014)),course=course)
for name,tone in (
        ('Smalto','fcf9f1'), ('Stucco','faf3e4'), ('Rosso','cd3429'), ('Blu','2467ab'), ('Blu notte','22365c'), ('Celeste','74b6da'), ('Verde','2f8a62'), ('Verde scuro','2b5a49'), ('Giallo','f4c13c'), ('Arancio','ec7730'),
        ('Rosa','de688d'), ('Lavanda','9c8dc6'), ('Turchese','3bb3ae'), ('Lime','a9cf46'), ('Nero','27282d'), ('Pelle','db9f77'), ('Pelle scura','ab7250'), ('Pelle chiara','edbb98'), ('Capelli','3a2a22'), ('Capelli chiari','a8804e'), ('Gomma','2b2b30'),
        ('Porta','6c4732'), ('Persiana verde','4d7c5c'), ('Persiana bruna','7c5842'), ('Persiana grigia','8b9393'), ('Infisso','f6f0e2'), ('Ombra','453b33'), ('Carena','8d3b30'), ('Vaso','c17b57'), ('Grigio ponte','737e86')):
    surface(name,tone,.55)
surface('Zinco','a5b1b8',.46,.2,('798790',(2.4,2.4,1.2),.006))
surface('Ghisa','2d3134',.42,.4)
surface('Ghisa verde','2f5a4a',.42,.25)
surface('Inox','c9cfd1',.25,.7)
surface('Bronzo','5d5138',.38,.55,('3f4a3c',(5.,5.,5.),.008))
surface('Bronzo chiaro','8a6f42',.36,.55,('5d4a2c',(6.,6.,6.),.008))
surface('Cristallo','304654',.2,.3)
surface('Lampada','ffd693',.32,glow=6.)
surface('Lampadina','ffe7b2',.32,glow=7.)
surface('Rossa di via','ff3a2c',.32,glow=6.)
city_paving(material('Lastrico chiaro'),.5,.34,radians(-4.))
city_paving(material('Lastrico'),.5,.34,radians(-5.))
coppi = [city_pantiles('Coppi '+name,tone,shade) for name,tone,shade in
         (('rossi','c97a50','914e35'), ('vecchi','b4714f','7e4b34'), ('chiari','d3905f','a2623f'), ('bruni','a77256','77503d'))]


def luminoso(name, tone, rough, metal, glow, share, shade=None):
    """A surface with a light of its own that follows the hours."""
    bs = surface(name,tone,rough,metal,shade and (shade,(7.,7.,7.),.01)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(glow)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',share.get(phase,0.),frame)


luminoso('Oro','f2b233',.3,.45,'ffb432',dict(dawn=.16,day=.1,evening=.2,dusk=.42,night=.5))
luminoso('Rete','f3efe4',.5,.1,'ffd9a2',dict(dawn=.06,evening=.05,dusk=.34,night=.5))      # the wire mesh of the columns
luminoso('Rosone','8fb7cf',.24,.2,'ffc67a',dict(dawn=.3,day=.02,evening=.4,dusk=1.1,night=1.5),'c27a4a')

toni = []
for name,tone,shade in (
        ('panna','f1e2bd','cfba89'), ('paglia','ecd08c','c5a25d'), ('ocra','dfac59','b17f3a'), ('albicocca','ecbd8b','c18f5c'), ('rosa','e6b5a0','bb8772'), ('salmone','d99676','ab6d4f'),
        ('avorio','f0e5ca','cfc09c'), ('bianco','f7f1e3','dcd1bb'), ('perla','dcd7c9','b3ab9b'), ('cielo','c3d3d8','99abb2'), ('salvia','c9d1b1','a0aa88'), ('miele','d9a35c','ab783a')):
    toni.append('Intonaco '+name)
    surface(toni[-1],tone,.84,texture=(shade,(1.6,1.8,2.9),.01))

vetri = []
for i,(base,shade,tint,gain) in enumerate((
        ('56758c','33465a','986549',.02), ('647581','353a48','c78747',.05), ('4a6174','2b3142','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.7), ('5a4d45','2c2428','ef8b35',1.3), ('676260','2d2b34','ffd291',2.2))):
    vetri.append('Vetro %d'%i)
    bs = surface(vetri[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.5,'day':.02,'evening':.62,'dusk':.95,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Pino',('223d2b','2d4c30','3d5e3a','517244','698a4b','8a9f55','a8b468')),
        ('Ficus',('1f3a26','2b4c2c','3b6034','50783c','6b9147','8aa956','a9bf6a')),
        ('Olivo',('55654c','667658','798968','8d9c7a','a2ae8e','b8c2a4','ccd3ba')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78')),
        ('Magnolia',('27432c','35562f','486c37','5f8440','7a9c4c','9ab45c','b6c774'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c22f6a','e0584f','f0b040','f1efe4')):
    foliage('Fiore %d'%i,tone,(tone,(9.,9.,9.),.02))


def vetro(rng, caldo=False):
    return vetri[rng.choice((2,3,3,4,4,5) if caldo else (0,0,1,1,2,2,3,3,4,5))]


def luce(f, name, at, watts, radius, tone, toward=None, **share):
    """A lamp that follows its own hours, given as share of its power by phase."""
    ob = lamp(name,f.p(*at),watts,radius,tone,f.p(*toward) if toward else None)
    for frame,phase in moments:
        key(ob.data,'energy',watts*(dict(dawn=.3,day=0.,evening=.2,dusk=.8,night=1.)|share)[phase],frame)


# --- Plan geometry ---------------------------------------------------------------------------

def ease(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def spline(points, n=12):
    """A smooth line through points, n steps between two of them."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(n):
            t = j/n
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    return fine+[tuple(points[-1])]


def curva(points, step, smooth=True):
    """Even samples of a line through the points, as (x, d, heading)."""
    fine = spline(points) if smooth else points
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/max(1e-9,n)
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


def accanto(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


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


def anello(loop, t):
    """A convex outline with every side moved out by t metres, corner by corner."""
    lines = lati(loop)
    out = []
    for (p,q,r),(u,v,c) in zip(lines[-1:]+lines[:-1],lines):
        k = p*v-q*u
        out.append((((r-t)*v-(c-t)*q)/k,((c-t)*p-(r-t)*u)/k))
    return out


def area(loop):
    return .5*sum(a*q-p*b for (a,b),(p,q) in zip(loop,loop[1:]+loop[:1]))


def centro(loop):
    return sum(p[0] for p in loop)/len(loop), sum(p[1] for p in loop)/len(loop)


def dentro(loop, x, d, margine=0.):
    return all(u*x+v*d-c > margine for u,v,c in lati(loop))


def pulisci(loop, least=.04):
    """Drop the short sides that clipping leaves behind."""
    out = list(loop)
    while len(out) > 2:
        n, i = min((hypot(q[0]-p[0],q[1]-p[1]),i) for i,(p,q) in enumerate(zip(out,out[1:]+out[:1])))
        if n > least:
            return out
        del out[i]
    return []


# --- The seafront, from near to far ------------------------------------------------------------

def traccia(points):
    """A smooth line along the shore as a function: x at a depth, for one point or many."""
    fine = spline(points)
    xs, ds = [p[0] for p in fine], [p[1] for p in fine]
    return lambda d: np.interp(d,ds,xs)


costa = [(4.2,-66.),(4.4,-46.),(4.75,-38.),(5.05,-30.),(5.2,-22.),(5.1,-14.),(4.8,-6.),(4.4,0.),(3.9,4.),(3.3,9.),(3.05,14.),(2.85,19.),(2.35,25.),(1.4,32.),(-.3,42.),(-2.9,54.),(-6.,68.),(-9.,84.),(-10.9,96.),(-12.,106.)]     # the waterline
riva = traccia(costa)
muro = traccia([(-.4,-66.),(.3,-46.),(.95,-38.),(1.45,-30.),(1.75,-22.),(1.8,-14.),(1.45,-6.),(.7,0.),(.02,4.),(.42,9.),(1.15,14.5),(1.2,18.),(.75,24.),(-.3,32.),(-2.1,42.),(-4.8,54.),(-7.9,68.),(-11.,84.),(-13.1,96.),(-14.4,106.)])       # the sea wall
interno = traccia([(-2.5,-66.),(-1.7,-46.),(-1.05,-38.),(-.55,-30.),(-.2,-22.),(-.15,-14.),(-.5,-6.),(-1.2,0.),(-1.85,4.),(-1.5,9.),(-.85,14.5),(-.7,18.),(-.95,24.),(-1.75,32.),(-3.3,42.),(-5.7,54.),(-8.7,68.),(-11.7,84.),(-13.7,96.),(-15.,106.)])  # where the lower walk meets the gardens
corso = traccia([(-9.9,-66.),(-8.6,-46.),(-7.9,-38.),(-7.25,-30.),(-6.65,-22.),(-6.15,-14.),(-5.8,-6.),(-5.6,0.),(-5.5,5.),(-5.35,9.),(-5.,14.5),(-4.8,20.),(-4.85,26.),(-5.4,33.),(-6.8,42.),(-9.,54.),(-11.8,68.),(-14.4,84.),(-16.1,96.),(-17.3,106.)])       # the middle of the Corso Vittorio Emanuele III

# The arena: middle of the half round, turn of its open side, radius, outer edge of the ramps, how far the quay reaches out and how deep it lies.
conca = 4.7,9.,80.
raggio, fianco, sporto, fondo = 4.1,5.35,1.75,-.75


def misura(d):
    """How much smaller things are drawn at this depth. The town behind the arena shrinks faster than the lens makes it."""
    return np.exp(-.021*np.clip(d-5.,0.,60.))


def arena_uv(X, D):
    """Plan coordinates in the arena: along its open side, and inland from it."""
    c, s = cos(radians(conca[2])), sin(radians(conca[2]))
    x, d = np.asarray(X,float)-conca[0], np.asarray(D,float)-conca[1]
    return c*x+s*d, c*d-s*x


_ds = np.arange(-90.,140.,.5)
_mare = np.array([cala(d) for d in _ds])


def livello(D):
    """The sea by depth."""
    return np.interp(D,_ds,_mare)


def spiaggia(off):
    """Height of the sand above the sea by the distance from the waterline."""
    return np.where(off < 0.,.5*(1.-np.exp(np.minimum(0.,off)/4.6)),-.1*off)


def rilievo(X, D):
    """The ground: the walk above the beach, the gardens that rise to the Corso, and the town on its terraces."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    k = misura(D)
    low, high = interno(D), corso(D)+1.4*k
    climb = ease((low-X)/np.maximum(.3,low-high))
    s = np.maximum(0.,high-2.4*k-X)
    hill = (.03*np.minimum(s,5.*k)+.15*np.maximum(0.,s-5.*k)-.045*np.maximum(0.,s-15.*k))*(1.-.7*ease((D-18.)/34.))
    wild = np.clip((D-34.)/16.,0.,1.)*np.clip((s-6.*k)/6.,0.,1.)
    return livello(D)-mare+k*.42*climb+hill+wild*.7*bd._fractal(.16*X,.16*D,77,3)


passo_x, passo_d, ovest, sud = .25, .25, -44., -68.
_x, _d = np.meshgrid(np.arange(ovest,8.,passo_x),np.arange(sud,108.,passo_d),indexing='ij')
_quota = rilievo(_x,_d).tolist()


def terreno(x, d):
    """The ground under a point on land."""
    u, v = min(len(_quota)-1.001,max(0.,(x-ovest)/passo_x)), min(len(_quota[0])-1.001,max(0.,(d-sud)/passo_d))
    i, j = int(u), int(v)
    u, v = u-i, v-j
    return (1.-u)*((1.-v)*_quota[i][j]+v*_quota[i][j+1])+u*((1.-v)*_quota[i+1][j]+v*_quota[i+1][j+1])


def lido(x, d):
    """The sand under a point."""
    return cala(d)+float(spiaggia(np.array(x-riva(d))))


def in_quadro(x, d, z=0., margine=.8):
    """Whether a spot lies in the full frame, with a little to spare."""
    u, v = lens.see(x,d,z)
    return abs(u) < 22.8+margine and v < 1.03


def lungo(line, a, b, step):
    """Even samples of one of the lines above between two depths."""
    n = max(8,round((b-a)*2))
    return curva([(float(line(d)),d) for d in np.linspace(a,b,n+1).tolist()],step,False)


# --- Masonry ---------------------------------------------------------------------------------

def pannello(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisma(f, loop, z0, z1, mat, top=None):
    """Upright walls over a counterclockwise outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def tornio(f, levels, mat, n=8, phase=None, lid=True, x=0., d=0.):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def rettangolo(w, l, x=0., d=0.):
    """An outline of width w. Its front stands at depth d and it is l deep."""
    return [(x-w*.5,d),(x+w*.5,d),(x+w*.5,d+l),(x-w*.5,d+l)]


def modanatura(f, loop, profilo, mat):
    """Sweep a moulding of (out, height) steps round a convex outline."""
    rows = [[(*p,z) for p in anello(loop,o)] for o,z in profilo]
    n = len(loop)
    f.shape([p for row in rows for p in row],[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(rows)-1) for i in range(n)],mat)


def cornicione(f, loop, z, mat, h=.2, out=.16):
    """A heavy cornice whose top is at z."""
    modanatura(f,loop,[(0.,z-h),(.25*out,z-.86*h),(.3*out,z-.55*h),(.8*out,z-.4*h),(out,z-.12*h),(out,z),(-.12,z+.015)],mat)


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
        wide = taglia(wide,-u,-v,(gronda if i in rising else .02)-c)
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


def balaustra(f, a, b, z, h=.2, mat='Stucco', passo=.1):
    """A stone balustrade between two points of a frame, with a pier at each end."""
    n = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    g.box(0.,0.,.02,n,.07,.04,mat)
    g.box(0.,0.,h-.02,n,.08,.04,mat)
    for i in range(1,round(n/passo)):
        pannello(g,n*(i/round(n/passo)-.5),-.012,h*.5,.45*passo,h-.06,mat)
    for s in (-1,1):
        m = .1+.008*(s > 0)                                      # two meet in a corner
        g.box(s*n*.5,0.,h*.55,m,m,1.1*h+.008*(s > 0),mat)


def statua(f, h, mat='Stucco', gesto=0):
    """A draped standing figure. gesto raises one arm."""
    tornio(f,[(0.,.17*h),(.3*h,.12*h),(.5*h,.13*h),(.62*h,.085*h),(.78*h,.125*h),(.84*h,.045*h)],mat,6)
    f.lump(0.,0.,.92*h,.06*h,.065*h,.085*h,mat,n=6)
    f.tube((-.11*h,0.,.77*h),(-.2*h,-.04*h,.5*h),.035*h,mat,n=4)
    f.tube((.11*h,0.,.77*h),(.24*h,-.06*h,(1.02 if gesto else .52)*h),.035*h,mat,n=4)


def urna(f, h, mat='Stucco'):
    tornio(f,[(0.,.2*h),(.12*h,.2*h),(.16*h,.08*h),(.3*h,.1*h),(.55*h,.26*h),(.72*h,.22*h),(.78*h,.27*h),(.84*h,.1*h),(h,.03*h)],mat,8)


def asta(f, x, d, z, h, width=.5, rot=.15, name='Bandiere • Italia'):
    """A flagstaff with the tricolour, at a point of a frame."""
    f.tube((x,d,z),(x,d,z+h),.02,'Smalto',.012,n=6)
    f.lump(x,d,z+h+.02,.026,.026,.026,'Oro',n=6)
    tricolour(name,*mondo(f,x,d),f.p(x,d,z+h-.02).z,width,('3a8560','fcf9f1','c63b30'),rot,vertical=True)


# --- What hides what -------------------------------------------------------------------------

maglia, da_ovest, da_sud = .2, -42., -52.
altezze = np.full((230,480),-9.)


def segna(loop, h):
    """Remember how tall the town is here, so nothing is drawn behind it."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(altezze.shape[0]-1,int((v-da_ovest)/maglia))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(altezze.shape[1]-1,int((v-da_sud)/maglia))) for v in (min(ds),max(ds))]
    x = da_ovest+maglia*(np.arange(i0,i1+1)+.5)[:,None]
    d = da_sud+maglia*(np.arange(j0,j1+1)+.5)[None,:]
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for u,v,c in lati(loop):
        mask &= u*x+v*d-c >= 0.
    part = altezze[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def altezza(x, d):
    i, j = int((x-da_ovest)/maglia), int((d-da_sud)/maglia)
    return altezze[i,j] if 0 <= i < altezze.shape[0] and 0 <= j < altezze.shape[1] else -9.


def visto(x, d, z, gioco=.35):
    """Whether the camera sees a point over the houses in front of it, also from the ends of its orbit."""
    n = lens.d-d
    rise = (lens.z-z)/hypot(lens.x-x,n)
    return any(all(z+rise*s+gioco > altezza(x+(lens.x-x+side)/-n*s,d-s) for s in (.3,.6,.9,1.3,1.8,2.4,3.2,4.2,5.5,7.,9.)) for side in (0.,-14.,14.))


def di_fronte(a, b):
    """How squarely a wall looks at the camera."""
    x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    u, v = lens.x-x, lens.d-d
    return ((b[1]-a[1])*u-(b[0]-a[0])*v)/max(1e-6,hypot(b[0]-a[0],b[1]-a[1])*hypot(u,v))


def parete(f, a, b, z=0.):
    """A frame on a side of an outline, and its length."""
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])


# --- Houses ----------------------------------------------------------------------------------

def finestra(g, u, z, w, h, rng, testa=None, cornice='Stucco', tondo=False, persiana=None, caldo=False, fine=True, davanzale=True):
    """A window in a moulded frame. testa is what crowns it: a hood, a pediment or a curved one."""
    lastra = vetro(rng,caldo)
    e = min(.055,.2*w)
    if not fine:
        pannello(g,u,-.011,z+h*.5,w+1.4*e,h+1.4*e,cornice)
        pannello(g,u,-.016,z+h*.5,w*.9,h*.94,lastra)
        return
    if tondo:
        k = g.child(u,0.,z)
        arco(k,w,h-.5*w,.5*w,e,cornice,lastra,n=6)
        pannello(k,0.,-.018,h*.47,.018,h*.92,'Infisso')
        pannello(k,0.,-.019,h-.52*w,w*.96,.018,'Infisso')
    else:
        g.box(u,-.004,z+h*.5,w+2*e,.042,h+2*e,cornice)
        pannello(g,u,-.027,z+h*.5,w,h,'Infisso')
        for s in (-1,1):
            pannello(g,u+s*w*.24,-.031,z+h*.34,w*.4,h*.6,lastra)
            pannello(g,u+s*w*.24,-.031,z+h*.83,w*.4,h*.26,lastra)
        if persiana and rng.random() < .75:
            for s in (-1,1):
                g.box(u+s*w*.8,-.03,z+h*.5,w*.46,.02,h,persiana)
    if davanzale:
        g.box(u,-.03,z-e-.012,w+3*e,.085,.032,cornice)
    top = z+h+e
    if testa:
        g.box(u,-.045,top+.02,w+3.4*e,.11,.036,cornice)
        r = w*.5+1.5*e
        if testa == 'timpano':
            g.prism([(u-r,top+.036),(u+r,top+.036),(u,top+.036+.55*r)],-.085,.08,cornice)
        elif testa == 'curvo':
            g.prism([(u+r*cos(pi*i/6),top+.036+.5*r*sin(pi*i/6)) for i in range(7)],-.085,.08,cornice)


def tenda(g, u, z, w, tono, fondo=.3):
    """A shop awning."""
    g.face([(u-w*.5,-fondo,z-.15),(u+w*.5,-fondo,z-.15),(u+w*.5,-.02,z),(u-w*.5,-.02,z)],tono)
    g.face([(u-w*.5,-fondo,z-.2),(u+w*.5,-fondo,z-.2),(u+w*.5,-fondo,z-.15),(u-w*.5,-fondo,z-.15)],'Smalto')
    for s in (-1,1):
        g.face([(u+s*w*.5,-.02,z),(u+s*w*.5,-fondo,z-.15),(u+s*w*.5,-.02,z-.15)][::s],tono)


def ordine(g, w, z, alt, assi, tipo, rng, cornice='Stucco', tende=None, persiana=None, fine=True, libero=None):
    """One floor of a front: even openings of one kind."""
    passo = w/assi
    for i in range(assi):
        u = w*((i+.5)/assi-.5)
        if libero and not libero(u,z+.5*alt):
            continue
        if tipo == 'portico':
            q = min(.66*passo,.72*alt)
            k = g.child(u,0.,z)
            h = max(.2,.84*alt-.5*q)
            arco(k,q,h,.5*q,.05,cornice,rng.choice((vetri[3],vetri[4],vetri[1],'Ombra')),n=8)
            pannello(k,0.,-.02,h,q*.98,.03,'Infisso')
            for s in (-1,0,1):
                pannello(k,s*.26*q,-.019,h*.5,.022,h,'Infisso')
            k.box(0.,-.035,h+.5*q+.02,.08,.07,.11,cornice)
        elif tipo == 'bottega':
            q, h = .74*passo, .74*alt
            g.box(u,-.004,z+h*.5,q+.08,.04,h+.06,rng.choice((cornice,cornice,'Verde scuro','Porta')))
            pannello(g,u,-.027,z+h*.42,q*.94,h*.8,vetri[rng.choice((3,4,5,5))])
            pannello(g,u,-.029,z+h*.91,q*.94,h*.13,rng.choice(('Verde scuro','Blu notte','Porta','Smalto','Rosso','Nero')))
            for s in (-1,1):
                pannello(g,u+s*q*.16,-.031,z+h*.42,.018,h*.8,'Infisso')
            if tende and rng.random() < .6:
                tenda(g,u,z+h*.86,q+.05,rng.choice(tende))
        elif tipo == 'mezzanino':
            finestra(g,u,z+.3*alt,min(.34*passo,.24),.42*alt,rng,None,cornice,fine=fine)
        elif tipo == 'nobile':
            finestra(g,u,z+.2*alt,min(.42*passo,.3),.52*alt,rng,('timpano','curvo')[i%2],cornice,caldo=True,fine=fine)
        elif tipo == 'loggia':
            q = min(.5*passo,.34)
            finestra(g,u,z+.14*alt,q,.7*alt,rng,None,cornice,True,caldo=True,fine=fine)
        elif tipo == 'bifora':
            q = min(.25*passo,.2)
            for s in (-1,1):
                finestra(g,u+s*(.5*q+.035),z+.16*alt,q,.58*alt,rng,None,cornice,True,caldo=True,fine=fine,davanzale=False)
            g.box(u,-.03,z+.16*alt-.03,2.*q+.24,.09,.04,cornice)
            g.box(u,-.04,z+.8*alt,2.*q+.24,.1,.04,cornice)
        elif tipo == 'piano':
            finestra(g,u,z+.2*alt,min(.4*passo,.25),.54*alt,rng,'mensola',cornice,persiana=persiana,fine=fine)
        elif tipo == 'semplice':
            finestra(g,u,z+.24*alt,min(.38*passo,.22),.5*alt,rng,None,cornice,persiana=persiana,fine=fine)
        elif tipo == 'attico':
            finestra(g,u,z+.3*alt,min(.36*passo,.22),.38*alt,rng,None,cornice,fine=fine,davanzale=False)


def lesene(g, w, assi, z0, z1, mat='Stucco', larga=.11):
    """Pilasters between the axes, over one or more floors."""
    for i in range(assi+1):
        u = min(w*.5-larga*.6,max(-w*.5+larga*.6,w*(i/assi-.5)))
        g.box(u,-.03,(z0+z1)*.5,larga,.075,z1-z0,mat)
        g.box(u,-.045,z1-.045,larga*1.5,.11,.09,mat)
        g.box(u,-.04,z0+.04,larga*1.35,.095,.08,mat)


def bugne(g, w, z0, z1, mat='Stucco'):
    """Corner stones."""
    n = int((z1-z0)/.2)
    for s in (-1,1):
        for i in range(n):
            q = .19 if i%2 else .13
            g.box(s*(w*.5-q*.5),-.012,z0+(z1-z0)*(i+.5)/n,q,.04,.15,mat)


def balcone(g, u, z, w, fondo=.24, pietra=True, mat='Stucco'):
    g.box(u,-fondo*.5,z-.03,w,fondo+.04,.06,mat)
    for s in (-1,1):
        g.box(u+s*w*.38,-fondo*.36,z-.1,.06,fondo*.7,.1,mat)
    if pietra:
        g.box(u,-fondo,z+.215,w,.06,.035,mat)
        n = max(3,round(w/.095))
        for i in range(1,n):
            pannello(g,u+w*(i/n-.5),-fondo-.012,z+.1,.042,.2,mat)
        for s in (-1,1):
            g.box(u+s*w*.5,-fondo,z+.115,.08,.08,.235,mat)
            g.box(u+s*w*.5,-fondo*.5,z+.215,.05,fondo,.035,mat)
    else:
        n = max(4,round(w/.075))
        g.box(u,-fondo,z+.23,w,.02,.02,'Ghisa')
        for i in range(n+1):
            pannello(g,u+w*(i/n-.5),-fondo,z+.115,.012,.23,'Ghisa')
        for s in (-1,1):
            g.box(u+s*w*.5,-fondo*.5,z+.23,.018,fondo,.018,'Ghisa')


def camino(f, x, d, z, h, rng, mat=None):
    f.box(x,d,z+h*.5,.2,.17,h,mat or rng.choice(('Calce','Cotto','Intonaco panna')))
    f.box(x,d,z+h+.02,.26,.23,.05,'Stucco')
    for s in (-1,1):
        f.box(x+s*.055,d,z+h+.09,.07,.08,.1,'Vaso')


def quote(livelli):
    """Heights of the floors above the street."""
    out = [0.]
    for _,alt in livelli:
        out.append(out[-1]+alt)
    return out


def fronte(f, a, b, livelli, rng, *, passo=.56, assi=None, cornice='Stucco', pilastri=None, angoli=False, gronda=.2, tende=None, persiana=None,
           fine=True, fasce=True, statue=0):
    """The windows, string courses and pilasters of one side, as far as the houses in front of it leave them in sight."""
    p, q = mondo(f,*a), mondo(f,*b)
    g, w = parete(f,a,b)
    if di_fronte(p,q) < .1 or w < .5:
        return g
    n, z, suolo = assi or max(1,round((w-.24)/passo)), quote(livelli), f.origin.z
    ux, ud = (q[0]-p[0])/w, (q[1]-p[1])/w
    def libero(u, h):
        x, d = (p[0]+q[0])*.5+ux*u+ud*.3, (p[1]+q[1])*.5+ud*u-ux*.3
        return altezza(x,d) < h+suolo and visto(x,d,h+.4+suolo)
    for (tipo,alt),h in zip(livelli,z):
        ordine(g,w-.24,h,alt,n,tipo,rng,cornice,tende,persiana,fine,libero)
        if h and fasce:
            g.box(0.,-.018,h,w+.04,.07,.05,cornice)
    if fine:
        g.box(0.,-.014,.05,w+.03,.05,.12,cornice)
    if pilastri:
        lesene(g,w-.24,n,z[pilastri[0]]+.03,z[pilastri[1]]-gronda,cornice)
    if angoli:
        bugne(g,w,z[1]+.04,z[-1]-gronda,cornice)
    if statue:
        m = max(1,round(w/statue))
        for i in range(m+1):
            urna(g.child((w-.3)*(i/m-.5),.1,z[-1]+.27),.34,cornice)
    return g


def palazzo(f, loop, livelli, rng, muri, *, base='Bugnato', cornice='Stucco', gronda=(.2,.16), sopra='coppi', tegola=None, pendenza=.42, assi=None,
            camini=2, passo=.56, pavimento='Cotto chiaro', vivo=True, **modo):
    """A town house over a counterclockwise outline that starts with its front. livelli is a list of (kind of floor, height)."""
    z, suolo = quote(livelli), f.origin.z
    alto = z[-1]
    prisma(f,loop,-.5,z[1],base)
    prisma(f,loop,z[1],alto,muri)
    for k,(a,b) in enumerate(zip(loop,loop[1:]+loop[:1])):
        fronte(f,a,b,livelli,rng,passo=passo,assi=(assi or {}).get(k),cornice=cornice,gronda=gronda[0],**modo)
    cornicione(f,loop,alto,cornice,*gronda)
    x, d = centro(loop)
    lines = lati(loop)
    if sopra == 'coppi':
        tetto(f,loop,alto+.02,pendenza,mat=tegola or rng.choice(coppi),gronda=gronda[1]*.8)
        segna([mondo(f,*p) for p in loop],suolo+alto+pendenza*.8)
        for _ in range(camini):
            for _ in range(12):
                px, pd = x+rng.uniform(-1.6,1.6), d+rng.uniform(-1.6,1.6)
                t = min(u*px+v*pd-c for u,v,c in lines)
                if t > .45:
                    camino(f,px,pd,alto+pendenza*t-.08,.42,rng)
                    break
        return alto
    # A flat roof: tiles between a balustrade or a parapet, and what people keep up there.
    f.face([(*p,alto+.03) for p in anello(loop,-.12)],pavimento)
    segna([mondo(f,*p) for p in loop],suolo+alto+.2)
    if sopra == 'balaustra':
        for a,b in zip(loop,loop[1:]+loop[:1]):
            balaustra(f,a,b,alto+.01,.26,cornice)
    else:
        fuori, orlo = anello(loop,-.015), anello(loop,-.095)
        for (a,b),(p,q) in zip(zip(fuori,fuori[1:]+fuori[:1]),zip(orlo,orlo[1:]+orlo[:1])):
            f.face([(*a,alto),(*b,alto),(*b,alto+.2),(*a,alto+.2)],muri)
            f.face([(*a,alto+.2),(*b,alto+.2),(*q,alto+.2),(*p,alto+.2)],cornice)
            f.face([(*q,alto+.02),(*p,alto+.02),(*p,alto+.2),(*q,alto+.2)],muri)
    if vivo:
        vita(f,restringi(loop,.14),alto+.03,rng,True)
    return alto


def restringi(loop, t):
    """Move every side of a convex outline inwards."""
    out = loop
    for u,v,c in lati(loop):
        out = taglia(out,-u,-v,-c-t) if out else out
    return out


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
        f.box(s*w*.36,0.,.05,.09,.17,.1,'Marmo grigio')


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


def bagnante(f, rng, pose, h=.36):
    """Someone in a swimsuit: standing, sitting, lying on a towel or up to the waist in the sea."""
    h *= rng.choice((.68,.94,1.,1.,1.06)) if pose != 'lie' else 1.
    k = h/.47
    skin, suit = rng.choice(('Pelle','Pelle','Pelle chiara','Pelle scura')), rng.choice(panni)
    woman, hair = rng.random() < .5, rng.choice(('Capelli','Capelli','Capelli chiari'))
    if pose in ('lie','sit'):
        f.box(0.,0.,.008,.27*k,.6*k,.016,rng.choice(panni))
    if pose == 'lie':
        f.lump(0.,.06*k,.045*k,.075*k,.13*k,.042*k,skin if not woman else suit,n=6,bands=3)
        f.lump(0.,-.06*k,.04*k,.07*k,.06*k,.038*k,suit,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.035*k,-.08*k,.035*k),(s*.05*k,-.26*k,.028*k),.026*k,skin,.018*k,n=4)
        f.lump(0.,.23*k,.05*k,.04*k,.045*k,.042*k,hair,n=6,bands=2)
        return
    if pose == 'sit':
        f.tube((0.,.06*k,.02*k),(0.,.1*k,.21*k),.055*k,skin if not woman else suit,.065*k,n=6)
        for s in (-1,1):
            f.tube((s*.035*k,.03*k,.045*k),(s*.045*k,-.1*k,.12*k),.03*k,skin,.025*k,n=4)
            f.tube((s*.045*k,-.1*k,.12*k),(s*.045*k,-.2*k,.02*k),.025*k,skin,.018*k,n=4)
        f.lump(0.,.1*k,.265*k,.036*k,.04*k,.044*k,skin,n=6,bands=2)
        f.tube((0.,.11*k,.27*k),(0.,.11*k,.315*k),.042*k,hair,.026*k,n=6)
        return
    step = rng.uniform(.03,.13)*h
    f = f.child(0.,0.,-.42*h if pose == 'wade' else 0.)
    if pose != 'wade':
        for s in (-1,1):
            f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.036*h,skin,.055*h,n=4)
    for s in (-1,1):
        f.tube((s*.11*h,0.,.76*h),(s*.17*h,-s*step,.46*h) if pose != 'wade' else (s*.3*h,-.08*h,.62*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.55*h),.095*h,suit,.09*h,n=6)
    f.tube((0.,0.,.55*h),(0.,0.,.8*h),.085*h,suit if woman else skin,.115*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,hair,.045*h,n=6)


def ciclista(f, l, cloth):
    for x in (-.32,.32):
        f.line([(x*l+.2*l*cos(pi*k/5),0.,.2*l+.2*l*sin(pi*k/5)) for k in range(11)],.016*l,'Gomma',n=3)
    f.line([(-.32*l,0.,.2*l),(-.08*l,0.,.5*l),(.24*l,0.,.52*l),(.32*l,0.,.2*l)],.018*l,cloth,n=3)
    f.tube((-.12*l,0.,.6*l),(.1*l,0.,.92*l),.075*l,cloth,.085*l,n=5)
    f.tube((-.1*l,.04*l,.6*l),(.02*l,.05*l,.24*l),.05*l,'Blu notte',n=4)
    f.tube((.1*l,0.,.88*l),(.26*l,0.,.6*l),.03*l,'Pelle',n=3)
    f.lump(.15*l,0.,1.03*l,.07*l,.065*l,.08*l,'Smalto',n=6,bands=2)


def parasole(f, r, one, two='Smalto', h=.5):
    f.tube((0.,0.,-.05),(.03,0.,h+.1),.01,'Smalto',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a)+.02,r*sin(a),h-.04*cos(a)),(r*cos(b)+.02,r*sin(b),h-.04*cos(b)),(.03,0.,h+.12)],one if i%2 else two)


def nave(f, l, hull):
    """A ship waiting for its berth."""
    w = .15*l
    scafo(f,l,w,hull,hull,.62,True,'Ghisa')
    z = .07*l
    for i in range(5):
        f.box((-.14+.12*i)*l,0.,z+.012*l,.1*l,.7*w,.03*l,hull)
    for i in range(4):
        f.tube(((-.08+.12*i)*l,0.,z),((-.08+.12*i)*l,0.,z+.1*l),.008*l,'Giallo',n=4)
        f.tube(((-.08+.12*i)*l,0.,z+.05*l),((-.02+.12*i)*l,0.,z+.09*l),.005*l,'Giallo',n=3)
    f.box(-.35*l,0.,z+.07*l,.1*l,.86*w,.14*l,'Smalto')
    for k in range(4):
        f.box(-.35*l,0.,z+(.03+.03*k)*l,.102*l,.8*w,.011*l,vetri[(3,4,5,0)[k]])
    f.box(-.43*l,0.,z+.06*l,.04*l,.3*w,.13*l,'Blu')
    f.lump(-.35*l,0.,z+.16*l,.01*l,.01*l,.01*l,'Lampadina',n=5,bands=2)
    f.lump(.46*l,0.,z+.05*l,.01*l,.01*l,.01*l,'Lampadina',n=5,bands=2)


def gabbiano(f, l, bank):
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Smalto',n=6,bands=3)
    for s in (-1,1):
        f.shape([(.07*l,0.,.02*l),(-.09*l,0.,.02*l),(.08*l,s*.3*l,(.12+bank*s)*l),(-.05*l,s*.3*l,(.12+bank*s)*l),(-.06*l,s*.62*l,(.04+2.*bank*s)*l)],[(0,1,3,2),(2,3,4)],'Zinco')
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Smalto',n=5,bands=2)


# --- Ground, sand and water ------------------------------------------------------------------

def velato(tree, out, label, scale, low, high, span=(.34,.66), detail=4.):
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


def spazia(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def suolo():
    """The land, with the paving of the town and the lawns of the seafront painted on."""
    tree = surface('Suolo','8c9a5c',.9,texture=('6d8246',(1.2,1.2,1.2),.02)).node_tree
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for look in (('Aiuola',(1.1,1.1,1.1),'6f9a3e','94b855'), ('Selciato',(1.6,1.6,1.6),'c6b9a3','ddd2bf')):
        out = velato(tree,out,*look)
    tree.links.new(out,bs.inputs['Base Color'])
    rows = spazia((-50.,14.,.4),(14.,46.,.5),(46.,largo,.9))
    share = np.concatenate((-np.linspace(1.,.0,56,endpoint=False)**1.35,[0.]))
    edge = muro(rows)
    X = edge+share[:,None]*(edge+np.array([lens.reach(d)+5. for d in rows]))
    D = np.broadcast_to(rows,X.shape)
    Z = rilievo(X,D)-.03
    k = misura(D)
    ob = grid_mesh('Headland',X.shape[0]-1,X.shape[1]-1,lambda i,j: xyz(X[i,j],D[i,j],Z[i,j]),'Suolo')
    lawn = ease((interno(D)-X)/.2)*ease((X-corso(D)-1.4*k)/.2)
    town = ease((corso(D)+1.4*k-X)/.2)*np.clip(1.-ease((D-40.)/14.)*ease((corso(D)-5.*k-X)/5.),0.,1.)
    for label,values in dict(Aiuola=lawn,Selciato=np.maximum(town,ease((X-interno(D))/.1))).items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel())


def sabbia():
    """Pale sand and fine shingle, dark and shining where the last wave has left it."""
    tree = surface('Sabbia','e6d2ab',.9,texture=('cdb488',(.9,.9,.9),.012)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    wet, mix, gloss, ripple, band, shade = [add('ShaderNode'+k) for k in ('Attribute','MixRGB','MapRange','TexNoise','MapRange','VectorMath')]
    wet.attribute_name = 'Bagnata'
    ripple.inputs['Scale'].default_value, ripple.inputs['Detail'].default_value = 5.5, 3.       # footprints catch the low light
    link(add('ShaderNodeNewGeometry').outputs['Position'],ripple.inputs[0])
    link(ripple.outputs['Fac'],band.inputs[0])
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = .3, .7
    band.inputs['To Min'].default_value, band.inputs['To Max'].default_value = .84, 1.05
    shade.operation = 'SCALE'
    link(bs.inputs['Base Color'].links[0].from_socket,shade.inputs[0])
    link(band.outputs[0],shade.inputs['Scale'])
    link(wet.outputs['Fac'],mix.inputs[0])
    link(shade.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('9c835f')
    link(mix.outputs[0],bs.inputs['Base Color'])
    link(wet.outputs['Fac'],gloss.inputs[0])
    gloss.inputs['To Min'].default_value, gloss.inputs['To Max'].default_value = .92, .16
    link(gloss.outputs[0],bs.inputs['Roughness'])
    rows = spazia((-50.,30.,.26),(30.,largo,.6))
    left, right = muro(rows)-.14, riva(rows)+1.3
    X = left+(right-left)*np.linspace(0.,1.,31)[:,None]
    D = np.broadcast_to(rows,X.shape)
    off = X-riva(D)
    Z = livello(D)+spiaggia(off)+.03*bd._fractal(.5*X,.5*D,71,3)*ease((-off-1.)/1.5)
    ob = grid_mesh('Shore',X.shape[0]-1,X.shape[1]-1,lambda i,j: xyz(X[i,j],D[i,j],Z[i,j]),'Sabbia')
    edge = np.clip((off+.5+.12*np.sin(.7*D)+.07*np.sin(1.9*D+1.))/.35,0.,1.)
    ob.data.attributes.new(name='Bagnata',type='FLOAT',domain='POINT').data.foreach_set('value',edge.ravel())


def al_largo(u, d):
    """The point on the water that appears at u in the frame."""
    return u/lens.scale(d,cala(d)), d


def materia_del_mare():
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .022
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0b3f6c')
    ramp.color_ramp.elements[1].color = color('1c6a9c')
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
    # The sheet falls towards the horizon but mirrors the sky as level water does.
    fall, back, level = add('ShaderNodeAttribute'), add('ShaderNodeVectorMath'), add('ShaderNodeVectorMath')
    fall.attribute_name = 'Pendenza'
    back.operation, level.operation = 'MULTIPLY_ADD', 'NORMALIZE'
    back.inputs[1].default_value = tuple(xyz(0.,1.,0.))
    link(fall.outputs['Vector'],back.inputs[0])
    link(add('ShaderNodeNewGeometry').outputs['Normal'],back.inputs[2])
    link(back.outputs[0],level.inputs[0])
    link(level.outputs[0],tree.nodes['Bump'].inputs['Normal'])
    for label,tone in (('Basso','58b3ae'),('Corrente','79b2cf')):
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
    link(field('Sole'),path.inputs[1])
    link(field('Alba'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
    link(product(path.outputs[0],grain((4.6,4.6,1.),.51,.69)),bs.inputs['Emission Strength'])
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.4,'dusk':.16}.get(phase,0.)),frame)
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f4fbfa')
    lace = add('ShaderNodeMath')
    lace.operation = 'SMOOTH_MIN'
    lace.inputs[2].default_value = .1
    def torn(out, gain, short, soft):
        """Foam closes where the field is high and breaks up into flecks where it is low."""
        whole, cut = add('ShaderNodeMath'), add('ShaderNodeMapRange')
        whole.operation = 'MULTIPLY_ADD'
        whole.inputs[1].default_value = gain
        link(field('Schiuma'),whole.inputs[0])
        link(out,whole.inputs[2])
        cut.inputs['From Min'].default_value, cut.inputs['From Max'].default_value = short, short+soft
        link(whole.outputs[0],cut.inputs[0])
        return cut.outputs[0]
    link(torn(grain((2.9,2.9,1.),.22,.62),1.45,1.1,.4),lace.inputs[0])
    link(torn(grain((8.5,8.5,1.),.25,.5),1.6,.85,.4),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


# What is under way as (x, d, heading, length, share of the wake).
rotta = {'feluca': (6.6,-9.6,34.,1.35,.25), 'caronte': (*al_largo(2.4,39.),12.,3.5,.8), 'aliscafo': (*al_largo(12.6,25.),196.,2.1,1.),
         'caronte b': (*al_largo(17.6,47.),190.,3.3,.7), 'nave': (*al_largo(9.6,74.),4.,4.6,.3), 'motoscafo': (15.6,-3.,24.,1.05,1.), 'gozzo': (12.,-23.,200.,.8,.4),
         **{'vela %d'%i: (x,d,turn,l,.3) for i,(x,d,turn,l) in enumerate(((11.4,3.6,28.,1.5),(18.6,12.,205.,1.45),(9.5,22.4,18.,1.15),(20.4,-13.,160.,1.6),(*al_largo(6.6,52.),200.,1.),(*al_largo(20.6,62.),18.,1.)))}}


def scie(X, D):
    """White water behind the boats under way."""
    out = np.zeros(X.shape)
    for x,d,turn,l,power in rotta.values():
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        back = np.maximum(0.,-s-.3*l)
        arms = np.exp(-((np.abs(v)-.13*l-.24*(back+.3*l))/(.1+.03*back))**2)*np.exp(-back/(1.5*l))*(s < .42*l)
        trail = np.exp(-(v/(.05+.1*l+.1*back))**2)*np.exp(-back/(2.4*l))*(s < -.36*l)
        out = np.maximum(out,power*np.maximum(.8*arms,trail))
    return out


def mari():
    """The strait: small waves on the beach, and the currents that meet here in smooth and ruffled lanes."""
    materia_del_mare()
    rows = spazia((-50.,14.,.24),(14.,34.,.27),(34.,60.,.42),(60.,largo+3.,.85))
    shore = riva(rows)
    right = np.array([lens.reach(d)+3. for d in rows])
    n = 170
    t = np.linspace(0.,1.,n)
    X = shore-1.5+(right-shore+1.5)*(.55*t+.45*t**2.2)[:,None]                                  # close columns along the beach
    D = np.broadcast_to(rows,X.shape)
    off = X-shore
    u, v = arena_uv(X,D)
    quay = np.maximum(np.abs(u)-fianco,-v-sporto)                                               # metres from the walls of the arena
    calm = np.interp(D,(-20.,30.,60.),(1.,.6,.2))
    Z = calm*(.014*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.009*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    foam = np.zeros(X.shape)
    for reach,h,share,phase in ((.42,.035,1.,.4),(1.15,.05,.75,2.1),(2.1,.04,.3,4.4)):
        q = off-reach*(1.+.09*np.sin(.21*D+phase)+.22*bd._fractal(.16*D,0.*D+phase,60+round(10*phase),3))
        whole = np.clip(.55+.7*np.sin(.33*D+1.7*phase)+.35*np.sin(.81*D+phase),0.,1.)*(quay > .3)
        Z += h*np.where(q < 0.,np.exp(-(q/.16)**2),np.exp(-(q/.4)**2))*(off > 0.)
        foam = np.maximum(foam,share*whole*np.exp(-(q/.1)**2))
    foam = np.maximum(foam,np.exp(-((off+.08+.07*np.sin(1.1*D)+.04*np.sin(2.7*D+.6))/.1)**2))      # the edge of the water
    lap = .5*bd._fractal(1.6*X,1.6*D,44,4)
    foam = np.maximum(foam,.95*np.exp(-(np.maximum(0.,quay+.5*lap)/.2)**2)*(quay > -.6))
    foam = np.maximum(foam,scie(X,D))
    lanes = bd._fractal(.11*X+.02*D,.34*D-.12*X,49,4)                                            # bands of current across the strait
    boil = bd._fractal(.5*X+.8*np.sin(.3*D),.7*D,43,4)
    seam = np.exp(-(lanes/.035)**2)*ease((off-4.)/4.)*np.clip(.5+1.4*boil,0.,1.)                  # broken water where two of them meet
    caps = ease((bd._fractal(1.2*X+.5*D,2.4*D,47,3)-.63)/.16)*ease((lanes-.02)/.12)*ease((off-5.)/5.)
    fades = np.clip((58.-D)/46.,0.,1.)
    foam = np.maximum(foam,np.maximum(.36*seam,.38*caps)*fades)
    away = np.clip((D-6.)/50.,0.,1.)
    shown = X*np.array([lens.scale(d,cala(d)) for d in rows])
    fields = dict(
        Schiuma=np.clip(foam,0.,1.4),
        Basso=np.clip(.95*np.exp(-np.maximum(0.,np.minimum(off,quay+2.4))/2.1),0.,1.),
        Corrente=np.clip(.04+.74*ease(.5+2.6*lanes)*(.45+.55*away)+.1*away,0.,.72),
        **{label: np.exp(-((shown-at)/(.55+.016*np.maximum(0.,largo-D)))**2)*np.interp(D,(-40.,-16.,10.,34.),(0.,.1,.5,1.)) for label,at in (('Sole',sunset),('Alba',sunrise))})
    level = np.array([cala(d) for d in rows])
    m = rows.size
    i, j = np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij')
    a = (i*m+j).ravel()
    ob = mesh('Stretto di Messina',[xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(level+Z).ravel()),1).tolist()],np.stack((a,a+m,a+m+1,a+1),1).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel())
    slope = np.array([(cala(d+.2)-cala(d-.2))/.4 for d in rows])
    fall = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3)).reshape(-1,3)
    ob.data.attributes.new('Pendenza','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())


def oltre_il_mare():
    """Water behind the horizon. It only shows when a tilt lifts the eye over the near sea."""
    d = 150.
    z = lens.at(0.,orizzonte+.0008,d)[1]
    tree = surface('Mare aperto','000000',1.).node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value = 0.
    bs.inputs['Emission Strength'].default_value = 1.
    place, split, rise, mix = (tree.nodes.new('ShaderNode'+k) for k in ('NewGeometry','SeparateXYZ','MapRange','MixRGB'))
    rise.inputs['From Min'].default_value, rise.inputs['From Max'].default_value = z-2.7, z
    for out,into in ((place.outputs['Position'],split.inputs[0]),(split.outputs[2],rise.inputs[0]),
                     (rise.outputs[0],mix.inputs[0]),(mix.outputs[0],bs.inputs['Emission Color'])):
        tree.links.new(out,into)
    tones = dict(dawn=('4a6d97','747f98'),day=('8eb2cc','a0b6c3'),evening=('6891b6','8297ac'),dusk=('384c78','3a4a75'),night=('143a69','0d345f'))
    for frame,phase in moments:
        for slot,tone in zip((1,2),tones[phase]):
            key(mix.inputs[slot],'default_value',color(tone),frame)
    f = Frame('Valley • Mare aperto')
    (a,p), (b,q), (c,r), (e,s) = [lens.at(u,top,d) for u,top in ((-12.,orizzonte+.0008),(40.,orizzonte+.0008),(40.,.62),(-12.,.62))]
    f.face([(e,d,s),(c,d,r),(b,d,q),(a,d,p)],'Mare aperto')


# --- The promenade -----------------------------------------------------------------------------

def nastro(f, line, r0, r1, z, mat, k=misura, step=1, gap=0):
    """A strip between two offsets to the right of a sampled line, z above the ground. gap leaves out every other piece."""
    for i in range(0,len(line)-step,step):
        if gap and (i//step)%2:
            continue
        a, b = line[i], line[i+step]
        p, q = float(k(a[1])), float(k(b[1]))
        f.face([(x,d,terreno(x,d)+z) for x,d in (accanto(a,r1*p),accanto(b,r1*q),accanto(b,r0*q),accanto(a,r0*p))],mat)


def orlo(f, line, r, z0, z1, mat, k=misura):
    """The upright edge of a strip, seen from both sides."""
    for a,b in zip(line,line[1:]):
        p, q = accanto(a,r*float(k(a[1]))), accanto(b,r*float(k(b[1])))
        face = [(*p,terreno(*p)+z0),(*q,terreno(*q)+z0),(*q,terreno(*q)+z1),(*p,terreno(*p)+z1)]
        f.face(face,mat)
        f.face(face[::-1],mat)


def cordone(f, line, w, z0, z1, mat, top=None):
    """A wall of even thickness along a line in the plan of a frame. Points are (x, d) or (x, d, ground)."""
    rows, n = [], len(line)
    for i,p in enumerate(line):
        a, b = line[max(0,i-1)], line[min(n-1,i+1)]
        m = hypot(b[0]-a[0],b[1]-a[1]) or 1.
        u, v, g = (b[1]-a[1])/m*.5*w, (a[0]-b[0])/m*.5*w, p[2] if len(p) > 2 else 0.
        rows.append(((p[0]+u,p[1]+v,g),(p[0]-u,p[1]-v,g)))
    up = lambda p,z: (p[0],p[1],p[2]+z)
    for (r,l),(s,m) in zip(rows,rows[1:]):
        f.face([up(r,z0),up(s,z0),up(s,z1),up(r,z1)],mat)
        f.face([up(m,z0),up(l,z0),up(l,z1),up(m,z1)],mat)
        f.face([up(r,z1),up(s,z1),up(m,z1),up(l,z1)],top or mat)
    for (r,l),way in ((rows[0],1),(rows[-1],-1)):
        f.face([up(l,z0),up(r,z0),up(r,z1),up(l,z1)][::way],mat)


def nell_arena(d, margine=0.):
    """Whether the sea wall gives way to the arena at this depth."""
    return 3.6-margine < d < 14.9+margine


def passeggiata():
    """The lower walk: pale slabs in borders and bands, on a sea wall with a railing and stairs to the beach."""
    f, g = Frame('Lungomare Falcomatà'), Frame('Muro del lungomare')
    rows = np.concatenate((np.arange(-50.,34.,.5),np.arange(34.,60.,1.))).tolist()
    for n,(a,b) in enumerate(zip(rows,rows[1:])):
        def strip(s, t, z, mat):
            """Between two shares of the way from the gardens to the sea wall."""
            quad = []
            for d,q in ((a,s),(a,t),(b,t),(b,s)):
                l, r = float(interno(d)), float(muro(d))
                quad.append((l+(r-l)*q,d,cala(d)-mare+z))
            f.face(quad,mat)
        if n%5 == 2:
            strip(0.,1.,.03,'Lastrico rosa')
            continue
        for s,t,mat in ((0.,.07,'Cordolo'),(.07,.4,'Lastrico chiaro'),(.4,.6,'Lastrico rosa' if n%5 in (0,4) else 'Lastrico chiaro'),(.6,.9,'Lastrico chiaro'),(.9,1.,'Cordolo')):
            strip(s,t,.03,mat)
    for a,b in zip(rows,rows[1:]):
        if nell_arena(a,.2) and nell_arena(b,.2):
            continue
        p, q = float(muro(a)), float(muro(b))
        u, v = cala(a)-mare, cala(b)-mare
        g.face([(p,a,u+.1),(p+.13,a,u+.1),(q+.13,b,v+.1),(q,b,v+.1)],'Travertino')
        g.face([(p+.13,a,u-1.),(q+.13,b,v-1.),(q+.13,b,v+.1),(p+.13,a,u+.1)],'Muro del lungomare')
        g.face([(q,b,v),(p,a,u),(p,a,u+.1),(q,b,v+.1)],'Travertino')
    h = Frame('Ringhiera del lungomare')
    way = lungo(muro,-49.,46.,.52)
    for i,(p,q) in enumerate(zip(way,way[1:])):
        if nell_arena(p[1],.1) or nell_arena(q[1],.1):
            continue
        k = float(misura(p[1]))
        u, v = cala(p[1])-mare+.1, cala(q[1])-mare+.1
        h.box(p[0]+.065,p[1],u+.14*k,.035,.035,.28*k,'Ghisa verde')
        for z in (.12,.26):
            h.tube((p[0]+.065,p[1],u+z*k),(q[0]+.065,q[1],v+z*k),.011,'Ghisa verde',n=4)
    s = Frame('Scale della spiaggia')
    for d in (-39.,-29.,-18.5,-7.5,18.6,26.):
        x, k = float(muro(d))+.13, float(misura(d))
        for i in range(7):
            s.box(x+.12+.17*i,d,cala(d)-mare-.06-.105*i-.2,.169,.9*k-.004*i,.4,'Travertino')


def giardini(rng):
    """The gardens between the two walks: hedges, beds of flowers, paths with steps, and the wide upper walk under the trees."""
    f, g, h = Frame('Marina alta'), Frame('Siepi'), Frame('Terrace flowers • aiuole')
    way = lungo(corso,-50.,58.,.5)
    nastro(f,way,.62,1.36,.05,'Lastrico')
    nastro(f,way,1.36,1.46,.09,'Cordolo')
    orlo(f,way,1.46,-.08,.09,'Cordolo')
    edge = lungo(interno,-50.,46.,.5)
    nastro(f,edge,-.09,.0,.1,'Cordolo')
    orlo(f,edge,0.,-.02,.1,'Cordolo')
    for d in sentieri:
        # A path from the upper to the lower walk, with a few steps on the slope.
        a, b, w = float(corso(d))+1.44*float(misura(d)), float(interno(d))+.02, .42*float(misura(d))
        n = 12
        for i in range(n):
            p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n
            z = .5*(terreno(p,d)+terreno(q,d))+.035
            f.box(.5*(p+q),d,z-.05,q-p+.004,2.*w,.1,'Travertino' if i%2 else 'Travertino chiaro')
        for s in (-1,1):
            y = d+s*(w+.12)
            cordone(g,[(x,y,terreno(x,y)) for x in np.linspace(a+.35,b-.1,8).tolist()],.15,-.05,.17,'Siepe')
    # Clipped hedges below the upper walk, broken where a path begins.
    row = []
    for p in way:
        k = float(misura(p[1]))
        if min(abs(p[1]-d) for d in sentieri) < .85*k or not -49. < p[1] < 44.:
            if len(row) > 1:
                cordone(g,row,.17,-.05,.2,'Siepe')
            row = []
            continue
        x, d = accanto(p,1.64*k)
        row.append((x,d,terreno(x,d)))
    if len(row) > 1:
        cordone(g,row,.17,-.05,.2,'Siepe')
    for d,s,r,tone in aiuole:
        x = float(corso(d))+1.5+(float(interno(d))-float(corso(d))-1.5)*s
        k = r*float(misura(d))
        g.lump(x,d,terreno(x,d),1.12*k,.8*k,.05,'Terra',n=10,bands=2)
        for i in range(round(15*r/.6)):
            a, q = 2.4*i, k*sqrt((i+.5)/round(15*r/.6))
            u, v = x+q*cos(a), d+.72*q*sin(a)
            h.lump(u,v,terreno(u,v)+.09,.1,.1,.07,rng.choice(('Fiore %d'%tone,'Fiore %d'%tone,'Ficus 4','Fiore 3')),rng,n=5,bands=2)


sentieri = -41.,-34.4,-14.4,-6.2,1.4,8.6,15.6,23.4,31.,39.                                         # where paths cross the gardens
aiuole = (-44.5,.3,.8,0),(-45.5,.75,.7,2),(-37.6,.3,.75,1),(-38.,.8,.6,0),(-11.6,.78,.55,2),(-9.,.3,.5,0),(-3.2,.74,.55,1),(-1.6,.2,.4,2),(4.6,.6,.5,0),(11.6,.62,.55,2),(18.6,.6,.55,1),(21.,.7,.4,0),(27.,.6,.5,2),(35.,.6,.5,0)   # beds of flowers as (depth, share of the way to the lower walk, size, colour)


def strada():
    """The Corso Vittorio Emanuele III with its kerbs, crossings and the pavement in front of the villas."""
    f = Frame('Corso Vittorio Emanuele III')
    way = lungo(corso,-50.,60.,.5)
    nastro(f,way,-.58,.58,.025,'Asfalto')
    for s in (-1,1):
        a, b = sorted((s*.58,s*.64))
        nastro(f,way,a,b,.07,'Cordolo')
        orlo(f,way,s*.58,-.02,.07,'Cordolo')
    nastro(f,way,-1.02,-.64,.06,'Marciapiede')
    nastro(f,way,-.012,.012,.031,'Smalto',gap=1)
    for d in sentieri[:-1]:
        k = float(misura(d))
        p = min(way,key=lambda p: abs(p[1]-d))
        for i in range(7):
            x, y = accanto(p,(-.48+.16*i)*k)
            f.child(x,y,terreno(x,y)+.034,degrees(p[2])-90.).box(0.,0.,0.,.09*k,.5*k,.006,'Smalto')


# --- The arena and Athena ------------------------------------------------------------------------

def bordo_arena(u):
    """How far inland the arena reaches at a point along its open side: up to the sea wall."""
    c, s = cos(radians(conca[2])), sin(radians(conca[2]))
    v = raggio
    for _ in range(8):
        v = (conca[0]+c*u-float(muro(conca[1]+s*u+c*v)))/s
    return v


def rampa(v, top):
    """Height of the ramps between the walk and the quay."""
    return fondo*min(1.,max(0.,(top-v)/top))


def seduto(f, rng, h=.33):
    """Someone sitting on a step."""
    k = h/.47
    panno, pelle = rng.choice(panni), rng.choice(('Pelle','Pelle','Pelle chiara','Pelle scura'))
    gambe = rng.choice(('Blu notte','Blu notte','Calce','Porta','Pelle'))
    f.tube((0.,.03*k,.03*k),(0.,.06*k,.22*k),.06*k,panno,.068*k,n=5)
    for s in (-1,1):
        f.tube((s*.035*k,.02*k,.05*k),(s*.045*k,-.13*k,.06*k),.032*k,gambe,n=4)
        f.tube((s*.045*k,-.13*k,.06*k),(s*.045*k,-.15*k,-.09*k),.026*k,gambe,n=4)
    f.lump(0.,.05*k,.29*k,.038*k,.042*k,.046*k,pelle,n=6,bands=2)
    f.tube((0.,.06*k,.295*k),(0.,.06*k,.345*k),.044*k,rng.choice(('Capelli','Capelli','Capelli chiari')),.027*k,n=6)


def arena(rng):
    """The open-air theatre: steps in a half round, a broad ramp on either side and a quay with the monument at the water."""
    f = Frame('Arena dello Stretto',conca[0],conca[1],0.,conca[2])
    gradi, n, interno_ = 7, 54, 1.9
    passo, alzata = (raggio-interno_)/gradi, (.045-fondo)/gradi
    ring = [(cos(pi*i/n),sin(pi*i/n)) for i in range(n+1)]
    for k in range(gradi):
        r, z = interno_+passo*k, fondo+alzata*k
        for (a,b),(c,e) in zip(ring,ring[1:]):
            f.face([(r*c,r*e,z),(r*a,r*b,z),(r*a,r*b,z+alzata),(r*c,r*e,z+alzata)],'Travertino scuro')
            f.face([(q*u,q*v,z+alzata) for q,u,v in ((r,a,b),(r+passo,a,b),(r+passo,c,e),(r,c,e))],'Travertino chiaro' if k%2 else 'Travertino')
        for s in (-1,1):                                                              # the stepped ends, towards the water
            quad = [(s*r,0.,fondo),(s*(r+passo),0.,fondo),(s*(r+passo),0.,z+alzata),(s*r,0.,z+alzata)]
            f.face(quad[::s],'Travertino')
        if k < gradi-1:                                                               # stairs between the blocks of seats
            for a in (30.,64.,98.,132.,160.):
                q = r+.26*passo
                e = f.child(q*cos(radians(a)),q*sin(radians(a)),z+alzata*1.25,a-90.)
                e.box(0.,0.,0.,.36,.5*passo,.5*alzata,'Marmo')
    # The deck above the last row, out to the sea wall and down both sides.
    cut = raggio+.1
    us = [-cut,*[raggio*cos(pi*i/40) for i in range(40,-1,-1)],cut]
    for a,b in zip(us,us[1:]):
        inner = [sqrt(max(0.,raggio*raggio-u*u)) for u in (a,b)]
        outer = [bordo_arena(u)+.3 for u in (a,b)]
        f.face([(a,inner[0],.045),(b,inner[1],.045),(b,outer[1],.045),(a,outer[0],.045)],'Lastrico chiaro')
    gaps = 6.,30.,64.,98.,132.,160.,174.                                                    # a low wall behind the last row, open at the stairs
    for a,b in zip(gaps,gaps[1:]):
        way = [radians(a+3.6+(b-a-7.2)*i/8.) for i in range(9)]
        cordone(f,[((raggio+.09)*cos(t),(raggio+.09)*sin(t)) for t in way],.12,.04,.2,'Marmo')
    # Ramps, with their walls on the inside and towards the beach.
    for s in (-1,1):
        top, m = bordo_arena(s*(cut+.5*(fianco-cut)))+.06, 12
        for i in range(m):
            p, q = top*(1.-i/m), top*(1.-(i+1)/m)
            y, z = rampa(p,top)+.03, rampa(q,top)+.03
            road = [(s*cut,q,z),(s*fianco,q,z),(s*fianco,p,y),(s*cut,p,y)]
            f.face(road[::s],'Lastrico rosa' if i%3 == 1 else 'Lastrico chiaro')
            wall = [(s*cut,q,z-.05),(s*cut,p,y-.05),(s*cut,p,.22),(s*cut,q,.22)]
            f.face(wall[::s],'Travertino')
        f.box(s*(cut-.05),.5*(top-.1),.245,.22,top-.1,.05,'Marmo')
        f.face([(s*(cut-.1),0.,.22),(s*(cut-.1),top-.1,.22),(s*(cut-.1),top-.1,.04),(s*(cut-.1),0.,.04)][::s],'Travertino')
        out = fianco+.17
        for i in range(m+4):
            p, q = [top+(-sporto-top)*(i+e)/(m+4) for e in (0,1)]
            y, z = rampa(p,top)+.2, rampa(q,top)+.2
            f.face([(s*fianco,p,y-.25),(s*fianco,q,z-.25),(s*fianco,q,z),(s*fianco,p,y)][::s],'Travertino')
            f.face([(s*out,q,-1.6),(s*out,p,-1.6),(s*out,p,y),(s*out,q,z)][::s],'Bugnato chiaro')
            f.face([(s*fianco,q,z),(s*out,q,z),(s*out,p,y),(s*fianco,p,y)][::s],'Marmo')
        f.face([(s*fianco,top,.23),(s*out,top,.23),(s*out,top,-1.),(s*fianco,top,-1.)][::s],'Travertino')
    # The floor of the arena with its rings, and the quay with a round bastion for the monument.
    for i,(r,mat) in enumerate(((interno_,'Lastrico chiaro'),(1.5,'Lastrico rosa'),(1.34,'Lastrico chiaro'),(.72,'Lastrico rosa'),(.58,'Travertino chiaro'))):
        loop = [(r*cos(2*pi*j/44),r*sin(2*pi*j/44)) for j in range(44)]
        f.face([(u,v,fondo+.012+.006*i) for u,v in (loop if i else [p for p in loop if p[1] > -.001])],mat)
    bastione = [(1.55*cos(pi*j/16),-sporto-1.25*sin(pi*j/16)) for j in range(16,-1,-1)]
    f.face([(-fianco,-sporto,fondo+.006),(fianco,-sporto,fondo+.006),(fianco,0.,fondo+.006),(-fianco,0.,fondo+.006)],'Lastrico chiaro')
    f.face([(u,v,fondo+.006) for u,v in bastione],'Lastrico chiaro')
    bordo = [(-fianco-.17,-sporto),*bastione,(fianco+.17,-sporto)]
    for (a,b),(c,e) in zip(bordo,bordo[1:]):
        f.face([(a,b,-1.7),(c,e,-1.7),(c,e,-1.02),(a,b,-1.02)],'Muro bagnato')
        f.face([(a,b,-1.02),(c,e,-1.02),(c,e,fondo+.03),(a,b,fondo+.03)],'Bugnato chiaro')
    cordone(f,[(-fianco-.185,-sporto),*bastione,(fianco+.185,-sporto)],.24,fondo-.06,fondo+.08,'Marmo')      # its ends stand proud of the ramps
    # Benches of stone along the quay and lamps under the steps.
    for u in (-4.6,-3.4,-2.5,2.5,3.4,4.6):
        panchina(f.child(u,-sporto+.42,fondo+.01),.56)
    for a in (22.,58.,90.,122.,158.):
        q = .82
        luce(f,'Luce dell arena',(q*cos(radians(a)),q*sin(radians(a)),fondo+.75),9.,.3,'ffcf96')
    # The audience, and people who stroll on the deck and the ramps.
    g = Frame('Pubblico',conca[0],conca[1],0.,conca[2])
    for _ in range(64):
        k, a = rng.randrange(1,gradi), rng.uniform(8.,172.)
        if any(abs(a-c) < 6. for c in (30.,64.,98.,132.,160.)):
            continue
        r = interno_+passo*k+.5*passo-.06
        for j in range(rng.choice((1,1,2,3))):
            e = a+j*3.4
            seduto(g.child(r*cos(radians(e)),r*sin(radians(e)),fondo+alzata*k,e-90.+rng.uniform(-14.,14.)),rng)
    for u,v in ((-1.,.5),(.6,.9),(1.1,-.7),(-1.9,-.9),(2.4,-1.),(3.6,-.8),(-3.4,-1.05),(-.4,-.9)):
        for j in range(rng.choice((1,2,2))):
            persona(g.child(u+.2*j,v+.05*j,fondo+.03,rng.uniform(0.,360.)),rng)
    for s in (-1,1):
        for v in (3.2,2.2,1.1,.1):
            persona(g.child(s*rng.uniform(4.5,5.1),v,rampa(v,bordo_arena(s*4.75)+.06)+.03,rng.choice((0.,180.))+rng.uniform(-20.,20.)),rng)
    for a in (40.,52.,75.,88.,110.,121.,146.):
        r = raggio+.45
        persona(g.child(r*cos(radians(a)),min(r*sin(radians(a)),bordo_arena(r*cos(radians(a)))+.1),.05,rng.uniform(0.,360.)),rng)


def atena(f, h):
    """Athena in bronze, on guard: a long robe, a crested helmet, the spear upright in her right hand and the round shield on her left arm."""
    m = 'Bronzo'
    f.box(0.,0.,.03*h,.46*h,.4*h,.06*h,m)
    g = f.child(0.,0.,.06*h)
    tornio(g,[(0.,.17*h),(.03*h,.175*h),(.2*h,.142*h),(.4*h,.13*h),(.5*h,.122*h),(.52*h,.15*h),(.58*h,.1*h),(.66*h,.112*h),(.75*h,.14*h),(.81*h,.115*h),(.835*h,.05*h),(.86*h,.042*h)],m,12)
    for i in range(14):                                                               # folds of the robe
        a = 2*pi*i/14+.1
        g.tube((.17*h*cos(a),.17*h*sin(a),.01*h),(.126*h*cos(a),.126*h*sin(a),.5*h),.014*h,m,.008*h,n=4)
    g.tube((.05*h,-.1*h,.02*h),(.03*h,-.15*h,.27*h),.05*h,m,.03*h,n=6)                    # the knee of the free leg under the cloth
    for i in range(9):                                                                # the aegis, with its fringe of snakes
        a = -pi*.95+pi*.9*i/8
        g.tube((.1*h*cos(a),.1*h*sin(a),.8*h),(.15*h*cos(a),.15*h*sin(a),.66*h),.016*h,'Bronzo chiaro',.007*h,n=4)
    g.lump(0.,-.128*h,.715*h,.03*h,.02*h,.035*h,'Bronzo chiaro',n=6,bands=3)
    g.lump(0.,-.008*h,.915*h,.048*h,.056*h,.062*h,m,n=8,bands=5)
    g.lump(0.,.006*h,.935*h,.056*h,.066*h,.055*h,'Bronzo chiaro',n=8,bands=4)              # the helmet pushed back, and its crest
    crest = [(0.,(.02+.092*cos(t))*h,(.955+.085*sin(t))*h) for t in [pi*1.02-1.55*pi*i/9 for i in range(10)]]
    for p,q in zip(crest,crest[1:]):
        g.beam(p,q,.024*h,.045*h,m)
    g.tube((-.13*h,0.,.775*h),(-.23*h,-.05*h,.66*h),.036*h,m,.03*h,n=6)
    g.tube((-.23*h,-.05*h,.66*h),(-.255*h,-.15*h,.83*h),.028*h,m,.02*h,n=6)
    g.tube((-.255*h,-.15*h,-.05*h),(-.255*h,-.15*h,1.22*h),.012*h,m,n=5)
    g.tube((-.255*h,-.15*h,1.22*h),(-.255*h,-.15*h,1.38*h),.028*h,'Bronzo chiaro',.003*h,n=5)
    g.tube((.13*h,0.,.775*h),(.22*h,-.03*h,.6*h),.036*h,m,.03*h,n=6)
    e = g.child(.265*h,-.05*h,.52*h,90.)                                               # the shield, its face to her left
    for d,r,tone in ((0.,.235,m),(-.018,.215,'Bronzo chiaro'),(-.03,.15,m)):
        e.tube((0.,d*h+.02*h,0.),(0.,d*h,0.),r*h,tone,(r-.012)*h,n=22)
    e.lump(0.,-.036*h,0.,.055*h,.03*h,.06*h,'Bronzo chiaro',n=8,bands=4)


def monumento():
    """The marble monument at the water's edge. Athena looks at the town."""
    f = Frame('Monumento sul mare',*mondo(Frame('Arena dello Stretto',conca[0],conca[1],0.,conca[2]),0.,-sporto-.18),fondo+.01,-14.)
    m = 'Marmo'
    z = 0.
    for w,h in ((1.62,.09),(1.36,.09),(1.1,.09)):
        f.box(0.,0.,z+h*.5,w,w,h,'Travertino chiaro')
        z += h
    f.box(0.,0.,z+.05,.9,.9,.1,'Marmo grigio')
    f.box(0.,0.,z+.44,.78,.78,.7,m)
    f.box(0.,0.,z+.83,.92,.92,.08,m)
    for a in range(4):                                                                # bronze prows and wreaths on the base
        g = f.child(0.,0.,z,90.*a)
        g.prism([(-.09,.3),(.0,.2),(.09,.3),(.05,.52),(-.05,.52)],-.6,.2,'Bronzo')
        g.box(0.,-.4,.62,.5,.02,.05,'Bronzo chiaro')
    z += .87
    low, up, top = .25, .205, 4.1
    for i in range(4):
        a, b = radians(45.+90.*i), radians(135.+90.*i)
        p, q = [(sqrt(2.)*cos(t),sqrt(2.)*sin(t)) for t in (a,b)]
        f.face([(q[0]*low,q[1]*low,z),(p[0]*low,p[1]*low,z),(p[0]*up,p[1]*up,top),(q[0]*up,q[1]*up,top)][::-1],m)
        g = f.child(0.,0.,0.,90.*i)
        for s in (-1,1):                                                              # flat strips on the edges of the shaft
            g.beam((s*(low-.045),-low-.008,z),(s*(up-.045),-up-.008,top),.07,.03,m)
        for t,mat in ((.3,'Bronzo'),(.62,'Bronzo chiaro')):
            w = low+(up-low)*t
            g.tube((0.,-w-.03,z+(top-z)*t),(0.,-w+.02,z+(top-z)*t),.115,mat,n=14)
    f.box(0.,0.,z+.05,.62,.62,.1,m)
    for h,w in ((.0,.5),(.07,.6),(.14,.7)):
        f.box(0.,0.,top+h+.03,w,w,.074,m)
    f.box(0.,0.,top+.27,.52,.52,.14,'Marmo grigio')
    atena(f.child(0.,0.,top+.34,-54.,name='Atena'),1.32)
    luce(f,'Luce del monumento',(-1.6,-1.9,.5),60.,.3,'ffd9a8',(0.,0.,2.6))
    luce(f,'Luce di Atena',(-1.1,-1.5,3.2),70.,.2,'ffe2bc',(0.,0.,top+1.1))


# --- On the lawns --------------------------------------------------------------------------------

def nel_prato(d, s):
    """A point in the gardens: depth, and the share of the way from the upper to the lower walk."""
    a, b = float(corso(d))+1.5*float(misura(d)), float(interno(d))
    return a+(b-a)*s, d


def filo(f, a, b, r, mat):
    """A wire between two points: three sides, no ends."""
    p, q = f.p(*a), f.p(*b)
    way = (q-p).normalized()
    u = way.cross(f.z if abs(way.dot(f.z)) < .8 else f.d).normalized()
    v = way.cross(u)
    ring = [r*(cos(t)*u+sin(t)*v) for t in (pi/2,pi/2+2*pi/3,pi/2+4*pi/3)]
    f.parts.add([e+o for e in (p,q) for o in ring],[(i,(i+1)%3,3+(i+1)%3,3+i) for i in range(3)],mat)


def colonna_di_rete(f, h, r):
    """One column of Opera: bars and hoops of wire with a crossed mesh between them, on a drum and under a flared capital."""
    m, n = 'Rete', 8
    ring = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    f.tube((0.,0.,-.05),(0.,0.,.05),1.7*r,'Travertino',n=8)
    foot, neck = .05, .84*h
    for i,(u,v) in enumerate(ring):
        filo(f,(r*u,r*v,foot),(.82*r*u,.82*r*v,neck),.009,m)
        filo(f,(.82*r*u,.82*r*v,neck),(1.75*r*u,1.75*r*v,.96*h),.009,m)
        p, q = ring[(i+1)%n]
        for k in range(4):                                                            # the crossed wires
            a, b = foot+(neck-foot)*k/4., foot+(neck-foot)*(k+1)/4.
            s, t = r*(1.-.18*k/4.), r*(1.-.18*(k+1)/4.)
            filo(f,(s*u,s*v,a),(t*p,t*q,b),.0055,m)
    for z,s in ((foot+.01,1.12),(.25*h,.95),(.48*h,.9),(.68*h,.86),(neck,.92),(.96*h,1.75)):
        for (u,v),(p,q) in zip(ring,ring[1:]+ring[:1]):
            filo(f,(s*r*u,s*r*v,z),(s*r*p,s*r*q,z),.0095,m)
    k = 2.*r
    for (a,b),(c,e) in zip(((-k,-k),(k,-k),(k,k),(-k,k)),((k,-k),(k,k),(-k,k),(-k,-k))):
        f.tube((a,b,.985*h),(c,e,.985*h),.014,m,n=4)
    for a,b in ((-k,-k),(k,-k)):
        f.tube((a,b,.985*h),(-a,-b,.985*h),.008,m,n=3)


def opera(rng):
    """The 46 columns of Opera, set out on the lawn like the plan of a temple."""
    f, g = Frame('Opera'), Frame('Opera • ghiaia')
    posti = [(i,j) for j in range(13) for i in range(6) if i in (0,5) or j in (0,12)]+[(i,j) for j in range(3,9) for i in (2,3)]
    def at(i, j):
        d = -32.4+1.16*j
        a, b = float(corso(d))+2.25, float(interno(d))-.55
        return .5*(a+b)+(i-2.5)*.74, d
    for i,j in posti:
        x, d = at(i,j)
        colonna_di_rete(f.child(x,d,terreno(x,d),7.*(i+j)),1.62,.098)
    for i in (0,5):
        way = [at(i,j) for j in range(13)]
        cordone(g,[(x,d,terreno(x,d)) for x,d in way],.5,-.05,.022,'Ghiaia')
    for j in (0,12):
        way = [at(i*.5+.5,j) for i in range(9)]
        cordone(g,[(x,d,terreno(x,d)) for x,d in way],.5,-.05,.018,'Ghiaia')
    for i,j in ((.5,.5),(4.5,3.5),(.5,6.5),(4.5,9.5),(2.5,11.5)):
        x, d = at(i,j)
        luce(f,'Luce di Opera',(x,d,terreno(x,d)+.5),11.,.35,'ffcf96')
    folk = Frame('Visitatori di Opera')
    for i,j,n in ((1.,1.6,2),(4.,2.4,1),(1.4,4.6,2),(4.2,6.,3),(1.2,8.4,1),(3.,10.6,2),(4.2,11.3,1),(2.5,2.2,2)):
        x, d = at(i,j)
        for k in range(n):
            u, v = x+.22*k, d+rng.uniform(-.1,.1)
            persona(folk.child(u,v,terreno(u,v)+.01,rng.uniform(0.,360.)),rng)


def ridotto(f, k):
    """The same frame with shorter axes, for a model that has to be smaller."""
    f.x, f.d, f.z = f.x*k, f.d*k, f.z*k
    return f


def gelato(f, h):
    """A big cone with three scoops, the sign of the kiosk."""
    f.tube((0.,0.,0.),(0.,0.,.6*h),.012*h,'Cotto chiaro',.17*h,n=9)
    for x,d,z,tone in ((-.09,-.03,.68,'Rosa'),(.09,-.03,.69,'Lime'),(0.,.03,.82,'Smalto')):
        f.lump(x*h,d*h,z*h,.13*h,.13*h,.13*h,tone,n=9,bands=5)


def chiosco(rng):
    """The green kiosk with its ice-cream and tables under parasols."""
    x, d = -2.75, -10.3
    z = terreno(x,d)
    piano_ = Frame('Chiosco dei gelati',x,d,z,-24.)
    f = ridotto(piano_.child(),.74)
    n, r = 8, .8
    f.tube((0.,0.,-.3),(0.,0.,.05),1.32*r,'Travertino chiaro',n=16)
    tornio(f,[(.05,r),(.38,r)],'Verde',n)
    tornio(f,[(.38,1.1*r),(.43,1.1*r)],'Smalto',n)
    tornio(f,[(.43,.9*r),(.92,.9*r)],vetri[5],n)
    tan_ = sin(pi/n)/cos(pi/n)
    for i in range(n):
        a = pi/n+2*pi*i/n
        f.box(.94*r*cos(a),.94*r*sin(a),.68,.06,.06,.52,'Verde scuro')
        b = a+pi/n
        e = f.child(.9*r*cos(b)*cos(pi/n),.9*r*sin(b)*cos(pi/n),0.,degrees(b)+90.)
        for t in (-.18,0.,.18):
            e.box(t*r*1.4,-.012,.68,.018,.018,.48,'Verde scuro')
        for t in (-1.,-.5,0.,.5):                                                      # the awning all round
            p, q = .82*r*tan_*t, .82*r*tan_*(t+.5)
            e.face([(1.32*p,-.42,.86),(1.32*q,-.42,.86),(q,-.02,1.),(p,-.02,1.)],'Verde' if int(2*t)%2 else 'Smalto')
            e.face([(1.32*p,-.42,.79),(1.32*q,-.42,.79),(1.32*q,-.42,.86),(1.32*p,-.42,.86)],'Verde' if int(2*t)%2 else 'Smalto')
    tornio(f,[(.99,1.0*r),(1.03,1.04*r),(1.14,.8*r),(1.3,.36*r),(1.34,.3*r),(1.5,.3*r),(1.52,.38*r),(1.72,.06*r)],'Ghisa verde',n)
    f.tube((0.,0.,1.7),(0.,0.,1.95),.02,'Ghisa verde',.006,n=5)
    gelato(f.child(1.02,-.74,.05),.62)
    luce(f,'Luce del chiosco',(0.,-1.,.74),13.,.2,'ffd9a0')
    t = Frame('Tavoli del chiosco')
    for u,v,tela in ((-1.15,-1.1,'Verde'),(-.1,-1.95,'Giallo'),(1.2,-1.75,'Verde'),(1.95,-.55,'Arancio'),(-1.75,.25,'Giallo'),(.6,-2.95,'Verde')):
        a, b = mondo(piano_,u,v)
        ombrellone(t.child(a,b,terreno(a,b)+.03,rng.uniform(0.,90.)),.46,tela,.52)
        for k in range(rng.choice((1,2,3))):
            q = 2.1*k+.4+rng.uniform(-.2,.2)
            seduto(t.child(a+.25*cos(q),b+.25*sin(q),terreno(a,b)+.12,degrees(q)-90.),rng,.31)
    for u,v,turn in ((-.32,-1.05,176.),(.1,-1.08,190.),(.42,-1.22,150.),(.86,-1.02,200.)):
        a, b = mondo(piano_,u,v)
        persona(t.child(a,b,terreno(a,b)+.02,turn-24.),rng)
    g = Frame('Marina alta')
    loop = [mondo(piano_,2.55*cos(2*pi*i/18),2.35*sin(2*pi*i/18)-.75) for i in range(18)]
    loop = [(min(p,float(interno(q))-.12),q) for p,q in loop]
    g.face([(p,q,terreno(p,q)+.03) for p,q in loop],'Ghiaia')


def figura(f, h, posa, rng):
    """A bronze figure with lines worked into its skin: crouching, or sitting with its arms around its knees."""
    m = 'Bronzo chiaro'
    if posa == 'accucciata':
        f.lump(0.,.1*h,.42*h,.2*h,.26*h,.24*h,m,n=10,bands=6)
        f.lump(0.,-.12*h,.62*h,.2*h,.18*h,.17*h,m,n=10,bands=5)
        f.lump(0.,-.34*h,.6*h,.11*h,.13*h,.13*h,m,n=9,bands=5)
        for s in (-1,1):
            f.tube((s*.17*h,.12*h,.4*h),(s*.24*h,-.24*h,.38*h),.1*h,m,.075*h,n=8)
            f.tube((s*.24*h,-.24*h,.38*h),(s*.2*h,.02*h,.06*h),.07*h,m,.05*h,n=7)
            f.tube((s*.17*h,-.14*h,.66*h),(s*.25*h,-.42*h,.36*h),.055*h,m,.045*h,n=7)
            f.tube((s*.25*h,-.42*h,.36*h),(s*.17*h,-.5*h,.05*h),.045*h,m,.04*h,n=7)
    else:
        f.lump(0.,.06*h,.22*h,.25*h,.23*h,.2*h,m,n=10,bands=5)
        f.tube((0.,.06*h,.24*h),(0.,.02*h,.66*h),.19*h,m,.15*h,n=10)
        f.lump(0.,-.06*h,.86*h,.12*h,.14*h,.15*h,m,n=10,bands=6)
        for s in (-1,1):
            f.tube((s*.13*h,-.02*h,.2*h),(s*.14*h,-.34*h,.5*h),.1*h,m,.075*h,n=8)
            f.tube((s*.14*h,-.34*h,.5*h),(s*.13*h,-.36*h,.05*h),.07*h,m,.05*h,n=7)
            f.tube((s*.19*h,.02*h,.66*h),(s*.2*h,-.32*h,.4*h),.055*h,m,.045*h,n=7)
            f.tube((s*.2*h,-.32*h,.4*h),(-s*.02*h,-.44*h,.36*h),.045*h,m,.04*h,n=7)
    for i in range(12):                                                               # darker lines like the paths of a maze
        a, z = 2.4*i, (.16+.05*i)*h
        r = (.255-.05*abs(z/h-.4))*h
        f.beam((r*cos(a)-.06*h,.06*h+r*sin(a),z),(r*cos(a)+.06*h,.06*h+r*sin(a),z+.03*h),.02*h,.05*h,'Bronzo')


def statue(rng):
    f = Frame('Bronzi sui prati')
    for d,s,posa,h,turn in ((-17.,.5,'seduta',1.05,-34.),(-3.9,.3,'accucciata',1.05,28.),(3.2,.55,'seduta',.95,-40.),(12.4,.45,'accucciata',.9,-30.)):
        x, y = nel_prato(d,s)
        z = terreno(x,y)
        f.box(x,y,z+.05,.82*h,.82*h,.18,'Marmo grigio')
        figura(f.child(x,y,z+.14,turn),h,posa,rng)
    x, d = nel_prato(-3.9,.3)
    luce(f,'Luce delle statue',(x+.2,d-1.1,terreno(x,d)+.35),9.,.2,'ffd9a8',(x,d,terreno(x,d)+.7))


# --- Trees along the walks -------------------------------------------------------------------------

def fico(x, d, h, r, rng, count=11):
    """One of the old figs of the seafront: a trunk of many stems on buttressed roots under a broad dark crown."""
    f = Frame('Tronchi dei ficus',x,d,terreno(x,d),rng.uniform(0.,360.))
    m = 'Corteccia grigia'
    for i in range(7):
        a = 2*pi*i/7+rng.uniform(-.2,.2)
        u, v = cos(a), sin(a)
        f.tube((.2*r*u,.2*r*v,-.03),(.07*r*u,.07*r*v,.3*h),.07*r,m,.075*r,n=5)
        f.tube((.42*r*u,.42*r*v,-.03),(.14*r*u,.14*r*v,.12*h),.03*r,m,.07*r,n=4)
        f.tube((.07*r*u,.07*r*v,.28*h),(.5*r*u,.5*r*v,.62*h),.06*r,m,.03*r,n=5)
    crown = f.child(name='Crown clusters • ficus')
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.7*sqrt((i+.15)/count)
        s = r*rng.uniform(.38,.5)
        crown.spray(q*cos(a),q*sin(a),h*(.78-.2*(q/r)**2)+rng.uniform(-.04,.04)*h,s,s,.72*s,'Ficus %d'%rng.choice((1,2,2,3)),rng,n=7)
    crown.finish_crown(first)


def alberi(rng):
    """Palms along both walks and the great figs between them."""
    for k,d in enumerate((-47.,-43.6,-40.2,-36.8,-33.2,-29.8,-26.4,-23.,-19.6,-16.2,-12.6,-9.2,-5.6,-2.2,1.6,16.4,19.6,22.8,26.,29.2,32.4,35.8,39.4,43.)):
        s = float(misura(d))
        x = float(interno(d))+.3*s+(.12 if k%2 else 0.)
        palma(Frame('Tronchi delle palme',x,d,cala(d)-mare,rng.uniform(0.,360.)),s*rng.uniform(1.95,2.5),rng,d < 24.)
        if k%2 == 0 and not nell_arena(d,1.6) and d < 40.:
            x = float(muro(d))-.36*s
            palma(Frame('Tronchi delle palme',x,d+1.6,cala(d+1.6)-mare,rng.uniform(0.,360.)),s*rng.uniform(1.75,2.2),rng,d < 24.)
    for k,d in enumerate((-45.4,-39.4,-36.,-31.4,-27.6,-23.6,-19.4,-12.,-8.,-1.4,6.,11.2,17.8,25.6,33.6,41.)):
        s = float(misura(d))
        x = float(corso(d))+1.18*s
        if k%3 != 2:
            palma(Frame('Tronchi delle palme',x,d,terreno(x,d),rng.uniform(0.,360.)),s*rng.uniform(2.3,2.9),rng,d < 24.)
    for d,s,h,r in ((-43.,.5,2.5,1.75),(-12.8,.22,2.3,1.35),(-7.6,.62,2.1,1.2),(-.8,.72,2.2,1.2),(6.,.3,2.4,1.35),(13.6,.35,2.35,1.4),(19.2,.4,1.75,1.1),(24.6,.4,1.45,.9),(29.4,.4,1.2,.8),(34.6,.45,.95,.62),(40.,.4,.75,.5)):
        x, y = nel_prato(d,s)
        fico(x,y,h,r,rng,11 if d < 20. else 8)
    for d,s,r in ((-35.6,.12,.22),(-15.2,.3,.26),(-15.7,.62,.22),(2.4,.2,.2),(8.,.75,.18),(10.4,.3,.22),(16.6,.7,.2),(21.6,.25,.2),(-24.4,.05,.2),(-28.8,.95,.2),(-20.3,.93,.22)):
        x, y = nel_prato(d,s)
        cespuglio(Frame('Giardini',x,y,terreno(x,y)),r,rng,rng.choice((None,0,1,3)))


# --- The beach ---------------------------------------------------------------------------------------

tele = (('Rosso','Smalto'),('Blu','Smalto'),('Giallo','Arancio'),('Verde','Smalto'),('Turchese','Smalto'),('Rosa','Smalto'),('Celeste','Giallo'),('Arancio','Smalto'))


def lettino(f, tela):
    f.box(0.,-.05,.075,.17,.36,.025,tela)
    f.beam((0.,.13,.08),(0.,.24,.2),.17,.02,tela)
    for u in (-.07,.07):
        for v in (-.2,.1):
            f.box(u,v,.035,.016,.016,.07,'Smalto')


def cabina(f, tono, w=.5, h=.66):
    """A bathing cabin of painted boards."""
    f.box(0.,.3,.03,w+.1,.8,.06,'Tavolato')
    f.box(0.,.34,.06+h*.5,w,.56,h,tono)
    for i in range(1,5):
        pannello(f,w*(i/5-.5),.057,.06+h*.5,.014,h,'Smalto')
    f.box(0.,.05,.06+.25,.24,.02,.5,'Smalto')
    f.prism([(-w*.5-.05,.06+h),(w*.5+.05,.06+h),(0.,.06+h+.2)],-.0,.68,'Smalto')
    f.prism([(-w*.5-.07,.075+h),(0.,.075+h+.215),(0.,.075+h+.25),(-w*.5-.07,.075+h+.035)],-.03,.74,tono)
    f.prism([(w*.5+.07,.075+h),(w*.5+.07,.075+h+.035),(0.,.075+h+.25),(0.,.075+h+.215)],-.03,.74,tono)


def spiaggia_viva(rng):
    """Parasols in rows, cabins at the foot of the wall, boats on the sand and bathers."""
    f, folk = Frame('Ombrelloni'), Frame('Bagnanti')
    def al_mare(d, off):
        """A spot on the sand, off metres from the water."""
        x = float(riva(d))-off
        return x, d, lido(x,d)
    for n,(a,b,rows) in enumerate(((-47.,-41.,3),(-37.4,-30.6,3),(-27.4,-20.4,3),(-16.4,-9.6,2),(17.4,24.6,1),(27.6,38.,1))):
        for r in range(rows):
            d = a+.35*(r%2)
            while d < b:
                k = float(misura(d))
                x, y, z = al_mare(d,1.35+.98*r+rng.uniform(-.05,.05))
                if x > float(muro(d))+.75:
                    one, two = tele[(n*3+r)%len(tele)]
                    parasole(f.child(x,y,z,rng.uniform(-6.,6.)),.43*k,one,two,.52*k)
                    for s in (-1,1):
                        g = f.child(x+.27*s*k,y-.04,z,rng.uniform(-90.,-78.))
                        lettino(g,two)
                        if rng.random() < .5:
                            bagnante(folk.child(x+.27*s*k,y-.04,z+.08,rng.uniform(-90.,-78.)+180.),rng,'lie',.33)
                d += 1.02*k
    g = Frame('Cabine')
    for n,(d0,count) in enumerate(((-46.4,7),(-28.4,8))):
        for i in range(count):
            d = d0+.74*i
            x = float(muro(d))+.95
            cabina(g.child(x,d,lido(x,d)-.02,82.),('Celeste','Giallo','Smalto','Turchese','Rosa','Smalto','Blu','Lime')[(i+3*n)%8])
    # Wooden boats drawn up on the sand.
    b = Frame('Gozzi sulla spiaggia')
    for d,off,turn,l,tone in ((-39.8,1.2,8.,1.15,'Celeste'),(-39.,1.15,-6.,1.05,'Smalto'),(-29.2,.95,14.,1.1,'Rosso'),(-8.2,1.15,-12.,1.2,'Blu'),(-7.4,1.3,4.,1.1,'Verde'),(-6.4,1.2,-4.,1.15,'Smalto'),(-5.3,1.35,10.,1.05,'Giallo'),(.6,1.3,-8.,1.1,'Celeste'),(1.5,1.35,6.,1.,'Rosso'),(16.4,.7,20.,.9,'Blu')):
        x, y, z = al_mare(d,off)
        gozzo(b.child(x,y,z+.1,turn),l*float(misura(d)),tone,rng)
    for _ in range(46):
        d = rng.uniform(-46.,2.)
        off = rng.uniform(-.5,2.6)
        x, y, z = al_mare(d,off)
        if x < float(muro(d))+.8:
            continue
        pose = 'stand' if off > .25 else 'wade'
        z = z if off > .25 else cala(d)
        bagnante(folk.child(x,y,z,rng.uniform(0.,360.)),rng,pose if rng.random() < .75 or off < .3 else 'sit')
    # The watch: a high chair and its rowing boat.
    x, y, z = al_mare(-22.6,.75)
    w = f.child(x,y,z,-60.)
    for s in (-1,1):
        for v in (-.13,.13):
            w.tube((s*.17,v*1.3,-.03),(s*.12,v,.66),.016,'Smalto',n=4)
    w.box(0.,0.,.67,.34,.34,.03,'Rosso')
    w.box(0.,.16,.8,.32,.02,.24,'Rosso')
    persona(w.child(0.,-.02,.68),rng,.28)
    # Buoys off the beach.
    q = Frame('Gavitelli')
    for d in range(-46,-14,2):
        x = float(riva(d))+3.1+.25*sin(.7*d)
        q.lump(x,float(d),cala(d)+.03,.06,.06,.06,'Arancio' if d%4 else 'Smalto',n=6,bands=3)


# --- Under way ---------------------------------------------------------------------------------------

def in_mare(rng):
    """Boats and ships. The sea draws the wakes from the same list."""
    def at(what, name):
        x, d, turn, l, _ = rotta[what]
        return Frame(name,x,d,cala(d)+.01,turn), l
    feluca(*at('feluca','Feluca del pescespada'),'Verde')
    caronte(*at('caronte','Traghetto • 1'),'Blu')
    caronte(*at('caronte b','Traghetto • 2'),'Rosso')
    aliscafo(*at('aliscafo','Aliscafo'))
    f, l = at('nave','Nave al largo')
    nave(f,l,'Carena')
    motoscafo(*at('motoscafo','Motoscafo'),'Rosso')
    f, l = at('gozzo','Gozzo in mare')
    gozzo(f,l,'Celeste',rng)
    persona(f.child(-.1*l,0.,.1*l),rng,.3)
    for i in range(6):
        f, l = at('vela %d'%i,'Barche a vela')
        barca_a_vela(f,l,('Blu','Rosso','Verde','Arancio','Blu notte','Rosso')[i],-1. if rotta['vela %d'%i][2] > 90. else 1.)
    b = Frame('Barche alla boa')
    for i,(x,d,turn,l) in enumerate(((7.4,-27.5,20.,1.1),(8.6,-32.,-14.,1.2),(7.7,-37.,10.,1.05),(9.9,-29.4,24.,1.3),(7.1,-3.4,-10.,1.05),(8.7,-.8,14.,1.15),(6.6,19.,12.,.95),(5.8,23.4,-8.,.9))):
        if i%3 == 1:
            barca_a_vela(b.child(x,d,cala(d)+.01,turn),l*1.2*float(misura(d)),'Blu',1.,False)
        elif i%3 == 2:
            motoscafo(b.child(x,d,cala(d)+.01,turn),l*float(misura(d)),'Celeste')
        else:
            gozzo(b.child(x,d,cala(d)+.01,turn),l*float(misura(d)),('Smalto','Rosso','Blu')[i%3],rng)
    g = Frame('Gabbiani')
    x, d = rotta['feluca'][:2]
    for u,v,z in ((x-1.6,d+.8,1.3),(x+.8,d+1.4,1.9),(x+1.7,d-.6,1.1),(x-.5,d+2.2,2.4),(4.9,-24.,1.1),(5.6,-25.,1.6),(9.6,8.4,1.4),(10.4,9.2,1.9),(11.6,-6.,1.5)):
        gabbiano(g.child(u,v,cala(v)+z+1.1,rng.uniform(0.,360.)),.4,rng.uniform(-.12,.12))


# --- The villas on the Corso and the town behind them ---------------------------------------------------

def fastigio(g, w, z, h, mat, cornice='Stucco'):
    """The raised middle of a parapet, curved in the taste of 1910, with a wreath."""
    line = [(-w*.5,z),(w*.5,z),(w*.5,z+.42*h),(w*.34,z+.5*h),(w*.24,z+.86*h),(0.,z+h),(-w*.24,z+.86*h),(-w*.34,z+.5*h),(-w*.5,z+.42*h)]
    g.prism(line,.0,.09,mat)
    for (a,b),(c,e) in zip(line[2:],line[3:]):
        g.tube((a,.04,b),(c,.04,e),.035,cornice,n=5)
    g.tube((0.,.0,z+.5*h),(0.,-.03,z+.5*h),.16*h,cornice,n=10)
    for s in (-1,1):
        urna(g.child(s*w*.5,.05,z+.42*h),.24,cornice)


def altana(f, x, d, z, w, rng, muri, tegola, h=.72):
    """A look-out room on the roof with arches on all sides under a tiled roof."""
    k = f.child(x,d,z)
    loop = rettangolo(w,w,0.,-w*.5)
    prisma(k,loop,-.1,h,muri)
    for i in range(4):
        g = k.child(0.,0.,0.,90.*i).child(0.,-w*.5)
        for s in (-1,1):
            arco(g.child(s*w*.23,0.,.14),.3*w,h*.36,.15*w,.03,'Stucco',vetri[(4,5,3,2)[i]],n=6)
        g.box(0.,-.012,.12,w,.04,.04,'Stucco')
    cornicione(k,loop,h,'Stucco',.12,.1)
    tetto(k,loop,h+.01,.5,mat=tegola,gronda=.09)
    segna([mondo(k,*p) for p in loop],k.origin.z+h+.3)


def loggia(g, u, z, w, n, h, mat='Stucco', fondo=.3):
    """A balcony on brackets under a row of arches on slender columns."""
    balcone(g,u,z,w,fondo,True,mat)
    passo = w/n
    for i in range(n):
        arco(g.child(u+w*((i+.5)/n-.5),-.012,z),passo*.8,h*.62,passo*.4,.035,mat,vetri[(4,3,5)[i%3]],n=8)
    for i in range(n+1):
        x = u+(w-.06)*(i/n-.5)
        g.tube((x,-.05,z),(x,-.05,z+.62*h),.022,mat,n=6)
        g.box(x,-.05,z+.64*h,.075,.075,.04,mat)


def villa(d, l, w, piani, muri, rng, *, tipo='balaustra', turn=-7., cima=(), persiana=None, base='Bugnato chiaro', name='Ville del Lungomare', **modo):
    """One of the houses on the Corso. d is where its near side stands. That side and the one towards the sea are both fronts."""
    k = float(misura(d+.5*l))
    y = d+.5*l
    x = float(corso(y))-1.08*k-.5*w
    f = Frame(name,x,d,terreno(x+.3*w,y)+.05,turn)
    loop = rettangolo(w,l)
    alto = palazzo(f,loop,piani,rng,muri,base=base,sopra=tipo,persiana=persiana,**modo)
    g, q = parete(f,loop[0],loop[1]), parete(f,loop[1],loop[2])
    if 'fastigio' in cima:
        fastigio(g[0],.42*w,alto+.02,.5,muri)
        fastigio(q[0],.36*l,alto+.02,.46,muri)
    if 'altana' in cima:
        altana(f,.5*w-.52,l-.6,alto+.03,.9,rng,muri,coppi[0])
    if 'loggia' in cima:
        z = quote(piani)[1]
        loggia(g[0],0.,z+.03,.4*w,3,piani[1][1]*.96)
    return f, alto


ville = ((-45.,3.1,3.3,(('bottega',.6),('nobile',.68),('piano',.54)),'Intonaco ocra',dict(tipo='balaustra',cima=('fastigio',),persiana='Persiana verde')),
         (-40.6,3.,3.,(('portico',.66),('nobile',.66)),'Intonaco bianco',dict(tipo='coppi',cima=('altana',),angoli=True)),
         (-33.6,3.2,3.2,(('bottega',.6),('nobile',.7),('piano',.56)),'Intonaco rosa',dict(tipo='balaustra',cima=('fastigio','loggia'))),
         (-29.8,2.8,3.,(('bottega',.58),('piano',.58),('semplice',.5)),'Intonaco paglia',dict(tipo='coppi',persiana='Persiana verde',angoli=True)),
         (-23.4,3.1,3.3,(('portico',.68),('nobile',.7),('attico',.4)),'Intonaco avorio',dict(tipo='balaustra',cima=('fastigio',),pilastri=(1,3))),
         (-19.6,3.,3.,(('bottega',.6),('nobile',.66),('semplice',.52)),'Intonaco salmone',dict(tipo='coppi',cima=('altana',),persiana='Persiana verde')))
ville_oltre = ((-1.1,3.1,3.1,(('bottega',.6),('nobile',.68),('piano',.56)),'Intonaco ocra',dict(tipo='balaustra',cima=('fastigio','loggia'),persiana='Persiana verde')),
               (3.3,2.8,3.,(('portico',.62),('nobile',.66)),'Intonaco bianco',dict(tipo='coppi',cima=('altana',),angoli=True)),
               (9.4,3.,2.9,(('bottega',.56),('nobile',.64),('piano',.52)),'Intonaco rosa',dict(tipo='balaustra',cima=('fastigio','loggia'))),
               (13.2,2.5,2.6,(('bottega',.5),('piano',.52),('semplice',.42)),'Intonaco paglia',dict(tipo='coppi',persiana='Persiana verde',passo=.5)),
               (17.2,2.4,2.5,(('portico',.5),('nobile',.54)),'Intonaco avorio',dict(tipo='balaustra',cima=('fastigio',),passo=.48)),
               (20.2,2.2,2.3,(('bottega',.42),('piano',.44)),'Intonaco salmone',dict(tipo='coppi',passo=.46)))


def villa_gotica(rng):
    """The villa in the manner of the Venetian Gothic, alone in its garden."""
    d, w, l = -6.2,3.1,3.3
    x = float(corso(d+1.6))-1.5-.5*w
    f = Frame('Villa veneziana',x,d,terreno(x,d+1.)+.05,-9.)
    loop = rettangolo(w,l)
    muri, m = 'Intonaco salmone', 'Marmo'
    prisma(f,loop,-.5,.7,'Bugnato chiaro')
    prisma(f,loop,.7,2.12,muri)
    segna([mondo(f,*p) for p in loop],f.origin.z+2.2)
    f.face([(*p,2.14) for p in anello(loop,-.1)],'Cotto chiaro')
    for a,b in zip(loop,loop[1:]+loop[:1]):
        g, larga = parete(f,a,b)
        cordone(f,[a,b],.12,2.04,2.18,m)
        n = round(larga/.21)
        for i in range(n):                                                            # swallow-tailed merlons
            u = larga*((i+.5)/n-.5)
            g.prism([(u-.055,2.18),(u+.055,2.18),(u+.055,2.4),(u,2.33),(u-.055,2.4)],-.03,.07,m)
        if di_fronte(mondo(f,*a),mondo(f,*b)) < .1:
            continue
        for z in (.7,1.42):
            g.box(0.,-.02,z,larga+.04,.08,.06,m)
        for s in (-1,1):
            for z in (.42,1.1,1.78):
                g.box(s*(larga*.5-.05),-.02,z,.1,.08,.6,m)
        for z,h,luci in ((.9,.3,(5,4,5,3)),(1.58,.24,(3,5,2,4))):
            # Four lights under crossed tracery in the middle, single windows beside them.
            for i in range(4):
                arco(g.child((i-1.5)*.24,0.,z),.2,h,.15,.028,m,vetri[luci[i]],8,acuto=True)
            for i in range(5):
                g.tube(((i-2.)*.24,-.035,z),((i-2.)*.24,-.035,z+h),.018,m,n=5)
            for i in range(3):
                g.tube(((i-1.)*.24,-.02,z+h+.13),((i-1.)*.24,-.045,z+h+.13),.05,m,n=8)
            for s in (-1,1):
                arco(g.child(s*larga*.36,0.,z),.22,h,.17,.035,m,vetri[luci[(s+1)//2]],8,acuto=True)
            g.box(0.,-.03,z-.03,larga*.92,.09,.035,m)
        balcone(g,0.,.86,1.1,.24,True,m)
        for u in (-.36,0.,.36):
            arco(g.child(u*larga,0.,.03),.3 if u else .42,.32,.2,.04,m,'Porta' if u == 0. else vetri[4],8,acuto=True)
    altana(f,.8,2.4,2.14,1.1,rng,muri,coppi[1],.8)
    # Its garden behind a railing.
    h = Frame('Cancelli delle ville')
    a, b, near, far = x-.5*w-.4, x+.5*w+.55, d-3.1, d+l+.4
    way = [(a,near),*[(a+(b-a)*i/6.,near) for i in range(1,7)],*[(b,near+(far-near)*i/9.) for i in range(1,10)]]
    cordone(h,[(p,q,terreno(p,q)) for p,q in way],.08,-.1,.13,'Stucco')
    for (p,q),(r,s) in zip(way,way[1:]):
        n = max(2,round(hypot(r-p,s-q)/.12))
        for i in range(n):
            u, v = p+(r-p)*i/n, q+(s-q)*i/n
            h.tube((u,v,terreno(u,v)+.13),(u,v,terreno(u,v)+.42),.009,'Ghisa',n=3)
        h.tube((p,q,terreno(p,q)+.38),(r,s,terreno(r,s)+.38),.01,'Ghisa',n=4)
        h.box(p,q,terreno(p,q)+.24,.1,.1,.52,'Stucco')
    g = Frame('Giardino della villa')
    loop = [(a,near),(b,near),(b,far),(a,far)]
    n = 6
    for i in range(n):
        for j in range(n):
            quad = [(a+(b-a)*u/n,near+(far-near)*v/n) for u,v in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            g.face([(p,q,terreno(p,q)+.03) for p,q in quad],'Prato')
    c = x+.1
    for i in range(6):
        quad = [(c-.2,near+3.1*i/6),(c+.2,near+3.1*i/6),(c+.2,near+3.1*(i+1)/6),(c-.2,near+3.1*(i+1)/6)]
        g.face([(p,q,terreno(p,q)+.045) for p,q in quad],'Ghiaia')
    for u,v,h_ in ((a+.5,near+.7,2.),(b-.45,near+.6,2.2)):
        palma(Frame('Tronchi delle palme',u,v,terreno(u,v)),h_,rng)
    for u,v,r,fiore in ((c-.42,near+.5,.16,0),(c+.42,near+.5,.16,0),(c-.42,near+1.3,.15,3),(c+.42,near+1.3,.15,3),(c-.42,near+2.1,.16,1),(c+.42,near+2.1,.16,1),(a+.4,near+2.2,.26,0),(b-.3,near+1.9,.24,None),(a+1.,near+1.5,.2,None)):
        cespuglio(Frame('Giardini',u,v,terreno(u,v)),r,rng,fiore)
    luce(h,'Luce della villa',(x+.4,d-1.2,terreno(x,d)+.5),16.,.3,'ffcf96')


riservati = [(-13.05,-9.3,-4.2,4.9),(-18.9,-14.7,-3.,5.4),(-19.,-11.6,12.6,22.),(-11.6,-3.,21.6,34.)]      # kept free for the square, the church, the castle and the cathedral, as (left, right, near, far)


def nell_entroterra(d, s):
    """x of a point s metres inland of the pavement of the Corso, at the scale of its depth."""
    k = float(misura(d))
    return float(corso(d))-(1.02+s)*k


def citta(rng):
    """The streets behind the seafront, a grid of low blocks laid out after the earthquake of 1908."""
    colonne = (3.95,6.55),(7.95,10.55),(10.72,13.3),(14.2,16.9),(17.05,19.7),(20.6,23.3),(23.45,26.2),(27.1,29.8)
    d, riga = -48.6, 0
    while d < 24.4:
        k = float(misura(d))
        l = 2.62*k
        for c,(s0,s1) in enumerate(colonne):
            y, w = d+.5*l, (s1-s0)*k
            x = nell_entroterra(y,.5*(s0+s1))
            if any(a-.5*w < x < b+.5*w and p-.5*l < y < q+.5*l for a,b,p,q in riservati) or not in_quadro(x+.5*w*(1 if x < 0. else -1),y,terreno(x,y)+1.,.4):
                continue
            vicino = d < 9. and x > -19.
            floors = rng.choice(((.58,.54),(.58,.54),(.6,.56,.5),(.6,.56,.5),(.62,.58,.54),(.56,)))
            kinds = [rng.choice(('bottega','portico','bottega'))]+[rng.choice(('piano','nobile','semplice') if vicino else ('semplice',)) for _ in floors[1:]]
            f = Frame('Isolati • %d'%(riga//4+1),x,d,terreno(x+.2*w,y)+.04,-5.+rng.uniform(-1.,1.)+(5.5 if d > 20. else 0.))
            flat = rng.random() < .52
            palazzo(f,rettangolo(w-.06,l-.05),[(t,h*k) for t,h in zip(kinds,floors)],rng,rng.choice(toni),base=rng.choice(('Bugnato','Bugnato chiaro','Travertino')),
                    sopra='parapetto' if flat else 'coppi',pavimento=rng.choice(('Cotto','Cotto chiaro','Graniglia','Calce','Guaina','Cotto')),persiana=rng.choice(('Persiana verde','Persiana verde','Persiana bruna','Persiana grigia')),
                    passo=(.62 if vicino else .7)*k,fine=vicino,gronda=(.16*k,.13*k),camini=1,pendenza=.4,tende=('Verde','Rosso','Blu','Arancio'),vivo=k > .7)
        riga += 1
        d += l+(1.*k if riga%2 == 0 else .0)
    # Trees in the streets and in the yards.
    for y in np.arange(-46.,24.,1.9).tolist():
        for s in (3.62,13.75,20.15):
            x = nell_entroterra(y,s)
            k = float(misura(y))
            if in_quadro(x,y,terreno(x,y),.2) and rng.random() < .62 and altezza(x,y) < terreno(x,y)+.2 and not any(a < x < b and p < y < q for a,b,p,q in riservati):
                albero(Frame('Tronchi',x,y,terreno(x,y),rng.uniform(0.,360.)),'Avenue foliage • vie','Magnolia',rng.uniform(1.5,2.1)*k,rng.uniform(.5,.66)*k,rng,4)


def corso_garibaldi(rng):
    """The main street of the town, straight and level, a few blocks from the sea."""
    f, g, a = Frame('Corso Garibaldi'), Frame('Lampioni'), Frame('Automobili')
    way = curva([(nell_entroterra(d,7.25),d) for d in np.arange(-50.,25.,1.).tolist()],.6,False)
    nastro(f,way,-.36,.36,.035,'Asfalto')
    for s in (-1,1):
        b, c = sorted((s*.36,s*.6))
        nastro(f,way,b,c,.075,'Marciapiede')
        orlo(f,way,s*.36,-.02,.075,'Cordolo')
        orlo(f,way,s*.6,-.06,.075,'Cordolo')
    folk = Frame('Passanti')
    for i,p in enumerate(way[2::4]):
        k = float(misura(p[1]))
        if not in_quadro(p[0],p[1],terreno(*p[:2]),0.):
            continue
        x, d = accanto(p,(.17 if i%2 else -.17)*k)
        if i%3 != 1:
            auto(a.child(x,d,terreno(x,d)+.04,degrees(p[2])+(0. if i%2 else 180.)),.74*k,rng.choice(vernici))
        x, d = accanto(p,(.5 if i%2 else -.5)*k)
        if i%2:
            lampione(g.child(x,d,terreno(x,d)+.07),1.3*k,1,i%4 == 1,8.)
        for u in (-.5,.5):
            for _ in range(rng.choice((0,1,2,2))):
                x, d = accanto(p,(u+rng.uniform(-.06,.06))*k)
                d += rng.uniform(-.8,.8)
                persona(folk.child(x,d,terreno(x,d)+.075,rng.choice((0.,180.))+rng.uniform(-25.,25.)),rng,.31*k)


def aiuola(f, x, d, w, l, rng):
    """A lawn in a stone kerb."""
    n = 4
    for i in range(n):
        for j in range(n):
            quad = [(x+w*(u/n-.5),d+l*(v/n-.5)) for u,v in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            f.face([(p,q,terreno(p,q)+.07) for p,q in quad],'Prato')
    ring = [(x-w*.5,d-l*.5),(x,d-l*.5),(x+w*.5,d-l*.5),(x+w*.5,d),(x+w*.5,d+l*.5),(x,d+l*.5),(x-w*.5,d+l*.5),(x-w*.5,d),(x-w*.5,d-l*.5)]
    cordone(f,[(p,q,terreno(p,q)) for p,q in ring],.09,-.05,.1,'Cordolo')


def lastre(f, x0, x1, d0, d1, n, m):
    """Paving in two tones laid over the slope."""
    for i in range(n):
        for j in range(m):
            quad = [(x0+(x1-x0)*u/n,d0+(d1-d0)*v/m) for u,v in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            f.face([(x,d,terreno(x,d)+.03) for x,d in quad],'Lastrico' if (i+j)%2 else 'Lastrico chiaro')


def piazza_italia(rng):
    """The square on the main street: palms and lawns round a monument, and the town hall with its arcade behind them."""
    f, folk = Frame('Piazza Italia'), Frame('Gente in piazza')
    a, b, p, q = riservati[0]
    lastre(f,a+.15,b-.15,p+.4,q-2.8,8,11)
    x, d = .5*(a+b), p+2.9
    m = f.child(x,d,terreno(x,d),-14.)
    for w,low,h,t in ((1.2,-.1,.2,'Travertino'),(.9,.1,.1,'Travertino'),(.5,.2,.6,'Marmo'),(.62,.8,.08,'Marmo')):
        m.box(0.,0.,low+.5*h,w,w,h,t)
    statua(m.child(0.,0.,.87),.84,'Marmo',1)
    for u,v,w,l in ((-1.,-1.55,1.25,1.),(1.,-1.55,1.25,1.),(-1.05,1.2,1.15,.9),(1.05,1.2,1.15,.9)):
        aiuola(f,x+u,d+v,w,l,rng)
        palma(Frame('Tronchi delle palme',x+u,d+v,terreno(x+u,d+v)+.05),rng.uniform(1.9,2.4),rng)
        for s in (-1,1):
            cespuglio(Frame('Giardini',x+u+s*.38*w,d+v-.3*l,terreno(x+u,d+v)+.05),.15,rng,rng.choice((0,1,2)))
    for u,v in ((-.35,-1.9),(.4,-.95),(-1.3,.1),(1.35,.05)):
        panchina(f.child(x+u,d+v,terreno(x+u,d+v)+.03,rng.uniform(-20.,20.)),.5)
    y = q-2.6
    g = Frame('Palazzo comunale',x-.05,y,terreno(x+.8,y+1.)+.05,-6.)
    loop = rettangolo(3.4,2.5)
    alto = palazzo(g,loop,[('portico',.7),('nobile',.74),('piano',.56)],rng,'Intonaco avorio',sopra='balaustra',pilastri=(1,3),assi={0:5},statue=1.1,base='Bugnato chiaro')
    fastigio(parete(g,loop[0],loop[1])[0],1.3,alto+.02,.6,'Intonaco avorio')
    asta(g,0.,.5,alto+.3,1.1,.42)
    for u in (-1.1,1.1):
        luce(g,'Luce del municipio',(u,-.9,.5),11.,.3,'ffc98c')
    for _ in range(14):
        u, v = x+rng.uniform(-1.6,1.6), d+rng.uniform(-2.2,1.6)
        if hypot(u-x,v-d) > .8:
            persona(folk.child(u,v,terreno(u,v)+.035,rng.uniform(0.,360.)),rng)


def chiesa(rng):
    """A small church on the main street with a bell tower and a low dome."""
    a, b, p, q = riservati[1]
    f, folk = Frame('Piazza della chiesa'), Frame('Gente in piazza')
    lastre(f,a+.3,b-.1,p+.3,q-3.2,7,8)
    x, d = .5*(a+b)-.1, q-3.4
    g = Frame('Chiesa sul corso',x,d,terreno(x+.8,d+1.)+.12,-6.)
    w, l, m = .92, 3., 'Intonaco panna'
    g.box(0.,-.3,-.13,2.6,.9,.3,'Travertino')
    g.box(0.,-.62,-.2,2.9,.5,.3,'Travertino chiaro')
    loop = rettangolo(2*w,l)
    prisma(g,loop,-.5,1.5,m)
    tetto(g,loop,1.5,.42,{0,2},coppi[0],.08)
    g.prism([(-w-.1,-.02),(w+.1,-.02),(w+.1,1.56),(.52,1.72),(0.,2.02),(-.52,1.72),(-w-.1,1.56)],-.1,.14,'Stucco')
    e = g.child(0.,-.1)
    for i,(r,s) in enumerate(((.56,.6),(.44,.58))):
        arco(e.child(0.,-.03+.02*i),r,s,.5*r,.05,('Marmo','Travertino')[i],None,10)
    arco(e,.34,.56,.17,.02,'Marmo','Porta',10)
    rosone(e,1.28,.2)
    for s in (-1,1):
        arco(e.child(s*.66,0.,.4),.18,.36,.09,.03,'Marmo',vetri[4],6)
        e.box(s*.95,-.02,.78,.14,.08,1.56,'Marmo')
    h = g.child(w,1.6,0.,90.)
    for i in range(3):
        arco(h.child(-1.1+.95*i,0.,.62),.2,.4,.1,.03,'Marmo',vetri[(3,5,4)[i]],6)
    c = g.child(0.,l-.8,1.5)
    tornio(c,[(-.2,.62),(.5,.62),(.52,.7),(.58,.7)],m,8)
    tornio(c,[(.58,.62),(.8,.54),(.98,.38),(1.08,.18),(1.1,.09),(1.24,.09),(1.32,.02)],'Zinco',16)
    for i in range(8):
        arco(c.child(.575*cos(pi*i/4),.575*sin(pi*i/4),.08,45.*i+90.),.16,.22,.08,.02,'Marmo',vetri[(4,3,5,2)[i%4]],6)
    t = g.child(-w-.5,.55)                                                             # the bell tower
    prisma(t,rettangolo(.74,.74,0.,-.37),-.5,2.7,m)
    for z in (.9,1.8,2.7):
        cornicione(t,rettangolo(.74,.74,0.,-.37),z,'Stucco',.1,.07)
    for i in range(4):
        k = t.child(0.,0.,0.,90.*i).child(0.,-.37)
        for s in (-1,1):
            arco(k.child(s*.15,0.,2.02),.2,.32,.1,.028,'Marmo','Ombra',6)
        arco(k.child(0.,0.,1.2),.18,.28,.09,.025,'Marmo',vetri[2],6)
    tetto(t,rettangolo(.74,.74,0.,-.37),2.72,1.1,mat=coppi[1],gronda=.07)
    segna([mondo(g,*r) for r in rettangolo(3.2,l,-.3)],g.origin.z+1.9)
    luce(g,'Luce della chiesa',(.2,-1.4,.3),14.,.3,'ffcf96',(0.,0.,1.2))
    for u,v in ((a+.6,p+1.),(b-.6,p+.9),(a+.5,q-3.6),(b-.5,q-3.7)):
        albero(Frame('Tronchi',u,v,terreno(u,v)),'Avenue foliage • piazza','Magnolia',rng.uniform(1.5,1.9),rng.uniform(.55,.68),rng,5)
    for _ in range(9):
        u, v = rng.uniform(a+.5,b-.5), rng.uniform(p+.6,q-4.2)
        persona(folk.child(u,v,terreno(u,v)+.035,rng.uniform(0.,360.)),rng)


# --- The cathedral and the castle ----------------------------------------------------------------------

duomo_at = -8.1,28.6,.95,40.             # middle of the front, height of its terrace above the seafront, turn


def torretta(f, x, d, z, h, r):
    """An octagonal turret, open like lace at the top, with a pierced spire."""
    n, m = 8, 'Duomo'
    g = f.child(x,d,z)
    tornio(g,[(-.05,1.16*r),(.05,1.16*r),(.08,r),(.56*h,r),(.57*h,1.18*r),(.6*h,1.18*r)],m,n)
    for t in (.2,.38):
        tornio(g,[(t*h,1.08*r),(t*h+.03,1.08*r)],m,n)
    for i in range(n):
        a, b = pi/n+2*pi*i/n, 3*pi/n+2*pi*i/n
        u, v, p, q = cos(a), sin(a), cos(b), sin(b)
        g.tube((.96*r*u,.96*r*v,.6*h),(.96*r*u,.96*r*v,.79*h),.028,m,n=5)                   # the open lantern
        g.tube((.96*r*u,.96*r*v,.785*h),(.5*r*(u+p)*.96,.5*r*(v+q)*.96,.82*h),.02,m,n=4)
        g.tube((.96*r*p,.96*r*q,.785*h),(.5*r*(u+p)*.96,.5*r*(v+q)*.96,.82*h),.02,m,n=4)
        g.tube((1.02*r*u,1.02*r*v,.85*h),(.03,0.,.995*h),.018,m,n=4)                       # ribs of the spire
        for t in (.25,.5,.72):
            k = 1.02*r*(1.-t)
            g.tube((k*u,k*v,(.85+.145*t)*h),(k*p,k*q,(.85+.145*t)*h),.012,m,n=3)
        s = degrees(.5*(a+b))+90.
        e = g.child(cos(pi/n)*r*cos(.5*(a+b)),cos(pi/n)*r*sin(.5*(a+b)),0.,s)
        for t in (.09,.25,.43):                                                       # blind lights on the shaft
            arco(e.child(0.,0.,t*h),.42*r,.09*h,.24*r,.016,m,'Ombra',n=6,acuto=True)
    tornio(g,[(.825*h,1.2*r),(.855*h,1.2*r)],m,n)
    g.lump(0.,0.,1.01*h,.03,.03,.045,m,n=6)


def rosone(g, z, r):
    """A rose window of twelve petals."""
    g.tube((0.,-.02,z),(0.,-.035,z),r,'Rosone',n=24)
    for i in range(24):
        a, b = 2*pi*i/24, 2*pi*(i+1)/24
        for q,w in ((1.02*r,.035),(.36*r,.018)):
            g.tube((q*cos(a),-.05,z+q*sin(a)),(q*cos(b),-.05,z+q*sin(b)),w,'Marmo',n=5)
    for i in range(12):
        a = 2*pi*i/12
        g.tube((.36*r*cos(a),-.045,z+.36*r*sin(a)),(.94*r*cos(a),-.045,z+.94*r*sin(a)),.012,'Marmo',n=4)
        g.tube((.8*r*cos(a+pi/12),-.04,z+.8*r*sin(a+pi/12)),(.8*r*cos(a+pi/12),-.055,z+.8*r*sin(a+pi/12)),.1*r,'Marmo',n=8)


def duomo(rng):
    """The white cathedral on its terrace: a rose window over three portals between four turrets of stone lace, and wide stairs with the two saints."""
    x, d, up, turn = duomo_at
    z = cala(d)-mare+up
    f = Frame('Duomo',x,d,z,turn)
    m, w, a, l = 'Duomo', .74, 1.52, 5.4                                                   # half widths of nave and front, length
    f.box(0.,.5*l-.35,-.4,2*a+.5,l+1.1,.8,'Travertino')
    n = 7
    for i in range(n):                                                                # the stairs
        f.box(0.,-1.05-.15*i,-.045-.085*i-.35,3.5+.1*i,.3,.7,'Marmo' if i%2 else 'Travertino chiaro')
    for s in (-1,1):
        g = f.child(s*2.02,-1.3)
        g.box(0.,0.,-.15,.46,.9,1.,'Travertino')
        g.box(0.,-.2,.42,.3,.3,.2,'Marmo')
        statua(g.child(0.,-.2,.52),.62,'Marmo',(s+1)//2)
    # Nave and aisles behind the front.
    prisma(f,[(-a+.1,.15),(a-.1,.15),(a-.1,l),(-a+.1,l)],-.1,1.12,'Duomo in ombra')
    prisma(f,[(-w,.15),(w,.15),(w,l),(-w,l)],1.1,1.86,'Duomo in ombra')
    for s in (-1,1):
        q = [(s*(a-.04),.2,1.1),(s*(a-.04),l+.05,1.1),(s*(w-.02),l+.05,1.36),(s*(w-.02),.2,1.36)]
        f.face(q[::s],coppi[2])
        q = [(s*(w+.07),.2,1.84),(s*(w+.07),l+.05,1.84),(0.,l+.05,2.2),(0.,.2,2.2)]
        f.face(q[::s],coppi[2])
        for r,z0,h,t in ((a-.1,.3,.42,8),(w,1.38,.24,8)):
            g = f.child(s*r,0.,0.,90.*s)
            for i in range(t):
                u = s*(.55+(l-.8)*i/(t-1))
                arco(g.child(u,0.,z0),.17,h,.085,.025,m,vetri[(3,2,4)[i%3]],6)
                g.box(u+s*.31,-.04,z0+.2,.07,.08,h+.55,m)
    f.face([(w+.07,l+.05,1.84),(-w-.07,l+.05,1.84),(0.,l+.05,2.2)],m)
    tornio(f.child(0.,l),[(-.1,.68),(1.5,.68),(1.52,.74),(1.86,.05)],'Duomo in ombra',14)
    # The front: a tall gabled middle between lower wings.
    f.prism([(-w,-.02),(w,-.02),(w,2.02),(0.,2.44),(-w,2.02)],-.06,.3,m)
    for s in (-1,1):
        f.prism([(s*w,-.02),(s*a,-.02),(s*a,1.22),(s*w,1.5)][::s],-.03,.24,m)
        f.tube((s*(w+.02),.05,2.0),(0.,.05,2.47),.045,'Marmo',n=5)
        f.tube((s*a,.06,1.23),(s*w,.06,1.52),.04,'Marmo',n=5)
        g = f.child(s*.5*(w+a),-.03)
        for i,(p,q) in enumerate(((.46,.44),(.36,.42))):
            arco(g.child(0.,-.02-.02*(1-i)),p,q,.62*p,.045,('Marmo','Travertino')[i],None,8,acuto=True)
        arco(g,.3,.4,.18,.02,m,'Porta',8,acuto=True)
        for t in (-1,0,1):
            arco(g.child(t*.17,0.,.86),.1,.17,.07,.016,'Marmo','Ombra',6,acuto=True)
        for i in range(5):
            g.box((i-2.)*.15,-.02,1.13+.02*0.,.05,.05,.07,'Marmo')
    g = f.child(0.,-.06)
    for i,(p,q) in enumerate(((.78,.62),(.64,.6),(.5,.58))):
        arco(g.child(0.,-.05+.02*i),p,q,.6*p,.055,('Marmo','Travertino','Marmo')[i],None,10,acuto=True)
    arco(g,.42,.56,.25,.02,m,'Porta',10,acuto=True)
    g.prism([(-.46,.98),(.46,.98),(0.,1.34)],-.04,.05,m)
    for s in (-1,1):
        g.tube((s*.48,-.045,.98),(0.,-.045,1.37),.022,'Marmo',n=4)
    for z0 in (1.38,1.98):
        g.box(0.,-.015,z0,2*w-.1,.05,.035,'Marmo')
    rosone(g,1.68,.27)
    for i in range(7):                                                                # a gallery under the gable
        arco(g.child((i-3.)*.17,0.,2.02),.1,.1+.035*(3-abs(i-3)),.05,.014,'Marmo','Ombra',5)
    for s in (-1,1):
        torretta(f,s*(w+.05),-.0,-.03,2.95,.15)
        torretta(f,s*(a+.05),.02,-.03,2.2,.14)
    f.box(0.,.04,2.6,.03,.03,.28,'Marmo')
    f.box(0.,.04,2.64,.13,.03,.03,'Marmo')
    segna([mondo(f,*p) for p in ((-a,0.),(a,0.),(a,l),(-a,l))],z+1.5)
    luce(f,'Luce del Duomo',(-1.3,-2.3,.25),30.,.3,'ffd9a8',(-.3,0.,1.3))
    luce(f,'Luce del Duomo',(1.3,-2.3,.25),30.,.3,'ffd9a8',(.3,0.,1.5))
    # The square in front of the stairs.
    g = Frame('Piazza Duomo')
    n = 6
    for i in range(n):
        for j in range(n):
            quad = [mondo(f,-2.6+5.2*u/n,-4.6+2.75*v/n) for u,v in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            g.face([(p,q,terreno(p,q)+.035) for p,q in quad],'Lastrico' if (i+j)%2 else 'Lastrico chiaro')
    folk = Frame('Gente al Duomo')
    for _ in range(14):
        u, v = rng.uniform(-2.2,2.2), rng.uniform(-4.2,-2.2)
        p, q = mondo(f,u,v)
        persona(folk.child(p,q,terreno(p,q)+.04,rng.uniform(0.,360.)),rng,.24)


def merli(f, r, z, n, w, h, mat, spesso=.12):
    """Battlements round a tower."""
    for i in range(n):
        a = 360.*i/n
        e = f.child((r-.5*spesso)*cos(radians(a)),(r-.5*spesso)*sin(radians(a)),z,a+90.)
        e.box(0.,0.,.5*h,w,spesso,h,mat)


def castello(rng):
    """What is left of the Aragonese castle: a low yard and, on its far south edge, two round towers with battlements and the wall between them."""
    x, d = -15.3,15.7
    z = terreno(x,d)+.1
    corte = Frame('Castello aragonese',x,d,z,20.)
    f = corte.child(0.,2.8)
    m, n = 'Pietra dorata', 22
    def torre(u, v, r, h):
        g = f.child(u,v)
        tornio(g,[(-1.,1.24*r),(.3*h,1.06*r),(.34*h,1.09*r),(.38*h,1.04*r),(.8*h,1.02*r),(.86*h,1.14*r),(h,1.14*r)],m,n)
        for i in range(n):                                                            # brackets under the parapet
            a = 2*pi*i/n
            g.child(1.06*r*cos(a),1.06*r*sin(a),.79*h,degrees(a)+90.).prism([(-.035,-.12),(.035,-.12),(.05,.1),(-.05,.1)],-.1*r,.14,'Pietra dorata scura')
        merli(g,1.14*r,h,16,.2,.2,m)
        tornio(g,[(h+.005,.98*r)],'Cotto chiaro',n)
        for t,q in ((.55,-100.),(.55,-60.),(.2,-80.),(.62,-20.),(.6,-140.)):
            e = g.child(1.045*r*cos(radians(q)),1.045*r*sin(radians(q)),t*h,q+90.)
            e.box(0.,-.01,.09,.16,.06,.24,'Travertino')
            pannello(e,0.,-.045,.09,.09,.17,'Ombra')
    torre(-1.75,0.,.95,2.25)
    torre(1.75,.1,.95,2.1)
    prisma(f,[(-1.,.1),(1.,.1),(1.,1.),(-1.,1.)],-1.,1.62,m)
    for i in range(6):
        f.box((i-2.5)*.33,.18,1.72,.19,.12,.2,m)
    f.box(0.,.08,1.4,2.,.08,.05,'Travertino')
    arco(f.child(0.,.1,-.02),.44,.5,.22,.07,'Travertino','Porta',n=10)
    for s in (-1,1):
        arco(f.child(s*.58,.1,.85),.16,.24,.08,.03,'Travertino','Ombra',n=6)
    prisma(corte,[(-2.1,0.),(2.1,0.),(2.1,3.),(-2.1,3.)],-1.,.5,m)
    for i in range(10):
        corte.box((i-4.5)*.44,.07,.58,.22,.12,.2,m)
    for a,b,tone in ((-1.95,-.3,'Prato'),(-.3,.3,'Ghiaia'),(.3,1.95,'Prato')):
        corte.face([(a,.16,.52),(b,.16,.52),(b,2.7,.52),(a,2.7,.52)],tone)
    arco(corte.child(0.,0.,-.06),.36,.26,.18,.05,'Travertino','Porta',n=8)
    segna([mondo(f,*p) for p in ((-2.9,-1.2),(2.9,-1.2),(2.9,1.2),(-2.9,1.2))],z+1.6)
    asta(f,-1.75,0.,2.25,1.15,.46)
    for s in (-1,1):
        luce(f,'Luce del castello',(s*1.1,-1.9,.62),14.,.3,'ffd09a',(s*1.6,0.,1.4))
    g = Frame('Giardino del castello')
    for i in range(7):
        for j in range(4):
            quad = [mondo(corte,-3.+6.*u/7,-2.7+2.68*v/4) for u,v in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            g.face([(p,q,terreno(p,q)+.03) for p,q in quad],'Ghiaia' if j in (1,) or i == 3 else 'Prato')
    for u,v,h in ((-2.8,.3,1.9),(2.8,.5,1.8),(-2.9,-1.7,1.6),(-3.6,2.4,2.1),(3.4,3.2,2.)):
        p, q = mondo(corte,u,v)
        pino(Frame('Tronchi dei pini',p,q,terreno(p,q),rng.uniform(0.,360.)),h,rng)
    for u,v in ((-1.1,-1.9),(1.,-1.5),(-.4,-.9),(.5,-2.4)):
        p, q = mondo(corte,u,v)
        persona(g.child(p,q,terreno(p,q)+.035,rng.uniform(0.,360.)),rng,.27)


# --- Farther along the coast ---------------------------------------------------------------------------

def borghi():
    """The town goes on along the shore and up the slopes until the houses are only specks."""
    def sulla_terra(x, d, s=.9):
        return x < float(corso(d))-s*float(misura(d))
    t = bd.City('Reggio',1908,near=24.,far=52.,top=.452,level=.4,turn=.12,shrink=.6,cell=(3.5,2.9),storey=.35,pitch=.25,street=.36,haze=(.03,.14),start=24.9)
    t.ground = lambda x,d: terreno(x,d)+.02
    a, b, p, q = riservati[3]
    t.reserve(.5*(a+b),.5*(p+q),b-a,q-p)
    a, b, p, q = riservati[2]
    t.reserve(.5*(a+b),.5*(p+q),b-a,q-p)
    t.fill(lambda x,d: 'copse' if x < float(corso(d))-24.*float(misura(d))-2. and sin(x)+cos(.7*d) > .2 else 'villas' if x < float(corso(d))-15.*float(misura(d)) else 'old',
           walls=('f3e6c6','ecd3a0','e6b79a','f6f0e2','e2c08c','dcd8ca'),roofs=('bf7350','a9643f','c98a64','b9a48c','cbb9a2'),roof=('hip','flat','hip'),old=('hip','flat','gabled'),rise=.2,floors=(2,2,3),
           where=lambda x,d: sulla_terra(x,d) and d < 52.5,fit=True,parks=0.,squares=0.,lamps=5,lit=.42,leafy=.38,cypress=.08,pines=.2,trees=('4b6a3c','5f7f43','6f8e4e','42603a'),paving='c9bca6',drape=True)
    t.stats()
    u = bd.City('Costa di ponente',1783,near=52.,far=77.,top=.437,level=.3,turn=.2,shrink=.6,cell=(2.8,2.2),storey=.2,pitch=.15,street=.2,haze=(.14,.3),start=53.)
    u.ground = lambda x,d: terreno(x,d)+.02
    u.fill(lambda x,d: 'copse' if sin(.6*x)+cos(.33*d) > .55 or x < float(corso(d))-9. and sin(1.7*x+d) > -.3 else 'villas' if x < float(corso(d))-3. else 'old',
           walls=('f4e8cc','ecd6a8','e8c0a4','f6f0e4'),roofs=('bf7350','b06a48','cbb9a2'),roof=('hip','flat'),old=('hip','flat'),rise=.2,floors=(2,2,3),
           where=lambda x,d: sulla_terra(x,d,.7) and x > float(corso(d))-22.,fit=True,parks=0.,squares=0.,lamps=0,lit=.4,leafy=.3,cypress=.06,pines=.15,trees=('5a7548','6b8750','7b9458'),paving='bfb39a',lawn='8fa062',crops=('8f9e5c','a3a866','7f9455'),drape=True)
    u.stats()


def tronca(name, via):
    """Let a painted range end at its cape instead of running on along the horizon. via tells which u to drop."""
    import bmesh
    for ob in [o for o in sc.objects if o.name.startswith('Valley • '+name)]:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        def u(v):
            p = ob.matrix_basis @ v.co
            return lens.see(C*p.x-S*p.y,S*p.x+C*p.y,p.z)[0]
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if via(u(v))],context='VERTS')
        bm.to_mesh(ob.data)
        bm.free()


def pigmenti(name, found):
    """Vertices of a painted range as (u, height over the horizon), with their colours."""
    p = found.points.reshape(-1,3)
    a, b = p[:,1]-lens.d, p[:,2]-lens.z
    k = focus/(a*lens.c-b*lens.s)
    paint = [o for o in sc.objects if o.name.startswith('Valley • '+name)][0].data.attributes['Tint'].data
    rgba = np.empty(4*len(p),np.float32)
    paint.foreach_get('color',rgba)
    return p[:,0]*k, (a*lens.s+b*lens.c)*k-(.5-orizzonte)*lens.rise, paint, rgba.reshape(-1,4)


cima = 1.6                                                                                   # where the summit of Etna stands in the frame


def etna():
    """Etna across the strait: one broad massif with snow round its craters, the old collapse on its left flank and a thin plume."""
    crest = [(-31.,-.4),(-13.,-.1),(-11.,.08),(-9.,.3),(-7.4,.56),(-6.,.84),(-4.8,1.14),(-3.8,1.42),(-2.9,1.68),(-2.2,1.9),(-1.6,2.04),(-1.1,2.05),(-.7,2.),(-.3,2.1),(.1,2.36),(.5,2.62),(.8,2.78),(1.,2.76),(1.25,2.84),(1.5,2.96),(1.75,2.9),(2.05,2.96),(2.3,2.84),(2.7,2.6),(3.2,2.38),(3.7,2.24),(4.2,2.02),(4.9,1.62),(5.7,1.2),(6.6,.88),(7.8,.62),(9.4,.4),(11.4,.22),(14.,.04),(16.,-.1),(31.,-.4)]
    cone = bd.mountains('Etna',crest,186.,orizzonte,haze=.44,sky=.05,rugged=.4,spread=7.5,rock=('6a6068','4c4650'),cover=('55705a','74876a'),treeline=.42,mist=.3,seed=7,skirt=0.,detail=.8)
    u, y, paint, rgba = pigmenti('Etna',cone)
    x, h = u-cima, 3.-y
    grain = bd._fractal(2.1*u,3.1*y,83,4)
    ribs = bd._fractal(4.6*np.arctan2(.55*x,h+.25),.5*y,29,4)
    line = 1.62+.62*ribs+.22*grain+.03*np.abs(x)
    snow = ease((y-line+.1)/.24)*(1.-.8*ease((ribs+.3*grain-.16)/.2)*ease((h-.3)/.7))
    ash = ease((y-1.1+.3*grain)/.4)
    for tone,share in (('57505a',.8*ash),('fbf9fb',snow)):
        rgba[:,:3] = rgba[:,:3]*(1.-share[:,None])+np.array(color(tone)[:3])*share[:,None]
    paint.foreach_set('color',rgba.astype(np.float32).ravel())
    p, d, z = cone.crest(cima-.1)
    fumo = bd.plume('Etna',p,d-.5,z-.05,.9/lens.scale(d),mouth=.12/lens.scale(d),lean=-3.4,wide=.42,haze=.2,seed=4,paint=True)
    t, w = np.meshgrid(np.linspace(0.,1.,121),np.linspace(-1.,1.,37),indexing='ij')                 # thinner than steam from a stack, without its puffs
    share = .85*(1.-np.abs(w)**1.7)**1.2*ease(t/.05)*(1.-t)**.7*np.clip(.85+.35*bd._fractal(3.2*t,.9*w,12,3),0.,1.)
    fumo.data.attributes['Cover'].data.foreach_set('value',share.astype(np.float32).ravel())
    fumo.data.attributes['Sunlight'].data.foreach_set('color',np.tile(np.array((.78,.78,.72,1.),np.float32),share.size))


def orizzonti():
    """The last spurs of the Aspromonte on the left, then open water, Etna and the coast of Sicily."""
    bd.hills('Aspromonte lontano',[(-31.,3.),(-27.,2.8),(-23.5,2.75),(-20.,2.3),(-17.4,2.4),(-15.,1.95),(-13.,1.75),(-11.2,1.3),(-9.8,.95),(-8.6,.5),(-7.6,.12),(-6.9,-.2),(31.,-.4)],150.,orizzonte,haze=.44,woods=('55715a','7c8f62'),canopy=.04,seed=31,detail=.8,rugged=.42,skirt=2.)
    tronca('Aspromonte lontano',lambda u: u > -6.8)
    bd.hills('Colline a sud',[(-31.,2.1),(-27.,1.7),(-24.,1.9),(-21.,1.45),(-18.6,1.5),(-16.6,1.02),(-14.4,1.1),(-12.4,.62),(-10.6,.42),(-9.2,.16),(-8.2,-.2),(31.,-.4)],122.,orizzonte,haze=.26,woods=('4d6a42','8c9a58'),canopy=.08,seed=17,rugged=.4,lights=(46,-24.,-10.),skirt=2.)
    tronca('Colline a sud',lambda u: u > -8.1)
    etna()
    zero = lambda u: 0.
    bd.hills('Monti di Taormina',[(-31.,-.4),(-3.4,-.2),(-2.,.06),(-.6,.22),(1.,.4),(2.6,.52),(4.2,.74),(5.4,.62),(6.6,.72),(8.2,1.06),(9.8,1.4),(11.4,1.22),(13.,1.66),(14.8,1.46),(16.6,1.9),(18.6,1.7),(20.6,2.2),(23.,2.),(26.,2.3),(31.,2.1)],168.,orizzonte,haze=.56,woods=('5d7568','7f8f74'),canopy=.02,seed=52,rugged=.5,soft=False,detail=.8,skirt=zero)
    tronca('Monti di Taormina',lambda u: u < -2.6)
    bd.hills('Peloritani',[(-31.,-.4),(3.2,-.2),(4.6,.1),(6.,.26),(7.2,.36),(8.6,.62),(9.6,.54),(11.,.98),(12.2,.82),(13.8,1.3),(15.2,1.04),(16.8,1.34),(18.4,1.66),(19.8,1.36),(21.6,1.72),(23.6,1.52),(26.,1.84),(31.,1.6)],146.,orizzonte,haze=.4,woods=('526f58','7d8f63'),canopy=.04,seed=23,rugged=.62,soft=False,skirt=zero)
    tronca('Peloritani',lambda u: u < 4.2)
    bd.hills('Riviera di Messina',[(-31.,-.4),(6.4,-.2),(8.,.1),(9.6,.22),(11.4,.4),(12.8,.32),(14.4,.52),(16.4,.44),(18.2,.66),(20.4,.6),(22.6,.84),(25.,.72),(31.,.9)],126.,orizzonte,haze=.27,woods=('4f6d4a','8a9a60'),canopy=.05,seed=71,rugged=.4,lights=(70,9.,24.),skirt=zero)
    tronca('Riviera di Messina',lambda u: u < 7.6)
    oltre_il_mare()


# --- Life on the seafront ---------------------------------------------------------------------------------

vernici = 'Smalto','Smalto','Smalto','Zinco','Rosso','Blu','Blu notte','Grigio ponte','Giallo','Celeste'
panni = 'Rosso','Blu','Celeste','Verde','Giallo','Arancio','Rosa','Turchese','Lavanda'


def arredo(rng):
    """Lamps, benches and flower tubs along both walks."""
    f, b = Frame('Lampioni'), Frame('Panchine')
    n = 0
    for d in np.arange(-47.6,45.,4.15).tolist():
        if nell_arena(d,.6):
            continue
        k = float(misura(d))
        lampione(f.child(float(muro(d))-.3*k,d,cala(d)-mare+.03,82.),1.42*k,2,n%2 == 0 or d < 16.,7.)
        n += 1
    for i,d in enumerate(np.arange(-45.2,44.,4.9).tolist()):
        k = float(misura(d))
        x = float(corso(d))+1.3*k
        if min(abs(d-c) for c in sentieri) > .6:
            lampione(f.child(x,d,terreno(x,d)+.05,0.),1.3*k,1,i%2 == 0,8.)
        x = float(corso(d))-.95*k
        lampione(f.child(x,d+2.3,terreno(x,d+2.3)+.05,0.),1.5*k,1,i%3 == 0,9.)
    for i,d in enumerate(np.arange(-46.,40.,2.9).tolist()):
        k = float(misura(d))
        l, r = float(interno(d)), float(muro(d))
        panchina(ridotto(b.child(l+.26*k,d,cala(d)-mare+.03,90.),k),.6)
        if i%2 and not nell_arena(d,1.):
            panchina(ridotto(b.child(r-.42*k,d+.9,cala(d)-mare+.03,-90.),k),.6)


def passeggio(rng):
    """People on the walks, cyclists, and the few cars on the Corso."""
    f, w, a = Frame('Passanti'), Frame('Ciclisti'), Frame('Automobili')
    d = -47.
    while d < 42.:
        k = float(misura(d))
        l, r = float(interno(d)), float(muro(d))
        for _ in range(rng.choice((1,2,2,3))):
            x = l+(r-l)*rng.uniform(.24,.84)
            turn = rng.choice((0.,180.))+rng.uniform(-30.,30.)
            for i in range(rng.choice((1,1,2,2,3))):
                u, v = x+.17*k*i, d+rng.uniform(-.08,.08)
                persona(f.child(u,v,cala(v)-mare+.035,turn+rng.uniform(-12.,12.)),rng,.33*k)
            d += rng.uniform(.1,.5)
        if rng.random() < .8:
            x = float(corso(d))+rng.uniform(.75,1.15)*k
            for i in range(rng.choice((1,2,2))):
                persona(f.child(x+.17*k*i,d,terreno(x,d)+.055,rng.choice((0.,180.))+rng.uniform(-25.,25.)),rng,.33*k)
        if rng.random() < .5:
            x = float(corso(d))-.84*k
            persona(f.child(x,d,terreno(x,d)+.065,rng.choice((0.,180.))+rng.uniform(-25.,25.)),rng,.33*k)
        d += rng.uniform(.5,1.4)
    for d,way in ((-43.,1),(-36.6,-1),(-24.8,1),(-15.4,-1),(-4.6,1),(17.,-1),(24.,1)):
        k = float(misura(d))
        x = float(interno(d))+(float(muro(d))-float(interno(d)))*(.52 if way > 0 else .7)
        ciclista(w.child(x,d,cala(d)-mare+.035,85.+(0. if way > 0 else 180.)),.42*k,rng.choice(panni))
    for i,(d,lane) in enumerate(((-45.,.3),(-39.2,-.28),(-35.6,.3),(-30.4,-.28),(-21.6,.3),(-17.6,-.28),(-10.4,.3),(-3.6,-.28),(3.6,.3),(7.,-.28),(12.2,.3),(18.4,-.28),(26.,.3),(33.,-.28))):
        k = float(misura(d))
        x = float(corso(d))+lane*k
        way = degrees(atan2(1.,float(corso(d+.5))-float(corso(d-.5))))
        auto(a.child(x,d,terreno(x,d)+.03,way+(0. if lane > 0 else 180.)),.82*k,rng.choice(vernici),i%6 == 4)


# --------------------------------------------------------------------------------------------------------------

group('09  •  Orizzonte')
orizzonti()
group('10  •  Stretto di Messina')
mari()
suolo()
sabbia()
in_mare(Random(11))
group('11  •  Lungomare')
passeggiata()
giardini(Random(12))
strada()
opera(Random(13))
chiosco(Random(14))
statue(Random(15))
alberi(Random(16))
arredo(Random(17))
passeggio(Random(18))
group('12  •  Arena dello Stretto')
arena(Random(21))
monumento()
group('13  •  Spiaggia')
spiaggia_viva(Random(22))
group('14  •  Città')
for d,l,w,piani,tono,modo in ville:
    villa(d,l,w,piani,tono,Random(round(100.+d)),**modo)
villa_gotica(Random(32))
for d,l,w,piani,tono,modo in ville_oltre:
    villa(d,l,w,piani,tono,Random(round(200.+d)),**modo)
piazza_italia(Random(34))
chiesa(Random(37))
citta(Random(33))
corso_garibaldi(Random(38))
castello(Random(35))
duomo(Random(36))
borghi()
haze(['Marmo','Travertino','Travertino chiaro','Pietra','Lastrico','Lastrico chiaro','Lastrico rosa','Cordolo','Asfalto','Marciapiede','Muro del lungomare','Siepe','Bugnato','Bugnato chiaro','Pietra dorata','Pietra dorata scura','Duomo','Duomo in ombra',
      'Smalto','Stucco','Rosso','Blu','Blu notte','Celeste','Verde','Giallo','Arancio','Zinco','Carena','Cristallo','Ghisa','Ghisa verde','Suolo','Sabbia','Cotto','Cotto chiaro','Graniglia','Calce','Guaina',*coppi,*toni,*vetri],16.,92.,.34)
finish()

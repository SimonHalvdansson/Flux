"""Trieste. Piazza Unità d'Italia, open to the gulf, with the town hall and its clock tower at the far end.

The camera hangs over the water in front of the quay and looks south-east, bearing 123 degrees. The axis of the square runs along 130 and leans to
the right, the Canal Grande (really 112) is turned by six degrees so that its water shows. The full frame stands for about 75 degrees of the horizon,
so the sun of the evening and that of the morning stand where the sky is open, not where they are on the map.
From the left: the red tower at the mouth of the canal, Sant'Antonio at its head, Palazzo Carciotti, San Nicolò dei Greci, the Molo Audace, the
Government Palace, the square, the Lloyd palace, the Savoia hotel and the maritime station with a white ship. San Spiridione stands behind on the
left, San Giusto's castle (126) and cathedral (137) rise behind the town hall. The horizon is the edge of the Karst, the notch of the Val Rosandra,
Monte Carso, Slavnik (128), the ridges of Istria and, drawn ten degrees farther left than it is, the bay of Muggia.
The Victory lighthouse, the obelisk of Opicina and Monte Grisa lie behind the viewer. Heights are about 1:6, the plan is squeezed: the canal, its two
churches, the Molo Audace and the synagogue stand closer to the square than they do. The Roman theatre (112) lies below the castle.
Fronts, colours, roofs, the column in the square and the blue lights of its paving are drawn from memory.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import bpy
import numpy as np

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 13., 2.25
tilt = radians(pitch)
aim_camera(xyz(0.,-focus*cos(tilt),target+focus*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
mare, linea = -.75, .4                  # the water, and where the city ends in the frame
piazza = 2.8, 2.6, -7.                  # middle of the town hall's front, and the turn of the square
rive = -7.14, -12.7, 4.4                # where the quays bend, and the turn of the quarter round the canal


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Istria','ebe2cf','cfc3ab'), ('Pietra del Municipio','dfc692','bfa26a'), ('Pietra del Lloyd','d8c9ab','b7a582'), ('Pietra grigia','c2bbad','9b9384'),
        ('Masegni','bdb5a7','9d9486'), ('Masegni chiari','ded6c7','c4baa8'), ('Lastrico','c3baab','a1988a'), ('Asfalto','74757c','5b5c65'), ('Marciapiede','cfc6b7','b0a696'),
        ('Prato','87a154','627f3e'), ('Ghiaia','d8c7a5','b7a37f'), 
        ('Corteccia','7b6552','53422f'), ('Legno','98694a','6a4731'), ('Tavolato','b98f62','8f6a44'), ('Calce','f5efe2','dcd2be')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone,shade,course in (
        ('Bugnato','cdb88c','a28c62',.2), ('Bugnato chiaro','d8cab0','b3a486',.2), ('Banchina','c4b8a3','988c78',.2), ('Banchina bagnata','6f6a58','4d4a3d',.2),
        ('Calcare','d3bf95','a78d63',.14), ('Arenaria','c9ae84','9d8159',.12), ('Mattone','b4573b','86392a',.1)):
    city_bond(surface(name,tone,.82,texture=(shade,(2.6,2.8,3.1),.014)),course=course)
for name,tone in (
        ('Smalto','fcf9f1'), ('Rosso','c5352d'), ('Blu','2862a4'), ('Blu notte','22365c'), ('Celeste','7db3d2'), ('Verde','2f8a62'), ('Verde scuro','2f5a49'), ('Giallo','f1bd42'), ('Arancio','e8773a'),
        ('Nero','27282d'), ('Pelle','d99c72'), ('Pelle scura','a06a48'), ('Capelli','382921'), ('Gomma','2b2b30'), ('Rosa','de8196'), ('Lavanda','a193c4'), ('Turchese','45b1ad'), ('Porta','6c4732'),
        ('Persiana verde','54776a'), ('Persiana bruna','7c5f48'), ('Persiana grigia','8b9393'), ('Infisso','f4eee2'), ('Ombra','453b33'), ('Carena','8d3b30'), ('Vaso','b97355'), ('Vela ocra','d9923f'), ('Vela rossa','b2472f'), ('Vela','f1e9da'), ('Vela grigia','c9c1b2'), ('Cucitura','cfc5b4'), ('Scafo grigio','59636e')):
    surface(name,tone,.55)
surface('Zinco','a8a39b',.6,0.,('7f7b75',(2.4,2.4,1.2),.006))
surface('Piombo','8d8781',.62,0.,('6a6560',(2.4,2.4,1.2),.008))
surface('Rame','7fb29d',.5,.2,('5b8f7e',(2.6,2.6,1.6),.01))
surface('Cupola azzurra','5b9fce',.4,.1,('3f7dad',(3.,3.,2.),.006))
surface('Ghisa','2d3134',.42,.4)
surface('Inox','c9cfd1',.25,.7)
surface('Bronzo','6d5434',.4,.6)
surface('Bronzo verde','6d8b78',.45,.4,('4b6857',(3.,3.,2.),.01))
surface('Cristallo','304654',.2,.3)
surface('Lampada','ffd693',.32,glow=6.)
surface('Lampadina','ffe7b2',.32,glow=7.)
surface('Rossa di via','ff3a2c',.32,glow=6.)
city_bond(surface('Ardesia','6d6f76',.7,texture=('4d5058',(1.2,1.4,2.1),.018)),course=.115)
city_paving(material('Masegni'),.42,.3,radians(piazza[2]))
city_paving(material('Lastrico'),.5,.34,radians(rive[2]))
coppi = [city_pantiles('Coppi '+name,tone,shade) for name,tone,shade in
         (('rossi','c47f5c','8f553d'), ('vecchi','b0755a','7c4f3c'), ('chiari','cf9470','9d674a'), ('bruni','a4705a','74493b'))]


def luminoso(name, tone, rough, metal, glow, share, shade=None):
    """A surface with a light of its own that follows the hours."""
    bs = surface(name,tone,rough,metal,shade and (shade,(7.,7.,7.),.01)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(glow)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',share.get(phase,0.),frame)


luminoso('Oro','f2b233',.3,.45,'ffb432',dict(dawn=.16,day=.1,evening=.2,dusk=.42,night=.5))
luminoso('Mosaico','e9b13c',.34,.35,'ffb030',dict(dawn=.14,day=.08,evening=.16,dusk=.42,night=.55),'b9761f')
luminoso('Quadrante','fbf6ea',.4,0.,'fff0cf',dict(dawn=.3,day=.02,evening=.2,dusk=1.1,night=1.5))
luminoso('Luce blu','b9cdf0',.4,0.,'1a62ff',dict(dawn=.7,day=0.,evening=.3,dusk=2.4,night=3.2))
luminoso('Volta di vetro','7fa5b0',.2,.3,'ffd9a0',dict(dawn=.12,day=0.,evening=.06,dusk=.55,night=.8))

toni = []
for name,tone,shade in (
        ('panna','ead9b4','c9b382'), ('paglia','e5cb8c','bf9f5f'), ('ocra','d9a858','ac7c3a'), ('albicocca','e2b485','b98857'), ('rosa','dcaa95','b2806c'), ('salmone','d2906f','a56a4d'),
        ('salvia','bfc7a8','96a081'), ('perla','cfcabb','a69f90'), ('avorio','e2d5b9','c2b390'), ('grigio','b5b8b6','8f9392'), ('cielo','b9c8cc','90a2a8'), ('miele','d39d58','a57238')):
    toni.append('Intonaco '+name)
    surface(toni[-1],tone,.84,texture=(shade,(1.6,1.8,2.9),.01))

vetri = []
for i,(base,shade,tint,gain) in enumerate((
        ('4b6980','2b3d50','986549',.02), ('56666f','2f3440','c78747',.05), ('425767','262c3b','ffc065',.6),
        ('45464a','212127','ffbe73',1.7), ('51453e','292226','ef8b35',1.3), ('56524f','2a2830','ffd291',2.2))):
    vetri.append('Vetro %d'%i)
    bs = surface(vetri[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.3,'day':.015,'evening':.3,'dusk':.85,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Leccio',('22402a','2f512f','406538','557b41','6d9049','8ba657','a9bb69')),
        ('Tiglio',('2f4d2c','3f6233','55793b','6f9244','8caa50','a9bf62','c4d17a'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c22f6a','e0584f','f0b040','f1efe4')):
    foliage('Fiore %d'%i,tone,(tone,(9.,9.,9.),.02))


def vetro(rng, caldo=False):
    return vetri[rng.choice((2,3,3,4,4,5) if caldo else (0,0,1,1,2,2,3,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def posto(base, u, v):
    """Camera-local position of a point u to the right and v inland of a base (x, d, turn)."""
    c, s = cos(radians(base[2])), sin(radians(base[2]))
    return base[0]+c*u-s*v, base[1]+s*u+c*v


def ridotto(f, k):
    """The same frame with shorter axes, for a model that has to be smaller."""
    f.x, f.d, f.z = f.x*k, f.d*k, f.z*k
    return f


def telaio(base, name, u=0., v=0., z=0., turn=0.):
    return Frame(name,*posto(base,u,v),z,base[2]+turn)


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


def centro(loop):
    return sum(p[0] for p in loop)/len(loop), sum(p[1] for p in loop)/len(loop)


def pulisci(loop, least=.04):
    """Drop the short sides that clipping leaves behind."""
    out = list(loop)
    while len(out) > 2:
        n, i = min((hypot(q[0]-p[0],q[1]-p[1]),i) for i,(p,q) in enumerate(zip(out,out[1:]+out[:1])))
        if n > least:
            return out
        del out[i]
    return []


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
    """A point r metres inland of a sample of the quay."""
    return p[0]-r*sin(p[2]), p[1]+r*cos(p[2])


def liscia(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def interpola(line, x):
    for (a,p),(b,q) in zip(line,line[1:]):
        if x <= b:
            return p+(q-p)*(x-a)/max(1e-9,b-a)
    return line[-1][1]


# The edge of the quays, from left to right. In front of the square it is straight, beyond the Molo Audace it turns with the quarter of the canal.
banchina = curva([posto(rive,u,0.) for u in (-60.,-40.,-24.,-14.,-7.,-3.,-1.4)]+[posto(piazza,u,-16.4) for u in (-6.6,-4.,2.,12.,24.,40.,60.)],.5)
bordo = [p[:2] for p in banchina]


def riva(x):
    """Depth of the quay's edge at x."""
    return interpola(bordo,x)


canale = -9.75, -7.55, 25.6             # the canal between these two lines of the quarter, and its head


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


def balaustra(f, a, b, z, h=.2, mat='Istria', passo=.1):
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


def statua(f, h, mat='Istria', gesto=0):
    """A draped standing figure. gesto raises one arm."""
    tornio(f,[(0.,.17*h),(.3*h,.12*h),(.5*h,.13*h),(.62*h,.085*h),(.78*h,.125*h),(.84*h,.045*h)],mat,6)
    f.lump(0.,0.,.92*h,.06*h,.065*h,.085*h,mat,n=6)
    f.tube((-.11*h,0.,.77*h),(-.2*h,-.04*h,.5*h),.035*h,mat,n=4)
    f.tube((.11*h,0.,.77*h),(.24*h,-.06*h,(1.02 if gesto else .52)*h),.035*h,mat,n=4)


def urna(f, h, mat='Istria'):
    tornio(f,[(0.,.2*h),(.12*h,.2*h),(.16*h,.08*h),(.3*h,.1*h),(.55*h,.26*h),(.72*h,.22*h),(.78*h,.27*h),(.84*h,.1*h),(h,.03*h)],mat,8)


# --- What hides what -------------------------------------------------------------------------

griglia, ovest, sud = .2, -42., -40.
altezze = np.full((430,360),-9.)


def segna(loop, h):
    """Remember how tall the town is here, so nothing is drawn behind it."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(429,int((v-ovest)/griglia))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(359,int((v-sud)/griglia))) for v in (min(ds),max(ds))]
    x = ovest+griglia*(np.arange(i0,i1+1)+.5)[:,None]
    d = sud+griglia*(np.arange(j0,j1+1)+.5)[None,:]
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for u,v,c in lati(loop):
        mask &= u*x+v*d-c >= 0.
    part = altezze[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def altezza(x, d):
    i, j = int((x-ovest)/griglia), int((d-sud)/griglia)
    return altezze[i,j] if 0 <= i < 430 and 0 <= j < 360 else -9.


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


def muro(f, a, b, z=0.):
    """A frame on a side of an outline, and its length."""
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])


# --- Fronts ----------------------------------------------------------------------------------

def finestra(g, u, z, w, h, rng, testa=None, cornice='Istria', tondo=False, persiana=None, caldo=False, fine=True, davanzale=True):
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


def ordine(g, w, z, alt, assi, tipo, rng, cornice='Istria', tende=None, persiana=None, fine=True, libero=None):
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


def lesene(g, w, assi, z0, z1, mat='Istria', larga=.11):
    """Pilasters between the axes, over one or more floors."""
    for i in range(assi+1):
        u = min(w*.5-larga*.6,max(-w*.5+larga*.6,w*(i/assi-.5)))
        g.box(u,-.03,(z0+z1)*.5,larga,.075,z1-z0,mat)
        g.box(u,-.045,z1-.045,larga*1.5,.11,.09,mat)
        g.box(u,-.04,z0+.04,larga*1.35,.095,.08,mat)


def bugne(g, w, z0, z1, mat='Istria'):
    """Corner stones."""
    n = int((z1-z0)/.2)
    for s in (-1,1):
        for i in range(n):
            q = .19 if i%2 else .13
            g.box(s*(w*.5-q*.5),-.012,z0+(z1-z0)*(i+.5)/n,q,.04,.15,mat)


def balcone(g, u, z, w, fondo=.24, pietra=True, mat='Istria'):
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
    f.box(x,d,z+h*.5,.2,.17,h,mat or rng.choice(('Calce','Mattone','Intonaco panna')))
    f.box(x,d,z+h+.02,.26,.23,.05,'Istria')
    for s in (-1,1):
        f.box(x+s*.055,d,z+h+.09,.07,.08,.1,'Vaso')


def abbaino(g, u, d, z, w, h, mat, tetto_mat, rng):
    """A dormer with a small gable. Its front stands at depth d of the wall's frame."""
    l = h*1.9
    g.box(u,d+l*.5,z+h*.5,w,l,h,mat)
    pannello(g,u,d-.008,z+h*.52,w*.56,h*.66,'Infisso')
    pannello(g,u,d-.012,z+h*.52,w*.46,h*.56,vetro(rng))
    r = w*.5+.04
    for s in (-1,1):
        g.face([(u+s*r,d-.05,z+h-.01),(u+s*r,d+l,z+h-.01),(u,d+l,z+h+r*.62),(u,d-.05,z+h+r*.62)][::s],tetto_mat)
    g.face([(u-r,d-.03,z+h),(u+r,d-.03,z+h),(u,d-.03,z+h+r*.6)],mat)


def mansarda(f, loop, z, h, rientro, mat, rng, passo=.8, cima='Zinco', legno='Istria'):
    """A steep roof with dormers below a flat crown."""
    su = anello(loop,-rientro)
    for a,b,c,e in zip(loop,loop[1:]+loop[:1],su,su[1:]+su[:1]):
        f.face([(*a,z),(*b,z),(*e,z+h),(*c,z+h)],mat)
        f.tube((*c,z+h),(*e,z+h),.035,cima,n=5)
        if passo and di_fronte(mondo(f,*a),mondo(f,*b)) > .12:
            g, w = muro(f,a,b)
            n = max(1,int((w-.5)/passo))
            for i in range(n):
                abbaino(g,(w-.3)*((i+.5)/n-.5),.06,z+.03,.3,h*.62,legno,cima,rng)
    tetto(f,su,z+h,.2,mat=cima,gronda=.02)


def quote(livelli):
    """Heights of the floors above the street."""
    out = [0.]
    for _,alt in livelli:
        out.append(out[-1]+alt)
    return out


def fronte(f, a, b, livelli, rng, *, passo=.56, assi=None, cornice='Istria', pilastri=None, angoli=False, gronda=.2, tende=None, persiana=None,
           fine=True, fasce=True, nascosti=False, statue=0):
    """The windows, string courses and pilasters of one side."""
    p, q = mondo(f,*a), mondo(f,*b)
    g, w = muro(f,a,b)
    if di_fronte(p,q) < .1 or w < .5:
        return g
    n, z = assi or max(1,round((w-.24)/passo)), quote(livelli)
    ux, ud = (q[0]-p[0])/w, (q[1]-p[1])/w
    def libero(u, h):
        x, d = (p[0]+q[0])*.5+ux*u+ud*.3, (p[1]+q[1])*.5+ud*u-ux*.3
        return altezza(x,d) < h and visto(x,d,h+.4)
    for (tipo,alt),h in zip(livelli,z):
        ordine(g,w-.24,h,alt,n,tipo,rng,cornice,tende,persiana,fine,libero if nascosti else None)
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
            h = g.child((w-.3)*(i/m-.5),.1,z[-1])
            h.box(0.,0.,.2,.2,.2,.42,cornice)
            statua(h.child(0.,0.,.41),.55,cornice,i%2)
    return g


def palazzo(f, loop, livelli, rng, muri, *, base='Bugnato', cornice='Istria', gronda=(.2,.16), sopra='coppi', tegola=None, pendenza=.42, assi=None,
            camini=2, passo=.56, **modo):
    """A town palace over a counterclockwise outline that starts with its front. livelli is a list of (kind of floor, height)."""
    z = quote(livelli)
    alto = z[-1]
    prisma(f,loop,-.4,z[1],base)
    prisma(f,loop,z[1],alto,muri)
    for k,(a,b) in enumerate(zip(loop,loop[1:]+loop[:1])):
        fronte(f,a,b,livelli,rng,passo=passo,assi=(assi or {}).get(k),cornice=cornice,gronda=gronda[0],**modo)
    cornicione(f,loop,alto,cornice,*gronda)
    cima = alto
    if sopra == 'coppi':
        tetto(f,loop,alto+.02,pendenza,mat=tegola or rng.choice(coppi),gronda=gronda[1]*.8)
        cima = alto+pendenza*.8
    elif sopra == 'mansarda':
        mansarda(f,anello(loop,-.02),alto,.75,.34,tegola or 'Ardesia',rng,1.6*passo,legno=cornice)
        cima = alto+.8
    else:
        f.face([(*p,alto+.03) for p in anello(loop,-.12)],'Lastrico')
        for a,b in zip(loop,loop[1:]+loop[:1]):
            balaustra(f,a,b,alto+.01,.26,cornice)
    x, d = centro(loop)
    lines = lati(loop)
    for _ in range(camini):
        for _ in range(12):
            px, pd = x+rng.uniform(-1.6,1.6), d+rng.uniform(-1.6,1.6)
            t = min(u*px+v*pd-c for u,v,c in lines)
            if t > .45:
                h = pendenza*t if sopra == 'coppi' else .85 if sopra == 'mansarda' else 0.
                camino(f,px,pd,alto+h-.08,.42,rng)
                break
    segna([mondo(f,*p) for p in loop],cima)
    return alto


def colonna(f, x, d, z, h, r, mat='Istria', ordine_='ionico'):
    """A free column with base and capital."""
    tornio(f,[(z,1.45*r),(z+.35*r,1.45*r),(z+.55*r,1.1*r),(z+.8*r,1.2*r),(z+1.1*r,r)],mat,10,lid=False,x=x,d=d)
    tornio(f,[(z+1.1*r,r),(z+.4*h,.98*r),(z+h-1.6*r,.84*r),(z+h-1.3*r,.95*r)],mat,10,lid=False,x=x,d=d)
    if ordine_ == 'ionico':
        f.box(x,d,z+h-.85*r,2.7*r,2.*r,.8*r,mat)
        for s in (-1,1):
            f.tube((x+s*1.15*r,d-1.15*r,z+h-.95*r),(x+s*1.15*r,d+1.15*r,z+h-.95*r),.55*r,mat,n=8)
    else:
        tornio(f,[(z+h-1.3*r,.95*r),(z+h-.5*r,1.35*r)],mat,8,x=x,d=d)
    f.box(x,d,z+h-.22*r,2.9*r,2.9*r,.44*r,mat)


def frontone(f, w, z, h, d, fondo, mat='Istria', campo=None):
    """A pediment with raking cornices over a front of width w at depth d."""
    f.prism([(-w*.5,z),(w*.5,z),(0.,z+h)],d+.05,fondo,campo or mat)
    for s in (-1,1):
        f.tube((s*(w*.5+.12),d+.02,z+.03),(0.,d+.02,z+h+.05),.055,mat,n=4)
    f.box(0.,d+.02,z,w+.24,.2,.07,mat)


def faro(f, name, at, watts, radius, toward, tono='ffcf96'):
    """A floodlight that leaves no spot in the water."""
    lamp(name,f.p(*at),watts,radius,tono,f.p(*toward)).visible_glossy = False


# --- The square ------------------------------------------------------------------------------

def orologio(f, x, d, z, r):
    """A clock face that looks along -d. It shows ten to seven."""
    f.tube((x,d+.02,z),(x,d-.03,z),1.14*r,'Istria',n=20)
    f.tube((x,d-.03,z),(x,d-.045,z),r,'Quadrante',n=20)
    for i in range(12):
        a = pi*i/6
        f.box(x+.84*r*sin(a),d-.05,z+.84*r*cos(a),.05*r+.07*r*abs(cos(a)),.01,.05*r+.07*r*abs(sin(a)),'Nero')
    for a,l,w in ((-pi/3,.76,.045),(1.15*pi,.52,.07)):
        f.beam((x-.12*r*sin(a),d-.056,z-.12*r*cos(a)),(x+l*r*sin(a),d-.056,z+l*r*cos(a)),w*r*2,.01,'Nero')


def moro(f, h, s):
    """One of the two bronze men who strike the hours. s is the side of the bell it stands on."""
    for k in (-1,1):
        f.tube((k*.09*h,.03*h*k,0.),(k*.07*h,0.,.48*h),.05*h,'Bronzo',.075*h,n=6)
    f.tube((0.,0.,.44*h),(0.,0.,.62*h),.115*h,'Bronzo',.1*h,n=7)
    f.tube((0.,0.,.6*h),(0.,0.,.82*h),.1*h,'Bronzo',.15*h,n=7)
    f.lump(0.,-.01*h,.93*h,.07*h,.075*h,.09*h,'Bronzo',n=7,bands=4)
    f.tube((s*.14*h,0.,.78*h),(s*.2*h,-.03*h,.55*h),.04*h,'Bronzo',n=5)
    # The arm on the side of the bell swings a hammer.
    f.line([(-s*.13*h,0.,.79*h),(-s*.27*h,-.06*h,.9*h),(-s*.4*h,-.06*h,.8*h)],.04*h,'Bronzo',n=5)
    f.box(-s*.42*h,-.06*h,.8*h,.11*h,.1*h,.1*h,'Bronzo')


def alabarda(f, h, mat='Oro'):
    """The halberd of San Sergio, the sign of the town."""
    f.tube((0.,0.,0.),(0.,0.,h),.028*h,mat,.004,n=5)
    for s in (-1,1):
        f.prism([(0.,.42*h),(s*.2*h,.34*h),(s*.14*h,.5*h),(s*.2*h,.66*h),(0.,.58*h)][::s],-.012*h,.024*h,mat)


def municipio(rng):
    f = telaio(piazza,'Municipio')
    muri, trim = 'Pietra del Municipio', 'Istria'
    ali, corpo = rettangolo(9.2,4.4), rettangolo(3.54,4.9,0.,-.34)
    piani = [('portico',.95),('nobile',.84),('piano',.78),('attico',.62)]
    alto = quote(piani)[-1]
    prisma(f,ali,-.3,.95,'Bugnato')
    prisma(f,ali,.95,alto,muri)
    for a,b in (((-4.6,0.),(-1.77,0.)),((1.77,0.),(4.6,0.))):
        fronte(f,a,b,piani,rng,assi=5,pilastri=(1,3),angoli=True,gronda=.24)
    fronte(f,ali[1],ali[2],piani,rng,passo=.6,gronda=.24)
    cornicione(f,ali,alto,trim,.24,.2)
    for a,b in (((-4.5,.08),(-1.9,.08)),((1.9,.08),(4.5,.08))):
        balaustra(f,a,b,alto,.26,trim)
        for t in (0.,.25,.5,.75,1.):
            urna(f.child(a[0]+(b[0]-a[0])*t,.08,alto+.28),.3,trim)
    tetto(f,anello(ali,-.2),alto+.02,.42,mat=coppi[1],gronda=.02)
    for x in (-3.4,-2.3,2.6,3.6):
        camino(f,x,1.6+.2*(x > 0),alto+.55,.42,rng)
    for x in (-3.6,-2.6,2.6,3.6):
        abbaino(f,x,.62,alto+.2,.34,.34,trim,'Zinco',rng)
    # The middle rises one floor above the wings.
    piani = [('portico',1.),('loggia',.95),('nobile',.82),('piano',.74),('bifora',.84)]
    cima = quote(piani)[-1]
    prisma(f,corpo,-.3,1.,'Bugnato chiaro')
    prisma(f,corpo,1.,cima,muri)
    g = fronte(f,corpo[0],corpo[1],piani,rng,assi=5,pilastri=(1,4),gronda=.0)
    fronte(f,corpo[1],corpo[2],piani,rng,passo=.6,gronda=.0)
    balcone(g,0.,1.02,3.2,.3)
    for u in (-.66,.66):
        balcone(g,u*1.,1.97,.52,.2)
    cornicione(f,corpo,cima,trim,.26,.24)
    for a,b in ((corpo[0],(-.72,-.34)),((.72,-.34),corpo[1]),(corpo[1],corpo[2])):
        balaustra(f,a,b,cima+.01,.28,trim)
    for x in (-1.7,1.7):
        g = f.child(x,-.28,cima+.3)
        tornio(g,[(0.,.13),(.1,.13),(.12,.08),(.6,.03),(.66,0.)],trim,4)
    tetto(f,anello(corpo,-.3),cima+.02,.3,mat='Zinco',gronda=.02)
    # Clock tower.
    t = f.child(0.,.42,cima)
    m = .64
    quadrato = rettangolo(2*m,2*m,0.,-m)
    prisma(t,quadrato,-.1,1.75,muri)
    for k in range(4):
        g = t.child(0.,0.,0.,90.*k).child(0.,-m,0.)
        for s in (-1,1):
            g.box(s*(m-.1),-.02,.85,.17,.06,1.7,trim)
        g.box(0.,-.03,.1,2*m+.06,.1,.2,trim)
        if k in (0,1,3):
            orologio(g,0.,-.02,1.12,.4)
            for s in (-1,1):
                finestra(g,s*.17,.28,.2,.42,rng,None,trim,True,caldo=True,davanzale=False)
    cornicione(t,quadrato,1.92,trim,.24,.17)
    for a,b in zip(quadrato,quadrato[1:]+quadrato[:1]):
        balaustra(t,a,b,1.92,.2,trim)
    # The bell hangs under a canopy between the two bronze men.
    c = t.child(0.,0.,1.92)
    c.box(0.,0.,.1,1.06,.8,.22,trim)
    for x in (-.46,.46):
        for d in (-.3,.3):
            colonna(c,x,d,.2,.98,.04,trim,'dorico')
    c.box(0.,0.,1.22,1.16,.84,.1,trim)
    tornio(c,[(1.27,.66),(1.33,.62),(1.52,.36),(1.66,.16),(1.72,.17),(1.8,.05)],'Rame',4)
    tornio(c,[(.56,.16),(.6,.15),(.67,.11),(.86,.09),(.92,.04),(1.2,.015)],'Oro',12)
    c.tube((0.,0.,.49),(0.,0.,.6),.03,'Bronzo',n=6)
    for s in (-1,1):
        moro(c.child(s*.3,-.16,.21),.72,s)
    c.lump(0.,0.,1.84,.07,.07,.07,'Oro',n=8)
    alabarda(c.child(0.,0.,1.88),.62)
    # Three flags on the balcony.
    for x,colori in ((-.62,trieste),(0.,italia),(.62,europa)):
        g = f.child(x,-.66,1.2)
        g.tube((0.,0.,0.),(0.,-.34,.62),.014,'Smalto',n=4)
        bandiera('Bandiere',*mondo(f,x,-.99),1.82,.4,colori,radians(-12.),13,8)
    segna([mondo(f,*p) for p in ali],alto+.8)
    segna([mondo(f,*p) for p in corpo],cima)
    for x in (-3.2,0.,3.2):
        faro(f,'Municipio • luce %+d'%x,(x,-2.6,.12),104.,.5,(x*.95,0.,2.3))
    faro(f,'Municipio • torre',(0.,-1.7,cima-.2),46.,.25,(0.,-.2,cima+1.5),'ffdca8')


def governo(rng):
    """The palace of the governor, with mosaics of gold glass between its windows."""
    f = telaio(piazza,'Palazzo del Governo',-7.12,-13.1)
    loop = rettangolo(4.75,5.5)
    piani = [('portico',1.02),('loggia',1.02),('piano',.86),('piano',.8),('semplice',.6)]
    z = quote(piani)
    alto = palazzo(f,loop,piani,rng,'Istria',base='Bugnato chiaro',gronda=(.2,.34),tegola=coppi[0],pendenza=.36,passo=.66,camini=3)
    for k,(a,b) in enumerate(((loop[0],loop[1]),(loop[1],loop[2]))):
        g, w = muro(f,a,b)
        n = round((w-.24)/.66)
        passo = (w-.24)/n
        for j in (2,3):
            for i in range(n+1):
                u = min(w*.5-.13,max(-w*.5+.13,(w-.24)*(i/n-.5)))
                q = .2 if i in (0,n) else .27
                pannello(g,u,-.012,(z[j]+z[j+1])*.5,q,.66,'Mosaico')
                # A figure in the field of gold.
                pannello(g,u,-.016,z[j]+.34,.09,.32,('Blu','Rosso','Verde scuro','Porta')[(i+2*j)%4])
                g.lump(u,-.018,z[j]+.56,.032,.012,.04,'Pelle',n=6,bands=2)
        pannello(g,0.,-.012,z[4]+.07,w-.06,.1,'Mosaico')
        for i in range(2*n):
            u = (w-.3)*((i+.5)/(2*n)-.5)
            pannello(g,u,-.014,alto-.1-.02,.12,.12,'Mosaico' if i%2 else 'Blu')
        # Three open arches on the main floor, with gold in their vaults.
        m = 2 if k else 1
        larga = (2*m+1)*passo
        balcone(g,0. if n%2 else .5*passo,z[1]+.02,larga-.06,.3)
        for i in range(n):
            u = (w-.24)*((i+.5)/n-.5)
            pannello(g,u,-.0135,z[1]+.94,.4,.1,'Mosaico')
    for x,d in loop:
        g = f.child(x*.98,d if d else .04,alto+.05)
        tornio(g,[(0.,.13),(.34,.12),(.36,.17),(.42,.17),(.5,.05),(.62,.09),(.74,0.)],'Istria',8)
    for x in (-1.5,0.,1.5):
        abbaino(f,x,.5,alto+.16,.36,.36,'Istria',coppi[0],rng)
    faro(f,'Governo • luce',(0.,-2.6,2.3),108.,.5,(0.,0.,2.2))
    faro(f,'Governo • luce della piazza',(4.6,1.6,.12),84.,.5,(2.4,2.8,2.6))


def lloyd(rng):
    f = telaio(piazza,'Palazzo del Lloyd Triestino',8.,-13.1)
    muri, trim = 'Pietra del Lloyd', 'Istria'
    loop = rettangolo(6.2,5.4)
    piani = [('portico',.98),('nobile',.94),('piano',.82),('attico',.56)]
    z = quote(piani)
    alto = palazzo(f,loop,piani,rng,muri,sopra='coppi',tegola='Piombo',pendenza=.34,assi={0:9},gronda=(.22,.18),camini=0)
    # Columns and a carved crest in the middle, a pavilion with a domed roof at each corner.
    g = f.child(0.,-.02,0.)
    g.box(0.,-.12,z[1]-.05,2.9,.28,.12,trim)
    for i in range(5):
        colonna(g,(i-2)*.655,-.14,z[1]+.02,z[3]-z[1]-.1,.062,trim)
    g.box(0.,-.12,z[3]-.02,2.95,.3,.12,trim)
    balaustra(g,(-1.45,-.2),(1.45,-.2),z[3]+.04,.2,trim)
    g.box(0.,.1,alto+.14,2.2,.3,.3,trim)
    g.prism([(-.75,alto+.28),(.75,alto+.28),(.5,alto+.56),(.26,alto+.78),(-.26,alto+.78),(-.5,alto+.56)],-.04,.16,trim)
    g.tube((0.,-.03,alto+.5),(0.,-.08,alto+.5),.2,'Oro',n=14)
    for s in (-1,1):
        statua(g.child(s*.62,.0,alto+.28),.62,trim,s > 0)
        statua(g.child(s*1.02,.1,alto+.28),.5,trim)
    for s in (-1,1):
        q = [(s*2.3-.84,-.16),(s*2.3+.84,-.16),(s*2.3+.84,1.7),(s*2.3-.84,1.7)]
        livelli = [('portico',.98),('nobile',.94),('nobile',.82),('bifora',.72)]
        prisma(f,q,-.4,.98,'Bugnato')
        prisma(f,q,.98,quote(livelli)[-1],muri)
        fronte(f,q[0],q[1],livelli,rng,assi=2,pilastri=(1,3),gronda=0.)
        fronte(f,q[1],q[2],livelli,rng,assi=2,gronda=0.)
        cima = quote(livelli)[-1]
        cornicione(f,q,cima,trim,.22,.18)
        mansarda(f,anello(q,-.05),cima,.62,.36,'Piombo',rng,0)
        for x in (-.7,.7):
            statua(f.child(s*2.3+x,-.08,cima+.01),.5,trim,x > 0)
        g = f.child(s*2.3,.75,cima+.75)
        tornio(g,[(0.,.3),(.12,.26),(.24,.1),(.3,.12),(.5,0.)],'Piombo',8)
        # One fountain gives sweet water, the other salt.
        g = f.child(s*2.3,-.2,0.)
        g.box(0.,-.03,.52,.56,.1,1.02,trim)
        arco(g.child(0.,-.085,.12),.36,.5,.18,.05,trim,'Ombra')
        statua(g.child(0.,-.14,.24),.46,'Istria',s > 0)
        tornio(g,[(-.02,.3),(.16,.34),(.2,.38),(.21,.33)],trim,10,x=0.,d=-.22)
        tornio(g,[(.21,.32),(.215,.3)],'Acqua viva',10,x=0.,d=-.22)
    faro(f,'Lloyd • luce',(-1.2,-2.6,2.2),92.,.5,(-.9,0.,1.9))
    faro(f,'Lloyd • luce di destra',(2.,-2.6,2.2),66.,.5,(2.,0.,1.9))


def savoia(rng):
    """The Savoia Excelsior Palace by the sea, white, with a tall roof."""
    f = telaio(piazza,'Savoia Excelsior',14.7,-13.1)
    trim = 'Istria'
    piani = [('portico',1.),('loggia',.95),('piano',.84),('piano',.8),('semplice',.68)]
    loop = rettangolo(5.6,5.2)
    alto = palazzo(f,loop,piani,rng,'Intonaco avorio',base='Bugnato chiaro',assi={0:10},sopra='mansarda',gronda=(.22,.18),passo=.56,camini=3)
    z = quote(piani)
    for s in (-1,0,1):
        q = [(s*2.1-.6,-.14),(s*2.1+.6,-.14),(s*2.1+.6,1.),(s*2.1-.6,1.)]
        prisma(f,q,-.3,alto+.5,'Istria')
        g = fronte(f,q[0],q[1],piani,rng,assi=2,pilastri=(1,4),gronda=0.)
        balcone(g,0.,z[2]+.02,1.,.22,False)
        balcone(g,0.,z[3]+.02,1.,.22,False)
        cornicione(f,q,alto+.56,trim,.18,.15)
        g = f.child(s*2.1,-.14,alto+.56)
        g.prism([(.52*cos(pi*i/8),.5*sin(pi*i/8)) for i in range(9)],-.02,.3,trim)
        g.tube((0.,-.02,.2),(0.,-.05,.2),.13,'Oro' if s == 0 else vetri[4],n=12)
        for x in (-.5,.5):
            urna(g.child(x,.05,0.),.34,trim)
    faro(f,'Savoia • luce',(0.,-2.7,2.5),104.,.5,(0.,0.,2.2))


def file_della_piazza(rng):
    """The rows on both sides of the square, behind the two palaces by the sea."""
    # Left: Palazzo Stratti with its attic of allegories, and Palazzo Modello.
    f = telaio(piazza,'Palazzo Stratti',-6.95,-6.9)
    piani = [('bottega',.92),('nobile',.9),('piano',.82),('semplice',.68)]
    loop = rettangolo(4.4,4.3)
    alto = palazzo(f,loop,piani,rng,'Intonaco avorio',base='Bugnato chiaro',tegola=coppi[2],passo=.6,pilastri=(1,3),camini=3)
    g, w = muro(f,loop[1],loop[2])
    g.box(0.,.1,alto+.2,2.2,.3,.4,'Istria')
    statua(g.child(0.,.05,alto+.4),.74,'Istria',1)
    for s in (-1,1):
        statua(g.child(s*.4,.05,alto+.4),.54,'Istria')
        g.lump(s*.8,.05,alto+.5,.24,.12,.14,'Istria',n=7)
    f = telaio(piazza,'Palazzo Modello',-6.95,-1.9)
    loop = rettangolo(4.4,4.1)
    alto = palazzo(f,loop,[('bottega',.95),('nobile',.9),('nobile',.84),('attico',.6)],rng,'Intonaco panna',tegola=coppi[1],passo=.58,pilastri=(1,3),statue=0,camini=3)
    # Right: Hotel Duchi d'Aosta and Palazzo Pitteri.
    f = telaio(piazza,'Hotel Duchi d Aosta',7.3,-7.1)
    palazzo(f,rettangolo(4.8,3.5),[('bottega',.95),('nobile',.88),('piano',.8),('piano',.76),('attico',.55)],rng,'Intonaco avorio',sopra='mansarda',passo=.6,camini=3)
    f = telaio(piazza,'Palazzo Pitteri',7.3,-3.)
    alto = palazzo(f,rettangolo(4.8,3.4),[('portico',.9),('nobile',.92),('piano',.8),('attico',.6)],rng,'Intonaco paglia',tegola=coppi[0],passo=.62,pilastri=(1,3),camini=3)


def suolo_borgo():
    """Paving under the houses on both sides of the canal, and the square at its head."""
    a, b, fine = canale
    f = telaio(rive,'Quay • paving • borgo')
    for u0,u1,v0,v1 in ((-24.,a-.6,3.3,fine+.6),(b+.6,3.,3.3,fine+.6),(-24.,3.,fine+.6,29.)):
        f.face([(u0,v0,-.02),(u1,v0,-.02),(u1,v1,-.02),(u0,v1,-.02)],'Lastrico')


def pavimento(rng):
    """Grey sandstone with bands of white, and rows of blue lights where the old harbour basin lay."""
    suolo_borgo()
    f = telaio(piazza,'Quay • paving • piazza')
    f.face([(-4.75,-13.1,0.),(4.9,-13.1,0.),(4.9,0.,0.),(-4.75,0.,0.)],'Masegni')
    f.face([(-12.,-13.1,-.012),(24.,-13.1,-.012),(24.,14.,-.012),(-12.,14.,-.012)],'Lastrico')
    # The app blends paving over the ground, so there has to be some below it.
    telaio(piazza,'Road bed').face([(-12.,-13.1,-.11),(24.,-13.1,-.11),(24.,14.,-.11),(-12.,14.,-.11)],'Asfalto')
    g = telaio(piazza,'Quay • paving • fasce')
    for v in np.arange(-12.4,-.3,1.52).tolist():
        g.face([(-4.7,v,.004),(4.85,v,.004),(4.85,v+.09,.004),(-4.7,v+.09,.004)],'Masegni chiari')
    for u in (-3.6,-1.2,1.2,3.6):
        for v in np.arange(-12.31,-.9,1.52).tolist():
            g.face([(u-.045,v,.004),(u+.045,v,.004),(u+.045,min(v+1.43,-.3),.004),(u-.045,min(v+1.43,-.3),.004)],'Masegni chiari')
    g = telaio(piazza,'Luci della piazza')
    for j in range(7):
        v = -12.7+.62*j
        for i in range(17):
            u = -4.+8.*i/16+(.25 if j%2 else 0.)
            if abs(u) < 3.95:
                g.face([(u-.05,v-.05,.007),(u+.05,v-.05,.007),(u+.05,v+.05,.007),(u-.05,v+.05,.007)],'Luce blu')
    for u in (-2.4,2.4):
        lamp('Piazza • luce blu %+.0f'%u,g.p(u,-10.6,.55),9.,.5,'4f8dff').visible_glossy = False


def fontana(rng):
    """The fountain of the four continents: a basin with a rock, and Trieste on top among bales and barrels."""
    f = telaio(piazza,'Fontana dei Quattro Continenti',-1.35,-3.3)
    for r,z0,z1 in ((1.12,0.,.09),(.98,.09,.17)):
        tornio(f,[(z0,r),(z1,r)],'Istria',16)
    tornio(f,[(.17,.8),(.4,.84),(.44,.9),(.5,.9),(.5,.78)],'Istria',16,lid=False)
    tornio(f,[(.45,.8),(.452,.1)],'Acqua viva',16,lid=False)
    f.lump(0.,0.,.6,.36,.36,.36,'Pietra grigia',Random(3),n=9,bands=4)
    f.lump(0.,0.,.98,.19,.19,.34,'Pietra grigia',Random(5),n=8,bands=4)
    for i in range(4):
        a = pi/4+pi/2*i
        g = f.child(.66*cos(a),.66*sin(a),.46,degrees(a)+90.)
        g.box(0.,0.,.08,.2,.2,.18,'Istria')
        statua(g.child(0.,0.,.16),.56,'Istria',i%2)
        h = f.child(.34*cos(a+pi/4),.34*sin(a+pi/4),.7)
        h.tube((0.,0.,0.),(.17*cos(a+pi/4),.17*sin(a+pi/4),-.2),.016,'Acqua viva',.03,n=4)
    f.lump(.1,-.06,1.3,.14,.12,.12,'Istria',n=7)
    g = f.child(0.,0.,1.3)
    statua(g,.62,'Istria',1)
    for s in (-1,1):
        g.prism([(s*.05,.42),(s*.3,.62),(s*.26,.36),(s*.08,.26)][::s],.02,.03,'Istria')


def colonna_carlo(rng):
    """The column with the emperor Charles VI."""
    f = telaio(piazza,'Colonna di Carlo VI',3.2,-6.4)
    for r,z in ((.5,.07),(.42,.14)):
        f.box(0.,0.,z-.035,2*r,2*r,.07,'Istria')
    f.box(0.,0.,.34,.5,.5,.4,'Istria')
    f.box(0.,0.,.56,.6,.6,.07,'Istria')
    colonna(f,0.,0.,.59,1.75,.12,'Istria')
    f.box(0.,0.,2.4,.26,.26,.12,'Istria')
    statua(f.child(0.,0.,2.46),.58,'Bronzo verde',1)


def italia(u, v):
    return ('Verde','Smalto','Rosso')[min(2,int(3*u))]


stemma = """
............##............
............##............
...........####...........
...........####...........
......#....####....#......
.....##....####....##.....
.....###...####...###.....
......####.####.####......
.......############.......
.........########.........
............##............
............##............
...........####...........
............##............
............##............
............##............
""".split()


def trieste(u, v):
    """The white halberd on red."""
    return 'Smalto' if stemma[min(15,int(16*(1.08*v-.04)))][min(25,int(26*u))] == '#' and .04 < v < .96 else 'Rosso'


def europa(u, v):
    return 'Giallo' if .1 < (1.5*(u-.5))**2+(v-.5)**2 < .17 and (int(18*u)+int(12*v))%2 else 'Blu'


def bandiera(label, x, d, z, width, campo, rot=0., cols=24, rows=16):
    """A flag in the breeze. campo gives the colour of every part of the cloth."""
    b = city_parts()
    vertices = []
    for i in range(cols+1):
        u = i/cols
        for j in range(rows+1):
            v = j/rows
            curl = sin(u*8.3+.692*v)+.26*sin(u*15.1-v*1.324)
            vertices.append((width*(.942+.024*curl)*u,.138*width*u*curl,-width*(v*2/3+u*(.104+.082*curl))))
    tinte = {}
    for i in range(cols):
        for j in range(rows):
            t = i*(rows+1)+j
            tinte.setdefault(campo((i+.5)/cols,(j+.5)/rows),[]).append((t,t+1,t+rows+2,t+rows+1))
    for tint,faces in tinte.items():
        used = sorted(set(v for quad in faces for v in quad))
        local = {v:i for i,v in enumerate(used)}
        b.add([vertices[i] for i in used],[tuple(local[k] for k in quad) for quad in faces],tint)
    b.draw(label,x,d,z,rot)['breeze'] = 1.


def pili(rng):
    """The two flagstaffs in front of the quay, on carved bases with bronze soldiers and sailors."""
    for u,colori in ((-2.6,italia),(2.6,trieste)):
        f = telaio(piazza,'Pili portabandiera',u,-12.55)
        for r,z in ((.44,.08),(.36,.16)):
            f.box(0.,0.,z-.04,2*r,2*r,.08,'Istria')
        tornio(f,[(.16,.24),(.2,.2),(.8,.17),(.84,.23),(.92,.23)],'Istria',8)
        for i in range(3):
            a = -pi/2+2*pi*i/3
            statua(f.child(.24*cos(a),.24*sin(a),.18),.46,'Bronzo')
        f.tube((0.,0.,.9),(0.,0.,5.4),.045,'Smalto',.02,n=7)
        f.lump(0.,0.,5.46,.06,.06,.07,'Oro',n=7)
        bandiera('Bandiere',*posto(piazza,u,-12.55),5.34,1.3,colori,radians(-4.),26,16)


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


def seduto(f, h, giacca, rng):
    """One of the crew on the rail, legs over the side."""
    f.tube((0.,0.,0.),(0.,.02*h,.42*h),.13*h,giacca,.15*h,n=6)
    f.lump(0.,.01*h,.58*h,.085*h,.09*h,.11*h,rng.choice(('Pelle','Pelle','Pelle scura')),n=6)
    f.tube((0.,.02*h,.6*h),(0.,.02*h,.71*h),.1*h,rng.choice(('Capelli','Smalto','Rosso','Blu notte')),.05*h,n=6)
    for s in (-1,1):
        f.tube((s*.07*h,-.02*h,.05*h),(s*.08*h,-.3*h,.02*h),.06*h,'Blu notte',n=4)
        f.tube((s*.15*h,0.,.38*h),(s*.13*h,-.2*h,.2*h),.045*h,giacca,n=4)


def yacht(f, l, tinta, rng, vento=1., taglio='fascia', scafo_='Smalto', spi=None):
    """A racing yacht of the Barcolana, heeled a little, with her crew on the rail. vento is the side the sails fill to."""
    stazioni = ((-.5,.62,1.),(-.43,.78,.95),(-.32,.92,.9),(-.18,1.,.87),(-.02,1.,.87),(.12,.92,.9),(.25,.75,.94),(.35,.54,.99),(.43,.31,1.04),(.49,.1,1.09),(.515,.008,1.11))
    alto, largo = .1*l, .145*l
    righe = ((.12,-.6),(.78,-.12),(.92,.1),(.96,.24),(1.,.78),(1.02,.9),(.99,1.))
    toni_ = ('Carena','Carena',tinta,scafo_,scafo_,tinta)
    def punto(i, j, s):
        u, k, h = stazioni[i]
        a, z = righe[j]
        return (u+.012*(z > .5)*(i == 0))*l, s*largo*k*a, alto*z*(h if z > 0 else 1.)
    n = len(stazioni)
    for s in (-1,1):
        for i in range(n-1):
            for j in range(len(righe)-1):
                q = [punto(i,j,s),punto(i+1,j,s),punto(i+1,j+1,s),punto(i,j+1,s)]
                f.face(q if s < 0 else q[::-1],toni_[j])
    f.face([punto(0,j,1) for j in range(len(righe))]+[punto(0,j,-1) for j in range(len(righe))][::-1],scafo_)
    top = len(righe)-1
    for i in range(n-1):
        f.face([punto(i,top,-1),punto(i+1,top,-1),punto(i+1,top,1),punto(i,top,1)],'Tavolato')
    ponte_ = .9*alto
    # Cockpit, wheel, winches and the low cabin.
    f.box(-.29*l,0.,ponte_+.008*l,.24*l,.125*l,.02*l,'Legno')
    for s in (-1,1):
        f.box(-.28*l,s*.078*l,ponte_+.018*l,.27*l,.022*l,.036*l,'Smalto')
        for u in (-.2,-.3):
            f.tube((u*l,s*.078*l,ponte_+.036*l),(u*l,s*.078*l,ponte_+.052*l),.011*l,'Inox',n=7)
    f.line([(-.385*l,.034*l*cos(pi*i/5),ponte_+.056*l+.034*l*sin(pi*i/5)) for i in range(11)],.004*l,'Ghisa',n=3)
    f.box(-.38*l,0.,ponte_+.03*l,.018*l,.02*l,.05*l,'Smalto')
    low = [(-.15*l,-.082*l),(.17*l,-.066*l),(.26*l,-.03*l),(.26*l,.03*l),(.17*l,.066*l),(-.15*l,.082*l)]
    up = [(-.145*l,-.066*l),(.13*l,-.052*l),(.19*l,-.022*l),(.19*l,.022*l),(.13*l,.052*l),(-.145*l,.066*l)]
    z0, z1 = .84*alto, ponte_+.05*l
    for k in range(6):
        m = (k+1)%6
        f.face([(*low[k],z0),(*low[m],z0),(*up[m],z1),(*up[k],z1)],'Smalto')
    f.face([(*p,z1) for p in up],'Smalto')
    for s in (-1,1):
        def fianco(x, t):
            a = (x+.15*l)/(.32*l)
            return x, s*((.082-.016*a)*(1.-t)+(.066-.014*a)*t)*l+s*.0025*l, z0+(z1-z0)*t
        q = [fianco(-.12*l,.46),fianco(.13*l,.5),fianco(.12*l,.82),fianco(-.12*l,.82)]
        f.face(q if s < 0 else q[::-1],'Cristallo')
    f.box(.04*l,0.,z1+.004*l,.05*l,.05*l,.008*l,'Volta di vetro')
    # Rail, mast and standing rigging.
    for s in (-1,1):
        p = [punto(i,top,s) for i in range(0,n-1)]
        f.line([(x,.94*y,z+.055*l) for x,y,z in p],.0024*l,'Inox',n=3)
        for x,y,z in p[::1]:
            f.tube((x,.94*y,z-.005*l),(x,.94*y,z+.055*l),.0028*l,'Inox',n=3)
    mx, mz = .07*l, 1.27*l
    f.tube((mx,0.,.5*alto),(mx,0.,mz),.0115*l,'Inox',.007*l,n=6)
    # Barcolana by Night. Each crew lights the sails from the boom and the
    # foredeck. The wash also picks up the seams and the curve of the spinnaker.
    f.tube((mx,0.,mz),(mx,0.,mz+.026*l),.012*l,'Lampadina',n=6)
    f.tube((-.49*l,0.,.1*l),(-.49*l,0.,.136*l),.012*l,'Lampada',n=6)
    for x,kelvin in ((-.23,'ffe1a6'),(.32,'c0eaff')):
        f.light('Barcolana • vele',(x*l,-.145*vento*l,.2*l),.54*l*l,.07*l,kelvin,
                (.66*x*l,.05*vento*l,.59*l))
    if l >= 2.5:
        # The little streak of colour above the main is a wind indicator.
        f.tube((mx,0.,mz+.02*l),(mx,0.,mz+.092*l),.003*l,'Ghisa',n=4)
        f.face([(mx,0.,mz+.09*l),(mx-.155*l,-.04*l,mz+.052*l),(mx,0.,mz+.034*l)],tinta)
    for h,w in ((.52,.085),(.86,.06)):
        f.tube((mx,-w*l,h*l),(mx,w*l,h*l),.0035*l,'Inox',n=4)
    for s in (-1,1):
        f.line([(mx-.01*l,s*.138*l,.9*alto),(mx,s*.085*l,.52*l),(mx,s*.06*l,.86*l),(mx,0.,1.2*l)],.002*l,'Ghisa',n=3)
    f.tube((.5*l,0.,1.05*alto),(mx,0.,1.2*l),.0022*l,'Ghisa',n=3)
    f.tube((-.49*l,0.,.95*alto),(mx,0.,1.265*l),.0022*l,'Ghisa',n=3)
    apre = .1*vento
    f.tube((mx,0.,.235*l),(-.37*l,apre*l,.245*l),.0095*l,'Inox',n=6)
    f.line([(-.3*l,apre*.8*l,.24*l),(-.27*l,0.,ponte_+.03*l)],.0025*l,'Smalto',n=3)
    # Mainsail and headsail, with a full belly and seams across the cloth.
    def tela(j, m, i):
        t = (j+.5)/m
        if taglio == 'fascia':
            return tinta if .2 < t < .4 else 'Vela'
        if taglio == 'testa':
            return tinta if t > .68 else 'Vela'
        if taglio == 'strisce':
            return tinta if j%4 == 1 else 'Vela'
        return 'Vela grigia' if taglio == 'carbonio' else 'Vela'
    def stendi(a0, a1, b0, b1, pancia, m, k, balza):
        """Cloth between the luff a0-a1 and the leech b0-b1."""
        def at(i, j):
            u, t = i/k, j/m
            p = [a0[c]+(a1[c]-a0[c])*t for c in range(3)]
            q = [b0[c]+(b1[c]-b0[c])*t for c in range(3)]
            q[0] -= balza*l*sin(pi*t)
            belly = vento*pancia*l*sin(pi*u**.8)*(1.-t)**.55*(.35+.65*min(1.,3.*t+.3))
            return p[0]+(q[0]-p[0])*u, p[1]+(q[1]-p[1])*u+belly, p[2]+(q[2]-p[2])*u
        grid = [[at(i,j) for i in range(k+1)] for j in range(m+1)]
        for j in range(m):
            for i in range(k):
                f.face([grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]],tela(j,m,i))
            if j and j%2 == 0:
                f.line(grid[j][::2],.0016*l,'Cucitura',n=3)
    stendi((mx-.012*l,0.,.26*l),(mx-.008*l,0.,1.25*l),(-.36*l,apre*l,.262*l),(mx-.05*l,apre*.1*l,1.245*l),.07,14,8,.05)
    if spi:
        m, k = 14, 12
        grid = [[(mx+(.05+.5*sin(pi*(.06+.86*t))*(1.-.42*(2.*i/k-1.)**2))*l,vento*((i/k-.42)*.9*sin(pi*(.17+.66*(1.-t)))+.04)*l,(.16+1.04*t-.03*(2.*i/k-1.)**2)*l) for i in range(k+1)] for t in [j/m for j in range(m+1)]]
        for j in range(m):
            for i in range(k):
                f.face([grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]],spi(i/k,j/m))
        f.tube((mx,0.,.26*l),grid[0][0],.006*l,'Inox',n=5)
        for i in (0,k):
            f.line([grid[0][i],(-.4*l,vento*.06*l*(1 if i else -1),ponte_+.04*l)],.0018*l,'Smalto',n=3)
    else:
        stendi((.485*l,0.,.15*l),(mx+.045*l,0.,1.13*l),(-.03*l,vento*.115*l,.17*l),(mx+.03*l,vento*.01*l,1.125*l),.075,13,7,.015)
    # Crew: most sit on the high side, one steers.
    giacche = rng.sample(('Rosso','Giallo','Blu','Turchese','Arancio','Smalto','Blu notte','Verde'),3)
    for i in range(4):
        x = (-.19+.085*i)*l
        seduto(f.child(x,-vento*.128*l,.88*alto,0. if vento > 0 else 180.),.1*l,giacche[i%3],rng)
    persona(f.child(-.42*l,.01*l,ponte_,90.),rng,.105*l)
    persona(f.child(-.31*l,vento*.03*l,ponte_+.01*l,-60.),rng,.1*l)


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


# --- People, lamps and cars ----------------------------------------------------------------------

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


vernici = ('Smalto','Smalto','Smalto','Zinco','Rosso','Blu','Blu notte','Pietra grigia','Giallo','Celeste')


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


def autobus(f, l=2.):
    """A town bus, nose towards +x."""
    f.box(0.,0.,.19,l,.42,.26,'Blu')
    f.box(0.,0.,.42,l-.018,.407,.22,'Smalto')
    f.box(0.,0.,.42,l*.94,.428,.15,'Cristallo')
    f.box(l*.5,0.,.38,.012,.36,.24,'Cristallo')
    for i in range(1,7):
        f.box(l*(i/7-.5),0.,.42,.035,.434,.16,'Smalto')
    f.box(0.,0.,.55,l*.9,.34,.05,'Smalto')
    f.box(l*.4,0.,.6,.3,.26,.05,'Zinco')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.16,.09),(u*l,s*.22,.09),.09,'Gomma',n=8)
    for s in (-1,1):
        f.box(.5*l,s*.15,.17,.014,.08,.04,'Lampadina')
        f.box(-.5*l,s*.17,.18,.014,.07,.05,'Rossa di via')


def ombrellone(f, r, tela, h=.5, tavolo=True):
    f.tube((0.,0.,0.),(0.,0.,h+.12),.012,'Legno',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a),r*sin(a),h),(r*cos(b),r*sin(b),h),(0.,0.,h+.13)],tela if i%2 or tela == 'Smalto' else 'Smalto')
    if tavolo:
        f.tube((0.,0.,.14),(0.,0.,.16),.12,'Inox',n=8)
        for i in range(3):
            a = 2.1*i+.4
            x, d = .21*cos(a), .21*sin(a)
            f.box(x,d,.075,.08,.08,.02,'Legno')
            f.box(x*1.2,d*1.2,.14,.06+.02*abs(sin(a)),.06+.02*abs(cos(a)),.13,'Legno')


# --- Planting --------------------------------------------------------------------------------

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


# --- The quarter round the Canal Grande ----------------------------------------------------------

def cupola(f, x, d, z, r, h, mat, costole=0, tamburo=0., finestre=0, trim='Istria', pietra='Istria', lanterna=.3, croce=True, n=20):
    """A dome on a drum, with ribs and a lantern."""
    if tamburo:
        tornio(f,[(z,1.02*r),(z+.06*tamburo,1.02*r),(z+.08*tamburo,.95*r),(z+.86*tamburo,.95*r),(z+.9*tamburo,1.08*r),(z+tamburo,1.08*r)],pietra,n,x=x,d=d)
        for i in range(finestre):
            a = 2*pi*(i+.5)/finestre
            if sin(a) > .3:
                continue
            g = f.child(x+.955*r*cos(a),d+.955*r*sin(a),z+.2*tamburo,degrees(a)+90.)
            arco(g,.3*r,.36*tamburo,.12*r,.03,trim,vetri[(i*3)%6],n=5)
    z += tamburo
    profilo = [(z+h*sin(pi*.5*t),r*cos(pi*.5*t)) for t in (0.,.14,.28,.42,.56,.7,.82,.92)]
    tornio(f,profilo,mat,n,x=x,d=d)
    for i in range(costole):
        a = 2*pi*i/costole
        if sin(a) > .5:
            continue
        f.line([(x+1.01*q*cos(a),d+1.01*q*sin(a),k) for k,q in profilo],.028*r+.008,trim,n=4)
    top = z+h*.985
    if lanterna:
        q = lanterna*r
        tornio(f,[(top-.02,1.2*q),(top+.1*q,1.2*q),(top+.14*q,.8*q),(top+1.5*q,.8*q),(top+1.6*q,1.1*q),(top+1.7*q,1.1*q),(top+2.4*q,.5*q),(top+2.9*q,.06*q)],pietra,10,x=x,d=d)
        top += 2.9*q
    if croce:
        f.tube((x,d,top),(x,d,top+.34*r),.022*r+.006,'Oro',n=4)
        f.box(x,d,top+.24*r,.18*r,.02,.03*r,'Oro')
    return top


def carciotti(rng):
    """Palazzo Carciotti: six columns, a balustrade with statues, and the green dome with the eagle."""
    f = telaio(rive,'Palazzo Carciotti',-5.4,3.3)
    piani = [('portico',.88),('nobile',.92),('piano',.84),('attico',.5)]
    z, trim = quote(piani), 'Istria'
    loop = rettangolo(3.1,5.6)
    alto = palazzo(f,loop,piani,rng,'Intonaco avorio',base='Bugnato chiaro',assi={0:5},gronda=(.2,.17),tegola=coppi[1],pendenza=.3,camini=2)
    f.box(0.,-.16,z[1]-.03,2.36,.34,.1,trim)
    for i in range(6):
        colonna(f,(i-2.5)*.42,-.18,z[1]+.02,z[3]-z[1]-.12,.066,trim)
    f.box(0.,-.15,z[3]-.03,2.36,.32,.14,trim)
    balaustra(f,(-1.5,-.06),(1.5,-.06),alto,.26,trim)
    for i in range(6):
        statua(f.child((i-2.5)*.42,-.06,alto+.26),.52,trim,i%2)
    f.box(0.,1.2,alto+.25,1.9,1.8,.6,'Istria')
    top = cupola(f,0.,1.3,alto+.5,.86,.84,'Rame',16,.4,10,lanterna=0,croce=False)
    # The eagle of Napoleon on a globe.
    f.lump(0.,1.3,top+.06,.1,.1,.1,'Oro',n=8)
    f.lump(0.,1.3,top+.26,.07,.09,.13,'Bronzo verde',n=6)
    f.lump(0.,1.22,top+.42,.045,.06,.05,'Bronzo verde',n=6)
    for s in (-1,1):
        f.prism([(s*.04,top+.18),(s*.3,top+.36),(s*.26,top+.46),(s*.04,top+.38)][::s],1.28,.03,'Bronzo verde')
    faro(f,'Carciotti • luce',(0.,-2.4,2.2),66.,.45,(0.,0.,1.8))


def san_nicolo(rng):
    """The church of the Greeks: a plain white front between two small towers."""
    f = telaio(rive,'San Nicolò dei Greci',-2.62,3.3)
    muri, trim = 'Istria', 'Istria'
    loop = rettangolo(1.8,4.6)
    prisma(f,loop,-.4,2.5,muri)
    segna([mondo(f,*p) for p in loop],3.)
    tetto(f,loop,2.5,.42,{0},coppi[0],.06)
    g = f.child(0.,-.04,0.)
    for i in range(4):
        x = (-.8,-.34,.34,.8)[i]
        g.box(x,-.02,1.2,.13,.07,2.3,trim)
        g.box(x,-.04,2.33,.19,.11,.09,trim)
    arco(g.child(0.,-.01,.06),.4,.62,.2,.06,trim,'Porta',n=8)
    for x in (-.57,.57):
        arco(g.child(x,-.01,.4),.18,.4,.09,.04,trim,vetri[3],n=6)
        arco(g.child(x,-.01,1.35),.18,.4,.09,.04,trim,vetri[4],n=6)
    g.tube((0.,.02,1.62),(0.,-.03,1.62),.27,trim,n=16)
    g.tube((0.,-.03,1.62),(0.,-.04,1.62),.2,vetri[5],n=16)
    g.box(0.,-.03,2.46,1.94,.16,.13,trim)
    frontone(g,1.02,2.52,.3,0.,.4,trim)
    for s in (-1,1):
        t = f.child(s*.62,.32,2.5)
        t.box(0.,0.,.28,.56,.56,.6,muri)
        t.box(0.,0.,.6,.64,.64,.06,trim)
        t.box(0.,0.,.95,.48,.48,.66,muri)
        for k in range(4):
            h = t.child(0.,0.,0.,90.*k).child(0.,-.24,.68)
            arco(h,.2,.34,.1,.035,trim,'Ombra',n=6)
        t.box(0.,0.,1.3,.6,.6,.07,trim)
        cupola(t,0.,0.,1.33,.24,.26,'Piombo',0,lanterna=.3,n=10)
    faro(f,'San Nicolò • luce',(0.,-2.2,2.2),52.,.35,(0.,0.,1.7))


def grattacielo_rosso(rng):
    """The red tower at the mouth of the canal."""
    f = telaio(rive,'Grattacielo rosso',-11.4,3.3)
    trim = 'Istria'
    loop = rettangolo(2.1,2.3)
    piani = [('portico',.9),('semplice',.62),('semplice',.62),('semplice',.62),('semplice',.62),('semplice',.62),('loggia',.8)]
    z = quote(piani)
    prisma(f,loop,-.4,.9,'Bugnato')
    prisma(f,loop,.9,z[-1],'Mattone')
    g = fronte(f,loop[0],loop[1],piani,rng,assi=4,gronda=0.,fasce=False)
    fronte(f,loop[1],loop[2],piani,rng,assi=4,gronda=0.,fasce=False)
    for h in (.9,z[3],z[6]):
        g.box(0.,-.03,h,2.16,.1,.08,trim)
    bugne(g,2.1,.94,z[-1]-.1,trim)
    cornicione(f,loop,z[-1],trim,.22,.2)
    ali = rettangolo(1.6,1.8,0.,.25)
    prisma(f,ali,z[-1],z[-1]+.5,'Mattone')
    g = f.child(0.,.25,z[-1])
    for i in range(4):
        finestra(g,(i-1.5)*.36,.12,.17,.26,rng,None,trim)
    cornicione(f,ali,z[-1]+.62,trim,.16,.13)
    tetto(f,ali,z[-1]+.62,.5,mat=coppi[0],gronda=.08)
    for s in (-1,1):
        tornio(f.child(s*.86,.16,z[-1]),[(0.,.11),(.2,.1),(.24,.14),(.3,.14),(.6,0.)],trim,8)
    segna([mondo(f,*p) for p in loop],z[-1]+.6)
    faro(f,'Grattacielo rosso • luce',(.2,-2.4,2.6),70.,.4,(0.,0.,2.6))


def teatro_verdi(rng):
    f = telaio(rive,'Teatro Verdi',-1.75,8.7)
    piani = [('portico',.92),('nobile',.95),('piano',.8)]
    loop = rettangolo(2.7,4.6)
    alto = palazzo(f,loop,piani,rng,'Intonaco paglia',base='Bugnato chiaro',assi={0:5},pilastri=(1,3),tegola=coppi[3],pendenza=.36,camini=0)
    f.box(0.,.3,alto+.2,1.3,.4,.4,'Istria')
    frontone(f,1.3,alto+.4,.3,.1,.3,'Istria')
    for s in (-1,1):
        statua(f.child(s*.3,.2,alto+.42),.5,'Istria',1)


def tergesteo(rng):
    """The gallery with its cross of glass."""
    f = telaio(rive,'Tergesteo',-.05,14.5)
    piani = [('bottega',.9),('nobile',.9),('piano',.8),('semplice',.7)]
    loop = rettangolo(2.9,4.6)
    alto = palazzo(f,loop,piani,rng,'Intonaco perla',tegola=coppi[2],pendenza=.3,camini=2)
    for w,l,giro in ((.62,3.3,0.),(.62,2.1,90.)):
        r, half = .5*w, .5*l
        g = f.child(0.,2.3,alto+.3,giro)
        arc = [(r*cos(pi*i/6),r*sin(pi*i/6)) for i in range(7)]
        for (p,q),(u,v) in zip(arc,arc[1:]):
            g.face([(p,-half,q),(p,half,q),(u,half,v),(u,-half,v)],'Volta di vetro')
        for e in (-1,1):
            g.face([(p,e*half,q) for p,q in arc][::-e],'Volta di vetro')
        g.box(0.,0.,-.1,w+.12,l+.12,.26,'Istria')
        n = round(l/.36)
        for i in range(n+1):
            q = half*(2*i/n-1)
            g.line([(1.01*p,q,1.01*k) for p,k in arc],.016,'Smalto',n=4)


def ponte(name, v, largo, freccia, rng, ferro=False):
    """A bridge across the canal at v metres from the mouth."""
    f = telaio(rive,name,(canale[0]+canale[1])*.5,v)
    w = canale[1]-canale[0]+.5
    def z(x):
        return freccia*(1.-(2.*x/w)**2)
    n = 10
    xs = [w*(i/n-.5) for i in range(n+1)]
    for a,b in zip(xs,xs[1:]):
        f.face([(a,0.,z(a)),(b,0.,z(b)),(b,largo,z(b)),(a,largo,z(a))],'Tavolato' if ferro else 'Masegni')
        for d,s in ((0.,1),(largo,-1)):
            t = .1 if ferro else .16
            f.face([(a,d,z(a)-t),(b,d,z(b)-t),(b,d,z(b)),(a,d,z(a))][::s],'Zinco' if ferro else 'Istria')
        f.face([(a,0.,z(a)-.12),(a,largo,z(a)-.12),(b,largo,z(b)-.12),(b,0.,z(b)-.12)],'Ombra')
    for d in (.03,largo-.03):
        if ferro:
            f.line([(x,d,z(x)+.24) for x in xs],.013,'Inox',n=4)
            for x in xs:
                f.tube((x,d,z(x)),(x,d,z(x)+.24),.01,'Inox',n=4)
        else:
            for a,b in zip(xs,xs[1:]):
                f.beam((a,d,z(a)+.2),(b,d,z(b)+.2),.045,.06,'Istria')
                for k in (.25,.75):
                    f.box(a+(b-a)*k,d,z(a+(b-a)*k)+.1,.05,.04,.18,'Istria')


def canal_grande(rng):
    """The canal between its quays, full of small boats, with the church of Sant'Antonio at the head."""
    a, b, fine = canale
    f = telaio(rive,'Quay • paving • canale')
    for u0,u1 in ((a-.68,a),(b,b+.68)):
        f.face([(u0,0.,.006),(u1,0.,.006),(u1,fine+.7,.006),(u0,fine+.7,.006)],'Masegni')
    f.face([(a,fine,.006),(b,fine,.006),(b,fine+.7,.006),(a,fine+.7,.006)],'Masegni')
    g = telaio(rive,'Quay coping')
    for u,s in ((a,1),(b,-1)):
        g.box(u-s*.07,fine*.5,.02,.16,fine,.06,'Istria')
    g.box((a+b)*.5,fine+.07,.02,b-a,.16,.06,'Istria')
    g = telaio(rive,'Sponde del canale')
    for h0,h1,mat in ((mare-.6,mare+.13,'Banchina bagnata'),(mare+.13,0.,'Banchina')):
        g.face([(a,0.,h0),(a,fine,h0),(a,fine,h1),(a,0.,h1)][::-1],mat)
        g.face([(b,0.,h0),(b,fine,h0),(b,fine,h1),(b,0.,h1)],mat)
        g.face([(a,fine,h0),(b,fine,h0),(b,fine,h1),(a,fine,h1)],mat)
    def onda(i, j):
        u, v = a-.02+(b-a+.04)*i/16., -.4+(fine+.4)*j/130.
        x, d = posto(rive,u,v)
        return xyz(x,d,mare+.006*sin(4.1*x+3.3*d)+.005*sin(7.3*d-2.1*x))
    ob = grid_mesh('Canal Grande',16,130,onda,'Fjord')
    for label,value in (('Riva',.4),('Seta',.42)):
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',[value]*(17*131))
    ponte('Ponte Rosso',12.6,1.1,.2,rng)
    ponte('Passaggio Joyce',19.,.46,.26,rng,True)
    # Boats moored along both quays, their bows to the wall.
    for u,s in ((a,1),(b,-1)):
        v = 3.9
        while v < fine-.8:
            l = rng.uniform(.8,1.15)
            if not (11.9 < v < 14.3 or 18.5 < v < 19.9):
                h = telaio(rive,'Barche del canale',u+s*(.09+.2*l),v,mare+.02,90.+rng.uniform(-6.,6.))
                tono = rng.choice(('Smalto','Smalto','Blu','Celeste','Verde','Rosso','Legno','Turchese'))
                if rng.random() < .6:
                    gozzo(h,l*.82,tono,rng)
                else:
                    motoscafo(h,l*.82,tono)
            v += l+.18


def sant_antonio(rng):
    """Sant'Antonio Nuovo at the head of the canal: six Ionic columns, an attic with six saints, and a flat dome."""
    f = ridotto(telaio(rive,'Sant Antonio Nuovo',(canale[0]+canale[1])*.5,27.),.82)
    trim, muri = 'Istria', 'Intonaco avorio'
    for i in range(5):
        f.box(0.,-.62-.09*(4-i)+.3,.03+.06*i,3.6+.18*(4-i),.6+.18*(4-i),.06,trim)
    corpo = rettangolo(4.,5.2,0.,.5)
    prisma(f,corpo,-.4,3.1,muri)
    segna([mondo(f,*p) for p in corpo],3.6)
    for i in range(6):
        colonna(f,(i-2.5)*.6,-.28,.3,2.05,.125,trim)
    g = f.child(0.,.5,.3)
    arco(g,.5,1.05,.12,.07,trim,'Porta',n=8)
    for x in (-1.2,1.2):
        arco(g.child(x,0.,.2),.32,.66,.16,.05,trim,vetri[4],n=6)
    f.box(0.,.1,2.46,3.5,1.1,.26,trim)
    f.box(0.,.06,2.62,3.7,1.28,.1,trim)
    f.box(0.,.12,2.92,3.4,.96,.52,muri)
    f.box(0.,.12,3.2,3.6,1.1,.09,trim)
    for i in range(6):
        g = f.child((i-2.5)*.6,-.34,2.67)
        g.box(0.,0.,.06,.2,.2,.12,trim)
        statua(g.child(0.,0.,.1),.62,trim,i%2)
    tetto(f,anello(corpo,.05),3.1,.2,mat='Piombo',gronda=.05)
    f.box(0.,3.,3.4,3.2,3.2,.7,muri)
    cupola(f,0.,3.,3.7,1.5,.86,'Zinco',16,.42,14,lanterna=.2)
    faro(f,'Sant Antonio • luce',(0.,-2.4,.3),80.,.4,(0.,0.,2.2))


def san_spiridione(rng):
    """The Serbian church: five blue domes over walls with golden mosaics."""
    f = telaio(rive,'San Spiridione',1.2,22.6)
    trim, muri = 'Istria', 'Calce'
    navata, croce = rettangolo(2.5,3.6), rettangolo(3.4,1.7,0.,.95)
    for loop,h in ((navata,2.7),(croce,2.7)):
        prisma(f,loop,-.4,h,muri)
        cornicione(f,loop,h+.02,trim,.18,.12)
        tetto(f,loop,h,.22,mat='Cupola azzurra',gronda=.02)
    segna([mondo(f,*p) for p in croce],3.2)
    # A round gable with a mosaic on the front.
    g = f.child(0.,-.05,0.)
    g.prism([(.86*cos(pi*i/10),2.62+.7*sin(pi*i/10)) for i in range(11)],-.02,.3,trim)
    g.prism([(.7*cos(pi*i/10),2.66+.56*sin(pi*i/10)) for i in range(11)],-.035,.02,'Mosaico')
    for i in range(5):
        g.box((i-2)*.24,-.045,2.84+.08*(2-abs(i-2)),.09,.02,.3,('Blu','Rosso','Smalto','Verde scuro','Blu')[i])
    for x in (-.7,0.,.7):
        arco(g.child(x,0.,1.3),.34,.6,.17,.05,trim,vetri[5],n=8)
        arco(g.child(x,0.,.1),.36,.55,.18,.05,trim,'Porta',n=8)
    for x,d in ((-1.,.36),(1.,.36),(-1.,3.2),(1.,3.2)):
        f.box(x,d,2.95,.74,.74,.7,muri)
        f.box(x,d,3.3,.84,.84,.08,trim)
        top = cupola(f,x,d,3.34,.33,.38,'Cupola azzurra',8,.52,8,lanterna=.22,n=16)
    f.box(0.,1.8,3.1,1.9,1.9,.6,muri)
    cupola(f,0.,1.8,3.3,.86,.94,'Cupola azzurra',14,.74,14,lanterna=.24,n=24)
    faro(f,'San Spiridione • luce',(-1.6,-1.7,3.1),60.,.4,(0.,1.4,4.2))


# --- Quays and piers -------------------------------------------------------------------------

molo = (-7.3,-12.75), (-7.,-33.2), .86          # Molo Audace: root, tip, half its width
bersaglieri = 13.4, 1.62, 18.6                  # the pier of the maritime station: middle, half its width and length, in the square's frame


def asse_rive(x,d):
    return (x-rive[0])*cos(radians(rive[2]))+(d-rive[1])*sin(radians(rive[2]))


def sul_canale(x, d, gioco=0.):
    """Whether a point of the shore lies at the mouth of the canal."""
    u = asse_rive(x,d)
    return canale[0]-gioco < u < canale[1]+gioco


def rive_e_strada(rng):
    """The quay, a promenade, the road along it and the pavement in front of the palaces."""
    f = Frame('Quay • paving • rive')
    strisce = (('Quay • paving • rive',.32,1.25,0.,'Masegni'),('Road bed',1.31,3.02,-.05,'Asfalto'),('Quay • paving • rive',3.08,3.5,0.,'Marciapiede'),
              ('Road bed',.3,3.5,-.09,'Asfalto'))
    for a,b in zip(banchina,banchina[1:]):
        for name,r0,r1,z,mat in strisce:
            g = Frame(name)
            p, q, r, s = accanto(a,r0), accanto(b,r0), accanto(b,r1), accanto(a,r1)
            g.face([(*p,z+.008),(*q,z+.008),(*r,z+.008),(*s,z+.008)],mat)
        g = Frame('Quay coping')
        p, q, r, s = accanto(a,0.), accanto(b,0.), accanto(b,.32), accanto(a,.32)
        g.face([(*p,.02),(*q,.02),(*r,.02),(*s,.02)],'Istria')
        for k in (1.31,3.08):
            p, q, r, s = accanto(a,k-.06), accanto(b,k-.06), accanto(b,k), accanto(a,k)
            g.face([(*p,.03),(*q,.03),(*r,.03),(*s,.03)],'Istria')
            low, high = (r,s) if k < 2. else (p,q)
            g.face([(*(q if k > 2. else s),.03),(*(p if k > 2. else r),.03),(*(p if k > 2. else r),-.06),(*(q if k > 2. else s),-.06)],'Istria')
        g = Frame('Banchina • muro')
        p, q = accanto(a,0.), accanto(b,0.)
        # End the wall at the actual abutments. Testing the midpoint of a
        # paving slab can leave a sliver of sky between the quay and canal.
        edges = [p]+[posto(rive,u,0.) for u in canale[:2] if asse_rive(*p)+1e-6 < u < asse_rive(*q)-1e-6]+[q]
        for left,right in zip(edges,edges[1:]):
            if sul_canale((left[0]+right[0])*.5,(left[1]+right[1])*.5):
                g.face([(*left,-.2),(*right,-.2),(*right,.02),(*left,.02)],'Istria')
                continue
            g.face([(*left,mare-.9),(*right,mare-.9),(*right,mare+.13),(*left,mare+.13)],'Banchina bagnata')
            g.face([(*left,mare+.13),(*right,mare+.13),(*right,.02),(*left,.02)],'Banchina')
    # The flat bridge that carries the road over the canal.
    f = telaio(rive,'Ponte Verde')
    a, b, _ = canale
    f.face([(a-.1,.0,-.2),(b+.1,.0,-.2),(b+.1,3.2,-.2),(a-.1,3.2,-.2)][::-1],'Ombra')
    f.face([(b+.1,3.2,-.2),(a-.1,3.2,-.2),(a-.1,3.2,.02),(b+.1,3.2,.02)],'Istria')
    balaustra(f,(a-.2,.06),(b+.2,.06),.02,.26,'Istria')
    for i in range(12):
        f.box(a+(b-a)*(i+.5)/12,-.02,-.1,.1,.06,.16,'Pietra grigia')
    # Dashes on the road, crossings, bollards for the ships.
    g = Frame('Segnaletica')
    for i,p in enumerate(banchina[::2]):
        q, r = accanto(p,2.13), accanto(p,2.17)
        c, s = .16*cos(p[2]), .16*sin(p[2])
        g.face([(q[0]-c,q[1]-s,-.038),(q[0]+c,q[1]+s,-.038),(r[0]+c,r[1]+s,-.038),(r[0]-c,r[1]-s,-.038)],'Smalto')
    h = telaio(piazza,'Segnaletica')
    for u0 in (-3.9,2.7):
        for i in range(8):
            h.face([(u0+.17*i,-15.08,-.036),(u0+.17*i+.09,-15.08,-.036),(u0+.17*i+.09,-13.42,-.036),(u0+.17*i,-13.42,-.036)],'Smalto')
    b = Frame('Bitte')
    for p in banchina[2::5]:
        x, d = accanto(p,.2)
        if abs(x-molo[0][0]) > 1.4 and not sul_canale(x,d,.4):
            tornio(b,[(.02,.07),(.1,.05),(.15,.085),(.19,.07)],'Ghisa',8,x=x,d=d)


def scala_reale(rng):
    """The steps down to the water in front of the square, with the bronze seamstresses and the soldiers with a flag."""
    f = telaio(piazza,'Scala Reale',0.,-16.4)
    n = 7
    for i in range(n):
        z = .02-(i+1)*.12
        f.box(0.,-.1-.19*i,(z+mare-.6)*.5,3.3,.19,z-mare+.6,'Pietra grigia')
        f.box(0.,-.1-.19*i,z-.012,3.34,.24,.045,'Istria')
    for s in (-1,1):
        f.box(s*1.82,-.68,(mare-.6+.1)*.5,.32,1.45,.1-mare+.6,'Banchina')
        f.box(s*1.82,-.68,.12,.4,1.56,.08,'Istria')
        lampione(f.child(s*1.82,-1.2,.16),1.15,2)
    g = f.child(-1.15,.34,.02,25.)
    g.box(0.,0.,.09,.6,.2,.18,'Istria')
    for x in (-.17,.17):
        k = g.child(x,-.03,.12)
        k.tube((0.,0.,.06),(0.,0.,.27),.07,'Bronzo verde',.055,n=6)
        k.lump(0.,0.,.32,.045,.045,.05,'Bronzo verde',n=6)
        k.tube((0.,-.02,.08),(0.,-.2,.02),.05,'Bronzo verde',n=5)
    g = f.child(1.15,.4,.02,-15.)
    for x in (-.14,.14):
        statua(g.child(x,0.,0.),.44,'Bronzo verde',1)
    g.tube((.2,0.,0.),(.12,0.,.8),.012,'Bronzo verde',n=4)


def pavimenta_molo(f, l, half):
    """Slabs, coping and walls of a pier that runs from the origin of f towards -d."""
    f.face([(-half+.2,-l+.2,.012),(half-.2,-l+.2,.012),(half-.2,.4,.012),(-half+.2,.4,.012)],'Masegni')
    c = f.child(name='Quay coping')
    for s in (-1,1):
        c.box(s*(half-.1),-l*.5,.0,.22,l+.026,.07,'Istria')
    c.box(0.,-l+.1,.0,2*half-.422,.226,.07,'Istria')
    w = f.child(name='Banchina • muro')
    for a,b in (((-half,.2),(-half,-l)),((-half,-l),(half,-l)),((half,-l),(half,.2))):
        w.face([(*a,mare-.9),(*b,mare-.9),(*b,mare+.13),(*a,mare+.13)],'Banchina bagnata')
        w.face([(*a,mare+.13),(*b,mare+.13),(*b,0.),(*a,0.)],'Banchina')


def molo_audace(rng):
    """The stone pier in front of the town: strollers, bollards, and the bronze compass rose at its end."""
    (x0,d0), (x1,d1), half = molo
    l = hypot(x1-x0,d1-d0)
    turn = degrees(atan2(x1-x0,d0-d1))
    f = Frame('Quay • paving • Molo Audace',x0,d0,0.,turn)
    pavimenta_molo(f,l,half)
    g = f.child(name='Molo Audace • arredo')
    for i in range(1,24):
        g.face([(-half+.2,-l*i/24,.016),(half-.2,-l*i/24,.016),(half-.2,-l*i/24+.03,.016),(-half+.2,-l*i/24+.03,.016)],'Pietra grigia')
    for i in range(9):
        for s in (-1,1):
            tornio(g,[(.03,.1),(.1,.075),(.2,.075),(.26,.13),(.32,.1)],'Pietra grigia',8,x=s*(half-.22),d=-1.6-2.2*i)
    # The rose of the winds on its white stone.
    g.tube((0.,-l+1.5,.0),(0.,-l+1.5,.34),.2,'Istria',.17,n=10)
    g.tube((0.,-l+1.5,.34),(0.,-l+1.5,.4),.3,'Bronzo',.3,n=16)
    for i in range(8):
        a, r = pi*i/4, .28 if i%2 == 0 else .18
        g.face([(0.,-l+1.5,.408),(.05*cos(a-.9),-l+1.5+.05*sin(a-.9),.408),(r*cos(a),-l+1.5+r*sin(a),.408),(.05*cos(a+.9),-l+1.5+.05*sin(a+.9),.408)],'Oro' if i%2 == 0 else 'Istria')
    for i in range(4):
        lampione(g.child(half-.3,-2.8-4.6*i,.02,90.),1.15,0)
    # Temporary race markers, set just in from the bollards. The pennants
    # billow towards the gulf. A row of lights leads back to the square.
    for i in range(6):
        d = -l+.49+i*3.42
        x = -.61
        h = 1.95-.5*(i%2)
        g.tube((x,d,.02),(x,d,h),.029,'Smalto',.016,n=6)
        g.box(x,d,.08,.21,.21,.11,'Pietra grigia')
        g.tube((x,d,h),(x,d,h+.068),.036,'Lampadina',n=6)
        cloth = ('Rosso','Blu','Arancio')[i%3]
        def drappo(u,t):
            return (x-.78*u,d-.21*u+.086*sin(8*u+t),h-.06-.12*u-.34*t*(1.-.82*u))
        for j in range(8):
            a,b = j/8,(j+1)/8
            g.face([drappo(a,0.),drappo(b,0.),drappo(b,1.),drappo(a,1.)],'Smalto' if j in (2,3) else cloth)
        g.light('Barcolana • bandiere',(x+.07,d,h+.08),2.3,.095,'ffdd99',(x-.2,d-.25,h-.3))
    for side in (-1,1):
        for i in range(25):
            d = -l+.24+.8*i
            g.box(side*(half-.06),d,.033,.068,.13,.034,'Luce blu')
            if i%6 == 0:
                g.light('Barcolana • luci basse',(side*(half-.06),d,.12),.48,.05,'4aaaff')
    for i in range(3):
        g.box(-.3,-5.-5.*i,.13,.24,.62,.06,'Istria')
        for s in (-1,1):
            g.box(-.3,-5.-5.*i+s*.2,.06,.18,.1,.1,'Pietra grigia')
    spots = []
    for _ in range(44):
        spots.append((rng.uniform(-.5,.5),-l*rng.uniform(.03,.97),.02,rng.choice((1,2,2,2,3))))
    h = f.child(name='Passanti')
    for x,d,z,count in spots:
        if hypot(x,d+l-1.5) < .5:
            continue
        a = rng.uniform(-.5,.5)
        for k in range(count):
            persona(h.child(x*.5+(k-(count-1)*.5)*.2,d+.12*k*a,z,rng.choice((0.,180.))+rng.uniform(-25.,25.)),rng)


def stazione_marittima(rng):
    """The maritime station on its pier: a long white hall of 1930."""
    u, half, l = bersaglieri
    f = telaio(piazza,'Quay • paving • Molo dei Bersaglieri',u,-16.4)
    pavimenta_molo(f,l,half)
    trim, muri = 'Istria', 'Intonaco avorio'
    g = f.child(name='Stazione Marittima')
    loop = rettangolo(2.,12.4,-.1,-14.6)
    piani = [('portico',.95),('semplice',.72)]
    prisma(g,loop,0.,1.67,muri)
    fronte(g,loop[0],loop[1],piani,rng,assi=3,gronda=0.)
    fronte(g,loop[3],loop[0],piani,rng,passo=.8,gronda=0.)
    fronte(g,loop[1],loop[2],piani,rng,passo=.8,gronda=0.)
    cornicione(g,loop,1.72,trim,.16,.14)
    tetto(g,anello(loop,-.05),1.72,.3,mat='Piombo',gronda=.04)
    # A taller head at the seaward end, with a tall glazed arch.
    testa = rettangolo(2.3,1.9,-.1,-15.)
    prisma(g,testa,0.,2.25,muri)
    cornicione(g,testa,2.3,trim,.18,.16)
    tetto(g,anello(testa,-.05),2.3,.26,mat='Piombo',gronda=.04)
    h = g.child(-.1,-15.,0.)
    arco(h.child(0.,0.,.06),.8,1.3,.4,.07,trim,vetri[5],n=10)
    for x in (-.27,0.,.27):
        pannello(h,x,-.016,.8,.025,1.5,'Infisso')
    for x in (-.8,.8):
        finestra(h,x,.3,.28,.62,rng,'mensola',trim,caldo=True)
        finestra(h,x,1.3,.28,.5,rng,None,trim,caldo=True)
    for x in (-1.1,1.1):
        h.box(x*.98,-.02,1.1,.16,.1,2.2,trim)
        statua(h.child(x*.9,.1,2.3),.5,trim,x > 0)
    asta_ = h.child(0.,.8,2.6)
    asta_.tube((0.,0.,0.),(0.,0.,1.2),.02,'Smalto',.012,n=5)
    bandiera('Bandiere',*mondo(h,0.,.8),3.78,.56,italia,radians(-4.),12,6)
    segna([mondo(g,*p) for p in loop],2.1)
    for i in range(5):
        x, d = mondo(f,1.32,-2.2-3.*i)
        g.box(1.32,-2.2-3.*i,.05,.1,.1,.1,'Ghisa')
    for d in (-15.9,-17.1):
        lampione(f.child(half-.35,d,.02,0.,name='Lampioni'),1.2,2)
    gente('Passanti',[(*mondo(f,rng.uniform(-1.2,1.2),rng.uniform(-18.,-15.6)),.02,rng.choice((1,2,2))) for _ in range(9)],rng)


def nave_bianca(rng):
    """A white cruise ship at the pier, seen from her bow quarter."""
    u, half, _ = bersaglieri
    f = telaio(piazza,'Nave bianca',u+half+1.42,-25.6,mare,-90.)
    l, b = 15.5, 2.15
    def largo(t):
        return b*.5*(1. if t < .26 else max(.02,1.-((t-.26)/.27)**2.3))
    ts = [-.5,-.46,-.3,0.,.2,.3,.38,.44,.48,.5,.515]
    quote_ = (-.5,.12,.2,.72,1.02)
    def punto(t, j, s):
        z = quote_[j]
        flare = (.82,.9,.93,1.,1.03)[j] if t > .26 else (.94,.97,.98,1.,1.)[j]
        x = t*l+(.0 if t < .4 else (t-.4)*l*.9*(z+.5)/1.5)
        return x, s*largo(t)*flare, z+(.0 if t < .36 or j < 4 else (t-.36)*1.6)
    for a,c in zip(ts,ts[1:]):
        for s in (-1,1):
            for j,mat in enumerate(('Carena','Blu notte','Smalto','Smalto')):
                q = [punto(a,j,s),punto(c,j,s),punto(c,j+1,s),punto(a,j+1,s)]
                f.face(q if s < 0 else q[::-1],mat)
        f.face([punto(a,4,-1),punto(c,4,-1),punto(c,4,1),punto(a,4,1)],'Tavolato')
    f.face([punto(-.5,j,-1) for j in range(5)][::-1]+[punto(-.5,j,1) for j in range(5)],'Smalto')
    for k in range(5):
        x0, x1, w, z = -.46*l+.12*k, (.3-.022*k)*l, b*(.985 if k < 3 else .9), 1.02+.3*k
        f.box((x0+x1)*.5,0.,z+.15,x1-x0,w,.3,'Smalto')
        f.box((x0+x1)*.5,0.,z+.29,x1-x0+.1,w+.1,.025,'Smalto')
        for s in (-1,1):
            g = f.child((x0+x1)*.5,s*w*.5,0.,90.+90.*s)
            n = 30
            for i in range(n):
                pannello(g,(x1-x0)*((i+.5)/n-.5),-.006,z+.14,(x1-x0)/n*.7,.17,vetri[(i*7+k*3)%6])
        # The front of every deck is a curved row of windows.
        for i in range(7):
            a = radians(-54.+18.*i)
            pannello(f.child(x1+.012,w*.46*sin(a)/sin(radians(54.)),0.,90.),0.,0.,z+.15,.2,.15,vetri[(i+k)%6])
    z = 1.02+1.5
    f.box(.235*l,0.,z+.13,.6,b*1.12,.26,'Smalto')
    for i in range(9):
        pannello(f.child(.235*l+.31,(i-4)*.24,0.,90.),0.,0.,z+.15,.2,.12,'Cristallo')
    f.box(-.12*l,0.,z+.1,4.2,b*.62,.2,'Smalto')
    f.box(-.02*l,0.,z+.21,1.3,.6,.03,'Acqua viva')
    f.tube((-.24*l,0.,z+.1),(-.255*l,0.,z+1.),.42,'Blu notte',.34,n=12)
    f.tube((-.255*l,0.,z+1.),(-.257*l,0.,z+1.06),.35,'Smalto',n=12)
    f.tube((.17*l,0.,z+.2),(.16*l,0.,z+1.1),.035,'Smalto',n=5)
    f.box(.165*l,0.,z+.8,.06,.7,.04,'Smalto')
    f.lump(.16*l,0.,z+1.13,.04,.04,.04,'Rossa di via',n=5)
    # Lifeboats along the third deck.
    for s in (-1,1):
        for i in range(6):
            h = f.child(-.3*l+.16*i*l*.55,s*(b*.5+.1),1.12)
            h.lump(0.,0.,0.,.32,.12,.12,'Arancio',n=8)
            h.box(0.,0.,.06,.5,.16,.08,'Smalto')


# --- The blocks behind the palaces ---------------------------------------------------------------

# base, left, front, right, back, houses in a row, rows
isole = (
    (rive,-17.2,3.3,-13.,8.2,2,2), (rive,-14.6,6.4,-10.5,11.2,2,2), (rive,-19.6,9.,-15.3,14.2,2,2), (rive,-14.6,12.,-10.5,17.2,2,2), (rive,-19.6,15.,-15.3,20.4,2,2), (rive,-14.6,18.,-11.4,23.6,2,2),
    (rive,-6.9,9.7,-3.9,13.4,2,1), (rive,-6.9,14.2,-3.9,18.6,2,2), (rive,-6.9,19.4,-4.1,23.8,2,2), (rive,-3.2,14.1,-1.8,18.8,1,2), (rive,-3.4,19.6,-1.1,24.,1,2),
    (piazza,-9.4,3.,-5.2,7.6,2,2), (piazza,-4.6,5.9,-.4,9.6,2,2,3), (piazza,.2,5.9,4.6,9.6,2,2,4), (piazza,5.3,1.1,10.2,5.2,2,2), (piazza,5.3,6.,10.2,9.8,2,2),
    (piazza,11.9,-6.9,17.4,-2.4,3,2), (piazza,11.,-1.6,17.4,2.8,3,2), (piazza,11.,3.6,17.4,8.6,3,2), (piazza,18.3,-13.1,23.6,-7.7,2,2), (piazza,18.3,-6.9,23.6,-2.4,2,2), (piazza,18.3,-1.6,23.6,2.8,2,2), (piazza,18.3,3.6,23.6,8.6,2,2))


def isolati(rng):
    """Houses of four or five floors, in blocks between straight streets."""
    lotti = []
    for n,(base,u0,v0,u1,v1,colonne,righe,*limite) in enumerate(isole):
        for j in range(righe):
            tagli = [u0]+[u0+(u1-u0)*(i+rng.uniform(-.14,.14))/colonne for i in range(1,colonne)]+[u1]
            a, b = v0+(v1-v0)*j/righe, v0+(v1-v0)*(j+1)/righe
            for p,q in zip(tagli,tagli[1:]):
                piani, alt = rng.choice((4,4,5,5)), rng.uniform(.6,.67)
                piani = min(piani,*limite) if limite else piani
                livelli = [(rng.choice(('bottega','bottega','portico')),.84)]+[(rng.choice(('piano','nobile')),alt+.06)]+[('piano',alt)]*max(0,piani-3)+[(rng.choice(('semplice','attico')),alt-.06)]
                loop = [(p,a),(q,a),(q,b),(p,b)]
                lotti.append((n,base,loop,livelli))
                segna([posto(base,*c) for c in loop],quote(livelli)[-1]+.25)
    for n,base,loop,livelli in lotti:
        x, d = posto(base,*centro(loop))
        if abs(x)*lens.scale(d) > 24.5:
            continue
        f = telaio(base,'Case %02d'%(n+1))
        trim = rng.choice(('Istria','Istria','Pietra del Lloyd','Smalto'))
        palazzo(f,loop,livelli,rng,rng.choice(toni),base=rng.choice(('Bugnato','Bugnato chiaro','Pietra grigia')),cornice=trim,gronda=(.16,.13),pendenza=rng.uniform(.38,.46),
                camini=rng.choice((2,3,3)),passo=rng.uniform(.52,.6),persiana=rng.choice(('Persiana verde','Persiana verde','Persiana bruna','Persiana grigia',None)),
                tende=('Verde scuro','Rosso','Smalto','Blu notte'),fine=d < 7.,nascosti=True)
        # Dormers on the slope that looks to the sea.
        (a,b),(c,_) = loop[0],loop[1]
        top = quote(livelli)[-1]
        if rng.random() < .55 and c-a > 1.4:
            for i in range(rng.choice((1,2))):
                abbaino(f,a+(c-a)*(.36+.3*i),b+.34,top+.12,.28,.3,trim,'Zinco' if rng.random() < .5 else rng.choice(coppi),rng)


# --- Life ------------------------------------------------------------------------------------

def vita(rng):
    # Lamps along the square, the quay and the canal.
    f = telaio(piazza,'Lampioni')
    for u in (-4.15,4.3):
        for i in range(5):
            lampione(f.child(u,-11.7+2.35*i),1.3,2,i%2 == 0,5.)
    for i,p in enumerate(banchina):
        if i%9 == 4 and -20. < p[0] < 20.:
            x, d = accanto(p,1.16)
            if abs(x-molo[0][0]) > .9 and not sul_canale(x,d,.3) and abs(x-posto(piazza,0.,-15.)[0]) > 2.:
                lampione(Frame('Lampioni',x,d,0.,degrees(p[2])),1.3,2,i%2 == 0 and -13. < x < 17.,5.)
    f = telaio(rive,'Lampioni')
    for v in (6.,11.,16.5,22.):
        for u in (canale[0]-.42,canale[1]+.42):
            lampione(f.child(u,v),1.05,0,u < -9.,4.)
    # Cafés on both sides of the square.
    f = telaio(piazza,'Caffè')
    for i in range(7):
        ombrellone(f.child(-4.28+.62*(i%2),-6.7+.68*(i//2)*1.02,0.,17.*i),.34,'Smalto')
    for i in range(6):
        ombrellone(f.child(4.42-.62*(i%2),-6.8+.7*(i//2),0.,11.*i),.34,'Rosso')
    g = f.child(name='Terrace flowers • caffè')
    for u,v0,v1 in ((-3.2,-7.,-4.4),(3.4,-7.1,-5.)):
        for i in range(6):
            v = v0+(v1-v0)*i/5
            f.box(u,v,.07,.13,.3,.14,'Vaso')
            for k in (-.08,.08):
                g.lump(u,v+k,.19,.08,.09,.08,rng.choice(('Fiore 0','Fiore 1','Tiglio 3','Leccio 4')),rng,n=6,bands=3)
    # Cars on the road by the sea. They keep to the right.
    f = Frame('Automobili')
    s, atteso = 1., [0.,0.]
    while s < len(banchina)-2:
        p = banchina[int(s)]
        for r,verso in ((1.74,1),(2.58,-1)):
            if rng.random() < .62 and abs(p[0]) < 24. and s > atteso[verso > 0]:
                x, d = accanto(p,r)
                bus = rng.random() < .07 and s > 8.
                g = Frame('Automobili',x+rng.uniform(-.2,.2)*cos(p[2]),d,-.04,degrees(p[2])+(0. if verso > 0 else 180.))
                if bus:
                    autobus(g)
                    atteso[verso > 0] = s+5.
                else:
                    auto(g,rng.uniform(.68,.78),rng.choice(vernici))
        s += rng.uniform(2.6,4.2)
    # People on the square, the promenade and the quays of the canal.
    spots = []
    while len(spots) < 78:
        u, v = rng.uniform(-3.6,3.7), rng.uniform(-13.,-.5)
        if hypot(u+1.35,v+3.3) < 1.3 or hypot(u-3.2,v+6.4) < .7 or abs(abs(u)-2.6) < .6 and v < -12.:
            continue
        spots.append((*posto(piazza,u,v),.005,rng.choice((1,1,2,2,3))))
    for _ in range(46):
        p = banchina[rng.randrange(35,len(banchina)-60)]
        if abs(p[0]) < 20.:
            spots.append((*accanto(p,rng.uniform(.4,1.1)),.01,rng.choice((1,1,2,2))))
    for _ in range(16):
        spots.append((*posto(rive,rng.choice((canale[0]-.35,canale[1]+.35)),rng.uniform(3.6,24.)),.01,rng.choice((1,2))))
    for _ in range(8):
        spots.append((*posto(rive,(canale[0]+canale[1])*.5+rng.uniform(-1.6,1.6),rng.uniform(25.9,26.5)),.01,rng.choice((1,2))))
    gente('Passanti',spots,rng)
    gente('Passanti',[(*posto(rive,(canale[0]+canale[1])*.5+rng.uniform(-.8,.8),13.1),.21,2) for _ in range(3)],rng)


def alberi(rng):
    """Trees are few by the sea: lindens beside the hotel and the station, and on the square by the canal."""
    for u in (12.4,13.8,15.2,16.6,18.6,20.2):
        x, d = posto(piazza,u,-15.35)
        f = Frame('Alberi • tronchi',x,d,0.,rng.uniform(0.,360.))
        albero(f,'Crown clusters • tigli','Tiglio',1.45*rng.uniform(.9,1.1),.6,rng,7,.8)
    for v in (4.4,5.8,7.2):
        x, d = posto(rive,-9.94,v)
        albero(Frame('Alberi • tronchi',x,d,0.,rng.uniform(0.,360.)),'Crown clusters • tigli','Tiglio',1.32*rng.uniform(.9,1.1),.41,rng,6,.8)


# --- On the water -------------------------------------------------------------------------------

def gabbiano(f, w):
    """A gull on stiff wings."""
    f.lump(0.,0.,0.,.09*w,.24*w,.075*w,'Smalto',n=6)
    f.tube((0.,-.2*w,.01*w),(0.,-.32*w,-.005*w),.035*w,'Giallo',.01*w,n=4)
    for s in (-1,1):
        f.face([(s*.05*w,-.1*w,.03*w),(s*.3*w,-.14*w,.13*w),(s*.3*w,.03*w,.12*w),(s*.05*w,.1*w,.03*w)][::s],'Smalto')
        f.face([(s*.3*w,-.14*w,.13*w),(s*.52*w,.02*w,.08*w),(s*.3*w,.03*w,.12*w)][::s],'Zinco')


def battello(f, l):
    """The white and green boat across the bay to Muggia."""
    scafo(f,l,.27*l,'Smalto','Verde',.62,True,'Smalto')
    f.box(-.06*l,0.,.15*l,.66*l,.21*l,.09*l,'Smalto')
    finestrini(f,.62*l,.21*l,-.06*l,.155*l,9,.05*l)
    f.box(-.06*l,0.,.2*l,.7*l,.235*l,.012*l,'Smalto')
    f.box(.12*l,0.,.24*l,.15*l,.16*l,.07*l,'Smalto')
    for i in (-1,0,1):
        pannello(f.child(.196*l,i*.05*l,0.,90.),0.,0.,.25*l,.04*l,.035*l,'Cristallo')
    for i in range(5):
        for s in (-1,1):
            f.box((-.34+.08*i)*l,s*.05*l,.222*l,.045*l,.06*l,.03*l,('Blu','Smalto')[i%2])
    f.tube((.08*l,0.,.27*l),(.07*l,0.,.42*l),.007*l,'Smalto',n=4)
    f.tube((-.2*l,0.,.21*l),(-.21*l,0.,.3*l),.03*l,'Verde',n=8)


def bragozzo(f, l, tono):
    """A fishing boat of the upper Adriatic under her painted lugsails."""
    scafo(f,l,.3*l,'Legno','Verde scuro',1.15,True,'Tavolato')
    for x,alto,largo,m in ((.22,.78,.42,.9),(-.14,1.05,.62,1.)):
        f.tube((x*l,0.,.08*l),(x*l,0.,alto*l),.016*l,'Legno',.009*l,n=5)
        a, b = (x+.4*largo)*l, (x-.6*largo)*l
        base, basso, cima = .24*l, .2*l, .98*alto*l
        rows = [[(a+(b-a)*u+.05*l*t,.11*l*sin(pi*(.15+.75*u))*(1.-.45*t),(1.-t)*(base+(basso-base)*u)+t*(cima*(.78+.22*u))) for u in (0.,.25,.5,.75,1.)] for t in (0.,.2,.4,.6,.8,1.)]
        for j,(low,up) in enumerate(zip(rows,rows[1:])):
            for i in range(4):
                f.face([low[i],low[i+1],up[i+1],up[i]],('Giallo' if j == 2 and x < 0 else tono))
        f.tube(rows[-1][0],rows[-1][-1],.012*l,'Legno',n=4)
        f.tube(rows[0][0],rows[0][-1],.01*l,'Legno',n=4)


# kind, x, d, heading, length, strength of the wake, colour, cut of the sails, hull
flotta = (
    ('yacht',-5.,-50.5,24.,3.6,.5,'Blu','fascia','Smalto'), ('spinnaker',9.9,-47.,152.,3.6,.5,'Rosso','liscia','Scafo grigio'), ('yacht',4.5,-31.,20.,2.6,.4,'Verde','testa','Smalto'),
    ('yacht',-3.4,-25.4,163.,2.2,.35,'Rosso','fascia','Smalto'), ('yacht',1.9,-21.6,14.,1.9,.3,'Blu notte','carbonio','Blu notte'), ('bragozzo',6.7,-23.4,166.,2.5,.35,'Vela ocra','',''),
    ('battello',-13.2,-25.,8.,4.4,.8,'','',''), ('spinnaker',-11.2,-38.,34.,3.,.4,'Turchese','liscia','Smalto'), ('yacht',14.4,-41.5,22.,3.3,.4,'Blu','carbonio','Rosso'),
    ('bragozzo',-15.8,-31.5,14.,2.7,.35,'Vela rossa','',''), ('motoscafo',-16.6,-20.,186.,1.3,.6,'Blu','',''), ('gozzo',-4.3,-17.4,40.,.95,0.,'Celeste','',''), ('gozzo',3.9,-17.8,120.,.9,0.,'Rosso','',''),
    ('motoscafo',13.4,-54.,200.,1.7,.7,'Rosso','',''), ('yacht',-13.2,-48.5,28.,3.5,.4,'Arancio','strisce','Smalto'))


def gennaker(tono):
    """Panels of a spinnaker: a coloured cross-cut foot and head with rays between them."""
    def pannelli(u, t):
        if t < .3:
            return tono
        if t > .72:
            return 'Blu' if tono == 'Turchese' else 'Blu notte'
        return 'Vela' if int(12*u+.5)//2%2 else tono
    return pannelli


def barche(rng):
    for kind,x,d,yaw,l,_,tono,taglio,colore in flotta:
        f = Frame('Barche • '+kind,x,d,mare+.02,yaw)
        verso = 1. if yaw < 90. else -1.
        if kind == 'yacht':
            yacht(f,l,tono,rng,verso,taglio,colore)
        elif kind == 'spinnaker':
            yacht(f,l,tono,rng,verso,taglio,colore,gennaker(tono))
        elif kind == 'bragozzo':
            bragozzo(f,l,tono)
            persona(f.child(-.4*l,0.,.09*l,90.),rng,.3)
            persona(f.child(.04*l,.03*l,.08*l,-40.),rng,.3)
        elif kind == 'battello':
            battello(f,l)
            for i in range(9):
                persona(f.child((-.34+.045*i)*l,(-.07,.0,.07)[i%3]*l,.21*l,rng.uniform(0.,360.)),rng,.26)
            for s in (-1,1):
                f.line([(-.4*l,s*.113*l,.265*l),(.04*l,s*.113*l,.265*l)],.008,'Smalto',n=3)
                for i in range(9):
                    f.tube(((-.4+.055*i)*l,s*.113*l,.205*l),((-.4+.055*i)*l,s*.113*l,.265*l),.007,'Smalto',n=3)
        elif kind == 'motoscafo':
            motoscafo(f,l,tono)
        else:
            gozzo(f,l,tono,rng)
            if l > .9:
                persona(f.child(-.1*l,0.,.02),rng,.3)
    # Yachts and small boats at their berths along the quay.
    f = Frame('Barche • ormeggi')
    for p in banchina:
        x, d = accanto(p,0.)
        if int(2*x) % 3 or not (-13.8 < x < -9. or -5.2 < x < -2.2 or 4.6 < x < 13.) or sul_canale(x,d,.7):
            continue
        h = Frame('Barche • ormeggi',*accanto(p,-1.05),mare+.02,degrees(p[2])+90.+rng.uniform(-3.,3.))
        if rng.random() < .5:
            barca_a_vela(h,rng.uniform(1.4,1.7),rng.choice(('Blu','Blu notte','Rosso','Verde')),1.,False)
        else:
            motoscafo(h,rng.uniform(1.1,1.5),rng.choice(('Blu','Rosso','Smalto','Turchese')))
    g = Frame('Gabbiani')
    for x,d,z,yaw,w in ((-4.7,-34.,2.2,30.,.62),(-3.9,-35.2,2.7,48.,.6),(6.3,-36.,2.6,-40.,.62),(-9.8,-30.,2.4,12.,.6),(12.4,-38.,3.1,-22.,.62)):
        gabbiano(g.child(x,d,z,yaw),w)


def acqua():
    """The gulf in the evening: smooth water with wakes, foam along the quays and the path of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.14),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('13506f')
    ramp.color_ramp.elements[1].color = color('2b83a2')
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
    for label,tone in (('Riva','3f9c9b'),('Seta','8bc0d2')):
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
    for label,share in (('Tramonto',dict(evening=1.3,dusk=.16)),('Alba',dict(dawn=.8))):
        node = math('MULTIPLY',field(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    sun = math('ADD',*parts).outputs[0]
    link(math('MULTIPLY',sun,grain((1.5,4.6,1.),.52,.68)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(math('MULTIPLY',field('Schiuma'),grain((5.2,5.2,1.),.2,.6)).outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    fields = {'Schiuma':[],'Riva':[],'Seta':[],'Tramonto':[],'Alba':[]}
    (x0,d0), (x1,d1), half = molo
    u0, h0, l0 = bersaglieri
    def al_molo(x, d):
        """Distance to the nearer pier."""
        t = min(1.,max(0.,(d0-d)/(d0-d1)))
        a = max(abs(x-(x0+(x1-x0)*t))-half,d1-d)
        c, s = cos(radians(piazza[2])), sin(radians(piazza[2]))
        u, v = (x-piazza[0])*c+(d-piazza[1])*s, (d-piazza[1])*c-(x-piazza[0])*s
        return min(a,max(abs(u-u0)-h0,-16.4-l0-v))
    def onda(i, j):
        x = -31.+62.*i/210.
        edge = riva(x)+.16
        t = j/150.
        d = -92.+(edge+92.)*(1.-(1.-t)**1.25)
        froth = 0.
        for _,a,b,yaw,l,power,*_ in flotta:
            c, s = cos(radians(yaw)), sin(radians(yaw))
            back, side = -((x-a)*c+(d-b)*s)-.2*l, abs((d-b)*c-(x-a)*s)
            if power and back > -.6*l and side < 2.*l:
                k = max(0.,back)
                rim = exp(-((side-.13*l-.2*k)/(.07+.03*k))**2)*(back > 0. or side > .1*l)
                froth = max(froth,power*(rim+.9*exp(-(side/(.1*l+.04*k))**2)*(back > 0.))*exp(-k/(1.8*l+1.)))
        wall = min(edge-d,al_molo(x,d))
        froth = max(froth,.5*exp(-((wall-.1-.05*sin(2.3*x+1.7*d))/.09)**2))
        thread = (.5+.5*sin(.62*d+.19*x+1.6*sin(.11*x)))*(.5+.5*cos(.31*d-.23*x+.8))
        u = x*lens.scale(d)
        fields['Schiuma'].append(min(1.,froth))
        fields['Riva'].append(.5*exp(-max(0.,wall)/1.6))
        fields['Seta'].append(max(0.,min(.5,.44*thread**1.5)))
        for label,place in (('Tramonto',sunset),('Alba',sunrise)):
            fields[label].append(exp(-((u-place)/(.6+.05*max(0.,-14.-d)))**2)*min(1.,max(0.,(-13.-d)/5.)))
        roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        z = .012*sin(.8*x+3.3*d+roll)+.008*cos(.947*x-5.2*d+.67*roll)+.02*fields['Schiuma'][-1]
        return xyz(x,d,mare+z)
    ob = grid_mesh('Golfo di Trieste',210,150,onda,'Fjord')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


# --- The town as far as the Karst ------------------------------------------------------------------

colle = 2.8, 41., 8.2, 3.4, 9.4        # the hill of San Giusto: middle, radius, height, depth
terreno = dict(near=14.,far=118.,top=linea,level=-.03)


def sul_colle(x, d, k=1.):
    return ((x-colle[0])/colle[2])**2+((d-colle[1])/colle[4])**2 < k


def baia(x, d):
    """The bay of Muggia behind the port, on the right."""
    return d > 45.+.9*sin(.7*x) and x*lens.scale(d) > 11.6+.5*sin(.4*d)


def citta(rng):
    c = bd.City('Trieste',1719,turn=.34,shrink=.38,cell=(5.6,4.7),storey=.46,pitch=.36,street=.42,warp=.17,haze=(.03,.46),start=12.7,paint=62.,**terreno)
    s = bd.City('San Giusto',1470,turn=-.3,shrink=.38,cell=(4.4,3.8),storey=.4,pitch=.33,street=.34,warp=.2,haze=(.03,.46),start=24.,paint=80.,**terreno)
    for site in (c,s):
        site.hill(colle[0],colle[1],colle[2],colle[3],colle[4])
    # Keep the ground of the modelled churches free.
    for base,u,v,w,l in ((rive,-8.65,29.6,6.2,8.4),(rive,1.2,24.,4.4,5.4),(rive,-8.65,24.6,5.,4.),(rive,-5.5,21.6,3.4,5.4),(rive,-13.,20.8,4.,6.2),(rive,-17.4,17.6,5.,6.),(rive,-2.2,21.8,2.8,5.),
                         (piazza,14.2,6.1,7.,6.),(piazza,21.,6.1,6.,6.)):
        x, d = posto(base,u,v)
        c.reserve(x,d,w,l,radians(base[2]))
    # Santa Maria Maggiore looks over the roof of the town hall.
    x, d = 6.3, 21.4
    c.reserve(x,d+1.4,3.,5.2,.1)
    santa_maria(x,d,c.ground(x,d)+.75)
    c.put(bd.domed(4.3,wall='stone',cap='zinc',turrets=0),-13.2,29.,.3,name='Trieste • sinagoga',flood=.25)
    c.put(bd.church(4.2,1,wall='brick',trim='stone',roof='redtile',cap='copper',head='needle'),17.4,40.,-.5,name='Trieste • San Giacomo',flood=.3)
    c.put(bd.domed(3.,wall='cream',cap='copper'),-6.2,34.,.3,name='Trieste • Sant Antonio',flood=.2)
    for x,d,h in ((-5.,27.,2.9),(-13.4,44.,3.4),(12.6,28.,2.8)):
        c.put(bd.church(h,1,wall='cream',cap='copper',head='helm'),x,d,rng.uniform(-.5,.5),flood=.25)
    castello(s)
    san_giusto(s)
    teatro_romano(s)
    c.reserve(-.4,29.2,4.,3.4,.05)
    def tipo(x, d):
        n = sin(.31*x+.17*d)+cos(.23*x-.29*d+1.)
        if d > 88.:
            return 'field' if n > .5 else 'villas'
        if d > 66.:
            return 'villas' if n > -.7 else 'field'
        if x > 6. and d > 38. and x*lens.scale(d) > 10.4 and d > 41.:
            return 'industry'
        return 'park' if n > 1.72 else 'quarter'
    c.fill(tipo,where=lambda x,d: not sul_colle(x,d,.92) and not baia(x,d),walls=('e9dabb','e5cd94','d9ad62','e2b88e','dcad99','cfcabd','ebe2cd','cf9c78'),roofs=('b77458','a6664e','c0825f','9c614d','ae755d'),
           roof=('hip','hip','gable'),old=('hip','gable','hip'),floors=(3,4,4,5),rise=.2,parks=.07,leafy=.95,lit=.34,lamps=5,cypress=.08,pines=.2,paving='b3a797',lawn='74864f',glow=.6,slabs=(5,6,7,8),
           crops=('7f8f55','98a066','6f8350'))
    c.stats()
    def pendio(x, d):
        q = ((x-colle[0])/colle[2])**2+((d-colle[1])/colle[4])**2
        n = sin(.9*x+.5*d)+cos(.7*x-.8*d)
        return 'old' if q > .66 or q > .4 and x > 5.4 and n > .1 or q < .3 and d > 44. else 'copse' if d < 38.5 or n > .4 else 'park'
    s.fill(pendio,where=lambda x,d: sul_colle(x,d,1.06) and not baia(x,d),walls=('e6d5b2','dcbd8f','d3a57e','cfc5b2','e2caa5'),roofs=('b77458','a6664e','c0825f','9c614d'),old=('gable','hip','gable'),
           floors=(2,3,3),rise=.2,leafy=1.5,lit=.34,lamps=0,cypress=.22,pines=.4,paving='b0a28c',lawn='77874f',glow=.5,drape=True,crops=('7d8a52','8f9860','6f7f4b'))
    s.stats()
    return c


def santa_maria(x, d, z):
    """The baroque front of the Jesuits' church."""
    f = Frame('Santa Maria Maggiore',x,d,z,-5.)
    loop = rettangolo(2.3,4.2)
    prisma(f,loop,-1.4,2.2,'Intonaco panna')
    tetto(f,loop,2.2,.4,{0},coppi[1],.08)
    for i in range(5):
        f.box(0.,-.14-.13*i,-.09-.14*i-.4,2.1+.12*i,.3,.8,'Istria')
    for i in range(6):
        u = (-1.06,-.62,-.3,.3,.62,1.06)[i]
        f.box(u,-.03,.62,.12,.08,1.24,'Istria')
        if 0 < i < 5:
            f.box(u*.92,-.03,1.78,.1,.08,.92,'Istria')
    for h,w in ((1.28,2.44),(2.26,1.7)):
        f.box(0.,-.05,h,w,.2,.1,'Istria')
    f.prism([(-.8,1.3),(.8,1.3),(.72,2.3),(-.72,2.3)],-.02,.2,'Intonaco panna')
    f.prism([(.8*cos(pi*i/8),2.3+.42*sin(pi*i/8)) for i in range(9)],-.05,.2,'Istria')
    arco(f.child(0.,-.01,0.),.4,.66,.2,.06,'Istria','Porta',n=8)
    arco(f.child(0.,-.03,1.46),.34,.42,.17,.05,'Istria',vetri[5],n=8)
    for u in (-.84,.84):
        arco(f.child(u,-.01,.4),.2,.36,.1,.04,'Istria',vetri[4],n=6)
    f.lump(0.,2.6,2.9,.5,.5,.42,'Piombo',n=10,bands=4)
    f.box(0.,0.,2.95,.03,.03,.34,'Oro')
    f.box(0.,0.,3.02,.16,.03,.03,'Oro')


def castello(site):
    """The castle of San Giusto: low broad walls between a round and an angular bastion."""
    x, d, k = -.35, 38.2, 1.3
    z = min(site.ground(x+a,d+b) for a in (-1.6,1.8) for b in (-.4,1.6))
    site.reserve(x,d-.2,6.2,5.,radians(-10.))
    f = ridotto(Frame('Castello di San Giusto',x,d,z,-10.),k)
    mura = [(-1.7,.1),(-.5,-.5),(.9,-.5),(1.8,.2),(1.6,1.8),(-1.5,1.9)]
    profilo = [(.16,-1.2),(.0,.52),(.05,.55),(.05,.6),(0.,.63),(0.,.86)]
    modanatura(f,mura,profilo,'Calcare')
    f.face([(*p,.74) for p in mura],'Prato')
    for u,v,r,n,h in ((1.55,-.1,.66,18,.98),(-1.75,.25,.62,5,.9)):
        tornio(f,[(-1.2,1.2*r),(h-.34,r),(h-.31,1.06*r),(h-.26,1.06*r),(h-.23,r),(h,r),(h,.84*r),(h-.12,.84*r)],'Calcare',n,x=u,d=v)
    for i in range(7):
        a = -pi*.95+pi*.85*i/6
        f.box(1.55+.67*cos(a),-.1+.67*sin(a),.86,.07,.07,.1,'Ombra')
    # The captain's house and the tower with the flag.
    g = f.child(-.35,.55,.7)
    casa_ = rettangolo(1.7,.8)
    prisma(g,casa_,-.1,.72,'Arenaria')
    tetto(g,casa_,.72,.42,mat=coppi[1],gronda=.06)
    for i in range(5):
        pannello(g,(i-2)*.31,-.012,.42,.11,.2,vetri[(2*i+3)%6])
    t = f.child(.72,.7,.7)
    prisma(t,rettangolo(.6,.6),-.1,1.05,'Calcare')
    cornicione(t,rettangolo(.6,.6),1.1,'Calcare',.1,.07)
    tetto(t,rettangolo(.56,.56,0.,.02),1.1,.5,mat=coppi[0],gronda=.03)
    pannello(t,0.,-.012,.74,.12,.22,vetri[4])
    t.tube((0.,.3,1.2),(0.,.3,1.78),.018,'Smalto',.01,n=5)
    x1, d1 = mondo(t,0.,.3)
    bandiera('Bandiere',x1,d1,z+k*2.46,.5,trieste,radians(-6.),26,16)
    faro(f,'Castello • luce',(-.6,-3.4,.7),46.,.35,(0.,0.,.5))
    faro(f,'Castello • luce di destra',(3.,-2.8,.7),36.,.35,(1.5,0.,.6))


def teatro_romano(site):
    """The Roman theatre at the foot of the hill: worn rows of seats round the stage, open towards the sea."""
    x, d = -.35, 33.
    z = site.ground(x,d-.6)-.05
    site.reserve(x,d-.6,4.4,5.4,.05)
    f = Frame('Teatro romano',x,d,z,3.)
    n = 18
    def giro(r):
        return [(r*cos(pi*i/n),r*sin(pi*i/n)) for i in range(n+1)]
    f.face([(*p,.04) for p in giro(.62)],'Masegni chiari')
    for k in range(7):
        r0, r1, h = .62+.2*k, .82+.2*k, .1+.13*k
        a, b = giro(r0), giro(r1)
        for i in range(n):
            if k == 6 and i in (3,4,12):
                continue                    # part of the upper row has fallen
            mat = ('Calcare','Arenaria')[(i//3+k)%2]
            f.face([(*a[i+1],h-.13),(*a[i],h-.13),(*a[i],h),(*a[i+1],h)],mat)
            f.face([(*a[i],h),(*b[i],h),(*b[i+1],h),(*a[i+1],h)],'Calcare')
    a, b = giro(2.02), giro(2.14)
    for i in range(n):
        h = 1.+.07*sin(1.1*i)
        f.face([(*a[i+1],.88),(*a[i],.88),(*a[i],h),(*a[i+1],h)],'Arenaria')
        f.face([(*a[i],h),(*b[i],h),(*b[i+1],h),(*a[i+1],h)],'Calcare')
    for s in (-1,1):
        f.shape([(s*.62,0.,0.),(s*2.14,0.,0.),(s*2.14,0.,1.),(s*.62,0.,.1)],[(0,1,2,3)[::s]],'Arenaria')
    # What is left of the stage wall.
    for i in range(7):
        h = (.3,.46,.2,.36,.16,.42,.26)[i]
        f.box((i-3)*.42,-.62,h*.5,.26,.14,h,('Arenaria','Calcare')[i%2])
    f.box(0.,-.62,.05,3.,.24,.1,'Calcare')
    faro(f,'Teatro romano • luce',(0.,-2.4,1.5),7.,.5,(0.,1.2,.5))


def san_giusto(site):
    """The cathedral, with its broad low gable, the rose window and the stout bell tower."""
    x, d = 5.75, 37.4
    z = min(site.ground(x+a,d+b) for a in (-1.4,1.4) for b in (-.2,2.4))
    site.reserve(x,d,5.,6.4,radians(20.))
    f = ridotto(Frame('Cattedrale di San Giusto',x,d,z,20.),1.3)
    corpo = rettangolo(2.3,3.1)
    prisma(f,corpo,-.8,1.02,'Arenaria')
    tetto(f,corpo,1.02,.42,{0,2},coppi[2],.07)
    f.prism([(-1.15,1.),(1.15,1.),(0.,1.5)],-.01,.2,'Arenaria')
    for s in (-1,1):
        f.tube((s*1.22,-.02,1.01),(0.,-.02,1.52),.035,'Istria',n=4)
    f.tube((0.,.02,1.02),(0.,-.04,1.02),.34,'Istria',n=20)
    f.tube((0.,-.04,1.02),(0.,-.05,1.02),.28,vetri[4],n=20)
    for i in range(12):
        a = pi*i/6
        f.beam((.07*cos(a),-.056,1.02+.07*sin(a)),(.28*cos(a),-.056,1.02+.28*sin(a)),.018,.012,'Istria')
    for u in (-.02,.66):
        arco(f.child(u,-.012,0.),.24,.34,.12,.045,'Istria','Porta',n=6)
    t = f.child(-.86,-.18,0.)
    m = .74
    prisma(t,rettangolo(m,m),-.8,1.86,'Arenaria')
    for k in range(4):
        g = t.child(0.,m*.5,0.,90.*k).child(0.,-m*.5,0.)
        for u in (-.15,.15):
            arco(g.child(u,-.01,1.36),.15,.22,.075,.03,'Istria','Ombra',n=6)
        g.box(0.,-.015,1.26,m+.03,.05,.05,'Istria')
    arco(t.child(0.,-.012,.02),.3,.42,.15,.05,'Istria','Ombra',n=6)
    cornicione(t,rettangolo(m,m),1.92,'Istria',.09,.07)
    tetto(t,rettangolo(m,m),1.92,.5,mat=coppi[1],gronda=.07)
    t.box(0.,m*.5,2.28,.02,.02,.26,'Oro')
    t.box(0.,m*.5,2.34,.12,.02,.02,'Oro')
    # What is left of the Roman forum in front of it.
    for i in range(4):
        colonna(f,1.5+.24*i,-1.2-.05*i,-.2,.6,.04,'Istria','dorico')
    f.box(1.74,-1.24,.43,.66,.1,.07,'Istria')
    faro(f,'San Giusto • luce',(.8,-3.2,.7),52.,.35,(0.,0.,.9))


def orizzonte():
    """The edge of the Karst with its white rock, the gap of the Rosandra, Slavnik and the ridges of Istria."""
    foot = linea-.0022
    def crest(*points):
        return [(u,(foot-top)*lens.rise) for u,top in points]
    bd.mountains('Slavnik',crest((-31.,.399),(-3.,.394),(-.6,.383),(1.2,.3715),(2.8,.3648),(3.9,.363),(5.,.3658),(6.4,.374),(8.4,.3822),(11.,.3852),(15.,.387),(21.,.3895),(31.,.394)),
                 186.,foot,haze=.52,sky=.16,rugged=.3,treeline=1.3,rock=('a79f98','8d8790'),cover=('5d7368','7b8c74'),seed=31,detail=.8,mist=.24)
    bd.mountains('Kraški rob',crest((-31.,.399),(2.4,.3975),(4.6,.39),(6.8,.3828),(9.,.3808),(12.,.3838),(15.,.3868),(18.4,.3892),(23.,.392),(31.,.395)),
                 164.,foot,haze=.36,sky=.1,rugged=.45,treeline=1.1,rock=('d6cab2','aa9d88'),cover=('547056','7d8f60'),seed=17,detail=.9,mist=.2)
    carso = bd.mountains('Carso',crest((-31.,.3622),(-25.,.363),(-21.4,.3612),(-19.,.3572),(-17.,.3585),(-14.,.362),(-11.6,.3662),(-9.6,.3722),(-7.4,.3752),(-5.2,.3768),(-3.6,.3795),(-2.4,.388),(-1.5,.3935),(-.6,.3862),(.4,.3772),(1.8,.3738),(3.1,.3768),(4.6,.3852),(6.6,.3918),(9.6,.397),(31.,.3988)),
                 146.,foot,haze=.2,sky=.06,rugged=.36,treeline=1.25,rock=('dccfb5','b2a48c'),cover=('3f6245','6c8752'),canopy=.05,seed=8,detail=1.,mist=.16,lights=(90,-24.,-4.))
    return carso, foot


def bordo_bianco(crest, foot, bands):
    """Pale limestone along the upper edge of the plateau, broken by tongues of pine wood."""
    ob, n = bpy.data.objects['Valley • Carso'], crest.rows+2
    at = crest.points
    a, b = at[...,1]-lens.d, at[...,2]-lens.z
    top = .5-(a*lens.s+b*lens.c)*focus/(a*lens.c-b*lens.s)/lens.rise
    tall = np.maximum(.05,(foot-np.minimum.accumulate(top,1)[:,-1:])*lens.rise)
    share = (foot-top)*lens.rise/tall
    u = np.repeat(crest.us[:,None],n,1)
    data = np.empty(at.shape[0]*n*4,np.float32)
    ob.data.attributes['Tint'].data.foreach_get('color',data)
    tint = data.reshape(at.shape[0],n,4)
    for k,(low,high,tone,left,right) in enumerate(bands):
        # Low cliffs in broken lengths just below the edge, with pine wood between them.
        shift = .05*bd._fractal(u*.7,u*0+7.*k,61+k,3)
        low, high = low+shift+.07*bd._fractal(u*3.1,u*0+3.*k,71+k,3), high+shift+.03*bd._fractal(u*2.2,u*0+5.*k,81+k,3)
        gaps = np.clip((bd._fractal(u*.85,u*0+11.*k,95+k,4,.6)+.16)/.3,0,1)
        middle = .5*(low+high)
        wall = np.clip((share-middle+.5*(high-low)*gaps)/.03,0,1)*np.clip((middle+.5*(high-low)*gaps-share)/.02,0,1)*np.clip((u-left)/1.4,0,1)*np.clip((right-u)/1.6,0,1)*gaps**.5
        beds = .92+.16*bd._fractal(u*.9,share*30.,91+k,3)-.34*np.clip(bd._fractal(u*7.+share,share*.5,98+k,3)-.1,0,.6)
        tint[...,:3] = tint[...,:3]*(1-.62*wall[...,None])+np.array(color(tone)[:3])*beds[...,None]*.62*wall[...,None]
    ob.data.attributes['Tint'].data.foreach_set('color',tint.astype(np.float32).ravel())


def baia_di_muggia(c, rng):
    """The water behind the port, with tankers on it and the hills of Muggia beyond."""
    level = c.base(43.)-.16
    sea = bd.water('Baia di Muggia',near=43.,far=116.,level=level,top=linea+.0006,left=10.6,deep='4f8197',haze=(.12,.42))
    bd.hills('Muggia',[(u,(linea-.0004-top)*lens.rise) for u,top in ((-31.,.405),(11.4,.405),(12.6,.3985),(14.4,.3942),(17.,.3918),(20.,.3905),(23.,.3912),(27.,.3932),(31.,.395))],
             128.,linea-.0004,haze=.24,woods=('4c6d4b','7f9358'),seed=23,skirt=0.,lights=(26,14.,24.))
    for u,top,l,kind,turn in ((14.6,.4078,2.6,'cargo',.3),(18.2,.4052,2.4,'cargo',-.25),(20.6,.4095,1.7,'cargo',.5)):
        x, d = sea.spot(u,top)
        bd.put(bd.ship(l,kind),'Baia • nave %.0f'%u,x,d,sea.base(d),turn,haze=.26,paint=True,sky=.1)
    return sea


# -------------------------------------------------------------------------------------------------

surface('Acqua viva','8ec8d4',.12,.2)
haze(['Istria','Calcare','Arenaria','Prato','Intonaco panna','Ombra','Oro','Piombo','Smalto','Rosso','Porta','Zinco',*coppi,*vetri],15.,112.,.46)
group('09  •  Golfo e Carso')
carso, piede = orizzonte()
bordo_bianco(carso,piede,((.77,.92,'e0d3bb',-31.,-2.8),(.56,.64,'d2c4a8',-31.,-6.),(.62,.94,'ddd0b8',-.2,3.2)))
trieste_ = citta(Random(1382))
baia_di_muggia(trieste_,Random(1420))
acqua()
group('10  •  Piazza Unità')
pavimento(Random(1))
municipio(Random(1875))
governo(Random(1905))
lloyd(Random(1883))
file_della_piazza(Random(1839))
fontana(Random(1754))
colonna_carlo(Random(1728))
pili(Random(1933))
savoia(Random(1911))
group('11  •  Canal Grande')
canal_grande(Random(1756))
carciotti(Random(1805))
san_nicolo(Random(1787))
grattacielo_rosso(Random(1928))
teatro_verdi(Random(1801))
tergesteo(Random(1842))
san_spiridione(Random(1868))
sant_antonio(Random(1849))
group('12  •  Rive')
rive_e_strada(Random(1740))
scala_reale(Random(1954))
molo_audace(Random(1751))
stazione_marittima(Random(1930))
nave_bianca(Random(1931))
barche(Random(1969))
group('13  •  Città')
isolati(Random(1779))
alberi(Random(1857))
vita(Random(1922))
finish()

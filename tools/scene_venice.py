"""Venice. The Grand Canal from above the Accademia Bridge, with the Salute, the Dogana and the basin of San Marco.

The camera looks about 100 degrees, east-south-east, so the evening sun stands on the right. The Salute turns its front
(350 degrees) across the canal, its choir, small dome and twin bell towers stand behind it on the right. San Giorgio
shows its west front. Lengths along the view are drawn at about two thirds. The bend of the canal is a little sharper
than on the map. The group around San Marco is turned some 40 degrees towards the eye and moved in from the left, the
Redentore and the Zitelle are moved in from the right, and the Gesuati stand closer to the small canal than they do.
"""
from math import atan2, ceil, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 15., 4.
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

bd.air(evening='b6a5b2')
lens = bd.Lens()
last, skyline, tide = 88., .427, .27
town = bd.City('Castello', 386, near=8., far=last, top=skyline, level=0., turn=.46, shrink=.42, cell=(7.2,5.8), storey=.4,
               pitch=.32, street=.42, warp=.22, haze=(.02,.34), start=15.2)
suolo, misura = town.base, town.size


# --- Materials -----------------------------------------------------------------------------------

for name,tone,shade in (
        ('Istria','efe7d8','c9bda8'), ('Istria in ombra','bdb09c','8f8371'), ('Marmo','f7f1e5','dbd0bf'), ('Marmorino','eadcc4','c9b495'),
        ('Mattone','b3664a','87442f'), ('Mattone chiaro','c78463','9c5f45'), ('Rosso veneziano','b4503c','8b382b'), ('Rosa','d99c84','b67661'),
        ('Ocra','dba65f','b47c3b'), ('Crema','e9d1a8','c5a677'), ('Avorio','efe2c8','ccb898'), ('Terra','c5754f','9a5236'),
        ('Salmone','e0a180','ba7759'), ('Grigio','c8c0b3','a0978a'), ('Giallo antico','e2bb76','bd8f4a'), ('Rosa ducale','e9c0ab','cf9d88'),
        ('Coppi','bd693c','884325'), ('Coppi chiari','da9a62','a86539'), ('Coppi scuri','93492c','632c1b'), ('Coppi rosa','c98259','9a5538'),
        ('Piombo','a1aeb6','85929b'), ('Piombo chiaro','b9c4c9','98a4ac'), ('Rame verde','7fb09b','518674'),
        ('Masegni','a59d94','7e766c'), ('Masegni chiari','c0b7ab','988d7f'), ('Fondamenta','c9bba6','978770'), ('Alghe','56613c','333b24'),
        ('Pietra bagnata','8d8872','636150'), ('Prato','83955a','5d7241'), ('Ghiaia','c9b795','a5906e'), ('Sabbia','e3cb9b','c3a26c'),
        ('Palo','8b745a','5d4b39'), ('Legno','87603f','5d3f2a'), ('Tavole','a98a68','7e6248'), ('Ponte','6f4d35','492f20'),
        ('Corteccia','83634a','573d2d'), ('Mogano','8f4a29','5f2c18'), ('Corda','c9ae7d','9c8052'), ('Ombra','453a37','2a2426')):
    surface(name,tone,.78,texture=(shade,(2.6,2.9,3.1),.012))
for name,tone in (
        ('Scuri verdi','3f6552'), ('Scuri bruni','6d4c39'), ('Scuri grigi','7f8c89'), ('Porta','4a3328'), ('Lino','fbf5e9'), ('Rosso','c53b30'),
        ('Blu','245f9e'), ('Blu notte','27354f'), ('Celeste','6fa9cc'), ('Verde','3c7d58'), ('Giallo','f0bd45'), ('Arancio','e67c36'),
        ('Turchese','339aa5'), ('Rosa viva','e58a94'), ('Lavanda','9c8fc0'), ('Pelle','d79a70'), ('Pelle scura','9a6444'), ('Capelli','3b2a22'),
        ('Paglia','e2c481'), ('Telone','2c62a4'), ('Nero vela','15161c')):
    surface(name,tone,.6)
surface('Nero','131418',.24,.1)
surface('Cuscino','b32f33',.6)
surface('Smalto','fbf7ec',.38)
surface('Ferro','3a3f43',.45,.4)
surface('Zinco','c3c8c8',.33,.45)
surface('Lama','e3e6e6',.24,.7)
surface('Oro','f2b944',.3,.75,glow=.12)
surface('Bronzo','5b6450',.45,.35)
surface('Mosaico','e0a848',.34,.45,texture=('a8532f',(9.,9.,9.),.004),glow=.06)
surface('Cristallo','31424c',.2,.3)
surface('Lampada','ffc9a4',.32,glow=6.)
surface('Lampadina','ffe3b0',.32,glow=7.)
surface('Fanale','fff0cc',.3,glow=9.)
surface('Rossa di via','ff3a2c',.32,glow=6.)
surface('Verde di via','36e79a',.32,glow=5.)

vetri = []
for i,(base,shade,tint,gain) in enumerate((
        ('3f5a63','263a44','986549',.02), ('55646b','2c3037','c78747',.06), ('3c5058','242a33','ffc065',.62),
        ('4a4a4c','20202a','ffbe73',1.75), ('594a42','2b2125','ef8b35',1.35), ('655e5a','2b2833','ffd291',2.3))):
    vetri.append('Finestra %d'%i)
    bs = surface(vetri[-1],base,.26,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        level = {'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]
        key(bs.inputs['Emission Strength'],'default_value',level*gain,frame)
# The glass of the churches stays dark by day and only glows after sunset.
bs = surface('Vetrata','3c4750',.3,.15,('22272f',(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
bs.inputs['Emission Color'].default_value = color('ffb765')
for frame,phase in moments:
    key(bs.inputs['Emission Strength'],'default_value',{'dawn':.25,'day':.0,'evening':.16,'dusk':.8,'night':1.5}[phase],frame)

for family,tones in (
        ('Leccio',('263d2a','34502f','466437','5b7a40','768f4c','93a65c','b0ba76')),
        ('Pino',('1f3b2a','294a30','3a5e33','4f7538','6b8b45','8b9f50','a9b662')),
        ('Cipresso',('1c3427','23422c','2e5233','3d653a','517743','688b4d','84a05b'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('b51f3c','d6364e','ea6176','f29aa5')):
    foliage('Geranio %d'%i,tone,(tone,(9.,9.,9.),.02))


def vetro(rng, warm=False):
    return vetri[rng.choice((2,3,3,4,4,5) if warm else (0,0,1,1,2,2,3,3,4,5))]


# --- Shores --------------------------------------------------------------------------------------

def curva(points, step=.1):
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
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


def lato(line):
    """A shore as a function of depth."""
    line = sorted(line,key=lambda p: p[1])
    x, d = np.array([p[0] for p in line]), np.array([p[1] for p in line])
    return lambda v: np.interp(v,d,x)


# The left bank ends at the Molo, then the Riva swings round the basin to the gardens and Sant'Elena.
riva_sx = curva([(-9.6,-66.),(-8.6,-52.),(-6.9,-44.),(-5.2,-38.),(-3.4,-31.),(-2.,-25.),(-1.5,-20.5),(-2.,-16.),(-3.6,-11.5),
                 (-6.4,-7.),(-8.9,-2.5),(-10.7,2.),(-11.7,6.5),(-11.9,11.),(-11.5,14.4),(-10.5,17.6),(-9.,20.8),(-7.2,23.8),
                 (-5.7,26.4),(-5.1,28.6),(-5.2,31.),(-5.6,35.),(-5.5,39.5),(-4.8,44.5),(-3.,49.5),(.2,55.),(4.6,60.),(10.,64.5),
                 (17.,68.),(25.,70.6),(32.,72.)])
riva_dx = curva([(-1.4,-66.),(-.2,-52.),(1.6,-44.),(3.,-38.),(4.8,-31.),(6.2,-25.),(6.6,-20.5),(6.1,-16.),(4.7,-11.5),
                 (2.6,-7.9),(.6,-5.2),(-2.8,-.5),(-3.2,3.),(-3.4,10.),(-3.9,18.6)])
zattere = curva([(-3.9,18.6),(-1.4,17.2),(3.,14.2),(8.2,10.),(13.2,5.),(18.,-1.),(22.6,-8.),(27.,-16.),(33.,-28.),(40.,-42.),(54.,-66.)])
sinistra, destra, canale = lato(riva_sx), lato(riva_dx), lato(zattere)
rio_sx = lato([(-11.9,-66.),(-11.9,-50.),(-12.1,-41.),(-12.7,-32.),(-13.5,-22.),(-13.4,-12.),(-14.9,-2.),(-15.9,8.),(-15.6,15.4)])
rio_dx = lato([(5.2,-28.8),(12.2,-25.),(14.7,-17.),(15.7,-9.),(17.4,-.4),(18.,.6)])
giudecca = ([(8.6,37.),(9.6,35.6),(12.,33.8),(15.,31.6),(18.,29.2),(21.,26.4),(24.,23.),(28.,18.),(33.,11.),(41.,0.)],
            [(9.4,39.),(10.6,40.4),(13.,40.4),(16.5,38.6),(20.,36.2),(23.5,33.4),(27.5,29.8),(33.,24.),(39.,16.6),(48.,6.)])
san_giorgio_at = [(-3.3,35.),(-1.4,33.8),(1.6,33.9),(3.2,35.4),(3.4,38.6),(1.4,41.),(-1.8,40.8),(-3.4,38.2)]
isolotti = ((13.,57.,2.6,1.5),(21.5,51.,2.,1.4),(26.,62.,2.8,1.5),(-24.,68.,5.,1.8),(-9.,76.,8.,2.4),(-34.,79.,9.,2.6),(9.,81.,7.,2.2))


def dentro(loop, x, d, m=0.):
    """Whether points lie in a convex outline, m metres from its sides."""
    ok = np.ones(np.shape(x),bool)
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        ok &= (c-a)*(d-b)-(e-b)*(x-a) >= m*hypot(c-a,e-b)
    return ok


def terra(x, d, m=0.):
    """Whether points (arrays) are on dry land, m metres from the water."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    left = (x < sinistra(d)-m) & (d < nord_d(x)-m) & ~((abs(x-rio_sx(d)) < .72+m) & (d < 15.4+m))
    right = (x > destra(d)+m) & (x < canale(d)-m) & (d < 18.6-m) & ~((abs(x-rio_dx(d)) < .72+m) & (d > -28.8-m) & (d < .8+m))
    near, far = giudecca
    south = (x > 8.6+m) & (d > np.interp(x,*zip(*near))+m) & (d < np.interp(x,*zip(*far))-m)
    out = left | right | south | dentro(san_giorgio_at,x,d,m)
    for a,b,w,l in isolotti:
        out |= ((x-a)/(w-m))**2+((d-b)/(l-m))**2 < 1.
    return out


costa_x, costa_d = (-60.,-30.,-20.,-12.,-6.,2.,10.,20.,32.), (47.,51.,54.,59.5,64.,68.5,71.5,73.8,74.6)


def nord_d(x):
    """The north shore of the city as a function of x."""
    return np.interp(x,costa_x,costa_d)


# --- Plan geometry -------------------------------------------------------------------------------

def world(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


def half(loop, u, v, c):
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


def ritaglio(loop, t):
    """Move every side of a convex outline inwards."""
    out = loop
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        n = hypot(c-a,e-b)
        if n > 1e-6 and out:
            u, v = (e-b)/n, -(c-a)/n
            out = half(out,u,v,a*u+b*v-t)
    return out


def allarga(loop, t):
    """Move every side of a convex outline outwards."""
    out = []
    for (a,b),(c,e),(g,h) in zip(loop[-1:]+loop[:-1],loop,loop[1:]+loop[:1]):
        n, m = hypot(c-a,e-b), hypot(g-c,h-e)
        u, v, p, q = (e-b)/n, (a-c)/n, (h-e)/m, (c-g)/m
        k = 1.+u*p+v*q
        out.append((c+t*(u+p)/max(.35,k),e+t*(v+q)/max(.35,k)))
    return out


def area(loop):
    return .5*sum(a*e-c*b for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))


def middle(loop):
    return sum(p[0] for p in loop)/len(loop), sum(p[1] for p in loop)/len(loop)


def sottile(loop, least=.5):
    """Whether a plot is too thin for a house."""
    return 4*pi*area(loop) < least*sum(hypot(p[0]-q[0],p[1]-q[1]) for p,q in zip(loop,loop[1:]+loop[:1]))**2


def tidy(loop, least=.12):
    """Drop the short sides that clipping leaves behind."""
    out = list(loop)
    while len(out) > 2:
        n, i = min((hypot(q[0]-p[0],q[1]-p[1]),i) for i,(p,q) in enumerate(zip(out,out[1:]+out[:1])))
        if n > least:
            return out
        del out[i]
    return []


def cut(loop, rng, gap, skew=.09):
    """Cut a block across its longer side and leave a lane between the parts."""
    a, b = max(zip(loop,loop[1:]+loop[:1]), key=lambda e: hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]))
    way = atan2(b[1]-a[1],b[0]-a[0])
    def span(t):
        s = [x*cos(t)+d*sin(t) for x,d in loop]
        return max(s)-min(s)
    if span(way+pi/2) > span(way):
        way += pi/2
    size = span(way)
    way += rng.gauss(0.,skew)
    u, v = cos(way), sin(way)
    x, d = middle(loop)
    c = x*u+d*v+rng.uniform(-.12,.12)*size
    return half(loop,u,v,c-gap/2), half(loop,-u,-v,-c-gap/2)


def isolati(loop, rng, plot=5.6):
    """Divide a quarter into blocks along narrow lanes and each block into houses."""
    if len(loop) < 3:
        return []
    size = area(loop)
    if size < plot*rng.uniform(.72,1.5):
        return [loop]
    gap = rng.uniform(.7,1.) if size > 70 else rng.uniform(.4,.62) if size > 24 else 0.
    return [house for part in cut(loop,rng,gap) for house in isolati(part,rng,plot)]


# --- What the camera sees ------------------------------------------------------------------------

grid, west, south = .2, -38., -70.
roofs = np.full((430,520),-99.)


def segna(loop, h):
    """Remember how tall the town is here, so nothing is drawn behind it."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(429,int((v-west)/grid))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(519,int((v-south)/grid))) for v in (min(ds),max(ds))]
    x = west+grid*(np.arange(i0,i1+1)+.5)[:,None]
    d = south+grid*(np.arange(j0,j1+1)+.5)[None,:]
    mask = np.broadcast_to(dentro(loop,x+0.*d,d+0.*x),(i1-i0+1,j1-j0+1))
    part = roofs[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def quota(x, d):
    i, j = int((x-west)/grid), int((d-south)/grid)
    return roofs[i,j] if 0 <= i < 430 and 0 <= j < 520 else -99.


def visto(x, d, z, slack=.25):
    """Whether the camera sees a point over the houses in front of it."""
    u, v = -x, -(focus+d)
    n = hypot(u,v)
    return all(z+.268*s+slack > quota(x+u/n*s,d+v/n*s) for s in (.35,.7,1.1,1.6,2.2,3.,4.,5.2,6.6,8.2,10.,12.))


def in_vista(x, d, z=1., margin=1.4):
    """Inside the full frame, with room for the camera to move."""
    u, top = lens.see(x,d,z)
    return -21.1-margin < u < 21.1+2.*margin and top < 1.05


def verso(a, b):
    """How squarely a wall faces the camera."""
    x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    u, v = -x, -(focus+d)
    return ((b[1]-a[1])*u-(b[0]-a[0])*v)/max(1e-6,hypot(b[0]-a[0],b[1]-a[1])*hypot(u,v))


def muro(f, a, b):
    """A frame on the wall from a to b, and its length."""
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,0.,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])


# --- Masonry -------------------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisma(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def rettangolo(w, l, d=0.):
    return [(-w*.5,d),(w*.5,d),(w*.5,d+l),(-w*.5,d+l)]


def tornio(f, rows, mat, n=12, x=0., d=0., turn=0.):
    """A turned body from rings of (z, radius), foot to top."""
    points = [(x+r*cos(2*pi*(i+turn)/n),d+r*sin(2*pi*(i+turn)/n),z) for z,r in rows for i in range(n)]
    faces = [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(rows)-1) for i in range(n)]
    if rows[-1][1] > .012:
        faces.append(tuple(range(n*(len(rows)-1),n*len(rows))))
    f.shape(points,faces,mat)


def sagoma(w, h, stile):
    """Outline of an opening from the left foot over the head: retta, tonda or the ogee arch of Venice."""
    if stile == 'retta':
        return [(-w*.5,0.),(-w*.5,h),(w*.5,h),(w*.5,0.)]
    if stile == 'tonda':
        return [(-w*.5,0.)]+[(-w*.5*cos(pi*i/6),h-w*.5+w*.5*sin(pi*i/6)) for i in range(7)]+[(w*.5,0.)]
    side = [(w*a,h+w*b) for a,b in ((-.5,-.92),(-.47,-.66),(-.37,-.47),(-.21,-.33),(-.085,-.19),(0.,0.))]
    return [(-w*.5,0.)]+side+[(-x,z) for x,z in side[-2::-1]]+[(w*.5,0.)]


def luce(f, x, z, w, h, stile, glass, bordo=.03, mat='Istria', d=0., depth=1.):
    """One opening with a moulded frame. bordo=0 leaves the frame out."""
    line = [(x+a,z+b) for a,b in sagoma(w,h,stile)]
    f.face([(a,d-.012,b) for a,b in reversed(line)],glass)
    if not bordo:
        return
    points, faces = [], []
    for i,(p,q) in enumerate(line):
        a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
        u, v = b[0]-a[0], b[1]-a[1]
        s = bordo/max(1e-5,hypot(u,v))
        points += [(p-v*s*e,d-.004-bordo*k,q+u*s*e) for e,k in ((0.,0.),(0.,depth),(1.,depth*.66),(1.,0.))]
        if i:
            k = 4*(i-1)
            faces += [(k+j,k+j+1,k+j+5,k+j+4) for j in range(3)]
    f.shape(points,faces,mat)


def falda(f, a, b, c, e, mat, step=.17, thick=.026):
    """One slope of a tile roof with rounded rows. a-b is the eave, e-c the ridge above it, which may be a point."""
    points = [a,b,c] if hypot(c[0]-e[0],c[1]-e[1]) < .02 else [a,b,c,e]
    f.face(points,mat)
    n = hypot(b[0]-a[0],b[1]-a[1])
    if n < .3 or not step:
        return
    u, v = (b[0]-a[0])/n, (b[1]-a[1])/n
    s0, s1 = ((p[0]-a[0])*u+(p[1]-a[1])*v for p in (e,c))
    up = [(p[0]-a[0]-s*u,p[1]-a[1]-s*v,p[2]-a[2]) for p,s in ((e,s0),(c,s1))]
    count = max(2,round(n/step))
    for i in range(count):
        s = n*(i+.5)/count
        t = min(1.,s/max(.01,s0),(n-s)/max(.01,n-s1))
        if t < .1:
            continue
        q = min(1.,max(0.,(s-s0)/max(.01,s1-s0)))
        rise = [t*(up[0][k]*(1-q)+up[1][k]*q) for k in range(3)]
        foot = a[0]+u*s, a[1]+v*s, a[2]+(b[2]-a[2])*s/n
        w = .27*n/count
        f.shape([(foot[0]+r*u+k*rise[0],foot[1]+r*v+k*rise[1],foot[2]+k*rise[2]+h) for k in (0.,1.) for r,h in ((-w,.0),(0.,thick),(w,.0))],
                [(0,1,4,3),(1,2,5,4),(0,2,1)],('Coppi chiari','Coppi','Coppi rosa')[(i*7+round(9*a[0]))%3] if mat != 'Piombo' else mat)


def padiglione(f, loop, z, rise=.34, over=.09, mat='Coppi', step=.17):
    """Hipped tile roof over a convex plot. Returns the ridge as two points."""
    eave = allarga(loop,over)
    if len(eave) == 4:
        long = [hypot(q[0]-p[0],q[1]-p[1]) for p,q in zip(eave,eave[1:]+eave[:1])]
        if long[0]+long[2] < long[1]+long[3]:
            eave = eave[1:]+eave[:1]
        a, b, c, e = eave
        m, n = ((a[0]+e[0])*.5,(a[1]+e[1])*.5), ((b[0]+c[0])*.5,(b[1]+c[1])*.5)
        span = max(.1,hypot(n[0]-m[0],n[1]-m[1]))
        w = area(eave)/span*.5
        t, top = min(.5,w/span), z+rise*w
        r, s = [(m[0]+(n[0]-m[0])*k,m[1]+(n[1]-m[1])*k,top) for k in (t,1.-t)]
        low = [(*p,z-rise*over*.6) for p in eave]
        for p,q,g,h in ((low[0],low[1],s,r),(low[1],low[2],s,s),(low[2],low[3],r,s),(low[3],low[0],r,r)):
            falda(f,p,q,g,h,mat,step)
        ridge = r, s
        hips = [(low[0],r),(low[3],r),(low[1],s),(low[2],s)]
    else:
        x, d = middle(eave)
        w = 2*area(eave)/sum(hypot(p[0]-q[0],p[1]-q[1]) for p,q in zip(eave,eave[1:]+eave[:1]))
        top = x, d, z+rise*w
        low = [(*p,z-rise*over*.6) for p in eave]
        for p,q in zip(low,low[1:]+low[:1]):
            falda(f,p,q,top,top,mat,step)
        ridge, hips = (top,top), [(p,top) for p in low]
    f.face([(*p[:2],p[2]-.004) for p in low[::-1]],'Legno')
    if step:
        for p,q in hips+([ridge] if ridge[0] != ridge[1] else []):
            f.tube((p[0],p[1],p[2]+.012),(q[0],q[1],q[2]+.012),.032,'Coppi chiari',n=4)
    return ridge


def capanna(f, loop, z, wall, rise=.34, over=.08, mat='Coppi', step=.17):
    """Gabled tile roof over a plot with four corners. Returns the ridge."""
    long = [hypot(q[0]-p[0],q[1]-p[1]) for p,q in zip(loop,loop[1:]+loop[:1])]
    a, b, c, e = loop if long[0]+long[2] >= long[1]+long[3] else loop[1:]+loop[:1]
    m, n = ((a[0]+e[0])*.5,(a[1]+e[1])*.5), ((b[0]+c[0])*.5,(b[1]+c[1])*.5)
    span = hypot(n[0]-m[0],n[1]-m[1])
    w = area([a,b,c,e])/span*.5
    top, u, v = z+rise*w, (n[0]-m[0])/span*over, (n[1]-m[1])/span*over
    for p,q,r in ((e,a,m),(b,c,n)):
        f.face([(*p,z),(*q,z),(*r,top)],wall)
    m, n = (m[0]-u,m[1]-v,top), (n[0]+u,n[1]+v,top)
    for p,q,g,h,s in ((a,b,n,m,1.),(c,e,m,n,-1.)):
        o, t = (v*s,-u*s), rise*over*.7
        falda(f,(p[0]-s*u+o[0],p[1]-s*v+o[1],z-t),(q[0]+s*u+o[0],q[1]+s*v+o[1],z-t),g,h,mat,step)
    f.tube((*m[:2],top+.012),(*n[:2],top+.012),.032,'Coppi chiari',n=4)
    return m, n


def balcone(f, x, z, w, reach=.15, h=.16, mat='Istria', rng=None):
    """Stone balcony with balusters, and sometimes geraniums."""
    f.box(x,-reach*.5,z-.022,w,reach,.044,mat)
    f.box(x,-reach+.016,z+h,w,.032,.024,mat)
    n = max(3,round(w/.085))
    for i in range(n+1):
        f.tube((x+w*(i/n-.5)*.96,-reach+.016,z),(x+w*(i/n-.5)*.96,-reach+.016,z+h),.011,mat,n=3)
    for s in (-1,1):
        f.box(x+s*(w*.5-.014),-reach*.5,z+h,.028,reach,.024,mat)
    if rng:
        g = f.child(name='Terrace flowers • balconi')
        for i in range(max(3,round(w/.12))):
            g.lump(x+w*rng.uniform(-.44,.44),-reach-.012,z+h*.8,.05,.042,.055,rng.choice(('Leccio 4','Geranio 1','Geranio 2','Leccio 3','Geranio 0')),rng,n=5,bands=2)


def polifora(f, x, z, n, p, h, stile, rng, loggia=True):
    """The row of lights of the great hall, on slender columns in one field of white stone."""
    w = n*p
    f.box(x,-.014,z+h*.52,w+.08,.032,h*1.04+.04,'Istria')
    tall = (.8 if stile == 'ogiva' else .95)*h
    for i in range(n):
        luce(f,x+(i+.5)*p-w*.5,z,.76*p,tall,stile,vetro(rng,True),0.,d=-.02)
    for i in range(n+1):
        f.tube((x+i*p-w*.5,-.05,z),(x+i*p-w*.5,-.05,z+tall-.7*p),.02,'Marmo',n=5)
        if stile == 'ogiva' and 0 < i < n:
            f.face([(x+i*p-w*.5+.2*p*cos(pi*k/4)*(1. if k%2 else .7),-.034,z+.87*h+.2*p*sin(pi*k/4)*(1. if k%2 else .7)) for k in range(8)],'Ombra')
    if loggia:
        balcone(f,x,z,w+.1)


def finestra(f, x, z, w, h, stile, shut, rng, rich=True):
    """A window in a white stone frame, with shutters when it is a plain one."""
    if rich:
        luce(f,x,z,w,h,stile,vetro(rng),.03)
        f.box(x,-.03,z-.02,w+.1,.06,.03,'Istria')
    else:
        panel(f,x,-.008,z+h*.5,w+.07,h+.07,'Istria')
        panel(f,x,-.014,z+h*.5,w,h,vetro(rng))
    if stile == 'retta' and shut and rng.random() < .72:
        for s in (-1,1):
            f.box(x+s*w*.78,-.02,z+h*.5,w*.48,.02,h*1.02,shut)


def camino(f, x, d, z, h, mat='Crema', rng=None):
    """The bell-shaped chimney pots that caught the sparks."""
    s = .15*h**.5
    f.box(x,d,z+.36*h,s,s*1.15,h*.78,mat)
    tornio(f,[(z+.7*h,.42*s),(z+1.02*h,1.02*s),(z+1.12*h,1.02*s),(z+1.12*h,.8*s)],'Mattone chiaro' if rng and rng.random() < .4 else mat,8,x,d)


def altana(f, x, d, z, w, l, rng):
    """A wooden terrace on brick or timber posts above the ridge."""
    h = .42
    for a in (-1,1):
        for b in (-1,1):
            f.box(x+a*w*.46,d+b*l*.46,z+h*.5-.12,.035,.035,h+.24,'Legno')
    f.box(x,d,z+h,w,l,.035,'Tavole')
    for a,b,u,v in ((0.,-1,w,.022),(0.,1,w,.022),(-1,0.,.022,l),(1,0.,.022,l)):
        for t in (.12,.24):
            f.box(x+a*w*.5,d+b*l*.5,z+h+t,u,v,.022,'Legno')
    for a in (-1,0,1):
        for b in (-1,1):
            f.box(x+a*w*.48,d+b*l*.5,z+h+.13,.022,.022,.26,'Legno')
    if rng.random() < .5:
        g = f.child(name='Terrace flowers • altane')
        for i in range(5):
            g.lump(x+w*rng.uniform(-.4,.4),d+l*rng.choice((-.38,.38)),z+h+.1,.07,.07,.09,rng.choice(('Leccio 4','Geranio 1','Leccio 3','Geranio 2')),rng,n=5,bands=2)


def statua(f, x, d, z, h, mat='Marmo'):
    tornio(f,[(z,.17*h),(z+.12*h,.15*h),(z+.4*h,.1*h),(z+.64*h,.135*h),(z+.78*h,.09*h),(z+.82*h,.04*h)],mat,6,x,d)
    f.lump(x,d,z+.9*h,.075*h,.075*h,.1*h,mat,n=5,bands=2)
    f.tube((x+.12*h,d,z+.66*h),(x+.2*h,d-.05*h,z+.95*h),.03*h,mat,n=3)


def croce(f, x, d, z, h, mat='Oro'):
    f.box(x,d,z+h*.5,.09*h,.09*h,h,mat)
    f.box(x,d,z+h*.66,h*.5,.09*h,.09*h,mat)


def cupola(f, name, z, r, rise, mat='Piombo', n=40, m=12, ribs=16, stop=.16, rib=.03, x=0., d=0., belly=0.):
    """Smooth lead dome with raised seams. belly makes it an onion."""
    rows = []
    for j in range(m+1):
        t = j/m*(pi/2-stop)
        rows.append((z+rise*sin(t),r*cos(t)*(1.+belly*sin(2.4*t))))
    points = [tuple(f.p(x+q*cos(2*pi*i/n),d+q*sin(2*pi*i/n),h)) for h,q in rows for i in range(n)]
    faces = [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(m) for i in range(n)]
    faces.append(tuple(range(n*m,n*m+n)))
    mesh(name,points,faces,mat,True)
    for k in range(ribs):
        a = 2*pi*(k+.5)/ribs
        c, s = cos(a), sin(a)
        f.shape([(x+(q+e)*c-o*s,d+(q+e)*s+o*c,h+.4*e) for h,q in rows for o,e in ((-rib*.6,-.004),(0.,rib),(rib*.6,-.004))],
                [(3*j+i,3*j+i+1,3*j+i+4,3*j+i+3) for j in range(m) for i in (0,1)],mat)
    return rows[-1]


def campanile(f, h, w, *, canna='Mattone', cella='Istria', cima='Rame verde', forma='piramide', archi=2, fusto=.6, attico=0.,
              lean=(0.,0.), lesene=2):
    """A bell tower. lean tilts it, as so many do on this ground."""
    g = f.child()
    g.z = xyz(lean[0],lean[1],1.)
    z, bell = fusto*h, .14*h
    prisma(g,rettangolo(w,w,-w*.5),-.5,z,canna)
    for i in range(4):
        s = g.child(turn=90.*i)
        for j in range(lesene+1):
            s.box(w*(j/lesene-.5)*.88,-w*.5-.012*w,z*.5+.01*h,w*.11,.05*w,z*.95,canna)
        for j in range(4):
            panel(s,w*.22*(1 if lesene == 2 else 0),-w*.5-.004,z*(.24+.2*j),.05*w,.05*h,'Ombra')
    g.box(0.,0.,.03*h,w*1.08,w*1.08,.06*h,'Istria')
    g.box(0.,0.,z,w*1.13,w*1.13,.016*h,'Istria')
    prisma(g,rettangolo(w*.96,w*.96,-w*.48),z,z+bell,cella)
    for i in range(4):
        s = g.child(turn=90.*i)
        p = .84*w/archi
        for j in range(archi):
            luce(s,(j+.5)*p-.42*w,z+.02*h,.72*p,bell*.78,'tonda','Ombra',.05*w,cella,-w*.48)
    z += bell
    g.box(0.,0.,z+.008*h,w*1.18,w*1.18,.022*h,'Istria')
    z += .019*h
    if attico:
        prisma(g,rettangolo(w*.92,w*.92,-w*.46),z,z+attico*h,canna)
        for i in range(4):
            panel(g.child(turn=90.*i),0.,-w*.465,z+attico*h*.5,w*.5,attico*h*.62,'Istria')
        z += attico*h
        g.box(0.,0.,z+.006*h,w*1.04,w*1.04,.014*h,'Istria')
        z += .013*h
    if forma == 'piramide':
        a = w*.46
        g.shape([(-a,-a,z),(a,-a,z),(a,a,z),(-a,a,z),(0.,0.,h*.94)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],cima)
    elif forma == 'cono':
        tornio(g,[(z,.42*w),(z+.2*(h*.94-z),.36*w),(h*.94,.012*w)],cima,10)
    elif forma == 'cipolla':
        tornio(g,[(z,.4*w),(z+.05*h,.4*w)],cella,8,turn=.5)
        top = h*.94-z-.05*h
        tornio(g,[(z+.05*h+top*a,b*w) for a,b in ((0.,.42),(.16,.5),(.34,.47),(.52,.33),(.68,.17),(.82,.07),(1.,.02))],cima,12)
    else:
        padiglione(g,rettangolo(w,w,-w*.5),z,.5,.06*w,'Coppi',0.)
    return g, h*.94


# --- Santa Maria della Salute --------------------------------------------------------------------

church = Frame('Santa Maria della Salute',2.6,1.7,0.,-55.)
body, floor, eave = 2.73, .5, 3.6      # apothem of the octagon, top of the steps, main cornice


def scalinata(f):
    """The great flight of steps down to the canal, on three sides of the church."""
    steps = 7
    for i in range(steps):
        t = i/(steps-1.)
        a, w = 5.55-1.15*t, 3.75-.75*t
        loop = [(-w,-a),(w,-a),(w+.95,-a+1.3),(w+.95,2.2),(-w-.95,2.2),(-w-.95,-a+1.3)]
        prisma(f,loop,floor*i/steps-(.35 if not i else .02),floor*(i+1)/steps,'Istria' if i%2 else 'Marmo','Marmo' if i == steps-1 else 'Istria')


def frontone(f, d, z, w, h, depth, mat='Istria'):
    """A pediment with a raking cornice."""
    f.prism([(-w*.5,z),(w*.5,z),(0.,z+h)],d,depth,mat)
    f.face([(-w*.5+.14,d-.004,z+.05),(w*.5-.14,d-.004,z+.05),(0.,d-.004,z+h-.08)],'Marmorino')
    for s in (-1,1):
        f.beam((s*w*.54,d-.04,z+.005),(0.,d-.04,z+h+.03),.055,.13,mat)
    f.box(0.,d-.02,z-.03,w*1.08,.16,.07,mat)


def facciata_salute(f):
    """A triumphal arch: four giant half columns, the tall portal, niches with saints and the Virgin on top."""
    g = f.child(0.,-body-.72)
    g.box(0.,.45,floor+1.5,3.02,.9,3.,'Marmorino')
    for s in (-1,1):
        for x in (.62,1.33):
            g.box(s*x,-.06,floor+.25,.34,.3,.5,'Istria')
            g.tube((s*x,-.07,floor+.5),(s*x,-.07,floor+2.45),.118,'Marmo',.1,n=10)
            g.box(s*x,-.08,floor+.53,.29,.27,.06,'Istria')
            g.tube((s*x,-.07,floor+2.45),(s*x,-.07,floor+2.62),.1,'Marmo',.17,n=8)
            g.box(s*x,-.08,floor+2.65,.33,.3,.06,'Istria')
        for z,h in ((.62,.62),(1.62,.56)):
            luce(g,s*.975,floor+z,.27,h,'tonda','Istria in ombra',.03,'Marmo')
            statua(g,s*.975,-.05,floor+z+.01,h*.82)
    luce(g,0.,floor+.02,.92,2.28,'tonda','Istria in ombra',.07,'Marmo')
    luce(g,0.,floor+.02,.5,1.24,'retta','Bronzo',.05,'Marmo',-.02)
    frontone(g,-.05,floor+1.32,.68,.2,.08)
    luce(g,0.,floor+1.66,.44,.46,'tonda','Vetrata',.03,'Marmo',-.015)
    g.box(0.,.38,floor+2.76,3.16,1.12,.16,'Istria')
    g.box(0.,.38,floor+2.9,3.26,1.22,.1,'Marmo')
    frontone(g,-.2,floor+3.,3.12,.74,1.1)
    statua(g,0.,-.1,floor+3.74,.62)
    for s in (-1,1):
        statua(g,s*1.42,-.12,floor+2.98,.46)
        g.lump(s*.42,-.24,floor+3.22,.15,.05,.12,'Marmo',n=6)


def cappella(f, i):
    """One of the radiating chapels: a small temple front with a thermal window."""
    g = f.child(turn=45.*i).child(0.,-body-.86)
    top = floor+2.36
    g.box(0.,.46,(floor+top)*.5,1.9,.92,top-floor,'Marmorino')
    for s in (-1,1):
        for x,w in ((.87,.13),(.4,.1)):
            g.box(s*x,-.03,(floor+top)*.5,w,.08,top-floor,'Marmo')
        luce(g,s*.64,floor+.42,.24,.78,'tonda','Istria in ombra',.028,'Marmo')
        statua(g,s*.64,-.04,floor+.43,.56)
        luce(g,s*.64,floor+1.42,.22,.42,'retta','Vetrata',.028,'Marmo')
    luce(g,0.,floor+.3,.5,1.02,'tonda','Vetrata',.045,'Marmo')
    # The thermal window, a half round with two mullions.
    luce(g,0.,floor+1.5,.66,.52,'tonda','Vetrata',.045,'Marmo')
    for s in (-1,1):
        g.box(s*.12,-.03,floor+1.74,.035,.04,.46,'Marmo')
    frontone(g,-.05,top+.06,1.98,.5,.4)
    for s in (-1,1):
        g.face([(s*1.02,.0,top+.04),(s*1.02,1.1,top+.04),(0.,1.1,top+.56),(0.,.0,top+.56)][::s],'Piombo')
    statua(g,0.,.04,top+.56,.4)
    for s in (-1,1):
        statua(g,s*.88,.03,top+.1,.36)


def voluta(f, a):
    """One of the great scrolls that carry the thrust of the dome."""
    g = f.child(turn=degrees(a))
    turns = [(2.86+q*cos(t),4.08+q*sin(t)) for q,t in ((.44,-1.9+.33*i) for i in range(9))]
    side = [(1.98,eave),(2.72,eave)]+turns+[(2.6,4.72),(2.42,5.02),(2.3,5.42),(1.98,5.46)]
    n, w = len(side), .115
    points = [(s*w,-q,z) for s in (-1,1) for q,z in side]
    g.shape(points,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],'Istria')
    for s in (-1,1):
        coil = [(s*(w+.012),-(2.86+(.4-.034*i)*cos(-1.7+.56*i)),4.08+(.4-.034*i)*sin(-1.7+.56*i)) for i in range(11)]
        g.line(coil,.036,'Marmo',n=4)
    g.box(0.,-2.8,4.56,.26,.3,.1,'Marmo')
    statua(g,0.,-2.8,4.6,.5)


def tamburo(f):
    """Drum, lead dome and lantern."""
    k = 1./cos(pi/8)
    tornio(f,[(floor,body*k),(eave-.1,body*k)],'Marmorino',8,turn=.5)
    for q,z,h in ((.12,eave-.16,.1),(.2,eave-.04,.1)):
        tornio(f,[(z,(body+q)*k),(z+h,(body+q)*k)],'Istria',8,turn=.5)
    tornio(f,[(eave+.06,(body+.14)*k),(eave+.34,2.1*k)],'Piombo',8,turn=.5)
    r = 2.04
    tornio(f,[(eave,r*k),(5.52,r*k)],'Marmorino',8,turn=.5)
    for z,q,h in ((eave+.34,.05,.1),(5.44,.08,.09),(5.53,.2,.1)):
        tornio(f,[(z,(r+q)*k),(z+h,(r+q)*k)],'Istria',8,turn=.5)
    for i in range(8):
        g = f.child(turn=45.*i).child(0.,-r)
        for s in (-1,1):
            luce(g,s*.4,4.16,.4,1.02,'tonda','Vetrata',.05,'Marmo')
        for x in (-.8,0.,.8):
            g.box(x,-.03,4.72,.1,.08,1.5,'Marmo')
    tornio(f,[(5.63,2.08),(5.84,2.08),(5.86,2.16),(5.92,2.16)],'Istria',40)
    z, q = cupola(f,'Salute • cupola maggiore',5.9,2.08,2.3,n=56,m=16,ribs=16,stop=.21)
    tornio(f,[(z-.05,.6),(z+.1,.6),(z+.1,.52)],'Istria',16)
    for i in range(8):
        a = 2*pi*(i+.5)/8
        tornio(f,[(z+.1,.045),(z+.16,.05),(z+.42,.006)],'Marmo',5,.55*cos(a),.55*sin(a))
        luce(f.child(turn=45.*i).child(0.,-.36),0.,z+.16,.15,.72,'tonda','Vetrata',.024,'Marmo')
    tornio(f,[(z+.1,.39),(z+1.02,.39),(z+1.02,.47),(z+1.1,.47)],'Istria',8,turn=.5)
    top = z+1.1
    cupola(f,'Salute • lanterna',top,.41,.46,n=20,m=6,ribs=8,stop=.12,rib=.015)
    f.lump(0.,0.,top+.5,.09,.09,.09,'Oro',n=8,bands=4)
    statua(f,0.,0.,top+.56,.62,'Marmo')
    return top+1.18


def presbiterio(f):
    """Choir with two apses, the small dome and the twin bell towers behind it."""
    f.box(0.,4.5,(floor+3.3)*.5,3.1,4.3,3.3-floor,'Marmorino')
    f.box(0.,4.5,3.36,3.3,4.5,.14,'Istria')
    padiglione(f,rettangolo(3.1,4.3,2.35),3.4,.3,.08,'Piombo',.3)
    for s in (-1,1):
        tornio(f,[(floor-.6,1.18),(2.9,1.18),(2.9,1.28),(3.02,1.28),(3.5,.1)],'Marmorino',18,s*1.5,4.3)
        tornio(f,[(3.03,1.3),(3.55,.06)],'Piombo',18,s*1.5,4.3)
        for j in range(5):
            a = pi*(j+.5)/5-pi/2
            g = f.child(s*1.5,4.3,0.,degrees(a)+90. if s > 0 else -90.-degrees(a)).child(0.,-1.185)
            luce(g,0.,1.35,.3,.95,'tonda','Vetrata',.035,'Marmo')
            g.box(.36,-.02,1.75,.07,.06,2.3,'Marmo')
    tornio(f,[(3.3,1.36),(4.62,1.36),(4.62,1.47),(4.74,1.47)],'Marmorino',24,0.,4.3)
    for j in range(8):
        luce(f.child(0.,4.3,0.,45.*j+22.5).child(0.,-1.35),0.,3.62,.28,.74,'tonda','Vetrata',.035,'Marmo')
    z, q = cupola(f,'Salute • cupola minore',4.72,1.38,1.36,n=40,m=12,ribs=12,stop=.17,d=4.3)
    tornio(f,[(z-.03,.24),(z+.42,.24),(z+.42,.3),(z+.48,.3),(z+.76,.02)],'Istria',8,0.,4.3)
    croce(f,0.,4.3,z+.74,.34)
    for s in (-1,1):
        g = f.child(s*1.56,6.1)
        prisma(g,rettangolo(.72,.72,-.36),floor-.6,5.05,'Marmorino')
        for i in range(4):
            h = g.child(turn=90.*i)
            for x in (-.31,.31):
                h.box(x,-.37,2.7,.09,.05,4.6,'Marmo')
            panel(h,0.,-.365,3.6,.14,.36,'Ombra')
            panel(h,0.,-.365,2.4,.14,.36,'Ombra')
            luce(h,0.,5.24,.32,.72,'tonda','Ombra',.045,'Marmo',-.335)
        g.box(0.,0.,5.1,.88,.88,.12,'Istria')
        prisma(g,rettangolo(.67,.67,-.335),5.14,6.12,'Istria')
        g.box(0.,0.,6.16,.84,.84,.1,'Istria')
        tornio(g,[(6.2,.36),(6.34,.38),(6.5,.35),(6.66,.24),(6.78,.12),(6.86,.13),(7.,.015)],'Piombo',12)
        croce(g,0.,0.,6.98,.32)


def salute():
    f = church
    scalinata(f)
    facciata_salute(f)
    for i in (1,2,3,5,6,7):
        cappella(f,i)
    for i in range(8):
        for s in (-1,1):
            voluta(f,2*pi*(i+.5)/8+s*.165)
    top = tamburo(f)
    presbiterio(f)
    for loop,h in ((rettangolo(7.4,7.4,-3.7),3.4),(rettangolo(4.4,4.4,-2.2),6.),(rettangolo(5.4,5.,2.2),3.5)):
        segna([world(f,*p) for p in loop],h)
    return top


# --- Dogana and Seminario ------------------------------------------------------------------------

def dogana():
    """The customs house: parallel warehouses that narrow to the point, a white porch and the golden globe."""
    f = Frame('Punta della Dogana')
    near, far, naves = 8.5, 17.1, 9
    def at(t, s):
        """t along the point, s 0 on the Grand Canal side and 1 on the Giudecca side."""
        d = near+(far-near)*t
        lo = float(destra(d))+.42
        return lo+(min(float(canale(d))-.5,lo+5.8-4.4*t)-lo)*s, d
    for i in range(naves):
        t, u = i/naves, (i+1)/naves
        k = misura(near+(far-near)*t)
        z = suolo(near+(far-near)*u)
        a, b, c, e = loop = [at(t,0.),at(t,1.),at(u,1.),at(u,0.)]
        h, top = z+.96*k, z+1.34*k
        prisma(f,loop,z-.7,h,('Mattone chiaro','Terra','Salmone')[i%3])
        m, p = ((a[0]+e[0])*.5,(a[1]+e[1])*.5,top), ((b[0]+c[0])*.5,(b[1]+c[1])*.5,top)
        falda(f,(*a,h),(*b,h),p,m,'Coppi',.16)
        falda(f,(*c,h),(*e,h),m,p,'Coppi',.16)
        f.face([(*e,h),(*a,h),m],'Istria')
        f.face([(*b,h),(*c,h),p],'Istria')
        f.tube((m[0],m[1],top+.01),(p[0],p[1],top+.01),.03,'Coppi chiari',n=4)
        g, w = muro(f,e,a)
        luce(g,0.,z,.42*k,.74*k,'tonda','Scuri verdi',.05,'Istria')
        for s in (-1,1):
            g.box(s*w*.47,-.02,(z+h)*.5,.07,.06,h-z,'Istria')
        segna(loop,top-.1)
    # The tower on the point: two bronze giants hold up the globe, and Fortune turns on it in the wind.
    d, k = 17.7, 1.36
    g = Frame('Punta della Dogana • torre',float(destra(d)+canale(d))*.5-.1,d,suolo(18.),-14.)
    prisma(g,rettangolo(1.5*k,1.5*k,-.75*k),-.7,.05,'Istria')
    for s in (-1,1):
        for y in (-1,1):
            g.tube((s*.58*k,y*.58*k,0.),(s*.58*k,y*.58*k,.9*k),.06*k,'Marmo',n=8)
    g.box(0.,0.,.5*k,.92*k,.92*k,1.*k,'Istria')
    for i in range(4):
        s = g.child(turn=90.*i)
        luce(s,0.,.06,.4*k,.74*k,'tonda','Porta',.05*k,'Marmo',-.46*k)
        luce(s,0.,1.12*k,.26*k,.44*k,'tonda','Ombra',.04*k,'Marmo',-.41*k)
        for x in (-.37,.37):
            s.box(x*k,-.42*k,1.4*k,.08*k,.05*k,.7*k,'Marmo')
    g.box(0.,0.,1.02*k,1.5*k,1.5*k,.14*k,'Marmo')
    prisma(g,rettangolo(.82*k,.82*k,-.41*k),1.08*k,1.76*k,'Istria')
    g.box(0.,0.,1.8*k,1.02*k,1.02*k,.12*k,'Marmo')
    for s in (-1,1):
        statua(g,s*.2*k,0.,1.86*k,.42*k,'Bronzo')
    tornio(g,[(2.52*k+.36*k*sin(pi*(j/9-.5)),max(.001,.36*k*cos(pi*(j/9-.5)))) for j in range(10)],'Oro',18)
    statua(g,0.,0.,2.86*k,.52*k,'Bronzo')
    g.face([(.02,0.,3.12*k),(.28*k,0.,3.06*k),(.28*k,0.,3.32*k),(.02,0.,3.3*k)],'Oro')


def seminario():
    """The Patriarchal Seminary, plain and low, between the church and the customs house."""
    z, h = suolo(8.), 1.62
    f = Frame('Seminario Patriarcale',0.,0.,z)
    lot = [(float(destra(4.9))+.55,4.9),(1.5,6.9),(.9,9.),(float(destra(8.))+.5,8.)]
    prisma(f,lot,-.6,h,'Avorio')
    padiglione(f,lot,h,.26,.1)
    segna(lot,z+h+.2)
    for a,b in ((lot[0],lot[1]),(lot[3],lot[0])):
        g, w = muro(f,a,b)
        n = max(2,round(w/.46))
        for q in (.03,.56,1.08):
            g.box(0.,-.02,q*h if q < 1. else h-.02,w+.04,.07,.05,'Istria')
        for i in range(n):
            u = ((i+.5)/n-.5)*w
            luce(g,u,.12,.22,.52,'tonda' if i != n//2 else 'retta','Porta' if i == n//2 else vetri[(i*3)%5],.035)
            luce(g,u,.98,.19,.36,'retta',vetri[(i*2+1)%5],.03)


# --- San Marco and San Giorgio -------------------------------------------------------------------

def campanile_san_marco():
    f = Frame('Campanile di San Marco',-8.55,26.,suolo(26.),-20.)
    g, top = campanile(f,7.3,.86,archi=4,fusto=.52,attico=.09,lesene=4)
    f.box(0.,-.62,.2,1.,.42,.4,'Istria')                       # the Loggetta at its foot
    statua(g,0.,0.,top-.02,.52,'Oro')
    for s in (-1,1):
        g.face([(0.,.02,top+.2),(s*.17,.03,top+.42),(s*.14,.03,top+.14)][::s],'Oro')
    segna([world(f,*p) for p in rettangolo(.86,.86,-.43)],suolo(26.)+5.)


def palazzo_ducale():
    """Two tiers of white arcades carry a wall of pink and white lozenges under a crest of merlons."""
    z = suolo(28.2)
    f = Frame('Palazzo Ducale',-6.95,28.45,z,-20.)
    w, l, h = 3.1, 2.7, 1.86
    prisma(f,rettangolo(w,l),-.6,.86,'Istria in ombra')
    prisma(f,rettangolo(w,l),.86,h,'Rosa ducale','Coppi scuri')
    for g,span,bays in ((f,w,13),(f.child(w*.5,l*.5,0.,90.),l,11)):
        p = span/bays
        for i in range(bays):
            x = (i+.5)*p-span*.5
            luce(g,x,.0,.72*p,.38,'ogiva','Ombra',.03,'Istria')
        for i in range(2*bays):
            x = (i+.5)*p*.5-span*.5
            luce(g,x,.46,.36*p,.27,'ogiva','Ombra',.018,'Marmo')
            g.face([(x+p*.25+.04*cos(pi*k/3),-.02,.775+.04*sin(pi*k/3)) for k in range(6)],'Ombra')
        g.box(0.,-.02,.425,span+.06,.07,.035,'Marmo')
        g.box(0.,-.02,.85,span+.06,.07,.045,'Marmo')
        for i in range(6):
            x = (i+.5)*span/6-span*.5
            luce(g,x,1.14,.23,.42,'ogiva',vetri[2+i%3],.035,'Marmo')
            g.face([(x+.05*cos(pi*k/4),-.014,1.7+.05*sin(pi*k/4)) for k in range(8)],'Ombra')
        g.box(0.,-.05,1.3,.34,.1,.66,'Marmo')                  # the great balcony window
        luce(g,0.,1.08,.24,.46,'ogiva','Vetrata',.03,'Marmo',-.1)
        g.box(0.,-.02,h+.01,span+.08,.09,.04,'Marmo')
        for i in range(2*bays):
            x = (i+.5)*p*.5-span*.5
            g.face([(x-.045,-.03,h+.03),(x+.045,-.03,h+.03),(x+.03,-.03,h+.12),(x,-.03,h+.2),(x-.03,-.03,h+.12)],'Marmo')
            g.face([(x-.045,.0,h+.03),(x-.03,.0,h+.12),(x,.0,h+.2),(x+.03,.0,h+.12),(x+.045,.0,h+.03)],'Marmo')
    padiglione(f,rettangolo(w-.3,l-.3,.15),h+.02,.2,.0,'Coppi',.13)
    for x,d in ((-w*.5,0.),(w*.5,0.),(w*.5,l)):
        tornio(f,[(h,.05),(h+.26,.04),(h+.4,.004)],'Marmo',6,x,d)
    segna([world(f,*p) for p in rettangolo(w,l)],z+h+.2)


def basilica():
    """San Marco: five domes behind a front of gilded lunettes."""
    z = suolo(31.)
    f = Frame('Basilica di San Marco',-10.9,30.6,z,-20.)
    w, l, h = 2.7, 2.5, 1.08
    prisma(f,rettangolo(w,l),-.4,h,'Marmorino','Piombo')
    f.box(0.,-.12,.3,w,.3,.6,'Istria')
    for i in range(5):
        x, big = (i-2)*.53, i == 2
        luce(f,x,.02,.36 if big else .3,.52 if big else .46,'tonda','Ombra',.05,'Marmo',-.27)
        luce(f,x,.64,.36 if big else .3,.46 if big else .36,'tonda','Mosaico',.045,'Marmo')
        f.prism([(x-.24,1.02),(x+.24,1.02),(x+.1,1.14),(x,1.36 if big else 1.26),(x-.1,1.14)],-.05,.08,'Marmo')
        statua(f,x,0.,1.34 if big else 1.24,.16,'Oro' if big else 'Marmo')
    f.box(0.,-.12,.615,w+.04,.34,.04,'Marmo')
    for i in range(6):
        tornio(f,[(1.04,.045),(1.2,.045),(1.38,.004)],'Marmo',6,(i-2.5)*.53,-.02)
    for x,d,r in ((0.,1.25,.5),(0.,.5,.44),(0.,2.05,.4),(-.86,1.3,.38),(.86,1.3,.38)):
        tornio(f,[(h-.05,r*.98),(h+.3,r*.98),(h+.33,r*1.05),(h+.37,r*1.05)],'Marmorino',20,x,d)
        for j in range(8):
            luce(f.child(x,d,0.,45.*j).child(0.,-r*.985),0.,h+.06,.12,.2,'tonda','Vetrata',0.)
        q, s = cupola(f,'San Marco • cupola %.0f'%(100*d+x),h+.36,r,r*1.12,n=24,m=9,ribs=12,stop=.12,rib=.016,x=x,d=d,belly=.12)
        tornio(f,[(q-.02,.07),(q+.14,.07),(q+.16,.11),(q+.24,.09),(q+.36,.004)],'Piombo chiaro',8,x,d)
        croce(f,x,d,q+.32,.2)
    segna([world(f,*p) for p in rettangolo(w,l)],z+h+.6)


def lunga(name, x, d, w, l, h, turn, muro_='Marmorino', bays=None, tiles='Coppi'):
    """A long arcaded range, such as the Procuratie."""
    z = suolo(d)
    f = Frame(name,x,d,z,turn)
    prisma(f,rettangolo(w,l),-.6,h,muro_)
    bays = bays or round(w/.26)
    for i in range(bays):
        u = ((i+.5)/bays-.5)*w
        luce(f,u,.02,.62*w/bays,.36*h,'tonda','Ombra',0.)
        luce(f,u,.5*h,.5*w/bays,.36*h,'tonda',vetri[(i*5)%5],0.)
    for q in (.43*h,.97*h):
        f.box(0.,-.02,q,w+.06,.08,.05,'Istria')
    padiglione(f,rettangolo(w,l),h,.24,.05,tiles,.16)
    segna([world(f,*p) for p in rettangolo(w,l)],z+h)
    return f


def piazza():
    """Library, mint, Procuratie, clock tower and the two columns on the Molo."""
    lunga('Libreria Marciana',-10.55,23.35,2.3,1.1,1.02,-28.,'Istria')
    lunga('Procuratie Nuove',-13.6,24.4,3.6,.95,1.12,-14.)
    lunga('Procuratie Vecchie',-14.8,29.6,4.6,.95,1.06,-14.)
    lunga('Ala Napoleonica',-16.6,26.2,1.2,2.8,1.1,-14.)
    f = Frame('Torre dell’Orologio',-12.7,31.2,suolo(31.2),-20.)
    prisma(f,rettangolo(.62,.6),-.4,2.2,'Marmorino')
    luce(f,0.,.02,.3,.5,'tonda','Ombra',.04)
    for r,q,mat in ((.23,.018,'Marmo'),(.2,.022,'Blu'),(.12,.026,'Oro')):
        f.face([(r*cos(pi*k/8),-q,1.4+r*sin(pi*k/8)) for k in range(16)],mat)
    panel(f,0.,-.012,1.93,.5,.3,'Blu')
    f.lump(0.,-.03,1.92,.13,.02,.07,'Oro',n=8)
    f.box(0.,.3,2.23,.7,.68,.06,'Istria')
    for s in (-1,1):
        statua(f,s*.12,.3,2.25,.3,'Bronzo')
    f.lump(0.,.3,2.41,.07,.07,.09,'Bronzo',n=8)
    for x,d,kind in ((-7.4,25.25,'Bronzo'),(-6.3,26.75,'Marmo')):
        z = suolo(d)
        g = Frame('Colonne del Molo',x,d,z,-20.)
        tornio(g,[(-.02,.2),(.05,.2),(.05,.16),(.1,.15)],'Istria',10)
        tornio(g,[(.1,.075),(1.42,.062),(1.5,.1),(1.56,.1)],'Mattone chiaro',10)
        if kind == 'Bronzo':
            g.lump(0.,0.,1.68,.17,.07,.07,kind,n=8)            # the winged lion
            g.lump(.16,0.,1.76,.07,.06,.07,kind,n=6)
            g.face([(-.05,.0,1.7),(-.2,.0,1.92),(.05,.0,1.78)],kind)
        else:
            statua(g,0.,0.,1.55,.36)


def san_giorgio():
    """San Giorgio Maggiore: temple front, brick body, lead dome and the campanile across the basin."""
    z = suolo(37.)
    isola('San Giorgio • riva',san_giorgio_at,z)
    f = Frame('San Giorgio Maggiore',-.75,35.5,z,-6.)
    prisma(f,rettangolo(1.5,2.9,.1),-.3,.98,'Mattone chiaro')
    prisma(f,rettangolo(.92,3.3,.02),-.3,1.32,'Mattone chiaro')
    for s in (-1,1):
        f.face([(s*.5,0.,1.32),(s*.5,3.3,1.32),(0.,3.3,1.58),(0.,0.,1.58)][::s],'Coppi')
        f.face([(s*.8,.06,.98),(s*.8,3.,.98),(s*.44,3.,1.16),(s*.44,.06,1.16)][::s],'Coppi')
        f.prism([(s*.78,.98),(s*.44,.98),(s*.44,1.2)][::s],-.03,.14,'Marmo')
        f.box(s*.62,.02,.49,.34,.12,.98,'Marmo')
        luce(f,s*.62,.22,.15,.42,'tonda','Istria in ombra',.025,'Marmo',-.04)
    f.box(0.,0.,.66,.98,.16,1.32,'Marmo')
    for x in (-.41,-.17,.17,.41):
        f.box(x,-.1,.12,.15,.14,.24,'Istria')
        f.tube((x,-.1,.22),(x,-.1,1.22),.052,'Marmo',.045,n=8)
        f.box(x,-.1,1.24,.13,.13,.05,'Marmo')
    luce(f,0.,.02,.24,.62,'tonda','Porta',.035,'Istria',-.08)
    f.box(0.,-.05,1.31,1.04,.24,.08,'Marmo')
    frontone(f,-.14,1.36,1.04,.3,.2,'Marmo')
    for x,h in ((0.,.3),(-.5,.22),(.5,.22)):
        statua(f,x,-.06,1.66 if not x else 1.36,h)
    f.box(0.,2.1,.72,2.05,.9,1.44,'Mattone chiaro')
    padiglione(f,rettangolo(2.05,.9,1.65),1.44,.4,.04,'Coppi',0.)
    tornio(f,[(1.4,.5),(2.,.5),(2.03,.57),(2.08,.57)],'Istria',20,0.,2.1)
    for j in range(8):
        luce(f.child(0.,2.1,0.,45.*j).child(0.,-.505),0.,1.6,.14,.3,'tonda','Vetrata',.02)
    q, r = cupola(f,'San Giorgio • cupola',2.06,.54,.62,n=28,m=10,ribs=12,stop=.12,rib=.016,d=2.1)
    tornio(f,[(q-.02,.09),(q+.2,.09),(q+.22,.12),(q+.34,.01)],'Istria',8,0.,2.1)
    statua(f,0.,2.1,q+.3,.24,'Bronzo')
    g, top = campanile(f.child(-1.42,3.1),4.6,.5,archi=2,fusto=.6,forma='cono',cima='Rame verde')
    statua(g,0.,0.,top,.24,'Oro')
    for x,d,w,l,h,tone in ((1.95,1.,1.5,1.3,.84,'Mattone chiaro'),(2.4,2.7,1.8,1.5,.92,'Terra'),(-2.,1.5,.9,1.6,.72,'Crema')):
        loop = rettangolo(w,l,0.)
        g = f.child(x,d)
        prisma(g,loop,-.3,h,tone)
        padiglione(g,loop,h,.3,.04,'Coppi',.16)
        for i in range(int(w/.24)):
            for q in (.3,.62):
                panel(g,((i+.5)/int(w/.24)-.5)*w,-.012,h*q+.06,.09,.15,vetri[(i*3+int(9*q))%5])
    # The little harbour with its pair of stone lights.
    for x,d in ((1.6,33.4),(3.2,34.3)):
        g = Frame('San Giorgio • fanali',x,d,suolo(d))
        g.box(0.,.1,-.08,.5,.5,.3,'Istria')
        tornio(g,[(.0,.12),(.5,.09),(.52,.14),(.56,.14),(.56,.07),(.68,.07),(.78,.01)],'Marmo',8)
        g.lump(0.,0.,.62,.06,.06,.06,'Lampada',n=6)


def isola(name, loop, z, top='Masegni chiari', deep=.62):
    """A paved island behind stone quays."""
    f = Frame(name)
    prisma(f,loop,z-deep,z,'Fondamenta',top)
    prisma(f,allarga(loop,.03),z-.05,z+.012,'Istria',top)


# --- Palaces and houses --------------------------------------------------------------------------

def finestre(f, a, b, base, h, rng, shut, k=1., stile='retta', skip=.08):
    """Rows of windows on the part of a plain wall that the camera can see."""
    look = verso(world(f,*a),world(f,*b))
    if look < .16:
        return
    g, w = muro(f,a,b)
    if w < .5*k:
        return
    floors, bays = max(1,round(h/(.66*k))), max(1,int(w/((.54 if look > .4 else .74)*k)))
    near = look > .4 and world(g,0.,0.)[1] < 6.
    for j in range(floors):
        z = h*(j+.3)/floors
        for i in range(bays):
            u = w*((i+.5)/bays-.5)
            x, d = world(g,u,-.12)
            if quota(x,d) > base+z or not visto(x,d,base+z+.2*k) or rng.random() < skip:
                continue
            finestra(g,u,z,.18*k,(.32 if j or floors < 3 else .24)*k,stile,shut if near else None,rng,near and stile != 'retta')
    if near and rng.random() < .4:
        # Plaster that has come off above the damp line shows the brick.
        x, s = w*rng.uniform(-.34,.34), rng.uniform(.16,.34)*min(1.6,w)
        g.face([(x+s*u,-.006,z*h*.3) for u,z in ((-1.,.03),(.9,.03),(1.1,.5),(.5,.62),(.3,1.),(-.4,.84),(-.8,.5))],'Mattone')


def porta_acqua(f, x, w=.42, h=.74, stile='tonda'):
    """Water gate with its steps, green at the foot."""
    luce(f,x,.02,w,h,stile,'Ombra',.045)
    f.box(x,-.02,.2,w*.9,.02,.018,'Ferro')
    for i,s in enumerate((-.3,-.1,.1,.3)):
        f.box(x+s*w,-.018,.28,.014,.014,.5,'Ferro')
    for i in range(3):
        f.box(x,-.09-.08*i,-.06-.075*i,w*1.5,.18+.16*i,.075,'Istria' if not i else 'Alghe')


def costa(f, a, b, h, piani, stile, shut, rng, k):
    """The side of a great palace, with string courses, stone frames and one small loggia."""
    if verso(world(f,*a),world(f,*b)) < .2:
        return
    g, w = muro(f,a,b)
    n = max(3,round(w/.62))
    levels = [.0]+[(.27+.6*j/piani)*h for j in range(piani)]+[.87*h]
    for j,z in enumerate(levels):
        tall = (levels[j+1] if j < len(levels)-1 else h)-z
        if j:
            g.box(0.,-.015,z,w+.02,.06,.04,'Istria')
        for i in range(n):
            u = ((i+.5)/n-.5)*w
            if 0 < j < len(levels)-1 and i == n//2:
                polifora(g,u,z+.1*tall,3 if stile == 'ogiva' else 2,.23*k,.64*tall,stile,rng)
            elif not j:
                luce(g,u,.3*tall,.2*k,.34*tall,'retta',vetro(rng),.028)
            elif j == len(levels)-1:
                luce(g,u,.24*tall,.16*k,.44*tall,'retta',vetro(rng),.024)
            else:
                finestra(g,u,z+.12*tall,.2*k,.56*tall,stile if j == 1 else 'retta',shut,rng)
    for s in (-1,1):
        g.box(s*(w*.5-.045),-.012,h*.5,.09,.05,h,'Istria')
    g.box(0.,-.004,.05,w,.03,.26,'Pietra bagnata')


def palazzo(f, w, l, h, tone, stile, rng, lights=4, *, piani=2, porte=1, mosaico=False, tondi=False, tiles='Coppi', terrazza=.28, fianco=False):
    """A palace that rises out of the water: water gate, great halls behind their loggias, attic and tile roof."""
    base = suolo(world(f,0.,0.)[1])
    prisma(f,rettangolo(w,l),-.75,h,tone)
    segna([world(f,*p) for p in rettangolo(w,l)],base+h+.1)
    shut = rng.choice(('Scuri verdi','Scuri verdi','Scuri bruni','Scuri grigi'))
    k = min(1.,h/3.)
    f.box(0.,-.006,-.17,w+.03,.05,.2,'Alghe')
    f.box(0.,-.002,.06,w+.02,.04,.26,'Pietra bagnata')
    corners = rettangolo(w,l)
    for a,b in zip(corners[1:],corners[2:]+corners[:1]):
        if fianco:
            costa(f,a,b,h,piani,stile,shut,rng,k)
        else:
            finestre(f,a,b,base,h,rng,shut,k)
    if verso(world(f,-w*.5,0.),world(f,w*.5,0.)) > .1:
        quote = [0.,.27*h]+[(.27+.6*(j+1)/piani)*h for j in range(piani)]+[h]
        for x in (0.,) if porte == 1 else tuple(((i+.5)/porte-.5)*.32*w*porte/2 for i in range(porte)):
            porta_acqua(f,x,.42*k,.23*h,'ogiva' if stile == 'ogiva' else 'tonda')
        for s in (-1,1):
            for u in (.24,.4) if w > 2. else (.36,):
                luce(f,s*u*w,.09*h,.17*k,.12*h,'retta',vetro(rng),.026)
                f.box(s*u*w,-.03,.15*h,.17*k,.014,.012,'Ferro')
        p = min(.32*k,.5*w/lights)
        for j in range(piani):
            z, tall = quote[j+1], quote[j+2]-quote[j+1]
            f.box(0.,-.02,z,w+.03,.07,.045,'Istria')
            polifora(f,0.,z+.09*tall,lights,p,.66*tall,stile,rng)
            free = w*.5-lights*p*.5
            n = max(1,int(free/(.42*k)))
            for s in (-1,1):
                for i in range(n):
                    u = s*(lights*p*.5+free*(i+.55)/n)
                    if mosaico and i == 0:
                        panel(f,u,-.012,z+.46*tall,free*.86,tall*.72,'Mosaico')
                        continue
                    finestra(f,u,z+.09*tall,.21*k,.58*tall,stile,shut,rng)
                    if rng.random() < .45:
                        balcone(f,u,z+.08*tall,.36*k,.12,.13,rng=rng if rng.random() < .5 else None)
                    if tondi:
                        for q,tint in ((.76,'Rosso veneziano'),(.9,'Verde')):
                            f.face([(u+.075*cos(pi*m/5),-.02,z+q*tall+.075*sin(pi*m/5)) for m in range(10)],tint)
        for i in range(max(3,int(w/.5))):
            u = ((i+.5)/max(3,int(w/.5))-.5)*w
            luce(f,u,h*.9,.16*k,.06*h,'retta',vetro(rng),.02)
        for s in (-1,1):
            f.box(s*(w*.5-.045),-.012,h*.5,.09,.05,h,'Istria')
        for u in ((i+.5)/max(6,round(w/.16))-.5 for i in range(max(6,round(w/.16)))):
            f.box(u*w,-.06,h-.075,.05,.1,.05,'Istria')
    f.box(0.,-.02,h-.02,w+.14,.2,.06,'Istria')
    ridge = padiglione(f,rettangolo(w,l),h,.32,.1,tiles)
    x, d, z = [(p+q)*.5 for p,q in zip(*ridge)]
    for i in range(rng.randint(1,3)):
        s = rng.choice((-1,1))
        camino(f,s*w*rng.uniform(.2,.42),l*rng.uniform(.3,.75),h+.05,rng.uniform(.5,.72)*k,rng.choice(('Crema','Rosa','Mattone chiaro')),rng)
    if rng.random() < terrazza:
        altana(f,x,d,z-.12,.8,.62,rng)


def schiera(line, side, start, items, rng, name):
    """Palaces side by side on a bank, their fronts turned a little towards the eye so that each shows its loggias."""
    i = next(j for j,p in enumerate(line) if p[1] >= start)
    placed = []
    for gap,w,l,h,saw,tone,stile,lights,extra in items:
        i += int(gap/.1)
        if i+int(w/.1) >= len(line):
            break
        x, d, _ = line[i]
        far = line[i+int(w/.1)]
        way = degrees(atan2(far[1]-d,far[0]-x))
        t = way-saw if side < 0 else way-180.+saw
        c, s = cos(radians(t)), sin(radians(t))
        x, d = x-side*c*w*.5+.12*s, d-side*s*w*.5-.12*c
        f = Frame(name,x,d,suolo(d),t)
        extra = dict(extra)
        f.z = xyz(extra.pop('pende',0.),0.,1.)
        if tone:
            palazzo(f,w,l,h*lontano(d),tone,stile,rng,lights,**extra)
        placed.append(f)
        i += int(w*cos(radians(saw))/.1)
    return placed


muri = ('Rosso veneziano','Rosso veneziano','Rosa','Ocra','Ocra','Crema','Avorio','Terra','Terra','Salmone','Grigio','Giallo antico','Mattone chiaro')


def casa(f, lot, base, h, rng, k):
    """A plastered house with a hipped tile roof, bell chimneys and sometimes a wooden terrace. f stands on its ground."""
    x, d = middle(lot)
    tone = rng.choice(muri)
    prisma(f,lot,-.5,h,tone)
    near = d < 7.
    tiles, step = rng.choice(('Coppi','Coppi','Coppi scuri','Coppi rosa','Coppi chiari')), .17 if near else .22
    if len(lot) == 4 and rng.random() < .34:
        ridge = capanna(f,lot,h,tone,rng.uniform(.34,.46),.08*k,tiles,step)
    else:
        ridge = padiglione(f,lot,h,rng.uniform(.28,.38),.08*k,tiles,step)
    shut = rng.choice(('Scuri verdi','Scuri verdi','Scuri bruni','Scuri grigi'))
    for a,b in zip(lot,lot[1:]+lot[:1]):
        finestre(f,a,b,base,h,rng,shut,k,'tonda' if rng.random() < .14 else 'retta')
    m = (ridge[0][0]+ridge[1][0])*.5, (ridge[0][1]+ridge[1][1])*.5, ridge[0][2]
    for i in range(rng.choice((1,1,2,2,3)) if near else 1):
        t = rng.uniform(.25,.7)
        q = rng.choice(lot)
        camino(f,m[0]+(q[0]-m[0])*t,m[1]+(q[1]-m[1])*t,h+(m[2]-h)*(1-t)-.04,rng.uniform(.44,.66)*k,rng.choice(('Crema','Rosa','Mattone chiaro','Avorio')),rng)
    if near and rng.random() < .13 and area(lot) > 3.6:
        altana(f,m[0],m[1],m[2]-.16,.84*k,.66*k,rng)


def lontano(d):
    """Houses shrink on their way to the kit's city."""
    t = min(1.,max(0.,(d+16.)/34.))
    return 1.-.4*t*t*(3.-2.*t)


def giardino(lot, base, rng):
    """One of the walled gardens that nobody sees from the street."""
    f = Frame('Giardini nascosti',0.,0.,base)
    prisma(f,lot,-.1,.04,'Istria','Prato')
    for i,(a,b) in enumerate(zip(lot,lot[1:]+lot[:1])):
        g, w = muro(f,a,b)
        g.box(0.,.05,.24,w,.09,.48,'Mattone chiaro')
        g.box(0.,.05,.5+.003*i,w,.13,.04,'Istria')
    inner = ritaglio(lot,.42)
    x, d = middle(lot)
    for a,b in (inner or [(x,d)])[:4]:
        t = rng.uniform(.1,.5)
        h = rng.uniform(1.3,2.1)
        g = f.child(a+(x-a)*t,b+(d-b)*t)
        if rng.random() < .2:
            cipresso(g,'Courtyard trees • orti',h*1.25,rng)
        else:
            chioma(g,'Courtyard trees • orti',rng.choice(('Leccio','Leccio','Pino')),h,.4*h,rng,7)


def quartiere(name, loop, rng, keep=(), plot=5.4, tall=(2.1,3.1)):
    """Fill one quarter with houses along narrow lanes, leaving the squares and churches in keep (x, d, w, l) free."""
    lots = []
    k = lontano(middle(loop)[1])
    for lot in isolati(loop,rng,plot*k*k):
        lot = tidy(ritaglio(lot,.008))
        if not lot or area(lot) < .7*k*k or sottile(lot,.42):
            continue
        x, d = middle(lot)
        if any(abs(p[0]-a) < w*.5 and abs(p[1]-b) < l*.5 for p in lot+[(x,d)] for a,b,w,l in keep) or not in_vista(x,d,2.,2.6):
            continue
        k = lontano(d)
        if rng.random() < .075 and d < 4.:
            lots.append((lot,.5,0.))
            continue
        lots.append((lot,rng.uniform(*tall)*k,k))
        segna(lot,suolo(d)+lots[-1][1])
    return [(lot,suolo(middle(lot)[1]),h,k,'%s • case %d'%(name,int((middle(lot)[1]+70.)//14))) for lot,h,k in lots]


# --- Boats, poles and jetties --------------------------------------------------------------------

def persona(f, rng, h=.3, cloth=None, hat=None, legs=None):
    h *= rng.uniform(.9,1.1)
    cloth = cloth or rng.choice(('Lino','Lino','Blu','Rosso','Giallo','Turchese','Verde','Rosa viva','Lavanda','Blu notte','Arancio'))
    legs, skin = legs or rng.choice(('Blu notte','Blu notte','Lino','Scuri bruni','Zinco')), rng.choice(('Pelle','Pelle','Pelle scura'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.05*h,legs,.06*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.13*h,n=6)
    f.lump(0.,0.,.9*h,.07*h,.075*h,.09*h,skin,n=6,bands=2)
    if hat:
        f.tube((0.,0.,.95*h),(0.,0.,.97*h),.15*h,hat,n=8)
        f.tube((0.,0.,.97*h),(0.,0.,1.04*h),.08*h,hat,n=6)
    else:
        f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.08*h,rng.choice(('Capelli','Capelli','Scuri bruni','Paglia','Lino')),.045*h,n=6)


def folla(name, spots, rng, h=.3):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.18
            persona(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


def scafo(f, l, beam, paint, stripe, sheer=1., transom=False, deck='Tavole', keel='Scuri bruni'):
    """Swept hull along x with a stripe below the gunwale."""
    last_ = None
    for u,b,h in ((-.49,.72 if transom else .3,.97),(-.4,.9 if transom else .66,.87),(-.2,.99,.8),(0.,1.,.76),
                  (.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.06*l),(.95,.3*top),(1.02,.82*top),(1.04,top),(.88,.96*top))
        sides = [[(u*l,s*r*w,z) for w,z in rails] for s in (-1,1)]
        if last_:
            for k,side in enumerate(sides):
                for j,tone in enumerate((keel,paint,stripe,'Legno')):
                    ring = [last_[k][j],side[j],side[j+1],last_[k][j+1]]
                    f.face(ring[::-1] if k else ring,tone)
            f.face([last_[0][-1],sides[0][-1],sides[1][-1],last_[1][-1]],deck)
        else:
            f.face(sides[0]+sides[1][:0:-1],paint)
        last_ = sides


def gondola(f, l, rng, how='corsa'):
    """Black, slender and curved up at both ends. how is corsa (under way) or ormeggio (moored under its blue sheet)."""
    b = .07*l
    rows = []
    for u,w,z0,z1 in ((-.5,.05,.13,.165),(-.43,.42,.045,.115),(-.27,.86,.008,.07),(-.03,1.,-.004,.058),(.2,.88,.006,.066),(.36,.5,.035,.1),(.46,.1,.1,.165)):
        rows.append([(u*l,0.,z0*l-.03*l)]+[(u*l,s*b*w*t,z*l) for s in (1,-1) for t,z in ((.72,z0),(1.,z1),(.84,z1),(.7,z1-.026))])
    for p,q in zip(rows,rows[1:]):
        for s in (0,4):
            strip = [(0,1+s),(1+s,2+s),(2+s,3+s),(3+s,4+s)]
            for i,j in strip:
                f.face([p[i],q[i],q[j],p[j]][::-1 if s == 0 else 1],'Nero')
    for a,b_ in zip(rows,rows[1:]):
        well = -.3*l < (a[0][0]+b_[0][0])*.5 < .3*l
        f.face([a[4],b_[4],b_[8],a[8]][::-1],'Cuscino' if well and how == 'corsa' else 'Nero')
    f.prism([(.455*l,.1*l),(.495*l,.1*l),(.5*l,.19*l),(.53*l,.225*l),(.505*l,.255*l),(.475*l,.235*l),(.478*l,.19*l),(.455*l,.16*l)],-.006*l,.012*l,'Lama')
    for i in range(5):
        f.box(.515*l,0.,(.105+.021*i)*l,.034*l,.01*l,.008*l,'Lama')
    if how == 'ormeggio':
        for p,q in zip(rows[1:-1],rows[2:-1]):
            top = [(v[0][0],0.,v[2][2]+.045*l) for v in (p,q)]
            f.face([p[2],q[2],top[1],top[0]][::-1],'Telone')
            f.face([p[6],q[6],top[1],top[0]],'Telone')
        return
    f.box(-.12*l,0.,.075*l,.05*l,.1*l,.07*l,'Cuscino')
    f.box(-.145*l,0.,.105*l,.012*l,.1*l,.06*l,'Oro')
    for x,s in ((-.1,-.026),(-.1,.026),(.1,-.02),(.12,.026))[:rng.choice((2,2,3,4))]:
        cloth = rng.choice(('Lino','Rosso','Celeste','Giallo','Rosa viva','Turchese'))
        f.tube((x*l,s*l,.05*l),(x*l,s*l,.125*l),.022*l,cloth,.026*l,n=6)
        f.lump(x*l,s*l,.145*l,.015*l,.015*l,.019*l,'Pelle',n=6,bands=2)
        f.lump(x*l,s*l,.156*l,.016*l,.017*l,.013*l,rng.choice(('Capelli','Paglia','Scuri bruni')),n=6,bands=2)
    persona(f.child(-.34*l,.02*l,.085*l,-80.),rng,.31,rng.choice(('Lino','Lino','Blu notte')),'Paglia','Nero vela')
    f.tube((-.3*l,-.03*l,.2*l),(-.47*l,-.17*l,-.05*l),.008*l,'Legno',.011*l,n=4)


def vaporetto(f, l, rng):
    """A water bus of line 1: cream hull, long glazed cabin, open deck amidships and the wheelhouse on top."""
    scafo(f,l,.19*l,'Smalto','Verde',.52,True,'Zinco','Blu notte')
    for a,b in ((-.38,-.04),(.1,.3)):
        x, w = (a+b)*.5*l, (b-a)*l
        f.box(x,0.,.085*l,w,.155*l,.05*l,'Smalto')
        f.box(x,0.,.125*l,w,.152*l,.036*l,'Cristallo')
        for s in (-1,1):
            g = f.child(x,s*.0765*l,0.,90.+90.*s)
            n = round(w/(.032*l))
            for i in range(n):
                panel(g,w*((i+.5)/n-.5),-.004,.125*l,.025*l,.03*l,vetri[(5,3,5,4)[i%4]])
    f.box(-.04*l,0.,.15*l,.74*l,.172*l,.014*l,'Lino')
    f.box(.22*l,0.,.17*l,.09*l,.11*l,.035*l,'Smalto')
    f.box(.222*l,0.,.172*l,.092*l,.113*l,.02*l,'Cristallo')
    f.box(.21*l,0.,.193*l,.12*l,.13*l,.01*l,'Lino')
    for s in (-1,1):
        f.box(-.2*l,s*.087*l,.158*l,.14*l,.004*l,.018*l,'Giallo')
        f.lump(.03*l,s*.083*l,.11*l,.018*l,.006*l,.018*l,'Arancio',n=8,bands=2)
        for u in (-.02,.03,.08):
            f.tube((u*l,s*.08*l,.06*l),(u*l,s*.08*l,.145*l),.004*l,'Zinco',n=3)
    for i in range(7):
        persona(f.child(rng.uniform(-.02,.08)*l,rng.uniform(-.06,.06)*l,.062*l,rng.uniform(0.,360.)),rng,.27)
    for i in range(3):
        persona(f.child(rng.uniform(.33,.39)*l,rng.uniform(-.03,.03)*l,.07*l,rng.uniform(0.,360.)),rng,.25)
    f.lump(.27*l,0.,.205*l,.01*l,.01*l,.01*l,'Fanale',n=6)
    f.lump(-.4*l,-.06*l,.16*l,.007*l,.007*l,.007*l,'Rossa di via',n=5,bands=2)


def motoscafo(f, l, rng):
    """A water taxi in varnished mahogany."""
    scafo(f,l,.24*l,'Mogano','Lino',.9,True,'Mogano','Lino')
    f.box(-.1*l,0.,.16*l,.42*l,.18*l,.07*l,'Lino')
    f.box(-.1*l,0.,.2*l,.4*l,.17*l,.05*l,'Cristallo')
    f.box(-.1*l,0.,.235*l,.45*l,.2*l,.02*l,'Lino')
    f.box(.14*l,0.,.18*l,.02*l,.17*l,.07*l,'Cristallo')
    persona(f.child(.2*l,.03*l,.08*l,90.),rng,.25,'Lino')
    f.lump(-.44*l,0.,.16*l,.014*l,.014*l,.014*l,'Lampadina',n=5,bands=2)


def barca(f, l, paint, rng, cargo=False):
    """A flat-bottomed work boat."""
    scafo(f,l,.27*l,paint,rng.choice(('Lino','Rosso','Giallo')),.7,False)
    if cargo:
        for i in range(9):
            f.box((-.2+.085*(i%5))*l,(-.05 if i < 5 else .05)*l,(.13+.03*(i%2))*l,.075*l,.08*l,(.07+.05*(i%3))*l,rng.choice(('Tavole','Arancio','Celeste','Lino','Verde')))
        persona(f.child(-.38*l,0.,.1*l,-90.),rng,.28)
    else:
        for u in (-.2,.05,.26):
            f.box(u*l,0.,.1*l,.05*l,.22*l,.02*l,'Tavole')


def vela(f, l):
    scafo(f,l,.27*l,'Smalto','Blu',.85,True)
    f.tube((.06*l,0.,.1*l),(.06*l,0.,1.24*l),.012*l,'Zinco',.006*l,n=4)
    for a,b,h in ((.04,-.4,1.18),(.48,.08,1.05)):
        f.face([(a*l,0.,.24*l),(b*l,.05*l,.25*l),((.05 if b < 0 else .07)*l,.02*l,h*l)],'Lino')


strisce = (('Blu','Lino'),('Rosso','Lino'),('Blu notte','Oro'),('Verde','Lino'),('Lino','Celeste'),('Rosso','Oro'))


def palina(f, x, d, h, pair, z=0.):
    """A mooring pole with its spiral of paint and a gilded knob."""
    n, m, r = 6, 8, .036
    a, b = pair
    lean = .03*sin(9.*x+5.*d), .03*cos(7.*x-3.*d)
    def at(i, j):
        t = j/m
        return x+lean[0]*t*h+r*cos(2*pi*i/n), d+lean[1]*t*h+r*sin(2*pi*i/n), z-.5+(h+.5)*t
    for j in range(m):
        for i in range(n):
            f.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],'Palo' if j < 3 else a if (i+j)%6 < 3 else b)
    f.lump(x+lean[0]*h,d+lean[1]*h,z+h+.01,.042,.042,.045,'Oro' if pair[1] == 'Oro' else a,n=6,bands=2)


def palo(f, x, d, h, z=0.):
    f.tube((x,d,z-.5),(x+.02*sin(8.*x),d+.02*cos(5.*d),z+h),.04,'Palo',.034,n=5)


def pontile(f, w, reach, z=.02):
    """A wooden jetty on piles, running out along -d."""
    f.box(0.,-reach*.5,z,w,reach,.045,'Tavole')
    n = max(2,round(reach/.55))
    for i in range(n+1):
        for s in (-1,1):
            palo(f,s*w*.46,-reach*i/n,z+.14)


def fermata(f, w, rng):
    """A landing stage of the water bus: a float with glass walls, yellow bands and a white roof."""
    f.box(0.,0.,-.2,w,.86,.24,'Zinco')
    f.box(0.,0.,-.06,w+.04,.9,.05,'Lino')
    for s in (-1,1):
        f.box(s*(w*.5-.04),0.,.08,.04,.7,.24,'Celeste')
        for u in (-.36,0.,.36):
            f.box(s*(w*.5-.04),u,.24,.04,.04,.58,'Zinco')
    f.box(0.,.36,.08,w-.1,.03,.24,'Celeste')
    f.box(0.,.36,.35,w-.1,.03,.26,vetri[3])
    f.box(0.,-.3,.52,w*.8,.04,.03,'Lampadina')
    f.box(0.,0.,.56,w+.1,.98,.06,'Lino')
    for y in (-.5,.5):
        f.box(0.,y,.5,w+.1,.02,.09,'Giallo')
    for i in range(5):
        persona(f.child(rng.uniform(-.38,.38)*w,rng.uniform(-.3,.25),-.03,rng.uniform(0.,360.)),rng,.28)
    f.box(0.,.9,-.03,.3,1.,.04,'Tavole')


def lampione(f, h=.95, bracci=1, light=True, watts=4.):
    """The street lamp of Venice with lanterns of rose glass."""
    tornio(f,[(0.,.08*h),(.05*h,.08*h),(.08*h,.05*h),(.2*h,.034*h),(.24*h,.022*h),(.78*h,.016*h)],'Ferro',6)
    spots = ((0.,.86),) if bracci == 1 else ((-.17,.76),(0.,.92),(.17,.76))
    for s,z in spots:
        if s:
            f.line([(0.,0.,.62*h),(s*.7*h,0.,.6*h),(s*h,0.,.7*h)],.012*h,'Ferro',n=3)
        f.tube((s*h,0.,(z-.08)*h),(s*h,0.,(z+.05)*h),.04*h,'Lampada',.062*h,n=6)
        f.tube((s*h,0.,(z+.05)*h),(s*h,0.,(z+.12)*h),.075*h,'Ferro',.01*h,n=6)
    if light:
        f.light('Lampione',(0.,-.02,.8*h),watts*h*h,.1*h,'ffb98a')


# --- Trees ---------------------------------------------------------------------------------------

def chioma(f, name, family, h, r, rng, count=7, flat=.7, trunk=True, alto=.68):
    """Broadleaf or pine crown made of sprays around a short trunk. alto is the middle of the crown."""
    if trunk:
        f.tube((0.,0.,-.02),(.03*h,0.,h*alto*.86),.036*h**.7,'Corteccia',.022*h**.7,n=5)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.4,.56)
        crown.spray(q*cos(a),q*sin(a),h*alto+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*flat,
                    '%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


def cipresso(f, name, h, rng):
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(5):
        t = i/4.
        s = h*.12*(1.-.72*t**1.4)
        crown.spray(0.,0.,h*(.16+.72*t),s,s,h*.15,'Cipresso %d'%rng.randint(2,4),rng,n=6)
    crown.finish_crown(first)


# --- Ground, quays and bridges -------------------------------------------------------------------

def strato(f, lo, hi, d0, d1, mat, lift=0., step=1.3, walls=(1,1), deep=.66):
    """Ground between two shore lines. It sinks with distance like the kit's city."""
    n = max(1,ceil((d1-d0)/step))
    rows = [d0+(d1-d0)*i/n for i in range(n+1)]
    for a,b in zip(rows,rows[1:]):
        (p,q), (r,s) = [(min(float(lo(d)),float(hi(d))),float(hi(d))) for d in (a,b)]
        y, z = suolo(a)+lift, suolo(b)+lift
        f.face([(p,a,y),(q,a,y),(s,b,z),(r,b,z)],mat)
        if walls[1]:
            f.face([(q,a,y-deep),(s,b,z-deep),(s,b,z),(q,a,y)],'Fondamenta')
        if walls[0]:
            f.face([(r,b,z-deep),(p,a,y-deep),(p,a,y),(r,b,z)],'Fondamenta')


def sponda(p, r, z=0.):
    """A point r metres to the right of a sampled line, z above the ground."""
    x, d = p[0]+r*sin(p[2]), p[1]-r*cos(p[2])
    return x, d, z+suolo(d)


def nastro(f, line, r0, r1, z, mat):
    for p,q in zip(line,line[1:]):
        f.face([sponda(p,r0,z),sponda(p,r1,z),sponda(q,r1,z),sponda(q,r0,z)][::1 if r1 < r0 else -1],mat)


def cordolo(f, line, side):
    """White kerb and the green line of the tide. side is 1 where the land lies to the right of the line."""
    nastro(f,line,-side*.02,side*.16,.014,'Istria')
    for z0,z1,mat in ((-.3,-.12,'Alghe'),(-.12,-.0,'Pietra bagnata')):
        for p,q in zip(line,line[1:]):
            f.face([sponda(p,-side*.014,z0),sponda(q,-side*.014,z0),sponda(q,-side*.014,z1),sponda(p,-side*.014,z1)][::-side],mat)


def suoli():
    f = Frame('Road bed')
    far = lambda d: -60.
    a, b = (lambda d: rio_sx(d)-.72), (lambda d: rio_sx(d)+.72)
    strato(f,far,a,-66.,15.4,'Masegni')
    strato(f,b,sinistra,-66.,15.4,'Masegni')
    f.face([(float(a(15.4)),15.4,suolo(15.4)-.66),(float(b(15.4)),15.4,suolo(15.4)-.66),(float(b(15.4)),15.4,suolo(15.4)),(float(a(15.4)),15.4,suolo(15.4))],'Fondamenta')
    strato(f,far,sinistra,15.4,47.,'Masegni',-.02)
    strato(f,lambda d: np.interp(d,costa_d,costa_x),sinistra,47.,73.6,'Masegni',-.02)
    a, b = (lambda d: rio_dx(d)-.72), (lambda d: rio_dx(d)+.72)
    strato(f,destra,canale,-66.,-28.8,'Masegni')
    strato(f,destra,a,-28.8,.8,'Masegni')
    strato(f,b,canale,-28.8,-1.,'Masegni')
    strato(f,destra,canale,.8,18.4,'Masegni')
    near, far = giudecca
    n = 40
    rows = []
    for i in range(n+1):
        t = (i/n)*(len(near)-1)
        j = min(len(near)-2,int(t))
        p, q = [tuple(s[j][k]+(s[j+1][k]-s[j][k])*(t-j) for k in (0,1)) for s in (near,far)]
        rows.append([(p[0]+(q[0]-p[0])*v,p[1]+(q[1]-p[1])*v) for v in (0.,.33,.66,1.)])
    for r,s in zip(rows,rows[1:]):
        for v in range(3):
            f.face([(*p,suolo(p[1])-.02) for p in (r[v],s[v],s[v+1],r[v+1])],'Masegni')
        for p,q in ((r[0],s[0]),(s[3],r[3])):
            f.face([(*p,suolo(p[1])-.62),(*q,suolo(q[1])-.62),(*q,suolo(q[1])-.02),(*p,suolo(p[1])-.02)],'Fondamenta')
    p, q = rows[0][0], rows[0][3]
    f.face([(*q,suolo(q[1])-.62),(*p,suolo(p[1])-.62),(*p,suolo(p[1])-.02),(*q,suolo(q[1])-.02)],'Fondamenta')
    g = Frame('Fondamenta')
    cordolo(g,riva_sx[::7],-1)
    cordolo(g,riva_dx[::7],1)
    cordolo(g,zattere[::9],1)
    for side,d0,d1,shore in ((-1,-60.,15.,rio_sx),(1,-60.,15.,rio_sx),(-1,-27.,0.,rio_dx),(1,-27.,-.6,rio_dx)):
        line = curva([(float(shore(d0+(d1-d0)*i/14))+side*.72,d0+(d1-d0)*i/14) for i in range(15)],1.)
        cordolo(g,line,side)


def ponte_accademia(rng):
    """The wooden arch of the Accademia, one span with stairs up and down."""
    a, b = (float(sinistra(-41.6))-.4,-41.6), (float(destra(-43.6))+.4,-43.6)
    w = hypot(b[0]-a[0],b[1]-a[1])
    f = Frame('Ponte dell’Accademia',(a[0]+b[0])*.5,(a[1]+b[1])*.5,0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    n = 20
    def deck(u):
        return .1+1.36*(1.-(2.*u/w)**2)
    def arco(u):
        return -.16+1.4*(1.-(2.*u/w)**2)
    us = [w*(i/n-.5) for i in range(n+1)]
    for i,(u,v) in enumerate(zip(us,us[1:])):
        f.beam((u,0.,deck(u)),(v,0.,deck(v)),.06,1.02,'Tavole')
        for s in (-1,1):
            f.child(0.,s*.46).beam((u,0.,arco(u)),(v,0.,arco(v)),.11,.09,'Ponte')
            g = f.child(0.,s*.5)
            g.beam((u,0.,deck(u)+.36),(v,0.,deck(v)+.36),.035,.05,'Ponte')
            for k in (.12,.24):
                g.beam((u,0.,deck(u)+k),(v,0.,deck(v)+k),.014,.014,'Ferro')
            g.box(u,0.,deck(u)+.17,.035,.04,.4,'Ponte')
            f.box(u,s*.46,(deck(u)+arco(u))*.5,.05,.07,max(.05,deck(u)-arco(u)),'Ponte')
            if abs(u+v) > .5:
                g = f.child(0.,s*.44)
                g.beam((u,0.,arco(u)),(v,0.,deck(v)-.03),.035,.04,'Ponte')
        f.box((u+v)*.5,0.,(arco(u)+arco(v))*.5,.05,.86,.05,'Ponte')
    for s in (-1,1):
        f.box(s*(w*.5+.1),0.,-.12,.9,1.5,.64,'Istria')
        for y in (-.6,.6):
            f.box(s*(w*.5-.05),y,.3,.24,.2,.6,'Istria')
            lampione(f.child(s*(w*.5-.05),y,.58),.8,light=s*y > 0.,watts=4.)
    for s in (-.24,.2):
        lampione(f.child(s*w,-.5,deck(s*w)+.1),.72,light=s > 0.,watts=5.)
    folla('Ponte • gente',[(*world(f,u,rng.uniform(-.3,.3)),deck(u)+.03,rng.randint(1,2)) for u in [w*(rng.random()-.5)*.86 for _ in range(13)]],rng)


def bucato(f, a, b, rng):
    """Washing on a line across a canal."""
    n = 8
    pts = [tuple(p+(q-p)*i/n-(.16*sin(pi*i/n) if k == 2 else 0.) for k,(p,q) in enumerate(zip(a,b))) for i in range(n+1)]
    f.line(pts,.006,'Lino',n=3)
    for p,q in zip(pts[1:-1],pts[2:-1]):
        t, drop = rng.uniform(.1,.24), rng.uniform(.14,.26)
        u, v = [tuple(p[k]+(q[k]-p[k])*e for k in range(3)) for e in (t,t+rng.uniform(.45,.66))]
        f.face([(u[0],u[1],u[2]-drop),(v[0],v[1],v[2]-drop),v,u],rng.choice(('Lino','Lino','Celeste','Rosso','Giallo','Rosa viva','Turchese')))


def ponticello(f, w, rise=.36, wide=.6, tone='Mattone chiaro'):
    """A small humped bridge over a rio."""
    n = 8
    top = [(w*(i/n-.5)*1.3,.02+rise*(1.-(2.*i/n-1.)**2)) for i in range(n+1)]
    low = [(w*(i/n-.5)*.92,-.5+(rise+.36)*sqrt(max(0.,1.-(2.*i/n-1.)**2))) for i in range(n+1)]
    for (a,z),(b,y),(c,u),(e,v) in zip(top,top[1:],low,low[1:]):
        f.face([(a,-wide*.5,z),(b,-wide*.5,y),(b,wide*.5,y),(a,wide*.5,z)],'Masegni chiari')
        f.face([(c,-wide*.5,u),(c,wide*.5,u),(e,wide*.5,v),(e,-wide*.5,v)],'Ombra')
        for s in (-1,1):
            f.face([(c,s*wide*.5,u),(e,s*wide*.5,v),(b,s*wide*.5,y),(a,s*wide*.5,z)][::-s],tone)
            f.child(0.,s*wide*.5).beam((a,0.,z+.13),(b,0.,y+.13),.2,.05,tone)
            f.child(0.,s*wide*.5).beam((a,0.,z+.25),(b,0.,y+.25),.05,.09,'Istria')


# --- Water, islands and horizon ------------------------------------------------------------------

wakes = ((-5.7,6.4,-76.,3.7,1.),(-7.1,17.6,72.,3.,.8),(-8.9,9.4,-98.,1.3,1.),(1.9,-13.2,-76.,1.3,1.),(1.4,31.4,24.,1.2,.8),(16.8,14.6,-52.,3.4,.9),
         (22.5,8.,-60.,1.3,.8),(1.7,-29.6,74.,1.3,.8),(12.6,24.6,150.,1.2,.7),(5.6,47.,20.,1.4,.6))


def acqua():
    """Jade in the canals, blue-green in the basin, paler bands of wind towards the Lido."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .018
    for slot,value in (('Roughness',.12),('Metallic',.3),('Specular IOR Level',.4)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0f4d63')
    ramp.color_ramp.elements[1].color = color('2b86a0')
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
    for label,tone in (('Giada','2f8f7d'),('Vento','8fbcc9')):
        blend = add('ShaderNodeMixRGB')
        link(field(label),blend.inputs[0])
        link(out,blend.inputs[1])
        blend.inputs[2].default_value = color(tone)
        out = blend.outputs[0]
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
    # The path of light lies below the setting sun, and at dawn below the rising one.
    path = add('ShaderNodeMixRGB')
    link(field('Sole'),path.inputs[1])
    link(field('Alba'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
    link(product(path.outputs[0],grain((2.6,2.6,1.),.5,.66)),bs.inputs['Emission Strength'])
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.9,'evening':1.5,'dusk':.16}.get(phase,0.)),frame)
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(product(field('Foam'),grain((5.2,5.2,1.),.2,.6)),surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    # A grid in the frame, so that the ripples keep their size towards the horizon. Quads under the city are left out.
    ds, d = [], -62.
    while d < last:
        ds.append(d)
        d += .34+.011*max(0.,d-14.)
    ds = np.array(ds+[last])
    us = np.linspace(-26.5,26.5,177)
    level = np.array([suolo(v)-tide*misura(v) for v in ds])
    U, D = np.meshgrid(us,ds,indexing='ij')
    X = U/np.array([lens.scale(v,z) for v,z in zip(ds,level)])
    K = np.array([misura(v) for v in ds])
    roll = .7*np.sin(.746*X+.681*D)+.4*np.cos(1.413*X-.841*D)
    foam = np.zeros(X.shape)
    for a,b,yaw,l,power in wakes:
        c, s = cos(radians(yaw)), sin(radians(yaw))
        back, side = -((X-a)*c+(D-b)*s)-.2*l, abs((D-b)*c-(X-a)*s)
        k = np.maximum(0.,back)
        edge = np.exp(-((side-.1*l-.2*k)/(.07+.03*k))**2)*((back > 0.) | (side > .08*l))
        foam = np.maximum(foam,(back > -.5*l)*power*(edge+.8*np.exp(-(side/(.08*l+.04*k))**2)*(back > 0.))*np.exp(-k/(1.6*l+1.)))
    foam = np.minimum(1.,foam)
    canal = np.minimum(1.,np.maximum(0.,(14.-D)/14.))*(X < canale(D))
    far = np.minimum(1.,np.maximum(0.,(D-20.)/50.))
    fields = {'Foam':foam,'Giada':np.minimum(1.,.24+.6*canal),
              'Vento':np.clip((.08+.42*far)*(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.31*D-.05*X+1.))+.12*far,0.,.6)}
    for label,sun_at in (('Sole',sunset),('Alba',sunrise)):
        fields[label] = np.exp(-((U-sun_at)/(.5+.05*np.maximum(0.,last-D)))**2)*np.clip((D-4.)/16.,0.,1.)
    Z = level+K*(.012*np.sin(.8*X+3.3*D+roll)+.007*np.cos(.947*X-5.2*D+.67*roll))+.02*foam*K
    land = terra(X,D,.42*K)
    keep = ~(land[:-1,:-1] & land[1:,:-1] & land[1:,1:] & land[:-1,1:])
    n = len(ds)
    i, j = np.nonzero(keep)
    quads = np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1)
    used, back = np.unique(quads,return_inverse=True)
    points = np.stack((C*X+S*D,-S*X+C*D,Z),-1).reshape(-1,3)[used]
    ob = mesh('Laguna',points.tolist(),back.reshape(-1,4).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.reshape(-1)[used].astype(np.float32))


horizon = skyline-.0085


def mare_aperto():
    """The Adriatic behind the Lido and the lagoon in front of it. Both go on downwards, so a tilt never opens a gap."""
    for name,d,top,tones in (('Adriatico',140.,horizon,('6f8aa6','7fb0c8','7f9cb6','2f5082','0b3a63')),
                             ('Laguna nord',124.9,skyline+.0004,('8298ac','93bdc9','9aaab6','40608c','15446e'))):
        bs = surface(name,'000000',1.).node_tree.nodes['Principled BSDF']
        bs.inputs['Specular IOR Level'].default_value = 0.
        bs.inputs['Emission Strength'].default_value = 1.
        for frame,phase in moments:
            key(bs.inputs['Emission Color'],'default_value',color(tones[('dawn','day','evening','dusk','night').index(phase)]),frame)
        (x,z), (y,_) = lens.at(-46.,top,d), lens.at(46.,top,d)
        Frame('Valley • '+name).face([(x,d,z-14.),(y,d,z-14.),(y,d,z),(x,d,z)],name)


def lidi():
    """The Lido as a thin green line, the inlet with its light, and ships on the open sea."""
    bd.hills('Lido',[(-5.2,.0),(-4.4,.13),(-1.,.17),(3.,.15),(8.,.19),(14.,.16),(24.,.2)],126.,skyline,haze=.42,seed=5,detail=.7,spread=.5)
    bd.hills('Cavallino',[(-24.,.16),(-17.,.13),(-11.,.15),(-8.4,.1),(-7.7,.0)],126.,skyline,haze=.46,seed=8,detail=.7,spread=.5)
    for name,parts,u,haze_ in (('Faro di San Nicolò',bd.lighthouse(.55,bands=None),-5.4,.34),('San Nicolò',bd.tower(.42,.09,wall='cream',cap='redtile',clock=False),-2.6,.4),
                               ('Tempio votivo',bd.domed(.42,.3,wall='stone',portico=False),1.8,.42),('Excelsior',bd.domed(.4,.34,wall='cream',cap='copper',turrets=2,portico=False),15.6,.42)):
        x, z = lens.at(u,skyline+.0005,124.)
        bd.put(parts,name,x,124.,z,.2,haze=haze_,paint=True,scale=1./lens.scale(124.))
    rng_ = Random(4)
    for i in range(34):
        u = rng_.uniform(-3.8,22.)
        x, z = lens.at(u,skyline-.0008,124.5)
        w, h = rng_.uniform(.12,.3), rng_.uniform(.07,.13)
        b = city_parts()
        b.block(0,0,h*.5,w,.1,h,rng_.choice(('cream','rose','stone')))
        b.block(0,0,h*1.1,w*1.05,.12,h*.24,'redtile')
        bd.put(b,'Lido • case %02d'%i,x,124.5,z,0.,haze=.5,paint=True,scale=1./lens.scale(124.5))
    for i,(u,l,kind,turn) in enumerate(((-14.6,.95,'cargo',.2),(-6.2,.8,'container',2.9),(6.4,.7,'ferry',.3),(18.6,.95,'cargo',3.))):
        x, z = lens.at(u,horizon+.0022,137.)
        bd.put(bd.ship(l,kind),'Nave %d'%i,x,137.,z,turn,haze=.42,paint=True,scale=1./lens.scale(137.))


# --- The two banks -------------------------------------------------------------------------------

def venier(f, w, rng):
    """Venier dei Leoni, begun as a huge palace and left at one storey of white stone, with a garden behind."""
    prisma(f,rettangolo(w,1.7),-.75,.9,'Istria','Marmo')
    segna([world(f,*p) for p in rettangolo(w,1.7)],.9)
    f.box(0.,-.006,-.17,w+.03,.05,.2,'Alghe')
    for j in range(4):
        f.box(0.,-.012,.13+.2*j,w+.02,.03,.13,'Marmo')
    for i in range(9):
        u = ((i+.5)/9-.5)*w
        if i == 4:
            porta_acqua(f,u,.44,.7,'retta')
        else:
            luce(f,u,.2,.24,.44,'retta',vetro(rng,True),.04,'Marmo',-.02)
            f.lump(u+w/18,-.05,.12,.05,.05,.06,'Istria',n=6)   # the lions along the water
    balcone(f,0.,.92,w+.04,.1,.14)
    pontile(f.child(1.3,-.06),1.2,.8,-.02)
    folla('Venier • terrazza',[(*world(f,u,.8),.92,2) for u in (-1.5,-.4,.9,1.7)],rng,.28)


def chiesa(name, x, d, turn, w, l, h, tone='Mattone', *, front='Istria', rosone=True, roof='Coppi'):
    """A plain nave with a gable front and a rose window."""
    z = suolo(d)
    f = Frame(name,x,d,z,turn)
    prisma(f,rettangolo(w,l),-.5,h,tone)
    top = h+.42*w
    for s in (-1,1):
        a, b, c, e = (s*(w*.5+.06),-.05,h-.04),(s*(w*.5+.06),l+.05,h-.04),(0.,l+.05,top),(0.,-.05,top)
        falda(f,*((a,b,c,e) if s > 0 else (b,a,e,c)),roof,.17)
        f.beam((s*(w*.5+.05),-.04,h-.02),(0.,-.04,top+.02),.07,.12,front)
        f.box(s*w*.46,-.02,h*.5,.1,.08,h,front)
    f.face([(-w*.5,0.,h),(w*.5,0.,h),(0.,0.,top)],tone)
    f.face([(w*.5,l,h),(-w*.5,l,h),(0.,l,top)],tone)
    luce(f,0.,.02,.24*w,.4*h,'ogiva' if tone == 'Mattone' else 'tonda','Porta',.05,front)
    if rosone:
        r = .13*w
        f.face([(1.3*r*cos(pi*k/8),-.012,h*.86+1.3*r*sin(pi*k/8)) for k in range(16)],front)
        f.face([(r*cos(pi*k/8),-.018,h*.86+r*sin(pi*k/8)) for k in range(16)],'Vetrata')
    for s in (-1,1):
        luce(f,s*.3*w,.3*h,.1*w,.5*h,'ogiva' if tone == 'Mattone' else 'tonda','Vetrata',.03,front)
    for g in (f.child(-w*.5,l*.5,0.,-90.),f.child(w*.5,l*.5,0.,90.)):
        if verso(world(g,-l*.5,0.),world(g,l*.5,0.)) < .1:
            continue
        n = max(3,round(l/(.45*w)))
        for i in range(n):
            u = ((i+.5)/n-.5)*l
            luce(g,u,.34*h,.13*w,.44*h,'ogiva' if tone == 'Mattone' else 'tonda','Vetrata',.03,front)
            g.box(u+.5*l/n,-.03,h*.48,.05*w,.08,h*.92,tone)
        for i in range(4*n):
            g.box(((i+.5)/4/n-.5)*l,-.02,h-.13,.5*l/4/n,.05,.07,front)
        g.box(0.,-.02,h-.06,l,.07,.05,front)
    segna([world(f,*p) for p in rettangolo(w,l)],z+h+.2)
    return f


def rive(rng):
    """The palaces of the Grand Canal in their order on both banks, from the bridge to the basin."""
    left = schiera(riva_sx,-1,-37.6,[
        (0.,4.4,3.9,4.1,13.,'Giallo antico','ogiva',5,dict(porte=2,fianco=True)),   # Cavalli-Franchetti
        (1.1,2.4,3.6,3.6,13.,'Salmone','ogiva',4,{}),                       # Barbaro, the Gothic house
        (0.,1.8,3.6,3.3,13.,'Avorio','tonda',3,{}),                         # and the later one
        (0.,1.5,3.2,2.6,12.,'Ocra','tonda',2,{}),
        (.9,1.5,2.,1.3,14.,'Rosso veneziano','tonda',1,dict(piani=1)),      # Casina delle Rose
        (.9,4.5,4.6,4.7,12.,'Avorio','tonda',7,dict(porte=3,fianco=True)),     # Ca' Granda
        (1.1,2.2,3.4,3.1,8.,'Rosa','ogiva',3,{}), (0.,1.8,3.2,2.7,8.,'Crema','tonda',3,{}),
        (.9,2.6,3.4,3.,8.,'Ocra','ogiva',4,dict(terrazza=1.)),              # Gritti
        (0.,1.9,3.2,2.8,8.,'Terra','tonda',3,{}), (0.,1.,2.6,2.6,8.,'Mattone chiaro','ogiva',2,{}),
        (0.,2.8,3.2,3.1,8.,'Avorio','tonda',5,{}), (.7,2.4,3.2,3.2,8.,'Marmorino','tonda',4,{}),
        (.8,2.,3.,2.9,8.,'Rosa','tonda',3,{}), (0.,3.,3.2,3.2,8.,'Salmone','ogiva',5,{}),
        (.5,2.,2.8,3.,8.,'Ocra','retta',3,{}), (0.,1.8,2.8,2.8,8.,'Crema','tonda',3,{}),
        (0.,1.8,2.6,2.9,8.,'Terra','retta',3,{})],rng,'Canal Grande • riva sinistra')
    right = schiera(riva_dx,1,-38.6,[
        (0.,3.1,3.4,3.4,12.,'Avorio','tonda',5,dict(fianco=True)),          # Contarini dal Zaffo
        (.2,2.3,2.8,2.8,12.,'Rosa','tonda',3,{}),                           # Balbi Valier
        (.9,2.6,3.2,3.,12.,'Ocra','tonda',3,{}),                            # Loredan Cini
        (2.6,2.2,3.,2.9,14.,'Terra','tonda',3,dict(mosaico=True,fianco=True)),   # Barbarigo
        (0.,2.2,3.2,3.3,14.,'Rosso veneziano','ogiva',4,{}),                # da Mula Morosini
        (.3,1.5,2.8,2.5,14.,'Crema','tonda',2,{}),
        (.4,4.3,1.7,.9,9.,None,'',0,{}),                                    # Venier dei Leoni
        (.4,1.35,2.6,3.3,16.,'Marmo','tonda',3,dict(tondi=True,terrazza=0.,pende=.035)),   # Dario
        (0.,1.2,2.6,2.8,14.,'Ocra','ogiva',2,{}),                           # Barbaro Wolkoff
        (.4,1.5,2.8,3.,13.,'Salmone','tonda',3,dict(mosaico=True)),         # Salviati
        (0.,1.6,2.8,2.8,12.,'Rosso veneziano','ogiva',4,{}),                # Orio Semitecolo
        (0.,2.1,3.,3.2,10.,'Avorio','ogiva',5,dict(fianco=True))],rng,'Canal Grande • riva destra')   # Genovese
    venier(right[6],4.3,rng)
    # On this side of the bridge stand Giustinian Lolin and its neighbours, opposite them the Accademia.
    schiera(riva_sx,-1,-60.,[(0.,3.4,3.2,2.7,12.,'Rosa','tonda',4,{}),(0.,2.6,3.2,3.1,12.,'Ocra','ogiva',3,dict(fianco=True)),
                             (0.,3.4,3.2,3.4,12.,'Avorio','tonda',5,dict(fianco=True)),(.1,2.2,3.,2.6,12.,'Rosso veneziano','tonda',3,dict(terrazza=1.))],rng,'San Vidal')
    schiera(riva_dx,1,-60.,[(0.,3.2,3.2,3.,10.,'Terra','tonda',4,{}),(0.,2.6,3.2,2.7,10.,'Crema','retta',3,{}),(0.,3.,3.2,3.1,10.,'Salmone','ogiva',4,{}),
                            (0.,2.4,3.,2.7,10.,'Ocra','tonda',3,dict(terrazza=1.))],rng,'Carità')
    for f,n in [(f,2+(i*5)%3) for i,f in enumerate(left[:6]+right)]:
        for i in range(n):
            for s in (-1,1):
                x, d = .34+.26*i, -.42-.12*(i%2)
                pair = strisce[(round(7*f.origin.x)+round(3*f.origin.y))%len(strisce)]
                palina(f,s*x,d,rng.uniform(.62,.8),pair,-tide)
    for f,x,w in ((left[0],-1.3,1.),(left[5],0.,1.3),(right[3],.0,.7),(right[11],0.,.9)):
        pontile(f.child(x,-.05),w,.72,-.03)
    return left, right


def quartieri(rng):
    """Mark out the plots of San Marco and Dorsoduro behind the palaces."""
    def fascia(lo, hi, d0, d1):
        return [(float(f(d)),d) for f,d in ((lo,d0),(hi,d0),(hi,d1),(lo,d1))]
    lots = []
    keep = ((-19.4,-23.2,5.4,8.4),(-17.6,-34.5,5.2,4.4),(-21.4,-6.4,5.6,4.6),(-17.4,4.6,3.6,3.))
    back = lambda d: sinistra(d)-4.75+max(0.,d+16.)*.09
    for d0,d1 in ((-37.9,-28.3),(-27.5,-17.2),(-16.4,-9.4)):
        lots += quartiere('San Marco',fascia(lambda d: rio_sx(d)+1.55,back,d0,d1),rng,keep)
    for d0,d1 in ((-55.,-46.6),(-45.8,-38.7),(-37.9,-28.2),(-27.3,-16.8),(-15.9,-5.4),(-4.5,5.6),(6.4,15.6)):
        lots += quartiere('San Marco',fascia(lambda d: -27.5,lambda d: rio_sx(d)-.95,d0,d1),rng,keep)
    lots += quartiere('San Marco',[(-14.6,16.2),(-12.2,15.7),(-11.5,18.5),(-14.2,19.4)],rng)
    lots += quartiere('San Marco',[(-20.4,16.9),(-15.2,16.9),(-14.9,19.8),(-15.6,23.2),(-18.4,23.6),(-20.6,22.4)],rng)
    town.reserve(-17.8,20.2,5.4,7.2)
    keep = ((7.2,-44.6,6.4,7.2),(9.4,-27.2,4.,3.),(19.4,-11.4,4.4,5.),(9.5,-20.5,4.4,5.))
    for d0,d1 in ((-57.,-48.),(-47.2,-39.4),(-38.5,-29.9)):
        lots += quartiere('Dorsoduro',fascia(lambda d: destra(d)+4.1,lambda d: 31.,d0,d1),rng,keep)
    lots += quartiere('Dorsoduro',fascia(lambda d: destra(d)+3.9,lambda d: rio_dx(d)-.95,-24.6,-16.6),rng,keep)
    lots += quartiere('Dorsoduro',[(9.2,-15.8),(13.9,-15.8),(14.7,-8.6),(9.4,-8.6)],rng,keep)
    lots += quartiere('Dorsoduro',[(9.9,-7.8),(14.8,-7.8),(16.2,-1.4),(10.6,1.2)],rng,keep)
    for d0,d1 in ((-28.,-18.4),(-17.6,-8.4),(-7.6,-2.)):
        lots += quartiere('Dorsoduro',fascia(lambda d: rio_dx(d)+1.55,lambda d: canale(d)-1.35,d0,d1),rng,keep)
    lots += quartiere('Dorsoduro',[(11.,2.),(14.7,1.8),(11.6,5.4),(10.9,5.6)],rng,keep)
    return lots


def campi(rng):
    """Churches, bell towers and squares among the houses."""
    chiesa('Santo Stefano',-20.6,-26.6,-14.,2.7,6.4,3.)
    g = Frame('Santo Stefano • campanile',-17.2,-20.6,0.,-14.)
    campanile(g,9.2,.98,cella='Mattone chiaro',archi=3,fusto=.7,cima='Mattone',forma='cipolla',lean=(.055,-.02))
    g = Frame('San Maurizio • campanile',-9.3,-9.4,0.,-10.)
    campanile(g,5.6,.7,fusto=.68,forma='cono',cima='Coppi',lean=(-.045,.0))
    f = Frame('La Fenice',-21.4,-8.6,0.,-12.)
    prisma(f,rettangolo(4.6,3.9),-.4,3.1,'Avorio')
    padiglione(f,rettangolo(4.6,3.9),3.1,.3,.1,'Coppi scuri')
    prisma(f,rettangolo(2.6,1.7,1.2),3.1,4.3,'Avorio')
    padiglione(f,rettangolo(2.6,1.7,1.2),4.3,.3,.08,'Coppi scuri')
    segna([world(f,*p) for p in rettangolo(4.6,3.9)],3.3)
    finestre(f,(-2.3,0.),(2.3,0.),0.,3.1,rng,'Scuri grigi',1.,'tonda')
    chiesa('San Moisè',-17.4,3.4,-16.,1.9,2.6,2.,'Marmorino')
    g = Frame('San Moisè • campanile',-15.9,6.4,0.,-16.)
    campanile(g,4.6,.56,fusto=.68,forma='cono',cima='Coppi',lean=(.03,.02))
    chiesa('Santa Maria della Carità',6.4,-47.4,24.,2.6,5.6,2.9)
    chiesa('San Giorgio in Campo San Vio',8.7,-27.6,16.,1.5,2.4,1.7,rosone=True)
    chiesa('San Gregorio',6.4,-5.6,-55.,1.9,3.6,2.5)
    # The Gesuati stand with their back to us: two small bell towers beside the choir, then the dome.
    f = Frame('Gesuati',18.6,-13.4,0.,-22.)
    prisma(f,rettangolo(2.5,4.4),-.4,2.7,'Marmorino')
    padiglione(f,rettangolo(2.5,4.4),2.7,.3,.08,'Coppi')
    segna([world(f,*p) for p in rettangolo(2.5,4.4)],2.9)
    tornio(f,[(2.6,.78),(3.4,.78),(3.4,.88),(3.5,.88)],'Marmorino',20,0.,1.3)
    q, r = cupola(f,'Gesuati • cupola',3.48,.82,.8,n=28,m=9,ribs=12,stop=.15,rib=.02,d=1.3)
    tornio(f,[(q-.02,.14),(q+.26,.14),(q+.28,.2),(q+.5,.01)],'Istria',8,0.,1.3)
    for s in (-1,1):
        campanile(f.child(s*1.02,.3),4.3,.44,canna='Marmorino',fusto=.74,forma='cipolla',cima='Piombo',archi=1)
    for x,d in ((-18.2,-33.4),(3.4,-43.4),(6.6,-28.6),(-.6,-3.6)):
        g = Frame('Vere da pozzo',x,d,0.)
        tornio(g,[(0.,.3),(.05,.3),(.05,.2),(.1,.17),(.26,.19),(.3,.23),(.34,.23),(.34,.15)],'Istria',8,turn=.5)


# --- Behind the basin ----------------------------------------------------------------------------

def redentore():
    """Palladio's votive church on the Giudecca, white front, two slim turrets and the lead dome."""
    f = Frame('Redentore',18.6,30.2,suolo(29.5),-62.)
    prisma(f,rettangolo(1.5,2.6),-.4,1.1,'Marmorino')
    padiglione(f,rettangolo(1.5,2.6),1.1,.36,.04,'Coppi',0.)
    f.box(0.,-.035,.6,1.05,.16,1.2,'Marmo')
    frontone(f,-.1,1.22,1.1,.3,.2,'Marmo')
    frontone(f,-.02,.92,1.66,.34,.1,'Marmo')
    for x in (-.4,-.14,.14,.4):
        f.tube((x,-.14,.1),(x,-.14,1.16),.045,'Marmo',n=6)
    luce(f,0.,.02,.22,.6,'tonda','Porta',.03,'Istria',-.12)
    prisma(f,[(-1.4,-.9),(1.4,-.9),(.7,-.05),(-.7,-.05)],-.4,.06,'Istria')
    tornio(f,[(1.2,.5),(1.8,.5),(1.82,.57),(1.88,.57)],'Marmorino',18,0.,2.2)
    q, r = cupola(f,'Redentore • cupola',1.86,.54,.6,n=26,m=9,ribs=12,stop=.12,rib=.016,d=2.2)
    tornio(f,[(q-.02,.09),(q+.2,.09),(q+.22,.12),(q+.36,.01)],'Istria',8,0.,2.2)
    for s in (-1,1):
        tornio(f,[(1.,.13),(2.3,.11),(2.32,.14),(2.7,.01)],'Mattone chiaro',8,s*.62,2.5)
    segna([world(f,*p) for p in rettangolo(1.7,3.)],suolo(29.5)+1.4)
    town.reserve(*world(f,0.,.8),2.6,4.4,radians(-62.))
    g = Frame('Zitelle',12.2,36.2,suolo(35.4),-50.)
    prisma(g,rettangolo(1.1,1.2),-.4,.95,'Marmo')
    frontone(g,-.05,.95,1.16,.3,.16,'Marmo')
    tornio(g,[(.9,.42),(1.3,.42)],'Marmorino',16,0.,.7)
    q, r = cupola(g,'Zitelle • cupola',1.3,.45,.5,n=22,m=8,ribs=8,stop=.14,rib=.014,d=.7)
    tornio(g,[(q-.02,.08),(q+.24,.02)],'Istria',8,0.,.7)
    town.reserve(12.6,36.6,2.2,2.4,.4)


def castello(rng):
    """The roofs of Castello and the Giudecca run on to the lagoon with their real bell towers."""
    zona = [(-19.6,24.2),(-14.6,16.),(-11.2,15.4),(-5.2,25.),(-3.2,31.6),(-8.6,34.2),(-17.,33.4)]
    def sereno(x, d):
        return bool(terra(x,d,.62)) and d > 15.6 and not dentro(zona,x,d) and not (d < 34. and x < -5. and x > sinistra(d)-1.5) and x < verde(d)
    town.reserve(-13.4,33.6,1.2,1.2)
    for name,x,d,h,w,opt in (
            ('San Zaccaria',-8.4,36.4,2.7,.42,dict(cima='Coppi',forma='piramide')),
            ('San Giorgio dei Greci',-9.8,41.6,3.1,.4,dict(canna='Istria in ombra',cima='Piombo',forma='cipolla',lean=(.075,.01))),
            ('Santa Maria Formosa',-17.6,38.4,3.2,.46,dict(canna='Marmorino',cima='Istria',forma='cipolla')),
            ('San Francesco della Vigna',-13.6,50.,3.9,.44,dict(cima='Coppi',forma='cono')),
            ('Santi Apostoli',-26.,33.,3.3,.44,dict(cima='Piombo',forma='cipolla',lean=(.03,0.))),
            ('San Pietro di Castello',4.6,66.4,3.3,.46,dict(canna='Istria',cima='Istria',forma='cipolla',lean=(-.05,0.))),
            ('Sant’Elena',22.6,71.4,2.9,.36,dict(cima='Mattone chiaro',forma='piramide')),
            ('Santa Eufemia',27.4,22.2,2.3,.34,dict(cima='Coppi',forma='cono'))):
        f = Frame(name+' • campanile',x,d,suolo(d),rng.uniform(-28.,-8.))
        campanile(f,h,w,**opt)
        town.reserve(x,d,w+.5,w+.5)
    for name,x,d,w,l,h,turn,tone in (('San Zaccaria',-7.7,38.,1.2,1.9,1.35,-30.,'Marmo'),('Santi Giovanni e Paolo',-20.4,42.4,1.2,2.9,1.24,-34.,'Mattone'),
                                     ('San Francesco della Vigna • navata',-14.4,50.8,.95,1.9,.95,-30.,'Marmorino'),('Sant’Elena • navata',21.6,71.4,.6,1.3,.55,-20.,'Mattone')):
        f = chiesa(name,x,d,turn,w,l,h,tone,rosone=w > 1.)
        town.reserve(*world(f,0.,l*.5),w+.5,l+.5,radians(turn))
    f = Frame('Santi Giovanni e Paolo • cupola',-19.1,44.3,suolo(44.3))
    tornio(f,[(.8,.42),(1.72,.42),(1.72,.48),(1.76,.48)],'Mattone chiaro',18)
    q, r = cupola(f,'San Zanipolo • cupola',1.74,.45,.5,n=26,m=9,ribs=12,stop=.14,rib=.014)
    tornio(f,[(q-.02,.07),(q+.17,.07),(q+.3,.01)],'Istria',8)
    f = Frame('San Pietro di Castello',3.4,65.4,suolo(65.4),-24.)
    prisma(f,rettangolo(1.3,1.8),-.3,1.,'Marmorino')
    padiglione(f,rettangolo(1.3,1.8),1.,.4,.04,'Coppi',0.)
    tornio(f,[(1.1,.4),(1.6,.4)],'Marmorino',16,0.,1.1)
    q, r = cupola(f,'San Pietro • cupola',1.6,.43,.48,n=22,m=8,ribs=8,stop=.14,rib=.014,d=1.1)
    tornio(f,[(q-.02,.07),(q+.24,.01)],'Istria',8,0.,1.1)
    town.reserve(*world(f,0.,.9),2.,2.8,radians(-24.))
    # The Arsenal: long sheds and the yellow and red cranes of its docks.
    for x,d,turn in ((-6.6,57.4,-.2),(-3.4,60.2,-.2)):
        town.put(bd.hall(2.6,2.2,.95,naves=3,wall='brick',roof='b5694c'),x,d,turn,name='Arsenale • tese %d'%round(d))
    for x,d,h,tone in ((-9.6,60.4,2.6,'c9583f'),(-1.,62.6,2.9,'d9a441')):
        town.put(bd.crane(h,'harbour',tone=tone,raised=True),x,d,.5,name='Arsenale • gru %d'%round(d))
    town.fill(kinds=lambda x,d: 'old' if rng.random() < .93 else 'square',
              walls=('c96f55','dfa38a','dfb06f','ecd4ab','f0e3cb','c98a68','d8b98f','b9583f'),
              roofs=('c96f3c','d98a4c','b86336','dfa063','aa5732'),trees=('4d6638','6b8245','3c5736'),
              floors=(2,3,3,4),old=('hip','hip','gable'),roof='hip',rise=.42,leafy=.25,lit=.46,lamps=4,pane=(.54,.64),
              paving='a89f95',lawn='7f8f58',glow=.55,where=sereno)
    town.stats()


def verde(d):
    """Where the houses of Castello give way to the public gardens."""
    return float(np.interp(d,(48.,54.,60.,66.,72.),(99.,sinistra(54.)-2.2,sinistra(60.)-4.6,sinistra(66.)-8.5,6.)))


def giardini(rng):
    """The gardens and pine woods of the eastern end, the trees of the islands and the royal gardens by the Molo."""
    f = Frame('Giardini')
    n = 0
    while n < 118:
        d = rng.uniform(51.,73.4)
        x = float(sinistra(d))-rng.uniform(.3,9.5)
        if x < verde(d)+.2 or not terra(x,d,.25) or any(hypot(x-a,d-b) < r for a,b,r in ((4.4,66.2,2.),(22.4,72.,1.3))):
            continue
        g = f.child(x,d,suolo(d))
        h = rng.uniform(.8,1.25)*misura(d)*1.5
        chioma(g,'Courtyard trees • Giardini',rng.choice(('Leccio','Leccio','Pino')),h,.5*h,rng,4,.8,False,.42)
        n += 1
    for a,b,w,l in isolotti:
        for i in range(round(6.5*w)):
            t, q = rng.uniform(0.,2*pi), sqrt(rng.random())*.86
            x, d = a+w*q*cos(t), b+l*q*sin(t)
            h = rng.uniform(.8,1.3)*misura(min(last,d))*1.35
            g = f.child(x,d,suolo(d))
            if rng.random() < .1:
                cipresso(g,'Courtyard trees • isole',h*1.1,rng)
            else:
                chioma(g,'Courtyard trees • isole',rng.choice(('Leccio','Pino')),h,.54*h,rng,3,.8,False,.38)
    for i in range(16):
        p = riva_sx[next(j for j,p in enumerate(riva_sx) if p[1] > 17.4)+int(i*4.6)]
        x, d, z = sponda(p,-.95-.6*(i%2))
        h = rng.uniform(.85,1.1)
        chioma(f.child(x,d,z),'Courtyard trees • Giardini Reali','Leccio',h,.52*h,rng,6,alto=.56)
    n = 0
    while n < 46:
        x = rng.uniform(9.,40.)
        d = rng.uniform(float(np.interp(x,*zip(*giudecca[0]))),float(np.interp(x,*zip(*giudecca[1]))))
        if not terra(x,d,.3) or d < float(np.interp(x,*zip(*giudecca[0])))+2.6 or not town.plots.fits(x,d,.4,.4):
            continue
        h = rng.uniform(1.,1.5)*misura(d)*1.1
        (cipresso(f.child(x,d,suolo(d)),'Courtyard trees • Giudecca',h*1.3,rng) if rng.random() < .3 else
         chioma(f.child(x,d,suolo(d)),'Courtyard trees • Giudecca','Leccio',h,.5*h,rng,4,.8,False,.42))
        n += 1


def orti(rng):
    """The gardens on the canal and a few trees in the courtyards."""
    f = Frame('Orti')
    lawn = [(-9.4,-41.),(-6.4,-41.),(-5.5,-38.1),(-8.8,-38.1)]
    prisma(f,lawn,-.1,.05,'Istria','Prato')
    for x,d,h in ((-8.6,-40.2,1.9),(-7.3,-40.4,1.5),(-8.,-38.9,2.1),(-6.6,-39.2,1.6),(-9.2,-38.6,1.8)):
        chioma(f.child(x,d),'Courtyard trees • Franchetti','Leccio',h,.42*h,rng,9)
    for x,d,h in ((8.9,-21.6,1.7),(10.2,-20.4,2.1),(9.,-19.2,1.9),(10.9,-22.2,1.6),(11.3,-18.8,1.8),(8.2,-18.6,1.4)):
        chioma(f.child(x,d),'Courtyard trees • Venier','Leccio',h,.42*h,rng,9)
    for x,d,h in ((7.4,-28.2,1.7),(4.8,-41.,1.7),(5.7,-40.2,1.5),(-16.4,-35.4,1.8),(-18.9,-32.8,1.6)):
        chioma(f.child(x,d),'Courtyard trees • campi','Leccio',h,.42*h,rng,8)
    for x,d,h in ((-.2,33.9+1.2,.9),(2.6,38.6,1.2),(2.,39.8,1.1),(.9,40.,1.2),(-.3,40.,1.1),(2.9,37.4,1.),(-2.6,39.6,1.),(-1.6,40.2,1.1)):
        cipresso(f.child(x,d,suolo(37.)),'Courtyard trees • San Giorgio',h*1.2,rng)


def isole_laguna():
    """San Servolo and San Lazzaro on the right, Certosa, Vignole and Sant'Erasmo behind the Arsenal."""
    for k,(x,d,w,l) in enumerate(isolotti):
        e = min(last,d)
        z, s = suolo(e), misura(e)
        f = Frame('Isole • rive',0.,0.)
        loop = [(x+w*cos(2*pi*i/22)*(1.+.08*sin(3.*i+k)),d+l*sin(2*pi*i/22)) for i in range(22)]
        for (a,b),(c,g) in zip(loop,loop[1:]+loop[:1]):
            y, u = suolo(min(last,b)), suolo(min(last,g))
            f.face([(a,b,y-.6*s),(c,g,u-.6*s),(c,g,u),(a,b,y)],'Fondamenta')
            f.face([(a,b,y),(c,g,u),(x,d,z+.02)],'Prato')
        if k < 3:
            for i in range(4):
                g = Frame('Isole • conventi',x+w*(.36*i-.55),d-.15*l*(i%2),z,8.*i)
                h = (.95,.8,1.1,.7)[i]*s*1.7
                prisma(g,rettangolo(1.25*s,.8*s),-.2,h,('Mattone chiaro','Crema','Rosso veneziano','Avorio')[i])
                padiglione(g,rettangolo(1.25*s,.8*s),h,.36,.05,'Coppi',0.)
                for j in range(3):
                    panel(g,(j-1)*.36*s,-.012,h*.55,.14*s,.26*s,vetri[2+j])
            campanile(Frame('Isole • campanili',x+.2*w,d+.1,z),2.1*s*1.7,.34*s*1.7,fusto=.66,forma='cipolla',cima='Piombo',archi=1)


def bricole():
    """Bundles of oak piles mark the channels of the lagoon, some of them with a lamp."""
    f = Frame('Bricole')
    for k,line in enumerate((((-3.6,41.),(3.4,58.),(12.,72.),(17.,85.)),((9.,46.),(17.,56.),(30.,66.)),((-1.4,24.),(4.4,30.),(8.,33.)),((22.,17.),(33.,8.)))):
        pts = curva(line,2.9)
        for i,(x,d,_) in enumerate(pts):
            s, z = misura(d), suolo(min(last,d))-tide*misura(min(last,d))
            for j in range(3):
                a = 2*pi*j/3+i
                f.tube((x+.14*s*cos(a),d+.14*s*sin(a),z-.2),(x+.04*s*cos(a),d+.04*s*sin(a),z+.95*s),.055*s,'Palo',n=5)
            if i%2 == k%2:
                f.lump(x,d,z+1.03*s,.06*s,.06*s,.08*s,'Lampada' if k else 'Verde di via',n=5,bands=2)


def flotta(rng):
    """Gondolas, water buses, taxis and work boats, all of them with somewhere to go."""
    def su(d):
        return suolo(d)-tide*misura(d)+.01
    f = Frame('Vaporetti')
    vaporetto(f.child(-5.7,6.4,su(6.4),-76.),3.7,rng)
    vaporetto(f.child(-7.1,17.6,su(17.6),72.),3.,rng)
    vaporetto(f.child(16.8,14.6,su(14.6),-52.),3.4,rng)
    g = Frame('Motoscafi')
    for x,d,a in ((-8.9,9.4,-98.),(1.9,-13.2,-76.),(-4.7,30.6,64.),(22.5,8.,-60.),(1.7,-29.6,74.),(12.6,24.6,150.)):
        motoscafo(g.child(x,d,su(d),a),1.35*misura(d)**.6,rng)
    for x,d,a in ((-3.9,3.9,86.),(-11.,8.6,92.),(-5.6,24.4,40.)):
        motoscafo(g.child(x,d,su(d),a),1.3*misura(d)**.6,rng)
    g = Frame('Gondole')
    for x,d,a in ((-4.4,-3.2,128.),(-7.4,-.4,-62.),(-8.8,4.4,82.),(-7.4,2.6,-112.),(-5.2,11.8,-92.),(-9.4,14.2,66.),(-4.7,23.6,44.),(-5.4,15.6,100.),(-3.9,27.4,70.),
                  (.3,-9.6,120.),(2.9,-17.6,96.),(1.3,-24.4,-86.),(-.9,-34.4,72.),(-2.9,-40.4,-104.),(-13.6,-17.4,94.),(-14.6,-5.2,-88.),(13.8,-12.6,98.),(-5.1,-47.6,62.)):
        gondola(g.child(x,d,su(d),a),2.05*misura(d)**.8,rng)
    # Moored side by side at the Molo, the Salute, the Gritti and San Vio.
    for line,d0,n,off,turn,step in ((riva_sx,24.6,8,.72,-26.,.52),(riva_dx,3.9,4,.75,196.,.46),(riva_dx,-28.4,3,.75,192.,.46),(riva_sx,14.6,5,.75,6.,.5)):
        i = next(j for j,p in enumerate(line) if p[1] >= d0)
        for k in range(n):
            p = line[min(len(line)-1,i+int(10*step*k))]
            side = 1 if line is riva_sx else -1
            x, d, _ = sponda(p,side*(off+.36))
            gondola(g.child(x,d,su(d),turn+rng.uniform(-3.,3.)),1.9*misura(d)**.8,rng,'ormeggio')
            x, d, _ = sponda(line[min(len(line)-1,i+int(10*step*(k+.5)))],side*(off+1.2))
            palina(g,x,d,.62*misura(d),strisce[0],su(d))
    g = Frame('Barche')
    for x,d,a,l,paint,cargo in ((2.9,-24.6,82.,1.7,'Verde',True),(-2.2,-50.2,-112.,1.9,'Blu',True),(-10.3,2.6,96.,1.6,'Blu',True),(-13.,-26.4,96.,1.2,'Turchese',False),(-13.8,-13.6,94.,1.2,'Rosso',False),
                                (-15.,1.4,96.,1.2,'Celeste',False),(-15.6,6.4,92.,1.1,'Verde',False),(14.6,-14.,100.,1.2,'Blu',False),(15.9,-6.2,100.,1.2,'Rosso',False),
                                (13.,7.2,-40.,1.5,'Blu',True),(20.4,-2.6,-52.,1.5,'Verde',False),(24.4,-8.8,-58.,1.5,'Rosso',False),(-1.5,18.7,-22.,1.2,'Celeste',False),
                                (16.1,30.1,-39.,1.6,'Verde',True),(17.3,29.1,-39.,1.4,'Rosso',False),(21.5,25.2,-47.,1.6,'Blu',True),(25.7,20.2,-51.,1.5,'Turchese',False)):
        barca(g.child(x,d,su(d),a),l*misura(d)**.6,paint,rng,cargo)
    g = Frame('Vele')
    for x,d,a in ((5.6,47.,20.),(-1.,49.,150.),(14.,48.,12.),(20.,66.,160.),(8.,70.,30.),(27.,45.,14.)):
        vela(g.child(x,d,su(d),a),1.5*misura(d))


def vita(fronti, rng):
    """People, lamps, landing stages and small bridges."""
    folla('Salute • gente',[(*world(church,x,d),z,n) for x,d,z,n in (
        (-1.5,-5.2,.22,2),(1.2,-5.4,.14,2),(.2,-4.9,.43,2),(-2.6,-4.9,.36,1),(2.7,-4.8,.36,2),(-.8,-4.5,.5,2),(3.8,-3.6,.43,2),(-3.9,-3.2,.43,2),(1.8,-4.3,.5,1),
        (.9,-6.4,.02,2),(-1.6,-6.5,.02,3),(3.9,-5.9,.02,2),(-4.9,-3.9,.02,2))],rng)
    spots = []
    for i in range(24):
        p = riva_sx[next(j for j,p in enumerate(riva_sx) if p[1] > 21.6)+4*i]
        spots.append((*sponda(p,-rng.uniform(.3,.8),.01),rng.randint(1,2)))
    folla('Molo • gente',spots,rng,.25)
    folla('Zattere • gente',[(*sponda(zattere[rng.randrange(150,420)],rng.uniform(.3,1.),.01),rng.randint(1,3)) for _ in range(22)],rng,.28)
    folla('Giudecca • gente',[(x,d+rng.uniform(.5,1.4),suolo(d),rng.randint(1,2)) for x in [rng.uniform(13.,32.) for _ in range(16)]
                             for d in [float(np.interp(x,*zip(*giudecca[0])))]],rng,.26)
    folla('San Vio • gente',[(6.4+rng.uniform(-.6,1.4),-28.6+rng.uniform(-.9,1.),0.,2) for _ in range(5)],rng)
    folla('Carità • gente',[(3.6+rng.uniform(-.9,1.6),-43.6+rng.uniform(-1.8,2.4),0.,rng.randint(1,3)) for _ in range(9)],rng)
    f = Frame('Lampioni')
    for x,d in ((-1.8,-4.2),(1.9,-6.3),(-2.7,1.4),(3.4,-42.2),(5.4,-45.),(6.6,-29.6),(7.6,-39.2)):
        lampione(f.child(x,d),1.05,3,watts=7.)
    near = giudecca[0]
    for i in range(10):
        x = 13.4+2.1*i
        d = float(np.interp(x,*zip(*near)))
        lampione(f.child(x+.25,d+.3,suolo(d)),misura(d),light=False)
    # A warm light over every other water gate, where it doubles in the canal.
    for i,g in enumerate(fronti):
        if i%2 == 0:
            g.light('Porte d’acqua',(0.,-.5,.95),7.,.12,'ffbe86')
    n = 0
    for line,off,d0,d1,every in ((riva_sx,-.3,18.,46.,17),(zattere,.3,-24.,16.5,24),(riva_dx,.3,6.6,17.,22)):
        for i,p in enumerate(line):
            if d0 < p[1] < d1 and i%every == 0:
                n += 1
                lampione(f.child(*sponda(p,off)),.95*misura(p[1]),3 if line is riva_sx else 1,light=n%2 == 0,watts=7.)
    for shore,side,d0,d1 in ((rio_sx,1,-37.,-7.),(rio_dx,1,-26.,-3.)):
        for i in range(8):
            d = d0+(d1-d0)*i/7
            lampione(f.child(float(shore(d))+side*1.02,d),.9,light=shore is rio_dx or i%2 == 0,watts=8.)
    for x,d,w,a in ((float(rio_sx(-29.)),-29.,1.7,4.),(float(rio_sx(-18.2)),-18.2,1.7,-3.),(float(rio_sx(-6.)),-6.,1.7,5.),(float(rio_sx(5.2)),5.2,1.6,0.),
                    (float(rio_dx(-18.6)),-18.6,1.7,-14.),(float(rio_dx(-6.4)),-6.4,1.7,-8.),(float(rio_dx(-26.8)),-26.8,1.8,-58.)):
        ponticello(Frame('Ponticelli',x,d,0.,a),w)
    g = Frame('Rii • bucato')
    for shore,ds in ((rio_sx,(-35.,-25.4,-22.6,-13.,-10.4,-1.4)),(rio_dx,(-22.4,-13.8,-11.4))):
        for d in ds:
            x = float(shore(d))
            bucato(g,(x-1.,d,rng.uniform(1.5,1.9)),(x+(1.6 if shore is rio_dx else 1.),d+.3,rng.uniform(1.4,1.8)),rng)
    folla('Rii • gente',[(float(shore(d))+side*rng.uniform(.85,1.25),d,0.,rng.randint(1,2)) for shore,side,a,b,n in ((rio_sx,1,-38.,12.,17),(rio_dx,1,-24.,-3.,8))
                         for d in [rng.uniform(a,b) for _ in range(n)]],rng)
    fermata(Frame('Fermata Salute',-4.05,1.7,-.03,-86.),1.5,rng)
    for d in (37.6,44.):
        fermata(Frame('Fermate Riva',float(sinistra(d))+.45,d,suolo(d)-.03,90.),1.1,rng)
    fermata(Frame('Fermata Vallaresso',float(sinistra(12.2))+.7,12.2,suolo(12.2)-.03,88.),1.3,rng)
    fermata(Frame('Fermata Accademia',float(destra(-39.6))-.75,-39.6,-.03,-74.),1.5,rng)


def luci():
    """Floodlights on the white stone. The rest of the city makes do with its windows and lamps."""
    f = church
    f.light('Facciata',(0.,-6.6,.7),46.,.5,'ffd9b0',(0.,-3.,2.7))
    for s in (-1,1):
        f.light('Cappelle',(s*4.6,-4.6,.6),30.,.4,'ffd3a4',(s*2.6,-1.6,2.6))
        f.light('Tamburo',(s*2.75,-2.4,3.75),15.,.3,'ffd9b0',(s*1.2,-1.1,5.6))
    f.light('Cupola',(-3.4,-.6,3.8),18.,.3,'ffd9b0',(-1.,0.,6.8))
    f.light('Cupola minore',(3.,3.,3.6),14.,.3,'ffd3a4',(1.,4.3,5.2))
    f.light('Campanili',(4.4,5.4,2.4),16.,.3,'ffd3a4',(1.7,6.4,5.4))
    g = Frame('Luci')
    x, d = -8.1, 24.4
    g.light('Campanile',(x,d,suolo(d)+1.),22.,.3,'ffe6cc',(-8.55,26.,suolo(d)+4.4))
    g.light('Palazzo Ducale',(-6.6,25.4,suolo(d)+.3),17.,.3,'ffd3a4',(-6.8,28.6,suolo(d)+1.))
    g.light('San Marco',(-11.2,28.6,suolo(d)+1.4),11.,.3,'ffcf9c',(-10.9,31.,suolo(d)+1.4))
    g.light('San Giorgio',(-1.4,33.,suolo(34.)+.3),18.,.3,'ffd9b0',(-.8,36.,suolo(34.)+1.))
    g.light('San Giorgio alto',(-2.6,34.9,suolo(34.)+1.2),13.,.3,'ffcf9c',(-1.8,38.4,suolo(34.)+3.))
    g.light('Dogana',(-5.,16.6,suolo(17.)-.1),13.,.25,'ffd9b0',(-3.6,17.6,suolo(17.)+1.4))
    g.light('Redentore',(16.4,29.4,suolo(29.)),12.,.3,'ffd3a4',(18.6,30.4,suolo(29.)+1.))
    g.light('Santo Stefano',(-16.2,-23.6,3.9),15.,.3,'ffc58c',(-17.1,-20.6,7.2))


# -------------------------------------------------------------------------------------------------

rng = Random(1631)
haze([*(n for n in dict.fromkeys(muri)),'Istria','Istria in ombra','Marmo','Marmorino','Mattone','Rosa ducale','Coppi','Coppi chiari','Coppi scuri','Coppi rosa',
      'Piombo','Piombo chiaro','Rame verde','Masegni','Masegni chiari','Fondamenta','Prato','Legno','Ombra','Porta','Lino','Smalto','Palo',*vetri],12.,last,.42)
haze(['%s %d'%(k,i) for k in ('Pino','Leccio','Cipresso') for i in range(7)],16.,last,.4)
city_paving(material('Masegni'),.52,.32,radians(24.))

group('09  •  Laguna')
acqua()
mare_aperto()
lidi()
suoli()
isole_laguna()
bricole()
group('10  •  Santa Maria della Salute')
salute()
seminario()
dogana()
group('11  •  San Marco e San Giorgio')
campanile_san_marco()
palazzo_ducale()
basilica()
piazza()
san_giorgio()
group('12  •  Canal Grande')
campi(rng)
case = quartieri(rng)
left, right = rive(rng)
for lot,base,h,k,name in case:
    if k:
        casa(Frame(name,0.,0.,base),lot,base,h,rng,k)
    else:
        giardino(lot,base,rng)
ponte_accademia(rng)
group('13  •  Castello e Giudecca')
redentore()
castello(rng)
giardini(rng)
orti(rng)
group('14  •  Vita sull’acqua')
flotta(rng)
vita([*left[:11],*right],rng)
luci()
finish()

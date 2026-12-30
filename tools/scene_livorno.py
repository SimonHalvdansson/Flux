"""Livorno. The Terrazza Mascagni with its bandstand, looking west-south-west (bearing 253 degrees) out to sea.

The black and white floor winds along the water behind a white balustrade of short bulbous columns. The round bandstand stands on it in the middle, the aquarium (275 degrees)
to the right and beyond it in the water the light on the end of the Vegliaia breakwater (276). In front lie the seafront gardens, the Viale Italia and the garden sides of its villas.
On the horizon Gorgona (250, small and steep) and farther left, paler, Capraia (215).
Moved: angles are squeezed. Capraia stands far nearer the middle than it does from here, and Gorgona was shifted a few degrees to the left to clear the bandstand. The port and its
north light lie to the right of the frame and are left out. The bandstand is about half as large again as it should be beside the people, the breakwater and the boats are closer.
Drawn by eye, since the notes hold no plan or picture: the number of columns, the steps and the dome of the bandstand, the line of the terrace and its lamps, the look of the aquarium,
of the breakwater light and of both islands, and the villas with their roofs.
From memory: Corsica behind Capraia, the tower on the Meloria shoal, the ten-oared boats of the Palio Marinaro and the bathing platform.
Made up: the band, the fountain, the red kiosk, the ice-cream cart and the hotel.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_paving
from civic import tricolour
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 18., 1.9
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
mare, largo, orizzonte = -1.15, 96., .402         # the terrace and the gardens lie at zero
cala = lens.recede(12.,mare,largo,orizzonte)      # beyond the terrace the sea falls away, so that the horizon climbs the frame


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Calce','faf6ed','e6dfd1'), ('Travertino','f0e7d6','d8cbb3'), ('Travertino scuro','cbbb9d','a59377'), ('Marmo','f8f4ea','ded5c6'), ('Gradini','e2d6c0','c4b498'), ('Fregio','eadfca','cfc0a4'), ('Cordolo','ede6d8','cfc5b3'), ('Marciapiede','d5cbba','b7ab97'),
        ('Asfalto','77787e','5c5d64'), ('Ghiaia','e4d3b2','c9b28c'), ('Terra','a98f68','8a6f4c'), ('Siepe','4f7a3a','35562a'), ('Muraglione','cdbfa5','a4937a'),
        ('Scoglio','a08d78','72624f'), ('Scoglio bagnato','564c42','37312b'), 
        ('Corteccia','7d6550','534231'), ('Corteccia grigia','8f8272','655a4e'), ('Legno','a0714c','6f4d33'), ('Tavolato','c3a276','97794f'), ('Cotto','ba694b','8f4934'), ('Cotto chiaro','cf9b79','a5774f'),
        ('Intonaco crema','f2dba2','d3b67c'), ('Intonaco rosa','e59f8c','bd7867'), ('Intonaco paglia','efc777','c89c4c'), ('Intonaco avorio','f6eedb','d6caaf'), ('Intonaco pesca','eeb283','c78857'), ('Intonaco perla','e6e1d4','c2baa8')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone,shade,course in (('Bugnato chiaro','eee3cc','ccbc9c',.3), ('Pietra della diga','bcb09e','85796a',.42)):
    city_bond(surface(name,tone,.82,texture=(shade,(2.6,2.8,3.1),.014)),course=course)
for name,tone in (
        ('Smalto','fcf9f1'), ('Stucco','fbf6ea'), ('Rosso','cd3429'), ('Blu','2467ab'), ('Blu notte','22365c'), ('Celeste','74b6da'), ('Verde','2f8a62'), ('Verde scuro','2b5a49'), ('Giallo','f4c13c'), ('Arancio','ec7730'),
        ('Rosa','de688d'), ('Rosa chiaro','f3b6c4'), ('Lavanda','9c8dc6'), ('Turchese','3bb3ae'), ('Lime','a9cf46'), ('Nero','27282d'), ('Pelle','db9f77'), ('Pelle scura','ab7250'), ('Pelle chiara','edbb98'), ('Capelli','3a2a22'), ('Capelli chiari','a8804e'),
        ('Gomma','2b2b30'), ('Porta','6c4732'), ('Persiana','3f7a57'), ('Infisso','f6f0e2'), ('Ombra','453b33'), ('Carena','8d3b30'), ('Vaso','c17b57'), ('Grigio ponte','737e86'), ('Violino','8a4a24')):
    surface(name,tone,.55)
surface('Zinco','a5b1b8',.46,.2,('798790',(2.4,2.4,1.2),.006))
surface('Ghisa','2d3134',.42,.4)
surface('Ghisa verde','2f5a4a',.42,.25)
surface('Inox','c9cfd1',.25,.7)
surface('Ottone','d9a63c',.28,.7)
surface('Cristallo','304654',.2,.3)
surface('Lampada','ffcb80',.32,glow=3.4)
surface('Lampadina','ffe7b2',.32,glow=7.)
surface('Lanterna','fff0c8',.3,glow=14.)
surface('Rossa di via','ff3a2c',.32,glow=6.)
surface('Acqua ferma','74b6c4',.2,.1,('4f97ad',(1.6,1.6,1.),.02))
surface('Zampillo','eef8fa',.35)
coppi = [city_pantiles('Coppi '+name,tone,shade,rib=.24,course=.13) for name,tone,shade in
         (('rossi','c97a50','914e35'), ('vecchi','b4714f','7e4b34'), ('chiari','d3905f','a2623f'))]
city_paving(material('Marciapiede'),.7,.5,radians(4.))

vetri = []
for i,(base,shade,tint,gain) in enumerate((
        ('56758c','33465a','986549',.02), ('647581','353a48','c78747',.05), ('4a6174','2b3142','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.7), ('5a4d45','2c2428','ef8b35',1.3), ('676260','2d2b34','ffd291',2.2), ('5f9fb4','2f6580','6fe0e6',1.5))):
    vetri.append('Vetro %d'%i)
    bs = surface(vetri[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.5,'day':.02,'evening':.62,'dusk':.95,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Pino',('223d2b','2d4c30','3d5e3a','517244','698a4b','8a9f55','a8b468')),
        ('Tamerice',('4a5f4a','5c7355','6f8762','839a70','99ae80','b0c194','c8d2ab')),
        ('Olivo',('55654c','667658','798968','8d9c7a','a2ae8e','b8c2a4','ccd3ba')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78')),
        ('Oleandro',('27432c','35562f','486c37','5f8440','7a9c4c','9ab45c','b6c774'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d8477f','f29ab4','e0584f','f7f2ea','f0b040','8a6fc0')):
    foliage('Fiore %d'%i,tone,(tone,(9.,9.,9.),.02))


def scacchiera(name, chiaro, scuro, lato, giro):
    """The black and white floor, drawn by the shader. Every tile has a tone of its own."""
    g = bd._Graph(surface(name,chiaro,.46))
    place = g.node('NewGeometry').outputs['Position']
    cell = [g.math('FLOOR',g.math('ADD',g.math('DIVIDE',g.node('VectorMath',place,tuple(xyz(*way,0.)),operation='DOT_PRODUCT').outputs['Value'],lato),500.))
            for way in ((cos(giro),sin(giro)),(-sin(giro),cos(giro)))]
    odd = g.math('MODULO',g.math('ADD',g.math('ADD',*cell),.5),2.)
    odd = g.math('GREATER_THAN',odd,1.)
    own = g.node('TexWhiteNoise',g.node('CombineXYZ',*cell).outputs[0]).outputs[0]
    worn = g.node('MapRange',g.noise(.55,4.),.35,.7,0.,1.).outputs[0]
    tone = g.math('ADD',.9,g.math('ADD',g.math('MULTIPLY',own,.12),g.math('MULTIPLY',worn,.06)))
    pale, dark = g.blend(worn,color(chiaro),color('e2d8c6')), g.blend(worn,color(scuro),color('55565c'))
    g.set(g.bs.inputs['Base Color'],g.blend(1.,g.blend(odd,pale,dark),g.node('CombineXYZ',tone,tone,tone).outputs[0],'MULTIPLY'))


scacchiera('Scacchiera','f5efe1','383a41',.78,radians(38.))


def prato(name, low, high, dry):
    """A lawn: fine blades, broad patches and a few dry places."""
    g = bd._Graph(surface(name,high,.92))
    fine, wide, burnt = g.noise(5.2,5.), g.noise(.42,4.), g.noise(.23,3.)
    out = g.blend(g.node('MapRange',fine,.32,.68,0.,1.).outputs[0],color(low),color(high))
    out = g.blend(g.node('MapRange',wide,.4,.66,0.,.4).outputs[0],out,color('a9bf62'))
    g.set(g.bs.inputs['Base Color'],g.blend(g.node('MapRange',burnt,.56,.72,0.,.5).outputs[0],out,color(dry)))


prato('Prato','5f8537','8fb552','c3b478')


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


def traccia(points):
    """A smooth line across the frame as a function: d at an x, for one point or many."""
    fine = spline(points,16)
    xs, ds = [p[0] for p in fine], [p[1] for p in fine]
    assert all(b > a for a,b in zip(xs,xs[1:])), 'the line turns back'
    return lambda x: np.interp(x,xs,ds)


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


def pulisci(loop, least=.04):
    """Drop the short sides that clipping leaves behind."""
    out = list(loop)
    while len(out) > 2:
        n, i = min((hypot(q[0]-p[0],q[1]-p[1]),i) for i,(p,q) in enumerate(zip(out,out[1:]+out[:1])))
        if n > least:
            return out
        del out[i]
    return []


def cerchio(x, d, r, n=40, schiaccia=1.):
    return [(x+r*cos(2*pi*i/n),d+r*schiaccia*sin(2*pi*i/n)) for i in range(n)]


# --- The seafront, from the sea to the houses ----------------------------------------------------

# The wall above the sea, which winds along the terrace.
costa = [(-46.,-43.),(-38.,-36.5),(-31.5,-30.5),(-26.6,-24.4),(-23.6,-17.8),(-21.4,-11.6),(-18.6,-7.6),(-15.4,-7.),(-12.6,-9.4),(-10.6,-11.5),(-9.1,-9.2),(-8.1,-5.),(-7.5,-.8),(-6.4,2.8),(-4.2,5.4),(-1.2,6.5),(1.8,5.8),(4.,3.8),(5.6,2.5),(7.2,3.2),(9.6,4.2),
         (12.6,3.9),(15.2,1.2),(17.2,-2.4),(19.8,-4.9),(23.4,-6.),(28.,-7.6),(35.,-11.),(46.,-17.)]
# Where the terrace meets the gardens.
bordo = traccia([(-46.,-52.),(-36.,-43.5),(-28.5,-35.2),(-23.,-28.2),(-18.,-22.6),(-13.,-19.2),(-8.,-17.4),(-3.,-16.6),(2.5,-16.2),(8.,-15.4),(13.,-14.2),(18.,-13.9),(24.,-15.8),(32.,-20.),(46.,-29.)])
# The middle of the Viale Italia.
viale = [(-46.,-58.5),(-36.,-50.5),(-28.,-43.6),(-21.,-38.2),(-14.,-34.4),(-7.,-32.2),(0.,-31.4),(7.,-31.4),(14.,-32.6),(21.,-35.2),(29.,-39.6),(38.,-45.6),(46.,-52.)]
riva, asse = traccia(costa), traccia(viale)
muro, strada = curva(costa,.34), curva(viale,.5)
palco = -1.,0.                                    # the bandstand
fontana = -.4,-22.6


def al_largo(u, top):
    """The point on the water that the picture shows at u and top."""
    a, b = -40., largo
    for _ in range(40):
        m = .5*(a+b)
        if lens.see(0.,m,cala(m))[1] > top:
            a = m
        else:
            b = m
    return u/lens.scale(a,cala(a)), a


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


def giro(name, profili, mat, x, d, n=72):
    """Turned masonry that is smooth all round and sharp between its mouldings. A profile runs upwards and, over a top, inwards."""
    vs, fs = [], []
    for profilo in profili:
        k = len(vs)
        vs += [xyz(x+r*cos(2*pi*i/n),d+r*sin(2*pi*i/n),z) for z,r in profilo for i in range(n)]
        fs += [(k+n*j+i,k+n*j+(i+1)%n,k+n*j+n+(i+1)%n,k+n*j+n+i) for j in range(len(profilo)-1) for i in range(n)]
    return mesh(name,vs,fs,mat,True)


def spigoli(rows):
    """Every straight piece of a profile on its own, so that the edges between them stay sharp."""
    return [list(pair) for pair in zip(rows,rows[1:])]


def rettangolo(w, l, x=0., d=0.):
    """An outline of width w. Its front stands at depth d and it is l deep."""
    return [(x-w*.5,d),(x+w*.5,d),(x+w*.5,d+l),(x-w*.5,d+l)]


def modanatura(f, loop, profilo, mat):
    """Sweep a moulding of (out, height) steps round a convex outline."""
    rows = [[(*p,z) for p in anello(loop,o)] for o,z in profilo]
    n = len(loop)
    f.shape([p for row in rows for p in row],[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(rows)-1) for i in range(n)],mat)


def parete(f, a, b, z=0.):
    """A frame on a side of an outline, and its length."""
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])


def vaso(f, r, rng, fiore=None):
    """A clay pot with a shrub, in bloom where a flower is given."""
    f.tube((0.,0.,0.),(0.,0.,1.7*r),.8*r,'Vaso',r,n=10)
    f.tube((0.,0.,1.6*r),(0.,0.,1.85*r),1.12*r,'Vaso',n=10)
    g = f.child(name='Terrace flowers • vasi')
    g.spray(0.,0.,2.9*r,1.45*r,1.45*r,1.35*r,'Oleandro %d'%rng.randint(2,4),rng,n=7)
    if fiore:
        for i in range(9):
            a, t = 2.39996*i, .15+1.2*i/9
            g.lump(1.35*r*cos(t)*cos(a),1.35*r*cos(t)*sin(a),2.95*r+1.3*r*sin(t),.36*r,.36*r,.32*r,fiore,n=7,bands=3)


def cornicione(f, loop, z, mat, h=.2, out=.16):
    """A heavy cornice whose top is at z."""
    modanatura(f,loop,[(0.,z-h),(.25*out,z-.86*h),(.3*out,z-.55*h),(.8*out,z-.4*h),(out,z-.12*h),(out,z),(-.12,z+.015)],mat)


def ridotto(f, k):
    """The same frame with other axes, for a model drawn at another scale."""
    f.x, f.d, f.z = f.x*k, f.d*k, f.z*k
    return f


def nastro(f, line, r0, r1, z, mat, gap=0, keep=None):
    """A strip between two offsets to the right of a sampled line. gap leaves out every other piece."""
    for i,(a,b) in enumerate(zip(line,line[1:])):
        if gap and i%2 or keep and not keep(.5*(a[0]+b[0]),.5*(a[1]+b[1])):
            continue
        f.face([(*accanto(a,r1),z),(*accanto(b,r1),z),(*accanto(b,r0),z),(*accanto(a,r0),z)],mat)


def orlo(f, line, r, z0, z1, mat, keep=None):
    """The upright edge of a strip, seen from the right-hand side."""
    for a,b in zip(line,line[1:]):
        if keep and not keep(.5*(a[0]+b[0]),.5*(a[1]+b[1])):
            continue
        p, q = accanto(a,r), accanto(b,r)
        f.face([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],mat)


def cordone(f, line, w, z0, z1, mat, top=None):
    """A wall of even thickness along a line in the plan of a frame."""
    rows, n = [], len(line)
    for i,p in enumerate(line):
        a, b = line[max(0,i-1)], line[min(n-1,i+1)]
        m = hypot(b[0]-a[0],b[1]-a[1]) or 1.
        u, v = (b[1]-a[1])/m*.5*w, (a[0]-b[0])/m*.5*w
        rows.append(((p[0]+u,p[1]+v),(p[0]-u,p[1]-v)))
    for (r,l),(s,m) in zip(rows,rows[1:]):
        f.face([(*r,z0),(*s,z0),(*s,z1),(*r,z1)],mat)
        f.face([(*m,z0),(*l,z0),(*l,z1),(*m,z1)],mat)
        f.face([(*r,z1),(*s,z1),(*m,z1),(*l,z1)],top or mat)
    for (r,l),way in ((rows[0],1),(rows[-1],-1)):
        f.face([(*l,z0),(*r,z0),(*r,z1),(*l,z1)][::way],mat)


# --- Ground ----------------------------------------------------------------------------------

lontano_x, vicino_d = 34., -72.
via = traccia([(33.,-.1),(37.,0.),(46.,.5),(58.,1.5),(73.,2.7)])                             # the side street: x at a distance in front


def via_x(d):
    return float(via(-d))


def tratto(line, r, x0=-lontano_x, x1=lontano_x):
    """The line r metres to the right of another one, cut off exactly at two values of x."""
    points = [accanto(p,r) for p in line]
    xs, ds = [p[0] for p in points], [p[1] for p in points]
    return [(x0,float(np.interp(x0,xs,ds)))]+[p for p in points if x0 < p[0] < x1]+[(x1,float(np.interp(x1,xs,ds)))]


def piano(name, loop, mat, z=0.):
    """One piece of level ground inside an outline."""
    if sum(a*q-p*b for (a,b),(p,q) in zip(loop,loop[1:]+loop[:1])) < 0.:
        loop = loop[::-1]
    return mesh(name,[xyz(x,d,z) for x,d in loop],[tuple(range(len(loop)))],mat)


def terra():
    """Everything underfoot, side by side in one plane: the chequered terrace, the lawns, the avenue and the plots of the villas."""
    piano('Shore',tratto(muro[::3],.12)+[(lontano_x,vicino_d),(-lontano_x,vicino_d)],'Terra',-.07)
    dentro_ = [(x,float(bordo(x))) for x in np.linspace(-lontano_x,lontano_x,90).tolist()]
    piano('Open forum',tratto(muro,.3)+dentro_[::-1],'Scacchiera')
    piano('Field',dentro_+tratto(strada,-4.)[::-1],'Prato')
    piano('Road bed',tratto(strada,-2.1)+tratto(strada,2.1)[::-1],'Asfalto')
    piano('Open forum',tratto(strada,-4.)+tratto(strada,-2.1)[::-1],'Marciapiede')
    l, r = via_x(-34.)-2.1, via_x(-34.)+2.1
    for a,b in ((-lontano_x,l),(r,lontano_x)):
        piano('Open forum',tratto(strada,2.1,a,b)+tratto(strada,3.7,a,b)[::-1],'Marciapiede')
    h = Frame('Viale Italia • cordoli')
    def cordolo(points):
        cordone(h,points,.14,-.03,.05,'Cordolo')
    def lungo(w, r, stop=vicino_d):
        """A line beside the side street, from the edge of the avenue towards the viewer."""
        top = tratto(strada,r,via_x(-34.)+w-.01,via_x(-34.)+w)[-1][1]
        return [(via_x(d)+w,d) for d in np.linspace(top,stop,40).tolist()]
    for u,v,name,mat in ((-1.25,1.25,'Road bed','Asfalto'),(-2.1,-1.25,'Open forum','Marciapiede'),(1.25,2.1,'Open forum','Marciapiede')):
        piano(name,lungo(u,2.1)+lungo(v,2.1)[::-1],mat)
    piano('Field',tratto(strada,3.7,-lontano_x,l)+lungo(-2.1,3.7)+[(-lontano_x,vicino_d)],'Prato')
    piano('Field',tratto(strada,3.7,r,lontano_x)[::-1]+lungo(2.1,3.7)+[(lontano_x,vicino_d)],'Prato')
    for r_ in (-4.,-2.1):
        cordolo(tratto(strada,r_))
    for r_,w in ((2.1,.92),(3.7,0.)):
        cordolo(tratto(strada,r_,-lontano_x,l+w))
        cordolo(tratto(strada,r_,r-w,lontano_x))
    for w in (-1.25,1.25):
        cordolo(lungo(w,2.24,-66.))
    # Lines on the road, and the crossing between the side street and the gardens.
    m = Frame('Viale Italia • segnaletica')
    nastro(m,strada,-.05,.05,.008,'Smalto',gap=1,keep=lambda x,d: abs(x+.1) > 2.2 and abs(x) < 30.)
    for i in range(7):
        m.box(-.15,float(asse(-.15))-1.74+.58*i,.005,1.9,.3,.008,'Smalto')


# --- The sea ---------------------------------------------------------------------------------

def spazia(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


def lontananza(X, D, points):
    """Distance of every point of a grid from a set of points."""
    best = np.full(X.shape,1e9)
    for x,d in points:
        np.minimum(best,(X-x)**2+(D-d)**2,out=best)
    return np.sqrt(best)


def semina_scogli(rng):
    """The reef at the foot of the wall: (x, d, rx, rd, height over the sea)."""
    out = []
    for p in curva(costa,1.05):
        if not -27. < p[0] < 30.:
            continue
        for _ in range(rng.choice((1,2,2,3))):
            r = rng.uniform(.3,.85)*(1.25 if rng.random() < .25 else 1.)
            off = rng.uniform(.3,1.5)+(rng.uniform(1.,3.) if rng.random() < .4 else 0.)
            x, d = accanto(p,-off-.5*r)
            x += rng.uniform(-.4,.4)
            if d-float(riva(x)) > .3*r:
                out.append((x,d,r*rng.uniform(.9,1.4),r*rng.uniform(.7,1.),r*rng.uniform(.35,.8)))
    return out


scogli = semina_scogli(Random(7))


def materia_del_mare():
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .024
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0c446f')
    ramp.color_ramp.elements[1].color = color('1f719e')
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
    for label,tone in (('Basso','4fb0ae'),('Corrente','7ab4d0')):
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
    link(product(path.outputs[0],grain((3.9,3.9,1.),.5,.68)),bs.inputs['Emission Strength'])
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.5,'dusk':.16}.get(phase,0.)),frame)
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
    link(torn(grain((2.6,2.6,1.),.22,.62),1.45,1.1,.4),lace.inputs[0])
    link(torn(grain((7.5,7.5,1.),.25,.5),1.6,.85,.4),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def in_rotta(u, top, turn, lungo, scia):
    """A boat at a place in the picture: (x, d, heading, length, share of the wake). lungo is its length in the frame."""
    x, d = al_largo(u,top)
    return x, d, turn, lungo/lens.scale(d,cala(d)), scia


rotta = {'traghetto': in_rotta(-6.75,.4425,184.,4.,.9), 'portacontainer': in_rotta(15.4,.4195,171.,5.6,.5), 'pilotina': in_rotta(6.3,.449,200.,1.15,.9),
         'palio 1': (-9.9,6.4,112.,3.1,.45), 'palio 2': (-13.4,3.6,108.,3.1,.45),
         'vela 0': in_rotta(-14.2,.472,24.,1.9,.3), 'vela 1': in_rotta(-19.6,.466,160.,1.75,.3), 'vela 2': in_rotta(-11.3,.4335,20.,1.05,.2), 'vela 3': in_rotta(3.6,.431,200.,.95,.2),
         'vela 4': in_rotta(-16.4,.431,18.,1.,.2), 'vela 5': in_rotta(-21.6,.443,170.,1.2,.2), 'vela 6': in_rotta(18.8,.475,160.,1.8,.3), 'vela 7': in_rotta(-13.4,.4165,15.,.6,.1),
         'vela 8': in_rotta(5.6,.415,165.,.5,.1), 'vela 9': in_rotta(21.4,.446,20.,1.2,.2)}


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
    """The Ligurian Sea round the terrace: low surf on the rocks, smooth and ruffled lanes, and the path of the sun."""
    materia_del_mare()
    rows = spazia((-46.,14.,.26),(14.,40.,.4),(40.,largo+3.,.9))
    n = 196
    D = np.broadcast_to(rows,(n,rows.size))
    X = lens.x+np.linspace(-1.,1.,n)[:,None]*np.array([lens.reach(d)+2. for d in rows])
    near = lontananza(X,D,[p[:2] for p in curva(costa,.4)])
    off = np.where(D > riva(np.clip(X,-46.,46.)),near,-near)
    reef = np.full(X.shape,9.)
    for x,d,rx,rd,_ in scogli:
        np.minimum(reef,(np.hypot((X-x)/rx,(D-d)/rd)-1.)*.5*(rx+rd),out=reef)
    calm = np.interp(D,(-20.,30.,60.),(1.,.6,.2))
    Z = calm*(.016*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.01*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    foam, lap = np.zeros(X.shape), bd._fractal(1.1*X,1.1*D,44,4)
    for reach_,h,share,phase in ((1.5,.05,.8,.4),(3.1,.06,.6,2.1),(5.2,.045,.34,4.4)):
        q = off-reach_*(1.+.24*bd._fractal(.16*X+phase,.16*D,60+round(10*phase),3))
        whole = np.clip(.42+1.5*bd._fractal(.21*X,.21*D+phase,71+round(phase),3),0.,1.)
        Z += h*np.where(q < 0.,np.exp(-(q/.2)**2),np.exp(-(q/.5)**2))*(off > 0.)
        foam = np.maximum(foam,share*whole*np.exp(-(q/.15)**2))
    foam = np.maximum(foam,np.exp(-((off-.1+.3*lap)/.26)**2))
    foam = np.maximum(foam,1.05*np.exp(-(np.maximum(0.,reef-.02+.3*lap)/.24)**2))
    foam = np.maximum(foam,scie(X,D))
    lanes = bd._fractal(.1*X+.02*D,.3*D-.1*X,49,4)
    caps = ease((bd._fractal(1.2*X+.5*D,2.4*D,47,3)-.6)/.16)*ease((lanes-.02)/.12)*ease((off-5.)/5.)
    foam = np.maximum(foam,.4*caps*np.clip((58.-D)/46.,0.,1.))
    away = np.clip((D-6.)/50.,0.,1.)
    shown = X*np.array([lens.scale(d,cala(d)) for d in rows])
    fields = dict(
        Schiuma=np.clip(foam,0.,1.4),
        Basso=np.clip(.9*np.exp(-np.maximum(0.,np.minimum(off,reef+.4))/2.4),0.,1.),
        Corrente=np.clip(.04+.7*ease(.5+2.6*lanes)*(.45+.55*away)+.1*away+.34*np.clip((D-34.)/62.,0.,1.)**1.6,0.,.82),
        **{label: np.exp(-((shown-at)/(.62+.016*np.maximum(0.,largo-D)))**2)*np.interp(D,(-40.,-16.,4.,30.),(0.,.15,.6,1.)) for label,at in (('Sole',sunset),('Alba',sunrise))})
    level = np.array([cala(d) for d in rows])
    m = rows.size
    i, j = np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij')
    a = (i*m+j).ravel()
    quads = np.stack((a,a+m,a+m+1,a+1),1)
    quads = quads[off.ravel()[quads].max(1) > -.9]                                               # nothing below the terrace
    ob = mesh('Mar Ligure',[xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(level+Z).ravel()),1).tolist()],quads.tolist(),'Fjord',True)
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
    (a,p), (b,q), (c,r), (e,s) = [lens.at(u,top,d) for u,top in ((-40.,orizzonte+.0008),(40.,orizzonte+.0008),(40.,.62),(-40.,.62))]
    f.face([(e,d,s),(c,d,r),(b,d,q),(a,d,p)],'Mare aperto')


def scogliera(rng):
    """The rocks, broken and weathered, dark and wet at the waterline."""
    f = Frame('Scogli')
    n = 11
    for x,d,rx,rd,h in scogli:
        z = cala(d)
        out = [rng.uniform(.76,1.18) for _ in range(n)]
        su, dx, dd = [rng.uniform(.62,1.2) for _ in range(n)], rng.uniform(-.2,.2)*rx, rng.uniform(-.2,.2)*rd
        ring = [[(x+t*dx+rx*k*q*cos(2*pi*(i+a)/n),d+t*dd+rd*k*q*sin(2*pi*(i+a)/n),z+(t*h*su[i] if t > 0. else t)) for i,q in enumerate(out)]
                for k,t,a in ((1.12,-.35,0.),(1.02,.1,.06),(.88,.5,.3),(.5,.92,.12))]
        for low,up,mat in zip(ring,ring[1:],('Scoglio bagnato','Scoglio bagnato','Scoglio')):
            for i in range(n):
                f.face([low[i],low[(i+1)%n],up[(i+1)%n]],mat)
                f.face([low[i],up[(i+1)%n],up[i]],mat)
        cima = x+1.1*dx,d+1.1*dd,z+h*1.02
        for i in range(n):
            f.face([ring[-1][i],ring[-1][(i+1)%n],cima],'Scoglio')


# --- The terrace above the sea ---------------------------------------------------------------

acquario = 7.6,-1.2,-5.                             # middle of the aquarium, its depth and its turn


def dietro_l_acquario(x):
    return 4.6 < x < 11.4


def balaustrata():
    """The sea wall and the white balustrade of short bulbous columns that winds along the water."""
    f = Frame('Muro della terrazza')
    for a,b in zip(muro[::2],muro[2::2]):
        f.face([(*b[:2],-2.7),(*a[:2],-2.7),(*a[:2],0.),(*b[:2],0.)],'Muraglione')
    nastro(f,muro,-.08,.31,.006,'Travertino')
    orlo(f,[(x,d,h+pi) for x,d,h in muro[::-1]],.08,-.12,.006,'Travertino')
    f = Frame('Balaustra della terrazza')
    line = [p for p in curva(costa,.262) if abs(p[0]) < 32.]
    runs, now = [], []
    for p in line:
        if dietro_l_acquario(p[0]):
            runs, now = runs+[now], []
        else:
            now.append(p)
    for run in runs+[now]:
        if len(run) < 3:
            continue
        way = [accanto(p,.17) for p in run]
        cordone(f,way,.21,-.01,.085,'Stucco')
        cordone(f,way,.13,.47,.5,'Stucco')
        cordone(f,way,.22,.5,.575,'Stucco')
        for i,(p,(x,d)) in enumerate(zip(run,way)):
            if i%9 == 0 or i == len(run)-1:
                g = f.child(x,d,0.,degrees(p[2]))
                g.box(0.,0.,.31,.25,.27,.62,'Stucco')
                g.box(0.,0.,.65,.31,.33,.07,'Stucco')
            else:
                tornio(f,[(.08,.062),(.115,.036),(.19,.074),(.26,.07),(.37,.034),(.44,.034),(.475,.062)],'Stucco',6,p[2],False,x,d)


def candelabro(f, h, globi=3, acceso=True, watt=46.):
    """A cast-iron lamp post with globes, two on arms and one above them."""
    tornio(f,[(0.,.085*h),(.05*h,.085*h),(.07*h,.05*h),(.16*h,.045*h),(.19*h,.028*h),(.42*h,.02*h),(.44*h,.03*h),(.46*h,.019*h),(.86*h,.014*h)],'Ghisa verde',8)
    globo = .062*h
    if globi == 3:
        for s in (-1,1):
            f.line([(0.,0.,.7*h),(s*.07*h,0.,.69*h),(s*.13*h,0.,.72*h),(s*.15*h,0.,.77*h)],.0095*h,'Ghisa verde',n=5)
            f.tube((s*.15*h,0.,.765*h),(s*.15*h,0.,.79*h),.018*h,'Ghisa verde',.036*h,n=7)
            f.lump(s*.15*h,0.,.84*h,globo,globo,globo,'Lampada',n=10,bands=6)
    f.tube((0.,0.,.85*h),(0.,0.,.88*h),.018*h,'Ghisa verde',.036*h,n=7)
    f.lump(0.,0.,.93*h,1.06*globo,1.06*globo,1.06*globo,'Lampada',n=10,bands=6)
    if acceso:
        luce(f,'Lampioni della terrazza',(0.,0.,1.06*h),watt,.24,'ffc277')


def lampioni_del_mare():
    f = Frame('Lampioni della terrazza')
    line, last = curva(costa,.1), -99.
    for i,p in enumerate(line):
        if abs(p[0]) > 27. or i-last < 62 or dietro_l_acquario(p[0]):
            continue
        x, d = accanto(p,1.02)
        if hypot(x-palco[0],d-palco[1]) < 4.7:
            x, d = accanto(p,.62)
        candelabro(f.child(x,d,0.,degrees(p[2])),2.75,3,abs(x) < 24.)
        last = i


def musicante(f, rng, h, strumento):
    """A player of the band in dark dress, with something to play."""
    sedia = strumento != 'contrabbasso'
    z = .2*h if sedia else .42*h
    panno = 'Blu notte'
    for s in (-1,1):
        if sedia:
            f.tube((s*.06*h,.02*h,z+.05*h),(s*.07*h,-.24*h,z+.04*h),.05*h,panno,n=5)
            f.tube((s*.07*h,-.24*h,z+.04*h),(s*.07*h,-.25*h,0.),.042*h,panno,n=5)
        else:
            f.tube((s*.05*h,0.,0.),(s*.045*h,0.,.46*h),.045*h,panno,.055*h,n=5)
    if sedia:
        f.box(0.,.02*h,z-.01*h,.22*h,.24*h,.03*h,'Legno')
    f.tube((0.,0.,z),(0.,0.,z+.38*h),.1*h,panno,.12*h,n=7)
    f.lump(0.,0.,z+.49*h,.066*h,.07*h,.085*h,rng.choice(('Pelle','Pelle chiara','Pelle scura')),n=7,bands=3)
    f.tube((0.,.012*h,z+.51*h),(0.,.012*h,z+.59*h),.076*h,rng.choice(('Capelli','Capelli chiari','Zinco')),.045*h,n=7)
    for s in (-1,1):
        f.tube((s*.12*h,0.,z+.35*h),(s*.05*h,-.16*h,z+.3*h),.032*h,panno,n=4)
    if strumento == 'tromba':
        f.tube((0.,-.08*h,z+.45*h),(0.,-.34*h,z+.44*h),.012*h,'Ottone',.018*h,n=6)
        f.tube((0.,-.34*h,z+.44*h),(0.,-.42*h,z+.44*h),.018*h,'Ottone',.07*h,n=8)
    elif strumento == 'tuba':
        f.line([(.1*h,-.1*h,z+.4*h),(.16*h,-.14*h,z+.1*h),(-.02*h,-.17*h,z+.04*h),(-.1*h,-.14*h,z+.16*h),(-.1*h,-.1*h,z+.5*h)],.035*h,'Ottone',n=6)
        f.tube((-.1*h,-.1*h,z+.5*h),(-.12*h,-.12*h,z+.68*h),.045*h,'Ottone',.15*h,n=10)
    elif strumento == 'violino':
        f.lump(-.11*h,-.1*h,z+.4*h,.1*h,.045*h,.03*h,'Violino',n=7,bands=3)
        f.beam((-.17*h,-.13*h,z+.42*h),(-.32*h,-.2*h,z+.43*h),.022*h,.02*h,'Nero')
        f.tube((.12*h,-.24*h,z+.52*h),(-.2*h,-.12*h,z+.44*h),.007*h,'Legno',n=3)
    elif strumento == 'contrabbasso':
        f.lump(-.02*h,-.2*h,.3*h,.17*h,.07*h,.2*h,'Violino',n=8,bands=4)
        f.lump(-.02*h,-.2*h,.55*h,.13*h,.065*h,.15*h,'Violino',n=8,bands=4)
        f.tube((-.02*h,-.22*h,.6*h),(.02*h,-.16*h,1.2*h),.02*h,'Nero',n=4)


def gazebo(rng):
    """The round white bandstand: steps, slim columns in a ring, a plain entablature and a low dome."""
    x, d = palco
    alza, n = .165, 96
    raggi = 4.32,4.03,3.74,3.45,3.16
    profili = []
    for i,r in enumerate(raggi):
        profili += [[(alza*i-.02,r),(alza*(i+1)-.03,r)],[(alza*(i+1)-.03,r),(alza*(i+1)-.03,r+.035)],[(alza*(i+1)-.03,r+.035),(alza*(i+1),r+.035)],
                    [(alza*(i+1),r+.035),(alza*(i+1),raggi[i+1] if i < 4 else .02)]]
    giro('Gazebo • gradini',profili,'Gradini',x,d,n)
    z = 5*alza
    giro('Gazebo • pavimento',[[(z+.004,2.42),(z+.004,.02)]],'Marmo',x,d,n)
    # Twelve columns on low plinths.
    f = Frame('Gazebo • colonne',x,d,z)
    anello_, alto = 2.72, 4.05
    for i in range(12):
        a = 2*pi*(i+.5)/12
        g = f.child(anello_*cos(a),anello_*sin(a),0.,degrees(a)+90.)
        g.box(0.,0.,.05,.4,.4,.1,'Stucco')
        tornio(g,[(.1,.185),(.15,.185),(.17,.155),(.2,.17),(.23,.142),(.26,.136),(1.6,.134),(alto-.3,.113),(alto-.28,.128),(alto-.25,.128),(alto-.24,.114),(alto-.17,.116),(alto-.1,.18)],'Stucco',14)
        g.box(0.,0.,alto-.05,.4,.4,.1,'Stucco')
    # Architrave, frieze and cornice.
    b, e = z+alto, anello_
    trave = spigoli([(b,e-.17),(b,e+.17),(b+.1,e+.17),(b+.1,e+.2),(b+.21,e+.2),(b+.21,e+.24),(b+.25,e+.24),(b+.25,e+.17)])
    giro('Gazebo • fregio',[[(b+.25,e+.17),(b+.52,e+.17)]],'Fregio',x,d,n)
    trave += [[(b+.52,e+.17),(b+.56,e+.23),(b+.58,e+.23)],[(b+.58,e+.23),(b+.58,e+.5)],[(b+.58,e+.5),(b+.68,e+.5)],[(b+.68,e+.5),(b+.71,e+.53),(b+.76,e+.6),(b+.78,e+.6)],[(b+.78,e+.6),(b+.8,e+.02)]]
    trave += spigoli([(b+.8,e+.02),(b+1.02,e+.02),(b+1.02,e+.07),(b+1.08,e+.07),(b+1.1,e-.12)])
    c = b+1.1
    trave += [[(c,e-.12),(c+.12,e-.12)]]
    giro('Gazebo • trabeazione',trave,'Stucco',x,d,n)
    r, h = e-.14, 1.34
    s = (r*r+h*h)/(2*h)                                                                # the dome is a cap of a ball
    calotta = [(c+.1+sqrt(max(0.,s*s-(r*cos(t))**2))-s+h,r*cos(t)) for t in (pi*.5*i/14 for i in range(14))]
    giro('Gazebo • cupola',[calotta+[(c+.1+h,.03)]],'Calce',x,d,n)
    # Dentils below the cornice, ribs on the dome, the finial, and a coffered ceiling that glows at night.
    g = Frame('Gazebo • dentelli',x,d)
    for i in range(64):
        a = 2*pi*i/64
        g.child((e+.3)*cos(a),(e+.3)*sin(a),b+.545,degrees(a)+90.).box(0.,0.,0.,.12,.16,.075,'Stucco')
    for i in range(12):
        a = 2*pi*(i+.5)/12
        line = [((q+.004)*cos(a),(q+.004)*sin(a),y+.012) for y,q in calotta]
        g.line(line,.028,'Stucco',n=5)
    t = c+.1+h
    tornio(g,[(t-.03,.34),(t+.06,.34),(t+.09,.2),(t+.26,.17),(t+.3,.24),(t+.36,.24),(t+.4,.1),(t+.5,.16),(t+.62,.19),(t+.74,.15),(t+.82,.06),(t+1.15,.015)],'Stucco',16)
    k = Frame('Gazebo • soffitto',x,d,b+.02)
    k.face([(2.56*cos(2*pi*i/48),2.56*sin(2*pi*i/48),.02) for i in range(48)][::-1],'Calce')
    for i in range(12):
        a = 2*pi*i/12
        k.lump(1.9*cos(a),1.9*sin(a),-.02,.07,.07,.05,'Lampadina',n=8,bands=3)
    # The band.
    m = Frame('Banda del gazebo',x,d,z+.004)
    posti = [(-1.35,-.55,'violino'),(-.75,.1,'violino'),(-1.6,.45,'violino'),(-.55,1.05,'tromba'),(.2,.75,'tromba'),(.85,1.15,'tuba'),(1.35,.35,'contrabbasso'),(1.45,-.55,'violino'),(.75,-.2,'tromba')]
    for u,v,strumento in posti:
        musicante(m.child(u,v,0.,degrees(atan2(v+1.55,u))-90.),rng,.86,strumento)
        w = atan2(-1.55-v,-u)
        q = m.child(u+.36*cos(w),v+.36*sin(w),0.,degrees(w)+90.)
        if strumento != 'contrabbasso':
            q.tube((0.,0.,0.),(0.,0.,.4),.009,'Nero',n=3)
            q.face([(-.09,.02,.38),(.09,.02,.38),(.09,-.03,.5),(-.09,-.03,.5)],'Smalto')
    p = m.child(0.,-1.55,0.)
    p.box(0.,0.,.06,.5,.42,.12,'Legno')
    direttore = p.child(0.,0.,.12,180.)
    for s in (-1,1):
        direttore.tube((s*.05,0.,0.),(s*.045,0.,.42),.042,'Nero',.05,n=5)
        direttore.tube((s*.1,0.,.68),(s*.26,-.1,.74),.03,'Nero',n=4)
        direttore.tube((s*.26,-.1,.74),(s*.3,-.2,.9),.026,'Nero',.02,n=4)
    direttore.tube((0.,0.,.38),(0.,0.,.72),.09,'Nero',.11,n=7)
    direttore.lump(0.,0.,.82,.06,.065,.078,'Pelle',n=7,bands=3)
    direttore.tube((0.,.01,.84),(0.,.01,.91),.07,'Zinco',.045,n=7)
    luce(f,'Gazebo • luce',(0.,-.2,alto-.35),190.,.5,'ffc983',dusk=.8)
    for a in (-150.,-90.,-30.):
        u, v = 3.55*cos(radians(a)), 3.55*sin(radians(a))
        luce(f,'Gazebo • facciata',(1.75*u,1.75*v,-.5),60.,.3,'ffd49a',(.6*u,.6*v,3.4),dusk=.7)


# --- Boats and what stands in the water ------------------------------------------------------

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


def scafo_alto(f, l, b, strakes, deck, slancio=.09):
    """The hull of a ship along x. strakes are (height, share of the breadth, paint of the plating above it)."""
    last = None
    for u,k,rise in ((-.5,.8,0.),(-.45,.94,0.),(-.25,1.,0.),(.12,1.,0.),(.27,.86,.012),(.375,.56,.03),(.45,.25,.05),(.497,.02,.066)):
        top = strakes[-1][0]
        rails = [((u+slancio*max(0.,u-.1)*z/top)*l,b*.5*l*k*w,(z+(rise if j == len(strakes)-1 else rise*.5 if j == len(strakes)-2 else 0.))*l) for j,(z,w,_) in enumerate(strakes)]
        flanks = [[(x,-y,z) for x,y,z in rails],rails]
        if last:
            for m,side in enumerate(flanks):
                for j,(_,_,tone) in enumerate(strakes[:-1]):
                    quad = [last[m][j],side[j],side[j+1],last[m][j+1]]
                    f.face(quad[::-1] if m else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][::-1],strakes[0][2])
        last = flanks


def finestrini(f, l, w, x, z, n, h, scelta=(3,4,5,2)):
    """Rows of windows on both sides of a deckhouse of length l and width w, centred on x."""
    for s in (-1,1):
        g = f.child(x,s*w*.5,0.,90.+90.*s)
        for i in range(n):
            pannello(g,((i+.5)/n-.5)*l,-.006,z,l/n*.66,h,vetri[scelta[(i*3+int(z*50))%len(scelta)]])


def traghetto(f, l):
    """A white ferry for the islands, with a blue band along her side."""
    b = .165*l
    scafo_alto(f,l,.165,[(-.05,.7,'Carena'),(.004,.92,'Smalto'),(.03,.98,'Blu'),(.046,1.,'Smalto'),(.078,1.,'')],'Grigio ponte')
    f.box(-.09*l,0.,.113*l,.74*l,.99*b,.07*l,'Smalto')
    finestrini(f,.68*l,.99*b,-.09*l,.099*l,17,.014*l)
    finestrini(f,.68*l,.99*b,-.09*l,.128*l,17,.014*l,(5,3,4,5,2))
    f.box(-.09*l,0.,.151*l,.77*l,1.07*b,.006*l,'Smalto')
    f.box(-.05*l,0.,.171*l,.56*l,.86*b,.034*l,'Smalto')
    finestrini(f,.5*l,.86*b,-.05*l,.172*l,11,.015*l,(4,5,3,1))
    f.box(-.05*l,0.,.191*l,.6*l,.98*b,.006*l,'Smalto')
    f.box(.17*l,0.,.208*l,.1*l,1.12*b,.028*l,'Smalto')
    f.box(.172*l,0.,.211*l,.103*l,1.13*b,.012*l,'Cristallo')
    f.box(.165*l,0.,.225*l,.12*l,1.16*b,.006*l,'Smalto')
    f.prism([(-.27*l,.19*l),(-.17*l,.19*l),(-.185*l,.275*l),(-.255*l,.275*l)],-.18*b,.36*b,'Blu')
    f.box(-.22*l,0.,.243*l,.083*l,.375*b,.014*l,'Smalto')
    f.box(-.22*l,0.,.279*l,.064*l,.28*b,.01*l,'Nero')
    f.tube((.12*l,0.,.225*l),(.11*l,0.,.31*l),.006*l,'Smalto',.003*l,n=5)
    f.box(.115*l,0.,.275*l,.01*l,.3*b,.004*l,'Smalto')
    for i in range(4):
        for s in (-1,1):
            f.lump((-.31+.1*i)*l,s*.56*b,.166*l,.032*l,.013*l,.012*l,'Arancio',n=7)
    for x,y,z in ((.11,0.,.314),(.49,0.,.15),(-.47,0.,.09),(-.36,-.54,.156),(-.2,-.54,.156),(-.04,-.54,.156),(.12,-.54,.156)):
        f.lump(x*l,y*b,z*l,.006*l,.006*l,.006*l,'Lampadina',n=5,bands=2)


def portacontainer(f, l, rng):
    """A container ship under way, without any company's mark."""
    b = .145*l
    scafo_alto(f,l,.145,[(-.05,.75,'Carena'),(.008,.96,'Verde scuro'),(.05,1.,'Verde scuro'),(.058,1.,'')],'Grigio ponte')
    tinte = 'Rosso','Blu','Arancio','Celeste','Verde','Smalto','Giallo','Blu notte','Cotto','Zinco'
    for i in range(11):
        x = (.36-.062*i)*l
        if .1 < (x/l+.32) < -.02:
            continue
        for j in range(4):
            for k in range(min(4,2+(i > 0)+(1 < i < 9))-(rng.random() < .3)):
                f.box(x,((j+.5)/4-.5)*.96*b,(.058+.022*k+.0112)*l,.056*l,.225*b,.0205*l,rng.choice(tinte))
    f.box(-.385*l,0.,.108*l,.07*l,.94*b,.1*l,'Smalto')
    for k in range(4):
        f.box(-.385*l,0.,(.077+.022*k)*l,.0715*l,.955*b,.009*l,vetri[(3,5,4,0)[k]])
    f.box(-.38*l,0.,.162*l,.08*l,1.05*b,.006*l,'Smalto')
    f.box(-.445*l,0.,.1*l,.035*l,.34*b,.115*l,'Arancio')
    f.tube((-.37*l,0.,.16*l),(-.37*l,0.,.21*l),.005*l,'Smalto',n=4)
    for x,z in ((-.37,.214),(.49,.12),(-.49,.066)):
        f.lump(x*l,0.,z*l,.006*l,.006*l,.006*l,'Lampadina',n=5,bands=2)


def pilotina(f, l):
    """The pilots' cutter."""
    scafo(f,l,.3*l,'Blu notte','Arancio',1.1,True,'Grigio ponte')
    f.box(.02*l,0.,.2*l,.32*l,.2*l,.13*l,'Arancio')
    f.box(.03*l,0.,.225*l,.325*l,.206*l,.05*l,'Cristallo')
    f.box(.02*l,0.,.275*l,.34*l,.22*l,.018*l,'Smalto')
    f.tube((-.02*l,0.,.28*l),(-.04*l,0.,.46*l),.01*l,'Smalto',n=4)
    f.lump(-.04*l,0.,.47*l,.018*l,.018*l,.018*l,'Lampadina',n=5,bands=2)


def barca_a_vela(f, l, band, vento=1.):
    """A sailing yacht under main and jib."""
    scafo(f,l,.29*l,'Smalto',band,.85,True)
    f.box(-.04*l,0.,.13*l,.38*l,.18*l,.075*l,'Smalto')
    f.box(-.02*l,0.,.14*l,.27*l,.186*l,.03*l,'Cristallo')
    f.tube((.06*l,0.,.1*l),(.06*l,0.,1.3*l),.014*l,'Smalto',.009*l,n=4)
    f.tube((.06*l,0.,.24*l),(-.4*l,.05*l*vento,.26*l),.012*l,'Inox',n=4)
    for x,z in ((.06,1.32),(-.47,.19)):
        f.lump(x*l,0.,z*l,.017*l,.017*l,.017*l,'Lampadina',n=6,bands=3)
    for start,end,foot,head,mat in ((.05,-.4,.28,1.26,'Smalto'),(.48,.09,.18,1.14,'Smalto')):
        rows = [[((start+(end-start)*u)*(1.-t)*l+.06*l*t,vento*l*(.12*sin(pi*u)*(1.-.5*t)+.05*u*(1.-t)),(foot+(head-foot)*t)*l)
                 for u in (0.,.25,.5,.75,1.)] for t in (0.,.12,.3,.5,.7,.88,1.)]
        for j,(low,up) in enumerate(zip(rows,rows[1:])):
            for i in range(4):
                f.face([low[i],low[i+1],up[i+1],up[i]],band if j == 1 else mat)


def gozzo_da_palio(f, l, paint, maglia, rng):
    """A racing gozzo of the Palio Marinaro: ten oars and a cox."""
    b = .15*l
    scafo(f,l,b,paint,'Smalto',.62,deck='Legno')
    for i in range(5):
        x = (.27-.125*i)*l
        f.box(x-.03*l,0.,.07*l,.035*l,.9*b,.014*l,'Tavolato')
        for s in (-1,1):
            y = s*.24*b
            f.tube((x-.03*l,y,.075*l),(x-.055*l,y,.2*l),.026*l,maglia,.03*l,n=6)
            f.lump(x-.06*l,y,.232*l,.018*l,.017*l,.022*l,rng.choice(('Pelle','Pelle scura','Capelli')),n=6,bands=2)
            f.tube((x-.05*l,y,.18*l),(x+.03*l,s*.4*b,.13*l),.011*l,'Pelle',n=4)
            f.tube((x+.03*l,s*.3*b,.14*l),(x+.075*l,s*2.5*b,-.005*l),.006*l,'Legno',n=4)
            f.beam((x+.068*l,s*2.2*b,.012*l),(x+.08*l,s*2.75*b,-.012*l),.022*l,.008*l,maglia)
    f.tube((-.4*l,0.,.09*l),(-.4*l,0.,.21*l),.027*l,'Smalto',.032*l,n=6)
    f.lump(-.4*l,0.,.245*l,.02*l,.018*l,.022*l,'Pelle',n=6,bands=2)
    f.tube((-.38*l,0.,.15*l),(-.56*l,.05*l,-.01*l),.008*l,'Legno',n=4)


def in_mare(rng):
    """What moves on the water, from the bay below the wall to the horizon."""
    f = Frame('Navi e barche')
    def a_galla(key_, sink=0.):
        x, d, turn, l, _ = rotta[key_]
        return f.child(x,d,cala(d)-sink*l,turn), l
    traghetto(*a_galla('traghetto'))
    portacontainer(*a_galla('portacontainer'),rng)
    pilotina(*a_galla('pilotina'))
    for i,(paint,maglia) in enumerate((('Rosso','Smalto'),('Celeste','Giallo'))):
        gozzo_da_palio(*a_galla('palio %d'%(i+1)),paint,maglia,rng)
    for i,band in enumerate(('Blu','Rosso','Blu notte','Smalto','Turchese','Arancio','Celeste','Blu','Smalto','Rosso')):
        g, l = a_galla('vela %d'%i)
        barca_a_vela(g,l,band,(1.,-1.)[i%2])
    g = Frame('Gabbiani')
    for u,top,z,s in ((-8.4,.45,1.9,.8),(-7.2,.46,2.6,.72),(-5.6,.47,1.3,.66),(4.4,.47,2.2,.7),(3.4,.462,1.5,.62),(-15.,.48,2.2,.8),(14.8,.5,3.1,.8),(13.2,.49,2.4,.7)):
        x, d = al_largo(u,top)
        gabbiano(g.child(x,d,cala(d)+z,rng.uniform(0.,360.)),s/lens.scale(d)*.62,rng.uniform(-.14,.14))


def gabbiano(f, l, bank):
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Smalto',n=6,bands=3)
    for s in (-1,1):
        f.shape([(.07*l,0.,.02*l),(-.09*l,0.,.02*l),(.08*l,s*.3*l,(.12+bank*s)*l),(-.05*l,s*.3*l,(.12+bank*s)*l),(-.06*l,s*.62*l,(.04+2.*bank*s)*l)],[(0,1,3,2),(2,3,4)],'Zinco')
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Smalto',n=5,bands=2)


def diga(rng):
    """The long breakwater before the port with the white light on its near end, and far beyond it the tower on the Meloria shoal."""
    f = Frame('Diga della Vegliaia')
    line = [al_largo(u,top) for u,top in ((7.4,.434),(11.,.4324),(15.,.4308),(19.,.4295),(24.,.4283),(31.,.427))]
    line = [(x,d) for x,d,_ in curva(line,1.6)]
    rows = [(x,d,cala(d)) for x,d in line]
    k = 1./lens.scale(line[0][1])
    for (x,d,z),(p,q,r) in zip(rows,rows[1:]):
        for (o,a),(e,b),mat in (((-1.05*k,-.2),(-.5*k,.3*k),'Pietra della diga'),((-.5*k,.3*k),(-.14*k,.34*k),'Travertino scuro'),((-.14*k,.34*k),(-.14*k,.62*k),'Pietra della diga'),((-.14*k,.62*k),(.2*k,.62*k),'Travertino')):
            f.face([(x,d+o,z+a),(p,q+o,r+a),(p,q+e,r+b),(x,d+e,z+b)],mat)
    x, d, z = rows[0]
    f.face([(x,d+.2*k,z-.2),(x,d-1.05*k,z-.2),(x,d-.5*k,z+.3*k),(x,d-.14*k,z+.62*k),(x,d+.2*k,z+.62*k)],'Pietra della diga')
    for i in range(150):
        p = rng.random()**1.3*(rows[-1][0]-x)-.4*k
        q = float(np.interp(x+p,[r[0] for r in rows],[r[1] for r in rows]))
        s = rng.uniform(.13,.3)*k
        f.lump(x+p,q-rng.uniform(.6,1.25)*k,cala(q)+rng.uniform(0.,.16)*k,s,s*rng.uniform(.7,1.),s*rng.uniform(.6,.9),rng.choice(('Pietra della diga','Pietra della diga','Travertino scuro','Scoglio')),rng,n=6,bands=2)
    g = ridotto(Frame('Fanale della diga',x+.62*k,d+.02*k,z+.55*k),k)
    tornio(g,[(-.3,.52),(.12,.52),(.14,.44),(.2,.44)],'Travertino',14)
    tornio(g,[(.2,.29),(1.5,.215),(1.52,.33),(1.58,.33)],'Calce',14)
    tornio(g,[(1.58,.17),(1.84,.17)],'Lanterna',10)
    tornio(g,[(1.84,.22),(1.88,.22),(2.02,.06),(2.12,.02)],'Verde scuro',12)
    for i in range(10):
        a = 2*pi*i/10
        g.tube((.31*cos(a),.31*sin(a),1.58),(.31*cos(a),.31*sin(a),1.72),.008,'Smalto',n=3)
    tornio(g,[(1.715,.318),(1.735,.318)],'Smalto',12,lid=False)
    pannello(g,0.,-.29,.45,.16,.32,'Porta')
    luce(g,'Fanale della diga',(0.,-.5,1.72),40.*k*k,.2,'fff0cc',evening=.5)
    # A square tower on four piers, alone in the sea.
    x, d = al_largo(20.4,.4135)
    k = 1./lens.scale(d)
    h = ridotto(Frame('Torre della Meloria',x,d,cala(d),14.),k)
    tornio(h,[(-.2,.42),(.05,.36)],'Pietra della diga',10)
    for u in (-1,1):
        for v in (-1,1):
            h.box(u*.15,v*.15,.2,.09,.09,.42,'Travertino')
    h.box(0.,0.,.62,.4,.4,.46,'Travertino')
    h.box(0.,0.,.4,.44,.44,.04,'Travertino scuro')
    h.box(0.,0.,.87,.46,.46,.05,'Travertino scuro')


# --- The aquarium ----------------------------------------------------------------------------

def edificio_dell_acquario(rng):
    """A long, low, pale building by the water with a round glazed end. Plain, since its look could not be checked."""
    x, d, turn = acquario
    f = Frame('Acquario',x,d,0.,turn)
    w, l, h1, h2 = 6.5, 4., 1.42, 1.22
    def capsula(a, b, y0, y1, n=16):
        """An outline with a round left end."""
        r = (y1-y0)*.5
        return [(b,y0),(b,y1)]+[(a+r+r*cos(t),y0+r+r*sin(t)) for t in (pi*.5+pi*i/n for i in range(n+1))]
    basso = capsula(-w*.5,w*.5,0.,l)
    alto = capsula(-w*.5+.9,w*.5-.7,.8,l-.4)
    zoccolo = anello(basso,.03)
    prisma(f,zoccolo,-.1,.16,'Travertino scuro')
    prisma(f,basso,.15,h1,'Intonaco avorio')
    cornicione(f,basso,h1+.05,'Stucco',.16,.17)
    f.face([(*p,h1+.012) for p in anello(basso,-.1)],'Cotto chiaro')
    prisma(f,alto,h1,h1+h2,'Calce')
    cornicione(f,alto,h1+h2+.05,'Stucco',.14,.2)
    f.face([(*p,h1+h2+.07) for p in anello(alto,-.11)],'Ghiaia')
    # The round ends are ribbons of glass between slim mullions.
    for loop,z0,z1,passi in ((basso,.34,1.12,17),(alto,h1+.3,h1+.94,17)):
        for (a,b) in zip(loop[2:],loop[3:]):
            g, q = parete(f,a,b)
            pannello(g,0.,-.012,(z0+z1)*.5,q+.004,z1-z0,vetri[6])
            g.box(-.5*q,-.02,(z0+z1)*.5,.045,.05,z1-z0,'Stucco')
            for z in (z0,z1):
                g.box(0.,-.016,z,q+.03,.06,.045,'Stucco')
    a, b = basso[-1], basso[0]
    g, q = parete(f,a,b)
    for i,u in enumerate((-1.96,-1.45,-.94,.94,1.45,1.96)):
        g.box(u,-.006,.74,.46,.05,.86,'Stucco')
        pannello(g,u,-.034,.74,.38,.78,vetri[6] if i%3 else vetri[3])
        for t in (-.07,.06):
            g.box(u+t,-.036,.74,.016,.016,.78,'Infisso')
        g.box(u,-.036,.89,.38,.016,.016,'Infisso')
    # The portal: a tall plain frame with glass doors under a relief of three fish.
    u = 0.
    g.box(u,-.09,.92,1.16,.2,1.84,'Travertino')
    pannello(g,u,-.194,.6,.8,1.04,vetri[5])
    for t in (-.27,.02,.29):
        g.box(u+t,-.198,.6,.022,.02,1.04,'Infisso')
    g.box(u,-.32,1.18,1.36,.5,.05,'Stucco')
    for t,z in ((-.24,1.5),(.02,1.6),(.26,1.46)):
        g.lump(u+t,-.196,z,.105,.02,.045,'Turchese',n=9,bands=4)
        g.shape([(u+t+.09,-.198,z),(u+t+.17,-.198,z+.05),(u+t+.17,-.198,z-.05)],[(0,2,1)],'Turchese')
    for i,(r,z) in enumerate(((.62,.05),(.5,.1))):
        g.box(u,-.3-.1*(1-i),z*.5+.0,1.3+.3*(1-i),.6+.2*(1-i),z,'Travertino')
    a, b = alto[-1], alto[0]
    g, q = parete(f,a,b)
    n = 8
    for i in range(n):
        u = q*((i+.5)/n-.5)
        pannello(g,u,-.012,h1+.62,q/n+.002,.64,vetri[(6,6,2,6,3)[i%5]])
        g.box(u-.5*q/n,-.02,h1+.62,.045,.05,.64,'Stucco')
    for z in (h1+.3,h1+.94):
        g.box(0.,-.016,z,q+.03,.06,.045,'Stucco')
    # The right-hand flank, a railing round the roof terrace and plants.
    g, q = parete(f,basso[0],basso[1])
    for i in range(4):
        u = q*((i+.5)/4-.5)
        g.box(u,-.006,.74,.46,.05,.86,'Stucco')
        pannello(g,u,-.034,.74,.38,.78,vetri[6 if i%2 else 4])
    r = Frame('Acquario • ringhiera')
    giro_ = anello(basso,-.02)
    for a,b in zip(giro_,giro_[1:]+giro_[:1]):
        m = hypot(b[0]-a[0],b[1]-a[1])
        for z in (.2,.31,.42):
            f.tube((*a,h1+.03+z),(*b,h1+.03+z),.011,'Smalto',n=4)
        for i in range(max(1,round(m/.5))):
            t = i/max(1,round(m/.5))
            f.tube((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),h1+.03),(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),h1+.46),.014,'Smalto',n=4)
    for u in (-2.,-1.2,1.9,2.9):
        vaso(f.child(u,-.34,0.),.13,rng,'Fiore 2' if u > 0. else None)
    t = Frame('Acquario • terrazza',x,d,h1+.03,turn)
    for u,v,tela in ((1.9,.42,'Blu'),(2.7,.45,'Smalto'),(-2.1,.42,'Smalto')):
        ombrellone(t.child(u,v,0.,15.*u),.36,tela,.82)
    for u,v,way in ((-1.5,.36,170.),(-.8,.4,200.),(.9,.36,10.),(1.3,.4,190.),(2.3,.34,160.)):
        persona(t.child(u,v,0.,way),rng,.76,'fermo')
    for u in (-1.,.35,1.6):                                                                # skylights
        t.child(u,2.,h2+.05).box(0.,0.,.08,.7,.9,.16,'Stucco')
        t.child(u,2.,h2+.05).box(0.,0.,.165,.58,.78,.02,vetri[6])
    luce(f,'Acquario • ingresso',(0.,-.9,1.05),26.,.2,'ffd29a')
    luce(f,'Acquario • rotonda',(-w*.5-.7,1.4,.9),30.,.5,'86e2e8')


# --- Trees and people ------------------------------------------------------------------------

panni = 'Rosso','Blu','Celeste','Verde','Giallo','Arancio','Rosa','Turchese','Lavanda','Smalto','Smalto','Rosa chiaro'


def persona(f, rng, h=.85, posa='cammina', panno=None):
    """A walker with arms and legs in stride, someone at rest, or a child."""
    h *= rng.uniform(.93,1.07)
    donna = rng.random() < .5
    panno = panno or rng.choice(panni)
    gonna = donna and rng.random() < .55
    gambe, pelle = rng.choice(('Blu notte','Blu notte','Calce','Porta','Zinco','Pelle')), rng.choice(('Pelle','Pelle','Pelle chiara','Pelle scura'))
    passo = {'cammina':rng.uniform(.07,.13),'fermo':.015}[posa]*h
    for s in (-1,1):
        f.tube((s*.05*h,s*passo,.03*h),(s*.043*h,0.,.47*h),.032*h,pelle if gonna else gambe,.05*h,n=6)
        f.box(s*.05*h,s*passo-.025*h,.016*h,.05*h,.1*h,.032*h,rng.choice(('Porta','Nero','Smalto')))
        f.tube((s*.115*h,0.,.77*h),(s*.14*h,-s*.6*passo,.6*h),.03*h,panno,n=5)
        f.tube((s*.14*h,-s*.6*passo,.6*h),(s*.135*h,-s*1.2*passo-.03*h,.44*h),.024*h,pelle,.02*h,n=5)
    if gonna:
        f.tube((0.,0.,.27*h),(0.,0.,.52*h),.13*h,panno,.075*h,n=8)
    f.tube((0.,0.,.46*h),(0.,0.,.58*h),.088*h,panno if donna else gambe,.08*h,n=8)
    f.tube((0.,0.,.57*h),(0.,0.,.79*h),.08*h,panno,.115*h,n=8)
    f.tube((0.,0.,.79*h),(0.,0.,.82*h),.115*h,panno,.05*h,n=8)
    f.lump(0.,-.004*h,.9*h,.058*h,.064*h,.078*h,pelle,n=8,bands=4)
    chioma = rng.choice(('Capelli','Capelli','Capelli chiari','Zinco'))
    if rng.random() < .16:
        f.tube((0.,0.,.945*h),(0.,0.,.955*h),.125*h,'Ghiaia',n=10)
        f.tube((0.,0.,.95*h),(0.,0.,1.*h),.068*h,'Ghiaia',.055*h,n=8)
    else:
        f.lump(0.,.016*h,.925*h,.064*h,.066*h,.072*h,chioma,n=8,bands=4)
        if donna:
            f.lump(0.,.045*h,.86*h,.052*h,.036*h,.08*h,chioma,n=7,bands=3)


def seduto(f, rng, h=.85, z=.24):
    """Someone on a bench or a chair whose seat is z high, looking towards -d."""
    panno, pelle = rng.choice(panni), rng.choice(('Pelle','Pelle chiara','Pelle scura'))
    gambe = rng.choice(('Blu notte','Calce','Porta','Pelle','Blu'))
    f.tube((0.,.02*h,z),(0.,.06*h,z+.34*h),.085*h,panno,.11*h,n=8)
    f.tube((0.,.06*h,z+.34*h),(0.,.06*h,z+.37*h),.11*h,panno,.05*h,n=8)
    for s in (-1,1):
        f.tube((s*.05*h,.02*h,z+.05*h),(s*.06*h,-.22*h,z+.05*h),.045*h,gambe,n=6)
        f.tube((s*.06*h,-.22*h,z+.05*h),(s*.06*h,-.22*h,.02*h),.036*h,gambe,n=6)
        f.tube((s*.115*h,.05*h,z+.31*h),(s*.09*h,-.12*h,z+.12*h),.028*h,panno,n=5)
    f.lump(0.,.05*h,z+.455*h,.058*h,.064*h,.076*h,pelle,n=8,bands=4)
    f.lump(0.,.066*h,z+.48*h,.063*h,.065*h,.07*h,rng.choice(('Capelli','Capelli','Capelli chiari','Zinco')),n=8,bands=4)


def appoggiato(f, rng, h=.85):
    """Someone leaning on the balustrade, looking towards -d."""
    panno, pelle = rng.choice(panni), rng.choice(('Pelle','Pelle chiara','Pelle scura'))
    gambe = rng.choice(('Blu notte','Calce','Porta','Blu'))
    for s in (-1,1):
        f.tube((s*.05*h,s*.03*h,.02*h),(s*.045*h,.04*h,.47*h),.034*h,gambe,.05*h,n=6)
        f.tube((s*.115*h,-.05*h,.75*h),(s*.12*h,-.2*h,.67*h),.028*h,panno,n=5)
    f.tube((0.,.04*h,.45*h),(0.,-.06*h,.78*h),.085*h,panno,.11*h,n=8)
    f.lump(0.,-.09*h,.89*h,.058*h,.064*h,.076*h,pelle,n=8,bands=4)
    f.lump(0.,-.075*h,.915*h,.063*h,.065*h,.07*h,rng.choice(('Capelli','Capelli chiari','Capelli')),n=8,bands=4)


def ciclista(f, l, cloth, rng, n=9):
    """A bicycle along x with its rider. The wheels are thin rings with spokes."""
    for x in (-.31,.31):
        ring = [(x*l+.19*l*cos(2*pi*k/n),0.,.2*l+.19*l*sin(2*pi*k/n)) for k in range(n+1)]
        f.line(ring,.017*l,'Gomma',n=4)
        for k in range(3):
            f.tube(tuple(ring[k]),tuple(ring[(k+4)%n]),.004*l,'Inox',n=3)
    telaio = rng.choice(('Rosso','Celeste','Verde','Giallo','Smalto','Nero'))
    f.line([(-.31*l,0.,.2*l),(-.05*l,0.,.22*l),(-.12*l,0.,.52*l),(-.31*l,0.,.2*l)],.013*l,telaio,n=4)
    f.line([(-.05*l,0.,.22*l),(.23*l,0.,.5*l),(-.11*l,0.,.47*l)],.014*l,telaio,n=4)
    f.line([(.31*l,0.,.2*l),(.22*l,0.,.58*l)],.013*l,telaio,n=4)
    f.tube((.22*l,-.12*l,.6*l),(.22*l,.12*l,.6*l),.011*l,'Nero',n=4)
    f.box(-.13*l,0.,.545*l,.13*l,.08*l,.03*l,'Nero')
    f.tube((-.12*l,0.,.56*l),(.03*l,0.,.9*l),.07*l,cloth,.09*l,n=8)
    for s in (-1,1):
        f.tube((-.1*l,s*.04*l,.58*l),(.06*l,s*.05*l,(.42-.05*s)*l),.045*l,'Blu notte',n=6)
        f.tube((.06*l,s*.05*l,(.42-.05*s)*l),(-.03*l,s*.05*l,(.18-.06*s)*l),.036*l,'Pelle',n=6)
        f.tube((.03*l,s*.09*l,.87*l),(.2*l,s*.1*l,.62*l),.025*l,cloth,n=5)
    f.lump(.07*l,0.,1.*l,.055*l,.052*l,.07*l,'Pelle',n=8,bands=4)
    f.lump(.055*l,0.,1.025*l,.062*l,.058*l,.062*l,rng.choice(('Capelli','Smalto','Rosso','Capelli chiari')),n=8,bands=4)


def cane(f, l, tono):
    f.tube((-.3*l,0.,.34*l),(.24*l,0.,.38*l),.12*l,tono,.14*l,n=7)
    f.lump(.38*l,0.,.54*l,.14*l,.1*l,.11*l,tono,n=7,bands=3)
    f.box(.5*l,0.,.5*l,.13*l,.09*l,.08*l,tono)
    f.tube((-.3*l,0.,.38*l),(-.48*l,0.,.58*l),.035*l,tono,.015*l,n=4)
    for x in (-.24,.2):
        for s in (-1,1):
            f.tube((x*l,s*.08*l,0.),(x*l,s*.08*l,.34*l),.035*l,tono,n=4)


def passeggino(f, l, tono):
    """A pram, pushed towards -d."""
    f.box(0.,-.02*l,.5*l,.42*l,.8*l,.24*l,tono)
    f.tube((-.2*l,-.24*l,.62*l),(.2*l,-.24*l,.62*l),.2*l,tono,n=10)
    f.line([(-.18*l,.36*l,.58*l),(-.18*l,.66*l,.92*l),(.18*l,.66*l,.92*l),(.18*l,.36*l,.58*l)],.02*l,'Nero',n=4)
    for x in (-.22,.22):
        for y in (-.3,.28):
            f.tube((x*l-.02*l,y*l,.14*l),(x*l+.02*l,y*l,.14*l),.14*l,'Gomma',n=10)


def auto(f, l, paint, furgone=False):
    """A small car or van, nose towards +x."""
    k = l
    corpo = [(-.5,.09),(.47,.09),(.5,.13),(.495,.2),(.46,.235),(.27,.262),(-.44,.262),(-.495,.22)]
    f.prism([(x*k,z*k) for x,z in corpo],-.21*k,.42*k,paint)
    top = .46*k if furgone else .4*k
    a, b, c, e = ((-.47,.33,-.45,.2) if furgone else (-.41,.27,-.29,.09))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.16*k),(e*k,-.16*k),(e*k,.16*k),(c*k,.16*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.262*k),(*low[j],.262*k),(*up[j],top),(*up[i],top)],paint if furgone and i != 1 else 'Cristallo')
    f.box((c+e)*.5*k,0.,top+.009*k,(e-c)*k+.02*k,.34*k,.024*k,paint)
    if not furgone:
        for s in (-1,1):
            f.beam((-.07*k,s*.202*k,.26*k),(-.085*k,s*.166*k,top),.035*k,.012*k,paint)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.088*k),(u*k,s*.216*k,.088*k),.088*k,'Gomma',n=12)
            f.tube((u*k,s*.216*k,.088*k),(u*k,s*.22*k,.088*k),.045*k,'Inox',n=8)
    for s in (-1,1):
        f.box(.488*k,s*.14*k,.19*k,.02*k,.085*k,.04*k,'Lampadina')
        f.box(-.49*k,s*.15*k,.2*k,.012*k,.07*k,.04*k,'Rossa di via')


def autobus(f, l, tono):
    """A town bus in one plain colour with a white roof."""
    w = .24*l
    f.box(0.,0.,.09*l,l,w,.12*l,tono)
    f.box(0.,0.,.195*l,.995*l,.985*w,.09*l,'Cristallo')
    for i in range(8):
        f.box((i/7-.5)*.99*l,0.,.195*l,.018*l,w,.091*l,tono)
    f.box(0.,0.,.252*l,l,w,.025*l,'Smalto')
    f.box(-.1*l,0.,.273*l,.3*l,.6*w,.02*l,'Smalto')
    f.box(.4*l,-.502*w,.13*l,.09*l,.01*l,.2*l,'Cristallo')
    f.box(-.02*l,-.502*w,.13*l,.12*l,.01*l,.2*l,'Cristallo')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.44*w,.045*l),(u*l,s*.51*w,.045*l),.045*l,'Gomma',n=12)
    for s in (-1,1):
        f.box(.501*l,s*.36*w,.075*l,.008*l,.05*l,.025*l,'Lampadina')
        f.box(-.501*l,s*.38*w,.08*l,.008*l,.035*l,.025*l,'Rossa di via')


def palma(f, h, rng, lunga=1.):
    """A palm with feathered fronds and a few dry ones below the crown."""
    lean = rng.uniform(-.05,.05)*h
    r = .042*h**.6
    f.tube((0.,0.,-.05),(0.,0.,.25),r*1.7,'Corteccia',r*1.2,n=10)
    f.tube((0.,0.,.2),(lean*.4,0.,h*.5),r*1.2,'Corteccia',r*.95,n=10)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.95,'Corteccia',r*.9,n=10)
    crown = f.child(lean,0.,h,name='Crown clusters • palme')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,0.,r*1.7,r*1.7,r*2.,'Palma 1',rng,n=7)
    count = 26
    for i in range(count):
        a, y = 2.39996*i+rng.uniform(-.1,.1), i/(count-1.)
        length = .66*lunga*h**.55*rng.uniform(.86,1.12)*(1.-.22*y)
        mat = 'Palma %d'%min(6,int(1.+3.6*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),length*((.42+.85*y)*t-(1.2-.55*y)*t*t)
        steps = 7
        spine = [at(j/steps) for j in range(steps+1)]
        for j in range(steps):
            p, q = spine[j], spine[j+1]
            u, v = [.066*length*sin(pi*(.08+.9*k/steps)) for k in (j,j+1)]
            for s in (-1,1):
                edge = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                crown.face([p,q,edge[1],edge[0]][::s],mat)
                if j:
                    leaf(crown,p,length*(.3-.02*j),length*.045,a+s*(1.15-.07*j),-length*(.1+.02*j),mat)
    crown.finish_crown(first)


def pino(f, h, rng, count=34):
    """An umbrella pine: a bare trunk that forks below a wide flat crown."""
    r = .46*h
    f.line([(0.,0.,-.03),(.015*h,0.,.3*h),(.02*h,0.,.56*h)],.03*h**.8,'Corteccia',n=9)
    for a in (.4,1.7,2.9,4.1,5.3):
        f.line([(.02*h,0.,.5*h),(.02*h+.13*h*cos(a),.12*h*sin(a),.65*h),(.02*h+.26*h*cos(a),.25*h*sin(a),.76*h)],.014*h**.8,'Corteccia',n=6)
    crown = f.child(name='Crown clusters • pini')
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.uniform(-.2,.2), r*.84*sqrt((i+.3)/count)
        s = r*rng.uniform(.2,.29)
        crown.spray(.02*h+q*cos(a),q*sin(a),h*.8+.17*h*(1.-(q/r)**2)+rng.uniform(-.02,.02)*h,s,s,s*.6,'Pino %d'%rng.choice((2,3,3,4,4)),rng,n=7,close=i%2 == 0)
    crown.finish_crown(first)


def tamerice(f, h, rng):
    """A tamarisk: leaning stems and a soft, feathery, grey-green crown combed by the wind."""
    vento = rng.uniform(.06,.16)*h
    crown = f.child(name='Crown clusters • tamerici')
    first = len(crown.parts.faces)
    for i in range(3):
        a = 2.1*i+rng.random()
        x, d = .2*h*cos(a)+vento*.7, .2*h*sin(a)
        f.line([(.03*h*cos(a),.03*h*sin(a),-.03),(.35*x,.35*d,.3*h),(x,d,.66*h)],.028*h**.8,'Corteccia grigia',n=7)
    n = 24
    for i in range(n):
        a, q = 2.39996*i+rng.uniform(-.2,.2), .4*h*sqrt((i+.2)/n)
        s = h*rng.uniform(.105,.155)
        crown.spray(vento+q*cos(a),q*sin(a),h*(.9-1.35*q*q/h/h)+rng.uniform(-.04,.04)*h,s,s,s*1.05,'Tamerice %d'%rng.randint(2,5),rng,n=6,close=i%2 == 0)
    crown.finish_crown(first)


def oleandro(f, r, rng, fiore):
    """An oleander in full bloom."""
    g = f.child(name='Terrace flowers • oleandri')
    for i in range(3):
        a = 2.1*i+rng.random()
        g.spray(.34*r*cos(a),.34*r*sin(a),r*rng.uniform(.68,.92),.74*r,.74*r,.78*r,'Oleandro %d'%rng.randint(2,4),rng,n=6)
    for i in range(17):
        a, t = 2.39996*i+rng.random(), rng.uniform(.1,1.35)
        k = r*rng.uniform(.98,1.1)
        g.lump(k*cos(t)*cos(a),k*cos(t)*sin(a),r*.82+.88*k*sin(t),r*.15,r*.15,r*.13,'Fiore %d'%fiore,rng,n=6,bands=3)


def aiuola(f, points, rng, fiori, h=.16):
    """A dense strip of bedding flowers."""
    for x,d in points:
        r = rng.uniform(.75,1.1)*h
        f.lump(x+rng.uniform(-.05,.05),d+rng.uniform(-.05,.05),.55*r,1.1*r,1.1*r,.8*r,'Oleandro %d'%rng.randint(2,4),rng,n=6,bands=3)
        f.lump(x+rng.uniform(-.06,.06),d+rng.uniform(-.06,.06),1.15*r,.72*r,.72*r,.55*r,'Fiore %d'%rng.choice(fiori),rng,n=6,bands=3)


# --- The gardens -----------------------------------------------------------------------------

def nel_verde(x, d, margine=0.):
    """Whether a point lies on the lawns between the terrace and the avenue."""
    return float(asse(x))+4.15+margine < d < float(bordo(x))-margine


raggio = 3.1                                       # the gravel round the fountain
chiosco_ = -5.9,-25.1
vialetti = [([(-.15,-27.45),(-.3,-25.2)],2.2,.035), ([(-.5,-20.1),(-.8,-16.45)],2.4,.035),
            ([(-3.1,-22.4),(-7.,-21.4),(-11.6,-22.5),(-16.2,-26.3),(-20.6,-31.4),(-25.,-36.6)],1.45,.035),
            ([(2.3,-22.4),(7.,-20.7),(12.,-19.9),(17.6,-20.8),(24.,-24.8),(31.,-30.6)],1.45,.035),
            ([(-10.7,-22.1),(-11.4,-20.2),(-11.7,-18.75)],1.2,.039), ([(10.6,-20.),(11.2,-17.4),(11.4,-14.6)],1.2,.039),
            ([(8.4,-20.3),(9.5,-23.6),(9.7,-27.75)],1.2,.039), ([(-8.6,-21.5),(-9.6,-25.),(-9.5,-28.7)],1.2,.039)]
sentieri = [(curva(points,.3),w,z) for points,w,z in vialetti]


def sul_sentiero(x, d, margine=0., tranne=None):
    """Whether a point lies on the gravel."""
    if hypot(x-fontana[0],d-fontana[1]) < raggio+margine or hypot(x-chiosco_[0],d-chiosco_[1]) < 2.35+margine:
        return True
    return any(i != tranne and any(hypot(x-p[0],d-p[1]) < .5*w+margine for p in line) for i,(line,w,_) in enumerate(sentieri))


def fontana_del_giardino(rng):
    """A round basin with an upper bowl and thin jets."""
    x, d = fontana
    giro('Fontana • vasca',[[(-.02,1.92),(.1,1.92)],[(.1,1.92),(.1,1.8)],[(.1,1.8),(.16,1.74),(.36,1.74),(.4,1.8)],[(.4,1.8),(.4,1.88),(.47,1.88)],[(.47,1.88),(.47,1.5)],[(.47,1.5),(.3,1.5)]],'Travertino',x,d,64)
    f = Frame('Fontana • acqua',x,d)
    f.face([(1.51*cos(2*pi*i/48),1.51*sin(2*pi*i/48),.36) for i in range(48)],'Acqua ferma')
    f.face([(.62*cos(2*pi*i/32),.62*sin(2*pi*i/32),1.18) for i in range(32)],'Acqua ferma')
    giro('Fontana • coppa',[[(.3,.36),(.5,.3),(.56,.15),(.8,.12),(.9,.16),(1.,.36),(1.12,.66),(1.2,.72)],[(1.2,.72),(1.22,.62)],[(1.22,.62),(1.16,.6)]],'Travertino',x,d,48)
    g = Frame('Fontana • zampilli',x,d)
    for i in range(16):                                                                       # thin jets from the rim towards the middle
        a = 2*pi*(i+.5)/16
        g.line([(q*cos(a),q*sin(a),z) for q,z in ((1.44,.36),(1.36,.62),(1.26,.76),(1.15,.79),(1.04,.7),(.95,.5),(.9,.36))],.012,'Zampillo',n=4)
        g.lump(.9*cos(a),.9*sin(a),.365,.07,.07,.025,'Zampillo',n=6,bands=2)
    g.tube((0.,0.,1.15),(0.,0.,1.95),.045,'Zampillo',.018,n=8)
    for i in range(9):
        a = 2*pi*i/9
        g.line([(.02*cos(a),.02*sin(a),1.9),(.09*cos(a),.09*sin(a),1.95),(.19*cos(a),.19*sin(a),1.78),(.27*cos(a),.27*sin(a),1.44),(.31*cos(a),.31*sin(a),1.2)],.011,'Zampillo',n=4)
    luce(f,'Fontana • luce',(0.,-.8,.62),16.,.2,'ffe0b0')


def sentieri_e_siepi(rng):
    """Gravel walks with stone edges, clipped hedges round the fountain and beds of flowers."""
    for line,w,z in sentieri:
        piano('Gravel',[accanto(p,.5*w) for p in line]+[accanto(p,-.5*w) for p in line][::-1],'Ghiaia',z)
    piano('Gravel',cerchio(*fontana,raggio,64),'Ghiaia',.043)
    piano('Gravel',cerchio(*chiosco_,2.35,48),'Ghiaia',.047)
    f = Frame('Giardini • bordi')
    for i,(line,w,_) in enumerate(sentieri):
        for s in (-1,1):
            run = []
            for p in [accanto(p,s*(.5*w+.03)) for p in line]+[None]:
                if p and nel_verde(*p,-.05) and not sul_sentiero(*p,.02,i):
                    run.append(p)
                    continue
                if len(run) > 2:
                    cordone(f,run,.075,-.02,.075,'Cordolo')
                run = []
    h, b = Frame('Clipped hedges • giardini'), Frame('Terrace flowers • aiuole')
    n = 96
    run, letti = [], []
    for i in range(n+1):
        a = 2*pi*i/n
        p = fontana[0]+(raggio+.24)*cos(a), fontana[1]+(raggio+.24)*sin(a)
        if not any(hypot(p[0]-q[0],p[1]-q[1]) < .5*w+.2 for line,w,_ in sentieri for q in line):
            run.append(p)
            for r in (.62,.92,1.22):
                if i%2 == 0:
                    q = fontana[0]+(raggio+r)*cos(a), fontana[1]+(raggio+r)*sin(a)
                    if not any(hypot(q[0]-t[0],q[1]-t[1]) < .5*w+.3 for line,w,_ in sentieri for t in line) and nel_verde(*q,.2) and hypot(q[0]-chiosco_[0],q[1]-chiosco_[1]) > 2.6:
                        letti.append((q,r,int(a/(.5*pi))))
        else:
            if len(run) > 2:
                cordone(h,run,.34,-.02,.36,'Siepe')
            run = []
    if len(run) > 2:
        cordone(h,run,.34,-.02,.36,'Siepe')
    for q,r,k in letti:
        aiuola(b,[q],rng,((3,1),(4,3),(0,1),(2,4))[(round(r*3.3)+k)%4],.17)
    # A clipped hedge along the terrace and along the pavement, open where the walks come through.
    for line,r in (([(x,float(bordo(x))-.42) for x in np.linspace(-26.,26.,150).tolist()],None),([(x,float(asse(x))+4.55) for x in np.linspace(-26.,26.,150).tolist()],None)):
        run = []
        for p in line+[None]:
            if p and not sul_sentiero(*p,.3):
                run.append(p)
                continue
            if len(run) > 3:
                cordone(h,run,.36,-.02,.42,'Siepe')
            run = []


def alberi_dei_giardini(rng):
    """Tamarisks towards the sea, palms along the avenue, pines at the sides and oleanders in bloom between them."""
    f, preso = Frame('Alberi dei giardini'), []
    def libero(x, d, r):
        return nel_verde(x,d,.35) and not sul_sentiero(x,d,.3) and all(hypot(x-a,d-b) > r+q for a,b,q in preso)
    for x in (-24.,-21.4,-18.8,-16.2,-13.8,-9.4,-7.2,6.2,8.6,13.6,16.2,18.8,21.4,24.):                          # tamarisks in a loose row by the terrace
        x += rng.uniform(-.35,.35)
        d = float(bordo(x))-1.55+rng.uniform(-.25,.25)
        tamerice(f.child(x,d,0.,rng.uniform(-40.,40.)),rng.uniform(2.3,2.75),rng)
        preso.append((x,d,.8))
    for x,h in ((-24.5,4.6),(-20.4,4.9),(-15.6,4.6),(-12.,5.),(-7.4,4.4),(-3.2,3.9),(4.7,3.9),(7.9,4.5),(12.,4.9),(15.8,4.6),(20.2,4.9),(24.6,4.7)):   # palms behind the pavement
        d = float(asse(x))+5.5
        palma(f.child(x,d),h,rng)
        preso.append((x,d,.6))
    for x,d,h in ((-14.6,-24.6,3.9),(-19.6,-26.6,4.2),(14.4,-24.2,4.1),(19.4,-24.6,4.4),(-23.,-32.4,4.2),(24.4,-28.8,4.2)):
        pino(f.child(x,d,0.,rng.uniform(0.,90.)),h,rng)
        preso.append((x,d,1.1))
    colori = (0,1,3,0,2,1)
    tries = 0
    piantati = 0
    while piantati < 46 and tries < 3000:
        tries += 1
        x, d = rng.uniform(-24.,24.), rng.uniform(-33.,-14.)
        r = rng.uniform(.42,.66)
        if abs(x+.4) < 2.6 or not libero(x,d,r+.3):
            continue
        oleandro(f.child(x,d,-.02),r,rng,colori[piantati%6])
        preso.append((x,d,r+.1))
        piantati += 1


def panchina(f, w=1.05):
    """A bench of wooden slats on iron legs, looking towards -d."""
    for y in (-.1,0.,.1):
        f.box(0.,y,.235,w,.08,.028,'Legno')
    for z,y in ((.36,.165),(.45,.19)):
        f.beam((-.5*w,y,z),(.5*w,y,z),.075,.025,'Legno')
    for s in (-1,1):
        f.line([(s*.42*w,-.14,0.),(s*.42*w,-.12,.22),(s*.42*w,.13,.22),(s*.42*w,.2,.48)],.018,'Ghisa',n=4)
        f.tube((s*.42*w,.13,.22),(s*.42*w,.17,0.),.018,'Ghisa',n=4)


def ombrellone(f, r, tela, h=1.15, z=0.):
    f.tube((0.,0.,z),(0.,0.,z+h+.2),.022,'Legno',n=6)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        p, q = (r*cos(a),r*sin(a)), (r*cos(b),r*sin(b))
        tone = tela if i%2 or tela in ('Smalto','Stucco') else 'Smalto'
        f.face([(*p,z+h),(*q,z+h),(0.,0.,z+h+.3*r)],tone)
        f.face([(*p,z+h-.09),(*q,z+h-.09),(*q,z+h),(*p,z+h)],tone)
    f.lump(0.,0.,z+h+.3*r+.03,.03,.03,.04,'Legno',n=6,bands=2)


def tavolino(f, rng, sedie=3, gente=2):
    f.tube((0.,0.,0.),(0.,0.,.34),.02,'Ghisa',n=5)
    f.tube((0.,0.,.34),(0.,0.,.365),.23,'Smalto',n=14)
    f.lump(.05,.04,.4,.03,.03,.045,'Rosso',n=6,bands=2)
    f.lump(-.07,-.03,.39,.025,.025,.035,'Arancio',n=6,bands=2)
    for i in range(sedie):
        a = 2*pi*i/sedie+rng.uniform(-.2,.2)
        g = f.child(.44*cos(a),.44*sin(a),0.,degrees(a)-90.)
        g.box(0.,0.,.22,.24,.24,.025,'Verde scuro')
        g.box(0.,.12,.37,.24,.02,.17,'Verde scuro')
        for u in (-.1,.1):
            for v in (-.1,.1):
                g.tube((u,v,0.),(u,v,.22),.011,'Ghisa',n=3)
        if i < gente:
            seduto(g,rng,.8,.235)


def gelato(f, h):
    """A big cone with three scoops."""
    f.tube((0.,0.,0.),(0.,0.,.6*h),.012*h,'Cotto chiaro',.17*h,n=12)
    for x,d,z,tone in ((-.09,-.03,.68,'Rosa'),(.09,-.03,.69,'Lime'),(0.,.03,.82,'Smalto')):
        f.lump(x*h,d*h,z*h,.13*h,.13*h,.13*h,tone,n=12,bands=6)


def chiosco(rng):
    """The red kiosk with its awnings and tables."""
    x, d = chiosco_
    f = Frame('Chiosco dei giardini',x,d,.047)
    n, r = 8, .92
    tan_ = sin(pi/n)/cos(pi/n)
    tornio(f,[(0.,1.12*r),(.09,1.12*r)],'Travertino',n)
    tornio(f,[(.09,r),(.62,r)],'Rosso',n)
    tornio(f,[(.62,1.13*r),(.69,1.13*r)],'Smalto',n)
    tornio(f,[(.69,.9*r),(1.42,.9*r)],vetri[5],n)
    for i in range(n):
        a = pi/n+2*pi*i/n
        f.box(.93*r*cos(a),.93*r*sin(a),1.05,.085,.085,.76,'Rosso')
        b = a+pi/n
        e = f.child(.9*r*cos(b)*cos(pi/n),.9*r*sin(b)*cos(pi/n),0.,degrees(b)+90.)
        for t in (-.2,.06,.26):
            e.box(t*r*1.4,-.012,1.05,.02,.02,.72,'Smalto')
        e.box(0.,-.1*r-.012,.36,.58*r,.02,.36,'Smalto')
        e.box(0.,-.1*r-.02,.36,.5*r,.02,.28,'Rosso')
        for t in (-1.,-.667,-.333,0.,.333,.667):
            p, q = .82*r*tan_*t, .82*r*tan_*(t+.3333)
            tone = 'Rosso' if round(3*t)%2 else 'Smalto'
            e.face([(1.42*p,-.6,1.3),(1.42*q,-.6,1.3),(q,-.02,1.52),(p,-.02,1.52)],tone)
            e.face([(1.42*p,-.6,1.2),(1.42*q,-.6,1.2),(1.42*q,-.6,1.3),(1.42*p,-.6,1.3)],tone)
    tornio(f,[(1.5,1.*r),(1.56,1.06*r),(1.72,.84*r),(1.95,.42*r),(2.02,.34*r),(2.26,.34*r),(2.3,.44*r),(2.6,.05*r)],'Ghisa verde',n)
    f.tube((0.,0.,2.58),(0.,0.,2.95),.026,'Ghisa verde',.008,n=6)
    gelato(f.child(1.28,-.9,0.),1.05)
    persona(f.child(.1,.1,.35,0.),rng,.8,'fermo','Smalto')
    luce(f,'Luce del chiosco',(0.,-1.3,1.1),34.,.25,'ffd9a0')
    t = Frame('Tavoli del chiosco',x,d,.047)
    for u,v,tela in ((-1.75,-.75,'Rosso'),(1.75,-.35,'Verde'),(-1.5,.95,'Verde'),(1.35,1.3,'Rosso'),(-.1,-1.85,'Rosso')):
        g = t.child(u,v,0.,rng.uniform(0.,90.))
        tavolino(g,rng,3,rng.choice((1,2,3)))
        ombrellone(g,.66,tela,1.12)


def carretto(rng):
    """The ice-cream cart under a striped parasol, with children in a queue."""
    x, d = 2.4,-14.2
    f = Frame('Carretto dei gelati',x,d,0.,-14.)
    f.box(0.,0.,.42,1.1,.56,.42,'Rosa chiaro')
    f.box(0.,0.,.645,1.18,.64,.04,'Smalto')
    f.box(0.,-.285,.42,.9,.02,.24,'Smalto')
    gelato(f.child(-.24,-.31,.31),.24)
    for i in range(3):
        f.tube((-.3+.3*i,0.,.66),(-.3+.3*i,0.,.72),.09,'Inox',n=10)
        f.lump(-.3+.3*i,0.,.74,.075,.075,.05,('Rosa','Lime','Giallo')[i],n=10,bands=4)
    for u in (-.36,.36):
        for s in (-1,1):
            f.line([(u+.2*cos(2*pi*k/12),s*.3,.2+.2*sin(2*pi*k/12)) for k in range(13)],.02,'Smalto',n=4)
            for k in range(3):
                a = pi*k/3
                f.tube((u+.19*cos(a),s*.3,.2+.19*sin(a)),(u-.19*cos(a),s*.3,.2-.19*sin(a)),.009,'Smalto',n=3)
    ombrellone(f.child(.1,.05,.64),.86,'Rosa',.86)
    persona(f.child(.2,.62,0.,0.),rng,.86,'fermo','Smalto')
    for i,(u,h,tone) in enumerate(((-.15,.6,'Giallo'),(-.38,.55,'Celeste'),(-.62,.84,'Verde'))):
        persona(f.child(u-.1*i,-.78-.2*i,0.,180.+rng.uniform(-20.,20.)),rng,h,'fermo',tone)


# --- Villas and hotels on the avenue ---------------------------------------------------------

grande = 2.05                                      # the houses are drawn in smaller metres than the terrace


def arco(f, w, h, rise, frame, mat, glass=None, n=8, depth=.94):
    """An arched opening with a moulded reveal, springing at h. The sill is at zero."""
    line = [(-w*.5,0.)]+[(-w*.5*cos(pi*i/n),h+rise*sin(pi*i/n)) for i in range(n+1)]+[(w*.5,0.)]
    if glass:
        f.face([(x,-.011,z) for x,z in reversed(line)],glass)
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


def tetto(f, loop, z, slope, mat, gronda=.14, nervature=.036):
    """A hipped tile roof. Every side rises inwards at the same pitch."""
    lines = lati(loop)
    wide = [(-1e3,-1e3),(1e3,-1e3),(1e3,1e3),(-1e3,1e3)]
    for u,v,c in lines:
        wide = taglia(wide,-u,-v,gronda-c)
    for i,(u,v,c) in enumerate(lines):
        part = wide
        for j,(p,q,r) in enumerate(lines):
            if j != i:
                part = taglia(part,u-p,v-q,c-r)
        part = pulisci(part,.02)
        if len(part) < 3:
            continue
        top = [(x,d,z+slope*(u*x+v*d-c)) for x,d in part]
        f.face(top,mat)
        for (a,b),(p,q) in zip(zip(part,part[1:]+part[:1]),zip(top,top[1:]+top[:1])):
            x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
            t = u*x+v*d-c
            if any(j > i and abs(p1*x+q1*d-r1-t) < 1e-4 and abs(p1*a[0]+q1*a[1]-r1-u*a[0]-v*a[1]+c) < 1e-4 for j,(p1,q1,r1) in enumerate(lines)):
                f.tube((p[0],p[1],p[2]+.012),(q[0],q[1],q[2]+.012),nervature*grande,mat,n=7)
            elif abs(t+gronda) < 1e-3:
                f.face([(p[0],p[1],p[2]-.05),(q[0],q[1],q[2]-.05),q,p],'Vaso')
                f.face([(p[0],p[1],p[2]-.05),(p[0]+u*.2,p[1]+v*.2,p[2]-.05),(q[0]+u*.2,q[1]+v*.2,q[2]-.05),(q[0],q[1],q[2]-.05)],'Stucco')


def balaustra(f, a, b, z, h=.2, mat='Stucco', passo=.1, capi=(-1,1)):
    """A stone balustrade between two points of a frame, with a pier at the ends named."""
    n = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    g.box(0.,0.,.02,n,.07,.04,mat)
    g.box(0.,0.,h-.02,n,.08,.04,mat)
    m = max(2,round(n/passo))
    for i in range(1,m):
        tornio(g,[(.04,.022),(.35*h,.034),(.7*h,.016),(h-.04,.024)],mat,5,0.,False,n*(i/m-.5),0.)
    for s in capi:
        q = .1+.008*(s > 0)                                      # two meet in a corner
        g.box(s*n*.5,0.,h*.55,q,q,1.1*h+.008*(s > 0),mat)


def finestra(g, u, z, w, h, rng, testa=None, cornice='Stucco', tondo=False, persiana=None, caldo=False, davanzale=True, aperta=1.):
    """A window in a moulded frame, with louvred shutters where asked. testa is what crowns it: a hood or a pediment."""
    lastra = vetro(rng,caldo)
    e = min(.045,.18*w)
    if tondo:
        k = g.child(u,0.,z)
        arco(k,w,h-.5*w,.5*w,e,cornice,lastra,n=10)
        pannello(k,.035*w,-.018,h*.47,.016,h*.92,'Infisso')
        for t in (.3,.62):
            pannello(k,0.,-.019,h*t,w*.96,.014,'Infisso')
    else:
        g.box(u,-.004,z+h*.5,w+2*e,.042,h+2*e,cornice)
        pannello(g,u,-.027,z+h*.5,w,h,'Infisso')
        for s in (-1,1):
            pannello(g,u+s*w*.245,-.031,z+h*.2,w*.42,h*.33,lastra)
            pannello(g,u+s*w*.245,-.031,z+h*.55,w*.42,h*.31,lastra)
            pannello(g,u+s*w*.245,-.031,z+h*.86,w*.42,h*.22,lastra)
    if persiana:
        for s in (-1,1):
            q = w*.5
            g.box(u+s*(w*.5+e+.5*q),-.028,z+h*.48,q,.022,h*.98,persiana)
            for k in range(1,round(h/.045)):
                pannello(g,u+s*(w*.5+e+.5*q),-.0405,z+h*.98*k/round(h/.045)-.01,q*.8,.013,'Verde scuro')
    if davanzale:
        g.box(u,-.03,z-e-.012,w+3*e,.085,.032,cornice)
    top = z+h+e
    if testa:
        g.box(u,-.045,top+.02,w+3.4*e,.11,.036,cornice)
        if testa == 'timpano':
            r = w*.5+1.5*e
            g.prism([(u-r,top+.036),(u+r,top+.036),(u,top+.036+.55*r)],-.085,.08,cornice)


def tenda(g, u, z, w, tono, fondo=.34, giu=.17):
    """A striped awning."""
    n = max(3,round(w/.075))
    for i in range(n):
        a, b = u+w*(i/n-.5), u+w*((i+1)/n-.5)
        t = tono if i%2 else 'Smalto'
        g.face([(a,-fondo,z-giu),(b,-fondo,z-giu),(b,-.02,z),(a,-.02,z)],t)
        g.face([(a,-fondo,z-giu-.05),(b,-fondo,z-giu-.05),(b,-fondo,z-giu),(a,-fondo,z-giu)],t)
    for s in (-1,1):
        g.face([(u+s*w*.5,-.02,z),(u+s*w*.5,-fondo,z-giu),(u+s*w*.5,-.02,z-giu)][::s],tono)


def balcone(g, u, z, w, fondo=.24, pietra=True, mat='Stucco', fiori=None):
    g.box(u,-fondo*.5,z-.03,w,fondo+.04,.06,mat)
    for s in (-1,1):
        g.prism([(u+s*w*.38-.03,z-.17),(u+s*w*.38+.03,z-.17),(u+s*w*.38+.03,z-.06),(u+s*w*.38-.03,z-.06)],-.75*fondo,.75*fondo,mat)
    if pietra:
        balaustra(g,(u-w*.5+.04,-fondo),(u+w*.5-.04,-fondo),z,.24,mat,.085)
        for s in (-1,1):
            g.box(u+s*(w*.5-.04),-fondo*.5,z+.215,.05,fondo-.1,.035,mat)
    else:
        n = max(4,round(w/.055))
        g.box(u,-fondo,z+.23,w,.018,.018,'Ghisa')
        g.box(u,-fondo,z+.03,w,.014,.014,'Ghisa')
        for i in range(n+1):
            g.box(u+w*(i/n-.5),-fondo,z+.125,.011,.011,.2,'Ghisa')
        for s in (-1,1):
            g.box(u+s*w*.5,-fondo*.5,z+.23,.016,fondo,.016,'Ghisa')
            for i in range(1,4):
                g.box(u+s*w*.5,-fondo*i/4,z+.125,.011,.011,.2,'Ghisa')
    if fiori is not None:
        b = g.child(name='Terrace flowers • balconi')
        n = max(3,round(w/.12))
        for i in range(n):
            t = u+w*((i+.5)/n-.5)
            b.lump(t,-fondo-.03,z+.19,.065,.05,.05,'Oleandro %d'%(2+i%3),n=6,bands=3)
            b.lump(t+.012*(-1)**i,-fondo-.07,z+.22,.045,.036,.04,'Fiore %d'%fiori,n=6,bands=3)


def ordine(g, w, z, alt, assi, tipo, rng, cornice='Stucco', persiana=None, tende=None, salta=()):
    """One floor of a front: even openings of one kind."""
    passo = w/assi
    for i in range(assi):
        if i in salta:
            continue
        u = w*((i+.5)/assi-.5)
        if tipo == 'arcata':
            q = min(.62*passo,.6*alt)
            finestra(g,u,z+.03,q,.86*alt,rng,None,cornice,True,caldo=True,davanzale=False)
            g.box(u,-.03,z+.9*alt,.07,.07,.1,cornice)
        elif tipo == 'porta':
            q = min(.42*passo,.3)
            finestra(g,u,z+.03,q,.78*alt,rng,'mensola',cornice,persiana=persiana,caldo=True,davanzale=False)
            if tende:
                tenda(g,u,z+.86*alt,q+.36,tende)
        elif tipo == 'nobile':
            finestra(g,u,z+.2*alt,min(.36*passo,.28),.55*alt,rng,'timpano',cornice,persiana=persiana,caldo=True)
        elif tipo == 'piano':
            finestra(g,u,z+.2*alt,min(.34*passo,.26),.54*alt,rng,'mensola',cornice,persiana=persiana,caldo=i%2 == 0)
            if tende:
                tenda(g,u,z+.8*alt,min(.34*passo,.26)+.2,tende,.24,.15)
        elif tipo == 'semplice':
            finestra(g,u,z+.24*alt,min(.32*passo,.23),.52*alt,rng,None,cornice,persiana=persiana)
        elif tipo == 'attico':
            finestra(g,u,z+.3*alt,min(.3*passo,.22),.42*alt,rng,None,cornice,davanzale=False)


def bugne(g, w, z0, z1, mat='Stucco', alta=.84):
    """Corner stones. Two fronts that share a corner need different heights."""
    n = max(2,round((z1-z0)/.15))
    for s in (-1,1):
        for i in range(n):
            q = .19 if i%2 else .13
            g.box(s*(w*.5-q*.5+.012),-.006,z0+(z1-z0)*(i+.5)/n,q,.05,alta*(z1-z0)/n,mat)


def camino(f, x, d, z, h, mat='Calce'):
    f.box(x,d,z+h*.5,.2,.17,h,mat)
    f.box(x,d,z+h+.02,.26,.23,.05,'Stucco')
    f.box(x,d,z+h+.1,.15,.13,.11,'Ombra')
    f.box(x,d,z+h+.17,.24,.21,.035,'Vaso')


def quote(livelli):
    """Heights of the floors above the ground."""
    out = [0.]
    for _,alt in livelli:
        out.append(out[-1]+alt)
    return out


def casa(f, loop, livelli, rng, muri, *, base='Bugnato chiaro', cornice='Stucco', gronda=(.13,.15), sopra=None, pendenza=.42, assi=(3,3), persiana='Persiana', tende=None, angoli=True, salta=None):
    """Walls, floors of windows, string courses and the roof over a counterclockwise outline that starts with its front."""
    z = quote(livelli)
    alto = z[-1]
    prisma(f,anello(loop,.034),-.2,.13,'Travertino scuro')
    prisma(f,loop,.12,z[1],base)
    prisma(f,loop,z[1],alto,muri)
    for k in (0,1,3):
        g, w = parete(f,loop[k],loop[(k+1)%4])
        for i,((tipo,alt),h) in enumerate(zip(livelli,z)):
            ordine(g,w-.2,h+(.1 if not i else 0.),alt-(.1 if not i else 0.),assi[k%2],tipo,rng,cornice,persiana,tende if k == 0 else None,(salta or {}).get((k,i),()))
            if h:
                g.box(0.,-.018,h,w+.05,.075,.05 if k == 0 else .04,cornice)
        if angoli:
            bugne(g,w,z[1]+.05,alto-gronda[0],cornice,.84 if k == 0 else .78)
    cornicione(f,loop,alto,cornice,*gronda)
    if sopra:
        tetto(f,loop,alto+.02+pendenza*(gronda[1]+.07),pendenza,sopra,gronda[1]+.07)
    else:
        f.face([(*p,alto+.02) for p in anello(loop,-.11)],'Cotto chiaro')
        for a,b in zip(loop,loop[1:]+loop[:1]):
            balaustra(f,a,b,alto+.012,.23,cornice)
    return alto


def altana(f, x, d, z, w, muri, tegola, h=.74):
    """A look-out room on the roof with arches on all sides under a tiled roof."""
    k = f.child(x,d,z)
    loop = rettangolo(w,w,0.,-w*.5)
    prisma(k,loop,-.5,h,muri)
    for i in range(4):
        g = k.child(0.,0.,0.,90.*i).child(0.,-w*.5)
        for s in (-1,0,1):
            arco(g.child(s*w*.29,0.,.2),.2*w,h*.42,.1*w,.028,'Stucco',vetri[(5,3,5,4)[i]],n=8)
        g.box(0.,-.012,.17,w+.02,.05,.04,'Stucco')
    cornicione(k,loop,h,'Stucco',.12,.1)
    tetto(k,loop,h+.09,.5,tegola,.16)


def loggia(g, u, z, w, n, h, mat='Stucco', fondo=.3):
    """A balcony on brackets under a row of arches on slender columns."""
    balcone(g,u,z,w,fondo,True,mat)
    passo = w/n
    for i in range(n):
        arco(g.child(u+w*((i+.5)/n-.5),-.012,z),passo*.8,h*.62,passo*.4,.035,mat,vetri[(4,3,5)[i%3]],n=10)
    for i in range(n+1):
        x = u+(w-.06)*(i/n-.5)
        g.tube((x,-.06,z),(x,-.06,z+.62*h),.024*grande,mat,n=8)
        g.box(x,-.06,z+.64*h,.08,.09,.04,mat)


def terrazzino(f, x, d, w, l, rng):
    """A raised garden terrace before a house with steps, a balustrade and pots."""
    f.box(x,d-.5*l,.055,w,l,.13,'Travertino')
    for s in (-1,1):
        balaustra(f,(x+s*.24*w,d-l+.05) if s > 0 else (x-.5*w+.05,d-l+.05),(x+.5*w-.05,d-l+.05) if s > 0 else (x-.24*w,d-l+.05),.12,.21,'Stucco',.09)
        balaustra(f,(x+s*(.5*w-.05),d-l+.1),(x+s*(.5*w-.05),d-.06),.12,.206,'Stucco',.09,())
        vaso(f.child(x+s*.2*w,d-l-.09,0.),.085,rng,'Fiore %d'%rng.choice((0,2,4)))
    for i in range(2):
        f.box(x,d-l-.06-.1*i,.035-.02*i+.01,.4*w-.02*i,.13+.1*i,.07-.035*i,'Travertino')


def villa_crema(rng):
    """Cream walls, green shutters, a loggia over the garden door and a look-out on the roof."""
    f = ridotto(Frame('Villa crema',-6.05,-47.5,0.,2.),grande)
    w, l = 2.62, 2.4
    loop = rettangolo(w,l)
    piani = (('porta',.7),('piano',.66),('attico',.28))
    alto = casa(f,loop,piani,rng,'Intonaco crema',sopra=coppi[0],assi=(5,3),salta={(0,1):(1,2,3),(0,0):(2,)})
    g, _ = parete(f,loop[0],loop[1])
    arco(g.child(0.,0.,.1),.34,.36,.17,.045,'Stucco',vetri[5],n=10)
    pannello(g.child(0.,0.,.1),.013,-.02,.25,.018,.5,'Infisso')
    loggia(g,0.,.72,1.24,3,.6)
    altana(f,0.,1.32,alto+.36,.86,'Intonaco crema',coppi[0],.62)
    for x,d in ((-.72,.9),(.82,1.62)):
        camino(f,x,d,alto+.16,.4)
    terrazzino(f,0.,0.,2.2,.62,rng)
    luce(f,'Villa crema • loggia',(0.,-.42,1.12),26.,.2,'ffc27c')


def villa_rosa(rng):
    """Pink walls and a corner tower with a pointed tile roof and three arches a side."""
    f = ridotto(Frame('Villa rosa',6.3,-47.5,0.,-3.),grande)
    w, l = 2.6, 2.4
    loop = rettangolo(w,l)
    piani = (('porta',.68),('piano',.66),('attico',.22))
    alto = casa(f,loop,piani,rng,'Intonaco rosa',base='Intonaco rosa',sopra=coppi[1],assi=(4,3),salta={(0,0):(2,3),(0,1):(2,3),(0,2):(2,3),(1,0):(0,),(1,1):(0,)})
    x = .5*w-.42
    torre = rettangolo(.98,.98,x+.05,-.14)
    prisma(f,torre,-.2,.12,'Travertino scuro')
    prisma(f,torre,.12,2.24,'Intonaco rosa')
    for i in range(4):
        a, b = torre[i], torre[(i+1)%4]
        g, q = parete(f,a,b)
        if i in (0,1,3):
            bugne(g,q,.14,2.1,'Stucco',.88 if i == 0 else .81)
        if i in (0,1):
            finestra(g,0.,.14,.27,.44,rng,'mensola','Stucco',persiana='Persiana',caldo=True,davanzale=False)
            finestra(g,0.,.82,.26,.4,rng,'timpano','Stucco',persiana='Persiana',caldo=True)
        for z in (.69,1.35):
            g.box(0.,-.02,z,q+.05,.08,.062+.01*(i%2),'Stucco')
        g.box(0.,-.012,1.52,q+.02,.05,.04+.01*(i%2),'Stucco')
        for s in (-1,0,1):
            arco(g.child(s*.26,0.,1.55),.18,.3,.09,.03,'Stucco',vetri[(5,3,4,5)[i]],n=8)
    cornicione(f,torre,2.24,'Stucco',.14,.12)
    tetto(f,torre,2.44,1.05,coppi[1],.18)
    f.tube((x+.05,.35,2.7),(x+.05,.35,3.02),.012*grande,'Ghisa',.004*grande,n=5)
    g, _ = parete(f,loop[0],loop[1])
    balcone(g,-.62,.72,1.06,.26,False,'Stucco',0)
    for x_,d in ((-.7,1.),(.1,1.75)):
        camino(f,x_,d,alto+.14,.38,'Intonaco rosa')
    terrazzino(f,-.42,0.,1.6,.56,rng)
    luce(f,'Villa rosa • ingresso',(-.3,-.4,.62),20.,.2,'ffc27c')


def albergo(rng):
    """The hotel: three floors with awnings, balconies, and a roof terrace with parasols."""
    f = ridotto(Frame('Albergo',-15.9,-51.2,0.,9.),grande)
    w, l = 3.7, 2.5
    loop = rettangolo(w,l)
    piani = (('arcata',.76),('nobile',.68),('piano',.6))
    alto = casa(f,loop,piani,rng,'Intonaco avorio',base='Bugnato chiaro',assi=(7,4),persiana=None,gronda=(.17,.17))
    g, _ = parete(f,loop[0],loop[1])
    for i in range(7):
        u = 3.5*((i+.5)/7-.5)
        balcone(g,u,1.45,.44,.17,False,'Stucco',(0,2,1,3)[i%4])
        tenda(g,u,1.98,.4,'Giallo',.26,.15)
        if i in (1,3,5):
            balcone(g,u,.78,.56,.2,True)
    fastigio(g,1.2,alto+.02,.5,'Intonaco avorio')
    tetti = f.child(0.,0.,alto+.03)
    for u,v,tela in ((-1.35,.55,'Giallo'),(-.75,.8,'Arancio'),(-.15,.5,'Giallo'),(.6,.75,'Arancio'),(1.3,.5,'Giallo'),(-1.1,1.6,'Arancio'),(.2,1.7,'Giallo'),(1.1,1.6,'Arancio')):
        q = tetti.child(u,v,0.,rng.uniform(0.,60.))
        q.tube((0.,0.,0.),(0.,0.,.5),.009*grande,'Legno',n=5)
        for i in range(8):
            a, b = 2*pi*i/8, 2*pi*(i+1)/8
            q.face([(.3*cos(a),.3*sin(a),.44),(.3*cos(b),.3*sin(b),.44),(0.,0.,.55)],tela if i%2 else 'Smalto')
        q.tube((0.,0.,.16),(0.,0.,.175),.11*grande,'Smalto',n=10)
    k = tetti.child(1.2,2.05)
    prisma(k,rettangolo(.9,.6,0.,-.3),0.,.42,'Intonaco avorio')
    cornicione(k,rettangolo(.9,.6,0.,-.3),.46,'Stucco',.08,.07)
    luce(f,'Albergo • ingresso',(0.,-.5,.6),30.,.3,'ffcb8a')
    luce(f,'Albergo • terrazza',(0.,.9,alto+.62),24.,.3,'ffcb8a')


def fastigio(g, w, z, h, mat, cornice='Stucco'):
    """The raised middle of a parapet in the taste of 1900."""
    line = [(-w*.5,z),(w*.5,z),(w*.5,z+.42*h),(w*.34,z+.5*h),(w*.24,z+.86*h),(0.,z+h),(-w*.24,z+.86*h),(-w*.34,z+.5*h),(-w*.5,z+.42*h)]
    g.prism(line,-.02,.13,mat)
    for (a,b),(c,e) in zip(line[2:],line[3:]):
        g.tube((a,.04,b),(c,.04,e),.035*grande,cornice,n=6)
    g.tube((0.,.0,z+.5*h),(0.,-.05,z+.5*h),.15*h*grande,cornice,n=16)
    g.tube((0.,-.04,z+.5*h),(0.,-.06,z+.5*h),.11*h*grande,'Celeste',n=16)


def villa_paglia(rng):
    """A straw-coloured house with a look-out, at the right."""
    f = ridotto(Frame('Villa paglia',15.3,-49.,0.,-9.),grande)
    w, l = 2.5, 2.3
    loop = rettangolo(w,l)
    piani = (('arcata',.7),('piano',.64),('semplice',.5))
    alto = casa(f,loop,piani,rng,'Intonaco paglia',sopra=coppi[2],assi=(4,3),salta={(0,1):()})
    g, _ = parete(f,loop[0],loop[1])
    balcone(g,0.,.72,1.3,.24,False,'Stucco',2)
    altana(f,.3,1.3,alto+.34,.74,'Intonaco paglia',coppi[2],.54)
    camino(f,-.7,1.,alto+.16,.4)
    luce(f,'Villa paglia • ingresso',(0.,-.4,.6),20.,.2,'ffc27c')


def villa_pesca(rng):
    """Houses beyond the edges of the picture at rest, for the tilted view."""
    for name,x,d,turn,muri,tegola,piani in (('Villa pesca',23.6,-52.6,-16.,'Intonaco pesca',coppi[0],(('porta',.7),('piano',.64))),
                                            ('Villa perla',-26.2,-56.4,20.,'Intonaco perla',coppi[1],(('porta',.7),('piano',.64),('attico',.3)))):
        f = ridotto(Frame(name,x,d,0.,turn),grande)
        loop = rettangolo(2.6,2.3)
        alto = casa(f,loop,piani,rng,muri,sopra=tegola,assi=(4,3))
        camino(f,-.6,1.1,alto+.2,.4)


# --- Life on the avenue, in the gardens and on the terrace -------------------------------------

vernici = 'Smalto','Zinco','Rosso','Blu','Celeste','Giallo','Blu notte','Smalto','Verde'


def lungo_strada(x, r):
    """A point r metres from the middle of the avenue near an x, with the direction of the road."""
    p = min(strada,key=lambda q: abs(q[0]-x))
    return *accanto(p,r), degrees(p[2])


def traffico(rng):
    """Cars and a bus, cyclists, lamps along both pavements and people walking there."""
    a, b, l = Frame('Automobili'), Frame('Ciclisti del viale'), Frame('Lampioni del viale')
    for i,(x,lane) in enumerate(((-20.4,1.06),(-14.4,-1.06),(-8.2,1.06),(-3.6,-1.06),(3.9,1.06),(6.4,-1.06),(13.4,-1.06),(17.8,1.06),(22.6,-1.06),(-25.6,-1.06),(27.,1.06))):
        u, d, turn = lungo_strada(x,lane)
        auto(a.child(u,d,.012,turn+(0. if lane > 0 else 180.)),1.8,vernici[i%len(vernici)],i%5 == 3)
    u, d, turn = lungo_strada(10.2,1.02)
    autobus(Frame('Autobus',u,d,.012,turn),4.3,'Arancio')
    for i,(d,side) in enumerate(((-38.6,.86),(-41.2,.86),(-44.2,.86),(-39.8,-.86),(-46.6,-.86),(-49.4,.86))):
        way = degrees(atan2(-1.,via_x(d-.5)-via_x(d+.5)))
        auto(a.child(via_x(d)+side,d,.012,way),1.7,vernici[(3*i+1)%len(vernici)],i == 4)
    for i,(x,r) in enumerate(((-17.8,-2.75),(-10.6,-3.),(2.2,-2.8),(5.1,-3.1),(15.4,-2.9),(-22.6,-2.9))):
        u, d, turn = lungo_strada(x,r)
        ciclista(b.child(u,d,.0,turn+180.*(i%2)),.9,rng.choice(panni),rng)
    for i,x in enumerate((-24.,-17.4,-11.,-4.4,4.2,10.8,17.4,24.)):
        u, d, turn = lungo_strada(x,-3.75)
        candelabro(l.child(u,d,0.,turn),2.5,1,abs(x) < 20.,46.)
    for i,x in enumerate((-20.6,-12.6,12.4,20.6)):
        u, d, turn = lungo_strada(x,3.45)
        candelabro(l.child(u,d,0.,turn),2.3,1,abs(x) < 20.,32.)
    for d,side,on in ((-39.4,-1.9,1),(-45.4,1.9,1),(-51.6,-1.9,0)):
        candelabro(l.child(via_x(d)+side,d),2.5,1,on,32.)
    g = Frame('Gente sul viale')
    for r0,r1,x0,x1,n in ((-3.6,-2.4,-22.,22.,24),(2.5,3.3,-20.,-3.,6),(2.5,3.3,4.,20.,6)):
        for _ in range(n):
            x = rng.uniform(x0,x1)
            u, d, turn = lungo_strada(x,rng.uniform(r0,r1))
            way = turn+rng.choice((90.,-90.))+rng.uniform(-16.,16.)
            for k in range(rng.choice((1,1,2,2,3))):
                persona(g.child(u+.3*k,d+rng.uniform(-.1,.1),0.,way+rng.uniform(-8.,8.)),rng,.76 if k < 2 else .5)
    for i,(dx,r) in enumerate(((-.35,-.9),(.3,-.4),(.1,1.2),(-.5,1.5))):
        u, d, turn = lungo_strada(-.15+dx,r)
        persona(g.child(u,d,.012,180.*(i%2)),rng,.76)
    for d,side in ((-37.6,1.65),(-42.6,-1.65),(-43.2,-1.6),(-48.,1.65)):
        persona(g.child(via_x(d)+side,d,0.,rng.choice((0.,180.))),rng,.72)


def vita_dei_giardini(rng):
    """Benches, lamps and people on the gravel walks."""
    b, l, g = Frame('Panchine dei giardini'), Frame('Lampioni dei giardini'), Frame('Gente nei giardini')
    for i in range(8):                                                                     # benches round the fountain
        a = 2*pi*(i+.5)/8
        x, d = fontana[0]+2.72*cos(a), fontana[1]+2.72*sin(a)
        q = b.child(x,d,.043,degrees(a)-90.)
        panchina(q)
        for u in rng.sample((-.3,0.,.3),rng.choice((0,1,1,2))):
            seduto(q.child(u,0.,0.),rng,.78,.25)
    for i,(line,w,z) in enumerate(sentieri[2:]):
        n = len(line)
        last = -9.
        for k in range(6,n-6):
            s = .3*k
            if s-last < 2.9:
                continue
            side = 1 if round(s)%2 else -1
            p = accanto(line[k],side*(.5*w+.32))
            if sul_sentiero(*p,.25,i+2) or not nel_verde(*p,.5):
                continue
            turn = degrees(line[k][2])
            if round(s/2.9)%2:
                q = b.child(*p,0.,turn+(0. if side < 0 else 180.))
                panchina(q)
                for u in rng.sample((-.28,.05,.32),rng.choice((0,1,2))):
                    seduto(q.child(u,0.,0.),rng,.78,.25)
            else:
                candelabro(l.child(*p,0.,turn),2.05,1,abs(p[0]) < 21.,30.)
            last = s
        for _ in range(max(2,round(n*.3/2.6))):
            k = rng.randrange(3,n-3)
            u, d = accanto(line[k],rng.uniform(-.3,.3)*w)
            way = degrees(line[k][2])+rng.choice((90.,-90.))
            for j in range(rng.choice((1,2,2))):
                persona(g.child(u+.28*j*cos(radians(way)),d+.28*j*sin(radians(way)),z,way+rng.uniform(-10.,10.)),rng,.8)
    for _ in range(9):
        a, r = rng.uniform(0.,2*pi), rng.uniform(2.05,2.35)
        persona(g.child(fontana[0]+r*cos(a),fontana[1]+r*sin(a),.043,rng.uniform(0.,360.)),rng,rng.choice((.8,.8,.5)),rng.choice(('cammina','fermo')))


def sulla_terrazza(x, d, margine=.9):
    """Whether someone can stand here on the chequered floor."""
    if not float(bordo(x))+.7 < d or min(hypot(x-p[0],d-p[1]) for p in muro[::2]) < margine or d > float(riva(x)):
        return False
    t = radians(acquario[2])
    u, v = (x-acquario[0])*cos(t)+(d-acquario[1])*sin(t), (d-acquario[1])*cos(t)-(x-acquario[0])*sin(t)
    if -4.1 < u < 3.8 and -.9 < v < 6.:
        return False
    return hypot(x-palco[0],d-palco[1]) > 4.7 and hypot(x-2.4,d+14.4) > 1.7


def gente_della_terrazza(rng):
    """The evening stroll: couples, families with prams, children on bicycles, dogs, and people leaning on the balustrade."""
    g, w = Frame('Gente sulla terrazza'), Frame('Bambini in bicicletta')
    preso = []
    def posto(x0, x1, r, tries=60):
        for _ in range(tries):
            x = rng.uniform(x0,x1)
            d = rng.uniform(float(bordo(x))+.8,float(riva(x))-1.)
            if sulla_terrazza(x,d) and all(hypot(x-a,d-b) > r+q for a,b,q in preso):
                preso.append((x,d,r))
                return x, d
        return None
    for i in range(6):                                                                     # children on bicycles
        p = posto(-9. if i < 4 else -22.,10. if i < 4 else 22.,1.)
        if p:
            ciclista(w.child(*p,0.,rng.uniform(0.,360.)),rng.choice((.72,.8,.95)),rng.choice(panni),rng)
    for i in range(66):
        x0, x1 = ((-9.5,10.5),(-9.5,10.5),(-9.5,10.5),(-22.,-9.),(10.,24.))[i%5]
        p = posto(x0,x1,.6)
        if not p:
            continue
        way = rng.uniform(0.,360.)
        side = cos(radians(way)), sin(radians(way))
        kind = i%8
        if kind == 5:
            passeggino(w.child(p[0]+.4*sin(radians(way)),p[1]-.4*cos(radians(way)),0.,way),.52,rng.choice(('Blu notte','Rosso','Turchese','Lavanda')))
            persona(g.child(*p,0.,way),rng,.86)
        elif kind == 7:
            persona(g.child(*p,0.,way),rng,.86)
            q = p[0]+.55*side[0]-.1, p[1]+.55*side[1]
            cane(w.child(*q,0.,way-90.),.46,rng.choice(('Cotto chiaro','Smalto','Porta','Nero')))
            g.tube((p[0]+.12*side[0],p[1]+.12*side[1],.4),(q[0],q[1],.2),.006,'Rosso',n=3)
        else:
            alto = [(.86,.86),(.86,),(.9,.84,.5),(.86,.84),(.88,),(.86,),(.86,.82,.56,.48),(.86,)][kind]
            fermi = 'fermo' if rng.random() < .25 else 'cammina'
            for k,h in enumerate(alto):
                off = .3*(k-(len(alto)-1)*.5)
                persona(g.child(p[0]+off*side[0],p[1]+off*side[1],0.,way+rng.uniform(-9.,9.)),rng,h,fermi)
    line = [p for p in curva(costa,.2) if abs(p[0]) < 24. and not dietro_l_acquario(p[0])]
    last = -9
    for i,p in enumerate(line):                                                            # at the balustrade, looking out to sea
        if i-last > rng.randint(7,22):
            x, d = accanto(p,.62)
            if hypot(x-palco[0],d-palco[1]) > 4.65:
                appoggiato(g.child(x,d,0.,degrees(p[2])+180.+rng.uniform(-9.,9.)),rng,.86)
            last = i
    for i,(a,h) in enumerate(((-160.,.86),(-151.,.84),(-128.,.86),(-60.,.5),(-54.,.86),(-33.,.84),(-20.,.86),(-14.,.84))):   # listeners at the steps
        r = 4.62 if i%3 else 4.9
        persona(g.child(palco[0]+r*cos(radians(a)),palco[1]+r*sin(radians(a)),0.,a+90.+180.),rng,h,'fermo')


def pergola(f, w, l, h, rng, fiore):
    """A wooden pergola with a climber and a table below it."""
    for x in (-w*.5,w*.5):
        for d in (-l*.5,l*.5):
            f.box(x,d,.5*h,.09,.09,h,'Legno')
        f.box(x,0.,h+.03,.09,l+.2,.08,'Legno')
    n = round(l/.2)
    for i in range(n):
        f.box(0.,l*((i+.5)/n-.5),h+.1,w+.3,.05,.05,'Tavolato')
    g = f.child(name='Bougainvillea • giardini')
    tone = [f'Fiore {i}' for i in range(4)]
    for i in range(9):
        g.spray(rng.uniform(-.5,.5)*w,l*rng.uniform(-.5,.5),h+rng.uniform(.08,.22),.34,.34,.24,tone[fiore],rng,n=6,shades=tone)
    for i in range(3):
        g.spray(-.5*w,l*rng.uniform(-.5,.5),h*rng.uniform(.35,.8),.24,.24,.3,'Oleandro 3',rng,n=6)


def giardini_delle_ville(rng):
    """Hedges, gravel, palms and pines, pergolas and washing round the houses."""
    h, k, f, v = Frame('Clipped hedges • ville'), Frame('Muretti delle ville'), Frame('Alberi delle ville'), Frame('Giardini delle ville')
    def recinto(points, alto=.44):
        cordone(h,points,.42,.2,.2+alto,'Siepe')
        cordone(k,points,.3,-.02,.21,'Intonaco avorio')
    l, r = via_x(-40.)-2.1, via_x(-40.)+2.1
    for a,b in ((-26.,l-.5),(r+.5,26.)):                                                       # along the avenue
        recinto([(x,d-.36) for x,d in tratto(strada,3.7,a,b)[::3]])
    for w in (-2.45,2.45):                                                                    # and down the side street, with gates
        for d0,d1 in ((-36.5,-47.6),(-49.4,-66.)):
            recinto([(via_x(d)+w,d) for d in np.linspace(d0,d1,16).tolist()])
        for d in (-47.7,-49.3):
            k.box(via_x(d)+w,d,.5,.36,.36,1.04,'Intonaco avorio')
            k.box(via_x(d)+w,d,1.05,.46,.46,.08,'Stucco')
            k.lump(via_x(d)+w,d,1.2,.13,.13,.13,'Stucco',n=10,bands=6)
    for x,d0,d1 in ((-10.9,-38.,-66.),(11.7,-37.,-66.)):
        recinto([(x,d) for d in np.linspace(d0,d1,14).tolist()],.7)
    # Gravel from the gates to the front steps.
    for points,w in (([(-1.6,-48.5),(-3.4,-48.9),(-6.,-49.5),(-8.8,-49.6)],1.7),([(3.1,-48.5),(4.4,-49.1),(6.4,-49.5),(9.4,-49.4)],1.7),([(-19.8,-55.2),(-15.2,-54.2),(-11.8,-53.4)],1.9),([(12.4,-51.6),(15.2,-51.2),(18.8,-51.8)],1.6)):
        line = curva(points,.4)
        piano('Gravel',[accanto(p,.5*w) for p in line]+[accanto(p,-.5*w) for p in line][::-1],'Ghiaia',.035)
        for s in (-1,1):
            cordone(k,[accanto(p,s*(.5*w+.03)) for p in line],.075,-.02,.075,'Cordolo')
    for x,d,alto in ((-10.2,-44.4,4.6),(-9.9,-52.6,4.2),(10.6,-44.2,4.7),(10.9,-51.8,4.1),(-21.6,-45.6,4.8),(19.8,-46.4,4.7),(20.2,-55.4,4.2),(-3.2,-54.6,3.5),(-24.6,-49.4,4.6),(26.,-47.6,4.5)):
        pino(f.child(x,d,0.,rng.uniform(0.,90.)),alto,rng)
    for x,d,alto in ((-9.6,-39.6,4.2),(-2.7,-39.4,3.9),(3.9,-39.2,4.),(9.9,-39.4,4.3),(12.9,-41.,4.4),(-12.6,-43.4,4.4),(18.6,-43.8,4.4),(-19.4,-45.,4.3),(-2.9,-46.4,3.2),(3.3,-46.2,3.2)):
        palma(f.child(x,d),alto,rng,.9)
    for x,d,r_,tone in ((-9.7,-47.6,.62,0),(-8.4,-51.6,.6,1),(-4.,-51.8,.6,3),(-2.8,-51.,.55,2),(2.9,-51.2,.55,0),(4.6,-52.,.6,1),(8.6,-51.8,.62,3),(10.6,-48.,.6,0),(12.6,-47.4,.6,2),(18.7,-49.4,.6,1),(12.8,-53.6,.6,0),
                        (-11.6,-51.4,.6,1),(-20.9,-53.6,.6,0),(-13.2,-55.8,.58,3),(-17.,-56.6,.6,2),(17.4,-54.,.6,1),(-9.2,-41.8,.6,0),(3.2,-42.4,.6,1),(-2.2,-42.6,.58,3),(10.4,-41.8,.6,2),(-11.7,-46.6,.6,0)):
        oleandro(f.child(x,d,-.02),r_,rng,tone)
    pergola(v.child(-8.9,-51.4,0.,4.),1.5,1.7,1.25,rng,0)
    q = v.child(-8.9,-51.4)
    tavolino(q,rng,4,3)
    q = v.child(9.4,-51.2)
    tavolino(q,rng,3,2)
    ombrellone(q,.8,'Celeste',1.2)
    stendi = v.child(5.2,-53.6,0.,6.)
    for s in (-1,1):
        stendi.tube((s*1.2,0.,0.),(s*1.2,0.,1.),.025,'Ghisa',n=5)
    stendi.line([(-1.2,0.,.98),(0.,0.,.9),(1.2,0.,.98)],.01,'Ghisa',n=3)
    for i in range(7):
        x = -1.+.33*i
        z = .9+.07*abs(x)
        stendi.face([(x-.13,0.,z),(x-.13,-.04,z-rng.uniform(.3,.55)),(x+.13,.03,z-.45),(x+.13,0.,z)],rng.choice(('Smalto','Smalto','Celeste','Rosa','Giallo','Rosso')))
    g = Frame('Gente alle ville')
    for x,d,way in ((-6.6,-49.6,40.),(-3.8,-49.,100.),(6.,-49.6,-60.),(7.2,-49.5,130.),(-15.2,-54.,20.),(-14.7,-54.2,200.),(-17.6,-54.8,90.),(15.8,-51.4,-30.)):
        persona(g.child(x,d,.035,way),rng,.72)


# --- The bathing platform -------------------------------------------------------------------

def bagni(rng):
    """Bathing cabins and parasols on a deck over the rocks, as the city's old seaside baths have them."""
    x, d = -19.6,.9
    z0 = float(cala(d))
    f = Frame('Bagni',x,d,z0,14.)
    w, l, z = 7.6, 3.4, .72
    for i in range(7):
        for j in range(3):
            f.tube((w*(i/6-.5)*.96,l*(j/2-.5)*.92,-1.),(w*(i/6-.5)*.96,l*(j/2-.5)*.92,z),.085,'Legno',n=7)
    f.box(0.,0.,z,w,l,.1,'Tavolato')
    for i in range(1,24):
        f.box(w*(i/24-.5),0.,z+.052,.02,l,.004,'Legno')
    f.box(0.,-.5*l-.02,z-.06,w+.04,.05,.2,'Smalto')
    # A gangway down from the terrace.
    ponte = Frame('Bagni • passerella')
    a, b = mondo(f,1.6,-.5*l), (-17.3,-6.55)
    g, q = parete(ponte,a,b)
    zs = lambda t: z0+z+.04+t*(.07-z0-z)
    for i in range(14):
        t, u = i/14, (i+1)/14
        ponte.face([(a[0]+(b[0]-a[0])*r+s*.42,a[1]+(b[1]-a[1])*r,zs(r)) for r,s in ((t,-1),(u,-1),(u,1),(t,1))],'Tavolato')
    for s in (-1,1):
        for i in range(8):
            t = i/7
            p = a[0]+(b[0]-a[0])*t+s*.42, a[1]+(b[1]-a[1])*t
            ponte.tube((*p,zs(t)-.05),(*p,zs(t)+.46),.024,'Smalto',n=5)
            if i%3 == 1:
                ponte.tube((*p,-2.),(*p,zs(t)),.06,'Legno',n=6)
        for h in (.24,.45):
            ponte.tube((a[0]+s*.42,a[1],zs(0.)+h),(b[0]+s*.42,b[1],zs(1.)+h),.018,'Smalto',n=5)
        ponte.face([(a[0]+s*.42,a[1],zs(0.)-.12),(b[0]+s*.42,b[1],zs(1.)-.12),(b[0]+s*.42,b[1],zs(1.)),(a[0]+s*.42,a[1],zs(0.))][::-s],'Legno')
    tinte = 'Celeste','Smalto','Giallo','Smalto','Rosa','Smalto','Turchese','Smalto','Rosso','Smalto','Celeste'
    n = 10
    for i in range(n):
        g = f.child(w*((i+.5)/n-.5)*.97,l*.5-.55,z+.05)
        q, h = w/n*.9, .98
        g.box(0.,0.,.5*h,q,.8,h,tinte[i%len(tinte)])
        for k in range(1,5):
            pannello(g,q*(k/5-.5),-.404,.5*h,.014,h,'Smalto' if i%2 == 0 else 'Celeste')
        g.box(0.,-.4,.36,.52*q,.03,.7,'Smalto' if i%2 == 0 else 'Celeste')
        g.prism([(-.5*q-.05,h),(.5*q+.05,h),(0.,h+.3)],-.45,.95,'Smalto')
        g.prism([(-.5*q-.08,h+.01),(0.,h+.32),(0.,h+.37),(-.5*q-.08,h+.06)],-.5,1.05,'Blu' if i%2 == 0 else 'Smalto')
        g.prism([(.5*q+.08,h+.01),(.5*q+.08,h+.06),(0.,h+.37),(0.,h+.32)],-.5,1.05,'Blu' if i%2 == 0 else 'Smalto')
    for i,(u,v,tela) in enumerate(((-3.1,-1.1,'Blu'),(-2.1,-.5,'Giallo'),(-1.1,-1.15,'Rosso'),(-.1,-.5,'Blu'),(.9,-1.15,'Giallo'),(1.9,-.5,'Rosso'),(2.9,-1.1,'Blu'))):
        ombrellone(f.child(u,v,z+.05,20.*i),.56,tela,.92)
        g = f.child(u+.34,v-.12,z+.05,rng.uniform(-14.,14.))
        g.box(0.,-.08,.13,.3,.62,.035,rng.choice(('Rosso','Blu','Giallo','Smalto')))
        g.beam((0.,.22,.14),(0.,.42,.34),.3,.03,'Smalto')
        for a in (-.12,.12):
            for b in (-.34,.16):
                g.box(a,b,.06,.025,.025,.12,'Smalto')
        if i%2:
            seduto(g.child(0.,.06,0.),rng,.78,.14)
    f.tube((-.5*w+.2,-.5*l+.2,z),(-.5*w+.2,-.5*l+.2,z+2.6),.03,'Smalto',.018,n=6)
    tricolour('Bandiere • bagni',*mondo(f,-.5*w+.2,-.5*l+.2),f.p(0.,0.,z+2.56).z,.78,('3a8560','fcf9f1','c63b30'),.2,vertical=True)
    file_ = [(-.5*w+.1,-.5*l+.1),(-.17*w,-.5*l+.1),(.17*w,-.5*l+.1),(.5*w-.1,-.5*l+.1),(.5*w-.1,.12*l)]
    for a,b in file_:                                                                      # a chain of lights on poles
        f.tube((a,b,z),(a,b,z+1.5),.025,'Smalto',n=5)
    for (a,b),(c,e) in zip(file_,file_[1:]):
        filo = [(a+(c-a)*t/8,b+(e-b)*t/8,z+1.48-.26*sin(pi*t/8)) for t in range(9)]
        f.line(filo,.008,'Nero',n=3)
        for q in filo[1:-1]:
            f.lump(q[0],q[1],q[2]-.05,.042,.042,.05,'Lampadina',n=6,bands=3)
    luce(f,'Bagni • luce',(0.,-1.4,z+1.5),40.,.3,'ffc884')


# --- Horizon ---------------------------------------------------------------------------------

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


def isole():
    """Capraia far out on the left, Gorgona steep and small nearly straight ahead, and a breath of Corsica behind Capraia."""
    zero = lambda u: 0.
    bd.mountains('Corsica',[(-31.,1.3),(-28.,1.55),(-25.6,1.3),(-23.4,1.62),(-21.,1.3),(-18.6,1.38),(-16.4,1.),(-14.2,.86),(-12.2,.5),(-10.6,.28),(-9.6,.06),(-9.2,-.2),(31.,-.4)],200.,orizzonte,
                 haze=.87,sky=.25,rugged=.5,rock=('6f7488','5b6076'),cover=('6b7a86','7d8a92'),seed=12,skirt=zero,detail=.7)
    tronca('Corsica',lambda u: u > -9.3)
    bd.mountains('Capraia',[(-31.,-.4),(-18.9,-.2),(-18.4,.1),(-17.8,.36),(-17.,.52),(-16.2,.66),(-15.2,.94),(-14.5,.98),(-13.8,.84),(-13.1,.9),(-12.4,.7),(-11.7,.44),(-11.,.34),(-10.5,.1),(-10.2,-.2),(31.,-.4)],176.,orizzonte,
                 haze=.52,sky=.1,rugged=.55,rock=('7d7270','5d5560'),cover=('62785f','7f8c69'),seed=5,skirt=zero,detail=.9)
    tronca('Capraia',lambda u: u < -18.7 or u > -10.3)
    bd.mountains('Gorgona',[(-31.,-.4),(-8.35,-.2),(-8.2,.12),(-7.96,.32),(-7.7,.52),(-7.42,.58),(-7.18,.8),(-6.96,1.),(-6.74,1.08),(-6.54,1.02),(-6.34,1.05),(-6.1,.86),(-5.86,.62),(-5.6,.54),(-5.34,.32),(-5.12,.12),(-4.95,-.2),(31.,-.4)],150.,orizzonte,
                 haze=.35,sky=.05,rugged=1.,rock=('97836e','6a5a58'),cover=('3f6242','6a8650'),treeline=1.4,seed=9,skirt=zero,detail=1.)
    tronca('Gorgona',lambda u: u < -8.27 or u > -5.02)
    oltre_il_mare()


# ---------------------------------------------------------------------------------------------

group('09  •  Orizzonte')
isole()
group('10  •  Mar Ligure')
mari()
scogliera(Random(8))
diga(Random(6))
in_mare(Random(4))
group('11  •  Terrazza Mascagni')
terra()
balaustrata()
lampioni_del_mare()
gazebo(Random(3))
edificio_dell_acquario(Random(5))
gente_della_terrazza(Random(9))
bagni(Random(10))
group('12  •  Giardini')
sentieri_e_siepi(Random(11))
fontana_del_giardino(Random(12))
alberi_dei_giardini(Random(13))
chiosco(Random(14))
carretto(Random(15))
vita_dei_giardini(Random(16))
group('13  •  Viale Italia')
villa_crema(Random(21))
villa_rosa(Random(22))
albergo(Random(23))
villa_paglia(Random(24))
villa_pesca(Random(25))
giardini_delle_ville(Random(26))
traffico(Random(27))
haze(['Smalto','Calce','Rosso','Blu','Blu notte','Celeste','Verde','Verde scuro','Giallo','Arancio','Turchese','Zinco','Carena','Cristallo','Nero','Grigio ponte','Legno','Cotto','Inox','Porta',
      'Pietra della diga','Travertino','Travertino scuro','Scoglio',*vetri],16.,92.,.4)
finish()

"""Bari. The Basilica di San Nicola above the old town, between two harbours and the open Adriatic."""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 13.83, 2.
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sea, quay, horizon, turn = -1.02, -.4, 59., -32.
nave = Frame('San Nicola',-4.55,-6.,0.,turn)


def conci(name, warm, cool, mortar, course, frame=nave):
    """Coursed ashlar. One mapping serves all walls that stand square to the basilica."""
    mat = surface(name,warm,.76,texture=(cool,(3.1,2.7,5.3),.015))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    where = add('ShaderNodeNewGeometry').outputs['Position']
    along = add('ShaderNodeVectorMath')
    along.operation = 'DOT_PRODUCT'
    along.inputs[1].default_value = frame.x+frame.d
    link(where,along.inputs[0])
    split, uv = add('ShaderNodeSeparateXYZ'), add('ShaderNodeCombineXYZ')
    link(where,split.inputs[0])
    link(along.outputs['Value'],uv.inputs[0])
    link(split.outputs[2],uv.inputs[1])
    bond = add('ShaderNodeTexBrick')
    link(uv.outputs[0],bond.inputs[0])
    for slot,value in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(mortar)),('Scale',1.),
                       ('Brick Width',2.3*course),('Row Height',course),('Mortar Size',.045*course),
                       ('Mortar Smooth',.7)):
        bond.inputs[slot].default_value = value
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = .62
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])


conci('Pietra di Trani','edd5a9','d0ac7a','ad8b5d',.128)
conci('Pietra esposta','e4c799','c19b69','9d7c51',.128)
conci('Pietra in ombra','c5a578','9d7c55','846740',.128)
conci('Muraglia','caaf85','a18159','876b49',.19)
for name,tone,shade in (
        ('Calce','e4d8c1','baa78a'), ('Avorio','dcc297','b19167'), ('Crema','d3ad71','a87e49'),
        ('Tufo','be9b6d','8f6c45'), ('Rosa antico','d29476','a7684f'), ('Ocra','d99d4a','ad702f'),
        ('Celeste','9bb7c3','6f8e9e'), ('Terra','c97a52','995236'), ('Prato secco','969a62','6f7646'), ('Pietra chiara','f1e0c0','d0b387'), ('Ombra','5b483d','33272a'),
        ('Coppi','c57f50','8f4e2e'), ('Coppo chiaro','d59b67','a4683c'), ('Cotto','bd6a44','93472c'),
        ('Chianche','9d8e77','746755'), ('Chianca scura','887b69','635949'), ('Guaina','84858b','63666d'), ('Lastrico','b4a691','8c7e6b'),
        ('Basole','a99b86','7d7060'), ('Basola chiara','d2c5b0','a89a85'), ('Asfalto','6f6d71','4d4c53'),
        ('Banchina','b6a58e','867560'), ('Scogliera','a39685','675e55'), ('Sabbia','e6c78f','c49a5f'),
        ('Rosa Margherita','e9a893','c67e6c'), ('Stucco','f9ecd6','dac5a5'), ('Bronzo','5a5a44','34382f'),
        ('Rosso Petruzzelli','b8402f','85291f'), ('Rame','7fae9c','4f7f70'), ('Mattone','c9835f','a05a3e'),
        ('Corteccia','8a6146','5a3b2b'), ('Vaso','c9764f','97492f'), ('Canniccio','d9b77c','a88349'),
        ('Legno','9a6440','653a25'), ('Noce','6a4330','40271e')):
    surface(name,tone,.76,texture=(shade,(2.6,2.9,3.1),.012))
for name,tone in (
        ('Persiana verde','4b7360'), ('Persiana grigia','8b9a9a'), ('Persiana bruna','7b5540'),
        ('Persiana azzurra','6f9bb0'), ('Porta','573a2d'), ('Lino','fbf6ea'), ('Rosso','c8402f'), ('Blu mare','1f62a6'),
        ('Turchese','2f9aa8'), ('Luminaria','5c9dbd'), ('Giallo','f0b93c'), ('Arancio','e9762c'), ('Verde','3e7d53'), ('Rosa','e88f96'),
        ('Lavanda','9d8fc0'), ('Blu notte','27364f'), ('Pelle','d79a70'), ('Pelle scura','9a6444'), ('Capelli','3b2a22'),
        ('Gomma','2a2a2e'), ('Carena','9c3d2c'), ('Cima','8a7457'), ('Cassetta','4a86b8')):
    surface(name,tone,.58)
surface('Smalto','fbf7ec',.4)
surface('Gru','c0563f',.5)
surface('Quadrante','fff3d8',.5,glow=.85)
surface('Maiolica verde','4f9a7c',.32)
surface('Maiolica gialla','e8bd52',.32)
surface('Ghisa','2f3a36',.42,.4)
surface('Oro','edb956',.29,.55,('aa6132',(6.,10.,3.),.008))
surface('Velluto','a32233',.6,texture=('6b212b',(5.,4.,.6),.016))
surface('Zinco','bfc4c4',.35,.45)
surface('Cristallo','2f4350',.22,.3)
surface('Lampada','ffd58c',.32,glow=6.2)
surface('Lampadina','ffe7ad',.32,glow=7.4)
surface('Rossa di via','ff3a2c',.32,glow=6.)
surface('Verde di via','36e79a',.32,glow=5.)
surface('Fanale','fff3cc',.3,glow=9.)

vetri = []
for i,(base,shade,tint,gain) in enumerate((
        ('4a6b85','2c3e55','986549',.02), ('5d6d78','2f3340','c78747',.06), ('43586a','262b3a','ffc065',.62),
        ('4a4a4c','20202a','ffbe73',1.75), ('594a42','2b2125','ef8b35',1.35), ('655e5a','2b2833','ffd291',2.3))):
    vetri.append('Finestra %d'%i)
    bs = surface(vetri[-1],base,.26,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        level = {'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]
        key(bs.inputs['Emission Strength'],'default_value',level*gain,frame)

for family,tones in (
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78')),
        ('Pino',('1f3b2a','294a30','3a5e33','4f7538','6b8b45','8b9f50','a9b662')),
        ('Leccio',('263d2a','34502f','466437','5b7a40','768f4c','93a65c','b0ba76')),
        ('Ulivo',('5a6a52','6b7b5e','7d8d6c','91a07e','a6b392','bcc6a8','d0d7be'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('a81e5e','c92c74','de4a8c','ee74a6')):
    foliage('Brattea %d'%i,tone,(tone,(9.,9.,9.),.02))


# The glass of the churches stays dark by day and only glows after sunset.
bs = surface('Vetrata','39404c',.3,.15,('20232e',(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
bs.inputs['Emission Color'].default_value = color('ffb765')
for frame,phase in moments:
    key(bs.inputs['Emission Strength'],'default_value',{'dawn':.25,'day':.0,'evening':.16,'dusk':.9,'night':1.7}[phase],frame)


def vetro(rng, warm=False):
    return vetri[rng.choice((2,3,3,4,4,5) if warm else (0,0,1,1,2,2,3,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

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


def inset(loop, t):
    """Move every side of a convex outline inwards."""
    out = loop
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        n = hypot(c-a,e-b)
        if n > 1e-6 and out:
            u, v = (e-b)/n, -(c-a)/n
            out = half(out,u,v,a*u+b*v-t)
    return out


def area(loop):
    return .5*sum(a*e-c*b for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))


def middle(loop):
    return sum(p[0] for p in loop)/len(loop), sum(p[1] for p in loop)/len(loop)


def sottile(loop, least=.5):
    """Whether a plot is too thin for a house."""
    return 4*pi*area(loop) < least*sum(hypot(p[0]-q[0],p[1]-q[1]) for p,q in zip(loop,loop[1:]+loop[:1]))**2


def spazio(loop, x, d):
    """Distance from a point to the nearest side of the convex outline around it."""
    return min(((c-a)*(d-b)-(e-b)*(x-a))/max(1e-6,hypot(c-a,e-b)) for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))


def inside(loop, x, d):
    return all((c-a)*(d-b)-(e-b)*(x-a) >= 0. for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))


def tidy(loop, least=.04):
    """Drop the short sides that clipping leaves behind."""
    out = list(loop)
    while len(out) > 2:
        n, i = min((hypot(q[0]-p[0],q[1]-p[1]),i) for i,(p,q) in enumerate(zip(out,out[1:]+out[:1])))
        if n > least:
            return out
        del out[i]
    return []


def cut(loop, rng, gap, skew=.12):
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
    c = x*u+d*v+rng.uniform(-.13,.13)*size
    return half(loop,u,v,c-gap/2), half(loop,-u,-v,-c-gap/2)


def isolati(loop, rng, plot=6.4, lanes=True):
    """Divide a quarter into blocks along narrow lanes and each block into houses."""
    if len(loop) < 3:
        return []
    size = area(loop)
    if size < plot*rng.uniform(.72,1.5):
        return [loop]
    gap = 0. if not lanes else rng.uniform(1.05,1.4) if size > 130 else rng.uniform(.72,1.05) if size > 38 else 0.
    return [house for part in cut(loop,rng,gap) for house in isolati(part,rng,plot,lanes)]


# --- Masonry ---------------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisma(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def arch(f, w, h, rise, frame, mat, glass=None, n=8, depth=.94):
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


def spandrel(f, width, head, rise, thickness, mat, top, n=9):
    """Solid stone above a passable opening, including the curved soffit."""
    points, faces = [], []
    for i in range(n+1):
        x, z = -width*.5*cos(pi*i/n), head+rise*sin(pi*i/n)
        points += [(x,0.,z),(x,0.,top),(x,thickness,top),(x,thickness,z)]
        if i:
            faces += [(4*i-4+j,4*i+j,4*i+(j+1)%4,4*i-4+(j+1)%4) for j in (0,2,3)]
    f.shape(points,faces,mat)


def archetti(f, a, b, step, mat='Pietra chiara', n=4):
    """Lombard band. Little hanging arches between two points on a wall, stepped along a rake."""
    (x0,z0), (x1,z1) = a, b
    count = max(1,round(abs(x1-x0)/step))
    w = abs(x1-x0)/count
    for i in range(count):
        t = (i+.5)/count
        x, z = x0+(x1-x0)*t, z0+(z1-z0)*t
        arch(f.child(x,0.,z-.62*w),w*.7,.16*w,w*.33,w*.15,mat,n=n,depth=1.5)


def bifora(f, x, z, w, h, glass, frame=.034):
    """Two lights on a colonnette below one arch."""
    g = f.child(x,0.,z)
    arch(g,w,h-w*.5,w*.5,frame,'Pietra chiara','Pietra in ombra')
    for s in (-1,1):
        arch(g.child(s*w*.235,-.012),w*.36,h-w*.62,w*.18,.016,'Pietra chiara',glass,n=5)
    g.tube((0.,-.03,0.),(0.,-.03,h-w*.6),.016,'Stucco',n=5)
    g.box(0.,-.03,-.012,w*1.16,.05,.026,'Pietra chiara')


def monofora(f, x, z, w, h, glass, frame=.036):
    g = f.child(x,0.,z)
    arch(g,w,h-w*.5,w*.5,frame,'Pietra chiara',glass)
    g.box(0.,-.022,-.012,w*1.5,.05,.03,'Pietra chiara')


def tegole(f, a, b, c, e, mat='Coppi', step=.13, thick=.03):
    """Rows of rounded tiles down one slope. a-b is the eave, e-c the ridge above it."""
    def at(u, v, lift=0.):
        p = [(1-v)*((1-u)*a[i]+u*b[i])+v*((1-u)*e[i]+u*c[i]) for i in range(3)]
        return p[0], p[1], p[2]+lift
    f.face([a,b,c,e],mat)
    n = max(2,round(hypot(b[0]-a[0],b[1]-a[1])/step))
    for i in range(n):
        u, w = (i+.5)/n, .3/n
        f.shape([at(u-w,0.),at(u,0.,thick),at(u+w,0.),at(u-w,1.),at(u,1.,thick),at(u+w,1.)],
                [(0,1,4,3),(1,2,5,4),(0,2,1)],'Coppo chiaro' if i%3 else mat)


def tetto(f, w, d0, d1, eave, ridge, over=.1, mat='Coppi', step=.13):
    """Pitched roof along d with both slopes, verge boards and a ridge."""
    k = (ridge-eave)/w
    for s in (-1,1):
        corners = [(s*(w+over),d0,eave-over*k),(s*(w+over),d1,eave-over*k),(0.,d1,ridge),(0.,d0,ridge)]
        if s < 0:
            corners = [corners[i] for i in (1,0,3,2)]
        tegole(f,*corners,mat,step)
        f.face([(s*(w+over),d0,eave-over*k),(0.,d0,ridge),(0.,d0,ridge-.07),(s*(w+over),d0,eave-over*k-.07)][::s],mat)
        f.face([(s*(w+over),d0,eave-over*k-.07),(s*(w+over),d1,eave-over*k-.07),
                (s*(w+over),d1,eave-over*k),(s*(w+over),d0,eave-over*k)][::s],mat)
    f.tube((0.,d0,ridge+.015),(0.,d1,ridge+.015),.035,'Coppo chiaro',n=5)


def croce(f, x, d, z, h):
    f.box(x,d,z+h*.5,.035,.035,h,'Ghisa')
    f.box(x,d,z+h*.68,h*.5,.035,.035,'Ghisa')


# --- San Nicola ------------------------------------------------------------------------------

def protiro(f):
    """The canopy of the main portal stands on columns carried by two oxen."""
    arch(f,.5,.72,.25,.075,'Pietra chiara','Porta',n=10)
    arch(f.child(0.,-.03),.66,.72,.33,.05,'Stucco',n=10)
    for s in (-1,1):
        for j in range(3):
            f.box(.119*s,-.024,.259+j*.181,.194,.022,.153,'Noce')
            f.box(.119*s,-.04,.259+j*.181,.149,.018,.119,'Porta')
        f.tube((.062*s,-.023,.41),(.062*s,-.062,.41),.019,'Oro',n=7)
        f.box(s*.47,-.27,.13,.17,.3,.26,'Pietra chiara')
        f.lump(s*.47,-.3,.33,.075,.17,.09,'Stucco',n=6)
        f.lump(s*.47,-.47,.38,.05,.06,.055,'Stucco',n=6)
        f.tube((s*.47,-.27,.38),(s*.47,-.27,1.),.042,'Stucco',.037,n=7)
        f.box(s*.47,-.27,1.03,.13,.13,.07,'Pietra chiara')
        f.box(s*.47,-.13,1.1,.1,.32,.08,'Pietra chiara')
    f.prism([(-.6,1.13),(.6,1.13),(0.,1.56)],-.36,.36,'Pietra di Trani')
    f.face([(-.36,-.366,1.15),(.36,-.366,1.15),(0.,-.366,1.4)],'Pietra in ombra')
    ring(f.child(0.,-.371,1.247),.09,.024,'Stucco',10)
    for i in range(9):
        a = .109+.365*i
        f.tube((.365*cos(a),-.068,.72+.365*sin(a)),(.365*cos(a),-.097,.72+.365*sin(a)),.024,'Pietra esposta',n=6)
    for s in (-1,1):
        f.beam((s*.66,-.18,1.1),(0.,-.18,1.6),.045,.42,'Pietra chiara')
    f.lump(0.,-.3,1.68,.06,.1,.08,'Stucco',n=6)


def torre(f, x, d, w, length, h, storeys, rich):
    """One of the two truncated bell towers beside the front."""
    f.box(x,d,h*.5,w,length,h,'Pietra di Trani')
    f.box(x,d,.09,w+.12,length+.12,.18,'Pietra esposta')
    sides = ((f.child(x,d-length*.5),w),(f.child(x+w*.5,d,turn=90.),length),(f.child(x-w*.5,d,turn=-90.),length))
    for g,b in sides:
        for s in (-1,1):
            g.box(s*(b*.5-.07),-.025,h*.5,.14,.05,h,'Pietra di Trani')
        for i,z in enumerate(storeys):
            g.box(0.,-.03,z-.13,b+.04,.09,.05,'Pietra chiara')
            if rich:
                for s in (-1,1):
                    bifora(g,s*b*.21,z,b*.3,.72,'Ombra')
            else:
                monofora(g,0.,z,.2,.52,'Ombra')
        archetti(g,(-b*.5+.14,h-.06),(b*.5-.14,h-.06),.17)
    f.box(x,d,h+.035,w+.16,length+.16,.09,'Pietra chiara')
    r = f.child(x,d,h+.08)
    a, b = w*.5+.05, length*.5+.05
    for i,(p,q) in enumerate((((-a,-b),(a,-b)),((a,-b),(a,b)),((a,b),(-a,b)),((-a,b),(-a,-b)))):
        tegole(r,(*p,0.),(*q,0.),(0.,0.,.34),(0.,0.,.34),step=.16,thick=.02)


def fianco(f, length, bays):
    """The deep arcades of the south side, with the gallery of six-light openings above."""
    step = length/bays
    f.box(0.,.42,1.05,length,.04,2.1,'Pietra in ombra')
    f.box(0.,.21,.05,length,.5,.1,'Basola chiara')
    f.box(0.,.36,2.13,length,.84,.07,'Pietra chiara')
    f.box(0.,.42,2.75,length,.04,1.2,'Ombra')
    for i in range(bays+1):
        x = (i-bays*.5)*step
        f.box(x,.17,1.05,.3,.42,2.1,'Pietra di Trani')
        f.box(x,-.055,1.02,.17,.06,2.04,'Pietra esposta')
        f.box(x,.13,1.36,.38,.47,.06,'Pietra chiara')
        f.box(x,.09,2.72,.2,.2,1.16,'Pietra di Trani')
    for i in range(bays):
        x = (i+.5-bays*.5)*step
        g = f.child(x)
        spandrel(g,step-.3,1.38,.5,.18,'Pietra di Trani',2.1)
        arch(g.child(0.,-.01),step-.3,1.38,.5,.07,'Pietra chiara',n=9)
        monofora(g.child(0.,.4),0.,.62,.24,.62,'Vetrata',.045)
        w = step-.2
        # Six lights on five colonnettes in every bay.
        for k in range(6):
            u = w*((k+.5)/6-.5)
            spandrel(g.child(u,.03),w/6-.03,2.74,w/12-.015,.1,'Pietra di Trani',3.02,n=4)
            arch(g.child(u,.03,2.16),w/6-.03,.58,w/12-.015,.017,'Pietra chiara',n=4)
        for k in range(1,6):
            u = w*(k/6-.5)
            g.box(u,.08,2.88,.034,.1,.3,'Pietra di Trani')
            g.tube((u,.08,2.16),(u,.08,2.7),.022,'Stucco',n=5)
            g.box(u,.08,2.72,.05,.09,.04,'Stucco')
        g.box(0.,.08,2.2,w,.12,.09,'Pietra chiara')
        g.box(0.,.1,3.1,step,.18,.17,'Pietra di Trani')
    archetti(f,(-length*.5+.1,3.2),(length*.5-.1,3.2),.176)
    f.box(0.,.03,3.24,length,.2,.07,'Pietra chiara')


def testata(f, w, eave, ridge):
    """The gabled end of the transept, a flat wall of tall blind arches and paired windows."""
    f.prism([(-w,0.),(w,0.),(w,eave),(0.,ridge),(-w,eave)],0.,.3,'Pietra di Trani')
    for s in (-1,1):
        f.box(s*(w-.1),-.03,eave*.5,.2,.06,eave,'Pietra di Trani')
        archetti(f,(s*(w-.2),eave-.02),(0.,ridge-.1),.165)
    f.box(0.,-.03,1.45,.16,.06,2.9,'Pietra di Trani')
    f.box(0.,-.04,3.02,2*w,.08,.06,'Pietra chiara')
    for s in (-1,1):
        arch(f.child(s*w*.48),w*.74,2.24,w*.37,.06,'Pietra chiara','Pietra esposta',n=10)
        monofora(f.child(0.,-.012),s*w*.48,1.,.22,.72,'Vetrata')
        bifora(f,s*w*.48,3.34,.52,.86,'Vetrata')
    ring(f.child(0.,-.01,ridge-.72),.17,.05,'Pietra chiara')
    f.face([(.13*cos(pi*i/6),-.012,ridge-.72+.13*sin(pi*i/6)) for i in range(12)],'Vetrata')


def ring(f, r, thickness, mat, n=14, depth=.04):
    points, faces = [], []
    for i in range(n):
        a = 2*pi*i/n
        points += [(q*cos(a),d,q*sin(a)) for q,d in ((r,.0),(r,-depth),(r-thickness,-depth),(r-thickness,.0))]
        faces += [(4*i+j,4*((i+1)%n)+j,4*((i+1)%n)+j+1,4*i+j+1) for j in range(3)]
    f.shape(points,faces,mat)


def basilica():
    f = nave
    back = 12.6
    f.box(0.,6.1,.03,8.6,13.8,.06,'Basola chiara')
    f.box(0.,-.32,.05,6.4,.9,.1,'Basola chiara')
    f.box(0.,-.24,.12,6.1,.66,.06,'Pietra chiara')
    # The front steps down from the nave to the aisles.
    front = [(-3.,0.),(3.,0.),(3.,3.36),(1.7,4.2),(1.7,5.),(0.,6.12),(-1.7,5.),(-1.7,4.2),(-3.,3.36)]
    f.prism(front,0.,.34,'Pietra di Trani')
    for s in (-1,1):
        f.box(s*1.6,-.04,2.5,.22,.1,5.,'Pietra di Trani')
        f.box(s*2.92,-.03,1.68,.16,.08,3.36,'Pietra di Trani')
        archetti(f,(s*1.5,4.98),(0.,6.02),.165)
        archetti(f,(s*2.86,3.42),(s*1.7,4.17),.165)
        for (x0,z0),(x1,z1) in (((1.76,4.98),(0.,6.16)),((3.06,3.36),(1.7,4.24))):
            f.beam((s*x0,.13,z0+.02),(s*x1,.13,z1+.02),.09,.5,'Pietra chiara')
        g = f.child(s*2.28)
        arch(g,.36,.62,.18,.06,'Pietra chiara','Porta')
        g.box(0.,-.05,.98,.62,.12,.05,'Pietra chiara')
        monofora(g,0.,1.72,.26,.68,'Vetrata')
        bifora(g,0.,2.78,.5,.72,'Vetrata')
    f.box(0.,-.035,3.2,3.2,.08,.055,'Pietra chiara')
    monofora(f,0.,2.06,.38,.94,'Vetrata',.05)
    for x in (-.92,0.,.92):
        bifora(f,x,3.5,.56,.86,'Vetrata')
    ring(f.child(0.,-.01,5.16),.2,.055,'Pietra chiara')
    f.face([(.15*cos(pi*i/6),-.012,5.16+.15*sin(pi*i/6)) for i in range(12)],'Vetrata')
    croce(f,0.,.13,6.14,.52)
    protiro(f)
    # Nave, clerestory and aisles.
    f.box(0.,6.4,2.5,3.3,12.2,5.,'Pietra di Trani')
    tetto(f,1.65,.2,back,5.,6.1)
    for s in (-1,1):
        side = f.child(s*1.65,5.98,0.,90.*s)
        for i in range(6):
            monofora(side,(i-2.5)*1.41,4.32,.2,.44,'Vetrata',.03)
        archetti(side,(-4.2,4.98),(4.2,4.98),.176)
        aisle = f.child(s*2.95,5.98,0.,90.*s)
        aisle.box(0.,.65,1.67,8.45,1.3,3.34,'Pietra di Trani')
        fianco(f.child(s*3.75,5.98,0.,90.*s),8.45,6)
        a, b = (s*3.86,1.72,3.27), (s*3.86,10.22,3.27)
        c, e = (s*1.62,10.22,4.16), (s*1.62,1.72,4.16)
        tegole(f,*((a,b,c,e) if s > 0 else (b,a,e,c)))
        testata(f.child(s*3.9,11.4,0.,90.*s),1.24,5.,5.94)
    cross = f.child(0.,11.4,0.,90.)
    cross.box(0.,0.,2.5,2.4,7.4,5.,'Pietra di Trani')
    # Project the terracotta verge beyond the limestone gable.
    tetto(cross,1.24,-3.964,3.964,5.,5.98,.08)
    for s in (-1,1):
        west = f.child(s*2.8,10.18)
        archetti(west,(-1.04,4.96),(1.04,4.96),.17)
        monofora(west,0.,4.24,.22,.5,'Vetrata')
        croce(cross,0.,3.9*s,6.,.34)
    torre(f,-3.68,.82,1.46,1.9,5.62,(2.86,4.12),True)
    torre(f,3.68,.82,1.46,1.9,4.62,(2.5,3.5),False)
    # The apse screen, flush with the towers towards the sea.
    f.box(0.,back+.12,2.1,7.6,.3,4.2,'Pietra di Trani')


# --- The other landmarks -----------------------------------------------------------------------

def lathe(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    start = pi/n if phase is None else phase
    points = [(r*cos(start+2*pi*i/n),r*sin(start+2*pi*i/n),z) for z,r in levels for i in range(n)]
    faces = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(levels)-1) for i in range(n)]
    f.shape(points,faces+([tuple(range(len(points)-n,len(points)))] if lid else []),mat)


def san_sabino():
    f = Frame('San Sabino',5.5,-19.6,0.,turn)
    front = [(-2.1,0.),(2.1,0.),(2.1,2.12),(1.1,2.72),(1.1,3.12),(0.,3.86),(-1.1,3.12),(-1.1,2.72),(-2.1,2.12)]
    f.prism(front,0.,.24,'Pietra di Trani')
    f.box(0.,4.1,.04,4.9,9.2,.08,'Basola chiara')
    ring(f.child(0.,-.01,2.5),.46,.09,'Pietra chiara',18,.07)
    f.face([(.38*cos(pi*i/9),-.012,2.5+.38*sin(pi*i/9)) for i in range(18)],'Vetrata')
    for i in range(9):
        a = 2*pi*i/9
        f.beam((.09*cos(a),-.03,2.5+.09*sin(a)),(.4*cos(a),-.03,2.5+.4*sin(a)),.026,.03,'Pietra chiara')
    ring(f.child(0.,-.02,2.5),.11,.04,'Pietra chiara',8,.04)
    for s in (-1,0,1):
        g = f.child(s*1.52)
        arch(g,.4 if not s else .3,.66 if not s else .5,.2 if not s else .15,.06,'Pietra chiara','Porta')
        g.box(0.,-.05,1.02,.66,.12,.05,'Pietra chiara')
        if s:
            monofora(g,0.,1.3,.2,.42,'Vetrata')
            for (a,b) in (((s*2.02,2.14),(s*1.14,2.66)),((s*1.02,3.1),(0.,3.76))):
                archetti(f,a,b,.16)
            for (a,b) in (((s*2.16,2.12),(s*1.1,2.76)),((s*1.16,3.1),(0.,3.9))):
                f.beam((a[0],.1,a[1]),(b[0],.1,b[1]),.08,.38,'Pietra chiara')
            f.box(s*1.06,-.035,1.56,.15,.08,3.1,'Pietra di Trani')
            f.box(s*2.04,-.035,1.06,.13,.08,2.12,'Pietra di Trani')
    croce(f,0.,.1,3.88,.4)
    f.box(0.,4.1,1.56,2.12,7.9,3.12,'Pietra di Trani')
    tetto(f,1.06,.14,8.1,3.12,3.8,.08)
    for s in (-1,1):
        side = f.child(s*2.05,3.3,0.,90.*s)
        side.box(0.,.5,1.05,6.1,1.,2.1,'Pietra di Trani')
        for i in range(5):
            x = (i-2)*1.2
            arch(side.child(x),.86,1.14,.43,.055,'Pietra chiara','Pietra in ombra',n=9)
            monofora(side.child(0.,-.012),x,.56,.18,.5,'Vetrata',.03)
            monofora(f.child(s*1.06,3.3,0.,90.*s),x,2.62,.17,.32,'Vetrata',.026)
            side.box(x+.6,-.03,1.05,.12,.07,2.1,'Pietra di Trani')
        archetti(side,(-3.,2.06),(3.,2.06),.17)
        a, b, c, e = (s*2.17,.24,2.08), (s*2.17,6.34,2.08), (s*1.04,6.34,2.62), (s*1.04,.24,2.62)
        tegole(f,*((a,b,c,e) if s > 0 else (b,a,e,c)))
        g = f.child(s*2.25,7.2,0.,90.*s)
        g.prism([(-.92,0.),(.92,0.),(.92,3.12),(0.,3.7),(-.92,3.12)],0.,.24,'Pietra di Trani')
        archetti(g,(-.84,3.1),(0.,3.62),.16)
        archetti(g,(.84,3.1),(0.,3.62),.16)
        arch(g,.62,1.3,.31,.05,'Pietra chiara','Pietra in ombra')
        bifora(g,0.,2.16,.46,.66,'Vetrata')
    cross = f.child(0.,7.2,0.,90.)
    cross.box(0.,0.,1.56,1.8,4.2,3.1,'Pietra di Trani')
    tetto(cross,.92,-2.3,2.3,3.12,3.72,.07)
    # The octagonal drum hides the dome.
    drum = f.child(0.,7.2,0.)
    lathe(drum,[(3.1,1.),(4.5,1.),(4.52,1.09),(4.62,1.09)],'Pietra di Trani')
    for i in range(8):
        g = drum.child(turn=45.*i).child(0.,-1.*cos(pi/8))
        monofora(g,0.,3.78,.18,.5,'Vetrata',.04)
        archetti(g,(-.34,4.5),(.34,4.5),.17)
        g.box(.383,-.012,3.86,.07,.07,1.4,'Pietra chiara')
    for i in range(8):
        a, b = [(1.12*cos(pi/8+(i+k)*pi/4),1.12*sin(pi/8+(i+k)*pi/4),4.62) for k in (0,1)]
        tegole(drum,a,b,(0.,0.,5.06),(0.,0.,5.06),step=.15,thick=.02)
    campanile(f.child(-1.86,7.1))


def campanile(f, w=1.14, h=7.7):
    """Slits, then one, two and three lights as the tower climbs to its lantern."""
    f.box(0.,0.,h*.5,w,w,h,'Pietra di Trani')
    f.box(0.,0.,.3,w+.12,w+.12,.6,'Pietra esposta')
    for i in range(4):
        g = f.child(turn=90.*i).child(0.,-w*.5)
        for s in (-1,1):
            g.box(s*(w*.5-.06),-.02,h*.5,.12,.05,h,'Pietra di Trani')
        for z in (2.9,4.05,5.2,6.35):
            g.box(0.,-.025,z-.12,w+.03,.08,.05,'Pietra chiara')
            archetti(g,(-w*.5+.13,z-.18),(w*.5-.13,z-.18),.15)
        monofora(g,0.,3.12,.12,.44,'Ombra',.026)
        monofora(g,0.,4.2,.22,.6,'Ombra')
        bifora(g,0.,5.34,.5,.72,'Ombra')
        for k in (-1,0,1):
            monofora(g,k*.25,6.5,.18,.66,'Ombra',.026)
        archetti(g,(-w*.5+.13,h-.06),(w*.5-.13,h-.06),.15)
    f.box(0.,0.,h+.05,w+.16,w+.16,.12,'Pietra chiara')
    f.box(0.,0.,h+.18,w*.96,w*.96,.16,'Pietra di Trani')
    lathe(f,[(h+.2,.4),(h+.86,.4),(h+.88,.46),(h+.95,.46)],'Pietra di Trani')
    for i in range(8):
        monofora(f.child(turn=45.*i).child(0.,-.4*cos(pi/8)),0.,h+.34,.12,.4,'Ombra',.02)
    lathe(f,[(h+.95,.44),(h+1.3,.03)],'Coppi',lid=False)
    croce(f,0.,0.,h+1.26,.36)


def fortino():
    """Sant'Antonio, the squat fort at the mouth of the old harbour."""
    f = Frame('Fortino di Sant Antonio',9.35,3.35,0.,-6.)
    a, b = 1.42, 1.42
    low = [(-a-.12,-b-.12),(a+.12,-b-.12),(a+.12,b+.12),(-a-.12,b+.12)]
    top = [(-a,-b),(a,-b),(a,b),(-a,b)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],-1.3),(*low[j],-1.3),(*top[j],.78),(*top[i],.78)],'Muraglia')
        f.face([(*top[i],.86),(*top[j],.86),(*top[j],1.2),(*top[i],1.2)],'Muraglia')
        g = f.child(turn=90.*i).child(0.,-a)
        g.box(0.,-.02,.82,2*a+.1,.1,.09,'Pietra chiara')
        g.box(0.,.09,1.23,2*a+.06,.24,.07,'Pietra chiara')
        for k in (-1,0,1):
            g.box(k*.86,.09,1.32,.34,.22,.16,'Muraglia')
    f.face([(*p,.9) for p in top],'Chianche')
    f.box(-.5,.5,1.14,1.2,1.1,.5,'Muraglia')
    f.box(-.5,.5,1.42,1.3,1.2,.06,'Pietra chiara')
    arch(f.child(.2,-b-.07),.46,.4,.23,.06,'Pietra chiara','Porta')
    f.tube((.9,.8,.9),(.9,.8,2.5),.02,'Lino',.012,n=5)
    for i,tone in enumerate(('Verde','Lino','Rosso')):
        f.face([(.9+.2*(i+k),.8+.03*sin(2.2*(i+k)),z-.03*(i+k)) for k,z in ((0,2.1),(1,2.1),(1,2.46),(0,2.46))],tone)


def margherita():
    """The Teatro Margherita, a pink Liberty theatre on piles in the harbour."""
    f = Frame('Teatro Margherita',7.35,26.4,-.3,-11.)
    f.box(0.,0.,-.09,4.7,5.2,.18,'Banchina')
    for i in range(7):
        for d in (-2.45,2.45):
            f.tube((-2.16+.72*i,d,-1.),(-2.16+.72*i,d,-.1),.09,'Scogliera',n=6)
    for j in range(1,6):
        f.tube((-2.2,-2.45+.82*j,-1.),(-2.2,-2.45+.82*j,-.1),.09,'Scogliera',n=6)
    f.box(0.,.24,.78,3.7,4.1,1.56,'Rosa Margherita')
    f.box(0.,.24,1.6,3.86,4.26,.1,'Stucco')
    f.box(0.,.24,1.72,3.6,4.,.2,'Rosa Margherita')
    for s in (-1,1):
        # The towers with their round corners, white giant orders and stepped crowns.
        g = f.child(s*1.5,-1.72)
        g.box(0.,0.,1.12,1.02,.94,2.24,'Rosa Margherita')
        g.box(0.,0.,.1,1.12,1.04,.2,'Pietra chiara')
        for i in range(3):
            side = g.child(turn=-90.+90.*i).child(0.,-.47 if i == 1 else -.51)
            for k in (-1,1):
                side.box(k*.38,-.03,1.12,.12,.08,2.2,'Stucco')
            arch(side.child(0.,-.01,.3),.4,.4,.2,.04,'Stucco',vetri[3])
            monofora(side,0.,1.28,.34,.62,vetri[4],.045)
        g.box(0.,0.,2.28,1.2,1.12,.1,'Stucco')
        g.box(0.,0.,2.44,.92,.84,.24,'Rosa Margherita')
        g.box(0.,0.,2.58,1.02,.94,.06,'Stucco')
        lathe(g,[(2.6,.34),(2.86,.3),(2.98,.16),(3.1,.05)],'Rame')
        g.tube((0.,0.,3.05),(0.,0.,3.6),.012,'Ghisa',n=4)
        for k in range(5):
            side = f.child(s*1.85,-.86+.7*k,0.,90.*s)
            monofora(side,0.,.88,.3,.5,vetri[2+k%3],.035)
            monofora(side,0.,.16,.3,.5,vetri[(k+s)%3],.03)
            side.box(.35,-.02,.78,.08,.06,1.5,'Stucco')
    # The wide arch opens a deep balcony between the towers.
    g = f.child(0.,-2.02)
    spandrel(g,1.76,.78,.62,.3,'Rosa Margherita',1.74,n=12)
    arch(g,1.76,.78,.62,.09,'Stucco',n=14)
    g.box(0.,.52,.8,1.9,.06,1.5,vetri[4])
    for x in (-.55,0.,.55):
        g.box(x,.46,.76,.05,.05,1.3,'Stucco')
    g.box(0.,.05,.42,1.76,.4,.06,'Stucco')
    for i in range(12):
        g.box(-.8+.145*i,-.12,.53,.03,.03,.17,'Stucco')
    g.box(0.,-.12,.63,1.76,.06,.04,'Stucco')
    g.box(0.,.06,1.79,2.2,.3,.1,'Stucco')
    drum = f.child(0.,.5)
    lathe(drum,[(1.7,1.3),(2.22,1.3),(2.24,1.4),(2.33,1.4)],'Rosa Margherita',12)
    for i in range(12):
        monofora(drum.child(turn=30.*i).child(0.,-1.3*cos(pi/12)),0.,1.84,.26,.32,vetri[4],.03)
    lathe(drum,[(2.33,1.34),(2.62,1.22),(2.9,.96),(3.1,.6),(3.18,.34)],'Rame',12)
    lathe(drum,[(3.16,.3),(3.5,.3),(3.52,.36),(3.58,.36),(3.76,.06)],'Stucco',8)
    drum.tube((0.,0.,3.7),(0.,0.,4.1),.014,'Ghisa',n=4)
    # A short bridge reaches the seafront.
    f.box(4.45,1.1,-.02,4.5,1.4,.14,'Banchina')
    for i in range(5):
        for d in (.6,1.6):
            f.tube((2.9+.8*i,d,-1.),(2.9+.8*i,d,-.06),.07,'Scogliera',n=5)
    for d in (.46,1.74):
        f.box(4.45,d,.22,4.5,.04,.03,'Ghisa')
        for i in range(16):
            f.box(2.3+.285*i,d,.13,.02,.02,.17,'Ghisa')
    for x in (3.4,5.4):
        lampione(f.child(x,.56,.05),.9,light=x < 4.)
    for x,z in ((-1.1,2.1),(1.1,2.1)):
        f.light('Teatro',(x,-3.6,.1),16.,.3,'ffd7a6',(x*.8,-1.8,1.4))


def faro():
    """The white octagonal lighthouse of Punta San Cataldo and its keepers' houses."""
    f = Frame('Faro di San Cataldo',-9.5,43.1,-.66)
    lathe(f,[(0.,.5),(.2,.5),(.22,.38),(2.5,.25),(2.52,.36),(2.6,.36)],'Smalto')
    for i in range(5):
        f.box(.02,-.36+.025*i,.5+.44*i,.07,.02,.12,'Cristallo')
    lathe(f,[(2.6,.17),(2.66,.17)],'Ghisa')
    f.tube((0.,0.,2.66),(0.,0.,2.92),.13,'Fanale',n=8)
    lathe(f,[(2.92,.19),(3.02,.13),(3.1,.02)],'Rame',lid=False)
    for i in range(8):
        a = 2*pi*i/8
        f.box(.33*cos(a),.33*sin(a),2.68,.015,.015,.16,'Ghisa')
        f.box(.13*cos(a),.13*sin(a),2.79,.014,.014,.26,'Ghisa')
    for x,d,w,h in ((-1.1,.3,1.3,.5),(1.,.5,.9,.42)):
        f.box(x,d,h*.5,w,.8,h,'Calce')
        f.box(x,d,h+.02,w+.06,.86,.05,'Pietra chiara')
        for i in range(3):
            panel(f,x+(i-1)*w*.3,d-.41,h*.5,.1,.17,vetri[2+i])
    f.light('Faro',(0.,-.3,2.8),5.,.25,'fff0c8')


def petruzzelli():
    f = Frame('Teatro Petruzzelli',*petruzzelli_at,suolo(petruzzelli_at[1]),-8.)
    f.box(0.,0.,1.05,3.4,4.6,2.1,'Rosso Petruzzelli')
    f.box(0.,0.,2.14,3.56,4.76,.1,'Stucco')
    f.box(0.,-.1,2.34,2.4,4.,.34,'Rosso Petruzzelli')
    f.box(0.,-.1,2.54,2.5,4.1,.06,'Stucco')
    for g,w in ((f.child(0.,-2.3),3.4),(f.child(-1.7,0.,0.,-90.),4.6)):
        n = round(w/.56)
        for i in range(n):
            x = w*((i+.5)/n-.5)
            arch(g.child(x),.3,.42,.15,.035,'Stucco',vetri[3+i%2])
            monofora(g,x,.92,.28,.62,vetri[4],.04)
            g.box(x+w/n*.5,-.03,1.1,.07,.07,2.,'Stucco')
        g.box(0.,-.06,.78,w,.12,.07,'Stucco')
        g.prism([(-.62,2.16),(.62,2.16),(0.,2.54)],-.06,.2,'Stucco')
    drum = f.child(0.,.4)
    lathe(drum,[(2.5,1.24),(2.84,1.24),(2.86,1.32),(2.94,1.32)],'Rosso Petruzzelli',12)
    lathe(drum,[(2.94,1.28),(3.22,1.16),(3.48,.88),(3.64,.5),(3.7,.26)],'Rame',12)
    lathe(drum,[(3.68,.22),(3.92,.22),(3.94,.27),(4.08,.03)],'Stucco',8,lid=False)
    f.light('Petruzzelli',(.4,-3.6,.5),14.,.3,'ffcf9a',(.2,-2.2,1.3))


def santa_teresa():
    """Santa Teresa dei Maschi, the baroque church of the quarter, with a dome of glazed tiles."""
    f = Frame('Santa Teresa dei Maschi',*churches[0][:2],0.,churches[0][2])
    f.light('Santa Teresa',(.2,-1.8,.5),9.,.2,'ffd3a0',(0.,-.4,2.))
    f.box(0.,1.5,1.25,2.1,3.4,2.5,'Avorio')
    f.box(0.,1.5,2.53,2.24,3.54,.08,'Pietra chiara')
    tetto(f,.8,.1,3.2,2.57,2.95,.06)
    # A curved gable between scrolls above two orders of pilasters.
    f.box(0.,-.3,1.35,2.3,.26,2.7,'Pietra di Trani')
    f.prism([(-1.,2.7),(1.,2.7),(.62,3.),(.5,3.3),(.22,3.5),(-.22,3.5),(-.5,3.3),(-.62,3.)],-.42,.22,'Pietra di Trani')
    for z,h in ((1.44,.09),(2.72,.1)):
        f.box(0.,-.34,z,2.46,.42,h,'Pietra chiara')
    for x in (-1.05,-.5,.5,1.05):
        for z in (.72,2.08):
            f.box(x,-.45,z,.13,.08,1.2,'Pietra chiara')
    g = f.child(0.,-.44)
    arch(g,.42,.62,.21,.06,'Pietra chiara','Porta')
    monofora(g,0.,1.66,.36,.72,'Vetrata',.05)
    ring(f.child(0.,-.43,3.05),.17,.05,'Pietra chiara',12)
    f.face([(.13*cos(pi*i/6),-.432,3.05+.13*sin(pi*i/6)) for i in range(12)],'Vetrata')
    croce(f,0.,-.31,3.5,.34)
    drum = f.child(0.,2.25)
    lathe(drum,[(2.5,.78),(3.14,.78),(3.16,.87),(3.24,.87)],'Avorio')
    for i in range(8):
        monofora(drum.child(turn=45.*i).child(0.,-.78*cos(pi/8)),0.,2.72,.17,.3,'Vetrata',.03)
    lathe(drum,[(3.24,.82),(3.5,.75),(3.76,.57),(3.96,.3),(4.02,.17)],'Maiolica verde',16)
    for i in range(8):
        line = [((r+.014)*cos(pi/8+i*pi/4),(r+.014)*sin(pi/8+i*pi/4),z) for z,r in ((3.24,.82),(3.5,.75),(3.76,.57),(3.96,.3))]
        drum.line(line,.03,'Maiolica gialla',n=4)
    lathe(drum,[(4.,.15),(4.3,.15),(4.32,.2),(4.36,.2),(4.56,.02)],'Pietra chiara',lid=False)
    croce(drum,0.,0.,4.54,.26)
    t = f.child(-1.3,2.6)
    t.box(0.,0.,1.75,.66,.66,3.5,'Avorio')
    for i in range(4):
        monofora(t.child(turn=90.*i).child(0.,-.33),0.,2.86,.2,.48,'Ombra',.035)
    t.box(0.,0.,3.53,.78,.78,.08,'Pietra chiara')
    lathe(t,[(3.57,.32),(3.74,.27),(3.88,.12),(3.98,.02)],'Maiolica gialla',10,lid=False)


def san_marco():
    """San Marco dei Veneziani, one plain nave with a rose window and a bell gable."""
    f = Frame('San Marco dei Veneziani',*churches[1][:2],0.,churches[1][2])
    f.light('San Marco',(-.2,-1.7,.5),8.,.2,'ffd3a0',(0.,-.1,1.7))
    f.prism([(-1.05,0.),(1.05,0.),(1.05,2.),(0.,2.72),(-1.05,2.)],-.14,.24,'Pietra di Trani')
    f.box(0.,1.5,1.,2.,3.2,2.,'Pietra di Trani')
    tetto(f,1.,.08,3.1,2.,2.62,.07)
    for s in (-1,1):
        archetti(f.child(0.,-.14),(s*1.,2.),(0.,2.66),.15)
        f.beam((s*1.12,-.05,1.98),(0.,-.05,2.77),.07,.32,'Pietra chiara')
        f.box(s*.98,-.16,1.,.14,.07,2.,'Pietra di Trani')
    g = f.child(0.,-.15)
    arch(g,.4,.6,.2,.06,'Pietra chiara','Porta')
    ring(g.child(0.,0.,1.7),.34,.07,'Pietra chiara',16,.06)
    f.face([(.28*cos(pi*i/8),-.16,1.7+.28*sin(pi*i/8)) for i in range(16)],'Vetrata')
    for i in range(6):
        a = pi*i/3
        g.beam((.06*cos(a),-.02,1.7+.06*sin(a)),(.29*cos(a),-.02,1.7+.29*sin(a)),.024,.03,'Pietra chiara')
    f.box(.72,.5,2.62,.84,.2,1.1,'Pietra di Trani')
    f.prism([(.24,3.17),(1.2,3.17),(.72,3.5)],.4,.2,'Pietra chiara')
    for s in (-1,1):
        arch(f.child(.72+.2*s,.39,2.7),.2,.22,.1,.03,'Pietra chiara','Ombra')
    croce(f,.72,.5,3.46,.24)


def orologio(f, r):
    f.face([(r*cos(pi*k/6),0.,r*sin(pi*k/6)) for k in range(12)],'Quadrante')
    for a,l in ((2.2,.55),(.9,.8)):
        f.beam((0.,-.012,0.),(l*r*cos(a),-.012,l*r*sin(a)),.13*r,.01,'Ghisa')


def provincia():
    """The seat of the province. Its stone clock tower marks the seafront for miles."""
    f = Frame('Palazzo della Provincia',*provincia_at,suolo(provincia_at[1])-.02,-16.)
    f.box(.5,.5,.8,3.2,3.,1.6,'Pietra chiara')
    f.box(.5,.5,1.64,3.36,3.16,.09,'Stucco')
    f.box(.6,.6,1.86,2.7,2.5,.36,'Avorio')
    for g,w in ((f.child(.5,-1.),3.2),(f.child(-1.1,.5,0.,-90.),3.)):
        for i in range(6):
            x = w*((i+.5)/6-.5)
            arch(g.child(x),.3,.4,.15,.03,'Stucco','Ombra')
            monofora(g,x,.82,.2,.46,vetri[2+i%4],.03)
        g.box(0.,-.04,.7,w,.09,.05,'Stucco')
    t = f.child(-.9,-1.1)
    t.box(0.,0.,2.,.76,.76,4.,'Pietra di Trani')
    for i in range(4):
        g = t.child(turn=90.*i).child(0.,-.38)
        g.box(0.,-.02,3.06,.84,.06,.06,'Stucco')
        monofora(g,0.,3.3,.26,.56,'Ombra',.035)
        ring(g.child(0.,-.01,2.68),.17,.04,'Stucco',12)
        orologio(g.child(0.,-.02,2.68),.13)
        for z in (.9,1.6,2.2):
            monofora(g,0.,z,.1,.3,vetri[2],.02)
    t.box(0.,0.,4.05,.92,.92,.12,'Stucco')
    t.box(0.,0.,4.24,.6,.6,.3,'Pietra di Trani')
    lathe(t,[(4.39,.42),(4.7,.03)],'Coppi',4,pi/4,lid=False)
    f.light('Provincia',(-1.5,-3.,.4),16.,.3,'ffd7a6',(-.9,-1.4,2.6))


def sedile():
    """The clock tower of the old town council on Piazza Mercantile."""
    f = Frame('Palazzo del Sedile',11.05,-2.7,0.,-12.)
    f.box(0.,0.,.95,1.9,1.7,1.9,'Tufo')
    f.box(0.,0.,1.94,2.02,1.82,.09,'Pietra chiara')
    for g,w in ((f.child(0.,-.85),1.9),(f.child(-.95,0.,0.,-90.),1.7)):
        for i in (-1,1):
            arch(g.child(i*w*.24),.5,.52,.25,.05,'Pietra chiara','Ombra')
            monofora(g,i*w*.24,1.14,.22,.42,vetri[4],.035)
    t = f.child(-.35,.2)
    t.box(0.,0.,2.4,.66,.66,1.,'Tufo')
    t.box(0.,0.,2.92,.76,.76,.08,'Pietra chiara')
    for i in range(4):
        g = t.child(turn=90.*i).child(0.,-.33)
        ring(g.child(0.,-.01,2.52),.2,.04,'Pietra chiara',12)
        orologio(g.child(0.,-.02,2.52),.165)
        for s in (-1,1):
            g.box(s*.24,.07,3.16,.1,.1,.44,'Tufo')
    t.box(0.,0.,3.4,.66,.66,.08,'Pietra chiara')
    t.lump(0.,0.,3.18,.13,.13,.15,'Bronzo',n=8)
    lathe(t,[(3.44,.36),(3.7,.03)],'Coppi',4,pi/4,lid=False)


# --- Boats and the port ------------------------------------------------------------------------

def scafo(f, l, beam, paint, stripe, sheer=1., transom=False, deck='Legno'):
    """Swept hull along x with a sheer stripe, a gunwale and an inboard side."""
    last = None
    for u,b,h in ((-.49,.72 if transom else .3,.97),(-.4,.9 if transom else .66,.87),(-.2,.99,.8),(0.,1.,.76),
                  (.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.72,-.035*l),(.95,.4*top),(1.02,.88*top),(1.05,top),(.9,top),(.86,.76*top))
        sides = [[((u*.98 if j < 2 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(sides):
                for j,tone in enumerate(('Carena',paint,paint,stripe,stripe,'Legno')):
                    ring4 = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(ring4[::-1] if k else ring4,tone)
            f.face([last[0][-1],sides[0][-1],sides[1][-1],last[1][-1]],deck)
        else:
            f.face(sides[0]+sides[1][:0:-1],paint)
        last = sides


def gozzo(f, l, paint, rng, rich=False):
    """The small blue and white rowing and fishing boats of the old harbour."""
    scafo(f,l,.36*l,paint,rng.choice(('Lino','Lino','Rosso','Giallo')),1.15,deck='Celeste')
    for u in (-.24,.02,.24):
        f.box(u*l,0.,.115*l,.07*l,.3*l,.022*l,'Legno')
    if rich:
        for s in (-1,1):
            f.tube((-.3*l,s*.08*l,.15*l),(.2*l,s*.12*l,.14*l),.009,'Lino',n=4)
        f.lump(-.14*l,.03*l,.1*l,.07*l,.06*l,.05*l,'Arancio',rng,n=6,bands=2)
        f.lump(.12*l,-.04*l,.1*l,.06*l,.07*l,.04*l,'Turchese',rng,n=6,bands=2)


def peschereccio(f, l, paint, rng):
    """A trawler with its wheelhouse forward, gantry and nets."""
    scafo(f,l,.32*l,paint,'Lino',1.3)
    f.box(.1*l,0.,.2*l,.24*l,.2*l,.16*l,'Smalto')
    f.box(.1*l,0.,.29*l,.29*l,.24*l,.025*l,paint)
    for s in (-1,1):
        panel(f.child(.1*l,s*.1*l,0.,90.+90.*s),0.,-.004,.225*l,.17*l,.06*l,vetri[4])
    panel(f.child(.22*l,0.,0.,90.),0.,-.004,.225*l,.15*l,.06*l,vetri[2])
    for s in (-1,1):
        f.tube((-.36*l,s*.11*l,.12*l),(-.32*l,s*.07*l,.44*l),.012*l,'Arancio',n=4)
    f.tube((-.32*l,-.07*l,.44*l),(-.32*l,.07*l,.44*l),.012*l,'Arancio',n=4)
    f.tube((.04*l,0.,.3*l),(.02*l,0.,.62*l),.01*l,'Smalto',n=5)
    f.lump(.02*l,0.,.62*l,.016*l,.016*l,.016*l,'Lampadina',n=5,bands=2)
    f.lump(-.2*l,0.,.13*l,.1*l,.08*l,.05*l,'Turchese',rng,n=7,bands=2)


def barca_a_vela(f, l, stripe, wind=1., spread=True):
    scafo(f,l,.29*l,'Smalto',stripe,.85,True)
    f.box(-.04*l,0.,.13*l,.38*l,.18*l,.075*l,'Smalto')
    f.box(-.02*l,0.,.14*l,.27*l,.186*l,.03*l,'Cristallo')
    f.tube((.06*l,0.,.1*l),(.06*l,0.,1.2*l),.01*l,'Zinco',.005*l,n=5)
    f.tube((.06*l,0.,.24*l),(-.4*l,.05*l*wind,.26*l),.012*l,'Legno',n=5)
    if not spread:
        f.tube((.05*l,0.,.26*l),(-.36*l,.045*l*wind,.28*l),.024*l,stripe,n=5)
        return
    for start,end,foot,head,mat in ((.05,-.4,.28,1.16,'Lino'),(.48,.09,.18,1.08,'Lino')):
        rows = [[((start+(end-start)*u)*(1.-t)*l+.06*l*t,wind*l*(.12*sin(pi*u)*(1.-.5*t)+.05*u*(1.-t)),(foot+(head-foot)*t)*l)
                 for u in (0.,.25,.5,.75,1.)] for t in (0.,.12,.3,.5,.7,.88,1.)]
        for j,(low,up) in enumerate(zip(rows,rows[1:])):
            for i in range(4):
                f.face([low[i],low[i+1],up[i+1],up[i]],stripe if j == 1 else mat)


def traghetto(f, l, band='Blu mare', hull='Smalto', funnel=('Rosso','Blu notte')):
    """An Adriatic car ferry: tall white sides, a lit promenade deck and a raked funnel."""
    scafo(f,l,.17*l,hull,hull,.62,True,'Smalto')
    for s in (-1,1):
        g = f.child(-.02*l,s*.0835*l,0.,90.+90.*s)
        g.box(0.,-.002*l,.05*l,.74*l,.012*l,.016*l,band)
    for k,(a,b,z,w,h) in enumerate(((-.45,.36,.075,.166,.05),(-.44,.33,.12,.158,.034),(-.42,.3,.152,.15,.034),(-.2,.27,.184,.142,.034))):
        x, n = (a+b)*.5*l, round((b-a)*l/.2)
        f.box(x,0.,(z+h*.5)*l,(b-a)*l,w*l,h*l,'Smalto')
        f.box(x,0.,(z+h)*l,(b-a+.012)*l,(w+.012)*l,.006*l,'Lino')
        for s in (-1,1):
            g = f.child(x,s*w*.5*l,0.,90.+90.*s)
            for i in range(n):
                panel(g,(b-a)*l*((i+.5)/n-.5),-.006,(z+h*.52)*l,.1,.36*h*l,vetri[(3,4,5,2)[(i*7+k*3)%4]])
    bow = f.child(.27*l,0.,0.,90.)
    panel(bow,0.,-.006,.204*l,.12*l,.012*l,'Cristallo')
    f.box(.255*l,0.,.196*l,.05*l,.2*l,.026*l,'Smalto')
    for s in (-1,1):
        for i in range(4):
            f.lump((-.3+.1*i)*l,s*.082*l,.168*l,.032*l,.011*l,.011*l,'Arancio',n=6)
    f.prism([(-.36*l,.184*l),(-.27*l,.184*l),(-.3*l,.27*l),(-.38*l,.27*l)],-.04*l,.08*l,funnel[0])
    f.prism([(-.381*l,.27*l),(-.299*l,.27*l),(-.303*l,.284*l),(-.386*l,.284*l)],-.041*l,.082*l,funnel[1])
    f.box(-.33*l,0.,.24*l,.09*l,.086*l,.014*l,'Lino')
    f.tube((.2*l,0.,.21*l),(.18*l,0.,.3*l),.005*l,'Smalto',n=5)
    f.lump(.18*l,0.,.3*l,.006*l,.006*l,.006*l,'Fanale',n=5,bands=2)
    for i in range(9):
        f.lump((-.4+.09*i)*l,-.084*l,.127*l,.004*l,.004*l,.004*l,'Lampadina',n=4,bands=2)


def gru(f, h, raised, tone='Gru'):
    """Harbour gantry crane."""
    for d in (-.42,.42):
        for s in (-1,1):
            f.beam((s*.72,d,0.),(s*.36,d,.58*h),.12,.1,tone)
            f.box(s*.72,d,.07,.3,.2,.14,'Zinco')
        f.beam((-.62,d,.2*h),(.62,d,.2*h),.07,.07,tone)
        f.beam((-.68,d,.06*h),(.44,d,.45*h),.04,.05,'Zinco')
        f.beam((-1.9,d*.5,.58*h),(.9,d*.5,.58*h),.12,.09,tone)
        tip = (.9+(1.1 if raised else 2.3),d*.5,.58*h+(2. if raised else 0.))
        f.beam((.9,d*.5,.58*h),tip,.1,.08,tone)
        top = (-.1,d*.3,h)
        f.beam((-.36,d,.57*h),top,.08,.08,tone)
        f.beam((.36,d,.57*h),top,.08,.08,tone)
        for p in ((-1.8,d*.5,.6*h),tip):
            f.tube(top,p,.013,'Ghisa',n=3)
    f.box(-1.3,0.,.64*h,.6,.6,.24,'Zinco')
    f.box(.5,0.,.52*h,.3,.36,.2,'Giallo')
    f.lump(-.1,0.,h+.08,.05,.05,.06,'Rossa di via',n=5,bands=2)


def porto(rng):
    f = Frame('Porto • banchine')
    # Containers and the cruise terminal on the western quay.
    for x,d,n in ((-24.6,11.4,4),(-24.4,13.2,4),(-21.6,11.7,3),(-21.4,13.6,3),(-18.4,11.9,3),(-18.3,16.2,3),(-22.,16.4,4)):
        for i in range(2):
            for k in range(rng.randint(2,n)):
                f.box(x+i*1.34+rng.uniform(-.02,.02),d,quay+.13+.262*k,1.28,.52,.25,
                      rng.choice(('Rosso','Blu mare','Turchese','Arancio','Zinco','Verde','Lino','Mattone')))
    gru(f.child(-20.6,13.2,quay,14.),2.9,False)
    gru(f.child(-24.6,14.8,quay,14.),2.9,True)
    t = f.child(-15.2,12.2,quay,-6.)
    t.box(0.,0.,.6,4.4,1.5,1.2,'Calce')
    t.box(0.,0.,1.24,4.7,1.8,.08,'Zinco')
    t.box(0.,-.76,.66,4.1,.03,.6,vetri[4])
    for i in range(12):
        t.box(-2.+.36*i,-.79,.66,.03,.03,.62,'Smalto')
    # Ferry pier with its lamps, sheds and queues of lorries.
    for i in range(9):
        lampione(f.child(-5.4-2.9*i,27.6,quay),1.15,light=i in (0,3))
    for i in range(16):
        x = -6.6-1.25*i
        f.box(x,28.2,quay+.2,.86,.3,.28,rng.choice(('Lino','Blu mare','Lino','Rosso','Verde','Lino')))
        f.box(x+.52,28.2,quay+.14,.17,.27,.2,rng.choice(('Lino','Rosso','Blu mare')))
    f.box(-12.6,27.4,quay+.4,3.2,.9,.8,'Avorio')
    f.box(-12.6,27.4,quay+.83,3.4,1.1,.07,'Pietra chiara')
    for i in range(8):
        panel(f,-13.9+.37*i,26.94,quay+.42,.2,.34,vetri[2+i%4])
    ship = Frame('Traghetto',-7.7,24.2,sea+.06,180.)
    traghetto(ship,9.6)
    ship.light('Traghetto',(-1.,1.6,1.6),6.,.4,'ffe3b4')
    traghetto(Frame('Traghetto in rotta',3.9,49.4,sea+.03,-14.),4.6,'Verde',funnel=('Lino','Verde'))
    traghetto(Frame('Nave dei Balcani',-19.2,20.6,sea+.06,-3.),10.4,'Giallo','Blu notte',('Giallo','Lino'))
    for p,x,d,tone in ((f,1.55,38.2,'Verde di via'),(f,6.2,20.9,'Rossa di via')):
        g = p.child(x,d,-.6 if d > 30 else quay)
        lathe(g,[(0.,.16),(.12,.16),(.14,.09),(.72,.07),(.74,.12),(.79,.12)],'Verde' if d > 30 else 'Rosso')
        g.lump(0.,0.,.87,.07,.07,.09,tone,n=6)


def flotta(rng):
    """Boats at their moorings, then sails that shrink towards the horizon."""
    f = Frame('Porto Vecchio • gozzi')
    blues = ('Blu mare','Blu mare','Blu mare','Turchese','Cassetta','Lino')
    for i in range(12):
        d = 8.1+1.03*i
        gozzo(f.child(7.05+rng.uniform(-.1,.1)-.02*i,d,sea+.03,rng.uniform(-7.,7.)),rng.uniform(.92,1.18),rng.choice(blues),rng,True)
    for i in range(13):
        d = 6.3+.86*i
        gozzo(f.child(10.4+rng.uniform(-.08,.08),d,sea+.03,180.+rng.uniform(-8.,8.)),rng.uniform(.9,1.15),rng.choice(blues),rng,True)
    for x,d,l,yaw,tone in ((8.7,18.6,1.9,96.,'Blu mare'),(8.5,8.8,1.7,68.,'Blu mare'),(9.2,13.6,1.6,-104.,'Rosso'),(3.6,19.4,1.7,-86.,'Turchese')):
        peschereccio(f.child(x,d,sea+.03,yaw),l,tone,rng)
    m = Frame('Adriatico • barche')
    # Gozzi and a fishing boat waiting offshore, dressed for 8 May.
    flags = Random(1087)
    for i,(x,d,angle) in enumerate(((-.72,43.924,11.),(-3.709,44.7,-20.),(-4.309,48.1,26.),
                                     (.05,47.12,171.),(2.63,42.07,147.),(-2.397,42.24,-19.))):
        g = m.child(x,d,sea+.022,angle)
        if i:
            gozzo(g,1.474,'Turchese' if i%2 else 'Blu mare',flags,True)
            g.tube((.132,0,.162),(.132,0,.965),.015,'Lino',n=5)
            for j,cloth in enumerate(('Verde','Lino','Rosso')):
                g.box(.084-.097*j,.004,.887,.097,.019,.186,cloth)
            for u in (-.287,.341):
                g.tube((u,-.045,.147),(u,-.048,.299),.046,'Lino',.069,6)
                g.lump(u,-.051,.337,.036,.034,.043,'Pelle',n=6,bands=3)
        else:
            peschereccio(g,3.376,'Velluto',flags)
            for a,b in (((-1.395,0,.613),(-.965,0,1.539)),((-.965,0,1.539),(.067,0,2.07)),
                        ((.067,0,2.07),(1.638,0,.822))):
                n = 6 if a[0]<-.1 else 9
                last = a
                for j in range(n):
                    t = (j+1)/n
                    u,v,z = tuple(a[k]+t*(b[k]-a[k]) for k in range(3))
                    pt = (u,v,z-.129*sin(t*pi))
                    g.tube(last,pt,.009,'Cima',n=4)
                    g.face([last,(u-.044,.01,pt[2]-.184),pt],('Rosso','Lino','Verde','Giallo')[j%4])
                    if j%2==1:
                        g.lump(*pt,.029,.029,.029,'Lampadina',n=5,bands=2)
                    last = pt
            g.tube((-.965,0,.437),(-.965,0,1.54),.024,'Smalto',n=5)
            g.tube((-1.395,0,.41),(-1.395,0,.613),.014,'Legno',n=4)
            g.tube((1.638,0,.524),(1.638,0,.822),.014,'Legno',n=4)
            g.light('Peschereccio • festa',(-.307,-.182,1.491),5.3,.16,'ffcb70')
    for x,d,l,yaw,tone in ((-.9,35.4,1.35,24.,'Blu mare'),(7.6,37.4,1.2,38.,'Turchese'),(-1.8,46.,.86,12.,'Blu mare'),
                           (5.6,43.6,.92,-32.,'Giallo'),(8.8,47.6,.74,18.,'Rosso'),(1.2,54.4,.52,28.,'Blu mare'),(11.2,41.2,1.02,-12.,'Blu notte'),
                           (-4.6,53.2,.56,-20.,'Rosso'),(6.9,55.2,.46,8.,'Turchese'),(13.4,37.6,.94,30.,'Verde')):
        barca_a_vela(m.child(x,d,sea+.02,yaw),l,tone,1. if yaw > 0 else -1.)
    for x,d,l,yaw in ((2.2,25.2,1.5,152.),(-3.2,34.4,1.3,20.),(9.8,33.4,1.1,64.)):
        peschereccio(m.child(x,d,sea+.03,yaw),l,'Blu mare',rng)
    for x,d,l,kind,hull,a in ((-1.1,57.8,1.2,'container','27405c',pi+.1),(-12.6,57.,1.25,'cargo','7a2f2a',.12)):
        bd.put(bd.ship(l,kind,hull=hull),'Adriatico • navi in rada',x,d,sea,a,haze=.3)
    for i in range(9):
        barca_a_vela(m.child(13.1+.42*i,28.6+1.15*i,sea+.02,164.+rng.uniform(-5.,5.)),rng.uniform(.8,1.1),
                     rng.choice(('Blu mare','Rosso','Blu notte')),spread=False)


# --- Street furniture, people and planting -------------------------------------------------------

def lampione(f, h=1., globes=2, light=True, watts=4.):
    """The cast-iron lamps of the Lungomare, two globes on scrolled arms."""
    lathe(f,[(0.,.085*h),(.05*h,.085*h),(.08*h,.055*h),(.2*h,.036*h),(.24*h,.022*h),(.8*h,.016*h)],'Ghisa',6)
    spread = .15*h if globes == 2 else 0.
    for s in ((-1,1) if globes == 2 else (0,)):
        if s:
            f.line([(0.,0.,.7*h),(s*.1*h,0.,.72*h),(s*spread,0.,.82*h)],.012*h,'Ghisa',n=4)
        f.tube((s*spread,0.,.8*h),(s*spread,0.,.85*h),.02*h,'Ghisa',.045*h,n=6)
        f.lump(s*spread,0.,.92*h,.068*h,.068*h,.075*h,'Lampada',n=7)
    f.tube((0.,0.,.78*h),(0.,0.,(1.02 if globes == 2 else .84)*h),.012*h,'Ghisa',.004*h,n=4)
    if light:
        f.light('Lampione',(0.,-.02,.8*h),watts*h*h,.12*h,'ffc27c')


def lanterna(f, reach):
    """A wall lantern on its bracket, reach metres out along x."""
    f.line([(0.,0.,0.),(reach*.55,0.,.09),(reach,0.,.07)],.013,'Ghisa',n=4)
    f.tube((reach,0.,-.09),(reach,0.,.02),.032,'Lampada',.048,n=6)
    f.tube((reach,0.,.02),(reach,0.,.08),.068,'Ghisa',.012,n=6)


def persona(f, rng, h=.33):
    h *= rng.uniform(.88,1.1)
    cloth = rng.choice(('Lino','Lino','Blu mare','Rosso','Giallo','Turchese','Verde','Rosa','Lavanda','Blu notte','Arancio'))
    legs, skin = rng.choice(('Blu notte','Blu notte','Lino','Persiana bruna','Zinco')), rng.choice(('Pelle','Pelle','Pelle scura'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Capelli','Capelli','Noce','Canniccio','Lino')),.045*h,n=6)


def folla(name, spots, rng, h=.33):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.19
            persona(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


def auto(f, l, paint, van=False):
    """A small Italian car, nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,paint)
    top = .4*k if van else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],'Cristallo')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,paint)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Gomma',n=8)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Lampadina')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Rossa di via')


def vespa(f, paint):
    for u in (-.11,.11):
        f.tube((u,-.014,.04),(u,.014,.04),.04,'Gomma',n=7)
    f.box(-.09,0.,.11,.13,.07,.07,paint)
    f.box(-.08,0.,.155,.15,.06,.025,'Noce')
    f.box(.0,0.,.055,.12,.06,.018,paint)
    f.beam((.08,0.,.05),(.055,0.,.2),.05,.06,paint)
    f.tube((.055,-.06,.215),(.055,.06,.215),.008,'Ghisa',n=4)


def ombrellone(f, r, cloth, h=.46, table=True):
    f.tube((0.,0.,0.),(0.,0.,h+.12),.012,'Legno',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a),r*sin(a),h),(r*cos(b),r*sin(b),h),(0.,0.,h+.13)],cloth if i%2 or cloth == 'Lino' else 'Lino')
    if table:
        f.tube((0.,0.,.14),(0.,0.,.16),.12,'Lino',n=8)
        for i in range(3):
            a = 2.1*i+.4
            x, d = .2*cos(a), .2*sin(a)
            f.box(x,d,.075,.08,.08,.02,'Legno')
            f.box(x*1.2,d*1.2,.14,.06+.02*abs(sin(a)),.06+.02*abs(cos(a)),.13,'Legno')


def vaso(f, r, rng, kind='Leccio'):
    f.tube((0.,0.,0.),(0.,0.,r*1.3),r*.7,'Vaso',r,n=7)
    g = f.child(name='Terrace flowers • vasi')
    if kind == 'Brattea':
        g.lump(0.,0.,r*1.9,r*1.2,r*1.2,r,'Leccio 3',rng,n=6)
        for i in range(5):
            a = 2.4*i
            g.lump(r*.8*cos(a),r*.8*sin(a),r*(1.9+.12*i),r*.45,r*.45,r*.4,'Brattea %d'%(i%4),rng,n=5,bands=2)
    else:
        for i in range(6):
            leaf(g,(0.,0.,r*1.3),r*2.4,r*.7,2.4*i+rng.random(),r*1.6,'%s %d'%(kind,2+i%4))


def palma(f, h, rng, near=True):
    """A date palm. Feathered fronds near the basilica, plain folded ones farther off."""
    lean = rng.uniform(-.05,.05)*h
    r = .042*h**.6
    f.tube((0.,0.,-.02),(lean*.4,0.,h*.5),r*1.15,'Corteccia',r*.9,n=7 if near else 5)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.9,'Corteccia',r*.85,n=7 if near else 5)
    crown = f.child(lean,0.,h,name='Crown clusters • palme'+('' if near else ' lontane'))
    first = len(crown.parts.faces)
    crown.lump(0.,0.,0.,r*1.6,r*1.6,r*1.8,'Palma 1',rng,n=6)
    count = 22 if near else 13
    for i in range(count):
        a, y = 2.39996*i, i/(count-1.)
        length = .62*h**.55*rng.uniform(.86,1.12)*(1.-.22*y)
        mat = 'Palma %d'%min(6,int(1.2+3.4*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),length*((.5+.75*y)*t-(1.15-.55*y)*t*t)
        steps = 7 if near else 4
        spine = [at(j/steps) for j in range(steps+1)]
        for j in range(steps):
            p, q = spine[j], spine[j+1]
            u, v = [(.07 if near else .15)*length*sin(pi*(.08+.9*k/steps)) for k in (j,j+1)]
            for s in (-1,1):
                edge = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                crown.face([p,q,edge[1],edge[0]][::s],mat)
                if near and j:
                    leaf(crown,p,length*(.3-.022*j),length*.045,a+s*(1.15-.07*j),-length*(.1+.02*j),mat)
    crown.finish_crown(first)


def chioma(f, name, family, h, r, rng, count=7, flat=.62, trunk=True):
    """Broadleaf or pine crown made of sprays around a short trunk."""
    if trunk:
        f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Corteccia',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.4,.56)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*flat,
                    '%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


def pino(f, h, rng, name='Pinus pinea'):
    chioma(f,name,'Pino',h,.42*h,rng,6,.42)


# --- Houses --------------------------------------------------------------------------------------

grid, west, south = .2, -38., -78.
roofs = np.full((420,710),-9.)


def segna(loop, h):
    """Remember how tall the town is here, so nothing is drawn behind it."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(419,int((v-west)/grid))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(709,int((v-south)/grid))) for v in (min(ds),max(ds))]
    x = west+grid*(np.arange(i0,i1+1)+.5)[:,None]
    d = south+grid*(np.arange(j0,j1+1)+.5)[None,:]
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        mask &= (c-a)*(d-b)-(e-b)*(x-a) >= 0.
    part = roofs[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def quota(x, d):
    i, j = int((x-west)/grid), int((d-south)/grid)
    return roofs[i,j] if 0 <= i < 420 and 0 <= j < 710 else -9.


def visto(x, d, z, slack=.3):
    """Whether the camera sees a point over the houses in front of it."""
    u, v = -x, -(focus+d)
    n = hypot(u,v)
    return all(z+.268*s+slack > quota(x+u/n*s,d+v/n*s) for s in (.3,.6,.9,1.3,1.8,2.4,3.2,4.2,5.5,7.,9.))


def in_vista(x, d, z=1., margin=1.6):
    """Inside the full frame, with room for the camera to move."""
    u, top = lens.see(x,d,z)
    return abs(u) < 21.1+margin and top < 1.06


def verso(a, b):
    """How squarely a wall faces the camera."""
    x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    u, v = -x, -(focus+d)
    return ((b[1]-a[1])*u-(b[0]-a[0])*v)/max(1e-6,hypot(b[0]-a[0],b[1]-a[1])*hypot(u,v))


def muro(f, a, b):
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,0.,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])


def ringhiera(f, x, z, w, reach, rng, flowers=True):
    f.box(x,-reach*.5,z-.02,w,reach,.045,'Pietra chiara')
    f.box(x,-reach+.01,z+.2,w,.018,.018,'Ghisa')
    n = max(4,round(w/.075))
    for i in range(n+1):
        f.box(x+w*(i/n-.5),-reach+.01,z+.1,.011,.011,.2,'Ghisa')
    for s in (-1,1):
        f.box(x+s*w*.5,-reach*.5,z+.2,.018,reach,.018,'Ghisa')
    if flowers:
        g = f.child(name='Terrace flowers • balconi')
        for i in range(rng.randint(3,5)):
            u = x+w*rng.uniform(-.42,.42)
            g.lump(u,-reach-.01,z+.16,.055,.045,.06,rng.choice(('Leccio 4','Brattea 1','Brattea 2','Leccio 3','Brattea 3')),rng,n=5,bands=2)


def finestra(f, x, z, w, h, shut, rng, detail=True):
    if detail:
        f.box(x,-.004,z+h*.5,w+.07,.03,h+.07,'Pietra chiara')
        # Give the glazing its own depth above the light surround. The
        # previous 2 mm of relief vanished in the near houses at phone precision.
        panel(f,x,-.03,z+h*.5,w,h,vetro(rng))
    else:
        panel(f,x,-.012,z+h*.5,w,h,vetro(rng))
    how = rng.random()
    if how < .3:
        f.box(x,-.05,z+h*.5,w*.96,.018,h*.97,shut)
    elif how < .78:
        for s in (-1,1):
            f.box(x+s*w*.76,-.041,z+h*.5,w*.46,.02,h*.98,shut)


def facciata(f, a, b, top, rng, shut, detail=True, ground=True, gap=.62):
    """Windows, balconies and doors on the part of a wall that the camera can see."""
    look = verso(a,b)
    if look < .13:
        return
    if look < .3:
        detail, gap, rng = False, .86, Random(round(97*a[0]+13*b[1]))
    g, w = muro(f,a,b)
    if w < .55:
        return
    floors, bays = max(1,round((top-.05)/.68)), max(1,int(w/gap))
    step = (top-.06)/floors
    ox, od = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    ux, ud = (b[0]-a[0])/w, (b[1]-a[1])/w
    for j in range(floors):
        for i in range(bays):
            u = w*((i+.5)/bays-.5)
            x, d = ox+ux*u+ud*.12, od+ud*u-ux*.12
            z = step*j+step*.32
            if quota(x,d) > z or not visto(x,d,z+.3) or rng.random() < .13:
                continue
            if not j:
                if ground and rng.random() < .55:
                    arch(g.child(u),.27,.34,.1,.03,'Pietra chiara',rng.choice(('Porta','Porta',vetri[4],vetri[3],'Persiana verde')),n=5)
                    continue
                finestra(g,u,z,.17,.25,shut,rng,detail)
            elif j and detail and rng.random() < .3 and w/bays > .5:
                finestra(g,u,step*j+.05,.19,.42,shut,rng)
                ringhiera(g,u,step*j+.03,.44,.17,rng,rng.random() < .55)
            else:
                finestra(g,u,z,.17,.3,shut,rng,detail)
    if detail and rng.random() < .3:
        x = rng.choice((-1,1))*(w*.5-.07)
        g.tube((x,-.03,.05),(x,-.03,top),.016,'Coppi',n=4)


def corpo(f, loop, z, h, wall, floor, rail=.17, edge=.075):
    """Flat-roofed block. Its parapet hides a paved terrace. Returns the terrace outline."""
    inner = inset(loop,edge)
    if len(inner) != len(loop):
        prisma(f,loop,z,h,wall,floor)
        return []
    for a,b,c,e in zip(loop,loop[1:]+loop[:1],inner,inner[1:]+inner[:1]):
        f.face([(*a,z),(*b,z),(*b,h+rail),(*a,h+rail)],wall)
        f.face([(*a,h+rail),(*b,h+rail),(*e,h+rail),(*c,h+rail)],'Pietra chiara')
        f.face([(*e,h),(*c,h),(*c,h+rail),(*e,h+rail)],wall)
    f.face([(*p,h) for p in inner],floor)
    return inner


def bucato(f, w, rng):
    """Washing between two poles."""
    for s in (-1,1):
        f.tube((s*w*.5,0.,0.),(s*w*.5,0.,.42),.01,'Ghisa',n=4)
    f.line([(-w*.5,0.,.41),(0.,0.,.37),(w*.5,0.,.41)],.005,'Cima',n=3)
    n = max(3,int(w/.17))
    for i in range(n):
        if rng.random() < .12:
            continue
        x, k = w*((i+.5)/n-.5), w/n*.42
        z, h = .375+.09*abs(x)/w, rng.uniform(.13,.27)
        f.face([(x-k,0.,z),(x-k,-.02,z-h),(x+k,.015,z-h),(x+k,0.,z)],
               rng.choice(('Lino','Lino','Lino','Rosso','Celeste','Giallo','Rosa','Turchese','Blu mare','Lavanda')))


def pergola(f, w, l, rng, bloom):
    for x in (-w*.5,w*.5):
        for d in (-l*.5,l*.5):
            f.box(x,d,.24,.035,.035,.48,'Legno')
        f.box(x,0.,.49,.04,l+.08,.04,'Legno')
    n = round(l/.075)
    for i in range(n):
        f.box(0.,l*((i+.5)/n-.5),.52,w+.1,.04,.018,'Canniccio')
    f.box(0.,0.,.17,.32,.22,.025,'Legno')
    f.box(0.,0.,.08,.04,.04,.16,'Legno')
    for x,d in ((-.25,0.),(.25,0.)):
        f.box(x,d,.1,.1,.12,.03,'Lino')
        f.box(x*1.2,d,.17,.02,.12,.15,'Lino')
    if bloom:
        g = f.child(name='Bougainvillea • terrazze')
        for i in range(4):
            g.spray(-w*.5+rng.uniform(-.02,.16),l*rng.uniform(-.5,.5),rng.uniform(.3,.6),.17,.17,.15,
                    'Brattea %d'%rng.randint(0,3),rng,n=5,shades=['Brattea %d'%i for i in range(4)])


def rampicante(f, u, top, rng):
    """A climber on a house front that spills over the parapet."""
    g = f.child(u,name='Bougainvillea • muri')
    bloom, low = rng.random() < .5, top*rng.choice((0.,.3,.5))
    for i in range(9):
        t = i/8.
        x, z, r = (.05+.42*t**1.5)*rng.uniform(-1.,1.), low+.12+(top-low)*t, .16+.09*t
        if bloom and i%4 != 1:
            g.spray(x,-.1,z,r,.12,r*.9,'Brattea %d'%rng.randint(0,2),rng,n=5,shades=['Brattea %d'%k for k in range(4)])
        else:
            g.spray(x,-.08,z,r,.11,r*.9,'Leccio %d'%rng.randint(1,3),rng,n=5)


def terrazza(f, roof, h, rng, near):
    """What Bari keeps on its roofs: washing, tanks, aerials, chairs and pots."""
    room = inset(roof,.2)
    if len(room) < 3 or area(room) < .25:
        return
    xs, ds = [p[0] for p in room], [p[1] for p in room]
    taken = []
    def spot(r):
        for _ in range(14):
            x, d = rng.uniform(min(xs),max(xs)), rng.uniform(min(ds),max(ds))
            if inside(room,x,d) and quota(x,d) < h+.4 and all(hypot(x-a,d-b) > r+q for a,b,q in taken):
                taken.append((x,d,r))
                return f.child(x,d,h,rng.uniform(-18.,18.)+turn*(rng.random() < .5))
    size = area(room)
    if size > .9 and rng.random() < .34:
        g = spot(.5)
        if g:
            bucato(g,rng.uniform(.8,1.2),rng)
    if size > 1.3 and near and rng.random() < .3:
        g = spot(.5)
        if g:
            pergola(g,.8,.66,rng,rng.random() < .55)
    elif near and rng.random() < .16:
        g = spot(.34)
        if g:
            ombrellone(g,.34,rng.choice(('Lino','Rosso','Turchese','Giallo','Verde')))
    if rng.random() < .42:
        g = spot(.17)
        if g:
            tone = rng.choice(('Lino','Lino','Cassetta','Zinco'))
            if rng.random() < .6:
                g.tube((0.,0.,.05),(0.,0.,.27),.1,tone,n=8)
                g.box(0.,0.,.025,.2,.2,.05,'Tufo')
            else:
                g.tube((-.14,0.,.15),(.14,0.,.15),.09,tone,n=8)
                g.box(0.,0.,.04,.16,.12,.08,'Tufo')
    if rng.random() < .4:
        g = spot(.1)
        if g:
            g.tube((0.,0.,0.),(0.,0.,.62),.008,'Zinco',n=3)
            for k,w in ((.6,.12),(.55,.17),(.5,.22)):
                g.box(0.,0.,k,w,.008,.008,'Zinco')
    if rng.random() < .42:
        g = spot(.12)
        if g:
            g.tube((0.,0.,0.),(0.,0.,.13),.009,'Zinco',n=3)
            g.tube((0.,0.,.15),(.035,-.05,.18),.09,'Lino',.085,n=8)
    if rng.random() < .3:
        g = spot(.13)
        if g:
            g.box(0.,0.,.1,.2,.12,.17,'Lino')
            panel(g,-.02,-.062,.1,.12,.12,'Zinco')
    if rng.random() < .34:
        g = spot(.13)
        if g:
            g.box(0.,0.,.16,.15,.15,.32,rng.choice(('Calce','Tufo')))
            g.box(0.,0.,.34,.21,.21,.04,'Cotto')
    if near:
        for _ in range(rng.choice((0,1,2,3))):
            g = spot(.09)
            if g:
                vaso(g,.06,rng,rng.choice(('Leccio','Palma','Brattea')))


def abitazione(f, lot, h, rng, wall, near, palette=('Persiana verde','Persiana grigia','Persiana bruna','Persiana azzurra')):
    """One house of the old town with its rooms on the roof."""
    x, d = middle(lot)
    roof = corpo(f,lot,0.,h,wall,rng.choice(('Chianche','Chianche','Lastrico','Lastrico','Calce','Guaina','Chianca scura','Cotto','Cotto')))
    if not in_vista(x,d,h):
        return
    shut = rng.choice(palette)
    for a,b in zip(lot,lot[1:]+lot[:1]):
        facciata(f,a,b,h,rng,shut)
        if verso(a,b) > .3 and rng.random() < .35:
            g, w = muro(f,a,b)
            g.box(0.,-.02,h-.03,w,.06,.05,'Pietra chiara')
    green = Random(round(31*x-57*d))
    for a,b in zip(lot,lot[1:]+lot[:1]):
        g, w = muro(f,a,b)
        px, pd = (a[0]+b[0])*.5+(b[1]-a[1])*.2/w, (a[1]+b[1])*.5-(b[0]-a[0])*.2/w
        if near and verso(a,b) > .35 and w > 1.1 and quota(px,pd) < .5*h and visto(px,pd,.7*h) and green.random() < .5:
            rampicante(g,w*green.choice((-1,1))*green.uniform(.1,.34),h+.17,green)
            break
    if not roof:
        return
    if rng.random() < .58 and area(roof) > 1.7:
        part = tidy(inset(cut(roof,rng,0.)[rng.randrange(2)],.012))
        if part and area(part) > .4:
            rise = h+rng.uniform(.52,.68)
            segna(part,rise)
            upper = corpo(f,part,h,rise,rng.choice((wall,'Calce','Calce')),rng.choice(('Chianche','Guaina','Lastrico')),.08,.05)
            for a,b in zip(part,part[1:]+part[:1]):
                if verso(a,b) > .35 and quota((a[0]+b[0])*.5+(b[1]-a[1])*.12,(a[1]+b[1])*.5-(b[0]-a[0])*.12) < rise-.2:
                    g, w = muro(f,a,b)
                    if w > .5:
                        panel(g,-w*.2,-.008,h+.21,.17,.38,rng.choice((shut,'Porta',vetro(rng,True))))
                        if w > .9:
                            finestra(g,w*.22,h+.17,.2,.22,shut,rng,False)
            if upper and rng.random() < .5:
                terrazza(f,upper,rise,rng,False)
    terrazza(f,roof,h,rng,near)


churches = ((6.7,-33.4,-9.),(-10.6,-33.6,7.))         # where the lanes leave room for them
quarters = {
    'San Marco': [[(-34.,-74.),(.9,-74.),(.4,-55.),(-14.,-52.6),(-34.,-51.)]],
    'Carmine': [[(-34.,-50.),(-14.,-51.6),(.2,-54.),(-1.7,-41.),(-16.,-38.6),(-34.,-37.)]],
    'Arco Basso': [[(-34.,-36.),(-16.,-37.6),(-2.,-40.),(-4.2,-28.4),(-18.,-26.),(-34.,-25.)]],
    'Piazza San Nicola': [[(-34.,-24.),(-18.,-25.),(-4.6,-27.4),(-7.2,-19.4),(-15.2,-15.8),(-34.,-13.)]],
    'Santa Scolastica': [[(-34.,-12.),(-15.4,-14.4),(-14.,-8.),(-13.6,-2.),(-34.,-1.)],
                         [(-34.,0.),(-13.6,-1.),(-13.2,3.4),(-20.,6.4),(-34.,7.)]],
    'Palazzo di Città': [[(3.5,-74.),(24.,-74.),(23.,-52.),(12.,-51.),(2.9,-53.6)]],
    'Lombardi': [[(2.7,-52.6),(12.,-50.),(22.6,-51.),(21.6,-36.),(10.,-35.),(.9,-38.6)]],
    'Odegitria': [[(.6,-37.4),(10.,-34.),(8.8,-27.),(2.6,-23.),(-1.6,-26.6)]],
    'Mercantile': [[(10.8,-34.),(20.8,-35.),(17.8,-23.),(14.4,-13.),(12.6,-13.),(9.8,-25.)],
                   [(12.2,-11.4),(14.,-11.4),(12.8,-5.4),(11.4,-5.4)],
                   [(7.4,-9.6),(10.6,-10.6),(10.3,-5.2),(8.6,-4.4)]],
}


def vecchia(rng):
    """Bari Vecchia, a maze of blocks on either side of the lane that climbs to the basilica."""
    homes = []
    for name,loops in quarters.items():
        for loop in loops:
            for lot in isolati(loop,rng):
                lot = tidy(inset(lot,.012),.42)
                if not lot or area(lot) < 1. or sottile(lot):
                    continue
                x, d = middle(lot)
                if any(abs(p[0]-a) < 1.75 and -1.9 < p[1]-b < 3.6 for p in lot+[(x,d)] for a,b,_ in churches):
                    continue
                h = rng.uniform(1.8,2.9)-.6*exp(-((x+3.)/9.)**2-((d+15.)/9.)**2)-(.5 if d > -2. else 0.)
                wall = rng.choice(('Calce','Calce','Calce','Calce','Avorio','Avorio','Crema','Crema','Tufo','Rosa antico','Rosa antico','Ocra','Celeste','Terra'))
                if rng.random() < .25 and spazio(lot,x,d) > .9 and in_vista(x,d):
                    giardino(Frame('Bari Vecchia • '+name),lot,Random(round(97*x+13*d)))
                    segna(lot,.5)
                    continue
                homes.append((name,lot,h,wall))
                segna(lot,h)
    for name,lot,h,wall in homes:
        x, d = middle(lot)
        abitazione(Frame('Bari Vecchia • '+name),lot,h,Random(round(97*x+13*d)),wall,-52. < d < 2. and abs(x) < 20.)


def giardino(f, lot, rng):
    """A walled garden with orange trees, a palm or a pergola in the middle of the roofs."""
    inner = corpo(f,lot,0.,.06,'Calce','Prato secco',.62,.1)
    x, d = middle(lot)
    room = inset(lot,.62)
    if not inner or len(room) < 3:
        return
    tall = rng.random() < .55 and not (1. < x < 9. and d > -31.)   # no palm hides the cathedral
    if tall:
        palma(f.child(x,d,.06),rng.uniform(3.,3.8),rng)
    else:
        chioma(f.child(x,d,.06),'Courtyard trees • agrumi',rng.choice(('Leccio','Leccio','Pino')),rng.uniform(2.6,3.2),
               min(1.05,.9*spazio(lot,x,d)),rng,9)
    for a,b in [(a+(x-a)*.1,b+(d-b)*.1) for a,b in room]:
        chioma(f.child(a,b,.06),'Courtyard trees • agrumi',rng.choice(('Leccio','Ulivo')),rng.uniform(.9,1.3),.5,rng,5)


# --- Shores, streets and the ground --------------------------------------------------------------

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
    out, walked, last = [], 0., None
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


# The old walls look over the port. Beyond the harbour the seafront sweeps round a long bay
# and the ground sinks with distance, so the far quays do not stand like a viaduct.
mura = [(-50.,9.4),(-24.,9.4),(-20.,8.8),(-15.4,9.6),(-11.,11.4),(-6.,11.8),(0.,10.6),(4.6,8.),(6.7,5.),(7.4,2.6)]
riva = curva([(10.9,2.6),(11.2,9.),(11.4,15.),(12.2,21.),(13.7,27.),(15.4,33.),(16.7,39.),(17.,44.),(16.2,48.4),
              (14.2,52.),(11.4,55.),(8.6,57.),(6.4,58.2)],.7)
corso = curva([(28.,-58.),(24.2,-36.),(20.4,-23.),(17.,-13.),(14.6,-5.),(13.3,2.4)],.7)
molo = [(3.,8.7),(4.6,7.8),(6.5,21.4),(5.2,21.7)]
punta = [(-60.,37.6),(-22.,38.2),(-13.,40.6),(-8.6,42.),(-7.9,43.4),(-11.,45.4),(-17.,47.5),(-24.,51.),(-32.,56.),(-44.,60.),(-60.,61.)]
petruzzelli_at, provincia_at = (17.4,17.6), (20.2,29.6)


def suolo(d):
    t, last = [min(1.,max(0.,v)) for v in ((d-14.)/34.,(d-50.)/8.6)]
    return -.56*t*t*(3.-2.*t)-.4*last*last*(3.-2.*last)


def sponda(p, r, z=0.):
    """A point r metres to the right of a sampled line, z above the ground."""
    x, d = p[0]+r*sin(p[2]), p[1]-r*cos(p[2])
    return x, d, z+suolo(d)


def nastro(f, line, r0, r1, z, mat):
    for p,q in zip(line,line[1:]):
        f.face([sponda(p,r0,z),sponda(p,r1,z),sponda(q,r1,z),sponda(q,r0,z)][::1 if r1 < r0 else -1],mat)


def entro(line, x, d):
    """Distance to the right of a sampled line, and its nearest sample."""
    p = min(line,key=lambda p: (p[0]-x)**2+(p[1]-d)**2)
    return (x-p[0])*sin(p[2])-(d-p[1])*cos(p[2]), p


def lontano(d):
    """How far the city shrinks on its way to the horizon."""
    t = min(1.,max(0.,(d-4.)/54.))
    return 1.-.62*(t*t*(3.-2.*t))**.7


def terra():
    f = Frame('Road bed')
    prisma(f,[(-50.,-75.),(16.,-75.),(16.,2.6),(7.4,2.6),*reversed(mura[:-1])],sea-.3,0.,'Muraglia','Basole')
    prisma(f,[(7.4,1.4),(11.4,1.4),(11.4,5.1),(7.7,5.1)],sea-.3,-.012,'Muraglia','Basole')
    f.face([(16.,-75.,-.006),(60.,-75.,-.006),(60.,2.6,-.006),(16.,2.6,-.006)],'Chianche')
    f.face([(10.9,2.6,sea-.3),(16.,2.6,sea-.3),(16.,2.6,-.006),(10.9,2.6,-.006)],'Banchina')
    for (x,d,_),(y,e,_) in zip(riva,riva[1:]):
        a, b = suolo(d)-.006, suolo(e)-.006
        f.face([(x,d,a),(60.,d,a),(60.,e,b),(y,e,b)],'Chianche' if d < 47. else 'Prato secco')
        f.face([(y,e,sea-.3),(x,d,sea-.3),(x,d,a),(y,e,b)],'Banchina')
    x, d, _ = riva[-1]
    f.face([(x,d,suolo(d)-.006),(60.,d,suolo(d)-.006),(60.,59.4,suolo(59.4)-.006),(x+2.4,59.4,suolo(59.4)-.006)],'Prato secco')
    prisma(f,[(-60.,9.),(-16.4,10.4),(-14.8,17.4),(-60.,18.4)],sea-.3,quay,'Banchina','Asfalto')
    prisma(f,[(-60.,26.8),(-4.2,26.),(-4.2,28.5),(-60.,29.8)],sea-.3,quay,'Banchina','Asfalto')
    prisma(f,molo,sea-.3,quay,'Muraglia','Chianche')
    prisma(f,punta,sea-.3,-.72,'Scogliera','Sabbia')
    prisma(f,inset(punta,.8),-.72,-.64,'Sabbia','Prato secco')
    prisma(f,[(-9.,41.5),(1.8,37.6),(2.1,38.6),(-8.6,42.6)],sea-.3,-.66,'Scogliera','Banchina')


wakes = ((3.9,49.4,-14.,4.6,1.),(2.2,25.2,152.,1.5,1.),(-3.2,34.4,20.,1.3,1.),(9.8,33.4,64.,1.1,1.),(3.6,19.4,-86.,1.7,1.),
         (8.5,8.8,68.,1.,.7),(-.9,35.4,24.,.9,.4),(7.6,37.4,38.,.8,.4),(5.6,43.6,-32.,.7,.4))


def mare():
    """Turquoise over the shallows, deep blue in the roads, paler bands of wind towards the horizon."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.3),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0c4a6e')
    ramp.color_ramp.elements[1].color = color('1f7da6')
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
    for label,tone in (('Secca','3fb9b6'),('Vento','6fb3cf')):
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
    fields = {'Foam':[],'Secca':[],'Vento':[],'Sole':[],'Alba':[]}
    beach = [p for p in riva if p[1] > 35.]
    def onda(i,j):
        x = (i-120)*.3
        d = 1.2+(horizon-1.2)*(j/250.)**1.1
        roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        froth = 0.
        for a,b,yaw,l,power in wakes:
            c, s = cos(radians(yaw)), sin(radians(yaw))
            back, side = -((x-a)*c+(d-b)*s)-.2*l, abs((d-b)*c-(x-a)*s)
            if back > -.6*l and side < 2.*l:
                k = max(0.,back)
                edge = exp(-((side-.13*l-.2*k)/(.07+.03*k))**2)*(back > 0. or side > .1*l)
                froth = max(froth,power*(edge+.9*exp(-(side/(.1*l+.04*k))**2)*(back > 0.))*exp(-k/(1.8*l+1.)))
        lee = min(1.,max(0.,(x-6.6)/4.))*exp(-((d-10.)/13.)**2)
        off = -entro(beach,x,d)[0]-1.4 if x > 2. and d > 34. else 9.
        shelf = exp(-max(0.,off)/1.9)
        surfline = exp(-((off-.12-.1*sin(1.9*x+.8*d))/.12)**2)+.5*exp(-((off-.75-.2*sin(1.3*x))/.14)**2)
        far = min(1.,max(0.,(d-20.)/38.))
        u = x*lens.scale(d)
        fields['Foam'].append(min(1.,froth+.8*surfline*(d > 38.)))
        fields['Secca'].append(min(1.,.8*exp(-max(0.,d-11.)/5.)*min(1.,max(0.,(x+13.)/3.))+.45*lee+.9*shelf+.3*exp(-((d-37.)/3.)**2)*(x < -10.)))
        fields['Vento'].append(max(0.,min(.62,(.1+.5*far)*(.5+.5*sin(.62*d+.9*sin(.11*x+.4)+.07*x)*cos(.31*d-.05*x+1.))+.1*far)))
        for label,sun_at in (('Sole',sunset),('Alba',sunrise)):
            fields[label].append(exp(-((u-sun_at)/(.42+.034*max(0.,horizon-d)))**2)*min(1.,max(0.,(d-12.)/16.)))
        z = .013*sin(.8*x+3.3*d+roll)+.008*cos(.947*x-5.2*d+.67*roll)+.02*fields['Foam'][-1]
        return xyz(x,d,sea+z)
    ob = grid_mesh('Adriatico',240,250,onda,'Fjord')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


def mare_aperto():
    """Open water behind the horizon. It only shows when a tilt lifts the eye over the near sea."""
    bs = surface('Mare aperto','000000',1.).node_tree.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value = 0.
    bs.inputs['Emission Strength'].default_value = 1.
    for frame,phase in moments:
        tone = {'dawn':'5f7f9e','day':'99b8cc','evening':'7c9db8','dusk':'2b4d80','night':'05335f'}[phase]
        key(bs.inputs['Emission Color'],'default_value',color(tone),frame)
    d, top = 138., lens.see(0.,horizon,sea)[1]+.0008
    (x,z), (y,_) = lens.at(-42.,top,d), lens.at(42.,top,d)
    Frame('Valley • mare aperto').face([(x,d,z-14.),(y,d,z-14.),(y,d,z),(x,d,z)],'Mare aperto')


def parapetto(f, line, z, mat='Muraglia', h=.26):
    for (a,b),(c,e) in zip(line,line[1:]):
        g, w = muro(f,(a,b),(c,e))
        g.box(0.,0.,z+h*.5-.01,w+.06,.16,h,mat)
        g.box(0.,0.,z+h+.01,w+.1,.22,.05,'Pietra chiara')


def lungomare(rng):
    """The promenade with its parapet, two rows of globes, palms, cars and the beach at the far end."""
    f = Frame('Lungomare • passeggiata')
    near = [p for p in riva if p[1] < 47.4]
    nastro(f,near,.24,1.25,.016,'Basola chiara')
    nastro(f,near,1.25,2.95,.005,'Asfalto')
    nastro(f,near,2.95,3.5,.016,'Basola chiara')
    # Past the beach the road turns inland behind the pines of the last headland.
    away = curva([sponda(near[-9],2.1)[:2],sponda(near[-1],2.1)[:2],(17.9,51.6),(18.6,55.),(20.2,59.2)],.7)
    nastro(f,away,-.72,.72,.011,'Asfalto')
    for i,p in enumerate(near):
        k = lontano(p[1])
        a = degrees(p[2])
        f.child(*sponda(p,.12),a).box(.35,0.,.12,.72,.18,.24,'Pietra chiara')
        if i%4 == 1:
            lampione(f.child(*sponda(p,.46,.01),a),1.1*k**.6,light=i%8 == 1 and p[1] < 42.,watts=5.)
        if i%4 == 3 and p[1] > 5.:
            palma(f.child(*sponda(p,3.12),rng.uniform(0.,360.)),1.5*k*rng.uniform(.9,1.15),rng,False)
        if i%2 == 0 and rng.random() < .62:
            side = rng.random() < .5
            auto(f.child(*sponda(p,1.72 if side else 2.46,.005),a+(0. if side else 180.)),.82*k,
                 rng.choice(('Lino','Lino','Rosso','Blu mare','Zinco','Blu notte','Celeste','Giallo')))
    # Pane e Pomodoro, the town beach.
    sand = [p for p in riva if 36.5 < p[1] < 56.6]
    def tide(i):
        return min(1.,i/5.,(len(sand)-1-i)/5.)*(1.35+.25*sin(.7*i))
    for i in range(len(sand)-1):
        for a,b,za,zb in ((0.,.45,0.,-.24),(.45,1.,-.24,sea-.06)):
            corners = []
            for k,r,z in ((i,a,za),(i,b,zb),(i+1,b,zb),(i+1,a,za)):
                x, d, g = sponda(sand[k],-r*tide(k))
                corners.append((x,d,g+z+.003 if z > -.5 else z))
            f.face(corners,'Sabbia')
    for i in range(3,len(sand)-4):
        for r in (.3,.62):
            if rng.random() < .75:
                x, d, g = sponda(sand[i],-r*tide(i)+rng.uniform(-.06,.06))
                ombrellone(f.child(x,d,g-.04-.3*r),.15,('Rosso','Lino','Turchese','Giallo')[(i+int(4*r))%4],.2,False)
    folla('Lungomare • gente',[(*sponda(p,rng.uniform(.6,1.1),.016),rng.randint(1,3)) for p in near[:52] if rng.random() < .55],rng,.3)


def muraglia(rng):
    f = Frame('Muraglia')
    parapetto(f,mura[1:],0.)
    parapetto(f,[(3.1,8.9),(5.24,21.5),(6.4,21.3)],quay)
    for i,(x,d) in enumerate(((-13.,10.2),(-8.6,11.3),(-3.4,11.),(2.4,9.),(5.4,6.2),(6.6,3.6))):
        lampione(f.child(x,d,0.,rng.uniform(-30.,30.)),1.,light=i > 2)
    for i in range(5):
        lampione(f.child(3.9+.36*i,9.4+2.8*i,quay,80.),.95,light=i%2 == 0)
    for i in range(14):
        d = 9.+.9*i
        f.box(4.6+.142*(d-8.)-.34,d,quay+.06,.24,.18,.12,rng.choice(('Cassetta','Cassetta','Arancio','Lino','Turchese')))
    # Rocks and tetrapods on the weather side of the breakwater and round the point.
    for i in range(150):
        t = rng.random()
        x, d = (-8.8+10.9*t,42.7-4.1*t) if i%3 == 0 else (-8.9+10.7*t,41.35-3.9*t)
        s = rng.uniform(.08,.26)
        f.lump(x,d+rng.uniform(-.3,.12),sea+rng.uniform(.0,.24),s*rng.uniform(.9,1.6),s,s*rng.uniform(.8,1.3),
               rng.choice(('Scogliera','Scogliera','Banchina','Muraglia')),rng,n=5)
    for i in range(46):
        t = i/45.
        x, d = (-7.8-3.2*t,42.6+2.9*t) if i%2 else (6.5+4.6*t,58.1-3.1*t)
        s = rng.uniform(.2,.42)*(1. if i%2 else .7)
        f.lump(x+rng.uniform(-.2,.2),d+rng.uniform(-.2,.2),sea+.12,s*1.3,s,s,'Scogliera',rng,n=5)
    folla('Muraglia • gente',[(4.1+.13*(d-8.),d,quay,rng.randint(1,2)) for d in (10.2,12.,14.8,17.,19.6)]+
          [(x,d,0.,rng.randint(1,3)) for x,d in ((4.,7.2),(5.2,5.8),(6.2,3.4),(2.2,8.6),(-4.,10.4),(6.8,1.6),(8.4,.6),(9.8,.4))],rng)


def viale(rng):
    """Corso Vittorio Emanuele, the palm-lined seam between the old town and the straight streets of Murat."""
    f = Frame('Corso Vittorio Emanuele')
    nastro(f,corso,-1.9,-1.25,.016,'Basola chiara')
    nastro(f,corso,-1.25,-.32,.009,'Asfalto')
    nastro(f,corso,-.32,.32,.022,'Basola chiara')
    nastro(f,corso,.32,1.25,.009,'Asfalto')
    nastro(f,corso,1.25,1.95,.016,'Basola chiara')
    for i,p in enumerate(corso):
        if p[1] < -40.:
            continue
        a = degrees(p[2])
        if i%4 == 0:
            palma(f.child(p[0],p[1],0.,rng.uniform(0.,360.)),rng.uniform(1.5,1.9),rng,p[1] > -26.)
        if i%4 == 2:
            for r in (-1.45,1.45):
                lampione(f.child(*sponda(p,r,.01),a+90.),1.05,light=-30. < p[1] and i%8 == 2,watts=5.)
        if i%2:
            for r,flip in ((-.8,0.),(.8,180.)):
                if rng.random() < .62:
                    auto(f.child(*sponda(p,r,.009),a+flip),.84,rng.choice(('Lino','Rosso','Blu mare','Zinco','Blu notte','Celeste','Giallo','Lino')),rng.random() < .15)
    folla('Corso • gente',[(*sponda(p,rng.choice((-1.6,1.6)),.016),rng.randint(1,3)) for p in corso[24:] if rng.random() < .5],rng)


def palazzo(f, lot, base, h, rng, k):
    """A straight-sided house of the Murat quarter. f stands at the level of its street."""
    x, d = middle(lot)
    wall = rng.choice(('Avorio','Avorio','Crema','Rosa antico','Ocra','Calce','Calce','Tufo','Celeste','Terra'))
    if d > 40.:
        prisma(f,lot,-.3,h,wall,rng.choice(('Guaina','Chianche','Cotto')))
        roof = []
    else:
        roof = corpo(f,lot,-.3,h,wall,rng.choice(('Guaina','Chianche','Chianche','Cotto')),.15*k,.07)
    if not in_vista(x,d,base+h):
        return
    shut = rng.choice(('Persiana verde','Persiana grigia','Persiana bruna','Lino'))
    for a,b in zip(lot,lot[1:]+lot[:1]):
        look = verso(a,b)
        if look < (.13 if d < 36. else .3):
            continue
        g, w = muro(f,a,b)
        floors, bays = max(2,round(h/(.6*k))), max(1,int(w/((.52 if look > .3 else .8)*k)))
        for j in range(floors):
            z = h*(j+.5)/floors
            for i in range(bays):
                u = w*((i+.5)/bays-.5)
                px, pd = (a[0]+b[0])*.5+(b[0]-a[0])*u/w+(b[1]-a[1])/w*.1, (a[1]+b[1])*.5+(b[1]-a[1])*u/w-(b[0]-a[0])/w*.1
                if quota(px,pd) > base+z-.1 or not visto(px,pd,base+z,.2):
                    continue
                panel(g,u,-.012,z,.19*k,.32*k,vetro(rng))
                if d < 26. and look > .3 and rng.random() < .6:
                    for s in (-1,1):
                        g.box(u+s*.15*k,-.014,z,.08*k,.02,.32*k,shut)
                if d < 26. and look > .3 and j and rng.random() < .3:
                    g.box(u,-.09,z-.19*k,.4*k,.18,.04,'Pietra chiara')
                    g.box(u,-.17,z-.08*k,.4*k,.015,.2*k,'Ghisa')
        if d < 30.:
            g.box(0.,-.03,h-.04,w,.08,.07,'Pietra chiara')
    if roof and area(roof) > .8:
        x, d = middle(roof)
        if rng.random() < .5:
            f.box(x,d,h+.2*k,.6*k,.5*k,.4*k,rng.choice(('Calce',wall)))
            f.box(x,d,h+.41*k,.68*k,.58*k,.04,'Pietra chiara')
        if d < 12.:
            terrazza(f,roof,h,rng,False)


def murat(rng):
    """Straight streets run away from the eye between the corso and the bay."""
    lots, wild = [], Random(5)
    kept = ((petruzzelli_at[0]-.3,petruzzelli_at[1]-1.9,2.2,4.6),(*provincia_at,2.3,2.2))
    for u0,u1 in ((9.6,14.8),(15.9,20.2),(21.1,25.),(25.8,30.)):
        d = -34.
        while d < 60.:
            k = lontano(d)
            length = 4.5*k*rng.uniform(.9,1.15)
            block = [((u+(.55*sin(.13*e+.4*u) if u > 16. else 0.))/lens.scale(e),e+.05*u) for u,e in ((u0,d),(u1,d),(u1,d+length),(u0,d+length))]
            x, m = middle(block)
            for line,margin in ((corso,2.05),(riva,4. if m < 47. else 2.4)):
                if block and (line is riva or m < 6.) and (line is corso or m > 0.):
                    p = min(line,key=lambda p: (p[0]-x)**2+(p[1]-m)**2)
                    c, s = cos(p[2]), sin(p[2])
                    block = half(block,-s,c,-(p[0]*s-p[1]*c)-margin)
            block = tidy(half(block,0.,1.,59.2))
            for lot in isolati(block,rng,5.4*k*k,False) if block and area(block) > .5 else []:
                lot = tidy(inset(lot,.008))
                if not lot or area(lot) < .5*k*k or any(abs(p[0]-a) < w and abs(p[1]-b) < l for p in lot+[middle(lot)] for a,b,w,l in kept):
                    continue
                if m > 44. and (rng.random() < .24+.022*(m-44.) or abs(middle(lot)[0]-18.6) < .8 and m > 48.):
                    continue
                h = rng.uniform(2.,3.3)*k*(1.45 if rng.random() < .07 and m < 44. else 1.)*(1. if m < 44. else wild.uniform(.4,.74)*(1.8 if wild.random() < .13 else 1.))
                if not sottile(lot,.45):
                    lots.append((lot,h,k))
                    segna(lot,suolo(m)+h)
            d += length+.95*k
    for lot,h,k in lots:
        x, d = middle(lot)
        palazzo(Frame('Murat • '+('isolati' if d < 8. else 'lungomare' if d < 34. else 'San Pasquale'),0.,0.,suolo(d)),lot,suolo(d),h,rng,k)
    f = Frame('Murat • strade')
    via = curva([((20.65+.55*sin(.13*e+8.26))/lens.scale(e),e+1.03) for e in range(-34,61,5)],.7)
    nastro(f,[p for p in via if p[1] > 46.],-.46,.46,.004,'Chianche')
    for p in via:
        side = wild.choice((-1,1))
        if -30. < p[1] < 44. and wild.random() < .5:
            auto(f.child(*sponda(p,.23*side,.002),degrees(p[2])+(0. if side > 0 else 180.)),.72*lontano(p[1]),
                 wild.choice(('Lino','Rosso','Blu mare','Zinco','Lino','Giallo','Celeste')))
    # The square in front of the Petruzzelli.
    x, d = petruzzelli_at
    for i,(a,b) in enumerate(((-1.7,-3.9),(1.5,-4.1),(-1.8,-5.4),(1.4,-5.7))):
        palma(f.child(x+a,d+b,suolo(d+b)),1.7,rng,False)
        lampione(f.child(x+.6*a,d+b-.5,suolo(d+b)),1.,light=i == 0)
    folla('Petruzzelli • gente',[(x+a,d+b,suolo(d+b),3) for a,b in ((-.8,-3.4),(.5,-3.9),(-.2,-4.9),(1.1,-3.1),(-1.2,-4.6),(.3,-5.9))],rng,.3)
    # Pines and gardens thicken towards the last headland.
    planted = 0
    while planted < 130:
        d = 59.-16.*rng.random()**1.5
        x = rng.uniform(7.,16.) if rng.random() < .5 else rng.uniform(7.,34.)
        if entro(riva,x,d)[0] > (3.8 if d < 47.4 else .45) and max(quota(x+i,d+j) for i in (-.4,0.,.4) for j in (-.4,0.,.4)) < -5. and abs(x-18.4) > 1.:
            pino(f.child(x,d,suolo(d)),rng.uniform(.55,.95),rng,'Pinus pinea • levante')
            planted += 1


def ponente(rng):
    """Punta San Cataldo with the fair, the old stadium and the first beaches of the north-west."""
    f = Frame('San Cataldo • fiera')
    z = -.64
    for i,(x,d,w,l) in enumerate(((-15.2,42.9,2.6,1.),(-18.2,42.4,2.4,1.),(-21.2,42.,2.6,1.1),(-24.4,42.,2.6,1.1),(-16.6,44.7,2.4,1.),(-27.6,42.4,2.6,1.1))):
        h = .5+.08*(i%3)
        f.box(x,d,z+h*.5,w,l,h,'Calce')
        f.shape([(x+w*.51*s,d-l*.54*cos(pi*j/6),z+h+.26*sin(pi*j/6)) for s in (-1,1) for j in range(7)],
                [(j,j+7,j+8,j+1) for j in range(6)]+[tuple(range(6,-1,-1)),tuple(range(7,14))],('Zinco','Rame','Coppi')[i%3])
        for j in range(6):
            panel(f,x+w*((j+.5)/6-.5),d-l*.5-.01,z+.25,.26,.24,vetri[2+(i+j)%4])
        segna([(x-w*.5,d-l*.5),(x+w*.5,d-l*.5),(x+w*.5,d+l*.5),(x-w*.5,d+l*.5)],z+h)
    for s in (-1,1):
        f.box(-13.+.55*s,42.4,z+.55,.26,.3,1.1,'Stucco')
    f.box(-13.,42.4,z+1.05,1.5,.34,.2,'Stucco')
    for i in range(7):
        x = -14.6-.9*i
        f.tube((x,41.1,z),(x,41.1,z+1.),.012,'Zinco',n=3)
        f.face([(x,41.1,z+.98),(x+.3,41.12,z+.95),(x+.3,41.12,z+.76),(x,41.1,z+.78)],('Verde','Lino','Rosso','Blu mare','Giallo')[i%5])
    # Arena della Vittoria.
    g = f.child(-21.6,46.6,z)
    points = [(q*1.32*cos(2*pi*i/28),q*sin(2*pi*i/28),h) for q,h in ((1.9,0.),(1.9,.52),(1.72,.56),(1.2,.08)) for i in range(28)]
    g.shape(points,[(28*j+i,28*j+(i+1)%28,28*j+28+(i+1)%28,28*j+28+i) for j in range(3) for i in range(28)],'Pietra chiara')
    g.face([(1.21*1.32*cos(2*pi*i/28),1.21*sin(2*pi*i/28),.07) for i in range(28)],'Leccio 4')
    for i in range(17):
        a, b = [2*pi*(13+i+j)/28 for j in (0,1)]
        h, w = muro(g,(2.508*cos(a),1.9*sin(a)),(2.508*cos(b),1.9*sin(b)))
        for u in (-.25,.25):
            arch(h.child(u*w,-.012,.06),.36*w,.18,.1,.025,'Pietra chiara',vetri[2+i%3],n=5)
    segna([(-21.6+2.5*cos(2*pi*i/12),46.6+1.9*sin(2*pi*i/12)) for i in range(12)],z+.5)
    town = Frame('San Cataldo • case')
    for _ in range(230):
        x, d = rng.uniform(-36.,-9.5), rng.uniform(40.6,59.)
        k = lontano(d)
        w, l, h = rng.uniform(.9,1.7)*k*1.2, rng.uniform(.8,1.3)*k*1.2, rng.uniform(.9,2.3)*k
        lot = [(x-w*.5,d-l*.5),(x+w*.5,d-l*.5),(x+w*.5,d+l*.5),(x-w*.5,d+l*.5)]
        if not all(inside_any(punta,*p,.9) for p in lot) or any(quota(*p) > -5. for p in lot+[(x,d)]) or (d < 46. and -29.2 < x < -13.):
            continue
        segna(inset(lot,-.24),z+h)
        prisma(town,lot,z,z+h,rng.choice(('Calce','Avorio','Crema','Rosa antico','Calce')),rng.choice(('Guaina','Chianche','Cotto')))
        n, m = max(2,round(h/(.55*k))), max(2,int(w/(.42*k)))
        for j in range(n):
            for i in range(m):
                panel(town,x+w*((i+.5)/m-.5),d-l*.5-.01,z+h*(j+.5)/n,.17*k,.26*k,vetro(rng))
    trees = Frame('San Cataldo • lampioni')
    for i in range(11):
        lampione(trees.child(-10.8-2.1*i,41.9 if i < 1 else 41.3-.24*i if i < 9 else 39.4,z),.7,1,light=i in (0,5))
    planted = 0
    while planted < 84:
        x, d = rng.uniform(-31.,-9.), rng.uniform(39.2,54.)
        if inside_any(punta,x,d,.7) and all(quota(x+i,d+j) < -5. for i in (-.5,0.,.5) for j in (-.5,0.,.5)) and hypot(x+9.5,d-43.1) > 1.3:
            pino(trees.child(x,d,z),rng.uniform(.7,1.1)*lontano(d)*1.6,rng,'Pinus pinea • ponente')
            planted += 1


def inside_any(loop, x, d, margin=0.):
    """Even-odd test for an outline that may be concave, kept clear of its edges."""
    odd, near = False, 1e9
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        if (b > d) != (e > d) and x < a+(d-b)*(c-a)/(e-b):
            odd = not odd
        n = max(1e-9,(c-a)**2+(e-b)**2)
        t = min(1.,max(0.,((x-a)*(c-a)+(d-b)*(e-b))/n))
        near = min(near,hypot(x-a-t*(c-a),d-b-t*(e-b)))
    return odd and near > margin


# --- Around the basilica -------------------------------------------------------------------------

def arco(f, w, h, depth, wall, rng):
    """A room bridging the lane, carried on an arch."""
    for s in (-1,1):
        f.box(s*(w*.5+.15),depth*.5,.6,.3,depth,1.2,wall)
    spandrel(f,w,.95,.42,depth,wall,1.52)
    arch(f,w,.95,.42,.05,'Pietra chiara',n=9)
    f.box(0.,depth*.5,1.52+(h-1.52)*.5,w+.6,depth,h-1.52,wall)
    f.box(0.,depth*.5,h+.03,w+.7,depth+.1,.07,'Pietra chiara')
    for x in ((-.42,.42) if w > 1.4 else (0.,)):
        finestra(f,x,1.66,.2,.32,'Persiana verde',rng)
    f.tube((w*.5-.1,-.02,1.3),(w*.5-.1,-.2,1.36),.01,'Ghisa',n=4)
    f.lump(w*.5-.1,-.2,1.28,.045,.045,.06,'Lampada',n=6)
    f.light('Arco',(w*.5-.1,-.3,1.1),6.,.08,'ffbf78')


def luminaria(f, w, h, rng):
    """Festival lights for San Nicola: a painted lattice arch studded with bulbs."""
    r = w*.5
    tones = ('Lampadina','Lampadina','Verde di via','Rossa di via','Lampadina')
    for s in (-1,1):
        f.box(s*r,0.,(h-r)*.5,.05,.05,h-r,'Luminaria')
        f.box(s*(r+.2),0.,(h-r)*.5,.045,.045,h-r,'Luminaria')
        for k in range(6):
            z = (h-r)*(k+.5)/6
            f.beam((s*r,0.,z-.12),(s*(r+.2),0.,z+.12),.022,.022,'Lino')
            f.lump(s*(r+.1),-.03,z,.024,.024,.024,tones[k%5],n=4,bands=2)
    n = 18
    for q in (r,r+.2):
        line = [(-q*cos(pi*i/n),0.,h-r+q*sin(pi*i/n)) for i in range(n+1)]
        for a,b in zip(line,line[1:]):
            f.beam(a,b,.036,.036,'Luminaria')
    for i in range(n):
        a = pi*(i+.5)/n
        f.beam((-r*cos(a-.05),0.,h-r+r*sin(a-.05)),(-(r+.2)*cos(a+.05),0.,h-r+(r+.2)*sin(a+.05)),.02,.02,'Lino')
        f.lump(-(r+.1)*cos(a),-.03,h-r+(r+.1)*sin(a),.026,.026,.026,tones[i%5],n=4,bands=2)
        f.lump(-(r+.2)*cos(a),-.03,h-r+(r+.2)*sin(a),.02,.02,.02,'Lampadina',n=4,bands=2)
    for i in range(8):
        a = pi*i/4
        f.lump(.16*cos(a),-.03,h+.42+.16*sin(a),.024,.024,.024,tones[i%5],n=4,bands=2)
        f.beam((0.,0.,h+.42),(.2*cos(a),0.,h+.42+.2*sin(a)),.024,.024,'Rosso')


def san_gregorio():
    """The little Romanesque church that shares the court."""
    f = Frame('San Gregorio',-10.6,-6.4,0.,turn)
    f.prism([(-1.05,0.),(1.05,0.),(1.05,1.5),(.56,1.86),(.56,2.05),(0.,2.42),(-.56,2.05),(-.56,1.86),(-1.05,1.5)],0.,.2,'Pietra di Trani')
    f.box(0.,1.7,1.02,1.1,3.2,2.04,'Pietra di Trani')
    f.box(0.,1.7,.74,2.06,3.2,1.48,'Pietra di Trani')
    tetto(f,.56,.1,3.4,2.04,2.36,.06)
    for s in (-1,1):
        a, b, c, e = (s*1.1,.1,1.48), (s*1.1,3.36,1.48), (s*.55,3.36,1.84), (s*.55,.1,1.84)
        tegole(f,*((a,b,c,e) if s > 0 else (b,a,e,c)))
        arch(f.child(s*.72),.24,.36,.12,.035,'Pietra chiara','Porta')
        monofora(f,s*.72,.86,.14,.3,vetri[2],.025)
        archetti(f,(s*1.,1.5),(s*.56,1.82),.13)
        archetti(f,(s*.52,2.02),(0.,2.34),.13)
        for i in range(4):
            monofora(f.child(s*1.03,1.7,0.,90.*s),(i-1.5)*.72,.74,.12,.32,vetri[2+i%2],.025)
    arch(f,.32,.5,.16,.045,'Pietra chiara','Porta')
    ring(f.child(0.,-.01,1.52),.2,.045,'Pietra chiara',12)
    f.face([(.16*cos(pi*i/6),-.012,1.52+.16*sin(pi*i/6)) for i in range(12)],vetri[3])
    croce(f,0.,.1,2.42,.26)


def santa_scolastica():
    """The convent on the bastion: plain tufa walls round a cloister, and a small bell gable."""
    f = Frame('Santa Scolastica',-11.4,6.5,0.,9.)
    for x,d,w,l,h in ((0.,-1.05,4.6,1.,1.75),(0.,1.15,4.6,.9,1.6),(-1.85,0.,.9,1.4,1.6),(1.85,0.,.9,1.4,1.68)):
        f.box(x,d,h*.5,w,l,h,'Tufo')
        f.box(x,d,h+.03,w+.1,l+.1,.07,'Pietra chiara')
    for g,w in ((f.child(0.,-1.55),4.6),(f.child(2.3,0.,0.,90.),2.9)):
        for i in range(round(w/.62)):
            x = w*((i+.5)/round(w/.62)-.5)
            monofora(g,x,.95,.2,.42,vetri[1+i%4],.03)
            if i%2:
                arch(g.child(x),.24,.34,.12,.03,'Pietra chiara','Porta')
        g.box(0.,-.03,.76,w,.06,.05,'Pietra chiara')
    f.box(1.2,-1.2,2.05,.9,.16,.6,'Tufo')
    f.prism([(.7,2.35),(1.7,2.35),(1.2,2.7)],-1.28,.16,'Pietra chiara')
    for s in (-1,1):
        arch(f.child(1.2+.2*s,-1.29,1.9),.2,.2,.1,.03,'Pietra chiara','Ombra')
    segna([world(f,*p) for p in ((-2.3,-1.55),(2.3,-1.55),(2.3,1.6),(-2.3,1.6))],1.7)


def statua(f):
    """San Nicola in bronze, mitred, one hand raised in blessing."""
    f.box(0.,0.,.06,.8,.8,.12,'Basola chiara')
    lathe(f,[(.12,.24),(.2,.24),(.22,.19),(.56,.17),(.58,.21),(.64,.21)],'Pietra chiara',4,pi/4)
    lathe(f,[(.64,.13),(.9,.1),(1.1,.11),(1.18,.05)],'Bronzo',8)
    f.lump(0.,0.,1.23,.05,.05,.065,'Bronzo',n=7)
    lathe(f,[(1.26,.05),(1.32,.055),(1.4,.01)],'Bronzo',6)
    f.tube((.1,-.02,1.06),(.2,-.08,1.22),.026,'Bronzo',n=5)
    f.tube((-.16,-.04,.64),(-.16,-.04,1.38),.012,'Bronzo',n=5)
    f.tube((-.09,0.,1.06),(-.16,-.04,.98),.026,'Bronzo',n=5)


def portico():
    """The pilgrims' portico closes the court on the west."""
    f = Frame('Portico dei Pellegrini',-13.2,-9.6,0.,58.)
    f.box(0.,.95,.72,5.4,.9,1.44,'Pietra esposta')
    for i in range(8):
        f.box(-2.7+5.4*i/7,.12,.65,.17,.22,1.3,'Pietra di Trani')
    for i in range(7):
        g = f.child(-2.7+5.4*(i+.5)/7)
        spandrel(g,.63,.72,.31,.2,'Pietra di Trani',1.3)
        arch(g,.63,.72,.31,.04,'Pietra chiara')
    f.box(0.,.12,1.36,5.4,.296,.16,'Pietra di Trani')
    tegole(f,(-2.8,-.1,1.42),(2.8,-.1,1.42),(2.8,1.42,1.86),(-2.8,1.42,1.86))
    for x in (-1.5,1.5):
        f.light('Portico',(x,.5,1.),1.6,.12,'ffc27c')


def ape(f, paint):
    """The three-wheeled van of every southern lane, loaded with crates."""
    f.box(.2,0.,.2,.22,.26,.24,paint)
    f.box(.21,0.,.36,.16,.23,.1,'Cristallo')
    f.box(.2,0.,.42,.22,.26,.025,paint)
    f.box(-.12,0.,.17,.44,.3,.05,paint)
    f.tube((.27,-.02,.05),(.27,.02,.05),.05,'Gomma',n=7)
    for s in (-1,1):
        f.tube((-.16,s*.13,.05),(-.16,s*.16,.05),.05,'Gomma',n=7)
        f.box(-.12,s*.145,.24,.44,.015,.1,paint)
    for i,tone in enumerate(('Arancio','Verde','Giallo','Rosso')):
        f.box(-.27+.1*i,.0,.24,.085,.22,.08,'Canniccio')
        for s in (-1,0,1):
            f.lump(-.27+.1*i,.065*s,.29,.04,.036,.025,tone,n=5,bands=2)


vicolo = curva([(2.2,-74.),(1.6,-54.),(-.5,-40.),(-3.1,-27.5),(-5.4,-19.5),(-6.6,-14.)],.5)


def cassa_armonica(f):
    """The bandstand put up for the feast of the saint, all painted lattice and bulbs."""
    lathe(f,[(0.,1.),(.2,1.)],'Luminaria',8,lid=False)
    lathe(f,[(.2,1.05),(.27,1.05)],'Lino',8)
    for i in range(8):
        a, b = pi/8+i*pi/4, pi/8+(i+1)*pi/4
        p, q = [(.9*cos(t),.9*sin(t)) for t in (a,b)]
        f.tube((*p,.27),(*p,1.3),.026,'Lino',n=5)
        for z,r in ((.52,.016),(1.3,.036),(1.42,.026)):
            f.tube((*p,z),(*q,z),r,'Luminaria',n=4)
        g, w = muro(f,p,q)
        for k in range(5):
            u = w*((k+.5)/5-.5)
            f.lump(p[0]+(q[0]-p[0])*(k+.5)/5,p[1]+(q[1]-p[1])*(k+.5)/5,1.36,.026,.026,.026,'Lampadina',n=4,bands=2)
            g.box(u,0.,.4,.012,.012,.24,'Lino')
        rib = [((.96*cos(t)**.8)*cos(a),(.96*cos(t)**.8)*sin(a),1.42+.62*sin(t)) for t in (0.,.35,.7,1.05,1.36)]+[(0.,0.,2.08)]
        f.line(rib,.022,'Luminaria' if i%2 else 'Rosso',n=4)
        for x,d,z in rib[1:-1]:
            f.lump(x,d,z+.03,.026,.026,.026,('Lampadina','Verde di via','Rossa di via')[i%3],n=4,bands=2)
    for z,r in ((1.65,.86),(1.86,.6)):
        lathe(f,[(z,r),(z+.03,r)],'Lino',8,lid=False)
    f.lump(0.,0.,2.16,.07,.07,.1,'Lampada',n=7)
    f.light('Cassa armonica',(0.,0.,1.1),7.,.3,'ffd9a0')
    # The band is waiting under the lights. Leave the front open for
    # a conductor with the first page of music on a black stand.
    for j in range(7):
        a = radians(-12.+34.*j)
        g = f.child(.621*cos(a),.591*sin(a),.27,34.*j-109.)
        for s in (-1,1):
            g.tube((s*.051,.021,.0),(s*.026,.0,.239),.024,'Blu notte',n=4)
            g.tube((s*.07,.0,.335),(s*.086,-.118,.244),.023,'Lino',n=5)
        g.tube((0,0,.208),(0,0,.376),.058,'Lino',.084,n=7)
        g.lump(0,-.012,.418,.043,.046,.052,'Pelle',n=6)
        g.tube((0,-.015,.438),(0,0,.476),.06,'Blu notte',.075,n=7)
        if j==2:
            g.tube((0,-.016,.231),(0,-.164,.231),.123,'Velluto',n=9)
            g.tube((0,-.164,.231),(0,-.176,.231),.115,'Lino',n=9)
        else:
            g.tube((.012,-.047,.388),(.086,-.171,.293),.012,'Oro',.021,7)
            g.tube((.086,-.171,.293),(.085,-.262,.302),.021,'Oro',.076,8)
    h = f.child(0.,-.411,.269)
    persona(h.child(turn=180.),Random(815),.5)
    h.tube((0,.154,0),(0,.154,.311),.015,'Ghisa',n=5)
    h.box(0,.154,.337,.223,.027,.137,'Ghisa')
    h.box(0,.133,.341,.191,.012,.109,'Lino')


def processione():
    """A gilded canopy coming down from the basilica to the waterfront.
    The two poles rest on the shoulders of four pairs of bearers."""
    f = Frame('Festa di San Nicola',-5.718,-10.163,.017,60.)
    oro, rosso = 'Oro','Velluto'
    for s in (-1,1):
        x = .267*s
        f.tube((x,-.903,.346),(x,.903,.346),.027,'Noce',n=7)
        for j,d in enumerate((-.786,-.523,.523,.786)):
            g = f.child(x+.073*s,d,0.)
            for t in (-1,1):
                g.tube((.054*t,.044*t,.018),(.023*t,0.,.211),.022,'Blu notte',.029,5)
            g.tube((0.,0.,.18),(0.,0.,.352),.051,'Lino',.075,7)
            g.tube((0.,0.,.216),(0.,0.,.247),.059,rosso,n=7)
            g.tube((-.057*s,0,.317),(-.07*s,-.094,.287),.02,'Lino',n=5)
            g.tube((-.07*s,-.094,.287),(-.071*s,-.129,.349),.016,'Pelle',n=5)
            g.tube((.06*s,0,.316),(.057*s,.048,.205),.02,'Pelle',n=5)
            g.lump(0.,-.012,.38,.041,.041,.053,'Pelle',n=6)
            g.tube((0.,-.004,.402),(0.,0.,.443),.044,'Capelli' if j%2 else 'Lino',.041,7)
        for sign in (-1,1):
            g = f.child(.34*s,.32*sign)
            lathe(g,[(.363,.045),(.592,.054),(.678,.024),(1.289,.024),(1.35,.065)],oro,8)
            for h in (.646,1.209):
                g.tube((0,0,h),(0,0,h+.06),.04,'Lampadina',n=7)
    for z,w,h,m in ((.386,.842,.072,oro),(.487,.746,.132,rosso),(.571,.791,.044,oro)):
        f.box(0,0,z,w,w,h,m)
    for k in range(14):
        t = 2*pi*k/14.
        f.lump(.294*cos(t),.294*sin(t),.619,.074,.06,.059,('Rosa','Rosso','Lino')[k%3],n=5,bands=2)
    lathe(f,[(.596,.145),(.659,.134),(.936,.109),(.981,.144),(1.034,.078)],rosso,10)
    f.box(0,-.121,.824,.064,.039,.386,'Lino')
    f.box(0,-.133,.928,.228,.035,.044,oro)
    f.lump(0,-.013,1.092,.068,.07,.09,'Pelle',n=8)
    f.lump(0,-.058,1.057,.061,.043,.066,'Lino',n=7)
    lathe(f,[(1.123,.071),(1.196,.091),(1.285,.018)],oro,7)
    f.tube((-.099,0,.986),(-.191,-.084,1.092),.043,rosso,.029,6)
    f.tube((.088,0,.978),(.176,-.079,.858),.042,'Lino',n=6)
    f.tube((.176,-.074,.594),(.176,-.074,1.219),.013,oro,n=5)
    ring(f.child(.176,-.074,1.217),.054,.018,oro,9,.019)
    f.box(0.,0.,1.36,.853,.841,.076,rosso)
    f.box(0.,0.,1.403,.892,.88,.029,oro)
    lathe(f,[(1.416,.412),(1.524,.37),(1.618,.256),(1.693,.083),(1.71,.03)],rosso,10)
    for i in range(10):
        a = i*pi/5
        f.line([(r*cos(a),r*sin(a),h) for h,r in ((1.414,.414),(1.532,.374),(1.624,.266),(1.698,.083))],.013,oro,n=4)
    croce(f,0.,0.,1.699,.244)
    f.light('Baldacchino',(0.,-.206,1.27),1.77,.109,'ffca80')
    f.light('Fiaccole',(-1.19,-1.16,1.918),16.,.316,'ffbe63',(0.,0.,.961))
    # Lantern bearers at the head of the procession.
    for s in (-1,1):
        g = f.child(.398*s,-1.312)
        lathe(g,[(.018,.09),(.269,.049),(.336,.067)],'Lino',7)
        g.lump(0.,0.,.39,.042,.043,.052,'Capelli',n=7)
        g.tube((0.,0.,.308),(.083*s,-.093,.284),.024,'Lino',n=6)
        h = g.child(.083*s,-.093)
        lathe(h,[(.104,.012),(.706,.014),(.731,.058)],oro,6)
        lathe(h,[(.731,.047),(.862,.074)],'Lampada',5)
        lathe(h,[(.862,.081),(.929,.014)],oro,5)
    people = Random(805)
    for i in range(15):
        d = 1.86-.306*i
        for s in (-1,1):
            if people.random()<.16:
                continue
            g = f.child(s*people.uniform(.946,1.295),d+people.uniform(-.052,.052),0.,-90*s)
            persona(g,people,.411)
    for i in range(11):
        persona(nave.child((-.156,.17)[i%2],-1.094-.152*i,.02,name='Pellegrini'),people,.389)


def bancarella(f, cloth, rng):
    for x in (-.32,.32):
        for d,z in ((-.2,.44),(.2,.54)):
            f.box(x,d,z*.5,.02,.02,z,'Legno')
    f.box(0.,0.,.2,.62,.36,.05,'Legno')
    for i in range(5):
        x = -.36+.144*(i+.5)
        f.face([(x-.072,-.3,.4),(x+.072,-.3,.4),(x+.072,.26,.57),(x-.072,.26,.57)],cloth if i%2 else 'Lino')
    for i in range(6):
        f.box(-.25+.1*i,rng.uniform(-.08,.08),.25,.08,.16,.06,rng.choice(('Giallo','Rosso','Arancio','Canniccio','Verde','Rosa')))


def corte(rng):
    """The paved court: trees, benches, tables, pilgrims and the way in from the lane."""
    f = Frame('Corte del Catapano')
    g = nave.child(name='Corte del Catapano')
    # Pale bands lead from the lane and along the flank to the portals.
    for x,d,w,l in ((0.,-4.2,1.1,7.),(6.1,5.6,.5,13.4),(-1.2,-7.9,13.4,.5),(9.4,5.6,.4,13.4),(3.,-3.6,.34,7.6),(-3.,-3.6,.34,7.6)):
        g.box(x,d,.004,w,l,.028,'Basola chiara')
    statua(f.child(1.1,-12.6,0.,-24.))
    for x,d,h in ((3.7,-7.9,2.05),(5.1,-5.4,1.85),(6.35,-2.2,2.1),(2.5,-10.6,1.7)):
        f.child(x,d).tube((0.,0.,0.),(0.,0.,.09),.3,'Pietra chiara',n=10)
        palma(f.child(x,d,.05,rng.uniform(0.,360.)),h,rng)
    for x,d,h in ((-9.6,-14.6,1.5),(-11.9,-14.,1.6),(-12.4,-6.,1.7),(.6,-19.8,1.45),(2.4,-20.6,1.5),(-8.6,3.2,1.8),(-7.4,6.4,1.7),(-11.2,1.4,1.7),(-9.9,-1.2,1.4)):
        g = f.child(x,d)
        g.tube((0.,0.,0.),(0.,0.,.14),.38,'Pietra chiara',n=10)
        chioma(g.child(z=.1),'Olive crowns • corte','Ulivo',h,.72,rng,9,.72)
    cassa_armonica(f.child(-1.7,-15.7))
    for i in range(6):
        bancarella(f.child(-10.1+.52*i,-11.9-.62*i,0.,-40.+90.),('Rosso','Verde','Blu mare')[i%3],rng)
    for x,d,a in ((2.2,-6.8,58.),(4.3,-3.6,58.),(-2.,-13.4,10.),(-4.4,-14.8,-20.),(6.9,-.4,60.)):
        g = f.child(x,d,0.,a)
        g.box(0.,0.,.12,.66,.2,.05,'Pietra chiara')
        for s in (-1,1):
            g.box(s*.24,0.,.05,.09,.17,.1,'Pietra chiara')
    for i in range(9):
        x, d = 1.6+.62*(i%5)+.2*(i//5), -14.9+.52*(i//5)+.08*i
        ombrellone(f.child(x,d,0.,rng.uniform(0.,360.)),.3,'Lino',.44)
    for x,d,a,on in ((-7.2,-12.4,0.,1),(-3.4,-15.6,0.,1),(.6,-9.4,58.,1),(3.2,-5.2,58.,1),(5.7,-1.2,58.,1),
                     (-10.6,-9.2,0.,1),(3.9,-12.4,0.,1),(7.6,-11.,0.,0),(9.,-1.4,0.,1),(-.6,-20.4,0.,1)):
        lampione(f.child(x,d,0.,a),1.02,light=bool(on),watts=8.)
    crowd = [(-6.3,-9.6,3),(-5.4,-11.,2),(-7.6,-10.4,2),(-3.6,-11.6,4),(-1.6,-9.2,2),(.2,-12.2,3),(1.9,-8.6,2),(3.,-3.4,3),(4.4,-1.4,2),(-4.9,-13.6,3),
             (-9.2,-10.8,3),(-7.9,-12.6,2),(-6.7,-14.2,3),(-.4,-14.2,3),(-3.,-14.9,3),(-1.4,-17.4,2),(-5.8,-7.6,2),(-3.4,-9.4,2),(1.6,-13.6,2),
             (5.6,-7.4,2),(7.3,-3.6,3),(-9.,1.4,2),(-7.6,9.6,2),(-9.6,3.8,3),(-10.8,-12.4,2),(6.4,.8,2),(8.3,-9.,2),(9.4,-8.4,3),(-.4,-7.2,2),(-2.8,-17.,2),(8.9,-.4,3)]
    folla('Corte • gente',[(x,d,.016,n) for x,d,n in crowd if hypot(x+5.718,d+10.163)>2.16],rng)
    processione()


def strada(rng):
    """Arches, festival lights, washing and tables on the lane."""
    f = Frame('Strada San Nicola')
    for i,p in enumerate(vicolo):
        a = degrees(p[2])-90.
        x, d = p[0], p[1]
        if i == 42:
            arco(f.child(x,d,0.,a),2.05,2.3,1.4,'Avorio',rng)
        if i in (56,66,77):
            # Slim flying arches prop the houses against each other.
            g = f.child(x,d,0.,a)
            spandrel(g,2.3,1.22,.4,.24,'Calce',1.76)
            arch(g,2.3,1.22,.4,.04,'Pietra chiara',n=9)
        if i in (88,96,104,112):
            luminaria(f.child(x,d,0.,a),2.,2.2,rng)
        if i in (47,52,60,63,71,81):
            # A line of sheets from one side to the other, above head height.
            g = f.child(x,d,1.32,a)
            g.line([(-1.14,0.,.3),(0.,0.,.22),(1.14,0.,.3)],.006,'Cima',n=3)
            for k in range(9):
                u = -.96+.24*k
                if rng.random() < .85:
                    z = .225+.07*abs(u)
                    g.face([(u-.1,0.,z),(u-.1,-.02,z-.26),(u+.1,.02,z-.28),(u+.1,0.,z)],rng.choice(('Lino','Lino','Celeste','Rosso','Giallo','Rosa','Turchese')))
        if i%9 == 4 and 30 < i < 112:
            s = 1 if i%2 else -1
            lanterna(f.child(*sponda(p,s*1.06,1.3),a),-s*.2)
            f.light('Lanterna',(*sponda(p,s*.45,1.15),),19.,.12,'ffbf78')
        if i in (63,69,77):
            # Orecchiette drying in front of the doors of Arco Basso.
            g = f.child(*sponda(p,.8,0.)[:2],0.,a)
            g.box(0.,0.,.2,.34,.7,.03,'Legno')
            for s in (-1,1):
                g.box(0.,s*.28,.09,.26,.03,.19,'Legno')
                g.box(0.,s*.17,.225,.28,.28,.02,'Canniccio')
                for k in range(9):
                    g.lump(-.09+.09*(k%3),s*.17-.08+.08*(k//3),.245,.03,.027,.014,'Giallo' if k%4 == 0 else 'Avorio',n=5,bands=2)
            persona(g.child(.3,0.,0.,90.),rng,.3)
        if i in (36,43,56,61,84,90):
            vespa(f.child(*sponda(p,(-.86,.86)[i%2],0.)[:2],0.,rng.uniform(60.,110.)),rng.choice(('Turchese','Rosso','Lino','Giallo')))
        if i in (49,74,98):
            for s in (-1,1):
                vaso(f.child(*sponda(p,s*.96,0.)[:2]),.1,rng,rng.choice(('Leccio','Brattea','Palma')))
    x, d, a = vicolo[54]
    ape(f.child(x+.35,d,0.,degrees(a)),'Celeste')
    ape(f.child(4.6,-14.6,0.,24.),'Verde')
    folla('Strada • gente',[(p[0]+rng.uniform(-.6,.6),p[1],0.,rng.randint(1,3)) for p in vicolo[24:118] if rng.random() < .4],rng)


def luci():
    """Floodlights on the pale stone. The rest of the town makes do with its lamps."""
    f = nave
    for x in (-2.2,2.2):
        f.light('Facciata',(x,-2.53,.16),39.,.4,'ffd3a0',(x*.45,0.,3.2))
    for x in (2.,6.2,9.6):
        f.light('Fianco',(6.6,x,.1),30.,.35,'ffcb92',(3.4,x+.4,2.4))
    f.light('Transetto',(7.6,11.6,.1),31.,.35,'ffcb92',(3.9,11.4,3.2))
    f.light('Torre nord',(-5.6,-2.6,.1),22.,.3,'ffd3a0',(-3.7,0.,3.6))
    f.light('Torre sud',(4.4,-2.8,.1),17.,.3,'ffd3a0',(3.7,0.,3.))
    g = Frame('Luci',5.5,-19.6,0.,turn)
    g.light('Campanile',(-3.2,4.4,2.6),30.,.3,'ffd3a0',(-1.9,7.,6.))
    g.light('San Sabino',(-.6,-2.6,.1),20.,.3,'ffd3a0',(0.,0.,2.2))
    g.light('Tiburio',(2.7,5.,2.8),15.,.25,'ffd3a0',(.6,7.,4.))


def vicoli(rng):
    """Lanterns in the side lanes, wherever the camera can look down between the walls."""
    f = Frame('Vicoli • lanterne')
    lit = []
    while len(lit) < 14:
        x, d = rng.uniform(-19.,19.), rng.uniform(-47.,-13.)
        if (quota(x,d) > -5. or not visto(x,d,.9,.1) or abs(lens.see(x,d,1.)[0]) > 20. or min(hypot(x-a,d-b) for a,b,_ in vicolo) < 2.4
                or any(hypot(x-a,d-b) < 3.4 for a,b in lit) or entro(corso,x,d)[0] > -2.6):
            continue
        lit.append((x,d))
        wall = next((u for u in (.15*k*s for k in range(1,12) for s in (-1,1)) if quota(x+u,d) > 1.4),None)
        if wall is None:
            lit.pop()
            continue
        x += wall-(.24 if wall > 0. else -.24)
        lanterna(f.child(x+(.28 if wall > 0. else -.28),d,1.2),-.28 if wall > 0. else .28)
        f.light('Lanterna',(x,d-.05,1.06),9.,.09,'ffbf78')


# -------------------------------------------------------------------------------------------------

rng = Random(1087)
haze(['Calce','Avorio','Crema','Tufo','Rosa antico','Ocra','Celeste','Terra','Pietra chiara','Coppi','Cotto','Chianche','Lastrico','Guaina','Asfalto',
      'Basola chiara','Prato secco','Banchina','Scogliera','Sabbia','Stucco','Zinco','Smalto','Lino','Muraglia','Rosso','Blu mare',*vetri],8.,64.,.42)
haze(['Corteccia',*('%s %d'%(k,i) for k in ('Pino','Leccio','Palma') for i in range(7))],22.,70.,.34)
city_paving(material('Basole'),.74,.46,radians(turn))
waterline = lens.see(0.,horizon,sea)[1]+.001
bd.mountains('Gargano',[(-24,.9),(-21,1.2),(-18.4,1.46),(-16,1.3),(-13.6,1.12),(-11,.74),(-8.4,.42),(-6.,.16),(-4.6,.0)],160.,waterline,haze=.78,rugged=.45,sky=.2,detail=.7)
bd.hills('Tavoliere',[(-24,.62),(-20.5,.7),(-17,.5),(-14.4,.4),(-11.6,.16),(-10,.0)],140.,waterline,haze=.6,seed=3,detail=.6)
bd.hills('Murge',[(4.6,.0),(7.4,.26),(10.6,.52),(14,.78),(17.5,.96),(24,1.12)],160.,waterline,haze=.72,seed=4,detail=.6)
for loop,h in (([world(nave,*p) for p in ((-3.,0.),(3.8,0.),(3.8,12.6),(-3.,12.6))],4.6),
               ([world(Frame('x',5.5,-19.6,0.,turn),*p) for p in ((-2.,0.),(2.,0.),(2.,8.1),(-2.,8.1))],2.8)):
    segna(loop,h)

group('09  •  Adriatico')
mare()
mare_aperto()
terra()
group('10  •  San Nicola')
basilica()
san_gregorio()
santa_scolastica()
portico()
corte(rng)
luci()
group('11  •  Bari Vecchia')
san_sabino()
sedile()
santa_teresa()
san_marco()
vecchia(rng)
strada(rng)
vicoli(rng)
group('12  •  Porto Vecchio e porto')
fortino()
margherita()
muraglia(rng)
porto(rng)
flotta(rng)
faro()
ponente(rng)
group('13  •  Murat e Lungomare')
petruzzelli()
provincia()
lungomare(rng)
viale(rng)
murat(rng)
finish()

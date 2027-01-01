"""Elche. Santa María above the palm grove, with the castle of Altamira and the bare sierras behind.

The camera hangs over the walled orchards south-south-east of the basilica and looks north-north-west,
330 degrees. East lies to the right and towards us, west to the left, where the evening sun stands. The
altar is in the east, so we see the south side with the baroque portal, the blue dome above the crossing
and the bell tower at the north-west corner. The monuments keep their true shape and their true side of
the church. The town hall, the Calahorra, the gardens of the Hort del Cura and the bed of the Vinalopó
have moved in to find room in the frame, and the ranges from Crevillent to Tabaià are pushed together.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments

pitch, target = 14.5, 2.8
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
k, nord = .19, -30.                                   # miniature metres to the metre, turn of the walls
near, far, skyline = 14., 108., .42
cor = .3, 0.                                          # the crossing of Santa María


def lloc(e, n):
    """Camera-local position of a place e metres east and n metres north of the dome."""
    return cor[0]+k*(.866*e+.5*n), cor[1]+k*(.866*n-.5*e)


class Metres(Frame):
    """A frame that takes real metres, so the monuments can be written down as they were surveyed."""
    def __init__(self, name, x=0., d=0., z=0., turn=0., scale=k):
        super().__init__(name,x,d,z,turn)
        self.x, self.d, self.z, self.k = self.x*scale, self.d*scale, self.z*scale, scale

    def child(self, x=0., d=0., z=0., turn=0., name=None):
        f = Frame.child(self,x,d,z,turn,name)
        f.__class__, f.k = Metres, self.k
        return f

    def mini(self, x=0., d=0., z=0., turn=0., name=None):
        """A frame in miniature metres at the same place."""
        f = Frame.child(self,x,d,z,turn,name)
        f.x, f.d, f.z = f.x/self.k, f.d/self.k, f.z/self.k
        return f

    def tube(self, a, b, radius, mat, end=None, n=7):
        s = self.k
        self.mini().tube([s*v for v in a],[s*v for v in b],s*radius,mat,None if end is None else s*end,n)

    def beam(self, a, b, width, depth, mat):
        s = self.k
        self.mini().beam([s*v for v in a],[s*v for v in b],s*width,s*depth,mat)


# --- Materials -------------------------------------------------------------------------------

def carreu(name, warm, cool, joint, course, turn=nord, mix=.55):
    """Coursed masonry. Its joints follow all walls that stand square to a frame turned by turn degrees."""
    mat = surface(name,warm,.78,texture=(cool,(3.1,2.7,5.3),.015))
    axes = Frame('Eixos',0.,0.,0.,turn)
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    where = add('ShaderNodeNewGeometry').outputs['Position']
    along = add('ShaderNodeVectorMath')
    along.operation = 'DOT_PRODUCT'
    along.inputs[1].default_value = axes.x+axes.d
    link(where,along.inputs[0])
    split, uv = add('ShaderNodeSeparateXYZ'), add('ShaderNodeCombineXYZ')
    link(where,split.inputs[0])
    link(along.outputs['Value'],uv.inputs[0])
    link(split.outputs[2],uv.inputs[1])
    bond = add('ShaderNodeTexBrick')
    link(uv.outputs[0],bond.inputs[0])
    for slot,value in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(joint)),('Scale',1.),
                       ('Brick Width',2.2*course),('Row Height',course),('Mortar Size',.045*course),
                       ('Mortar Smooth',.7)):
        bond.inputs[slot].default_value = value
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = mix
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])


carreu('Carreu','e8cd9c','cfac74','a98a5c',.115)
carreu('Carreu vell','d9b985','bd965e','967648',.115)
carreu('Maçoneria','cfa878','ae8456','8a6844',.13)
carreu('Tàpia','d29a6a','b87f52','9d6a44',.17,mix=.4)
carreu('Pedra de pont','cdb690','aa9068','85704f',.12)
for name,tone,shade in (
        ('Carreu clar','f3e2bf','d6ba8b'), ('Ombra','6a4f3c','3e2c24'),
        ('Calç','f4ecdc','d8cab2'), ('Calç vella','eadfc9','cbb99c'), ('Crema','ecd6ae','cfb083'), ('Ocre','e0b06c','bd8a48'),
        ('Rosat','e4b095','c08a70'), ('Terra cuita','cf8a62','a9663f'), ('Blauet','a9c4cf','7f9eac'), ('Sorra','dcc39a','ba9c70'),
        ('Teula','c97b4e','97532f'), ('Teula clara','d9996a','b07043'),
        ('Terrat','cf9478','ad7259'), ('Terrat clar','deb79f','bd937a'), ('Terrat gris','aaa39c','87807b'), ('Terrat vell','c08a68','99684c'),
        ('Terrat ocre','d3a56c','ad7f4b'), ('Llosa','d3c0a2','b09a7b'), ('Llambordes','b8a68c','958269'), ('Asfalt','77747a','55535a'),
        ('Camí','ddc096','bb9869'), ('Terra d\'hort','bd9562','946c40'), ('Terra roja','b9774a','8d5230'), ('Solc','a8764a','7c5331'),
        ('Formigó','cfcac0','a8a299'), ('Marge','a89668','7f7048'),
        ('Tronc','8d7258','5d4836'), ('Tronc clar','b59468','866744'), ('Palma seca','c9a86c','9c7a45'), ('Feix','d8b878','a8854c'),
        ('Test','c8744c','984c2c'), ('Canya','d6b676','a78249'), ('Fusta','97633d','643c22'), ('Fusta fosca','6a4632','40291d'),
        ('Roca','b7a48a','85735c')):
    surface(name,tone,.78,texture=(shade,(2.6,2.9,3.1),.012))
for name,tone in (
        ('Persiana verda','4d7762'), ('Persiana blanca','e9e5da'), ('Persiana bruna','80593f'), ('Persiana blava','6a93a8'),
        ('Porta','6b4630'), ('Porta verda','3f6b57'), ('Lli','fbf6ea'), ('Roig','c8402f'), ('Blau','2c62a8'), ('Turquesa','2f9aa8'),
        ('Groc','efb83c'), ('Taronja','e97a2c'), ('Verd','47885a'), ('Rosa','e58c98'), ('Lila','9c8cc2'), ('Blau nit','2a3a54'),
        ('Pell','d79a70'), ('Pell fosca','9a6444'), ('Cabell','3b2a22'), ('Goma','2a2a2e'), ('Corda','8a7457')):
    surface(name,tone,.58)
for i,tone in enumerate(('2b61b8','2759ad','3269c0','23529f','3872c6')):
    surface('Rajola blava %d'%i,tone,.36,.0,(('1f4a90','1c4488','2654a0','193f7e','2c5fac')[i],(13.,13.,13.),.006))
surface('Rajola fosca','1c3768',.28,.05,('13264a',(9.,9.,9.),.004))
surface('Nervi','a5583f',.4,.0,('7c3c2b',(7.,7.,7.),.004))
surface('Nervi clar','e9ddc4',.4)
surface('Pedra blanca','fbf0d8',.6,texture=('e2cda4',(4.,4.,4.),.01))
surface('Esfera','fff4da',.5,glow=.8)
surface('Palma blanca','fff1b3',.62,glow=.105)
surface('Palma trenada','f9ce63',.56,glow=.065)
surface('Userda','6c9240',.9,0.,('47702f',(6.5,6.5,6.5),.07))
surface('Gespa','7c9c48',.9,0.,('5a8138',(3.4,3.4,3.4),.03))
surface('Bronze clar','9b7c45',.4,.5)
surface('Ferro','2f3334',.42,.4)
surface('Zinc','c0c4c4',.35,.45)
surface('Vidre fosc','2f4350',.22,.3)
surface('Fanal','ffd58c',.32,glow=6.4)
surface('Bombeta','ffe7ad',.32,glow=7.4)
surface('Pilot','ff3a2c',.32,glow=5.)
surface('Magrana','d0432f',.42)
surface('Dàtil 0','e79a34',.5)
surface('Dàtil 1','c9702a',.5)
surface('Taronges','f08c28',.45)

finestres = []
for i,(base,shade,tint,gain) in enumerate((
        ('4a6b85','2c3e55','986549',.02), ('5d6d78','2f3340','c78747',.06), ('43586a','262b3a','ffc065',.62),
        ('4a4a4c','20202a','ffbe73',1.75), ('594a42','2b2125','ef8b35',1.35), ('655e5a','2b2833','ffd291',2.3))):
    finestres.append('Finestra %d'%i)
    bs = surface(finestres[-1],base,.26,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        level = {'dawn':.5,'day':.0,'evening':.66,'dusk':.95,'night':1.05}[phase]
        key(bs.inputs['Emission Strength'],'default_value',level*gain,frame)
bs = surface('Vitrall','3d4450',.3,.15,('23262f',(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
bs.inputs['Emission Color'].default_value = color('ffb765')
for frame,phase in moments:
    key(bs.inputs['Emission Strength'],'default_value',{'dawn':.2,'day':0.,'evening':.14,'dusk':.5,'night':.72}[phase],frame)

murals = ['Mural %d'%i for i in range(9)]
for name,tone in zip(murals,('c9694f','dcae58','5a94aa','74a07c','d99aa0','83779f','e9e2d2','d08a57','4d6079')):
    surface(name,tone,.7,texture=(tone,(3.,3.,3.),.006))

for family,tones in (
        ('Palmera',('3c5344','4b6650','5d7a59','738f63','8ba56d','a5b97c','c2cc93')),
        ('Fulla',('2f4a31','3d5c38','4f7342','668a4b','7f9f56','9ab267','b9c884')),
        ('Olivera',('5a6a52','6b7b5e','7d8d6c','91a07e','a6b392','bcc6a8','d0d7be')),
        ('Alfals',('4c7a34','5b8d3c','6da046','81b152','96c062','accd76','c4da92'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('a81e5e','c92c74','de4a8c','ee74a6')):
    foliage('Buguenvíl·lea %d'%i,tone,(tone,(9.,9.,9.),.02))


def vidre(rng, warm=False):
    return finestres[rng.choice((2,3,3,4,4,5) if warm else (0,0,1,1,2,2,3,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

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


def outset(loop, t):
    """Move every side of a convex outline outwards and keep its corners."""
    out = []
    for i,(x,d) in enumerate(loop):
        (a,b), (c,e) = loop[i-1], loop[(i+1)%len(loop)]
        n, m = hypot(x-a,d-b), hypot(c-x,e-d)
        u, v, p, q = (d-b)/n, -(x-a)/n, (e-d)/m, -(c-x)/m
        r = t/max(.3,1.+u*p+v*q)
        out.append((x+r*(u+p),d+r*(v+q)))
    return out


def area(loop):
    return .5*sum(a*e-c*b for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))


def middle(loop):
    return sum(p[0] for p in loop)/len(loop), sum(p[1] for p in loop)/len(loop)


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


def cut(loop, rng, gap, skew=.06):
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


def solars(loop, rng, plot=4.6):
    """Divide a quarter into blocks along narrow streets and each block into houses."""
    if len(loop) < 3:
        return []
    size = area(loop)
    if size < plot*rng.uniform(.75,1.5):
        return [loop]
    gap = rng.uniform(.9,1.2) if size > 95 else rng.uniform(.68,.9) if size > 30 else 0.
    return [lot for part in cut(loop,rng,gap) for lot in solars(part,rng,plot)]


# --- Masonry in real metres ------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisma(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def polygon(n, r, turn=0., x=0., d=0.):
    return [(x+r*cos(2*pi*(i+turn)/n),d+r*sin(2*pi*(i+turn)/n)) for i in range(n)]


def arc(f, x, d, z, w, h, mat, glass=None, frame=.32, rise=None, n=8, out=.28, back=.06):
    """An arched opening in a wall, with a moulded border. h is the height of the springing."""
    rise = w*.5 if rise is None else rise
    g = f.child(x,d,z)
    line = [(-w*.5,0.)]+[(-w*.5*cos(pi*i/n),h+rise*sin(pi*i/n)) for i in range(n+1)]+[(w*.5,0.)]
    if glass:
        g.face([(a,-back,b) for a,b in reversed(line)],glass)
    if frame:
        points, faces = [], []
        for i,(a,b) in enumerate(line):
            p, q = line[max(0,i-1)], line[min(len(line)-1,i+1)]
            u, v = q[0]-p[0], q[1]-p[1]
            s = frame/max(1e-5,hypot(u,v))
            points += [(a-v*s*e,-o,b+u*s*e) for e,o in ((0.,.02),(0.,out),(1.,out*.7),(1.,.02))]
            if i:
                j = 4*(i-1)
                faces += [(j+m,j+m+1,j+m+5,j+m+4) for m in range(3)]
        g.shape(points,faces,mat)


def finestral(f, x, d, z, w, h, glass, mat='Carreu clar', frame=.28, crown=None):
    """A framed window. crown puts a small pediment above it."""
    f.box(x,d-.05,z+h*.5,w+2*frame,.3,h+2*frame,mat)
    panel(f,x,d-.23,z+h*.5,w,h,glass)
    if glass not in ('Ombra','Porta'):
        f.box(x,d-.25,z+h*.5,.09,.05,h,'Fusta fosca')
        for u in ((.36,.7) if h > 2.4 else (.5,)):
            f.box(x,d-.25,z+h*u,w,.05,.09,'Fusta fosca')
    if crown:
        f.box(x,d-.16,z+h+frame+.12,w+3*frame,.5,.22,mat)
        g = f.child(x,d-.3,z+h+frame+.23)
        r = w*.5+1.2*frame
        g.prism([(-r,0.),(r,0.),(0.,r*.62)],0.,.36,mat)


def terrassa(f, x, d, z, w, l, floor, wall, rail=1.1, edge=.45):
    """A flat roof behind parapets."""
    f.box(x,d,z+.06,w-edge,l-edge,.12,floor)
    for s in (-1,1):
        f.box(x+s*(w-edge)*.5,d,z+rail*.5,edge,l,rail,wall)
        f.box(x,d+s*(l-edge)*.5,z+rail*.5,w-2*edge,edge,rail,wall)
        f.box(x+s*(w-edge)*.5,d,z+rail+.08,edge+.2,l+.2,.16,'Carreu clar')
        f.box(x,d+s*(l-edge)*.5,z+rail+.08,w-2*edge,edge+.2,.16,'Carreu clar')


def torn(f, x, d, profile, mat, n=8):
    """A turned body from (z, radius) pairs."""
    for (a,r),(b,q) in zip(profile,profile[1:]):
        f.tube((x,d,a),(x,d,b),max(.01,r),mat,max(.01,q),n)


def merlets(f, a, b, z, w, h, gap, thick, mat, round_=False):
    """Battlements from a to b along the top of a wall."""
    n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/(w+gap)))
    turn = degrees(atan2(b[1]-a[1],b[0]-a[0]))
    for i in range(n):
        t = (i+.5)/n
        g = f.child(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),z,turn)
        if round_:
            g.prism([(-w/2,0.),(w/2,0.),(w/2,h*.55),(w*.32,h*.88),(0.,h),(-w*.32,h*.88),(-w/2,h*.55)],-thick/2,thick,mat)
        else:
            g.box(0.,0.,h/2,w,thick,h,mat)


# --- Santa María -----------------------------------------------------------------------------

def cupola(f, r, h, tiles, ribs, rows=15, cols=5, skirt=.9, rib=.26):
    """A pointed dome of glazed tiles over an octagon, with a flared skirt and ribs along the edges."""
    big = 1.3*r
    tall = sqrt(big*big-(big-r)**2)
    def ring(t):
        z = tall*sin(t*pi/2)
        return sqrt(max(0.,big*big-z*z))-(big-r), skirt+z*(h-skirt)/tall
    levels = [(r*1.12,0.),(r*1.02,skirt*.55)]+[ring(i/rows) for i in range(rows+1)]
    levels[-1] = (.02*r,h)
    pick = Random(29)
    for i in range(8):
        a, b = (2*pi*(i+j+.5)/8 for j in (0,1))
        def at(q, z, s):
            return q*((1-s)*cos(a)+s*cos(b)),q*((1-s)*sin(a)+s*sin(b)),z
        for (q,z),(p,y) in zip(levels,levels[1:]):
            for j in range(cols):
                s, t = j/cols, (j+1)/cols
                f.face([at(q,z,s),at(q,z,t),at(p,y,t),at(p,y,s)],pick.choice(tiles))
        f.line([at(q*1.01,z+.05,0.) for q,z in levels[:2]+levels[4:-1:3]]+[at(.1,h,0.)],rib,ribs,n=4)


def portada(f):
    """The baroque portal of the south transept. Paired columns, a niche and a broken pediment."""
    m = 'Pedra blanca'
    f.box(0.,-.35,.25,10.,1.5,.5,m)
    f.box(0.,-.2,5.,8.6,.6,10.,m)
    arc(f,0.,-.5,.4,2.7,3.9,m,'Porta',.45,n=10,out=.35)
    for s in (-1,1):
        for x in (2.35,3.65):
            f.box(s*x,-.95,.95,1.05,1.1,1.9,m)
            f.tube((s*x,-.95,1.9),(s*x,-.95,5.7),.36,m,.3,8)
            f.box(s*x,-.95,5.95,.95,.95,.5,m)
        f.box(s*3.,-.85,6.55,2.7,1.2,.7,m)
        f.box(s*3.,-.95,7.02,3.,1.5,.24,m)
        f.child(s*2.9,-.85,7.14).prism([(-1.2,0.),(1.1,0.),(1.1,1.4)] if s < 0 else [(-1.1,0.),(1.2,0.),(-1.1,1.4)],-.3,.6,m)
        torn(f,s*3.9,-.9,[(7.1,.3),(7.6,.18),(8.1,.32),(8.5,.05)],m,6)
        f.box(s*1.55,-.6,9.,.6,.6,3.4,m)
    f.box(0.,-.55,6.7,3.2,.7,.5,m)
    f.box(0.,-.35,9.2,3.6,.5,4.6,m)
    arc(f,0.,-.62,7.6,1.7,1.9,m,'Ombra',.28,n=8,out=.2)
    f.tube((0.,-.85,7.6),(0.,-.85,9.4),.42,'Calç',.24,7)
    f.lump(0.,-.85,9.75,.26,.26,.32,'Calç',n=6)
    f.box(0.,-.6,11.,4.2,.8,.4,m)
    f.child(0.,-.6,11.2).prism([(-2.,0.),(2.,0.),(0.,1.3)],-.3,.6,m)


def campanar(f):
    """The bell tower. A panelled shaft, a belfry with one great arch on each side and a stair turret."""
    w = 8.6
    f.box(0.,0.,14.8,w,w,29.6,'Carreu')
    f.box(0.,0.,19.9,w+.7,w+.7,.6,'Carreu clar')
    f.box(0.,0.,29.7,w+1.5,w+1.5,.55,'Carreu clar')
    f.box(0.,0.,29.2,w+.8,w+.8,.5,'Carreu clar')
    for side in range(4):
        g = f.child(0.,0.,0.,90.*side)
        for x in (-w/2+.65,w/2-.65):
            g.box(x,-w/2-.12,24.6,1.3,.3,9.,'Carreu clar')
        g.box(0.,-w/2-.1,27.9,w-2.6,.26,.5,'Carreu clar')
        g.box(0.,-w/2-.1,21.1,w-2.6,.26,.5,'Carreu clar')
        finestral(g,0.,-w/2,23.4,1.2,2.1,'Ombra',frame=.25)
        # The belfry is four corner piers under an entablature, open to the bells.
        g.box(-w/2+1.3,-w/2+1.3,32.4,2.6,2.6,4.9,'Carreu')
        for x in (-w/2+1.3,w/2-1.3):
            g.box(x,-w/2-.1,32.4,1.1,.3,4.9,'Carreu clar')
        arc(g,0.,-w/2+.1,30.,3.4,2.9,'Carreu clar',None,.4,n=9,out=.22)
        n = 9
        line = [(-1.7*cos(pi*i/n),32.9+1.7*sin(pi*i/n)) for i in range(n+1)]
        points = [p for x,z in line for p in ((x,-w/2+.1,z),(x,-w/2+.1,34.9),(x,-w/2+1.5,34.9),(x,-w/2+1.5,z))]
        g.shape(points,[(4*i+j,4*i+4+j,4*i+4+(j+1)%4,4*i+(j+1)%4) for i in range(n) for j in (0,2,3)],'Carreu')
        g.box(0.,-w/2+.2,36.4,w-1.,.22,.18,'Carreu clar')
        for i in range(11):
            g.box((w-1.6)*(i/10-.5),-w/2+.2,35.85,.24,.2,1.,'Carreu clar')
        torn(g,-w/2+.25,-w/2+.25,[(35.3,.42),(36.3,.42),(36.4,.2),(36.7,.4),(37.1,.34),(37.5,.04)],'Carreu clar',6)
    f.box(0.,0.,35.1,w+1.2,w+1.2,.5,'Carreu clar')
    f.box(0.,0.,35.36,w-.2,w-.2,.1,'Terrat ocre')
    f.box(0.,0.,30.1,w-1.,w-1.,.1,'Terrat ocre')
    torn(f,0.,0.,[(30.7,1.5),(31.1,1.35),(32.2,.85),(33.,.62),(33.3,.1)],'Bronze clar',10)
    f.box(0.,0.,33.5,5.6,.3,.4,'Fusta fosca')
    torn(f,-1.9,1.9,[(35.3,1.35),(37.6,1.35),(37.7,1.6),(37.9,1.6),(38.7,.8),(39.1,.1)],'Carreu clar',8)
    f.tube((-1.9,1.9,39.),(-1.9,1.9,41.6),.07,'Ferro',n=4)
    f.box(-1.9,1.9,40.7,1.,.09,.09,'Ferro')
    f.box(-1.4,1.9,40.1,.8,.06,.4,'Ferro')


def basilica():
    """Santa María. Terraced nave and chapels, transept with the portal, dome, apse and the small eastern dome."""
    f = Metres('Santa María',*cor,0.,nord)
    m, c = 'Carreu', 'Carreu clar'
    # The nave between its chapels, under flat tiled terraces.
    f.box(-20.15,0.,9.65,22.7,19.,19.3,m)
    terrassa(f,-20.15,0.,19.3,22.7,19.,'Terrat ocre',m)
    f.box(-20.15,0.,19.46,.5,17.6,.1,'Terrat vell')
    f.box(-20.15,-9.6,18.9,22.7,.7,.5,c)
    for s in (-1,1):
        f.box(-20.15,s*12.75,6.3,22.7,6.5,12.6,m)
        f.box(-20.15,s*12.6,12.68,22.,6.2,.16,'Terrat ocre')
        f.box(-20.15,s*16.05,12.7,22.9,.6,1.1,c)
        f.box(-20.15,s*16.05,.5,22.9,.5,1.,'Carreu vell')
        for x in (-30.7,-25.2,-19.9,-14.6):
            f.box(x,s*16.1,6.3,1.7,.7,12.6,m)
            # A sloping buttress across the chapel roof.
            f.child(x,0.,0.,-s*90.).prism([(-16.3,12.6),(-9.5,12.6),(-9.5,18.),(-10.4,18.),(-16.3,14.3)],-.85,1.7,m)
    for x in (-27.95,-22.55,-17.25,-11.8):
        arc(f,x,-9.5,13.7,1.7,2.6,c,'Vitrall',.34)
        finestral(f,x,-16.,8.6,1.3,1.9,'Vitrall',frame=.24)
    finestral(f,-22.55,-16.,3.,1.2,1.8,'Ombra',frame=.24)
    # The transept.
    f.box(-.15,0.,9.65,17.3,34.,19.3,m)
    terrassa(f,-.15,0.,19.3,17.3,34.,'Terrat ocre',m)
    f.box(-.15,-17.05,18.9,17.9,.7,.6,c)
    f.box(-.15,-17.05,11.9,17.7,.5,.5,c)
    f.box(-.15,-17.05,.6,17.6,.5,1.2,'Carreu vell')
    for x in (-8.,7.7):
        f.box(x,-17.05,9.5,1.7,.6,18.8,m)
        torn(f,x,-16.7,[(20.4,.55),(21.4,.55),(21.5,.3),(21.9,.55),(22.5,.45),(23.,.05)],c,6)
    finestral(f,0.,-17.,15.2,2.2,2.3,'Vitrall',frame=.35)
    g = f.child(0.,-17.)
    g.x, g.z = g.x*1.16, g.z*1.16          # drawn larger than life, or a phone would lose it
    portada(g)
    for d in (-13.,-4.):
        finestral(f.child(8.5,d,0.,90.),0.,0.,14.6,1.5,2.4,'Vitrall',frame=.28)
    # Drum and dome.
    drum = polygon(8,8.1,.5)
    prisma(f,drum,19.3,23.4,m)
    prisma(f,polygon(8,8.35,.5),19.3,20.1,c)
    prisma(f,polygon(8,8.75,.5),23.,23.7,c)
    for i in range(8):
        g = f.child(0.,0.,0.,45.*i)
        finestral(g,0.,-7.5,20.7,1.6,1.7,'Vitrall',frame=.26)
        a = 2*pi*(i+.5)/8
        f.tube((8.05*cos(a),8.05*sin(a),19.4),(8.05*cos(a),8.05*sin(a),23.),.42,c,n=6)
    cupola(f.child(0.,0.,23.7),7.75,10.3,['Rajola blava %d'%i for i in (0,0,1,1,2,3,4)],'Nervi')
    torn(f,0.,0.,[(33.8,.75),(34.6,.62),(34.7,.9),(34.9,.9),(35.5,.45),(36.1,.1)],'Nervi',8)
    f.lump(0.,0.,36.5,.4,.4,.4,'Bronze clar',n=7)
    f.tube((0.,0.,36.8),(0.,0.,39.2),.08,'Ferro',n=4)
    f.box(0.,0.,38.4,1.1,.1,.1,'Ferro')
    # The apse with its ambulatory and concave buttresses.
    n = 12
    def round_(r, z0, z1, mat, top):
        loop = [(8.+r*sin(pi*i/n),-r*cos(pi*i/n)) for i in range(n+1)]
        for a,b in zip(loop,loop[1:]):
            f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
        f.face([(*p,z1) for p in loop],top)
    round_(9.4,0.,11.4,m,'Terrat ocre')
    round_(9.7,11.2,12.,c,'Terrat ocre')
    round_(6.4,11.4,18.,m,'Teula')
    round_(6.8,17.7,18.3,c,'Teula')
    for i in range(n):
        a, b = (pi*(j-n/2)/n for j in (i,i+1))
        f.face([(8.+6.9*cos(a),6.9*sin(a),18.3),(8.+6.9*cos(b),6.9*sin(b),18.3),(8.4,0.,21.)],'Teula clara' if i%2 else 'Teula')
    for i,a in enumerate((-72,-36,0,36,72)):
        g = f.child(8.,0.,0.,a)
        g.prism([(5.9,11.6),(9.2,11.6)]+[(9.2-3.1*sin(t*pi/12),18.-6.2*cos(t*pi/12)) for t in range(1,7)]+[(5.9,18.)],-.5,1.,'Calç')
        g.box(9.5,0.,5.6,.7,1.6,11.2,m)
    for a in (-54,-18,18,54):
        g = f.child(8.,0.,0.,a+90.)
        arc(g,0.,-6.4,13.,1.4,2.2,c,'Vitrall',.28,n=6)
        finestral(g,0.,-9.4,7.6,1.2,1.8,'Vitrall',frame=.24)
    # The passage and the communion chapel with the small dark dome.
    f.box(20.6,0.,4.8,7.2,17.,9.6,m)
    terrassa(f,20.6,0.,9.6,7.2,17.,'Terrat',m,.8)
    f.box(30.5,0.,6.25,13.,16.,12.5,m)
    f.box(30.5,0.,12.3,13.8,16.8,.6,c)
    terrassa(f,30.5,0.,12.5,13.,16.,'Terrat',m,.9)
    e = f.child(37.,0.,0.,90.)
    for x in (-4.6,0.,4.6):
        finestral(e,x,0.,7.4,1.5,2.4,'Vitrall',frame=.28,crown=True)
    g = f.child(29.6,1.,12.5)
    prisma(g,polygon(8,3.7,.5),0.,2.5,m)
    prisma(g,polygon(8,4.05,.5),2.3,2.75,c)
    for i in range(8):
        finestral(g.child(0.,0.,0.,45.*i),0.,-3.42,.8,.8,1.1,'Vitrall',frame=.18)
    cupola(g.child(0.,0.,2.75),3.6,4.3,['Rajola fosca','Rajola blava 3','Rajola blava 1','Rajola blava 3'],'Nervi clar',rows=6,cols=2,skirt=.4,rib=.14)
    torn(g,0.,0.,[(7.,.4),(7.9,.35),(8.,.55),(8.5,.2),(8.9,.05)],'Nervi clar',6)
    g.tube((0.,0.,8.8),(0.,0.,10.2),.05,'Ferro',n=4)
    # The sacristy block stands forward of the apse.
    f.box(20.,-16.,6.6,24.,16.,13.2,m)
    f.box(20.,-24.05,13.,24.6,.6,.6,c)
    f.box(20.,-24.05,6.2,24.2,.4,.4,c)
    f.box(20.,-24.05,.5,24.2,.4,1.,'Carreu vell')
    terrassa(f,20.,-16.,13.2,24.,16.,'Terrat gris',m,.9)
    f.box(20.,-16.,14.2,5.4,5.4,1.8,m)
    f.box(20.,-16.,15.15,4.6,4.6,.2,'Vidre fosc')
    for x in (12.4,20.,27.6):
        finestral(f,x,-24.,7.6,1.7,2.7,'Vitrall',frame=.32,crown=True)
        finestral(f,x,-24.,2.6,1.1,1.5,'Vitrall',frame=.24)
    e = f.child(32.,-16.,0.,90.)
    for x in (-4.,4.):
        finestral(e,x,0.,7.6,1.5,2.4,'Vitrall',frame=.3,crown=True)
    campanar(f.child(-27.2,15.05))


def senyera(f, x, d, z, w, h):
    """The striped flag, blowing towards +x from a pole at x, d."""
    for i in range(9):
        a, b = z+h*i/9, z+h*(i+1)/9
        mat = 'Roig' if i%2 else 'Groc'
        for j in range(4):
            u, v = j/4, (j+1)/4
            e = [(x+w*u,d+.35*sin(5.*u),a-.5*u*u),(x+w*v,d+.35*sin(5.*v),a-.5*v*v),(x+w*v,d+.35*sin(5.*v),b-.5*v*v),(x+w*u,d+.35*sin(5.*u),b-.5*u*u)]
            f.face(e,mat)
            f.face([(p,q+.03,r) for p,q,r in e[::-1]],mat)


# --- The other monuments ---------------------------------------------------------------------

def calahorra():
    """The Calahorra, once the main gate. A battered block with round merlons and a mansion beside it."""
    f = Metres('Calahorra',*lloc(46.5,-4.),0.,nord)
    a, b = (10.5,22.4), (9.2,20.4)
    foot, head = ([(s*w/2,t*l/2) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for w,l in (a,b))
    for i in range(4):
        j = (i+1)%4
        f.face([(*foot[i],0.),(*foot[j],0.),(*head[j],12.6),(*head[i],12.6)],'Tàpia')
        # Ashlar quoins up the battered corners.
        for z in range(7):
            t = (z+.5)/7
            x, d = ((1-t)*p+t*q for p,q in zip(foot[i],head[i]))
            f.box(x*.985,d*.99,12.6*t,1.5 if z%2 else 1.,1. if z%2 else 1.5,1.35,'Carreu vell')
    f.box(0.,0.,12.7,b[0]+.5,b[1]+.5,.4,'Carreu vell')
    f.box(0.,0.,12.95,b[0]-.4,b[1]-.4,.1,'Terrat ocre')
    for i in range(4):
        p, q = head[i], head[(i+1)%4]
        g = f.child((p[0]+q[0])/2*.96,(p[1]+q[1])/2*.98,12.9,degrees(atan2(q[1]-p[1],q[0]-p[0])))
        w = hypot(q[0]-p[0],q[1]-p[1])
        g.box(0.,0.,.4,w,.6,.8,'Tàpia')
        merlets(g,(-w/2,0.),(w/2,0.),.8,1.15,1.35,.75,.6,'Tàpia',True)
    arc(f,-1.,-10.95,7.4,1.3,1.4,'Carreu vell','Ombra',.3,rise=.95,n=8)
    finestral(f,2.4,-11.,3.6,.7,1.3,'Ombra','Carreu vell',.2)
    torn(f,2.4,-6.6,[(12.9,1.5),(16.,1.5),(16.1,1.75),(16.3,1.75),(17.,1.2),(17.5,.5),(17.8,.08)],'Calç',9)
    f.tube((2.4,-6.6,17.7),(2.4,-6.6,19.3),.06,'Ferro',n=4)
    f.box(2.4,-6.6,18.8,.7,.07,.07,'Ferro')
    f.tube((-2.6,-8.6,13.),(-2.6,-8.6,20.5),.08,'Lli',n=4)
    senyera(f,-2.6,-8.6,17.6,4.2,2.7)
    # The Casa Señorial on the east side, under hipped tiles.
    g = f.child(5.2+6.2,1.)
    g.box(0.,0.,4.4,12.4,17.6,8.8,'Crema')
    g.box(0.,0.,8.9,13.2,18.4,.4,'Carreu clar')
    teulada(g,13.4,18.6,9.05,12.4)
    for x in (-3.8,0.,3.8):
        finestral(g,x,-8.8,.4 if not x else 1.2,1.5,3. if not x else 1.9,'Porta' if not x else 'Finestra 4')
        mirador(g.child(x,-8.8,4.9))
    e = g.child(6.2,0.,0.,90.)
    for x in (-6.,-2.,2.,6.):
        finestral(e,x,0.,1.2,1.3,1.9,'Finestra 2')
        mirador(e.child(x,0.,4.9))


def mirador(f, w=1.9, h=2.9):
    """A glazed wooden bay."""
    f.box(0.,-.45,0.,w+.3,1.,.22,'Carreu clar')
    f.box(0.,-.4,h*.5,w,.8,h,'Fusta')
    for i in (-1,0,1):
        panel(f,i*w*.31,-.82,h*.62,w*.24,h*.58,'Finestra 3')
    f.box(0.,-.42,h+.08,w+.3,1.,.16,'Fusta fosca')


def teulada(f, w, l, eave, ridge, mats=('Teula','Teula clara'), step=1.):
    """A hipped roof with rows of tiles."""
    along = l >= w
    q, r = min(w,l)/2, abs(l-w)/2
    ends = [(0.,-r),(0.,r)] if along else [(-r,0.),(r,0.)]
    c = [(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]
    tops = [ends[0],ends[0],ends[1],ends[1]] if along else [ends[0],ends[1],ends[1],ends[0]]
    for i in range(4):
        j = (i+1)%4
        a, b, p, s = (*c[i],eave), (*c[j],eave), (*tops[j],ridge), (*tops[i],ridge)
        n = max(3,round(hypot(b[0]-a[0],b[1]-a[1])/step))
        for t in range(n):
            u, v = t/n, (t+1)/n
            def at(m, o):
                e = [(1-m)*x+m*y for x,y in zip(a,b)]
                h = [(1-m)*x+m*y for x,y in zip(s,p)]
                return [(1-o)*x+o*y for x,y in zip(e,h)]
            f.face([at(u,0.),at(v,0.),at(v,1.),at(u,1.)],mats[t%2])


def ajuntament():
    """The town hall. The gothic Torre del Consell, its wings and the clock tower with the two bell strikers."""
    f = Metres('Ajuntament',-9.5,-4.9,0.,-20.)
    m, c = 'Carreu', 'Carreu clar'
    # Wings with a row of balconies.
    f.box(-10.4,3.,4.9,11.,10.,9.8,'Crema')
    terrassa(f,-10.4,3.,9.8,11.,10.,'Terrat','Crema',.9)
    f.box(4.9,2.6,5.2,10.,10.8,10.4,m)
    f.box(4.9,2.6,10.3,10.6,11.4,.5,c)
    terrassa(f,4.9,2.6,10.4,10.,10.8,'Terrat',m,.9)
    for x in (-14.,-10.4,-6.8):
        arc(f,x,-2.,.2,1.7,2.4,c,'Porta',.28)
        finestral(f,x,-2.,5.4,1.4,2.8,'Finestra 2',crown=True)
        balco(f.child(x,-2.05,5.2),2.4)
    for x in (2.6,5.4,8.2):
        arc(f,x,-2.8,.2,1.9,2.6,c,'Finestra 4',.3)
        finestral(f,x,-2.8,5.8,1.5,2.7,'Finestra 3' if x > 5. else 'Finestra 2',crown=True)
        balco(f.child(x,-2.85,5.6),2.2)
    # The council tower with the arched passage and the small gallery under the battlements.
    f.box(-2.4,1.6,8.4,7.4,9.4,16.8,'Carreu vell')
    arc(f,-2.4,-3.1,0.,3.2,3.4,c,'Ombra',.5,n=10)
    for x in (-4.2,-.6):
        finestral(f,x,-3.1,7.2,1.3,2.5,'Finestra 4',crown=True)
    for i in range(5):
        arc(f,-4.9+1.25*i,-3.1,13.1,.8,1.1,c,'Ombra',.16,n=6)
    f.box(-2.4,1.6,16.9,8.,10.,.5,c)
    for a,b in (((-6.2,-3.1),(1.4,-3.1)),((1.3,-3.),(1.3,6.2)),((-6.1,-3.),(-6.1,6.2))):
        merlets(f,a,b,17.1,.9,1.1,.6,.5,'Carreu vell')
    # The clock tower.
    t = f.child(12.4,.6)
    t.box(0.,0.,9.8,5.2,5.2,19.6,'Carreu vell')
    for z in (6.4,12.2,19.6):
        t.box(0.,0.,z,5.9,5.9,.45,c)
    for side in (0,90,-90):
        g = t.child(0.,0.,0.,side)
        g.tube((0.,-2.55,15.9),(0.,-2.8,15.9),1.75,c,n=16)
        g.tube((0.,-2.6,15.9),(0.,-2.9,15.9),1.4,'Esfera',n=16)
        for a,l in ((.84,1.15),(-1.02,.78)):
            g.beam((0.,-2.98,15.9),(l*sin(a),-2.98,15.9+l*cos(a)),.15,.06,'Ferro')
        for i in range(12):
            g.box(1.18*sin(i*pi/6),-2.95,15.9+1.18*cos(i*pi/6),.14,.05,.14,'Ferro')
        finestral(g,0.,-2.6,8.4,1.,1.9,'Ombra',frame=.2)
    t.box(0.,0.,20.,5.,5.,.2,'Terrat')
    for sx in (-1,1):
        for sd in (-1,1):
            t.box(sx*1.75,sd*1.75,21.7,.55,.55,3.6,c)
            torn(t,sx*2.5,sd*2.5,[(19.8,.3),(20.6,.3),(20.7,.16),(21.,.3),(21.3,.04)],c,6)
    t.box(0.,0.,23.6,4.6,4.6,.4,c)
    for i in range(4):
        g = t.child(0.,0.,0.,90.*i)
        g.face([(-2.4,-2.4,23.8),(2.4,-2.4,23.8),(0.,0.,26.6)],'Teula' if i%2 else 'Teula clara')
    t.tube((0.,0.,26.4),(0.,0.,28.6),.07,'Ferro',n=4)
    t.box(.4,0.,28.,1.1,.06,.4,'Ferro')
    torn(t,.2,0.,[(20.9,.75),(21.2,.68),(21.9,.45),(22.4,.3),(22.6,.05)],'Bronze clar',9)
    # Calendura strikes the hours, little Calendureta the quarters.
    for x,s,coat,legs in ((-1.55,1.15,'Blau','Roig'),(1.7,.8,'Groc','Blau')):
        g = t.child(x,-2.05,20.1)
        for u in (-.16,.16):
            g.tube((u*s,0.,0.),(u*s,0.,.9*s),.13*s,legs,n=5)
        g.tube((0.,0.,.85*s),(0.,0.,1.75*s),.34*s,coat,.26*s,n=7)
        g.lump(0.,0.,2.05*s,.2*s,.2*s,.25*s,'Pell',n=7)
        g.tube((0.,0.,2.2*s),(0.,0.,2.32*s),.42*s,'Blau nit',.2*s,n=8)
        g.beam((.2*s,-.1,1.6*s),(.85*s,-.1,2.2*s),.15*s,.15*s,coat)
        g.beam((.85*s,-.1,2.2*s),(1.15*s,-.1,1.6*s),.1*s,.1*s,'Fusta fosca')


def merce():
    """The convent of la Mercè, a plain nave under tiles with a bell gable, and its cloister with palms."""
    f = Metres('La Mercè',16.4,-3.4,0.,-18.)
    f.box(0.,0.,5.6,25.,11.,11.2,'Crema')
    f.box(0.,-5.55,11.,25.4,.5,.4,'Carreu clar')
    teulada(f,26.4,12.4,11.2,14.6)
    for x in (-8.,-3.,2.,7.):
        arc(f,x,-5.5,5.6,1.3,2.,'Carreu clar','Vitrall',.26,n=6)
        f.box(x+2.5,-5.75,4.4,1.,.7,8.8,'Crema')
    g = f.child(-12.5,0.,0.,-90.)
    g.box(0.,.2,7.8,11.6,.9,15.6,'Carreu')
    g.prism([(-3.,15.6),(3.,15.6),(3.,19.),(0.,21.),(-3.,19.)],-.2,1.,'Carreu')
    f.box(-12.4,-3.2,15.9,1.5,.6,.5,'Carreu clar')
    for s in (-1,1):
        arc(f.child(-11.55,s*1.2,0.,90.),0.,0.,16.,1.1,1.4,'Carreu clar','Ombra',.2,n=6)
    for x,d,w,l in ((-4.,13.,22.,5.),(9.,18.,5.,15.),(-13.,18.,5.,15.)):
        f.box(x,d,3.6,w,l,7.2,'Calç vella')
        teulada(f.child(x,d),w+.8,l+.8,7.2,8.7)
    torn(f,13.2,1.,[(0.,2.6),(14.,2.6),(14.1,3.),(14.6,3.),(16.8,.3),(17.4,.05)],'Carreu',8)
    segna([(13.2,-3.6),(18.8,-5.3),(20.4,-.2),(14.8,1.5)],2.7)


def coloms(rng):
    """Doves circling the bell tower."""
    f = Frame('Coloms')
    for i in range(17):
        a, r = 2.39996*i, rng.uniform(1.6,4.4)
        g = f.child(-2.2+r*cos(a),4.4+.6*r*sin(a),rng.uniform(6.,8.3),rng.uniform(0.,360.))
        t = rng.uniform(-.05,.09)
        for s in (-1,1):
            g.face([(.05,0.,0.),(-.05,0.,0.),(-.02,s*.13,t)][::s],'Lli')
            g.face([(.05,0.,.004),(-.05,0.,.004),(-.02,s*.13,t+.004)][::-s],'Lli')
        g.face([(.09,0.,0.),(-.1,.022,0.),(-.1,-.022,0.)],'Lli')


def balco(f, w, h=1.05, out=.9):
    """An iron balcony on a stone slab."""
    f.box(0.,-out/2,.0,w,out,.2,'Carreu clar')
    f.box(0.,-out,h,w,.08,.1,'Ferro')
    n = max(4,round(w/.34))
    for i in range(n+1):
        panel(f,w*(i/n-.5),-out,h/2,.07,h,'Ferro')
    for s in (-1,1):
        f.box(s*w/2,-out/2,h,.08,out,.1,'Ferro')


# --- The valley of the Vinalopó and what stands beyond the old town -----------------------------

ciutat = bd.City('Elx',3702,start=13.,near=near,far=far,top=skyline,level=-.02,turn=-.52,shrink=.4,cell=(9.2,7.6),
                 storey=.55,pitch=.42,street=.5,warp=.16,haze=(.02,.36),sky=.09,paint=74.)
pla, mida = ciutat.ground, ciutat.size


def corba(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+j))] for j in (-1,0,1,2)]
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
    return out


# The river comes down from the north, passes the castle and leaves the frame on the left.
eix = corba([(-33.4,-40.),(-29.,-24.),(-26.2,-14.),(-23.2,-4.),(-20.6,5.),(-18.6,13.),(-16.6,20.),(-13.8,27.5),(-9.6,35.5),(-3.6,45.5),(4.6,58.5),(11.4,69.),(20.,81.),(31.,97.),(40.,111.)],.9)
eix_np = np.array(eix)
ponts = -5., 5.5, 12.5, 19.6, 31., 64.               # the depths at which bridges cross it


def riu(x, d):
    """The nearest sample of the river, and how far east of its middle a place lies."""
    i = int(np.argmin((eix_np[:,0]-x)**2+(eix_np[:,1]-d)**2))
    a, b, t = eix[i]
    return i, (x-a)*sin(t)-(d-b)*cos(t)


def vora(i, s):
    """The place s metres east of the middle of the river. Everything there shrinks with the city."""
    a, b, t = eix[max(0,min(len(eix)-1,i))]
    return a+s*mida(b)*sin(t), b-s*mida(b)*cos(t)


llit = [(-5.,0.),(-4.2,-.2),(-3.,-.95),(-2.,-1.2),(-1.62,-1.24),(-1.5,-1.5),(-.3,-1.5),(-.24,-1.6),
        (.24,-1.6),(.3,-1.5),(1.5,-1.5),(1.62,-1.24),(2.,-1.2),(3.,-.95),(4.2,-.2),(5.,0.)]


def vall(x, d):
    s = riu(x,d)[1]/mida(d)
    if abs(s) >= 5.:
        return 0.
    return mida(d)*next(-(a[1]+(b[1]-a[1])*(s-a[0])/(b[0]-a[0])) for a,b in zip(llit,llit[1:]) if s <= b[0])


ciutat.ground = lambda x,d: pla(x,d)-vall(x,d)


def vinalopo(rng):
    """The river bed. A concrete channel with a thin run of water, its floor and walls painted from end to end."""
    dry = [bd._matter(t,ciutat.haze,ciutat.sky,shade=.8,grain=1.6) for t in ('a99a66','b5a272','8f8f56','bfa87a')]
    stone = bd._matter('cfc7ba',ciutat.haze,ciutat.sky,shade=.85)
    close, wet = Frame('Vinalopó'), Frame('Vinalopó • aigua')
    distant = Frame('Valley • Vinalopó')
    for i in range(len(eix)-1):
        a, b = i, i+1
        if eix[b][1] > far-1.:
            break
        if eix[b][1] < -15.:
            continue
        f = close if eix[b][1] < 74. else distant
        if 1. < eix[b][1] < 19.:
            # Continue the walk past the shrine on the far bank. The extreme
            # landscape tilt looks down behind the bridge and its parapet.
            bank = [vora(t,s) for t,s in ((a,-7.8),(a,-4.99),(b,-4.99),(b,-7.8))]
            close.face([(*p,pla(*p)+.028) for p in bank],stone)
        for j,((o,y),(p,z)) in enumerate(zip(llit,llit[1:])):
            def at(t, s, h):
                x, d = vora(t,s)
                return x, d, pla(x,d)+h*mida(d)
            mat = stone
            if j in (0,1,2,3,11,12,13,14):
                mat = dry[(i*3+j*5+rng.randrange(2))%4]
            if j == 7 and f is close:
                wet.face([at(a,o,y),at(a,p,z),at(b,p,z),at(b,o,y)],'Fjord')
                continue
            if j in (5,9):
                # Two bands of murals, cut into patches that change colour at a slant.
                tones = Random((i//6)*31+j).sample(murals,3)
                for m in range(4):
                    s0, s1 = o+(p-o)*m/4, o+(p-o)*(m+1)/4
                    f.face([at(a,s0,y),at(a,s1,y),at(b,s1,z),at(b,s0,z)],tones[abs(m-(i%6)//2)%3])
                continue
            f.face([at(a,o,y),at(a,p,z),at(b,p,z),at(b,o,y)],mat)


def volta(f, x, w, spring, rise, d0, d1, top, mat, n=10):
    """The masonry above one arch of a bridge, with its curved soffit."""
    line = [(x-w*.5*cos(pi*i/n),spring+rise*sin(pi*i/n)) for i in range(n+1)]
    for (a,z),(b,y) in zip(line,line[1:]):
        f.face([(a,d0,z),(b,d0,y),(b,d0,top),(a,d0,top)],mat)
        f.face([(b,d1,y),(a,d1,z),(a,d1,top),(b,d1,top)],mat)
        f.face([(a,d0,z),(a,d1,z),(b,d1,y),(b,d0,y)],'Pedra de pont')


def creua(d):
    """The sample of the river nearest to this depth."""
    return min(range(len(eix)),key=lambda i: abs(eix[i][1]-d))


def pont(name, at, spans, w, mat, spring=-7., rise=5.4, shrine=False, pier=2.6):
    """A bridge of round arches across the valley, level with both banks."""
    x, d, t = eix[creua(at)]
    f = Metres(name,x,d,pla(x,d),degrees(t)-90.,k*mida(d))
    full = 27.5
    span = (2*full-(spans+1)*pier)/spans
    for i in range(spans+1):
        a = -full+pier/2+i*(span+pier)
        f.box(a,0.,-4.6,pier,w,9.6,mat)
        if 0 < i < spans:
            f.child(a,-w/2,-9.).prism([(-pier*.7,0.),(pier*.7,0.),(pier*.7,5.),(0.,6.6),(-pier*.7,5.)],-1.2,1.2,mat)
        if i < spans:
            volta(f,a+(span+pier)/2,span,spring,rise,-w/2,w/2,.2,mat)
            arc(f,a+(span+pier)/2,-w/2,spring,span,0.,'Carreu clar',None,.7,rise=rise,n=12,out=.2)
    f.box(0.,0.,.3,2*full+6.,w+.7,.35,'Carreu clar')
    f.box(0.,0.,.5,2*full+6.,w-1.2,.1,'Asfalt')
    for s in (-1,1):
        f.box(0.,s*(w/2),1.,2*full+6.,.5,1.2,mat)
        for i in range(7):
            u = -full+2*full*i/6
            f.tube((u,s*(w/2),1.5),(u,s*(w/2),5.2),.11,'Ferro',n=4)
            f.lump(u,s*(w/2),5.5,.38,.38,.45,'Fanal',n=6)
    if shrine:
        for s in (-1,1):
            g = f.child(0.,s*(w/2+.4),.4)
            g.box(0.,0.,2.6,3.2,2.4,5.2,'Calç')
            arc(g,0.,-1.2,1.2,1.5,1.7,'Carreu clar','Ombra',.25,n=6)
            g.box(0.,0.,5.3,3.7,2.9,.3,'Carreu clar')
            cupola(g.child(0.,0.,5.4),1.6,2.2,['Rajola blava 0','Rajola blava 1'],'Nervi clar',rows=4,cols=1,skirt=.3,rib=.1)
    return f


def cinta(f, line, w, thick, mat, rail='Lli', high=.16):
    """A ribbon with side rails through (x, d, z, width) points."""
    way = []
    for i,(x,d,z) in enumerate(line):
        p, q = line[max(0,i-1)], line[min(len(line)-1,i+1)]
        n = hypot(q[0]-p[0],q[1]-p[1])
        way.append((x,d,z,(q[1]-p[1])/n,-(q[0]-p[0])/n))
    def at(p, o, h):
        return p[0]+p[3]*o*w/2,p[1]+p[4]*o*w/2,p[2]+h
    for p,q in zip(way,way[1:]):
        f.face([at(p,-1,0.),at(p,1,0.),at(q,1,0.),at(q,-1,0.)],mat)
        for s in (-1,1):
            e = [at(p,s,-thick),at(q,s,-thick),at(q,s,high),at(p,s,high)]
            f.face(e,rail)
            f.face(e[::-1],rail)


def passarela(depth):
    """A white concrete footbridge that forks half-way across the bed."""
    f, t = Frame('Passarel·les'), creua(depth)
    def at(a, s, h):
        i = int(a)
        (x,d), (y,e) = vora(i,s), vora(i+1,s)
        x, d = x+(a-i)*(y-x), d+(a-i)*(e-d)
        return x, d, pla(x,d)+h*mida(d)
    q = mida(at(t,0,0)[1])
    def bow(p, r, n=9):
        return [at(p[0]+(r[0]-p[0])*(u*u*(3-2*u)),p[1]+(r[1]-p[1])*u,p[2]+(r[2]-p[2])*u-.16*sin(pi*u)) for u in (i/n for i in range(n+1))]
    for p,r in (((t+2,5.4,.02),(t,.2,-.2)),((t,.2,-.2),(t-3,-5.4,.02)),((t,.2,-.2),(t+4,-5.4,.02))):
        cinta(f,bow(p,r),.62*q,.14*q,'Formigó')
    for s in (.2,):
        x, d, z = at(t,s,-.2)
        f.tube((x,d,z-1.4*q),(x,d,z-.05),.2*q,'Formigó',.3*q,n=8)


def bimillenari():
    """The suspension bridge of the northern ring road, hung from one portal pylon on the west bank."""
    x, d, t = eix[creua(64.)]
    f = Metres('Pont del Bimil·lenari',x,d,pla(x,d),degrees(t)-90.,.079)
    f.box(12.,0.,1.2,190.,14.,2.2,'Formigó')
    p = -52.
    for s in (-1,1):
        f.tube((p,s*7.5,-10.),(p,s*5.2,44.5),2.2,'Lli',1.5,n=6)
        rope = [(p+130.*u,s*(5.2+1.6*min(1.,3*u)),44.5*(1-u)**2+3.) for u in (i/12 for i in range(13))]
        f.line(rope,.55,'Lli',n=4)
        f.line([(p,s*5.2,44.5),(p-34.,s*6.6,2.)],.6,'Lli',n=4)
        for a in rope[1:-2]:
            f.tube((a[0],a[1],2.),a,.28,'Lli',n=3)
    for z in (16.,40.):
        f.box(p,0.,z,2.6,12.4,2.4,'Lli')
    f.lump(p,-5.2,46.4,1.,1.,1.,'Pilot',n=6)


def altamira():
    """The palace of Altamira. Its great square keep stands over the river, walls and round towers behind."""
    x, d = lloc(-91.,100.)
    f = Metres('Altamira',x,d,pla(x,d)-.05,nord,k*1.02)
    ring = [(-12.,-22.),(16.,-20.),(22.,12.),(3.,23.),(-19.,14.)]
    m, c = 'Maçoneria', 'Carreu clar'
    prisma(f,ring,-4.,.4,'Tàpia','Llosa')
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        g = f.child((a[0]+b[0])/2,(a[1]+b[1])/2,0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
        w = hypot(b[0]-a[0],b[1]-a[1])
        g.box(0.,.9,4.,w,1.9,16.,'Tàpia' if i%2 else m)
        g.box(0.,.9,12.1,w,2.1,.3,c)
        merlets(g,(-w/2+2.,.5),(w/2-2.,.5),12.2,1.3,1.5,1.1,.8,m)
        for u in (-.28,0.,.28):
            arc(g,u*w,-.05,6.6,1.2,1.5,c,'Finestra 3',.24,n=6)
    def torre(x, d, r, h, mat):
        torn(f,x,d,[(-4.,r*1.1),(0.,r*1.04),(h,r),(h,r*1.16),(h+1.1,r*1.16)],mat,14)
        for i in range(9):
            a = 2*pi*i/9
            f.child(x+r*1.05*cos(a),d+r*1.05*sin(a),h+1.1,degrees(a)+90.).box(0.,0.,.7,1.4,.7,1.4,mat)
    torre(16.,-20.,4.3,14.,m)
    torre(3.,23.,4.,13.,m)
    torre(-19.,14.,4.,13.,m)
    # The restored corner tower of rammed earth.
    f.box(22.,12.,6.,8.4,8.4,20.,'Tàpia')
    for s,t in ((0.,-1.),(1.,0.)):
        g = f.child(22.,12.,16.,90. if s else 0.)
        merlets(g,(-4.2,-3.9),(4.2,-3.9),0.,1.3,1.6,.9,.6,'Tàpia')
    # The keep: rammed earth below, rubble with ashlar corners above, a projecting battlement on corbels.
    h = 9.6
    q = f.child(-7.5,-18.)
    q.box(0.,0.,4.,h,h,16.,'Tàpia')
    q.box(0.,0.,16.2,h,h,8.4,m)
    for sx in (-1,1):
        for sd in (-1,1):
            for z in range(8):
                a, b = (1.5,1.) if z%2 else (1.,1.5)
                q.box(sx*(h/2-a/2+.06),sd*(h/2-b/2+.06),12.2+z*1.05,a,b,.95,c)
    for side in range(4):
        g = q.child(0.,0.,0.,90.*side)
        for i in range(7):
            g.box((i/6-.5)*(h-.6),-h/2-.3,20.6,.55,.9,1.1,c)
        g.box(0.,-h/2-.35,21.9,h+1.4*(side%2 == 0),.7,1.7,m)
        merlets(g,(-h/2-.7,-h/2-.35),(h/2-.2,-h/2-.35),22.7,1.2,1.5,.9,.7,m)
        arc(g,-1.4,-h/2,14.4,1.1,1.6,c,'Ombra',.25,n=6)
        finestral(g,1.8,-h/2,8.,1.,1.7,'Ombra',frame=.2)
    q.box(0.,0.,21.3,h+.4,h+.4,.2,'Terrat vell')
    q.tube((1.,1.,21.4),(1.,1.,31.),.1,'Lli',n=4)
    senyera(q,1.,1.,27.6,5.4,3.3)
    # Roofs and palms inside the walls.
    for a,b,w,l,z in ((4.,-13.5,17.,8.,13.),(16.5,-1.,8.,17.,12.6),(-12.5,3.,7.,17.,12.4)):
        f.box(a,b,z/2,w,l,z,'Crema')
        teulada(f.child(a,b),w+.8,l+.8,z,z+3.,step=1.6)


def parc(rng):
    """The municipal palm park north-east of the castle, with its round pavilion and dovecote."""
    grass = bd._matter('8d9358',ciutat.haze,ciutat.sky,shade=.78,grain=1.2)
    path = bd._matter('d8bd94',ciutat.haze,ciutat.sky,shade=.86)
    f = Frame('Parc Municipal')
    for i in range(26):
        for j in range(24):
            e = [(-12.+a*1.25+.5*sin(.5*b),13.4+b*1.45+.4*sin(.7*a)) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            if any(al_parc(*p) for p in e):
                f.face([(*p,pla(*p)+.02-vall(*p)) for p in e],path if (i+2*j)%7 == 0 else grass)
    x, d = 7.6, 25.4
    g = Metres('Rotonda',x,d,pla(x,d),0.,k*mida(d))
    torn(g,0.,0.,[(0.,7.),(.8,7.),(.81,6.6)],'Carreu clar',14)
    for i in range(10):
        a = 2*pi*i/10
        g.tube((5.6*cos(a),5.6*sin(a),.8),(5.6*cos(a),5.6*sin(a),6.),.34,'Calç',.28,6)
    torn(g,0.,0.,[(6.,6.5),(6.9,6.5),(6.95,6.2),(8.6,4.4),(9.8,2.2),(10.2,.2)],'Calç',14)
    x, d = 12.6, 28.
    g = Metres('Colomer',x,d,pla(x,d),0.,k*mida(d))
    torn(g,0.,0.,[(-1.,3.6),(10.,3.3),(10.1,3.8),(10.6,3.8),(12.8,.2)],'Calç',12)
    torn(g,0.,0.,[(10.62,3.75),(13.,.15)],'Teula',12)
    stand = []
    for i in range(2600):
        a, b = rng.uniform(-11.,17.), rng.uniform(13.6,31.)
        gap = (1.35+.75*sin(.62*a+.5*b)+.2*rng.random())*(1.3 if a > 1. else 1.)
        if (al_parc(a,b) and hypot(a-7.6,b-25.4) > 1.9 and hypot(a-12.6,b-28.) > 1.2
                and all(hypot(a-p,b-q) > gap for p,q in stand)):
            stand.append((a,b))
    f = Frame('Parc • troncs')
    for a,b in stand:
        wall = in_castell(a,b,4.2)
        if wall and rng.random() < .5:
            copa(f.child(a,b,pla(a,b)),'Courtyard trees • castell',rng.choice(('Fulla','Olivera')),rng.uniform(.6,.85),.36,rng,4)
            continue
        palmera(f.child(a,b,pla(a,b)),(rng.uniform(1.1,1.5) if wall else rng.uniform(1.5,2.3))*mida(b),rng,1 if b < 20. else 0,'parc')


def al_parc(x, d):
    """The green belt north of the old town: the castle garden, the municipal park and the groves beyond."""
    if riu(x,d)[1] < 5.2*mida(d) or in_castell(x,d):
        return False
    return -11. < x < 2.4 and 13.2 < d < 32. or 2.4 <= x < 17. and 17.+.2*max(0.,x-6.) < d < 31.


def in_castell(x, d, front=0.):
    a, b = lloc(-91.,100.)
    u, v = (x-a)*.866-(d-b)*.5, (x-a)*.5+(d-b)*.866
    return -4.6-front < u < 5.4+front and -5.-front < v < 5.6


# --- Palms and other green ---------------------------------------------------------------------

def palmera(f, h, rng, near=1, name='palmerar', dates=None, tag='Crown clusters • '):
    """A date palm. Stiff arching fronds with leaflets, the old ones hanging, and orange bunches of dates."""
    n = (5,6,7)[near]
    side, lean = rng.uniform(0.,2*pi), rng.uniform(0.,.07)*h
    a, b = lean*cos(side), lean*sin(side)
    r = (.028+.0065*h)*(1.25 if near == 0 else 1.)
    if near:
        f.tube((0.,0.,-.03),(a*.25,b*.25,h*.5),r*1.22,'Tronc',r*.95,n)
        f.tube((a*.25,b*.25,h*.5),(a,b,h),r*.95,'Tronc',r*.92,n)
    else:
        f.tube((0.,0.,-.03),(a,b,h),r*1.1,'Tronc',r*.9,n)
    crown = f.child(a,b,h,degrees(rng.uniform(0.,2*pi)),name=tag+name)
    first = len(crown.parts.faces)
    if near:
        crown.lump(0.,0.,-.4*r,r*1.55,r*1.55,r*2.3,'Tronc clar',rng,n=6)
    count, steps = ((12,2),(22,5),(34,8))[near]
    size, sunny = .33+.18*h, rng.uniform(-.6,.8)
    for i in range(count):
        y = (i+.5)/count                                   # from the oldest frond to the upright heart
        turn = 2.39996*i+rng.uniform(-.14,.14)
        rise = radians(-34.+116.*y**.85+rng.gauss(0.,4.))
        bend = radians(64.-14.*y+rng.uniform(-9.,9.))
        length = size*(.86+.26*sin(pi*min(1.,1.1*y)))*rng.uniform(.9,1.08)
        ca, sa = cos(turn), sin(turn)
        q, z, spine = 0., 0., []
        for j in range(steps+1):
            t = j/steps
            e = rise-bend*t**1.3
            spine.append((q,z,e,t))
            q, z = q+length/steps*cos(e-bend*.5/steps), z+length/steps*sin(e-bend*.5/steps)
        tone = 1.+sunny+3.2*y+rng.uniform(-.7,.9)
        old = near and y < .1 and rng.random() < .75
        for (q0,z0,e,t),(q1,z1,_,t1) in zip(spine,spine[1:]):
            if t < .08 and near == 2:
                continue
            w = length*(.23 if near else .3)*sin(pi*(.16+.78*(t+t1)/2))**.8
            ahead, lift = w*(.45+.75*t), w*(.34*y-.32)
            for s in (-1,1):
                tip = q1+ahead*cos(e)-lift*sin(e), z1+ahead*sin(e)+lift*cos(e)
                p, o = (q0*ca,q0*sa,z0), (q1*ca,q1*sa,z1)
                v = (tip[0]*ca-s*w*sa,tip[0]*sa+s*w*ca,tip[1])
                mat = 'Palma seca' if old else 'Palmera %d'%max(0,min(6,int(tone+(.5 if s > 0 else 0.)+.9*t)))
                crown.face((p,o,v) if s > 0 else (o,p,v),mat)
        if near == 2:
            for (q0,z0,*_),(q1,z1,*_) in zip(spine[::3],spine[3::3]):
                u = .011*size
                crown.face([(q0*ca+u*sa,q0*sa-u*ca,z0+.006),(q1*ca+u*sa,q1*sa-u*ca,z1+.006),(q1*ca-u*sa,q1*sa+u*ca,z1+.006),
                            (q0*ca-u*sa,q0*sa+u*ca,z0+.006)],'Palma seca' if old else 'Palmera 6')
    if near and (rng.random() < .72 if dates is None else dates):
        for i in range(rng.randint(4,7) if near == 2 else 3):
            u, l = 2.4*i+rng.random(), size*rng.uniform(.2,.34)
            crown.lump(l*cos(u),l*sin(u),-size*rng.uniform(.12,.26),.07*size,.07*size,.13*size,'Dàtil %d'%rng.randrange(2),rng,n=5,bands=2+(near == 2))
    crown.finish_crown(first)


def encaputxada(f, h, rng):
    """A palm tied up in a hood, so that its young leaves stay white for Palm Sunday."""
    r = .034+.006*h
    f.tube((0.,0.,-.03),(0.,0.,h),r*1.2,'Tronc',r,7)
    crown = f.child(0.,0.,h,name='Crown clusters • palmerar')
    first = len(crown.parts.faces)
    for a,b,p,q in ((-.05,.07,.25,.17),(.25,.17,.8,.15),(.8,.15,1.35,.05)):
        crown.tube((0.,0.,a),(0.,0.,p),b,'Feix',q,8)
    for z in (.32,.58,.84):
        crown.tube((0.,0.,z),(0.,0.,z+.035),.178,'Fusta fosca',.178,8)
    for i in range(9):
        leaf(crown,(0.,0.,1.22),.34,.05,2.4*i,.3,'Palmera %d'%(3+i%3))
        leaf(crown,(0.,0.,.02),.5,.08,2.4*i,-.34,'Palma seca')
    crown.finish_crown(first)


def copa(f, name, family, h, r, rng, count=7, flat=.62):
    """A broadleaf crown made of sprays around a short trunk."""
    f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Tronc',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.4,.56)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*flat,
                    '%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


# --- People and small things -------------------------------------------------------------------

def persona(f, rng, h=.33, coat=None):
    h *= rng.uniform(.88,1.1)
    coat = coat or rng.choice(('Lli','Lli','Blau','Roig','Groc','Turquesa','Verd','Rosa','Lila','Blau nit','Taronja'))
    legs, skin = rng.choice(('Blau nit','Blau nit','Lli','Fusta','Zinc')), rng.choice(('Pell','Pell','Pell fosca'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,coat,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Cabell','Cabell','Fusta','Canya','Lli')),.045*h,n=6)


def colla(name, spots, rng, h=.33):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for i in range(count):
            r = (i-(count-1)*.5)*.19
            persona(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


def bicicleta(f, rng):
    """A cyclist, riding towards +x."""
    for u in (-.14,.14):
        f.tube((u,-.008,.09),(u,.008,.09),.09,'Goma',n=10)
        f.tube((u,-.012,.09),(u,.012,.09),.066,'Zinc',n=8)
    paint = rng.choice(('Roig','Turquesa','Groc','Verd'))
    for a,b in (((-.14,0.,.09),(-.03,0.,.21)),((-.03,0.,.21),(.1,0.,.2)),((.1,0.,.2),(.14,0.,.09)),((-.14,0.,.09),(.02,0.,.08)),((.02,0.,.08),(.1,0.,.2))):
        f.tube(a,b,.01,paint,n=4)
    f.tube((-.04,0.,.24),(.02,0.,.4),.042,rng.choice(('Lli','Roig','Blau','Groc')),.05,6)
    for s in (-1,1):
        f.tube((-.04,s*.025,.24),(.04,s*.035,.14),.022,'Blau nit',n=4)
        f.tube((.01,s*.045,.37),(.11,s*.05,.25),.014,'Pell',n=3)
    f.lump(.035,0.,.445,.026,.025,.03,'Pell',n=6,bands=2)
    f.tube((.03,0.,.455),(.03,0.,.49),.034,'Lli',.014,6)


def cotxe(f, l, paint, van=False):
    """A small car, nose towards +x."""
    f.box(0.,0.,.155*l,l,.42*l,.13*l,paint)
    top = .4*l if van else .36*l
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*l,-.2*l),(b*l,-.2*l),(b*l,.2*l),(a*l,.2*l)]
    up = [(c*l,-.165*l),(e*l,-.165*l),(e*l,.165*l),(c*l,.165*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*l),(*low[j],.22*l),(*up[j],top),(*up[i],top)],'Vidre fosc')
    f.box((c+e)*.5*l,0.,top+.008*l,(e-c)*l+.02*l,.35*l,.025*l,paint)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*l,s*.17*l,.085*l),(u*l,s*.216*l,.085*l),.085*l,'Goma',n=8)
    for s in (-1,1):
        f.box(.5*l,s*.14*l,.17*l,.012*l,.08*l,.04*l,'Bombeta')
        f.box(-.5*l,s*.15*l,.18*l,.012*l,.07*l,.04*l,'Pilot')


def fanal(f, h=.95, light=True, watts=4.4):
    """A cast-iron street lamp with one lantern."""
    torn_mini(f,[(0.,.07*h),(.05*h,.07*h),(.08*h,.045*h),(.2*h,.03*h),(.24*h,.02*h),(.82*h,.015*h)],'Ferro',6)
    f.tube((0.,0.,.82*h),(0.,0.,.95*h),.035*h,'Fanal',.055*h,n=6)
    f.tube((0.,0.,.95*h),(0.,0.,1.02*h),.075*h,'Ferro',.012*h,n=6)
    if light:
        f.light('Fanal',(0.,-.02,.8*h),watts*h*h,.1*h,'ffc27c')


def torn_mini(f, profile, mat, n=8):
    for (a,r),(b,q) in zip(profile,profile[1:]):
        f.tube((0.,0.,a),(0.,0.,b),r,mat,q,n)


def ombrela(f, r, cloth, h=.46):
    f.tube((0.,0.,0.),(0.,0.,h+.12),.012,'Fusta',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a),r*sin(a),h),(r*cos(b),r*sin(b),h),(0.,0.,h+.13)],cloth if i%2 or cloth == 'Lli' else 'Lli')
    f.tube((0.,0.,.14),(0.,0.,.16),.12,'Lli',n=8)
    for i in range(3):
        a = 2.1*i+.4
        f.box(.22*cos(a),.22*sin(a),.08,.08,.08,.02,'Fusta')
        f.box(.26*cos(a),.26*sin(a),.14,.06,.06,.13,'Fusta')


def test(f, r, rng, kind='Fulla'):
    """A flower pot."""
    f.tube((0.,0.,0.),(0.,0.,r*1.3),r*.7,'Test',r,n=7)
    g = f.child(name='Terrace flowers • tests')
    if kind == 'Buguenvíl·lea':
        g.lump(0.,0.,r*1.9,r*1.2,r*1.2,r,'Fulla 3',rng,n=6)
        for i in range(5):
            a = 2.4*i
            g.lump(r*.8*cos(a),r*.8*sin(a),r*(1.9+.12*i),r*.45,r*.45,r*.4,'Buguenvíl·lea %d'%(i%4),rng,n=5,bands=2)
    else:
        for i in range(6):
            leaf(g,(0.,0.,r*1.3),r*2.4,r*.7,2.4*i+rng.random(),r*1.6,'%s %d'%(kind,2+i%4))


# --- Houses of the old town ----------------------------------------------------------------------

grid, west, south = .2, -34., -22.
roofs = np.full((340,220),-9.)


def segna(loop, h):
    """Remember how tall the town is here, so nothing is drawn behind it."""
    xs, ds = [p[0] for p in loop], [p[1] for p in loop]
    i0, i1 = [max(0,min(339,int((v-west)/grid))) for v in (min(xs),max(xs))]
    j0, j1 = [max(0,min(219,int((v-south)/grid))) for v in (min(ds),max(ds))]
    x = west+grid*(np.arange(i0,i1+1)+.5)[:,None]
    d = south+grid*(np.arange(j0,j1+1)+.5)[None,:]
    mask = np.ones((i1-i0+1,j1-j0+1),bool)
    for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]):
        mask &= (c-a)*(d-b)-(e-b)*(x-a) >= 0.
    part = roofs[i0:i1+1,j0:j1+1]
    part[mask] = np.maximum(part[mask],h)


def quota(x, d):
    i, j = int((x-west)/grid), int((d-south)/grid)
    return roofs[i,j] if 0 <= i < 340 and 0 <= j < 220 else -9.


def vist(x, d, z, slack=.3):
    """Whether the camera sees a point over the houses in front of it."""
    u, v = -x, -(focus+d)
    n = hypot(u,v)
    return all(z+.277*s+slack > quota(x+u/n*s,d+v/n*s) for s in (.3,.6,.9,1.3,1.8,2.4,3.2,4.2,5.5,7.,9.))


def cara(a, b):
    """How squarely a wall faces the camera."""
    x, d = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    u, v = -x, -(focus+d)
    return ((b[1]-a[1])*u-(b[0]-a[0])*v)/max(1e-6,hypot(b[0]-a[0],b[1]-a[1])*hypot(u,v))


def mur(f, a, b):
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,0.,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])


def obertura(f, x, z, w, h, shut, rng, close=True):
    """A window with its roller blind, half-way down more often than not."""
    if close:
        f.box(x,-.004,z+h*.5,w+.07,.03,h+.07,'Carreu clar')
    panel(f,x,-.021,z+h*.5,w,h,vidre(rng))
    how = rng.choice((0.,0.,.25,.4,.6,.85))
    if how:
        panel(f,x,-.027,z+h*(1.-how*.5),w,h*how,shut)


def barana(f, x, z, w, reach, rng, close=True):
    """A balcony with iron bars and a few pots."""
    f.box(x,-reach*.5,z-.02,w,reach,.045,'Carreu clar')
    f.box(x,-reach+.01,z+.2,w,.018,.018,'Ferro')
    for i in range(max(4,round(w/.08))+1):
        panel(f,x+w*(i/max(4,round(w/.08))-.5),-reach+.005,z+.1,.012,.2,'Ferro')
    for s in (-1,1):
        f.box(x+s*w*.5,-reach*.5,z+.2,.018,reach,.018,'Ferro')
    if close and rng.random() < .5:
        g = f.child(name='Terrace flowers • balcons')
        for i in range(rng.randint(3,5)):
            g.lump(x+w*rng.uniform(-.42,.42),-reach-.01,z+.16,.055,.045,.06,
                   rng.choice(('Fulla 4','Buguenvíl·lea 1','Buguenvíl·lea 2','Fulla 3','Buguenvíl·lea 3')),rng,n=5,bands=2)


def tendal(f, x, z, w, reach, cloth):
    """An awning over a shop."""
    n = max(3,round(w/.11))
    for i in range(n):
        a, b = x+w*(i/n-.5), x+w*((i+1)/n-.5)
        f.face([(a,-reach,z-.12),(b,-reach,z-.12),(b,-.01,z),(a,-.01,z)],cloth if i%2 else 'Lli')


def façana(f, a, b, top, rng, shut, near=True, street=True):
    """Doors, windows and balconies on the part of a wall that the camera can see."""
    look = cara(a,b)
    if look < .13:
        return
    if look < .3:
        near, rng = False, Random(round(97*a[0]+13*b[1]))
    g, w = mur(f,a,b)
    if w < .5:
        return
    floors, bays = max(1,round((top-.05)/.6)), max(1,int(w/(.6 if near else .8)))
    step = (top-.06)/floors
    ox, od = (a[0]+b[0])*.5, (a[1]+b[1])*.5
    ux, ud = (b[0]-a[0])/w, (b[1]-a[1])/w
    style = rng.random()
    if near and rng.random() < .6:
        g.box(0.,-.02,step,w,.05,.035,'Carreu clar')
    for j in range(floors):
        for i in range(bays):
            u = w*((i+.5)/bays-.5)
            x, d = ox+ux*u+ud*.12, od+ud*u-ux*.12
            z = step*j+step*.3
            if quota(x,d) > z or not vist(x,d,z+.3) or rng.random() < .08:
                continue
            if not j and street and rng.random() < .62:
                if rng.random() < .3 and w/bays > .55:
                    panel(g,u,-.012,.24,.42,.42,rng.choice((finestres[4],finestres[3],'Vidre fosc')))
                    tendal(g,u,.55,.5,.22,rng.choice(('Roig','Verd','Groc','Blau','Taronja')))
                else:
                    g.box(u,-.004,.22,.27,.03,.48,'Carreu clar')
                    panel(g,u,-.021,.21,.2,.42,rng.choice(('Porta','Porta','Porta verda',finestres[4])))
            elif j and near and style < .72 and w/bays > .5 and (i+j)%2 == int(style*10)%2:
                obertura(g,u,step*j+.05,.19,.42,shut,rng)
                barana(g,u,step*j+.03,.42,.16,rng)
            else:
                obertura(g,u,z,.18,.29,shut,rng,near)


def cos_(f, loop, z, h, wall, floor, rail=.17, edge=.07):
    """A flat-roofed block. Its parapet hides a tiled terrace. Returns the outline of the terrace."""
    inner = inset(loop,edge)
    if len(inner) != len(loop):
        prisma(f,loop,z,h,wall,floor)
        return []
    for a,b,c,e in zip(loop,loop[1:]+loop[:1],inner,inner[1:]+inner[:1]):
        f.face([(*a,z),(*b,z),(*b,h+rail),(*a,h+rail)],wall)
        f.face([(*a,h+rail),(*b,h+rail),(*e,h+rail),(*c,h+rail)],'Carreu clar')
        f.face([(*e,h),(*c,h),(*c,h+rail),(*e,h+rail)],wall)
    f.face([(*p,h) for p in inner],floor)
    return inner


def roba(f, w, rng):
    """Washing between two poles."""
    for s in (-1,1):
        f.tube((s*w*.5,0.,0.),(s*w*.5,0.,.42),.01,'Ferro',n=4)
    f.line([(-w*.5,0.,.41),(0.,0.,.37),(w*.5,0.,.41)],.005,'Corda',n=3)
    n = max(3,int(w/.17))
    for i in range(n):
        if rng.random() < .12:
            continue
        x, q = w*((i+.5)/n-.5), w/n*.42
        z, h = .375+.09*abs(x)/w, rng.uniform(.13,.27)
        f.face([(x-q,0.,z),(x-q,-.02,z-h),(x+q,.015,z-h),(x+q,0.,z)],
               rng.choice(('Lli','Lli','Lli','Roig','Blauet','Groc','Rosa','Turquesa','Blau','Lila')))


def terrat(f, roof, h, rng, near):
    """What people keep on the roof: washing, tanks, aerials, chairs, pots."""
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
                return f.child(x,d,h,rng.uniform(-18.,18.)+nord*(rng.random() < .5))
    size = area(room)
    if size > .8 and rng.random() < .4:
        g = spot(.5)
        if g:
            roba(g,rng.uniform(.8,1.2),rng)
    if near and size > .7 and rng.random() < .3:
        g = spot(.34)
        if g:
            ombrela(g,.32,rng.choice(('Lli','Roig','Turquesa','Groc','Verd')))
    if rng.random() < .4:
        g = spot(.17)
        if g:
            g.tube((0.,0.,.05),(0.,0.,.27),.1,rng.choice(('Lli','Lli','Blauet','Zinc')),n=8)
    if rng.random() < .4:
        g = spot(.1)
        if g:
            g.tube((0.,0.,0.),(0.,0.,.62),.008,'Zinc',n=3)
            for z,w in ((.6,.12),(.55,.17),(.5,.22)):
                g.box(0.,0.,z,w,.008,.008,'Zinc')
    if rng.random() < .4:
        g = spot(.13)
        if g:
            g.box(0.,0.,.1,.2,.12,.17,'Lli')
            panel(g,-.02,-.062,.1,.12,.12,'Zinc')
    if near:
        for _ in range(rng.choice((0,1,2,3))):
            g = spot(.09)
            if g:
                test(g,.06,rng,rng.choice(('Fulla','Palmera','Buguenvíl·lea')))


def casa(f, lot, h, rng, wall, near):
    """One house, mostly under a tiled terrace with the stair hut on top, sometimes under a low hipped roof."""
    x, d = middle(lot)
    shut = rng.choice(('Persiana verda','Persiana blanca','Persiana blanca','Persiana bruna','Persiana blava'))
    pitched = len(lot) == 4 and rng.random() < .24
    if pitched:
        prisma(f,lot,0.,h,wall)
        out = outset(lot,.08)
        a, b, c, e = out if hypot(out[1][0]-out[0][0],out[1][1]-out[0][1]) >= hypot(out[2][0]-out[1][0],out[2][1]-out[1][1]) else out[1:]+out[:1]
        rise = .19*hypot(c[0]-b[0],c[1]-b[1])
        def mid(p, q, t):
            return p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t
        l, r = mid(mid(a,e,.5),mid(b,c,.5),.2), mid(mid(a,e,.5),mid(b,c,.5),.8)
        for p,q,s,t in ((a,b,r,l),(c,e,l,r),(b,c,r,r),(e,a,l,l)):
            n = max(3,round(hypot(q[0]-p[0],q[1]-p[1])/.2))
            for i in range(n):
                u, v = i/n, (i+1)/n
                f.face([(*mid(p,q,u),h),(*mid(p,q,v),h),(*mid(t,s,v),h+rise),(*mid(t,s,u),h+rise)],'Teula' if i%2 else 'Teula clara')
        prisma(f,out,h-.06,h-.005,'Teula')
        roof = []
    else:
        roof = cos_(f,lot,0.,h,wall,rng.choice(('Terrat','Terrat','Terrat clar','Terrat clar','Terrat vell','Terrat vell','Terrat gris','Calç vella')))
    for a,b in zip(lot,lot[1:]+lot[:1]):
        façana(f,a,b,h,rng,shut,near)
        if cara(a,b) > .3 and rng.random() < .4 and not pitched:
            g, w = mur(f,a,b)
            g.box(0.,-.02,h-.03,w,.06,.05,'Carreu clar')
    if not roof:
        return
    if rng.random() < .62 and area(roof) > 1.4:
        part = tidy(inset(cut(roof,rng,0.)[rng.randrange(2)],.012))
        if part and area(part) > .35:
            rise = h+rng.uniform(.46,.6)
            segna(part,rise)
            cos_(f,part,h,rise,rng.choice((wall,'Calç','Calç')),rng.choice(('Terrat','Terrat gris','Terrat clar')),.08,.05)
            for a,b in zip(part,part[1:]+part[:1]):
                if cara(a,b) > .35 and quota((a[0]+b[0])*.5+(b[1]-a[1])*.12,(a[1]+b[1])*.5-(b[0]-a[0])*.12) < rise-.2:
                    g, w = mur(f,a,b)
                    if w > .5:
                        panel(g,-w*.2,-.008,h+.21,.17,.38,rng.choice((shut,'Porta',vidre(rng,True))))
    terrat(f,roof,h,rng,near)


def pati(f, lot, rng):
    """A small square or walled garden with palms between the houses."""
    x, d = middle(lot)
    cos_(f,lot,0.,.03,'Calç',rng.choice(('Llosa','Marge','Terrat clar')),.36,.08)
    segna(lot,.2)
    palmera(f.child(x,d,.03),rng.uniform(2.5,3.3),rng,1)
    for a,b in inset(lot,.5):
        if rng.random() < .6:
            copa(f.child(x+(a-x)*.8,d+(b-d)*.8,.03),'Courtyard trees • patis',rng.choice(('Fulla','Olivera')),rng.uniform(.8,1.2),.42,rng,5)


def hort(x, d):
    """From the grove, whose axis is the lane, to the scene."""
    return -1.5+.9895*x-.1444*d, -8.+.1444*x+.9895*d


barris = {
    'Mercè': [[(20.6,-5.4),(24.6,-5.),(24.6,1.6),(21.4,1.2)], [(11.9,-5.6),(13.2,-5.5),(14.2,-.4),(11.7,-.6)]],
    'Vila Murada': [[(8.4,.9),(24.,2.6),(24.,16.),(13.,16.),(7.6,12.6)], [(-3.5,8.7),(3.4,5.1),(7.2,3.5),(6.8,6.8),(6.6,12.6),(-3.8,12.6)],
                    [(-12.6,-1.4),(-8.,-.6),(-7.4,3.),(-5.4,7.8),(-5.,12.6),(-12.6,12.6)]],
    'Fossar': [[(-15.6,-9.),(-13.1,-8.4),(-13.4,2.),(-14.6,2.)]],
}

# Houses stay below the line of sight to these places: x, d, height, half width.
lliures = ((-1.3,-2.9,.05,1.3), (7.2,-6.8,.45,2.3), (-7.2,-6.3,1.5,.7), (1.6,-6.2,.5,2.1), (-9.6,-5.6,.6,1.8), (-4.6,-.6,.5,2.4),
           (-6.4,21.6,.3,3.4), (-1.6,21.4,.6,2.2), (10.,18.,1.,5.))


def vila(rng):
    """The streets of the Vila Murada and the Raval, close around the basilica."""
    cases = []
    for name,loops in barris.items():
        for loop in loops:
            for lot in solars(loop,rng):
                lot = tidy(inset(lot,.012),.4)
                if not lot or area(lot) < .9:
                    continue
                x, d = middle(lot)
                u, top = lens.see(x,d,1.)
                if abs(u) > 23.4:
                    continue
                h = rng.choice((1.24,1.24,1.8,1.8,1.86,2.4))+rng.uniform(-.05,.08)
                for a,b,z,w in lliures:
                    if d < b and abs(x-a*(180.+d)/(180.+b)) < w+1.:
                        h = min(h,max(.72,z+.262*(b-d-.8)))
                wall = rng.choice(('Calç','Calç','Calç','Calç vella','Calç vella','Crema','Crema','Ocre','Sorra','Rosat','Terra cuita','Blauet'))
                cases.append((name,lot,h,wall))
                segna(lot,h)
    for name,lot,h,wall in cases:
        x, d = middle(lot)
        if abs(x) > 6. and Random(round(41*x-7*d)).random() < .1:
            pati(Frame('Vila • '+name),lot,Random(round(19*x+5*d)))
            continue
        casa(Frame('Vila • '+name),lot,h,Random(round(97*x+13*d)),wall,d < 8. and abs(x) < 20.)


# --- The palm grove ------------------------------------------------------------------------------

horts = Frame('Horts',-1.5,-8.,0.,8.3)
part = Frame('Farm parcels',-1.5,-8.,0.,8.3)


def tros(x0, x1, d0, d1, mat, z=.012):
    part.face([(x0,d0,z),(x1,d0,z),(x1,d1,z),(x0,d1,z)],mat)


def alfals(x0, x1, d0, d1, rng, name='Terrace flowers • alfals'):
    """Beds of lucerne between little irrigation banks."""
    tros(x0,x1,d0,d1,'Userda',.02)
    g = horts.child(name=name)
    n = max(1,round((x1-x0)/1.1))
    for i in range(n+1):
        x = x0+(x1-x0)*i/n
        part.box(x,(d0+d1)/2,.035,.12,d1-d0,.07,'Marge')
    for i in range(round((x1-x0)*(d1-d0)*10.)):
        x, d = x0+.1+round(rng.uniform(0.,x1-x0-.2)/.19)*.19+rng.uniform(-.03,.03), rng.uniform(d0+.1,d1-.1)
        if lens.see(*hort(x,d),0.)[1] < 1.04 and abs(lens.see(*hort(x,d),0.)[0]) < 23.:
            for a in (0.,2.1,4.2):
                leaf(g,(x,d,.02),.13,.06,a+rng.random(),.1,'Alfals %d'%rng.randint(2,5))


def solcs(x0, x1, d0, d1, green=None, rng=None):
    """Furrows along the plot, bare or with a row of vegetables on every ridge."""
    tros(x0,x1,d0,d1,'Terra roja')
    n = round((x1-x0)/.36)
    g = horts.child(name='Terrace flowers • hortalisses')
    for i in range(n):
        x = x0+(x1-x0)*(i+.5)/n
        part.face([(x-.13,d0,.013),(x,d0,.09),(x,d1,.09),(x-.13,d1,.013)][::-1],'Solc')
        part.face([(x+.13,d0,.013),(x,d0,.09),(x,d1,.09),(x+.13,d1,.013)],'Terra d\'hort')
        if green and i%3 != 2:
            for j in range(round((d1-d0)/.42)):
                r = rng.uniform(.08,.13)
                g.lump(x,d0+(j+.5)*.42,.08+r*.7,r,r,r*.9,green[(i//3+j%2)%len(green)],rng,n=5,bands=2)


def magraner(f, rng):
    """A pomegranate bush with red fruit."""
    r = rng.uniform(.36,.48)
    f.tube((0.,0.,-.02),(.02,0.,.4),.035,'Tronc',.02,5)
    crown = f.child(name='Orchard canopies • magraners')
    first = len(crown.parts.faces)
    crown.spray(0.,0.,.62,r,r,r*.85,'Fulla %d'%rng.randint(3,4),rng,n=6)
    for i in range(7):
        a, z = 2.4*i+rng.random(), rng.uniform(-.55,.6)
        q = .93*sqrt(1-z*z)
        crown.lump(r*q*cos(a),r*q*sin(a),.62+r*.85*z,.052,.052,.055,'Magrana',n=5,bands=2)
    crown.finish_crown(first)


def tanca(x0, d0, x1, d1, h=.42, mat='Calç', cap='Teula'):
    """A garden wall with a coping."""
    f = horts.child((x0+x1)/2,(d0+d1)/2,0.,degrees(atan2(d1-d0,x1-x0)))
    l = hypot(x1-x0,d1-d0)
    f.box(0.,0.,h/2,l,.1,h,mat)
    if cap:
        f.box(0.,0.,h+.015,l+.05,.16,.035,cap)


def canyis(x0, d0, x1, d1, rng, h=.46):
    """A fence of dry palm ribs."""
    f = horts.child((x0+x1)/2,(d0+d1)/2,0.,degrees(atan2(d1-d0,x1-x0)))
    l = hypot(x1-x0,d1-d0)
    n = round(l/.085)
    for i in range(n):
        x, t = l*((i+.5)/n-.5), h*rng.uniform(.86,1.1)
        f.face([(x-.028,0.,0.),(x+.028,0.,0.),(x+.02+rng.uniform(-.02,.02),0.,t),(x-.02,0.,t)],'Canya' if i%3 else 'Palma seca')
        f.face([(x+.028,.004,0.),(x-.028,.004,0.),(x-.02,.004,t),(x+.02,.004,t)],'Canya' if i%3 else 'Palma seca')
    for z in (.3,.75):
        f.box(0.,-.012,h*z,l,.02,.03,'Fusta')


def aigua(x0, x1, d0, d1, z=.03):
    """Still water that mirrors the sky."""
    horts.child(name='Séquia • aigua').face([(x0,d0,z),(x1,d0,z),(x1,d1,z),(x0,d1,z)],'Fjord')


rengles = (-23.4,-18.6,-13.8,-9.2,-4.7,2.15,6.9,11.6,16.6,21.6)
prop = -21.                                            # from here to the town the rows stand twice as close


def palmerar(rng):
    """Rows of palms on the banks between the plots, as the Moorish gardeners set them out."""
    f = Frame('Palmerar • troncs',-1.5,-8.,0.,8.3)
    def planta(x, d):
        X, D = hort(x,d)
        u, top = lens.see(X,D,3.2)
        if abs(u) > 24.5 or any(a < x < b and p < d < q for a,b,p,q in buits) or riu(X,D)[1] < 4.7:
            return
        if any(D > q and a < X < b for a,b,q in clars):
            return
        g = f.child(x,d)
        if rng.random() < .05:
            encaputxada(g,rng.uniform(2.6,3.3),rng)
            return
        h = rng.uniform(2.8,4.) if D < -17. else rng.uniform(2.5,3.4) if D < -11. else rng.uniform(2.1,2.8)
        palmera(g,h,rng,2 if abs(u) < (15. if D < -19. else 12.) else 1)
    for row,x0 in enumerate(sorted(rengles+tuple(x+2.35 for x in rengles if x != -4.7))):
        d = -60.+rng.uniform(0.,1.4)
        while d < -2.4:
            d += rng.uniform(1.6,2.3)
            if x0 in rengles or d > prop:
                planta(x0+rng.uniform(-.25,.25),min(d,-2.4))
    for d0 in (-46.8,-29.2):
        for i in range(24):
            x = -23.+2.*i+rng.uniform(-.5,.5)
            if min(abs(x-r) for r in rengles) > .7 and not -4.4 < x < 1.8 and rng.random() < .65:
                planta(x,d0+rng.uniform(-.2,.2))


# No palm before the south portal, the clock tower or the gate: x from, x to, and nearer to the town than d.
clars = ((-3.6,.9,-15.4), (-8.4,-6.3,-12.6), (4.9,9.6,-13.4))
buits = ((-8.9,-1.2,-45.,-30.4), (2.6,8.6,-44.2,-31.), (-1.3,1.75,-70.,0.))


def camins(rng):
    """The lane to the south portal, the ditch beside it, the plots and their walls."""
    f = Frame('Road bed',-1.5,-8.,0.,8.3)
    f.face([(-14.2,-75.,-.03),(60.,-75.,-.03),(60.,-1.8,-.03),(-12.4,-1.8,-.03),(-14.2,-14.1,-.03)],'Terra d\'hort')
    f.face([(-60.,-75.,-.03),(-14.2,-75.,-.03),(-14.2,-14.1,-.03),(-60.,-7.5,-.03)],'Terra d\'hort')
    f.face([(-.8,-75.,.01),(.85,-75.,.01),(.85,-1.8,.01),(-.8,-1.8,.01)],'Terra d\'hort')
    for x in (-.42,.42):
        f.face([(x-.09,-75.,.016),(x+.09,-75.,.016),(x+.09,-1.8,.016),(x-.09,-1.8,.016)],'Camí')
    verge = horts.child(name='Terrace flowers • marges')
    for i in range(1500):
        x, d = rng.choice((-1.,1.02))+rng.uniform(-.17,.15), rng.uniform(-62.,-2.6)
        leaf(verge,(x,d,.0),rng.uniform(.12,.24),.06,rng.uniform(0.,2*pi),rng.uniform(.08,.2),
             rng.choice(('Alfals 3','Alfals 4','Olivera 3','Olivera 4','Fulla 5','Palmera 5')))
    for d in (-46.8,-29.2):
        f.face([(-21.5,d-.42,.008),(40.,d-.42,.008),(40.,d+.42,.008),(-21.5,d+.42,.008)],'Camí')
    # The ring street between the grove and the houses.
    f.face([(-13.4,-1.8,.002),(60.,-1.8,.002),(60.,-.5,.002),(-13.4,-.5,.002)],'Asfalt')
    for s in (-1.9,-.42):
        f.box(23.3,s,.02,73.4,.2,.07,'Llosa')
    for i in range(24):
        f.box(-12.6+1.5*i,-1.15,.008,.6,.05,.006,'Lli')
    # The ditch.
    x = 1.42
    for d0,d1 in ((-70.,-47.6),(-46.,-30.),(-28.4,-3.)):
        aigua(x-.17,x+.17,d0,d1,-.0)
        for s in (-1,1):
            f.box(x+s*.21,(d0+d1)/2,.02,.08,d1-d0,.1,'Llosa')
    for d in (-61.,-40.6,-37.4,-20.):
        f.box(x,d,.08,.62,.7,.05,'Llosa')
    m, h = -47.4, -28.6
    # Plots from the lane to the edges, front to back.
    alfals(-4.4,-1.35,-60.,m,rng)
    solcs(-9.,-5.,-60.,m,('Alfals 4','Olivera 3'),rng)
    for a,b,p,q in ((-13.6,-9.4,-60.,m),(2.4,6.7,-60.,m),(-13.5,-9.6,-28.,-3.),(7.2,11.3,-28.,-2.8),(-4.4,-1.5,-28.,-17.6),(-22.8,-19.,-45.,-30.)):
        tros(a,b,p,q,'Terra roja')
        nx, nd = round((b-a)/1.25), round((q-p)/1.3)
        for i in range(nx):
            for j in range(nd):
                x, d = a+(b-a)*(i+.5)/nx+rng.uniform(-.1,.1), p+(q-p)*(j+.5)/nd+rng.uniform(-.1,.1)
                if abs(lens.see(*hort(x,d),.5)[0]) < 23.5 and lens.see(*hort(x,d),1.)[1] < 1.03:
                    magraner(horts.child(x,d),rng)
    solcs(7.2,11.3,-60.,m)
    alfals(11.9,16.3,-60.,m,rng)
    alfals(-18.2,-14.1,-45.8,-30.2,rng)
    solcs(-13.4,-9.6,-45.8,-30.2,('Alfals 5','Olivera 4','Fulla 4'),rng)
    alfals(2.5,6.6,h,-2.6,rng)
    solcs(-9.,-5.,h,-2.6,('Fulla 4','Alfals 4'),rng)
    solcs(11.9,16.3,h,-2.6,('Olivera 3','Alfals 3'),rng)
    alfals(8.9,11.4,-45.8,-30.2,rng)
    riba(rng)
    solcs(12.,16.3,-45.8,-30.2)
    
    alfals(16.9,21.2,h,-2.6,rng)
    alfals(-4.4,-1.5,-17.,-2.8,rng)
    # Walls and fences. White ones around the garden and the farm, earth and palm ribs elsewhere.
    for a in ((-1.25,-45.2,-1.25,-39.2),(-1.25,-36.6,-1.25,-30.2),(-9.,-45.4,-1.25,-45.4),(-9.,-30.,-1.25,-30.),(2.6,-44.4,2.6,-41.4),(2.6,-36.4,2.6,-31.),
              (2.6,-31.,8.6,-31.),(2.6,-44.4,8.6,-44.4)):
        tanca(*a)
    for a in ((-1.3,-60.,-1.3,-48.),(-1.3,-28.2,-1.3,-18.),(1.9,-28.,1.9,-3.),(-9.2,-60.,-9.2,-48.)):
        tanca(*a,.3,'Tàpia','Carreu vell')
    canyis(1.9,-60.,1.9,-48.,rng)
    canyis(-1.3,-16.8,-1.3,-3.,rng)
    canyis(-13.7,-45.6,-13.7,-30.4,rng)
    canyis(11.6,-45.6,11.6,-30.4,rng)


def riba(rng):
    """The last plots before the river, a promenade along the edge of the valley and a small white house."""
    bank = [(x,d) for x,d in (vora(i,5.9) for i in range(len(eix))) if -34. < d < -9.4]
    f = Frame('Farm parcels',-1.5,-8.,0.,8.3)
    plan = Frame('Farm parcels • riba')
    def right(d):
        return hort(-14.2,(d+8.+.1444*14.2)/.9895)[0]
    for (a,b),(c,e) in zip(bank,bank[1:]):
        r0, r1 = right(b), right(e)
        kind = 'Userda' if b < -25. or -19.6 < b < -13.6 else 'Terra roja'
        if a+.8 < r0 and c+.8 < r1:
            plan.face([(max(a,-30.)+.5,b,-.006),(r0,b,-.006),(r1,e,-.006),(max(c,-30.)+.5,e,-.006)],kind)
    leaves = Frame('Terrace flowers • riba')
    done = []
    for i in range(2600):
        d = rng.uniform(-33.,-10.)
        a = min(bank,key=lambda p: abs(p[1]-d))[0]+.7
        x, r = rng.uniform(a,right(d)), right(d)
        if x > r-.2 or a > r-.6 or abs(lens.see(x,d,0.)[0]) > 23.:
            continue
        if d < -25. or -19.6 < d < -13.6:
            for t in (0.,2.1,4.2):
                leaf(leaves,(x,d,-.01),.13,.06,t+rng.random(),.1,'Alfals %d'%rng.randint(2,5))
        elif all(hypot(x-p,d-q) > 1.25 for p,q in done) and hypot(x+18.4,d+22.) > 2.6:
            done.append((x,d))
            magraner(Frame('Horts',x,d),rng)
    house = Frame('Horts',-18.4,-22.,0.,12.)
    house.box(0.,0.,.5,2.2,1.5,1.,'Calç')
    teulada_mini(house,2.45,1.75,1.,1.36)
    g = house.child(0.,-.75)
    panel(g,0.,-.01,.3,.3,.6,'Persiana blava')
    for x in (-.7,.7):
        obertura(g,x,.38,.24,.32,'Persiana blava',rng)
    copa(Frame('Horts',-16.2,-23.4),'Courtyard trees • jardí','Fulla',1.7,.85,rng,8)


def jardi(rng):
    """The Hort del Cura: the seven-armed Imperial Palm, a pond with the Lady of Elche, cactus beds and flowers."""
    f = horts
    lawn = Frame('Continuous park',-1.5,-8.,0.,8.3)
    lawn.face([(-8.8,-45.2,.014),(-1.35,-45.2,.014),(-1.35,-30.2,.014),(-8.8,-30.2,.014)],'Gespa')
    walk = [(-1.2,-37.9),(-2.6,-37.6),(-3.6,-36.4),(-4.2,-34.4),(-5.6,-32.8),(-7.2,-33.6),(-7.8,-36.2),(-7.2,-39.2),(-5.4,-40.6),(-3.6,-39.8),(-2.6,-37.6)]
    cinta(lawn,[(x,d,.024+.002*i) for i,(x,d) in enumerate(walk)],.62,.01,'Camí','Llosa',.012)
    # The pond and the bust on its rock.
    x, d = -3.7, -42.6
    edge = [(x+1.55*cos(2*pi*i/14)*(1.+.12*sin(3*i)),d+1.35*sin(2*pi*i/14)) for i in range(14)]
    f.child(name='Séquia • aigua').face([(*p,.05) for p in edge],'Fjord')
    for (a,b),(c,e) in zip(edge,edge[1:]+edge[:1]):
        f.lump((a+c)/2,(b+e)/2,.05,.22,.17,.1,rng.choice(('Roca','Llosa','Roca')),rng,n=6,bands=2)
    f.lump(x+.3,d+.5,.12,.42,.32,.24,'Roca',rng,n=7)
    g = f.child(x+.3,d+.45,.3)
    g.box(0.,0.,.06,.3,.22,.14,'Carreu clar')
    g.tube((0.,0.,.12),(0.,0.,.3),.15,'Carreu clar',.075,8)
    g.lump(0.,-.01,.4,.075,.08,.1,'Carreu clar',n=7)
    for s in (-1,1):
        g.tube((s*.05,0.,.4),(s*.125,0.,.4),.09,'Carreu clar',.075,9)       # the wheels over her ears
    g.prism([(-.1,.46),(.1,.46),(.03,.6),(-.03,.6)],-.05,.1,'Carreu clar')
    for i in range(16):
        a = rng.uniform(0.,2*pi)
        q = rng.uniform(.3,.95)
        f.child(name='Terrace flowers • nimfees').lump(x+1.3*q*cos(a),d-.2+.9*q*sin(a),.058,.1,.1,.012,rng.choice(('Fulla 4','Fulla 5','Rosa','Lli')),rng,n=6,bands=2)
    # The Imperial Palm grows seven arms from one trunk, like a candelabrum.
    g = f.child(-5.7,-36.6)
    g.tube((0.,0.,-.03),(0.,0.,.62),.15,'Tronc',.13,9)
    for i in range(7):
        a = 2*pi*i/7+.3
        ca, sa = cos(a), sin(a)
        g.line([(.05*ca,.05*sa,.5),(.3*ca,.3*sa,.62),(.44*ca,.44*sa,.86),(.5*ca,.5*sa,1.3)],.062,'Tronc',n=6)
        palmera(g.child(.5*ca,.5*sa,1.28),1.75+.25*(i%3),rng,2,dates=i%2 == 0)
    palmera(g.child(0.,0.,.55),3.3,rng,2,dates=True)
    for x,d,h in ((-8.2,-43.4,3.4),(-2.2,-31.4,3.1),(-8.1,-31.6,3.7),(-6.4,-44.2,3.2),(-3.,-33.,2.4)):
        palmera(f.child(x,d),h,rng,2)
    # Cactus beds, agaves, hedges and colour along the walls.
    for x0,d0,n in ((-7.9,-38.2,9),(-2.,-35.4,7),(-6.2,-42.4,7)):
        for i in range(n):
            x, d = x0+rng.uniform(-.5,.5), d0+rng.uniform(-.9,.9)
            how = rng.random()
            if how < .4:
                h = rng.uniform(.5,1.05)
                f.tube((x,d,0.),(x,d,h),.055,'Olivera 1',.045,7)
                f.line([(x,d,h*.45),(x+.13,d,h*.5),(x+.14,d,h*.8)],.035,'Olivera 1',n=6)
            elif how < .7:
                f.lump(x,d,.12,.15,.15,.15,'Olivera 2',n=9,bands=4)
            else:
                g = f.child(name='Terrace flowers • atzavares')
                for j in range(13):
                    leaf(g,(x,d,.03),.42,.09,2.4*j,.05+.022*j,'Olivera %d'%(3+j%3))
    g = f.child(name='Bougainvillea • murs')
    for i in range(26):
        x, d = (-1.45,rng.uniform(-44.8,-30.6)) if i%2 else (rng.uniform(-8.6,-1.6),rng.choice((-30.2,-45.1)))
        if -39.4 < d < -36.4:
            continue
        bloom = rng.random() < .6
        g.spray(x,d,rng.uniform(.2,.4),.36,.36,.26,('Buguenvíl·lea %d' if bloom else 'Fulla %d')%rng.randint(1,3),rng,n=5,
                shades=['Buguenvíl·lea %d'%j for j in range(4)] if bloom else None)
    h = f.child(name='Clipped hedges • jardí')
    for (x,d),(a,b) in zip(walk[:5],walk[1:6]):
        for t in (.25,.75):
            for s in (-1,1):
                n = hypot(a-x,b-d)
                h.lump(x+(a-x)*t+s*.5*(b-d)/n,d+(b-d)*t-s*.5*(a-x)/n,.1,.2,.2,.13,'Fulla %d'%rng.randint(3,5),rng,n=6,bands=2)
    # Beds of colour that follow the walk, and shrubs in the corners.
    bed = f.child(name='Terrace flowers • parterres')
    for (x,d),(a,b) in zip(walk,walk[1:]):
        n = hypot(a-x,b-d)
        tone = rng.choice(('Groc','Rosa','Roig','Lila','Lli','Taronja'))
        for i in range(round(n/.16)):
            t = i*.16/n
            for s in (-1,1):
                q = .5+rng.uniform(0.,.34)
                u, v = x+(a-x)*t+s*q*(b-d)/n, d+(b-d)*t-s*q*(a-x)/n
                if rng.random() < .62:
                    bed.lump(u,v,.07,.075,.075,.06,tone if rng.random() < .55 else 'Fulla %d'%rng.randint(3,5),rng,n=5,bands=2)
    for i in range(34):
        x, d = rng.uniform(-8.5,-1.7), rng.uniform(-44.8,-30.6)
        if min(hypot(x-a,d-b) for a,b in walk) > .95 and hypot(x+3.7,d+42.6) > 2. and hypot(x+5.7,d+36.6) > 1.1:
            r = rng.uniform(.2,.4)
            bed.spray(x,d,r*.7,r,r,r*.8,'%s %d'%(rng.choice(('Fulla','Olivera','Fulla')),rng.randint(2,4)),rng,n=5)
    # The gate on the lane.
    g = f.child(-1.25,-37.9,0.,-90.)
    for s in (-1,1):
        g.box(s*1.1,0.,.42,.26,.22,.84,'Calç')
        g.box(s*1.1,0.,.86,.34,.3,.06,'Teula')
    g.prism([(-1.2,.86),(1.2,.86),(1.2,.98),(.5,1.16),(-.5,1.16),(-1.2,.98)],-.09,.18,'Calç')
    copa(f.child(-2.4,-43.9),'Courtyard trees • jardí','Fulla',1.6,.8,rng,8)
    copa(f.child(-7.6,-40.9),'Courtyard trees • jardí','Olivera',1.3,.75,rng,8)


def mas(rng):
    """A white farmhouse in the grove, with a porch, a well, orange trees and a cart."""
    f = horts.child(5.6,-34.6,0.,-6.)
    yard = Frame('Compacted gravel',-1.5,-8.,0.,8.3)
    yard.face([(2.7,-44.3,.014),(8.5,-44.3,.014),(8.5,-31.1,.014),(2.7,-31.1,.014)],'Camí')
    f.box(0.,0.,.75,2.9,2.1,1.5,'Calç')
    f.box(0.,0.,1.53,3.05,2.25,.06,'Carreu clar')
    for s in (-1,1):
        f.box(s*1.45,0.,1.62,.1,2.15,.2,'Calç')
        f.box(0.,s*1.02,1.62,2.8,.1,.2,'Calç')
    f.box(0.,0.,1.57,2.8,2.,.03,'Terrat')
    f.box(-.75,.35,1.95,1.2,1.1,.8,'Calç')
    teulada_mini(f.child(-.75,.35),1.4,1.3,2.35,2.62)
    f.box(2.05,.2,.5,1.2,1.7,1.,'Calç vella')
    teulada_mini(f.child(2.05,.2),1.4,1.9,1.,1.32)
    g = f.child(0.,-1.05)
    g.box(0.,-.004,.36,.42,.03,.76,'Carreu clar')
    panel(g,0.,-.022,.35,.34,.68,'Porta verda')
    for x in (-.95,.95):
        obertura(g,x,.35,.26,.36,'Persiana verda',rng)
        obertura(g,x,.98,.26,.32,'Persiana verda',rng)
    obertura(g,0.,.98,.24,.4,'Persiana verda',rng)
    barana(g,0.,.96,.6,.2,rng)
    for x in (-1.3,-.45,.45,1.3):
        g.box(x,-.85,.36,.06,.06,.72,'Fusta')
    g.box(0.,-.85,.73,2.8,.06,.06,'Fusta')
    for i in range(18):
        g.box(-1.35+2.7*i/17,-.42,.765,.035,.95,.02,'Canya')
    v = f.child(name='Bougainvillea • mas')
    for i in range(11):
        v.spray(-1.45+.29*i,-1.75+rng.uniform(-.2,.3),.86,.26,.24,.16,'Buguenvíl·lea %d'%rng.randint(1,3),rng,n=5,
                shades=['Buguenvíl·lea %d'%j for j in range(4)])
    for i in range(4):
        v.spray(-1.5,-1.15+rng.uniform(-.1,.1),.2+.25*i,.17,.17,.17,'Buguenvíl·lea %d'%rng.randint(0,2),rng,n=5,
                shades=['Buguenvíl·lea %d'%j for j in range(4)])
    ombrela(f.child(-.7,-3.1),.42,'Lli')
    # The well with its wheel, a cart of palm fronds and orange trees.
    w = horts.child(3.7,-39.2)
    torn_mini(w,[(0.,.34),(.3,.32),(.31,.24)],'Calç',10)
    for s in (-1,1):
        w.box(s*.3,0.,.48,.05,.05,.5,'Fusta fosca')
    w.box(0.,0.,.74,.74,.07,.06,'Fusta fosca')
    w.tube((0.,0.,.45),(0.,0.,.7),.008,'Corda',n=3)
    c = horts.child(5.2,-41.6,0.,24.)
    c.box(0.,0.,.3,1.,.5,.05,'Fusta')
    for s in (-1,1):
        c.box(0.,s*.26,.38,1.,.03,.14,'Fusta')
        c.tube((0.,s*.29,.2),(0.,s*.33,.2),.2,'Fusta fosca',n=12)
        c.beam((.5,s*.17,.29),(1.15,s*.12,.24),.04,.04,'Fusta')
    b = c.child(name='Terrace flowers • feixos')
    for i in range(26):
        leaf(b,(-.5+rng.uniform(0.,.3),rng.uniform(-.2,.2),.36+.012*i),rng.uniform(.7,1.),.1,rng.uniform(-.2,.2),rng.uniform(-.05,.15),
             rng.choice(('Palmera 5','Palmera 6','Palma seca','Palmera 4')))
    for x,d in ((3.4,-32.),(8.,-41.6),(7.9,-38.6),(7.6,-43.4)):
        t = horts.child(x,d)
        copa(t,'Courtyard trees • tarongers','Fulla',1.15,.5,rng,6)
        o = t.child(name='Courtyard trees • tarongers')
        for i in range(14):
            a, z = 2.4*i, rng.uniform(-.3,.3)
            o.lump(.44*cos(a),.44*sin(a),.9+z,.045,.045,.045,'Taronges',n=5,bands=2)
    palmera(horts.child(8.1,-32.),3.6,rng,2)
    palmera(horts.child(3.2,-43.8),3.3,rng,2)


def teulada_mini(f, w, l, eave, ridge):
    teulada(f,w,l,eave,ridge,step=.13)


def feina(rng):
    """Work and leisure in the grove: a climber cutting dates, farmers, walkers, cyclists and a carriage."""
    f = horts
    # The climber leans back in his rope loop, high on a trunk beside the lane.
    t = f.child(-2.6,-26.4)
    palmera(t,3.5,rng,2,dates=True)
    g = t.child(-.02,-.12,2.3)
    g.tube((0.,-.05,0.),(0.,-.12,.2),.045,'Lli',.05,6)
    g.lump(0.,-.13,.26,.03,.03,.036,'Pell',n=6)
    g.tube((0.,-.13,.27),(0.,-.13,.31),.05,'Canya',.02,7)
    for s in (-1,1):
        g.tube((s*.03,-.05,0.),(s*.04,.06,-.14),.024,'Blau nit',n=4)
        g.tube((s*.045,-.1,.17),(s*.05,.05,.22),.016,'Pell',n=3)
    for i in range(10):
        a, b = 2*pi*i/10, 2*pi*(i+1)/10
        g.tube((.085*cos(a),.05+.16*sin(a)-.06,.02),(.085*cos(b),.05+.16*sin(b)-.06,.02),.01,'Corda',n=3)
    f.beam((-2.95,-26.9,0.),(-2.68,-26.5,1.5),.03,.03,'Fusta')
    f.beam((-2.75,-26.95,0.),(-2.5,-26.55,1.5),.03,.03,'Fusta')
    for i in range(9):
        z = .12+.15*i
        u = z/1.5
        f.beam((-2.95+.27*u,-26.9+.4*u,z),(-2.75+.25*u,-26.95+.4*u,z),.02,.02,'Fusta')
    # Walkers and cyclists on the lane.
    spots = [(-.5,-54.,2),(.4,-50.4,1),(-.3,-43.2,2),(.5,-34.8,3),(-.6,-31.,1),(.3,-25.4,2),(-.4,-21.,2),(.5,-15.4,2),(-.3,-11.4,3),(0.,-8.6,2)]
    colla('Horts • passejants',[(*hort(x,d),.01,n) for x,d,n in spots],rng)
    for x,d,a in ((-.55,-47.6,98.),(.45,-39.4,-84.),(.7,-40.,-82.),(-.5,-18.4,96.)):
        bicicleta(f.child(x,d,.01,a),rng)
    colla('Horts • pagesos',[(*hort(x,d),.03,n) for x,d,n in ((-6.6,-52.4,1),(-7.4,-24.,1),(4.6,-20.4,2),(9.4,-37.,1),(-15.8,-36.,1),(5.,-38.8,2),(-4.4,-38.4,2),(-6.8,-34.2,2),(-2.9,-40.4,2),(14.,-22.,1))],rng)
    # An open carriage on its way into town.
    c = f.child(.1,-28.2,.01,97.)
    c.box(-.1,0.,.27,.62,.36,.08,'Roig')
    for x in (-.32,.14):
        c.box(x,0.,.38,.14,.36,.18,'Fusta fosca')
        for s in (-1,1):
            c.tube((x+.02,s*.2,.15),(x+.02,s*.235,.15),.15 if x < 0 else .12,'Fusta fosca',n=12)
    persona(c.child(.22,0.,.36,-90.),rng,.24,'Blau nit')
    persona(c.child(-.28,.08,.36,-90.),rng,.24,'Lli')
    persona(c.child(-.28,-.08,.36,-90.),rng,.24,'Rosa')
    e = c.child(.86,0.)
    e.lump(0.,0.,.34,.24,.09,.105,'Fusta',n=8)
    for x in (-.15,.15):
        for s in (-1,1):
            e.tube((x,s*.05,0.),(x,s*.05,.3),.02,'Fusta fosca',.03,4)
    e.tube((.18,0.,.38),(.32,0.,.6),.055,'Fusta',.04,6)
    e.lump(.38,0.,.6,.09,.035,.045,'Fusta',n=6)
    for s in (-1,1):
        c.beam((.2,s*.11,.24),(1.,s*.11,.3),.02,.02,'Fusta fosca')


def palma_blanca(f, tall, lean, braided):
    """Cut leaves carried upright, some plaited into pairs of pointed loops."""
    straw, gold = 'Palma blanca', 'Palma trenada'
    f.tube((0.,0.,.085),(lean,0.,tall),.014,gold,.006,4)
    for s in (-1,1):
        for i in range(4):
            w = .066 if braided else .091
            a, b = .25+i*.115, .25+i*.115+(.21 if braided else .32)
            x, z = (a+b)/2, (a+b)*tall/2
            start, end = (lean*a,0.,a*tall), (lean*b+s*(.005 if braided else w),.017,b*tall)
            corner = (lean*x+s*w*(1.-i*.12),-.026,z)
            if braided:
                f.tube(start,corner,.016,straw,n=4)
                f.tube(corner,end,.013,gold,n=4)
            else:
                f.face([start,corner,end,(lean*x+s*.027,.014,z)],straw)
    f.tube((lean*.73,0.,.73*tall),(lean,0.,tall),.029,straw,.004,5)
    f.lump(lean*.32,-.012,.32*tall,.033,.024,.028,'Roig',n=6,bands=2)


def rams(rng):
    """A few families walking in from the orchards on Palm Sunday."""
    for d in (-23.7,-22.45,-17.15,-16.1,-13.5,-12.45,-9.6,-7.2,-6.2,-5.2,-4.2):
        for i,x in enumerate((-.54,-.12,.38)):
            if i == 1 and d in (-22.45,-13.5,-7.2):
                continue
            g = horts.child(x+rng.uniform(-.052,.052),d+rng.uniform(-.14,.14),.016,rng.uniform(-20.,20.))
            child = i == 1 and rng.random() < .55
            persona(g,rng,.24 if child else .336,rng.choice(('Lli','Roig','Blau nit','Rosa','Lli','Blau')))
            s = rng.choice((-1,1))
            palm = g.child(.04*s,.006,-.033 if child else 0.)
            palma_blanca(palm,rng.uniform(.46,.66) if child else rng.uniform(.61,.91),s*rng.uniform(.04,.25),not child and rng.random() < .48)

    # Tied palm sprays, alternating with the low path lights so the procession
    # reads between the deep shadows of the date trees.
    for d in (-23.,-18.,-12.,-6.):
        for s in (-1,1):
            g = horts.child(.895*s,d)
            g.tube((0.,0.,0.),(0.,0.,.95),.044,'Fusta fosca',.025,6)
            g.tube((0.,0.,.88),(0.,0.,1.09),.058,'Fanal',.079,6)
            for i in (-1,0,1):
                palma_blanca(g.child(.04*i,0.,.38),1.3-.21*abs(i),i*.45,i == 0)
            g.lump(0.,-.04,.77,.134,.078,.078,'Roig',n=6,bands=3)
            g.light('Rams',(-s*.12,0.,1.03),4.7,.14,'ffcc82')


# --- Streets and squares --------------------------------------------------------------------------

def carrers(rng):
    """Paving, the squares before the portal and the town hall, and what stands on them."""
    f = Frame('Road bed')
    side = [vora(i,5.) for i in range(len(eix)) if -24. < eix[i][1] < 17.]
    # The paving ends at the river bank, also where the river bends in under the town.
    f.face([(-13.6,-12.,-.028),(60.,-1.4,-.028),(-13.6,-1.4,-.028)],'Llambordes')
    edge = [(-13.6,-1.4)]+[(max(a,-13.6),b) for a,b in side if -1.4 < b < 15.6]
    for (a,b),(c,e) in zip(edge,edge[1:]+[(edge[-1][0],15.6)]):
        f.face([(a,b,-.028),(60.,b,-.028),(60.,e,-.028),(c,e,-.028)],'Llambordes')
    bank = Frame('Bank')
    bank.face([(-19.4,-24.6,-.05),(-12.,-24.6,-.05),(-12.,-9.,-.05),(-19.4,-9.,-.05)],'Terra d\'hort')
    # One sheet of dry ground under the whole town, so that no gap between the streets looks into the void.
    under = Frame('Plain')
    dry = bd._matter('b3a07a',ciutat.haze,ciutat.sky,shade=.82,grain=1.1)
    xs, ds = [-38.+1.9*i for i in range(41)], [11.6+1.9*j for j in range(34)]
    z = [[ciutat.ground(x,d)-(.2 if vall(x,d) else .07) for d in ds] for x in xs]
    for i in range(40):
        for j in range(33):
            under.face([(xs[a],ds[b],z[a][b]) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))],dry)
    for (a,b),(c,e) in zip(side,side[1:]):
        if b < 15.6:
            if a < -13.6:
                bank.face([(a,b,-.028),(-13.6,b,-.028),(-13.6,e,-.028),(min(c,-13.6),e,-.028)],'Llambordes' if b > -9. else 'Terra d\'hort')
            if b > -10.:
                bank.face([(a+.1,b,-.016),(a+1.1,b,-.016),(c+1.1,e,-.016),(c+.1,e,-.016)],'Llosa')
                bank.face([(a+1.3,b,-.018),(a+2.3,b,-.018),(c+2.3,e,-.018),(c+1.3,e,-.018)],'Gespa')
    walk = Frame('Passeig del riu')
    for i,(a,b) in enumerate(side):
        if not -10. < b < 13. or any(abs(b-q) < 1.3 for q in ponts):
            continue
        walk.box(a+.06,b,.12,.05,.05,.26,'Ferro')
        if i%2 == 0:
            copa(walk.child(a+1.8,b,-.02),'Courtyard trees • passeig','Fulla',rng.uniform(1.25,1.6),.58,rng,6)
        if i%5 == 1:
            fanal(walk.child(a+.9,b),.95,i%10 == 1)
        if i%4 == 1:
            walk.box(a+1.05,b,.1,.12,.42,.03,'Fusta')
            colla('Passeig del riu • gent',[(a+.6,b+.3,0.,rng.randint(1,3))],rng)
    for (a,b),(c,e) in zip(side,side[1:]):
        if -10. < b < 13. and not any(abs(b-q) < 1.3 for q in ponts):
            walk.line([(a+.06,b,.24),(c+.06,e,.24)],.014,'Ferro',n=4)
    f.face([(x,d,-.012) for x,d in ((-6.6,-8.6),(-2.6,-9.7),(-.4,-9.6),(-.9,-4.5),(-6.4,-1.3))],'Llosa')
    f.face([(x,d,-.018) for x,d in ((-12.8,-8.),(-6.6,-8.6),(-6.4,-1.3),(-12.8,-3.))],'Llosa')
    g = Frame('Plaça')
    for i in range(7):
        a = i/6
        g.box(-2.2-3.6*a,-7.4+4.2*a,-.004,.07,3.,.012,'Terrat gris')
    for x,d,cloth in ((-5.5,-7.9,'Lli'),(-4.7,-7.3,'Groc'),(-5.8,-6.7,'Lli'),(-.6,-5.2,'Lli'),(-.5,-6.1,'Groc'),(.1,-6.8,'Lli')):
        ombrela(g.child(x,d),.4,cloth)
    # Orange trees along the chapels.
    for x,d in ((-6.1,-1.),(-5.2,-1.5),(-4.3,-2.05),(-3.45,-2.55)):
        t = g.child(x,d)
        t.tube((0.,0.,0.),(0.,0.,.07),.2,'Carreu clar',.2,8)
        copa(t,'Courtyard trees • tarongers','Fulla',.98,.36,rng,5)
        o = t.child(name='Courtyard trees • tarongers')
        for i in range(12):
            a, z = 2.4*i, rng.uniform(-.2,.22)
            o.lump(.32*cos(a),.32*sin(a),.78+z,.04,.04,.04,'Taronges',n=5,bands=2)
    # A round fountain with a ring of flowers.
    w = g.child(-4.05,-5.5)
    torn_mini(w,[(0.,.66),(.17,.66),(.18,.56)],'Pedra blanca',18)
    w.child(name='Séquia • aigua').face([(.56*cos(2*pi*i/18),.56*sin(2*pi*i/18),.185) for i in range(18)],'Fjord')
    torn_mini(w,[(.1,.09),(.42,.06),(.43,.26),(.48,.28),(.5,.05),(.72,.035)],'Pedra blanca',10)
    for i in range(8):
        a = 2*pi*i/8
        w.line([(.03*cos(a),.03*sin(a),.72),(.12*cos(a),.12*sin(a),.82),(.24*cos(a),.24*sin(a),.68),(.32*cos(a),.32*sin(a),.2)],.011,'Lli',n=3)
    b = w.child(name='Terrace flowers • plaça')
    for i in range(34):
        a = 2*pi*i/34
        b.lump(.8*cos(a),.8*sin(a),.05,.085,.085,.07,('Fulla 4','Roig','Fulla 3','Groc')[i%4],rng,n=5,bands=2)
    for x,d,a in ((-3.,-6.6,20.),(-5.1,-6.2,-60.),(-3.1,-4.4,-30.),(-2.2,-7.2,10.)):
        q = g.child(x,d,0.,a)
        q.box(0.,0.,.1,.46,.13,.03,'Fusta')
        q.box(0.,.06,.18,.46,.02,.1,'Fusta')
    for x,d in ((-6.3,-4.4),(1.2,-7.6),(2.6,-8.1)):
        palmera(g.child(x,d),2.3,rng,1)
    for x,d in ((-2.6,-3.4),(-5.3,-2.9),(-.6,-8.3),(-3.4,-8.6)):
        fanal(g.child(x,d),.95)
    colla('Plaça • gent',[(-1.5,-4.4,0.,3),(-2.2,-6.,0.,2),(-3.2,-7.4,0.,3),(-2.9,-5.5,0.,2),(-1.7,-3.6,0.,2),(-2.6,-4.,0.,1),(-4.,-3.6,0.,2),(-1.9,-7.4,0.,3),(-5.,-4.6,0.,2),(-1.2,-6.9,0.,1),(-1.2,-8.,0.,2),(-2.9,-8.2,0.,2),(-5.,-8.2,0.,2),
                         (-8.4,-7.2,0.,3),(-9.8,-7.6,0.,2),(-10.8,-6.9,0.,2)],rng)
    r = Frame('Ronda',-1.5,-8.,0.,8.3)
    for i in range(15):
        x = -12.+2.6*i+rng.uniform(-.8,.8)
        if abs(x) > 1.8:
            s = 1 if i%2 else -1
            cotxe(r.child(x,-1.15+s*.32,.005,0. if s < 0 else 180.),.82,rng.choice(('Lli','Roig','Zinc','Blau','Blau nit','Groc')),i%5 == 3)
    for i in range(9):
        x = -12.4+4.1*i
        if abs(x) > 1.5:
            fanal(r.child(x,-2.05),1.05,abs(x) < 13.)


def llums():
    """Floodlights on the monuments. The town makes do with its lamps."""
    f = Frame('Llums',*cor,0.,nord)
    for x,w in ((-5.2,26.),(-3.2,26.)):
        f.light('Nau',(x,-5.4,.15),1.45*w,.35,'ffd09a',(x*.92,-3.,2.))
    f.light('Portada',(-1.1,-6.,.1),46.,.35,'ffd6a4',(0.,-3.2,1.9))
    f.light('Portada',(1.1,-5.7,.1),36.,.3,'ffd6a4',(0.,-3.2,2.6))
    f.light('Cúpula',(-3.4,-1.5,3.95),42.,.3,'ffe0bc',(-.6,-.6,5.2))
    f.light('Cúpula',(1.2,-2.9,3.95),38.,.3,'ffe0bc',(.3,-.6,5.3))
    f.light('Campanar',(-4.2,1.2,3.9),34.,.25,'ffd09a',(-5.1,2.1,6.))
    f.light('Campanar',(-2.7,2.9,3.9),24.,.25,'ffd09a',(-4.4,2.9,6.2))
    f.light('Campanes',(-5.17,2.86,5.9),5.,.15,'ffbe78',(-5.17,2.2,6.4))
    f.light('Sagristia',(3.8,-6.9,.1),44.,.3,'ffd09a',(3.8,-4.6,1.4))
    f.light('Capella',(6.,-1.5,2.7),14.,.2,'ffe0bc',(5.6,.2,3.3))
    f.light('Absis',(4.3,-1.,2.1),10.,.2,'ffd09a',(2.6,-.4,2.8))
    x, d = lloc(46.5,-4.)
    g = Frame('Llums',x,d,0.,nord)
    g.light('Calahorra',(-1.6,-3.7,.1),30.,.3,'ffc078',(-.3,-2.,1.7))
    g.light('Calahorra',(.7,-3.9,.1),30.,.3,'ffc078',(.3,-2.,1.9))
    g.light('Senyorial',(2.6,-3.4,.1),18.,.3,'ffd3a0',(2.2,-1.4,1.))
    t = Frame('Llums',-9.5,-4.9,0.,-20.)
    t.light('Consell',(-.6,-2.4,.1),30.,.3,'ffcb92',(-.45,-.5,1.8))
    t.light('Consell',(-2.4,-2.2,.1),18.,.3,'ffcb92',(-2.2,-.4,1.2))
    t.light('Vetla',(2.3,-2.3,.1),34.,.25,'ffcb92',(2.36,-.4,2.8))
    t.light('Calendura',(2.1,-.7,3.75),2.6,.08,'ffd9a8',(2.3,-.2,4.1))
    m = Frame('Llums',16.4,-3.4,0.,-18.)
    m.light('Mercè',(-1.6,-2.6,.1),20.,.3,'ffcb92',(-1.4,-1.,1.4))
    m.light('Mercè',(1.4,-2.6,.1),16.,.3,'ffcb92',(1.2,-1.,1.4))
    x, d = lloc(-91.,100.)
    a = Frame('Llums',x,d,pla(x,d),nord)
    for p,w,q in (((-3.4,-6.4,2.),60.,(-1.6,-4.4,3.2)),((.2,-6.4,2.),52.,(-1.,-4.,3.8)),((2.2,-6.2,1.7),40.,(1.6,-3.9,1.7)),((5.4,-6.2,1.8),34.,(3.4,-4.,2.)),
                  ((6.6,-1.6,1.8),34.,(4.6,-.6,1.8)),((-3.6,-2.6,3.),26.,(-2.4,-3.4,3.8))):
        a.light('Altamira',p,w,.35,'ffbf80',q)
    for at,s in ((5.5,-3.2),(5.5,3.2),(19.6,-3.),(19.6,3.)):
        i = creua(at)-3
        x, d = vora(i,s)
        Frame('Llums',x,d).light('Pont',(0.,0.,pla(x,d)-1.),16.,.25,'ffcf9a',(eix[i+3][0]-x+.5*s,eix[i+3][1]-d-.6,pla(x,d)-.4))
    h = horts
    for x,d,w in ((-1.6,-37.9,14.),(5.2,-37.,18.),(-5.4,-38.4,18.),(-3.4,-42.,10.),(-7.4,-33.,12.),(7.4,-41.,10.),(-18.,-24.,12.)):
        h.light('Hort',(x,d,1.),w,.12,'ffbf78')
    for i,d in enumerate((-55.,-49.,-43.4,-34.6,-30.6,-25.,-19.6,-14.4,-10.)):
        s = 1. if i%2 else -1.02
        torn_mini(h.child(s,d),[(0.,.03),(.62,.018)],'Ferro',5)
        h.lump(s,d,.68,.045,.045,.06,'Fanal',n=6)
        h.light('Camí',(s*.92,d,.66),10.,.08,'ffbf78')


def carrerons(rng):
    """Lanterns in the lanes, wherever the camera can look down between the houses."""
    f = Frame('Carrerons • fanals')
    lit = []
    for _ in range(6000):
        if len(lit) == 14:
            break
        x, d = rng.uniform(-20.5,20.5), rng.uniform(-6.,15.)
        if quota(x,d) > -5. or not vist(x,d,.9,.1) or abs(lens.see(x,d,1.)[0]) > 20.5 or any(hypot(x-a,d-b) < 3.6 for a,b in lit):
            continue
        wall = next((u for u in (.15*i*s for i in range(1,9) for s in (-1,1)) if quota(x+u,d) > 1.1),None)
        if wall is None or riu(x,d)[1] < 6.5:
            continue
        lit.append((x,d))
        s = 1. if wall > 0. else -1.
        f.line([(x+wall,d,1.05),(x+wall-s*.18,d,1.12)],.014,'Ferro',n=4)
        f.tube((x+wall-s*.2,d,.96),(x+wall-s*.2,d,1.08),.034,'Fanal',.05,6)
        f.tube((x+wall-s*.2,d,1.08),(x+wall-s*.2,d,1.13),.07,'Ferro',.012,6)
        f.light('Carreró',(x+wall-s*.3,d-.08,.98),12.,.09,'ffbf78')


# -------------------------------------------------------------------------------------------------

haze(['Calç','Calç vella','Crema','Ocre','Rosat','Terra cuita','Blauet','Sorra','Teula','Teula clara','Terrat','Terrat clar','Terrat gris','Terrat vell',
      'Llambordes','Asfalt','Carreu clar','Maçoneria','Tàpia','Carreu vell','Pedra de pont','Formigó','Lli','Ferro','Ombra','Roig','Tronc','Tronc clar',
      *finestres,*murals],7.,72.,.36)
haze(['Palmera %d'%i for i in range(7)],9.,76.,.36)
city_paving(material('Llosa'),.62,.42,radians(nord))

bd.mountains('Serra de Crevillent',[(-33,2.6),(-29,3.5),(-25,3.9),(-21.4,4.6),(-18.6,4.4),(-16.,5.),(-13.4,4.5),(-11.2,4.1),(-9.2,3.6),(-7.6,2.9),(-6.,2.2),(-4.6,1.4),(-3.2,.7),(-1.8,0.)],
             176.,skyline+.012,haze=.38,rugged=.72,rock=('b98a66','8f6a62'),cover=('9a8f5f','ab9a68'),canopy=0.,treeline=.12,sky=.08,seed=3,detail=.75)
bd.mountains('Serres llunyanes',[(-12,1.),(-7.4,1.4),(-4.,1.55),(-1.4,1.3),(1.,1.45),(3.6,2.),(6.2,2.7),(8.4,3.4),(10.,4.2),(11.2,3.7),(12.4,3.8),(13.6,4.3),(14.9,3.3),(18.,2.9),(21.6,3.6),(25,2.8),(31,2.)],
             210.,skyline+.012,haze=.6,rugged=.74,rock=('a98a86','8d7684'),cover=('93906f','a19a76'),treeline=.1,sky=.14,seed=8,detail=.75)
bd.mountains('Tabaià',[(.4,0.),(2.4,.8),(4.6,1.5),(6.4,2.),(8.,2.4),(10.2,2.1),(12.6,2.7),(15.2,2.2),(17.8,1.7),(20.4,2.1),(24.,1.7),(31,1.1)],
             150.,skyline+.012,haze=.33,rugged=.72,rock=('b98d66','957060'),cover=('9c8f58','ac9a66'),treeline=.12,sky=.07,seed=5,detail=.75)

group('09  •  Palmerar')
camins(Random(371))
jardi(Random(378))
mas(Random(385))
feina(Random(392))
rams(Random(396))
palmerar(Random(399))
group('10  •  Santa María')
for loop,h in (([lloc(*p) for p in ((-31.5,-16.),(8.5,-17.),(17.,9.),(-31.5,16.))],3.7),([lloc(*p) for p in ((8.,-24.),(32.,-24.),(32.,-8.),(8.,-8.))],2.6),
               ([lloc(*p) for p in ((24.,-8.),(37.,-8.),(37.,8.),(24.,8.))],2.5),([lloc(*p) for p in ((41.,-15.),(64.,-13.),(64.,6.),(41.,8.))],2.2),
               ([(-13.,-4.),(-6.4,-6.4),(-5.8,-4.2),(-12.4,-1.6)],2.4)):
    segna(loop,h)
basilica()
calahorra()
ajuntament()
merce()
coloms(Random(406))
group('11  •  Vila Murada')
carrers(Random(413))
vila(Random(422))
carrerons(Random(5))
group('12  •  Vinalopó')
vinalopo(Random(427))
pont('Pont de Santa Teresa',5.5,2,8.6,'Pedra de pont',shrine=True)
pont('Pont d\'Altamira',19.6,4,9.,'Pedra de pont',spring=-5.6,rise=4.4,pier=2.2)
for d in (-5.,12.5,31.):
    passarela(d)
bimillenari()
altamira()
parc(Random(434))
llums()

group('13  •  Ciutat')
ciutat.reserve(*lloc(-91.,100.),10.4,10.8,radians(nord))


def palmerals(rng):
    """Remnants of the grove that the town has grown around, all the way to the fields."""
    f, back = Frame('Palmerals • troncs'), Frame('Valley • troncs')
    def far_palm(u, v, h, near=0):
        away = v > 73.
        palmera((back if away else f).child(u,v,ciutat.ground(u,v)),h,rng,near,'palmerals',tag='Valley • ' if away else 'Crown clusters • ')
    sites = []
    for i in range(900):
        d = rng.uniform(17.,80.)
        x, q = rng.uniform(-1.,1.)*(lens.reach(d)+1.), mida(d)
        r = q*rng.uniform(1.2,3.)
        if len(sites) == 54 or not lliure(x,d) or abs(riu(x,d)[1])-r < 5.4*q or any(hypot(x-a,d-b) < r+c+2.6*q for a,b,c in sites):
            continue
        sites.append((x,d,r))
        ciutat.reserve(x,d,1.7*r,1.7*r,.3)
        for j in range(max(3,round(1.9*(r/q)**2))):
            a, e = 2.39996*j, r*.86*sqrt((j+.4)/max(3,round(1.9*(r/q)**2)))
            u, v = x+e*cos(a), d+e*sin(a)
            far_palm(u,v,rng.uniform(1.9,3.)*q)
    # Palms on both banks of the river.
    for i in range(6,len(eix)-14,2):
        for s in (-1,1):
            u, v = vora(i,s*rng.uniform(3.1,4.4))
            if rng.random() < .62 and all(abs(v-a) > 2.2 for a in ponts):
                far_palm(u,v,rng.uniform(1.9,3.)*mida(v),1 if v < 14. else 0)


def lliure(x, d):
    return abs(riu(x,d)[1]) > 5.5*mida(d) and not al_parc(x,d)


# Apartment blocks that look over the palms: x, d, height, width, depth, tone.
for x,d,h,w,l,tone in ((3.7,35.4,2.5,1.5,1.2,'f1e4cc'), (5.9,40.5,2.9,1.2,1.2,'e8c49a'), (9.6,37.,3.,1.8,1.2,'f4ecdc'), (13.4,43.,2.6,2.4,1.1,'e2a680'),
                       (18.6,35.,3.3,1.3,1.3,'f1e4cc'), (21.6,42.,2.9,2.2,1.1,'ecd3a4'), (15.8,52.,2.5,1.2,1.2,'f4ecdc'), (-8.6,47.,2.6,2.2,1.1,'f1e4cc'),
                       (-12.,43.,2.9,1.2,1.2,'e4b88a'), (-17.4,38.5,3.1,1.4,1.3,'f4ecdc'), (-23.,45.,3.,2.4,1.1,'ecd3a4'), (-20.6,56.,2.6,1.3,1.3,'e2a680'),
                       (-12.6,60.,2.3,2.,1.,'f4ecdc')):
    if lliure(x,d):
        ciutat.put(bd.skyscraper(h,w,l,style='slab',tone=tone,pitch=.27,storey=.31,lit=.3),x,d,-.5+.24*sin(x),clear=.3)


def barri(x, d):
    pick = Random(int(x*7.1)*131+int(d*5.3)).random()
    if d > 74.:
        return 'field' if pick < .55 else 'park' if pick < .75 else 'villas' if pick < .9 else 'quarter'
    if riu(x,d)[1] < 0:
        return 'estate' if pick < .42 else 'square' if pick < .5 else 'quarter'
    return 'old' if d < 22. else 'estate' if pick < .4 else 'square' if pick < .48 else 'quarter'


palmerals(Random(441))
ciutat.fill(kinds=barri,where=lliure,rise=.17,roof=('flat','flat','flat','hip'),old=('flat','flat','hip'),floors=(2,3,3,4),slabs=(5,6,7,8),
            walls=('f4ecdc','eadfc9','ecd3a4','e4b88a','f1e4cc','d99f78','e9d2ae','efe6d8'),roofs=('cf9478','c98466','d9ab90','b9775a'),
            trees=('6b8548','7d9553','5c7742','8fa35f'),crops=('b59f62','a08f55','c7ad72','8f9a55'),lawn='8f9155',paving='c3ad92',
            lit=.32,lamps=4,glow=.6,leafy=.7,cypress=.08,pines=.2,apron=.5)
ciutat.stats()
finish()

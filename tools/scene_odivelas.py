"""Odivelas. The royal monastery of São Dinis among the roofs of the old town, looking north-west (bearing 310 degrees).

The church lies south of its cloisters and its chancel points east. Only a view from the south-east shows the Gothic polygon
between its two chapels, the porch towards Largo D. Dinis and both cloisters: Claustro Novo behind the church, Claustro da Moura
north of it. The hills behind run from Famões on the left over the Serra da Amoreira to Montemor and the plain of Loures on the right.

Liberties: the horizon is drawn together from some 120 degrees, the ground falls towards the viewer so that the roofs leave the square
in sight, and the kitchen garden with its noria lies east of the cloisters instead of north and west. The Gothic Memorial (358 degrees,
right of the monastery) and the altar of Senhor Roubado stand on one green east of the square, 200 m and a kilometre away in reality. The metro really ends
east of the old town, behind the viewer's right shoulder. The town houses and the aqueduct are types, not portraits.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from city_kit import city_bond, city_pantiles, city_paving, city_parts
from civic import lathe, rings, strollers
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, material, mesh, moments, surface

rumo = 310.                                       # bearing of the view
pitch, target = 23., 4.
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens, horizonte = bd.Lens(), .418
giro = radians(rumo-360.)                         # the plan lies turned like this in the view
leste = xyz(1.,0.,0.)-xyz(0.,0.,0.)
mundo = giro+atan2(leste.y,leste.x)               # the same for shaders, which use world axes


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade,bump in (
        ('Cal','f8f3e8','e2d8c8',.012), ('Cal velha','ece2d0','cdbda4',.016), ('Lioz','eadcc3','c8b492',.014), ('Lioz claro','f3ead9','d8c9ac',.012),
        ('Calcário','e6d8bd','b7a27c',.02), ('Calcário escuro','cdb994','96805a',.02), ('Laje','cbbda4','a3927a',.014),
        ('Calçada velha','958d87','726a67',.02), ('Calçada branca','e9e0d0','cbbfab',.014), ('Reboco rosa','edb9a6','d1917d',.012), ('Reboco amarelo','f1d38f','d3ab61',.012),
        ('Reboco azul','b9d0de','8fafc4',.012), ('Reboco verde','c6d8bd','9db892',.012), ('Reboco ocre','dfa85c','bb7f3c',.012),
        ('Reboco salmão','eba884','cc8260',.012), ('Reboco creme','f3e4c4','d8c199',.012),
        ('Faixa azul','4f7fb0','39618d',.01), ('Faixa ocre','d99a3c','b47727',.01), ('Faixa cinza','a7a39b','85817a',.01), ('Faixa verde','6f9a80','527a63',.01),
        ('Relva','87a34e','5f7f3b',.03), ('Relva seca','a5a860','7d8748',.03), ('Terra','8a6a4c','664a34',.03), ('Saibro','dcc49b','bd9f72',.014), ('Madeira','8a5f3e','5f3e27',.012),
        ('Madeira verde','4d7360','375545',.01), ('Madeira azul','4b7296','345472',.01), ('Madeira vermelha','9c4334','732d22',.01),
        ('Betão','d3cec3','aca598',.012), ('Casca','84715a','57483a',.03), ('Casca clara','b7ab95','857762',.03)):
    surface(name,tone,.84,texture=(shade,(2.6,2.8,3.2),bump))
city_bond(material('Calcário'),course=.2)
city_bond(material('Calcário escuro'),course=.2)
city_paving(material('Laje'),.5,.36,mundo)
city_paving(material('Calçada velha'),.2,.16,mundo)
city_paving(material('Calçada branca'),.16,.16,mundo+.8)
city_pantiles('Telha','d67c4f','9f5233',rib=.13,course=.08)
city_pantiles('Telha velha','bf7050','8a4832',rib=.13,course=.08)
city_pantiles('Telha clara','dc9468','a9653f',rib=.13,course=.08)
city_pantiles('Telha antiga','b98263','7f5a45',rib=.13,course=.08)
city_pantiles('Telha dourada','d9a05f','a86f3e',rib=.13,course=.08)
surface('Cumeeira','e09b70',.8,texture=('b0683f',(3.,3.,3.),.01))
for name,tone in (('Branco','fbf8f0'), ('Ferro','2f3438'), ('Ferro verde','2f5a4a'), ('Bronze','7c6a4d'), ('Zinco','aeb3b4'), ('Azul','2f69a8'), ('Vermelho','c8432f'),
                  ('Amarelo','f0bf3a'), ('Verde','3f7f55'), ('Rosa','e08b98'), ('Celeste','8fc0da'), ('Laranja','ee8a2c'), ('Sombra','4a4038'), ('Barro','b9633f')):
    surface(name,tone,.6)
surface('Painel','e6eef6',.3,texture=('2c5fa8',(4.2,4.2,4.2),.004))
surface('Água','5d8f8e',.08,.1,('3c6b6d',(3.,3.,3.),.004))
surface('Candeeiro','ffd693',.32,glow=6.)
horas = 'dawn','day','evening','dusk','night'


def desenho(name, tone, shade, ink, rough, pattern):
    """A surface with a drawing in a second tone. pattern(calc, position, normal) gives the ink from 0 to 1."""
    nt = surface(name,tone,rough,texture=(shade,(5.,5.,5.),.006)).node_tree
    add, link, shader = nt.nodes.new, nt.links.new, nt.nodes['Principled BSDF']

    def calc(op, a, b=0., clamp=False):
        n = add('ShaderNodeMath')
        n.operation, n.use_clamp = op, clamp
        for socket,v in zip(n.inputs,(a,b)):
            if isinstance(v,(int,float)):
                socket.default_value = v
            else:
                link(v,socket)
        return n.outputs[0]

    place, mix = add('ShaderNodeNewGeometry'), add('ShaderNodeMixRGB')
    parts = []
    for label in ('Position','True Normal'):
        split = add('ShaderNodeSeparateXYZ')
        link(place.outputs[label],split.inputs[0])
        parts.append(split.outputs)
    link(pattern(calc,*parts),mix.inputs[0])
    link(shader.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = color(ink)
    link(mix.outputs[0],shader.inputs['Base Color'])


def ondas(calc, p, n, band=1.05, wave=2.3, swing=.24, share=.34):
    """Wavy bands of basalt."""
    x, y = p[0], p[1]
    u = calc('ADD',calc('MULTIPLY',x,cos(mundo)),calc('MULTIPLY',y,sin(mundo)))
    v = calc('SUBTRACT',calc('MULTIPLY',y,cos(mundo)),calc('MULTIPLY',x,sin(mundo)))
    turn = calc('ADD',calc('MULTIPLY',v,2*pi/band),calc('MULTIPLY',calc('SINE',calc('MULTIPLY',u,2*pi/wave)),2*pi*swing/band))
    return calc('MULTIPLY',calc('SUBTRACT',calc('SINE',turn),cos(pi*share)),9.,True)


def ladrilho(calc, p, n, cell=.105):
    """Tiles on a wall of any bearing: a chequer of small diamonds."""
    along = calc('SUBTRACT',calc('MULTIPLY',p[1],n[0]),calc('MULTIPLY',p[0],n[1]))
    a, b = (calc('SINE',calc('MULTIPLY',calc(op,along,p[2]),pi/cell)) for op in ('ADD','SUBTRACT'))
    return calc('MULTIPLY',calc('MULTIPLY',calc('ADD',calc('MULTIPLY',a,b),.12),3.,True),.62)


desenho('Mosaico','efe6d6','d3c6af','938f90',.86,ondas)
desenho('Azulejo','eef2f3','dbe5ec','3f74b5',.3,ladrilho)
desenho('Azulejo verde','f0efe0','dfe3cc','6c9a78',.3,ladrilho)
desenho('Azulejo ocre','f6edd6','e8d9b4','d19a45',.3,ladrilho)


def luz(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[horas.index(phase)],frame)


vidros = []
for i,(tone,shade,tint,gain) in enumerate((('5b7488','35485a','986549',.02), ('66747e','37404d','c78747',.05), ('4e6274','2d3445','ffc065',.6),
                                           ('4c4b4e','232329','ffbe73',1.6), ('5a4c43','2c2428','f0a258',1.), ('67605c','2d2b32','ffd291',2.1))):
    vidros.append(f'Vidro {i}')
    surface(vidros[-1],tone,.24,.2,(shade,(6.,6.,2.),.001))
    luz(vidros[-1],tint,gain,(.4,.02,.27,.95,1.05))
surface('Vitral','3f5470',.2,.2,('2a3348',(5.,5.,3.),.001))
luz('Vitral','ffb868',1.3,(.12,.0,.05,.9,1.05))
for family,tones in (
        ('Plátano',('3a5a2c','4d6f33','65893c','7f9f47','99b358','b2c66d','cad58c')),
        ('Laranjeira',('24452a','315932','42703b','578646','709c53','8db266','a9c67d')),
        ('Oliveira',('3c4b3a','4e5f49','62745a','788a6c','8fa081','a7b697','bfcbb0')),
        ('Cipreste',('1f3a2a','2a4a33','38593c','486a45','5a7c50','6f8f5e','88a570')),
        ('Horta',('2c4f2b','3c6732','50803a','699a45','86b153','a5c666','c4d984')),
        ('Couve',('3a5a4a','4d7059','64886b','7c9f7f','95b494','aec8aa','c8dac3'))):
    for i,tone in enumerate(tones):
        foliage(f'{family} {i}',tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d3344a','ee7f94','f6c2c4','f7efe0','f2b84a','e2572f','c23c86')):
    foliage(f'Flor {i}',tone,(tone,(9.,9.,9.),.02))
rebocos = 'Cal','Reboco rosa','Reboco amarelo','Cal','Reboco azul','Reboco creme','Reboco ocre','Cal','Reboco salmão','Reboco verde','Cal','Azulejo','Reboco amarelo','Azulejo verde','Reboco rosa','Azulejo ocre'
telhas = 'Telha','Telha velha','Telha antiga','Telha clara','Telha','Telha dourada','Telha velha','Telha antiga'
panos = 'Branco','Branco','Celeste','Vermelho','Amarelo','Rosa','Azul','Verde'


# --- Axes and small parts --------------------------------------------------------------------

class Eixo(Frame):
    """Right, inward and upward axes in a named mesh. Whatever stands in it is drawn k times as large."""
    def __init__(self, name, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__(name,x,d,z,turn)
        self.k, self.a = k, radians(turn)
        self.x, self.d, self.z = self.x*k, self.d*k, self.z*k

    def child(self, x=0., d=0., z=0., turn=0., name=None, k=1.):
        other, a = Eixo.__new__(Eixo), radians(turn)
        other.origin, other.a, other.k = self.p(x,d,z), self.a+a, self.k*k
        other.x, other.d, other.z = (self.x*cos(a)+self.d*sin(a))*k, (self.d*cos(a)-self.x*sin(a))*k, self.z*k
        other.parts = self.parts if name is None else Frame(name).parts
        return other

    def tube(self, a, b, radius, mat, end=None, n=7):
        p, q = self.p(*a), self.p(*b)
        side = (q-p).orthogonal().normalized()
        other = (q-p).normalized().cross(side)
        ring = [side*cos(2*pi*i/n)+other*sin(2*pi*i/n) for i in range(n)]
        r, e = radius*self.k, (radius if end is None else end)*self.k
        self.parts.add([p+u*r for u in ring]+[q+u*e for u in ring],
                       [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],mat)

    add = Frame.shape                                   # the name that civic.py uses


def placa(f, x, y, z, w, h, mat):
    """An upright panel in the plane d = y. z is its lower edge."""
    f.face([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],mat)


def lados(f, w, l):
    """The walls of a block of w x l with its front at d = 0 that the camera sees: number, outward frame and length."""
    for k,(x,d,span) in enumerate(((0.,0.,w),(w/2,l/2,l),(0.,l,w),(-w/2,l/2,l))):
        g = f.child(x,d,0.,90.*k)
        if cos(g.a) > .04:
            yield k, g, span


def ogiva(r, n=5):
    """A pointed arch of half width r, from its left springing to the right one."""
    left = [(r-2*r*cos(i*pi/3/n),2*r*sin(i*pi/3/n)) for i in range(n+1)]
    return left+[(-x,z) for x,z in left[-2::-1]]


def volta(r, n=8):
    return [(-r*cos(pi*i/n),r*sin(pi*i/n)) for i in range(n+1)]


def vazada(f, x0, x1, z0, z1, holes, mat, jamb, deep=.16, back=None):
    """A wall in the plane d = 0 with arched openings (x, sill, springing, curve) and their reveals."""
    at = x0
    for x,sill,spring,curve in holes:
        way = [(x+p,spring+q) for p,q in curve]
        a, b = way[0][0], way[-1][0]
        f.face([(at,0,z0),(a,0,z0),(a,0,z1),(at,0,z1)],mat)
        for (p,q),(s,t) in zip(way,way[1:]):
            f.face([(p,0,q),(s,0,t),(s,0,z1),(p,0,z1)],mat)
        ring = way
        if sill > z0:
            f.face([(a,0,z0),(b,0,z0),(b,0,sill),(a,0,sill)],mat)
            f.face([(a,0,sill),(b,0,sill),(b,deep,sill),(a,deep,sill)],jamb)
        if spring > sill+.001:
            ring = [(a,sill)]+way+[(b,sill)]
        for (p,q),(s,t) in zip(ring,ring[1:]):
            f.face([(p,0,q),(p,deep,q),(s,deep,t),(s,0,t)],jamb)
        if back:
            f.face([(a,deep,sill),(b,deep,sill)]+[(p,deep,q) for p,q in way[::-1]],back)
        at = b
    f.face([(at,0,z0),(x1,0,z0),(x1,0,z1),(at,0,z1)],mat)


def perfil(f, outline, w, mat):
    """Extrude an outline (d, z), counterclockwise with d to the right, over the width w."""
    n = len(outline)
    f.shape([(x,d,z) for x in (-w/2,w/2) for d,z in outline],
            [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat)


def varrer(f, line, section, mat):
    """Sweep a section (right, up) along points (x, d, z) or (x, d, z, scale). Seen along the line it runs clockwise."""
    rows = []
    for i,(x,d,z,*k) in enumerate(line):
        a, b, k = line[max(0,i-1)], line[min(len(line)-1,i+1)], k[0] if k else 1.
        s = hypot(b[0]-a[0],b[1]-a[1])
        rows.append([(x+k*t*(b[1]-a[1])/s,d-k*t*(b[0]-a[0])/s,z+k*h) for t,h in section])
    for p,q in zip(rows,rows[1:]):
        for j in range(len(section)-1):
            f.face([p[j],p[j+1],q[j+1],q[j]],mat)


def duas_águas(f, w, l, z, rise, tone, wall, o=.12, side=.06):
    """A gable roof over a plan of w x l with its front at d = 0. The ridge runs across, along x."""
    a, m, drop = w/2+side, l/2, rise*o/(l/2)
    for d,way in ((-o,1),(l+o,-1)):
        f.face([(-a,d,z-drop),(a,d,z-drop),(a,m,z+rise),(-a,m,z+rise)][::way],tone)
        f.face([(-a,d,z-drop-.06),(a,d,z-drop-.06),(a,d,z-drop),(-a,d,z-drop)][::way],tone)
    for s in (-1,1):
        f.face([(s*w/2,0.,z),(s*w/2,l,z),(s*w/2,m,z+rise)][::s],wall)
        for d in (-o,l+o):
            q = [(s*a,d,z-drop-.06),(s*a,d,z-drop),(s*a,m,z+rise),(s*a,m,z+rise-.06)]
            f.face(q if (s > 0) == (d > 0) else q[::-1],tone)
    f.tube((-a,m,z+rise+.01),(a,m,z+rise+.01),.05,'Cumeeira',n=5)


def quatro_águas(f, w, l, z, rise, tone, o=.12):
    """A hipped roof, its ridge along the longer side."""
    a, b, m = w/2+o, l/2+o, l/2
    e, g = (max(.03,a-.9*b),.012) if w >= l else (.012,max(.03,b-.9*a))
    low, top = [(-a,m-b),(a,m-b),(a,m+b),(-a,m+b)], [(-e,m-g),(e,m-g),(e,m+g),(-e,m+g)]
    rings(f,[[(x,d,z-.06) for x,d in low],[(x,d,z) for x,d in low],[(x,d,z+rise) for x,d in top]],tone)
    for (x,d),(u,v) in zip(low,top):
        f.tube((x,d,z+.01),(u,v,z+rise),.042,'Cumeeira',n=5)
    if max(e,g) > .05:
        f.tube((-e,m-g,z+rise+.01),(e,m+g,z+rise+.01),.05,'Cumeeira',n=5)


def meia_água(f, w, l, z0, z1, tone, side=.05):
    """A lean-to that climbs from its eaves z0 at d = 0 to the wall z1 at d = l."""
    a = w/2+side
    f.shape([(x,d,z) for d,z in ((0.,z0-.06),(0.,z0),(l,z1),(l,z1-.06)) for x in (-a,a)],
            [(0,1,3,2),(2,3,5,4),(1,7,5,3),(0,2,4,6),(0,6,7,1)],tone)


def janela(f, x, z, w, h, glass, moldura='Lioz', caixilho='Branco', cross=True):
    """A window with a stone frame, a sill and glazing bars."""
    placa(f,x,-.014,z-.03,w+.11,h+.09,moldura)
    placa(f,x,-.024,z,w,h,glass)
    if cross:
        f.box(x+.03*w,-.03,z+h/2,.02,.012,h,caixilho)
        f.box(x,-.03,z+.63*h,w,.012,.018,caixilho)
    f.box(x,-.04,z-.045,w+.15,.09,.035,moldura)


def porta(f, x, w, h, folha, moldura='Lioz'):
    """A panelled door with a fanlight and a step."""
    placa(f,x,-.014,0.,w+.13,h+.08,moldura)
    placa(f,x,-.024,.03,w,h-.21,folha)
    placa(f,x,-.024,h-.15,w,.13,vidros[4])
    f.box(x+.01,-.03,.03+(h-.21)/2,.014,.012,h-.24,'Sombra')
    f.box(x,-.1,-.06,w+.2,.2,.17,moldura)


def sacada(f, x, z, w, ferro='Ferro'):
    """A shallow stone balcony with an iron railing."""
    f.box(x,-.12,z-.03,w,.24,.06,'Lioz')
    for a,b in (((-w/2,-.22),(w/2,-.22)),((-w/2,-.22),(-w/2,-.02)),((w/2,-.22),(w/2,-.02))):
        f.tube((x+a[0],a[1],z+.3),(x+b[0],b[1],z+.3),.011,ferro,n=4)
        n = max(2,round(hypot(b[0]-a[0],b[1]-a[1])/.075))
        for i in range(n):
            u, v = a[0]+(b[0]-a[0])*(i+.5)/n, a[1]+(b[1]-a[1])*(i+.5)/n
            f.tube((x+u,v,z),(x+u,v,z+.3),.005,ferro,n=3)


def toldo(f, x, z, w, out, pano):
    """A striped awning over a shop."""
    n = max(4,round(w/.14))
    for i in range(n):
        a, b, mat = x-w/2+w*i/n, x-w/2+w*(i+1)/n, pano if i%2 else 'Branco'
        f.face([(a,-out,z-.2),(b,-out,z-.2),(b,-.02,z),(a,-.02,z)],mat)
        f.face([(a,-out,z-.3),(b,-out,z-.3),(b,-out,z-.2),(a,-out,z-.2)],mat)


def roupa(f, x, z, w, h, rng):
    """Washing on a line below a window."""
    f.tube((x-w/2,-.14,z),(x+w/2,-.14,z),.005,'Zinco',n=3)
    n = max(2,round(w/.13))
    for i in range(n):
        tall = h*rng.uniform(.6,1.)
        placa(f,x+w*((i+.5)/n-.5),-.145,z-tall,.8*w/n,tall,rng.choice(panos))


# --- Plan ------------------------------------------------------------------------------------

sede = -.7, -2.5                                  # the middle of the chancel


def lugar(u, v):
    """Camera coordinates of a point u metres east and v metres north of the chancel."""
    return sede[0]+u*cos(giro)-v*sin(giro), sede[1]+u*sin(giro)+v*cos(giro)


def planta(x, d):
    a, b = x-sede[0], d-sede[1]
    return a*cos(giro)+b*sin(giro), b*cos(giro)-a*sin(giro)


def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def rampa(t, r=3.):
    """A slope that starts softly at t = 0."""
    t = np.maximum(t,0.)
    return t*t/(t+r)


cidade = bd.City('Odivelas',1295,near=14.,far=100.,top=horizonte,level=0.,turn=-.62,shrink=.36,cell=(7.,5.8),storey=.39,pitch=.31,
                 street=.42,haze=(.02,.44),start=12.)
fundo = np.linspace(-100.,140.,961)
base = np.array([cidade.base(d) for d in fundo])
quadro = np.array([lens.see(0.,d,z)[1] for d,z in zip(fundo,base)])         # where that ground lies in the frame
# The bowl of hills in the frame: metres from the middle, height of the crest, its depth.
bacia = np.array([(-30,.345,42),(-25,.350,44),(-21,.349,50),(-17,.358,54),(-13.5,.372,58),(-10.8,.385,62),(-8.4,.394,64),(-6.2,.394,66),(-4.6,.389,66),(-2.8,.386,66),
                  (-.6,.3855,66),(1.4,.3875,66),(3.4,.394,68),(5.,.402,70),(6.8,.411,72),(8.6,.418,72),(13.5,.418,72),(16.,.405,62),(18.5,.386,54),(22.,.368,48),(30.,.358,44)]).T


def relevo(x, d):
    """Height of the ground: level round the monastery, falling towards the viewer, climbing into the hills behind."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    z = np.interp(d,fundo,base)
    u, f = lens.see(x,d,z)
    far = np.interp(u,bacia[0],bacia[2])
    lift = np.maximum(0.,np.interp(far,fundo,quadro)-np.interp(u,bacia[0],bacia[1]))
    f = f-lift*suave((d-18.)/(far-18.))+.0016*np.maximum(0.,d-far)*np.clip(lift/.008,0.,1.)
    a, b = planta(x,d)
    edge = np.interp(a,(6.,9.),(-11.6,-14.2))                               # the terrace of the square ends here
    near = (-.17*rampa(a-8.5)-1.1*suave((edge-b)/3.2)-.13*rampa(edge-3.2-b))*(1.-suave((d-4.)/10.))
    return np.where(d > 18.,lens.at(u,f,d)[1],z)+near


def chão(x, d):
    return float(relevo(x,d))


cidade.ground = chão


def no(name, u, v, turn=0., lift=.03, k=1.):
    """Axes on the ground at a point of the plan. Unturned they look south."""
    x, d = lugar(u,v)
    return Eixo(name,x,d,chão(x,d)+lift,degrees(giro)+turn,k)


def malha(name, X, D, Z, use, mat):
    """A mesh over the marked cells of a grid."""
    n = X.shape[1]
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = np.stack([np.broadcast_to(q,X.shape).ravel()[used] for q in (X,D,Z)],1)
    return mesh(name,[xyz(*p) for p in points.tolist()],back.reshape(-1,4).tolist(),mat,True)


def limite(x):
    """Where the town behind the monastery begins."""
    return float(np.interp(x,(-34,-24,-15,-6,3,12,20,27,34),(11,13,18.5,23.5,25.5,27.5,27,23,17)))


def tapete(name, u0, u1, v0, v1, mat, lift=.03, step=1.2):
    """Paving or grass over a rectangle of the plan, up to the town. It follows the ground and turns down at its edges."""
    f = Eixo(name)
    n, m = max(1,round((u1-u0)/step)), max(1,round((v1-v0)/step))

    def at(i, j, low=0.):
        x, d = lugar(u0+(u1-u0)*i/n,v0+(v1-v0)*j/m)
        return x, d, chão(x,d)+lift-low

    for i in range(n):
        for j in range(m):
            q = [at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)]
            if max(d-limite(x) for x,d,_ in q) < .5:
                f.face(q,mat)
        f.face([at(i,0,.12),at(i+1,0,.12),at(i+1,0),at(i,0)],mat)
    for j in range(m):
        f.face([at(n,j,.12),at(n,j+1,.12),at(n,j+1),at(n,j)],mat)


def muro(u0, v0, u1, v1, h=.62, mat='Cal velha', topo='Telha velha', w=.14):
    """A garden wall between two points of the plan. It steps with the ground."""
    n = max(1,round(hypot(u1-u0,v1-v0)/1.5))
    line = [lugar(u0+(u1-u0)*i/n,v0+(v1-v0)*i/n) for i in range(n+1)]
    for a,b in zip(line,line[1:]):
        f = Eixo('Muros',(a[0]+b[0])/2,(a[1]+b[1])/2,max(chão(*a),chão(*b)),degrees(atan2(b[1]-a[1],b[0]-a[0])))
        l = hypot(b[0]-a[0],b[1]-a[1])
        f.box(0.,0.,h/2-.3,l,w,h+.6,mat)
        f.box(0.,0.,h+.03,l,w+.08,.07,topo)


# --- The convent -----------------------------------------------------------------------------

def ábside(f, R, u0, sill, r, spring, high, rise, plinth=.3, faces=5):
    """A polygonal chapel on the origin, open to the west at u0: lancets between stepped buttresses below a tiled roof."""
    turns = [-pi/2+pi*i/faces for i in range(faces+1)]
    plan = lambda o: [(u0,-R-o)]+[((R+o)*cos(a),(R+o)*sin(a)) for a in turns]+[(u0,R+o)]
    ring = plan(0.)
    for (a,b),(c,e) in zip(ring,ring[1:]):
        g = f.child((a+c)/2,(b+e)/2,0.,degrees(atan2(e-b,c-a)))
        if cos(g.a) > -.2:
            lanceta(g,hypot(c-a,e-b),sill,r,spring,high)
    for a in turns:
        contraforte(f.child(R*cos(a),R*sin(a),0.,degrees(a)+90.),.86*high,.15*R+.02,.24*R)
    for z0,z1,o in ((-.6,plinth,.09),(plinth,plinth+.06,.05),(sill-.14,sill-.06,.05),(high-.16,high-.08,.06),(high-.08,high+.03,.13)):
        rings(f,[[(x,y,z) for x,y in plan(o)] for z in (z0,z1)],'Lioz')
    low, tip = plan(.24), (0.,0.,high+rise)
    for p,q in zip(low,low[1:]):
        west = [(u0,0.,high+rise)] if u0 in (p[0],q[0]) else []
        f.face([(*p,high+.03),(*q,high+.03),tip]+west if p[0] == u0 else [(*p,high+.03),(*q,high+.03)]+west+[tip],'Telha')
        f.face([(*p,high-.05),(*q,high-.05),(*q,high+.03),(*p,high+.03)],'Telha velha')
    for p in low[1:-1]:
        f.tube((*p,high+.04),tip,.045,'Cumeeira',n=5)
    f.tube((u0,0.,high+rise+.01),(0.,0.,high+rise+.01),.055,'Cumeeira',n=5)


def lanceta(g, w, sill, r, spring, high, wall='Calcário'):
    """One side of the polygon: a window of two lights with a small rose in its head."""
    if w < 2.6*r:
        placa(g,0.,0.,-.6,w,high+.6,wall)
        return
    vazada(g,-w/2,w/2,-.6,high,[(0.,sill,spring,ogiva(r))],wall,'Lioz',.17,'Vitral')
    g.box(.05*r,.13,(sill+spring)/2,.05,.07,spring-sill,'Lioz claro')
    for s in (-1,1):
        way = [(s*r/2+p,spring-.05+q) for p,q in ogiva(r/2,3)]
        for a,b in zip(way,way[1:]):
            g.tube((a[0],.13,a[1]),(b[0],.13,b[1]),.024,'Lioz claro',n=4)
    c = spring+1.02*r
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        g.tube((.3*r*cos(a),.13,c+.3*r*sin(a)),(.3*r*cos(b),.13,c+.3*r*sin(b)),.022,'Lioz claro',n=4)
    way = ogiva(r+.07)                              # the hood
    for a,b in zip(way,way[1:]):
        g.tube((a[0],-.02,spring+a[1]),(b[0],-.02,spring+b[1]),.036,'Lioz',n=4)


def contraforte(f, h, w, deep):
    """A stepped buttress in front of the wall d = 0, with sloping shoulders."""
    perfil(f,[(-deep,-.6),(.05,-.6),(.05,h+.6*deep),(-.05,h+.6*deep),(-.62*deep,h),(-.62*deep,.55*h),(-deep,.55*h-.4*deep)],w,'Calcário escuro')
    f.box(0.,-.5*deep,.12,w+.1,deep+.1,.3,'Lioz')


def cruz(f, x, d, z, h, mat='Lioz claro'):
    f.box(x,d,z+.07*h,.26*h,.26*h,.14*h,mat)
    f.box(x,d,z+.55*h,.09*h,.09*h,.9*h,mat)
    f.box(x,d,z+.7*h,.5*h,.085*h,.09*h,mat)


def arcada(f, n, bay, r, spring, top, wall, stone='Lioz claro', foot=0., deep=.2, col=.075):
    """n round arches on columns in the plane d = 0, centred on x = 0."""
    half = n*bay/2
    vazada(f,-half,half,spring,top,[((i+.5)*bay-half,spring,spring,volta(r)) for i in range(n)],wall,stone,deep)
    for i in range(n+1):
        x = i*bay-half+(.02 if i == 0 else -.02 if i == n else 0.)
        f.box(x,deep/2,spring-.03,3.*col,deep+.03,.07,stone)
        lathe(f,x,deep/2,[(foot,1.7*col),(foot+.07,1.7*col),(foot+.09,1.15*col),(spring-.16,.92*col),(spring-.13,1.35*col),(spring-.06,1.5*col)],stone,8)


def igreja(M):
    f = M.child(name='Igreja • cabeceira')
    ábside(f,2.15,-2.8,1.5,.34,4.7,6.9,1.6)
    for s in (-1,1):
        ábside(f.child(-1.3,s*3.55),1.24,-1.6,1.15,.24,2.95,4.4,1.05,.24)
    cruz(f,0.,0.,8.5,.9)
    f = M.child(name='Igreja • nave')
    w, l, h, rise = 11.4, 7., 5.5, 1.75               # the body: its length, width, eaves and ridge
    n = f.child(-2.8-w/2,-l/2)
    n.box(0.,l/2,h/2-.3,w,l,h+.6,'Cal')
    for k,g,span in lados(n,w,l):
        g.box(0.,-.01,.05,span+.06,.08,1.,'Lioz')
        g.box(0.,-.03,h-.1,span+.2,.2,.16,'Lioz')
        for s in (-1,1):
            g.box(s*(span/2-.12),-.02,h/2,.26,.06,h,'Lioz')
        if k == 0:
            for i in range(5):
                janela(g,(i-2)*2.1,3.3,.62,1.15,'Vitral')
    duas_águas(n,w,l,h,rise,'Telha','Cal',.26,.16)
    cruz(n,w/2-.1,l/2,h+rise,.8)
    s = n.child(-1.6,.02)                             # the bell gable stands on the wall towards the square
    vazada(s,-.95,.95,h-.3,h+1.75,[(q*.42,h+.45,h+1.05,volta(.24)) for q in (-1,1)],'Cal','Lioz',.34)
    s.face([(.95,0.,h-.3),(.95,.34,h-.3),(.95,.34,h+1.75),(.95,0.,h+1.75)],'Cal')
    s.box(0.,.17,h+1.8,2.1,.5,.1,'Lioz')
    perfil(s.child(0.,.17,0.,90.),[(-.95,h+1.85),(.95,h+1.85),(0.,h+2.35)],.34,'Cal')
    cruz(s,0.,.17,h+2.3,.5,'Ferro')
    for x in (-.42,.42):
        lathe(s,x,.17,[(h+.55,.19),(h+.62,.17),(h+.85,.11),(h+.95,.03)],'Bronze',9)
    p = M.child(-2.9-5.6,-l/2-1.55,name='Igreja • alpendre')     # the porch along the square
    bay = .94
    arcada(p,12,bay,.38,1.28,2.02,'Cal',foot=.3)
    p.box(0.,.1,.12,12*bay+.1,.36,.4,'Lioz')
    p.box(0.,.9,.03,12*bay,1.25,.1,'Laje')
    placa(p,0.,1.53,0.,12*bay,.95,'Painel')
    g = p.child(2.4,1.5)                              # the portal inside it
    placa(g,0.,0.,0.,1.1,1.7,'Lioz')
    placa(g,0.,-.02,.05,.74,1.4,'Madeira')
    meia_água(p.child(0.,-.18),12*bay+.2,1.75,2.06,2.72,'Telha')
    p.box(0.,.06,1.98,12*bay+.12,.26,.08,'Lioz')


def ala(f, w, l, n, s=1.05, parede='Cal', telha='Telha', bay=1.05, portal=False):
    """A range of the convent: whitewash, stone corners and frames, a hipped roof."""
    h = n*s+.2
    f.box(0.,l/2,h/2-.4,w,l,h+.8,parede)
    for k,g,span in lados(f,w,l):
        g.box(0.,.0,.0,span+.03,.04,.5,'Lioz')
        g.box(0.,-.03,h-.05,span+.16,.16,.1,'Lioz')
        for q in (-1,1):
            g.box(q*(span/2-.092),-.015,h/2,.18,.05,h,'Lioz')
        m = max(1,round((span-.3)/bay))
        for j in range(n):
            for i in range(m):
                x = ((i+.5)/m-.5)*(span-.3)
                if portal and j == 0 and i == m//2:
                    placa(g,x,-.03,.0,.98,1.12,'Lioz')
                    g.face([(x+p,-.04,q+.62) for p,q in volta(.36)[::-1]]+[(x-.36,-.04,.0),(x+.36,-.04,.0)],'Madeira verde')
                else:
                    janela(g,x,j*s+.42*s,.34,.42*s,vidros[(3*i+5*j+k)%6])
    quatro_águas(f,w,l,h,.22*min(w,l)+.1,telha,.16)
    return h


def claustro(f, a, g, bays, telhas=('Telha','Telha velha')):
    """A court of a x a metres with galleries g deep. The two far sides carry an upper floor, the near ones stay low."""
    bay, spring, low, W = a/bays, 1.2, 1.95, a+2*g
    h = low+1.27
    f.box(0.,0.,-.18,W,W,.4,'Laje')
    for k in range(4):                                # frames that look into the court from each side
        q = f.child(0.,0.,0.,90.*k).child(0.,a/2)
        if cos(q.a) > .04:
            arcada(q,bays,bay,.4*bay,spring,low,'Cal',foot=.34)
            q.box(0.,.1,.17,a+.1,.32,.34,'Lioz')
            q.box(0.,g+.7,low/2-.15,W-.02,1.4,low+.3,'Cal')
            placa(q,0.,g-.01,.02,a,1.05,'Painel')
            q.box(0.,g-.02,1.09,a,.05,.06,'Faixa ocre')
            for i in range(bays//2):
                placa(q,(2*i+1.5)*bay-a/2,g-.02,.02,.42,1.05,'Madeira')
            q.box(0.,1.48,(low+h)/2,W,2.84,h-low,'Cal')
            q.box(0.,0.,low+.02,a+.1,.24,.1,'Lioz')
            q.box(0.,0.,h-.05,a+.2,.26,.1,'Lioz')
            for i in range(bays):
                janela(q.child(0.,.06),(i+.5)*bay-a/2,low+.38,.36,.52,vidros[(2*i+k)%6])
            for s in (-1,1):                          # the ends towards the outside
                e = q.child(s*W/2,1.45,0.,90.*s)
                if cos(e.a) > .04:
                    e.box(0.,.05,low/2-.2,2.9,.12,low+.4,'Cal')
                    for j in range(2):
                        janela(e,.75,j*1.7+.55,.34,.5,vidros[2+j])
                        janela(e,-.75,j*1.7+.55,.34,.5,vidros[j])
            quatro_águas(q.child(0.,.05),W,2.9,h,.75,telhas[k%2],.16)
        else:
            q.box(0.,g,.9,W+(.235 if k%2 else .23),.24,2.1,'Cal')
            q.box(0.,.1,1.7,a,.2,.5,'Cal')
            o = q.child(0.,g+.12,0.,180.)
            o.box(0.,-.01,.0,W+(.27 if k%2 else .265),.05,.4,'Lioz')
            for i in range(bays):
                janela(o,(i+.5)*W/bays-W/2,.8,.3,.42,vidros[i%5])
    m, e = a/2+g/2, W/2-.05                           # one roof over the two low sides, mitred at the corner
    cut = [(g/2+.28,low-.08),(g/2+.28,low),(0.,low+.42),(-g/2-.14,low),(-g/2-.14,low-.08)]
    rows = [[(-e,-m-t,z) for t,z in cut],[(m+t,-m-t,z) for t,z in cut],[(m+t,e,z) for t,z in cut]]
    for p,q in zip(rows,rows[1:]):
        for i in range(4):
            f.face([p[i],q[i],q[i+1],p[i+1]],telhas[0])
        f.tube((p[2][0],p[2][1],low+.43),(q[2][0],q[2][1],low+.43),.05,'Cumeeira',n=5)
    f.tube((*rows[1][1][:2],low+.01),(*rows[1][2][:2],low+.43),.042,'Cumeeira',n=5)


def jardim(c, a, seed, moura=False):
    """The garden of a cloister: beds of grass inside clipped box, paths that cross at the fountain."""
    rng = Random(seed)
    g, h, fl = c.child(name='Canteiros'), c.child(name='Clipped hedges • claustros'), c.child(name='Terrace flowers • claustros')
    q, s = .38*a, .265*a                              # width of a bed and its distance from the middle
    for i in (-1,1):
        for j in (-1,1):
            g.box(i*s,j*s,.06,q,q,.14,'Relva')
            b = h.child(i*s,j*s,.12)
            for k in range(4):
                r = b.child(0.,0.,0.,90.*k).child(0.,-q/2+.11)
                r.box(-.1,0.,.1,q-.22,.2,.3,f'Laranjeira {2+k%2}')
                r.lump(-q/2+.11,0.,.26,.16,.16,.17,'Laranjeira 3',rng,n=7)
            for t in range(9):
                fl.lump(i*s+rng.uniform(-.3,.3)*q,j*s+rng.uniform(-.3,.3)*q,.2,.07,.07,.07,f'Flor {rng.choice((0,1,3,3) if moura else (3,3,4,1))}',rng,n=5,bands=2)
    lathe(c,0.,0.,[(.02,1.05),(.12,1.05),(.12,.86),(.42,.8),(.46,.88),(.52,.88),(.52,.76),(.4,.74)],'Lioz claro',8,pi/8)
    lathe(c,0.,0.,[(.3,.75),(.44,.75)],'Água',8,pi/8)
    lathe(c,0.,0.,[(.3,.2),(.6,.13),(.95,.1),(1.,.18),(1.08,.46),(1.13,.46),(1.13,.4),(1.08,.12),(1.3,.08),(1.36,.13),(1.42,.05)],'Lioz claro',10)
    if moura:                                          # the woman in a turban who gave this court its name
        lathe(c,0.,0.,[(1.4,.13),(1.62,.09),(1.75,.11),(1.86,.05),(1.92,.075),(2.,.07)],'Lioz claro',9)
        lathe(c,0.,0.,[(1.98,.1),(2.05,.11),(2.12,.04)],'Azul',9)


# --- Planting ----------------------------------------------------------------------------------------

def tufo(f, x, d, z, rx, rz, family, tone, rng, n=20, k=1.):
    """A tuft of a crown: a shaded core inside loose leaves, the palest on top."""
    f.lump(x,d,z,.74*rx,.74*rx,.7*rz,f'{family} {max(0,tone-1)}',rng,n=7,bands=4)
    start = rng.uniform(0.,2.*pi)
    for i in range(n):
        a, v, r = start+2.39996*i, 1.84*(i+rng.uniform(.1,.9))/n-.84, rng.uniform(.68,.94)
        u, hue = r*sqrt(max(0.,1.-v*v)), tone+round(1.5*v)+rng.choice((-1,0,0,1))
        for j in (-1,0,1):
            leaf(f,(x+rx*u*cos(a),d+rx*u*sin(a),z+rz*v*r),k*rx*rng.uniform(.24,.4),.16*k*rx,a+.8*j,rz*(.26*v+rng.uniform(-.2,.2)),
                 f'{family} {max(0,min(6,hue+(j == 0)))}')


def árvore(name, x, d, h, r, family, rng, count=6, flat=.85, casca='Casca', leaves=34, k=.82, fruta=None, z=None):
    """A broadleaf tree: a forked trunk under a crown of tufts."""
    f = Eixo(name+' • troncos',x,d,chão(x,d) if z is None else z)
    lean, middle = rng.uniform(-.03,.03)*h, h-r*flat*.9
    fork = lean, 0., .42*h
    f.tube((0.,0.,-.06),fork,.026*h+.006,casca,.018*h,n=6)
    for i in range(3):
        a = 2.1*i+rng.random()
        f.tube(fork,(lean+.4*r*cos(a),.4*r*sin(a),middle),.014*h,casca,.006*h,n=3)
    crown = f.child(lean,0.,0.,name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.15)/count)
        s = r*rng.uniform(.48,.6)
        tufo(crown,q*cos(a),q*sin(a),middle+(.36*r-.74*q)*flat+rng.uniform(-.06,.06)*r,s,s*flat*1.05,family,rng.choice((2,2,3,3,4)),rng,leaves,k)
    if fruta:
        for i in range(18):
            a, v = 2.39996*i, rng.uniform(-.5,.7)
            q = .98*r*sqrt(1.-v*v)
            crown.lump(q*cos(a),q*sin(a),middle+flat*r*v,.05,.05,.05,fruta,n=5,bands=3)
    crown.finish_crown(first)


def cipreste(x, d, h, rng):
    """A slim cypress."""
    f = Eixo('Crown clusters • ciprestes',x,d,chão(x,d))
    first = len(f.parts.faces)
    f.tube((0.,0.,-.1),(0.,0.,.2*h),.03*h,'Casca',n=5)
    for i in range(8):
        t = (i+.5)/8
        tufo(f,rng.uniform(-.02,.02)*h,rng.uniform(-.02,.02)*h,h*(.1+.86*t),.17*h*sin(pi*(.2+.78*t))**.8,.12*h,'Cipreste',rng.choice((2,2,3,3,4)),rng,13,.95)
    f.finish_crown(first)


def moita(x, d, r, rng, family='Oliveira', flor=None, name='matas'):
    """A shrub, some of them in flower."""
    f = Eixo('Crown clusters • '+name,x,d,chão(x,d))
    first = len(f.parts.faces)
    for i in range(3):
        a = 2.1*i+rng.random()
        tufo(f,.4*r*cos(a),.4*r*sin(a),.62*r,.66*r,.6*r,family,rng.choice((2,3,3,4)),rng,14,.9)
    if flor is not None:
        for i in range(26):
            a, c = 2.39996*i, rng.uniform(-.1,1.)
            q = r*1.03*sqrt(1.-c*c)
            leaf(f,(q*cos(a),q*sin(a),r*(.45+.8*c)),.24*r,.18*r,a+rng.uniform(-1.,1.),.05*r,f'Flor {flor}')
    f.finish_crown(first)


def trepadeira(f, w, h, rng, flor=None, n=80):
    """A creeper that hangs down a wall from the origin: strands of small leaves, thick at the root."""
    g = f.child(name='Trailing flowers • trepadeiras')
    first = len(g.parts.faces)
    fios = [(rng.uniform(-.5,.5)*w,h*rng.uniform(.45,1.)) for _ in range(6)]
    for i in range(n):
        u, tall = fios[i%6]
        t = rng.random()**1.25
        mat = f'Flor {flor}' if flor is not None and rng.random() < .6 else f'Horta {rng.choice((1,2,2,3,3,4))}'
        leaf(g,(u*(.35+.65*t)+rng.gauss(0.,.08*(1.15-t)*w),-.03-.13*rng.random()*(1.-.6*t),.1-tall*t),rng.uniform(.13,.21),.07,
             -.5*pi+rng.uniform(-1.4,1.4),-rng.uniform(-.03,.12),mat)
    g.finish_crown(first)


# --- Street furniture ------------------------------------------------------------------------

def candeeiro(f, h=1.7, watts=0.):
    """A cast-iron lamp with a lantern."""
    f.tube((0.,0.,-.1),(0.,0.,.2),.055,'Ferro verde',.036,n=6)
    f.tube((0.,0.,.2),(0.,0.,h),.024,'Ferro verde',.016,n=5)
    f.tube((0.,0.,h),(0.,0.,h+.17),.05,'Candeeiro',.085,n=6)
    f.tube((0.,0.,h+.17),(0.,0.,h+.27),.11,'Ferro verde',.015,n=6)
    if watts:
        f.light('Candeeiro',(0.,-.18,h-.08),watts,.08,'ffc583')


def banco(f, k=.9):
    """A slatted bench, seen from its front."""
    for i in range(3):
        f.box(0.,k*(-.09+.085*i),k*.24,k*.98,k*.065,k*.03,'Madeira')
    for i in range(2):
        f.box(0.,k*.13,k*(.36+.1*i),k*.98,k*.025,k*.075,'Madeira')
    for s in (-1,1):
        f.box(s*k*.38,k*.01,k*.12,k*.04,k*.24,k*.23,'Ferro')
        f.box(s*k*.38,k*.15,k*.34,k*.035,k*.03,k*.32,'Ferro')


def mesa(f, pano, rng, r=.6, h=1.12):
    """A parasol over a café table with chairs, and somebody at it."""
    f.tube((0.,0.,0.),(0.,0.,h+.16),.018,'Zinco',n=4)
    rim = [(r*cos(pi*i/4),r*sin(pi*i/4)) for i in range(8)]
    for i,(p,q) in enumerate(zip(rim,rim[1:]+rim[:1])):
        f.face([(*p,h),(*q,h),(0.,0.,h+.2)],pano if i%2 else 'Branco')
        f.face([(*p,h-.06),(*q,h-.06),(*q,h),(*p,h)],pano)
    f.tube((0.,0.,.36),(0.,0.,.39),.23,'Branco',n=9)
    for a in (.4,2.5,4.5):
        u, v = .42*cos(a), .42*sin(a)
        f.box(u,v,.2,.17,.17,.03,'Zinco')
        f.box(u*1.2,v*1.2,.3,.05,.17,.22,'Zinco')
        if rng.random() < .75:
            f.tube((u,v,.2),(u,v,.46),.075,rng.choice(panos),.06,n=6)
            f.lump(u,v,.53,.05,.05,.06,'Barro',n=6)
            f.lump(u*1.03,v*1.03,.55,.055,.055,.045,'Sombra',n=6)


def quiosque(f):
    """An octagonal iron kiosk below a swept roof."""
    f.tube((0.,0.,-.1),(0.,0.,.08),1.15,'Lioz',n=8)
    for k in range(8):
        a = 2*pi*(k+.5)/8
        g = f.child(.68*cos(a),.68*sin(a),.08,degrees(a)+90.)
        g.box(0.,.02,.3,.54,.05,.6,'Ferro verde')
        placa(g,0.,.0,.64,.44,.5,vidros[5 if k%2 else 4])
        g.box(.27,.02,.63,.05,.07,1.26,'Ferro verde')
        g.box(0.,-.07,.61,.5,.14,.03,'Lioz claro')
    lathe(f,0.,0.,[(1.26,1.06),(1.33,1.06),(1.44,.74),(1.62,.44),(1.7,.32),(1.88,.32),(1.92,.4),(2.04,.14),(2.12,.03),(2.3,.01)],'Ferro verde',8,pi/8)
    f.light('Quiosque',(-.4,-1.1,1.05),9.,.15,'ffd49a')


def chafariz(f):
    """A stone fountain with a tall shaft and a basin on steps."""
    lathe(f,0.,0.,[(-.2,1.5),(.1,1.5),(.1,1.25),(.2,1.25),(.2,1.),(.62,.94),(.66,1.02),(.74,1.02),(.74,.88),(.6,.86)],'Lioz claro',8,pi/8)
    lathe(f,0.,0.,[(.5,.87),(.66,.87)],'Água',8,pi/8)
    lathe(f,0.,0.,[(.4,.3),(.9,.26),(.95,.34),(1.05,.34),(1.1,.2),(1.9,.15),(1.95,.26),(2.05,.26),(2.1,.12),(2.3,.16),(2.42,.03)],'Lioz claro',8,pi/8)
    for i in range(4):
        a = pi*i/2+.3
        f.tube((.2*cos(a),.2*sin(a),1.),(.42*cos(a),.42*sin(a),.98),.02,'Bronze',n=5)


# --- Houses ----------------------------------------------------------------------------------

def chaminé(f, x, d, z, h=.5):
    f.box(x,d,z+h/2-.3,.22,.34,h+.6,'Cal')
    f.box(x,d,z+h+.02,.28,.4,.04,'Cal')
    for s in (-1,1):
        f.box(x,d+.13*s,z+h+.1,.2,.06,.12,'Cal')
    perfil(f.child(x,d),[(-.21,z+h+.16),(.21,z+h+.16),(0.,z+h+.27)],.28,'Telha velha')


def terraço(f, w, l, z, rng, parede):
    """A flat roof in use: parapet, washing, pots, a hut for the stairs."""
    f.box(0.,l/2,z+.02,w-.06,l-.06,.05,'Barro')
    for x,d,a,b in ((0.,.03,w,.07),(0.,l-.03,w,.07),(-w/2+.035,l/2,.07,l-.13),(w/2-.035,l/2,.07,l-.13)):
        f.box(x,d,z+.14,a,b,.28,parede)
        f.box(x,d,z+.3,a+(.03 if a > .1 else .02),b+(.03 if b < .1 else -.02),.04,'Lioz')
    s = rng.choice((-1,1))
    f.box(s*.27*w,.74*l,z+.4,.34*w,.42*l,.76,parede)
    meia_água(f.child(s*.27*w,.51*l),.34*w,.5*l,z+.76,z+.95,'Telha velha')
    placa(f,s*.27*w,.53*l-.012,z+.05,.3,.62,'Madeira verde')
    for y in (.3,.62):
        f.tube((-s*.42*w,y*l,z+.75),(.06*s*w,y*l,z+.75),.006,'Zinco',n=3)
        for i in range(3):
            tall = rng.uniform(.28,.46)
            for way in (1,-1):
                x = -s*w*(.36-.13*i)
                f.face([(x-.13,y*l,z+.75-tall),(x+.13,y*l,z+.75-tall),(x+.13,y*l,z+.75),(x-.13,y*l,z+.75)][::way],rng.choice(panos))
    for x in (-s*.42*w,.06*s*w):
        for y in (.3,.62):
            f.tube((x,y*l,z),(x,y*l,z+.78),.018,'Zinco',n=4)
    g = f.child(name='Terrace flowers • vasos')
    for i in range(4):
        x = (i/3-.5)*.8*w
        f.box(x,.17,z+.12,.16,.16,.16,'Barro')
        g.lump(x,.17,z+.29,.13,.13,.14,f'Horta {rng.choice((2,3,4))}',rng,n=6,bands=3)
        g.lump(x+.03,.1,z+.36,.05,.05,.05,f'Flor {rng.choice((0,1,3,4))}',rng,n=5,bands=2)


def casa(f, w, l, n, rng, cego, s=.95, loja=False):
    """An old town house: n storeys of s metres, coloured plaster, stone frames, a tiled roof with its chimney.

    cego gives the party walls and how far each of them rises above the ridge of the neighbour.
    """
    parede, telha, h = rng.choice(rebocos), rng.choice(telhas), n*s+.12
    faixa = rng.choice(('Faixa azul','Faixa ocre','Faixa cinza','Faixa verde','Faixa cinza') if parede in ('Cal','Reboco creme') else ('Lioz','Faixa cinza','Branco'))
    folha = rng.choice(('Madeira verde','Madeira azul','Madeira vermelha','Madeira'))
    f.box(0.,l/2,h/2-.6,w,l,h+1.2,parede)
    for k,g,span in lados(f,w,l):
        if k in cego:
            if cego[k] > .62:
                for x in (-.24,.2):
                    janela(g,x*span,h-.6,.24,.34,rng.choice(vidros),cross=False)
            continue
        g.box(0.,0.,-.22,span+.02,.02,.84,faixa)
        for q in (-1,1):
            g.box(q*(span/2-.047),.002,h/2+.1,.09,.02,h-.2,faixa)
        if k in (0,2):
            g.box(0.,-.04,h-.05,span+.04,.1,.1,'Branco')
        m = max(1,round(span/.9))
        door = rng.randrange(m) if k == 0 or rng.random() < .4 else -1
        for j in range(n):
            for i in range(m):
                x, z, glass, r = ((i+.5)/m-.5)*(span-.14), j*s, rng.choice(vidros), rng.random()
                if j == 0 and i == door:
                    porta(g,x,.36,.76,folha)
                elif j == 0 and loja and k == 0:
                    placa(g,x,-.014,.1,.7,.66,'Lioz')
                    placa(g,x,-.024,.14,.6,.56,vidros[5])
                elif j and k == 0 and r < .34:
                    janela(g,x,z+.05,.32,.68,glass)
                    sacada(g,x,z+.04,.56)
                else:
                    janela(g,x,z+.32,.3,.45,glass)
                    if j and r > .82:
                        roupa(g,x,z+.24,.62,.34,rng)
                    elif r > .6:
                        p = g.child(name='Terrace flowers • vasos')
                        g.box(x,-.1,z+.32,.32,.09,.07,'Barro')
                        for t in range(4):
                            p.lump(x-.12+.08*t,-.1,z+.4,.055,.05,.055,f'Flor {rng.choice((0,1,3,5))}' if t%2 else 'Horta 3',rng,n=5,bands=2)
        if loja and k == 0:
            toldo(g,0.,.92,.8*span,.5,rng.choice(('Vermelho','Verde','Azul','Amarelo','Branco')))
    if rng.random() < .13 and n > 1:
        terraço(f,w,l,h,rng,parede)
        return
    rise = .21*l+.05
    duas_águas(f,w,l,h,rise,telha,parede)
    chaminé(f,rng.choice((-.3,.3))*w,l*rng.uniform(.56,.7),h+.8*rise,rng.uniform(.36,.5))
    if rng.random() < .4:                             # an aerial
        x, z = rng.uniform(-.2,.2)*w, h+rise
        f.tube((x,l/2,z),(x,l/2,z+.7),.01,'Zinco',n=3)
        for j in range(4):
            f.tube((x-.13+.01*j,l/2,z+.4+.08*j),(x+.13-.01*j,l/2,z+.4+.08*j),.006,'Zinco',n=3)


def fila(u0, v0, u1, v1, seed, l=(2.6,3.1), w=(2.3,3.1), n=(2,2,2,3,1), lojas=0.):
    """A row of houses along a line of the plan. Their fronts look to its right."""
    rng = Random(seed)
    t, run = atan2(v1-v0,u1-u0), hypot(u1-u0,v1-v0)
    parts = [rng.uniform(*w) for _ in range(max(1,round(run/(.5*w[0]+.5*w[1]))))]
    at, k, homes = 0., run/sum(parts), []
    for a in parts:
        q, deep, floors, tall = at+k*a/2, rng.uniform(*l), rng.choice(n), rng.uniform(.88,1.02)
        x, d = lugar(u0+q*cos(t),v0+q*sin(t))
        homes.append((k*a,deep,floors,tall,x,d,chão(x,d)+floors*tall+.12))
        at += k*a
    for i,(a,deep,floors,tall,x,d,top) in enumerate(homes):
        beside = {side:homes[j] for side,j in ((1,i+1),(3,i-1)) if 0 <= j < len(homes)}
        casa(Eixo('Casas',x,d,chão(x,d)+.02,degrees(giro+t)),a,deep,floors,rng,{side:top-o[6]-.21*o[1]-.05 for side,o in beside.items()},tall,rng.random() < lojas)


def carro(u, v, turn, tinta, l=1.32):
    """A parked car, nose towards +x."""
    f = no('Carros',u,v,turn)
    f.box(0.,0.,.16*l,l,.42*l,.14*l,tinta)
    low, top = [(-.42*l,-.2*l),(.27*l,-.2*l),(.27*l,.2*l),(-.42*l,.2*l)], [(-.31*l,-.165*l),(.1*l,-.165*l),(.1*l,.165*l),(-.31*l,.165*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.23*l),(*low[j],.23*l),(*top[j],.355*l),(*top[i],.355*l)],'Vidro 0')
    f.box(-.105*l,0.,.363*l,.43*l,.35*l,.025*l,tinta)
    for a in (-.3,.3):
        for s in (-1,1):
            f.tube((a*l,s*.17*l,.085*l),(a*l,s*.216*l,.085*l),.085*l,'Sombra',n=8)


def estendal(u, v, l, rng, turn=0.):
    """A washing line between two posts."""
    f = no('Estendais',u,v,turn,0.)
    for s in (-1,1):
        f.tube((s*l/2,0.,-.1),(s*l/2,0.,.98),.022,'Zinco',n=5)
    for y in (-.12,.12):
        f.tube((-l/2,y,.95),(l/2,y,.95),.006,'Zinco',n=3)
    x = -l/2+.12
    while x < l/2-.3:
        w, tall = rng.uniform(.16,.46), rng.uniform(.3,.55)
        for way in (1,-1):
            f.face([(x,-.12,.95-tall),(x+w,-.12,.95-tall),(x+w,-.12,.95),(x,-.12,.95)][::way],rng.choice(panos))
        x += w+.05


def latada(u, v, w, l, rng):
    """A vine on a light trellis."""
    f = no('Latadas',u,v,lift=0.)
    for a in (-w/2,w/2):
        for b in (0.,l):
            f.tube((a,b,-.1),(a,b,1.),.026,'Madeira',n=5)
        f.tube((a,-.1,1.),(a,l+.1,1.),.02,'Madeira',n=4)
    for i in range(5):
        f.tube((-w/2-.1,l*i/4,1.02),(w/2+.1,l*i/4,1.02),.014,'Madeira',n=4)
    g = f.child(name='Crown clusters • latadas')
    first = len(g.parts.faces)
    for i in range(round(26*w*l)):
        leaf(g,(rng.uniform(-.55,.55)*w,rng.uniform(-.06,1.06)*l,rng.uniform(1.,1.12)),rng.uniform(.2,.32),.13,rng.uniform(0.,2*pi),rng.uniform(-.06,.04),
             f'Horta {rng.choice((2,3,3,4,4,5))}')
    g.finish_crown(first)


def quintais(u0, u1, v0, v1, seed, plot=2.8):
    """The yards behind a row: walls, fruit trees, beds, vines and washing."""
    rng = Random(seed)
    n = max(1,round((u1-u0)/plot))
    for i in range(n):
        a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
        kind, m, v = rng.choice(('árvore','estendal','latada','horta','árvore','horta')), .5*(a+b), .5*(v0+v1)
        tapete('Worked earth' if kind == 'horta' else 'Continuous park' if kind == 'árvore' else 'Gravel',a+.08,b-.08,v0,v1,
               'Terra' if kind == 'horta' else 'Relva' if kind == 'árvore' else 'Saibro',.03)
        muro(a,v0,a,v1,.55,'Cal' if i%2 else 'Cal velha')
        muro(a,v0,b,v0,.5,'Cal velha' if i%3 else 'Cal')
        if kind == 'árvore':
            x, d = lugar(m+rng.uniform(-.5,.5),v+.2)
            limão = rng.random() < .5
            árvore('Laranjeiras' if limão else 'Garden trunks',x,d,rng.uniform(1.6,2.1),rng.uniform(.7,.9),'Laranjeira' if limão else 'Oliveira',rng,5,fruta=rng.choice(('Laranja','Amarelo')) if limão else None)
        elif kind == 'estendal':
            estendal(m,v,b-a-.7,rng)
        elif kind == 'latada':
            latada(m,v0+.5,b-a-.8,v1-v0-1.2,rng)
        else:
            canteiros(a+.25,b-.25,v0+.3,v1-.3,rng)


def canteiros(u0, u1, v0, v1, rng, kinds=('alface','couve','tomate','batata','couve')):
    """Beds of vegetables in rows from west to east."""
    f = Eixo('Terrace flowers • hortas')
    v = v0+.15
    while v < v1-.1:
        kind = rng.choice(kinds)
        gap, step = dict(alface=(.22,.27),couve=(.3,.36),tomate=(.26,.42),batata=(.24,.3))[kind]
        for i in range(int((u1-u0)/gap)):
            x, d = lugar(u0+(i+.5)*gap,v)
            z = chão(x,d)+.03
            if kind == 'couve':
                for k in range(7):
                    leaf(f,(x,d,z+.05),.2,.09,2.4*k+rng.random(),.16-.015*k,f'Couve {rng.choice((2,3,3,4,5))}')
            elif kind == 'tomate':
                f.tube((x,d,z),(x,d,z+.52),.01,'Madeira',n=3)
                for t in (.16,.34):
                    f.lump(x,d,z+t,.12,.11,.12,f'Horta {rng.choice((1,2,2,3))}',rng,n=5,bands=3)
                f.lump(x-.03,d-.11,z+rng.uniform(.14,.4),.036,.036,.036,'Vermelho',n=5,bands=2)
            else:
                f.lump(x,d,z+.07,.1,.1,.08,f'Horta {5 if kind == "alface" and i%2 else rng.choice((2,3,4))}',rng,n=6,bands=2)
        v += step


# --- Monuments and the wider view --------------------------------------------------------------

def memorial(f):
    """The Gothic Memorial: a chest on steps, a pointed arch, two small ones, a gable and its cross."""
    for i,(w,l) in enumerate(((3.3,1.9),(2.9,1.5),(2.5,1.1))):
        f.box(0.,.25,.16*i-.2,w,l,.72 if i == 0 else .16,'Lioz')
        z = .16*i+(.16 if i == 0 else -.12)
    z = .2
    f.box(0.,.25,z+.3,1.86,.66,.6,'Lioz claro')
    f.box(0.,.25,z+.62,2.,.78,.07,'Lioz')
    for i in range(5):
        way = [((i-2)*.34+p,z+.34+q) for p,q in ogiva(.13,3)]
        for a,b in zip([(way[0][0],z+.06)]+way,way+[(way[-1][0],z+.06)]):
            f.tube((a[0],-.09,a[1]),(b[0],-.09,b[1]),.022,'Lioz',n=4)
    a = z+.66                                         # the great arch
    vazada(f,-.78,.78,a,a+1.72,[(0.,a,a+.8,ogiva(.46))],'Lioz claro','Lioz',.5)
    vazada(f,-.7,.7,a+1.8,a+2.62,[(s*.3,a+1.92,a+2.2,ogiva(.2)) for s in (-1,1)],'Lioz claro','Lioz',.5)
    for w,z0,z1 in ((.78,a,a+1.72),(.7,a+1.8,a+2.62)):
        f.face([(w,0.,z0),(w,.5,z0),(w,.5,z1),(w,0.,z1)],'Lioz claro')
    for h,w in ((a+1.76,1.72),(a+2.65,1.62)):
        f.box(0.,.25,h,w,.68,.08,'Lioz')
    for s in (-1,1):
        for y in (.06,.44):
            lathe(f,s*.5,y,[(a,.08),(a+.08,.08),(a+.1,.05),(a+.7,.045),(a+.74,.08),(a+.8,.09)],'Lioz',8)
        f.tube((s*.86,-.03,a+2.7),(0.,-.03,a+3.6),.05,'Lioz',n=5)
        f.tube((s*.86,.53,a+2.7),(0.,.53,a+3.6),.05,'Lioz',n=5)
    perfil(f.child(0.,.25,0.,90.),[(-.8,a+2.69),(.8,a+2.69),(0.,a+3.54)],.5,'Lioz claro')
    f.tube((0.,-.04,a+2.98),(0.,.0,a+2.98),.17,'Lioz',n=10)
    for i in range(4):                                # a cross of four half circles
        b = pi*i/2
        f.lump(.1*cos(b),.25,a+3.82+.1*sin(b),.085,.05,.085,'Lioz claro',n=8,bands=4)
    f.box(0.,.25,a+3.62,.1,.1,.2,'Lioz claro')


def senhor_roubado(f):
    """The wayside altar: a wall with twelve scenes in blue tiles, and before its middle a roof on four columns."""
    f.box(0.,.5,-.23,4.7,2.2,.74,'Lioz')
    f.box(0.,1.2,.8,4.4,.24,1.36,'Cal')
    f.box(0.,1.2,1.52,4.54,.34,.09,'Lioz')
    for s in (-1,1):
        f.box(s*2.2,1.2,.86,.2,.3,1.48,'Lioz')
        lathe(f,s*2.2,1.2,[(1.56,.1),(1.62,.13),(1.76,.1),(1.9,.02)],'Lioz claro',8)
        for i in range(6):
            x, z = s*(1.02+.42*(i%3)), .24+.61*(i//3)
            placa(f,x,1.07,z,.39,.57,'Faixa azul')
            placa(f,x,1.062,z+.03,.33,.51,'Painel')
        for y in (-.2,1.2):
            lathe(f,s*.68,y,[(.14,.12),(.23,.12),(.26,.078),(1.78,.066),(1.82,.1),(1.9,.12)],'Lioz claro',9)
    f.box(0.,.5,1.97,1.7,1.75,.14,'Lioz claro')
    quatro_águas(f.child(0.,-.3),1.5,1.6,2.04,.5,'Telha',.16)
    cruz(f,0.,.5,2.52,.4,'Ferro')
    f.box(0.,.8,.5,.8,.36,.72,'Lioz claro')
    placa(f,0.,1.07,.9,.8,.9,'Painel')
    cruz(f,0.,.85,.84,.6,'Lioz')


def curva(points, turns=3):
    """Round off the corners of a line."""
    for _ in range(turns):
        points = [points[0]]+[tuple(p+(q-p)*t for p,q in zip(a,b)) for a,b in zip(points,points[1:]) for t in (.25,.75)]+[points[-1]]
    return points


def passos(points, step):
    """Even steps along a line: x, d and direction."""
    way = np.array(points,float)
    s = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(way,axis=0).T))))
    n = max(1,round(s[-1]/step))
    at = np.linspace(0.,s[-1],n+1)
    x, d = np.interp(at,s,way[:,0]), np.interp(at,s,way[:,1])
    a = np.arctan2(np.gradient(d),np.gradient(x))
    return list(zip(x.tolist(),d.tolist(),a.tolist()))


def aqueduto(points, h, bay, deep=.3):
    """A run of the old aqueduct: round arches on square piers with the channel on top."""
    way, f = passos(points,bay), Eixo('Aqueduto')
    line = [(x,d,cidade.base(d)+h) for x,d,_ in way]
    for (x,d,z),(p,q,t) in zip(line,line[1:]):
        g = f.child((x+p)/2,(d+q)/2,0.,degrees(atan2(q-d,p-x)))
        w, low, top = hypot(p-x,q-d), min(chão(x,d),chão(p,q))-.4, min(z,t)
        vazada(g,-w/2,w/2,low,top,[(0.,low,top-.3-.33*w,volta(.33*w))],'Calcário escuro','Calcário',deep)
    varrer(f,[(x,d+deep/2,z-.06) for x,d,z in line],[(-.22,0.),(-.22,.1),(-.16,.2),(.16,.2),(.22,.1),(.22,0.)],'Lioz')
    x, d, z = line[-1]                                # the little house where the water was let out
    g = f.child(x+.3,d-.1,chão(x,d))
    g.box(0.,.4,.5*h-.4,.9,.9,h+.2,'Calcário')
    quatro_águas(g.child(0.,-.05),.9,.9,h-.3,.36,'Lioz',.06)


def viaduto(points, h, k):
    """The elevated metro line: one box girder on slender piers, low walls, two tracks. It ends below the roof of a station."""
    f, way = Eixo('Viaduto'), passos(points,.8)
    line = [(x,d,cidade.base(d)+h*cidade.size(d),k*cidade.size(d)) for x,d,_ in way]
    for section,mat in ([((-.7,-.62),(-1.5,-.12),(-1.5,.42),(-1.38,.42),(-1.38,.1),(1.38,.1),(1.38,.42),(1.5,.42),(1.5,-.12),(.7,-.62),(-.7,-.62)),'Betão'],
                        *([((s-.03,.1),(s-.03,.17),(s+.03,.17),(s+.03,.1)),'Zinco'] for s in (-.95,-.45,.45,.95))):
        varrer(f,line,section,mat)
    for (x,d,z,s),(_,_,a) in list(zip(line,way))[2::4]:
        g = f.child(x,d,0.,degrees(a))
        low = chão(x,d)-.5
        g.box(0.,0.,(z-.6*s+low)/2,.5*s,.9*s,z-.6*s-low,'Betão')
        g.box(0.,0.,z-.7*s,.6*s,1.5*s,.3*s,'Betão')
    x, d, z, s = line[-3]
    g = f.child(x,d,z,degrees(way[-3][2]),k=.72*s)
    for q in (-1,1):
        g.box(0.,q*1.9,.75,7.,.12,1.6,'Vidro 5')
        g.box(0.,q*1.9,-.2,7.2,.3,.5,'Betão')
        for i in range(8):
            g.box(i-3.5,q*1.98,.75,.1,.1,1.7,'Branco')
    g.shape([(u,2.3*t,1.6+.7*(1.-t*t)) for u in (-3.9,3.9) for t in (-1.,-.6,-.2,.2,.6,1.)],[(i,i+6,i+7,i+1) for i in range(5)][::1]+[(0,1,2,3,4,5),(11,10,9,8,7,6)],'Branco')
    return line


def metro(line, start, cars, l=4.6):
    """A white train on the near track, with a dark band of windows and a blue sill."""
    f = Eixo('Metro')
    at = start
    for c in range(cars):
        i = int(at)
        x, d, z, k = (a+(b-a)*(at-i) for a,b in zip(line[i],line[i+1]))
        a = atan2(line[i+1][1]-line[i][1],line[i+1][0]-line[i][0])
        g = f.child(x+.7*k*sin(a),d-.7*k*cos(a),z+.18*k,degrees(a),k=k)
        cut = lambda t,b,h: [(t,y*b,.1+(e-.1)*h) for y,e in ((-.5,.1),(.5,.1),(.54,.5),(.54,1.02),(.42,1.3),(-.42,1.3),(-.54,1.02),(-.54,.5))]
        rings(g,[cut(*n) for n in ((-l/2,.9,.9),(-l/2+.25,1.,1.),(l/2-.25,1.,1.),(l/2,.9,.9))],'Branco')
        g.box(0.,0.,.06,l-.3,.9,.14,'Sombra')
        for q in (-1,1):
            e = g.child(0.,q*.545,0.,0. if q < 0 else 180.)
            placa(e,0.,-.004,.2,l-.5,.14,'Azul')
            placa(e,0.,-.004,.6,l-.6,.4,vidros[5])
            for u in (-.32,0.,.32):
                placa(e,u*l,-.012,.18,.42,.9,'Zinco')
                placa(e,u*l,-.018,.56,.3,.42,vidros[3])
        placa(g.child(l/2,0.,0.,90.),0.,-.01,.6,.8,.48,'Sombra')
        at += (l+.12)*k/.8


def moinho():
    """A tower mill: a whitewashed cylinder, a cap that turns, and four sails of canvas."""
    b = city_parts()
    lathe(b,0.,0.,[(-.6,.72),(.16,.72)],'5b83ad',20)
    lathe(b,0.,0.,[(.16,.7),(1.9,.56)],'fbf6ec',20)
    lathe(b,0.,0.,[(1.86,.66),(1.95,.66),(2.6,.05)],'6b5546',20)
    b.block(0.,-.66,.42,.32,.14,.72,'5b83ad')
    b.block(0.,-.62,1.3,.2,.1,.24,'3d4a57')
    hub = 0., -.98, 2.06
    b.tube((0.,.2,2.16),hub,.05,'6d4a33')
    R = 1.42
    for k in range(8):
        a, e = 2*pi*(k+.35)/8, 2*pi*(k+1.35)/8
        tip, other = (R*cos(a),-1.02,hub[2]+R*sin(a)), (R*cos(e),-1.02,hub[2]+R*sin(e))
        b.tube(hub,tip,.026,'6d4a33',n=5)
        b.tube(tip,other,.012,'cbb99a',n=3)
        if k%2 == 0:
            q = .86*R*cos(e-.06), -1.1, hub[2]+.86*R*sin(e-.06)
            o = .2*cos(e), -1.02, hub[2]+.2*sin(e)
            b.add([o,tip,q],[(0,1,2),(2,1,0)],'fbf6ea')
    return b


def nora(f, rng):
    """A noria: a round well with an iron wheel of buckets, and the tank it fills."""
    f.tube((0.,0.,-.4),(0.,0.,.42),1.15,'Calcário',n=18)
    lathe(f,0.,0.,[(.42,1.15),(.7,1.15),(.7,.92),(.46,.92)],'Lioz',18)
    f.tube((0.,0.,.42),(0.,0.,.47),.91,'Água',n=18)
    for s in (-1,1):
        f.box(s*.98,0.,1.05,.16,.22,.9,'Cal')
    f.tube((-1.05,0.,1.4),(1.05,0.,1.4),.045,'Ferro',n=7)
    for s in (-.16,.16):
        ring = [(s,.78*cos(2*pi*i/20),1.4+.78*sin(2*pi*i/20)) for i in range(21)]
        for a,b in zip(ring,ring[1:]):
            f.tube(a,b,.022,'Ferro',n=4)
        for i in range(0,20,4):
            f.tube((s,0.,1.4),ring[i],.016,'Ferro',n=4)
    for i in range(12):
        a = 2*pi*i/12
        f.box(0.,.84*cos(a),1.4+.84*sin(a),.3,.12,.14,'Zinco')
    g = f.child(2.6,-.3)
    for x,d,a,b in ((0.,-.9,2.6,.16),(0.,.9,2.6,.16),(-1.22,0.,.16,1.64),(1.22,0.,.16,1.64)):
        g.box(x,d,.2,a,b,.9,'Cal')
        g.box(x,d,.67,a+.06 if a > 1. else .22,b+.06 if a > 1. else 1.58,.05,'Lioz')
    g.box(0.,0.,.2,2.3,1.66,.7,'Água')
    f.box(1.28,-.1,.86,.5,.14,.06,'Zinco')


# --- Ground ----------------------------------------------------------------------------------

rng = Random(1295)
group('09  •  Chão')
X, D = np.meshgrid(np.linspace(-34.,34.,86),np.linspace(-46.,32.,98),indexing='ij')
perto = D < np.vectorize(limite)(X)+1.
malha('Road bed',X,D,relevo(X,D)-.03,perto[:-1,:-1]&perto[1:,1:],'Calçada velha')
tapete('Open forum',-15.4,7.6,-11.5,1.,'Calçada branca')
tapete('Open forum',-13.6,2.6,-9.7,-5.4,'Mosaico',.05)
tapete('Open forum',2.9,7.2,-6.,-.4,'Mosaico',.055)
tapete('Service lane',2.6,6.4,1.,14.9,'Laje')
tapete('Continuous park',-19.,6.3,-14.4,-11.8,'Relva')
tapete('Continuous park',8.9,15.7,-10.9,-1.9,'Relva',step=.7)
tapete('Open forum',15.8,19.8,-10.9,-1.9,'Laje')
tapete('Continuous park',8.,15.,-37.,-32.8,'Relva')
for u0,u1,v in ((8.8,38.,-11.),(9.8,37.,-20.2),(-20.,5.6,-17.4),(16.9,40.,1.2),(9.8,36.,-14.),(-10.,8.,-29.),(9.2,20.,-31.6)):
    tapete('Open forum',u0,u1,v-.62,v-.01,'Calçada branca',.06)       # pavements
muro(-15.4,-11.6,6.4,-11.6,.32,'Lioz','Lioz claro',.2)
for i in range(8):                                    # steps from the square to the lower street
    x, d = lugar(7.2,-11.75-.42*i)
    Eixo('Escadinhas',x,d,chão(*lugar(7.2,-11.55-.42*i)),degrees(giro)).box(0.,0.,-.12,1.3,.43,.3,'Lioz')

group('10  •  Mosteiro')
M = Eixo('Mosteiro',*sede,0.,degrees(giro),.8)
igreja(M)
novo, moura = M.child(-2.9,11.2,name='Claustro Novo'), M.child(6.,23.4,name='Claustro da Moura')
claustro(novo,8.4,1.5,9)
claustro(moura,6.3,1.4,7,('Telha clara','Telha'))
jardim(novo,8.4,1)
jardim(moura,6.3,2,True)
for c,a in ((novo,8.4),(moura,6.3)):
    for i in (-1,1):
        for j in (-1,1):
            u, v = (-2.9,11.2) if c is novo else (6.,23.4)
            x, d = lugar(.8*(u+.265*a*i),.8*(v+.265*a*j))
            árvore('Laranjeiras',x,d,1.4,.6,'Laranjeira',rng,5,leaves=44,k=.66,fruta='Laranja',z=.1)
alas = M.child(name='Mosteiro • alas')
ala(alas.child(-4.6,3.9),5.4,1.6,2,.95)
ala(alas.child(-16.9,-3.),5.4,6.,2,1.45)
ala(alas.child(-17.6,-10.6),4.8,7.2,2,1.2,portal=True)
f = M.child(name='Canteiros • cabeceira')             # a strip of lawn round the chancel
volta_ = [(cos(a),sin(a)) for a in [-pi/2+pi*i/10 for i in range(11)]]
for (a,b),(c,e) in zip(volta_,volta_[1:]):
    for r0,r1,z,mat in ((2.3,4.1,.09,'Relva'),(4.1,4.22,.13,'Lioz')):
        f.face([(r0*a,r0*b,z),(r1*a,r1*b,z),(r1*c,r1*e,z),(r0*c,r0*e,z)],mat)
        f.face([(r1*a,r1*b,0.),(r1*c,r1*e,0.),(r1*c,r1*e,z),(r1*a,r1*b,z)],mat)

group('11  •  Cerca')
tapete('Worked earth',6.8,15.2,1.4,12.2,'Terra')
for u0,v0,u1,v1 in ((6.7,12.3,6.7,1.3),(6.7,1.3,15.3,1.3),(15.3,1.3,15.3,12.3),(15.3,12.3,6.7,12.3)):
    muro(u0,v0,u1,v1,.85,'Cal')
tapete('Gravel',10.8,11.6,1.5,12.1,'Saibro',.05)
tapete('Gravel',6.9,15.1,6.4,7.2,'Saibro',.055)
nora(no('Nora',8.7,3.3,14.,.05,.86),rng)
for u0,u1,v0,v1 in ((11.8,15.,1.7,6.2),(7.1,10.6,7.4,11.9),(11.8,15.,7.4,11.9),(7.1,10.6,4.7,6.2)):
    canteiros(u0,u1,v0,v1,rng)

# The enclosure behind the convent: oranges in rows, cypresses, a few old trees.
tapete('Continuous park',-9.,.4,15.2,24.,'Relva')
tapete('Continuous park',-17.4,-9.2,4.7,22.,'Relva seca')
tapete('Continuous park',-31.,-17.6,-5.,16.,'Relva seca')
tapete('Continuous park',-33.,-19.4,-17.,-5.,'Relva seca')
tapete('Continuous park',.6,9.6,23.7,30.,'Relva seca')
tapete('Continuous park',9.8,20.,19.6,30.,'Relva seca')
for i in range(8):
    for j in range(3):
        árvore('Laranjeiras',*lugar(-8.2+1.24*i,15.9+1.4*j),1.25,.58,'Laranjeira',rng,3,leaves=20,k=1.1,fruta='Laranja')
canteiros(-8.8,.2,20.,23.6,rng)
for u,v in ((.9,24.4),(1.9,25.6),(-9.6,14.2),(-10.4,12.4),(9.6,14.2),(9.6,12.9),(-17.6,2.4),(-19.,.8),(-20.4,-1.)):
    cipreste(*lugar(u,v),rng.uniform(1.9,2.5),rng)
for _ in range(210):
    x = rng.uniform(-24.,24.)
    d = rng.uniform(4.,limite(x)-.6)
    u, v = planta(x,d)
    if (-10.2 < u < 9. and v < 25.) or (u > -17.2 and v < 4.4) or (-22. < u < -11.8 and v < -2.) or u > 9.:
        continue
    k = .62 if d > 13. else .9
    árvore('Garden trunks',x,d,k*rng.uniform(1.5,2.4),k*rng.uniform(.8,1.1),rng.choice(('Oliveira','Oliveira','Laranjeira','Plátano')),rng,4,leaves=20,k=1.05)

group('12  •  Casas')
for i,(u0,v0,u1,v1,lojas) in enumerate((
        (20.,-11.,38.,-11.,.24), (41.,-1.7,20.,-1.7,0.), (9.8,-20.2,37.,-20.2,.2), (36.,-23.6,12.6,-23.6,0.),                    # both sides of the streets to the east
        (-20.,-17.4,5.6,-17.4,.2), (6.6,-20.9,-12.,-20.9,0.), (-10.,-29.,8.,-29.,.3), (9.2,-31.6,20.,-31.6,0.), (8.2,-32.6,-4.,-32.6,0.),
        (16.9,1.2,42.,1.2,0.), (40.,9.4,16.9,9.4,0.), (16.9,12.6,34.,12.6,0.), (10.,16.4,18.,16.4,0.), (-16.2,-14.,-16.2,-5.4,.3))):
    fila(u0,v0,u1,v1,40+i,lojas=lojas)
for i,(u0,u1,v0,v1) in enumerate(((20.,40.,-8.,-4.7),(10.2,37.,-17.2,-14.7),(17.,40.,4.2,6.4),(17.,34.,15.6,18.),(-10.,8.,-26.,-23.9),(10.,24.,-28.7,-26.6))):
    quintais(u0,u1,v0,v1,80+i)

group('13  •  Memorial')
memorial(no('Memorial',13.2,-6.6,16.))
senhor_roubado(no('Senhor Roubado',17.4,-4.5))

group('14  •  Largo')
quiosque(no('Quiosque',4.4,-7.8,50.))
for i,(u,v) in enumerate(((2.,-8.6),(2.4,-6.5),(6.2,-9.2),(4.2,-10.2),(6.7,-7.))):
    mesa(no('Esplanada',u,v,40.*i),('Vermelho','Amarelo','Verde')[i%3],rng)
chafariz(no('Chafariz',5.1,-2.6,k=.8))
for i,(u,v) in enumerate(((-13.4,-10.4),(-10.2,-10.3),(-7.,-10.4),(-3.8,-10.3),(-.6,-10.4))):
    árvore('Plane trees',*lugar(u,v),rng.uniform(3.,3.4),rng.uniform(1.25,1.45),'Plátano',rng,10,casca='Casca clara',leaves=76,k=.6)
for u,v,turn in ((-12.,-10.9,180.),(-8.6,-10.9,180.),(-5.4,-10.9,180.),(-2.2,-10.9,180.),(1.4,-10.9,180.),(9.9,-6.6,90.),(12.2,-10.2,0.),(12.7,-2.9,180.)):
    banco(no('Bancos',u,v,turn))
for i in range(12):                                   # orange trees along the street
    árvore('Laranjeiras',*lugar(11.1+2.1*i,-14.35),1.5,.58,'Laranjeira',rng,5,leaves=40,k=.7,fruta='Laranja')
for u,v in ((9.8,-2.9),(11.4,-2.6),(14.3,-2.7),(9.7,-9.9)):
    árvore('Garden trunks',*lugar(u,v),rng.uniform(2.1,2.6),rng.uniform(.85,1.05),'Plátano',rng,8,leaves=70,k=.6)
for v in (5.4,7.6,9.8,12.):                           # beside the wall of the cloister
    no('Canteiros',3.1,v).tube((0.,0.,-.1),(0.,0.,.06),.34,'Lioz',n=10)
    árvore('Laranjeiras',*lugar(3.1,v),1.35,.5,'Laranjeira',rng,4,leaves=36,k=.72,fruta='Laranja')
f = Eixo('Terrace flowers • canteiros')
for i in range(36):                                   # a gravel path round the Memorial between beds of flowers
    a, b = 2*pi*i/36, 2*pi*(i+1)/36
    at = lambda r,t,h: (lambda q: (*q,chão(*q)+h))(lugar(12.4+1.25*r*cos(t),-6.7+r*sin(t)))
    Eixo('Gravel').face([at(1.65,a,.05),at(2.15,a,.05),at(2.15,b,.05),at(1.65,b,.05)],'Saibro')
    if i%9 > 1:
        for r in (1.38,1.52):
            f.lump(*at(r,a,.12),.1,.1,.1,f'Horta {2+i%2}',rng,n=6,bands=2)
            f.lump(*at(r,a+.05,.21),.07,.07,.06,f'Flor {(4,3,0,3)[i//9]}',rng,n=6,bands=2)
for i in range(44):                                   # roses along the street
    x, d = lugar(9.05+.15*i,-10.75)
    f.lump(x,d,chão(x,d)+.14,.12,.12,.13,f'Laranjeira {2+i%3}',rng,n=6,bands=3)
    f.lump(x+rng.uniform(-.05,.05),d-.06,chão(x,d)+.27,.06,.06,.05,f'Flor {(0,1,0,3)[i//3%4]}',rng,n=6,bands=2)
for u,v in ((10.2,-33.2),(12.4,-34.),(9.6,-35.),(1.,-30.9),(-3.,-31.),(12.,-24.6),(9.4,-25.4),(-15.2,-21.6),(-13.4,-24.)):
    árvore('Garden trunks',*lugar(u,v),rng.uniform(2.,2.6),rng.uniform(.8,1.),'Plátano',rng,6,leaves=40)
for u,v,w,h,flor in ((8.2,1.22,1.6,.8,6),(11.,1.22,1.2,.7,1),(13.6,1.22,1.8,.8,6),(-3.4,-11.72,1.6,.6,6),(1.6,-11.72,1.4,.6,1),(4.8,-11.72,1.5,.6,6),(-8.,-11.72,1.6,.6,1)):
    trepadeira(no('Muros',u,v,0.,h),w,h,rng,flor,110)  # bougainvillea over the walls
for i in range(30):                                   # the bank below the square
    u = -18.6+.84*i
    moita(*lugar(u,rng.uniform(-14.,-12.4)),rng.uniform(.3,.5),rng,rng.choice(('Oliveira','Laranjeira','Oliveira')),rng.choice((None,1,3,6,6)))
for i,(u,v,turn) in enumerate(((10.4,-13.6,0.),(24.,-13.5,0.),(27.4,-13.6,180.),(15.6,-20.9,0.),(20.8,-20.95,180.),(-2.,-18.3,0.),(-6.4,-18.3,0.),(12.,-.2,0.),(22.,.3,180.),(27.,.3,0.),(5.5,9.,90.),(9.4,21.,90.))):
    carro(u,v,turn,('Branco','Vermelho','Zinco','Azul','Branco','Verde','Celeste')[i%7])


def bandeira(u, v, h, w, turn=.35, cols=30, rows=18):
    """The flag of Portugal on a pole: green at the hoist, red in the fly, the golden sphere and the shield on the seam."""
    x, d = lugar(u,v)
    f, z, b = Eixo('Mastro',x,d,chão(x,d)), chão(x,d), city_parts()
    f.tube((0.,0.,-.1),(0.,0.,.2),.09,'Lioz',.06,8)
    f.tube((0.,0.,.2),(0.,0.,h),.028,'Branco',.018,7)
    f.lump(0.,0.,h+.03,.04,.04,.04,'Amarelo',n=8)
    points, tones = [], {}
    for i in range(cols+1):
        for j in range(rows+1):
            p, q = i/cols, j/rows
            curl = sin(p*8.3+.692*q)+.26*sin(p*15.1-q*1.324)
            points.append((w*(.942+.024*curl)*p,.138*w*p*curl,-w*(q*2/3+p*(.104+.082*curl))))
    for i in range(cols):
        for j in range(rows):
            a, c = (i+.5)/cols-.4, ((j+.5)/rows-.5)*2/3
            r, t = 1.5*hypot(a,c), i*(rows+1)+j
            tones.setdefault('f4f2ee' if r < .07 else 'c8232c' if r < .15 else 'f0c93a' if r < .26 else '1f7a45' if a < 0. else 'd3222b',[]).append((t,t+1,t+rows+2,t+rows+1))
    for tone,quads in tones.items():
        used = sorted({k for quad in quads for k in quad})
        b.add([points[k] for k in used],[tuple(used.index(k) for k in quad) for quad in quads],tone)
    b.draw('Bandeira de Portugal',x+.03,d,z+h-.04,turn)['breeze'] = 1.


bandeira(7.2,-.6,3.7,.95)
f = no('Padaria',24.6,-8.,lift=0.)                    # the baker's oven is still warm
f.box(0.,0.,1.5,.5,.5,3.2,'Reboco salmão')
f.box(0.,0.,3.12,.6,.6,.08,'Lioz')
f.tube((0.,0.,3.1),(0.,0.,3.3),.15,'Barro',.13,8)
x, d = lugar(24.6,-8.)
bd.plume('Padaria',x,d,chão(x,d)+3.3,1.7,mouth=.08,lean=.45,wide=.15,haze=0.,paint=False,seed=3)


def gente(name, seed, spots, h=.5):
    """People in twos and threes at points (u, v, how many) of the plan."""
    strollers('Gente • '+name,seed,[(*lugar(u,v),0.,n) for u,v,n in spots],('f3efe6','c8432f','2f69a8','f0bf3a','3f7f55','8fc0da','e08b98','39465e','d9c6a2'),
              h,ground=lambda x,d,z: chão(x,d)+.035)


gente('largo',5,[(rng.uniform(-14.,7.),rng.uniform(-9.6,-5.),rng.choice((1,2,2,3))) for _ in range(22)]+[(rng.uniform(3.,7.),rng.uniform(-4.,8.),2) for _ in range(6)])
gente('ruas',6,[(rng.uniform(9.,34.),rng.uniform(-13.6,-11.8),rng.choice((1,2,2,3))) for _ in range(14)]+[(rng.uniform(-18.,34.),rng.uniform(-22.8,-21.),2) for _ in range(10)]
      +[(-2.3,6.,2),(-4.8,9.2,1),(4.6,16.6,1),(9.6,-4.6,2),(14.6,-9.6,2),(16.2,-9.4,2)])

group('15  •  Aqueduto e metro')
velho = curva([(-33.,20.),(-25.,21.6),(-17.,22.6),(-9.8,23.2)])
aqueduto(velho,2.9,1.35)
trilho = curva([(34.,16.),(24.,21.5),(15.,25.),(8.,26.5),(1.6,27.5)])
metro(viaduto(trilho,2.5,.5),31.,3)
for x,d,a in passos(velho,2.)+passos(trilho,2.):
    cidade.reserve(x,d,2.6,2.4,a)

group('16  •  Cidade')


def bairro(x, d):
    r, u = cidade.rng.random(), lens.see(x,d,chão(x,d))[0]
    t = (d-18.)/(np.interp(u,bacia[0],bacia[2])-18.)
    if u > 5.5 and d > 36. and u < 15.:             # the market gardens towards Loures
        return 'field' if r < .82 else 'village' if r < .94 else 'copse'
    if t > .6:
        return 'field' if r < .93 else 'copse'
    if t > .46:
        return 'villas' if r < .5 else 'field' if r < .85 else 'park'
    return 'quarter' if r < .5 else 'old' if r < .74 else 'estate' if r < .82 and abs(u) > 8. else 'villas' if r < .9 else 'park'


cidade.fill(bairro,walls=('f6e6d6','f2c4b2','f3dd9e','c8dfd6','c4d6ea','efbf92','f6ead6','eab6a6'),roofs=('c9744d','bb6645','d3875f','c46f4b'),roof=('hip','hip','flat'),rise=.17,
            crops=('9aa862','b9b26a','8b9c56','a8ad66'),cypress=.1,pines=.25,slabs=(6,7,8),floors=(3,4,4,5),lit=.34,lamps=4,where=lambda x,d: d > limite(x),apron=.5,drape=True)
cidade.stats()

group('17  •  Montes')
for i,(u,k) in enumerate(((-22.,.66),(-19.4,.7),(-16.6,.66),(-13.6,.62),(-4.2,.56),(-2.3,.6),(-.3,.6),(1.7,.57),(19.2,.64),(21.8,.68))):
    d = float(np.interp(u,bacia[0],bacia[2]))-.6
    x = u/lens.scale(d,cidade.base(d)+3.)
    bd.put(moinho(),f'Moinho {i+1}',x,d,chão(x,d)-.1,-.85+.1*(i%3),haze=.08,flood=.3,scale=k)
bd.air(day='bccfe6')
bd.plain('Várzea de Loures',7,near=71.,far=132.,level=cidade.base(71.)-.1,top=.4145,haze=(.2,.4),woods=.08,villages=.08)
bd.hills('Montemor',[(-40,.0),(-2,.0),(1,.6),(3.4,1.2),(6.,1.3),(8.4,.95),(11,.5),(14,.3),(18,.2),(40,.0)],d=140.,foot=.4175,haze=.28,woods=('5d7a55','8b9a62'),seed=3)
bd.hills('Montachique',[(-40,.0),(4,.2),(8,.5),(11,.9),(13.4,1.3),(16,1.),(19,1.2),(24,1.),(40,.6)],d=190.,foot=.414,haze=.45,seed=6)

# --- Light -----------------------------------------------------------------------------------

group('18  •  Luz')
for u,v,w in ((-14.6,-10.7,0.),(-11.8,-10.7,30.),(-8.6,-10.7,0.),(-5.4,-10.7,30.),(-2.2,-10.7,0.),(2.,-10.9,30.),(7.3,-10.6,0.),(7.3,-5.6,30.),(2.9,-.2,0.),
              (5.4,4.6,24.),(5.4,10.,24.),(6.,14.6,0.),(9.2,17.6,26.),(9.4,-14.3,30.),(17.2,-14.3,0.),(9.6,-20.2,0.),(17.,-20.4,30.),(6.2,-18.4,26.),(22.65,-14.3,26.),(28.95,-14.3,26.),
              (-3.,-20.4,26.),(-9.,-20.4,0.),(12.,-23.2,0.),(24.,-23.,26.),(12.6,.5,0.),(19.6,.4,20.),(27.,.4,20.),(4.,-29.9,26.),(-13.4,-3.4,0.),(-15.6,-9.,26.)):
    candeeiro(no('Candeeiros',u,v,50.),1.6,w)
luzes = M.child(name='Candeeiros')
for a,h,w in ((-62.,4.2,46.),(-16.,4.4,50.),(34.,4.2,40.)):      # floodlights in the lawn round the chancel
    q = radians(a)
    lamp('Cabeceira • foco',luzes.p(3.9*cos(q),3.9*sin(q),.3),w,.3,'ffd09a',luzes.p(1.9*cos(q),1.9*sin(q),h))
lamp('Capela • foco',luzes.p(.4,-6.2,.3),26.,.3,'ffd09a',luzes.p(-1.1,-4.6,3.))
for u in (-12.6,-9.4,-6.2,-3.8):
    luzes.light('Alpendre',(u,-4.2,1.55),9.,.12,'ffc27a')
luzes.light('Sineira',(-10.1,-4.4,6.),10.,.12,'ffc27a',(-10.1,-3.4,7.))
for c,a in ((novo,8.4),(moura,6.3)):
    for x,y in ((.1,.62),(-.62,.0)):
        c.light('Claustro',(x*a,y*a,1.45),18.,.2,'ffc27a')
    c.light('Fonte',(.7,-.9,.6),7.,.12,'ffdca8')
f = no('Memorial',13.2,-6.6,16.)
for u,h,w in ((-1.5,2.2,22.),(1.4,3.2,22.)):
    lamp('Memorial • foco',f.p(u,-1.7,.25),w,.2,'ffd6a4',f.p(.2*u,0.,h))
no('Senhor Roubado',17.4,-4.5).light('Senhor Roubado',(0.,-.2,1.6),14.,.15,'ffc885')
finish()

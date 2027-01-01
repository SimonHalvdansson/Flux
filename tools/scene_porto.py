"""Porto. The Ribeira below the cathedral and the bishops' palace, seen from the quay of Gaia."""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import TreeSpan, aim_camera, color, focus, foliage

pitch, mira = 10.4, 6.3
slope = radians(pitch)
aim_camera(xyz(0.,-focus*cos(slope),mira+focus*sin(slope)),pitch,547.)
sc['orbit_target'] = tuple(xyz(0.,0.,mira))

import backdrop as bd  # reads the camera above
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers

sorte = Random(1894)
douro, gaia = -.4, .45
panes = ('cool','cool','smoke','cool','curtain','smoke','cool','honey','cool','amber','cool')

for name,tone,shade in (
        ('Reboco ocre','edb95c','cf9141'), ('Reboco amarelo','f7d68a','dfb65f'), ('Reboco almagre','bf583f','98402f'),
        ('Reboco rosa','e8ab92','ca8872'), ('Reboco branco','fbf4e6','dfd5c4'), ('Reboco creme','f5e4c4','dac59f'),
        ('Reboco azul','a3bfcd','7c9bad'), ('Reboco verde','b2c2a0','8ea381'), ('Reboco cinza','d0c9be','ada599'),
        ('Cal','fdf8ee','e9e1d2'), ('Granito','a0978c','766e65'), ('Granito claro','cbc1b2','a69b8e'),
        ('Calçada','a69c92','80766d'), ('Rocha','94897a','67703f'), ('Encosta','83915a','5b6c40'),
        ('Calçada clara','d8cfc0','bcb1a1'), ('Basalto escuro','6a6664','55514f'), ('Asfalto','77736f','625e5b'),
        ('Chapa','a9503a','803a2c')):
    surface(name,tone,.78,texture=(shade,(2.3,2.5,1.5),.013))
for name,tone,shade in (('Cantaria','b5aa9b','887e73'), ('Cantaria clara','cdc3b3','a4998a'), ('Muralha','968d81','6d655c')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.6,2.8,3.1),.016)),True)
for name,tone,shade in (('Telha','bd6a3a','85452a'), ('Telha nova','cf8548','9c5a34'), ('Telha velha','a06642','6c452f'),
                        ('Telha clara','c99560','956440'), ('Telha escura','875840','5a3a2c'), ('Ardósia','5d6770','3e474f')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
surface('Zinco','a3adb3',.42,.35,('78848c',(3.,3.,1.1),.008))
surface('Ferro','2c3330',.45,.45)
surface('Gaiola','5c696c',.47,.5,('273037',(7.,9.,6.),.012))
surface('Bronze velho','7a6248',.42,.5,('4a3a2c',(3.,3.,2.),.012))
surface('Carvalho','c17c43',.6,texture=('8d5229',(5.,2.,2.),.01))
surface('Nogueira','854623',.6,texture=('55290f',(4.,4.,.8),.01))
surface('Breu','493023',.62,texture=('2c1a12',(3.,2.,4.),.01))
surface('Vela','fbe9c5',.8,texture=('e2c794',(1.4,1.4,2.),.012))
surface('Aro','6d6a67',.4,.5)
surface('Globo','ffe2ad',.3,glow=5.2)
surface('Esteira','d6ebe7',.51,glow=.11)
surface('Estampa','1e5581',.77,texture=('347694',(3.,4.,4.),.008))
surface('Lampião','ffbc5b',.33,glow=2.8)
surface('Balão • cereja','f13a24',.44,glow=.72)
surface('Balão • limão','ffc12f',.44,glow=1.36)
surface('Balão • mar','26b5bc',.44,glow=.66)
rebocos = ('Reboco ocre','Reboco amarelo','Reboco almagre','Reboco rosa','Reboco branco','Reboco creme','Reboco azul',
           'Reboco branco','Reboco verde','Reboco cinza')
telhas = ('Telha','Telha nova','Telha velha','Telha','Telha clara','Telha escura')


def azulejo(name, tone, shade, figure, size=.17):
    """A tiled house front. Small diamonds repeat over the whole wall."""
    nt = surface(name,tone,.32,texture=(shade,(1.9,2.1,1.7),.004)).node_tree
    add, link = nt.nodes.new, nt.links.new
    split, along, uv = add('ShaderNodeSeparateXYZ'), add('ShaderNodeMath'), add('ShaderNodeCombineXYZ')
    link(nt.nodes['Texture Coordinate'].outputs['Object'],split.inputs[0])
    link(split.outputs[0],along.inputs[0])
    link(split.outputs[1],along.inputs[1])
    link(along.outputs[0],uv.inputs[0])
    link(split.outputs[2],uv.inputs[1])
    uv.inputs[2].default_value = .31
    turn, check, mix = add('ShaderNodeVectorRotate'), add('ShaderNodeTexChecker'), add('ShaderNodeMixRGB')
    turn.rotation_type, turn.inputs['Angle'].default_value = 'Z_AXIS', pi/4
    check.inputs['Scale'].default_value = 1/size
    link(uv.outputs[0],turn.inputs['Vector'])
    link(turn.outputs[0],check.inputs['Vector'])
    shader = nt.nodes['Principled BSDF']
    link(check.outputs['Fac'],mix.inputs[0])
    link(shader.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = color(figure)
    link(mix.outputs[0],shader.inputs['Base Color'])


azulejo('Azulejo azul','dfe7ea','c3d2da','8fb0c6')
azulejo('Azulejo cobalto','a9c0d2','8ba8bf','5f86a8')
azulejo('Azulejo verde','cfdcc4','aec3a3','86a888')
azulejo('Azulejo mel','f2dfae','dcc286','d9ac5c')
azulejo('Azulejo grená','d9a393','c18673','a95f50')
azulejos = ('Azulejo azul','Azulejo cobalto','Azulejo verde','Azulejo mel','Azulejo grená')


def canudo(name, tone, shade, axis):
    """Roman tiles for the large roofs in front. The ribs run down the slope."""
    nt = city_bond(surface(name,tone,.74,texture=(shade,(1.2,1.4,2.1),.02)),course=.16).node_tree
    wave, curve, mix, bump = (nt.nodes.new('ShaderNode'+k) for k in ('TexWave','MapRange','MixRGB','Bump'))
    wave.bands_direction, wave.inputs['Scale'].default_value = axis, 2.3
    shader, link = nt.nodes['Principled BSDF'], nt.links.new
    link(nt.nodes['Texture Coordinate'].outputs['Object'],wave.inputs['Vector'])
    link(wave.outputs['Fac'],curve.inputs[0])
    curve.inputs['To Min'].default_value = .42 if axis == 'X' else .7
    mix.blend_type, mix.inputs[0].default_value = 'MULTIPLY', .8
    link(shader.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(curve.outputs[0],mix.inputs[2])
    link(mix.outputs[0],shader.inputs['Base Color'])
    bump.inputs['Distance'].default_value, bump.inputs['Strength'].default_value = .035, .7
    link(wave.outputs['Fac'],bump.inputs['Height'])
    link(shader.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],shader.inputs['Normal'])


for name,tone,shade in (('Canudo','b8683a','7f432a'), ('Canudo novo','c97e46','96573a'), ('Canudo velho','9c6242','66432f'),
                        ('Canudo claro','c2905c','8d6340'), ('Canudo escuro','83563f','563829')):
    for style,axis in (('frente','Y'),('duas','X')):
        canudo(name+' • '+style,tone,shade,axis)


class Plot(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Plot) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def suave(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def linha(points, t):
    """Height at t of a line through the points. It is level beyond both ends."""
    if t <= points[0][0]:
        return points[0][1]
    for (a,p),(b,q) in zip(points,points[1:]):
        if t < b:
            return p+(q-p)*(t-a)/(b-a)
    return points[-1][1]


def slab(b, low, m, t=.05):
    """A sloping board over four corners: left and right of the near edge, then of the far edge."""
    b.add([*low,*((u,v,w+t) for u,v,w in low)],
          ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),m)


def quad(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


# The right bank of the Douro. It bends away towards the sea at the left edge.
margem = ((-60.,190.),(-40.,120.),(-31.,84.),(-27.4,60.),(-25.4,44.),(-23.7,31.),(-21.2,18.5),(-18.,9.),(-14.5,3.6),(-10.5,1.),
          (-6.,0.),(8.,0.),(14.,.6),(20.,1.6),(30.,4.),(60.,14.))
# The left bank, with the cliff of the Serra do Pilar coming close below the bridge.
outra = ((-60.,-44.),(-20.,-36.),(-6.,-34.),(6.,-32.6),(13.,-28.),(18.,-20.),(21.5,-13.6),(26.,-9.),(40.,-3.))
# Sections of the hillside from the quay inland: Miragaia, São Francisco, the Vitória, the valley, the
# Barredo, the rock of the Sé, the Guindais.
encosta = (
    (-34.,((0.,.5),(4.2,.5),(4.5,.95),(40.,.95))),
    (-20.,((0.,.5),(4.2,.5),(4.5,.95),(40.,.95))),
    (-13.,((0.,.5),(3.,.55),(6.,1.1),(10.,1.8),(14.,2.2),(30.,1.9))),
    (-9.,((0.,.5),(2.6,.5),(2.9,1.2),(6.,1.7),(9.5,2.4),(13.,3.),(22.,3.2),(28.,2.7),(34.,2.1))),
    (-6.,((0.,.5),(2.6,.5),(2.9,1.2),(6.,1.8),(9.5,2.5),(13.,3.1),(20.,3.4),(28.,2.9),(34.,2.1))),
    (-4.7,((0.,.5),(6.6,.55),(10.,1.),(16.,1.4),(22.,1.7),(30.,2.),(40.,2.))),
    (-2.3,((0.,.5),(6.6,.55),(10.,1.),(16.,1.4),(22.,1.7),(30.,2.),(40.,2.))),
    (-.6,((0.,.5),(3.,.5),(6.,1.3),(9.,2.1),(12.,2.7),(15.,3.6),(19.,4.7),(28.,4.7),(34.,2.3))),
    (2.4,((0.,.5),(3.,.5),(6.,1.4),(9.2,2.4),(11.6,3.1),(12.7,4.7),(14.,5.),(28.,5.),(35.,2.3))),
    (7.6,((0.,.5),(3.,.5),(6.,1.4),(8.6,2.4),(10.4,3.),(11.6,4.8),(13.,5.),(20.,4.4),(34.,2.3))),
    (12.5,((0.,.5),(3.,.55),(6.,1.4),(8.4,3.2),(9.6,4.5),(13.,4.5),(20.,3.),(30.,2.2))),
    (17.5,((0.,.5),(2.4,.6),(3.8,2.),(6.4,3.6),(9.,4.),(13.,3.7),(20.,2.5),(30.,2.1))),
    (40.,((0.,.5),(2.4,.6),(3.8,1.8),(6.4,3.),(9.,3.4),(13.,3.2),(20.,2.4),(30.,2.1))))

cidade = bd.City('Porto',1123,near=30.,far=104.,top=.424,level=2.4,turn=.32,shrink=.38,cell=(7.6,5.8),storey=.58,
                 pitch=.4,street=.5,haze=(.05,.55),paint=60.,start=8.)


curvas = [sum(linha(margem,.1*k-64.+.45*i) for i in range(-2,3))/5 for k in range(1281)]


def cais(x):
    """The edge of the quay, as d."""
    k = min(1279.,max(0.,(x+64.)*10))
    i = int(k)
    return curvas[i]+(curvas[i+1]-curvas[i])*(k-i)


def recuo(x, d):
    """Distance from the edge of the quay, positive on land."""
    return (d-cais(x))/hypot(1.,5*(cais(x+.1)-cais(x-.1)))


def terra(x, d):
    e = recuo(x,d)
    i = next((i for i in range(1,len(encosta)-1) if x < encosta[i][0]),len(encosta)-1)
    (a,p), (b,q) = encosta[i-1], encosta[i]
    t = suave((x-a)/(b-a))
    z, t = linha(p,e)*(1-t)+linha(q,e)*t, suave((d-27.)/17.)
    return z+(cidade.base(d)-z)*t


def rua(d):
    """Middle of the Rua de São João, which climbs from the square to the city hall."""
    return linha(((6.,-3.15),(16.,-3.7),(30.,-4.),(46.,-4.1),(62.,-4.2)),d)


cidade.ground = terra
livre = cidade.plots


group('09  •  Douro')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .024
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .1
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('1d4a55'), color('4d8791')


def vaga(x, d, z=douro):
    t = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    return xyz(x,d,z+.013*cos(1.7*d-.5*x+t)+.007*sin(4.1*d+1.3*x+.6*t)+.004*sin(6.2*d-2.3*x))


grid_mesh('Douro',150,190,lambda i,j: vaga(.42*(i-75),-37.+.21*j),'Fjord')


curso = [2.9+57.2*(j/110)**1.3 for j in range(111)]
foz = [next(x for x in (-9.-.25*k for k in range(150)) if cais(x) > d-1.)+1. for d in curso]


def curva(i, j):
    """The reach that turns towards Massarelos and slips under the edge of the sea."""
    d = curso[j]
    x0, x1 = -34.-.1*d, foz[j]
    return vaga(x0+(x1-x0)*i/40,d,douro-.95*suave((d-44.)/16.))


grid_mesh('Douro • Massarelos',40,110,curva,'Fjord')

group('10  •  Encosta')
xs = [-31.+.5*i for i in range(133)]
passo = [0.,.4,.9,1.6,2.3,2.6,2.9,3.4,4.2,4.5,5.2,6.,7.]+[8.+.6*i for i in range(48)]


def solo(i, j):
    x = xs[i]
    k = hypot(1.,5*(cais(x+.1)-cais(x-.1)))
    d = min(60.,cais(x)+passo[j]*k)
    return xyz(x,d,terra(x,d)-.03)


ob = grid_mesh('Road bed',len(xs)-1,len(passo)-1,solo,'Calçada')
ob.data.materials.append(material('Rocha'))
ob.data.materials.append(material('Muralha'))
ob.data.materials.append(material('Encosta'))
for face in ob.data.polygons:
    if face.normal.z < .84:
        face.material_index = 1 if face.index%(len(passo)-1) > 9 else 2
    elif face.index//(len(passo)-1) < 29 and face.index%(len(passo)-1) > 11:
        face.material_index = 3
p = city_parts()
beira = [x for x in (-31.+.25*i for i in range(265)) if cais(x) < 60.]
secs = []
for x in beira:
    d, z = cais(x), terra(x,cais(x))
    k = 5*(cais(x+.1)-cais(x-.1))
    a, b = -k/hypot(1.,k), 1/hypot(1.,k)
    secs.append([(x+a*e,d+b*e,z+h) for e,h in ((0.,-2.1),(0.,-.03),(-.07,-.03),(-.07,.06),(.24,.06),(.24,-2.1))])
for a,b in zip(secs,secs[1:]):
    p.face([a[0],b[0],b[1],a[1]],'Cantaria')
    for i in (1,2,3,4):
        p.face([a[i],b[i],b[i+1],a[i+1]],'Granito claro')
p.draw('Quay coping',0,0,0)


group('11  •  Casario da Ribeira')


def moldura(f, u, y, z, w, h, k, out, m):
    """A stone surround that stands out from the wall and shades the window in it."""
    ring = [(-w/2-k,-k),(w/2+k,-k),(w/2+k,h+k),(-w/2-k,h+k)], [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]
    vs = [(u+a,y-o,z+b) for o,r in ((out,0),(out,1),(0.,0),(0.,1)) for a,b in ring[r]]
    fs = []
    for i in range(4):
        j = (i+1)%4
        fs += [(i,j,4+j,4+i),(8+i,8+j,j,i),(4+i,4+j,12+j,12+i)]
    f.add(vs,fs,m)


def janela(f, u, y, z, w, h, trim, detail=2, sash='joinery', glass=None):
    """A sash window in the wall v = y."""
    glass = glass or sorte.choice(panes)
    if detail < 2:
        quad(f,u,y-.014,z-.04,w+.09,h+.08,trim)
        quad(f,u,y-.024,z,w,h,glass)
        if detail:
            quad(f,u,y-.03,z,.022,h,sash)
        return
    moldura(f,u,y,z,w,h,.045,.045,trim)
    quad(f,u,y-.01,z,w,h,glass)
    for a in (-w/2+.012,0.,w/2-.012):
        quad(f,u+a,y-.018,z,.022,h,sash)
    for b in (.012,.36*h,.68*h,h-.012):
        quad(f,u,y-.02,z+b-.01,w,.02,sash)


def varanda(f, u, y, z, w, reach=.16, h=.24, stone='Granito claro'):
    """An iron balcony on a thin stone slab."""
    f.block(u,y-reach/2,z-.02,w,reach,.04,stone)
    f.block(u,y-reach+.012,z+h,w,.022,.022,'Ferro')
    n = max(4,round(w/.075))
    for i in range(n+1):
        quad(f,u+(i/n-.5)*(w-.02),y-reach+.012,z,.013,h,'Ferro')
    for s in (-1,1):
        f.block(u+s*(w/2-.011),y-reach/2,z+h,.022,reach,.022,'Ferro')


panos = ('fbf6ec','f7f0e2','e9c9b8','c9574a','8fb0c9','f0d9a0','fbf6ec','6f8fa8','d9e2dc')


def roupa(f, u, y, z, w):
    """Washing on a line below a window."""
    quad(f,u,y-.004,z,w,.008,'reveal')
    a = -w/2
    while a < w/2-.06:
        k, h = sorte.uniform(.06,.13), sorte.uniform(.11,.23)
        f.face([(u+a,y,z),(u+a+.01,y-.015,z-h),(u+a+k-.01,y-.02,z-h*sorte.uniform(.92,1.)),(u+a+k,y,z)][::-1],sorte.choice(panos))
        a += k+sorte.uniform(.012,.05)


def telhado(q, w, l, z, rise, m, style='quatro', o=.07, wall=None, top=None, cume='Telha clara'):
    """Tiles over a plan of w x l whose front is at v = 0. The gables start at the top of the walls."""
    a, b, top = w/2+o, l/2+o, z if top is None else top
    if style == 'duas':
        for s in (-1,1):
            near, far = ((l/2-b,z),(l/2,z+rise)) if s < 0 else ((l/2,z+rise),(l/2+b,z))
            slab(q,[(u,v,h-.03) for v,h in (near,far) for u in (-a,a)],m,.055)
        for u in (-w/2,w/2):
            q.face([(u,0,top),(u,l,top),(u,l/2,z+rise-.03)],wall)
        q.block(0,l/2,z+rise+.03,2*a,.08,.045,cume)
        return
    if style == 'frente':
        for s in (-1,1):
            low = [(s*a,z),(0.,z+rise)]
            pts = [(u,v,h-.03) for v in (-o,l+o) for u,h in (low if s < 0 else low[::-1])]
            slab(q,pts,m,.055)
        for v in (0.,l):
            q.face([(-w/2,v,top),(w/2,v,top),(0,v,z+rise-.03)],wall)
        q.block(0,l/2,z+rise+.03,.08,l+2*o,.045,cume)
        return
    e, g = (a-.82*b,.01) if w >= l else (.01,b-.82*a)
    base = [(-a,l/2-b),(a,l/2-b),(a,l/2+b),(-a,l/2+b)]
    rings(q,[[(u,v,z-.05) for u,v in base],[(u,v,z) for u,v in base],
             [(-e,l/2-g,z+rise),(e,l/2-g,z+rise),(e,l/2+g,z+rise),(-e,l/2+g,z+rise)]],m)
    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
        q.tube((i*a,l/2+j*b,z+.01),(i*e,l/2+j*g,z+rise),.026,cume,n=5)
    q.tube((-e,l/2-g,z+rise),(e,l/2+g,z+rise),.032,cume,n=5)


def claraboia(q, u, v, z, r=.17):
    """A glazed lantern over the stairwell. It glows at night."""
    lathe(q,u,v,[(z-.2,r*1.05),(z+.06,r*1.05)],'Zinco',8,pi/8)
    lathe(q,u,v,[(z+.06,r),(z+.17,r)],'honey',8,pi/8)
    lathe(q,u,v,[(z+.17,r*1.12),(z+.2,r*1.1),(z+.33,.02)],'cool',8,pi/8)


def chamine(q, u, v, z0, z1, w=.17):
    q.block(u,v,(z0+z1)/2,w,w*1.7,z1-z0,sorte.choice(('Reboco branco','Reboco cinza','Granito claro','Telha velha')))
    q.block(u,v,z1,w*1.3,w*2.,.04,'Granito claro')
    for s in (-1,1):
        q.block(u,v+s*.06,z1+.06,.07,.07,.1,'Telha velha')


def arcada(f, y, w, h, n, m='Cantaria'):
    """Granite arches on the ground floor with lit taverns behind them."""
    quad(f,0,y-.05,-.6,w,h+.6,m)
    f.block(0,y-.05,h-.02,w+.03,.16,.07,'Granito claro')
    t = w/n
    for i in range(n):
        u, r = (i+.5)*t-w/2, .33*t
        arch(f,u,y-.062,.02,2*r,.82*h,min(r,.4*h),sorte.choice(('honey','amber','smoke','honey','cool')),10)
        archivolt(f,u,y-.1,.02+.82*h-min(r,.4*h),r,min(r,.4*h),.06,.06,'Granito claro',10)
        for s in (-1,1):
            f.block(u+s*(r+.03),y-.07,(.82*h-min(r,.4*h))/2,.06,.06,.82*h-min(r,.4*h),'Granito claro')


floreiras = []


def casa(p, x, d, z, w, l, floors, turn=0., *, s=.56, wall='Reboco ocre', roof='Telha', trim='Granito claro',
         style='quatro', shop='porta', bays=2, balcony=0, attic=None, detail=2, wash=0., lantern=False):
    """A town house on a narrow plot. (x, d, z) is the middle of its front at street level."""
    q = Plot(p,x,d,z,turn)
    h, first = floors*s+.08, s+.08
    q.block(0,l/2,(h-1.)/2,w,l,h+1.,wall)
    for a in (-1,1):
        q.block(a*(w/2-.035),0.,(h+first)/2,.07,.035,h-first,trim)
    if shop == 'arcada':
        arcada(q,0.,w,first,max(1,round(w/.62)))
    else:
        quad(q,0,-.012,-.6,w,first+.6,'Cantaria' if shop == 'porta' else trim)
        for i in range(bays):
            u = ((i+.5)/bays-.5)*w
            k = .56*w/bays
            quad(q,u,-.022,.0,k+.09,.84*first,'Granito claro' if shop == 'porta' else 'Granito')
            quad(q,u,-.03,.0,k,.78*first,sorte.choice(('Nogueira','honey','amber','bottle','smoke','Nogueira','cool')))
        q.block(0,-.03,first-.02,w+.02,.07,.05,'Granito claro')
    k = min(.56*w/bays,.34)
    for j in range(1,floors):
        for i in range(bays):
            u = ((i+.5)/bays-.5)*w*.95
            janela(q,u,0.,j*s+.08+(.04 if balcony >= j else .13),k,.4 if balcony >= j else .33,trim,detail)
            if detail > 1 and balcony >= j and balcony%2 == 0:
                varanda(q,u,0.,j*s+.09,k+.17)
                if sorte.random() < .3:
                    floreiras.append((q.point(u,-.19,j*s+.27),turn,k+.1))
            if wash and sorte.random() < wash:
                roupa(q,u,-.2 if balcony >= j else -.07,j*s+.08,k+.12)
        if detail > 1 and balcony >= j and balcony%2:
            varanda(q,0,0.,j*s+.09,.93*w)
            if sorte.random() < .4:
                floreiras.append((q.point(sorte.uniform(-.2,.2)*w,-.19,j*s+.27),turn,.5*w))
    q.block(0,-.03,h-.05,w+.02,.12,.07,trim)
    q.block(0,-.06,h-.005,w+.03,.18,.045,trim)
    top, a, b = h, w, l
    if attic:
        b, e = l-.34, .46
        r = Plot(q,0,.3)
        r.block(0,b/2,h+e/2,w-.06,b,e,attic)
        for i in range(bays):
            janela(r,((i+.5)/bays-.5)*w*.9,0.,h+.1,k,.27,'joinery',min(detail,1))
        varanda(q,0,.02,h+.02,.96*w,.05,.2)
        top += e
        telhado(r,w-.06,b,top,min(.42,.34*min(w,b)),roof,'quatro',.06)
    else:
        rise = .27*l if style == 'duas' else .3*w if style == 'frente' else .36*min(w,l)
        telhado(q,w,l,h+.02,rise,roof,style,.07 if style != 'frente' else .05,wall,h)
        top += .6*rise
    if lantern:
        claraboia(q,sorte.uniform(-.1,.1)*w,.55*l,top+(.22 if attic else .3))
    for i in range(sorte.choice((1,1,2))):
        chamine(q,(.36 if i else -.36)*w,l*sorte.uniform(.45,.8),h,h+sorte.uniform(.62,.95)+(.4 if attic else 0.))
    return q


def paralela(x0, x1, e):
    """Points of a street e metres inland from the edge of the quay, from left to right."""
    out = []
    for i in range(41):
        x = x0+(x1-x0)*i/40
        k = 5*(cais(x+.1)-cais(x-.1))
        out.append((x-e*k/hypot(1.,k),cais(x)+e/hypot(1.,k)))
    return out


def sitio(x, e, turn=0.):
    """A place e metres inland, square to the river there apart from an extra turn."""
    k = 5*(cais(x+.1)-cais(x-.1))
    return x-e*k/hypot(1.,k),cais(x)+e/hypot(1.,k),atan2(k,1.)+turn


def fila(name, seed, points, *, floors=(3,4,5), w=(1.12,1.55), l=(2.1,2.5), detail=2, arcade=0., wash=.12, tiles=.3,
         attics=.25, sway=.05, step=.12, s=(.58,.65), shops='porta', gaps=0.):
    """Houses side by side. Their fronts follow the points, which run from left to right."""
    r, p = Random(seed), city_parts()
    run = [0.]
    for (x,d),(u,v) in zip(points,points[1:]):
        run.append(run[-1]+hypot(u-x,v-d))
    xs, ds = list(zip(run,(q[0] for q in points))), list(zip(run,(q[1] for q in points)))
    at, last = 0., None
    k, m = r.uniform(*w), r.uniform(*l)
    while at+k < run[-1]+.25:
        a, b, c, e = linha(xs,at), linha(ds,at), linha(xs,at+k), linha(ds,at+k)
        t = atan2(e-b,c-a)
        x, d = (a+c)/2-r.uniform(-step,step)*sin(t), (b+e)/2+r.uniform(-step,step)*cos(t)
        i, j = x-sin(t)*m/2, d+cos(t)*m/2
        if abs(x-rua(d)) < .7+k/2 and d > 5 or abs(x) > cidade.lens.reach(d)+1. or not livre.fits(i,j,.9*k,.84*m,t):
            at += .2
            continue
        livre.reserve(i,j,k,m,t,fixed=True)
        at += k
        t += r.uniform(-sway,sway)
        z = min(terra(x+u*cos(t),d+u*sin(t)) for u in (-k/2,0.,k/2))
        while True:
            wall = r.choice(azulejos if r.random() < tiles else rebocos)
            if wall != last:
                break
        last = wall
        casa(p,x,d,z,k+.01,m,r.choice(floors),t,s=r.uniform(*s),wall=wall,roof=r.choice(telhas),
             trim=r.choice(('Granito claro','Granito claro','Granito','Cal')),
             style=r.choice(('quatro','duas','quatro','duas','frente')),
             shop='arcada' if r.random() < arcade else shops,bays=3 if k > 1.4 else 2,
             balcony=r.choice((0,1,2,2,3,4)),
             attic=r.choice(('Ardósia','Zinco','Chapa','Reboco branco')) if r.random() < attics else None,
             detail=detail,wash=wash,lantern=r.random() < .34)
        if r.random() < gaps:
            at += r.uniform(.6,1.4)
        k, m = r.uniform(*w), r.uniform(*l)
    p.draw(name,0,0,0)


group('12  •  Paço Episcopal')
paco, se, grilos, clerigos = (3.75,14.2,-.17), (-.75,22.6,-.72), (-.35,10.6,-.36), (-5.75,29.5,-.3)
ponte = 7.6,12.4,-1.047


def assento(at, w, l, low=0.):
    """Ground level for a monument, with its plot kept free. Returns its local axes."""
    x, d, turn = at
    livre.reserve(x-sin(turn)*l/2,d+cos(turn)*l/2,w,l,turn,fixed=True)
    return x, d, terra(x,d)+low, turn


p = city_parts()
q = Plot(p,*assento(paco,5.6,4.8))
W, L = 5.3, 4.5
q.block(0,L/2,1.,W,L,4.72,'Cal')
q.block(0,L/2,-.45,W+.1,L+.1,1.9,'Cantaria')
q.block(0,L/2,.52,W+.16,L+.16,.08,'Granito claro')
for u in (-2.59,-.66,.66,2.59):
    q.block(u,-.02,1.94,.15,.1,2.8,'Granito claro')
for z in (1.52,2.52):
    q.block(0,-.01,z,W+.02,.07,.07,'Granito claro')
frieze(q,0,L/2,[(3.3,W+.04,L+.04),(3.36,W+.16,L+.16),(3.44,W+.24,L+.24),(3.5,W+.3,L+.3)],'Granito claro')
colunas = [s*(.92+.41*i) for s in (-1,1) for i in range(4)]
for u in colunas:
    janela(q,u,0.,.78,.21,.46,'Granito claro',2)
    janela(q,u,0.,1.72,.21,.56,'Granito claro',2)
    polygon(q,[(u-.18,2.34),(u+.18,2.34),(u,2.45)],-.06,.06,'Granito claro')
    janela(q,u,0.,2.68,.21,.4,'Granito claro',2)
    quad(q,u,-.062,.02,.19,.24,'smoke')
# The portal rises through both floors and ends in the arms of the bishop above the eaves.
for s in (-1,1):
    q.block(s*.36,-.07,.98,.13,.16,.92,'Granito claro')
    q.block(s*.34,-.05,2.0,.1,.12,.86,'Granito claro')
    janela(q,s*.5,0.,2.72,.15,.36,'Granito claro',1)
arch(q,0,-.064,.0,.46,1.32,.23,'Nogueira',10)
archivolt(q,0,-.12,1.09,.23,.23,.09,.1,'Granito claro',10)
varanda(q,0,-.04,1.55,1.05,.2,.24)
janela(q,0,-.02,1.62,.34,.68,'Granito claro',2,glass='honey')
polygon(q,[(-.5,2.46),(.5,2.46),(.3,2.62),(0,2.7),(-.3,2.62)],-.12,.12,'Granito claro')
janela(q,0,0.,2.8,.24,.3,'Granito claro',2)
polygon(q,[(-.62,3.5),(.62,3.5),(.42,3.72),(.2,3.8),(0,3.98),(-.2,3.8),(-.42,3.72)],-.06,.2,'Granito claro')
lathe(q,0,-.09,[(3.62,.03),(3.7,.12),(3.8,.12),(3.88,.03)],'Cal',8)
o = .16
fora = [(-W/2-o,-o),(W/2+o,-o),(W/2+o,L+o),(-W/2-o,L+o)]
def anel(i, z):
    return [(-W/2+i,i,z),(W/2-i,i,z),(W/2-i,L-i,z),(-W/2+i,L-i,z)]
rings(q,[[(u,v,3.48) for u,v in fora],[(u,v,3.53) for u,v in fora],anel(.95,4.06),anel(1.75,3.6)],'Telha',False)
for u in (-1.7,1.55):
    chamine(q,u,1.05,3.8,4.5,.2)
for u in (-.95,.9):
    lathe(q,u,.52,[(3.72,.16),(3.98,.16)],'Cal',4,pi/4)
    lathe(q,u,.52,[(3.98,.2),(4.18,.01)],'Telha nova',4,pi/4)
p.draw('Paço Episcopal',0,0,0)


group('13  •  Sé do Porto')


def ameias(q, a, b, z, m='Cantaria', k=.13, h=.17, deep=.12):
    """Battlements from a to b on plan."""
    n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/(2*k)))
    t = atan2(b[1]-a[1],b[0]-a[0])
    f = Plot(q,*a,z,t)
    long = hypot(b[0]-a[0],b[1]-a[1])
    f.block(long/2,0,.03,long,deep,.1,m)
    for i in range(n):
        f.block((i+.5)*long/n,0,.08+h/2,k,deep,h,m)


def cupula(q, u, v, z, r, m, h=1., finial='Ferro'):
    lathe(q,u,v,[(z,r*1.1),(z+.05,r*1.1),(z+.05,r*.92)]+[(z+.05+.95*h*r*sin(a),r*.92*cos(a)) for a in (.3,.6,.9,1.2)]
          +[(z+.05+h*r,.12*r),(z+.05+1.35*h*r,.1*r),(z+.05+1.5*h*r,.02*r)],m,12)
    q.vertical(u,v,z+1.4*h*r,z+2.1*h*r+.05,.012,finial,n=4)
    q.block(u,v,z+1.85*h*r+.05,.09,.012,.016,finial)


def torre(q, u, w, z1, m='Cantaria'):
    """A west tower: buttressed corners, two belfry arches to a side, a balustrade and a small dome."""
    v = w/2
    q.block(u,v,(z1-1.)/2,w,w,z1+1.,m)
    for a in (-1,1):
        for b in (-1,1):
            q.block(u+a*(w/2-.09),v+b*(w/2-.09),(z1-1.)/2-.05,.26,.26,z1+.9,m)
    for z in (1.28,2.35,z1-.06):
        q.block(u,v,z,w+.14,w+.14,.08,'Granito claro')
    for k in range(4):
        f = Plot(q,u,v,0.,k*pi/2)
        for a in (-.17,.17):
            arch(f,a,-w/2-.012,2.5,.2,.64,.1,'smoke',6)
            archivolt(f,a,-w/2-.03,3.04,.1,.1,.03,.03,'Granito claro',6)
        arch(f,0,-w/2-.012,1.55,.16,.5,.08,'cool',6)
        ameias(f,(.015-w/2,.045-w/2),(w/2-.015,.045-w/2),z1,'Granito claro',.055,.14,.06)
        lathe(f,-w/2+.04,-w/2+.04,[(z1,.08),(z1+.26,.06),(z1+.3,.09),(z1+.5,.01)],'Granito claro',6)
    lathe(q,u,v,[(z1-.02,.36*w),(z1+.16,.36*w)],'Granito claro',8,pi/8)
    cupula(q,u,v,z1+.14,.36*w,'Granito claro',1.05)


p = city_parts()
q = Plot(p,*assento(se,3.7,7.4))
for s in (-1,1):
    torre(q,s*1.2,1.08,3.5)
q.block(0,.42,1.1,1.4,.7,4.2,'Cantaria')
archivolt(q,0,-.0,2.28,.52,.52,.12,.16,'Granito claro',12)
disco = [(.5*cos(i*pi/12),2.28+.5*sin(i*pi/12)) for i in range(24)]
q.face([(u,.06,w) for u,w in disco],'Muralha')
q.face([(.8*u,.05,2.28+.8*(w-2.28)) for u,w in disco],'honey')
for i in range(6):
    a = i*pi/6
    q.tube((-.4*cos(a),.035,2.28-.4*sin(a)),(.4*cos(a),.035,2.28+.4*sin(a)),.016,'Granito claro',n=4)
ameias(q,(-.68,.1),(.68,.1),3.2,'Cantaria')
# The baroque porch in front of the Romanesque wall.
for s in (-1,1):
    for u in (.34,.5):
        q.vertical(s*u,-.1,0.,1.02,.045,'Granito claro',.04,8)
    q.block(s*.42,-.06,.06,.36,.26,.14,'Granito claro')
q.block(0,-.05,1.08,1.24,.26,.12,'Granito claro')
arch(q,0,.056,.0,.5,.98,.25,'Nogueira',8)
polygon(q,[(-.6,1.14),(.6,1.14),(.44,1.32),(.2,1.38),(0,1.58),(-.2,1.38),(-.44,1.32)],-.14,.2,'Granito claro')
arch(q,0,-.15,1.18,.16,.24,.08,'smoke',6)
q.block(0,3.6,.85,2.5,5.2,3.7,'Cantaria')
for s in (-1,1):
    ameias(q,(s*1.2,1.1),(s*1.2,6.1),2.7)
    f = Plot(q,0,0,0.,s*pi/2)
    for i in range(5):
        v = 1.5+.95*i
        if i != 3:
            arch(f,s*v,-1.262,1.6,.2,.74,.1,'smoke',6)
        q.block(s*1.32,v+.47,.7,.2,.2,3.4,'Cantaria')
slab(q,[(-1.16,1.1,2.66),(0.,1.1,3.02),(-1.16,6.1,2.66),(0.,6.1,3.02)],'Telha velha',.03)
slab(q,[(0.,1.1,3.02),(1.16,1.1,2.66),(0.,6.1,3.02),(1.16,6.1,2.66)],'Telha velha',.03)
q.block(0,4.35,.85,4.1,1.3,3.7,'Cantaria')
for s in (-1,1):
    ameias(q,(s*2.,3.76),(s*2.,4.94),2.7)
    ameias(q,(s*1.2,3.72),(s*2.05,3.72),2.7)
    f = Plot(q,0,4.35,0.,s*pi/2)
    arch(f,0,-2.062,1.2,.4,1.1,.2,'honey',8)
    archivolt(f,0,-2.09,2.1,.2,.2,.05,.04,'Granito claro',8)
q.block(0,4.35,3.05,1.3,1.3,1.3,'Cantaria')
for k in range(4):
    f = Plot(q,0,4.35,0.,k*pi/2)
    for a in (-.22,.22):
        arch(f,a,-.662,3.08,.17,.4,.08,'cool',6)
    ameias(f,(-.65,-.6),(.65,-.6),3.7)
q.block(0,6.5,.8,2.,1.6,3.6,'Reboco branco')
telhado(Plot(q,0,5.7),2.,1.6,2.6,.5,'Telha')
p.draw('Sé do Porto',0,0,0)
livre.reserve(-.9,20.,3.9,5.4,0.,fixed=True)
livre.reserve(4.1,13.2,6.4,2.,-.1,fixed=True)
p = city_parts()
q = Plot(p,-1.05,19.4,4.73)
for i in range(3):
    lathe(q,0,0,[(.05*i,.34-.08*i),(.05+.05*i,.34-.08*i)],'Granito claro',8)
rings(q,[[(.05*cos(a+z*3.)*(1.2 if k%2 else 1.),.05*sin(a+z*3.)*(1.2 if k%2 else 1.),z) for k,a in enumerate(j*pi/4 for j in range(8))]
         for z in (.15+.08*i for i in range(14))],'Granito claro')
lathe(q,0,0,[(1.2,.11),(1.26,.11),(1.32,.06),(1.42,.08),(1.52,.01)],'Granito claro',8)
p.draw('Pelourinho',0,0,0)


def terreiro(p, plan, z0, z1, m, guard=()):
    """A walled terrace over a plan given counterclockwise. guard lists the edges with a balustrade."""
    rings(p,[[(x,d,z) for x,d in plan] for z in (z0,z1)],m)
    for i in guard:
        (a,b), (c,e) = plan[i], plan[(i+1)%len(plan)]
        t, long = atan2(e-b,c-a), hypot(c-a,e-b)
        f = Plot(p,a,b,z1,t)
        f.block(long/2,.05,-.02,long+.06,.2,.08,'Granito claro')
        f.block(long/2,.06,.27,long+.04,.13,.06,'Granito claro')
        n = round(long/.12)
        for k in range(n+1):
            if k%8:
                f.vertical(k*long/n,.06,.02,.25,.026,'Granito claro',.02,5)
            else:
                f.block(k*long/n,.06,.17,.11,.12,.34,'Granito claro')


p = city_parts()
terreiro(p,((-3.05,23.9),(-2.75,19.9),(-1.95,17.4),(.7,16.3),(1.,19.5),(.4,22.6),(-1.4,24.6)),1.2,4.73,'Muralha',(0,1,2))
terreiro(p,((.9,13.1),(4.,12.35),(7.3,12.1),(7.3,14.2),(.9,14.4)),2.4,5.01,'Muralha',(0,1))
p.draw('Terreiro da Sé',0,0,0)


group('14  •  Igreja dos Grilos')
p = city_parts()
q = Plot(p,*assento(grilos,2.5,4.4))
q.block(0,.24,1.1,1.34,.5,3.2,'Cantaria')
q.block(0,2.3,.8,1.7,4.,2.6,'Reboco branco')
telhado(Plot(q,0,.4),1.7,3.9,2.1,.5,'Telha velha','frente',wall='Reboco branco')
for u in (-.6,-.26,.26,.6):
    q.block(u,-.03,.9,.11,.08,1.6,'Granito claro')
    q.block(u,-.03,2.2,.1,.08,.72,'Granito claro')
for z,k in ((1.7,.1),(1.8,.18),(2.58,.12)):
    q.block(0,.2,z,1.36+k,.56+k/2,.08,'Granito claro')
arch(q,0,-.014,0.,.32,.86,.16,'Nogueira',8)
polygon(q,[(-.26,.94),(.26,.94),(0,1.1)],-.06,.06,'Granito claro')
for u in (-.43,.43):
    arch(q,u,-.014,.3,.14,.42,.07,'smoke',6)
janela(q,0,-.014,1.96,.3,.46,'Granito claro',2,glass='honey')
for u in (-.43,.43):
    janela(q,u,0.,2.0,.14,.36,'Granito claro',1)
polygon(q,[(-.7,2.62),(.7,2.62),(.36,2.86),(.18,3.06),(0,3.16),(-.18,3.06),(-.36,2.86)],-.02,.28,'Granito claro')
for s in (-1,1):
    u = s*.95
    q.block(u,.6,1.,.56,.56,3.,'Cantaria')
    for z in (1.7,2.46):
        q.block(u,.6,z,.66,.66,.07,'Granito claro')
    lathe(q,u,.6,[(2.5,.36),(2.96,.36)],'Cantaria',4,pi/4)
    for k in range(4):
        arch(Plot(q,u,.6,0.,k*pi/2),0,-.27,2.52,.22,.38,.11,'smoke',6)
    cupula(q,u,.6,2.94,.29,'Granito claro',1.)
p.draw('Igreja dos Grilos',0,0,0)


group('15  •  Torre dos Clérigos')
p = city_parts()
q = Plot(p,*assento(clerigos,1.7,1.7,.1))


def quadra(w, c=.16):
    """Outline of the shaft with rounded corners."""
    out = []
    for a,b in ((1,-1),(1,1),(-1,1),(-1,-1)):
        first, second = ((a*w/2,b*(w/2-c)),(a*(w/2-c),b*w/2)) if a*b > 0 else ((a*(w/2-c),b*w/2),(a*w/2,b*(w/2-c)))
        out += [first,(a*(w/2-.3*c),b*(w/2-.3*c)),second]
    return out


def fuste(rows, m, c=.16):
    rings(q,[[(u,v,z) for u,v in quadra(w,c)] for z,w in rows],m)


fuste([(-1.,1.1),(3.62,1.04)],'Cantaria clara')
for z,k in ((1.1,1.2),(1.95,1.2),(2.75,1.2),(3.62,1.34)):
    fuste([(z-.06,k-.12),(z,k),(z+.04,k),(z+.06,k-.12)],'Granito claro')
for k in range(4):
    f = Plot(q,0,0,0.,k*pi/2)
    for u in (-.36,.36):
        f.block(u,-.53,1.8,.1,.07,3.5,'Granito claro')
    for z,h in ((1.3,.42),(2.14,.42)):
        janela(f,0,-.53,z,.18,h,'Granito claro',2,glass='smoke')
        polygon(f,[(-.17,z+h+.07),(.17,z+h+.07),(0,z+h+.17)],-.6,.08,'Granito claro')
    arch(f,0,-.54,2.86,.3,.66,.15,'smoke',8)
    archivolt(f,0,-.575,3.37,.15,.15,.05,.05,'Granito claro',8)
    ameias(f,(-.58,-.58),(.58,-.58),3.66,'Granito claro',.04,.15,.05)
    lathe(f,-.58,-.58,[(3.66,.07),(3.88,.05),(3.94,.09),(4.02,.05),(4.12,.01)],'Granito claro',6)
fuste([(3.62,.8),(4.5,.76)],'Cantaria clara',.18)
fuste([(4.28,.8),(4.33,.94),(4.38,.94),(4.4,.8)],'Granito claro',.18)
for k in range(4):
    f = Plot(q,0,0,0.,k*pi/2)
    arch(f,0,-.408,3.78,.24,.46,.12,'smoke',8)
    archivolt(f,0,-.43,4.12,.12,.12,.04,.04,'Granito claro',8)
    disco = [(.1*cos(i*pi/6),4.52+.1*sin(i*pi/6)) for i in range(12)]
    f.face([(u,-.4,w) for u,w in disco],'Cal')
    lathe(f,-.36,-.36,[(4.4,.05),(4.54,.04),(4.6,.07),(4.72,.01)],'Granito claro',6)
fuste([(4.4,.72),(4.66,.6),(4.72,.66),(4.86,.62),(5.02,.44),(5.14,.24),(5.22,.16),(5.3,.2),(5.36,.06)],'Granito claro',.16)
q.vertical(0,0,5.34,5.66,.014,'Ferro',n=4)
q.block(0,0,5.54,.14,.016,.018,'Ferro')
p.draw('Torre dos Clérigos',0,0,0)


group('16  •  Ponte Luís I')
vao, raiz, alto, baixo = 16.6, 11.4, 5.05, 1.12
p = city_parts()
q = Plot(p,ponte[0],ponte[1],0.,ponte[2])
largo = .47


def barra(a, b, r=.026, n=4):
    q.tube(a,b,r,'Gaiola',n=n)


def trelica(u0, u1, z0, z1, n, side):
    """A lattice girder in the plane v = side."""
    for z in (z0,z1):
        q.block((u0+u1)/2,side,z,u1-u0,.075,.07,'Gaiola')
    for i in range(n):
        a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
        barra((a,side,z0),(b,side,z1),.021)
        barra((a,side,z1),(b,side,z0),.021)
        barra((a,side,z0),(a,side,z1),.026)


def parapeito(u0, u1, z, v, gap=.2, h=.2):
    q.block((u0+u1)/2,v,z+h,u1-u0,.028,.028,'Gaiola')
    q.block((u0+u1)/2,v,z+.55*h,u1-u0,.014,.014,'Gaiola')
    n = round((u1-u0)/gap)
    for i in range(n+1):
        q.block(u0+(u1-u0)*i/n,v,z+h/2,.018,.018,h,'Gaiola')


fim = raiz+vao+5.
q.block((fim-1.2)/2,0,alto-.04,fim+1.2,2*largo+.2,.09,'Gaiola')
q.block((fim-1.2)/2,0,alto+.02,fim+1.2,2*largo-.06,.05,'Granito claro')
for v in (-largo,largo):
    trelica(0.,fim,alto-.42,alto-.08,round(fim/.44),v)
    parapeito(-1.2,fim,alto+.03,v*1.14)
for v in (-.2,-.07,.07,.2):
    q.block((fim-1.2)/2,v,alto+.055,fim+1.2,.016,.025,'Ferro')
for i in range(12):
    u = .5+2.5*i
    q.vertical(u,0,alto,alto+.95,.02,'Gaiola',n=5)
    q.block(u,0,alto+.88,.024,.9,.026,'Gaiola')
    for s in (-1,1):
        q.vertical(u,s*largo*1.14,alto+.2,alto+.46,.016,'Gaiola',n=4)
        q.vertical(u,s*largo*1.14,alto+.46,alto+.55,.045,'Globo',n=6)
for v in (-.14,.14):
    q.tube((-1.2,v,alto+.8),(fim,v,alto+.8),.008,'Ferro',n=3)


def arco(t, side):
    """Crown and foot chords of a rib. It deepens towards the springings, as the real one does."""
    k = (2*t-1)**2
    v = side*(largo+.34*k)
    u = raiz+vao*t
    top = .95+(alto-1.42)*(1-k)**.86 if k < 1 else .95
    low = .42+(alto-1.86)*(1-k)
    return (u,v,min(alto-.44,top)), (u,v,low)


n = 26
for s in (-1,1):
    last = arco(0.,s)
    for i in range(1,n+1):
        now = arco(i/n,s)
        for j in (0,1):
            barra(last[j],now[j],.062,6)
        barra(last[0],now[1],.024)
        barra(last[1],now[0],.024)
        barra(now[0],now[1],.03)
        if s > 0 and i < n:
            other = arco(i/n,-1)
            for j in (0,1):
                barra(now[j],other[j],.026)
            if i%2:
                barra(now[1],arco((i+1)/n,-1)[1],.02)
        if i%4 == 2 and now[0][2] < alto-.8:
            barra(now[0],(now[0][0],s*largo,alto-.42),.045)
        if i%3 == 0 and now[1][2] > baixo+.3:
            barra(now[1],(now[1][0],s*.4,baixo),.022)
        last = now
for u in (raiz,raiz+vao):
    for s in (-1,1):
        frieze(q,u,s*.8,[(-1.6,.98,.62),(.5,.9,.56),(.54,1.02,.66),(.62,1.02,.66),(.62,.74,.46),(1.5,.66,.4),(1.52,.8,.5),
                         (1.62,.8,.5)],'Cantaria')
    q.block(u,0,-.55,.9,1.2,2.1,'Cantaria')
    for s in (-1,1):
        for a in (-.2,.2):
            barra((u+a,s*.78,1.6),(u+.5*a,s*largo,alto-.42),.05,5)
        for k in range(6):
            z0, z1 = 1.6+(alto-2.02)*k/6, 1.6+(alto-2.02)*(k+1)/6
            c = [(u+a*(1-.5*(z-1.6)/(alto-2.02)),s*(.78+(largo-.78)*(z-1.6)/(alto-2.02)),z) for z in (z0,z1) for a in (-.2,.2)]
            barra(c[0],c[3],.02)
            barra(c[1],c[2],.02)
# Iron towers carry the viaduct over the slope of the Guindais.
for u in (3.1,7.2):
    x, d, _ = q.point(u,0)
    foot = terra(x,d)
    frieze(q,u,0,[(foot-.8,.66,1.3),(foot+.22,.6,1.2),(foot+.24,.7,1.3),(foot+.32,.7,1.3)],'Cantaria')
    if alto-.42-foot > .6:
        k = max(1,round((alto-.74-foot)/.55))
        for s in (-1,1):
            for a in (-1,1):
                barra((u+.2*a,s*.5,foot+.3),(u+.12*a,s*.4,alto-.42),.045,5)
            for i in range(k):
                z0, z1 = (foot+.32+(alto-.74-foot)*(i+e)/k for e in (0,1))
                barra((u-.18,s*.48,z0),(u+.18,s*.46,z1),.02)
                barra((u+.18,s*.48,z0),(u-.18,s*.46,z1),.02)
frieze(q,-.55,0,[(3.2,1.5,1.7),(alto-.36,1.4,1.6),(alto-.34,1.56,1.76),(alto-.22,1.56,1.76)],'Cantaria')
q.block(raiz+vao/2,0,baixo-.05,vao+2.6,.98,.1,'Gaiola')
q.block(raiz+vao/2,0,baixo+.01,vao+2.6,.8,.05,'Calçada')
for s in (-1,1):
    trelica(raiz-.4,raiz+vao+.4,baixo-.26,baixo-.04,38,s*.46)
    parapeito(raiz-1.2,raiz+vao+1.2,baixo+.02,s*.47,.22,.18)
p.draw('Ponte Luís I',0,0,0)
livre.reserve(9.,9.8,1.7,7.,ponte[2]+pi/2,fixed=True)


def metro(q, u, n=3):
    """A yellow tram on the upper deck."""
    for i in range(n):
        c = Plot(q,u+1.42*i,0.,alto+.07)
        frieze(c,0,0,[(.05,1.34,.3),(.1,1.38,.36),(.42,1.38,.36),(.5,1.3,.3)],'f4ca67')
        c.block(0,0,.53,.9,.22,.07,'Zinco')
        for s in (-1,1):
            c.block(0,s*.184,.3,1.28,.012,.16,'reveal')
            for k in range(6):
                quad(Plot(c,0,0,0.,0. if s < 0 else pi),(k-2.5)*.205,-.193,.23,.17,.14,'honey' if k%3 else 'curtain')


p = city_parts()
metro(Plot(p,ponte[0],ponte[1],0.,ponte[2]),6.3)
p.draw('Metro',0,0,0)


group('17  •  São Francisco e Bolsa')
p = city_parts()
q = Plot(p,*assento((-14.4,8.,-.34),3.3,4.8))
q.block(0,2.4,.85,1.5,4.8,3.7,'Cantaria')
telhado(q,1.5,4.8,2.7,.5,'Telha velha','frente',.06,'Cantaria')
for s in (-1,1):
    q.block(s*1.12,2.6,.35,.8,4.4,2.7,'Cantaria')
    slab(q,[(s*1.12-.44,.36,1.72),(s*1.12+.44,.36,1.72),(s*1.12-.44,4.84,1.72),(s*1.12+.44,4.84,1.72)],'Telha velha',.06)
    for u in (.76,1.5):
        q.block(s*u,-.02 if u < 1 else .36,.6 if u < 1 else .3,.17,.2,3.2 if u < 1 else 2.6,'Granito claro')
        lathe(q,s*u,-.02 if u < 1 else .36,[(2.2 if u < 1 else 1.6,.11),((2.2 if u < 1 else 1.6)+.32,.01)],'Granito claro',4,pi/4)
    arch(q,s*1.12,.352,.5,.22,.8,.16,'smoke',8)
rosa = [(.42*cos(i*pi/10),1.9+.42*sin(i*pi/10)) for i in range(20)]
q.face([(u,-.012,w) for u,w in rosa],'Granito claro')
q.face([(.84*u,-.022,1.9+.84*(w-1.9)) for u,w in rosa],'honey')
for i in range(6):
    c = i*pi/6
    q.tube((-.35*cos(c),-.034,1.9-.35*sin(c)),(.35*cos(c),-.034,1.9+.35*sin(c)),.014,'Granito claro',n=4)
arch(q,0,-.016,.0,.44,1.02,.3,'Nogueira',10)
for k in (.22,.3):
    archivolt(q,0,-.03-.1*(.36-k),.72,k,k+.08,.06,.08,'Granito claro',10)
p.draw('Igreja de São Francisco',0,0,0)
p = city_parts()
q = Plot(p,*assento((-10.9,8.4,-.27),4.,3.4),.84)
q.block(0,1.8,1.,4.4,3.6,3.9,'Granito claro')
q.block(0,0,1.,1.5,.22,3.9,'Granito claro')
for z in (1.02,2.02):
    q.block(0,1.78,z,4.5,3.74,.08,'Cal')
frieze(q,0,1.8,[(2.92,4.42,3.72),(2.98,4.62,3.92),(3.04,4.62,3.92)],'Cal')
for i in range(9):
    u = -1.96+.49*i
    if 3 <= i <= 5:
        continue
    arch(q,u,-.012,.16,.24,.66,.12,'smoke',8)
    janela(q,u,0.,1.2,.22,.56,'Cal',2)
    janela(q,u,0.,2.2,.22,.42,'Cal',2)
for u in (-.42,0.,.42):
    arch(q,u,-.124,.0,.26,.84,.13,'honey',8)
    janela(q,u,-.11,1.16,.24,.66,'Cal',2,glass='honey')
    janela(q,u,-.11,2.2,.22,.42,'Cal',2)
for u in (-.64,-.21,.21,.64):
    q.vertical(u,-.16,1.06,2.9,.045,'Cal',.038,8)
polygon(q,[(-.86,3.04),(.86,3.04),(0,3.4)],-.18,.3,'Granito claro')
q.block(0,.3,3.4,.5,.5,.9,'Granito claro')
quad(q,0,.04,3.5,.26,.26,'Cal')
lathe(q,0,.3,[(3.85,.36),(3.92,.36),(4.1,.2),(4.3,.05)],'Zinco',8,pi/8)
rings(q,[[(u*(2.3-i),1.8+v*(1.95-i),z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for i,z in ((0.,3.05),(.9,3.42))],'Telha')
lathe(q,0,1.9,[(3.3,1.02),(3.56,1.02)],'Cal',8,pi/8)
lathe(q,0,1.9,[(3.56,1.),(3.86,.78),(4.08,.42),(4.12,.16)],'honey',8,pi/8,caps=False)
for k in range(8):
    c = pi/8+k*pi/4
    q.tube((1.*cos(c),1.9+1.*sin(c),3.57),(.78*cos(c),1.9+.78*sin(c),3.88),.026,'Ferro',n=4)
    q.tube((.78*cos(c),1.9+.78*sin(c),3.88),(.16*cos(c),1.9+.16*sin(c),4.13),.026,'Ferro',n=4)
lathe(q,0,1.9,[(4.1,.18),(4.26,.16),(4.4,.02)],'Zinco',8)
p.draw('Palácio da Bolsa',0,0,0)
p = city_parts()
x, d, turn = sitio(-19.6,3.2)
q = Plot(p,*assento((x,d,turn),8.4,2.6))
for u,k,h in ((0.,8.2,1.7),(0.,2.2,2.15),(-3.5,1.4,2.),(3.5,1.4,2.)):
    e = .1 if k < 8 else 0.
    q.block(u,1.2-e/2,h/2-.4,k,2.4+e,h+.8,'Reboco creme')
    q.block(u,1.2-e/2,h-.02,k+.12,2.52+e,.09,'Granito claro')
    telhado(Plot(q,u,-e),k,2.4+e,h+.02,.42,'Telha','quatro',.08)
    n = round(k/.42)
    for i in range(n):
        c = u+((i+.5)/n-.5)*k
        if k > 8 and (abs(c) < 1.1 or abs(c) > 2.8):
            continue
        arch(q,c,-e-.012,.02,.22,.62,.11,'smoke',6)
        janela(q,c,-e,.92,.2,.46,'Granito claro',1)
p.draw('Alfândega Nova',0,0,0)

group('18  •  Ruas da Ribeira')
fila('Casario • Cais da Ribeira',11,paralela(-1.2,8.9,2.3),floors=(4,4,5,5),arcade=.62,wash=.2,tiles=.34,step=.04,sway=.015)
fila('Casario • Muro dos Bacalhoeiros',29,paralela(-10.9,-4.7,2.7),floors=(3,4,4,5),wash=.16,step=.04,sway=.015)
fila('Casario • Praça da Ribeira',47,[(-5.2,6.7),(-1.1,6.5)],floors=(4,5),w=(1.1,1.25),step=.02,sway=.01,arcade=1.)
fila('Casario • Barredo',5,[(-1.3,6.6),(1.5,6.1),(4.,6.3),(8.6,6.)],floors=(3,4,4,5))
fila('Casario • Bainharia',19,[(.9,9.7),(3.,9.4),(8.4,9.1)],floors=(2,2,3,3),detail=1)
fila('Casario • Mercadores',61,[(-2.9,9.8),(-1.5,9.6)],floors=(3,4),detail=1,step=0.)
fila('Casario • Pelames',107,[(-3.,12.9),(-1.4,12.8)],floors=(3,3,4),detail=1,step=0.)
fila('Casario • Ponte Nova',109,[(-3.2,16.),(-1.8,15.9)],floors=(2,3),detail=1,step=0.)
fila('Casario • Rua Escura',23,[(-3.4,19.2),(-2.3,19.1)],floors=(2,2),detail=1,step=0.)
fila('Casario • São Bento',25,[(-3.4,22.6),(-2.4,22.5)],floors=(2,3),detail=1,step=0.)
fila('Casario • Cimo de Vila',27,[(-3.4,28.6),(-.6,28.8)],floors=(2,3),detail=1)
fila('Casario • Loureiro',33,[(-3.4,32.),(1.6,32.4)],floors=(3,3,4),detail=1)
fila('Casario • Vitória 1',71,[(-8.9,7.),(-6.,6.3),(-4.3,6.3)],floors=(3,4,4,5))
fila('Casario • Vitória 2',83,[(-9.,10.6),(-6.,9.6),(-4.3,9.5)],floors=(3,4,4),detail=1)
fila('Casario • Vitória 3',97,[(-13.6,14.9),(-10.,13.7),(-6.,12.8),(-4.3,12.7)],floors=(3,4,4),detail=1)
fila('Casario • Vitória 4',103,[(-16.4,18.8),(-11.,17.),(-6.,16.),(-4.4,15.9)],floors=(3,3,4),detail=1)
fila('Casario • Vitória 5',105,[(-17.6,22.4),(-11.,20.2),(-6.,19.2),(-4.5,19.1)],floors=(3,3,4),detail=1)
fila('Casario • Vitória 6',115,[(-14.,25.2),(-9.,23.6),(-4.6,22.4)],floors=(3,3,4),detail=1)
fila('Casario • Flores',117,[(-13.,28.8),(-9.,27.2),(-4.7,25.8)],floors=(2,3,3),detail=1)
fila('Casario • Congregados',119,[(-12.,32.),(-8.,31.4),(-4.7,31.)],floors=(3,3,4),detail=1)
fila('Casario • Miragaia 1',131,paralela(-24.6,-16.4,6.6),floors=(3,4,4),detail=1,arcade=.6)
fila('Casario • Miragaia 2',137,paralela(-25.,-18.4,9.7),floors=(3,3,4),detail=1)
fila('Casario • Guindais',113,paralela(8.9,12.2,2.5),floors=(3,3,4))
fila('Casario • Escarpa',127,paralela(15.6,25.,2.7),floors=(2,3,3),gaps=.4)
fila('Casario • Corticeira',139,paralela(14.6,27.,5.6),floors=(2,2,3),gaps=.6,detail=1)
fila('Casario • Fontainhas',149,paralela(17.2,28.,9.4),floors=(2,2,3),detail=1,gaps=.15)
fila('Casario • Santa Clara',151,paralela(9.4,28.,12.6),floors=(2,3,3),detail=1)
fila('Casario • Batalha',157,paralela(9.,29.,16.3),floors=(2,3,3),detail=1,gaps=.1)


group('19  •  Porto')
# The rows above take the ground up to this line.
limite = ((-17.,45.),(-14.,34.),(-9.,36.),(-1.,37.),(3.,34.),(7.,27.),(9.5,20.4),(30.,23.))
cidade.avenue([(rua(d),d) for d in (30.4,34.,40.,48.,58.)],1.3,trees=False)
cidade.put(bd.tower(4.6,.8,wall='d6ccbb',trim='f0e8d8',head='tiers',cap='cfc4b2',clock=True),-4.25,60.4,-.1,
           name='Câmara Municipal • torre',flood=.45)
h = city_parts()
h.block(0,0,.75,4.4,1.2,1.5,'d6ccbb')
h.block(0,0,1.52,4.6,1.4,.1,'f0e8d8')
for i in range(12):
    for z in (.2,.86):
        quad(h,-2.+.364*i,-.612,z,.17,.42,'honey' if (i*3+z*50)%4 < 1 else 'smoke')
cidade.put(h,-4.25,59.,-.1,name='Câmara Municipal',flood=.3)
cidade.put(bd.church(3.1,2,wall='cfdbe2',trim='ece6da',roof='bf6840',cap='c9c1b4',head='dome',nave=.6),*cidade.spot(11.6,.4425),-.35,
           name='Santo Ildefonso',flood=.35)
cidade.put(bd.church(3.3,2,wall='efe8da',trim='b7ab9b',roof='b8704c',cap='c9c1b4',head='helm',nave=.6),*cidade.spot(8.1,.4335),-.3,
           name='Igreja da Lapa',flood=.35)
cidade.put(bd.church(2.9,1,wall='d3dee6',trim='b7ab9b',roof='bf6840',cap='c9c1b4',head='dome',nave=.8),*cidade.spot(-8.4,.4395),-.5,
           name='Igreja do Carmo',flood=.35)
for u,top,h,w,style,tone in (
        (-13.6,.4295,3.,.95,'slab','d9d2c6'), (-12.5,.4285,3.7,.8,'ribbon','c9d1d6'), (-11.2,.429,2.7,1.1,'slab','e4dccd'),
        (6.9,.431,2.7,.9,'slab','cfc5b7'), (14.4,.432,3.1,.9,'ribbon','b9a998'), (20.4,.43,2.6,1.1,'slab','e0d8ca')):
    cidade.put(bd.skyscraper(h,w,.8*w,style=style,tone=tone,storey=.24),*cidade.spot(u,top),.3,name='Torre • '+str(u))
dome = city_parts()
lathe(dome,0,0,[(0.,1.9),(.34,1.9),(.36,2.),(.44,2.)],'e9e4d8',24)
lathe(dome,0,0,[(.44,1.86),(.8,1.68),(1.14,1.3),(1.38,.8),(1.5,.24),(1.62,.2),(1.64,.02)],'8fa79c',24)
for i in range(24):
    a = i*pi/12
    dome.block(1.92*cos(a),1.92*sin(a),.2,.09,.09,.3,'b7ab9b')
    dome.tube((1.87*cos(a),1.87*sin(a),.46),(1.31*cos(a),1.31*sin(a),1.15),.022,'b9cbc2',n=4)
cidade.put(dome,-19.7,30.5,0.,name='Palácio de Cristal',flood=.3,haze=.12,scale=1.2)
# The Arrábida bridge lands on this wooded bluff.
morro = -19.3,49.5
monte = city_parts()


def outeiro(r):
    return 2.45*cos(pi/2*min(1.,r/3.9))**.7


rings(monte,[[(r*k*cos(a),r*k*sin(a),outeiro(r)-(.5 if r > 3.8 else 0.)) for a,k in
              ((i*pi/13,1.+.05*sin(3*i*pi/13)+.03*sin(7*i*pi/13)) for i in range(26))] for r in (3.9,3.6,3.1,2.5,1.8,1.,.3)],'Encosta')
cidade.put(monte,*morro,name='Monte da Arrábida',haze=.16)
cidade.put(bd.stadium(4.6,3.6,1.1,tone='e6e2da',roof='c9d8e6'),*cidade.spot(17.6,.4325),.2,name='Estádio do Dragão')
station = bd.hall(3.,2.4,1.25,naves=1,wall='d9cfbf',roof='8f9ba1')
cidade.put(station,*cidade.spot(-6.3,.4465),-.2,name='Estação de São Bento')


def bairros(x, d):
    if x < -10.-.12*d and d > 32.:
        return 'villas' if (x*3+d*2)%5 < 4 else 'copse'
    return 'old' if d < 46 else 'villas' if (x*5+d)%7 < 2 else 'quarter'


cidade.fill(bairros,
            walls=('f6ecda','efd9b0','e3b68f','cfc6b8','fbf5ea','c98a6c','b9c6c8','e8cfa6'),
            roofs=('ba6c3e','a9613e','c98350','96593f','b37449'),old=('gable','gable','gabled','hip'),roof=('hip','gable'),
            floors=(2,3,3,4),rise=.22,lamps=4,parks=.05,squares=.02,lit=.36,pines=.2,cypress=.06,
            where=lambda x,d: d > linha(limite,x) and recuo(x,d) > (4.6 if x < -19. else 12.) and (x > -9.-.16*d or d < 66.))


p = city_parts()
x, d = rua(30.4), 30.4
q = Plot(p,x,d,terra(x,d),.5)
lathe(q,0,0,[(-.3,1.),(.1,1.),(.1,.86),(.16,.86)],'Granito claro',20)
frieze(q,0,0,[(.16,.62,.44),(.3,.62,.44),(.32,.46,.3),(.86,.42,.27),(.88,.54,.38),(.94,.54,.38)],'Granito claro')
frieze(q,0,0,[(1.14,.42,.13),(1.22,.46,.16),(1.32,.42,.13)],'Bronze velho')
for u in (-.17,.17):
    for v in (-.05,.05):
        q.tube((u,v,1.18),(u+.03,v,.94),.026,'Bronze velho',.018,5)
q.tube((.2,0,1.26),(.31,0,1.46),.05,'Bronze velho',.034,6)
q.tube((.29,0,1.47),(.4,0,1.41),.036,'Bronze velho',.022,6)
q.tube((-.21,0,1.26),(-.3,0,1.08),.02,'Bronze velho',.01,5)
q.tube((-.01,0,1.3),(.0,0,1.56),.055,'Bronze velho',.05,7)
q.vertical(.01,0,1.56,1.68,.036,'Bronze velho',n=7)
q.tube((.02,-.05,1.52),(.16,-.08,1.44),.018,'Bronze velho',n=5)
p.draw('Dom Pedro IV',0,0,0)


group('20  •  Encosta dos Guindais')


def muralha(p, points, h=.95, k=.34):
    """The Fernandine wall climbs the cliff. A tower stands where it turns."""
    for (a,b),(c,e) in zip(points,points[1:]):
        t, long = atan2(e-b,c-a), hypot(c-a,e-b)
        n = round(long/.8)
        for i in range(n):
            u = (i+.5)*long/n
            x, d = a+u*cos(t), b+u*sin(t)
            z = min(terra(x-.4*cos(t),d-.4*sin(t)),terra(x+.4*cos(t),d+.4*sin(t)))
            Plot(p,x,d,0.,t).block(0,0,z+h/2-.4+.012*(i%2),long/n+.02,k-.012*(i%2),h+.8,'Muralha')
            for j in (-.27,0.,.27):
                Plot(p,x,d,0.,t).block(j,-.09,z+h+.09,.15,.12,.2,'Muralha')
    for x,d in points[1:]:
        z = terra(x,d)
        q = Plot(p,x,d,z,.2)
        q.block(0,0,.55,.8,.8,2.3,'Muralha')
        q.block(0,0,1.62,.92,.92,.12,'Muralha')
        for i in range(4):
            f = Plot(q,0,0,0.,i*pi/2)
            ameias(f,(-.38,-.4),(.38,-.4),1.68,'Muralha',.11,.18,.11)
        arch(q,0,-.41,.5,.12,.4,.06,'smoke',6)


p = city_parts()
muralha(p,((10.6,11.7),(12.7,10.),(14.6,8.7),(16.8,9.2)))
p.draw('Muralha Fernandina',0,0,0)
p = city_parts()
for i in range(12):
    (x0,d0), (x1,d1) = ((10.5-.05*j,5.1+.32*j) for j in (i,i+1))
    z0, z1 = terra(x0,d0)+.16, terra(x1,d1)+.16
    slab(p,[(x0-.26,d0,z0-.1),(x0+.26,d0,z0-.1),(x1-.26,d1,z1-.1),(x1+.26,d1,z1-.1)],'Granito claro',.08)
    for s in (-.12,.12):
        p.tube((x0+s,d0,z0),(x1+s,d1,z1),.016,'Ferro',n=4)
x, d = 10.32,6.4
frieze(p,x,d,[(terra(x,d)+.14,.38,.56),(terra(x,d)+.54,.42,.62),(terra(x,d)+.6,.36,.54)],'e9e4d8')
quad(p,x,d-.325,terra(x,d)+.26,.32,.2,'honey')
p.draw('Funicular dos Guindais',0,0,0)
# Two pillars are left of the suspension bridge that stood here before.
p = city_parts()
for x,d in ((11.75,1.5),(12.5,2.7)):
    frieze(p,x,d,[(-.3,.5,.5),(.62,.46,.46),(.64,.56,.56),(.72,.56,.56),(.72,.36,.36),(2.1,.26,.26),(2.12,.36,.36),(2.2,.36,.36),
                  (2.42,.04,.04)],'Granito claro')
p.draw('Ponte Pênsil • pilares',0,0,0)


def arrabida(long=22., flecha=3.1, deck=3.6):
    """The concrete arch at the mouth of the Douro. Its deck rests on slender columns."""
    b = city_parts()
    b.block(0,0,deck,long,.7,.16,'e6e1d6')
    for v in (-.34,.34):
        b.block(0,v,deck+.16,long,.03,.12,'cfc8ba')
    def rib(t):
        return (t-.5)*.62*long,flecha*(1-(2*t-1)**2)
    for i in range(20):
        (u0,z0), (u1,z1) = rib(i/20), rib((i+1)/20)
        for v in (-.24,.24):
            slab(b,[(u0,v-.09,z0),(u1,v-.09,z1),(u0,v+.09,z0),(u1,v+.09,z1)],'efeae0',.2)
    for i in range(21):
        u = (i/20-.5)*.96*long
        t = u/(.62*long)+.5
        z = rib(t)[1] if 0 < t < 1 else -1.
        if z < deck-.4:
            for v in (-.24,.24):
                b.block(u,v,(z+deck)/2,.09,.09,deck-z,'dfd9cc')
    return b


bd.put(arrabida(24.),'Ponte da Arrábida',-31.8,52.,-.9,-.2,haze=.3)


group('21  •  Horizonte')
bd.air(day='c2d0de',evening='e7b9a4')
bd.water('Atlântico',near=60.,far=150.,level=-1.3,top=.4055,deep='3f86a6',left=-31.,right=-8.,haze=(.1,.5))
bd.mountains('Marão',[(-1.,.0),(3.,.8),(6.5,1.5),(9.5,2.2),(12.,2.),(15.,2.6),(18.,2.3),(21.,2.7),(26.,2.4)],168.,.424,
             haze=.68,sky=.3,rugged=.5,seed=3,detail=.8)
bd.hills('Santa Justa',[(-3.,.0),(1.,.5),(5.,1.),(9.,1.5),(12.,1.72),(15.,1.3),(20.,1.7),(25.,1.9)],150.,.4245,haze=.55,seed=5)
# The left end of the hills covers the corner of the sea.
bd.hills('Valongo',[(-12.4,.0),(-11.,.4),(-9.6,.92),(-8.,1.2),(-6.2,1.1),(-4.,.92),(0.,.9),(4.,.6),(8.,.7),(12.,.95),(16.,1.05),
                    (20.,.8),(25.,1.2)],128.,.425,haze=.44,seed=9,lights=40)


group('22  •  Cais de Gaia')


def margem_sul(x, d):
    """The quay of Gaia and the foot of the Serra do Pilar at the right edge."""
    e = linha(outra,x)-d
    return gaia+4.2*suave((x-14.)/9.)*suave((e-5.4)/7.4)+.45*suave((x-13.)/5.)*suave((e-5.2)/.5)


def via(x):
    """Distance from the river to the kerb of the road. The promenade narrows towards the bridge."""
    return 6.-4.4*suave((x-7.)/8.5)


p = city_parts()
xs = [-32.+i for i in range(66)]
for a,b in zip(xs,xs[1:]):
    y0, y1 = linha(outra,a), linha(outra,b)
    p.face([(b,y1,-1.6),(a,y0,-1.6),(a,y0,gaia),(b,y1,gaia)],'Cantaria')
    borda = ((.08,-.06),(.08,.07),(-.3,.07),(-.3,-.06))
    for (e,z),(f,h) in zip(borda,borda[1:]):
        p.face([(b,y1+e,gaia+z),(a,y0+e,gaia+z),(a,y0+f,gaia+h),(b,y1+f,gaia+h)],'Granito claro')
p.draw('Cais de Gaia • muro',0,0,0)


def esplanada(i, j):
    x = -33.+.5*i
    d = linha(outra,x)-46.*(1.-j/46)**1.2
    return xyz(x,d,margem_sul(x,d))


ob = grid_mesh('Bank',134,46,esplanada,'Calçada')
ob.data.materials.append(material('Encosta'))
for face in ob.data.polygons:
    if face.normal.z < .955:
        face.material_index = 1


p = city_parts()


def faixa(a, b, near, far, h, m):
    """A strip of paving between two distances from the river."""
    p.face([(x,linha(outra,x)-e,margem_sul(x,linha(outra,x)-e)+h) for x,e in ((a,near(a)),(b,near(b)),(b,far(b)),(a,far(a)))],m)


for i in range(204):
    a, b = -25.+.25*i, -24.75+.25*i
    for lo,hi,m,h in ((-.3,None,'Calçada clara',.012),(0.,-.3,'Granito claro',.05),(2.7,0.,'Asfalto',.01),(3.,2.7,'Granito claro',.05)):
        faixa(a,b,lambda x: via(x)+lo,lambda x: .32 if hi is None else via(x)+hi,h,m)
    if i%4 == 0:
        faixa(a,b+.25,lambda x: via(x)+1.4,lambda x: via(x)+1.34,.02,'Cal')
for k in range(5):
    def onda(x, e):
        d = linha(outra,x)-.95-.98*k-.2*sin(5.4*x)-e
        return x,d,margem_sul(x,d)+.02
    for i in range(420):
        a, b = -24.+.115*i, -23.885+.115*i
        if 1.5+.98*k < via(a)-.3:
            p.face([onda(a,.22),onda(b,.22),onda(b,0.),onda(a,0.)],'Basalto escuro')
p.draw('Paving and setts • calçada',0,0,0)
for x,tinta,way in ((-20.4,'35506b',0),(-15.2,'d8d3c8',1),(-9.4,'b5432f',0),(-1.6,'e9e4d8',1),(3.8,'4a5a50',0),(9.2,'8c9298',1),
                    (13.4,'d9b04a',0),(17.6,'35506b',1)):
    saloon('Carro',x,linha(outra,x)-via(x)-(.7 if way else 2.05),gaia+.01,.98,
           atan2(linha(outra,x+.5)-linha(outra,x-.5),1.)+pi*way,tinta)


def gaivota(p, x, d, z, turn):
    """A gull at rest on a ridge."""
    q = Plot(p,x,d,z,turn,.9)
    rings(q,[[(u,r*cos(a),.12+t+.8*r*sin(a)) for a in (k*pi/3 for k in range(6))]
             for u,r,t in ((-.17,.012,.02),(-.06,.05,0.),(.06,.055,.02),(.13,.03,.05))],'Cal')
    q.tube((.1,0,.15),(.16,0,.23),.028,'Cal',.034,6)
    q.tube((.18,0,.235),(.25,0,.22),.012,'d99a3f',.004,4)
    for s in (-1,1):
        q.face([(-.2,s*.02,.15),(.06,s*.062,.13),(.08,s*.05,.18),(-.08,s*.03,.19)][::-s],'9fa8ae')
        q.tube((.01,s*.02,0.),(.01,s*.02,.09),.007,'d99a3f',n=3)


def armazem(p, x, d, w, l, h, turn, roof, style='frente', lights=0):
    """A port lodge: a long low shed, seen from the hill behind it."""
    q = Plot(p,x,d,margem_sul(x,d),turn)
    q.block(0,l/2,h/2-.5,w,l,h+1.,'Reboco branco')
    q.block(0,l/2,h-.04,w+.12,l+.12,.07,'Granito claro')
    rise = .3*min(w,l)
    telhado(q,w,l,h,rise,roof+' • '+style,style,.12,'Reboco branco')
    a = l/2 if style == 'frente' else w/2
    if style == 'frente':
        q.block(0,l/2,h+rise+.075,.13,l+.24,.05,'Telha clara')
        for t in (l-sorte.uniform(.4,3.4),l-sorte.uniform(3.6,6.)):
            gaivota(q,0,t,h+rise+.1,sorte.choice((.4,1.3,2.2,3.6)))
        for t in (l*sorte.uniform(.3,.5),l*sorte.uniform(.66,.92)):
            q.block(0,t,h+rise+.2,.3,.62,.26,'Zinco')
            slab(q,[(-.24,t-.4,h+rise+.32),(.24,t-.4,h+rise+.32),(-.24,t+.4,h+rise+.32),(.24,t+.4,h+rise+.32)],'Zinco',.04)
    for i in range(lights):
        t = ((i+.5)/lights-.5)*1.7*a+sorte.uniform(-.5,.5)
        for s in (-1,1):
            if sorte.random() < .34:
                continue
            c = [(s*k*(w if style == 'frente' else l)/2,h+rise*(1-k)+.09) for k in (.36,.62)]
            pts = [(u,l/2+t+e*.3,z) if style == 'frente' else (t+e*.3,l/2+u,z) for e,(u,z) in ((-1,c[0]),(1,c[0]),(1,c[1]),(-1,c[1]))]
            q.face(pts if (s > 0) == (style == 'frente') else pts[::-1],sorte.choice(('cool','cool','smoke','honey')))
    for k in range(round(l/1.5) if style == 'frente' else 0):
        for s in (-1,1):
            arch(Plot(q,0,l/2,0.,s*pi/2),(k+.5)*1.5-l/2,-w/2-.014,.0,.6,.86,.26,'bottle' if k%2 else 'Nogueira',8)


p = city_parts()
for x,d,w,l,h,turn,roof,style,lights in (
        (-24.8,-66.,3.4,17.6,1.3,.03,'Canudo claro','frente',5),(-21.3,-66.,3.5,18.2,1.2,.03,'Canudo velho','frente',4),
        (-17.7,-66.,3.4,17.,1.35,.03,'Canudo','frente',5),(-12.4,-51.8,6.6,3.3,1.5,.05,'Canudo escuro','duas',3),
        (-13.6,-66.,3.,13.,1.2,.02,'Canudo novo','frente',3),(-10.4,-66.,3.1,12.4,1.3,.02,'Canudo','frente',4),
        (-6.8,-66.,3.2,17.8,1.3,.02,'Canudo velho','frente',5),(-3.5,-66.,3.2,18.6,1.2,.02,'Canudo','frente',4),
        (-.2,-66.,3.1,17.2,1.35,.02,'Canudo claro','frente',5),(4.7,-52.6,5.6,3.4,1.6,-.04,'Canudo','duas',3),
        (3.2,-66.,3.,12.2,1.2,-.02,'Canudo velho','frente',3),(6.4,-66.,3.1,11.6,1.25,-.02,'Canudo novo','frente',4),
        (10.,-66.,3.3,17.,1.25,-.05,'Canudo escuro','frente',4),(13.4,-66.,3.2,16.4,1.35,-.05,'Canudo','frente',5),
        (17.4,-66.,3.4,13.,1.2,-.06,'Canudo velho','frente',3)):
    armazem(p,x,d,w,l,h,turn,roof,style,lights)
for x,d,z in ((-19.3,-50.4,3.),(-5.2,-51.,3.2),(11.7,-52.,3.1)):
    q = Plot(p,x,d,gaia)
    q.block(0,0,z/2,.5,.5,z,'brick')
    q.block(0,0,z-.5,.56,.56,.09,'Granito claro')
    q.block(0,0,z,.62,.62,.12,'Granito claro')
p.draw('Caves do vinho do Porto',0,0,0)

p = city_parts()
for x,d,w,l,n,turn,wall,roof,style in (
        (16.6,-37.6,1.9,2.4,2,-.3,'Reboco branco','Telha','quatro'),(18.7,-36.8,1.8,2.5,3,-.3,'Reboco ocre','Telha nova','duas'),
        (20.7,-36.,1.9,2.4,2,-.34,'Azulejo azul','Telha velha','quatro'),(18.9,-29.6,1.7,2.3,2,-.4,'Reboco rosa','Telha','duas'),
        (20.9,-28.4,1.8,2.4,3,-.42,'Reboco creme','Telha clara','quatro'),(22.8,-27.,1.8,2.4,2,-.42,'Reboco branco','Telha','frente'),
        (21.,-43.6,2.,2.6,2,-.2,'Reboco creme','Telha nova','quatro'),(23.2,-42.8,1.9,2.6,3,-.2,'Reboco almagre','Telha','duas')):
    casa(p,x,d,margem_sul(x,d),w,l,n,turn,s=.66,wall=wall,roof=roof,style=style,bays=3,balcony=1,wash=.2)
p.draw('Casas da Serra do Pilar',0,0,0)
p = city_parts()
for e in (5.4,11.2,18.6):
    for i in range(25 if e < 6 else 22):
        a, b = 24.6-.5*i, 25.1-.5*i
        (c,y), (f,z) = ((linha(outra,x)-e,margem_sul(x,linha(outra,x)-e)) for x in (a,b))
        slab(p,[(a,c-.12,y-.5),(b,f-.12,z-.5),(a,c+.12,y-.5),(b,f+.12,z-.5)],'Muralha',.82)
        slab(p,[(a,c-.16,y+.32),(b,f-.16,z+.32),(a,c+.16,y+.32),(b,f+.16,z+.32)],'Granito claro',.06)
p.draw('Serra do Pilar • socalcos',0,0,0)


def barril(b, x, d, z, k, m, turn=0.):
    """A cask on its side, with hoops."""
    q = Plot(b,x,d,z,turn,k)
    def ring(t, w):
        return [(t,w*cos(j*pi/6),w*sin(j*pi/6)) for j in range(12)]
    rings(q,[ring(t,w) for t,w in ((-.5,.3),(-.25,.36),(0.,.38),(.25,.36),(.5,.3))],m)
    for t,w in ((-.44,.325),(-.2,.375),(.2,.375),(.44,.325)):
        rings(q,[ring(t-.025,w),ring(t+.025,w)],'Aro',False)


def arrais(q, x, v, z, roupa, remo=False):
    """One hand on the sweep, or both hands on the bow lines."""
    for s in (-1,1):
        q.tube((x+.062*s,v+.043*s,z),(x,v+.03*s,z+.214),.025,'273d52',.041,6)
        hand = (-1.41+.093*s,-.01,z+.253+.053*s) if remo else (x+.106,v+.085*s,z+.193)
        elbow = (x+.083,v+.091*s,z+.236)
        q.tube((x+.01,v+.064*s,z+.31),elbow,.024,roupa,n=6)
        q.tube(elbow,hand,.019,'ce9062',n=5)
    q.tube((x,v,z+.18),(x+.02,v,z+.344),.056,roupa,.083,8)
    q.vertical(x+.03,v,z+.335,z+.438,.051,'ce9062',n=7)
    q.vertical(x+.045,v,z+.417,z+.431,.079,'e5b16a',n=9)
    q.vertical(x+.03,v,z+.431,z+.472,.056,'e8bd78',.048,8)


def regata(q):
    arrais(q,-1.68,-.14,1.105,'a42215',True)
    arrais(q,1.59,-.18,.17+.92*.62*(1.59/2.5)**3.4,'Cal')
    q.tube((1.44,-.34,.41),(1.7,-.25,.503),.012,'Vela',n=4)
    q.tube((1.7,-.25,.503),(1.25,-.42,1.91),.009,'Vela',n=4)
    # Bow waves split at the stem and skip out across the ripples.
    for s in (-1,1):
        def onda(t, w):
            return 1.91-t,s*(.168+.175*t+.237*(1-exp(-1.5*t))+w),.031+.008*sin(t*3.)
        for a,b in ((0.,.6),(.6,1.24),(1.24,2.32),(2.4,3.4),(3.56,4.32),(4.65,5.3),(5.5,5.73),(6.1,6.84)):
            q.face([onda(a,0),onda(a,.047),onda(b,.072),onda(b,0)][::s],'Esteira')
            if a > 1.8:
                q.face([onda(a-.11,.18),onda(a,.22),onda(b-.15,.21)][::s],'Esteira')
    lamp('Rabelo • pano',xyz(*q.point(.34,-1.1,.67)),5.,.22,'ffcb86',xyz(*q.point(-.2,0,1.7)))
    lamp('Rabelo • leme',xyz(*q.point(-1.55,-.45,1.67)),1.65,.14,'ffbd77')


def rabelo(name, x, d, turn, k, tinta, vela=0.):
    """A rabelo with its cargo of casks, the raised steering platform and the long oar."""
    p = city_parts()
    q = Plot(p,x,d,douro,turn,k)
    def at(t):
        a = abs(t)
        return 2.5*t, .62*(1-.94*a**2.3), a**3.4*(.62 if t > 0 else .74)
    secs = []
    for i in range(25):
        u, w, r = at(i/12-1)
        secs.append([(u,s*w*f,z+r*g) for s,f,z,g in ((-1,1.,.34,1.),(-1,.8,-.12,.86),(1,.8,-.12,.86),(1,1.,.34,1.),
                                                    (1,.9,.33,1.),(1,.86,.17,.92),(-1,.86,.17,.92),(-1,.9,.33,1.))])
    rings(q,secs,'Breu')
    for a,b in zip(secs,secs[1:]):
        q.face([(u,v,w+.008) for u,v,w in (a[6],b[6],b[5],a[5])],'Nogueira')
        for s,e in ((0,-1),(3,1)):
            q.face([(a[s][0],a[s][1]+e*.012,a[s][2]+.01),(b[s][0],b[s][1]+e*.012,b[s][2]+.01),
                    (b[s][0],b[s][1]+e*.006,b[s][2]-.055),(a[s][0],a[s][1]+e*.006,a[s][2]-.055)][::e],'f4c779')
            q.face([(a[s][0],a[s][1]+e*.004,a[s][2]-.075),(b[s][0],b[s][1]+e*.004,b[s][2]-.075),
                    (b[s][0],b[s][1]-e*.012,b[s][2]-.15),(a[s][0],a[s][1]-e*.012,a[s][2]-.15)][::e],tinta)
    for s in (-1,1):
        q.tube((2.5*s,0,.9*(.62 if s > 0 else .74)),(2.58*s,0,1.32*(.62 if s > 0 else .74)+.18),.06,tinta,.04,6)
    for i in range(5):
        barril(q,-.75+.44*i,0.,.36,.56,'Carvalho' if i%2 else 'Nogueira',pi/2)
        if 0 < i < 4:
            barril(q,-.97+.44*i,0.,.66,.54,'Carvalho',pi/2)
    for a in (-1.92,-1.42):
        for s in (-1,1):
            q.tube((a,s*.3,.3),(a,s*.26,1.06),.028,'Carvalho',n=5)
    q.block(-1.67,0,1.08,.72,.66,.05,'Nogueira')
    for s in (-1,1):
        q.tube((-2.,s*.3,1.32),(-1.34,s*.3,1.32),.016,'Nogueira',n=4)
        for a in (-2.,-1.34):
            q.tube((a,s*.3,1.1),(a,s*.3,1.32),.016,'Nogueira',n=4)
    q.tube((-1.3,0,1.42),(-3.75,-.2,.02),.03,'Nogueira',.045,5)
    q.tube((-3.5,-.18,.16),(-3.98,-.22,-.1),.05,'Carvalho',.07,5)
    q.vertical(-.2,0,.17,3.5,.045,'Nogueira',.022,7)
    q.vertical(-.2,0,3.5,3.59,.045,'Globo',.037,6)
    q.vertical(2.51,0,.86,1.03,.061,'Lampião',n=7)
    q.vertical(2.51,0,1.03,1.084,.08,'Bronze velho',.025,7)
    q.face([(-.2,0,3.45),(-.51,.047,3.48),(-.51,.047,3.351),(-.2,0,3.282)],tinta)
    q.face([(-.51,.047,3.48),(-.915,-.042,3.385),(-.51,.047,3.351)],tinta)
    def verga(t):
        return -.2+1.7*t,-.05-.36*t,2.62+.1*t
    q.tube(verga(-1.),verga(1.),.03,'Carvalho',n=5)
    for s in (-1,1):
        q.tube((-.2,0,3.36),verga(.94*s),.007,'Breu',n=3)
        q.tube((-.2,0,3.4),(2.2*s,0,.72),.007,'Breu',n=3)
        q.tube((-.2,0,3.3),(.1,s*.5,.4),.007,'Breu',n=3)
    if vela:
        regata(q)
        # An azulejo motif follows the belly of the square sail. Colour
        # the cloth itself so the print cannot float off it.
        def pano(i, j):
            t, f = i/15-1, j/16
            a, b, c = verga(t*(.93-.1*f))
            return a,b-.03-vela*(1-t*t)*sin(pi*f),c-.02-1.72*f
        for i in range(30):
            for j in range(16):
                a,b = int(abs(i-14.5)),int(abs(j-7.5))
                if max(a,b) <= 1:
                    m = 'e7ad55'
                elif a+b in (4,5) or (a+b < 4 and min(a,b) == 0):
                    m = 'Estampa'
                elif (a in (8,9) and b < 2) or (a == 7 and b == 0):
                    m = 'd5863b'
                else:
                    m = 'Estampa' if a == 13 or b == 7 else 'Vela'
                q.face([pano(i,j),pano(i,j+1),pano(i+1,j+1),pano(i+1,j)],m)
    else:
        for j in range(6):
            a, b = -1.+(j+.02)/3, -1.+(j+.98)/3
            rows = []
            for i in range(6):
                e = i/5
                (u,v,w), r = verga(a+(b-a)*e), .05+.055*sin(pi*e)
                rows.append([(u,v+r*cos(c),w-.7*r+r*sin(c)) for c in (k*pi/4 for k in range(8))])
            rings(q,rows,'Vela')
    p.draw(name,0,0,0)


rabelo('Rabelo 1',-5.4,-31.2,.12,1.02,'b83b1b')
rabelo('Rabelo 2',2.4,-30.4,.12,1.06,'e4aa19')
rabelo('Rabelo 3',10.6,-26.6,.36,1.,'2c6851')
rabelo('Rabelo 4',-13.8,-33.,.1,1.,'a42215')
rabelo('Rabelo 5',-1.53,-16.11,-.19,1.09,'bf3823',.46)


def passeio(name, x, d, turn, k, tinta):
    """A tour boat with a sun roof at the steps of the Ribeira."""
    p = city_parts()
    q = Plot(p,x,d,douro,turn,k)
    plan = ((-1.5,-.36),(.7,-.42),(1.3,-.24),(1.75,0),(1.3,.24),(.7,.42),(-1.5,.36))
    rings(q,[[(u*a,v*a,z+.1*max(0.,u-.6)) for u,v in plan] for z,a in ((-.14,.86),(.12,.95),(.3,1.))],tinta)
    rings(q,[[(u*1.01,v*1.02,z+.1*max(0.,u-.6)) for u,v in plan] for z in (.26,.33)],'Cal',False)
    q.block(-.3,0,.34,2.2,.6,.03,'Nogueira')
    for i in range(6):
        for s in (-1,1):
            q.block(-1.15+.36*i,s*.17,.44,.2,.2,.18,'c9512f' if tinta != 'a42215' else '3a6b8a')
            q.tube((-1.2+.44*i,s*.33,.34),(-1.2+.44*i,s*.33,.92),.012,'Cal',n=4)
    q.block(-.1,0,.94,2.5,.8,.04,'Cal')
    q.block(-.1,-.396,.922,2.48,.012,.047,tinta)
    for u in (-1.05,-.31,.43,1.01):
        q.vertical(u,-.302,.829,.924,.036,'Lampião',n=6)
    p.draw(name,0,0,0)


passeio('Barco de passeio 1',1.9,-1.05,.02,.92,'2f5f86')
passeio('Barco de passeio 2',5.9,-1.15,-.03,.92,'a42215')
passeio('Barco de passeio 3',-9.7,-.5,-.26,.86,'3d7a5a')


def valboeiro(p, x, d, turn, k, tinta):
    """A small rowing boat with raised ends."""
    q = Plot(p,x,d,douro,turn,k)
    secs = []
    for i in range(9):
        t = i/4-1
        w, r = .3*(1-.9*abs(t)**2.4), .3*abs(t)**2.6
        secs.append([(1.2*t,s*w*f,z+r) for s,f,z in
                     ((-1,1.,.2),(-1,.7,-.08),(1,.7,-.08),(1,1.,.2),(1,.86,.2),(1,.7,.05),(-1,.7,.05),(-1,.86,.2))])
    rings(q,secs,tinta)
    for u in (-.4,.3):
        q.block(u,0,.13,.14,.44,.03,'Carvalho')


p = city_parts()
for x,e,turn,k,tinta in ((-12.4,-.7,.05,1.,'2f5f86'),(-14.3,-.75,-.1,.95,'b83b1b'),(-14.9,-1.4,.12,1.05,'e9dcc3'),(-17.,-.7,0.,1.,'3d7a5a'),
                         (-19.4,-.75,.06,1.,'e4aa19'),(8.8,-.6,0.,1.,'2f5f86'),(10.,-.75,.06,.95,'e9dcc3')):
    x, d, t = sitio(x,e,turn)
    valboeiro(p,x,d,t,k,tinta)
p.draw('Valboeiros',0,0,0)


group('23  •  Praça e esplanadas')


def guarda_sol(p, x, d, z, r, m, chairs=3):
    """A parasol over a cafe table."""
    q = Plot(p,x,d,z,sorte.uniform(0,pi))
    q.vertical(0,0,0,.52,.014,'Cal',n=4)
    lathe(q,0,0,[(.42,r),(.45,r),(.6,.02)],m,8)
    lathe(q,0,0,[(.2,.1),(.225,.1)],'Cal',8)
    for i in range(chairs):
        a = 2*pi*i/chairs
        q.block(.19*cos(a),.19*sin(a),.07,.09,.09,.14,'Nogueira')
        q.block(.24*cos(a),.24*sin(a),.17,.03,.09,.12,'Nogueira')


p = city_parts()
fonte = -2.95,4.3
q = Plot(p,*fonte,.5,.2)
lathe(q,0,0,[(.0,.62),(.05,.62),(.05,.54),(.1,.54),(.1,.5)],'Granito claro',8,pi/8)
lathe(q,0,0,[(.1,.46),(.24,.46),(.24,.4),(.17,.4)],'Granito',8,pi/8)
lathe(q,0,0,[(.18,.41)]*2+[(.181,.0)],'Fjord',8,pi/8,caps=False)
q.vertical(0,0,.1,.3,.05,'Granito claro')
# The bronze cube stands on one corner.
k, c = .19, [(a,b,e) for e in (-1,1) for b in (-1,1) for a in (-1,1)]
def pousado(a, b, e):
    a, b = (a-b)*sqrt(.5), (a+b)*sqrt(.5)
    b, e = b*sqrt(1/3)-e*sqrt(2/3), b*sqrt(2/3)+e*sqrt(1/3)
    return k*a,k*b,.27+k*(sqrt(3)+e)
q.add([pousado(*v) for v in c],((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),'Bronze velho')
p.draw('Cubo da Ribeira',0,0,0)
p = city_parts()
toldos = ('Cal','c9512f','Vela','Cal','d99a3f','Vela')
for x,d in ((-4.2,2.),(-4.35,2.7),(-4.2,3.4),(-1.75,2.9),(-1.6,3.7),(-1.75,4.5),(-4.3,4.6),(-4.15,5.3),
            *((x,1.62+.14*sin(5*x)) for x in (.1,.75,1.4,3.3,3.95,4.6,6.6,7.25,7.9)),
            *((x,cais(x)+1.9) for x in (-5.6,-6.2,-7.6,-8.2,-8.8))):
    guarda_sol(p,x,d,.5,.29,sorte.choice(toldos))
for x,d in ((-9.6,-38.6),(-8.8,-39.6),(-7.9,-38.4),(-7.,-39.5),(3.4,-38.2),(4.3,-39.2),(5.2,-37.9),(6.1,-38.8),
            (-17.4,-40.6),(-16.4,-39.6),(-15.5,-40.7)):
    guarda_sol(p,x,d,gaia,.38,sorte.choice(toldos))
for run,z in ((((-10.2,-37.6),(-8.3,-37.3),(-6.4,-37.5)),gaia), (((2.8,-37.),(4.8,-36.7),(6.8,-36.4)),gaia),
              (((-4.5,5.9),(-3.1,6.),(-1.8,5.9)),.52)):
    for i,(x,d) in enumerate(run):
        p.vertical(x,d,z,z+.98,.016,'Ferro',n=4)
        if i:
            a, b = run[i-1]
            pts = [(a+(x-a)*j/8,b+(d-b)*j/8,z+.96-.2*sin(pi*j/8)) for j in range(9)]
            for q,r in zip(pts,pts[1:]):
                p.tube(q,r,.005,'Ferro',n=3)
            for q in pts[1:-1]:
                p.vertical(q[0],q[1],q[2]-.065,q[2]-.01,.026,'Globo',n=5)
p.draw('Esplanadas',0,0,0)
p = city_parts()
for x,d in ((-2.4,-37.2),(-12.9,-38.4),(8.2,-34.6)):
    for i,(a,z) in enumerate(((-.42,.24),(0.,.24),(.42,.24),(-.21,.6),(.21,.6),(0.,.95))):
        barril(p,x+a,d+.02*i,gaia+z,.6,'Carvalho' if i%2 else 'Nogueira',pi/2)
p.draw('Pipas de vinho',0,0,0)
trajes = ('c8553d','e9dcc3','35506b','d9a441','7d9a6a','f2ede2','8c4a5e','4f7c8f','2f3a45','e3b7a0')
strollers('Gente na Ribeira',7,[(x,cais(x)+.55+.35*sin(7*x),.5,1+round(1.5+1.4*sin(3*x))) for x in
          (-10.4,-9.2,-8.1,-6.9,-5.7,-4.4,-3.3,-2.2,-1.1,.2,1.3,2.5,3.7,4.8,6.,7.2,8.3,9.6,11.)]
          +[(-3.6,3.4,.5,3),(-2.4,3.1,.5,2),(-3.4,5.6,.5,2),(-2.2,5.4,.5,3)],trajes,.32)
strollers('Gente na Rua de São João',17,[(rua(d)+.42*sin(5*d),d,terra(rua(d),d),1+round(1.4+1.3*sin(3*d))) for d in
          (7.6,9.2,10.7,12.6,14.1,16.2,18.6,21.,24.,27.5)],trajes,.31)
strollers('Gente em Miragaia',19,[(*sitio(-11.6-1.5*i,1.1+.5*sin(4*i))[:2],.5,1+i%3) for i in range(8)],trajes,.32)
strollers('Gente no Terreiro da Sé',13,[(-1.9,20.4,4.73,3),(-.3,19.,4.73,2),(-1.3,18.2,4.73,3),(-2.2,21.7,4.73,2),(.1,17.4,4.73,2),
                                        (2.4,13.4,5.01,2),(5.3,13.1,5.01,3)],trajes,.32)
strollers('Gente em Gaia',9,[(x,linha(outra,x)-1.2-3.6*abs(sin(2*x)),gaia+.01,1+round(1.4+1.3*sin(5*x))) for x in
          (-21.5,-19.5,-18.1,-15.2,-14.2,-11.2,-10.2,-6.,-4.9,-3.9,-1.,-.1,.8,2.,5.,7.4,9.6,10.6,12.2,13.4)],trajes,.36)


def electrico(p, x, d, z, turn):
    """The old number 1 tram along the river."""
    q = Plot(p,x,d,z,turn)
    frieze(q,0,0,[(.1,1.5,.42),(.14,1.56,.46),(.4,1.56,.46)],'a8502f')
    q.block(0,0,.53,1.5,.44,.26,'Vela')
    frieze(q,0,0,[(.66,1.62,.5),(.7,1.58,.46),(.77,1.2,.3)],'Cal')
    for s in (0,1):
        f = Plot(q,0,0,0.,s*pi)
        for i in range(6):
            quad(f,(i-2.5)*.235,-.228,.44,.18,.18,'honey')
    q.tube((.2,0,.76),(-.5,0,1.24),.012,'Ferro',n=4)
    for u in (-.42,.42):
        q.block(u,0,.06,.36,.4,.12,'Ferro')


p = city_parts()
x, d, turn = sitio(-13.2,1.5)
electrico(p,x,d,.5,turn)
p.draw('Eléctrico 1',0,0,0)


group('24  •  Árvores')
crowns = Batch([foliage('Folha '+h,h) for h in
                ('2f4a2b','42642f','587d38','77963f','97aa4d','3a5540','6c8b4b','adb65e','26392c','375241')])
twigs, bosque = city_parts(), Random(41)
platano, camelia, pinho, cedro = (0,1,2,3,4), (8,0,5,1), (5,9,1,2), (8,9,5,0)


def rebento(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+bosque.uniform(-.4,.4), bosque.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*bosque.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],bosque.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,bosque.uniform(.35,1.05))
            e = q+(out*.3+side*bosque.choice((-.42,.42))+up*bosque.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*bosque.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],bosque.choice(shade[1:] if u > -.1 else shade[:2]))


def arvore(x, d, z, h, spread=1., shade=platano, sprigs=16, n=8):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+bosque.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*bosque.uniform(.16,.2)*(18/sprigs)**.36
        rebento(xyz(*c),k*spread,k,shade,n)
    span.finish()


def pinheiro(x, d, z, h):
    """An umbrella pine with a bare trunk under a flat crown."""
    span = TreeSpan(x,d,z,crowns,twigs)
    top = z+.72*h
    twigs.tube((x,d,z-.1),(x+.04*h,d,top),.026*h,'Bark',.016*h,6)
    for j in range(13):
        a, w = 2.4*j, .4*h*sqrt((j+.5)/13)
        c = x+.04*h+w*cos(a), d+w*sin(a), z+h*(.92-.12*(w/(.4*h))**2)
        twigs.tube((x+.04*h,d,top-.06*h),c,.011*h,'Bark',.004*h,4)
        rebento(xyz(*c),.16*h,.075*h,pinho,9)
    span.finish()


def cipreste(x, d, z, h):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.8*h),.022*h,'Bark',.004*h,5)
    for j in range(34):
        t, a = (j+.5)/34, 2.4*j
        w = h*.055*min(1.,4*(t+.06))*(1.06-t)**.5
        rebento(xyz(x+w*cos(a),d+w*sin(a),z+h*(.06+.9*t)),h*.1*(1.15-.75*t),h*.085,cedro,9)
    span.finish()


def bosquete():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .3


for x,d,h in ((-19.6,-45.4,2.5),(-16.2,-45.2,2.3),(-10.4,-44.6,2.4),(-7.2,-45.,2.2),(-3.6,-44.4,2.5),(-.4,-44.8,2.3),
              (2.8,-44.2,2.4),(8.6,-43.4,2.4),(11.8,-41.,2.3),(-9.4,-50.4,2.6),(7.6,-50.2,2.6),(1.4,-49.6,2.4)):
    arvore(x,d,margem_sul(x,d),h,1.12,sprigs=24,n=9)
bosquete()
for x,d,h in ((15.2,-31.2,2.2),(17.2,-31.6,2.6),(18.8,-28.,2.4),(20.6,-31.,2.7),(19.6,-24.4,2.2),(21.8,-26.4,2.6),
              (22.6,-21.6,2.4),(16.4,-35.4,2.7),(19.4,-36.4,2.8),(24.2,-24.,2.5),(14.2,-39.,2.5),(22.,-39.5,2.8)):
    (pinheiro if h > 2.55 else arvore)(x,d,margem_sul(x,d),h)
for i in range(56):
    x = 14.6+9.4*bosque.random()
    d = linha(outra,x)-3.6-(13. if i < 34 else 26.)*bosque.random()
    if all(hypot(x-a,d-b) > 1.7 for a,b in ((16.4,-36.4),(18.4,-35.6),(20.3,-34.8),(18.4,-28.5),(20.4,-27.3),(22.3,-25.9),
                                            (20.7,-42.3),(22.9,-41.5))):
        arvore(x,d,margem_sul(x,d)-.12,bosque.uniform(.7,1.15),1.5,bosque.choice((camelia,platano,camelia)),10,8)
bosquete()
for x,d,h in ((-13.4,5.3,1.9),(-12.2,6.2,2.),(-11.9,8.7,1.8),(-9.2,6.1,1.7),(-16.3,7.9,1.9),(-15.9,10.4,2.)):
    arvore(x,d,terra(x,d),h,1.1)
for x,d,h in ((-17.3,24.,2.2),(-18.6,22.2,2.1),(-20.2,23.4,2.3),(-21.6,25.2,2.1),(-16.4,27.6,2.3),(-23.,28.6,2.2),(-23.4,31.6,2.4),
              (-17.,34.4,2.5),(-19.4,35.6,2.7),(-21.8,35.,2.6),(-23.6,36.2,2.4),(-16.2,38.,2.6),(-18.6,39.,2.8),(-21.,39.4,2.9),
              (-23.6,40.6,2.7),(-24.4,44.4,2.8),(-22.2,43.4,3.)):
    (pinheiro if (x*7+d)%3 < 1. else cipreste if (x*7+d)%3 > 2.6 else arvore)(x,d,terra(x,d),h)
for u,v,h in ((-2.5,-1.5,1.3),(-1.3,-2.5,1.4),(.5,-2.8,1.2),(2.,-1.8,1.3),(-.5,-1.1,1.1),(1.2,.5,1.2),(-2.4,1.5,1.3),(.4,1.6,1.05)):
    x, d = morro[0]+u, morro[1]+v
    (arvore if h > 1.25 else pinheiro)(x,d,terra(x,d)+outeiro(hypot(u,v))-.1,h)
bosquete()
for i in range(6):
    x, d, _ = sitio(-15.6-1.45*i,1.7)
    arvore(x,d,terra(x,d),1.7+.2*sin(3.*i),1.05,sprigs=13)
bosquete()
for x,d,z,h in ((1.35,13.6,5.,1.35),(6.8,13.4,5.,1.45),(-2.35,21.3,4.7,1.35),(.45,18.4,4.7,1.25),(-2.2,18.6,4.7,1.2),
                (13.7,6.,0,1.2),(13.2,8.1,0,1.4),(14.3,9.4,0,1.5),(12.6,10.2,0,1.3),(15.6,7.3,0,1.3),(17.8,5.2,0,1.1),(20.6,6.4,0,1.3),
                (18.9,8.6,0,1.4),(23.2,7.8,0,1.4),(11.4,9.4,0,1.2),(8.,10.4,0,1.1),(16.6,10.3,0,1.3),(22.,11.,0,1.4),(10.9,7.6,0,1.),
                (9.3,6.6,0,1.)):
    arvore(x,d,z or terra(x,d),h,1.08,camelia if h < 1.3 else platano,16)
for x,d,z,h in ((2.3,13.3,5.,1.5),(5.5,13.1,5.,1.6),(-3.3,21.,2.6,2.2),(-3.1,18.1,2.2,2.)):
    cipreste(x,d,z,h)
bosquete()
# Ivy and camellias hang over the terraces.
for i in range(46):
    x = bosque.uniform(1.,7.1)
    rebento(xyz(x,12.95-.12*(x-1.),bosque.uniform(3.6,4.9)),.24,.17,camelia,6)
for i in range(22):
    t = bosque.random()
    x, d = (-2.95+.95*t,20.6-3.1*t) if i%2 else (-1.9+2.4*t,17.25-.95*t)
    rebento(xyz(x-.05,d-.08,bosque.uniform(3.,4.5)),.26,.2,camelia,6)
crowns.flush('Crown clusters • hera')


group('25  •  Varandas floridas')
flores = Batch([foliage('Sardinheira '+h,h) for h in ('4a6b35','6b8a45','d2382f','e35d6a','f2ece0','c9268c')])
for (x,d,z),turn,w in floreiras:
    tom = bosque.choice((2,2,3,3,4,5))
    for i in range(round(26*w)+4):
        a = (bosque.random()-.5)*w
        c = xyz(x+a*cos(turn)+bosque.uniform(-.03,.03),d+a*sin(turn)+bosque.uniform(-.03,.02),z+bosque.uniform(-.06,.05))
        e = c+xyz(bosque.uniform(-.05,.05),bosque.uniform(-.05,.01),bosque.uniform(-.07,.06))
        side = (e-c).cross(up).normalized()*.022
        flores.face([c,c.lerp(e,.5)-side,e,c.lerp(e,.5)+side],tom if i%5 > 1 else i%2)
flores.flush('Varandas • geraniums')


group('26  •  Candeeiros')
posts = []
for i,(x,d,z,h) in enumerate(((-9.6,1.4,.5,1.05),(-7.,.45,.5,1.05),(-4.9,.4,.5,1.05),(-1.3,.4,.5,1.05),(1.1,.4,.5,1.05),(3.6,.4,.5,1.05),
                              (6.1,.4,.5,1.05),(8.7,.45,.5,1.05),(11.4,.7,.5,1.05),(-4.4,3.9,.5,1.05),(-1.5,5.6,.5,1.05))):
    city_lamp(x,d,z,h,'double' if i in (2,6) else 'classic',power=9.)
    if i < 9:
        posts.append((x,d))
# São João. Small paper lanterns hang between the iron lamps.
festa = city_parts()
for j,((a,b),(x,d)) in enumerate(zip(posts,posts[1:])):
    n = round(2.45*(x-a))
    run = [(a+(x-a)*i/n,b+(d-b)*i/n,1.413-.143*sin(pi*i/n)) for i in range(n+1)]
    for left,right in zip(run,run[1:]):
        festa.tube(left,right,.006,'Ferro',n=4)
    for i,(u,v,h) in enumerate(run[1:-1]):
        m = ('Balão • cereja','Balão • limão','Balão • mar','Vela')[(i+3*j)%4]
        lathe(festa,u,v,[(h-.193,.036),(h-.139,.082),(h-.076,.08),(h-.035,.044)],m,8)
        festa.vertical(u,v,h-.035,h,.018,'Ferro',n=5)
        festa.vertical(u,v,h-.234,h-.193,.028,'Lampião',n=5)
festa.draw('São João • balões',0,0,0)
for d in (8.4,11.4,14.6,18.,21.6):
    for s in (-1,1):
        city_lamp(rua(d)+s*.62,d+.3*s,terra(rua(d),d),.95,'classic',power=8. if s > 0 else 0.)
for i in range(6):
    x, d, turn = sitio(-12.6-2.4*i,.7)
    city_lamp(x,d,.5,1.1,'classic',power=9. if i < 5 else 0.)
for x in (-18.4,-13.6,-8.2,-3.2,1.6,6.8,11.6):
    city_lamp(x,linha(outra,x)-.8,gaia,1.25,'double' if -5. < x < 3. else 'classic',power=17.)


def projetor(name, x, d, z, at, power, size=.3, tint='ffca86'):
    lamp(name,xyz(x,d,z),power,size,tint,xyz(*at))


for u in (1.6,3.7,5.9):
    projetor('Paço • projetor',u,11.4,5.2,(u,14.2,6.6),34.)
for u in (-2.3,-.4):
    projetor('Sé • projetor',u-.8,19.6,5.1,(u,22.6,7.4),58.)
q = Plot(city_parts(),se[0],se[1],4.7,se[2])
projetor('Sé • lanterna',*q.point(-1.1,2.6,3.),q.point(0.,3.8,3.7),14.)
projetor('Clérigos • projetor',-6.6,27.,5.6,(-5.75,29.5,7.),36.)
projetor('Clérigos • lanterna',-5.2,26.8,5.8,(-5.75,29.5,8.),26.)
projetor('Grilos • projetor',-1.1,8.7,3.6,(-.35,10.8,4.4),14.)
projetor('Bolsa • projetor',-12.2,5.4,2.4,(-10.9,8.6,3.2),22.)
projetor('São Francisco • projetor',-15.8,5.4,1.6,(-14.4,8.,2.6),16.)
q = Plot(city_parts(),*ponte[:2],0.,ponte[2])
for u in (raiz+1.4,raiz+5.,raiz+8.4,raiz+11.8):
    a, b = q.point(u,-1.5,1.3), q.point(u,0,3.2)
    projetor('Ponte • projetor',*a,b,42.,.3,'ffd59a')
cidade.stats()

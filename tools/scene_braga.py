"""Braga. The Sé above the roofs of the old town, with the stairway of Bom Jesus on its wooded hill and the dome of Sameiro.

The camera looks along 82 degrees, almost due east, from above Campo das Hortas outside the Arco da Porta Nova. North is on the left. The west
lies behind us, and by the rule for bearings under 90 degrees the evening sun stands on the left. From the cathedral (41.5499 N 8.4274 W) the
garden of Santa Bárbara lies at 36 degrees, the keep and the Arcada at 61, Bom Jesus at 82, Sameiro at 101, the Raio Palace at 113 and the Gerês
at 51. That order from left to right is kept, but the distances are drawn together: the keep stands 330 m from the Sé, Bom Jesus 4.2 km. The
Congregados and Bom Jesus are moved a little to the left, out from behind the towers.

The Sé shows its west front with the galilee between the two towers and, on the right, its south side. The palace of the archbishops turns its
back to us, so the garden shows behind the battlements. The Arcada faces the other way too, towards Praça da República. The stairway climbs from
west to east and shows its front. The street from the gate past the Sé runs on along the garden to Avenida Central at the foot of the hill.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 17.5, 224., 4.6
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, color, foliage

plots, sorte = Plots(), Random(1093)
lens = bd.Lens()
skyline = .447

for name,tone,shade in (
        ('Cal','f8f2e6','ddd3c2'), ('Reboco creme','f3e3c4','d5bd94'), ('Reboco amarelo','ecd08c','c9a25c'), ('Reboco rosa','e6bba6','c08d78'),
        ('Reboco ocre','dcaa68','b27e46'), ('Reboco azul','b4c8d2','87a0ae'), ('Reboco verde','c2cbab','959f7c'), ('Reboco cinza','d3ccc0','aaa193'),
        ('Reboco almagre','b9654c','8b4636'), ('Granito claro','cfc4b2','a59a89'), ('Granito escuro','8c8275','655d53'), ('Calcário','e9e0cf','c4b8a4'),
        ('Relva','8b9c5a','6b7f49'), ('Saibro','c3b08b','a18d69'), ('Quintal','8b8f55','6a6a3f'), ('Terra','7a6048','574332'),
        ('Zinco','a9aeae','7e8587')):
    surface(name,tone,.78,texture=(shade,(2.3,2.6,2.9),.013))
for name,tone,shade in (('Granito','b9ad9b','8d8272'), ('Granito velho','a69b8a','7b7164'), ('Muro','a89c89','7f7565')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.6,2.8,3.1),.018)),course=.16)
for name,tone,shade,w,l in (('Calçada','a2978a','8b8175',.34,.17), ('Lajeado','bdb2a1','a59a8a',.6,.36), ('Faixa','988e82','83796e',.34,.17)):
    city_paving(surface(name,tone,.8,texture=(shade,(1.1,1.2,1.3),.004)),w,l,-.1)
surface('Buxo','55763a',.9,texture=('30502a',(9.,9.,9.),.05))
surface('Tanque','4f8a92',.12,.1,('2f626d',(3.,3.,3.),.01))
for i,(tone,shade) in enumerate((('9fb060','8a9c50'),('c9bd74','b3a55e'),('86a052','728c44'),('b3b868','9da356'))):
    surface(f'Leira {i}',tone,.9,texture=(shade,(.8,.8,2.),.0))
surface('Tronco','6d5a48',.86,texture=('4a3c30',(9.,9.,1.6),.03))
surface('Asfalto','7a7672',.86,texture=('67625f',(2.,2.2,2.4),.008))
surface('Toldo vermelho','c0503f',.7)
surface('Toldo verde','4f7a5c',.7)
for name,tone,shade in (('Telha','bb6c45','8c4e33'), ('Telha nova','c87f53','9a5d3f'), ('Telha velha','a26e50','764d38'), ('Telha clara','c49068','95694b'),
                        ('Telha escura','905f48','64412f'), ('Telha musgo','99754f','6e5c3c')):
    city_pantiles(name,tone,shade)
surface('Ferro','2b312f',.45,.4)
surface('Bronze','6f6248',.45,.5,('4a4431',(3.,3.,2.),.012))
surface('Latão','e7bb62',.33,.43,('a7702f',(3.,2.,4.),.01))
surface('Damasco','ac2841',.69,texture=('741627',(8.,6.,2.),.014))
surface('Sombra','383230',.8)
surface('Portada','5a3b2a',.6,texture=('3a2519',(4.,4.,.6),.012))
surface('Verde garrafa','31533f',.6)
surface('Azul ferrete','35587c',.6)
surface('Sangue de boi','7e2f28',.6)
surface('Pano','fbf3e0',.72)
surface('Candeeiro','ffe0a6',.3,glow=5.4)
telhas = ('Telha','Telha nova','Telha velha','Telha clara','Telha escura','Telha musgo')
rebocos = ('Cal','Cal','Reboco creme','Reboco amarelo','Reboco rosa','Cal','Reboco ocre','Reboco azul','Reboco verde','Reboco cinza','Reboco almagre')
panes = ('cool','cool','cool','smoke','curtain','cool','honey','cool','amber','smoke')
portas = ('Portada','Verde garrafa','Sangue de boi','Portada','Azul ferrete','honey','amber','Portada','smoke','cool')
glows = []


def azulejo(name, tone, shade, figure, size=.15):
    """A tiled house front. Small diamonds repeat over the whole wall."""
    nt = surface(name,tone,.34,texture=(shade,(1.9,2.1,1.7),.004)).node_tree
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


azulejo('Azulejo azul','d9e3e8','b9cbd6','84a7c0')
azulejo('Azulejo cobalto','9fb9cf','7f9fbc','4f7ba3')
azulejo('Azulejo verde','cbd9bf','a8bf9c','7ba17c')
azulejo('Azulejo mel','efdaa8','d6bd7e','d2a552')
azulejos = ('Azulejo azul','Azulejo cobalto','Azulejo verde','Azulejo mel','Azulejo azul')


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


def quad(f, u, y, z, w, h, m):
    """An upright pane in the plane v = y. (u, z) is the middle of its lower edge."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def linha(points, t):
    """Height at t of a line through the points. It is level beyond both ends."""
    if t <= points[0][0]:
        return points[0][1]
    for (a,p),(b,q) in zip(points,points[1:]):
        if t < b:
            return p+(q-p)*(t-a)/(b-a)
    return points[-1][1]


# --- The map -----------------------------------------------------------------------------

porta_nova = -4.9,-26.2,-.1
se = 2.45,-2.2,-.2,1.08


def souto(d):
    """The middle of Rua D. Diogo de Sousa, which leads from the gate past the Sé and goes on as Rua do Souto."""
    return linha(((-27,-4.95),(-18,-4.5),(-12,-4.1),(-5,-3.65),(0,-3.35),(6,-3.15),(11,-2.95),(15,-3.05)),d)


def paio(d):
    """The middle of Rua D. Paio Mendes, in front of the cathedral."""
    return 1.3-.09*(d+13.)


def frente(x):
    """The houses that look on Campo das Hortas."""
    return -26.4-.1*(x+4.9)


def travessa(x):
    """The near side of the open ground before the Sé and the palace."""
    return -13.4-.14*(x+4.)


group('09  •  Ruas e largos')


def chao(name, x0, x1, d0, d1, step, z, m):
    nx, nd = round((x1-x0)/step), round((d1-d0)/step)
    grid_mesh(name,nx,nd,lambda i,j: xyz(x0+(x1-x0)*i/nx,d0+(d1-d0)*j/nd,z),m)


chao('Plain',-46.,46.,-66.,14.4,1.6,0.,'Calçada')


group('10  •  Sé de Braga')


def vao(f, u, y, z0, z1, W, w, h, t, m, steps=10, rise=None, lining=None):
    """A wall W wide from z0 to z1 and t thick, with an arched opening of w x h in its middle."""
    r, rise = w/2, rise or w/2
    spring = z0+h-rise
    curve = [(u+r*cos(pi*i/steps),spring+rise*sin(pi*i/steps)) for i in range(steps+1)]
    for v,o in ((y,1),(y+t,-1)):
        def plate(*pts):
            f.face([(a,v,b) for a,b in pts][::o],m)
        for a,b in ((z0,spring),(spring,z1)):
            plate((u-W/2,a),(u-r,a),(u-r,b),(u-W/2,b))
            plate((u+r,a),(u+W/2,a),(u+W/2,b),(u+r,b))
        for (a,b),(c,e) in zip(curve,curve[1:]):
            plate((c,e),(a,b),(a,z1),(c,z1))
    inner = lining or m
    for (a,b),(c,e) in zip(curve,curve[1:]):
        f.face([(a,y,b),(c,y,e),(c,y+t,e),(a,y+t,b)],inner)
    f.face([(u-r,y,z0),(u-r,y+t,z0),(u-r,y+t,spring),(u-r,y,spring)],inner)
    f.face([(u+r,y+t,z0),(u+r,y,z0),(u+r,y,spring),(u+r,y+t,spring)],inner)


def pinaculo(q, u, v, z, h, r, m='Granito claro'):
    lathe(q,u,v,[(z,r),(z+.16*h,r),(z+.2*h,.62*r),(z+.34*h,1.05*r),(z+.46*h,.6*r),(z+.94*h,.16*r),(z+h,.02)],m,6)


def cruz(q, u, v, z, h, m='Ferro', t=.035):
    q.block(u,v,z+h/2,t,t,h,m)
    q.block(u,v,z+.68*h,.52*h,t,t,m)


def ameias(q, a, b, z, m='Granito', k=.17, h=.24, deep=.16, cap=True):
    """Battlements from a to b on plan, each merlon under a small pyramid."""
    L = hypot(b[0]-a[0],b[1]-a[1])
    n = max(1,round(L/(1.9*k)))
    f = Plot(q,*a,z,atan2(b[1]-a[1],b[0]-a[0]))
    for i in range(n):
        u = (i+.5)*L/n
        f.block(u,0,h/2,k,deep,h,m)
        if cap:
            rings(f,[[(u+s*e*k/2,t*e*deep/2,w) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for w,e in ((h,1.),(h+.6*k,.04))],m)


def moldura(f, u, y, z, w, h, k, out, m):
    """A stone surround that stands out from the wall and shades the window in it."""
    ring = [(-w/2-k,-k),(w/2+k,-k),(w/2+k,h+k),(-w/2-k,h+k)], [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]
    vs = [(u+a,y-o,z+b) for o,r in ((out,0),(out,1),(0.,0),(0.,1)) for a,b in ring[r]]
    fs = []
    for i in range(4):
        j = (i+1)%4
        fs += [(i,j,4+j,4+i),(8+i,8+j,j,i),(4+i,4+j,12+j,12+i)]
    f.add(vs,fs,m)


def janelao(f, u, y, z, w, h, crown=.22):
    """A baroque window: broad surround with ears, a sill on brackets and a curved hood."""
    moldura(f,u,y,z,w,h,.1,.09,'Granito claro')
    quad(f,u,y-.012,z,w,h,'cool')
    for a in (-w/2+.02,0.,w/2-.02):
        quad(f,u+a,y-.022,z,.035,h,'joinery')
    for b in (.3,.62):
        quad(f,u,y-.024,z+b*h,w,.03,'joinery')
    f.block(u,y-.07,z-.13,w+.42,.18,.09,'Granito claro')
    for s in (-1,1):
        f.block(u+s*(w/2+.13),y-.05,z+.86*h,.09,.1,.3*h,'Granito claro')
        f.block(u+s*(w/2+.02),y-.05,z-.24,.1,.1,.15,'Granito claro')
    k = w/2+.24
    polygon(f,[(u-k,z+h+.13),(u+k,z+h+.13),(u+.72*k,z+h+.13+.45*crown),(u+.3*k,z+h+.13+.66*crown),(u,z+h+.13+1.35*crown),
               (u-.3*k,z+h+.13+.66*crown),(u-.72*k,z+h+.13+.45*crown)],y-.14,.14,'Granito claro')


def torre(q, side):
    """A west tower: two plain storeys, the baroque belfry with its bells and a pointed stone cap."""
    t, w = Plot(q,2.74*side,1.05), 2.1
    t.block(0,0,2.72,w,w,5.44,'Granito')
    t.block(0,0,.14,w+.22,w+.22,.28,'Granito claro')
    for i in (-1,1):
        for j in (-1,1):
            t.block(i*(w/2-.15),j*(w/2-.15),4.,.38,.38,7.6,'Granito claro')
    for z,h in ((2.8,.15),(5.42,.17)):
        t.block(0,0,z,w+.3,w+.3,h,'Granito claro')
        t.block(0,0,z-.12,w+.16,w+.16,.1,'Granito claro')
    for k in range(4):
        f = Plot(t,0,0,0,k*pi/2)
        vao(f,0,-w/2+.03,5.5,7.72,w-.1,.82,1.92,.36,'Granito',12)
        archivolt(f,0,-w/2-.06,7.01,.41,.41,.11,.1,'Granito claro',12)
        for s in (-1,1):
            f.block(s*.465,-w/2-.02,6.3,.11,.1,1.42,'Granito claro')
            f.block(s*.47,-w/2-.03,6.98,.18,.14,.08,'Granito claro')
        f.block(0,-w/2-.02,5.66,1.,.14,.14,'Granito claro')
        f.block(0,-w/2-.05,7.56,.2,.14,.24,'Granito claro')
        if k in (0,1,3):
            janelao(f,0,-w/2,3.45,.5,1.12)
            moldura(f,0,-w/2,1.25,.34,.66,.08,.07,'Granito claro')
            quad(f,0,-w/2-.012,1.25,.34,.66,'Sombra')
            for a in (-.085,0.,.085):
                quad(f,a,-w/2-.022,1.25,.018,.66,'Ferro')
            for b in (.2,.42):
                quad(f,0,-w/2-.024,1.25+b,.34,.018,'Ferro')
    t.block(0,0,5.5,w-.2,w-.2,.1,'Granito escuro')
    t.block(0,0,7.05,.12,w-.5,.12,'Portada')
    lathe(t,0,0,[(6.18,.362),(6.26,.358),(6.32,.288),(6.47,.228),(6.74,.177),
                 (6.84,.16),(6.9,.12),(6.95,.043),(7.02,.043)],'Bronze',16)
    lathe(t,0,0,[(6.23,.367),(6.287,.348),(6.32,.296)],'Latão',16)
    lathe(t,0,0,[(6.008,.028),(6.064,.077),(6.117,.046),(6.202,.024)],'Bronze',8)
    t.block(0,0,7.02,.816,.121,.137,'Portada')
    frieze(t,0,0,[(7.66,w+.08,w+.08),(7.76,w+.18,w+.18),(7.88,w+.44,w+.44),(7.98,w+.5,w+.5),(8.02,w+.44,w+.44)],'Granito claro')
    t.block(0,0,8.1,w+.02,w+.02,.18,'Granito')
    for i in (-1,1):
        for j in (-1,1):
            pinaculo(t,i*.98,j*.98,8.02,1.05,.15)
    lathe(t,0,0,[(8.15,.97),(8.3,.99),(8.52,.93),(8.82,.75),(9.16,.52),(9.55,.33),(10.,.18),(10.34,.09)],'Granito velho',8,pi/8)
    for k in range(8):
        a = k*pi/4+pi/8
        rows = [(8.3,1.),(8.52,.94),(8.82,.76),(9.16,.53),(9.55,.34),(10.,.19),(10.34,.09)]
        for (z,r),(y,p) in zip(rows,rows[1:]):
            t.tube((r*cos(a),r*sin(a),z),(p*cos(a),p*sin(a),y),.035,'Granito claro',n=4)
    lathe(t,0,0,[(10.3,.09),(10.38,.17),(10.48,.17),(10.56,.05)],'Granito claro',8)
    cruz(t,0,0,10.5,.72)


def galile(q):
    """The front between the towers: three arches with iron gates, a row of windows and a curved gable."""
    y = .12
    for u,W,w,h in ((-1.17,1.02,.66,1.86),(0.,1.32,.98,2.2),(1.17,1.02,.66,1.86)):
        vao(q,u,y,0.,2.72,W,w,h,.42,'Granito',12)
        archivolt(q,u,y-.07,h-w/2,w/2,w/2,.1,.1,'Granito claro',12)
        for s in (-1,1):
            lathe(q,u+s*(w/2+.05),y-.03,[(0.,.1),(.16,.1),(.2,.06),(h-w/2-.1,.06),(h-w/2-.04,.1),(h-w/2+.03,.1)],'Granito claro',8)
        n = 9 if w > .8 else 6
        for i in range(n):
            a = u+((i+.5)/n-.5)*(w-.04)
            top = h-w/2+sqrt(max(0.,(w/2)**2-(a-u)**2))-.16
            quad(q,a,y+.2,.02,.022,top,'Ferro')
        for z in (.1,.62,h-w/2):
            quad(q,u,y+.19,z,w,.035,'Ferro')
        for k in range(-2,3):
            a = u+k*w*.168
            quad(q,a,y+.177,.569,.032,.111,'Latão')
            for s in (-1,1):
                q.tube((a,y+.167,h-w/2-.016),(a+s*.048,y+.167,h-w/2+.122),.016,'Ferro',.009,4)
        for k in range(7):
            a = (k+.5)*pi/7
            r = w/2+.106
            q.tube((u+r*cos(a),y-.029,h-w/2+r*sin(a)),
                   (u+r*cos(a),y-.166,h-w/2+r*sin(a)),.079 if k==3 else .048,'Granito claro',n=6)
    q.block(0,1.95,1.36,3.36,.1,2.72,'Granito velho')
    arch(q,0,1.89,.02,.84,1.7,.42,'honey',10)
    for s in (-1,1):
        quad(q,s*.2,1.88,.02,.36,1.18,'Portada')
    q.block(0,1.1,.03,3.36,1.8,.06,'Lajeado')
    q.block(0,1.,2.78,3.36,2.,.14,'Granito claro')
    for s in (-1,1):
        # The slender buttresses between the arches end in pinnacles.
        q.block(s*.66,y-.05,1.42,.13,.17,2.84,'Granito claro')
        pinaculo(q,s*.66,y-.05,2.84,.6,.09)
    q.block(0,1.1,4.1,3.36,1.7,2.6,'Granito')
    for i in range(17):
        q.block((i-8)*.2,y+.02,3.02,.075,.09,.3,'Granito claro')
    q.block(0,y+.02,3.2,3.36,.16,.07,'Granito claro')
    janelao(q,0.,.25,3.42,.66,1.24,.26)
    for s in (-1,1):
        janelao(q,s*1.12,.25,3.52,.44,1.02,.2)
        pano(q,s*1.124,-.066,3.539,.54,1.103)
    # Set a carved shield above the iron gates.
    brasao(q,0.,-.034,2.849,.409)
    q.block(0,1.,5.42,3.4,2.02,.17,'Granito claro')
    q.block(0,1.,5.3,3.4,1.88,.1,'Granito claro')
    gable = [(1.66,5.5),(1.58,5.8),(1.24,5.94),(1.06,6.2),(.98,6.6),(.74,6.86),(.42,6.98),(.2,7.18),(0.,7.24)]
    polygon(q,[(-1.66,5.5),(1.66,5.5)]+gable[1:]+[(-u,z) for u,z in gable[-2:0:-1]],.2,.5,'Granito')
    for s in (-1,1):
        for (a,b),(c,e) in zip(gable,gable[1:]):
            q.tube((s*a,.154,b),(s*c,.154,e),.075,'Granito claro',n=5)
        pinaculo(q,s*1.5,.42,5.86,.8,.12)
        lathe(q,s*.62,.12,[(5.62,.09),(6.3,.075),(6.34,.12),(6.42,.12)],'Granito claro',8)
    arch(q,0,.185,5.7,.7,1.,.35,'Sombra',10)
    archivolt(q,0,.1,6.35,.35,.35,.1,.12,'Granito claro',10)
    for r,z,h in ((.2,5.72,.62),):
        # Santa Maria de Braga in her niche.
        lathe(q,0,.12,[(z,r),(z+.1,.9*r),(z+.55*h,.55*r),(z+.8*h,.72*r),(z+.98*h,.3*r)],'Calcário',8)
        lathe(q,0,.1,[(z+.95*h,.05),(z+1.04*h,.095),(z+1.2*h,.095),(z+1.3*h,.03)],'Calcário',8)
    lathe(q,0,.4,[(7.2,.12),(7.3,.16),(7.4,.08)],'Granito claro',8)
    cruz(q,0,.4,7.38,.66,'Granito claro',.07)


def pano(q,x,y,z,w,h):
    """Folded damask over the sill, with a gold hem and a stitched lozenge."""
    def at(i,t):
        return x+w*(i/12-.5),y-.038*cos(i*pi/2)-.071*sin(pi*t),z-h*t-.108*sin(pi*i/12)
    for i in range(12):
        for lo,hi,m in ((0.,.5,'Damasco'),(.5,.909,'Damasco'),(.909,.952,'Latão'),(.952,1.,'Damasco')):
            q.face([at(i,hi),at(i+1,hi),at(i+1,lo),at(i,lo)],m)
    q.tube((x-w*.57,y,z),(x+w*.57,y,z),.032,'Latão',n=7)
    for s in (-1,1):
        q.tube((x+w*.542*s,y,z),(x+w*.542*s,y+.336,z),.025,'Ferro',n=5)
    q.face([(x,y-.123,z-.729*h),(x+w*.244,y-.134,z-.562*h),(x,y-.118,z-.399*h),
            (x-w*.244,y-.134,z-.562*h)],'Latão')


def brasao(q,x,y,z,r):
    """Small relief with a coronet, bosses and leaf-shaped supports."""
    f = Plot(q,x,y,z,scale=r)
    shape = [(0,-1.),(.59,-.61),(.734,-.26),(.734,.575),(.255,.545),
             (0,.703),(-.255,.545),(-.734,.575),(-.734,-.26),(-.59,-.61)]
    for k,front,stone in ((1.,-.11,'Granito claro'),(.792,-.179,'Granito escuro')):
        polygon(f,[(u*k,v*k) for u,v in shape],front,.196,stone)
    for s in (-1,1):
        for k in range(3):
            f.tube((s*.52,-.036,-.694+.223*k),(s*(.83+.155*k),-.074,-.322+.322*k),
                   .063,'Granito claro',.158,6)
    for u,v in ((0.,.24),(.286,-.048),(-.286,-.048),(0.,-.369),(0.,-.048)):
        f.tube((u,-.138,v),(u,-.23,v),.112,'Calcário',.076,6)
    f.block(0,-.048,.687,1.072,.306,.171,'Granito claro')
    for i in range(-2,3):
        f.tube((.178*i,-.071,.749),(.248*i,-.071,1.11-.067*abs(i)),.061,'Latão',.107,6)


def duas_aguas(q, u0, u1, v0, v1, z, rise, m, along='v', wall='Granito', over=.1):
    """A gabled roof over a rectangle on plan, with its ridge along u or v."""
    if along == 'v':
        a, b, c, e, p = u0, u1, v0, v1, lambda s,t,w: (s,t,w)
    else:
        a, b, c, e, p = v0, v1, u0, u1, lambda s,t,w: (t,s,w)
    o, mid, flip = 1 if along == 'v' else -1, (a+b)/2, 2*rise/(b-a)
    low = z-over*flip
    q.face([p(a-over,c-.04,low),p(mid,c-.04,z+rise),p(mid,e+.04,z+rise),p(a-over,e+.04,low)][::-o],m)
    q.face([p(b+over,c-.04,low),p(mid,c-.04,z+rise),p(mid,e+.04,z+rise),p(b+over,e+.04,low)][::o],m)
    for t,k in ((c,o),(e,-o)):
        q.face([p(a,t,z),p(b,t,z),p(mid,t,z+rise-.02)][::k],wall)
    q.tube(p(mid,c-.04,z+rise),p(mid,e+.04,z+rise),.05,'Telha clara',n=5)


def nave(q):
    """The body of the church: three naves, the transept, the late Gothic choir, the chapels and the cloister."""
    q.block(0,6.2,2.1,3.2,8.4,4.2,'Granito velho')
    q.block(0,6.2,4.14,3.4,8.4,.12,'Granito claro')
    duas_aguas(q,-1.6,1.6,2.,10.4,4.2,.86,'Telha velha')
    for s in (-1,1):
        q.block(s*2.35,5.6,1.45,1.5,7.2,2.9,'Granito velho')
        a, b = s*3.2, s*1.6
        q.face([(a,2.,2.86),(b,2.,3.66),(b,9.2,3.66),(a,9.2,2.86)][::-s],'Telha')
        q.block(s*3.1,5.6,2.84,.16,7.2,.14,'Granito claro')
        f = Plot(q,0,0,0,s*pi/2)
        for i in range(5):
            v = 2.7+1.25*i
            f.block(s*v,-3.17,1.3,.26,.2,2.6,'Granito claro')
            arch(f,s*(v+.62),-3.115,1.2,.26,1.05,.13,'cool',6)
            archivolt(f,s*(v+.62),-3.15,2.12,.13,.13,.06,.05,'Granito claro',6)
            quad(f,s*(v+.62),-1.615,3.76,.24,.3,'cool')
    q.block(0,9.3,2.1,8.4,2.3,4.2,'Granito velho')
    q.block(0,9.3,4.14,8.56,2.46,.12,'Granito claro')
    duas_aguas(q,-4.2,4.2,8.15,10.45,4.2,.82,'Telha','u','Granito velho')
    for s in (-1,1):
        f = Plot(q,0,9.3,0,s*pi/2)
        moldura(f,0,-4.2,1.7,.56,1.5,.1,.08,'Granito claro')
        quad(f,0,-4.212,1.7,.56,1.5,'cool')
        for a in (-1.06,1.06):
            f.block(a,-4.24,2.1,.3,.2,4.2,'Granito claro')
            pinaculo(f,a,-4.16,4.2,.8,.13)
        quad(q,s*2.6,8.135,3.,.34,.8,'cool')
    # João de Castilho's choir with its parapet of open stone and its forest of pinnacles.
    q.block(0,12.5,2.6,3.5,4.2,5.2,'Granito')
    q.block(0,12.5,5.16,3.74,4.4,.14,'Granito claro')
    q.block(0,12.5,5.24,3.3,4.,.06,'Telha escura')
    for a,b,n in (((-1.8,10.45),(1.8,10.45),12),((-1.8,14.6),(1.8,14.6),12),((-1.8,10.45),(-1.8,14.6),14),((1.8,10.45),(1.8,14.6),14)):
        f = Plot(q,*a,5.2,atan2(b[1]-a[1],b[0]-a[0]))
        L = hypot(b[0]-a[0],b[1]-a[1])
        for i in range(n):
            u, k = (i+.5)*L/n, L/n
            f.block(u-.36*k,0,.2,.05,.07,.36,'Granito claro')
            f.tube((u-.4*k,0,.05),(u+.4*k,0,.36),.026,'Granito claro',n=4)
            f.tube((u-.4*k,0,.36),(u+.4*k,0,.05),.026,'Granito claro',n=4)
        f.block(L/2,0,.41,L,.12,.07,'Granito claro')
    for s in (-1,1):
        for v in (10.5,11.9,13.2,14.55):
            q.block(s*1.86,v,2.75,.36,.36,5.5,'Granito claro')
            pinaculo(q,s*1.86,v,5.5,1.35,.2)
        pinaculo(q,s*.62,10.48,5.6,.9,.13)
        f = Plot(q,0,12.5,0,s*pi/2)
        for v in (-1.3,0.,1.3):
            arch(f,v,-1.762,2.3,.5,2.1,.4,'cool',8)
            archivolt(f,v,-1.8,4.,.25,.4,.08,.06,'Granito claro',8)
        q.block(s*2.6,12.,1.5,1.5,2.6,3.,'Granito velho')
        duas_aguas(q,min(s*1.75,s*3.4),max(s*1.75,s*3.4),10.6,13.3,3.,.5,'Telha','v','Granito velho')
    # Chapels of the Kings, São Geraldo and Nossa Senhora da Glória on the north side.
    for u,v,w,l,h in ((-4.15,4.2,1.8,2.7,3.05),(-4.75,6.75,2.5,2.1,2.5),(-5.35,9.1,1.9,2.3,3.9)):
        q.block(u,v,h/2,w,l,h,'Granito')
        q.block(u,v,h-.04,w+.16,l+.16,.12,'Granito claro')
        a, b = w/2, l/2
        for p,r in (((u-a,v-b),(u+a,v-b)),((u-a,v+b),(u+a,v+b)),((u-a,v-b),(u-a,v+b)),((u+a,v-b),(u+a,v+b))):
            ameias(q,p,r,h)
        rings(q,[[(u+i*a*k,v+j*b*k,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,k in ((h,.86),(h+.42,.05))],'Telha velha')
        for o in (-.24*w,.24*w):
            arch(q,u+o,v-b-.012,.48*h,.3,.36*h,.24,'cool',8)
            archivolt(q,u+o,v-b-.05,.84*h-.24,.15,.24,.06,.06,'Granito claro',8)
    q.block(-5.1,12.6,1.5,3.,4.2,3.,'Cal')
    q.block(-5.1,12.6,2.95,3.16,4.36,.12,'Granito claro')
    duas_aguas(q,-6.6,-3.6,10.5,14.7,3.,.8,'Telha clara','v','Cal')


def claustro(q, u, v, w, l, h, wall='Cal', yard='Relva'):
    """Two low storeys of arcades around a green court."""
    k = 1.3
    q.block(u,v,.04,w-2*k,l-2*k,.05,yard)
    for a,b,p,r in ((u,v-l/2+k/2,w,k),(u,v+l/2-k/2,w,k),(u-w/2+k/2,v,k,l-2*k),(u+w/2-k/2,v,k,l-2*k)):
        q.block(a,b,h/2,p,r,h,wall)
    out, inner = [(-w/2-.1,-l/2-.1),(w/2+.1,-l/2-.1),(w/2+.1,l/2+.1),(-w/2-.1,l/2+.1)], [(-w/2+k+.1,-l/2+k+.1),(w/2-k-.1,-l/2+k+.1),(w/2-k-.1,l/2-k-.1),(-w/2+k+.1,l/2-k-.1)]
    top = [((a+c)/2,(b+e)/2) for (a,b),(c,e) in zip(out,inner)]
    rings(q,[[(u+a,v+b,z) for a,b in ring] for ring,z in ((out,h-.05),(out,h),(top,h+.42))],'Telha',False)
    rings(q,[[(u+a,v+b,z) for a,b in ring] for ring,z in ((top,h+.42),(inner,h))],'Telha nova',False)
    for i in range(4):
        q.tube((u+top[i][0],v+top[i][1],h+.42),(u+top[(i+1)%4][0],v+top[(i+1)%4][1],h+.42),.04,'Telha clara',n=5)
        q.tube((u+out[i][0],v+out[i][1],h),(u+top[i][0],v+top[i][1],h+.42),.035,'Telha clara',n=5)
    back = Plot(q,u,v+l/2-k,0.)
    n = max(2,round((w-2*k)/.55))
    for i in range(n):
        a = ((i+.5)/n-.5)*(w-2*k)
        arch(back,a,-.012,.05,.34,.36*h,.17,'Sombra',8)
        archivolt(back,a,-.05,.05+.36*h-.17,.17,.17,.05,.05,'Granito claro',8)
        quad(back,a,-.012,.6*h,.24,.26*h,'cool')
    f = Plot(q,u,v-l/2,0.)
    n = max(3,round(w/.8))
    for i in range(n):
        a = ((i+.5)/n-.5)*w
        for z,e in ((.16*h,.24*h),(.58*h,.28*h)):
            moldura(f,a,0.,z,.28,e,.05,.04,'Granito claro')
            quad(f,a,-.01,z,.28,e,sorte.choice(panes))
    f = Plot(q,u+w/2,v,0.,pi/2)
    n = max(3,round(l/.8))
    for i in range(n):
        a = ((i+.5)/n-.5)*l
        for z,e in ((.16*h,.24*h),(.58*h,.28*h)):
            quad(f,a,-.008,z-.04,.36,e+.08,'Granito claro')
            quad(f,a,-.016,z,.28,e,sorte.choice(panes))


p = city_parts()
q = Plot(p,*se[:2],0.,se[2],se[3])
for s in (-1,1):
    torre(q,s)
    pano(q,2.74*s,-.112,3.473,.77,1.4)
galile(q)
nave(q)
claustro(q,5.15,5.1,3.7,5.6,1.95)
for i in range(3):
    q.block(0,-.12-.2*(2-i),.05+.03*i,5.6-.3*(2-i),.9,.06,'Lajeado')
p.draw('Sé de Braga',0,0,0)
for u,v,w,l in ((0,7.3,7.7,15.),(-4.9,8.4,3.6,12.8),(5.15,5.1,3.9,5.8)):
    x, d, _ = q.point(u,v)
    plots.reserve(x,d,w*se[3],l*se[3],se[2],fixed=True)


group('11  •  Casario')


def janela(f, u, z, w, h, trim, detail=2, glass=None):
    """A sash window in the wall v = 0."""
    glass = glass or sorte.choice(panes)
    if detail < 2:
        quad(f,u,-.012,z-.04,w+.09,h+.08,trim)
        quad(f,u,-.022,z,w,h,glass)
        quad(f,u,-.028,z,.022,h,'joinery')
        return
    moldura(f,u,0.,z,w,h,.05,.045,trim)
    quad(f,u,-.008,z,w,h,glass)
    for a in (-w/2+.012,0.,w/2-.012):
        quad(f,u+a,-.016,z,.022,h,'joinery')
    for b in (.36*h,.68*h):
        quad(f,u,-.018,z+b-.01,w,.02,'joinery')


def varanda(f, u, z, w, reach=.17, h=.25):
    """An iron balcony on a thin slab of granite."""
    f.block(u,-reach/2,z-.025,w,reach,.05,'Granito claro')
    f.block(u,-reach+.012,z+h,w,.022,.022,'Ferro')
    n = max(4,round(w/.075))
    for i in range(n+1):
        quad(f,u+(i/n-.5)*(w-.02),-reach+.012,z,.013,h,'Ferro')
    for s in (-1,1):
        f.block(u+s*(w/2-.011),-reach/2,z+h,.022,reach,.022,'Ferro')


def telhado(q, w, l, z, rise, m, style='quatro', o=.09, wall='Cal'):
    """Tiles over a plan of w x l whose front is at v = 0."""
    a, b = w/2+o, l/2+o
    if style == 'duas':
        duas_aguas(q,-w/2,w/2,0.,l,z,rise,m,'u',wall,o)
        return
    e, g = (max(.03,a-.82*b),.01) if w >= l else (.01,max(.03,b-.82*a))
    base = [(-a,l/2-b),(a,l/2-b),(a,l/2+b),(-a,l/2+b)]
    rings(q,[[(u,v,z-.05) for u,v in base],[(u,v,z) for u,v in base],
             [(-e,l/2-g,z+rise),(e,l/2-g,z+rise),(e,l/2+g,z+rise),(-e,l/2+g,z+rise)]],m)
    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
        q.tube((i*a,l/2+j*b,z+.01),(i*e,l/2+j*g,z+rise),.028,'Telha clara',n=5)
    q.tube((-e,l/2-g,z+rise),(e,l/2+g,z+rise),.034,'Telha clara',n=5)


def claraboia(q, u, v, z, r=.17):
    """A glazed lantern over the stairwell. It glows at night."""
    lathe(q,u,v,[(z-.25,r*1.05),(z+.06,r*1.05)],'Zinco',8,pi/8)
    lathe(q,u,v,[(z+.06,r),(z+.17,r)],'honey',8,pi/8)
    lathe(q,u,v,[(z+.17,r*1.12),(z+.2,r*1.1),(z+.33,.02)],'cool',8,pi/8)


def chamine(q, u, v, z0, z1, w=.17):
    q.block(u,v,(z0+z1)/2,w,1.7*w,z1-z0,sorte.choice(('Cal','Reboco cinza','Granito claro','Telha velha')))
    q.block(u,v,z1,1.3*w,2.*w,.04,'Granito claro')
    for s in (-1,1):
        q.block(u,v+s*.06,z1+.06,.07,.07,.1,'Telha velha')


def casa(p, lote):
    """A town house. (x, d) is the middle of its front, free lists the flanks that nobody has built against."""
    x, d, w, l, turn, s, floors, r = (lote[k] for k in ('x','d','w','l','turn','s','floors','r'))
    detail, wall, free = lote['detail'], lote['wall'], lote['free']
    q, h = Plot(p,x,d,0.,turn), floors*s+.1
    bays, trim = lote.get('bays') or max(2,round(w/.72)), 'Granito claro'
    q.block(0,l/2,h/2,w,l,h,'Cal' if wall.startswith('Azulejo') else wall)
    sides = ((q,w,0),(Plot(q,0,l,0.,pi),w,1),(Plot(q,w/2,l/2,0.,pi/2),l,2),(Plot(q,-w/2,l/2,0.,-pi/2),l,3))
    for f,span,k in sides:
        facing = (cos(turn),-cos(turn),-sin(turn),sin(turn))[k]
        if facing < .06 or k > 1 and 'du'[k-2] not in free:
            continue
        n = bays if k < 2 else max(2,round(span/.95))
        t = span/n
        if k == 0 and wall.startswith('Azulejo'):
            quad(f,0,-.006,0.,w,h,wall)
        if k == 0:
            quad(f,0,-.012,0.,w,s,'Granito claro' if r.random() < .5 else 'Cal')
            for a in (-1,1):
                f.block(a*(w/2-.052),-.01,h/2,.09,.05,h-.01,trim)
            f.block(0,-.02,s+.02,w+.02,.08,.05,trim)
            balcony = r.choice((0,1,1,2,2,3))
        for j in range(floors):
            for i in range(n):
                u = ((i+.5)/n-.5)*span*(.95 if n > 1 else 1.)
                if j == 0 and k == 0:
                    a, b = min(.5*t,.42), .78*s
                    if detail > 1:
                        moldura(f,u,-.01,.06,a,b-.06,.05,.05,trim)
                    else:
                        quad(f,u,-.018,.0,a+.1,b+.05,trim)
                    quad(f,u,-.026 if detail < 2 else -.02,.0,a,b,r.choice(portas))
                elif k == 0:
                    tall = balcony and (balcony == 3 or j == 1)
                    a = min(.48*t,.33)
                    janela(f,u,j*s+(.12 if tall else .2),a,(.72 if tall else .54)*s,trim,detail)
                    if tall and balcony != 2:
                        varanda(f,u,j*s+.1,a+.18)
                elif r.random() < .86:
                    janela(f,u,j*s+.2,min(.42*t,.3),.5*s,'Granito claro' if r.random() < .7 else 'Cal',1)
            if k == 0 and balcony == 2 and j == 1:
                varanda(f,0,j*s+.1,.9*w)
    q.block(0,l/2,h-.04,w+.09,l+.09,.1,trim if r.random() < .7 else 'Cal')
    q.block(0,l/2,h+.01,w+.13,l+.13,.04,'Cal')
    rise = (.27*l if lote['style'] == 'duas' else .34*min(w,l))*r.uniform(.92,1.1)
    telhado(q,w,l,h+.05,rise,lote['roof'],lote['style'],.1,'Cal' if wall.startswith('Azulejo') else wall)
    if r.random() < .3:
        claraboia(q,r.uniform(-.08,.08)*w,.5*l,h+rise)
    elif detail > 1 and r.random() < .3 and lote['style'] == 'quatro' and w > 1.7:
        # A tiled attic room with a gable of its own.
        z, e = h+.36*rise, .3
        for sign in ((0,) if cos(turn) > 0 else (1,)):
            f = Plot(q,0,l,0.,pi) if sign else q
            f.block(0,.62*l/2,z+.16,.62,.5*l,.46,'Cal')
            duas_aguas(f,-.31,.31,.31*l-.25*l,.56*l,z+.39,.2,lote['roof'],'v','Cal',.06)
            g = Plot(f,0,.06*l)
            janela(g,0,z+.02,.26,e,trim,1)
    for i in range(r.choice((1,1,2))):
        u, v = (.34 if i else -.34)*w, l*r.uniform(.3,.75)
        chamine(q,u,v,h,h+rise*.55+r.uniform(.3,.5))


lotes = []


def fila(name, seed, points, *, floors=(2,3,3), w=(1.45,2.3), l=(2.3,2.9), s=(.58,.66), detail=2, gaps=0., tiles=.24, step=.1, sway=.04,
         skip=None, styles=('quatro','duas','quatro','duas','duas')):
    """Plan houses side by side along the points. Their fronts look to the right of that direction."""
    r = Random(seed)
    run = [0.]
    for (x,d),(u,v) in zip(points,points[1:]):
        run.append(run[-1]+hypot(u-x,v-d))
    xs, ds = list(zip(run,(q[0] for q in points))), list(zip(run,(q[1] for q in points)))
    at, last = 0., (None,None)
    k, m = r.uniform(*w), r.uniform(*l)
    while at+k < run[-1]+.2:
        a, b, c, e = linha(xs,at), linha(ds,at), linha(xs,at+k), linha(ds,at+k)
        t = atan2(e-b,c-a)
        o = r.uniform(-step,step)
        x, d = (a+c)/2-o*sin(t), (b+e)/2+o*cos(t)
        i, j = x-sin(t)*m/2, d+cos(t)*m/2
        if skip and skip(i,j) or not plots.fits(i,j,k-.06,m-.06,t):
            at += .2
            continue
        plots.reserve(i,j,k,m,t,fixed=True)
        wall = r.choice([q for q in (azulejos if r.random() < tiles else rebocos) if q != last[0]])
        roof = r.choice([q for q in telhas if q != last[1]])
        last = wall, roof
        lotes.append(dict(name=name,x=x,d=d,w=k-.01,l=m,turn=t+r.uniform(-sway,sway),s=r.uniform(*s),floors=r.choice(floors),r=Random(r.random()),
                          detail=detail,wall=wall,roof=roof,style=r.choice(styles)))
        at += k+(r.uniform(.5,1.3) if r.random() < gaps else 0.)
        k, m = r.uniform(*w), r.uniform(*l)


def erguer():
    """Build what fila() has planned. By now every house knows its neighbours."""
    parts = {}
    for lote in lotes:
        x, d, w, l, t = (lote[k] for k in ('x','d','w','l','turn'))
        def open_at(u, v):
            return plots.fits(x+u*cos(t)-v*sin(t),d+u*sin(t)+v*cos(t),.3,.6*l,t)
        lote['free'] = ('d' if open_at(w/2+.34,l/2) else '')+('u' if open_at(-w/2-.34,l/2) else '')
        casa(parts.setdefault(lote['name'],city_parts()),lote)
    for name,p in parts.items():
        p.draw(name,0,0,0)


def reta(f, a, b, n=8):
    return [(a+(b-a)*i/n,f(a+(b-a)*i/n)) for i in range(n+1)]


def vertical(f, a, b, n=8):
    return [(f(a+(b-a)*i/n),a+(b-a)*i/n) for i in range(n+1)]


arco_w = 2.5
x, d, t = porta_nova
plots.reserve(x,d+.7,arco_w,1.6,t,fixed=True)
viela = lambda d: -12.2-.05*(d+13.)     # Rua dos Biscainhos
beco = lambda d: 10.2-.1*(d+13.)
fila('Campo das Hortas',11,reta(frente,-20.,-13.4),floors=(2,3,3),w=(1.7,2.5))
fila('Campo das Hortas',12,reta(frente,-11.6,porta_nova[0]-arco_w/2),floors=(3,3,2),w=(1.6,2.3),tiles=.36)
fila('Campo das Hortas',13,reta(frente,porta_nova[0]+arco_w/2,beco(-26.)-.55),floors=(3,2,3,3),w=(1.6,2.4),tiles=.36)
fila('Campo das Hortas',14,reta(frente,beco(-26.)+.5,24.),floors=(2,3,3),w=(1.7,2.5))
for name,seed,line in (('Rua D. Diogo de Sousa',21,vertical(lambda d: souto(d)-.8,-23.4,-14.)),
                       ('Rua D. Diogo de Sousa',22,vertical(lambda d: souto(d)+.8,-14.6,-23.4)),
                       ('Rua D. Paio Mendes',23,vertical(lambda d: paio(d)-.95,-14.8,-23.)),
                       ('Rua D. Paio Mendes',24,vertical(lambda d: paio(d)+.95,-23.,-15.)),
                       ('Beco',25,vertical(lambda d: beco(d)-.7,-23.,-15.4)), ('Beco',26,vertical(lambda d: beco(d)+.7,-14.9,-23.6)),
                       ('Rua dos Biscainhos',27,vertical(lambda d: viela(d)-.7,-23.,-12.6)), ('Rua dos Biscainhos',28,vertical(lambda d: viela(d)+.7,-12.6,-23.))):
    fila(name,seed,line,floors=(2,2,3),w=(1.5,2.2),l=(2.,2.6))
for seed,a,b in ((31,souto(-14.)-.9,-11.2),(32,paio(-14.)-1.,souto(-14.)+.9),(33,9.4,paio(-14.)+1.),(35,24.,11.2)):
    fila('Travessa',seed,reta(travessa,a,b),floors=(2,2),w=(1.6,2.3),l=(2.,2.4),gaps=.2)
for seed,line in ((41,reta(lambda x: -9.4-.12*(x-9.),9.6,23.)),(42,reta(lambda x: -4.6-.12*(x-9.),11.,23.)),(43,reta(lambda x: .4-.12*(x-9.),12.,23.))):
    fila('Rua do Forno',seed,line,floors=(2,3,3),gaps=.12)
erguer()


def casarao(p, x, d, turn, w, l, h, floors, wall, roof, *, pitch=.62, detail=1, rise=.26, tall=.5, style='quatro', plinth=True):
    """A large building with even rows of windows. (x, d) is the middle of its front."""
    q, s = Plot(p,x,d,0.,turn), h/floors
    q.block(0,l/2,h/2,w,l,h,wall)
    if plinth:
        q.block(0,l/2,.09,w+.07,l+.07,.18,'Granito claro')
    for f,span,facing in ((q,w,cos(turn)),(Plot(q,w/2,l/2,0.,pi/2),l,-sin(turn)),(Plot(q,-w/2,l/2,0.,-pi/2),l,sin(turn))):
        if facing < .06:
            continue
        n = max(2,round(span/pitch))
        for j in range(floors):
            for i in range(n):
                janela(f,((i+.5)/n-.5)*(span-.2),(j+.24)*s,min(.32,.5*span/n),tall*s,'Granito claro',detail)
            if j:
                f.block(0,-.015,j*s,span,.05,.05,'Granito claro')
        for a in (-1,1):
            f.block(a*(span/2-.064),-.015,h/2,.12,.058,h-.01,'Granito claro')
    q.block(0,l/2,h-.03,w+.12,l+.12,.11,'Granito claro')
    telhado(q,w,l,h+.05,rise*min(w,l),roof,style,.12,wall)
    return q


def chafariz(q, x, d, r, h, rim=8, bowls=1, top='sphere'):
    """A granite fountain: a moulded basin, a baluster and one or two bowls."""
    a = pi/rim
    lathe(q,x,d,[(0.,r*1.16),(.05,r*1.16),(.05,r*1.05),(.1,r),(.24,r*.97),(.28,r*1.06),(.34,r*1.06)],'Granito claro',rim,a,caps=False)
    lathe(q,x,d,[(.34,r*1.06),(.34,r*.92),(.1,r*.9)],'Granito claro',rim,a,caps=False)
    lathe(q,x,d,[(.2,r*.93),(.27,r*.93)],'Tanque',rim,a)
    lathe(q,x,d,[(.1,.24*r),(.34,.22*r),(.4,.14*r),(.55*h,.09*r),(.6*h,.13*r)],'Granito claro',10)
    for i in range(bowls):
        z, k = (.6+.2*i)*h, r*(.5-.2*i)
        lathe(q,x,d,[(z-.06*h,.2*k),(z,.7*k),(z+.045*h,k),(z+.065*h,k),(z+.065*h,.86*k),(z+.045*h,.8*k)],'Granito claro',14)
        lathe(q,x,d,[(z+.05*h,.86*k),(z+.055*h,.86*k)],'Tanque',14)
        lathe(q,x,d,[(z+.04*h,.3*k),(z+.14*h,.14*k),(z+.2*h,.2*k)],'Granito claro',10)
    z = (.62+.2*bowls)*h
    if top == 'sphere':
        # The armillary sphere of King Manuel under a cross.
        for t in range(4):
            e = t*pi/4
            pts = [(x+.11*cos(i*pi/6)*cos(e),d+.11*cos(i*pi/6)*sin(e),z+.12+.11*sin(i*pi/6)) for i in range(13)]
            for b,c in zip(pts,pts[1:]):
                q.tube(b,c,.012,'Bronze',n=4)
        cruz(q,x,d,z+.22,.2,'Bronze',.02)
    elif top == 'castle':
        for i,j in ((0,0),(-1,0),(1,0),(0,-1),(0,1)):
            k = .09 if i or j else .13
            q.block(x+.13*i,d+.13*j,z+k,.1,.1,2*k,'Granito claro')
            q.block(x+.13*i,d+.13*j,z+2*k,.13,.13,.04,'Granito velho')
    elif top == 'pelican':
        lathe(q,x,d,[(z,.09),(z+.1,.15),(z+.2,.13),(z+.27,.05),(z+.38,.045),(z+.42,.06),(z+.46,.02)],'Granito claro',8)
        for s in (-1,1):
            q.tube((x,d,z+.12),(x+s*.27,d,z+.32),.05,'Granito claro',.012,5)
    elif top == 'saint':
        lathe(q,x,d,[(z,.11),(z+.05,.1),(z+.3,.065),(z+.42,.085),(z+.52,.03)],'Calcário',8)
        lathe(q,x,d,[(z+.5,.025),(z+.54,.05),(z+.61,.05),(z+.66,.015)],'Calcário',8)


def placa(b, points, m, z=.012):
    """A flat piece of ground. The corners run counterclockwise on plan."""
    b.face([(x,d,z) for x,d in points],m)


def faixa(b, line, w, m, z=.014):
    """A paved strip along the points."""
    left, right = [], []
    for i,(x,d) in enumerate(line):
        (a,c), (e,f) = line[max(0,i-1)], line[min(len(line)-1,i+1)]
        L = hypot(e-a,f-c)
        left.append((x-(f-c)/L*w/2,d+(e-a)/L*w/2))
        right.append((x+(f-c)/L*w/2,d-(e-a)/L*w/2))
    for i in range(len(line)-1):
        placa(b,[right[i],right[i+1],left[i+1],left[i]],m,z)


group('12  •  Paço e jardim de Santa Bárbara')
corte = -7.55,-1.35,-.12
p = city_parts()


def paco(q, w, l, h):
    """The medieval wing: plain granite, pointed twin windows and battlements."""
    q.block(0,l/2,h/2,w,l,h,'Granito velho')
    q.block(0,l/2,h-.03,w+.1,l+.1,.09,'Granito claro')
    a = w/2-.04
    for s,t in (((-a,.04),(a,.04)),((-a,l-.04),(a,l-.04)),((-a,.04),(-a,l-.04)),((a,.04),(a,l-.04))):
        ameias(q,s,t,h+.01,'Granito',.17,.25,.15)
    rings(q,[[(i*(a-.12)*k,l/2+j*(l/2-.16)*e,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,k,e in ((h,1.,1.),(h+.3,.8,.03))],'Telha velha')
    for f,span in ((q,w),(Plot(q,w/2,l/2,0.,pi/2),l)):
        n = max(2,round(span/.95))
        for i in range(n):
            u = ((i+.5)/n-.5)*(span-.2)
            arch(f,u,-.012,.66,.4,.62,.24,sorte.choice(('cool','cool','honey')),8)
            archivolt(f,u,-.05,1.04,.2,.24,.06,.06,'Granito claro',8)
            f.block(u,-.03,.87,.04,.05,.42,'Granito claro')
            f.block(u,-.04,.63,.56,.09,.06,'Granito claro')
            arch(f,u+.02,-.012,.08,.2,.3,.1,'Sombra',6)


q = Plot(p,*corte[:2],0.,corte[2])
paco(q,5.95,1.8,1.5)
q.block(-2.62,.9,1.15,.9,2.1,2.3,'Granito velho')
q.block(-2.62,.9,2.28,1.,2.2,.1,'Granito claro')
for s,t in (((-3.05,-.13),(-2.19,-.13)),((-3.05,1.93),(-2.19,1.93)),((-3.05,-.13),(-3.05,1.93)),((-2.19,-.13),(-2.19,1.93))):
    ameias(q,s,t,2.33,'Granito',.17,.25,.15)
arch(q,-2.62,-.162,1.45,.42,.6,.24,'honey',8)
archivolt(q,-2.62,-.2,1.81,.21,.24,.06,.06,'Granito claro',8)
for u,v,w,l,h,floors in ((-3.95,-6.6,1.5,6.7,1.5,2),(-2.65,-7.9,4.1,1.35,1.35,2)):
    x, d, _ = q.point(u,v)
    casarao(p,x,d,corte[2],w,l,h,floors,'Cal','Telha velha')
    x, d, _ = q.point(u,v+l/2)
    plots.reserve(x,d,w,l,corte[2],fixed=True)
chafariz(q,.35,-3.1,.62,1.5,8,2,'castle')
p.draw('Paço dos Arcebispos',0,0,0)
for u,v,w,l in ((0,.9,6.1,2.),(.6,-3.4,5.2,5.4)):
    x, d, _ = q.point(u,v)
    plots.reserve(x,d,w,l,corte[2],fixed=True)

jardim = -7.75,.75,-.12
g = city_parts()
q = Plot(g,*jardim[:2],0.,jardim[2])
flor = {k:foliage('Flor '+k,h) for k,h in dict(vermelha='d8433a',amarela='f2c63f',rosa='ee86a4',branca='fbf4e6',roxa='8a5fb0',laranja='ee8a3a',verde='5d8a45').items()}
nomes = list(flor)
flores = Batch(list(flor.values()))
broto = Random(77)


def tufo(x, d, z, r, h, tom):
    """A clump of blossom: six petals around a raised middle."""
    a = broto.uniform(0,1)
    top, i = xyz(x,d,z+h), nomes.index(tom)
    ring = [xyz(x+r*cos(a+k*pi/3),d+r*sin(a+k*pi/3),z+h*broto.uniform(.35,.8)) for k in range(6)]
    for k in range(6):
        flores.face([top,ring[k],ring[(k+1)%6]],i)


def canteiro(q, u, v, w, l, tones, step=.095):
    """A bed framed in clipped box. The colours lie in lozenges, one inside the other."""
    for i in (-1,1):
        q.block(u,v+i*l/2,.07,w+.1,.1,.14,'Buxo')
        q.block(u+i*w/2,v,.068,.096,l-.1,.136,'Buxo')
    for s,t in ((-1,0),(1,0)):
        for e in (-1,1):
            q.tube((u+s*w*.44,v,.06),(u,v+e*l*.44,.06),.045,'Buxo',n=5)
    n, m = int((w-.16)/step), int((l-.16)/step)
    for i in range(n):
        for j in range(m):
            a, b = (i+.5)/n*2-1, (j+.5)/m*2-1
            ring = abs(a)+abs(b)
            if abs(ring-.9) < .09:
                continue
            tone = tones[0] if ring < .42 else tones[1] if ring < .9 else tones[2]
            x, d, _ = q.point(u+a*(w-.16)/2+broto.uniform(-.02,.02),v+b*(l-.16)/2+broto.uniform(-.02,.02))
            tufo(x,d,.02,.055*broto.uniform(.85,1.2),broto.uniform(.09,.15),tone if broto.random() < .9 else 'verde')


placa(q,[(-2.5,0.),(2.5,0.),(2.5,12.2),(-2.5,12.2)],'Saibro')
for k,(v,l) in enumerate(((1.55,2.),(4.05,2.1),(6.5,1.9),(10.4,1.75))):
    for s in (-1,1):
        canteiro(q,1.24*s,v,1.95,l,(('vermelha','amarela','branca'),('amarela','roxa','rosa'),('vermelha','branca','amarela'),('rosa','laranja','roxa'))[(k+(s > 0))%4])
        for e in (-1,1):
            lathe(q,1.24*s+e*.98,v-l/2,[(.02,.15),(.1,.17),(.34,.1),(.56,.015)],'Buxo',7)
lathe(q,0,8.45,[(0.,1.02),(.13,1.02),(.13,.9),(.02,.9)],'Buxo',20,caps=False)
chafariz(q,0,8.45,.62,1.15,12,1,'saint')
for i in range(26):
    a = i*pi/13
    x, d, _ = q.point(.8*cos(a),8.45+.8*sin(a))
    tufo(x,d,.02,.07,.13,('branca','vermelha')[i%2])
# Arches of the old palace stand free at the end of the garden.
for i,(w,h) in enumerate(((.98,1.72),(.98,1.86),(.98,1.6))):
    vao(q,-1.55+i*.98,11.75,0.,h,w,.68,1.42,.24,'Granito velho',8,.42)
    archivolt(q,-1.55+i*.98,11.7,1.,.34,.42,.08,.06,'Granito claro',8)
q.block(-2.12,11.87,.5,.2,.3,1.,'Granito velho')
q.block(1.,11.87,.62,.2,.3,1.24,'Granito velho')
g.draw('Jardim de Santa Bárbara',0,0,0)
x, d, _ = q.point(0,6.1)
plots.reserve(x,d,5.1,12.3,jardim[2],fixed=True)


group('13  •  Arco da Porta Nova')
p = city_parts()
q = Plot(p,*porta_nova[:2],0.,porta_nova[2])
vao(q,0,0,0.,2.1,2.36,1.12,1.84,1.,'Granito',14,lining='Granito claro')
archivolt(q,0,-.06,1.28,.56,.56,.13,.09,'Granito claro',14)
q.block(0,-.05,1.93,.2,.14,.3,'Granito claro')
for s in (-1,1):
    for u,w,o in ((.86,.2,.12),(1.1,.16,.07)):
        q.block(s*u,-o/2,.17,w+.1,o+.12,.34,'Granito claro')
        q.block(s*u,-o/2+.02,1.12,w,o,1.7,'Granito claro')
        q.block(s*u,-o/2,1.95,w+.08,o+.08,.12,'Granito claro')
    q.block(s*.68,-.02,1.28,.2,.1,.09,'Granito claro')
frieze(q,0,.5,[(2.08,2.5,1.2),(2.16,2.62,1.32),(2.26,2.56,1.26),(2.3,2.76,1.46),(2.38,2.8,1.5)],'Granito claro')
ornate = [(1.12,2.38),(1.08,2.62),(.86,2.7),(.72,2.92),(.66,3.14),(.44,3.26),(.3,3.46),(0.,3.54)]
polygon(q,ornate+[(-u,z) for u,z in ornate[-2::-1]],.18,.5,'Granito')
for s in (-1,1):
    for (a,b),(c,e) in zip(ornate[1:],ornate[2:]):
        q.tube((s*a,.2,b),(s*c,.2,e),.05,'Granito claro',n=5)
    pinaculo(q,s*1.16,.12,2.38,.78,.12)
    pinaculo(q,s*.5,.4,3.24,.4,.07)
# A second escutcheon over the gateway, carved further in the round.
brasao(q,0,.118,2.856,.376)
lathe(q,0,.42,[(3.5,.13),(3.56,.13),(3.6,.09),(3.84,.055),(3.98,.08),(4.08,.03)],'Calcário',8)
lathe(q,0,.42,[(4.06,.025),(4.1,.05),(4.17,.05),(4.21,.015)],'Calcário',8)
p.draw('Arco da Porta Nova',0,0,0)


group('14  •  Praça do Município')
p = city_parts()
q = casarao(p,-16.6,2.6,.06,8.4,1.7,2.1,2,'Cal','Telha',pitch=.7,detail=2,tall=.56,rise=.4)
# The baroque wing of the palace, now the library, looks across the square towards us.
q.block(0,-.06,1.2,1.7,.16,2.4,'Granito claro')
polygon(q,[(-.95,2.36),(.95,2.36),(.6,2.62),(.34,2.7),(0.,3.02),(-.34,2.7),(-.6,2.62)],-.12,.3,'Granito claro')
arch(q,0,-.15,.05,.62,1.05,.3,'honey',10)
for s in (-1,1):
    quad(q,s*.145,-.165,.05,.27,.72,'Portada')
archivolt(q,0,-.2,.8,.31,.3,.09,.07,'Granito claro',10)
janelao(q,0,-.14,1.32,.46,.7,.16)
for s in (-1,1):
    x, d, _ = q.point(s*4.9,-1.5)
    casarao(p,x,d,.06,1.5,3.2,2.1,2,'Cal','Telha nova',pitch=.7,detail=2,tall=.56,rise=.36)
    pinaculo(q,s*.86,-.02,2.4,.55,.09)
q = casarao(p,-17.2,-12.4,.05,6.2,2.3,1.95,2,'Cal','Telha velha',pitch=.66,detail=2,tall=.52,rise=.34)
q.block(0,1.1,2.5,1.,.8,1.1,'Granito claro')
lathe(q,0,1.1,[(3.02,.62),(3.1,.6),(3.34,.16),(3.5,.03)],'Granito claro',4,pi/4)
chafariz(p,-15.6,-3.6,1.05,1.9,8,1,'pelican')
chafariz(p,13.2,7.2,.8,1.4,8,1,'saint')
p.draw('Biblioteca e Câmara Municipal',0,0,0)
for x,d,w,l in ((-16.6,2.2,11.6,5.),(-17.2,-11.2,6.6,2.8),(-15.8,-4.4,9.4,8.8)):
    plots.reserve(x,d,w,l,.06,fixed=True)


lotes.clear()
fila('Praça do Município',51,[(-20.5,-10.4),(-20.2,-1.6)],floors=(2,3,3))
fila('Praça do Município',52,[(-23.4,-15.6),(-20.6,-11.6)],floors=(2,3))
for x,d,w,l,t in ((13.2,7.8,5.9,8.,-.12),(13.,12.9,4.2,2.6,-.14),(16.4,9.6,2.,3.4,-.3),(-11.,9.,2.6,11.,0.)):
    plots.reserve(x,d,w,l,t,fixed=True)
for seed,line in ((61,reta(lambda x: 4.6-.12*(x-9.),16.6,26.)),(62,reta(lambda x: 9.2-.12*(x-9.),17.8,26.)),(63,reta(lambda x: 13.-.12*(x-9.),15.8,26.)),
                  (64,reta(lambda x: 6.9-.06*(x+12.),-26.,-12.4)),(65,reta(lambda x: 10.7-.06*(x+12.),-26.,-12.2))):
    fila('Rua de São Marcos',seed,line,floors=(3,3,2,4),gaps=.1,detail=1)
erguer()


group('15  •  Calçadas e quintais')
b = city_parts()
faixa(b,vertical(souto,-26.,15.,16),1.5,'Lajeado')
faixa(b,vertical(paio,-25.8,-12.6,6),1.9,'Lajeado')
faixa(b,vertical(beco,-26.,-13.,5),1.3,'Lajeado')
faixa(b,[(souto(d),d) for d in [-26.+i*2.6 for i in range(17)]],.14,'Faixa',.018)
placa(b,[(-2.45,-12.95),(9.,-14.6),(9.4,-4.2),(-1.9,-1.9)],'Lajeado',.016)
for i in range(9):
    # Dark granite bands divide the square in front of the cathedral.
    x = -2.+1.35*i
    placa(b,[(x,-13.05-.14*(x+2.)),(x+.1,-13.06-.14*(x+2.)),(x+.1+.1*1.4,-2.2-.2*(x+2.)),(x+.1*1.4,-2.2-.2*(x+2.))],'Faixa',.02)
for i in range(4):
    d = -11.6+2.5*i
    placa(b,[(-2.3,d),(9.,d-1.6),(9.,d-1.5),(-2.3,d+.1)],'Faixa',.021)
q = Plot(b,*corte[:2],0.,corte[2])
placa(q,[(-3.2,-6.5),(3.15,-6.5),(3.,0.),(-3.2,0.)],'Lajeado',.017)
placa(b,[(-21.,-10.),(-11.6,-10.),(-11.9,1.2),(-21.,1.2)],'Lajeado',.016)
placa(b,[(10.4,4.3),(16.1,3.6),(15.9,11.2),(10.9,11.9)],'Lajeado',.016)
for pts in ([(-11.2,-22.8),(-6.4,-23.4),(-6.1,-14.9),(-11.4,-14.2)],[(-2.4,-23.8),(.2,-24.),(-.9,-15.6),(-2.2,-15.4)],[(4.4,-24.2),(8.6,-24.7),(7.9,-17.),(3.6,-16.4)],
            [(12.6,-25.),(23.,-26.),(23.,-18.),(12.,-16.8)],[(-23.,-21.4),(-13.9,-22.4),(-13.6,-13.6),(-23.,-12.6)]):
    placa(b,pts,'Quintal',.015)
b.draw('Lajes e quintais',0,0,0)


group('16  •  Campo das Hortas')
b = city_parts()
faixa(b,[(x,frente(x)-1.75) for x in range(-27,29,3)],1.5,'Asfalto',.016)
for o in (-.8,.8):
    f = Plot(b,0.,frente(0.)-1.75,0.,-.0997)
    f.block(0,o,.025,56.,.09,.05,'Granito claro')
for i in range(38):
    f.block(-27.+1.46*i,0,.0175,.5,.035,.003,'Cal')
placa(b,[(-30.,-56.),(30.,-56.),(30.,frente(30.)-2.65),(-30.,frente(-30.)-2.65)],'Saibro',.013)
fonte = -3.6,-37.4


def relva(points, z=.045, edge=True):
    """A lawn inside a granite kerb and a low box hedge."""
    x, d = sum(q[0] for q in points)/len(points), sum(q[1] for q in points)/len(points)
    placa(b,points,'Relva',z)
    for i,((a,c),(e,f)) in enumerate(zip(points,points[1:]+points[:1])):
        # Every length has a height of its own, so that no two tops share a plane where they meet.
        L, o = hypot(e-a,f-c), .0035*(i%7)
        t = atan2(f-c,e-a)
        s = Plot(b,a,c,0.,t)
        s.block(L/2,0,.03,L+.06,.07+o,.07+o,'Granito claro')
        if edge:
            s.block(L/2,.13,.11,L-.2,.13+o,.17+o,'Buxo')


def setor(a0, a1, r0, r1, x0=fonte[0], d0=fonte[1], squash=.8, n=6):
    """A lawn between two radii around the fountain."""
    out = [(x0+r1*cos(a0+(a1-a0)*i/n),d0+squash*r1*sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
    return [(x0+r0*cos(a0+(a1-a0)*i/n),d0+squash*r0*sin(a0+(a1-a0)*i/n)) for i in range(n,-1,-1)][::1]+out


for k in range(4):
    pts = setor(k*pi/2+.2,(k+1)*pi/2-.2,2.3,6.2)
    relva(pts)
for x0,x1 in ((-21.5,-11.4),(4.4,13.2),(14.6,23.4)):
    for d0,d1 in ((-33.6,-31.),(-43.4,-35.),(-54.,-44.8)):
        k = -.1*(x0+x1+7.2)/2
        if d1 > -32.:
            relva([(x0,d0),(x1,d0),(x1,frente(x1)-3.3),(x0,frente(x0)-3.3)])
        else:
            relva([(x0,d0),(x1,d0),(x1,d1),(x0,d1)])
relva([(-10.4,-54.),(3.2,-54.),(3.2,-44.8),(-10.4,-44.8)])
chafariz(b,*fonte,1.15,2.3,8,2,'sphere')
for i in range(3):
    lathe(b,*fonte,[(0.,1.9-.18*i),(.05+.05*i,1.9-.18*i)],'Lajeado',8,pi/8)
for x,d,t in [(fonte[0]+2.05*cos(a),fonte[1]+.86*2.05*sin(a),a+pi/2) for a in (.0,pi/2,pi,3*pi/2)]+[(-8.6,-43.9,0.),(-1.,-43.9,0.),(8.6,-34.3,0.),(18.,-34.3,0.),(-16.,-34.3,0.)]:
    s = Plot(b,x,d,0.,t)
    s.block(0,0,.13,.62,.17,.04,'Portada')
    s.block(0,-.09,.24,.62,.03,.12,'Portada')
    for u in (-.24,.24):
        s.block(u,0,.06,.05,.15,.12,'Granito claro')
for x0,x1,d0,d1 in ((-21.5,-11.4,-43.4,-35.),(4.4,13.2,-43.4,-35.),(14.6,23.4,-43.4,-35.)):
    # Gravel paths cross the lawns between the trees.
    x, d = (x0+x1)/2, (d0+d1)/2
    faixa(b,[(x0+.1,d0+.4),(x-1.2,d-.6),(x,d),(x+1.2,d+.6),(x1-.1,d1-.4)],.7,'Saibro',.055)
    lathe(b,x,d,[(.02,1.3),(.058,1.3)],'Saibro',20)
    lathe(b,x,d,[(.05,.62),(.2,.62),(.2,.5),(.1,.5)],'Granito claro',16,caps=False)
b.draw('Campo das Hortas • jardim',0,0,0)
p = city_parts()
for x,d,m in ((-10.6,-31.4,'Verde garrafa'),(2.9,-31.9,'Sangue de boi')):
    # Cast-iron kiosks for papers and coffee.
    lathe(p,x,d,[(0.,.5),(.1,.5),(.1,.44),(.34,.44)],m,8,pi/8)
    lathe(p,x,d,[(.34,.4),(.82,.4)],'honey',8,pi/8)
    for i in range(8):
        a = i*pi/4+pi/8
        p.vertical(x+.43*cos(a),d+.43*sin(a),.1,.9,.025,m,n=4)
    lathe(p,x,d,[(.84,.44),(.9,.66),(.94,.66),(1.06,.4),(1.2,.24),(1.3,.2),(1.36,.05),(1.5,.012)],m,8,pi/8)
p.draw('Quiosques',0,0,0)


group('17  •  Braga até ao monte')
town = bd.City('Centro',1512,near=14.4,far=100.,top=skyline,level=-.03,turn=.17,shrink=.42,cell=(8.6,7.2),storey=.54,pitch=.42,
               haze=(.03,.3),paint=60.,start=13.8)


def fora(x, d):
    """Where the streets drawn by the kit may stand."""
    return d > 14.6


def bairro(x, d):
    r, u = town.rng.random(), x*town.lens.scale(d)
    if d < 32.:
        return 'old' if r < .88 else 'quarter'
    if d < 60.:
        return 'quarter' if r < .6 else 'old' if r < .74 else 'park' if r < .86 else 'villas'
    if -7.5 < u < -1.:
        return 'villas' if r < .6 else 'park'
    if d < 84. and (u < -12. or u > 11. or -.5 < u < 5.):
        return 'estate' if r < .16 else 'quarter' if r < .74 else 'park' if r < .86 else 'villas'
    return 'villas' if r < .46 else 'quarter' if r < .66 else 'park' if r < .86 else 'copse'


def menagem(h=4.3, w=1.16):
    """The keep of the lost castle: four floors of dark granite and battlements on corbels."""
    b = city_parts()
    rings(b,[[(i*k*w/2,j*k*w/2,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,k in ((0.,1.1),(.14*h,1.02),(.84*h,1.))],'Granito velho')
    for k in range(4):
        f = Plot(b,0,0,0.,k*pi/2)
        for i in range(5):
            f.block((i-2)*.21*w,-w/2-.06,.835*h,.09,.16,.13,'Granito claro')
        for z,u in ((.27,.1),(.5,-.12),(.68,.1)):
            arch(f,u*w,-w/2-.012,z*h,.15,.32,.075,'honey' if z == .5 else 'cool',6)
            archivolt(f,u*w,-w/2-.04,z*h+.245,.075,.075,.045,.05,'Granito claro',6)
    b.block(0,0,.88*h,1.24*w,1.24*w,.07*h,'Granito')
    a = .6*w
    for s,t in (((-a,-a),(a,-a)),((-a,a),(a,a)),((-a,-a),(-a,a)),((a,-a),(a,a))):
        ameias(b,s,t,.915*h,'Granito',.17,.27,.13)
    b.tube((0,0,.9*h),(0,0,1.28*h),.022,'Ferro',n=5)
    return b


keep = -8.95,24.6
town.put(menagem(),*keep,.16,name='Torre de Menagem',flood=.45,haze=.05)
b = city_parts()
casarao(b,0,0,0.,5.,1.15,1.75,3,'Reboco creme','Telha',pitch=.42,tall=.5,rise=.3)
b.block(0,.6,1.5,.92,1.3,3.,'Cal')
for i in (-1,1):
    b.block(i*.43,-.06,1.5,.09,.06,3.,'Granito claro')
frieze(b,0,.6,[(3.,1.04,1.42),(3.07,1.12,1.5)],'Granito claro')
for i in range(4):
    f = Plot(b,0,.6,0.,i*pi/2)
    vao(f,0,-.4,3.07,3.85,.8,.34,.6,.18,'Cal',8)
lathe(b,0,.6,[(3.85,.6),(3.93,.62),(4.02,.5),(4.3,.4),(4.46,.12),(4.62,.05)],'Granito claro',8,pi/8)
cruz(b,0,.6,4.6,.3)
town.put(b,-7.62,28.6,.14,name='Arcada e Igreja da Lapa',flood=.24,haze=.06)
for name,parts,x,d,t,flood in (
        ('Santa Cruz',bd.church(4.5,2,wall='Granito',trim='Granito claro',roof='Telha',cap='Granito claro',head='helm',nave=.62,storeys=3),10.3,17.4,-.2,.36),
        ('Basílica dos Congregados',bd.church(4.6,2,wall='Cal',trim='Granito claro',roof='Telha',cap='Granito velho',head='onion',nave=.6,storeys=3),-3.95,37.,.3,.34),
        ('São Marcos',bd.domed(4.1,2.1,wall='Cal',cap='Granito claro',turrets=2,wings=1.3,portico=False,ribs=True),14.4,21.4,-.16,.3),
        ('São Vicente',bd.church(3.6,1,wall='Cal',trim='Granito claro',roof='Telha velha',cap='Granito claro',head='onion',nave=.7,storeys=3),-15.4,24.,.3,.26),
        ('Senhora-a-Branca',bd.church(3.2,2,wall='Cal',trim='Granito claro',roof='Telha',cap='Granito claro',head='pyramid',nave=.6,storeys=2),-10.6,50.,.4,.26),
        ('São Tiago',bd.church(3.7,1,wall='Cal',trim='Granito claro',roof='Telha velha',cap='Granito velho',head='pyramid',nave=.66,storeys=3),16.4,9.6,-.3,.26)):
    town.put(parts,x,d,t,name=name,flood=flood)
b = city_parts()
q = casarao(b,0,0,0.,3.5,1.6,1.85,2,'Azulejo cobalto','Telha',pitch=.62,detail=2,tall=.6,rise=.2)
# The tiled front of the Raio Palace with its lively granite frames.
for i in range(5):
    u = (i-2)*.66
    janelao(q,u,-.02,1.1,.24,.5,.13)
    arch(q,u,-.04,.1,.26,.56,.13,'honey' if i == 2 else 'cool',8)
    archivolt(q,u,-.09,.53,.13,.13,.07,.07,'Granito claro',8)
q.block(0,-.08,.965,1.,.16,.07,'Granito claro')
varanda(q,0,1.03,1.1,.2,.2)
polygon(q,[(-1.,1.86),(1.,1.86),(.6,2.06),(.3,2.12),(0.,2.34),(-.3,2.12),(-.6,2.06)],-.1,.2,'Granito claro')
for i in range(8):
    q.block((i-3.5)*.46,-.02,2.02,.08,.1,.26,'Granito claro')
    if i < 7:
        q.block((i-3)*.46,0,2.12,.4,.06,.05,'Granito claro')
for i in (-1,1):
    pinaculo(q,i*1.7,-.02,1.92,.55,.08)
town.put(b,13.,12.,-.14,name='Palácio do Raio',flood=.3,haze=.03)
b = city_parts()
lathe(b,0,0,[(0.,1.2),(.16,1.2),(.16,1.06),(.06,1.05)],'Granito claro',24,caps=False)
lathe(b,0,0,[(.1,1.06),(.12,1.06)],'Tanque',24)
lathe(b,0,0,[(.1,.3),(.3,.22),(.36,.5),(.42,.5),(.46,.12),(.8,.05)],'Granito claro',12)
town.put(b,-5.,31.4,.1,name='Praça da República • fonte',haze=.08,clear=.8)
avenida = (-3.05,14.),(-3.7,20.),(-5.,31.),(-6.,55.),(-6.9,100.)
town.avenue(avenida,1.6,trees=False)
for x,d,w,l in ((-3.4,17.,3.,6.),(-4.4,24.,3.,8.)):
    town.reserve(x,d,w,l,.12)
faisca = town.spark


def spark(x, d, height=1.):
    """The kit also sets lamps where our own garden and squares lie. Leave those out."""
    if d > 14.4:
        faisca(x,d,height)


town.spark = spark
town.fill(bairro,walls=('f5efe2','efe0c3','e7d3b0','ece7dc','dcc3a6','d5d3cb','e9cbb4'),roofs=('b8764f','a56642','c48c5e','976343','ae6d47'),
          old=('hip','gable','hip'),roof=('hip','gable','hip'),rise=.28,where=fora,apron=.4,lamps=4,lit=.32,glow=1.4,slabs=(5,6,7),leafy=1.2)
town.stats()
x, d = keep
b = tricolour('Torre de Menagem • bandeira',x,d,town.ground(x,d)+5.45,.78,('3f7d4c','3f7d4c','c23b34','c23b34','c23b34'),.1,vertical=True)


group('18  •  Bom Jesus, Sameiro e Gerês')
bd.air(day='97b8dc',evening='a9a0c2')
bd.mountains('Gerês',[(-40,2.),(-26,2.6),(-22,3.6),(-20,3.1),(-18,4.1),(-16.4,3.5),(-14.6,4.3),(-13,3.7),(-11.4,4.1),(-9.8,3.2),(-7,2.8),(0,1.7),(40,1.4)],
             d=204.,foot=skyline-.004,haze=.46,sky=.14,rugged=.8,treeline=.3,rock=('aaa4ad','827d8c'),seed=4,detail=.55)
carvalho = bd.hills('Serra do Carvalho',[(-40,2.),(-24,2.3),(-19,1.9),(-15,2.5),(-11,1.9),(-7,2.2),(-2,2.2),(3,2.),(8,2.2),(16,2.5),(24,2.3),(40,2.)],
         d=172.,foot=skyline-.002,haze=.36,woods=('43614a','74895c'),seed=7,detail=.5,lights=30)
sameiro = bd.hills('Monte do Sameiro',[(-40,.2),(-4,.4),(0,1.6),(3,2.7),(5.6,3.3),(8.3,3.75),(10.6,3.5),(13.5,2.9),(17,3.2),(20,2.7),(25,2.2),(40,1.8)],
                   d=138.,foot=skyline,haze=.24,woods=('36513c','5f7a48'),canopy=.05,seed=5,detail=.6,spread=9.)
jesus = bd.hills('Monte do Bom Jesus',[(-40,-.4),(-16,.2),(-13.4,.6),(-11.4,1.3),(-9.4,2.4),(-7.4,3.2),(-5.6,3.58),(-4.,3.55),(-1.8,2.85),(.4,1.75),(3,.8),(6,.3),(40,-.4)],
                 d=116.,foot=skyline+.004,haze=.14,woods=('2f4a34','55713e'),canopy=.05,mist=.1,seed=9,detail=.6,spread=11.)


def no_monte(hill, u, top, out=.9):
    """The point (x, d, z) on the front of a hill that shows at (u, top), brought out towards us, and the size of a frame metre there."""
    t = min((abs(lens.see(*hill.slope(u,i/80))[1]-top),i/80) for i in range(81))[1]
    d = hill.slope(u,t)[1]-out
    x, z = lens.at(u,top,d)
    return x, d, z, 1/lens.scale(d,z)


for i,h in enumerate(('27432f','335233','42663a','5a7d42','749350','8fa75a')):
    foliage(f'Mata {i}',h)
eixo = -4.65
cume = lens.see(*jesus.crest(eixo))
print('CREST Bom Jesus',[round(q,4) for q in cume],'Sameiro',[round(q,4) for q in lens.see(*sameiro.crest(7.9))])
alto, baixo = cume[1]+.0075, .436
lances = (0.,.31,.57,.8,1.)  # where the flights meet, as shares of the climb


def meia(t):
    """Half the width of the stairway at a share t of the climb."""
    t = min(1.,max(0.,t))
    j = max(i for i in range(4) if t >= lances[i])
    v = (t-lances[j])/(lances[j+1]-lances[j])
    return .24+(.98-.4*(lances[j]+lances[j+1])/2-.24)*(1-abs(2*v-1))


b = city_parts()
for j in range(4):
    x, d, z, k = no_monte(jesus,eixo,baixo+(alto-baixo)*lances[j],.9)
    q = Plot(b,x,d,z,0.,k)
    h, w = (baixo-alto)*lens.rise*(lances[j+1]-lances[j])/lens.c, meia((lances[j]+lances[j+1])/2)
    # Clipped gardens fill the loops, with a fountain in a white niche on every landing.
    polygon(q,[(-w,.5*h),(-.24,0.),(.24,0.),(w,.5*h),(.24,h),(-.24,h)],.09,.2,'Buxo')
    for i in range(5):
        u = (i-2)*.17*w/.8
        lathe(q,u,.05,[(.36*h,.07),(.46*h,.075),(.56*h+.05*(i%2),.015)],'Mata 2',6)
    q.block(0,.04,.12,.52,.12,.22,'Cal')
    q.block(0,.03,.245,.58,.16,.035,'Granito escuro')
    arch(q,0,-.025,.02,.12,.17,.06,'Sombra',6)
    q.block(0,-.05,.03,.18,.08,.05,'Granito claro')
    q.block(0,-.055,.06,.12,.07,.015,'honey')
    for s in (-1,1):
        for (u,y),(v,g) in (((s*.24,0.),(s*w,.5*h)),((s*w,.5*h),(s*.24,h))):
            o = -.05 if y < .1 else .0
            # A white parapet with a dark coping, and the granite steps behind it.
            for low,high,m,f in ((-.1,.08,'Cal',o),(.08,.115,'Granito escuro',o-.012),(.115,.17,'Granito claro',o+.03)):
                pts = [(u,f,y+low),(v,f,g+low),(v,f,g+high),(u,f,y+high)]
                q.face(pts if v > u else pts[::-1],m)
            for t in (.25,.5,.75):
                a, c = u+(v-u)*t, y+(g-y)*t+.11
                q.tube((a,o,c),(a,o,c+.11),.02,'Granito claro',.004,5)
        q.block(s*(w+.04),0.,.5*h-.05,.2,.14,.3,'Cal')
        q.block(s*(w+.04),0.,.5*h+.115,.25,.18,.035,'Granito escuro')
        for u in (-.06,.06):
            q.tube((s*(w+.04)+u,0.,.5*h+.12),(s*(w+.04)+u,0.,.5*h+.24),.026,'Granito claro',.006,6)
bd.put(b,'Escadório do Bom Jesus',0,0,0,haze=.08,flood=.42,paint=True,sky=.05)
x, d, z, k = no_monte(jesus,eixo,cume[1]+.0035,1.4)
bd.put(bd.church(1.16*k,2,wall='Cal',trim='Granito velho',roof='Telha',cap='Granito velho',head='onion',nave=.5,storeys=3,slim=1.1,clock=False),
       'Santuário do Bom Jesus',x,d,z,.12,haze=.1,flood=.55,paint=True)
b = city_parts()
for u,top,w,h,m in ((-3.7,cume[1]+.0065,.56,.26,'Cal'),(-5.62,cume[1]+.0075,.46,.24,'Reboco creme'),(-2.95,cume[1]+.013,.44,.22,'Reboco rosa')):
    x, d, z, k = no_monte(jesus,u,top)
    q = Plot(b,x,d,z-.1,.1,k)
    q.block(0,.15,h/2,w,.3,h+.2,m)
    rings(q,[[(i*(w/2+.02)*e,.15+j*.17*c,y) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for y,e,c in ((h+.1,1.,1.),(h+.2,.7,.05))],'Telha')
    for i in range(5):
        for y in (.06,.17):
            q.block((i-2)*w/5.4,-.004,y+.02,.045,.02,.06,'honey' if (i+int(9*y))%3 else 'cool')
capelas = [(-6.05,.4245),(-3.3,.4255),(-5.8,.406),(-3.5,.408),(-7.2,.4335),(-2.6,.4365)]
for u,top in capelas:
    # Chapels of the Way of the Cross, square with pointed roofs.
    x, d, z, k = no_monte(jesus,u,top)
    q = Plot(b,x,d,z,.2,k)
    q.block(0,.08,.07,.17,.17,.18,'Cal')
    lathe(q,0,.08,[(.16,.135),(.28,.01)],'Telha',4,pi/4)
    q.block(0,-.01,.06,.05,.02,.1,'honey')
x, d, z, k = no_monte(jesus,eixo,.4405)
q = Plot(b,x,d,z,0.,k)
vao(q,0,0,0.,.4,.5,.2,.3,.1,'Cal',6)
q.block(0,.05,.42,.58,.16,.04,'Granito escuro')
bd.put(b,'Capelas e hotéis do Bom Jesus',0,0,0,haze=.12,flood=.3,paint=True,sky=.05)
b, line = city_parts(), []
for i in range(9):
    # The water funicular climbs straight up through the trees.
    x, d, z, k = no_monte(jesus,-6.55+.36*i/8,.4385+(cume[1]+.014-.4385)*i/8,1.1)
    line.append((x,d,z+.02*k))
for s in (-.035,.035):
    for (x,d,z),(a,c,e) in zip(line,line[1:]):
        b.tube((x+s*k,d,z),(a+s*k,c,e),.014*k,'Granito claro',n=4)
x, d, z = line[4]
b.block(x,d-.1,z+.1*k,.15*k,.12*k,.17*k,'Reboco amarelo')
b.block(x,d-.12,z+.13*k,.155*k,.12*k,.06*k,'honey')
b.block(x,d-.1,z+.2*k,.18*k,.15*k,.025*k,'Sangue de boi')
bd.put(b,'Elevador do Bom Jesus',0,0,0,haze=.08,flood=.2,paint=True)

alto_s = lens.see(*sameiro.crest(7.9))
x, d, z, k = no_monte(sameiro,7.9,alto_s[1]+.003,1.2)
bd.put(bd.domed(1.3*k,.72*k,wall='Cal',cap='Granito claro',turrets=2,wings=1.25,portico=True,ribs=False,drum=.17),'Santuário do Sameiro',x,d,z,-.06,haze=.15,flood=.5,paint=True)
b = city_parts()
for i in range(4):
    x, d, z, k = no_monte(sameiro,7.9,alto_s[1]+.0175-.004*i)
    q, w = Plot(b,x,d,z,-.06,k), 1.-.12*i
    q.block(0,.06,.04,w,.12,.12,'Cal')
    q.block(0,.05,.105,w+.03,.15,.02,'Granito velho')
    for s in (-1,1):
        q.tube((s*w*.5,.03,.1),(s*w*.5,.03,.19),.018,'Granito claro',.004,5)
for u,h in ((14.2,.62),(18.1,.5)):
    # Falperra and the chapel of Santa Marta farther along the ridge.
    a = lens.see(*sameiro.crest(u))[1]
    x, d, z, k = no_monte(sameiro,u,a+.003,1.)
    q = Plot(b,x,d,z,.1,k)
    for i in (-1,1) if h > .6 else (-1,):
        q.block(i*.13,0,.17,.09,.09,.42,'Cal')
        lathe(q,i*.13,0,[(.38,.07),(.46,.05),(.54,.008)],'Granito velho',6)
    q.block(0,.16,.1,.3,.34,.24,'Cal')
    polygon(q,[(-.17,.21),(.17,.21),(0,.33)],0.,.3,'Telha')
bd.put(b,'Capelas da Falperra',0,0,0,haze=.2,flood=.3,paint=True,sky=.05)

r = Random(960)


def copa(b, x, d, z, h, m, wide=.44):
    """A round tree far away."""
    a, w = r.uniform(0,2), wide*h
    rows = [[(x+c*w*cos(a+i*pi/3)*(1.12 if i%2 else .92),d+c*w*sin(a+i*pi/3),z+t*h) for i in range(6)] for t,c in ((-.1,.74),(.38,1.),(.78,.72))]
    b.add(rows[0]+rows[1]+rows[2]+[(x,d,z+h)],[(i+6*j,(i+1)%6+6*j,(i+1)%6+6*j+6,i+6*j+6) for j in (0,1) for i in range(6)]
          +[(12+i,12+(i+1)%6,18) for i in range(6)],m)


def mata(name, hill, count, u0, u1, size, free, haze):
    """Woods over the front of a hill, with an unbroken line of trees along its crest."""
    b = city_parts()
    for i in range(count):
        crest = i < count*.07
        u = u0+(u1-u0)*(i+.5)/(count*.07) if crest else r.uniform(u0,u1)
        t = r.random()**.9
        x, d, z = hill.crest(u) if crest else hill.slope(u,t)
        s, top = lens.see(x,d,z)
        if top > skyline+.004 or free(s,top):
            continue
        k = 1/lens.scale(d)
        side = hill.slope(u-.35,t)[2]-hill.slope(u+.35,t)[2]
        tone = 2.2+1.1*side+r.uniform(-1.1,1.1)+.9*sin(1.7*u+7.*t)
        copa(b,x,d,z,r.uniform(*size)*k*(.8 if crest else 1.),f'Mata {max(0,min(5,round(tone)))}')
    bd.put(b,name,0,0,0,haze=haze,paint=True,sky=.05)


r, b, wood_edge = Random(77), city_parts(), city_parts()
for _ in range(330):
    # Terraces of vines and maize, one above the other.
    u, t, w = r.choice((r.uniform(-24.,-7.),r.uniform(-24.,-7.),r.uniform(0.,24.))), r.uniform(.1,.86), r.uniform(.5,1.3)
    m = r.choice(('Leira 0','Leira 1','Leira 2','Leira 3'))
    for i in range(r.choice((2,3,4))):
        t0, t1 = t+.05*i, t+.05*i+.036
        if t1 > .95:
            break
        rows = [[(x,d-.9,z+.1) for x,d,z in (carvalho.slope(u+w*j/4+.1*i,v) for j in range(5))] for v in (t0,t1)]
        for j in range(4):
            b.face([rows[1][j],rows[1][j+1],rows[0][j+1],rows[0][j]],m)
    if r.random() < .8:
        for i in range(r.randint(2,6)):
            x, d, z = carvalho.slope(u+r.uniform(-.1,w+.1),t-.02)
            copa(wood_edge,x,d-.9,z,r.uniform(.14,.26)/lens.scale(d),f'Mata {r.choice((1,2,2,3))}')
    if r.random() < .5:
        x, d, z = carvalho.slope(u+r.uniform(0,w),t+.02)
        k = 1/lens.scale(d)
        q = Plot(b,x,d-1.4,z+.05,r.uniform(-.4,.4),k)
        for i in range(r.choice((1,2,3))):
            q.block(.17*i,.02*i,.05,.13,.1,.12,r.choice(('Cal','Cal','Reboco creme')))
            rings(q,[[(.17*i+c*(.08 if e else .05),.02*i+f*(.065 if e else .005),y) for c,f in ((-1,-1),(1,-1),(1,1),(-1,1))] for y,e in ((.11,1),(.16,0))],'Telha')
bd.put(b,'Socalcos do Minho',0,0,0,haze=.33,paint=True,sky=.08)
bd.put(wood_edge,'Carvalhos entre os campos',0,0,0,haze=.33,paint=True,sky=.08)


def escada(u, top):
    """Where no tree may stand on the hill. A tree also hides what lies behind it."""
    for o in (0.,.004,.008):
        t = (baixo-top+o)/(baixo-alto)
        if -.08 < t < 1.02 and abs(u-eixo) < meia(t)+.15:
            return True
    if top < alto+.004 and abs(u-eixo) < .56 or abs(u-eixo) < .12 and top < .4405:
        return True
    if abs(u+6.55-.36*(.4385-top)/.064) < .11:
        return True
    return any(abs(u-a) < .17 and -.006 < top-c < .006 for a,c in capelas)


mata('Mata do Bom Jesus',jesus,3300,-13.6,3.6,(.24,.4),escada,.13)
mata('Mata do Sameiro',sameiro,2500,-1.,24.,(.2,.34),lambda u,top: abs(u-7.9) < .62 and top < alto_s[1]+.022 or min(abs(u-14.2),abs(u-18.1)) < .24 and top < .4,.25)


group('19  •  Árvores e canteiros')
crowns = Batch([foliage('Folha '+h,h) for h in
                ('2c4a2b','3b6033','527c39','6e9640','93ab4c','24402b','30543a','44703f','6b8a4a','8c8f45','a9a452')])
twigs, wood = city_parts(), Random(5150)
tilia, magnolia, platano, oliveira = (0,1,2,3), (5,6,7,2), (1,2,3,4), (1,8,9,10)


def sprig(p, r, h, shade, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],wood.choice(shade[1:] if u > -.1 else shade[:2]))


def arvore(x, d, z, h, spread=1., shade=tilia, sprigs=18, n=9, leaf=1., fruit=None):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Tronco',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Tronco',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        sprig(xyz(*c),k*spread,k,shade,n,leaf)
        if fruit and j%3:
            for _ in range(3):
                e = wood.uniform(0,2*pi)
                tufo(c[0]+.9*k*spread*cos(e),c[1]+.9*k*spread*sin(e),c[2]+wood.uniform(-.2,.7)*k,.045*h**.5,.05*h**.5,fruit)
    span.finish()


def cipreste(x, d, z, h):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.8*h),.02*h,'Tronco',.004*h,5)
    for j in range(34):
        t, a = (j+.5)/34, 2.4*j
        w = h*.075*min(1.,3.4*(t+.08))*(1.08-t)**.55
        sprig(xyz(x+w*cos(a),d+w*sin(a),z+h*(.07+.87*t)),h*.072*(1.15-.6*t),h*.1,(5,6,6,7),7)
    span.finish()


def chao_em(x, d):
    return town.ground(x,d) if d > town.near else 0.


for i,d in enumerate((15.6,17.6,19.8,22.2,24.8,27.6,34.6,38.,42.,47.,53.,60.)):
    # Lime trees line the way from the old town to Avenida Central.
    for s in (-1,1):
        x = linha([(q[1],q[0]) for q in avenida],d)+s*1.05*town.size(d)
        if s > 0 and d < 17.:
            continue
        arvore(x,d,chao_em(x,d),1.55*town.size(d)*wood.uniform(.9,1.12),1.1,tilia if (i+s)%3 else platano,10 if d < 30. else 7,8 if d < 30. else 6)
for u,v,h,kind in ((-2.95,2.2,1.9,magnolia),(-3.35,4.9,2.3,magnolia),(-3.,7.6,2.,tilia),(-3.3,10.2,2.3,magnolia),(-2.9,12.6,1.9,platano),(2.95,12.9,1.5,magnolia)):
    q = Plot(city_parts(),*jardim[:2],0.,jardim[2])
    x, d, _ = q.point(u,v)
    arvore(x,d,0.,h,1.05,kind,16,9)
for x,d,h in ((-19.6,-1.6,1.5),(-12.4,-1.2,1.5),(-19.7,-4.4,1.6),(-12.2,-4.6,1.55),(-19.8,-7.3,1.5),(-12.3,-7.8,1.6)):
    arvore(x,d,0.,h,1.1,magnolia if d < -5. else tilia,13,8)
for x,d,h,k in ((-8.,-20.6,1.7,'laranja'),(-9.8,-18.4,1.5,'laranja'),(-8.6,-16.6,1.6,'rosa'),(-1.4,-21.4,1.3,'laranja'),(-1.7,-18.2,1.4,'rosa'),
                (5.4,-21.6,1.7,'laranja'),(6.9,-19.6,1.8,'vermelha'),(5.2,-18.6,1.5,'laranja'),(14.6,-21.8,1.8,'laranja'),(17.4,-20.4,1.9,'rosa'),
                (20.4,-21.6,1.7,'laranja'),(15.6,-19.,1.5,'laranja'),(-16.4,-17.4,1.8,'laranja'),(-19.4,-16.6,1.9,'rosa'),(-15.2,-19.4,1.6,'laranja'),
                (-20.8,-19.6,1.8,'vermelha'),(-18.,-19.9,1.6,'laranja')):
    # Orange trees and camellias in the back gardens.
    if plots.fits(x,d,.5,.5):
        arvore(x,d,0.,h,1.05,magnolia,11,8,1.,k)
for x in (-22.,-19.4,-16.8,-14.2,5.6,8.2,10.8,13.4,16.,18.6,21.2,23.8):
    arvore(x+wood.uniform(-.2,.2),frente(x)-3.3,0.,1.35*wood.uniform(.9,1.1),1.1,magnolia,10,8,1.,'laranja' if x%2 > .7 else None)
for x,d,h,kind in ((-18.6,-39.6,3.9,platano),(-13.4,-38.6,3.3,tilia),(-20.2,-47.6,4.6,tilia),(-14.6,-48.4,3.9,platano),(-9.6,-47.8,3.3,tilia),(1.4,-48.6,3.5,platano),
                   (6.4,-38.8,3.3,platano),(11.2,-39.4,3.6,tilia),(6.8,-49.,4.1,tilia),(12.4,-48.,4.4,platano),(17.6,-39.8,3.8,tilia),(18.6,-48.6,4.6,tilia),(22.6,-41.,4.2,platano)):
    arvore(x,d,0.,h,1.2,kind,26,10,.84)
def azalea(x, d, r, tone):
    """A low round shrub full of blossom."""
    span = TreeSpan(x,d,0.,crowns,twigs)
    twigs.tube((x,d,0.),(x,d,.5*r),.05*r,'Tronco',.03*r,4)
    for j in range(7):
        a, w = 2.4*j, .62*r*sqrt((j+.3)/7)
        sprig(xyz(x+w*cos(a),d+w*sin(a),.62*r*(1.15-.5*(w/r)**2)),.5*r,.42*r,magnolia,7)
    span.finish()
    for j in range(int(46*r)):
        a, w = 2.4*j, r*sqrt((j+.5)/(46*r))
        tufo(x+w*cos(a),d+w*sin(a),r*(1.12-.62*(w/r)**2),.06,.06,tone)


for i,(x,d) in enumerate(((-20.8,-35.8),(-18.9,-42.6),(-12.2,-35.8),(-12.3,-42.6),(5.2,-42.5),(12.3,-35.8),(5.3,-35.9),(12.4,-42.6),(15.4,-42.6),(15.5,-35.9),(20.9,-42.7),
                          (-19.6,-32.),(-17.2,-32.1),(-14.8,-32.3),(-12.6,-32.5),(5.4,-32.4),(7.8,-32.4),(10.4,-32.5),(12.4,-32.5),(15.6,-32.6),(18.2,-32.7),(20.8,-32.7),
                          (-20.8,-45.8),(-17.4,-46.),(-12.6,-45.8),(-8.9,-45.7),(-6.,-46.2),(-1.4,-46.2),(2.3,-45.7),(5.3,-45.8),(9.8,-46.),(12.4,-45.8),(15.6,-45.8),(21.6,-45.8),
                          (-10.6,-14.),(9.3,-15.5),(12.8,-15.3),(10.,3.4),(11.2,4.2),(14.6,4.2))):
    azalea(x,d,.34+.1*(i%3),('rosa','vermelha','branca','laranja','roxa')[(3*i+i//4)%5])
for x,d,h,kind in ((17.4,7.3,1.5,tilia),(21.6,6.8,1.7,platano),(20.2,11.,1.6,magnolia),(-15.4,9.6,1.7,magnolia),(-19.2,9.8,1.8,tilia),(10.7,5.6,1.7,tilia),(9.6,8.6,1.9,magnolia),(10.7,11.2,1.8,tilia),(15.3,5.,1.6,platano),(15.2,7.4,1.5,tilia),(-22.6,3.6,2.1,tilia),
                   (-11.3,-10.9,1.6,tilia),(-13.6,-12.6,1.7,magnolia),(12.4,-13.6,1.5,magnolia),(-9.2,-31.2,1.7,platano),(1.4,-30.9,1.7,platano)):
    arvore(x,d,0.,h,1.1,kind,14,8)
for x,d in ((-10.9,-35.6),(4.,-35.6),(-10.9,-42.8),(4.,-42.8)):
    cipreste(x,d,0.,2.3)


def macico(x, d, a, b, tones, n):
    """An oval bed of flowers, each colour in a ring of its own."""
    for i in range(n):
        r, t = sqrt((i+.5)/n), 2.4*i
        tufo(x+a*r*cos(t),d+b*r*sin(t),.05,.075*broto.uniform(.85,1.2),broto.uniform(.12,.19),tones[min(len(tones)-1,int(r*len(tones)))])


for k in range(4):
    a = k*pi/2+pi/4
    macico(fonte[0]+4.*cos(a),fonte[1]+.8*4.*sin(a),.95,.6,(('amarela','vermelha','branca'),('branca','roxa','rosa'))[k%2],130)
for x,d,k in ((-16.4,-35.9,0),(8.8,-35.9,1),(19.,-35.9,0),(-16.8,-43.,1),(8.9,-43.,0),(-3.6,-45.6,1),(19.,-43.,1)):
    macico(x,d,1.7,.42,(('vermelha','amarela','branca'),('roxa','rosa','branca'))[k],150)
for x,d in ((-16.45,-39.2),(8.8,-39.2),(19.,-39.2)):
    macico(x,d,.5,.5,('vermelha','amarela','laranja'),70)
flores.flush('Terrace flowers')
twigs.draw('Crown clusters • branches',0,0,0)
crowns.flush('Crown clusters')['breeze'] = .34


group('20  •  Vida na cidade')
for name,tone,shade in (('Serrim','a63249','75233d'),('Cravo','ffd168','df8a35'),
                        ('Alecrim','287465','18483b'),('Sal grosso','fff6ce','ebcfab')):
    surface(name,tone,.84,texture=(shade,(13.,11.,7.),.014))


def tapete(q):
    """A sawdust and salt carpet inspired by the Aclamação de Flores at Largo do Paço."""
    placa(q,[(-1.19,-9.14),(1.19,-9.14),(1.19,-1.14),(-1.19,-1.14)],'Serrim',.031)
    for s in (-1,1):
        a,b = sorted((s*.861,s*1.119))
        placa(q,[(a,-9.07),(b,-9.07),(b,-1.21),(a,-1.21)],'Alecrim',.039)
        for i in range(22):
            v = -8.94+i*.362
            u = s*.99
            placa(q,[(u-.116,v),(u,v-.146),(u+.116,v),(u,v+.146)],
                  'Sal grosso' if i%2 else 'Cravo',.049)
    for j in range(5):
        v = -1.94-j*1.6
        for k in range(12):
            f = Plot(q,0,v,.041,pi*k/6+j*pi/12,.791 if k%2 else 1.)
            m = ('Sal grosso','Cravo')[(j+k)%2]
            placa(f,[(.162,0),(.464,-.109),(.638,-.081),(.737,0),(.638,.081),(.464,.109)],m,0.)
        for radius,z,m in ((.197,.051,'Alecrim'),(.108,.061,'Cravo')):
            placa(q,[(radius*cos(i*pi/6),v+radius*sin(i*pi/6)) for i in range(12)],m,z)
    for s in (-1,1):
        for i in range(6):
            u,v = s*1.334,-1.271-i*1.559
            lathe(q,u,v,[(.014,.076),(.096,.094),(.126,.082)],'Serrim',7)
            lathe(q,u,v,[(.118,.071),(.22,.083),(.237,.067)],'Candeeiro',7)
            lathe(q,u,v,[(.233,.106),(.273,.039),(.302,.019)],'Latão',7)
            lamp('Tapete • lanterna',xyz(*q.point(u,v,.311)),1.43,.08,'ffc168')


p = city_parts()
tapete(Plot(p,*se[:2],0.,se[2],se[3]))
p.draw('São João • tapete',0,0,0)
trajes = ['c9503f','2f5d86','e4c15c','f2ece0','4a7a5b','8d5a8c','d98a5b','3a3f4c','8fb0c4','b5483f','efe0c4','5f7f8d']
p = city_parts()


def mesa(p, x, d, r, m):
    """A parasol over a table and its chairs."""
    p.vertical(x,d,0.,.86,.018,'Ferro',n=4)
    lathe(p,x,d,[(.66,r),(.71,r),(.88,.03)],m,8,pi/8,caps=False)
    p.vertical(x,d,.2,.22,.16,'Cal',n=8)
    for i in range(3):
        a = 2.1*i+x
        u, v = x+.28*cos(a), d+.28*sin(a)
        p.block(u,v,.1,.11,.11,.02,'Portada')
        p.block(u+.05*cos(a),v+.05*sin(a),.17,.1,.03,.14,'Portada')
        p.vertical(u,v,0.,.1,.02,'Ferro',n=4)


for x,d,m in ((7.1,-12.6,'Pano'),(8.,-11.6,'Pano'),(7.3,-10.6,'Pano'),(8.2,-9.5,'Pano'),(7.4,-8.5,'Pano'),(8.3,-7.4,'Pano'),
              (-1.6,-11.9,'Toldo vermelho'),(-.6,-12.1,'Toldo vermelho'),(-1.5,-10.9,'Toldo vermelho'),(-2.,-9.9,'Toldo vermelho'),
              (11.2,8.6,'Toldo vermelho'),(11.3,9.6,'Toldo vermelho'),(12.1,9.1,'Toldo vermelho'),(-4.6,-6.1,'Toldo verde'),(-4.65,-5.1,'Toldo verde'),(-4.6,-4.1,'Toldo verde'),(-18.6,.4,'Pano'),(-17.5,.5,'Pano'),(-13.6,.4,'Pano')):
    mesa(p,x,d,.4,m)
p.draw('Esplanadas',0,0,0)
passeio = Random(41)
walks = [(souto(d)+passeio.uniform(-.55,.55),d,.02,passeio.choice((1,2,2,3))) for d in [-25.+1.05*i for i in range(38)]]
walks += [(paio(d)+passeio.uniform(-.7,.7),d,.02,passeio.choice((1,2,2))) for d in [-25.+1.5*i for i in range(8)]]
q = Plot(city_parts(),*se[:2],0.,se[2],se[3])
for i in range(20):
    u,v = (1 if i%2 else -1)*passeio.uniform(1.9,2.65),passeio.uniform(-8.45,-1.52)
    walks.append((*q.point(u,v)[:2],.024,passeio.choice((1,2,2,3,4))))
walks += [(passeio.uniform(-10.2,-5.),passeio.uniform(-6.6,-2.2),.02,passeio.choice((1,2,3))) for _ in range(7)]
walks += [(passeio.uniform(-20.,-12.4),passeio.uniform(-8.6,.6),.02,passeio.choice((1,2,2,3))) for _ in range(12)]
walks += [(x+passeio.uniform(-.6,.6),frente(x)-passeio.uniform(.35,.8),.02,passeio.choice((1,2,2,3))) for x in range(-21,23,2)]
walks += [(x+passeio.uniform(-.8,.8),frente(x)-passeio.uniform(3.4,3.9),.02,passeio.choice((1,2,2))) for x in range(-20,22,4)]
walks += [(passeio.uniform(11.2,15.4),passeio.uniform(4.8,11.2),.02,passeio.choice((1,2,2,3))) for _ in range(11)]
walks += [(passeio.uniform(-9.6,1.8),passeio.uniform(-34.2,-30.6),.02,passeio.choice((1,2,2,3))) for _ in range(12)]
walks += [(-6.4,-32.,.02,3),(-2.2,-31.6,.02,2),(-4.6,-33.2,.02,2),(-7.4,-37.6,.02,2),(.4,-36.6,.02,3),(-3.,-41.6,.02,2),(-8.,-44.2,.02,2),(2.4,-44.3,.02,3),(13.9,-38.,.02,2),
          (14.,-42.6,.02,2),(-11.,-39.6,.02,3),(9.,-34.5,.02,2),(-15.,-34.4,.02,2),(17.,-44.2,.02,2)]
q = Plot(city_parts(),*jardim[:2],0.,jardim[2])
walks += [(*q.point(u,v)[:2],.02,n) for u,v,n in ((0,1.,2),(.05,3.,1),(-.1,5.2,2),(.9,8.9,2),(-1.,8.,2),(1.6,9.1,1),(-1.9,9.3,2),(0,10.6,1))]
strollers('Bracarenses',9,walks,trajes,.33)
for i,x in enumerate((-20.4,-17.9,-14.9,-10.6,1.6,4.4,8.9,13.,15.6,19.4)):
    way = i%2
    saloon('Carro',x,frente(x)-(1.36 if way else 2.14),.02,.88,-.0997+(pi if way else 0.),('c2453b','e9e6df','33475f','8f979c','ecc65a','274c43','b9c3c8')[i%7])
b = city_parts()
b.tube((-17.2,-11.3,3.3),(-17.2,-11.3,4.5),.02,'Ferro',n=5)
b.draw('Câmara • mastro',0,0,0)
tricolour('Câmara • bandeira',-17.2,-11.3,4.48,.66,('3f7d4c','3f7d4c','c23b34','c23b34','c23b34'),.05,vertical=True)


group('21  •  Luzes')
for i in range(11):
    d, s = -23.4+3.6*i, -1 if i%2 else 1
    city_lamp(souto(d)+s*.66,d,0.,1.2,'classic',power=17.)
for x,d,h,style,power in ((paio(-23.)-.8,-23.,1.2,'classic',17.),(paio(-19.5)+.8,-19.5,1.2,'classic',17.),(paio(-16.)-.8,-16.,1.2,'classic',17.),
                          (-1.8,-6.4,1.35,'double',15.),(8.9,-5.4,1.35,'double',15.),(6.2,-12.9,1.3,'double',15.),(1.6,-11.4,1.3,'double',15.),
                          (-9.9,-3.1,1.2,'classic',17.),(-5.3,-7.,1.2,'classic',17.),(-19.,-9.2,1.3,'classic',18.),(-12.6,-9.4,1.3,'classic',18.),
                          (-18.6,-.3,1.3,'classic',18.),(-13.4,-.2,1.3,'classic',18.),(-15.8,-6.4,1.3,'double',14.),
                          (-6.5,-35.2,1.5,'classic',44.),(-.7,-35.2,1.5,'classic',44.),(-6.6,-39.8,1.5,'classic',44.),(-.6,-39.8,1.5,'classic',44.),
                          (-12.6,-34.4,1.5,'classic',44.),(5.,-34.4,1.5,'classic',44.),(13.9,-34.6,1.5,'classic',44.),(13.9,-44.2,1.5,'classic',0.),
                          (-10.9,-44.4,1.5,'classic',0.),(3.8,-44.4,1.5,'classic',0.)):
    city_lamp(x,d,0.,h,style,power=power)
for i in range(11):
    x = -20.6+4.15*i
    city_lamp(x,frente(x)-.82,0.,1.25,'classic',power=17.)
q = Plot(city_parts(),*jardim[:2],0.,jardim[2])
for u,v in ((0.,6.95),(-.95,10.),(.95,10.)):
    x, d, _ = q.point(u,v)
    city_lamp(x,d,0.,.8,'globe',power=6.)
for x,d in ((12.6,5.2),(14.4,10.6),(9.9,-3.6),(14.4,-7.6),(18.6,-7.2),(16.4,-2.4),(20.6,-2.)):
    city_lamp(x,d,0.,1.2,'classic',power=17.)
q = Plot(city_parts(),*se[:2],0.,se[2],se[3])
for a,b,power in (((-3.4,-4.6,.25),(-2.,0.,4.8),230.),((3.4,-4.6,.25),(2.,0.,4.8),230.),((0.,-5.2,.25),(0.,0.,5.6),110.),
                  ((-7.6,5.6,.25),(-3.,6.8,3.2),130.),((4.2,11.8,.25),(1.6,12.4,4.8),110.)):
    x, d, z = q.point(*b)
    lamp('Sé • projetor',xyz(*q.point(*a)),power,.6,'ffd3a0',xyz(x,d,z))
for u in (-2.74,2.74):
    x, d, z = q.point(u,1.05,6.1)
    lamp('Sé • sineira',xyz(x,d,z),16.,.12,'ffc27a')
lamp('Sé • galilé',xyz(*q.point(0.,1.2,1.7)),15.,.15,'ffbe74')
x, d, _ = Plot(city_parts(),*porta_nova[:2],0.,porta_nova[2]).point(0.,-2.1)
lamp('Arco • projetor',xyz(x,d,.2),60.,.3,'ffd3a0',xyz(porta_nova[0],porta_nova[1],2.4))
q = Plot(city_parts(),*corte[:2],0.,corte[2])
for u in (-1.6,1.5):
    x, d, _ = q.point(u,0.)
    lamp('Paço • projetor',xyz(*q.point(u,-1.5,.12)),30.,.3,'ffcf98',xyz(x,d,1.1))

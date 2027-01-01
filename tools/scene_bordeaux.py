"""Bordeaux. The Place de la Bourse and its water mirror, seen across the Garonne from the right bank."""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

# The camera looks along 253 degrees, square on to the royal front.
pitch, distance, target = 15., 200., 1.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,430.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments

sort = Random(1730)
fleuve = -1.3

for name,tone,shade in (
        ('Pierre','efd6a4','d4b27c'), ('Pierre claire','faeacb','e3cb9c'), ('Pierre dorée','e6c590','c59f68'),
        ('Pierre blonde','f3e0b8','d8bd8b'), ('Pierre rosée','e3bf9c','c3987a'), ('Pierre patinée','c4ae8b','9a8465'),
        ('Dalles','cbbfab','aa9b84'), ('Pavés','bcaa8d','97846a'), ('Asphalte','77736f','605c59'),
        ('Granit','7b7f86','5d6169'), ('Voie','a99d8c','8a7d6c'), ('Herbe','8ba252','5e7a3a'),
        ('Vase','937a5b','6d573e'), ('Sable','d2b98f','b2976e')):
    surface(name,tone,.76,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,shade in (('Refends','ecd2a0','cdab76'), ('Quai','b7a88f','8b7c66'), ('Quai mouillé','7d6d57','574a3a')):
    city_bond(surface(name,tone,.78,texture=(shade,(2.6,2.8,3.1),.014)),True)
for name,tone,shade in (('Ardoise','626d82','434c5f'), ('Ardoise claire','75829a','525d73'), ('Tuile','cd9164','a26a45'),
                        ('Tuile rose','c47f5c','98583f'), ('Tuile paille','d9a878','b0805a')):
    city_bond(surface(name,tone,.72,texture=(shade,(1.2,1.4,2.1),.018)),course=.115)
surface('Plomb','929ca8',.42,.4,('6d7683',(3.,3.,1.4),.008))
surface('Fonte','2d3a3a',.45,.4)
surface('Bronze vert','6f8f7c',.45,.3,('4a6a59',(3.,3.,2.),.01))
surface('Or','f0c057',.28,.7)
surface('Vernis','a4683a',.5,texture=('74452a',(4.,4.,.6),.01))
surface('Toile','fbf4e2',.75)
surface('Globe','ffe4b0',.3,glow=5.6)
surface('Écume','c2d9dc',.24,.13,glow=.17)
surface('Reflet','fcf3d2',.15,.36,glow=.52)
surface('Coquelicot','ec4632',.58,glow=.12)
surface('Rail','4a4744',.4,.5)
city_bond(surface('Brique','b5735a',.8,texture=('8c4f3c',(3.,3.,3.),.01)),course=.07)
surface('Nacre','eef0f0',.3,.1)
surface('Buis','5d7a3c',.85,texture=('3c5528',(9.,9.,9.),.03))
surface('Terre','7d6148',.9)
surface('Coque','26333c',.35)
# Panes that are dark by day and lit from dusk to dawn.
for name,tone,glow in (('Vitrage','ffc987',.8), ('Croisée','ffb450',1.8)):
    surface(name,'33424c',.16,.2,glow=glow).node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color(tone)
surface('Mât','d8a765',.5)
surface('Bleu','2f5f9c',.35)
blondes = ('Pierre','Pierre blonde','Pierre dorée','Pierre rosée','Pierre blonde','Pierre patinée')
lueurs = []


def ciel_reflechi():
    """The painted sky cannot be mirrored. Give glossy rays a sky of their own, warm at the horizon."""
    tones = {
        'evening': (('6b5a4c',.8), ('ffc890',1.4), ('ffc07e',1.75), ('e2a2ae',1.4), ('b9b2da',1.3), ('5f8be0',.85)),
        'day':     (('7a7468',.9), ('f2f7ff',1.4), ('dcecff',1.55), ('b4d6ff',1.45), ('a9ccf4',1.2), ('4f8ee0',.9)),
        'dawn':    (('51485a',.7), ('ffcaa8',1.2), ('ffbf9a',1.45), ('d6a0ba',1.2), ('a5a4da',1.), ('5468bc',.7)),
        'dusk':    (('2a2632',.6), ('f79a7c',.85), ('ef8d7f',.92), ('b2759f',.85), ('8a78b8',.75), ('2c3c86',.5)),
        'night':   (('10131f',.6), ('8a6f7e',.42), ('6a6494',.42), ('42508e',.42), ('3f55a0',.62), ('0d1a48',.34))}
    nt = sc.world.node_tree
    new, link = nt.nodes.new, nt.links.new
    split, ramp = new('ShaderNodeSeparateXYZ'), new('ShaderNodeValToRGB')
    link(new('ShaderNodeTexCoord').outputs['Generated'],split.inputs[0])
    link(split.outputs['Z'],ramp.inputs[0])
    stops = ramp.color_ramp.elements
    for t in (.1,.271,.289,.34):
        stops.new(t)
    for frame,phase in moments:
        for stop,tone in zip(stops,tones[phase]):
            key(stop,'color',color(*tone),frame)
    dome, mix = new('ShaderNodeBackground'), new('ShaderNodeMixShader')
    link(ramp.outputs[0],dome.inputs[0])
    link(new('ShaderNodeLightPath').outputs['Is Glossy Ray'],mix.inputs[0])
    link(nt.nodes['Background'].outputs[0],mix.inputs[1])
    link(dome.outputs[0],mix.inputs[2])
    link(mix.outputs[0],next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD').inputs['Surface'])


ciel_reflechi()


class Lieu(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up. flip mirrors u."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1., flip=False):
        super().__init__()
        self.into, self.at, self.flip = into, (x,d,z), flip
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        u = -u if self.flip else u
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Lieu) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        f = -1 if self.flip else 1
        self.into.add([(x+self.c*f*u-self.s*v,d+self.s*f*u+self.c*v,z+self.k*w) for u,v,w in vs],
                      [tuple(q)[::-1] for q in fs] if self.flip else fs,m)


def quai(x):
    """The edge of the quay. It bends towards the viewer on both sides, the crescent of the Port de la Lune."""
    return -22.6-(.034*(x+9.)**2 if x < -9. else .022*(x-10.)**2 if x > 10. else 0.)


def alignement(x):
    """The line of the house fronts along the quays."""
    t, s = max(0.,-x-11.6), max(0.,x-14.)
    return -3.86-.05*t-.02*t*t-.02*s*s


def rive(x):
    """The near bank."""
    return -43.4-.013*(x-3.)**2-.5*sin(.31*x+.4)


def bande(p, xs, lo, hi, z, m, sub=1):
    """A level strip of ground between two curves."""
    for a,b in zip(xs,xs[1:]):
        for k in range(sub):
            p.face([(x,lo(x)+(hi(x)-lo(x))*t/sub,z) for x,t in ((a,k),(b,k),(b,k+1),(a,k+1))],m)


def nappe(p, line, section, m, caps=False):
    """Sweep a section of (offset, height) along a line, mitred at its corners. The offset runs to the left."""
    way = [atan2(b[1]-a[1],b[0]-a[0]) for a,b in zip(line,line[1:])]
    rows = []
    for i,(x,d) in enumerate(line):
        a, b = way[max(0,i-1)], way[min(i,len(way)-1)]
        k = 1/cos((b-a)/2)
        n = -sin((a+b)/2)*k, cos((a+b)/2)*k
        rows.append([(x+n[0]*o,d+n[1]*o,z) for o,z in section])
    for r,s in zip(rows,rows[1:]):
        for j in range(len(section)-1):
            p.face([r[j],s[j],s[j+1],r[j+1]],m)
    if caps:
        p.face(rows[0][::-1],m)
        p.face(rows[-1],m)


def vitre(lit=.24):
    return sort.choice(('Croisée','Croisée','curtain')) if sort.random() < lit else sort.choice(('cool','cool','smoke'))


group('09  •  Garonne')
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .022
nt.nodes['Vector Math'].inputs[1].default_value = 1.5, 5.2, 1.
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value, shader.inputs['Metallic'].default_value = .12, .1
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('715f4b'), color('8c7860')


def onde(i, j):
    x = -34.+i*.34
    lo, hi = rive(x)-1., quai(x)+.3
    d = lo+(hi-lo)*j/160
    t = sin(.884*x+.426*d)+.563*sin(.217*x-.735*d)
    h = .013*cos(.417*x+1.473*d+t)+.008*sin(1.178*x-3.187*d+.618*t)
    return xyz(x,d,fleuve+h+.004*sin(6.852*d+1.236*x+.773*cos(.721*d)))


grid_mesh('Garonne',200,160,onde,'Fjord')

group('10  •  Quais')
large = [-34.+.8*i for i in range(86)]
p = city_parts()
seuil = lambda x: 6.2 if abs(x) < 12. else alignement(x)+2.7
bande(p,large,quai,seuil,0.,'Pavés',4)
bande(p,large,seuil,lambda x: 9.,-.06,'Pavés')
p.draw('Road bed',0,0,0)
p = city_parts()
nappe(p,[(x,quai(x)) for x in large],[(0.,-2.1),(0.,-.72)],'Quai mouillé')
nappe(p,[(x,quai(x)) for x in large],[(-.01,-.74),(-.01,-.06)],'Quai')
nappe(p,[(x,quai(x)) for x in large],[(-.07,-.1),(-.07,.07),(.36,.07),(.36,-.02)],'Pierre claire')
p.draw('Quay coping',0,0,0)
p = city_parts()
bande(p,large,lambda x: alignement(x)-.5,lambda x: alignement(x)+.6,.03,'Dalles')
bande(p,large,lambda x: alignement(x)-1.75,lambda x: alignement(x)-.5,.012,'Asphalte')
bande(p,large,lambda x: alignement(x)-3.,lambda x: alignement(x)-1.85,.02,'Voie')
bande(p,large,lambda x: quai(x)+.36,lambda x: alignement(x)-3.05,.03,'Dalles',3)
p.draw('Towpath',0,0,0)


group('11  •  Place de la Bourse')
haut = 3.15
# The wing on the left, from the quay round the canted corner to the street. The other one mirrors it.
aile = (-11.4,-3.86), (-6.,-3.86), (-6.,1.5), (-4.1,3.4), (-1.85,3.4)
fond = 2.5


def fenetre(q, u, z, w, h, rise, glass, y=0., trim='Pierre claire', steps=5):
    """A window with a segmental head in its moulded surround."""
    arch(q,u,y-.012,z,w,h,rise,glass,steps)
    archivolt(q,u,y-.045,z+h-rise,w/2,rise,.036,.045,trim,steps)
    for s in (-1,1):
        q.block(u+s*(w/2+.018),y-.022,z+(h-rise)/2,.036,.046,h-rise,trim)
    q.block(u,y-.04,z+h+.022,.055,.08,.085,trim)
    q.face([(u+s*.009,y-.017,t) for s,t in ((-1,z),(1,z),(1,z+h-.01),(-1,z+h-.01))],'joinery')
    for t in (.36,.68):
        q.face([(u+s*w/2,y-.016,z+t*h+o) for s,o in ((-1,-.008),(1,-.008),(1,.008),(-1,.008))],'joinery')


def travee(q, u, y=0., balcon=True):
    """One bay of Gabriel's elevation: an arcade with its mask, the main floor with a balcony, the upper floor."""
    arch(q,u,y-.012,.03,.3,.92,.15,vitre(.28),8)
    archivolt(q,u,y-.04,.8,.15,.15,.042,.04,'Pierre claire',8)
    q.block(u,y-.045,1.,.075,.09,.13,'Pierre claire')
    fenetre(q,u,1.32,.23,.72,.07,vitre(),y)
    if balcon:
        q.block(u,y-.07,1.262,.37,.14,.036,'Pierre claire')
        q.block(u,y-.128,1.43,.35,.012,.018,'Fonte')
        for i in range(6):
            q.block(u+(i-2.5)*.066,y-.128,1.35,.009,.009,.15,'Fonte')
    fenetre(q,u,2.36,.2,.44,.06,vitre(),y)


def colonne(q, u, y, z0, z1, r=.07):
    q.block(u,y,z0+.03,2.7*r,2.7*r,.06,'Pierre claire')
    lathe(q,u,y,[(z0+.06,1.25*r),(z0+.1,1.2*r),(z0+.12,r),(z0+.5*(z1-z0),.98*r),(z1-.15,.84*r),(z1-.12,1.1*r),(z1-.05,1.3*r)],
          'Pierre claire',9)
    q.block(u,y,z1-.09,3.3*r,2.*r,.07,'Pierre claire')
    q.block(u,y,z1-.025,3.*r,2.7*r,.05,'Pierre claire')


def fronton(q, u, y, z, w, h, t=.16):
    """A pediment with a sculpted group between its raking cornices."""
    polygon(q,[(u-w/2+.05,z),(u+w/2-.05,z),(u,z+h-.05)],y+.05,t,'Pierre')
    a = atan2(h,w/2)
    long = hypot(h,w/2)+.05
    for s in (-1,1):
        q.add([(u+s*(cos(a)*i*long-w/2-.03)+s*sin(a)*0.,y+j,z+sin(a)*i*long+k) for k in (0.,.075) for j in (-.06,t) for i in (0,1)],
              [f if s > 0 else f[::-1] for f in ((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6))],'Pierre claire')
    for x,k in ((0.,1.),(-.17,.72),(.17,.74),(-.33,.48),(.34,.46),(-.5,.26),(.5,.28)):
        x *= w/1.7
        b = min(.62*h*k,h*(1-2*abs(x)/w)-.09)
        if b > .05:
            lathe(q,u+x,y+.04,[(z+.01,.07),(z+.5*b,.055),(z+.68*b,.06),(z+.78*b,.03),(z+.86*b,.036),(z+b,.012)],'Pierre claire',6)


def lucarne(q, u, y, z, m='Ardoise'):
    """A stone dormer with a curved head."""
    q.block(u,y+.2,z+.15,.27,.4,.34,'Pierre')
    fenetre(q,u,z+.03,.15,.27,.06,vitre(),y,steps=4)
    lathe_ = [(u+.17*cos(a),z+.31+.1*sin(a)) for a in (0.,.6,1.2,1.94,2.54,pi)]
    polygon(q,lathe_,y-.05,.55,m)


def souche(q, u, v, z, w=.5, h=.62):
    """A tall stone chimney with its pots."""
    q.block(u,v,z+h/2,w,.17,h,'Pierre')
    q.block(u,v,z+h,w+.07,.24,.05,'Pierre claire')
    for i in range(round(w/.12)):
        q.vertical(u+(i-(round(w/.12)-1)/2)*.12,v,z+h+.02,z+h+.15,.034,'terracotta',.026,n=5)


def epi(q, u, v, z, h=.42):
    """A lead finial on the ridge."""
    lathe(q,u,v,[(z,.05),(z+.2*h,.03),(z+.34*h,.065),(z+.5*h,.025),(z+.7*h,.035),(z+h,.004)],'Plomb',6)


def moulures(p, line):
    nappe(p,line,[(0.,1.12),(-.035,1.13),(-.06,1.2),(-.01,1.22)],'Pierre claire')
    nappe(p,line,[(0.,2.92),(-.05,2.95),(-.06,3.02),(-.13,3.07),(-.15,3.15),(.05,3.17)],'Pierre claire')


def aile_royale(p):
    nappe(p,aile,[(0.,0.),(0.,1.14)],'Refends')
    nappe(p,aile,[(0.,1.12),(0.,haut+.02)],'Pierre')
    nappe(p,aile,[(-.07,haut),(.3,3.94),(fond/2,4.3),(fond-.3,3.94),(fond+.07,haut),(fond,0.)],'Ardoise')
    moulures(p,aile)
    for (x,d),inner in ((aile[0],-1),(aile[-1],1)):
        ends = [(0.,0.),(0.,haut),(.3,3.94),(fond/2,4.3),(fond-.3,3.94),(fond,haut),(fond,0.)]
        p.face([(x,d+o,z) for o,z in ends][::-inner],'Pierre')
    for (a,b),n in zip(zip(aile,aile[1:]),(11,5,5,4)):
        L = hypot(b[0]-a[0],b[1]-a[1])
        q = Lieu(p,*a,0.,atan2(b[1]-a[1],b[0]-a[0]))
        for i in range(n):
            u = (i+.5)*L/n
            # The corner pavilion covers the end of the quay front and the start of the side.
            if (n == 11 and u > 2.85) or (b[0] == a[0] and u < 2.95):
                continue
            travee(q,u)
            if i%2 == (n == 11):
                lucarne(q,u,.06,3.24)
        if n == 11:
            for u in (.35,2.2):
                souche(q,u,1.25,4.12)
        elif n == 5 and b[0] != a[0]:
            souche(q,L/2,1.25,4.12)
        elif n == 4:
            souche(q,.6,1.25,4.12)
    # The corner pavilion, with a pediment towards the river and one towards the square.
    q = Lieu(p,-7.2,-3.98)
    w, l = 2.6, 2.88
    q.block(0,l/2,.57,w,l,1.14,'Refends')
    q.block(0,l/2,2.14,w-.01,l-.01,2.02,'Pierre')
    moulures(q,[(-w/2,l),(-w/2,0.),(w/2,0.),(w/2,l)])
    frieze(q,0,l/2,[(haut+.01,w+.16,l+.16),(haut+.12,w,l),(3.9,w-.42,l-.42),(4.42,w-.98,l-.98),(4.66,w-1.4,l-1.4)],'Ardoise')
    frieze(q,0,l/2,[(4.65,w-1.36,l-1.36),(4.72,w-1.36,l-1.36)],'Plomb')
    for s in (-1,1):
        epi(q,s*(w/2-.8),l/2,4.7)
    for f,span in ((q,w),(Lieu(q,w/2,l/2,0.,pi/2),l)):
        k = span/5.2
        f.block(0,-.04,.57,3.*k+.14,.09,1.14,'Refends')
        f.block(0,-.04,2.04,3.*k+.14,.09,1.8,'Pierre')
        for i in range(5):
            travee(f,(i-2)*k,-.085 if 0 < i < 4 else 0.)
        for i in range(4):
            colonne(f,(i-1.5)*k,-.15,1.22,2.95)
        f.block(0,-.12,3.05,3.*k+.34,.28,.2,'Pierre claire')
        fronton(f,0,-.24,3.15,3.*k+.5,.52,.4)


p = city_parts()
aile_royale(p)
aile_royale(Lieu(p,flip=True))
p.draw('Place de la Bourse',0,0,0)


def pavillon(p, x, d):
    """The free-standing pavilion between the two streets, under its square dome."""
    q = Lieu(p,x,d)
    w, l, top = 2.3, 2.5, 3.35
    q.block(0,l/2,.57,w,l,1.14,'Refends')
    q.block(0,l/2,2.24,w-.01,l-.01,2.22,'Pierre')
    line = [(-w/2,l),(-w/2,0.),(w/2,0.),(w/2,l)]
    nappe(q,line,[(0.,1.12),(-.035,1.13),(-.06,1.2),(-.01,1.22)],'Pierre claire')
    nappe(q,line,[(0.,top-.22),(-.05,top-.2),(-.06,top-.13),(-.14,top-.08),(-.16,top),(.05,top+.02)],'Pierre claire')
    for i in range(3):
        travee(q,(i-1)*.64)
    for t in (-1,1):
        f = Lieu(q,t*w/2,l/2,0.,t*pi/2)
        for i in range(4):
            travee(f,(i-1.5)*.56)
    for i in range(4):
        colonne(q,(i-1.5)*.64,-.09,1.22,top-.2,.078)
    q.block(0,-.08,top-.1,w+.02,.26,.2,'Pierre claire')
    fronton(q,0,-.2,top,w+.2,.62,.44)
    frieze(q,0,l/2,[(top+.01,w+.1,l+.1),(top+.16,w-.04,l-.04),(top+.62,w-.14,l-.14),(top+1.16,w-.44,l-.44),(top+1.6,w-.88,l-.88),
                    (top+1.86,w-1.3,l-1.3)],'Ardoise')
    frieze(q,0,l/2,[(top+1.85,w-1.22,l-1.22),(top+1.94,w-1.22,l-1.22)],'Plomb')
    frieze(q,0,l/2,[(top+1.94,.62,.62),(top+2.34,.62,.62)],'Pierre claire')
    for k in range(4):
        arch(Lieu(q,0,l/2,0.,k*pi/2),0,-.322,top+2.,.26,.3,.13,'Croisée',6)
    frieze(q,0,l/2,[(top+2.34,.74,.74),(top+2.42,.7,.7),(top+2.56,.5,.5),(top+2.74,.2,.2),(top+2.8,.08,.08)],'Plomb')
    epi(q,0,l/2,top+2.78,.46)
    for s in (-1,1):
        lucarne(q,s*.74,-.04,top+.42)


p = city_parts()
pavillon(p,0.,4.2)
p.draw('Pavillon central',0,0,0)

group('12  •  Miroir d’eau')
mirror = surface('Seine','c3cbd2',.025,.94).node_tree
bassin = -8.4, 8.4, -19.4, -7.75
x0, x1, d0, d1 = bassin
p = city_parts()
for a,b,c,e in ((x0-.45,x1+.45,d0-.45,d0),(x0-.45,x1+.45,d1,d1+.3),(x0-.45,x0,d0,d1),(x1,x1+.45,d0,d1)):
    p.block((a+b)/2,(c+e)/2,.03,b-a,e-c,.07,'Granit')
p.draw('Miroir • margelle',0,0,0)
mesh('Miroir d’eau',[xyz(x,d,.052) for x,d in ((x0,d0),(x1,d0),(x1,d1),(x0,d1))],[(0,1,2,3)],'Seine')


def reflets(steps):
    """Disturb just the reflection at each pair of feet. The granite
    itself stays level, with no need to tessellate the whole mirror."""
    new, link = mirror.nodes.new, mirror.links.new
    position = new('ShaderNodeNewGeometry').outputs['Position']

    def calc(op, a, b=0., clamp=False):
        node = new('ShaderNodeMath')
        node.operation, node.use_clamp = op, clamp
        for slot,value in zip(node.inputs,(a,b)):
            if isinstance(value,float):
                slot.default_value = value
            else:
                link(value,slot)
        return node.outputs[0]

    height = 0.
    for x,d,r in steps:
        dist = new('ShaderNodeVectorMath')
        dist.operation = 'DISTANCE'
        link(position,dist.inputs[0])
        dist.inputs[1].default_value = xyz(x,d,.052)
        t = calc('DIVIDE',dist.outputs['Value'],r)
        envelope = calc('SUBTRACT',1.,t,True)
        wave = calc('COSINE',calc('MULTIPLY',t,8*pi))
        height = calc('ADD',height,calc('MULTIPLY',envelope,wave))
    bump = new('ShaderNodeBump')
    bump.inputs['Distance'].default_value = .00064
    link(height,bump.inputs['Height'])
    link(bump.outputs[0],mirror.nodes['Principled BSDF'].inputs['Normal'])


def jeux():
    p, steps = city_parts(), []
    # A pair playing catch, with one foot in the air and the other flat
    # on the wet stone. The small sprays catch the evening light.
    for x,d,s,m in ((-3.32,-13.6,1,'Coquelicot'),(-1.76,-13.16,-1,'Bleu'),(3.3,-16.8,1,'eca522')):
        q = Lieu(p,x,d,.052,flip=s < 0)
        q.tube((0.,0.,0.),(-.034,0.,.128),.017,'d89f78',.021,5)
        q.tube((-.042,.05,.132),(-.089,.053,.081),.023,'d89f78',.015,5)
        q.tube((-.089,.053,.081),(-.164,.059,.11),.015,'d89f78',n=5)
        q.tube((-.05,.018,.099),(-.037,.018,.155),.05,'324a65',n=7)
        q.tube((-.039,.018,.135),(-.014,.018,.246),.041,m,.053,7)
        q.tube((0.,-.023,.23),(.097,-.059,.312),.014,'d89f78',n=5)
        q.tube((-.038,.058,.228),(-.135,.065,.238),.014,'d89f78',n=5)
        lathe(q,0.,.014,[(.232,.023),(.271,.04),(.307,.036)],'d89f78',7)
        lathe(q,-.012,.014,[(.282,.048),(.308,.045),(.328,.02)],'5a392a',7)
        for j in range(6):
            a = (j+.3)*pi/3
            u,v = .123*cos(a),.123*sin(a)
            q.tube((.55*u,.55*v,0.),(u,v,.022+.026*abs(sin(4*a))),.012,'Reflet',.005,4)
        steps.append((x,d,.83))
    lathe(p,-2.53,-13.23,[(.521,.015),(.558,.061),(.608,.055),(.641,.018)],'Coquelicot',9)
    # A striped parasol held above two walkers, clear of the central dome.
    u,v = 4.76,-14.72
    strollers('Sous l’ombrelle',57,[(u,v,.054,2)],['3d6488','Toile'],.404)
    steps.append((u,v,.98))
    p.tube((u,v,.264),(u+.076,v,.69),.012,'Fonte',n=5)
    for i in range(12):
        a,b = i*pi/6,(i+1)*pi/6
        p.face([(u+.076,v,.672)]+[(u+.076+.349*cos(t),v+.349*sin(t),.532-.046*cos(t))
                                   for t in (a,b)],'Coquelicot' if i%2 else 'Toile')
    p.draw('Jeux • pas dans l’eau',0,0,0)
    reflets(steps+[(-5.1,-18.1,.67),(2.1,-14.,.63),(-4.7,-10.8,.73)])


jeux()

group('13  •  Trois Grâces et candélabres')


def lanterne(p, x, d, z, h=1.2, bras=False):
    """A cast-iron street lamp, with two more lanterns on side arms if asked."""
    lathe(p,x,d,[(z,.055*h),(z+.09*h,.05*h),(z+.14*h,.022*h),(z+.78*h,.014*h)],'Fonte',6)
    for o,t in ((0.,.79),(-.17,.62),(.17,.62)) if bras else ((0.,.79),):
        if o:
            p.tube((x,d,z+.56*h),(x+o*h,d,z+t*h),.011*h,'Fonte',n=4)
        lathe(p,x+o*h,d,[(z+t*h,.03*h),(z+(t+.13)*h,.056*h)],'Globe',6)
        lathe(p,x+o*h,d,[(z+(t+.13)*h,.068*h),(z+(t+.17)*h,.03*h),(z+(t+.2)*h,.008*h)],'Fonte',6)


def figure(p, x, d, z, h, m, a=0., bras=True):
    """A draped standing figure."""
    lathe(p,x,d,[(z,.15*h),(z+.3*h,.12*h),(z+.5*h,.13*h),(z+.62*h,.085*h),(z+.78*h,.125*h),(z+.83*h,.05*h)],m,7,a)
    lathe(p,x,d,[(z+.83*h,.035*h),(z+.88*h,.065*h),(z+.95*h,.066*h),(z+h,.025*h)],m,6)
    if bras:
        for s in (-1,1):
            c = x+s*.24*h*cos(a), d+s*.24*h*sin(a), z+.62*h
            p.tube((x+s*.1*h*cos(a),d+s*.1*h*sin(a),z+.77*h),c,.036*h,m,.026*h,5)


p = city_parts()
nappe(p,[(-6.,-3.2),(-6.,1.5),(-4.1,3.4),(-1.85,3.4)],[(-.62,.0),(-.62,.035),(0.,.035)],'Dalles')
nappe(Lieu(p,flip=True),[(-6.,-3.2),(-6.,1.5),(-4.1,3.4),(-1.85,3.4)],[(-.62,.0),(-.62,.035),(0.,.035)],'Dalles')
gx, gd = 0., -.2
for a,b in ((1.28,1.5),(2.36,2.5)):
    rows = [[(gx+r*cos(i*pi/20),gd+r*sin(i*pi/20),.014) for i in range(41)] for r in (a,b)]
    for i in range(40):
        p.face([rows[0][i],rows[1][i],rows[1][i+1],rows[0][i+1]],'Pierre claire')
for k in range(12):
    a = (k+.5)*pi/6
    long = min(4.9/max(.01,abs(cos(a))),2.7/max(.01,abs(sin(a))))
    if long > 2.7:
        q = Lieu(p,gx,gd,0.,a)
        q.face([(2.5,-.05,.014),(long,-.05,.014),(long,.05,.014),(2.5,.05,.014)],'Pierre claire')
p.draw('Place • calepinage',0,0,0)

p = city_parts()
lathe(p,gx,gd,[(0.,1.2),(.09,1.2),(.1,1.08),(.18,1.08)],'Granit',24)
lathe(p,gx,gd,[(.17,1.02),(.31,1.02),(.36,1.08),(.4,1.08),(.4,.97)],'Pierre claire',24,caps=False)
lathe(p,gx,gd,[(.2,.98),(.34,.98)],'cool',24)
lathe(p,gx,gd,[(.3,.4),(.5,.36),(.56,.26),(.78,.22),(.84,.3),(.88,.3)],'Pierre claire',12)
lathe(p,gx,gd,[(.84,.1),(.94,.5),(1.,.56),(1.03,.56)],'Bronze vert',16)
lathe(p,gx,gd,[(1.,.2),(1.1,.2)],'Pierre claire',12)
for k in range(3):
    a = k*2*pi/3+.5
    figure(p,gx+.12*cos(a),gd+.12*sin(a),1.1,.64,'Bronze vert',a+pi/2)
    q = Lieu(p,gx+.62*cos(a),gd+.62*sin(a),.34)
    lathe(q,0,0,[(0.,.13),(.08,.14),(.2,.07),(.24,.02)],'Bronze vert',7)
lathe(p,gx,gd,[(1.72,.05),(1.8,.09),(1.88,.06),(1.96,.02)],'Bronze vert',7)
for k in range(12):
    q = Lieu(p,gx,gd,0.,k*pi/6+.18)
    def jet(t):
        return .548+.304*t,0.,1.018+.16*t-.853*t*t
    for j in range(6):
        q.tube(jet(j/6),jet((j+1)/6),.015,'Écume' if (k+j)%3 else 'Reflet',n=4)
    lathe(q,.85,0,[(.335,.075),(.373,.057),(.409,.012)],'Écume',6)
for s in (-1,1):
    lamp('Trois Grâces • vasque',xyz(.56*s,-.58,.56),6.,.13,'ffde9f',xyz(gx,gd,1.39)).visible_glossy = False
p.draw('Fontaine des Trois Grâces',0,0,0)

p = city_parts()
places = [(s*x,d) for x,d in ((5.,-2.9),(4.9,.9),(3.1,2.35),(2.3,-3.)) for s in (-1,1)]
for x,d in places:
    lanterne(p,x,d,.03,1.22,True)
p.draw('Candélabres',0,0,0)


group('14  •  Façades des quais')


def ogive(q, u, y, z, w, h, m, n=5):
    """A pointed opening."""
    s = z+h-.866*w
    arc = [(w*cos(i*pi/3/n),s+w*sin(i*pi/3/n)) for i in range(n+1)]
    q.face([(u-w/2,y,z),(u+w/2,y,z)]+[(u-w/2+a,y,b) for a,b in arc]+[(u+w/2-a,y,b) for a,b in arc[-2::-1]],m)


def immeuble(p, x, d, turn, w, n, levels, toit, mur, l=2.6, flancs=(), lit=.26, balcon=True):
    """A merchant's house: arcades with their entresol, the noble floor on an iron balcony, lower floors above."""
    q, k = Lieu(p,x,d,0.,turn), .94*w/n
    h = 1.14+sum(levels)
    q.block(0,l/2,.51,w,l,1.02,'Refends')
    q.block(0,l/2,(h+1.)/2,w-.01,l-.01,h-1.,mur)
    q.block(0,l/2,1.045,w+.012,l+.1,.06,'Pierre claire')
    q.block(0,l/2,h-.03,w+.012,l+.22,.09,'Pierre claire')
    for i in range(n):
        u, z = (i+.5-n/2)*k, 1.08
        arch(q,u,-.012,.02,.6*k,.88,.3*k,vitre(.28),6)
        archivolt(q,u,-.036,.9-.3*k,.3*k,.3*k,.034,.036,'Pierre claire',6)
        q.block(u,-.035,.93,.06,.07,.1,'Pierre claire')
        for j,f in enumerate(levels):
            fenetre(q,u,z+(.05 if j == 0 else .09),.19,f-.16,.05,vitre(lit),steps=4)
            z += f
    if balcon:
        q.block(0,-.1,1.1,w-.16,.2,.03,'Pierre claire')
        q.block(0,-.19,1.29,w-.16,.012,.016,'Fonte')
        for i in range(round(w/.075)):
            q.block(-w/2+.1+i*.075,-.19,1.2,.009,.009,.18,'Fonte')
    for s in flancs:
        f, z = Lieu(q,s*w/2,l/2,0.,s*pi/2), 1.08
        for j,t in enumerate(levels):
            for u in (-.62,0.,.62):
                fenetre(f,u,z+.09,.18,t-.2,.05,vitre(lit),steps=4)
            z += t
    if toit.startswith('Ardoise'):
        coupe = [(-.09,h),(.2,h+.62),(l/2,h+.86),(l-.2,h+.62),(l+.09,h)]
        for i in range(0,n,1 if n < 4 else 2):
            lucarne(q,(i+.5-n/2)*k+(0. if n < 4 else .5*k*(n%2 == 0)),.08,h+.06,toit)
    else:
        coupe = [(-.13,h),(l/2,h+.5),(l+.13,h)]
    nappe(q,[(-w/2,0.),(w/2,0.)],coupe,toit)
    for s in (-1,1):
        q.face([(s*(w/2-.004),o,z) for o,z in coupe][::-s],mur)
    souche(Lieu(q,-w/2+.12,l*.4,0.,pi/2),0,0,h+.3,.6,.62)


def au_quai(x):
    return x, alignement(x), atan2(alignement(x+.4)-alignement(x-.4),.8)


p = city_parts()
haute, basse, moyenne = (.76,.62,.46), (.7,.56), (.72,.58,.4)
for x,w,n,levels,toit,mur,flancs in (
        (-12.36,1.22,3,moyenne,'Tuile','Pierre dorée',(1,)), (-15.72,1.06,2,basse,'Tuile rose','Pierre rosée',(1,)),
        (-18.86,1.36,3,haute,'Ardoise claire','Pierre blonde',(1,)), (-20.32,1.48,3,moyenne,'Tuile paille','Pierre dorée',()),
        (-21.86,1.5,3,haute,'Ardoise','Pierre',()), (-23.42,1.52,3,basse,'Tuile','Pierre patinée',()),
        (-25.0,1.52,3,moyenne,'Tuile rose','Pierre blonde',()), (-26.5,1.4,3,haute,'Ardoise','Pierre dorée',()),
        (13.86,1.42,3,haute,'Ardoise','Pierre blonde',(-1,)), (15.27,1.36,3,moyenne,'Tuile paille','Pierre',()),
        (16.6,1.26,3,haute,'Ardoise claire','Pierre dorée',(1,))):
    immeuble(p,*au_quai(x),w,n,levels,toit,mur,flancs=flancs)
p.draw('Façade des quais',0,0,0)

# The wedge of houses between the two streets behind the central pavilion.
p = city_parts()
for s,k in ((-1,0),(1,1)):
    a, b = (s*1.12,6.8), (s*2.34,15.4)
    L, turn = hypot(b[0]-a[0],b[1]-a[1]), atan2(s*(b[1]-a[1]),s*(b[0]-a[0]))
    for i in range(6):
        t = (i+.5)/6
        immeuble(p,a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,turn,L/6-.02,3,(haute,haute,moyenne,moyenne,basse,basse)[i],
                 ('Ardoise','Ardoise claire','Tuile','Tuile rose','Tuile','Tuile paille')[i],blondes[(2*i+k)%6],1.05+.16*i,lit=.5,balcon=False)
for s in (-1,1):
    p.face([(s*u,d,.03) for u,d in ((1.05,4.4),(1.9,3.4),(1.9,5.9),(3.3,15.8),(2.3,15.8))][::s],'Dalles')
p.face([(u,d,.02) for u,d in ((11.45,-3.3),(13.1,-3.3),(13.5,6.4),(14.6,8.9),(10.1,8.9),(11.45,6.4))],'Dalles')
p.face([(u,d,.034) for u,d in ((12.36,-3.9),(13.04,-3.9),(13.12,6.6),(12.44,6.6))],'Asphalte')
p.draw('Rue Saint-Rémi',0,0,0)


def porte_cailhau(p, x, d, turn):
    """The water gate of 1494: a pointed passage between turrets, under steep slate roofs."""
    q, m = Lieu(p,x,d,0.,turn), 'Pierre dorée'
    q.block(0,.66,1.62,1.2,1.3,3.24,m)
    ogive(q,0,-.012,.02,.62,1.2,'Pierre claire')
    ogive(q,0,-.02,.02,.5,1.08,'smoke')
    for z in (1.34,2.5):
        q.block(0,.66,z,1.27,1.37,.06,'Pierre claire')
    for u,z,w,h in ((0.,1.5,.3,.66),(-.36,1.62,.17,.42),(.36,1.62,.17,.42),(0.,2.62,.24,.44)):
        q.block(u,-.02,z+h/2,w+.08,.06,h+.08,'Pierre claire')
        q.face([(u+a*w/2,-.056,z+b*h) for a,b in ((-1,0),(1,0),(1,1),(-1,1))],vitre(.6))
        q.block(u,-.06,z+.6*h,w,.012,.02,'Pierre claire')
        q.block(u,-.06,z+h/2,.02,.012,h,'Pierre claire')
    figure(q,0,-.1,1.42,.46,'Pierre claire',0.,False)
    for i in range(9):
        q.block((i-4)*.15,-.05,3.13,.07,.14,.16,'Pierre claire')
    q.block(0,.66,3.26,1.34,1.44,.1,m)
    frieze(q,0,.66,[(3.3,1.3,1.4),(3.5,1.12,1.2),(4.9,.4,.14),(4.94,.34,.08)],'Ardoise')
    for u in (-.17,.17):
        epi(q,u,.66,4.92,.6)
    q.block(0,.16,3.62,.34,.4,.6,m)
    fenetre(q,0,3.42,.17,.4,.08,'Croisée',-.045,steps=5)
    polygon(q,[(-.2,3.92),(.2,3.92),(0.,4.36)],-.06,.6,'Ardoise')
    for s,r,z in ((-1,.33,3.5),(1,.27,3.3)):
        u, v = s*.64, .1
        lathe(q,u,v,[(0.,r),(z-.3,r),(z-.18,r+.07),(z,r+.07)],m,12)
        lathe(q,u,v,[(z,r+.12),(z+.1,r+.05),(z+4.*r,.03)],'Ardoise',12)
        epi(q,u,v,z+4.*r-.05,.34)
        for a in (-1.9,-1.1):
            for w in (.9,1.9,2.7):
                f = Lieu(q,u+(r+.006)*cos(a),v+(r+.006)*sin(a),0.,a+pi/2)
                f.face([(-.045,0,w),(.045,0,w),(.045,0,w+.24),(-.045,0,w+.24)],'smoke')


def arche(q, u, w, spring, rise, top, v0, v1, m, dessous, n=10):
    """The wall above an arched opening up to a level top, with its soffit."""
    pts = [(u-w/2*cos(i*pi/n),spring+rise*sin(i*pi/n)) for i in range(n+1)]
    for (a,b),(c,e) in zip(pts,pts[1:]):
        q.face([(a,v0,b),(c,v0,e),(c,v0,top),(a,v0,top)],m)
        q.face([(c,v1,e),(a,v1,b),(a,v1,top),(c,v1,top)],m)
        q.face([(a,v1,b),(c,v1,e),(c,v0,e),(a,v0,b)],dessous)


def porte_bourgogne(p, x, d, turn):
    """The triumphal arch at the head of the bridge."""
    q = Lieu(p,x,d,0.,turn)
    for s in (-1,1):
        q.block(s*.62,.3,.72,.5,.6,1.44,'Pierre')
        for u in (.46,.78):
            colonne(q,s*u,-.06,.06,1.5,.075)
        q.block(s*.62,-.06,.05,.56,.3,.1,'Pierre claire')
        q.block(s*1.02,.34,.42,.3,.4,.84,'Refends')
    arche(q,0.,.74,.92,.37,1.44,0.,.6,'Pierre','Pierre dorée')
    archivolt(q,0,-.03,.92,.37,.37,.06,.05,'Pierre claire',10)
    q.block(0,-.05,1.36,.12,.1,.2,'Pierre claire')
    q.block(0,.24,1.52,1.86,.86,.18,'Pierre claire')
    q.block(0,.26,1.63,1.96,.96,.06,'Pierre claire')
    q.block(0,.3,1.8,1.66,.6,.3,'Pierre')
    q.block(0,.3,1.97,1.74,.68,.05,'Pierre claire')


p = city_parts()
porte_cailhau(p,*au_quai(-14.1))
p.draw('Porte Cailhau',0,0,0)
p = city_parts()
x, d, turn = au_quai(-17.2)
porte_bourgogne(p,x+.1,d-.5,turn)
p.draw('Porte de Bourgogne',0,0,0)


group('15  •  Pont de Pierre')
# Three and a half of its seventeen arches. The downstream side faces the viewer.
cap = atan2(12.,4.5)
tete = -15.1, -24.3
tablier = .24


def pont():
    p = city_parts()
    q = Lieu(p,*tete,0.,cap)
    w, pile, large = 2.7, .46, 2.3
    long = 7*(w+pile)
    q.block(-.1,large/2,-.95,.9,large,2.3,'Quai')
    for i in range(7):
        u = -.55-w/2-i*(w+pile)
        arche(q,u,w,-1.02,.92,.1,0.,large,'Brique','Quai mouillé',12)
        archivolt(q,u,-.05,-1.02,w/2,.92,.14,.05,'Pierre claire',12)
        q.block(u,-.07,-.04,.16,.14,.24,'Pierre claire')
        v = u-w/2-pile/2
        q.block(v,large/2,-.96,pile,large,2.12,'Pierre patinée')
        q.block(v,-.03,-.24,pile-.06,.1,.6,'Pierre claire')
        for m,r,o in (('Pierre dorée',.17,.02),('Nacre',.12,.035)):
            polygon(q,[(v+r*cos(j*pi/6),-.2+r*sin(j*pi/6)) for j in range(12)],-.08-o,.06,m)
        lathe(q,v,0.,[(-2.1,.33),(-.86,.33),(-.8,.37),(-.72,.37),(-.52,.06)],'Pierre patinée',10)
        for s in (0.,large):
            lanterne(q,v,s+(.09 if s == 0. else -.09),tablier+.26,1.05,i%2 == 0)
    q.block(-long/2,large/2,.15,long+1.2,large+.16,.12,'Pierre claire')
    q.block(-long/2+1.,large/2,tablier-.02,long+3.2,1.5,.04,'Asphalte')
    for v in (large/2-.32,large/2+.32):
        for r in (-.09,.09):
            q.block(-long/2+1.,v+r,tablier+.006,long+3.2,.022,.014,'Rail')
    for s in (.22,large-.22):
        q.block(-long/2+1.,s,tablier,long+3.2,.44,.08,'Dalles')
    for s in (.04,large-.04):
        q.block(-long/2,s,tablier+.13,long+1.2,.09,.2,'Pierre')
        q.block(-long/2,s,tablier+.24,long+1.2,.13,.04,'Pierre claire')
    p.draw('Pont de Pierre',0,0,0)


pont()
p = city_parts()
a, b = Lieu(None,*tete,0.,cap), au_quai(-17.1)
way = [(*a.point(1.8,1.15)[:2],tablier+.001),(*a.point(4.4,1.3)[:2],.05),(-15.9,-12.,.05),(b[0],b[1]-1.7,.05)]
for (x,d,z),(u,v,w) in zip(way,way[1:]):
    for lo,hi,m in ((-.75,.75,'Asphalte'),(-1.2,-.75,'Dalles'),(.75,1.2,'Dalles')):
        p.face([(x+lo,d,z),(x+hi,d,z),(u+hi,v,w),(u+lo,v,w)],m)
    for o in (-.41,-.23,.23,.41):
        p.face([(x+o-.012,d,z+.012),(x+o+.012,d,z+.012),(u+o+.012,v,w+.012),(u+o-.012,v,w+.012)],'Rail')
p.draw('Place Bir-Hakeim',0,0,0)


def tramway(p, x, d, z, turn, n=5, l=1.02):
    """A tram without a pantograph: in the old town it takes its current from the ground."""
    q = Lieu(p,x,d,z,turn)
    tour = (.185,.08), (.2,.3), (.185,.5), (.12,.56), (-.12,.56), (-.185,.5), (-.2,.3), (-.185,.08)
    for i in range(n):
        a, b = (i-n/2)*l+.03, (i+1-n/2)*l-.03
        rows = [(a,1.,1.),(b,1.,1.)]
        if i == 0:
            rows = [(a-.16,.62,.62),(a+.02,.86,.9),(a+.26,1.,1.),(b,1.,1.)]
        if i == n-1:
            rows = [(a,1.,1.),(b-.26,1.,1.),(b-.02,.86,.9),(b+.16,.62,.62)]
        rings(q,[[(u,v*k,.08+(w-.08)*t) for v,w in tour] for u,k,t in rows],'Nacre')
        for s in (-1,1):
            q.block((a+b)/2,s*.199,.34,l-.2,.012,.19,'Vitrage')
            q.block((a+b)/2,s*.194,.145,l-.1,.012,.07,'8d3a45')
            for u in ((a+b)/2-.17,(a+b)/2+.17):
                q.block(u,s*.206,.31,.016,.008,.38,'Rail')
        q.block((a+b)/2,0,.585,.6*l,.24,.05,'zinc')
        q.block((a+b)/2,0,.05,.5*l,.3,.08,'Rail')
        if i:
            q.block(a-.03,0,.3,.07,.34,.42,'smoke')
    for s in (-1,1):
        u = s*(n*l/2+.05)
        q.face([(u+s*.045,-.13,.24),(u+s*.045,.13,.24),(u-s*.09,.12,.47),(u-s*.09,-.12,.47)][::s],'cool')
        for v in (-.09,.09):
            q.block(u+s*.075,v,.17,.02,.05,.03,'opal')


p = city_parts()
q = Lieu(p,*tete,0.,cap)
tramway(p,*q.point(-3.4,1.47)[:2],tablier+.01,cap,5)
tramway(p,-5.4,alignement(0.)-2.14,.03,0.,6)
x = 15.6
tramway(p,x,alignement(x)-2.7,.03,atan2(alignement(x+1.)-alignement(x-1.),2.),5)
p.draw('Tramways',0,0,0)
p = city_parts()
for o in (2.05,2.23,2.61,2.79):
    nappe(p,[(x,alignement(x)-o) for x in large],[(-.012,.03),(.012,.03)],'Rail')
p.draw('Tramway • rails',0,0,0)


group('16  •  Saint-Pierre et Saint-Éloi')


class Ville(bd.City):
    """Slate goes on the mansards, Roman tiles on the low roofs. The far fields are rows of vines."""
    def _house(self, e, n, u, c, bays, deep, floors, m, style):
        kind = style['roof'] if isinstance(style['roof'],str) else self.rng.choice(style['roof'])
        both = m.roofs
        m.roofs = both[-2:] if kind == 'mansard' else both[:-2]
        super()._house(e,n,u,c,bays,deep,floors,m,dict(style,roof=kind))
        m.roofs = both

    def _field(self, quad, m, look):
        x, d = (sum(q[i] for q in quad)/4 for i in (0,1))
        vigne = self.rng.choice(vignes)
        for i in range(9):
            t = (i+.5)/9
            (a,b),(c,e) = ([q[j]+(r[j]-q[j])*t for j in (0,1)] for q,r in ((quad[0],quad[3]),(quad[1],quad[2])))
            z = self.ground(x,d)
            w = .16*hypot(quad[3][0]-quad[0][0],quad[3][1]-quad[0][1])/9+.05
            self.batch(d,'vignes').add([(p,q+o,z+h) for o,h in ((-w,0.),(0.,.2),(w,0.)) for p,q in ((a,b),(c,e))],
                                       [(0,1,3,2),(2,3,5,4)],vigne)


vignes = [bd._matter(t,(14.,.04,112.,.44),.1,shade=.7) for t in ('6d8a42','839a4c','5c7a3c')]
ville = Ville('Bordeaux',1207,near=14.,far=112.,top=.383,level=-.035,turn=.24,shrink=.36,cell=(9.4,8.2),storey=.6,pitch=.42,
              haze=(.04,.44),paint=62.,start=-1.)
ville.avenue([(1.75,5.6),(3.1,15.),(5.4,28.),(9.,44.)],1.,trees=False)
ville.avenue([(-1.75,5.6),(-3.1,15.),(-4.6,26.)],1.,trees=False)
ville.avenue([(-17.4,-4.),(-15.,10.),(-11.4,24.),(-8.,40.)],1.5)
ville.reserve(0.,11.,5.4,9.6)
ville.reserve(25.6,12.,17.2,28.)
ville.reserve(12.6,3.4,3.2,12.)
ville.reserve(12.2,7.4,6.,4.)


def fenetres(q, w, l, rows, n, k, size, m='Croisée', pointed=False):
    """Openings round a rectangular body, n on the short sides and k on the long ones."""
    for j,(wide,deep,count) in enumerate(((w,l,n),(l,w,k),(w,l,n),(l,w,k))):
        f = Lieu(q,0,0,0.,j*pi/2)
        for z,h in rows:
            for i in range(count):
                u = (i+.5-count/2)*wide/count
                (ogive if pointed else arch)(f,u,-deep/2-.012,z,size,h,*((m,4) if pointed else (.4*size,m,5)))


def saint_michel():
    """The free-standing hexagonal belfry with its crocketed spire."""
    p, m = city_parts(), 'Pierre'
    lathe(p,0,0,[(0.,.72),(1.5,.7),(1.55,.76),(1.62,.66),(3.1,.62),(3.16,.7),(3.24,.58),(4.5,.52),(4.56,.6),(4.64,.44)],m,6)
    for k in range(6):
        a = k*pi/3
        f = Lieu(p,.7*cos(a),.7*sin(a),0.,a+pi/2)
        for z0,z1,o in ((0.,2.4,.1),(2.4,3.9,.02),(3.9,4.9,-.06)):
            f.block(0,o,(z0+z1)/2,.17,.32,z1-z0,'Pierre claire')
        for z,o,h in ((2.4,-.05,.5),(3.9,-.1,.55),(4.9,0.,.8)):
            lathe(f,0,o+.04,[(z,.09),(z+h,.008)],'Pierre claire',4,pi/4)
        g = Lieu(p,.6*cos(a+pi/6),.6*sin(a+pi/6),0.,a+pi/6+pi/2)
        for z,h,o in ((1.75,1.1,.03),(3.35,1.,.1)):
            ogive(g,0,o-.045,z,.3,h,'Croisée')
    lathe(p,0,0,[(4.62,.44),(9.1,.03),(9.5,.02)],'Pierre claire',6)
    for k in range(6):
        for j in range(12):
            t = (j+.5)/12
            r = .44-.41*t
            p.block(r*cos(k*pi/3),r*sin(k*pi/3),4.7+4.3*t,.055,.055,.09,m)
    return p


def pey_berland():
    """The cathedral's own free-standing tower, with the gilded Virgin of Aquitaine on top."""
    p, m = city_parts(), 'Pierre'
    frieze(p,0,0,[(0.,1.02,1.02),(2.05,.96,.96),(2.1,1.06,1.06),(2.16,.9,.9)],m)
    frieze(p,0,0,[(2.16,.84,.84),(3.3,.8,.8),(3.35,.9,.9),(3.41,.7,.7)],m)
    fenetres(p,.99,.99,((.5,.5),(1.25,.65)),1,1,.24,pointed=True)
    fenetres(p,.83,.83,((2.35,.8),),2,2,.18,pointed=True)
    for s in (-1,1):
        for t in (-1,1):
            p.block(s*.48,t*.48,1.15,.22,.22,2.3,'Pierre claire')
            lathe(p,s*.48,t*.48,[(2.3,.14),(2.95,.01)],'Pierre claire',4,pi/4)
            p.block(s*.4,t*.4,2.8,.14,.14,1.3,'Pierre claire')
            lathe(p,s*.4,t*.4,[(3.4,.11),(4.,.01)],'Pierre claire',4,pi/4)
    lathe(p,0,0,[(3.4,.36),(3.85,.33),(3.9,.38),(3.95,.29),(5.1,.13),(5.16,.17),(5.22,.12)],'Pierre claire',8,pi/8)
    figure(p,0,0,5.22,.62,'Or',.2)
    return p


def saint_andre():
    """The choir with its flying buttresses, and the twin spires over the north transept."""
    p, m, c = city_parts(), 'Pierre', 'Pierre claire'
    # The nave runs along v, the choir stands at v < 0.
    p.block(0,3.4,1.15,1.3,8.2,2.3,m)
    nappe(p,[(0.,-.7),(0.,7.5)],[(-.72,2.28),(0.,3.05),(.72,2.28)],'Ardoise')
    p.face([(-.65,7.5,2.3),(.65,7.5,2.3),(0,7.5,3.03)][::-1],m)
    p.block(0,3.6,.6,2.5,7.4,1.2,m)
    nappe(p,[(0.,0.),(0.,7.3)],[(-1.32,1.18),(-.62,1.6),(.62,1.6),(1.32,1.18)],'Ardoise claire')
    demi = [(.65*cos(a),-.7+.65*sin(a)) for a in (-pi+i*pi/6 for i in range(7))]
    rings(p,[[(u,v,z) for u,v in demi] for z in (0.,2.3)],m)
    for (a,b),(e,f) in zip(demi,demi[1:]):
        p.face([(1.08*a,1.08*(b+.7)-.7,2.28),(1.08*e,1.08*(f+.7)-.7,2.28),(0,-.7,3.05)],'Ardoise')
    tour = [(1.3*cos(a),-.7+1.3*sin(a)) for a in (-pi+i*pi/8 for i in range(9))]
    rings(p,[[(u,v,z) for u,v in tour] for z in (0.,1.2)],m)
    for (a,b),(e,f) in zip(tour,tour[1:]):
        p.face([(1.04*a,b,1.19),(1.04*e,f,1.19),(.5*e,-.7+.5*(f+.7),1.62),(.5*a,-.7+.5*(b+.7),1.62)],'Ardoise claire')
    for i in range(7):
        a = -pi+i*pi/6
        s = Lieu(p,0,-.7,0.,a+pi/2)
        s.block(0,-1.42,.95,.12,.3,1.9,c)
        lathe(s,0,-1.42,[(1.9,.1),(2.4,.01)],c,4,pi/4)
        s.tube((0,-1.34,1.7),(0,-.62,2.2),.045,c,n=4)
        if i < 6:
            s = Lieu(p,0,-.7,0.,a+pi/12+pi/2)
            ogive(s,0,-.65,1.35,.2,.8,'Croisée')
            ogive(s,0,-1.29,.3,.26,.72,'Croisée')
    for t in range(6):
        for s in (-1,1):
            v = .3+1.25*t
            p.block(s*1.38,v,.95,.24,.13,1.9,c)
            lathe(p,s*1.38,v,[(1.9,.1),(2.35,.01)],c,4,pi/4)
            p.tube((s*1.32,v,1.72),(s*.65,v,2.2),.045,c,n=4)
            f = Lieu(p,s*.65,v+.62,0.,s*pi/2)
            ogive(f,0,-.012,1.65,.26,.55,'Croisée')
    # The transept. Its north front, on the right, carries the two spires.
    p.block(.35,2.6,1.3,4.1,1.24,2.6,m)
    nappe(p,[(-1.7,2.6),(2.4,2.6)],[(-.7,2.58),(0.,3.3),(.7,2.58)],'Ardoise')
    p.face([(-1.7,2.,2.6),(-1.7,3.2,2.6),(-1.7,2.6,3.28)][::-1],m)
    f = Lieu(p,2.4,2.6,0.,pi/2)
    lathe_ = [(.34*cos(i*pi/6),1.85+.34*sin(i*pi/6)) for i in range(12)]
    f.face([(u,-.02,z) for u,z in lathe_],'Croisée')
    for s in (-1,1):
        t = Lieu(p,2.1,2.6+s*.86,0.)
        frieze(t,0,0,[(0.,.62,.62),(3.2,.58,.58),(3.25,.66,.66),(3.32,.54,.54)],m)
        fenetres(t,.6,.6,((1.7,.6),(2.45,.62)),2,2,.13,pointed=True)
        for a in (-1,1):
            for b in (-1,1):
                t.block(a*.29,b*.29,1.75,.12,.12,3.5,c)
                lathe(t,a*.29,b*.29,[(3.5,.085),(4.1,.008)],c,4,pi/4)
        lathe(t,0,0,[(3.3,.25),(3.5,.25),(6.3,.012)],c,8,pi/8)
        for j in range(8):
            r = .25-.23*(j+.5)/8
            for k in range(4):
                t.block(r*cos(k*pi/2+pi/8),r*sin(k*pi/2+pi/8),3.6+2.6*(j+.5)/8,.04,.04,.07,m)
    return p


def grosse_cloche():
    """The old belfry of the town hall: two round towers, the bell in the arch between them."""
    p, m = city_parts(), 'Pierre dorée'
    p.block(0,0,1.3,1.,.62,2.6,m)
    ogive(p,0,-.325,0.,.42,.86,'smoke')
    lathe_ = [(.2*cos(i*pi/8),1.32+.2*sin(i*pi/8)) for i in range(16)]
    p.face([(u,-.325,z) for u,z in lathe_],'Nacre')
    arch(p,0,-.325,1.74,.5,.66,.25,'smoke',8)
    lathe(p,0,-.4,[(1.84,.17),(1.9,.17),(2.1,.1),(2.2,.04)],'bronze',10)
    frieze(p,0,0,[(2.6,1.1,.72),(2.7,1.1,.72),(3.1,.5,.4),(3.2,.34,.34)],'Ardoise')
    lathe(p,0,0,[(3.2,.13),(3.5,.13),(3.55,.18),(3.9,.02)],'Plomb',8)
    for s in (-1,1):
        u = s*.68
        lathe(p,u,0,[(0.,.36),(2.5,.36),(2.58,.42),(2.7,.42)],m,14)
        lathe(p,u,0,[(2.7,.46),(2.8,.41),(4.,.02),(4.3,.01)],'Ardoise',14)
        for z in (.7,1.4,2.1):
            for a in (-2.,-1.1):
                f = Lieu(p,u+.366*cos(a),.366*sin(a),0.,a+pi/2)
                f.face([(-.04,0,z),(.04,0,z),(.04,0,z+.26),(-.04,0,z+.26)],'smoke')
    return p


def grand_theatre():
    """Victor Louis's theatre from the back: a ring of pilasters under one large roof."""
    p, w, l = city_parts(), 4.4, 7.4
    p.block(0,l/2,.95,w,l,1.9,'Pierre blonde')
    for z,h,o in ((.72,.07,.1),(1.62,.08,.1),(1.9,.12,.24),(2.05,.1,.12)):
        p.block(0,l/2,z,w+o,l+o,h,'Pierre claire')
    for x,d,turn,wide,n in ((0,0,0.,w,9),(w/2,l/2,pi/2,l,15),(-w/2,l/2,-pi/2,l,15)):
        f = Lieu(p,x,d,0.,turn)
        for i in range(n):
            u = (i+.5-n/2)*(wide-.3)/n
            arch(f,u,-.012,.04,.22,.6,.1,'Croisée' if i%2 else 'cool',5)
            f.face([(u+a*.09,-.012,z) for a,z in ((-1,.86),(1,.86),(1,1.24),(-1,1.24))],'Croisée' if i%3 else 'cool')
            f.block(u+.5*(wide-.3)/n,-.03,1.17,.08,.07,.86,'Pierre claire')
    frieze(p,0,l/2,[(2.05,w-.2,l-.2),(3.05,w-3.,l-3.)],'Ardoise claire')
    frieze(p,0,l/2,[(3.05,w-2.94,l-2.94),(3.12,w-2.94,l-2.94)],'Plomb')
    for i in range(12):
        s = -1 if i%2 else 1
        figure(p,s*(w/2-.05),.3+l*(i//2)/6,2.1,.34,'Pierre claire',0.,False)
    return p


def girondins():
    """The column of the Girondins under a winged Liberty."""
    p, m = city_parts(), 'Pierre claire'
    lathe(p,0,0,[(0.,1.5),(.14,1.5),(.15,1.2),(.3,1.2)],'Pierre',16)
    p.block(0,0,.66,1.1,1.1,.9,m)
    p.block(0,0,1.14,1.24,1.24,.1,m)
    for s in (-1,1):
        lathe(p,s*1.1,0,[(.28,.3),(.6,.26),(.9,.12),(1.02,.03)],'Bronze vert',8)
    lathe(p,0,0,[(1.18,.4),(1.34,.4),(1.4,.28),(3.,.27),(4.62,.23),(4.68,.3),(4.78,.38),(4.86,.38)],m,14)
    lathe(p,0,0,[(4.86,.2),(5.02,.2),(5.08,.12)],m,10)
    figure(p,0,0,5.08,.72,'Bronze vert',.2)
    for s in (-1,1):
        p.face([(s*.07,.05,5.6),(s*.42,.09,5.72),(s*.36,.1,5.95),(s*.1,.06,5.78)][::s],'Bronze vert')
    return p


def eglise(p, h, w, l, wall='Pierre blonde', roof='Tuile', dome=False):
    """A plain parish church with a west tower, its choir towards the viewer."""
    p.block(0,l/2,.3*h,w,l,.6*h,wall)
    nappe(p,[(0.,0.),(0.,l)],[(-w/2-.08,.59*h),(0.,.59*h+.36*w),(w/2+.08,.59*h)],roof)
    p.face([(-w/2,-.004,.59*h),(w/2,-.004,.59*h),(0,-.004,.59*h+.34*w)],wall)
    fenetres(Lieu(p,0,l/2),w,l,((.2*h,.26*h),),2,5,.16,pointed=not dome)
    t = Lieu(p,0,l-.4*w)
    frieze(t,0,0,[(0.,.5*w,.5*w),(.92*h,.48*w,.48*w),(.94*h,.56*w,.56*w),(.97*h,.46*w,.46*w)],wall)
    fenetres(t,.49*w,.49*w,((.72*h,.16*h),),1,1,.16,pointed=not dome)
    lathe(t,0,0,[(.97*h,.26*w),(1.08*h,.27*w),(1.2*h,.17*w),(1.28*h,.05*w),(1.4*h,.012)] if dome else
          [(.97*h,.27*w),(1.55*h,.012)],'Ardoise',8,pi/8)
    return p


loin = ville.spot
x, d = loin(-6.6,.43)
ville.reserve(x,d-1.4,4.4,3.6)
for parts,u,top,turn,k,name in (
        (saint_michel(),-17.6,.434,.2,.98,'Flèche Saint-Michel'),
        (pey_berland(),-8.7,.42,.35,1.04,'Tour Pey-Berland'),
        (saint_andre(),-6.4,.418,-.47,1.06,'Cathédrale Saint-André'),
        (grosse_cloche(),-12.4,.432,.12,.92,'Grosse Cloche'),
        (girondins(),17.4,.425,.1,1.,'Colonne des Girondins')):
    ville.put(parts,*loin(u,top),turn,name=name,flood=.55,scale=k)
ville.put(grand_theatre(),12.35,9.2,.06,name='Grand Théâtre',flood=.6,scale=.86)
ville.put(eglise(city_parts(),3.,1.7,4.6),*loin(-20.4,.44),.45,name='Basilique Saint-Michel',flood=.3)
ville.put(eglise(city_parts(),2.7,1.3,3.4),*loin(-3.,.442),-.3,name='Saint-Pierre',flood=.3)
ville.put(eglise(city_parts(),2.7,1.5,3.6,'Pierre claire','Ardoise claire',True),*loin(5.6,.424),-.25,name='Notre-Dame',flood=.35)
ville.put(eglise(city_parts(),2.8,1.5,3.8,'Pierre','Tuile'),*loin(13.6,.408),-.3,name='Saint-Seurin',flood=.3)
ville.put(eglise(city_parts(),2.6,1.4,3.2,'Pierre dorée','Tuile rose'),*loin(-15.2,.412),.3,name='Sainte-Eulalie',flood=.3)
for u,top,h,w,l,tone in ((-2.7,.397,2.2,2.,.7,'d9d3c6'),(-1.4,.394,2.8,1.1,1.1,'cfc7b8'),(1.2,.396,2.,2.4,.7,'e2dccf'),(2.9,.393,2.5,1.2,1.,'d6cbb6')):
    ville.put(bd.skyscraper(h,w,l,style='slab',tone=tone,pitch=.3,storey=.26),*loin(u,top),.3,name='Mériadeck')
for u,h in ((6.7,3.4),(7.6,2.7)):
    ville.put(bd.skyscraper(h,1.,.9,style='glass',pitch=.26,storey=.26),*loin(u,.388),.25,name='Cité administrative')


def quartier(x, d):
    r = ville.rng.random()
    if d < 46:
        return 'old' if r < .52 else 'quarter'
    if d < 78:
        return 'quarter' if r < .56 else 'villas' if r < .86 else 'park'
    if d < 90:
        return 'villas' if r < .5 else 'field' if r < .86 else 'copse'
    return 'field' if r < .84 else 'copse'


ville.fill(quartier,walls=('f0dcb2','e6cb98','f5e6c6','dcc197','e9d2a6','d3bd98'),
           roofs=('cf9668','c08460','d9a87c','b97d5c','67728a','75819a'),roof=('mansard','hip','gable','hip'),old=('hip','gable','gable'),
           floors=(3,3,4,4),rise=.22,lamps=4,lit=.34,apron=.5,
           where=lambda x,d: d > (7.6 if abs(x) < 11.6 else alignement(x)+3.4) and not (x > 17.2 and d < 26.))

group('17  •  Landes de Gascogne')
bd.hills('Landes • lointain',[(-40,1.5),(-22,1.62),(-9,1.46),(3,1.66),(15,1.5),(40,1.6)],d=172.,foot=.386,haze=.52,
         woods=('38524a','56694f'),seed=9)
bd.hills('Landes',[(-40,.9),(-24,1.),(-15,.84),(-8,1.04),(-1,.9),(6,1.1),(13,.92),(21,1.06),(40,.9)],d=150.,foot=.386,haze=.34,
         woods=('28463a','42603f'),seed=4)


group('18  •  Jardins des quais')
grid_mesh('Plain',34,40,lambda i,j: (lambda x,d: xyz(x,d,ville.ground(x,d)+.05))(
    17.35+.5*i,alignement(17.35+.5*i)+.6+j*(27.-alignement(17.35+.5*i)-.6)/40),'Sable')
p = city_parts()
for x in (20.,24.):
    d = alignement(x)-.0
    lathe(p,x,d,[(0.,.42),(.1,.42),(.12,.34),(.62,.34),(.68,.4),(.74,.24),(.84,.19),(2.9,.155),(2.96,.21),(3.06,.24),(3.12,.24)],'Pierre claire',14)
    for z in (1.25,1.75,2.25):
        for t in (-1,1):
            p.add([(x+t*a,d+b,z+c) for a,b,c in ((.1,-.1,0.),(.1,.1,0.),(.46,0.,.05),(.1,-.1,.13),(.1,.1,.13),(.5,0.,.16))],
                  [(0,2,1),(3,4,5),(0,3,5,2),(1,2,5,4)],'Bronze vert')
    figure(p,x,d,3.12,.56,'Pierre claire',.3)
p.draw('Colonnes rostrales',0,0,0)
crowns = Batch([foliage('Feuille '+h,h) for h in
                ('2f4a2c','43632f','5d8138','789a42','9ab552','4d6b45','7d9f57','a5b868','c6cb80','8a7fb8','b58fc4','e8d9ef','e39ab0','e9c65a','f3efe2')])
twigs, wood = city_parts(), Random(1855)
tilleul, saule, peuplier = (0,1,2,3), (5,6,7,8), (0,2,3,4)
vivaces = (2,9,10,11), (3,12,14,12), (6,13,14,13), (1,10,12,9)


def brin(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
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


def arbre(x, d, z, h, spread=1., shade=tilleul, sprigs=18, n=9, leaf=1.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        brin(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def rangee(name='Crown clusters'):
    """Store the trees drawn so far."""
    global twigs
    twigs.draw(name+' • branches',0,0,0)
    twigs = city_parts()
    if (ob := crowns.flush(name)):
        ob['breeze'] = .34


def carre(p, x, t0, t1, w, m, z=.09):
    """A bed in the gardens between tram and quay. t runs from the quay to the tracks."""
    lo, hi = (lambda x: quai(x)+2.5), (lambda x: alignement(x)-3.45)
    xs = [x+w*(i/4-.5) for i in range(5)]
    ring = [(u,lo(u)+(hi(u)-lo(u))*t0) for u in xs]+[(u,lo(u)+(hi(u)-lo(u))*t1) for u in xs[::-1]]
    rings(p,[[(u,v,h) for u,v in ring] for h in (.0,z)],m)
    return lambda a, b: (x+w*(a-.5),lo(x+w*(a-.5))+(hi(x+w*(a-.5))-lo(x+w*(a-.5)))*(t0+(t1-t0)*b))


p, r = city_parts(), Random(77)
arbres, bancs = [], []
beds = [(x,2.6) for x in (10.95,14.,17.05,20.1,23.2,26.3)]+[(-10.95,2.6),(-13.6,1.9),(-19.,2.6),(-22.,2.6),(-25.,2.6)]
for k,(x,w) in enumerate(beds):
    for j,(t0,t1) in enumerate(((0.,.13),(.2,.36),(.43,.56),(.63,.79),(.86,1.))):
        if j%2:
            at = carre(p,x,t0,t1,w,'Herbe',.07)
            arbres += [(*at(a,.5),r.uniform(1.5,1.9)) for a in ((.22,.78) if w > 2. else (.5,))]
        else:
            at = carre(p,x,t0,t1,w,'Terre',.06)
            shade = vivaces[(k+j)%4]
            for i in range(round(9*w)):
                a, b = (i+.5)/round(9*w), r.uniform(.16,.84)
                brin(xyz(*at(a,b),.12),.17,.12,shade if i%4 else (1,2,3),4)
            if x > 0 or j:
                bancs.append((*at(.5,-.28),0.))
        for a in (.02,.98):
            u, v = at(a,.5)
            p.block(u,v,.09,.05,.05*(1+abs(t1-t0)*60),.12,'Buis')
p.draw('Bank',0,0,0)
rangee('Quayside planting • massifs')

p = city_parts()
for x,d,a in bancs+[(x,quai(x)+1.5,0.) for x in (-7.2,-4.2,-1.2,1.8,4.8,7.8)]:
    q = Lieu(p,x,d,.03,a)
    q.block(0,0,.11,.62,.16,.03,'Vernis')
    for u in (-.24,.24):
        q.block(u,0,.05,.05,.13,.1,'Granit')
for x in [-27.+1.5*i for i in range(37)]:
    if abs(x+15.2) > 1.6:
        lathe(p,x,quai(x)+.18,[(.05,.05),(.1,.035),(.17,.035),(.19,.06),(.23,.055),(.25,.02)],'Fonte',7)
for i in range(9):
    # Hire bicycles at the head of the mirror.
    q = Lieu(p,-10.6+.17*i,-6.75,.03,1.35)
    for u in (-.13,.13):
        ring = [(u+r*cos(a*pi/5),.09+r*sin(a*pi/5)) for r in (.085,.07) for a in range(10)]
        for a in range(10):
            q.face([(ring[j][0],0,ring[j][1]) for j in (a,a+10,(a+1)%10+10,(a+1)%10)][::-1],'Rail')
    for a,b in (((-.13,.09),(-.05,.24)),((.13,.09),(.09,.27)),((-.05,.21),(.1,.23)),((-.05,.21),(0.,.09)),((0.,.09),(.1,.22))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.011,'8d3a45',n=4)
    q.block(-.06,0,.255,.08,.04,.02,'Fonte')
    q.block(.09,0,.28,.02,.13,.015,'Fonte')
p.draw('Promenade • mobilier',0,0,0)


def kiosque(p, x, d, a, toile):
    q = Lieu(p,x,d,.03,a)
    q.block(0,.1,.31,.86,.56,.62,'Vernis')
    q.block(0,-.185,.38,.7,.02,.28,'Croisée')
    q.block(0,-.24,.22,.78,.14,.03,'Pierre claire')
    for i in range(6):
        u = (i-3)*.16
        q.face([(u,-.5,.5),(u+.16,-.5,.5),(u+.16,-.16,.66),(u,-.16,.66)],toile if i%2 else 'Toile')
    q.block(0,.1,.65,.96,.66,.05,'Fonte')


def parasol(p, x, d, toile, z=.03, h=.62):
    p.vertical(x,d,z,z+h,.012,'Vernis',n=5)
    lathe(p,x,d,[(z+h-.12,.36),(z+h+.05,.02)],toile,8,caps=False)
    lathe(p,x,d,[(z,.09),(z+.2,.02),(z+.215,.13),(z+.23,.13)],'Vernis',7)
    for a in (.4,2.5,4.6):
        p.block(x+.26*cos(a),d+.26*sin(a),z+.08,.09,.09,.16,'Fonte')


p = city_parts()
for x,o,m in ((9.6,1.55,'a8433c'),(-9.7,1.55,'3f6f8c')):
    kiosque(p,x,quai(x)+o,0.,m)
    for i in range(3):
        parasol(p,x+(.9+.78*i)*(1 if x > 0 else -1),quai(x)+o+.1,'Toile')
for i in range(5):
    parasol(p,12.0+.72*(i%3),-3.62-.02*i+(.55 if i > 2 else 0.)+.35,'a8433c' if i%2 else 'Toile')
p.draw('Terrasses',0,0,0)


group('19  •  Garonne • bateaux')


def carene(q, stations, m):
    """A hull lofted through (u, half-breadth, keel, sheer, rake), closed by its deck. The rake carries the sheer past the keel."""
    rings(q,[[(u+e*t,v,z) for v,z,t in ((.5*b,k,0.),(.94*b,.5*(k+s),.5),(b,s,1.),(-b,s,1.),(-.94*b,.5*(k+s),.5),(-.5*b,k,0.))]
             for u,b,k,s,e in ((*c,0.)[:5] for c in stations)],m)


def trois_mats(x, d, turn):
    """A three-masted barque dressed overall, on a call at the Port de la Lune."""
    p = city_parts()
    q = Lieu(p,x,d,fleuve,turn)
    st = ((-3.02,.3,.2,.78,-.42),(-2.95,.42,-.05,.72,-.22),(-2.5,.55,-.2,.64,-.06),(-1.6,.64,-.2,.57),(-.3,.67,-.2,.53),(1.,.65,-.2,.55),
          (2.,.54,-.2,.6,.04),(2.6,.38,-.18,.66,.14),(2.95,.22,-.1,.71,.28),(3.1,.1,0.,.75,.42),(3.15,.025,.12,.78,.5))
    carene(q,st,'Coque')
    st = [(u+e,b,k,z) for u,b,k,z,e in ((*c,0.)[:5] for c in st)]
    for (u,b,_,z),(v,c,_,w) in zip(st,st[1:]):
        q.face([(u,-b,z+.008),(v,-c,w+.008),(v,c,w+.008),(u,b,z+.008)],'Vernis')
        for s in (-1,1):
            for lo,hi,o,m in ((0.,.2,0.,'Nacre'),(.0,.025,.006,'Or'),(.2,.225,.014,'Vernis')):
                q.face([(u,s*(b+o),z+lo),(v,s*(c+o),w+lo),(v,s*(c+o),w+hi),(u,s*(b+o),z+hi)][::-s],m)
            q.face([(u,s*(b-.02),z),(v,s*(c-.02),w),(v,s*(c-.02),w+.2),(u,s*(b-.02),z+.2)][::s],'Toile')
            if b > .45 and c > .45:
                for t in (.25,.75):
                    q.block(u+(v-u)*t,s*(b+(c-b)*t+.004),z+(w-z)*t+.1,.09,.014,.07,'smoke')
    for u,w,l,h,m in ((-2.35,.62,.9,.3,'Toile'),(-.95,.4,.6,.26,'Vernis'),(1.05,.5,.8,.28,'Toile')):
        q.block(u,0,.56+h/2,l,w,h,m)
        q.block(u,0,.57+h,l+.08,w+.08,.035,'Vernis')
    for u in (-.4,.4):
        carene(Lieu(q,u,.5 if u > 0 else -.5,.82),((-.3,.05,0.,.12),(0.,.08,0.,.1),(.3,.03,0.,.12)),'Toile')
    tops, b = [], .95
    for u,h,vergues in ((2.05,5.5,(1.14,1.02,.86,.68,.5)),(.05,5.8,(1.2,1.06,.9,.72,.52)),(-1.95,4.7,())):
        q.tube((u,0,.5),(u-.05,0,.56*h),.052,'Mât',.038,7)
        q.tube((u-.05,0,.5*h),(u-.12,0,h),.03,'Mât',.01,6)
        q.block(u-.05,0,.54*h,.16,.34,.03,'Vernis')
        tops.append((u-.12,0.,h))
        for k,half in enumerate(vergues):
            z = h*(.33+.145*k)
            c = u-.04-.012*k
            for s in (-1,1):
                e = c+s*half*sin(b), s*half*cos(b), z
                q.tube((c,0,z),e,.024,'Mât',.011,5)
                q.tube((c,0,z+.035),(c+.94*(e[0]-c),.94*e[1],z+.03),.05,'Toile',.02,6)
        for s in (-1,1):
            for k in range(4):
                q.tube((u-.16-.16*k,s*.62,.72),(u-.05,s*.02,.54*h),.0065,'Fonte',n=3)
            for k in range(2):
                q.tube((u-.5-.2*k,s*.6,.72),(u-.1,0,(.8+.12*k)*h),.0055,'Fonte',n=3)
    q.tube((-1.98,0,1.3),(-3.5,0,1.42),.026,'Mât',.016,5)
    q.tube((-2.,0,2.5),(-3.1,0,3.1),.022,'Mât',.012,5)
    q.tube((-1.98,0,1.38),(-3.4,0,1.5),.06,'Toile',.03,6)
    q.tube((3.3,0,.86),(4.95,0,1.42),.045,'Mât',.014,6)
    nez = (4.92,0.,1.4)
    for a,b in ((nez,tops[0]),(nez,(2.,0,3.)),((4.1,0,1.13),(2.,0,2.9)),(tops[0],tops[1]),(tops[1],tops[2]),((2.1,0,.9),(0.,0,3.1)),
                ((0.,0,.9),(-2.,0,2.5)),(tops[2],(-3.45,0,.95))):
        q.tube(a,b,.0065,'Fonte',n=3)
    tones = 'c8352f','f4f1ea','2b4a9b','f0c23f','c8352f','2f7d5a','f4f1ea','2b4a9b'
    i = 0
    for a,b in ((nez,tops[0]),(tops[0],tops[1]),(tops[1],tops[2]),(tops[2],(-3.45,0,.95))):
        n = round(sqrt(sum((v-u)**2 for u,v in zip(a,b)))/.27)
        for j in range(1,n):
            u, v = a[0]+(b[0]-a[0])*j/n, a[2]+(b[2]-a[2])*j/n
            q.face([(u-.07,0,v-.19),(u+.07,0,v-.19),(u+.07,0,v-.03),(u-.07,0,v-.03)],tones[i%8])
            i += 1
    for u,z in ((-3.3,1.1),(.05,2.3),(3.1,1.1)):
        lathe(q,u,0,[(z,.03),(z+.08,.05),(z+.12,.01)],'Globe',6)
        lueurs.append(((*q.point(u,-.2,z+.1),),26.))
    q.vertical(-3.38,0,.9,1.75,.012,'Mât',n=5)
    p.draw('Trois-mâts',0,0,0)
    x, d, z = q.point(-3.38,0.,1.74)
    tricolour('Pavillon français',x,d,z,.62,['2b4a9b','f4f1ea','c8352f'],0.,vertical=True)


trois_mats(13.,quai(13.)-1.04,pi-.13)


def batcub(p, x, d, turn):
    """The catamaran of the river bus."""
    q = Lieu(p,x,d,fleuve,turn)
    for s in (-1,1):
        carene(Lieu(q,0,s*.32),((-1.1,.1,-.06,.2),(.45,.12,-.06,.22),(1.02,.06,0.,.27),(1.2,.012,.12,.3)),'Bleu')
    q.block(-.06,0,.27,2.1,.82,.07,'Nacre')
    for h,w,l,m in ((.42,.7,1.4,'Vitrage'),(.335,.72,1.42,'Nacre'),(.535,.74,1.5,'Nacre')):
        q.block(-.22,0,h,l,w,.22 if m == 'Vitrage' else .05,m)
    for i in range(7):
        for s in (-1,1):
            q.block(-.85+.21*i,s*.352,.43,.03,.012,.2,'Nacre')
    q.block(.3,0,.68,.42,.46,.24,'cool')
    q.block(.28,0,.81,.52,.54,.035,'Bleu')
    q.vertical(-.2,0,.55,1.1,.012,'Nacre',n=5)
    q.vertical(-.2,0,1.1,1.161,.034,'Globe',n=5)
    for s in (-1,1):
        q.block(.749,.28*s,.426,.02,.067,.04,'Globe')
        q.block(-.23,.375*s,.291,1.53,.023,.044,'Bleu')
        for a,b in ((.0,.74),(.75,1.68),(1.76,2.6),(2.81,3.21),(3.59,3.83)):
            def sillage(t,w):
                return 1.03-t,s*(.33+.165*t+w),.037+.008*sin(t*7)
            q.face([sillage(a,0),sillage(a,.056),sillage(b,.031),sillage(b,0)][::s],'Écume')


def vedette(p, x, d, turn):
    """A cruise boat with an open upper deck."""
    q = Lieu(p,x,d,fleuve,turn)
    carene(q,((-1.7,.36,-.06,.3),(-1.,.42,-.1,.28),(.7,.42,-.1,.3),(1.35,.26,-.05,.36),(1.75,.03,.12,.42)),'Nacre')
    for s in (-1,1):
        q.block(-.35,s*.415,.2,2.4,.02,.05,'Bleu')
    q.block(-.35,0,.44,2.3,.7,.28,'Vitrage')
    for i in range(10):
        for s in (-1,1):
            q.block(-1.45+.244*i,s*.352,.44,.035,.014,.28,'Nacre')
    q.block(-.35,0,.6,2.46,.8,.05,'Nacre')
    for i in range(6):
        for s in (-1,1):
            q.vertical(-1.4+.36*i,s*.36,.62,.98,.01,'Nacre',n=4)
    q.block(-.55,0,1.,1.7,.8,.03,'Toile')
    q.block(.72,0,.76,.42,.5,.28,'cool')
    q.block(.7,0,.92,.52,.58,.04,'Nacre')


def voilier(p, x, d, turn, voile, k=1.):
    q = Lieu(p,x,d,fleuve,turn,k)
    carene(q,((-.75,.17,-.05,.17),(-.2,.24,-.08,.15),(.35,.2,-.06,.17),(.72,.07,0.,.22),(.86,.01,.1,.24)),'Vernis')
    q.vertical(.12,0,.12,2.3,.02,'Mât',.01,6)
    q.vertical(.12,0,2.3,2.371,.033,'Globe',n=5)
    q.face([(.12,0,2.274),(-.278,.052,2.198),(.12,0,2.118)],'Coquelicot')
    q.tube((-.664,0.,.21),(.271,0.,.21),.039,'Toile',n=5)
    lamp('Voilier • foc',xyz(*q.point(-.23,-.35,.46)),1.6,.11,'ffcb89',xyz(*q.point(-.04,0,1.12)))
    q.tube((.1,0,.42),(-.86,0,.46),.014,'Mât',n=5)
    for pts,o in (([(.09,.46),(-.82,.5),(.07,2.24)],.02),([(.84,.3),(.2,.42),(.15,1.96)],-.03)):
        polygon(q,pts,o,.012,voile)
    lathe(q,-.45,0,[(.15,.09),(.3,.08),(.36,.03),(.43,.05),(.47,.02)],'c9503f',6)


p = city_parts()
batcub(p,-3.6,-31.6,.12)
vedette(p,-10.6,quai(-10.6)-1.12,.06)
voilier(p,4.3,-34.6,.3,'Toile',1.24)
voilier(p,20.4,-33.2,2.7,'b8553f',1.1)
voilier(p,-13.4,-37.4,.5,'Toile')
# The landing stage of the river bus.
q = Lieu(p,-10.4,quai(-10.4)-.42,fleuve,.05)
q.block(0,0,.08,4.4,.5,.22,'Granit')
q.block(0,0,.2,4.5,.56,.04,'Vernis')
for u in (-1.9,1.9):
    q.vertical(u,.2,-.5,1.7,.06,'Quai mouillé',n=8)
q.block(1.2,.02,.5,.7,.36,.04,'Nacre')
for u in (.9,1.5):
    q.block(u,.02,.35,.03,.3,.3,'Nacre')
a, b = q.point(-1.2,.1,.24), (-12.8,quai(-12.8)+.3,.08)
for o in (-.14,.14):
    p.tube((a[0],a[1]+o,a[2]+.2),(b[0],b[1]+o,b[2]+.2),.014,'Nacre',n=4)
p.add([(a[0],a[1]-.14,a[2]),(b[0],b[1]-.14,b[2]),(b[0],b[1]+.14,b[2]),(a[0],a[1]+.14,a[2])],[(0,1,2,3)],'Vernis')
p.draw('Bateaux',0,0,0)


group('20  •  Rive droite, parc aux Angéliques')
p = city_parts()
bande(p,large,lambda x: -82.,lambda x: rive(x)-1.6,.0,'Herbe',4)
nappe(p,[(x,rive(x)) for x in large],[(.9,-2.),(0.,-1.34),(-.8,-.8),(-1.62,0.)],'Vase')
p.draw('Bank',0,0,0)
p = city_parts()
allee = lambda x: rive(x)-3.6-.3*sin(.23*x)
bande(p,large,lambda x: allee(x)-.55,lambda x: allee(x)+.55,.02,'Sable')
bande(p,large,lambda x: allee(x)-6.7,lambda x: allee(x)-5.3,.02,'Asphalte')
p.draw('Gravel',0,0,0)

p = city_parts()
for x in (-19.4,-15.2,-11.,-5.4,-1.2,6.,10.4,14.8,19.2):
    q = Lieu(p,x,allee(x)+.78,.02,atan2(allee(x+.5)-allee(x-.5),1.)+pi)
    q.block(0,0,.13,.8,.2,.035,'Vernis')
    q.block(0,.11,.25,.8,.03,.12,'Vernis')
    for u in (-.3,.3):
        q.block(u,0,.06,.05,.16,.12,'Fonte')
# A wooden terrace with bulbs strung between its posts.
q = Lieu(p,2.6,-52.,0.,.08)
q.block(0,0,.06,5.2,2.2,.12,'Vernis')
q.block(1.75,.5,.5,1.2,.8,.8,'8a5a3a')
q.block(1.75,.08,.62,1.,.03,.36,'Croisée')
q.block(1.75,.36,.95,1.5,1.3,.06,'3f6f5c')
for i in range(5):
    parasol(q,-2.1+.72*i,-.45+.3*(i%2),('Toile','c98a3f','Toile','a8433c','Toile')[i],.12,.72)
mats = [(u,v) for u in (-2.5,-.8,.9,2.5) for v in (-1.,1.)]
for u,v in mats:
    q.vertical(u,v,.1,1.35,.022,'Vernis',n=5)
for (a,b),(c,e) in [(mats[i],mats[i+2]) for i in range(6)]+[(mats[i],mats[i+1]) for i in range(0,8,2)]:
    n = 6
    pts = [(a+(c-a)*i/n,b+(e-b)*i/n,1.32-.9*(i/n)*(1-i/n)) for i in range(n+1)]
    for m,k in zip(pts,pts[1:]):
        q.tube(m,k,.006,'Fonte',n=3)
    for u,v,w in pts[1:-1]:
        lathe(q,u,v,[(w-.075,.012),(w-.045,.034),(w-.01,.012)],'Globe',5)
lueurs += [((*q.point(u,-.2,1.1),),34.) for u in (-1.6,.2,1.7)]
p.draw('Guinguette',0,0,0)


group('21  •  Arbres')
for x,d,h in arbres:
    arbre(x,d,.06,h,.95,sprigs=16)
for x,d,h in ((12.,-2.1,1.15),(12.,-.3,1.15),(12.,1.5,1.2),(12.,3.3,1.2),(12.,5.1,1.25),(13.7,1.3,1.3),(13.75,3.3,1.3),(13.8,5.3,1.4),(-13.1,-2.2,1.05)):
    arbre(x,d,0.,h,.9,sprigs=14)
rangee()
for j in range(13):
    d = -2.4+1.95*j
    for x in (17.95,19.15,24.2,25.4,26.6):
        x += .3*(j%2)-.02*d
        if x < 25.6+.1*d+2.:
            arbre(x,d+alignement(x)+3.86,ville.ground(x,d)+.05,wood.uniform(1.55,1.95),1.05,(tilleul,(0,1,2,2))[j%2],11,8)
rangee()
for x,h,m in ((-24.2,2.6,saule),(-21.4,2.3,saule),(-17.2,1.9,tilleul),(-13.,1.7,tilleul),(-8.6,1.5,saule),(9.4,1.6,tilleul),(13.2,1.9,saule),
              (17.,2.2,tilleul),(20.6,2.5,saule),(23.6,2.7,tilleul)):
    arbre(x,rive(x)-2.3,0.,h,1.1,m,24,12,.85)
rangee()
for x,o,h in ((-22.,6.,3.1),(-18.2,5.2,2.8),(-14.6,5.7,2.5),(-10.4,5.1,2.2),(8.6,5.2,2.2),(12.,5.8,2.5),(15.6,5.1,2.8),(19.4,5.9,3.),(23.,5.2,3.2)):
    arbre(x,rive(x)-o,0.,h,1.05,wood.choice((tilleul,peuplier)),30,15,.75)
rangee()
for x,o,h in ((-19.6,11.6,3.4),(-15.4,12.4,3.6),(-11.,11.4,3.),(-6.6,12.2,2.5),(-2.2,13.,2.2),(7.4,12.6,2.4),(11.8,11.8,3.),(16.4,12.6,3.6),(20.6,11.6,3.6)):
    arbre(x,rive(x)-o,0.,h,1.1,wood.choice((tilleul,peuplier)),36,17,.7)
rangee()
for x,o,h in ((-19.,19.4,4.1),(-12.4,18.6,3.7),(-4.6,20.,3.6),(6.8,19.6,3.7),(13.4,18.8,3.9),(19.6,19.6,4.2)):
    arbre(x,rive(x)-o,0.,h,1.1,wood.choice((tilleul,peuplier)),40,18,.66)
rangee()
for i in range(86):
    x = -24.+.57*i+wood.uniform(-.2,.2)
    if x < 26. and not 0. < x < 5.4 and sin(.9*x) > -.45:
        o = wood.uniform(1.4,2.)
        brin(xyz(x,allee(x)-o,.14),.22,.17,vivaces[int(x+30)//5%4] if i%3 else (1,2,3),5)
        if i%2:
            brin(xyz(x+.2,allee(x)-o-.4,.12),.2,.14,vivaces[int(x+33)//5%4],5)
for x in (-18.,-12.6,-4.4,8.2,14.6,20.4):
    for k in range(4):
        brin(xyz(x+.34*k,allee(x)-7.2-.1*(k%2),.2),.3,.26,(0,1,2,3),7)
rangee('Quayside planting • Angéliques')
# Reeds and young willows along the mud.
for i in range(150):
    x = -27.+.36*i+wood.uniform(-.2,.2)
    if wood.random() < .72:
        o = wood.uniform(.9,1.7)
        p = xyz(x,rive(x)-o,-.7+.55*min(1.,(o-.8)/.8))
        for _ in range(9):
            a, h = wood.uniform(0,2*pi), wood.uniform(.26,.5)
            v = xyz(cos(a),sin(a),0)
            m, w = p+v*.11*h+up*.62*h, xyz(-sin(a),cos(a),0)*.022
            crowns.face([p-w,p+w,m+w,m-w],wood.choice((6,7,3)))
            crowns.face([m-w,m+w,m+v*.24*h+up*.36*h],wood.choice((7,8,3)))
rangee('Quayside planting • roseaux')


group('22  •  Bordelais')
r = Random(1973)
tenues = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
groupe = lambda: r.choice((1,1,2,2,2,3))
pas = [(r.uniform(-7.8,7.8),r.uniform(-19.,-8.2),.054,groupe()) for _ in range(17)]
pas += [(r.uniform(-7.,7.),r.uniform(-9.4,-8.1),.054,groupe()) for _ in range(5)]
pas += [(r.uniform(-9.,9.),r.uniform(-21.9,-20.3),.03,groupe()) for _ in range(16)]
pas += [(s*r.uniform(1.6,4.9),r.uniform(-3.,2.2),.02,groupe()) for s in (-1,1) for _ in range(9)]
pas += [(r.uniform(-11.,11.),r.uniform(-4.4,-4.1),.03,groupe()) for _ in range(9)]
pas += [(r.uniform(-8.,8.),-7.2,.03,groupe()) for _ in range(6)]
pas += [(s*x,quai(s*x)+r.uniform(.8,2.2),.03,groupe()) for s in (-1,1) for x in [r.uniform(9.6,24.) for _ in range(12)] if abs(s*x+15.1) > 1.4]
pas += [(s*x,alignement(s*x)-r.uniform(.05,.4),.03,groupe()) for s in (-1,1) for x in [r.uniform(12.,25.) for _ in range(9)]]
pas += [(r.uniform(20.8,23.4),d,ville.ground(21.,d)+.06,groupe()) for d in (r.uniform(-3.,20.) for _ in range(14))]
pas += [(x,allee(x)+r.uniform(-.35,.35),.02,groupe()) for x in (r.uniform(-22.,22.) for _ in range(22))]
pas += [(x,allee(x)-r.uniform(2.,4.4),.0,groupe()) for x in (r.uniform(-18.,18.) for _ in range(9))]
pas += [(2.6+u,-52.+v,.12,2) for u,v in ((-2.,-.1),(-1.2,.3),(-.5,-.2),(.3,.4),(1.2,-.4))]
q = Lieu(None,*tete,0.,cap)
pas += [(*q.point(u,v)[:2],tablier+.04,groupe()) for u,v in ((-1.6,.24),(-4.4,.22),(-7.2,.24),(-2.6,2.08),(-5.8,2.08),(-9.6,.22))]
strollers('Bordelais',14,pas,tenues,.33)
for i,(x,o,m,sens) in enumerate(((-9.8,1.42,'c8d0d6',0),(-3.6,.8,'2f4a63',1),(1.4,1.42,'b5443a',0),(6.6,.8,'e8e6e0',1),(9.4,1.42,'4c5a50',0),
                                 (14.6,.8,'c7a24a',1),(19.2,1.42,'dfe3e6',0),(-13.6,.8,'8a949c',1),(-19.4,1.42,'3b5d7a',0),(22.6,.8,'a33d35',1))):
    saloon(f'Auto {i+1}',x,alignement(x)-o,.013,.78,atan2(alignement(x+.5)-alignement(x-.5),1.)+pi*sens,m)
for i,(u,v,sens) in enumerate(((-6.2,.76,0),(-10.,.76,0))):
    x, d, _ = q.point(u,v)
    saloon(f'Pont • auto {i+1}',x,d,tablier+.002,.78,cap+pi*sens,('e8e6e0','7a2f35')[i])


group('23  •  Lumières')
p = city_parts()
poteaux = [(x,quai(x)+.62,.03,1.3,48.) for x in [-26.+4.*i for i in range(14)] if abs(x+15.) > 1.8]
poteaux += [(x,alignement(x)-3.3,.03,1.3,38. if abs(x) > 9. else 0.) for x in (-24.,-20.4,-12.2,-9.2,9.2,13.,17.,21.,25.)]
poteaux += [(x,alignement(x)-.36,.03,1.15,30.) for x in (-22.,-18.,-13.,13.1,17.2)]
poteaux += [(x,d,ville.ground(x,d)+.05,1.3,36.) for x,d in ((20.7,-.6),(23.3,3.6),(20.4,8.4),(23.,13.),(20.1,17.4))]
poteaux += [(x,allee(x)-.82,.0,1.3,52.) for x in (-21.,-16.,-11.4,-6.6,7.2,12.4,17.,22.)]
poteaux += [(13.24,.2,.02,1.1,34.),(13.26,4.4,.02,1.1,34.),(11.6,7.6,.02,1.1,34.)]
for x,d,z,h,watts in poteaux:
    lanterne(p,x,d,z,h)
    if watts:
        lueurs.append(((x,d-.02,z+.86*h),watts))
p.draw('Lanternes',0,0,0)
lueurs += [((x,d,1.06),30.) for x,d in places]
q = Lieu(None,*tete,0.,cap)
lueurs += [((*q.point(-.55-2.7-.23-3.16*i,.09,1.15),),40.) for i in range(4)]
lueurs += [((s*(1.62+.14*k),6.4+3.*k,1.2),30.) for s in (-1,1) for k in range(2)]
for (x,d,z),watts in lueurs:
    lamp('Quais • lanterne',xyz(x,d,z),watts,.09,'ffc684')


def projecteur(x, d, watts, *cible):
    """A floodlight in the paving. Panes and water must not mirror it."""
    lamp('Place • projecteur',xyz(x,d,.12),watts,.34,'ffd7a0',xyz(*cible)).visible_glossy = False


for s in (-1,1):
    for x,d,cible,watts in ((10.2,-5.1,(10.,-3.8,2.4),46.),(7.2,-5.3,(7.2,-4.,2.5),52.),(4.7,-1.2,(6.,-1.,2.3),40.),(3.9,1.5,(5.,2.4,2.3),40.),(2.7,1.8,(2.8,3.4,2.3),40.)):
        projecteur(s*x,d,watts,s*cible[0],*cible[1:])
projecteur(0.,2.3,50.,0.,4.2,3.)
for x,o,z,watts in ((-14.1,1.5,3.,46.),(-17.1,1.9,1.4,24.),(-20.4,1.4,1.8,30.),(15.2,1.4,1.8,36.)):
    projecteur(x,alignement(x)-o,watts,x,alignement(x),z)

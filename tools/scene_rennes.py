"""Rennes. The market halls on Place des Lices on a Saturday, seen from high above the Canal d'Ille-et-Rance.

The view looks east, at 95 degrees, so the evening sun stands on the right. One unit stands for 5.2 metres. The square climbs from
the canal to the east-north-east: Martenot's two halls stand one behind the other on a diagonal and turn their western gables
to the viewer. The Horizons towers stand 460 m west of the halls, behind the viewer, and are left out. Arranged for the picture:
the canal is wider and runs closer to the square, trees replace the houses on the lower north side, Portes Mordelaises, the
cathedral and the towers of the far city stand closer together, and the Éperon tower has moved in from the right.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 14.5, 200., 2.5
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,430.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import TreeSpan, color, foliage

plots = Plots()
sort = Random(3500)
K = 1/5.2                    # the landmarks are written in real metres

for name,tone,shade in (
        ('Enduit crème','f1e3c6','d5bf98'), ('Enduit blanc','f5efe2','d9cfbd'), ('Enduit sable','e6cfa6','c4a878'),
        ('Enduit rose','e3b9a2','c08f79'), ('Enduit gris','d5d0c6','b0a99d'),
        ('Enduit bleu','b9cbd3','8fa5b0'), ('Tuffeau','efe5cf','cdbd9d'), ('Schiste','85635f','5d4344'),
        ('Pavé','a89d90','80766c'), ('Dalles','bfb2a2','978b7d'), ('Asphalte','6e6c6f','565458'),
        ('Pelouse','86994f','5d7539'), ('Sable','dccdaf','bca684')):
    surface(name,tone,.78,texture=(shade,(2.6,2.8,3.1),.012))
for name,tone,shade in (('Granit','b3a99c','8a8177'), ('Granit clair','c9c0b2','a0968a'), ('Granit sombre','8f877e','69625b'),
                        ('Rempart','a69a8b','766c61')):
    city_bond(surface(name,tone,.78,texture=(shade,(2.6,2.8,3.1),.013)),True)
for name,tone,shade in (('Brique','b0523f','82382c'), ('Brique claire','ead4ac','c8aa7c'), ('Brique pâle','a8705c','7f4f40')):
    surface(name,tone,.76,texture=(shade,(3.4,3.6,4.2),.008))
for name,tone,shade in (('Ardoise','5b6675','3e4754'), ('Ardoise bleue','66748a','465268'), ('Ardoise sombre','4c5563','343b47'),
                        ('Ardoise claire','78828e','565f6b'), ('Ardoise violette','62606f','45434f')):
    city_bond(surface(name,tone,.6,texture=(shade,(1.4,1.6,2.3),.014)),course=.07)
for name,tone,shade in (('Torchis crème','f3e4c6','d8c096'), ('Torchis blanc','f7f0e3','dccfb9'), ('Torchis jaune','f1cf86','d2a558'),
                        ('Torchis rosé','ecc9b0','cb9d80'), ('Bois rouge','8f3128','642019'), ('Bois ocre','c58631','925d1f'),
                        ('Bois bleu','3e6d92','294c6a'), ('Bois vert','4e7a60','345642'), ('Bois brun','65442f','43291b'),
                        ('Bois gris','74828a','525e66'), ('Bois','7f5539','533324')):
    surface(name,tone,.66,texture=(shade,(3.1,3.3,2.2),.008))
surface('Zinc','9aa8b4',.42,.4,('7b8894',(1.2,1.3,1.1),.006))
surface('Cuivre','7fae9c',.5,.2,('547a6b',(3.1,3.3,1.4),.01))
surface('Fonte','4d7274',.45,.3)
surface('Fer','30383a',.45,.35)
surface('Or','edbd5a',.3,.65)
surface('Toile','fbf3e0',.75)
surface('Verre de lanterne','ffd795',.3,glow=2.)
for name,tone,glow in (('Verrière','596b72',.62), ('Lanterneau','6d808a',.34), ('Baie','4b4c55',.42)):
    shader = surface(name,tone,.2,.25,glow=glow).node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value = color('ffb464')
ardoises = 'Ardoise','Ardoise bleue','Ardoise sombre','Ardoise','Ardoise claire','Ardoise violette'
enduits = 'Enduit crème','Enduit blanc','Enduit sable','Enduit gris','Tuffeau','Enduit crème','Enduit rose','Granit clair','Enduit blanc','Schiste','Enduit bleu'
# Painted frames with their infill.
colombes = (('Bois rouge','Torchis crème'), ('Bois ocre','Torchis blanc'), ('Bois bleu','Torchis blanc'), ('Bois rouge','Torchis jaune'),
            ('Bois brun','Torchis jaune'), ('Bois vert','Torchis crème'), ('Bois gris','Torchis blanc'), ('Bois brun','Torchis rosé'))


class Cadre(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up. lean tips it over, as old houses do."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1., lean=(0.,0.)):
        super().__init__()
        self.into, self.at, self.lean = into, (x,d,z), lean
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        u, v = u+self.lean[0]*w, v+self.lean[1]*w
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Cadre) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        a, b = self.lean
        self.into.add([(x+self.c*(u+a*w)-self.s*(v+b*w),d+self.s*(u+a*w)+self.c*(v+b*w),z+self.k*w) for u,v,w in vs],fs,m)


def doux(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


# --- The ground --------------------------------------------------------------------------
quai, milieu, pente = -1.2, (-.8,.3), radians(30.)       # level of the quays, middle of the halls, bearing of the square
rive = 3.                                                # half the width of the canal


def canal(x, o=0.):
    """The middle of the canal, or a line o metres beyond it."""
    return -36.2+.3*x+.5*sin(.13*x+.6)+1.045*o


def place(t, n):
    """A point on the square: t up its axis to the east-north-east, n to the right of it."""
    return milieu[0]-sin(pente)*t+cos(pente)*n, milieu[1]+cos(pente)*t+sin(pente)*n


def sol(x, d):
    """Height of the ground. The square climbs from the canal towards the old town."""
    if d < canal(x):
        return quai
    haut = .03*min(12.,cos(pente)*(d-milieu[1])-sin(pente)*(x-milieu[0]))
    return quai+(haut-quai)*doux((d-canal(x,rive+.2))/13.)


def bande(p, points, large, m, lift=.014, pas=1.1):
    """A street or path with mitred bends that follows the ground."""
    fin = [points[0]]
    for (a,b),(c,e) in zip(points,points[1:]):
        n = max(1,round(hypot(c-a,e-b)/pas))
        fin += [(a+(c-a)*i/n,b+(e-b)*i/n) for i in range(1,n+1)]
    angles = [atan2(v-d,u-x) for (x,d),(u,v) in zip(fin,fin[1:])]
    bords = []
    for i,(x,d) in enumerate(fin):
        s, t = angles[max(0,i-1)], angles[min(i,len(angles)-1)]
        k = .5*large/cos(.5*(s-t))
        bords.append([(x-j*k*sin(.5*(s+t)),d+j*k*cos(.5*(s+t))) for j in ((-1,0,1) if large > 1. else (-1,1))])
    for a,b in zip(bords,bords[1:]):
        for j in range(len(a)-1):
            p.face([(*q,sol(*q)+lift) for q in (a[j],b[j],b[j+1],a[j+1])],m)


def courbe(points, n=6):
    """A smooth line through a list of points."""
    q, out = [points[0],*points,points[-1]], []
    for a,b,c,e in zip(q,q[1:],q[2:],q[3:]):
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in range(2)))
    return out+[points[-1]]


def le_long(points):
    """Position and bearing as a function of the distance along a line."""
    bornes = [0.]
    for (a,b),(c,e) in zip(points,points[1:]):
        bornes.append(bornes[-1]+hypot(c-a,e-b))

    def en(s):
        for m,n,(a,b),(c,e) in zip(bornes,bornes[1:],points,points[1:]):
            if s <= n:
                k = (s-m)/(n-m)
                return a+(c-a)*k, b+(e-b)*k, atan2(e-b,c-a)
        return (*points[-1],atan2(points[-1][1]-points[-2][1],points[-1][0]-points[-2][0]))
    en.longueur = bornes[-1]
    return en


group('09  •  Sol')
xs = [-37.2+.8*i for i in range(94)]
grid_mesh('Road bed',93,44,lambda i,j: (lambda x,b: xyz(x,b+(15.7-b)*j/44,sol(x,b+(15.7-b)*j/44)))(xs[i],canal(xs[i],rive)),'Pavé')
grid_mesh('Continuous park',93,26,lambda i,j: xyz(xs[i],canal(xs[i],-rive)-(26-j)*1.05,quai),'Pelouse')
amont, aval, porte = quai-.3, quai-.55, 1.6+2.6          # water above and below the lock, its lower gate
cap = radians(18.5)                                      # bearing of the quays
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .02
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .11
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2f5450'), color('6f9184')


def rivage(s, o):
    """A point on the canal, s along it and o beyond its middle."""
    t = .29+.06*cos(.13*s+.6)
    return s-o*sin(t), canal(s)+o*cos(t)


def onde(s0, z):
    def vague(i, j):
        s, o = s0+.3*i, -3.05+6.1*j/20
        t = sin(.9*s+.6*o)
        return xyz(*rivage(s,o),z+.009*cos(2.1*s-.8*o+t)+.005*sin(4.3*s+1.9*o+.5*t))
    return vague


grid_mesh('Canal',135,20,onde(porte-40.5,amont),'Fjord')
grid_mesh('Canal • Vilaine',110,20,onde(porte,aval),'Fjord')

p = city_parts()
bords = [-37.+.8*i for i in range(94)]
for a,b in zip(bords,bords[1:]):
    for o,e in ((rive,.3),(-rive-.3,.3)):
        if o < 0 and -3.4 < a < 5.8:
            continue
        q = [rivage(a,o),rivage(b,o),rivage(b,o+e),rivage(a,o+e)]
        p.face([(*v,quai+.06) for v in q],'Granit clair')
        p.face([(*q[0],quai-.02),(*q[1],quai-.02),(*q[1],quai+.06),(*q[0],quai+.06)],'Granit clair')
    p.face([(*rivage(s,rive+.02),z) for s,z in ((a,quai-1.),(b,quai-1.),(b,quai),(a,quai))],'Rempart')
p.draw('Quais',0,0,0)

p = city_parts()
rue_quai = [(x,canal(x,rive+1.95)) for x in (-37.,-30.,-24.,-18.,-12.,-6.,0.,6.,12.,18.,24.,30.,36.)]
bande(p,rue_quai,1.5,'Asphalte',.02)
bande(p,[(x,canal(x,rive+.72)) for x,_ in rue_quai],.8,'Dalles',.03)
bande(p,[(x,canal(x,rive+2.98)) for x,_ in rue_quai],.46,'Dalles',.03)
route = le_long(rue_quai)
for i in range(int(route.longueur/1.3)):
    x, d, t = route(1.3*i+.3)
    q = Cadre(p,x,d,sol(x,d)+.03,t)
    q.face([(-.25,-.02,0),(.25,-.02,0),(.25,.02,0),(-.25,.02,0)],'Enduit blanc')
# Granite bands divide the square, as wide as the roofs of the halls.
for n in (-7.3,-3.75,3.75,7.2):
    bande(p,[place(t,n) for t in (-22.,-10.,0.,12.)],.16,'Dalles',.016)
for t in (-20.,-17.5,-15.,-12.5,-9.4,.6,10.3):
    bande(p,[place(t,-7.3),place(t,7.2)],.14,'Dalles',.012)
ruelles = ([place(t,-9.2) for t in (-21.,-14.,-7.,0.,1.2)], [(-7.3,-32.6),(-8.25,-25.),(-9.5,-18.6)], [(-17.5,-36.),(-18.2,-27.8),(-18.9,-21.)],
           [(-.2,-23.2),(-8.3,-24.9),(-18.2,-27.8),(-29.,-30.8)], [(-3.6,-16.7),(-9.7,-18.1),(-15.8,-20.1),(-29.,-23.4)],
           [(-10.6,-9.6),(-12.6,-3.),(-14.7,3.8),(-17.6,10.6)], [(12.2,2.6),(17.,2.2),(29.,.9)], [(15.4,-13.4),(15.8,-7.2)])
for k,points in enumerate(ruelles):
    bande(p,points,1.05 if k == 0 else .8,'Asphalte',.018+.002*k)
jardin = Cadre(p,6.3,-26.6,sol(6.3,-26.6)+.03,cap)
for u,v,w,l in ((-1.7,.0,2.6,2.4),(1.7,.0,2.6,2.4)):
    jardin.block(u,v,-.04,w+.12,l+.12,.12,'Granit clair')
    jardin.block(u,v,-.03,w,l,.14,'Pelouse')
# The promenade on the near bank.
allees = {'Halage': ([(x,canal(x,-rive-.95)) for x in (-37.,-30.,-24.,-18.,-12.,-6.,-1.3)],1.),
          'Halage aval': ([(x,canal(x,-rive-.95)) for x in (6.5,12.,18.,24.,30.,36.)],1.),
          'Mail': ([(x,canal(x,-rive-7.4)) for x in (-37.,-30.,-24.,-18.,-12.,-6.,0.,6.,12.,18.,24.,30.,36.)],2.1),
          'Diagonale': (courbe([(-12.4,-59.5),(-8.8,-54.6),(-5.4,-50.2),(-2.4,-45.8),(-1.2,-42.4),(-.9,-39.7)]),1.35),
          'Diagonale est': (courbe([(13.4,-59.5),(10.4,-53.),(7.4,-47.6),(5.6,-43.2),(4.7,-40.4),(4.3,-38.)]),1.35),
          'Rampe': ([(12.,-36.7),(12.8,-39.2),(14.4,-42.4)],1.7)}
for k,(points,large) in enumerate(allees.values()):
    bande(p,points,large,'Sable',.014+.004*k)
p.draw('Rues et allées',0,0,0)


group('10  •  Halles')


def plat(f, u, y, z, w, h, m):
    """A flat panel on a wall that faces -v, centred on u with its foot at z."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def losanges(f, y, dedans, u0, u1, z0, z1, m='Brique claire', pas=(1.25,1.5), r=(.34,.46)):
    """Rows of cream bricks laid in lozenges wherever dedans(u,z) allows."""
    for j in range(int((z1-z0)/pas[1]*2)+1):
        z, i = z0+j*pas[1]/2, 0
        u = u0+(j%2)*pas[0]/2
        while u <= u1:
            if dedans(u,z):
                f.face([(u-r[0],y,z),(u,y,z-r[1]),(u+r[0],y,z),(u,y,z+r[1])],m)
            u += pas[0]


def halle(p, t, z, socle):
    """One of Martenot's two pavilions, 32 x 41 m, in real metres. Its west gable looks down the square."""
    q = Cadre(p,*place(t,0.),z,pente,K)
    q.block(0,0,(.5-socle)/2,33.,42.,.5+socle,'Granit')
    q.block(0,0,.5,33.4,42.4,.24,'Granit clair')
    pas = 41./9
    for k in (3,1):                       # the flanks: brick aprons and glass between cast-iron columns
        f = Cadre(q,0,0,0,k*pi/2)
        f.block(0,-15.6,1.6,40.6,.7,2.,'Brique')
        f.block(0,-15.7,2.66,41.,.8,.18,'Brique claire')
        f.face([(-20.4,-15.5,2.6),(20.4,-15.5,2.6),(20.4,-15.5,6.),(-20.4,-15.5,6.)],'Verrière')
        f.block(0,-15.9,6.,41.4,.9,.5,'Fonte')
        rows = ((-16.9,6.1),(-14.4,7.11),(-11.4,8.33),(-8.3,9.58))
        for (a,y),(b,h),m in zip(rows,rows[1:],('Zinc','Lanterneau','Zinc')):
            f.face([(-21.2,a,y),(21.2,a,y),(21.2,b,h),(-21.2,b,h)],m)
        f.face([(-21.2,-16.9,5.85),(21.2,-16.9,5.85),(21.2,-16.9,6.1),(-21.2,-16.9,6.1)],'Zinc')
        f.face([(-20.4,-8.2,9.4),(20.4,-8.2,9.4),(20.4,-8.2,11.6),(-20.4,-8.2,11.6)],'Verrière')
        f.block(0,-8.35,11.4,41.2,.5,.4,'Fonte')
        f.face([(-21.3,-9.4,11.45),(21.3,-9.4,11.45),(21.3,0.,15.75),(-21.3,0.,15.75)],'Zinc')
        f.face([(-21.3,-9.4,11.2),(21.3,-9.4,11.2),(21.3,-9.4,11.45),(-21.3,-9.4,11.45)],'Zinc')
        for i in range(19):               # standing seams
            u = -21.+42.*i/18
            for a,y,b,h in ((-16.9,6.1,-8.3,9.58),(-9.4,11.45,-1.7,14.97)):
                f.face([(u-.09,a,y+.02),(u,a,y+.22),(u,b,h+.22),(u-.09,b,h+.02)],'Zinc')
                f.face([(u,a,y+.22),(u+.09,a,y+.02),(u+.09,b,h+.02),(u,b,h+.22)],'Zinc')
        for i in range(10 if k == 3 else 0):
            u = pas*(i-4.5)
            f.vertical(u,-15.95,2.7,5.7,.17,'Fonte',n=6)
            f.block(u,-15.95,5.6,.6,.5,.3,'Fonte')
            f.block(u,-15.98,1.6,.8,.5,2.2,'Brique claire')
            f.block(u,-8.4,10.5,.3,.3,1.9,'Fonte')
            if i < 9:
                c = u+pas/2
                archivolt(f,c,-15.85,4.5,1.95,.95,.22,.16,'Fonte',8)
                f.block(c,-15.72,4.5,3.9,.12,.14,'Fonte')
                for e in (-.65,.65):
                    f.block(c+e,-15.72,3.8,.12,.12,2.2,'Fonte')
                losanges(f,-15.98,lambda *_: True,c-1.3,c+1.3,1.62,1.63,r=(.5,.62))
                for e in range(-1,2):
                    f.block(c+e*1.1,-8.3,10.5,.12,.16,1.9,'Fonte')
        for i in range(48):               # the scalloped fringe under the eaves
            u = -20.7+41.4*i/47
            f.face([(u-.4,-16.88,5.87),(u,-16.88,5.4),(u+.4,-16.88,5.87)],'Bois ocre')
    # The lantern along the ridge, with its iron cresting.
    q.block(0,0,15.4,3.2,33.,3.,'Verrière')
    for s in (-1,1):
        for i in range(16):
            q.block(s*1.62,-16.4+32.8*i/15,15.4,.16,.24,3.,'Fonte')
        q.face([(s*2.2,-s*17.2,16.8),(s*2.2,s*17.2,16.8),(0,s*17.2,18.),(0,-s*17.2,18.)],'Zinc')
        q.face([(s*2.2,-s*17.2,16.6),(s*2.2,s*17.2,16.6),(s*2.2,s*17.2,16.8),(s*2.2,-s*17.2,16.8)],'Fonte')
    q.face([(-2.2,-17.2,16.7),(2.2,-17.2,16.7),(0,-17.2,17.95)],'Bois ocre')
    for i in range(29):
        v = -17.+34.*i/28
        q.face([(0,v+.5,17.95),(0,v-.5,17.95),(0,v,18.75)],'Fonte')
        q.face([(0,v-.5,17.95),(0,v+.5,17.95),(0,v,18.75)],'Fonte')
    # The west gable. A great round arch, filled with glass, breaks the brick wall.
    R, e = 5.4, 6.6

    def bord(a):
        """Where a ray from the centre of the arch meets the outline of the gable."""
        c, s = cos(a), sin(a)
        r = 1e9 if abs(c) < 1e-6 else 8.5/abs(c)
        return min(r,(15.5-e)/(s+.4588*abs(c)))
    n = 24
    for i in range(n):
        a, b = pi*i/n, pi*(i+1)/n
        q.face([(R*cos(a),-20.5,e+R*sin(a)),(bord(a)*cos(a),-20.5,e+bord(a)*sin(a)),(bord(b)*cos(b),-20.5,e+bord(b)*sin(b)),(R*cos(b),-20.5,e+R*sin(b))],'Brique')
        q.face([(R*cos(a),-20.5,e+R*sin(a)),(R*cos(b),-20.5,e+R*sin(b)),(R*cos(b),-19.6,e+R*sin(b)),(R*cos(a),-19.6,e+R*sin(a))],'Brique claire')
    for s in (-1,1):
        plan = [(s*R,-20.5,.6),(s*8.5,-20.5,.6),(s*8.5,-20.5,e),(s*R,-20.5,e)]
        q.face(plan if s > 0 else plan[::-1],'Brique')
        plan = [(s*R,-20.5,.6),(s*R,-20.5,e),(s*R,-19.6,e),(s*R,-19.6,.6)]
        q.face(plan if s > 0 else plan[::-1],'Brique claire')
    q.face([(-R,-19.7,.6),(R,-19.7,.6)]+[(R*cos(pi*i/n),-19.7,e+R*sin(pi*i/n)) for i in range(n+1)],'Verrière')
    archivolt(q,0,-20.72,e,R,R,.95,.3,'Brique claire',18)
    archivolt(q,0,-19.95,e,2.5,2.5,.18,.2,'Fonte',12)
    for i in range(1,8):
        a = pi*i/8
        q.tube((.3*cos(a),-19.85,e+.3*sin(a)),(R*cos(a),-19.85,e+R*sin(a)),.09,'Fonte',n=4)
    q.block(0,-19.85,e,2*R,.3,.36,'Fonte')
    q.block(0,-19.85,4.,2*R,.24,.26,'Fonte')
    for i in range(7):
        q.block(-R+R*i/3,-19.85,3.6,.2,.24,6.,'Fonte')
    for i,m in enumerate(('Bois vert','amber','Bois vert')):
        plat(q,(i-1)*3.6,-19.98,.62,2.9,3.2,m)
    q.block(0,-20.86,e+R+.5,1.1,.5,1.9,'Granit clair')
    for s in (-1,1):
        q.block(s*(R+.5),-20.72,e,1.3,.5,.5,'Granit clair')
        for i in range(12):                # quoins
            q.block(s*(8.1-.12*(i%2)),-20.55,1.1+.92*i,1.1-.3*(i%2),.3,.5,'Granit clair')
        q.face([(s*9.5*u,-21.2,11.35+4.36*(1-u)+o) for u,o in (((0,0),(1,0),(1,.55),(0,.55)) if s > 0 else ((1,0),(0,0),(0,.55),(1,.55)))],'Brique claire')
        q.face([(s*9.5*u,y,11.9+4.36*(1-u)) for u,y in (((0,-21.2),(1,-21.2),(1,-20.),(0,-20.)) if s > 0 else ((1,-21.2),(0,-21.2),(0,-20.),(1,-20.)))],'Zinc')
        # The end of an aisle, with a door of its own.
        toit = lambda u: 6.2+(16.-u)*.41
        plan = [(s*u,-20.3,h) for u,h in ((8.5,.6),(16.,.6),(16.,toit(16.)),(8.5,toit(8.5)))]
        q.face(plan if s > 0 else plan[::-1],'Brique')
        arch(q,s*12.2,-20.36,.6,3.5,5.,1.75,'Verrière',10)
        archivolt(q,s*12.2,-20.52,3.85,1.75,1.75,.55,.24,'Brique claire',10)
        for h in (2.2,3.85):
            q.block(s*12.2,-20.42,h,3.5,.14,.18,'Fonte')
        for u in (-.6,.6):
            q.block(s*12.2+u,-20.42,2.4,.14,.14,3.6,'Fonte')
        plan = [(s*u,-20.95,toit(u)+o) for u,o in ((8.6,-.1),(16.9,-.1),(16.9,.42),(8.6,.42))]
        q.face(plan if s > 0 else plan[::-1],'Brique claire')
        plan = [(s*u,y,toit(u)+.42) for u,y in ((8.6,-20.95),(16.9,-20.95),(16.9,-19.8),(8.6,-19.8))]
        q.face(plan if s > 0 else plan[::-1],'Zinc')
        for i in range(6):
            q.block(s*(15.6-.12*(i%2)),-20.36,1.1+.92*i,1.-.3*(i%2),.3,.5,'Granit clair')
        losanges(q,-20.34,lambda u,h: hypot(u-s*12.2,max(0.,h-3.85)) > 2.95 and 9.1 < abs(u) < 14.7 and h < toit(abs(u))-.7,
                 min(s*8.9,s*15.),max(s*8.9,s*15.),1.7,8.6)
    losanges(q,-20.54,lambda u,h: hypot(u,max(0.,h-e)) > R+1.5 and abs(u) < 7.3 and h < 14.2-.4588*abs(u),-7.5,7.5,1.7,14.)
    q.face([(.78*cos(2*pi*i/14),-20.6,13.95+.78*sin(2*pi*i/14)) for i in range(14)],'Tuffeau')
    q.face([(-8.5,20.5,.6),(-8.5,20.5,11.6),(0,20.5,15.5),(8.5,20.5,11.6),(8.5,20.5,.6)],'Brique')
    q.block(0,20.,3.4,32.,.8,5.6,'Brique')
    for i in range(round(socle/.3)):       # steps down to the square
        q.block(0,-21.3-.45*i,.45-.3*i-1.,13.+.9*i,1.4,2.,'Granit clair')
    return q


p = city_parts()
haute = halle(p,5.24,.2,1.4)
basse = halle(p,-4.04,-.04,1.8)
p.draw('Halles Martenot',0,0,0)
for t in (5.24,-4.04):
    plots.reserve(*place(t,0.),6.7,8.5,pente,fixed=True)


def gwenn_ha_du(name, x, d, z, large, turn):
    """The flag of Brittany: nine bands of black and white and a white canton with ermine."""
    b, n, m = city_parts(), 18, 9
    pts = []
    for i in range(n+1):
        for j in range(m+1):
            u, v = i/n, j/m
            onde_ = sin(u*8.3+.69*v)+.26*sin(u*15.1-v*1.32)
            pts.append((large*(.94+.024*onde_)*u,.14*large*u*onde_,-large*(v*.66+u*(.1+.08*onde_))))
    teinte = lambda i,j: ('Fer' if i%2 and j%2 else 'Toile') if i < 7 and j < 5 else ('Toile' if j%2 else 'Fer')
    for i in range(n):
        for j in range(m):
            k = i*(m+1)+j
            b.face([pts[k],pts[k+1],pts[k+m+2],pts[k+m+1]],teinte(i,j))
    ob = b.draw(name,x,d,z,turn)
    ob['breeze'] = 1.


p = city_parts()
for name,q,large in (('basse',basse,1.35),('haute',haute,1.25)):
    x, d, z = q.point(0,-20.8,16.)
    p.vertical(x,d,z,z+2.1,.024,'Enduit blanc',.014,6)
    gwenn_ha_du('Gwenn-ha-du • '+name,x+.02,d,z+2.05,large,-.12)
p.draw('Hampes',0,0,0)


group('11  •  Portes Mordelaises')


def ogive(f, u, y, z, w, h, m, n=6):
    """A pointed opening, h to its tip."""
    r, base = w, h-.866*w
    points = [(u-w/2,y,z),(u+w/2,y,z)]
    points += [(u-w/2+r*cos(radians(60.*i/n)),y,z+base+r*sin(radians(60.*i/n))) for i in range(n+1)]
    points += [(u+w/2-r*cos(radians(60.*i/n)),y,z+base+r*sin(radians(60.*i/n))) for i in range(n-1,-1,-1)]
    f.face(points,m)


def machicoulis(q, u, v, r, z, h, m='Granit', n=20, a0=0., a1=2*pi):
    """A parapet on corbels around a round tower."""
    for i in range(n):
        a = a0+(a1-a0)*(i+.5)/n
        f = Cadre(q,u,v,0.,a+pi/2)
        f.block(0,-r-.2,z-.3,.5,1.1,.6,m)
        f.block(0,-r-.4,z+.2,.5,1.4,.5,m)
    lathe(q,u,v,[(z+.4,r+.95),(z+h,r+.95),(z+h,r+.5),(z+h-.5,r+.5)],m,24,caps=False)
    for i in range(n//2):
        a = a0+(a1-a0)*(i+.5)/(n//2)
        plat(Cadre(q,u,v,0.,a+pi/2),0,-r-1.0,z+.9,.5,.9,'reveal')


def tour(q, u, v, r, h, toit, m='Granit', etage=1.9):
    """A round tower with a battered foot, corbelled parapet and slate cone."""
    lathe(q,u,v,[(-2.,r+.8),(.3,r+.7),(3.2,r),(h,r)],m,28)
    machicoulis(q,u,v,r,h-.4,etage+.4,m)
    lathe(q,u,v,[(h+etage-.3,r+.55),(h+etage+.02,r+.5),(h+etage+.4*toit,.56*r),(h+etage+toit,.08)],'Ardoise',24)
    lathe(q,u,v,[(h+etage+toit-.1,.16),(h+etage+toit+.5,.22),(h+etage+toit+.8,.05),(h+etage+toit+1.7,.03)],'Zinc',8)


mordelaises = 6.9, 2.3
p = city_parts()
q = Cadre(p,*mordelaises,sol(*mordelaises),radians(8.),K)
for s in (-1,1):
    tour(q,s*7.6,1.2,3.9,12.4,5.6)
    for a,z,w,h in ((-.5,4.2,.34,1.7),(.45,8.4,.34,1.7),(-.1,8.8,.9,1.5)):
        f = Cadre(q,s*7.6,1.2,0.,a)
        f.block(0,-3.95,z+h/2,w+.6,.2,h+.6,'Granit clair')
        plat(f,0,-4.08,z,w,h,'amber' if w > .5 else 'reveal')
q.block(0,4.,6.4,8.4,7.,16.,'Granit')
for z,w in ((9.,.4),(13.9,.7)):
    q.block(0,.45,z,8.2,w,.4,'Granit clair')
for u,w,h in ((.95,3.5,5.7),(-2.5,1.25,2.9)):                      # the carriage gate and the wicket
    ogive(q,u,.42,.1,w+.9,h+.7,'Granit clair')
    ogive(q,u,.34,.1,w,h,'reveal')
for u in (-.35,2.25,-2.5):                                         # slots for the beams of the drawbridges
    plat(q,u,.4,6.4 if u > -2 else 3.9,.36,3.2,'reveal')
q.block(.95,.42,7.7,1.9,.16,1.,'Tuffeau')
for u in (-1.9,1.1):
    q.block(u,.42,11.2,1.9,.2,2.4,'Granit clair')
    plat(q,u,.3,10.2,1.4,2.,'honey')
    q.block(u,.28,11.2,.14,.06,2.,'Granit clair')
    q.block(u,.28,11.5,1.4,.06,.14,'Granit clair')
for s in (-1,1):                                                   # the steep roof of the lodging over the gate
    q.face([(-s*4.3,4.-s*3.8,14.2),(s*4.3,4.-s*3.8,14.2),(s*4.3,4.,20.4),(-s*4.3,4.,20.4)],'Ardoise bleue')
    q.face([(s*4.2,4.-s*3.5,14.3),(s*4.2,4.+s*3.5,14.3),(s*4.2,4.,20.2)],'Granit')
    q.block(s*3.7,4.,19.4,.9,2.,4.6,'Granit clair')
    for u in (-1.8,1.8):
        if s < 0:
            q.block(u,1.3,16.1,1.5,2.2,2.6,'Tuffeau')
            plat(q,u,.17,15.3,.9,1.6,'amber')
            q.face([(u-1.,.0,17.3),(u+1.,.0,17.3),(u,.0,18.8)],'Tuffeau')
            q.face([(u+1.,-.1,17.3),(u+1.,3.,17.3),(u,3.,18.9),(u,-.1,18.9)],'Ardoise')
            q.face([(u-1.,3.,17.3),(u-1.,-.1,17.3),(u,-.1,18.9),(u,3.,18.9)],'Ardoise')
# A timber bridge crosses the garden in the old moat.
q.block(.6,-5.,.35,5.4,10.6,.3,'Bois')
for s in (-1,1):
    q.block(.6+s*2.6,-5.,1.45,.16,10.4,.14,'Bois')
    q.block(.6+s*2.6,-5.,.95,.1,10.4,.1,'Bois')
    for i in range(7):
        q.block(.6+s*2.6,-10.+1.65*i,.9,.2,.2,1.3,'Bois')
# The town wall runs on towards the south, to Tour Duchesne.
duchesne = 14.2, -7.2
fin = q.point(11.2,2.)[:2]
f = Cadre(p,(fin[0]+duchesne[0])/2,(fin[1]+duchesne[1])/2,sol(11.,-2.),atan2(duchesne[1]-fin[1],duchesne[0]-fin[0])+pi,K)
L = hypot(duchesne[0]-fin[0],duchesne[1]-fin[1])/K
f.block(0,.9,3.2,L,1.9,9.4,'Rempart')
f.block(0,.2,7.7,L,.9,.5,'Granit')
for i in range(int(L/2.3)):
    f.block(-L/2+1.2+2.3*i,.1,8.7,1.35,.6,1.6,'Rempart')
    if i%3 == 1:
        f.block(-L/2+1.2+2.3*i,-.02,2.8,1.5,1.1,6.4,'Granit')
q = Cadre(p,*duchesne,sol(*duchesne),0.,K)
tour(q,0,0,4.6,13.,8.5,'Granit sombre',2.2)
for a,z in ((-.6,4.5),(.3,8.6),(-.2,1.6)):
    g = Cadre(q,0,0,0.,a)
    g.block(0,-4.65,z+.9,1.,.2,2.3,'Granit clair')
    plat(g,0,-4.8,z,.5,1.7,'reveal')
p.draw('Portes Mordelaises',0,0,0)
plots.reserve(*mordelaises,5.,2.6,radians(8.),fixed=True)
plots.reserve(*duchesne,2.2,2.2,0.,fixed=True)
plots.reserve((fin[0]+duchesne[0])/2,(fin[1]+duchesne[1])/2,hypot(duchesne[0]-fin[0],duchesne[1]-fin[1]),.7,atan2(duchesne[1]-fin[1],duchesne[0]-fin[0]),fixed=True)


group('12  •  Cathédrale Saint-Pierre')


def colonne(q, u, v, z0, z1, r, chapiteau='Granit clair'):
    q.vertical(u,v,z0+.5,z1-.8,r,'Granit clair',.86*r,8)
    q.block(u,v,z0+.25,1.9*r,2.5*r,.5,'Granit clair')      # narrow enough to stand in pairs
    q.block(u,v,z1-.45,1.9*r,2.5*r,.7,chapiteau)


def corniche(q, u, v, z, w, l, e=1.1, m='Granit clair'):
    frieze(q,u,v,[(z,w,l),(z+.8,w,l),(z+.85,w+.5,l+.5),(z+e,w+1.5,l+1.5),(z+e+.35,w+1.6,l+1.6),(z+e+.36,w,l)],m)


saint_pierre, cap_pierre, masse = (6.3,18.5), radians(4.), .88*K
p = city_parts()
q = Cadre(p,*saint_pierre,.3,cap_pierre,masse)
etages_ = ((0.,11.4,10.8,.62),(12.6,21.2,10.5,.52),(22.4,30.2,10.,.46),(31.4,38.8,9.2,.42))
for s in (-1,1):
    c = s*10.6
    for k,(z0,z1,w,r) in enumerate(etages_):
        q.block(c,5.3,(z0+z1)/2,w-1.6,w-1.6,z1-z0,'Granit clair')
        q.block(c,5.3,z0+.4,w,w,.8,'Granit')
        corniche(q,c,5.3,z1,w-.6,w-.6)
        for side in (0,1,3):
            f = Cadre(q,c,5.3,0.,side*pi/2)
            if side*s == 3:               # the inner flank is hidden by the middle of the front
                continue
            y = -(w-1.6)/2
            h = z1-z0
            for u in (-.42,-.28,.28,.42):
                colonne(f,u*(w-1.),y-.45,z0+.8,z1,r)
            f.block(0,y-.06,z0+.5*h,3.4,.24,.74*h,'Tuffeau')
            arch(f,0,y-.2,z0+.17*h,2.2,.6*h,1.1,'Baie' if k == 3 else 'smoke' if k else 'reveal',8)
            if k == 3:                    # louvres in the belfry
                for i in range(5):
                    f.block(0,y-.26,z0+(.24+.085*i)*h,2.2,.12,.16,'Granit')
    # The attic, an octagon behind an open balustrade.
    z = 40.4
    for side in range(4):
        f = Cadre(q,c,5.3,0.,side*pi/2)
        f.block(0,-4.1,z+1.5,8.4,.36,.26,'Granit clair')
        f.block(0,-4.1,z+.2,8.4,.4,.3,'Granit clair')
        for i in range(9):
            f.block(-3.8+.95*i,-4.1,z+.8,.26,.26,1.3,'Granit clair')
        f.block(4.1,-4.1,z+1.,.9,.9,2.2,'Granit clair')
        lathe(f,4.1,-4.1,[(z+2.1,.2),(z+2.5,.42),(z+2.9,.42),(z+3.4,.06)],'Tuffeau',8)
    lathe(q,c,5.3,[(z-.3,3.4),(z+5.1,3.3),(z+5.2,3.9),(z+5.8,4.),(z+5.85,3.2)],'Granit clair',8,pi/8)
    for i in range(8):
        f = Cadre(q,c,5.3,0.,i*pi/4)
        arch(f,0,-3.18,z+.6,1.3,3.6,.65,'Baie',6)
    lathe(q,c,5.3,[(z+5.8,3.1),(z+6.6,2.4),(z+7.1,.9),(z+7.4,.1)],'Zinc',8,pi/8)
    q.vertical(c,5.3,z+7.2,z+9.6,.07,'Fer',n=5)
    q.block(c,5.3,z+9.,.9,.1,.1,'Or')
    q.block(c,5.3,z+9.1,.1,.1,1.2,'Or')
# The middle of the front with its pediment, and the nave behind.
for k,(z0,z1,w,r) in enumerate(etages_[:3]):
    q.block(0,5.2,(z0+z1)/2-.2,11.6,8.2,z1-z0-.4,'Granit clair')
    corniche(q,0,5.2,z1-.12,11.6,9.2)
    for u in (-4.1,-2.9,2.9,4.1):
        colonne(q,u,.6,z0+.8,z1,r)
    q.block(0,1.,z0+.5*(z1-z0),4.6,.3,.78*(z1-z0),'Tuffeau')
    arch(q,0,.8,z0+.14*(z1-z0),3.2,.66*(z1-z0),1.6,'Baie' if k else 'reveal',10)
polygon(q,[(-6.6,31.6),(6.6,31.6),(0,36.6)],.2,7.,'Granit clair')
polygon(q,[(-4.9,31.95),(4.9,31.95),(0,35.6)],-.05,.3,'Tuffeau')
q.face([(.9*cos(2*pi*i/12),-.12,33.2+.9*sin(2*pi*i/12)) for i in range(12)],'Or')
for s in (-1,1):
    q.face([(s*7.1*a,y,31.5+5.35*(1-a)+.1) for a,y in (((0,-.4),(1,-.4),(1,7.6),(0,7.6)) if s > 0 else ((1,-.4),(0,-.4),(0,7.6),(1,7.6)))],'Zinc')
    q.face([(s*1.6,-.1,32.4),(s*2.6,-.1,32.9),(s*1.3,-.1,33.8)][::s],'Or')
corps = Cadre(q,0,44.,0.,pi/2)
corps.block(0,0,9.5,68.,25.,19.,'Granit')
for s in (-1,1):
    corps.face([(-s*34.5,-s*13.2,18.8),(s*34.5,-s*13.2,18.8),(s*34.5,0,29.5),(-s*34.5,0,29.5)],'Ardoise')
    corps.face([(s*34.,-s*12.5,19.),(s*34.,s*12.5,19.),(s*34.,0,29.)],'Granit')
p.draw('Cathédrale Saint-Pierre',0,0,0)
plots.reserve(*q.point(0,38.)[:2],6.6,16.,cap_pierre,fixed=True)


group('13  •  Maisons')
vitres = 'cool','cool','smoke','curtain','cool','honey','smoke','amber','cool','cool'
peintures = '5c7f95','8a4a3c','6d7f6a','c9c3b5','4f6379','9a6f4a','7c8f9b'
stores = 'b8402f','2f6b52','d3963a','34608a','8c2f3c','c8693a','5b7f4b','ddd0b4'


def trait(f, y, a, b, e, m):
    """A flat bar on the wall, from a to b in (u, z)."""
    k = .5*e/hypot(b[0]-a[0],b[1]-a[1])
    n = -(b[1]-a[1])*k, (b[0]-a[0])*k
    f.face([(a[0]-n[0],y,a[1]-n[1]),(b[0]-n[0],y,b[1]-n[1]),(b[0]+n[0],y,b[1]+n[1]),(a[0]+n[0],y,a[1]+n[1])],m)


def croisee(f, u, y, z, w, h, cadre, soin=1, volet=None):
    """A casement. soin 2 adds the sill, the mullion and a transom."""
    plat(f,u,y-.01,z-.025,w+.05,h+.05,cadre)
    plat(f,u,y-.018,z,w,h,sort.choice(vitres))
    if volet:
        for s in (-1,1):
            plat(f,u+s*.79*w,y-.02,z,.5*w,h,volet)
    if soin > 1:
        f.block(u,y-.03,z-.03,w+.1,.05,.028,cadre)
        plat(f,u,y-.024,z,.014,h,'Enduit blanc')
        plat(f,u,y-.024,z+.66*h,w,.014,'Enduit blanc')


def colombage(f, w, y, z, h, n, bois, motif):
    """A storey of timber framing: windows over a row of crosses, lozenges or struts."""
    for t,e in ((.03,.05),(.41,.03),(.96,.05)):
        f.block(0,y-.008,z+t*h,w,.024,e,bois)
    pas = w/n
    for i in range(n+1):
        plat(f,(i/n-.5)*(w-.04),y-.012,z,.036,h,bois)
    for i in range(n):
        u, a, b, c = (i+.5)*pas-w/2, .5*pas-.03, z+.06*h, z+.39*h
        croisee(f,u,y-.004,z+.46*h,.58*pas,.44*h,bois)
        if motif == 'croix':
            for s in (-1,1):
                trait(f,y-.01,(u-s*a,b),(u+s*a,c),.026,bois)
        elif motif == 'losange':
            m = (b+c)/2
            for e,g in (((u-a,m),(u,b)),((u,b),(u+a,m)),((u+a,m),(u,c)),((u,c),(u-a,m))):
                trait(f,y-.01,e,g,.026,bois)
        else:
            s = 1 if i < n/2 else -1
            trait(f,y-.01,(u-s*a,b),(u+s*a,c),.03,bois)


def batiere(q, w, l, h, rise, m, mur, over=.08, rive=.03, trim='Zinc', dick=.035):
    """A gabled roof over a body w x l, its ridge along u and its wall plate at h."""
    a, b, k = w/2, l/2, 2*rise/l
    A, B, e, top = a+rive, b+over, h-k*over, h+rise
    for s in (-1,1):
        q.face([(-s*A,-s*B,e),(s*A,-s*B,e),(s*A,0,top),(-s*A,0,top)],m)
        q.face([(-s*A,-s*B,e-dick),(s*A,-s*B,e-dick),(s*A,-s*B,e),(-s*A,-s*B,e)],trim)
        q.face([(s*a,-s*b,h),(s*a,s*b,h),(s*a,0,top)],mur)
        for t in (-1,1):
            v = [(s*A,-t*s*B,e-dick),(s*A,0,top-dick),(s*A,0,top),(s*A,-t*s*B,e)]
            q.face(v if t > 0 else v[::-1],trim)


def coque(q, w, l, profil, m):
    """A hipped roof from (height, inset) courses, on both sides alike."""
    rings(q,[[(u*max(.012,w/2-r),v*max(.012,l/2-r),z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in profil],m)


def lucarne(q, u, b, h, k, t, w, f, mur, toit, cadre='Granit clair'):
    """A gabled dormer on the slope above v = -b, t of the way up."""
    v = -b*(1-t)-.01
    z, first = h+k*(v+b), f+.46*w
    dos, fond, e, o = v+f/k, v+first/k, w/2+.03, z+f-.02
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+first),(u-w/2,v,z+f)],mur)
    q.face([(u+w/2,v,z),(u+w/2,dos,z+f),(u+w/2,v,z+f)],mur)
    q.face([(u-w/2,v,z+f),(u-w/2,dos,z+f),(u-w/2,v,z)],mur)
    q.face([(u+e,v-.04,o),(u+e,dos,o),(u,fond,z+first+.02),(u,v-.04,z+first+.02)],toit)
    q.face([(u,v-.04,z+first+.02),(u,fond,z+first+.02),(u-e,dos,o),(u-e,v-.04,o)],toit)
    plat(q,u,v-.01,z+.08*f,.74*w,.88*f,cadre)
    plat(q,u,v-.018,z+.14*f,.56*w,.76*f,sort.choice(vitres))


def souche(q, u, v, z0, z1, w=.13, l=.3, m=None):
    """A broad chimney stack with its pots."""
    q.block(u,v,(z0+z1)/2,w,l,z1-z0,m or sort.choice(('Brique pâle','Granit','Granit clair','Enduit sable','Brique pâle')))
    q.block(u,v,z1,w+.05,l+.05,.03,'Granit clair')
    for i in (-1,1):
        q.vertical(u,v+i*.24*l,z1,z1+.09,.03,'b5694a',.024,5)


def vitrine(f, u, y, w, h, tone, store=True):
    """A shopfront with its awning."""
    plat(f,u,y-.012,.02,w,h,tone)
    plat(f,u,y-.02,.1,.86*w,.62*h,sort.choice(('honey','amber','honey','cool')))
    f.block(u,y-.03,.86*h,w,.06,.1*h,tone)
    if store:
        f.face([(u-.48*w,y-.24,.6*h),(u+.48*w,y-.24,.6*h),(u+.48*w,y-.03,.8*h),(u-.48*w,y-.03,.8*h)],tone)
        f.face([(u-.48*w,y-.24,.55*h),(u+.48*w,y-.24,.55*h),(u+.48*w,y-.24,.6*h),(u-.48*w,y-.24,.6*h)],'Toile')


def maison(p, x, d, w, l, n, turn=0., *, bois=None, mur='Enduit crème', toit='Ardoise', forme='batiere', raide=.6, lucarnes=0,
           boutique=False, souches=1, motif='croix', soin=1, volet=None, z=None, s=.54, lean=(0.,0.), cadre='Granit clair', flancs=True):
    """A town house, w wide and l deep, with n storeys of s. Its front looks to -v. bois paints a timber front."""
    q = Cadre(p,x,d,sol(x,d) if z is None else z,turn,1.,lean)
    a, b, h, jut = w/2, l/2, n*s, .045 if bois else 0.
    q.block(0,0,h/2-.3,w,l,h+.6,mur)
    for k in range(4):
        if cos(turn+k*pi/2) < .08 or k%2 and not flancs:
            continue
        f = Cadre(q,0,0,0,k*pi/2)
        span, out = (l,a) if k%2 else (w,b)
        baies = max(1 if k%2 else 2,round(span/(.6 if k%2 else .46)))
        pas = span/baies
        plat(f,0,-out-.006,-.3,span,.34,'Granit')
        for j in range(n):
            front, y = k%2 == 0, -out-(jut*j if k == 0 else 0.)
            if front and j == 0 and boutique and k == 0:
                m = max(1,round(w/.75))
                tone = sort.choice(stores)
                for i in range(m):
                    vitrine(f,(i+.5)*w/m-w/2,-out,.9*w/m,s,tone,sort.random() < .7)
            elif bois and front and j:
                if jut and k == 0:
                    f.block(0,-out-jut*j/2,(j+.5)*s,w,jut*j,s,mur)
                colombage(f,w,y,j*s,s,baies,bois,motif)
            else:
                for i in range(baies):
                    if k%2 and sort.random() < .35:
                        continue
                    croisee(f,(i+.5)*pas-span/2,y,(j+.22)*s,.44*pas,.58*s,cadre,soin if front else 1,volet if j and front else None)
        if soin > 1 and not k%2 and not bois:
            for j in range(1,n):
                plat(f,0,-out-.008,j*s-.02,w,.035,cadre)
    q.block(0,-jut*(n-1)/2,h-.03,w+.03,l+.06+jut*(n-1),.06,cadre if not bois else bois)
    q, l = Cadre(q,0,-jut*(n-1)/2), l+jut*(n-1)       # the roof covers the jetties too
    b = l/2
    if forme == 'pignon':                 # the gable faces the street
        rise = raide*w*1.15
        batiere(Cadre(q,0,0,0,pi/2),l,w,h,rise,toit,mur,.05,.05,bois or 'Zinc')
        for t in (0,pi):
            if cos(turn+t) > .08:
                f, y = Cadre(q,0,0,0,t), -b-.012
                for u,o in ((-.2,.1),(.2,.1),(0.,.46)):
                    croisee(f,u*w,y+.008,h+o*rise,.2*w if o < .4 else .16*w,.24*rise,bois or cadre)
                if bois:
                    plat(f,0,y,h+.38*rise,.62*w,.04,bois)
                    trait(f,y,(-.46*w,h+.02),(0.,h+.96*rise),.045,bois)
                    trait(f,y,(0.,h+.96*rise),(.46*w,h+.02),.045,bois)
        if souches:
            souche(q,sort.choice((-.3,.3))*w,sort.uniform(-.2,.3)*l,h+.2*rise,h+rise+.14)
        return q
    k = 0.
    if forme == 'mansarde':
        rise = .5*l
        coque(q,w,l,[(h,-.06),(h+.02,-.05),(h+.66*rise,.2),(h+.67*rise,.17),(h+rise,.62*b)],toit)
        for t in range(4):
            if cos(turn+t*pi/2) > .2 and (flancs or t%2 == 0):
                g, span, out = Cadre(q,0,0,0,t*pi/2), *((l,a) if t%2 else (w,b))
                m = max(1,round(span/.56))
                for i in range(m):
                    u = ((i+.5)/m-.5)*(span-.2)
                    g.block(u,-out+.1,h+.34*rise,.25,.26,.52*rise,cadre)
                    g.block(u,-out+.09,h+.62*rise,.31,.32,.04,'Zinc')
                    plat(g,u,-out-.04,h+.14*rise,.16,.4*rise,sort.choice(vitres))
    elif forme in ('pavillon','carene'):
        rise = min(w,l)*(.95 if forme == 'pavillon' else 1.1)
        m = min(a,b)
        coque(q,w,l,[(h,-.07),(h+.03,-.06),(h+rise,.93*m)] if forme == 'pavillon' else
              [(h,-.08),(h+.2*rise,.02*m),(h+.45*rise,.16*m),(h+.68*rise,.4*m),(h+.87*rise,.7*m),(h+rise,.96*m)],toit)
        for t in ((-1,1) if w > l else (0,)):
            lathe(q,t*(a-.9*m),0,[(h+rise-.03,.05),(h+rise+.1,.06),(h+rise+.13,.02),(h+rise+.38,.012)],'Zinc',6)
        k = rise/m*(1.08 if forme == 'pavillon' else 2.)
    elif forme == 'croupe':
        rise = raide*l
        coque(q,w,l,[(h-.03,-.07),(h,-.06),(h+rise,b-.02)] if w > l+.2 else [(h-.03,-.07),(h,-.06),(h+rise*min(1.,w/l),a-.02)],toit)
        k = rise/b if w > l+.2 else 0.
    else:
        rise = raide*l
        batiere(q,w,l,h,rise,toit,mur)
        k = 2*rise/l
        if flancs:
            for t in (1,3):
                if cos(turn+t*pi/2) > .2:
                    croisee(Cadre(q,0,0,0,t*pi/2),0,-a,h+.2*rise,.15*l,.26*rise,cadre)
    if k and lucarnes:
        reste = w-(1.1*b if forme != 'batiere' else .2)
        m = max(1,min(lucarnes,int(reste/.4))) if reste > .3 else 0
        for i in range(m):
            for g,facing in ((q,cos(turn)),(Cadre(q,0,0,0,pi),-cos(turn))):
                if facing > .15:
                    lucarne(g,((i+.5)/m-.5)*reste,b,h,k,.1,.28,.32,cadre if not bois else mur,toit,bois or cadre)
    for i in range(souches):
        t = (-1,1)[i%2]
        souche(q,t*(a-.09) if forme in ('batiere','croupe') else t*.5*a,sort.uniform(-.1,.2)*l,h+.4*rise,h+rise+sort.uniform(.08,.22))
    return q


cours = []                                # yards still to be planted


def rang(p, seed, a, b, large=(.95,1.55), fond=(1.5,1.95), etages=(3,3,3,4), *, marge=(0.,0.), bois=.0, boutique=.0, soin=1,
         formes=('batiere','batiere','batiere','batiere','croupe','mansarde','pignon'), vide=0., murs=None, s=(.5,.57)):
    """Houses side by side from a to b, with their fronts on the right-hand side of that line."""
    r = Random(seed)
    L, t = hypot(b[0]-a[0],b[1]-a[1])-sum(marge), atan2(b[1]-a[1],b[0]-a[0])
    if L < .7:
        return
    ligne = Cadre(p,*a,0.,t)
    parts = [r.uniform(*large)]
    while sum(parts) < L-.5*large[0]:
        parts.append(r.uniform(*large))
    k, u, avant = L/sum(parts), marge[0], None
    for i,w in enumerate(parts):
        w *= k
        l, n = r.uniform(*fond), r.choice(etages)
        x, d, _ = ligne.point(u+w/2,l/2+r.uniform(0.,.06))
        u += w
        if r.random() < vide or not plots.fits(x,d,.8*w,.8*l,t):
            continue
        plots.reserve(x,d,w,l,t,fixed=True)
        cadre, forme = r.choice(('Granit clair','Tuffeau','Granit clair','Enduit blanc')), r.choice(formes)
        look = dict(toit=r.choice(ardoises),forme=forme,raide=r.uniform(.52,.68),lucarnes=r.choice((0,1,2,2,3)),souches=r.choice((1,1,2)),
                    boutique=r.random() < boutique,soin=soin,s=r.uniform(*s),flancs=i in (0,len(parts)-1))
        if r.random() < bois:
            tone, mur = r.choice([c for c in colombes if c[0] != avant])
            avant = tone
            maison(p,x,d,w-.01,l,n,t,bois=tone,mur=mur,motif=r.choice(('croix','losange','echarpe','croix')),
                   lean=(r.uniform(-.022,.022),r.uniform(-.012,.012)),**dict(look,s=.5,forme=r.choice(('pignon','batiere','pignon'))))
        else:
            avant = r.choice([m for m in murs or enduits if m != avant])
            maison(p,x,d,w-.01,l,n,t,mur=avant,volet=r.choice(peintures) if r.random() < .4 else None,cadre=cadre,**look)


def ilot(name, seed, coins, coin=1.7, planter=True, **options):
    """A block of houses around its yard. coins runs anticlockwise."""
    p = city_parts()
    for k,(a,b) in enumerate(zip(coins,coins[1:]+coins[:1])):
        rang(p,seed+k,a,b,marge=(coin,coin) if k%2 else (0.,0.),**options)
    p.draw(name,0,0,0)
    if planter:
        cours.append(coins)


# The eastern end of the square, crooked timber fronts in every colour.
p = city_parts()
for i,(n0,w,l,etages_m,(bois,mur),forme,motif,lean,options) in enumerate((
        (-7.7,1.5,1.9,4,('Bois rouge','Torchis crème'),'batiere','croix',(.02,.0),dict(lucarnes=2)),
        (-6.15,1.15,1.8,4,('Bois ocre','Torchis blanc'),'pignon','losange',(-.03,-.012),dict()),
        (-4.95,1.35,1.9,3,('Bois bleu','Torchis blanc'),'pignon','croix',(.026,-.01),dict()),
        (-3.55,1.2,1.8,4,('Bois rouge','Torchis jaune'),'pignon','echarpe',(-.018,.0),dict()),
        (-2.3,1.7,1.9,3,('Bois brun','Torchis jaune'),'batiere','losange',(.03,-.008),dict(lucarnes=2)),
        (.6,1.3,1.8,4,('Bois vert','Torchis crème'),'pignon','croix',(-.03,.0),dict()),
        (1.95,1.6,1.9,3,('Bois ocre','Torchis crème'),'batiere','croix',(.02,.0),dict(lucarnes=2)),
        (3.6,1.2,1.8,4,('Bois rouge','Torchis blanc'),'pignon','losange',(.028,-.01),dict()),
        (4.85,1.4,1.9,3,('Bois gris','Torchis blanc'),'pignon','echarpe',(-.02,.0),dict()),
        (6.3,1.5,1.9,4,('Bois brun','Torchis rosé'),'batiere','croix',(.0,.0),dict(lucarnes=2)))):
    x, d = place(12.4+l/2,n0+w/2)
    maison(p,x,d,w-.02,l,etages_m,pente,bois=bois,mur=mur,forme=forme,motif=motif,lean=lean,boutique=True,soin=2,
           toit=ardoises[i%6],souches=1+i%2,raide=.62,s=.53,**options)
    plots.reserve(x,d,w,l,pente,fixed=True)
p.draw('Maisons à pans de bois',0,0,0)

# The north side, tall town houses of the parliament's lawyers, seen from their yards.
p = city_parts()
t0 = 2.
for i,(w,l,n,mur,forme,options) in enumerate((
        (2.3,2.2,4,'Granit clair','pavillon',dict(lucarnes=2)), (1.9,2.3,4,'Torchis jaune','carene',dict(lucarnes=1,bois='Bois rouge')),
        (1.9,2.3,4,'Torchis crème','carene',dict(lucarnes=1,bois='Bois brun')), (2.2,2.2,4,'Tuffeau','pavillon',dict(lucarnes=2)),
        (1.6,2.,3,'Enduit crème','batiere',dict(lucarnes=2)), (2.,2.2,4,'Granit clair','pavillon',dict(lucarnes=2)),
        (1.6,2.,4,'Enduit sable','mansarde',dict()), (1.8,2.1,3,'Enduit blanc','batiere',dict(lucarnes=2)))):
    x, d = place(t0+w/2,-7.75-l/2)
    maison(p,x,d,w-.02,l,n,pente+pi/2,mur=mur,forme=forme,soin=2,toit=ardoises[(i+1)%6],souches=2,s=.58,motif='croix',**options)
    plots.reserve(x,d,l,w,pente,fixed=True)
    t0 += w
p.draw('Hôtels des Lices',0,0,0)
p = city_parts()
rang(p,61,place(11.4,7.75),place(.9,7.75),(1.1,1.6),(1.6,1.9),(3,3,4),bois=.35,boutique=.8,soin=2)
p.draw('Côté sud',0,0,0)


def b(x, o):
    return x, canal(x,o)


# The quarter between the quay and the square, and the streets to its left.
quai_ = dict(etages=(4,4,3,4),soin=2,boutique=.45,s=(.55,.6),formes=('mansarde','batiere','croupe','mansarde','batiere','mansarde','pavillon'),
             murs=('Tuffeau','Enduit crème','Granit clair','Enduit blanc','Enduit sable','Schiste','Enduit crème','Enduit gris'))
ilot('Quai Saint-Cast',100,[b(-6.6,5.4),b(1.,5.4),(-.7,-24.2),(-7.5,-25.6)],**quai_)
ilot('Quai Saint-Cast • 2',110,[b(-16.8,5.4),b(-8.1,5.4),(-9.,-25.9),(-17.4,-28.4)],**quai_)
ilot('Quai Saint-Cast • 3',120,[b(-28.,5.4),b(-18.3,5.4),(-18.9,-28.8),(-28.,-31.6)],**quai_)
ilot('Rue de Dinan',130,[(-7.9,-23.9),(-1.3,-22.6),(-3.1,-17.6),(-8.8,-18.7)],bois=.2)
ilot('Rue de Dinan • 2',140,[(-17.7,-26.8),(-9.4,-24.3),(-10.3,-19.),(-18.3,-21.2)],bois=.15)
ilot('Rue de Dinan • 3',150,[(-28.,-29.9),(-19.2,-27.2),(-19.8,-21.6),(-28.,-24.)],bois=.1)
ilot('Rue Saint-Louis',160,[(-14.6,-18.4),(-6.8,-16.4),(-9.4,-10.8),(-15.5,-12.4)],bois=.2)
ilot('Rue Saint-Louis • 2',170,[(-28.,-22.4),(-16.2,-19.3),(-17.,-13.),(-28.,-15.8)],bois=.1)
ilot('Rue d’Échange',180,[(-28.,-14.1),(-11.4,-10.),(-13.2,-4.),(-28.,-7.6)],bois=.15)
ilot('Rue d’Échange • 2',190,[(-28.,-5.9),(-13.7,-2.4),(-15.9,3.4),(-28.,.4)],bois=.15)
ilot('Rue Saint-Malo',200,[(-28.,2.),(-16.5,4.9),(-18.6,10.),(-28.,7.7)],bois=.1)
ilot('Rue Saint-Malo • 2',210,[(-29.,9.4),(-19.3,11.7),(-20.4,15.4),(-29.,15.2)],bois=.1)
# The old town behind the gate, and the south-western quarter outside the walls.
ilot('Rue de la Monnaie',300,[(9.6,4.2),(16.,3.2),(16.4,8.4),(10.4,9.2)],bois=.3)
ilot('Rue de la Monnaie • 2',310,[(17.6,3.),(28.,1.8),(28.,7.4),(17.9,8.2)],bois=.15)
ilot('Rue du Griffon',320,[(11.3,10.8),(28.,9.4),(28.,15.2),(12.6,15.4)],bois=.2)
ilot('Place du Calvaire',330,[(4.2,10.6),(8.4,10.2),(9.2,14.8),(2.,15.2)],bois=.35,planter=False)
ilot('Rue Nantaise',340,[(12.9,-4.6),(28.,-6.6),(28.,.2),(11.,1.8)],bois=.1)
ilot('Rue Nantaise • 2',350,[(16.8,-13.4),(28.,-14.9),(28.,-8.2),(16.8,-6.8)])
ilot('Quai d’Ille-et-Rance',360,[b(14.6,5.4),b(28.,5.4),(28.,-15.8),(14.4,-15.)],**quai_)


group('14  •  La ville')
ville = bd.City('Ville',3500,near=15.4,far=98.,level=.3,top=.419,turn=.14,shrink=.42,cell=(8.4,6.6),
                storey=.5,pitch=.36,street=.55,haze=(.05,.46),paint=64.,start=8.)


def en_ville(name, dessin, u, top, taille, turn=0., *, hausse=0., haze=None, flood=.35):
    """Stand a monument, drawn in real metres, at a place in the frame. taille enlarges it, hausse lifts it above the roofs in front."""
    b = city_parts()
    dessin(Cadre(b))
    x, d = ville.spot(u,top)
    ville.put(b,x,d,turn,name=name,haze=haze,flood=flood,sink=-hausse,scale=.16*ville.size(d)*taille)
    return x, d


def toit(q, w, l, z, h, m='Ardoise', r=0., faite='Zinc'):
    """A steep hipped slate roof with a lead ridge."""
    coque(q,w,l,[(z-.4,-.9),(z,-.8),(z+h,min(w,l)/2-.5)],m)
    a, b = max(.6,w-l+1.6), max(.6,l-w+1.6)
    q.block(0,0,z+h+.1,a,b,.6,faite)


def parlement(q):
    """The Parliament of Brittany: four wings round a court, a tall slate roof and gilded figures at its ends."""
    for x,y,w,l in ((0,-23.,62.,13.),(0,23.,62.,13.),(-24.5,0,13.,46.),(24.5,0,13.,46.)):
        g = Cadre(q,x,y)
        g.block(0,0,3.4,w,l,6.8,'Granit')
        g.block(0,0,12.6,w-.4,l-.4,11.6,'Tuffeau')
        g.block(0,0,18.6,w+1.,l+1.,.9,'Granit clair')
        toit(g,w,l,19. if w > l else 18.8,13.6 if w > l else 12.9,'Ardoise bleue')
    for k in (0,1,3):
        f = Cadre(q,0,0,0,k*pi/2)
        out, span = (31.,59.) if k%2 else (29.5,62.)
        for i in range(11):
            u = ((i+.5)/11-.5)*span
            arch(f,u,-out-.15,9.,2.5,6.6,1.25,'smoke' if i%3 else 'honey',6)
            plat(f,u,-out-.15,2.,1.9,2.8,'reveal')
            f.block(u+span/22,-out,12.7,.8,.6,10.6,'Granit clair')
        for i in range(4):
            f.block((i-1.5)*13.,-out+4.4,27.8,1.7,2.4,9.,'Tuffeau')
        for i in range(5):                # small round-headed dormers
            f.block((i-2.)*10.6,-out+1.7,21.6,2.4,2.6,3.6,'Tuffeau')
            plat(f,(i-2.)*10.6,-out+.38,20.6,1.3,2.2,'smoke')
    for x in (-27.,27.):                  # Force, Law, Eloquence and Justice
        for y in (-23.,23.):
            lathe(q,x,y,[(31.5,1.3),(33.6,1.),(35.4,1.5),(37.6,1.1),(38.6,.6),(39.6,.8),(40.6,.2)],'Or',8)
            q.block(x+1.2,y,37.4,2.8,.6,.6,'Or')


def saint_germain(q):
    """A tall Gothic hall with a painted window in its gable and a square belfry."""
    q.block(0,0,8.5,17.,52.,17.,'Granit clair')
    for s in (-1,1):
        q.block(s*12.4,2.,5.,8.,44.,10.,'Granit')
        q.face([(s*8.4,-s*20.,14.6),(s*17.,-s*20.,9.6),(s*17.,s*24.,9.6),(s*8.4,s*24.,14.6)] if s < 0 else
               [(17.,-20.,9.6),(17.,24.,9.6),(8.4,24.,14.6),(8.4,-20.,14.6)],'Ardoise')
        q.face([(s*9.4,-s*26.6,16.4),(s*9.4,s*26.6,16.4),(0,s*26.6,31.),(0,-s*26.6,31.)],'Ardoise')
        for i in range(5):
            q.block(s*17.,-18.+9.6*i,6.,1.6,1.4,12.,'Granit clair')
            q.vertical(s*17.,-18.+9.6*i,12.,16.,.7,'Granit clair',.05,4)
    q.face([(-8.6,-26.1,16.8),(8.6,-26.1,16.8),(0,-26.1,30.6)],'Granit clair')
    ogive(q,0,-26.2,4.,9.4,18.,'Tuffeau',5)
    ogive(q,0,-26.3,4.6,8.2,16.6,'smoke',5)
    q.block(-15.,-20.,17.,10.4,10.4,34.,'Granit clair')
    for z in (12.,23.,34.):
        q.block(-15.,-20.,z,11.4,11.4,.8,'Tuffeau')
    for k in range(4):
        f = Cadre(q,-15.,-20.,0.,k*pi/2)
        for u in (-2.2,2.2):
            ogive(f,u,-5.35,25.,2.6,7.4,'reveal',4)
    lathe(q,-15.,-20.,[(34.,7.4),(35.,7.2),(41.,3.),(42.,2.),(46.,2.),(46.2,2.7),(51.,.1)],'Ardoise',4,pi/4)


def saint_melaine(q):
    """The abbey church: a square porch tower, an octagon, a copper dome and the gilded Virgin."""
    q.block(0,24.,8.,14.,36.,16.,'Granit')
    for s in (-1,1):
        q.face([(s*8.,24.-s*18.6,15.6),(s*8.,24.+s*18.6,15.6),(0,24.+s*18.6,23.),(0,24.-s*18.6,23.)],'Ardoise')
    q.face([(-7.6,5.9,15.8),(7.6,5.9,15.8),(0,5.9,22.6)],'Granit')
    q.block(0,0,12.,12.4,12.4,24.,'Granit clair')
    q.block(0,0,24.2,13.8,13.8,1.,'Tuffeau')
    arch(q,0,-6.3,1.,4.6,9.,2.3,'reveal',6)
    lathe(q,0,0,[(24.,5.9),(35.,5.7),(35.2,6.8),(36.4,6.8)],'Tuffeau',8,pi/8)
    for k in range(8):
        arch(Cadre(q,0,0,0,k*pi/4),0,-5.5,26.,2.2,7.,1.1,'Baie',5)
    lathe(q,0,0,[(36.4,6.2),(39.6,5.7),(42.2,4.2),(43.8,2.2),(44.,1.9),(47.6,1.8),(47.8,2.5),(49.4,1.2),(50.,.9)],'Cuivre',16)
    lathe(q,0,0,[(50.,1.),(52.6,1.2),(54.6,.8),(55.6,.75),(56.4,.1)],'Or',8)


def horloge(q):
    """The round clock tower of the city hall between its two curved wings."""
    for s in (-1,1):
        g = Cadre(q,s*20.,3.,0.,-s*.25)
        g.block(0,0,8.5,27.,12.,17.,'Tuffeau')
        toit(g,27.,12.,17.4,5.6)
        for i in range(6):
            for z in (2.,9.4):
                plat(g,(i-2.5)*4.3,-6.1,z,2.,5.,'honey' if (i+int(z))%3 == 0 else 'smoke')
    lathe(q,0,0,[(0.,8.4),(17.,8.2),(17.6,9.),(18.4,9.),(18.4,6.8),(31.,6.6),(31.4,7.8),(32.4,7.8)],'Tuffeau',20)
    for i in range(8):
        a = i*pi/4+pi/8
        for e in (-.13,.13):
            q.vertical(7.3*sin(a+e),-7.3*cos(a+e),18.6,31.2,.62,'Granit clair',n=6)
        arch(Cadre(q,0,0,0,i*pi/4),0,-6.75,20.,2.6,8.,1.3,'Baie',6)
    lathe(q,0,0,[(32.4,6.),(34.6,6.2),(37.6,6.4),(40.4,5.2),(42.4,3.),(43.6,2.2),(47.4,2.1),(47.8,2.8),(49.6,1.9),(51.6,.5),(55.,.08)],'Ardoise bleue',20)
    q.face([(2.1*cos(2*pi*i/14),-6.7,36.4+2.1*sin(2*pi*i/14)) for i in range(14)],'Tuffeau')
    trait(q,-6.8,(0.,36.2),(0.,38.1),.34,'Fer')
    trait(q,-6.8,(-.1,36.3),(1.2,37.),.34,'Fer')


def saint_aubin(q):
    """The new church of Notre-Dame-de-Bonne-Nouvelle, whose two towers never got their spires."""
    q.block(0,12.,11.,16.,36.,22.,'Granit clair')
    for s in (-1,1):
        q.face([(s*9.,12.-s*18.6,21.6),(s*9.,12.+s*18.6,21.6),(0,12.+s*18.6,32.),(0,12.-s*18.6,32.)],'Ardoise')
        q.block(s*11.4,-3.,14.,8.4,8.4,28.,'Granit clair')
        q.block(s*11.4,-3.,28.2,9.4,9.4,.9,'Tuffeau')
        ogive(q,s*11.4,-7.3,14.,3.,10.,'reveal',4)
        lathe(q,s*11.4,-3.,[(28.6,6.4),(32.,.2)],'Ardoise',4,pi/4)
    q.face([(-8.4,-6.05,21.8),(8.4,-6.05,21.8),(0,-6.05,31.4)],'Granit clair')
    ogive(q,0,-6.1,8.,8.,16.,'smoke',5)


en_ville('Parlement de Bretagne',parlement,-5.3,.443,.9,-.62,hausse=1.5,flood=.3)
x, d = ville.spot(-5.3,.443)
ville.reserve(x+1.,d-8.6,12.,8.,0.)       # the square in front keeps its walls in sight
en_ville('Basilique Saint-Melaine',saint_melaine,-9.4,.434,1.3,.3)
en_ville('Basilique Saint-Germain',saint_germain,-.7,.436,1.15,.5,hausse=.9)
en_ville('Hôtel de Ville',horloge,1.75,.448,1.1,.1)
en_ville('Basilique Saint-Aubin',saint_aubin,-15.8,.446,1.05,.25,hausse=1.2)
for name,h,w,l,u,top,style,tone in (('Tour de l’Éperon',6.6,1.5,.9,17.6,.434,'ribbon','d9d3c8'),):
    ville.put(bd.skyscraper(h,w,l,style=style,tone=tone),*ville.spot(u,top),.3,name=name)
ville.put(bd.church(5.6,1,wall='stone',roof='slate',cap='slate',head='spire'),*ville.spot(10.6,.436),.5,name='Notre-Dame',flood=.25)
ville.put(bd.church(5.2,1,wall='stone',roof='slate',cap='slate',head='needle'),*ville.spot(-20.,.434),.5,name='Saint-Étienne',flood=.25)
thabor = [ville.spot(u,top) for u,top in ((-10.8,.437),(-8.6,.4335),(-6.4,.431))]


def quartier(x, d):
    if min(hypot(x-a,.8*(d-b)) for a,b in thabor) < 7.5:
        return 'park'
    return 'old' if d < 32. and ville.rng.random() < .6 else 'quarter' if d < 72. else 'villas'


ville.fill(quartier,walls=('efe6d2','e6d6b8','dcd2c0','f3ecdf','cfc4b4','d9bd97'),roofs=('5b6675','66748a','4c5563','6b7280','62606f'),
           roof=('mansard','gable','hip'),lamps=0,lit=.32,squares=0.,where=lambda x,d: d > 15.6,apron=.5)
ville.stats()


group('15  •  Bocage')
bd.air(day='a3c0e2',evening='a9a0c6')
bocage = bd.plain('Bocage',35,near=94.,far=176.,level=ville.base(94.)-.05,top=.392,haze=(.14,.34),paint=60.,shrink=.4,cell=(8.,5.4),
                  woods=.2,villages=.1,fill=False)
for i,(u,top) in enumerate(((-21.,.401),(-16.4,.409),(-12.2,.399),(-7.2,.4),(-3.4,.397),(-.9,.403),(10.2,.401),(13.4,.408),(16.,.398),(20.6,.403))):
    bocage.put(bd.church(3.3,wall='stone',roof='slate',cap='slate',head=('needle','spire')[i%2]),*bocage.spot(u,top),.5+.13*i,name=f'Clocher {i}',flood=.2)


def pays(x, d):
    genre = bocage.farmland(x,d)
    return 'villas' if genre == 'village' else genre


bocage.fill(pays,paving='93905a',lamps=0,glow=.12,roofs=('5b6675','66748a','4c5563'),walls=('efe6d2','e6d6b8','f3ecdf'))
bd.hills('Coteaux',[(-34,.3),(-22,.55),(-12,.42),(-4,.66),(4,.4),(13,.6),(22,.4),(34,.5)],d=152.,foot=.4,haze=.14,seed=4,detail=.6)
bd.hills('Forêt de Rennes',[(-34,1.),(-26,1.15),(-19,1.2),(-12,1.1),(-6,.9),(-1,.6),(5,.25),(12,.05),(34,0.)],d=178.,foot=.3925,
         haze=.2,seed=9,detail=.6,woods=('26402f','35553a'))
bd.hills('Horizon',[(-34,.8),(-10,1.15),(2,1.3),(12,1.05),(22,1.25),(34,.9)],d=200.,foot=.391,haze=.56,seed=12,detail=.5)


group('16  •  Écluse et péniches')
p = city_parts()
e = Cadre(p,*rivage(1.6,0.),quai,cap)
for plan in ([(-4.8,-3.35),(4.8,-3.35),(3.8,.55),(-3.8,.55)],[(-3.8,1.85),(3.8,1.85),(4.8,3.1),(-4.8,3.1)]):
    rings(e,[[(u,v,z) for u,v in plan] for z in (-1.2,.05)],'Dalles')
e.face([(-4.1,-3.1,.06),(4.1,-3.1,.06),(3.5,-.75,.06),(-3.5,-.75,.06)],'Pelouse')
e.face([(-3.6,-1.9,.07),(3.6,-1.9,.07),(3.5,-1.5,.07),(-3.5,-1.5,.07)],'Sable')
for v in (.44,1.96):
    e.block(0,v,.06,7.6,.24,.09,'Granit clair')
for u0 in (-2.6,2.6):
    for s in (-1,1):                      # mitre gates with their white balance beams
        (a,k), (g,m) = (u0,1.2+.65*s), (u0-.3,1.2)
        f = Cadre(e,(a+g)/2,(k+m)/2,0.,atan2(m-k,g-a))
        L = hypot(g-a,m-k)
        f.block(0,0,-.42,L,.08,1.1,'Bois vert')
        f.block(-.75,0,.21,L+1.5,.12,.12,'Enduit blanc')
        f.block(-1.62,0,.21,.3,.17,.17,'Bois brun')
        for i in range(4):
            f.vertical(-.3+.2*i,.1,.13,.42,.012,'Fer',n=4)
        f.block(0,.1,.42,.7,.02,.02,'Fer')
        e.vertical(u0+.5,1.2+1.0*s,.05,.36,.03,'Fonte',.022,6)
for u in (-3.3,-1.2,1.1,3.3):
    for v in (.3,2.12):
        e.vertical(u,v,.05,.19,.045,'Fonte',.06,8)
x, d, _ = e.point(-1.1,-2.35)
maison(p,x,d,1.75,1.15,1,cap,mur='Enduit blanc',toit='Ardoise bleue',lucarnes=2,souches=2,soin=2,volet='3f6f95',z=quai+.06,s=.56,raide=.72)
p.draw('Écluse du Mail',0,0,0)


def peniche(p, s, o, sens, z, teinte, liston, cabine, L=5., w=.87, seed=0):
    """A barge turned houseboat, with a wheelhouse aft and a garden on the roof."""
    r = Random(seed)
    x, d = rivage(s,o)
    q = Cadre(p,x,d,z,.29+.06*cos(.13*s+.6)+(pi if sens < 0 else 0.))
    a = L/2
    plan = [(-a,-.26),(-a+.22,-.46),(-a+.6,-.5),(a-.9,-.5),(a-.35,-.36),(a-.06,-.12),(a-.06,.12),(a-.35,.36),(a-.9,.5),(-a+.6,.5),(-a+.22,.46),(-a,.26)]
    for z0,z1,k0,k1,m in ((-.1,.15,.93,1.,teinte),(.15,.23,1.03,1.03,liston)):
        rings(q,[[(u*k,v*w*k,h) for u,v in plan] for h,k in ((z0,k0),(z1,k1))],m)
    q.face([(u*.95,v*w*.88,.235) for u,v in plan],'Bois')
    q.block(.32,0,.35,.56*L,.7*w,.25,cabine)
    q.block(.32,0,.49,.58*L,.78*w,.03,'Zinc')
    for t in (0.,pi):                     # portholes on both sides
        f = Cadre(q,.32,0,0,t)
        for i in range(7):
            plat(f,(i-3)*.075*L,-.35*w-.008,.29,.2,.13,r.choice(('amber','honey','cool','smoke','honey')))
    q.block(-.36*L,0,.47,.58,.72*w,.48,cabine)
    for t in range(4):
        f = Cadre(q,-.36*L,0,0,t*pi/2)
        plat(f,0,-(.29 if t%2 else .36*w)-.008,.5,.42,.15,'honey' if t%2 else 'cool')
    q.block(-.36*L,0,.72,.72,.86*w,.035,liston)
    for i in range(6):                    # tubs on the roof
        u = .32+r.uniform(-.25,.25)*L
        v = r.choice((-.2,.2,.1))*w
        q.block(u,v,.54,.16,.12,.08,r.choice(('b5694a','8a7f6c')))
        lathe(q,u,v,[(.57,.05),(.66,.09),(.74,.02)],r.choice(('5d7f3c','6f9148','86a052')),6)
    q.vertical(a-.32,0,.23,.7,.012,'Enduit blanc',n=4)
    q.tube((a-.2,-.1,.24),(a-.2,-.1,.3),.05,'Fer',n=6)


def vedette(p, s, o, sens, z, teinte, L=1.9):
    """A small motor cruiser."""
    x, d = rivage(s,o)
    q = Cadre(p,x,d,z,.29+.06*cos(.13*s+.6)+(pi if sens < 0 else 0.))
    a = L/2
    plan = [(-a,-.24),(.2*a,-.27),(.7*a,-.17),(a,0),(.7*a,.17),(.2*a,.27),(-a,.24)]
    rings(q,[[(u*k,v*k,h) for u,v in plan] for h,k in ((-.06,.88),(.13,1.))],teinte)
    rings(q,[[(u*k,v*k,h) for u,v in plan] for h,k in ((.13,1.03),(.17,1.03))],'Enduit blanc')
    q.block(-.05*L,0,.27,.4*L,.36,.2,'Enduit blanc')
    for t in (0.,pi):
        plat(Cadre(q,-.05*L,0,0,t),0,-.187,.26,.34*L,.09,'smoke')
    q.block(-.05*L,0,.38,.46*L,.42,.025,teinte)


p = city_parts()
for k,args in enumerate(((-7.4,2.42,-1,amont,'2f4d63','d9b45a','Enduit blanc'), (-13.3,2.42,1,amont,'7a2f2a','Enduit blanc','Enduit crème'),
                         (-18.9,2.42,-1,amont,'33513f','c9503a','Enduit blanc'), (-24.6,2.42,1,amont,'2b2f33','5d86a5','Enduit sable'),
                         (-10.6,-2.4,1,amont,'3c3f45','Enduit blanc','5d86a5'), (12.,2.42,1,aval,'35566e','Enduit blanc','Enduit crème'),
                         (20.2,2.42,-1,aval,'6d2f33','d9b45a','Enduit blanc'), (18.6,-2.4,1,aval,'2f4d43','Enduit blanc','c9803f'))):
    peniche(p,*args,seed=k)
for args in ((-3.4,2.55,1,amont,'2f6f9a'),(-16.2,-2.5,-1,amont,'b8402f'),(7.4,2.55,-1,aval,'b8402f'),(8.6,-2.45,1,aval,'2f6f9a'),(25.4,2.5,1,aval,'33513f')):
    vedette(p,*args)
vedette(p,1.9,1.2,-1,amont,'2b5f86',2.4)  # waiting in the lock
p.draw('Péniches',0,0,0)

# A stone bridge carries the street from the lower square over to the promenade.
pont = 10.6
p = city_parts()
f = Cadre(p,*rivage(pont,0.),quai,cap+pi/2)            # u runs across the canal, away from the viewer
large, portee = .95, 3.35


def dos(u):
    return .1+.42*max(0.,1-(u/4.4)**2)


for s in (-1,1):
    g = 14
    for i in range(g):
        a, b_ = -portee+2*portee*i/g, -portee+2*portee*(i+1)/g
        bas = [max(-1.,-.92+1.02*sqrt(max(0.,1-(t/2.7)**2))) if abs(t) < 2.7 else -1. for t in (a,b_)]
        v = [(a,s*large,bas[0]),(b_,s*large,bas[1]),(b_,s*large,dos(b_)+.02),(a,s*large,dos(a)+.02)]
        f.face(v if s < 0 else v[::-1],'Rempart')
        f.face([(a,.9*large,bas[0]),(a,-.9*large,bas[0]),(b_,-.9*large,bas[1]),(b_,.9*large,bas[1])],'Granit sombre')
    for i in range(22):
        a, b_ = -4.4+.4*i, -4.+.4*i
        f.tube((a,s*large,dos(a)+.1),(b_,s*large,dos(b_)+.1),.075,'Granit clair',n=4)
        f.tube((a,s*large,dos(a)+.32),(b_,s*large,dos(b_)+.32),.016,'Fonte',n=4)
        f.vertical(a,s*large,dos(a)+.1,dos(a)+.33,.012,'Fonte',n=4)
for i in range(22):
    a, b_ = -4.4+.4*i, -4.+.4*i
    f.face([(a,-large,dos(a)),(b_,-large,dos(b_)),(b_,large,dos(b_)),(a,large,dos(a))],'Dalles')
    f.face([(a,-.55,dos(a)+.012),(b_,-.55,dos(b_)+.012),(b_,.55,dos(b_)+.012),(a,.55,dos(a)+.012)],'Asphalte')
p.draw('Pont du canal',0,0,0)


group('17  •  Arbres')
crowns = Batch([foliage('Feuillage '+h,h) for h in
                ('2f4a2c','3f6235','56803b','749847','98ae50','4d7049','7f9f58','a6b768','c5c97b','38603c','5b8540','d8556a','edc04f','f1e3e0','a26bb0')])
twigs, wood = city_parts(), Random(3501)
tilleul, marronnier, platane, saule, peuplier = (0,1,2,3), (0,1,10,3), (5,1,6,7), (5,6,7,8), (9,1,10,4)


def rameau(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            k = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*r*leaf
            w = (k-q).cross(up).normalized()*r*leaf*wood.uniform(.1,.17)
            m = q.lerp(k,.6)+up*.05*r*leaf
            crowns.face([q,m-w,k,m+w],wood.choice(shade[1:] if u > -.1 else shade[:2]))


def arbre(x, d, z, h, large=1., shade=tilleul, sprigs=17, n=8, leaf=1.):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+wood.uniform(-.2,.2)
        w = large*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/sprigs)**.36
        rameau(xyz(*c),k*large,k,shade,n,leaf)
    span.finish()


def fini():
    global twigs
    twigs.draw('Crown clusters • Rameaux',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


def planter(x, d, h, **look):
    """A tree where there is room for its crown."""
    if plots.fits(x,d,.42*h,.42*h):
        arbre(x,d,sol(x,d),h,**look)
        plots.reserve(x,d,.5*h,.5*h)


def buisson(x, d, z, r, shade=tilleul):
    span = TreeSpan(x,d,z,crowns,twigs)
    for i in range(3):
        a = 2.1*i+x
        rameau(xyz(x+.45*r*cos(a),d+.45*r*sin(a),z+.45*r),.75*r,.7*r,shade,10,.62)
    span.finish()


def massif(x, d, z, r, tons=(11,12,13,14)):
    """A clump of summer flowers."""
    span = TreeSpan(x,d,z,crowns,twigs)
    rameau(xyz(x,d,z+.06),r,.12,(1,2),6)
    for i in range(7):
        a, t = 2.4*i, r*sqrt((i+.5)/7)
        rameau(xyz(x+t*cos(a),d+t*sin(a),z+.17),.09,.05,(wood.choice(tons),)*2,2)
    span.finish()


pas_japonais = [q for k in ('Diagonale','Diagonale est') for q in allees[k][0]]


def libre(x, d, marge):
    return min(hypot(x-a,d-b_) for a,b_ in pas_japonais) > marge


# The promenade: two double rows of planes, open in the middle for the lock.
for rang_,o in enumerate((-rive-5.7,-rive-9.1,-rive-12.4,-rive-15.6,-rive-18.8)):
    x = -30.+1.3*(rang_%2)
    while x < 26.:
        u, v = x+wood.uniform(-.25,.25), canal(x,o)+wood.uniform(-.25,.25)
        if v > -62. and libre(u,v,1.35) and not (-8. < x < 12. and rang_ < 2) and not (-3.6 < x < 7. and rang_ < 3):
            planter(u,v,wood.uniform(2.7,3.3),large=1.12,shade=(platane,platane,marronnier)[int(3*wood.random())],sprigs=19,n=9)
        x += 2.9
# Trees along the far quay and round the lower square.
for x in (-26.8,-23.6,-20.4,-14.7,-11.7,-5.,-2.2,3.4,5.8,13.6,16.4,19.4,22.4,25.4):
    planter(x,canal(x,rive+.72),wood.uniform(1.35,1.6),shade=tilleul,sprigs=13)
for t,n in ((-22.4,-5.2),(-23.6,-2.4),(-24.4,.8),(-23.4,3.6),(-22.,6.4),(-20.8,8.7),(-18.2,8.8),
            (-15.6,8.8),(-13.,8.9),(-10.6,8.9),(-25.6,-.4),(-26.,2.4),(-25.4,5.4),(-20.8,-7.9)):
    planter(*place(t,n),wood.uniform(1.7,2.1),shade=(tilleul,platane)[int(2*wood.random())],large=1.05)
for t in (-19.4,-17.,-14.7,-12.3,-10.1,-7.7,-5.4,-3.,-.8):
    planter(*place(t,-10.5),wood.uniform(1.4,1.7),shade=tilleul,sprigs=14)
for u,v,h in ((-2.6,.7,1.7),(-.9,-.6,1.5),(1.,.6,1.6),(2.7,-.5,1.7),(2.4,.9,1.4),(-1.9,-.9,1.3)):
    planter(*jardin.point(u,v)[:2],h,shade=(marronnier,tilleul,platane)[int(3*wood.random())],sprigs=14)
for x,d,h in ((12.2,-24.4,1.6),(12.4,-21.2,1.7),(10.1,-23.6,1.5),(12.6,-18.2,1.5)):
    planter(x,d,h,shade=(tilleul,platane)[int(2*wood.random())],sprigs=14)
# The garden below the town wall.
for x,d,h in ((9.6,.4,1.5),(10.6,-1.8,1.7),(11.3,-4.2,1.6),(12.4,-6.4,1.4),(8.9,-1.4,1.2),(9.9,-4.,1.3),(11.2,-7.2,1.5),(4.9,3.4,1.3)):
    planter(x,d,h,shade=(marronnier,tilleul,saule)[int(3*wood.random())])
# Yards.
for coins in cours:
    (a,b_),(c,g),(m,n),(o,t) = coins
    for _ in range(max(2,round(hypot(c-a,g-b_)*.45))):
        for essai in range(8):
            i, j = wood.uniform(.22,.78), wood.uniform(.3,.7)
            x = (1-j)*((1-i)*a+i*c)+j*((1-i)*o+i*m)
            d = (1-j)*((1-i)*b_+i*g)+j*((1-i)*t+i*n)
            h = wood.uniform(1.5,2.3)
            if plots.fits(x,d,.5*h,.5*h):
                planter(x,d,h,shade=(tilleul,marronnier,platane,peuplier)[int(4*wood.random())],sprigs=12)
                break
for x,d,r in ((-3.1,-42.2,.34),(-3.9,-42.9,.3),(5.6,-40.6,.34),(6.4,-41.1,.3),(-9.6,-46.7,.4),(9.4,-43.4,.4),(12.6,-42.4,.36),(-14.4,-48.6,.42),(16.,-41.6,.4)):
    buisson(x,d,quai-.03,r,(saule,tilleul)[int(2*wood.random())])
# Flower beds along the walks, a round one where they meet, and the lock-keeper's garden.
for k in ('Diagonale','Diagonale est'):
    points = allees[k][0]
    for (a,b_),(c,g) in list(zip(points,points[1:]))[5::3]:
        t = atan2(g-b_,c-a)
        for s in (-1,1):
            massif((a+c)/2-s*.95*sin(t),(b_+g)/2+s*.95*cos(t),quai,wood.uniform(.2,.27))
for i in range(13):
    a, t = 2.4*i, .95*sqrt((i+.5)/13)
    massif(-6.6+t*cos(a),-45.2+t*sin(a),quai+.02,.24,(11,12) if t > .6 else (13,14))
for u in (-3.7,-3.1,-2.5,.3,.9,1.5,2.1,2.7,3.3):
    massif(*e.point(u,-2.95)[:2],quai+.05,.2,(11,14,13))
for u in (-2.6,-1.7,-.8,.8,1.7,2.6):
    massif(*jardin.point(u,-1.)[:2],jardin.at[2]+.03,.2)
fini()


group('18  •  Marché')
r = Random(1622)                          # the market has been held here since then
tons = 'b8402f','3f7a4d','d99a35','3f6c93','b8402f','5c8f4e','c8693a','2f6b7a'
fruits = 'c8402f','e0a53a','6d8f3f','d98a45','8a3f62','e9d9a4','4f7a3d','d65f4a','f0e2b8','7a4a2c'
fleurs = 'e06a86','f0c14b','f4ece4','b06fc0','e8894a','d8405a'


def etal(p, t, n, turn, genre, z=None):
    """A market stall. genre: raye (striped awning), tente (plain canopy), fleurs (flowers), parasol or camion (a van)."""
    x, d = place(t,n)
    q = Cadre(p,x,d,(sol(x,d) if z is None else z)+.015,pente+turn)
    ton = r.choice(tons)
    if genre == 'camion':
        q.block(0,.1,.32,1.05,.44,.46,'Enduit blanc')
        q.block(.66,.1,.24,.3,.42,.32,'Enduit blanc')
        plat(Cadre(q,.82,.1,0,pi/2),0,-.0,.24,.34,.13,'smoke')
        for u in (-.32,.6):
            for s in (-1,1):
                q.tube((u,.1+.23*s,.09),(u,.1+.17*s,.09),.09,'Fer',n=8)
        plat(q,-.08,-.13,.3,.74,.2,'honey')
        q.face([(-.48,-.42,.5),(.32,-.42,.5),(.32,-.12,.58),(-.48,-.12,.58)],ton)
        return
    q.block(0,0,.075,.56,.3,.15,r.choice(('Bois','Toile','Bois')))
    if genre == 'fleurs':
        for i in range(10):
            u, v = -.24+.12*(i%5), -.22+.13*(i//5)
            lathe(q,u,v,[(.12+.06*(i//5),.04),(.2+.06*(i//5),.065),(.25+.06*(i//5),.02)],r.choice(fleurs),5)
    else:
        for i in range(5):
            q.block(-.22+.11*i,-.05+.03*(i%2),.165,.095,.17,.035,r.choice(fruits))
    if genre == 'parasol':
        q.vertical(0,.1,0.,.56,.012,'Bois',n=4)
        lathe(q,0,.1,[(.42,.42),(.45,.42),(.56,.03)],ton,8)
        return
    for s in (-1,1):
        for v,h in ((-.2,.4),(.2,.48)):
            q.vertical(s*.28,v,0.,h,.01,'Fer',n=4)
    if genre == 'tente':
        m = r.choice(('Toile','Toile','Enduit blanc',ton))
        rings(q,[[(u*a,v*b,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,a,b in ((.4,.33,.27),(.45,.33,.27),(.62,.03,.03))],m)
    else:
        for i in range(6):
            a, b, m = -.33+.11*i, -.22+.11*i, ton if i%2 == 0 else 'Toile'
            q.face([(a,-.34,.38),(b,-.34,.38),(b,.24,.5),(a,.24,.5)],m)
            q.face([(a,-.34,.33),(b,-.34,.33),(b,-.34,.38),(a,-.34,.38)],m)


p, passage = city_parts(), []
for k,n in enumerate((-6.9,-5.5,-4.,-2.6,-1.1,.3,1.8,3.2,4.7,6.1)):       # rows down the lower square
    t = -10.3-.12*k%1.
    while t > (-23.4 if k < 5 else -21.4):
        x, d = place(t,n)
        if r.random() < .93 and not -16.4 < t < -15.2 and plots.fits(x,d,.5,.4,pente):
            genre = r.choice(('raye','raye','raye','tente','tente','parasol')) if t > -19.8 else r.choice(('camion','tente','raye'))
            etal(p,t,n,(pi/2 if k%2 else -pi/2)+r.uniform(-.05,.05),genre)
        t -= r.uniform(.68,.8) if t > -19.8 else 1.35
    passage += [(t_,n+(.75 if k%2 else -.72)) for t_ in (-11.3,-12.7,-14.1,-15.8,-17.4,-18.8)]
for n,cote in ((-4.35,-pi/2),(-6.65,pi/2)):                               # the lane north of the halls, flowers at its upper end
    t = -9.6
    while t < 11.4:
        x, d = place(t,n)
        if r.random() < .94 and plots.fits(x,d,.42,.36,pente):
            etal(p,t,n,cote+pi+r.uniform(-.05,.05),'fleurs' if t > 5.5 or r.random() < .1 else r.choice(('raye','raye','tente')))
        t += r.uniform(.7,.84)
passage += [(-9.+.75*i,-5.5+.5*sin(2.1*i)) for i in range(28)]
passage += [(-22.6+1.1*(i%3),-6.5+1.15*i) for i in range(13)]
for t,n,genre in ((-9.,-2.,'fleurs'),(-9.,-2.8,'fleurs'),(-9.,2.4,'fleurs'),(-9.,3.2,'raye'),
                  (-5.4,5.6,'raye'),(-6.3,5.6,'raye'),(-7.2,5.7,'tente'),(-4.5,5.6,'fleurs'),(-3.6,5.6,'raye')):
    etal(p,t,n,0. if t < -8.5 else -pi/2,genre)
p.draw('Étals',0,0,0)

# Café tables in front of the timber houses and below the gate.
p = city_parts()


def table(p, x, d, ton=None):
    z = sol(x,d)+.015
    lathe(p,x,d,[(z,.05),(z+.02,.02),(z+.13,.02),(z+.135,.09),(z+.15,.09)],'Fonte',8)
    for i in range(3):
        a = 2.1*i+3.*x
        p.block(x+.15*cos(a),d+.15*sin(a),z+.045,.06,.06,.09,'Bois')
    if ton:
        p.vertical(x,d,z,z+.5,.01,'Bois',n=4)
        lathe(p,x,d,[(z+.4,.3),(z+.42,.3),(z+.52,.02)],ton,8)


for i in range(17):
    x, d = place(11.6+.18*(i%2),-7.+.86*i)
    table(p,x,d,('Toile','b8402f',None,'Toile')[i%4])
for t,n in ((-3.2,5.2),(-2.6,5.6),(-3.6,5.9),(-2.2,5.1),(-1.4,5.4),(-.8,5.8),(.6,5.6),(1.4,5.4),(2.4,5.7),(3.4,5.5),(4.4,5.7),(5.6,5.5)):
    table(p,*place(t,n),('Toile','34608a','Toile',None)[int(4*r.random())])
for i in range(14):                       # a summer café beside the towpath
    x, d = -7.4+.62*(i%7)+.2*(i//7), -43.75+.3*(i%7)*.62+.75*(i//7)
    table(p,x,d,('Toile','c9483a','Toile','2f6b7a')[i%4])
p.draw('Terrasses',0,0,0)


def voiture(p, x, d, turn, ton):
    q = Cadre(p,x,d,sol(x,d)+.03,turn)
    q.block(0,0,.12,.8,.34,.13,ton)
    rings(q,[[(u*a-.04,v*b,h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,a,b in ((.18,.28,.155),(.285,.19,.135))],'smoke')
    q.block(-.04,0,.29,.38,.27,.016,ton)
    for u in (-.25,.25):
        q.tube((u,-.175,.065),(u,.175,.065),.065,'Fer',n=8)


# Parked cars along the streets.
p = city_parts()
laques = 'e9e6df','2f3b4a','8c2f2c','a9b0b5','3f5d73','d8d3c6','5a5f63','c9a24a'
for k,points in enumerate([*ruelles,rue_quai]):
    voie = le_long(points)
    s = .9
    while s < voie.longueur-.6:
        x, d, t = voie(s)
        o = (.34 if k < len(ruelles) else .58)*(1 if r.random() < .5 else -1)
        if r.random() < .55 and abs(x-pont) > 1.6 and plots.fits(x-o*sin(t),d+o*cos(t),.8,.3,t):
            voiture(p,x-o*sin(t),d+o*cos(t),t+(pi if r.random() < .5 else 0.),r.choice(laques))
        s += r.uniform(.95,1.5)
for i in range(12):                        # a short row beside the market
    if r.random() < .85:
        voiture(p,13.55+.04*i,-25.+.64*i,r.choice((0.,pi)),r.choice(laques))
p.draw('Voitures',0,0,0)


group('19  •  Passants et lumières')
habits = 'c9483a','3f6c93','e6dcc8','4f7a4d','d9a441','6b4a63','2f3e50','b98a5a','8fa9b8','e9e4da','7a3b3b','d07f4a'


def gens(points, nombre=(1,2,2,3), dessus=.015):
    """Small groups of people at these points on the ground."""
    return [(x,d,sol(x,d)+dessus,r.choice(nombre)) for x,d in points]


def au_hasard(n, t0, t1, n0, n1):
    return [place(r.uniform(t0,t1),r.uniform(n0,n1)) for _ in range(n)]


strollers('Marché • clients',1,gens([place(t,n) for t,n in passage],(2,2,3,3,4))
          +gens([place(t+r.uniform(-.4,.4),n+r.uniform(-.25,.25)) for t,n in passage]),habits,.33)
strollers('Place des Lices • passants',2,gens(au_hasard(16,-10.1,-8.8,-4.,5.)+au_hasard(18,-9.,10.,4.2,5.2)+au_hasard(12,10.2,11.2,-7.,7.)
          +[(r.uniform(9.6,12.8),r.uniform(-25.,-17.)) for _ in range(12)]),habits,.33)
strollers('Quais • passants',3,gens([(x,canal(x,rive+r.choice((.45,.9,2.9)))) for x in [-26.+1.9*i+r.uniform(-.5,.5) for i in range(28)]],dessus=.045),habits,.33)
mail = le_long(allees['Mail'][0])
strollers('Mail • promeneurs',4,gens([mail(3.+2.1*i+r.uniform(-.6,.6))[:2] for i in range(30)])
          +gens([q for k in ('Diagonale','Diagonale est') for q in allees[k][0][2::4]])
          +gens([(x,canal(x,-rive-.95)) for x in (-22.,-17.,-12.6,-7.,-5.2,8.,11.,15.,19.)])
          +gens(((-4.4,-41.6),(-3.6,-43.4),(-5.4,-46.4),(2.6,-41.8),(3.4,-42.6),(1.2,-42.4),(9.4,-41.4),(10.8,-44.2),(-9.4,-45.6),
                 (-2.4,-48.2),(5.8,-47.9)),(2,3,3))
          +gens([le_long(points)(1.2+2.3*i)[:2] for points in ruelles for i in range(int(le_long(points).longueur/2.3))],(1,2,2),.03)
          +gens([(1.6+a,-46.+c) for a,c in ((-1.6,.4),(-.9,.9),(.2,-.6),(1.1,.7),(2.1,.1),(2.4,1.))],(1,))
          +gens([e.point(u,v)[:2] for u,v in ((-2.9,-1.7),(1.9,-1.7),(2.9,-.2),(-3.1,-.3),(.4,-.3),(2.6,2.5),(-1.,2.5))],(1,2),.07),habits,.34)
# A boules court on the lawn in front of the lock, benches along the walks.
p = city_parts()
q = Cadre(p,1.9,-45.6,quai,cap)
q.face([(-2.7,-1.1,.02),(2.7,-1.1,.02),(2.7,1.1,.02),(-2.7,1.1,.02)],'Sable')
for u,v,w,l in ((0,-1.14,5.6,.08),(0,1.14,5.6,.08),(-2.74,0,.08,2.2),(2.74,0,.08,2.2)):
    q.block(u,v,.04,w,l,.1,'Bois')
for i in range(9):
    lathe(q,1.1+.3*r.uniform(-1,1),.3+.3*r.uniform(-1,1),[(.02,.01),(.045,.026),(.07,.01)],'Zinc',6)


def banc(p, x, d, turn):
    q = Cadre(p,x,d,sol(x,d)+.015,turn)
    q.block(0,0,.09,.4,.12,.02,'Bois')
    q.block(0,.06,.16,.4,.02,.09,'Bois')
    for s in (-1,1):
        q.block(s*.15,0,.04,.03,.1,.08,'Fonte')


for i in range(22):
    x, d, t = mail(2.+3.1*i)
    s = 1 if i%2 else -1
    banc(p,x-s*1.2*sin(t),d+s*1.2*cos(t),t+(0. if s > 0 else pi))
for x in (-20.,-14.,-7.8,6.9,13.,18.6):
    banc(p,x,canal(x,-rive-1.7),cap+pi)
p.draw('Jeu de boules et bancs',0,0,0)


def lanterne(p, x, d, z, h=.62):
    p.vertical(x,d,z,z+h,.016,'Fonte',.01,6)
    p.vertical(x,d,z,z+.07,.034,'Fonte',.02,6)
    lathe(p,x,d,[(z+h,.02),(z+h+.09,.044),(z+h+.105,.044)],'Verre de lanterne',6)
    lathe(p,x,d,[(z+h+.105,.055),(z+h+.15,.006)],'Fonte',6)


p, lampes = city_parts(), []
for t,n,w in ([(t,n,1.1) for t in (-20.6,-15.8,-9.9) for n in (-7.4,-3.3,1.05,5.4)]+[(t,-5.5,1.) for t in (-6.,-1.6,3.,7.4)]
              +[(10.6,n,1.1) for n in (-5.8,-1.2,3.4,6.9)]+[(t,4.6,.9) for t in (-5.,0.,5.)]):
    lampes.append((*place(t,n),w))
for x in (-24.,-19.2,-14.,-9.,-4.,1.6,7.2,12.4,17.,22.):
    lampes.append((x,canal(x,rive+1.05),1.1))
for x in (-21.,-15.4,-10.2,-6.2,6.4,12.6,17.8):
    lampes.append((x,canal(x,-rive-6.1),1.))
lampes += [(*e.point(u,v)[:2],.8) for u,v in ((-3.2,-.45),(3.2,-.45),(0.,2.5))]
lampes += [(3.4,-24.6,1.1),(8.6,-23.6,1.1),(4.2,-28.4,1.),(9.6,-27.6,1.),(12.2,-19.4,1.),(12.6,-24.6,1.),(-7.6,-28.6,.9),(-8.6,-22.2,.9),
           (-6.2,-17.2,.9),(-12.6,-19.8,.9),(-18.4,-24.6,.9),(-12.2,-10.6,.9),(-9.9,-51.6,1.),(8.4,-48.6,1.),(14.6,-3.6,.9),(17.2,1.6,.9)]
for x,d,w in lampes:
    lanterne(p,x,d,sol(x,d)+.01)
    lamp('Lanterne',xyz(x,d,sol(x,d)+.95),30.*w,.08,'ffc47c')
p.draw('Lanternes',0,0,0)
for halle_ in (basse,haute):              # floodlights on the gables, the gate and the cathedral
    for u in (-11.,11.):
        lamp('Halles • projecteur',xyz(*halle_.point(u,-31.,1.5)),34.,.2,'ffd3a0',xyz(*halle_.point(.35*u,-20.5,9.)))
q = Cadre(city_parts(),*mordelaises,sol(*mordelaises),radians(8.),K)
for u in (-9.,9.):
    lamp('Portes Mordelaises • projecteur',xyz(*q.point(u,-13.,1.)),26.,.2,'ffcf98',xyz(*q.point(.6*u,0.,10.)))
q = Cadre(city_parts(),*saint_pierre,.3,cap_pierre,masse)
for u,v,w,a,b_,c,watt in ((-22.,-16.,26.,-8.,0.,34.,70.),(22.,-16.,26.,8.,0.,34.,70.),(0.,-20.,24.,0.,0.,26.,46.),
                         (-10.6,5.3,43.,-10.6,5.3,60.,5.),(10.6,5.3,43.,10.6,5.3,60.,5.)):
    lamp('Cathédrale • projecteur',xyz(*q.point(u,v,w)),watt,.25,'ffd9ac',xyz(*q.point(a,b_,c)))
lamp('Tour Duchesne • projecteur',xyz(12.2,-10.4,0.),18.,.15,'ffcf98',xyz(*duchesne,1.6))

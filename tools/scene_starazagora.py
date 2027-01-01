"""Stara Zagora. Opera in the Roman theatre of Augusta Traiana, behind it the straight avenues of the city of the lime trees.

The camera looks south, 175 degrees, so the evening sun stands on the right. True order from left to right: power stations of the
Maritsa basin (140, moved in), opera house (170), monument of 1877 (240, on its hill, moved in and nearer). Drawn from memory
without pictures or notes. The theatre closes the west side of its forum and opens to the east. Here it is turned towards the viewer,
as the benches would otherwise show their backs. The city is laid out in one forced perspective: every avenue is a straight line in the
picture and ends in one vanishing point on the plain, and the houses shrink at the same rate. The fields of the plain follow the same lines.
Invented: the set on the stage, the place of the gateway, the details of opera house, church, mosque and monument.
"""
from math import asin, atan2, cos, exp, hypot, log, pi, radians, sin, sqrt
from random import Random

import numpy as np

from hillside import aim_camera

NAKLON, RAZST, CEL = 24.5, 190., 12.
aim_camera(xyz(0.,-RAZST*cos(radians(NAKLON)),CEL+RAZST*sin(radians(NAKLON))),NAKLON,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,CEL))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_paving, city_parts
from civic import archivolt, frieze, lathe, polygon, rings
from hillside import Batch, TreeSpan, color, foliage, material, up

zar = Random(1877)
lente = bd.Lens()
tau = 2*pi

# --- Stone, plaster, cloth ---------------------------------------------------------------------------------------------
for name,tone,shade in (
        ('Мрамор','f3eee2','dcd3c2'), ('Мрамор топъл','ece2cf','d3c5ab'), ('Мрамор сив','dfdacf','c2bbad'), ('Мрамор стар','d8cdb8','b9ab91'),
        ('Варовик','d9cbb0','b9a785'), ('Бетон','e9e2d4','cfc6b4'), ('Гранит','a9a49a','857f75'),
        ('Мазилка крем','f1dfb8','d9c08d'), ('Мазилка сьомга','e4a688','cb8468'), ('Мазилка праскова','eec3a2','d6a07c'), ('Мазилка сива','cfccc3','b0aca2'),
        ('Мазилка бяла','f4eee0','dcd2bd'), ('Мазилка охра','e6c17a','cda257'), ('Мазилка роза','dd9c8c','c27c6c'), ('Мазилка зелена','c5cdb0','a5b08c'),
        ('Пясъчна','e3cfa9','c9ae82'), ('Червена ивица','b9573f','934030')):
    surface(name,tone,.78,texture=(shade,(1.9,2.1,2.4),.012))
for name,tone,shade,course in (('Градеж','cdbb99','a08c69',.17), ('Градеж тъмен','b7a583','8c7956',.17)):
    city_bond(surface(name,tone,.86,texture=(shade,(2.7,2.9,3.1),.03)),course=course)
city_bond(surface('Тухла','b9775a',.86,texture=('94583f',(2.4,2.6,3.1),.02)),course=.055)
for name,tone,shade in (('Керемида','c4603f','8f3d28'), ('Керемида светла','d27a52','a2512f'), ('Керемида стара','a9553c','78382a'), ('Керемида тъмна','96482f','6a3022')):
    city_pantiles(name,tone,shade,rib=.1,course=.062)
surface('Ламарина','8e9698',.45,.5,('70787b',(1.,1.,3.),.006))
surface('Олово','8599a9',.42,.38,('657888',(1.6,1.6,2.2),.008))
surface('Фалц','a1b4be',.46,.34)
surface('Мед','6d9f8a',.45,.4,('4b7a68',(2.,2.,2.4),.008))
surface('Дограма','f0e8d8',.6)
surface('Дъски','6a4a35',.62,texture=('4a3223',(9.,.8,1.),.004))
surface('Черно','1f1f23',.6)
surface('Желязо','33353a',.45,.4)
surface('Стомана','9a9da0',.4,.55)
surface('Злато','e8b548',.3,.65,('b57f26',(4.,4.,4.),.004))
surface('Бронз','6f6a58',.42,.5,('4c4a3e',(5.,5.,4.),.01))
surface('Кестен','9a5a34',.4)
surface('Фенер','ffe2a8',.3,glow=5.)
stapka = bd._Graph(surface('Подсветка','ffe0a0',.38,glow=1.))
stapka.set(stapka.bs.inputs['Emission Strength'],
           stapka.daily(dict(day=0.,evening=.65,dawn=1.2,dusk=3.2,night=4.)))
surface('Изида','145162',.6)
surface('Кехлибар','e79735',.56)
surface('Балдахин','991f38',.85)
surface('Прожектор','fff0cf',.3,glow=7.)
surface('Огън','ffb04a',.4,glow=6.)
surface('Нотен лист','fff3d6',.5,glow=1.4)
surface('Асфалт','6d6b6d',.9,texture=('5c5a5d',(1.4,1.4,1.4),.006))
surface('Маркировка','efe9dc',.8)
DREHI = ('f4efe4','c8473a','e9b44c','3f6f9e','f1e8d4','6f9a6a','d9826b','8a5a8c','f6f1e6','2f4d74','e36f4d','a9c4d6','d94f6a','f0d27a','4f8f8a','efe6da')
TAMNO = ('293445','443b3a','4a595f','594236','2c2f38','7a6a55')
KOZHA, KOSA = ('c1845a','ebad87','dca079','b07650','ebb892'), ('3d2a20','2b2320','5a3c28','241d1c','a67c4a','8d8a86','4a3324')
STAKLA = ('cool','cool','smoke','cool','curtain','smoke','honey','cool','cool','amber','honey')


class Rama(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up, all of them times k."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.c, self.s = cos(turn)*k, sin(turn)*k
        self.giro = turn+(into.giro if isinstance(into,Rama) else 0.)

    def tochka(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.tochka(*p) if isinstance(self.into,Rama) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)

    def vidi(self, lim=-.16):
        """Whether a wall that looks towards -v can be seen, with room for the other tabs."""
        x, d, _ = self.tochka(0,0)
        return cos(self.giro)-sin(self.giro)*x/(d+173.) > lim


def lerp(a, b, t):
    return a+(b-a)*t


def quad(q, u, y, z, w, h, m):
    q.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def pervaz(q, u, y, z, w, h, out, m):
    """A ledge on the wall v = y: front, top and underside."""
    a, b = u-w/2, u+w/2
    q.add([(a,y-out,z),(b,y-out,z),(b,y-out,z+h),(a,y-out,z+h),(a,y,z+h),(b,y,z+h),(a,y,z),(b,y,z)],[(0,1,2,3),(3,2,5,4),(6,7,1,0)],m)


def pokriv4(q, u, v, w, l, h, rise, m, over=.1, k=.9):
    """A hipped roof, its ridge along the longer side."""
    a, b = w/2+over, l/2+over
    e, f = (max(.03,a-k*b),.03) if a >= b else (.03,max(.03,b-k*a))
    base = [(u-a,v-b),(u+a,v-b),(u+a,v+b),(u-a,v+b)]
    rings(q,[[(*p,h-.05) for p in base],[(*p,h) for p in base],[(u-e,v-f,h+rise),(u+e,v-f,h+rise),(u+e,v+f,h+rise),(u-e,v+f,h+rise)]],m)


def pokriv2(q, u, v, w, l, h, rise, m, stena, over=.08):
    """Two slopes with the ridge along v."""
    a, b, e = w/2+over, l/2+over, h-over*rise/(w/2)
    for s in (-1,1):
        way = [(u+s*a,v-b,e),(u+s*a,v+b,e),(u,v+b,h+rise),(u,v-b,h+rise)]
        q.face(way if s > 0 else way[::-1],m)
    for s in (-1,1):
        way = [(u-w/2,v+s*l/2,h),(u+w/2,v+s*l/2,h),(u,v+s*l/2,h+rise)]
        q.face(way if s < 0 else way[::-1],stena)


# --- The lie of the land -----------------------------------------------------------------------------------------------
# Level as far as the boulevard behind the theatre. From there things shrink with distance, and the ground follows so that
# lines which run away from the viewer stay straight in the picture and meet at VIDIK.
NACH, KRAJ, SVIV, VIDIK, U0 = 14., 70., .0225, .38, .6
K0, V0 = lente.scale(NACH,0.), lente.see(0.,NACH,0.)[1]


def razmer(d):
    """How much smaller things are drawn at this depth than at the boulevard."""
    return exp(-SVIV*max(0.,d-NACH))


_ds, _zs = np.arange(NACH,KRAJ+10.,.25), []
for _d in _ds:
    _z = _zs[-1] if _zs else 0.
    for _ in range(9):
        _z = lente.at(0.,VIDIK+(V0-VIDIK)*razmer(_d)*lente.scale(_d,_z)/K0,_d)[1]
    _zs.append(_z)


def zemya(d):
    return 0. if d <= NACH else float(np.interp(d,_ds,_zs))


def mjasto(u, v):
    """From the even plan of the streets to the real place. The avenue u = 0 leads to the vanishing point."""
    d = NACH+v if v < 0 else NACH+log(1+SVIV*v)/SVIV
    return U0/lente.scale(d,zemya(d))+u*razmer(d), d


def plan(x, d):
    v = d-NACH if d < NACH else (exp(SVIV*(d-NACH))-1)/SVIV
    return (x-U0/lente.scale(d,zemya(d)))/razmer(d), v


# --- The archaeological park ------------------------------------------------------------------------------------------
group('10  •  Античен форум')
X0, D0, FI = -.5, 0., radians(26.)
C1, S1 = cos(FI), sin(FI)


def forum(u, v):
    """From the axes of the forum (u to the right wing of the theatre, v up into its seats) to the scene."""
    return X0+C1*u+S1*v, D0-S1*u+C1*v


def vav_forum(x, d):
    x, d = x-X0, d-D0
    return C1*x-S1*d, S1*x+C1*d


def trevi(name, tone, dark, dry, scale=1.):
    """A lawn: soft patches of three greens."""
    surface(name,tone,.92,texture=(dark,(.42*scale,.42*scale,.42*scale),.02))
    nt = material(name).node_tree
    bs = nt.nodes['Principled BSDF']
    noise, ramp, blend = nt.nodes.new('ShaderNodeTexNoise'), nt.nodes.new('ShaderNodeMapRange'), nt.nodes.new('ShaderNodeMixRGB')
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 2.6*scale, 5.
    nt.links.new(nt.nodes['Texture Coordinate'].outputs['Object'],noise.inputs[0])
    ramp.inputs['From Min'].default_value, ramp.inputs['From Max'].default_value = .5, .72
    nt.links.new(noise.outputs[0],ramp.inputs[0])
    nt.links.new(ramp.outputs[0],blend.inputs[0])
    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,blend.inputs[1])
    blend.inputs[2].default_value = color(dry)
    nt.links.new(blend.outputs[0],bs.inputs['Base Color'])


trevi('Трева','7f9a4a','5c7a36','a7a95e')
trevi('Трева на насипа','8a9d50','678038','b7ae66',1.4)
surface('Чакъл','d8c7a3',.95,texture=('bfa97f',(3.4,3.4,3.4),.02))
for name,tone,shade,w,l in (('Плочи','e6dfd0','c9bfab',1.34,.92), ('Римска улица','cdc2ac','a79a80',.98,.74)):
    city_paving(surface(name,tone,.72,texture=(shade,(.8,.9,1.),.012)),w,l,-FI)
    for n in material(name).node_tree.nodes:
        if n.type == 'TEX_BRICK':                               # grass grows in the joints
            n.inputs['Mortar'].default_value, n.inputs['Mortar Size'].default_value = color('76824a'), .034
            n.inputs['Color2'].default_value = color('cfc6b8')

grid_mesh('Field',40,34,lambda i,j: xyz(-32.+1.6*i,-39.+j*51.7/34,-.05),'Трева')
VOL, ULICA, DOLU = 12.5, (12.9,16.3), -22.6                      # half width of the square, the Roman street, near end of the square
p = {'Плочи':([],[]), 'Римска улица':([],[])}
krai = Random(5)
for i in range(-10,14):
    for j in range(-40,7):
        u, v = 1.34*(i+.5), .92*(j+.5)
        x, d = forum(u,v)
        plosht = abs(u) < VOL and DOLU < v < .5 or hypot(u,v) < 5.6 and v > 0
        ulica = ULICA[0]-.3 < u < ULICA[1] and -37. < v < .9 and d < 12.
        if not (plosht or ulica) or not -38.5 < d < 12.4:
            continue
        rab = min(VOL-abs(u),v-DOLU) if plosht and v < -1 else 9.
        if rab < .9 and krai.random() < .22 or ulica and u > ULICA[1]-1. and krai.random() < .16:
            continue
        vs, fs = p['Римска улица' if ulica else 'Плочи']
        n = len(vs)
        vs += [xyz(*forum(1.34*(i+a),.92*(j+b)),0.) for a,b in ((0,0),(1,0),(1,1),(0,1))]
        fs.append((n,n+1,n+2,n+3))
for m,(vs,fs) in p.items():
    mesh('Open forum',vs,fs,m)


def pateka(points, w):
    """A gravel walk along points of the forum's axes."""
    vs, fs = [], []
    for k,(a,b) in enumerate(points):
        p, q = points[max(0,k-1)], points[min(len(points)-1,k+1)]
        L = hypot(q[0]-p[0],q[1]-p[1])
        n = -(q[1]-p[1])/L, (q[0]-p[0])/L
        vs += [xyz(*forum(a+s*w/2*n[0],b+s*w/2*n[1]),0.) for s in (-1,1)]
        if k:
            fs.append((2*k-2,2*k-1,2*k+1,2*k)[::-1])
    mesh('Gravel',vs,fs,'Чакъл')


ALEI = (((-26.,-24.1),(-16.,-24.2),(-6.,-24.3),(4.,-24.2),(12.6,-24.1)),((16.6,-19.),(22.,-19.4),(28.,-20.6),(36.,-22.4)),((16.6,-3.4),(22.,-3.2),(28.,-3.6),(34.,-5.)),((-13.,-12.),(-18.,-12.4),(-26.,-12.)))
for way,w in zip(ALEI,(1.5,1.4,1.4,1.3)):
    pateka(way,w)


def na_aleja(u, v, w=1.):
    """Whether a point of the forum's axes lies on one of the walks."""
    return any(way[0][0] <= u <= way[-1][0] or way[-1][0] <= u <= way[0][0] for way in ALEI) and any(
        min(a,c) <= u <= max(a,c) and abs(lerp(b,e,(u-a)/(c-a))-v) < w for way in ALEI for (a,b),(c,e) in zip(way,way[1:]))


# --- The theatre --------------------------------------------------------------------------------------------------------
group('11  •  Театър')
R0, STAP, VIS, REDOVE, PODIJ = 4.7, .5, .27, 12, .14
R1 = R0+REDOVE*STAP                                              # behind the last bench
VRAH = PODIJ+VIS*REDOVE
STALBI = [pi*k/6 for k in range(1,6)]
teatar = city_parts()
T = Rama(teatar,X0,D0,0.,-FI)


def pol(r, a, w):
    return r*cos(a), r*sin(a), w


def ivici(q, u0, u1, y, z0, z1, *, s=1, faza=0.):
    """Rubble with bands of brick on the wall v = y, looking towards -v (s = 1) or +v."""
    z, k = -faza, 0
    while z < z1:
        t = z+(.55 if k%2 == 0 else .12)
        a, b = max(z0,z), min(z1,t)
        if b > a+.004:
            way = [(u0,y,a),(u1,y,a),(u1,y,b),(u0,y,b)]
            q.face(way[::s],'Градеж' if k%2 == 0 else 'Тухла')
        z, k = t, k+1


for k in range(REDOVE):                                            # benches of marble blocks, no two of one tone side by side
    r, z = R0+k*STAP, PODIJ+VIS*(k+1)
    n = max(14,round(pi*r/.92))
    last = None
    for i in range(n):
        m = zar.choice([v for v in ('Мрамор','Мрамор топъл','Мрамор сив','Мрамор','Мрамор стар') if v != last])
        last = m
        for e in (0,1):
            a, b = pi*(i+e/2)/n, pi*(i+e/2+.5)/n
            T.face([pol(r-.05,b,z),pol(r-.05,a,z),pol(r+STAP,a,z),pol(r+STAP,b,z)],m)
            T.face([pol(r-.05,a,z-.07),pol(r-.05,b,z-.07),pol(r-.05,b,z),pol(r-.05,a,z)][::-1],m)
            T.face([pol(r,a,z-VIS if k else 0.),pol(r,b,z-VIS if k else 0.),pol(r,b,z-.07),pol(r,a,z-.07)][::-1],'Мрамор стар')
    for a in STALBI:                                               # half steps make the stairs
        f = Rama(T,*pol(r-STAP/2,a,0.)[:2],0.,a-pi/2)
        f.block(0,.12,z-VIS*.75,.58,STAP/2+.02,VIS/2,'Мрамор топъл')
        # A pair of small lamps recessed into brass fittings on the riser.
        for u in (-.21,.21):
            f.block(u,-.022,z-VIS*.75,.119,.022,.08,'Бронз')
            f.face([(u-.046,-.038,z-.23),(u+.046,-.038,z-.23),
                    (u+.046,-.038,z-.173),(u-.046,-.038,z-.173)],'Подсветка')
n = 40
for i in range(n):                                                 # walk and wall round the top
    a, b = pi*i/n, pi*(i+1)/n
    T.face([pol(R1,a,VRAH),pol(R1+.45,a,VRAH),pol(R1+.45,b,VRAH),pol(R1,b,VRAH)],'Мрамор стар')
    for z0,z1,m in ((VRAH,VRAH+.34,'Градеж'),(VRAH+.34,VRAH+.46,'Тухла')):
        T.face([pol(R1+.45,a,z0),pol(R1+.45,b,z0),pol(R1+.45,b,z1),pol(R1+.45,a,z1)][::-1],m)
    T.face([pol(R1+.38,b,VRAH+.56),pol(R1+.38,a,VRAH+.56),pol(R1+.92,a,VRAH+.56),pol(R1+.92,b,VRAH+.56)],'Мрамор топъл')
    T.face([pol(R1+.38,a,VRAH+.46),pol(R1+.38,b,VRAH+.46),pol(R1+.38,b,VRAH+.56),pol(R1+.38,a,VRAH+.56)][::-1],'Мрамор топъл')
    T.face([pol(R1+.92,a,VRAH+.46),pol(R1+.92,b,VRAH+.46),pol(R1+.92,b,VRAH+.56),pol(R1+.92,a,VRAH+.56)],'Мрамор топъл')
    z, k = -.1, 0
    while z < VRAH+.46:                                            # outside
        t = min(VRAH+.46,z+(.55 if k%2 == 0 else .12))
        T.face([pol(R1+.85,a,z),pol(R1+.85,b,z),pol(R1+.85,b,t),pol(R1+.85,a,t)],'Градеж' if k%2 == 0 else 'Тухла')
        z, k = t, k+1
for a in STALBI:
    f = Rama(T,*pol(R1+.65,a,VRAH+.55),a-pi/2)
    lathe(f,0,0,[(0,.19),(.075,.2),(.1,.12),(.28,.09),(.36,.22),(.41,.22)],'Бронз',8)
    lathe(f,0,0,[(.41,.164),(.6,.19),(.7,.12)],'Подсветка',8)
    lathe(f,0,0,[(.7,.2),(.75,.21),(.84,.04),(.93,.01)],'Злато',8)
def silk(u, w):
    return u,-.102+.042*cos(15*u),w


for i in range(6):
    # A gold hem follows the pointed tail of each ceremonial standard.
    a = pi*(i+.5)/6
    f = Rama(T,*pol(R1+.68,a,VRAH+.54),a-pi/2)
    f.vertical(0,0,0,1.41,.033,'Бронз',n=6)
    f.tube((-.44,-.05,1.28),(.44,-.05,1.28),.032,'Злато',n=6)
    for j in range(6):
        x, y = -.36+.12*j, -.24+.12*j
        lo, hi = .22+.84*abs(x), .22+.84*abs(y)
        f.face([silk(x,lo),silk(y,hi),silk(y,hi+.076),silk(x,lo+.076)],'Злато')
        f.face([silk(x,lo+.076),silk(y,hi+.076),silk(y,1.28),silk(x,1.28)],'Балдахин')
    f.face([(0,-.16,.59),(.176,-.16,.86),(0,-.16,1.13),(-.176,-.16,.86)],'Злато')
for s in (-1,1):                                                   # stepped walls at both ends of the half circle
    y0, y1 = -.52, .0
    for k in range(-1,REDOVE+2):
        a, b = R0+k*STAP, R0+(k+1)*STAP
        z = VRAH+.56 if k > REDOVE else min(VRAH+.3,PODIJ+VIS*(k+1)+.3)
        if k == REDOVE+1:
            b = R1+.92
        u0, u1 = (a,b) if s > 0 else (-b,-a)
        ivici(T,u0,u1,y0,-.05,z-.09,faza=.05)
        T.block((u0+u1)/2,(y0+y1)/2-(.03 if k > REDOVE else 0.),z-.045+(.012 if k > REDOVE else .005*(k%2)),u1-u0+.05,y1-y0+(.04 if k > REDOVE else .1),.09,'Мрамор топъл')
        e = u0 if s > 0 else u1
        w = [(e,y0,z-VIS-.4),(e,y1,z-VIS-.4),(e,y1,z-.09),(e,y0,z-.09)]
        T.face(w[::-1] if s > 0 else w,'Градеж')
    e = s*(R1+.85)
    w = [(e,y0,-.1),(e,y1,-.1),(e,y1,VRAH+.47),(e,y0,VRAH+.47)]
    T.face(w if s > 0 else w[::-1],'Градеж')
teatar.draw('Театър • cavea',0,0,0)

# The grassy bank that carries the seats. At the back it is cut off by the wall along the boulevard.
def nasip(i, j):
    a = radians(8.)+radians(164.)*i/40
    out = min(16.4,12.35/max(.05,sin(a-FI)) if a > FI else 99.)
    t = j/7
    r = R1+.8+(max(out,R1+1.)-R1-.8)*t
    z = -.06+2.9*(1-t)**1.35*min(1.,(a-radians(8.))/radians(14.),(radians(172.)-a)/radians(14.))
    x, d = forum(r*cos(a),r*sin(a))
    return xyz(x,min(d,12.4),z)


grid_mesh('Bank',40,7,lambda i,j: nasip(40-i,j),'Трева на насипа')

# --- The audience ------------------------------------------------------------------------------------------------------
def zritel(q, u, v, w, a, h):
    """Someone on a bench, looking along a. h is the height above the seat."""
    c, s = cos(a), sin(a)
    def p(f, g, z):
        return u+c*f-s*g, v+s*f+c*g, w+z
    dreha, dolu, kozha, kosa = zar.choice(DREHI), zar.choice(TAMNO+DREHI[:4]), zar.choice(KOZHA), zar.choice(KOSA)
    n, l = zar.uniform(-.03,.03), .5*h
    t = .62*h
    q.add([p(.05,-.085,0),p(.05,.085,0),p(-.06,.085,0),p(-.06,-.085,0),p(.05,n-.11,t),p(.05,n+.11,t),p(-.05,n+.11,t),p(-.05,n-.11,t)],
          [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],dreha)
    q.add([p(.04,-.085,.075),p(.04,.085,.075),p(l,.085,.07),p(l,-.085,.07),p(l,.075,-.24),p(l,-.075,-.24),p(.04,.085,0),p(.04,-.085,0),p(l-.06,.085,-.0),p(l-.06,-.085,-.0)],
          [(0,3,2,1),(3,5,4,2),(6,1,2,8),(7,9,3,0)],dolu)
    b = t+.02
    q.add([p(.0,n,b),p(.07,n,b+.09),p(0,n+.065,b+.09),p(-.06,n,b+.09),p(0,n-.065,b+.09)],[(0,2,1),(0,3,2),(0,4,3),(0,1,4)],kozha)
    q.add([p(.06,n,b+.1),p(0,n+.07,b+.1),p(-.075,n,b+.08),p(0,n-.07,b+.1),p(-.01,n,b+.21)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],kosa)


publika = city_parts()
P = Rama(publika,X0,D0,0.,-FI)
broi = 0
for k in range(REDOVE):
    r, z = R0+k*STAP+.12, PODIJ+VIS*(k+1)
    n = int(pi*r/.315)
    for i in range(n):
        a = pi*(i+.5+zar.uniform(-.16,.16))/n
        if min(abs(a-b)*r for b in STALBI) < .4 or min(a,pi-a)*r < .3:
            continue
        if zar.random() < .075+.1*(k > 9):
            continue
        P_u, P_v, _ = pol(r+zar.uniform(-.02,.03),a,0.)
        zritel(P,P_u,P_v,z,a+pi+zar.uniform(-.3,.3)+.25*(pi/2-a)*0.,zar.uniform(.36,.44))
        broi += 1
publika.draw('Публика',0,0,0)
print('PUBLIKA',broi,flush=True)


# --- The stage ---------------------------------------------------------------------------------------------------------
group('12  •  Сцена и оркестър')
def chovek(q, h=.5, *, dreha=None, dolu=None, roklja=None, race=0., kosa=None, n=6):
    """A person who looks towards -v, the feet at w = 0. race lifts the arms, 0 down and 1 up."""
    kozha, kosa = zar.choice(KOZHA), kosa or zar.choice(KOSA)
    dreha, dolu = dreha or zar.choice(DREHI), dolu or zar.choice(TAMNO)
    if roklja:
        lathe(q,0,0,[(.0,.17*h),(.28*h,.125*h),(.52*h,.08*h)],roklja,n+1,caps=False)
    else:
        for s in (-1,1):
            q.tube((s*.06*h,s*.03*h,0.),(s*.045*h,0.,.48*h),.045*h,dolu,.058*h,n=4)
    q.vertical(0,0,.46*h,.82*h,.09*h,dreha,.128*h,n=n)
    for s in (-1,1):
        e = (s*lerp(.19,.36,race)*h,-.06*h-.1*race*h,lerp(.47,.98,race)*h)
        q.tube((s*.125*h,0.,.79*h),e,.036*h,dreha,.026*h,n=4)
    q.vertical(0,0,.82*h,.965*h,.05*h,kozha,.074*h,n=n)
    q.vertical(0,.015*h,.92*h,1.02*h,.088*h,kosa,.045*h,n=n)


def horist(q, h, plat, obshivka):
    """A singer in a long robe with a wide border."""
    lathe(q,0,0,[(0,.2*h),(.07*h,.19*h)],obshivka,7,caps=False)
    lathe(q,0,0,[(.07*h,.19*h),(.45*h,.125*h),(.74*h,.15*h)],plat,7,caps=False)
    lathe(q,0,0,[(.74*h,.155*h),(.84*h,.07*h)],obshivka,7,caps=False)
    for s in (-1,1):
        q.tube((s*.13*h,0,.74*h),(s*.12*h,-.15*h,.58*h),.05*h,plat,.045*h,n=4)
    q.block(0,-.17*h,.6*h,.2*h,.03*h,.14*h,'Черно')
    q.vertical(0,0,.83*h,.965*h,.05*h,zar.choice(KOZHA),.074*h,n=6)
    q.vertical(0,.015*h,.92*h,1.03*h,.088*h,obshivka if zar.random() < .3 else zar.choice(KOSA),.045*h,n=6)


scena = city_parts()
Q = Rama(scena,X0,D0,0.,-FI)
SC0, SC1, SCU, SCZ = -3.5, -9.1, 5.9, .5                          # front edge towards the seats, rear edge, half width, height
Q.block(0,(SC0+SC1)/2,SCZ/2-.03,2*SCU,SC0-SC1,SCZ-.06,'Черно')
for i in range(20):                                                # boards
    v = lerp(SC0,SC1,(i+.5)/20)
    Q.block(0,v,SCZ-.03,2*SCU+.08,(SC0-SC1)/20-.012,.06,'Дъски')
# A painted sun under the soloist. The gold rim and each ray share edges
# with the blue ground so that the flattened model has no overlapping faces.
def sun(r, a):
    return r*cos(a),-5.35+r*sin(a),SCZ+.009


for i in range(32):
    a, b = tau*i/32, tau*(i+1)/32
    Q.face([sun(0,0),sun(.55,a),sun(.55,b)],'Кехлибар')
    for r0,r1 in ((.55,.66),(1.5,1.63)):
        Q.face([sun(r0,a),sun(r1,a),sun(r1,b),sun(r0,b)],'Злато')
    Q.face([sun(.66,a),sun(1.44,a if i%2 else b),sun(.66,b)],'Кехлибар')
    r0, r1 = (1.44,.66) if i%2 else (.66,1.44)
    Q.face([sun(r0,a),sun(1.5,a),sun(1.5,b),sun(r1,b)],'Изида')
for s in (-1,1):                                                   # steps at both ends
    for k in range(3):
        Q.block(s*(SCU+.2+.24*k),(SC0+SC1)/2,(SCZ-.12-.13*k)/2,.24,1.6,SCZ-.12-.13*k,'Дъски')
for k in range(3):                                                 # risers of the choir, the last row stands highest
    z = .15*(k+1)
    for s in (-1,1):
        Q.block(s*3.2,-7.45-.52*k,SCZ+z/2,4.4,.52,z,'Черно')
        Q.block(s*3.2,-7.45-.52*k,SCZ+z+.012,4.42,.53,.024,'Дъски')
for k in range(3):
    for s in (-1,1):
        for i in range(13):
            h = zar.uniform(.55,.61)
            cerven = (i+k)%4 != 3
            horist(Rama(Q,s*(1.22+.338*i+.08*(k%2)),-7.45-.52*k,SCZ+.15*(k+1)+.02,pi+s*.18),h,'c02c2a' if cerven else 'Злато','Злато' if cerven else 'a32026')
for s in (-1,1):                                                   # scenery: two gilded obelisks and bowls of fire
    x = Rama(Q,s*.86,-8.6,SCZ)
    x.block(0,0,.16,.5,.5,.32,'Мрамор топъл')
    rings(x,[[(a*r,b*r,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))] for z,r in ((.32,.17),(2.3,.11),(2.5,.01))],'Злато')
    for w in (.43,.59,1.93,2.09):
        width = .36-.06*(w-.32)
        x.block(0,0,w,width,width,.077,'Изида')
    x = Rama(Q,s*(SCU-.45),-4.3,SCZ)
    for k in range(3):
        a = tau*k/3
        x.tube((.16*cos(a),.16*sin(a),0),(.07*cos(a),.07*sin(a),.62),.014,'Бронз',n=4)
    lathe(x,0,0,[(.56,.06),(.62,.17),(.7,.23)],'Злато',10)
    lathe(x,0,0,[(.69,.16),(.8,.13),(.92,.06),(1.04,.01)],'Огън',7)
Q.block(0,-8.6,SCZ+.16,1.22,.5,.02,'Червена ивица')
for u,v,r,rob,dr,ra in ((0.,-5.3,0.,'f8f4ea','f8f4ea',.75),(1.1,-5.7,.3,None,'2b4a86',.5),(-1.3,-5.8,-.2,'7d1f2a','7d1f2a',.2),(2.3,-6.2,.5,'e8b548','e8b548',0.)):
    chovek(Rama(Q,u,v,SCZ,pi+r),.56,dreha=dr,roklja=rob,race=ra,dolu='2c2f38')
for i in range(10):                                                # dancers
    a = pi*(i+.5)/10
    x, y = 3.9*cos(a), -6.6+2.1*sin(a)
    chovek(Rama(Q,x,y,SCZ,-a+pi/2+pi),.5,dreha='f6f1e6',roklja='f3e3d0' if i%2 else 'f8f4ea',race=1.)


def stojka(q, u, v, z, a):
    """A music stand with a lit sheet."""
    f = Rama(q,u,v,z,a)
    f.vertical(0,0,0,.24,.008,'Желязо',n=3)
    f.face([(-.09,.0,.22),(.09,.0,.22),(.09,.05,.34),(-.09,.05,.34)],'Нотен лист')
    f.face([(.09,.006,.215),(-.09,.006,.215),(-.09,.056,.345),(.09,.056,.345)],'Черно')


def muzikant(q, u, v, z, a, h, vid):
    """A seated player who looks towards -v of his own axes."""
    f = Rama(q,u,v,z,a)
    risa = zar.random() < .3
    f.block(0,.02,.1,.17,.16,.02,'Черно')
    for s in (-1,1):
        for t in (-1,1):
            f.block(s*.07,.02+t*.065,.05,.015,.015,.1,'Черно')
    f.block(0,.095,.2,.16,.015,.12,'Черно')
    for s in (-1,1):
        f.tube((s*.045,.02,.13),(s*.05,-.15,.13),.03,'Черно',.026,n=4)
        f.tube((s*.05,-.15,.14),(s*.05,-.16,0),.024,'Черно',.02,n=4)
    f.vertical(0,.03,.11,.34,.052,'f1ece0' if risa else '26262b',.07,n=6)
    for s in (-1,1):
        f.tube((s*.07,.03,.32),(s*.06,-.12,.25),.02,'26262b',.016,n=4)
    f.vertical(0,.03,.34,.42,.026,zar.choice(KOZHA),.04,n=6)
    f.vertical(0,.04,.395,.455,.047,zar.choice(KOSA),.024,n=6)
    if vid == 'cigulka':
        f.block(.06,-.1,.305,.07,.17,.022,'Кестен')
        f.tube((-.06,-.12,.33),(.16,-.13,.29),.004,'Дограма',n=3)
    elif vid == 'chelo':
        polygon(f,[(-.07,.06),(.07,.06),(.05,.17),(.07,.26),(-.07,.26),(-.05,.17)],-.19,.045,'Кестен')
        f.block(0,-.17,.34,.018,.016,.18,'Черно')
    elif vid == 'duh':
        f.tube((0,-.04,.36),(.02,-.2,.26),.011,'Злато',.02,n=5)
        lathe(f,.02,-.22,[(.2,.045),(.25,.02)],'Злато',7)


Q0 = Rama(scena,X0,D0,0.,-FI)
DIR = 3.1                                                          # the conductor stands with his back to the audience
Q0.block(0,DIR,.07,.62,.55,.14,'Дъски')
chovek(Rama(Q0,0,DIR,.14,0.),.5,dreha='1f1f23',dolu='1f1f23',race=.75)
stojka(Q0,0,DIR-.42,.05,0.)
for r,n,kind in ((1.15,6,'cigulka'),(1.9,9,'cigulka'),(2.7,12,'cigulka'),(3.55,14,'duh'),(4.35,15,'duh')):
    for i in range(n):
        a = -pi/2+(i-(n-1)/2)*(.5/r**.78)*1.12
        u, v = r*cos(a), DIR+r*sin(a)
        if v > DIR-.1 or hypot(u,v) > 4.45 and v > -.3 or v < SC0+.35:
            continue
        what = 'chelo' if u > 1.2 and kind == 'cigulka' else kind
        muzikant(Q0,u,v,0.,a-pi/2+pi,.5,what)                      # towards the conductor
        if i%2 == 0:
            stojka(Q0,lerp(u,0,.3/r),lerp(v,DIR,.3/r),0.,a-pi/2+pi)
for i in range(4):                                                 # double basses on the right
    a = .1+.16*i
    f = Rama(Q0,3.55-.12*i,-.1-.62*i,0.,-pi/2+.5)
    polygon(f,[(-.13,.05),(.13,.05),(.15,.18),(.09,.31),(.11,.44),(.04,.54),(-.04,.54),(-.11,.44),(-.09,.31),(-.15,.18)],-.16,.09,'Кестен')
    f.block(0,-.1,.72,.03,.03,.4,'Черно')
    chovek(Rama(f,.04,.08),.5,dreha='26262b',dolu='1f1f23')
for i in range(3):                                                 # kettledrums
    lathe(Q0,-1.1+.5*i,-2.75,[(.06,.05),(.16,.17),(.3,.2),(.31,.2)],'Мед',10)
    lathe(Q0,-1.1+.5*i,-2.75,[(.31,.2),(.325,.19)],'Дограма',10)
chovek(Rama(Q0,-.55,-2.98,0.,pi),.5,dreha='26262b',dolu='1f1f23',race=.3)
f = Rama(Q0,-3.45,-.4,0.,pi/2-.55,1.18)                            # the harp
f.block(0,.02,.03,.3,.22,.06,'Злато')
f.tube((-.2,0,.05),(-.23,0,.78),.022,'Злато',n=6)
lathe(f,-.23,0,[(.76,.03),(.82,.045),(.87,.02)],'Злато',7)
f.tube((.14,0,.05),(.26,0,.6),.045,'Кестен',.02,n=6)
luk = [(-.23,.79),(-.14,.72),(-.02,.7),(.1,.72),(.2,.7),(.26,.61)]
for (a,z),(b,w) in zip(luk,luk[1:]):
    f.tube((a,0,z),(b,0,w),.022,'Злато',n=5)
for i in range(9):
    a = -.17+.038*i
    f.block(a,0,lerp(.1,.72,.5)+.02*i,.004,.004,.56-.045*i,'Дограма')
chovek(Rama(Q0,-3.2,.02,0.,pi/2-.55),.46,dreha='f1ece0',roklja='26262b',race=.35)


def kula(q, u, v, h, a):
    """A lattice mast with a bar of spotlights turned towards the stage."""
    f = Rama(q,u,v,0.,a)
    f.block(0,0,.05,.5,.5,.1,'Гранит')
    w = .1
    ygli = ((-w,-w),(w,-w),(w,w),(-w,w))
    for x,y in ygli:
        f.block(x,y,h/2,.022,.022,h,'Стомана')
    n = round(h/.34)
    for k in range(n):
        for i in range(4):
            (x,y), (e,g) = ygli[i], ygli[(i+1)%4]
            z0, z1 = h*(k+(i%2)*.0)/n, h*(k+1)/n
            f.tube((x,y,z0),(e,g,z1),.007,'Стомана',n=3)
    f.block(0,-.12,h-.1,1.7,.05,.05,'Стомана')
    f.block(0,-.12,h-.5,1.3,.05,.05,'Стомана')
    for i in range(6):
        x = -.75+.3*i
        for z in (h-.24,h-.64)[:2 if abs(x) < .6 else 1]:
            f.tube((x,-.13,z),(x,-.31,z-.09),.055,'Черно',.075,n=7)
            lathe(Rama(f,x,-.316,z-.093),0,0,[(-.05,.02),(0.,.066),(.05,.02)],'Прожектор',6)


for u,v,h,a in ((-6.75,-3.1,4.5,-.95),(6.85,-3.4,4.5,.95),(-6.7,-9.6,4.1,-2.3),(6.7,-9.6,4.1,2.3)):
    kula(Q,u,v,h,a+0.)
scena.draw('Сцена',0,0,0)


# --- What is left of the forum -----------------------------------------------------------------------------------------
group('13  •  Развалини')
ruini = city_parts()
F = Rama(ruini,X0,D0,0.,-FI)


def kolona(q, u, v, h, *, cjala=True, r=.23, m=None):
    """A smooth marble column with a Corinthian capital, or its broken shaft."""
    m = m or zar.choice(('Мрамор','Мрамор топъл','Мрамор','Мрамор сив'))
    q.block(u,v,.08,2.8*r,2.8*r,.16,'Мрамор стар')
    lathe(q,u,v,[(.16,1.34*r),(.22,1.38*r),(.27,1.12*r),(.31,1.04*r)],m,14)
    if not cjala:
        a = zar.uniform(0,tau)
        lathe(q,u,v,[(.31,r),(h*.8,.97*r)],m,14,caps=False)
        low = [(u+.97*r*cos(tau*k/14),v+.97*r*sin(tau*k/14),h*.8) for k in range(14)]
        top = [(x,y,h*(.93+.13*cos(tau*k/14-a))) for k,(x,y,_) in enumerate(low)]
        rings(q,[low,top],m)
        return
    lathe(q,u,v,[(.31,r),(.31+.4*(h-.8),.99*r),(h-.48,.84*r)],m,14,caps=False)
    lathe(q,u,v,[(h-.48,.92*r),(h-.45,.96*r),(h-.43,.84*r),(h-.27,.95*r),(h-.12,1.3*r),(h-.08,1.36*r)],'Мрамор топъл',10,caps=False)
    for k in range(8):                                             # acanthus leaves
        a = tau*k/8
        c, s = cos(a), sin(a)
        for z0,z1,o in ((h-.43,h-.24,1.22*r),(h-.3,h-.1,1.5*r)):
            b = a+(pi/8 if z0 > h-.4 else 0.)
            c, s = cos(b), sin(b)
            q.face([(u+.86*r*c+.34*r*s,v+.86*r*s-.34*r*c,z0),(u+.86*r*c-.34*r*s,v+.86*r*s+.34*r*c,z0),(u+o*c-.16*r*s,v+o*s+.16*r*c,z1),(u+o*c+.16*r*s,v+o*s-.16*r*c,z1)],'Мрамор')
    q.block(u,v,h-.04,2.75*r,2.75*r,.08,'Мрамор топъл')


def greda(q, u0, u1, v, h, *, na=False):
    """An architrave over the columns, along u, or along v if na is set."""
    w = u1-u0
    for z0,z1,b,m in ((h,h+.13,.42,'Мрамор'),(h+.13,h+.24,.46,'Мрамор топъл'),(h+.24,h+.44,.4,'Мрамор'),(h+.44,h+.52,.54,'Мрамор топъл'),(h+.52,h+.6,.64,'Мрамор')):
        o = 1.*(b-.4)
        if na:
            q.block(v,(u0+u1)/2,(z0+z1)/2,b,w+o,z1-z0,m)
        else:
            q.block((u0+u1)/2,v,(z0+z1)/2,w+o,b,z1-z0,m)


KOL, H_KOL = 11.5, 3.1
for s in (-1,1):                                                   # colonnades on both sides of the square
    F.block(s*KOL,(-3.2+DOLU+.85)/2,.06,1.05,-3.2-DOLU-.85,.12,'Мрамор стар')
    red = [0,2,0,2,1,0,1,1,1] if s > 0 else [1,0,1,1,1,2,1,0,1]    # low behind the gateway
    for k,cjala in enumerate(red):
        v = -3.9-2.2*k
        kolona(Rama(F,0,0,.12),s*KOL,v,H_KOL if cjala == 1 else (1.5,.95)[k%2],cjala=cjala == 1)
greda(Rama(F,0,0,.12),-3.9-17.6-.36,-3.9-13.2+.36,KOL,H_KOL,na=True)
greda(Rama(F,0,0,.12),-3.9-8.8-.36,-3.9-4.4+.36,-KOL,H_KOL,na=True)
F.block(0,DOLU+.35,.06,2*KOL+1.2,1.,.12,'Мрамор стар')            # the near side: mostly stumps
for k in range(9):
    u = -9.2+2.3*k
    if k in (3,4):                                                 # the way in
        continue
    kolona(Rama(F,0,0,.12),u,DOLU+.35,(H_KOL,.8,1.5,0,0,1.2,.7,1.9,.9)[k],cjala=k == 0)


def statuja(q, u, v, z, a, h=1.):
    """A marble figure in a toga."""
    f = Rama(q,u,v,z,a)
    lathe(f,0,0,[(0,.17*h),(.1*h,.15*h),(.34*h,.125*h),(.5*h,.135*h),(.68*h,.15*h),(.8*h,.12*h),(.84*h,.05*h)],'Мрамор',9,stretch=.74)
    f.tube((-.13*h,0,.76*h),(-.16*h,-.1*h,.5*h),.045*h,'Мрамор',.04*h,n=5)
    f.tube((.13*h,0,.76*h),(.21*h,-.12*h,.6*h),.045*h,'Мрамор',.035*h,n=5)
    f.tube((.15*h,.02*h,.78*h),(-.1*h,-.1*h,.36*h),.05*h,'Мрамор топъл',.045*h,n=5)
    lathe(f,0,0,[(.83*h,.05*h),(.87*h,.07*h),(.94*h,.074*h),(1.*h,.03*h)],'Мрамор',8)


def postament(q, u, v, a, h, w, s=False):
    f = Rama(q,u,v,0.,a)
    m = zar.choice(('Мрамор','Мрамор топъл','Мрамор стар'))
    f.block(0,0,.09,w*1.4,w*1.3,.18,'Мрамор стар')
    f.block(0,0,.18+(h-.3)/2,w,w*.9,h-.3,m)
    f.block(0,0,h-.06,w*1.24,w*1.14,.12,'Мрамор топъл')
    quad(f,0,-.45*w-.006,.3,w*.76,(h-.3)*.66,'Мрамор сив')          # a plain field, no lettering
    if s:
        statuja(f,0,0,h,0.,zar.uniform(1.,1.12))


for u,v,a,h,w,s in ((-8.6,-11.6,.1,1.05,.62,True),(-8.7,-14.6,0.,.95,.6,False),(-8.6,-17.6,-.1,1.1,.62,True),(8.3,-11.2,-.1,1.05,.62,True),(8.4,-14.4,0.,.9,.58,False),(8.2,-17.6,.12,1.1,.62,True),
                      (-3.,-13.4,.05,1.25,.8,True),(3.2,-19.4,.3,.8,.6,False)):
    postament(F,u,v,a,h,w,s)


def zid(q, points, h, t=.32, seed=1, m='Градеж'):
    """The stump of a wall along points, its top broken in steps."""
    r = Random(seed)
    tuhli = .25+.008*(seed%9)
    for (a,b),(c,e) in zip(points,points[1:]):
        L, w = hypot(c-a,e-b), atan2(e-b,c-a)
        f, n = Rama(q,a,b,0.,w), max(1,round(L/.55))
        z = h*r.uniform(.6,1.)
        for i in range(n):
            z = min(h,max(.16,z+r.uniform(-.17,.17)))
            f.block(L*(i+.5)/n,0,z/2-.05,L/n+.004,t*r.uniform(.94,1.04),z+.1,m)
            if z > .4 and r.random() < .5:
                f.block(L*(i+.5)/n,0,tuhli,L/n-.004,t*1.06,.07,'Тухла')


for k,(a,b,c,e,h) in enumerate(((17.4,.6,20.6,3.4,.7),(20.6,.6,24.4,3.4,.55),(17.4,-2.2,20.6,.6,.5),(20.6,-2.2,24.4,.6,.8),(17.4,-16.6,20.8,-13.2,.5),(20.8,-16.6,24.6,-13.2,.75),(20.8,-13.2,24.6,-9.6,.5),
                                  (-17.4,-6.6,-13.7,-3.2,.6),(-17.4,-10.2,-13.7,-6.6,.8),(-21.4,-10.2,-17.4,-5.2,.5),(-17.4,-19.6,-13.7,-15.4,.7),(-21.6,-19.6,-17.4,-14.8,.5))):
    zid(F,[(a,b),(c,b),(c,e)],h,seed=k)                             # rooms and shops behind the colonnades
    zid(F,[(a,b+.16),(a,e),(c-.16,e)],h*.8,.26,seed=k+40,m='Градеж тъмен')
for k in range(26):                                                # drums and blocks lie about
    u, v = krai.choice(((krai.uniform(17.4,30.),krai.uniform(-14.,4.)),(krai.uniform(-24.,-13.4),krai.uniform(-20.,-3.)),(krai.uniform(-10.,10.),krai.uniform(-21.6,-19.8))))
    if na_aleja(u,v,1.2):
        v += 2.4
    f = Rama(F,u,v,-.04,krai.uniform(0,pi))
    if k%3:
        f.block(0,0,.14,krai.uniform(.4,.9),krai.uniform(.3,.5),krai.uniform(.26,.4),krai.choice(('Мрамор','Мрамор стар','Варовик')))
    else:
        f.tube((-.4,0,.22),(.35,0,.22),.22,'Мрамор топъл',.215,12)


def porta(q):
    """The ruin of a gateway: rubble with bands of brick, a round arch of brick, one side broken low."""
    r, izvor, t = 1.3, 1.85, 1.35
    du, dz, n = .24, .2, 27
    top = [3.5+.5*sin(.9*i)+(.9 if 5 < i < 12 else 0.)-.0*i for i in range(n)]
    top = [min(z,4.6-.17*max(0,i-13)-.55*max(0,i-19)) for i,z in enumerate(top)]
    top = [max(1.,z+krai.uniform(-.12,.12)) for z in top]
    for j in range(24):
        z = dz*j
        run = None
        for i in range(n+1):
            u = (i-n/2+.5)*du
            hole = abs(u) < r+.06 and z+dz/2 < izvor or hypot(u,max(0.,z+dz/2-izvor)) < r+.2 and z+dz/2 >= izvor
            solid = i < n and z < top[i] and not hole
            if solid and run is None:
                run = u-du/2
            elif not solid and run is not None:
                w = u-du/2-run
                o = krai.uniform(-.025,.025)
                q.block(run+w/2,t/2+o,z+dz/2,w,t,dz,'Тухла' if j%5 == 4 else krai.choice(('Градеж','Градеж','Градеж тъмен')))
                run = None
    for y in (-.05,t-.2):
        archivolt(q,0,y,izvor,r,r,.3,.25,'Тухла',16)
    archivolt(q,0,.2,izvor,r+.02,r+.02,.24,t-.4,'Тухла',16)
    for s in (-1,1):
        q.block(s*(r+.12),t/2,izvor-.07,.5,t+.16,.16,'Мрамор топъл')
        q.block(s*(r+.95),-.06,.24,2.05,.2,.48,'Варовик')


porta(Rama(F,14.6,-11.4,0.))
for u,v,h in ((12.75,-15.2,.8),(16.5,-7.6,1.3)):
    kolona(F,u,v,h,cjala=False,r=.2)
ruini.draw('Форум',0,0,0)


# --- Streets of the city -----------------------------------------------------------------------------------------------
# The plan is an even chessboard: avenues at u = SHIR*i, cross streets at v = DALB*j. The boulevard is the first of them.
group('14  •  Градът')
SHIR, DALB = 8.8, 7.6
grad = bd.City('Стара Загора',1879,near=NACH,start=12.5,far=KRAJ,top=.43,level=0.,turn=0.,warp=0.,shrink=razmer(KRAJ),cell=(SHIR,DALB),
               storey=.47,pitch=.335,street=1.2,haze=(.02,.3),sky=.09)
grad.base, grad.plan, grad.place = zemya, plan, mjasto
FASADI = ('Мазилка крем','Мазилка сьомга','Мазилка праскова','Мазилка сива','Мазилка бяла','Мазилка охра','Мазилка роза','Мазилка крем','Мазилка зелена')
POKRIVI = ('Керемида','Керемида светла','Керемида стара','Керемида','Керемида тъмна')


def pol_ulica(i):
    """Half the width of an avenue. The one in the middle is a boulevard."""
    return 1.72 if i == 0 else 1.25


def balkon(f, u, z, w, out, h, tone):
    """A slab with a rail of bars, or a parapet in the given tone."""
    f.block(u,-out/2,z-.02,w,out,.04,'Мазилка бяла')
    if tone:
        f.add([(u-w/2,-out,z),(u+w/2,-out,z),(u+w/2,-out,z+h),(u-w/2,-out,z+h),(u-w/2,0,z),(u+w/2,0,z),(u+w/2,0,z+h),(u-w/2,0,z+h)],[(0,1,2,3),(4,0,3,7),(1,5,6,2)],tone)
        return
    f.block(u,-out+.008,z+h,w,.018,.018,'Желязо')
    n = max(3,round(w/.07))
    for i in range(n+1):
        quad(f,u-w/2+w*i/n,-out+.008,z,.012,h,'Желязо')
    for s in (-1,1):
        f.block(u+s*(w/2-.008),-out/2,z+h,.016,out,.016,'Желязо')


def kashta(q, x, d, z, turn, w, l, n, s, stena, kryv, vid='klas', magazin=False, fino=1):
    """A town house of n storeys of s metres, w x l round (x, d), its front towards -v.

    klas: plaster, cornice, tiled hip. blok: loggias and a flat roof with a parapet. nov: a set-back attic under tiles.
    """
    g = Rama(q,x,d,z,turn)
    h = (n+.12)*s
    g.block(0,0,h/2-.6,w,l,h+1.2,stena)
    ramka = 'Мазилка крем' if stena == 'Мазилка бяла' else 'Мазилка бяла'
    zvjat = zar.choice((None,None,'Мазилка сива','Мазилка бяла')) if vid == 'klas' else zar.choice(('Мазилка бяла','Мазилка сьомга','Мазилка сива','Мазилка охра'))
    for k in range(4):
        f = Rama(g,0,0,0,k*pi/2)
        if not f.vidi():
            continue
        a, b = (w,l/2) if k%2 == 0 else (l,w/2)
        m = max(1,round(a/(.8*s)))
        t = a/m
        r = Rama(f,0,-b)
        stulb = {i for i in range(m) if zar.random() < (.36 if vid == 'klas' else .5)} if m > 1 else set()
        if vid == 'klas':
            for j in (1,n) if fino else (n,):
                pervaz(r,0,0,j*s-.02 if j < n else h-.05,a+.05,.05,.05,ramka)
        for j in range(n):
            for i in range(m):
                u = (i+.5)*t-a/2
                if j == 0 and magazin and k%2 == 0:
                    quad(r,u,-.012,.04,.84*t,.8*s,'Черно')
                    quad(r,u,-.02,.1*s,.74*t,.62*s,zar.choice(('honey','amber','honey','cool','cool')))
                    if zar.random() < .5:
                        r.face([(u-.44*t,-.26,.62*s),(u+.44*t,-.26,.62*s),(u+.44*t,-.01,.86*s),(u-.44*t,-.01,.86*s)],zar.choice(('c8473a','4f8f6a','e9b44c','f1e8d4','3f6f9e')))
                    continue
                vr = i in stulb and j > 0
                o, e = (.17,.68) if vr else (.27,.5)
                quad(r,u,-.008,(j+o)*s-.02,.5*s,e*s+.045,ramka)
                quad(r,u,-.016,(j+o)*s,.4*s,e*s,zar.choice(STAKLA))
                if fino:
                    quad(r,u-.03*s,-.022,(j+o)*s,.018,e*s,'Дограма')
                    if not vr:
                        pervaz(r,u,0,(j+o)*s-.03,.54*s,.025,.04,ramka)
                if vr:
                    balkon(r,u,(j+.13)*s,min(.92*t,.82*s),.3*s,.3*s,zvjat if vid != 'klas' or zar.random() < .4 else None)
    if vid == 'blok':
        for sgn in (-1,1):
            g.block(sgn*(w/2-.03),0,h+.07,.06,l,.14,stena)
            g.block(0,sgn*(l/2-.03),h+.07,w-.12,.06,.14,stena)
        g.face([(-w/2,-l/2,h+.012),(w/2,-l/2,h+.012),(w/2,l/2,h+.012),(-w/2,l/2,h+.012)],'Мазилка сива')
        g.block(zar.uniform(-.2,.2)*w,.1*l,h+.24,.3*w,.4*l,.46,stena)
        for i in range(3):
            u = zar.uniform(-.4,.4)*w
            g.vertical(u,-.2*l,h,h+.34,.006,'Желязо',n=3)
            g.block(u,-.2*l,h+.3,.14,.006,.006,'Желязо')
        for i in range(zar.choice((0,1,2))):                        # water heaters on the roof
            u = zar.uniform(-.36,.36)*w
            g.face([(u-.09,-.36*l,h+.03),(u+.09,-.36*l,h+.03),(u+.09,-.36*l+.14,h+.15),(u-.09,-.36*l+.14,h+.15)],'cool')
            g.tube((u-.09,-.36*l+.16,h+.17),(u+.09,-.36*l+.16,h+.17),.03,'Дограма',n=6)
        return h
    if vid == 'nov':
        g.face([(-w/2,-l/2,h+.01),(w/2,-l/2,h+.01),(w/2,l/2,h+.01),(-w/2,l/2,h+.01)],'Мазилка сива')
        for sgn in (-1,1):
            g.block(0,sgn*(l/2-.02),h+.09,w,.03,.18,'Мазилка бяла')
            g.block(sgn*(w/2-.02),0,h+.09,.03,l-.08,.18,'Мазилка бяла')
        g.block(0,.04*l,h+.4*s,.8*w,.7*l,.8*s,ramka)
        f = Rama(g,0,.04*l-.35*l)
        m = max(2,round(.8*w/(.8*s)))
        for i in range(m):
            quad(f,(i+.5)*.8*w/m-.4*w,-.012,h+.1,.5*.8*w/m,.58*s,zar.choice(STAKLA))
        pokriv4(g,0,.04*l,.8*w,.7*l,h+.8*s,.2*min(w,l),kryv,.12)
        return h+.8*s
    rise = .25*min(w,l)
    pokriv4(g,0,0,w,l,h,rise,kryv,.1*s+.05)
    for i in range(zar.choice((1,2,2))):
        u, v = zar.uniform(-.3,.3)*w, zar.uniform(-.12,.2)*l
        g.block(u,v,h+.5*rise+.1,.11,.16,rise+.24,zar.choice(('Тухла','Мазилка бяла','Мазилка сива')))
        g.block(u,v,h+rise+.23,.15,.2,.03,'Гранит')
    if fino and zar.random() < .6:                                   # a dormer
        u, c = zar.uniform(-.2,.2)*w, rise/(l/2)
        f = Rama(g,u,-.36*l,h)
        f.block(0,.16,.13,.26,.4,.3,stena)
        quad(f,0,-.045,.08,.15,.16,zar.choice(STAKLA))
        pokriv2(f,0,.17,.26,.4,.28,.1,kryv,stena,.03)
    return h


sledna = [None,None]


def red_kashti(p0, p1, j, *, magazin=False, fino=1, etazhi=(4,4,5,5,6), dalb=2.05, vid=('klas','klas','klas','nov','blok')):
    """Houses side by side along the line p0-p1 with their fronts on it. The yard is on the left."""
    L, a = hypot(p1[0]-p0[0],p1[1]-p0[1]), atan2(p1[1]-p0[1],p1[0]-p0[0])
    s, t = .455*razmer(min(p0[1],p1[1])), 0.
    while t < L-.6*s:
        w = min(zar.uniform(4.6,6.6)*s,L-t)
        if L-t-w < 2.6*s:
            w = L-t
        l = dalb*razmer(p0[1])*zar.uniform(.94,1.06)
        x, d = p0[0]+cos(a)*(t+w/2)-sin(a)*l/2, p0[1]+sin(a)*(t+w/2)+cos(a)*l/2
        z = max(zemya(d+sin(a)*e*w/2-cos(a)*l/2*g) for e in (-1,1) for g in (1,))
        stena, kryv = zar.choice([v for v in FASADI if v != sledna[0]]), zar.choice([v for v in POKRIVI if v != sledna[1]])
        sledna[:] = stena, kryv
        n = zar.choice(etazhi)
        v = zar.choice(vid)
        kashta(kashti,x,d,z,a,w-.012,l,n+(2 if v == 'blok' else 0),s*zar.uniform(.97,1.03),stena,kryv,v,magazin,fino)
        t += w


kashti = city_parts()
dvor = city_parts()


def kvartal(i, j, **look):
    """One block: a row towards the viewer, rows along both avenues, a green yard."""
    u0, u1 = SHIR*i+pol_ulica(i)+.42, SHIR*(i+1)-pol_ulica(i+1)-.42
    v0, v1 = DALB*j+(1.95 if j == 0 else 1.45), DALB*(j+1)-1.35
    A, B, C_, D = mjasto(u0,v0), mjasto(u1,v0), mjasto(u1,v1), mjasto(u0,v1)
    fino = look.pop('fino',1 if j < 2 else 0)
    # The avenues lean towards the vanishing point. Keep the rear corners of the row out of them.
    e = mjasto(u0,v0+2.4)[0]-A[0], mjasto(u1,v0+2.4)[0]-B[0]
    red_kashti((A[0]+max(0.,e[0]),A[1]),(B[0]+min(0.,e[1]),B[1]),j,magazin=j == 0 or abs(i+.5) < 1,fino=fino,**look)
    k = 2.35
    P0, P1 = mjasto(u0,v0+k), mjasto(u1,v0+k)
    red_kashti(D,P0,j,fino=fino if i >= 0 else 0,**look)
    red_kashti(P1,C_,j,fino=fino if i < 0 else 0,**look)
    yard = [mjasto(*q) for q in ((u0+.4,v0+.4),(u1-.4,v0+.4),(u1-.4,v1-.2),(u0+.4,v1-.2))]
    dvor.face([(x,d,zemya(d)+.03) for x,d in yard],'Трева')


SVOI = {(-1,0):'opera',(-2,0):'park',(-2,1):'dzhamija',(0,0):'carkva'}
for i in range(-3,3):
    if (i,0) not in SVOI:
        kvartal(i,0)
for i in range(-4,4):
    if (i,1) not in SVOI:
        kvartal(i,1)
kashti.draw('Къщи',0,0,0)
dvor.draw('Дворове',0,0,0)


def kletka(x, d):
    u, v = plan(x,d)
    return int(np.floor(u/SHIR)), int(np.floor(v/DALB))


HULM = (9.4,45.,7.4,7.4,2.)                                       # the hill of the monument: centre, half axes, height
KRAJ_GR = 61.                                                      # here the town ends on the left and in the middle


def kraj(x):
    """On the right it ends earlier: the hill lies outside, with the fields behind it."""
    t = min(1.,max(0.,(x-2.2)/5.))
    return KRAJ_GR-18.*t*t*(3-2*t)


def do_hulma(x, d):
    return hypot((x-HULM[0])/HULM[2],(d-HULM[1])/HULM[3])


def visok(x, d):
    """Height of the hill, or of the ground round it."""
    t = min(1.,max(0.,(1.-do_hulma(x,d))/.8))
    return zemya(d)+HULM[4]*t*t*(3-2*t)


def mogila(a, r):
    x, d = HULM[0]+HULM[2]*r*cos(a), HULM[1]+HULM[3]*r*sin(a)
    return x, d, visok(x,d)-.07*max(0.,r-.9)/.4


def vid_kvartal(x, d):
    i, j = kletka(x,d)
    if j < 0 or (i,j) in SVOI or j == 0 and -4 < i < 3 or j == 1 and -5 < i < 4:
        return None
    r = grad.rng.random()
    if (i,j) in ((1,3),(-3,3),(-1,5),(3,4)):
        return 'park'
    if abs(i+.5) > 4 and r < .34 or j > 9 and r < .3:
        return 'estate'
    return 'quarter' if r < .93 else 'square'


def v_grada(x, d):
    return do_hulma(x,d) > 1.02 and plan(x,d)[1] > -7. and d < kraj(x)


for i in range(-22,23):                                            # rows of limes along the avenues
    v = 2.6
    while v < plan(0,KRAJ_GR)[1]:
        for s in (-1,1):
            x, d = mjasto(SHIR*i+s*(pol_ulica(i)-.42),v+grad.rng.uniform(-.12,.12))
            if d > 24. and abs(x) < lente.reach(d) and do_hulma(x,d) > 1.04 and d < kraj(x)+.5:
                grad.tree(x,d,.4*razmer(d)*grad.rng.uniform(.86,1.14))
                if v%3. < 1.5:
                    grad.spark(x,d,1.5)
        v += 1.25 if abs(i) < 3 else 2.1
for k in range(64):                                                # shrubs and trees on the slopes, clear of the stairs
    a, r = 2.4*k, .45+.6*((k*.618)%1.)
    x, d, z = mogila(a,r)
    if d > HULM[1]-1.5 and abs(x-HULM[0]) < 2.4 or abs(x-HULM[0]) < 1.7:
        continue
    grad.tree(x,d,grad.rng.uniform(.2,.34)*(1.2 if r > .8 else .8),z)
kvart = grad._street_tree
grad._street_tree = lambda x,d,m: kvart(x,d,m) if d > 27. else None  # nearer than that the limes have leaves
grad.fill(kinds=vid_kvartal,where=v_grada,walls=('f2dfb4','dfa07c','efcfa4','d6d3c6','f6f0e0','ebca84','cf8f78'),roofs=('b04a2c','983f28','bd5a36','86382a'),trees=('6f8a42','93a552','bcbf6c','aab25e','7f9546'),
          floors=(3,4,4,5),roof=('hip','hip','hip','flat'),rise=.24,slabs=(6,7,8),lamps=0,leafy=.9,lit=.36,glow=.7,paving='b9b0a4',lawn='8a9c55')
grad.stats()


# --- Trees of leaves ---------------------------------------------------------------------------------------------------
LIPA, CVJAT = ('3b5a2b','4e7434','6a8f3f','86a54a','a2b75a'), ('d6d688','e6df9c','c2cb6c')
crowns = Batch([foliage('Липа '+h,h) for h in LIPA+CVJAT])
twigs, gora = city_parts(), Random(1843)


def granka(p, r, h, leaf, n, cvjat, vej=3):
    """Leaves round the end of a branch, dark ones below, young ones and blossom on top."""
    for j in range(n):
        a, u = 2.4*j+gora.uniform(-.4,.4), gora.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*gora.uniform(.2,.33)
        ton = lambda: gora.choice((5,6,7)) if u > -.25 and gora.random() < cvjat else gora.choice((2,3,4) if u > .15 else (0,1,2))
        crowns.face([base,mid-t,tip,mid+t],ton())
        for _ in range(vej):
            q = p.lerp(tip,gora.uniform(.35,1.05))
            e = q+(out*.3+side*gora.choice((-.42,.42))+up*gora.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*gora.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],ton())


def lipa(x, d, h, z=None, *, shir=.4, grozd=30, n=11, leaf=.9, cvjat=.34, vej=3):
    """A lime: a short trunk under a dense round crown in pale blossom."""
    z = zemya(d) if z is None else z
    span = TreeSpan(x,d,z,crowns,twigs)
    R, V, c = shir*h, .41*h, z+.585*h
    twigs.tube((x,d,z-.06),(x,d,z+.42*h),.03*h,'Bark',.019*h,6)
    for j in range(grozd):
        y = 1-1.84*(j+.5)/grozd
        a, f = 2.4*j+gora.uniform(-.15,.15), (.5 if j%4 == 3 else .72)*gora.uniform(.92,1.08)
        w = f*R*sqrt(1-y*y)*(1.06-.14*y)
        p = x+w*cos(a), d+w*sin(a), c+f*V*y
        if j%3 == 0 and grozd > 14:
            twigs.tube((x,d,z+.34*h),p,.012*h,'Bark',.004*h,4)
        k = R*gora.uniform(.4,.5)*(30/grozd)**.4
        granka(xyz(*p),k,k*.92,leaf,n,cvjat,vej)
    t = .56                                                         # a dark heart, or the sky shows through
    prasten = [[xyz(x+t*R*cos(tau*i/7)*cos(e),d+t*R*sin(tau*i/7)*cos(e),c+t*V*sin(e)) for i in range(7)] for e in (-1.1,-.4,.4,1.1)]
    for a,b in zip(prasten,prasten[1:]):
        for i in range(7):
            crowns.face([a[i],a[(i+1)%7],b[(i+1)%7],b[i]],0)
    crowns.face(prasten[-1],1)
    span.finish()


# --- Boulevard and avenues ---------------------------------------------------------------------------------------------
group('15  •  Улици')
ASF = bd._matter('75727a',grad.haze,grad.sky,shade=.86,grain=.8,pools=.35)
ulici = city_parts()
RAB = mjasto(0.,1.1)[1]                                             # far kerb of the boulevard


def nad(x, d, dz=0.):
    return x, d, zemya(d)+dz*razmer(d)


for k in range(12):
    a, b = -27.+4.5*k, -22.5+4.5*k
    for d0,d1 in ((12.95,NACH),(NACH,RAB)):
        ulici.face([nad(a,d0,.045),nad(b,d0,.045),nad(b,d1,.045),nad(a,d1,.045)],ASF)

# Link the paving where the terraces step down behind the church and at
# the eastern edge of town. The higher avenues still carry their markings.
for a,b,near,far in ((5.1,8.6,29,36),(17.5,22.,34,45)):
    for d in range(near,far):
        ulici.face([nad(a,d,-.20),nad(b,d,-.20),nad(b,d+1,-.20),nad(a,d+1,-.20)],ASF)


def platno(i, v0, v1, w, m, du=0., dz=.045, step=1.2):
    """A strip along an avenue."""
    n = max(1,round((v1-v0)/step))
    way = [[nad(*mjasto(SHIR*i+du+s*w/2,lerp(v0,v1,k/n)),dz) for s in (-1,1)] for k in range(n+1)]
    for p,q in zip(way,way[1:]):
        ulici.face([p[0],p[1],q[1],q[0]],m)


for i in range(-3,4):
    platno(i,1.1,plan(0.,KRAJ_GR if i == 0 else 37.4 if i in (1,2) else 43.)[1],2.3 if i == 0 else 1.3,ASF)
    v = 2.2
    while v < plan(0.,34. if i else 48.)[1]:
        if i == 0:
            for s in (-1,1):
                platno(0,v,v+.5,.05,'Маркировка',s*.56,.055,.5)
        else:
            platno(i,v,v+.5,.05,'Маркировка',0.,.055,.5)
        v += 1.1
    for k in range(8 if i == 0 else 5):                            # crossings
        platno(i,1.32,1.86,.12,'Маркировка',(k-(3.5 if i == 0 else 2.))*.26,.056,.6)
platno(0,2.2,plan(0.,48.)[1],.1,'Маркировка',0.,.055,2.)
for k in range(48):
    if abs(-26.+1.1*k) > 9.:
        a = -26.+1.1*k
        ulici.face([nad(a,13.98,.055),nad(a+.55,13.98,.055),nad(a+.55,14.03,.055),nad(a,14.03,.055)],'Маркировка')


def kola(q, x, d, z, a, boja, k=1.):
    """A small car that drives along u of its own axes."""
    f = Rama(q,x,d,z,a,k)
    f.block(0,0,.1,.66,.27,.1,boja)
    way = lambda a,b,w,z: [(a,-w,z),(b,-w,z),(b,w,z),(a,w,z)]
    rings(f,[way(-.24,.17,.128,.15),way(-.17,.08,.108,.232)],'smoke',caps=False)
    rings(f,[way(-.17,.08,.108,.232),way(-.16,.07,.1,.245)],boja)
    for u in (-.2,.21):
        f.tube((u,-.142,.055),(u,.142,.055),.055,'Черно',n=8)
    for s in (-1,1):
        f.block(.331,s*.09,.115,.008,.05,.03,'Фенер')
        f.block(-.331,s*.1,.12,.008,.05,.03,'c8473a')


def trolej(q, x, d, z, a, boja):
    """A plain trolleybus."""
    f = Rama(q,x,d,z,a)
    f.block(0,0,.27,1.8,.37,.37,'f3eee2')
    f.block(0,0,.13,1.81,.38,.12,boja)
    f.block(-.1,0,.485,1.2,.28,.06,'Ламарина')
    for s in (0,1):
        g = Rama(f,0,0,0,s*pi)
        for k in range(8):
            quad(g,-.775+.2214*k,-.19,.24,.18,.17,'honey' if k%3 else 'cool')
    for s in (-1,1):
        f.block(s*.9,0,.32,.012,.32,.16,'cool')
        f.tube((.1,s*.07,.5),(-.95,s*.09,.86),.009,'Черно',n=3)
        for u in (-.6,.55):
            f.tube((u,s*.15,.07),(u,s*.192,.07),.07,'Черно',n=9)


KOLI = ('c8473a','f4efe4','3f6f9e','2f4d74','e9b44c','9aa0a4','f4efe4','4f8f6a','7a2f2a','2c2f38')
for x,s,k in ((-24.6,1,0),(-21.8,1,1),(-20.6,-1,2),(-17.3,-1,3),(-15.9,1,4),(-12.4,1,5),(-11.2,-1,0),(12.2,1,6),(13.6,-1,7),(14.9,1,2),(19.3,-1,1),(21.5,1,8),(23.2,-1,9),(24.8,1,4)):
    d = 13.48 if s > 0 else 14.55
    kola(ulici,x,d,zemya(d)+.045,0. if s > 0 else pi,KOLI[k])
trolej(ulici,17.6,13.46,.045,0.,'b8372f')
trolej(ulici,-14.1,14.6,zemya(14.6)+.045,pi,'2f6f9e')
for i,s,v,k in ((0,1,4.4,0),(0,-1,6.2,1),(0,1,9.5,6),(0,-1,12.6,3),(0,1,17.,4),(0,-1,21.,2),(0,1,27.,1),(0,-1,33.,0),(-1,1,3.4,2),(-1,-1,6.4,6),(1,-1,3.,4),(1,1,5.6,5),(1,-1,10.4,1),(2,1,3.6,0),(2,-1,6.8,6),(-2,-1,4.4,3),(-2,1,8.,1)):
    # The traffic keeps to the right: away from the viewer on the right-hand side.
    x, d = mjasto(SHIR*i+s*(.62 if i == 0 else .32),v)
    kola(ulici,*nad(x,d,.05),s*pi/2-.0,KOLI[k],razmer(d))


def fener(q, x, d, z, h, *, dvoen=False, glava='Фенер'):
    """A street lamp with one or two arms, or a park lamp with a globe."""
    q.vertical(x,d,z,z+.1*h,.028,'Желязо',n=6)
    q.vertical(x,d,z,z+h,.014,'Желязо',n=5)
    if dvoen:
        for s in (-1,1):
            q.tube((x,d,z+.94*h),(x+s*.3,d,z+h),.01,'Желязо',n=4)
            q.block(x+s*.33,d,z+h,.17,.08,.03,'Желязо')
            q.block(x+s*.33,d,z+h-.022,.13,.06,.014,glava)
    else:
        lathe(q,x,d,[(z+h,.02),(z+h+.03,.055),(z+h+.09,.06),(z+h+.13,.02)],glava,8)


for x in (-24.5,-20.,-15.6,-11.6,12.3,16.4,20.6,24.8):
    fener(ulici,x,12.75,0.,1.45,dvoen=True)
    lamp(f'Булевард {x:.0f}',xyz(x,12.7,1.5),30.,.12,'ffc070')
for i in (-2,-1,0,1,2):
    for v in (4.,8.8,13.6,18.4):
        for s in (-1,1):
            x, d = mjasto(SHIR*i+s*(1.18 if i == 0 else .72),v)
            if d < 30.:
                fener(ulici,*nad(x,d),1.05*razmer(d))
for v,s in ((5.,1),(10.,-1),(16.,1),(25.,-1),(36.,1)):
    x, d = mjasto(s*.9,v)
    lamp(f'Авеню {v:.0f}',xyz(*nad(x,d,1.3)),26.*razmer(d)**2,.12,'ffc070')
for i,v in ((-1,5.),(1,5.),(1,13.),(-1,14.),(2,6.),(-2,14.)):
    x, d = mjasto(SHIR*i,v)
    lamp(f'Улица {i} {v:.0f}',xyz(*nad(x,d,1.3)),22.*razmer(d)**2,.12,'ffc070')


# --- Opera house, church, mosque ---------------------------------------------------------------------------------------
group('16  •  Опера и храмове')
def arka(q, u, y, z, w, h, m, n=8):
    """The outline of an arched window on the wall v = y."""
    r = w/2
    q.face([(u-r,y,z),(u+r,y,z)]+[(u+r*cos(pi*k/n),y,z+h-r+r*sin(pi*k/n)) for k in range(n+1)],m)


def prozorec(q, u, y, z, w, h, steklo, ramka='Мазилка бяла'):
    arka(q,u,y-.008,z-.03,w+.08,h+.07,ramka)
    arka(q,u,y-.016,z,w,h,steklo)
    quad(q,u-.06*w,y-.022,z,.016,h-.02,'Дограма')


def kupol(q, u, v, z, r, rise, tones, n=24, steps=7, seam=0.):
    """A dome of standing sheets."""
    rows = [(r*cos(1.5*k/steps),z+rise*sin(1.5*k/steps)) for k in range(steps+1)]
    for i in range(n):
        a, b = tau*i/n, tau*(i+1)/n
        for (r0,z0),(r1,z1) in zip(rows,rows[1:]):
            q.face([(u+r0*cos(a),v+r0*sin(a),z0),(u+r0*cos(b),v+r0*sin(b),z0),(u+r1*cos(b),v+r1*sin(b),z1),(u+r1*cos(a),v+r1*sin(a),z1)],tones[i%len(tones)])
            if seam and not i%2:
                q.tube((u+r0*cos(a),v+r0*sin(a),z0),(u+r1*cos(a),v+r1*sin(a),z1),seam,'Фалц',n=4)


def krast(q, u, v, z, h):
    q.block(u,v,z+h/2,.026,.026,h,'Злато')
    q.block(u,v,z+.68*h,.5*h,.022,.028,'Злато')


def operata(x, d, z):
    """A white modern house: a row of slender pillars under a deep slab, a lit foyer behind it, the stage tower on top."""
    q = Rama(hramove,x,d,z)
    W, H, P0 = 5.1, 2.2, .24
    q.block(0,2.1,.0,W+.7,4.9,2*P0,'Гранит')
    for k in range(4):
        t = P0-.055*(k+1)
        q.block(0,-.405-.11*k,t-.2,W+.3,.11,.4,'Мрамор сив')
    for i in range(10):
        q.block((i-4.5)*.535,.1,P0+H/2,.13,.2,H,'Мрамор')
    s = P0+H
    q.block(0,.66,s+.15,W+.4,1.8,.3,'Мрамор')
    q.block(0,.66,s+.33,W+.24,1.64,.06,'Мрамор сив')
    for i in range(37):
        q.block((i-18)*.142,-.25,s+.15,.05,.02,.22,'Мрамор топъл')
    q.block(0,1.22,P0+H/2,W-.06,.2,H,'Черно')
    for i in range(9):
        for k,(a,h) in enumerate(((.06,.62),(.74,.62),(1.42,.68))):
            quad(q,(i-4)*.535,1.112,P0+a,.46,h,zar.choice(('honey','amber','honey','honey','curtain')))
    for i,m in ((0,'c02c2a'),(2,'e2ab3c'),(6,'e2ab3c'),(8,'c02c2a')):   # long cloths without a word on them
        q.block((i-4)*.535,.06,s-.86,.3,.012,1.6,m)
    q.block(0,3.,1.38,W,3.3,2.86,'Мрамор топъл')
    b = 2.81
    for sgn in (-1,1):                                             # the two sides
        f = Rama(q,0,3.,0,sgn*pi/2)
        for i in range(6):
            quad(f,(i-2.5)*.5,-W/2-.008,.6,.3,1.72,'Мрамор')
            quad(f,(i-2.5)*.5,-W/2-.016,.64,.22,1.64,zar.choice(('cool','honey','smoke','amber')))
        f.block(0,-W/2-.02,b-.08,3.3,.06,.12,'Мрамор')
    q.block(0,3.05,b+.34,4.2,2.8,.7,'Мрамор')
    for i in range(24):
        q.block((i-11.5)*.175,1.64,b+.32,.06,.03,.6,'Мрамор топъл')
    q.block(0,3.05,b+.71,4.3,2.9,.05,'Мрамор топъл')
    q.block(0,3.55,b+1.4,2.6,1.7,1.4,'Мрамор топъл')
    for i in range(14):
        q.block((i-6.5)*.19,2.69,b+1.42,.07,.03,1.24,'Мрамор')
    for sgn in (-1,1):
        f = Rama(q,0,3.55,0,sgn*pi/2)
        for i in range(9):
            f.block((i-4)*.19,-1.31,b+1.42,.07,.03,1.24,'Мрамор')
    q.block(0,3.55,b+2.12,2.72,1.82,.06,'Мрамор')
    q.block(0,3.55,b+2.156,2.5,1.6,.02,'Ламарина')
    for u,v,w in ((-1.6,3.6,.4),(1.65,3.2,.46),(-1.65,2.6,.34)):
        q.block(u,v,b+.85,w,.36,.24,'Ламарина')
    q.block(0,2.3,b+.78,2.4,.5,.09,'cool')


def carkvata(x, d, z):
    """An Orthodox church seen from the north: apses on the left in the east, the bell tower on the right over the entrance."""
    q = Rama(hramove,x,d,z)
    st, iv, pk = 'Мазилка крем', 'Червена ивица', 'Мед'
    def steni(u, v, w, l, h):
        q.block(u,v,h/2-.3,w,l,h+.6,st)
        for k in range(1,int(h/.3)):
            q.block(u,v,.3*k+.06,w+.016,l+.016,.055,iv)
        q.block(u,v,h-.03,w+.14,l+.14,.09,'Мазилка бяла')
    steni(0,1.35,3.3,2.5,1.95)
    steni(-.15,1.35,1.42,3.1,2.3)
    g = Rama(q,0,1.35,0,pi/2)
    pokriv2(g,0,0,2.5,3.3,2.02,.5,pk,st,.1)
    pokriv2(q,-.15,1.35,1.42,3.1,2.36,.5,pk,st,.1)
    for v,r,h in ((1.35,.8,1.7),(.45,.42,1.3),(2.25,.42,1.3)):     # apses
        lathe(q,-1.68,v,[(-.3,r),(h,r)],st,16)
        for k in range(1,int(h/.3)):
            lathe(q,-1.68,v,[(.3*k+.03,r+.008),(.3*k+.09,r+.008)],iv,16)
        lathe(q,-1.68,v,[(h,r+.07),(h+.05,r+.07),(h+.5*r,.3*r),(h+.58*r,.03)],pk,16)
        for a in (-2.7,-1.9,-1.1):
            prozorec(Rama(q,-1.68,v,0,a+pi/2),0,-r*cos(pi/16)-.012,.55*h,.14*r/.8,.5*r+.1,'amber')
    for u in (-1.18,.86,1.28):
        prozorec(q,u,.1-.008,1.,.2,.62,zar.choice(('honey','amber')))
    for u in (-.38,-.15,.08):
        prozorec(q,u,-.2-.008,1.05+(.12 if u == -.15 else 0.),.17,.78,'honey')
    arka(q,-.15,-.215,2.42,.24,.26,'Мазилка бяла')
    arka(q,-.15,-.224,2.45,.17,.2,'amber')
    n = 12                                                         # drum and dome
    lathe(q,-.15,1.35,[(2.3,.86),(2.62,.86),(2.66,.76),(3.22,.76)],st,n,pi/n)
    for k in range(n):
        prozorec(Rama(q,-.15,1.35,0,tau*k/n),0,-.76*cos(pi/n)-.002,2.74,.16,.42,'honey' if k%2 else 'amber')
    lathe(q,-.15,1.35,[(3.2,.8),(3.25,.88),(3.3,.88),(3.33,.8)],'Мазилка бяла',24)
    kupol(q,-.15,1.35,3.33,.8,.68,('Мед','Мед стара'),24)
    lathe(q,-.15,1.35,[(3.98,.12),(4.14,.1),(4.2,.13),(4.3,.03)],'Злато',10)
    krast(q,-.15,1.35,4.28,.34)
    t = 2.12                                                       # bell tower
    steni(t,1.35,1.02,1.02,3.1)
    for k in (0,1,3):
        f = Rama(q,t,1.35,0,k*pi/2)
        prozorec(f,0,-.51-.008,1.5,.22,.7,'cool')
        prozorec(f,0,-.51-.008,.75,.16,.42,'cool')
    z = 3.12
    for a in (-1,1):
        for c in (-1,1):
            q.block(t+a*.37,1.35+c*.37,z+.35,.2,.2,.7,st)
    q.block(t,1.35,z+.3,.5,.5,.6,'Черно')
    q.block(t,1.35,z+.05,.96,.96,.12,'Мазилка бяла')
    lathe(q,t,1.35-.3,[(z+.3,.12),(z+.36,.11),(z+.5,.07),(z+.54,.02)],'Бронз',10)
    for k in (0,1,3):
        f = Rama(q,t,1.35,0,k*pi/2)
        archivolt(f,0,-.475,z+.44,.26,.2,.09,.1,'Мазилка бяла',10)
    q.block(t,1.35,z+.78,1.06,1.06,.17,st)
    q.block(t,1.35,z+.89,1.16,1.16,.06,'Мазилка бяла')
    lathe(q,t,1.35,[(z+.9,.44),(z+1.18,.44)],st,8,pi/8)
    lathe(q,t,1.35,[(z+1.16,.5),(z+1.21,.5),(z+1.4,.4),(z+1.58,.2),(z+1.7,.05)],'Мед',16)
    krast(q,t,1.35,z+1.66,.32)


def dzhamijata(x, d, z):
    """The old mosque: a square of stone and brick under a single wide dome covered with lead, a low porch in front of it."""
    q = Rama(hramove,x,d,z)
    W, H = 3.9, 1.8
    q.block(0,0,H/2-.3,W-.02,W-.02,H+.6,'Градеж')
    for k in (0,1,3):
        f = Rama(q,0,0,0,k*pi/2)
        ivici(f,-W/2,W/2,-W/2,-.3,H,faza=.32)
        for u in (-1.15,1.15) if k == 0 else (-1.2,0.,1.2):
            if k:
                quad(f,u,-W/2-.01,.34,.42,.56,'Мрамор топъл')
                quad(f,u,-W/2-.018,.39,.32,.46,'cool')
            prozorec(f,u,-W/2-.004,1.16,.24,.44,'honey','Мрамор топъл')
        f.block(0,-W/2,H+.02,W+.1,.1,.1,'Мрамор топъл')
    q.block(0,0,H+.05,W-.05,W-.05,.1,'Олово')
    n = 8                                                          # eight sides carry the dome
    lathe(q,0,0,[(H+.05,2.04),(H+.52,2.04)],'Градеж',n,pi/n)
    lathe(q,0,0,[(H+.5,2.06),(H+.56,2.12),(H+.61,2.12),(H+.66,1.95)],'Мрамор топъл',n,pi/n)
    for k in range(n):
        prozorec(Rama(q,0,0,0,tau*k/n),0,-2.04*cos(pi/n)-.004,H+.17,.2,.3,'amber','Мрамор топъл')
    kupol(q,0,0,H+.64,1.88,1.34,('Олово','Олово старо'),32,9,seam=.021)
    top = H+.64+1.33
    lathe(q,0,0,[(top-.02,.13),(top+.03,.1),(top+.07,.03),(top+.13,.055),(top+.19,.02),(top+.23,.035),(top+.28,.012),(top+.36,.01)],'Злато',8)
    archivolt(q,0,-.012,top+.43,.06,.06,.022,.024,'Злато',12,radians(125),radians(415))
    v = -W/2-.5                                                    # the porch
    q.block(0,v+.02,.4,W-.3,.92,1.4,'Мазилка бяла')
    for u in (-1.32,-.66,.66,1.32):
        prozorec(q,u,v-.44,.36,.36,.62,'honey','Мрамор топъл')
    arka(q,0,v-.448,.08,.56,1.,'Мрамор топъл')
    arka(q,0,v-.456,.08,.42,.9,'Дъски')
    q.add([(-W/2+.02,v-.6,1.08),(W/2-.02,v-.6,1.08),(W/2-.02,v+.46,1.42),(-W/2+.02,v+.46,1.42),(-W/2+.02,v-.6,1.02),(W/2-.02,v-.6,1.02)],[(0,1,2,3),(4,5,1,0)],'Олово')
    for s in (-1,1):
        q.face([(s*(W/2-.15),v-.44,1.05),(s*(W/2-.15),v+.47,1.05),(s*(W/2-.15),v+.47,1.4)][::s],'Мазилка бяла')


surface('Мед стара','5f8f7c',.45,.4,('446f5f',(2.,2.,2.4),.008))
surface('Олово старо','768da0',.42,.38,('586c7d',(1.6,1.6,2.2),.008))
hramove = city_parts()
OP = mjasto(-4.55,3.55)
operata(*OP,zemya(OP[1]+.6))
CK = mjasto(4.7,2.75)
carkvata(*CK,zemya(CK[1]+1.3))
DZ = mjasto(-12.75,10.9)
dzhamijata(*DZ,zemya(DZ[1]+.4))
hramove.draw('Опера и храмове',0,0,0)
for u in (-1.6,1.6):
    lamp(f'Опера колони {u:.0f}',xyz(OP[0]+u,OP[1]+.7,zemya(OP[1])+1.9),24.,.2,'ffcb88')
z = zemya(OP[1])
lamp('Опера кула',xyz(OP[0]-1.6,OP[1]+1.7,z+3.9),24.,.3,'ffd49a',xyz(OP[0],OP[1]+3.,z+4.4))
lamp('Опера кула 2',xyz(OP[0]+1.6,OP[1]+1.7,z+3.9),24.,.3,'ffd49a',xyz(OP[0],OP[1]+3.,z+4.4))
z = zemya(CK[1])
lamp('Църква купол',xyz(CK[0]-1.3,CK[1]-.7,z+2.9),26.,.3,'ffd49a',xyz(CK[0]-.1,CK[1]+1.3,z+3.5))
lamp('Църква камбанария',xyz(CK[0]+1.2,CK[1]-1.1,z+2.4),26.,.3,'ffd49a',xyz(CK[0]+2.1,CK[1]+1.3,z+3.6))
z = zemya(DZ[1])
lamp('Джамия купол',xyz(DZ[0]-2.4,DZ[1]-3.4,z+2.2),46.,.4,'ffd49a',xyz(*DZ,z+3.))
lamp('Джамия купол 2',xyz(DZ[0]+2.4,DZ[1]-3.4,z+2.2),46.,.4,'ffd49a',xyz(*DZ,z+3.))


# --- The town park with its pond --------------------------------------------------------------------------------------
group('17  •  Градски парк')
spokojna = material('Fjord').copy()                                # still water has a copy of its own
spokojna.name = 'Спокойна вода'
spokojna.node_tree.nodes['Bump'].inputs['Distance'].default_value = .005
_bs = spokojna.node_tree.nodes['Principled BSDF']
_bs.inputs['Roughness'].default_value = .06
_ramp = _bs.inputs['Base Color'].links[0].from_node.color_ramp
_ramp.elements[0].color, _ramp.elements[1].color = color('2f6470'), color('79aab0')
surface('Пяна','f6fafa',.35)
PU0, PU1, PV0, PV1 = -16.05, -10.02, 1.62, 13.9
grid_mesh('Field',6,14,lambda i,j: xyz(*nad(*mjasto(lerp(PU0,PU1,i/6),lerp(PV0,PV1,j/14)),.05)),'Трева')
EZ = (-11.75,17.7,2.75,1.28)                                       # the pond: middle and half axes


def brjag(a, k=1.):
    """The shore, k times the size of the pond."""
    w = 1.+.09*sin(2*a+.6)+.06*sin(3*a+2.)
    return EZ[0]+EZ[2]*k*w*cos(a), EZ[1]+EZ[3]*k*w*sin(a)


vs, fs = [xyz(*nad(*brjag(tau*i/36,k),.075)) for k in (1.,.66,.33) for i in range(36)], []
for r in range(2):
    fs += [(36*r+i,36*r+(i+1)%36,36*r+36+(i+1)%36,36*r+36+i) for i in range(36)]
mesh('Езеро • вода',vs,fs+[tuple(range(72,108))],spokojna,True)
park = city_parts()
for i in range(36):                                                # stones along the shore
    x, d = brjag(tau*(i+.5)/36,1.035)
    Rama(park,x,d,zemya(d)+.07,tau*(i+.5)/36+pi/2).block(0,0,0,.36,.17,.13,zar.choice(('Варовик','Гранит','Мрамор стар')))
vs, fs = [], []
for i in range(41):
    for k in (1.18,1.42):
        vs.append(xyz(*nad(*brjag(tau*i/40,k),.066)))
    if i:
        fs.append((2*i-2,2*i-1,2*i+1,2*i))
mesh('Gravel',vs,fs,'Чакъл')
for a in (-2.6,-1.9,-1.2,-.5,.3,2.7):
    x, d = brjag(a,1.5)
    fener(park,x,d,zemya(d)+.05,.8)
for a in (-2.2,-1.55,-.9):                                         # benches look at the water
    x, d = brjag(a,1.36)
    f = Rama(park,x,d,zemya(d)+.05,pi)
    f.block(0,0,.075,.34,.1,.02,'Дъски')
    f.block(0,.055,.14,.34,.014,.07,'Дъски')
for x,d,a in ((-12.9,17.5,.4),(-10.6,18.1,2.5)):                   # rowing boats
    f = Rama(park,x,d,zemya(d)+.075,a)
    vs = [(-.24,0,.02),(-.12,-.09,.0),(.12,-.09,.0),(.26,0,.03),(.12,.09,.0),(-.12,.09,.0)]
    rings(f,[[(u*.8,v*.8,0.) for u,v,_ in vs],[(u,v,.07+w) for u,v,w in vs]],('c8473a','f4efe4')[x > -12])
lamp('Парк',xyz(-11.4,15.6,1.2),24.,.15,'ffc070')
lamp('Парк 2',xyz(-14.9,18.2,.6),20.,.15,'ffc070')


def fontan(q, x, d, z, r, h):
    """A round basin with a bowl and low jets."""
    lathe(q,x,d,[(z-.1,r),(z+.15,r),(z+.15,r-.08),(z+.02,r-.08)],'Мрамор топъл',24,caps=False)
    lathe(q,x,d,[(z,.12*r),(z+.26*h,.08*r),(z+.5*h,.1*r),(z+.56*h,.3*r),(z+.6*h,.32*r),(z+.6*h,.05)],'Мрамор',14)
    vs = [xyz(x+(r-.07)*cos(tau*i/24),d+(r-.07)*sin(tau*i/24),z+.1) for i in range(24)]
    mesh('Фонтан • вода',vs,[tuple(range(24))],spokojna,True)
    for i in range(10):
        a = tau*i/10
        way = [(x+k*r*cos(a),d+k*r*sin(a),z+w*h) for k,w in ((.24,.6),(.36,.82),(.5,.72),(.62,.4),(.7,.12))]
        for p,e in zip(way,way[1:]):
            q.tube(p,e,.011,'Пяна',n=3)
    q.tube((x,d,z+.6*h),(x,d,z+1.15*h),.02,'Пяна',.006,n=5)


fontan(park,-10.6,15.75,zemya(15.75)+.05,.62,.62)
lamp('Фонтан',xyz(-10.6,15.0,.5),12.,.1,'ffe2b8')
park.draw('Паркът',0,0,0)
for x,d,h in ((-15.4,16.2,1.5),(-15.1,18.2,1.7),(-14.4,20.4,1.6),(-13.9,22.3,1.6),(-13.1,24.1,1.5),(-12.4,20.6,1.3),(-7.3,20.6,1.35),(-7.1,22.4,1.4),(-6.9,24.4,1.4),(-8.6,19.4,1.2),(-8.2,16.6,1.35),(-14.1,15.7,1.35),(-10.6,25.4,1.5),(-8.6,25.7,1.4)):
    lipa(x,d,h*1.12,grozd=20,n=9)


# --- Limes along the streets --------------------------------------------------------------------------------------------
for i in range(-3,4):
    v = 2.6
    while v < plan(0.,31.)[1]:
        for s in (-1,1):
            x, d = mjasto(SHIR*i+s*(pol_ulica(i)-.08),v+gora.uniform(-.1,.1))
            if abs(x) < 25.:
                lipa(x,d,razmer(d)*gora.uniform(1.2,1.42),grozd=9 if abs(i) < 3 else 7,n=8,leaf=1.,vej=2)
        v += 1.75
for k in range(30):
    x = -26.+1.8*k
    if min(abs(x-mjasto(SHIR*i,1.4)[0]) for i in range(-3,4)) > 1.7 and not -9.5 < x < 8.6:
        lipa(x,15.45,gora.uniform(1.15,1.35),grozd=11,n=8,leaf=1.,vej=2)
ulici.draw('Улици',0,0,0)


# --- The hill of the defenders ------------------------------------------------------------------------------------------
group('18  •  Паметник')
grid_mesh('Castle hill',56,18,lambda i,j: xyz(*mogila(tau*(56-i)/56,1.42*(j/18)**.8)),bd._matter('8b9d52',(NACH,.0,KRAJ,.24),.08,shade=.76,grain=.7))
x0, d0 = HULM[:2]
stalbi = city_parts()
n, y0, y1 = 34, d0-HULM[3]*.99, d0-1.62
for k in range(n):
    a, b = lerp(y0,y1,k/n), lerp(y0,y1,(k+1)/n)
    za, zb = visok(x0,a)+.05, visok(x0,b)+.05
    w = lerp(1.15,.86,k/n)*(1.16 if k in (0,11,12,22,23) else 1.)
    stalbi.face([(x0-w,a,za),(x0+w,a,za),(x0+w,b,zb),(x0-w,b,zb)],'Мрамор топъл')
    stalbi.face([(x0-w,a,za+.006),(x0+w,a,za+.006),(x0+w,a+.045,za+.01),(x0-w,a+.045,za+.01)],'Мрамор стар')
    for s in (-1,1):
        e = x0+s*(w+.05)
        stalbi.block(e,(a+b)/2,(za+zb)/2,.1,b-a+.01,.17,'Бетон')
        if k%5 == 3:
            stalbi.vertical(e,(a+b)/2,za,za+.4,.018,'Желязо',n=4)
            stalbi.vertical(e,(a+b)/2,za+.38,za+.49,.05,'Фенер',.05,n=6)
top = visok(x0,d0)
lathe(stalbi,x0,d0-.35,[(top-.5,1.95),(top+.045,1.95)],'Мрамор стар',36)
lathe(stalbi,x0,d0-.35,[(top,1.72),(top+.09,1.72)],'Мрамор топъл',36)
bd.put(stalbi,'Стълби',0,0,0,haze=.05,sky=.05)


def vojnik(q, h, puska):
    """A soldier of the militia of 1877: coat, round cap, rifle."""
    m = 'Бронз'
    for s in (-1,1):
        q.tube((s*.065*h,s*.05*h,0.),(s*.05*h,0.,.42*h),.05*h,m,.06*h,n=5)
    lathe(q,0,0,[(.32*h,.16*h),(.52*h,.105*h),(.78*h,.145*h),(.84*h,.05*h),(.88*h,.07*h),(.95*h,.072*h),(1.*h,.075*h),(1.03*h,.06*h)],m,8,stretch=.8)
    q.tube((-.14*h,0,.77*h),(-.17*h,-.12*h,.52*h),.036*h,m,.03*h,n=4)
    q.tube((.14*h,0,.77*h),(.16*h,-.16*h,.6*h),.036*h,m,.03*h,n=4)
    if puska:
        q.tube((.17*h,-.16*h,.12*h),(.1*h,-.1*h,1.16*h),.016*h,m,.01*h,n=4)


def zname(q, H):
    """The monument: a sheet of concrete that stands upright and waves like the flag of the militia."""
    n, m, vs, fs = 26, 46, [], []
    def at(s, t, side):
        a = -.70+.11*sin(tau*(.95*t+.12))
        b = .60+.25*sin(tau*(1.02*t-.14))+.16*t
        u = lerp(a,b,(s+1)/2)
        gyn = .19*sin(tau*(.72*s+1.05*t)+.4)*(.3+.7*sqrt(t))+.05*sin(tau*(1.9*s-.6*t))
        z = H*t*(1.-.055*(1-s)+.012*sin(pi*s))
        return u, gyn+side*(.12-.05*t), z
    for side in (-1,1):
        for i in range(n+1):
            for j in range(m+1):
                vs.append(at(2*i/n-1,j/m,side))
    N = (n+1)*(m+1)
    g = lambda i,j: i*(m+1)+j
    for i in range(n):
        for j in range(m):
            f = (g(i,j),g(i+1,j),g(i+1,j+1),g(i,j+1))
            fs += [f,tuple(N+k for k in f[::-1])]
    for j in range(m):
        fs += [(N+g(0,j),g(0,j),g(0,j+1),N+g(0,j+1)),(g(n,j),N+g(n,j),N+g(n,j+1),g(n,j+1))]
    for i in range(n):
        fs.append((g(i,m),g(i+1,m),N+g(i+1,m),N+g(i,m)))
    q.add(vs,fs,'Бетон')
    u, v, z = at(.05,.7,-1)
    for k in range(4):                                             # the cross of the flag, its arms widen outwards
        c, s = cos(k*pi/2), sin(k*pi/2)
        polygon(q,[(u+c*p-s*w,z+s*p+c*w) for p,w in ((.05,-.045),(.36,-.15),(.33,0.),(.36,.15),(.05,.045))],v-.07-.004*(k%2),.16,'Злато')
    lathe(Rama(q,u,v,z),0,0,[(-.09,.02),(-.05,.09),(.05,.09),(.09,.02)],'Злато',12)


pam = city_parts()
P1 = Rama(pam,0,0,.09)
zname(P1,5.4)
P1.block(0,-.95,.14,2.9,.5,.28,'Гранит')
P1.block(0,-.95,.29,2.98,.56,.03,'Мрамор стар')
for k in range(7):                                                 # seven figures in a row
    vojnik(Rama(P1,-1.2+.4*k,-.95+(.06 if k%2 else -.03),.305,zar.uniform(-.25,.25)),.66+.05*(k == 3),k%3 != 1)
bd.put(pam,'Паметник 1877',x0,d0,top,haze=.05,sky=.05)
for s in (-1,1):
    lamp(f'Паметник {s}',xyz(x0+s*1.55,d0-1.75,visok(x0,d0-1.75)+.3),64.,.12,'ffe0b0',xyz(x0,d0,top+3.4))
lamp('Паметник войници',xyz(x0,d0-2.6,visok(x0,d0-2.6)+.5),16.,.1,'ffd49a',xyz(x0,d0-.9,top+.8))
lamp('Паметник стълби',xyz(x0,d0-5.,visok(x0,d0-5.)+1.),14.,.2,'ffc070')


# --- The plain of Thrace -----------------------------------------------------------------------------------------------
# Painted. The fields are laid out on the ground (X across, Y away, in heights of the eye), so that all their edges run to the
# same vanishing point as the avenues.
group('19  •  Тракийска низина')
VDAL, VKRAJ = .52, .3866
MGLA = (78.,.02,172.,.34)


def dalech(v):
    return 78.+94.*max(0.,(VDAL-v)/(VDAL-VKRAJ))**1.15


def pole(u, v, h=0.):
    """A point of the plain from its place in the frame, h frame metres above the ground."""
    d = dalech(v)
    x, z = lente.at(u,v,d)
    return x, d, z+h/.91/lente.scale(d,z)


def niva(X, Y):
    return U0+X/Y, VIDIK+1/(48.28*Y)


polja, gorichki, selishta = city_parts(), city_parts(), city_parts()
sejach = Random(1878)
KULTURI = {'слънчоглед':('ffd200','f5bf00','98a42c'), 'жито':('f3d774','e6c254','fae69c'), 'лавандула':('7a4fcb','6238b4','8b9458'), 'роза':('f27aa4','e2588c','74984a'),
           'люцерна':('6f9a34','5a852c','86ac48'), 'угар':('b8865a','a2734a','c49a6e'), 'трева':('93a53c','7f9334','a5b34e')}
TEGLO = {'слънчоглед':30,'жито':24,'лавандула':13,'роза':12,'люцерна':14,'угар':7,'трева':8}
REDJ = (.148,.24,.33,.40,.47,.55,.65,.77,.91,1.08,1.3,1.56,1.9,2.35,3.139)
goren = [None]*400
for Y0,Y1 in zip(REDJ,REDJ[1:]):
    shir = .42 if Y0 < .6 else .56 if Y0 < 1. else 1. if Y0 < 1.8 else 1.8
    X, last, k = -29.*Y1, None, 0
    while X < 29.*Y1:
        w = shir*sejach.uniform(.7,1.5)
        if X < -.1 < X+w:
            w = -.1-X+1e-6
        if abs(X+.1) < 1e-4:
            polja.face([pole(*niva(a,b)) for a,b in ((-.1,Y0),(.1,Y0),(.1,Y1),(-.1,Y1))],bd._matter('8b878c',MGLA,.1,shade=.92,grain=.3))
            X = .1
            continue
        what = sejach.choices([v for v in TEGLO if v not in (last,goren[k])],[TEGLO[v] for v in TEGLO if v not in (last,goren[k])])[0]
        last = goren[k] = what
        a, b, c = KULTURI[what]
        n = 5 if Y0 < 1. else 3 if Y0 < 1.7 else 1
        for i in range(n):
            m = (a,b,a,c,a)[i] if n > 3 else (a,b,a)[i] if n > 1 else a
            polja.face([pole(*niva(p,q)) for p,q in ((X+w*i/n,Y0),(X+w*(i+1)/n,Y0),(X+w*(i+1)/n,Y1),(X+w*i/n,Y1))],bd._matter(m,MGLA,.1,shade=.86,grain=.24))
        X, k = X+w, k+1
polja.draw('Valley • Ниви',0,0,0).visible_shadow = False


def dyrvo(u, v, r, tone=None, vis=1.):
    """A crown on the plain, r in frame metres."""
    x, d, z = pole(u,v)
    r /= lente.scale(d,z)
    lathe(gorichki,x,d,[(z-.1*r,.35*r),(z+.45*r*vis,.98*r),(z+1.2*r*vis,.8*r),(z+1.9*r*vis,.12*r)],bd._matter(tone or sejach.choice(('4f6b34','5f7d3c','45603a','718a45')),MGLA,.1,shade=.7,grain=.6),6)


for k in range(26):                                                # poplars along the road, and hedges between fields
    Y = .42*1.075**k
    for s in (-1,1):
        u, v = niva(s*.15,Y)
        dyrvo(u,v,.052/Y,'5a7a3a',1.5)
for k in range(44):
    Y, X = sejach.uniform(.42,1.7), 0.
    X = sejach.uniform(-24.,24.)*Y
    L, a = sejach.uniform(.25,.9), sejach.random() < .6
    for i in range(sejach.choice((5,7,9))):
        X1, Y1 = (X+.09*i,Y) if a else (X,Y+.05*i)
        u, v = niva(X1+sejach.uniform(-.015,.015),Y1)
        if abs(u-U0) > .4 and v > VKRAJ+.001:
            dyrvo(u,v,sejach.uniform(.03,.06)/Y1)
for k in range(90):                                                # the river, a winding belt of willows
    t = k/89
    Y = .40*3.8**t
    u, v = niva(-1.9*Y-.55+.24*sin(7*t)+.1*sin(19*t),Y)
    if v > VKRAJ+.001:
        dyrvo(u,v,sejach.uniform(.045,.07)/Y,sejach.choice(('4c6a36','5b7a3e','6f8f4a')))


def selo(u, v, n, seed):
    """A village with red roofs round a white church."""
    r = Random(seed)
    Y = 1/(48.28*(v-VIDIK))
    X = (u-U0)*Y
    kk = sorted(((r.gauss(0,.17),r.gauss(0,.05)) for _ in range(n)),key=lambda p: -p[1])
    for i,(a,b) in enumerate(kk):
        p, q = niva(X+a,Y+b)
        x, d, z = pole(p,q)
        s = r.uniform(.075,.1)/(Y+b)/lente.scale(d,z)
        f = Rama(selishta,x,d,z,r.uniform(-.5,.5))
        f.block(0,0,.2*s,s,.8*s,.6*s,bd._matter(r.choice(('f3e6cc','eed3ae','f6efe2','e4b99a')),MGLA,.1,shade=.9,grain=1.))
        rings(f,[[(u1*.56*s,v1*.48*s,.5*s) for u1,v1 in ((-1,-1),(1,-1),(1,1),(-1,1))],[(u1*.22*s,v1*.04*s,.86*s) for u1,v1 in ((-1,-1),(1,-1),(1,1),(-1,1))]],bd._matter(r.choice(('b64a2c','a5432a','c65f3a')),MGLA,.1,shade=.8,grain=1.))
        if i%3 == 0:
            dyrvo(p+r.uniform(-.1,.1),q-.0006,.045/(Y+b))
    x, d, z = pole(*niva(X,Y))
    s = .1/Y/lente.scale(d,z)
    f = Rama(selishta,x,d,z)
    f.block(0,0,.8*s,.34*s,.34*s,1.7*s,bd._matter('f8f2e4',MGLA,.1,shade=.92,grain=1.))
    lathe(f,0,0,[(1.65*s,.25*s),(2.*s,.16*s),(2.5*s,.01*s)],bd._matter('6f9a88',MGLA,.1),8)


for k,(u,v,n) in enumerate(((-6.4,.4135,22),(-11.4,.4105,20),(3.6,.4085,22),(-17.4,.4150,24),(13.6,.4120,22),(18.6,.4060,20),(-1.7,.4010,14),(11.2,.3995,14),(-20.6,.4020,14))):
    selo(u,v,n,k)
for u,v,r in ((-3.2,.4075,.62),(-2.3,.4095,.4),(4.9,.4155,.7),(-14.2,.4125,.66),(15.9,.4035,.5),(-8.9,.4180,.56)):   # burial mounds
    x, d, z = pole(u,v)
    k = lente.scale(d,z)
    r /= k
    lathe(selishta,x,d,[(z-.1*r,1.04*r),(z+.1*r,.92*r),(z+.24*r,.72*r),(z+.35*r,.46*r),(z+.41*r,.2*r),(z+.42*r,.02*r)],bd._matter('9cab52',MGLA,.1,shade=.8,grain=.6),18)
    rr = .085/k
    lathe(selishta,x,d,[(z+.38*r,.2*rr),(z+.4*r+.5*rr,.2*rr),(z+.4*r+.8*rr,rr),(z+.4*r+1.7*rr,.9*rr),(z+.4*r+2.5*rr,.15*rr)],bd._matter('4f6b34',MGLA,.1,shade=.7,grain=.6),7)


def relsa(t):
    """The railway: a straight line across the plain."""
    return lerp(-28.,28.,t), lerp(.4222,.4182,t)


for k in range(40):
    a, b = relsa(k/40), relsa((k+1)/40)
    for h0,h1,m in ((-.03,.035,'9b8d7a'),(.035,.05,'6f6a68')):
        selishta.face([pole(*a,h0),pole(*b,h0),pole(*b,h1),pole(*a,h1)],bd._matter(m,MGLA,.1,shade=.9,grain=.5))
for k in range(70):
    a = relsa((k+.5)/70)
    selishta.face([pole(a[0]-.007,a[1],.05),pole(a[0]+.007,a[1],.05),pole(a[0]+.007,a[1],.25),pole(a[0]-.007,a[1],.25)],bd._matter('77787c',MGLA,.1,shade=.9,grain=.5))
for k in range(7):                                                 # a train: a red engine and white carriages
    u = -5.6+.62*k
    v = relsa((u+28.)/56.)[1]-.0002
    for a,b,h0,h1,m in ((0.,.59,.06,.22,'c23a2c' if k == 6 else 'f2efe8'),(.04,.55,.125,.175,'33495f'),(0.,.59,.06,.085,'a52f28' if k < 6 else '7a2420')):
        o = -.00006*(h0 > .1)-.00006*(h1 < .1)
        p = [pole(u+a,v,h0),pole(u+b,v,h0),pole(u+b,v,h1),pole(u+a,v,h1)]
        selishta.face([(x,d-(.3 if m != 'f2efe8' and m != 'c23a2c' else 0.),z) for x,d,z in p],bd._matter(m,(78.,.12,172.,.3),.1,shade=.94,grain=.5))
gorichki.draw('Valley • Горички',0,0,0).visible_shadow = False
selishta.draw('Valley • Села',0,0,0).visible_shadow = False

# The power stations of the Maritsa basin.
UC, VC = -7.3, .4005
x, d, z = pole(UC,VC)
km = .91*lente.scale(d,z)
for k,(du,h,s) in enumerate(((-1.55,1.02,.9),(-.72,.98,.8),(.1,1.,.9))):
    a, e, w = pole(UC+du,VC+.0002*k)
    bd.put(bd.cooling_tower(h/km,tone='d6d0c8',steam=s/km),f'Марица охладител {k}',a,e,w,haze=.36,paint=True,sky=.1)
for k,(du,h,s) in enumerate(((1.02,2.2,.8),(1.62,2.2,0.),(2.2,1.7,.6))):
    a, e, w = pole(UC+du,VC+.0002)
    bd.put(bd.chimney(h/km,r=.045/km,steam=s/km),f'Марица комин {k}',a,e,w,haze=.34,paint=True,sky=.1)
cent = city_parts()
for a,w,h in ((1.1,.7,.42),(1.72,.62,.5),(.62,.4,.26),(2.25,.5,.3),(-2.2,.4,.16)):
    p, e, w0 = pole(UC+a,VC+.0006)
    cent.block(p,e,w0+.5*h/km-.1,w/km,.5/km,h/km+.2,'c4c2bd')
    cent.block(p,e-.26/km,w0+.62*h/km,.8*w/km,.02/km,.1*h/km,'7f95a5')
bd.put(cent,'Марица цехове',0,0,0,haze=.36,paint=True,sky=.1)


# --- Far beyond the town ------------------------------------------------------------------------------------------------
group('20  •  Хоризонт')
bd.mountains('Родопи',[(-40,.5),(-13,.36),(-9,.42),(-5,.62),(-1.5,.7),(2,.86),(5,.92),(8,1.18),(11,1.32),(14,1.6),(17.5,1.72),(21,2.),(26,1.9),(40,1.6)],d=214.,foot=.386,haze=.52,sky=.1,rugged=.42,treeline=1.4,seed=6)
bd.hills('Ниски хълмове',[(-40,.3),(-24,.4),(-17,.5),(-12,.34),(-6,.2),(0,.16),(6,.26),(12,.42),(18,.6),(24,.46),(40,.3)],d=182.,foot=.3868,haze=.3,sky=.1,seed=9)
bd.hills('Сакар',[(-40,1.1),(-26,1.36),(-21,1.5),(-17,1.3),(-13.4,.86),(-10,.42),(-6,.26),(0,.3),(6,.42),(12,.5),(18,.62),(24,.7),(40,.7)],d=196.,foot=.3865,haze=.36,seed=4)


# --- Limes, lavender and roses round the forum -------------------------------------------------------------------------
group('21  •  Липи и цветя')
for x,d,h in ((-23.6,9.6,4.),(-20.2,7.7,3.5),(-16.,9.4,3.7),(-26.,5.2,4.1),(13.9,9.4,3.6),(17.4,10.2,3.3),(23.9,8.8,4.),(26.4,3.4,4.1),(14.6,3.6,2.9),(25.4,-13.4,3.8),
              (-24.9,-24.6,4.2),(-27.,-15.8,3.9),(20.4,-27.8,4.4),(24.4,-24.4,4.),(-13.6,7.4,2.5),(-19.8,-29.6,4.)):
    lipa(x,d,h,0.,grozd=round(24+4.5*h),n=13,leaf=.78,cvjat=.4)

BILKI = ('5f7a3a','7f9a4c','9aa862','98a583','9a7ad6','7f5cc4','b79ee8','e4517c','f28fae','f7d3d8','d8332f','f6ead2','c9242a','b9b466')
cvetja, pole2 = Batch([foliage('Билка '+h,h) for h in BILKI]), Random(1879)
TREVA, LAVANDULA, ROZA, MAK = (0,1,2,13), (4,5,6), (7,8,9,10,11), (10,12)


def stryk(x, d, z, a, h, w, idx, lean=.25):
    """One upright leaf or spike."""
    p = xyz(x,d,z)
    tip = xyz(x+lean*h*cos(a),d+lean*h*sin(a),z+h)
    t = xyz(cos(a+1.4),sin(a+1.4),0)*w/2
    cvetja.face([p-t*.5,p+t*.5,p.lerp(tip,.62)+t,tip,p.lerp(tip,.62)-t],idx)


def lavandula(x, d, r):
    for k in range(5):
        a = 1.26*k+pole2.random()
        stryk(x+.4*r*cos(a),d+.4*r*sin(a),0.,a,r*.95,r*.62,pole2.choice((2,3)),.55)
    for k in range(9):
        a = 2.4*k+pole2.random()
        f = .75*sqrt((k+.5)/9)
        stryk(x+f*r*cos(a),d+f*r*sin(a),r*.45,a,r*pole2.uniform(1.,1.35),r*.34,pole2.choice(LAVANDULA),.4*f+.1)


def cvjat(x, d, z, r, idx):
    """A blossom: a small cup that shows its face to the sky and to the viewer."""
    p, n = xyz(x,d,z), 5
    w = pole2.random()
    ring = [p+xyz(r*cos(tau*k/n+w),r*sin(tau*k/n+w)*.8,r*(.6+.5*sin(tau*k/n+w))) for k in range(n)]
    cvetja.face(ring,idx)


def rozov_hrast(x, d, r, ton):
    for k in range(9):
        a = 2.4*k+pole2.random()
        f = .8*sqrt((k+.5)/9)
        stryk(x+f*r*cos(a),d+f*r*sin(a),0.,a,r*pole2.uniform(.9,1.35),r*.62,pole2.choice((0,1,1,2)),.5)
    for k in range(9):
        a = 2.4*k+pole2.random()
        f = .95*sqrt((k+.5)/9)
        cvjat(x+f*r*cos(a),d+f*r*sin(a),r*(1.3-.35*f+pole2.uniform(-.1,.12)),r*.34,ton if pole2.random() < .85 else pole2.choice(ROZA))


for j in range(9):                                                 # lavender in rows along the near walk
    v = -25.7-.74*j
    u = -28.
    while u < 13.4:
        x, d = forum(u+pole2.uniform(-.04,.04),v+pole2.uniform(-.04,.04))
        if abs(x) < 25.5 and d > -34. and not -4.6 < u < -2.9:
            lavandula(x,d,pole2.uniform(.2,.25))
        u += .4
ROZ = (19.3,3.2)                                                   # the round rose garden on the right
for r,n,w in ((1.55,24,1),(2.1,32,1),(3.15,48,1),(3.7,56,1)):
    for i in range(n):
        a = tau*(i+.5)/n
        if min(abs((a-b+pi)%tau-pi) for b in (0.,pi/2,pi,1.5*pi))*r < .5:
            continue
        ton = ROZA[(int(4*a/tau)+(r > 2.5)*2)%5]
        rozov_hrast(ROZ[0]+r*cos(a),ROZ[1]+r*sin(a),.25,ton)
for s in (0,1):                                                    # beds along the walks on the right
    for k in range(42):
        x, d = forum(17.2+.42*k,(-4.7 if s else -2.05)-.0*k+pole2.uniform(-.06,.06)-.0035*k*k*(k > 26)*.4)
        if abs(x) < 25.5:
            rozov_hrast(x,d,.24,ROZA[(k//7+2*s)%5])
for k in range(30):
    x, d = forum(17.4+.44*k,-24.4-.09*k)
    if abs(x) < 25.5:
        rozov_hrast(x,d,.25,ROZA[(k//6)%5])
        x, d = forum(17.4+.44*k,-25.-.09*k)
        rozov_hrast(x,d,.25,ROZA[(k//6)%5])
vs, fs = [], []                                                    # gravel between the beds, no two pieces on top of each other
def dyga(r, b):
    e = asin(.32/r)
    return [xyz(ROZ[0]+r*cos(a),ROZ[1]+r*sin(a),0.) for a in (b*pi/2+lerp(e,pi/2-e,i/10) for i in range(11))]


vs += [p for b in range(4) for p in dyga(1.22,b)]
fs.append(tuple(range(44)))
for b in range(4):
    k = len(vs)
    vs += dyga(2.44,b)+dyga(2.82,b)
    fs += [(k+i,k+11+i,k+12+i,k+1+i) for i in range(10)]
    k, c, s = len(vs), cos(b*pi/2), sin(b*pi/2)
    vs += [xyz(ROZ[0]+c*r-s*w,ROZ[1]+s*r+c*w,0.) for r,w in ((1.22*cos(asin(.32/1.22)),-.32),(4.2,-.32),(4.2,.32),(1.22*cos(asin(.32/1.22)),.32))]
    fs.append((k,k+1,k+2,k+3))
mesh('Gravel',vs,fs,'Чакъл')


def tufa(x, d, mak):
    for k in range(4):
        stryk(x+pole2.uniform(-.06,.06),d+pole2.uniform(-.06,.06),0.,pole2.uniform(0,tau),pole2.uniform(.12,.26),.05,pole2.choice(TREVA),.4)
    for k in range(mak):
        a, h = pole2.uniform(0,tau), pole2.uniform(.18,.3)
        x1, d1 = x+pole2.uniform(-.16,.16), d+pole2.uniform(-.16,.16)
        stryk(x1,d1,0.,a,h,.02,0,.1)
        cvjat(x1+.1*h*cos(a),d1+.1*h*sin(a),h,.075,pole2.choice(MAK))


for k in range(420):                                               # grass and poppies in the joints, thicker at the edges
    s = pole2.choice((-1,1))
    if k%3:
        u, v = s*(VOL-abs(pole2.gauss(0,.8))-.2), pole2.uniform(DOLU,-3.4)
    elif k%2 or k%12 == 0:
        u, v = pole2.uniform(-VOL,VOL), DOLU+1.+abs(pole2.gauss(0,.7))
    else:
        u, v = pole2.uniform(-10.,10.), pole2.uniform(-21.,-11.)
    v = .92*round(v/.92)
    tufa(*forum(u,v),pole2.choice((0,1,2,3)) if k%3 or k%2 else pole2.choice((0,0,1)))
for k in range(620):                                               # poppies on the lawns, in drifts
    if k%14 == 0:
        while True:
            q = pole2.uniform(-24.,24.), pole2.uniform(-27.,10.)
            u, v = vav_forum(*q)
            if abs(u) > VOL+.8 and not ULICA[0]-.6 < u < ULICA[1]+.5 and not (hypot(u,v) < 16. and v > -.5) and hypot(q[0]-ROZ[0],q[1]-ROZ[1]) > 4.4:
                break
    x, d = q[0]+pole2.gauss(0,.75), q[1]+pole2.gauss(0,.55)
    if not na_aleja(*vav_forum(x,d)):
        tufa(x,d,pole2.choice((1,2,3)))
cvetja.flush('Terrace flowers • лавандула, рози и макове')


# --- People, lamps and benches in the archaeological park ---------------------------------------------------------------
group('22  •  Посетители')
hora = city_parts()
LJATO = ('f4efe4','e9b44c','7fb0c8','d9826b','f6f1e6','c8473a','9ec2a0','f0d27a','3f6f9e','e7a3b4')


def razhodka(x, d, a, h=.52, z=0.):
    zhena = zar.random() < .5
    chovek(Rama(hora,x,d,z,a),h*zar.uniform(.92,1.06),dreha=zar.choice(LJATO),dolu=zar.choice(TAMNO+('d8cbb0','b7a684')),roklja=zar.choice(LJATO) if zhena else None)


for u,v,a,n in ((-5.6,-12.4,2.4,2),(-1.2,-15.6,.3,3),(5.2,-12.6,-2.,2),(-9.9,-19.4,1.2,2),(1.4,-20.6,2.9,2),(6.4,-17.,.8,2),(-5.4,-18.8,-.6,1),(9.9,-9.4,2.2,2),(14.2,-14.6,.2,2),(14.8,-19.4,3.,2),(15.3,-25.,.1,1),
                (14.4,-5.4,3.,2),(-13.8,-24.1,1.6,2),(-20.,-24.2,-1.5,1),(-2.,-24.3,1.5,2),(8.4,-24.2,-1.6,2),(20.4,-3.3,1.6,2),(26.6,-3.4,-1.5,1),(-17.,-12.2,1.5,2),(22.4,-19.4,-1.6,2),(28.,-20.6,1.5,1),(-9.6,-9.,-1.2,1)):
    for k in range(n):
        x, d = forum(u+.42*k*cos(a+1.2),v+.42*k*sin(a+1.2))
        razhodka(x,d,a+zar.uniform(-.3,.3)-FI,.36 if n == 3 and k == 2 else .52)
for a,r in ((.4,2.62),(1.9,2.62),(3.6,2.62),(5.1,2.62),(2.9,.9)):
    razhodka(ROZ[0]+r*cos(a),ROZ[1]+r*sin(a),a+zar.choice((0,pi)))
lathe(hora,*ROZ,[(0,.42),(.1,.42),(.1,.3),(.62,.26),(.68,.34),(.74,.34)],'Мрамор топъл',12)
statuja(Rama(hora,0,0),*ROZ,.74,.2,1.05)


def pejka(q, x, d, a):
    f = Rama(q,x,d,0.,a)
    for k in range(3):
        f.block(0,-.08+.065*k,.2,.95,.05,.025,'Дъски')
    for k in range(2):
        f.block(0,.12+.02*k,.29+.09*k,.95,.02,.06,'Дъски')
    for s in (-1,1):
        f.block(s*.38,.02,.1,.04,.24,.2,'Желязо')


for u,v,a in ((-10.4,-25.1,0.),(2.2,-25.1,0.),(-19.4,-25.1,0.),(24.4,-2.3,0.),(30.,-2.4,0.),(19.6,-20.4,pi)):
    x, d = forum(u,v)
    pejka(hora,x,d,a-FI)
for a in (.79,2.36,3.93,5.5):
    pejka(hora,ROZ[0]+2.64*cos(a),ROZ[1]+2.64*sin(a),a+pi/2 if a < pi else a-pi/2)
SVETI = ((-22.4,-23.2),(-14.6,-23.2),(-6.4,-25.3),(6.4,-25.3),(17.2,-9.4),(17.1,-18.),(21.6,-2.2),(29.,-4.8),(12.2,-23.4),(-14.4,-11.),(17.2,-1.2),(-20.,-13.4))
for u,v in SVETI:
    x, d = forum(u,v)
    fener(hora,x,d,0.,1.55)
for u,v in SVETI[1::2]+SVETI[4:5]:
    x, d = forum(u,v)
    lamp(f'Парков фенер {u:.0f}',xyz(x,d-.12,1.62),30.,.1,'ffc070')
fener(hora,ROZ[0]+1.,ROZ[1]-2.64,0.,1.4)
lamp('Розариум',xyz(ROZ[0]+1.,ROZ[1]-2.8,1.5),26.,.1,'ffc070')
hora.draw('Посетители',0,0,0)

# Light on the stage, the seats and the marble.
for k,(u,v,h,tu,tv) in enumerate(((-6.4,-3.2,4.1,-2.2,-6.6),(6.5,-3.5,4.1,2.2,-6.6),(-6.3,-9.3,3.7,-2.6,-6.4),(6.3,-9.3,3.7,2.6,-6.4))):
    x, d = forum(u,v)
    a, b = forum(tu,tv)
    lamp(f'Сцена {k}',xyz(x,d,h),380.,.35,'ffdcaa',xyz(a,b,.6))
for u,v,tu,tv,p in ((-3.6,-.9,-4.6,5.4,95.),(3.6,-.9,4.6,5.4,95.),(0.,1.2,0.,8.2,95.)):
    x, d = forum(u,v)
    a, b = forum(tu,tv)
    lamp(f'Места {u:.0f}',xyz(x,d,3.4),p,.6,'ffcf94',xyz(a,b,2.2))
lamp('Оркестър',xyz(*forum(0.,1.2),2.6),26.,.4,'ffd8a0')
for u,v,p in ((-9.8,-6.2,24.),(-9.8,-14.8,24.),(9.8,-20.4,24.),(-7.,-20.8,20.)):
    lamp(f'Колони {u:.0f} {v:.0f}',xyz(*forum(u,v),.5),p,.2,'ffc478')
lamp('Порта',xyz(*forum(14.6,-14.2),.5),40.,.3,'ffc070',xyz(*forum(14.6,-11.4),2.8))
lamp('Порта отвътре',xyz(*forum(14.6,-10.2),1.6),16.,.2,'ffb060')

twigs.draw('Crown clusters • клони',0,0,0)
crowns.flush('Crown clusters')['breeze'] = .34

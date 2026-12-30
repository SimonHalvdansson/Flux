"""Tilburg. John Körmeling's drawbridge Den Ophef across the Piushaven, looking west-north-west (290 degrees) from the harbour mouth.

The harbour runs to the west (265 degrees), so it leaves to the left behind the bridge, and the evening sun stands on the left.
Moved in from the right: the Heuvel church (314 degrees), the station and the LocHal, the TextielMuseum, the wind turbines
and the drift sands of Loon. Drawn without photographs: the white steel, the height of the glass room and its letters are assumptions.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import aim_camera

pitch, distance, target = 11.5, 200., 3.2
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from civic import lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments

lot, peil = Random(1923), -.55            # the harbour was dug in 1923. The water lies this far below the quay
lens = bd.Lens()
grond = lens.recede(4.,0.,178.,.408)      # one ground from the harbour to the horizon

for name,tone,shade in (
        ('Wit','f3efe4','d9d3c5'), ('Creme','eadfc6','cdbf9f'), ('Klinkers','a5806c','7d5b4b'), ('Kade','b89d8d','93776a'), ('Stoep','bdb3a6','998f84'),
        ('Arduin','a3a5a4','7c8082'), ('Asfalt','77767b','5b5a60'), ('Fietspad','b4553c','8f412e'), ('Gras','86a352','5c7b3a'), ('Beton','cfcabf','aaa499'),
        ('Vlonder','a98a63','7c6244'), ('Grind','c2b8a4','9a907e'), ('Plein','b5a89a','8f8378'), ('Shed','969a9c','70757a'), ('Dakgrind','a9a49c','85807a'),
        ('Sedum','8a9560','6d6b45'), ('Dakleer','5f6166','494b50'), ('Aarde','7b5c47','5b4234')):
    surface(name,tone,.82,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,shade in (('Baksteen','a9573f','7b3a2a'), ('Baksteen donker','83463a','5a2f27'), ('Baksteen licht','c0835f','955c42'), ('Baksteen bruin','8d6650','664636'),
                        ('Baksteen geel','cdae82','a58658'), ('Kaaimuur','8f6455','66463b')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade in (('Pannen','bf5f3f','8b3f2b'), ('Pannen donker','914c39','663326'), ('Pannen zwart','55565d','383a41'), ('Leien','5f6b79','404b58')):
    city_bond(surface(name,tone,.72,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
for name,tone,rough,metal in (
        ('Brugwit','f6f4ee',.42,.05), ('Gietijzer','2c3536',.45,.35), ('Lijn','f1ecdf',.6,0.), ('Rood','c8392c',.5,0.), ('Rubber','26282b',.8,0.),
        ('Eik','7a5638',.6,0.), ('Teer','2a2b30',.5,.05), ('Zink','9aa3a8',.45,.2), ('Haag','4f6f3a',.9,0.), ('Zeil','fbf3e0',.7,0.),
        ('Scheepsgroen','2f5a45',.45,.05), ('Scheepsrood','8f2f28',.45,.05), ('Scheepsblauw','2b4b70',.45,.05), ('Scheepsgrijs','6f7b84',.45,.05),
        ('Mosterd','e0ab3e',.5,0.), ('Goud','f0bd55',.3,.7), ('Antraciet','3c4249',.5,.1), ('NS geel','f4c327',.45,.05), ('NS blauw','27407c',.45,.05),
        ('Roest','a4583a',.7,.05), ('Balustrade','a9bcc4',.25,.15), ('Zonnepaneel','232c42',.3,.3)):
    surface(name,tone,rough,metal)


def gloed(name, tone, glas=None, **kracht):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,tone,.6 if glas is None else .3,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',kracht[m],f)


gloed('Zaallicht','ffdca6',day=.62,evening=1.25,dusk=1.5,night=1.35,dawn=1.)
gloed('Lichtraam','ffb868',day=.12,evening=.8,dusk=1.1,night=1.,dawn=.6)
for name,tone in (('Hallicht','ffb868'),('Hallicht warm','ff9f48')):       # the tall windows of the mills are dark by day
    gloed(name,tone,'52636c',day=.03,evening=.78,dusk=1.,night=.95,dawn=.7)
gloed('Letterrood','e2362a',day=.35,evening=.75,dusk=.9,night=1.1,dawn=.7)
ruiten = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey','cool','amber')


class Vak(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.hoek = turn+(into.hoek if isinstance(into,Vak) else 0.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Vak) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def glad(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def stappen(a, b, stap):
    n = max(1,round(abs(b-a)/stap))
    return [a+(b-a)*i/n for i in range(n+1)]


group('09  •  Piushaven')
GX, GD, BA = 3., -3., .363                # the middle of the gap below the bridge, and the turn of the road
KOP, MOND = 42., -76.                     # the head of the harbour, and the canal beyond the frame


def koers(s):
    """How far the harbour points to the left of the line of sight, s metres beyond the bridge."""
    return BA*glad((s+29.)/20.)-.21*(1-glad((s+46.)/15.))


def half(s):
    """Half the width of the water. It is narrow at the old swing bridge by the mouth."""
    return 5.5-2.5*glad((-41.-s)/6.)-.4*glad((s-2.)/6.)-.7*glad((s-10.)/30.)


midden = [(GX,GD)]
for i in range(round(-MOND*4)):
    x, d = midden[0]
    a = koers(-(i+.5)/4)
    midden.insert(0,(x+sin(a)/4,d-cos(a)/4))
for i in range(240):
    x, d = midden[-1]
    a = koers((i+.5)/4)
    midden.append((x-sin(a)/4,d+cos(a)/4))


def haven(s, t=0.):
    """The point t metres right of the middle of the water, s metres beyond the bridge, and the course there."""
    q = min(max((s-MOND)*4,0.),len(midden)-1.001)
    i, a = int(q), koers(s)
    (x,d), (X,D) = midden[i:i+2]
    return x+(X-x)*(q-i)+t*cos(a), d+(D-d)*(q-i)+t*sin(a), a


def kade(s, kant, o=0.):
    """A point o metres inland of the quay. kant is -1 on the south bank, on the left, and 1 on the north bank."""
    return haven(s,kant*(half(s)+o))


def ligging(x, d):
    """The way back: metres beyond the bridge, metres from the water, negative inside it, and the bank."""
    i = min(range(0,len(midden),2),key=lambda i: hypot(midden[i][0]-x,midden[i][1]-d))
    s = MOND+i/4
    a = koers(s)
    t = (x-midden[i][0])*cos(a)+(d-midden[i][1])*sin(a)
    return s, abs(t)-half(s), 1 if t > 0 else -1


VAART = -13.5, .1                         # a sloop on its way in, and the ripples behind it
def golf(i, j):
    s = MOND+i*.33
    b = half(s)+.4
    t = -b+2*b*j/38
    x, d, _ = haven(s,t)
    h = sin(.9*x+.5*d)+.5*sin(.3*x-1.1*d)
    h = .01*cos(1.9*x-.7*d+h)+.005*sin(4.1*x+1.3*d+.6*h)+.003*sin(2.3*x-6.2*d)
    e = VAART[0]-1.-s
    if 0. < e < 14.:
        h += .035*exp(-((abs(t-VAART[1])-.16-.24*e)/.17)**2)*exp(-e/6.)
    return xyz(x,d,grond(d)+peil+h)


nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .018
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .09
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('24414a'), color('5b8390')
grid_mesh('Piushaven',round((KOP+.4-MOND)/.33),38,golf,'Fjord')


def smal(s, kant, o):
    """The street on the north bank narrows towards the old swing bridge."""
    return max(min(o,.3),o*(1-.45*glad((-40.-s)/6.)*(kant > 0 and o < 6.)))


def strook(p, ss, kant, o0, o1, z, m, delen=1):
    """A strip of ground along the quay between two distances from the water."""
    for a,b in zip(ss,ss[1:]):
        for i in range(delen):
            lo, hi = o0+(o1-o0)*i/delen, o0+(o1-o0)*(i+1)/delen
            pts = [kade(s,kant,smal(s,kant,o))[:2] for s,o in ((a,lo),(a,hi),(b,hi),(b,lo))][::kant]
            p.face([(x,d,grond(d)+z) for x,d in pts],m)


lengte = stappen(MOND,KOP,.8)
voor, achter = [s for s in lengte if s < .1], [s for s in lengte if s > -.7]
land, zerk, wand = city_parts(), city_parts(), city_parts()
for kant in (-1,1):
    strook(zerk,lengte,kant,0.,.3,0.,'Arduin')
    strook(land,voor,kant,.3,2.5,0.,'Kade')
    strook(land,voor,kant,2.5,4.6,0.,'Klinkers')
    strook(land,voor,kant,4.6,5.5,0.,'Stoep')
    strook(land,voor,kant,5.5,29.,0.,'Gras',4)
    strook(land,achter,kant,.3,3.6,0.,'Kade')
    strook(land,achter,kant,3.6,17.,0.,'Klinkers',3)
    for a,b in zip(lengte,lengte[1:]):
        q = [(*kade(s,kant)[:2],z) for s,z in ((a,peil-.4),(b,peil-.4),(b,0.),(a,0.))][::-kant]
        wand.face([(x,d,grond(d)+z) for x,d,z in q],'Kaaimuur')
A = koers(KOP)
kop = [kade(KOP,k)[:2] for k in (-1,1)]
wand.face([(x,d,grond(d)+z) for (x,d),z in ((kop[0],peil-.4),(kop[1],peil-.4),(kop[1],0.),(kop[0],0.))],'Kaaimuur')


def kopplein(t, v, z=0.):
    """A point on the square behind the head of the harbour."""
    x, d, _ = haven(KOP,t)
    x, d = x-v*sin(A), d+v*cos(A)
    return x, d, grond(d)+z


for t0,t1 in zip(stappen(-21.,21.,2.),stappen(-21.,21.,2.)[1:]):
    for v0,v1 in zip((0.,.3,2.,4.,6.,8.),(.3,2.,4.,6.,8.,10.)):
        (zerk if v0 == 0. else land).face([kopplein(t,v) for t,v in ((t0,v0),(t1,v0),(t1,v1),(t0,v1))],'Arduin' if v0 == 0. else 'Plein')


group('10  •  Weg')
weg = lambda p, u=0., v=0., w=0., turn=0.: Vak(Vak(p,GX,GD,0.,BA),u,v,w,turn)
GAT, DEK = 2.6, 3.1                       # half the span and half the width of the deck
BANEN = ((-DEK,-2.42,.055,'Stoep'), (-2.36,-1.66,.04,'Fietspad'), (-1.6,1.6,.03,'Asfalt'), (1.66,2.36,.04,'Fietspad'), (2.42,DEK,.055,'Stoep'))


def op_weg(u, v):
    return weg(None).point(u,v)[:2]


def baan(p, u0, u1, v0, v1, z, m, stap=1.5):
    """A strip along the road, laid on the ground."""
    us = stappen(u0,u1,stap)
    for a,b in zip(us,us[1:]):
        p.face([(x,d,grond(d)+z) for x,d in (op_weg(a,v0),op_weg(b,v0),op_weg(b,v1),op_weg(a,v1))],m)


straat = city_parts()
for u0,u1 in ((-42.,-GAT-.06),(GAT+.06,44.)):
    baan(straat,u0,u1,-DEK-.1,DEK+.1,.025,'Beton')      # above the stone of the bridge, which ends at .02
    for v0,v1,z,m in BANEN:
        baan(straat,u0,u1,v0,v1,z,m)
    for u in stappen(u0+.6,u1-.6,1.):
        baan(straat,u-.22,u+.22,-.025,.025,.036,'Lijn')
for u0 in (-9.6,8.6):                     # crossings on either side of the bridge
    for i in range(9):
        baan(straat,u0,u0+1.1,-1.42+.33*i,-1.26+.33*i,.037,'Lijn')


group('11  •  Den Ophef')
def rooster(q, a, b, c, d, n, r, s, m='Brugwit', eind=True):
    """A lattice girder of n panels between the chords a-b and c-d. eind = False leaves its ends to the next girder."""
    op = lambda p, k, t: tuple(p[i]+(k[i]-p[i])*t for i in range(3))
    q.tube(a,b,r,m,n=6)
    q.tube(c,d,r,m,n=6)
    for i in range(n+1):
        if eind or 0 < i < n:
            q.tube(op(a,b,i/n),op(c,d,i/n),s,m,n=4)
        if i < n:
            p, k = ((c,d),(a,b)) if i%2 else ((a,b),(c,d))
            q.tube(op(*p,i/n),op(*k,(i+1)/n),s,m,n=4)


def leuning(q, a, b, h=.26, m='Brugwit', stap=.5):
    """A railing with two rails."""
    n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/stap))
    op = lambda t, w: (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t+w)
    for i in range(n+1):
        q.tube(op(i/n,0.),op(i/n,h),.013,m,n=4)
    for w in (.55*h,h):
        q.tube(op(0.,w),op(1.,w),.011,m,n=4)


p = city_parts()
brug = weg(p)
for s in (-1,1):                          # the abutments squeeze the harbour to a narrow gap
    L = 6.2-GAT
    brug.block(s*(GAT+L/2),0,-.63,L,2*DEK+1.5,1.2,'Kaaimuur')
    brug.block(s*(GAT+L/2),0,-.02,L+.06,2*DEK+1.56,.08,'Arduin')
    for w in (-1,1):                      # timber fenders lead the ships in
        v = w*(DEK+.62)
        for i in range(6):
            u = s*(GAT+.12+.05*i*i)
            brug.vertical(u,v+w*.62*i,-1.1,-.05+.03*i,.06,'Eik',n=6)
            if i:
                for z in (-.38,-.2):
                    brug.tube((s*(GAT+.12+.05*(i-1)**2),v+w*.62*(i-1),z),(u,v+w*.62*i,z),.045,'Eik',n=5)
        brug.vertical(s*(GAT+1.37),v+w*3.1,.1,.34,.03,'Rubber',n=6)
        brug.vertical(s*(GAT+1.37),v+w*3.1,.34,.44,.05,'e2362a' if s < 0 else '3fae62',n=6)
brug.block(0,0,-.07,2*GAT+.1,2*DEK,.16,'Zink')      # the deck
for v0,v1,z,m in BANEN:
    brug.block(0,(v0+v1)/2,z-.02,2*GAT,v1-v0,.04,m)
for u in (-1.7,-.6,.6,1.7):
    brug.block(u,0,.034,.44,.05,.012,'Lijn')
for u in (-GAT,GAT):
    brug.block(u,0,.062,.05,2*DEK,.02,'Gietijzer')
HOOG, VW = 6.2, DEK+.3
H, T, P2, P3 = (-5.75,.42), (2.5,.34), (-3.2,HOOG), (-8.7,HOOG)      # hinge, tip of the deck, the two upper corners
for v in (-VW,VW):
    at = lambda u, w: (u,v,w)
    rooster(brug,at(H[0]+.12,H[1]),at(P2[0]+.66,HOOG),at(H[0]-.12,H[1]+.2),at(P2[0],HOOG-.62),8,.1,.042)
    rooster(brug,at(H[0]-.12,H[1]),at(P3[0]-.2,HOOG),at(H[0]+.12,H[1]+.2),at(P3[0]+.46,HOOG-.62),8,.1,.042)
    rooster(brug,at(P3[0]-.2,HOOG),at(P2[0]+.66,HOOG),at(P3[0]+.46,HOOG-.62),at(P2[0],HOOG-.62),7,.1,.042,eind=False)
    a, b, c, d = at(P2[0]+.66,HOOG), at(T[0],T[1]+.62), at(P2[0]+.12,HOOG-.62), at(T[0]-.5,T[1]+.3)
    rooster(brug,a,b,c,d,12,.09,.038)
    brug.tube(at(*H),at(*T),.13,'Brugwit',n=8)
    brug.tube(at(T[0],T[1]),b,.09,'Brugwit',n=6)
    for i in range(1,6):                  # hangers down to the deck
        t = i/6
        u = c[0]+(d[0]-c[0])*t
        brug.tube(at(u,.4),at(u,c[2]+(d[2]-c[2])*t),.042,'Brugwit',n=5)
    brug.block(H[0],v,.1,1.1,.62,.5,'Beton')
    brug.tube((H[0],v-.2,H[1]+.1),(H[0],v+.2,H[1]+.1),.44,'Brugwit',n=18)
    brug.tube((H[0],v-.24,H[1]+.1),(H[0],v+.24,H[1]+.1),.2,'Rood',n=12)
for u,w in ((P3[0]-.2,HOOG),(P2[0]+.66,HOOG),((P2[0]+P3[0])/2+.2,HOOG),(P3[0]+.46,HOOG-.62),(P2[0],HOOG-.62)):
    brug.tube((u,-VW,w),(u,VW,w),.075,'Brugwit',n=6)
us = (P3[0]-.2,(P2[0]+P3[0])/2+.2,P2[0]+.66)
for a,b in zip(us,us[1:]):                # wind bracing in the top
    for s in (-1,1):
        brug.tube((a,-s*VW,HOOG),(b,s*VW,HOOG),.035,'Brugwit',n=4)
for s in (-1,1):
    leuning(brug,(-GAT-3.4,s*(DEK-.04),.07),(GAT+3.3,s*(DEK-.04),.07))

# The counterweight is a glass room above the road.
HU, HL, HW, HB, HT = -5.95, 5.2, 5.7, 3., 5.35
zaal = Vak(brug,HU,0.,0.)
zaal.block(0,0,HB-.06,HL+.1,HW+.1,.18,'Brugwit')
zaal.block(0,0,HB+.04,HL-.1,HW-.1,.03,'Eik')
zaal.block(0,0,HT+.05,HL+.22,HW+.22,.16,'Brugwit')
zaal.block(0,0,HT+.135,HL-.2,HW-.2,.02,'Dakgrind')
for u in (-1.6,0.,1.6):
    for v in (-1.5,1.5):
        zaal.block(u,v,HT+.18,.9,1.9,.1,'Brugwit')
        zaal.block(u,v,HT+.235,.78,1.78,.02,'cool')
zaal.block(0,HW/2-.3,(HB+HT)/2,HL-.5,.05,HT-HB-.1,'Zaallicht')      # light walls behind the letters
zaal.block(HL/2-.27,.36,(HB+HT)/2,.05,4.4,HT-HB-.1,'Zaallicht')
zaal.block(0,-.1,HT-.05,HL-.5,HW-.6,.03,'Zaallicht')
for v in (-HW/2,HW/2):
    for u in stappen(-HL/2,HL/2,.65):
        zaal.block(u,v,(HB+HT)/2,.04,.05,HT-HB,'Brugwit')
    zaal.block(0,v,HB+.5,HL,.035,.03,'Brugwit')
for u in (-HL/2,HL/2):
    for v in stappen(-HW/2,HW/2,.64):
        zaal.block(u,v,(HB+HT)/2,.05,.04,HT-HB,'Brugwit')
    zaal.block(u,0,HB+.5,.035,HW,.03,'Brugwit')
for u in (-1.6,0.,1.6):                   # hangers between the upper chords and the room
    for v in (-VW,VW):
        zaal.tube((u,v,HOOG-.6),(u,v*.86,HT+.1),.03,'Brugwit',n=4)
for u in (-1.8,-.6,.6,1.8):
    for v in (-1.9,0.,1.9):
        zaal.vertical(u,v,HB-.17,HB-.14,.09,'opal',n=8)


def letters(q, tekst, u, v, z, h, m, dik=.1):
    """Capitals of blocks, each given as rectangles in a box of height 1."""
    B, k = .19, h
    vorm = {'T':[(0,.81,.66,1),(.235,0,.425,.81)], 'I':[(0,0,B,1)], 'L':[(0,0,B,1),(B,0,.56,B)],
            'B':[(0,0,B,1),(B,0,.46,.18),(B,.41,.44,.59),(B,.82,.42,1),(.44,.08,.62,.46),(.42,.54,.6,.92)],
            'U':[(0,.1,B,1),(.43,.1,.62,1),(.08,0,.54,.2)],
            'R':[(0,0,B,1),(B,.38,.44,.56),(B,.82,.44,1),(.43,.44,.62,.94)],
            'G':[(0,.1,B,.9),(.08,0,.56,.19),(.08,.81,.58,1),(.42,.08,.61,.5),(.32,.36,.61,.52)]}
    breed = {'I':.19,'L':.56,'T':.66}
    for c in tekst:
        for i,(a,b,e,f) in enumerate(vorm[c]):       # each stroke a little deeper than the one before, none in the same plane
            q.block(u+k*(a+e)/2,v,z+k*(b+f)/2,k*(e-a),dik+.005*i,k*(f-b),m)
        if c == 'R':
            polygon(q,[(u+k*x,z+k*y) for x,y in ((.24,.4),(.45,0.),(.66,0.),(.45,.42))],v-dik/2-.01,dik,m)
        u += k*(breed.get(c,.62)+.13)


letters(zaal,'TILBURG',-1.55,-HW/2-.09,HB+1.34,.735,'Letterrood')
for i,(u,v,m) in enumerate(((-2.,-.9,'d9b23c'),(-1.2,-.6,'3f7fae'),(-.4,-.9,'4f9a6a'),(.4,-.6,'c65a8a'),(1.2,-.9,'e07f3f'),(2.,-.6,'7a5fa6'))):
    zaal.block(u,v,HB+.24,.4,.4,.36,'Wit')
    lathe(zaal,u,v,[(HB+.42,.15),(HB+.48,.18),(HB+.98,.08),(HB+1.,.04)],m,10)       # cones of yarn on show
p.draw('Den Ophef',0,0,0)

p = city_parts()                          # signals, barriers and the cabin of the bridge keeper
brug = weg(p)
for s in (-1,1):
    for w in (-1,1):
        u, v = (-9.9 if s < 0 else 4.4), w*(DEK+.28)
        brug.vertical(u,v,0.,1.05,.028,'Gietijzer',n=6)
        brug.block(u,v,.98,.09,.13,.3,'Rubber')
        for z,m in ((1.06,'e2362a'),(.9,'3c1512')):
            brug.vertical(u+s*.05,v-.0,z-.03,z+.03,.035,m,n=6)
        brug.block(u-s*.4,v,.22,.2,.2,.44,'Rood')
        for i in range(8):                # the raised boom
            brug.tube((u-s*.4,v-w*.03*i,.4+.3*i),(u-s*.4,v-w*.03*(i+1),.4+.3*(i+1)),.028,'Rood' if i%2 else 'Brugwit',n=5)
q = Vak(brug,6.9,-4.35)
q.block(0,0,.35,1.1,.9,.7,'Baksteen donker')
q.block(0,0,.94,1.02,.82,.5,'Lichtraam')
for u in (-.52,0.,.52):
    for v in (-.42,.42):
        q.block(u,v,.95,.05,.05,.54,'Wit')
q.block(0,0,1.24,1.36,1.16,.09,'Wit')
q.block(0,0,1.3,1.1,.9,.03,'Dakgrind')
p.draw('Brugwachter',0,0,0)


group('12  •  Onderdelen')
def zijden(q, w, l, grens=-.22):
    """The walls of a body of w x l that show now or from the last tab: frame, length, distance to the axis, number."""
    X = q.point(0.,0.)[0]/distance
    for k in range(4):
        a = q.hoek+k*pi/2
        if cos(a)-X*sin(a) > grens:
            yield Vak(q,0.,0.,0.,k*pi/2), (l if k%2 else w), (w if k%2 else l)/2, k


def vlak(f, u0, u1, z0, z1, y, m):
    """An upright panel."""
    f.face([(u0,y,z0),(u1,y,z0),(u1,y,z1),(u0,y,z1)],m)


def raam(f, u, y, z, w, h, lijst='Wit', fijn=1, glas=None, staand=1, liggend=0):
    """A window in the wall v = y. fijn = 2 adds a sill and bars."""
    k = .03
    vlak(f,u-w/2-k,u+w/2+k,z-k,z+h+k,y-.012,lijst)
    vlak(f,u-w/2,u+w/2,z,z+h,y-.021,glas or lot.choice(ruiten))
    if fijn > 1:
        f.block(u,y-.04,z-.045,w+.12,.07,.03,lijst)
        for i in range(staand):
            c = u+((i+1)/(staand+1)-.5)*w
            vlak(f,c-.011,c+.011,z,z+h,y-.028,lijst)
        for i in range(liggend):
            c = z+(i+1)/(liggend+1)*h
            vlak(f,u-w/2,u+w/2,c-.011,c+.011,y-.03,lijst)


def boograam(f, u, y, z, w, h, top, lijst='Creme', glas=None, staand=3, liggend=3, n=6):
    """A factory window under a flat arch."""
    glas = glas or lot.choice(ruiten)
    glas = {'honey':'Hallicht','curtain':'Hallicht','amber':'Hallicht warm'}.get(glas,glas)
    roede = 'Antraciet' if glas.startswith('Hallicht') else lijst      # dark steel bars before a lit room
    for k,e,m in ((.035,.012,lijst),(0.,.021,glas)):
        a = w/2+k
        pts = [(-a,-k),(a,-k)]+[(a*cos(pi*i/n),h-top+(top+k)*sin(pi*i/n)) for i in range(n+1)]
        f.face([(u+x,y-e,z+b) for x,b in pts],m)
    for i in range(staand):
        c = (i+1)/(staand+1)-.5
        vlak(f,u+c*w-.011,u+c*w+.011,z,z+h-top+top*sqrt(1-4*c*c)-.01,y-.028,roede)
    for i in range(liggend):
        c = z+(i+1)/(liggend+1)*(h-top)
        vlak(f,u-w/2,u+w/2,c-.011,c+.011,y-.03,roede)


def zadel(q, u, v, w, l, h, rise, dak, muur=None, over=.05, turn=0.):
    """A saddle roof over a body of w x l. The ridge runs along l."""
    r = Vak(q,u,v,h,turn)
    a, b, k = w/2, l/2, 2*rise/w
    for t in (-1,1):
        r.face([(t*(a+over),-t*b,-k*over),(t*(a+over),t*b,-k*over),(0,t*b,rise),(0,-t*b,rise)],dak)
        if muur:
            r.face([(t*a,t*(b-.02),0),(-t*a,t*(b-.02),0),(0,t*(b-.02),rise)],muur)


def schilddak(q, w, l, h, rise, dak, over=.07):
    """A hipped roof with its ridge along the longer side."""
    a, b = w/2+over, l/2+over
    e, f = max(.03,a-.85*b), max(.03,b-.85*a)
    voet = [(-a,-b),(a,-b),(a,b),(-a,b)]
    rings(q,[[(u,v,h-.05) for u,v in voet],[(u,v,h) for u,v in voet],
             [(s*e,t*f,h+rise) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]],dak)


def kapel(q, u, v0, t, h, k, w, f, muur, dak):
    """A dormer t metres up a roof of pitch k that starts at v0 and the height h."""
    v, z = v0+t, h+k*t
    back = v+f/k
    vlak(q,u-w/2,u+w/2,z,z+f,v,'Wit')
    raam(q,u,v,z+.16*f,.7*w,.68*f)
    q.face([(u+w/2,v,z),(u+w/2,back,z+f),(u+w/2,v,z+f)],muur)
    q.face([(u-w/2,v,z+f),(u-w/2,back,z+f),(u-w/2,v,z)],muur)
    q.block(u,(v+back)/2-.03,z+f+.02,w+.1,back-v+.06,.045,dak)


def schouw(q, u, v, z0, z1, w=.17):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,lot.choice(('Baksteen','Baksteen donker','Baksteen licht')))
    q.block(u,v,z1,w*1.3,w*1.6,.045,'Arduin')
    for s in (-1,1):
        q.block(u,v+s*.05,z1+.06,.06,.06,.09,'Pannen donker')


def luifel(f, u, y, z, w, uit, kleur, licht='Zeil', val=.2):
    """A striped awning."""
    n = max(2,round(w/.18))
    for i in range(n):
        a, b, m = u-w/2+w*i/n, u-w/2+w*(i+1)/n, kleur if i%2 else licht
        f.face([(a,y-uit,z-val),(b,y-uit,z-val),(b,y-.01,z),(a,y-.01,z)],m)
        f.face([(a,y-uit,z-val-.08),(b,y-uit,z-val-.08),(b,y-uit,z-val),(a,y-uit,z-val)],m)


def pui(f, y, span, h, kleur, uit=.55):
    """The glass front of a cafe under its awning."""
    n = max(2,round(span/.52))
    vlak(f,-span/2+.05,span/2-.05,.05,h,y-.012,'Antraciet')
    for i in range(n):
        a = (i-n/2)*(span-.1)/n
        vlak(f,a+.03,a+(span-.1)/n-.03,.1,h-.05,y-.021,('honey','amber','honey','cool')[lot.randrange(4)])
    f.block(0,y-.03,h+.06,span-.04,.05,.11,'Antraciet')
    luifel(f,0,y-.02,h+.02,span-.1,uit,kleur)


def voordeur(f, u, y, h, w=.26):
    f.block(u,y-.05,.03,w+.14,.14,.06,'Arduin')
    vlak(f,u-w/2-.03,u+w/2+.03,.06,h*1.3+.03,y-.012,'Wit')
    vlak(f,u-w/2,u+w/2,.06,h,y-.021,lot.choice(('2f4a3c','5a2f28','27384e','3c3a38','7a2f2b')))
    vlak(f,u-w/2,u+w/2,h+.03,h*1.3,y-.021,'honey')


def huis(p, x, d, turn, w, l, h, lagen, muur, dak, stijl='lijst', rise=None, *, lijst='Wit', fijn=2, cafe=None, kapellen=0, schouwen=1, band=None, zon=False):
    """A house of w x l on plan and h to the eaves. Its front looks towards -v. cafe is the colour of an awning."""
    q = Vak(p,x,d,grond(d),turn)
    s, a, b = h/lagen, w/2, l/2
    q.block(0,0,h/2-.3,w,l,h+.6,muur)
    for f,span,uit,k in zijden(q,w,l):
        n = max(1,round(span/(.8*s)))
        t, deur = span/n, lot.randrange(n)
        f.block(0,-uit,.05,span+.03,.05,.1,'Arduin')
        for j in range(lagen):
            if band and j:
                f.block(0,-uit,(j-.02)*s,span+.03,.03,.045,band)
            if cafe and j == 0 and k in (0,1,3):
                pui(f,-uit,span,.84*s,cafe,.55 if k == 0 else .4)
                continue
            for i in range(n):
                u = (i+.5)*t-span/2
                if k == j == 0 and i == deur:
                    voordeur(f,u,-uit,.62*s)
                elif k%2 == 0 or lot.random() < .7:
                    raam(f,u,-uit,(j+.24)*s,min(.5*t,.42*s),.54*s,lijst,fijn if k == 0 or fijn > 2 else 1)
    k = 0.
    if stijl == 'lijst':                  # the ridge along the street
        rise = rise or .4*l
        k = 2*rise/l
        zadel(q,0,0,l,w,h,rise,dak,muur,.07,pi/2)
        for f,span,uit,j in zijden(q,w,l):
            if j%2 and rise > .55:
                raam(f,0,-uit,h+.12*rise,.3*s,.42*s,lijst)
    elif stijl == 'punt':                 # the gable to the street
        rise = rise or .62*w
        zadel(q,0,0,w,l,h,rise,dak,muur,.06)
        for t in (-1,1):
            q.tube((t*(a+.05),-b-.02,h-.04),(0,-b-.02,h+rise+.02),.035,lijst,n=4)
        for u in ((-.17*w,.17*w) if w > 2. else (0.,)):
            raam(q,u,-b+.02,h+.14*rise,.3*s,.46*s,lijst,fijn)
    elif stijl == 'schild':
        rise = rise or .3*min(w,l)
        k = rise/(.85*min(w/2,l/2))
        schilddak(q,w,l,h,rise,dak)
    elif stijl == 'mansarde':
        rise = rise or .36*l
        voet, knik = [(-a-.05,-b-.06),(a+.05,-b-.06),(a+.05,b+.06),(-a-.05,b+.06)], [(-a,-b+.2),(a,-b+.2),(a,b-.2),(-a,b-.2)]
        rings(q,[[(u,v,h) for u,v in voet],[(u,v,h+.72*rise) for u,v in knik],
                 [(-a+.02,-.05,h+rise),(a-.02,-.05,h+rise),(a-.02,.05,h+rise),(-a+.02,.05,h+rise)]],dak)
        n = max(1,round(w/(.95*s)))
        for i in range(n):
            u = ((i+.5)/n-.5)*.92*w
            q.block(u,-b+.12,h+.36*rise,.4*s,.32,.56*rise,'Wit')
            raam(q,u,-b-.04,h+.16*rise,.26*s,.38*rise)
    else:                                 # flat, behind a parapet
        rise = 0.
        q.block(0,0,h+.05,w-.12,l-.12,.03,'Dakgrind')
        for u,v,g,e in ((0,-b+.05,w+.04,.12),(0,b-.05,w+.04,.12),(-a+.05,0,.12,l-.16),(a-.05,0,.12,l-.16)):
            q.block(u,v,h+.08,g,e,.18,lijst)
        q.block(.22*w,.12*l,h+.2,.24*w,.24*l,.3,'Zink')
        if zon:
            for i in range(3):
                for j in range(2):
                    q.face([(-.42*w+.24*i*w,-.3*l+.3*j*l,h+.1),(-.2*w+.24*i*w,-.3*l+.3*j*l,h+.1),(-.2*w+.24*i*w,-.1*l+.3*j*l,h+.24),(-.42*w+.24*i*w,-.1*l+.3*j*l,h+.24)],'Zonnepaneel')
    if stijl != 'plat':
        q.block(0,0,h-.03,w+.07,l+.07,.07,lijst)
        for i in range(schouwen):
            schouw(q,(.3 if i else -.34)*w*lot.uniform(.85,1.1),lot.uniform(.02,.2)*l,h+.1,h+rise+lot.uniform(.1,.3)*s)
    for i in range(kapellen if k else 0):
        kapel(q,((i+.5)/kapellen-.5)*.84*w,-b,.18*b,h,k,min(.62*s,.7*w/kapellen),.5*s,muur,'Zink')
    if zon and stijl == 'lijst':
        n, y = max(2,round(w/.55)), lambda t, o: (-b*(1-t)-.02-.6*o,h+rise*t+.8*o)
        for i in range(n):
            u, g = ((i+.5)/n-.5)*.86*w, .41*w/n
            (v0,z0), (v1,z1) = y(.3,.03), y(.84,.03)
            q.face([(u-g,v0,z0),(u+g,v0,z0),(u+g,v1,z1),(u-g,v1,z1)],'Zonnepaneel')
    return q


def pot(q, u, v, z, k=1.):
    """A flower pot with a round shrub."""
    lathe(q,u,v,[(z,.05*k),(z+.1*k,.065*k)],'Pannen donker',6)
    lathe(q,u,v,[(z+.08*k,.05*k),(z+.16*k,.1*k),(z+.25*k,.07*k),(z+.3*k,.01)],lot.choice(('Haag','7f9d50','c9566a','5f8f4a')),6)


def flat(p, x, d, turn, patroon, lagen, l=3.2, bw=1.05, sh=.6, muur='Baksteen', rand='Wit', hek='Balustrade', begane=.7, groen=True):
    """Flats with real loggias. patroon has one letter for each bay: L is a loggia, R a wall with a window."""
    q = Vak(p,x,d,grond(d),turn)
    n, D = len(patroon), .36
    w, H, y = n*bw, begane+lagen*sh, -l/2
    q.block(0,D/2,H/2-.3,w,l-D,H+.6,muur)
    for i in range(n+1):
        q.block((i-n/2)*bw,y+D/2,H/2-.25,.13,D,H+.5,muur)
    for j in range(lagen+1):
        q.block(0,y+D/2-.02,begane+j*sh,w+.16,D+.1,.075,rand)
    vlak(q,-w/2,w/2,.02,begane,y+D-.012,'Antraciet')
    for i,c in enumerate(patroon):
        u = (i+.5-n/2)*bw
        vlak(q,u-bw/2+.1,u+bw/2-.1,.06,begane-.08,y+D-.02,lot.choice(('honey','cool','curtain','amber')))
        for j in range(lagen):
            z = begane+j*sh+.035
            if c == 'R':
                q.block(u,y+D/2+.02,z+(sh-.07)/2,bw-.12,D-.05,sh-.07,muur)
                raam(q,u,y+.045,z+.12,.5*bw,.36*sh/.6,rand,1,None)
                continue
            vlak(q,u-bw/2+.06,u+bw/2-.06,z,z+sh-.08,y+D-.012,rand)
            for t,m in ((-.24,lot.choice(ruiten)),(.2,lot.choice(ruiten))):
                vlak(q,u+t*bw-.2*bw,u+t*bw+.2*bw,z+.04,z+sh-.14,y+D-.02,m)
            vlak(q,u-bw/2+.07,u+bw/2-.07,z+.03,z+.24,y+.0,hek)
            q.block(u,y,z+.25,bw-.12,.035,.025,rand)
            r = lot.random()
            if r < .4:
                pot(q,u+lot.choice((-.3,.3))*bw,y+.12,z,.85)
            elif r < .55:
                q.vertical(u+.1,y+.14,z,z+.36,.012,'Wit',n=4)
                q.vertical(u+.1,y+.14,z+.3,z+.38,.2,lot.choice(('c63a30','e0b64c','4f7f92','Zeil')),.02,n=7)
    for f,span,uit,k in zijden(q,w,l):
        if k:
            m = max(1,round((span-.3)/.95))
            for j in range(lagen):
                for i in range(m):
                    raam(f,((i+.5)/m-.5)*(span-.3)+(.12 if k == 1 else -.12),-uit,begane+j*sh+.14,.36,.34,rand,1)
    q.block(0,D/2,H+.05,w-.1,l-D-.1,.04,'Sedum' if groen else 'Dakgrind')
    for u,v,a,b in ((0,y+.05,w+.16,.14),(0,l/2-.03,w+.1,.1),(-w/2+.02,0,.1,l-.2),(w/2-.02,0,.1,l-.2)):
        q.block(u,v,H+.1,a,b,.16,rand)
    q.block(.2*w,.2*l,H+.24,.8,.7,.42,'Zink')
    for i in range(max(1,round(.45*w/.6))):
        for v in (-.12*l,.16*l):
            u = -.42*w+.6*i
            q.face([(u,v,H+.1),(u+.5,v,H+.1),(u+.5,v+.42,H+.27),(u,v+.42,H+.27)],'Zonnepaneel')
    return q


lichten = []


def lantaarn(p, x, d, h=1.1, watt=0., arm=0., turn=0.):
    """A lamp post, with a lantern on top or on an arm over the road."""
    z = grond(d)
    p.vertical(x,d,z,z+.14,.045,'Gietijzer',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.019,'Gietijzer',n=5)
    u, v = x+arm*cos(turn), d+arm*sin(turn)
    if arm:
        p.tube((x,d,z+h-.05),(u,v,z+h+.02),.014,'Gietijzer',n=4)
    lathe(p,u,v,[(z+h,.032),(z+h+.12,.058)],'opal',4,pi/4)
    lathe(p,u,v,[(z+h+.12,.074),(z+h+.18,.012)],'Gietijzer',4,pi/4)
    if watt:
        lichten.append(((u,v,z+h-.08),watt))


group('13  •  Schepen')
vlaggen = []
SPANT = (-.5,-.475,-.43,-.36,-.24,-.08,.1,.24,.33,.4,.45,.48,.5)


def romp(q, L, B, kleur, boord, boeg, hek, spiegel, band='Mosterd', dek='Eik', onder='Scheepsrood'):
    """A hull with its bow towards +u. boord is the height of the gunwale at the stern, in the waist and at the bow."""
    def breed(t):
        if t > .5-boeg:
            return max(.05,(1-((t-.5+boeg)/boeg)**2.3)**.6)
        return 1-(1-spiegel)*max(0.,(-.5+hek-t)/hek)**1.8

    def hoog(t):
        return boord[1]+(boord[2]-boord[1])*max(0.,(t-.05)/.45)**2+(boord[0]-boord[1])*max(0.,(-.1-t)/.4)**2

    def ring(k, z, g=1.):
        zij = [(t*L*g,.5*B*breed(t)*k,z(t)) for t in SPANT]
        return [(u,-v,h) for u,v,h in zij]+[(u,v,h) for u,v,h in zij[::-1]]
    rings(q,[ring(.7,lambda t: -.2,.95),ring(.93,lambda t: .02,.975)],onder,False)
    rings(q,[ring(.93,lambda t: .02,.975),ring(1.,lambda t: hoog(t)-.07)],kleur,False)
    rings(q,[ring(1.,lambda t: hoog(t)-.07),ring(1.05,lambda t: hoog(t)-.05,1.005),ring(1.05,hoog,1.005),ring(.92,hoog,.99)],band,False)
    for a,b in zip(SPANT,SPANT[1:]):
        q.face([(t*L*.99,s*.47*B*breed(t),hoog(t)-.05) for t,s in ((a,-1),(b,-1),(b,1),(a,1))],dek)
    return hoog


def luiken(q, u0, u1, b, z, m, rand='Teer'):
    """A hold under hatches that slope to both sides."""
    q.block((u0+u1)/2,0,z+.06,u1-u0,b,.18,rand)
    n, h = max(2,round((u1-u0)/.36)), b/2+.03
    for i in range(n):
        a, c, e = u0+(u1-u0)*i/n+.014, u0+(u1-u0)*(i+1)/n-.014, z+.16+.008*(i%2)
        q.face([(a,-h,e),(c,-h,e),(c,0,e+.09),(a,0,e+.09)],m)
        q.face([(c,h,e),(a,h,e),(a,0,e+.09),(c,0,e+.09)],m)
    q.face([(u0+.01,h,z+.15),(u0+.01,-h,z+.15),(u0+.01,0,z+.25)],rand)
    q.face([(u1-.01,-h,z+.15),(u1-.01,h,z+.15),(u1-.01,0,z+.25)],rand)


def hut(q, u, z, l, b, h, m, dak, glas='Lichtraam', over=.08):
    """A wheelhouse with windows all round."""
    q.block(u,0,z+.22*h,l,b,.44*h,m)
    q.block(u,0,z+.65*h,l-.04,b-.04,.42*h,glas)
    q.block(u,0,z+.93*h,l,b,.14*h,m)
    for s in (-1,0,1):
        for t in (-1,1):
            q.block(u+s*(l/2-.02),t*(b/2-.02),z+.65*h,.045,.045,.44*h,m)
    for s in (-1,1):
        q.block(u+s*(l/2-.02),0,z+.65*h,.045,.045,.44*h,m)
    q.block(u,0,z+h+.02,l+2*over,b+2*over,.05,dak)


def roef(q, u0, u1, b, z, h, m, dak, n=3, lijst='Eik'):
    """A low cabin with small windows."""
    u, l = (u0+u1)/2, u1-u0
    q.block(u,0,z+h/2,l,b,h,m)
    q.block(u,0,z+h+.02,l+.08,b+.1,.045,dak)
    for k in range(4):
        f, m_, uit = Vak(q,u,0,z,k*pi/2), (1 if k%2 else n), (l if k%2 else b)/2
        for i in range(m_):
            raam(f,((i+.5)/m_-.5)*(.7*b if k%2 else .92*l),-uit,.34*h,min(.26,.5*l/n),.4*h,lijst,1,lot.choice(('Lichtraam','cool','Lichtraam')))


def mast(q, u, z, h, giek=0., boeg=0., b=.6):
    q.vertical(u,0,z,z+h,.038,'Eik',.018,n=6)
    q.vertical(u,0,z+h,z+h+.06,.026,'Goud',n=6)
    if giek:
        q.tube((u-.08,0,z+.62),(u-giek,0,z+.84),.024,'Eik',n=5)
        q.tube((u-.12,0,z+.72),(u-.94*giek,0,z+.93),.07,'Zeil',.05,n=7)
        q.tube((u-giek,0,z+.84),(u,0,z+h-.08),.006,'Rubber',n=3)
    for a,c in ((boeg,0.),(u-.5,b),(u-.5,-b)):
        q.tube((u,0,z+h-.1),(a,c,z+.08),.006,'Rubber',n=3)


def zwaard(q, u, b, z):
    """The leeboards of a flat-bottomed ship."""
    for s in (-1,1):
        pts = [(u+.62*(1-cos(a))/2*1.5-.1,z-.36*sin(a)*(.6+.4*(1-cos(a))/2)) for a in (pi*i/8 for i in range(9))]
        q.face([(x,s*(b+.05),h) for x,h in (pts if s < 0 else pts[::-1])],'Eik')
        q.face([(x,s*(b+.015),h) for x,h in (pts[::-1] if s < 0 else pts)],'Eik')


def fiets(p, x, d, a, z=None, k=1.2, rijder=None):
    """A bicycle, with someone upright in the saddle if rijder names a coat."""
    q = Vak(p,x,d,grond(d)+.02 if z is None else z,a,k)
    m = rijder and '2f3a4c' or lot.choice(('2f3a4c','23262b','7a2f2b','3d6a72','c9c4b8','23262b','35506b'))
    for u in (-.088,.088):
        q.tube((u,-.006,.056),(u,.006,.056),.056,'Rubber',n=8)
    for a_,b_ in (((-.088,0,.056),(-.04,0,.15)),((-.04,0,.12),(.055,0,.14)),((-.02,0,.05),(.05,0,.13)),((.088,0,.056),(.055,0,.19)),((.05,-.045,.19),(.05,.045,.19))):
        q.tube(a_,b_,.008,m,n=3)
    if not rijder:
        q.block(-.045,0,.158,.05,.03,.016,'Rubber')
        return
    for s in (-1,1):
        q.tube((-.035,.018*s,.15),(.01+.015*s,.022*s,.04),.016,'2f3a4c',n=4)
        q.tube((-.02,.03*s,.25),(.05,.035*s,.185),.011,rijder,n=4)
    q.vertical(-.032,0,.14,.27,.034,rijder,.03,n=6)
    q.vertical(-.028,0,.27,.325,.02,'c98f68',.022,n=6)
    q.vertical(-.03,0,.305,.34,.026,lot.choice(('49342a','322a23','c9a279')),.016,n=6)


MATEN = {'sleper':(5.2,1.56),'luxe':(7.6,1.42),'kempenaar':(8.6,1.4),'tjalk':(6.4,1.66),'bol':(4.8,1.8),'steil':(6.2,1.5)}


def schip(p, s, kant, soort, kleur, keer=1, band='Mosterd', luik='Scheepsgroen', o=None, vlag=True, plank=True):
    """One of the old barges, moored along the quay. keer = 1 points its bow away from the viewer."""
    L, B = MATEN[soort]
    o = -(B/2+.16) if o is None else o
    x, d, a = kade(s,kant,o)
    q = Vak(p,x,d,grond(d)+peil,a+keer*pi/2)
    if soort == 'sleper':
        hoog = romp(q,L,B,kleur,(.36,.26,.7),.28,.26,.62,band,'Scheepsrood')
        roef(q,-.1*L,.2*L,.86,.22,.46,'Creme','Eik',3,'Eik')
        hut(q,.11*L,.7,.66,.74,.54,'Eik','Wit')
        lathe(q,-.05*L,0,[(.7,.17),(1.38,.15)],'Teer',12)
        lathe(q,-.05*L,0,[(1.06,.168),(1.2,.164)],'Rood',12)
        q.vertical(.02*L,0,1.2,2.1,.022,'Eik',n=5)
        q.vertical(-.2*L,0,.22,.5,.06,'Rubber',n=8)
        for u in (-.28*L,-.38*L):
            for (v0,z0),(v1,z1) in zip(((-.6,.28),(-.36,.56),(.36,.56)),((-.36,.56),(.36,.56),(.6,.28))):
                q.tube((u,v0,z0),(u,v1,z1),.025,'Creme',n=5)
        for t in (-.3,-.18,-.06,.06,.18,.29):
            for w in (-1,1):
                q.tube((t*L,w*.5*B,hoog(t)-.17),(t*L,w*(.5*B+.08),hoog(t)-.17),.1,'Rubber',n=9)
    elif soort == 'luxe':
        hoog = romp(q,L,B,kleur,(.46,.26,.78),.2,.2,.5,band)
        luiken(q,-.1*L,.29*L,.98,.2,luik)
        hut(q,-.19*L,.24,.7,.94,.74,'Eik','Wit')
        roef(q,-.45*L,-.26*L,.88,.32,.34,'Wit',luik,3)
        mast(q,.33*L,.3,1.9,.3*L,.47*L)
        q.tube((.41*L,-.24,.62),(.41*L,.24,.62),.08,'Gietijzer',n=8)
        fiets(q,-.36*L,.1,0.,.72,.9)
    elif soort == 'kempenaar':
        hoog = romp(q,L,B,kleur,(.44,.32,.5),.13,.15,.6,band)
        luiken(q,-.25*L,.36*L,1.04,.28,luik)
        hut(q,-.32*L,.3,.66,.98,.7,'Wit','Eik')
        roef(q,-.48*L,-.38*L,.86,.36,.32,'Creme',luik,2)
        q.vertical(.42*L,0,.4,1.5,.03,'Wit',n=6)
        q.tube((.445*L,-.3,.56),(.445*L,.3,.56),.08,'Gietijzer',n=8)
        for i in range(4):
            pot(q,-.2*L+.5*i,-.5,.4,.8)
    else:
        rond = soort != 'steil'
        hoog = romp(q,L,B,kleur,(.46,.26,.54) if rond else (.4,.24,.56),.32 if rond else .2,.3 if rond else .2,.4,band)
        roef(q,-.4*L,-.14*L,.62*B,.24,.4,'Wit' if rond else 'Creme',luik,3)
        luiken(q,-.1*L,.22*L,.64*B,.2,luik)
        mast(q,.29*L,.2,{'tjalk':3.5,'bol':2.9,'steil':3.1}[soort],.52*L,.49*L,.44*B)
        zwaard(q,-.02*L,.52*B,.36)
        q.tube((-.5*L,0,.5),(-.4*L,0,.62),.03,'Eik',n=5)
        q.face([(-.53*L,.0,-.1),(-.47*L,.0,-.1),(-.485*L,.0,.56),(-.53*L,.0,.5)],'Eik')
        pot(q,-.12*L,-.2*B,.24,.8)
    if vlag:
        u, z = -.5*L, hoog(-.5)
        q.tube((u+.04,0,z-.02),(u-.12,0,z+.72),.014,'Eik',n=4)
        X, D, Z = q.point(u-.12,0,z+.7)
        vlaggen.append((X,D,Z,.62,('b3282d','f4f1ea','24458c')))
    if plank:                             # a gangway and two lines to the quay
        e, h = Vak(p,x,d,grond(d)+peil,a), -peil+.03
        for t in (-.42,.42):
            X, D, _ = kade(s+t*L,kant,.17)
            e.tube((kant*.18*B,.93*t*L,.42),(e.c*(X-x)+e.s*(D-d),e.c*(D-d)-e.s*(X-x),h+.07),.01,'Creme',n=3)
        u0, u1 = kant*.34*B, kant*(B/2+.6)
        e.face([(u0,-.13,.34),(u1,-.13,h),(u1,.13,h),(u0,.13,.34)][::kant],'Vlonder')
        for w in (-.13,.13):
            e.tube((u0,w,.56),(u1,w,h+.22),.012,'Wit',n=3)
    return q


p = city_parts()
OPA = ((-8.6,'sleper','Teer',-1,'Rood','Scheepsgroen'), (-16.,'luxe','Scheepsblauw',-1,'Wit','Scheepsgrijs'), (-24.2,'tjalk','Teer',1,'Mosterd','Scheepsgroen'),
       (-32.6,'kempenaar','Scheepsgroen',-1,'Wit','Scheepsrood'), (-40.4,'bol','Scheepsrood',1,'Mosterd','Creme'))
for s,soort,kleur,keer,band,luik in OPA:                      # the museum harbour on the south bank
    schip(p,s,-1,soort,kleur,keer,band,luik)
schip(p,-20.4,-1,'steil','Scheepsrood',-1,'Creme','Scheepsgroen',-2.52,plank=False)
schip(p,-28.6,-1,'luxe','Teer',1,'Mosterd','Scheepsrood',-2.56,plank=False)
p.draw('Museumhaven',0,0,0)
p = city_parts()
for s,kant,soort,kleur,keer,band,luik in ((9.,-1,'tjalk','Scheepsgroen',1,'Creme','Scheepsrood'),(17.6,-1,'luxe','Teer',-1,'Rood','Scheepsgrijs'),(26.,-1,'steil','Scheepsblauw',1,'Mosterd','Scheepsgroen'),(34.,-1,'bol','Teer',1,'Mosterd','Creme'),
                                          (17.,1,'steil','Teer',1,'Mosterd','Scheepsrood'),(25.,1,'kempenaar','Scheepsblauw',-1,'Wit','Scheepsgrijs'),(34.4,1,'tjalk','Scheepsrood',1,'Creme','Scheepsgroen')):
    schip(p,s,kant,soort,kleur,keer,band,luik,vlag=s < 27.)
p.draw('Binnenhaven',0,0,0)


def bootje(q, L, kleur, soort, z=0.):
    """A cruiser, an open sloop or a small yacht."""
    q = Vak(q,0.,0.,z)
    B = .37*L if soort != 'jacht' else .3*L
    hoog = romp(q,L,B,kleur,(.22,.18,.32),.42,.1,.84,'Eik' if kleur == 'Wit' else 'Wit','Vlonder','Scheepsblauw' if kleur == 'Wit' else 'Scheepsrood')
    if soort == 'kruiser':
        q.block(.1*L,0,.25,.34*L,.66*B,.2,'Wit')
        voet, dak = [(-.09*L,-.31*B),(.17*L,-.29*B),(.17*L,.29*B),(-.09*L,.31*B)], [(-.09*L,-.27*B),(.08*L,-.25*B),(.08*L,.25*B),(-.09*L,.27*B)]
        rings(q,[[(u,v,.35) for u,v in voet],[(u,v,.52) for u,v in dak]],'cool')
        rings(q,[[(1.06*u,1.06*v,.52) for u,v in dak],[(1.06*u,1.06*v,.555) for u,v in dak]],'Wit')
        q.block(-.27*L,0,.2,.12*L,.6*B,.12,lot.choice(('Scheepsblauw','Rood','Creme')))
    elif soort == 'jacht':
        q.block(.02*L,0,.25,.4*L,.52*B,.14,'Wit')
        q.block(.02*L,0,.26,.36*L,.54*B,.05,'cool')
        q.vertical(.1*L,0,.2,2.3,.02,'Zink',.012,n=5)
        q.tube((.08*L,0,.56),(-.36*L,0,.56),.055,lot.choice(('Scheepsblauw','Rood','Zeil')),.04,n=6)
        for u,v in ((.49*L,0.),(.08*L,.45*B),(.08*L,-.45*B),(-.49*L,0.)):
            q.tube((.1*L,0,2.26),(u,v,.24),.005,'Rubber',n=3)
    else:
        q.block(0,0,.13,.72*L,.62*B,.06,'Eik')
        q.block(-.05*L,0,.24,.12*L,.2*B,.2,'Wit')
        for u,v,m in ((-.25,.12,'c9503f'),(-.24,-.14,'3f6a8f'),(.14,.13,'e2ad55'),(.16,-.13,'5e7f63'),(.3,.0,'f1e6d2')):
            q.vertical(u*L,v*L,.16,.34,.045,m,.055,n=6)
            q.vertical(u*L,v*L,.35,.42,.032,'d9a27c',.036,n=6)
            q.vertical(u*L,v*L,.4,.45,.042,lot.choice(('49342a','322a23','c9a279')),.026,n=6)


# A floating jetty with fingers along the north bank.
p = city_parts()
for a,b in zip(stappen(-32.,-8.,1.),stappen(-32.,-8.,1.)[1:]):
    pts = [haven(s,half(s)-o) for s,o in ((a,1.5),(a,.8),(b,.8),(b,1.5))]
    p.face([(x,d,grond(d)-.2) for x,d,_ in pts],'Vlonder')
    for (x,d,_),(X,D,_) in zip(pts,pts[1:]+pts[:1]):
        p.face([(x,d,grond(d)-.5),(X,D,grond(D)-.5),(X,D,grond(D)-.2),(x,d,grond(d)-.2)],'Beton')
r = Random(77)
for i,s in enumerate(stappen(-31.4,-8.8,2.5)):
    x, d, a = haven(s,half(s)-1.5)
    q = Vak(p,x,d,grond(d),a+pi)
    q.block(.95,0,-.24,1.9,.26,.08,'Vlonder')
    q.vertical(1.9,.0,-1.2,.35,.05,'Eik',n=6)
    q.vertical(0.,.0,-1.2,.35,.05,'Eik',n=6)
    if i in (2,7):
        continue
    L = r.uniform(2.2,2.75)
    boot = Vak(q,.12+L/2,.42+.18*L,peil-.0,pi if r.random() < .6 else 0.)
    bootje(boot,L,r.choice(('Wit','Wit','Scheepsblauw','Scheepsgroen','Scheepsrood','Wit')),r.choice(('kruiser','kruiser','sloep','jacht','kruiser')) if i%3 else 'kruiser')
    if r.random() < .55 and i < 9:
        L = r.uniform(1.9,2.3)
        boot = Vak(q,.12+L/2,-.42-.18*L,peil,pi if r.random() < .5 else 0.)
        bootje(boot,L,r.choice(('Wit','Scheepsblauw','Creme')),'sloep' if r.random() < .5 else 'jacht')
for s in (-28.,-19.5,-11.):                # gangways to the quay
    x, d, a = haven(s,half(s)-.8)
    q = Vak(p,x,d,grond(d),a)
    q.face([(0.,-.2,-.19),(1.,-.2,.03),(1.,.2,.03),(0.,.2,-.19)],'Zink')
    for w in (-.2,.2):
        q.tube((0.,w,.08),(1.,w,.28),.014,'Wit',n=4)
p.draw('Passantenhaven',0,0,0)
p = city_parts()                          # below the old bridge: an old barge that is lived in
schip(p,-60.2,-1,'steil','Scheepsblauw',1,'Wit','Creme')
p.draw('Woonschip',0,0,0)
p = city_parts()
x, d, a = haven(*VAART)
bootje(Vak(p,x,d,grond(d)+peil,a+pi/2),2.9,'Scheepsblauw','sloep')
for s,t,h,kleur in ((-57.6,1.1,.1,'e07f3f'),(-59.4,1.9,-.06,'c8392c'),(-41.2,-.9,.04,'d9b23c')):       # canoes
    x, d, a = haven(s,t)
    q = Vak(p,x,d,grond(d)+peil,a+pi/2+h)
    rings(q,[[(u,v*b,z) for v,z in ((-1.,.07),(-.6,0.),(.6,0.),(1.,.07),(0.,.1))] for u,b in ((-.62,.01),(-.4,.075),(0.,.11),(.4,.075),(.62,.01))],kleur)
    for u in (-.17,.2):
        q.vertical(u,0,.05,.2,.04,'3f6a8f' if u < 0 else 'f1e6d2',.05,n=6)
        q.vertical(u,0,.2,.28,.03,'d9a27c',.034,n=6)
        q.vertical(u,0,.26,.3,.036,lot.choice(('49342a','322a23','c9a279')),.022,n=6)
        q.tube((u+.09,-.28,.1),(u+.07,.28,.28),.009,'Eik',n=4)
for s,t,h in ((-37.4,1.4,.4),(-38.2,2.1,1.1),(-36.8,2.6,2.),(-25.6,-.4,3.6),(-26.4,.3,2.8),(5.4,1.2,.6),(6.2,.6,1.1),(-45.6,.4,.2)):
    x, d, _ = haven(s,t)
    q = Vak(p,x,d,grond(d)+peil,h)
    q.tube((-.1,0,.04),(.08,0,.045),.055,'Wit',.04,n=6)
    q.tube((.08,0,.06),(.12,0,.17),.014,'Wit',n=5)
    q.tube((.12,0,.17),(.165,0,.155),.016,'Mosterd',.008,n=5)
p.draw('Sloep en zwanen',0,0,0)


group('14  •  AaBe')
p = city_parts()
N, TW, FL, FH, FR = 8, 1.5, 12.4, 1.75, .8        # teeth of the saw, their width, the depth of the halls, eaves and rise
MX, MD, MT = -4.95, -35.2, .13                    # the right front corner of the weaving halls
fabriek = lambda q, u=0., v=0., w=0., turn=0.: Vak(Vak(q,MX,MD,0.,MT),u,v,w,turn)
q = fabriek(p)
W = N*TW
q.block(-W/2,FL/2,FH/2-.2,W,FL,FH+.4,'Baksteen donker')
for i in range(N):
    a = -W+i*TW
    r, c = a+.8*TW, a+TW                          # ridge and gutter. The glass looks north, away from the viewer
    q.face([(a,-.08,FH),(r,-.08,FH+FR),(r,FL,FH+FR),(a,FL,FH)],'Shed')
    q.face([(r,-.08,FH+FR),(c,-.08,FH),(c,FL,FH),(r,FL,FH+FR)],'cool')
    q.face([(a,0.,FH),(c,0.,FH),(r,0.,FH+FR)],'Baksteen donker')
    q.face([(c,FL,FH),(a,FL,FH),(r,FL,FH+FR)],'Baksteen donker')
    q.tube((a,-.05,FH+.02),(r,-.05,FH+FR+.02),.05,'Arduin',n=5)
    q.tube((r,-.05,FH+FR+.02),(c,-.05,FH+.02),.05,'Arduin',n=5)
    q.tube((r,-.05,FH+FR+.03),(r,FL,FH+FR+.03),.05,'Zink',n=5)
    for v in stappen(.9,FL-.4,1.):                # standing seams
        k = .035
        q.face([(a+.05,v-.02,FH+k),(r-.05,v-.02,FH+FR-.02+k),(r-.05,v+.02,FH+FR-.02+k),(a+.05,v+.02,FH+k)],'Zink')
    for v in (2.2+1.1*(i%3),7.4+.9*(i%2)):        # roof lights and cowls
        s0, s1 = .28, .66
        z = lambda s: (a+s*.8*TW,FH+s*FR+.05)
        (u0,z0), (u1,z1) = z(s0), z(s1)
        q.face([(u0,v-.36,z0),(u1,v-.36,z1),(u1,v+.36,z1),(u0,v+.36,z0)],'Wit')
        q.face([(u0+.03,v-.32,z0+.022),(u1-.03,v-.32,z1+.012),(u1-.03,v+.32,z1+.012),(u0+.03,v+.32,z0+.022)],'cool')
    if i%2:
        q.vertical(r-.1,5.6+.6*(i%3),FH+FR-.1,FH+FR+.26,.1,'Zink',n=8)
        q.vertical(r-.1,5.6+.6*(i%3),FH+FR+.26,FH+FR+.36,.17,'Zink',.04,n=8)
    m = (a+c)/2
    boograam(q,m,0.,.42,1.02,1.12,.16,'Creme',lot.choice(('honey','cool','smoke','amber','cool')),4,3)
    q.block(m,-.03,.36,1.16,.09,.06,'Arduin')
    q.block(a,-.05,FH/2,.16,.14,FH,'Baksteen')
q.block(0.,-.05,FH/2,.16,.14,FH,'Baksteen')
q.block(-W/2,-.03,.1,W+.1,.1,.2,'Arduin')
q.block(-W/2,-.02,FH-.09,W+.06,.08,.07,'Baksteen licht')
f = Vak(q,-W,FL/2,0.,-pi/2)                       # the long wall on the left
for i in range(9):
    boograam(f,((i+.5)/9-.5)*FL,0.,.42,.92,1.05,.14,'Creme',None,3,3)
    f.block((i/9-.5)*FL,-.04,FH/2-.03,.15,.12,FH,'Baksteen')
f.block(0,-.02,FH-.05,FL+.08,.1,.1,'Arduin')
# The spinning mill, three floors on iron columns behind large windows.
SW, SL, SH = 2.7, 12.4, 2.85
q = fabriek(p,SW/2+.02,SL/2-.5)
q.block(0,0,SH/2-.2,SW,SL,SH+.4,'Baksteen')
for f,span,uit,k in zijden(q,SW,SL):
    n = 2 if k%2 == 0 else 9
    t = (span-.3)/n
    for i in range(n+1):
        f.block((i-n/2)*t,-uit-.03,SH/2-.03,.18,.1,SH,'Baksteen')
    for i in range(n):
        for j in range(3):
            if k == j == 0 and i == 0:
                vlak(f,(i+.5-n/2)*t-.34,(i+.5-n/2)*t+.34,.05,.78,-uit-.015,'2f4a3c')
                continue
            boograam(f,(i+.5-n/2)*t,-uit,.2+.9*j,.74*t,.66,.1,'Creme',lot.choice(('honey','cool','amber','cool','smoke','honey')),3,2)
    for z,m in ((.08,'Arduin'),(.98,'Baksteen licht'),(1.88,'Baksteen licht'),(SH-.06,'Creme')):
        f.block(0,-uit-.04,z,span+.1,.1,.07 if m != 'Creme' else .12,m)
q.block(0,0,SH+.03,SW-.1,SL-.1,.06,'Dakgrind')
for u,v,a,b in ((0,-SL/2+.05,SW+.1,.14),(0,SL/2-.05,SW+.1,.14),(-SW/2+.05,0,.14,SL-.24),(SW/2-.05,0,.14,SL-.24)):
    q.block(u,v,SH+.1,a,b,.18,'Arduin')
for v in (-4.2,-1.4,1.4,4.2):                     # a roof garden and lanterns
    q.block(-.1,v,SH+.22,1.3,1.5,.3,'Zink')
    zadel(q,-.1,v,1.4,1.6,SH+.36,.34,'cool','Zink',.05)
q.block(.55,5.1,SH+.65,1.1,1.3,1.3,'Baksteen')   # the stair tower with its tank
q.block(.55,5.1,SH+1.32,1.24,1.44,.08,'Creme')
p.draw('AaBe • hallen',0,0,0)

# Boiler house and the stack that was left standing as a monument.
p = city_parts()
KX, KD = -11.6, -19.4
q = Vak(p,KX,KD,0.,MT)
q.block(0,0,.85,3.6,2.6,2.1,'Baksteen')
for f,span,uit,k in zijden(q,3.6,2.6):
    n = 3 if k%2 == 0 else 2
    for i in range(n):
        boograam(f,((i+.5)/n-.5)*(span-.2),-uit,.3,.8,1.2,.3,'Creme',lot.choice(('honey','amber','cool')),3,4)
    f.block(0,-uit-.02,1.8,span+.06,.08,.1,'Baksteen licht')
zadel(q,0,0,2.6,3.6,1.88,.72,'Pannen donker','Baksteen',.1,pi/2)
q.block(0,0,2.62,2.2,.5,.26,'cool')
zadel(q,0,0,.66,2.3,2.74,.16,'Zink','Zink',.04,pi/2)
SX, SD = -7.6, -18.2
q = Vak(p,SX,SD,0.,MT)
q.block(0,0,.4,1.06,1.06,1.,'Baksteen donker')
q.block(0,0,.94,1.16,1.16,.1,'Arduin')
lathe(q,0,0,[(.95,.42),(1.1,.4),(5.9,.25),(6.05,.31),(6.22,.31),(6.3,.26),(6.75,.25)],'Baksteen',16)
lathe(q,0,0,[(6.72,.3),(6.9,.3)],'Arduin',16)
for z in (2.4,3.6,4.8):
    r = .4-(z-1.1)*.15/4.8
    lathe(q,0,0,[(z-.03,r+.018),(z+.03,r+.018)],'Gietijzer',16)
for i in range(24):
    q.block(0,-.42+.0335*i*.24,1.3+.2*i,.13,.03,.018,'Gietijzer')
p.draw('AaBe • ketelhuis',0,0,0)


group('15  •  Zuidoever')
p = city_parts()
# Villa Pastorie, once the rectory, in its garden by the mouth of the harbour.
VX, VD, VT = -4.6, -50.6, .16
q = Vak(p,VX,VD,0.,VT)
q.block(0,0,.92,3.3,2.7,1.9,'Creme')
for f,span,uit,k in zijden(q,3.3,2.7):
    n = 4 if k%2 == 0 else 3
    for j in range(2):
        for i in range(n):
            u = ((i+.5)/n-.5)*(span-.2)
            if k == j == 0 and i == 1:
                voordeur(f,u,-uit,.62,.34)
                continue
            raam(f,u,-uit,.22+.92*j,.36,.6-.06*j,'Wit',2,None,1,1)
            for t in (-1,1):                      # green shutters
                vlak(f,u+t*.29-.075,u+t*.29+.075,.2+.92*j,.84-.06*j+.92*j,-uit-.02,'2f5a45')
    f.block(0,-uit-.02,.06,span+.08,.08,.14,'Arduin')
    f.block(0,-uit-.02,1.02,span+.06,.05,.05,'Wit')
q.block(0,0,1.86,3.5,2.9,.09,'Wit')
schilddak(q,3.4,2.8,1.9,.95,'Leien',.12)
for u in (-.8,.8):
    kapel(q,u,-1.4,.36,1.95,.8,.5,.34,'Creme','Zink')
    schouw(q,u*1.1,.2,2.3,3.2,.22)
q.block(-.42,-1.62,.06,.9,.6,.12,'Arduin')
r = Vak(q,2.5,.3)                                 # the garden room
r.block(0,0,.42,1.6,1.7,.86,'Antraciet')
for f,span,uit,k in zijden(r,1.6,1.7):
    for i in range(3):
        vlak(f,((i+.06)/3-.5)*span,((i+.94)/3-.5)*span,.06,.78,-uit-.014,('honey','amber','honey')[i])
r.block(0,0,.89,1.8,1.9,.09,'Wit')
r.block(0,0,.95,1.5,1.6,.05,'Sedum')
# The old iron foundry behind it, with a travelling crane in the yard.
q = Vak(p,-13.4,-50.,0.,VT)
for u,w,h in ((-1.55,3.,1.5),(1.55,3.,1.5)):
    q.block(u,0,h/2-.1,w,5.2,h+.2,'Baksteen bruin')
    zadel(q,u,0,w,5.2,h,.95,'Pannen donker','Baksteen bruin',.08)
    r = Vak(q,u,0.)
    boograam(r,0,-2.6,.1,1.2,1.24,.3,'Creme',lot.choice(('honey','amber')),4,4)
    for t in (-.98,.98):
        boograam(r,t,-2.6,.5,.42,.8,.12,'Creme',None,1,3)
    raam(r,0,-2.6,1.72,.36,.36,'Creme',2,None,1,1)
    for t in (-1,1):
        r.tube((t*(w/2+.05),-2.63,h-.03),(0,-2.63,h+.98),.04,'Creme',n=4)
    r.block(0,0,h+.98,.5,3.4,.24,'cool')
    zadel(r,0,0,.6,3.5,h+1.08,.14,'Zink','Zink',.03)
f = Vak(q,3.05,0.,0.,pi/2)
for i in range(5):
    boograam(f,(i-2)*1.02,0.,.45,.6,.85,.12,'Creme',None,2,3)
for u in (4.1,7.1):
    for v in (-1.7,1.5):
        q.vertical(u,v,0.,1.9,.05,'Gietijzer',n=5)
    q.tube((u,-2.,1.92),(u,1.8,1.92),.07,'Mosterd',n=4)
q.tube((3.9,.2,2.02),(7.3,.2,2.02),.09,'Mosterd',n=4)
q.block(5.4,.2,1.9,.34,.3,.2,'Gietijzer')
q.tube((5.4,.2,1.8),(5.4,.2,1.),.012,'Rubber',n=3)
for i,(u,v,h) in enumerate(((4.7,-.7,.2),(5.2,-.9,.3),(5.9,-.6,.24),(6.4,.8,.2),(4.6,1.,.3),(5.5,1.1,.2))):
    q.block(u,v,h/2,.5,.36,h,('Roest','Zink','Eik','Gietijzer','Scheepsgrijs','Eik')[i] if i else 'Scheepsrood')
p.draw('Villa Pastorie en gieterij',0,0,0)


group('16  •  Noordkade')
def aan_kade(s, kant, o, l):
    """Centre and turn of a building with its front o metres from the water, facing it."""
    x, d, a = kade(s,kant,o+l/2)
    return x, d, a-kant*pi/2


p = city_parts()
# The warehouse on the corner, now a cafe, shows its gable to the bridge.
x, d = op_weg(11.1,4.7+2.6)
q = huis(p,x,d,BA,4.2,5.2,2.05,3,'Baksteen','Pannen','punt',1.5,lijst='Creme',cafe='c8392c',fijn=3,schouwen=1,band='Creme')
q.block(0,-2.72,3.36,.12,.3,.1,'Eik')            # the hoist
q.tube((0,-2.84,3.32),(0,-2.84,2.5),.01,'Rubber',n=3)
vlak(q,-.26,.26,2.2,2.8,-2.625,'2f4a3c')
for s,w,l,h,n,muur,dak,stijl,opties in (
        (12.,3.3,3.4,1.36,2,'Creme','Pannen zwart','lijst',dict(kapellen=2,cafe='2f6f8f')),
        (19.7,3.,3.4,1.95,3,'Baksteen donker','Leien','mansarde',dict(band='Creme',cafe='3f8f6a')),
        (22.5,2.4,3.6,1.5,2,'Wit','Pannen','punt',dict(cafe='d9a441')),
        (25.2,2.8,3.4,1.4,2,'Baksteen licht','Pannen donker','lijst',dict(kapellen=1,zon=True)),
        (33.2,3.,3.4,1.4,2,'Baksteen','Pannen','lijst',dict(kapellen=2,cafe='c8392c'))):
    huis(p,*aan_kade(s,1,3.7,l),w,l,h,n,muur,dak,stijl,**opties)
flat(p,*aan_kade(15.9,1,3.6,3.2),'LRL',3,3.2,1.3,.62,'Baksteen geel','Wit')
flat(p,*aan_kade(29.2,1,3.6,3.2),'LRRL',4,3.2,1.12,.6,'Baksteen bruin','Wit')
# The street to the north, with the tallest flats of the quarter behind it.
for u,w,l,h,n,muur,dak,stijl,opties in (
        (15.4,3.4,3.4,1.95,3,'Creme','Leien','lijst',dict(kapellen=2,cafe='2f5a45')),
        (18.5,2.6,3.6,1.4,2,'Baksteen','Pannen donker','punt',dict(band='Creme')),
        (21.4,3.1,3.4,1.95,3,'Baksteen licht','Pannen','lijst',dict(kapellen=1,zon=True)),
        (24.8,3.4,3.4,1.4,2,'Wit','Pannen zwart','lijst',dict(kapellen=2)),
        (28.4,3.6,3.4,1.95,3,'Baksteen donker','Pannen','mansarde',{}),
        (32.2,3.8,3.4,1.95,3,'Baksteen','Leien','lijst',dict(kapellen=2))):
    huis(p,*op_weg(u,4.5+l/2),BA,w,l,h,n,muur,dak,stijl,**opties)
flat(p,*op_weg(21.6,11.2),BA,'LRL',11,3.1,1.1,.53,'Baksteen licht','Wit',begane=.8)
flat(p,*op_weg(28.6,12.),BA,'LRRL',6,3.1,1.1,.56,'Baksteen donker','Creme',begane=.8)
p.draw('Noordkade',0,0,0)

p = city_parts()                          # new flats along the basin
flat(p,*aan_kade(-9.6,1,5.8,3.4),'LRLRLR',4,3.4,1.08,.6,'Baksteen licht','Wit',begane=.75)
flat(p,*aan_kade(-17.6,1,5.9,3.4),'LRLLRL',5,3.4,1.08,.6,'Baksteen bruin','Wit',begane=.75)
for u,patroon,n,muur in ((-16.2,'LRLRL',3,'Baksteen bruin'),(-22.6,'LLRRLL',4,'Baksteen'),(-29.4,'LRLRLR',5,'Baksteen geel')):
    flat(p,*op_weg(u,4.6+1.6),BA,patroon,n,3.2,1.08,.6,muur,'Wit')
flat(p,*kopplein(-7.6,4.4)[:2],A,'LRLRL',5,3.2,1.12,.58,'Baksteen licht','Wit',begane=.75)
flat(p,*kopplein(-14.4,4.6)[:2],A,'LRRL',4,3.2,1.12,.58,'Baksteen donker','Wit',begane=.75)
q = Vak(p,*kopplein(-1.6,3.4),A)           # a restaurant in a glass pavilion on the square
q.block(0,0,.36,4.2,2.2,.74,'Antraciet')
for f,span,uit,k in zijden(q,4.2,2.2):
    n = 6 if k%2 == 0 else 3
    for i in range(n):
        vlak(f,((i+.07)/n-.5)*span,((i+.93)/n-.5)*span,.06,.66,-uit-.014,('honey','amber','honey')[i%3])
q.block(0,-.2,.78,4.7,3.,.08,'Wit')
q.block(0,0,.84,4.,2.,.06,'Sedum')
p.draw('Nieuwbouw',0,0,0)


group('17  •  Draaibrug')
p = city_parts()
DS = -51.
x, d, a = haven(DS)
q = Vak(p,x,d,0.,a)
b = half(DS)
q.block(0,0,.03,2*b+1.3,1.5,.09,'Vlonder')
for v in (-.76,.76):
    q.block(0,v,.06,2*b+1.3,.07,.24,'Scheepsgroen')
    rooster(q,(-b-.6,v,.16),(b+.6,v,.16),(-b-.3,v,.52),(b+.3,v,.52),14,.028,.016,'Brugwit')
    q.tube((-b*.42,v,.52),(-b*.42,v,1.5),.04,'Brugwit',n=6)
    for t in (-b-.4,b+.4):
        q.tube((-b*.42,v,1.48),(t,v,.18),.018,'Brugwit',n=4)
q.tube((-b*.42,-.76,1.48),(-b*.42,.76,1.48),.035,'Brugwit',n=6)
lathe(q,-b*.42,0,[(peil-.4,.86),(-.2,.86)],'Kaaimuur',18)
lathe(q,-b*.42,0,[(-.2,.92),(-.1,.92)],'Arduin',18)
q.vertical(-b*.42,.36,.08,.44,.03,'Gietijzer',n=6)
q.tube((-b*.42-.3,.36,.44),(-b*.42+.3,.36,.44),.018,'Gietijzer',n=5)
for w in (-1,1):
    for i in range(5):
        q.vertical(-b*.42+1.2*w,w*(.95+.4*i),-1.,.0,.05,'Eik',n=6)
    q.tube((-b*.42+1.2*w,w*.95,-.14),(-b*.42+1.2*w,w*2.55,-.14),.04,'Eik',n=5)
p.draw('Draaibrug van 1923',0,0,0)
paden = city_parts()
for kant in (-1,1):                       # the path across it, out to the frame
    for o0,o1 in zip(stappen(0.,16. if kant > 0 else 5.6,2.),stappen(0.,16. if kant > 0 else 5.6,2.)[1:]):
        pts = [kade(DS+e,kant,o)[:2] for e,o in ((-.62,o0),(-.62,o1),(.62,o1),(.62,o0))][::kant]
        paden.face([(x,d,.012) for x,d in pts],'Klinkers')
p = city_parts()
huis(p,*aan_kade(-47.4,1,3.3,2.2),2.3,2.2,.74,1,'Baksteen','Pannen','schild',.75,fijn=3)       # the keeper's house
huis(p,*aan_kade(-44.9,1,2.,1.),.9,1.,.62,1,'Eik','Pannen donker','punt',.36,schouwen=0)
for i in range(6):                        # low cottages with a pale plinth
    x, d, t = aan_kade(-54.8-1.75*i,1,3.3,2.2)
    huis(p,x,d,t,1.72,2.2,.8,1,('Baksteen','Baksteen licht','Baksteen donker')[i%3],('Pannen','Pannen donker')[i%2],'lijst',.72,fijn=3,kapellen=i%2)
for i in range(7):
    x, d, t = aan_kade(-55.6-1.75*i,-1,6.6,2.2)
    huis(p,x,d,t,1.72,2.2,.8,1,('Baksteen licht','Baksteen','Baksteen donker')[i%3],('Pannen donker','Pannen')[i%2],'lijst',.72,kapellen=1-i%2)
p.draw('Prinsenhoeven',0,0,0)


group('18  •  Pleinen en tuinen')
def perceel(pts, m, z=.012, into=None):
    """A patch of ground, given by its corners."""
    (into or paden).face([(x,d,grond(d)+z) for x,d in pts],m)


def rechthoek(x, d, turn, w, l, m, z=.012, stukken=1):
    q = Vak(None,x,d,0.,turn)
    for i in range(stukken):
        a, b = (i/stukken-.5)*l, ((i+1)/stukken-.5)*l
        perceel([q.point(u,v)[:2] for u,v in ((-w/2,a),(w/2,a),(w/2,b),(-w/2,b))],m,z)


rechthoek(-10.4,-15.4,BA*.75,17.6,9.6,'Plein',.01,4)                   # the yard between the mill and the road
rechthoek(-11.8,-39.2,MT,24.,2.2,'Klinkers',.012,2)                    # the lane in front of the mill
rechthoek(-13.6,-54.4,VT,8.6,4.,'Klinkers',.012,2)                     # the yard of the foundry
rechthoek(-3.9,-53.,VT,4.6,1.5,'Grind',.014)
rechthoek(-4.9,-46.4,VT,1.1,12.6,'Grind',.013,3)
paden.draw('Road bed • paden',0,0,0)
land.draw('Road bed',0,0,0)
zerk.draw('Quay coping',0,0,0)
wand.draw('Kaaimuren',0,0,0)
straat.draw('Road bed • Prinsenhoeven',0,0,0)


group('20  •  Stad')
town = bd.City('Stad',1809,near=4.,far=84.,top=.434,level=0.,turn=.32,shrink=.42,start=4.,storey=.58,pitch=.42,street=.54,cell=(8.4,7.2),haze=(.03,.22))
town.base = lambda d: grond(d)-.03
polder = bd.plain('Brabant',1469,near=30.,far=178.,top=.408,turn=.5,shrink=.32,cell=(5.,12.),haze=(.05,.3),fill=False)
polder.base = lambda d: grond(d)-.06


def zet(name, u, top, parts, turn=.1, **look):
    return town.put(parts,*town.spot(u,top),turn,name=name,**look)


def spits(w, h, n=4):
    """Outline of a pointed window, w wide and h high."""
    z = h-.866*w
    boog = [(-w/2+w*cos(pi/3*i/n),z+w*sin(pi/3*i/n)) for i in range(n+1)]
    return [(-w/2,0.),(w/2,0.),*boog,*[(-u,v) for u,v in boog[-2::-1]]]


def galm(f, u, y, z, w, h, m='smoke', lijst=None, n=3):
    """A pointed opening with a stone border."""
    if lijst:
        f.face([(u+a,y-.01,z+b) for a,b in spits(w+.07,h+.06,n)],lijst)
    f.face([(u+a,y-.02,z+b) for a,b in spits(w,h,n)],m)


def heuvelse_kerk():
    """The Heuvel church: a brick cross with two octagonal spires at its far, western end."""
    q = Vak(city_parts())
    steen, licht, dak = 'Baksteen','Creme','Leien'
    goot, nok = 1.75, 2.75
    q.block(0,.35,goot/2,1.2,4.1,goot,steen)
    zadel(q,0,.35,1.2,4.1,goot,nok-goot,dak,steen,.06)
    for s in (-1,1):
        q.block(s*.88,.55,.52,.62,3.3,1.04,steen)
        q.face([(s*1.24,.55-s*1.7,1.),(s*1.24,.55+s*1.7,1.),(s*.6,.55+s*1.7,1.42),(s*.6,.55-s*1.7,1.42)],dak)
        f = Vak(q,0,.55,0.,s*pi/2)
        for i in range(6):
            u = (i-2.5)*.55
            galm(f,s*u,-1.19,.24,.24,.62,'smoke',licht)
            galm(f,s*u,-.6,1.42,.18,.28,'smoke',licht)
            f.block(s*(u+.275),-1.24,.48,.08,.12,.96,steen)
    q.block(0,-.95,goot/2,2.9,1.1,goot,steen)       # the transept
    zadel(q,0,-.95,1.1,2.9,goot,.98,dak,steen,.05,pi/2)
    for s in (-1,1):
        f = Vak(q,0,-.95,0.,s*pi/2)
        galm(f,0,-1.45,.7,.56,1.15,'curtain',licht)
        for u in (-.5,.5):
            f.block(u,-1.48,.95,.12,.16,1.9,steen)
            lathe(f,u,-1.48,[(1.9,.09),(2.35,.005)],dak,4,pi/4)
    lathe(q,0,-2.05,[(0,.62),(goot,.62)],steen,8,pi/8)
    lathe(q,0,-2.05,[(goot,.68),(nok-.05,.03)],dak,8,pi/8)
    for i in range(5):                              # chapels around the choir
        a = -pi/2+(i-2)*pi/4
        x, y = .72*cos(a), -2.05+.72*sin(a)
        lathe(q,x,y,[(0,.3),(.8,.3)],steen,8,pi/8)
        lathe(q,x,y,[(.8,.34),(1.2,.02)],dak,8,pi/8)
        f = Vak(q,0,-2.05,0.,a+pi/2)
        galm(f,0,-1.,.22,.17,.42,'curtain',licht)
        galm(f,0,-.6,1.12,.22,.5,'curtain',licht)
    lathe(q,0,-.95,[(nok-.1,.13),(nok+.32,.12),(nok+.33,.17),(nok+1.25,.008)],dak,8)
    for s in (-1,1):                                # the towers, square below and octagonal above
        t = Vak(q,s*.84,2.55)
        t.block(0,0,1.15,1.02,1.02,2.3,steen)
        for z in (.95,1.9,2.32):
            t.block(0,0,z,1.1,1.1,.07,licht)
        for f,_,uit,k in zijden(t,1.02,1.02,-2.):
            galm(f,0,-.51,1.05,.3,.72,'smoke',licht)
            for u in (-.46,.46):
                f.block(u,-.53,1.1,.13,.12,2.2,steen)
        lathe(t,0,0,[(2.3,.5),(3.95,.48)],steen,8,pi/8)
        lathe(t,0,0,[(3.93,.56),(4.02,.56)],licht,8,pi/8)
        lathe(t,0,0,[(3.05,.525),(3.1,.525)],licht,8,pi/8)
        for i in range(8):
            f = Vak(t,0,0,0.,i*pi/4)
            galm(f,0,-.462,3.16,.19,.66,'smoke',licht)
            f.face([(-.2,-.5,4.),(.2,-.5,4.),(0,-.45,4.42)],steen)
        for u in (-.46,.46):
            for v in (-.46,.46):
                lathe(t,u,v,[(2.3,.08),(2.62,.08),(2.62,.1),(3.05,.005)],licht,4,pi/4)
        lathe(t,0,0,[(4.02,.5),(4.3,.4),(6.75,.018)],dak,8,pi/8)
        t.vertical(0,0,6.7,7.05,.014,'Goud',n=4)
        t.block(0,0,6.95,.16,.02,.025,'Goud')
    return q.into


def tinnen(q, u0, v0, u1, v1, z, n, m='Wit'):
    """Battlements along a wall."""
    for i in range(n):
        t = (i+.5)/n
        q.block(u0+(u1-u0)*t,v0+(v1-v0)*t,z,.11,.11,.14,m)


def paleis():
    """King William II's white Gothic palace with a round tower on each corner."""
    q = Vak(city_parts())
    W, L, H = 3., 2., 1.6
    q.block(0,0,H/2,W,L,H,'Wit')
    schilddak(q,W-.3,L-.3,H,.42,'Leien',.0)
    q.block(0,-L/2-.12,H/2+.12,1.05,.3,H+.24,'Wit')
    tinnen(q,-.55,-L/2-.22,.55,-L/2-.22,H+.3,5)
    for v in (-L/2+.03,L/2-.03):
        tinnen(q,-W/2+.4,v,-.6,v,H+.07,4)
        tinnen(q,.6,v,W/2-.4,v,H+.07,4)
    for u in (-W/2+.03,W/2-.03):
        tinnen(q,u,-L/2+.4,u,L/2-.4,H+.07,5)
    for f,span,uit,k in zijden(q,W,L,-2.):
        us = (-1.02,-.76,.76,1.02) if k%2 == 0 else (-.45,0.,.45)
        for u in us:
            galm(f,u,-uit,.16,.17,.5,'smoke','Arduin')
            galm(f,u,-uit,.92,.17,.46,('smoke','honey')[lot.random() < .4],'Arduin')
        f.block(0,-uit-.02,.8,span,.05,.05,'Creme')
    for u in (-.3,0.,.3):
        galm(q,u,-L/2-.27,.14,.2,.58,'honey' if u == 0. else 'smoke','Arduin')
        galm(q,u,-L/2-.27,.94,.18,.52,'smoke','Arduin')
    for u in (-W/2,W/2):
        for v in (-L/2,L/2):
            lathe(q,u,v,[(0,.42),(.1,.42),(.12,.38),(H+.34,.38),(H+.4,.44),(H+.52,.44)],'Wit',16)
            lathe(q,u,v,[(.78,.405),(.84,.405)],'Creme',16)
            for i in range(9):
                a = 2*pi*i/9
                q.vertical(u+.37*cos(a),v+.37*sin(a),H+.5,H+.68,.075,'Wit',n=4)
            for a in (-pi/2-.75,-pi/2,-pi/2+.75):
                f = Vak(q,u,v,0.,a+pi/2)
                galm(f,0,-.385,.2,.13,.46,'smoke',None)
                galm(f,0,-.385,1.,.13,.46,'smoke',None)
    q.vertical(0,0,H+.3,H+1.4,.018,'Wit',n=4)
    return q.into


def stadhuis():
    """The square town hall of dark metal and glass beside it."""
    q = Vak(city_parts())
    q.block(0,0,.2,2.5,2.5,.4,'Rubber')
    for j in range(7):
        q.block(0,0,.5+.3*j,2.7,2.7,.17,'35302c')
        q.block(0,0,.66+.3*j,2.58,2.58,.16,'Lichtraam' if j in (1,4) else 'cool')
    q.block(0,0,2.62,2.7,2.7,.22,'35302c')
    q.block(.3,.2,2.9,1.2,1.1,.4,'Antraciet')
    return q.into


def westpoint():
    """The slim tower of 142 metres: glass to the east, a strict grid of dark concrete to the south."""
    q = Vak(city_parts())
    glas = bd.facade('8c9ca6',.19,.142,pane=(.84,.7),frame='c5cfd4',glass=('2c3a46','8fa6b6'),lit=.34)
    beton = bd.facade('454b52',.15,.142,pane=(.5,.6),frame='5a6068',glass=('1f2831','71828f'),lit=.3)
    for u,w,l,h in ((0.,1.02,1.18,6.9),(.98,.9,1.1,1.62)):
        f = Vak(q,u,0.)
        for k,m,span,uit in ((0,glas,w,l/2),(1,beton,l,w/2),(2,glas,w,l/2),(3,beton,l,w/2)):
            g = Vak(f,0,0,0.,k*pi/2)
            vlak(g,-span/2,span/2,0.,h,-uit,m)
        f.block(0,0,h+.03,w+.04,l+.04,.1,'Antraciet')
        for s,m in ((-1,'d2553a'),(1,'e3a93c')):
            f.block(s*w/2,-l/2,h/2,.05,.05,h,m)
    q.block(0,.1,7.08,.7,.8,.26,'8c9ca6')
    q.vertical(.1,.1,7.2,7.75,.014,'Wit',n=4)
    return q.into


def stadsheer():
    """A white tower of 101 metres with loggias like bird cages."""
    q = Vak(city_parts())
    W, H, n = 1.04, 5.1, 16
    q.block(0,0,H/2,W,W,H,bd.facade('f0eee6',.26,H/32,pane=(.6,.66),frame='fbfaf5',glass=('33404a','8b9dab'),lit=.36))
    for k in (0,3,1):
        f = Vak(q,0,0,0.,k*pi/2)
        for j in range(n):
            for i in range(3):
                if (i+j)%2 == 0:
                    f.block((i-1)*.34,-W/2-.09,H*(j+.75)/n,.25,.2,.2,'Wit')
                    vlak(f,(i-1)*.34-.1,(i-1)*.34+.1,H*(j+.75)/n-.07,H*(j+.75)/n+.07,-W/2-.2,'cool' if (i*j)%3 else 'honey')
    q.block(0,0,H+.06,W+.06,W+.06,.14,'Wit')
    q.block(.1,.1,H+.24,.5,.5,.26,'Zink')
    return q.into


def interpolis():
    """The insurer's tower: a tall slender core of stone beside a slab of blue glass."""
    q = Vak(city_parts())
    glas = bd.facade('56707f',.17,.165,pane=(.88,.72),frame='8fa4b0',glass=('23323f','7f9cae'),lit=.36)
    q.block(.36,0,2.25,1.02,.9,4.5,glas)
    q.block(-.32,.1,2.6,.36,.8,5.2,'4a4744')
    q.block(-.32,-.31,2.7,.1,.03,4.6,'cool')
    q.block(.36,0,4.55,1.08,.96,.12,'Zink')
    q.block(.9,-.1,.5,2.4,1.5,1.,glas)
    return q.into


def watertoren():
    b = city_parts()
    lathe(b,0,0,[(0,.52),(1.7,.42),(1.75,.5),(2.45,.52),(2.5,.58)],'Baksteen',12)
    lathe(b,0,0,[(2.5,.6),(3.05,.1),(3.2,.1),(3.4,.01)],'Leien',12)
    for i in range(12):
        f = Vak(b,0,0,0.,i*pi/6)
        for z in (.5,1.1,1.95):
            galm(f,0,-.49 if z < 1.5 else -.5,z,.1,.3,'smoke','Creme')
    return b


def textielmuseum():
    """Red sheds of the wool mill that is now a museum, with its stack."""
    q = Vak(city_parts())
    n, t, l = 7, .62, 2.6
    q.block(0,0,.42,n*t,l,.84,'Baksteen donker')
    for i in range(n):
        a = (i-n/2)*t
        q.face([(a,-l/2-.03,.84),(a+.8*t,-l/2-.03,1.2),(a+.8*t,l/2,1.2),(a,l/2,.84)],'Pannen')
        q.face([(a+.8*t,-l/2-.03,1.2),(a+t,-l/2-.03,.84),(a+t,l/2,.84),(a+.8*t,l/2,1.2)],'cool')
        q.face([(a,-l/2,.84),(a+t,-l/2,.84),(a+.8*t,-l/2,1.2)],'Baksteen donker')
        boograam(q,a+t/2,-l/2,.2,.36,.5,.1,'Creme',None,1,1)
    q.block(n*t/2+.75,.2,1.,1.4,1.7,2.,bd.facade('8f4a38',.3,.5,pane=(.62,.66),frame='e6dcc4',lit=.4))
    zadel(q,n*t/2+.75,.2,1.4,1.7,2.,.5,'Pannen donker','Baksteen',.05)
    lathe(q,-n*t/2-.4,.4,[(0,.24),(3.7,.14),(3.76,.18),(3.9,.17)],'Baksteen',10)
    return q.into


# The railway on its embankment, with the station roof of twelve saddle shells.
spoor = [(41.,15.),(31.,28.5),(22.,40.6),(13.6,53.2),(5.6,67.),(-2.5,84.)]
SPOOR = [0.]
for (a,b),(c,e) in zip(spoor,spoor[1:]):
    SPOOR.append(SPOOR[-1]+hypot(c-a,e-b))
    x, d, t = (a+c)/2, (b+e)/2, atan2(e-b,c-a)
    town.reserve(x,d,hypot(c-a,e-b)+.4,3.3,t)


def baanvak(s, o=0.):
    """A point s metres along the railway, o metres to its right, and the bearing."""
    i = max(j for j in range(len(SPOOR)-1) if SPOOR[j] <= max(0.,s))
    (a,b),(c,e) = spoor[i:i+2]
    t, q = atan2(e-b,c-a), s-SPOOR[i]
    return a+q*cos(t)+o*sin(t), b+q*sin(t)-o*cos(t), t


HS = .8                                   # height of the tracks
p = city_parts()
us = stappen(0.,SPOOR[-1],1.3)
for a,b in zip(us,us[1:]):
    P = {(s,o): (*baanvak(s,o)[:2],) for s in (a,b) for o in (-1.3,-1.,1.,1.3)}
    H = {s: town.base(baanvak(s)[1])+HS for s in (a,b)}
    p.face([(*P[a,1.],H[a]),(*P[b,1.],H[b]),(*P[b,-1.],H[b]),(*P[a,-1.],H[a])],'Grind')
    for o,m in ((1.,'Beton'),(1.3,'Beton')):
        for s in (-1,1):
            q = [(*P[a,s*o],H[a]+.14),(*P[b,s*o],H[b]+.14),(*P[b,s*o],H[b]-1.5),(*P[a,s*o],H[a]-1.5)]
            if o == 1.3:
                p.face(q[::-s],m)
    for s in (-1,1):
        p.face([(*P[a,s*1.3],H[a]+.14),(*P[b,s*1.3],H[b]+.14),(*P[b,s*1.],H[b]+.14),(*P[a,s*1.],H[a]+.14)][::s],'Beton')
    for o in (-.72,-.4,.4,.72):
        (x,d,_), (X,D,_) = baanvak(a,o), baanvak(b,o)
        p.tube((x,d,H[a]+.03),(X,D,H[b]+.03),.02,'Roest',n=3)
for s in stappen(1.,SPOOR[-1]-6.,3.6):    # masts and wires
    x, d, t = baanvak(s)
    q = Vak(p,x,d,town.base(d)+HS,t)
    for w in (-1.05,1.05):
        q.vertical(0.,w,0.,1.1,.024,'Zink',n=4)
    q.tube((0.,-1.05,1.05),(0.,1.05,1.05),.02,'Zink',n=4)


def trein(p, s0, n, o, L=2.5):
    """A yellow and blue intercity of n cars."""
    for i in range(n):
        x, d, t = baanvak(s0+i*(L+.06),o)
        q = Vak(p,x,d,town.base(d)+HS+.05,t)
        kop0, kop1 = (.12 if i == 0 else 0.), (.12 if i == n-1 else 0.)
        rings(q,[[(u,v,z) for u,v in ((-L/2+(kop0 if z > .3 else 0.),-w),(L/2-(kop1 if z > .3 else 0.),-w),(L/2-(kop1 if z > .3 else 0.),w),(-L/2+(kop0 if z > .3 else 0.),w))]
                 for w,z in ((.24,.06),(.25,.12),(.25,.5),(.19,.6))],'NS geel')
        for w in (-1,1):
            f = Vak(q,0,0,0.,0. if w < 0 else pi)
            vlak(f,-L/2+.16,L/2-.16,.32,.45,-.262,'Lichtraam')
            vlak(f,-L/2+.02,L/2-.02,.12,.19,-.262,'NS blauw')
            for u in (-.3*L,.3*L):
                vlak(f,u-.09,u+.09,.12,.48,-.268,'NS blauw')
        q.block(0,0,.61,.7*L,.26,.04,'Zink')


trein(p,9.,5,.56)
trein(p,30.6,4,-.56)
trein(p,50.,3,.56)
p.draw('Spoor',0,0,0)
p = city_parts()
SS = 39.
x, d, t = baanvak(SS)
q = Vak(p,x,d,town.base(d)+HS,t)
A_, B_, hk = 1.16, 1.42, .3               # half shells: the corners of the roof go up and down in turn
hoekpunt = lambda i, j: (i+j)%2*2*hk
for i in range(6):
    for j in range(2):
        z = [[hoekpunt(i+a,j+b) for b in (0,1)] for a in (0,1)]
        op = lambda s, t_: ((i+s-3)*A_,(j+t_-1)*B_,1.2+(1-s)*(1-t_)*z[0][0]+s*(1-t_)*z[1][0]+s*t_*z[1][1]+(1-s)*t_*z[0][1])
        k = 4
        for a in range(k):
            for b in range(k):
                pts = [op(a/k,b/k),op((a+1)/k,b/k),op((a+1)/k,(b+1)/k),op(a/k,(b+1)/k)]
                q.face([(u,v,w+.07) for u,v,w in pts],'Wit')
                q.face(pts[::-1],'Creme')
        for (a,b),(c,e) in (((0,0),(1,0)),((1,1),(0,1))):
            if (j == 0 and b == 0) or (j == 1 and b == 1):
                (u0,v0,w0), (u1,v1,w1) = op(a,b), op(c,e)
                q.face([(u0,v0,w0-.03),(u1,v1,w1-.03),(u1,v1,w1+.1),(u0,v0,w0+.1)],'Wit')
for i in range(5):
    for v in (-B_*.5,B_*.5):
        q.vertical((i-2)*1.16,v,.0,1.45,.05,'Beton',n=6)
for v in (-1.3,0.,1.3):
    q.block(0,v,.09,8.6,.34,.14,'Stoep')
p.draw('Station',0,0,0)
town.reserve(x,d,8.,5.4,t)


def lochal():
    """The locomotive shed of 1932, now the library: three high naves behind a front of glass."""
    q = Vak(city_parts())
    W, L = 4.6, 3.
    for u,w,h in ((-1.6,1.4,1.4),(0.,1.8,1.95),(1.6,1.4,1.4)):
        q.block(u,0,h/2,w,L,h,'5a6068')
        for v,s in ((-L/2,1),(L/2,-1)):
            f = Vak(q,u,0,0.,0. if s > 0 else pi)
            nx, nz = max(3,round(w/.28)), round(h/.27)
            for i in range(nx):
                for j in range(nz):
                    vlak(f,((i+.07)/nx-.5)*w,((i+.93)/nx-.5)*w,(j+.07)*h/nz,(j+.93)*h/nz,-L/2-.015,('Lichtraam','Lichtraam','honey','cool')[(3*i+5*j)%4])
        q.block(u,0,h+.04,w+.08,L+.1,.09,'Zink')
        q.block(u,0,h+.16,.5*w,L-.5,.18,'cool')
    for s in (-1,1):
        f = Vak(q,0,0,0.,s*pi/2)
        for i in range(8):
            for j in range(3):
                vlak(f,((i+.08)/8-.5)*L,((i+.92)/8-.5)*L,.16+.4*j,.5+.4*j,-W/2-.015,('Lichtraam','cool','honey')[(i+2*j)%3])
    return q.into


zet('Heuvelse kerk',7.7,.4705,heuvelse_kerk(),.33,flood=.32,haze=.05,scale=.94)
x, d = town.spot(-5.4,.4545)
town.put(paleis(),x,d,.22,name='Paleis',flood=.34,haze=.05)
town.reserve(x+.6,d-3.4,4.6,4.4,.22)                                 # the lawns in front of it
town.put(stadhuis(),x-3.6,d+1.6,.3,name='Stadhuis',haze=.08)
zet('Westpoint',-1.35,.443,westpoint(),.34,haze=.12)
zet('StadsHeer',2.15,.4505,stadsheer(),.3,haze=.09)
zet('Interpolis',4.05,.4525,interpolis(),.24,haze=.08)
zet('Sint Dionysius ’t Heike',-8.7,.4655,bd.church(4.6,1,wall='brick',trim='stone',roof='slate',cap='slate',head='spire',slim=.9),pi+.4,flood=.3)
for name,u,top,h,n,t in (('Sint Antonius',-15.6,.459,3.5,1,.5),('Noordhoekse kerk',-11.9,.4505,3.4,2,.3),('Broekhoven',-19.2,.455,3.3,1,.8),('Goirke',12.9,.4485,3.5,1,.4),
                         ('Sint Anna',9.9,.4455,3.2,1,.7),('Hasselt',17.4,.4455,3.,1,.3),('Besterd',.5,.4455,3.,1,.5)):
    zet(name,u,top,bd.church(h,n,wall='brick',trim='stone',roof='slate',cap='slate',head='spire',slim=.9),pi+t,flood=.25)
zet('Watertoren',-13.9,.4555,watertoren(),0.,haze=.08)
zet('LocHal',11.2,.4565,lochal(),.35,haze=.06)
zet('TextielMuseum',18.6,.4545,textielmuseum(),.2,haze=.08)


def aan_wal(x, d):
    """The town begins behind the streets along the water."""
    s, o, kant = ligging(x,d)
    if s > KOP-.5:
        t = (x-haven(KOP)[0])*cos(A)+(d-haven(KOP)[1])*sin(A)
        v = (d-haven(KOP)[1])*cos(A)-(x-haven(KOP)[0])*sin(A)
        return v > 9. or abs(t) > 20.
    u = (x-GX)*cos(BA)+(d-GD)*sin(BA)
    v = (d-GD)*cos(BA)-(x-GX)*sin(BA)
    return v > (13.8 if u > 17. else 9.6) and o > (8.6 if kant > 0 else 9.)


def wijken(x, d):
    """Streets of brick houses, old mills among them, and woods at the edge."""
    r = town.rng.random()
    if d < 48.:
        return 'old' if r < .42 else 'quarter' if r < .8 else 'industry' if r < .88 else 'park'
    if d < 66.:
        return 'quarter' if r < .42 else 'old' if r < .62 else 'villas' if r < .8 else 'industry' if r < .87 else 'park'
    return ('villas','field','villas','park','field','copse','quarter','field')[int(8*r)]


town.fill(wijken,where=aan_wal,apron=.5,walls=('ae6048','c98a6a','8f4f3d','eae0cf','d9b98c','b87258'),roofs=('b0593f','8f4938','565a64','bf6c4c'),
          floors=(2,2,3,3),roof=('gable','gable','hip','flat'),lit=.34,glow=1.1,lamps=0,rise=.5,leafy=.75)
town.stats()


group('21  •  Brabant')
def verte(name, u, top, parts, haze=.3, turn=.2, **look):
    """Paint a thing on the plain, u metres from the middle of the frame."""
    x, d = polder.spot(u,top)
    bd.put(parts,name,x,d,polder.ground(x,d)-.05,turn,haze=haze,paint=True,**look)


polder.fill(kinds=('field','field','copse','field','field','copse'),where=lambda x,d: d > 84.,lamps=0,leafy=.3)
for i,(u,top,h) in enumerate(((-19.4,.4155,1.5),(-9.4,.4125,1.3),(-16.4,.4115,1.1),(5.9,.4145,1.4),(.9,.4115,1.2),(15.8,.4135,1.4),(21.2,.4145,1.4))):
    verte('Dorpskerk',u,top,bd.church(h,1,wall='brick',trim='stone',roof='slate',cap='slate',head='spire',storeys=2),.26,pi+.3*(i%3))
bd.hills('Peerke en de Regte Heide',[(-40,.3),(-24,.42),(-15,.34),(-7,.22),(0,.1),(4,-.3)],d=186.,foot=.4077,haze=.42,detail=.45,seed=4,woods=('8a6f86','9a8290'),canopy=.03)
bd.hills('Loonse en Drunense Duinen',[(3.,-.3),(6.,.16),(8.4,.5),(10.4,.34),(12.6,.74),(15.2,.46),(18.2,.7),(21.,.5),(24.,.62),(40,.6)],d=186.,foot=.4077,haze=.08,detail=.6,seed=9,woods=('ecd295','c9a669'),canopy=.02)
bd.hills('Dennenbossen',[(-40,.4),(-28,.22),(-20,.36),(-12,.16),(-4,.32),(3,.22),(8,.05),(13,.1),(18,.03),(24,.1),(40,.3)],d=170.,foot=.4082,haze=.34,detail=.5,seed=31)
bd.hills('Wandelbos',[(-40,.2),(-22,.3),(-14,.14),(-6,.2),(1,.3),(7,.2),(12,.1),(17,.16),(24,.08),(40,.2)],d=150.,foot=.4115,haze=.2,detail=.5,seed=12,lights=30)
for i,u in enumerate((9.2,10.6,12.,13.4,14.8)):
    verte('Windturbine',u,.4105,bd.turbine(4.6,angle=.5+.8*i,tone='c3cbd0'),.1,.3)
for i,u in enumerate((18.4,19.7,21.,22.3)):
    verte('Windturbine',u,.4095,bd.turbine(4.2,angle=.2+.7*i,tone='c3cbd0'),.14,.3)


group('30  •  Linden, wilgen en kastanjes')
crowns = Batch([foliage('Blad '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','5d2f33','7c4140','94554a')])
twigs, wood = city_parts(), Random(5038)
linde, wilg, kastanje, berk, beuk = (1,2,3,4), (5,6,7,8), (0,1,10,3), (10,3,4,7), (11,11,12,13)


def twijg(p, w, h, tint, n, leaf=1.):
    """Leaves around the end of a branch, the young ones on top. A leaf is as long as its share of the radius."""
    for j in range(n):
        a, u = 2.4*j+wood.uniform(-.4,.4), wood.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*w*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*w*leaf*wood.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],wood.choice(tint[1:] if u > .15 else tint[:2]))
        for _ in range(3):
            q = p.lerp(tip,wood.uniform(.35,1.05))
            e = q+(out*.3+side*wood.choice((-.42,.42))+up*wood.uniform(-.3,.24))*w*leaf
            s = (e-q).cross(up).normalized()*w*leaf*wood.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*w*leaf
            crowns.face([q,m-s,e,m+s],wood.choice(tint[1:] if u > -.1 else tint[:2]))


def boom(x, d, h, spread=1., tint=linde, takken=22, n=11, leaf=.8):
    z = grond(d)
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(takken):
        t, a = (j+.5)/takken, 2.4*j+wood.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*wood.uniform(.16,.2)*(18/takken)**.36
        twijg(xyz(*c),k*spread,k,tint,n,leaf)
    span.finish()


def treurwilg(x, d, h, lean=0.):
    """A weeping willow. The strands hang almost to the water."""
    z = grond(d)
    span = TreeSpan(x,d,z,crowns,twigs)
    X, D = x+lean*h*.5, d-.06*h
    twigs.tube((x,d,z-.05),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(18):
        a, w = 2.4*j, h*.32*sqrt((j+.5)/18)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-.9*(w/h)**1.6)
        twigs.tube((X,D,z+.48*h),c,.014*h,'Bark',.005*h,4)
        twijg(xyz(*c),.13*h,.1*h,wilg,8)
    for j in range(84):
        a, w = 2.4*j+wood.uniform(-.2,.2), h*wood.uniform(.16,.46)
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.93-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tint = wood.choice(wilg)
        for i in range(wood.randint(7,12)):
            e = q-up*.056*h+out*wood.uniform(-.006,.012)*h+side*wood.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.024*h-up*.03*h
                crowns.face([q,q.lerp(t,.5)-out*.008*h-side*.004*h,t,q.lerp(t,.5)+out*.008*h+side*.004*h],
                            tint if i%3 else wood.choice(wilg))
            q = e
    span.finish()


def bos():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


for s in (*(-67.,-63.6,-60.2,-56.8,-53.6),*stappen(-45.,-9.,3.3)):           # limes along the quays
    boom(*kade(s,-1,2.05)[:2],wood.uniform(1.75,2.1),.95)
bos()
for s in stappen(-41.,-8.,3.4):
    boom(*kade(s,1,2.2)[:2],wood.uniform(1.75,2.15),.95)
bos()
for s in stappen(-39.5,-20.,3.9):
    boom(*kade(s,1,5.0)[:2],wood.uniform(1.8,2.3),1.,kastanje)
bos()
for u in stappen(-29.,-11.,2.6):          # the yard of the mill and the road
    boom(*op_weg(u,-4.3),wood.uniform(1.4,1.75),.92,linde,18,10)
bos()
for x,d,h,t in ((-16.6,-20.,2.6,kastanje),(-18.4,-26.,2.8,linde),(-15.4,-13.4,2.2,berk),(-18.2,-15.,2.4,linde),(-4.8,-14.4,1.7,berk),(-9.6,-13.6,1.6,berk),(-18.9,-32.,2.6,linde),(-19.2,-37.4,2.4,berk)):
    boom(x,d,h,1.,t,24,12)
bos()
for x,d,h,t in ((-8.4,-47.4,3.4,beuk),(-8.6,-54.,3.,kastanje),(-1.2,-45.6,2.4,linde),(-8.,-43.2,2.3,linde),(-1.4,-54.6,2.2,berk),(-16.8,-44.6,2.5,linde),(-11.,-43.6,1.9,berk),(-17.6,-56.8,2.8,kastanje)):
    boom(x,d,h,1.,t,34 if h > 2.9 else 24,13,.7)
bos()
for x,d,h,t in ((-16.9,-58.2,2.4,linde),(-9.3,-57.1,2.1,berk),(-16.3,-66.4,2.5,linde)):
    boom(x,d,h,1.,t,22,11)
bos()
treurwilg(*kade(-46.6,-1,1.2)[:2],2.6,.12)
treurwilg(*kade(-57.6,1,.9)[:2],2.5,-.14)
treurwilg(*kade(-43.4,1,1.3)[:2],2.7,-.12)
bos()
for s,o,h,t in ((-46.8,5.6,2.2,linde),(-50.4,6.4,2.4,kastanje),(-54.6,6.2,2.2,berk),(-59.4,6.6,2.4,linde),(-48.4,7.8,2.6,linde)):
    boom(*kade(s,1,o)[:2],h,1.,t,22,11)
bos()
for i,s in enumerate(stappen(5.4,39.,3.)):         # the park on the south bank of the inner harbour
    boom(*kade(s,-1,3.1)[:2],wood.uniform(1.35,1.65),.95,linde,18,10)
    if i%2 == 0 and 8. < s < 34.:
        boom(*kade(s+.8,-1,wood.uniform(6.2,8.))[:2],wood.uniform(1.6,2.),1.,wood.choice((linde,kastanje,berk)),18,10)
bos()
for t,v,h in ((-11.,1.6,1.5),(-8.2,1.6,1.4),(-5.4,1.6,1.5),(2.6,2.4,1.4),(5.4,1.4,1.6),(7.4,3.6,1.7),(3.6,7.2,1.6),(1.2,7.6,1.5),(-1.4,8.2,1.6),(6.,7.2,1.7)):
    boom(*kopplein(t,v)[:2],h,1.,linde,16,9)
bos()
for s,o,h in ((10.6,8.4,1.7),(15.,8.6,1.8),(20.4,8.4,1.6),(26.4,8.4,1.7),(31.6,8.2,1.8)):
    boom(*kade(s,1,o)[:2],h,1.,linde,16,9)
for u,v,h in ((9.6,3.9,1.2),(13.4,9.6,1.8),(17.,9.,1.7),(24.4,9.4,1.9)):
    boom(*op_weg(u,v),h,1.,linde,16,9)
bos()

# Beds of flowers in the gardens and on the squares.
bloei = Batch([foliage('Bloem '+h,h) for h in ('d8506a','f0b83c','f4ead2','9a62a8','e07f3f','4f7f3f','6f9f4c')])


def perk(x, d, a, b, n, kleuren, turn=0., z=.03):
    for _ in range(n):
        t, k = wood.uniform(0,2*pi), sqrt(wood.random())
        u, v = a*k*cos(t), b*k*sin(t)
        X, D = x+u*cos(turn)-v*sin(turn), d+u*sin(turn)+v*cos(turn)
        q = xyz(X,D,grond(D)+z)
        h, w = wood.uniform(.07,.15), wood.uniform(.028,.045)
        e, f = xyz(cos(t),sin(t),0), xyz(-sin(t),cos(t),0)
        for i in range(2):
            s = (e if i else f)*w*1.5
            bloei.face([q-s*.4,q+s*.4,q+s+up*h*.8,q-s+up*h*.8],wood.choice((5,6)))
        top = q+up*h
        bloei.face([top-e*w-f*w*.3,top-f*w+e*.2*w,top+e*w+up*.4*w,top+f*w+up*.3*w],wood.choice(kleuren))


for x,d,a,b,k in ((-6.2,-52.8,.9,.3,(0,2)),(-3.2,-52.8,.8,.3,(3,2)),(-7.4,-49.8,.35,1.2,(1,4)),(-3.6,-45.2,.9,.3,(0,1)),(-6.4,-45.6,.9,.3,(3,0))):
    perk(x,d,a,b,130,k,VT)
for s in (-39.,-32.5,-26.,-19.4,-13.):
    x, d, a = kade(s,-1,5.75)
    perk(x,d,.9,.16,90,((0,2),(1,4),(3,2))[round(-s)%3],a+pi/2)


group('31  •  Moestuinen en hagen')
groei = Random(1868)
kern, aarde = city_parts(), city_parts()
moes = Batch([foliage('Moes '+h,h) for h in ('4c7a62','5f8f4a','8fb054','b2c864','3f6b38','d8506a','f0b83c','e07f3f','f4ead2','9a62a8','c23a2c')])
hagen = Batch(crowns.palette)


def haag(punten, h=.3, b=.2, tint=(5,2,1,3), dicht=85):
    """A clipped hedge: small leaves on a dark core."""
    for (x0,d0),(x1,d1) in zip(punten,punten[1:]):
        L, a = hypot(x1-x0,d1-d0), atan2(d1-d0,x1-x0)
        z = grond((d0+d1)/2)
        Vak(kern,x0,d0,z,a).block(L/2,0,.45*h,L,.84*b,.94*h,'Haag')
        for _ in range(round(L*dicht)):
            t, s = groei.random(), groei.choice((-1,0,0,1))
            w, y = (groei.uniform(-.5,.5)*b, h*groei.uniform(.92,1.06)) if s == 0 else (s*b*.46, h*groei.uniform(.08,.96))
            c = xyz(x0+(x1-x0)*t-sin(a)*w,d0+(d1-d0)*t+cos(a)*w,z+y)
            e = Vector([groei.uniform(-1,1) for _ in range(3)]).normalized()*groei.uniform(.04,.075)
            f = e.orthogonal().normalized()*e.length*.6
            hagen.face([c-e,c-f,c+e,c+f],groei.choice(tint))


def struik(x, d, h, tint=linde, n=6):
    """A round shrub down to the ground."""
    z = grond(d)
    span = TreeSpan(x,d,z,crowns,twigs)
    for j in range(n):
        a = 2.4*j
        w = .42*h*sqrt(j/n)
        twijg(xyz(x+w*cos(a),d+w*sin(a),z+h*(.62-.36*j/n)),.42*h,.4*h,tint,8,.8)
    span.finish()


def rozet(q, r, h, tint, n=5):
    """Leaves or petals around a point."""
    t = groei.uniform(0,2*pi)
    for i in range(n):
        a = t+2*pi*i/n
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        moes.face([q,q+out*r*.6+side*r*.42+up*h*.7,q+out*r+up*h,q+out*r*.6-side*r*.42+up*h*.7],groei.choice(tint))


def gewas(q, soort):
    """One plant."""
    if soort == 'kool':
        rozet(q,.075,.05,(0,0,1),6)
    elif soort == 'sla':
        rozet(q,.062,.045,(2,3),6)
    elif soort == 'loof':
        rozet(q,.055,.13,(1,2,4),6)
    elif soort == 'dahlia':
        rozet(q,.06,.12,(1,4))
        rozet(q+up*.17,.045,.014,(groei.choice((5,5,7,8,9,6)),),6)
    else:                                 # tall plants on a stake: tomatoes, beans, sunflowers
        h = {'tomaat':.34,'boon':.54,'zon':.5}[soort]*groei.uniform(.88,1.1)
        s = xyz(.011,0,0)
        moes.face([q-s,q+s,q+s+up*h,q-s+up*h],4)
        for i in range(5):
            rozet(q+up*h*(.12+.18*i),.085-.008*i,.03,(1,2,4),4)
        if soort == 'zon':                # the heads look to the viewer
            c, s, t = q+up*(h+.02)-xyz(0,.02,0), xyz(.066,0,0), up*.062
            moes.face([c+s,c+(s+t)*.8,c+t,c+(t-s)*.8,c-s,c-(s+t)*.8,c-t,c+(s-t)*.8],6)
            moes.face([p+(c-p)*.55-xyz(0,.006,0) for p in (c+s,c+t,c-s,c-t)],7)
        elif soort == 'tomaat':
            for i in range(3):
                rozet(q+up*h*(.25+.22*i)-xyz(groei.uniform(-.04,.04),.05,0),.024,.012,(10,),4)


def schuurtje(p, w, l, h, muur, dak, turn=0.):
    """A garden shed with a door in its gable. p is a frame on the spot."""
    q = Vak(p,0,0,0.,turn)
    q.block(0,0,h/2-.05,w,l,h+.1,muur)
    zadel(q,0,0,w,l,h,.42*w,dak,muur,.05)
    vlak(q,-.13*w,.2*w,.02,.84*h,-l/2-.012,'Wit')
    vlak(q,-.11*w,.18*w,.04,.8*h,-l/2-.02,'2f4a3c')
    for s in (-1,1):
        q.tube((s*(w/2+.04),-l/2-.015,h-.03),(0,-l/2-.015,h+.42*w+.01),.018,'Wit',n=4)


def kas(p, w, l, h, turn=0.):
    """A greenhouse."""
    q = Vak(p,0,0,0.,turn)
    q.block(0,0,.03,w,l,.1,'Baksteen licht')
    q.block(0,0,h/2+.04,w-.04,l-.04,h-.08,'cool')
    zadel(q,0,0,w,l,h,.36*w,'cool','cool',.02)
    for s in (-1,1):
        for i in range(5):
            v = (i/4-.5)*l
            q.tube((s*w/2,v,.06),(s*w/2,v,h),.011,'Wit',n=4)
            q.tube((s*w/2,v,h),(0,v,h+.36*w+.01),.011,'Wit',n=4)
        q.tube((s*w/2,-l/2,h),(s*w/2,l/2,h),.013,'Wit',n=4)
        for u in (0.,s*w/4):
            q.tube((u,s*(l/2+.005),.06),(u,s*(l/2+.005),h+.36*w*(1-2*abs(u)/w)),.01,'Wit',n=4)
    q.tube((0,-l/2,h+.36*w),(0,l/2,h+.36*w),.014,'Wit',n=4)


def veld(p, u0, u1, v0, v1, soorten, stap=.34):
    """Beds that run away from the viewer, each with its own crop."""
    for i,u in enumerate(stappen(u0+.15,u1-.15,stap)):
        soort = soorten[i%len(soorten)]
        w = min(.13,stap/2-.01)
        aarde.face([(*p.point(a,b)[:2],.016) for a,b in ((u-w,v0),(u+w,v0),(u+w,v1),(u-w,v1))],'Aarde')
        hoog = soort in ('tomaat','boon','zon')
        for v in stappen(v0+.08,v1-.08,.17 if hoog else .125):
            for e in ((0.,) if hoog else (-.06,.06)):
                gewas(xyz(*p.point(u+e+groei.uniform(-.015,.015),v+groei.uniform(-.02,.02))[:2],.016),soort)


# Allotments in the lower corner: a path with three gardens on either side.
MT0 = Vak(None,-12.1,-61.6,0.,VT)
perceel([MT0.point(u,v)[:2] for u,v in ((-1.46,-6.),(-.94,-6.),(-.94,4.6),(-1.46,4.6))],'Grind',.014,aarde)
for i,(u0,u1,v0,v1,links,rechts,huisje) in enumerate((
        (-5.3,-1.6,1.4,4.2,('kool','sla','loof','kool','dahlia'),('boon','boon'),0),
        (-.8,2.2,1.4,4.2,('loof','sla','dahlia','kool'),('zon',),1),
        (-5.3,-1.6,-1.8,1.,('dahlia','loof','kool','sla','loof'),('tomaat','tomaat'),2),
        (-.8,2.2,-1.8,1.,('sla','kool','loof','sla'),('boon','tomaat'),3),
        (-5.3,-1.6,-5.,-2.2,('kool','kool','sla','dahlia','loof'),('zon','boon'),4),
        (-.8,2.2,-5.,-2.2,('dahlia','loof','sla','kool'),('tomaat',),5))):
    s = 1 if u0 > -1. else -1             # the shed stands on the side away from the path
    binnen, buiten = (u0,u1) if s > 0 else (u1,u0)
    P = lambda u, v: MT0.point(u,v)[:2]
    haag([P(binnen+s*.7,v0),P(buiten,v0),P(buiten,v1)],.24,.17)
    haag([P(binnen,v0+.8),P(binnen,v1)],.24,.17)
    m = buiten-s*1.1
    q = Vak(None,*P(buiten-s*.62,v1-.62),0.,VT)
    schuurtje(Vak(kern,*q.at[:2],0.,VT),.74,.8,.52,('Scheepsgroen','Creme','Scheepsblauw','Eik','Roest','Wit')[huisje],('Pannen donker','Dakleer','Pannen','Dakleer','Pannen donker','Pannen')[huisje],-s*.12)
    if huisje in (0,3,4):
        kas(Vak(kern,*P(buiten-s*.62,v0+.85),0.,VT),.66,1.05,.4)
    else:
        veld(MT0,*sorted((buiten-s*.2,buiten-s*1.05)),v0+.25,v1-1.25,('sla','kool'))
    a, b = sorted((binnen+s*.2,m))
    veld(MT0,a,b,v0+.25,v1-.55,links)
    veld(MT0,a,b,v1-.42,v1-.18,rechts,.22)
for x,d,h in ((-13.6,-57.7,1.25),(-10.4,-60.3,1.2),(-15.6,-60.9,1.3),(-9.9,-63.5,1.2)):      # apple trees
    boom(x,d,h,1.25,berk,14,9)
    for j in range(16):
        a, w = 2.4*j, h*.36*sqrt((j+.5)/16)
        rozet(xyz(x+w*cos(a),d+w*sin(a)-.04,h*groei.uniform(.42,.84)),.03,.02,(10,5),4)


for i,(u,v) in enumerate(((2.75,3.),(2.95,.2),(2.8,-2.5),(2.7,-4.7))):      # an orchard strip with beehives between the gardens and the cottages
    x, d, _ = MT0.point(u,v)
    boom(x,d,1.15,1.2,(berk,linde)[i%2],12,8)
for i,(u,v) in enumerate(((2.6,1.9),(2.62,1.5),(2.64,1.1),(2.7,-1.2),(2.72,-1.6))):
    q = Vak(kern,*MT0.point(u,v)[:2],0.,VT-.4)
    q.block(0,0,.05,.2,.2,.1,'Eik')
    q.block(0,0,.19,.22,.22,.18,('f0b83c','e8e4d6','7fa3b8','e8e4d6','d98a70')[i])
    q.block(0,0,.295,.26,.26,.03,'Zink')


def achtertuin(x, d, turn, w, i, diep=2.):
    """A back garden behind a cottage: hedges, a shed at the end, a terrace and a bed."""
    q = Vak(None,x,d,0.,turn)
    P = lambda u, v: q.point(u,1.1+v)[:2]
    haag([P(w/2,.12),P(w/2,diep),P(-w/2+.5,diep)],.26,.14)
    perceel([P(u,v) for u,v in ((-w/2+.1,.02),(w/2-.1,.02),(w/2-.1,.55),(-w/2+.1,.55))],'Stoep',.016,aarde)
    if i%3 != 1:
        schuurtje(Vak(kern,*P(-.34*w,diep-.36),0.,turn+pi/2*(i%2)),.52,.56,.4,('Eik','Scheepsgroen','Creme','Roest')[i%4],'Dakleer')
    if i%3 != 0:                          # the washing
        for u in (-.62,.62):
            X, D = P(u,1.05)
            kern.vertical(X,D,0.,.44,.014,'Wit',n=4)
        kern.tube((*P(-.62,1.05),.42),(*P(.62,1.05),.42),.005,'Rubber',n=3)
        for k in range(5):
            (X,D), (E,F) = P(-.52+.22*k,1.05), P(-.36+.22*k,1.05)
            kern.face([(X,D,.42-(.15,.2,.12)[k%3]),(E,F,.42-(.15,.2,.12)[k%3]),(E,F,.42),(X,D,.42)],('Wit','c9503f','Zeil','3f6a8f','e2ad55')[(k+i)%5])
    else:
        X, D = P(.2,.95)
        struik(X,D,.5,kastanje,5)
    for k in range(9):
        gewas(xyz(*P(w/2-.24+groei.uniform(-.06,.06),.6+.14*k),.0),'dahlia')


for i in range(6):
    achtertuin(*aan_kade(-54.8-1.75*i,1,3.3,2.2),1.72,i,2.3)
for i in range(7):
    achtertuin(*aan_kade(-55.6-1.75*i,-1,6.6,2.2),1.72,i+1,1.4)
    for a,b in ((-.8,-.18),(.2,.8)):      # low hedges and beds in front
        s = -55.6-1.75*i
        haag([kade(s+t,-1,5.66)[:2] for t in (a,b)],.2,.12)
        X, D, t = kade(s+(a+b)/2,-1,6.2)
        perk(X,D,.28,.14,34,((0,2),(1,4),(3,2),(0,1))[i%4],t+pi/2)
for s in stappen(-63.4,-46.4,2.1):        # shrubs behind the gardens on the north bank
    if abs(s-DS) > 1.:
        struik(*kade(s,1,8.4+groei.uniform(-.2,.5))[:2],groei.uniform(.6,1.),groei.choice((linde,kastanje,berk,beuk)))

for s,o,h,t in ((-65.,10.4,1.9,berk),(-61.6,11.6,2.1,linde),(-57.6,10.6,1.8,kastanje),(-54.6,12.4,2.2,linde),(-47.6,11.2,2.,berk),(-44.,12.6,2.3,linde),(-40.6,9.4,2.,kastanje)):
    boom(*kade(s,1,o)[:2],h,1.,t,18,10)
for o in (6.2,9.6):                       # hedges along the path from the old bridge
    haag([kade(DS-.95,1,o+e)[:2] for e in (0.,2.6)],.28,.18)
    haag([kade(DS+.95,1,o+e)[:2] for e in (.6,3.)],.28,.18)

# The garden of the villa, the yard of the mill and the green around the flats.
haag([(-9.7,-41.6),(-9.3,-45.4),(-8.6,-52.8)],.34,.22)
haag([(x,d) for x,d,_ in (kade(s,-1,5.72) for s in (-42.6,-45.,-47.4,-49.4,-51.4))],.34,.2)
haag([(-9.7,-41.6),(-6.2,-41.1)],.34,.22)
haag([(-4.6,-40.9),(-1.6,-41.6)],.34,.22)
haag([fabriek(None).point(-W-.9,v)[:2] for v in (.2,3.4,6.6,9.8)],.36,.24)
haag([(-17.4,-57.2),(-13.6,-56.9),(-9.6,-56.3)],.32,.2)
for x,d,h,t in ((-9.,-46.,.8,linde),(-2.4,-47.6,.7,kastanje),(-2.1,-44.4,.8,berk),(-7.4,-52.6,.7,linde),(-6.9,-44.6,.7,berk),(-17.4,-37.8,.9,linde),(-17.8,-33.6,1.,kastanje),(-18.,-29.6,.9,berk),(-18.6,-22.8,1.1,linde),
                (-10.4,-46.8,.8,berk),(-17.3,-47.,.9,linde),(-17.2,-52.4,.8,kastanje)):
    struik(x,d,h,t)
for x,d,a,b,k in ((-3.,-46.2,.5,.9,(0,2)),(-6.9,-46.8,.4,.9,(1,4)),(-2.6,-42.4,.8,.22,(3,2)),(-7.6,-42.2,1.,.22,(0,1))):
    perk(x,d,a,b,90,k,VT)
bos()
hagen.flush('Crown clusters')['breeze'] = .34
bloei.flush('Terrace flowers')['breeze'] = .3
moes.flush('Terrace flowers')['breeze'] = .3
kern.draw('Schuurtjes en kassen',0,0,0)
aarde.draw('Road bed • moestuinen',0,0,0)


group('40  •  Verkeer')
def bus(p, u, v, keer, L=2.9):
    """A city bus in the white, red and purple of Brabant."""
    x, d = op_weg(u,v)
    q = Vak(p,x,d,grond(d)+.03,BA+(pi if keer < 0 else 0.))
    profiel = [(-.27,.08),(.27,.08),(.275,.5),(.22,.62),(-.22,.62),(-.275,.5)]
    rings(q,[[(a,b*k,z) for b,z in profiel] for a,k in ((-L/2,.94),(-L/2+.08,1.),(L/2-.1,1.),(L/2,.9))],'Wit')
    for s in (-1,1):
        q.block(-.02,s*.276,.41,L-.3,.012,.2,'Lichtraam')
        q.block(-.4*L,s*.277,.2,.2*L,.012,.14,'7a2d7d')
        q.block(.02,s*.277,.2,.6*L,.012,.14,'c8203c')
        for a in (-.32*L,.3*L):
            q.block(a,s*.262,.07,.2,.05,.16,'Rubber')
        q.block(s*(L/2),0,.4,.02,.42,.24,'cool')
    q.block(0,0,.65,.62*L,.36,.07,'Beton')


LAKIER = ('b23a33','e9e6df','2d3f59','8b9198','3b3d42','e4e2dc','4c6b58','c9ccce','7f8e9c','d9b23c')


def auto(p, x, d, a, kleur=None, z=.02, k=1.):
    q, kleur = Vak(p,x,d,grond(d)+z,a,k), kleur or lot.choice(LAKIER)
    def bak(rows, m):
        rings(q,[[(o+c*l,e*w,h) for c,e in ((-1,-.8),(-.92,-1),(.9,-1),(1,-.75),(1,.75),(.9,1),(-.92,1),(-1,.8))] for o,l,w,h in rows],m)
    bak([(0,.44,.18,.05),(0,.45,.185,.12),(-.01,.42,.175,.18)],kleur)
    bak([(-.05,.31,.16,.18),(-.07,.21,.135,.29)],'cool')
    q.block(-.07,0,.297,.41,.26,.016,kleur)
    for s in (-1,1):
        q.block(.445*s,.11,.12,.02,.06,.04,'opal' if s > 0 else 'b43020')
        q.block(.445*s,-.11,.12,.02,.06,.04,'opal' if s > 0 else 'b43020')
        for u in (-.28,.28):
            q.block(u,.17*s,.055,.16,.045,.11,'Rubber')


def busje(p, x, d, a, kleur, z=.02):
    """A delivery van."""
    q = Vak(p,x,d,grond(d)+z,a)
    rings(q,[[(u,s*w,h) for u,s in ((-.6,-1),(.6 if h < .3 else .42,-1),(.6 if h < .3 else .42,1),(-.6,1))] for w,h in ((.2,.06),(.21,.3),(.2,.52))],kleur)
    q.face([(.605,-.17,.28),(.605,.17,.28),(.43,.17,.5),(.43,-.17,.5)],'cool')
    for s in (-1,1):
        q.block(.34,s*.206,.38,.2,.012,.14,'cool')
        for u in (-.38,.38):
            q.block(u,.19*s,.07,.18,.045,.14,'Rubber')


r = Random(77)
p = city_parts()
bus(p,12.6,-.85,1)
bus(p,-19.6,.85,-1)
for u,v,s in ((-13.4,-.85,1),(-16.2,-.85,1),(-15.6,.85,-1),(-24.,-.85,1),(-1.2,-.85,1),(-6.6,.85,-1),(1.4,.85,-1),(8.2,.85,-1),(17.4,-.85,1),(18.8,.85,-1),(22.,.85,-1),(-11.6,.85,-1)):
    x, d = op_weg(u,v)
    auto(p,x,d,BA+(pi if s < 0 else 0.),z=.045)
busje(p,*op_weg(-9.,-.85),BA,'Wit',.045)
busje(p,*op_weg(15.6,.85),BA+pi,'e0a63c',.045)
for kant,o,a0,a1,dicht in ((-1,2.82,-68.,-9.,.6),(-1,4.32,-68.,-9.,.3),(1,2.9,-41.,-7.,.62),(1,4.3,-41.,-7.,.4),(-1,4.35,9.6,40.,.55)):
    for s in stappen(a0,a1,1.04):         # parked along the kerbs
        if r.random() < dicht and abs(s+51.) > 1.2:
            x, d, a = kade(s,kant,smal(s,kant,o))
            auto(p,x,d,a+pi/2*(1 if r.random() < .5 else -1))
for s,kant,k in ((-14.,-1,1),(-27.,-1,-1),(-37.,1,1),(-22.,1,-1)):
    x, d, a = kade(s,kant,3.55)
    auto(p,x,d,a+k*pi/2)
P0 = Vak(None,-10.6,-15.7,0.,BA*.75)      # the car park of the mill
for v,h in ((-3.3,1),(-1.3,-1),(.7,1),(2.7,-1)):
    for i in range(20):
        u = -8.+.62*i
        x, d = P0.point(u,v)[:2]
        if r.random() < .68 and hypot(x-KX,d-KD) > 3. and hypot(x-SX,d-SD) > 1.4 and u < 4.6:
            auto(p,x,d,P0.hoek+h*pi/2)
for x,d,a in ((-15.6,-54.6,.3),(-12.2,-54.2,1.8),(-3.4,-55.4,1.7),(-14.4,-39.4,MT),(-9.2,-39.3,MT+pi)):
    auto(p,x,d,a)
busje(p,-11.,-52.6,VT-.4,'Scheepsblauw')
p.draw('Verkeer',0,0,0)


group('41  •  Aan de kade')
def bankje(p, x, d, a):
    q = Vak(p,x,d,grond(d),a)
    q.block(0,0,.13,.62,.2,.03,'Eik')
    q.block(0,.1,.24,.62,.025,.12,'Eik')
    for u in (-.24,.24):
        q.block(u,.02,.07,.04,.2,.14,'Gietijzer')


def parasol(p, x, d, s=.42, h=.78, m='Zeil'):
    z = grond(d)
    p.vertical(x,d,z,z+h,.016,'Gietijzer',n=4)
    lathe(p,x,d,[(z+h-.17,s),(z+h-.13,s),(z+h,.03)],m,8,pi/8,caps=False)


def tafel(p, x, d, a, gasten=0):
    q = Vak(p,x,d,grond(d),a)
    q.vertical(0,0,0,.17,.02,'Gietijzer',n=4)
    q.vertical(0,0,.16,.18,.12,'Wit',n=8)
    for s in (-1,1):
        q.block(s*.23,0,.1,.11,.11,.02,'Eik')
        q.block(s*.28,0,.17,.02,.11,.14,'Eik')
        if gasten:
            gasten -= 1
            q.vertical(s*.23,0,.11,.27,.045,r.choice(zomer),.055,n=6)
            q.vertical(s*.23,0,.28,.35,.032,'d9a27c',.036,n=6)
            q.vertical(s*.23,0,.33,.38,.042,r.choice(('49342a','322a23','c9a279')),.026,n=6)


zomer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
p = city_parts()
for kant,a,b in ((-1,-68.,-52.6),(1,-64.,-52.6),(-1,-45.,-7.),(1,-42.,-7.),(-1,5.,41.),(1,5.,41.)):      # bollards and benches
    for s in stappen(a,b,2.1):
        x, d, _ = kade(s,kant,.17)
        z = grond(d)
        lathe(p,x,d,[(z,.06),(z+.04,.06),(z+.06,.04),(z+.16,.038),(z+.18,.06),(z+.23,.05)],'Gietijzer',7)
    for s in stappen(a+1.6,b-1.,4.2):
        x, d, t = kade(s,kant,1.5 if not (kant > 0 and s > 0) else .7)
        bankje(p,x,d,t-kant*pi/2)
for s in (-66.6,-59.8,*stappen(-44.,-8.,8.3)):                                          # planters and bins
    x, d, t = kade(s+1.4,-1,1.3)
    q = Vak(p,x,d,0.,t)
    q.block(0,0,.11,.44,.9,.22,'Roest')
    span = TreeSpan(x,d,0.,crowns,twigs)
    for i in range(3):
        X, D, _ = q.point(0.,(i-1)*.28)
        twijg(xyz(X,D,.32),.2,.17,(linde,kastanje,berk)[i],12,.8)
    span.finish()
bos()
x, d, a = kade(-28.6,-1,1.25)                                            # the hand crane on the museum quay
q = Vak(p,x,d,0.,a+.5)
q.vertical(0,0,0.,.1,.36,'Arduin',n=12)
q.vertical(0,0,.1,1.5,.09,'Scheepsgroen',.07,n=8)
q.block(-.2,0,.6,.46,.4,.6,'Scheepsgroen')
q.block(-.52,0,.42,.26,.34,.34,'Gietijzer')
for v in (-.07,.07):
    q.tube((.04,v,.34),(1.5,v*.4,2.05),.03,'Scheepsgroen',n=5)
q.tube((-.06,0,1.5),(1.5,0,2.05),.014,'Rubber',n=3)
q.tube((-.44,0,.6),(-.02,0,1.52),.014,'Rubber',n=3)
for i in range(1,6):
    t = i/6
    q.tube((.04+1.46*t,-.07*(1-.6*t),.34+1.71*t),(.04+1.46*t,.07*(1-.6*t),.34+1.71*t),.014,'Scheepsgroen',n=3)
q.tube((1.5,0,2.02),(1.5,0,1.1),.01,'Rubber',n=3)
q.block(1.5,0,1.04,.1,.07,.12,'Gietijzer')
x, d, a = kade(-22.,-1,1.1)                                              # an anchor on a plinth
q = Vak(p,x,d,0.,a-.6)
q.block(0,0,.07,.7,.44,.14,'Arduin')
q.tube((0,0,.16),(0,.0,.82),.035,'Gietijzer',n=6)
q.tube((-.2,0,.72),(.2,0,.72),.028,'Gietijzer',n=5)
for s in (-1,1):
    q.tube((0,0,.17),(s*.2,0,.24),.034,'Gietijzer',n=5)
    q.tube((s*.2,0,.24),(s*.32,0,.44),.034,'Gietijzer',.01,n=5)
p.draw('Aan de kade',0,0,0)

p = city_parts()                          # terraces
r = Random(31)
doek = ('Zeil','c8392c','Zeil','2f6f8f','Zeil','d9a441')
for s in stappen(5.,36.,1.45):
    if abs(s-15.8) > .6:
        for o in ((1.2,2.4) if s < 26. else (1.7,)):
            x, d, a = kade(s+r.uniform(-.1,.1),1,o)
            parasol(p,x,d,.46,.8,doek[int(s/4.6)%6])
            tafel(p,x+.06,d-.08,a+r.uniform(-.5,.5),r.choice((1,2,2)))
for u,v in ((8.7,3.8),(7.6,4.6),(7.9,5.6),(6.8,5.4),(9.4,-4.4),(10.6,-4.6)):
    x, d = op_weg(u,v)
    parasol(p,x,d,.46,.8,'c8392c' if v > 0 else 'Zeil')
    tafel(p,x+.06,d-.08,u,2)
for t,v in ((1.6,1.6),(2.6,3.4),(3.4,2.2),(-4.6,1.3),(-3.4,1.2),(-.4,1.1),(.8,1.1),(-2.,1.1)):
    x, d, _ = kopplein(t,v)
    parasol(p,x,d,.46,.8,'Zeil')
    tafel(p,x+.06,d-.08,t,2)
for s in (-9.8,-11.4,-13.,-41.2,-42.6):
    x, d, a = kade(s,-1,1.2)
    parasol(p,x,d,.46,.8,'Zeil' if s > -20. else '2f6f8f')
    tafel(p,x+.06,d-.08,a,2)
for x,d in ((-1.6,-51.4),(-1.2,-49.8),(-6.8,-47.6)):
    parasol(p,x,d,.46,.8,'Zeil')
    tafel(p,x+.06,d-.08,x,2)
p.draw('Terrassen',0,0,0)


def kraam(p, x, d, a, kleur, waren=('d8506a','f0b83c','6f9f4c','e07f3f','f4ead2','8f5f3a'), w=1.02, l=.6):
    """A market stall under a striped cloth, with crates on the counter."""
    q = Vak(p,x,d,grond(d),a)
    q.block(0,-.04,.13,.9*w,.42,.26,'Eik')
    q.block(0,-.26,.13,.94*w,.02,.22,'Zeil')
    for i in range(6):
        for j in range(2):
            q.block((i-2.5)*.15*w,-.16+.18*j,.285+.03*j,.125*w,.15,.06,waren[(i*(j+1)+j)%len(waren)])
    for u in (-w/2,w/2):
        for v in (-l/2,l/2):
            q.vertical(u,v,0.,.6+.1*(v > 0),.014,'Zink',n=4)
    for i in range(8):
        u0, u1 = (i/8-.5)*1.12*w, ((i+1)/8-.5)*1.12*w
        m = kleur if i%2 else 'Zeil'
        q.face([(u0,-l/2-.12,.6),(u1,-l/2-.12,.6),(u1,.06,.78),(u0,.06,.78)],m)
        q.face([(u0,.06,.78),(u1,.06,.78),(u1,l/2+.1,.66),(u0,l/2+.1,.66)],m)
        q.face([(u0,-l/2-.12,.52),(u1,-l/2-.12,.52),(u1,-l/2-.12,.6),(u0,-l/2-.12,.6)],m)
    return q


p = city_parts()                          # a small market on the south bank, and a fish stall by the old bridge
markt = []
for u,v,kleur in ((-12.8,5.3,'c8392c'),(-11.5,5.3,'2f6f8f'),(-10.2,5.3,'3f8f6a'),(-8.9,5.3,'d9a441'),(-12.6,7.3,'3f8f6a'),(-11.3,7.3,'d9a441'),(-10.,7.3,'c8392c'),(-12.4,9.2,'2f6f8f'),(-11.,9.2,'c8392c')):
    x, d = op_weg(u,v)
    kraam(p,x,d,BA,kleur)
    markt += [(*op_weg(u+k,v-.72),n) for k,n in ((-.24,1),(.22,2))]
x, d, a = kade(-57.2,-1,1.2)
q = kraam(p,x,d,a+pi/2-.9,'2f6f8f',('e8eef0','c9d3d8','f2b8a0','dfe6e8'),1.3,.7)
q.block(.2,.5,.34,1.5,.36,.68,'Wit')
markt += [(x-.5,d-.8,2),(x+.3,d-.9,1)]
p.draw('Markt',0,0,0)


group('42  •  Mensen')
r = Random(404)
wandel = []
for n,kant,a,b,o0,o1 in ((40,-1,-46.,-7.,.5,2.3),(24,1,-41.,-7.,.5,1.9),(12,-1,-46.,-7.,4.7,5.3),(22,-1,5.,41.,.5,2.4),(34,1,5.,38.,.4,3.3),(9,1,-64.,-46.,.4,1.2),(15,-1,-67.,-48.,.5,2.4)):
    for _ in range(n):
        x, d, _a = kade(r.uniform(a,b),kant,r.uniform(o0,o1))
        wandel.append((x,d,grond(d)+.01,r.choice((1,2,2,3))))
for u in [r.uniform(-28.,24.) for _ in range(40)]:
    x, d = op_weg(u,r.choice((-1,1))*2.76)
    wandel.append((x,d,grond(d)+.075,r.choice((1,1,2))))
for _ in range(18):
    x, d = P0.point(r.uniform(-8.,8.),r.uniform(-4.4,4.4))[:2]
    if hypot(x-KX,d-KD) > 2.6 and hypot(x-SX,d-SD) > 1.:
        wandel.append((x,d,.02,r.choice((1,2,2,3))))
for _ in range(16):
    x, d, z = kopplein(r.uniform(-9.,8.),r.uniform(.5,2.6))
    wandel.append((x,d,z+.01,r.choice((1,2,2,3))))
for _ in range(9):
    wandel.append((r.uniform(-17.,-2.),-39.4+MT*r.uniform(-1.,1.)*4.,.02,r.choice((1,2))))
wandel += [(x,d,grond(d)+.01,n) for x,d,n in markt]
wandel += [(*MT0.point(u,v)[:2],.02,n) for u,v,n in ((-1.2,-4.4,2),(-1.2,1.1,1),(-1.25,3.2,2),(1.9,-1.9,1),(-3.4,1.2,1))]
wandel += [(-4.6,-52.9,.03,2),(-5.4,-43.4,.03,3),(-2.6,-47.2,.03,2)]
z0 = HB+.06
for u,v,n in ((-.9,-1.6,2),(.6,-1.9,1),(1.7,-1.5,2),(-2.,.6,2),(.2,.8,3),(1.6,1.2,1)):      # visitors in the glass room
    x, d = op_weg(HU+u,v)
    wandel.append((x,d,z0,n))
x, d, _ = haven(DS)
wandel += [(x-1.2,d+.3,.09,2),(x+1.6,d-.2,.09,1)]
strollers('Tilburgers',9,wandel,zomer,.4)
p = city_parts()
for u,s in [(r.uniform(-27.,24.),s) for s in (-1,1) for _ in range(11)]:
    x, d = op_weg(u,-2.*s)
    fiets(p,x,d,BA if s > 0 else BA+pi,grond(d)+.045,rijder=r.choice(zomer))
for s,kant,k in ((-12.,-1,1),(-19.,-1,-1),(-31.,-1,1),(-39.,-1,-1),(-14.,1,1),(-26.,1,-1),(9.,-1,1),(22.,-1,-1),(-49.4,-1,1),(-55.,1,1),(-60.4,1,-1),(-61.6,-1,1),(-65.,-1,-1)):
    x, d, a = kade(s,kant,smal(s,kant,3.4))
    fiets(p,x,d,a+k*pi/2,rijder=r.choice(zomer))
fiets(p,*haven(DS,.6)[:2],haven(DS)[2],.09,rijder='3f6a8f')
for i in range(26):                       # bicycles in front of the mill, the warehouse and the restaurant
    if r.random() < .85:
        x, d = fabriek(None).point(.3+.15*i if i < 15 else -2.+.15*(i-15),-.5)[:2]
        fiets(p,x,d,MT+pi/2+r.uniform(-.1,.1))
for i in range(16):
    if r.random() < .85:
        fiets(p,*op_weg(13.6+.15*i,3.75),BA+pi/2+r.uniform(-.1,.1))
for i in range(14):
    if r.random() < .85:
        x, d, _ = kopplein(-5.2+.15*i,2.6)
        fiets(p,x,d,A+pi/2+r.uniform(-.1,.1))
p.draw('Fietsen',0,0,0)
for i,(x,d,z,w,m) in enumerate(vlaggen):
    tricolour('Vlag %d'%(i+1),x,d,z,w,m,.18-.3*(i%3))


group('43  •  Licht')
p = city_parts()
for i,s in enumerate((-65.4,-61.9,-58.4,-54.9,*stappen(-46.,-7.5,3.5))):
    lantaarn(p,*kade(s,-1,2.42)[:2],1.15,1.3 if i%4 != 2 else 0.)
for i,s in enumerate(stappen(-42.,-7.,3.6)):
    lantaarn(p,*kade(s,1,2.4)[:2],1.15,1.3 if i%4 != 1 else 0.)
for i,s in enumerate(stappen(5.6,40.,4.)):
    lantaarn(p,*kade(s,-1,2.6)[:2],1.1,1.3 if i%3 != 2 else 0.)
    lantaarn(p,*kade(s,1,.5)[:2],1.1,1.3 if i%3 != 1 else 0.)
for i,u in enumerate(stappen(-27.,24.,4.1)):
    if not -9.6 < u < 4.4:
        for s in (-1,1):
            x, d = op_weg(u+(0. if s > 0 else 2.),s*(DEK+.18))
            lantaarn(p,x,d,1.5,1.7 if (i+(s > 0))%2 else 0.,.6,BA-s*pi/2)
for x,d,k in ((*op_weg(-11.6,6.3),1.4),(*MT0.point(-1.2,-1.9)[:2],1.),(*MT0.point(-1.2,4.4)[:2],1.),(-14.6,-16.2,1.4),(-5.2,-16.4,1.4),(-13.,-39.9,1.4),(-6.6,-38.8,1.4),(-3.,-53.4,1.2),(-11.,-54.6,1.3),(-17.,-49.,0.)):
    lantaarn(p,x,d,1.2,k)
for s,kant in ((-49.4,-1),(-52.4,1),(-57.,1),(-61.4,1)):
    lantaarn(p,*kade(s,kant,1.)[:2],1.05,1.2)
for t,v in ((-6.4,1.2),(1.8,2.6),(6.2,1.4),(-12.,2.)):
    lantaarn(p,*kopplein(t,v)[:2],1.1,1.3)
p.draw('Lantaarns',0,0,0)
for (x,d,z),k in lichten:
    # The lantern glass shows in the water, not the light source inside it.
    lamp('Tilburg • licht',xyz(x,d,z),40.*k,.1,'ffc47c').visible_glossy = False
for u,v in ((-1.3,-.6),(1.3,-.6),(0.,1.4)):   # the glass room glows from within
    x, d = op_weg(HU+u,v)
    lamp('Zaal • licht',xyz(x,d,HT-.45),30.,.3,'ffe0ae').visible_glossy = False
for (u,v,z),(a,b,c),k in (((-8.6,-5.6,.3),(-4.6,-VW,4.4),120.),((1.6,-6.4,-.3),(-.6,-VW,3.),90.),((-9.6,4.6,.3),(-6.,VW,4.6),70.),((4.4,4.4,.3),(-.4,VW,2.8),60.)):
    lamp('Brug • schijnwerper',xyz(*op_weg(u,v),z),k,.4,'fff0d8',xyz(*op_weg(a,b),c)).visible_glossy = False

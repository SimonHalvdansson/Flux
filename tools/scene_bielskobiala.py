"""Bielsko-Biała. Sułkowski Castle above ulica 3 Maja and the mouth of the railway tunnel, before the Silesian Beskids.

The camera stands above the lower town and looks south-south-west, bearing 200 degrees, so the evening sun stands on the right.
Bearings from coordinates, from left to right: city hall (146 degrees, moved in to the left edge), the Polish Theatre (189, moved
in to the side of the castle), Klimczok (197), the castle (200), Szyndzielnia (203) and St Nicholas' cathedral (204). Skrzyczne on
the left and the Lutheran church of the Saviour on the right are placed from memory, as are the façades and all colours.

The street and the railway run south-south-east towards the castle square, as ulica 3 Maja does above the tunnel. s counts metres
along that street, away from the viewer and from the tunnel mouth, t metres to its right. One metre is about 6 m in the
street and 4.5 m at the castle, which wears its look of 1864: a pale block, a crenellated tower, stairs to a central door.
"""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from random import Random

from hillside import TreeSpan, aim_camera, focus, foliage

pitch, cel = 11.4, 3.5
spad = radians(pitch)
aim_camera(xyz(0.,-focus*cos(spad),cel+focus*sin(spad)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,cel))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, lathe, polygon, rings, strollers, tricolour

los, lens, plots = Random(1864), bd.Lens(), Plots()
SZYBY = ('cool','cool','smoke','cool','curtain','smoke','cool','honey','cool','amber','cool','curtain')
WITRYNY = ('honey','amber','honey','smoke','cool','honey')

# --- Materials --------------------------------------------------------------------------------------------------------
for name,tone,shade in (
        ('Tynk biały','f7f2e7','ddd3c1'), ('Tynk kremowy','f5e6c6','dac297'), ('Tynk żółty','f1cf83','d3a557'), ('Tynk ochra','e0ab68','bd8647'),
        ('Tynk różowy','ebc0aa','d09b84'), ('Tynk łososiowy','e4a182','c47d5e'), ('Tynk zielony','bdcba4','98ac7f'), ('Tynk błękitny','b6cad5','8fa7b6'),
        ('Tynk szary','dbd8ce','bab5a9'), ('Tynk ceglasty','c47a5e','a05a43'), ('Tynk liliowy','cfbecb','ab98ab'), ('Tynk oliwkowy','cbc08a','a69b66'),
        ('Stiuk','fcf7eb','e4d9c3'), ('Mur zamku','f2e3c3','d9c298'), ('Mur katedry','efddb6','cfb685'), ('Beton','d2cfc7','b0aca3'), ('Beton jasny','eceae3','cfcbc1'),
        ('Trawnik','83a04e','5f7d38'), ('Trawnik jasny','96ab59','71893f'), ('Żwir','d5c5a5','b5a383'), ('Podwórze','b3a48f','948571'), ('Ziemia','87704f','62503a'),
        ('Asfalt','6b6c72','54555c'), ('Tłuczeń','9d9285','776d62'), ('Miedź','7db29c','5a8d79'), ('Miedź ciemna','5f9482','46705f')):
    surface(name,tone,.8,texture=(shade,(2.3,2.5,1.7),.013))
for name,tone,shade,course in (('Piaskowiec','dcc59d','b99d72',None), ('Kamień zamku','e9dab8','cbb68e',None), ('Mur oporowy','ab9b86','85765f',None), ('Kamień tunelu','c3ae8f','9a8465',None),
                               ('Bonia jasna','efe3cb','d3c3a4',.095), ('Bonia szara','cfc7b8','ada392',.095), ('Bonia ruda','d3a47c','b28260',.095)):
    city_bond(surface(name,tone,.8,texture=(shade,(2.6,2.8,3.1),.016)),True,course=course)
for name,tone,shade in (('Łupek','56627a','3d4859'), ('Łupek jasny','6d7a8c','505c6d'), ('Łupek ciemny','434d5e','323a48')):
    city_bond(surface(name,tone,.52,texture=(shade,(2.1,2.3,3.4),.012)),course=.075)
for name,tone,shade in (('Dachówka','b95d3e','863d2c'), ('Dachówka stara','a05440','703729'), ('Dachówka brązowa','865244','5c372c'), ('Dachówka jasna','c97450','964e33')):
    city_pantiles(name,tone,shade,rib=.115)
for name,tone,shade in (('Blacha','8b969d','6b767e'), ('Blacha brązowa','7b5a4c','5b4137'), ('Blacha zielona','6f9384','53756a')):
    surface(name,tone,.42,.35,texture=(shade,(2.,2.,3.),.004))
city_paving(surface('Bruk','cdbda4',.78,texture=('ab9a82',(1.7,1.9,1.),.01)),.42,.27,.22)
city_paving(surface('Chodnik','c3b7a3',.8,texture=('a1947f',(.9,1.1,1.),.01)),.4,.4,.22)
for name,tone in (('Żelazo','2b3034'), ('Stal','8b979f'), ('Szyna','a9a39c'), ('Słup','5d6a62')):
    surface(name,tone,.42,.35)
surface('Złoto','e2b045',.3,.8)
surface('Drewno','8d5e3d',.66,texture=('60402a',(4.,4.,.8),.012))
surface('Podkład','6d5d50',.85)
surface('Biel','f3f0e8',.7)
surface('Woda','8fb4c4',.12,.25,texture=('6490a6',(1.6,1.6,1.1),.001))
surface('Klosz','ffe2ad',.3,glow=5.2)
surface('Witraż','a5663a',.35,glow=1.2)
surface('Sala','ffce85',.3,glow=1.9)
surface('Mrok','14110f',.95)
surface('Światło czerwone','ff4a30',.4,glow=4.)
surface('Światło zielone','5fe08a',.4,glow=3.)
for name,tone in (('Stolarka','f6efe2'), ('Drzwi','6b4632'), ('Drzwi zielone','3f5a48'), ('Szyld zielony','345546'), ('Szyld bordo','7a2f2c'), ('Szyld granat','2f4560'), ('Szyld brąz','5d4030'),
                  ('Płótno','f5ebd4'), ('Czerwień','c0432f'), ('Zieleń','5b8a5c'), ('Żółcień','e7b548'), ('Błękit','4f7f9f'), ('Pociąg','c8342b'), ('Pociąg biały','f4f1ea'),
                  ('Pociąg szary','aeb4b8'), ('Autobus','e9b83c'), ('Guma','2a2c2f'), ('Zegar','fbf5e4')):
    surface(name,tone,.62)
TYNKI = ('Tynk kremowy','Tynk żółty','Tynk różowy','Tynk zielony','Tynk błękitny','Tynk biały','Tynk ochra','Tynk szary','Tynk łososiowy','Tynk liliowy','Tynk oliwkowy','Tynk ceglasty')
DACHY = ('Dachówka','Łupek','Dachówka brązowa','Łupek jasny','Dachówka stara','Blacha','Łupek ciemny','Dachówka jasna','Blacha brązowa')


# --- Geometry ---------------------------------------------------------------------------------------------------------
class Układ(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn
        self.c, self.s, self.k = cos(turn)*k, sin(turn)*k, k

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Układ) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def gładko(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def quad(f, u, y, z, w, h, m):
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def płyta(b, low, m, t=.05):
    """A sloping board over four corners: left and right of the near edge, then of the far edge."""
    b.add([*low,*((u,v,w+t) for u,v,w in low)],((0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)),m)


def widać(f, y=0., rand=-.07):
    """Can any tab see the wall in the plane v = y of this frame?"""
    a, b = f.point(0,y), f.point(0,y-1)
    n, v = (b[0]-a[0],b[1]-a[1]), (lens.x-a[0],lens.d-a[1])
    return n[0]*v[0]+n[1]*v[1] > rand*hypot(*n)*hypot(*v)


def boki(q, w, l, ukryte=()):
    """The walls of a block of w x l in sight: number, a frame that looks outwards, length and plane."""
    for k in range(4):
        f, half = Układ(q,0,0,0,k*pi/2), (w if k%2 else l)/2
        if k not in ukryte and widać(f,-half):
            yield k, f, (l if k%2 else w), -half


# The street: s metres beyond the tunnel mouth, t metres to the right of its middle.
OŚ = .22
co, so = cos(OŚ), sin(OŚ)
WLOT = .2, -35.


def ul(s, t):
    return WLOT[0]-s*so+t*co, WLOT[1]+s*co+t*so


def st(x, d):
    u, v = x-WLOT[0], d-WLOT[1]
    return v*co-u*so, u*co+v*so


def przy(p, s, t, z=0., a=0., k=1.):
    """A frame at a place of the street, facing the viewer along it."""
    return Układ(p,*ul(s,t),z,OŚ+a,k)


miasto = bd.City('Bielsko',1262,near=8.,far=102.,top=.441,level=0.,turn=.33,shrink=.4,cell=(8.8,7.4),storey=.54,pitch=.42,
                 street=.5,haze=(.02,.17),paint=46.,start=17.)
miasto.hill(13.5,14.,11.5,2.1,11.)           # the old town stands on a rise right of the castle
ZS, ZT, ZH = 34.1, 8.3, 2.3                  # the front door of the castle in the street's measures, and the height of its terrace


def teren(x, d):
    return miasto.ground(x,d)


# --- Streets and squares ----------------------------------------------------------------------------------------------
group('09  •  Ulice i place')
ASFALT, CHODNIK, BRUK, TRAWA, PODWÓRZE, ŻWIR, KAMIEŃ = range(7)
WYKOP = 1.4                                 # half the width of the railway cutting


def nawierzchnia(s, t):
    """What covers the ground at a place of the street grid."""
    if s < -.15:
        if 1.6 < t < 3.2 or (-16.1 < s < -14.6 and (t < -2.55 or t > 3.2)):
            return ASFALT
        if -2.4 < t < 3.8 or -16.7 < s < -14.:
            return CHODNIK
        if s < -16.7 or -3.5 < t < 0:
            return TRAWA
        if -4.8 < t < 0:
            return CHODNIK
        return TRAWA if (round(t/2.2)+round(s/3.3))%3 else PODWÓRZE
    if s < 2.6:
        return ASFALT if .45 < s < 2. else CHODNIK
    if s < 14.3:
        if -1.4 < t < 1.4:
            return ŻWIR if abs(t) < .28 or s > 13.7 else TRAWA
        if -2.8 < t < -1.5 or 1.5 < t < 3.2:
            return ASFALT
        if -3.3 < t < 3.8 or s > 13.7:
            return CHODNIK
        return TRAWA if (round(t/2.2)+round(s/3.3))%3 else PODWÓRZE
    if s < 16.4:
        return ASFALT if s < 15.8 else CHODNIK
    if -2.8 < t < -1.5:
        return ASFALT
    if -3.3 < t < -1.5:
        return CHODNIK
    if s < 25.4:
        if t > 15.5 or t < -13.5 or -8.5 < t < -3.3:
            return TRAWA
        return BRUK
    if s < 26.9 and t > -1.5:
        return ASFALT
    if t < -3.3:
        return BRUK if s < 31. else PODWÓRZE
    if s < 30. or t < 4.:
        return BRUK
    return PODWÓRZE


def podziałka(stałe, od, do, krok):
    """Grid lines at every fixed edge and at regular steps in between."""
    linie = sorted({v for v in stałe if od < v < do}|{od,do})
    out = []
    for a,b in zip(linie,linie[1:]):
        n = max(1,round((b-a)/krok))
        out.extend(a+(b-a)*i/n for i in range(n))
    return out+[linie[-1]]


SL = podziałka((-16.7,-16.1,-14.6,-14.,-.15,0.,.45,2.,2.6,13.7,14.3,15.8,16.4,25.4,26.9,30.,31.),-46.,62.,1.25)
TL = podziałka((-13.5,-8.5,-4.8,-3.5,-3.3,-2.8,-2.55,-2.4,-1.5,-WYKOP,-.28,.28,WYKOP,1.5,1.6,3.2,3.8,4.,15.5),-38.,46.,1.25)
vs, fs, ids = [], [], []
for s in SL:
    for t in TL:
        x, d = ul(s,t)
        vs.append(xyz(x,d,teren(x,d)-.03*gładko((d-13.)/2.)-.3*gładko((d-15.5)/3.)))
for i,(a,b) in enumerate(zip(SL,SL[1:])):
    for j,(e,f) in enumerate(zip(TL,TL[1:])):
        s, t = (a+b)/2, (e+f)/2
        x, d = ul(s,t)
        if (s < 0. and abs(t) < WYKOP) or d > 27. or abs(x) > lens.reach(d)+5.:
            continue
        k = i*len(TL)+j
        fs.append((k,k+1,k+len(TL)+1,k+len(TL)))
        ids.append(nawierzchnia(s,t))
mesh('Road bed',vs,fs,['Asfalt','Chodnik','Bruk','Trawnik','Podwórze','Żwir','Beton'],indices=ids)


def pas(p, s0, s1, t0, t1, m, z=.008):
    """A flat strip of paint on the street."""
    p.face([(*ul(s,t),teren(*ul(s,t))+z) for s,t in ((s0,t0),(s0,t1),(s1,t1),(s1,t0))],m)


p = city_parts()
for i in range(54):                         # broken middle lines
    s = -45.+1.1*i
    if not -17.4 < s < -13.6 and not -1.2 < s < 3. and s < 13.2:
        pas(p,s,s+.5,2.38,2.42,'Biel')
for i in range(40):
    s = 17.+1.1*i
    pas(p,s,s+.5,-2.17,-2.13,'Biel')
for i in range(56):
    t = -30.+1.1*i
    if not -3.4 < t < 3.9:
        pas(p,1.205,1.245,t,t+.5,'Biel')
        pas(p,-15.37,-15.33,t,t+.5,'Biel')
    if t > .5:
        pas(p,26.13,26.17,t,t+.5,'Biel')
for s0,t0,t1 in ((2.12,1.62,3.12),(2.12,-2.72,-1.58),(13.,1.62,3.12),(25.5,-2.72,-1.58),(-14.2,1.7,3.1)):    # zebra crossings
    for i in range(int((t1-t0)/.24)):
        pas(p,s0,s0+.5,t0+.24*i,t0+.24*i+.12,'Biel')
for t0 in (6.9,-6.,8.9):
    for i in range(6):
        s = (26.9 if t0 > 0 else 2.)-.24*i-.05
        pas(p,s-.12,s,t0,t0+.5,'Biel')
p.draw('Oznakowanie',0,0,0)


# --- The railway ------------------------------------------------------------------------------------------------------
group('10  •  Tunel kolejowy')
TOR = -1.55                                 # top of the ballast


def arkada(f, u0, u1, y, z0, z1, otwory, tył, m, wnętrze=None, n=10):
    """A wall with round-headed openings (middle, width, foot, spring line, rise) and their reveals."""
    at, x = [], u0
    for c,w,a,b,r in sorted(otwory):
        at.append((x,c-w/2))
        x = c+w/2
        łuk = [(c-w/2*cos(pi*i/n),b+r*sin(pi*i/n)) for i in range(n+1)]
        for (p,q),(e,g) in zip(łuk,łuk[1:]):
            f.face([(p,y,q),(e,y,g),(e,y,z1),(p,y,z1)],m)
        if a > z0+.001:
            f.face([(c-w/2,y,z0),(c+w/2,y,z0),(c+w/2,y,a),(c-w/2,y,a)],m)
        linia = [(c-w/2,a),*łuk,(c+w/2,a)]
        for (p,q),(e,g) in zip(linia,linia[1:]):
            f.face([(p,y,q),(p,y+tył,q),(e,y+tył,g),(e,y,g)],wnętrze or m)
    at.append((x,u1))
    for a,b in at:
        if b-a > .002:
            f.face([(a,y,z0),(b,y,z0),(b,y,z1),(a,y,z1)],m)


def wykop(i, j):
    s, t = -48.+.8*i, -WYKOP-.05+(2*WYKOP+.1)*j/8
    x, d = ul(s,t)
    rowek = .1*gładko((abs(t)-1.05)/.3)
    return xyz(x,d,TOR-rowek+.006*sin(7.1*s+3.*t))


grid_mesh('Gravel',68,8,wykop,'Tłuczeń')
p = city_parts()
for o in (-.55,.55):
    for i in range(150):
        s = -26.+.185*i
        x, d = ul(s,o)
        Układ(p,x,d,TOR,OŚ).block(0,0,.012,.42,.075,.05,'Podkład')
    for e in (-.122,.122):
        a, b = ul(-47.,o+e), ul(5.6,o+e)
        q = Układ(p,(a[0]+b[0])/2,(a[1]+b[1])/2,TOR,OŚ)
        q.block(0,0,.062,.024,52.6,.05,'Szyna')
p.draw('Torowisko',0,0,0)
p = city_parts()
q = przy(p,0.,0.)
for a in (-1,1):                            # the walls of the cutting, dressed stone below a coping
    f = Układ(q,a*(WYKOP+.12),-23.5,0.,0.)
    f.block(0,0,(TOR-.3)/2-.02,.24,47.,-TOR+.26,'Mur oporowy')
    f.block(0,0,.0,.34,47.,.07,'Piaskowiec')
    for i in range(15):
        f.block(-a*.13,22.-3.2*i,TOR/2-.12,.14,.3,-TOR-.2,'Piaskowiec')
f = Układ(q,0,0,0)
arkada(f,-2.3,2.3,-.02,TOR-.3,.34,[(0.,2.32,TOR-.3,TOR+.52,.86)],.5,'Kamień tunelu',n=18)
archivolt(f,0,-.1,TOR+.52,1.16,.86,.17,.1,'Piaskowiec',18)
f.block(0,-.08,TOR+.52+.86+.1,.24,.16,.34,'Piaskowiec')
for a in (-1,1):
    f.block(a*1.62,-.13,-.62,.34,.3,1.98,'Piaskowiec')
    f.block(a*1.62,-.13,.42,.44,.4,.1,'Stiuk')
    f.block(a*1.62,-.13,.51,.3,.28,.1,'Piaskowiec')
    f.block(a*1.24,-.05,TOR+.1,.17,.1,.84,'Piaskowiec')
f.block(0,.04,.17,2.96,.3,.09,'Piaskowiec')
f.block(0,.04,.37,2.94,.36,.07,'Stiuk')
łuk = [(-1.16,TOR-.3),*((-1.16*cos(pi*i/14),TOR+.52+.86*sin(pi*i/14)) for i in range(15)),(1.16,TOR-.3)]
for (a,b),(c,e) in zip(łuk,łuk[1:]):
    q.face([(a,.44,b),(a,6.,b),(c,6.,e),(c,.44,e)],'Mrok')
q.face([(a,5.9,b) for a,b in łuk],'Mrok')
q.block(0,.32,-.02,4.6,.44,.1,'Piaskowiec')
p.draw('Portal tunelu',0,0,0)


def płot(p, a, b, h=.34, m='Żelazo', krok=.16):
    """An iron railing between two places of the street."""
    (x,d), (e,f) = ul(*a), ul(*b)
    l = hypot(e-x,f-d)
    q = Układ(p,x,d,teren(x,d),atan2(f-d,e-x))
    n = max(2,round(l/krok))
    for i in range(n+1):
        if i%6 == 0:
            q.block(l*i/n,0,h/2+.02,.035,.035,h+.08,m)
        else:
            quad(q,l*i/n,-.004,.04,.014,h-.04,m)
    for z in (.07,h):
        q.block(l/2,0,z,l,.022,.022,m)


p = city_parts()
płot(p,(-30.,-WYKOP-.2),(-.3,-WYKOP-.2))
płot(p,(-30.,WYKOP+.13),(-.3,WYKOP+.13))
p.draw('Balustrada wykopu',0,0,0)
p = city_parts()
for i,s in enumerate((-2.6,-9.6,-16.6,-23.6,-30.6)):    # masts and contact wires
    q = przy(p,s,WYKOP-.18,TOR)
    for a in (-.045,.045):
        q.block(a,0,1.05,.026,.05,2.1,'Słup')
    for j in range(7):
        q.block(0,0,.2+.28*j,.1,.03,.02,'Słup')
    q.tube((0,0,1.92),(-.72,0,1.66),.013,'Stal',n=4)
    q.tube((0,0,1.5),(-.72,0,1.66),.013,'Stal',n=4)
    q = przy(p,s,-WYKOP+.18,TOR)
    for a in (-.045,.045):
        q.block(a,0,1.05,.026,.05,2.1,'Słup')
    q.tube((0,0,1.92),(.72,0,1.66),.013,'Stal',n=4)
    q.tube((0,0,1.5),(.72,0,1.66),.013,'Stal',n=4)
for o in (-.52,.52):
    p.tube((*ul(-46.,o),TOR+1.14),(*ul(5.,o),TOR+1.1),.006,'Żelazo',n=3)
q = przy(p,-1.1,1.18,TOR)                   # the signal before the tunnel
q.vertical(0,0,0,.92,.016,'Stal',n=5)
q.block(0,-.01,.86,.1,.06,.26,'Guma')
quad(q,0,-.044,.89,.045,.045,'Światło czerwone')
quad(q,0,-.044,.81,.045,.045,'Światło zielone')
p.draw('Sieć trakcyjna',0,0,0)


def wagon(q, v, l, czoło=0, pantograf=False):
    """One car of an electric unit along v, its middle at v. czoło 1 puts a cab at the far end, -1 at the near one."""
    f = Układ(q,0,v,.09)
    def obrys(b, z, cofa=0., róg=.05):
        a0, a1 = -l/2+(cofa if czoło < 0 else 0.), l/2-(cofa if czoło > 0 else 0.)
        return [(-b+róg,a0,z),(b-róg,a0,z),(b,a0+róg,z),(b,a1-róg,z),(b-róg,a1,z),(-b+róg,a1,z),(-b,a1-róg,z),(-b,a0+róg,z)]
    for e in (-.36,.36):
        for a in (-.08,.08):
            f.block(0,e*l+a,.0,.3,.09,.11,'Guma')
    rings(f,[obrys(.23,.05),obrys(.245,.1)],'Pociąg szary')
    rings(f,[obrys(.245,.1),obrys(.25,.16,.0),obrys(.25,.3,.01)],'Pociąg')
    rings(f,[obrys(.252,.3,.01),obrys(.252,.345,.03)],'Pociąg biały',False)
    rings(f,[obrys(.25,.345,.03),obrys(.243,.52,.11)],'Pociąg',False)
    rings(f,[obrys(.243,.52,.11),obrys(.236,.56,.13),obrys(.19,.61,.17)],'Pociąg szary')
    n = 9
    for a in (-1,1):
        g = Układ(f,0,0,0,a*pi/2)
        for i in range(n):
            c = ((i+.5)/n-.5)*(l-.36)
            if i in (2,6):                  # doors
                quad(g,c,-.256,.12,.2,.38,'Pociąg biały')
                for e in (-.045,.045):
                    quad(g,c+e,-.262,.3,.07,.16,'smoke')
            else:
                quad(g,c,-.254,.355,.26,.14,los.choice(('smoke','honey','cool','honey')))
    for e in (-.26,.05,.3):
        f.block(0,e*l,.63,.26,.42,.06,'Pociąg biały')
    if pantograf:
        f.block(0,-.12*l,.7,.3,.3,.025,'Żelazo')
        for a in (-.1,.1):
            f.tube((a,-.12*l+.12,.7),(a,-.12*l-.16,.86),.01,'Żelazo',n=4)
            f.tube((a,-.12*l-.16,.86),(a,-.12*l+.1,1.03),.01,'Żelazo',n=4)
        f.block(0,-.12*l+.1,1.035,.34,.03,.014,'Żelazo')
    if czoło:
        g = Układ(f,0,0,0,0. if czoło < 0 else pi)
        y = -l/2
        g.face([(-.19,y+.028,.35),(.19,y+.028,.35),(.17,y+.1,.505),(-.17,y+.1,.505)],'smoke')
        for a in (-1,1):
            quad(g,a*.17,y-.006,.2,.07,.045,'Światło czerwone' if czoło < 0 else 'Klosz')
        g.block(0,y-.02,.09,.1,.07,.05,'Guma')
    else:
        f.block(0,-l/2-.02,.3,.3,.1,.38,'Guma')


p = city_parts()
q = przy(p,0.,.55,TOR)
for i in range(4):
    wagon(q,-10.4+3.34*i,3.28,(-1,0,0,1)[i],i == 1)
p.draw('Pociąg',0,0,0)


# --- Houses of about 1900 -----------------------------------------------------------------------------------------------
group('11  •  Kamienice')
WYS = .67,.73,.63,.55,.5                    # storeys of a house in ulica 3 Maja, from the street up
OKNA = (.14,.34), (.17,.41), (.13,.37), (.11,.32), (.1,.3)    # sill above the floor and height of the opening
FORMY = {                                   # the right half of a gable, from the eaves to the crest
    'trójkąt': ((1.,0.),(1.,.1),(0.,1.)),
    'fala': ((1.,0.),(1.,.12),(.9,.22),(.74,.27),(.63,.38),(.58,.56),(.47,.7),(.32,.75),(.24,.86),(.14,.97),(0.,1.)),
    'dzwon': ((1.,0.),(.97,.1),(.84,.19),(.7,.36),(.6,.58),(.47,.8),(.27,.95),(0.,1.)),
    'łuk': ((1.,0.),(1.,.2),(.8,.22),(.77,.45),(.66,.68),(.48,.86),(.25,.97),(0.,1.)),
    'attyka': ((1.,0.),(1.,.34),(.62,.34),(.58,.44),(.5,.66),(.36,.86),(.18,.97),(0.,1.)),
}
HEŁMY = {                                   # height and radius of a cap in terms of the turret's radius
    'cebula': ((0.,1.16),(.12,1.13),(.36,.94),(.56,.7),(.72,.6),(.95,.74),(1.25,.84),(1.6,.72),(1.95,.43),(2.25,.2),(2.7,.08),(3.1,.02)),
    'dzwon': ((0.,1.16),(.1,1.16),(.3,1.02),(.7,.92),(1.1,.7),(1.45,.4),(1.75,.22),(2.3,.08),(2.7,.015)),
    'iglica': ((0.,1.16),(.14,1.06),(.42,.86),(3.7,.02)),
    'kopuła': ((0.,1.13),(.1,1.13),(.3,1.09),(.7,.96),(1.05,.7),(1.3,.38),(1.38,.25),(1.7,.23),(1.76,.3),(2.02,.1),(2.5,.015)),
    'hełm': ((0.,1.16),(.2,1.),(.9,.76),(1.08,.82),(1.2,.78),(1.9,.32),(2.1,.32),(2.2,.38),(3.1,.02)),
}


def wysokość(n, k=1.):
    return (sum(WYS[:n])+.13)*k


def zarys(forma, a, h):
    half = [(a*x,h*z) for x,z in FORMY[forma]]
    return half+[(-x,z) for x,z in half[-2::-1]]


def okno(f, u, y, z, w, h, rama='Stiuk', daszek=0, fin=2, szyba=None):
    """A casement in its stucco surround. daszek 1 is a straight hood, 2 a triangular and 3 a round pediment."""
    szyba = szyba or los.choice(SZYBY)
    if fin < 2:
        quad(f,u,y-.012,z-.035,w+.09,h+.075,rama)
        quad(f,u,y-.022,z,w,h,szyba)
        if daszek:
            f.block(u,y-.026,z+h+.06,w+.16,.07,.035,rama)
        return
    quad(f,u,y-.012,z-.04,w+.11,h+.09,rama)
    quad(f,u,y-.022,z,w,h,szyba)
    quad(f,u+.004,y-.03,z,.02,h,'Stolarka')
    quad(f,u,y-.03,z+.63*h,w,.018,'Stolarka')
    f.block(u,y-.03,z-.045,w+.16,.08,.03,rama)
    g = z+h+.055
    if daszek:
        f.block(u,y-.035,g+.012,w+.2,.09,.028,rama)
    if daszek == 2:
        polygon(f,[(u-.5*w-.1,g+.026),(u+.5*w+.1,g+.026),(u,g+.05+.32*w)],y-.075,.085,rama)
    elif daszek == 3:
        polygon(f,[(u-(.5*w+.1)*cos(pi*i/8),g+.026+.36*w*sin(pi*i/8)) for i in range(8,-1,-1)],y-.075,.085,rama)


def markiza(f, u, y, z, w, m, spad=.16, wysięg=.36):
    """A striped awning."""
    n = max(3,2*round(w/.22)+1)
    for i in range(n):
        a, b = u-w/2+w*i/n, u-w/2+w*(i+1)/n
        t = m if i%2 == 0 else 'Płótno'
        f.face([(a,y-wysięg,z-spad),(b,y-wysięg,z-spad),(b,y-.02,z),(a,y-.02,z)],t)
        f.face([(a,y-wysięg,z-spad-.07),(b,y-wysięg,z-spad-.07),(b,y-wysięg,z-spad),(a,y-wysięg,z-spad)],t)


def balkon(f, u, y, z, w, wysięg=.26):
    """A balcony on two consoles behind iron railings, with flowers."""
    f.block(u,y-wysięg/2,z,w,wysięg,.05,'Stiuk')
    for a in (-.32,.32):
        f.block(u+a*w,y-.07,z-.075,.06,.16,.11,'Stiuk')
    n = max(4,round(w/.075))
    for i in range(n+1):
        quad(f,u-w/2+.012+(w-.024)*i/n,y-wysięg+.01,z+.02,.014,.24,'Żelazo')
    for a in (.05,.26):
        f.block(u,y-wysięg+.015,z+a,w,.022,.02,'Żelazo')
        for e in (-1,1):
            f.block(u+e*(w/2-.011),y-wysięg/2,z+a,.022,wysięg-.03,.02,'Żelazo')
    skrzynki.append((f.point(u,y-wysięg-.02,z+.27),f,w))


skrzynki = []                               # flower boxes, planted at the end


def fasada(f, span, y, n, k, *, styl=0, rama='Stiuk', bonia='Bonia jasna', sklep=None, fin=2, pomiń=(), brama=None, tło=None, tent=None, m=None):
    """The front of a tenement: rusticated ground floor, rows of windows by storey, string courses and a cornice."""
    m = m or max(1,round(span/(.68*k)))
    t, h, z1 = span*.965/m, wysokość(n,k), WYS[0]*k
    quad(f,0,y-.006,0.,span-.012,z1,bonia)
    for i in range(m):
        u = (i+.5-m/2)*t
        if brama == i:
            arch(f,u,y-.014,0.,.44*k,.6*k,.2*k,rama,8)
            arch(f,u,y-.024,0.,.34*k,.54*k,.16*k,'Drzwi' if styl%2 else 'Drzwi zielone',8)
            quad(f,u,y-.032,.36*k,.26*k,.07*k,'honey')
        elif sklep:
            quad(f,u,y-.014,.0,.9*t,.5*k,sklep)
            quad(f,u-.12*t,y-.024,.08*k,.58*t,.36*k,los.choice(WITRYNY))
            quad(f,u+.31*t,y-.024,.03*k,.18*t,.41*k,los.choice(('amber','smoke','honey')))
            f.block(u,y-.03,.535*k,.94*t,.08,.075*k,sklep)
            if tent and fin > 1 and (i*5+m)%3:
                markiza(f,u,y-.05,.5*k,.92*t,tent)
        else:
            arch(f,u,y-.014,OKNA[0][0]*k-.04,.31*k,.44*k,.13*k,rama,8 if fin > 1 else 5)
            arch(f,u,y-.024,OKNA[0][0]*k,.24*k,.37*k,.1*k,los.choice(SZYBY),8 if fin > 1 else 5)
    z = z1
    for j in range(1,n):
        low, tall = OKNA[j][0]*k, OKNA[j][1]*k
        for i in range(m):
            if i in pomiń and j < max(3,n-(n > 3)):
                continue
            u = (i+.5-m/2)*t
            daszek = ((2,1,0,0),(2+(i+j)%2,1,0,0),(3,1,1,0),(0,0,0,0))[styl][j-1]
            okno(f,u,y,z+low,(.27-.012*j)*k,tall,rama,daszek,fin)
            if fin > 1 and styl == 3 and j < n-1:          # painted panels join the windows of a Secession front
                quad(f,u,y-.01,z+low+tall+.05*k,.2*k,WYS[j]*k-tall-.02*k,tło or 'Złoto')
            if fin > 1 and styl == 2 and j == 2:
                quad(f,u,y-.01,z+.02*k,.24*k,.07*k,rama)
        z += WYS[j]*k
    if fin > 1:
        if styl in (1,3):                   # giant pilasters or strips between the windows
            top = h-.2*k
            for i in range(m+1):
                u = (i-m/2)*t
                f.block(u,y-.014,(z1+top)/2,.075*k,.05,top-z1,rama)
                f.block(u,y-.03,top,.12*k,.08,.05*k,rama)
        else:
            for e in (-1,1):
                f.block(e*(span/2-.055*k),y-.012,(z1+h)/2,.1*k,.045,h-z1-.1*k,rama)
        if styl in (0,2) and n > 2:
            f.block(0,y-.018,z1+WYS[1]*k-.005,span-.004,.06,.035*k,rama)
        r = max(4,round(span/(.17*k)))
        for i in range(r):
            f.block((i+.5-r/2)*span*.98/r,y-.045,h-.115*k,.055*k,.09,.05*k,rama)
        f.block(0,y-.024,h-.165*k,span-.004,.07,.03*k,rama)
    f.block(0,y-.03,z1+.005,span+.0,.09,.06*k,rama)
    f.block(0,y-.06,h-.055*k,span+.01,.16,.06*k,rama)
    f.block(0,y-.09,h+.0,span+.02,.22,.05*k,rama)


def wykusz(f, u, y, k, n, tynk, rama, *, w=.74, wysięg=.27, dach='Miedź', od=1, fin=2):
    """An oriel over the upper storeys, on a console and below a copper cap."""
    z0, z1 = sum(WYS[:od])*k+.05*k, sum(WYS[:max(od+2,n-(n > 3))])*k-.03*k
    w, wysięg = w*k, wysięg*k
    def obrys(o, z, q=1.):
        return [(u-(w/2+.02)*q-o,y+.02,z),(u-(w/2-.14*k)*q-o,y-wysięg*q-o,z),(u+(w/2-.14*k)*q+o,y-wysięg*q-o,z),(u+(w/2+.02)*q+o,y+.02,z)]
    rings(f,[obrys(0.,z0-.26*k,.25),obrys(0.,z0-.1*k,.72),obrys(0.,z0)],rama)
    rings(f,[obrys(0.,z0),obrys(0.,z1)],tynk)
    rings(f,[obrys(.03,z0-.02),obrys(.03,z0+.03)],rama)
    rings(f,[obrys(.04,z1-.05*k),obrys(.06,z1+.02)],rama)
    rings(f,[obrys(.05,z1+.02),obrys(-.02,z1+.12*k,.86),obrys(-.02,z1+.24*k,.4),obrys(0.,z1+.3*k,.08)],dach)
    boczne = hypot(.16*k,wysięg), atan2(wysięg,.16*k)
    z = z0-.05*k
    for j in range(od,max(od+2,n-(n > 3))):
        low, tall = OKNA[j][0]*k, OKNA[j][1]*k
        okno(f,u,y-wysięg,z+low,.27*k,tall,rama,0,fin,('honey','cool','curtain','amber')[(j+round(9*u))%4])
        for a in (-1,1) if fin > 1 else ():
            g = Układ(f,u+a*(w/2-.06*k),y-wysięg/2,0.,a*boczne[1])
            quad(g,0,-.012,z+low-.02,.17*k,tall+.04,rama)
            quad(g,0,-.02,z+low,.11*k,tall,los.choice(SZYBY))
        z += WYS[j]*k


def szczycik(q, u, y, z, a, h, forma, tynk, rama, dach, tył, fin=2):
    """A gable on the front: white coping, a window, urns on its shoulders and a small roof behind."""
    zar = zarys(forma,a,h)
    polygon(q,[(u+x,z+b) for x,b in zar],y-.04,.16,rama)
    polygon(q,[(u+x*(1-.055/a),z+b*(1-.06/h)) for x,b in zar],y-.065,.05,tynk)
    e = .2*min(1.,h)
    arch(q,u,y-.078,z+.14*h,1.5*e,.52*h,.7*e,rama,8)
    arch(q,u,y-.088,z+.17*h,1.1*e,.45*h,.55*e,los.choice(('honey','cool','curtain')),8)
    if fin > 1:
        for s in (-1,1):
            lathe(q,u+s*(a-.06),y+.02,[(z+.1*h,.05),(z+.1*h+.07,.04),(z+.1*h+.13,.075),(z+.1*h+.2,.06),(z+.1*h+.26,.015)],rama,6)
        lathe(q,u,y+.03,[(z+h-.02,.045),(z+h+.05,.035),(z+h+.1,.065),(z+h+.18,.012)],rama,6)
    for s in (-1,1):
        q.face([(u+s*.82*a,y+.1,z+.02),(u+s*.82*a,y+tył,z+.02),(u,y+tył,z+.84*h),(u,y+.1,z+.84*h)][::s],dach)


def połacie(q, w, l, rzędy, m, ściana, wolne=(True,True), grzbiet='Łupek ciemny', środek=0.):
    """A roof from (height, inset) courses. A free end is hipped, the other keeps an upright party wall."""
    R = []
    for z,i in rzędy:
        b = max(.015,l/2-i)
        x0 = min(-.03,-w/2+(.85*i if i > 0 else i)*wolne[0])
        x1 = max(.03,w/2-(.85*i if i > 0 else i)*wolne[1])
        R.append([(x0,-b,z),(x1,-b,z),(x1,b,z),(x0,b,z)])
    for a,b in zip(R,R[1:]):
        for i in range(4):
            j = (i+1)%4
            boczna = i in (1,3) and not wolne[1 if i == 1 else 0]
            q.face([a[i],a[j],b[j],b[i]],ściana if boczna else m)
    q.face(R[-1],grzbiet)
    for a,b in zip(R[1:],R[2:]):            # hips and the edge of a mansard
        for i in range(4):
            if wolne[1 if i in (1,2) else 0]:
                q.tube(a[i],b[i],.024,grzbiet,n=4)
    for a in R[2:-1]:
        q.tube(a[0],a[1],.026,grzbiet,n=4)
    a = R[-1]
    q.tube((a[0][0],0.,a[0][2]+.01),(a[1][0],0.,a[1][2]+.01),.034,grzbiet,n=5)
    return R


def lukarna(q, u, y, z, w, h, dach, rama='Stiuk', tył=.5, fin=2, okrągła=False):
    """A dormer of stucco. Its window stands in the plane v = y."""
    q.block(u,y+tył/2,z+h/2,w,tył,h,rama)
    quad(q,u,y-.012,z+.05,.62*w,h-.1,los.choice(SZYBY))
    if fin > 1:
        quad(q,u+.004,y-.02,z+.05,.016,h-.1,'Stolarka')
    if okrągła:
        zar = [(u-.62*w*cos(pi*i/8),z+h+.42*w*sin(pi*i/8)) for i in range(8,-1,-1)]
    else:
        zar = [(u-.64*w,z+h),(u+.64*w,z+h),(u,z+h+.4*w)]
    polygon(q,zar,y-.05,.05,rama)
    top = zar[1:] if okrągła else [zar[1],zar[2],zar[0]]
    top = [(u+.62*w,z+h),*top] if okrągła else top
    for (a,b),(c,e) in zip(top,top[1:]):
        q.face([(a,y-.004,b+.012),(a,y+tył,b+.012),(c,y+tył,e+.012),(c,y-.004,e+.012)],dach)


def komin(q, u, v, z0, z1, w=.2, m=None):
    q.block(u,v,(z0+z1)/2,w,1.5*w,z1-z0,m or los.choice(('Tynk biały','brick','brick','Tynk szary','Tynk kremowy')))
    q.block(u,v,z1+.02,1.28*w,1.75*w,.045,'Piaskowiec')
    for o in (-1,1):
        q.vertical(u,v+o*.36*w,z1+.04,z1+.15,.28*w,'Dachówka brązowa',n=6)


def wieżyczka(q, u, v, r, z0, z1, k, tynk, rama, hełm='cebula', czapka='Miedź', fin=2, n=8, piętra=()):
    """A corner turret that grows out of the wall and ends in a copper cap."""
    if z0 > .3:
        lathe(q,u,v,[(z0-.62*r,.3*r),(z0-.36*r,.6*r),(z0-.1*r,.98*r),(z0,1.02*r)],rama,n,pi/n)
    lathe(q,u,v,[(z0,r),(z1,r)],tynk,n,pi/n)
    lathe(q,u,v,[(z0-.01,1.08*r),(z0+.05*k,1.08*r)],rama,n,pi/n)
    lathe(q,u,v,[(z1-.05*k,1.06*r),(z1+.02*k,1.2*r),(z1+.09*k,1.2*r)],rama,n,pi/n)
    ap = r*cos(pi/n)
    for i in range(n):
        f = Układ(q,u,v,0.,2*pi*i/n)
        if widać(f,-ap):
            for z,h in piętra:
                okno(f,0.,-ap,z,min(.24*k,1.05*ap),h,rama,0,fin)
    lathe(q,u,v,[(z1+.085*k+a*r,b*r) for a,b in HEŁMY[hełm]],czapka,n if n > 8 else 8,pi/8)
    top = z1+.085*k+HEŁMY[hełm][-1][0]*r
    lathe(q,u,v,[(top-.06,.02),(top-.01,.05),(top+.05,.05),(top+.1,.012),(top+.3,.006)],'Złoto',6)


def dom(p, x, d, z, w, l, n, turn=0., *, k=1., tynk='Tynk kremowy', dach='Łupek', rama='Stiuk', bonia='Bonia jasna', styl=0, sklep=None, kształt='mansarda', szczyt=None,
        wykusze=(), wieża=0, hełm='cebula', czapka='Miedź', balkony=(), wolne=(False,False), fin=2, lukarny=2, kominy=2, tent=None, brama=None, tło=None):
    """A town house of w x l with n storeys, centred on (x, d). Its front looks towards -v. wolne says which ends stand free."""
    q = Układ(p,x,d,z,turn)
    h, y, m = wysokość(n,k), -l/2, max(1,round(w/(.68*k)))
    q.block(0,0,(h-1.035)/2,w,l,h+.965,tynk)
    ukryte = tuple(side for side,wolny in ((3,wolne[0]),(1,wolne[1])) if not wolny)
    for side,f,span,yy in boki(q,w,l,ukryte):
        fasada(f,span,yy,n,k,styl=styl,rama=rama,bonia=bonia,sklep=sklep if side == 0 or styl != 2 else None,fin=fin if side != 2 else 1,
               pomiń=wykusze if side == 0 else (),brama=brama if side == 0 else None,tło=tło,tent=tent if side == 0 else None)
    t = w*.965/m
    for i in wykusze:
        wykusz(q,(i+.5-m/2)*t,y,k,n,tynk,rama,fin=fin,dach=czapka if dach.startswith('Dach') else dach)
    for i,j in balkony:
        balkon(q,(i+.5-m/2)*t,y,sum(WYS[:j])*k+.05*k,.6*k)
    grzbiet = 'Dachówka brązowa' if dach.startswith('Dach') else 'Łupek ciemny' if dach.startswith('Łupek') else dach
    if kształt == 'mansarda':
        low, high = .6*k, .15*l
        połacie(q,w,l,[(h-.03,-.06),(h+.03,-.06),(h+low,.2*k),(h+low+high,l/2-.02)],dach,tynk,wolne,grzbiet)
        oben, stok = h+low+high, (h+.07*k,.36*k,.02)
    else:
        rise = {'czterospad':.36,'stromy':.5,'dwuspad':.4,'płaski':.12}[kształt]*l
        połacie(q,w,l,[(h-.03,-.08),(h+.03,-.08),(h+rise,l/2-.02)],dach,tynk,wolne,grzbiet)
        oben, stok = h+rise, (h+.29*rise,.3*k,.15*l)
    if szczyt:
        forma, a, gh = szczyt
        szczycik(q,0.,y-.02,h+.02,a*w/2,gh*k,forma,tynk,rama,dach,.5*l,fin)
    for i in range(lukarny if kształt != 'płaski' else 0):
        u = ((i+.5)/lukarny-.5)*w*.9
        if (szczyt and abs(u) < szczyt[1]*w/2+.14) or (wieża and abs(u-wieża*w/2) < .6*k):
            continue
        lukarna(q,u,y+stok[2],stok[0],.3*k,stok[1],dach,rama,.5*k if kształt == 'mansarda' else .7*k,fin,(i+n)%2 == 0 and styl != 0)
    if wieża:
        r = .46*k
        od = WYS[0]*k+.08
        piętra = [(sum(WYS[:j])*k+OKNA[j][0]*k,OKNA[j][1]*k) for j in range(1,n)]+[(h+.16*k,.3*k)]
        wieżyczka(q,wieża*(w/2-.16*k),y+.16*k,r,od,h+.56*k,k,tynk,rama,hełm,czapka,fin,piętra=piętra)
    for i in range(kominy):
        u = (-.41,.41,.06)[i]*w*los.uniform(.85,1.)
        komin(q,u,(.12+.1*(i%2))*l,h+.1,oben+los.uniform(.12,.26)*k,.19*k)
    return q


def rząd(p, s, t, kierunek, domy, *, a=0., koniec=(True,True), z=None):
    """Houses side by side whose fronts stand at s. They run from t to the right (1) or to the left (-1)."""
    for i,dane in enumerate(domy):
        dane = dict(dane)
        w, l, n = dane.pop('w'), dane.pop('l',2.9), dane.pop('n',4)
        cofa = dane.pop('cofa',.0)
        c = t+kierunek*w/2
        x, d = ul(s+cofa+l/2,c)
        t += kierunek*(w+dane.pop('luka',.0))
        if abs(x) > lens.reach(d)+2.2:
            continue
        wolne = [i == 0 and koniec[0], i == len(domy)-1 and koniec[1]]
        wolne = dane.pop('wolne',tuple(wolne if kierunek > 0 else wolne[::-1]))
        dom(p,x,d,teren(x,d) if z is None else z,w-.004,l,n,OŚ+a,wolne=wolne,**dane)
        plots.reserve(x,d,w,l,OŚ+a,fixed=True)
    return t


def losowy(r, *, n=(3,4,4), w=(2.8,3.5), k=1., fin=2, tynki=TYNKI, dachy=DACHY, sklepy=.5, bez=()):
    """A house drawn by lot. bez lists stuccos that its neighbour has."""
    wide = r.uniform(*w)*k
    m = max(1,round(wide/(.68*k)))
    styl = r.choice((0,1,2,3,1,0))
    return dict(w=wide,l=r.uniform(2.7,3.)*k,n=r.choice(n),k=k*r.uniform(.96,1.03),tynk=r.choice([t for t in tynki if t not in bez]),dach=r.choice(dachy),styl=styl,
                rama=r.choice(('Stiuk','Stiuk','Stiuk','Piaskowiec')),bonia=r.choice(('Bonia jasna','Bonia szara','Bonia jasna','Bonia ruda')),
                sklep=r.choice(('Szyld zielony','Szyld bordo','Szyld granat','Szyld brąz')) if r.random() < sklepy else None,tent=r.choice(('Czerwień','Zieleń','Żółcień','Błękit',None)),
                kształt=r.choice(('mansarda','mansarda','czterospad','dwuspad')),szczyt=(r.choice(tuple(FORMY)),r.uniform(.34,.5),r.uniform(.75,1.05)) if r.random() < .45 else None,
                wykusze=((m//2,) if m%2 else (0,m-1)) if r.random() < .5 else (),balkony=tuple((i,j) for j in (1,2) for i in range(m) if (i+j)%2 == 0 and r.random() < .4) if fin > 1 else (),
                brama=r.randrange(m),fin=fin,lukarny=r.choice((2,3,3)),kominy=r.choice((1,2,2)),tło=r.choice(('Tynk ceglasty','Tynk zielony','Tynk ochra','Tynk błękitny')))


def reszta(r, ile, poprzedni=None, **jak):
    out, last = [], poprzedni
    for _ in range(ile):
        out.append(losowy(r,bez=(last,),**jak))
        last = out[-1]['tynk']
    return out


r = Random(1900)
p = city_parts()
# In front, between the park and the cutting.
rząd(p,-14.,-4.75,-1,[
    dict(w=3.6,l=3.1,n=4,tynk='Tynk żółty',dach='Łupek',styl=1,bonia='Bonia jasna',sklep='Szyld zielony',tent='Zieleń',wieża=1,hełm='cebula',wykusze=(2,),balkony=((0,1),(4,1),(4,2)),lukarny=3),
    dict(w=3.1,l=2.9,n=4,k=.97,tynk='Tynk różowy',dach='Dachówka',styl=0,bonia='Bonia szara',szczyt=('fala',.62,1.1),balkony=((2,1),(2,2),(0,2)),brama=2,lukarny=4,kształt='mansarda'),
    dict(w=3.5,l=3.,n=3,k=1.06,tynk='Tynk zielony',dach='Dachówka brązowa',styl=3,bonia='Bonia jasna',szczyt=('łuk',.4,.95),wykusze=(0,4),balkony=((2,1),),brama=2,tło='Tynk ochra',lukarny=4),
    *reszta(r,4,'Tynk zielony')])
p.draw('Kamienice nad parkiem',0,0,0)
p = city_parts()
rząd(p,-14.,3.8,1,[
    dict(w=3.5,l=3.1,n=4,tynk='Tynk łososiowy',dach='Dachówka',styl=2,bonia='Bonia jasna',wieża=-1,hełm='dzwon',sklep='Szyld granat',tent='Błękit',wykusze=(3,),balkony=((1,1),(1,2))),
    dict(w=3.2,l=2.9,n=4,k=1.02,tynk='Tynk biały',dach='Łupek jasny',styl=0,szczyt=('trójkąt',.5,.8),balkony=((2,1),(2,2)),brama=2,lukarny=4),
    *reszta(r,4,'Tynk biały')])
p.draw('Kamienice przy ulicy 3 Maja',0,0,0)
p = city_parts()
# Behind the tunnel mouth: the grand hotel on the left, a corner house with a tall helm on the right.
rząd(p,2.6,-3.3,-1,[
    dict(w=4.4,l=3.3,n=4,k=1.05,tynk='Tynk kremowy',dach='Łupek ciemny',styl=1,bonia='Bonia ruda',wieża=1,hełm='kopuła',szczyt=('attyka',.36,1.15),wykusze=(1,4),balkony=((2,1),(3,1),(2,2),(3,2)),brama=3,lukarny=6),
    dict(w=3.3,l=2.9,n=4,k=.97,tynk='Tynk ceglasty',dach='Blacha',styl=2,wykusze=(2,),szczyt=('dzwon',.5,1.),lukarny=4),
    dict(w=3.1,l=2.9,n=3,k=1.05,tynk='Tynk błękitny',dach='Dachówka',styl=0,kształt='czterospad',balkony=((1,1),(3,1)),lukarny=3),
    *reszta(r,3,'Tynk błękitny')])
rząd(p,2.6,3.8,1,[
    dict(w=3.9,l=3.3,n=4,k=1.04,tynk='Tynk ochra',dach='Dachówka stara',styl=2,bonia='Bonia jasna',wieża=-1,hełm='iglica',sklep='Szyld bordo',tent='Czerwień',wykusze=(3,),szczyt=('fala',.3,1.),balkony=((2,1),(5,1),(5,2)),lukarny=5),
    dict(w=3.2,l=2.9,n=4,k=.98,tynk='Tynk szary',dach='Łupek',styl=1,wykusze=(1,),balkony=((3,1),(3,2)),lukarny=3),
    dict(w=3.4,l=2.9,n=3,k=1.04,tynk='Tynk żółty',dach='Blacha brązowa',styl=3,szczyt=('łuk',.44,1.),tło='Tynk zielony',lukarny=4),
    *reszta(r,3,'Tynk żółty')])
p.draw('Kamienice nad tunelem',0,0,0)


# --- The castle ---------------------------------------------------------------------------------------------------------
group('12  •  Wzgórze zamkowe')
TARAS = 1.28                                # the terrace over the bazaars at the foot of the hill
LEWY, PRAWY, TYŁ = -5.5, 6.4, 7.


def zbocze(u, v):
    """Height of the castle hill in the castle's own axes, above the street."""
    z = TARAS+(ZH-TARAS)*gładko(min((u-LEWY-.1)/.6,(v+3.25)/2.1))
    return z-(.16 if abs(u) < 1.2 and -3.3 < v < -1.1 else 0.)


def wzgórze(i, j):
    u, v = LEWY+(PRAWY-LEWY)*i/62, -4.2+(TYŁ+4.2)*j/52
    x, d = ul(ZS+v,ZT+u)
    return xyz(x,d,zbocze(u,v))


ob = grid_mesh('Castle hill',62,52,wzgórze,'Trawnik')
ob.data.materials.append(material('Żwir'))
for face in ob.data.polygons:
    i, j = divmod(face.index,52)
    u, v = LEWY+(PRAWY-LEWY)*(i+.5)/62, -4.2+(TYŁ+4.2)*(j+.5)/52
    if v < -3.35 or u < LEWY+.2 or -1.1 < v < .2:
        face.material_index = 1


def tralki(f, u0, u1, y, z, h=.26, m='Stiuk', krok=.13, słupki=1.6):
    """A balustrade of stone along the wall."""
    l = u1-u0
    f.block((u0+u1)/2,y,z+.02,l,.14,.05,m)
    f.block((u0+u1)/2,y,z+h,l,.15,.045,m)
    n = max(2,round(l/krok))
    for i in range(n):
        f.block(u0+l*(i+.5)/n,y,z+.02+h/2,.055,.055,h-.05,m)
    n = max(1,round(l/słupki))
    for i in range(n+1):
        f.block(u0+l*i/n,y,z+h/2+.02,.15,.17,h+.09,m)
        lathe(f,u0+l*i/n,y,[(z+h+.06,.04),(z+h+.1,.03),(z+h+.16,.075),(z+h+.22,.06),(z+h+.25,.015)],m,6)


p = city_parts()
zamek = przy(p,ZS,ZT,ZH)
f = przy(p,ZS-4.2,ZT)                       # the bazaars: shops under round arches in the retaining wall
łuki = [(-5.02+.86*i,.58) for i in range(5)]+[(1.78+.86*i,.58) for i in range(5)]
arkada(f,LEWY,PRAWY,0.,-.15,TARAS+.02,[(c,w,.0,.55,.29) for c,w in łuki],.2,'Kamień zamku','Piaskowiec',8)
for i,(c,w) in enumerate(łuki):
    quad(f,c,.17,0.,w+.02,.88,'Szyld brąz')
    quad(f,c-.08,.16,.06,.34,.5,('honey','amber','honey')[i%3])
    quad(f,c+.18,.16,.02,.14,.54,'honey')
    archivolt(f,c,-.03,.55,w/2,.29,.07,.05,'Stiuk',8)
    f.block(c,-.04,.89,.08,.08,.13,'Stiuk')
for c in (LEWY+.07,-1.13,1.33,PRAWY-.07,*((łuki[i][0]+łuki[i+1][0])/2 for i in range(9) if i != 4)):
    f.block(c,-.03,.5,.13,.08,1.05,'Piaskowiec')
f.block((LEWY+PRAWY)/2,-.04,1.06,PRAWY-LEWY+.08,.12,.06,'Stiuk')
f.block((LEWY+PRAWY)/2,-.03,TARAS+.02,PRAWY-LEWY+.1,.2,.07,'Stiuk')
f.block((LEWY+PRAWY)/2,-.02,.05,PRAWY-LEWY+.04,.08,.12,'Piaskowiec')
for a,b in ((LEWY,-1.25),(1.25,PRAWY)):
    tralki(f,a,b,.05,TARAS+.05)
f = Układ(p,*ul(ZS-4.2,ZT+LEWY),0.,OŚ-pi/2)    # the side of the terrace towards the theatre; -u runs away from the viewer
f.block(-5.61,.1,.56,11.18,.2,1.44,'Kamień zamku')
f.block(-5.6,.06,TARAS+.02,11.2,.2,.07,'Stiuk')
for i in range(9):
    arch(f,-.8-1.2*i,-.012,.0,.76,.95,.38,'Piaskowiec',8)
    arch(f,-.8-1.2*i,-.022,.0,.6,.84,.3,'Mur oporowy',8)
    f.block(-.2-1.2*i,-.02,.55,.14,.1,1.2,'Piaskowiec')
tralki(f,-11.2,-.15,.12,TARAS+.05)
p.draw('Bazary zamkowe',0,0,0)


def schody(p):
    """Two flights of steps from the square to the forecourt, between balustrades with lamps."""
    f = przy(p,ZS,ZT)
    for v0,v1,z0,z1,n,b in ((-6.4,-4.2,0.,TARAS,10,1.06),(-3.3,-1.15,TARAS,ZH,8,.96)):
        for i in range(n):
            a, z = v0+(v1-v0)*i/n, z0+(z1-z0)*(i+1)/n
            f.block(0,(a+v1)/2,(z+z0-.2)/2,2*b,v1-a,z-z0+.2,'Piaskowiec')
            f.block(0,a+.02,z-.012,2*b+.004,.09,.03,'Stiuk')
        for s in (-1,1):
            u = s*(b+.09)
            f.add([(u+x,v,z) for v,z in ((v0-.14,z0-.1),(v1,z0-.1),(v1,z1+.12),(v0-.14,z0+.18)) for x in (-.08,.08)],
                  ((0,1,3,2),(2,3,5,4),(4,5,7,6),(6,7,1,0),(0,2,4,6),(7,5,3,1)),'Kamień zamku')
            płyta(f,[(u-.1,v0-.17,z0+.44),(u+.1,v0-.17,z0+.44),(u-.1,v1+.02,z1+.38),(u+.1,v1+.02,z1+.38)],'Stiuk',.05)
            for i in range(9):
                a = (i+.5)/9
                f.block(u,v0-.14+(v1-v0+.14)*a,z0+.3+(z1-z0-.06)*a,.055,.06,.28,'Stiuk')
            for v,z in ((v0-.2,z0),(v1+.04,z1)):
                f.block(u,v,z+.25,.24,.24,.62,'Piaskowiec')
                f.block(u,v,z+.58,.3,.3,.06,'Stiuk')
                f.vertical(u,v,z+.6,z+.86,.018,'Żelazo',n=5)
                lathe(f,u,v,[(z+.86,.035),(z+.98,.06),(z+1.02,.03)],'Klosz',6)
                lathe(f,u,v,[(z+1.02,.07),(z+1.07,.02),(z+1.12,.006)],'Żelazo',6)
    f.block(0,-3.75,TARAS+.02,2.3,.98,.05,'Piaskowiec')
    f.block(0,-.62,ZH+.012,3.4,1.1,.05,'Piaskowiec')


p = city_parts()
schody(p)
p.draw('Schody zamkowe',0,0,0)


group('13  •  Zamek Sułkowskich')
KONDYGNACJE = (.5,1.12,1.24,.94)            # plinth, ground floor, state rooms, top floor
OKAP = sum(KONDYGNACJE)+.2
MZ, KZ = 'Mur zamku', 'Kamień zamku'


def okno_zamku(f, u, y, z, w, h, łuk=.5, nadokiennik=0, fin=2, szyba=None, parapet=True):
    """A tall window, round-headed or square, in a moulded surround of pale stone."""
    szyba = szyba or los.choice(('cool','smoke','cool','smoke','cool','honey','smoke'))
    r = łuk*w
    if łuk:
        arch(f,u,y-.012,z-.05,w+.15,h+.125,r+.07,'Stiuk',10)
        arch(f,u,y-.024,z,w,h,r,szyba,10)
    else:
        quad(f,u,y-.012,z-.05,w+.15,h+.12,'Stiuk')
        quad(f,u,y-.024,z,w,h,szyba)
    quad(f,u+.004,y-.033,z,.024,h-.01,'Stolarka')
    for k in (.33,.62):
        quad(f,u,y-.033,z+k*(h-.4*r)+.01,w,.02,'Stolarka')
    if parapet:
        f.block(u,y-.035,z-.06,w+.22,.1,.045,'Stiuk')
    if nadokiennik == 1:
        f.block(u,y-.045,z+h+.12,w+.28,.11,.045,'Stiuk')
    elif nadokiennik == 2:
        f.block(u,y-.045,z+h+.1,w+.28,.11,.04,'Stiuk')
        polygon(f,[(u-.5*w-.14,z+h+.12),(u+.5*w+.14,z+h+.12),(u,z+h+.2+.24*w)],y-.09,.1,'Stiuk')


def skrzydło(f, u0, u1, y, osie, fin=2, cokół=True):
    """Three storeys of windows over a plinth of dressed stone, with string courses and an arcaded frieze below the cornice."""
    c, l = (u0+u1)/2, u1-u0
    a, b, e, g = KONDYGNACJE
    if cokół:
        f.block(c,y-.05,a/2-.4,l+.02,.12,a+.8,KZ)
        f.block(c,y-.07,a+.01,l+.03,.17,.06,'Stiuk')
    f.block(c,y-.035,a+b,l+.004,.09,.07,'Stiuk')
    f.block(c,y-.03,a+b+e,l+.004,.08,.06,'Stiuk')
    for u in osie:
        if cokół and fin > 1:
            arch(f,u,y-.118,.12,.3,.26,.13,'reveal',7)
        okno_zamku(f,u,y,a+.27,.34,.68,.5,0,fin)
        okno_zamku(f,u,y,a+b+.2,.36,.76,0.,2 if fin > 1 else 1,fin)
        okno_zamku(f,u,y,a+b+e+.17,.32,.48,.5,0,fin)
    n = max(3,round(l/.2))
    z = OKAP-.36
    for i in range(n):                      # the frieze: little round arches on corbels
        u = u0+l*(i+.5)/n
        archivolt(f,u,y-.03,z,.062,.062,.036,.05,'Stiuk',5)
        f.block(u-l/n/2+.004,y-.03,z-.05,.05,.07,.09,'Stiuk')
    f.block(c,y-.05,OKAP-.2,l+.01,.12,.07,'Stiuk')
    f.block(c,y-.09,OKAP-.1,l+.03,.24,.08,'Stiuk')
    f.block(c,y-.13,OKAP-.02,l+.05,.34,.07,'Stiuk')


def lizena(f, u, y, w=.24, z1=None):
    f.block(u,y-.04,(z1 or OKAP-.12)/2+.2,w,.12,(z1 or OKAP-.12)-.4,KZ)


def wieża(q, u, v, a, top):
    """The tower of 1864: a square shaft that widens on corbels into a crenellated parapet."""
    q.block(u,v,(top-1.)/2,2*a,2*a,top+1.,MZ)
    q.block(u,v,.2,2*a+.18,2*a+.18,1.,KZ)
    q.block(u,v,.72,2*a+.26,2*a+.26,.07,'Stiuk')
    for z in (KONDYGNACJE[0]+KONDYGNACJE[1],sum(KONDYGNACJE[:3]),OKAP-.02,OKAP+.3):
        q.block(u,v,z,2*a+.13,2*a+.13,.075,'Stiuk')
    for k in range(4):
        f = Układ(q,u,v,0.,k*pi/2)
        if not widać(f,-a):
            continue
        for s in (-1,1):                    # quoins at the corners
            f.block(s*(a-.09),-a-.012,top/2+.3,.17,.05,top-1.,KZ)
        okno_zamku(f,0,-a,KONDYGNACJE[0]+.3,.36,.66,.5)
        okno_zamku(f,0,-a,KONDYGNACJE[0]+KONDYGNACJE[1]+.2,.4,.78,0.,2)
        okno_zamku(f,0,-a,sum(KONDYGNACJE[:3])+.19,.34,.5,.5)
        lo = OKAP+.46                       # the top storey with a group of three round-headed openings
        for i in (-1,0,1):
            okno_zamku(f,.42*i,-a,lo,.25,1.0 if i == 0 else .84,.5,szyba=('amber','smoke','amber')[i+1])
        f.block(0,-a-.03,lo-.07,1.36,.12,.07,'Stiuk')
        n = 7
        for i in range(n):                  # corbels below the parapet
            c = ((i+.5)/n-.5)*2*(a+.1)
            f.add([(c+x,-a-y,z) for x in (-.05,.05) for y,z in ((-.02,top-.34),(.05,top-.3),(.17,top-.08),(-.02,top-.08))],
                  ((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)),'Stiuk')
    b = a+.17
    q.block(u,v,top+.0,2*b+.04,2*b+.04,.13,'Stiuk')
    for k in range(4):
        f = Układ(q,u,v,0.,k*pi/2)
        f.block(0,-b+.08,top+.19,2*b-(.0 if k%2 == 0 else .33),.16,.28,MZ)
        for i in range(5):
            if k%2 and i in (0,4):
                continue
            c = (i-2)*(2*b-.24)/4
            f.block(c,-b+.08,top+.48,.27,.17,.32,MZ)
            f.block(c,-b+.08,top+.655,.32,.22,.045,'Stiuk')
    q.block(u,v,top+.09,2*b-.3,2*b-.3,.06,'Blacha')
    return top+.12


def zamek_sułkowskich(q):
    B, G = 4.7, 6.3                         # half the front, and the depth
    for u,v,w,l in ((0.,1.25,2*B,2.5),(-B+1.25,G/2+1.25,2.5,G-2.5),(B-1.25,G/2+1.25,2.5,G-2.5),(0.,G-1.2,2*B-.02,2.4)):
        q.block(u,v,(OKAP-1.4)/2,w,l,OKAP+1.4,MZ)
    f = Układ(q,0,0,0)
    skrzydło(f,-B,-3.62,0.,(-4.12,))
    skrzydło(f,-1.86,-1.2,0.,(-1.54,))
    skrzydło(f,1.2,B,0.,(1.68,2.5,3.32,4.14))
    for u in (-B+.12,B-.12):
        lizena(f,u,0.,.26)
    g = Układ(q,0,0,0,-pi/2)                # the side towards the theatre; its u runs from the back to the front
    skrzydło(g,-G,0.,-B,(-5.7,-4.86,-4.02,-3.18,-2.34,-1.5,-.66))
    for u in (-G+.12,-.12):
        lizena(g,u,-B,.24)
    # The middle: a shallow bay with the door, a balcony on columns and a gable.
    w = 1.2
    y = -.26
    q.block(0,y/2+.02,(OKAP-1.4)/2,2*w,-y+.04,OKAP+1.4,MZ)
    a, b, e, _ = KONDYGNACJE
    f.block(0,y-.04,-.2,2*w+.06,.12,1.3,KZ)
    for z,o in ((a+b,.06),(a+b+e,.05)):
        f.block(0,y-o/2,z,2*w+.08,o+.04,.07,'Stiuk')
    for s in (-1,1):
        f.block(s*(w-.1),y-.03,2.2,.188,.084,3.5,KZ)
        okno_zamku(f,s*.72,y,a+.27,.3,.66,.5)
        okno_zamku(f,s*.72,y,a+b+.2,.32,.76,0.,2)
        okno_zamku(f,s*.72,y,a+b+e+.17,.3,.48,.5)
    okno_zamku(f,0.,y,a+b+.06,.46,.98,.5,1,szyba='honey',parapet=False)
    okno_zamku(f,0.,y,a+b+e+.17,.34,.52,.5,szyba='honey')
    arkada(Układ(f,0,y-.06,0),-.52,.52,0.,.05,1.5,[(0.,.66,.05,.86,.33)],.05,'Piaskowiec',n=10)
    arch(f,0,y-.02,.2,.68,1.02,.34,'Drzwi',10)
    arch(f,0,y-.032,.98,.52,.24,.2,'honey',8)
    quad(f,.004,y-.03,.2,.022,.78,'Mrok')
    for s in (-1,1):
        f.block(s*.62,y-.26,.16,.2,.2,.3,'Piaskowiec')
        f.vertical(s*.62,y-.26,.3,1.42,.07,'Stiuk',.06,10)
        f.block(s*.62,y-.26,1.46,.19,.19,.08,'Stiuk')
    f.block(0,y-.2,1.56,1.56,.42,.1,'Stiuk')
    tralki(f,-.76,.76,y-.36,1.6,.24,słupki=1.5)
    for i in range(3):
        f.block(0,y-.55-.1*(2-i)/1.,.03+.065*i-.05,1.5+.2*(2-i),.5+.2*(2-i),.1,'Piaskowiec')
    f.block(0,y-.09,OKAP-.1,2*w+.12,.24,.08,'Stiuk')
    f.block(0,y-.13,OKAP-.02,2*w+.2,.34,.07,'Stiuk')
    zar = [(w+.06,OKAP),(w+.06,OKAP+.3),(.84,OKAP+.36),(.8,OKAP+.62),(.46,OKAP+.7),(.4,OKAP+.98),(0.,OKAP+1.3)]
    zar = zar+[(-x,z) for x,z in zar[-2::-1]]
    polygon(f,zar,y-.05,.24,'Stiuk')
    polygon(f,[(.93*x,OKAP+.94*(z-OKAP)) for x,z in zar],y-.08,.06,MZ)
    polygon(f,[(.24*cos(pi*i/8),OKAP+.6+.27*sin(pi*i/8)) for i in range(16)],y-.12,.05,'Stiuk')
    polygon(f,[(.17*cos(pi*i/8),OKAP+.6+.2*sin(pi*i/8)) for i in range(16)],y-.14,.04,'Złoto')
    for s in (-1,1):
        lathe(f,s*(w-.06),y+.05,[(OKAP+.3,.06),(OKAP+.4,.045),(OKAP+.48,.09),(OKAP+.56,.07),(OKAP+.62,.015)],'Stiuk',7)
    D = 'Dachówka stara'
    połacie(Układ(q,0,1.25,0),2*B,2.5,[(OKAP-.02,-.16),(OKAP+.05,-.16),(OKAP+1.02,1.23)],D,MZ)
    for s in (-1,1):
        połacie(Układ(q,s*(B-1.25),G/2,0,pi/2),G,2.48,[(OKAP-.03,-.15),(OKAP+.04,-.15),(OKAP+1.,1.22)],D,MZ)
    połacie(Układ(q,0,G-1.2,0),2*B-.04,2.4,[(OKAP-.035,-.14),(OKAP+.035,-.14),(OKAP+.98,1.18)],D,MZ)
    for s in (-1,1):
        q.face([(s*.95,y+.15,OKAP+.04),(s*.95,1.24,OKAP+.04),(0.,1.24,OKAP+1.),(0.,y+.15,OKAP+1.)][::s],D)
    for u in (1.95,2.95,3.95):
        lukarna(q,u,.28,OKAP+.34,.3,.3,D,tył=.6)
    lukarna(q,-4.2,.28,OKAP+.34,.28,.28,D,tył=.6)
    for u,v in ((1.5,1.6),(3.5,1.7),(-4.3,1.8),(4.1,3.9),(-3.7,4.3),(0.4,5.2),(-1.2,1.7)):
        komin(q,u,v,OKAP+.4,OKAP+1.36,.2,MZ)
    return wieża(q,-2.74,.62,.88,OKAP+2.2)


p = city_parts()
zamek = przy(p,ZS,ZT,ZH)
blanki = zamek_sułkowskich(zamek)
p.draw('Zamek Sułkowskich',0,0,0)
plots.reserve(*ul(ZS+1.4,ZT+.2),12.6,12.6,OŚ,fixed=True)


# --- Theatre, city hall and churches --------------------------------------------------------------------------------------
group('14  •  Teatr Polski')


def postać(f, u, v, z, h, m='Stiuk', ręka=0):
    """A plain statue in a long robe."""
    lathe(f,u,v,[(z,.2*h),(z+.06*h,.19*h),(z+.4*h,.12*h),(z+.62*h,.15*h),(z+.78*h,.12*h),(z+.82*h,.05*h),(z+.86*h,.075*h),(z+.95*h,.075*h),(z+h,.02*h)],m,7)
    if ręka:
        f.tube((u+ręka*.1*h,v,z+.74*h),(u+ręka*.3*h,v-.04*h,z+1.02*h),.035*h,m,n=4)


def zegar(f, u, y, z, r, n=20):
    polygon(f,[(u+1.16*r*cos(2*pi*i/n),z+1.16*r*sin(2*pi*i/n)) for i in range(n)],y-.03,.04,'Złoto')
    polygon(f,[(u+r*cos(2*pi*i/n),z+r*sin(2*pi*i/n)) for i in range(n)],y-.045,.03,'Zegar')
    for i in range(12):
        a = i*pi/6
        f.face([(u+q*cos(a+e),y-.05,z+q*sin(a+e)) for q,e in ((.76*r,-.05),(.92*r,-.05),(.92*r,.05),(.76*r,.05))],'Guma')
    for a,l,b in ((2.2,.56,.085),(.35,.8,.06)):
        c, s = cos(a), sin(a)
        f.face([(u+r*(q*c-e*s),y-.056,z+r*(q*s+e*c)) for q,e in ((-.12,-b),(l,-.4*b),(l,.4*b),(-.12,b))],'Guma')


def teatr(q):
    """A small ornate house: an arcaded ground floor, a loggia of columns, a temple gable with statues, the stage loft behind."""
    W, G, M = 1.56, 4.1, 'Tynk żółty'
    q.block(0,.32+G/2,.66,2*W-.06,G,3.32,M)                     # body up to 2.32
    q.block(0,2.95,1.6,2.3,1.7,3.3,M)                           # stage loft up to 3.25
    f = Układ(q,0,0,0)
    arkada(Układ(f,0,0,0),-1.02,1.02,0.,-.4,.98,[(o,.42,.04,.5,.21) for o in (-.62,0.,.62)],.34,'Bonia jasna','Piaskowiec',10)
    for a in (-1,1):
        Układ(f,a*1.02,0,0,a*pi/2).face([(-.0,0,-.4),(a*.34,0,-.4),(a*.34,0,.98),(0,0,.98)][::a],'Bonia jasna')
    for o in (-.62,0.,.62):
        quad(f,o,.3,.02,.42,.7,'amber')
        quad(f,o,.29,.02,.03,.68,'Drzwi')
        archivolt(f,o,-.02,.5,.21,.21,.05,.04,'Stiuk',10)
        f.block(o,-.03,.76,.07,.07,.1,'Stiuk')
    for i in range(3):
        f.block(0,-.06-.09*(2-i),-.02+.05*i-.06,2.3+.2*(2-i),.5+.18*(2-i),.12,'Piaskowiec')
    f.block(0,.12,1.02,2.16,.46,.09,'Stiuk')
    for o in (-.62,0.,.62):                                    # the loggia
        arch(f,o,.306,1.12,.36,.74,.18,'Stiuk',10)
        arch(f,o,.294,1.14,.28,.68,.14,'amber' if o else 'honey',10)
        quad(f,o,.286,1.14,.02,.66,'Stolarka')
        quad(f,o,.286,1.52,.28,.018,'Stolarka')
        tralki(f,o-.24,o+.24,.0,1.08,.2,krok=.08,słupki=2.)
    for o in (-.93,-.31,.31,.93):
        f.block(o,.0,1.17,.17,.2,.22,'Stiuk')
        lathe(f,o,.0,[(1.28,.085),(1.33,.066),(1.4,.062),(1.95,.052),(1.99,.07),(2.05,.085)],'Stiuk',10)
        f.block(o,.0,2.07,.19,.2,.05,'Stiuk')
    f.block(0,.13,2.16,2.1,.42,.14,'Stiuk')
    f.block(0,.09,2.26,2.24,.52,.06,'Stiuk')
    polygon(f,[(-1.13,2.29),(1.13,2.29),(0.,2.78)],-.12,.5,'Stiuk')
    polygon(f,[(-.88,2.34),(.88,2.34),(0.,2.71)],-.14,.03,'Tynk ochra')
    lathe(Układ(f,0,-.15,0),0,0,[(2.38,.09),(2.5,.1),(2.62,.02)],'Złoto',8)
    for a in (-1,1):
        for o,h in ((.22,.2),(.42,.14)):
            lathe(f,a*o,-.15,[(2.36,.05),(2.36+.6*h,.05),(2.36+h,.01)],'Stiuk',6)
    q.face([(-1.13,.38,2.29),(-1.13,1.4,2.29),(0.,1.4,2.78),(0.,.38,2.78)],'Blacha zielona')
    q.face([(1.13,.38,2.29),(0.,.38,2.78),(0.,1.4,2.78),(1.13,1.4,2.29)],'Blacha zielona')
    f.block(0,.06,2.83,.42,.24,.1,'Stiuk')
    postać(f,0.,.06,2.88,.46,ręka=1)
    for a in (-1,1):
        postać(f,a*.2,.08,2.86,.32,ręka=a)
        f.block(a*1.04,.0,2.34,.2,.262,.12,'Stiuk')
        postać(f,a*1.04,.0,2.4,.36,ręka=a)
    for a in (-1,1):                                           # the wings
        g = Układ(f,a*1.29,.32,0)
        quad(g,0,-.008,-.1,.52,1.06,'Bonia jasna')
        arch(g,0,-.02,.28,.3,.5,.15,'Stiuk',8)
        arch(g,0,-.03,.3,.22,.44,.11,'cool',8)
        g.block(0,-.03,1.0,.56,.1,.07,'Stiuk')
        arch(g,0,-.02,1.14,.34,.72,.17,'Stiuk',8)
        arch(g,0,-.03,1.17,.25,.64,.125,'cool' if a < 0 else 'amber',8)
        quad(g,0,-.038,1.17,.02,.62,'Stolarka')
        for e in (-.23,.23):
            g.block(e,-.03,1.55,.07,.08,1.1,'Stiuk')
        g.block(0,-.05,2.2,.58,.14,.1,'Stiuk')
        g.block(0,-.06,2.3,.62,.2,.06,'Stiuk')
        g.block(0,.0,2.42,.5,.12,.18,M)
        lathe(g,a*.2,.0,[(2.5,.05),(2.56,.04),(2.62,.085),(2.7,.07),(2.78,.015)],'Stiuk',7)
    for k,g,span,y in boki(q,2*W-.06,G):
        if k in (1,3):
            h = Układ(g,(.32+G/2)*(1 if k == 1 else -1),0,0)
            for i in range(6):
                u = (i-2.5)*.62
                arch(h,u,y-.014,.3,.3,.5,.15,'Stiuk',7)
                arch(h,u,y-.024,.32,.22,.44,.11,('cool','honey','smoke')[i%3],7)
                arch(h,u,y-.014,1.14,.34,.72,.17,'Stiuk',7)
                arch(h,u,y-.024,1.17,.25,.64,.125,('amber','cool','smoke')[i%3],7)
                h.block(u+.31,y-.02,1.55,.07,.06,1.1,'Stiuk')
            h.block(0,y-.03,1.0,G+.02,.1,.07,'Stiuk')
            h.block(0,y-.05,2.2,G+.02,.14,.1,'Stiuk')
            h.block(0,y-.06,2.3,G+.04,.2,.06,'Stiuk')
    połacie(Układ(q,0,.36+G/2,0,pi/2),G,2*W-.06,[(2.3,-.08),(2.35,-.08),(2.78,W-.06)],'Blacha zielona',M,(True,True),'Blacha zielona')
    q.block(0,2.95,3.22,2.42,1.82,.07,'Stiuk')
    połacie(Układ(q,0,2.95,0),2.42,1.82,[(3.25,-.04),(3.29,-.04),(3.72,.88)],'Blacha zielona',M,(True,True),'Blacha zielona')
    for a in (-1,1):
        quad(Układ(q,a*.6,2.1,0),0,-.012,2.86,.3,.24,'smoke')


TEATR = 42.,2.06                                               # its front in the street's measures
p = city_parts()
scena = przy(p,*TEATR,teren(*ul(43.,2.06)),.06)
teatr(scena)
p.draw('Teatr Polski',0,0,0)
plots.reserve(*ul(TEATR[0]+2.3,TEATR[1]),3.6,5.4,OŚ+.06,fixed=True)


def fontanna(p, x, d, z, k=1.):
    """A round basin with a bowl on a stem, figures and jets."""
    q = Układ(p,x,d,z,.2,k)
    lathe(q,0,0,[(-.05,1.02),(.08,1.02),(.1,.98)],'Piaskowiec',16)
    lathe(q,0,0,[(.0,.86),(.24,.88),(.27,.94),(.31,.94),(.31,.78),(.2,.76)],'Piaskowiec',16)
    q.face([(.78*cos(2*pi*i/16),.78*sin(2*pi*i/16),.24) for i in range(16)],'Woda')
    lathe(q,0,0,[(.1,.24),(.34,.22),(.4,.12),(.66,.09),(.74,.16),(.8,.4),(.86,.44)],'Piaskowiec',12)
    q.face([(.4*cos(2*pi*i/12),.4*sin(2*pi*i/12),.845) for i in range(12)],'Woda')
    postać(q,0,0,.82,.62,'Miedź ciemna',1)
    for i in range(4):
        a = pi/4+i*pi/2
        postać(q,.42*cos(a),.42*sin(a),.22,.3,'Miedź ciemna')
    for i in range(12):                                        # falling water
        a = 2*pi*i/12
        c, s = cos(a), sin(a)
        for (r0,z0),(r1,z1) in zip(((.44,.86),(.52,.84),(.6,.66)),((.52,.84),(.6,.66),(.65,.25))):
            q.tube((r0*c,r0*s,z0),(r1*c,r1*s,z1),.014,'Biel',n=3)


group('15  •  Ratusz')


def ratusz(q):
    """The city hall: three tall storeys between corner pavilions, and the clock tower over the entrance."""
    W, G, n, k = 5.4, 3.3, 3, 1.16
    h, M = wysokość(n,k), 'Tynk różowy'
    q.block(0,G/2,(h-1.)/2,W,G,h+1.,M)
    b = Układ(q,0,G/2,0)
    for side,f,span,y in boki(b,W,G):
        fasada(f,span,y,n,k,styl=1,rama='Stiuk',bonia='Bonia jasna',m=7 if side%2 == 0 else 4,pomiń=(0,3,6) if side == 0 else ())
    połacie(b,W,G,[(h-.03,-.06),(h+.03,-.06),(h+.66,.26),(h+1.02,G/2-.02)],'Łupek',M,(True,True))
    for a in (-1,1):                                           # corner pavilions with gables
        u = a*(W/2-.52)
        q.block(u,.08,(h-1.)/2,1.16,.5,h+1.,M)
        g = Układ(q,u,-.17,0)
        fasada(g,1.16,0.,n,k,styl=0,m=1)
        szczycik(q,u,-.19,h+.02,.56,.95,'fala',M,'Stiuk','Łupek',1.4)
    for i in (-1.45,-.95,.95,1.45):
        lukarna(q,i,.2,h+.12,.3,.36,'Łupek',tył=.6,okrągła=True)
    a = .62                                                    # the tower
    T = h+1.72
    q.block(0,.34,(T-1.)/2,2*a,2*a,T+1.,M)
    t = Układ(q,0,.34,0)
    for s in (-1,1):
        for v in (-a+.07,a-.07):
            t.block(s*(a-.06),v-.02 if v < 0 else v,T/2+.2,.18,.18,T-.4,'Stiuk')
    f = Układ(t,0,0,0)
    arch(f,0,-a-.03,0.,.7,.76,.35,'Stiuk',10)
    arch(f,0,-a-.045,0.,.52,.64,.26,'honey',10)
    quad(f,0,-a-.055,0.,.03,.62,'Drzwi')
    f.block(0,-a-.16,.86,.98,.34,.08,'Stiuk')
    balkon(f,0,-a-.02,.9,.9,.3)
    for z,tall in ((.98,.6),(1.8,.48)):
        for s in (-.24,.24):
            okno(f,s,-a,z,.26,tall,'Stiuk',3 if z < 1.5 else 0,2,'amber' if z < 1.5 else 'cool')
    for side,g,span,y in boki(t,2*a,2*a):
        for z in (h-.02,h+.72,T-.06):
            g.block(0,y-.03,z,2*a+.1,.12,.08,'Stiuk')
        for s in (-.22,.22):
            arch(g,s,y-.014,h+.12,.28,.5,.14,'Stiuk',8)
            arch(g,s,y-.024,h+.15,.2,.43,.1,'amber',8)
        zegar(g,0,y-.02,h+1.2,.34)
    t.block(0,0,T+.03,2*a+.34,2*a+.34,.1,'Stiuk')
    for side,g,span,y in boki(t,2*a+.28,2*a+.28):
        tralki(g,-a-.12,a+.12,y+.08,T+.08,.2,krok=.1,słupki=.7)
    lathe(t,0,0,[(T+.05,.56),(T+.55,.56)],'Stiuk',8,pi/8)
    for side,g,span,y in boki(t,2*.517,2*.517):
        arch(g,0,y-.012,T+.12,.22,.36,.11,'honey',8)
    lathe(t,0,0,[(T+.52,.64),(T+.6,.64),(T+.72,.56),(T+1.0,.5),(T+1.25,.34),(T+1.4,.2),(T+1.46,.2),(T+1.7,.18),(T+1.74,.25),(T+1.88,.16),(T+2.3,.02)],'Miedź',8,pi/8)
    lathe(t,0,0,[(T+2.26,.02),(T+2.32,.05),(T+2.38,.05),(T+2.44,.012),(T+2.75,.006)],'Złoto',6)
    return T


RATUSZ = 33.4,-9.5
p = city_parts()
q = przy(p,*RATUSZ,0.,.02)
ratusz(q)
p.draw('Ratusz',0,0,0)
plots.reserve(*ul(RATUSZ[0]+1.6,RATUSZ[1]),5.8,3.9,OŚ+.02,fixed=True)


group('16  •  Kościoły')


def katedra(q):
    """The cathedral of St Nicholas after 1910: a tall square tower like a campanile, the long nave to its left."""
    M, K, a = 'Mur katedry', 'Kamień zamku', .6
    S = 4.25                                                   # eaves of the tower
    q.block(0,0,S/2-.6,2*a,2*a,S+1.2,M)
    q.block(0,0,.1,2*a+.14,2*a+.14,1.,K)
    for z in (.62,2.6,3.16):
        q.block(0,0,z,2*a+.1,2*a+.1,.06,'Stiuk')
    for side,f,span,y in boki(q,2*a,2*a):
        for s in (-1,1):                                       # corner strips joined by an arcade
            f.block(s*(a-.07),y-.02,(S+.6)/2,.14,.06,S-.6,'Stiuk')
        for i in range(5):
            archivolt(f,(i-2)*.2,y-.02,2.44,.06,.06,.035,.05,'Stiuk',6)
        for z in (.95,1.5,2.0):
            arch(f,0,y-.014,z,.17,.34,.085,'Stiuk',7)
            arch(f,0,y-.024,z+.02,.11,.29,.055,'smoke',7)
        zegar(f,0,y-.01,2.88,.18,14)
        for i in (-1,0,1):                                     # the bell storey
            arch(f,.32*i,y-.014,3.28,.27,.72,.135,'Stiuk',8)
            arch(f,.32*i,y-.026,3.3,.2,.66,.1,'Mrok',8)
            for z in (3.42,3.54,3.66,3.78):
                quad(f,.32*i,y-.032,z,.19,.03,'Miedź ciemna')
        for i in range(8):
            f.block((i-3.5)*.15,y-.05,S-.09,.06,.1,.08,'Stiuk')
    q.block(0,0,S,2*a+.26,2*a+.26,.09,'Stiuk')
    c = lambda b,z: [(-b,-b,z),(b,-b,z),(b,b,z),(-b,b,z)]
    rings(q,[c(a+.16,S+.045),c(a+.16,S+.09),c(.36,S+.56),c(.34,S+.6)],'Miedź')
    rings(q,[c(.27,S+.6),c(.27,S+.86)],'Stiuk')
    for side,f,span,y in boki(q,.54,.54):
        for s in (-.12,.12):
            arch(f,s,y-.01,S+.64,.12,.2,.06,'Mrok',6)
    rings(q,[c(.34,S+.86),c(.34,S+.9),c(.15,S+1.2),c(.02,S+1.62)],'Miedź')
    lathe(q,0,0,[(S+1.58,.02),(S+1.64,.055),(S+1.7,.05),(S+1.74,.012)],'Złoto',7)
    q.block(0,0,S+1.88,.028,.028,.34,'Złoto')
    q.block(0,0,S+1.94,.19,.028,.028,'Złoto')
    n = Układ(q,-a-2.4,.25,0)                                  # the nave
    H = 1.75
    n.block(0,0,H/2-.6,4.9,2.,H+1.2,M)
    połacie(n,4.9,2.,[(H-.03,-.08),(H+.03,-.08),(H+.98,.98)],'Dachówka',M,(True,False),'Dachówka brązowa')
    n.block(.1,-1.3,.0,4.5,.7,2.,M)
    n.face([(-2.2,-1.72,1.),(2.4,-1.72,1.),(2.4,-.98,1.34),(-2.2,-.98,1.34)],'Dachówka')
    for i in range(6):
        u = -1.9+.76*i
        arch(n,u,-1.014,1.36,.26,.32,.13,'Stiuk',7)
        arch(n,u,-1.024,1.38,.19,.27,.095,'Witraż',7)
        arch(n,u,-1.664,.24,.3,.6,.15,'Stiuk',7)
        arch(n,u,-1.674,.27,.22,.54,.11,'Witraż',7)
        n.block(u+.38,-1.68,.45,.12,.14,1.1,K)
    n.block(0,-1.03,H-.1,4.9,.1,.08,'Stiuk')
    lathe(n,-1.,0,[(H+.86,.17),(H+1.2,.17),(H+1.22,.22),(H+1.4,.13),(H+1.9,.012)],'Miedź',8)


KATEDRA = 7.35,11.2
p = city_parts()
z0 = teren(*KATEDRA)-.05
q = Układ(p,*KATEDRA,z0,.3)
katedra(q)
bd.put(p,'Katedra św. Mikołaja',0,0,0,haze=.04,flood=.35)
plots.reserve(KATEDRA[0]-1.9,KATEDRA[1]-.6,6.2,3.6,.3,fixed=True)
miasto.reserve(KATEDRA[0]-1.9,KATEDRA[1]-.4,6.6,4.2,.3)


def zbawiciel(q):
    """The Lutheran church of the Saviour: a slender Gothic revival tower with a needle spire, a high nave to the right."""
    M, a, S = 'Tynk biały', .62, 4.7
    q.block(0,0,S/2-.5,2*a,2*a,S+1.,M)
    for z in (.5,1.9,3.1,S-.02):
        q.block(0,0,z,2*a+.12,2*a+.12,.07,'Piaskowiec')
    for s in (-1,1):
        for v in (-1,1):
            q.block(s*a,v*a,1.7,.26,.26,3.6,'Piaskowiec')
            lathe(q,s*a,v*a,[(3.45,.2),(3.5,.2),(3.95,.02)],'Piaskowiec',4,pi/4)
            lathe(q,s*(a-.03),v*(a-.03),[(S-.3,.12),(S+.32,.12),(S+.34,.16),(S+.9,.012)],'Piaskowiec',6)
    for side,f,span,y in boki(q,2*a,2*a):
        def ostrołuk(u, z, w, h, m, o):
            polygon(f,[(u-w/2,z),(u+w/2,z),(u+w/2,z+.62*h),(u+.34*w,z+.82*h),(u,z+h),(u-.34*w,z+.82*h),(u-w/2,z+.62*h)],y-o,.02,m)
        ostrołuk(0,.04,.56,1.,'Piaskowiec',.02) if side == 0 else None
        ostrołuk(0,.04,.4,.86,'Drzwi',.032) if side == 0 else None
        ostrołuk(0,1.1,.34,.72,'Piaskowiec',.02)
        ostrołuk(0,1.13,.24,.62,'Witraż',.032)
        for s in (-.2,.2):
            ostrołuk(s,2.05,.2,.9,'Piaskowiec',.02)
            ostrołuk(s,2.08,.13,.8,'smoke',.032)
            ostrołuk(s,3.24,.27,1.16,'Piaskowiec',.02)
            ostrołuk(s,3.27,.19,1.05,'Mrok',.032)
        polygon(f,[(-.52,S+.02),(.52,S+.02),(0,S+.86)],y-.04,.1,'Piaskowiec')
        zegar(f,0,y-.045,S+.28,.17,14)
    lathe(q,0,0,[(S+.02,.78),(S+.5,.58),(S+3.7,.02)],'Łupek',8,pi/8)
    lathe(q,0,0,[(S+3.62,.02),(S+3.68,.06),(S+3.75,.05),(S+3.8,.012)],'Złoto',7)
    q.block(0,0,S+3.98,.03,.03,.4,'Złoto')
    q.block(0,0,S+4.04,.2,.03,.03,'Złoto')
    n = Układ(q,a+2.3,.2,0)
    n.block(0,0,.4,4.7,2.6,3.4,M)
    połacie(n,4.7,2.6,[(2.07,-.08),(2.13,-.08),(3.7,1.28)],'Łupek',M,(False,True))
    for i in range(5):
        u = -1.85+.92*i
        f = Układ(n,u,-1.3,0)
        for w,h,m,o in ((.36,1.4,'Piaskowiec',.014),(.26,1.28,'Witraż',.026)):
            polygon(f,[(-w/2,.45),(w/2,.45),(w/2,.45+.66*h),(.32*w,.45+.85*h),(0,.45+h),(-.32*w,.45+.85*h),(-w/2,.45+.66*h)],-o,.02,m)
        n.block(u+.46,-1.38,.75,.16,.24,2.3,'Piaskowiec')


ZBAWICIEL = ul(25.6,20.4)
p = city_parts()
q = Układ(p,*ZBAWICIEL,teren(*ZBAWICIEL),.2)
zbawiciel(q)
p.draw('Kościół Zbawiciela',0,0,0)
plots.reserve(ZBAWICIEL[0]+1.9,ZBAWICIEL[1]+.6,6.6,3.6,.2,fixed=True)


# --- The old town -------------------------------------------------------------------------------------------------------
group('17  •  Stare Miasto')


def kamieniczka(p, x, d, z, w, l, n, turn, k, tynk, dach, *, szczyt=None, podcienia=True, wolne=(False,False), fin=2, rama='Stiuk', styl=0):
    """A narrow old-town house on arches, its floors in one bright colour."""
    q = Układ(p,x,d,z,turn)
    h, z1, y, m = wysokość(n,k), WYS[0]*k, -l/2, max(2,round(w/(.66*k)))
    g = .4*k if podcienia else 0.
    q.block(0,0,(z1+h-.035)/2,w,l,h-.035-z1,tynk)
    q.block(0,g/2,z1/2-.5,w,l-g,z1+1.,tynk)
    f, t = Układ(q,0,0,0), w*.97/m
    if podcienia:
        łuki = [((i+.5-m/2)*t,.68*t,-.02,.3*k,.17*k) for i in range(m)]
        arkada(f,-w/2,w/2,y,-1.,z1+.01,łuki,.12*k,rama if styl%2 else 'Piaskowiec',n=8 if fin > 1 else 5)
        for i,(c,b,*_) in enumerate(łuki):
            quad(f,c,y+g-.012,.0,.86*b,.44*k,los.choice(('honey','amber','honey','Drzwi zielone')))
    for j in range(n):
        if j == 0 and podcienia:
            continue
        low, tall = OKNA[j][0]*k, OKNA[j][1]*k
        for i in range(m):
            okno(f,(i+.5-m/2)*t,y,sum(WYS[:j])*k+low,.25*k,tall*.95,rama,(1,0,0)[min(2,j-1)] if styl else 0,fin)
    for side,e,span,yy in boki(q,w,l,tuple(s for s,wolny in ((3,wolne[0]),(1,wolne[1])) if not wolny)+(0,)):
        for j in range(n):
            for i in range(3):
                okno(e,(i-1)*span*.29,yy,sum(WYS[:j])*k+OKNA[j][0]*k,.22*k,OKNA[j][1]*k*.9,rama,0,1)
    f.block(0,y-.025,z1+.02,w-.004,.08,.05*k,rama)
    f.block(0,y-.05,h-.03*k,w+.005,.14,.07*k,rama)
    rise = .42*l
    połacie(q,w,l,[(h-.03,-.07),(h+.03,-.07),(h+rise,l/2-.02)],dach,tynk,wolne,'Dachówka brązowa' if dach.startswith('Dach') else 'Łupek ciemny')
    if szczyt:
        szczycik(q,0.,y-.02,h+.01,.5*w-.02,szczyt[1]*k,szczyt[0],tynk,rama,dach,.5*l,fin)
    else:
        for i in range(2):
            lukarna(q,(i-.5)*.5*w,y+.14*l,h+.27*rise,.26*k,.27*k,dach,rama,.6*k,fin)
    komin(q,.3*w*(1 if n%2 else -1),.12*l,h+.2,h+rise+.22*k,.18*k)


def stary_rząd(p, r, s, t, ile, k, *, n=(3,3,4), podcienia=True, fin=2, kierunek=1, tynki=None, a=0., po=None):
    ostatni = None
    for i in range(ile):
        w, l = r.uniform(2.05,2.75)*k, r.uniform(2.7,3.1)*k
        x, d = ul(s+l/2,t+kierunek*w/2)
        t += kierunek*w
        tynk = tynki[i%len(tynki)] if tynki else r.choice([c for c in TYNKI if c != ostatni])
        ostatni = tynk
        if abs(x) > lens.reach(d)+2.2 or not plots.fits(x,d,.86*w,.8*l,OŚ+a):
            continue
        wolne = (i == 0,i == ile-1) if kierunek > 0 else (i == ile-1,i == 0)
        kamieniczka(p,x,d,teren(x,d)-.02 if po is None else po,w-.004,l,r.choice(n),OŚ+a,k,tynk,r.choice(('Dachówka','Dachówka stara','Dachówka','Dachówka jasna','Dachówka brązowa')),
                    szczyt=(r.choice(('fala','dzwon','trójkąt','łuk')),r.uniform(.95,1.2)) if (i+r.randrange(2))%2 else None,podcienia=podcienia,wolne=wolne,fin=fin,styl=i%3)
        plots.reserve(x,d,w,l,OŚ+a,fixed=True)
    return t


r = Random(1312)
p = city_parts()
stary_rząd(p,r,29.4,15.,8,.94,n=(3,3,4,3),tynki=('Tynk żółty','Tynk łososiowy','Tynk zielony','Tynk biały','Tynk błękitny','Tynk ochra','Tynk różowy','Tynk ceglasty'))
stary_rząd(p,r,35.1,15.1,8,.88,podcienia=False,tynki=('Tynk ceglasty','Tynk kremowy','Tynk błękitny','Tynk różowy','Tynk ochra','Tynk zielony','Tynk biały','Tynk liliowy'))
p.draw('Kamieniczki pod arkadami',0,0,0)
p = city_parts()
stary_rząd(p,r,40.6,19.4,7,.82,podcienia=False,fin=1)
stary_rząd(p,r,45.6,16.6,8,.78,podcienia=False,fin=1)
stary_rząd(p,r,50.2,13.2,9,.74,podcienia=False,fin=1)
p.draw('Kamieniczki na zboczu',0,0,0)
p = city_parts()
# Town houses between the theatre and the city hall, and behind both.
r = Random(1895)
rząd(p,33.2,-3.4,-1,[dict(w=2.9,l=2.7,n=4,k=.93,tynk='Tynk błękitny',dach='Dachówka',styl=0,wieża=1,hełm='cebula',balkony=((1,1),(1,2)),lukarny=3)],koniec=(True,True))
rząd(p,33.4,-12.6,-1,reszta(r,3,'Tynk różowy',k=.94,fin=1),koniec=(True,False))
rząd(p,40.,-3.4,-1,reszta(r,7,'Tynk błękitny',k=.88,fin=1))
rząd(p,46.4,-3.4,-1,reszta(r,8,None,k=.84,fin=1))
rząd(p,52.4,-3.4,-1,reszta(r,9,None,k=.8,fin=1))
rząd(p,48.6,-.6,1,reszta(r,5,None,k=.82,fin=1))
rząd(p,53.6,-.6,1,reszta(r,6,None,k=.78,fin=1))
p.draw('Kamienice za placem',0,0,0)


# --- The far town and the Beskids -----------------------------------------------------------------------------------------
group('20  •  Miasto i Beskidy')


def wolno(x, d):
    """Where the kit may build: behind the last rows of my own."""
    return st(x,d)[0] > 58.4


def dzielnica(x, d):
    if d < 40. and x > 1.:
        return 'old'
    if d < 34.:
        return 'quarter'
    if d < 62.:
        return miasto.rng.choices(('quarter','villas','old','park'),(4,3,2,1))[0]
    return miasto.rng.choices(('villas','copse','quarter','estate'),(5,3,1,1.2))[0]


miasto.fill(kinds=dzielnica,where=wolno,fit=True,walls=('f3ead8','eddcb8','e8c69a','dcd8cc','e6b79c','cfd4bd','c7d3d8'),
            roofs=('a85a42','8f4c3a','b56b4c','6b6f78','7b5546','99604a'),roof=('mansard','gable','hip'),old=('gable','gabled','gable'),
            lit=.3,lamps=2,leafy=1.1,apron=.5,lawn='7f9a55',trees=('3f5f33','587a3c','30502f','748c49'),slabs=(4,5,6,8))
miasto.stats()
STOPA = .4405
podgórze = bd.hills('Kozia Góra i Dębowiec',[(-31,1.9),(-25,1.5),(-19,1.25),(-13.5,1.7),(-9.4,2.35),(-5.8,1.4),(-1.8,.95),(1.6,1.05),(5.,1.35),(9.8,2.45),(13.4,1.7),(18,1.4),(24,1.95),(31,2.1)],
                    116.,STOPA,haze=.14,woods=('25432c','486633'),canopy=.13,mist=.08,sky=.03,seed=4,lights=54,spread=5.4,detail=.9)
beskid = bd.hills('Klimczok i Szyndzielnia',[(-31,2.1),(-27,2.5),(-23.4,3.05),(-20.6,2.75),(-17.6,2.65),(-14.8,3),(-12.2,3.3),(-10.2,3.2),(-8.4,2.95),(-7,2.7),(-6,2.6),(-5.3,2.75),(-4.6,3.3),
                  (-3.9,3.95),(-3.1,4.35),(-2.2,4.4),(-1.4,4.05),(-0.6,3.6),(0.2,3.4),(0.9,3.55),(1.6,3.9),(2.4,4.1),(3.1,3.95),(3.8,3.4),(4.5,2.85),(5.4,2.6),
                  (6.4,2.65),(7.6,2.8),(10.2,2.85),(12.8,3.2),(15.6,2.85),(19,2.6),(23,2.95),(27,2.5),(31,2.5)],
                  138.,STOPA,haze=.22,woods=('233f3c','456444'),canopy=.08,mist=.14,sky=.05,seed=11,spread=12.,detail=.9,rugged=.28)
dalekie = bd.hills('Skrzyczne i Błatnia',[(-31,3.4),(-27.4,2.9),(-23.8,3.1),(-20.8,3.6),(-17.4,3.35),(-15.,3.85),(-12.9,4.3),(-10.6,3.6),(-7,2.9),(-3.4,3.55),(-1.,3.3),(2.6,2.9),(7,3.),(10.6,3.2),(14.8,3.95),(17.8,3.35),(21.6,3.6),(26,3.1),(31,3.3)],
                   168.,STOPA,haze=.42,woods=('3a5760','587670'),canopy=.05,mist=.16,sky=.1,seed=23,spread=10.,detail=.7)
bd.hills('Beskid Śląski',[(-31,3.9),(-26.5,4.45),(-22,3.95),(-17,4.2),(-9,3.7),(-3,3.4),(6,3.1),(11.4,3.9),(17.8,4.2),(24.5,4.35),(31,3.8)],
         198.,STOPA,haze=.57,woods=('587282','728a92'),canopy=.03,mist=.14,sky=.16,seed=31,spread=9.,detail=.6)
wille, p = Random(1028), city_parts()
osiedla = [(-17.,.4),(-11.6,.3),(-7.4,.44),(-4.4,.5),(8.4,.42),(12.2,.3),(17.4,.44),(21.,.34)]
for i in range(40):                         # villas in clearings on the first slopes
    u, t = osiedla[i%8]
    u, t = u+wille.gauss(0.,.85), min(.6,max(.14,t+wille.gauss(0.,.075)))
    x, d, z = podgórze.slope(u,t)
    w, h = wille.uniform(.32,.5), wille.uniform(.19,.29)
    p.block(x,d-.1,z+.5*h-.05,w,.8*w,h+.1,wille.choice(('Tynk biały','Tynk kremowy','Tynk żółty','Tynk biały')))
    o = .56*w
    p.add([(x-o,d-.1-.48*w,z+h),(x+o,d-.1-.48*w,z+h),(x+o,d-.1+.48*w,z+h),(x-o,d-.1+.48*w,z+h),(x-.5*o,d-.1,z+h+.4*w),(x+.5*o,d-.1,z+h+.4*w)],((0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)),wille.choice(('Dachówka','Dachówka stara','Dachówka brązowa')))
    for e in (-.24,.2):
        if wille.random() < .7:
            quad(p,x+e*w,d-.1-.405*w,z+.3*h,.17*w,.4*h,'honey')
bd.put(p,'Wille na stokach',0,0,0,haze=.12,paint=True)


def wieża_widokowa(p, h=1., m='Stal'):
    """A lookout tower of steel and timber."""
    for a in (-1,1):
        for b in (-1,1):
            p.tube((a*.17*h,b*.17*h,0),(a*.09*h,b*.09*h,.82*h),.022*h,m,n=4)
    for i in range(5):
        r, z = (.17-.08*i/5)*h, .82*h*i/5
        s, y = (.17-.08*(i+1)/5)*h, .82*h*(i+1)/5
        for b in (-1,1):
            p.tube((-r,b*r,z),(s,b*s,y),.012*h,m,n=3)
            p.tube((r,b*r,z),(-s,b*s,y),.012*h,m,n=3)
    p.block(0,0,.84*h,.36*h,.36*h,.05*h,'Drewno')
    p.block(0,0,.95*h,.2*h,.2*h,.2*h,'Biel')
    p.block(0,0,1.08*h,.4*h,.4*h,.04*h,'Blacha brązowa')
    p.vertical(0,0,1.08*h,1.42*h,.014*h,m,n=4)


p = city_parts()
wieża_widokowa(p)
x, d, z = beskid.crest(3.)
bd.put(p,'Wieża na Szyndzielni',x,d-.4,z-.08,.2,haze=.12,paint=True,scale=1.)
p = city_parts()
p.block(0,0,.14,.9,.5,.36,'Biel')
p.block(0,-.26,.2,.7,.02,.12,'honey')
p.add([(-.52,-.32,.32),(.52,-.32,.32),(.52,.32,.32),(-.52,.32,.32),(-.4,0,.58),(.4,0,.58)],((0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)),'Blacha brązowa')
x, d, z = beskid.crest(2.25)
bd.put(p,'Górna stacja',x,d-.5,z-.05,.1,haze=.14,paint=True,scale=1.05)
# The gondola lift: a cleared strip through the wood, supports, two ropes and cabins.
trasa = [beskid.slope(.7+1.5*i/14,.84-.8*i/14) for i in range(15)]
p = city_parts()
for (x,d,z),(e,f,g) in zip(trasa,trasa[1:]):
    p.face([(x-.13,d-.08,z+.03),(x+.13,d-.08,z+.03),(e+.13,f-.08,g+.03),(e-.13,f-.08,g+.03)],'Trawnik jasny')
bd.put(p,'Przecinka',0,0,0,haze=.2,paint=True)
p = city_parts()
szczyty = []
for i in (1,4,7,10,13):
    x, d, z = trasa[i]
    p.vertical(x,d-.12,z,z+.5,.028,'Beton jasny',.02,n=5)
    p.block(x,d-.12,z+.5,.3,.05,.035,'Beton jasny')
    szczyty.append((x,d-.12,z+.52))
for (x,d,z),(e,f,g) in zip(szczyty,szczyty[1:]):
    for o in (-.13,.13):
        p.tube((x+o,d,z),(e+o,f,g),.009,'Żelazo',n=3)
    for j,o in ((.3,-.13),(.75,.13)):
        a, b, c = x+(e-x)*j+o, d+(f-d)*j, z+(g-z)*j
        p.vertical(a,b,c-.09,c,.007,'Żelazo',n=3)
        p.block(a,b,c-.15,.11,.09,.13,'Czerwień')
        p.block(a,b,c-.14,.114,.094,.05,'honey')
bd.put(p,'Kolej gondolowa',0,0,0,haze=.1,paint=True)
p = city_parts()
for i in range(4):                          # the mast on Skrzyczne
    p.vertical((-.06,.06)[i%2],(-.06,.06)[i//2],0,.95,.016,'Biel' ,n=3)
for i in range(6):
    p.block(0,0,.08+.16*i,.14,.14,.05,'Czerwień' if i%2 else 'Biel')
p.vertical(0,0,.95,1.5,.02,'Biel',.008,n=4)
x, d, z = dalekie.crest(-12.9)
bd.put(p,'Maszt na Skrzycznem',x,d-.3,z-.05,0.,haze=.26,paint=True,scale=1.2)


# --- Street life ------------------------------------------------------------------------------------------------------------
group('22  •  Ruch uliczny')
LAKIERY = ('f0eee8','b9bdc2','3a4048','8d2f2a','2f4a6b','d9d6cd','5b6b57','c98a3a','7f97a8')


def auto(p, s, t, kier, m):
    """A small car heading along the street's own axes."""
    x, d = ul(s,t)
    q = Układ(p,x,d,teren(x,d)+.01,OŚ+kier)
    def obrys(a, b, z, o=0.):
        return [(o-a,-.8*b,z),(o-.93*a,-b,z),(o+.93*a,-b,z),(o+a,-.76*b,z),(o+a,.76*b,z),(o+.93*a,b,z),(o-.93*a,b,z),(o-a,.8*b,z)]
    rings(q,[obrys(.37,.143,.045),obrys(.385,.15,.1),obrys(.372,.146,.16),obrys(.33,.135,.175,-.01)],m)
    rings(q,[obrys(.25,.13,.172,-.035),obrys(.175,.112,.262,-.045)],'smoke')
    q.block(-.045,0,.266,.34,.215,.012,m)
    for v in (-.1,.1):
        q.block(.381,v,.12,.012,.055,.03,'Klosz')
        q.block(-.381,v,.12,.012,.055,.03,'Światło czerwone')
    for u in (-.235,.235):
        for v in (-.142,.142):
            q.tube((u,v-.018,.056),(u,v+.018,.056),.056,'Guma',n=8)


def autobus(p, s, t, kier, m='Autobus'):
    """A low-floor city bus without lettering."""
    x, d = ul(s,t)
    q = Układ(p,x,d,teren(x,d)+.01,OŚ+kier)
    L, B = 1.06, .235
    def obrys(o, z, przód=0.):
        return [(-L+o,-B+o+.03,z),(-L+o+.03,-B+o,z),(L-o-.05-przód,-B+o,z),(L-o-przód,-B+o+.06,z),(L-o-przód,B-o-.06,z),(L-o-.05-przód,B-o,z),(-L+o+.03,B-o,z),(-L+o,B-o-.03,z)]
    rings(q,[obrys(.02,.05),obrys(0.,.08),obrys(0.,.24)],m)
    rings(q,[obrys(.006,.24),obrys(.012,.47,.03)],'Guma',False)
    rings(q,[obrys(0.,.47,.03),obrys(.004,.51,.04),obrys(.05,.55,.09)],'Biel')
    for a in (-1,1):
        f = Układ(q,0,0,0,0. if a < 0 else pi)
        for i in range(7):
            u = -.87+.27*i
            if i in (1,3,6) and a < 0:
                quad(f,u,-B-.004,.08,.2,.36,'Szyld granat')
                for e in (-.05,.05):
                    quad(f,u+e,-B-.009,.1,.08,.32,'honey')
            else:
                quad(f,u,-B-.002,.255,.245,.2,('honey','smoke','honey','cool')[(i+(a > 0))%4])
    f = Układ(q,0,0,0,pi/2)
    f.face([(-.19,-L+.0,.2),(.19,-L+.0,.2),(.18,-L+.034,.44),(-.18,-L+.034,.44)],'smoke')
    f.block(0,-L+.025,.485,.3,.02,.05,'Guma')
    f = Układ(q,0,0,0,-pi/2)
    f.face([(-.18,L*-1.-.004,.2),(.18,L*-1.-.004,.2),(.17,L*-1.+.02,.43),(-.17,L*-1.+.02,.43)],'smoke')
    for v in (-.17,.17):
        q.block(L+.002,v,.14,.012,.07,.04,'Klosz')
        q.block(-L-.002,v,.16,.012,.05,.06,'Światło czerwone')
    for u in (-.62,.68):
        for v in (-.215,.215):
            q.tube((u,v-.022,.078),(u,v+.022,.078),.078,'Guma',n=9)
            q.tube((u,v-.024,.078),(u,v+.024,.078),.035,'Stal',n=6)
    q.block(-.3,0,.57,.6,.3,.05,'Pociąg szary')


ruch, p = Random(1995), city_parts()
def kolumna(s, t, kier, od, do, krok, omiń=()):
    """Cars in one lane from od to do along its running measure."""
    a = od
    while a < do:
        if not any(e < a < g for e,g in omiń):
            auto(p,a if kier in (pi/2,-pi/2) else s,t if kier in (pi/2,-pi/2) else a,kier,ruch.choice(LAKIERY))
        a += ruch.uniform(*krok)
kolumna(0,2.78,pi/2,-28.,24.,(2.4,5.4),((-2.,3.4),(12.6,17.),(-9.5,-5.8)))
kolumna(0,2.02,-pi/2,-27.,14.,(2.6,6.2),((-1.6,3.2),(4.2,7.6)))
kolumna(0,-1.82,pi/2,16.6,56.,(3.2,6.6),((24.6,28.),))
kolumna(0,-2.48,-pi/2,3.4,56.,(3.2,6.6),((12.6,17.),(24.6,28.),(33.8,37.6)))
kolumna(.84,0,0.,-26.,28.,(2.5,5.6),((-3.6,4.2),(8.4,12.)))
kolumna(1.62,0,pi,-26.,28.,(2.5,5.6),((-3.6,4.2),(-10.4,-7.)))
kolumna(-15.74,0,0.,-20.,16.,(2.6,5.4),((-3.2,4.),(-7.4,-3.6)))
kolumna(-14.96,0,pi,-20.,16.,(2.4,4.8),((-3.2,4.),))
kolumna(25.76,0,0.,.4,26.,(2.4,5.),((5.4,9.),))
kolumna(26.52,0,pi,.4,26.,(2.4,5.),((9.6,13.),))
for s,t,k in ((17.3,-1.,pi/2),(17.3,-.2,pi/2),(17.3,.6,pi/2),(17.35,2.2,pi/2),(17.3,3.,pi/2),(31.,-4.6,.1),(31.6,-13.7,.15),(28.,-5.6,pi/2),(28.,-6.2,pi/2),(28.,-7.5,pi/2),(28.,-8.1,-pi/2),(28.,-9.4,pi/2)):
    auto(p,s,t,k,ruch.choice(LAKIERY))
p.draw('Samochody',0,0,0)
p = city_parts()
autobus(p,5.9,2.02,-pi/2)
autobus(p,-7.6,2.78,pi/2)
autobus(p,25.76,7.2,0.)
autobus(p,35.7,-2.48,-pi/2)
autobus(p,1.62,-8.7,pi)
p.draw('Autobusy',0,0,0)


group('23  •  Targ, kawiarnie i park')


def stragan(p, s, t, a, m, towar, k=1.):
    """A market stall with a striped canopy over crates of fruit, flowers or cheese."""
    x, d = ul(s,t)
    q = Układ(p,x,d,teren(x,d),OŚ+a,k)
    for u in (-.5,.5):
        for v,h in ((-.3,.6),(.3,.7)):
            q.block(u,v,h/2,.03,.03,h,'Drewno')
    q.block(0,-.12,.15,1.,.34,.28,'Drewno')
    q.block(0,-.2,.3,1.08,.42,.03,'Biel')
    for i in range(5):
        u = -.42+.21*i
        q.add([(u+e,-.2+f,z+g) for z in (.31,.37) for e,f,g in ((-.092,-.18,0),(.092,-.18,0),(.092,.17,.05),(-.092,.17,.05))],((4,5,6,7),(0,1,5,4),(1,2,6,5),(3,0,4,7)),towar[i%len(towar)])
    n = 8
    for i in range(n):
        a, b = -.6+1.2*i/n, -.6+1.2*(i+1)/n
        c = m if i%2 else 'Płótno'
        q.face([(a,-.52,.56),(b,-.52,.56),(b,.0,.8),(a,.0,.8)],c)
        q.face([(a,.0,.8),(b,.0,.8),(b,.42,.64),(a,.42,.64)],c)
        q.face([(a,-.52,.49),(b,-.52,.49),(b,-.52,.56),(a,-.52,.56)],c)
    for e in (-.6,.6):
        q.face([(e,-.52,.56),(e,.42,.64),(e,.0,.8)],m)


def parasol(p, x, d, m, k=1., krzesła=4):
    """A café table below a parasol."""
    z = teren(x,d)
    q = Układ(p,x,d,z,ruch.uniform(0.,1.),k)
    q.vertical(0,0,0,.72,.014,'Biel',n=5)
    R, n = .4, 8
    for i in range(n):
        a, b = 2*pi*i/n, 2*pi*(i+1)/n
        c = m if i%2 else 'Płótno'
        q.face([(R*cos(a),R*sin(a),.58),(R*cos(b),R*sin(b),.58),(0,0,.76)],c)
        q.face([(R*cos(a),R*sin(a),.52),(R*cos(b),R*sin(b),.52),(R*cos(b),R*sin(b),.58),(R*cos(a),R*sin(a),.58)],c)
    lathe(q,0,0,[(.2,.13),(.225,.13)],'Biel',8)
    for i in range(krzesła):
        a = pi/4+2*pi*i/krzesła
        f = Układ(q,.24*cos(a),.24*sin(a),0,a-pi/2)
        f.block(0,0,.12,.1,.1,.02,'Drewno')
        f.block(0,.045,.19,.1,.016,.13,'Drewno')
        f.block(0,0,.055,.08,.08,.11,'Żelazo')


def ławka(p, s, t, a):
    x, d = ul(s,t)
    q = Układ(p,x,d,teren(x,d)+.01,OŚ+a)
    q.block(0,0,.1,.5,.13,.025,'Drewno')
    q.block(0,.07,.18,.5,.02,.1,'Drewno')
    for u in (-.2,.2):
        q.block(u,.01,.05,.025,.12,.1,'Żelazo')


TOWARY = ('d8452f','e79a3a','7fa33f'), ('f0c24a','b8322c','8fb04a'), ('c65b8a','f2e3ea','e8b13c'), ('b98a52','e8d29a','8d5f3a'), ('8a3d55','6f9a3c','e06b3a')
p = city_parts()
targ = [(20.9,3.7,.0),(20.8,5.35,.03),(20.9,7.,-.03),(20.8,9.9,.02),(20.9,11.55,-.02),(20.8,13.2,.03),(23.7,3.1,.02),(23.6,4.75,-.02),(23.7,6.4,.03),(23.6,10.,-.03),(23.7,11.65,.02),(23.6,13.3,0.)]
for i,(s,t,a) in enumerate(targ):
    stragan(p,s,t,a,('Czerwień','Zieleń','Żółcień','Błękit')[(i*3+i//6)%4],TOWARY[i%5],1.08)
p.draw('Stragany',0,0,0)
p = city_parts()
stoliki = [(28.75+.86*(i%2)+ruch.uniform(-.08,.08),t) for i,t in enumerate((2.7,3.35,4.,4.65,5.3,5.95,10.1,10.75,11.4,12.05,12.7,13.35,14.))]
stoliki = [(s-.55,t) for s,t in stoliki]
for i,(s,t) in enumerate(stoliki):
    parasol(p,*ul(s,t),('Czerwień','Czerwień','Zieleń')[i//6] if i < 12 else 'Zieleń')
for i,t in enumerate((15.6,16.7,17.9,19.,24.6,25.7)):
    parasol(p,*ul(28.55-.1*(i%2),t),('Żółcień','Błękit','Czerwień')[i//2],.92)
for s,t,m in ((-12.9,-4.2,'Zieleń'),(-11.95,-4.1,'Zieleń'),(-11.,-4.2,'Zieleń'),(-10.05,-4.1,'Zieleń'),(2.32,5.,'Czerwień'),(2.3,6.,'Czerwień'),(41.2,-.4,'Żółcień'),(40.4,-.75,'Żółcień')):
    parasol(p,*ul(s,t),m,.86,3)
p.draw('Kawiarnie',0,0,0)
p = city_parts()
FONTANNA = 36.3,.5
fontanna(p,*ul(*FONTANNA),0.,1.02)
p.draw('Fontanna',0,0,0)

# The park at the lower edge: gravel paths, a round bed with a figure and a bandstand.
RONDO, ALTANA = (-19.5,-6.3), (-19.7,-11.6)


def ścieżka(punkty, w=.34, z=.013):
    """A ribbon over the lawn through places of the street, rounded at its bends."""
    P = [punkty[0]]
    for a,b in zip(punkty,punkty[1:]):
        P += [tuple(e+(g-e)*q for e,g in zip(a,b)) for q in (.2,.4,.6,.8)]+[b]
    for _ in range(2):
        P = [P[0]]+[tuple((a+2*b+c)/4 for a,b,c in zip(e,f,g)) for e,f,g in zip(P,P[1:],P[2:])]+[P[-1]]
    lewa, prawa = [], []
    for i,(s,t) in enumerate(P):
        a, b = P[max(0,i-1)], P[min(len(P)-1,i+1)]
        l = hypot(b[0]-a[0],b[1]-a[1])
        e, f = (b[1]-a[1])/l*w, -(b[0]-a[0])/l*w
        lewa.append((s+e,t+f)); prawa.append((s-e,t-f))
    return lewa, prawa, z


vs, fs = [], []
wstęgi = []
def pas_ziemi(lewa, prawa, z):
    k = len(vs)
    z = .012+.0045*(len(wstęgi)%8)
    wstęgi.append(k)
    for a,b in zip(lewa,prawa):
        for s,t in (a,b):
            x, d = ul(s,t)
            vs.append(xyz(x,d,teren(x,d)+z))
    fs.extend((k+2*i,k+2*i+1,k+2*i+3,k+2*i+2) for i in range(len(lewa)-1))
def pierścień(s, t, r0, r1, z=.017, n=28):
    pas_ziemi([(s+r0*sin(2*pi*i/n),t+r0*cos(2*pi*i/n)) for i in range(n+1)],[(s+r1*sin(2*pi*i/n),t+r1*cos(2*pi*i/n)) for i in range(n+1)],z)
s, t = RONDO
pierścień(s,t,1.12,1.72)
for droga in (((s+1.4,t+.6),(-17.4,-4.4),(-16.6,-4.1)),((s-1.3,t+.8),(-21.9,-4.4),(-23.4,-3.),(-26.,-2.4)),((s+.1,t-1.6),(-19.7,-9.),(-19.7,-10.6)),((s-1.5,t-.4),(-22.4,-7.6),(-25.4,-9.6),(-30.,-10.)),
              ((-19.7,-12.6),(-19.,-15.),(-17.6,-16.6),(-16.6,-17.)),((-20.6,-11.9),(-23.4,-13.4),(-25.4,-13.),(-25.4,-9.7))):
    pas_ziemi(*ścieżka(droga))
pierścień(*ALTANA,.02,1.05,.015,22)
for droga in (((16.4,-6.),(19.6,-5.4),(22.4,-6.4),(25.4,-6.)),((20.6,-3.3),(20.,-5.6),(20.9,-8.5)),((16.4,18.4),(19.8,18.8),(22.,19.6),(24.6,20.4)),((21.2,15.5),(21.4,18.),(20.4,22.),(20.8,27.)),
              ((-17.,7.),(-20.4,7.6),(-24.,7.),(-31.,8.)),((-20.6,7.6),(-20.,11.),(-20.8,15.),(-20.,20.))):
    pas_ziemi(*ścieżka(droga,.27))
mesh('Wheel tracks',vs,fs,'Żwir')
p = city_parts()
q = przy(p,*RONDO,teren(*ul(*RONDO)))
lathe(q,0,0,[(0,1.06),(.07,1.06),(.07,.98)],'Piaskowiec',24)
lathe(q,0,0,[(.03,.36),(.1,.36),(.12,.28),(.46,.24),(.5,.3),(.55,.28)],'Piaskowiec',10)
postać(q,0,0,.54,.72,'Miedź ciemna',-1)
q = przy(p,*ALTANA,teren(*ul(*ALTANA)))
lathe(q,0,0,[(0,.92),(.12,.92),(.14,.86)],'Piaskowiec',8)
q.face([(.86*cos(pi*i/4),.86*sin(pi*i/4),.148) for i in range(8)],'Drewno')
for i in range(8):
    a = pi*i/4
    q.vertical(.8*cos(a),.8*sin(a),.14,1.02,.03,'Biel',n=6)
    b = a+pi/4
    if i != 5:
        for z in (.2,.36):
            q.tube((.8*cos(a),.8*sin(a),z),(.8*cos(b),.8*sin(b),z),.014,'Biel',n=4)
    q.tube((.8*cos(a),.8*sin(a),1.),(.8*cos(b),.8*sin(b),1.),.03,'Biel',n=4)
lathe(q,0,0,[(1.02,.98),(1.06,.98),(1.24,.6),(1.42,.32),(1.5,.24),(1.62,.24),(1.66,.32),(1.86,.08),(2.0,.012)],'Miedź',8)
for s,t,a in ((-18.4,-8.6,.2),(-20.6,-9.6,pi+.1),(-17.35,-7.4,0.),(-17.5,-13.8,0.),(-9.4,-2.3,pi/2),(-5.4,-2.3,pi/2),(5.2,.62,-pi/2),(7.6,-.62,pi/2),(9.8,.62,-pi/2),(12.1,-.62,pi/2),(23.6,-5.3,0.),(24.4,-7.4,0.),(37.9,-.85,pi/2),(35.,-.85,pi/2),(38.2,1.75,-pi/2),(22.8,18.,0.)):
    ławka(p,s,t,a)
# A bus stop, two poster columns and kiosks.
def wiata(p, s, t, a):
    q = przy(p,s,t,teren(*ul(s,t)),a)
    q.block(0,.1,.56,1.1,.42,.035,'Biel')
    for u in (-.5,.5):
        q.vertical(u,.26,0,.55,.016,'Stal',n=5)
        q.vertical(u,-.05,0,.55,.012,'Stal',n=5)
    quad(q,0,.27,.1,1.,.4,'cool')
    q.block(0,.18,.12,.8,.12,.03,'Drewno')
def słup(p, s, t):
    q = przy(p,s,t,teren(*ul(s,t)))
    lathe(q,0,0,[(0,.17),(.06,.17),(.07,.14),(.62,.14)],'Szyld zielony',12)
    for i in range(7):
        a = 2*pi*i/7
        f = Układ(q,0,0,0,a)
        quad(f,0,-.146,.16+.05*(i%2),.1,.3,('Tynk kremowy','Czerwień','Żółcień','Błękit','Tynk biały','Zieleń','Tynk ochra')[i])
    lathe(q,0,0,[(.62,.18),(.67,.18),(.76,.1),(.8,.03),(.9,.008)],'Szyld zielony',12)
def kiosk(p, s, t, a, m):
    q = przy(p,s,t,teren(*ul(s,t)),a)
    lathe(q,0,0,[(0,.34),(.5,.34)],m,8,pi/8)
    for i in range(8):
        f = Układ(q,0,0,0,i*pi/4)
        quad(f,0,-.322,.2,.2,.22,'honey')
    lathe(q,0,0,[(.5,.46),(.55,.46),(.72,.14),(.76,.08),(.92,.01)],'Miedź',8,pi/8)
wiata(p,25.1,6.6,pi)
wiata(p,3.6,3.5,-pi/2)
wiata(p,34.2,-3.05,pi/2)
słup(p,14.05,3.5)
słup(p,24.6,-.95)
słup(p,-13.7,-2.1)
kiosk(p,18.6,5.,0.,'Szyld zielony')
kiosk(p,27.9,.4,0.,'Szyld bordo')
p.draw('Park i przystanki',0,0,0)
# Allotments in the lower right corner: beds, sheds and a hedge.
p, działki = city_parts(), Random(12)
for i in range(4):
    for j in range(2):
        s, t = -18.9-4.2*j, 9.6+3.7*i
        q = przy(p,s,t,.0)
        q.block(.9,.6,.28,.95,.8,.6,działki.choice(('Drewno','Zieleń','Biel','Tynk ochra')))
        połacie(Układ(q,.9,.6,0),.95,.8,[(.6,-.06),(.64,-.06),(.92,.38)],działki.choice(('Dachówka','Blacha brązowa','Dachówka stara')),'Drewno',(False,False))
        quad(q,.8,.19,.02,.22,.44,'Drzwi zielone')
        quad(q,1.12,.19,.24,.2,.18,'honey')
        for k in range(4):
            q.block(-.75+.38*k,-.75,.03,.26,1.1,.07,'Ziemia')
p.draw('Ogródki działkowe',0,0,0)


# --- Trees ----------------------------------------------------------------------------------------------------------------
group('25  •  Drzewa i kwiaty')
crowns = Batch([foliage('Liście '+h,h) for h in ('2f4a2b','42642f','587d38','77963f','97aa4d','24382b','33502f','3d5a3a','b8b04e','6d7f3a')])
twigs, las = city_parts(), Random(45)


def krzew(p, r, h, shade, n, leaf=1.):
    """A tuft of leaves around the end of a branch."""
    for j in range(n):
        a, u = 2.4*j+las.uniform(-.4,.4), las.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*las.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],las.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(tip,las.uniform(.35,1.05))
            e = q+(out*.3+side*las.choice((-.42,.42))+up*las.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*las.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],las.choice(shade[1:] if u > -.1 else shade[:2]))


def drzewo(x, d, z, h, spread=1., shade=(0,1,2,3,4), sprigs=22, n=8):
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.42*h),.027*h,'Bark',.015*h,5)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+las.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            twigs.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,3)
        k = h*las.uniform(.16,.2)*(18/sprigs)**.36
        krzew(xyz(*c),k*spread,k,shade,n)
    span.finish()


def świerk(x, d, z, h, spread=1.):
    """A dark spruce in tiers."""
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.9*h),.02*h,'Bark',.006*h,5)
    for j in range(9):
        t = j/9
        r, y = spread*h*.24*(1-t)**.85+.015*h, z+h*(.14+.8*t)
        for i in range(max(5,round(11*(1-t)+3))):
            a = 2.4*i+j*.9+las.uniform(-.2,.2)
            tip = xyz(x+r*cos(a),d+r*sin(a),y-.09*h*(1-t))
            base, side = xyz(x,d,y+.05*h), xyz(-sin(a),cos(a),0)*r*.3
            mid = base.lerp(tip,.6)+up*.012*h
            crowns.face([base,mid-side,tip,mid+side],las.choice((5,5,0,6)))
            crowns.face([base,mid-side*.6-up*.05*h,tip-up*.035*h,mid+side*.6-up*.05*h],las.choice((5,0,6)))
    span.finish()


def rdzeń(x, d, z, r, h, rz=5):
    """The dark inside of a shrub, so that the ground does not show between its leaves."""
    dół, góra = ([xyz(x+q*r*cos(pi*i/3),d+q*r*sin(pi*i/3),z+w) for i in range(6)] for q,w in ((.8,0.),(.66,.72*h)))
    szczyt = xyz(x,d,z+h)
    for i in range(6):
        j = (i+1)%6
        crowns.face([dół[i],dół[j],góra[j],góra[i]],rz)
        crowns.face([góra[i],góra[j],szczyt],rz if i%2 else 6)


def żywopłot(a, b, h=.26, krok=.3):
    """A clipped hedge between two places of the street."""
    n = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/krok))
    for i in range(n):
        s, t = (a[j]+(b[j]-a[j])*(i+.5)/n for j in (0,1))
        x, d = ul(s,t)
        span = TreeSpan(x,d,teren(x,d),crowns)
        rdzeń(x,d,teren(x,d),.72*krok,.86*h)
        krzew(xyz(x,d,teren(x,d)+.5*h),.66*krok,.52*h,(0,1,1,2),11,.7)
        span.finish()


LIPA, KASZTAN, KLON, BRZOZA = (1,2,3,3,4), (5,0,1,2,2), (0,1,2,3,4), (2,3,4,8,4)
def sadź(s, t, h, spread=1.1, shade=KLON, sprigs=20, n=8, z=None):
    x, d = ul(s,t)
    if abs(x) < lens.reach(d)+1.2:
        drzewo(x,d,teren(x,d) if z is None else z,h*las.uniform(.94,1.06),spread,shade,sprigs,n)
for i,s in enumerate((3.9,6.1,8.3,10.5,12.7)):              # the green strip in the middle of the street
    sadź(s,.92*(-1)**i,1.5,1.05,LIPA)
for s,t,h,g in ((-23.6,-3.6,1.75,LIPA),(-24.2,-6.6,1.9,KASZTAN),(-23.4,-9.4,1.6,BRZOZA),(-24.4,-12.,1.95,KLON),(-23.2,-15.4,1.9,KASZTAN),(-21.6,-14.2,1.5,LIPA),(-27.4,-4.8,2.,KLON),(-27.8,-8.2,2.1,LIPA),(-27.,-12.,2.1,KASZTAN),
                (-28.6,-15.6,2.2,KLON),(-22.,-18.,1.9,KLON),(-19.4,-17.6,1.7,KASZTAN),(-25.6,-19.,2.1,LIPA)):
    sadź(s,t,h,1.15,g,26,8)                                  # the park
for s,t,h,g in ((-21.6,5.2,1.7,KLON),(-26.2,5.,1.9,LIPA),(-20.8,22.4,1.8,KLON),(-26.6,12.,1.7,BRZOZA),(-27.,17.,1.8,KASZTAN),(-17.6,5.4,1.2,LIPA)):
    sadź(s,t,h,1.1,g)
for s,t,h,g in ((-19.4,18.4,1.2,BRZOZA),(-22.6,13.2,1.1,LIPA),(-22.8,17.2,1.15,KLON),(-18.6,12.9,1.05,LIPA),(-25.4,8.9,1.5,KASZTAN),(-24.6,20.6,1.4,LIPA),(-30.,10.4,2.,KLON),(-30.4,15.,2.1,LIPA),(-30.6,5.6,2.1,KASZTAN),
                (-29.4,-1.95,1.3,BRZOZA),(-30.6,-8.2,2.2,KLON),(-31.,-13.6,2.2,LIPA),(-22.4,-20.4,1.9,LIPA),(-26.4,-22.,2.1,KLON),(-18.6,-21.6,1.6,BRZOZA)):
    sadź(s,t,h,1.1,g,18)
for s,t,h,g in ((-3.2,-6.4,1.25,LIPA),(-2.6,-11.2,1.3,KLON),(-3.6,-15.4,1.3,KASZTAN),(-6.4,4.9,1.35,KLON),(-3.2,4.7,1.15,LIPA),(-8.8,5.2,1.2,BRZOZA),(-3.,8.6,1.2,KLON),(-3.4,13.2,1.25,LIPA),(-2.8,17.8,1.3,KASZTAN)):
    sadź(s,t,h,1.05,g,18)                                    # yards behind the front rows
for i,s in enumerate((-12.6,-10.2,-7.8,-5.4,-3.)):
    sadź(s,-2.98,1.12,.95,LIPA,16,7)                          # the promenade beside the cutting
for s,t,h,g in ((9.6,5.1,1.5,KLON),(12.6,4.7,1.4,LIPA),(10.,9.,1.7,KASZTAN),(11.4,13.,1.8,LIPA),(10.,17.6,1.7,KLON),(9.4,-5.,1.6,LIPA),(12.4,-4.4,1.5,KLON),(10.6,-9.2,1.8,KASZTAN),(11.6,-13.8,1.8,LIPA),(11.,-18.,1.8,KLON),
                (18.6,-4.4,1.55,LIPA),(19.6,-7.4,1.7,KASZTAN),(22.6,-4.2,1.5,LIPA),(23.,-7.9,1.6,KLON),(17.4,-6.8,1.5,LIPA),(18.8,-14.6,1.8,KLON),(20.6,-17.4,1.9,KASZTAN),(23.4,-15.,1.7,LIPA),(24.6,-18.6,1.8,KLON),(17.8,-20.6,1.9,LIPA),
                (18.2,16.4,1.6,LIPA),(19.,21.4,1.7,KASZTAN),(18.4,25.6,1.7,KLON),(22.6,16.4,1.45,LIPA),(22.4,25.6,1.5,LIPA),(20.8,23.6,1.5,KLON)):
    sadź(s,t,h,1.12,g,20)
for s,t,h,g in ((33.7,16.4,1.35,KLON),(33.4,19.4,1.2,LIPA),(33.9,22.2,1.4,KASZTAN),(33.5,26.,1.3,KLON),(39.1,17.4,1.5,KLON),(39.3,21.,1.2,LIPA),(39.,25.2,1.3,KASZTAN),(44.2,20.4,1.3,KLON),(44.,25.2,1.2,LIPA),(49.2,17.,1.2,KLON),(49.,22.,1.2,LIPA),
                (38.2,-5.2,1.3,LIPA),(37.9,-9.6,1.4,KLON),(38.3,-14.6,1.4,KASZTAN),(44.4,-6.,1.25,LIPA),(44.2,-11.,1.3,KLON),(50.6,-5.,1.2,KASZTAN),(50.4,-10.,1.2,LIPA),(50.6,-15.4,1.2,KLON),(32.2,-6.35,1.1,LIPA),(32.4,-13.1,1.2,LIPA)):
    sadź(s,t,h,1.05,g,15,7)
for s in (44.6,47.6,50.6,53.6):                               # along the street that runs on past the theatre
    sadź(s,-1.02,1.15,.95,LIPA,14,7)
for u,v,h,g in ((-4.75,-2.55,1.,KLON),(5.75,-2.7,1.15,KASZTAN),(5.55,1.6,1.7,KLON),(5.85,3.4,2.,KASZTAN),(5.4,5.2,2.1,LIPA),(-4.9,6.6,1.3,KLON)):
    x, d = ul(ZS+v,ZT+u)
    drzewo(x,d,zbocze(u,v)-.02,h,1.1,g,20,8)                  # on the castle hill
for s,t,h in ((43.6,4.7,2.5),(45.4,5.6,2.7),(47.2,4.8,2.4),(46.8,6.8,2.7)):
    sadź(s,t,h,1.1,KASZTAN,22)
for s,t,h in ((-20.9,-16.2,1.9),(-26.4,-6.4,2.3),(-22.2,24.6,2.1),(19.8,-19.,2.1),(20.2,27.4,2.),(45.8,3.9,2.3)):
    x, d = ul(s,t)
    świerk(x,d,teren(x,d),h)
for i in range(26):                                           # shrubs on the castle lawns and ivy over the cutting
    u, v = las.choice((-1,1))*las.uniform(1.5,5.), las.uniform(-3.05,-1.35)
    if u > LEWY+.6:
        x, d = ul(ZS+v,ZT+u)
        r = las.uniform(.12,.21)
        span = TreeSpan(x,d,zbocze(u,v),crowns)
        rdzeń(x,d,zbocze(u,v)-.03,r,1.4*r)
        krzew(xyz(x,d,zbocze(u,v)+.6*r),1.1*r,.95*r,las.choice(((0,1,2,3),(6,0,1,2),(1,2,3,4))),13,.7)
        span.finish()
for s,t in ((-18.1,-3.5),(-18.6,-9.9),(-21.6,-8.7),(-22.8,-5.9),(-18.,-12.4),(-21.4,-3.1),(-17.8,-7.),(-24.6,-3.9),(-22.6,-11.4),(-20.6,-14.2),(-18.4,-18.8),(-24.,-17.),(-18.2,6.2),(-23.,5.8),(-19.2,8.6),(-28.,8.9),(-21.8,10.6),(-26.2,14.6),(-19.8,16.4),
            (18.2,18.),(22.8,18.2),(19.6,24.),(17.2,-5.4),(21.4,-4.6),(23.6,-6.6),(20.4,-15.6),(18.2,-16.4),(23.6,-17.4)):
    for o in range(2):                                        # rounded shrubs on the lawns
        x, d = ul(s+las.uniform(-.3,.3),t+las.uniform(-.4,.4))
        r = las.uniform(.17,.3)
        span = TreeSpan(x,d,teren(x,d),crowns)
        rdzeń(x,d,teren(x,d)-.02,r,1.35*r)
        krzew(xyz(x,d,teren(x,d)+.6*r),1.1*r,.95*r,las.choice(((0,1,2,3),(6,0,1,2),(2,3,4,8))),14,.7)
        span.finish()
for i in range(34):
    s, a = -28.+.82*i+las.uniform(-.3,.3), -1 if i%3 else 1
    x, d = ul(s,a*(WYKOP+.02))
    z = las.uniform(-.55,-.12)
    span = TreeSpan(x,d,z,crowns)
    krzew(xyz(x,d,z),.17,las.uniform(.18,.4),(5,0,1,2),7)
    span.finish()
donice = [(32.2,t) for t in (-12.,-11.2,-10.4,-8.6,-7.8,-7.)]+[(41.2,.55),(41.2,3.55),(28.9,7.2),(28.9,9.4)]
for s,t in donice:                                            # clipped trees in stone tubs
    x, d = ul(s,t)
    drzewo(x,d,teren(x,d)+.2,.72,1.25,(5,0,1,2),9,8)
żywopłot((-17.,-8.4),(-17.,-16.4))
żywopłot((-17.,3.95),(-17.,16.),.3)
żywopłot((23.9,-3.6),(16.9,-3.6))
żywopłot((25.,15.9),(25.,18.9))
żywopłot((-13.6,-3.42),(-1.4,-3.42),.24)
twigs.draw('Crown clusters • branches',0,0,0)
crowns.flush('Crown clusters')['breeze'] = .3

blumen, strauss = Batch([foliage('Kwiat '+h,h) for h in ('c8344a','e2657c','f3e6ea','e0a02f','4f7a3a','62883f','8a5aa6','d9542f')]), Random(4)


def kwiaty(x, d, z, r, n, tony, rozrzut=1.):
    for j in range(n):
        a, o = 2.4*j+strauss.uniform(-.5,.5), r*sqrt((j+.5)/n)
        c = xyz(x+o*cos(a),d+o*sin(a),z+strauss.uniform(.01,.05))
        k = strauss.uniform(.026,.045)*rozrzut
        e, f = xyz(cos(a),sin(a),.35)*k, xyz(-sin(a),cos(a),.1)*k
        blumen.face([c-e,c-f*.8,c+e,c+f*.8],strauss.choice(tony) if j%3 else strauss.choice((4,5)))


def wieniec(s, t, r, tony, n=26, z=.05, szer=.14, na=11):
    for i in range(n):
        x, d = ul(s+r*sin(2*pi*i/n),t+r*cos(2*pi*i/n))
        kwiaty(x,d,teren(x,d)+z,szer,na,tony,1.25)


for (x,d,z),f,w in skrzynki:
    tony = strauss.choice(((0,0,1),(1,2),(0,2),(3,0),(6,2)))
    c, s = cos(f.turn), sin(f.turn)
    for i in range(3):
        o = (i-1)*.36*w
        kwiaty(x+o*c,d+o*s,z,.07,9,tony)
s, t = RONDO
wieniec(s,t,.86,(0,0,7),24,.07)
wieniec(s,t,.62,(2,2,1),18,.08)
wieniec(s,t,.42,(3,3,0),12,.09)
KLOMB = 24.2,-11.
for r,tony,n in ((.98,(3,3,7),28),(.68,(2,2,6),20),(.36,(0,0,1),11)):
    wieniec(*KLOMB,r,tony,n,.07,.16,11)
KWIETNIK = 20.6,.9                                            # the round bed on the square below the castle
for r,tony,n in ((1.42,(0,0,7),40),(1.12,(2,2,1),32),(.82,(6,6,2),24),(.52,(3,3,7),16),(.22,(0,1),8)):
    wieniec(*KWIETNIK,r,tony,n,.07,.17,12)
for u,v,l,tony in ((-3.1,-1.55,2.3,(0,2)),(3.4,-1.55,3.,(0,2)),(-3.2,-3.05,2.6,(1,3)),(3.6,-3.05,3.2,(1,3))):
    for i in range(round(l/.2)):                              # ribbons of flowers on the castle lawns
        a = u+l*((i+.5)/round(l/.2)-.5)
        x, d = ul(ZS+v,ZT+a)
        kwiaty(x,d,zbocze(a,v)+.03,.12,8,tony,1.15)
for s,t,l,tony in ((4.8,-.75,1.6,(0,2)),(7.2,.75,1.6,(3,7)),(9.4,-.75,1.6,(1,2)),(11.6,.75,1.6,(0,3)),(33.4,.4,1.2,(0,2)),(39.2,.4,1.2,(3,1)),(24.6,-5.6,2.4,(0,3)),(31.4,-9.5,3.2,(0,2)),(-17.35,-11.4,2.6,(3,7)),(-11.4,-2.62,1.4,(0,2)),(-6.6,-2.62,1.4,(1,3)),(-18.2,-10.2,1.6,(0,2)),(-20.9,-8.6,1.4,(3,1)),(-17.6,-15.,2.2,(1,2)),(-22.4,-9.6,1.6,(0,3)),
                     (-18.4,10.4,2.,(0,3)),(-22.8,9.6,1.6,(1,2)),(-23.,14.8,2.,(3,7)),(-19.3,14.6,1.4,(6,2)),(21.6,17.3,1.4,(0,2)),(23.4,22.4,2.,(1,3))):
    wzdłuż = -14. < s < 14. or 33. < s < 40.
    for i in range(round(l/.18)):
        e = l*((i+.5)/round(l/.18)-.5)
        x, d = ul(s+e,t) if wzdłuż else ul(s,t+e)
        kwiaty(x,d,teren(x,d)+.05,.13,9,tony,1.2)
blumen.flush('Kwietniki • geraniums')
p = city_parts()
q = przy(p,*KWIETNIK)
lathe(q,0,0,[(0,1.66),(.08,1.66),(.08,1.56),(.05,1.54)],'Piaskowiec',30)
q.face([(1.55*cos(2*pi*i/30),1.55*sin(2*pi*i/30),.045) for i in range(30)],'Trawnik')
q = przy(p,*KLOMB)
lathe(q,0,0,[(0,1.2),(.08,1.2),(.08,1.12),(.05,1.1)],'Piaskowiec',24)
q.face([(1.11*cos(2*pi*i/24),1.11*sin(2*pi*i/24),.045) for i in range(24)],'Trawnik')
for s,t in donice:
    lathe(przy(p,s,t,teren(*ul(s,t))),0,0,[(0,.13),(.2,.17),(.22,.19),(.25,.19),(.25,.15)],'Piaskowiec',8)
for s,t,l in ((33.4,.4,1.3),(39.2,.4,1.3)):
    przy(p,s,t).block(0,0,.03,.36,l,.07,'Piaskowiec')
przy(p,31.4,-9.5).block(0,0,.03,3.4,.36,.07,'Piaskowiec')
p.draw('Rabaty',0,0,0)


# --- People and flags --------------------------------------------------------------------------------------------------------
group('26  •  Ludzie i flagi')
stroje = ['c65d4c','3f5f86','efe7d8','6f8a5a','d9a441','7a4d6b','2f3d4c','a9c0cf','b98a63','f0c9c0']
ludzie, grupy = Random(77), []


def stań(s, t, n, z=None):
    x, d = ul(s,t)
    if abs(x) < lens.reach(d)+.5:
        grupy.append((x,d,(teren(x,d) if z is None else z)+.01,n))


for s0,s1,t0,t1,ile in ((17.6,25.,-1.2,15.,58),(27.1,29.,-1.,14.6,26),(30.6,41.,-1.2,1.6,16),(27.2,28.4,15.,28.,14),(17.,31.,-13.2,-8.8,14),(27.4,31.,-6.6,-3.6,4)):
    for _ in range(ile):
        s, t = ludzie.uniform(s0,s1), ludzie.uniform(t0,t1)
        if hypot(s-KWIETNIK[0],t-KWIETNIK[1]) > 1.9 and hypot(s-KLOMB[0],t-KLOMB[1]) > 1.5 and hypot(s-FONTANNA[0],t-FONTANNA[1]) > 1.3 and all(abs(s-a) > .62 or abs(t-b) > .74 for a,b,_ in targ) and all(hypot(s-a,t-b) > .5 for a,b in stoliki):
            stań(s,t,ludzie.choice((1,2,2,3)))
for t in (2.2,2.35):
    for i in range(9):
        stań(t,-20.+1.9*i+ludzie.uniform(-.5,.5) if t < 2.3 else 4.2+2.1*i+ludzie.uniform(-.5,.5),ludzie.choice((1,2,2)))
for i in range(12):
    stań(-14.3,-14.6+.95*i+ludzie.uniform(-.3,.3),ludzie.choice((1,2,2)))
    stań(-14.3,4.2+1.2*i+ludzie.uniform(-.3,.3),ludzie.choice((1,2)))
    stań(3.+.95*i,3.5+ludzie.uniform(-.1,.1),ludzie.choice((1,1,2)))
    stań(3.+.95*i,-3.05+ludzie.uniform(-.1,.1),ludzie.choice((1,1,2)))
    stań(-26.+2.1*i,3.5+ludzie.uniform(-.12,.12),ludzie.choice((1,2)))
    stań(3.2+.86*i,ludzie.uniform(-.2,.2),ludzie.choice((1,2)))
for s,t in ((-18.1,-5.2),(-19.6,-4.9),(-20.9,-6.9),(-19.5,-8.4),(-19.6,-9.8),(-18.5,-11.),(-17.8,-4.6),(-20.9,-12.2),(-21.9,-4.6),(-18.4,-15.6)):
    stań(s,t,ludzie.choice((1,2,2,3)))
for v,n in ((-6.7,3),(-5.5,2),(-4.75,1),(-3.75,2),(-2.7,2),(-1.7,1),(-.75,2)):
    u = ludzie.uniform(-.6,.6)
    z = TARAS*(v+6.4)/2.2 if v < -4.2 else TARAS if v < -3.3 else TARAS+(ZH-TARAS)*min(1.,(v+3.3)/2.15)
    stań(ZS+v,ZT+u,n,max(0.,z)+.05)
for u in (-4.6,-3.2,-2.1,2.4,3.6,4.9):
    stań(ZS-3.72,ZT+u,ludzie.choice((1,2)),TARAS)
strollers('Przechodnie',12,grupy,stroje,.3)
for name,(x,d,z),w,h in (('Flaga • zamek',zamek.point(-2.74,.62,blanki),1.,1.6),('Flaga • ratusz lewa',ul(31.7,-11.6)+(0.,),.62,1.7),('Flaga • ratusz prawa',ul(31.7,-7.5)+(0.,),.62,1.7)):
    p = city_parts()
    p.vertical(x,d,z-.1,z+h,.02,'Biel',.012,n=6)
    lathe(p,x,d,[(z+h-.02,.012),(z+h+.02,.03),(z+h+.06,.01)],'Złoto',6)
    p.draw(name+' • maszt',0,0,0)
    tricolour(name,x+.02,d,z+h-.04,w,['f4efe4','cf2e3a'],.2)


# --- Lamps ------------------------------------------------------------------------------------------------------------------
group('27  •  Światło')


def latarnia(p, s, t, h=.95, watt=0., tint='ffc27a', z=None):
    """A cast-iron lantern. Only some of them carry a real light."""
    x, d = ul(s,t)
    z = teren(x,d) if z is None else z
    if abs(x) > lens.reach(d)+1.:
        return
    q = Układ(p,x,d,z,0.,h)
    lathe(q,0,0,[(0,.05),(.05,.045),(.07,.022),(.72,.014),(.74,.03)],'Żelazo',6)
    lathe(q,0,0,[(.75,.045),(.92,.075)],'Klosz',6)
    lathe(q,0,0,[(.92,.09),(.98,.03),(1.03,.008)],'Żelazo',6)
    if watt:
        lamp(f'Latarnia {s:.1f} {t:.1f}',xyz(x,d,z+1.12*h),watt,.1,tint)


p = city_parts()
for i,s in enumerate((3.2,6.4,9.6,12.8)):
    latarnia(p,s,-3.12,1.,38. if i in (1,3) else 0.)
    latarnia(p,s+1.2,3.62,1.,38. if i in (0,2) else 0.)
for i,s in enumerate((-25.5,-21.4,-17.6,-12.2,-8.6,-5.,-1.6)):
    latarnia(p,s,3.62,1.,36. if i in (1,3,5) else 0.)
for i,t in enumerate((-17.,-13.2,-9.4,-5.6)):
    latarnia(p,-16.55,t,1.,36. if i in (1,3) else 0.)
for i,(s,t) in enumerate(((-18.2,-8.),(-21.2,-5.2),(-20.6,-10.),(-18.4,-13.6),(6.9,.38),(11.,-.38),(-11.4,-2.3),(-8.1,-2.3),(-4.2,-2.3),(-1.2,-2.5))):
    latarnia(p,s,t,.8,28. if i in (0,1,3,6,8) else 0.)
for i,(s,t) in enumerate(((18.2,-1.),(18.4,3.),(22.3,2.),(22.2,8.4),(22.3,14.6),(24.9,-1.),(27.2,1.6),(27.3,6.5),(27.3,9.6),(27.2,14.6),(31.,-1.1),(34.4,1.7),(38.6,-1.1),(41.,1.9),(27.3,19.),(27.3,23.6),(28.,-8.),(28.,-13.4),(24.8,-9.6),(18.,-9.4))):
    latarnia(p,s,t,1.,44. if i in (2,3,4,6,9,11,12,14,16,17) else 0.)
for i,s in enumerate((45.,49.,53.)):
    latarnia(p,s,-3.05,.85,9. if i < 2 else 0.)
p.draw('Latarnie',0,0,0)
for i,(u,v,b) in enumerate(((-3.4,-2.5,30.),(-1.55,-2.3,18.),(1.6,-2.3,20.),(3.4,-2.5,30.),(4.9,-2.2,14.))):
    lamp(f'Zamek {i}',xyz(*zamek.point(u,v,.12)),b,.3,'ffcf92',xyz(*zamek.point(u*.95,0,2.6)))
for i,v in enumerate((1.4,4.6)):
    lamp(f'Zamek bok {i}',xyz(*zamek.point(-6.,v,-.2)),15.,.3,'ffcf92',xyz(*zamek.point(-4.7,v,2.2)))
lamp('Zamek wieża',xyz(*zamek.point(-2.9,-1.5,3.3)),14.,.2,'ffd9a0',xyz(*zamek.point(-2.74,-.2,6.)))
lamp('Zamek portal',xyz(*zamek.point(0.,-1.1,1.25)),6.,.1,'ffcf92')
for i,(u,v,w,b) in enumerate(((-1.3,-1.6,.1,14.),(1.3,-1.6,.1,14.),(0.,.12,1.9,2.4))):
    lamp(f'Teatr {i}',xyz(*scena.point(u,v,w)),b,.2,'ffcf92',xyz(*scena.point(u*.8,.2,1.6)))
rat = przy(city_parts(),*RATUSZ,0.,.02)
for i,(u,v,w,b,g) in enumerate(((-1.9,-1.7,.1,18.,1.5),(1.9,-1.7,.1,18.,1.5),(0.,-1.4,.1,20.,3.4),(0.,-.9,3.,8.,4.6))):
    lamp(f'Ratusz {i}',xyz(*rat.point(u,v,w)),b,.25,'ffcf92',xyz(*rat.point(u*.9,.1,g)))
kat = Układ(city_parts(),*KATEDRA,z0,.3)
lamp('Katedra',xyz(*kat.point(.5,-2.,2.4)),16.,.25,'ffcf92',xyz(*kat.point(0,-.5,3.6)))
zba = Układ(city_parts(),*ZBAWICIEL,teren(*ZBAWICIEL),.2)
lamp('Zbawiciel wieża',xyz(*zba.point(-.6,-2.2,.1)),22.,.25,'ffcf92',xyz(*zba.point(0,0,3.4)))
lamp('Zbawiciel nawa',xyz(*zba.point(3.4,-2.6,.1)),14.,.25,'ffcf92',xyz(*zba.point(3.,-.8,1.4)))
q = przy(city_parts(),0.,0.)
lamp('Tunel',xyz(*q.point(0.,-1.4,TOR+.4)),9.,.15,'ffd8a0',xyz(*q.point(0.,0.,-.6)))
for i,(s,t) in enumerate(((-14.35,-3.9),(-14.35,-8.),(-14.35,-12.),(-14.35,5.4),(-14.35,9.4),(2.25,-4.6),(2.25,-8.8),(2.25,-13.),(2.25,5.6),(2.25,9.8),(2.25,13.4))):
    lamp(f'Witryny {i}',xyz(*ul(s,t),.62),9.,.14,'ffbf78',xyz(*ul(s-.4,t),0.))
for i,(s,t) in enumerate(((20.9,5.9),(23.6,5.),(20.9,11.),(23.6,12.),(28.6,4.2),(28.6,12.))):
    lamp(f'Targ {i}',xyz(*ul(s,t),.78),11.,.12,'ffc885')

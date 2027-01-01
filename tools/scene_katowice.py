"""Katowice. Spodek and the Culture Zone, with the Beskids and the Tatras beyond the town.

The view looks south along aleja Korfantego. The roundabout and the Insurgents' Monument lie
behind the arena on the right, the black KTW towers and the congress centre on the left.
One unit is some ten metres. Towers and the distances between the quarters are shorter than life.
"""
from bisect import bisect
from functools import lru_cache
from math import atan2, copysign, cos, hypot, pi, radians, sin, sqrt, tau
from random import Random

from hillside import aim_camera

pitch, distance, target = 13.5, 190., 4.25
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import frieze, lathe, rings, strollers
from hillside import TreeSpan, color, foliage, key, lighting, moments

plots = Plots()
K = .31                        # one storey
los = Random(1971)             # the arena opened in that year

for name,tone,shade,rough,metal in (
        ('Łuska','4d4950','39363e',.42,.4), ('Łuska ciemna','403d45','2f2d35',.44,.4), ('Łuska jasna','5f5a60','48444c',.4,.45),
        ('Rant','3f3e47','2d2c35',.4,.4), ('Dach Spodka','4a4d57','363943',.6,.12), ('Szew','7f838e','5f636e',.5,.3),
        ('Siatka','31333a','212329',.5,.3), ('Pręt','4b4f58','343841',.45,.4), ('Beton','cdc1ae','a5988a',.8,0.),
        ('Papa','8b8683','6d6967',.85,0.), ('Blacha','aeb2b4','868c90',.5,.3), ('Brąz','9a7850','614834',.42,.6),
        ('Cokół','9c9186','7b7168',.8,0.), ('Mączka','cc8361','ab6547',.85,0.), ('Piasek','ecd6a4','d3b87e',.85,0.), ('Gzyms','f0e6d3','d5c8b1',.7,0.), ('Biel','f6f1e6','dcd4c5',.6,0.)):
    surface(name,tone,rough,metal,(shade,(1.9,2.1,.8),.01))
for name,tone,shade in (('Tynk krem','f0dcb4','d9be90'), ('Tynk ochra','e3b478','c79257'), ('Tynk szary','d6cfc3','b7aea1'),
                        ('Tynk róż','dda58c','c08168'), ('Tynk oliwka','c0c6a2','9ea580'), ('Tynk biel','f5edde','ddd1bd')):
    surface(name,tone,.8,0.,(shade,(1.3,1.5,2.2),.008))
for name,tone,shade in (('Cegła','b4593f','863c2a'), ('Cegła ciemna','96503d','6c3427'), ('Cegła NOSPR','9a5341','733a2c')):
    city_bond(surface(name,tone,.78,texture=(shade,(1.6,1.8,2.2),.012)),course=.05)
for name,tone,shade in (('Dachówka','b9603f','85412c'), ('Dachówka ciemna','9a533f','6c392c'), ('Dachówka stara','a8705a','7d4f3f')):
    city_bond(surface(name,tone,.74,texture=(shade,(1.2,1.4,2.1),.02)),course=.09)
for name,tone,shade,scale in (('Trawa','8da552','5f8139',(.5,.6,1.3)), ('Trawa jasna','a2b45e','78963f',(.7,.8,1.3)),
                              ('Asfalt','7a787d','615e65',(1.4,1.5,1.7)), ('Żwir','d3bd98','b0966f',(2.2,2.4,2.6)),
                              ('Kostka','d2c5b3','ad9f8d',(2.4,2.6,2.8)), ('Płyty','bdb0a2','988b7e',(2.,2.2,2.4))):
    surface(name,tone,.86,texture=(shade,scale,.012))
surface('Stolarka','f4efe3',.6)
surface('Szyna','6f6260',.4,.6)
surface('Linia','f1ecdf',.6)
surface('Czerwień','c23a2e',.36)
surface('Czerwień ciemna','8f2a24',.4)
surface('Woda','5e93a6',.12,.1)
surface('Żółty','eebb3a',.5)
surface('Niebieski','3f7fae',.5)
surface('Żywopłot','55752f',.95,texture=('35522a',(9.,9.,9.),.05))


def szklo(name, tone, light, power, rough=.14, metal=.3, wieczor=.35):
    """Glass that mirrors the sky by day and lights up after dark. wieczor is the share of the light at sunset."""
    bs = surface(name,tone,rough,metal).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(light)
    for frame,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',power*lighting[m][-1]*dict(evening=wieczor,day=.1).get(m,1.),frame)


szklo('Okna Spodka','e2cda4','ffb655',2.6,.3,0.,.5)
szklo('Foyer','74634d','ffc878',1.4,.2,.2,.3)
szklo('Kopuła','c3d8e0','e4efff',.75,.14,.35,.3)
szklo('Linia LED','5f7fb4','4f8dff',7.,.4,0.,.12)
szklo('Czarne szkło','59636f','ffcf8c',.015,.12,.75,.2)
szklo('Czarne szkło zapalone','626b76','ffca7e',1.35,.13,.72,.24)
szklo('Okno ciepłe','5b5a5a','ffb45e',1.7,.2,.3,.4)
szklo('Okno jasne','73777a','ffd49a',1.5,.2,.3,.4)
szklo('Szkło muzeum','a5c0c6','dfeeff',.5,.14,.45,.3)
szklo('Szkło Ronda','9dc0c8','ffe0a6',.8,.14,.4,.3)
szklo('Okna tramwaju','2d3842','ffe2ae',1.2,wieczor=.6)


class Bryla(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up. k is the size of one unit."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at = into, (x,d,z)
        self.c, self.s, self.k = cos(turn)*k, sin(turn)*k, k
        self.C, self.S = getattr(into,'C',1.), getattr(into,'S',0.)
        self.C, self.S = self.C*cos(turn)-self.S*sin(turn), self.S*cos(turn)+self.C*sin(turn)

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


class Droga:
    """A rounded polyline by arc length. Offsets are metres to the right of it."""
    def __init__(self, points):
        for _ in range(3):
            points = ([points[0]]+[(a+t*(u-a),b+t*(v-b)) for (a,b),(u,v) in zip(points,points[1:])
                                   for t in (.25,.75)]+[points[-1]])
        self.p, self.s = points, [0.]
        for (a,b),(u,v) in zip(points,points[1:]):
            self.s.append(self.s[-1]+hypot(u-a,v-b))
        self.length = self.s[-1]

    def at(self, s, u=0.):
        """The point (x, d) and the bearing at station s."""
        i = min(max(bisect(self.s,s)-1,0),len(self.p)-2)
        def heading(j):
            (a,b),(c,d) = self.p[max(0,j-1)],self.p[min(len(self.p)-1,j+1)]
            return atan2(d-b,c-a)
        (a,b),(c,d) = self.p[i],self.p[i+1]
        t = (s-self.s[i])/(self.s[i+1]-self.s[i])
        h0, h1 = heading(i),heading(i+1)
        h = h0+((h1-h0+pi)%tau-pi)*t
        return a+t*(c-a)+u*sin(h), b+t*(d-b)-u*cos(h), h

    @lru_cache(None)
    def near(self, x, d):
        """Signed offset and station of the nearest point."""
        best = 1e9, 0., 0.
        for i,((a,b),(u,v)) in enumerate(zip(self.p,self.p[1:])):
            n = self.s[i+1]-self.s[i]
            p, q = (u-a)/n, (v-b)/n
            t = min(n,max(0.,(x-a)*p+(d-b)*q))
            r = hypot(x-a-t*p,d-b-t*q)
            if r < best[0]:
                best = r, (x-a)*q-(d-b)*p, self.s[i]+t
        return (best[0] if best[1] > 0 else -best[0]), best[2]

    def cross(self, value, axis):
        """The station where x (axis 0) or d (axis 1) reaches value."""
        for i,(p,q) in enumerate(zip(self.p,self.p[1:])):
            if min(p[axis],q[axis]) <= value <= max(p[axis],q[axis]) and p[axis] != q[axis]:
                return self.s[i]+(self.s[i+1]-self.s[i])*(value-p[axis])/(q[axis]-p[axis])
        return 0. if abs(value-self.p[0][axis]) < abs(value-self.p[-1][axis]) else self.length


def kroki(a, b, step):
    n = max(1,round((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def pas(b, droga, stations, section, mat):
    """Sweep a cross-section of (offset, height) along a way, from left to right."""
    rows = [[(*droga.at(s,u)[:2],z) for u,z in section] for s in stations]
    for p,q in zip(rows,rows[1:]):
        for k in range(len(section)-1):
            b.face([p[k],p[k+1],q[k+1],q[k]],mat)


def plac(b, rohy, z, m, n=6):
    """Paving in the outline of a quadrilateral, given counterclockwise."""
    (a,b_),(c,d),(e,f),(g,h) = rohy
    at = lambda s,t: ((a*(1-s)+c*s)*(1-t)+(g*(1-s)+e*s)*t,(b_*(1-s)+d*s)*(1-t)+(h*(1-s)+f*s)*t,z)
    for i in range(n):
        for j in range(n):
            b.face([at(i/n,j/n),at((i+1)/n,j/n),at((i+1)/n,(j+1)/n),at(i/n,(j+1)/n)],m)


def pierscien(b, x, d, rows, m, n=48, start=0., stop=tau):
    """Rings of ground round a centre from (radius, height) rows, listed from the outside in."""
    for (r,z),(q,w) in zip(rows,rows[1:]):
        for i in range(n):
            a, c = (start+(stop-start)*k/n for k in (i,i+1))
            b.face([(x+r*cos(a),d+r*sin(a),z),(x+r*cos(c),d+r*sin(c),z),(x+q*cos(c),d+q*sin(c),w),(x+q*cos(a),d+q*sin(a),w)],m)


# --- Houses ----------------------------------------------------------------------------

def szyba(share=.3):
    return los.choice(('Okno ciepłe','Okno jasne')*3+('curtain',)) if los.random() < share else los.choice(('cool','cool','smoke'))


def sciany(q, w, l, wszystkie=False):
    """The walls of a w x l house that the viewer can see: a frame with its origin at the left end, and the length."""
    p = (-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)
    for i in range(4):
        a, c = p[i],p[(i+1)%4]
        f = Bryla(q,*a,0.,i*pi/2)
        if wszystkie or f.C > -.2:            # its normal is (S, -C)
            yield f, hypot(c[0]-a[0],c[1]-a[1])


def okno(f, u, z, w, h, rama='Stolarka', szklo_=None, share=.3, out=.012, szpros=True, parapet=False):
    """A window on a wall frame. The dark strip under the lintel stands for the reveal."""
    def tafla(a, c, lo, hi, o, m):
        f.face([(a,-o,lo),(c,-o,lo),(c,-o,hi),(a,-o,hi)],m)
    e = .13*w
    tafla(u-w/2-e,u+w/2+e,z-e,z+h+e,out,rama)
    tafla(u-w/2,u+w/2,z,z+h,out+.006,szklo_ or szyba(share))
    tafla(u-w/2,u+w/2,z+.9*h,z+h,out+.009,'reveal')
    if szpros:
        tafla(u-.035*w,u+.035*w,z,z+.9*h,out+.011,rama)
    if parapet:
        f.block(u,-out-.012,z-e-.008,w+3*e,.045,.018,'Blacha')


def drzwi(f, u, z=.06, w=.2, h=.27, m='timber'):
    """An entrance with a canopy and two steps."""
    f.block(u,-.02,z+h/2,w,.04,h,m)
    f.face([(u-.3*w,-.045,z+.5*h),(u+.3*w,-.045,z+.5*h),(u+.3*w,-.045,z+.88*h),(u-.3*w,-.045,z+.88*h)],'honey')
    f.block(u,-.09,z+h+.03,w+.12,.18,.025,'Beton')
    f.block(u,-.08,z/2,w+.1,.16,z,'Beton')


def komin(q, u, v, z, h, m='Cegła', w=.13):
    q.block(u,v,z+h/2,1.5*w,w,h,m)
    q.block(u,v,z+h+.012,1.7*w,1.25*w,.035,'Beton')


def blok(b, x, d, turn, w, l, n, tynk, dach='Dachówka', sklepy=False, share=.3, balkony=4, rama='Stolarka'):
    """A plastered block of the 1950s: rows of windows, stair towers of light, balconies and a hipped tile roof."""
    q, h = Bryla(b,x,d,0.,turn), .16+K*n+.08*sklepy
    q.block(0,0,h/2-.1,w,l,h+.2,tynk)
    q.block(0,0,.0,w+.05,l+.05,.24,'Cokół')
    for f,L in sciany(q,w,l):
        m = max(2,round(L/.46))
        for i in range(m):
            u, klatka = L*(i+.5)/m, L > 3. and i%6 == 3
            for j in range(n):
                z = .16+K*j+.08*(sklepy and j > 0)
                if j == 0 and sklepy and L > 3.:
                    okno(f,u,.1,.36,.23,'Pręt','Okno jasne' if los.random() < .6 else 'cool',szpros=False)
                elif j == 0 and klatka:
                    drzwi(f,u)
                elif klatka:
                    okno(f,u,z-.09,.13,.2,rama,share=.55,szpros=False)
                else:
                    okno(f,u,z+.07,.2,.17,rama,share=share)
                    if L > 3. and balkony and i%6 in (1,5) and j and (i//6+j)%balkony != 1:
                        f.block(u,-.11,z+.0,.42,.22,.025,'Beton')
                        f.block(u,-.215,z+.075,.42,.014,.13,los.choice((tynk,'Biel','Blacha')))
                        for s in (-1,1):
                            f.block(u+s*.205,-.11,z+.075,.014,.2,.13,tynk)
        if sklepy and L > 3.:
            f.block(L/2,-.1,.4,L-.1,.2,.03,'Beton')
    frieze(q,0,0,[(h-.05,w+.02,l+.02),(h,w+.16,l+.16),(h+.045,w+.18,l+.18)],'Gzyms')
    top = h+.045+.4*l
    frieze(q,0,0,[(h+.046,w+.22,l+.22),(top,max(.1,w-.8*l),.03)],dach)
    for i in range(max(2,round(w/1.7))):
        u = (i+.5)/max(2,round(w/1.7))*(w-.9*l)-(w-.9*l)/2
        komin(q,u,.14*(-1)**i,top-.16,.34)
    n, s = round(w/1.3), -1 if q.C > 0 else 1    # skylights in the slope that faces the viewer
    for i in range(n):
        u, t = ((i+.5)/n-.5)*(w-l), los.uniform(.34,.5)
        szybka = [(u+e,s*(l/2+.11)*(1-k),h+.06+(top-h-.046)*k) for e,k in ((-.07,t),(.07,t),(.07,t+.16),(-.07,t+.16))]
        q.face(szybka[::-s],'cool')
    plots.reserve(x,d,w+.5,l+.5,turn,fixed=True)


def biurowiec(b, x, d, turn, w, l, n, tone='Tynk szary', pas_=.52, share=.35, slup=.42, dach='Papa'):
    """A flat-roofed modern building with ribbons of glass between its parapets."""
    q, h = Bryla(b,x,d,0.,turn), .1+K*n
    q.block(0,0,h/2-.1,w-.05,l-.05,h+.2,'cool')
    for j in range(n+1):
        lo, hi = (.1+K*(j-.5*(1-pas_)),.1+K*(j+.5*(1-pas_)))
        q.block(0,0,(max(-.1,lo)+hi+.05*(j == n))/2,w,l,hi+.05*(j == n)-max(-.1,lo),tone)
    for f,L in sciany(q,w,l):
        m = max(2,round(L/slup))
        for i in range(m+1):
            f.block(min(max(L*i/m,.03),L-.03),.0,h/2,.045,.05,h,tone)
        for i in range(m):
            for j in range(n):
                if los.random() < share:
                    a, c = L*i/m+.03,L*(i+1)/m-.03
                    lo, hi = .1+K*(j+.5*(1-pas_)),.1+K*(j+1-.5*(1-pas_))
                    f.face([(a,.02,lo),(c,.02,lo),(c,.02,hi),(a,.02,hi)],los.choice(('Okno ciepłe','Okno jasne','Okno jasne','smoke')))
    # The original membrane and small plant sat inside the last floor slab.
    roof = h+.05+.5*K*(1-pas_)
    q.face([(-w/2+.05,-l/2+.05,roof+.009),(w/2-.05,-l/2+.05,roof+.009),
            (w/2-.05,l/2-.05,roof+.009),(-w/2+.05,l/2-.05,roof+.009)],dach)
    q.block(.18*w,.1*l,roof+.121,.24*w,.4*l,.251,tone)
    q.block(.18*w,.1*l,roof+.255,.24*w+.05,.4*l+.05,.037,'Blacha')
    q.block(.122*w,-.1*l,roof+.107,.144,.032,.222,'Pręt')
    for i in range(max(2,round(w*l/2.2))):
        q.block(los.uniform(-.42,.0)*w,los.uniform(-.34,.34)*l,roof+.061,los.uniform(.1,.24),los.uniform(.1,.18),.11,'Blacha')
    if d < -14 and w>4.:
        for i in range(4):
            u = (.121+.087*i)*w
            for j in range(3):
                v = (-.391+.095*j)*l
                q.face([(u+dx*.04*w,v+dy*.039*l,roof+.049+.026*dy)
                        for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))],'27486a')
            q.block(u,-.303*l,roof+.035,.031,.264*l,.046,'Pręt')
        for i in range(3):
            u = w*(.09*i-.377)
            q.block(u,-l*.5-.024,.51*h,.031*w,.068,h-.11,('de8637','eaaf46','37719b')[i])
        q.block(.146*w,-.5*l-.159,.424,.313*w,.371,.031,'Pręt')
        q.block(.146*w,-.5*l-.317,.398,.306*w,.013,.022,'opal')
    plots.reserve(x,d,w+.4,l+.4,turn,fixed=True)


def familok(b, x, d, turn, w, l, n=3):
    """A miners' tenement: dark brick, window frames painted red, a steep roof with dormers."""
    q, h = Bryla(b,x,d,0.,turn), .12+K*n
    q.block(0,0,h/2-.1,w,l,h+.2,'Cegła ciemna')
    for f,L in sciany(q,w,l):
        m = max(2,round(L/.5))
        for i in range(m):
            for j in range(n):
                u, z = L*(i+.5)/m, .12+K*j+.06
                if j == 0 and i%5 == 2:
                    drzwi(f,u,m='Czerwień ciemna')
                else:
                    okno(f,u,z,.19,.18,'Czerwień',share=.35)
                    f.block(u,-.02,z+.23,.27,.03,.03,'Cegła')
        for z in (h-.03,.12+K*1-.02):
            f.block(L/2,-.02,z,L,.04,.05,'Cegła')
    top, e = h+.52*l, .1
    q.add([(-w/2-e,-l/2-e,h-.04),(w/2+e,-l/2-e,h-.04),(w/2+e,l/2+e,h-.04),(-w/2-e,l/2+e,h-.04),(-w/2-e,0,top),(w/2+e,0,top)],
          [(0,1,5,4),(2,3,4,5),(3,2,1,0)],'Dachówka ciemna')
    for s in (-1,1):
        q.face([(s*w/2,-l/2*s,h-.04),(s*w/2,l/2*s,h-.04),(s*w/2,0,top-.06)],'Cegła ciemna')
    for i in range(max(2,round(w/1.6))):
        u = ((i+.5)/max(2,round(w/1.6))-.5)*w
        q.block(u,-.27*l,h+.2*l,.3,.36*l,.26*l,'Cegła ciemna')
        q.block(u,-.27*l,h+.34*l,.38,.44*l,.03,'Dachówka ciemna')
        q.face([(u-.09,-.452*l,h+.12*l),(u+.09,-.452*l,h+.12*l),(u+.09,-.452*l,h+.29*l),(u-.09,-.452*l,h+.29*l)],szyba(.5))
        komin(q,u+.5,.0,top-.1,.3)
    plots.reserve(x,d,w+.5,l+.5,turn,fixed=True)


group('09  •  Aleja Korfantego i ulice')
ALEJA = Droga([(-8.2,-76.),(-5.,-58.),(-1.4,-40.),(2.3,-23.),(5.4,-9.),(7.3,0.),(8.4,7.),(8.9,14.)])
RONDO, RO, RI = (8.9,14.), 3.3, 2.05
KRAJ = ALEJA.length-.86*RO                # where the avenue meets the roundabout
A = 2.15                                  # half the width of the avenue
at_aleja = lambda d,u=0.: ALEJA.at(ALEJA.cross(d,1),u)
OLIMPIJSKA = Droga([(-46.,-6.),(-30.,-10.2),(-18.,-12.2),(-7.,-12.),(1.,-11.2),at_aleja(-10.6)[:2],(13.,-12.8),(24.,-15.),(44.,-18.)])
ROZDZIENSKIEGO = Droga([(6.2,15.2),(-2.,17.6),(-14.,21.2),(-24.,24.),(-44.,29.)])
CHORZOWSKA = Droga([(11.8,13.),(20.,11.2),(30.,9.),(46.,5.5)])
RYNEK = Droga([(9.1,16.6),(9.4,21.),(9.6,28.),(9.5,38.),(8.8,48.),(8.3,58.),(8.2,68.)])    # on to the market square
sirka = lambda d: 21.12*(distance+d)/distance
town = bd.City('Śródmieście',351,near=23.5,far=105.,top=.42,level=.012,turn=-.17,shrink=.42,cell=(8.4,7.),
               storey=.3,pitch=.23,haze=(.05,.5),start=12.,paint=70.)


def teren(x, d):
    """Nearly level ground that slips under the town where that begins to recede."""
    return .01*sin(.31*x+.17*d)+.008*sin(.13*x-.37*d)-.025+town.base(max(d,23.5))-.012-.05*(d > 23.5)



grid_mesh('Continuous park',112,112,lambda i,j: xyz(-56.+i,-86.+j,teren(-56.+i,-86.+j)),'Trawa')
drogi, chodniki, linie = city_parts(), city_parts(), city_parts()
halt = kroki(0.,KRAJ,1.)
for u0,u1 in ((-1.75,-.62),(.62,1.75)):
    pas(drogi,ALEJA,halt,[(u0,.05),(u1,.05)],'Asfalt')
for u0,u1 in ((-A,-1.75),(1.75,A)):
    pas(chodniki,ALEJA,halt,[(u0,-.06),(u0,.09),(u1,.09),(u1,-.06)],'Kostka')
b = city_parts()
pas(b,ALEJA,halt,[(-.62,.05),(-.62,.08),(.62,.08),(.62,.05)],'Trawa jasna')
b.draw('Forum meadow',0,0,0)
TORY = -.29,.29
for t in TORY:
    for u in (t-.085,t+.085):
        pas(linie,ALEJA,halt,[(u-.016,.09),(u+.016,.09)],'Szyna')
for u in (-1.7,1.7,-.67,.67):
    pas(linie,ALEJA,halt,[(u-.011,.058),(u+.011,.058)],'Linia')
for s in kroki(.4,KRAJ-.8,1.1):
    for u in (-1.185,1.185):
        pas(linie,ALEJA,[s,s+.5],[(u-.013,.058),(u+.013,.058)],'Linia')


def ulica(droga, s0, s1, w, chodnik=.34):
    """A side street with pavements and a broken centre line."""
    halt = kroki(s0,s1,1.)
    pas(drogi,droga,halt,[(-w/2,.045),(w/2,.045)],'Asfalt')
    for s in (-1,1):
        u = [s*w/2,s*(w/2+chodnik)]
        pas(chodniki,droga,halt,[(min(u),-.06),(min(u),.085),(max(u),.085),(max(u),-.06)],'Kostka')
    for s in kroki(s0+.3,s1-.6,1.):
        pas(linie,droga,[s,s+.45],[(-.012,.053),(.012,.053)],'Linia')


def pasy(droga, s, u0, u1, z=.062, l=.62):
    """A zebra crossing over a carriageway between the offsets u0 and u1."""
    n = round((u1-u0)/.15)
    for i in range(n):
        u = u0+(i+.25)*(u1-u0)/n
        pas(linie,droga,[s-l/2,s+l/2],[(u,z),(u+.5*(u1-u0)/n,z)],'Linia')


o0 = OLIMPIJSKA.near(*at_aleja(-10.6)[:2])[1]
ulica(OLIMPIJSKA,0.,o0-1.74,1.5)
ulica(OLIMPIJSKA,o0+1.74,OLIMPIJSKA.length,1.3)
ulica(ROZDZIENSKIEGO,0.,ROZDZIENSKIEGO.length,2.3,.3)
ulica(CHORZOWSKA,0.,CHORZOWSKA.length,2.3,.3)
PRZECZNICE = (-24.4,-38.,-52.)            # the side streets of Koszutka, at right angles to the avenue
BOCZNE = []
for d0 in PRZECZNICE:
    x, d, h = at_aleja(d0)
    e = sin(h),-cos(h)
    for s in (-1,1):
        droga = Droga([(x+s*e[0]*t,d+s*e[1]*t) for t in (1.74,12.,26.,40.)])
        ulica(droga,0.,droga.length,1.05,.28)
        BOCZNE.append(droga)
    pasy(ALEJA,ALEJA.cross(d0+1.,1),-1.7,-.66)
    pasy(ALEJA,ALEJA.cross(d0+1.,1),.66,1.7)
for d0 in (-12.9,-8.2,9.6):
    pasy(ALEJA,ALEJA.cross(d0,1),-1.7,-.66)
    pasy(ALEJA,ALEJA.cross(d0,1),.66,1.7)

halt = kroki(0.,RYNEK.cross(24.6,1),.8)
pas(drogi,RYNEK,halt,[(-1.2,.045),(1.2,.045)],'Asfalt')
for s in (-1,1):
    pas(chodniki,RYNEK,halt,[(min(1.2*s,1.62*s),.02),(min(1.2*s,1.62*s),.075),(max(1.2*s,1.62*s),.075),(max(1.2*s,1.62*s),.02)],'Kostka')
pas(chodniki,RYNEK,halt,[(-.52,.045),(-.52,.07),(.52,.07),(.52,.045)],'Płyty')
for t in TORY:
    for u in (t-.085,t+.085):
        pas(linie,RYNEK,halt,[(u-.016,.078),(u+.016,.078)],'Szyna')

# The roundabout. The tram crosses its island beside the glass gallery.
pierscien(drogi,*RONDO,[(RO,.052),(RI,.052)],'Asfalt')
pierscien(chodniki,*RONDO,[(RO+.4,-.06),(RO+.4,.088),(RO,.088),(RO,.05)],'Kostka',48)
pierscien(chodniki,*RONDO,[(RI,.05),(RI,.1),(RI-.35,.1)],'Kostka')
for i in range(30):
    pierscien(linie,*RONDO,[(2.69,.06),(2.665,.06)],'Linia',2,i*tau/30,i*tau/30+.12)
drogi.draw('Road bed',0,0,0)
chodniki.draw('Paving',0,0,0)
linie.draw('Linie i szyny',0,0,0)


group('10  •  Spodek')
SX, SD = -3., 0.
KU = atan2(.34,.94)                       # the bearing where the saucer is tipped up
brzeg = lambda a: 1.98+.74*cos(a-KU)      # height of the window sill
promien = lambda a: 3.4+1.56*(brzeg(a)-.13)
STOPA = .5                                # the bowl starts above the glazed foyer


def misa(t, a, out=0.):
    """A point of the bowl, t from the foot to the sill. out moves it off the surface."""
    r, z = 3.4+(promien(a)-3.4)*t+.54*out, STOPA+(brzeg(a)-STOPA)*t-.84*out
    return SX+r*cos(a), SD+r*sin(a), z


def krawedz(a, r, z):
    """A point beside the sill: r outwards and z upwards."""
    return SX+(promien(a)+r)*cos(a), SD+(promien(a)+r)*sin(a), brzeg(a)+z


b = city_parts()
N, RZEDY = 240, 20
for i in range(N):
    a, c = tau*i/N,tau*(i+1)/N
    if sin((a+c)/2) > .5:                 # nobody sees the back of the bowl
        if i%4 == 0:
            b.face([misa(0.,a),misa(0.,a+4*tau/N),misa(1.,a+4*tau/N),misa(1.,a)],'Łuska')
        continue
    for k in range(RZEDY):                # aluminium scales, each course over the one below
        lo, hi = k/RZEDY,(k+1)/RZEDY
        m = los.choice(('Łuska','Łuska','Łuska ciemna','Łuska ciemna','Łuska jasna'))
        b.face([misa(lo,a,.045),misa(lo,c,.045),misa(hi,c,.012),misa(hi,a,.012)],m)
        b.face([misa(lo,a),misa(lo,c),misa(lo,c,.045),misa(lo,a,.045)],'Rant')
OKNA = 120
for i in range(OKNA):
    a, c = tau*i/OKNA,tau*(i+1)/OKNA
    m, e = (a+c)/2,.13*(c-a)
    b.face([krawedz(q,o,z) for q,o,z in ((a,.0,0.),(c,.0,0.),(c,.05,.36),(a,.05,.36))],'Rant')
    b.face([krawedz(q,o,z) for q,o,z in ((a+e,.02,.04),(c-e,.02,.04),(c-e,.064,.33),(a+e,.064,.33))],'Okna Spodka')
    b.tube(krawedz(a,.03,.02),krawedz(a,.09,.36),.022,'Szew',n=4)
for r0,z0,r1,z1,m in ((.0,-.0,.09,-.06,'Rant'),(.09,-.06,.12,-.01,'Szew'),(.12,-.01,.02,.02,'Szew'),   # the ledge under the windows
                      (.05,.36,.17,.32,'Rant'),(.17,.32,.185,.39,'Linia LED'),(.185,.39,.12,.62,'Rant'),(.12,.62,.02,.74,'Szew'),(.02,.74,-.16,.7,'Szew')):
    for i in range(OKNA):
        a, c = tau*i/OKNA,tau*(i+1)/OKNA
        b.face([krawedz(a,r0,z0),krawedz(c,r0,z0),krawedz(c,r1,z1),krawedz(a,r1,z1)],m)
RK, ZK = 1.62, 3.62                       # the ring round the glass dome


def dach(t, a, up_=0.):
    """A point of the roof, t from the rim to the ring."""
    x, d, z = krawedz(a,-.15,.7)
    s = 1-t
    return (x*s+(SX+RK*cos(a))*t, d*s+(SD+RK*sin(a))*t, z*s+ZK*t+.16*sin(pi*t)+up_)


kr = [0.,.12,.26,.42,.58,.74,.88,1.]
for i in range(OKNA):
    a, c = tau*i/OKNA,tau*(i+1)/OKNA
    for s,t in zip(kr,kr[1:]):
        b.face([dach(s,a),dach(s,c),dach(t,c),dach(t,a)],'Dach Spodka')
for i in range(0,OKNA,2):                 # a seam over every second girder
    a = tau*i/OKNA
    for s,t in zip(kr,kr[1:]):
        w, v = (.035/hypot(dach(q,a)[0]-SX,dach(q,a)[1]-SD) for q in (s,t))
        b.face([dach(s,a-w),dach(s,a,.06),dach(t,a,.06),dach(t,a-v)],'Szew')
        b.face([dach(s,a,.06),dach(s,a+w),dach(t,a+v),dach(t,a,.06)],'Szew')
for t in (.3,.62):                        # gangways round the roof
    for i in range(OKNA):
        a, c = tau*i/OKNA,tau*(i+1)/OKNA
        b.face([dach(t,a,.03),dach(t,c,.03),dach(t+.02,c,.05),dach(t+.02,a,.05)],'Szew')
lathe(b,SX,SD,[(ZK-.15,RK+.1),(ZK+.12,RK+.1),(ZK+.16,RK+.02)],'Szew',48,caps=False)
kopula = [(ZK+.14+.5*sin(q),RK*cos(q)) for q in (0.,.28,.56,.84,1.12,1.4)]
for (z0,r0),(z1,r1) in zip(kopula,kopula[1:]):
    pierscien(b,SX,SD,[(r0,z0),(r1,z1)],'Kopuła',36)
    for i in range(36):
        a = tau*i/36
        b.tube((SX+r0*cos(a),SD+r0*sin(a),z0+.005),(SX+r1*cos(a),SD+r1*sin(a),z1+.005),.02,'Szew',n=3)
for z,r in kopula[1:4]:
    lathe(b,SX,SD,[(z,r+.012),(z+.03,r+.0)],'Szew',36,caps=False)
lathe(b,SX,SD,[(ZK+.62,.32),(ZK+.72,.3),(ZK+.78,.05)],'Szew',16)
# The foyer: glass doors behind slim posts, under the bowl.
for i in range(72):
    a, c = tau*i/72,tau*(i+1)/72
    p = [(SX+3.34*cos(q),SD+3.34*sin(q)) for q in (a,c)]
    b.face([(*p[0],.24),(*p[1],.24),(*p[1],STOPA+.02),(*p[0],STOPA+.02)],'Foyer')
    b.vertical(SX+3.4*cos(a),SD+3.4*sin(a),.2,STOPA+.02,.03,'Rant',n=4)
b.draw('Spodek',0,0,0)
plots.reserve(SX,SD,14.6,13.6,fixed=True)

# Lawns and paths ring the arena like the ripples of a hard landing.
@lru_cache(None)
def skraj(a):
    """How far the terraces reach at bearing a, before the streets."""
    r = 6.2
    while r < 9.6:
        x, d = SX+(r+.35)*cos(a),SD+(r+.35)*sin(a)
        if ALEJA.near(x,d)[0] > -A-.1 or OLIMPIJSKA.near(x,d)[0] > -1.2:
            break
        r += .05
    return r


FALE = ((0.,.24),(.2,.24),(.24,.2),(.4,.05),(.52,.05),(.62,.27),(.67,.27),(.8,.03),(.9,.03),(.95,.13),(1.,.0))
MATERIAL = ('Kostka','Beton','Trawa jasna','Płyty','Trawa jasna','Trawa jasna','Trawa jasna','Płyty','Trawa jasna','Trawa jasna')


def fala(f):
    """The height of the terraces at the share f of their width."""
    for (p,z),(q,w) in zip(FALE,FALE[1:]):
        if p <= f <= q:
            return z+(w-z)*(f-p)/(q-p)
    return 0.


def na_tarasie(f, a, z=0.):
    r = 3.3+(skraj(a)-3.3)*f
    return SX+r*cos(a),SD+r*sin(a),fala(f)+z


b, zielen = city_parts(), city_parts()
for i in range(144):
    a, c = tau*i/144,tau*(i+1)/144
    for (p,_),(q,_),m in zip(FALE,FALE[1:],MATERIAL):
        (zielen if m.startswith('Trawa') else b).face([na_tarasie(q,a),na_tarasie(q,c),na_tarasie(p,c),na_tarasie(p,a)],m)
SCHODY = (-2.5,-1.95,-1.42,-.85,-.35,.2,2.9)
for a in SCHODY:                          # broad flights cut through the banks
    for i in range(26):
        f, g = .2+.8*i/26,.2+.8*(i+1)/26
        x, d, z = na_tarasie((f+g)/2,a)
        q = Bryla(b,x,d,0.,a+pi/2)
        r = (skraj(a)-3.3)*.8/26
        q.block(0,0,z/2+.02,.86,r,z+.06,'Beton' if i%2 else 'Biel')
zielen.draw('Sunlit hillside',0,0,0)
b.draw('Spodek • tarasy',0,0,0)


group('11  •  Lodowisko, hala gimnastyczna i hotel')
b = city_parts()


def skrzynia(b, x, d, turn, w, l, h, m='Łuska ciemna', okna=.3):
    """A low hall with a ribbon of glass under its eaves, in the finish of the arena."""
    q = Bryla(b,x,d,0.,turn)
    q.block(0,0,.42*h-.1,w,l,.84*h+.2,m)
    q.block(0,0,.72*h,w+.02,l+.02,.2*h,'Rant')
    q.block(0,0,.93*h,w+.14,l+.14,.16*h,'Szew')
    q.face([(-w/2,-l/2,1.012*h),(w/2,-l/2,1.012*h),(w/2,l/2,1.012*h),(-w/2,l/2,1.012*h)],'Dach Spodka')
    for f,L in sciany(q,w+.02,l+.02):
        n = round(L/.32)
        for i in range(n):
            f.face([(L*(i+.12)/n,-.012,.66*h),(L*(i+.88)/n,-.012,.66*h),(L*(i+.88)/n,-.012,.79*h),(L*(i+.12)/n,-.012,.79*h)],
                   'Okna Spodka' if los.random() < okna else 'cool')
    for i in range(round(w/.9)):
        q.block((i+.5)/round(w/.9)*w-w/2,.1*l,1.07*h,.42,.5*l,.08,'Blacha')
    plots.reserve(x,d,w+.5,l+.5,turn,fixed=True)
    return q


skrzynia(b,-15.6,-3.6,.12,6.4,3.4,1.15)
skrzynia(b,-13.2,.6,.12,3.6,2.4,.95)
biurowiec(b,-19.6,1.2,.12,3.6,1.5,5,'Tynk szary')
q = Bryla(b,-10.2,-1.2,0.,.12)               # the covered bridge between the halls
q.block(-.6,0.,.62,3.2,.7,.26,'Foyer')
q.block(-.6,0.,.78,3.3,.8,.06,'Szew')
q.block(-.6,0.,.47,3.3,.8,.05,'Rant')
for u in (-1.8,-.9,0.,.9):
    q.vertical(u,0.,0.,.5,.05,'Beton',n=6)
b.draw('Lodowisko Spodek',0,0,0)


group('12  •  Strefa Kultury')
STREFA = -.3


def ktw(b, x, d, turn, bryly, prazki, share=.1, pietro=.27):
    """A stack of black glass boxes pushed out of line, striped with dark concrete."""
    q0 = Bryla(b,x,d,0.,turn)
    for z0,z1,du,dv,w,l in bryly:
        q = Bryla(q0,du,dv,z0)
        h, n = z1-z0, round((z1-z0)/pietro)
        q.block(0,0,h/2-.1*(z0 == 0),w,l,h+.2*(z0 == 0),'Czarne szkło')
        for f,L in sciany(q,w,l):
            m = round(L/.17)
            for j in range(n):
                z = h*j/n
                if j:
                    f.face([(0.,-.008,z-.02),(L,-.008,z-.02),(L,-.008,z+.02),(0.,-.008,z+.02)],'Siatka')
                biura = los.random() < .22        # some floors work late
                for i in range(m):
                    if los.random() < (.6 if biura else share):
                        f.face([(L*i/m+.02,-.006,z+.045),(L*(i+1)/m-.02,-.006,z+.045),(L*(i+1)/m-.02,-.006,z+h/n-.04),(L*i/m+.02,-.006,z+h/n-.04)],
                               'Czarne szkło zapalone')
            for i in range(m+1):
                if i in (0,m) or los.random() < prazki:
                    f.block(min(max(L*i/m,.031),L-.031),-.012,h/2-.01,.05,.035,h-.03,'Pręt')
        q.block(0,0,h-.03,w+.05,l+.05,.09,'Siatka')
        q.block(0,0,h+.02,w-.1,l-.1,.04,'Papa')
    z = bryly[-1][1]
    q = Bryla(q0,bryly[-1][2],bryly[-1][3],z)
    w, l = bryly[-1][4:]
    for f,L in sciany(q,w,l):                   # the plant floor hides behind expanded metal
        f.block(L/2,.02,.16,L,.03,.36,'Siatka')
    q.block(.1*w,.1*l,.15,.5*w,.5*l,.3,'Pręt')
    plots.reserve(x,d,3.4,3.2,turn,fixed=True)


b = city_parts()
ktw(b,-6.1,14.6,STREFA,((0.,2.15,.12,.05,2.5,2.3),(2.15,5.1,-.2,-.16,2.5,2.3),(5.1,7.95,.16,.06,2.5,2.3)),.55)
ktw(b,-2.2,13.3,STREFA,((0.,1.5,-.1,.05,2.5,2.2),(1.5,4.05,.18,-.14,2.5,2.2)),.55)
q = Bryla(b,-4.1,12.6,0.,STREFA)
q.block(0,0,.16,6.4,.4,.32,'Czarne szkło')
q.block(0,0,.34,6.6,.6,.04,'Siatka')
b.draw('KTW',0,0,0)

# The congress centre: a black box whose lawn sinks to a path between its halves.
b, zielen = city_parts(), city_parts()
MCK, MW, ML, MH = (-13.7,9.3), 10.6, 6., 1.5
q, g = Bryla(b,*MCK,0.,-.36), Bryla(zielen,*MCK,0.,-.36)


def dolina(u, v):
    """The height of the roof. The valley crosses it from the front right to the back left."""
    p = abs((u*.5+v*1.02)-.25*sin(.6*u))/1.12
    return .34+(MH-.34)*min(1.,max(0.,(p-.42)/1.9))**.9


nu, nv = 40, 24
dol = [[(MW*(i/nu-.5),ML*(j/nv-.5)) for j in range(nv+1)] for i in range(nu+1)]
for i in range(nu):
    for j in range(nv):
        r = dol[i][j],dol[i+1][j],dol[i+1][j+1],dol[i][j+1]
        s = sum(u for u,_ in r)/4,sum(v for _,v in r)/4
        sciezka = dolina(*s) < .36
        (q if sciezka else g).face([(u,v,dolina(u,v)) for u,v in r],'Płyty' if sciezka else 'Trawa')
for p in (.78,1.14,1.5,1.86,2.22):            # rows of steps to sit on, on both slopes
    for s in (-1,1):
        rzad = [(MW*(i/60-.5),(s*1.12*p+.25*sin(.6*MW*(i/60-.5))-.5*MW*(i/60-.5))/1.02) for i in range(61)]
        for (a,c),(e,f) in zip(rzad,rzad[1:]):
            if max(abs(c),abs(f)) < ML/2-.12:
                q.face([(a,c-.045,dolina(a,c-.045)+.02),(e,f-.045,dolina(e,f-.045)+.02),(e,f+.045,dolina(e,f+.045)+.03),(a,c+.045,dolina(a,c+.045)+.03)],'Beton')
brzegi = ([dol[i][0] for i in range(nu+1)],[dol[nu][j] for j in range(nv+1)],[dol[i][nv] for i in range(nu,-1,-1)],[dol[0][j] for j in range(nv,-1,-1)])


def attyka(u, v):
    # The inside follows the slope down to the grass. Mitre the corners
    # by offsetting along both normals where two edges meet.
    x, y = u*(1.-.11/MW), v*(1.-.11/ML)
    return (u,v,dolina(u,v)+.07),(x,y,dolina(u,v)+.07),(x,y,dolina(x,y)-.035)


for linia in brzegi:
    for (a,c),(e,f) in zip(linia,linia[1:]):
        front0,tyl0,dol0 = attyka(a,c)
        front1,tyl1,dol1 = attyka(e,f)
        q.face([(a,c,-.2),(e,f,-.2),front1,front0],'Siatka')
        q.face([front0,front1,tyl1,tyl0],'Pręt')
        q.face([tyl0,tyl1,dol1,dol0],'Siatka')
        x, y = (a+e)/2,(c+f)/2
        L = hypot(e-a,f-c)
        o = (f-c)/L*.02,-(e-a)/L*.02
        z = dolina(x,y)
        if z > .8:                            # glass and slats in the mesh
            q.face([(a+o[0],c+o[1],.1),(e+o[0],f+o[1],.1),(e+o[0],f+o[1],.42),(a+o[0],c+o[1],.42)],
                   'Czarne szkło zapalone' if los.random() < .4 else 'Czarne szkło')
            q.tube((a+o[0],c+o[1],.42),(a+o[0],c+o[1],z+.05),.014,'Pręt',n=3)
for u,v in ((-3.9,-1.4),(-2.5,-1.9),(3.6,1.4),(2.2,1.9)):
    q.block(u,v,MH+.05,.7,.5,.16,'Siatka')
    q.block(u,v,MH+.135,.6,.4,.02,'cool')
b.draw('MCK',0,0,0)
zielen.draw('Sloping meadow',0,0,0)
plots.reserve(*MCK,MW+.4,ML+.4,-.36,fixed=True)

# The radio orchestra: brick piers all the way round, the black hall rising out of the middle.
b = city_parts()
NOSPR = (-14.8,17.8)
q = Bryla(b,*NOSPR,0.,STREFA)
NW, NL, NH = 6.8,4.8,1.62
q.block(0,0,NH/2-.1,NW-.24,NL-.24,NH+.1,'Czarne szkło')
q.block(0,0,NH-.06,NW,NL,.26,'Cegła NOSPR')
q.block(0,0,NH+.08,NW-.12,NL-.12,.03,'Papa')
q.block(0,0,.06,NW+.1,NL+.1,.12,'Beton')
for f,L in sciany(q,NW,NL):
    n = round(L/.3)
    for i in range(n+1):
        f.block(min(max(L*i/n,.06),L-.06),.08,NH/2,.12,.2,NH,'Cegła NOSPR')
        if i < n:
            for j in range(4):
                f.face([(L*i/n+.07,.105,.16+.36*j),(L*(i+1)/n-.07,.105,.16+.36*j),(L*(i+1)/n-.07,.105,.42+.36*j),(L*i/n+.07,.105,.42+.36*j)],
                       'Czarne szkło zapalone' if los.random() < .45 else 'Czarne szkło')
                f.block(L*(i+.5)/n,.1,.49+.36*j,L/n,.05,.05,'Cegła')
q.block(0,.1,2.05,3.6,2.5,1.,'Siatka')
q.block(0,.1,2.57,3.7,2.6,.05,'Pręt')
for u in (-2.8,-2.2,2.2,2.8):
    for v in (-1.5,-.5,.5,1.5):
        q.block(u,v,NH+.14,.36,.6,.12,'Blacha')
        q.block(u,v,NH+.205,.3,.52,.02,'cool')
b.draw('NOSPR',0,0,0)
plots.reserve(*NOSPR,NW+.5,NL+.5,STREFA,fixed=True)

# The Silesian Museum: glass boxes that light its galleries under ground, and the winding tower of the old mine.
b = city_parts()
for x,d,w,l,h in ((-21.9,12.2,1.1,1.,1.15),(-20.6,17.6,1.5,1.2,1.5),(-22.6,16.9,1.2,1.4,1.05),(-19.7,12.1,.8,.8,.8),(-23.8,14.2,1.4,1.1,1.3)):
    q = Bryla(b,x,d,0.,STREFA)
    q.block(0,0,h/2,w,l,h,'Szkło muzeum')
    for f,L in sciany(q,w,l):
        for i in range(round(L/.2)+1):
            f.block(min(max(L*i/round(L/.2),.016),L-.016),-.013,h/2,.022,.02,h-.012,'Biel')
        for z in (.02,.36*h,.7*h,h-.01):
            f.block(L/2,-.006,z,L,.02,.024,'Biel')
    plots.reserve(x,d,w+.3,l+.3,STREFA,fixed=True)
familok(b,-22.4,20.,STREFA,3.2,1.5,2)
b.draw('Muzeum Śląskie',0,0,0)
bd.put(bd.headframe(4.1,tone='8d4a3c'),'Muzeum Śląskie • wieża wyciągowa',-20.9,14.7,0.,pi+.5)
plots.reserve(-21.6,14.7,3.6,1.6,.5,fixed=True)


group('13  •  Rondo Ziętka')
b = city_parts()
pierscien(b,*RONDO,[(RI-.35,.1),(.2,.12)],'Trawa jasna',36)
b.draw('Allée',0,0,0)
b = city_parts()
TX, TD = ALEJA.at(KRAJ,0.)[:2]
TOR = Droga([(TX,TD),(RONDO[0]-.55,RONDO[1]-1.6),(RONDO[0]-.62,RONDO[1]),(RONDO[0]-.3,RONDO[1]+2.),RYNEK.at(1.4)[:2]])
pas(b,TOR,kroki(0.,TOR.length,.4),[(-.55,.06),(-.55,.125),(.55,.125),(.55,.06)],'Płyty')
for t in TORY:
    for u in (t-.085,t+.085):
        pas(b,TOR,kroki(0.,TOR.length,.4),[(u-.016,.132),(u+.016,.132)],'Szyna')
gx, gd = RONDO[0]+.72,RONDO[1]+.05          # Rondo Sztuki
lathe(b,gx,gd,[(.1,.98),(.2,.98)],'Beton',28)
lathe(b,gx,gd,[(.2,.88),(.58,.92)],'Szkło Ronda',28,caps=False)
lathe(b,gx,gd,[(.58,1.02),(.66,1.04),(.68,.96)],'Biel',28)
lathe(b,gx,gd,[(.68,.8),(.84,.7),(.97,.46),(1.03,.1)],'Szkło Ronda',28)
for i in range(28):
    a = tau*i/28
    b.vertical(gx+.92*cos(a),gd+.92*sin(a),.18,.6,.014,'Biel',n=4)
    b.tube((gx+.8*cos(a),gd+.8*sin(a),.69),(gx+.46*cos(a),gd+.46*sin(a),.98),.012,'Biel',n=3)
b.draw('Rondo Sztuki',0,0,0)
plots.reserve(*RONDO,2*RO+.6,2*RO+.6,fixed=True)

# The monument to the Silesian uprisings: three wings that lean out from one foot.
b = city_parts()
POMNIK = (4.5,20.4)
lathe(b,*POMNIK,[(-.1,1.7),(.1,1.7),(.1,1.35),(.22,1.35)],'Beton',32)


def skrzydlo(b, x, d, z, turn, h):
    """One wing: broad feathers step up its back towards the tip."""
    q = Bryla(b,x,d,z,turn,h)
    przod = [(.06,0.),(.12,.2),(.22,.42),(.36,.64),(.52,.84),(.66,1.)]
    pior = [(.24,0.),(.43,.1),(.4,.15),(.63,.28),(.59,.33),(.79,.47),(.73,.53),(.88,.68),(.8,.74),(.86,.9)]
    n = 9
    def krzywa(p, t):
        s = t*(len(p)-1)
        i = min(int(s),len(p)-2)
        return tuple(a+(c-a)*(s-i) for a,c in zip(p[i],p[i+1]))
    for i in range(n):
        a, c, e, f = krzywa(przod,i/n),krzywa(przod,(i+1)/n),krzywa(pior,(i+.12)/n),krzywa(pior,(i+1)/n)
        k = .055*(1-.55*i/n)
        rows = [[(u,s*k*g,w) for u,w in (a,e,f,c)] for s,g in ((-1,1.),(1,1.))]
        b0, b1 = rows
        q.face(b0,'Brąz'), q.face(b1[::-1],'Brąz')
        for j in range(4):
            q.face([b0[(j+1)%4],b0[j],b1[j],b1[(j+1)%4]],'Brąz')
        for s in (-1,1):                     # a groove between the feathers
            q.tube((a[0],s*k,a[1]),(e[0],s*k,e[1]),.012,'bronze',n=3)


for a in (1.31,3.4,5.5):
    skrzydlo(b,*POMNIK,.2,a,2.5)
b.draw('Pomnik Powstańców Śląskich',0,0,0)
plots.reserve(*POMNIK,4.4,4.4,fixed=True)


group('14  •  Koszutka')
b = city_parts()
# (depth at the avenue, offset from it, along it or across, length, depth of the house, storeys, plaster)
DOMY = ((-17.6,4.1,1,8.6,1.35,4,'Tynk krem',True),(-17.8,10.,1,8.2,1.3,4,'Tynk ochra',False),(-17.4,16.,1,8.4,1.3,4,'Tynk szary',False),
        (-31.2,4.1,1,9.2,1.35,4,'Tynk ochra',True),(-28.2,11.6,0,7.6,1.3,4,'Tynk krem',False),(-34.4,11.6,0,7.6,1.3,3,'Tynk biel',False),(-31.2,18.,1,9.,1.3,4,'Tynk oliwka',False),
        (-45.,4.1,1,9.6,1.35,4,'Tynk krem',True),(-45.,10.2,1,9.,1.3,4,'Tynk róż',False),(-45.,16.4,1,9.,1.3,4,'Tynk szary',False),
        (-59.,4.1,1,9.,1.35,4,'Tynk biel',True),(-59.,10.4,1,9.,1.3,4,'Tynk ochra',False),
        (-59.,16.4,1,9.,1.3,4,'Tynk krem',False),(-46.,22.4,1,8.4,1.3,4,'Tynk biel',False),(-60.,22.4,1,8.4,1.3,4,'Tynk szary',False),
        (-31.2,-4.1,1,9.2,1.35,5,'Tynk biel',True),(-45.,-4.1,1,9.6,1.35,5,'Tynk ochra',True),(-59.,-4.1,1,9.,1.35,5,'Tynk krem',True),
        (-41.8,-11.6,0,7.4,1.3,4,'Tynk krem',False),(-48.4,-11.6,0,7.4,1.3,4,'Tynk szary',False),(-59.,-10.,1,9.,1.3,4,'Tynk oliwka',False))
for d0,u,wzdluz,w,l,n,tynk,sklepy in DOMY:
    x, d, h = at_aleja(d0,u)
    blok(b,x,d,h if wzdluz else h-pi/2,w,l,n,tynk,los.choice(('Dachówka','Dachówka','Dachówka ciemna','Dachówka stara')),sklepy)
b.draw('Koszutka',0,0,0)
b = city_parts()
for d0,u,wzdluz,w,l,n,tone in ((-18.6,-5.6,0,5.6,2.,4,'Tynk biel'),(-20.2,-13.,0,5.,1.8,6,'Tynk szary'),(-31.,-10.6,0,5.4,2.2,4,'Tynk krem'),
                               (-61.,-18.,0,3.,2.4,9,'Tynk biel')):
    x, d, h = at_aleja(d0,u)
    biurowiec(b,x,d,h if wzdluz else h-pi/2,w,l,n,tone)
b.draw('Aleja Korfantego • biura',0,0,0)
b = city_parts()
for x,d,t,w in ((-17.8,-20.4,-.2,3.6),(-15.7,-25.,-.2,4.2),(-17.6,-30.,-.2,3.6),(-21.4,-15.4,-.2,3.6)):
    familok(b,x,d,t,w,1.5)
b.draw('Bogucice • familoki',0,0,0)
b = city_parts()
biurowiec(b,17.6,7.,-.2,6.6,2.,5,'Tynk krem')
biurowiec(b,14.2,-5.6,-.2,2.6,2.2,8,'Tynk biel')
biurowiec(b,13.2,9.5,-.2,2.5,1.9,9,'Tynk szary',.6)
biurowiec(b,18.6,-10.,-.2,5.4,1.8,2,'Tynk biel',.66,.5)
blok(b,20.6,-5.,-.2,6.4,1.4,4,'Tynk ochra','Dachówka ciemna')
x, d, h = at_aleja(-4.,4.6)
biurowiec(b,x,d,h,5.6,1.7,5,'Tynk szary')
b.draw('Plac Grunwaldzki • domy',0,0,0)


group('15  •  Podwórka, parkingi i Plac Grunwaldzki')
b, sciezki, parkingi = city_parts(), city_parts(), city_parts()
SADZIC = []                               # trees for the courtyards: (x, d, height)
LAKIER = ('b23a33','e9e6df','2d3f59','8b9198','3b3d42','e4e2dc','4c6b58','c9ccce','7f8e9c')
ruch = Random(9)


def miejsce(q, u, v):
    """From the axes of a frame that stands in the scene to (x, d)."""
    return q.at[0]+q.c*u-q.s*v, q.at[1]+q.s*u+q.c*v


def petla(q, a, c, w, m='Żwir', n=44, z=.012):
    """A path of width w round a rectangle with soft corners, a and c from its middle."""
    def p(t, o):
        x, y = cos(t),sin(t)
        return copysign(abs(x)**.55,x)*(a+o),copysign(abs(y)**.55,y)*(c+o),z
    for i in range(n):
        t, e = tau*i/n,tau*(i+1)/n
        q.face([p(t,w/2),p(e,w/2),p(e,-w/2),p(t,-w/2)],m)


def sciezka(q, u0, v0, u1, v1, w, m='Żwir', z=.014):
    L = hypot(u1-u0,v1-v0)
    e, f = (u1-u0)/L*w/2,(v1-v0)/L*w/2
    q.face([(u0+f,v0-e,z),(u1+f,v1-e,z),(u1-f,v1+e,z),(u0-f,v0+e,z)],m)


def zywoplot(q, u0, v0, u1, v1, w=.13, h=.15):
    """A clipped hedge in short uneven lengths."""
    L = hypot(u1-u0,v1-v0)
    p, n = Bryla(q,u0,v0,0.,atan2(v1-v0,u1-u0)), max(1,round(L/.34))
    for i in range(n):
        p.block(L*(i+.5)/n,los.uniform(-.012,.012),.45*h,L/n+.02,w*los.uniform(.86,1.12),h*los.uniform(1.,1.25),'Żywopłot')


def lawka(q, u, v, t=0.):
    p = Bryla(q,u,v,0.,t)
    p.block(0,0,.062,.26,.07,.014,'timber')
    p.block(0,.04,.105,.26,.014,.06,'timber')
    for s in (-1,1):
        p.block(.1*s,.01,.03,.016,.07,.06,'Pręt')


def plac_zabaw(q, u, v, r=.66):
    """Swings, a slide and a sandpit on red grit."""
    p = Bryla(q,u,v)
    p.face([(r*cos(tau*i/20),r*sin(tau*i/20),.02) for i in range(20)],'Mączka')
    for x in (-.36,.04):
        for s in (-1,1):
            p.tube((x,.24-.1*s,0.),(x,.24,.3),.014,'Czerwień',n=4)
    p.tube((-.36,.24,.3),(.04,.24,.3),.014,'Czerwień',n=4)
    for x in (-.24,-.09):
        p.tube((x,.24,.3),(x,.2,.1),.006,'Pręt',n=3)
        p.block(x,.2,.095,.07,.04,.014,'timber')
    for x in (.24,.38):
        for y in (-.02,.12):
            p.vertical(x,y,0.,.4,.012,'Niebieski',n=4)
    p.block(.31,.05,.24,.16,.16,.02,'Niebieski')
    p.add([(.22,-.04,.4),(.4,-.04,.4),(.4,.14,.4),(.22,.14,.4),(.31,.05,.5)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Czerwień')
    p.face([(.25,-.42,.04),(.37,-.42,.04),(.37,-.03,.25),(.25,-.03,.25)],'Żółty')
    p.block(-.2,-.26,.03,.36,.3,.06,'timber')
    p.block(-.2,-.26,.062,.3,.24,.01,'Piasek')
    plots.reserve(*miejsce(q,u,v),1.2,1.2,fixed=True)


def trzepak(q, u, v):
    """The frame for beating carpets, and for hanging upside down from."""
    for x in (-.12,.12):
        q.vertical(u+x,v,0.,.21,.012,'Niebieski',n=4)
    for z in (.21,.13):
        q.tube((u-.12,v,z),(u+.12,v,z),.01,'Niebieski',n=4)


def garaze(q, u, v, n):
    q.block(u,v,.13,.34*n,.6,.3,'Tynk szary')
    q.block(u,v,.29,.34*n+.06,.66,.03,'Papa')
    for i in range(n):
        x = u+.34*(i+.5-n/2)
        q.face([(x-.13,v-.306,.01),(x+.13,v-.306,.01),(x+.13,v-.306,.22),(x-.13,v-.306,.22)],los.choice(('4f7f92','8d9a56','a65b45','b9b2a4','6b7d8c')))
    plots.reserve(*miejsce(q,u,v),.34*n+.2,.8,atan2(q.s,q.c),fixed=True)


def autko(b, x, d, h, kolor=None, k=.5, z=.055):
    """A simple car for the middle distance: two lofted shells, lamps and dark wheels."""
    q, kolor = Bryla(b,x,d,z,h,k), kolor or ruch.choice(LAKIER)
    def pudlo(rows, m):
        rings(q,[[(o+a*l,c*w,t) for a,c in ((-1,-.8),(-.92,-1),(.9,-1),(1,-.75),(1,.75),(.9,1),(-.92,1),(-1,.8))]
                 for o,l,w,t in rows],m)
    pudlo([(0,.49,.195,.05),(0,.5,.2,.13),(-.01,.47,.19,.19)],kolor)
    pudlo([(-.05,.34,.175,.19),(-.07,.23,.145,.31)],'cool')
    q.block(-.07,0,.318,.46,.28,.016,kolor)
    for s in (-1,1):
        for v in (-.13,.13):
            q.block(.495*s,v,.125,.02,.07,.045,'opal' if s > 0 else 'b43020')
        for u in (-.31,.31):
            q.block(u,.185*s,.06,.17,.05,.12,'iron')


def parking(x, d, turn, n, rzedy, gestosc=.6, w=.31, l=.58):
    """Rows of n bays. rzedy holds (offset, direction) of the noses, on one sheet of asphalt."""
    q, p = Bryla(parkingi,x,d,0.,turn), Bryla(b,x,d,0.,turn)
    lo, hi = min(v for v,_ in rzedy)-.5*l-.08,max(v for v,_ in rzedy)+.5*l+.08
    e = n*w/2+.12
    for i in range(8):
        q.face([(-e+e*i/4,lo,.02),(-e+e*(i+1)/4,lo,.02),(-e+e*(i+1)/4,hi,.02),(-e+e*i/4,hi,.02)],'Asfalt')
    for v,s in rzedy:
        for i in range(n+1):
            u = (i-n/2)*w
            q.face([(u-.012,v-l/2,.027),(u+.012,v-l/2,.027),(u+.012,v+l/2,.027),(u-.012,v+l/2,.027)],'Linia')
            if i < n and ruch.random() < gestosc:
                autko(b,*miejsce(p,u+w/2,v+ruch.uniform(-.03,.03)),turn+s*pi/2,k=.46,z=.025)
    plots.reserve(*miejsce(q,0.,(lo+hi)/2),2*e,hi-lo,turn,fixed=True)


def podworko(d0, u0, w, l, zabawa=(0.,0.), drzewa=9):
    """A courtyard between the blocks. d0 and u0 are its place on the avenue, w its width across it."""
    x, d, h = at_aleja(d0,u0)
    q, p = Bryla(sciezki,x,d,0.,h-pi/2), Bryla(b,x,d,0.,h-pi/2)
    a, c = w/2-.36,l/2-.42
    petla(q,a,c,.2)
    sciezka(q,-a,0.,a,0.,.2,z=.016) if l > w else sciezka(q,0.,-c,0.,c,.2,z=.016)
    if zabawa:
        plac_zabaw(p,*zabawa)
    s = -1 if zabawa and zabawa[1] > 0 else 1
    trzepak(p,.5*a,s*.62*c)
    for u,v,t in ((-.62*a,.18,0.),(.55*a,-.2,pi),(-.2*a,s*.8*c,0.),(.8*a,s*.4*c,-pi/2)):
        lawka(p,u,v,t)
    zywoplot(p,-w/2+.02,-l/2+.5,-w/2+.02,l/2-.5)
    zywoplot(p,w/2-.02,-l/2+.5,w/2-.02,l/2-.5)
    for i in range(drzewa):
        t = tau*(i+.5)/drzewa+ogrod.uniform(-.2,.2)
        r = .62 if i%2 else .4
        SADZIC.append((*miejsce(q,copysign(abs(cos(t))**.6,cos(t))*(a+.0)*r*1.12,copysign(abs(sin(t))**.6,sin(t))*c*r*1.2),ogrod.uniform(1.35,1.95)))
    for u in (-w/2+.36,w/2-.36):              # along the walls
        for v in kroki(-l/2+.7,l/2-.7,2.1):
            if ogrod.random() < .55:
                SADZIC.append((*miejsce(q,u*.93,v),ogrod.uniform(.95,1.35)))


ogrod = Random(77)
for d0,u0,w,l,zabawa,n in ((-17.7,7.05,4.2,7.6,(0.,-1.6),9),(-17.6,13.,4.4,7.6,(0.,2.),9),(-31.3,12.,6.6,4.2,(-1.5,0.),9),(-31.2,6.4,2.4,8.2,None,6),
                           (-45.,7.15,4.4,8.8,(0.,2.4),10),(-45.,13.3,4.6,8.6,(0.,-2.4),10),(-59.,7.3,4.4,8.2,(0.,-1.),9),(-52.,19.4,3.8,7.,None,8),
                           (-45.1,-11.6,7.,4.8,(1.4,0.),10),(-31.,-6.4,2.6,8.2,None,6),(-45.,-6.4,2.4,8.6,None,5),(-59.,-7.1,4.2,8.2,(0.,1.),8)):
    podworko(d0,u0,w,l,zabawa,drzewa=n)
for d0,u,n,rzedy,g in ((-21.8,-8.6,28,((-.62,1),(.62,-1)),.62),(-26.4,-10.6,17,((0.,1),),.7),(-34.9,-10.6,18,((-.6,1),(.6,-1)),.6),
                       (-36.6,11.6,20,((0.,1),),.75),(-26.6,11.6,20,((0.,-1),),.7),(-50.4,-11.6,20,((0.,1),),.7),(-39.9,-11.6,18,((0.,-1),),.7)):
    x, d, h = at_aleja(d0,u)
    parking(x,d,h-pi/2,n,rzedy,g)
parking(-15.2,-8.3,-.08,24,((-1.25,1),(-.05,-1),(.58,1)),.62)      # for the guests of the arena
for d0,u,t in ((-14.4,8.6,0.),(-49.2,13.2,0.),(-36.3,-15.6,0.)):
    x, d, h = at_aleja(d0,u)
    garaze(Bryla(b,x,d,0.,h-pi/2+t),0.,0.,9)

# Plac Grunwaldzki, a park with a fountain and the busts of Silesian artists.
PLAC = Bryla(b,14.2,1.6,0.,-.2)
q = Bryla(sciezki,14.2,1.6,0.,-.2)
q.face([(1.25*cos(tau*i/32),1.25*sin(tau*i/32),.02) for i in range(32)],'Płyty')
petla(q,2.7,2.3,.26)
for i in range(6):
    a = tau*i/6+.3
    sciezka(q,1.2*cos(a),1.2*sin(a),2.62*cos(a),2.3*sin(a),.26)
lathe(PLAC,0,0,[(0.,.74),(.13,.74),(.13,.64),(.07,.64)],'Beton',28,caps=False)
PLAC.face([(.65*cos(tau*i/28),.65*sin(tau*i/28),.1) for i in range(28)],'Woda')
lathe(PLAC,0,0,[(.0,.14),(.24,.1),(.27,.24),(.3,.24)],'Beton',14)
for i in range(10):
    a = tau*i/10+.15
    PLAC.block(1.62*cos(a),1.5*sin(a),.1,.1,.1,.22,'Beton')
    PLAC.vertical(1.62*cos(a),1.5*sin(a),.2,.3,.035,'bronze',.028,n=7)
    PLAC.vertical(1.62*cos(a),1.5*sin(a),.3,.36,.026,'bronze',.02,n=7)
    lawka(PLAC,1.12*cos(a+.3),1.12*sin(a+.3),a+.3+pi/2)
plots.reserve(14.2,1.6,3.6,3.4,-.2,fixed=True)
for i in range(16):
    a = tau*i/16
    SADZIC.append((*miejsce(q,(2.15+.95*(i%2))*cos(a),(2.+.75*(i%2))*sin(a)),ogrod.uniform(1.1,1.6)))
parking(19.8,1.6,-.2,11,((-.62,1),(.62,-1)),.7)

# Paving of the Culture Zone, and the lawn with the monument.
q = Bryla(sciezki,-4.3,13.3,0.,STREFA)
for i in range(12):
    q.face([(-5.6+i,-2.1,.008),(-4.6+i,-2.1,.008),(-4.6+i,2.3,.008),(-5.6+i,2.3,.008)],'Płyty')
plac(sciezki,[(-10.6,2.2),(-8.8,2.8),(-6.6,9.6),(-8.6,10.6)],.01,'Płyty',5)
plac(sciezki,[(-19.8,13.9),(-10.6,11.6),(-9.8,14.2),(-11.4,15.8)],.006,'Kostka',5)
for punkty in ([(-19.6,-6.4),(-19.9,-2.),(-17.4,3.4),(-13.,4.6),(-9.4,4.4)],[(-22.,4.4),(-20.6,8.6),(-21.,12.4)],[(-20.6,8.6),(-17.4,4.2)],
               [(-22.4,14.6),(-19.4,15.4),(-17.6,13.4)],[(9.6,-8.4),(12.2,-7.),(13.,-2.6),(13.4,-.8)],[(17.,1.6),(18.6,3.6),(14.4,4.6)],[(9.7,2.2),(11.6,2.4)],
               [(-1.4,19.4),(1.2,20.6),(2.2,20.6)]):
    pas(sciezki,Droga(punkty),kroki(0.,Droga(punkty).length,.8),[(-.17,.013),(.17,.013)],'Żwir')
q = Bryla(sciezki,*POMNIK)
pierscien(sciezki,*POMNIK,[(2.5,.02),(1.7,.03)],'Płyty',40)
for a,l in ((-.95,5.),(.15,3.6),(-2.3,3.4),(2.7,3.6)):
    sciezka(q,2.4*cos(a),2.4*sin(a),l*cos(a),l*sin(a),.5,'Płyty')
for i in range(8):
    a = tau*i/8+.2
    lawka(Bryla(b,*POMNIK),2.66*cos(a),2.66*sin(a),a-pi/2)
for i in range(9):
    a = tau*i/9+.45
    SADZIC.append((POMNIK[0]+3.5*cos(a),POMNIK[1]+3.*sin(a),ogrod.uniform(1.,1.35)))
b.draw('Podwórka',0,0,0)
sciezki.draw('Gravel',0,0,0)
parkingi.draw('Service lane',0,0,0)


group('16  •  Śródmieście')
town.avenue([RYNEK.at(s)[:2] for s in kroki(0.,RYNEK.length,4.)],3.2,lamps=True)
for x,d,w,l,t in ((*POMNIK,5.6,6.,0.),(*NOSPR,8.,6.4,STREFA),(-6.1,14.6,4.4,4.2,STREFA),(-2.2,13.3,4.4,4.,STREFA),(-21.4,15.6,7.,9.,0.)):
    town.reserve(x,d,w,l,t)
town.put(bd.skyscraper(3.7,10.6,1.15,style='slab',tone='e9e1d2',pitch=.21,storey=.235,lit=.42),16.2,24.6,2.02,name='Superjednostka')
town.put(bd.skyscraper(5.6,1.9,1.7,style='ribbon',crown='steps',tone='c8ced2',pitch=.2,storey=.19,lit=.4),*town.spot(1.05,.461),-.17,name='Altus')
town.put(bd.skyscraper(2.9,2.4,.9,style='slab',tone='d9cbb4',pitch=.17,storey=.19,lit=.4),*town.spot(-1.5,.4655),-.17,name='Hotel Katowice')
town.put(bd.church(4.7,1,wall='stone',roof='slate',head='spire',cap='copper',slim=.9),*town.spot(-8.6,.452),.5,name='Kościół Mariacki',flood=.35)
town.put(bd.domed(3.5,wall='stone',cap='copper',wings=1.3),*town.spot(7.4,.4425),-.17,name='Katedra Chrystusa Króla',flood=.35)
town.put(bd.skyscraper(4.1,2.9,1.,style='slab',tone='d8d8d2',pitch=.17,storey=.18,lit=.42),*town.spot(18.4,.468),-.17,name='Haperowiec')
for u in (20.3,21.9):
    town.put(bd.skyscraper(4.6,1.25,style='glass',tone='7f8f9d',pitch=.16,storey=.18,lit=.4),*town.spot(u,.459),-.17,name='Stalexport')
town.put(bd.skyscraper(2.8,1.4,1.1,style='stone',tone='cdb690',pitch=.15,storey=.17,lit=.4),*town.spot(12.4,.451),-.17,name='Drapacz Chmur')
for u,top in ((-21.6,.456),(-19.4,.452),(-17.4,.4545),(-20.4,.446),(-18.3,.4435)):
    town.put(bd.skyscraper(3.9*town.size(town.spot(u,top)[1])/.72,1.05,1.05,style='slab',tone=los.choice(('e6d6bb','d5dcdc','e4c49c')),
                           pitch=.13,storey=.15,lit=.42),*town.spot(u,top),.35,name='Osiedle Gwiazdy')
for u,top,h in ((-13.6,.434,2.5),(3.6,.4315,1.9),(13.2,.4335,2.4),(16.4,.431,1.8)):
    town.put(bd.headframe(h,tone='8d5142'),*town.spot(u,top),pi*(u > 0)+.2,name='Szyb')
for u,top,h,steam in ((-14.7,.4315,3.1,2.6),(-12.1,.431,2.6,0.),(4.9,.429,2.3,0.),(5.7,.4292,2.9,2.4),(11.9,.4305,3.2,0.),(14.6,.4305,2.7,0.)):
    town.put(bd.chimney(h,steam=steam),*town.spot(u,top),name='Komin')


def za_droga(x, d):
    """The town starts beyond the expressway and the right-hand side of the avenue."""
    droga = ROZDZIENSKIEGO if x < 8.9 else CHORZOWSKA
    return d > droga.at(droga.cross(x,0))[1]+1.7 and hypot(x-RONDO[0],d-RONDO[1]) > RO+1. and not (-.6 < x < 7.9 and d < 24.)


def dzielnica(x, d):
    """Tenements round the market, slab estates and gardens farther out, pits and woods at the edge."""
    r, u = town.rng.random(), x*distance/(distance+d)
    if d < 32:
        return 'quarter' if r < .74 else 'park' if r < .9 else 'square'
    if d < 58 and -12 < u < 14:
        return 'quarter' if r < .9 else 'park'
    if d < 72:
        return 'quarter' if r < .45 else 'estate' if r < .7 else 'villas' if r < .88 else 'park'
    return ('copse','villas','copse','estate','field','industry','copse')[int(7*r)]


town.fill(dzielnica,walls=('ead9b8','dccfba','d9a77c','e6c49a','cfc8bc','b7705a','c9d0cb'),roofs=('a4553f','b9694a','7b7680','8c5745'),
          roof=('gable','hip','flat','mansard'),lamps=0,glow=1.3,lit=.34,slabs=(5,6,8,11),where=za_droga)
osa = bd._walk([RYNEK.at(s)[:2] for s in kroki(0.,RYNEK.length,4.)],1.2)
for u0,u1,rise,tone in ((-.5,.5,.1,'cbbfae'),(-.4,-.35,.115,'6b6260'),(-.23,-.18,.115,'6b6260'),(.18,.23,.115,'6b6260'),(.35,.4,.115,'6b6260')):
    town._strip(osa,u0,u1,rise,bd._matter(tone,town.haze,town.sky))
town.stats()
b = city_parts()                             # traffic on the way to the market square
for s in kroki(RYNEK.cross(25.,1),RYNEK.cross(58.,1),1.5):
    for u in (-.74,.74):
        d = RYNEK.at(s)[1]
        k = town.size(d)
        x, d, h = RYNEK.at(s+ruch.uniform(-.4,.4),u*k)
        if ruch.random() < .55:
            autko(b,x,d,h+(pi if u < 0 else 0.),k=.5*k,z=town.base(d)+.085*k)
b.draw('Rynek • auta',0,0,0)


group('17  •  Beskidy i Tatry')
bd.mountains('Tatry',[(-40,.1),(-12,.2),(-8.6,.5),(-7.,.95),(-5.9,1.2),(-5.2,1.02),(-4.4,1.7),(-3.95,1.46),(-3.4,1.84),(-3.,1.58),(-2.55,1.98),(-2.2,1.7),
                      (-1.85,1.9),(-1.5,1.6),(-1.1,1.74),(-.7,1.42),(-.2,1.62),(.4,1.3),(1.2,1.42),(2.2,1.1),(3.4,1.),(5.,.5),(9.,.2),(40,.1)],
             d=205.,foot=.4185,haze=.55,rugged=1.,detail=.75,snow=1.,treeline=.2,rock=('8c8ea2','686b85'),cover=('8b94a0','98a0a6'),sky=.2,seed=12)
bd.mountains('Beskidy',[(-40,.6),(-30,.72),(-24,.62),(-18.6,.8),(-14.6,.7),(-11.8,.86),(-9.,.74),(-6.6,.9),(-4.6,.82),(-2.8,1.),(-1.2,1.06),(-.1,1.42),
                        (.9,1.5),(1.9,1.56),(2.8,1.98),(3.6,2.3),(4.4,1.92),(5.4,1.36),(6.6,1.3),(7.6,1.68),(8.6,1.9),(9.6,1.6),(11.,1.24),(12.4,1.4),
                        (13.8,1.7),(15.2,2.14),(16.2,1.94),(17.2,1.86),(18.4,1.36),(19.4,1.24),(20.6,1.5),(22.,1.2),(25.,.9),(30.,.7),(40,.5)],
                       d=178.,foot=.4185,haze=.4,rugged=.45,detail=.75,soft=True,snow=2.12,treeline=1.1,rock=('c4c0be','9b9797'),cover=('55706e','76897a'),seed=5)
bd.hills('Lasy Murckowskie',[(-40,.62),(-31,.8),(-24,.55),(-17,.72),(-11,.5),(-6,.74),(-2.,.95),(2.,1.02),(6.,.8),(10,.52),(15,.66),(21,.85),(28,.6),(40,.5)],
         d=152.,foot=.4185,haze=.28,detail=.75,seed=8)
bd.hills('Lasy pszczyńskie',[(-40,.4),(-28,.3),(-20,.42),(-13,.24),(-7,.36),(-1.,.2),(5,.3),(11,.42),(17,.26),(24,.4),(40,.4)],
         d=132.,foot=.4192,haze=.17,detail=.8,seed=15,lights=60)


group('18  •  Drzewa')
kora = city_parts()
surface('Kora','6f5a48',.9,texture=('47372b',(5.,5.,3.),.02))
leaves.palette = [foliage('Liść '+t,t) for t in ('2f4a28','4c6c30','70903c','97ac4a','bcc45e','d6ae44','6c7e2e','557a3f')]
LISCIE = ((0,1,2),(0,1,2),(1,2,3),(0,7,2),(1,2,3),(1,7,3))
JESIEN = ((1,3,5),(2,4,5),(1,2,5))


def korona(c, r, h, ton, n, zwis=0.):
    """One mass of a crown: a dark faceted heart in a broken fringe of leaf sprays."""
    dark, mid, light = ton
    k = 6
    serce = [c+xyz(.76*r*cos(a),.76*r*sin(a),h*ogrod.uniform(-.16,.16)) for a in (i*tau/k+ogrod.random() for i in range(k))]
    low, top = c-up*h*.6, c+up*h*.62
    for p,q in zip(serce,serce[1:]+serce[:1]):
        leaves.face([low,q,p],dark)
        leaves.face([p,q,top],ogrod.choice((dark,mid,mid,light)))
    for i in range(n):
        a, t = i*2.399+ogrod.uniform(-.2,.2), ogrod.uniform(-.6,1.)
        reach = xyz(cos(a),sin(a),0)*r*sqrt(1-t*t)+up*h*t
        bud, tip = c+reach*.55, c+reach*ogrod.uniform(.98,1.22)-up*zwis*h*ogrod.uniform(.5,1.2)
        mid_ = bud.lerp(tip,.5)+up*h*.13
        v = xyz(-sin(a),cos(a),0)*r*ogrod.uniform(.17,.3)
        tone = ogrod.choice((mid,light,light,mid) if t > .1 else (mid,dark))
        leaves.face([bud,mid_+v,tip,mid_-v],tone)
        if i%2:
            for s in (-1,1):
                stem, end = mid_+v*s*.4, tip+s*v*ogrod.uniform(.6,1.1)+up*h*ogrod.uniform(-.11,.09)
                body, w = stem.lerp(end,.42)+up*h*.08, v*ogrod.uniform(.3,.55)
                leaves.face([stem,body+w,end,body-w],ogrod.choice((mid,tone,light)))


def drzewo(x, d, h, sire=1., ton=None, z=None):
    """A lime or a maple: a ring of low boughs and a smaller one on top. Coarser farther away."""
    z = teren(x,d) if z is None else z
    span = TreeSpan(x,d,z,leaves,kora)
    ton = ton or ogrod.choice(LISCIE)
    kora.tube((x,d,z-.1),(x+ogrod.uniform(-.03,.03)*h,d,z+.5*h),.034*h,'Kora',.016*h,n=5)
    casti = [(.2,.5,.215)]*5+[(.0,.68,.27)]+[(.12,.8,.18)]*3 if d < -8 else [(.19,.52,.25)]*3+[(.05,.76,.25)]
    turn = ogrod.uniform(0,tau)
    for i,(ven,nad,r) in enumerate(casti):
        a = turn+i*tau/(5 if d < -8 and i < 5 else 3)+ogrod.uniform(-.25,.25)
        ven, r = ven*h*sire*ogrod.uniform(.85,1.15), r*h*sire*ogrod.uniform(.88,1.14)
        korona(xyz(x+ven*cos(a),d+ven*sin(a),z+h*nad*ogrod.uniform(.96,1.04)),r,.86*r/sire**.5,ton,
               18 if d < -30 else 14 if d < -8 else 9)
    span.finish()


ULICE = [(ALEJA,A),(OLIMPIJSKA,1.05),(ROZDZIENSKIEGO,1.5),(CHORZOWSKA,1.5)]+[(u,.8) for u in BOCZNE]


def wolne(x, d, r):
    """Is there room for a crown beside the streets, the houses and the terraces?"""
    return (abs(x) < sirka(d)+5. and all(abs(way.near(x,d)[0]) > w+.55*r for way,w in ULICE)
            and hypot(x-SX,d-SD) > 6.6+r and plots.fits(x,d,1.5*r,1.5*r))


def szpaler(droga, s0, s1, krok, u, h, **jak):
    """A row of trees along a way."""
    for s in kroki(s0,s1,krok):
        x, d, _ = droga.at(s+ogrod.uniform(-.2,.2),u+ogrod.uniform(-.05,.05))
        k = h*ogrod.uniform(.86,1.14)
        if abs(x) < sirka(d)+2. and plots.fits(x,d,.4*k,.4*k) and all(way is droga or abs(way.near(x,d)[0]) > w for way,w in ULICE):
            drzewo(x,d,k,**jak)


def gaj(count, x0, x1, d0, d1, h, odstep, druh=drzewo, ok=lambda x,d: True):
    """A loose stand of trees."""
    found = []
    for _ in range(count*40):
        x, d = ogrod.uniform(x0,x1),ogrod.uniform(d0,d1)
        if len(found) < count and ok(x,d) and wolne(x,d,.2*h) and all(hypot(x-a,d-c) > odstep for a,c in found):
            found.append((x,d))
    for x,d in found:
        druh(x,d,h*ogrod.uniform(.75,1.2))


szpaler(ALEJA,2.,KRAJ-1.,1.95,-A-.34,1.38)
szpaler(ALEJA,2.,KRAJ-1.,1.95,A+.34,1.38)
szpaler(ROZDZIENSKIEGO,3.,26.,1.7,-1.75,1.1)
szpaler(CHORZOWSKA,1.,14.,1.7,1.75,1.15)
szpaler(OLIMPIJSKA,8.,o0-3.,1.9,-1.35,1.2)
szpaler(OLIMPIJSKA,8.,o0-3.,1.9,1.35,1.2)
szpaler(OLIMPIJSKA,o0+3.,OLIMPIJSKA.length-14.,2.1,1.3,1.2)
for droga in BOCZNE:
    szpaler(droga,3.,20.,2.3,.98,1.25)
for x,d,h in SADZIC:
    if wolne(x,d,.12*h):
        drzewo(x,d,h)
gaj(120,-21.,21.,-64.,-13.,1.6,1.15)
gaj(40,10.,22.,-11.5,9.6,1.6,1.1)
gaj(36,-22.,-9.,-10.,8.,1.5,1.05)
gaj(18,1.,7.6,16.8,23.,1.2,1.,ok=lambda x,d: hypot(x-POMNIK[0],d-POMNIK[1]) > 2.4)
gaj(26,-23.,0.,10.,22.,1.3,1.)


def krzew(x, d, r):
    """A shrub for the foot of a wall or the corner of a lawn."""
    span = TreeSpan(x,d,0.,leaves,kora)
    korona(xyz(x,d,.55*r),r,.8*r,ogrod.choice(LISCIE+JESIEN),7)
    span.finish()


for d0,u,wzdluz,w,l,*_ in DOMY:              # along the walls that the viewer sees
    x, d, h = at_aleja(d0,u)
    q = Bryla(kora,x,d,0.,h if wzdluz else h-pi/2)
    for i in range(round(1.3*w)):
        x, d = miejsce(q,ogrod.uniform(-w/2,w/2),-l/2-ogrod.uniform(.28,.5))
        if abs(x) < sirka(d)+.5:
            krzew(x,d,ogrod.uniform(.11,.2))
kora.draw('Bark',0,0,0)


group('19  •  Tramwaje, auta i ludzie')


def skorupa(b, droga, s, u, dlugosc, warstwy, zwezenie, z=.1):
    """Loft the layers (low, high, half width, finish) of a car along the rails. zwezenie narrows both ends."""
    halt = [(0.,zwezenie[0]),(.1,.5*zwezenie[0]),(.3,0.),(dlugosc/2,0.),(dlugosc-.3,0.),(dlugosc-.1,.5*zwezenie[1]),(dlugosc,zwezenie[1])]
    for low,high,w,m in warstwy:
        rows = []
        for t,waz in halt:
            k = w*(1-.42*waz)
            (a,c,_),(e,f,_) = droga.at(s+t,u-k),droga.at(s+t,u+k)
            rows.append([(a,c,z+low),(e,f,z+low),(e,f,z+high),(a,c,z+high)])
        for p,q in zip(rows,rows[1:]):
            for k in range(4):
                b.face([p[k],p[(k+1)%4],q[(k+1)%4],q[k]][::-1],m)
        b.face(rows[0],m)
        b.face(rows[-1][::-1],m)


def tramwaj(droga, s, u, czlony=3, z=.1):
    """An articulated tram in Silesian red."""
    b, L = city_parts(), 1.16
    for k in range(czlony):
        t = s+(L+.08)*k
        skorupa(b,droga,t,u,L,((.02,.09,.12,'iron'),(.07,.2,.155,'Czerwień'),(.2,.225,.157,'Biel'),(.225,.38,.152,'Okna tramwaju'),(.38,.45,.155,'Czerwień'),(.45,.48,.125,'Blacha')),
                (1.*(k == 0),1.*(k == czlony-1)),z)
        if k:
            skorupa(b,droga,t-.1,u,.12,((.07,.43,.125,'iron'),),(0.,0.),z)
        x, d, h = droga.at(t+.5*L,u)
        q = Bryla(b,x,d,z,h)
        q.block(.1,0,.505,.4,.16,.05,'Blacha')
        if k == 1:                           # the pantograph
            for a,c in (((-.24,.49),(-.4,.6)),((-.4,.6),(-.22,.7))):
                q.tube((a[0],0,a[1]),(c[0],0,c[1]),.01,'Pręt',n=3)
            q.tube((-.22,-.12,.7),(-.22,.12,.7),.012,'Pręt',n=3)
    b.draw('Tramwaj',0,0,0)


for d0,u in ((-43.,TORY[1]),(-26.4,TORY[0]),(-8.6,TORY[1]),(5.4,TORY[0])):
    tramwaj(ALEJA,ALEJA.cross(d0,1),u)
tramwaj(RYNEK,2.,TORY[0],z=.085)
b = city_parts()
for s in kroki(2.,KRAJ-.6,3.1):              # masts with their wires between the tracks
    x, d, h = ALEJA.at(s)
    b.vertical(x,d,.05,.86,.018,'Pręt',.013,n=5)
    (a,c,_),(e,f,_) = ALEJA.at(s,-.4),ALEJA.at(s,.4)
    b.tube((a,c,.78),(e,f,.78),.01,'Pręt',n=3)
b.draw('Trakcja',0,0,0)
AUTOBUSY = ((OLIMPIJSKA,o0-6.4,-.42,'Żółty'),(OLIMPIJSKA,o0-14.4,-.42,'Niebieski'),(OLIMPIJSKA,o0-12.6,-.42,'Biel'),(OLIMPIJSKA,o0+5.2,.4,'Czerwień'),
            (ALEJA,ALEJA.cross(-33.6,1),.95,'Żółty'))


def pas_wolny(droga, s, u):
    """Keep motor traffic out of the finishing straight and clear of buses."""
    if droga is ALEJA and u<0 and ALEJA.cross(-26.,1)<s<ALEJA.cross(3.,1):
        return False
    return all(way is not droga or abs(u-v) > .32 or not -.45 < s-t < 1.75 for way,t,v,_ in AUTOBUSY)


b = city_parts()
for u,krok,ku_nam,gestosc in ((-1.46,3.1,True,.6),(-.92,4.3,True,.45),(.92,4.,False,.45),(1.46,3.3,False,.6)):
    for s in kroki(3.,KRAJ-1.,krok):
        s += ruch.uniform(-.6,.6)
        x, d, h = ALEJA.at(s,u)
        if ruch.random() < gestosc and abs(x) < sirka(d)+1. and pas_wolny(ALEJA,s,u):
            autko(b,x,d,h+(pi if ku_nam else 0.),k=.52)
for droga,s0,s1,pasy_ in ((ROZDZIENSKIEGO,1.,ROZDZIENSKIEGO.length-14.,(-.82,-.3,.3,.82)),(CHORZOWSKA,1.,CHORZOWSKA.length-12.,(-.82,-.3,.3,.82)),
                          (OLIMPIJSKA,8.,o0-2.6,(-.37,.37)),(OLIMPIJSKA,o0+2.6,OLIMPIJSKA.length-14.,(-.32,.32))):
    for u in pasy_:
        for s in kroki(s0,s1,2.3):
            s += ruch.uniform(-.7,.7)
            x, d, h = droga.at(s,u)
            if ruch.random() < .5 and abs(x) < sirka(d)+1. and pas_wolny(droga,s,u):
                autko(b,x,d,h+(pi if u < 0 else 0.))
for droga in BOCZNE:                         # cars parked along the kerbs and a few on the move
    for u,krok,gestosc in ((-.4,.62,.4),(.4,.62,.34)):
        for s in kroki(1.3,20.,krok):
            x, d, h = droga.at(s,u)
            if ruch.random() < gestosc and abs(x) < sirka(d)+.5:
                autko(b,x,d,h+(pi if u < 0 else 0.),k=.46)
for i in range(11):                          # round the roundabout, anticlockwise
    a = tau*i/11+ruch.uniform(-.15,.15)
    r = RO-.32 if i%2 else RI+.34
    if ruch.random() < .8:
        autko(b,RONDO[0]+r*cos(a),RONDO[1]+r*sin(a),a+pi/2)
b.draw('Ruch uliczny',0,0,0)


for droga,s,u,kolor in AUTOBUSY:
    b = city_parts()
    skorupa(b,droga,s,u,1.25,((.03,.09,.12,'iron'),(.08,.21,.15,kolor),(.21,.36,.147,'Okna tramwaju'),(.36,.43,.15,'Biel'),(.43,.46,.11,'Blacha')),(.35,.35),.05)
    b.draw('Autobus',0,0,0)
b = city_parts()                             # the stop before the roundabout
for u,t in ((-.57,1),(.57,-1)):
    s = ALEJA.cross(8.6,1)
    pas(b,ALEJA,kroki(s,s+3.3,.55),[(u-.12,.06),(u-.12,.13),(u+.12,.13),(u+.12,.06)],'Kostka')
    for k in (.7,2.2):
        x, d, h = ALEJA.at(s+k,u+.05*-t)
        q = Bryla(b,x,d,.13,h)
        for x_ in (-.32,.32):
            q.vertical(x_,0.,0.,.3,.012,'Pręt',n=4)
        q.block(0,0,.31,.8,.2,.02,'Pręt')
        q.block(0,0,.297,.7,.14,.012,'honey')
b.draw('Przystanek Rondo',0,0,0)
STROJE = ('a83e35','2f4f6f','d8a33c','e9e2d4','3f6a4a','7b4a6b','c66b3d','45526b','d9c7a2')


def finisz():
    """A sprint on the carriageway closest to Spodek, after the Tour de
    Pologne. Keep the tram median, cycle route and opposing lanes separate."""
    rng = Random(1956)
    b = city_parts()
    finish = ALEJA.cross(-17.91,1)
    blue,gold = '184887','ffd02c'

    def road(s,u=-1.185):
        x,d,h = ALEJA.at(finish+s,u)
        return Bryla(b,x,d,.058,h+pi)

    gate = road(0.)
    for side in (-1,1):
        v = .54*side
        gate.block(0,v,.059,.42,.133,.113,'Pręt')
        gate.vertical(0,v,.097,.843,.077,blue,n=8)
        gate.vertical(0,v,.213,.651,.081,gold,n=8)
        gate.tube((0,v,.811),(0,.411*side,.991),.089,gold,n=8)
        gate.tube((0,v,.611),(-.341,v,.022),.012,'Biel',n=4)
        gate.tube((0,v,.611),(.341,v,.022),.012,'Biel',n=4)
        for j in range(4):
            gate.block(.081,v,.284+j*.066,.012,.077,.027,'Biel')
        for j in range(5):
            x,d,_ = ALEJA.at(finish-2.72+3.49*j,-1.185+.416*side)
            lamp('Finisz',xyz(x,d,.879),5.9,.14,'ffefda')
    gate.block(0,0,.982,.177,.901,.203,gold)
    gate.block(.093,0,.981,.017,.434,.144,blue)
    for j in range(10):
        for k in range(3):
            if (j+k)%2:
                gate.block(.105,.039*(j-4.5),.981+.039*(k-1),.013,.038,.038,'opal')
    for i in range(12):
        for j in range(2):
            gate.block(.073*(j-.5),.075*(i-5.5),.013,.072,.074,.008,'Biel' if (i+j)%2 else 'iron')
    fans = []
    for side in (-1,1):
        for i in range(40):
            s = -3.81+i*.437
            m = (blue,blue,'Biel',gold,gold,'Biel')[i%6]
            q = road(s)
            q.block(0,side*.516,.103,.433,.026,.163,m)
            q.block(0,side*.516,.194,.435,.03,.018,'Biel')
            if i%4==2 and (side<0 or s>0):
                q.vertical(.13,side*.528,.06,.834,.01,'Pręt',n=5)
                for j in range(5):
                    q.face([(.127-.051*t,side*.53+.037*sin(t*1.2),z+.029*sin(.7*t))
                            for t,z in ((j,.516),(j+1,.519),(j+1,.821),(j,.819))],
                           ('Czerwień','Biel',blue,gold)[(i//4)%4])
            if side>0 and rng.random()<.93:
                fans.append((*ALEJA.at(finish+s,-1.971)[:2],.095,rng.choice((2,3,3))))
    strollers('Kibice',209, fans,STROJE,.22)
    b.draw('Aleja • Meta',0,0,0)
    b = city_parts()
    # Group by wheel gaps. Lead-out riders sprint in a staggered line
    # before the bunch fans out, with alternating pedal angles.
    for row in range(30):
        front = row<5
        count = (1,1,2,1,2)[row] if front else rng.choice((2,2,3))
        for i in range(count):
            s = -1.786 if row==0 else .31+row*.429+rng.uniform(-.044,.044)
            u = -1.185+(i-(count-1)/2)*.239+rng.uniform(-.051,.051)+.07*sin(row*2.3)
            q = road(s,u)
            m = gold if row==0 else rng.choice(('ef3c3e','fdf7ec','258fe2','3ba68a','fbb927','e5559d'))
            for x in (-.09,.09):
                pts = [(x+.057*cos(t*pi/5),0,.062+.057*sin(t*pi/5)) for t in range(10)]
                for a,c in zip(pts,pts[1:]+pts[:1]):
                    q.tube(a,c,.007,'iron',n=3)
            for a,c in (((-.09,0,.062),(-.039,0,.16)),((-.09,0,.062),(0,0,.061)),
                        ((0,0,.061),(-.039,0,.16)),((-.039,0,.151),(.073,0,.146)),
                        ((0,0,.061),(.073,0,.146)),((.073,0,.169),(.09,0,.062))):
                q.tube(a,c,.008,m,n=3)
            shoulder = (.047,0,.213) if row else (-.019,0,.264)
            x,_,z = shoulder
            q.tube((-.041,0,.163),shoulder,.037,m,.046,5)
            q.tube(shoulder,(x+.019,0,z+.04),.028,'e1a579',.022,5)
            q.vertical(x+.02,0,z+.026,z+.062,.037,m,.026,6)
            for side in (-1,1):
                pedal = (-1)**(row+i)*side
                knee = (.029,.027*side,.128+.027*pedal)
                q.tube((-.042,0,.165),knee,.023,'16243e',.019,4)
                q.tube(knee,(.016*pedal,.027*side,.064+.03*pedal),.016,'daa174',.011,4)
                if row:
                    q.tube((.043,.038*side,.216),(.086,.044*side,.149),.014,m,.011,4)
                else:
                    q.tube((x,.033*side,z),(x,.094*side,.302),.022,m,.018,5)
                    q.tube((x,.094*side,.302),(.0,.131*side,.364),.018,'e1a579',.013,5)
                    q.vertical(0,.131*side,.36,.393,.017,'iron',n=5)
    b.draw('Aleja • Peleton',0,0,0)


finisz()
strollers('Tarasy • przechodnie',1,[(*na_tarasie(ruch.choice((.1,.46,.85)),ruch.uniform(-3.1,.5))[:2],0.,ruch.choice((1,2,2,3,4))) for _ in range(62)],STROJE,.21,
          ground=lambda x,d,_: fala(min(1.,max(0.,(hypot(x-SX,d-SD)-3.3)/(skraj(atan2(d-SD,x-SX))-3.3)))))
strollers('Aleja • przechodnie',2,[(*ALEJA.at(s,ruch.choice((-1.95,1.95)))[:2],.09,ruch.choice((1,2,2,3))) for s in kroki(3.,KRAJ-1.,1.2)],STROJE,.21)
strollers('Przystanek • pasażerowie',3,[(*ALEJA.at(ALEJA.cross(8.6,1)+ruch.uniform(.2,3.1),u)[:2],.13,2) for u in (-.57,.57) for _ in range(5)],STROJE,.2)
strollers('Koszutka • sąsiedzi',4,[(x+ruch.uniform(-.5,.5),d+ruch.uniform(-.5,.5),.0,ruch.choice((1,2,2,3))) for x,d,_ in SADZIC if ruch.random() < .5],STROJE,.21)
strollers('Strefa Kultury • przechodnie',5,[(*miejsce(q_,ruch.uniform(-a,a),ruch.uniform(-c,c)),.01,ruch.choice((1,2,3)))
          for q_,a,c,n in ((Bryla(city_parts(),-10.4,6.4),1.2,3.,8),(Bryla(city_parts(),*POMNIK),2.6,2.6,14),(Bryla(city_parts(),14.2,1.6),2.4,2.2,14)) for _ in range(n)],STROJE,.21)


group('20  •  Światła')
latarnie = city_parts()


def latarnia(x, d, power=0., h=.95, z=0., ramiona=()):
    """A street light. Only some carry a real lamp, the others just a bright head."""
    latarnie.vertical(x,d,z-.05,z+h,.018,'Pręt',.011,n=5)
    for a in ramiona or (None,):
        u, v = (x,d) if a is None else (x+.24*cos(a),d+.24*sin(a))
        if a is not None:
            latarnie.tube((x,d,z+h-.01),(u,v,z+h+.03),.01,'Pręt',n=3)
        latarnie.block(u,v,z+h+.03,.09,.09,.035,'opal')
        latarnie.block(u,v,z+h+.054,.12,.12,.018,'Pręt')
    if power:
        lamp('Latarnia',xyz(x,d,z+h-.06),power,.1,'ffbe78')


W = 26.
for i,s in enumerate(kroki(3.,KRAJ-1.,2.4)):
    for u in (-1.84,1.84):
        x, d, h = ALEJA.at(s,u)
        if abs(x) < sirka(d)+1.:
            latarnia(x,d,1.4*W if (i+(u > 0))%2 == 0 else 0.,1.05,.08,(h+(pi/2 if u > 0 else -pi/2),))
for i,s in enumerate(kroki(8.,o0-2.6,2.5)):
    x, d, h = OLIMPIJSKA.at(s,1.) if i%2 else OLIMPIJSKA.at(s,-1.)
    if abs(x) < sirka(d)+1.:
        latarnia(x,d,1.1*W if i%2 else 0.,1.,.08,(h+(pi/2 if i%2 else -pi/2),))
for i,s in enumerate(kroki(o0+3.,OLIMPIJSKA.length-14.,2.8)):
    x, d, h = OLIMPIJSKA.at(s,.9)
    if abs(x) < sirka(d)+1.:
        latarnia(x,d,1.1*W if i%2 else 0.,1.,.08,(h+pi/2,))
for k,droga in enumerate(BOCZNE):
    for i,s in enumerate(kroki(2.6,21.,3.1)):
        x, d, h = droga.at(s,-.7)
        if abs(x) < sirka(d)+.5:
            latarnia(x,d,1.1*W if i%2 == 0 else 0.,.95,.08,(h-pi/2,))
for i,(droga,s) in enumerate([(ROZDZIENSKIEGO,s) for s in kroki(2.4,24.,3.)]+[(CHORZOWSKA,s) for s in kroki(2.,13.,2.8)]):
    x, d, h = droga.at(s,0.)
    latarnia(x,d,1.5*W if i%3 == 1 else 0.,1.15,.05,(h+pi/2,h-pi/2))
for i in range(8):
    a = tau*i/8+.2
    latarnia(RONDO[0]+(RO+.2)*cos(a),RONDO[1]+(RO+.2)*sin(a),1.1*W if i in (1,4,6) else 0.,1.05,.08,(a+pi,))
for i,(x,d) in enumerate([miejsce(PLAC,1.9*cos(a),1.8*sin(a)) for a in (.5,1.8,3.,4.2,5.4)]+[(-9.6,3.4),(-8.2,8.2),(-18.2,4.2),(-15.6,13.4),(1.6,17.9),(7.,18.6)]
                         +[(x,d) for x,d,_ in SADZIC[4::19]]):
    latarnia(x+.2,d,.9*W if i%4 == 0 else 0.,.8)
latarnie.draw('Latarnie',0,0,0)


def reflektor(ort, ziel, power, size=.3, tint='dfe8ff'):
    """A floodlight at (x, d, z), aimed at another point."""
    lamp('Reflektor',xyz(*ort),power,size,tint,xyz(*ziel)).data.spread = 1.7


for i in range(9):                         # floodlights under the bowl, where the viewer sees it
    a = -2.95+i*.37
    r = promien(a)+.5
    reflektor((SX+r*cos(a),SD+r*sin(a),.3),misa(.6,a),62.,.3,'b4c8ff')
for a in (-2.6,-1.6,-.6,.6):               # the dome shines on the roof
    lamp('Kopuła',xyz(SX+2.2*cos(a),SD+2.2*sin(a),ZK+.9),9.,.5,'dcecff')
for a in (-2.2,-.9):
    reflektor((POMNIK[0]+2.2*cos(a),POMNIK[1]+2.2*sin(a),.3),(*POMNIK,1.6),46.,.3,'ffe0b0')
reflektor((-16.2,14.2,.3),(-15.4,16.4,1.2),40.,.4,'ffd9a0')
reflektor((-22.2,13.2,.4),(-20.9,14.7,3.),46.,.3,'ffe6c8')

"""Gdynia. Dar Pomorza at the South Pier, from above the harbour mouth looking west-south-west (bearing about 243 degrees).

The quay leaves the town on a bearing of 97 degrees, so it runs away to the right, 34 degrees off the line of sight, and
shows the north side of the ships. From the harbour mouth, 1.5 km out, the skyline follows from left to right in its true
order: Redłowo in the south, Kamienna Góra (239 degrees), the centre (250), Sea Towers (254). Two things are folded in from
outside the frame: the cliff of Orłowo (184) at the left edge and the container cranes and gantries of the port (290 and
more) at the right one. The pier is shortened, and the ground behind the centre climbs a little more than it does. The bows
point out to sea, which is an assumption, as are the heads of the breakwaters.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

from city_kit import city_parts, city_paving
from civic import tricolour
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 12., 2.6
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sea, horizon = -.5, 33.                 # the pier is at zero. The bay ends in a crisp line at this depth
skyline = lens.see(0.,horizon,sea)[1]


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Tynk biały','f4efe4','dad2c4'), ('Tynk kremowy','eee0c2','d2bf9b'), ('Tynk piaskowy','e0cba6','bfa67e'), ('Tynk szary','cbc8c0','a5a199'), ('Tynk ciepły','ead3b5','c9ab87'),
        ('Wieże','dfdcd6','bdb9b4'), ('Granit','b9b0a6','8f867c'), ('Granit ciemny','6d6a6b','4c4a4d'), ('Beton','c4beb3','97908a'), ('Kesony','a89f94','7a726b'), ('Narzut','938a82','645d59'),
        ('Płyty','d3c8b8','b0a493'), ('Bruk','b5a99b','948879'), ('Asfalt','71727a','54555d'), ('Trawnik','7c9b4f','587639'), ('Piasek','ecd9b0','cfb584'),
        ('Papa','8d8a88','6c696a'), ('Drewno','a87a53','7c5538'), ('Pomost','bfa988','93805f'), ('Kora','6f5b48','493a2d'),
        ('Pokład','c99e6c','a77d4f'), ('Blacha','aab2b5','7f898d')):
    surface(name,tone,.78,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Biały','fbf8f0'), ('Czerwony','cf3730'), ('Granatowy','223a68'), ('Niebieski','2f6fae'), ('Błękitny','74b0d0'), ('Żółty','f1bd3d'), ('Pomarańczowy','ee7a30'), ('Zielony','2f8a62'),
        ('Czarny','27282d'), ('Szalupa','f3ead9'), ('Płótno','f6efe0'), ('Skóra','dda27b'), ('Skóra ciemna','a36c49'), ('Włosy','3b2b23'), ('Blond','b8955f'), ('Guma','2c2c31'), ('Róż','de7290'),
        ('Turkus','42b2ad'), ('Podwodna','7c3a30'), ('Rdzawy','a4472f'), ('Drzwi','5a4436')):
    surface(name,tone,.55)
surface('Burta','fbf6ea',.4,.05,('ece4d6',(1.1,1.1,3.),.004))
surface('Ochra','e8b264',.46,.05,('c98d43',(2.,2.,2.),.004))
surface('Takielunek','4a3c34',.6)
surface('Stal','b3bcbf',.5,.2,('98a3a8',(2.2,2.2,2.6),.006))
surface('Stal błękitna','8ba1ab',.5,.2,('748b96',(2.2,2.2,2.6),.006))
surface('Stal ciemna','5f6f77',.5,.2,('4d5b63',(2.2,2.2,2.6),.006))
surface('Żelazo','2f3438',.42,.4)
surface('Inox','c8ced0',.25,.7)
surface('Maszt','c9ccca',.8)
surface('Złoto','e4b445',.3,.7)
surface('Szkło','2d4657',.18,.3)
surface('Latarnia','ffd796',.32,glow=6.)
surface('Białe światło','fff1cc',.3,glow=8.)
surface('Czerwone światło','ff3b2d',.32,glow=6.)
surface('Zielone światło','37e89b',.32,glow=6.)
city_paving(material('Płyty'),.9,.9,radians(56.))


def swiatlo(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


okna = []
for i,(base,shade,tint,gain) in enumerate((
        ('4d6b7f','2c4153','986549',.02), ('5d7280','313c4b','c78747',.05), ('466072','28323f','ffc065',.6),
        ('4c4d53','242429','ffbe73',1.6), ('594d47','2b2428','f0984a',1.25), ('655f5e','2c2b33','ffd292',2.))):
    okna.append('Okno %d'%i)
    surface(okna[-1],base,.22,.2,(shade,(6.,6.,2.),.001))
    swiatlo(okna[-1],tint,gain,(.4,.02,.2,.95,1.05))
surface('Rotunda','6f97a8',.14,.25,('3f6678',(3.,3.,1.),.001))
swiatlo('Rotunda','7fd0e0',1.1,(.3,.02,.2,.9,1.))

for family,tones in (
        ('Lipa',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Buk',('28452c','365734','486b3a','5f8143','779650','92ab5e','aebf72'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


def szyba(rng, warm=False):
    return okna[rng.choice((0,1,2,3,3,4,5) if warm else (0,0,0,0,1,1,1,2,3,5))]


# --- Plan geometry ---------------------------------------------------------------------------

os_molo = 56.                           # the pier, turned from the x axis: s runs inland, t across it towards the marina
srodek = -1.5, 0.                       # midships of Dar Pomorza
cu, su = cos(radians(os_molo)), sin(radians(os_molo))


def pirs(s, t):
    return srodek[0]+s*cu-t*su, srodek[1]+s*su+t*cu


def wzdluz(x, d):
    """The pier's coordinates (s, t) of a point."""
    x, d = x-srodek[0], d-srodek[1]
    return x*cu+d*su, d*cu-x*su


def molo(name, s=0., t=0., z=0., turn=0.):
    return Frame(name,*pirs(s,t),z,os_molo+turn)


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def across(line, x):
    for (a,p),(b,q) in zip(line,line[1:]):
        if x <= b:
            return p+(q-p)*(x-a)/(b-a) if x > a else p
    return line[-1][1]


def curve(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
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
    return out+[(*fine[-1],out[-1][2])]


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


# The pier between its head and the town, and the basins on both sides of it.
glowa, nasada, kraj, tyl = -17., 27., 1.9, 10.6
brzeg = [(-22.4,52.),(-20.2,44.),(-18.6,37.6),(-16.8,33.),(-14.2,30.5),(-10.,29.1),(-4.,28.7),(1.,28.5),(4.5,28.1)]     # the beach below the hill: x, d
miasto = bd.City('Śródmieście',26,near=29.,far=100.,top=skyline-.0005,level=.02,turn=.2,shrink=.42,cell=(7.2,6.),storey=.36,pitch=.3,street=.5,haze=(.0,.34),start=20.)
wzgorza = ((-9.6,42.,7.6,8.,1.6),(18.,76.,20.,26.,1.55),(1.,74.,13.,20.,.3))     # x, d, radii and height


def teren(x, d):
    """The land: level by the water, then the rise of Kamienna Góra and the slope below the moraine."""
    return (miasto.base(d) if d > 29. else .02)+sum(h*exp(-((x-a)/r)**2-((d-b)/q)**2) for a,b,r,q,h in wzgorza)


miasto.ground = teren


# --- Building blocks -------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def lathe(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def obrys(w, l, r=(0.,0.,0.,0.), n=5):
    """A w by l rectangle, counterclockwise from the front left, with a radius for each corner."""
    out = []
    for k,(i,j) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
        x, y, q = i*w*.5, j*l*.5, r[k]
        if not q:
            out.append((x,y))
            continue
        a = pi+k*pi*.5
        out += [(x-i*q+q*cos(a+pi*.5*m/n),y-j*q+q*sin(a+pi*.5*m/n)) for m in range(n+1)]
    return out


def szersza(loop, o):
    """The outline moved outwards by o."""
    out = []
    for (a,b),(x,y),(p,q) in zip(loop[-1:]+loop[:-1],loop,loop[1:]+loop[:1]):
        m, n = hypot(x-a,y-b), hypot(p-x,q-y)
        u, v, s, t = (y-b)/m, (a-x)/m, (q-y)/n, (x-p)/n
        k = o/(1.+u*s+v*t)
        out.append((x+k*(u+s),y+k*(v+t)))
    return out


def bryla(f, loop, n, h, sciana, rng, *, z=0., pas=(.32,.8), takt=.34, filar=.3, dach='Papa', warm=False, attyka=.12, gzyms=None, parter=None):
    """A modernist block: n storeys of ribbon windows between plain bands, a flat roof behind a parapet."""
    edges = list(zip(loop,loop[1:]+loop[:1]))
    top = z+n*h
    levels = [z]+[z+(j+k)*h for j in range(n) for k in pas]+[top]
    for low,up in zip(levels[::2],levels[1::2]):
        for a,b in edges:
            f.face([(*a,low),(*b,low),(*b,up),(*a,up)],parter if parter and low < z+.5*h else sciana)
    for j,(low,up) in enumerate(zip(levels[1::2],levels[2::2])):
        for a,b in edges:
            size = hypot(b[0]-a[0],b[1]-a[1])
            def at(t):
                return a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
            if size < .8*takt:                  # a facet of a round corner is all glass
                f.face([(*a,low),(*b,low),(*b,up),(*a,up)],szyba(rng,warm))
                continue
            k = max(1,round(size/takt))
            for i in range(k):
                p, q = i/k, (i+1)/k
                m = p+filar*(q-p)
                f.face([(*at(p),low),(*at(m),low),(*at(m),up),(*at(p),up)],sciana)
                f.face([(*at(m),low),(*at(q),low),(*at(q),up),(*at(m),up)],szyba(rng,warm))
    rim = szersza(loop,.03)
    for (a,b),(c,e) in zip(edges,zip(rim,rim[1:]+rim[:1])):
        f.face([(*a,top),(*b,top),(*e,top),(*c,top)][::-1],gzyms or sciana)
        f.face([(*c,top),(*e,top),(*e,top+attyka),(*c,top+attyka)],gzyms or sciana)
    f.face([(*p,top+attyka*.45) for p in rim],dach)
    f.shape([(*p,top+attyka*k) for k in (.45,1.) for p in szersza(loop,-.02)],
            [((i+1)%len(loop),i,len(loop)+i,len(loop)+(i+1)%len(loop)) for i in range(len(loop))],gzyms or sciana)
    return top


glify = {'A':((0,0,1,4),(1,4,2,0),(.45,1.6,1.55,1.6)), 'D':((0,0,0,4),(0,4,1.2,4),(1.2,4,2,3),(2,3,2,1),(2,1,1.2,0),(1.2,0,0,0)), 'E':((0,0,0,4),(0,0,2,0),(0,2,1.6,2),(0,4,2,4)),
         'G':((2,3.2,1.4,4),(1.4,4,0,3.2),(0,3.2,0,.8),(0,.8,1.2,0),(1.2,0,2,.6),(2,.6,2,1.9),(2,1.9,1.2,1.9)), 'H':((0,0,0,4),(2,0,2,4),(0,2,2,2)), 'I':((1,0,1,4),),
         'K':((0,0,0,4),(0,2,2,4),(.6,2.5,2,0)), 'M':((0,0,0,4),(0,4,1,2),(1,2,2,4),(2,4,2,0)), 'N':((0,0,0,4),(0,4,2,0),(2,0,2,4)), 'O':((0,.6,0,3.4),(2,.6,2,3.4),(.5,0,1.5,0),(.5,4,1.5,4),
         (0,.6,.5,0),(1.5,0,2,.6),(2,3.4,1.5,4),(.5,4,0,3.4)), 'P':((0,0,0,4),(0,4,1.5,4),(1.5,4,2,3.2),(2,3.2,1.5,2),(1.5,2,0,2)), 'R':((0,0,0,4),(0,4,1.5,4),(1.5,4,2,3.2),(2,3.2,1.5,2),(1.5,2,0,2),(1,2,2,0)),
         'S':((2,3.4,1.4,4),(1.4,4,.4,4),(.4,4,0,3.2),(0,3.2,2,.9),(2,.9,1.5,0),(1.5,0,.4,0),(.4,0,0,.6)), 'U':((0,4,0,.7),(0,.7,.6,0),(.6,0,1.4,0),(1.4,0,2,.7),(2,.7,2,4)),
         'W':((0,4,.5,0),(.5,0,1,3),(1,3,1.5,0),(1.5,0,2,4)), 'Y':((0,4,1,2),(2,4,1,2),(1,2,1,0)), 'Z':((0,4,2,4),(2,4,0,0),(0,0,2,0)),
         '3':((0,3.6,.6,4),(.6,4,1.6,4),(1.6,4,1.6,2.1),(1.6,2.1,.8,2.1),(1.6,2.1,2,1.4),(2,1.4,1.4,0),(1.4,0,0,.3)), '4':((1.5,0,1.5,4),(1.5,4,0,1.3),(0,1.3,2,1.3))}


def napis(put, text, h, r, mat):
    """Block letters. put(u, z) gives (frame, point) on the surface for a distance along the line and a height."""
    k = h/4.
    for i,c in enumerate(text):
        o = (i-(len(text)-1)*.5)*.74*h-.9*k
        for a,b,p,q in glify.get(c,()):
            f, start = put(o+.9*a*k,b*k)
            f.tube(start,put(o+.9*p*k,q*k)[1],r,mat,n=4)


# --- People, cars and street furniture ---------------------------------------------------------

def latarnia(f, h=1.5, watts=0., ramie=.0):
    """A lamp post, with a real light if watts is given."""
    f.tube((0.,0.,0.),(0.,0.,h),.016*h,'Żelazo',.01*h,n=5)
    if ramie:
        f.tube((0.,0.,.97*h),(0.,-ramie,h),.009*h,'Żelazo',n=4)
    f.lump(0.,-ramie,1.03*h,.05*h,.05*h,.045*h,'Latarnia',n=7)
    if watts:
        f.light('Latarnia',(0.,-ramie-.04,.94*h),watts,.12,'ffc27c')


def czlowiek(f, rng, h=.34):
    h *= rng.uniform(.88,1.08)
    cloth = rng.choice(('Biały','Biały','Niebieski','Czerwony','Żółty','Błękitny','Zielony','Róż','Granatowy','Pomarańczowy','Turkus'))
    legs, skin = rng.choice(('Granatowy','Granatowy','Tynk kremowy','Drzwi','Blacha')), rng.choice(('Skóra','Skóra','Skóra','Skóra ciemna'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,h),.076*h,rng.choice(('Włosy','Blond','Drewno','Biały')),.045*h,n=6)


def ludzie(name, spots, rng, h=.34):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.6*h
            czlowiek(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


def auto(f, l, lack, van=False):
    """A small car, its nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,lack)
    top = .42*k if van else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],lack if van and i != 1 else 'Szkło')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,lack)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Guma',n=7)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Białe światło')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Czerwone światło')


def drzewo(f, family, h, r, rng, count=13, name='Crown clusters • Lipy', close=False):
    """A broadleaf tree: a short trunk below a full crown of sprays, paler towards the top."""
    f.tube((0.,0.,-.02),(.02*h,0.,h*.44),.042*h**.7,'Kora',.028*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        c = 1.-2.*(i+.5)/count
        a, q = 2.39996*i+rng.uniform(-.3,.3), .56*r*sqrt(max(0.,1.-.86*c*c))
        q *= rng.uniform(.85,1.12)
        k = r*rng.uniform(.4,.5)
        crown.spray(q*cos(a),q*sin(a),h*(.6+.265*c+rng.uniform(-.02,.02)),k,k,.155*h*rng.uniform(.9,1.1),
                    '%s %d'%(family,max(1,min(5,round(3.1+1.3*c+rng.uniform(-.6,.6))))),rng,n=6,close=close)
    crown.finish_crown(first)


def lokalnie(q):
    """Camera-local coordinates of a point in the world."""
    return C*q.x-S*q.y, S*q.x+C*q.y, q.z


wiatr = 36.                             # where the wind blows to. All cloth follows it, and moves in the app


def flaga(f, h, l, barwy=('Biały','Czerwony'), o=0.):
    """A flag on its pole, the colours from the top down."""
    f.tube((0.,0.,0.),(0.,0.,h),.011+.006*h,'Biały',.008,n=5)
    tricolour('Flagi',*lokalnie(f.p(0.,0.,.985*h)),l,barwy,radians(wiatr+o))


def proporzec(f, at, l, w, mat):
    """A long pennant at the head of a mast."""
    b, n = city_parts(), 9
    b.add([(.96*l*i/n,.07*l*i/n*sin(8.*i/n),j*w*.5*(1.-.94*i/n)-.1*l*(i/n)**2) for i in range(n+1) for j in (1,-1)],
          [(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],mat)
    b.draw('Proporce',*lokalnie(f.p(*at)),radians(wiatr))['breeze'] = 1.


def lawka(f, w=.7):
    f.box(0.,0.,.15,w,.2,.04,'Drewno')
    f.box(0.,.11,.27,w,.03,.12,'Drewno')
    for s in (-1,1):
        f.box(s*w*.38,0.,.07,.04,.17,.14,'Żelazo')


def kwiaty(f, w, l, rng):
    """A bed of low flowers."""
    f.box(0.,0.,.02,w,l,.06,'Trawnik')
    for i in range(round(26*w*l/.45)):
        f.lump(rng.uniform(-.47,.47)*w,rng.uniform(-.42,.42)*l,.07,.06,.06,.055,rng.choice(('Róż','Róż','Czerwony','Biały','Żółty')),rng,n=5,bands=2)


def parasol(f, r, tuch, h=.62):
    f.tube((0.,0.,0.),(0.,0.,h),.012,'Biały',n=4)
    lathe(f,[(.78*h,r),(.8*h,.97*r),(1.05*h,.02)],tuch,8)


# --- Boats -----------------------------------------------------------------------------------

def rumpf(f, l, beam, farba, pasek, sheer=1., pawez=False, deck='Pokład'):
    """Swept hull along x with a sheer stripe and a gunwale."""
    last = None
    for u,b,h in ((-.49,.72 if pawez else .3,.97),(-.4,.9 if pawez else .66,.87),(-.2,.99,.8),(.05,1.,.76),(.27,.8,.86),(.42,.42,1.06),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.95,.3*top),(1.02,.85*top),(1.05,top))
        flanks = [[((u*.98 if j < 1 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate((farba,farba,pasek)):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],farba)
        last = flanks


def zagiel(f, a, b, c, bauch, mat, n=4, pasek=None):
    """A bellied triangular sail between tack a, clew b and head c."""
    rows = []
    for j in range(n+2):
        t = j/(n+1.)
        row = []
        for i in range(n+1):
            u = i/n
            p = [a[k]+(b[k]-a[k])*u*(1.-t)+(c[k]-a[k])*t for k in range(3)]
            q = sin(pi*u)*(1.-t)*sin(pi*min(1.,.3+.7*t))
            row.append(tuple(p[k]+bauch[k]*q for k in range(3)))
        rows.append(row)
    for j,(low,up) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            f.face([low[i],low[i+1],up[i+1],up[i]],pasek if pasek and j in (1,2) else mat)


def jacht(f, l, pasek, wind=1., zagle=True):
    """A sailing yacht, under sail or with a covered boom at her berth."""
    rumpf(f,l,.29*l,'Biały',pasek,.85,True)
    f.box(-.02*l,0.,.13*l,.36*l,.17*l,.06*l,'Biały')
    f.box(0.,0.,.135*l,.27*l,.176*l,.026*l,'Szkło')
    m = 1.32*l
    f.tube((.08*l,0.,.1*l),(.08*l,0.,m),.011*l,'Maszt',.007*l,n=4)
    if not zagle:
        f.tube((.06*l,0.,.25*l),(-.36*l,.03*l*wind,.265*l),.026*l,pasek,n=5)
        for x in (.5,-.48):
            f.tube((.08*l,0.,.98*m),(x*l,0.,.13*l),.0036*l,'Takielunek',n=3)
        return
    f.tube((.08*l,0.,.23*l),(-.4*l,.06*l*wind,.25*l),.012*l,'Inox',n=4)
    zagiel(f,(.06*l,0.,.27*l),(-.39*l,.07*l*wind,.28*l),(.07*l,0.,.99*m),(0.,.09*l*wind,0.),'Płótno',4,pasek)
    zagiel(f,(.5*l,0.,.17*l),(.02*l,.13*l*wind,.24*l),(.1*l,0.,.9*m),(0.,.08*l*wind,0.),'Płótno',4)


def motorowka(f, l, pasek):
    """A motor yacht with a raked wheelhouse."""
    rumpf(f,l,.32*l,'Biały',pasek,1.05,True)
    prism(f,[(-.32*l,-.11*l),(.16*l,-.11*l),(.24*l,0.),(.16*l,.11*l),(-.32*l,.11*l)],.12*l,.24*l,'Biały')
    prism(f,[(-.31*l,-.113*l),(.17*l,-.113*l),(.25*l,0.),(.17*l,.113*l),(-.31*l,.113*l)],.165*l,.215*l,'Szkło','Biały')
    prism(f,[(-.24*l,-.09*l),(.04*l,-.09*l),(.08*l,0.),(.04*l,.09*l),(-.24*l,.09*l)],.24*l,.31*l,'Szkło','Biały')
    f.tube((-.14*l,0.,.31*l),(-.18*l,0.,.44*l),.008*l,'Biały',n=4)


def kuter(f, l, farba):
    """A Baltic fishing cutter: high bow, wheelhouse aft, a net drum and red floats."""
    rumpf(f,l,.31*l,farba,'Biały',1.3,True)
    f.box(-.2*l,0.,.27*l,.22*l,.17*l,.24*l,'Biały')
    f.box(-.2*l,0.,.335*l,.226*l,.176*l,.06*l,'Szkło')
    f.box(-.2*l,0.,.4*l,.26*l,.21*l,.02*l,'Pomarańczowy')
    f.tube((-.2*l,0.,.4*l),(-.21*l,0.,.72*l),.012*l,'Biały',.008*l,n=5)
    f.tube((-.21*l,-.09*l,.6*l),(-.21*l,.09*l,.6*l),.006*l,'Biały',n=4)
    f.lump(-.21*l,0.,.72*l,.012*l,.012*l,.012*l,'Białe światło',n=5,bands=2)
    f.tube((.14*l,0.,.15*l),(.14*l,0.,.62*l),.013*l,'Ochra',.009*l,n=5)
    f.tube((.14*l,0.,.24*l),(-.06*l,0.,.52*l),.009*l,'Ochra',n=4)
    for a,b in (((.14*l,0.,.61*l),(.49*l,0.,.27*l)),((.14*l,0.,.61*l),(-.2*l,0.,.7*l)),((.14*l,0.,.61*l),(-.06*l,0.,.52*l))):
        f.tube(a,b,.0035*l,'Takielunek',n=3)
    f.tube((-.42*l,-.1*l,.2*l),(-.42*l,.1*l,.2*l),.055*l,'Zielony',n=9)
    for i in range(7):
        f.lump(.02*l+.028*l*i,(-1)**i*.05*l,.17*l,.02*l,.02*l,.02*l,'Pomarańczowy' if i%3 else 'Żółty',n=6,bands=2)
    f.tube((.27*l,0.,.18*l),(.27*l,0.,.32*l),.045*l,'Pomarańczowy',.04*l,n=6)
    f.lump(.27*l,0.,.37*l,.028*l,.028*l,.034*l,'Skóra',n=6,bands=2)


def boja(f, h, tone, lamp):
    """A lattice buoy of the fairway."""
    lathe(f,[(-.2*h,.2*h),(.12*h,.24*h),(.2*h,.2*h)],tone,12)
    for i in range(4):
        a = pi/4+i*pi/2
        f.tube((.15*h*cos(a),.15*h*sin(a),.2*h),(.05*h*cos(a),.05*h*sin(a),.8*h),.014*h,tone,n=4)
    lathe(f,[(.78*h,.08*h),(.82*h,.08*h)],tone,8)
    lathe(f,[(.82*h,.04*h),(.92*h,.04*h)],lamp,8)


def optymista(f, l, tuch, wind=1.):
    """A child in an Optimist dinghy below its sprit sail."""
    prism(f,[(-.5*l,-.2*l),(.4*l,-.17*l),(.5*l,0.),(.4*l,.17*l),(-.5*l,.2*l)],-.02*l,.15*l,'Biały','Drewno')
    f.tube((.28*l,0.,.1*l),(.28*l,0.,.98*l),.016*l,'Drewno',n=5)
    f.face([(.27*l,0.,.27*l),(-.45*l,.17*wind*l,.26*l),(-.36*l,.24*wind*l,1.2*l),(.27*l,0.,.93*l)][::int(wind)],tuch)
    f.tube((-.16*l,-.1*wind*l,.14*l),(-.17*l,-.12*wind*l,.36*l),.06*l,'Pomarańczowy',.05*l,n=6)
    f.lump(-.17*l,-.12*wind*l,.42*l,.045*l,.045*l,.05*l,'Skóra',n=6,bands=2)


def rib(f, l):
    """The coach's inflatable."""
    for s in (-1,1):
        f.line([(-.48*l,s*.19*l,.09*l),(.2*l,s*.19*l,.09*l),(.42*l,s*.1*l,.12*l),(.5*l,0.,.14*l)],.075*l,'Pomarańczowy',n=6)
    f.box(-.08*l,0.,.05*l,.72*l,.3*l,.04*l,'Blacha')
    f.box(-.05*l,0.,.18*l,.12*l,.16*l,.22*l,'Biały')
    f.box(-.5*l,0.,.17*l,.08*l,.12*l,.26*l,'Czarny')
    f.tube((-.17*l,0.,.1*l),(-.17*l,0.,.42*l),.05*l,'Granatowy',n=6)
    f.lump(-.17*l,0.,.49*l,.04*l,.04*l,.05*l,'Skóra',n=6,bands=2)


def tramwaj(f, l, pasek='Niebieski'):
    """The harbour ferry to Hel, with an open sun deck."""
    rumpf(f,l,.24*l,'Biały',pasek,.9)
    f.box(-.04*l,0.,.15*l,.7*l,.19*l,.1*l,'Biały')
    f.box(-.04*l,0.,.205*l,.74*l,.21*l,.012*l,pasek)
    for s in (-1,1):
        g = f.child(-.04*l,s*.095*l,0.,90.+90.*s)
        for i in range(12):
            panel(g,(i/11-.5)*.64*l,-.004*l,.155*l,.042*l,.05*l,okna[(3,5,4)[i%3]])
        f.box(-.12*l,s*.1*l,.25*l,.56*l,.005*l,.005*l,'Inox')
    f.box(.2*l,0.,.25*l,.13*l,.15*l,.08*l,'Biały')
    panel(f.child(.267*l,0.,0.,90.),0.,-.003*l,.262*l,.13*l,.04*l,'Szkło')
    f.tube((-.1*l,0.,.21*l),(-.115*l,0.,.33*l),.035*l,pasek,.032*l,n=9)
    f.tube((.17*l,0.,.29*l),(.16*l,0.,.42*l),.006*l,'Biały',n=4)
    f.lump(.16*l,0.,.42*l,.01*l,.01*l,.01*l,'Białe światło',n=5,bands=2)


def holownik(f, l):
    """A harbour tug with a red hull and a white wheelhouse."""
    rumpf(f,l,.36*l,'Rdzawy','Czarny',1.25)
    f.box(.04*l,0.,.24*l,.4*l,.22*l,.14*l,'Biały')
    f.box(.1*l,0.,.38*l,.2*l,.19*l,.15*l,'Biały')
    f.box(.1*l,0.,.4*l,.206*l,.196*l,.06*l,'Szkło')
    for s in (-1,1):
        f.tube((-.12*l,s*.07*l,.2*l),(-.13*l,s*.07*l,.46*l),.03*l,'Żółty',n=7)
    f.tube((.06*l,0.,.45*l),(.05*l,0.,.7*l),.008*l,'Biały',n=4)
    f.lump(.05*l,0.,.7*l,.013*l,.013*l,.013*l,'Białe światło',n=5,bands=2)


# --- Dar Pomorza -----------------------------------------------------------------------------

skala = 1/4.5                           # model metres per metre of the ship


def burta(v, z):
    """A point of the hull's port side in metres, x towards the bow. v runs from the stern to the stem, z from the water up."""
    rail = nadburcie(v)
    h = min(1.,max(0.,z/rail))
    aft, stem = -33.6-7.*h**.7, 36.2+4.1*h**1.5
    if v < .45:
        t = (.45-v)/.45
        s = max(0.,1.-t**(2.3+1.6*h))**(1./(1.+1.1*h))
    else:
        t = max(0.,(v-.55)/.45)
        s = max(0.,1.-t**(1.9+.75*h))**(1./(.95+.35*h))
    return aft+(stem-aft)*v, 6.3*(.93+.07*h)*s*(1.+.1*min(0.,z)), z


def nadburcie(v):
    """The sheer of the rail."""
    return 4.8+2.6*max(0.,(v-.5)/.5)**2+1.7*max(0.,(.42-v)/.42)**2


def dar_pomorza(f, k, rng):
    """The full-rigged ship of 1909: white hull, three masts with five bare yards each."""
    def p(*v):
        return tuple(k*c for c in v)
    def rura(a, b, r, mat, end=None, n=5):
        f.tube(p(*a),p(*b),k*r,mat,None if end is None else k*end,n)
    def dom(x, z, w, l, h, mat='Biały', dach='Tynk szary', lit=True):
        """A deckhouse, l along the ship, with small windows and a coved roof."""
        f.box(*p(x,0.,z+h*.5),*p(l,w,h),mat)
        f.box(*p(x,0.,z+h+.06),*p(l+.5,w+.5,.14),dach)
        for s in (-1,1):
            g = f.child(k*x,s*k*w*.5,0.,90.+90.*s)
            n = max(2,round(l/1.7))
            for i in range(n):
                panel(g,k*((i+.5)/n-.5)*l*.94,-.004,k*(z+.6*h),k*.62,k*.62,szyba(rng,lit))
    # The shell, from below the water to the rail.
    n, share = 46, (0.,.16,.4,.64,.845,.875,.955,1.)
    def level(v, j):
        rail = nadburcie(v)
        return -1. if j == 0 else .5 if j == 1 else .5+(rail-.5)*share[j-1]
    tones = ('Podwodna','Burta','Burta','Burta','Burta','Złoto','Burta','Ochra')
    for s in (-1,1):
        rows = [[(lambda q: p(q[0],s*q[1],q[2]))(burta(i/n,level(i/n,j))) for j in range(9)] for i in range(n+1)]
        for a,b in zip(rows,rows[1:]):
            for j in range(8):
                quad = [a[j],b[j],b[j+1],a[j+1]]
                f.face(quad if s < 0 else quad[::-1],tones[j])
    # Bulwark and decks. The poop and the forecastle lie almost at the height of the rail.
    def deck(v):
        return nadburcie(v)-(.2 if v < .3 or v > .85 else 1.25)
    inner = [(v,burta(v,nadburcie(v))) for v in [.004+i*.992/n for i in range(n+1)]]
    for (v,a),(w,b) in zip(inner,inner[1:]):
        z = deck((v+w)*.5)
        c, e = burta(v,z), burta(w,z)       # the bow flares, so the deck is narrower than the rail
        f.face([p(c[0],-c[1]+.2,z),p(e[0],-e[1]+.2,z),p(e[0],e[1]-.2,z),p(c[0],c[1]-.2,z)],'Pokład')
        for s in (-1,1):
            f.face([p(c[0],s*(c[1]-.2),z),p(e[0],s*(e[1]-.2),z),p(b[0],s*(b[1]-.16),b[2]),p(a[0],s*(a[1]-.16),a[2])][::-s],'Szalupa')
    for v in (.3,.85):
        x, y, z = burta(v,nadburcie(v))
        g = f.child(k*x,0.,0.,90. if v < .5 else -90.)
        panel(g,0.,-.003,k*(z-.72),k*2*(y-.2),k*1.05,'Biały')
        for i in (-2,-1,1,2):
            panel(g,k*i*1.6,-.008,k*(z-.68),k*.8,k*.7,'Drewno')
    # Railings along the raised decks.
    for lo,hi in ((.0,.3),(.85,.985)):
        m = 14
        pts = [burta(lo+(hi-lo)*i/m,nadburcie(lo+(hi-lo)*i/m)) for i in range(m+1)]
        for s in (-1,1):
            for a,b in zip(pts,pts[1:]):
                for up in (.55,1.05):
                    rura((a[0],s*(a[1]-.12),a[2]+up),(b[0],s*(b[1]-.12),b[2]+up),.035,'Biały',n=3)
            for a in pts:
                rura((a[0],s*(a[1]-.12),a[2]),(a[0],s*(a[1]-.12),a[2]+1.08),.04,'Biały',n=3)
    def poszycie(v, z):
        """x and y on the plating itself, which is flat between the frames."""
        ends = []
        for i in (int(v*n),int(v*n)+1):
            q = [burta(i/n,level(i/n,j)) for j in range(9)]
            a, b = next((a,b) for a,b in zip(q,q[1:]) if b[2] >= z)
            t = (z-a[2])/(b[2]-a[2])
            ends.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
        t = v*n-int(v*n)
        return tuple(a+(b-a)*t for a,b in zip(*ends))
    # Portholes, and the name on both bows.
    for i in range(25):
        v = .15+.029*i
        for s in (-1,1):
            x, y, z = burta(v,2.55)
            x2, y2, _ = burta(v+.01,2.55)
            g = f.child(k*x,k*s*y,k*z,degrees(atan2(s*(y2-y),x2-x))+(180. if s > 0 else 0.))
            for r,o,mat in ((.33,.004,'Złoto'),(.24,.008,okna[(3,4,0,1)[i*7%4]])):
                g.face([(k*r*cos(a*pi/4),-o,k*r*sin(a*pi/4)) for a in range(8)],mat)
    for s in (-1,1):
        def put(u, z, s=s):
            v = .872-s*u*.0133
            z += .845*nadburcie(v)-1.2
            x, y = poszycie(v,z)
            return f, p(x,s*(y+.05),z)
        napis(put,'DAR POMORZA',1.15,.0085,'Granatowy')
        for i in range(9):                  # scrolls behind the stem
            v, z = .948+.005*i, 5.2+.22*i-.5*sin(i*.9)
            x, y, _ = burta(v,z)
            f.lump(*p(x,s*(y+.05),z),k*.34,k*.12,k*.24,'Złoto',n=5,bands=2)
    # Deckhouses, boats, skylights, the wheel and the capstan.
    dom(12.,deck(.63),5.4,14.,2.5)
    dom(-8.5,deck(.4),4.6,7.,2.4)
    dom(-19.,deck(.27),3.6,5.4,2.4)
    f.box(*p(-29.5,0.,deck(.13)+.55),*p(3.4,2.2,1.1),'Drewno')
    f.box(*p(-29.5,0.,deck(.13)+1.15),*p(3.,1.8,.14),'Szkło')
    f.box(*p(2.,0.,deck(.5)+.5),*p(3.4,3.2,1.),'Drewno')
    for x,y,z in ((7.8,3.4,deck(.6)+3.1),(16.2,3.4,deck(.68)+3.1),(-19.,4.7,deck(.25)+2.2)):
        for s in (-1,1):
            g = f.child(*p(x,s*y,z))
            rumpf(g,k*7.4,k*2.3,'Szalupa','Ochra',.9,deck='Tynk szary')
            for u in (-2.5,2.5):
                f.line([p(x+u,s*(y+.9),z-2.2),p(x+u,s*(y+1.),z+1.2),p(x+u,s*(y+.1),z+1.9)],k*.09,'Biały',n=4)
    wheel = [p(-34.5,1.1*cos(i*pi/5),deck(.08)+1.35+1.1*sin(i*pi/5)) for i in range(10)]
    f.line(wheel+wheel[:1],k*.07,'Drewno',n=4)
    f.tube(p(33.,0.,deck(.92)),p(33.,0.,deck(.92)+1.1),k*.55,'Ochra',k*.4,n=8)
    for x,y in ((20.6,2.2),(20.6,-2.2),(-3.5,2.5),(-3.5,-2.5),(-13.5,2.4),(-13.5,-2.4),(27.5,1.8),(27.5,-1.8)):
        z = deck((x+38.)/77.)
        rura((x,y,z),(x,y,z+1.9),.22,'Ochra',n=6)
        f.lump(*p(x+.2,y,z+2.1),k*.45,k*.4,k*.38,'Ochra',n=6,bands=2)
    # Bowsprit with its stays, the dolphin striker and the net below it.
    a, tip = (35.,0.,7.2), (52.6,0.,12.6)
    rura(a,tip,.42,'Ochra',.16,8)
    def spar(t):
        return tuple(a[i]+(tip[i]-a[i])*t for i in range(3))
    q = spar(.52)
    strut = q[0]-.4, 0., q[2]-3.1
    rura(q,strut,.09,'Biały',n=4)
    for t in (.52,.98):
        rura(spar(t),strut,.05,'Takielunek',n=3)
    rura(strut,(37.6,0.,2.3),.06,'Takielunek',n=3)
    for s in (-1,1):
        for t in (.6,.97):
            rura(spar(t),(35.6,s*2.8,6.9),.05,'Takielunek',n=3)
        for i in range(1,9):
            u = .24+.08*i
            x, y, z = spar(u)
            rura((x,0.,z-.2),(x,s*1.5*(1.-u*.7),z-.55),.028,'Płótno',n=3)
        rura((38.,s*1.6,7.7),(*spar(.94)[:1],s*.35,spar(.94)[2]-.4),.04,'Płótno',n=3)
    # Masts: a pole of steel with a slimmer topgallant, a white top and crosstrees.
    maszty = ((22.4,40.2,1.,.03),(-1.6,41.4,1.02,.045),(-24.4,36.8,.86,.06))
    reje = ((15.,23.6,.34),(19.3,21.2,.3),(22.7,19.6,.28),(28.3,15.8,.23),(33.8,11.8,.18))
    fly = []
    for m,(x0,top,g,lean) in enumerate(maszty):
        def at(z, x0=x0, lean=lean):
            return x0-lean*z
        foot, marsa, saling = 4., 16.6*g, 27.6*g
        rura((at(foot),0.,foot),(at(marsa),0.,marsa),.46,'Ochra',.4,9)
        rura((at(marsa),0.,marsa),(at(saling),0.,saling),.36,'Ochra',.28,8)
        rura((at(saling)+.35,0.,saling-1.6),(at(top)+.35,0.,top),.21,'Ochra',.09,7)
        f.lump(*p(at(top)+.35,0.,top+.1),k*.26,k*.26,k*.18,'Złoto',n=6,bands=2)
        f.box(*p(at(marsa)+.5,0.,marsa),*p(2.7,4.,.2),'Biały')
        f.box(*p(at(marsa)-.1,0.,marsa+1.3),*p(.62,.72,2.3),'Biały')
        f.box(*p(at(saling)+.2,0.,saling),*p(1.3,2.6,.16),'Biały')
        fly.append((at(top)+.35,0.,top))
        turn = radians(5.)                  # braced a touch
        for z,length,r in reje:
            z *= g
            length *= g
            x, half = at(z)+.95, length*.5
            def arm(u, dz=0., out=0., x=x, z=z, half=half):
                return x+out-u*half*sin(turn), u*half*cos(turn), z+dz
            for s in (-1,1):
                rura(arm(0.),arm(s),r,'Ochra',.45*r,7)
                lift = min(top-1.,z+.3*length)
                rura(arm(.95*s),(at(lift)+.2,0.,lift),.035,'Takielunek',n=3)
                rura(arm(.96*s,-.1,.15),arm(.52*s,-1.05,.2),.032,'Takielunek',n=3)
                rura(arm(.52*s,-1.05,.2),arm(.05*s,-.3,.2),.032,'Takielunek',n=3)
            rura((at(z),0.,z),arm(0.),.22,'Biały',n=5)
        for s in (-1,1):
            # Lower shrouds from the rail to the top, then the topmast's to the crosstrees, with ratlines.
            low = [(at(5.)-.6-1.35*i,s*5.95,nadburcie((at(5.)-.6-1.35*i+38.)/77.)) for i in range(5)]
            high = (at(marsa)+.1,s*.9,marsa-.3)
            for q in low:
                rura(q,high,.055,'Takielunek',n=3)
            for i in range(1,10):
                t = i/10.5
                rura(*[tuple(q[c]+(high[c]-q[c])*t for c in range(3)) for q in (low[0],low[-1])],.032,'Takielunek',n=3)
            low = [(at(marsa)+.4-.9*i,s*1.95,marsa+.1) for i in range(3)]
            high = (at(saling),s*.3,saling-.3)
            for q in low:
                rura(q,high,.045,'Takielunek',n=3)
            for i in range(1,9):
                t = i/9.5
                rura(*[tuple(q[c]+(high[c]-q[c])*t for c in range(3)) for q in (low[0],low[-1])],.028,'Takielunek',n=3)
            for i,(z,back) in enumerate(((saling,7.4),(.8*top,8.8),(.95*top,10.))):
                x = at(5.)-back
                rura((x,s*5.8,nadburcie(max(0.,(x+38.)/77.))),(at(z),s*.1,z),.045,'Takielunek',n=3)
    # Stays: from each mast forward to the deck of the next one, and to the bowsprit.
    for (x0,top,g,lean),(x1,_,g1,lean1) in zip(maszty,maszty[1:]):
        for z,low in ((16.4,5.2),(27.4,17.),(34.6,25.),(39.4,31.)):
            rura((x1-lean1*z*g1,0.,z*g1),(x0-lean*low*g-.6,0.,low*g),.05,'Takielunek',n=3)
    x0, top, g, lean = maszty[0]
    for z,t in ((16.4,-.05),(27.2,.36),(30.,.6),(34.4,.8),(39.2,.98)):
        rura((x0-lean*z,0.,z),spar(max(0.,t)) if t > 0. else (36.,0.,7.4),.055,'Takielunek',n=3)
    # The spanker's gaff and boom, with the sail furled along the gaff.
    x0, top, g, lean = maszty[2]
    rura((x0-.6,0.,8.6),(-39.4,0.,9.6),.2,'Ochra',.13,6)
    rura((x0-1.,0.,17.6),(-35.4,0.,23.2),.17,'Ochra',.1,6)
    rura((x0-1.6,0.,17.5),(-33.6,0.,21.9),.3,'Płótno',.2,6)
    rura((-35.4,0.,23.2),(x0-lean*30.,0.,30.),.04,'Takielunek',n=3)
    rura((-39.4,0.,9.6),(x0-lean*26.,0.,26.),.04,'Takielunek',n=3)
    f.lump(*p(maszty[1][0]-.045*top,0.,42.2),k*.2,k*.2,k*.2,'Czerwone światło',n=5,bands=2)
    # The ensign, and the pennants of the museum at the masts.
    flaga(f.child(*p(-40.,0.,6.7)),k*5.6,k*5.)
    for x,y,z in fly:
        proporzec(f,p(x,0.,z-.7),k*4.6,k*1.15,'Czerwony')
    for i in range(16):
        v = rng.choice((.06,.1,.15,.2,.47,.52,.56,.76,.8,.9))+rng.uniform(-.012,.012)
        x, y, _ = burta(v,deck(v))
        czlowiek(f.child(k*x,k*rng.uniform(-.7,.78)*(y-.6),k*deck(v),rng.uniform(0.,360.)),rng,.33)


# --- Błyskawica ------------------------------------------------------------------------------

def blyskawica(f, k, rng):
    """The destroyer of 1937 in her wartime camouflage, bow towards +x. All measures in metres."""
    def p(*v):
        return tuple(k*c for c in v)
    def rura(a, b, r, mat, end=None, n=5):
        f.tube(p(*a),p(*b),k*r,mat,None if end is None else k*end,n)
    def box(x, y, z, l, w, h, mat='Stal'):
        f.box(*p(x,y,z+h*.5),*p(l,w,h),mat)
    def rail(u):
        return 5.1+2.2*max(0.,(u-.05)/.45)**1.8 if u > .06 else 3.1+.2*max(0.,(-.3-u)/.2)
    def tone(x, z):
        wave = x+4.*sin(.11*x+.5)-2.6*z
        return ('Stal','Stal błękitna','Stal','Stal ciemna')[int((wave+120.)//13.)%4]
    stations = (-.5,-.485,-.44,-.36,-.26,-.16,-.06,.0,.055,.065,.12,.2,.28,.36,.43,.475,.5)
    last = None
    for u in stations:
        t = max(0.,(u-.02)/.48)
        b = 5.65*(1.-t**2.1)*(1.-.42*max(0.,(-.28-u)/.22)**2)
        top = rail(u)
        row = []
        for z,w,o in ((-1.,.9,-1.5),(.5,.93,-1.1),(.62*top,.98-.1*t,-.5),(top,1.,0.)):
            row.append(((u*114.)+(o*2.4*t**6),b*w*(1.-.35*t*(1.-z/top) if z > 0. else 1.-.35*t),z))
        if last:
            for s in (-1,1):
                for j in range(3):
                    quad = [p(q[0],s*q[1],q[2]) for q in (last[j],row[j],row[j+1],last[j+1])]
                    f.face(quad if s < 0 else quad[::-1],'Podwodna' if j == 0 else tone(row[j][0],row[j][2]))
            f.face([p(last[3][0],-last[3][1],last[3][2]),p(row[3][0],-row[3][1],row[3][2]),p(row[3][0],row[3][1],row[3][2]),p(last[3][0],last[3][1],last[3][2])],'Stal ciemna')
        else:
            f.face([p(q[0],-q[1],q[2]) for q in row][::-1]+[p(*q) for q in row],'Stal')
        last = row
    def dzialo(x, z, turn):
        """A twin 102 mm mounting behind its shield."""
        g = f.child(*p(x,0.,z),turn=turn)
        lathe(g,[(0.,k*1.7),(k*.5,k*1.7)],'Stal ciemna',10)
        g.shape([p(a,s*1.55,b) for s in (-1,1) for a,b in ((1.7,.4),(1.1,2.5),(-1.5,2.6),(-1.7,.4))],
                [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3)],'Stal')
        for s in (-1,1):
            g.tube(p(1.2,s*.5,1.5),p(6.2,s*.5,2.7),k*.17,'Stal ciemna',k*.12,n=6)
    deck = 5.3
    dzialo(38.5,rail(.34),0.)
    box(29.6,0.,deck,7.,6.2,2.5)
    dzialo(31.,deck+2.5,0.)
    # The bridge in three steps, with its windows and the director on top.
    for x,l,w,z,h in ((21.5,11.,7.4,deck,2.6),(21.,9.,6.6,deck+2.6,2.5),(20.6,7.4,6.2,deck+5.1,2.3)):
        box(x,0.,z,l,w,h)
        box(x,0.,z+h-.05,l+.6,w+.8,.16,'Stal ciemna')
    for s in (-1,1):
        g = f.child(k*20.6,s*k*3.1,0.,90.+90.*s)
        for i in range(5):
            panel(g,k*(i-2.)*1.3,-.004,k*(deck+6.4),k*.9,k*.8,okna[3])
    g = f.child(k*24.3,0.,0.,90.)
    for i in range(5):
        panel(g,k*(i-2.)*1.15,-.004,k*(deck+6.4),k*.85,k*.8,okna[4])
    lathe(f.child(*p(21.4,0.,deck+7.5)),[(0.,k*1.5),(k*1.6,k*1.5),(k*2.1,k*1.1)],'Stal błękitna',10)
    for s in (-1,1):
        rura((16.6,s*1.7,deck),(14.8,0.,20.5),.2,'Stal',.14)
    rura((12.8,0.,deck),(14.6,0.,28.),.24,'Stal',.09)
    for z,w in ((17.6,5.),(22.,3.6)):
        rura((14.2,-w*.5,z),(14.2,w*.5,z),.09,'Stal',n=4)
    f.box(*p(14.9,0.,20.6),*p(1.8,1.8,1.),'Stal ciemna')
    f.lump(*p(14.6,0.,28.1),k*.28,k*.28,k*.28,'Czerwone światło',n=5,bands=2)
    # Two raked funnels, the forward one wider.
    for x,l,w,h in ((8.2,5.2,2.9,14.6),(-3.4,3.6,2.6,13.6)):
        n = 14
        ring = [[(x+a+l*.5*cos(i*2*pi/n),w*.5*sin(i*2*pi/n),z) for i in range(n)] for z,a in ((3.2,0.),(h-1.2,-1.2),(h,-1.35))]
        for (low,up),mat in zip(zip(ring,ring[1:]),('Stal','Czarny')):
            f.shape([p(*q) for q in low+up],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat)
        f.face([p(*q) for q in ring[2]],'Czarny')
    # Boats, torpedo tubes, the searchlight and the after deckhouse.
    box(3.,0.,3.1,18.,6.,2.2)
    for s in (-1,1):
        rumpf(f.child(*p(2.6,s*4.4,6.)),k*7.4,k*2.2,'Stal ciemna','Biały',.9,deck='Blacha')
        rura((-.4,s*5.,5.),(-.4,s*4.4,8.4),.1,'Stal',n=4)
        rura((5.6,s*5.,5.),(5.6,s*4.4,8.4),.1,'Stal',n=4)
        for i in range(3):
            rura((-15.4,(i-1)*1.05,4.6),(-7.4,(i-1)*1.05+s*.0,4.6),.3,'Stal ciemna',n=7) if s > 0 else None
    lathe(f.child(*p(-11.4,0.,3.1)),[(0.,k*1.6),(k*1.1,k*1.6)],'Stal',10)
    lathe(f.child(*p(-18.5,0.,3.1)),[(0.,k*1.3),(k*4.4,k*1.),(k*4.4,k*1.7),(k*5.,k*1.7)],'Stal błękitna',10)
    f.tube(p(-18.9,0.,9.1),p(-17.9,0.,9.1),k*.8,'Stal',n=9)
    box(-27.,0.,3.1,14.,6.,2.6)
    box(-22.6,0.,5.7,4.,4.6,2.)
    dzialo(-28.6,5.7,180.)
    dzialo(-39.5,3.2,180.)
    rura((-21.,0.,5.),(-22.,0.,20.),.2,'Stal',.08)
    for s in (-1,1):
        rura((-19.,s*1.4,7.6),(-21.7,0.,15.),.12,'Stal',n=4)
    for s in (-1,1):
        rura((14.6,0.,26.5),(-21.9,s*.3,19.4),.03,'Takielunek',n=3)
        rura((14.6,0.,27.5),(52.,s*.2,7.6),.03,'Takielunek',n=3)
        rura((-21.9,0.,19.6),(-54.,s*.2,3.8),.03,'Takielunek',n=3)
        # Railings.
        for lo,hi in ((-.485,.05),(.08,.49)):
            m = 16
            for i in range(m+1):
                u = lo+(hi-lo)*i/m
                t = max(0.,(u-.02)/.48)
                y = 5.5*(1.-t**2.1)*(1.-.42*max(0.,(-.28-u)/.22)**2)
                q = u*114., s*y, rail(u)
                if i:
                    for up in (.5,1.):
                        rura((back[0],back[1],back[2]+up),(q[0],q[1],q[2]+up),.03,'Stal',n=3)
                rura(q,(q[0],q[1],q[2]+1.02),.035,'Stal',n=3)
                back = q
        def put(u, z, s=s):
            x = 46.4-s*u
            t = max(0.,(x/114.-.02)/.48)
            y = 5.65*(1.-t**2.1)*(1.-.35*t*(1.-(2.4+z)/rail(x/114.)))
            return f, p(x,s*(y*.985+.1),2.4+z)
        napis(put,'H34',2.7,.011,'Biały')
    flaga(f.child(*p(-56.,0.,3.2)),k*6.4,k*5.4)
    flaga(f.child(*p(56.,0.,7.3)),k*4.,k*3.)


# --- The pier --------------------------------------------------------------------------------

def nabrzeza():
    """Quay walls and paving of the pier, of the town's quay and of the fishing pier on the right."""
    f, k, g = Frame('Ściany nabrzeży'), Frame('Quay coping'), Frame('Bank')
    pier = [(nasada+6.,kraj),(glowa+.8,kraj),(glowa,kraj+.8),(glowa,tyl-.8),(glowa+.8,tyl),(nasada+3.,tyl)]
    rybackie = [(40.,-12.),(13.,-12.),(12.4,-12.6),(12.4,-24.)]
    lines = ([pirs(*q) for q in [(nasada,-12.),(nasada,kraj)][::-1]],[pirs(*q) for q in pier[1:5]+[(nasada,tyl)]],[pirs(*q) for q in [(nasada,-12.)]+rybackie[1:]])
    line = [pirs(nasada,-12.),pirs(nasada,kraj)]+[pirs(*q) for q in pier[1:5]]+[pirs(nasada+1.5,tyl)]
    right = [pirs(12.4,-26.)]+[pirs(*q) for q in rybackie[2:0:-1]]+[pirs(nasada,-12.)]
    for path in (line,right):
        for (a,b),(c,e) in zip(path,path[1:]):
            n = hypot(c-a,e-b)
            s, t = (e-b)/n, (a-c)/n             # to the right of the way, on the landward side
            f.face([(a,b,sea-.7),(c,e,sea-.7),(c,e,-.09),(a,b,-.09)][::-1],'Kesony')
            k.face([(a,b,.04),(c,e,.04),(c+.2*s,e+.2*t,.04),(a+.2*s,b+.2*t,.04)][::-1],'Granit')
            k.face([(a,b,-.09),(c,e,-.09),(c,e,.04),(a,b,.04)][::-1],'Granit')
            for i in range(int(n/1.3)):
                x, d = a+(c-a)*(i+.5)*1.3/n, b+(e-b)*(i+.5)*1.3/n
                f.box(x-.05*s,d-.05*t,-.2,.1,.1,.5,'Guma' if i%4 else 'Żółty')
    for loop,mat in (([(nasada,kraj),(glowa+.8,kraj),(glowa,kraj+.8),(glowa,tyl-.8),(glowa+.8,tyl),(nasada,tyl)][::-1],'Płyty'),
                     ([(nasada,-12.),(nasada,tyl),(nasada+1.5,tyl),(nasada+6.,tyl),(nasada+6.,-26.),(nasada+2.,-26.),(nasada+2.,-12.)][::-1],'Bruk'),
                     ([(nasada+2.,-12.),(13.,-12.),(12.4,-12.6),(12.4,-26.),(nasada+2.,-26.)],'Płyty')):
        g.face([(*pirs(*q),0.) for q in loop],mat)


def ulica_na_molo(rng):
    """Aleja Jana Pawła II along the pier: lawns, two rows of limes, cars, benches and lamps."""
    for s0,s1,t0,t1 in ((-13.6,-2.,4.5,5.2),(-.6,11.,4.5,5.2),(12.4,25.,4.5,5.2),(-3.6,8.,7.3,9.3),(10.,16.,7.3,9.3)):
        loop = [(s0,t0),(s1,t0),(s1,t1),(s0,t1)]
        Frame('Continuous park').face([(*pirs(*q),.05) for q in loop],'Trawnik')
        k = Frame('Worn stone')
        for a,b in zip(loop,loop[1:]+loop[:1]):
            k.face([(*pirs(*a),0.),(*pirs(*b),0.),(*pirs(*b),.054),(*pirs(*a),.054)],'Granit')
    Frame('Road bed').face([(*pirs(*q),.012) for q in ((-13.6,5.4),(30.5,5.4),(30.5,7.),(-13.6,7.))],'Asfalt')
    m = Frame('Molo • Oznakowanie')
    for i in range(20):
        m.child(*pirs(-12.6+2.1*i,6.2),.018,os_molo).box(0.,0.,0.,.9,.05,.008,'Biały')
    for i,s in enumerate((-10.6,-8.2,-5.,-1.6,1.4,3.4,6.8,10.2,13.6,17.,20.4,24.)):
        g = molo('Molo • Samochody',s+rng.uniform(-.3,.3),5.8 if i%2 else 6.62,.012,0. if i%2 else 180.)
        auto(g,rng.uniform(.8,.92),rng.choice(('Biały','Blacha','Czerwony','Niebieski','Granatowy','Czarny','Żółty','Błękitny')),i%5 == 4)
    for i in range(18):
        s = -13.+2.45*i
        drzewo(molo('Molo • Pnie',s+rng.uniform(-.2,.2),4.85),'Lipa',rng.uniform(1.55,1.85),rng.uniform(.68,.8),rng,12,close=True)
    for i in range(8):
        s = -3.+2.4*i
        drzewo(molo('Molo • Pnie',s+rng.uniform(-.3,.3),8.3+rng.uniform(-.4,.4)),rng.choice(('Lipa','Buk')),rng.uniform(1.6,2.1),rng.uniform(.75,.95),rng,14,close=True)
    for i in range(12):
        latarnia(molo('Molo • Latarnie',-15.6+3.7*i,3.9),1.5,9.)
    for i in range(10):
        latarnia(molo('Molo • Latarnie',-14.+4.*i,tyl-.45),1.1,6. if i%2 else 0.)
    for i in range(9):
        lawka(molo('Molo • Ławki',-14.4+4.3*i,4.2))
    for i in range(12):
        g = molo('Molo • Polery',-15.+3.3*i,kraj+.36)
        g.tube((0.,0.,.03),(0.,0.,.18),.07,'Żelazo',n=7)
        g.lump(0.,0.,.19,.1,.1,.05,'Żelazo',n=7,bands=2)


def akwarium(rng):
    """The marine station of 1938 at the head of the pier, with the glazed rotunda and its terrace towards the sea."""
    f = molo('Akwarium',-9.6,7.6)
    bryla(f,obrys(5.2,3.,(0.,0.,0.,.9)),4,.56,'Tynk biały',rng,takt=.42,filar=.26,parter='Tynk szary')
    f.box(1.6,.2,2.6,1.5,1.7,.62,'Tynk biały')
    f.box(1.6,.2,2.95,1.7,1.9,.07,'Blacha')
    f.tube((-1.2,.3,2.3),(-1.2,.3,3.7),.02,'Biały',n=4)
    g = molo('Akwarium • Rotunda',-13.1,7.2)
    lathe(g,[(0.,1.3),(.62,1.3)],'Tynk szary',22,lid=False)
    lathe(g,[(.6,2.),(.7,2.),(.72,1.3)],'Beton',22,lid=False)
    lathe(g,[(.72,1.3),(1.52,1.3)],'Rotunda',22,lid=False)
    lathe(g,[(1.52,1.42),(1.66,1.46),(1.78,1.3),(1.86,.2)],'Tynk biały',22)
    for i in range(22):
        a = pi/22+2*pi*i/22
        g.tube((1.31*cos(a),1.31*sin(a),.72),(1.31*cos(a),1.31*sin(a),1.52),.022,'Biały',n=4)
        g.tube((1.86*cos(a),1.86*sin(a),.7),(1.86*cos(a),1.86*sin(a),.98),.012,'Biały',n=3)
        if i%2:
            g.tube((1.8*cos(a),1.8*sin(a),0.),(1.8*cos(a),1.8*sin(a),.62),.055,'Tynk biały',n=6)
        b = a+2*pi/22
        g.tube((1.86*cos(a),1.86*sin(a),.98),(1.86*cos(b),1.86*sin(b),.98),.014,'Biały',n=3)
    f.box(-3.,-.3,.95,.9,1.2,1.4,'Tynk biały')
    napis(lambda u,z: (f,(u-.6,-1.42,2.42+z)),'AKWARIUM',.42,.028,'Granatowy')
    for s,t,w in ((-14.6,3.9,9.),(-9.,5.5,8.)):
        molo('Akwarium • Światło',s,t).light('Akwarium',(0.,0.,.5),w,.2,'ffdcae',(1.,2.6,1.4))
    # The monument to Joseph Conrad: rough stone sails above the water.
    c = molo('Pomnik Conrada',-15.7,4.6)
    for x,y,w,h,a in ((0.,0.,.7,2.3,8.),(.5,.35,.6,1.7,30.),(-.45,.3,.5,1.3,-24.)):
        q = c.child(x,y,0.,a)
        q.shape([(-.5*w,-.2,0.),(.5*w,-.2,0.),(.5*w,.2,0.),(-.5*w,.2,0.),(-.34*w,-.1,h*.9),(.42*w,-.12,h),(.4*w,.1,h),(-.32*w,.1,h*.9)],
                [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Granit')
    c.box(0.,.1,.08,2.2,1.5,.16,'Granit ciemny')


def budynki_molo(rng):
    """The maritime university's planetarium, the sailors' house by the square and low pavilions along the marina."""
    f = molo('Dom Marynarza',21.6,9.,0.,0.)
    bryla(f,obrys(6.4,2.4,(.9,0.,0.,0.)),2,.5,'Tynk biały',rng,takt=.36,filar=.3)
    bryla(f.child(2.18,-.04,0.),obrys(2.2,2.66,(0.,1.,0.,0.)),4,.5,'Tynk biały',rng,takt=.36,filar=.25)
    g = f.child(-.6,0.,1.1)
    lathe(g,[(0.,.8)]+[(.72*sin(a*pi/12),.8*cos(a*pi/12)) for a in range(1,6)]+[(.74,.05)],'Blacha',18)
    for s,w,mat in ((-5.6,1.7,'Tynk biały'),(13.,2.4,'Drewno'),(17.2,1.5,'Tynk piaskowy')):
        p = molo('Molo • Pawilony',s,9.75)
        bryla(p,obrys(w,.9,(.3,.3,0.,0.)),1,.6,mat,rng,takt=.3,filar=.16,warm=True)
    # The ticket kiosk and the gangway of the ship, café tables on the promenade.
    k = molo('Molo • Kasa',4.6,3.4)
    k.box(0.,0.,.36,.9,.6,.72,'Biały')
    k.box(0.,-.02,.78,1.1,.8,.06,'Granatowy')
    panel(k,0.,-.31,.42,.7,.3,okna[5])
    for i in range(11):
        s, t = (rng.uniform(9.6,25.),rng.uniform(2.9,3.6)) if i < 7 else (rng.uniform(-13.,-3.),rng.uniform(2.9,3.4))
        parasol(molo('Molo • Parasole',s,t),.42,rng.choice(('Płótno','Czerwony','Błękitny','Żółty','Płótno')))


# --- Marina ----------------------------------------------------------------------------------

def marina(rng):
    """Four floating jetties with some eighty yachts, the mole towards the bay and the sailing school."""
    f, b = Frame('Marina • Pomosty'), Frame('Marina • Jachty')
    paski = ('Granatowy','Niebieski','Czerwony','Zielony','Błękitny','Granatowy','Czarny','Turkus')
    for s,n in ((-9.6,8),(-3.4,9),(2.8,10),(9.,10),(15.2,9),(21.2,5)):
        g = molo('Marina • Pomosty',s,tyl,sea,90.)          # x runs out from the quay
        l = .86*n+.6
        g.box(l*.5+.2,0.,.12,l,.42,.1,'Pomost')
        g.box(.1,0.,.3,.7,.3,.05,'Blacha')
        for i in range(n):
            for side in (-1,1):
                x = .9+.86*i
                if i%2 == 0 and side > 0:
                    g.tube((x+.43,.24*side,.17),(x+.43,.24*side,.4),.02,'Biały',n=4)
                if rng.random() < .1:
                    continue
                l = rng.uniform(1.45,2.1)
                h = molo('Marina • Jachty',s,tyl,sea+.02,90.).child(x,side*(.3+.52*l),0.,90.*side+180.*(rng.random() < .25))
                if rng.random() < .16:
                    motorowka(h,.8*l,rng.choice(paski))
                else:
                    jacht(h,l,rng.choice(paski),rng.choice((-1.,1.)),False)
        for x in (1.6,l+.2):
            g.tube((x,0.,-.6),(x,0.,.62),.05,'Drewno',n=6)
    for i in (1,3,4):
        s = (-9.6,-3.4,2.8,9.,15.2)[i]
        molo('Marina • Światła',s,tyl+3.6,sea).light('Marina',(0.,0.,1.9),7.,.3,'ffd9a4')
    kamienie = [(-26.,2.6),(-22.6,7.4),(-17.6,15.6),(-13.6,21.6),(-11.4,26.),(-11.,29.4)]
    falochron('Falochron mariny',kamienie,.8,rng,latarnia_='Czerwone światło',odwrotnie=True,h=.08,piesi=True)


def falochron(name, points, w, rng, *, latarnia_=None, odwrotnie=False, h=.34, duzy=False, piesi=False):
    """A mole: concrete crown between slopes of rubble, with a light on its head."""
    line = curve(points,.55)
    f, k = Frame(name), Frame(name+' • Narzut')
    for a,b in zip(line,line[1:]):
        c, e = beside(a,-w*.5), beside(b,-w*.5)
        g, i = beside(a,w*.5), beside(b,w*.5)
        f.face([(*c,h),(*g,h),(*i,h),(*e,h)],'Beton')
        f.face([(*g,h),(*g,sea-.6),(*i,sea-.6),(*i,h)],'Kesony')
        f.face([(*c,sea-.6),(*c,h),(*e,h),(*e,sea-.6)],'Kesony')
        for s,z in ((-1.,0.),(1.,0.)):
            for _ in range(5 if duzy else 3):
                t, o = rng.random(), w*.5+rng.uniform(.02,.85 if duzy else .5)
                x, d = beside((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]),s*o)
                r = rng.uniform(.17,.34 if duzy else .27)
                k.lump(x,d,sea+.32*(w*.5+.8-o)*(1.4 if duzy else 1.)+rng.uniform(-.08,.05),r*rng.uniform(.9,1.4),r*rng.uniform(.8,1.2),r*.8,rng.choice(('Narzut','Narzut','Kesony')),rng,n=5)
    if duzy:
        for a,b in zip(line,line[1:]):              # a wall against the open bay
            c, e, g, i = beside(a,w*.5), beside(b,w*.5), beside(a,w*.5-.22), beside(b,w*.5-.22)
            f.face([(*g,h+.3),(*c,h+.3),(*e,h+.3),(*i,h+.3)],'Granit')
            f.face([(*g,h),(*g,h+.3),(*i,h+.3),(*i,h)],'Granit')
            f.face([(*c,h),(*e,h),(*e,h+.3),(*c,h+.3)],'Granit')
        for i,q in enumerate(line[::-1][6::9]):
            latarnia(Frame(name+' • Latarnie',*beside(q,-w*.32),h),1.15,6. if i < 5 else 0.)
        for i,q in enumerate(line[::-1][4::7]):
            x, d = beside(q,-w*.36)
            g = Frame(name+' • Wędkarze',x,d,h,degrees(q[2])+180.)
            czlowiek(g,rng,.36)
            if i%2:
                g.tube((.08,-.1,.2),(.1,-1.,.62),.008,'Drewno',.004,n=3)
                g.box(.3,.05,.06,.14,.1,.12,'Niebieski')
    if piesi:
        for i,q in enumerate(line[3::8]):
            latarnia(Frame(name+' • Latarnie',*beside(q,.28),h),.9,4. if 2 < i < 8 else 0.)
        ludzie(name+' • Ludzie',[(*beside(q,rng.uniform(-.2,.2)),h,rng.choice((1,2,2,3))) for q in line[5::6]],rng,.3)
    end = line[0] if odwrotnie else line[-1]
    if latarnia_:
        g = Frame(name+' • Główka',*end[:2],0.)
        red = latarnia_ == 'Czerwone światło'
        q = 1.7 if duzy else 1.
        lathe(g,[(sea-.6,w*.85),(h+.05,w*.8)],'Beton',14)
        lathe(g,[(h+.05,.3*q),(h+.12,.3*q),(h+.14,.2*q),(h+.5*q,.17*q)],'Czerwony' if red else 'Zielony',12,lid=False)
        lathe(g,[(h+.5*q,.17*q),(h+.82*q,.15*q)],'Biały',12,lid=False)
        lathe(g,[(h+.82*q,.15*q),(h+1.12*q,.135*q)],'Czerwony' if red else 'Zielony',12)
        lathe(g,[(h+1.12*q,.24*q),(h+1.16*q,.24*q)],'Biały',12)
        lathe(g,[(h+1.16*q,.1*q),(h+1.34*q,.1*q)],latarnia_,10)
        lathe(g,[(h+1.34*q,.15*q),(h+1.46*q,.04*q)],'Czerwony' if red else 'Zielony',10)
        g.light(name,(0.,-.5*q,h+1.5*q),5.*q,.12,'ff5a48' if red else '5af0b0')
    return line


def szkolka(rng):
    """The sailing school's Optimists behind their coach, off the head of the pier."""
    f = Frame('Szkółka żeglarska')
    for i,(x,d,yaw) in enumerate(((-15.4,-17.6,200.),(-13.2,-20.4,190.),(-10.8,-18.2,205.),(-9.,-21.6,194.),(-12.,-24.4,186.),(-7.4,-17.2,208.),(-16.6,-22.6,196.))):
        optymista(f.child(x,d,sea+.02,yaw),1.05,('Płótno','Żółty','Płótno','Czerwony','Płótno','Błękitny','Płótno')[i],1.)
    rib(f.child(-6.6,-22.4,sea+.02,176.),1.5)


# --- Water -----------------------------------------------------------------------------------

lodzie = ((7.6,-13.4,-158.,3.6,1.),(12.6,-4.6,30.,2.2,.7),(-3.6,-27.4,-32.,2.2,.6),(-6.6,-22.4,176.,1.5,.5),(4.4,-30.6,146.,2.3,.6),(15.4,-23.,-150.,2.6,.8),(-12.6,-51.5,28.,3.7,.9))      # x, d, heading, length, wake


def woda():
    """Harbour water with lanes of wind, wakes and the light of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0f4a5c')
    ramp.color_ramp.elements[1].color = color('2a7687')
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def math(op, a, b):
        node = add('ShaderNodeMath')
        node.operation = op
        for socket,v in zip(node.inputs,(a,b)):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node
    mix = add('ShaderNodeMixRGB')
    link(field('Wiatr'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('7fb3c0')
    link(mix.outputs[0],bs.inputs['Base Color'])
    def grain(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.6
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The sun sets on one side and rises on the other. Each has a path of its own.
    parts = []
    for label,share in (('Zachód',dict(evening=1.4,dusk=.16)),('Wschód',dict(dawn=.8))):
        node = math('MULTIPLY',field(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    sun = math('ADD',*parts).outputs[0]
    link(math('MULTIPLY',sun,grain((2.4,2.4,1.),.5,.67)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(math('MULTIPLY',field('Piana'),grain((5.2,5.2,1.),.2,.6)).outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    fields = {'Piana':[],'Wiatr':[],'Zachód':[],'Wschód':[]}
    def swell(i, j):
        # Behind the horizon line the bay falls away with the painted one, for the tabs that look over it.
        d = -78.+(horizon+78.)*(j/230.)**.9 if j <= 230 else horizon+47.*((j-230)/24.)**1.25
        half = 26.+.14*max(0.,d)+.5*max(0.,d-horizon)
        x = -half+2.*half*i/170.
        roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        froth = 0.
        for a,b,yaw,l,power in lodzie:
            c, s = cos(radians(yaw)), sin(radians(yaw))
            back, side = -((x-a)*c+(d-b)*s)-.2*l, abs((d-b)*c-(x-a)*s)
            if back > -.6*l and side < 2.*l:
                k = max(0.,back)
                rim = exp(-((side-.13*l-.2*k)/(.07+.03*k))**2)*(back > 0. or side > .1*l)
                froth = max(froth,power*(rim+.9*exp(-(side/(.1*l+.04*k))**2)*(back > 0.))*exp(-k/(1.8*l+1.)))
        away = min(1.,max(0.,(d+10.)/40.))
        u = x*lens.scale(d)
        fields['Piana'].append(min(1.,froth))
        fields['Wiatr'].append(max(0.,min(.6,(.1+.36*away)*(.5+.5*sin(.52*d+.9*sin(.11*x+.4)+.07*x)*cos(.27*d-.05*x+1.))+.1*away)))
        for label,place in (('Zachód',sunset),('Wschód',sunrise)):
            fields[label].append(exp(-((u-place)/(1.+.035*max(0.,horizon-d)+.02*max(0.,d-horizon)))**2)*min(1.,max(0.,(d+58.)/30.)))
        z = .013*sin(.8*x+3.3*d+roll)+.008*cos(.947*x-5.2*d+.67*roll)+.02*fields['Piana'][-1]
        s, t = wzdluz(x,d)
        if s > nasada+1.4 and t < tyl+1.4 or x > max(-16.5,-16.1+.1*(d-30.)) and d > across(brzeg,x)+2.6:
            z -= 2.5                        # below the streets, which fall away as well
        return xyz(x,d,(sea if d <= horizon else min(sea,zatoka.base(d)+.03))+z)
    ob = grid_mesh('Port wewnętrzny',170,254,swell,'Fjord')
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


def flota(rng):
    """The boats that are under way."""
    f = Frame('Statki w drodze')
    tramwaj(f.child(*lodzie[0][:2],sea+.03,lodzie[0][2]),lodzie[0][3])
    jacht(f.child(*lodzie[1][:2],sea+.02,lodzie[1][2]),lodzie[1][3],'Granatowy',-1.)
    jacht(f.child(*lodzie[2][:2],sea+.02,lodzie[2][2]),lodzie[2][3],'Czerwony',1.)
    jacht(f.child(*lodzie[4][:2],sea+.02,lodzie[4][2]),lodzie[4][3],'Niebieski',-1.)
    holownik(f.child(*lodzie[5][:2],sea+.03,lodzie[5][2]),lodzie[5][3])
    kuter(f.child(*lodzie[6][:2],sea+.03,lodzie[6][2]),lodzie[6][3],'Niebieski')
    boja(f.child(-10.6,-39.5,sea),1.5,'Czerwony','Czerwone światło')
    boja(f.child(10.4,-38.,sea),1.3,'Zielony','Zielone światło')
    for x,d,yaw,l in ((-20.6,20.,24.,1.5),(-23.6,24.6,150.,1.2),(-19.4,27.4,30.,1.),(-24.6,13.,160.,1.8)):
        jacht(f.child(x,d,sea+.02,yaw),l,'Niebieski',1. if yaw < 90. else -1.)


def mewy(rng):
    """Gulls over the breakwater, around the masts and behind the boats."""
    f = Frame('Mewy')
    for i in range(26):
        x, d, z = ((rng.uniform(-15.,-8.),rng.uniform(-56.,-46.),rng.uniform(.5,3.)) if i < 11 else (rng.uniform(-14.,-3.),rng.uniform(-14.,2.),rng.uniform(3.,6.4)) if i < 18
                   else (rng.uniform(4.,14.),rng.uniform(-14.,8.),rng.uniform(1.,4.4)))
        g, lift, k = f.child(x,d,z,rng.uniform(0.,360.)), rng.uniform(-.03,.08), .85
        g.lump(0.,0.,0.,.085*k,.03*k,.032*k,'Biały',n=5)
        for s in (-1,1):
            g.face([(.045*k,s*.02*k,.01),(.02*k,s*.13*k,.02+lift),(-.03*k,s*.13*k,.02+lift),(-.045*k,s*.02*k,.01)][::s],'Biały')
            g.face([(.02*k,s*.13*k,.02+lift),(-.05*k,s*.27*k,.01+.6*lift),(-.03*k,s*.13*k,.02+lift)][::s],'Blacha')


def cumy():
    """Mooring lines and the gangways to both ships."""
    f = Frame('Cumy')
    for (s,t,z),(p,q) in (((-8.4,.5,.95),(-11.7,2.26)),((-8.6,.4,1.),(-15.,2.26)),((-7.6,.9,.8),(-5.1,2.26)),((8.2,.8,.9),(11.4,2.26)),((8.,.9,.9),(4.8,2.26)),
                          ((11.,.5,.5),(8.1,2.26)),((26.4,.6,.1),(28.,2.26)),((25.8,.7,.1),(21.3,2.26))):
        a, b = (*pirs(s,t),z), (*pirs(p,q),.16)
        f.line([tuple(a[c]+(b[c]-a[c])*u-(.5*u*(1.-u) if c == 2 else 0.) for c in range(3)) for u in (0.,.25,.5,.75,1.)],.014,'Płótno',n=4)
    for s,z in ((1.6,.85),(17.,.5)):
        a, b = (*pirs(s,1.2),z), (*pirs(s-1.8,2.6),.06)
        f.beam(a,b,.2,.04,'Blacha')
        for o in (-.1,.1):
            c, e = (*pirs(s+o,1.2),z+.26), (*pirs(s-1.8+o,2.6),.32)
            f.tube(c,e,.012,'Biały',n=4)


# --- Shore, town and hills --------------------------------------------------------------------

def lad(x, d, t):
    """Height of the shore t metres inland. Behind the horizon line the bay falls away, and the beach with it."""
    low = min(sea,zatoka.base(d)) if d > horizon else sea
    return low-.22*(d < horizon)+(teren(x,d)-.05-low+.22)*ease((t+.55)/2.2)


def plaza(rng):
    """The town beach beside the marina, the boulevard behind it and the green foot of the hill."""
    line = curve(brzeg,.62)
    def strip(name, t0, t1, m, mat, lift=0., ends=(0,None), flat=False):
        part = line[ends[0]:ends[1]]
        n = len(part)-1
        def vertex(i, j):
            t = t0+(t1-t0)*(1.-j/m)
            x, d = beside(part[i],-t)
            return xyz(x,d,(teren(x,d) if flat else lad(x,d,t))+lift)
        grid_mesh(name,n,m,vertex,mat)
    strip('Fine shingle',-.7,2.05,9,'Piasek')
    strip('Shore',1.95,6.6,9,'Trawnik',-.02)
    strip('Bulwar',2.1,2.95,1,'Płyty',.04,flat=True)
    for i,q in enumerate(line[8::3]):
        x, d = beside(q,-2.98)
        latarnia(Frame('Bulwar • Latarnie',x,d,teren(x,d)),.72,3.4 if i%4 == 1 else 0.)
        x, d = beside(q,-3.6)
        if i%3 and x < 1.:
            drzewo(Frame('Bulwar • Pnie',x,d,teren(x,d)-.03),rng.choice(('Lipa','Buk')),rng.uniform(.8,1.05),rng.uniform(.36,.46),rng,5,'Crown clusters • Bulwar')
    spots = []
    for i in range(44):
        q, t = line[rng.randrange(16,len(line)-2)], rng.uniform(.35,1.75)
        x, d = beside(q,-t)
        z = lad(x,d,t)+.01
        if i%2:
            parasol(Frame('Plaża • Parasole',x,d,z),.25,rng.choice(('Czerwony','Płótno','Błękitny','Żółty','Turkus')),.36)
        else:
            spots.append((x,d,z,rng.choice((1,2,3))))
    for q in line[6::5]:
        x, d = beside(q,-2.5)
        spots.append((x,d,teren(x,d)+.04,rng.choice((1,2,2))))
    ludzie('Plaża • Ludzie',spots,rng,.21)


def podloze():
    """Ground below the streets, for the seams between the quay, the hill and the centre."""
    def vertex(i, j):
        x = -7.+i
        near = min(31.6,(32.4-(x-srodek[0])*cu)/su)         # along the inland edge of the quay
        d = near+(98.-near)*(j/46.)**1.2
        return xyz(x,d,teren(x,d)-.14)
    grid_mesh('Northern shore',38,46,vertex,bd._matter('7f9466',(20.,.0,100.,.34)).name)


def teatr(rng):
    """The Musical Theatre between the beach and the centre: white blocks around a glazed foyer."""
    x, d, turn = 1.7, 31.7, 7.
    f = Frame('Teatr Muzyczny',x,d,teren(x,d)-.02,turn)
    bryla(f,obrys(4.4,2.2,(.5,0.,0.,0.)),2,.46,'Tynk biały',rng,pas=(.14,.9),takt=.3,filar=.12,warm=True)
    f.box(.5,.5,1.24,2.4,1.5,.7,'Tynk biały')
    f.box(1.,.8,1.82,1.3,1.,.5,'Tynk szary')
    f.box(-1.2,-1.3,.5,1.5,.5,.06,'Tynk biały')
    miasto.reserve(x,d,5.2,3.,radians(turn))


def krzyz():
    """The cross on Kamienna Góra, 25 m of steel lattice on the edge of the hill."""
    x, d = -8.7, 39.5
    f = Frame('Krzyż na Kamiennej Górze',x,d,teren(x,d)+.1)
    f.box(0.,0.,.06,.5,.5,.2,'Granit')
    f.box(0.,0.,1.1,.1,.09,2.1,'Stal')
    f.box(0.,0.,1.55,.84,.08,.1,'Stal')
    f.light('Krzyż',(.0,-.9,.2),9.,.1,'ffe6bd',(0.,0.,1.4))


def sea_towers(f, k, rng):
    """Two residential towers on a common base, k model metres per metre: 125 and 91 m, and a mast on the taller one."""
    h = 3.4*k
    base = [(k*x,k*y) for x,y in obrys(74.,30.,(10.,10.,0.,0.))]
    bryla(f,base,5,h,'Granit ciemny',rng,takt=6.*k,filar=.2,warm=True,attyka=.05)
    for x,w,n,r in ((-19.,26.,36,(3.,13.,3.,3.)),(18.,24.,26,(12.,3.,3.,3.))):
        g = f.child(k*x,0.,5*h)
        loop = [(k*a,k*b) for a,b in obrys(w,23.,r,4)]
        top = bryla(g,loop,n-5,h,'Wieże',rng,pas=(.24,.94),takt=4.4*k,filar=.2,attyka=.04)
        bryla(g.child(0.,k*2.,0.),[(.7*a,.7*b) for a,b in loop],2,h,'Granit ciemny',rng,z=top,pas=(.16,.9),takt=5.*k,filar=.1,attyka=.03)
        # A dark spine of glass between bays with balconies, on the side towards the harbour.
        panel(g,k*(.5 if x < 0. else -.5),-k*11.62,.5*(n-5)*h,k*3.2,(n-5)*h-.1,'Szkło')
        for s in (-1,1):
            for j in range(1,n-6):
                g.box(k*(s*5.2+(.5 if x < 0. else -.5)),-k*12.,(j+.12)*h,k*4.4,k*1.6,.26*h,'Wieże')
        if n > 30:
            g.tube((0.,k*2.,top),(0.,k*2.,top+19.*k),.9*k,'Stal ciemna',.35*k,n=6)
            g.lump(0.,k*2.,top+19.*k,1.*k,1.*k,1.*k,'Czerwone światło',n=5,bands=2)
    # The storeys that link them.
    link_ = f.child(0.,0.,5*h)
    bryla(link_,[(k*a,k*b) for a,b in obrys(14.,15.)],5,h,'Granit ciemny',rng,takt=4.6*k,filar=.2,attyka=.04)


def skwer(rng):
    """Kościuszki Square and the quay of the inner basin: promenade, lawns with limes and the road in front of the houses."""
    for t0,t1 in ((-11.4,-8.2),(-7.4,-4.2),(-3.4,-.2)):
        loop = [(28.7,t0),(30.1,t0),(30.1,t1),(28.7,t1)]
        Frame('Continuous park').face([(*pirs(*q),.05) for q in loop],'Trawnik')
        k = Frame('Worn stone')
        for a,b in zip(loop,loop[1:]+loop[:1]):
            k.face([(*pirs(*a),0.),(*pirs(*b),0.),(*pirs(*b),.054),(*pirs(*a),.054)],'Granit')
        for i in range(2):
            drzewo(molo('Skwer • Pnie',29.4+rng.uniform(-.15,.15),t0+.8+1.6*i),'Lipa' if i else 'Buk',rng.uniform(1.35,1.65),rng.uniform(.56,.68),rng,12,close=True)
        kwiaty(molo('Skwer • Rabaty',28.98,(t0+t1)*.5,.05,90.),1.7,.26,rng)
    Frame('Road bed').face([(*pirs(*q),.012) for q in ((30.5,-20.),(31.6,-20.),(31.6,7.),(30.5,7.))],'Asfalt')
    for i,t in enumerate((-12.,-9.6,-7.7,-5.1,-2.3,.4,2.6)):
        auto(molo('Skwer • Samochody',30.75 if i%2 else 31.24,t,.012,90. if i%2 else -90.),rng.uniform(.74,.84),
             rng.choice(('Biały','Blacha','Czerwony','Niebieski','Granatowy','Żółty')),i == 3)
    for i in range(6):
        latarnia(molo('Skwer • Latarnie',28.35,-10.6+2.5*i),1.25,7.)
        lawka(molo('Skwer • Ławki',28.45,-9.6+2.5*i,0.,90.),.6)
    for i in range(9):
        g = molo('Skwer • Polery',27.36,-11.2+1.6*i)
        g.tube((0.,0.,.03),(0.,0.,.18),.07,'Żelazo',n=7)
    # Three tall flagpoles where the pier begins, and a round bed.
    for i in range(3):
        flaga(molo('Skwer • Maszty',28.2,2.4+.8*i),2.3,.95,('Biały','Czerwony') if i != 1 else ('Granatowy','Biały','Granatowy'),4.*i)
    g = molo('Skwer • Klomb',29.3,1.1)
    lathe(g,[(0.,.72),(.14,.72),(.14,.62),(.1,.62)],'Granit',18)
    for r,n in ((.5,15),(.3,9),(.1,3)):
        for i in range(n):
            a = 2*pi*i/n
            g.lump(r*cos(a),r*sin(a),.17+.12*(.6-r),.1,.1,.08,('Róż','Czerwony','Biały')[int(r*5)%3] if i%4 else 'Trawnik',rng,n=6,bands=2)
    ludzie('Skwer • Ludzie',[(*pirs(rng.uniform(27.6,28.4),rng.uniform(-11.5,1.6)),.01,rng.choice((1,2,2,3))) for _ in range(20)]
           +[(*pirs(rng.uniform(31.6,31.8),rng.uniform(-11.,1.)),.01,2) for _ in range(6)],rng,.32)
    # Excursion boats at the quay.
    for i,(t,l) in enumerate(((-9.6,3.),(-5.8,2.5),(-2.6,2.3))):
        g = molo('Skwer • Statki',26.3-.12*l,t,sea+.02,90. if i != 1 else -90.)
        tramwaj(g,l,('Niebieski','Czerwony','Granatowy')[i]) if i != 1 else motorowka(g,l,'Granatowy')


def modernizm(rng):
    """White houses of the thirties around the square: round corners, ribbon windows and roof terraces."""
    f = Frame('Modernizm')
    rows = ((5.6,31.2,-4.,2.6,2.,5,(.8,0.,0.,0.)),(14.6,28.6,-28.,2.8,2.,5,(0.,.8,0.,0.)),(17.7,26.9,-30.,2.6,2.,4,(.8,0.,0.,0.)),(20.9,25.,-31.,3.,2.,6,(0.,.9,0.,0.)),
            (24.3,23.,-31.,2.8,2.,5,(.8,0.,0.,0.)),(27.6,21.,-31.,2.8,2.,5,(0.,.8,0.,0.)))
    for x,d,turn,w,l,n,r in rows:
        g = f.child(x,d,teren(x,d)-.02,turn)
        loop = obrys(w,l,r,6)
        top = bryla(g,loop,n,.33,rng.choice(('Tynk biały','Tynk biały','Tynk kremowy')),rng,takt=.3,filar=.24,parter='Tynk szary')
        g.box(.2*w,.12*l,top+.2,.42*w,.4*l,.34,'Tynk biały')
        g.box(.2*w,.12*l,top+.39,.5*w,.52*l,.04,'Tynk szary')
        miasto.reserve(x,d,w+.6,l+.6,radians(turn))
        s = -1 if r[0] else 1
        for j in range(1,n):
            a = pi*(1.5 if s > 0 else 1.)
            c = (s*(w*.5-.8),-(l*.5-.8))
            arc = [(c[0]+q*cos(a+pi*.5*i/6),c[1]+q*sin(a+pi*.5*i/6)) for q in (.8,1.02) for i in range(7)]
            for i in range(6):
                g.face([(*arc[i],j*.33),(*arc[7+i],j*.33),(*arc[8+i],j*.33),(*arc[i+1],j*.33)][::-1],'Tynk biały')
                g.face([(*arc[7+i],j*.33),(*arc[8+i],j*.33),(*arc[8+i],j*.33+.12),(*arc[7+i],j*.33+.12)],'Tynk biały')


def yacht_park(rng):
    """The fishing pier's new houses with the large yachts in front of them."""
    for s,t,w,l,n in ((16.6,-15.6,3.2,2.6,6),(21.2,-15.8,3.4,2.8,7),(26.,-16.,3.2,2.8,6),(18.6,-20.,3.4,2.6,7)):
        f = molo('Yacht Park',s,t)
        top = bryla(f,obrys(w,l,(.7,.7,.7,.7)),n,.4,'Tynk biały',rng,pas=(.2,.84),takt=.36,filar=.2)
        for j in range(1,n):
            f.shape([(*q,z) for z in (j*.4,j*.4+.05) for q in szersza(obrys(w,l,(.7,.7,.7,.7)),.16)],
                    [(i,(i+1)%24,24+(i+1)%24,24+i) for i in range(24)]+[tuple(range(24,48)),tuple(reversed(range(24)))],'Tynk ciepły')
        f.box(.3,0.,top+.18,.5*w,.5*l,.3,'Tynk ciepły')
    for s in (15.,19.6,24.2):
        g = molo('Yacht Park • Pomosty',s,-12.,sea,90.)
        g.box(1.9,0.,.12,3.8,.4,.1,'Pomost')
        for i in range(3):
            for side in (-1,1):
                l = rng.uniform(2.,2.7)
                h = molo('Yacht Park • Jachty',s,-12.,sea+.02,90.).child(.9+1.2*i,side*(.3+.52*l),0.,90.*side)
                motorowka(h,l,rng.choice(('Granatowy','Czarny','Blacha'))) if rng.random() < .55 else jacht(h,l,'Granatowy',1.,False)
    for loop in ([(13.1,-25.4),(14.3,-25.4),(14.3,-18.6),(13.1,-18.6)],[(13.1,-17.8),(14.3,-17.8),(14.3,-14.2),(13.1,-14.2)]):
        Frame('Continuous park').face([(*pirs(*q),.05) for q in loop][::-1],'Trawnik')
        k = Frame('Worn stone')
        for a,b in zip(loop,loop[1:]+loop[:1]):
            k.face([(*pirs(*a),0.),(*pirs(*b),0.),(*pirs(*b),.054),(*pirs(*a),.054)][::-1],'Granit')
    for i,(s,t) in enumerate(((13.7,-14.9),(13.7,-16.9),(13.7,-19.5),(13.7,-21.7),(13.7,-23.9),(15.4,-13.2),(18.9,-13.2),(22.4,-13.2),(25.6,-13.2))):
        drzewo(molo('Yacht Park • Pnie',s,t),'Lipa' if i%3 else 'Buk',rng.uniform(1.2,1.5),rng.uniform(.5,.62),rng,12,close=True)
    for i in range(5):
        latarnia(molo('Yacht Park • Latarnie',13.6+3.4*i,-12.45),1.2,7. if i in (0,2) else 0.)
        latarnia(molo('Yacht Park • Latarnie',12.75,-14.+(-2.8*i)),1.2,7. if i in (1,3) else 0.)
        lawka(molo('Yacht Park • Ławki',12.95,-15.4-2.8*i,0.,-90.),.6)
    for i,(s,t) in enumerate(((14.9,-14.),(15.6,-13.9),(18.6,-14.),(19.6,-14.1),(20.4,-13.8),(23.6,-14.1),(24.3,-13.9))):
        parasol(molo('Yacht Park • Parasole',s,t),.4,('Płótno','Granatowy','Płótno','Czerwony')[i%4])
    ludzie('Yacht Park • Ludzie',[(*pirs(rng.uniform(13.,26.),rng.uniform(-13.8,-12.6)),.01,rng.choice((1,2,2,3))) for _ in range(12)]
           +[(*pirs(rng.uniform(12.7,13.),rng.uniform(-24.,-13.6)),.01,rng.choice((1,2,2))) for _ in range(9)],rng,.32)


def port():
    """Container cranes on the Helskie quay and the gantries of the shipyard."""
    for i,(u,top,h,tone,raised) in enumerate(((13.4,.418,3.4,'2f6fae',True),(14.8,.417,3.4,'2f6fae',False),(16.2,.416,3.4,'2f6fae',True),(18.4,.415,3.6,'c9563a',True),(19.9,.414,3.6,'c9563a',False))):
        miasto.put(bd.crane(h,'harbour',tone=tone,raised=raised),*miasto.spot(u,top),-.5,name='Port • Suwnica %d'%i,haze=.12)
    miasto.put(bd.gantry(3.6,4.6,tone='d9b04a',trolley='c9402f'),*miasto.spot(21.8,.412),-.35,name='Port • Bramowa 1',haze=.16)
    miasto.put(bd.gantry(3.,3.8,tone='6f93a8',trolley='c9402f'),*miasto.spot(11.4,.4125),-.35,name='Port • Bramowa 2',haze=.18)


def horyzont():
    """The wooded moraine in three folds, and the headland of Redłowo with the cliff of Orłowo in front of the open bay."""
    def crest(*points):
        return [(u,(skyline-top)*lens.rise) for u,top in points]
    bd.hills('Wysoczyzna',crest((-31.,.431),(-20.,.426),(-14.,.4155),(-10.5,.4055),(-7.5,.4075),(-3.,.4085),(1.,.4045),(5.,.3945),(8.6,.385),(12.,.3785),(15.4,.3815),(19.,.374),(23.,.3785),(31.,.373)),
             190.,skyline,haze=.44,woods=('4d6a62','7d9377'),seed=5)
    bd.hills('Witomino',crest((-31.,.4315),(-17.,.4285),(-12.,.4195),(-8.,.4145),(-4.,.4175),(.6,.4135),(4.,.406),(7.4,.3965),(10.6,.392),(14.,.3955),(17.6,.387),(21.,.3895),(31.,.386)),
             160.,skyline,haze=.27,woods=('3f6052','6f8a5c'),seed=9)
    bd.hills('Kępa Redłowska',crest((-31.,.4325),(-19.7,.4325),(-19.2,.4295),(-18.7,.4185),(-17.,.4125),(-14.4,.411),(-11.4,.4175),(-9.,.4205),(-6.,.425),(0.,.428),(31.,.4305)),
             130.,skyline,haze=.16,woods=('33553f','64834c'),seed=3,skirt=lambda u: 0. if u < -16. else 2.6)
    # The clay cliff, fallen away to the beach.
    k = 1./lens.scale(128.)
    rng = Random(8)
    f = Frame('Valley • Klif w Orłowie')
    tone = bd._matter('dcc193',.2).name
    tops = []
    for i in range(15):
        u = -19.15+.2*i
        lift = .62*ease(i/4.)*(1.-.75*ease((i-8.)/7.))*rng.uniform(.8,1.12)
        x, z = lens.at(u,skyline+.0006,128.)
        tops.append((x,z,lift*k))
    for (x,z,a),(p,q,b) in zip(tops,tops[1:]):
        f.face([(x,128.,z),(p,128.,q),(p,128.5,q+b),(x,128.5,z+a)],tone)


# -------------------------------------------------------------------------------------------------

rng = Random(1909)
haze(['Wieże','Tynk biały','Tynk kremowy','Tynk piaskowy','Tynk szary','Tynk ciepły','Granit ciemny','Papa','Biały','Piasek','Trawnik'],16.,48.,.3)
group('09  •  Port wewnętrzny')
zatoka = bd.water('Zatoka Gdańska',near=horizon-1.,far=112.,level=sea-.03,top=skyline+.0004,deep='2a6478',haze=(.04,.4))
woda()
flota(rng)
szkolka(rng)
mewy(rng)
falochron('Falochron główny',[(24.,-74.),(14.,-59.),(5.,-49.6),(-2.4,-43.4),(-4.6,-41.8)],1.5,rng,latarnia_='Zielone światło',duzy=True)
falochron('Falochron południowy',[(-30.,-37.),(-22.,-33.6),(-15.4,-31.6)],1.2,rng,latarnia_='Czerwone światło',duzy=True)
group('10  •  Dar Pomorza')
statek = molo('Dar Pomorza',0.,0.,sea,180.)
dar_pomorza(statek,skala,rng)
for u,v,w in ((-5.,3.4,34.),(1.,3.6,40.),(6.4,3.2,30.)):
    statek.light('Dar Pomorza',(u,v,.5),w,.25,'ffe4bd',(u-.6,0.,4.2))
for u in (4.1,-1.2,-6.2):
    statek.light('Dar Pomorza • Maszty',(u+.9,1.1,1.7),34.,.2,'ffdfae',(u-.2,.1,7.))
group('11  •  Błyskawica')
okret = molo('ORP Błyskawica',18.4,.1,sea,180.)
blyskawica(okret,.144,rng)
okret.light('Błyskawica',(3.,3.,.5),22.,.25,'ffe9cc',(3.,0.,1.6))
okret.light('Błyskawica',(-5.,3.,.5),16.,.25,'ffe9cc',(-5.,0.,1.2))
group('12  •  Molo Południowe')
nabrzeza()
cumy()
ulica_na_molo(rng)
akwarium(rng)
budynki_molo(rng)
ludzie('Molo • Ludzie',[(*pirs(rng.uniform(-16.,25.),rng.uniform(2.6,4.)),.01,rng.choice((1,2,2,3,4))) for _ in range(38)]
       +[(*pirs(rng.uniform(-15.,24.),rng.uniform(9.6,10.3)),.01,rng.choice((1,2,2))) for _ in range(14)],rng)
group('13  •  Marina')
marina(rng)
group('14  •  Śródmieście')
plaza(rng)
podloze()
krzyz()
teatr(rng)
skwer(rng)
modernizm(rng)
wieze = Frame('Sea Towers',9.5,29.6,-.02,-10.)
sea_towers(wieze,.0405,rng)
miasto.reserve(9.5,29.6,4.4,2.6,radians(-10.))
wieze.light('Sea Towers',(-.8,-2.2,.3),30.,.2,'ffe2b8',(-.8,0.,3.))
yacht_park(rng)
port()


def srodmiescie(x, d):
    s, t = wzdluz(x,d)
    return s > nasada+6. and t < tyl-.4 and x > .5 or x > 1. and d > 33.


def kamienna_gora(x, d):
    return x <= 1.4 and d > across(brzeg,x)+3.4 and x > -17.6+.1*(d-30.)


miasto.fill(lambda x,d: 'quarter' if d < 62. else 'estate' if sin(.31*x+.2*d) > .35 else 'villas' if d < 84. else 'copse',
            walls=('f4efe4','efe4cc','e6d6b8','f7f3ea','d9cdb8','cfcbc4'),roofs=('8d8a88','9d9488','a05a44','7a7678'),roof=('flat','flat','flat','hip'),floors=(3,4,4,5),pane=(.86,.5),
            where=srodmiescie,lamps=4,lit=.32,leafy=.8,slabs=(4,5,5,6),trees=('44623f','547347','6b8650','3a5540'),fit=True)
miasto.stats()
gora = bd.City('Kamienna Góra',14,near=29.,far=100.,top=skyline-.0005,level=.02,turn=-.14,shrink=.5,cell=(5.2,4.4),storey=.27,pitch=.25,street=.26,warp=.2,haze=(.0,.34),start=28.)
gora.ground = teren
gora.reserve(-8.7,39.5,1.6,1.6)
gora.fill(lambda x,d: 'copse' if sin(.9*x+.5*d)+.5*sin(1.7*x-.8*d) > .1 or d > 60. else 'villas',
          walls=('f4efe4','efe4cc','e8d9bd','f7f3ea'),roofs=('a95c45','95503c','7d7472','b0694e'),floors=(2,2,3),where=kamienna_gora,lamps=2,lit=.34,leafy=1.3,
          trees=('3d5c3a','4d6d42','64814c','35523c'),drape=True)
gora.stats()
horyzont()
finish()

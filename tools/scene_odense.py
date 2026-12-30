"""Odense. Above Hans Christian Andersen's quarter, looking south by west (bearing about 190 degrees).

North is behind the viewer, so the churches show their long north sides with the choir on the left, and the evening
sun stands on the right. The panorama is squeezed to about three quarters of its true width. The old lanes and the
yellow corner house have been brought round to the front of the new museum, and the river is drawn more than twice as
wide as it is. A moated manor in the manner of Egeskov and the Little Belt have moved in from much farther away.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

from city_kit import city_pantiles, city_paving
from city_plots import Plots
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, moments

pitch, target = 15.5, 2.
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Kalk okker','e2a642','bd8230'), ('Kalk gul','efca7c','d0a658'), ('Kalk lysgul','f4e0ae','d9bf86'), ('Kalk rød','b34f39','8a392b'), ('Kalk hvid','f5f0e4','d8cfbe'),
        ('Kalk rosa','dda28c','bd8270'), ('Kalk blå','a3b8c2','7f97a4'), ('Kalk grøn','b3bf9d','8f9d7b'), ('Tegl rød','a9523f','7d3a2e'), ('Tegl mørk','7a4a3d','56332b'),
        ('Tegl gul','d3b27c','ab8a58'), ('Tegl lys','e6d3b6','c3ab88'), ('Tegl grå','a7a29a','7e7a74'), ('Sandsten','dccaa6','b7a37e'),
        ('Sokkel','3a3634','262322'), ('Granit','b4aba0','8a8278'), ('Fliser','d2c8b8','aea391'), ('Grus','e2cb9c','bfa474'), ('Jord','6f5540','4d3a2c'),
        ('Græs','7d9a4e','587638'), ('Eng','8aa455','638040'), ('Eng lys','9fb163','76904a'), ('Rådhustegl','b5503b','8a392c'), ('Kirketag','b35a42','87402f'), ('Skifer','616a74','454d57'), ('Kobber','74ab95','4f8270'), ('Zink','a9b2b6','818c92'), ('Tagpap','66686c','4b4d52'),
        ('Tømmer sort','332e2b','211e1c'), ('Tømmer brun','6a4431','472d21'), ('Tømmer rød','8c3d2f','672b22'), ('Plankeværk','8b5b3d','633f2b'), ('Lærk','c99860','a07443'),
        ('Lærk lys','dcb684','b98f5c'), ('Rygning','c9826a','a3604b'), ('Bark','705a48','4a3b2e')):
    surface(name,tone,.78,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone,shade in (('Tag rød','bf5a3c','8c3a29'), ('Tag lys','cd6d47','9c4a31'), ('Tag brun','984f3b','6a3427'), ('Tag mørk','83503f','5a362c')):
    city_pantiles(name,tone,shade)
for name,tone in (
        ('Hvid','fbf8f0'), ('Rød','c9382c'), ('Dannebrog','c8202f'), ('Blå','2f66a3'), ('Lyseblå','74aecb'), ('Marineblå','243a61'), ('Grøn','2f7a58'), ('Gul','f0bd42'), ('Orange','e5742f'),
        ('Sort','27272c'), ('Rosa','dc7490'), ('Lilla','9b8cc2'), ('Hud','dea27c'), ('Hud mørk','a46d4a'), ('Hår','3a2a22'), ('Hår lyst','b8935f'), ('Gummi','2a2a2e'),
        ('Dør grøn','3f6b55'), ('Dør blå','41617f'), ('Dør rød','8b3a30'), ('Dør brun','5f412f'), ('Tog hvid','eef0ee'), ('Tog rød','d8503a'), ('Sejldug','f6efe0')):
    surface(name,tone,.55)
city_paving(surface('Brosten','b3a48e',.82,texture=('857662',(1.7,1.9,2.1),.012)),.2,.15,radians(12.))
city_paving(surface('Bordursten','d0c5b2',.78,texture=('ab9f8b',(2.1,2.3,2.6),.01)),.34,.24,radians(12.))
city_paving(surface('Torv','cbbda4',.8,texture=('a3947c',(1.7,1.9,2.1),.01)),.5,.36,radians(-13.))
surface('Asfalt','72757a',.82,texture=('57595e',(2.,2.,2.),.008))
surface('Skinne','8d9094',.35,.6)
surface('Drivhus','b9d2d2',.12,.2)
surface('Jern','2e3335',.42,.4)
surface('Guld','e2b13e',.3,.75)
surface('Bilrude','31424c',.16,.3)
surface('Togrude','2c3a44',.16,.3)
surface('Kirkerude','3c4650',.3,.1)
surface('Lanterne','ffd693',.32,glow=6.)
surface('Hvidt lys','fff0c8',.3,glow=8.)
surface('Rødt lys','ff3a2c',.32,glow=6.)
surface('Sedum','8fa650',.86,texture=('66803b',(1.5,1.7,1.4),.03))
surface('Hæk','4c6a33',.88,texture=('2f4824',(7.,7.,7.),.045))
surface('Hæk top','6d8b42',.88,texture=('4a6930',(7.,7.,7.),.045))


def lys(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


def glasser(name, kinds, tones, rough=.3, metal=.15):
    """A family of panes: (tone, shade, light, strength)."""
    for i,(base,shade,tint,gain) in enumerate(kinds):
        surface('%s %d'%(name,i),base,rough,metal,(shade,(6.,6.,2.),.001))
        lys('%s %d'%(name,i),tint,gain,tones)
    return ['%s %d'%(name,i) for i in range(len(kinds))]


vindue = glasser('Vindue',(('4d6a7e','2d4154','986549',.02), ('5c6f7d','323b4a','c78747',.05), ('465d70','293240','ffc065',.6),
                           ('4a4b50','232329','ffbe73',1.6), ('564a43','2a2327','ef9340',1.25), ('625c5b','2b2a32','ffcf8c',2.)),(.5,.02,.5,.95,1.05))
museumsglas = glasser('Museumsglas',(('2f5363','1f3a48','ffb565',.7), ('3f6b7c','294a59','ffbf72',1.), ('588694','3a606d','ffca82',1.3)),(.1,.01,.05,.95,1.05),.16,.15)
glasser('Fjernlys',(('6d6a66','4a4846','ffc26a',.7), ('77736c','4f4c49','ffb75c',1.), ('807a70','55514c','ffd083',1.3)),(.35,.0,.3,1.,1.1))
lys('Togrude','ffd9a0',.55,(.2,0.,.12,.9,1.))
lys('Kirkerude','ffc477',.7,(.2,0.,.16,.9,1.))

for family,tones in (
        ('Lind',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Æble',('385731','4a6c39','61853f','7a9c49','93b157','adc369','c6d483')),
        ('Birk',('4a6a3a','5f8144','789a50','92b15f','abc470','c2d384','d6e09c')),
        ('Pil',('4a6142','5f7a4d','789258','92aa65','abbe77','c1ce8c','d5dca4')),
        ('Busk',('3c5733','4f6d3a','648343','7c994f','96ac5f','b0bf74','c9cf8d'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c8405f','f2b63c','8d86cf','f4ecdc','e58aa0')):
    foliage('Blomst %d'%i,tone,(tone,(9.,9.,9.),.02))


def rude(rng, varm=False):
    return vindue[rng.choice((2,3,3,4,4,5) if varm else (0,0,0,1,1,2,2,3,4,5))]


# --- The lie of the land -----------------------------------------------------------------------

brink, eng0, eng1 = 3., 60., 88.        # the town sinks from the brink to the meadows, which rise again behind the last roofs
fald = lens.recede(brink,0.,eng0,.474)


def eng(d):
    return lens.at(0.,.457-.041*(d-eng0)/(eng1-eng0),d)[1]


def jord(x, d):
    """Height of the ground, level around the museum."""
    return fald(d) if d < eng0 else eng(d)


def across(line, x):
    for (a,y),(b,z) in zip(line,line[1:]):
        if x <= b:
            return y+(z-y)*(x-a)/(b-a) if x > a else y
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


# The lanes, each with its width. The first three meet in front of the corner house.
hans_jensen = [(-34.,-21.4),(-24.,-18.6),(-14.,-16.),(-3.6,-14.9),(3.,-15.5),(9.,-16.6),(13.4,-17.6)]       # Hans Jensens Stræde
nedergade = [(-37.,-7.2),(-27.,-6.2),(-17.,-4.7),(-10.,-2.7),(-4.6,1.2)]
bangs_boder = [(-3.6,-14.9),(-3.2,-9.),(-3.7,-3.),(-5.4,3.4),(-8.4,10.)]
ramsherred = [(-2.6,-66.),(1.2,-54.),(3.5,-44.),(2.8,-34.),(.2,-26.),(-2.5,-19.4),(-3.6,-14.9)]
vest = [(-15.,-66.),(-13.,-50.),(-13.2,-38.),(-14.4,-27.),(-14.,-16.)]
oest = [(13.6,-66.),(13.,-50.),(11.6,-38.),(10.4,-28.),(9.2,-16.6)]
letbanen = [(25.4,-64.),(15.4,-17.),(11.5,0.),(7.,20.),(2.6,41.),(.6,50.)]                                  # Thomas B. Thriges Gade
plots = Plots()
haver = []                              # houses of the old quarter, for the plots behind them
lamper = [1]*16                         # garden lamps still to be placed


# --- Building blocks ---------------------------------------------------------------------------

def world(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def skive(f, points, d, mat, ud=-1.):
    """An upright face over an outline in (x, z), turned towards negative depth or, with ud=1, away from it."""
    area = sum(a*w-b*z for (a,z),(b,w) in zip(points,points[1:]+points[:1]))
    f.face([(x,d,z) for x,z in (points if area*ud < 0. else points[::-1])],mat)


def runde(f, x, d, z, r, mat, n=14):
    f.face([(x+r*cos(2*pi*i/n),d,z+r*sin(2*pi*i/n)) for i in range(n)],mat)


def drej(f, levels, mat, n=8, phase=None, lid=True, x=0., d=0.):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def baand(f, line, r0, r1, z, mat):
    """A strip between two offsets of a sampled line. z is a height above the ground."""
    for a,b in zip(line,line[1:]):
        f.face([(x,d,jord(x,d)+z) for x,d in (beside(a,r1),beside(b,r1),beside(b,r0),beside(a,r0))],mat)


def plads(f, loop, z, mat):
    """A level surface over an outline, whichever way round it is given."""
    area = sum(a*e-b*c for (a,b),(c,e) in zip(loop,loop[1:]+loop[:1]))
    f.face([(x,d,z) for x,d in (loop if area > 0. else loop[::-1])],mat)


def oval(x, d, w, l, turn=0., n=22, wob=.05):
    c, s = cos(radians(turn)), sin(radians(turn))
    out = []
    for i in range(n):
        a = 2*pi*i/n
        r = 1.+wob*sin(3*a+x)
        u, v = .5*w*r*cos(a), .5*l*r*sin(a)
        out.append((x+u*c-v*s,d+u*s+v*c))
    return out


def bue(f, x, z, w, h, d, mat, spids=False, n=8):
    """An arched opening in the plane d, standing on z. spids gives it a pointed head."""
    r = w*.5
    if spids:
        top = [(r,h-1.5*r),(.82*r,h-.86*r),(.45*r,h-.33*r),(0.,h),(-.45*r,h-.33*r),(-.82*r,h-.86*r),(-r,h-1.5*r)]
    else:
        top = [(r*cos(pi*i/n),h-r+r*sin(pi*i/n)) for i in range(n+1)]
    f.face([(x+a,d,z+b) for a,b in [(-r,0.),(r,0.)]+top],mat)


# --- Houses --------------------------------------------------------------------------------------

def tag(f, w, l, top, rise, mat, *, valm=(0.,0.), ud=.09, vs=.05, mur=None, brædt='Hvid'):
    """A tiled roof, its ridge along x. valm says for the left and right end how much of the gable is hipped, from 0 to 1."""
    a, b, r = w*.5+vs, l*.5+ud, top+rise
    e = top-ud*rise/(l*.5)
    ends = []
    for s,h in zip((-1.,1.),valm):
        ends.append((s*a,b*h,r-(r-e)*h,s*max(.03,a-.92*h*b)))
    (x0,y0,z0,r0), (x1,y1,z1,r1) = ends
    for s in (-1.,1.):
        loop = [(x0,s*b,e),(x1,s*b,e)]
        if 0. < valm[1] < 1.:
            loop.append((x1,s*y1,z1))
        loop += [(r1,0.,r),(r0,0.,r)]
        if 0. < valm[0] < 1.:
            loop.append((x0,s*y0,z0))
        f.face(loop if s < 0. else loop[::-1],mat)
        f.face([(x0,s*b,e-.05),(x1,s*b,e-.05),(x1,s*b,e),(x0,s*b,e)][::1 if s < 0. else -1],brædt)
    for s,h,(x,y,z,q) in zip((-1,1),valm,ends):
        if h > 0.:
            f.face([(x,-y,z),(x,y,z),(q,0.,r)][::s],mat)
            for t in (-1.,1.):
                f.tube((x,t*y,z+.01),(q,0.,r+.01),.03,'Rygning',n=4)
        if h < 1.:
            m, o = s*(w*.5+.002), l*.5      # a hair before the wall below, never in one plane with it
            wall = [(m,-o,top-.03),(m,o,top-.03)]+([(m,o*h,z-.04),(m,-o*h,z-.04)] if h > 0. else [(m,0.,r-.04)])
            f.face(wall[::s],mur)
            for t in (-1,1):                # verge boards
                f.face([(x+s*.004,t*b,e-.05),(x+s*.004,t*y,z-.05),(x+s*.004,t*y,z+.014),(x+s*.004,t*b,e+.014)][::-s*t],brædt)
    f.box((r0+r1)*.5,0.,r+.006,r1-r0,.1,.05,'Rygning')


def vindu(f, x, z, w, h, rng, *, ramme='Hvid', kryds=True, varm=False):
    """A casement window: frame, pane, a mullion and one bar."""
    panel(f,x,-.012,z,w+.055,h+.055,ramme)
    panel(f,x,-.02,z,w,h,rude(rng,varm))
    if kryds:
        panel(f,x,-.027,z,.016,h,ramme)
        panel(f,x,-.027,z+.16*h,w,.014,ramme)


def dør(f, x, w, h, mat, rng):
    f.box(x,-.07,.03,w+.16,.16,.06,'Granit')
    panel(f,x,-.012,.05+h*.5,w+.07,h+.05,'Hvid')
    panel(f,x,-.02,.05+h*.41,w,h*.8,mat)
    panel(f,x,-.02,.05+h*.92,w,h*.13,rude(rng))
    panel(f,x,-.027,.05+h*.41,.012,h*.76,'Hvid')


def bindingsværk(f, w, z0, z1, n, mat, skrå=True):
    """Sill, rail, plate, posts and corner braces of a timbered storey on the wall in front of f."""
    t, y, m = .05, -.007, z0+.42*(z1-z0)
    for z in (z0+.5*t,m,z1-.5*t):
        panel(f,0.,y,z,w,t,mat)
    for i in range(n+1):
        panel(f,(i/n-.5)*(w-t),y-.002,(z0+z1)*.5,t,z1-z0,mat)
    if skrå:
        for s in (-1,1):
            a, b, q = s*(w*.5-.05), s*(w*.5-.05-.8*w/n), .7*t
            f.face([(a,y,z0+q),(a,y,z0+t),(b,y,m),(b,y,m-q)][::s],mat)


def gavltømmer(f, l, top, rise, mat):
    """Timbers in the triangle of a gable."""
    for q in (.02,.36,.68):
        panel(f,0.,-.007,top+q*rise,l*(1.-q)*.94,.045,mat)
    for i in range(-2,3):
        x = i*l/5.4
        h = rise*(1.-abs(x)/(l*.5))*.94
        panel(f,x,-.009,top+h*.5,.042,h,mat)


def kvist(f, x, s, l, top, rise, w, h, tegl, rng, front='Hvid'):
    """A gabled dormer on the slope at s."""
    e = f.child(x,0.,0.,0. if s < 0 else 180.)
    y = -l*.5*(1.-.3)
    z, k = top+rise*.3, rise/(l*.5)
    back = y+h/k
    e.face([(-w*.5,y,z-.03),(w*.5,y,z-.03),(w*.5,y,z+h),(-w*.5,y,z+h)],front)
    e.face([(-w*.5,y,z+h),(w*.5,y,z+h),(0.,y,z+h+.4*w)],front)
    for t in (-1,1):
        e.face([(t*w*.5,y,z-.03),(t*w*.5,back,z+h),(t*w*.5,y,z+h)][::t],front)
        a, b = w*.5+.05, y-.05
        e.face([(t*a,b,z+h-.02),(0.,b,z+h+.4*w+.02),(0.,back+.4*w/k,z+h+.4*w+.02),(t*a,back,z+h-.02)][::-t],tegl)
    vindu(e.child(0.,y),0.,z+h*.46,w*.58,h*.68,rng)


def skorsten(f, x, z, h, mat='Tegl gul', w=.17):
    f.box(x,0.,z+h*.5-.14,w,w+.03,h+.28,mat)
    f.box(x,0.,z+h,w+.05,w+.08,.045,'Rygning')
    f.tube((x,0.,z+h),(x,0.,z+h+.08),.04,'Tag brun',.034,n=6)


def hus(f, w, l, rng, *, mur='Kalk okker', tegl='Tag rød', etager=1, h=.76, tømmer=None, stejl=1.04, valm=(0.,0.), kviste=0, døre=1, dør_='Dør grøn', takt=.5, bag=True,
        glas=(.19,.3), skorstene=(0.,), ramme='Hvid', butik=False):
    """A town house on a w by l plot. The front looks towards negative depth, the ridge runs along the street."""
    top, rise = etager*h+.08, stejl*l*.5
    a, b = w*.5, l*.5
    f.shape([(s*a*(1 if i in (1,2) else -1),(-b if i < 2 else b),z) for z in (-.5,top) for s in (1,) for i in range(4)],
            [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mur)
    f.box(0.,0.,-.19,w+.03,l+.03,.6,'Sokkel')
    f.box(0.,0.,top-.03,w+.05,l+.07,.06,'Hvid')
    n = max(2,round((w-.12)/takt))
    porte = set(rng.sample(range(n),min(døre,n)))
    for turn,m,t,k in ((0.,l,w,n),(180.,l,w,n if bag else 0),(90.,w,l,2),(-90.,w,l,2)):
        e = f.child(0.,0.,0.,turn).child(0.,-m*.5)
        for j in range(etager):
            z0, z1 = max(.11,j*h+.06), (j+1)*h+.05
            if tømmer:
                bindingsværk(e,t,z0,z1,k or n,tømmer)
            for i in range(k):
                x = ((i+.5)/k-.5)*(t-.05)
                if turn == 0. and j == 0 and i in porte:
                    dør(e,x,.21,.56,dør_,rng)
                elif turn == 0. and j == 0 and butik:
                    vindu(e,x,.4,min(.36,t/k-.1),.42,rng,ramme=ramme,varm=True)
                elif abs(turn) != 90. or rng.random() < .6:
                    vindu(e,x,z0+.6*(z1-z0),*glas,rng,ramme=ramme)
        if abs(turn) == 90.:
            v = valm[1 if turn > 0. else 0]
            if v < .7:
                if tømmer and v == 0.:
                    gavltømmer(e,l,top,rise,tømmer)
                vindu(e,0.,top+.3*rise,.17,.24,rng,ramme=ramme)
    tag(f,w,l,top,rise,tegl,valm=valm,mur=mur)
    for s in (-1,1) if kviste else ():
        for i in range(kviste):
            kvist(f,((i+.5)/kviste-.5)*w*.86,s,l,top,rise,.3,.26,tegl,rng)
    for x in skorstene:
        skorsten(f,x*w,top+rise,.3,rng.choice(('Tegl gul','Kalk hvid','Tegl rød')))
    return top+rise


# --- People, plants and street furniture --------------------------------------------------------

def lygte(f, h=1.1, watts=3., tændt=True, ind=0.):
    f.tube((0.,0.,0.),(0.,0.,h),.02*h,'Jern',.014*h,n=5)
    f.tube((0.,0.,h),(0.,0.,1.06*h),.03*h,'Jern',.09*h,n=6)
    f.lump(0.,0.,1.11*h,.07*h,.07*h,.06*h,'Lanterne',n=6)
    if tændt:
        f.light('Lygte',(ind*h,0.,.56*h),watts*h*h,.12*h,'ffc27c')      # below the eaves, on the street side of the post


def person(f, rng, h=.4, tøj=None):
    h *= rng.uniform(.88,1.1)
    cloth = tøj or rng.choice(('Hvid','Hvid','Blå','Rød','Gul','Lyseblå','Grøn','Rosa','Lilla','Marineblå','Orange'))
    legs, skin = rng.choice(('Marineblå','Marineblå','Kalk lysgul','Dør brun','Zink')), rng.choice(('Hud','Hud','Hud','Hud mørk'))
    for s in (-1,1):
        step = rng.uniform(.02,.1)*h
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Hår','Hår lyst','Hår lyst','Tømmer brun')),.045*h,n=6)


def folk(name, spots, rng, h=.4):
    """Couples and small groups around (x, d, how many)."""
    f = Frame(name)
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.24
            u, v = x+r*cos(a)+rng.uniform(-.04,.04), d+r*sin(a)+rng.uniform(-.04,.04)
            person(f.child(u,v,jord(u,v)+.03,rng.uniform(0.,360.)),rng,h)


def cyklist(f, rng, h=.42):
    """A cyclist riding towards +x."""
    for x in (-.3,.3):
        f.tube((x*h,-.012,.2*h),(x*h,.012,.2*h),.2*h,'Gummi',n=10)
        f.tube((x*h,-.014,.2*h),(x*h,.014,.2*h),.15*h,'Zink',n=10)
    f.line([(-.3*h,0.,.2*h),(-.06*h,0.,.55*h),(.26*h,0.,.56*h),(.3*h,0.,.2*h)],.02*h,rng.choice(('Rød','Blå','Sort','Grøn','Hvid')),n=4)
    for s in (-1,1):
        f.line([(-.08*h,s*.05*h,.66*h),(.1*h,s*.06*h,.5*h),(.02*h,s*.06*h,(.24-.08*s)*h)],.045*h,'Marineblå',n=4)
        f.tube((.06*h,s*.09*h,.98*h),(.27*h,s*.1*h,.68*h),.03*h,'Hud',n=3)
    f.tube((-.08*h,0.,.62*h),(.05*h,0.,1.04*h),.1*h,rng.choice(('Hvid','Gul','Rød','Lyseblå','Grøn','Orange')),.12*h,n=6)
    f.lump(.09*h,0.,1.15*h,.075*h,.07*h,.085*h,'Hud',n=6,bands=2)
    f.lump(.08*h,0.,1.19*h,.085*h,.08*h,.07*h,rng.choice(('Hår','Hår lyst','Hvid','Rød')),n=6,bands=2)


def træ(f, family, h, r, rng, count=8, name='Crown clusters • Haver', tæt=False):
    """A round broadleaf crown on a short trunk with a few limbs."""
    top = h-.8*r
    f.tube((0.,0.,-.02),(.03*h,0.,h*.5),.045*h**.7,'Bark',.03*h**.7,n=6)
    for i in range(3):
        a = 2.1*i+rng.random()
        f.tube((.025*h,0.,.42*h),(.4*r*cos(a),.4*r*sin(a),top),.02*h**.7,'Bark',.01,n=4)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        v, a = .95-1.5*(i+.5)/count, 2.39996*i+rng.random()
        u, s = sqrt(max(0.,1.-v*v)), r*rng.uniform(.46,.6)
        crown.spray(.56*r*u*cos(a),.56*r*u*sin(a),top+.44*r*v,s,s,s*.86,'%s %d'%(family,max(1,min(5,round(2.7+.8*v+rng.uniform(-.7,.7))))),rng,n=6,close=tæt)
    crown.finish_crown(first)


def pil(f, h, rng, strenge=78, name='Crown clusters • Pile'):
    """A weeping willow, a full dome whose strands hang almost to the water."""
    f.tube((0.,0.,-.05),(.05*h,0.,.5*h),.05*h,'Bark',.03*h,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(12):
        a, q = 2.4*i, .4*h*sqrt((i+.3)/12)
        crown.spray(q*cos(a),q*sin(a),h*(.86-1.1*(q/h)**1.5),.2*h,.2*h,.15*h,'Pil %d'%rng.randint(2,4),rng,n=6)
    for j in range(strenge):
        a, w = 2.4*j+rng.uniform(-.2,.2), h*rng.uniform(.3,.54)
        x, d, z = w*cos(a), w*sin(a), h*(.9-.86*(w/h)**1.5)
        low, tone, b = h*rng.uniform(.03,.2), rng.randint(1,4), .055*h
        for i in range(3):
            z0, z1 = z+(low-z)*i/3, z+(low-z)*(i+1.12)/3
            o, u = 1.+.03*i, 1.+.03*(i+1)
            c, s = -sin(a)*b*(1.-.2*i), cos(a)*b*(1.-.2*i)
            crown.face([(x*o-c,d*o-s,z0),(x*o+c,d*o+s,z0),(x*u+.4*c,d*u+.4*s,z1),(x*u-.4*c,d*u-.4*s,z1)],'Pil %d'%max(1,min(6,tone+rng.choice((-1,0,0,1)))))
    crown.finish_crown(first)


def busk(f, r, rng, blomst=None):
    g = f.child(name='Terrace flowers • Bede')
    g.lump(0.,0.,r*.8,r,r,r*.85,'Busk %d'%rng.randint(1,3),rng,n=7)
    if blomst is not None:
        for i in range(5):
            a = 2.4*i+rng.random()
            g.lump(r*.72*cos(a),r*.72*sin(a),r*rng.uniform(.8,1.5),r*.26,r*.26,r*.24,'Blomst %d'%blomst,rng,n=5,bands=2)


def stokroser(f, rng, n=3):
    """Hollyhocks along the foot of a wall."""
    g = f.child(name='Trailing flowers • Stokroser')
    for i in range(n):
        x, h, tone = .11*(i-(n-1)*.5)+rng.uniform(-.02,.02), rng.uniform(.4,.66), 'Blomst %d'%rng.choice((0,0,3,4,4))
        g.lump(x,0.,.06,.075,.06,.07,'Busk %d'%rng.randint(1,3),rng,n=5,bands=2)
        g.tube((x,0.,0.),(x+.02,-.01,h),.01,'Busk 2',.006,n=3)
        for k in range(5):
            g.lump(x+.02*k/5+rng.uniform(-.014,.014),-.015,h*(.42+.13*k),.034-.004*k,.03,.03,tone,rng,n=5,bands=2)


def hegn(f, x0, d0, x1, d1, slags, h=.42):
    """A fence, a clipped hedge or a garden wall between two points."""
    l = hypot(x1-x0,d1-d0)
    e = f.child((x0+x1)*.5,(d0+d1)*.5,0.,degrees(atan2(d1-d0,x1-x0)))
    if slags == 'hæk':
        e.box(0.,0.,.42*h,l,.15,.84*h,'Hæk')
        e.box(0.,0.,.9*h,l-.04,.11,.14*h,'Hæk top')
    elif slags.startswith(('Tegl','Kalk')):
        e.box(0.,0.,.5*h,l,.07,h,slags)
        e.box(0.,0.,h+.015,l+.03,.13,.045,'Tag rød')
    else:
        e.box(0.,0.,.5*h+.02,l,.024,h-.04,slags)
        e.box(0.,0.,h+.01,l+.03,.05,.025,slags)
        for i in range(max(2,round(l/.7))+1):
            u = (i/max(2,round(l/.7))-.5)*(l-.03)
            e.box(u,.022,.5*h,.035,.03,h+.04,slags)


def parasol(f, rng, dug, gæster=True):
    """A garden or café table below a parasol."""
    f.tube((0.,0.,0.),(0.,0.,.64),.013,'Hvid',n=5)
    drej(f,[(.5,.36),(.52,.35),(.67,.014)],dug,8)
    f.tube((0.,0.,.2),(0.,0.,.215),.13,'Hvid',n=8)
    for a in (20.,140.,260.):
        g = f.child(0.,0.,0.,a+rng.uniform(-20.,20.)).child(0.,-.23)
        g.box(0.,0.,.09,.11,.11,.022,'Lærk')
        g.box(0.,-.05,.17,.11,.016,.13,'Lærk')
        if gæster and rng.random() < .7:
            g.tube((0.,0.,.1),(0.,0.,.25),.04,rng.choice(('Hvid','Blå','Rød','Gul','Lyseblå','Grøn','Rosa')),.032,n=5)
            g.lump(0.,0.,.29,.028,.028,.036,'Hud',n=5,bands=2)
            g.lump(0.,-.004,.31,.03,.03,.026,rng.choice(('Hår','Hår lyst','Tømmer brun')),n=5,bands=2)


def cykel(f, h=.46):
    """A parked bicycle, its front wheel towards +x."""
    for x in (-.3,.3):
        f.tube((x*h,-.01,.2*h),(x*h,.01,.2*h),.2*h,'Gummi',n=9)
        f.tube((x*h,-.012,.2*h),(x*h,.012,.2*h),.15*h,'Zink',n=9)
    tone = 'Sort' if h < .46 else 'Rød'
    f.line([(-.3*h,0.,.2*h),(-.08*h,0.,.52*h),(.24*h,0.,.55*h),(.3*h,0.,.2*h)],.02*h,tone,n=4)
    f.line([(.24*h,0.,.55*h),(.2*h,0.,.68*h)],.016*h,tone,n=3)
    f.box(-.1*h,0.,.6*h,.14*h,.06*h,.04*h,'Sort')


def bil(f, l, lak):
    """A small parked car, its nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,lak)
    low = [(-.4*k,-.2*k),(.26*k,-.2*k),(.26*k,.2*k),(-.4*k,.2*k)]
    up = [(-.28*k,-.165*k),(.1*k,-.165*k),(.1*k,.165*k),(-.28*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],.36*k),(*up[i],.36*k)],'Bilrude')
    f.box(-.09*k,0.,.368*k,.4*k,.35*k,.025*k,lak)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Gummi',n=8)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Hvid')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Rød')


vind = 18.                              # where the wind blows to. The flags follow it, and move in the app


def flag(f, h, l, o=0.):
    """Dannebrog on its white pole."""
    f.tube((0.,0.,0.),(0.,0.,h),.011+.006*h,'Hvid',.008,n=5)
    f.lump(0.,0.,h,.02,.02,.02,'Guld',n=5,bands=2)
    us, vs = (0.,.11,.22,.324,.432,.55,.67,.78,.89,1.), (0.,.143,.286,.4286,.5714,.714,.857,1.)
    b = city_parts()
    points = [(l*u,.1*l*u*sin(6.4*u+.5*v),-.757*l*v-.1*l*u*u) for u in us for v in vs]
    for tone in ('Hvid','Dannebrog'):
        faces = [(i*8+j,i*8+j+1,i*8+j+9,i*8+j+8) for i in range(9) for j in range(7) if (i == 3 or j == 3) == (tone == 'Hvid')]
        used = sorted({k for quad in faces for k in quad})
        b.add([points[k] for k in used],[tuple(used.index(k) for k in quad) for quad in faces],tone)
    q = f.p(0.,0.,.985*h)
    b.draw('Dannebrog',C*q.x-S*q.y,S*q.x+C*q.y,q.z,radians(vind+o))['breeze'] = 1.


# --- The museum ------------------------------------------------------------------------------------

pavilloner = (('Foyer',5.,-7.2,2.9,1.55,.42,.42,60.,.95), ('Eventyrsal',.5,-3.9,2.5,1.5,.36,.4,150.,.7), ('Fyrtøjet',-.9,-10.4,1.4,1.05,.26,.24,250.,0.),
              ('Café',4.2,-.3,1.85,1.4,.3,.36,100.,0.), ('Havesal',7.6,-2.1,1.8,1.35,.3,.34,20.,.5))


def pavillon(navn, x, d, r, m, c, s, mod, hul):
    """A round glass hall behind a lattice of larch. Its planted roof is a shallow, tilted bowl, highest towards the bearing mod, some with a court in the middle."""
    f, mod, n = Frame('Museet',x,d), radians(mod), 2*round(8.5*r)
    def højde(q, a):
        return m+c*q*q+s*q*cos(a-mod)
    def flade(i, j):
        a, q = 2*pi*i/(2*n), (hul+(r-hul)*j/7)/r
        return xyz(x+q*r*cos(a),d+q*r*sin(a),højde(q,a))
    grid_mesh('Museet • Tag '+navn,2*n,7,lambda i,j: flade(2*n-i,j),'Sedum')
    ring = [2*pi*i/n for i in range(n+1)]
    for i,(a,b) in enumerate(zip(ring,ring[1:])):
        for q,ud in ((r,1),(hul,-1)) if hul else ((r,1),):
            k = q/r
            p, o = (q*cos(a),q*sin(a)), (q*cos(b),q*sin(b))
            f.face([(*p,højde(k,a)-.1),(*o,højde(k,b)-.1),(*o,højde(k,b)+.035),(*p,højde(k,a)+.035)][::ud],'Lærk lys')
            u, w = ((q-ud*.07)*cos(a),(q-ud*.07)*sin(a)), ((q-ud*.07)*cos(b),(q-ud*.07)*sin(b))
            f.face([(*p,højde(k,a)+.035),(*o,højde(k,b)+.035),(*w,højde(k,b)+.035),(*u,højde(k,a)+.035)][::ud],'Lærk lys')
        e = r-.5                            # the soffit, then the glass wall set back below it
        p, o, u, w = (r*cos(a),r*sin(a)), (r*cos(b),r*sin(b)), (e*cos(a),e*sin(a)), (e*cos(b),e*sin(b))
        f.face([(*u,højde(e/r,a)-.12),(*w,højde(e/r,b)-.12),(*o,højde(1.,b)-.1),(*p,højde(1.,a)-.1)],'Lærk')
        for q,ud in ((e,1),(hul+.1,-1)) if hul else ((e,1),):
            k = q/r
            p, o = (q*cos(a),q*sin(a)), (q*cos(b),q*sin(b))
            f.face([(*p,.03),(*o,.03),(*o,højde(k,b)-.1),(*p,højde(k,a)-.1)][::ud],museumsglas[(i*5+int(3*x))%3])
            f.tube((*p,.03),(*p,højde(k,a)-.1),.012,'Lærk lys',n=3)
        if i%2 == 0:
            q, b = r-.2, ring[i+2]
            p, o = (q*cos(a),q*sin(a)), (q*cos(b),q*sin(b))
            z, w = højde(q/r,a)-.08, højde(q/r,b)-.08
            f.tube((*p,.02),(*p,z),.034,'Lærk lys',n=4)
            f.tube((*p,.06),(*o,w-.02),.02,'Lærk lys',n=3)
            f.tube((*o,.06),(*p,z-.02),.02,'Lærk lys',n=3)
    drej(f,[(-.1,r+.06),(.03,r+.06)],'Fliser',n,0.)


def snirkel(x, d, r0, r1, a0, a1, n=None):
    """Points on a spiral around (x, d), angles in degrees."""
    n = n or max(4,round(abs(a1-a0)/24))
    return [(x+(r0+(r1-r0)*i/n)*cos(radians(a0+(a1-a0)*i/n)),d+(r0+(r1-r0)*i/n)*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]


def hæk(points, h, rng, t=.24):
    """A clipped hedge along a smooth line."""
    f, line = Frame('Museet • Hække'), curve(points,.24)
    form = ((-.5,-.05),(-.5,.86),(-.3,1.),(.3,1.),(.5,.86),(.5,-.05))
    pts = []
    for p in line:
        k = h*rng.uniform(.95,1.05)
        for u,v in form:
            x, d = beside(p,u*t+rng.uniform(-.012,.012))
            pts.append((x,d,jord(x,d)+v*k))
    n = len(form)
    sides, tops = [], []
    for i in range(len(line)-1):
        for j in range(n-1):
            (tops if 0 < j < 4 else sides).append((i*n+j,i*n+j+1,i*n+n+j+1,i*n+n+j))
    ends = [tuple(range(n))[::-1],tuple(range(len(pts)-n,len(pts)))]
    f.shape(pts,[q[::-1] for q in sides]+ends,'Hæk')
    f.shape(pts,[q[::-1] for q in tops],'Hæk top')


def museum(rng):
    for row in pavilloner:
        pavillon(*row)
    for x,d,w,l in ((2.9,-5.6,2.4,1.1),(6.4,-4.6,1.1,1.6),(5.9,-1.2,1.2,.9)):       # glazed links between the halls
        f = Frame('Museet',x,d)
        f.box(0.,0.,.42,w,l,.84,'Museumsglas 1')
        f.box(0.,0.,.9,w+.2,l+.2,.12,'Lærk lys')
        f.box(0.,0.,.97,w+.06,l+.06,.04,'Sedum')
    for line,h in (([(-2.35,-13.8),(-.4,-13.9),(1.1,-13.8)]+snirkel(1.2,-12.9,.9,.35,-60.,280.),.56),
                   ([(3.7,-14.0),(5.4,-14.2),(7.4,-14.5),(10.2,-14.7),(11.5,-13.3),(11.2,-10.6),(10.3,-8.6)]+snirkel(9.5,-7.8,.8,.3,-20.,300.),.56),
                   (snirkel(5.,-7.2,3.45,4.0,205.,322.),.5), (snirkel(7.6,-2.1,2.2,2.6,-60.,80.),.5),
                   (snirkel(-.9,-10.4,1.75,2.,150.,300.),.5), (snirkel(.5,-3.9,2.95,3.1,130.,262.),.5),
                   (snirkel(3.,-11.9,.35,1.05,0.,330.),.46), (snirkel(6.6,-12.4,1.25,1.4,-200.,120.),.5), (snirkel(9.7,-4.6,.3,1.,180.,520.),.46),
                   ([(-2.4,-1.),(-2.6,1.4),(-1.4,3.),(1.,3.3),(3.4,2.4)],.5), ([(6.4,2.4),(8.2,2.),(9.,.6)],.5)):
        hæk(line,h,rng)
    f = Frame('Lygter')
    for x,d in ((1.2,-7.4),(2.6,-10.4),(7.6,-9.8),(-2.,-8.7),(9.1,-3.9)):
        f.light('Museumslys',(x,d,.55),7.,.3,'ffbf7a')


def have(rng):
    """The garden: gravel walks, beds, the round pool and young trees."""
    k = Frame('Continuous park')
    plads(k,[(-2.55,-14.1),(3.,-14.6),(11.9,-15.6),(11.9,-10.),(9.7,0.),(8.6,4.),(-4.2,4.),(-3.,-1.),(-2.4,-6.)],.012,'Eng')
    sti = Frame('Gravel')
    for i,(line,w) in enumerate((([(2.35,-15.),(2.4,-13.4),(4.3,-11.6),(4.4,-10.)],.42), ([(4.,-10.6),(1.7,-10.2),(.6,-8.2),(-1.2,-7.4),(-2.6,-6.)],.3), ([(4.4,-10.9),(7.4,-10.7),(8.8,-9.),(9.,-6.4),(9.8,-3.)],.3))):
        baand(sti,curve(line,.5),-w,w,.024+.006*i,'Grus')
    f = Frame('Museet • Bassin',6.6,-12.4)
    drej(f,[(0.,.98),(.07,.98)],'Bordursten',28,0.)
    ring = [(6.6+.86*cos(2*pi*i/28),-12.4+.86*sin(2*pi*i/28)) for i in range(28)]
    mesh('Bassin',[xyz(x,d,.09) for x,d in ring],[tuple(range(28))],'Fjord')
    t = Frame('Museet • Træer')
    for x,d,h,art in ((-1.8,-12.8,1.5,'Birk'),(8.8,-13.2,1.8,'Birk'),(10.3,-11.6,1.6,'Æble'),(10.2,-5.4,1.6,'Birk'),(-1.7,-6.8,1.4,'Æble'),(1.4,1.9,1.5,'Lind'),(-1.4,1.4,2.,'Birk'),
                      (9.9,-9.4,1.4,'Æble'),(-.4,2.8,1.6,'Birk')):
        træ(t.child(x,d),art,h,.42*h,rng,9,'Crown clusters • Museumshave',tæt=True)
    for _ in range(260):
        x, d = rng.uniform(-2.2,11.),rng.uniform(-13.5,3.)
        if any(hypot(x-p[1],d-p[2]) < p[3]+.25 for p in pavilloner) or hypot(x-6.6,d+12.4) < 1.1 or any(abs(x-u) < w and abs(d-v) < w for u,v,w in ((2.4,-13.6,.6),(3.4,-12.4,.6),(4.3,-11.,.7))):
            continue
        busk(t.child(x,d,.01),rng.uniform(.08,.15),rng,rng.choice((0,1,2,2,3,3,4)))


def hjørnehus(rng):
    """The yellow corner house where the writer is said to have been born, with the wings of the old museum and its domed hall behind."""
    f = Frame('H. C. Andersens Hus')
    x1, d0 = -4.1, -13.9
    w = Frame('H. C. Andersens Hus',-6.55,d0+1.05)
    hus(w,4.9,2.1,rng,mur='Kalk okker',tegl='Tag rød',h=.84,valm=(0.,1.),stejl=1.1,døre=1,dør_='Dør grøn',skorstene=(),takt=.6,glas=(.23,.34))
    q = Frame('H. C. Andersens Hus',x1-1.09,d0+3.44,0.,90.)
    hus(q,6.8,2.1,rng,mur='Kalk okker',tegl='Tag rød',h=.84,valm=(1.,.45),stejl=1.1,døre=1,dør_='Dør grøn',skorstene=(),takt=.6,glas=(.23,.34))
    skorsten(f.child(-5.3,d0+1.05),0.,1.9,.75,'Kalk okker',.26)
    m = Frame('H. C. Andersens Hus',-8.3,-8.6)
    hus(m.child(.4,2.6),4.6,2.,rng,mur='Kalk rød',tegl='Tag lys',h=.84,skorstene=())
    drej(m,[(0.,1.25),(1.25,1.25)],'Kalk gul',8)
    drej(m,[(1.25,1.36),(1.33,1.36)],'Hvid',8)
    drej(m,[(1.33,1.28),(1.56,1.12),(1.76,.86),(1.9,.5),(1.94,.42)],'Kobber',16,0.)
    drej(m,[(1.94,.36),(2.1,.36)],'Museumsglas 1',8)
    drej(m,[(2.1,.42),(2.26,.02)],'Kobber',8)
    for i in range(8):
        e = m.child(0.,0.,0.,45.*i).child(0.,-1.25*cos(pi/8))
        bue(e,0.,.3,.34,.7,-.012,'Hvid')
        bue(e,0.,.33,.27,.63,-.02,rude(rng))
    flag(Frame('Flagstænger',-2.75,-13.3),2.7,.85)


# --- The old quarter -----------------------------------------------------------------------------------

kalk = ('Kalk okker','Kalk okker','Kalk gul','Kalk gul','Kalk rød','Kalk rød','Kalk hvid','Kalk lysgul','Kalk rosa','Kalk blå','Kalk grøn')
tegltage = ('Tag rød','Tag rød','Tag lys','Tag lys','Tag brun','Tag mørk')
døre_ = ('Dør grøn','Dør blå','Dør rød','Dør brun')


def reserver(points, w):
    for p in curve(points,.8):
        plots.reserve(p[0],p[1],1.,w,p[2],fixed=True)


def række(points, side, s0, s1, rng, *, bred=1.6, etager=(1,1,1,2), w=(2.1,3.6), l=(1.9,2.2), tømret=.3, hul=.06, h=.76):
    """Old houses along one side of a lane, between two distances from its beginning. side 1 is the right-hand side."""
    line, s, last = curve(points,.25), s0, None
    while s < s1-1.4:
        b = min(rng.uniform(*w),s1-s)
        if rng.random() < hul:              # a gate with a view into the yard
            s += rng.uniform(.9,1.4)
            continue
        dyb = rng.uniform(*l)
        p = line[min(len(line)-1,int((s+b*.5)/.25))]
        x, d = beside(p,side*(bred*.5+.16+dyb*.5))
        a = degrees(p[2])+(180. if side > 0 else 0.)
        if plots.fits(x,d,b-.24,dyb-.16,radians(a)):
            plots.reserve(x,d,b,dyb,radians(a),fixed=True)
            haver.append((x,d,a,b,dyb))
            n = rng.choice(etager)
            tømmer = rng.choice(('Tømmer sort','Tømmer sort','Tømmer brun','Tømmer rød')) if rng.random() < tømret else None
            mur = rng.choice([m for m in (('Kalk hvid','Kalk gul','Kalk okker','Kalk lysgul') if tømmer else kalk) if m != last])
            last = mur
            f = Frame('Kvarteret',x,d,jord(x,d),a)
            hus(f,b-.02,dyb,rng,mur=mur,tegl=rng.choice(tegltage),etager=n,h=h*rng.uniform(.94,1.08),tømmer=tømmer,stejl=rng.uniform(.98,1.16),
                valm=rng.choice(((0.,0.),(0.,0.),(0.,0.),(.45,0.),(0.,.45),(.45,.45))),kviste=rng.choice((0,0,1,2)) if b > 2.4 else 0,dør_=rng.choice(døre_),
                skorstene=rng.choice(((0.,),(-.3,),(.3,),(-.3,.3))))
            for k in range(rng.choice((0,1,1,2))):
                stokroser(f.child(rng.uniform(-.42,.42)*b,-dyb*.5-.09),rng,rng.choice((2,3,4)))
        s += b


def baghave(f, b, g, rng):
    """The plot behind a house: a paved corner with a table, lawn, beds, a fruit tree, often a side wing or a shed."""
    bund = rng.choice(('Græs','Eng','Eng lys','Eng','Eng lys','Grus') if g < 2.4 else ('Græs','Eng','Eng lys','Eng'))
    f.child(name='Continuous park').face([(-b*.5,-g*.5,.012),(b*.5,-g*.5,.012),(b*.5,g*.5,.012),(-b*.5,g*.5,.012)],bund)
    slags = rng.choice(('hæk','hæk','hæk','Tømmer sort','Plankeværk','Tømmer rød','Kalk hvid','Tegl rød','Kalk gul'))
    h = rng.uniform(.36,.5)
    hegn(f,-b*.5+.06,-g*.5+.1,-b*.5+.06,g*.5-.08,slags,h)
    hegn(f,-b*.5+.1,g*.5-.06,b*.5-.02,g*.5-.06,rng.choice((slags,slags,'hæk','Plankeværk')),h)
    s, optaget = rng.choice((-1,1)), []
    if g > 2.6 and b > 2.2 and rng.random() < .55:
        l, w = rng.uniform(1.4,min(2.6,g-1.)), rng.uniform(.95,1.15)
        e = f.child(s*(b*.5-.14-w*.5),-g*.5+l*.5-.02,0.,90.*s)
        tømmer = rng.choice((None,'Tømmer sort','Tømmer sort','Tømmer rød'))
        hus(e,l,w,rng,mur=rng.choice(('Kalk hvid','Kalk gul','Kalk okker') if tømmer else ('Tegl rød','Kalk gul','Kalk hvid','Kalk rød')),tegl=rng.choice(('Tag rød','Tag brun','Tag lys')),
            h=.62,tømmer=tømmer,stejl=.86,skorstene=(),takt=.62,glas=(.17,.25),dør_=rng.choice(('Dør grøn','Dør blå','Dør brun')))
        optaget.append((s*(b*.5-.14-w*.5),-g*.5+l*.5,.5*w+.1,.5*l+.1))
    elif g > 2. and rng.random() < .5:
        w, l = rng.uniform(.9,1.3), rng.uniform(.65,.85)
        x, d = s*(b*.5-.2-w*.5), g*.5-.2-l*.5
        e, mur = f.child(x,d), rng.choice(('Tømmer sort','Plankeværk','Tømmer rød','Kalk gul'))
        e.box(0.,0.,.24,w,l,.6,mur)
        panel(e.child(0.,-l*.5),-.12*w,-.01,.22,.2,.4,'Hvid')
        panel(e.child(0.,-l*.5),-.12*w,-.018,.22,.16,.36,'Dør grøn')
        tag(e,w,l,.54,.34,rng.choice(('Tagpap','Tag brun','Tag rød')),mur=mur,ud=.06)
        optaget.append((x,d,.5*w+.1,.5*l+.1))
    def frit(x, d, r):
        return abs(x) < b*.5-r*.7 and abs(d) < g*.5-r*.7 and all(abs(x-u) > w+r or abs(d-v) > l+r for u,v,w,l in optaget)
    x, d = -s*b*.2, -g*.5+.55
    if frit(x,d,.5):
        f.child(name='Worn stone').face([(x-.6,d-.42,.026),(x+.6,d-.42,.026),(x+.6,d+.42,.026),(x-.6,d+.42,.026)],'Bordursten')
        if rng.random() < .62:
            parasol(f.child(x,d,.03),rng,rng.choice(('Hvid','Sejldug','Rød','Grøn','Gul','Lyseblå')),rng.random() < .6)
            if lamper and rng.random() < .8:
                lamper.pop()
                f.light('Lygte',(x+.5,d+.2,.5),2.6,.15,'ffb56a')
                f.tube((x+.5,d+.2,.03),(x+.5,d+.2,.42),.012,'Jern',n=4)
                f.lump(x+.5,d+.2,.46,.045,.045,.055,'Lanterne',n=6,bands=2)
        optaget.append((x,d,.5,.4))
    for _ in range(30):
        h = rng.uniform(1.25,1.95)
        x, d = rng.uniform(-.5,.5)*b, rng.uniform(-.2,.5)*g
        if frit(x,d,.36*h):
            træ(f.child(x,d),rng.choice(('Æble','Æble','Lind','Birk')),h,.42*h,rng,8,'Crown clusters • Haver')
            optaget.append((x,d,.2*h,.2*h))
            break
    if g > 1.9 and rng.random() < .55:
        for _ in range(12):                 # a kitchen garden in rows
            x, d = rng.uniform(-.3,.3)*b, rng.uniform(0.,.35)*g
            if frit(x,d,.42):
                f.child(name='Bank').face([(x-.44,d-.36,.024),(x+.44,d-.36,.024),(x+.44,d+.36,.024),(x-.44,d+.36,.024)],'Jord')
                k = f.child(name='Terrace flowers • Bede')
                for i in range(4):
                    tone = rng.choice(('Busk 3','Busk 4','Busk 5','Busk 2'))
                    for j in range(6):
                        k.lump(x-.36+.145*j,d-.27+.18*i,.05,.05,.05,.05*rng.uniform(.8,1.5),tone,rng,n=5,bands=2)
                optaget.append((x,d,.45,.37))
                break
    if g > 2.4:
        for _ in range(14):
            x, d = rng.uniform(-.36,.36)*b, rng.uniform(-.1,.4)*g
            if frit(x,d,.5):
                k = f.child(x,d,.012,rng.choice((0.,90.)))
                if rng.random() < .55:      # a greenhouse
                    k.box(0.,0.,.2,.86,.56,.4,'Drivhus')
                    k.shape([(-.45,-.3,.4),(.45,-.3,.4),(.45,.3,.4),(-.45,.3,.4),(-.45,0.,.6),(.45,0.,.6)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],'Drivhus')
                    for u in (-.43,-.215,0.,.215,.43):
                        for q in (-1,1):
                            k.tube((u,q*.287,0.),(u,q*.302,.4),.012,'Hvid',n=3)
                            k.tube((u,q*.302,.406),(u,0.,.608),.012,'Hvid',n=3)
                    k.tube((-.45,0.,.612),(.45,0.,.612),.016,'Hvid',n=4)
                else:                       # a trampoline
                    drej(k,[(.2,.44),(.235,.44)],'Lyseblå',16)
                    runde_ = [(.35*cos(2*pi*i/16),.35*sin(2*pi*i/16),.243) for i in range(16)]
                    k.face(runde_,'Sort')
                    for i in range(5):
                        a = 2*pi*i/5
                        k.tube((.4*cos(a),.4*sin(a),0.),(.4*cos(a),.4*sin(a),.2),.014,'Zink',n=4)
                optaget.append((x,d,.46,.46))
                break
    for _ in range(12):                     # a second, smaller tree
        x, d = rng.uniform(-.45,.45)*b, rng.uniform(-.3,.45)*g
        if g > 2.8 and frit(x,d,.42):
            træ(f.child(x,d),rng.choice(('Æble','Birk')),rng.uniform(.95,1.25),.44,rng,7,'Crown clusters • Haver')
            optaget.append((x,d,.25,.25))
            break
    tone = rng.choice((0,1,2,3,4))
    for i in range(int(g/.34)):
        d = -g*.5+.3+.34*i
        if rng.random() < .75 and frit(-b*.5+.24,d,.1):
            busk(f.child(-b*.5+.24,d),rng.uniform(.08,.14),rng,rng.choice((tone,tone,None,3)))
    if rng.random() < .3 and frit(0.,0.,.2):
        person(f.child(rng.uniform(-.2,.2),rng.uniform(-.2,.2),.02,rng.uniform(0.,360.)),rng,.5)


def baghaver(rng):
    """Give every house in the old quarter the plot that is still free behind it."""
    for x,d,a,b,dyb in haver:
        f = Frame('Haver',x,d,0.,a)
        for g in (4.8,4.2,3.6,3.,2.5,2.,1.6):
            u, v = world(f,0.,dyb*.5+.06+g*.5)
            if v+g*.5 < brink and plots.fits(u,v,b-.1,g-.1,radians(a)):
                plots.reserve(u,v,b,g,radians(a),fixed=True)
                baghave(Frame('Haver',u,v,0.,a),b-.05,g-.04,rng)
                break


def hjørnehave(rng):
    """A low walled garden across from the corner house, so that its yellow front stays open to view."""
    f = Frame('Haver',-6.9,-18.6)
    f.child(name='Continuous park').face([(-2.6,-2.2,.012),(2.6,-2.2,.012),(2.2,2.,.012),(-2.6,1.7,.012)],'Eng lys')
    hegn(f,-2.6,1.55,2.1,1.9,'Kalk hvid',.3)
    hegn(f,-2.6,-2.2,-2.6,1.5,'hæk',.36)
    hegn(f,-2.6,-2.2,2.6,-2.2,'hæk',.36)
    hegn(f,2.6,-2.2,2.15,1.8,'Kalk hvid',.3)
    sti = f.child(name='Gravel')
    sti.face([(-.25,-2.1,.026),(.25,-2.1,.026),(.25,1.6,.026),(-.25,1.6,.026)],'Grus')
    sti.face([(-2.4,-.45,.03),(2.2,-.45,.03),(2.2,-.05,.03),(-2.4,-.05,.03)],'Grus')
    for i,(x,d) in enumerate(((-1.4,.7),(1.2,.75),(-1.4,-1.3),(1.3,-1.3))):
        for j in range(17):
            a = 2.4*j
            q = .16*sqrt(j)
            busk(f.child(x+1.2*q*cos(a),d+.75*q*sin(a),.01),rng.uniform(.08,.13),rng,(0,3,4,1)[(i+j%2)%4])
    for x,d in ((-2.1,-1.8),(2.1,-1.8),(-2.1,1.1)):
        træ(f.child(x,d),'Æble',rng.uniform(.95,1.1),.42,rng,7,'Crown clusters • Haver',tæt=True)
    for x,a in ((-.9,8.),(.9,-8.)):
        b = f.child(x,-.75,.03,a)
        b.box(0.,0.,.12,.6,.16,.03,'Lærk')
        b.box(0.,.085,.22,.6,.025,.1,'Lærk')
        for s in (-1,1):
            b.box(s*.23,0.,.055,.03,.14,.11,'Jern')
    person(f.child(-.9,-.62,.03,20.),rng,.46)
    person(f.child(.1,.9,.03,140.),rng,.48)


def forplads(rng):
    """Curled hedges and beds across the lane from the museum gate."""
    f = Frame('Haver',1.7,-18.)
    f.child(name='Continuous park').face([(-2.2,-1.6,.012),(2.2,-1.6,.012),(2.2,1.3,.012),(-2.2,1.5,.012)],'Eng')
    for line,h in ((snirkel(.7,-17.9,.3,1.05,20.,400.),.4),(snirkel(2.9,-18.1,.25,.9,200.,-160.),.38)):
        hæk(line,h,rng,.2)
    t = Frame('Museet • Træer')
    træ(t.child(.7,-17.9),'Birk',1.25,.5,rng,8,'Crown clusters • Museumshave',tæt=True)
    træ(t.child(2.9,-18.1),'Æble',1.15,.48,rng,8,'Crown clusters • Museumshave',tæt=True)
    for i in range(46):
        x, d = rng.uniform(-.4,3.8), rng.uniform(-19.5,-16.7)
        if min(hypot(x-.7,d+17.9),hypot(x-2.9,d+18.1)) > 1.15:
            busk(t.child(x,d,.01),rng.uniform(.08,.14),rng,rng.choice((0,1,2,3,3,4)))


def stræde(points, z=.02, bred=1.6):
    """Cobbles between two rows of flagstones."""
    line = curve(points,.6)
    baand(Frame('Road bed'),line,-bred*.5+.2,bred*.5-.2,z,'Brosten')
    for s in (-1,1):
        baand(Frame('Service lane'),line,*sorted((s*(bred*.5-.2),s*(bred*.5+.18))),z+.006,'Bordursten')
    reserver(points,bred+.1)


def pladser():
    """Small squares where the lanes meet."""
    f = Frame('Quay coping')
    for x,d,w,l,a in ((-3.5,-14.9,3.6,2.5,0.),(-13.9,-15.9,3.,2.4,8.),(9.3,-16.7,2.9,2.4,-8.)):
        plads(f,oval(x,d,w,l,a,24,0.),.064,'Brosten')


def kvarter(rng):
    for i,vej in enumerate((ramsherred,vest,oest,nedergade,bangs_boder,hans_jensen)):
        stræde(vej,.016+(.018 if vej is hans_jensen else .009 if vej is bangs_boder else 0.))
    pladser()
    række(ramsherred,1,4.,49.,rng,tømret=.5)
    række(ramsherred,-1,4.,45.,rng,tømret=.6)
    række(vest,1,3.,46.,rng,etager=(1,1,2))
    række(vest,-1,3.,47.,rng,etager=(1,2,2))
    række(oest,1,3.,46.,rng,etager=(1,1,2))
    række(oest,-1,3.,46.,rng,etager=(1,1,2))
    række(hans_jensen,-1,2.,27.,rng,etager=(1,1,2))
    række(hans_jensen,1,2.,21.,rng,etager=(1,1,2))
    række(hans_jensen,1,41.,48.,rng,etager=(1,))
    række(bangs_boder,-1,10.,17.,rng,etager=(1,2,2))
    række(nedergade,-1,1.,30.,rng,etager=(1,2,2))
    række(nedergade,1,1.,30.,rng,etager=(1,1,2))


def gårde(rng, count=90):
    """Trees, sheds and flowering shrubs in the corners that are left over."""
    t = Frame('Gårde')
    done = 0
    for _ in range(3400):
        if done == count:
            break
        x, d = rng.uniform(-27.,24.), rng.uniform(-62.,2.6)
        if d > -15. and -4.6 < x < 13.:
            continue
        h = rng.uniform(1.1,2.)
        if plots.fits(x,d,.62*h,.62*h):
            plots.reserve(x,d,.62*h,.62*h,0.,fixed=True)
            træ(t.child(x,d,jord(x,d)),rng.choice(('Æble','Lind','Æble','Birk')),h,.42*h,rng,8,'Crown clusters • Haver')
            done += 1
    for _ in range(2600):
        x, d = rng.uniform(-24.,20.), rng.uniform(-60.,2.6)
        if d > -15. and -4.6 < x < 13. or not plots.fits(x,d,.7,.6):
            continue
        plots.reserve(x,d,.9,.8,0.,fixed=True)
        tone = rng.choice((0,1,2,3,4,None))
        for i in range(rng.choice((3,4,5))):
            a, q = 2.4*i+rng.random(), .13*sqrt(i)
            busk(t.child(x+1.4*q*cos(a),d+q*sin(a),.01),rng.uniform(.09,.17),rng,tone if rng.random() < .8 else None)


def bagtorv(rng):
    """The street between the museum garden and the town: trees, parked cars and passers-by."""
    t, b = Frame('Thriges Gade • Træer'), Frame('Biler')
    for i in range(9):
        x, d = -13.+2.*i+rng.uniform(-.2,.2), 4.9+.12*i
        træ(t.child(x,d,jord(x,d)),'Lind',rng.uniform(1.1,1.35),.44,rng,6,'Crown clusters • Thriges Gade')
    for i,lak in enumerate(('Hvid','Rød','Zink','Lyseblå','Marineblå','Hvid')):
        x = -12.+2.*i+(1.1 if i > 2 else 0.)
        bil(b.child(x,5.7+.1*i,jord(x,5.7+.1*i)+.03,rng.choice((3.,183.))),1.15,lak)
    c = Frame('Cykler')
    for x,d,a in ((-9.,6.9,4.),(-2.,7.3,184.),(2.,7.1,4.)):
        cyklist(c.child(x,d,jord(x,d)+.03,a),rng,.5)
    folk('Folk • Bagtorv',[(rng.uniform(-13.,3.),rng.uniform(6.2,8.),rng.choice((1,2,2,3))) for _ in range(14)],rng,.5)


# --- The tram street ---------------------------------------------------------------------------------------

def tog(points, s, rng, m=1.72, side=1):
    """A light-rail train of five modules that follows the track. s is its middle."""
    line, f = curve(points,.25), Frame('Letbanen')
    w, k = .8, 1.22                         # width, and one metre of the heights below
    for i in range(5):
        p = line[int((s+(i-2)*m)/.25)]
        x, d = beside(p,.62*side)
        g = f.child(x,d,jord(x,d)+.05,degrees(p[2]))
        a = m*.5-.02
        def kasse(u, z, l, b, h, mat):
            g.box(u,0.,z*k,l,b,h*k,mat)
        kasse(0.,.18,2*a,w,.22,'Tog rød')
        kasse(0.,.36,2*a,w,.14,'Tog hvid')
        kasse(0.,.6,2*a-.02,w-.012,.34,'Togrude')
        kasse(0.,.83,2*a,w,.12,'Tog hvid')
        kasse(0.,.92,m*.7,w*.6,.08,'Zink')
        for u in (-.44,-.02,.4):
            kasse(u*m,.6,.06,w+.006,.36,'Tog hvid')
        if i < 4:
            g.box(m*.5,0.,.48*k,.07,w*.86,.74*k,'Sort')
        for e in (-1,1):
            if i == 2+2*e:
                n, b, c = e*a, w*.5, w*.42
                g.shape([(n,-b,.07),(n,b,.07),(n+e*.38,c,.1),(n+e*.38,-c,.1),(n,-b,.89*k),(n,b,.89*k),(n+e*.12,c,.87*k),(n+e*.12,-c,.87*k),(n+e*.42,c,.42*k),(n+e*.42,-c,.42*k)],
                        [q[::e] for q in ((0,3,9,7,4),(1,5,6,8,2),(4,7,6,5))],'Tog hvid')
                g.shape([(n+e*.42,c,.42*k),(n+e*.42,-c,.42*k),(n+e*.12,-c,.87*k),(n+e*.12,c,.87*k)],[(1,0,3,2)[::e]],'Togrude')
                g.shape([(n+e*.38,c,.1),(n+e*.38,-c,.1),(n+e*.42,-c,.42*k),(n+e*.42,c,.42*k)],[(1,0,3,2)[::e]],'Tog rød')
                for u in (-.25,.25):
                    g.box(n+e*.43,u,.32*k,.03,.1,.06,'Hvidt lys' if e*side < 0 else 'Rødt lys')
    p = line[int(s/.25)]
    x, d = beside(p,.62*side)
    g = f.child(x,d,jord(x,d)+.05,degrees(p[2]))
    g.line([(-.16,0.,1.17),(.2,0.,1.36),(-.04,0.,1.56)],.014,'Jern',4)
    g.box(-.04,0.,1.57,.04,.6,.025,'Jern')


def nyt_hus(f, w, l, n, rng, mur, h=.6, tagform='flad'):
    """New town houses in brick on the former main road: tall windows, French balconies, a set-back top."""
    top = n*h
    f.box(0.,0.,(top-.6)*.5,w,l,top+.6,mur)
    if tagform == 'flad':
        f.box(0.,0.,top+.02,w-.14,l-.14,.06,'Tagpap')
        for s in (-1,1):
            f.box(s*(w*.5-.04),0.,top+.076,.08,l,.15,mur)
            f.box(0.,s*(l*.5-.04),top+.076,w-.16,.08,.15,mur)
        f.box(.1*w,.1*l,top+.24,.5*w,.46*l,.42,'Zink')
        f.box(.1*w,.1*l,top+.47,.54*w,.5*l,.05,'Tagpap')
        for i in range(3):                  # planters on the roof terrace
            f.child(-.3*w,(-.28+.26*i)*l,top+.05).box(0.,0.,.07,.34,.2,.14,'Lærk')
            busk(f.child(-.3*w,(-.28+.26*i)*l,top+.12),.13,rng,rng.choice((None,0,2,3)))
    else:
        tag(f,w,l,top,.38*l,tagform,mur=mur,brædt=mur,ud=.05,vs=.02)
        for s in (-1,1):
            for i in range(3):              # roof windows
                u, q = (i-1)*w*.28, .42
                y, z = s*l*.5*(1.-q), top+.38*l*q
                a, b = .13, .16
                f.face([(u+i_*a,y-s*j*b*.8,z+j*b*.76*.8+.03) for i_,j in ((-1,-1),(1,-1),(1,1),(-1,1))][::1 if s < 0 else -1],rude(rng))
    for turn,m,t in ((0.,l,w),(180.,l,w),(90.,w,l),(-90.,w,l)):
        e, k = f.child(0.,0.,0.,turn).child(0.,-m*.5), max(2,round((t-.1)/.62))
        for j in range(n):
            for i in range(k):
                x, z = ((i+.5)/k-.5)*(t-.12), (j+.5)*h
                if j == 0 and turn == 0.:
                    panel(e,x,-.012,z-.02,t/k-.12,.44,rude(rng,True))
                    continue
                panel(e,x,-.012,z,.3,.42,'Hvid' if mur in ('Tegl mørk','Tegl rød') else 'Sort')
                panel(e,x,-.02,z,.25,.37,rude(rng))
                panel(e,x,-.027,z,.016,.37,'Hvid' if mur in ('Tegl mørk','Tegl rød') else 'Sort')
                if turn in (0.,180.) and (i+j)%2:
                    e.box(x,-.09,z-.22,.44,.16,.03,'Zink')
                    e.box(x,-.165,z-.11,.44,.014,.2,'Jern')
        for i in range(1,n):
            panel(e,0.,-.008,i*h,t,.04,'Sandsten' if mur != 'Tegl lys' else 'Tegl grå')


def thriges_gade(rng):
    """Thomas B. Thriges Gade, once a main road: rails, cycle tracks, trees and new brick houses."""
    line = curve(letbanen,.6)
    baand(Frame('Service lane'),line,-2.3,2.3,.045,'Fliser')
    baand(Frame('Road bed'),line,-1.12,1.12,.057,'Torv')
    for s in (-1,1):
        baand(Frame('Towpath'),line,*sorted((s*1.24,s*1.66)),.06,'Asfalt')
        for o in (-.17,.17):
            baand(Frame('Skinner'),line,s*.62+o-.022,s*.62+o+.022,.068,'Skinne')
    reserver(letbanen,4.8)
    fine = curve(letbanen,.25)
    def ved(d):
        return min(range(len(fine)),key=lambda i: abs(fine[i][1]-d))*.25
    for d,side in ((15.6,-1),(-12.,1),(-41.,-1)):
        tog(letbanen,ved(d),rng,side=side)
    f = Frame('Letbanen • Master')
    for d in range(-44,50,8):
        p = fine[int(ved(d)/.25)]
        x, y = beside(p,1.18)
        g = f.child(x,y,jord(x,y),degrees(p[2]))
        g.tube((0.,0.,0.),(0.,0.,1.9),.03,'Jern',.022,n=6)
        g.tube((0.,0.,1.8),(0.,2.2,1.82),.014,'Jern',n=4)
        if d < 24:
            g.light('Lygte',(0.,.5,1.7),9.,.2,'ffd09a')
            g.lump(0.,.5,1.76,.1,.06,.04,'Lanterne',n=6,bands=2)
    for s in (-1,1):
        f.line([(*beside(p,.62*s),jord(p[0],p[1])+1.66) for p in fine[::12]],.008,'Jern',3)
    t = Frame('Thriges Gade • Træer')
    for i,p in enumerate(fine[::17]):
        for s in (-1,1):
            x, d = beside(p,s*(2.02+.1*(i%2)))
            if d < 42. and abs(d+16.8) > 2.2 and not (1. < d < 27.):
                træ(t.child(x,d,jord(x,d)),'Lind',rng.uniform(1.35,1.75),.5,rng,6,'Crown clusters • Thriges Gade')
    h = Frame('Letbanen • Stop')                # the stop by the museum
    for s in (-1,1):
        p = fine[int(ved(-6.5+s*3.)/.25)]
        x, d = beside(p,1.42*s)
        g = h.child(x,d,.05,degrees(p[2])+(0. if s < 0 else 180.))
        g.box(0.,0.,.05,4.2,.56,.1,'Granit')
        for u in (-1.1,1.1):
            g.box(u,.14,.86,1.3,.44,.05,'Tog hvid')
            g.box(u,.33,.48,1.24,.02,.72,'Bilrude')
            for v in (-.58,.58):
                g.tube((u+v,.3,.1),(u+v,.3,.84),.02,'Jern',n=4)
            g.box(u,.22,.24,.8,.12,.03,'Lærk')
        for _ in range(7):
            person(g.child(rng.uniform(-1.9,1.9),rng.uniform(-.18,.12),.1,rng.uniform(0.,360.)),rng,.5)
        g.tube((1.95,0.,.1),(1.95,0.,1.1),.02,'Jern',n=4)
        g.box(1.95,0.,1.02,.05,.3,.3,'Marineblå')
    c = Frame('Cykler')
    for d,s in ((-30.,1),(-22.,1),(-21.,1),(-14.,-1),(-9.,-1),(-2.,1),(2.6,1),(6.,-1),(7.2,-1),(11.,1),(-36.,-1),(-27.,-1)):
        p = fine[int(ved(d)/.25)]
        x, y = beside(p,1.45*s)
        cyklist(c.child(x,y,jord(x,y)+.07,degrees(p[2])+(180. if s < 0 else 0.)),rng,.5)
    folk('Folk • Thriges Gade',[(*beside(rng.choice(fine[60:-60]),rng.choice((-1,1))*rng.uniform(1.75,2.25)),rng.choice((1,1,2,2,3))) for _ in range(34)],rng,.5)
    k = Frame('Thriges Gade • Huse')
    farver = ['Tegl gul','Tegl mørk','Tegl lys','Tegl rød','Tegl grå','Kalk hvid']
    for række_,(afstand,fra,til) in enumerate(((2.55,-40.,11.5),(8.6,-26.,3.),(14.6,-20.,3.))):
        s, i = ved(fra), 2*række_
        while s < ved(til):
            w = rng.uniform(2.8,4.4)
            p = fine[int((s+w*.5)/.25)]
            x, d = beside(p,afstand+1.45)
            a = degrees(p[2])+180.
            if plots.fits(x,d,w-.2,2.7,radians(a)):
                plots.reserve(x,d,w,2.9,radians(a),fixed=True)
                nyt_hus(k.child(x,d,jord(x,d),a),w-.03,2.9,rng.choice((3,3,4,4) if d < 3. else (3,3)),rng,farver[i%6],tagform=rng.choice(('flad','flad','Zink','Tag brun')))
            s, i = s+w+(.9 if i%3 == 2 else 0.), i+1


def liv(rng):
    """People, bicycles, lanterns and parked cars."""
    b, holdt = Frame('Biler'), []
    for vej,s,side,lak in ((vest,9.,1,'Lyseblå'),(vest,20.,1,'Hvid'),(vest,31.,-1,'Rød'),(oest,12.,1,'Zink'),(oest,27.,-1,'Marineblå'),(oest,35.,-1,'Gul'),(nedergade,12.,1,'Hvid'),(hans_jensen,11.,1,'Rød')):
        p = curve(vej,.5)[int(s/.5)]
        x, d = beside(p,.36*side)
        bil(b.child(x,d,.035,degrees(p[2])),1.22,lak)
        holdt.append((x,d))
    def fri(x, d):
        return all(hypot(x-u,d-v) > 1.05 for u,v in holdt)
    f, z = Frame('Lygter'), .03
    for vej,takt,s0,watt in ((ramsherred,5.1,3.,13.),(hans_jensen,5.6,4.,11.),(vest,6.8,5.,13.),(oest,6.8,4.,13.),(bangs_boder,5.,6.,9.),(nedergade,7.,5.,9.)):
        for i,p in enumerate(curve(vej,takt)[1:-1]):
            x, d = beside(p,.86*(1 if i%2 else -1))
            lygte(f.child(x,d,jord(x,d)+z,degrees(p[2])+(90. if i%2 else -90.)),1.12,watt,ind=.22)
    gæster = []
    for vej,n in ((ramsherred,26),(hans_jensen,18),(vest,13),(oest,14),(bangs_boder,12),(nedergade,10)):
        line = curve(vej,.4)
        for _ in range(n):
            x, d = beside(rng.choice(line),rng.uniform(-.55,.55))
            if fri(x,d):
                gæster.append((x,d,rng.choice((1,1,2,2,3))))
    folk('Folk • Stræder',gæster,rng,.5)
    folk('Folk • Have',[(2.5,-13.2,2),(3.6,-11.2,2),(5.6,-10.8,1),(8.,-10.2,2),(1.2,-9.4,2),(-.4,-7.7,1),(8.9,-7.6,2),(9.5,-3.4,1),(4.4,-13.2,2),(-2.,-9.6,1),(5.1,-12.3,1),(9.9,-12.6,1)],rng,.46)
    g = Frame('Folk • Rundvisning')             # a guide in a top hat with his group in front of the corner house
    for i in range(9):
        a = radians(200.+20.*i)
        person(g.child(-4.3+.85*cos(a),-14.55+.5*sin(a),.07,rng.uniform(0.,360.)),rng,.48)
    digter = g.child(-4.5,-14.5,.07,30.)
    person(digter,Random(4),.6,'Sort')
    digter.tube((0.,0.,.18),(0.,0.,.42),.085,'Sort',.065,n=7)
    digter.tube((0.,0.,.58),(0.,0.,.6),.075,'Sort',n=8)
    digter.tube((0.,0.,.6),(0.,0.,.74),.047,'Sort',.052,n=8)
    c = Frame('Cykler')
    for vej,n in ((ramsherred,9),(hans_jensen,8),(vest,5),(oest,6),(bangs_boder,3)):
        line = curve(vej,.5)
        for _ in range(n):
            p, s = rng.choice(line[4:-4]), rng.choice((-1,1))
            x, d = beside(p,.76*s)
            cykel(c.child(x,d,.045,degrees(p[2])+rng.choice((0.,180.))+rng.uniform(-6.,6.)),rng.choice((.44,.48)))
    for vej,n in ((ramsherred,3),(hans_jensen,3),(bangs_boder,1),(vest,2),(oest,2)):
        line = curve(vej,.5)
        for _ in range(n):
            p, s = rng.choice(line[8:-8]), rng.choice((-1,1))
            x, d = beside(p,.3*s)
            if fri(x,d):
                cyklist(c.child(x,d,.03,degrees(p[2])+(180. if s < 0 else 0.)),rng,.5)


# --- Landmarks of the town ----------------------------------------------------------------------------------

def spir(f, z, r, h, mat, n=8):
    drej(f,[(z,r*1.12),(z+.05*h,r*.96),(z+.97*h,.035)],mat,n)
    f.tube((0.,0.,z+.95*h),(0.,0.,z+1.07*h),.018,'Guld',n=4)
    f.lump(0.,0.,z+1.0*h,.05,.05,.05,'Guld',n=6)


def tårn(f, w, h, mur, bånd, etager=3, spids=True):
    f.box(0.,0.,h*.5-.4,w,w,h+.8,mur)
    for j in range(1,etager+1):
        f.box(0.,0.,h*j/etager,w+.1,w+.1,.07,bånd)
    for a in range(4):
        e = f.child(0.,0.,0.,90.*a).child(0.,-w*.5)
        for x in (-.22,.22):
            bue(e,x*w,h*(1.-.86/etager),.24*w,h*.66/etager,-.012,'Sort',spids)
        for j in range(etager-1):
            bue(e,0.,h*(j+.3)/etager,.18*w,h*.5/etager,-.012,'Sort',spids)


def domkirke(x, d):
    """St Knud's from the north: choir on the left, the white west tower on the right."""
    f = Frame('Sankt Knuds Kirke',x,d,jord(x,d))
    mur, hvid, l = 'Tegl lys', 'Kalk hvid', 5.8
    f.box(0.,0.,1.25,l,1.5,3.3,mur)
    tag(f,l,1.5,2.9,.85,'Kirketag',mur=mur,brædt=mur,valm=(1.,0.))
    f.box(.1,0.,.3,l-.4,3.1,2.,mur)
    for s in (-1,1):
        f.face([(-l*.5+.3,s*1.62,1.28),(l*.5-.1,s*1.62,1.28),(l*.5-.1,s*.74,2.),(-l*.5+.3,s*.74,2.)][::1 if s < 0 else -1],'Kirketag')
    for i in range(7):
        u = ((i+.5)/7-.5)*(l-.4)
        bue(f.child(u,-1.55),0.,.2,.34,.94,-.012,'Kirkerude',True)
        bue(f.child(u,-.75),0.,2.1,.26,.62,-.012,'Kirkerude',True)
        f.box(u+.39,-1.64,.55,.13,.2,1.2,mur)
        f.box(u+.39,-.8,2.2,.1,.12,1.3,mur)
    t = f.child(l*.5+.72,0.)
    tårn(t,1.5,4.1,hvid,'Hvid',3)
    for a in range(4):                      # small gables at the foot of the spire
        skive(t.child(0.,0.,0.,90.*a),[(-.6,4.1),(.6,4.1),(0.,4.8)],-.62,hvid)
    spir(t,4.14,.92,2.7,'Kobber')
    for u in (-2.,1.):
        f.light('Lygte',(u,-3.2,.5),16.,.5,'ffcf96',(u,-1.,1.8))
    f.light('Lygte',(l*.5+.7,-2.6,.6),20.,.5,'fff0d8',(l*.5+.7,-.6,2.8))


def rådhus(x, d, turn=0.):
    """The town hall in red brick with bands of sandstone, its stepped gables towards Flakhaven."""
    f = Frame('Rådhuset',x,d,jord(x,d),turn)
    w, l, h = 5.8, 2.4, 2.3
    f.box(0.,0.,h*.5-.4,w,l,h+.8,'Rådhustegl')
    tag(f,w,l,h,.95,'Skifer',mur='Rådhustegl',brædt='Sandsten',valm=(1.,1.))
    for z in (.78,1.52,h-.04):
        f.box(0.,0.,z,w+.06,l+.06,.07,'Sandsten')
    n = 11
    for i in range(n):
        u = ((i+.5)/n-.5)*(w-.2)
        e = f.child(u,-l*.5)
        for z,q in ((.2,.46),(.92,.48),(1.64,.48)):
            bue(e,0.,z,.31,q,-.012,'Sandsten')
            bue(e,0.,z+.02,.22,q-.07,-.02,'Vindue 3' if z < 1. else 'Vindue 2')
    for u,b,q in ((0.,1.9,1.35),(-2.45,.86,.8),(2.45,.86,.8)):
        g = f.child(u,-l*.5-.06)
        g.box(0.,.3,h*.5-.4,b,.7,h+.8,'Rådhustegl')
        trin = 5
        for i in range(trin):
            v = b*(1.-i/trin)
            g.box(0.,.08,h+q*(i+.5)/trin,v,.22,q/trin+.02,'Rådhustegl')
            g.box(0.,.08,h+q*(i+1)/trin+.02,v+.04,.27,.045,'Sandsten')
        for z,o in ((.2,.5),(.92,.5),(1.64,.54)):
            for s in ((-.56,0.,.56) if b > 1. else (0.,)):
                bue(g,s,z,.36,o,-.062,'Sandsten')
                bue(g,s,z+.02,.26,o-.07,-.07,'Vindue 3')
        for z in (.78,1.52,h-.04):
            g.box(0.,-.055,z,b+.03,.04,.07,'Sandsten')
        runde(g,0.,-.045,h+.42*q,.2 if b > 1. else .1,'Hvid')
    drej(f,[(h+.8,.26),(h+1.5,.26)],'Rådhustegl',8)
    spir(f,h+1.5,.3,1.,'Kobber')
    for u in (-1.7,1.7):
        f.light('Lygte',(u,-3.4,.5),16.,.5,'ffc88a',(u,-1.,1.6))


def albani_kirke(x, d, turn=0.):
    """St Alban's, neo-Gothic brick with a slim copper spire."""
    f = Frame('Sankt Albani',x,d,jord(x,d),turn)
    mur = 'Rådhustegl'
    f.box(-2.2,.1,.6,3.6,1.7,2.4,mur)
    tag(f.child(-2.2,.1),3.6,1.7,1.8,1.15,'Skifer',mur=mur,brædt=mur,valm=(1.,0.))
    for i in range(5):
        u = -3.7+.72*i
        bue(f.child(u,-.75),0.,.4,.3,1.05,-.012,'Kirkerude',True)
        f.box(u+.36,-.82,.55,.12,.2,1.5,mur)
    tårn(f,1.2,3.7,mur,'Sandsten',3)
    for i in range(4):
        e = f.child(0.,0.,0.,90.*i)
        skive(e,[(-.6,3.7),(.6,3.7),(0.,4.55)],-.56,mur)
        g = e.child(.56,-.56)
        drej(g,[(3.5,.11),(4.2,.11),(4.75,.01)],'Kobber',4)
    spir(f,3.8,.66,3.5,'Kobber')
    f.light('Lygte',(.8,-2.3,1.1),11.,.5,'ffe6c8',(0.,-.5,3.))
    f.light('Lygte',(2.,-1.7,1.8),18.,.5,'ffe6c8',(0.,0.,5.4))


# --- The river -----------------------------------------------------------------------------------------------

aa = [(46.,82.),(32.,80.5),(20.,77.5),(11.,74.6),(3.,73.2),(-4.,73.8),(-12.,74.6),(-21.,72.5),(-33.,69.5),(-46.,67.5)]
aa_bred = [(-46.,7.),(-33.,7.5),(-21.,9.),(-12.,12.),(-4.,14.),(3.,12.),(11.,9.),(20.,7.5),(46.,6.5)]


def jolle(f, l, skrog, rng, årer=True):
    """A slim rowing boat with its crew."""
    rows = [(u*l,sqrt(max(0.,1.-(2.*abs(u))**2.4))*.145*l) for u in (-.5,-.4,-.2,.05,.28,.42,.5)]
    pts = [(x,s*b*k,(z+.02*(2.*abs(x)/l)**2*(z > 0.))*l) for x,b in rows for s,k,z in ((-1,1.,.085),(-1,.7,-.03),(1,.7,-.03),(1,1.,.085))]
    faces = [q for i in range(len(rows)-1) for q in ((4*i,4*i+1,4*i+5,4*i+4),(4*i+2,4*i+3,4*i+7,4*i+6))]
    f.shape(pts,faces+[q[::-1] for q in faces],skrog)
    f.shape(pts,[(4*i+1,4*i+2,4*i+6,4*i+5) for i in range(len(rows)-1)],'Lærk')
    for s in (0,3):                         # the rail
        f.line([pts[4*i+s] for i in range(len(rows))],.011*l,'Hvid',4)
    for u in (-.2,.14):
        f.box(u*l,0.,.055*l,.07*l,.25*l,.014*l,'Lærk lys')
        if not årer:
            continue
        f.tube((u*l,0.,.055*l),((u+.02)*l,0.,.185*l),.042*l,rng.choice(('Rød','Hvid','Blå','Gul','Rosa','Grøn')),.046*l,n=6)
        f.lump((u+.02)*l,0.,.225*l,.028*l,.028*l,.034*l,'Hud',n=6,bands=2)
        f.lump((u+.02)*l,.004*l,.245*l,.031*l,.031*l,.025*l,rng.choice(('Hår','Hår lyst','Tømmer brun')),n=6,bands=2)
    for s in (-1,1) if årer else ():
        f.tube((-.12*l,s*.05*l,.14*l),(.0*l,s*.45*l,.0),.009*l,'Lærk lys',n=4)
        f.box(.02*l,s*.5*l,-.004*l,.035*l,.12*l,.01*l,'Hvid')


def aafart(f, l):
    """One of the white river boats that run from Munke Mose."""
    pts = [(u*l,s*b*l,z*l) for u,b in ((-.5,.09),(-.44,.12),(.3,.12),(.5,.02)) for s,z in ((-1,.075),(-1,-.03),(1,-.03),(1,.075))]
    f.shape(pts,[q for i in range(3) for q in ((4*i,4*i+1,4*i+5,4*i+4),(4*i+2,4*i+3,4*i+7,4*i+6),(4*i+3,4*i,4*i+4,4*i+7))]+[(3,2,1,0)],'Grøn')
    f.box(-.08*l,0.,.13*l,.62*l,.2*l,.1*l,'Bilrude')
    for i in range(7):
        f.box((-.39+.103*i)*l,0.,.13*l,.012*l,.206*l,.1*l,'Hvid')
    f.box(-.08*l,0.,.19*l,.7*l,.25*l,.02*l,'Hvid')
    f.box(-.08*l,0.,.085*l,.64*l,.215*l,.03*l,'Hvid')


def å(rng):
    """Odense Å between its meadows, with willows, rowing boats and a river boat."""
    line = curve(aa,.7)
    def halv(x):
        return .5*across(aa_bred,x)
    def flade(i, j):
        p = line[i]
        x, d = beside(p,(j/16.-.5)*2.*(halv(p[0])+.4))
        return xyz(x,d,jord(x,d)-.02+.012*sin(1.7*x+2.9*d)+.007*sin(3.1*x-4.3*d))
    grid_mesh('Odense Å',len(line)-1,16,lambda i,j: flade(len(line)-1-i,j),'Fjord')
    def mark(i, j):
        x, d = -46.+92.*i/110., eng0-1.+(eng1+1.-eng0)*j/48.
        nær = min(hypot(x-p[0],d-p[1])-halv(p[0]) for p in line)
        return xyz(x,d,jord(x,d)+.06-.5*(1.-max(0.,min(1.,(nær+.5)/.8))))
    grid_mesh('Continuous park',110,48,mark,'Eng')
    sti = Frame('Gravel')
    for s,o in ((1,1.9),(-1,2.)):
        pts = [beside(p,s*(halv(p[0])+o)) for p in curve(aa,4.)]
        baand(sti,curve(pts,.8),-.32,.32,.08,'Grus')
    t = Frame('Munke Mose • Træer')
    for i,p in enumerate(curve(aa,1.)):
        if abs(p[0]) > 36.:
            continue
        for s in (-1,1):                    # s = 1 is the far bank, the line runs from right to left
            midt = -9.5 < p[0] < 3.5
            if i%(6 if s > 0 else 7) == (1 if s > 0 else 3) and not (s < 0 and midt) and rng.random() < .85:
                x, d = beside(p,s*(halv(p[0])+rng.uniform(.35,.8)))
                pil(t.child(x,d,jord(x,d)+.05),rng.uniform(1.55,2.05),rng)
    for i in range(15):                     # clumps of low trees along the far edge of the park
        x0, d0 = -35.+5.*i+rng.uniform(-1.6,1.6), rng.uniform(83.,eng1-1.)
        if -9.5 < x0 < 1.5:                 # an open view of the manor
            continue
        for _ in range(rng.choice((2,3,4))):
            x, d, h = x0+rng.gauss(0.,.9), d0+rng.uniform(-.8,.8), rng.uniform(.75,1.15)
            træ(t.child(x,d,jord(x,d)+.04),rng.choice(('Lind','Lind','Æble','Birk')),h,.56*h,rng,4,'Crown clusters • Munke Mose')
    b = Frame('Både')
    for x0,o,a,farve,l in ((-7.3,.34,14.,'Rød',2.),(-6.1,-.4,190.,'Hvid',2.),(-.5,.4,-12.,'Blå',2.),(-1.2,-.36,24.,'Rød',2.),(6.4,.1,172.,'Hvid',2.),(-10.6,-.3,20.,'Grøn',1.9),(13.,.1,10.,'Rød',1.9),(-17.,.2,190.,'Hvid',1.9),(20.,-.2,-8.,'Blå',1.9)):
        p = min(line,key=lambda p: abs(p[0]-x0))
        x, d = beside(p,o*2.*halv(p[0]))
        jolle(b.child(x,d,jord(x,d)+.04,degrees(p[2])+a),l,farve,rng)
    p = min(line,key=lambda p: abs(p[0]+3.6))
    aafart(b.child(p[0],p[1],jord(p[0],p[1])+.04,degrees(p[2])+186.),3.9)
    j = Frame('Munke Mose • Bro')               # the jetty with moored boats
    for x0 in (-8.8,):
        p = min(line,key=lambda p: abs(p[0]-x0))
        x, d = beside(p,-halv(p[0]))
        g = j.child(x,d,jord(x,d),degrees(p[2])+90.)
        g.box(0.,0.,.14,2.6,.5,.06,'Lærk')
        for i in range(3):
            jolle(b.child(*world(g,-.5+.75*i,.75),jord(x,d)+.04,degrees(p[2])+92.),1.5,('Hvid','Rød','Hvid')[i],rng,False)
    folk('Folk • Munke Mose',[(*beside(p,rng.choice((-1,1))*(halv(p[0])+rng.uniform(1.4,2.6))),rng.choice((1,2,2,3))) for p in curve(aa,2.6) if abs(p[0]) < 32.],rng,.62)


# --- Funen --------------------------------------------------------------------------------------------------------

def længe(f, w, l, h, rise, mur, tag_, tømmer=None, valm=.3):
    """A long low farm wing with a half-hipped roof, its front towards the viewer."""
    a, b, o = w*.5, l*.5, .12*l
    f.box(0.,0.,h*.5-.3*h,w,l,1.6*h,mur)
    e, r, q = h-.02*rise, h+rise, a-valm*b
    f.shape([(-a-o,-b-o,e),(a+o,-b-o,e),(a+o,b+o,e),(-a-o,b+o,e),(-q,0.,r),(q,0.,r)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],tag_)
    if tømmer:
        n = max(3,round(w/(.9*h)))
        for i in range(n+1):
            panel(f,(i/n-.5)*(w-.06*h),-b-.03,.5*h,.09*h,h,tømmer)
        panel(f,0.,-b-.035,.52*h,w,.08*h,tømmer)
    for i in range(max(2,round(w/(1.7*h)))):
        n = max(2,round(w/(1.7*h)))
        panel(f,((i+.5)/n-.5)*w*.9,-b-.045,.6*h,.3*h,.36*h,'Fjernlys %d'%(i%3))


def bakker(rng):
    """Rolling Funen: fields between hedges in three swells, with thatched farms, mills, white churches and a manor in its moat."""
    toner = ('d8bf72','b9b45e','8fa653','c9b066','a3b45f','7c9a50','dccb8c','97a85a')
    def stof(tone, h_):
        return bd._matter(tone,h_,.08,shade=.84,grain=1.4).name
    planer = []
    for k,(d,foot,h_,profil,seed) in enumerate((
            (150.,.4005,.5,[(-31,.8),(-22,1.1),(-14,.9),(-7,1.36),(-1,1.62),(4,1.3),(8,.8),(14,.5),(22,.44),(31,.5)],3),
            (134.,.4085,.33,[(-31,.8),(-20,.5),(-12,.95),(-5,1.),(1,.6),(7,.72),(12,.86),(18,.46),(24,.56),(31,.72)],8),
            (120.,.4163,.17,[(-31,.5),(-22,.74),(-15,.5),(-9,.44),(-4,.74),(0,.64),(5,.38),(11,.46),(18,.68),(25,.48),(31,.6)],14))):
        farver, hegn_ = [stof(t,h_) for t in toner], bd._matter('4d6a42',h_,.08,shade=.6,grain=3.).name
        f, draw, scale = Frame('Valley • Fyn %d'%k), Random(seed), lens.scale(d)
        def punkt(u, t, d=d, foot=foot, profil=profil, k=k):
            kam = across(profil,u)+.05*sin(1.3*u+k)+.03*sin(2.9*u+2*k)
            z, y = foot-kam*t/lens.rise+(1.-t)*.006, d-8.*(1.-t)
            x, w = lens.at(u,z,y)
            return x, y, w
        cols, u = [], -31.
        while u < 31.:
            cols.append(u)
            u += draw.uniform(1.1,2.6)
        cols.append(31.)
        for a,b in zip(cols,cols[1:]):
            cuts = sorted([0.,1.]+[draw.uniform(.2,.8) for _ in range(draw.choice((1,1,2)))])
            for lo,hi in zip(cuts,cuts[1:]):
                tone, n = draw.choice(farver), 5
                for i in range(n):
                    p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n
                    f.face([punkt(p,lo),punkt(q,lo),punkt(q,hi),punkt(p,hi)],tone)
                for i in range(9):
                    x, y, z = punkt(a+(b-a)*(i+.5)/9,hi)
                    r = draw.uniform(.04,.11)/scale
                    f.lump(x,y-.05,z+.35*r,1.7*r,r,.9*r,hegn_,draw,n=5,bands=2)
            for i in range(5):
                x, y, z = punkt(a,(i+.5)/5)
                r = draw.uniform(.04,.08)/scale
                f.lump(x,y-.05,z+.35*r,r,r,.9*r,hegn_,draw,n=5,bands=2)
        for _ in range(9):                  # small woods
            u, t = draw.uniform(-30.,30.), draw.uniform(.55,1.)
            for i in range(7):
                x, y, z = punkt(u+draw.gauss(0.,.34),min(1.,t+draw.uniform(-.12,.12)))
                r = draw.uniform(.1,.17)/scale
                f.lump(x,y-.05,z+.4*r,r,r,r,hegn_,draw,n=6,bands=3)
        for i in range(24):                 # the foot, carried on behind what stands in front
            u, v = -31.+62.*i/24, -31.+62.*(i+1)/24
            f.face([(x,d-8.,z) for x,z in (lens.at(a,b,d-8.) for a,b in ((u,foot+.08),(v,foot+.08),(v,foot+.006),(u,foot+.006)))],farver[2])
        planer.append((punkt,h_))
    def sted(k, u, t, turn=0., navn='Valley • Fyns gårde'):
        x, y, z = planer[k][0](u,t)
        return Frame(navn,x,y-.4,z-.05,turn), 1./lens.scale(y), planer[k][1]
    for k,u,t,h in ((1,-4.9,1.,1.5),(1,11.8,1.,1.35),(2,-19.,1.,1.5),(2,19.6,1.,1.4),(0,-13.6,1.,.8)):
        x, y, z = planer[k][0](u,t)
        bd.put(bd.windmill(h/lens.scale(y)),'Mølle %d'%round(u),x,y-.4,z-.1,rng.uniform(-.5,.5),haze=planer[k][1]*.75,paint=True)
    for k,u,t in ((2,-5.7,.6),(2,8.6,.75),(1,1.9,.8),(2,-15.6,.6),(2,15.4,.62),(1,-12.6,.75),(1,21.4,.75),(2,-24.6,.6),(2,25.4,.6),(0,3.2,.8),(1,-22.,.7)):
        f, m, h_ = sted(k,u,t,rng.uniform(-14.,14.))
        h_ *= .8
        mur, tømmer = stof(rng.choice(('f6eedb','f6eedb','e8bf62','e3a08a')),h_), stof('3a3430',h_)
        strå = stof(rng.choice(('a48c66','96805e','b39a70')),h_)
        længe(f.child(0.,.5*m),1.45*m,.36*m,.17*m,.27*m,mur,strå,tømmer)
        for s in (-1,1):
            længe(f.child(.6*s*m,0.,0.,90.*s),.8*m,.33*m,.16*m,.25*m,mur,strå,tømmer)
        længe(f.child(0.,-.5*m),1.45*m,.36*m,.17*m,.27*m,mur,strå,tømmer)
        for i in range(6):
            a = rng.uniform(0.,2*pi)
            f.lump(1.05*m*cos(a),.7*m*sin(a),.14*m,.15*m,.15*m,.19*m,bd._matter('4f6d42',h_,.08,shade=.6,grain=3.).name,rng,n=6,bands=3)
    for k,u,t in ((1,7.4,.96),(0,-8.8,.94),(1,-17.4,.95),(1,24.,.95),(0,15.4,.95)):      # white village churches with stepped gables
        f, m, h_ = sted(k,u,t)
        h_ *= .8
        hvid, rød = stof('f7f2e6',h_), stof('b65a42',h_)
        længe(f,.7*m,.26*m,.26*m,.2*m,hvid,rød,valm=0.)
        f.box(.46*m,0.,.3*m,.24*m,.26*m,.66*m,hvid)
        for i in range(3):
            f.box(.46*m,0.,(.655+.05*i)*m,(.24-.075*i)*m,.26*m,.05*m,hvid)
    f, m, h_ = sted(2,-2.6,.6,navn='Valley • Herregården')      # the manor in its lake
    h_ *= .7
    sø = [planer[2][0](-2.6+2.1*cos(2*pi*i/26),.4+.3*sin(2*pi*i/26)) for i in range(26)]
    Frame('Valley • Herregården').face([(x,y-.25,z+.02) for x,y,z in sø],stof('86b3c8',h_))
    tegl, tag_ = stof('b4543f',h_), stof('8e4636',h_)
    for d in (.2,0.):                       # two long houses side by side
        g = f.child(0.,d*m)
        g.box(0.,0.,.16*m,1.5*m,.34*m,.76*m,tegl)
        g.shape([(-.77*m,-.19*m,.53*m),(.77*m,-.19*m,.53*m),(.77*m,.19*m,.53*m),(-.77*m,.19*m,.53*m),(-.77*m,0.,.86*m),(.77*m,0.,.86*m)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],tag_)
    for s in (-1,1):
        drej(f,[(-.1*m,.15*m),(.7*m,.15*m)],tegl,10,x=.8*s*m,d=-.12*m)
        drej(f,[(.7*m,.18*m),(1.16*m,.01*m)],tag_,10,x=.8*s*m,d=-.12*m)
        for i in range(3):
            for z in (.17,.4):
                panel(f,s*(.24+.15*i)*m,-.18*m,z*m,.065*m,.11*m,'Fjernlys %d'%((i+round(z*10))%3))
        for z in (.25,.5):
            panel(f,.8*s*m,-.275*m,z*m,.05*m,.09*m,'Fjernlys 1')
    f.box(0.,-.24*m,.36*m,.2*m,.2*m,.86*m,tegl)
    drej(f,[(.79*m,.15*m),(1.2*m,.01*m)],tag_,4,pi/4,d=-.24*m)
    panel(f,0.,-.35*m,.12*m,.08*m,.18*m,'Sort')
    f = Frame('Valley • Lillebælt')            # a pale strip of the Little Belt, with Jutland beyond
    n, vand, kyst = 40, stof('9cc0d0',.42), stof('7d9184',.72)
    for i in range(n):
        u, v = 3.+28.*i/n, 3.+28.*(i+1)/n
        f.face([(x,158.,z) for x,z in (lens.at(a,b,158.) for a,b in ((u,.3885),(v,.3885),(v,.3785),(u,.3785)))],vand)
        def højde(u):
            return .3785-(.1+.09*sin(.5*u+1.)+.05*sin(1.3*u))/lens.rise*min(1.,(u-3.)/4.)
        f.face([(x,160.,z) for x,z in (lens.at(a,b,160.) for a,b in ((u,.3795),(v,.3795),(v,højde(v)),(u,højde(u))))],kyst)


# --- The scene ------------------------------------------------------------------------------------------------------

rng = Random(1805)              # the year the writer was born
group('09  •  Grunden')
g = Frame('Bank')
plads(g,[(-44.,-90.),(44.,-90.),(44.,brink),(-44.,brink)],0.,'Græs')
for i in range(20):
    a, b = brink+(eng0-brink)*i/20, brink+(eng0-brink)*(i+1)/20
    g.face([(-50.,a,jord(0,a)-.05),(50.,a,jord(0,a)-.05),(50.,b,jord(0,b)-.05),(-50.,b,jord(0,b)-.05)],'Torv')
group('10  •  Museet')
plots.reserve(4.6,-5.6,15.2,19.4,0.,fixed=True)
plots.reserve(-6.6,-9.6,5.8,9.6,0.,fixed=True)
have(rng)
museum(rng)
hjørnehus(rng)
group('11  •  Kvarteret')
thriges_gade(rng)
for x,d,w,l in ((-6.9,-18.6,5.4,4.6),(1.6,-18.,4.6,3.4)):
    plots.reserve(x,d,w,l,0.,fixed=True)
kvarter(rng)
hjørnehave(rng)
forplads(rng)
baghaver(rng)
gårde(rng)
bagtorv(rng)
liv(rng)
group('12  •  Kirkerne og rådhuset')
rådhus(8.8,41.)
domkirke(2.,56.)
albani_kirke(-8.7,34.)
group('13  •  Odense Å')
å(rng)
group('14  •  Odense')
by = bd.City('Odense',538,near=brink,far=eng0,top=.474,level=-.03,turn=.17,shrink=.66,cell=(8.2,7.),storey=.46,pitch=.36,haze=(.0,.22),start=7.)
by.reserve(8.8,41.,7.,4.6)
by.reserve(8.8,35.6,8.,7.)
by.reserve(2.6,56.,10.4,4.8)
by.reserve(-10.2,34.,6.4,3.8)
by.avenue(letbanen[2:],5.,trees=False,lamps=False)
spor = curve(letbanen,2.)
def bebygget(x, d):
    vej = min(hypot(x-p[0],d-p[1]) for p in spor)
    return vej > 6.6 if d < 20. and x > 0. else vej > 3.
by.fill(lambda x,d: 'old' if x < 14. or d > 30. else 'quarter',walls=('efe0bd','e3b765','b5604a','f2ead9','d9a08a','e9cf94'),roofs=('b0563c','a04c37','bb6446','8d5140','a8523a','6f5a55'),
        where=bebygget,lamps=5,lit=.36,leafy=1.5,trees=('44623f','547347','6b8650','3a5540'),apron=.5,fit=True)
by.stats()
group('15  •  Fyn')
bakker(rng)
finish()

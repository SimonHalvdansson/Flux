"""Stavanger. Valbergtårnet across Vågen, from above the white wooden houses of Gamle Stavanger, looking east (bearing 80 degrees).

North lies to the left. The rows of the old town step down to Strandkaien, the harbour comes in from the left and ends at Torget, below the cathedral.
Bearings from the viewpoint: the petroleum museum 66 degrees, Valbergtårnet 80, Preikestolen 86, the city bridge 99, the cathedral 112, Breiavatnet 132.
The picture squeezes them into its width and keeps their order. The mouth of the harbour, the yard and the islands have moved in from the left.
The cathedral shows its plain west end and its long north side, with the twin towers of the choir at the far, eastern end. It is turned by some
16 degrees so that its length shows. The evening sun lights the left, northern sides, as the rule for this bearing asks.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt, tan
from random import Random

from mathutils import Vector

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 16., 3.1
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
sjø, himmelrand = -.55, .424            # the quays are at zero. The fjord ends in a crisp line this far down the frame
hav = lens.recede(6.,sjø,112.,himmelrand)

# --- Materials -------------------------------------------------------------------------------


def flate(name, lys, mørk, ru=.75, skala=(2.4,2.6,2.9), relieff=.011, metall=0.):
    return surface(name,lys,ru,metall,(mørk,skala,relieff))


def kledning(name, lys, mørk, bord=.094, skygge='a8a49f', styrke=.62):
    """Painted weatherboards. The shadow of each lap follows the height and turns every corner."""
    nt = surface(name,lys,.62,texture=(mørk,(2.4,2.4,.7),.003)).node_tree
    new, link = nt.nodes.new, nt.links.new
    bs = nt.nodes['Principled BSDF']
    split, rows, lap = new('ShaderNodeSeparateXYZ'), new('ShaderNodeMath'), new('ShaderNodeMath')
    link(new('ShaderNodeNewGeometry').outputs['Position'],split.inputs[0])
    rows.operation, lap.operation = 'DIVIDE', 'FRACT'
    rows.inputs[1].default_value = bord
    link(split.outputs['Z'],rows.inputs[0])
    link(rows.outputs[0],lap.inputs[0])
    ramp = new('ShaderNodeValToRGB')
    a, b = ramp.color_ramp.elements
    a.position, b.position = .08, .3
    a.color, b.color = color(skygge), (1.,1.,1.,1.)
    link(lap.outputs[0],ramp.inputs[0])
    mix = new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = styrke
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])


def lys_etter_klokka(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


hvite = ['Hvit 0','Hvit 1','Hvit 2','Hvit 3']
for name,lys,mørk in (('Hvit 0','f8f5ee','ebe7de'),('Hvit 1','f4f0e4','e4dfd0'),('Hvit 2','eeeeea','dcddda'),('Hvit 3','f6eed8','e6dbc0')):
    kledning(name,lys,mørk)
for name,lys,mørk in (('Bord rød','a8402f','87301f'),('Bord oker','d99a45','b97c31'),('Bord gul','edc566','d2a648'),('Bord grønn','7c9a76','617f5d'),
                      ('Bord blå','7fa3b8','62879e'),('Bord grå','b3b4ae','96978f'),('Bord rosa','dc9a90','c17d74'),('Bord turkis','6db3ab','52968f'),
                      ('Bord oransje','dd7b45','bd6130'),('Bord brun','7a5540','5e3f2e')):
    kledning(name,lys,mørk,skygge='7f7a76',styrke=.7)
tegl = ['Tegl 0','Tegl 1','Tegl 2','Tegl 3','Tegl 4']
for name,lys,mørk in (('Tegl 0','c05a42','96402d'),('Tegl 1','a94c38','7f3627'),('Tegl 2','cd7a5a','a7583e'),('Tegl 3','90473a','6b3229'),('Tegl 4','b9674f','914a38')):
    city_pantiles(name,lys,mørk,rib=.13,course=.12)
city_pantiles('Tegl svart','565962','3d4048',rib=.13,course=.12)
for name,lys,mørk in (
        ('Karm','fbf9f3','ebe7dd'), ('Grunnmur','a39b92','7f7770'), ('Granitt','b8b2aa','918a83'), ('Granitt mørk','7e7b7a','5d5a5a'), ('Kaistein','a79d91','7d736a'), ('Murpipe','ece6da','cfc7b8'),
        ('Puss hvit','f1ece0','d8d0c0'), ('Puss krem','ead9b6','cdb98f'), ('Puss grå','c7c3bb','a49f97'), ('Puss rosa','ddb09b','bd8d78'), ('Puss gul','e6c27e','c79f5c'),
        ('Skifer','68707b','4b525d'), ('Skifer lys','8c949c','6b737c'), ('Papp','5b585b','413f43'), ('Kobber','7d9d90','5d7e72'), ('Sink','8f979d','6e767d'),
        ('Gress','86a552','607f39'), ('Gress mørk','6b8a44','4b6731'), ('Beite','95ad62','71894a'), ('Fjell','a49a8f','766d66'), ('Fjære','b7a68c','887a67'), ('Sand','dccaa6','bba883'),
        ('Grus','cbbda6','a99b85'), ('Asfalt','787a80','5d5f66'), ('Jord','7c614a','5b4636'),
        ('Treverk','a67c57','7a573a'), ('Grått tre','a99f92','7f766b'), ('Tjære','43342d','2b211d'), ('Kaibord','b09a80','87745f'), ('Dekk','c9a679','a07f56'),
        ('Bjørkestamme','e9e3d7','b5ada1'), ('Stamme','6e5542','4d3a2d'), ('Jern','2f343a','1f2328'),
        ('Betong','c4c0b9','9b968f'), ('Betong lys','dedbd4','bebab2'), ('Museumsstein','9c9a98','797675'), ('Stål','b9c2c7','96a1a8'), ('Ull','f3efe6','d9d3c6')):
    flate(name,lys,mørk)
for name,tone in (
        ('Hvit lakk','fbf8f1'), ('Rød lakk','bf3a2f'), ('Mørkerød lakk','8c2c28'), ('Blå lakk','2c517c'), ('Lyseblå lakk','7eb1cc'), ('Grønn lakk','2f6a51'), ('Svart lakk','292b31'), ('Gul lakk','e9b440'),
        ('Oransje lakk','e36b2c'), ('Ferniss','a8693a'), ('Turkis lakk','3f9a96'), ('Rosa lakk','dd7f95'), ('Lilla','8b6fae'),
        ('Hud','dda481'), ('Mørk hud','9b6b4a'), ('Hår','43322a'), ('Lyst hår','c9a669'), ('Dongeri','435a80'), ('Grå ull','85868c'), ('Gummi','2b2c31'),
        ('Rose rød','cf2f45'), ('Rose rosa','ee8fa8'), ('Rose hvit','fdf4ee'), ('Rose gul','f6cf6c'), ('Lavendel','8d7cc0'), ('Tau','5c5148')):
    surface(name,tone,.52)
surface('Skum','e4f0f0',.5)
surface('Bilglass','31434f',.16,.3)
surface('Messing','d9a94a',.32,.65)
surface('Museumsglass','3f6472',.1,.4,('274350',(1.3,1.3,1.1),.001))
lys_etter_klokka('Museumsglass','ffcf90',1.1,(.12,.0,.07,.8,1.))
surface('Lyktelys','ffdca2',.3,glow=7.)
surface('Rødt lys','ff4433',.32,glow=6.)
surface('Grønt lys','43f08a',.32,glow=5.)
city_bond(flate('Tårnstein','d6cbb4','b3a68d',.84,(2.2,2.2,2.6),.016),True)          # Valbergtårnet
flate('Tårnstein lys','ebe2cf','cfc4ae',.8,(2.2,2.2,2.6),.01)
city_bond(flate('Kirkestein','c4c0b7','98948d',.88,(2.6,2.6,3.),.016),True)           # soapstone and gneiss of the cathedral
flate('Kirkestein lys','dedace','b9b4a8',.84)
for name,lys,mørk,b,l,grad in (('Brostein','d3c5b2','857868',.24,.17,8.),('Heller','d2c8b8','aca294',.5,.34,17.),('Kaidekke','c3b8a9','9c9184',.7,.42,17.)):
    way = xyz(cos(radians(grad)),sin(radians(grad)),0.)
    city_paving(flate(name,lys,mørk,.72),b,l,atan2(way.y,way.x))

ruter = []
for i,(base,shade,tint,gain) in enumerate((
        ('46606f','2b3f4c','8c6446',.02), ('566a77','323f4a','c78747',.05), ('3e5663','27353f','ffc065',.6),
        ('4a4e57','25272d','ffbe73',1.5), ('57504f','2c2a2f','f3a052',1.2), ('62605f','2f2f35','ffd292',1.9))):
    ruter.append('Rute %d'%i)
    surface(ruter[-1],base,.2,.18,(shade,(5.,5.,2.),.001))
    lys_etter_klokka(ruter[-1],tint,gain,(.4,.02,.22,.95,1.05))

foliage('Seil','f7edd9',('e6d8bd',(1.5,1.5,1.5),.004))        # sailcloth lets the low sun through
foliage('Barkeseil','b8643c',('96492b',(1.5,1.5,1.5),.004))
for familie,toner in (
        ('Lauv',('2f4a26','45652f','5d803b','78994a','93b15c','aec673','c7d88f')),
        ('Bjørk',('46632f','5f803c','7b9c4a','97b45c','b1c971','c9da8d','dde8a9')),
        ('Kobberbøk',('3d2227','55303a','6b3d42','824d4a','996053','ae7560','c08c73')),
        ('Bar',('1f3a2b','2b4d36','3a6142','4d764f','628b5e','7a9f70','94b287'))):
    for i,tone in enumerate(toner):
        foliage('%s %d'%(familie,i),tone,(toner[max(0,i-1)],(9.,9.,9.),.02))
for name,tone,shade in (('Gran 0','35543c','243d2c'),('Gran 1','42654a','2f4d38'),('Kratt 0','7f9c54','5f7c40'),('Kratt 1','9bb36a','789151')):
    surface(name,tone,.9,texture=(shade,(5.,5.,5.),.03))


def rute(rng, varm=False):
    return ruter[rng.choice((0,1,2,3,3,4,5) if varm else (0,0,0,1,1,2,2,3,4,5))]


# --- Plan ------------------------------------------------------------------------------------

skrå, bredde = 17., 12.                 # the harbour leans in the frame. s runs along it to its inner end, t from the eastern quay inland
cg, sg, tg = cos(radians(skrå)), sin(radians(skrå)), tan(radians(skrå))
hode = 6.2                              # where the harbour ends
tårn = 0., .4


def våg(s, t):
    return s*cg-t*sg, -7.6+s*sg+t*cg


def på_våg(name, s, t, z=0., turn=0.):
    return Frame(name,*våg(s,t),z,skrå+turn)


def strandkant(x):
    """The edge of Strandkaien on this side, and the line in which the two shores join beyond the head of the harbour."""
    return -7.6-bredde/cg+x*tg


def myk(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def langs(points, x):
    """Linear interpolation in a table of (x, value)."""
    if x <= points[0][0]:
        return points[0][1]
    for (a,p),(b,q) in zip(points,points[1:]):
        if x <= b:
            return p+(q-p)*(x-a)/(b-a)
    return points[-1][1]


def mål(d):
    """How much smaller things are drawn far behind the tower."""
    return exp(-1.05*min(1.,max(0.,(d-6.)/106.)))


# The town side: the quay from the tip at the harbour mouth to Torget, and the shore behind it, both as d over x.
hjørne, torgkai = våg(hode,0.), våg(hode,-bredde)
odde = -13.4
kai = [(odde,-7.6+(odde)*tg),hjørne,torgkai]
nordkyst = [(odde,-6.),(-12.9,-2.),(-12.3,1.6),(-11.8,4.8),(-10.2,6.),(-7.8,6.2),(-7.4,4.7),(-4.3,5.2),(-3.9,8.6),(-3.,11.),(0.,13.),(4.,14.4),(6.8,16.6),(8.8,21.5),(9.6,30.),(10.3,40.),(11.4,47.),(14.,53.),(24.,58.),(36.,62.),(52.,65.)]
åser = [(19.,27.,7.,7.,1.9),(34.,40.,12.,9.,2.2),(28.,14.,9.,8.,.9)]          # low hills behind the town: x, d, radii and height


def forkant(x):
    return langs(kai,x) if x < torgkai[0] else strandkant(x)


def bakkant(x):
    return langs(nordkyst,x)


def byjord(x, d):
    """Ground of the town: level by the quays, up to the cathedral on the right, then away into the distance."""
    z = hav(d)-sjø*mål(d) if d > 6. else 0.
    z += .75*myk((x-5.)/5.)*myk((d+12.)/12.)*(1.-.4*myk((d-6.)/12.))
    return z+sum(h*exp(-((x-a)/p)**2-((d-b)/q)**2) for a,b,p,q,h in åser)


def valberg(x, d):
    """The knoll below the tower: level at the top, steep towards the harbour."""
    r = hypot(x-tårn[0],(d-tårn[1])/(.8 if d < tårn[1] else 1.05))
    return 2.2*(1.-myk((r-2.1)/3.7))


def bakke(x, d):
    """Ground of the old town, rising from Strandkaien towards the viewer."""
    q = max(0.,strandkant(x)-d-4.)
    return .066*q*q/(q+2.4)


def jord(x, d):
    if d < strandkant(x):
        return bakke(x,d)
    return max(byjord(x,d),valberg(x,d))


def kurve(points, n=8, lukket=False):
    """A smooth line through (x, d) points."""
    p, out = list(points), []
    m = len(p)
    for i in range(m if lukket else m-1):
        a, b, c, e = (p[(i+k)%m] if lukket else p[min(m-1,max(0,i+k))] for k in (-1,0,1,2))
        for j in range(n):
            t = j/n
            out.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(3*b[k]-a[k]-3*c[k]+e[k])*t**3) for k in (0,1)))
    return out if lukket else out+[tuple(p[-1])]


opptatt = []                            # footprints: x, d and a radius


def ta(x, d, r):
    opptatt.append((x,d,r))


def ledig(x, d, r):
    return all(hypot(x-a,d-b) > r+q for a,b,q in opptatt)


# --- Building blocks -------------------------------------------------------------------------

def lokalt(q):
    """Camera-local coordinates of a point in the world."""
    return C*q.x-S*q.y, S*q.x+C*q.y, q.z


def vendt(f, n=(0.,-1.,0.), at=(0.,0.,0.), slakk=9.):
    """Whether a surface with this local normal can face the camera on one of the tabs."""
    x, d, z = lokalt(f.p(*at))
    a, b, c = lokalt(f.x*n[0]+f.d*n[1]+f.z*n[2])
    return a*(lens.x-x)+b*(lens.d-d)+c*(lens.z-z) > -slakk


def skaler(f, k):
    """Draw everything in this frame k times as large."""
    f.x, f.d, f.z = f.x*k, f.d*k, f.z*k
    return f


def tavle(f, x, d, z, w, h, mat):
    """An upright panel that faces -d, centred at z."""
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def golv(f, x, d, z, w, l, mat):
    f.face([(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def kloss(f, loop, z0, z1, mat, topp=None):
    """Upright walls over a counterclockwise outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],topp or mat)


def drei(f, levels, mat, n=8, x=0., d=0., fase=None, lokk=True):
    """Stack regular polygons given as (height, radius)."""
    fase = pi/n if fase is None else fase
    ring = [(cos(fase+2*pi*i/n),sin(fase+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lokk else []),mat)


def pyramide(f, x, d, z, w, l, h, mat):
    loop = [(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([a,b,(x,d,z+h)],mat)


def plate(f, points, tykk, mat):
    """A slab on a flat face whose corners run anticlockwise seen from outside."""
    p = [Vector(q) for q in points]
    n = (p[1]-p[0]).cross(p[-1]-p[0]).normalized()*tykk
    k = len(p)
    f.shape(p+[q+n for q in p],[tuple(reversed(range(k))),tuple(range(k,2*k))]
            +[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],mat)


def saltak(f, b, e, r, d0, d1, mat, ut=.08, tykk=.05):
    """Gable roof over a house of width b, its ridge running inland from d0 to d1."""
    k = 1.+2*ut/b
    for s in (-1,1):
        p = [(s*b/2*k,d0,e+r-r*k),(s*b/2*k,d1,e+r-r*k),(0.,d1,e+r),(0.,d0,e+r)]
        plate(f,p if s > 0 else p[::-1],tykk,mat)


def bue(x, z, w, h, n=6):
    """Outline of a round-arched opening from its sill z, counterclockwise."""
    r = w*.5
    return [(x-r,z),(x+r,z)]+[(x+r*cos(pi*i/n),z+h-r+r*sin(pi*i/n)) for i in range(n+1)]


def spissbue(x, z, w, h, n=4):
    """A pointed opening h high."""
    r, fot = w*.5, z+h-.87*w
    bue_ = [pi/3*i/n for i in range(n+1)]
    return [(x-r,z),(x+r,z)]+[(x-r+w*cos(a),fot+w*sin(a)) for a in bue_]+[(x+r-w*cos(a),fot+w*sin(a)) for a in bue_[-2::-1]]


def utsnitt(f, outline, d, mat):
    f.face([(a,d,b) for a,b in outline],mat)


def sider(f, b, l):
    """The four fronts of a b by l house as (frame, length, seen). Each faces -d in its own axes."""
    for turn,x,d,n in ((0.,0.,-l*.5,b),(90.,b*.5,0.,l),(180.,0.,l*.5,b),(-90.,-b*.5,0.,l)):
        g = f.child(x,d,0.,turn)
        yield g, n, vendt(g)


def vindu(f, x, z, w, h, rng, ramme='Karm', fin=2, glass=None, varm=False, d=0.):
    """Two casements in a raised frame, centred at z. No bar stands at a quarter, a half or three quarters of a pane."""
    y = d-.034
    if fin:
        f.box(x,d-.015,z,w+.08,.03,h+.08,ramme)
    else:
        y = d-.024
        tavle(f,x,d-.012,z,w+.08,h+.08,ramme)
    glass = glass or rute(rng,varm)
    for s in (-1,1):
        tavle(f,x+s*(w*.25+.007),y,z,w*.5-.014,h,glass)
    if fin > 1:
        for k in (-.155,.165):
            tavle(f,x,y-.008,z+k*h,w,.015,ramme)
        f.box(x,d-.032,z+.5*h+.056,w+.14,.075,.032,ramme)
        f.box(x,d-.03,z-.5*h-.052,w+.12,.07,.024,ramme)


def dør(f, x, w, h, farge, rng, gulv=.12):
    """A panelled door under a small hood, with stone steps down to the lane."""
    f.box(x,-.018,h*.5+.02,w+.1,.036,h+.04,'Karm')
    tavle(f,x,-.04,h*.4,w,h*.8,farge)
    tavle(f,x,-.048,h*.6,w*.62,h*.26,rute(rng,True))
    tavle(f,x,-.04,h*.905,w,h*.13,rute(rng,True))
    f.box(x,-.085,h+.07,w+.2,.17,.036,'Karm')
    f.box(x,-.15,-.5*gulv-.02,w+.16,.3,gulv+.04,'Granitt')
    f.box(x,-.36,-.75*gulv-.03,w+.16,.13,.5*gulv+.06,'Granitt')


def pipe(f, x, d, z, h, mat='Murpipe', k=1.):
    f.box(x,d,z+h*.5,.21*k,.21*k,h,mat)
    f.box(x,d,z+h+.02,.27*k,.27*k,.045,mat)
    f.box(x,d,z+h+.07,.1*k,.1*k,.07,'Tjære')


# --- Wooden houses -----------------------------------------------------------------------------

def taktekke(f, b, l, e, r, tak, gavl, fin=2, ut=.09):
    """Tiled gable roof on a house centred on the frame. The ridge runs along x, or towards the lane with gavl."""
    g = f if gavl else f.child(0.,0.,0.,90.)
    w, n = (b,l) if gavl else (l,b)
    ende = .07 if fin else .05
    saltak(g,w,e,r,-n*.5-ende,n*.5+ende,tak,ut)
    if fin:
        k = 1.+2*ut/w
        for y in (-1,1):                    # barge boards
            if not vendt(g if y < 0 else g.child(0.,0.,0.,180.),slakk=4.):
                continue
            for s in (-1,1):
                o = y*(n*.5+ende+.012+.0025*(s > 0))
                g.beam((s*w*.5*k,o,e+r-r*k-.012),(0.,o,e+r+.012),.085,.028,'Karm')
        g.tube((0.,-n*.5-ende,e+r+.055),(0.,n*.5+ende,e+r+.055),.042,tak,n=6)
        for s in (-1,1):                    # gutters
            q = g.child(s*w*.5*k,0.,0.,90.*s)
            if vendt(q,slakk=2.):
                q.box(0.,-.02,e+r-r*k+.012,n+2*ende,.045,.045,'Karm')


def kvist(f, x, l, e, r, vegg, tak, rng, w=.46, ark=False):
    """A dormer on the front slope: set back with one window, or flush with the wall and wider as an ark."""
    helning = r/(l*.5)
    inn = -.012 if ark else .26
    fot = e+helning*max(0.,inn)
    h, t = (.5,.36*w) if ark else (.4,.42*w)
    h = min(h,r-helning*max(0.,inn)-t-.05)
    if h < .24:
        return
    g = f.child(x,-l*.5+inn,fot)
    dyp = min(l*.5-.02,(h+t)/helning+.06)
    g.face([(-w*.5,0.,-.03),(w*.5,0.,-.03),(w*.5,0.,h),(0.,0.,h+t),(-w*.5,0.,h)],vegg)
    for s in (-1,1):
        side = [(s*w*.5,0.,0.),(s*w*.5,h/helning,h),(s*w*.5,0.,h)]
        g.face(side if s > 0 else side[::-1],vegg)
    saltak(g,w,h,t,-.06,dyp,tak,.05,.035)
    if ark and w > .8:
        for s in (-1,1):
            vindu(g,s*.21*w,h*.52,.24,.36,rng,fin=1)
    else:
        vindu(g,0.,h*.52,w*.56,h*.68,rng,fin=1)


def hus(x, d, turn, b, l, e, r, rng, *, gavl=False, ark=False, kvister=0, vegg='Hvit 0', tak='Tegl 0', fin=2, etg=1, navn='Gamle Stavanger', z=None,
        dørfarge=None, piper=1, ramme='Karm', inngang=True, rom=.6, varm=False, kasser=False):
    """A wooden house centred at (x, d). Its front faces the viewer when turn is nought. e is the height to the eaves, r that of the roof."""
    z = jord(x,d) if z is None else z
    f = Frame(navn,x,d,z+.1,turn)
    f.box(0.,0.,-.3,b+.05,l+.05,.6,'Grunnmur')
    for i,(g,n,sett) in enumerate(sider(f,b,l)):
        spiss = (i%2 == 0) == gavl
        g.face([(-n*.5,0.,0.),(n*.5,0.,0.),(n*.5,0.,e)]+([(0.,0.,e+r)] if spiss else [])+[(-n*.5,0.,e)],vegg)
        if not sett:
            continue
        if fin > 1:
            for s in (-1,1):
                g.box(s*(n*.5-.025),-.01,e*.5,.06,.035,e,'Karm')
            g.box(0.,-.012,.03,n,.04,.05,'Karm')
        h = e/etg
        m = max(2,round(n/rom))
        luke = rng.randrange(m) if m < 4 else m//2
        for j in range(etg):
            for k in range(m):
                u = (k-(m-1)*.5)*(n-.16)/m
                if i == 0 and inngang and j == 0 and k == luke:
                    dør(g,u,.3,min(.66,.62*h+.1),dørfarge or rng.choice(('Grønn lakk','Blå lakk','Mørkerød lakk','Ferniss','Lyseblå lakk','Gul lakk','Svart lakk')),rng)
                elif i != 2 or fin < 2 or k%2 == 0:
                    vindu(g,u,(j+.55)*h,min(.3,.55*n/m),min(.46,.46*h),rng,ramme,fin,varm=varm)
                    if kasser and i == 0 and rng.random() < .34:       # flowers below the sill
                        q = (j+.55)*h-.5*min(.46,.46*h)-.1
                        g.box(u,-.1,q,.34,.09,.07,'Treverk')
                        tone = rng.choice(('Rose rød','Rose rosa','Rose gul','Rose hvit','Lavendel'))
                        for o in range(5):
                            g.lump(u+(o-2)*.07,-.1,q+.06+.012*(o%2),.04,.045,.04,tone if o%2 else 'Kratt 1',n=5,bands=2)
        if spiss:
            for u in ((-.17*n,.17*n) if n > 1.9 else (0.,)):
                vindu(g,u,e+.24*r,.24,min(.36,.32*r),rng,ramme,min(fin,1),varm=varm)
            if n > 1.9 and r > 1. and fin:
                vindu(g,0.,e+.64*r,.17,.2,rng,ramme,min(fin,1))
    taktekke(f,b,l,e,r,tak,gavl,fin)
    if not gavl:
        if ark:
            kvist(f,rng.uniform(-.08,.08)*b,l,e,r,vegg,tak,rng,1.02 if b > 2.5 else .8,True)
        else:
            for k in range(kvister):
                kvist(f,(k-(kvister-1)*.5)*b*.42+rng.uniform(-.05,.05)*b,l,e,r,vegg,tak,rng)
    for k in range(piper):
        u = (k-(piper-1)*.5)*.5*b+rng.uniform(-.12,.12)*b
        if gavl:
            pipe(f,.09*b,u*.6,e+.62*r,.38*r+.3,rng.choice(('Murpipe','Murpipe','Murstein')))
        else:
            pipe(f,u,.08*l,e+.66*r,.34*r+.3,rng.choice(('Murpipe','Murpipe','Murstein')))
    return f


city_bond(flate('Murstein','a4604b','7f4434',.86))

# --- Garden and street furniture -----------------------------------------------------------------

def stakitt(points, h=.36, port=None, navn='Stakittgjerder'):
    """A white picket fence through (x, d) points. port is the place of a gate along it, from 0 to 1."""
    f = Frame(navn)
    for nr,((a,b),(p,q)) in enumerate(zip(points,points[1:])):
        m = hypot(p-a,q-b)
        n = max(1,round(m/.115))
        za, zb = jord(a,b), jord(p,q)
        g = f.child(a,b,za,degrees(atan2(q-b,p-a)))
        fall, front = (zb-za)/m, vendt(g,slakk=0.)
        for w in (.3,.74):
            g.beam((0.,.012,w*h),(m,.012,w*h+zb-za),.032,.022,'Karm')
        for i in range(n+1):
            x = m*i/n
            if port is not None and abs(x-port*m) < .24 or i == n and nr < len(points)-2:
                continue
            z = fall*x
            if i%9 == 0:
                g.box(x,.012,z+.52*h,.06,.06,1.12*h,'Karm')
            else:
                y = -.012 if front else .036
                k = [(x-.032,y,z+.02),(x+.032,y,z+.02),(x+.032,y,z+.9*h),(x,y,z+h),(x-.032,y,z+.9*h)]
                g.face(k if front else k[::-1],'Karm')


def lykt(x, d, h=1.25, watt=0., z=None, navn='Støpejernslykter', arm=False):
    """A cast-iron lamp post with a six-sided lantern."""
    z = jord(x,d) if z is None else z
    f = Frame(navn,x,d,z,0.)
    drei(f,[(-.05,.055*h),(.05*h,.055*h),(.08*h,.034*h),(.2*h,.024*h),(.22*h,.03*h),(.24*h,.017*h),(.8*h,.012*h)],'Jern',8)
    f.tube((-.075*h,0.,.74*h),(.075*h,0.,.74*h),.007*h,'Jern',n=4)
    drei(f,[(.8*h,.032*h),(.93*h,.056*h)],'Lyktelys',6)
    drei(f,[(.93*h,.07*h),(.955*h,.062*h),(1.*h,.018*h),(1.05*h,.008*h)],'Jern',6)
    if watt:
        f.light('Gatelykt',(0.,-.1*h,.87*h),watt,.1,'ffc27c')


def menneske(f, rng, h=.46):
    h *= rng.uniform(.86,1.06)
    drakt = rng.choice(('Hvit lakk','Blå lakk','Rød lakk','Gul lakk','Lyseblå lakk','Grønn lakk','Rosa lakk','Dongeri','Oransje lakk','Turkis lakk','Grå ull','Hvit lakk'))
    ben, hud = rng.choice(('Dongeri','Dongeri','Svart lakk','Grå ull','Puss krem')), rng.choice(('Hud','Hud','Hud','Mørk hud'))
    steg = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*steg,0.),(s*.045*h,0.,.47*h),.045*h,ben,.056*h,n=4)
        f.tube((s*.11*h,0.,.77*h),(s*.15*h,-s*steg,.45*h),.03*h,drakt if rng.random() < .7 else hud,n=4)
    f.tube((0.,0.,.43*h),(0.,0.,.81*h),.1*h,drakt,.12*h,n=6)
    f.lump(0.,0.,.905*h,.066*h,.07*h,.085*h,hud,n=6)
    f.tube((0.,.012*h,.925*h),(0.,.012*h,1.*h),.076*h,rng.choice(('Hår','Hår','Lyst hår','Lyst hår','Rød lakk','Hvit lakk')),.045*h,n=6)


def folk(navn, steder, rng, h=.46):
    """Couples and small groups around (x, d, z or None, how many)."""
    f = Frame(navn)
    for x,d,z,n in steder:
        way = rng.uniform(0.,360.)
        for i in range(n):
            a, q = 6.283*i/n+rng.uniform(-.4,.4), 0. if n == 1 else .15+.03*n
            p, o = x+q*cos(a), d+q*sin(a)
            menneske(f.child(p,o,jord(p,o) if z is None else z,way+rng.uniform(-40.,40.)),rng,h)


def benk(f, w=.8):
    f.box(0.,0.,.2,w,.22,.035,'Treverk')
    f.box(0.,.12,.34,w,.03,.15,'Treverk')
    for s in (-1,1):
        f.box(s*w*.38,.01,.1,.04,.2,.2,'Jern')


def klessnor(f, w, rng):
    """Washing on a line between two posts."""
    for s in (-1,1):
        f.tube((s*w*.5,0.,0.),(s*w*.5,0.,.72),.018,'Karm',n=4)
        f.box(s*w*.5,0.,.7,.02,.3,.02,'Karm')
    f.tube((-w*.5,0.,.69),(w*.5,0.,.69),.005,'Tau',n=3)
    x = -w*.44
    while x < w*.36:
        b = rng.choice((.12,.2,.3,.3))
        h, tone = rng.uniform(.18,.34), rng.choice(('Hvit lakk','Hvit lakk','Hvit lakk','Lyseblå lakk','Rosa lakk','Gul lakk','Rød lakk'))
        for y in (-.004,.004):
            p = [(x,y,.69),(x+b,y,.69),(x+b,y+.03,.69-h),(x,y+.03,.69-h)]
            f.face(p if y > 0 else p[::-1],tone)
        x += b+rng.uniform(.03,.1)


# --- Gamle Stavanger -----------------------------------------------------------------------------

# Ridges of its rows as (d in the middle, lean in degrees), from Strandkaien towards the viewer. The rows follow the harbour.
rekker = [(-26.2,16.),(-32.9,13.),(-39.7,10.5),(-46.6,8.5),(-53.5,7.),(-60.5,5.5),(-67.6,4.5)]
hovedsmau = kurve([(2.2,-90.),(1.2,-78.),(2.4,-69.),(2.9,-62.),(.9,-55.6),(-1.9,-50.2),(-2.6,-44.),(-.6,-38.6),(.5,-34.),(-1.7,-28.6),(-3.6,-24.6),(-4.2,-21.4)],8)
venstre_smau = kurve([(-9.6,-90.),(-9.9,-74.),(-9.2,-62.),(-10.8,-54.),(-11.2,-46.),(-9.8,-39.),(-10.9,-32.),(-12.6,-24.)],8)
høyre_smau = kurve([(9.4,-90.),(9.,-74.),(10.4,-63.),(10.,-54.),(8.2,-46.),(8.9,-38.),(10.4,-31.),(9.6,-25.),(8.6,-17.6)],8)
smau = [(venstre_smau,1.2),(hovedsmau,1.6),(høyre_smau,1.2)]
åpne = {(1,5.8),(2,-5.),(2,13.4),(3,2.6),(3,-14.),(4,-5.),(4,6.),(5,-7.6)}          # lots that stay open as gardens: row and x


def rygg(k, x):
    return rekker[k][0]+x*tan(radians(rekker[k][1]))


def smau_x(line, d):
    """Where a lane is at depth d."""
    return langs([(b,a) for a,b in line],d)


def bånd(navn, points, w, mat, løft, n=4, steg=.55, høyde=None):
    """A strip of paving that follows the ground along a line."""
    høyde = høyde or jord
    fine = [points[0]]
    for a,b in zip(points,points[1:]):
        m = max(1,round(hypot(b[0]-a[0],b[1]-a[1])/steg))
        fine += [(a[0]+(b[0]-a[0])*k/m,a[1]+(b[1]-a[1])*k/m) for k in range(1,m+1)]
    out = []
    for i,(x,d) in enumerate(fine):
        a, b = fine[max(0,i-1)], fine[min(len(fine)-1,i+1)]
        q = hypot(b[0]-a[0],b[1]-a[1])
        out.append((x,d,-(b[1]-a[1])/q,(b[0]-a[0])/q))

    def punkt(i, j):                        # both edges dip into the ground, so that no slit opens below them
        x, d, u, v = out[i]
        kant = j in (0,n+2)
        o = w*(j/(n+2)-.5) if kant else (w-.08)*((j-1)/n-.5)
        return xyz(x+o*u,d+o*v,høyde(x+o*u,d+o*v)+(-.035 if kant else løft))
    grid_mesh(navn,len(out)-1,n+2,punkt,mat)


def lauvtre(x, d, h, r, rng, familie='Lauv', antall=9, navn='Crown clusters • hager', z=None, tett=False, fot=.3):
    """A garden tree: a short trunk, a few limbs and a rounded crown, paler towards the top."""
    z = jord(x,d) if z is None else z
    f = Frame('Stammer',x,d,z,0.)
    bark = 'Bjørkestamme' if familie == 'Bjørk' else 'Stamme'
    f.tube((0.,0.,-.06),(0.,0.,(fot+.2)*h),.028*h**.8,bark,.018*h**.8,n=6)
    for a in (.4,2.5,4.6):
        f.tube((0.,0.,(fot+.05)*h),(.42*r*cos(a),.42*r*sin(a),(fot+.36)*h),.014*h**.8,bark,.006,n=4)
    krone = f.child(name=navn)
    start = len(krone.parts.faces)
    for i in range(antall):
        c = 1.-2.*(i+.5)/antall
        a, q = 2.39996*i+rng.uniform(-.3,.3), .62*r*sqrt(max(0.,1.-.8*c*c))*rng.uniform(.85,1.12)
        k = r*rng.uniform(.42,.54)
        krone.spray(q*cos(a),q*sin(a),h*(fot+.36+.27*c+rng.uniform(-.02,.02)),k,k,.17*h*rng.uniform(.9,1.1),
                    '%s %d'%(familie,max(1,min(5,round(3.+1.3*c+rng.uniform(-.6,.6))))),rng,n=6,close=tett)
    krone.finish_crown(start)


def busk(x, d, r, rng, blomst=None, h=None, z=None, navn='Crown clusters • roser', antall=9, tone=3):
    """A shrub, with blossom of one colour if one is given."""
    z = jord(x,d) if z is None else z
    h = h or 1.1*r
    f = Frame(navn,x,d,z,0.)
    start = len(f.parts.faces)
    f.spray(0.,0.,.52*h,r,r,.56*h,'Lauv %d'%tone,rng,n=6)
    if blomst:
        for i in range(antall):
            a, v = 2.39996*i+rng.uniform(-.4,.4), rng.uniform(-.1,.95)
            q = .92*r*sqrt(1.-v*v)
            s = rng.uniform(.03,.045)
            f.lump(q*cos(a),q*sin(a),h*(.52+.56*v),s,s,.85*s,blomst,n=5,bands=2)
    f.finish_crown(start)


rosefarger = ('Rose rød','Rose rosa','Rose hvit','Rose rosa','Rose rød','Rose gul')


def tre(x, d, rng, h=None):
    """A garden tree of one of the usual kinds."""
    slag = rng.random()
    h = h or rng.uniform(1.8,2.5)
    if slag < .38:
        lauvtre(x,d,1.12*h,.34*h,rng,'Bjørk',8,fot=.34,tett=True)
    elif slag < .92:
        lauvtre(x,d,.9*h,.42*h,rng,'Lauv',9,fot=.22,tett=True)
    else:
        lauvtre(x,d,.95*h,.38*h,rng,'Kobberbøk',9,fot=.24,tett=True)
    ta(x,d,.3*h)


def krukke(x, d, rng, z=None):
    """A tub of summer flowers beside a door."""
    z = jord(x,d) if z is None else z
    f = Frame('Blomsterkrukker',x,d,z,0.)
    r = rng.uniform(.07,.1)
    drei(f,[(0.,.8*r),(1.7*r,1.1*r)],rng.choice(('Tegl 1','Treverk','Karm')),7)
    tone = rng.choice(('Rose rød','Rose rosa','Lavendel','Rose gul','Rose hvit'))
    f.lump(0.,0.,2.1*r,1.15*r,1.15*r,.8*r,'Kratt 1',rng,n=6)
    for i in range(6):
        a = i*1.05
        f.lump(.85*r*cos(a),.85*r*sin(a),2.5*r+.02*(i%2),.034,.034,.03,tone,n=5,bands=2)


def gamlebyen(rng):
    """Row by row. Every house has its front and a lane on our side, and a garden behind it that reaches the next lane down."""
    for line,w in smau:
        bånd('Road bed',line,w,'Brostein',.034,4)
    for k in range(len(rekker)):
        d0, lean = rekker[k][0], tan(radians(rekker[k][1]))
        wide = lens.reach(d0)+1.5
        if k:                               # the lane in front of the houses
            bånd('Road bed',[(-wide+2.*wide*i/24,rygg(k,-wide+2.*wide*i/24)-2.02+.12*sin(1.1*i+k)) for i in range(25)],2.1,'Brostein',.018)
        kanter = [-wide]
        for line,w in smau:
            x = smau_x(line,d0)
            for _ in range(3):
                x = smau_x(line,d0+x*lean)
            kanter += [x-.5*w-.12,x+.5*w+.12]
        kanter.append(wide)
        for a,b in zip(kanter[::2],kanter[1::2]):
            if b-a < 1.7:
                continue
            n = max(1,round((b-a)/2.72))
            deler = [rng.uniform(.84,1.16) for _ in range(n)]
            x = a
            for i,del_ in enumerate(deler):
                w = (b-a)*del_/sum(deler)
                tomt(k,x,x+w,1 if i == n-1 else -1 if i == 0 else 0,rng)
                x += w


sett_hus = []                           # row, x and whether the gable looks our way


def tomt(k, a, b, ende, rng):
    """One lot of row k between a and b: a house with its garden, or an open garden. ende tells on which side a lane passes."""
    x, w, lean = .5*(a+b), b-a, rekker[k][1]
    fram = k > 5                            # below the picture, only roofs show
    if k > 1 and not fram:
        stakitt([(a+.06+(w-.12)*i/3,rygg(k,a+.06+(w-.12)*i/3)+3.35) for i in range(4)])
    if any(q == k and a <= p < b for q,p in åpne):
        hage(k,a,b,rng)
        return
    foran = min((q for q in sett_hus if q[0] == k-1),key=lambda q: abs(q[1]-x),default=None)
    gavl = rng.random() < (.62 if k == 0 else .8 if foran and not foran[2] else .28)      # gables and eaves take turns down the slope
    bred = min(w-rng.uniform(.08,.34),rng.uniform(2.2,2.7) if gavl else rng.uniform(2.6,3.4))
    dyp = rng.uniform(2.5,2.9) if gavl else rng.uniform(1.95,2.25)
    to = rng.random() < (.18 if k == 0 else .27)
    e = rng.uniform(1.68,1.86) if to else rng.uniform(1.04,1.28)
    r = (.46 if gavl else .47)*(bred if gavl else dyp)*rng.uniform(.95,1.06)
    ark = not gavl and not to and rng.random() < .34
    kvister = 0 if gavl or ark or rng.random() < .45 else rng.choice((1,2,2))
    luft = w-bred
    x += (.5*ende if ende else rng.uniform(-.35,.35))*max(0.,luft-.06)
    d = rygg(k,x)+rng.uniform(-.34,.34)
    vegg = rng.choice(hvite[:3]+hvite)
    tak = rng.choice(tegl+tegl[:3]+(['Tegl svart'] if k in (1,3) else []))
    vri = lean+rng.uniform(-3.5,3.5)
    f = hus(x,d,vri,bred,dyp,e,r,rng,gavl=gavl,ark=ark,kvister=kvister,vegg=vegg,tak=tak,
            etg=2 if to else 1,fin=1 if fram else 2,piper=1 if gavl or bred < 2.9 else rng.choice((1,2)),kasser=not fram)
    ta(x,d,.5*hypot(bred,dyp))
    sett_hus.append((k,x,gavl))
    if fram:
        return
    if luft > .95 and not gavl:              # a lower wing with its gable to the lane
        s = -1 if ende > 0 else 1
        p, o, _ = lokalt(f.p(s*(.5*bred+.42),.18,0.))
        if ende == 0 or s != ende:
            hus(p,o,vri,.95,1.6,.86,.44,rng,gavl=True,vegg=vegg,tak=tak,piper=0,inngang=False,z=f.origin.z-.1)
    tone = rng.choice(rosefarger)            # roses and tubs along the front
    if rng.random() < .4:                    # a climbing rose beside a window, up to the eaves
        s = rng.choice((-1,1))
        for i in range(3):
            p, o, z = lokalt(f.p(s*bred*.47,-dyp*.5-.07,.2+.36*i))
            busk(p,o,.2-.03*i,rng,tone,.44,z-.1,antall=10,tone=2)
    for s in (-1,1):
        if rng.random() < .62:
            p, o, _ = lokalt(f.p(s*bred*.4,-dyp*.5-.17,0.))
            busk(p,o,rng.uniform(.13,.2),rng,tone,rng.uniform(.34,.72))
        elif rng.random() < .8:
            p, o, _ = lokalt(f.p(s*bred*.36,-dyp*.5-.2,0.))
            krukke(p,o,rng)
    if k > 1:
        n = round(w/.62)
        for i in range(n):
            if rng.random() < .84:
                p = a+.25+(w-.5)*(i+.5)/n
                busk(p,rygg(k,p)+3.08,rng.uniform(.15,.23),rng,rng.choice(rosefarger) if rng.random() < .8 else None,rng.uniform(.28,.46))
        if rng.random() < .3:
            p = x+rng.choice((-1,1))*w*.3
            tre(p,rygg(k,p)+2.2,rng)


def hage(k, a, b, rng):
    """An open garden behind pickets: lawn, roses, an old tree, a bench and the washing."""
    lean = rekker[k][1]
    x, w = .5*(a+b), b-a
    d = rygg(k,x)
    linje = lambda o: [(a+.1+(w-.2)*i/3,rygg(k,a+.1+(w-.2)*i/3)+o) for i in range(4)]
    stakitt(linje(-1.45),port=.5)
    for p,o in (linje(-1.45)[0],linje(-1.45)[-1]):
        stakitt([(p,o),(p-.8*tan(radians(lean)),o+2.4),(p-1.6*tan(radians(lean)),o+4.75)])
    gang = kurve([(x,rygg(k,x)-1.7),(x+.2,rygg(k,x)-.2),(x-.1,rygg(k,x)+1.4)],4)
    bånd('Road bed',gang,.42,'Grus',.022,2,.3)
    ta(x,d,.5*w)
    for o in (-1.2,2.9):
        n = round(w/.4)
        for i in range(n):
            p = a+.3+(w-.6)*(i+.5)/n
            if abs(p-x) > .4 and rng.random() < .88:
                busk(p,rygg(k,p)+o+rng.uniform(-.06,.06),rng.uniform(.15,.23),rng,rng.choice(rosefarger),rng.uniform(.28,.48),antall=12)
    side = rng.choice((-1,1))
    p = x+side*w*.27
    tre(p,rygg(k,p)+1.1,rng,rng.uniform(2.1,2.6))
    f = Frame('Hageliv',x-side*w*.24,rygg(k,x-side*w*.24)+.75,jord(x,d),lean)
    if rng.random() < .5:
        klessnor(f,min(1.9,w*.5),rng)
    else:
        benk(f,.7)
        g = f.child(0.,-.45,0.)
        g.tube((0.,0.,0.),(0.,0.,.3),.02,'Karm',n=4)
        drei(g,[(.3,.2),(.33,.2)],'Karm',8)


def i_smau(x, d, luft=.25):
    """Whether a point lies on one of the lanes."""
    if any(abs(x-smau_x(line,d)) < .5*w+luft+.12 for line,w in smau):
        return True
    return any(abs(d-rygg(k,x)+2.02) < 1.05+luft for k in range(1,len(rekker)))


def hagestell(rng):
    """Shrubs, roses and vegetable beds on the lawns between the houses."""
    n = 0
    for _ in range(9000):
        d = rng.uniform(-61.,-25.)
        x = rng.uniform(-1.,1.)*(lens.reach(d)+.5)
        r = rng.uniform(.16,.3)
        if strandkant(x)-d < 4.4+r or i_smau(x,d,r) or not ledig(x,d,.35*r):
            continue
        ta(x,d,r+.1)
        sort = rng.random()
        if sort < .5:
            busk(x,d,r,rng,rng.choice(rosefarger),1.35*r+.08,antall=11)
        elif sort < .85:
            busk(x,d,1.1*r,rng,None,1.3*r+.1,tone=rng.choice((2,3,4)))
        else:
            f = Frame('Kjøkkenhager',x,d,jord(x,d),rekker[0][1]*.6)
            f.box(0.,0.,.03,.62,.42,.1,'Treverk')
            f.box(0.,0.,.05,.56,.36,.1,'Jord')
            for i in range(8):
                f.lump(-.21+.14*(i%4),-.09+.18*(i//4),.14,.055,.06,.06,rng.choice(('Kratt 0','Kratt 1','Kratt 1','Rose gul')),n=5,bands=2)
        n += 1
        if n == 190:
            break


def smauliv(rng):
    """Cast-iron lamps, people, cats and bicycles in the lanes."""
    for line,ds in ((hovedsmau,((-62.6,-1,14.),(-57.6,1,14.),(-52.,-1,14.),(-46.6,1,14.),(-41.,-1,14.),(-35.6,1,14.),(-30.4,-1,14.),(-25.2,1,11.))),
                    (venstre_smau,((-55.,1,12.),(-47.6,-1,12.),(-39.4,1,12.),(-31.6,-1,12.))),(høyre_smau,((-53.6,1,12.),(-44.8,-1,12.),(-36.4,1,12.),(-27.8,-1,12.)))):
        w = 1.7 if line is hovedsmau else 1.15
        for d,s,watt in ds:
            lykt(smau_x(line,d)+s*(.5*w-.02),d,1.3,watt)
    steder = [(smau_x(hovedsmau,d)+rng.uniform(-.45,.45),d,None,n) for d,n in ((-60.4,2),(-58.4,1),(-56.2,2),(-54.4,3),(-52.8,1),(-51.,2),(-49.4,2),(-48.2,1),(-46.8,2),(-45.4,2),(-43.6,1),(-42.4,2),(-41.,3),(-39.6,1),(-37.2,3),(-35.,2),(-33.,2),(-31.4,1),(-29.4,2),(-27.4,2),(-24.6,2))]
    steder += [(smau_x(venstre_smau,d)+rng.uniform(-.2,.2),d,None,n) for d,n in ((-52.,2),(-43.4,1),(-35.6,2),(-28.4,2))]
    steder += [(smau_x(høyre_smau,d)+rng.uniform(-.2,.2),d,None,n) for d,n in ((-50.4,2),(-41.,2),(-33.6,1),(-25.,2))]
    for k in range(1,6):                     # and in the lanes along the rows
        for _ in range(9):
            x = rng.uniform(-1.,1.)*(lens.reach(rekker[k][0])-1.)
            steder.append((x,rygg(k,x)-1.95+rng.uniform(-.35,.35),None,rng.choice((1,1,2,2))))
    folk('Folk i smauene',steder,rng)
    for k,x,watt in ((1,-15.,11.),(1,14.8,11.),(2,4.4,11.),(3,-6.4,11.),(3,14.4,11.),(4,4.6,11.),(4,-13.8,11.),(5,-4.6,11.),(5,13.6,11.),(2,-13.2,11.),(1,-5.6,11.),(2,-1.2,11.),(3,3.4,11.),(4,-1.6,11.),(5,5.,11.),(1,6.4,11.),(4,14.6,11.),(5,-13.4,11.)):
        lykt(x,rygg(k,x)-2.9,1.3,watt)


def bakken():
    """The slope below the old town."""
    nx, ny = 70, 96

    def hageland(i, j):
        s = -92.+(strandkant(0.)+88.)*(j/ny)**.9
        x = (2.*i/nx-1.)*(lens.reach(s)+3.)
        d = s+(strandkant(x)-strandkant(0.))*(j/ny)**.9
        return xyz(x,d,bakke(x,d))
    grid_mesh('Bank',nx,ny,hageland,'Gress')


def strandkaien(rng):
    """The quay on this side: paving, its stone edge, lamps, benches, crates and people."""
    half = lens.reach(-24.)+4.

    def gate(i, j):
        x = (i/60.-.5)*2.*half
        d = strandkant(x)-4.+4.*j/6
        return xyz(x,d,bakke(x,d)+(.0 if j else -.02))
    grid_mesh('Road bed',60,6,gate,'Kaidekke')
    kaimur([(torgkai[0],torgkai[1]),(-half,strandkant(-half))],'Strandkaien')
    f = Frame('Strandkaien')
    for i in range(26):
        x = -21.+1.6*i+rng.uniform(-.3,.3)
        if x > torgkai[0]-.4:
            break
        g = f.child(x,strandkant(x)-.42,0.,skrå)
        if i%2 == 0:                        # bollards
            drei(g,[(0.,.07),(.16,.05),(.18,.085),(.23,.085)],'Jern',8)
        elif i%4 == 1:
            for u in (0.,.24,.1):
                g.box(u-.1,-.3,.1+(.2 if u == .1 else 0.),.2,.2,.2,rng.choice(('Treverk','Blå lakk','Oransje lakk','Hvit lakk')))
        else:
            benk(g.child(0.,-.6,0.,180.))
    for i in range(7):
        x = -19.+4.3*i
        lykt(x,strandkant(x)-.9,1.35,6. if abs(x) < 14. else 0.)
    folk('Folk på Strandkaien',[(x,strandkant(x)-rng.uniform(.8,2.6),0.,rng.choice((1,2,2,3))) for x in (-17.4,-14.2,-11.8,-9.6,-7.4,-5.,-3.8,-2.,-.4,1.6,3.4,5.2,6.6,8.4,12.,15.4)],rng)


# --- Valbergtårnet -------------------------------------------------------------------------------

def ring8(f, nivåer, mat, lokk=True):
    """Octagonal courses given as (height, distance from the middle to a face). One face looks to the front."""
    drei(f,[(z,a/cos(pi/8)) for z,a in nivåer],mat,8,fase=pi/8,lokk=lokk)


def flater(f):
    """The eight fronts as frames through the axis of the tower."""
    for k in range(8):
        g = f.child(0.,0.,0.,45.*k)
        if vendt(g,slakk=12.):
            yield k, g


def hjørner(f, a0, a1, z0, z1, w, ut, mat):
    """Flat pilasters that turn the corners of the shaft."""
    for k in range(8):
        v = radians(45.*k+22.5)
        n = Vector((sin(v),-cos(v)))        # outwards at this corner
        p, q = (Vector((sin(v+s*pi/8),-cos(v+s*pi/8))) for s in (-1,1))      # the two faces that meet there
        tp, tq = Vector((p.y,-p.x)), Vector((-q.y,q.x))
        loops = []
        for z,a in ((z0,a0),(z1,a1)):
            c, c2 = n*(a/cos(pi/8)), n*((a+ut)/cos(pi/8))
            loops.append([(*(c+tp*w),z),(*(c+tp*w+p*ut),z),(*c2,z),(*(c+tq*w+q*ut),z),(*(c+tq*w),z)])
        f.shape(loops[0]+loops[1],[(i,i+1,i+6,i+5) for i in range(4)]+[(5,6,7,8,9)],mat)


def valbergtårnet():
    """The fire watch: eight flat faces of pale stone, a gallery on round arches and the watchman's room above it."""
    f = Frame('Valbergtårnet',*tårn,valberg(*tårn),9.)
    ring8(f,[(-.5,1.74),(.12,1.74),(.12,1.66),(.4,1.62)],'Granitt mørk')
    ring8(f,[(.4,1.55),(1.62,1.47)],'Tårnstein')
    ring8(f,[(1.6,1.53),(1.74,1.53),(1.78,1.42)],'Tårnstein lys')
    ring8(f,[(1.76,1.36),(4.72,1.27)],'Tårnstein',False)
    hjørner(f,1.36,1.27,1.78,4.72,.17,.075,'Tårnstein lys')
    for z,a in ((2.78,1.33),(3.78,1.3)):
        ring8(f,[(z-.035,a+.045),(z+.035,a+.045)],'Tårnstein lys')
    ring8(f,[(4.62,1.3),(4.72,1.35),(4.76,1.35)],'Tårnstein lys')
    # The gallery stands out on corbels with small round arches between them.
    ring8(f,[(4.74,1.27),(5.2,1.27)],'Tårnstein',False)
    ring8(f,[(5.12,1.6),(5.24,1.63),(5.3,1.63)],'Tårnstein lys')
    ring8(f,[(5.3,1.58),(5.68,1.58)],'Tårnstein',False)
    ring8(f,[(5.68,1.64),(5.77,1.64)],'Tårnstein lys',False)
    ytre, indre = 1.64/cos(pi/8), 1.44/cos(pi/8)
    for k in range(8):
        a, b = (radians(45.*k-22.5+45.*j) for j in (0,1))
        p, q = (Vector((sin(v),-cos(v),0.)) for v in (a,b))
        f.face([(*(p*ytre).xy,5.77),(*(q*ytre).xy,5.77),(*(q*indre).xy,5.77),(*(p*indre).xy,5.77)],'Tårnstein lys')
        f.face([(*(p*indre).xy,5.77),(*(q*indre).xy,5.77),(*(q*indre).xy,5.3),(*(p*indre).xy,5.3)],'Tårnstein')
    for k,g in flater(f):
        # Ground storey: the door in front, a small window in the other faces.
        if k == 0:
            utsnitt(g,bue(0.,.4,.74,1.02,8),-1.58,'Tårnstein lys')
            utsnitt(g,bue(0.,.4,.54,.9,8),-1.6,'Mørkerød lakk')
            tavle(g,0.,-1.606,.8,.03,.8,'Jern')
            for i in range(3):
                g.box(0.,-1.78-.17*i,.3-.11*i,.95+.16*i,.24,.12,'Granitt')
        else:
            utsnitt(g,bue(0.,.74,.4,.62,6),-1.535,'Tårnstein lys')
            utsnitt(g,bue(0.,.79,.25,.5,6),-1.555,'Tårnrute')
        for j,(z,h) in enumerate(((2.,.62),(2.98,.62),(3.98,.56))):
            a = 1.36-.09*(z-1.76)/2.96
            utsnitt(g,bue(0.,z-.06,.44,h+.14,8),-a-.02,'Tårnstein lys')
            utsnitt(g,bue(0.,z,.27,h,8),-a-.036,'Tårnrute')
            g.box(0.,-a-.045,z-.04,.4,.08,.05,'Tårnstein lys')
        w = 1.27*tan(pi/8)
        for i in range(5):                  # corbels, one at each end of the face and three between
            u = (i-2)*w*.46
            g.prism([(u-.05,4.8),(u+.05,4.8),(u+.05,5.14),(u-.05,5.14)],-1.6,.36,'Tårnstein lys')
        for i in range(4):
            u = (i-1.5)*w*.46
            n = 5
            r = w*.23-.05
            bend = [(u+r*cos(pi*m/n),4.93+r*sin(pi*m/n)) for m in range(n+1)]
            utsnitt(g,[(u+w*.23,5.13),(u-w*.23,5.13),(u-w*.23,4.93)]+bend[::-1]+[(u+w*.23,4.93)],-1.56,'Tårnstein lys')
        for i in range(3):                  # openings in the parapet
            tavle(g,(i-1)*.36,-1.584,5.49,.2,.17,'Tårnskygge')
        # The room of the watchman, glazed all round.
        utsnitt(g,bue(0.,5.62,.4,.64,8),-.785,'Tårnstein lys')
        utsnitt(g,bue(0.,5.67,.29,.54,8),-.8,'Vaktrom')
        tavle(g,0.,-.806,5.9,.02,.46,'Karm')
    ring8(f,[(5.3,.76),(6.36,.76)],'Tårnstein',False)
    ring8(f,[(6.34,.84),(6.44,.9),(6.52,.9)],'Tårnstein lys')
    hjørner(f,.76,.76,5.34,6.34,.09,.035,'Tårnstein lys')
    ring8(f,[(6.52,.86),(6.6,.84),(6.86,.34),(6.92,.32)],'Kobber')
    ring8(f,[(6.92,.2),(7.08,.18)],'Kobber')
    f.tube((0.,0.,7.05),(0.,0.,8.14),.05,'Hvit lakk',.036,n=8)
    f.lump(0.,0.,8.17,.06,.06,.06,'Messing',n=7)
    flagg(f.child(0.,0.,7.38),1.02,'Flagg • Valberget')
    for a,watt in ((-70.,34.),(0.,26.),(62.,22.)):            # floodlights in the shrubs
        v = radians(a)
        p = (3.1*sin(v),-3.1*cos(v),.25)
        f.light('Lyskaster',p,watt,.3,'ffd6a0',toward=(.3*sin(v),-.3*cos(v),3.6))


def flagg(f, l, navn, vind=8.):
    """The Norwegian flag, flying to the right. The first column of points hangs on the pole. The cloth moves in the app."""
    us, vs = [v/22. for v in (0.,3.,6.,7.,9.,10.,13.,16.,19.,22.)], [v/16. for v in (0.,3.,6.,7.,9.,10.,13.,16.)]
    n = len(vs)
    høy = l*16/22
    points = [(l*u,.09*l*u*sin(6.2*u+.5*v),høy*(1.-v)-.09*l*u*u) for u in us for v in vs]
    b = city_parts()
    for tone in ('ba2f35','f4f1ea','24386a'):
        faces = []
        for i in range(len(us)-1):
            for j in range(n-1):
                blå, hvit = i == 3 or j == 3, i in (2,4) or j in (2,4)
                if tone == ('24386a' if blå else 'f4f1ea' if hvit else 'ba2f35'):
                    faces.append((i*n+j,i*n+j+1,i*n+j+n+1,i*n+j+n))
        used = sorted({k for q in faces for k in q})
        b.add([points[k] for k in used],[tuple(used.index(k) for k in q) for q in faces],tone)
    b.draw(navn,*lokalt(f.p(0.,0.,0.)),radians(vind))['breeze'] = 1.


for name,base,shade,tint,gain in (('Tårnrute','4b5a64','2d3942','ffc070',.9),('Vaktrom','5b6d74','36464e','ffd48e',2.6)):
    surface(name,base,.2,.18,(shade,(5.,5.,2.),.001))
    lys_etter_klokka(name,tint,gain,(.3,.01,.2,.9,1.))
flate('Tårnskygge','8d8471','6f6757',.9)


def valberget(rng):
    """The knoll: turf, shrubs and trees around the tower, a ring of gravel, rock in the steep front and a stair up from the harbour."""
    def kolle(i, j):
        a, r = 2.*pi*i/56, 6.3*(j/15.)
        x, d = tårn[0]+r*cos(a), tårn[1]+r*sin(a)*(.8 if sin(a) < 0 else 1.05)
        z = valberg(x,d)
        return xyz(x,d,max(z,byjord(x,d))+(.012 if j < 14 else -.09))
    grid_mesh('Shore turf',56,15,lambda i,j: kolle(-i,j),'Gress')
    bånd('Road bed',kurve([(tårn[0]+2.28*cos(a),tårn[1]+2.2*sin(a)) for a in (2.*pi*i/18 for i in range(18))],2,True)+[(tårn[0]+2.28,tårn[1])],.62,'Grus',.03,2,.3)
    f = Frame('Valberget')
    trapp = kurve([(.9,-4.35),(.7,-3.5),(.25,-2.7),(.1,-1.75)],4)
    n = 17
    for i in range(n):                      # stone steps through the gap in the houses
        t = i/(n-1)*(len(trapp)-1)
        k = min(len(trapp)-2,int(t))
        x, d = (trapp[k][m]+(trapp[k+1][m]-trapp[k][m])*(t-k) for m in (0,1))
        z = max(valberg(x,d),byjord(x,d))
        g = f.child(x,d,z,degrees(atan2(trapp[k+1][1]-trapp[k][1],trapp[k+1][0]-trapp[k][0]))-90.)
        g.box(0.,0.,-.06+.005*(i%2),.82-.006*(i%2),.26,.2,'Granitt')
        if i%4 == 0:
            for s in (-1,1):
                g.tube((s*.44,0.,0.),(s*.44,0.,.42),.014,'Jern',n=4)
    for s in (-1,1):
        rail = []
        for i in range(0,n,4):
            t = i/(n-1)*(len(trapp)-1)
            k = min(len(trapp)-2,int(t))
            x, d = (trapp[k][m]+(trapp[k+1][m]-trapp[k][m])*(t-k) for m in (0,1))
            v = atan2(trapp[k+1][1]-trapp[k][1],trapp[k+1][0]-trapp[k][0])-pi/2
            rail.append((x+s*.44*cos(v),d+s*.44*sin(v),max(valberg(x,d),byjord(x,d))+.42))
        f.line(rail,.016,'Jern',4)
    stein = Frame('Valberget • fjell')
    for _ in range(46):                     # outcrops of rock in the front
        a, r = rng.uniform(pi*1.04,pi*1.96), rng.uniform(3.2,5.2)
        x, d = tårn[0]+r*cos(a), tårn[1]+.8*r*sin(a)
        if abs(x-.5) < .8:
            continue
        s = rng.uniform(.16,.42)
        stein.lump(x,d,valberg(x,d)-.02,1.3*s,s,.8*s,'Fjell',rng,n=7)
    for _ in range(64):
        a, r = rng.uniform(0.,2.*pi), rng.uniform(2.75,5.4)
        x, d = tårn[0]+r*cos(a), tårn[1]+(.8 if sin(a) < 0 else 1.05)*r*sin(a)
        if abs(x-.45) < .75 and d < 0.:
            continue
        s = rng.uniform(.2,.36)
        busk(x,d,s,rng,rng.choice((None,None,None,'Rose hvit','Rose rosa')),1.25*s,valberg(x,d),'Crown clusters • Valberget',tone=rng.choice((2,3,3,4)))
    for x,d,h,slag in ((-3.2,.6,1.9,'Lauv'),(-4.1,-1.,1.6,'Bjørk'),(-2.4,3.2,2.2,'Lauv'),(3.1,1.2,2.1,'Lauv'),(4.2,-.4,1.8,'Bjørk'),(2.3,3.6,2.4,'Lauv'),(4.7,2.2,2.1,'Kobberbøk'),(-.6,4.3,2.4,'Lauv')):
        x, d = tårn[0]+x, tårn[1]+d
        lauvtre(x,d,h,.36*h,rng,slag,10,'Crown clusters • Valberget',max(valberg(x,d),byjord(x,d)),fot=.26,tett=True)
    for a in (200.,252.,318.):
        benk(f.child(tårn[0]+2.75*cos(radians(a)),tårn[1]+2.6*sin(radians(a)),valberg(tårn[0]+2.75*cos(radians(a)),tårn[1]+2.6*sin(radians(a)))+.03,a+90.),.62)
    for a,watt in ((215.,4.),(300.,4.),(20.,0.),(150.,0.)):
        x, d = tårn[0]+2.72*cos(radians(a)), tårn[1]+2.6*sin(radians(a))
        lykt(x,d,1.,watt,valberg(x,d))


# --- The quays and the town across the harbour -----------------------------------------------------

def kaimur(points, navn='Kaimur', topp=0., bunn=-1.2, lapp='Granitt'):
    """A quay wall of dressed stone with its coping, along points that have the water on their right."""
    f = Frame(navn)
    for nr,((a,b),(p,q)) in enumerate(zip(points,points[1:])):
        m = hypot(p-a,q-b)
        g = f.child(a,b,0.,degrees(atan2(q-b,p-a)))
        g.face([(0.,0.,bunn),(m,0.,bunn),(m,0.,topp-.1),(0.,0.,topp-.1)],'Kaistein')
        n = max(1,round(m/.8))
        for i in range(n):
            g.box(m*(i+.5)/n,.1,topp-.03+.005*(nr%2),m/n-.015,.34,.15,lapp)
        for i in range(max(1,round(m/2.2))):          # fenders
            g.box(m*(i+.5)/max(1,round(m/2.2)),-.045,topp-.36,.09,.09,.62,'Tjære')


def byland():
    """The ground of the town from the tip at the harbour mouth to the hills on the right, and its shores."""
    xs = [odde+.35*i for i in range(65)]+[9.4+.28*i for i in range(16)]+[14.+1.15*i for i in range(33)]

    def flaten(i, j):
        x = xs[i]
        a, b = forkant(x)-(.0 if x < torgkai[0] else .05), bakkant(x)
        d = a+(b-a)*j/46.
        return xyz(x,d,byjord(x,d)-(.02 if j == 0 and x >= torgkai[0] else 0.))
    grid_mesh('Road bed',len(xs)-1,46,flaten,'Heller')

    def lier(i, j):                         # the green slopes of the hills
        x = xs[i]
        b = bakkant(x)-.05
        a = min(b-.05,max(7.4+.6*sin(.7*x),19.-1.4*max(0.,x-6.)))
        d = a+(b-a)*j/40.
        return xyz(x,d,byjord(x,d)+(.025 if 0 < j < 40 else -.03))
    grid_mesh('Bank',len(xs)-1,40,lier,'Gress mørk')
    linje = []
    for (a,b),(p,q) in zip(nordkyst,nordkyst[1:]):
        n = max(1,round(hypot(p-a,q-b)/.7))
        linje += [(a+(p-a)*i/n,b+(q-b)*i/n) for i in range(n)]
    linje.append(nordkyst[-1])

    def strand(i, j):
        x, d = linje[i]
        (a,b), (p,q) = linje[max(0,i-2)], linje[min(len(linje)-1,i+2)]
        m = max(1e-6,hypot(p-a,q-b))
        u, v = -(q-b)/m, (p-a)/m             # away from the land
        o = (-.12,.18,.55,1.05)[j]*mål(d)
        fall = (-.012,.12,.42,1.)[j]*mål(d)
        return xyz(x+o*u,d+o*v,byjord(x,d)-fall+.05*sin(3.1*i+2.*j)*mål(d)*(j in (1,2)))
    grid_mesh('Shore',len(linje)-1,3,strand,'Fjære')


def sjøhus(s, b, l, e, r, etg, vegg, tak, rng, markise=None, t=1.75, heis=True):
    """A gabled warehouse on Skagenkaien with a hoist under the ridge and a tavern or a shop on the quay."""
    f = på_våg('Skagenkaien',s,t+l*.5,.04,rng.uniform(-.6,.6))
    f.box(0.,0.,-.25,b+.03,l+.03,.6,'Grunnmur')
    h = e/etg
    for i,(g,n,sett) in enumerate(sider(f,b,l)):
        spiss = i%2 == 0
        g.face([(-n*.5,0.,0.),(n*.5,0.,0.),(n*.5,0.,e)]+([(0.,0.,e+r)] if spiss else [])+[(-n*.5,0.,e)],vegg)
        if not sett or i == 2:
            continue
        for k in (-1,1):
            g.box(k*(n*.5-.03),-.012,e*.5,.07,.04,e,'Karm')
        m = (3 if n < 2.3 else 4) if i == 0 else max(2,round(n/.75))
        for j in range(1 if i == 0 else 0,etg):
            for k in range(m):
                u = (k-(m-1)*.5)*(n-.2)/m
                if i == 0 and heis and m == 3 and k == 1:
                    tavle(g,u,-.014,(j+.46)*h,.44,.6*h,'Treverk')         # loading doors above each other
                    g.box(u,-.024,(j+.46)*h,.03,.02,.6*h,'Karm')
                else:
                    vindu(g,u,(j+.53)*h,min(.32,.56*n/m),.5*h,rng,varm=True,fin=2 if i == 0 else 1)
        if i:
            continue
        g.box(0.,-.02,.8*h,n-.1,.05,.09,'Karm')                     # the shop front
        for k in range(3):
            u = (k-1)*(n-.2)/3
            if k == 1:
                tavle(g,u,-.02,.37*h,.36,.72*h,rng.choice(('Grønn lakk','Mørkerød lakk','Blå lakk','Ferniss')))
                tavle(g,u,-.03,.47*h,.24,.36*h,rute(rng,True))
            else:
                g.box(u,-.015,.41*h,(n-.2)/3-.1,.03,.64*h,'Karm')
                for q in (-1,1):
                    w = ((n-.2)/3-.16)*.5
                    tavle(g,u+q*(w*.5+.01),-.034,.43*h,w-.01,.54*h,ruter[rng.choice((3,4,5,5))])
        if markise:
            for k in range(7):
                u0, u1 = (k/7-.5)*(n-.2), ((k+1)/7-.5)*(n-.2)
                plate(g,[(u0,-.62,.72*h),(u1,-.62,.72*h),(u1,-.05,.93*h),(u0,-.05,.93*h)],.018,markise if k%2 == 0 else 'Hvit lakk')
        vindu(g,0.,e+.3*r,.3,.36*r,rng,varm=True)
        if n > 2.05:
            for q in (-1,1):
                vindu(g,q*.27*n,e+.18*r,.2,.24*r,rng,fin=1,varm=True)
        if heis:
            g.box(0.,-.16,e+.76*r,.07,.42,.07,'Treverk')
            g.tube((0.,-.33,e+.74*r),(0.,-.33,e+.5*r),.008,'Jern',n=3)
    taktekke(f,b,l,e,r,tak,True,2)
    pipe(f,.14*b,.1*l,e+.6*r,.4*r+.32,'Murstein')
    ta(*våg(s,t+l*.5),.5*hypot(b,l))


def skagen(rng):
    """The coloured wooden houses along the harbour, open in one place below the tower."""
    s = -13.3
    for b,l,e,r,etg,vegg,tak,markise in (
            (2.3,2.7,1.9,1.25,2,'Bord rød','Tegl 1','Gul lakk'),(2.1,2.6,2.35,1.2,3,'Hvit 0','Tegl 0','Blå lakk'),(2.4,2.8,1.85,1.3,2,'Bord oker','Tegl svart',None),
            (2.,2.5,2.4,1.15,3,'Bord blå','Tegl 2','Rød lakk'),(2.3,2.7,1.95,1.25,2,'Hvit 3','Tegl 3','Grønn lakk'),(2.05,2.4,1.7,1.15,2,'Bord grønn','Tegl 1','Oransje lakk')):
        sjøhus(s+b*.5,b,l,e,r,etg,vegg,tak,rng,markise)
        s += b+.07
    s = 1.95
    for b,l,e,r,etg,vegg,tak,markise in ((2.15,2.5,1.95,1.2,2,'Bord gul','Tegl 0','Blå lakk'),(2.1,2.6,1.8,1.2,2,'Bord rød','Tegl svart','Hvit lakk')):
        sjøhus(s+b*.5,b,l,e,r,etg,vegg,tak,rng,markise)
        s += b+.07


def kailiv(rng):
    """Tables under parasols, lamps, flowers and people on the harbour street."""
    f = Frame('Skagenkaien • kafeer')
    i = 0
    for s in [-12.6+1.02*k for k in range(13)]+[2.2,3.2,4.2,5.2]:
        t = 1.02+rng.uniform(-.06,.06)
        x, d = våg(s,t)
        g = f.child(x,d,.0,rng.uniform(0.,90.))
        drei(g,[(.0,.09),(.03,.09)],'Jern',7)
        g.tube((0.,0.,0.),(0.,0.,.27),.014,'Jern',n=4)
        drei(g,[(.26,.17),(.285,.17)],'Hvit lakk',9)
        for a in (0.,2.1,4.2):
            q = g.child(.29*cos(a),.29*sin(a),0.,degrees(a))
            q.box(0.,0.,.1,.12,.12,.2,rng.choice(('Treverk','Rød lakk','Blå lakk')))
            if rng.random() < .55:
                menneske(q.child(0.,0.,.0),rng,.4)
        if i%3 != 1:
            tone = ('Gul lakk','Hvit lakk','Rød lakk','Hvit lakk','Blå lakk')[i%5]
            g.tube((0.,0.,.27),(0.,0.,.78),.012,'Karm',n=4)
            drei(g,[(.62,.46),(.65,.46),(.83,.02)],tone,8)
        i += 1
    for k in range(7):
        s = -12.6+3.*k
        x, d = våg(s,.42)
        if s < 6.:
            lykt(x,d,1.3,9.,0.)
    for k in range(11):
        x, d = våg(-13.+1.75*k,.3)
        g = Frame('Pullerter',x,d,0.)
        drei(g,[(0.,.07),(.14,.05),(.16,.085),(.21,.085)],'Jern',8)
    folk('Folk på Skagenkaien',[(*våg(-12.9+.95*k+rng.uniform(-.3,.3),rng.uniform(.5,.8)),0.,rng.choice((1,2,2,3))) for k in range(19)],rng,.44)


def bygård(f, b, l, etg, vegg, tak, rng, h=.66, k=1., butikk=True):
    """A plastered town house with a cornice and a low hipped roof."""
    e = etg*h
    f.box(0.,0.,-.2,b+.05,l+.05,.5,'Granitt mørk')
    for i,(g,n,sett) in enumerate(sider(f,b,l)):
        g.face([(-n*.5,0.,0.),(n*.5,0.,0.),(n*.5,0.,e),(-n*.5,0.,e)],vegg)
        if not sett or i == 2:
            continue
        m = max(2,round(n/(.56*k)))
        for j in range(etg):
            for q in range(m):
                u = (q-(m-1)*.5)*(n-.14)/m
                if j == 0 and butikk:
                    tavle(g,u,-.012,.45*h,(n-.14)/m-.08,.68*h,'Karm')
                    tavle(g,u,-.024,.45*h,(n-.14)/m-.14,.6*h,ruter[rng.choice((1,3,4,5))])
                else:
                    vindu(g,u,(j+.52)*h,.27*k,.58*h,rng,fin=1,varm=True)
        g.box(0.,-.03,h*.93,n+.06,.08,.05,'Karm')
        g.box(0.,-.05,e+.0,n+.1,.13,.09,'Karm')
    p, q, t = .5*b+.1, .5*l+.1, .5*min(b,l)*.85
    a, c = max(.03,p-.8*q), max(.03,q-.8*p)
    z = e+.045
    if b >= l:
        topp = [(-a,0.,z+t),(a,0.,z+t)]
        flater_ = ([(-p,-q,z),(p,-q,z),topp[1],topp[0]],[(p,-q,z),(p,q,z),topp[1]],[(p,q,z),(-p,q,z),topp[0],topp[1]],[(-p,q,z),(-p,-q,z),topp[0]])
    else:
        topp = [(0.,-c,z+t),(0.,c,z+t)]
        flater_ = ([(-p,-q,z),(p,-q,z),topp[0]],[(p,-q,z),(p,q,z),topp[1],topp[0]],[(p,q,z),(-p,q,z),topp[1]],[(-p,q,z),(-p,-q,z),topp[0],topp[1]])
    for w in flater_:
        f.face(w,tak)
    pipe(f,.2*b,0.,e+.5*t,.6*t+.2,'Murstein',k)


def byrekker(rng):
    """Wooden and plastered houses in the streets behind the harbour, with the coloured lane north of the tower."""
    farger = ('Bord rosa','Bord turkis','Bord gul','Bord oransje','Bord blå','Bord grønn','Bord rød','Hvit 0')
    i = 0
    for t,s0,s1,farget in ((6.6,-13.,-10.9,True),(10.9,4.2,7.6,True),(13.6,2.4,9.4,False),(16.2,-1.4,10.,True),(18.9,-.8,10.4,False)):
        s = s0
        while s < s1:
            b = rng.uniform(1.8,2.5)
            x, d = våg(s+b*.5,t)
            k = mål(d)
            l = rng.uniform(1.8,2.2)
            if d < bakkant(x)-1.1 and ledig(x,d,.8) and hypot(x-tårn[0],(d-tårn[1])/1.05) > 5.6:
                gavl = rng.random() < .4
                vegg = farger[i%len(farger)] if farget else rng.choice(('Hvit 0','Hvit 1','Hvit 2','Hvit 3','Bord gul','Bord rød','Hvit 0','Bord grå','Bord oker'))
                etg = rng.choice((1,1,2)) if t < 14. else 1
                k *= .92
                hus(x,d,skrå+rng.uniform(-3.,3.),b*k,l*k,(.98+.62*(etg-1))*k,.86*k*rng.uniform(.9,1.1),rng,gavl=gavl,kvister=0 if gavl else rng.choice((0,1,2)),vegg=vegg,
                    tak=rng.choice(tegl+['Tegl svart','Skifer']),etg=etg,fin=1,navn='Sentrum',inngang=False)
                ta(x,d,.5*b)
                i += 1
            s += b+rng.uniform(.08,.5)


def høyreby(rng):
    """The streets around the square on the right: plastered houses of three storeys and wooden ones between them."""
    for x,d,turn,b,l,etg,vegg,tak in (
            (13.6,-13.4,17.,3.2,2.4,3,'Puss krem','Skifer'),(17.2,-12.4,17.,3.,2.4,2,'Puss rosa','Tegl 1'),(20.6,-11.4,17.,3.2,2.4,3,'Puss hvit','Skifer lys'),
            (24.,-10.4,17.,3.,2.4,3,'Puss gul','Tegl 3'),(14.6,-9.2,17.,2.6,2.,3,'Puss hvit','Tegl 0'),(17.6,-8.4,17.,2.8,2.,3,'Puss gul','Skifer'),
            (20.8,-7.2,17.,3.,2.2,2,'Puss grå','Tegl 2'),(24.2,-6.2,17.,3.,2.2,3,'Puss krem','Skifer')):
        bygård(Frame('Sentrum',x,d,byjord(x,d)+.02,turn),b,l,etg,vegg,tak,rng)
        ta(x,d,.5*hypot(b,l))
    f = Frame('Biler')
    for x,d,turn,tone in ((14.4,-11.2,17.,'Rød lakk'),(16.4,-10.5,197.,'Hvit lakk'),(19.2,-9.7,17.,'Blå lakk'),(21.8,-8.9,197.,'Svart lakk'),(12.4,-3.6,60.,'Hvit lakk'),(14.6,-6.4,17.,'Gul lakk'),
                          (17.8,-5.6,197.,'Lyseblå lakk'),(21.4,-4.4,17.,'Hvit lakk'),(13.2,-15.6,17.,'Svart lakk'),(18.6,-14.1,197.,'Rød lakk')):
        bil(f.child(x,d,byjord(x,d)+.01,turn),tone,1.05)
    for x,d in ((13.4,-5.6),(15.8,-4.9),(18.4,-4.1),(20.8,-3.4),(23.2,-2.7),(12.,-15.9),(15.4,-15.),(22.4,-13.)):
        lauvtre(x,d,1.7,.6,rng,'Lauv',7,'Crown clusters • Byparken',byjord(x,d))
        ta(x,d,.7)


# --- The cathedral, the square and the lake ----------------------------------------------------------

dom = 8.7, -1.7


def domkirken():
    """The cathedral from the north-west: the plain gable of the nave in front, the choir with its two towers at the far, eastern end."""
    f = skaler(Frame('Domkirken',*dom,byjord(*dom)-.02,128.),1.3)       # local x runs east along the nave. The side at +d is the north and shows
    f.box(-.2,0.,-.45,6.3,2.9,.9,'Granitt')
    f.box(-3.5,0.,-.446,.62,1.56,.9,'Granitt')
    for i in range(3):                       # steps up to the porch
        f.box(-3.88-.15*i,0.,-.33-.1*i,.17,1.2+.12*i,.56,'Granitt')

    def skip(x0, x1, w, e, r, tak, mur='Kirkestein'):
        """Walls and roof of one vessel between two gables."""
        n = x1-x0
        for x,turn in ((x0,-90.),(x1,90.)):
            f.child(x,0.,0.,turn).face([(-w*.5,0.,.02),(w*.5,0.,.02),(w*.5,0.,e),(0.,0.,e+r),(-w*.5,0.,e)],mur)
        for s in (-1,1):
            f.child(.5*(x0+x1),s*w*.5,0.,0. if s < 0 else 180.).face([(-n*.5,0.,.02),(n*.5,0.,.02),(n*.5,0.,e),(-n*.5,0.,e)],mur)
        g = f.child(x0,0.,0.,-90.)
        saltak(g,w,e,r,-.06,n+.02,tak,.07,.05)
        g.tube((0.,-.06,e+r+.05),(0.,n,e+r+.05),.035,tak,n=5)

    skip(-3.05,.55,1.62,1.72,1.02,'Kirketak')
    for s in (-1,1):                         # aisles under lean-to roofs
        q = f.child(-1.22,s*1.32,0.,0. if s < 0 else 180.)
        q.face([(-1.73,0.,.02),(1.73,0.,.02),(1.73,0.,1.05),(-1.73,0.,1.05)],'Kirkestein')
        plate(q,[(-1.8,-.07,1.02),(1.8,-.07,1.02),(1.8,.55,1.5),(-1.8,.55,1.5)],.05,'Kirketak')
        for k in (-1,1):
            loop = [(k*1.73,0.,.02),(k*1.73,.52,.02),(k*1.73,.52,1.46),(k*1.73,0.,1.05)]
            q.face(loop if k > 0 else loop[::-1],'Kirkestein')
    q, g = f.child(-1.22,1.32,0.,180.), f.child(-1.22,.81,0.,180.)
    for i in range(5):                       # round-arched windows of the nave between flat strips of wall
        u = (i-2)*.66
        utsnitt(q,bue(u,.4,.26,.46),-.012,'Kirkestein lys')
        utsnitt(q,bue(u,.44,.16,.37),-.024,'Kirkerute')
        utsnitt(g,bue(u,1.5,.12,.19),-.012,'Kirkerute')
    for i in range(6):
        q.box((i-2.5)*.66,-.04,.5,.1,.1,.95,'Kirkestein lys')
    # The choir: high windows with pointed arches between stepped buttresses.
    skip(.55,2.75,1.7,1.78,1.06,'Kirketak')
    q = f.child(1.5,.85,0.,180.)
    for i in range(3):
        u = (i-1)*.56
        utsnitt(q,spissbue(u,.46,.34,1.12),-.012,'Kirkestein lys')
        utsnitt(q,spissbue(u,.52,.24,1.),-.024,'Kirkerute')
        q.box(u+.013,-.03,.92,.02,.014,.8,'Kirkestein lys')
    for i in range(4):
        u = (i-1.5)*.56
        q.box(u,-.11,.62,.14,.24,1.24,'Kirkestein lys')
        q.box(u,-.06,1.32,.12,.14,.24,'Kirkestein lys')
    for s in (-1,1):                         # the twin towers beside the choir gable
        g = f.child(2.62,s*.98,0.,0.)
        drei(g,[(0.,.47),(1.9,.45),(1.94,.5),(2.,.5),(2.,.44),(2.62,.43),(2.66,.49),(2.74,.49)],'Kirkestein',4,fase=pi/4)
        drei(g,[(2.74,.5),(3.62,.02)],'Kobber',4,fase=pi/4)
        g.lump(0.,0.,3.64,.035,.035,.05,'Messing',n=5,bands=2)
        for turn in (0.,90.,180.,-90.):
            q = g.child(0.,0.,0.,turn)
            if vendt(q):
                utsnitt(q,spissbue(0.,2.08,.22,.46),-.325,'Kirkeskygge')
                q.box(.012,-.33,2.3,.02,.02,.42,'Kirkestein lys')
                utsnitt(q,spissbue(0.,1.02,.13,.46),-.345,'Kirkerute')
    skip(-3.62,-3.05,1.3,.72,.42,'Kirketak')   # a low porch in front of the plain west gable
    g = f.child(-3.62,0.,0.,-90.)
    utsnitt(g,spissbue(0.,.02,.5,.86),-.012,'Kirkestein lys')
    utsnitt(g,spissbue(0.,.02,.34,.72),-.024,'Ferniss')
    g = f.child(-3.05,0.,0.,-90.)
    for u,h in ((-.26,.5),(0.,.64),(.26,.5)):
        utsnitt(g,bue(u,1.32,.17,h+.06),-.012,'Kirkestein lys')
        utsnitt(g,bue(u,1.36,.1,h-.02),-.024,'Kirkerute')
    for at,til,watt in (((-1.4,3.,.2),(-1.2,.9,1.1),95.),((2.2,3.1,.2),(2.4,.9,2.1),110.),((-5.3,1.,.2),(-3.,0.,1.5),60.)):
        f.light('Domkirken • lys',at,watt,.3,'ffd9a8',toward=til)
    for x in (-3.,-1.,1.,2.8):
        ta(*lokalt(f.p(x,0.,0.))[:2],1.9)


surface('Kirkerute','4b5564',.25,.15,('2c333f',(5.,5.,2.),.001))
lys_etter_klokka('Kirkerute','ffbe72',1.1,(.25,.01,.2,.9,1.))
flate('Kirkeskygge','4a4846','333231',.9)
flate('Kirketak','808a93','5f6870',.7,(1.2,1.2,1.2),.006)
surface('Bronse','6d5a41',.45,.3,('4d3e2d',(2.,2.,2.),.006))

vatn = 17.6, 4.4, 3.7, 2.7                  # Breiavatnet: x, d and its half axes


def breiavatnet(rng):
    """The small lake beside the cathedral, with its fountain, a path under trees and swans."""
    x0, d0, a, b = vatn
    n = 44
    vinkel = [2*pi*i/n for i in range(n)]
    form = [(1.+.07*sin(2*v+.6),1.+.06*cos(3*v)) for v in vinkel]
    høy = max(byjord(x0+k*a*p*cos(v),d0+k*b*q*sin(v)) for v,(p,q) in zip(vinkel,form) for k in (.5,1.))+.12

    def ring(o, z):
        return [(x0+(a+o)*p*cos(v),d0+(b+o)*q*sin(v),z) for v,(p,q) in zip(vinkel,form)]
    kanter = [ring(.0,høy-.12),ring(.2,høy+.03),ring(1.,høy+.04),ring(2.2,0.)]
    kanter[3] = [(x,d,byjord(x,d)-.04) for x,d,_ in kanter[3]]
    grid_mesh('Shore turf',n,3,lambda i,j: xyz(*kanter[j][-i%n]),'Gress')
    sti = [(x,d) for x,d,_ in ring(.62,0.)]
    bånd('Road bed',sti+sti[:1],.5,'Grus',.02,2,.6,lambda x,d: høy+.035)
    mesh('Breiavatnet',[xyz(x0,d0,høy-.09)]+[xyz(x,d,høy-.09) for x,d,_ in ring(.05,0.)],[(0,1+i,1+(i+1)%n) for i in range(n)],'Fjord')
    f = Frame('Fontenen',x0,d0,høy-.09)
    drei(f,[(-.1,.3),(.07,.3)],'Granitt',10)
    drei(f,[(0.,.05),(1.2,.035),(1.75,.012)],'Skum',6)
    for i in range(12):
        v = 2*pi*i/12
        f.line([(0.,0.,1.72),(.16*cos(v),.16*sin(v),1.55),(.34*cos(v),.34*sin(v),.9),(.42*cos(v),.42*sin(v),.02)],.016,'Skum',3)
    f.light('Fontenen',(0.,-.8,.5),9.,.2,'d8ecff')
    for i in range(16):                      # trees along the path
        v = 2*pi*i/16+.2
        x, d = x0+(a+1.4)*cos(v), d0+(b+1.4)*sin(v)
        if sin(v) < -.2 and abs(cos(v)) < .8:
            continue                         # leave the water open towards us
        lauvtre(x,d,rng.uniform(1.8,2.3),.78,rng,'Lauv',9,'Crown clusters • Byparken',høy-.05)
    g = Frame('Byparken')
    for i in range(6):
        v = rng.uniform(0.,6.28)
        q = g.child(x0+.62*a*cos(v),d0+.62*b*sin(v),høy-.08,rng.uniform(0.,360.))
        q.lump(0.,0.,.05,.13,.07,.07,'Hvit lakk',n=6)
        q.line([(.1,0.,.06),(.13,0.,.17),(.18,0.,.17)],.018,'Hvit lakk',4)
    for i in range(6):
        v = -2.6+.35*i
        benk(g.child(x0+(a+.95)*cos(v),d0+(b+.95)*sin(v),høy+.05,degrees(v)+90.),.5)
    for o in (-2.4,0.,2.4):
        ta(x0+o,d0,3.9)


def bod(f, tone, rng, w=1.15, l=.85):
    """A market stall under striped canvas."""
    for u in (-1,1):
        for v in (-1,1):
            f.tube((u*.46*w,v*.44*l,0.),(u*.46*w,v*.44*l,.72),.016,'Karm',n=4)
    f.box(0.,-.1*l,.26,.9*w,.5*l,.05,'Treverk')
    f.box(0.,-.1*l,.12,.86*w,.44*l,.22,'Hvit lakk')
    for i in range(9):
        f.lump(rng.uniform(-.4,.4)*w,-.1*l+rng.uniform(-.18,.18)*l,.32,.055,.055,.05,rng.choice(('Rose rød','Rose gul','Grønn lakk','Oransje lakk','Rose rosa','Lavendel','Hvit lakk')),n=5,bands=2)
    m = 6
    for i in range(m):
        a, b = ((i+j)/m-.5 for j in (0,1))
        for s in (-1,1):
            p = [(a*w*1.08,s*.54*l,.68),(b*w*1.08,s*.54*l,.68),(b*w*1.08,0.,.95),(a*w*1.08,0.,.95)]
            plate(f,p if s < 0 else p[::-1],.016,tone if i%2 == 0 else 'Hvit lakk')


def torget(rng):
    """The market square at the inner end of the harbour."""
    f = Frame('Torget')
    for i,(x,d) in enumerate(((9.7,-13.4),(9.9,-11.4),(9.3,-9.4),(11.4,-12.9),(11.6,-10.7),(10.9,-8.6),(8.7,-7.3),(12.9,-10.4))):
        bod(f.child(x,d,byjord(x,d)+.01,skrå-90.+rng.uniform(-4.,4.)),('Rød lakk','Blå lakk','Gul lakk','Grønn lakk')[i%4],rng)
        ta(x,d,.7)
    x, d = 8.,-5.6                         # a figure in bronze on a plinth
    g = f.child(x,d,byjord(x,d),-70.)
    drei(g,[(0.,.36),(.12,.36),(.12,.26),(.62,.22),(.68,.26)],'Granitt',8)
    drei(g,[(.68,.1),(.9,.082),(1.06,.105),(1.13,.05)],'Bronse',8)
    g.lump(0.,0.,1.19,.05,.055,.06,'Bronse',n=7)
    drei(g,[(1.215,.078),(1.23,.078),(1.235,.048),(1.32,.044)],'Bronse',8)
    ta(x,d,.5)
    steder = []
    for _ in range(90):
        x, d = rng.uniform(7.,13.2), rng.uniform(-14.6,-2.6)
        if ledig(x,d,.05) and d > forkant(x)+.6:
            steder.append((x,d,byjord(x,d),rng.choice((1,1,2,2,3))))
    folk('Folk på Torget',steder[:34],rng,.44)
    for x,d,watt in ((7.6,-9.2,8.),(8.2,-12.4,8.),(10.6,-14.9,8.),(13.6,-7.2,8.),(6.6,-3.4,7.)):
        lykt(x,d,1.3,watt,byjord(x,d))


# --- Ships and boats ------------------------------------------------------------------------------

def halvbredde(t, b, hekk=.7):
    """Half the beam at t, from 0 at the stern to 1 at the stem."""
    if t < .42:
        return b/2*(hekk+(1-hekk)*sin(min(1.,t/.42)*pi/2))
    return b/2*max(.015,cos(((t-.42)/.58)**1.7*pi/2))


def skrog(f, l, b, h, under, side, stripe, rekke, *, hekk=.7, spring=.3, baug=.06, n=11, smal=False):
    """Lofted hull afloat at z = 0 with the bow at +x. The deck lies at .8 h."""
    høyder = ((.94,.09),(1.,.5),(1.02,.8)) if not smal else ((.945,.09),(1.01,.74),(1.02,.8))
    last = None
    for i in range(n+1):
        t = i/n
        w = halvbredde(t,b,hekk)
        top = h*(1+spring*((t-.42)/.58)**2*(1. if t > .42 else .45))
        spiss = baug*l*max(0.,(t-.7)/.3)**2
        half = [(0.,-.38*h),(.62*w,-.3*h),(.92*w,-.02*h),*((k*w,z*top) for k,z in høyder),(1.02*w,top),(.93*w,top),(.92*w,.8*top)]
        row = [[((t-.5)*l+spiss*max(0.,z/top),s*y,z) for y,z in half] for s in (-1,1)]
        if last:
            for k,(p,q) in enumerate(zip(last,row)):
                for j,m in enumerate((under,under,under,side,stripe,side,rekke,rekke)):
                    face = [p[j],q[j],q[j+1],p[j+1]]
                    f.face(face if k == 0 else face[::-1],m)
            f.face([last[0][8],row[0][8],row[1][8],last[1][8]],'Dekk')
        else:
            f.face([*row[0][:7],*row[1][:7][::-1]],side)
        last = row


def ruterad(f, x0, x1, n, b, z, w, h, lys):
    """The same row of panes along both sides of a cabin of width b."""
    for s in (1,-1):
        a = f.child(turn=0. if s > 0 else 180.)
        for k in range(n):
            tavle(a,s*(x0+(x1-x0)*k/max(1,n-1)),-b/2-.006,z,w,h,lys if isinstance(lys,str) else lys[k%len(lys)])


def gaffelseil(f, m, bom, z0, z1, gaffel, z2, mat, vatsa=.18, n=6):
    """A gaff sail between a mast at m, a boom and a gaff, both running aft."""
    rows = []
    for j in range(n+1):
        t = j/n
        row = []
        for i in range(n+1):
            u = i/n
            luff, leech = (m,z0+(z1-z0)*t), (m-bom+(bom-gaffel)*t,z0+.06+(z2-z0-.06)*t)
            x, z = luff[0]+(leech[0]-luff[0])*u, luff[1]+(leech[1]-luff[1])*u
            row.append((x-.05,vatsa*sin(pi*min(1.,.2+.8*u)*.9)*sin(pi*(.15+.75*t)),z))
        rows.append(row)
    for a,b in zip(rows,rows[1:]):
        for i in range(n):
            f.face([a[i+1],a[i],b[i],b[i+1]],mat)


def galeas(f, l):
    """A wooden ketch, dark hull with a white rail. Her tanned sails hang out to dry."""
    b, h = .27*l, .135*l
    skrog(f,l,b,h,'Mørkerød lakk','Tjære','Hvit lakk','Ferniss',hekk=.62,spring=.5,baug=.07,n=16,smal=True)
    d = .8*h
    f.box(-.3*l,0.,d+.05*l,.16*l,.15*l,.09*l,'Hvit lakk')
    f.box(-.3*l,0.,d+.1*l,.19*l,.18*l,.014*l,'Grønn lakk')
    ruterad(f,-.35*l,-.25*l,3,.15*l,d+.06*l,.026*l,.036*l,('Rute 5','Rute 4','Rute 5'))
    f.box(-.02*l,0.,d+.02*l,.14*l,.13*l,.045*l,'Ferniss')
    f.box(.26*l,0.,d+.028*l,.05*l,.05*l,.055*l,'Treverk')
    f.child(-.13*l,.07*l,d+.03*l,4.).lump(0.,0.,.01*l,.075*l,.022*l,.02*l,'Hvit lakk',n=6)
    for m,h_,bom in ((.13,.98,.3),(-.21,.76,.25)):
        f.tube((m*l,0.,.5*h),(m*l,0.,.72*h_*l),.0125*l,'Ferniss',.01*l,n=8)
        f.tube(((m+.004)*l,0.,.69*h_*l),((m+.004)*l,0.,h_*l),.008*l,'Ferniss',.004*l,n=6)
        f.box(m*l,0.,.715*h_*l,.035*l,.05*l,.012*l,'Hvit lakk')
        f.lump(m*l,0.,h_*l,.008*l,.008*l,.008*l,'Messing',n=5,bands=2)
        z0, z1, z2 = .25*l, .62*h_*l, .8*h_*l
        f.tube((m*l,0.,z0-.012*l),((m-bom)*l,0.,z0+.004*l),.009*l,'Ferniss',.006*l,n=6)
        f.tube((m*l,0.,z1),((m-.72*bom)*l,0.,z2),.007*l,'Ferniss',.005*l,n=6)
        gaffelseil(f,m*l,.96*bom*l,z0,z1,.7*bom*l,z2,'Barkeseil',.035*l)
        for s in (-1,1):
            for o in (-.045,-.012,.02):
                f.tube(((m+o)*l,s*.49*b,h),(m*l,s*.004*l,.71*h_*l),.0021*l,'Tau',n=3)
            for q in range(1,6):
                t = q/8
                f.tube(((m-.045*(1.-t))*l,s*.49*b*(1.-t),h+(.71*h_*l-h)*t),((m+.02*(1.-t))*l,s*.49*b*(1.-t),h+(.71*h_*l-h)*t),.0016*l,'Tau',n=3)
        f.tube(((m)*l,0.,h_*l*.97),((m-.72*bom)*l,0.,z2),.0018*l,'Tau',n=3)
    f.tube((.44*l,0.,1.3*h),(.68*l,0.,1.75*h),.011*l,'Ferniss',.006*l,n=6)
    for a,b_ in (((.67,1.74*h/l),(.13,.95)),((.6,1.6*h/l),(.13,.72)),((.47,1.36*h/l),(.13,.7)),((.13,.95),(-.21,.73))):
        f.tube((a[0]*l,0.,a[1]*l),(b_[0]*l,0.,b_[1]*l),.0021*l,'Tau',n=3)
    f.tube((.6*l,0.,.255*l),(.24*l,0.,.545*l),.0065*l,'Barkeseil',.004*l,n=6)          # the jib, furled along its stay
    flagg(f.child(-.5*l,0.,.2*l),.14*l,'Flagg • skip',-12.)
    f.tube((-.5*l,0.,.13*l),(-.5*l,0.,.235*l),.004*l,'Karm',n=4)
    f.light('Skipslys',(-.02*l,-.2*l,.3*l),5.,.15,'ffd09a')


def dampskip(f, l, røyk=True):
    """A coastal steamer of a hundred years ago: black hull, white deckhouses, one tall funnel."""
    b, h = .215*l, .115*l
    skrog(f,l,b,h,'Rød lakk','Svart lakk','Hvit lakk','Hvit lakk',hekk=.6,spring=.42,baug=.03,n=16,smal=True)
    d = .8*h
    f.box(-.1*l,0.,d+.05*l,.46*l,.155*l,.085*l,'Hvit lakk')
    ruterad(f,-.3*l,.1*l,9,.155*l,d+.052*l,.026*l,.034*l,('Rute 5','Rute 3','Rute 5','Rute 4'))
    f.box(-.1*l,0.,d+.096*l,.52*l,.2*l,.01*l,'Ferniss')
    f.box(.09*l,0.,d+.14*l,.1*l,.12*l,.075*l,'Ferniss')
    ruterad(f,.06*l,.12*l,3,.12*l,d+.15*l,.022*l,.03*l,'Rute 5')
    for u in (-.034,0.,.034):
        tavle(f.child(.14*l,u*l,0.,90.),0.,-.004,d+.15*l,.026*l,.03*l,'Rute 5')
    f.box(.09*l,0.,d+.182*l,.13*l,.15*l,.009*l,'Hvit lakk')
    f.box(-.24*l,0.,d+.13*l,.12*l,.1*l,.06*l,'Hvit lakk')
    f.box(-.24*l,0.,d+.165*l,.14*l,.12*l,.008*l,'Ferniss')
    f.tube((-.04*l,0.,d+.1*l),(-.047*l,0.,d+.32*l),.03*l,'Svart lakk',.028*l,n=12)
    f.tube((-.0435*l,0.,d+.215*l),(-.0452*l,0.,d+.265*l),.0305*l,'Rød lakk',.0297*l,n=12)
    drei(f,[(d+.318*l,.031*l),(d+.33*l,.031*l)],'Svart lakk',12,-.047*l)
    for x,m in ((.3,.5),(-.4,.42)):
        f.tube((x*l,0.,d),((x-.012)*l,0.,m*l),.008*l,'Ferniss',.004*l,n=6)
        for s in (-1,1):
            f.tube(((x-.01)*l,0.,.92*m*l),((x-.05)*l,s*.42*b*(1. if x < 0. else .8),h),.0018*l,'Tau',n=3)
    f.tube((.295*l,0.,d+.05*l),(.41*l,0.,.33*l),.005*l,'Ferniss',n=5)
    f.tube((.289*l,0.,.47*l),(.41*l,0.,.33*l),.0018*l,'Tau',n=3)
    f.tube((.289*l,0.,.47*l),(-.411*l,0.,.4*l),.0018*l,'Tau',n=3)
    f.box(.24*l,0.,d+.015*l,.08*l,.09*l,.03*l,'Dekk')
    for s in (-1,1):                        # lifeboats and life belts
        f.child(-.18*l,s*.085*l,d+.125*l).lump(0.,0.,0.,.06*l,.02*l,.02*l,'Hvit lakk',n=6)
        for x in (-.2,-.02,.12):
            f.lump(x*l,s*.079*l,d+.05*l,.013*l,.004*l,.013*l,'Oransje lakk',n=7)
        for k in range(9):
            t = .62+.036*k
            q = halvbredde(t,b,.6)*.95
            f.tube(((t-.5)*l,s*q,h),((t-.5)*l,s*q,h+.035*l),.0022*l,'Hvit lakk',n=3)
    flagg(f.child(-.49*l,0.,.19*l),.13*l,'Flagg • skip',14.)
    f.tube((-.49*l,0.,.1*l),(-.49*l,0.,.225*l),.0035*l,'Karm',n=4)
    f.light('Skipslys',(-.05*l,-.2*l,.27*l),5.,.15,'ffd09a')
    f.light('Skipslys',(.28*l,-.2*l,.22*l),2.5,.12,'ffd09a')
    return f.p(-.047*l,0.,d+.335*l)


def kjølvann(f, l, b, lengde):
    """Short dabs of foam that spread and thin out astern."""
    r = Random(round(l*100))
    for k in range(34):
        q = k/34
        s = r.choice((-1,1))
        x = l*.42-(l*.9+lengde)*q
        y = s*b*(.3+.95*q)*r.uniform(.86,1.1) if q < .5 or r.random() < .6 else s*b*r.uniform(0.,.6)
        e = r.uniform(.05,.15)*l*(1.1-.7*q)
        c = r.uniform(.05,.12)*b*(1.1-.7*q)
        f.face([(x-e,y,.04),(x-.3*e,y-c,.04),(x+e,y-.2*c*s,.044),(x+.2*e,y+c,.042)],'Skum')


def snekke(f, l, side, rng):
    """Clinker-built double-ender with a small canopy."""
    b, h = .32*l, .15*l
    skrog(f,l,b,h,'Rød lakk',side,'Ferniss' if side != 'Ferniss' else 'Hvit lakk','Ferniss',hekk=.12,spring=.5,baug=.05,n=9)
    f.box(-.04*l,0.,.8*h+.035*l,.22*l,.42*b,.07*l,'Ferniss')
    if rng.random() < .6:
        f.prism([(.02*l,.8*h),(.24*l,.8*h),(.2*l,.8*h+.16*l),(.02*l,.8*h+.17*l)],-.33*b,.66*b,rng.choice(('Blå lakk','Seil','Grønn lakk')))
    for s in (-1,1):
        f.lump(rng.uniform(-.2,.2)*l,s*.53*b,.5*h,.035*l,.028*l,.05*l,'Hvit lakk',n=6)
    f.tube((-.44*l,0.,h),(-.47*l,0.,h+.17*l),.006*l,'Hvit lakk',n=4)


def skøyte(f, l, side, rng):
    """A coastal fishing boat, wheelhouse aft and derrick forward."""
    b, h = .34*l, .19*l
    skrog(f,l,b,h,'Rød lakk',side,'Hvit lakk' if side != 'Hvit lakk' else 'Blå lakk','Hvit lakk',hekk=.62,spring=.62,baug=.07)
    d = .8*h
    f.box(-.24*l,0.,d+.115*l,.25*l,.56*b,.23*l,'Hvit lakk')
    f.box(-.24*l,0.,d+.235*l,.3*l,.66*b,.02*l,side)
    ruterad(f,-.31*l,-.17*l,3,.56*b,d+.13*l,.055*l,.065*l,('Rute 5','Rute 1'))
    g = f.child(-.115*l,0.,0.,90.)
    for x in (-.15,.15):
        tavle(g,x*b,-.004,d+.13*l,.22*b,.065*l,'Rute 5')
    f.box(.05*l,0.,d+.03*l,.2*l,.46*b,.06*l,'Dekk')
    f.tube((.2*l,0.,d),(.18*l,0.,.78*l),.016*l,'Ferniss',.008*l,6)
    f.tube((.2*l,0.,d+.07*l),(-.06*l,0.,.47*l),.011*l,'Ferniss',.007*l,5)
    f.tube((-.27*l,0.,d+.24*l),(-.28*l,0.,.72*l),.012*l,'Hvit lakk',.006*l,5)
    for a in (((.18*l,0.,.77*l),(.49*l,0.,1.55*h)),((.18*l,0.,.77*l),(-.28*l,0.,.71*l)),((-.28*l,0.,.71*l),(-.49*l,0.,1.2*h))):
        f.tube(*a,.004*l,'Tau',n=3)
    for k in range(5):
        f.lump(rng.uniform(.24,.36)*l,rng.uniform(-.2,.2)*b,d+.035*l,.034*l,.034*l,.034*l,'Oransje lakk' if k%2 else 'Seil',n=6)
    f.box(-.02*l,.2*b,d+.045*l,.1*l,.16*b,.05*l,'Blå lakk')


def seilbåt(f, l, side, rng):
    """A classic wooden yacht at her moorings, sail furled under a cover."""
    b, h = .25*l, .12*l
    skrog(f,l,b,h,'Rød lakk',side,'Ferniss' if side != 'Ferniss' else 'Hvit lakk','Ferniss',hekk=.5,spring=.32,baug=.1)
    d = .8*h
    f.box(.02*l,0.,d+.03*l,.34*l,.5*b,.06*l,'Ferniss')
    ruterad(f,-.09*l,.13*l,4,.5*b,d+.024*l,.045*l,.024*l,'Rute 5')
    f.box(-.3*l,0.,d+.012*l,.2*l,.46*b,.03*l,'Dekk')
    m, z = 1.24*l, d+.17*l
    f.tube((.1*l,0.,d),(.09*l,0.,m),.011*l,'Ferniss',.006*l,6)
    f.tube((.09*l,0.,z),(-.36*l,0.,z+.02*l),.01*l,'Ferniss',.007*l,5)
    f.tube((.06*l,0.,z+.022*l),(-.33*l,0.,z+.038*l),.022*l,rng.choice(('Seil','Blå lakk','Rød lakk','Seil')),.012*l,5)
    for a in ((.52*l,0.,1.32*h),(-.49*l,0.,1.05*h),(.07*l,-.5*b,h),(.07*l,.5*b,h)):
        f.tube((.09*l,0.,.98*m),a,.0032*l,'Tau',n=3)
    f.box(.09*l,0.,.66*m,.012*l,.3*l,.008*l,'Ferniss')


def undersegl(f, l, side, vind=1.):
    """A small yacht out on the fjord with a full mainsail and jib."""
    skrog(f,l,.27*l,.12*l,'Rød lakk',side,'Hvit lakk','Ferniss',hekk=.6,spring=.3,baug=.1,n=7)
    f.box(-.02*l,0.,.13*l,.3*l,.13*l,.05*l,'Hvit lakk')
    m = 1.3*l
    f.tube((.08*l,0.,.1*l),(.08*l,0.,m),.012*l,'Hvit lakk',.007*l,4)
    for a,b_,c in (((.065,.0,.22),(-.4,.1*vind,.21),(.07,0.,1.27)),((.5,0.,.15),(.02,.13*vind,.18),(.09,0.,1.1))):
        f.face([tuple(l*q for q in p) for p in (a,b_,c)],'Seil')
        f.face([tuple(l*q for q in p) for p in (a,c,b_)],'Seil')


def ferge(f, l):
    """A small white passenger boat between the islands."""
    b = .24*l
    skrog(f,l,b,.12*l,'Rød lakk','Hvit lakk','Blå lakk','Hvit lakk',hekk=.85,spring=.25,baug=.07,n=9)
    f.box(-.04*l,0.,.16*l,.62*l,.8*b,.12*l,'Hvit lakk')
    ruterad(f,-.3*l,.22*l,9,.8*b,.17*l,.04*l,.045*l,('Rute 5','Rute 3','Rute 4'))
    f.box(.06*l,0.,.255*l,.2*l,.6*b,.075*l,'Hvit lakk')
    ruterad(f,0.,.12*l,3,.6*b,.262*l,.045*l,.035*l,'Rute 5')
    f.box(.06*l,0.,.297*l,.24*l,.7*b,.012*l,'Blå lakk')
    f.tube((-.16*l,0.,.22*l),(-.17*l,0.,.32*l),.03*l,'Blå lakk',n=8)
    f.tube((0.,0.,.29*l),(-.01*l,0.,.46*l),.006*l,'Hvit lakk',n=4)


# --- The fjord and its islands --------------------------------------------------------------------

def u_x(u, d):
    """The x that appears u metres right of the middle of the frame, at sea level at depth d."""
    return u/lens.scale(d,hav(d))


holmer = {name: (kurve([(u_x(u,d),d) for u,d in points],8,True),h,w) for name,points,h,w in (
    ('Sauholmen',((-10.8,30.6),(-9.4,27.),(-6.4,24.8),(-3.4,25.2),(-1.4,28.),(-1.8,31.6),(-5.,33.6),(-9.,33.8)),.4,.6),
    ('Buøy',((-6.8,50.),(-5.9,46.8),(-3.6,45.6),(-1.2,46.),(.4,48.),(.8,52.),(-1.2,55.4),(-5.4,55.4)),.4,.4),
    ('Sølyst',((.4,53.),(1.,49.4),(2.2,48.),(3.3,49.6),(3.6,53.),(2.4,56.),(1.,56.)),.4,.6),
    ('Hundvåg',((-30.,66.),(-21.,60.),(-14.,59.),(-9.6,61.),(-8.4,64.6),(-13.,68.),(-28.,70.)),.5,.45),
    ('Vassøy',((5.4,64.),(8.,60.6),(14.,61.),(21.,64.),(24.,69.),(16.,71.),(8.,69.4)),.5,.5),
    ('Langøy',((-8.,75.),(-4.,71.4),(1.,71.),(3.4,74.),(1.,78.),(-5.,79.)),.6,.6),
    ('Åmøy',((-19.,82.),(-13.,78.),(-6.,79.6),(-5.,84.),(-11.,87.),(-18.,87.)),.7,.7),
    ('Rennesøy',((8.,82.),(13.,78.6),(21.,80.),(25.,85.),(16.,88.),(9.,87.)),.7,.7))}
koller = [(u_x(-4.1,29.6),29.8,2.6,2.2,.5),(u_x(-8.8,30.4),30.6,2.2,1.8,.34),(u_x(-15.,64.),64.6,7.,3.,.8),(u_x(-24.,65.),65.,6.,3.,.6),(u_x(12.,66.),66.5,7.,3.6,.8),(u_x(20.,68.),68.,5.,3.,.7),
          (u_x(-1.6,75.),75.6,4.4,2.6,.8),(u_x(-12.,83.),83.,6.,3.,1.),(u_x(16.,84.),84.,7.,3.2,1.),(u_x(2.,52.),52.6,1.6,2.2,.3)]
_rammer = {name: (min(p[0] for p in line)-1.,max(p[0] for p in line)+1.,min(p[1] for p in line)-1.,max(p[1] for p in line)+1.) for name,(line,_,_) in holmer.items()}


def fra_strand(line, x, d):
    """Distance from a closed shoreline, positive on land."""
    best, inside = 1e9, False
    for (a,b),(p,q) in zip(line,line[1:]+line[:1]):
        u, v = p-a, q-b
        t = min(1.,max(0.,((x-a)*u+(d-b)*v)/(u*u+v*v)))
        best = min(best,hypot(x-a-t*u,d-b-t*v))
        if (b > d) != (q > d) and x < a+(d-b)*u/v:
            inside = not inside
    return best if inside else -best


def på_holme(name, x, d, inn=0.):
    a, b, c, e = _rammer[name]
    return a < x < b and c < d < e and fra_strand(holmer[name][0],x,d) > inn


def øyjord(x, d):
    """The land of all islands: a stony slope out of the falling sea, then level ground."""
    best = -.4
    for name,(line,h,w) in holmer.items():
        a, b, c, e = _rammer[name]
        if a < x < b and c < d < e:
            best = max(best,-.4+(h+.4)*myk((fra_strand(line,x,d)+.75*w)/(1.75*w)))
    return hav(d)+best+sum(h*exp(-((x-a)/r)**2-((d-b)/q)**2) for a,b,r,q,h in koller)


def holme(name, stein='Fjære', gress='Beite', ringer=8):
    """The rocky shore of an island and the turf inside it, draped over øyjord()."""
    line, h, w = holmer[name]
    n = len(line)
    mx, md = sum(p[0] for p in line)/n, sum(p[1] for p in line)/n
    inn = []
    for i in range(n):
        (a,b),(p,q) = line[i-1], line[(i+1)%n]
        k = hypot(p-a,q-b)
        inn.append((-(q-b)/k,(p-a)/k))

    def strand(i, j):
        (x,d),(u,v) = line[i%n], inn[i%n]
        o = -.55+(w+.65)*j/6
        x, d = x+o*u, d+o*v
        return xyz(x,d,øyjord(x,d)+.03*sin(5.*x+3.*d)*(0 < j < 5))

    def indre(i, j):
        (x,d),(u,v) = line[i%n], inn[i%n]
        x, d = x+w*u, d+w*v
        k = 1.-.996*j/ringer
        x, d = mx+(x-mx)*k, md+(d-md)*k
        return xyz(x,d,øyjord(x,d)+(.015 if j else -.02))
    grid_mesh('Shore',n,6,strand,stein)
    grid_mesh('Continuous park',n,ringer,indre,gress)


fart = []                               # boats under way: x, d, heading, length and the strength of the wake


def vann():
    """The harbour and the fjord as one sheet: lanes of wind, wakes, and the path of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('16495f')
    ramp.color_ramp.elements[1].color = color('2f7087')

    def felt(label):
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
    link(felt('Vind'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('86b4c4')
    link(mix.outputs[0],bs.inputs['Base Color'])

    def korn(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.6
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    deler = []                              # the sun sets on one side and rises on the other, each with a path of its own
    for label,share in (('Kveld',dict(evening=1.2,dusk=.14)),('Morgen',dict(dawn=.8))):
        node = math('MULTIPLY',felt(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        deler.append(node.outputs[0])
    link(math('MULTIPLY',math('ADD',*deler).outputs[0],korn((2.,2.,1.),.48,.66)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    hvit, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    hvit.inputs[0].default_value = color('f2fbfa')
    link(math('MULTIPLY',felt('Skumvann'),korn((5.2,5.2,1.),.2,.6)).outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(hvit.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    felter = {'Skumvann':[],'Vind':[],'Kveld':[],'Morgen':[]}
    dyp = [-31.+.5*j for j in range(52)]
    while dyp[-1] < 112.:
        dyp.append(min(112.,dyp[-1]+.34+.0165*max(0.,dyp[-1]+5.)))
    nx = 150

    def flate_(i, j):
        d = dyp[j]
        half = (24.8+.06*max(0.,d))/lens.scale(d,hav(d))
        x = -half+2.*half*i/nx
        roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        skum = 0.
        for a,b,yaw,l,power in fart:
            c, s = cos(radians(yaw)), sin(radians(yaw))
            back, side = -((x-a)*c+(d-b)*s)-.2*l, abs((d-b)*c-(x-a)*s)
            if back > -.6*l and side < 2.*l:
                k = max(0.,back)
                rim = exp(-((side-.13*l-.2*k)/(.07+.03*k))**2)*(back > 0. or side > .1*l)
                skum = max(skum,power*(rim+.9*exp(-(side/(.1*l+.04*k))**2)*(back > 0.))*exp(-k/(1.8*l+1.)))
        away, u = min(1.,max(0.,(d-8.)/60.)), x*lens.scale(d,hav(d))
        felter['Skumvann'].append(min(1.,skum))
        felter['Vind'].append(max(0.,min(.62,(.1+.34*away)*(.5+.5*sin(.42*d+.9*sin(.11*x+.4)+.07*x)*cos(.23*d-.05*x+1.))+.14*away)))
        for label,place in (('Kveld',sunset),('Morgen',sunrise)):
            felter[label].append(exp(-((u-place)/(.9+.022*max(0.,100.-d)))**2)*min(1.,max(0.,(d-6.)/30.)))
        z = .013*sin(.8*x+3.3*d+roll)+.008*cos(.947*x-5.2*d+.67*roll)+.02*felter['Skumvann'][-1]
        return xyz(x,d,hav(d)+z)
    ob = grid_mesh('Vågen',nx,len(dyp)-1,flate_,'Fjord')
    for label,values in felter.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


def havna(rng):
    """The ships in Vågen, small boats at both quays, and the traffic on the fjord."""
    v = sjø+.01
    x, d = våg(-6.4,-bredde+1.25)
    galeas(Frame('Seilskip',x,d,v,skrå+180.),6.7)
    x, d = våg(2.2,-5.4)
    topp = dampskip(Frame('Veterandamper',x,d,v,skrå+180.+3.),6.6)
    fart.append((x,d,skrå+183.,6.6,.75))
    x, d, z = lokalt(topp)
    bd.plume('Veterandamper',x,d,z-.03,1.7,mouth=.15,lean=.75,wide=.15,haze=.04,seed=3,paint=False)
    f = Frame('Småbåter')
    slag = {0:snekke,1:skøyte,2:seilbåt}
    for s,t,l,yaw,k,tone in (
            (-12.4,-.75,1.7,1.,0,'Hvit lakk'),(-10.3,-.85,2.2,180.,2,'Ferniss'),(-7.9,-.75,1.6,3.,0,'Ferniss'),(-5.7,-.9,2.3,-1.,2,'Hvit lakk'),(-3.2,-.8,1.9,181.,1,'Blå lakk'),(-.9,-.72,1.5,2.,0,'Lyseblå lakk'),
            (3.8,-.8,2.1,180.,2,'Ferniss'),(5.2,-2.7,1.8,93.,1,'Grønn lakk'),(5.25,-4.6,1.6,88.,0,'Hvit lakk'),(5.2,-8.6,2.,91.,2,'Hvit lakk'),(5.3,-10.1,1.5,90.,0,'Ferniss'),
            (-1.4,-bredde+.8,1.9,2.,1,'Rød lakk'),(1.,-bredde+.75,1.6,181.,0,'Hvit lakk'),(3.2,-bredde+.8,2.2,1.,2,'Hvit lakk'),
            (-12.,-bredde+.8,2.1,178.,1,'Grønn lakk'),(-14.6,-bredde+.8,1.8,2.,0,'Ferniss'),(-17.4,-bredde+.8,2.4,181.,2,'Hvit lakk'),(-14.6,-4.4,1.8,20.,2,'Ferniss')):
        x, d = våg(s,t)
        slag[k](f.child(x,d,v+rng.uniform(-.01,.01),skrå+yaw),l,tone,rng)
    x, d = våg(-15.2,-6.6)                   # a double-ender on her way in
    snekke(f.child(x,d,v,skrå+8.),1.7,'Hvit lakk',rng)
    fart.append((x,d,skrå+8.,1.7,.45))
    for u,d,l,yaw,tone,vind in ((-7.6,24.,1.5,150.,'Hvit lakk',1.),(3.2,24.6,1.4,20.,'Blå lakk',-1.),(2.4,38.,1.4,200.,'Hvit lakk',1.),(-9.4,37.,1.5,30.,'Rød lakk',1.),
                                (-12.6,30.,1.5,170.,'Hvit lakk',-1.),(-15.4,40.,1.5,10.,'Hvit lakk',1.),(-18.4,26.,1.4,30.,'Blå lakk',1.),(4.6,64.,1.05,20.,'Hvit lakk',1.),(-6.8,66.,1.1,170.,'Hvit lakk',-1.),(-21.4,46.,1.5,160.,'Hvit lakk',-1.)):
        x = u_x(u,d)
        undersegl(Frame('Seilbåter',x,d,hav(d)+.01,yaw),l,tone,vind)
        fart.append((x,d,yaw,l,.4))
    for u,d,l,yaw in ((4.6,27.4,2.4,168.),(-12.4,42.,2.6,12.),(-19.,8.,3.2,14.)):
        x = u_x(u,d)
        ferge(Frame('Ferger',x,d,hav(d)+.01,yaw),l)
        fart.append((x,d,yaw,l,1.))


def bil(f, tone, k=1.):
    """A parked car, or one on her way."""
    for a,b,z0,z1 in ((-.5,.5,.07,.2),(-.28,.24,.2,.31)):
        i = .06 if z0 > .1 else 0.
        w = .19 if z0 < .1 else .165
        p = [(a,-w,z0),(b,-w,z0),(b,w,z0),(a,w,z0),(a+i,-w+.3*i,z1),(b-1.6*i,-w+.3*i,z1),(b-1.6*i,w-.3*i,z1),(a+i,w-.3*i,z1)]
        f.shape([tuple(k*q for q in v) for v in p],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],tone if z0 < .1 else 'Bilglass')
    f.box(-.03*k,0.,.312*k,.36*k,.28*k,.014*k,tone)
    for x in (-.31,.31):
        for s in (-1,1):
            f.tube((x*k,s*.15*k,.075*k),(x*k,s*.2*k,.075*k),.075*k,'Svart lakk',n=8)


def skjær(rng):
    """A skerry off the harbour with its small light, and the light at the tip of the quay."""
    x, d = -17.6, -1.6
    f = Frame('Skjær',x,d,sjø)
    for i in range(15):
        a, q = 2.39996*i, .36*sqrt(i)
        f.lump(1.5*q*cos(a),q*sin(a),.0,rng.uniform(.5,.8),rng.uniform(.4,.6),rng.uniform(.26,.44)*(1.2-.05*i),'Fjell',rng,n=7)
    drei(f,[(.2,.3),(.5,.27)],'Granitt',10)
    drei(f,[(.5,.2),(1.3,.16)],'Hvit lakk',10)
    drei(f,[(1.3,.2),(1.34,.2)],'Mørkerød lakk',10)
    drei(f,[(1.34,.11),(1.54,.11)],'Lyktelys',8)
    drei(f,[(1.54,.16),(1.7,.02)],'Mørkerød lakk',8)
    f.light('Fyrlykt',(0.,-.3,1.5),7.,.1,'fff0c8')
    g = Frame('Skjær',odde+.5,forkant(odde)+.55,0.)
    drei(g,[(0.,.13),(.1,.12),(.12,.06),(1.,.05)],'Hvit lakk',8)
    drei(g,[(1.,.09),(1.16,.09)],'Grønt lys',8)
    drei(g,[(1.16,.11),(1.24,.03)],'Grønn lakk',8)
    for i in range(9):                       # eiders on the water
        q = Frame('Ærfugl',x+rng.uniform(1.6,4.),d+rng.uniform(-3.4,-.8),sjø+.015,rng.uniform(140.,220.))
        q.lump(0.,0.,.035,.1,.055,.05,'Hvit lakk' if i%3 else 'Treverk',n=6)
        q.lump(.09,0.,.1,.035,.028,.03,'Svart lakk' if i%3 else 'Treverk',n=5)


# --- What stands on the islands and the shore -------------------------------------------------------

def naust(f, k, rng, vegg=None):
    """A boathouse with its gable and wide door to the water."""
    b, l, e, r = .95*k, 1.5*k, .55*k, .42*k
    vegg = vegg or rng.choice(('Bord rød','Bord rød','Bord rød','Hvit 0','Bord oker'))
    for i,(g,n,sett) in enumerate(sider(f,b,l)):
        g.face([(-n*.5,0.,-.3),(n*.5,0.,-.3),(n*.5,0.,e)]+([(0.,0.,e+r)] if i%2 == 0 else [])+[(-n*.5,0.,e)],vegg)
        if i == 0:
            tavle(g,0.,-.012,.24*k,.5*k,.48*k,'Karm')
            tavle(g,0.,-.024,.22*k,.42*k,.42*k,'Grått tre' if vegg != 'Hvit 0' else 'Mørkerød lakk')
            tavle(g,0.,-.012,e+.36*r,.14*k,.14*k,'Karm')
    saltak(f,b,e,r,-.5*l-.05,.5*l+.05,rng.choice(('Tegl 1','Tegl 3','Skifer')),.06*k,.04*k)


def sau(f, k, rng):
    """A sheep, more often than not with its nose in the grass."""
    f.lump(-.01*k,0.,.21*k,.17*k,.115*k,.115*k,'Ull',rng,n=8,bands=4)
    for s in (-1,1):
        for x in (-.1,.09):
            f.tube((x*k,s*.05*k,.13*k),(x*k,s*.05*k,0.),.014*k,'Svart lakk',n=3)
    if rng.random() < .65:
        f.tube((.13*k,0.,.23*k),(.2*k,0.,.1*k),.045*k,'Ull',.035*k,n=5)
        f.lump(.215*k,0.,.075*k,.045*k,.034*k,.045*k,'Svart lakk',n=5)
    else:
        f.tube((.12*k,0.,.24*k),(.18*k,0.,.31*k),.05*k,'Ull',.038*k,n=5)
        f.lump(.215*k,0.,.325*k,.055*k,.034*k,.038*k,'Svart lakk',n=5)


def steingard(f, points, k=1.):
    """A dry stone wall between pastures, following the turf."""
    for (a,b),(p,q) in zip(points,points[1:]):
        n = max(1,round(hypot(p-a,q-b)/(.5*k)))
        for i in range(n):
            (x0,d0), (x1,d1) = ((a+(p-a)*(i+j)/n,b+(q-b)*(i+j)/n) for j in (0,1))
            f.tube((x0,d0,øyjord(x0,d0)+.03*k),(x1,d1,øyjord(x1,d1)+.03*k),.075*k,'Fjell',n=5)


def sauholmen(rng):
    """The island of the sheep: pastures between dry stone walls, a farm on the hill and boathouses on the shore."""
    f = Frame('Sauholmen')
    mx, md = koller[0][0], koller[0][1]
    for x,d,vegg,b,l,e,r,turn,gavl in ((mx-.2,md+.5,'Hvit 0',1.5,1.,.72,.5,12.,False),(mx+1.6,md+.7,'Bord rød',1.9,1.2,.78,.62,-14.,False),(mx-1.8,md+.7,'Hvit 1',1.05,.9,.6,.44,30.,True)):
        hus(x,d,turn,b,l,e,r,rng,gavl=gavl,vegg=vegg,tak=rng.choice(('Tegl 0','Tegl 2','Skifer')),fin=1,navn='Sauholmen • gård',z=øyjord(x,d)-.06,inngang=False,rom=.45,piper=1 if vegg != 'Bord rød' else 0)
        ta(x,d,1.)
    for u0,d0,u1,d1 in ((-9.8,30.4,-7.4,28.4),(-7.4,28.4,-6.2,25.8),(-7.4,28.4,-5.4,29.6),(-5.4,29.6,-4.2,26.2),(-5.4,29.6,-5.6,32.6)):
        a, b = (u_x(u0,d0),d0), (u_x(u1,d1),d1)
        steingard(f,[(a[0]+(b[0]-a[0])*i/6,a[1]+(b[1]-a[1])*i/6+.16*sin(2.1*i)) for i in range(7)],.9)
    n = 0
    while n < 34:
        u, d = rng.uniform(-10.2,-1.8), rng.uniform(26.,31.6)
        x = u_x(u,d)
        if på_holme('Sauholmen',x,d,.8) and hypot(x-mx,(d-md-.5)) > 1.4 and ledig(x,d,.05):
            sau(f.child(x,d,øyjord(x,d)+.01,rng.choice((0.,180.))+rng.uniform(-50.,50.)),1.2*rng.uniform(.85,1.1),rng)
            ta(x,d,.26)
            n += 1
    for u,d,turn in ((-9.,27.,-10.),(-8.2,26.4,-4.),(-3.2,25.7,6.),(-2.4,26.4,14.)):
        x = u_x(u,d)
        naust(f.child(x,d+.7,hav(d)+.2,turn),1.1,rng,'Bord rød' if u < -8.5 or u > -3. else None)
        f.box(x,d-.62,hav(d)+.1,.5,1.5,.05,'Grått tre')
        for s in (-1,1):
            f.tube((x+s*.22,d-1.3,hav(d)-.4),(x+s*.22,d-1.3,hav(d)+.3),.03,'Tjære',n=5)
    for u,d,l,yaw in ((-8.6,24.9,1.1,80.),(-7.2,24.2,1.2,100.),(-2.7,24.3,1.1,60.)):
        snekke(f.child(u_x(u,d),d,hav(d)+.01,yaw),l,rng.choice(('Hvit lakk','Ferniss','Lyseblå lakk')),rng)
    for x,d in ((mx-1.,md-.2),(mx+.7,md+1.5),(mx-2.6,md+1.),(mx+2.7,md+.6),(mx-1.2,md+1.6)):
        lauvtre(x,d,1.15,.42,rng,'Lauv',6,'Crown clusters • øyene',øyjord(x,d))


def gitter(f, a, b, w0, w1, mat, felt=6, r=.02, n=3):
    """A lattice mast between two heights: n corner posts and a zigzag of braces."""
    hj = [pi/n+2*pi*i/n for i in range(n)]
    def at(i, t):
        w = w0+(w1-w0)*t
        return a[0]+(b[0]-a[0])*t+w*cos(hj[i%n]), a[1]+(b[1]-a[1])*t+w*sin(hj[i%n]), a[2]+(b[2]-a[2])*t
    for i in range(n):
        f.tube(at(i,0.),at(i,1.),r,mat,.8*r,n=4)
        for j in range(felt):
            f.tube(at(i+(j%2),j/felt),at(i+1-(j%2),(j+1)/felt),.55*r,mat,n=3)


def rigg(f, k):
    """A jack-up rig in for repairs, her deck high above the water on three lattice legs."""
    z = 1.05*k
    f.prism([(-1.*k,z),(1.*k,z),(1.*k,z+.24*k),(-1.*k,z+.24*k)],-.72*k,1.44*k,'Rød lakk')
    f.box(0.,-.725*k,z+.12*k,1.9*k,.02*k,.06*k,'Hvit lakk')
    for x,d in ((-.74,-.44),(.74,-.44),(0.,.5)):
        gitter(f,(x*k,d*k,-.6*k),(x*k,d*k,3.*k),.13*k,.13*k,'Gul lakk',11,.024*k)
    f.box(-.5*k,-.1*k,z+.42*k,.6*k,.8*k,.36*k,'Hvit lakk')
    for j in range(2):
        for i in range(5):
            tavle(f,(-.72+.11*i)*k,-.504*k,z+(.33+.16*j)*k,.06*k,.07*k,'Rute 5')
    drei(f,[(z+.66*k,.34*k),(z+.7*k,.34*k)],'Grønn lakk',8,-.98*k,-.2*k)
    f.tube((-.98*k,-.2*k,z+.24*k),(-.98*k,-.2*k,z+.66*k),.04*k,'Hvit lakk',n=5)
    f.box(.34*k,-.02*k,z+.32*k,.5*k,.5*k,.16*k,'Blå lakk')
    gitter(f,(.34*k,-.02*k,z+.38*k),(.34*k,-.02*k,z+2.*k),.19*k,.06*k,'Hvit lakk',8,.02*k,4)
    f.lump(.34*k,-.02*k,z+2.04*k,.05*k,.05*k,.05*k,'Rødt lys',n=5)
    f.tube((.86*k,-.1*k,z+.2*k),(.86*k,-.1*k,z+.62*k),.05*k,'Gul lakk',n=6)
    gitter(f,(.86*k,-.1*k,z+.62*k),(1.66*k,-.3*k,z+1.24*k),.05*k,.03*k,'Gul lakk',6,.012*k)
    f.light('Riggen',(0.,-1.4*k,z+1.2*k),16.,.2,'ffe0b0')


def forsyningsskip(f, l):
    """A supply ship: house and bridge forward, a long low deck with cargo aft."""
    b, h = .23*l, .12*l
    skrog(f,l,b,h,'Mørkerød lakk','Oransje lakk','Oransje lakk','Hvit lakk',hekk=.92,spring=.75,baug=.05,n=11)
    d = .8*h
    f.box(.21*l,0.,d+.08*l,.22*l,.84*b,.15*l,'Hvit lakk')
    f.box(.23*l,0.,d+.19*l,.16*l,.94*b,.075*l,'Hvit lakk')
    ruterad(f,.12*l,.3*l,6,.84*b,d+.09*l,.018*l,.022*l,('Rute 5','Rute 1','Rute 4'))
    ruterad(f,.165*l,.295*l,5,.94*b,d+.2*l,.024*l,.03*l,'Rute 5')
    f.box(.22*l,0.,d+.235*l,.18*l,.98*b,.012*l,'Oransje lakk')
    gitter(f,(.2*l,0.,d+.24*l),(.2*l,0.,d+.4*l),.022*l,.01*l,'Hvit lakk',4,.004*l)
    for s in (-1,1):
        f.tube((.1*l,s*.32*b,d+.15*l),(.09*l,s*.32*b,d+.24*l),.016*l,'Oransje lakk',n=6)
    for i,(x,y,tone) in enumerate(((-.38,-.2,'Blå lakk'),(-.38,.2,'Gul lakk'),(-.27,-.2,'Rød lakk'),(-.27,.2,'Hvit lakk'),(-.15,0.,'Grønn lakk'),(-.04,-.15,'Blå lakk'))):
        f.box(x*l,y*b,d+.03*l,.085*l,.3*b,.05*l,tone)


def verftet(rng):
    """The yard on the island beyond: halls, a crane, a rig in dock and a supply ship at the quay."""
    f = Frame('Verftet')
    for u,w,l,h,vegg,tak in ((-5.3,2.6,2.6,1.15,'Bord blå','Sink'),(-2.6,2.9,2.4,1.,'Betong lys','Papp'),(-1.,2.,2.2,.8,'Bord grå','Sink')):
        x = u_x(u,51.)
        z = øyjord(x,51.)-.1
        g = f.child(x,51.,z,4.)
        for i,(q,n,sett) in enumerate(sider(g,w,l)):
            q.face([(-n*.5,0.,-.2),(n*.5,0.,-.2),(n*.5,0.,h)]+([(0.,0.,h+.3)] if i%2 == 0 else [])+[(-n*.5,0.,h)],vegg)
        saltak(g,w,h,.3,-.5*l-.03,.5*l+.03,tak,.05,.04)
        tavle(g,-.24*w,-.5*l-.012,.4*h,.36*w,.8*h,'Karm')
        tavle(g,-.24*w,-.5*l-.024,.38*h,.32*w,.72*h,'Rute 4')
    rigg(f.child(u_x(-3.1,43.4),43.4,hav(43.4),9.),1.35)
    x, dd = u_x(-5.6,44.4), 44.4
    forsyningsskip(f.child(x,dd,hav(dd)+.01,176.),3.5)
    x = u_x(-4.45,47.4)                       # a slewing crane at the quay
    z = øyjord(x,47.4)
    gitter(f,(x,47.4,z-.2),(x,47.4,z+1.9),.12,.1,'Gul lakk',7,.025,4)
    f.box(x,47.4,z+2.,.36,.3,.24,'Gul lakk')
    gitter(f,(x,47.4,z+2.),(x-1.5,47.2,z+2.9),.07,.03,'Gul lakk',8,.016)
    f.tube((x-1.5,47.2,z+2.88),(x-1.5,47.2,z+1.7),.008,'Tau',n=3)
    f.light('Verftet',(u_x(-5.,45.6),45.6,hav(45.6)+1.8),14.,.2,'ffe0b0')


def oljemuseet(rng):
    """The petroleum museum at the shore: a low block of stone, a hall of glass and three steel drums on a deck above the water."""
    x, d = -9.4, 3.9
    f = skaler(Frame('Oljemuseet',x,d,byjord(x,d),6.),1.2)
    f.box(-.1,.3,.45,1.7,1.7,1.1,'Museumsstein')
    f.box(-.1,.3,1.03,1.8,1.8,.07,'Betong lys')
    tavle(f,-.1,-.562,.66,1.5,.26,'Museumsglass')          # one long window in the stone
    for i in range(6):
        f.box(-.69+.27*i,-.57,.66,.025,.02,.28,'Stål')
    tavle(f,.42,-.562,.2,.42,.4,'Museumsglass')
    g = f.child(-.95,.3,0.,-90.)
    tavle(g,0.,-.012,.66,1.4,.26,'Museumsglass')
    for i in range(4):
        g.box((i-1.5)*.42,-.02,.66,.025,.02,.28,'Stål')
    f.box(-.3,.5,1.17,.7,.6,.22,'Betong')
    f.prism([(.76,-.06),(1.85,-.06),(1.85,.66),(.76,.95)],-.42,1.5,'Museumsglass')      # the hall between stone and steel
    for i in range(5):
        u = .78+.26*i
        f.box(u,-.435,.46-.035*i,.03,.03,1.-.07*i,'Stål')
    f.beam((.74,-.44,.96),(1.88,-.44,.66),.05,.05,'Stål')
    f.beam((.74,-.435,.36),(1.88,-.435,.32),.026,.026,'Stål')
    s = (hav(6.)-byjord(x,d))/1.2            # height of the water below the forecourt
    m = 1.75                                 # the middle of the deck, over the basin
    f.box(3.1,m,.3,2.6,2.3,.13,'Stål')
    f.box(3.1,m,.08,2.4,2.1,.05,'Oransje lakk')
    ben = [(1.96,m-1.),(3.1,m-1.),(4.24,m-1.),(1.96,m+1.),(3.1,m+1.),(4.24,m+1.)]
    for u,v in ben:
        f.tube((u,v,s-.6),(u,v,.24),.085,'Stål',n=8)
    for (a,b),(p,q) in zip(ben[:2],ben[1:3]):
        f.tube((a,b,s+.05),(p,q,.2),.034,'Oransje lakk',n=5)
        f.tube((a,b,.2),(p,q,s+.05),.034,'Oransje lakk',n=5)
    for u,v,r,h in ((2.52,m-.5,.52,.95),(3.72,m-.56,.52,1.2),(3.12,m+.52,.55,1.5)):
        drei(f,[(.36,r),(.36+.3*h,r)],'Stål',18,u,v)
        for t in (.3,.66,1.):
            drei(f,[(.36+t*h-.025,r+.03),(.36+t*h+.025,r+.03)],'Hvit lakk',18,u,v)
        drei(f,[(.36+.3*h,r-.012),(.36+h,r-.012)],'Stål',18,u,v)
        drei(f,[(.38+h,r-.06),(.43+h,r-.1)],'Sink',18,u,v)
        for i in range(4):
            a = radians(-90.+(i-1.5)*24.)
            q = f.child(u+r*cos(a),v+r*sin(a),0.,degrees(a)+90.)
            tavle(q,0.,-.004,.36+.48*h,.14,.18*h,'Rute 5')
    gitter(f,(4.2,m-.95,.36),(4.2,m-.95,2.),.1,.05,'Oransje lakk',8,.02)
    for u in (1.9,2.7,3.5,4.3):
        f.tube((u,m-1.12,.36),(u,m-1.12,.56),.014,'Hvit lakk',n=4)
    f.tube((1.85,m-1.12,.56),(4.38,m-1.12,.56),.014,'Hvit lakk',n=4)
    f.light('Oljemuseet',(1.3,-1.4,.8),16.,.2,'ffdcae')
    f.light('Oljemuseet',(3.1,-.4,s+.5),18.,.2,'ffc890',toward=(3.1,m-.4,.9))
    folk('Folk ved museet',[(x-1.6+.75*i,d-1.7+.3*sin(3.*i),None,rng.choice((1,2,2))) for i in range(6)],rng,.4)
    for i in range(5):                       # buoys on the forecourt
        u, v = x-1.6+.8*i, d-2.3+.2*(i%2)
        Frame('Oljemuseet',u,v,byjord(u,v)).lump(0.,0.,.2,.2,.2,.2,('Oransje lakk','Gul lakk','Rød lakk','Gul lakk','Blå lakk')[i],n=9,bands=5)
    for a in (-1.2,.6,2.4):
        ta(x+a,d,1.5)


def bybrua():
    """The city bridge: one tall pylon, stay cables on both sides, and a deck that climbs from the shore to the islands."""
    f = Frame('Bybrua')
    a, b = (10.6,42.), (u_x(2.4,51.),51.)
    n = 30

    def dekke(t):
        d = a[1]+(b[1]-a[1])*t
        return a[0]+(b[0]-a[0])*t, d, hav(d)+.5+.72*(4*t*(1.-t))**.8
    vei = degrees(atan2(b[1]-a[1],b[0]-a[0]))
    lengde = hypot(b[0]-a[0],b[1]-a[1])
    for i in range(n):
        p, q = dekke(i/n), dekke((i+1)/n)
        g = f.child(*p,vei)
        m, dz = lengde/n+.012, q[2]-p[2]
        g.shape([(u,v,w+(dz if u else 0.)) for u in (0.,m) for v,w in ((-.27,0.),(.27,0.),(.27,.1),(-.27,.1))],[(0,3,2,1)[::-1],(4,5,6,7),(0,1,5,4),(3,7,6,2),(1,2,6,5),(0,4,7,3)],'Betong lys')
        for s in (-1,1):
            g.tube((0.,s*.25,.18),(m,s*.25,.18+dz),.01,'Hvit lakk',n=3)
        if i%3 == 1 and not 11 <= i <= 21:
            g.box(.5*m,0.,-.7,.12,.34,1.4,'Betong')
        if i%3 == 0:
            g.tube((0.,.24,.1),(0.,.24,.46),.009,'Stål',n=3)
            g.lump(0.,.2,.47,.03,.03,.02,'Lyktelys',n=4,bands=2)
        if i in (3,8,12,17,21,26):
            g.box(.1,-.1 if i%2 else .1,.16,.24,.12,.09,('Rød lakk','Hvit lakk','Blå lakk','Hvit lakk','Gul lakk','Svart lakk')[i%6])
    t0 = .54
    x, d, z = dekke(t0)
    g = f.child(x,d,z,vei)
    topp = 2.95
    for s in (-1,1):                         # two legs that meet above the road
        g.tube((0.,s*.46,-1.6),(0.,s*.36,0.),.085,'Betong lys',.08,n=6)
        g.tube((0.,s*.36,0.),(0.,s*.05,1.75),.08,'Betong lys',.075,n=6)
    g.tube((0.,0.,1.7),(0.,0.,topp),.105,'Betong lys',.075,n=8)
    g.box(0.,0.,-.06,.16,.8,.12,'Betong lys')
    g.lump(0.,0.,topp+.05,.045,.045,.05,'Rødt lys',n=5)
    for i in range(8):
        for s in (-1,1):
            t = t0+s*(.055+.042*i)
            if not .02 < t < .99:
                continue
            p = dekke(t)
            for v in (-1,1):
                q = f.child(*p,vei).p(0.,v*.25,.1)
                f.tube(lokalt(q),lokalt(g.p(0.,v*.03,1.8+.14*i)),.011,'Hvit lakk',n=3)
    for t in (.3,.62,.86):
        x, d, z = dekke(t)
        f.light('Bybrua • lys',(x,d-.9,z+.7),9.,.15,'ffd9a0')


# --- The houses beyond ------------------------------------------------------------------------------

def fjernhus(navn, x, d, z, turn, k, rng, etg=None, vegg=None, tak=None, gavl=None):
    """A small house of few faces for the hills and the islands."""
    etg = etg or rng.choice((1,2,2,2,3))
    b, l, e, r = rng.uniform(1.8,2.6)*k, rng.uniform(1.6,2.)*k, (.42+.58*etg)*k, .8*k
    vegg = vegg or rng.choice(('Hvit 0','Hvit 1','Hvit 2','Hvit 3','Hvit 0','Bord gul','Bord rød','Bord oker','Bord blå','Bord grå'))
    tak = tak or rng.choice(('Tegl 0','Tegl 1','Tegl 2','Tegl 3','Tegl 4','Tegl svart','Skifer'))
    gavl = rng.random() < .4 if gavl is None else gavl
    f = Frame(navn,x,d,z,turn)
    for i,(g,n,sett) in enumerate(sider(f,b,l)):
        spiss = (i%2 == 0) == gavl
        if not sett and not spiss:
            continue
        g.face([(-n*.5,0.,-.3*k),(n*.5,0.,-.3*k),(n*.5,0.,e)]+([(0.,0.,e+r)] if spiss else [])+[(-n*.5,0.,e)],vegg)
        if not sett or i == 2:
            continue
        m = max(2,round(n/(.62*k)))
        for j in range(etg):
            for q in range(m):
                tavle(g,(q-(m-1)*.5)*(n-.1*k)/m,-.012*k,(.36+.58*j)*k,.32*k,.42*k,rute(rng))
        if spiss:
            tavle(g,0.,-.012*k,e+.32*r,.28*k,.3*k,rute(rng))
    g, w, q = (f,b,l) if gavl else (f.child(0.,0.,0.,90.),l,b)
    saltak(g,w,e,r,-q*.5-.05*k,q*.5+.05*k,tak,.09*k,.05*k)
    f.box(.12*b,.05*l,e+r,.2*k,.2*k,.7*k,'Murpipe')


def fjernt_tre(f, x, d, z, r, rng):
    f.tube((x,d,z-.05),(x,d,z+.9*r),.12*r,'Stamme',n=4)
    if d < 32.:
        start = len(f.parts.faces)
        for o,h,k in ((-.3,1.2,.66),(.32,1.3,.62),(0.,1.85,.62)):
            f.spray(x+o*r,d+.2*o*r,z+h*r,k*r,k*r,.6*r,'Lauv %d'%rng.choice((2,3,3,4)),rng,n=6)
        f.parts.crown_faces.append((start,len(f.parts.faces),xyz(x,d,z)))
        return
    f.lump(x,d,z+1.35*r,r,r,1.05*r,rng.choice(('Lauv 2','Lauv 3','Lauv 4','Bjørk 3','Bar 2','Bar 3')),rng,n=7,bands=4)


def storhaug(rng):
    """The wooden houses that climb the low hills behind the town, thinning out towards the shore."""
    trær = Frame('Crown clusters • fjernt')
    d = 8.6
    while d < 58.:
        k = mål(d)
        x = (9.6 if d < 19. else -1.)+rng.uniform(0.,1.)
        slutt = lens.reach(d)+3.
        while x < slutt:
            p, q = x+rng.uniform(-.2,.2)*k, d+rng.uniform(-.35,.35)*k
            if q < bakkant(p)-1.*k and ledig(p,q,.9*k):
                if rng.random() < .78:
                    fjernhus('Storhaug',p,q,byjord(p,q),skrå+12.*sin(.21*p+.13*q)+rng.uniform(-4.,4.),k,rng)
                else:
                    for _ in range(2):
                        a, b = p+rng.uniform(-.8,.8)*k, q+rng.uniform(-.7,.7)*k
                        fjernt_tre(trær,a,b,byjord(a,b),rng.uniform(.5,.8)*k,rng)
            x += (3.3+rng.uniform(-.2,.7))*k
        d += 3.5*k


def øyene(rng):
    """Farms, boathouses and hamlets on the far islands, each row paler."""
    trær = Frame('Crown clusters • fjernt')
    for name,antall,k0 in (('Sølyst',5,.9),('Hundvåg',11,.9),('Vassøy',9,.9),('Langøy',6,.95),('Åmøy',6,1.),('Rennesøy',6,1.)):
        line, h, w = holmer[name]
        a, b, c, e = _rammer[name]
        n = 0
        for _ in range(4000):
            x, d = rng.uniform(a,b), rng.uniform(c,c+.75*(e-c))
            k = k0*mål(d)
            if abs(x*lens.scale(d,hav(d))) < 25. and på_holme(name,x,d,.9*w) and ledig(x,d,.95*k):
                fjernhus('Øyene',x,d,øyjord(x,d),rng.uniform(-25.,25.),k,rng,rng.choice((1,1,2)))
                ta(x,d,1.*k)
                for _ in range(2):
                    p, q = x+rng.choice((-1,1))*rng.uniform(1.1,1.7)*k, d+rng.uniform(-.2,1.2)*k
                    if på_holme(name,p,q,.8*w):
                        fjernt_tre(trær,p,q,øyjord(p,q),rng.uniform(.4,.65)*k,rng)
                n += 1
                if n == antall:
                    break
        for i in range(0,len(line),3):       # boathouses along the shore that faces us
            x, d = line[i]
            if d < (c+e)*.5 and rng.random() < .55 and abs(x*lens.scale(d,hav(d))) < 24. and name != 'Sølyst':
                naust(Frame('Øyene',x,d+.5,hav(d)+.12,rng.uniform(-20.,20.)),1.05*mål(d)*1.15,rng)
    f = Frame('Øyene • sau')
    for name,antall in (('Hundvåg',22),('Vassøy',16),('Langøy',14),('Åmøy',10)):
        a, b, c, e = _rammer[name]
        n = 0
        for _ in range(3000):
            x, d = rng.uniform(a,b), rng.uniform(c,c+.6*(e-c))
            if abs(x*lens.scale(d,hav(d))) < 22. and på_holme(name,x,d,1.1*holmer[name][2]) and ledig(x,d,.2):
                sau(f.child(x,d,øyjord(x,d),rng.choice((0.,180.))+rng.uniform(-40.,40.)),1.1,rng)
                ta(x,d,.2)
                n += 1
                if n == antall:
                    break


def horisont():
    """The mountains of Ryfylke in blue layers with old snow, and the flat top of Preikestolen before them."""
    bd.air(evening='98a2c6',day='a2c0e4',dawn='b0a8cc')
    bd.mountains('Ryfylke',[(-31.,1.7),(-26.,2.4),(-22.,1.8),(-18.,2.5),(-14.6,1.8),(-12.,2.2),(-9.4,1.5),(-7.,1.35),(-5.2,1.75),(-3.6,2.),(-2.,1.45),(0.,1.05),(1.8,1.1),(3.4,1.06),(5.,1.8),(6.4,1.45),(7.6,1.4),(9.,1.95),(11.6,2.5),(14.6,1.9),(18.,2.6),(21.,2.1),(25.,2.5),(31.,1.8)],
                 205.,himmelrand+.0006,haze=.46,sky=.16,snow=1.62,rugged=.85,treeline=.1,skirt=0,seed=4,detail=.9)
    bd.mountains('Lysefjordheiene',[(-31.,1.),(-25.,1.3),(-20.,.9),(-16.,1.4),(-12.,1.),(-9.,.8),(-6.6,.95),(-4.,1.15),(-1.4,.7),(1.,.6),(3.4,.56),(5.,1.),(8.,.9),(11.,1.45),(15.,1.1),(19.,1.6),(24.,1.1),(31.,1.4)],
                 180.,himmelrand+.0006,haze=.35,sky=.1,snow=1.9,rugged=.7,treeline=.35,skirt=0,seed=9)
    bd.mountains('Preikestolen',[(-31.,.5),(-22.,.75),(-14.,.45),(-9.,.62),(-6.,.4),(-3.,.55),(-.6,.5),(.9,.74),(1.7,1.12),(1.95,1.26),(2.94,1.27),(3.01,.36),(3.8,.16),(4.7,.42),(6.,.72),(8.,.86),(11.,.55),(15.,.95),(20.,.7),(31.,.85)],
                 160.,himmelrand+.0006,haze=.2,sky=.05,rugged=.26,treeline=.42,skirt=0,seed=6,lights=16)
    bd.hills('Holmene i fjorden',[(-31.,.4),(-24.,.22),(-19.,0.),(-15.,0.),(-12.,.18),(-9.,.3),(-6.6,.1),(-4.6,0.),(-3.,0.),(-1.,.12),(2.,.26),(5.,.12),(6.6,0.),(9.,0.),(12.,.26),(17.,.4),(23.,.26),(31.,.44)],
             135.,himmelrand+.0006,haze=.2,skirt=0,seed=3)


# --- Everything in its place ---------------------------------------------------------------------

rng = Random(1125)
group('10  •  Gamle Stavanger')
bakken()
strandkaien(rng)
gamlebyen(rng)
hagestell(rng)
smauliv(rng)
finish()
group('11  •  Valbergtårnet')
valbergtårnet()
valberget(rng)
finish()
group('12  •  Skagen og sentrum')
byland()
kaimur([(odde,-6.),*kai])
skagen(rng)
kailiv(rng)
domkirken()
breiavatnet(rng)
torget(rng)
høyreby(rng)
oljemuseet(rng)
byrekker(rng)
storhaug(rng)
finish()
group('13  •  Øyene')
for name in holmer:
    holme(name,gress='Beite' if name != 'Buøy' else 'Gress mørk')
sauholmen(rng)
verftet(rng)
bybrua()
øyene(rng)
finish()
group('14  •  Vågen og fjorden')
havna(rng)
skjær(rng)
vann()
finish()
group('15  •  Fjellene')
horisont()
haze(['Fjord'],20.,112.,.34)
haze([name for name in ('Heller','Gress','Fjære','Beite','Gress mørk','Fjell','Ull','Murpipe','Stamme','Skifer','Karm','Stål','Betong','Betong lys','Grått tre','Tjære','Sink','Papp','Seil',
      'Rød lakk','Hvit lakk','Blå lakk','Gul lakk','Grønn lakk','Oransje lakk','Mørkerød lakk','Svart lakk','Lyseblå lakk','Ferniss','Dekk','Tau',
      *hvite,*tegl,'Tegl svart','Bord rød','Bord oker','Bord gul','Bord blå','Bord grå',*ruter,'Lauv 2','Lauv 3','Lauv 4','Bjørk 3','Bar 2','Bar 3')],9.,104.,.44)

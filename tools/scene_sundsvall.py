"""Sundsvall. Stenstan, the Stone City, seen from Norra Berget across the river Selångersån, looking south-east (bearing 135 degrees).

South runs away to the right and east away to the left, so the streets stand at 45 degrees to the picture. The viewer sees the
fronts that face north, in the shade of the evening, and those that face west, in the low sun on the right. From left to right:
the pulp mill, Sundsvallsbron, the marina, Stora torget, Gustav Adolfs kyrka, Södra berget. The church really stands nearer and some
350 m west of the square. Here it rises behind the south side, so that both can be seen. Tornpalatset is a composite of the
palaces round the square, not a portrait of one of them.
"""
from bisect import bisect
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

from mathutils import Vector

from city_kit import city_bond, city_parts, city_pantiles, city_paving
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 16.5, 4.2
lutning = radians(pitch)
aim_camera(xyz(0.,-focus*cos(lutning),target+focus*sin(lutning)), pitch, 480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera
from civic import lathe, polygon, rings

lens = bd.Lens()


# --- The map ---------------------------------------------------------------------------------

HALV = sqrt(.5)
TX, TD = 2., 0.                         # the statue on Stora Torget


def stad(e, s):
    """From metres east and south of the statue to the picture."""
    return TX+HALV*(s-e), TD+HALV*(s+e)


def karta(x, d):
    a, b = HALV*(x-TX), HALV*(d-TD)
    return b-a, b+a


def kurva(points, start=None):
    """A smooth line through (t, value) points that never overshoots."""
    ts, vs = zip(*points)
    n = len(ts)
    s = [(vs[i+1]-vs[i])/(ts[i+1]-ts[i]) for i in range(n-1)]
    m = [s[0] if start is None else start]+[2*a*b/(a+b) if a*b > 0 else 0. for a,b in zip(s,s[1:])]+[s[-1]]

    def f(t):
        t = min(ts[-1],max(ts[0],t))
        i = min(n-2,max(0,bisect(ts,t)-1))
        h = ts[i+1]-ts[i]
        u = (t-ts[i])/h
        return (1+2*u)*(1-u)**2*vs[i]+u*(1-u)**2*h*m[i]+u*u*(3-2*u)*vs[i+1]+u*u*(u-1)*h*m[i+1]
    return f


def mjuk(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


PLAN, SISTA, SLUT = 6., 64., 116.       # level ground up to here, the last houses, and the horizon of the sea
fall = (lens.see(0.,PLAN+.1,0.)[1]-lens.see(0.,PLAN-.1,0.)[1])/.2
rad = kurva([(PLAN,lens.see(0.,PLAN,0.)[1]),(13.,.5115),(20.,.4875),(30.,.4635),(38.,.45),(48.,.4375),(62.,.4245),(80.,.4125),(98.,.403),(SLUT,.395)],fall)

town = bd.City('Sundsvall',1621,near=PLAN,far=SISTA,top=.4235,level=0.,turn=radians(45.),shrink=.4,cell=(7.6,6.6),storey=.6,pitch=.44,street=.5,
               haze=(.02,.46),start=1.)
town.base = lambda d: 0. if d <= PLAN else lens.at(0.,rad(d),d)[1]


def skala(d):
    """How much smaller things are drawn out on the bay."""
    return exp(-.0158*max(0.,d-PLAN))


def u_x(u, d):
    """The x that appears u metres right of the middle of the frame at depth d."""
    return u/lens.scale(d,town.base(d))


VATTEN = -.62                           # the river and the harbour, below the streets


def hav(d):
    return town.base(d)+VATTEN*skala(d)


# The streets, by metres east (e) and south (s) of the statue
NORR, SOR = -22.5, -17.5                # the banks of the river
KAJ = 12.                               # the quay of the inner harbour
_kust = kurva([(18.4,3.4),(24.,4.1),(30.,4.2),(38.,3.7),(46.,2.3),(54.,-.1),(60.,-2.2),(66.,-4.2),(80.,-6.8),(98.,-9.2),(116.,-11.2)])


def strand(d):
    """The shore of the bay: land to the right of it."""
    return d+TX-KAJ/HALV if d < 18.4 else _kust(d)


def backe(x, d):
    """Norra Berget, rising from the north bank towards the viewer."""
    n = -(karta(x,d)[1]-NORR)-1.2
    if n <= 0.:
        return 0.
    h = .1*n*mjuk(n/7.)+.02*n*sin(.21*x+.6)*mjuk(n/14.)
    return h+.9*exp(-((x+9.)/8.)**2-((d+50.)/9.)**2)


def mark(x, d):
    return town.base(d) if d > PLAN else backe(x,d)


def plats(name, e, s, z=0., turn=0.):
    """A frame in the street grid. Its x axis runs west, and a front of its own faces north. turn=90 lets it face west."""
    x, d = stad(e,s)
    return Frame(name,x,d,mark(x,d)+z,turn-45.)


# --- Materials -------------------------------------------------------------------------------

def yta_(name, tone, shade, rough=.8, grain=(1.3,1.5,1.9), bump=.01, metal=0.):
    return surface(name,tone,rough,metal,(shade,grain,bump))


for name,tone,shade in (
        ('Puts gul','f2dc9f','d9bb7c'), ('Puts halmgul','f1cf86','d8ab5e'), ('Puts kräm','f4ead2','dccbab'), ('Puts grå','cfcabf','aba59a'), ('Puts ockra','e3b96f','c2954f'), ('Puts rosa','e2b8a0','c1927b'), ('Puts vit','f7f2e8','dbd3c4'),
        ('Puts grön','bcc6a9','96a182'), ('List','f8f1e2','ded2bc'), ('List grå','b9b3a8','959086'), ('Granit','aaa39a','857e76'), ('Granit mörk','7d7873','5b5753'), ('Betong','c9c5bd','a39e95')):
    yta_(name,tone,shade)
for name,tone,shade in (('Tegel röd','b0563c','8a3c29'), ('Tegel brun','93503c','6d372a'), ('Kyrktegel','a0503a','793727'), ('Skorstenstegel','a4553d','783a2a')):
    city_bond(yta_(name,tone,shade,.82,(1.7,1.9,2.3),.014))
for name,tone,shade in (('Kvader grå','bdb6a9','978f83'), ('Kvader ljus','e6dac3','c5b699'), ('Kvader röd','b98468','94634c')):
    city_bond(yta_(name,tone,shade,.82,(2.,2.2,2.6),.02),True)
for name,tone,shade in (('Plåt svart','474a53','32353c'), ('Plåt grå','7f878f','626a72'), ('Plåt brun','614b43','463630'), ('Plåt röd','84483d','62332c'), ('Koppar','6fae97','4a8571')):
    yta_(name,tone,shade,.5,(1.1,1.1,1.6),.004,.12)
city_bond(yta_('Skiffer','4d535f','363b46',.56,(1.3,1.5,2.),.01),course=.085)
city_pantiles('Taktegel','a9563c','7e3b2b',rib=.13,course=.1)
for name,tone,shade,grain in (
        ('Asfalt','74757c','5b5c63',1.8), ('Grus','d3bf9c','b09a76',3.), ('Gräs','84a453','5f7f3c',2.2), ('Gräs ljus','98b45f','728f45',2.2), ('Gräs mörk','658441','476131',2.4), ('Jord','6f5540','4e3a2b',3.),
        ('Berg','aaa098','7f766e',1.5), ('Trä','a67c57','7a573c',3.), ('Trä grått','a1968a','7a7064',3.), ('Ek','7d5538','593a26',3.), ('Björkstam','eee8dc','9a9087',4.), ('Stam','6a5444','4a392e',4.), ('Tallstam','b3714a','7f4d33',3.),
        ('Näver','d9c7a8','a78f70',4.)):
    surface(name,tone,.86,texture=(shade,(grain,)*3,.014))
nord = xyz(HALV,-HALV,0.)
city_paving(yta_('Gatsten','a79d92','837a70',.84,(2.4,)*3,.012),.3,.3,atan2(nord.y,nord.x))
city_paving(yta_('Torgsten','c9bca9','a89a86',.84,(2.,)*3,.012),.62,.62,atan2(nord.y,nord.x))
city_paving(yta_('Trottoar','c3bbb0','a0978b',.84,(2.,)*3,.01),.8,.5,atan2(nord.y,nord.x))
for name,tone in (
        ('Vit','f9f6ee'), ('Röd','c8392f'), ('Marin','263a67'), ('Blå','2f6fae'), ('Ljusblå','7bb3d2'), ('Gul','f0bf3e'), ('Orange','e97b2d'), ('Grön','34785a'), ('Svart','2a2b30'), ('Rosa','da7492'), ('Lila','8c6aae'),
        ('Hud','dca17c'), ('Mörk hud','a06b49'), ('Hår','3c2c24'), ('Ljust hår','cba868'), ('Gummi','2e2e33'), ('Turkos','46afa9'), ('Beige','d8c6a4')):
    surface(name,tone,.55)
surface('Järn','33373d',.45,.4)
surface('Guld','ebbd4d',.3,.7)
surface('Brons','5d5c42',.42,.4,('3b3d2c',(1.3,1.3,1.3),.006))
surface('Stål','b9c2c6',.45,.25,('9aa5aa',(2.2,2.2,2.6),.006))
surface('Brostål','dfe3e2',.5,.1,('bcc4c5',(1.2,1.2,1.2),.004))
surface('Bilglas','31495a',.18,.3)
surface('Lykta','ffd796',.32,glow=6.)
surface('Lampa','ffe2ae',.3,glow=8.)
surface('Rött ljus','ff3b2d',.32,glow=6.)


def bräder(name, tone, shade, bredd, liggande=False, fog='6a6664', styrka=.72, rund=.02):
    """Boards that stand, or logs that lie, drawn by the shader on a wall of any bearing."""
    nt = surface(name,tone,.82,texture=(shade,(.9,.9,14.) if liggande else (9.,9.,.8),.006)).node_tree
    new, link = nt.nodes.new, nt.links.new
    def maths(op, a, b=0.):
        n = new('ShaderNodeMath')
        n.operation = op
        for socket,v in zip(n.inputs,(a,b)):
            if isinstance(v,(int,float)):
                socket.default_value = v
            else:
                link(v,socket)
        return n.outputs[0]
    bs, geo, split = nt.nodes['Principled BSDF'], new('ShaderNodeNewGeometry'), new('ShaderNodeSeparateXYZ')
    if liggande:
        link(geo.outputs['Position'],split.inputs[0])
    else:
        cross = new('ShaderNodeVectorMath')
        cross.operation = 'CROSS_PRODUCT'
        link(geo.outputs['True Normal'],cross.inputs[0])
        link(geo.outputs['Position'],cross.inputs[1])
        link(cross.outputs[0],split.inputs[0])
    wave = maths('ABSOLUTE',maths('SUBTRACT',maths('FRACT',maths('DIVIDE',split.outputs[2],bredd)),.5))      # 0 in the middle of a board, .5 at the joint
    ramp = new('ShaderNodeValToRGB')
    a, b = ramp.color_ramp.elements
    a.position, b.position = .34 if liggande else .4, .49
    a.color, b.color = (1.,1.,1.,1.), color(fog)
    link(wave,ramp.inputs[0])
    mix, bump = new('ShaderNodeMixRGB'), new('ShaderNodeBump')
    mix.blend_type, mix.inputs[0].default_value = 'MULTIPLY', styrka
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    bump.inputs['Distance'].default_value, bump.inputs['Strength'].default_value = rund, .6
    link(maths('SUBTRACT',1.,maths('POWER',maths('MULTIPLY',wave,2.),3.)),bump.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    link(bump.outputs[0],bs.inputs['Normal'])


bräder('Timmer','6b4b38','46302a',.15,True,'3c3230',.85,.04)
bräder('Timmer brunt','8a6246','5f4131',.15,True,'463833',.85,.04)
bräder('Timmer grått','9a8a78','6f6256',.15,True,'50473f',.85,.04)
bräder('Falurött','a23f2c','7d2d20',.12)
bräder('Brädor','8d7c6a','655848',.13)
city_bond(yta_('Spån','85786b','5f554b',.85,(3.,3.,3.4),.02),course=.12)
surface('Torv','7f9c4c',.95,texture=('566f35',(5.,5.,5.),.05))


def glöd(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


rutor = []
for i,(base,shade,tint,gain) in enumerate((
        ('4d6b7f','2c4153','986549',.02), ('5d7280','313c4b','c78747',.05), ('466072','28323f','ffc065',.6),
        ('4c4d53','242429','ffbe73',1.6), ('594d47','2b2428','f0984a',1.25), ('655f5e','2c2b33','ffd292',2.))):
    rutor.append('Ruta %d'%i)
    surface(rutor[-1],base,.22,.2,(shade,(6.,6.,2.),.001))
    glöd(rutor[-1],tint,gain,(.4,.02,.2,.95,1.05))
surface('Kyrkfönster','37444f',.2,.2,('20262e',(3.,3.,1.5),.001))
glöd('Kyrkfönster','ffb562',1.5,(.16,.01,.04,.8,1.))
surface('Urtavla','f6efdc',.5)
glöd('Urtavla','ffe2ac',1.4,(.3,.0,.05,.9,1.))
foliage('Segel','f8f2e5',('ebe2cf',(1.5,1.5,1.5),.004))
for family,tones in (('Lind',('2c4a26','3d6130','52793a','6a9043','84a84f','9dba5f','b7cb74')),
                     ('Björk',('3d5b2b','557836','6f9340','8bab50','a7c264','c0d47d','d6e19a')),
                     ('Tall',('1f3a2b','2b4c34','3a6040','4c744b','628a58','7a9d68','93b07d'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


def ruta(rng, varm=False):
    return rutor[rng.choice((0,1,2,3,3,4,5) if varm else (0,0,0,1,1,1,2,3,3,4,5))]


# --- Building blocks -------------------------------------------------------------------------

def lokalt(q):
    """Camera-local coordinates of a point in the world."""
    return C*q.x-S*q.y, S*q.x+C*q.y, q.z


def syns(f, n, at=(0.,0.,0.), slack=3.):
    """Whether a surface with this local normal faces the camera."""
    x, d, z = lokalt(f.p(*at))
    a, b, c = lokalt(f.x*n[0]+f.d*n[1]+f.z*n[2])
    return a*(lens.x-x)+b*(lens.d-d)+c*(lens.z-z) > slack


def yta(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def platta(f, x, d, z, w, l, mat):
    f.face([(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def svarv(f, levels, mat, n=8, x=0., d=0., fas=None, lock=True):
    """Stack regular polygons given as (height, radius)."""
    fas = pi/n if fas is None else fas
    ring = [(cos(fas+2*pi*i/n),sin(fas+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lock else []),mat)


# The blocks of Stenstan as (east, east, south, south, height). A wall that another block hides gets no windows.
kvarter = []


def skymd(f, at):
    """Whether a point on a wall is hidden from every tab by a block in front of it."""
    x, d, z = lokalt(f.p(*at))
    e, s = karta(x,d)
    a, b, c = lens.x-x, lens.d-d, lens.z-z
    l = hypot(a,b)
    a, b, c = a/l, b/l, c/l
    de, ds = HALV*(b-a), HALV*(b+a)
    for e0,e1,s0,s1,h in kvarter:
        if e0-.4 < e < e1+.4 and s0-.4 < s < s1+.4:
            continue
        lo, hi = 0., 40.
        for p,q,v,w in ((e,de,e0+.8,e1-.8),(s,ds,s0+.8,s1-.8)):
            t = sorted(((v-p)/q,(w-p)/q))
            lo, hi = max(lo,t[0]), min(hi,t[1])
        if lo < hi and z+lo*c+.7 < h:
            return True
    return False


# --- Houses of stone -------------------------------------------------------------------------

HB, HV = 1.02, .83                      # the ground floor, and the storeys above it


def stil(vägg, botten, lister, tak, ram='Vit'):
    return dict(vägg=vägg,botten=botten,lister=lister,tak=tak,ram=ram)


stilar = (
    stil('Puts gul','Kvader ljus','List','Plåt svart'), stil('Tegel röd','Kvader grå','List','Skiffer'), stil('Puts grå','Kvader grå','List','Plåt svart'), stil('Puts kräm','Kvader ljus','List grå','Skiffer'),
    stil('Puts ockra','Kvader ljus','List','Plåt brun'), stil('Tegel brun','Kvader röd','Puts kräm','Plåt svart'), stil('Puts rosa','Kvader grå','List','Plåt grå'), stil('Puts vit','Kvader grå','List grå','Plåt svart'),
    stil('Puts grön','Kvader ljus','List','Skiffer'))


def fönster(g, x, z, w, h, rng, m, ut=0., varm=False, krön=None, fin=2):
    yta(g,x,-ut-.012,z,w+.1,h+.1,m['lister'])
    yta(g,x,-ut-.024,z,w,h,ruta(rng,varm))
    if fin:
        yta(g,x+.007,-ut-.034,z,.024,h,m['ram'])
        yta(g,x,-ut-.036,z+.17*h,w,.022,m['ram'])
    if fin > 1:
        g.box(x,-ut-.03,z-.5*h-.07,w+.15,.06,.035,m['lister'])
    if krön == 'tak':
        g.box(x,-ut-.04,z+.5*h+.09,w+.18,.08,.05,m['lister'])
    elif krön == 'spets':
        g.prism([(x-.5*w-.1,z+.5*h+.07),(x+.5*w+.1,z+.5*h+.07),(x,z+.5*h+.21)],-ut-.06,.06,m['lister'])


def båge(w, z0, z1, n=6):
    """The outline of a round-headed opening."""
    r = .5*w
    return [(-r,z0),(r,z0)]+[(r*cos(pi*i/n),z1-r+r*sin(pi*i/n)) for i in range(n+1)]


def skyltfönster(g, x, w, m, rng, port=False, hb=HB):
    """A shop window, or the arched door of the house."""
    if port:
        for k,(o,mat) in enumerate(((.05,m['lister']),(0.,'Ek'))):
            g.face([(x+u,-.014-.014*k,v) for u,v in båge(min(.46,w)+2*o,.1,.86*hb+o)],mat)
        yta(g,x,-.042,.52*hb,.2,.3,'Ruta 3')
        return
    yta(g,x,-.014,.48*hb,w+.05,.66*hb,'Järn')
    yta(g,x,-.028,.46*hb,w,.56*hb,rng.choice(('Ruta 2','Ruta 3','Ruta 4','Ruta 5','Ruta 1')))
    yta(g,x+.01,-.04,.46*hb,.02,.56*hb,'Järn')


def fasad(g, w, n, m, rng, *, gata=True, takt=.62, hb=HB, hv=HV, fin=2, port=None, markis=None, fri=(), kant=0., lyft=0.):
    """A front: shops below, storeys with windows above, string courses and a cornice. fri keeps bays clear for an oriel."""
    top = hb+(n-1)*hv+.1
    g.face([(-.5*w,0.,-.3),(.5*w,0.,-.3),(.5*w,0.,hb),(-.5*w,0.,hb)],m['botten'] if gata else m['vägg'])
    g.face([(-.5*w,0.,hb),(.5*w,0.,hb),(.5*w,0.,top),(-.5*w,0.,top)],m['vägg'])
    if not syns(g,(0.,-1.,0.),(0.,0.,1.)):
        return top
    k = max(1,round((w-.12)/takt))
    steg = (w-.2)/k
    port = rng.randrange(k) if port is None else port
    for i in range(k):
        x = (i-(k-1)*.5)*steg
        if gata and not skymd(g,(x,0.,.9*hb)):
            skyltfönster(g,x,steg-.15,m,rng,i == port,hb)
        elif not gata and not skymd(g,(x,0.,.9*hb)):
            fönster(g,x,.55*hb,.24,.38,rng,m,fin=min(fin,1))
        for j in range(1,n):
            z = hb+(j-.5)*hv+.02
            if i not in fri and (i,j) not in fri and not skymd(g,(x,0.,z+.2)):
                fönster(g,x,z,.27,.47 if j < 3 else .42,rng,m,krön=(None if fin < 2 or not gata else ('spets' if i%2 else 'tak') if j == 1 else 'tak' if j == 2 else None),fin=fin)
    if gata:
        g.box(0.,-.03,hb+.02+lyft,w-.008,.07,.08,m['lister'])
        if fin and n > 2:
            g.box(0.,-.018,hb+(n-2)*hv+lyft,w-.008,.045,.04,m['lister'])
        for s in (-1,1):                        # quoins
            for q in range(round((top-hb)/.17) if fin else 0):
                z = hb+.14+.17*q
                if z < top-.12 and not skymd(g,(s*(.5*w-.08),0.,z)):
                    b = .17 if q%2 else .11
                    yta(g,s*(.5*w-.5*b),-.012,z,b,.13,m['lister'])
    g.box(.5*kant,-.05,top-.05+lyft,w+kant-.008,.12,.1,m['lister'])
    if markis and gata:
        a, b, tone = markis
        g.face([(a,-.36,.68*hb),(b,-.36,.68*hb),(b,-.02,.86*hb),(a,-.02,.86*hb)],tone)
        g.face([(a,-.365,.6*hb),(b,-.365,.6*hb),(b,-.365,.68*hb),(a,-.365,.68*hb)],'Vit')
    return top


def fals(f, a, b, o, mat):
    """A standing seam from the eaves at a to b, o to either side."""
    lo, hi = ([(p[0]-o[0],p[1]-o[1],p[2]),(p[0],p[1],p[2]+.03),(p[0]+o[0],p[1]+o[1],p[2])] for p in (a,b))
    for k in (0,1):
        f.face([lo[k],lo[k+1],hi[k+1],hi[k]],mat)


def tak(f, x0, x1, d0, d1, z, steg, mat, valm=(False,False), gavel='Puts grå', falsar=.34):
    """A roof that rises in steps of (height, inset). valm says which ends lean back like the slopes, the others are fire walls."""
    ringar, l = [], .5*(d1-d0)
    for h,i in steg:
        i = min(i,l)
        a, b = x0+(i if valm[0] else 0.), x1-(i if valm[1] else 0.)
        if b-a < .06:
            c = .5*(a+b) if valm[0] and valm[1] else a if valm[1] else b
            a, b = c-.03, c+.03
        ringar.append((a,b,d0+i,d1-i,z+h))
    plåt = falsar and mat.startswith(('Plåt','Koppar'))
    for (a,b,p,q,u),(A,B,P,Q,U) in zip(ringar,ringar[1:]):
        spets = Q-P < .001
        f.face([(a,p,u),(b,p,u),(B,P,U),(A,P,U)],mat)
        f.face([(b,q,u),(a,q,u),(A,Q,U),(B,Q,U)],mat)
        f.face([(b,p,u),(b,q,u),(B,Q,U)]+([] if spets else [(B,P,U)]),mat if valm[1] else gavel)
        f.face([(a,q,u),(a,p,u),(A,P,U)]+([] if spets else [(A,Q,U)]),mat if valm[0] else gavel)
        if not plåt:
            continue
        n = max(1,round((x1-x0)/falsar))
        for k in range(n+1):
            x = x0+(x1-x0)*k/n
            t = min(1.,(x-a)/(A-a) if A-a > .001 else 1.,(b-x)/(b-B) if b-B > .001 else 1.)
            if t > .08 and a-.001 <= x <= b+.001:
                fals(f,(x,p,u),(x,p+(P-p)*t,u+(U-u)*t),(.015,0.),mat)
        for s,flag in ((1,valm[1]),(-1,valm[0])):
            if not flag or not syns(f,(s,0.,.5),(.5*(a+b),.5*(p+q),u)):
                continue
            c, e = (b,B) if s > 0 else (a,A)
            n = max(1,round((d1-d0)/falsar))
            for k in range(1,n):
                y = d0+(d1-d0)*k/n
                t = min(1.,(y-p)/(P-p) if P-p > .001 else 1.,(q-y)/(q-Q) if q-Q > .001 else 1.)
                if t > .08:
                    fals(f,(c,y,u),(c+(e-c)*t,y,u+(U-u)*t),(0.,s*.015),mat)
    a, b, p, q, u = ringar[-1]
    if q-p > .001:
        f.face([(a,p,u),(b,p,u),(b,q,u),(a,q,u)],mat)
    else:
        f.box(.5*(a+b),p,u+.01,b-a,.09,.04,mat)


def takkupa(f, x, d, z, m, rng, b=.4, h=.44, djup=.6, spets=True):
    """A dormer whose front stands at d, its foot at z."""
    f.box(x,d+.5*djup,z+.5*h,b,djup,h,m['vägg'])
    fönster(f.child(0.,d,0.),x,z+.54*h,.55*b,.62*h,rng,m,fin=1)
    r = .2 if spets else .1
    for s in (-1,1):
        f.face([(x+s*(.5*b+.06),d-.07,z+h-.01),(x+s*(.5*b+.06),d+djup+.1,z+h-.01),(x,d+djup+.1,z+h+r),(x,d-.07,z+h+r)][::s],m['tak'])
    f.face([(x-.5*b-.02,d-.02,z+h),(x+.5*b+.02,d-.02,z+h),(x,d-.02,z+h+r-.03)],m['lister'])


def skorsten(f, x, d, z, h, b=.24):
    f.box(x,d,z+.5*h,b,.8*b,h,'Skorstenstegel')
    f.box(x,d,z+h+.02,b+.06,.8*b+.06,.05,'Granit mörk')
    f.box(x,d,z+h+.08,.5*b,.4*b,.08,'Järn')


def hörntorn(f, x, d, r, z0, z1, m, rng, *, n=8, hatt='kon', plåt=None, fot=True, spira=.5, hb=HB, hv=HV):
    """A round tower on a corner, carried out from the first floor, with its own cap."""
    plåt = plåt or m['tak']
    if z0 > .1:
        svarv(f,[(z0-.42,.25*r),(z0-.2,.72*r),(z0,r)],m['lister'],n,x,d,lock=False)
    svarv(f,[(z0,r),(z1,r)],m['vägg'],n,x,d,lock=False)
    a = r*cos(pi/n)
    for i in range(n):
        g = f.child(x,d,0.,360.*i/n)
        if not syns(g,(0.,-1.,0.)):
            continue
        z = hb+.5*hv+.02 if z0 > .1 else .55*hb
        while z < z1-.3:
            if z > z0+.2 and not skymd(g,(0.,-a,z)):
                fönster(g,0.,z,.3*r,.44,rng,m,a,fin=1)
            z += hv if z > hb else hb+.5*hv+.02-z
    svarv(f,[(z1-.05,r),(z1,r+.08),(z1+.08,r+.1)],m['lister'],n,x,d)
    z = z1+.08
    if hatt == 'kon':
        rows = [(z,r+.07),(z+.5*r,.8*r),(z+2.6*r,.03)]
    elif hatt == 'lök':
        rows = [(z,.86*r),(z+.35*r,1.02*r),(z+.75*r,.98*r),(z+1.2*r,.66*r),(z+1.6*r,.3*r),(z+2.1*r,.09*r),(z+2.6*r,.03)]
    else:                                       # a bell with a lantern on top
        rows = [(z,r+.06),(z+.3*r,.98*r),(z+.75*r,.8*r),(z+1.05*r,.46*r),(z+1.2*r,.3*r)]
    svarv(f,rows,plåt,n,x,d)
    z = rows[-1][0]
    if hatt == 'klocka':
        svarv(f,[(z,.24*r),(z+.55*r,.24*r)],m['lister'],8,x,d)
        svarv(f,[(z+.5*r,.36*r),(z+.75*r,.28*r),(z+1.5*r,.03)],plåt,8,x,d)
        z += 1.45*r
    f.tube((x,d,z-.05),(x,d,z+spira),.014,'Järn',n=4)
    f.lump(x,d,z+.6*spira,.045,.045,.045,'Guld',n=6)
    return z+spira


def burspråk(g, x, m, rng, j0=1, j1=3, b=.9, ut=.27, krona='tak', hb=HB, hv=HV):
    """An oriel over the storeys j0 to j1-1 of a front."""
    z0, z1 = hb+(j0-1)*hv+.08, hb+(j1-1)*hv+.02
    g.box(x,-.5*ut,.5*(z0+z1),b,ut,z1-z0,m['vägg'])
    for k in range(3):
        c = 1.-.3*k
        g.box(x,-.5*ut*c,z0-.05-.09*k,b*c+.06,ut*c+.04*(k == 0),.09,m['lister'])
    for j in range(j0,j1):
        z = hb+(j-.5)*hv+.04
        for u in (-.24*b,.24*b):
            fönster(g,x+u,z,.25,.46,rng,m,ut,fin=1)
        for s in (-1,1):
            q = g.child(x+s*.5*b,-.5*ut,0.,s*90.)
            if syns(q,(0.,-1.,0.)):
                fönster(q,0.,z,.13,.46,rng,m,fin=0)
        g.box(x,-.5*ut-.01,hb+j*hv-.03,b+.05,ut+.05,.05,m['lister'])
    if krona == 'tak':
        g.face([(x-.5*b-.06,-ut-.06,z1+.02),(x+.5*b+.06,-ut-.06,z1+.02),(x+.3*b,0.,z1+.34),(x-.3*b,0.,z1+.34)],m['tak'])
        for s in (-1,1):
            g.face([(x+s*(.5*b+.06),-ut-.06,z1+.02),(x+s*(.5*b+.06),0.,z1+.02),(x+s*.3*b,0.,z1+.34)][::s],m['tak'])
    else:                                       # a balcony with a railing on top
        for q,l in ((g.child(x,-ut-.0,0.),b),(g.child(x+.5*b,-.5*ut,0.,90.),ut),(g.child(x-.5*b,-.5*ut,0.,-90.),ut)):
            q.box(0.,0.,z1+.26,l+.04,.03,.03,'Järn')
            for i in range(max(2,round(l/.09))+1):
                yta(q,l*(i/max(2,round(l/.09))-.5),0.,z1+.13,.012,.26,'Järn')


def gavel(g, x, z, b, h, m, rng, sort='svängd', djup=1.1):
    """An ornamental gable that stands on the cornice of a front, with its own roof behind."""
    a = .5*b
    if sort == 'trappa':
        kontur = [(-a,0.),(a,0.),(a,.3*h),(.66*a,.3*h),(.66*a,.58*h),(.33*a,.58*h),(.33*a,.84*h),(.16*a,h),(-.16*a,h),(-.33*a,.84*h),(-.33*a,.58*h),(-.66*a,.58*h),(-.66*a,.3*h),(-a,.3*h)]
    elif sort == 'spets':
        kontur = [(-a,0.),(a,0.),(a,.12*h),(0.,h),(-a,.12*h)]
    else:
        höger = [(a,.0),(a,.2*h),(.92*a,.34*h),(.74*a,.42*h),(.66*a,.52*h),(.62*a,.66*h),(.5*a,.76*h),(.3*a,.82*h),(.2*a,.9*h),(0.,h)]
        kontur = [(-a,0.)]+höger+[(-u,v) for u,v in höger[-2:0:-1]]
    mitt = [(x+u,z+v) for u,v in kontur]
    g.prism(mitt,-.05,.18,m['vägg'])
    n = len(mitt)
    for i in range(2,n):                        # a moulding along the edge
        (p,q),(u,v) = mitt[i-1], mitt[i]
        l = hypot(u-p,v-q)
        if l < .02 or i == n:
            continue
        g.beam((p,-.0,q),(u,-.0,v),.06,.2,m['lister'])
    g.box(x,-.03,z+.02,b+.1,.14,.07,m['lister'])
    for u in (-.22*b,0.,.22*b) if b > 1.3 else (0.,):
        fönster(g,x+u,z+.34*h,.2,.4,rng,m,.05,fin=1)
    svarv_ = [(x+.13*cos(2*pi*i/10),-.064,z+.7*h+.13*sin(2*pi*i/10)) for i in range(10)]
    g.face(svarv_,m['lister'])
    g.face([(x+.09*cos(2*pi*i/10),-.074,z+.7*h+.09*sin(2*pi*i/10)) for i in range(10)],'Ruta 2')
    for u,v in ((-a,.3*h),(a,.3*h),(0.,h)) if sort != 'spets' else ((0.,h),):
        g.box(x+u*.97,.02,z+v+.08,.1,.12,.16,m['lister'])
        g.lump(x+u*.97,.02,z+v+.22,.06,.06,.08,m['lister'],n=6)
    for s in (-1,1):
        g.face([(x+s*.9*a,.1,z+.18*h),(x+s*.9*a,djup,z+.18*h),(x,djup,z+.8*h),(x,.1,z+.8*h)][::s],m['tak'])


def stenhus(f, w, l, n, m, rng, *, gata=True, hörn=False, takt=.62, hb=HB, hv=HV, taktyp='mansard', resning=1.1, kupor=None, skorstenar=1, fin=2, port=None, markis=None, fri=()):
    """A house in a row. Its front looks north or west, hörn gives it a second one on its right-hand side."""
    top = fasad(f,w,n,m,rng,gata=gata,takt=takt,hb=hb,hv=hv,fin=fin,port=port,markis=markis,fri=fri,kant=.1 if hörn else 0.)
    if hörn:
        fasad(f.child(.5*w,.5*l,0.,90.),l,n,m,rng,takt=takt,hb=hb,hv=hv,fin=fin,port=-1,lyft=.004)
    else:
        f.face([(.5*w,0.,-.2),(.5*w,l,-.2),(.5*w,l,top),(.5*w,0.,top)],'Puts grå')
    f.face([(-.5*w,l,-.2),(-.5*w,0.,-.2),(-.5*w,0.,top),(-.5*w,l,top)],'Puts grå')
    f.face([(.5*w,l,-.2),(-.5*w,l,-.2),(-.5*w,l,top),(.5*w,l,top)],m['vägg'])
    r = resning
    steg = {'mansard':[(0.,-.1),(.62*r,.24),(r,.5*l)],'sadel':[(0.,-.12),(.9*r,.5*l)],'brant':[(0.,-.1),(.8*r,.34),(1.15*r,.5*l)]}[taktyp]
    tak(f,-.5*w,.5*w,0.,l,top,steg,m['tak'],(False,hörn),falsar=.34 if fin else 0)
    kupor = (max(1,round(w/1.3)) if taktyp != 'sadel' else 0) if kupor is None else kupor
    for i in range(kupor):
        x = ((i+.5)/kupor-.5)*(w-(.5 if hörn else 0.))-(.2 if hörn else 0.)
        if not skymd(f,(x,0.,top+.5)):
            takkupa(f,x,.06,top+.1,m,rng,spets=i%2 == 0 or kupor < 3)
    if hörn and taktyp != 'sadel' and l > 2.2:
        takkupa(f.child(.5*w,.5*l,0.,90.),0.,.06,top+.1,m,rng)
    for i in range(skorstenar):
        skorsten(f,(.36 if i else -.3)*w,.62*l,top+.55*r,.75*r)
    return top


def dela(längd, rng, lo, hi):
    """Cut a frontage into plots."""
    n = max(1,round(längd/(.5*(lo+hi))))
    v = [rng.uniform(.8,1.2) for _ in range(n)]
    return [längd*q/sum(v) for q in v]


def bygg(namn, e0, e1, s0, s1, rng, *, n=4, djup=2.9, fin=2, stil0=None, rad=(3.1,4.4), norr=True, väster=True, söder=True):
    """A block: houses along its north and its west street, plain backs to the yard on the other two sides."""
    sist = [None]
    def m():
        while True:
            k = rng.randrange(len(stilar))
            if k != sist[0]:
                sist[0] = k
                return stilar[k]
    tyger = ('Röd','Vit','Marin','Grön','Beige','Orange')
    for gata,s in ((True,s0),(False,s1-djup)):
        if not (norr if gata else söder):
            continue
        e = e0
        for i,w in enumerate(dela(e1-e0,rng,*rad)):
            f = plats(namn,e+.5*w,s)
            q = stil0 if stil0 and i == 0 and gata else m()
            v = n if gata else max(2,n-1)
            stenhus(f,w,djup,v,q,rng,gata=gata,hörn=i == 0,fin=fin if gata else min(fin,1),taktyp=rng.choice(('mansard','mansard','brant','sadel')),resning=rng.uniform(.95,1.2),skorstenar=rng.choice((1,1,2)),
                          markis=(-.45*w,.1*w,rng.choice(tyger)) if gata and rng.random() < .6 else None)
            e += w
    for gata,e in ((True,e0),(False,e1-djup)):
        if gata and not väster:
            continue
        s = s0+djup
        for w in dela(s1-s0-2*djup,rng,*rad):
            f = plats(namn,e,s+.5*w,turn=90.)
            stenhus(f,w,djup,n if gata else max(2,n-1),m(),rng,gata=gata,fin=fin if gata else min(fin,1),taktyp=rng.choice(('mansard','brant','sadel')),resning=rng.uniform(.95,1.2),
                    markis=(-.1*w,.45*w,rng.choice(tyger)) if gata and rng.random() < .5 else None)
            s += w


def räcke(q, l, z, h, d=0., mat='Järn', steg=.1):
    """An iron railing of length l along x, its foot at z."""
    q.box(0.,d,z+h,l,.035,.03,mat)
    q.box(0.,d,z+.05,l,.025,.025,mat)
    n = max(2,round(l/steg))
    for i in range(n+1):
        yta(q,l*(i/n-.5),d,z+.5*h,.016,h,mat)


def balkong(g, x, z, b, ut, m, h=.27):
    g.box(x,-.5*ut,z-.04,b,ut,.08,m['lister'])
    for s in (-1,1):
        g.box(x+s*.36*b,-.35*ut,z-.15,.09,.6*ut,.15,m['lister'])
    räcke(g.child(x,-ut+.02,0.),b,z,h)
    for s in (-1,1):
        räcke(g.child(x+s*(.5*b-.02),-.5*ut,0.,s*90.),ut,z,h)


def risalit(g, x, b, ut, n, m, rng, hb=HB, hv=HV, rader=3):
    """A projecting middle with pilasters, tall arched windows on the first floor and a balcony."""
    top = hb+(n-1)*hv+.1
    g.box(x,-.5*ut+.01,.5*hb-.1,b+.08,ut+.06,hb+.2,m['botten'])
    g.box(x,-.5*ut+.01,.5*(hb+top),b,ut+.02,top-hb,m['vägg'])
    steg = b/rader
    for i in range(rader):
        u = x+(i-(rader-1)*.5)*steg
        skyltfönster(g.child(0.,-ut-.02,0.),u,steg-.14,m,rng,i == rader//2,hb)
        for j in range(1,n):
            z = hb+(j-.5)*hv+.02
            if j == 1:
                for o,mat,k in ((.05,m['lister'],0),(0.,ruta(rng,True),1)):
                    g.face([(u+a,-ut-.012-.012*k,c) for a,c in båge(.3+2*o,z-.33-o,z+.3+o)],mat)
                yta(g,u+.006,-ut-.034,z-.06,.024,.54,m['ram'])
                yta(g,u,-ut-.036,z+.1,.3,.022,m['ram'])
            else:
                fönster(g,u,z,.28,.45,rng,m,ut,krön='tak')
    for i in range(rader+1):
        g.box(x+(i-.5*rader)*steg*.985,-ut-.02,.5*(hb+top)+.03,.1,.05,top-hb-.1,m['lister'])
    g.box(x,-ut-.03,hb+.02,b+.12,.08,.09,m['lister'])
    g.box(x,-ut-.05,top-.05,b+.16,.14,.12,m['lister'])
    balkong(g,x,hb+.09,b-.1,ut+.3,m)
    return top


# --- The palace with the tower ---------------------------------------------------------------

kvarter += [(4.2,10.4,-15.,-6.6,3.7), (6.7,10.,-4.,4.,3.8), (-4.5,4.5,6.2,14.4,3.6), (6.7,11.2,6.2,14.4,2.9), (-25.,-15.5,-15.,-6.6,3.7), (-37.,-27.4,-15.,-6.6,3.7), (-49.,-39.4,-15.,-6.6,3.7),
            (-25.,-15.5,-4.,4.2,3.7), (-37.,-27.4,-4.,4.2,3.7), (-25.,-15.5,6.2,14.4,2.9)]


def tornpalats():
    """The eye-catcher at the east side of the square: a long front in the evening sun with a spired tower at its south end."""
    rng = Random(11)
    m = stil('Puts halmgul','Kvader ljus','List','Skiffer')
    f = plats('Tornpalatset',6.7,0.,turn=90.)       # x runs south along the square
    w, l, n, hb, hv = 8., 3.3, 4, 1.08, .86
    mitt, sido = {5,6,7}, {(i,j) for i in (2,3,9,10) for j in (1,2)}
    top = fasad(f,w,n,m,rng,takt=.62,hb=hb,hv=hv,port=6,fri=mitt|sido|{0,12})
    fasad(f.child(-.5*w,.5*l,0.,-90.),l,n,m,rng,hb=hb,hv=hv,port=2,lyft=.004)
    f.face([(.5*w,0.,-.2),(.5*w,l,-.2),(.5*w,l,top),(.5*w,0.,top)],m['vägg'])
    f.face([(.5*w,l,-.2),(-.5*w,l,-.2),(-.5*w,l,top),(.5*w,l,top)],m['vägg'])
    tak(f,-.5*w,.5*w,0.,l,top,[(0.,-.1),(.78,.3),(1.3,.5*l)],m['tak'],(True,True))
    risalit(f,0.,1.95,.16,n,m,rng,hb,hv)
    gavel(f.child(0.,-.16,0.),0.,top+.02,2.1,1.55,m,rng,'svängd',1.6)
    for x in (-2.12,2.12):
        burspråk(f,x,m,rng,1,3,1.12,.3,'balkong',hb,hv)
        gavel(f,x,top+.02,1.22,1.05,m,rng,'trappa',1.2)
    for x in (-3.0,-1.3,1.3):
        takkupa(f,x,.1,top+.12,m,rng)
    for x,d in ((-3.1,.55),(-1.1,.5),(1.55,.55)):
        skorsten(f,x,d*l,top+1.,.7,.3)
    for a,b,tone in ((-3.3,-1.3,'Röd'),(1.3,2.6,'Röd')):    # awnings
        f.face([(a,-.44,.66*hb),(b,-.44,.66*hb),(b,-.02,.88*hb),(a,-.02,.88*hb)],tone)
        f.face([(a,-.445,.57*hb),(b,-.445,.57*hb),(b,-.445,.66*hb),(a,-.445,.66*hb)],'Vit')
    hörntorn(f,-3.86,.16,.6,hb+.1,top+.5,m,rng,hatt='lök',plåt='Plåt svart',spira=.55,hb=hb,hv=hv)

    # The tower
    x, d, r, k = 3.72, .3, .98, 12
    a = r*cos(pi/k)
    svarv(f,[(-.2,r+.09),(.28,r+.09),(.3,r+.04),(hb,r+.04)],m['botten'],k,x,d,lock=False)
    svarv(f,[(hb-.04,r+.1),(hb+.07,r+.1),(hb+.09,r)],m['lister'],k,x,d,lock=False)
    svarv(f,[(hb,r),(5.02,r)],m['vägg'],k,x,d,lock=False)
    for z in (hb+hv,hb+2*hv,top):
        svarv(f,[(z-.04,r),(z-.03,r+.05),(z+.04,r+.05),(z+.05,r)],m['lister'],k,x,d,lock=False)
    svarv(f,[(4.9,r),(4.94,r+.1),(5.05,r+.17),(5.1,r+.17)],m['lister'],k,x,d)
    svarv(f,[(5.1,.84),(6.02,.84)],m['vägg'],k,x,d,lock=False)
    svarv(f,[(5.98,.84),(6.02,.96),(6.13,1.05),(6.17,1.05)],m['lister'],k,x,d)
    for i in range(k):
        g = f.child(x,d,0.,360.*i/k)
        if not syns(g,(0.,-1.,0.)):
            continue
        if i%2 == 0:
            g.face([(u,-a-.055,z) for u,z in båge(.34,.08,.84*hb)],'Järn')
            g.face([(u,-a-.066,z) for u,z in båge(.27,.12,.8*hb)],ruta(rng,True))
        for j in (1,2,3):
            if i%2 == 0:
                fönster(g,0.,hb+(j-.5)*hv+.02,.27,.48,rng,m,a,krön='tak' if j < 3 else None)
        if i%2 == 0:                            # a round window below the cornice
            for o,q,mat in ((.17,.012,m['lister']),(.12,.024,'Kyrkfönster')):
                g.face([(o*cos(2*pi*c/10),-a-q,4.52+o*sin(2*pi*c/10)) for c in range(10)],mat)
        b = .84*cos(pi/k)                       # the lantern room with its arches
        g.face([(u,-b-.012,z) for u,z in båge(.33,5.22,5.93)],m['lister'])
        g.face([(u,-b-.024,z) for u,z in båge(.25,5.24,5.88)],'Kyrkfönster')
        yta(g,.012,-b-.034,5.54,.02,.6,m['ram'])
        g = f.child(x,d,0.,360.*(i+.5)/k)
        g.box(0.,-.86,5.56,.07,.07,.82,m['lister'])
    svarv(f,[(6.17,1.09),(6.34,.93),(6.62,.7),(6.98,.5),(7.44,.33),(7.94,.19),(8.42,.075),(8.56,.03)],'Plåt svart',k,x,d)
    for i in range(4):                          # small dormers around the foot of the spire
        g = f.child(x,d,0.,90.*i)
        g.box(0.,-.62,6.55,.19,.34,.3,m['lister'])
        g.face([(u,-.8,z) for u,z in båge(.11,6.46,6.67)],'Kyrkfönster')
        for s in (-1,1):
            g.face([(s*.125,-.82,6.69),(s*.125,-.3,6.69),(0.,-.3,6.86),(0.,-.82,6.86)][::s],'Plåt svart')
        g.face([(-.1,-.795,6.7),(.1,-.795,6.7),(0.,-.795,6.84)],m['lister'])
        q = f.child(x,d,0.,45.+90.*i)
        q.tube((0.,-.96,6.1),(0.,-.96,6.4),.055,m['lister'],.03,n=6)
        q.lump(0.,-.96,6.43,.045,.045,.055,'Guld',n=6)
    f.lump(x,d,8.62,.085,.085,.085,'Guld',n=8)
    f.tube((x,d,8.62),(x,d,8.94),.016,'Guld',n=5)
    f.prism([(x-.02,8.8),(x+.2,8.82),(x+.2,8.92),(x-.02,8.88)],d-.006,.012,'Guld')
    f.light('Tornbelysning',(3.9,-2.6,.2),95.,.25,'ffc27a',(3.72,.3,4.6))
    f.light('Fasadbelysning',(-1.4,-3.,.2),80.,.3,'ffbf78',(-1.2,0.,2.6))


def södra():
    """The south side of the square: a brick palace with a stepped gable, and one of grey stone with a dome on its corner."""
    rng = Random(12)
    m = stil('Tegel röd','Kvader grå','List','Skiffer')
    f = plats('Södra palatsen',2.35,6.2)
    top = stenhus(f,4.3,2.9,4,m,rng,fri={(i,j) for i in (2,3,4) for j in (1,2)},kupor=0,port=3,taktyp='brant',resning=1.05,skorstenar=2)
    for z in (HB+.42*HV,HB+1.42*HV,HB+2.42*HV):  # bands of pale stone in the brick
        f.box(0.,-.006,z,4.28,.012,.07,'List')
    burspråk(f,0.,m,rng,1,3,1.5,.3,'balkong')
    gavel(f,0.,top+.02,2.,1.5,m,rng,'trappa',1.4)
    for x in (-1.55,1.55):
        takkupa(f,x,.08,top+.1,m,rng)
    m = stil('Kvader grå','Kvader grå','List grå','Koppar')
    f = plats('Södra palatsen',-2.15,6.2)
    top = stenhus(f,4.7,2.9,4,m,rng,hörn=True,kupor=3,port=2,taktyp='mansard',resning=1.05,fri={(5,1),(5,2)})
    hörntorn(f,2.2,.16,.62,HB+.08,top+.4,m,rng,hatt='klocka',plåt='Koppar',spira=.5)
    bygg('Södra kvarteret',-4.5,4.5,6.2,14.4,rng,n=3,norr=False)
    bygg('Kvarteret vid kajen',6.7,11.2,6.2,14.4,Random(13),n=3,djup=2.2)


def norra():
    """The block between the park and the harbour, its bay windows in the evening sun."""
    rng = Random(14)
    bygg('Norra kvarteret',4.2,10.4,-15.,-6.6,rng,djup=2.6,väster=False,söder=False,stil0=stilar[3],rad=(2.8,3.4))
    stenhus(plats('Norra kvarteret',8.6,-9.2),3.6,2.6,3,stilar[1],rng,gata=False,fin=1)
    m = stilar[6]
    f = plats('Norra kvarteret',4.2,-10.95,turn=90.)
    top = stenhus(f,2.9,2.6,4,m,rng,fri={(i,j) for i in (1,2,3) for j in (1,2)},kupor=0,port=2)
    burspråk(f,0.,m,rng,1,3,1.3,.28)
    gavel(f,0.,top+.02,1.7,1.25,m,rng,'svängd')
    m = stilar[8]
    f = plats('Norra kvarteret',4.2,-8.05,turn=90.)
    top = stenhus(f,2.9,2.6,4,m,rng,hörn=True,kupor=2,port=1,taktyp='brant')
    hörntorn(f,1.36,.1,.5,HB+.06,top+.35,m,rng,hatt='kon',plåt='Skiffer')
    hörntorn(plats('Norra kvarteret',4.3,-14.9),0.,0.,.5,HB+.06,3.95,stilar[3],rng,hatt='lök',plåt='Koppar')


group('01  •  Stora torget')
tornpalats()
södra()
group('02  •  Kvarteren')
norra()
for i,(e0,e1,s0,s1,n) in enumerate(((-25.,-15.5,-15.,-6.6,4),(-37.,-27.4,-15.,-6.6,4),(-49.,-39.4,-15.,-6.6,4),(-25.,-15.5,-4.,4.2,4),(-37.,-27.4,-4.,4.2,4),(-25.,-15.5,6.2,14.4,3),(-37.,-27.4,6.2,14.4,3))):
    bygg('Västra kvarteret %d'%(i+1),e0,e1,s0,s1,Random(20+i),n=n,fin=2 if i in (0,3) else 1,stil0=stilar[(4,1,6,2,0,5,3)[i]])
for namn,e,s,z,m,hatt in (('Västra kvarteret 1',-15.65,-14.85,3.95,stilar[0],'lök'),('Västra kvarteret 1',-24.85,-14.85,3.9,stilar[4],'kon'),('Västra kvarteret 2',-27.55,-14.85,3.9,stilar[1],'kon'),
                          ('Västra kvarteret 4',-15.65,-3.85,3.9,stilar[2],'klocka'),('Västra kvarteret 5',-27.55,-3.85,3.9,stilar[5],'lök')):
    hörntorn(plats(namn,e,s),0.,0.,.52,HB+.06,z,m,Random(round(-10*e)),hatt=hatt,plåt='Koppar' if hatt == 'klocka' else None)


# --- Ground ----------------------------------------------------------------------------------

def golv(name, e0, e1, s0, s1, lyft, mat, steg=1.4):
    """A piece of ground in the street grid."""
    n, m = max(1,round((s1-s0)/steg)), max(1,round((e1-e0)/steg))
    def p(i, j):
        x, d = stad(e0+(e1-e0)*j/m,s0+(s1-s0)*i/n)
        return xyz(x,d,mark(x,d)+lyft*skala(d))
    return grid_mesh(name,n,m,p,mat)


def mjukt(points, n=8):
    """A smooth line through (x, d) points."""
    v = [tuple(2*a-b for a,b in zip(points[0],points[1])),*points,tuple(2*a-b for a,b in zip(points[-1],points[-2]))]
    out = []
    for a,b,c,e in zip(v,v[1:],v[2:],v[3:]):
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,e)))
    return out+[tuple(points[-1])]


def stig(points, bredd, lyft, mat='Grus', name='Gravel', n=8):
    """A path that follows the ground."""
    way = mjukt(points,n)
    def p(i, j):
        (a,b), (c,e) = way[max(0,j-1)], way[min(len(way)-1,j+1)]
        l = hypot(c-a,e-b)
        x, d = way[j]
        q = (i/3-.5)*bredd
        x, d = x+(e-b)/l*q, d-(c-a)/l*q
        return xyz(x,d,mark(x,d)+lyft*skala(d))
    grid_mesh(name,3,len(way)-1,p,mat)


def norrstrand(x):
    """Where the north bank of the river meets the water."""
    return HALV*2*NORR-(x-TX)


group('03  •  Gator och parker')
golv('Road bed',-54.,12.,SOR,16.6,0.,'Gatsten')
golv('Road bed',-34.,11.,16.5,22.,-.02,'Gatsten',1.2)
golv('Road bed',-30.,2.,22.,32.,-.02,'Gatsten',1.2)
golv('Road bed',-54.,11.,-17.1,-15.75,.016,'Asfalt',3.)
golv('Hand-laid limestone paving',-54.,-14.7,-15.75,-14.95,.026,'Trottoar',3.)
golv('Hand-laid limestone paving',4.2,11.,-15.75,-14.95,.026,'Trottoar',3.)
for e0,e1 in ((-27.1,-25.3),(-39.1,-37.3)):
    golv('Road bed',e0,e1,-15.7,16.,.012,'Asfalt',3.)
for e0,e1 in ((-14.7,-13.1),(-6.9,-5.3)):       # the Esplanade
    golv('Road bed',e0,e1,-15.7,16.4,.02,'Asfalt',2.)
for e0,e1 in ((-15.55,-14.8),(-5.2,-4.45)):
    golv('Hand-laid limestone paving',e0,e1,-14.95,-6.6,.03,'Trottoar',2.)
for s0,s1 in ((-14.6,-7.2),(-3.4,3.6),(6.8,15.)):
    golv('Gravel',-13.,-7.,s0,s1,.03,'Grus')
    for e0,e1 in ((-13.,-11.7),(-8.3,-7.)):
        golv('Continuous park',e0,e1,s0 if s0 > -14. else -10.9,s1,.044,'Gräs',.7)
golv('Open forum',-4.4,4.4,-3.9,3.9,.022,'Torgsten')
golv('Hand-laid limestone paving',-1.5,1.5,-1.5,1.5,.036,'Trottoar')
for e0,e1,s0,s1 in ((-4.4,4.4,-3.98,-3.72),(-4.4,4.4,3.72,3.98),(-4.42,-4.16,-3.7,3.7),(4.16,4.42,-3.7,3.7)):
    golv('Quay coping',e0,e1,s0,s1,.03,'Granit')
golv('Hand-laid limestone paving',-4.4,4.2,-14.95,-6.7,.024,'Trottoar')
golv('Continuous park',-4.,3.7,-14.3,-7.3,.04,'Gräs',.7)
stig([(stad(-4.,-10.8)),(stad(-.2,-10.8)),(stad(3.7,-10.8))],.9,.054)
stig([(stad(-.2,-14.3)),(stad(-.2,-10.8)),(stad(-.2,-7.3))],.9,.062)

# Norra Berget: the lawn begins far below the picture
nära = -80.
def slänt(i, j):
    x = -27.+54.*i/84
    d = nära+(norrstrand(x)+.06-nära)*(j/72)**.94
    return xyz(x,d,mark(x,d))
grid_mesh('Continuous park',84,72,slänt,'Gräs')


# --- The river, the harbour and the bay ------------------------------------------------------

def vatten():
    """One sheet of water from the river to the horizon, with lanes of wind, wakes and the path of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('1b4a63')
    ramp.color_ramp.elements[1].color = color('37748d')

    def känn(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']

    def räkna(op, a, b):
        node = add('ShaderNodeMath')
        node.operation = op
        for socket,v in zip(node.inputs,(a,b)):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node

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
    mix = add('ShaderNodeMixRGB')
    link(känn('Vind'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('8db8c9')
    link(mix.outputs[0],bs.inputs['Base Color'])
    delar = []                              # the sun sets on one side and rises on the other, each with a path of its own
    for label,share in (('Kväll',dict(evening=1.1,dusk=.14)),('Morgon',dict(dawn=.8))):
        node = räkna('MULTIPLY',känn(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        delar.append(node.outputs[0])
    link(räkna('MULTIPLY',räkna('ADD',*delar).outputs[0],korn((2.,2.,1.),.48,.66)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    vit, yt = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    vit.inputs[0].default_value = color('f2fbfa')
    link(räkna('MULTIPLY',känn('Skum'),korn((5.2,5.2,1.),.2,.6)).outputs[0],yt.inputs[0])
    link(bs.outputs[0],yt.inputs[1])
    link(vit.outputs[0],yt.inputs[2])
    link(yt.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    fält = {'Skum':[],'Vind':[],'Kväll':[],'Morgon':[]}
    djup = [-55.+.55*j for j in range(110)]
    while djup[-1] < SLUT:
        djup.append(min(SLUT,djup[-1]+.36+.0165*max(0.,djup[-1]+5.)))
    nx, mynning = 120, HALV*(SOR+KAJ)

    def p(i, j):
        d = djup[j]
        half = (25.2+.06*max(0.,d))/lens.scale(d,hav(d))
        väst = norrstrand(0.)-d                 # the north bank at this depth
        lo, hi = (väst-.12,HALV*2*SOR+TX-d+.12) if d < mynning else (max(-half,väst-.12),strand(d)+.25)
        x = lo+(hi-lo)*i/nx
        k = skala(d)
        roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
        skum = 0.
        for a,b,yaw,l,power in farkoster:
            c, s = cos(radians(yaw)), sin(radians(yaw))
            back, side = -((x-a)*c+(d-b)*s)-.2*l, abs((d-b)*c-(x-a)*s)
            if back > -.6*l and side < 2.*l:
                q = max(0.,back)
                rim = exp(-((side-.13*l-.2*q)/(.07+.03*q))**2)*(back > 0. or side > .1*l)
                skum = max(skum,power*(rim+.9*exp(-(side/(.1*l+.04*q))**2)*(back > 0.))*exp(-q/(1.8*l+1.)))
        borta, u = min(1.,max(0.,(d-8.)/60.)), x*lens.scale(d,hav(d))
        fält['Skum'].append(min(1.,skum))
        fält['Vind'].append(max(0.,min(.62,(.06+.3*borta)*(.5+.5*sin(.42*d+.9*sin(.11*x+.4)+.07*x)*cos(.23*d-.05*x+1.))+.04*borta)))
        for label,plats_ in (('Kväll',sunset),('Morgon',sunrise)):
            fält[label].append(exp(-((u-plats_)/(.9+.022*max(0.,100.-d)))**2)*min(1.,max(0.,(d-6.)/30.)))
        lugn = .4 if d < mynning else 1.
        z = lugn*k*(.012*sin(.8*x+3.3*d+roll)+.008*cos(.947*x-5.2*d+.67*roll))+.02*fält['Skum'][-1]
        return xyz(x,d,hav(d)+z)
    ob = grid_mesh('Fjärden',nx,len(djup)-1,p,'Fjord')
    for label,values in fält.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


farkoster = []                              # boats under way as (x, d, bearing, length, strength of the wake)

group('04  •  Kajer och broar')
broar = ((-13.5,-6.5,1),(-22.7,-21.3,0),(6.4,7.8,0))    # as (east, east, whether it carries cars)


def kajer():
    m, k, r = Frame('Kajmurar'), Frame('Quay coping'), Frame('Kajräcken')
    # The south quay turns its wall to the viewer, the north one only shows its edge.
    fria, e = [], -56.
    for a,b,_ in sorted(broar):
        fria.append((e,a))
        e = b
    fria.append((e,KAJ))
    x, d = stad(-22.,SOR)
    g = m.child(x,d,0.,-45.)
    g.face([(-(KAJ+22.),0.,-1.1),(34.,0.,-1.1),(34.,0.,-.02),(-(KAJ+22.),0.,-.02)],'Kvader grå')
    for s,side in ((SOR,1.),(NORR,-1.)):
        for a,b in fria:
            l = b-a
            x, d = stad(.5*(a+b),s+.1*side)
            k.child(x,d,0.,-45.).box(0.,0.,.0,l,.34,.16,'Granit')
            q = r.child(*stad(.5*(a+b),s+.16*side),.08,-45.)
            räcke(q,l,0.,.3,steg=.32)
            for i in range(round(l/1.6)+1):
                q.box(l*(i/max(1,round(l/1.6))-.5),0.,.17,.05,.05,.38,'Järn')
    # Along the harbour, and the shore beyond it
    for s in range(-17,14):
        x, d = stad(KAJ-.1,s+.5)
        k.child(x,d,mark(x,d),45.).box(0.,0.,.0,1.02,.34,.16,'Granit')
    ds = [18.4+.8*i for i in range(61)]
    for a,b in zip(ds,ds[1:]):
        p, q = strand(a), strand(b)
        za, zb, ka, kb = town.base(a), town.base(b), skala(a), skala(b)
        m.face([(p,a,hav(a)-.3*ka),(p,a,za+.06*ka),(q,b,zb+.06*kb),(q,b,hav(b)-.3*kb)],'Kvader grå')
        k.face([(p-.04,a,za+.07*ka),(p+.42*ka,a,za+.07*ka),(q+.42*kb,b,zb+.07*kb),(q-.04,b,zb+.07*kb)],'Granit')


def valv(x, l, n, pelare=.34, höjd=.62, topp=lambda x: 0.):
    """The lower edge of n arches over the length l at x."""
    b = l/n
    i = min(n-1,max(0,int((x+.5*l)/b)))
    q = (x+.5*l-(i+.5)*b)/(.5*(b-pelare))
    return VATTEN-.35 if abs(q) >= 1. else VATTEN-.12+höjd*sqrt(1.-q*q)


def storbron(e0, e1):
    """The Esplanade on two low arches of stone."""
    f = plats('Storbron',.5*(e0+e1),.5*(SOR+NORR),turn=90.)     # x runs south over the river, the front looks west
    l, w, n = SOR-NORR+.5, e1-e0, 40
    rygg = lambda x: .3*cos(pi*x/(l+1.4))**2
    f = f.child(0.,-.5*w,0.)
    xs = [l*(i/n-.5) for i in range(n+1)]
    for a,b in zip(xs,xs[1:]):
        p, q = valv(a,l,2), valv(b,l,2)
        for mat,lo,hi,d in (('Kvader ljus',(p,q),(rygg(a)-.02,rygg(b)-.02),0.),('Granit',(rygg(a)-.02,rygg(b)-.02),(rygg(a)+.07,rygg(b)+.07),-.06)):
            f.face([(a,d,lo[0]),(b,d,lo[1]),(b,d,hi[1]),(a,d,hi[0])],mat)
        f.face([(a,-.06,rygg(a)+.07),(b,-.06,rygg(b)+.07),(b,.3,rygg(b)+.07),(a,.3,rygg(a)+.07)],'Granit')
        f.face([(a,0.,p),(a,w,p),(b,w,q),(b,0.,q)],'Granit mörk')
        f.face([(b,w,q),(a,w,p),(a,w,rygg(a)-.02),(b,w,rygg(b)-.02)],'Kvader ljus')
        f.face([(b,w+.06,rygg(b)-.02),(a,w+.06,rygg(a)-.02),(a,w+.06,rygg(a)+.07),(b,w+.06,rygg(b)+.07)],'Granit')
        f.face([(a,w-.3,rygg(a)+.07),(b,w-.3,rygg(b)+.07),(b,w+.06,rygg(b)+.07),(a,w+.06,rygg(a)+.07)],'Granit')
    # Pale stone at the springing line and a small pool of reflected light
    # under each vault, where the dark river used to lose its bank.
    for c in (-l*.25,l*.25):
        def sten(j, r):
            a = pi*j/13
            return c+(1.2+r)*cos(a),-.033,VATTEN-.12+(.62+r)*sin(a)
        lamp('Broljus',f.p(c,.13,VATTEN+.25),9.,.16,'ffc989').visible_glossy = False
        for i in range(13):
            f.face([sten(i,.012),sten(i,.129),sten(i+1,.129),sten(i+1,.012)],'Granit' if i%3 else 'Kvader grå')
    svarv(f,[(VATTEN-.22,.245),(-.09,.227),(-.05,.26),(-.015,.26),(.19,.07)],'Granit',10,d=.035)
    for d in (.06,w-.06):                       # balustrades
        m = 18
        for i in range(m+1):
            x = l*(i/m-.5)
            f.box(x,d,rygg(x)+.2,.1,.1,.28,'Kvader ljus') if i%6 else f.box(x,d,rygg(x)+.24,.24,.24,.5,'Kvader ljus')
        for a,b in zip(xs,xs[1:]):
            f.beam((a,d,rygg(a)+.36),(b,d,rygg(b)+.36),.06,.16,'Granit')
    e, s = .5*(e0+e1), .5*(SOR+NORR)
    def väg(name, a, b, lyft, mat):
        def p(i, j):
            x = (l+1.4)*(i/14-.5)
            o = a+(b-a)*j
            X, D = stad(e0+o,s+x)
            return xyz(X,D,rygg(x)+lyft)
        grid_mesh(name,14,1,p,mat)
    väg('Road bed',.0,w,.02,'Gatsten')
    väg('Hand-laid limestone paving',.14,1.,.06,'Trottoar')
    väg('Hand-laid limestone paving',w-1.,w-.14,.06,'Trottoar')


def gångbro(e0, e1, mat='Vit'):
    """A humped footbridge with a white railing."""
    f = plats('Gångbroarna',.5*(e0+e1),.5*(SOR+NORR),turn=90.).child(0.,-.5*(e1-e0),0.)
    l, w, n = SOR-NORR+1.2, e1-e0, 20
    z = lambda x: .06+.6*cos(pi*x/l)**1.
    xs = [l*(i/n-.5) for i in range(n+1)]
    for a,b in zip(xs,xs[1:]):
        f.face([(a,0.,z(a)),(b,0.,z(b)),(b,w,z(b)),(a,w,z(a))],'Trä')
        f.face([(a,-.02,z(a)-.16),(b,-.02,z(b)-.16),(b,-.02,z(b)+.03),(a,-.02,z(a)+.03)],mat)
        for d in (.02,w-.02):
            f.beam((a,d,z(a)+.42),(b,d,z(b)+.42),.04,.05,mat)
            f.beam((a,d,z(a)+.05),(b,d,z(b)+.41),.022,.02,mat)
            f.beam((a,d+.012,z(a)+.41),(b,d+.012,z(b)+.05),.022,.02,mat)
    for i in range(0,n+1,2):
        for d in (.02,w-.02):
            f.box(xs[i],d,z(xs[i])+.22,.05,.06,.46,mat)
            if i%4 == 0:
                f.lump(xs[i],d,z(xs[i])+.5,.047,.047,.058,'Lykta',n=6)
    lamp('Gångbroljus',f.p(0.,.65,1.26),18.,.2,'ffd6a3').visible_glossy = False


kajer()
for e0,e1,bilar in broar:
    storbron(e0,e1) if bilar else gångbro(e0,e1)


# --- Gustav Adolfs kyrka ---------------------------------------------------------------------

def spetsbåge(w, z0, z1, n=4):
    """The outline of a pointed opening."""
    a, zs = .5*w, z1-w*sin(pi/3)
    h = [(-a+w*cos(pi/3*i/n),zs+w*sin(pi/3*i/n)) for i in range(n+1)]
    return [(-a,z0),(a,z0)]+h+[(-u,v) for u,v in h[-2::-1]]


def spetsfönster(g, x, z0, z1, w, d=0., mat='Kyrkfönster', spröjs=True):
    g.face([(x+u,-d-.012,z) for u,z in spetsbåge(w+.1,z0-.05,z1+.07)],'List')
    g.face([(x+u,-d-.024,z) for u,z in spetsbåge(w,z0,z1)],mat)
    if spröjs:
        yta(g,x+.013,-d-.034,.5*(z0+z1)-.03,.025,z1-z0-.12,'List')


def gavelspets(g, b, z0, h, djup, mat, d=0.):
    """A steep gable of brick with a coping of stone."""
    g.prism([(-.5*b,z0),(.5*b,z0),(0.,z0+h)],d,djup,mat)
    for s in (-1,1):
        g.beam((s*.52*b,d+.5*djup,z0-.02),(0.,d+.5*djup,z0+h+.03),.06,djup+.05,'List')


def kyrkan(x, d):
    """Red brick with bands of stone. The tower stands at the west end, its needle spire dark above a round clock on every side."""
    f = Frame('Gustav Adolfs kyrka',x,d,town.ground(x,d),45.)       # local -d looks west, -x north
    mur, a = 'Kyrktegel', .56
    f.box(0.,3.05,.7,2.,5.,3.,mur)
    tak(f.child(0.,3.05,0.,90.),-2.5,2.5,-1.,1.,2.2,[(0.,-.1),(1.45,1.)],'Skiffer',(False,True),mur)
    n = f.child(-1.,3.05,0.,-90.)               # the north side: buttresses and tall windows
    for i in range(6):
        u = (i-2.5)*.92
        n.box(u,-.09,.6,.16,.2,2.6,mur)
        n.face([(u-.08,-.19,1.9),(u+.08,-.19,1.9),(u+.08,0.,2.12),(u-.08,0.,2.12)],'List')
        if i < 5 and i != 2:
            spetsfönster(n,u+.46,.7,1.85,.34)
    n.box(0.,-.02,2.16,5.05,.1,.1,'List')
    t = n.child(0.,-.55,0.)                     # the transept
    t.box(0.,.3,.8,1.5,.62,3.2,mur)
    gavelspets(t,1.5,2.4,1.15,.12,mur)
    spetsfönster(t,0.,.8,2.3,.62)
    t.face([(.17*cos(pi*i/6),-.016,2.86+.17*sin(pi*i/6)) for i in range(12)],'List')
    t.face([(.12*cos(pi*i/6),-.028,2.86+.12*sin(pi*i/6)) for i in range(12)],'Kyrkfönster')
    for s in (-1,1):
        t.face([(s*.8,.02,2.36),(s*.8,1.7,2.36),(0.,1.7,3.56),(0.,.02,3.56)][::s],'Skiffer')
        t.box(s*.72,-.05,1.,.16,.2,3.,mur)
        t.lump(s*.72,-.05,2.62,.07,.07,.16,'List',n=4)
    f.tube((0.,3.6,3.6),(0.,3.6,4.35),.09,'Skiffer',.01,n=6)
    # The tower
    f.box(0.,0.,1.6,2*a,2*a,4.8,mur)
    for u in (-a,a):
        for v in (-a,a):
            f.box(u,v,1.25,.24,.24,4.1,mur)
            f.box(u,v,3.33,.28,.28,.07,'List')
            svarv(f,[(3.36,.115),(4.16,.115)],mur,8,u,v,lock=False)
            svarv(f,[(4.14,.115),(4.17,.155),(4.23,.155),(4.76,.01)],'Skiffer',8,u,v,lock=False)
    for z in (1.3,2.45,3.36):
        f.box(0.,0.,z,2*a+.09,2*a+.09,.07,'List')
    for turn in (0.,-90.,90.,180.):
        g = f.child(0.,0.,0.,turn).child(0.,-a,0.)
        gavelspets(g,.92,4.,.78,.14,mur,.0)
        if not syns(g,(0.,-1.,0.)):
            continue
        for u in (-.2,.2):
            spetsfönster(g,u,2.62,3.24,.22,mat='Järn',spröjs=False)
        for r,k,mat in ((.33,.03,'List'),(.27,.045,'Urtavla')):
            g.face([(r*cos(pi*i/10),-k,3.86+r*sin(pi*i/10)) for i in range(20)],mat)
        for i in range(12):
            q = pi*i/6
            g.face([(r*cos(q+o),-.053,3.86+r*sin(q+o)) for r,o in ((.2,-.05),(.25,-.05),(.25,.05),(.2,.05))],'Svart')
        g.beam((0.,-.06,3.84),(-.09,-.06,3.98),.035,.012,'Svart')
        g.beam((0.,-.06,3.82),(.11,-.06,4.04),.025,.012,'Svart')
    v = f.child(0.,-a,0.)
    spetsfönster(v,0.,1.45,2.42,.5)
    v.face([(u,-.02,z) for u,z in spetsbåge(.7,-.2,1.2)],'List')
    v.face([(u,-.035,z) for u,z in spetsbåge(.5,-.2,1.05)],'Ek')
    svarv(f,[(3.98,.56),(4.16,.5),(5.2,.27),(6.3,.075),(6.82,.012)],'Skiffer',8,0.,0.)
    f.tube((0.,0.,6.74),(0.,0.,7.08),.014,'Guld',n=4)
    f.beam((-.07,0.,6.97),(.07,0.,6.97),.022,.02,'Guld')
    f.light('Kyrkbelysning',(-1.9,-2.6,2.4),95.,.3,'ffbd76',(0.,0.,3.9))


kyrkplats = 8.3, 17.8
town.reserve(kyrkplats[0]-1.4,kyrkplats[1]+1.4,4.2,8.4,radians(45.))
kyrkan(*kyrkplats)


# --- Boats -----------------------------------------------------------------------------------

def skrov(f, l, b, vägg, rand, höjd=1., akter=False, däck='Trä', botten=None):
    """A swept hull along x with a stripe and a gunwale. The waterline is at zero."""
    last = None
    for u,w,h in ((-.49,.72 if akter else .3,.97),(-.4,.9 if akter else .66,.87),(-.2,.99,.8),(.05,1.,.76),(.27,.8,.86),(.42,.42,1.06),(.512,.013,1.34)):
        r, top = b*.5*w, h*höjd*l*.143
        rails = ((.0,-.11*l),(.95,.3*top),(1.02,.85*top),(1.05,top))
        sidor = [[((u*.98 if j < 1 else u)*l,s*r*q,z) for j,(q,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(sidor):
                for j,tone in enumerate((botten or vägg,vägg,rand)):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],sidor[0][-1],sidor[1][-1],last[1][-1]],däck)
        else:
            f.face(sidor[0]+sidor[1][:0:-1],vägg)
        last = sidor


def segel(f, a, b, c, buk, mat='Segel', n=4):
    """A bellied sail between tack a, clew b and head c."""
    rows = []
    for j in range(n+2):
        t = j/(n+1.)
        rows.append([])
        for i in range(n+1):
            u = i/n
            q = sin(pi*u)*(1.-t)*sin(pi*min(1.,.3+.7*t))
            rows[-1].append(tuple(a[k]+(b[k]-a[k])*u*(1.-t)+(c[k]-a[k])*t+buk[k]*q for k in range(3)))
    for low,up in zip(rows,rows[1:]):
        for i in range(n):
            f.face([low[i],low[i+1],up[i+1],up[i]],mat)
            f.face([up[i],up[i+1],low[i+1],low[i]],mat)


def segelbåt(f, l, rand, vind=1., satta=True):
    """A yacht under sail, or with a covered boom in her berth."""
    skrov(f,l,.29*l,'Vit',rand,.85,True)
    f.box(-.02*l,0.,.13*l,.36*l,.17*l,.06*l,'Vit')
    m = 1.32*l
    f.tube((.08*l,0.,.1*l),(.08*l,0.,m),.012*l,'Stål',.008*l,n=4)
    if not satta:
        f.tube((.06*l,0.,.25*l),(-.36*l,.03*l*vind,.265*l),.028*l,rand,n=5)
        return
    y = .07*l*vind
    f.tube((.07*l,0.,.25*l),(-.38*l,y*1.6,.24*l),.01*l,'Stål',n=4)
    segel(f,(.065*l,0.,.27*l),(-.37*l,y*1.6,.26*l),(.07*l,0.,.96*m),(0.,y*1.3,0.))
    segel(f,(.49*l,0.,.17*l),(.02*l,y*1.5,.2*l),(.1*l,0.,.86*m),(0.,y*1.6,0.))


def motorbåt(f, l, rand):
    skrov(f,l,.34*l,'Vit',rand,1.05,True)
    f.box(.06*l,0.,.18*l,.36*l,.24*l,.11*l,'Vit')
    f.box(.07*l,0.,.205*l,.37*l,.245*l,.05*l,'Bilglas')
    f.box(.04*l,0.,.245*l,.4*l,.26*l,.02*l,'Vit')
    f.tube((-.05*l,0.,.25*l),(-.05*l,0.,.42*l),.008*l,'Stål',n=4)


def ångbåt(f, l):
    """A white passenger boat with a tall funnel."""
    skrov(f,l,.2*l,'Vit','Trä',.8,False,'Trä','Falurött')
    h = .115*l
    for z,a,b,x in ((h,.72*l,.17*l,-.03*l),(h+.075*l,.5*l,.14*l,-.05*l)):
        f.box(x,0.,z+.035*l,a,b,.07*l,'Vit')
        f.box(x,0.,z+.074*l,a+.05*l,b+.03*l,.01*l,'Trä')
        for s in (-1,1):
            q = f.child(x,s*.5*b,0.,0. if s < 0 else 180.)
            for i in range(round(a/.17)):
                yta(q,(i+.5)*a/round(a/.17)-.5*a,-.01,z+.038*l,.1,.032*l,'Ruta 3')
    f.box(.14*l,0.,h+.18*l,.08*l,.1*l,.06*l,'Trä')
    f.tube((-.03*l,0.,h+.15*l),(-.03*l,0.,h+.31*l),.024*l,'Gul',n=8)
    f.tube((-.03*l,0.,h+.27*l),(-.03*l,0.,h+.31*l),.0245*l,'Svart',n=8)
    for x in (.36*l,-.38*l):
        f.tube((x,0.,.1*l),(x,0.,.42*l),.007*l,'Trä',n=4)


def timmerfartyg(f, l, rng):
    """A coaster with packs of sawn timber on her deck."""
    w = .16*l
    skrov(f,l,w,'Marin','Vit',.62,True,'Betong','Röd')
    h = .072*l
    for i in range(7):
        x = (-.2+.083*i)*l
        for j in range(3 if i < 6 else 2):
            for s in (-1,1):
                f.box(x,s*.21*w,h+.0165*l+.031*l*j,.076*l,.4*w,.028*l,rng.choice(('Trä ljust','Trä ljust','Trä','Vit')))
    f.box(-.38*l,0.,h+.045*l,.13*l,.86*w,.09*l,'Vit')
    f.box(-.36*l,0.,h+.115*l,.08*l,.95*w,.05*l,'Vit')
    f.box(-.355*l,0.,h+.12*l,.078*l,.97*w,.022*l,'Ruta 3')
    f.tube((-.42*l,0.,h+.08*l),(-.42*l,0.,h+.2*l),.02*l,'Orange',n=8)
    for x in (-.255*l,.09*l):
        f.tube((x,.42*w,h),(x,.42*w,h+.2*l),.011*l,'Gul',n=5)
        f.tube((x,.42*w,h+.17*l),(x+.17*l,.3*w,h+.21*l),.008*l,'Gul',n=4)
    f.tube((.43*l,0.,h),(.43*l,0.,h+.15*l),.006*l,'Vit',n=4)


group('06  •  Hamnen och fjärden')
surface('Trä ljust','dcb377',.8,texture=('b98a50',(3.,3.,12.),.01))


def båt(name, x, d, turn, sänk=0.):
    return Frame(name,x,d,hav(d)-sänk,turn)


def gästhamnen():
    rng = Random(31)
    b = Frame('Bryggor')
    for d,x0,x1,n in ((25.4,-11.4,-3.,8),(32.4,-11.,-3.,9),(42.6,-7.3,strand(42.6),13),(48.4,-6.2,strand(48.4),12)):
        k = skala(d)
        z = hav(d)+.16*k
        b.box(.5*(x0+x1),d,z,x1-x0,.5*k,.07*k,'Trä grått')
        for i in range(round((x1-x0)/1.1)):
            b.tube((x0+1.1*i,d+.27*k,hav(d)-.1),(x0+1.1*i,d+.27*k,z+.36*k),.035*k,'Trä',n=5)
        for i in range(n):
            for s in (-1,1):
                if rng.random() < .1:
                    continue
                l = k*rng.uniform(1.6,2.3)
                x = x0+(x1-x0-1.4*k)*(i+.5)/n+rng.uniform(-.06,.06)
                f = båt('Fritidsbåtar',x,d+s*(.32*k+.52*l),s*90.+rng.uniform(-3.,3.))
                segelbåt(f,l,rng.choice(('Marin','Blå','Röd','Grön','Vit','Ljusblå')),rng.uniform(-1.,1.),False) if rng.random() < .68 else motorbåt(f,.86*l,rng.choice(('Marin','Blå','Vit','Röd')))


gästhamnen()
farkoster += [(-10.4,49.5,186.,4.3,.7), (-16.4,24.5,152.,1.6,.45), (-19.5,9.5,18.,3.6,.8), (-13.6,57.,20.,1.05,.4), (-17.6,42.,170.,1.2,.4), (-13.8,33.5,205.,1.3,.5), (-23.4,31.,20.,1.4,.4)]
timmerfartyg(båt('Timmerfartyget',-10.4,49.5,186.),4.3,Random(32))
ångbåt(båt('Ångbåten',-19.5,9.5,18.),3.6)
for (x,d,yaw,l,_),rand in zip(farkoster[1:2]+farkoster[3:],('Röd','Marin','Blå','Grön','Röd')):
    segelbåt(båt('Seglare',x,d,yaw),l,rand,1. if yaw < 90. else -1.)
vatten()


# --- Sundsvallsbron, the pulp mill and the far shores ------------------------------------------

def sundsvallsbron(fack=11):
    """A steel girder over eleven spans, deeper at the piers than between them."""
    f = Frame('Sundsvallsbron')
    def bana(t):
        d = 60.+16.*t-3.*sin(pi*t)
        return -2.3-19.6*t, d, hav(d)+.34+.86*mjuk(t/.2)*mjuk((1.-t)/.18)
    n, w = 8*fack, .44
    rows = []
    for i in range(n+1):
        t = i/n
        x, d, z = bana(t)
        (a,b,_), (p,q,_) = bana(max(0.,t-.01)), bana(min(1.,t+.01))
        l = hypot(p-a,q-b)
        o = (q-b)/l*.5*w, -(p-a)/l*.5*w        # to the far side of the deck
        h = .13+.21*abs(cos(pi*fack*t))**4 if 0 < i < n else .2
        rows.append(((x-o[0],d-o[1]),(x+o[0],d+o[1]),z,h))
    for (a,b,z,h),(p,q,y,g) in zip(rows,rows[1:]):
        f.face([(*a,z-h),(*a,z),(*p,y),(*p,y-g)],'Brostål')
        f.face([(*a,z-h),(*p,y-g),(*q,y-g),(*b,z-h)],'Brostål')
        for side,k in ((a,p),(b,q)):
            f.face([(*side,z+.015),(*side,z+.085),(*k,y+.085),(*k,y+.015)],'Vit')
        f.face([(*a,z+.012),(*b,z+.012),(*q,y+.012),(*p,y+.012)],'Asfalt')
    for i in range(1,fack):
        x, d, z = bana(i/fack)
        g = f.child(x,d,0.,-14.)
        for s in (-1,1):
            g.tube((s*.045,0.,hav(d)-.3),(s*.075,0.,z-.32),.045,'Betong',.04,n=6)
        g.box(0.,0.,hav(d)+.03,.36,.3,.1,'Granit')
    for i in range(1,2*fack):
        x, d, z = bana(i/(2*fack))
        f.tube((x,d+.1,z),(x,d+.1,z+.34),.009,'Stål',n=3)
        f.lump(x,d+.1,z+.35,.03,.03,.026,'Lampa',n=5)
    rng = Random(33)
    for t,s in ((.12,-1),(.23,1),(.34,-1),(.47,1),(.55,-1),(.66,1),(.78,-1),(.88,1)):
        x, d, z = bana(t)
        long = rng.random() < .4
        f.child(x,d+.09*s,z,-38.).box(0.,0.,.07,.34 if long else .17,.08,.11 if long else .06,rng.choice(('Vit','Röd','Blå','Svart','Gul')))
    x, d, z = bana(1.)
    return x, d


def norra_landet():
    """The north shore with the pulp mill and its steam."""
    rng = Random(34)
    ds = [60.+1.5*i for i in range(23)]
    kant = lambda d: u_x(-15.2,d)-3.4*abs((d-76.)/16.)**1.6
    z = lambda d: town.base(d)-.16*skala(d)
    def p(i, j):
        d = ds[j]
        a, b = -(27.+.06*d)/lens.scale(d,z(d)), kant(d)
        t = i/24
        x = a+(b-a)*t
        return xyz(x,d,z(d)-(.5*skala(d) if i == 24 or j == 0 else 0.))
    grid_mesh('Shore',24,len(ds)-1,p,'Gräs mörk')
    f = Frame('Massafabriken')
    for u,d,w,l,h,mat in ((-20.6,72.,4.4,2.6,1.3,'Betong'),(-17.6,73.,2.6,2.2,.9,'Vit'),(-19.2,77.,2.2,2.2,2.5,'Stål'),(-22.4,77.5,2.,2.4,1.9,'Betong'),(-17.,78.,1.4,1.6,1.7,'Beige'),(-24.6,74.,2.6,2.6,1.1,'Tegel röd')):
        x = u_x(u,d)
        f.box(x,d,z(d)+.5*h-.1,w,l,h+.2,mat)
        f.box(x,d,z(d)+h+.03,w+.08,l+.08,.07,'Plåt grå')
        for i in range(round(w/.3)):
            for j in range(1 if h < 1.2 else 2):
                yta(f,x-.5*w+(i+.5)*w/round(w/.3),d-.5*l-.012,z(d)+.35*h+.5*j,.17,.16,rng.choice(('Ruta 1','Ruta 3','Ruta 4','Ruta 5')))
    # Logs, heaps of chips and the gallery that carries them up into the mill
    for u,d,l in ((-16.7,75.,2.2),(-16.4,76.6,2.),(-22.6,70.4,2.4)):
        x = u_x(u,d)
        for j in range(4):
            for i in range(7-j):
                f.tube((x-.5*l,d+(i+.5*j-3.)*.17,z(d)+.09+.145*j),(x+.5*l,d+(i+.5*j-3.)*.17,z(d)+.09+.145*j),.085,rng.choice(('Trä','Trä ljust','Trä grått')),n=5)
    for u,d,r,h in ((-16.2,72.6,.95,.85),(-15.9,79.,.8,.7)):
        svarv(f.child(u_x(u,d),d,z(d)),[(-.1,r),(.12*h,.93*r),(.7*h,.36*r),(h,.04)],'Trä ljust',12)
    f.beam((u_x(-16.2,72.6),72.6,z(72.6)+.8),(u_x(-18.6,76.4),75.8,z(76.)+2.3),.3,.3,'Stål')
    for u,d,r,h in ((-18.2,71.,.42,1.),(-17.4,71.4,.42,1.),(-23.2,72.,.5,.8)):
        svarv(f.child(u_x(u,d),d,z(d)),[(-.1,r),(h,r),(h+.12,.05)],'Stål',12)
    for u,d,h,ånga in ((-19.8,78.5,4.1,4.4),(-21.4,79.,3.3,3.4),(-18.,79.5,2.7,2.7)):
        bd.put(bd.chimney(h,bands='c2503a' if h > 4. else None),'Massafabriken • skorsten %d'%round(10*h),u_x(u,d),d,z(d),haze=.16)
        bd.plume('Massafabriken • skorsten %d'%round(10*h),u_x(u,d),d,z(d)+.98*h,ånga,mouth=.04*h,lean=.75,wide=.25,haze=.06,seed=round(10*h),paint=False)
    b = city_parts()
    for _ in range(90):
        d = rng.uniform(80.,92.)
        x = kant(d)-rng.uniform(.3,13.)
        h = skala(d)*rng.uniform(2.2,3.8)
        for low,top,r in ((.04,.62,.21),(.36,1.,.15)):
            b.add([*((x+r*h*cos(2*pi*i/6),d+r*h*sin(2*pi*i/6),z(d)+low*h) for i in range(6)),(x,d,z(d)+top*h)],[(i,(i+1)%6,6) for i in range(6)],rng.choice(('24382f','2b4437','36523f')))
    bd.veil(b,.34)
    b.draw('Norra skogen',0,0,0)
    return kant, z


group('07  •  Bron och norra landet')
sundsvallsbron()
kant, landhöjd = norra_landet()


# --- The far town and the hills ------------------------------------------------------------------

def på_land(x, d):
    e, s = karta(x,d)
    return s > 16.5 and x > strand(d)+.8*skala(d)


def sort(x, d):
    h = .5+.5*sin(.23*x+1.7)*cos(.19*d-.4)
    return 'quarter' if d < 27.+6.*h else 'villas' if d < 46.+9.*h else 'copse' if h > .62 else 'villas'


town.fill(kinds=sort,walls=('ead9b0','b4604a','d8cfc0','e8e2d2','c98d62','a85a44','cfd3c8'),roofs=('50545c','6a5048','7d4a3c','5c6068','8a5544'),roof=('mansard','hip'),floors=(2,3,3),where=på_land,fit=True,drape=True,
          lamps=0,lawn='7c9152',crops=('6f8a4c','5f7d48'),leafy=1.5,trees=('4d6638','6b8245','3c5736','7f8f4d'),rise=.34,paving='a59a90')
town.stats()

fjärr = bd.hills('Skogsbergen',[(-31.,-.4),(-9.4,-.3),(-7.6,.2),(-5.,.62),(-1.6,.98),(1.4,1.16),(4.,1.1),(8.,.9),(16.,1.2),(20.,1.5),(24.,1.62),(28.,1.4),(31.,1.2)],d=172.,foot=.4,haze=.56,sky=.2,seed=5,skirt=.6)
alnön = bd.hills('Alnön',[(-31.,.62),(-26.,.75),(-21.,.55),(-17.,.62),(-13.6,.28),(-11.8,.04),(-10.5,-.4),(31.,-.5)],d=150.,foot=.3965,haze=.48,sky=.16,seed=8,skirt=.5,lights=(26,-29.,-15.))
berget = bd.hills('Södra berget',[(-31.,-.4),(-10.,.6),(-7.4,1.25),(-5.4,1.56),(-3.,1.74),(0.,1.84),(3.2,1.84),(5.,2.2),(6.8,2.76),(8.8,3.),(12.,2.94),(16.,2.6),(20.,2.2),(25.,1.9),(31.,1.7)],d=130.,foot=.4235,haze=.3,seed=3,
                  woods=('3f5a48','5f7750'),canopy=.1,lights=(12,14.,30.))


def backar():
    """Ski slopes in the wood, a lodge and the mast on the summit."""
    b = city_parts()
    P, us, m = berget.points, berget.us, berget.rows
    def slänt(u, t):
        a, c = (u-us[0])/(us[1]-us[0]), min(m-.001,t*m)
        i, j = int(a), int(c)
        a, c = a-i, c-j
        return [float((1-a)*((1-c)*P[i,j,k]+c*P[i,j+1,k])+a*((1-c)*P[i+1,j,k]+c*P[i+1,j+1,k]))-(.35 if k == 1 else 0.) for k in range(3)]
    for u0,u1,w0,w1,t0,t1 in ((6.2,5.3,.14,.32,.07,.6),(8.9,9.2,.16,.4,.05,.74),(9.5,9.25,.12,.2,.05,.36),(10.7,11.9,.16,.34,.05,.66)):
        rows = []
        for i in range(25):
            t = i/24
            u, w = u0+(u1-u0)*t+.1*sin(5.*t+u0), (w0+(w1-w0)*t)*min(1.,.35+4.*t)
            rows.append([slänt(v,t0+(t1-t0)*t) for v in (u-.5*w,u,u+.5*w)])
        for p,q in zip(rows,rows[1:]):
            for i in (0,1):
                b.face([q[i],q[i+1],p[i+1],p[i]],'8fa65c')
    x, d, z = berget.crest(8.6)
    k = 1./lens.scale(d,z)
    b.block(x,d-.3,z+.1*k,.62*k,.2*k,.2*k,'d9cdb8')
    b.block(x,d-.3,z+.22*k,.68*k,.26*k,.05*k,'5a4a44')
    bd.veil(b,.3)
    b.draw('Valley • Backarna',0,0,0).visible_shadow = False
    x, d, z = berget.crest(6.6)
    bd.put(bd.tv_tower(1.15*k,lattice=True),'Södra bergets mast',x,d-.2,z-.05,haze=.2,paint=True)


backar()


def skog():
    """Woods along the shore behind the big bridge and at the foot of the hills, where the painted distance begins."""
    rng = Random(35)
    ds = [61.+2.7*i for i in range(21)]
    bredd = lambda d: (2.2+.13*(SLUT-d))*(.55+.45*skala(d)/skala(61.))
    b = city_parts()
    def mattan(n, m, p):
        """The floor of the wood, in the same air as its trees."""
        b.add([p(i,j) for j in range(m+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)],'33503a')
    mattan(6,len(ds)-1,lambda i,j: (strand(ds[j])-.12+bredd(ds[j])*i/6,ds[j],hav(ds[j])+skala(ds[j])*(.7*min(1.,i/2)-.12+1.1*(i/6)**2)))
    def gran(x, d, z, h):
        if rng.random() < .66:
            for low,top,r in ((.04,.62,.21),(.36,1.,.15)):
                a = rng.uniform(0.,1.)
                ring = [(x+r*h*rng.uniform(.85,1.15)*cos(a+2*pi*i/6),d+r*h*rng.uniform(.85,1.15)*sin(a+2*pi*i/6),z+low*h) for i in range(6)]
                b.add([*ring,(x,d,z+top*h)],[(i,(i+1)%6,6) for i in range(6)],rng.choice(('24382f','2b4437','2b4437','36523f')))
        else:
            n, rows = 7, ((.1,.55),(.38,1.),(.66,.86),(.88,.4))
            vs = [(x+.27*h*r*rng.uniform(.85,1.15)*cos(2*pi*i/n),d+.27*h*r*rng.uniform(.85,1.15)*sin(2*pi*i/n),z+t*h) for t,r in rows for i in range(n)]
            b.add([*vs,(x,d,z+.97*h)],[(n*k+i,n*k+(i+1)%n,n*k+n+(i+1)%n,n*k+n+i) for k in range(3) for i in range(n)]+[(3*n+i,3*n+(i+1)%n,4*n) for i in range(n)],rng.choice(('41593a','4a6340','536f42')))
    for _ in range(430):
        d = 61.+52.*rng.random()**1.25
        t = rng.random()
        x = strand(d)+.1+(bredd(d)-.2)*t
        gran(x,d,hav(d)+skala(d)*(.7*min(1.,3.*t)-.14+1.1*t*t),skala(d)*rng.uniform(1.7,2.7))
    # The foot of Södra berget rises behind the last houses
    fot = lambda x,d: town.base(d)-.05+1.3*mjuk((d-62.5)/12.)*mjuk((x-strand(d))/9.)
    mattan(50,8,lambda i,j: (lambda x,d: (x,d,fot(x,d)))(strand(62.5+1.5*j)+.6+(lens.reach(62.5+1.5*j)+2.-strand(62.5+1.5*j))*i/50,62.5+1.5*j))
    for _ in range(900):
        d = 62.+12.4*rng.random()**1.2
        x = rng.uniform(strand(d)+1.,lens.reach(d)+1.)
        gran(x,d,fot(x,d)-.05,skala(d)*rng.uniform(1.7,3.)*(.78+.3*sin(.31*x+1.)**2))
    bd.veil(b,.36)
    b.draw('Strandskogen',0,0,0)


skog()


# --- People, traffic and street furniture ------------------------------------------------------

def lyktstolpe(f, h=1.05, watt=0., armar=1):
    """A lamp post with one or two heads, and a real light if a wattage is given."""
    f.tube((0.,0.,0.),(0.,0.,h),.016*h,'Järn',.01*h,n=5)
    f.box(0.,0.,.05*h,.05*h,.05*h,.1*h,'Järn')
    for s in ((0.,) if armar == 1 else (-1.,1.)):
        if s:
            f.tube((0.,0.,.96*h),(s*.13*h,0.,1.02*h),.008*h,'Järn',n=4)
        f.lump(s*.13*h,0.,1.05*h,.045*h,.045*h,.05*h,'Lykta',n=7)
    if watt:
        f.light('Lykta',(0.,-.05,.95*h),1.6*watt,.1,'ffc27c')


def människa(f, rng, h=.38):
    h *= rng.uniform(.88,1.08)
    tyg = rng.choice(('Vit','Vit','Blå','Röd','Gul','Ljusblå','Grön','Rosa','Marin','Orange','Turkos','Lila','Beige'))
    ben, hud = rng.choice(('Marin','Marin','Svart','Beige','Puts grå')), rng.choice(('Hud','Hud','Hud','Mörk hud'))
    steg = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*steg,0.),(s*.045*h,0.,.46*h),.045*h,ben,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*steg,.44*h),.03*h,tyg if rng.random() < .6 else hud,n=4)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,tyg,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,hud,n=6)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,h),.076*h,rng.choice(('Hår','Hår','Ljust hår','Ljust hår','Röd','Vit')),.045*h,n=5)


def folk(name, spots, rng, h=.38, lyft=.05):
    """Couples and small groups around (x, d, how many)."""
    f = Frame(name)
    for x,d,antal in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(antal):
            r = (k-(antal-1)*.5)*.52*h
            p, q = x+r*cos(a)+rng.uniform(-.03,.03), d+r*sin(a)+rng.uniform(-.03,.03)
            människa(f.child(p,q,mark(p,q)+lyft,rng.uniform(0.,360.)),rng,h)


def bil(f, l, lack, van=False):
    """A small car, its nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,lack)
    top = .42*k if van else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],lack if van and i != 1 else 'Bilglas')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,lack)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Gummi',n=8)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Lampa')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Rött ljus')


lacker = ('Vit','Stål','Röd','Blå','Marin','Svart','Ljusblå','Puts grå','Plåt grå')


def buss(f, l, lack='Blå'):
    """A city bus, its nose towards +x."""
    w, h = .25*l, .3*l
    f.box(0.,0.,.5*h+.05*l,l,w,h-.02*l,lack)
    f.box(0.,0.,h+.052*l,.96*l,.9*w,.03*l,'Vit')
    for s in (-1,1):
        f.box(0.,s*w*.5,.66*h+.05*l,.92*l,.02,.36*h,'Bilglas')
        for u in (-.32,.32):
            f.tube((u*l,s*.4*w,.055*l),(u*l,s*.52*w,.055*l),.055*l,'Gummi',n=9)
        f.box(.5*l,s*.36*w,.1*l,.02,.05*l,.03*l,'Lampa')
        f.box(-.5*l,s*.36*w,.1*l,.02,.05*l,.03*l,'Rött ljus')
    f.box(.5*l,0.,.68*h+.05*l,.02,.86*w,.42*h,'Bilglas')


def cykel(f, rng, h=.38):
    """A cyclist towards +x."""
    lack, r, a = rng.choice(('Röd','Blå','Svart','Grön','Turkos','Orange')), .2*h, .31*h
    ring = [(cos(2*pi*i/8),sin(2*pi*i/8)) for i in range(8)]
    for u in (-a,a):
        for (p,q),(b,c) in zip(ring,ring[1:]+ring[:1]):
            for s in (-1,1):
                f.face([(u+r*p,s*.007,r+r*q),(u+r*b,s*.007,r+r*c),(u+.78*r*b,s*.007,r+.78*r*c),(u+.78*r*p,s*.007,r+.78*r*q)][::-s],'Gummi')
    sadel, styre, vev = (-.1*h,.54*h), (.22*h,.6*h), (-.02*h,.18*h)
    for p,q in (((-a,r),sadel),(sadel,vev),(vev,(-a,r)),((-.08*h,.48*h),(.23*h,.5*h)),(vev,(.24*h,.46*h)),((a,r),styre)):
        f.tube((p[0],0.,p[1]),(q[0],0.,q[1]),.018*h,lack,n=4)
    f.tube((styre[0],-.12*h,styre[1]),(styre[0],.12*h,styre[1]),.016*h,'Svart',n=4)
    tyg = rng.choice(('Vit','Gul','Blå','Röd','Orange','Turkos','Marin'))
    for s in (-1,1):
        f.tube((-.1*h,s*.05*h,.58*h),(.07*h,s*.06*h,.44*h-.07*h*s),.045*h,'Marin',n=4)
        f.tube((.07*h,s*.06*h,.44*h-.07*h*s),(-.02*h,s*.06*h,.16*h-.07*h*s),.036*h,'Marin',n=4)
        f.tube((.04*h,s*.1*h,.85*h),(.21*h,s*.1*h,.61*h),.028*h,tyg,n=4)
    f.tube((-.1*h,0.,.57*h),(.04*h,0.,.88*h),.085*h,tyg,.1*h,n=6)
    f.lump(.08*h,0.,.98*h,.06*h,.058*h,.075*h,'Hud',n=6)
    f.lump(.07*h,0.,1.02*h,.072*h,.066*h,.052*h,rng.choice(('Röd','Vit','Gul','Svart')),n=6)


def bänk(f, w=.6):
    f.box(0.,0.,.15,w,.17,.03,'Trä')
    f.box(0.,.09,.27,w,.025,.12,'Trä')
    for s in (-1,1):
        f.box(s*w*.38,.01,.07,.035,.16,.15,'Järn')


def blommor(f, w, l, rng, z=.05, toner=('Röd','Gul','Vit','Rosa','Lila')):
    """A bed or a box of low flowers."""
    f.box(0.,0.,z,w,l,2*z,'Gräs mörk')
    for i in range(round(40*w*l/.45)):
        f.lump(rng.uniform(-.46,.46)*w,rng.uniform(-.42,.42)*l,2*z+.02,.05,.05,.045,rng.choice(toner),rng,n=5,bands=2)


def parasoll(f, r, tyg, h=.74):
    f.tube((0.,0.,0.),(0.,0.,h),.012,'Vit',n=4)
    svarv(f,[(.8*h,r),(.82*h,.97*r),(1.04*h,.02)],tyg,8)


def cafébord(f, rng, tyg=None):
    """A café table with its chairs, below a parasol if a cloth is given."""
    f.tube((0.,0.,0.),(0.,0.,.22),.014,'Järn',n=4)
    svarv(f,[(.22,.13),(.24,.13)],'Trä',8)
    for a in (rng.uniform(0.,6.28)+j*2.09 for j in range(3)):
        g = f.child(.25*cos(a),.25*sin(a),0.,degrees(a)-90.)
        g.box(0.,0.,.07,.13,.13,.14,'Trä')
        g.box(0.,.065,.2,.13,.02,.14,'Trä')
    if tyg:
        parasoll(f,.45,tyg)


def torgstånd(f, rng, a, b='Vit'):
    """A market stall under a striped awning, its counter towards -d."""
    w, l = 1.3, .8
    for u in (-.5,.5):
        for v in (-.5,.5):
            f.tube((u*w,v*l,0.),(u*w,v*l,.78 if v < 0 else .95),.016,'Vit',n=4)
    f.box(0.,-.12,.17,.94*w,.5*l,.34,'Trä')
    for i in range(5):
        for j in range(2):
            f.lump((i-2)*.23,-.22+.19*j,.37,.095,.08,.06,rng.choice(('Röd','Gul','Orange','Gräs ljus','Grön','Rosa','Lila','Vit')),rng,n=6)
    n = 8
    for i in range(n):
        p, q = ((k/n-.5)*(w+.16) for k in (i,i+1))
        tyg = a if i%2 else b
        f.face([(p,-.62*l,.74),(q,-.62*l,.74),(q,.56*l,.98),(p,.56*l,.98)],tyg)
        f.face([(q,-.62*l,.73),(p,-.62*l,.73),(p,.56*l,.97),(q,.56*l,.97)],tyg)
        f.face([(p,-.625*l,.64),(q,-.625*l,.64),(q,-.625*l,.74),(p,-.625*l,.74)],tyg)


vindriktning = 24.                      # where the wind blows to. The flags follow it


def flagga(f, h, l, o=0.):
    """The yellow cross on blue on a white pole. The cloth moves in the app."""
    f.tube((0.,0.,0.),(0.,0.,h),.008+.006*h,'Vit',.007,n=6)
    f.lump(0.,0.,h,.025,.025,.025,'Guld',n=6)
    us, vs = (0.,.1,.21,.3125,.375,.4375,.54,.65,.77,.885,1.), (0.,.2,.4,.5,.6,.8,1.)
    b = city_parts()
    m = len(vs)
    points = [(l*u,.1*l*u*sin(6.4*u+.5*v),-.625*l*v-.1*l*u*u) for u in us for v in vs]
    for tone in ('Blå','Gul'):
        faces = [(i*m+j,i*m+j+1,i*m+j+m+1,i*m+j+m) for i in range(len(us)-1) for j in range(m-1) if (i in (3,4) or j in (2,3)) == (tone == 'Gul')]
        used = sorted({k for quad in faces for k in quad})
        b.add([points[k] for k in used],[tuple(used.index(k) for k in quad) for quad in faces],tone)
    b.draw('Flaggor',*lokalt(f.p(0.,0.,.985*h)),radians(vindriktning+o))['breeze'] = 1.


# --- Trees -----------------------------------------------------------------------------------

def träd(f, h, r, rng, antal=13, släkt='Lind', name='Crown clusters • Lindar', stam='Stam', ton=2.7, bas=.3):
    """A broadleaf: a stem and a dome of sprays, paler towards the top."""
    f.tube((0.,0.,-.05),(.01*h,0.,h*(bas+.12)),.03*h**.8,stam,.02*h**.8,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(antal):
        c = 1.-2.*(i+.5)/antal
        a, q = 2.39996*i+rng.uniform(-.3,.3), .64*r*sqrt(max(0.,1.-.84*c*c))*(1.-.16*c)*rng.uniform(.88,1.1)
        k = r*rng.uniform(.4,.5)*(1.-.12*c)
        crown.spray(q*cos(a),q*sin(a),h*(.5*(1.+bas)-.01+.36*(1.-bas)*c+rng.uniform(-.015,.015)),k,k,.24*(1.-bas)*h*rng.uniform(.9,1.1),
                    '%s %d'%(släkt,max(1,min(5,round(ton+1.35*c+rng.uniform(-.6,.6))))),rng,n=6,close=True)
    crown.finish_crown(first)


def björk(f, h, rng, antal=12):
    """A white stem and a loose, tall crown, paler towards the top."""
    r = .27*h
    f.tube((0.,0.,-.05),(.02*h,0.,h*.5),.024*h**.8,'Björkstam',.017*h**.8,n=6)
    f.tube((.02*h,0.,h*.5),(.0,0.,h*.86),.017*h**.8,'Björkstam',.006,n=5)
    crown = f.child(name='Crown clusters • Björkar')
    first = len(crown.parts.faces)
    for i in range(antal):
        c = 1.-2.*(i+.5)/antal
        a, q = 2.39996*i+rng.uniform(-.3,.3), .6*r*sqrt(max(0.,1.-.8*c*c))*(1.-.22*c)*rng.uniform(.85,1.12)
        k = r*rng.uniform(.38,.5)*(1.-.18*c)
        crown.spray(q*cos(a),q*sin(a),h*(.58+.33*c+rng.uniform(-.02,.02)),k,k,.13*h*rng.uniform(.9,1.1),'Björk %d'%max(1,min(5,round(2.6+1.3*c+rng.uniform(-.6,.6)))),rng,n=6,close=True)
    crown.finish_crown(first)


def barr(f, x, d, z, r, h, ton, rng, antal=84):
    """A flat cloud of needles that stand out on all sides."""
    f.lump(x,d,z,.74*r,.74*r,.62*h,'Tall %d'%max(0,ton-1),rng,n=8)
    for i in range(antal):
        v = 1.-1.75*(i+.5)/antal
        a, q = 2.39996*i+rng.uniform(-.3,.3), sqrt(1.-v*v)
        c, e = cos(a), sin(a)
        p = x+.6*r*q*c, d+.6*r*q*e, z+.52*h*v
        l, up = r*rng.uniform(.28,.46), h*(.42*v+rng.uniform(.0,.4))
        for o in (-.5,0.,.5):
            c1, e1 = cos(a+o), sin(a+o)
            b = .06*r
            f.face([(p[0]-b*e1,p[1]+b*c1,p[2]),(p[0]+b*e1,p[1]-b*c1,p[2]),(p[0]+l*c1,p[1]+l*e1,p[2]+up)],'Tall %d'%max(0,min(6,ton+round(1.3*v)+rng.choice((-1,0,0,1)))))


def tall(f, h, rng, antal=10):
    """A pine: a bare red stem below flat clouds of needles."""
    r, lean = .24*h, rng.uniform(-.05,.05)*h
    f.tube((0.,0.,-.05),(.5*lean,0.,.45*h),.026*h**.8,'Stam',.021*h**.8,n=7)
    f.tube((.5*lean,0.,.45*h),(lean,0.,.86*h),.021*h**.8,'Tallstam',.01*h**.8,n=6)
    crown = f.child(name='Pine foliage • Tallar')
    first = len(crown.parts.faces)
    for i in range(antal):
        c = i/max(1,antal-1)
        a, q = 2.39996*i+rng.uniform(-.3,.3), .62*r*(1.-.75*c)*rng.uniform(.8,1.15)
        k = r*rng.uniform(.4,.55)*(1.-.3*c)
        z = h*(.55+.41*c)
        x = lean*(.6+.4*c)
        f.tube((x,0.,z-.05*h),(x+q*cos(a),q*sin(a),z),.007*h,'Tallstam',.004*h,n=4)
        barr(crown,x+q*cos(a),q*sin(a),z,k,.07*h,max(1,min(5,round(2.3+1.7*c+rng.uniform(-.5,.5)))),rng)
    crown.finish_crown(first)


def buske(f, w, h, rng, ton='Lind 2'):
    crown = f.child(name='Crown clusters • Buskar')
    first = len(crown.parts.faces)
    crown.spray(0.,0.,.42*h,.5*w,.46*w,.5*h,ton,rng,n=7)
    crown.spray(.34*w,.1*w,.34*h,.34*w,.32*w,.4*h,ton[:-1]+str(int(ton[-1])+1),rng,n=6)
    crown.finish_crown(first)


# --- The old houses on Norra Berget ------------------------------------------------------------

def stock(g, x, z, l, r=.075, mat='Timmer', d=0.):
    g.tube((x-.5*l,d,z),(x+.5*l,d,z),r,mat,n=7)


def karmfönster(g, x, z, w, h, rng, karm='Vit', bågar=(2,3)):
    """A small old window with a painted frame and thin bars."""
    g.box(x,-.03,z,w+.12,.06,h+.12,karm)
    yta(g,x,-.066,z,w,h,rng.choice(('Ruta 0','Ruta 2','Ruta 3','Ruta 5')))
    for i in range(1,bågar[0]):
        yta(g,x+.008+w*(i/bågar[0]-.5),-.075,z,.026,h,karm)
    for i in range(1,bågar[1]):
        yta(g,x,-.078,z+.012+h*(i/bågar[1]-.5),w,.02,karm)
    g.box(x,-.07,z+.5*h+.09,w+.2,.12,.045,karm)


def port_(g, x, z, w, h, mat='Ek', karm='Vit'):
    g.box(x,-.03,z+.5*h,w+.14,.06,h+.1,karm)
    yta(g,x,-.066,z+.5*h,w,h,mat)
    for k in (-1,0,1):
        yta(g,x+k*.3*w,-.074,z+.5*h,.02,h,'Järn' if k else karm)
    g.box(x+.32*w,-.09,z+.5*h,.03,.03,.08,'Järn')
    for i in range(2):
        g.box(x,-.16-.14*i,z-.06-.12*i,w+.3+.16*i,.24,.12,'Berg')


def stuga(name, x, d, turn, w, l, h, rng, *, vägg='Timmer', tak_='Torv', rise=.42, karm='Vit', dörr='Ek', rök=(.12,), fram=(-.3,None,.3), högra=(0.,), vänstra=(0.,), ut=.26, plint=.18, bod=False, vind=True, z0=None):
    """A log house or a red cottage. fram, högra and vänstra place the windows as shares of a side, None stands for the door."""
    z = max(mark(x+a,d+b) for a in (-.3*w,.3*w) for b in (-.3*l,.3*l)) if z0 is None else z0
    f = Frame(name,x,d,z+plint,turn)
    topp = h+rise*l
    röd = vägg == 'Falurött'
    f.box(0.,0.,-.5*(plint+.7),w+.02,l+.02,plint+.7,'Berg')
    for i in range(round(2.4*(w+l))):           # field stones along the foot
        s, a = rng.choice(((1,0),(-1,0),(0,1),(0,-1))), rng.uniform(-.5,.5)
        f.lump(*((s[0]*(.5*w+.02),a*l) if s[0] else (a*w,s[1]*(.5*l+.02))),-.12,.13,.13,.11,'Berg',rng,n=6)
    f.box(0.,0.,.5*h,w,l,h,vägg)
    sidor = ((f.child(0.,-.5*l,0.),w,fram),(f.child(.5*w,0.,0.,90.),l,högra),(f.child(-.5*w,0.,0.,-90.),l,vänstra),(f.child(0.,.5*l,0.,180.),w,()))
    for i,(g,b,lägen) in enumerate(sidor):
        gavel_ = i in (1,2)
        if gavel_:
            g.face([(-.5*l,0.,h),(.5*l,0.,h),(0.,0.,topp)],vägg if röd or tak_ == 'Torv' else 'Brädor')
        if not syns(g,(0.,-1.,0.)):
            continue
        for u in lägen:
            if u is None:
                port_(g,.02*b,.06,.42,.98*min(1.,h/1.4),dörr,karm)
            else:
                karmfönster(g,u*b,.6*h,.34,.5,rng,karm)
        if gavel_ and vind:
            karmfönster(g,0.,h+.36*rise*l,.24,.28,rng,karm,(2,2))
        if röd:
            g.box(0.,-.012,.0,b+.04,.05,.07,'Vit')
    for s in (-1,1):
        for t in (-1,1):
            if röd:
                f.box(s*(.5*w-.04),t*(.5*l-.04),.5*h,.13,.13,h,'Vit')
                continue
            for k in range(int(h/.15)):         # the log ends of the dovetailed corners
                o = .09 if k%2 else -.01
                f.box(s*(.5*w+(.08 if k%2 else -.065)),t*(.5*l+(-.065 if k%2 else .08)),.075+.15*k,.19 if k%2 else .13,.13 if k%2 else .19,.128,vägg)
    tj = .13 if tak_ == 'Torv' else .07         # the roof, two slabs on a ridge along x
    g = f.child(0.,0.,0.,90.)
    e, W = .5*l+ut, w+2.*ut
    ze = topp-rise*2.*e*.5
    ze = topp-(topp-h)/(.5*l)*e
    for s in (-1,1):
        kontur = [(0.,topp+.02),(s*e,ze+.02),(s*e,ze+.02+tj),(0.,topp+.02+tj)]
        g.prism(kontur[::s] if s > 0 else kontur[::-1],-.5*W,W,tak_)
    if tak_ == 'Torv':
        for s in (-1,1):
            f.tube((-.5*W-.05,s*(e+.03),ze+.1),(.5*W+.05,s*(e+.03),ze+.1),.075,'Timmer grått',n=7)
            f.box(0.,s*(e-.02),ze-.0,W-.04,.1,.03,'Näver')
            for i in range(round(9*w)):         # tufts and flowers in the turf
                u, v = rng.uniform(-.49,.49)*W, rng.uniform(.04,.94)
                f.lump(u,s*v*e,topp+(ze-topp)*v+tj+.03,rng.uniform(.07,.16),rng.uniform(.07,.14),.05,rng.choice(('Gräs ljus','Gräs','Torv','Torv','Gräs mörk')),rng,n=6,bands=2)
    else:
        f.box(0.,0.,topp+tj+.03,W+.02,.2,.05,'Trä grått' if not röd else tak_)
    for s in (-1,1):                            # barge boards that cross over the ridge
        for t in (-1,1):
            g.beam((t*(e+.04),s*(.5*W+.015),ze-.0+.02),(-t*.09,s*(.5*W+.015+.02*t),topp+.02+tj+.09),.13,.035,'Vit' if röd else 'Timmer grått')
    for u in rök:
        f.box(u*w,.05*l,topp+.22,.44,.4,.95,'Puts vit' if röd else 'Kvader grå')
        f.box(u*w,.05*l,topp+.71,.54,.5,.07,'Granit mörk')
        f.box(u*w,.05*l,topp+.77,.3,.26,.07,'Järn')
    return f, topp


def härbre(name, x, d, turn, rng, w=1.7, l=1.7, bred=.24):
    """A storehouse on posts, its upper floor jutting out over the lower one."""
    f = Frame(name,x,d,mark(x,d),turn)
    for u in (-.42,0.,.42):
        for v in (-.42,.42):
            f.tube((u*w,v*l,-.4),(u*w,v*l,.42),.075,'Timmer',.06,n=6)
            f.box(u*w,v*l,.46,.26,.26,.06,'Berg')
    f.box(0.,0.,1.0,w,l,1.02,'Timmer')
    f.box(0.,0.,1.92,w+2*bred,l+2*bred,.86,'Timmer brunt')
    f.box(0.,0.,1.5,w+2*bred+.06,l+2*bred+.06,.07,'Timmer grått')
    for a,b,z0,n in ((w,l,.5,6),(w+2*bred,l+2*bred,1.5,5)):
        for s in (-1,1):
            for t in (-1,1):
                for k in range(n):
                    f.box(s*(.5*a+(.07 if k%2 else -.065)),t*(.5*b+(-.065 if k%2 else .07)),z0+.1+.15*k,.17 if k%2 else .13,.13 if k%2 else .17,.128,'Timmer')
    g = f.child(0.,-.5*l,0.)
    port_(g,0.,.66,.42,.74,'Ek','Timmer grått')
    q = f.child(0.,-.5*l-bred,0.)
    for u in (-.5,0.,.5):
        yta(q,u,-.012,1.96,.16,.24,'Svart')
    q = f.child(.5*w+bred,0.,0.,90.)
    yta(q,0.,-.012,1.96,.16,.24,'Svart')
    topp, e, W, ze = 3.05, .5*l+bred+.24, w+2*bred+.5, 2.2
    g = f.child(0.,0.,0.,90.)
    for s in (-1,1):
        q = f.child(s*(.5*w+bred),0.,0.,s*90.)
        q.face([(-.5*l-bred,0.,2.35),(.5*l+bred,0.,2.35),(0.,0.,topp-.02)],'Timmer brunt')
        kontur = [(0.,topp),(s*e,ze),(s*e,ze+.07),(0.,topp+.07)]
        g.prism(kontur if s > 0 else kontur[::-1],-.5*W,W,'Spån')
        for t in (-1,1):
            g.beam((t*(e+.03),s*(.5*W+.015),ze+.02),(-t*.09,s*(.5*W+.015+.02*t),topp+.15),.12,.035,'Timmer grått')
    f.box(0.,0.,topp+.09,W+.02,.18,.05,'Timmer grått')
    g = f.child(0.,-.5*l-.34,0.)                # steps of split logs
    for i in range(3):
        g.box(0.,-.26*i+.1,.46-.17*i,.6,.24,.07,'Trä grått')
    for s in (-1,1):
        g.beam((s*.26,.1,.42),(s*.26,-.5,.0),.06,.05,'Timmer grått')


def gärdsgård(points, rng, h=.62):
    """A fence of slanting split poles between pairs of stakes."""
    f = Frame('Gärdsgårdar')
    way = mjukt(points,6)
    kvar, spots = 0., []
    for (a,b),(p,q) in zip(way,way[1:]):
        l = hypot(p-a,q-b)
        t = kvar
        while t < l:
            spots.append((a+(p-a)*t/l,b+(q-b)*t/l))
            t += .42
        kvar = t-l
    for i,(x,d) in enumerate(spots):
        z = mark(x,d)
        for o in (-.05,.05):
            f.tube((x+o,d+o,z-.1),(x+o+rng.uniform(-.03,.03),d+o,z+h*rng.uniform(1.,1.18)),.02,'Trä grått',n=4)
        if i+3 < len(spots):
            p, q = spots[i+3]
            for k in range(2):
                f.tube((x,d,z+.04+.24*k),(p,q,mark(p,q)+.4+.24*k),.024,rng.choice(('Trä grått','Timmer grått')),n=4)


def vedtrave(f, w, h, rng):
    """Split birch wood stacked against a wall."""
    r = .055
    for j in range(round(h/(1.8*r))):
        for i in range(round(w/(2.05*r))):
            x = (i+.5*(j%2))*2.05*r-.5*w
            f.tube((x,0.,r+1.8*r*j),(x,-.3,r+1.8*r*j),r*rng.uniform(.88,1.),rng.choice(('Trä ljust','Trä ljust','Björkstam')),n=6)


def majstång(x, d, rng):
    """A maypole in leaves, with a cross arm and two wreaths."""
    f = Frame('Majstången',x,d,mark(x,d))
    f.tube((0.,0.,-.1),(0.,0.,3.7),.06,'Stam',.03,n=6)
    g = f.child(0.,0.,0.,14.)
    def ranka(a, b, n, r):
        for i in range(n):
            p = [u+(v-u)*(i+.5)/n for u,v in zip(a,b)]
            g.lump(p[0]+rng.uniform(-.02,.02),p[1]+rng.uniform(-.02,.02),p[2],r,r,r*1.1,'Lind %d'%rng.choice((2,3,3,4,5)),rng,n=6)
    ranka((0.,0.,.5),(0.,0.,3.75),17,.125)
    ranka((-.95,0.,2.85),(.95,0.,2.85),13,.1)
    for s in (-1,1):
        ring = [(s*.78+.27*cos(2*pi*i/14),0.,2.4+.27*sin(2*pi*i/14)) for i in range(15)]
        for a,b in zip(ring,ring[1:]):
            ranka(a,b,1,.085)
        for i in range(7):
            a = 2*pi*i/7
            g.lump(s*.78+.27*cos(a),-.08,2.4+.27*sin(a),.045,.035,.045,rng.choice(('Vit','Gul','Röd','Blå')),rng,n=5,bands=2)


group('08  •  Norra Berget')
BROFÄSTE = stad(-10.,NORR-1.2)
strandväg = [stad(e,NORR-1.05) for e in (16.,8.,0.,-8.5,-16.,-22.,-30.,-40.,-52.)]
stigar = (
    ([BROFÄSTE,(-9.2,-27.4),(-8.6,-32.),(-8.2,-37.),(-7.2,-42.2),(-4.,-46.),(0.,-47.8),(3.,-46.4)],1.05),
    ([(1.1,-32.4),(.9,-36.4),(2.4,-41.),(3.,-46.4),(4.6,-51.),(9.4,-54.),(18.,-58.)],.9),
    ([(-8.7,-31.4),(-12.2,-29.4),(-16.6,-24.4),(-22.,-18.6),(-27.,-13.)],.85),
    ([(0.,-47.8),(-1.8,-53.),(-3.6,-60.),(-3.2,-70.)],1.))


def norra_berget():
    rng = Random(41)
    stig(strandväg,1.25,.03)
    for i,(way,b) in enumerate(stigar):
        stig(way,b,.038+.008*i)
    # The houses, from the river upwards
    stuga('Storstugan',-3.9,-38.,-27.,3.9,2.5,1.5,rng,fram=(-.34,-.12,None,.32),högra=(-.24,.24),rök=(-.12,.26))
    f, topp = stuga('Röda stugan',7.,-42.7,-34.,3.3,2.2,1.45,rng,vägg='Falurött',tak_='Taktegel',rise=.44,fram=(-.32,None,.32),högra=(0.,),dörr='Grön')
    härbre('Härbret',-.6,-43.9,-14.,rng)
    stuga('Loftboden',-12.6,-34.6,-20.,3.1,2.1,2.15,rng,vägg='Timmer brunt',tak_='Spån',rise=.5,fram=(-.3,None,.32),högra=(0.,),rök=(),karm='Timmer grått')
    stuga('Smedjan',-13.2,-24.6,-52.,2.3,1.7,1.2,rng,vägg='Timmer grått',tak_='Torv',fram=(None,.3),högra=(0.,),vind=False,karm='Timmer grått',rök=(-.2,))
    stuga('Ladan',-20.6,-26.4,-38.,4.6,2.4,1.5,rng,vägg='Timmer grått',tak_='Spån',fram=(None,),högra=(),rök=(),vind=False,karm='Timmer grått')
    stuga('Röda magasinet',12.4,-49.4,-24.,3.,2.1,2.,rng,vägg='Falurött',tak_='Spån',rise=.46,fram=(-.3,None,.3),rök=(),dörr='Falurött')
    stuga('Fjällstugan',6.6,-58.,10.,3.6,2.4,1.5,rng,fram=(-.3,None,.3),rök=(.1,))
    stuga('Hälsingestugan',-11.4,-50.6,-10.,4.,2.5,1.6,rng,vägg='Timmer brunt',tak_='Torv',fram=(-.36,-.14,None,.34),rök=(.0,))
    stuga('Kvarnstugan',19.4,-50.6,-30.,2.6,2.,1.4,rng,vägg='Falurött',tak_='Taktegel',fram=(None,.3),rök=(.1,))
    vedtrave(Frame('Vedtravar',-2.55,-36.6,mark(-2.55,-36.6)+.02,63.),1.3,.7,rng)
    gärdsgård([(-7.,-31.),(-5.6,-34.4),(-1.6,-35.2),(.1,-35.)],rng)
    gärdsgård([(-9.7,-31.8),(-9.6,-37.),(-8.7,-42.)],rng)
    gärdsgård([(4.1,-45.8),(5.6,-46.2),(9.4,-45.8),(11.,-44.4)],rng)
    gärdsgård([(3.7,-52.),(8.8,-55.4),(16.,-58.6)],rng)
    gärdsgård([(-13.6,-29.8),(-17.6,-25.6),(-22.6,-20.6)],rng)
    majstång(-5.8,-47.6,rng)
    f = Frame('Flaggstången',3.9,-39.2,mark(3.9,-39.2))
    flagga(f,3.4,1.15)
    # Trees: pines above and at the sides, birches by the river and between the houses
    f = Frame('Björkstammar')
    for x,d,h in ((-5.7,-26.8,3.),(-3.2,-29.9,2.6),(-10.8,-22.8,2.8),(4.,-36.6,2.5),(9.8,-41.9,3.1),(12.6,-44.4,2.7),(-15.9,-18.6,2.8),(-17.6,-20.6,3.1),(-1.2,-49.8,3.),(1.6,-52.4,3.3),(4.9,-54.6,2.8),(10.,-46.6,3.),
                  (-6.6,-52.6,3.4),(-14.6,-40.4,3.2),(15.6,-47.,3.),(-9.6,-55.,3.2),(14.2,-54.8,3.2),(-19.4,-16.4,2.7),(17.,-51.8,3.),(-2.4,-42.,2.4)):
        björk(f.child(x,d,mark(x,d),rng.uniform(0.,360.)),h*rng.uniform(.95,1.05),rng)
    f = Frame('Tallstammar')
    for x,d,h in ((-10.9,-40.2,5.),(-9.9,-45.6,5.6),(-15.8,-32.,5.2),(-17.2,-36.,5.6),(-13.8,-45.2,5.8),(-20.,-31.6,5.4),(-24.,-24.,5.),(10.2,-51.4,5.),(13.2,-53.,5.4),(16.4,-55.4,5.6),(3.2,-60.6,5.6),(-6.6,-58.,5.8),(-15.6,-52.,5.8),(10.6,-61.,5.8),
                  (-23.4,-29.4,5.6),(20.4,-55.8,5.4),(-11.8,-60.,5.6),(-.6,-62.4,5.4)):
        tall(f.child(x,d,mark(x,d),rng.uniform(0.,360.)),h*rng.uniform(.95,1.05),rng)
    f = Frame('Buskar')
    for i in range(46):
        a, b = rng.uniform(-22.,20.), rng.uniform(2.6,20.)
        d = norrstrand(a)-b/HALV
        if all(bd._apart(way,a,d)[0] > w*.5+.55 for way,w in stigar) and all(hypot(a-x,d-q) > r for x,q,r in ((-3.9,-38.,3.),(7.,-42.7,2.6),(-.6,-43.9,2.),(-12.6,-34.6,2.6),(-13.2,-24.6,2.),(-20.6,-26.4,3.2),(12.4,-49.4,2.6),(6.6,-58.,2.8),(-11.4,-50.6,3.),(19.4,-50.6,2.2),(-5.8,-47.6,1.),(3.9,-39.2,.6))):
            buske(f.child(a,d,mark(a,d),rng.uniform(0.,360.)),rng.uniform(.5,1.),rng.uniform(.4,.7),rng,rng.choice(('Lind 1','Lind 2','Björk 2','Björk 3')))
    f = Frame('Ängsblommor')
    for x,d,r,n in ((-6.4,-33.,1.,26),(-1.6,-40.8,1.1,26),(5.2,-37.8,1.1,28),(3.9,-43.4,.9,22),(-10.8,-28.4,1.1,26),(9.8,-43.6,1.,22),(-3.2,-50.,1.3,30),(6.4,-49.,1.4,34),(-16.4,-27.8,1.,20)):
        for _ in range(n):
            a, q = rng.uniform(0.,6.28), r*sqrt(rng.random())
            p, q = x+q*cos(a), d+.8*q*sin(a)
            f.lump(p,q,mark(p,q)+.05,.035,.035,.045,rng.choice(('Vit','Vit','Gul','Lila','Blå','Rosa')),rng,n=5,bands=2)
    f = Frame('Stenar')
    for i in range(40):
        a, b = rng.uniform(-22.,19.), rng.uniform(3.,21.)
        d = norrstrand(a)-b/HALV
        if all(bd._apart(way,a,d)[0] > w*.5+.3 for way,w in stigar):
            r = rng.uniform(.1,.3)
            f.lump(a,d,mark(a,d)+.1*r,r,.8*r,.55*r,'Berg',rng,n=7)
    # Lamps along the paths, benches and visitors
    lyktor = Frame('Lyktstolpar')
    for i,(x,d) in enumerate(((-7.9,-25.6),(-9.5,-29.6),(-7.4,-34.6),(-9.,-39.8),(-5.8,-44.2),(-1.2,-46.6),(1.8,-34.2),(1.4,-39.),(3.9,-43.4),(2.6,-49.2),(7.4,-52.2),(-13.,-28.),(-17.8,-22.4),(13.,-55.4),(-15.,-38.4),(-8.6,-54.),(-17.8,-29.2))):
        lyktstolpe(lyktor.child(x,d,mark(x,d)),1.15,34. if i != 13 else 0.)
    for i,(e,u) in enumerate(((13.,-.35),(4.,-.35),(-3.,-.35),(-14.,-.35),(-19.,-.35),(-27.,-.35),(-33.,-.35),(-39.,-.35))):
        x, d = stad(e,NORR+u)
        lyktstolpe(lyktor.child(x,d,0.),1.05,30. if i in (1,2,3,4,5) else 0.)
    b = Frame('Bänkar')
    for x,d,a in ((-10.3,-33.6,75.),(1.9,-37.8,-80.),(-2.6,-47.9,160.),(-5.6,-24.2,135.),(5.3,-35.9,135.),(-14.8,-15.2,135.)):
        bänk(b.child(x,d,mark(x,d)+.02,a),.7)
    folk('Besökare',((-8.9,-26.4,2),(-8.3,-34.4,3),(-7.6,-40.4,2),(-4.4,-45.4,4),(-2.2,-46.6,3),(1.4,-46.9,2),(1.6,-38.6,3),(2.8,-44.2,2),(1.2,-34.,2),(-6.6,-46.,4),(4.3,-49.7,2),(-4.4,-48.8,3),(-11.4,-30.,2),(-15.6,-25.8,2),(.6,-41.9,2),(-3.1,-27.9,2),(3.4,-34.1,2),(-6.3,-24.6,1),(8.,-53.3,2),(-13.2,-17.6,2),(9.,-39.9,1)),rng,.42)


norra_berget()


# --- Life in the streets -----------------------------------------------------------------------

group('09  •  Torgliv')
glans = surface('Vattenspegel','6fa9bb',.08,.2,('4d8799',(5.,5.,5.),.006))


def statyn():
    """Gustav II Adolf in bronze on a pedestal of granite, looking over the square."""
    f = Frame('Gustav Adolfs staty',TX,TD,.066)
    sten = 'Kvader ljus'
    for b,z,h in ((1.7,.06,.14),(1.35,.18,.14),(1.02,.33,.2)):
        f.box(0.,0.,z,b,b,h,'Granit')
    f.box(0.,0.,1.03,.74,.74,1.24,sten)
    f.box(0.,0.,1.68,.94,.94,.1,sten)
    f.box(0.,-.38,1.05,.46,.02,.5,'Brons')
    g = f.child(0.,0.,1.73)
    g.box(0.,0.,.03,.5,.46,.06,'Brons')
    for s in (-1,1):
        g.tube((s*.11,-.03*s,.05),(s*.09,0.,.62),.085,'Brons',.1,n=7)
        g.lump(s*.12,-.06-.03*s,.08,.07,.12,.06,'Brons',n=6)
    g.tube((0.,0.,.5),(0.,0.,.78),.24,'Brons',.16,n=9)
    g.tube((0.,0.,.74),(0.,0.,1.1),.16,'Brons',.19,n=9)
    g.lump(0.,0.,1.1,.21,.13,.07,'Brons',n=8)
    g.lump(0.,-.01,1.27,.085,.095,.115,'Brons',n=8)
    svarv(g.child(0.,0.,1.33),[(0.,.2),(.03,.2),(.05,.1),(.16,.09)],'Brons',10)
    g.lump(.1,.05,1.45,.06,.1,.05,'Brons',n=6)
    g.line([(-.19,0.,1.05),(-.36,-.1,.95),(-.52,-.3,1.02)],.05,'Brons',n=6)
    g.tube((-.5,-.26,1.02),(-.62,-.46,1.06),.025,'Brons',n=5)
    g.line([(.19,0.,1.05),(.36,.03,.82),(.2,-.1,.7)],.05,'Brons',n=6)
    g.tube((.24,-.06,.72),(.42,.34,.3),.018,'Brons',n=5)
    g.face([(-.2,.12,1.12),(-.3,.3,.25),(.3,.3,.25),(.2,.12,1.12)],'Brons')
    g.face([(-.2,.11,1.12),(.2,.11,1.12),(.3,.29,.25),(-.3,.29,.25)],'Brons')


def fontän(x, d):
    """A round basin with two bowls, on the promenade of the Esplanade."""
    f = Frame('Fontänen',x,d,.05)
    for z0,z1,r in ((0.,.3,1.15),):
        svarv(f,[(z0-.1,r+.06),(z0+.08,r+.06),(z0+.1,r),(z1,r),(z1+.02,r+.07),(z1+.08,r+.07),(z1+.08,r-.08),(z1-.06,r-.08)],'Granit',20,lock=False)
    svarv(f,[(.2,1.09),(.24,1.08)],'Vattenspegel',20)
    svarv(f,[(.2,.26),(.42,.18),(.62,.12),(.74,.3),(.86,.56),(.9,.6),(.94,.6)],'Granit',16)
    svarv(f,[(.9,.54),(.95,.53)],'Vattenspegel',16)
    svarv(f,[(.94,.12),(1.16,.07),(1.24,.18),(1.32,.3),(1.35,.31)],'Granit',12)
    svarv(f,[(1.33,.27),(1.37,.26)],'Vattenspegel',12)
    f.tube((0.,0.,1.36),(0.,0.,1.8),.035,'Vit',.012,n=6)
    for r,z,n,s in ((.6,.93,8,.13),(.3,1.34,8,.1)):     # thin spouts over the rims of the bowls
        for i in range(n):
            a = 2*pi*(i+.5)/n
            c, q = cos(a), sin(a)
            f.line([(r*c,r*q,z),((r+s)*c,(r+s)*q,z-.05),((r+1.35*s)*c,(r+1.35*s)*q,.3 if r > .5 else .95)],.011,'Vit',n=4)


def drake(f, kropp, vinge, tagg):
    """A painted dragon on a granite plinth. Curled tail, folded wings and a little double crest."""
    svarv(f,[(-.044,.49),(.058,.52),(.11,.45)],'Granit',10)
    f.lump(0.,0.,.37,.376,.216,.259,kropp,n=10,bands=5)
    svans = [(-.16,0.,.374,.161),(-.43,.022,.234,.104),(-.63,.056,.202,.069),(-.79,.065,.308,.039),(-.781,.058,.459,.011)]
    for a,b in zip(svans,svans[1:]):
        f.tube(a[:3],b[:3],a[3],kropp,b[3],n=7)
    f.lump(-.78,.059,.474,.063,.047,.092,tagg,n=6)
    f.tube((.2,0.,.34),(.39,0.,.826),.173,kropp,.102,n=8)
    f.lump(.434,0.,.851,.184,.153,.177,kropp,n=9,bands=5)
    f.lump(.61,0.,.799,.167,.129,.099,kropp,n=8)
    for s in (-1,1):
        for x in (-.158,.213):
            f.lump(x,s*.128,.22,.121,.099,.106,kropp,n=7)
        f.lump(.484,s*.129,.909,.042,.039,.041,'Vit',n=6)
        f.lump(.504,s*.153,.909,.021,.019,.022,'Svart',n=5)
        f.tube((.34,s*.09,.933),(.212,s*.135,1.122),.053,tagg,.006,n=6)
        f.lump(.689,s*.065,.879,.022,.016,.012,'Marin',n=5)
        hand = .033,s*.16,.449
        spets = -.285,s*.37,.932
        for a,b in zip((hand,spets,(-.62,s*.361,.665)),(spets,(-.62,s*.361,.665),(-.39,s*.254,.649))):
            f.tube(a,b,.022,tagg,n=5)
        f.face([hand,spets,(-.62,s*.361,.665),(-.39,s*.254,.649),(-.346,s*.23,.46)][::s],vinge)
    for i in range(5):
        x, z = -.35+.158*i, .514+.118*sin(pi*i/4)
        f.tube((x,0.,z-.1),(x-.048,0.,z+.11),.086,tagg,.002,n=6)
    f.light('Drakljus',(.46,-.6,.85),6.,.15,'ffd793')


def torgliv():
    rng = Random(51)
    statyn()
    f = Frame('Torgstånd')
    for i,(e,s,a) in enumerate(((-2.7,-3.,-45.),(-1.1,-3.05,-45.),(.5,-3.,-45.),(2.1,-3.05,-45.),(3.3,-1.1,45.),(3.3,.6,45.),(3.3,2.3,45.))):
        torgstånd(f.child(*stad(e,s),.022,a),rng,('Röd','Blå','Gul','Grön','Röd','Orange','Marin')[i])
    c = Frame('Uteserveringar')
    for i in range(8):
        e, s = 2.4-.95*i, 3.15 if i%2 else 2.7
        cafébord(c.child(*stad(e,s),.022,rng.uniform(0.,90.)),rng,('Vit','Röd','Vit','Beige','Gul','Vit','Blå','Vit')[i])
    for i in range(5):
        cafébord(c.child(*stad(6.,-3.3+1.05*i),.02,rng.uniform(0.,90.)),rng,('Beige','Vit','Beige','Vit','Beige')[i])
    b = Frame('Bänkar')
    k = Frame('Blomkar')
    for e,s,a in ((-1.75,0.,45.),(1.75,0.,-135.),(0.,1.75,135.),(0.,-1.75,-45.)):
        bänk(b.child(*stad(e,s),.06,a),.8)
    for e,s in ((-1.75,-1.75),(1.75,-1.75),(1.75,1.75),(-1.75,1.75),(-4.1,-2.6),(-4.1,0.),(-4.1,2.6)):
        x, d = stad(e,s)
        svarv(k.child(x,d,.05),[(0.,.24),(.24,.3),(.26,.33),(.3,.33)],'Granit',10)
        blommor(k.child(x,d,.33),.42,.42,rng,.02)
    for e in (-3.2,-1.,1.2):
        x, d = stad(e,4.75)
        flagga(Frame('Flaggstänger',x,d,.03),2.7,.92)
    l = Frame('Lyktstolpar')
    for i,(e,s) in enumerate(((-3.9,-3.4),(3.9,-3.4),(3.9,3.5),(-3.9,3.5),(0.,-3.9),(-3.95,.9))):
        lyktstolpe(l.child(*stad(e,s),.05,-45.),1.35,56.,2)
    drake(plats('Drakparaden',-2.86,.55,.031,-2.),'Turkos','Marin','Gul')
    drake(plats('Drakparaden',-10.65,-20.1,.36,53.),'Röd','Orange','Gul')
    folk('Torgfolk',[(*stad(rng.uniform(-3.9,3.9),rng.uniform(-2.4,2.3)),rng.choice((1,2,2,3))) for _ in range(24)],rng)
    folk('Strosare',[(*stad(rng.uniform(4.7,6.4),rng.uniform(-3.6,4.4)),rng.choice((1,2,2))) for _ in range(8)]+[(*stad(rng.uniform(-4.,10.),rng.uniform(-6.2,-4.5)),rng.choice((1,2,2,3))) for _ in range(10)]
         +[(*stad(rng.uniform(-4.4,4.),rng.uniform(4.6,5.8)),rng.choice((1,2,2))) for _ in range(6)],rng)
    folk('Gatufolk',[(*stad(rng.uniform(-24.,-16.),rng.uniform(-6.2,-4.4)),2) for _ in range(5)]+[(*stad(rng.uniform(-30.,10.),-15.35),rng.choice((1,2))) for _ in range(12)]+[(*stad(rng.uniform(-11.4,-8.6),rng.uniform(-11.5,14.)),rng.choice((1,2,2,3))) for _ in range(20)]
         +[(*stad(rng.uniform(-28.,10.),-17.25),rng.choice((1,2))) for _ in range(8)],rng)


def parken():
    """Vängåvan: lawns, limes and a round bed of flowers. Then the Esplanade with its two rows of trees."""
    rng = Random(52)
    f = Frame('Rundeln',*stad(-.2,-10.8),.03)
    svarv(f,[(0.,1.02),(.12,1.02),(.14,.94),(.1,.94)],'Granit',20,lock=False)
    svarv(f,[(.08,.95),(.12,.94),(.2,.5),(.24,.1)],'Gräs mörk',18)
    for r,n,toner in ((.84,34,('Röd',)),(.66,26,('Gul','Vit')),(.45,17,('Rosa','Lila')),(.22,8,('Vit',))):
        for i in range(n):
            a = 2*pi*i/n
            f.lump(r*cos(a),r*sin(a),.15+.13*(.95-r),.055,.055,.05,rng.choice(toner),rng,n=5,bands=2)
    b = Frame('Bänkar')
    for e,s,a in ((-1.9,-10.2,135.),(1.6,-10.2,135.),(-.75,-12.6,45.),(-.75,-8.9,45.)):
        bänk(b.child(*stad(e,s),.09,a),.7)
    t = Frame('Lindstammar')
    for e,s,h in ((-3.6,-13.9,2.3),(-3.6,-11.8,2.2),(-3.6,-9.6,2.),(-3.5,-7.7,1.8),(3.3,-13.9,2.3),(3.3,-7.7,1.8),(-1.6,-13.9,2.2),(1.4,-13.9,2.3)):
        x, d = stad(e,s)
        träd(t.child(x,d,.05,rng.uniform(0.,360.)),h*rng.uniform(.95,1.05),.36*h,rng)
    for e,rad_ in ((-12.35,(-10.3,-8.2,-3.,-1.2,.6,2.4,7.4,9.4,11.4,13.4)),(-7.65,(-10.3,-8.2,-3.,3.1,7.4,9.4,11.4,13.4))):
        for s in rad_:
            x, d = stad(e,s)
            h = 2.25 if s < -7. else 1.95
            träd(t.child(x,d,.05,rng.uniform(0.,360.)),h*rng.uniform(.95,1.05),.37*h,rng)
    for e0 in (-26.2,-38.2):                    # small trees in the side streets
        for s in (-5.3,5.2):
            x, d = stad(e0+1.6,s)
            träd(t.child(x,d,.03),1.9,.68,rng,11)
    x, d = stad(-10.,-13.)
    fontän(x,d)
    k = Frame('Blomkar')
    for s in (-10.6,-8.6,-2.4,0.,2.4):
        blommor(k.child(*stad(-10.,s),.03,45.),1.2,.7,rng)
    for e,s,a in ((-11.5,-9.4,45.),(-8.5,-9.4,-135.),(-11.5,-13.6,45.),(-8.5,-13.8,-135.),(-8.5,-1.2,-135.),(-8.5,1.2,-135.)):
        bänk(b.child(*stad(e,s),.03,a),.8)
    l = Frame('Lyktstolpar')
    for i,(e,s) in enumerate(((-12.1,-14.9),(-7.9,-14.9),(-11.4,-7.2),(-8.6,-7.2),(-10.,-3.5),(-10.,3.7),(-10.,7.),(-10.,12.),(-4.3,-14.6),(4.,-14.6),(4.,-6.9),(-4.3,-6.9))):
        lyktstolpe(l.child(*stad(e,s),.05,45.),1.25,46.,2)
    for i,e in enumerate((-15.,-20.,-26.,-32.,-38.,7.)):
        lyktstolpe(l.child(*stad(e,-17.3),.02,-45.),1.2,46. if i != 4 else 0.)
    for i,(e,s) in enumerate(((-17.,-5.2),(-23.,-5.2),(-19.,5.2),(-29.5,-5.2),(5.6,-5.4),(5.6,5.3))):
        lyktstolpe(l.child(*stad(e,s),.02,45.),1.2,46.)
    m = Frame('Vägmarkeringar')
    def streck(e, s, a, b, z=.02):
        x, d = stad(e,s)
        platta(m.child(x,d,mark(x,d)+z,-45.),0.,0.,0.,a,b,'Vit')
    for i in range(48):
        if not -16. < 9.-1.3*i < -4.:
            streck(9.-1.3*i,-16.42,.6,.05)
    for e in (-15.5,-4.5):                      # crossings
        for i in range(6):
            streck(e,-16.95+.21*i,.62,.11)
    for i in range(9):
        if i < 7:
            streck(-14.6+.23*i,-15.2,.12,.6,.026)
            streck(-6.8+.23*i,-15.2,.12,.6,.026)
    # Traffic: along the river the cars drive east and west, on the Esplanade north and south
    v = Frame('Trafik')
    for e,s,a in ((-13.6,-16.75,135.),(-17.6,-16.1,-45.),(-28.4,-16.75,135.),(-31.6,-16.1,-45.),(-3.4,-16.1,-45.),(2.4,-16.75,135.),(8.6,-16.1,-45.),(-42.,-16.75,135.)):
        x, d = stad(e,s)
        bil(v.child(x,d,mark(x,d)+.02,a),rng.uniform(1.,1.1),rng.choice(lacker),rng.random() < .2)
    x, d = stad(-23.4,-16.1)
    buss(v.child(x,d,.02,-45.),2.5,'Blå')
    for e,s,a in ((-14.3,-12.4,45.),(-13.6,-3.4,45.),(-14.3,8.4,45.),(-5.7,-9.2,-135.),(-5.7,5.6,-135.),(-6.4,-12.9,-135.),(-26.6,-10.,45.),(-25.8,-3.,-135.)):
        x, d = stad(e,s)
        bil(v.child(x,d,mark(x,d)+.03,a),rng.uniform(.98,1.08),rng.choice(lacker),rng.random() < .2)
    c = Frame('Cyklister')
    for e,s,a in ((-9.4,-5.,-45.),(-17.,-17.3,-45.),(-1.,-15.5,135.),(-9.4,4.8,45.),(3.,-5.4,135.)):
        cykel(c.child(*stad(e,s),.05,a),rng)
    # On the bridge: tubs of flowers, a cyclist and people on their way to the old houses
    rygg = lambda s: .3*cos(pi*(s-.5*(SOR+NORR))/(SOR-NORR+1.9))**2+.05
    for i,(e,s) in enumerate(((-12.2,-18.4),(-12.2,-21.6),(-7.8,-18.4),(-7.8,-21.6))):
        x, d = stad(e,s)
        svarv(k.child(x,d,rygg(s)),[(0.,.24),(.24,.3),(.26,.33),(.3,.33)],'Granit',10)
        blommor(k.child(x,d,rygg(s)+.28),.42,.42,rng,.02)
    cykel(c.child(*stad(-9.2,-20.4),rygg(-20.4),45.),rng)
    g = Frame('Brofolk')
    for e,s,n in ((-10.6,-19.,2),(-11.6,-20.8,1),(-8.7,-18.9,2),(-10.2,-21.8,3),(-12.6,-20.1,2)):
        for q in range(n):
            x, d = stad(e+.2*q,s+rng.uniform(-.06,.06))
            människa(g.child(x,d,rygg(s),rng.uniform(0.,360.)),rng)
    r = Frame('Roddbåtar')
    for e,s,a,tone in ((-15.4,-18.3,-45.,'Röd'),(-18.6,-18.3,-45.,'Blå'),(1.,-18.3,-45.,'Vit'),(-28.,-21.6,-45.,'Grön'),(-34.,-18.4,-45.,'Vit'),(3.6,-21.7,-45.,'Blå')):
        x, d = stad(e,s)
        g = r.child(x,d,VATTEN,a+rng.uniform(-4.,4.))
        skrov(g,1.25,.44,tone,'Vit',.9)
        for u in (-.32,-.05,.22):
            g.box(u,0.,.14,.09,.36,.025,'Trä grått')


torgliv()
parken()


# --- The end ---------------------------------------------------------------------------------

haze(['Fjord'],36.,SLUT+14.,.2)
haze(['Brostål','Betong','Stål','Vit','Gräs mörk','Segel'],24.,104.,.36)
finish()

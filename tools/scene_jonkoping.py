"""Jönköping. The strip of town between Munksjön and the great lake Vättern, seen from the south shore of Munksjön, looking north (bearing 352 degrees).

East is right and eight degrees towards the viewer, so the fronts that face south look at us and catch the evening sun, which stands
in the north-west on the left. From left to right: the match factory, Sofiakyrkan, the harbour canal, Göta hovrätt with the old town hall,
Kristine kyrka, and the escarpment of Huskvarna. Nearer, the paper mill and Spira stand on the west shore of Munksjön, the houses of
Kålgården on the east shore. Huskvarna, the headlands behind it and the island of Visingsö really lie 25 to 40 degrees further right.
"""
from bisect import bisect
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import bmesh

from city_kit import city_bond, city_parts, city_pantiles, city_paving
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 16.5, 4.2
lutning = radians(pitch)
aim_camera(xyz(0.,-focus*cos(lutning),target+focus*sin(lutning)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
rigg = set(sc.objects)


# --- The map ---------------------------------------------------------------------------------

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


VATTEN = -.55                           # both lakes stand at one level, below the quays
PLAN, SLUT, HORISONT = 15., 118., .38   # level ground up to here, and the horizon of Vättern: its depth and its place in the frame
fall = (lens.see(0.,PLAN+.1,VATTEN)[1]-lens.see(0.,PLAN-.1,VATTEN)[1])/.2
rad = kurva([(PLAN,lens.see(0.,PLAN,VATTEN)[1]),(20.,.4825),(30.,.4525),(40.,.434),(52.,.418),(66.,.406),(82.,.3955),(100.,.3868),(SLUT,HORISONT)],fall)


def skala(d):
    """How much smaller things are drawn out on Vättern."""
    return exp(-.0155*max(0.,d-PLAN))


def nivå(d):
    """The surface of the water. Behind the town it climbs the frame until it ends at the horizon."""
    return VATTEN if d <= PLAN else lens.at(0.,rad(d),d)[1]


def u_x(u, d):
    """The x that appears u metres right of the middle of the frame at depth d."""
    return u/lens.scale(d,nivå(d))


kanal = lambda d: 1.6+.035*(d+2.3)      # the middle of the harbour canal
BREDD = .82                             # and half its width
kaj = lambda x: -2.3-.1405*(x-1.6)      # the quay where the town meets Munksjön
norr = kurva([(-36.,42.),(-27.5,40.),(-23.,31.),(-18.5,25.),(-13.,22.4),(-8.,20.6),(-4.5,17.),(-1.5,14.2),(1.,13.4),(4.4,13.5),(5.4,20.4),(7.,22.2),(12.,22.6),(18.,23.),(24.,24.4),(28.4,28.4),(36.,29.4)])     # where the level ground ends at Vättern
väst = kurva([(-25.6,-34.),(-24.9,-18.),(-24.3,-11.),(-23.4,-8.6),(-21.6,-7.4),(-18.,-6.8),(-12.,-6.6),(-6.,-7.1),(-.6,-8.8)])      # the quay of the paper mill
öst = kurva([(-33.4,32.),(-32.2,18.),(-31.2,13.6),(-30.,12.2),(-27.,11.3),(-20.,10.6),(-12.,10.4),(-6.,10.8),(-3.4,11.8)])         # the shore of Kålgården
söder = kurva([(-34.,-26.4),(-20.,-26.8),(-14.,-26.8),(-10.,-27.2),(-6.,-28.5),(-3.,-30.),(0.,-31.9),(4.,-34.1),(8.,-35.2),(12.,-35.),(16.,-34.4),(22.,-34.),(34.,-33.9)])      # the near shore
bort_v = kurva([(34.,-26.),(40.,-27.4),(48.,-27.4),(58.,-25.6),(76.,-22.),(96.,-18.),(SLUT,-14.6)])                 # the far shores of Vättern
bort_ö = kurva([(26.,27.4),(30.,28.6),(44.,27.),(60.,23.6),(80.,18.8),(100.,14.6),(SLUT,12.)])


def strand(d, sida):
    """Where Vättern ends on the left (-1) or on the right (1) at this depth."""
    if d > 28. and sida > 0:
        return bort_ö(d)
    if d > 40. and sida < 0:
        return bort_v(d)
    a, b = (-34.,2.) if sida < 0 else (2.,34.)
    for _ in range(26):
        m = .5*(a+b)
        if (norr(m) > d) == (sida < 0):
            a = m
        else:
            b = m
    return .5*(a+b)


def äng(x, d):
    """The meadow on the near shore."""
    n = söder(x)-d
    if n < 0.:
        return VATTEN+.35*max(-1.,n)
    return VATTEN+.05+.62*mjuk(n/5.)+.3*mjuk(n/16.)*(1.+.7*sin(.31*x+.5)*cos(.2*d))


def mark(x, d):
    """The ground of the town, and of the far shores."""
    if d < söder(x)+.5:
        return äng(x,d)
    if d <= PLAN:
        return 0.
    z = nivå(d)-VATTEN*skala(d)
    if d > 26.:
        n = x-bort_ö(d) if x > 0. else bort_v(d)-x
        z += skala(d)*(.17*max(0.,n) if x > 0. else .1*max(0.,n))
    return z


def plats(name, x, d, z=0., turn=-8.):
    """A frame in the street grid. Its front looks south, its right-hand side east."""
    return Frame(name,x,d,mark(x,d)+z,turn)


# --- Materials -------------------------------------------------------------------------------

def yta_(name, tone, shade, rough=.8, grain=(1.3,1.5,1.9), bump=.01, metal=0.):
    return surface(name,tone,rough,metal,(shade,grain,bump))


for name,tone,shade in (
        ('Puts gul','f1d48c','d6b169'), ('Puts halm','f6e3b4','dcc48e'), ('Puts kräm','f5ebd4','ddcdae'), ('Puts grå','cfcabf','aba59a'), ('Puts ockra','e2b368','bf8d4b'), ('Puts rosa','e4b7a0','c18f78'), ('Puts vit','f8f4ea','ddd6c7'),
        ('Puts grön','bcc6a9','96a182'), ('List','f8f1e2','ded2bc'), ('List grå','b9b3a8','959086'), ('Granit','aaa39a','857e76'), ('Granit mörk','7d7873','5b5753'), ('Betong','c9c5bd','a39e95')):
    yta_(name,tone,shade)
for name,tone,shade in (('Tegel röd','aa5b43','84412f'), ('Tegel brun','95513b','6f3829'), ('Kyrktegel','9d5040','75382c'), ('Brukstegel','a05c45','793f2f'), ('Skorstenstegel','9c5641','733c2d'), ('Tegel gult','d8b27c','b88d57')):
    city_bond(yta_(name,tone,shade,.82,(1.7,1.9,2.3),.014))
for name,tone,shade in (('Kvader grå','bdb6a9','978f83'), ('Kvader ljus','e6dac3','c5b699')):
    city_bond(yta_(name,tone,shade,.82,(2.,2.2,2.6),.02),True)
for name,tone,shade in (('Plåt svart','474a53','32353c'), ('Plåt grå','7f878f','626a72'), ('Plåt röd','9a4434','74301f'), ('Koppar','74ad98','4f8673'), ('Spirkoppar','86a89a','5c8075')):
    yta_(name,tone,shade,.5,(1.1,1.1,1.6),.004,.12)
city_bond(yta_('Skiffer','4d535f','363b46',.56,(1.3,1.5,2.),.01),course=.085)
city_pantiles('Taktegel','b85c3d','86402c',rib=.13,course=.1)
for name,tone,shade,grain in (
        ('Asfalt','74757c','5b5c63',1.8), ('Grus','d3bf9c','b09a76',3.), ('Gräs','84a453','5f7f3c',2.2), ('Gräs ljus','98b45f','728f45',2.2), ('Gräs mörk','658441','476131',2.4), ('Sand','ecd9b0','d3bb8c',3.),
        ('Trä','a67c57','7a573c',3.), ('Trä ljust','d0ab78','a9834f',3.), ('Trä grått','b3a695','8a7e70',3.), ('Ek','7d5538','593a26',3.), ('Björkstam','eee8dc','9a9087',4.), ('Stam','6a5444','4a392e',4.)):
    surface(name,tone,.86,texture=(shade,(grain,)*3,.014))
gata = xyz(cos(radians(8.)),-sin(radians(8.)),0.)
city_paving(yta_('Gatsten','a99f94','857c72',.84,(2.4,)*3,.012),.3,.3,atan2(gata.y,gata.x))
city_paving(yta_('Torgsten','c9bca9','a89a86',.84,(2.,)*3,.012),.55,.55,atan2(gata.y,gata.x))
city_paving(yta_('Trottoar','c3bbb0','a0978b',.84,(2.,)*3,.01),.8,.5,atan2(gata.y,gata.x))
for name,tone in (
        ('Vit','f9f6ee'), ('Röd','c8392f'), ('Marin','263a67'), ('Blå','2f6fae'), ('Ljusblå','7bb3d2'), ('Gul','f0bf3e'), ('Orange','e97b2d'), ('Grön','34785a'), ('Svart','2a2b30'), ('Rosa','da7492'), ('Lila','8c6aae'),
        ('Hud','dca17c'), ('Mörk hud','a06b49'), ('Hår','3c2c24'), ('Ljust hår','cba868'), ('Gummi','2e2e33'), ('Turkos','46afa9'), ('Beige','d8c6a4')):
    surface(name,tone,.55)
surface('Järn','33373d',.45,.4)
surface('Guld','ebbd4d',.3,.7)
surface('Stål','b9c2c6',.45,.25,('9aa5aa',(2.2,2.2,2.6),.006))
surface('Bilglas','31495a',.18,.3)
surface('Lykta','ffd796',.32,glow=6.)
surface('Lampa','ffe2ae',.3,glow=8.)
surface('Rött ljus','ff3b2d',.32,glow=6.)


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
glöd('Kyrkfönster','ffa648',.95,(.16,.01,.04,.8,1.))
surface('Urtavla','f6efdc',.5)
glöd('Urtavla','ffe2ac',1.4,(.3,.0,.05,.9,1.))
foliage('Segel','f8f2e5',('ebe2cf',(1.5,1.5,1.5),.004))
for family,tones in (('Lind',('2c4a26','3d6130','52793a','6a9043','84a84f','9dba5f','b7cb74')),
                     ('Björk',('3d5b2b','557836','6f9340','8bab50','a7c264','c0d47d','d6e19a'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))

def bräder(name, tone, shade, bredd=.12, fog='6a6664'):
    """Standing boards, drawn by the shader on a wall of any bearing."""
    nt = surface(name,tone,.82,texture=(shade,(9.,9.,.8),.006)).node_tree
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
    bs, geo, split, cross = nt.nodes['Principled BSDF'], new('ShaderNodeNewGeometry'), new('ShaderNodeSeparateXYZ'), new('ShaderNodeVectorMath')
    cross.operation = 'CROSS_PRODUCT'
    link(geo.outputs['True Normal'],cross.inputs[0])
    link(geo.outputs['Position'],cross.inputs[1])
    link(cross.outputs[0],split.inputs[0])
    wave = maths('ABSOLUTE',maths('SUBTRACT',maths('FRACT',maths('DIVIDE',split.outputs[2],bredd)),.5))
    ramp, mix = new('ShaderNodeValToRGB'), new('ShaderNodeMixRGB')
    a, b = ramp.color_ramp.elements
    a.position, b.position = .4, .49
    a.color, b.color = (1.,1.,1.,1.), color(fog)
    link(wave,ramp.inputs[0])
    mix.blend_type, mix.inputs[0].default_value = 'MULTIPLY', .7
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])


bräder('Falurött','a23f2c','7d2d20')
bräder('Panel gul','eec774','cfa353')
bräder('Panel vit','f3efe4','d5cebf')
surface('Fjärran äng','86a05a',.92,texture=('5d7a43',(.7,.7,1.4),.01))
surface('Balkongglas','b9d2d8',.2,.2)
for i,(tone,shade) in enumerate((('8f9a52','6d7a3b'),('a9a45c','83803f'),('c2b06c','988648'))):
    foliage('Vass %d' % i,tone,(shade,(8.,8.,2.),.004))
for i,(tone,shade) in enumerate((('4f8248','38643a'),('6b9a4f','4f7c3d'))):
    surface('Näckros %d' % i,tone,.5,texture=(shade,(5.,)*3,.004))
surface('Svan','fbfaf4',.7)
surface('Dun','a79c90',.85)
for name,base,tint,gain in (('Glas klart','6f8f9c','ffd08e',.42), ('Glas gult','c99a3c','ffb23e',.7), ('Glas bärnsten','b8702a','ff8a2c',.75), ('Glas orange','a3482a','ff5f28',.7)):
    surface(name,base,.16,.15)
    glöd(name,tint,gain,(.35,.0,.12,.9,1.))
for name,tone,tint in (('Ballong röd','cf3b30','ff5a3c'), ('Ballong vit','f8f0e2','ffd9a8')):
    surface(name,tone,.5)
    glöd(name,tint,.55,(.05,.0,.0,.5,.8))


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


# --- Houses ----------------------------------------------------------------------------------

HB, HV = .84, .66                       # the ground floor, and the storeys above it


def stil(vägg, botten, lister, tak, ram='Vit'):
    return dict(vägg=vägg,botten=botten,lister=lister,tak=tak,ram=ram)


def fönster(g, x, z, w, h, rng, m, ut=0., varm=False, krön=None, fin=2):
    yta(g,x,-ut-.012,z,w+.08,h+.08,m['lister'])
    yta(g,x,-ut-.024,z,w,h,ruta(rng,varm))
    if fin:
        yta(g,x+.007,-ut-.034,z,.022,h,m['ram'])
        yta(g,x,-ut-.036,z+.17*h,w,.02,m['ram'])
    if fin > 1:
        g.box(x,-ut-.03,z-.5*h-.06,w+.12,.06,.03,m['lister'])
    if krön == 'tak':
        g.box(x,-ut-.04,z+.5*h+.07,w+.15,.08,.045,m['lister'])


def skyltfönster(g, x, w, m, rng, port=False, hb=HB):
    """A shop window, or the door of the house."""
    if port:
        yta(g,x,-.014,.44*hb,min(.42,w)+.1,.88*hb,m['lister'])
        yta(g,x,-.028,.42*hb,min(.42,w),.84*hb-.06,'Ek')
        yta(g,x,-.042,.6*hb,.2,.24,'Ruta 3')
        return
    yta(g,x,-.014,.48*hb,w+.05,.66*hb,'Järn')
    yta(g,x,-.028,.46*hb,w,.56*hb,rng.choice(('Ruta 2','Ruta 3','Ruta 4','Ruta 5','Ruta 1')))
    yta(g,x+.01,-.04,.46*hb,.02,.56*hb,'Järn')


def fasad(g, w, n, m, rng, *, gata=True, takt=.55, hb=HB, hv=HV, fin=2, port=None, markis=None, lyft=0.):
    """A front: shops below, storeys with windows above, string courses and a cornice."""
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
        if gata:
            skyltfönster(g,x,steg-.14,m,rng,i == port,hb)
        else:
            fönster(g,x,.55*hb,.22,.32,rng,m,fin=min(fin,1))
        for j in range(1,n):
            fönster(g,x,hb+(j-.5)*hv+.02,.24,.38 if j < 3 else .34,rng,m,krön='tak' if fin > 1 and gata and j == 1 else None,fin=fin)
    if gata:
        g.box(0.,-.03,hb+.02+lyft,w-.008,.07,.07,m['lister'])
    g.box(0.,-.05,top-.05+lyft,w-.008,.12,.1,m['lister'])
    if markis and gata:
        a, b, tone = markis
        g.face([(a,-.36,.68*hb),(b,-.36,.68*hb),(b,-.02,.86*hb),(a,-.02,.86*hb)],tone)
        g.face([(a,-.365,.58*hb),(b,-.365,.58*hb),(b,-.365,.68*hb),(a,-.365,.68*hb)],'Vit')
    return top


def fals(f, a, b, o, mat):
    """A standing seam from the eaves at a to b, o to either side."""
    lo, hi = ([(p[0]-o[0],p[1]-o[1],p[2]),(p[0],p[1],p[2]+.03),(p[0]+o[0],p[1]+o[1],p[2])] for p in (a,b))
    for k in (0,1):
        f.face([lo[k],lo[k+1],hi[k+1],hi[k]],mat)


def tak(f, x0, x1, d0, d1, z, steg, mat, valm=(False,False), gavel='Puts grå', falsar=.34):
    """A roof that rises in steps of (height, inset). valm says which ends lean back like the slopes, the others are gables."""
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


def takkupa(f, x, d, z, m, rng, b=.36, h=.38, djup=.6, spets=True):
    """A dormer whose front stands at d, its foot at z."""
    f.box(x,d+.5*djup,z+.5*h,b,djup,h,m['vägg'])
    fönster(f.child(0.,d,0.),x,z+.54*h,.55*b,.62*h,rng,m,fin=1)
    r = .18 if spets else .09
    for s in (-1,1):
        f.face([(x+s*(.5*b+.06),d-.07,z+h-.01),(x+s*(.5*b+.06),d+djup+.1,z+h-.01),(x,d+djup+.1,z+h+r),(x,d-.07,z+h+r)][::s],m['tak'])
    f.face([(x-.5*b-.02,d-.02,z+h),(x+.5*b+.02,d-.02,z+h),(x,d-.02,z+h+r-.03)],m['lister'])


def skorsten(f, x, d, z, h, b=.22):
    f.box(x,d,z+.5*h,b,.8*b,h,'Skorstenstegel')
    f.box(x,d,z+h+.02,b+.06,.8*b+.06,.05,'Granit mörk')
    f.box(x,d,z+h+.08,.5*b,.4*b,.08,'Järn')


TAK = {'mansard':lambda r,l: [(0.,-.1),(.62*r,.24),(r,.5*l)], 'sadel':lambda r,l: [(0.,-.12),(.92*r,.5*l)], 'brant':lambda r,l: [(0.,-.1),(.8*r,.34),(1.15*r,.5*l)],
       'valm':lambda r,l: [(0.,-.12),(.85*r,.5*l)], 'platt':lambda r,l: [(0.,-.1),(.3*r,.42*l),(.32*r,.44*l)]}


def hus(f, w, l, n, m, rng, *, gata=True, taktyp='mansard', resning=.95, kupor=None, skorstenar=1, fin=2, port=None, markis=None, takt=.55, hb=HB, hv=HV, öst=True, valm=(False,False)):
    """A house with its front to the south at d=0. Its east side shows as well."""
    top = fasad(f,w,n,m,rng,gata=gata,takt=takt,hb=hb,hv=hv,fin=fin,port=port,markis=markis)
    if öst:
        fasad(f.child(.5*w,.5*l,0.,90.),l,n,m,rng,gata=False,takt=takt,hb=hb,hv=hv,fin=min(fin,1),lyft=.004)
    else:
        f.face([(.5*w,0.,-.2),(.5*w,l,-.2),(.5*w,l,top),(.5*w,0.,top)],m['vägg'])
    f.face([(-.5*w,l,-.2),(-.5*w,0.,-.2),(-.5*w,0.,top),(-.5*w,l,top)],m['vägg'])
    f.face([(.5*w,l,-.2),(-.5*w,l,-.2),(-.5*w,l,top),(.5*w,l,top)],m['vägg'])
    r = resning
    tak(f,-.5*w,.5*w,0.,l,top,TAK[taktyp](r,l),m['tak'],valm if taktyp != 'platt' else (True,True),m['vägg'],falsar=.34 if fin else 0)
    kupor = (max(1,round(w/1.2)) if taktyp in ('mansard','brant') else 0) if kupor is None else kupor
    for i in range(kupor):
        takkupa(f,((i+.5)/kupor-.5)*(w-(.6 if valm[1] else 0.)-(.6 if valm[0] else 0.)),.06,top+.08,m,rng,spets=i%2 == 0 or kupor < 3)
    for i in range(skorstenar):
        skorsten(f,(.36 if i else -.3)*w,.62*l,top+.5*r,.7*r)
    return top


def räcke(q, l, z, h, d=0., mat='Järn', steg=.1):
    """An iron railing of length l along x, its foot at z."""
    q.box(0.,d,z+h,l,.035,.03,mat)
    q.box(0.,d,z+.05,l,.025,.025,mat)
    n = max(2,round(l/steg))
    for i in range(n+1):
        yta(q,l*(i/n-.5),d,z+.5*h,.016,h,mat)


# --- People, traffic, boats and trees ------------------------------------------------------------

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


def sittande(f, rng, h=.38):
    """Somebody who sits on the ground, on a bench or on the edge of a jetty, the legs towards -d."""
    h *= rng.uniform(.9,1.06)
    tyg, ben = rng.choice(('Vit','Blå','Röd','Gul','Ljusblå','Grön','Rosa','Orange','Turkos','Beige')), rng.choice(('Marin','Beige','Hud','Hud','Svart'))
    for s in (-1,1):
        f.tube((s*.06*h,0.,.06*h),(s*.08*h,-.25*h,.12*h),.055*h,ben,.05*h,n=4)
        f.tube((s*.08*h,-.25*h,.12*h),(s*.08*h,-.46*h,.02*h),.045*h,ben,.035*h,n=4)
        f.tube((s*.11*h,.02*h,.34*h),(s*.13*h,-.14*h,.14*h),.03*h,'Hud',n=4)
    f.tube((0.,.03*h,.02*h),(0.,.05*h,.4*h),.1*h,tyg,.12*h,n=6)
    f.lump(0.,.04*h,.5*h,.065*h,.07*h,.085*h,'Hud',n=6)
    f.tube((0.,.05*h,.52*h),(0.,.05*h,.6*h),.076*h,rng.choice(('Hår','Ljust hår','Ljust hår','Röd','Vit')),.045*h,n=5)


def liggande(f, rng, h=.38):
    """Somebody who sunbathes on a towel, the head towards +d."""
    platta(f,0.,0.,.012,.36*h+.06,1.2*h,rng.choice(('Röd','Blå','Gul','Vit','Turkos','Orange','Rosa')))
    tyg = rng.choice(('Röd','Marin','Turkos','Svart','Gul'))
    for s in (-1,1):
        f.tube((s*.05*h,-.5*h,.05*h),(s*.05*h,-.06*h,.07*h),.035*h,'Hud',.05*h,n=4)
        f.tube((s*.13*h,.28*h,.06*h),(s*.2*h,.02*h,.04*h),.028*h,'Hud',n=4)
    f.tube((0.,-.1*h,.08*h),(0.,.08*h,.08*h),.09*h,tyg,.09*h,n=6)
    f.tube((0.,.08*h,.08*h),(0.,.32*h,.08*h),.09*h,'Hud',.1*h,n=6)
    f.lump(0.,.44*h,.08*h,.065*h,.08*h,.07*h,rng.choice(('Hår','Ljust hår')),n=6)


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


def träd(f, h, r, rng, antal=13, släkt='Lind', name='Crown clusters • Lindar', stam='Stam', ton=2.7, bas=.3):
    """A broadleaf: a stem and a dome of sprays, paler towards the top."""
    f.tube((0.,0.,-.05),(.01*h,0.,h*(bas+.12)),.03*h**.8,stam,.02*h**.8,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    x, d, _ = lokalt(f.p(0.,0.,0.))
    if abs(x) > 10.5 or d > 13.:               # further out a few sprays less
        antal = round(.85*antal)
    for i in range(antal):
        c = 1.-2.*(i+.5)/antal
        a, q = 2.39996*i+rng.uniform(-.3,.3), .64*r*sqrt(max(0.,1.-.84*c*c))*(1.-.16*c)*rng.uniform(.88,1.1)
        k = r*rng.uniform(.4,.5)*(1.-.12*c)
        crown.spray(q*cos(a),q*sin(a),h*(.5*(1.+bas)-.01+.36*(1.-bas)*c+rng.uniform(-.015,.015)),k,k,.24*(1.-bas)*h*rng.uniform(.9,1.1),
                    '%s %d'%(släkt,max(1,min(5,round(ton+1.35*c+rng.uniform(-.6,.6))))),rng,n=6,close=True)
    crown.finish_crown(first)


def björk(f, h, rng, antal=21):
    """A white stem and a tall, loose crown whose outer twigs hang."""
    r, k = .21*h, h**.8
    f.tube((0.,0.,-.05),(.015*h,0.,.5*h),.021*k,'Björkstam',.014*k,n=7)
    f.tube((.015*h,0.,.5*h),(0.,.01*h,.93*h),.014*k,'Björkstam',.004,n=5)
    crown = f.child(name='Crown clusters • Björkar')
    first = len(crown.parts.faces)
    for i in range(antal):
        c = 1.-2.*(i+.5)/antal
        a, q = 2.39996*i+rng.uniform(-.3,.3), r*(.16+.8*sqrt(1.-c*c))*(1.-.24*c)*rng.uniform(.72,1.12)
        k = r*rng.uniform(.38,.52)*(1.-.18*c)
        crown.spray(q*cos(a),q*sin(a),h*(.65+.31*c)-.22*q,k,k,.08*h*rng.uniform(.85,1.25),'Björk %d'%max(1,min(5,round(3.2+1.4*c+rng.uniform(-.7,.7)))),rng,n=6,close=True)
    crown.finish_crown(first)


def buske(f, w, h, rng, ton='Lind 2'):
    """A low, wide shrub of five sprays."""
    crown = f.child(name='Crown clusters • Buskar')
    first = len(crown.parts.faces)
    for i in range(5):
        a, q = 1.257*i+rng.uniform(-.3,.3), .26*w*rng.uniform(.8,1.15)
        crown.spray(q*cos(a),.8*q*sin(a),h*(.36+.12*(i%2)),.27*w,.25*w,.4*h,ton[:-1]+str(int(ton[-1])+i%2),rng,n=6,close=True)
    crown.finish_crown(first)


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


# --- Ground ----------------------------------------------------------------------------------

def rutnät(name, x0, x1, d0, d1, lyft, mat, nx, nd):
    """Ground between two lines, each given as a number or as a function."""
    a0, a1 = (v if callable(v) else (lambda d,v=v: v) for v in (x0,x1))
    b0, b1 = (v if callable(v) else (lambda x,v=v: v) for v in (d0,d1))
    def p(i, j):
        t, x = j/nd, .5*(a0(0.)+a1(0.))
        for _ in range(3):
            d = b0(x)+(b1(x)-b0(x))*t
            x = a0(d)+(a1(d)-a0(d))*i/nx
        return xyz(x,d,mark(x,d)+(lyft(x,d) if callable(lyft) else lyft*skala(d)))
    return grid_mesh(name,nx,nd,p,mat)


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


vk, ök = (lambda d: kanal(d)-BREDD), (lambda d: kanal(d)+BREDD)         # the two sides of the canal
gränd = lambda x: 5.3-.1405*(x-1.8)                                     # the middle of Storgatan
STRAND = 5.6, 27.                                                       # the beach lies between these x


def badstrand(x, d):
    """How far the sand lies above the level ground: it slopes down into the lake."""
    t = d-norr(x)
    return .03-.15*max(0.,t)-.05*max(0.,t-3.4)


group('01  •  Mark')
rutnät('Road bed',-36.,vk,kaj,norr,0.,'Gatsten',70,44)
rutnät('Road bed',ök,36.,kaj,norr,0.,'Gatsten',66,34)
rutnät('Road bed',-36.,väst,-25.6,kaj,0.,'Gatsten',44,30)
rutnät('Continuous park',öst,36.,-33.4,kaj,0.,'Gräs',36,34)
grid_mesh('Continuous park',96,60,lambda i,j: (lambda x: (lambda d: xyz(x,d,äng(x,d)))(-72.+(söder(x)+1.+72.)*(j/60)**.9))(-36.+72.*i/96),'Gräs')
for x0,x1 in ((-36.,vk),(ök,36.)):
    n = 40 if x0 == -36. else 36
    rutnät('Hand-laid limestone paving',x0,x1,lambda x: kaj(x)+.26,lambda x: kaj(x)+1.3,.024,'Trottoar',n,2)
    rutnät('Road bed',x0,x1,lambda x: kaj(x)+1.3,lambda x: kaj(x)+2.3,.012,'Asfalt',n,2)
    rutnät('Hand-laid limestone paving',x0,x1,lambda x: kaj(x)+2.3,lambda x: kaj(x)+2.85,.024,'Trottoar',n,1)
    rutnät('Road bed',x0,x1,lambda x: gränd(x)-.5,lambda x: gränd(x)+.5,.012,'Asfalt',n,2)
rutnät('Continuous park',-6.9,lambda d: vk(d)-1.05,lambda x: kaj(x)+3.,lambda x: gränd(x)-.75,.036,'Gräs',22,14)
rutnät('Open forum',lambda d: ök(d)+.9,9.7,lambda x: kaj(x)+2.9,lambda x: gränd(x)+.9,.03,'Torgsten',16,12)
rutnät('Continuous park',7.4,27.,16.2,lambda x: norr(x)-2.7,.036,'Gräs',34,8)
rutnät('Shore',STRAND[0],STRAND[1],lambda x: norr(x)-1.5,lambda x: norr(x)+5.6,badstrand,'Sand',44,16)
for sida,bort in ((-1,bort_v),(1,bort_ö)):
    ds = [(27. if sida > 0 else 40.4)+(SLUT-(27. if sida > 0 else 40.4))*(j/34)**1.1 for j in range(35)]
    def p(i, j):
        d = ds[j]
        x = bort(d)+sida*(lens.reach(d)+3.-abs(bort(d)))*((i if sida > 0 else 20-i)/20)**1.4
        return xyz(x,d,mark(x,d)-(.9 if i == (0 if sida > 0 else 20) else .07)*skala(d))
    grid_mesh('Shore',20,34,p,'Fjärran äng')


# --- Water -----------------------------------------------------------------------------------

farkoster = []                              # boats under way as (x, d, bearing, length, strength of the wake)


def vatten():
    """The two lakes and the canal between them, with lanes of wind, wakes and the path of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .016
    for slot,value in (('Roughness',.1),('Metallic',.28),('Specular IOR Level',.4)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('174468')
    ramp.color_ramp.elements[1].color = color('2f6f97')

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
    mix.inputs[2].default_value = color('86b6d2')
    öppet = add('ShaderNodeMixRGB')             # wind ruffles the open lake: less sky in it, and a deeper blue
    link(känn('Öppet'),öppet.inputs[0])
    link(mix.outputs[0],öppet.inputs[1])
    öppet.inputs[2].default_value = color('1f5f9c')
    link(öppet.outputs[0],bs.inputs['Base Color'])
    for slot,near,far in (('Roughness',.1,.34),('Specular IOR Level',.4,.14),('Metallic',.28,.1)):
        band = add('ShaderNodeMapRange')
        band.inputs['To Min'].default_value, band.inputs['To Max'].default_value = near, far
        link(känn('Öppet'),band.inputs[0])
        link(band.outputs[0],bs.inputs[slot])
    delar = []                              # the sun sets on one side and rises on the other, each with a path of its own
    for label,share in (('Kväll',dict(evening=1.1,dusk=.14)),('Morgon',dict(dawn=.8))):
        node = räkna('MULTIPLY',känn(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        delar.append(node.outputs[0])
    link(räkna('MULTIPLY',räkna('ADD',*delar).outputs[0],korn((2.,2.,1.),.48,.66)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    vit, blandat = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    vit.inputs[0].default_value = color('f2fbfa')
    link(räkna('MULTIPLY',känn('Skum'),korn((5.2,5.2,1.),.2,.6)).outputs[0],blandat.inputs[0])
    link(bs.outputs[0],blandat.inputs[1])
    link(vit.outputs[0],blandat.inputs[2])
    link(blandat.outputs[0],tree.nodes['Material Output'].inputs['Surface'])

    def spegel(name, djup, nx, kanter, lugn):
        """One sheet of water: rows of depth, the edges at each of them and how far the waves are laid."""
        fält = {'Skum':[],'Vind':[],'Öppet':[],'Kväll':[],'Morgon':[]}
        def p(i, j):
            d = djup[j]
            lo, hi = kanter(d)
            x, k = lo+(hi-lo)*i/nx, skala(d)
            roll = .7*sin(.746*x+.681*d)+.4*cos(1.413*x-.841*d)
            skum = 0.
            for a,b,yaw,l,power in farkoster:
                if hypot(x-a,d-b) > 3.4*l+2.:
                    continue
                c, s = cos(radians(yaw)), sin(radians(yaw))
                back, side = -((x-a)*c+(d-b)*s)-.2*l, abs((d-b)*c-(x-a)*s)
                if back > -.6*l and side < 2.*l:
                    q = max(0.,back)
                    rim = exp(-((side-.13*l-.2*q)/(.07+.03*q))**2)*(back > 0. or side > .1*l)
                    skum = max(skum,power*(rim+.9*exp(-(side/(.1*l+.04*q))**2)*(back > 0.))*exp(-q/(1.8*l+1.)))
            borta, u = min(1.,max(0.,(d-14.)/60.)), x*lens.scale(d,nivå(d))
            fält['Skum'].append(min(1.,skum))
            fält['Öppet'].append(.85*mjuk((d-18.)/16.))
            fält['Vind'].append(max(0.,min(.5,(.05+.09*borta)*(.5+.5*sin(.42*d+.9*sin(.11*x+.4)+.07*x)*cos(.23*d-.05*x+1.)))))
            for label,sol in (('Kväll',sunset),('Morgon',sunrise)):
                fält[label].append(exp(-((u-sol)/(.7+.02*max(0.,100.-d)))**2)*min(1.,max(0.,(d-12.)/30.)))
            z = lugn*k*(.012*sin(.8*x+3.3*d+roll)+.008*cos(.947*x-5.2*d+.67*roll))+.02*fält['Skum'][-1]
            return xyz(x,d,nivå(d)+z)
        ob = grid_mesh(name,nx,len(djup)-1,p,'Fjord')
        for label,values in fält.items():
            ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)
    spegel('Munksjön',[-40.+.5*j for j in range(81)],96,lambda d: (väst(d)-.2 if d > -26.2 else -34.,öst(d)+.2 if d > -33.4 else 34.),.4)
    spegel('Hamnkanalen',[-2.4+.5*j for j in range(34)],8,lambda d: (kanal(d)-BREDD-.05,kanal(d)+BREDD+.05),.3)
    djup = [13.]
    while djup[-1] < SLUT:
        djup.append(min(SLUT,djup[-1]+.36+.0165*max(0.,djup[-1]-13.)))
    spegel('Vättern',djup,130,lambda d: (strand(max(d,13.6),-1)-.3,strand(max(d,13.6),1)+.3),1.)


# --- Sofiakyrkan -------------------------------------------------------------------------------

def spetsbåge(w, z0, z1, n=4):
    """The outline of a pointed opening."""
    a, zs = .5*w, z1-w*sin(pi/3)
    h = [(-a+w*cos(pi/3*i/n),zs+w*sin(pi/3*i/n)) for i in range(n+1)]
    return [(-a,z0),(a,z0)]+h+[(-u,v) for u,v in h[-2::-1]]


def båge(w, z0, z1, n=6):
    """The outline of a round-headed opening."""
    r = .5*w
    return [(-r,z0),(r,z0)]+[(r*cos(pi*i/n),z1-r+r*sin(pi*i/n)) for i in range(n+1)]


def skiva(g, x, d, z, r, mat, n=16):
    g.face([(x+r*cos(2*pi*i/n),d,z+r*sin(2*pi*i/n)) for i in range(n)],mat)


def spetsfönster(g, x, z0, z1, w, d=0., mat='Kyrkfönster', delar=1):
    """A pointed window in a frame of stone, with mullions and a small rose if it is wide."""
    g.face([(x+u,-d-.012,z) for u,z in spetsbåge(w+.11,z0-.05,z1+.08)],'List')
    g.face([(x+u,-d-.024,z) for u,z in spetsbåge(w,z0,z1)],mat)
    zs = z1-.72*w if delar > 1 else z1-.1
    for i in range(1,max(2,delar)):
        yta(g,x+(i/max(2,delar)-.5)*w+.008,-d-.034,.5*(z0+zs),.026,zs-z0,'List')
    if delar > 1:
        skiva(g,x,-d-.036,z1-.56*w,.25*w,'List',12)
        skiva(g,x,-d-.044,z1-.56*w,.17*w,mat,10)


def gavelspets(g, b, z0, h, djup, mat, d=0., kant='List'):
    """A steep gable of brick with a coping of stone."""
    g.prism([(-.5*b,z0),(.5*b,z0),(0.,z0+h)],d,djup,mat)
    for s in (-1,1):
        g.beam((s*.52*b,d+.5*djup,z0-.02),(0.,d+.5*djup,z0+h+.03),.07,djup+.06,kant)


def strävpelare(g, x, b, ut, h, mat='Kyrktegel'):
    """A buttress in two steps, each with a sloping cap of stone."""
    for z0,z1,u,v in ((-.2,.56*h,ut,.6*ut),(.56*h,h,.6*ut,.02)):
        g.box(x,-.5*u,.5*(z0+z1),b,u,z1-z0,mat)
        g.face([(x-.5*b-.02,-u-.03,z1-.02),(x+.5*b+.02,-u-.03,z1-.02),(x+.5*b+.02,-v,z1+.18),(x-.5*b-.02,-v,z1+.18)],'List')


def fial(f, x, d, z, h, r=.11, mat='Kyrktegel'):
    """A pinnacle: a slim shaft with a steep cap and a finial."""
    svarv(f,[(z,r),(z+.42*h,r)],mat,8,x,d,lock=False)
    svarv(f,[(z+.4*h,r),(z+.43*h,1.4*r),(z+.48*h,1.4*r),(z+h,.012)],'Spirkoppar',8,x,d)


def väggen(f, p, q):
    """A frame on the wall from p to q, for an outline that runs counterclockwise: its front looks outwards."""
    return f.child(.5*(p[0]+q[0]),.5*(p[1]+q[1]),0.,degrees(atan2(q[1]-p[1],q[0]-p[0])))


def kyrkan(x, d, turn=-22.):
    """Red brick with trims of pale stone: nave, aisles, transept and a choir of five sides. The tower in the west carries a needle of green-grey copper."""
    f = Frame('Sofiakyrkan',x,d,0.,turn)
    mur, skiffer, a = 'Kyrktegel', 'Skiffer', .74
    b, c, t = .78, 1.5, 1.98                    # half widths of the nave, of the nave with its aisles, and of the transept
    x0, x1, x2, x3 = -1.9, .5, 2.06, 2.86       # along the axis: tower, transept, choir, apse
    hs, ht, hn, hr = 1.74, 2.5, 3.36, 4.86      # eaves of the aisles, top of their roofs, eaves of the nave, ridge
    f.box(.5*(x0+x1),0.,.5*hs-.1,x1-x0,2*c,hs+.2,mur)
    for s in (-1,1):
        q = [(x0,s*(c+.1),hs-.05),(x1,s*(c+.1),hs-.05),(x1,s*(b-.02),ht),(x0,s*(b-.02),ht)]
        f.face(q if s < 0 else q[::-1],skiffer)
    f.box(.5*(x0+x2),0.,.5*(hs+hn),x2-x0,2*b,hn-hs,mur)
    f.box(.5*(x2+x3),0.,.5*hn-.1,x3-x2,2*b,hn+.2,mur)
    tak(f,x0,x3,-b,b,hn,[(0.,-.1),(hr-hn,b)],skiffer,(False,False),skiffer)
    n = f.child(0.,-c,0.)                       # the aisle
    for i in range(4):
        strävpelare(n,x0+.1+i*(x1-x0-.1)/3-(.06 if i == 3 else 0.),.17,.24,hs-.08)
        if i < 3:
            spetsfönster(n,x0+.1+(i+.5)*(x1-x0-.1)/3,.5,1.42,.32)
    n.box(.5*(x0+x1),-.03,hs-.08,x1-x0,.08,.09,'List')
    n = f.child(0.,-b,0.)                       # the clerestory
    for i in range(6):
        spetsfönster(n,x0+.3+i*.38,2.62,3.12,.18)
    n.box(.5*(x0+x1),-.03,hn-.08,x1-x0,.07,.08,'List')
    # The transept
    m, w = .5*(x1+x2), x2-x1
    f.box(m,0.,.5*hn-.1,w,2*t,hn+.2,mur)
    tak(f.child(m,0.,0.,90.),-t+.08,t-.08,-.5*w,.5*w,hn,[(0.,-.08),(hr-hn-.1,.5*w)],skiffer,(False,False),mur)
    g = f.child(m,-t,0.)
    gavelspets(g,w+.04,hn,hr-hn+.14,.16,mur)
    gavelspets(f.child(m,t,0.,180.),w+.04,hn,hr-hn+.14,.16,mur)
    spetsfönster(g,0.,1.12,2.96,.8,delar=3)
    skiva(g,0.,-.014,3.72,.27,'List')
    skiva(g,0.,-.026,3.72,.2,'Kyrkfönster')
    for i in range(3):
        g.beam((.19*cos(pi*i/3+.2),-.034,3.72+.19*sin(pi*i/3+.2)),(-.19*cos(pi*i/3+.2),-.034,3.72-.19*sin(pi*i/3+.2)),.022,.012,'List')
    for s in (-1,1):                            # blind arches beside the round window, buttresses with pinnacles at the corners
        g.face([(s*.4+u,-.014,z) for u,z in spetsbåge(.16,3.42,3.8)],'List')
        strävpelare(g,s*(.5*w-.07),.22,.3,2.8)
        fial(g,s*(.5*w-.06),.04,3.3,1.1,.1)
    g.box(0.,-.02,hn-.02,w-.3,.06,.07,'List')
    for r,k,mat in ((.62,.05,'Kvader ljus'),(.42,.06,'Ek')):       # the south door
        g.face([(u,-k,z) for u,z in spetsbåge(r,-.2,.98 if r > .5 else .8)],mat)
    platta(g,0.,-.22,.09,.9,.36,'Granit')
    g.face([(-.45,-.4,-.05),(.45,-.4,-.05),(.45,-.4,.09),(-.45,-.4,.09)],'Granit')
    q = f.child(x2,-.5*(t+b),0.,90.)
    spetsfönster(q,0.,.9,2.4,.34)
    q.box(0.,-.02,hn-.08,t-b,.06,.08,'List')
    # The choir
    r = b/cos(pi/8)
    kör = [(x2+.01,-b),(x3+r*sin(pi/8),-b),(x3+r*cos(pi/8),-r*sin(pi/8)),(x3+r*cos(pi/8),r*sin(pi/8)),(x3+r*sin(pi/8),b),(x3,b)]
    for i,(p,q) in enumerate(zip(kör,kör[1:])):
        if i:
            f.face([(*p,-.2),(*q,-.2),(*q,hn),(*p,hn)],mur)
        else:
            f.face([(x3,-b,-.2),(*q,-.2),(*q,hn),(x3,-b,hn)],mur)
        (u,v), (o,e) = ((x3+(s[0]-x3)*1.13 if s[0] > x3 else x3,s[1]*1.13) for s in (p,q))
        f.face([(u,v,hn-.07),(o,e,hn-.07),(x3,0.,hr)],skiffer)
        g = väggen(f,p,q)
        if i < 4 and syns(g,(0.,-1.,0.)):
            spetsfönster(g,-.12 if i == 0 else 0.,.86,2.76,.3)
            g.box(0.,-.02,hn-.1,hypot(q[0]-p[0],q[1]-p[1]),.06,.08,'List')
        if 0 < i < 5:
            strävpelare(f.child(p[0],p[1],0.,degrees(atan2(p[1],p[0]-x3))+90.),0.,.17,.24,2.9)
    svarv(f,[(hr-.22,.17),(hr+.42,.17)],'Spirkoppar',8,m,0.,lock=False)       # the turret on the crossing
    svarv(f,[(hr+.4,.17),(hr+.44,.24),(hr+.56,.17),(hr+1.7,.012)],'Spirkoppar',8,m,0.)
    # The tower
    T = f.child(x0-a,0.,0.)
    T.box(0.,0.,2.7,2*a,2*a,5.8,mur)
    T.box(0.,0.,.06,2*a+.14,2*a+.14,.52,'Granit')
    for u in (-a,a):
        for v in (-a,a):
            for z0,z1,k in ((-.2,2.2,.42),(2.2,4.,.34),(4.,5.5,.27)):
                T.box(u,v,.5*(z0+z1),k,k,z1-z0,mur)
                svarv(T,[(z1-.02,.76*k),(z1+.02,.76*k),(z1+.16,.44*k)],'List',4,u,v,lock=False)
            fial(T,u,v,5.5,1.5,.12)
    for z in (1.56,3.36,5.36):
        T.box(0.,0.,z,2*a+.09,2*a+.09,.08,'List')
    for turn_ in (0.,-90.,90.,180.):
        g = T.child(0.,0.,0.,turn_).child(0.,-a,0.)
        gavelspets(g,1.12,5.4,1.24,.16,mur,-.012)
        if not syns(g,(0.,-1.,0.)):
            continue
        spetsfönster(g,0.,.62,1.34,.3)
        for u in (-.24,.24):
            spetsfönster(g,u,1.86,3.1,.28)
            spetsfönster(g,u,3.68,5.08,.3,mat='Järn')
            for i in range(7):                  # louvres of the belfry
                yta(g,u,-.03,3.78+.15*i,.27,.045,'Plåt grå')
        for k,o,mat in ((.33,.03,'List'),(.27,.045,'Urtavla')):
            skiva(g,0.,-o,5.78,k,mat,20)
        for i in range(12):
            q = pi*i/6
            g.face([(r*cos(q+o),-.053,5.78+r*sin(q+o)) for r,o in ((.2,-.05),(.25,-.05),(.25,.05),(.2,.05))],'Svart')
        g.beam((0.,-.06,5.76),(-.1,-.06,5.9),.035,.012,'Svart')
        g.beam((0.,-.06,5.74),(.1,-.06,5.97),.025,.012,'Svart')
    topp = 11.15
    svarv(T,[(5.58,.77),(5.72,.725),(topp,.02)],'Spirkoppar',8)
    for i in range(8):                          # seams along the edges of the needle
        q = pi/8+pi*i/4
        T.tube((.725*cos(q),.725*sin(q),5.72),(.02*cos(q),.02*sin(q),topp),.022,'Koppar',.008,n=4)
    for z,k,o in ((6.95,.34,0.),(8.35,.22,45.)):        # small gabled lights in the needle
        r = .725*(topp-z)/(topp-5.72)*cos(pi/8)
        for i in range(4):
            g = T.child(0.,0.,0.,90.*i+o).child(0.,-r,0.)
            if syns(g,(0.,-1.,0.)):
                g.prism([(-.5*k,z-.3*k),(.5*k,z-.3*k),(.5*k,z+.6*k),(0.,z+1.6*k),(-.5*k,z+.6*k)],-.12*k/.34,.5*k,'Spirkoppar')
                yta(g,0.,-.12*k/.34-.012,z+.2*k,.5*k,.75*k,'Järn')
    T.lump(0.,0.,topp+.05,.06,.06,.07,'Guld',n=8)
    T.tube((0.,0.,topp),(0.,0.,topp+.5),.016,'Guld',n=4)
    T.beam((-.11,0.,topp+.34),(.11,0.,topp+.34),.026,.024,'Guld')
    f.light('Kyrkbelysning',(-4.2,-3.8,1.),150.,.3,'ffbd76',(x0-a,0.,4.6))
    f.light('Kyrkbelysning',(.3,-5.2,.8),70.,.3,'ffbd76',(1.2,-1.,2.4))
    f.light('Kyrkbelysning',(x0-a-2.2,-2.8,5.),120.,.25,'ffe0b4',(x0-a,0.,8.4))


kyrkplats = -3.05, 3.15
group('02  •  Sofiakyrkan')
kyrkan(*kyrkplats)


# --- Hovrättstorget: the court, the old town hall, Kristine kyrka ---------------------------------

def karm(g, x, z, w, h, rng, sten='Kvader ljus', varm=False, krön=None, ut=0.):
    """A tall window with a cross of white bars, in a surround of stone."""
    yta(g,x,-ut-.012,z,w+.12,h+.12,sten)
    yta(g,x,-ut-.024,z,w,h,ruta(rng,varm))
    yta(g,x+.008,-ut-.034,z,.026,h,'Vit')
    yta(g,x,-ut-.036,z+.14*h,w,.026,'Vit')
    if krön == 'spets':
        g.prism([(x-.5*w-.09,z+.5*h+.08),(x+.5*w+.09,z+.5*h+.08),(x,z+.5*h+.2)],-ut-.06,.06,sten)
    elif krön:
        g.box(x,-ut-.04,z+.5*h+.1,w+.18,.08,.05,sten)


def knutar(g, w, h, z0=.3, sten='Kvader ljus', steg=.2, b=.17):
    """Quoins on both corners of a front."""
    for s in (-1,1):
        for i in range(int((h-z0-.1)/steg)):
            k = b if i%2 else .62*b
            yta(g,s*(.5*w-.5*k),-.012,z0+(i+.5)*steg,k,.82*steg,sten)


def hovrätten(x, d):
    """Göta hovrätt: a palace of three storeys under a steep black roof in two falls."""
    rng = Random(41)
    f = plats('Göta hovrätt',x,d)
    w, l, h, puts, tk = 4.7, 2.3, 2.62, 'Puts halm', 'Plåt svart'
    f.box(0.,.5*l,.5*h-.1,w,l,h+.2,puts)
    f.box(0.,.5*l,.04,w+.08,l+.08,.48,'Granit')
    for g,b,k in ((f,w,9),(f.child(.5*w,.5*l,0.,90.),l,4)):
        knutar(g,b,h)
        for i in range(k):
            u = (i-(k-1)*.5)*(b-.34)/k
            mitt = k == 9 and i == 4
            if not mitt:
                karm(g,u,.68,.2,.36,rng)
            karm(g,u,1.42,.22,.48,rng,varm=True,krön='spets' if i%2 else 'platt')
            karm(g,u,2.12,.2,.34,rng)
        g.box(0.,-.03,1.02,b-.01,.07,.06,'Kvader ljus')
        g.box(0.,-.05,h-.05,b-.01,.13,.12,'Kvader ljus')
    f.box(0.,-.05,.48,.66,.12,1.,'Kvader ljus')                  # the portal, with a plain round shield above
    f.face([(u,-.125,z) for u,z in båge(.36,-.02,.8)],'Ek')
    f.prism([(-.42,.98),(.42,.98),(0.,1.18)],-.14,.12,'Kvader ljus')
    platta(f,0.,-.3,.1,.9,.4,'Granit')
    f.face([(-.45,-.5,-.05),(.45,-.5,-.05),(.45,-.5,.1),(-.45,-.5,.1)],'Granit')
    tak(f,-.5*w,.5*w,0.,l,h,[(0.,-.13),(.76,.46),(1.02,.46),(1.86,.5*l)],tk,(True,True))
    for g,b,k in ((f.child(0.,.46,0.),w-.92,8),(f.child(.5*w-.46,.5*l,0.,90.),l-.92,3)):
        for i in range(k):
            yta(g,(i-(k-1)*.5)*b/k,-.014,h+.89,.22,.15,rng.choice(('Ruta 2','Ruta 3','Ruta 1')))
    for i in range(5):
        m = stil(puts,puts,'List',tk)
        takkupa(f,(i-2)*.84,.06,h+.1,m,rng,.28,.28,.4)
    for u in (-.9,.9):
        skorsten(f,u,.5*l,h+1.66,.46,.34)
    for s in (-1,1):
        flagga(plats('Flaggstänger',x+s*1.55,d-1.),2.3,.78)
        f.light('Fasadljus',(s*1.5,-1.7,.5),44.,.25,'ffcf8e',(s*1.2,0.,1.9))


def rådhuset(x, d):
    """The old town hall: two white storeys, a hipped roof and a small turret with a clock."""
    rng = Random(42)
    f = plats('Gamla rådhuset',x,d)
    w, l, h, puts, tk = 2.1, 2.9, 1.86, 'Puts vit', 'Plåt svart'
    f.box(0.,.5*l,.5*h-.1,w,l,h+.2,puts)
    f.box(0.,.5*l,.04,w+.08,l+.08,.44,'Granit')
    for g,b,k in ((f,w,5),(f.child(.5*w,.5*l,0.,90.),l,6)):
        for i in range(k):
            u = (i-(k-1)*.5)*(b-.26)/k
            if k != 5 or i != 2:
                karm(g,u,.66,.19,.36,rng,'List grå')
            karm(g,u,1.38,.2,.44,rng,'List grå',True,'platt')
        for i in range(k+1):                    # flat pilasters between the bays
            yta(g,(i-.5*k)*(b-.26)/k*(1. if 0 < i < k else 1.04),-.01,1.38,.07,.76,'List grå')
        g.box(0.,-.03,1.,b-.01,.07,.06,'List grå')
        g.box(0.,-.05,h-.05,b-.01,.13,.11,'List grå')
    f.box(0.,-.03,.46,.5,.08,.92,'List grå')
    f.face([(u,-.075,z) for u,z in båge(.3,-.02,.76)],'Ek')
    r = .98
    tak(f.child(0.,.5*l,0.,90.),-.5*l,.5*l,-.5*w,.5*w,h,[(0.,-.12),(r,.5*w)],tk,(True,True))
    z = h+r-.24
    f.box(0.,.5*l,z+.3,.5,.5,.62,puts)
    for turn in (0.,90.):
        g = f.child(0.,.5*l,0.,turn).child(0.,-.25,0.)
        skiva(g,0.,-.014,z+.4,.17,'List grå')
        skiva(g,0.,-.026,z+.4,.13,'Urtavla')
        g.beam((0.,-.036,z+.39),(0.,-.036,z+.49),.016,.008,'Svart')
        g.beam((0.,-.036,z+.4),(.07,-.036,z+.4),.016,.008,'Svart')
    svarv(f,[(z+.6,.4),(z+.66,.4),(z+.82,.2),(z+.84,.16),(z+1.08,.16)],'Koppar',8,0.,.5*l,lock=False)
    svarv(f,[(z+1.07,.24),(z+1.2,.19),(z+1.5,.02)],'Koppar',8,0.,.5*l)
    f.tube((0.,.5*l,z+1.48),(0.,.5*l,z+1.8),.012,'Guld',n=4)
    f.light('Fasadljus',(-.9,-1.6,.5),30.,.25,'ffcf8e',(0.,0.,1.7))


def kristine(x, d):
    """Kristine kyrka: a plain white church, its tower with a hood and a lantern of copper in the west."""
    f = plats('Kristine kyrka',x,d)
    puts, tk = 'Puts vit', 'Plåt svart'
    l, b, h = 3.9, .95, 2.1
    f.box(.55+.5*l,0.,.5*h-.1,l,2*b,h+.2,puts)
    f.box(.55+.5*l,0.,.02,l+.08,2*b+.08,.4,'Granit')
    tak(f,.55,.55+l,-b,b,h,[(0.,-.1),(1.42,b)],tk,(False,True),puts)
    g = f.child(.55+.5*l,-b,0.)
    for i in range(5):
        u = (i-2)*.74
        for o,k,mat in ((.06,.012,'List grå'),(0.,.024,'Kyrkfönster')):
            g.face([(u+a,-k,z) for a,z in båge(.28+2*o,.68-o,1.6+o)],mat)
        yta(g,u+.008,-.034,1.1,.024,.84,'Vit')
        yta(g,u,-.036,1.12,.28,.022,'Vit')
    g.box(0.,-.04,h-.05,l-.01,.11,.1,'List grå')
    f.box(0.,0.,1.9,1.16,1.16,4.2,puts)
    for z in (1.6,2.9,3.96):
        f.box(0.,0.,z,1.26,1.26,.08,'List grå')
    for turn in (0.,90.,-90.):
        g = f.child(0.,0.,0.,turn).child(0.,-.58,0.)
        if not syns(g,(0.,-1.,0.)):
            continue
        for z0,z1,w,mat in ((.7,1.4,.3,'Kyrkfönster'),(1.9,2.6,.28,'Kyrkfönster')):
            g.face([(u,-.012,z) for u,z in båge(w+.1,z0-.05,z1+.05)],'List grå')
            g.face([(u,-.024,z) for u,z in båge(w,z0,z1)],mat)
        for s in (-.2,.2):
            g.face([(s+u,-.012,z) for u,z in båge(.24,3.06,3.52)],'List grå')
            g.face([(s+u,-.024,z) for u,z in båge(.18,3.1,3.49)],'Järn')
        skiva(g,0.,-.014,3.74,.15,'Urtavla',14)
    svarv(f,[(4.,.86),(4.06,.86),(4.3,.72),(4.56,.44),(4.62,.3)],'Koppar',8,lock=False)
    svarv(f,[(4.6,.26),(5.,.26)],puts,8,lock=False)
    for i in range(8):
        q = pi*i/4
        g = f.child(0.,0.,0.,degrees(q)).child(0.,-.26*cos(pi/8),0.)
        if syns(g,(0.,-1.,0.)):
            yta(g,0.,-.01,4.8,.1,.26,'Järn')
    svarv(f,[(4.98,.36),(5.04,.36),(5.2,.27),(5.42,.09),(5.9,.015)],'Koppar',8)
    f.tube((0.,0.,5.86),(0.,0.,6.16),.012,'Guld',n=4)
    f.light('Kyrkbelysning',(-.6,-3.,1.),46.,.25,'ffd9a8',(0.,0.,3.))


def hotellet(x, d):
    """Stora hotellet: a cream palace of three storeys by the harbour canal, its roof low behind a parapet."""
    rng = Random(43)
    f = plats('Stora hotellet',x,d)
    w, l, h, puts = 3.5, 2.2, 2.2, 'Puts gul'
    f.box(0.,.5*l,.5*h-.1,w,l,h+.2,puts)
    for g,b,k in ((f,w,8),(f.child(.5*w,.5*l,0.,90.),l,5)):
        for i in range(k):
            u = (i-(k-1)*.5)*(b-.2)/k
            for o,q,mat in ((.05,.012,'List'),(0.,.024,ruta(rng,True))):
                g.face([(u+a,-q,z) for a,z in båge(.22+2*o,.2-o,.68+o)],mat)
            karm(g,u,1.12,.2,.42,rng,'List',True,'platt')
            karm(g,u,1.76,.18,.32,rng,'List')
        for z,o,q in ((.82,.03,.07),(1.5,.02,.05),(h-.03,.06,.14)):
            g.box(0.,-o,z,b-.01,q,.07,'List')
    f.box(0.,.5*l,h+.08,w+.02,l+.02,.18,'List')
    tak(f,-.5*w+.12,.5*w-.12,.12,l-.12,h+.14,[(0.,0.),(.62,.5*l-.12)],'Plåt grå',(True,True))
    for u in (-.7,.7):
        skorsten(f,u,.5*l,h+.6,.34,.24)
    flagga(f.child(0.,.5*l,h+.7),1.1,.6,2.)


# --- Quays and bridges ---------------------------------------------------------------------------

def kantsten(f, line, a, b, mat, z=lambda x, d: 0.):
    """A coping along a line that runs with the land on its left, mitred at every bend. It reaches from a to b across."""
    rand = []
    for i,(x,d) in enumerate(line):
        (p,q), (u,e) = line[max(0,i-1)], line[min(len(line)-1,i+1)]
        l = hypot(u-p,e-q)
        rand.append([(x-(e-q)/l*o,d+(u-p)/l*o,z(x,d)+h) for o,h in ((a,-.045),(a,.085),(b,.085),(b,-.045))])
    for p,q in zip(rand,rand[1:]):
        for i in range(3):
            f.face([p[i],q[i],q[i+1],p[i+1]],mat)
    for p in (rand[0][::-1],rand[-1]):
        f.face(p,mat)


def kajer():
    """Walls of cut stone with a coping, and a light railing where people walk."""
    m, k, r = Frame('Kajmurar'), Frame('Quay coping'), Frame('Kajräcken')
    def mur(line, wall='Kvader grå', kant='Granit', räck=None, bredd=.32):
        # The outline runs with the land on its left
        for (x,d),(u,e) in zip(line,line[1:]):
            m.face([(x,d,VATTEN-.35),(u,e,VATTEN-.35),(u,e,.02),(x,d,.02)],wall)
            l = hypot(u-x,e-d)
            if räck and round(l/räck):
                q = r.child(.5*(x+u),.5*(d+e),.08,degrees(atan2(e-d,u-x)))
                räcke(q,l,0.,.27,.1,steg=räck)
        kantsten(k,line,-.05,bredd-.05,kant)
    xs = lambda a,b,n: [a+(b-a)*i/n for i in range(n+1)]
    mur([(x,kaj(x)) for x in xs(-8.72,vk(-2.2)-.02,8)],räck=.3)
    mur([(x,kaj(x)) for x in xs(ök(-2.2)+.02,11.75,8)],räck=.3)
    mur([(vk(d),d) for d in xs(-2.2,13.4,14)],räck=.4)
    mur([(ök(d),d) for d in xs(13.4,-2.2,14)],räck=.4)
    ds = [-25.6+25.*(i/64)**1.12 for i in range(65)]
    mur([(väst(d),d) for d in ds],'Kvader grå')
    ds = [-3.6-29.8*(1.-(1.-i/64)**1.12) for i in range(65)]
    mur([(öst(d),d) for d in ds],'Kvader ljus')
    for a,b,n in ((-34.,vk(13.4)-.1,40),(ök(13.4)+.1,STRAND[0],8)):        # the harbour quay only shows its edge
        kantsten(k,[(x,norr(x)) for x in xs(b,a,n)],-.06,.26,'Granit',lambda x,d: mark(x,min(d,norr(x))))


def klaffbron(d):
    """The small bascule bridge over the harbour canal, its leaf raised for a yacht on her way to Vättern."""
    f = Frame('Klaffbron',kanal(d),d,0.)
    w, l, a = 1.24, 2*BREDD+.16, radians(66.)
    c, s = cos(a), sin(a)
    P = lambda u,v: (-BREDD-.06+u*c-v*s,.1+u*s+v*c)             # along the leaf, and above its deck
    for o in (-.5*w,.5*w-.09):
        f.prism([P(-.3,-.24),P(l,-.1),P(l,.03),P(-.3,.03)],o,.09,'Blå')
    f.prism([P(-.2,-.09),P(l-.02,-.09),P(l-.02,0.),P(-.2,0.)],-.5*w+.09,w-.18,'Trä grått')
    f.prism([P(-.3,-.3),P(-.12,-.3),P(-.12,.0),P(-.3,.0)],-.5*w+.1,w-.2,'Betong')
    for o in (-.5*w+.045,.5*w-.045):            # its white railings
        for v,b in ((.36,.045),(.2,.026)):
            p, q = P(.06,v), P(l-.06,v)
            f.beam((p[0],o,p[1]),(q[0],o,q[1]),b,.035,'Vit')
        for i in range(8):
            u = .08+(l-.16)*i/7
            p, q = P(u,.02), P(u,.36)
            f.beam((p[0],o,p[1]),(q[0],o,q[1]),.03,.03,'Vit')
    for x in (-1,1):                            # the abutments, and the barriers in front of them
        f.box(x*(BREDD+.22),0.,-.3,.5,w+.36,.72,'Kvader ljus')
        g = f.child(x*(BREDD+.72),0.,.06)
        g.box(0.,.72,.14,.09,.09,.28,'Gul')
        for i in range(6):
            g.box(0.,.6-.22*i,.27,.045,.22,.05,('Röd','Gul')[i%2])
    g = f.child(BREDD+.44,-1.02,.06)            # the cabin of the keeper
    g.box(0.,0.,.4,.52,.52,.8,'Vit')
    for t in (0.,90.,-90.):
        q = g.child(0.,0.,0.,t).child(0.,-.26,0.)
        if syns(q,(0.,-1.,0.)):
            yta(q,0.,-.012,.55,.42,.32,'Ruta 3')
            for u in (-.075,.085):
                yta(q,u,-.022,.55,.022,.32,'Vit')
    svarv(g,[(.79,.46),(.83,.46),(1.12,.02)],'Koppar',4)
    f.light('Lykta',(BREDD+.44,-1.5,.7),16.,.1,'ffc27c')


def storgatsbron():
    d = gränd(kanal(5.))
    f = plats('Storgatsbron',kanal(d),d)
    f.box(0.,0.,-.12,2*BREDD+.6,1.24,.26,'Kvader ljus')
    platta(f,0.,0.,.018,2*BREDD+.12,1.,'Asfalt')
    for s in (-1,1):
        f.box(0.,s*.6,.34,2*BREDD+.5,.07,.05,'Granit')
        for i in range(9):
            f.box((i/8-.5)*(2*BREDD+.4),s*.6,.17,.07,.06,.32,'Kvader ljus')
        for u in (-1,1):
            f.box(u*(BREDD+.3),s*.6,.24,.2,.2,.6,'Kvader ljus')
            lyktstolpe(f.child(u*(BREDD+.3),s*.6,.54),.7,20. if s < 0 else 0.)


# --- The streets ---------------------------------------------------------------------------------

stilar = (stil('Puts halm','Kvader ljus','List','Taktegel'), stil('Tegel röd','Kvader grå','List','Koppar'), stil('Puts kräm','Kvader ljus','List grå','Taktegel'), stil('Tegel brun','Kvader grå','Puts kräm','Taktegel'),
          stil('Puts gul','Kvader ljus','List','Plåt svart'), stil('Tegel röd','Kvader ljus','List','Taktegel'), stil('Puts vit','Kvader grå','List grå','Plåt röd'), stil('Puts rosa','Kvader grå','List','Koppar'),
          stil('Puts ockra','Kvader ljus','List','Plåt svart'), stil('Puts grön','Kvader grå','List','Taktegel'))


def gavel(g, x, z, b, h, m, rng, sort='svängd', djup=1.):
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
    for (p,q),(u,v) in zip(mitt[1:],mitt[2:]+mitt[:1]):          # a moulding along the edge
        if hypot(u-p,v-q) > .02:
            g.beam((p,0.,q),(u,0.,v),.06,.2,m['lister'])
    g.box(x,-.03,z+.02,b+.1,.14,.07,m['lister'])
    for u in (-.22*b,.22*b) if b > 1.1 else (0.,):
        fönster(g,x+u,z+.34*h,.19,.34,rng,m,.05,fin=1)
    skiva(g,x,-.064,z+.68*h,.11,m['lister'],10)
    skiva(g,x,-.074,z+.68*h,.075,'Ruta 2',10)
    for s in (-1,1):
        g.face([(x+s*.9*a,.1,z+.18*h),(x+s*.9*a,djup,z+.18*h),(x,djup,z+.8*h),(x,.1,z+.8*h)][::s],m['tak'])


def rad_(namn, x, front, hus_, rng, sida=1):
    """Houses side by side along a street, from x to the right (or to the left)."""
    tyger = ('Röd','Vit','Marin','Grön','Beige','Orange')
    for w,l,n,s,sort,topp in hus_:
        u = x+sida*.5*w
        f = plats(namn,u,front(u))
        m = stilar[s]
        top = hus(f,w,l,n,m,rng,taktyp=sort,resning=rng.uniform(.88,1.06),skorstenar=rng.choice((1,1,2)),öst=True,kupor=None if not topp else 0,
                  markis=(-.42*w,.08*w,rng.choice(tyger)) if rng.random() < .6 else None)
        if topp:
            gavel(f,-.02*w,top,.42*w,1.12,m,rng,topp)
            if sort != 'sadel':
                for q in (-.36,.35):
                    takkupa(f,q*w,.06,top+.08,m,rng,spets=False)
        x += sida*w


def kvarteren():
    rng = Random(21)
    front = lambda x: kaj(x)+2.86
    rad_('Västra raden',-8.05,front,((2.9,2.7,3,5,'mansard','trappa'),(2.7,2.6,3,0,'mansard',None),(3.3,2.7,3,8,'brant',None),(2.5,2.6,2,9,'sadel',None),(3.4,2.8,4,1,'mansard','svängd'),(3.,2.6,3,2,'mansard',None),(3.3,2.6,3,3,'sadel',None),(3.2,2.6,3,4,'mansard',None),(3.4,2.6,4,6,'sadel',None)),rng,-1)
    rad_('Östra raden',12.9,front,((3.2,2.7,3,1,'mansard','svängd'),(2.8,2.6,4,2,'mansard',None),(3.5,2.7,3,5,'brant','trappa'),(2.8,2.6,3,4,'sadel',None),(3.3,2.6,4,0,'mansard',None),(3.2,2.6,3,3,'sadel',None),(3.4,2.6,3,8,'mansard',None)),rng)
    öster = ((2.6,2.2,2,4,'sadel',None),(3.,2.3,2,0,'sadel',None),(2.7,2.2,2,8,'mansard',None),(3.2,2.3,3,3,'sadel',None),(2.9,2.2,2,6,'sadel',None),(3.1,2.3,2,7,'mansard',None))
    rad_('Östra kvarteren',14.2,lambda x: gränd(x)+4.9,öster,rng)
    rad_('Östra kvarteren',13.6,lambda x: gränd(x)+8.9,öster[3:]+öster[:3],rng)
    bak = lambda x: gränd(x)+.95                # behind them, beyond Storgatan, small old houses
    for x,w,n,s in ((-9.2,2.6,1,6),(-12.2,2.8,2,0),(-15.4,2.6,1,5),(-18.6,3.,2,2),(-22.2,3.,2,3),(-26.,3.2,2,0),(14.6,2.6,1,2),(17.6,2.6,1,5),(20.6,2.8,2,0),(24.2,3.,2,3),(27.8,3.,2,4)):
        hus(plats('Småhusen',x,bak(x)),w,2.1,n,stilar[s],rng,gata=False,taktyp='sadel',resning=.8,hb=.78,fin=1)


def västerut():
    """More old houses and trees by the lake beyond the match factory."""
    rng = Random(22)
    for x,d,w,n,s in ((-21.4,25.6,2.6,2,0),(-24.6,26.2,2.8,2,5),(-27.8,24.4,3.,2,2),(-31.,25.2,3.,3,1),(-25.2,30.4,2.6,2,8),(-28.4,30.8,2.8,2,3),(-31.6,31.4,2.8,2,0),(-34.6,28.4,3.,2,5),(-30.,36.,2.6,2,4),(-33.4,36.8,2.8,2,2),(-27.9,19.8,2.8,2,8),(-31.2,20.4,3.,2,0)):
        hus(plats('Husen i väster',x,d),w,1.9,n,stilar[s],rng,gata=False,taktyp='sadel',resning=.75,hb=.74,hv=.56,fin=1)
    for x,d in ((-23.,24.2),(-26.4,23.),(-29.6,23.6),(-26.9,28.8),(-30.2,29.2),(-23.4,29.4),(-33.,34.2),(-28.4,34.4),(-32.6,23.6),(-29.6,18.6)):
        träd(Frame('Trädstammar',x,d,mark(x,d),rng.uniform(0.,360.)),rng.uniform(1.8,2.3),rng.uniform(.66,.84),rng,9)


# --- The match factory -----------------------------------------------------------------------------

vit_list = stil('Vit','Vit','Vit','Taktegel')


def trähus(f, w, l, n, vägg, rng, *, tk='Taktegel', hv=.54, r=.72, skorstenar=1, port=0):
    """A long house of boards under a tiled roof, its corners and windows white."""
    h = n*hv+.18
    f.box(0.,.5*l,.5*h-.1,w,l,h+.2,vägg)
    f.box(0.,.5*l,-.06,w+.06,l+.06,.3,'Granit')
    for g,b in ((f,w),(f.child(.5*w,.5*l,0.,90.),l)):
        k = max(1,round(b/.46))
        for i in range(k):
            u = (i-(k-1)*.5)*(b-.14)/k
            for j in range(n):
                if g is f and i == port and j == 0:
                    yta(g,u,-.012,.3,.3,.52,'Vit')
                    yta(g,u,-.024,.28,.2,.44,'Grön')
                else:
                    fönster(g,u,.42+j*hv,.18,.28,rng,vit_list,fin=1)
        for s in (-1,1):
            g.box(s*(.5*b-.03),-.012,.5*h+.04,.075,.03,h-.1,'Vit')
        g.box(0.,-.02,h-.03,b-.01,.06,.07,'Vit')
    tak(f,-.5*w,.5*w,0.,l,h,[(0.,-.14),(r,.5*l)],tk,(False,False),vägg)
    for i in range(skorstenar):
        skorsten(f,(.32 if i else -.24)*w,.56*l,h+.52*r,.62*r,.18)
    return h


def fabrik(f, w, l, n, vägg, rng, *, hv=.78, takt=.6, tk='Taktegel', r=.85, valm=(False,False), rand='Tegel gult'):
    """A factory of brick: pilasters, tall windows with small panes below flat arches, a corbelled cornice."""
    h = n*hv+.22
    f.box(0.,.5*l,.5*h-.1,w,l,h+.2,vägg)
    f.box(0.,.5*l,-.04,w+.08,l+.08,.36,'Granit')
    for g,b in ((f,w),(f.child(.5*w,.5*l,0.,90.),l)):
        k = max(1,round(b/takt))
        steg = (b-.12)/k
        for i in range(k):
            u = (i-(k-1)*.5)*steg
            for j in range(n):
                z, q, e = .2+j*hv, .56*steg, .56*hv
                g.face([(u-.5*q-.04,-.012,z-.03),(u+.5*q+.04,-.012,z-.03),(u+.5*q+.04,-.012,z+e),(u,-.012,z+e+.11),(u-.5*q-.04,-.012,z+e)],rand)
                g.face([(u-.5*q,-.024,z),(u+.5*q,-.024,z),(u+.5*q,-.024,z+e-.02),(u,-.024,z+e+.05),(u-.5*q,-.024,z+e-.02)],ruta(rng,True))
                for v in (-.15,.17):
                    yta(g,u+v*q,-.034,z+.5*e,.02,e,'Vit')
                for v in (.36,.7):
                    yta(g,u,-.036,z+v*e,q,.02,'Vit')
        for i in range(k+1):
            g.box((i-.5*k)*steg*(1. if 0 < i < k else .985),-.02,.5*h+.06,.1,.07,h-.12,vägg)
        for j in range(1,n):
            g.box(0.,-.01,j*hv+.06,b-.01,.05,.05,rand)
        g.box(0.,-.05,h-.05,b-.01,.13,.12,vägg)
    tak(f,-.5*w,.5*w,0.,l,h,[(0.,-.14),(r,.5*l)],tk,valm,vägg)
    return h


def tändsticksområdet():
    """Low houses of wood and brick round a cobbled yard, red, yellow and white, where the safety match was made."""
    rng = Random(51)
    for x,d in ((-9.4,16.6),(-12.8,17.),(-16.,17.4)):
        lyktstolpe(Frame('Lyktor',x,d,mark(x,d)),1.1,22.)
    f = lambda x,d,t: Frame('Tändsticksområdet',x,d,mark(x,d),t)
    trähus(f(-9.2,18.1,-14.),3.1,1.4,2,'Panel gul',rng,port=3)
    trähus(f(-12.9,18.9,-8.),3.2,1.4,2,'Panel vit',rng,port=2,skorstenar=2)
    trähus(f(-16.6,19.4,-4.),2.9,1.4,1,'Falurött',rng,port=1)
    trähus(f(-7.9,15.3,-62.),2.6,1.2,1,'Falurött',rng,port=2)
    trähus(f(-18.1,15.8,-86.),2.8,1.3,2,'Falurött',rng,port=1)
    fabrik(f(-20.9,20.4,-10.),3.6,1.7,3,'Tegel röd',rng,hv=.6,takt=.5,r=.6)
    trähus(f(-24.6,19.2,-6.),2.6,1.4,2,'Panel gul',rng)
    g = f(-19.,23.4,0.)
    svarv(g,[(-.1,.3),(2.5,.17),(2.52,.22),(2.66,.22),(2.66,.12)],'Skorstenstegel',12)


# --- The paper mill and Spira ---------------------------------------------------------------------------

def sågtak(f, w, l, n, h, vägg, rng, r=.74):
    """A low hall under a sawtooth roof, the glass of every tooth turned to the east."""
    t = w/n
    f.box(0.,.5*l,.5*h-.1,w,l,h+.2,vägg)
    f.box(0.,.5*l,-.04,w+.08,l+.08,.36,'Granit')
    for i in range(n):
        a = (i/n-.5)*w
        b = a+t-.02
        for s,d in ((1,-.012),(-1,l+.012)):
            f.face([(a,d,h-.02),(b,d,h-.02),(b,d,h+r)][::s],vägg)
        f.beam((a,-.03,h+.0),(b,-.03,h+r+.02),.07,.1,'List')
        f.face([(a,-.06,h+.03),(b,-.06,h+r+.03),(b,l+.05,h+r+.03),(a,l+.05,h+.03)],'Plåt grå')
        g = f.child(b,.5*l,0.,90.)
        yta(g,0.,-.012,h+.5*r+.02,l-.06,r-.06,'Vit')
        m = round(l/.42)
        for j in range(m):
            yta(g,(j-(m-1)*.5)*(l-.16)/m,-.024,h+.5*r+.03,(l-.16)/m-.05,r-.2,ruta(rng,True))
        u = a+.5*t                              # below each tooth a wide window in three lights
        yta(f,u,-.012,.56*h,.72*t,.62*h,'Tegel gult')
        for j in range(3):
            yta(f,u+(j-1)*.225*t,-.024,.55*h,.2*t,.52*h,ruta(rng,True))
            yta(f,u+(j-1)*.225*t,-.034,.61*h,.2*t,.02,'Vit')
    g = f.child(.5*w,.5*l,0.,90.)
    for j in range(5):
        u = (j-2)*(l-.3)/5
        yta(g,u,-.012,.56*h,.46,.62*h,'Tegel gult')
        yta(g,u,-.024,.55*h,.38,.52*h,ruta(rng,True))
        yta(g,u+.01,-.034,.55*h,.022,.52*h,'Vit')
        yta(g,u,-.036,.63*h,.38,.022,'Vit')


def pappersbruket():
    """The old paper mill on the west shore: brick halls, a stair tower and a tall round chimney."""
    rng = Random(61)
    f = lambda x,d,t=-6.: Frame('Pappersbruket',x,d,0.,t)
    for x,d,z in ((-10.6,-13.2,.7),(-14.4,-13.4,.7),(-19.6,-12.6,.7),(-10.,-20.4,.6)):
        f(x,d).light('Bruksljus',(0.,0.,z),34.,.25,'ffbf7a',(0.,2.,1.8))
    h = fabrik(f(-12.3,-11.6),6.4,3.1,4,'Brukstegel',rng,hv=.72,takt=.64)
    fabrik(f(-19.6,-10.4),6.8,3.4,3,'Brukstegel',rng,hv=.74,takt=.68,tk='Plåt svart',r=.8)
    fabrik(f(-27.,-9.8),7.,3.,2,'Tegel brun',rng,hv=.78,takt=.7)
    g = f(-15.9,-11.7)                           # the stair tower between them
    g.box(0.,.6,1.9,1.1,1.3,4.,'Brukstegel')
    for j in range(5):
        yta(g,0.,-.062,.7+.68*j,.34,.42,'Tegel gult')
        yta(g,0.,-.074,.69+.68*j,.25,.34,ruta(rng,True))
        yta(g,.008,-.084,.69+.68*j,.022,.34,'Vit')
    svarv(g,[(3.88,.92),(3.98,.92),(4.9,.02)],'Koppar',4,0.,.6)
    sågtak(f(-12.2,-19.),9.8,3.3,7,1.42,'Brukstegel',rng)
    g = f(-7.75,-8.6)
    g.box(0.,0.,.5,.98,.98,1.2,'Brukstegel')
    g.box(0.,0.,1.1,1.08,1.08,.1,'List')
    svarv(g,[(1.1,.4),(6.7,.235)],'Skorstenstegel',16)
    svarv(g,[(6.2,.262),(6.28,.29),(6.4,.262)],'List',16,lock=False)
    svarv(g,[(6.66,.24),(6.76,.31),(6.94,.31),(6.95,.2)],'Skorstenstegel',16)
    g = f(-20.4,-17.8)                           # rolls of paper and pallets in the yard
    for i in range(5):
        for j in range(5-i):
            for k in range(2):
                g.tube((-1.4+.5*(j+.5*i),.5*k,.24+.42*i),(-1.4+.5*(j+.5*i),.5*k+.46,.24+.42*i),.23,'Vit' if (i+j)%3 else 'Beige',n=10)
    for i,(x,d,a) in enumerate(((-24.4,-16.2,8.),(-18.4,-14.4,-6.),(-26.8,-15.,170.))):
        lastbil(Frame('Trafik',x,d,.0,a),2.3,('Blå','Röd','Grön')[i])
    return h


def lastbil(f, l, lack):
    """A lorry, its nose towards +x."""
    f.box(-.12*l,0.,.24*l,.74*l,.26*l,.26*l,'Vit')
    f.box(-.12*l,0.,.13*l,.76*l,.27*l,.05*l,lack)
    f.box(.38*l,0.,.18*l,.2*l,.25*l,.24*l,lack)
    f.box(.44*l,0.,.24*l,.09*l,.255*l,.09*l,'Bilglas')
    for u in (-.38,-.26,.34):
        for s in (-1,1):
            f.tube((u*l,s*.09*l,.06*l),(u*l,s*.14*l,.06*l),.06*l,'Gummi',n=9)


def spira(x, d, turn=-9.):
    """Spira, the house of music and theatre: glass in upright strips from clear to amber, below a thin and wide roof."""
    rng = Random(62)
    f = Frame('Spira',x,d,0.,turn)
    w, l, h = 9., 3.5, 1.95
    f.box(0.,.5*l,.02,w+1.2,l+1.5,.16,'Trottoar')
    f.box(0.,.5*l+.02,.5*h,w-.1,l-.1,h,'Granit mörk')
    glas = ('Glas klart',)*5+('Glas gult',)*4+('Glas bärnsten',)*3+('Glas orange',)*2
    for g,b in ((f,w),(f.child(.5*w,.5*l,0.,90.),l)):
        n = round(b/.15)
        for i in range(n):
            u = (i-(n-1)*.5)*b/n
            z0 = .12 if rng.random() < .8 else .55
            yta(g,u,-.02-.018*(i%2),.5*(z0+h),b/n-.018,h-z0-.06,rng.choice(glas))
        for z in (.72,1.34):
            g.box(0.,-.06,z,b,.03,.025,'Stål')
        for i in range(round(b/1.1)+1):
            g.tube(((i/round(b/1.1)-.5)*(b+.5),-.42,.08),((i/round(b/1.1)-.5)*(b+.5),-.42,h+.06),.028,'Stål',n=6)
    f.box(0.,.5*l,h+.1,w+1.1,l+1.1,.13,'Vit')
    f.box(1.6,.5*l+.25,h+.72,3.4,2.1,1.2,'Plåt grå')            # the stage tower
    g = f.child(1.6,.5*l-.8,0.)
    for i in range(22):
        yta(g,(i-10.5)*.15,-.012,h+.72,.11,1.06,rng.choice(('Glas klart','Glas klart','Glas gult','Glas bärnsten')))
    f.box(1.6,.5*l+.25,h+1.36,3.56,2.26,.09,'Vit')
    f.light('Spira',(-2.,-1.2,.9),46.,.3,'ffc06a')
    f.light('Spira',(3.,-1.2,.9),46.,.3,'ffc06a')


# --- Kålgården ------------------------------------------------------------------------------------------

def punkthus(f, w, l, n, vägg, rng, *, indrag=True):
    """A modern block near the water: big windows, deep balconies behind glass, a top floor that is set back."""
    hv = .62
    h = n*hv+.14
    f.box(0.,.5*l,.5*h-.1,w,l,h+.2,vägg)
    for g,b,front in ((f,w,True),(f.child(.5*w,.5*l,0.,90.),l,False)):
        k = max(2,round(b/.68))
        for j in range(n):
            for i in range(k):
                u, z = (i-(k-1)*.5)*(b-.16)/k, .4+j*hv
                balk = front and i in (0,k-1) or not front and i == k//2
                a, e = (.46,.46) if balk else (.3,.36)
                yta(g,u,-.012,z-(.03 if balk else 0.),a+.07,e+.07,'Plåt grå')
                yta(g,u,-.024,z-(.03 if balk else 0.),a,e,ruta(rng,balk))
                yta(g,u+.05,-.034,z-(.03 if balk else 0.),.022,e,'Plåt grå')
                if balk and j:
                    t, y = .74, .4
                    g.box(u,-.5*y,z-.31,t,y,.05,'Betong')
                    yta(g,u,-y-.004,z-.13,t,.28,'Balkongglas')
                    g.box(u,-y,z+.02,t+.02,.03,.025,'Stål')
                    for s in (-1,1):
                        q = g.child(u+s*.5*t,-.5*y,0.,90.*s)
                        yta(q,0.,0.,z-.13,y,.28,'Balkongglas')
                    if rng.random() < .5:
                        g.lump(u+rng.uniform(-.24,.24),-y+.09,z+.03,.1,.07,.09,rng.choice(('Gräs mörk','Gräs ljus','Röd','Rosa')),rng,n=6)
    f.box(0.,.5*l,h+.03,w+.12,l+.12,.12,'Vit')
    if indrag:
        a, b, e = .66*w, .6*l, .56
        f.box(-.06*w,.56*l,h+.09+.5*e,a,b,e,'Plåt grå')
        for i in range(4):
            yta(f.child(-.06*w,.56*l-.5*b,0.),(i-1.5)*.22*a,-.012,h+.36,.18*a,.34,ruta(rng,True))
        f.box(-.06*w,.56*l,h+.11+e,a+.3,b+.3,.07,'Vit')
        for i in range(3):
            f.lump((.3-.24*i)*w,.14*l,h+.17,.14,.12,.12,rng.choice(('Gräs mörk','Gräs ljus')),rng,n=6)
    return h


def kålgården():
    rng = Random(71)
    for x,d,w,l,n,vägg in ((14.6,-8.4,3.2,2.3,4,'Puts vit'),(19.4,-7.6,3.4,2.3,5,'Tegel gult'),(24.6,-7.,3.2,2.3,4,'Puts vit'),(14.2,-15.2,3.,2.3,5,'Puts ockra'),(18.9,-14.6,3.2,2.3,4,'Puts vit'),(23.6,-14.,3.4,2.3,5,'Puts kräm'),
                           (14.9,-22.6,3.2,2.3,4,'Puts kräm'),(19.6,-21.8,3.,2.3,5,'Tegel brun'),(24.2,-21.4,3.2,2.3,4,'Puts vit'),(17.4,-29.6,3.2,2.2,3,'Puts vit'),(22.4,-29.,3.2,2.2,4,'Tegel gult')):
        punkthus(Frame('Kålgården',x,d,0.,-12.),w,l,n,vägg,rng)


# --- Munksjön -----------------------------------------------------------------------------------------

def båt(name, x, d, turn):
    """A frame on the water. A boat looks towards its +x."""
    return Frame(name,x,d,nivå(d),turn)


def eka(f, l, b, lack, inne='Trä ljust', h=.15):
    """An open rowing boat with two thwarts, her bow towards +x."""
    last = None
    for u,w,k in ((-.5,.62,1.06),(-.36,.86,1.),(-.1,1.,.94),(.16,.9,.98),(.36,.54,1.12),(.5,.04,1.34)):
        r, t = .5*b*w, h*k
        ring = [(u*l,-.55*r,-.1),(u*l,-r,t),(u*l,-.84*r,t),(u*l,-.6*r,.045),(u*l,.6*r,.045),(u*l,.84*r,t),(u*l,r,t),(u*l,.55*r,-.1)]
        if last:
            for i,mat in enumerate((lack,'Vit',inne,inne,inne,'Vit',lack)):
                f.face([last[i],ring[i],ring[i+1],last[i+1]],mat)
        else:
            f.face([ring[0],ring[1],ring[6],ring[7]],lack)
            f.face([(p+.02,q,z) for p,q,z in ring[2:6]],inne)
        last = ring
    for u in (-.27,.05):
        f.box(u*l,0.,.72*h,.09,.74*b,.022,'Trä')


def roddare(f, rng, tyg=None, h=.38, lut=.06):
    """Somebody who sits in a boat, looks towards +x and holds an oar."""
    tyg = tyg or rng.choice(('Vit','Blå','Röd','Gul','Ljusblå','Grön','Rosa','Orange','Turkos'))
    hud = rng.choice(('Hud','Hud','Mörk hud'))
    for s in (-1,1):
        f.tube((0.,s*.05*h,.06*h),(.4*h,s*.06*h,.08*h),.05*h,rng.choice(('Marin','Beige','Hud')),.04*h,n=4)
        f.tube((-lut,s*.12*h,.35*h),(.27*h,s*.06*h,.26*h),.032*h,hud,n=4)
    f.tube((0.,0.,.02*h),(-lut,0.,.4*h),.1*h,tyg,.125*h,n=6)
    f.lump(-lut,0.,.5*h,.065*h,.065*h,.085*h,hud,n=6)
    f.tube((-lut-.01*h,0.,.52*h),(-lut-.01*h,0.,.6*h),.076*h,rng.choice(('Hår','Ljust hår','Ljust hår','Röd','Vit')),.045*h,n=5)


def roddbåt(x, d, turn, lack, rng, antal=2, l=1.4):
    f = båt('Roddbåtar',x,d,turn)
    eka(f,l,.4*l,lack)
    if not antal:
        for s in (-1,1):
            f.tube((-.3*l,s*.08*l,.16),(.3*l,s*.1*l,.165),.012,'Trä',n=4)
        return
    g = f.child(.05*l,0.,.13,180.)              # the one who rows looks back
    roddare(g,rng)
    for s in (-1,1):
        f.tube((-.06*l,s*.05*l,.26),(-.2*l,s*.6*l,.05),.012,'Trä ljust',n=4)
        f.box(-.215*l,s*.66*l,.035,.07,.17,.014,'Vit')
    if antal > 1:
        roddare(f.child(-.3*l,0.,.13),rng)


def åtta(x, d, turn, rng, l=4.8):
    """A rowing eight with her cox, the blades just clear of the water."""
    f = båt('Åttan',x,d,turn)
    skrov(f,l,.22,'Vit','Gul',.18,False,'Trä grått')
    for i in range(8):
        u, s = (i-3.5)*.385, 1 if i%2 else -1
        roddare(f.child(u,0.,.05,180.),rng,'Röd' if i%4 < 2 else 'Vit',.4,.1)
        f.tube((u-.12,-s*.05,.16),(u-.05,s*1.06,.05),.013,'Vit',n=4)
        f.box(u-.045,s*1.16,.05,.09,.24,.016,'Röd')
    roddare(f.child(-.4*l,0.,.05),rng,'Marin',.38,.02)
    farkoster.append((x,d,turn,l,.3))


def badare(x, d, turn, rng):
    """Somebody who swims."""
    f = båt('Badare',x,d,turn)
    f.lump(.0,0.,.05,.04,.04,.05,'Hud',n=7)
    f.lump(-.01,0.,.075,.042,.042,.035,rng.choice(('Hår','Ljust hår','Röd','Gul','Vit')),n=7)
    f.lump(-.14,0.,.0,.11,.055,.035,'Hud',n=7)
    for s in (-1,1):
        f.tube((-.05,s*.05,.01),(.09,s*.15,.02),.018,'Hud',n=4)
    farkoster.append((x,d,turn,.42,.32))


def svan(x, d, turn, k=1., unge=False):
    f = båt('Svanar',x,d,turn)
    t = 'Dun' if unge else 'Svan'
    f.lump(0.,0.,.06*k,.21*k,.105*k,.095*k,t,n=9,bands=4)
    f.lump(-.2*k,0.,.12*k,.09*k,.06*k,.04*k,t,n=7)
    for s in (-1,1):
        f.lump(-.04*k,s*.055*k,.115*k,.16*k,.05*k,.07*k,t,n=7)
    hals = [(.14*k,0.,.08*k),(.215*k,0.,.17*k),(.2*k,0.,.29*k),(.16*k,0.,.37*k),(.2*k,0.,.43*k)]
    for p,q in zip(hals,hals[1:]):
        f.tube(p,q,.03*k,t,.026*k,n=6)
    f.lump(.215*k,0.,.43*k,.05*k,.034*k,.034*k,t,n=6)
    f.tube((.25*k,0.,.425*k),(.33*k,0.,.405*k),.018*k,'Svart' if unge else 'Orange',.008*k,n=5)


def näckrosor(f, x, d, a, b, n, rng):
    """Water lilies, one in six in flower."""
    for i in range(n):
        r, t = sqrt((i+.5)/n), 2.4*i
        u, v = x+a*r*cos(t)+rng.uniform(-.06,.06), d+b*r*sin(t)+rng.uniform(-.06,.06)
        k, g, z = rng.uniform(.09,.16), rng.uniform(0.,2*pi), VATTEN+.022+.006*(i%3)
        if u > öst(d)-.3 or v < söder(u)+.15:
            continue
        f.face([(u,v,z)]+[(u+k*cos(g+.3+.63*j),v+k*sin(g+.3+.63*j),z) for j in range(10)],'Näckros %d'%(i%2))
        if i%6 == 2:
            svarv(f,[(z+.004,.03),(z+.05,.075),(z+.07,.05)],rng.choice(('Vit','Vit','Rosa')),7,u,v)
            svarv(f,[(z+.06,.03),(z+.085,.02)],'Gul',6,u,v)


def vass(b, x, d, n, spridning, rng, h=.72):
    """Reeds in the shallow water, some of them with a brown head."""
    for i in range(n):
        u, v = x+rng.gauss(0.,spridning), d+rng.gauss(0.,.42*spridning)
        z = max(VATTEN,äng(u,v) if v < söder(u)+.5 else VATTEN)-.06
        k, a = h*rng.uniform(.6,1.15), rng.uniform(0.,pi)
        p, q = .02*cos(a), .02*sin(a)
        s, t = rng.uniform(-.06,.2)*k, rng.uniform(-.08,.08)*k
        b.face([(u-p,v-q,z),(u+p,v+q,z),(u+.55*s+p,v+.4*t+q,z+.6*k),(u+.55*s-p,v+.4*t-q,z+.6*k)],'Vass %d'%rng.choice((0,0,1,1,2)))
        b.face([(u+.55*s-p,v+.4*t-q,z+.6*k),(u+.55*s+p,v+.4*t+q,z+.6*k),(u+s,v+t,z+k)],'Vass %d'%rng.choice((0,1,1,2)))
        if i%9 == 4:
            for o in (0.,.5*pi):
                p, q = .024*cos(o), .024*sin(o)
                b.face([(u-p,v-q,z+.82*k),(u+p,v+q,z+.82*k),(u+p,v+q,z+1.08*k),(u-p,v-q,z+1.08*k)],'Ek')


def badbryggan(x, d, turn):
    """The bathing jetty: planks on piles, a wide deck at its head with ladders and people in the sun."""
    rng = Random(81)
    f = Frame('Badbryggan',x,d,VATTEN,turn)
    l, w, z = 6.4, 1., .44                      # the walk along x, then the deck across it
    a, b = 2.5, 4.6
    def plankor(x0, x1, q, bredd):
        n = round((x1-x0)/.17)
        for i in range(n):
            f.box(x0+(i+.5)*(x1-x0)/n,q,z,.82*(x1-x0)/n,bredd,.05,('Trä ljust','Trä ljust','Trä grått')[i*7%3])
    plankor(-1.2,l,0.,w)
    plankor(l+.02,l+a,.4,b)
    for s in (-1,1):                            # bearers and piles
        f.box(.5*(l-1.2),s*.36*w,z-.08,l+1.2,.09,.1,'Trä')
        for i in range(5):
            f.tube((.4+1.45*i,s*.42*w,-.9),(.4+1.45*i,s*.42*w,z-.03),.055,'Trä',n=7)
    for q in (-1.7,.4,2.5):
        f.box(l+.5*a+.01,q,z-.08,a-.1,.09,.1,'Trä')
        for p in (l+.2,l+a-.15):
            f.tube((p,q,-.9),(p,q,z+(.34 if q != .4 else -.03)),.06,'Trä',n=7)
    for p,q,t in ((l+a+.02,1.3,90.),(l+1.2,.4+.5*b+.02,180.)):      # ladders of steel
        g = f.child(p,q,0.,t)
        for s in (-1,1):
            g.tube((s*.13,-.03,-.4),(s*.13,-.03,z+.3),.016,'Stål',n=5)
            g.tube((s*.13,-.03,z+.3),(s*.13,.2,z+.3),.016,'Stål',n=5)
            g.tube((s*.13,.2,z+.3),(s*.13,.2,z),.016,'Stål',n=5)
        for i in range(4):
            g.box(0.,-.03,-.1+.14*i,.26,.03,.02,'Stål')
    g = f.child(l+a,-.9,z)                       # the springboard
    g.box(-.1,0.,.16,.12,.4,.3,'Stål')
    g.box(.42,0.,.33,1.5,.3,.045,'Vit')
    g.box(1.1,0.,.36,.14,.302,.012,'Blå')
    g = f.child(.7*l,-.44*w,z+.02)               # a lifebuoy on its post
    g.tube((0.,0.,0.),(0.,0.,.62),.022,'Vit',n=5)
    for i in range(12):
        p, q = 2*pi*i/12, 2*pi*(i+1)/12
        g.beam((.14*cos(p),-.05,.46+.14*sin(p)),(.14*cos(q),-.05,.46+.14*sin(q)),.05,.045,'Röd' if i%3 == 0 else 'Vit')
    for p,q,t in ((l+.55,2.2,-6.),(l+1.05,2.24,4.),(l+.6,1.2,172.),(l+1.75,-1.35,96.),(l+.4,-1.5,-84.),(l+1.6,2.2,2.),(l+.62,.1,176.),(l+1.35,.05,-8.)):
        liggande(f.child(p,q,z+.03,t),rng)
    for p,q,t in ((l+a-.02,.2,90.),(l+a-.02,.62,96.),(2.6,.5*w-.03,180.),(3.05,.5*w-.03,176.),(l+1.7,.4-.5*b+.03,0.),(l+1.3,.4-.5*b+.03,-6.),(l+a-.02,1.95,88.),(4.6,-.5*w+.03,4.),(5.05,-.5*w+.03,-5.)):
        sittande(f.child(p,q,z+.03,t),rng)
    for p,q,t in ((l+1.5,.9,30.),(l+1.9,1.9,200.),(1.4,.1,80.),(1.75,-.16,95.),(l-.6,.05,260.),(l+.3,-.3,40.),(l+1.95,-.35,120.),(3.6,.2,270.),(3.75,-.1,265.),(-.6,.1,90.)):
        människa(f.child(p,q,z+.03,t),rng,.4)
    for p,q in ((l+.5*a,1.5),(l+.7*a,-1.),(.45*l,0.)):
        f.light('Lykta',(p,q,z+1.15),24.,.12,'ffc27c')
    flagga(f.child(l+.25,2.5,z),1.7,.62,4.)
    lyktstolpe(f.child(.4,.5*w-.06,z+.02),1.)
    lyktstolpe(f.child(l-.2,-.5*w+.06,z+.02),1.)


def småbåtshamn():
    """Two narrow jetties with rowing boats and canoes below the houses of Kålgården."""
    rng = Random(82)
    for d,l,n in ((-17.6,3.6,5),(-24.6,3.2,4)):
        x = öst(d)+.3
        f = Frame('Småbåtsbryggor',x,d,VATTEN,180.-4.)
        for i in range(round(l/.2)):
            f.box(.1+(i+.5)*.2,0.,.34,.16,.62,.045,('Trä ljust','Trä grått')[i%2])
        for i in range(4):
            for s in (-1,1):
                f.tube((.3+(l-.5)*i/3,s*.27,-.9),(.3+(l-.5)*i/3,s*.27,.62 if i%3 == 0 else .3),.045,'Trä',n=6)
        for i in range(n):
            for s in (-1,1):
                if (i,s) == (1,-1):
                    continue
                q = f.child(.75+(l-1.1)*i/(n-1),s*1.08,0.,s*90.+rng.uniform(-5.,5.))
                if rng.random() < .72:
                    eka(q,1.3,.48,rng.choice(('Blå','Röd','Grön','Vit','Gul','Turkos')),rng.choice(('Trä ljust','Trä','Trä grått')))
                else:
                    motorbåt(q,1.35,rng.choice(('Blå','Röd','Marin')))
        g = Frame('Småbåtsbryggor',x,d,VATTEN,176.)
        människa(g.child(.8,.05,.365,100.),rng)
        människa(g.child(l-.5,-.1,.365,-60.),rng)


def munksjön():
    rng = Random(83)
    badbryggan(-2.45,-30.4,77.)
    åtta(1.4,-14.6,172.,rng)
    for x,d,a,lack,n in ((4.7,-21.4,158.,'Röd',2),(6.6,-11.8,20.,'Blå',2),(-2.6,-8.2,196.,'Grön',2),(3.4,-7.4,170.,'Gul',1),(-4.6,-17.6,30.,'Vit',2)):
        roddbåt(x,d,a,lack,rng,n)
        farkoster.append((x,d,a,1.4,.2))
    for x,d,a in ((2.1,-23.6,150.),(2.8,-25.2,200.),(-4.3,-23.6,40.)):
        badare(x,d,a,rng)
    for x,d,a,k in ((4.3,-28.2,196.,1.15),(5.3,-27.1,170.,1.05),(-4.9,-12.2,20.,1.),(7.6,-30.6,100.,1.05)):
        svan(x,d,a,k)
    for x,d,a in ((4.95,-28.8,190.),(5.35,-28.4,186.),(5.7,-28.75,200.)):
        svan(x,d,a,.6,True)
    f = Frame('Näckrosor')
    for x,d,a,b,n in ((3.6,-31.4,1.5,.8,46),(6.6,-32.6,1.9,.9,60),(9.2,-31.9,1.6,.9,40),(-9.,-24.9,1.2,.9,30),(8.8,-28.6,.9,.6,20)):
        näckrosor(f,x,d,a,b,n,rng)
    b = city_parts()
    for x,n,s in ((4.7,70,.34),(5.9,90,.4),(7.4,90,.42),(8.9,90,.4),(10.6,80,.4),(12.4,80,.5),(14.6,90,.6),(17.4,90,.7),(20.6,90,.8),(1.2,34,.22),(-9.6,70,.4),(-11.4,80,.5),(-14.,90,.6),(-17.4,90,.8),(-21.,90,.8)):
        vass(b,x,söder(x)+.32,n,s,rng)
    b.draw('Bank scrub • Vass',0,0,0)['breeze'] = .3
    småbåtshamn()
    # A yacht that waits for the bridge
    segelbåt(båt('Segelbåten vid bron',1.62,-5.,88.),2.05,'Marin',1.,False)


# --- The near shore ------------------------------------------------------------------------------------

promenad = [(-32.,-29.8),(-24.,-29.9),(-14.,-30.4),(-8.6,-32.),(-5.,-33.6),(-1.4,-34.6),(1.6,-36.4),(5.6,-38.6),(12.,-38.8),(20.,-37.6),(32.,-37.)]


def filt(f, rng, antal):
    """A picnic on a blanket."""
    a, b = rng.choice((('Röd','Vit'),('Blå','Vit'),('Gul','Vit'),('Grön','Vit')))
    for i in range(5):
        for j in range(4):
            platta(f,(i-2)*.2,(j-1.5)*.2,.022,.2,.2,a if (i+j)%2 else b)
    f.box(.26,.1,.1,.2,.14,.15,'Trä ljust')
    f.lump(-.05,.06,.045,.07,.07,.03,'Vit',n=8)
    f.lump(-.02,.07,.07,.04,.04,.03,'Röd',n=6)
    f.tube((.05,-.1,.02),(.05,-.1,.15),.022,'Grön',.012,n=6)
    for i in range(antal):
        t = 2*pi*(i+.3)/antal
        sittande(f.child(.52*cos(t),.44*sin(t),.0,degrees(t)-90.+rng.uniform(-15.,15.)),rng,.4)


def stranden():
    """The path along the shore with birches, benches and people who picnic on the grass."""
    rng = Random(91)
    stig(promenad,1.15,.03,'Grus')
    på = lambda name,x,d,a=0.: Frame(name,x,d,äng(x,d),a)
    for x,d,h in ((-6.9,-31.2,4.5),(-8.2,-33.2,4.9),(-6.,-35.8,4.6),(-9.9,-29.6,4.2),(6.8,-36.9,4.4),(8.4,-36.5,4.8),(9.8,-37.2,4.2),(-12.4,-33.6,4.6),(-22.4,-31.2,4.8),(-24.4,-29.2,4.4),(-27.6,-31.8,4.9),
                  (13.6,-37.4,4.6),(17.8,-36.2,4.8),(19.4,-37.,4.3),(24.4,-35.8,4.8),(26.2,-37.,4.5),(29.,-35.4,4.8),(-12.6,-42.,4.4),(-16.6,-38.6,4.7),(-21.4,-41.4,4.8),(13.4,-44.,4.3),(17.4,-42.4,4.7),(23.,-43.,4.8),(-27.,-39.,4.6),(28.6,-41.6,4.6)):
        björk(på('Björkarnas stammar',x,d,rng.uniform(0.,360.)),h,rng)
    for x,d,a,n in ((-3.6,-32.2,12.,3),(2.9,-37.3,-20.,3),(-8.2,-30.,40.,2),(-16.8,-30.,10.,3),(10.6,-37.6,10.,2),(-1.6,-36.4,30.,2)):
        filt(på('Picknick',x,d,a),rng,n)
    for x,d,a in ((-4.9,-32.5,24.),(4.4,-37.,20.),(.4,-34.6,30.),(-11.6,-30.4,8.),(-20.,-29.1,0.),(14.4,-37.9,-4.)):
        f = på('Bänkar',x,d,a+180.)
        bänk(f.child(0.,0.,.02),.8)
    for x,d in ((-3.1,-35.),(3.6,-38.6),(-6.6,-33.8),(-12.4,-31.7),(-18.4,-30.9),(-25.,-30.9),(9.4,-39.7),(15.6,-39.2)):
        lyktstolpe(på('Lyktor',x,d),1.25,24. if abs(x) < 8. else 0.)
    for x,d,a in ((-.2,-35.4,-18.),(-9.6,-31.5,-14.),(7.4,-38.9,176.),(-22.,-29.9,4.)):
        cykel(på('Cyklister',x,d,a).child(0.,0.,.04),rng,.4)
    folk('Promenerande',((-1.9,-34.7,2),(1.9,-36.7,2),(-6.6,-32.9,2),(4.9,-38.2,1),(-13.,-30.6,2),(-17.2,-30.,1),(11.4,-38.7,2),(17.8,-37.9,2),(-26.4,-29.9,2),(24.4,-37.2,1)),rng,.4,.04)
    # Two children and their father feed the swans
    for x,d,a,h in ((2.55,-33.85,170.,.4),(2.95,-34.05,176.,.27),(2.2,-33.62,160.,.24)):
        människa(på('Vid svanarna',x,d,a),rng,h)
    f = Frame('Lupiner')
    for i in range(520):                        # daisies all over the meadow
        u, v = rng.uniform(-24.,24.), rng.uniform(-56.,-36.)
        if v < söder(u)-3.4 and min(hypot(u-a,v-b) for a,b in mjukt(promenad,3)) > .9:
            f.lump(u,v,äng(u,v)+.05,.045,.045,.03,('Vit','Vit','Vit','Gul')[i%4],n=5,bands=2)
    for x,d,n in ((-3.6,-37.4,18),(-1.2,-39.6,20),(2.4,-39.9,20),(6.2,-41.2,18),(-7.6,-38.9,20),(9.8,-41.4,16),(-10.6,-35.4,16),(-4.6,-42.,22),(3.8,-43.6,20),(-12.4,-40.,18),(13.6,-41.6,16),(-18.,-36.,14),(19.,-40.4,14),(-1.6,-47.4,20),(5.6,-49.4,20),(-7.4,-48.,18),(10.4,-48.6,18),(-15.4,-49.6,18),(17.6,-50.4,18),(1.2,-52.6,18)):
        for i in range(2*n):                    # daisies round the lupins
            u, v = x+rng.gauss(0.,1.), d+rng.gauss(0.,.6)
            f.lump(u,v,äng(u,v)+.05,.045,.045,.03,('Vit','Vit','Gul')[i%3],n=5,bands=2)
        for _ in range(n):
            u, v = x+rng.gauss(0.,.5), d+rng.gauss(0.,.3)
            z, k = äng(u,v), rng.uniform(.34,.54)
            f.tube((u,v,z-.03),(u,v,z+.5*k),.014,'Gräs mörk',n=4)
            f.tube((u,v,z+.42*k),(u,v,z+k),.045,rng.choice(('Lila','Lila','Rosa','Marin','Vit')),.012,n=6)
    for x,d,w,h in ((-2.3,-38.2,1.1,.6),(-7.2,-37.4,1.4,.7),(5.6,-40.2,1.2,.6),(11.6,-40.4,1.6,.8),(-11.,-37.,1.8,.8),(-3.9,-39.8,1.3,.6),(-8.4,-44.6,1.8,.8),(1.4,-46.4,1.6,.7),(8.6,-46.8,1.8,.8),(-14.4,-45.8,2.,.9),(16.,-47.4,2.,.9),(-4.4,-49.4,1.8,.8),(12.4,-51.,2.,.9),(-10.6,-51.8,2.2,.9),(21.4,-48.,2.,.9),(-20.4,-47.6,2.2,.9)):
        buske(på('Buskarnas stammar',x,d),w,h,rng,rng.choice(('Lind 2','Lind 3','Björk 2')))


# --- The harbour and the beach on Vättern ---------------------------------------------------------------

pir_v = lambda d: 2.98+.085*(d-13.4)            # the west side of the pier
pir_b = lambda d: 2.5-1.35*mjuk((d-21.6)/2.2)   # its width: the first part carries the restaurants
PIR = 42.                                       # and where it ends


def restaurang(f, w, l, vägg, tyg, rng):
    """A low restaurant of boards and glass, white awnings to the west and the south."""
    h = .78
    f.box(0.,.5*l,.5*h,w,l,h,vägg)
    for g,b in ((f,w),(f.child(-.5*w,.5*l,0.,-90.),l)):
        n = max(2,round(b/.42))
        for i in range(n):
            u = (i-(n-1)*.5)*(b-.1)/n
            yta(g,u,-.012,.38,(b-.1)/n-.05,.56,'Vit')
            yta(g,u,-.024,.38,(b-.1)/n-.1,.5,rng.choice(('Ruta 3','Ruta 5','Ruta 2','Ruta 5')))
        g.face([(-.48*b,-.62,.6),(.48*b,-.62,.6),(.48*b,-.03,.8),(-.48*b,-.03,.8)],tyg)
        g.face([(-.48*b,-.625,.52),(.48*b,-.625,.52),(.48*b,-.625,.6),(-.48*b,-.625,.6)],tyg)
        for s in (-1,1):
            g.tube((s*.47*b,-.6,0.),(s*.47*b,-.6,.6),.014,'Vit',n=4)
    if w < l:
        tak(f.child(0.,.5*l,0.,90.),-.5*l,.5*l,-.5*w,.5*w,h,[(0.,-.1),(.36,.5*w)],'Plåt svart',(True,True))
    else:
        tak(f,-.5*w,.5*w,0.,l,h,[(0.,-.1),(.36,.5*l)],'Plåt svart',(True,True))


def piren():
    """The long pier: a mole of stone with restaurants on its first part and a white beacon at the head."""
    rng = Random(101)
    f = Frame('Piren')
    ds = [13.2+.72*i for i in range(41)]
    ds[-1] = PIR
    topp = lambda d: nivå(d)+.5*skala(d)
    grid_mesh('Hand-laid limestone paving',3,len(ds)-1,lambda i,j: xyz(pir_v(ds[j])+pir_b(ds[j])*i/3,ds[j],topp(ds[j])),'Trottoar')
    for d,e in zip(ds,ds[1:]):
        for s in (0,1):
            x, u = pir_v(d)+s*pir_b(d), pir_v(e)+s*pir_b(e)
            q = [(x,d,topp(d)-1.),(u,e,topp(e)-1.),(u,e,topp(e)),(x,d,topp(d))]
            f.face(q if s else q[::-1],'Kvader ljus')
            f.beam((x-s*.05+(1-s)*.05,d,topp(d)+.03),(u-s*.05+(1-s)*.05,e,topp(e)+.03),.1,.07,'Granit')
    x, w, z = pir_v(PIR), pir_b(PIR), topp(PIR)
    f.face([(x+w,PIR,z-1.),(x,PIR,z-1.),(x,PIR,z),(x+w,PIR,z)],'Kvader ljus')
    r = Frame('Restaurangerna')
    for i,(d,b,l,vägg,tyg) in enumerate(((14.5,1.05,1.7,'Falurött','Vit'),(17.,1.05,1.9,'Panel gul','Vit'),(19.7,1.,1.6,'Panel vit','Vit'))):
        g = r.child(pir_v(d)+1.38,d,topp(d)-.02)
        restaurang(g,b,l,vägg,tyg,rng)
        for j in range(2):
            cafébord(r.child(pir_v(d)+.42,d+.35+.85*j,topp(d+.35+.85*j)),rng,'Vit' if j%2 == i%2 else None)
    for d in (14.,16.7,19.4,22.4,25.4,28.6,32.,35.6,39.2):
        k = skala(d)
        lyktstolpe(f.child(pir_v(d)+pir_b(d)-.16,d,topp(d)),1.*k,15. if d in (14.,19.4,28.6) else 0.)
    x, k = pir_v(PIR-.8)+.5*pir_b(PIR), skala(PIR)              # the beacon
    g = Frame('Pirfyren',x,PIR-.8,topp(PIR-.8))
    svarv(g,[(0.,.5*k),(.3*k,.5*k)],'Granit',10)
    svarv(g,[(.28*k,.34*k),(1.9*k,.22*k)],'Vit',12,lock=False)
    svarv(g,[(.9*k,.296*k),(1.3*k,.272*k)],'Röd',12,lock=False)
    svarv(g,[(1.9*k,.36*k),(1.98*k,.36*k)],'Röd',12)
    svarv(g,[(1.98*k,.17*k),(2.3*k,.17*k)],'Lampa',8)
    svarv(g,[(2.3*k,.25*k),(2.55*k,.02)],'Röd',8)
    flagga(f.child(pir_v(24.6)+.14,24.6,topp(24.6)),1.8,.6,-3.)
    g.light('Pirfyren',(0.,-.5,2.2*k),16.,.12,'ffdf9a')
    b = Frame('Pirfolk')
    for d in (13.8,15.9,16.3,18.7,19.1,22.6,23.4,24.8,26.6,27.,29.4,31.,33.4,36.4,38.2):
        for i in range(rng.choice((1,2,2))):
            människa(b.child(pir_v(d)+pir_b(d)*rng.uniform(.62,.9) if d < 21.6 else pir_v(d)+pir_b(d)*rng.uniform(.2,.75),d+.16*i,topp(d+.16*i)+.01,rng.uniform(0.,360.)),rng,.38*skala(d))


def gästhamnen():
    """The marina between the canal and the match factory."""
    rng = Random(102)
    b = Frame('Bryggor')
    for d,x0,x1,n in ((16.8,-3.2,pir_v(16.8),7),(20.6,-5.6,pir_v(20.6),10),(25.2,-5.2,pir_v(25.2),10)):
        k = skala(d)
        z = nivå(d)+.2*k
        b.box(.5*(x0+x1),d,z,x1-x0,.46*k,.07*k,'Trä grått')
        for i in range(round((x1-x0)/1.2)):
            b.tube((x0+.2+1.2*i,d+.26*k,nivå(d)-.12),(x0+.2+1.2*i,d+.26*k,z+.36*k),.035*k,'Trä',n=5)
        for i in range(n):
            for s in (-1,1):
                if rng.random() < .12:
                    continue
                l = k*rng.uniform(1.5,2.1)
                f = båt('Fritidsbåtar',x0+.3+(x1-x0-1.1*k)*(i+.5)/n+rng.uniform(-.06,.06),d+s*(.3*k+.52*l),s*90.+rng.uniform(-3.,3.))
                if rng.random() < .7:
                    segelbåt(f,l,rng.choice(('Marin','Blå','Röd','Grön','Vit','Ljusblå')),rng.uniform(-1.,1.),False)
                else:
                    motorbåt(f,.86*l,rng.choice(('Marin','Blå','Vit','Röd')))


def utflyktsbåt(x, d, turn, l):
    """The white excursion ship: two decks of windows, a wheelhouse forward and a low funnel."""
    f = båt('Utflyktsbåten',x,d,turn)
    skrov(f,l,.2*l,'Vit','Marin',.72,False,'Trä ljust','Marin')
    h = .1*l
    for z,a,b,u in ((h,.7*l,.17*l,-.06*l),(h+.075*l,.5*l,.145*l,-.08*l)):
        f.box(u,0.,z+.035*l,a,b,.07*l,'Vit')
        f.box(u,0.,z+.075*l,a+.04*l,b+.025*l,.01*l,'Vit')
        for s in (-1,1):
            q = f.child(u,s*.5*b,0.,0. if s < 0 else 180.)
            n = round(a/(.045*l))
            for i in range(n):
                yta(q,(i-(n-1)*.5)*a/n,-.008,z+.04*l,.7*a/n,.032*l,'Ruta 3' if i%3 else 'Ruta 5')
    f.box(.12*l,0.,h+.185*l,.12*l,.12*l,.06*l,'Vit')
    f.box(.125*l,0.,h+.19*l,.122*l,.124*l,.03*l,'Bilglas')
    f.box(.12*l,0.,h+.22*l,.15*l,.15*l,.01*l,'Vit')
    f.tube((-.16*l,0.,h+.15*l),(-.18*l,0.,h+.25*l),.028*l,'Gul',n=9)
    f.tube((-.175*l,0.,h+.225*l),(-.18*l,0.,h+.25*l),.0286*l,'Marin',n=9)
    f.tube((.06*l,0.,h+.22*l),(.06*l,0.,h+.36*l),.006*l,'Vit',n=4)
    farkoster.append((x,d,turn,l,.7))


def vättern():
    """The ship and the sails on the open lake."""
    utflyktsbåt(1.3,35.5,187.,3.5)
    for i,(u,d,vind) in enumerate(((-3.2,30.,1.),(-7.3,28.,1.),(-4.1,47.,-1.),(-.2,60.,1.),(8.,31.,-1.),(7.4,45.,1.),(6.7,56.,-1.),(12.4,36.,1.),(-10.2,38.,1.),(-13.2,31.,-1.),(2.7,74.,1.),(-2.6,84.,-1.),(8.9,78.,1.),(-7.6,66.,1.),(14.6,46.,-1.))):
        k = skala(d)
        x, a = u_x(u,d), (24.,152.,200.,-18.,170.)[i%5]
        segelbåt(båt('Segelbåtar',x,d,a),2.1*k,('Marin','Röd','Blå','Grön')[i%4],vind)
        farkoster.append((x,d,a,2.1*k,.26))


def badstranden():
    """Bathers and parasols on the town beach, and trees along the promenade behind it."""
    rng = Random(103)
    f = Frame('Badgäster')
    tyger = ('Röd','Vit','Gul','Blå','Turkos','Orange','Rosa')
    for i in range(74):
        x = 6.4+19.8*((i+rng.random())/74)
        d = norr(x)+rng.uniform(-1.,3.2)
        g = f.child(x,d,mark(x,d)+badstrand(x,d),rng.uniform(-30.,30.))
        r = rng.random()
        if r < .34:
            parasoll(g,.42,rng.choice(tyger),.7)
            liggande(g.child(.32,-.1,.0,rng.uniform(-10.,10.)),rng,.34)
        elif r < .6:
            liggande(g,rng,.34)
        elif r < .74:
            sittande(g,rng,.34)
        else:
            människa(g,rng,.34)
    for i in range(14):
        x = rng.uniform(7.,25.)
        d = norr(x)+rng.uniform(4.6,7.)
        badare(x,d,rng.uniform(0.,360.),rng)
    k = Frame('Strandkiosken',15.2,norr(15.2)-2.2,mark(15.2,norr(15.2)-2.2),-6.)
    restaurang(k,1.9,1.1,'Vit','Röd',rng)
    for x in (6.2,8.4,10.8,12.6,17.2,19.4,21.4,23.4,25.2):
        d = norr(x)-2.3
        träd(Frame('Trädstammar',x,d,mark(x,d),rng.uniform(0.,360.)),rng.uniform(2.,2.6),rng.uniform(.8,1.05),rng,11)


# --- The far shores -------------------------------------------------------------------------------------

def på_land(x, d):
    k = skala(d)
    return d > 29. and x > bort_ö(d)+.7*k or d > 42. and x < bort_v(d)-.7*k


def sort(x, d):
    """Villas along the shore, orchards and meadows on the terraces above them, then wood."""
    n = (x-bort_ö(d) if x > 0. else bort_v(d)-x)/skala(d)
    h = .5+.5*sin(.41*x+1.7)*cos(.17*d-.4)
    if x > 0.:
        return 'quarter' if n < 5. and h > .56 else 'villas' if n < 11.+9.*h else 'field'
    return 'villas' if n < 6.+7.*h else 'field'


town = bd.City('Huskvarna',1716,near=26.,far=SLUT-1.,top=HORISONT,level=0.,turn=radians(14.),shrink=.32,cell=(6.6,5.6),storey=.54,pitch=.42,street=.42,haze=(.08,.5),start=28.)
town.base = lambda d: nivå(d)-VATTEN*skala(d)
town.ground = mark


def beskär(name, u0, u1):
    """Let a painted range dive below the lake outside u0 to u1, and end there. The horizon stays open on every tab."""
    ob, bm = sc.objects['Valley • '+name], bmesh.new()
    bm.from_mesh(ob.data)
    bort = []
    for v in bm.verts:
        x, d, z = lokalt(v.co)
        u, top = lens.see(x,d,z)
        o = max(0.,u0-u,u-u1)
        if o > 2.4:
            bort.append(v)
        elif o:
            x, z = lens.at(u,top+.42*o/lens.rise,d)
            v.co = xyz(x,d,z)
    bmesh.ops.delete(bm,geom=bort,context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()


def bergen():
    """Headland behind headland on the right, the low western shore on the left and the island in the lake."""
    bd.hills('Visingsö',[(-1.3,-1.5),(-.5,-.1),(.3,.15),(1.2,.29),(2.2,.34),(3.,.26),(3.7,.08),(4.5,-1.5)],d=170.,foot=HORISONT,haze=.5,sky=.2,seed=4,skirt=.6)
    bd.hills('Grännaberget',[(-31.,-1.5),(4.6,-1.5),(5.7,.3),(6.9,.76),(8.6,.98),(11.,1.1),(16.,1.2),(31.,1.3)],d=160.,foot=HORISONT,haze=.6,sky=.2,seed=5,skirt=.6)
    bd.hills('Vista kulle',[(-31.,-1.5),(6.3,-1.5),(7.3,.5),(8.4,1.25),(9.7,1.56),(11.2,1.44),(13.4,1.5),(18.,1.7),(31.,1.9)],d=148.,foot=HORISONT+.001,haze=.46,sky=.14,seed=6,skirt=.6)
    huskvarna = bd.hills('Huskvarnabergen',[(-31.,-1.5),(8.6,-1.5),(9.8,.7),(11.4,1.7),(13.6,2.3),(16.4,2.7),(20.,2.8),(24.,3.1),(31.,3.3)],d=134.,foot=HORISONT+.004,haze=.3,seed=7,canopy=.1,skirt=.6,lights=(16,10.,30.))
    bd.hills('Västra stranden',[(-31.,1.),(-24.,.9),(-18.,.66),(-13.,.42),(-9.6,.16),(-8.2,-.1),(-7.2,-1.5),(31.,-1.5)],d=150.,foot=HORISONT+.001,haze=.5,sky=.16,seed=8,skirt=.6)
    bd.hills('Bymarken',[(-31.,2.1),(-26.,1.9),(-21.,1.5),(-17.,.9),(-13.8,.3),(-12.,-1.5),(31.,-1.5)],d=136.,foot=HORISONT+.004,haze=.34,seed=9,canopy=.1,skirt=.6)
    for name,u0,u1 in (('Visingsö',.15,3.35),('Grännaberget',5.7,99.),('Vista kulle',7.1,99.),('Huskvarnabergen',9.5,99.),('Västra stranden',-99.,-8.9),('Bymarken',-99.,-13.6)):
        beskär(name,u0,u1)
    x, d, z = huskvarna.crest(17.6)
    k = 1./lens.scale(d,z)
    bd.put(bd.tv_tower(1.3*k,lattice=True),'Masten på berget',x,d-.2,z-.06,haze=.28,paint=True)


def ballong(u, row, d, r):
    """A hot-air balloon in the twisted red and white of a peppermint stick, for Andrée of Gränna."""
    x, z = lens.at(u,row,d)
    f = Frame('Ballongen',x,d,z-1.5*r,12.)
    profil = [(0.,.2),(.24,.36),(.54,.59),(.9,.8),(1.28,.94),(1.66,1.),(2.,.97),(2.3,.85),(2.54,.65),(2.7,.42),(2.79,.2),(2.81,.02)]
    n = 24
    f.shape([(r*w*cos(2*pi*i/n+.2*j),r*w*sin(2*pi*i/n+.2*j),r*h) for j,(h,w) in enumerate(profil) for i in range(n)],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(profil)-1) for i in range(n) if i//3%2],'Ballong röd')
    f.shape([(r*w*cos(2*pi*i/n+.2*j),r*w*sin(2*pi*i/n+.2*j),r*h) for j,(h,w) in enumerate(profil) for i in range(n)],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(profil)-1) for i in range(n) if not i//3%2],'Ballong vit')
    f.box(0.,0.,-.78*r,.42*r,.36*r,.3*r,'Trä')
    f.box(0.,0.,-.63*r,.46*r,.4*r,.05*r,'Ek')
    for p in (-1,1):
        for q in (-1,1):
            f.tube((p*.2*r,q*.17*r,-.62*r),(p*.15*r,q*.13*r,.0),.014*r,'Järn',n=4)
    for p,tone in ((-.1,'Marin'),(.09,'Vit')):
        f.lump(p*r,0.,-.55*r,.07*r,.06*r,.12*r,tone,n=6)
        f.lump(p*r,0.,-.4*r,.045*r,.045*r,.055*r,'Hud',n=6)


# --- Life in the streets ----------------------------------------------------------------------------------

def buss(f, l, lack):
    f.box(0.,0.,.155*l,l,.235*l,.2*l,lack)
    f.box(0.,0.,.18*l,.985*l,.241*l,.09*l,'Bilglas')
    f.box(0.,0.,.262*l,.96*l,.22*l,.02*l,'Vit')
    for i in range(1,6):
        f.box((i/6-.5)*l,0.,.18*l,.02*l,.245*l,.092*l,lack)
    for u in (-.3,.33):
        for s in (-1,1):
            f.tube((u*l,s*.09*l,.05*l),(u*l,s*.122*l,.05*l),.05*l,'Gummi',n=9)
    for s in (-1,1):
        f.box(.5*l,s*.08*l,.09*l,.01*l,.04*l,.02*l,'Lampa')


def stånd(f, rng, a, b='Vit'):
    """A market stall under a striped awning, its counter towards the viewer."""
    w, l, n = 1.2, .72, 8
    for u in (-.5,.5):
        for v in (-.5,.5):
            f.tube((u*w,v*l,0.),(u*w,v*l,.74 if v < 0 else .9),.015,'Vit',n=4)
    f.box(0.,-.1,.16,.94*w,.5*l,.32,'Trä')
    for i in range(5):
        for j in range(2):
            f.lump((i-2)*.21,-.19+.17*j,.35,.09,.075,.055,rng.choice(('Röd','Gul','Orange','Gräs ljus','Grön','Rosa','Lila','Vit')),rng,n=6)
    for i in range(n):
        p, q = ((k/n-.5)*(w+.14) for k in (i,i+1))
        f.face([(p,-.62*l,.7),(q,-.62*l,.7),(q,.56*l,.93),(p,.56*l,.93)],a if i%2 else b)
        f.face([(p,-.625*l,.61),(q,-.625*l,.61),(q,-.625*l,.7),(p,-.625*l,.7)],a if i%2 else b)


def torget():
    """Market day in front of the court and the old town hall."""
    rng = Random(111)
    på = lambda name,x,d,a=-8.: Frame(name,x,d,.035,a)
    for x,d,tyg in ((4.1,1.3,'Röd'),(5.7,1.05,'Blå'),(4.3,2.7,'Grön'),(5.9,2.45,'Gul')):
        stånd(på('Torgstånd',x,d),rng,tyg)
    for i,(x,d) in enumerate(((3.6,3.75),(4.5,3.6),(5.4,3.45))):
        cafébord(på('Kaféborden',x,d),rng,('Vit','Röd','Vit')[i])
    for x,d in ((7.,1.6),(7.,2.7)):
        bänk(på('Bänkar',x,d,82.),.7)
    folk('Torgfolk',[(rng.uniform(3.2,7.),rng.uniform(.4,3.9),rng.choice((1,2,2,3))) for _ in range(15)]+[(8.1,.35,2),(9.2,.2,2),(6.6,5.55,2),(5.2,5.75,1)],rng)
    for x,d,h in ((10.5,1.2,2.5),(10.4,3.,2.3),(12.,2.2,2.6),(11.9,.5,2.3),(11.2,6.6,2.4),(12.8,6.2,2.5),(9.6,6.8,2.1)):
        träd(Frame('Trädstammar',x,d,0.,rng.uniform(0.,360.)),h,.36*h,rng,12)


def kyrkparken():
    rng = Random(112)
    k = kyrkplats
    stig([(-7.7,1.75),(-6.2,1.35),(-4.3,.75),(-2.2,.6),(-.35,.35)],.55,.05,'Grus')
    stig([(-1.85,.72),(-1.95,1.02),(-2.05,1.28)],.5,.056,'Grus',n=4)
    for x,d,h in ((-7.35,5.2,2.7),(-.15,4.9,2.5),(.15,2.6,2.3),(-7.5,3.2,2.4)):
        träd(Frame('Trädstammar',x,d,.0,rng.uniform(0.,360.)),h,.36*h,rng,12)
    for x,d,w in ((-5.3,.65,.9),(-3.2,.25,.8),(-.9,.05,.8),(-6.6,2.2,.8)):
        buske(Frame('Buskarnas stammar',x,d,.0),w,.42,rng,'Lind 3')
    f = Frame('Blomrabatter')
    for x,d in ((-4.6,.2),(-2.6,-.05),(-3.6,1.3)):
        g = f.child(x,d,.04,-8.)
        for i in range(26):
            g.lump(rng.uniform(-.42,.42),rng.uniform(-.13,.13),.05,.05,.05,.05,rng.choice(('Röd','Gul','Vit','Rosa')),rng,n=5,bands=2)
    for x,d in ((-5.6,1.45),(-3.,.9)):
        bänk(Frame('Bänkar',x,d,.05,-10.),.6)
    folk('Kyrkfolk',((-4.9,1.05,2),(-2.05,1.2,3),(-.8,.5,2),(-6.8,1.6,1),(-3.6,.75,2)),rng)


def gatuliv():
    rng = Random(113)
    v = Frame('Trafik')
    a = -8.
    for x,o,s in ((-31.,1.55,0),(-26.4,2.05,1),(-22.6,1.55,0),(-19.2,2.05,1),(-16.4,1.55,0),(-13.,2.05,1),(-10.6,1.55,0),(-7.4,2.05,1),(-4.8,1.55,0),(-2.7,1.55,0),(3.95,2.05,1),(5.15,2.05,1),(8.,1.55,0),(12.4,2.05,1),(15.2,1.55,0),(18.,2.05,1),(21.6,1.55,0),(25.,2.05,1),(29.,1.55,0)):
        bil(v.child(x,kaj(x)+o,.03,a+180.*s),rng.uniform(.94,1.04),rng.choice(lacker),rng.random() < .18)
    for x,o,s in ((-9.,-.25,0),(-4.2,.25,1),(-1.,-.25,0),(3.4,.25,1),(7.6,-.25,0),(12.,.25,1),(-14.,.25,1),(16.4,-.25,0),(21.,.25,1),(-20.,-.25,0)):
        bil(v.child(x,gränd(x)+o,.03,a+180.*s),rng.uniform(.94,1.04),rng.choice(lacker),rng.random() < .18)
    x = 10.4
    buss(v.child(x,kaj(x)+1.58,.03,a),2.3,'Gul')
    buss(v.child(-29.,kaj(-29.)+2.05,.03,a+180.),2.3,'Gul')
    c = Frame('Cyklister')
    for x,o,s in ((-9.6,.7,0),(-3.2,.8,1),(4.6,.8,0),(9.4,.7,1),(14.,.8,0),(-15.6,.8,1)):
        cykel(c.child(x,kaj(x)+o,.04,a+180.*s),rng)
    for x in (-33.,-29.8,-26.6,-23.4,-20.2,-17.,-13.8,-10.6,-7.4,-4.2,-1.2,3.2,6.2,9.2,12.2,15.4,18.6,21.8,25.,28.2,31.4):
        lyktstolpe(Frame('Lyktor',x,kaj(x)+.42,.03),1.15,20. if x in (-17.,-10.6,-7.4,-4.2,-1.2,3.2,6.2,9.2,15.4) else 0.)
    for x in (-34.,-30.,-26.,-22.4,-18.8,-15.4,-12.2,-9.,13.8,17.,20.4,23.8,27.2,30.6):
        träd(Frame('Trädstammar',x,kaj(x)+.92,.0,rng.uniform(0.,360.)),rng.uniform(1.9,2.2),rng.uniform(.62,.74),rng,10)
    for x in (-8.,-5.8,-3.4,4.8,7.4,10.8):
        bänk(Frame('Bänkar',x,kaj(x)+.56,.03,a+180.),.7)
    for x in (-11.6,-8.,3.5,9.2,13.2):
        lyktstolpe(Frame('Lyktor',x,gränd(x)+.74,.03),1.15,20. if x > -9. else 0.)
    folk('Kajfolk',[(x,kaj(x)+rng.uniform(.4,1.15),rng.choice((1,2,2,3))) for x in (-32.,-27.6,-24.,-20.8,-17.6,-14.8,-12.6,-10.,-8.4,-6.6,-5.2,-4.,-2.6,-1.8,3.6,4.2,5.4,6.8,7.8,8.6,10.2,11.4,13.2,16.4,19.6,22.8,26.2)],rng)
    folk('Gångare',[(x,gränd(x)+rng.choice((-.68,.7)),rng.choice((1,2))) for x in (-12.,-7.8,-3.,-.4,.2,3.2,4.4,7.,9.,10.6,14.,18.,22.)],rng)
    folk('Bropublik',((kanal(-1.)-BREDD-1.35,-1.05,3),(kanal(-1.)-BREDD-1.5,-.6,2),(kanal(-1.)+BREDD+1.5,-.7,3),(kanal(-1.)+BREDD+1.75,-1.4,2)),rng)
    # The old factory yard, the paper mill and the shore of Kålgården
    f = lambda x,d: (x,d,rng.choice((1,2,2,3)))
    folk('Museigäster',[f(x,d) for x,d in ((-9.6,17.),(-10.8,16.2),(-12.4,17.4),(-13.8,16.4),(-15.2,17.8),(-16.4,16.6),(-11.6,17.9),(-19.6,17.6))],rng,.36)
    for x,d,h in ((-14.7,18.,2.3),(-10.9,18.6,2.2),(-19.,18.4,2.5),(-22.8,17.2,2.4),(-6.3,16.1,2.2),(-26.4,18.4,2.6),(-5.2,14.4,2.1)):
        träd(Frame('Trädstammar',x,d,mark(x,d),rng.uniform(0.,360.)),h,.36*h,rng,11)
    folk('Bruksfolk',((-8.6,-13.6,2),(-8.,-20.4,2),(-9.6,-20.9,1),(-20.6,-14.6,2),(-23.,-17.2,1),(-10.6,-21.9,2),(-14.,-24.2,2),(-17.,-24.6,3),(-20.6,-24.,2)),rng)
    for x,d,h in ((-7.6,-4.4,2.4),(-7.7,-6.2,2.3),(-9.8,-4.6,2.5),(-12.6,-4.2,2.4),(-16.,-4.,2.5),(-20.,-4.4,2.5),(-24.,-4.,2.6),(-9.4,-21.6,2.),(-25.6,-20.6,2.5),(-22.8,-21.,2.4),(-29.,-18.6,2.6),(-28.,-23.,2.5)):
        träd(Frame('Trädstammar',x,d,0.,rng.uniform(0.,360.)),h,.35*h,rng,11)
    for x,d in ((-7.55,-12.6),(-7.4,-15.2),(-7.5,-20.6),(-11.4,-23.2),(-8.4,-3.4)):
        lyktstolpe(Frame('Lyktor',x,d,.0),1.15,20. if d in (-12.6,-20.6) else 0.)
    stig([(öst(d)+.9,d) for d in (-31.4,-27.,-23.,-18.,-13.,-8.,-4.6)],.7,.03,'Grus')
    for i in range(15):
        d = -30.+1.75*i
        x = öst(d)+rng.uniform(1.9,2.6)
        träd(Frame('Trädstammar',x,d,0.,rng.uniform(0.,360.)),rng.uniform(1.9,2.5),rng.uniform(.66,.86),rng,11,ton=3.)
    for x,d in ((17.,-10.6),(21.8,-10.),(16.4,-17.6),(21.2,-17.),(17.2,-24.4),(22.,-24.),(26.6,-10.6),(26.4,-18.),(15.6,-4.8),(20.,-4.4),(24.6,-4.),(13.6,-27.4),(19.8,-27.),(27.,-25.)):
        träd(Frame('Trädstammar',x,d,0.,rng.uniform(0.,360.)),rng.uniform(2.,2.7),rng.uniform(.7,.95),rng,11)
    for d in (-28.4,-22.,-15.,-8.):
        lyktstolpe(Frame('Lyktor',öst(d)+.45,d,.0),1.15,18. if d > -25. else 0.)
    folk('Kålgårdsfolk',[(öst(d)+.9+rng.uniform(-.2,.2),d,rng.choice((1,2,2))) for d in (-29.,-25.8,-23.4,-20.,-17.4,-14.,-11.2,-8.6,-6.)],rng)


# --- The scene, from near to far -----------------------------------------------------------------------------

group('03  •  Hovrättstorget')
hovrätten(6.3,6.5)
rådhuset(8.55,.9)
kristine(8.4,10.7)
hotellet(-1.4,9.6)
torget()
kyrkparken()
group('04  •  Kvarteren')
kvarteren()
group('05  •  Tändsticksområdet')
västerut()
tändsticksområdet()
group('06  •  Pappersbruket')
pappersbruket()
spira(-16.8,-23.1)
group('07  •  Kålgården')
kålgården()
group('08  •  Kajer och broar')
kajer()
klaffbron(-1.)
storgatsbron()
gatuliv()
group('09  •  Munksjön')
munksjön()
stranden()
group('10  •  Hamnen och Vättern')
piren()
gästhamnen()
vättern()
badstranden()
vatten()
group('11  •  Fjärran stränder')
town.fill(kinds=sort,walls=('ead9b0','b4604a','e8e2d2','d9b36a','c98d62','f0ebdf'),roofs=('8a4f3c','7d4a3c','50545c','6a5048'),roof=('hip','mansard'),floors=(1,2,2),where=på_land,fit=True,drape=True,
          lamps=0,lawn='7f9a55',crops=('8fa65c','6f8a4c','a8ad66'),leafy=1.2,trees=('4d6638','6b8245','3c5736','7f8f4d'),rise=.4,paving='a59a90')
town.stats()
bergen()
ballong(6.2,.3495,66.,1.16)

haze(['Fjord'],52.,SLUT+10.,.12)
haze(['Fjärran äng'],24.,104.,.42)
haze(['Segel','Kvader ljus','Granit','Trottoar'],24.,104.,.3)
finish()
for ob in sc.objects:
    if ob.type == 'LIGHT' and ob not in rigg:
        ob.visible_glossy = False               # or each lamp shows as a pale disc in the water
    elif ob.name.startswith('Ballongen'):
        ob.visible_glossy = False               # its blurred mirror image would look like a stain

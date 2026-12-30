"""Galați. The Danube swings round a flat green point below the Palace of Navigation. The camera looks due south (bearing about
187 degrees), so west, upstream and the evening sun lie on the right. The panorama is drawn together: the docks and the shipyard
downstream, the Măcin hills, the new bridge at Brăila and the television tower stand farther apart than one lens can see."""
from bisect import bisect
from math import atan2, cos, exp, hypot, pi, radians, sin, tau
from random import Random

import bpy

from hillside import aim_camera

pitch, distance, target = 14.2, 190., 1.1
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,450.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments, sunrise, sunset

plots, paint, lens = Plots(), Random(1912), bd.Lens()

for name,tone,shade in (
        ('Tencuială crem','f1dfb9','d0b78c'), ('Tencuială ocru','e5b96f','bf9150'), ('Tencuială roz','dba993','b78470'),
        ('Tencuială albă','f5eee0','d8ccb7'), ('Tencuială gri','cdc8be','a8a096'), ('Tencuială verde','c0cbac','96a481'),
        ('Tencuială albastră','b9c8cf','8fa2ac'), ('Tencuială cărămizie','c07a5f','985a45'),
        ('Pavaj','988d81','776d64'), ('Dale','c9bba6','a99a85'), ('Dale deschise','ddd2bf','beb19b'), ('Dale roșcate','b98d75','97705b'),
        ('Asfalt','706e71','58565b'), ('Bordură','cfc6b8','aaa094'), ('Iarbă','6f8d48','4e6a34'), ('Iarbă de luncă','87985a','66753f'),
        ('Nisip','d8c49c','b8a27a'), ('Stuf','b9a662','8a7a44'), ('Beton','c8c1b4','a39b8e'), ('Beton vechi','aba398','857d74')):
    surface(name,tone,.8,texture=(shade,(2.3,2.5,2.9),.013))
for name,tone,shade in (('Piatră artificială','ecdcbb','cfb98f'), ('Piatră rustică','dcc8a4','b89f79'), ('Piatră caldă','f7ecd3','dccaa6'),
                        ('Soclu','a89a86','837664'), ('Zid de mal','b5a894','8d806e'), ('Piatra Precistei','dcc6a2','b49b78')):
    surface(name,tone,.74,texture=(shade,(2.7,2.9,3.2),.012))
city_bond(material('Piatră rustică'),True)
city_bond(material('Zid de mal'),True)
city_bond(surface('Cărămidă','b0644a',.82,texture=('87452f',(3.,3.2,3.6),.012)))
for name,tone,shade in (('Ardezie','55616f','39434e'), ('Ardezie deschisă','6d7883','4d5862'), ('Șindrilă','8d6f5a','664e3e')):
    city_bond(surface(name,tone,.66,texture=(shade,(1.2,1.4,2.2),.016)),course=.11)
city_pantiles('Țiglă','c8623f','943f28')
city_pantiles('Țiglă veche','a65a42','77382a')
for name,tone,shade in (('Tablă gri','949ca1','6f777d'), ('Tablă roșie','a85642','7f3b2e'), ('Tablă verde','77967f','56735f'), ('Tablă maro','806255','5e463c')):
    surface(name,tone,.5,.25,(shade,(1.6,1.8,.9),.012))
surface('Stejar','7c5437',.6,texture=('523321',(4.,4.,.6),.012))
surface('Bronz','6c6a4e',.42,.4,('474a37',(3.,3.,2.),.012))
surface('Alamă','e2b558',.32,.6)
surface('Fier','2f353a',.45,.35)
surface('Oțel ruginit','9a5538',.7,.2,('6b3625',(3.,3.,3.),.014))
surface('Pânză','fbf3e0',.7)
surface('Vopsea albastră','356a94',.5)
surface('Vopsea roșie','c4442f',.5)
surface('Felinar','ffe6b0',.3,glow=5.4)
STICLA = ('cool','cool','smoke','cool','curtain','Geam cald','cool','honey','cool','Geam cald','smoke')


def ziua(name, tone, shine, glow, rough=.4, **share):
    """Glass that lights up from inside after dark."""
    bs = surface(name,tone,rough).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(shine)
    share = {**dict(night=1.,dusk=.85,dawn=.3,day=.02,evening=.14),**share}
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',glow*share[phase],frame)


ziua('Geam cald','4b4a4a','ffbe74',1.5)
ziua('Geam adânc','2f3a45','e8a05c',.5)
ziua('Cadran','f4ead2','ffe3ab',1.9,.5)


class Loc(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.turn = into, (x,d,z), turn+getattr(into,'turn',0.)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Loc) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def laturi(q, w, l, u=0., v=0.):
    """The walls of a w x l block that the camera sees: a front with its wall at v = 0, the length and the side."""
    x = q.point(u,v)[0]
    for k,(a,b) in enumerate(((0.,-l/2),(w/2,0.),(0.,l/2),(-w/2,0.))):
        t = q.turn+k*pi/2
        if cos(t)-sin(t)*x/distance > .05:
            yield Loc(q,u+a,v+b,0.,k*pi/2), (w,l)[k%2], k


def neted(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


def curba(*points):
    """A smooth curve y(t) through points (t, y), straight past both ends."""
    ts, ys = zip(*points)
    rates = [(q-p)/(b-a) for a,b,p,q in zip(ts,ts[1:],ys,ys[1:])]
    slopes = [rates[0],*((p+q)/2 for p,q in zip(rates,rates[1:])),rates[-1]]
    def at(t):
        i = min(len(ts)-2,max(0,bisect(ts,t)-1))
        h = ts[i+1]-ts[i]
        t = (t-ts[i])/h
        if not 0 <= t <= 1:
            e = 0 if t < 0 else -1
            return ys[e]+(t*h+ts[i]-ts[e])*slopes[e]
        return ((1+2*t)*ys[i]+t*h*slopes[i])*(1-t)**2+((3-2*t)*ys[i+1]+(t-1)*h*slopes[i+1])*t*t
    return at


# --- The lie of the land ---------------------------------------------------------------------
# d is the depth, x runs from the shipyard downstream (left) to Brăila upstream (right).
ZARE = .415
apa = lens.recede(8.,-4.,125.,ZARE)                      # the surface of the Danube
mal = curba((2.8,-1.),(5.5,.5),(9.,1.1),(12.5,1.7),(16.,2.6),(20.,3.6),(27.,4.9),(36.,5.8),(48.,6.3),(60.,6.2),(72.,5.8),(84.,5.3),(100.,4.6),(125.,3.7))
poala = curba((-14.,7.2),(-8.,6.),(-3.,5.),(2.,4.3),(6.5,4.),(10.5,4.1),(14.,4.7),(20.,5.9),(27.,6.9),(36.,7.5),(48.,7.7),(60.,7.4),(72.,6.8),(84.,6.2),(100.,5.3),(125.,4.2))
limba = curba((47.,-3.),(48.5,-.6),(51.,.7),(56.,1.3),(64.,1.4),(72.,1.2),(84.,.7),(100.,-.1),(125.,-1.2))      # the point of the flood plain, seen from the right
lunca_nord = curba((3.,47.),(9.,49.5),(16.,54.5),(24.,61.),(34.,69.),(48.,80.),(70.,96.))                         # and from the left, over -x
# The quay from the docks past the palace to the foot of the promenade.
CHEI = [(-46.,-13.),(-22.,-9.5),(-12.5,-7.2),(-10.4,-3.2),(-9.8,-1.5),(-1.,2.8)]


def mic(d):
    """How much smaller things are drawn at this depth."""
    return exp(-.0114*max(0.,d-10.))


def jos(d):
    """The lower terrace: the quay, the square and the promenade beside the water."""
    return apa(d)+mic(d)


def buza(d):
    """The edge of the upper terrace."""
    return poala(d)+2.*mic(d)


def plat(d):
    """The upper terrace, on which the town stands."""
    return apa(d)+3.4*mic(d) if d > 8. else -.6+.03*max(0.,-9.-d)


def vale(d):
    """The street that comes down from the town to the port."""
    return -3.+(plat(d)+3.)*neted((-10.-d)/23.)


def teren(x, d):
    if d > 8.:
        a, b = jos(d), plat(d)
    else:
        a, b = vale(d), plat(d)
    return a+(b-a)*neted((x-poala(d))/(buza(d)-poala(d)))


def cheu(x):
    """Depth of the quay in front of the square, over x."""
    if x >= CHEI[-1][0]:
        return CHEI[-1][1]
    return next(b+(e-b)*(x-a)/(c-a) for (a,b),(c,e) in zip(CHEI,CHEI[1:]) if x <= c)


def pe_lunca(x, d, margin=0.):
    """True on the flood plain across the river."""
    return d > lunca_nord(-x)+margin if x < -3. else d > 47.+margin and x < limba(d)-margin


def panza(name, rows, m, lift=0.):
    """A surface through rows of equally many points (x, d, z)."""
    n = len(rows[0])
    return mesh(name,[xyz(x,d,z+lift) for row in rows for x,d,z in row],
                [(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(len(rows)-1) for i in range(n-1)],m,True)


def profil(b, way, line, level, mats):
    """Sweep a section (offset ashore, height) along the bank, with the water on the left."""
    for p,q in zip(way,way[1:]):
        def at(e, o, z):
            k = mic(e[1])
            return e[0]+e[3]*o*k, e[1]-e[2]*o*k, level(e[1])+z*k
        for a,c,m in zip(line,line[1:],mats):
            b.face([at(q,*a),at(p,*a),at(p,*c),at(q,*c)],m)


def tarmul(d):
    """Where the land begins on the left at this depth: along the quay of the docks, then along the bank."""
    if d >= CHEI[-1][1]:
        return mal(d)
    if d <= CHEI[0][1]:
        return CHEI[0][0]
    return next(a+(c-a)*(d-b)/(e-b) for (a,b),(c,e) in zip(CHEI,CHEI[1:]) if d <= e)


AER = 10.,.02,84.,.4                                       # the share of air from the first houses to the edge of the town


def zare(m, aer=AER, cer=.1):
    """The same finish seen through air, more of it the farther away it lies."""
    name = m+' • zare'
    if name not in bpy.data.materials:
        copy = material(m).copy()
        copy.name = name
        bd._fade(copy,aer,cer)
    return bpy.data.materials[name]


group('09  •  Terase')
aproape = [-72.+2.*i for i in range(29)]+[-14.6,-13.,-11.8,-10.6,-9.5,-8.3,-7.2,-5.2,-3.2,-1.5,0.,1.4,2.8]
adanc = [2.8]+[4.+1.2*i for i in range(67)]


def fasie(name, ds, stanga, dreapta, n, m, lift=0., q=1.):
    """A strip of ground between two lines, each an x over the depth."""
    panza(name,[[(x,d,teren(x,d)) for i in range(n+1) for x in (stanga(d)+(dreapta(d)-stanga(d))*(i/n)**q,)] for d in ds],m,lift)


fasie('Road bed',aproape,tarmul,poala,54,'Pavaj')
fasie('Road bed',[d for d in aproape if d <= -26.],poala,buza,6,'Pavaj')
fasie('Continuous park',[d for d in aproape if d > -28.]+adanc[1:],poala,buza,9,zare('Iarbă'))
fasie('Road bed',[d for d in aproape if d < -12.9],buza,lambda d: 36.,30,'Pavaj')
fasie('Road bed',adanc,mal,poala,4,zare('Dale'))
way = bd._walk(CHEI[:-1],1.)+bd._walk([CHEI[-1]]+[(mal(d),d) for d in adanc[1:]],1.)
p = city_parts()
profil(p,way,((-.12,-1.5),(-.02,-.14),(-.09,-.12),(-.09,.03),(.34,.03),(.36,-.05)),jos,(zare('Zid de mal'),)+(zare('Bordură'),)*4)
p.draw('Zidul cheiului',0,0,0)


group('10  •  Dunărea')


def dunare():
    """Grey-green water that takes the colour of the sky, with a path of light under the low sun."""
    tree = material('Fjord').node_tree
    add, link, bs = tree.nodes.new, tree.links.new, tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .03
    for slot,value in (('Roughness',.12),('Metallic',.3),('Specular IOR Level',.4)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node.color_ramp.elements
    ramp[0].color, ramp[1].color = color('24505f'), color('5f95a3')
    def field(label):
        n = add('ShaderNodeAttribute')
        n.attribute_name = label
        return n.outputs['Fac']
    noise, band, size, path, shine = (add('ShaderNode'+k) for k in ('TexNoise','MapRange','VectorMath','MixRGB','Math'))
    size.operation, shine.operation = 'MULTIPLY', 'MULTIPLY'
    size.inputs[1].default_value = 2.4,2.4,1.
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.8
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = .5, .66
    for out,into in ((add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0]),(size.outputs[0],noise.inputs[0]),(noise.outputs['Fac'],band.inputs[0]),
                     (field('Soare'),path.inputs[1]),(field('Răsărit'),path.inputs[2]),(path.outputs[0],shine.inputs[0]),(band.outputs[0],shine.inputs[1]),
                     (shine.outputs[0],bs.inputs['Emission Strength'])):
        link(out,into)
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.3,'dusk':.16}.get(phase,0.)),frame)


def luciu(name, ds, n, m, lift=0.):
    """A sheet of water between the edges of the frame, wave by wave."""
    vs, sun, dawn = [], [], []
    for d in ds:
        a, b, k = -lens.reach(d)-3., mal(d)+.4 if d > 2.8 else .4, mic(d)
        for i in range(n+1):
            x = a+(b-a)*i/n
            t = .6*sin(.52*d+.7*x)+.5*sin(.7*x-.35*d)
            z = .017*sin(.6*x+1.7*d+t)+.01*cos(1.5*x-2.8*d+.7*t)+.006*sin(5.1*d+1.4*x+t)
            vs.append(xyz(x,d,apa(d)+k*z+lift))
            u = x*lens.scale(d,apa(d))
            for out,at in ((sun,sunset),(dawn,sunrise)):
                out.append(exp(-((u-at)/(.5+.02*max(0.,110.-d)))**2)*neted((d-4.)/16.))
    fs = []
    for j,d in enumerate(ds[:-1]):
        for i in range(n):
            x, c = vs[j*(n+1)+i], vs[(j+1)*(n+1)+i+1]
            e, g = ((C*(p.x)-S*(p.y),S*(p.x)+C*(p.y)) for p in (x,c))
            x, y = (e[0]+g[0])/2, (e[1]+g[1])/2
            if y < 2.4 and y < cheu(x)-.9 or pe_lunca(x,y,1.6):
                continue
            fs.append((j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i))
    ob = mesh(name,vs,fs,m,True)
    for label,values in (('Soare',sun),('Răsărit',dawn)):
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values)


dunare()
departe = material('Fjord').copy()
departe.name = 'Duna • haze'
bd._fade(departe,(38.,0.,125.,.5),.12)
luciu('Dunărea',[-16.+.36*i for i in range(167)],150,'Fjord')
luciu('Dunărea în amonte',[43.6+.7*i for i in range(53)],120,departe)
# The last reach belongs to the painted distance, like the bridge that spans it
luciu('Valley • Dunărea',[60.+1.*i for i in range(66)],80,departe,-.07)


group('11  •  Palatul Navigației')
PN, PA, BAZA, PL, PD, KN = (-2.55,-2.9), radians(26.), -3., 10.4, 4.2, .97


def brau(f, L, z, h, out, m='Piatră caldă'):
    """A string course on the wall v = 0."""
    f.block(0,-out/2+.01,z-.012*abs(sin(f.turn)),L+2*out-.008,out+.02,h,m)


def geam(f, u, z, w, h, boltă=0., m=None, trim='Piatră caldă', k=.05, y=0., pervaz=True, cruce=True):
    """A window under a flat head or a round arch, in a frame of stone."""
    m = m or paint.choice(STICLA)
    n = 8 if boltă else 1
    if boltă:
        arch(f,u,y-.014,z,w,h,boltă,m,n)
        archivolt(f,u,y-.05,z+h-boltă,w/2,boltă,k,.05,trim,n)
        for s in (-1,1):
            f.block(u+s*(w+k)/2,y-.025,z+(h-boltă)/2,k,.05,h-boltă,trim)
    else:
        f.face([(u+a*w/2,y-.014,z+b*h) for a,b in ((-1,0),(1,0),(1,1),(-1,1))],m)
        for s in (-1,1):
            f.block(u+s*(w+k)/2,y-.025,z+h/2,k,.05,h,trim)
        f.block(u,y-.03,z+h+k/2,w+2.6*k,.06,k,trim)
    if pervaz:
        f.block(u,y-.045,z-k*.4,w+3.*k,.09,k*.8,trim)
    if cruce:
        f.block(u,y-.026,z+h/2,.022,.02,h-.02,'Stejar')
        f.block(u,y-.026,z+.62*(h-boltă)+.02,w-.01,.02,.022,'Stejar')


def arcada(f, u0, u1, z0, z1, n, pila, gros, m, sus=.06, rotund=None, pas=7):
    """A wall pierced by n round arches. rotund puts columns in place of the square piers."""
    t = (u1-u0)/n
    r = (t-pila)/2
    nas = z1-sus-r
    for i in range(n):
        c = u0+(i+.5)*t
        bow = [(c-r*cos(a*pi/pas),nas+r*sin(a*pi/pas)) for a in range(pas+1)]
        bow = [(c-t/2,nas)]+bow+[(c+t/2,nas)]
        for (a,z),(b,y) in zip(bow,bow[1:]):
            if b-a < 1e-6:
                continue
            for v,flip in ((0.,0),(gros,1)):
                e = [(a,v,z),(b,v,y),(b,v,z1),(a,v,z1)]
                f.face(e[::-1] if flip else e,m)
            f.face([(a,gros,z),(b,gros,y),(b,0.,y),(a,0.,z)],m)
        archivolt(f,c,-.035,nas,r,r,.045,.05,'Piatră caldă',pas)
    for i in range(n+1):
        c = u0+i*t
        if rotund:
            lathe(f,c,gros/2,[(z0,pila*.62),(z0+.05,pila*.62),(z0+.07,pila*.4),(nas-.09,pila*.36),(nas-.05,pila*.62),(nas,pila*.7)],rotund,8,pi/8)
        else:
            f.block(c,gros/2,(z0+nas)/2,pila,gros,nas-z0,m)
            f.block(c,gros/2,nas-.02,pila+.05,gros+.05,.05,'Piatră caldă')


def console(f, L, z, out, pas=.24, h=.24, m='Stejar'):
    """Oak brackets under the eaves."""
    n = max(2,round(L/pas))
    for i in range(n+1):
        u = (i/n-.5)*(L-.04)
        f.tube((u,-.02,z-h),(u,-.78*out,z-.05),.026,m,n=4)
        f.block(u,-.45*out,z-.035,.05,.96*out,.06,m)


def lucarna(q, u, v, z, w, h, k, wall, roof, glass='Geam cald'):
    """A dormer with a steep tent on the slope that rises by k along v."""
    back = v+h/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+h),(u-w/2,v,z+h)],wall)
    arch(q,u,v-.012,z+.08*h,.56*w,.78*h,.28*w,glass,6)
    for s in (-1,1):
        e = [(u+s*w/2,v,z),(u+s*w/2,back,z+h),(u+s*w/2,v,z+h)]
        q.face(e if s > 0 else e[::-1],wall)
    o, t = w/2+.05, z+h+.62*w
    q.face([(u-o,v-.06,z+h),(u+o,v-.06,z+h),(u,v+.3*w,t)],roof)
    for s in (-1,1):
        e = [(u+s*o,v-.06,z+h),(u+s*o,back+.05,z+h),(u,min(back+.62*w/k,back+w),t-.02),(u,v+.3*w,t)]
        q.face(e if s > 0 else e[::-1],roof)


def ceas(f, z, r):
    """A clock face on the wall v = 0."""
    n = 20
    f.face([(r*cos(i*tau/n),-.05,z+r*sin(i*tau/n)) for i in range(n)],'Cadran')
    archivolt(f,0,-.09,z,r,r,.06,.1,'Bronz',n,0,tau)
    for i in range(12):
        a = i*tau/12
        f.tube((.78*r*cos(a),-.06,z+.78*r*sin(a)),(.92*r*cos(a),-.06,z+.92*r*sin(a)),.012 if i%3 else .02,'Fier',n=4)
    for a,l,k in ((radians(62),.52,.024),(radians(-28),.76,.017)):
        f.tube((-.12*r*cos(a),-.075,z-.12*r*sin(a)),(l*r*cos(a),-.075,z+l*r*sin(a)),k,'Fier',n=4)


def palat(q):
    """Petre Antonescu's palace of 1912: three storeys of artificial stone under wide eaves, and the clock tower over the entrance."""
    A, C_, T = 'Piatră artificială', 'Piatră caldă', 'Ardezie'
    a, b, sus = PL/2, PD/2, 3.1
    tu, tv, tw = -1.1, -b-.36+1.15, 2.3
    q.block(0,0,.08,PL+.2,PD+.2,.36,'Soclu')
    q.block(0,0,.6,PL,PD,.96,'Piatră rustică')
    q.block(0,0,1.56,PL,PD,.98,A)
    q.block(0,.18,2.55,PL-.7,PD-.72,1.1,A)       # the core behind the loggias
    q.block(0,0,2.08,PL,PD,.1,C_)
    q.block(0,0,3.04,PL,PD,.14,C_)
    for f,L,k in laturi(q,PL,PD):
        brau(f,L,.27,.05,.05,'Soclu')
        brau(f,L,1.08,.1,.07)
        brau(f,L,2.06,.08,.06)
        brau(f,L,3.02,.1,.05)
        for i in range(round(L/.13)):
            # The rope moulding of the old princely churches
            u = (i+.5)*.13-L/2
            f.tube((u-.06,-.1,1.05),(u+.06,-.1,1.12),.026,C_,n=4)
        console(f,L+.1,3.2,.44)
        spans = [(-L/2,tu-tw/2,3),(tu+tw/2,L/2,5)] if k == 0 else [(-L/2,L/2,4)]
        for u0,u1,n in spans:
            t = (u1-u0)/n
            for i in range(n):
                u = u0+(i+.5)*t
                geam(f,u,.36,.52,.62,.26,k=.07)
                for s in (-1,1):
                    geam(f,u+s*.17,1.3,.24,.52,.12,k=.04,pervaz=False,cruce=False)
                f.block(u,-.05,1.27,.74,.1,.05,C_)
                f.block(u,-.045,1.93,.72,.07,.045,C_)
                f.block(u,-.06,1.98,.18,.05,.1,C_)
            arcada(f,u0+.05,u1-.05,2.12,2.98,2*n,.1,.16,A,rotund=C_)
            f.block((u0+u1)/2,.0,2.2,u1-u0-.1,.06,.04,C_)
            for i in range(2*n):
                u = u0+.05+(i+.5)*(t/2-.05/n)
                for j in (-1,0,1):
                    f.block(u+j*.1,.02,2.15,.03,.04,.1,C_)
                f.face([(u+c*.14,.33,2.2+e*.6) for c,e in ((-1,0),(1,0),(1,1),(-1,1))],paint.choice(('Geam cald','Geam adânc','Geam cald')))
    o = .44
    frieze(q,0,0,[(3.12,PL+2*o,PD+2*o),(3.2,PL+2*o+.03,PD+2*o+.03)],'Stejar')
    frieze(q,0,0,[(3.2,PL+2*o+.05,PD+2*o+.05),(3.42,PL+.34,PD+.34),(4.62,PL-PD+.5,.06)],T)
    q.block(0,0,4.63,PL-PD+.6,.09,.07,'Tablă gri')
    for s in (-1,1):
        q.vertical(s*(PL-PD+.5)/2,0,4.62,5.2,.03,'Alamă',.006,n=6)
        lathe(q,s*(PL-PD+.5)/2,0,[(4.72,.02),(4.8,.07),(4.88,.02)],'Alamă',8)
    k = 1.2/(PD/2+.17-.03)
    for u in (-3.6,1.2,2.9):
        lucarna(q,u,-b-.17+.34/k,3.42+.34,.46,.36,k,C_,T)
    for u,v in ((-3.,.5),(.9,.6),(3.4,-.2)):
        q.block(u,v,4.5,.3,.42,1.2,'Cărămidă')
        q.block(u,v,5.12,.38,.5,.07,C_)
    # The tower
    H = 5.55                                     # the foot of the clock stage
    q.block(tu,tv,.08,tw+.24,tw+.24,.36,'Soclu')
    q.block(tu,tv,.65,tw,tw,1.,'Piatră rustică')
    q.block(tu,tv,(1.1+H+1.24)/2,tw-.06,tw-.06,H+.14,A)
    for f,L,k in laturi(q,tw-.06,tw-.06,tu,tv):
        for z,h,o in ((1.12,.1,.08),(3.3,.08,.05),(H,.1,.07),(H+1.24,.1,.1)):
            brau(f,L,z,h,o)
        for z in (1.09,H-.09):
            for i in range(18):
                u = (i+.5)*L/18-L/2
                f.tube((u-.055,-.1,z),(u+.055,-.1,z+.07),.026,C_,n=4)
        for s in (-1,1):
            f.block(s*(L/2-.1),-.02,(1.1+H+1.2)/2,.2,.05,H+.1,A)
        ceas(f,H+.63,.45)
        for u in (-.42,0.,.42) if k == 0 else (-.3,.3):
            geam(f,u,3.72,.22,1.05,.11,m='Geam adânc',k=.045,cruce=False)
        f.block(0,-.04,5.08,1.2,.08,.06,C_)
        arcada(f,-L/2,L/2,H+1.3,H+2.2,3,.14,.14,A,rotund=C_)
        f.block(0,.05,H+1.4,L,.08,.05,C_)
        for i in range(12):
            f.block((i+.5)*L/12-L/2,.05,H+1.34,.05,.05,.12,C_)
        console(f,L,H+2.36,.36,.2,.22)
    q.block(tu,tv,H+1.74,tw-.72,tw-.72,.96,'Geam adânc')
    q.block(tu,tv,H+2.27,tw-.04,tw-.04,.12,C_)
    frieze(q,tu,tv,[(H+2.32,tw+.7,tw+.7),(H+2.39,tw+.74,tw+.74)],'Stejar')
    frieze(q,tu,tv,[(H+2.39,tw+.78,tw+.78),(H+2.58,tw+.22,tw+.22),(H+4.7,.26,.26),(H+4.76,.12,.12)],T)
    r = Loc(q,tu,tv)
    for f,L,k in laturi(r,.1,.1):
        lucarna(f,0.,-tw/2-.06+.3*(tw/2)/2.12,H+2.58+.3,.5,.42,2.12/(tw/2),C_,T)
    lathe(q,tu,tv,[(H+4.7,.16),(H+4.8,.09),(H+4.92,.17),(H+5.04,.05),(H+5.4,.03),(H+6.2,.018)],'Alamă',8)
    # The entrance below the tower
    f = Loc(q,tu,tv-tw/2)
    for i in range(4):
        f.block(0,-.16-.1*(3-i),.035+.07*i,1.7+.16*(3-i),.34+.2*(3-i),.07,'Bordură')
    f.block(0,-.06,.72,1.5,.14,.9,C_)
    arch(f,0,-.14,.3,.8,.78,.4,'Geam cald',10)
    for r_ in (.4,.5):
        archivolt(f,0,-.2+.05*(r_ > .45),.68,r_,r_,.08,.1,C_,10)
    for s in (-1,1):
        lathe(f,s*.62,-.22,[(.26,.09),(.34,.09),(.36,.055),(.92,.05),(.96,.09),(1.04,.1)],C_,8)
    f.block(0,-.2,1.16,1.62,.36,.08,C_)
    for i in range(11):
        f.block((i-5)*.145,-.34,1.28,.05,.04,.16,C_)
    f.block(0,-.34,1.38,1.6,.07,.05,C_)
    for u in (-.42,0.,.42):
        geam(f,u,1.44,.3,.74,.15,m='Geam cald',k=.05,cruce=False,y=-.0)
    f.block(0,-.04,2.62,.52,.08,.5,C_)
    f.face([(.2*cos(i*tau/12),-.09,2.62+.2*sin(i*tau/12)) for i in range(12)],'Bronz')


p = city_parts()
q = Loc(p,*PN,BAZA,PA,KN)
palat(q)
p.draw('Palatul Navigației',0,0,0)
x, d, z = q.point(-1.1,-PD/2-.36+1.15,11.72)
tricolour('Drapel',x,d,z,.92,('26509e','f2c53d','c8322f'),-.35,vertical=True)
plots.reserve(*PN,PL+1.6,PD+1.8,PA,fixed=True)


group('12  •  Precista')
PR, PRA, KP = (7.6,13.9), .16, .1


def precista(q):
    """The fortified church of 1647: three apses, brick bands in the stone, loopholes under the eaves and the watch tower in the west."""
    S_, B, R = 'Piatra Precistei', 'Cărămidă', 'Șindrilă'
    def ocnite(f, L, z, h, n, m=B):
        """Blind arches between ribs of brick."""
        t = L/n
        for i in range(n):
            u = (i+.5)*t-L/2
            arch(f,u,-.1,z,t*.62,h,t*.31,'Tencuială crem',6)
            archivolt(f,u,-.3,z+h-t*.31,t*.31,t*.31,.3,.3,m,6)
    q.block(-1.,0,6.,22.,10.,12.,S_)
    for a,m in ((1.4,'Soclu'),(5.9,B),(9.4,B),(11.8,B)):
        q.block(-1.,0,a,22.4,10.4,.36,m)
    lathe(q,-12.,0,[(0.,5.),(12.,5.)],S_,12)
    for z in (1.4,5.9,9.4,11.8):
        lathe(q,-12.,0,[(z-.18,5.2),(z+.18,5.2)],'Soclu' if z < 2 else B,12)
    lathe(q,-3.,-5.,[(0.,3.6),(12.,3.6)],S_,12)
    for z in (1.4,5.9,9.4,11.8):
        lathe(q,-3.,-5.,[(z-.18,3.8),(z+.18,3.8)],'Soclu' if z < 2 else B,12)
    f = Loc(q,-1.,-5.)
    for u in (-6.6,4.2,7.6):
        geam(f,u,3.,1.1,2.6,.55,m='Geam cald',trim=B,k=.3,cruce=False)
        archivolt(f,u,-.3,8.,1.1,1.1,.3,.3,B,6)
    for i in range(9):
        u = -9.8+2.3*i
        if not -5.4 < u < 1.6:
            f.block(u,-.12,10.7,.42,.3,1.2,'reveal')
    for i in range(7):
        a = -pi*.92+i*pi*.84/6
        q.block(-3.+3.62*cos(a),-5.+3.62*sin(a),10.7,.5,.5,1.2,'reveal')
        a = pi*.62+i*pi*.8/6
        q.block(-12.+5.02*cos(a),5.02*sin(a),10.7,.5,.5,1.2,'reveal')
    geam(Loc(q,-3.,-8.6),0,3.2,1.1,2.6,.55,m='Geam cald',trim=B,k=.3,cruce=False)
    # The roof covers the nave and the apses in one sweep
    lathe(q,-12.,0,[(12.,5.9),(12.4,5.9),(17.,.1)],R,12)
    lathe(q,-3.,-5.,[(12.,4.5),(12.4,4.5),(16.,1.)],R,12)
    q.add([(-12.,-5.9,12.2),(10.4,-5.9,12.2),(10.4,5.9,12.2),(-12.,5.9,12.2),(-12.,0,17.4),(10.4,0,17.4)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],R)
    # The lantern over the nave
    q.block(-3.,0,17.,5.4,5.4,2.6,S_)
    lathe(q,-3.,0,[(18.,2.6),(22.6,2.6)],S_,8,pi/8)
    for z in (18.2,20.4,22.5):
        lathe(q,-3.,0,[(z-.16,2.8),(z+.16,2.8)],B,8,pi/8)
    for a in (-.75*pi,-.5*pi,-.25*pi):
        g = Loc(q,-3.+2.42*cos(a),2.42*sin(a),0.,a+pi/2)
        geam(g,0,18.8,.7,2.8,.35,m='Geam cald',trim=B,k=.18,cruce=False,pervaz=False)
    lathe(q,-3.,0,[(22.6,3.3),(23.,3.2),(25.4,.8),(26.2,.2)],R,8,pi/8)
    # The watch tower over the porch
    t = 7.6
    q.block(13.,0,11.5,t,t,23.,S_)
    for g,L,k in laturi(q,t,t,13.,0.):
        for z in (1.4,5.9,9.4,13.6,17.4,22.8):
            brau(g,L,z,.42,.2,'Soclu' if z < 2 else B)
        ocnite(g,L,14.2,2.8,3)
        for u in (-1.7,1.7):
            g.block(u,-.1,7.6,.4,.3,1.4,'reveal')
            g.block(u,-.1,11.4,.4,.3,1.4,'reveal')
        for u in (-1.5,1.5):
            geam(g,u,18.2,1.5,3.6,.75,m='reveal',trim=B,k=.3,cruce=False)
        for u in (-2.9,0.,2.9):
            g.block(u,-.1,22.2,.34,.3,.8,'reveal')
        if k == 0:
            geam(g,0,1.6,1.9,3.6,.95,m='Stejar',trim='Piatră caldă',k=.4,cruce=False,pervaz=False)
    lathe(q,13.,0,[(23.,6.6),(23.5,6.6),(26.4,3.),(29.,.3)],R,4,pi/4)
    for u,z in ((-3.,26.),(13.,28.8),(-12.,16.8)):
        q.block(u,0,z+1.2,.22,.22,2.6,'Alamă')
        q.block(u,0,z+1.7,1.2,.22,.22,'Alamă')


p = city_parts()
precista(Loc(p,*PR,plat(PR[1])+.03,PRA,KP))
p.draw('Biserica Precista',0,0,0)
plots.reserve(PR[0],PR[1],4.4,2.4,PRA,fixed=True)


group('13  •  Faleza și orașul')


def la(o):
    """A line o metres inland from the edge of the upper terrace."""
    return lambda d: buza(d)+o*mic(d)


lung = [-13.,-11.8,-10.6,-9.5,-8.3,-7.2,-5.2,-3.2,-1.5,0.,1.4]+adanc
fasie('Road bed',lung,la(-.15),la(5.75),6,zare('Pavaj'),-.05)
fasie('Continuous park',lung,la(5.45),lambda d: buza(d)+50.*mic(d),18,zare('Iarbă'),-.03,1.5)
fasie('Road bed',lung,la(8.8),la(9.7),2,zare('Asfalt'),.03)
fasie('Road bed',lung,la(.06),la(1.05),2,zare('Dale deschise'),.03)
fasie('Continuous park',lung,la(1.05),la(2.35),3,zare('Iarbă'),.045)
fasie('Road bed',lung,la(2.35),la(2.95),1,zare('Dale'),.055)
fasie('Road bed',lung,la(2.95),la(4.85),3,zare('Asfalt'),.03)
fasie('Road bed',lung,la(4.85),la(5.5),1,zare('Dale'),.055)
fasie('Road bed',adanc,lambda d: poala(d)-.75*mic(d),lambda d: poala(d)-.05*mic(d),1,zare('Dale roșcate'),.02)
town = bd.City('Galați',1445,near=10.,far=84.,top=.406,level=-.6,turn=.22,shrink=.42,cell=(8.6,7.),storey=.46,pitch=.34,street=.7,haze=AER[1::2],start=-13.)
town.base, town.size = plat, mic
town.ground = lambda x,d: teren(x,d)
FIRIDE = ('c98f6c','8fa7a0','c2a06a','a86f5c','8fa1b0','b98d6a','d9cdb8')


def bloc(w, l, n, tone, fir, s=.46):
    """A slab of flats from the seventies: loggias on the long sides, stair windows at the end, shops at street level."""
    b = city_parts()
    h = n*s
    perete = bd.facade(tone,.36,s,pane=(.5,.5),lit=.45)
    b.block(0,0,h/2,w,l,h,perete)
    b.block(0,0,h+.06,w+.1,l+.1,.14,'b9b2a8')
    for v in (-.28,.24):
        b.block(.05*w,v*l,h+.32,.46*w,.18*l,.46,'cfc8bc')
        b.block(.05*w,v*l,h+.57,.52*w,.2*l,.05,'9a948b')
    for v in (-.05,.4):
        b.vertical(-.2*w,v*l,h+.1,h+.62,.012,'iron',n=4)
        b.block(-.2*w,v*l,h+.52,.02,.22,.02,'iron')
    for sgn in (-1,1):
        for j in range(3):
            v = ((j+.5)/3-.5)*l*.96
            for i in range(1,n):
                b.block(sgn*(w/2+.11),v,i*s+.13,.22,l*.25,.2,fir if (i+j)%4 else 'e9e2d4')
                b.block(sgn*(w/2+.11),v,i*s+.02,.24,l*.26,.03,'b9b2a8')
            for e in (-1,1):
                b.block(sgn*(w/2+.11),v+e*l*.128,(s+h)/2,.22,.03,h-s,'cfc8bc')
    for i in range(1,n):
        # Bands of coloured mosaic on the narrow end
        b.block(0,-l/2-.012,i*s+.015,w,.03,.06,'cfc8bc')
        b.block(0,-l/2-.012,i*s+.26,.3,.03,.32,fir)
        b.block(0,-l/2-.02,i*s+.26,.2,.03,.24,'smoke' if i%3 else 'honey')
    b.block(0,-.02,.19,w+.5,l+.4,.38,'a79f96')
    b.block(0,-.02,.4,w+.7,l+.6,.05,'8f8b88')
    for i in range(int((w+.4)/.4)):
        b.face([(-w/2-.1+.4*i,-l/2-.225,.06),(-w/2+.2+.4*i,-l/2-.225,.06),(-w/2+.2+.4*i,-l/2-.225,.32),(-w/2-.1+.4*i,-l/2-.225,.32)],'Geam cald')
    return b


town.reserve(PR[0]+.3,PR[1],5.4,5.,PRA)
for i,(o,d,n,w,l,turn) in enumerate(((7.4,-8.6,4,1.8,5.4,.06),(7.6,-.6,8,1.8,4.6,.02),(7.6,7.2,10,1.8,4.6,-.02),(7.5,15.4,8,1.9,5.2,-.12),(7.4,24.,10,1.9,5.4,-.1),(7.4,33.,8,1.9,5.2,-.06),(7.4,42.4,10,1.9,5.4,-.02),
                                         (7.4,52.,9,1.9,5.2,.04),(7.2,62.4,8,1.9,5.,.08),(12.6,-5.2,8,1.8,5.,.1),(13.4,4.4,5,1.9,5.6,.05),(12.8,13.6,10,1.9,5.,-.08),(12.8,24.6,8,1.9,5.4,-.1),(12.8,37.,10,1.9,5.4,-.04),
                                         (18.4,-1.4,10,1.9,5.,.06),(19.,10.4,8,1.9,5.2,-.06))):
    k = mic(d)
    town.put(bloc(w,l,n,('e9e0d0','ded4c4','ecdfc8','dcd5ca','e5d9c6')[i%5],FIRIDE[i%7]),la(o)(d),d,turn,name=f'Bloc pe Faleză {i+1:02d}',scale=k,flood=0.)
town.put(bd.tv_tower(6.8,pods=1,pod=.5,wide=1.15),la(.9)(73.),73.,.2,name='Turnul de televiziune',flood=.25)
for d in range(25,84,2):
    # limes along the edge and the boulevard, planes by the water
    d += .4*(d%3)
    k = mic(d)
    for o,r in ((1.35,.48),(2.05,.44),(5.75,.44),(8.55,.42)):
        if abs(d-73.) > 1.6 or o > 3.:
            town.tree(la(o)(d),d+town.rng.uniform(-.3,.3),r*k*town.rng.uniform(.85,1.15))
    town.trees.append((mal(d)+.75*k,d,jos(d),.5*k*town.rng.uniform(.85,1.1)))
    if d%4 < 2:
        town.trees.append((poala(d)+.9*k,d+.8,teren(poala(d)+.9*k,d),.42*k*town.rng.uniform(.8,1.2)))
    town.spark(la(2.65)(d),d,1.9)
    town.sparks.append((mal(d)+.35*k,d,jos(d)+.8*k))
for u,top,r,abur in ((14.6,.381,.3,0.),(15.7,.366,.34,0.),(16.3,.374,.32,0.),(17.9,.361,.36,1.8),(19.3,.379,.3,0.)):
    # The steelworks behind the town
    x, z = lens.at(u,top,82.4)
    town.put(bd.chimney(z-plat(82.4),r=r*.42,steam=abur),x,82.4,0.,name=f'Combinatul siderurgic {u:.0f}',haze=.42,clear=.1)
for u,w,h in ((15.1,1.5,.9),(17.1,1.2,1.5),(18.7,1.3,1.)):
    b = city_parts()
    b.block(0,0,h/2,w,.7,h,'8f8682')
    b.block(.1*w,0,h+.2,.4*w,.4,.42,'7a6f6c')
    b.tube((-.4*w,-.2,.9*h),(.55*w,-.2,1.5*h),.06,'6d6562',n=5)
    town.put(b,lens.at(u,.39,81.2)[0],81.2,0.,name='Furnal',haze=.42,clear=.1)
town.fill(('estate','quarter','estate','quarter'),where=lambda x,d: x > buza(d)+(9.8 if d < 40. else 9.4)*mic(d),fit=True,roof=('flat','hip','flat'),slabs=(4,4,5,8,10),
          walls=('e8dcc6','d9c4a4','ddd6ca','cfae90','c4c0b6'),roofs=('8f8580','a65a41','7f7a78','8c4c3a'),lamps=0,lit=.4,parks=.1,leafy=1.3)
town.stats()


group('14  •  Docuri și șantier')
SANTIER = [(-9.,18.),(-12.6,14.2),(-19.,11.6),(-30.,9.8),(-52.,8.),(-52.,38.),(-34.,33.),(-24.,29.5),(-14.6,26.),(-9.6,21.4)]
for name,tone,shade in (('Grund de carenă','a4513d','873e2d'), ('Vopsea de carenă','2f5f86','244c6c'), ('Tablă ondulată','b9c3c4','98a4a6'), ('Tablă albastră','5d8399','47697d')):
    surface(name,tone,.62,texture=(shade,(2.4,2.4,2.4),.01))
surface('Spumă','a8c4d2',.5)
VOPSELE = ('d6d9da','2c333b','a23f33','4f6f8c','c7c2b6','3e4a44','e4e2dc','5a5d62','c98f3a')


def uscat(d):
    """The surface of the yard."""
    return apa(d)+.8


class Cala(Loc):
    """Axes that follow the slope of the slipway, or of the river."""
    def __init__(self, into, x, d, turn=0., scale=1., plan=uscat):
        super().__init__(into,x,d,0.,turn,scale)
        self.plan = plan

    def add(self, vs, fs, m):
        out = [self.point(*v) for v in vs]
        self.into.add([(x,d,z+self.plan(d)) for x,d,z in out],fs,m)


def pasi(points, step, inchis=False):
    """The same outline with its points at most a step apart."""
    out = []
    for (a,b),(c,e) in zip(points,points[1:]+(points[:1] if inchis else [])):
        n = max(1,round(hypot(c-a,e-b)/step))
        out += [(a+(c-a)*i/n,b+(e-b)*i/n) for i in range(n)]
    return out if inchis else out+points[-1:]


def dana(d):
    """The river side of the yard, as x over the depth."""
    return max(a+(c-a)*(d-b)/(e-b) for (a,b),(c,e) in zip(SANTIER,SANTIER[1:]+SANTIER[:1]) if b != e and min(b,e) <= d <= max(b,e))


def masina(p, x, d, turn, tone, z=None, k=1., taxi=False):
    """A small car with its nose at +u."""
    q = Loc(p,x,d,teren(x,d)+.03 if z is None else z,turn,k)
    q.block(0,0,.135,.6,.25,.13,tone)
    rings(q,[[(u*s+.02,v*t,w) for u,v in ((-.22,-.115),(.17,-.115),(.17,.115),(-.22,.115))] for w,s,t in ((.195,1.05,1.),(.29,.76,.86))],'smoke')
    q.block(-.0,0,.293,.28,.19,.012,tone)
    if taxi:
        q.block(-.02,0,.32,.09,.12,.04,'f4f1e8')
    for u in (-.19,.19):
        for s in (-1,1):
            q.tube((u,s*.09,.06),(u,s*.132,.06),.062,'Fier',n=6)
    for s in (-1,1):
        for u,m in ((.303,'curtain'),(-.303,'Vopsea roșie')):
            q.face([(u,s*.085-.03,.135),(u,s*.085+.03,.135),(u,s*.085+.03,.17),(u,s*.085-.03,.17)][::1 if u > 0 else -1],m)


def autobuz(p, x, d, turn, tone, z=None, k=1.):
    """A city bus."""
    q = Loc(p,x,d,teren(x,d)+.03 if z is None else z,turn,k)
    q.block(0,0,.2,1.9,.42,.24,tone)
    q.block(0,0,.42,1.88,.41,.22,'smoke')
    q.block(0,0,.56,1.9,.42,.08,'f4f1e8')
    q.block(-.3,0,.62,.7,.3,.05,'d8d5cc')
    for i in range(7):
        q.block(-.93+.31*i,0,.42,.03,.425,.22,'f4f1e8')
    for u in (-.55,.6):
        for s in (-1,1):
            q.tube((u,s*.16,.08),(u,s*.215,.08),.085,'Fier',n=7)
    q.block(.953,0,.5,.01,.3,.05,'amber')


def camion(p, x, d, turn, tone, box, z, k=1.):
    q = Loc(p,x,d,z,turn,k)
    q.block(.55,0,.26,.34,.36,.4,tone)
    q.block(.6,0,.36,.26,.37,.14,'smoke')
    q.block(-.2,0,.31,1.1,.38,.42,box)
    q.block(-.05,0,.08,1.4,.3,.05,'Fier')
    for u in (-.6,-.4,.55):
        for s in (-1,1):
            q.tube((u,s*.12,.08),(u,s*.19,.08),.08,'Fier',n=6)


def nivel(q, u, z, l, b, h, m='fbf8f0', pas=.24, sticla=('cool','Geam cald','cool','curtain','honey'), stres=.05, v=0.):
    """One deck of a ship's house with its windows. Returns the height of the next deck."""
    q.block(u,v,z+h/2,l,b,h,m)
    q.block(u,v,z+h,l+2*stres,b+2*stres,.03,'f1ede2')
    for f,L,k in laturi(Loc(q,u,v,z),l,b):
        n = max(1,round(L/pas))
        for i in range(n):
            a, w = (i+.5)*L/n-L/2, .33*L/n
            f.face([(a-w,-.008,.34*h),(a+w,-.008,.34*h),(a+w,-.008,.82*h),(a-w,-.008,.82*h)],paint.choice(sticla))
    return z+h+.015


def coca(q, L, B, H, jos, sus, *, fund=-.06, prova=.4, pupa=.8, elan=.05, sa=.35, punte='8f6a55', parapet=.07, n=14):
    """A hull along u with its bow at +u: one paint below the water line w = 0, another above it, and a deck inside a bulwark."""
    def contur(z, k, e, val=0.):
        half = []
        for i in range(n+1):
            t = i/n
            s = max(0.,(t-1+prova)/prova)
            b = .5*B*k*(pupa+(1-pupa)*neted(t/.2))*(1-s**2.3)**.8
            half.append(((t-.5)*L+e*L*s*s,b,z+val*(s**3+.2*max(0.,1-t/.2))))
        return [(u,-b,w) for u,b,w in half]+[(u,b,w) for u,b,w in half[-2::-1]]
    rings(q,[contur(fund,.86,-.03),contur(0.,.96,-.01)],jos)
    rings(q,[contur(0.,.96,-.01),contur(.55*H,.99,.4*elan,.5*sa*H),contur(H,1.,elan,sa*H)],sus,caps=False)
    interior = contur(H-parapet,.93,elan-.012,sa*H)
    rings(q,[contur(H,1.,elan,sa*H),contur(H,.94,elan-.008,sa*H),interior],sus,caps=False)
    q.face(interior,punte)


def carena(q):
    """A hull on the slipway, still in red primer, with scaffolding along the side that the camera sees."""
    s = -1 if cos(q.turn) > 0 else 1
    for i in range(12):
        q.block(-4.5+.8*i,0,.12,.34,1.2,.26,'Beton')
    c = Loc(q,0,0,.66)
    coca(c,9.8,1.96,1.1,'Grund de carenă','Grund de carenă',fund=-.42,prova=.34,pupa=.86,sa=.42,punte='8a4636')
    c.tube((4.1,0,-.2),(5.05,0,-.16),.24,'Grund de carenă',.13,n=9)
    c.tube((5.05,0,-.16),(5.2,0,-.15),.13,'Grund de carenă',.03,n=9)
    c.block(.4,s*.955,.16,8.2,.03,.06,'f1ede2')
    for i in range(3):
        c.block(2.1-1.75*i,0,1.18,1.36,1.25,.24,('8a4636','Vopsea de carenă','8a4636')[i])
    c.block(-3.65,0,1.5,1.35,1.5,.95,'Grund de carenă')
    c.block(-3.6,0,2.2,1.1,1.3,.46,'Tablă ondulată')
    for i in range(5):
        c.block(-3.6-.5+.25*i,s*.655,2.24,.13,.02,.2,'Fier')
        c.block(-3.65-.52+.26*i,s*.755,1.6,.14,.02,.2,'Fier')
    for i in range(12):
        u = -4.6+.78*i
        v = s*(1.2 if u < 1.8 else 1.2-.22*(u-1.8))
        q.vertical(u,v,0,2.05,.014,'d9b25a',n=4)
        q.vertical(u,v+s*.24,0,2.05,.014,'d9b25a',n=4)
        if i < 11:
            for z in (.62,1.1,1.6):
                q.block(u+.39,v+s*.1,z,.8,.24,.025,'c79a62')
            q.tube((u,v+s*.24,(.0,1.1)[i%2]),(u+.78,v+s*.24,(1.1,.0)[i%2]),.01,'d9b25a',n=3)
    # Welders at work
    for u,z in ((-2.6,1.2),(.9,.8),(3.1,1.7)):
        q.block(u,s*1.02,z,.05,.05,.05,bd._spark('bfe2ff',16.))


def sectiune(q, w, l, h, m='Grund de carenă'):
    """A block of the next hull, open at the top, its ribs still showing."""
    q.block(0,0,.14,w,l,.1,m)
    for s in (-1,1):
        q.block(s*(w/2-.03),0,h/2+.1,.05,l,h,m)
        q.block(0,s*(l/2-.03),h/2+.1,w,.05,h,m)
    n = round(w/.2)
    for i in range(1,n):
        q.block(-w/2+w*i/n,0,.45*h+.1,.025,l-.1,.8*h,'8a4636')
        q.block(-w/2+w*i/n,-l/2-.015,h/2+.1,.03,.04,h,'8a4636')
    for s in (-1,1):
        q.block(s*.35*w,0,.05,.16,l,.1,'Beton')


def hala(q, w, l, h, m='Tablă albastră', porti=2):
    """A building hall under a low barrel roof, with sliding doors as tall as the wall."""
    bolta = [(.5*w*cos(i*pi/12),h+.17*w*sin(i*pi/12)) for i in range(13)]
    polygon(q,[(-w/2,0),(w/2,0)]+bolta,-l/2,l,m)
    for (a,b),(c,e) in zip(bolta,bolta[1:]):
        q.face([(a*1.03,-l/2-.1,b+.03),(a*1.03,l/2+.1,b+.03),(c*1.03,l/2+.1,e+.03),(c*1.03,-l/2-.1,e+.03)],'Tablă ondulată')
    for f,L,k in laturi(q,w,l):
        if k:
            for i in range(round(L/.5)):
                u = (i+.5)*L/round(L/.5)-L/2
                f.face([(u-.17,-.012,.62*h),(u+.17,-.012,.62*h),(u+.17,-.012,.88*h),(u-.17,-.012,.88*h)],paint.choice(('smoke','Geam cald','cool')))
            continue
        t = .92*L/porti
        for j in range(porti):
            u = (j-(porti-1)/2)*t
            f.block(u,-.03,.46*h,.9*t,.06,.92*h,('Tablă ondulată','e3a23a')[j%2])
            for i in range(1,6):
                f.block(u+(i/6-.5)*.9*t,-.065,.46*h,.03,.02,.92*h,'8d9a9c')
            f.block(u,-.07,.74*h,.8*t,.02,.1*h,'honey')
        f.block(0,-.05,h+.03,L,.08,.07,'f1ede2')


def pilon(p, x, d, z, h):
    """A light mast of the yard."""
    p.vertical(x,d,z,z+h,.035,'8d9a9c',.02,n=5)
    p.block(x,d,z+h,.34,.12,.08,'5a5d62')
    for s in (-1,1):
        p.block(x+s*.1,d-.05,z+h-.05,.12,.06,.05,bd._spark('ffe6c0',10.))


p = city_parts()
way = pasi(SANTIER,1.4,True)
rings(p,[[(x,d,apa(d)+z) for x,d in way] for z in (-.6,.8)],'Beton vechi',caps=False)
p.draw('Quay coping',0,0,0)
panza('Quay coping',[[(-40.+(dana(d)+40.)*i/14,d,uscat(d)) for i in range(15)] for d in [9.85+.64*i for i in range(35)]],'Beton')
p = city_parts()
for (a,b),(c,e) in zip(way,way[1:]+way[:1]):
    # A kerb with fenders hanging from it
    if max(b,e) < 25. and min(a,c) > -28.:
        n = hypot(c-a,e-b)
        q = Cala(p,(a+c)/2,(b+e)/2,atan2(e-b,c-a))
        q.block(0,-.12,.03,n,.24,.1,'Bordură')
        q.block(0,.05,-.3,.12,.1,.42,'Fier')
SLIP = pi+.72
c = Cala(p,-16.4,18.7,SLIP)
carena(c)
for s in (-1,1):
    c.block(.2,s*2.32,.015,11.6,.12,.04,'Fier')
    c.block(.2,s*2.32,.004,11.8,.4,.02,'Bordură')
for u,h,w in ((1.9,5.2,4.64),(-3.3,4.7,4.64)):
    x, d, _ = c.point(u,0,0)
    bd.put(bd.gantry(h,w,tone='dda43a',trolley='c9402f'),'Macara portal',x,d,uscat(d)+.03,SLIP-pi/2,haze=.03)
bd.put(bd.crane(4.1,'slewing',tone='4b7ea0'),'Macara de cheu',-10.6,18.,uscat(18.),2.5,haze=.03)
for x,d,a,w,l,h in ((-13.4,15.8,.4,1.3,.9,.62),(-21.6,13.,.2,1.5,1.,.7),(-13.6,24.2,-.6,1.2,.9,.6)):
    sectiune(Cala(p,x,d,a),w,l,h,'Grund de carenă' if w > 1.25 else 'Tablă ondulată')
for x,d,a in ((-12.2,16.6,.5),(-15.2,13.9,.4),(-23.2,20.,.1)):
    q = Cala(p,x,d,a)
    for i in range(5):
        q.block(0,0,.05+.07*i,.9-.05*(i%2),.5,.045,('8a4636','6f5a50','9a5538')[i%3])
hala(Cala(p,-22.4,27.,.12),7.4,3.4,1.75,porti=3)
hala(Cala(p,-15.9,25.,-.24),3.2,1.7,.95,'Tencuială albă',2)
for x,d in ((-11.7,15.3),(-19.4,12.6),(-13.,22.6),(-20.,24.2)):
    pilon(p,x,d,uscat(d),2.9)
camion(p,-14.6,14.9,.45,'e3a23a','Tablă ondulată',uscat(14.9))
camion(p,-11.6,20.3,2.,'c9402f','6f5a50',uscat(20.3))
p.draw('Șantierul naval',0,0,0)


group('15  •  Vase')


def siaj(q, L, B):
    """Two flat bow waves and a line of foam astern."""
    for s in (-1,1):
        for e,z in (([(.48*L,.2*B),(.44*L,.52*B),(-.4*L,1.5*B),(-.42*L,1.32*B)],.03),([(-.5*L,.3*B),(-.52*L,.5*B),(-1.2*L,1.*B),(-1.18*L,.82*B)],.028)):
            v = [(u,s*w,z) for u,w in e]
            q.face(v if s > 0 else v[::-1],'Spumă')
    q.face([(-1.05*L,-.12*B,.026),(-.5*L,-.24*B,.026),(-.5*L,.24*B,.026),(-.95*L,.14*B,.026)],'Spumă')


def balustrada(q, u0, u1, v, z, n, m='f1ede2'):
    """A ship's railing."""
    for w in (z+.05,z+.1):
        q.block((u0+u1)/2,v,w,u1-u0,.008,.008,m)
    for i in range(n+1):
        q.block(u0+(u1-u0)*i/n,v,z+.05,.008,.008,.1,m)


def croaziera(q):
    """A river cruiser with two decks of cabins and a sun deck."""
    coca(q,7.4,1.02,.32,'2c333b','fbf8f0',pupa=.92,prova=.17,sa=.3,elan=.02,punte='c9b08a',parapet=.03,n=18)
    for s in (-1,1):
        q.block(-.4,s*.512,.2,6.2,.01,.05,'Vopsea de carenă')
    z = nivel(q,-.2,.32,6.3,.96,.25,pas=.2,sticla=('smoke','Geam cald','cool','honey','smoke'))
    z = nivel(q,-.25,z,6.,.94,.25,pas=.2,sticla=('Geam cald','smoke','honey','cool','smoke'))
    for s in (-1,1):
        balustrada(q,-3.2,2.7,s*.46,z,24)
    q.block(-1.2,0,z+.25,2.,.74,.02,'Vopsea de carenă')
    for u in (-2.1,-1.2,-.3):
        for s in (-1,1):
            q.vertical(u,s*.34,z,z+.25,.01,'f1ede2',n=4)
    for i in range(8):
        q.block(.15+.2*i,.18*(-1)**i,z+.04,.13,.09,.05,('e3a23a','f1ede2')[i%2])
    nivel(q,2.35,z,.5,.6,.2,pas=.16,sticla=('smoke',))
    q.vertical(2.2,0,z+.2,z+.62,.012,'f1ede2',n=4)
    q.block(-2.7,0,z+.12,.5,.5,.24,'fbf8f0')
    q.vertical(-3.35,0,z,z+.4,.008,'f1ede2',n=3)
    for i,m in enumerate(('26509e','f2c53d','c8322f')):
        q.face([(-3.36-.1*i,0,z+.24),(-3.46-.1*i,0,z+.24),(-3.46-.1*i,0,z+.4),(-3.36-.1*i,0,z+.4)],m)
        q.face([(-3.36-.1*i,.004,z+.4),(-3.46-.1*i,.004,z+.4),(-3.46-.1*i,.004,z+.24),(-3.36-.1*i,.004,z+.24)],m)
    siaj(q,7.4,1.02)


def impingator(q):
    """A pusher: a floating engine room with a bridge high enough to look across its barges."""
    coca(q,2.1,1.,.3,'2c333b','Vopsea de carenă',pupa=.95,prova=.14,sa=.1,elan=0.,punte='6f8f72',parapet=.05)
    for s in (-1,1):
        q.block(1.03,s*.3,.3,.1,.14,.56,'2c333b')
    z = nivel(q,-.12,.27,1.45,.78,.26,pas=.2)
    z = nivel(q,.02,z,1.,.68,.24,pas=.2)
    z = nivel(q,.12,z,.56,.6,.26,pas=.14,sticla=('smoke',))
    for s in (-1,1):
        q.vertical(-.6,s*.22,.8,1.24,.07,'c4442f',.06,n=8)
        q.vertical(-.6,s*.22,1.24,1.3,.062,'2c333b',n=8)
    q.vertical(.0,0,z,z+.42,.014,'f1ede2',n=4)
    q.block(.0,0,z+.24,.03,.3,.03,'f1ede2')
    q.block(.0,0,z+.43,.03,.03,.03,bd._spark('ffe2b0',7.))


def barja(q, marfa=None, L=3.2, B=1., H=.34):
    """A dumb barge with raked ends. The ore for the steelworks lies in heaps, an empty one rides higher."""
    lift = 0. if marfa else .1
    rings(q,[[(s*a,t*b,z+lift) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for a,b,z in ((L/2-.36,B/2-.03,-.18),(L/2-.02,B/2,.1),(L/2,B/2,H))],'7a4a3e' if marfa else '3f5a50')
    z = H+lift
    for s in (-1,1):
        q.block(0,s*.42*B,z+.05,L-.5,.04,.12,'9a5538')
        q.block(s*(L/2-.25),0,z+.05,.04,.84*B,.12,'9a5538')
    q.block(0,0,z-.0,L-.54,.8*B,.02,'2c333b')
    if marfa:
        for u in (-.84,0.,.84):
            lathe(q,u,0,[(z,.44),(z+.13,.3),(z+.24,.13),(z+.27,.02)],marfa,9,u,stretch=.9)


def convoi(q):
    for i in range(2):
        for s in (-1,1):
            barja(Loc(q,2.68+3.22*i,s*.51,0.),('7b3b2c','7b3b2c','3a3a3d','7b3b2c')[2*i+(s > 0)])
    impingator(q)
    siaj(Loc(q,3.,0,0),8.,1.7)


def lotca(q, L=1.6, B=.38, pescar=True):
    """The black boat of the Danube fishermen, pointed and raised at both ends."""
    n = 10
    def contur(z, k, e):
        half = [((i/n-.5)*L*e,.5*B*k*sin(pi*i/n)**.75,z+.2*abs(2*i/n-1)**3.2) for i in range(n+1)]
        return [(u,-b,w) for u,b,w in half]+[(u,b,w) for u,b,w in half[-2:0:-1]]
    rings(q,[contur(-.05,.6,.86),contur(.05,.92,.96),contur(.17,1.,1.)],'2a2826',caps=False)
    rings(q,[contur(.17,1.,1.),contur(.17,.86,.95),contur(.06,.7,.86)],'8d6a48',caps=False)
    q.face(contur(.06,.7,.86),'6e5138')
    for u in (-.36,.0,.36):
        q.block(u,0,.14,.09,.3,.02,'a9835a')
    for s in (-1,1):
        q.tube((-.1,s*.12,.2),(-.42,s*.66,.03),.012,'c9a476',n=4)
        q.face([(-.4,s*.6,.045),(-.5,s*.72,.03),(-.46,s*.76,.03),(-.36,s*.64,.045)][::s],'c9a476')
    lathe(q,.5,0,[(.1,.1),(.17,.09),(.22,.03)],'9aa08a',7)
    if pescar:
        q.vertical(-.1,0,.15,.42,.05,'3f5a78',.066,n=6)
        q.vertical(-.1,0,.42,.52,.034,'c1845a',.04,n=6)
        q.vertical(-.1,0,.5,.55,.08,'c9b06a',.03,n=7)
        for s in (-1,1):
            q.tube((-.1,s*.06,.38),(-.16,s*.17,.24),.02,'3f5a78',n=4)
        q.block(.02,0,.17,.26,.12,.06,'4a4a44')


def bac(q):
    """The car ferry to the village on the far bank."""
    rings(q,[[(s*a,t*b,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for a,b,z in ((1.5,.62,-.1),(1.8,.66,.06),(1.86,.66,.24))],'3f6b52')
    q.block(0,0,.25,3.7,1.3,.02,'7a7c80')
    for s in (-1,1):
        q.block(0,s*.66,.32,3.2,.03,.14,'f1ede2')
        q.face([(s*1.84,-.5,.24),(s*2.3,-.44,.4),(s*2.3,.44,.4),(s*1.84,.5,.24)][::s],'9aa08a')
        q.face([(s*1.84,-.5,.22),(s*2.3,-.44,.38),(s*2.3,.44,.38),(s*1.84,.5,.22)][::-s],'9aa08a')
    z = nivel(q,.1,.26,1.,.26,.36,pas=.24,v=.5)
    nivel(q,.1,z,.6,.3,.26,pas=.14,sticla=('smoke',),v=.48)
    q.vertical(.1,.5,.9,1.4,.012,'f1ede2',n=4)
    for i,(u,v) in enumerate(((-1.2,-.36),(-.45,-.38),(.3,-.36),(1.05,-.38),(-1.15,.02),(-.4,.04),(1.2,.06))):
        masina(q,u,v,0.,VOPSELE[(3*i+2)%9],.26,.95)
    siaj(q,3.7,1.2)


def aprovizionare(q):
    """A supply vessel for the oil fields at sea, fitting out along the quay."""
    coca(q,6.4,1.36,.62,'Grund de carenă','Vopsea de carenă',pupa=.97,prova=.3,sa=.75,elan=.04,punte='6f8f72')
    z = nivel(q,1.72,.6,1.7,1.12,.4,pas=.26)
    z = nivel(q,1.7,z,1.35,1.04,.32,pas=.24)
    z = nivel(q,1.72,z,.95,1.14,.32,pas=.17,sticla=('smoke','smoke','cool'))
    q.vertical(1.5,0,z,z+.72,.025,'f1ede2',.012,n=5)
    q.block(1.5,0,z+.36,.05,.42,.04,'f1ede2')
    q.block(1.5,0,z+.56,.04,.24,.03,'f1ede2')
    q.block(1.5,0,z+.74,.04,.04,.04,bd._spark('ffe2b0',7.))
    for s in (-1,1):
        q.block(.72,s*.4,1.1,.26,.2,.9,'e3a23a')
        q.block(.72,s*.4,1.58,.2,.15,.1,'2c333b')
        q.block(1.3,s*.6,1.36,.52,.12,.14,'e0702e')
    for i,m in enumerate(('c4442f','f1ede2','3f6b52','e3a23a')):
        q.block(-.5-.62*i,-.3+.6*(i%2),.72,.56,.42,.3,m)
    q.tube((-2.3,.4,.55),(-2.3,.4,1.35),.05,'e3a23a',n=6)
    q.tube((-2.3,.4,1.35),(-1.35,.1,1.75),.032,'e3a23a',n=5)
    q.tube((-1.35,.1,1.75),(-1.35,.1,.95),.006,'Fier',n=3)


def plutitor(name, build, x, d, turn, haze=0., k=1.):
    """Something afloat. It lies on the slope of the river."""
    p = city_parts()
    build(Cala(p,x,d,turn,k,lambda d: apa(d)+.02))
    if haze:
        bd.put(p,name,0,0,0,haze=haze)
    else:
        p.draw(name,0,0,0)


plutitor('Vas de croazieră',croaziera,.7,36.4,pi+.8,.05,.96)
plutitor('Convoi de barje',convoi,-6.6,36.6,pi-.42,.06,.9)
plutitor('Bac',bac,2.8,46.6,pi+.12,.1,.72)
plutitor('Navă de aprovizionare',aprovizionare,-16.7,11.5,pi+.386)
plutitor('Remorcher',impingator,-12.1,-4.85,1.087,0.,1.05)
plutitor('Barjă la cheu',barja,-18.2,-7.65,.2375,0.,1.1)
plutitor('Lotcă',lotca,-9.6,7.4,.5,0.,1.)
plutitor('Lotcă mică',lambda q: lotca(q,pescar=True),-15.6,2.4,2.6,0.,1.)


group('16  •  Lunca Dunării')
LUNCA = 46.,.12,125.,.5
lunca = bd.City('Lunca',1829,near=46.,far=125.,top=ZARE,level=apa(46.)+.3,turn=.4,shrink=.4,cell=(9.4,6.4),storey=.42,pitch=.32,street=.1,warp=.24,haze=LUNCA[1::2],paint=79.)
lunca.base = lambda d: apa(d)+.32*mic(d)
lunca.ground = lambda x,d: lunca.base(d)
vest = curba((47.,-3.),(49.5,-9.),(54.5,-16.),(61.,-24.),(69.,-34.),(80.,-48.),(96.,-70.))
verde, nisip, stuf = (zare(m,LUNCA,.12) for m in ('Iarbă de luncă','Nisip','Stuf'))


def ses(d):
    """One row across the flood plain, from bank to bank."""
    a, b, k = vest(d), limba(d), mic(d)
    e = min(.45*(b-a),2.2*k)
    xs = [a-.4*k,a,a+.3*e,a+e]+[a+e+(b-a-2*e)*i/26 for i in range(1,26)]+[b-e,b-.3*e,b,b+.4*k]
    zs = [-.2,.03,.17,.27]+[.27]*25+[.27,.17,.03,-.2]
    return [(x,d,apa(d)+z*k) for x,z in zip(xs,zs)]


panza('Plain',[ses(d) for d in [47.02,47.2,47.5,48.,48.6,49.4]+[50.4+1.3*i for i in range(24)]],verde)
p = city_parts()
tarm = [(x,lunca_nord(-x)) for x in (-22.,-19.,-16.,-13.,-10.,-8.,-6.,-4.4)]+[(-3.,46.9)]+[(limba(d),d) for d in (48.,49.4,51.,53.,56.,59.)]
profil(p,bd._walk(tarm,1.),((-1.1,-.14),(-.5,-.01),(.1,.07),(.9,.2)),apa,(nisip,)*3)
p.draw('Shore',0,0,0)


def balta(x, d, w, l, turn, seed):
    """A shallow lake with a belt of reeds."""
    r = Random(seed)
    w, l, n = w/2, l/2, 26
    wave = [1.+.16*sin(2.*i*tau/n+seed)+.09*sin(5.*i*tau/n+2.*seed) for i in range(n)]
    def at(i, g, z):
        a = i*tau/n
        u, v = w*g*wave[i%n]*cos(a), l*g*wave[i%n]*sin(a)
        a, b = x+u*cos(turn)-v*sin(turn), d+u*sin(turn)+v*cos(turn)
        return a, b, lunca.base(b)+z
    p = city_parts()
    p.face([at(i,1.,.015) for i in range(n)],departe)
    p.draw('Balta',0,0,0)
    p = city_parts()
    for i in range(n):
        for g,h in ((1.02,0.),(1.16,.07)):
            q = [at(i,g,h),at(i+1,g,h),at(i+1,g+.14,.07 if not h else .0),at(i,g+.14,.07 if not h else .0)]
            p.face([q[0],q[3],q[2],q[1]],stuf)
        for _ in range(int(9*(w+l)/n*3)):
            # Reeds stand in tufts at the edge
            g, a = r.uniform(.97,1.26), i+r.random()
            u, v = w*g*wave[i]*cos(a*tau/n), l*g*wave[i]*sin(a*tau/n)
            b, c = x+u*cos(turn)-v*sin(turn), d+u*sin(turn)+v*cos(turn)
            h, k = r.uniform(.16,.34)*mic(d)*1.5, .05*mic(d)
            z = lunca.base(c)
            for e in (-1,0,1):
                t = r.uniform(-.06,.06)
                p.face([(b+e*k-.02,c,z),(b+e*k+.02,c,z),(b+e*k+t,c,z+h)],stuf)
    p.draw('Stuf',0,0,0)
    lunca.reserve(x,d,2.5*w,2.5*l,turn)


BALTI = ((-11.4,54.4,5.6,2.,.5,1),(-21.6,65.4,7.6,2.4,.5,2),(-4.8,63.6,4.4,1.8,.2,3),(-13.4,70.4,6.,2.,.3,4))
for lac in BALTI:
    balta(*lac)
SAT = -.9,52.6                                             # the village at the landing, opposite the palace
lunca.put(bd.church(3.,1,wall='white',trim='stone',head='needle',cap='zinc',roof='zinc',storeys=3,clock=False),-2.2,54.6,.5,name='Biserica din I.C. Brătianu',flood=.25)
soarta = Random(31)


def feluri(x, d):
    if hypot((x-SAT[0])/3.4,(d-SAT[1]-1.)/3.4) < 1.:
        return 'villas'
    margine = min(d-lunca_nord(-x) if x < 0 else 99.,limba(d)-x)
    return soarta.choices(('field','copse','village'),(.42,.58,0.) if margine < 5. else (.8,.17,.03))[0]


for i in range(150):
    # Willows and poplars hug both banks
    t = lunca.rng.random()
    if i < 84:
        x = -4.6-34.*t**1.4
        d = lunca_nord(-x)+lunca.rng.uniform(.5,1.7)
        if abs(x+9.) < 1.6:
            continue
    else:
        d = 49.6+34.*t
        x = limba(d)-lunca.rng.uniform(.4,1.3)*mic(d)
    lunca.tree(x,d,lunca.rng.uniform(.34,.62)*mic(d)*1.35)
lunca.fill(kinds=feluri,where=lambda x,d: pe_lunca(x,d,1.5),fit=True,paving='8d9560',lamps=0,glow=.12,roofs=('a65a41','8c4c3a','74504a','8f8a86'),walls=('efe6d6','e6d3b0','d9b48e'),
           trees=('6b7f4e','8a9a62','566f43','9ba873'),crops=('8a9a54','c9b46a','a9a85a','6f8a4c','9aa765'),leafy=1.1)
lunca.stats()


def starc(p, x, d, z, h, turn, m='f4f1e8'):
    """A heron, still on its long legs."""
    q = Loc(p,x,d,z,turn)
    for u in (-.04,.04):
        q.tube((u*h,0,0),(u*h*.6,0,.42*h),.012*h,'3a3d3c',n=3)
    rings(q,[[(h*(u+a*w),h*w*c,h*z_) for a,c in ((-1,0),(0,-.7),(1,0),(0,.7))] for u,w,z_ in ((-.06,.05,.4),(-.03,.17,.5),(.03,.15,.6),(.09,.06,.68))],m)
    line = [(.1,.66),(.2,.78),(.13,.9),(.17,.99)]
    for (a,b),(c,e) in zip(line,line[1:]):
        q.tube((a*h,0,b*h),(c*h,0,e*h),.032*h,m,.026*h,n=4)
    q.tube((.17*h,0,.985*h),(.36*h,0,.95*h),.022*h,'d9a13a',.004*h,n=3)


p = city_parts()
for i,(x,d) in enumerate(((-7.9,54.6),(-9.4,53.2),(-13.6,53.9),(-3.3,62.4),(-8.6,48.6),(-10.2,49.6),(1.1,51.4),(.2,48.6))):
    starc(p,x,d,apa(d)+(.28 if i < 4 else .02)*mic(d),.62,(.3,2.8,.5,2.6)[i%4])
bd.put(p,'Stârci',0,0,0,haze=.14)


group('17  •  Munții Măcin')
bd.mountains('Munții Măcin',[(-31,.5),(-26,.7),(-22.4,1.),(-20.6,1.45),(-18.8,1.2),(-16.2,1.75),(-14.6,1.5),(-13,1.95),(-11.4,1.5),(-9.8,2.05),(-8.7,2.35),(-7.8,1.75),(-6.6,1.95),
    (-5.2,1.35),(-3.6,1.1),(-2.2,.6),(-.6,.35),(1.4,.12),(4.,.05),(31.,.02)],158.,ZARE+.001,haze=.5,rugged=1.,sky=.14,rock=('a08f86','7d6f70'),cover=('8a8a66','9c9468'),treeline=.2,seed=12,detail=1.1)


group('18  •  Podul de la Brăila')


def pod(b, L, h, w):
    """Two towers, grey below and red above, and a deck on slender cables."""
    a, road = .5*L, .27*h
    b.block(0,0,road,1.9*L,w,.05*h,'9aa2ab')
    for s in (-1,1):
        for y in (-w/2,w/2):
            b.block(s*a,y,.32*h,.05*h,.05*h,.64*h,'b3b1b0')
            b.block(s*a,y,.82*h,.05*h,.05*h,.36*h,'c4473a')
        for z in (.36,.66,.97):
            b.block(s*a,0,z*h,.05*h,w,.05*h,'c4473a' if z > .5 else 'b3b1b0')
    for y in (-w/2,w/2):
        line = [(a*(i/9-1),road+.07*h+(h-road-.07*h)*(i/9-1)**2) for i in range(19)]
        for (u,z),(v,t) in zip(line,line[1:]):
            b.tube((u,y,z),(v,y,t),.011*h,'8f98a2',n=4)
            b.tube((u,y,road),(u,y,z),.004*h,'a5adb5',n=3)
        for s in (-1,1):
            b.tube((s*a,y,h),(s*1.86*a,y,road),.011*h,'8f98a2',n=4)
    for s in (-1,1):
        b.block(s*a,-w/2,1.02*h,.03*h,.03*h,.03*h,bd._spark('ff4a30',9.))


b = city_parts()
(x,z), d = lens.at(2.1,ZARE+.0015,121.), 121.
pod(b,5.4,2.25,.3)
bd.put(b,'Podul de la Brăila',x,d,z,.06,haze=.3,paint=True)


group('19  •  Cartierul portului')
ZIDURI = ('Tencuială crem','Tencuială ocru','Tencuială albă','Tencuială roz','Tencuială gri','Tencuială crem','Tencuială verde','Tencuială albastră','Tencuială cărămizie','Tencuială albă')
TABLE = ('Tablă gri','Tablă roșie','Țiglă','Tablă maro','Țiglă veche','Tablă gri','Țiglă','Tablă verde')
RAME = ('Tencuială albă','Piatră caldă','Tencuială albă','Dale deschise')
PANZE = ('a8443a','Pânză','3f6b52','c9a45c','Pânză','39607a')


def fereastra(f, u, z, w, h, rama, detaliu, fronton=0):
    """A casement window with a fanlight, a sill and a small cornice or pediment."""
    def pan(a, b, c, e, y, m):
        f.face([(a,y,c),(b,y,c),(b,y,e),(a,y,e)],m)
    k, sticla = .045, paint.choice(STICLA)
    pan(u-w/2-k,u+w/2+k,z-k,z+h+k,-.012,rama)
    if detaliu < 2:
        pan(u-w/2,u+w/2,z,z+h,-.02,sticla)
        return
    for a,b,c,e in ((-.5,-.05,0.,.66),(.05,.5,0.,.66),(-.5,.5,.73,1.)):
        pan(u+a*w,u+b*w,z+c*h,z+e*h,-.02,sticla)
    f.block(u,-.045,z-.045,w+.16,.09,.04,rama)
    f.block(u,-.05,z+h+.075,w+.17,.1,.035,rama)
    if fronton == 1:
        polygon(f,[(u-w/2-.09,z+h+.09),(u+w/2+.09,z+h+.09),(u,z+h+.09+.34*w)],-.09,.09,rama)
    elif fronton == 2:
        polygon(f,[(u+(w/2+.09)*cos(i*pi/6),z+h+.09+.3*w*sin(i*pi/6)) for i in range(7)],-.09,.09,rama)


def balcon(f, u, z, w):
    """A stone slab on two consoles with a railing of cast iron."""
    f.block(u,-.13,z,w,.27,.05,'Dale deschise')
    for s in (-1,1):
        f.block(u+s*w*.36,-.08,z-.07,.05,.16,.1,'Dale deschise')
        f.block(u+s*(w/2-.01),-.13,z+.2,.014,.25,.014,'Fier')
    f.block(u,-.255,z+.2,w,.016,.018,'Fier')
    n = round(w/.055)
    for i in range(n+1):
        a = u+w*(i/n-.5)
        f.face([(a-.006,-.255,z+.02),(a+.006,-.255,z+.02),(a+.006,-.255,z+.2),(a-.006,-.255,z+.2)],'Fier')


def copertina(f, u, z, w, tesatura, out=.3):
    """The striped awning of a shop."""
    n = max(3,round(w/.13))
    for i in range(n):
        a, b = u+w*(i/n-.5), u+w*((i+1)/n-.5)
        m = tesatura if i%2 else 'Pânză'
        f.face([(a,-out,z-.12),(b,-out,z-.12),(b,-.02,z),(a,-.02,z)],m)
        f.face([(a,-out,z-.18),(b,-out,z-.18),(b,-out,z-.12),(a,-out,z-.12)],m)


def horn(q, u, v, z0, z1, w=.17):
    q.block(u,v,(z0+z1)/2,w,w*1.3,z1-z0,paint.choice(('Cărămidă','Tencuială gri','Cărămidă','Tencuială crem')))
    q.block(u,v,z1,w*1.3,w*1.6,.045,'Dale deschise')
    for s in (-1,1):
        q.block(u,v+s*.05,z1+.06,.06,.06,.08,'Țiglă')


def acoperis(q, w, l, z, h, m, fel, over=.13, falturi=True):
    """A roof of sheet metal or tiles over a body w x l whose walls end at z."""
    a, b = w/2+over, l/2+over
    if fel == 'două ape':
        k = h/b
        for s in (-1,1):
            q.face([(-s*a,s*-b,z),(s*a,s*-b,z),(s*a,0,z+h),(-s*a,0,z+h)],m)
            q.face([(-s*a,s*-b,z-.05),(s*a,s*-b,z-.05),(s*a,s*-b,z),(-s*a,s*-b,z)],'Stejar')
        return max(.02,w/2), .01
    r, s = (max(.03,w/2-.8*l/2),.012) if w >= l else (.012,max(.03,l/2-.8*w/2))
    def inel(a, b, z):
        return [(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z)]
    if fel == 'mansardă':
        i = .26*min(a,b)
        rings(q,[inel(a,b,z-.04),inel(a,b,z),inel(a-i,b-i,z+.66*h),inel(max(.03,r),max(.012,s),z+h)],m)
        return r, s
    rings(q,[inel(a,b,z-.05),inel(a,b,z),inel(r,s,z+h)],m)
    if falturi and m.startswith('Tablă'):
        # Standing seams run up each slope to the hip or the ridge
        for along,(A,B,R,S_) in ((0,(a,b,r,s)),(1,(b,a,s,r))):
            n = round(2*A/.2)
            for i in range(1,n):
                u = 2*A*i/n-A
                t = 1. if abs(u) <= R else (A-abs(u))/(A-R)
                for e in (-1,1):
                    p, o = [(u-.012,e*B,z+.014),(u+.012,e*B,z+.014),(u+.012,e*(B+(S_-B)*t),z+h*t+.014),(u-.012,e*(B+(S_-B)*t),z+h*t+.014)], along
                    p = [(-y,x,c) for x,y,c in p] if o else p
                    q.face(p if (e < 0) else p[::-1],'Soclu' if m == 'Tablă maro' else 'Tablă maro' if m == 'Tablă roșie' else 'Ardezie deschisă')
    return r, s


def casa(p, x, d, w, l, floors, turn, zid, acop, fel='patru ape', *, pravalie=False, balcoane=0, atic=False, detaliu=2, s=.6, rama=None, turnulet=0, h=None):
    """A town house w x l whose front looks towards -v. Everything the camera sees is modelled, the rest stays plain."""
    z = min(teren(x+cos(turn)*u*w/2-sin(turn)*v*l/2,d+sin(turn)*u*w/2+cos(turn)*v*l/2) for u in (-1,1) for v in (-1,1))
    q = Loc(p,x,d,z,turn)
    rama = rama or paint.choice([r for r in RAME if r != zid])
    e = floors*s+.12
    fronton, coltar = paint.choice((0,0,1,2,1)), paint.random() < .55
    q.block(0,0,e/2-.5,w,l,e+1.,zid)
    for f,L,k in laturi(q,w,l):
        n = max(1,round(L/(.66 if k%2 else .6)))
        t = L/n
        f.block(0,-.02,.07,L+.05,.05,.2,'Soclu')
        for j in range(floors):
            o = j*s+.1
            if j:
                f.block(0,-.025,o-.03,L+.06,.06,.05,rama)
            usa = n//2 if k == 0 and j == 0 and not pravalie else -1
            for i in range(n):
                u = (i+.5)*t-L/2
                if j == 0 and pravalie and k == 0:
                    a, c = .4*t, .72*s
                    f.face([(u-a-.03,-.014,.02),(u+a+.03,-.014,.02),(u+a+.03,-.014,c+.04),(u-a-.03,-.014,c+.04)],rama)
                    m = paint.choice(('Geam cald','honey','cool','Geam cald','smoke'))
                    f.face([(u-a,-.022,.1),(u+a,-.022,.1),(u+a,-.022,c),(u-a,-.022,c)],m)
                    f.block(u,-.03,c-.1,2*a,.02,.02,'Stejar')
                    f.block(u,-.03,c/2,.02,.02,c,'Stejar')
                elif i == usa:
                    a, c = min(.17,.34*t), .72*s
                    f.face([(u-a-.05,-.014,0),(u+a+.05,-.014,0),(u+a+.05,-.014,c+.05),(u-a-.05,-.014,c+.05)],rama)
                    f.face([(u-a,-.024,0),(u+a,-.024,0),(u+a,-.024,c),(u-a,-.024,c)],paint.choice(('Stejar','Tablă verde','Stejar','Tablă maro')))
                    f.block(u,-.1,c+.1,2*a+.3,.2,.04,rama)
                    f.block(u,-.1,.02,2*a+.2,.2,.08,'Bordură')
                else:
                    fereastra(f,u,o+.2*s,min(.3,.5*t),.52*s,rama,detaliu if k == 0 else min(detaliu,1),fronton if j == floors-1 else 0)
                    if balcoane and k == 0 and j and (i == n//2 or balcoane > 1 and i%2 == 0):
                        balcon(f,u,o+.06,min(.62,.95*t))
        if pravalie and k == 0 and paint.random() < .65:
            copertina(f,0,.86*s,L*.9,paint.choice(PANZE))
        if coltar and detaliu > 1:
            for c in (-1,1):
                f.block(c*(L/2-.06),-.02,e/2,.13,.045,e,rama)
        f.block(0,-.045,e-.09,L+.12,.1,.05,rama)
        if detaliu > 1 and k == 0:
            for i in range(round(L/.12)):
                f.block((i+.5)*.12-round(L/.12)*.06,-.06,e-.14,.05,.07,.05,rama)
    q.block(0,0,e-.03,w+.22,l+.22,.07,rama)
    top = e
    if atic:
        for f,L,k in laturi(q,w+.06,l+.06):
            f.block(0,.05,e+.12,L,.1,.26,zid)
            f.block(0,.05,e+.26,L+.06,.16,.05,rama)
            for i in range(max(2,round(L/.8))+1):
                u = (i/max(2,round(L/.8))-.5)*(L-.12)
                f.block(u,.05,e+.17,.14,.15,.34,rama)
                if k == 0:
                    lathe(f,u,.05,[(e+.34,.03),(e+.4,.07),(e+.46,.05),(e+.52,.01)],rama,6)
            if k == 0 and w > 1.9:
                polygon(f,[(-.42,e+.26),(.42,e+.26),(.42,e+.4),(.24,e+.54),(0,e+.62),(-.24,e+.54),(-.42,e+.4)],.0,.12,rama)
    if fel == 'terasă':
        q.block(0,0,e+.02,w+.1,l+.1,.06,'Beton vechi')
        for f,L,k in laturi(q,w+.1,l+.1):
            f.block(0,.04,e+.12,L,.07,.2,zid)
        q.block(.18*w,.2*l,e+.22,.34*w,.3*l,.42,zid)
        q.block(.18*w,.2*l,e+.45,.38*w,.34*l,.05,'Bordură')
        h = .2
    else:
        h = h or min(.42*min(w,l),.95 if fel != 'mansardă' else 1.1)*(.7 if atic else 1.)
        r, c = acoperis(q,w-(.1 if atic else 0),l-(.1 if atic else 0),e+(.02 if atic else .01),h,acop,fel,-.02 if atic else .13)
        if fel == 'două ape':
            for f,L,k in laturi(q,w,l):
                if k%2:
                    f.face([(-L/2,0,e),(L/2,0,e),(0,0,e+h*L/(L+.26))],zid)
                    fereastra(f,0,e+.12*h,.2,.34*h+.06,rama,1)
        elif fel == 'mansardă':
            i = .26*min(w,l)/2+.03
            for f,L,k in laturi(q,w,l):
                n = max(1,round(L/.8))
                for j in range(n):
                    u = (j+.5)*(L-.3)/n-(L-.3)/2
                    f.block(u,.5*i-.02,e+.3*h,.34,i+.06,.42*h,rama)
                    f.block(u,.5*i-.04,e+.53*h,.42,i+.12,.045,acop)
                    f.face([(u-.11,-.056,e+.14*h),(u+.11,-.056,e+.14*h),(u+.11,-.056,e+.47*h),(u-.11,-.056,e+.47*h)],paint.choice(STICLA))
        for i in range(paint.choice((1,1,2))):
            u, v = (.3 if i else -.28)*w, paint.uniform(-.05,.22)*l
            horn(q,u,v,e,e+h+paint.uniform(.08,.26))
    if turnulet:
        # A round corner with a small dome, the pride of the merchants
        u, v = turnulet*(w/2-.08), -l/2+.08
        lathe(q,u,v,[(.1,.42),(e+.1,.42),(e+.12,.5),(e+.2,.5),(e+.21,.4),(e+.62,.4),(e+.64,.47),(e+.7,.47)],zid,14)
        for j in range(floors):
            for a in (-.8,-.5,-.2) if turnulet > 0 else (-.8,-.5,-.2):
                g = Loc(q,u+.42*cos(a*pi),v+.42*sin(a*pi),0.,a*pi+pi/2)
                fereastra(g,0,j*s+.1+.2*s,.2,.52*s,rama,1)
        for j in range(1,floors+1):
            lathe(q,u,v,[(j*s+.05,.46),(j*s+.1,.46)],rama,14)
        lathe(q,u,v,[(e+.7,.46),(e+.86,.42),(e+1.02,.3),(e+1.13,.12),(e+1.2,.05),(e+1.5,.012)],'Ardezie' if acop == 'Tablă gri' else 'Tablă gri',14)
    return z+e+h


def sir(name, seed, line, side=1, *, w=(1.9,2.9), l=(2.1,2.8), etaje=(1,2,2,2,3), goluri=.1, pravalii=.3, detaliu=2, feluri=('patru ape',)*4+('mansardă','două ape','terasă'), sare=None, t0=0., s=.6):
    """Houses along a street, given as the line of their fronts. side=1 lets them look to the right of the walk."""
    r, p, t = Random(seed), city_parts(), t0
    legs = [(a,b,hypot(b[0]-a[0],b[1]-a[1])) for a,b in zip(line,line[1:])]
    whole, last = sum(L for *_,L in legs), (None,None)
    while t < whole-1.2:
        k, m = r.uniform(*w), r.uniform(*l)
        c = t+k/2
        for a,b,L in legs:
            if c <= L or (a,b,L) == legs[-1]:
                break
            c -= L
        x, d, turn = a[0]+(b[0]-a[0])*c/L, a[1]+(b[1]-a[1])*c/L, atan2(b[1]-a[1],b[0]-a[0])+(0. if side > 0 else pi)
        t += k+(r.uniform(.8,1.8) if r.random() < goluri else .02)
        o = m/2+r.uniform(0.,.1)
        x, d = x-o*sin(turn), d+o*cos(turn)
        if not -25. < lens.see(x,d,teren(x,d))[0] < 30. or (sare and sare(x,d)) or not plots.fits(x,d,.94*k,.92*m,turn):
            continue
        plots.reserve(x,d,k,m,turn,fixed=True)
        last = r.choice([q for q in ZIDURI if q != last[0]]), r.choice([q for q in TABLE if q != last[1]])
        fel, n = r.choice(feluri), r.choice(etaje)
        if fel in ('două ape',) and last[1].startswith('Tablă'):
            last = last[0], r.choice(('Țiglă','Țiglă veche'))
        if fel == 'mansardă':
            last = last[0], r.choice(('Tablă gri','Ardezie deschisă','Tablă roșie'))
        casa(p,x,d,k,m,max(2,n) if fel == 'mansardă' else n,turn,*last,fel,pravalie=n > 1 and r.random() < pravalii,balcoane=r.choice((0,0,1,1,2)) if n > 1 else 0,
             atic=fel == 'patru ape' and n > 1 and r.random() < .35,detaliu=detaliu,s=s*r.uniform(.96,1.08))
    p.draw(name,0,0,0)


def strada(points, w):
    """Keep a street free of houses."""
    for a,b in zip(points,points[1:]):
        plots.reserve((a[0]+b[0])/2,(a[1]+b[1])/2,hypot(b[0]-a[0],b[1]-a[1])+.3*w,w,atan2(b[1]-a[1],b[0]-a[0]),fixed=True)


def drum(name, points, benzi, pas=1.):
    """Bands of paving along a street, each (from, to, height, material) measured across it."""
    way = bd._walk(points,pas)
    for lo,hi,lift,m in benzi:
        n = max(1,round((hi-lo)/.7))
        rows = []
        for x,d,u,v in way:
            row = []
            for i in range(n+1):
                o = hi+(lo-hi)*i/n
                a, b = x-v*o, d+u*o
                row.append((a,b,teren(a,b)+lift))
            rows.append(row)
        panza(name,rows,m)


def siloz(q):
    """The port granary of the nineties, a brick giant with rows of tiny windows and a raised elevator house."""
    W, D, H = 3.7, 2.3, 3.3
    q.block(0,0,H/2,W,D,H,'Tencuială ocru')
    for f,L,k in laturi(q,W,D):
        f.block(0,-.04,.14,L+.1,.1,.3,'Soclu')
        n = round(L/.74)
        t = L/n
        for i in range(n):
            u = (i+.5)*t-L/2
            arch(f,u,-.012,.42,.7*t,H-.72,.26,'Cărămidă',8)
            archivolt(f,u,-.05,H-.56,.35*t,.26,.06,.05,'Piatră caldă',8)
            for j in range(5):
                z = .56+.42*j
                for s in (-1,1):
                    f.face([(u+s*.13*t-.05,-.02,z),(u+s*.13*t+.05,-.02,z),(u+s*.13*t+.05,-.02,z+.2),(u+s*.13*t-.05,-.02,z+.2)],paint.choice(('smoke','cool','smoke','Geam cald')))
        f.block(0,-.06,H-.03,L+.2,.16,.1,'Piatră caldă')
    acoperis(q,W,D,H+.03,.62,'Tablă gri','două ape',.12)
    for f,L,k in laturi(q,W,D):
        if k%2:
            f.face([(-L/2,0,H),(L/2,0,H),(0,0,H+.6)],'Tencuială ocru')
    q.block(-.2,0,H+.6,1.2,1.1,1.2,'Tencuială ocru')
    for f,L,k in laturi(q,1.2,1.1,-.2,0.):
        for s in (-1,1):
            f.face([(s*.28-.1,-.012,H+.5),(s*.28+.1,-.012,H+.5),(s*.28+.1,-.012,H+.95),(s*.28-.1,-.012,H+.95)],'cool')
    acoperis(Loc(q,-.2,0),1.2,1.1,H+1.2,.4,'Tablă roșie','patru ape',.1)


def magazie(q, w, l, h, tone='Cărămidă'):
    """A brick warehouse with a loading dock."""
    q.block(0,0,h/2,w,l,h,tone)
    for f,L,k in laturi(q,w,l):
        n = max(2,round(L/.72))
        t = L/n
        for i in range(n+1):
            f.block(i*t-L/2,-.03,h/2,.1,.07,h,'Tencuială crem')
        for i in range(n):
            u = (i+.5)*t-L/2
            arch(f,u,-.014,.12,.52*t,.56*h,.12,('Stejar','Tablă verde')[i%2] if k == 0 else 'smoke',8)
            archivolt(f,u,-.045,.12+.56*h-.12,.26*t,.12,.05,.05,'Tencuială crem',8)
        f.block(0,-.05,h-.06,L+.1,.1,.12,'Tencuială crem')
    acoperis(q,w,l,h,.34*l,'Țiglă veche','două ape',.14)
    for f,L,k in laturi(q,w,l):
        if k%2:
            f.face([(-L/2,0,h),(L/2,0,h),(0,0,h+.31*l)],tone)
            f.face([(-.12,-.012,h+.06),(.12,-.012,h+.06),(.12,-.012,h+.34),(-.12,-.012,h+.34)],'cool')
    q.block(0,-l/2-.2,.07,w,.4,.16,'Beton')


def vagon(q, m):
    """A covered goods wagon."""
    q.block(0,0,.3,1.36,.36,.36,m)
    rings(q,[[(s*.7,t*.2*k,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))] for k,z in ((1.,.48),(.7,.55),(.1,.58))],'Tablă gri')
    q.block(0,-.19,.29,.36,.02,.3,'Stejar')
    q.block(0,0,.1,1.5,.2,.05,'Fier')
    for u in (-.5,-.3,.3,.5):
        q.tube((u,-.19,.06),(u,.19,.06),.06,'Fier',n=7)


p = city_parts()
siloz(Loc(p,-18.8,-12.4,vale(-12.4)-.02,.22))
plots.reserve(-18.8,-12.4,4.4,3.,.22,fixed=True)
magazie(Loc(p,-13.6,-12.3,-3.,.22),4.6,1.9,1.25)
plots.reserve(-13.6,-12.3,5.2,2.6,.22,fixed=True)
SINE = [(-30.,-12.2),(-22.,-10.3),(-12.6,-8.2)]
for o in (-.12,.12):
    for (a,b),(c,e) in zip(SINE,SINE[1:]):
        t = atan2(e-b,c-a)
        Loc(p,(a+c)/2-o*sin(t),(b+e)/2+o*cos(t),-2.985,t).block(0,0,0,hypot(c-a,e-b),.03,.05,'Fier')
for i in range(3):
    vagon(Loc(p,-20.2+1.6*i,-9.86+.36*i,-2.97,.22),('9a5538','6f5a50','9a5538')[i])
bd.put(bd.crane(2.6,'slewing',tone='7a8a70'),'Macara veche',-13.3,-8.5,-3.,2.2)
for i in range(7):
    # Sacks and crates on the quay
    a, b = -12.1+.5*(i%4), -9.9+.42*(i//4)
    p.block(a,b,-2.88,.34,.3,.26,('c79a62','Pânză','b98d6a')[i%3])
p.draw('Portul vechi',0,0,0)


def oras(a, b):
    """The plan of the port quarter: a along the cross streets, b towards the river. It lies nine degrees off the frame."""
    c, s = cos(radians(9.)), sin(radians(9.))
    return -1.6+a*c-b*s, -15.4+a*s+b*c


def linie(*points):
    return [oras(a,b) for a,b in points]


STRADA = linie((.4,-60.),(.9,-44.),(-.3,-32.),(.5,-20.),(.2,-9.),(-.2,-1.4))
PORTULUI = linie((-42.,2.8),(-24.,1.2),(-12.,.2),(0.,-.3),(5.,-.1),(8.3,.5))
T1 = linie((-34.,-9.4),(-14.,-10.6),(0.,-10.8),(13.,-9.6),(34.,-10.6))
T2 = linie((-34.,-20.4),(-13.,-21.2),(.4,-21.6),(12.6,-20.4),(34.,-21.8))
T3 = linie((-32.,-32.6),(-12.4,-31.6),(-.2,-32.2),(13.,-31.4),(32.,-32.4))
T4 = linie((-30.,-42.2),(-12.,-43.),(.8,-43.2),(12.4,-42.),(30.,-43.4))
T5 = linie((-28.,-54.6),(-11.6,-54.),(.6,-54.4),(12.6,-53.2),(28.,-54.6))
S1 = linie((-11.8,-60.),(-12.4,-43.),(-12.,-31.6),(-13.,-21.2),(-13.4,-10.6),(-12.6,.2))
D1 = linie((13.2,-60.),(12.4,-42.),(13.,-31.4),(12.6,-20.4),(13.8,-9.6))+[(la(3.9)(-13.),-13.)]
# Each street with its width and its lift: the long ones lie a little higher than those that cross them
STRAZI = ((STRADA,2.6,.036),(PORTULUI,2.2,0.),(T1,1.8,0.),(T2,1.8,0.),(T3,1.8,0.),(T4,1.8,0.),(T5,1.8,0.),(S1,1.9,.036),(D1,2.4,.036))
for line,w,sus in STRAZI:
    strada(line,w)
    drum('Road bed',line,((-w/2,-w/2+.42,sus+.05,'Dale'),(-w/2+.42,w/2-.42,sus+.025,'Asfalt' if w > 2. else 'Pavaj'),(w/2-.42,w/2,sus+.05,'Dale')))


def alaturi(line, o):
    """The same street, moved o metres to the left."""
    out = []
    for i,(x,d) in enumerate(line):
        a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
        n = hypot(b[0]-a[0],b[1]-a[1])
        out.append((x-(b[1]-a[1])/n*o,d+(b[0]-a[0])/n*o))
    return out


def langa(line, o, pas):
    """Points o metres to the right of a walk along a street, with its heading."""
    for x,d,u,v in bd._walk(line,pas):
        yield x+v*o, d-u*o, atan2(v,u)


def vazut(x, d, margine=22.6):
    u, sus = lens.see(x,d,teren(x,d))
    return -margine < u < margine+4.5 and sus < 1.05


plots.reserve(-2.,-9.6,17.,8.2,.2,fixed=True)
for name,line,w,seed in (('Strada Portului',PORTULUI,2.2,3),('Strada de sus',T1,1.8,5),('Strada din mijloc',T2,1.8,7),('Strada Mavromol',T3,1.8,9),('Strada de jos',T4,1.8,11),('Strada din față',T5,1.8,13)):
    # The houses that look at the viewer stand beyond each cross street, the backs of the others in front of it
    if line is not PORTULUI:
        sir(name+' • sud',seed,alaturi(line,w/2+.05),1,pravalii=.45,etaje=(2,2,2,3) if line is not T1 else (1,2,2,2))
    sir(name+' • nord',seed+40,alaturi(line,-w/2-.05),-1,etaje=(1,2,2) if line is PORTULUI else (2,2,2,3))
for name,line,w,seed in (('Strada Mare',STRADA,2.6,21),('Strada Docurilor',S1,1.9,23),('Strada Domnească',D1,2.4,25)):
    sir(name+' • vest',seed,alaturi(line,-w/2-.05),1,sare=lambda x,d: d > -17.)
    sir(name+' • est',seed+30,alaturi(line,w/2+.05),-1,sare=lambda x,d: d > -17.)


def gard(q, w):
    """One bay of a garden fence: iron bars on a low wall."""
    q.block(0,0,.07,w-.06,.07,.2,'Tencuială gri')
    q.block(0,0,.4,w-.06,.02,.02,'Fier')
    q.block(-w/2,0,.24,.1,.1,.52,'Tencuială crem')
    q.block(-w/2,0,.52,.14,.14,.04,'Bordură')
    for i in range(1,8):
        u = w*(i/8-.5)
        q.face([(u-.008,-.012,.16),(u+.008,-.012,.16),(u+.008,-.012,.44),(u-.008,-.012,.44)],'Fier')


p = city_parts()
for line,w,_ in STRAZI:
    for s_ in (-1,1):
        puncte = list(langa(line,s_*(w/2+.09),.88))
        for (x,d,_),(a,b,_) in zip(puncte,puncte[1:]):
            L, t = hypot(a-x,b-d), atan2(b-d,a-x)
            x, d = (x+a)/2, (d+b)/2
            if vazut(x,d,24.) and d < -13.8 and plots.fits(x,d,.9*L,.06,t):
                gard(Loc(p,x,d,teren(x,d),t if cos(t) > 0 else t+pi),L)
p.draw('Garduri',0,0,0)


group('20  •  Piața și terasele')
city_paving(surface('Lespezi','cdbfa9',.8,texture=('ad9f89',(2.1,2.3,2.7),.012)),.52,.52,radians(9.))
surface('Apă de fântână','7fa7b4',.12,.2,('5c8794',(3.,3.,1.),.01))


def pe(line, x):
    """The depth of a street at x."""
    return next(b+(e-b)*(x-a)/(c-a) for (a,b),(c,e) in zip(line,line[1:]) if x <= c)


def fata(x):
    """The foot of the palace front, as a depth over x."""
    return PN[1]+(x-PN[0])*sin(PA)/cos(PA)-(PD/2+.35)*KN/cos(PA)


rows = []
for j in range(13):
    row = []
    for i in range(28):
        x = -10.2+17.4*i/27
        a, b = pe(PORTULUI,min(x,6.4))+1.12, min(fata(x),2.2) if x > -8.4 else min(fata(-8.4),cheu(x)-.5)
        d = a+(b-a)*j/12
        x = min(x,poala(d)-.02)
        row.append((x,d,teren(x,d)+.03))
    rows.append(row)
panza('Road bed',rows,'Lespezi')


def iarba(x, d, w, l, turn, m='Iarbă', bord=True, n=24, colt=1.):
    """A raised lawn or bed with a stone kerb. colt squares the ellipse."""
    p = city_parts()
    def at(i, g, z):
        a = i*tau/n
        u, v = (abs(f(a))**colt*(1 if f(a) >= 0 else -1) for f in (cos,sin))
        u, v = u*(w/2+g), v*(l/2+g)
        a, b = x+u*cos(turn)-v*sin(turn), d+u*sin(turn)+v*cos(turn)
        return a, b, teren(a,b)+z
    p.face([at(i,-.07,.1) for i in range(n)],m)
    if bord:
        for i in range(n):
            p.face([at(i,-.07,.12),at(i,.0,.12),at(i+1,0.,.12),at(i+1,-.07,.12)],'Bordură')
            p.face([at(i,0.,-.06),at(i+1,0.,-.06),at(i+1,0.,.12),at(i,0.,.12)],'Bordură')
    p.draw('Peluze',0,0,0)


def ancora(q):
    """The monument of the port: an old anchor on a block of granite."""
    lathe(q,0,0,[(0,.62),(.12,.62),(.13,.46),(.24,.46)],'Dale deschise',8,pi/8)
    frieze(q,0,0,[(.24,.52,.42),(.62,.4,.32),(.66,.5,.42),(.72,.5,.42)],'Soclu')
    b = Loc(q,0,0,.72,.0)
    b.tube((0,0,.08),(0,0,1.16),.05,'Fier',.036,n=8)
    b.tube((-.32,0,1.0),(.32,0,1.0),.032,'Fier',n=6)
    archivolt(b,0,-.02,1.26,.06,.06,.035,.04,'Fier',10,0,tau)
    arc = [(.5*sin(a),.56-.5*cos(a)) for a in [radians(t) for t in range(-64,65,16)]]
    for (a,z),(c,w) in zip(arc,arc[1:]):
        b.tube((a,0,z),(c,0,w),.05,'Fier',n=6)
    for s in (-1,1):
        x, z = s*arc[-1][0], arc[-1][1]
        b.face([(x+.0,-.03,z+.16),(x-s*.2,-.03,z-.02),(x+s*.03,-.03,z-.08)][::s],'Fier')


def felinar(p, x, d, h=1.15, z=None, dublu=False, m='Felinar'):
    """A cast-iron lamp post. The light itself comes later."""
    z = teren(x,d) if z is None else z
    p.vertical(x,d,z,z+.12,.05,'Fier',.035,n=6)
    p.vertical(x,d,z,z+h-.14,.022,'Fier',.015,n=6)
    for o in ((-.15,.15) if dublu else (0.,)):
        if dublu:
            p.tube((x,d,z+h-.2),(x+o,d,z+h-.13),.012,'Fier',n=4)
        p.vertical(x+o,d,z+h-.13,z+h-.01,.045,m,.068,n=6)
        p.vertical(x+o,d,z+h-.01,z+h+.05,.08,'Fier',.015,n=6)
    becuri.append((x,d,z+h-.27))


def banca(p, x, d, turn, z=None):
    q = Loc(p,x,d,teren(x,d)+.04 if z is None else z,turn)
    for s in (-1,1):
        q.block(s*.19,0,.05,.03,.14,.1,'Fier')
    q.block(0,0,.11,.48,.15,.025,'Stejar')
    q.block(0,.075,.2,.48,.02,.1,'Stejar')


becuri = []
p = city_parts()
ANCORA = -2.6,-10.
iarba(*ANCORA,4.4,2.1,.2,colt=.8)
ancora(Loc(p,*ANCORA,teren(*ANCORA)+.08,.2))
for x,d,w,l in ((-7.6,-10.9,2.6,1.1),(2.2,-8.6,2.4,1.2)):
    iarba(x,d,w,l,.22,colt=.55)
for i in range(3):
    # The flags beside the entrance
    x, d = -4.9+.62*i, -8.55+.3*i
    p.vertical(x,d,-3.,-.55,.022,'Tencuială albă',.012,n=6)
    lathe(p,x,d,[(-.55,.01),(-.52,.035),(-.48,.01)],'Alamă',6)
    tricolour('Drapele • piață',x,d,-.62,.62,(('26509e','f2c53d','c8322f'),('2a4d9c',)*3,('f2c53d','2f6da8','f2c53d'))[i],-.3,vertical=True)
for x,d in ((-9.2,-11.6),(-6.1,-12.1),(-5.6,-9.4),(.6,-8.),(3.7,-9.6),(-.2,-11.2),(3.2,-5.6),(-8.9,-8.7)):
    felinar(p,x,d,1.2,dublu=True)
for x,d,a in ((-5.,-10.9,.2),(-.4,-9.9,.2),(-7.6,-10.,.2),(1.9,-7.7,.22),(3.6,-8.2,1.7),(-2.9,-11.5,.2)):
    banca(p,x,d,a)
# The old bollards along the quay
for x,d,u,v in bd._walk(CHEI[:-1],1.25)+[w for w in bd._walk([CHEI[-1]]+[(mal(d),d) for d in adanc[1:]],1.4) if w[1] < 40.]:
    k = mic(d)
    x, d = x+v*.17*k, d-u*.17*k
    if abs(x) < 30.:
        p.vertical(x,d,jos(d),jos(d)+.12*k,.04*k,'Fier',.05*k,n=6)
        p.vertical(x,d,jos(d)+.12*k,jos(d)+.15*k,.065*k,'Fier',.05*k,n=6)


def scara(p, d, w, *, cascada=False, trepte=15):
    """Steps from the lower terrace up to the town, between low walls. Water runs down the middle of the widest flight."""
    a, b, k = poala(d)-.1*mic(d), buza(d)+.12*mic(d), mic(d)
    for i in range(trepte):
        x = a+(b-a)*(i+.5)/trepte
        z = teren(x,d)+.05*k
        p.block(x,d,z-.1*k,(b-a)/trepte*1.06,w*k,.24*k,zare('Dale deschise') if i%5 else zare('Bordură'))
        for s in (-1,1):
            p.block(x,d+s*(w/2+.06)*k,z+.03*k,(b-a)/trepte*1.06,.12*k,.26*k,zare('Bordură'))
        if cascada:
            p.block(x,d,z+.02*k,(b-a)/trepte*1.06,.5*k,.12*k,'Apă de fântână')
            for s in (-1,1):
                p.block(x,d+s*.29*k,z+.03*k,(b-a)/trepte*1.06,.08*k,.2*k,zare('Bordură'))
    if cascada:
        lathe(p,a-.42*k,d,[(jos(d),.52*k),(jos(d)+.13*k,.52*k),(jos(d)+.13*k,.44*k)],zare('Bordură'),16,caps=False)
        p.face([(a-.42*k+.46*k*cos(i*tau/16),d+.46*k*sin(i*tau/16),jos(d)+.09*k) for i in range(16)],'Apă de fântână')


for d,w,c in ((-7.6,1.3,False),(5.2,1.,False),(19.4,2.2,True),(33.,1.4,False),(47.,1.6,False),(61.,1.4,False)):
    scara(p,d,w,cascada=c)


def sculptura(q, fel):
    """One of the abstract steel figures from the sculptors' camps of the seventies."""
    q.block(0,0,.05,.6,.5,.12,'Beton')
    O, R, A = 'Oțel ruginit', 'Vopsea roșie', 'Vopsea albastră'
    if fel == 0:                                             # nested arches
        for i,r in enumerate((.52,.38,.24)):
            archivolt(q,0,-.06+.02*i,.1+.12*i,r,1.9*r,.055,.1,(O,R,O)[i],12)
    elif fel == 1:                                           # a spiral of plates
        for i in range(11):
            a = i*.42
            q.tube((0,0,.1+.1*i),(.36*cos(a)*(1-.05*i),.36*sin(a)*(1-.05*i),.16+.1*i),.035,O,n=4)
        q.vertical(0,0,.1,1.35,.03,'Fier',n=6)
    elif fel == 2:                                           # the sun of the Danube
        archivolt(q,0,-.04,.78,.4,.4,.06,.08,A,18,0,tau)
        for i in range(12):
            a = i*tau/12
            q.tube((.16*cos(a),0,.78+.16*sin(a)),(.4*cos(a),0,.78+.4*sin(a)),.018,'Alamă',n=4)
        q.vertical(0,0,.1,.36,.04,A,n=6)
    elif fel == 3:                                           # a stack of cubes on their corners
        for i,(w,m) in enumerate(((.34,O),(.28,R),(.22,O),(.16,R))):
            lathe(q,0,0,[(.1+.3*i,.02),(.1+.3*i+.17,w*.7),(.1+.3*i+.34,.02)],m,4,i*.4)
    elif fel == 4:                                           # sails
        for s,h in ((-1,1.3),(1,1.)):
            e = [(s*.03,0,.1),(s*.42,.02,.16),(s*.06,0,.1+h)]
            q.face(e if s > 0 else e[::-1],('fbf3e0',O)[s > 0])
            q.face([(x,y+.02,z) for x,y,z in (e[::-1] if s > 0 else e)],('fbf3e0',O)[s > 0])
        q.vertical(0,0,.1,1.5,.022,'Fier',n=6)
    else:                                                    # a wave of tubes
        for i in range(7):
            u = (i-3)*.13
            q.vertical(u,0,.1,.55+.5*(.5+.5*sin(i*1.05)),.04,(A,'Tencuială albă')[i%2],n=6)


for i,(o,d,turn,k) in enumerate(((1.75,-9.8,.3,1.),(1.6,-4.4,-.2,1.05),(1.8,.6,.2,1.),(1.65,5.4,-.3,1.),(1.75,18.7,.1,1.),(1.7,22.2,.3,1.),(-1.,1.6,.4,.9),(-1.1,-11.2,.2,.9),(-1.,24.4,.1,.9))):
    x = la(o)(d) if o > 0 else poala(d)+(2.+o)*mic(d)
    sculptura(Loc(p,x,d,teren(x,d)+.02,turn,k*mic(d)),i%6)
for d in (-12.,-8.6,-6.6,-2.,2.2,6.4,9.4,18.2,21.):
    x = la(.95)(d)
    banca(p,x,d,-pi/2-.1,teren(x,d)+.03)
for i in range(9):
    d = -11.6+3.9*i
    if not 10.4 < d < 17.6:
        felinar(p,la(.18)(d),d,1.15*mic(d))
        felinar(p,la(2.62)(d),d+1.7,1.45*mic(d),dublu=True)
for i in range(7):
    d = 6.2+3.2*i
    felinar(p,mal(d)+.42*mic(d),d,1.1*mic(d))
    banca(p,mal(d)+1.5*mic(d),d+1.4,-pi/2,jos(d)+.03)
p.draw('Piața Palatului Navigației',0,0,0)


def gara(q):
    """The river station, a glass pavilion of the sixties under a wave of concrete."""
    q.block(0,0,.05,3.,1.5,.14,'Beton')
    q.block(0,.1,.42,2.3,.9,.62,'Geam cald')
    for i in range(10):
        q.block((i-4.5)*.26,-.36,.42,.03,.05,.64,'Tencuială albă')
    q.block(-1.32,.1,.42,.36,1.,.66,'Vopsea albastră')
    vs = [(-1.7+3.4*i/12,v,.76+.13*sin(i*pi/3)+t) for t in (0.,.06) for v in (-.75,.8) for i in range(13)]
    fs = []
    for i in range(12):
        fs += [(26+i,27+i,40+i,39+i),(i,13+i,14+i,1+i),(i,1+i,27+i,26+i),(14+i,13+i,39+i,40+i)]
    q.add(vs,fs,'Beton')
    for u in (-1.2,0.,1.2):
        q.vertical(u,-.62,.1,.8,.022,'Fier',n=5)


p = city_parts()
gara(Loc(p,3.15,4.4,-2.99,.62,.86))
p.draw('Gara fluvială',0,0,0)


group('22  •  Arbori')
frunze = Batch([foliage('Frunze '+h,h) for h in
                ('2f4a2b','3f6231','56803a','76993f','9aae4b','4a6c40','7fa052','a9b862','c6c877','37563a','5b8242','6f8f5e','93a86c','b7bd7c')])
crengi, pomi, copaci = city_parts(), Random(1829), []
tei, platan, castan, salcie = (0,1,2,3), (1,5,3,4), (0,9,1,10), (5,11,12,13)


def tufa(p, r, h, ton, n, lat=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+pomi.uniform(-.4,.4), pomi.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*(1-.8*u*u)**.5+up*h*u
        base = p.lerp(tip,1.08-lat)
        mid, t = base.lerp(tip,.52)+up*.1*h*lat, side*r*lat*pomi.uniform(.2,.33)
        frunze.face([base,mid-t,tip,mid+t],pomi.choice(ton[1:] if u > .15 else ton[:2]))
        for _ in range(3):
            q = p.lerp(tip,pomi.uniform(.35,1.05))
            e = q+(out*.3+side*pomi.choice((-.42,.42))+up*pomi.uniform(-.3,.24))*r*lat
            w = (e-q).cross(up).normalized()*r*lat*pomi.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*lat
            frunze.face([q,m-w,e,m+w],pomi.choice(ton[1:] if u > -.1 else ton[:2]))


def miez(p, r, h, ton):
    """The shaded heart of a crown, which keeps the light from falling straight through."""
    m, vs = 7, []
    for t in (-.92,-.35,.4,.94):
        for i in range(m):
            a = (i+.5*(t > 0))*tau/m
            q = r*(1.-t*t)**.5*pomi.uniform(.82,1.12)
            vs.append(p+xyz(q*cos(a),q*sin(a),0)+up*h*t)
    for j in range(3):
        for i in range(m):
            frunze.face([vs[j*m+i],vs[j*m+(i+1)%m],vs[j*m+m+(i+1)%m],vs[j*m+m+i]],ton[0] if j < 2 else ton[1])


def copac(x, d, h, spread=1., ton=tei, ramuri=18, n=9, lat=1., z=None):
    """A lime or a plane tree, h to the top of its crown."""
    z = teren(x,d) if z is None else z
    copaci.append((x,d))
    span = TreeSpan(x,d,z,frunze,crengi)
    miez(xyz(x,d,z+.62*h),.27*h*spread,.27*h,ton)
    crengi.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(ramuri):
        t, a = (j+.5)/ramuri, 2.4*j+pomi.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            crengi.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*pomi.uniform(.175,.215)*(18/ramuri)**.36
        tufa(xyz(*c),k*spread,k,ton,n,lat)
    span.finish()


def tufis(x, d, r, ton, z=None):
    """A shrub, clipped by nobody."""
    z = teren(x,d) if z is None else z
    span = TreeSpan(x,d,z,frunze,crengi)
    c = xyz(x,d,z+.4*r)
    miez(c,.8*r,.6*r,ton)
    tufa(c,r,.75*r,ton,8,.95)
    span.finish()


def planteaza(name='Crown clusters'):
    global crengi
    crengi.draw(name+' • crengi',0,0,0)
    crengi = city_parts()
    frunze.flush(name)['breeze'] = .34


# The promenade by the water has planes, the slope and the upper terrace have limes
for i in range(9):
    d = 7.6+2.05*i
    k = mic(d)
    if not 17.4 < d < 21.2:
        copac(mal(d)+1.05*k,d,1.75*k,1.1,platan,16,8,.95)
    copac(poala(d)-.32*k,d+.9,1.6*k,1.,tei,14,8,.95)
    for o,h in ((.65,1.75),(1.95,1.65)):
        a = buza(d)+o*k
        if not 7. < d < 17.6:
            copac(a,d+(.5 if o > 1 else 0.),h*k,1.,tei,14,8,.95)
planteaza('Lime trees')
for i in range(26):
    t = pomi.random()
    d = pomi.uniform(-24.,5.) if i < 18 else pomi.uniform(8.,24.)
    x = poala(d)+(buza(d)-poala(d))*(.15+.7*t)
    if abs(d+7.6) > 1.3 and plots.fits(x,d,.5,.5):
        copac(x,d,pomi.uniform(1.2,1.8)*mic(d),1.05,pomi.choice((tei,castan)),14,8,.95)
for x,d in ((-9.8,-12.4),(-8.,-12.1),(-6.4,-11.9),(1.2,-10.9),(3.2,-10.5),(5.2,-10.2)):
    copac(x,d,1.55,1.,tei,18,9,.9)
planteaza()
for line,w in ((STRADA,2.6),(D1,2.4),(S1,1.9)):
    way = bd._walk(line,2.5)
    for i,(x,d,u,v) in enumerate(way):
        for s_ in (-1,1):
            a, b = x-s_*v*(w/2-.2), d+s_*u*(w/2-.2)
            if b < -13. and (i+(s_ > 0))%2 == 0 and vazut(a,b,23.):
                copac(a,b,pomi.uniform(1.25,1.55),.9,tei,14,8,.95)
planteaza()
curte = 0
for _ in range(2600):
    x, d = pomi.uniform(-24.,28.), pomi.uniform(-68.,-17.)
    if curte > 68 or not vazut(x,d,23.) or not plots.fits(x,d,1.05,1.05):
        continue
    plots.reserve(x,d,1.2,1.2,0.,fixed=True)
    curte += 1
    copac(x,d,pomi.uniform(1.4,2.2),1.,pomi.choice((tei,castan,platan)),16,8,.92)
planteaza()
surface('Gard viu','4f6f38',.9,texture=('34502a',(7.,7.,7.),.03))
surface('Pământ','7d6248',.9,texture=('5e4835',(4.,4.,4.),.02))
petale = Batch([foliage('Floare '+h,h) for h in ('d8412f','f2c53d','f4f1e8','b5478a','e8822e','8a5aa8')])


def flori(x, d, w, l, turn, tonuri, n=70, z=None):
    """A bed of summer flowers."""
    for _ in range(n):
        a, r = pomi.uniform(0,tau), pomi.random()**.5
        u, v = .5*w*r*cos(a), .5*l*r*sin(a)
        a, b = x+u*cos(turn)-v*sin(turn), d+u*sin(turn)+v*cos(turn)
        k, t = pomi.uniform(.045,.075)*mic(d), pomi.uniform(0,pi)
        c = xyz(a,b,(teren(a,b) if z is None else z)+pomi.uniform(.09,.17)*mic(d))
        e, g = xyz(k*cos(t),k*sin(t),0), xyz(-k*sin(t),k*cos(t),0)+up*k*pomi.uniform(-.5,.5)
        petale.face([c-e-g,c+e-g,c+e+g,c-e+g],pomi.choice(tonuri))


def gradina(p, x, d, w, l, turn, fel):
    """A courtyard: a lawn behind a hedge, a kitchen garden, a vine on its pergola, or a line of washing."""
    q = Loc(p,x,d,teren(x,d),turn)
    q.block(0,0,.0,w,l,.09,'Iarbă' if fel != 2 else 'Dale')
    for i,(u,v,a,b) in enumerate(((0,-l/2,w,.1),(0,l/2,w,.1),(-w/2,0,.1,l),(w/2,0,.1,l))):
        if fel != 2 and i != 3:
            q.block(u,v,.13+.004*i,a+.08-.02*(i > 1),b+.04,.24,'Gard viu')
    if fel == 0:
        flori(x,d,.55*w,.5*l,turn,pomi.choice(((0,1,2),(3,2,5),(1,4))),40)
    elif fel == 1:
        for i in range(4):
            v = (i-1.5)*.2*l
            q.block(-.04*w,v,.06,.8*w,.1*l,.06,'Pământ')
            for j in range(round(w/.2)):
                q.block(-.36*w+.2*j,v,.13,.09,.09,.1,('Gard viu','6f8f4a','8aa04e')[(i+j)%3])
    elif fel == 2:
        # Vines over the table in the yard
        for a in (-1,1):
            for b in (-1,1):
                q.vertical(a*.42*w,b*.4*l,0,.8,.02,'Stejar',n=4)
        for i in range(5):
            q.block((i/4-.5)*.84*w,0,.81,.025,.9*l,.025,'Stejar')
        for a in (-1,1):
            q.block(0,a*.4*l,.79,.9*w,.025,.03,'Stejar')
        lathe(q,0,0,[(.24,.2),(.26,.2)],'Stejar',8)
        span = TreeSpan(x,d,teren(x,d),frunze,crengi)
        for i in range(4):
            for j in range(3):
                tufa(xyz(*q.point((i/3-.5)*.9*w,(j/2-.5)*.9*l,.86+pomi.uniform(-.03,.04))),.33,.19,(1,2,3,6),6,.95)
        span.finish()
    else:
        for a in (-1,1):
            q.vertical(a*.4*w,0,0,.62,.02,'Stejar',n=4)
        q.block(0,0,.6,.8*w,.008,.008,'Pânză')
        for i in range(round(.7*w/.22)):
            u = -.34*w+.22*i
            h = pomi.uniform(.16,.3)
            m = pomi.choice(('Pânză','Pânză','b9c8cf','dba993','c9a45c'))
            for t in (-1,1):
                q.face([(u-.09,-.006*t,.6-h),(u+.09,-.006*t,.6-h),(u+.09,-.006*t,.6),(u-.09,-.006*t,.6)][::t],m)


p, curti = city_parts(), 0
for _ in range(6000):
    x, d, w, l = pomi.uniform(-25.,28.), pomi.uniform(-70.,-14.5), pomi.uniform(1.3,2.3), pomi.uniform(1.1,1.8)
    t = radians(9.)
    if curti < 72 and vazut(x,d,23.5) and plots.fits(x,d,w+.1,l+.1,t):
        plots.reserve(x,d,w+.1,l+.1,t,fixed=True)
        curti += 1
        gradina(p,x,d,w,l,t,pomi.choice((0,0,1,2,2,3)))
p.draw('Curți și grădini',0,0,0)
for i in range(20):
    # Between the slabs and along their gardens
    d = -11.8+1.85*i
    k = mic(d)
    if d < 25.:
        copac(la(6.02)(d),d,1.55*k*pomi.uniform(.85,1.12),1.,pomi.choice((tei,platan)),14,8,.95)
        if i%2:
            copac(la(8.45)(d),d,1.45*k*pomi.uniform(.85,1.1),1.,castan,14,8,.95)
for o,d,h in ((7.1,-4.4,1.9),(7.7,-3.9,1.7),(7.2,3.3,1.9),(7.6,11.1,1.9),(7.,11.6,1.6),(7.4,19.8,1.8),(6.5,-12.5,1.6),(8.2,-12.4,1.7),(10.4,-9.8,1.9),(11.2,-1.,1.8),(10.6,1.2,1.7),
              (15.,-9.2,1.9),(16.6,-6.4,1.8),(15.8,-1.,1.7),(16.4,4.,1.7),(10.9,8.8,1.8),(15.4,9.,1.7),(14.4,-11.8,1.6),(18.6,-10.6,1.8)):
    copac(la(o)(d),d,h*mic(d),1.05,pomi.choice((tei,platan,castan)),16,8,.95)
planteaza('Courtyard trees')

# The bank between the two terraces: a low wall half-way up, shrubs, and beds of flowers beside the steps
SCARI = (-7.6,5.2,19.4,33.,47.,61.)
ds = [d for d in [-20.,-18.,-16.,-14.6,-13.,-11.8,-10.6,-9.5,-8.6,-6.6,-5.2,-3.2,-1.5,0.,1.4,2.8]+adanc[1:] if d < 62.]
for t in (.36,.68):
    rows = []
    for d in ds:
        k = mic(d)
        x = poala(d)+t*2.*k
        z = teren(x,d)-.03*k
        rows.append([(x,d,z),(x,d,z+.24*k),(x+.09*k,d,z+.24*k),(x+.2*k,d,teren(x+.2*k,d)-.02*k)])
    for i in range(3):
        panza('Trepte de piatră',[row[i:i+2] for row in rows],zare('Zid de mal') if i == 0 else zare('Bordură'))
for i in range(150):
    d = pomi.uniform(-22.,40.) if i > 20 else pomi.uniform(-13.,8.)
    k = mic(d)
    x = poala(d)+pomi.choice((.2,.52,.86,.9))*2.*k+pomi.uniform(-.12,.12)*k
    if min(abs(d-e) for e in SCARI) > 1.25*k and plots.fits(x,d,.3,.3):
        tufis(x,d,pomi.uniform(.22,.42)*k,pomi.choice((tei,castan,platan,salcie)))
planteaza('Bank scrub')

group('21  •  Viața orașului')
viata = Random(1870)
HAINE = ('c8453a','f1ede2','3f5a78','d9b25a','6a7d5a','b98d9a','2f3a46','e4c9a4','7a9ab0','c98f3a','f4f1e8')
p = city_parts()
for x,d,w,l in ((-7.6,-10.9,1.7,.6),(2.2,-8.6,1.6,.7),(-3.9,-10.3,.9,1.1),(-1.3,-9.75,.9,1.1)):
    flori(x,d,w,l,.2,(0,0,1,2),110)
for i,(o,d,w,l) in enumerate(((1.7,-11.6,.7,1.5),(1.7,-7.,.7,1.6),(1.7,-1.9,.7,1.6),(1.7,3.,.7,1.5),(1.7,20.4,.7,1.4),(1.7,24.2,.7,1.4),(1.7,27.,.7,1.4))):
    k = mic(d)
    flori(la(o)(d),d,w*k,l*k,.1,((0,0,1),(3,2,5),(1,4,1),(0,2,0))[i%4],100)
for d in SCARI[:3]:
    for s_ in (-1,1):
        k = mic(d)
        x = poala(d)+.9*k
        flori(x,d+s_*1.75*k,.7*k,1.1*k,0.,((0,1,0),(4,1,2))[s_ > 0],70)
petale.flush('Terrace flowers')['breeze'] = .2


def liber(x, d, r=.55):
    """True where no tree stands in the way."""
    return all(hypot(x-a,d-b) > r for a,b in copaci)


# Traffic keeps to the right. Parked cars line the wider streets.
for line,w,sus in STRAZI:
    margine, lat = w/2-.42, w > 2.
    for s_ in (-1,1):
        for x,d,a in langa(line,s_*(margine-.16),.82):
            if viata.random() < (.42 if lat else .26) and vazut(x,d) and d < -13.4 and (lat or s_ > 0):
                masina(p,x,d,a+(0. if s_ > 0 else pi)+viata.uniform(-.03,.03),viata.choice(VOPSELE),teren(x,d)+sus+.03)
        if lat:
            for x,d,a in langa(line,s_*.3*margine,3.3):
                if viata.random() < .5 and vazut(x,d) and d < -13.4:
                    masina(p,x,d,a+(0. if s_ > 0 else pi),viata.choice(VOPSELE),teren(x,d)+sus+.03,taxi=viata.random() < .2)
    if lat:
        for x,d,a in langa(line,0.,.9):
            if vazut(x,d) and d < -13.2:
                Loc(p,x,d,teren(x,d)+sus+.032,a).block(0,0,0,.34,.035,.006,'f1ede2')
BULEVARD = [(la(3.9)(d),d) for d in (-13.,-8.,-3.,2.,7.,12.,17.,22.,27.,32.,37.,42.,47.,52.)]
departe_p = city_parts()
for x,d,u,v in bd._walk(BULEVARD,1.):
    Loc(p if d < 16. else departe_p,x,d,teren(x,d)+.04,atan2(v,u)).block(0,0,0,.42*mic(d),.035*mic(d),.006,'f1ede2')
AUTOBUZE = (6,1), (11,-1)
for i,(x,d,u,v) in enumerate(bd._walk(BULEVARD,1.9)):
    k, a, q = mic(d), atan2(v,u), p if d < 16. else departe_p
    for s_ in (-1,1):
        if (i,s_) in AUTOBUZE or i and viata.random() < .44 and not any((i+e,s_) in AUTOBUZE for e in (-1,1)):
            o = s_*.44*k
            if (i,s_) in AUTOBUZE:
                autobuz(q,x+v*o,d-u*o,a+(0. if s_ > 0 else pi),('3f7fa8','c4442f')[s_ > 0],teren(x,d)+.045,k)
            else:
                masina(q,x+v*o,d-u*o,a+(0. if s_ > 0 else pi),viata.choice(VOPSELE),teren(x,d)+.045,k)
for i in range(70):
    # Parked behind the slabs
    d = -12.4+.62*i
    if viata.random() < .55:
        x, q = la(9.25)(d), p if d < 16. else departe_p
        masina(q,x,d,viata.choice((0.,pi))+viata.uniform(-.06,.06),viata.choice(VOPSELE),teren(x,d)+.045,mic(d))
bd.put(departe_p,'Trafic pe Faleză',0,0,0,haze=.08)


def umbrela(p, x, d, z, m, r=.44, k=1.):
    """A cafe table under a parasol."""
    q = Loc(p,x,d,z,viata.uniform(-.4,.4),k)
    q.vertical(0,0,0,.82,.014,'f1ede2',n=4)
    rings(q,[[(r*g*cos(i*tau/8),r*g*sin(i*tau/8),w) for i in range(8)] for g,w in ((1.,.64),(.52,.78),(.03,.86))],m)
    lathe(q,0,0,[(.23,.17),(.25,.17)],'f4f1e8',8)
    for i in range(4):
        a = i*pi/2+.5
        c = Loc(q,.29*cos(a),.29*sin(a),0,a-pi/2)
        c.block(0,0,.12,.13,.13,.025,'c9a476')
        c.block(0,.06,.2,.13,.02,.14,'c9a476')
        c.block(0,0,.06,.09,.09,.11,'5a4a3c')


def chiosc(p, x, d, turn, m):
    q = Loc(p,x,d,teren(x,d)+.03,turn)
    lathe(q,0,0,[(0,.36),(.62,.36)],'Tencuială albă',6,.52)
    lathe(q,0,0,[(.62,.5),(.68,.5),(.9,.06),(.98,.02)],m,6,.52)
    q.block(0,-.32,.36,.42,.06,.26,'honey')


for x,d,nx,ny,m in ((-9.2,-10.2,3,2,'a8443a'),(4.9,-8.4,2,3,'Pânză'),(-6.8,-12.9,4,1,'3f6b52'),(1.4,-11.9,3,1,'c9a45c')):
    for i in range(nx):
        for j in range(ny):
            a, b = x+.98*i-.12*j, d+.95*j+.16*i
            if liber(a,b,.5) and a < poala(b)-.4:
                umbrela(p,a,b,teren(a,b)+.03,m if (i+j)%2 else 'Pânză')
for i in range(9):
    d = 9.4+.9*i
    k = mic(d)
    umbrela(p,mal(d)+(1.62+.3*(i%2))*k,d,jos(d)+.02,('a8443a','Pânză','3f6b9a')[i%3],k=k)
chiosc(p,-4.2,-12.3,.2,'Tablă verde')
chiosc(p,5.6,-6.4,-.4,'Tablă roșie')
p.draw('Trafic și terase',0,0,0)

# People: on the square, along both terraces and on the pavements
loc = []
while len(loc) < 40:
    x = viata.uniform(-9.6,6.2)
    a, b = pe(PORTULUI,min(x,6.4))+1.4, min(fata(x)-.5,1.6)
    d = viata.uniform(a,b)
    if x < poala(d)-.3 and hypot((x-ANCORA[0])/2.5,(d-ANCORA[1])/1.35) > 1. and all(hypot((x-a)/1.5,(d-b)/.8) > 1. for a,b in ((-7.6,-10.9),(2.2,-8.6))) and liber(x,d,.4):
        loc.append((x,d,0.,viata.choice((1,2,2,3))))
strollers('Gălățeni în piață',71,loc,HAINE,.33,ground=lambda x,d,z: teren(x,d)+.03)
loc = [(la(viata.uniform(.2,.95))(d),d,0.,viata.choice((1,2,2,3))) for d in [viata.uniform(-12.,9.) for _ in range(24)]]
loc += [(la(viata.uniform(2.45,2.85))(d),d,0.,viata.choice((1,2))) for d in [viata.uniform(-12.,9.) for _ in range(10)]]
strollers('Gălățeni pe Faleză',72,loc,HAINE,.33,ground=lambda x,d,z: teren(x,d)+.04)
loc = [(mal(d)+viata.uniform(.5,1.3)*mic(d),d,0.,viata.choice((1,2,2,3))) for d in [viata.uniform(6.,30.) for _ in range(26)]]
loc += [(la(viata.uniform(.2,.95))(d),d,0.,viata.choice((1,2,2))) for d in [viata.uniform(10.,34.) for _ in range(20)]]
strollers('Gălățeni la plimbare',73,loc,HAINE,.27,ground=lambda x,d,z: teren(x,d)+.03)
loc = []
for line,w,sus in STRAZI:
    for s_ in (-1,1):
        for x,d,a in langa(line,s_*(w/2-.2),1.7):
            if d < -13.6 and vazut(x,d) and liber(x,d,.35) and viata.random() < .3:
                loc.append((x,d,sus,viata.choice((1,1,2,2,3))))
strollers('Trecători',74,loc,HAINE,.34,ground=lambda x,d,sus: teren(x,d)+sus+.052)
strollers('Docheri',75,[(-13.6,14.7,0.,2),(-16.9,13.4,0.,1),(-12.4,17.4,0.,2),(-20.6,14.2,0.,2),(-11.,19.4,0.,1),(-14.6,16.4,0.,1),(-22.,15.6,0.,2),(-18.9,13.,0.,1)],('e8822e','e3a23a','3f6b9a'),.34,ground=lambda x,d,z: uscat(d)+.01)
strollers('Hamali',76,[(-12.8,-9.4,0.,2),(-10.9,-8.8,0.,1),(-15.8,-9.,0.,2)],('6a7d5a','7a6a5a','3f5a78'),.34,ground=lambda x,d,z: -2.99)


group('23  •  Lumini')
p, strazi, aprinse = city_parts(), len(becuri), []
for line,w,_ in STRAZI:
    for i,(x,d,a) in enumerate(langa(line,0.,1.7)):
        if i%2:
            continue
        for s_ in ((1,-1) if i%4 else (-1,1)):
            b = x+s_*(w/2-.09)*sin(a), d-s_*(w/2-.09)*cos(a)
            if b[1] < -13.6 and vazut(*b) and liber(*b,.62):
                felinar(p,*b,1.3)
                if i%(4 if w > 2.2 else 6) == 0:
                    aprinse.append(becuri[-1])
                break
p.draw('Felinare',0,0,0)


def lumina(points, watts):
    for x,d,z in points:
        lamp('Felinar • lumină',xyz(x,d,z),watts*mic(d)**2,.08,'ffc47c')


lumina(becuri[:8],36.)
lumina([q for q in becuri[8:strazi] if q[2] > jos(q[1])+1.5*mic(q[1])][1::2],38.)
lumina([q for q in becuri[8:strazi] if q[2] < jos(q[1])+1.5*mic(q[1])][::2],30.)
lumina(aprinse,88.)


def proiector(name, q, u, v, w, spre, watts, size=.35, tint='ffcf9c'):
    """A floodlight at (u, v, w) in the building's own axes, aimed at another point there."""
    lamp(name,xyz(*q.point(u,v,w)),watts,size,tint,xyz(*q.point(*spre)))


q = Loc(None,*PN,BAZA,PA,KN)
for at,spre,watts in (((-3.7,-4.9,.35),(-3.4,-2.1,2.3),42.),((1.5,-4.8,.35),(1.7,-2.1,2.3),42.),((4.4,-4.9,.35),(4.1,-2.1,2.3),42.),((-8.,.2,.35),(-5.2,.1,2.2),36.),
                     ((-3.6,-3.6,3.9),(-1.4,-1.9,6.6),46.),((1.4,-3.6,3.9),(-.8,-1.9,6.6),46.),((-4.1,-.6,4.8),(-2.2,-.9,7.),30.)):
    proiector('Palatul Navigației • proiector',q,*at,spre,watts)
q = Loc(None,*PR,plat(PR[1])+.03,PRA,1.)
for at,spre in (((-2.2,-2.9,.3),(-1.,0.,1.1)),((1.2,-3.1,.3),(.6,0.,1.4)),((3.,-2.6,.3),(1.7,0.,2.2))):
    proiector('Precista • proiector',q,*at,spre,62.)
for x,d in ((-11.7,15.3),(-19.4,12.6),(-13.,22.6)):
    lamp('Șantier • proiector',xyz(x,d-.3,uscat(d)+2.7),70.,.2,'ffe6c8',xyz(x-1.6,d+1.4,uscat(d)))

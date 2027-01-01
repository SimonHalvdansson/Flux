"""Pitești. The tulip festival in the park by the Argeș, behind it the princely church of Saint George and the snow of the Făgăraș.

The camera looks north, bearing 350 degrees and 20 down. From left to right follow in their true order the oak forest of Trivale on its
ridge (300), the monastery of Curtea de Argeș (327 to 335, far behind, moved nearer), the princely church (340), Moldoveanu (352), the lake
on the Argeș (0 to 20) and the car factory (25, moved in). The church looks at us with its long south side: porch and belfry in
the west on the left, the choir in the east on the right.
The park is drawn larger than the town, as if the viewer stood on a scaffold among the beds: statura(d) gives the height of a person.
Everything comes from memory. Invented: the plan of the park, the fountain, the promenade, the house fronts and the places of the orchards.
"""
from math import atan2, cos, hypot, pi, radians, sin, tau
from random import Random

import numpy as np

from hillside import TreeSpan, aim_camera, color, focus, foliage, key, moments

TINTA, tilt = 4.4, radians(20.)
aim_camera(xyz(0.,-focus*cos(tilt),TINTA+focus*sin(tilt)),20.,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,TINTA))

import backdrop as bd  # reads the camera above
from city_plots import Plots
from civic import frieze, lathe, polygon, rings

zar, liber, lens = Random(1656), Plots(), bd.Lens()
APA = -.36                                      # the lake, the park lies at 0
ZARE = .461                                     # where the valley ends in the frame


def scara(d):
    """Metres of the scene for one real metre, at the festival and in the streets of the town."""
    return .3314-.0093*d if d < 0. else max(.2,.3314-.0052*d)


def statura(d):
    """Height of a grown person at depth d."""
    return 1.72*scara(d)


# --- Materials -------------------------------------------------------------------------------------------------------


def treapta(g, v, jos, sus, pana=1.):
    return g.node('MapRange',v,jos,sus,0.,pana).outputs[0]


def luminos(name, tone, stins=None, **forta):
    """A surface that shines by itself, with a strength for each time of day. stins is its colour without the light."""
    mat = surface(name,tone,.6 if stins is None else .3,0,None,1.)
    bs = mat.node_tree.nodes['Principled BSDF']
    if stins:
        bs.inputs['Base Color'].default_value = color(stins)
    for f,m in moments:
        key(bs.inputs['Emission Strength'],'default_value',forta[m],f)


def panza(name, deschis, inchis, stralucire=.3):
    """Cloth. After dark it lets the lamplight below an awning through."""
    g = bd._Graph(surface(name,deschis,.9,texture=(inchis,(1.7,1.7,.7),.012)))
    g.set(g.bs.inputs['Emission Color'],g.blend(.62,g.bs.inputs['Base Color'].links[0].from_socket,color('ff9f4c'),'MULTIPLY'))
    g.set(g.bs.inputs['Emission Strength'],g.daily({m: stralucire*w for m,w in zip(('day','evening','dawn','dusk','night'),(0.,.08,.24,.75,1.))}))


def apa_linistita(name, tone, lucire):
    """Still water: dark, with a share of the low sky on it."""
    g = bd._Graph(surface(name,tone,.12))
    cer, tonuri = g.node('RGB'), dict(day='8fc7dc',evening='b9b4cc',dusk='5a74aa',night='2c4a78',dawn='a7abca')
    for f,m in moments:
        key(cer.outputs[0],'default_value',color(tonuri[m]),f)
    g.set(g.bs.inputs['Emission Color'],cer.outputs[0])
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',g.node('MapRange',g.noise(1.,3.,(.5,.9,.1)),.38,.68,.25,1.).outputs[0],
                                                 g.daily({m: lucire*w for m,w in zip(('day','evening','dawn','dusk','night'),(1.,1.,.9,.8,.62))})))


for name,tone,shade in (
        ('Alee','e3d0ab','cbb288'), ('Dală','d9cdb8','bcae97'), ('Bordură','ece4d4','cfc4b0'), ('Beton','d5cec1','b4ab9c'), ('Asfalt','85807b','6a655f'), ('Pământ','7a5d43','5b4430'),
        ('Var','f8f2e6','e4dac9'), ('Tencuială','ecdcbf','d6c19c'), ('Crem','f3e2c0','dcc59b'), ('Ocru','e9bf78','cb9b56'), ('Roz','ebb9a3','cf9480'), ('Verde pal','cbd3b3','a9b48d'),
        ('Ruginiu','c4704c','a15537'), ('Panou','e6d8bf','cab99b'), ('Piatră','e2d5be','c4b497'), ('Piatră albă','f0e8d8','d6cab4'), ('Lut','c98a5e','a0653f')):
    surface(name,tone,.82,texture=(shade,(2.4,2.6,2.9),.012))
city_paving(material('Dală'),.62,.42,.22)
for name,tone,shade in (('Țiglă','bd6a48','8d4a31'), ('Țiglă veche','9d6049','70402f'), ('Țiglă nouă','c97f55','a35d3b')):
    city_pantiles(name,tone,shade,rib=.1,course=.055)
for name,tone,shade in (('Lemn','94683f','654428'), ('Lemn deschis','c49c66','98703f'), ('Lemn închis','6d4a30','4a3120'), ('Tulpină','6f5b49','4a3b2e'), ('Scoarță cireș','7b4f43','54342c')):
    surface(name,tone,.8,texture=(shade,(5.,5.,1.1),.012))
city_bond(surface('Tablă','98a5ab',.42,.42,('76858d',(1.4,1.6,.7),.008)),course=.2)
surface('Fier','2f3231',.45,.4)
surface('Oțel','c7ccd0',.3,.72)
surface('Aur','efb845',.26,.72)
surface('Umbră','2f2a26',.9)
surface('Interior','4c3526',.9)
surface('Tâmplărie','f6f2e7',.5)
surface('Piele','cf9a72',.6)
surface('Fân','dcc078',.95,texture=('b89a4f',(6.,6.,2.),.02))
for name,a,b in (('roșu','d23a30','a92820'), ('alb','f9f3e6','e8decb'), ('galben','f2bf3a','d49d24'), ('verde','4f8a4f','3b6d3d'), ('albastru','2f63a8','234c84'), ('portocaliu','ec8a35','cc6c1f'), ('mov','8450a0','663b80'), ('roz','ee93ae','d7718f')):
    panza('Pânză '+name,a,b)
    panza('Haină '+name,a,b,0.)
for name,a,b in (('bleumarin','28365a','1b2743'), ('gri','8a8f96','6d7279'), ('maro','6f5140','523a2d'), ('neagră','2b2a2e','1c1b1f'), ('bej','d8c19a','bca47c'), ('turcoaz','4aa3a0','33827f')):
    panza('Haină '+name,a,b,0.)
luminos('Fereastră','ffb865','55646f',day=.0,evening=.13,dusk=1.05,night=1.45,dawn=.3)
luminos('Geam','ffc27a','5b6b76',day=.0,evening=.03,dusk=.3,night=.38,dawn=.08)
apa_linistita('Apă de bazin','4d9aa0',.55)
lumini = []                                     # (name, place, power, radius, colour) of the lamps


# --- Geometry --------------------------------------------------------------------------------------------------------


class Loc(city_parts):
    """Local axes inside another mesh: u to the right or forward, v away or to the left, w up. k is its scale."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.turn, self.factor = turn+getattr(into,'turn',0.), k*getattr(into,'factor',1.)
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def punct(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.punct(*p) if isinstance(self.into,Loc) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def quad(f, u, y, z, w, h, m):
    """An upright pane in the plane v = y. (u, z) is the middle of its lower edge."""
    f.face([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],m)


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)


def radacina(q):
    while isinstance(q,Loc):
        q = q.into
    return q


def neted(q, start, count):
    """Note that these faces of a batch are parts of a round form."""
    r = radacina(q)
    r.__dict__.setdefault('netede',[]).append((start,start+count))


def rotund(q, u, v, profil_, m, n=8, rot=0., **how):
    """A turned form with round shading."""
    a = len(radacina(q).fs)
    lathe(q,u,v,profil_,m,n,rot,**how)
    neted(q,a,(len(profil_)-1)*n)


def membru(q, drum, raze, m, n=4, capete=True):
    """A limb or a body around a path. raze holds the half width across it and its half height."""
    P, R = np.array(drum,float), np.array([(r,r) if np.isscalar(r) else r for r in raze],float)
    T = unit(np.gradient(P,axis=0))
    lat = np.array((0.,1.,0.)) if abs(unit(P[-1]-P[0])[1]) < .8 else np.array((1.,0.,0.))
    A = unit(lat-(T@lat)[:,None]*T)
    B, a, k = np.cross(T,A), tau*np.arange(n)/n, len(P)
    vs = P[:,None]+A[:,None]*(R[:,:1]*np.cos(a))[...,None]+B[:,None]*(R[:,1:]*np.sin(a))[...,None]
    fs = [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]
    if capete:
        fs += [tuple(reversed(range(n))),tuple(range(k*n-n,k*n))]
    a = len(radacina(q).fs)
    q.add([tuple(p) for p in vs.reshape(-1,3).tolist()],fs,m)
    neted(q,a,(k-1)*n)


def gata(q, name):
    """Hand a finished batch to Blender. Only the forms that were noted as round get round shading."""
    ob = q.draw(name,0,0,0)
    if ob and getattr(q,'netede',None):
        ales = np.zeros(len(ob.data.polygons),bool)
        for a,e in q.netede:
            ales[a:e] = True
        ob.data.polygons.foreach_set('use_smooth',ales.tolist())
    return ob


def lin(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def zgomot(x, y, seed, octaves=3):
    return bd._fractal(np.asarray(x,float),np.asarray(y,float),seed,octaves)


class Linie:
    """A smooth line through points (x, d). Offsets to its left are positive."""
    def __init__(self, *puncte, pas=.3):
        way = np.array(bd._walk([tuple(map(float,p)) for p in puncte],pas))
        self.p, self.t = way[:,:2], way[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])
        self.lung = float(self.s[-1])

    def at(self, s, o=0.):
        """The point at s along the line and o to the left of it, and the direction there."""
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def langa(self, x, d):
        """Offset to the left and place along the line of its nearest point. Takes arrays."""
        x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
        a, b, o, s = self.p[:-1], np.diff(self.p,axis=0), [], []
        ll = np.maximum((b*b).sum(1),1e-9)
        for q in np.array_split(np.stack([x.ravel(),d.ravel()],1),max(1,x.size//3000)):
            r = q[:,None,:]-a
            t = np.clip((r*b).sum(2)/ll,0,1)
            g = r-t[:,:,None]*b
            far = np.hypot(g[...,0],g[...,1])
            i, n = far.argmin(1), np.arange(len(q))
            o.append(far[n,i]*np.where(b[i,0]*r[n,i,1]-b[i,1]*r[n,i,0] < 0,-1.,1.))
            s.append(self.s[i]+t[n,i]*np.sqrt(ll[i]))
        o, s = (np.concatenate(v).reshape(x.shape) for v in (o,s))
        return (float(o),float(s)) if o.ndim == 0 else (o,s)


# --- The lie of the land ---------------------------------------------------------------------------------------------
# The Argeș comes from the mountains, passes behind the town and widens into the lake. MAL is its near shore, on the side of the town,
# DINCOLO the far one. Both run from the back to the right edge.
MAL = Linie((-14.4,90.),(-13.9,80.),(-13.7,70.),(-12.,60.),(-9.1,50.),(-7.1,40.),(-7.5,34.),(-8.4,28.),(-8.5,24.),(-8.,20.),(-6.9,17.),(-5.2,14.2),(-2.,11.8),(.6,9.4),(2.1,6.6),(2.7,3.4),
            (3.7,.2),(6.6,-2.1),(11.,-3.2),(17.,-3.9),(24.,-4.3),(44.,-4.8))
DINCOLO = Linie((-13.2,90.),(-12.7,80.),(-12.3,70.),(-10.4,60.),(-7.3,50.),(-5.2,40.),(-5.4,34.),(-6.1,28.),(-5.9,24.),(-4.8,20.4),(-2.2,16.8),(2.2,13.4),(6.,11.3),(10.,9.9),(15.,9.1),(24.,8.5),(44.,8.2))
oras = bd.City('Pitești',1656,near=13.,far=104.,top=ZARE,level=0.,turn=.23,shrink=.42,cell=(7.4,5.8),storey=.42,pitch=.36,haze=(.02,.27),paint=66.,start=8.)
for x,d,r,h,q in ((13.,44.,12.,1.3,12.),                         # the slope of the car factory
                  (1.,60.,8.,1.2,9.), (9.,80.,10.,1.4,9.), (25.,62.,9.,1.6,10.),      # round hills with orchards
                  (-31.,52.,15.,1.5,20.)):                       # the town climbs towards the forest
    oras.hill(x,d,r,h,q)
sol = np.vectorize(oras.ground)


def capat(x):
    """How far back our own ground reaches. The ground of the kit begins there."""
    return np.interp(x,(-40.,1.,4.,12.,40.),(17.,17.,19.,17.5,16.5))


def nivel(x, d):
    """The level of our own ground."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    lac = np.minimum(MAL.langa(x,d)[0],-DINCOLO.langa(x,d)[0])                # positive on the water
    z = np.interp(lac,(-1.1,-.45,-.05,.5,1.2),(0.,-.03,-.2,-.62,-1.3))
    return z+sol(x,d)+.05*zgomot(.16*x,.16*d,5)*lin((-7.-d)/3.)


def pe_apa(x, d):
    return float(MAL.langa(x,d)[0]) > 0. > float(DINCOLO.langa(x,d)[0])


# --- The plan of the park --------------------------------------------------------------------------------------------
# The beds follow the lines of a stream that parts round the fountain and round the ring of the dancers. s runs along the stream,
# n across it, both in real metres. curent(s, n) names a line of the stream, loc(s, c) finds the place on it.
FANTANA, HORA = (2.9,-15.2), (-6.1,-13.4)
A_, B_ = .3314, .0093
E0 = A_-B_*FANTANA[1]


def in_plan(x, d):
    e = A_-B_*np.asarray(d,float)
    return np.asarray(x,float)/e, -np.log(e/E0)/B_


def din_plan(n, s):
    e = E0*np.exp(-B_*np.asarray(s,float))
    return np.asarray(n,float)*e, (A_-e)/B_


ax = np.array(bd._walk([(-3.6,-58.),(-3.3,-48.),(-2.4,-40.),(-.4,-32.),(1.9,-24.),(2.9,-15.2),(1.9,-9.6),(-.6,-4.6),(-3.6,1.)],.3))[:,:2]
_n, _s = in_plan(*ax.T)
mijloc = lambda s: np.interp(s,_s,_n)
R1, R2 = 7.6, 5.4                               # the round squares of the fountain and of the dancers, in real metres
_x, _y = in_plan(*HORA)
S2, N2 = float(_y), float(_x-mijloc(_y))
_N = np.arange(-75.,75.,.05)


def curent(s, n):
    n = np.asarray(n,float)
    out = n-R1*R1*n/np.maximum(s*s+n*n,R1*R1)
    return out-R2*R2*(n-N2)/np.maximum((s-S2)**2+(n-N2)**2,R2*R2)


def loc(s, c):
    """The place (x, d) on the line c at s."""
    s, c = np.broadcast_arrays(np.asarray(s,float),np.asarray(c,float))
    n = np.empty(s.shape)
    for v in np.unique(s):
        aici = s == v
        n[aici] = np.interp(c[aici],np.maximum.accumulate(curent(v,_N)+1e-7*_N),_N)
    return din_plan(n+mijloc(s),s)


def pe_curent(x, d):
    """The coordinates (s, c) of a place in the park."""
    n, s = in_plan(x,d)
    return s, curent(s,n-mijloc(s))


ARC = .012                                      # the ends of the beds bend towards the lake, away from the middle path


def plasa(name, xs, ds, z, keep, m, campuri=None):
    """Ground over a grid of lines, where keep(x, d) is true."""
    X, D = np.meshgrid(np.asarray(xs,float),np.asarray(ds,float),indexing='ij')
    i, j = np.nonzero(keep(.5*(X[1:,1:]+X[:-1,:-1]),.5*(D[1:,1:]+D[:-1,:-1])))
    n = X.shape[1]
    f = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    folosit, f = np.unique(f,return_inverse=True)
    X, D = X.ravel()[folosit], D.ravel()[folosit]
    ob = mesh(name,[xyz(*p) for p in np.stack((X,D,z(X,D)),1).tolist()],f.reshape(-1,4).tolist(),m,True)
    for label,fn in (campuri or {}).items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(fn(X,D),0.,1.2).astype(np.float32))
    return ob


largime = np.vectorize(lens.reach)

group('08  •  Lacul și parcul')
w = bd._Graph(material('Fjord'))
rampa = w.bs.inputs['Base Color'].links[0].from_node.color_ramp
rampa.elements[0].color, rampa.elements[1].color = color('0c8478'),color('4cc0ab')
w.bs.inputs['Roughness'].default_value = .1
w.nt.nodes['Bump'].inputs['Distance'].default_value = .03
BARAJ = Linie((18.5,-4.3),(22.7,9.))               # the weir, seen from the lake
for nume,semn,apa in (('Lacul Argeș',1.,lambda x,d: APA), ('Lacul Argeș • aval',-1.,lambda x,d: APA-.55)):
    plasa(nume,np.arange(-10.6,42.,.42),np.arange(-6.6,19.,.42),
      lambda x,d: np.vectorize(oras.base)(d)+apa(x,d)+.007*np.cos(1.3*x-1.1*d+np.sin(.7*x+.9*d))+.005*np.sin(2.9*x+2.3*d),
      lambda x,d: (MAL.langa(x,d)[0] > -.7)&(DINCOLO.langa(x,d)[0] < .7)&(np.abs(x) < largime(d)+5.)&(semn*BARAJ.langa(x,d)[0] > -.4),'Fjord')


def rau():
    """The river upstream of the lake, a bright ribbon that leads to the mountains. Its far end belongs to the painted distance."""
    for name,mat,ds in (('Lacul Argeș • râul','Fjord',np.arange(18.7,65.9,.9)), ('Valley • Argeș',bd._wet(oras.haze,oras.sky),np.arange(65.5,84.,.9))):
        a, b = (np.interp(ds,q.p[::-1,1],q.p[::-1,0]) for q in (MAL,DINCOLO))
        # The narrow upstream ribbon tucks under the bank past the church.
        vs = [(x+f*(y-x)+e*oras.size(d),d,oras.base(d)+APA*oras.size(d)) for x,y,d in zip(a,b,ds) for f,e in ((0.,-1.28),(0.,0.),(.5,0.),(1.,0.),(1.,.82))]
        mesh(name,[xyz(*map(float,v)) for v in vs],[(5*i+j,5*i+j+1,5*i+j+6,5*i+j+5) for i in range(len(ds)-1) for j in range(4)],mat,True)


rau()


def gazon(name, inchis, deschis):
    """Spring turf. Trodden earth, sand and fallen petals show where the attributes of the mesh ask for them."""
    g = bd._Graph(surface(name,deschis,.93,texture=(inchis,(1.3,1.3,2.2),.02)))
    fir = g.noise(4.6,4.)
    out = g.blend(treapta(g,g.math('MULTIPLY_ADD',g.noise(2.6,4.),.5,g.math('MULTIPLY',g.noise(.4,2.),.5)),.4,.6),color(inchis),color(deschis))
    for camp,a,b,tare in (('Mal','a9a07c','c9c09a',.7), ('Petale','f0b6c6','fbe3e8',1.5)):
        cat = g.math('MULTIPLY_ADD',g.math('SUBTRACT',fir,.5),tare,g.node('Attribute',attribute_name=camp).outputs['Fac'])
        out = g.blend(treapta(g,cat,.42,.58),out,g.blend(treapta(g,g.noise(3.7,3.),.36,.64),color(a),color(b)))
    g.set(g.bs.inputs['Base Color'],out)


gazon('Gazon','587f33','86ad49')
CIRESI = ((-10.35,-1.2,2.3), (3.25,-1.5,2.2), (-12.7,-4.5,2.5), (-16.7,-4.4,2.6), (-20.6,-5.,2.7), (-24.2,-5.4,2.8), (-2.7,-8.8,2.), (5.2,-7.7,1.9), (12.3,-4.55,2.2), (14.2,-4.75,2.3), (22.9,-5.2,2.6),
          (-9.3,-9.4,2.1), (9.3,-8.,2.1), (19.6,-8.3,2.4))        # place and height of the cherries
plasa('Open forum',np.concatenate([np.arange(-36.,-24.,.8),np.arange(-24.,24.,.4),np.arange(24.,37.,.8)]),np.concatenate([np.arange(-54.,-10.,.8),np.arange(-10.,20.1,.4)]),nivel,
      lambda x,d: (nivel(x,d)-sol(x,d) > -1.25)&(np.abs(x) < largime(d)+3.5)&(d < capat(x)),'Gazon',
      dict(Mal=lambda x,d: 1.1*lin((np.minimum(MAL.langa(x,d)[0],-DINCOLO.langa(x,d)[0])+.42)/.3),
           Petale=lambda x,d: .62*sum(np.exp(-((x-a-.15)**2+(d-b)**2)/(.5*h)**2) for a,b,h in CIRESI)))

# ---------------------------------------------------------------------------------------------------------------------
group('20  •  Simfonia lalelelor')
CULORI = dict(rosu=('d4202c','ee4434','a81522'), galben=('f8c51c','ffe04f','e79f0c'), alb=('fdf8ec','fffdf7','efe3cd'), portocaliu=('f6861a','ffab3c','dc6410'), roz=('f277a6','faa8c8','d9548a'), mov=('7a3aa6','9e63c6','572484'))
TONURI = [h for c in CULORI.values() for h in c]+['3f6f35','5d8f41','7fab55','2f552c']
petale = Batch([foliage('Lalea '+h,h) for h in TONURI])
numar = {c: 3*i for i,c in enumerate(CULORI)}
arta = np.random.default_rng(1656)
SUS = np.array((0.,0.,1.))
for c,h in dict(rosu='a02a26',galben='c79c28',alb='c9cbb0',portocaliu='c46a22',roz='c26c86',mov='66407c').items():
    surface('Strat '+c,h,.93,texture=('4c7234',(3.2,3.2,3.2),.03))
surface('Strat verde','5c8a3c',.93,texture=('40642c',(3.2,3.2,3.2),.03))

# A bed runs from s0 to s1 between the lines c0 and c1. Its ribbons share the width and close to a point at both ends.
PATURI = []


def pat(s0, s1, c0, c1, *culori, varf=(5.,5.)):
    PATURI.append((s0,s1,c0,c1,culori,varf))


def in_pat(p, s, c):
    """The place across a bed, -1 to 1 inside it, and how far inside its ends the point lies."""
    s0, s1, c0, c1, _, (v0,v1) = p
    t = s-ARC*c*c
    capete = np.sqrt(np.clip(1.-np.clip((s0+v0-t)/v0,0.,1.)**2,0.,1.))*np.sqrt(np.clip(1.-np.clip((t-s1+v1)/v1,0.,1.)**2,0.,1.))
    in_ = (t > s0)&(t < s1)
    return np.where(in_,(c-(c0+c1)/2)/np.maximum(.5*(c1-c0)*capete,1e-6),9.), capete


for semn in (-1,1):
    def P(s0, s1, a, b, *culori, varf=(5.,5.)):
        pat(s0,s1,*((a,b) if semn > 0 else (-b,-a)),*(culori if semn > 0 else culori[::-1]),varf=varf)
    if semn > 0:
        P(-62.,-33.,1.9,6.5,'rosu','portocaliu','galben')
        P(-31.6,-14.2,1.9,6.5,'mov','roz','alb')
        P(-62.,-38.,7.1,11.7,'alb','roz','mov')
        P(-36.6,-14.2,7.1,11.7,'galben','portocaliu','rosu')
        P(-11.,15.,1.9,6.5,'galben','rosu')
        P(-11.,14.,7.1,11.7,'alb','roz','mov')
        P(-60.,-30.,14.9,19.5,'mov','roz','alb')
        P(-28.6,-14.2,14.9,19.5,'rosu','portocaliu','galben')
        P(-60.,-34.,20.1,24.7,'galben','portocaliu','rosu')
        P(-32.6,-14.2,20.1,24.7,'alb','roz','mov')
        P(-11.,12.,14.9,19.5,'portocaliu','galben')
        P(-11.,11.,20.1,24.7,'rosu','alb','rosu')
        P(-50.,-14.2,28.,33.,'rosu','galben','mov')
        P(-11.,8.,28.,33.,'roz','alb','mov')
        P(-11.,5.,34.,39.,'galben','portocaliu','rosu')
        P(-40.,-14.2,34.,39.,'mov','roz','alb')
    else:
        P(-62.,-36.,1.9,6.5,'mov','roz','alb')
        P(-34.6,-14.2,1.9,6.5,'galben','portocaliu','rosu')
        P(-62.,-31.,7.1,11.7,'rosu','portocaliu','galben')
        P(-29.6,-14.2,7.1,11.7,'alb','roz','mov')
        P(-11.,13.,1.9,6.5,'roz','mov')
        P(-11.,-1.6,7.1,11.7,'rosu','galben')
        P(-11.,13.,17.1,20.4,'galben','portocaliu')                # round the ring of the dancers
        P(-11.,12.,20.9,24.7,'mov','roz','alb')
        P(-60.,-34.,14.9,19.5,'alb','roz','mov')
        P(-32.6,-14.2,14.9,19.5,'rosu','portocaliu','galben')
        P(-60.,-30.,20.1,24.7,'galben','portocaliu','rosu')
        P(-28.6,-14.2,20.1,24.7,'mov','roz','alb')
        P(-50.,-14.2,28.,33.,'rosu','galben','alb')
        P(-11.,6.,28.,33.,'mov','roz','alb')
        P(-40.,-14.2,34.,39.,'mov','alb','roz')
        P(-11.,4.,34.,39.,'rosu','portocaliu','galben')


def paturi():
    """The soil of the beds, a low mound in the colour of its flowers. It sinks into the lawn at its edges."""
    p = city_parts()
    for k in PATURI:
        s0, s1, c0, c1, culori, (v0,v1) = k
        n = max(8,round((s1-s0)/1.1))
        t = s0+(s1-s0)*(.5-.5*np.cos(pi*np.linspace(.02,.98,n+1)))
        cap = np.sqrt(np.clip(1.-np.clip((s0+v0-t)/v0,0.,1.)**2,0.,1.))*np.sqrt(np.clip(1.-np.clip((t-s1+v1)/v1,0.,1.)**2,0.,1.))
        q = np.unique(np.concatenate([np.linspace(-1.,1.,len(culori)+1),[-1.05,1.05,-.9,.9]]))
        C_ = (c0+c1)/2+.5*(c1-c0)*cap[:,None]*q[None,:]
        x, d = loc(t[:,None]+ARC*C_*C_,C_)
        e = A_-B_*d
        z = nivel(x,d)+np.where(np.abs(q) > 1.,-.05,np.where(np.abs(q) > .99,.05,.1))[None,:]*e/.5
        i, j = np.meshgrid(np.arange(n),np.arange(len(q)-1),indexing='ij')
        m = len(q)
        F = np.stack((i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j),-1).reshape(-1,4)
        vs = np.stack((x,d,z),-1).reshape(-1,3).tolist()
        for b_ in range(m-1):
            j_ = .5*(q[b_]+q[b_+1])
            c = 'verde' if abs(j_) > .9 else culori[min(len(culori)-1,max(0,int((j_+1.)/2.*len(culori))))]
            p.add([],[],'Strat '+c)
            k0 = len(p.vs)
            sel = F[(j == b_).ravel()]
            u, r = np.unique(sel,return_inverse=True)
            p.vs.extend(vs[v] for v in u.tolist())
            p.fs.extend(tuple(k0+int(v) for v in f) for f in r.reshape(-1,4).tolist())
            p.ids.extend([p.slots['Strat '+c]]*len(sel))
    p.draw('Crop rotation',0,0,0)


def junta(b, colturi, tonuri):
    """Add quads given as an array (n, 4, 3) in camera-local metres."""
    k, n = len(b.vs), len(colturi)
    p = colturi.reshape(-1,3)
    b.vs.extend(map(tuple,np.stack((C*p[:,0]+S*p[:,1],-S*p[:,0]+C*p[:,1],p[:,2]),-1).tolist()))
    b.fs.extend((i,i+1,i+2,i+3) for i in range(k,k+4*n,4))
    b.ids.extend(np.asarray(tonuri).tolist())


def flori(P, inalt, cap, ton, bogat):
    """Tulips at the points P: height of the stem, width of the flower and first tone. bogat adds leaves and a second ring of petals."""
    n = len(P)
    if not n:
        return
    a = arta.uniform(0.,tau,n)
    aplecat = np.stack((arta.normal(.05,.07,n),arta.normal(0.,.07,n),np.ones(n)),1)
    varf = P+aplecat*inalt[:,None]
    r, h = .5*cap, 1.18*cap
    nuanta = arta.choice((0,0,1,1,2),n)
    inele = ((0.,1.,1.,0),(1.05,.8,1.06,1)) if bogat else ((0.,1.,1.,0),)
    for o,raza,sus,mai in inele:
        for i in range(3 if bogat else 4):
            b = a+o+tau*i/(3 if bogat else 4)
            u, v = np.stack((np.cos(b),np.sin(b),0*b),1), np.stack((-np.sin(b),np.cos(b),0*b),1)
            R, H = (raza*r)[:,None], (sus*h)[:,None]
            jos = varf+.22*R*u
            burta = varf+.52*H*SUS
            colt = np.stack((jos,burta+R*(.86*u-.72*v),varf+.8*R*u+H*SUS,burta+R*(.86*u+.72*v)),1)
            junta(petale,colt,ton+np.where((nuanta+mai*(i%2)) > 2,0,nuanta+mai*(i%2)))
    lat = np.array((1.,0.,0.))*(.1*cap)[:,None]
    junta(petale,np.stack((P-lat,P+lat,varf+.1*h[:,None]*SUS+lat,varf+.1*h[:,None]*SUS-lat),1),np.full(n,20))
    for o in (.5,.5+pi) if bogat else (.5,):
        b = a+o+arta.normal(0.,.3,n)
        u, v = np.stack((np.cos(b),np.sin(b),0*b),1), np.stack((-np.sin(b),np.cos(b),0*b),1)
        L = (inalt*arta.uniform(.75,1.05,n))[:,None]
        junta(petale,np.stack((P,P+.2*L*u+.5*L*SUS-.13*L*v,P+.42*L*u+.95*L*SUS,P+.2*L*u+.5*L*SUS+.13*L*v),1),arta.choice((18,19,19,20,21),n))


def planteaza(pas=.5):
    """Set the tulips in offset rows, closer together with the distance."""
    d, puncte = -52., []
    while d < -4.:
        g = pas*(A_-B_*d)
        l = float(lens.reach(d))+1.
        x = np.arange(-l,l,g)
        puncte.append(np.stack((x+arta.uniform(-.24,.24,len(x))*g+(len(puncte)%2)*.5*g,d+arta.uniform(-.24,.24,len(x))*g),1))
        d += .87*g
    Q = np.concatenate(puncte)
    s, c = pe_curent(*Q.T)
    cate = 0
    for k in PATURI:
        t, cap = in_pat(k,s,c)
        culori = k[4]
        ales = np.abs(t) < 1.-.12/np.maximum(cap*.5*(k[3]-k[2]),.2)
        q, t = Q[ales], t[ales]
        i = np.clip(((t+1.)/2.*len(culori)).astype(int),0,len(culori)-1)
        ton = np.array([numar[c_] for c_ in culori])[i]
        strain = arta.random(len(q)) < .012
        ton[strain] = 3*arta.integers(0,6,strain.sum())
        e = A_-B_*q[:,1]
        P = np.stack((*q.T,nivel(*q.T)+.07*e/.5),1)
        inalt, cap = e*arta.uniform(.46,.64,len(q)), e*arta.uniform(.27,.33,len(q))
        for bogat in (True,False):
            f = (q[:,1] < -21.) == bogat
            flori(P[f],inalt[f],cap[f],ton[f],bogat)
        cate += len(q)
    print('LALELE',cate,'triunghiuri',2*len(petale.fs),flush=True)


paturi()
planteaza()

# --- Paths -----------------------------------------------------------------------------------------------------------
PROM = Linie((-44.,-8.8),(-22.,-8.3),(-12.,-8.),(-5.,-7.3),(1.,-6.1),(5.,-5.),(9.,-5.2),(14.,-5.9),(22.,-6.3),(44.,-6.9))
LAT = 1.3, 12.3, 14.3, 25.3, 27.2, 46.          # half the middle path, then the two edges of every side path
TAIE = -13.6, -11.6                             # the cross path
ULTIM = 21.                                     # the middle path ends here at the square of the church


def fasie(p, x, d, m, sus=.03, margini=(True,True)):
    """A paved strip from arrays of places, one row for every step along it. Its long edges sink into the lawn."""
    z = nivel(x,d)+sus
    a, b = x.shape
    vs = np.stack((x,d,z),-1).reshape(-1,3).tolist()
    fs = [(i*b+j,i*b+j+1,(i+1)*b+j+1,(i+1)*b+j) for i in range(a-1) for j in range(b-1)]
    if (x[0,-1]-x[0,0])*(d[1,0]-d[0,0])-(d[0,-1]-d[0,0])*(x[1,0]-x[0,0]) < 0.:
        fs = [f[::-1] for f in fs]
    p.add(vs,fs,m)
    for j,da in zip((0,b-1),margini):
        if da:
            k = [vs[i*b+j] for i in range(a)]
            f = [(i,i+1,a+i+1,a+i) for i in range(a-1)]
            p.add(k+[(u,v,w-.09) for u,v,w in k],f if j else [q[::-1] for q in f],'Bordură')


def alei():
    p = city_parts()
    s = np.unique(np.round(np.concatenate([np.arange(-64.,ULTIM+.1,1.1),R1*np.cos(np.linspace(0.,pi,25)),[ULTIM]]),4))
    s = s[s <= ULTIM]
    x, d = loc(s[:,None],np.array([-LAT[0],-1e-4,1e-4,LAT[0]])[None,:])       # the middle path opens into the round square
    fasie(p,x,d,'Alee')
    for semn in (-1,1):
        for a,b in ((LAT[1],LAT[2]),(LAT[3],LAT[4])):
            t = np.arange(-64.,19.-.012*a*a*.4,1.1)
            x, d = loc(t[:,None],semn*np.array([a,(a+b)/2,b])[None,:])
            fasie(p,x,d,'Alee')
        for a,b in ((LAT[0],LAT[1]),(LAT[2],LAT[3]),(LAT[4],LAT[5])):
            c = semn*np.linspace(a,b,max(3,round((b-a)/1.1)))
            x, d = loc(np.array(TAIE)[None,:]+ARC*c[:,None]**2,np.repeat(c[:,None],2,1))
            fasie(p,x,d,'Alee')
    # The ring of the dancers with its opening to the side path.
    a, r = np.meshgrid(np.linspace(0.,tau,45),R2*scara(HORA[1])*np.array([.01,.34,.67,1.]),indexing='ij')
    fasie(p,HORA[0]+r*np.cos(a),HORA[1]+r*np.sin(a),'Dală')
    s = np.linspace(S2-1.9,S2+1.9,9)
    x, d = loc(s,np.full(9,-LAT[2]))
    u = R2*scara(HORA[1])*.999
    v = np.clip((d-HORA[1])/u,-.9,.9)
    u, v = HORA[0]+u*np.sqrt(1.-v*v), HORA[1]+u*v
    f = np.linspace(0.,1.,4)
    fasie(p,u[:,None]+(x-u)[:,None]*f,v[:,None]+(d-v)[:,None]*f,'Dală',margini=(False,False))
    # The square of the church and the street in front of the houses.
    u, v = np.array([PROM.at(s,1.05)[:2] for s in np.arange(0.,PROM.lung,.5)]).T
    x = np.unique(np.concatenate([np.arange(-28.,2.7,.8),[-18.2,-17.9,-13.9,-13.6,-11.2,-10.3,-10.,-9.8,2.6]]))
    jos = np.where(x > -9.81,np.interp(x,u,v),np.interp(x,(-28.,-20.,-11.2,-9.8),(-3.,-2.9,-2.6,float(np.interp(-9.8,u,v)))))
    sus = np.interp(x,(-28.,-18.2,-17.9,-13.9,-13.6,-10.3,-10.,2.6),(.2,.2,3.2,3.2,1.2,1.2,3.4,1.3))
    f = np.linspace(0.,1.,7)
    fasie(p,x[:,None]+0.*f,jos[:,None]+(sus-jos)[:,None]*f,'Dală',margini=(False,False))
    k = np.arange(0.,PROM.lung,.6)
    q = np.array([[PROM.at(v,o)[:2] for o in (-1.05,0.,1.05)] for v in k])
    fasie(p,q[...,0],q[...,1],'Alee',.034)
    p.draw('Gravel',0,0,0)


alei()

# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Biserica Domnească')


def zidarie(name, pas=.235, caramida=('b5563c','96422d'), tencuiala=('f1dfbf','dcc49c'), parte=.5):
    """Bands of brick and of plaster, as Wallachian masons laid them. Upright bricks divide the plaster into panels."""
    g = bd._Graph(surface(name,tencuiala[0],.84,texture=(tencuiala[1],(2.6,2.8,3.1),.012)))
    x, y, z = g.node('SeparateXYZ',g.node('TexCoord').outputs['Object']).outputs
    lung, rand = g.math('ADD',x,y), g.math('FRACT',g.math('DIVIDE',z,pas))
    banda = g.math('MULTIPLY',treapta(g,rand,.0,.035),g.math('SUBTRACT',1.,treapta(g,rand,parte,parte+.035)))
    panou = g.math('FRACT',g.math('ADD',g.math('DIVIDE',lung,.46),g.math('MULTIPLY',g.math('FLOOR',g.math('DIVIDE',z,pas)),.5)))
    drept = g.math('SUBTRACT',1.,treapta(g,g.math('ABSOLUTE',g.math('SUBTRACT',panou,.5)),.055,.085))
    masca = g.math('MAXIMUM',banda,g.math('MULTIPLY',drept,.85))
    rost = g.math('FRACT',g.math('DIVIDE',z,pas*parte/3.))                  # three courses in every band of brick
    ros = g.blend(treapta(g,g.noise(3.,3.,(2.4,2.4,5.)),.36,.64),color(caramida[1]),color(caramida[0]))
    ros = g.blend(g.math('MULTIPLY',g.math('SUBTRACT',1.,treapta(g,rost,.0,.16)),.45),ros,color('d9bd9b'))
    g.set(g.bs.inputs['Base Color'],g.blend(masca,g.bs.inputs['Base Color'].links[0].from_socket,ros))
    return name


zidarie('Zidărie')
surface('Cărămidă','ad503a',.84,texture=('8c3d2a',(4.,4.,6.),.012))
surface('Tencuială veche','efdcba',.84,texture=('d8c096',(2.6,2.8,3.1),.012))
surface('Cornișă','f2e4c8',.8,texture=('dcc8a2',(2.6,2.8,3.1),.01))


def firide(f, u0, u1, n, z0, z1, t=.16, stalp=.2, m='Zidărie', sus=.18, arc=8):
    """A row of blind arches in the plane v = 0, t deep. The wall behind them stands at v = t."""
    L = (u1-u0)/n
    r = L/2-stalp
    zs = z1-sus-r
    A = [(r*cos(a),zs+r*sin(a)) for a in np.linspace(0.,pi,arc+1)]
    for i in range(n+1):                                          # piers
        a, e = (u0 if i == 0 else u0+i*L-stalp), (u1 if i == n else u0+i*L+stalp)
        f.face([(a,0,z0),(e,0,z0),(e,0,z1),(a,0,z1)],m)
    for i in range(n):
        c = u0+(i+.5)*L
        for (a,h),(e,k) in zip(A,A[1:]):                          # spandrels and the soffit
            f.face([(c+e,0,k),(c+a,0,h),(c+a,0,z1),(c+e,0,z1)],m)
            f.face([(c+a,0,h),(c+e,0,k),(c+e,t,k),(c+a,t,h)],'Cărămidă')
        f.face([(c-r,0,z0),(c-r,t,z0),(c-r,t,zs),(c-r,0,zs)],'Tencuială veche')
        f.face([(c+r,t,z0),(c+r,0,z0),(c+r,0,zs),(c+r,t,zs)],'Tencuială veche')
        for q, w in ((r+.13,'Cărămidă'),):                        # a ring of bricks on edge round the arch
            for (a,h),(e,k) in zip(A,A[1:]):
                s, o = q/r, .035
                P = lambda u, v, z: (c+u,v,zs+z)
                x0, y0, x1, y1 = a, h-zs, e, k-zs
                f.face([P(x1,-o,y1),P(x0,-o,y0),P(s*x0,-o,s*y0),P(s*x1,-o,s*y1)],w)
                f.face([P(s*x0,-o,s*y0),P(s*x0,0,s*y0),P(s*x1,0,s*y1),P(s*x1,-o,s*y1)],w)
                f.face([P(x0,0,y0),P(x0,-o,y0),P(x1,-o,y1),P(x1,0,y1)],w)


def fereastra_ingusta(f, u, y, z, w, h, sticla='Fereastră', rama='Piatră albă', b=.16):
    """A narrow round-headed window with a stone surround in the wall v = y."""
    def contur(x, o):
        return [(u-w/2-x,z-o),(u+w/2+x,z-o),(u+w/2+x,z+h-w/2)]+[(u+(w/2+x)*cos(a),z+h-w/2+(w/2+x)*sin(a)) for a in np.linspace(0,pi,7)[1:-1]]+[(u-w/2-x,z+h-w/2)]
    afara, inauntru = contur(b,b), contur(0.,0.)
    n = len(afara)
    f.add([(p,y,q) for p,q in afara]+[(p,y-.08,q) for p,q in afara]+[(p,y-.08,q) for p,q in inauntru]+[(p,y-.012,q) for p,q in inauntru],
          [(a+i,a+(i+1)%n,a+n+(i+1)%n,a+n+i) for a in (0,n,2*n) for i in range(n)],rama)
    f.face([(p,y-.02,q) for p,q in inauntru],sticla)
    f.block(u+.012,y-.035,z+h/2,.05,.03,h,'Tâmplărie')
    for i in (1,2):
        f.block(u,y-.034,z+h*(.3*i+.02),w,.026,.045,'Tâmplărie')


def zimti(f, u0, u1, z, h=.2, pas=.34, m='Cărămidă'):
    """A course of bricks set on their corners."""
    n = max(1,round((u1-u0)/pas))
    p = (u1-u0)/n
    for i in range(n):
        u = u0+(i+.5)*p
        f.add([(u-p/2,-.02,z),(u,-.02-.42*p,z),(u+p/2,-.02,z),(u-p/2,-.02,z+h),(u,-.02-.42*p,z+h),(u+p/2,-.02,z+h)],[(0,1,4,3),(1,2,5,4),(3,4,5),(2,1,0)],m)


def laturi(q, puncte):
    """Frames that look at the sides of a counterclockwise outline from outside, with their lengths."""
    for (a,b_),(c,e) in zip(puncte,puncte[1:]):
        yield Loc(q,a,b_,0,atan2(e-b_,c-a)), hypot(c-a,e-b_)


STREASINA = 8.2


def perete(f, L, ferestre=(), jos=True, dublu=False):
    """One side of the church: plinth, two rows of blind arches with a moulded belt between them, brick teeth below the eaves."""
    n = max(1,round(L/2.05))
    f.face([(0,.16,.8),(L,.16,.8),(L,.16,STREASINA),(0,.16,STREASINA)],'Zidărie')
    f.block(L/2,.05,.4,L+.24,.42,1.1,'Piatră')
    f.block(L/2,.03,.98,L+.12,.3,.1,'Piatră albă')
    if jos:
        firide(f,0,L,n,1.03,4.55)
    f.block(L/2,.04,4.62,L+.06,.24,.14,'Cornișă')
    zimti(f,0,L,4.69)
    f.block(L/2,.0,4.97,L+.16,.36,.16,'Cornișă')
    f.block(L/2,.04,5.1,L+.06,.24,.1,'Cărămidă')
    firide(f,0,L,n,5.15,7.35,stalp=.24)
    f.block(L/2,.04,7.42,L+.06,.24,.14,'Cornișă')
    zimti(f,0,L,7.49)
    zimti(f,.17,L-.17,7.7)
    f.block(L/2,-.06,7.99,L+.3,.5,.2,'Cornișă')
    for i in ferestre:
        fereastra_ingusta(f,(i+.5)*L/n,.16,1.75,.56,1.95)


def cruce(q, u, v, w, h, m='Aur'):
    rotund(q,u,v,[(w-.02,.05*h),(w+.05*h,.12*h),(w+.13*h,.13*h),(w+.22*h,.04*h)],m,8)
    q.block(u,v,w+.6*h,.07*h,.06*h,.85*h,m)
    q.block(u,v,w+.72*h,.5*h,.055*h,.07*h,m)
    q.block(u,v,w+.9*h,.26*h,.055*h,.06*h,m)


def turla(q, u, r, z0, z1, h, n=12, deschis=False):
    """A round tower on a square base: slender shafts, narrow windows between blind arches, a flared metal roof."""
    t = Loc(q,u,0)
    a = 2.32*r
    frieze(t,0,0,[(z0-2.6,a,a),(z0-.1,a,a)],'Zidărie')
    for k in range(4):
        f = Loc(t,0,0,0,k*pi/2)
        f = Loc(f,-a/2,-a/2)
        f.block(a/2,-.02,z0-.72,a+.1,.14,.14,'Cornișă')
        zimti(f,0,a,z0-.62)
        f.block(a/2,-.06,z0-.3,a+.24,.34,.16,'Cornișă')
    frieze(t,0,0,[(z0-.22,a+.5,a+.5),(z0-.14,a+.5,a+.5),(z0+.32,2.1*r,2.1*r)],'Tablă')
    b_ = pi/n
    lathe(t,0,0,[(z0-.1,r),(z1,r)],'Zidărie',n,b_)
    rotund(t,0,0,[(z0+.16,1.1*r),(z0+.4,1.1*r),(z0+.46,1.02*r)],'Cornișă',n,b_)
    l = 2*r*sin(b_)
    for k in range(n):
        c = Loc(t,0,0,0,tau*k/n)
        y = -r*cos(b_)
        f = Loc(c,0,y)
        w, sus = .56*l, z1-.62
        zs = sus-w/2
        A = [(w/2*cos(x),zs+w/2*sin(x)) for x in np.linspace(0,pi,7)]
        S_ = 1.34
        for (p,h0),(e,h1) in zip(A,A[1:]):                        # the arch and its shafts stand out from the drum
            f.face([(e,-.09,h1),(p,-.09,h0),(S_*p,-.09,zs+S_*(h0-zs)),(S_*e,-.09,zs+S_*(h1-zs))],'Cărămidă')
            f.face([(S_*p,-.09,zs+S_*(h0-zs)),(S_*p,0,zs+S_*(h0-zs)),(S_*e,0,zs+S_*(h1-zs)),(S_*e,-.09,zs+S_*(h1-zs))],'Cărămidă')
            f.face([(p,0,h0),(p,-.09,h0),(e,-.09,h1),(e,0,h1)],'Cărămidă')
        for s in (-1,1):
            f.vertical(s*.62*w,-.05,z0+.42,zs,.085,'Cornișă',n=6)
        if k%2 == 0:
            fereastra_ingusta(f,0,0,z0+1.1,.42*l,zs+.38*w-z0-1.15,'Interior' if deschis else 'Fereastră',b=.07)
        else:
            f.face([(-.36*w,-.012,z0+.95),(.36*w,-.012,z0+.95),(.36*w,-.012,zs+.2*w),(0,-.012,zs+.4*w),(-.36*w,-.012,zs+.2*w)],'Tencuială veche')
        zimti(f,-l/2,l/2,z1-.42,.18,.3)
    rotund(t,0,0,[(z1-.5,1.05*r),(z1-.42,1.06*r)],'Cornișă',n,b_,caps=False)
    rotund(t,0,0,[(z1-.22,1.09*r),(z1-.08,1.16*r),(z1+.02,1.16*r)],'Cornișă',n,b_)
    rotund(t,0,0,[(z1,1.3*r),(z1+.06,1.31*r),(z1+.2*h,.98*r),(z1+.45*h,.66*r),(z1+.72*h,.32*r),(z1+h,.05)],'Tablă',2*n,b_)
    for k in range(n):                                            # the seams of the roof
        x = tau*k/n+b_
        P = [(1.31*r,z1+.07),(.98*r,z1+.2*h),(.66*r,z1+.45*h),(.32*r,z1+.72*h),(.06,z1+h)]
        for (p,h0),(e,h1) in zip(P,P[1:]):
            t.tube((p*cos(x),p*sin(x),h0+.02),(e*cos(x),e*sin(x),h1+.02),.045,'Tablă',n=4)
    cruce(t,0,0,z1+h,1.75)


BISERICA = (-2.8,2.4,.02,-.17)
KB = .34


def biserica():
    b = city_parts()
    q = Loc(b,*BISERICA,KB)
    sud = [(-10.5,-4.8),(-.1,-4.8),(.6,-6.5),(2.2,-7.4),(4.4,-7.4),(6.,-6.5),(6.7,-4.8),(10.2,-4.8),(10.2,-4.1),(12.4,-3.4),(14.,-1.35),(14.,1.35),(12.4,3.4),(10.2,4.1),(10.2,4.8)]
    ferestre = ((1,3),(),(0,),(0,),(0,),(),(),(),(0,),(0,),(0,),(),(),())
    for (f,L),g in zip(laturi(q,sud),ferestre):
        if L > 1.:
            perete(f,L,g)
        else:
            f.block(L/2+.02,.1,4.1,L-.08,.2,8.2,'Zidărie')
    q.face([(-10.5,4.8,0),(10.2,4.8,0),(10.2,4.8,STREASINA),(-10.5,4.8,STREASINA)][::-1],'Zidărie')
    # The porch in the west: arches on eight-sided columns, a low parapet between them, the door in the shade behind.
    vest = [(-15.4,4.6),(-15.4,-4.6),(-10.5,-4.6)]
    q.block(-13.,0,.4,5.1,9.4,1.1,'Piatră')
    q.block(-13.,0,.93,4.9,9.2,.06,'Dală')
    q.face([(-10.52,4.6,.9),(-10.52,-4.6,.9),(-10.52,-4.6,6.2),(-10.52,4.6,6.2)],'Tencuială veche')
    f = Loc(q,-10.52,4.6,0,-pi/2)
    fereastra_ingusta(f,4.6,0,1.0,1.5,3.3,'Interior','Piatră albă',.34)
    f.block(4.6,-.04,2.3,.06,.05,2.6,'Lemn')
    q.block(-13.,0,6.32,4.8,9.1,.14,'Tencuială veche')
    for f,L in laturi(q,vest):
        n = 3 if L > 6. else 2
        l = L/n
        r = l/2-.3
        zs = 5.7-r
        A = [(r*cos(a),zs+r*sin(a)) for a in np.linspace(0,pi,11)]
        for y,s in ((0.,1),(.42,-1)):                             # the arcade wall, front and back
            for i in range(n):
                c = (i+.5)*l
                for (a,h),(e,k) in zip(A,A[1:]):
                    f.face([(c+e,y,k),(c+a,y,h),(c+a,y,6.2),(c+e,y,6.2)][::s],'Zidărie')
                    if s > 0:
                        f.face([(c+a,0,h),(c+e,0,k),(c+e,.42,k),(c+a,.42,h)],'Cărămidă')
                        o = 1.1
                        f.face([(c+e,-.04,k),(c+a,-.04,h),(c+o*a,-.04,zs+o*(h-zs)),(c+o*e,-.04,zs+o*(k-zs))],'Cărămidă')
                for a,e in ((c-l/2,c-r),(c+r,c+l/2)):
                    f.face([(a,y,zs),(e,y,zs),(e,y,6.2),(a,y,6.2)][::s],'Zidărie')
        for i in range(n+1):
            u = min(L-.24,max(.24,i*l))
            lathe(f,u,.21,[(.95,.3),(1.2,.3),(1.28,.22),(zs-.32,.2),(zs-.24,.3),(zs+.02,.34)],'Piatră albă',8,pi/8)
        for i in range(n):
            if not (n == 3 and i == 1):
                f.block((i+.5)*l,.21,1.36,l-.4,.24,.86,'Zidărie')
                f.block((i+.5)*l,.21,1.84,l-.36,.36,.12,'Piatră albă')
        f.block(L/2,.0,6.28,L+.16,.36,.16,'Cornișă')
        zimti(f,0,L,6.4)
        f.face([(0,.0,6.36),(L,.0,6.36),(L,.0,7.4),(0,.0,7.4)],'Zidărie')
        f.block(L/2,.04,7.42,L+.06,.24,.14,'Cornișă')
        zimti(f,0,L,7.49)
        zimti(f,.17,L-.17,7.7)
        f.block(L/2,-.06,7.99,L+.3,.5,.2,'Cornișă')
    q.block(-10.6,4.4,4.,.2,.4,8.,'Zidărie')
    for i in range(4):                                            # steps
        q.block(-15.9-.36*i,0,.82-.21*i-.6,1.,3.4+.5*i,1.2,'Piatră albă' if i%2 else 'Piatră')
    # Roofs. The eaves reach far out, the half cones of the choir and the side apse lean on the long one.
    e = 1.
    z = STREASINA-.12
    frieze(q,-2.6,0,[(z,25.6+2*e,9.6+2*e),(z+.14,25.6+2*e,9.6+2*e),(z+1.4,22.6,7.4),(z+3.1,17.4,.12)],'Tablă')
    for u,v,r,a,c in ((3.3,-4.5,4.1,2.2,6),(10.,0,5.2,2.7,8)):
        lathe(q,u,v,[(z+.004,r),(z+.144,r),(z+.5*a,.56*r),(z+a,.04)],'Tablă',16,pi/16)
    q.tube((-11.3,0,z+3.1),(6.1,0,z+3.1),.12,'Tablă',n=6)
    turla(q,-7.2,2.3,11.4,17.1,3.1,deschis=True)
    turla(q,3.3,1.95,11.4,17.0,2.9)
    gata(b,'Biserica Domnească')
    return q


B = biserica()

# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Carpații')


def carpati():
    """From the back: the wall of the Făgăraș with Piatra Craiului and Cozia beside it, three planes of foothills, the ridge of Trivale."""
    creasta = [(-34,1.3),(-25,2.),(-21.6,2.5),(-19,1.9),(-15.5,1.05),(-13.4,.8),(-11.6,1.6),(-9.7,2.05),(-8.6,1.9),(-7.1,2.2),(-6.1,2.4),(-5.,3.45),(-4.1,3.3),(-3.3,2.8),(-2.3,3.4),(-1.3,3.1),(.3,3.15),(1.2,2.95),(2.,3.8),(2.7,3.55),(3.4,3.),
               (4.2,3.3),(5.,3.),(5.7,3.35),(6.6,3.15),(7.8,2.6),(9.4,2.2),(11.3,2.8),(13.2,2.5),(15.5,2.6),(17.4,1.9),(19.6,1.7),(21.2,2.4),(22.6,2.5),(24.4,2.),(27,1.4),(34,1.7)]
    bd.mountains('Făgăraș',creasta,d=212.,foot=.437,haze=.24,sky=.16,snow=1.15,treeline=.26,rugged=.86,seed=12,rock=('7d7f90','5b6076'),cover=('4d6a66','6b8378'),detail=.66)
    bd.hills('Muntii impaduriti',[(-34,1.75),(-26,1.5),(-20,1.25),(-15,1.6),(-10.5,1.1),(-6,1.45),(-2,1.15),(2.4,1.42),(7,1.1),(11,1.55),(16,1.2),(21,1.7),(27,1.4),(34,1.7)],
             d=182.,foot=.4435,haze=.4,sky=.12,seed=5,woods=('28577e','4f8396'),canopy=.05,rugged=.42,detail=.55)
    bd.hills('Dealuri inalte',[(-34,1.4),(-27,1.5),(-21,1.2),(-16,1.35),(-11.5,.95),(-8.4,1.3),(-4.6,.85),(-.5,1.2),(4,.85),(8.6,1.35),(13,.95),(18,1.45),(24,1.1),(34,1.3)],
             d=158.,foot=.4515,haze=.33,sky=.08,seed=19,woods=('285e52','5d9470'),canopy=.08,rugged=.34,detail=.55)
    livezi = bd.hills('Dealuri cu livezi',[(-34,1.),(-26,1.1),(-19,.9),(-13,.95),(-9.,1.12),(-5.4,.62),(-1.6,.98),(3.4,.6),(7.,1.),(11.5,.62),(16,1.05),(21,.7),(27,1.05),(34,.9)],
             d=132.,foot=.461,haze=.26,sky=.06,seed=33,woods=('4c7a45','93ad5e'),canopy=.06,rugged=.3,lights=(40,-30,30),detail=.55)
    trivale = bd.hills('Trivale',[(-36,4.7),(-29,4.5),(-24,4.),(-20,3.45),(-16.4,2.8),(-13.4,2.),(-11.2,1.15),(-9.6,.5),(-8.4,.0),(34,.0)],
             d=112.,foot=.468,haze=.12,sky=.03,seed=48,woods=('48732f','86a94a'),canopy=.16,skirt=lambda u: 2.6 if u < -8.6 else 0.,detail=.7)
    return livezi, trivale


LIVEZI, TRIVALE = carpati()

# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Orașul')


def pavat(x, d):
    """Whether (x, d) lies on the square of the church, on the street or before the theatre. No tree of the town grows there."""
    return x > -10.4 and d < 6.6 or d < .3 or -18.2 < x < -13.6 and d < 3.6


def casa_veche(b, x, d, turn, w, l, perete, tigla, fel='pridvor', prelata=('roșu','alb'), k=1.):
    """A merchant's house in real metres: shops below, above them a wooden veranda or tall windows, and a hipped roof of tiles."""
    q = Loc(b,x,d,float(nivel(x,d)),turn,k*scara(d))
    liber.reserve(x,d,(w+2.)*q.factor,(l+3.)*q.factor,turn,fixed=True)
    H, ies, n = 6.9, 1.7 if fel == 'pridvor' else 0., max(3,round(w/2.7))
    p = w/n
    q.block(0,0,H/2-.5,w,l,H+1.,perete)
    f = Loc(q,0,-l/2)
    f.block(0,-.03,.2,w+.1,.14,.9,'Piatră')
    for i in range(n):
        u = (i+.5)*p-w/2
        lat = .74*p if i != n//2 else 1.3                          # shop windows and the door between them
        f.block(u,-.03,1.5,lat+.3,.1,2.9,'Lemn închis')
        quad(f,u,-.09,.75 if i != n//2 else .1,lat,1.42 if i != n//2 else 2.1,'Fereastră' if i != n//2 else 'Lemn')
        quad(f,u,-.09,2.35+.2*(i == n//2)-.1,lat,.4,'Fereastră')
        f.block(u+.012,-.1,1.65,.07,.04,1.9,'Lemn închis')
        if ies == 0. or i%2 == 0 and fel != 'pridvor':
            for j in range(4):
                c = -lat/2-.25+j*(lat+.5)/4
                f.face([(u+c,-1.25,2.3),(u+c+(lat+.5)/4,-1.25,2.3),(u+c+(lat+.5)/4,-.08,3.05),(u+c,-.08,3.05)],'Pânză '+prelata[j%2])
                f.face([(u+c,-1.25,2.06),(u+c+(lat+.5)/4,-1.25,2.06),(u+c+(lat+.5)/4,-1.25,2.3),(u+c,-1.25,2.3)],'Pânză '+prelata[j%2])
        z = 4.25 if ies else 4.35
        f.block(u,-.02,z+.75,1.35,.08,1.95,'Tâmplărie')
        quad(f,u,-.07,z-.02,1.05,1.6,'Fereastră' if (i+int(7*x))%3 else 'Geam')
        f.block(u+.012,-.08,z+.78,.08,.03,1.6,'Tâmplărie')
        if not ies:
            f.block(u,-.09,z-.3,1.6,.24,.14,'Piatră albă')
            f.block(u,-.09,z+1.86,1.6,.24,.16,'Piatră albă')
    if ies:                                                       # the veranda: floor, posts with brackets, a railing of turned bars
        f.block(0,-ies/2,3.45,w+.3,ies,.18,'Lemn')
        f.block(0,-ies+.1,6.68,w+.2,.2,.24,'Lemn închis')
        for z in (3.72,4.52):
            f.block(0,-ies+.12,z,w,.1,.09,'Lemn deschis')
        for i in range(n+1):
            u = min(w/2-.1,max(-w/2+.1,i*p-w/2))
            f.block(u,-ies+.12,3.4,.2,.2,6.6,'Lemn închis')
            for s in (-1,1):
                if abs(u+s*.7) < w/2:
                    f.tube((u,-ies+.12,5.75),(u+s*.75,-ies+.12,6.6),.07,'Lemn închis',n=4)
        for i in range(round(w/.32)):
            f.block((i+.5)*w/round(w/.32)-w/2,-ies+.12,4.12,.07,.06,.76,'Lemn deschis')
    else:
        for z in (3.5,H-.1):
            f.block(0,-.08,z,w+.2,.26,.22,'Piatră albă')
        for s in (-1,1):
            f.block(s*(w/2-.25),-.05,H/2+.3,.5,.14,H-.5,'Piatră albă')
    for s in (-1,1):
        g = Loc(q,s*w/2,0,0,s*pi/2)
        for i in (-1,1):
            for z in (1.,4.35):
                g.block(i*l/4,-.02,z+.75,1.3,.08,1.85,'Tâmplărie')
                quad(g,i*l/4,-.07,z,1.,1.55,'Fereastră' if i > 0 else 'Geam')
                g.block(i*l/4+.012,-.08,z+.78,.07,.03,1.55,'Tâmplărie')
    a, e = w/2+.75, (l+ies)/2+.75
    h, v = .7*min(a,e), -ies/2
    r, s_ = max(.05,a-.82*e), max(.05,e-.82*a)
    frieze(q,0,v,[(H-.05,2*a-.3,2*e-.3),(H+.05,2*a,2*e),(H+.18,2*a,2*e),(H+.18+h,2*r,2*s_)],tigla)
    for i in (-1,1):
        for j in (-1,1):
            q.tube((i*a,v+j*e,H+.2),(i*r,v+j*s_,H+.2+h),.12,'Țiglă veche',n=5)
    q.tube((-r,v-s_,H+.2+h),(r,v+s_,H+.2+h),.14,'Țiglă veche',n=6)
    for s,c in ((-1,.42),(1,.2)):
        q.block(s*c*w,v+.3*e,H+.6*h+.9,.75,.6,1.9,perete)
        q.block(s*c*w,v+.3*e,H+.6*h+1.9,.95,.8,.18,'Piatră')
        q.block(s*c*w,v+.3*e,H+.6*h+2.1,.5,.4,.3,'Țiglă veche')
    return q


def bloc(b, x, d, turn, w, l, et, zid, panou, k=.125):
    """An apartment block of the seventies in real metres. Loggias with coloured parapets alternate with windows."""
    q = Loc(b,x,d,float(nivel(x,d)),turn,k)
    liber.reserve(x,d,(w+3.)*k,(l+5.)*k,turn,fixed=True)
    s = 2.8
    H = s*et+1.
    q.block(0,0,H/2-.8,w,l,H+1.6,zid)
    q.block(0,0,H+.25,w+.4,l+.4,.6,'Beton')
    for u in (-.27*w,.24*w):
        q.block(u,.1*l,H+1.6,4.,4.4,2.7,panou)
        q.block(u,.1*l,H+3.05,4.6,5.,.3,'Beton')
        q.vertical(u+1.2,.1*l,H+3.,H+6.6,.08,'Fier',n=4)
    f, n = Loc(q,0,-l/2), max(4,round(w/3.4))
    p = w/n
    f.block(0,-.12,.75,w,.3,2.3,'Beton')
    for i in range(n):
        u, fel = (i+.5)*p-w/2, i%4
        if fel == 1:                                              # the staircase
            f.block(u,-.1,H/2+.4,.8*p,.3,H-1.,panou)
        for j in range(et):
            z, lumina = 1.+s*j, 'Fereastră' if zar.random() < .36 else 'Geam'
            if fel == 1:
                quad(f,u,-.27,z+.9,.34*p,1.1,lumina)
            elif fel == 3:
                quad(f,u,-.04,z+.85,.62*p,1.6,'Tâmplărie')
                quad(f,u,-.07,z+1.,.52*p,1.3,lumina)
            else:
                quad(f,u,-.05,z+.2,.9*p,2.3,'Umbră')
                quad(f,u+.12*p,-.08,z+.25,.42*p,1.95,lumina)
                f.block(u,-.65,z+.55,.94*p,1.3,1.1,panou if (i+j)%5 else 'Panou')
                if zar.random() < .22:                            # closed in with glass by its owner
                    f.block(u,-.62,z+1.75,.92*p,1.2,1.3,'Tâmplărie')
                    quad(f,u,-1.24,z+1.2,.84*p,1.05,lumina)
    for z in range(1,et):
        f.block(0,-.03,1.+s*z,w,.12,.22,'Beton')
    g = Loc(q,w/2,0,0,pi/2)
    for j in range(et):
        for i in (-1,1):
            quad(g,i*l/4,-.03,1.85+s*j,1.8,1.6,'Tâmplărie')
            quad(g,i*l/4,-.06,2.+s*j,1.5,1.3,'Fereastră' if zar.random() < .3 else 'Geam')
    g.block(0,-.05,H/2,.24*l,.2,H-.4,panou)


def teatru(b, x, d, turn, k):
    """A white theatre in real metres: a glazed foyer behind slender pillars below a broad roof slab, the stage tower behind."""
    q = Loc(b,x,d,float(nivel(x,d)),turn,k)
    liber.reserve(x,d-1.*k,34.*k,27.*k,turn,fixed=True)
    q.block(0,-.8,.2,31.,23.,1.6,'Piatră albă')
    for i in range(3):
        q.block(0,-12.8-.55*i,.72-.27*i-.5,16.+2.*i,1.2,1.,'Piatră albă' if i%2 else 'Piatră')
    q.block(0,2.5,5.4,28.,14.,9.,'Var')
    q.block(0,4.5,11.,17.,9.5,12.,'Var')
    for z in (12.4,13.6,14.8,16.):
        q.block(0,4.5,z,17.25,9.75,.3,'Tencuială')
    q.block(0,4.5,17.15,17.6,10.1,.4,'Piatră albă')
    f = Loc(q,0,-4.5)
    for i in range(10):                                           # the foyer
        u = (i-4.5)*2.5
        quad(f,u,-.1,1.1,2.25,7.4,'Fereastră')
        f.block(u+1.25,-.14,4.8,.2,.12,7.6,'Tâmplărie')
    f.block(0,-.14,4.6,25.,.16,.4,'Tâmplărie')
    for s in (-1,1):
        f.block(s*13.4,-.1,5.4,1.8,.3,9.,'Piatră')
        quad(f,s*13.4,-.3,2.6,1.3,6.2,'Pânză '+('roșu' if s < 0 else 'mov'))
    q.block(0,-3.,9.6,31.,18.4,1.2,'Var')
    q.block(0,-3.,9.6,31.3,18.7,.5,'Piatră albă')
    for i in range(6):
        q.block((i-2.5)*4.4,-7.6,10.45,2.4,2.,.5,'Tencuială')
        q.block((i-2.5)*4.4,-7.6,10.74,2.,1.6,.12,'Geam')
    for i in range(8):
        lathe(q,(i-3.5)*4.,-11.2,[(.9,.26),(9.,.5)],'Var',4,pi/4)
    g = Loc(q,14.,2.5,0,pi/2)
    for i in range(9):
        g.block((i-4)*1.45,-.12,5.2,.5,.3,8.2,'Piatră albă')
    return q


b = city_parts()
for x,d,t,w,l,m,tigla,fel,pr in (
        (-23.7,.3,.09,13.5,9.,'Var','Țiglă','pridvor',('roșu','alb')), (-19.6,.9,.05,11.5,8.6,'Ocru','Țiglă veche','fatada',('verde','alb')), (-11.9,2.3,-.05,12.2,9.,'Var','Țiglă','pridvor',('roșu','alb')),
        (-24.6,5.8,.12,12.,8.6,'Roz','Țiglă nouă','fatada',('albastru','alb')), (-21.2,6.6,.07,10.,8.4,'Var','Țiglă','fatada',('galben','alb')),
        (-10.9,7.6,.06,11.,8.4,'Ocru','Țiglă nouă','fatada',('verde','alb')), (-7.7,8.6,-.04,10.6,8.,'Var','Țiglă','pridvor',('roșu','alb')), (-4.5,9.3,-.1,9.6,7.6,'Roz','Țiglă veche','fatada',('galben','alb')),
        (-9.6,12.2,.1,10.4,8.,'Crem','Țiglă','fatada',('albastru','alb'))):
    casa_veche(b,x,d,t,w,l,m,tigla,fel,pr)
gata(b,'Case de negustori')
b = city_parts()
teatru(b,-15.7,5.4,.03,.175)
gata(b,'Teatrul')
b = city_parts()
for x,d,t,w,et,m,o in ((-24.4,11.,.1,37.4,9,'Crem','Ruginiu'), (-19.2,12.2,-.05,30.6,10,'Var','Panou'), (-14.2,11.6,.09,27.2,8,'Crem','Ruginiu'), (-22.3,15.6,.04,34.,8,'Panou','Crem'), (-16.4,15.9,.0,30.6,9,'Crem','Ruginiu'), (-11.4,15.4,-.1,23.8,8,'Var','Panou')):
    bloc(b,x,d,t,w,11.5,et,m,o)
b.draw('Blocuri',0,0,0)

# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Valea Argeșului')
vale = bd.City('Valea Argeșului',1716,near=13.,far=104.,top=ZARE,level=0.,turn=-.3,shrink=.4,cell=(6.2,4.4),storey=.26,pitch=.24,street=.16,warp=.26,haze=(.02,.27),paint=66.,start=8.)
vale.bumps = oras.bumps
UZINA, KU = (14.4,33.,.08), .86


def culca(b, sus=.05):
    """Lay a flat model over the ground of the valley."""
    b.vs = [(x,d,z+oras.ground(x,d)+sus) for x,d,z in b.vs]
    return b


def uzina():
    """The car factory: long white halls with rooflights, an office block, new cars in rows and the oval test track."""
    b = city_parts()
    q = Loc(b,*UZINA[:2],0.,UZINA[2],KU)
    alb, dunga, tabla, sticla = 'f6f4ee','4c86b4','b9c2c6','honey'
    def pajiste(u0, u1, v0, v1, m, z=0.):
        n, r = max(1,round((u1-u0)/1.5)), max(1,round((v1-v0)/1.5))
        q.add([(u0+(u1-u0)*i/n,v0+(v1-v0)*j/r,z) for i in range(n+1) for j in range(r+1)],[(i*(r+1)+j,(i+1)*(r+1)+j,(i+1)*(r+1)+j+1,i*(r+1)+j+1) for i in range(n) for j in range(r)],m)
    pajiste(-9.4,3.2,-6.2,-.6,'8b8785',.03)
    pajiste(-9.4,10.6,-.6,.3,'8b8785',.03)
    for u0,u1,v0,v1,h in ((-6.4,3.4,.6,3.4,1.),(4.,10.4,.8,3.8,1.15),(-8.6,.8,4.6,7.4,1.05),(1.6,9.8,5.,8.,.95)):
        c, w, l = (u0+u1)/2, u1-u0, v1-v0
        q.block(c,(v0+v1)/2,h/2-.2,w,l,h+.4,alb)
        q.block(c,v0-.02,.8*h,w+.04,.06,.13,dunga)
        for i in range(int(w/.62)):
            quad(q,u0+.4+.62*i,v0-.02,.34*h,.4,.2,sticla if zar.random() < .5 else 'cool')
        for i in range(int(w/.8)):                                # a saw-tooth of rooflights
            u = u0+.4+.8*i
            q.add([(u,v0+.12,h),(u+.62,v0+.12,h),(u,v0+.12,h+.26),(u,v1-.12,h),(u+.62,v1-.12,h),(u,v1-.12,h+.26)],[(0,1,2),(1,4,5,2),(3,0,2,5),(4,3,5)],tabla if i%2 else 'dfe4e4')
    q.block(-8.3,1.4,.85,1.7,1.,1.9,alb)
    for j in range(5):
        q.block(-8.3,.88,.42+.34*j,1.6,.06,.15,sticla if j%2 else 'cool')
    q.vertical(11.4,5.6,-.3,3.4,.17,'e9e4da',.11,8)
    for z in (2.4,2.9):
        q.vertical(11.4,5.6,z,z+.2,.16,'c8453a',.15,8)
    vopsea = ('d8352c','f4f1ea','2f62a4','f2bd2c','3e8a53','e9792a','b8bfc4','28313c','7fb4cf','a33b6a')
    for r in range(8):                                            # new cars, sorted by colour in short runs
        c = zar.choice(vopsea)
        for i in range(32):
            if zar.random() < .2:
                c = zar.choice(vopsea)
            if zar.random() < .95:
                u, v = -9.+.37*i, -5.7+.62*r
                q.block(u,v,.1,.21,.4,.1,c)
                q.block(u,v+.02,.18,.17,.22,.08,'cool')
                q.block(u,v+.02,.225,.16,.16,.02,c)
    # The test track, an oval with a white edge, and cars at speed on it.
    n, cu, cv, ru, rv = 40, 7.6, -3.7, 4.3, 2.3
    P = lambda t, o, z=.05: (cu+(ru+o)*cos(t),cv+(rv+o)*sin(t),z)
    for i in range(n):
        s, e = tau*i/n, tau*(i+1)/n
        for o,u,m,z in ((-.3,.3,'77716f',.05),(.3,.37,'f3efe6',.055),(-.37,-.3,'f3efe6',.055)):
            q.face([P(s,o,z),P(s,u,z),P(e,u,z),P(e,o,z)],m)
        if i%4 == 0:
            c = Loc(q,*P(s,.0),s+pi/2)
            c.block(0,0,.12,.42,.21,.12,vopsea[(i//4*3)%10])
            c.block(-.03,0,.21,.22,.17,.09,'cool')
    vale.reserve(*q.punct(.5,1.)[:2],22.5*KU,15.5*KU,UZINA[2])
    bd.veil(culca(b),oras.air(33.),.12,oras.sky).draw('Uzina de automobile',0,0,0)


uzina()


def turn_mic(b, u, v, r, z0, z1, h, baza, rasucit=0., n=8, m=('f1e8d4','a08e70'), cap='8b999f'):
    """A tower on a square base. rasucit twists its windows round the drum."""
    if baza:
        b.block(u,v,z0-baza*.32,baza,baza,baza*.66,m[0])
        b.block(u,v,z0-.1,1.1*baza,1.1*baza,.5,'dccdb0')
    P = lambda i, t, q=1.: (u+r*q*cos(tau*i/(2*n)+rasucit*t),v+r*q*sin(tau*i/(2*n)+rasucit*t),z0+(z1-z0)*t)
    for j in range(6):
        for i in range(2*n):
            t, s = j/6, (j+1)/6
            q = .985 if i%2 and 0 < j < 5 else 1.
            b.face([P(i,t,q),P(i+1,t,q),P(i+1,s,q),P(i,s,q)],m[1] if i%2 and 0 < j < 5 else m[0])
    lathe(b,u,v,[(z1-.5,1.04*r),(z1-.2,1.2*r),(z1+.15,1.22*r)],'dccdb0',2*n)
    lathe(b,u,v,[(z1+.1,1.14*r),(z1+.16*h,1.2*r),(z1+.36*h,.98*r),(z1+.6*h,.46*r),(z1+.8*h,.17*r),(z1+h,.05*r)],cap,2*n)
    b.vertical(u,v,z1+h-.1,z1+h+1.9,.11,'e9b64c',n=4)
    b.block(u,v,z1+h+1.2,1.1,.12,.2,'e9b64c')


def manastirea():
    """The monastery church of Curtea de Argeș in real metres, seen from the south-east. Its west front with the two twisted towers is on the left."""
    b, P, U, R, G = city_parts(), 'f1e8d4','dccdb0','8b999f','e2b04a'
    b.block(0,0,.4,37.,25.,2.4,U)
    b.block(-6.5,0,8.4,16.,18.,13.6,P)
    b.block(6.,0,8.4,12.,11.5,13.6,P)
    for u,v,r in ((6.5,-5.2,4.9),(6.5,5.2,4.9),(12.,0.,4.9)):
        lathe(b,u,v,[(1.6,r),(15.2,r)],P,12)
        lathe(b,u,v,[(8.3,r+.25),(8.9,r+.25)],U,12)
        lathe(b,u,v,[(14.4,r+.2),(15.,r+.7),(15.5,r+.7),(17.6,.3)],R,12)
        lathe(b,u,v,[(14.2,r+.2),(14.9,r+.6)],U,12)
        for i in range(12):
            c = Loc(b,u,v,0,tau*i/12)
            quad(c,0.,-r*cos(pi/12)-.04,3.,.9,4.2,'a08e70')
            quad(c,0.,-r*cos(pi/12)-.04,10.4,1.3,2.4,'d2c19c')
    for z,o,h in ((8.6,.5,.6),(14.7,1.,.7)):
        b.block(-6.5,0,z,16.+o,18.+o,h,U)
        b.block(6.,0,z,12.+o,11.5+o,h,U)
    f = Loc(b,-6.5,-9.)
    for i in range(5):
        quad(f,(i-2)*3.1,-.04,2.8,1.9,5.,'d2c19c')
        quad(f,(i-2)*3.1,-.08,3.4,.8,3.8,'a08e70')
        polygon(f,[((i-2)*3.1+.95*cos(t),11.7+.95*sin(t)) for t in np.linspace(0,tau,11)[:-1]],-.1,.1,G if i%2 else 'd2c19c')
    frieze(b,-6.5,0,[(15.,17.6,19.6),(15.4,17.6,19.6),(17.6,9.5,9.5)],R)
    frieze(b,6.,0,[(15.,13.,13.),(15.4,13.,13.),(18.6,6.,.3)],R)
    turn_mic(b,6.2,0.,3.5,20.4,29.6,6.2,9.)
    turn_mic(b,-3.6,0.,3.2,19.4,27.4,5.6,8.4)
    for v in (-5.6,5.6):
        turn_mic(b,-11.6,v,1.9,18.4,25.6,4.4,4.8,1.5)
    b.block(-15.4,0,5.,2.,7.,7.6,P)
    return b


def schitul():
    """A small white monastery among the trees, in real metres."""
    b, P, R = city_parts(), 'f8f3e8','7a5a4a'
    b.block(0,0,2.8,15.,6.6,6.4,P)
    for u,v,r in ((3.6,-3.2,2.5),(7.6,0.,2.9)):
        lathe(b,u,v,[(-.4,r),(6.,r)],P,10)
        lathe(b,u,v,[(5.9,r+.6),(6.2,r+.6),(8.2,.2)],R,10)
    frieze(b,0,0,[(6.,16.6,8.2),(6.3,16.6,8.2),(9.,10.,.3)],R)
    turn_mic(b,3.,0.,1.7,9.2,14.4,3.6,4.2,cap='7f8d93')
    turn_mic(b,-5.4,0.,1.5,9.2,13.4,3.4,3.8,cap='7f8d93')
    for i in range(5):
        quad(Loc(b,0,-3.3),-6.+1.9*i,-.05,1.8,.8,2.6,'honey')
    for x,y,w,t in ((-17.,3.,13.,.1),(16.,6.,12.,-.2),(-10.,12.,14.,0.)):
        q = Loc(b,x,y,0,t)
        q.block(0,0,2.,w,6.,5.4,P)
        frieze(q,0,0,[(4.6,w+1.4,7.4),(4.9,w+1.4,7.4),(7.8,w-5.,.3)],R)
        for i in range(4):
            quad(q,(i-1.5)*w/4.4,-3.05,1.4,1.,1.6,'honey')
    return b


x, d, z = LIVEZI.slope(-8.05,.4)
bd.put(manastirea(),'Mănăstirea Argeșului',x,d,z,-.18,haze=.15,flood=.55,paint=True,sky=.05,scale=.1)
x, d, z = TRIVALE.slope(-15.2,.34)
bd.put(schitul(),'Mănăstirea Trivale',x,d,z,.12,haze=.1,flood=.4,paint=True,sky=.03,scale=.082)

# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Podul, barajul și malul')
surface('Spumă','eef6f5',.35)
surface('Apă albă','c3e4e0',.3)
surface('Apă verde','86c9c1',.25)
luminos('Lampă','ffd9a0','f4ead6',day=.0,evening=.5,dusk=2.6,night=3.4,dawn=.7)
VOPSEA = ('c8332c','f2efe8','2f5f9e','d9a62f','3f7f57','aeb6bb','2b3038','7aa7bd','e8e2d4','93313a')


def masina(q, u, v, z, a, culoare, k=1.):
    """A small car in real metres. Its nose points along u."""
    c = Loc(q,u,v,z,a,k)
    for e in (-1.25,1.25):
        c.block(e,0,.3,.62,1.66,.6,'Fier')
    rings(c,[[(e*2.02*g,f*.82*g,h) for e,f in ((-1,-1),(1,-1),(1,1),(-1,1))] for h,g in ((.28,.96),(.45,1.),(.86,1.),(.96,.95))],culoare)
    rings(c,[[(-1.55,-.7,.96),(1.,-.7,.96),(1.,.7,.96),(-1.55,.7,.96)],[(-1.2,-.6,1.42),(.32,-.6,1.42),(.32,.6,1.42),(-1.2,.6,1.42)]],'Geam')
    c.block(-.44,0,1.44,1.44,1.16,.06,culoare)
    for f in (-1,1):
        c.block(2.,f*.58,.7,.06,.3,.18,'Lampă')
        c.block(-2.,f*.6,.76,.06,.24,.2,'Haină roșu')


luminos('Lalea coral','ff3658','dc274e',day=0.,evening=.24,dusk=1.5,night=2.,dawn=.55)
luminos('Lalea aurie','ffa327','ffab2d',day=0.,evening=.28,dusk=1.6,night=2.1,dawn=.65)
surface('Tijă de cupru','367e6f',.46,.25)


def lampa_lalea(q, x, d, z, k, m):
    """Tulip festival lamps. Six folded glass petals around a bright centre."""
    f = Loc(q,x,d,z,0.,k)
    f.vertical(0.,0.,0.,.68,.035,'Tijă de cupru',.024,6)
    for s in (-1,1):
        p = (s*.22,.03*s,.35+s*.06)
        f.face([(0,0,.15),p,(s*.36,.05*s,.66+s*.08),(.11*s,0,.44)],'Tijă de cupru')
    rotund(f,0.,0.,[(.61,.025),(.74,.16),(.915,.115),(.97,.01)],'Lampă',6)
    for j in range(6):
        a = j*tau/6
        def p(r,t,h):
            return (r*cos(a+t),r*sin(a+t),h)
        lo, hi = p(.05,0,.61), p(.191,0,1.13-.06*(j%2))
        for s in (-1,1):
            rim = p(.23,s*pi/6,.914)
            f.face([lo,p(.23,0,.805),rim,p(.168,s*pi/6,.72)][::s],m)
            f.face([p(.23,0,.805),hi,rim][::s],m)


def podul():
    """The long road bridge: a deck of concrete beams on eight pairs of columns."""
    b = city_parts()
    A, E, Z, lat, n = (2.3,5.4), (15.6,10.2), .66, 1.3, 9
    L = hypot(E[0]-A[0],E[1]-A[1])
    q = Loc(b,*A,0.,atan2(E[1]-A[1],E[0]-A[0]))
    for i in range(1,n):
        for v in (-.4,.4):
            q.vertical(i*L/n,v,APA-.7,Z-.24,.085,'Beton',n=8)
        q.block(i*L/n,0,Z-.24,.24,1.2,.12,'Beton')
    for v in (-.48,-.16,.16,.48):
        q.block(L/2,v,Z-.1,L,.1,.18,'Beton')
    q.block(L/2,0,Z+.02,L+.3,lat,.08,'Beton')
    for v in (-lat/2,lat/2):
        q.block(L/2,v,Z+.03,L+.3,.06,.16,'Piatră albă')
        q.tube((0,v,Z+.36),(L,v,Z+.36),.014,'Oțel',n=4)
        q.tube((0,v,Z+.24),(L,v,Z+.24),.008,'Oțel',n=3)
        for i in range(int(L/.36)+1):
            q.block(.36*i,v,Z+.22,.022,.022,.3,'Oțel')
    q.block(L/2,0,Z+.068,L+.3,.88,.016,'Asfalt')
    for i in range(int(L/.6)):
        q.block(.3+.6*i,0,Z+.079,.26,.022,.008,'Bordură')
    for u0,u1 in ((-2.1,0.),(L+2.6,L)):                            # the ramps
        s = 1 if u1 > u0 else -1
        for m,w,o in (('Beton',lat/2,0.),('Asfalt',.44,.016)):
            q.face([(u0,-w,.02+o),(u1,-w,Z+.06+o),(u1,w,Z+.06+o),(u0,w,.02+o)][::s],m)
        for v in (-1,1):
            q.face([(u0,v*lat/2,-.5),(u1,v*lat/2,-.5),(u1,v*lat/2,Z+.06),(u0,v*lat/2,.02)][::-v*s],'Beton')
    for i in range(8):
        u, v = (i+.6)*L/8, -.6 if i%2 else .6
        q.vertical(u,v,Z+.05,Z+1.02,.016,'Oțel',.011,5)
        q.tube((u,v,Z+1.),(u,.45*v,Z+1.06),.01,'Oțel',n=4)
        q.block(u,.4*v,Z+1.05,.05,.13,.03,'Lampă')
    for i in range(1,n):
        u = i*L/n
        lampa_lalea(q,u,-.68,Z+.1,.75,'Lalea coral' if i%2 else 'Lalea aurie')
        q.block(u,-.491,Z-.18,.43,.146,.065,'Lampă')
        lumini.append(('Reflexie',q.punct(u,-.604,Z-.31),4.,.08,'ffa575'))
    for u,v,c in ((1.1,-.22,0),(3.2,-.22,1),(4.1,.22,2),(6.4,-.22,3),(7.6,.22,4),(9.4,.22,0),(10.2,-.22,5),(12.6,-.22,2),(12.9,.22,7)):
        masina(q,u,v,Z+.075,0. if v < 0 else pi,VOPSEA[c],.158)
    gata(b,'Podul peste lac')


podul()


def barajul():
    """The weir: concrete piers with steel gates between them, a walkway on top and foaming water below."""
    b = city_parts()
    q = Loc(b,*BARAJ.p[0].tolist(),0.,BARAJ.at(1.)[2])
    L, n = BARAJ.lung, 8
    p = L/n
    for i in range(n+1):
        u = i*p
        rings(q,[[(u-.19,-1.1,z),(u+.19,-1.1,z),(u+.19,.6,z),(u,.95,z),(u-.19,.6,z)] for z in (-2.,1.2)],'Beton')
        q.block(u,-.3,1.72,.42,.7,.9,'Crem')
        q.block(u,-.3,2.21,.54,.84,.09,'Beton')
        quad(Loc(q,u,.05,0,pi),0.,-.01,1.62,.2,.28,'Fereastră')
        if i < n:
            q.block(u+p/2,.32,-.6,p-.36,.1,1.75,'Haină albastru')
            for z in (-.25,.02,.24):
                q.block(u+p/2,.39,z,p-.36,.06,.05,'Oțel')
            for k in range(9):                                    # ragged tongues of water run down to the river
                a, w, l = u+.24+(p-.48)*(k+.5)/9, (p-.4)/9*zar.uniform(.4,.62), zar.uniform(1.1,2.1)
                q.face([(a-w,.2,-.6),(a-1.1*w,.2-.6*l,-.72),(a+zar.uniform(-.5,.5)*w,.2-l,-.89),(a+1.1*w,.2-.6*l,-.72),(a+w,.2,-.6)],('Spumă','Apă albă','Apă verde')[k%3])
    q.block(L/2,-.75,1.24,L+.6,.62,.12,'Beton')
    for z in (1.5,1.72):
        q.tube((0,-.46,z),(L,-.46,z),.014,'Oțel',n=3)
        q.tube((0,-1.04,z),(L,-1.04,z),.014,'Oțel',n=3)
    q.block(-.9,-.1,.75,1.5,2.1,1.9,'Crem')
    frieze(q,-.9,-.1,[(1.66,1.8,2.4),(1.72,1.8,2.4),(2.25,.1,.9)],'Țiglă')
    f = Loc(q,-1.65,-.1,0,-pi/2)
    for u in (-.62,.1):
        f.block(u,-.01,.95,.42,.06,.66,'Tâmplărie')
        quad(f,u,-.045,.68,.34,.54,'Fereastră')
    f.block(.72,-.01,.55,.42,.06,1.06,'Tâmplărie')
    quad(f,.72,-.045,.03,.34,.96,'Haină verde')
    b.draw('Barajul',0,0,0)


barajul()


def dig():
    """The sloping concrete bank along the park, with a kerb and a railing."""
    p = city_parts()
    s0, s1 = MAL.langa(3.05,2.2)[1], MAL.langa(18.1,-4.)[1]
    k = np.linspace(s0,s1,34)
    for i,(s,e) in enumerate(zip(k,k[1:])):
        for (o,z),(c,w),m in (((-.66,-.06),(-.62,.09),'Bordură'),((-.62,.09),(-.44,.09),'Bordură'),((-.44,.09),(.5,-.6),'Beton')):
            p.face([(*MAL.at(s,o)[:2],z),(*MAL.at(e,o)[:2],z),(*MAL.at(e,c)[:2],w),(*MAL.at(s,c)[:2],w)],m)
        if not PONTON-.75 < s < PONTON+.3:
            (x,d,_), (u,v,_) = MAL.at(s,-.53), MAL.at(e,-.53)
            p.vertical(x,d,.05,.52,.018,'Oțel',n=5)
            for z in (.5,.31):
                p.tube((x,d,z),(u,v,z),.013,'Oțel',n=4)
    p.draw('Digul',0,0,0)


PONTON = MAL.langa(6.9,-2.2)[1]                 # the jetty
dig()


def ponton(b):
    """A jetty of planks on posts and beside it the hut of the boatman."""
    x, d, a = MAL.at(PONTON,-.6)
    q = Loc(b,x,d,.02,a+pi/2-.25,scara(d))
    for i in range(26):
        q.block(-.2+.46*i,0,.3,.42,2.1,.1,'Lemn deschis' if i%3 else 'Lemn')
    for i in range(6):
        for v in (-1.,1.):
            q.vertical(.4+2.2*i,v,-3.4,1.05 if i%2 else .5,.1,'Lemn închis',n=6)
    return q

# ---------------------------------------------------------------------------------------------------------------------
group('31  •  Copaci')
FRUNZE = ('3f6b2c','588a36','7ba546','a3c45c','c3d978',          # 0-4 oaks, limes and maples in fresh leaf
          '46733a','6d9a44','96bb58','bcd67c',                   # 5-8 poplars and willows
          'd98aa6','eda9bf','f6c8d5','fde6ea',                   # 9-12 cherry blossom
          'dfc3c6','f3e2df','fbf3ec','fffdf8','9db86a')           # 13-17 apple and plum blossom
frunze, crengi = Batch([foliage('Frunze '+h,h) for h in FRUNZE]), city_parts()
VERDE, PLOP, ROZ, ALB_ = (0,1,2,3,4), (5,6,7,8), (9,10,11,12), (13,14,15,16)


def ramura(c, r, h, n, tonuri, fire=2, miez=.3, cade=0.):
    """Sprigs of pointed leaves that spread from their centres c (m, 3), each r wide and h high. cade lets them hang."""
    m, tonuri = len(c), np.array(tonuri)
    a = arta.uniform(0,tau,(m,1))+2.39996*np.arange(n)[None,:]
    u = (1-2*(np.arange(n)+.5)/n)[None,:]+arta.uniform(-.1,.1,(m,n))
    out, lat = np.stack((np.cos(a),np.sin(a),0*a),-1), np.stack((-np.sin(a),np.cos(a),0*a),-1)
    p, R, H, U = np.asarray(c)[:,None,:], np.asarray(r)[:,None,None], np.asarray(h)[:,None,None], u[...,None]
    varf = p+out*R*np.sqrt(np.clip(1-.8*U*U,0,1))+SUS*H*(U-cade)
    jos = p+(varf-p)*miez
    mij, t = jos+(varf-jos)*.52+SUS*.1*H*(1-miez), lat*R*(1-.8*miez)*arta.uniform(.2,.33,(m,n,1))
    alege = lambda sus: np.where(sus,arta.choice(tonuri[1:],(m,n)),arta.choice(tonuri[:2],(m,n))).ravel()
    junta(frunze,np.stack((jos,mij-t,varf,mij+t),-2).reshape(-1,4,3),alege(u > .12))
    for _ in range(fire):
        q = p+(varf-p)*arta.uniform(.35,1.05,(m,n,1))
        e = q+(out*.3+lat*arta.choice((-.42,.42),(m,n,1))+SUS*(arta.uniform(-.3,.24,(m,n,1))-.7*cade))*R
        w, k = unit(np.cross(e-q,SUS))*R*arta.uniform(.1,.17,(m,n,1)), q+(e-q)*.6+SUS*.05*R
        junta(frunze,np.stack((q,k-w,e,k+w),-2).reshape(-1,4,3),alege(u > -.1))


def miezul(x, d, z, h, r, jos, ton):
    """The shaded heart of a crown. It keeps the light from shining straight through."""
    inele = [[xyz(x+r*q*cos(j*tau/6),d+r*q*sin(j*tau/6),z+h*(jos+(1-jos)*c)) for j in range(6)] for c,q in ((.1,.4),(.42,.72),(.78,.42))]
    for a,b in zip(inele,inele[1:]):
        for j in range(6):
            frunze.face([a[j],a[(j+1)%6],b[(j+1)%6],b[j]],ton)
    frunze.face(inele[2],ton)


def copac(x, d, h, tonuri=VERDE, larg=1., k=30, n=9, fire=2, coaja='Tulpină', z=None):
    """A broad crown on a short stem that forks low."""
    z = float(nivel(x,d)) if z is None else z
    span = TreeSpan(x,d,z,frunze,crengi)
    crengi.tube((x,d,z-.12),(x+.02*h,d,z+.32*h),.036*h,coaja,.024*h,6)
    j = np.arange(k)
    t, a = (j+.5)/k, 2.39996*j+arta.uniform(0,tau)
    w = larg*h*.4*np.sin(pi*(.2+.72*t))*np.where(j%4,1.,.5)*arta.uniform(.8,1.16,k)
    c = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+h*(.29+.58*t)),1)
    for i in range(0,k,4):
        crengi.tube((x+.02*h,d,z+.26*h),tuple(c[i].tolist()),.015*h,coaja,.005*h,4)
    miezul(x,d,z,h,.3*h*larg,.28,tonuri[0])
    e = h*arta.uniform(.125,.175,k)*(30/k)**.4
    ramura(c,e*larg*1.1,e,n,tonuri,fire,.34)
    span.finish()


def pom(x, d, h, tonuri=ALB_, z=None):
    """A small fruit tree in blossom."""
    z = float(nivel(x,d)) if z is None else z
    span = TreeSpan(x,d,z,frunze,crengi)
    crengi.tube((x,d,z-.08),(x,d,z+.45*h),.04*h,'Tulpină',.025*h,4)
    j = np.arange(8)
    a, t = 2.39996*j+arta.uniform(0,tau), (j+.5)/8
    w = .3*h*np.sin(pi*(.22+.7*t))*arta.uniform(.85,1.15,8)
    c = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+h*(.42+.46*t)),1)
    miezul(x,d,z,h,.3*h,.3,tonuri[0])
    ramura(c,h*arta.uniform(.2,.26,8),h*arta.uniform(.16,.2,8),7,tonuri,1,.3)
    span.finish()


def plop(x, d, h, z=None):
    """A Lombardy poplar, a slender flame of small leaves."""
    z = float(nivel(x,d)) if z is None else z
    span = TreeSpan(x,d,z,frunze,crengi)
    crengi.tube((x,d,z-.1),(x,d,z+.8*h),.02*h,'Tulpină',.006*h,5)
    k = 38
    j = np.arange(k)
    t, a = (j+.5)/k, 2.39996*j+arta.uniform(0,tau)
    w = .088*h*np.sin(pi*np.clip(.12+.84*t,0,1))**.7*arta.uniform(.7,1.15,k)
    c = np.stack((x+w*np.cos(a),d+w*np.sin(a),z+h*(.1+.86*t)),1)
    for i in range(5):                                            # the shaded inside
        A, B_ = [[xyz(x+.075*h*q*cos(m*tau/6),d+.075*h*q*sin(m*tau/6),z+h*u) for m in range(6)] for u,q in ((.1+.17*i,(.5,.95,1.,.85,.55)[i]),(.1+.17*(i+1),(.95,1.,.85,.55,.1)[i]))]
        for m in range(6):
            frunze.face([A[m],A[(m+1)%6],B_[(m+1)%6],B_[m]],5)
    e = h*arta.uniform(.058,.078,k)*(1.12-.5*t)
    ramura(c,e,1.75*e,8,PLOP,1,.25,-.35)
    span.finish()


def salcie(x, d, h, z=None):
    """A weeping willow."""
    z = float(nivel(x,d)) if z is None else z
    span = TreeSpan(x,d,z,frunze,crengi)
    crengi.tube((x,d,z-.12),(x+.05*h,d,z+.42*h),.045*h,'Tulpină',.03*h,7)
    k = 26
    j = np.arange(k)
    t, a = (j+.5)/k, 2.39996*j
    w = .4*h*np.sqrt(t)
    c = np.stack((x+.05*h+w*np.cos(a),d+w*np.sin(a),z+h*(.93-.3*t**1.6)),1)
    for i in range(1,k,3):
        crengi.tube((x+.05*h,d,z+.4*h),tuple(c[i].tolist()),.014*h,'Tulpină',.005*h,4)
    miezul(x+.05*h,d,z,h*.9,.27*h,.5,5)
    ramura(c,.13*h*np.ones(k),.1*h*np.ones(k),9,PLOP,1,.3)
    for q in range(1,5):                                          # curtains of hanging shoots
        f = c[k//4:]
        o = np.stack((np.cos(a[k//4:]),np.sin(a[k//4:]),0*a[k//4:]),1)*.012*h*q
        ramura(f+o-SUS*.12*h*q*(.6+.55*t[k//4:,None]),.068*h*np.ones(len(f)),.11*h*np.ones(len(f)),7,PLOP,1,.2,.4)
    span.finish()


def copaci():
    for x,d,h in CIRESI:
        liber.reserve(x,d,.5,.5,fixed=True)
        copac(x,d,h,ROZ,1.1,50,9,2,'Scoarță cireș')
    # The orchard on the far bank, in rows that lead away from the water.
    n = 0
    for i in range(30):
        for j in range(8):
            x, d = -.6+1.06*i+.18*j+zar.gauss(0.,.07), 10.2+1.08*j-.045*i+zar.gauss(0.,.07)
            if DINCOLO.langa(x,d)[0] > .8 and d < capat(x)-.3 and abs(x) < lens.reach(d)+1. and liber.fits(x,d,.5,.5) and zar.random() < .95:
                pom(x,d,zar.uniform(.78,.98))
                n += 1
    print('LIVADA',n,flush=True)
    for x,d,h in ((16.6,9.9,2.7),(17.5,10.1,3.),(18.5,9.9,2.8),(19.5,10.,3.1),(20.6,9.8,2.9),(23.9,9.4,3.),(24.8,9.4,2.7),(-9.6,19.6,2.5),(-9.9,21.4,2.4),(-10.4,23.4,2.3),(-9.2,17.6,2.6),(-3.6,18.6,1.9),(-4.3,20.8,1.8)):
        plop(x,d,h,None if d < 17. else oras.ground(x,d))
    salcie(2.15,7.9,2.1)
    salcie(16.2,-5.05,2.3)
    for x,d,h in ((-21.8,-10.4,2.7), (-26.6,-12.,3.), (25.6,-8.8,2.8), (-.7,-10.1,1.7), (-26.4,-2.9,2.7)):
        liber.reserve(x,d,.6,.6,fixed=True)
        copac(x,d,h,k=46)
    # Greenery between the houses of the town.
    for _ in range(900):
        x, d = zar.uniform(-27.,-1.), zar.uniform(-2.4,16.6)
        h = zar.uniform(1.,1.9)
        if abs(x) < lens.reach(d)+1. and MAL.langa(x,d)[0] < -.9 and not pavat(x,d) and liber.fits(x,d,.62*h,.62*h):
            liber.reserve(x,d,.6*h,.6*h,fixed=True)
            if zar.random() < .22:
                pom(x,d,.75*h,zar.choice((ALB_,ROZ)))
            else:
                copac(x,d,h,k=16,n=8,fire=1)


copaci()
crengi.draw('Crown clusters • crengi',0,0,0)
frunze.flush('Crown clusters')['breeze'] = .3

# ---------------------------------------------------------------------------------------------------------------------
group('21  •  Fântâna')
for name,a in dict(alb='a9d2ff',roz='ff2f86',turcoaz='12cfc6',galben='ffa312',mov='7a3dff').items():
    luminos('Jet '+name,a,'eef6f6',day=.0,evening=.08,dusk=.75,night=1.15,dawn=.2)


def fantana():
    """A round basin with a bowl in the middle, a wreath of thin jets that bend inwards, a second one that opens outwards and a tall middle jet."""
    b = city_parts()
    x, d = FANTANA
    q = Loc(b,x,d,float(nivel(x,d))+.03,0.,scara(d))
    lathe(q,0,0,[(-.1,5.),(.16,5.),(.18,4.72),(.5,4.7),(.56,4.86),(.7,4.86),(.72,4.4),(.3,4.36)],'Piatră albă',44)
    lathe(q,0,0,[(.52,4.42),(.525,.02)],'Apă de bazin',44,caps=False)
    rotund(q,0,0,[(.3,.8),(.62,.72),(1.05,.36),(1.3,.5),(1.5,1.5),(1.62,1.62),(1.7,1.62),(1.68,1.45),(1.6,1.4)],'Piatră',22)
    lathe(q,0,0,[(1.62,1.42),(1.63,.02)],'Apă de bazin',22,caps=False)
    def jet(a, drum, r, m):
        P = [(u*cos(a),u*sin(a),w) for u,w in drum]
        membru(q,P,[r*(1.-.45*i/len(P)) for i in range(len(P))],m,4,False)
    for i in range(30):
        jet(tau*i/30,[(4.15-2.55*t,.5+6.6*t*(1.-t)+.9*t*t) for t in np.linspace(0,1,8)],.052,'Jet '+('roz','galben','turcoaz')[i//2%3])
        q.block(4.15*cos(tau*i/30),4.15*sin(tau*i/30),.54,.1,.1,.06,'Oțel')
    for i in range(18):
        jet(tau*(i+.5)/18,[(1.15+1.75*t,1.6+7.8*t*(1.-.98*t)-1.05*t*t) for t in np.linspace(0,1,8)],.048,'Jet '+('mov','turcoaz')[i%2])
    for i in range(9):
        a = tau*i/9
        jet(a,[(.16+.05*i%.1+.55*t*t,1.6+(5.3-.35*(i%3))*(1.-(1.-1.35*t)**2)) for t in np.linspace(0,1,9)],.06,'Jet alb')
    for i in range(16):                                           # rings where the water falls back
        a = tau*i/16
        q.face([(u*cos(a+e),u*sin(a+e),.532) for u,e in ((2.75,-.08),(3.2,-.07),(3.2,.07),(2.75,.08))],'Spumă')
    gata(b,'Fântâna artezienă')
    liber.reserve(x,d,9.8*q.factor,9.8*q.factor,fixed=True)
    for i,(c,w) in enumerate((('ff3f92',70.),('20dcd2',60.),('ffae2a',60.),('8a55ff',80.))):
        a = tau*i/4+.6
        lumini.append(('Fântână',q.punct(3.4*cos(a),3.4*sin(a),1.1),w,.1,c))


fantana()

# ---------------------------------------------------------------------------------------------------------------------
group('22  •  Oameni')
OAMENI = [city_parts() for _ in range(4)]
numarati = [0]
PAR = ('Lemn închis','Lemn închis','Umbră','Lut','Fân','Haină gri')
HAINE = ('roșu','alb','galben','verde','albastru','portocaliu','mov','roz','bleumarin','turcoaz','bej','alb')
JOS = ('bleumarin','bleumarin','gri','neagră','bej','maro','albastru')


def om(q, sus='Haină alb', jos='Haină bleumarin', par='Lemn închis', maini=None, rochie=False, sezand=False, naframa=None, palarie=None, pas=.12, ghete='Umbră', maneci=None):
    """A person of 1.72 m in real metres who looks along u. maini are the places of the right and the left hand, rochie is a long dress."""
    j = .45 if sezand else .88
    if sezand:
        for v in (-.11,.11):
            membru(q,((0,v,j+.05),(.44,1.1*v,j+.07),(.5,1.1*v,j-.4)),(.1,.085,.06),jos)
    elif rochie:
        for v,s in ((-.08,1),(.08,-1)):
            membru(q,((s*pas*.5,v,.4),(s*pas,v,.0)),(.06,.05),'Piele')
        rotund(q,0,0,[(rochie,.27),(.62,.21),(j+.12,.115)],jos,8,.3,stretch=1.12)
    else:
        for v,s in ((-.1,1),(.1,-1)):
            membru(q,((0,v,j+.05),(s*pas*.6,1.1*v,j-.4),(s*pas,1.2*v,.04)),(.095,.07,.055),jos)
            q.block(s*pas+.04,1.2*v,.04,.24,.1,.08,ghete)
        rotund(q,0,0,[(j-.14,.17),(j+.12,.12)],sus,7,.3,stretch=1.25)
    rotund(q,0,0,[(j+.08,.115),(j+.3,.125),(j+.5,.125),(j+.6,.05)],sus,7,.3,stretch=1.45)
    for i,v in enumerate((-1,1)):
        m = (maini or ((.2,-.27,j+.06),(.12,.28,j+.03)))[i]
        o = (0,.2*v,j+.52)
        membru(q,(o,((o[0]+m[0])/2-.02,(o[1]+m[1])/2+.07*v,(o[2]+m[2])/2-.04),m),(.058,.05,.042),maneci or sus)
        q.block(m[0],m[1],m[2],.075,.07,.08,'Piele')
    rotund(q,.01,0,[(j+.56,.05),(j+.64,.07),(j+.72,.1),(j+.8,.105),(j+.85,.08)],'Piele',7)
    if naframa:
        rotund(q,-.035,0,[(j+.4,.18),(j+.6,.115),(j+.76,.118),(j+.88,.09),(j+.94,.03)],naframa,7,stretch=1.08)
    else:
        lung = zar.random() < .5 if rochie else False
        rotund(q,-.03,0,[(j+(.5 if lung else .7),.1),(j+.8,.115),(j+.88,.09),(j+.92,.03)],par,7)
    if palarie:
        rotund(q,-.01,0,[(j+.84,.2),(j+.86,.21),(j+.88,.12),(j+.99,.08),(j+1.,.02)],palarie,8)
    return q


def cineva(x, d, spre=0., k=1., z=None, **how):
    """A visitor in clothes of their own at (x, d). spre is the direction of the eyes, 0 to the right and pi/2 away from us."""
    femeie = how.pop('femeie',zar.random() < .52)
    if femeie and zar.random() < .62:
        how.setdefault('rochie',zar.choice((.12,.38,.42)))
        how.setdefault('jos','Haină '+zar.choice(HAINE))
        how.setdefault('sus',how['jos'] if zar.random() < .5 else 'Haină '+zar.choice(HAINE))
    how.setdefault('sus','Haină '+zar.choice(HAINE))
    how.setdefault('jos','Haină '+zar.choice(JOS))
    how.setdefault('par',zar.choice(PAR))
    if zar.random() < .14:
        how.setdefault('palarie',zar.choice(('Fân','Haină bej','Haină roșu','Haină bleumarin')))
    if zar.random() < .16:                                        # flowers to take home, or a camera held up
        how.setdefault('maini',((.26,-.1,1.12),(.26,.1,1.08)))
        flori_in = True
    else:
        flori_in = False
    b = OAMENI[0 if d < -30. else 1 if d < -18. else 2 if d < -8. else 3]
    q = Loc(b,x,d,(float(nivel(x,d)) if z is None else z)+.03,spre,k*zar.uniform(.96,1.05)*scara(d))
    om(q,**how)
    if flori_in and not how.get('sezand'):
        buchet(q,.3,0.,1.12)
    numarati[0] += 1
    return q


def buchet(q, u, v, w, n=9, r=.13, inalt=.3, culori=None):
    """A bunch of tulips."""
    ton = numar[zar.choice(tuple(CULORI))] if culori is None else culori
    P = [q.punct(u+r*sqrt_(i/n)*cos(2.4*i)*.5,v+r*sqrt_(i/n)*sin(2.4*i)*.5,w) for i in range(n)]
    k = q.factor
    flori(np.array(P),np.full(n,inalt*k),np.full(n,.13*k),np.full(n,ton),False)


sqrt_ = lambda v: v**.5


def hora():
    """The dancers in a ring, hand in hand, and the fiddler and the accordion player in the middle."""
    b = city_parts()
    x, d = HORA
    k, n, R = scara(d), 16, 4.1
    z = float(nivel(x,d))+.03
    c = Loc(b,x,d,z,0.,k)
    lathe(c,0,0,[(.0,5.36),(.05,5.36),(.05,5.1),(.0,5.1)],'Bordură',44,caps=False)
    lung = R*sin(pi/n)
    for i in range(n):
        a = tau*i/n+.1
        q = Loc(c,R*cos(a),R*sin(a),.05*(i%2),a+pi)
        maini = ((.0,-lung,1.12-.05*(i%2)+.025),(.0,lung,1.12-.05*(i%2)+.025))
        if i%2:                                                   # a woman: white blouse and skirt, red sash, apron and seams
            om(q,'Haină alb','Haină alb',zar.choice(PAR),maini,rochie=.14,naframa='Haină alb' if i%4 == 1 else None,pas=.16)
            for s in (1,-1):
                fata = [(s*.285,-.13,.2),(s*.285,.13,.2),(s*.135,.08,1.),(s*.135,-.08,1.)]
                q.face(fata if s > 0 else [(u,-v,w) for u,v,w in fata],'Haină roșu' if s > 0 else 'Haină neagră')
            rotund(q,0,0,[(.15,.275),(.24,.268)],'Haină roșu',8,.3,stretch=1.12,caps=False)
        else:                                                     # a man: white shirt and trousers, a broad red belt, a dark waistcoat
            om(q,'Haină alb','Haină alb',zar.choice(PAR),maini,pas=.2,palarie='Haină neagră',ghete='Lemn închis')
            rotund(q,0,0,[(.7,.2),(.98,.135)],'Haină alb',8,.3,stretch=1.25)
            rotund(q,0,0,[(1.14,.135),(1.38,.138),(1.42,.12)],'Haină neagră',8,.3,stretch=1.45,caps=False)
        rotund(q,0,0,[(.94,.14),(1.08,.135)],'Haină roșu',8,.3,stretch=1.25,caps=False)
        for v in (-1,1):                                          # embroidery on the sleeves
            membru(q,((0,.24*v,1.36),(0,.3*v,1.31)),(.066,.066),'Haină roșu')
            membru(q,((0,lung*v*.78,1.17),(0,lung*v*.88,1.155)),(.056,.056),'Haină roșu')
    q = om(Loc(c,-.7,.1,0,-pi/2+.3),'Haină alb','Haină alb',maini=((.38,-.3,1.3),(.34,.2,1.4)),palarie='Haină neagră')
    membru(q,((.12,.12,1.44),(.3,.17,1.42),(.55,.22,1.42)),((.1,.03),(.08,.03),(.02,.02)),'Lut',6)
    membru(q,((.3,-.42,1.36),(.36,.34,1.52)),(.012,.012),'Lemn deschis',3)
    q = om(Loc(c,.6,-.2,0,-pi/2-.3),'Haină alb','Haină alb',maini=((.26,-.36,1.14),(.26,.36,1.14)),palarie='Haină neagră')
    for i in range(6):
        q.block(.25,-.25+.1*i,1.16,.2,.085 if i%2 else .1,.42,'Haină roșu' if i%2 else 'Haină neagră')
    gata(b,'Festival • hora')
    liber.reserve(x,d,9.6*k,9.6*k,fixed=True)


hora()


def fanfara(x, d, k):
    """A brass band on a low stage. It plays towards the park."""
    b = city_parts()
    k *= scara(d)
    c = Loc(b,x,d,float(nivel(x,d))+.03,-.03,k)
    c.block(0,0,.3,11.6,5.4,.6,'Lemn')
    c.block(0,0,.62,11.8,5.6,.06,'Lemn deschis')
    for i in range(20):
        c.face([(-5.9+.59*i,-2.82,.02),(-5.9+.59*(i+1),-2.82,.02),(-5.9+.59*(i+1),-2.82,.58),(-5.9+.59*i,-2.82,.58)],'Pânză '+('roșu' if i%2 else 'alb'))
    c.block(6.2,.4,.2,.7,1.4,.4,'Lemn')
    for s in (-1,1):
        lampa_lalea(c,5.34*s,1.9,.64,3.52,'Lalea coral')
        lampa_lalea(c,5.52*s,-1.46,.64,2.18,'Lalea aurie')
        lumini.append(('Scenă',c.punct(4.2*s,-1.5,2.85),9.,.16,'ffd79a'))
    for j in range(21):
        c.block(-5.8+.58*j,-2.86,.54,.092,.084,.092,'Lampă')
    U, G = 'Haină bleumarin', 'Aur'
    def muzicant(u, v, ce, spre=-pi/2, w=.65):
        q = Loc(c,u,v,w,spre)
        maini = dict(tuba=((.32,-.12,1.1),(.3,.2,1.15)),trombon=((.7,-.06,1.42),(.3,.1,1.44)),toba=((.4,-.36,1.15),(.4,.36,1.15)),dirijor=((.42,-.34,1.62),(.4,.36,1.4))).get(ce,((.36,-.08,1.44),(.32,.1,1.42)))
        om(q,U,U,zar.choice(PAR),maini,pas=.05,palarie=U)
        rotund(q,-.01,0,[(1.725,.215),(1.75,.215)],G,8)
        for v_ in (-1,1):
            q.block(0,.2*v_,1.43,.16,.12,.03,G)
        if ce == 'trompeta':
            membru(q,((.14,0,1.5),(.4,0,1.48),(.62,0,1.47),(.76,0,1.465)),(.018,.025,.05,.115),G,8)
            q.block(.36,0,1.4,.16,.05,.12,G)
        elif ce == 'trombon':
            membru(q,((.14,0,1.5),(.7,0,1.44),(1.15,0,1.36)),(.02,.02,.02),G,5)
            membru(q,((.0,.13,1.54),(.5,.13,1.5),(.72,.13,1.48),(.86,.13,1.47)),(.02,.03,.06,.15),G,8)
        elif ce == 'corn':
            lathe(q,.3,-.05,[(1.05,.1),(1.2,.2),(1.32,.2),(1.45,.1)],G,9)
            membru(q,((.28,-.1,1.25),(.2,-.32,1.2),(.16,-.46,1.18)),(.05,.09,.18),G,8)
        elif ce == 'tuba':
            membru(q,((.34,.06,.86),(.36,.06,1.1),(.32,.06,1.45),(.28,.06,1.75),(.26,.06,1.95)),(.14,.17,.12,.16,.34),G,10)
            membru(q,((.14,0,1.5),(.26,-.08,1.46),(.4,-.14,1.2)),(.02,.03,.04),G,5)
        elif ce == 'clarinet':
            membru(q,((.14,0,1.48),(.4,0,1.12),(.5,0,1.)),(.02,.024,.05),'Umbră',6)
        elif ce == 'toba':
            membru(q,((.4,-.24,.98),(.4,.24,.98)),((.4,.4),(.4,.4)),'Haină alb',14)
            for v_ in (-.25,.21):
                membru(q,((.4,v_,.98),(.4,v_+.05,.98)),((.43,.43),(.43,.43)),'Haină roșu',14)
    for i,(u,ce) in enumerate(((-4.5,'trompeta'),(-2.7,'trompeta'),(-.9,'clarinet'),(.9,'clarinet'),(2.7,'corn'),(4.5,'trompeta'))):
        muzicant(u,-1.1,ce,-pi/2+.06*(2.5-i))
    for u,ce in ((-5.1,'tuba'),(-3.,'trombon'),(-1.,'trombon'),(1.1,'toba'),(3.2,'tuba'),(5.1,'tuba')):
        muzicant(u,1.2,ce)
    muzicant(0.,-4.4,'dirijor',pi/2,0.)
    for i in range(6):                                            # music stands
        c.vertical((i-2.5)*1.8,-2.,.65,1.55,.02,'Fier',n=4)
        c.face([(((i-2.5)*1.8)-.26,-1.96,1.5),(((i-2.5)*1.8)+.26,-1.96,1.5),(((i-2.5)*1.8)+.26,-2.16,1.86),(((i-2.5)*1.8)-.26,-2.16,1.86)][::-1],'Haină alb')
    gata(b,'Festival • fanfara')
    liber.reserve(x,d-.6*k,12.6*k,8.*k,fixed=True)


fanfara(-3.7,-3.1,1.)

# ---------------------------------------------------------------------------------------------------------------------
group('23  •  Festivalul')
mobilier = city_parts()


def taraba(x, d, turn, a, e, k=1.):
    """A flower stall in real metres: a striped awning on four posts, buckets full of tulips on steps, somebody behind them."""
    k *= scara(d)
    q, w, l = Loc(mobilier,x,d,float(nivel(x,d)),turn,k), 3.2, 2.2
    liber.reserve(x,d,(w+.5)*k,(l+1.2)*k,turn,fixed=True)
    for i in (-1,1):
        q.tube((i*(w/2-.08),-l/2+.1,-.1),(i*(w/2-.08),-l/2+.1,2.2),.045,'Lemn',n=5)
        q.tube((i*(w/2-.08),l/2-.08,-.1),(i*(w/2-.08),l/2-.08,2.75),.045,'Lemn',n=5)
    r = w/8
    for i in range(8):
        u, c = -w/2+i*r, 'Pânză '+(a if i%2 else e)
        q.face([(u,-l/2-.25,2.12),(u+r,-l/2-.25,2.12),(u+r,l/2,2.8),(u,l/2,2.8)],c)
        q.face([(u,-l/2-.26,1.86),(u+r/2,-l/2-.26,1.78),(u+r,-l/2-.26,1.86),(u+r,-l/2-.26,2.13),(u,-l/2-.26,2.13)],c)
        rotund(q,u+r/2,-l/2-.28,[(1.65,.025),(1.704,.066),(1.79,.032)],'Lampă',6)
    for s,u in ((-1,-w/2-.012),(1,w/2+.012)):
        f = [(u,-l/2-.25,1.9),(u,l/2,2.6),(u,l/2,2.8),(u,-l/2-.25,2.12)]
        q.face(f if s > 0 else f[::-1],'Pânză '+a)
    for v,h in ((-.85,.42),(-.4,.8)):
        q.block(0,v,h/2,w-.3,.46,h,'Lemn deschis')
        for i in range(6):
            u = -w/2+.42+i*(w-.84)/5
            rotund(q,u,v,[(h,.11),(h+.26,.16)],'Oțel',7)
            buchet(q,u,v,h+.2,11,.26,.24,numar[tuple(CULORI)[(i+int(v < -.6)*2+int(3*x))%6]])
    cineva(*q.punct(zar.uniform(-.8,.8),.35)[:2],turn-pi/2,maini=((.4,-.2,1.05),(.4,.2,1.05)))
    if d > -7.:
        lumini.append(('Tarabă',q.punct(0,-1.29,1.57),8.,.12,'ffc97e'))
    return q


for x,d,t_,a,e in ((-11.5,-6.35,.04,'roșu','alb'), (-13.5,-6.4,.02,'galben','alb'), (-15.5,-6.45,0.,'verde','alb'), (-17.5,-6.55,.03,'mov','alb'),
                   (3.8,-3.65,.1,'roșu','alb'), (5.45,-3.75,-.02,'albastru','alb'), (8.6,-4.05,-.06,'galben','alb'), (10.35,-4.25,-.08,'roz','alb')):
    taraba(x,d,t_,a,e)


def carucior(x, d, turn):
    """A flower seller's hand cart with two spoked wheels and an awning."""
    k = scara(d)
    q = Loc(mobilier,x,d,float(nivel(x,d))+.03,turn,k)
    q.block(0,0,.78,2.,1.,.1,'Lemn')
    for v in (-.52,.52):
        q.block(0,v,.98,2.,.05,.36,'Lemn deschis')
        for i in range(16):
            a, e = tau*i/16, tau*(i+1)/16
            q.tube((-.2+.55*cos(a),1.13*v,.56+.55*sin(a)),(-.2+.55*cos(e),1.13*v,.56+.55*sin(e)),.03,'Lemn închis',n=4)
            if i%2:
                q.tube((-.2,1.13*v,.56),(-.2+.53*cos(a),1.13*v,.56+.53*sin(a)),.018,'Lemn deschis',n=3)
        q.tube((1.,.8*v,.8),(1.75,.8*v,1.),.03,'Lemn',n=4)
        q.vertical(-.9,.9*v,.8,2.25,.03,'Lemn',n=4)
        q.vertical(.9,.9*v,.8,2.25,.03,'Lemn',n=4)
    for i in range(6):
        c = 'Pânză '+('roșu' if i%2 else 'alb')
        u, r = -1.2+.4*i, .4
        q.face([(u,-.75,2.12),(u+r,-.75,2.12),(u+r,0,2.5),(u,0,2.5)],c)
        q.face([(u,0,2.5),(u+r,0,2.5),(u+r,.75,2.12),(u,.75,2.12)],c)
        q.face([(u,-.755,1.92),(u+r,-.755,1.92),(u+r,-.755,2.13),(u,-.755,2.13)],c)
    for i in range(5):
        for v in (-.24,.24):
            buchet(q,-.76+.38*i,v,.86,14,.36,.36,numar[tuple(CULORI)[(i+3*(v > 0))%6]])
    liber.reserve(x,d,2.9*k,1.7*k,turn,fixed=True)
    cineva(*q.punct(1.45,-.9)[:2],turn+2.4,femeie=True,rochie=.12,jos='Haină verde',sus='Haină alb',palarie='Fân')


carucior(5.15,-17.6,.35)


def banca(x, d, spre):
    """A park bench. Whoever sits on it looks towards spre."""
    k = scara(d)
    q = Loc(mobilier,x,d,float(nivel(x,d))+.02,spre,k)
    for v in (-.75,.75):
        q.block(0,v,.22,.42,.07,.44,'Fier')
        q.tube((-.18,v,.44),(-.32,v,.95),.03,'Fier',n=4)
    for i in range(3):
        q.block(-.14+.15*i,0,.46,.12,1.9,.045,'Lemn deschis')
        q.block(-.23-.04*i,0,.62+.14*i,.04,1.9,.1,'Lemn deschis')
    liber.reserve(x,d,.9*k,2.*k,spre,fixed=True)
    for v in (-.5,.42):
        if zar.random() < .5:
            p = q.punct(.0,v,.0)
            cineva(p[0],p[1],spre,sezand=True,rochie=False,maini=((.3,-.12,.6),(.3,.12,.6)))


def felinar(x, d, tarie=0., h=4.1, doua=False):
    """A lamp post of cast iron with a lantern. tarie is the power of its light at night."""
    k = scara(d)
    if not liber.fits(x,d,.3*k,.3*k):
        return
    liber.reserve(x,d,.3*k,.3*k,fixed=True)
    q = Loc(mobilier,x,d,float(nivel(x,d)),0.,k)
    rotund(q,0,0,[(-.05,.17),(.35,.15),(.5,.085),(1.3,.06),(1.36,.09),(1.42,.055),(h-.5,.042),(h-.42,.08),(h-.36,.05)],'Fier',8)
    lathe(q,0,0,[(h-.36,.09),(h-.3,.12),(h+.12,.19)],'Lampă',6)
    lathe(q,0,0,[(h+.12,.23),(h+.16,.24),(h+.34,.07),(h+.46,.03)],'Fier',6)
    if tarie:
        lumini.append(('Felinar',q.punct(0,-.3,h-.55),5.*tarie,.12,'ffbf78'))


for i in range(8):                                                # benches round the fountain and lamps between them
    a = pi/8+tau*i/8
    k = scara(FANTANA[1])
    if abs(sin(a)) < .9:
        banca(FANTANA[0]+6.9*k*cos(a),FANTANA[1]+6.9*k*sin(a),a+pi)
for i in range(6):
    a = tau*i/6
    felinar(FANTANA[0]+7.35*k*cos(a),FANTANA[1]+7.35*k*sin(a),20. if i in (0,2,4) else 0.)
for i in range(13):
    s = PROM.langa(-22.+3.65*i,-6.)[1]
    x, d, a = PROM.at(s,-1.3)
    felinar(x,d,22. if i%2 == 0 else 0.)
    x, d, a = PROM.at(s+1.75,-1.42)
    if liber.fits(x,d,.4,.7,a):
        banca(x,d,a+pi/2)
for s,c,w in ((-47.,11.9,26.),(-35.,-11.9,26.),(-33.,14.7,26.),(-24.,-14.7,22.),(-22.,11.9,24.),(-46.,-14.7,24.),(-8.6,14.7,20.),(-9.,-11.9,20.),(6.,11.9,18.),(8.,-24.95,18.),(-24.,-27.6,24.),(-27.,24.95,24.),(-9.,27.6,20.),(5.,25.,18.),(-52.,1.65,28.),(-32.5,-1.65,26.),(-20.,1.65,22.)):
    felinar(*map(float,loc(s+ARC*c*c,c)),w)
for x,d,w in ((-9.3,-3.2,20.),(2.3,-3.3,20.),(-14.,-2.75,20.),(-20.4,-2.75,20.),(-25.,-2.8,18.)):
    felinar(x,d,w)


def panza_mesh(name, x, d, z, w, h, culori, n=8, atarna=False):
    """Cloth on a pole at (x, d) with its upper corner at z. culori are vertical bands from the pole outwards. The wind blows from the left."""
    b = city_parts()
    for c,culoare in enumerate(culori):
        m = max(2,round(n/len(culori)))
        vs = []
        for i in range(m+1):
            u = (c+i/m)/len(culori)
            for j in range(3):
                val = sin(6.4*u+.6*j+2.*x)+.3*sin(13.*u-j)
                vs.append((w*(.97*u),(.03 if atarna else .13)*w*u*val-.02*j*(1-u),-h*j/2-(0. if atarna else w*u*(.09+.04*val))))
        b.add(vs,[(3*i+j,3*i+j+3,3*i+j+4,3*i+j+1) for i in range(m) for j in (0,1)],'Pânză '+culoare)
    b.draw(name,x,d,z)['breeze'] = .35 if atarna else 1.


def catarg(x, d, h, culori, w, l, atarna=False, name='Festival • flamură'):
    k = scara(d)
    q = Loc(mobilier,x,d,float(nivel(x,d)),0.,k)
    q.vertical(0,0,-.1,h,.055,'Tâmplărie',.04,6)
    rotund(q,0,0,[(h,.05),(h+.06,.1),(h+.16,.1),(h+.22,.03)],'Aur',7)
    if atarna:
        q.tube((0,0,h-.2),(w+.06,0,h-.2),.025,'Tâmplărie',n=4)
    panza_mesh(name,x+.03*k,d,q.at[2]+(h-(.24 if atarna else .15))*k,w*k,l*k,culori,atarna=atarna)
    liber.reserve(x,d,.3*k,.3*k,fixed=True)


catarg(2.15,-5.05,9.2,('albastru','galben','roșu'),3.,1.9,name='Festival • tricolor')
for i,(x,d) in enumerate(((-9.55,-5.9),(-8.35,-6.05),(.55,-4.75),(12.,-6.95),(15.,-7.3),(18.1,-7.55),(-19.6,-7.1),(-22.4,-7.15),(-25.,-7.2))):
    catarg(x,d,5.4,(('roșu','galben','mov','roz','portocaliu')[i%5],),1.05,3.1,True)


def baloane(x, d):
    """A seller with a bunch of balloons."""
    q = cineva(x,d,-pi/2,maini=((.2,-.27,.94),(.3,.16,1.5)))
    for i in range(11):
        a, r = 2.4*i, .2*(i+.4)**.5
        u, v, w = .3+r*cos(a), .16+r*sin(a), 2.75+.55*(1.-r/.66)+.1*(i%3)
        rotund(q,u,v,[(w-.2,.03),(w-.13,.11),(w,.17),(w+.12,.14),(w+.19,.04)],'Haină '+('roșu','galben','mov','portocaliu','roz','alb','turcoaz')[i%7],8)
        q.tube((.3,.16,1.52),(u,v,w-.2),.006,'Tâmplărie',n=3)


baloane(.9,-11.7)


def barca(x, d, a, culoare, oameni=2, k=1.):
    """A rowing boat in real metres on the lake."""
    q = Loc(mobilier,x,d,APA+.02,a,k*.3)
    corp = [(2.3,0),(1.5,.62),(.2,.8),(-1.6,.7),(-2.1,.5),(-2.1,-.5),(-1.6,-.7),(.2,-.8),(1.5,-.62)]
    rings(q,[[(u*e,v*e,z+(.18*(u/2.3)**2 if z > .2 else 0.)) for u,v in corp] for e,z in ((.72,-.16),(.94,.2),(1.,.5),(.92,.5),(.76,.1))],culoare)
    for u in (-1.35,-.1,1.05):
        q.block(u,0,.36,.3,1.36,.06,'Lemn deschis')
    for i in range(oameni):
        c = Loc(q,(-.1,-1.35,1.05)[i],0,-.06,(pi,0.,pi)[i])
        om(c,'Haină '+zar.choice(HAINE),'Haină '+zar.choice(JOS),zar.choice(PAR),((.62,-.3,.86),(.62,.3,.86)) if i == 0 else ((.35,-.15,.62),(.35,.15,.62)),sezand=True)
    for s in (-1,1):
        if oameni:
            q.tube((-.72,.3*s,.8),(-.2,2.5*s,.02),.03,'Lemn',n=4)
            q.block(-.13,2.66*s,-.01,.16,.5,.04,'Lemn deschis')


for x,d,a,c,n in ((4.8,1.9,.35,'Haină roșu',2), (7.6,3.7,-.4,'Tâmplărie',3), (10.8,.6,2.9,'Haină verde',2), (13.4,3.9,.2,'Haină galben',2), (5.6,6.2,2.7,'Haină albastru',2), (15.9,-.7,.5,'Tâmplărie',2), (9.8,5.9,.15,'Haină roșu',2), (3.9,11.6,2.6,'Haină alb',1)):
    barca(x,d,a,c,n)
P_ = ponton(mobilier)
for i,(u,v,c) in enumerate(((5.2,-1.75,'Haină verde'),(8.4,-1.8,'Haină roșu'),(6.6,1.8,'Haină albastru'),(10.,1.75,'Tâmplărie'))):
    x, d, _ = P_.punct(u,v)
    barca(x,d,P_.turn+.05*(i-1),c,0)


def pescar(x, d, spre, z=None):
    """An angler on a folding stool with a long rod."""
    q = cineva(x,d,spre,z=z,femeie=False,sezand=True,maini=((.42,-.1,.72),(.36,.1,.68)),palarie=zar.choice(('Haină verde','Fân','Haină bej')))
    q.block(0,0,.4,.36,.36,.06,'Haină verde')
    for u in (-.14,.14):
        q.block(u,0,.19,.03,.34,.4,'Oțel')
    membru(q,((.25,0.,.66),(1.6,0.,1.35),(3.6,.1,2.)),(.022,.014,.006),'Lemn închis',3)
    q.tube((3.6,.1,2.),(4.3,.1,-1.5),.004,'Tâmplărie',n=3)


for s in (3.4,8.4,9.6,12.):
    x, d, a = MAL.at(PONTON+s,-.72)
    pescar(x,d,a+pi/2+zar.uniform(-.2,.2))
x, d, z = P_.punct(11.2,.2,.33)
pescar(x,d,P_.turn+.2,z)


def multime():
    """Visitors on all the paths, in twos and threes, with their eyes on the way, the fountain, the dancers or the band."""
    def grup(x, d, spre, n, foc=None):
        e = scara(d)
        for i in range(n):
            u, v = x-sin(spre)*(i-(n-1)/2)*.62*e+zar.gauss(0,.08)*e, d+cos(spre)*(i-(n-1)/2)*.62*e+zar.gauss(0,.08)*e
            if abs(u) > lens.reach(d)-1. or not liber.fits(u,v,.46*e,.46*e):
                continue
            liber.reserve(u,v,.4*e,.4*e,fixed=True)
            a = atan2(foc[1]-v,foc[0]-u)+zar.gauss(0,.15) if foc else spre+zar.gauss(0,.12)
            copil = n > 2 and i == 1
            cineva(u,v,a,.66 if copil else 1.,pas=.05 if foc else zar.uniform(.12,.24))
    def pe(s, c, foc=None):
        x, d = map(float,loc(s,c))
        u, v = map(float,loc(s+.8,c))
        grup(x,d,atan2(v-d,u-x)+(pi if zar.random() < .5 else 0.),zar.choice((1,2,2,3)),foc)
    for s in np.arange(-60.,20.,2.9):
        pe(s+zar.uniform(-1,1),zar.uniform(-.55,.55))
    for c0,pas in ((13.3,5.2),(-13.3,5.2),(26.25,7.),(-26.25,7.)):
        for s in np.arange(-52.,14.,pas):
            pe(s+zar.uniform(-1.6,1.6)+ARC*c0*c0,c0+zar.uniform(-.4,.4))
    for c in np.arange(-44.,45.,3.3):                             # the cross path
        c += zar.uniform(-1.,1.)
        x, d = map(float,loc(zar.uniform(-13.,-12.2)+ARC*c*c,c))
        u, v = map(float,loc(-12.6+ARC*(c+1.)**2,c+1.))
        grup(x,d,atan2(v-d,u-x)+(pi if zar.random() < .5 else 0.),zar.choice((1,2,2)))
    for i in range(24):                                           # the promenade
        x, d, a = PROM.at(PROM.langa(-24.+2.05*i,-6.)[1],zar.uniform(-.55,.55))
        grup(x,d,a+(pi if zar.random() < .5 else 0.),zar.choice((1,2,2,3)))
    for _ in range(26):                                           # listeners in front of the band
        x, d = zar.uniform(-9.2,2.),zar.uniform(-6.3,-1.2)
        grup(x,d,zar.uniform(0,tau),zar.choice((1,1,2)),(-3.7,-3.1) if zar.random() < .75 else None)
    for i in range(13):                                           # in front of the shops
        grup(-26.+1.25*i+zar.uniform(-.4,.4),zar.uniform(-2.5,-1.7),zar.choice((0.,pi,pi/2)),zar.choice((1,2)))
    k = scara(FANTANA[1])
    for i in range(16):
        a = tau*(i+zar.uniform(-.3,.3))/16
        r = zar.uniform(5.5,6.3)*k
        grup(FANTANA[0]+r*cos(a),FANTANA[1]+r*sin(a),a+pi/2,1,FANTANA)
    for s in np.linspace(-3.4,3.4,9):                             # people watch the dancers
        pe(S2+s,-LAT[1]-zar.uniform(.4,1.6),HORA)


multime()
gata(mobilier,'Festival • tarabe și felinare')

# ---------------------------------------------------------------------------------------------------------------------
group('24  •  Lumini')
for name,q_,p_,watts,size in (('Biserică',(-5.6,-1.6,.4),(-5.,2.6,2.2),46.,.16), ('Biserică',(-.9,-2.,.4),(-1.8,2.4,2.2),46.,.16), ('Biserică',(-7.4,1.2,3.2),(-6.,3.,5.6),24.,.1), ('Biserică',(-.4,.9,3.1),(-2.4,2.8,5.4),24.,.1),
                              ('Fanfară',(-3.7,-5.6,2.4),(-3.7,-3.,.7),18.,.14), ('Horă',(-8.4,-15.6,1.9),(-6.1,-13.4,.3),70.,.14), ('Horă',(-4.2,-11.4,1.9),(-6.1,-13.4,.3),70.,.14), ('Teatru',(-15.8,1.7,1.1),(-15.7,5.,1.4),20.,.14)):
    lamp(name+' • reflector',xyz(*q_),watts,size,'ffc88c',xyz(*p_)).visible_glossy = False
for x,d,w in ((-23.7,-1.7,14.),(-19.6,-1.2,12.),(-11.9,.2,14.)):
    lumini.append(('Prăvălie',(x,d,.95),w,.12,'ffb765'))
for i in (1,4,6):
    lumini.append(('Pod',(2.3+13.3*(i+.6)/8,5.4+4.8*(i+.6)/8,1.75),12.,.1,'ffc684'))


def cartier(x, d):
    """The streets of the town behind our own houses."""
    r = oras.rng.random()
    if d < 32.:
        return 'old' if r < .45 else 'quarter' if r < .8 else 'park'
    if d < 64.:
        return 'estate' if r < .24 else 'villas' if r < .6 else 'quarter' if r < .82 else 'copse'
    return 'villas' if r < .45 else 'copse' if r < .72 else 'field'


def tarina(x, d):
    """Fields, villages and orchards on the other side of the river."""
    r = vale.rng.random()
    return 'field' if r < .62 or d < 22. or d < 34. and x > 2. else 'village' if r < .7 else 'villas' if r < .87 else 'copse'


def malul(x, d, semn):
    """Whether (x, d) lies on dry land beyond our own ground, on the side of the town (-1) or on the other one."""
    k = 1.1*oras.size(d)
    return d > capat(x)+.4 and (MAL.langa(x,d)[0] < -k if semn < 0 else DINCOLO.langa(x,d)[0] > k)


def camp():
    """Haystacks on the meadows, and plum orchards in rows on the round hills beyond the river."""
    loturi = [city_parts() for _ in range(3)]
    def lot(d):
        return loturi[0 if d < 30. else 1 if d < 46. else 2]
    def loc_bun(x, d, r):
        langa_uzina = abs(x-UZINA[0]) < 11.5*KU+1. and 23. < d < 42.
        return malul(x,d,1) and d > capat(x)+1. and abs(x) < lens.reach(d) and not langa_uzina and vale.plots.fits(x,d,r,r)
    n = 0
    for _ in range(900):
        x, d = zar.uniform(-5.,30.), zar.uniform(18.4,58.)
        if n > 46 or not loc_bun(x,d,1.6):
            continue
        for i in range(zar.choice((1,2,3))):
            s, a = 1.15*vale.size(d)*zar.uniform(.85,1.1), 2.1*i+x
            u, v = x+.42*i*cos(a), d+.42*i*sin(a)
            z = oras.ground(u,v)
            lathe(lot(v),u,v,[(z-.1,.2*s),(z+.1*s,.23*s),(z+.3*s,.17*s),(z+.5*s,.07*s),(z+.58*s,.015*s)],'d8ba70',7)
            n += 1
        vale.reserve(x,d,1.4,1.4)
    for cx,cd,w,l in ((1.6,55.,6.4,6.),(24.5,56.,6.,6.5),(-1.5,36.,3.,4.)):
        for i in range(int(w/.7)):
            for j in range(int(l/1.75)):
                x, d = cx-w/2+.7*i+.35*(j%2)+zar.gauss(0.,.07), cd-l/2+1.75*j+zar.gauss(0.,.15)
                if loc_bun(x,d,.5):
                    s, z = 1.25*vale.size(d)*zar.uniform(.85,1.12), oras.ground(x,d)
                    lot(d).vertical(x,d,z-.1,z+.2*s,.03*s,'7a6250',n=4)
                    lathe(lot(d),x,d,[(z+.13*s,.06*s),(z+.22*s,.17*s),(z+.36*s,.18*s),(z+.49*s,.06*s)],('eed9e1','dfc0cf','f5ebee')[(i+2*j)%3],6)
        vale.reserve(cx,cd,w+.8,l+.8)
    for q,d,i in zip(loturi,(24.,38.,54.),range(3)):
        bd.veil(q,oras.air(d),0.,oras.sky).draw(f'Valea Argeșului • căpițe și pruni {i+1}',0,0,0)


camp()
oras.fill(cartier,walls=('f4ead6','ecd6ae','e7c3a2','f0e6d4','dfa98a','f6f0e2'),roofs=('b8643f','a8583a','c4754a','9a5038'),
          old=('hip','gable','hip'),roof=('hip','gable','flat'),rise=.36,slabs=(5,7,8),where=lambda x,d: malul(x,d,-1),fit=True,drape=True,apron=.4,lamps=3,lit=.32,glow=.6,
          leafy=.8,paving='bba98c',lawn='86a653',crops=('9fb85a','c9b96a','86a84c','b7c46c','7d9a48'))
oras.stats()
vale.fill(tarina,walls=('f7efdf','f1e2c4','f4ead6'),roofs=('b8643f','a8583a','8d5a44'),roof=('hip','gable'),rise=.38,where=lambda x,d: malul(x,d,1),fit=True,drape=True,apron=.4,lamps=0,lit=.3,glow=.3,
          leafy=.42,paving='a9a676',lawn='8fae58',crops=('9fb85a','d3c06a','86a84c','bccb70','7d9a48','c7a765'))
vale.stats()

for i,q in enumerate(OAMENI):
    gata(q,f'Festival • oameni {i+1}')
petale.flush('Terrace flowers • lalele')['breeze'] = .2
for name,place,power,size,tint in lumini:
    lamp(name+' • lumină',xyz(*place),power,size,tint).visible_glossy = False
print('OAMENI',numarati[0],'LUMINI',len(lumini),flush=True)

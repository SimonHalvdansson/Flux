"""Breda. The Spanjaardsgat in the old harbour with the Grote Kerk behind it, looking east-south-east (110 degrees) from above the mouth of the harbour.

The Granaattoren and the Duiventoren stand on a line to the south-east (133 degrees), so the gate between them faces the harbour in the south-west and
the church appears to the right of both. The gate is turned 20 degrees towards the viewer, and the angles are pressed together towards the right: castle
(70 degrees), Valkenberg (83), old prison (93), beguinage (101), Grote Kerk with St Anthony behind it (135), the woods of Ulvenhout (141), Ginneken (155)
and the Mastbos (184). Drawn without photographs: the size, brick, stone trim, ports and roofs of the towers, the look of the castle and the houses are
assumptions. The brick bridge, the garden of the castle, the market and the ships are invented.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 11., 190., 2.6
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from city_kit import city_bond, city_pantiles, city_parts
from civic import archivolt, lathe, polygon, rings, strollers, tricolour
from dutch_gables import gabled_roof
from hillside import TreeSpan, color, foliage, key, moments

lot, peil = Random(1590), -.75            # the year of the turf ship. The water lies this far below the quay
lens = bd.Lens()
grond = lens.recede(8.,0.,178.,.42)       # one ground from the harbour to the horizon

for name,tone,shade in (
        ('Wit','f3efe4','d9d3c5'), ('Creme','eadfc6','cdbf9f'), ('Klinkers','a07a66','785648'), ('Kade','ada69b','89837b'), ('Stoep','c8c0b3','a49c90'),
        ('Arduin','a3a5a4','7c8082'), ('Gras','86a352','5c7b3a'), ('Beton','cfcabf','aaa499'), ('Vlonder','a98a63','7c6244'), ('Grind','cbbd9f','a89a7e'),
        ('Plein','b5a89a','8f8378'), ('Turf','4f3a2d','2f221b'), ('Tanzeil','9a4f30','71351f'), ('Tanzeil licht','a95c39','824126'), ('Algen','5d5a3e','3c3f2c'),
        ('Pleister','ece3cc','d3c6a8'), ('Natuursteen','cdbf9f','a3936f'), ('Kerksteen','cfc4ac','a59878'), ('Kerksteen licht','e2d9c4','c2b596'),
        ('Dakgrind','a9a49c','85807a'), ('Aarde','7b5c47','5b4234')):
    surface(name,tone,.82,texture=(shade,(2.2,2.4,2.8),.012))
for name,tone,shade in (('Baksteen','a9573f','7b3a2a'), ('Baksteen donker','83463a','5a2f27'), ('Baksteen licht','c0835f','955c42'), ('Baksteen bruin','8d6650','664636'),
                        ('Baksteen geel','cdae82','a58658'), ('Kaaimuur','8f6455','66463b'), ('Poortsteen','ab6349','7a4131')):
    city_bond(surface(name,tone,.8,texture=(shade,(2.2,2.4,3.),.014)))
for name,tone,shade in (('Leien','5d6977','3e4a57'), ('Lood','6d7780','4c565f')):
    city_bond(surface(name,tone,.6,texture=(shade,(1.2,1.4,2.1),.02)),course=.115)
for name,tone,shade in (('Pannen','bd5b3b','8a3f2b'), ('Pannen donker','8f4a38','643226'), ('Pannen zwart','55565d','383a41'), ('Pannen oud','a9664a','774435')):
    city_pantiles(name,tone,shade,rib=.13,course=.1)
for name,tone,rough,metal in (
        ('Gietijzer','2c3536',.45,.35), ('Lijn','d8cbb0',.7,0.), ('Rood','c8392c',.5,0.), ('Rubber','26282b',.8,0.), ('Eik','7a5638',.6,0.), ('Mast','a9743f',.45,0.),
        ('Teer','2a2b30',.5,.05), ('Zink','9aa3a8',.45,.2), ('Haag','4f6f3a',.9,0.), ('Zeil','fbf3e0',.7,0.), ('Scheepsgroen','2f5a45',.45,.05),
        ('Scheepsrood','8f2f28',.45,.05), ('Scheepsblauw','2b4b70',.45,.05), ('Scheepsgrijs','6f7b84',.45,.05), ('Mosterd','e0ab3e',.5,0.),
        ('Goud','f0bd55',.3,.7), ('Antraciet','3c4249',.5,.1), ('Schietgat','2b2422',.9,0.), ('Galmgat','3d4048',.8,0.), ('Lelieblad','55803f',.45,0.)):
    surface(name,tone,rough,metal)


def gloed(name, tone, glas=None, **kracht):
    """A surface that shines by itself, with a strength for each time of day. glas is its colour without the light."""
    mat = surface(name,tone,.6 if glas is None else .3,0,None,1.)
    if glas:
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color(glas)
    for f,m in moments:
        key(mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',kracht[m],f)


gloed('Lichtraam','ffb868',day=.12,evening=.8,dusk=1.1,night=1.,dawn=.6)
gloed('Kerkraam','ffb260','59626b',day=.02,evening=.3,dusk=.7,night=.85,dawn=.3)
gloed('Schietlicht','ff9f4c','3a2d28',day=.0,evening=.22,dusk=.8,night=1.1,dawn=.2)
gloed('Festivallicht','ffce84','ffeac7',day=.2,evening=2.1,dusk=3.,night=3.8,dawn=.75)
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


class Oever:
    """A shore as a line of points. kant is 1 where the land lies to the left of the way along it, -1 on the right."""
    def __init__(self, punten, kant):
        for _ in range(4):                # cut the corners until they are round
            punten = [punten[0],*[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(punten,punten[1:]) for t in (.25,.75)],punten[-1]]
        self.punten, self.kant = punten, kant
        self.weg = [0.]
        for a,b in zip(punten,punten[1:]):
            self.weg.append(self.weg[-1]+hypot(b[0]-a[0],b[1]-a[1]))
        self.lengte = self.weg[-1]

    def at(self, s, o=0.):
        """The point o metres inland after s metres, and the course there."""
        def op(s):
            s = min(max(s,0.),self.lengte)
            i = min(int(np.searchsorted(self.weg,s,'right'))-1,len(self.punten)-2)
            t = (s-self.weg[i])/max(1e-6,self.weg[i+1]-self.weg[i])
            (x,d), (X,D) = self.punten[i:i+2]
            return x+(X-x)*t, d+(D-d)*t
        (x,d), (X,D), (p,q) = op(s-.3), op(s+.3), op(s)
        a = atan2(D-d,X-x)
        return p-self.kant*o*sin(a), q+self.kant*o*cos(a), a

    def bij(self, d=None, x=None):
        """How far along the way it first reaches a depth or a distance from the middle."""
        k, doel = (1,d) if x is None else (0,x)
        for a,b,s,t in zip(self.punten,self.punten[1:],self.weg,self.weg[1:]):
            if min(a[k],b[k]) <= doel <= max(a[k],b[k]) and a[k] != b[k]:
                return s+(t-s)*(doel-a[k])/(b[k]-a[k])
        return min((abs(p[k]-doel),s) for p,s in zip(self.punten,self.weg))[1]


group('09  •  Haven')
GX, GD, DX, DD = -5.5, -4., 2.8, 4.9      # Granaattoren and Duiventoren
WA, WL = atan2(DD-GD,DX-GX), hypot(DX-GX,DD-GD)
muur = lambda p, u=0., v=0., w=0., turn=0.: Vak(Vak(p,(GX+DX)/2,(GD+DD)/2,0.,WA),u,v,w,turn)      # u along the wall, -v towards the harbour


def langs_haven(x):
    return 6.3+.5*(x-4.6)-.0016*(x-4.6)**2


links = Oever([(-4.4,-86.),(-5.,-66.),(-6.2,-50.),(-7.6,-36.),(-9.1,-25.),(-10.5,-18.),(-12.2,-15.6),(-17.,-15.1),(-26.,-15.8),(-44.,-17.6)],1)
rechts = Oever([(4.2,-86.),(4.9,-66.),(6.1,-50.),(7.6,-36.),(9.2,-24.),(10.4,-14.),(11.2,-7.),(11.8,-2.2),(13.2,.6),(16.,langs_haven(16.)-9.),*((x,langs_haven(x)-9.) for x in (22.,30.,46.))],-1)
burcht = Oever([(-46.,-10.6),(-26.,-9.2),(-16.,-8.1),(-10.,-6.9),(-6.,-4.5)],1)
haven = Oever([(3.4,5.2),(4.6,6.3),*((x,langs_haven(x)) for x in (8.,14.,22.,32.,46.))],1)
GAT, KRUIN, MUUR = 1.05, .98, 1.95        # half the width of the arch, its crown, and the top of the wall
gang = [muur(None).point(u,v)[:2] for u,v in ((-GAT,-.3),(GAT,-.3),(GAT,7.6),(-GAT,7.6))]
omtrek = [*links.punten,*burcht.punten,muur(None).point(-WL/2,.12)[:2],muur(None).point(WL/2,.12)[:2],*haven.punten,*rechts.punten[::-1]]


def nat(X, D, rand):
    """Which of the points lie within an outline."""
    binnen = np.zeros(X.shape,bool)
    for (x,d),(p,q) in zip(rand,rand[1:]+rand[:1]):
        if d != q:
            binnen ^= ((D < d) != (D < q)) & (X < (p-x)*(D-d)/(q-d)+x)
    return binnen


VAART = []                                # moving ships: bow, course, length, half width and strength of the wake
ZON = 4.74                                # the evening sun stands this far to the right in the frame, the dawn sun to the left


def golf(x, d):
    h = np.sin(.9*x+.5*d)+.5*np.sin(.3*x-1.1*d)
    return .009*np.cos(1.9*x-.7*d+h)+.005*np.sin(4.1*x+1.3*d+.6*h)+.003*np.sin(2.3*x-6.2*d)


def schuim(x, d):
    """Foam along the bow waves and behind the stern of the ships under way."""
    f = np.zeros(x.shape)
    for X,D,a,L,b,kracht in VAART:
        e, t = -(x-X)*cos(a)-(d-D)*sin(a), np.abs((d-D)*cos(a)-(x-X)*sin(a))
        na = np.maximum(e-L,0.)
        boeg = np.exp(-((t-b-.2*np.maximum(e,0.))/(.12+.02*np.maximum(e,0.)))**2)*np.exp(-np.maximum(e,0.)/(1.1*L))*(e > 0)
        hek = .8*np.exp(-(t/(.6*b+.05*na))**2)*np.exp(-na/(.9*L))*(e > .9*L)
        f = np.maximum(f,kracht*np.maximum(boeg,hek))
    return f


def water_leggen():
    stap = .21
    xs, ds = np.arange(-40.,42.,stap), np.arange(-80.,28.,stap)
    X, D = np.meshgrid(xs,ds,indexing='ij')
    N = nat(X,D,omtrek)|nat(X,D,gang)
    cel = N[:-1,:-1]|N[1:,:-1]|N[1:,1:]|N[:-1,1:]
    i, j = np.nonzero(cel)
    n = len(ds)
    hoeken = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(hoeken,return_inverse=True)
    x, d = X.ravel()[used], D.ravel()[used]
    F = schuim(x,d)
    points = [xyz(float(a),float(b),grond(float(b))+peil+float(h)) for a,b,h in zip(x,d,golf(x,d)+.02*F)]
    ob = mesh('Haven van Breda',points,back.reshape(-1,4).tolist(),'Fjord',True)
    u = x*distance/(distance*cos(tilt)**2+d*cos(tilt)+(distance*sin(tilt)+3.4)*sin(tilt))
    licht = lambda plek: np.exp(-((u-plek)/(.9+.03*np.maximum(0.,-d)))**2)*np.clip((d+56.)/40.,0.,1.)
    for label,waarde in (('Schuim',F),('Avond',licht(ZON)),('Ochtend',licht(-ZON)*np.clip((-d-10.)/12.,0.,1.))):
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',waarde.astype(np.float32))


nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .018
shader = nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value = .085
ramp = shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('24414a'), color('5b8390')


def knoop(soort, *invoer, **eigen):
    """A shader node with its inputs: numbers, colours or outputs of other nodes."""
    k = nt.nodes.new('ShaderNode'+soort)
    for naam,waarde in eigen.items():
        setattr(k,naam,waarde)
    for i,waarde in enumerate(invoer):
        if hasattr(waarde,'node'):
            nt.links.new(waarde,k.inputs[i])
        elif waarde is not None:
            k.inputs[i].default_value = waarde
    return k


def korrel(maat, laag, hoog):
    """Noise that breaks foam and light into flecks."""
    waar = knoop('VectorMath',knoop('NewGeometry').outputs['Position'],maat,operation='MULTIPLY')
    ruis = knoop('TexNoise',waar.outputs[0])
    ruis.inputs['Scale'].default_value, ruis.inputs['Detail'].default_value = 1., 2.6
    return knoop('MapRange',ruis.outputs[0],laag,hoog).outputs[0]


zonpad = []                                # the low sun leaves a path on the water, on the other side at dawn
for label,deel in (('Avond',dict(evening=.8,dusk=.1)),('Ochtend',dict(dawn=.55))):
    k = knoop('Math',knoop('Attribute',attribute_name=label).outputs['Fac'],0.,operation='MULTIPLY')
    for f,m in moments:
        key(k.inputs[1],'default_value',deel.get(m,0.),f)
    zonpad.append(k.outputs[0])
nt.links.new(knoop('Math',knoop('Math',*zonpad,operation='ADD').outputs[0],korrel((1.5,4.2,1.),.52,.7),operation='MULTIPLY').outputs[0],shader.inputs['Emission Strength'])
shader.inputs['Emission Color'].default_value = color('ffc98a')
wit = knoop('BsdfDiffuse',color('eef6f5'))
menging = knoop('MixShader',knoop('Math',knoop('Attribute',attribute_name='Schuim').outputs['Fac'],korrel((4.6,4.6,1.),.24,.64),operation='MULTIPLY').outputs[0],shader.outputs[0],wit.outputs[0])
nt.links.new(menging.outputs[0],nt.nodes['Material Output'].inputs['Surface'])


def vlakte(p, binnen, buiten, delen, m, z=0., mag=None):
    """Ground between two lines with as many points. m may be a function of (x, d)."""
    for a,A,b,B in zip(binnen,buiten,binnen[1:],buiten[1:]):
        for s,t in zip(delen,delen[1:]):
            q = [(p0+(p1-p0)*k,q0+(q1-q0)*k) for (p0,q0),(p1,q1),k in ((a,A,s),(b,B,s),(b,B,t),(a,A,t))]
            x, d = sum(e[0] for e in q)/4, sum(e[1] for e in q)/4
            if mag and not mag(x,d):
                continue
            if sum(e[0]*f[1]-f[0]*e[1] for e,f in zip(q,q[1:]+q[:1])) < 0:
                q = q[::-1]
            p.face([(u,v,grond(v)+z) for u,v in q],m(x,d) if callable(m) else m)


def strook(p, oever, s0, s1, o0, o1, m, z=.012, stap=.9):
    """A strip along the water between two distances from the edge."""
    ss = stappen(s0,s1,stap)
    vlakte(p,[oever.at(s,o0)[:2] for s in ss],[oever.at(s,o1)[:2] for s in ss],(0.,1.),m,z)


def lap(p, x, d, turn, w, l, m, z=.012):
    """A rectangular patch of ground, cut up so that it follows the slope."""
    q, vs = Vak(None,x,d,0.,turn), stappen(-l/2,l/2,1.4)
    vlakte(p,[q.point(-w/2,v)[:2] for v in vs],[q.point(w/2,v)[:2] for v in vs],(0.,.5,1.) if w > 2. else (0.,1.),m,z)


land, erf, zerk, wand = city_parts(), city_parts(), city_parts(), city_parts()
fijn_eerst = (0.,.03,.08,.15,.25,.4,.6,.8,1.)
KNIK_L, KNIK_R = -17.6, -6.4              # where the banks turn away to the sides


def achterland(x):
    """Where the ground of the scene passes below the streets of the town."""
    return 21. if x < 3. else langs_haven(x)+16.


rijen = stappen(-84.,KNIK_L,1.6)
vlakte(land,[links.at(links.bij(d=d))[:2] for d in rijen],[(-42.,links.at(links.bij(d=d))[1]) for d in rijen],fijn_eerst,'Gras')
bocht = [links.at(s)[:2] for s in stappen(links.bij(d=KNIK_L),links.lengte,.8)]
vlakte(land,bocht,[(x,links.at(links.bij(d=KNIK_L))[1]) for x,d in bocht],(0.,.5,1.),'Gras')
rijen = stappen(-84.,KNIK_R,1.6)
vlakte(land,[rechts.at(rechts.bij(d=d))[:2] for d in rijen],[(42.,rechts.at(rechts.bij(d=d))[1]) for d in rijen],fijn_eerst,'Klinkers')
bocht = [rechts.at(s)[:2] for s in stappen(rechts.bij(d=KNIK_R),rechts.lengte,.8)]
vlakte(land,bocht,[(x,rechts.at(rechts.bij(d=KNIK_R))[1]) for x,d in bocht],(0.,.12,.3,.5,.75,1.),'Klinkers')
overkant = [*(burcht.at(s)[:2] for s in stappen(0.,burcht.lengte-1.2,1.)),*(muur(None).point(u,1.05)[:2] for u in stappen(-WL/2,WL/2,.45)),*(haven.at(s)[:2] for s in stappen(1.6,haven.lengte,.8))]
overkant = [p for p,q in zip(overkant,[(-99.,0.)]+overkant) if p[0] > q[0]]
vlakte(land,overkant,[(x,achterland(x)) for x,d in overkant],(0.,.025,.05,.08,.12,.17,.23,.3,.38,.46,.55,.64,.73,.82,.91,1.),
       lambda x,d: 'Gras' if x < 3.6 else 'Klinkers',mag=lambda x,d: not nat(np.array([x]),np.array([d]),gang)[0])
for oever,s0,s1 in ((links,0.,links.lengte),(rechts,0.,rechts.lengte),(burcht,0.,burcht.lengte),(haven,0.,haven.lengte)):
    for a,b in zip(stappen(s0,s1,.8),stappen(s0,s1,.8)[1:]):
        (x,d,_), (X,D,_), (p,q,_), (P,Q,_) = oever.at(a), oever.at(b), oever.at(a,-.05), oever.at(b,-.05)
        for face,m in (([(x,d,peil-.45),(X,D,peil-.45),(X,D,-.05),(x,d,-.05)],'Kaaimuur'),([(p,q,-.07),(P,Q,-.07),(P,Q,.035),(p,q,.035)],'Arduin')):
            (wand if m == 'Kaaimuur' else zerk).face([(u,v,grond(v)+w) for u,v,w in face][::oever.kant],m)
    strook(zerk,oever,s0,s1,-.05,.28,'Arduin',.035,.8)


group('10  •  Onderdelen')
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


def raam(f, u, y, z, w, h, lijst='Wit', fijn=1, glas=None, luiken=None):
    """A window in the wall v = y. fijn = 2 adds a sill and sash bars."""
    k = .03
    vlak(f,u-w/2-k,u+w/2+k,z-k,z+h+k,y-.012,lijst)
    vlak(f,u-w/2,u+w/2,z,z+h,y-.021,glas or lot.choice(ruiten))
    if fijn > 1:
        f.block(u,y-.04,z-.045,w+.12,.07,.03,lijst)
        vlak(f,u+.04*w-.012,u+.04*w+.012,z,z+h,y-.028,lijst)
        vlak(f,u-w/2,u+w/2,z+.58*h,z+.58*h+.026,y-.03,lijst)
    if luiken:
        for t in (-1,1):
            c = u+t*(.73*w+.012)
            vlak(f,c-.195*w,c+.195*w,z-.02,z+h+.02,y-.022,luiken)


def spits(w, h, n=4):
    """Outline of a pointed window, w wide and h high."""
    z = h-.866*w
    boog = [(-w/2+w*cos(pi/3*i/n),z+w*sin(pi/3*i/n)) for i in range(n+1)]
    return [(-w/2,0.),(w/2,0.),*boog,*[(-u,v) for u,v in boog[-2::-1]]]


def galm(f, u, y, z, w, h, m='Galmgat', rand=None, stijlen=0):
    """A pointed opening with a stone border and mullions."""
    if rand:
        f.face([(u+a,y-.012,z+b) for a,b in spits(w+.1,h+.08)],rand)
    f.face([(u+a,y-.024,z+b) for a,b in spits(w,h)],m)
    for i in range(stijlen):
        c = u+((i+1)/(stijlen+1)-.47)*w     # not exactly on a quarter, the baker needs the glass
        vlak(f,c-.016,c+.016,z,z+h-.62*w,y-.034,rand or 'Kerksteen licht')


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
        q.block(u,v+s*.05,z1+.06,.06,.06,.09,'e07f3f')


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


def huis(p, x, d, turn, w, l, h, lagen, muur, dak, stijl='trap', rise=None, *, lijst='Wit', fijn=2, cafe=None, kapellen=0, schouwen=1, band=None,
         luiken=None, assen=None, z=None):
    """A house of w x l on plan and h to the eaves. Its front looks towards -v. cafe is the colour of an awning."""
    q = Vak(p,x,d,grond(d) if z is None else z,turn)
    s, a, b = h/lagen, w/2, l/2
    q.block(0,0,h/2-.3,w,l,h+.6,muur)
    for f,span,uit,k in zijden(q,w,l):
        n = assen if assen and k%2 == 0 else max(1,round(span/(.8*s)))
        t, deur = span/n, lot.randrange(n)
        f.block(0,-uit,.05,span+(-.05 if k%2 else .05),.05,.1,'Arduin')
        for j in range(lagen):
            if band and j:
                f.block(0,-uit,(j-.02)*s,span+(-.03 if k%2 else .03),.03,.045,band)
            if cafe and j == 0 and k in (0,1,3):
                pui(f,-uit,span,.84*s,cafe,.5 if k == 0 else .35)
                continue
            for i in range(n):
                u = (i+.5)*t-span/2
                if k == j == 0 and i == deur:
                    voordeur(f,u,-uit,.62*s)
                elif k%2 == 0 or lot.random() < .7:
                    raam(f,u,-uit,(j+.24)*s,min(.5*t,.42*s),.56*s,lijst,fijn if k == 0 or fijn > 2 else 1,None,luiken if k == 0 else None)
    k = 0.
    if stijl in ('trap','klok','hals','tuit'):
        rise = rise or .74*w
        gabled_roof(q,stijl,w,l,h,rise,dak,muur,lijst)
        for u,v in ((-.18*w,.12),(.18*w,.12),(0,.5)) if stijl != 'hals' else ((0,.14),(0,.56)):
            raam(q,u,-b,h+v*rise,.24*s,.4*s,lijst,fijn)
    elif stijl == 'lijst':                # the ridge along the street
        rise = rise or .4*l
        k = 2*rise/l
        zadel(q,0,0,l,w,h,rise,dak,muur,.07,pi/2)
        for f,span,uit,j in zijden(q,w,l):
            if j%2 and rise > .55:
                raam(f,0,-uit,h+.12*rise,.3*s,.42*s,lijst)
    elif stijl == 'schild':
        rise = rise or .3*min(w,l)
        k = rise/(.85*min(w/2,l/2))
        schilddak(q,w,l,h,rise,dak)
    else:                                 # mansard
        rise = rise or .36*l
        voet, knik = [(-a-.05,-b-.06),(a+.05,-b-.06),(a+.05,b+.06),(-a-.05,b+.06)], [(-a,-b+.2),(a,-b+.2),(a,b-.2),(-a,b-.2)]
        rings(q,[[(u,v,h) for u,v in voet],[(u,v,h+.72*rise) for u,v in knik],
                 [(-a+.02,-.05,h+rise),(a-.02,-.05,h+rise),(a-.02,.05,h+rise),(-a+.02,.05,h+rise)]],dak)
        n = max(1,round(w/(.95*s)))
        for i in range(n):
            u = ((i+.5)/n-.5)*.92*w
            q.block(u,-b+.12,h+.36*rise,.4*s,.32,.56*rise,'Wit')
            raam(q,u,-b-.04,h+.16*rise,.26*s,.38*rise)
    q.block(0,0,h-.03,w+.07,l+.07,.07,lijst)
    for i in range(schouwen):
        schouw(q,(.3 if i else -.34)*w*lot.uniform(.85,1.1),lot.uniform(.02,.2)*l,h+.1,h+rise*(.75 if stijl in ('trap','klok','hals','tuit') else 1.)+lot.uniform(.1,.3)*s)
    for i in range(kapellen if k else 0):
        kapel(q,((i+.5)/kapellen-.5)*.84*w,-b,.18*b,h,k,min(.62*s,.42,.7*w/kapellen),min(.5*s,.36),muur,'Zink')
    return q


def pot(q, u, v, z, k=1.):
    """A flower pot with a round shrub."""
    lathe(q,u,v,[(z,.05*k),(z+.1*k,.065*k)],'Pannen donker',6)
    lathe(q,u,v,[(z+.08*k,.05*k),(z+.16*k,.1*k),(z+.25*k,.07*k),(z+.3*k,.01)],lot.choice(('Haag','7f9d50','c9566a','5f8f4a')),6)


lichten = []


def lantaarn(p, x, d, h=1.1, watt=0., z=None):
    """A lamp post with a lantern on top."""
    z = grond(d) if z is None else z
    p.vertical(x,d,z,z+.14,.045,'Gietijzer',.028,n=6)
    p.vertical(x,d,z+.14,z+h,.019,'Gietijzer',n=5)
    lathe(p,x,d,[(z+h,.032),(z+h+.12,.058)],'opal',4,pi/4)
    lathe(p,x,d,[(z+h+.12,.074),(z+h+.18,.012)],'Gietijzer',4,pi/4)
    if watt:
        lichten.append(((x,d,z+h-.08),watt))


group('11  •  Spanjaardsgat')
def muurvlak(f, b, y, z0, z1, gaten, m, diep=.17):
    """A wall from -b to b in the plane v = y around gun ports (u, z, w, h) that narrow inwards."""
    us = sorted({-b,b,*(u+s*w/2 for u,z,w,h in gaten for s in (-1,1))})
    zs = sorted({z0,z1,*(e for u,z,w,h in gaten for e in (z,z+h))})
    for a,c in zip(us,us[1:]):
        for e,g in zip(zs,zs[1:]):
            if not any(abs((a+c)/2-u) < w/2 and z < (e+g)/2 < z+h for u,z,w,h in gaten):
                vlak(f,a,c,e,g,y,m)
    for u,z,w,h in gaten:
        buiten = [(u-w/2,z),(u+w/2,z),(u+w/2,z+h),(u-w/2,z+h)]
        binnen = [(u-.28*w,z+.2*h),(u+.28*w,z+.2*h),(u+.28*w,z+.86*h),(u-.28*w,z+.86*h)]
        for (a,e),(c,g),(A,E),(C_,G) in zip(buiten,buiten[1:]+buiten[:1],binnen,binnen[1:]+binnen[:1]):
            f.face([(a,y,e),(c,y,g),(C_,y+diep,G),(A,y+diep,E)],'Natuursteen')
        f.face([(a,y+diep,e) for a,e in binnen],'Schietlicht')
        for c,e,q,g in ((u,z+h+.045,w+.16,.09),(u,z-.03,w+.12,.06),(u-w/2-.035,z+h/2,.07,h),(u+w/2+.035,z+h/2,.07,h)):
            f.block(c,y-.004,e,q,.04,g,'Natuursteen')


ZEVEN, STRAAL, GOOT = 2*pi/7, 2.2, 2.42


def toren(p, u, draai, kapkleur='Leien'):
    """One of the two gun towers: seven sides, two rows of ports, a slate roof and a small bulb."""
    q = muur(p,u,0.,0.,draai)
    r = -pi/2+ZEVEN/2
    a, b = STRAAL*cos(ZEVEN/2), STRAAL*sin(ZEVEN/2)
    lathe(q,0,0,[(peil-.5,2.44),(.02,2.25)],'Poortsteen',7,r)              # the sloping foot stands in the water
    lathe(q,0,0,[(peil-.3,2.455),(peil+.13,2.36)],'Algen',7,r,caps=False)
    for z,h,uit in ((.02,.1,.07),(1.17,.08,.045)):
        lathe(q,0,0,[(z,STRAAL+uit),(z+h,STRAAL+uit)],'Natuursteen',7,r)
    lathe(q,0,0,[(2.16,STRAAL+.02),(2.24,STRAAL+.1),(2.3,STRAAL+.1),(2.34,STRAAL+.17),(GOOT,STRAAL+.17)],'Natuursteen',7,r)
    for k in range(7):
        f = Vak(q,0,0,0,k*ZEVEN)
        for z0,z1,z in ((.12,1.17,.46),(1.25,2.16,1.5)):
            muurvlak(f,b,-a,z0,z1,[(0.,z,.66,.27)],'Poortsteen')
        for i in range(11):                                                # quoins, long and short in turn
            for s in (-1,1):
                z, L = .13+.184*i, .3 if (i%2 == 0) == (s > 0) else .17
                if not 1.02 < z < 1.24:
                    vlak(f,*sorted((s*b,s*(b-L))),z,z+.172,-a-.012,'Natuursteen')
    dak = [(GOOT,2.52),(2.49,2.52),(2.72,2.1),(3.12,1.58),(3.66,1.02),(4.2,.5),(4.52,.2)]
    lathe(q,0,0,dak,kapkleur,7,r)
    for k in range(7):                                                     # lead on the hips
        t = r+k*ZEVEN
        for (z,m),(Z,M) in zip(dak[1:],dak[2:]):
            q.tube((m*cos(t),m*sin(t),z),(M*cos(t),M*sin(t),Z),.03,'Lood',n=5)
    lathe(q,0,0,[(4.48,.25),(4.56,.27),(4.62,.15),(4.72,.11),(4.8,.13),(4.9,.24),(5.,.275),(5.1,.23),(5.2,.12),(5.32,.05),(5.6,.015)],'Lood',12)
    lathe(q,0,0,[(5.4,.012),(5.44,.055),(5.5,.055),(5.54,.012)],'Goud',8)
    q.vertical(0,0,5.5,5.82,.012,'Goud',n=4)
    q.block(.09,0,5.74,.24,.015,.1,'Goud')


def poortmuur(p):
    """The wall between the towers with the gate through which ships sailed to the castle."""
    q, B, y, dik = muur(p), WL/2-1.2, .1, 1.
    boog = [(GAT*cos(pi*i/16),KRUIN-GAT+GAT*sin(pi*i/16)) for i in range(17)]
    for v,s in ((y,1),(y+dik,-1)):
        for t in (-1,1):
            q.face([(a,v,z) for a,z in ((t*GAT,peil-.5),(t*B,peil-.5),(t*B,MUUR),(t*GAT,MUUR))][::t*s],'Poortsteen')
        for (a,z),(c,e) in zip(boog,boog[1:]):
            q.face([(c,v,e),(a,v,z),(a,v,MUUR),(c,v,MUUR)][::s],'Poortsteen')
    for (a,z),(c,e) in zip([(GAT,peil-.5)]+boog,boog+[(-GAT,peil-.5)]):
        q.face([(a,y,z),(c,y,e),(c,y+dik,e),(a,y+dik,z)],'Baksteen donker')
    q.block(0,y+dik/2,MUUR+.05,2*B,dik+.16,.1,'Natuursteen')
    q.block(0,y+dik/2,MUUR+.13,2*B,dik-.1,.08,'Natuursteen')
    for t in (-1,1):
        q.block(t*(GAT+(B-GAT)/2),y-.011,.07,B-GAT-.24,.08,.1,'Natuursteen')
        q.block(t*(GAT+(B-GAT)/2),y-.01,peil+.06,B-GAT-.24,.06,.24,'Algen')
        for u in (2.05,3.3):                                               # loopholes
            vlak(q,t*u-.1,t*u+.1,.7,1.26,y-.012,'Natuursteen')
            vlak(q,t*u-.035,t*u+.035,.76,1.2,y-.024,'Schietgat')
        for i in range(5):                                                 # blocks along the jambs
            q.block(t*(GAT+.1+.05*(i%2)),y+.03,peil+.12+.3*i-.12,.24+.1*(i%2),.16,.27,'Natuursteen')
    for i in range(13):                                                    # wedge stones around the arch
        a0, a1 = pi*(i+.04)/13, pi*(i+.96)/13
        r0, r1 = GAT-.01, GAT+(.3 if i%2 == 0 else .22)
        polygon(q,[(r0*cos(a0),KRUIN-GAT+r0*sin(a0)),(r1*cos(a0),KRUIN-GAT+r1*sin(a0)),(r1*cos(a1),KRUIN-GAT+r1*sin(a1)),(r0*cos(a1),KRUIN-GAT+r0*sin(a1))],y-.06,.16,'Natuursteen')
    q.block(0,y-.03,KRUIN+.62,.62,.1,.56,'Natuursteen')                    # the arms of the town: three saltires on red
    polygon(q,[(-.2,KRUIN+.82),(-.2,KRUIN+.58),(-.13,KRUIN+.47),(0.,KRUIN+.41),(.13,KRUIN+.47),(.2,KRUIN+.58),(.2,KRUIN+.82)],y-.11,.03,'Rood')
    for u,z in ((-.1,KRUIN+.72),(.1,KRUIN+.72),(0.,KRUIN+.55)):
        for s in (-1,1):
            q.face([(u-s*.055-.012,y-.118,z-.055),(u-s*.055+.012,y-.118,z-.055),(u+s*.055+.012,y-.118,z+.055),(u+s*.055-.012,y-.118,z+.055)],'Wit')
    for i in range(7):                                                     # the grille hangs raised in the arch
        u = (i-3)*.28
        q.tube((u,y+.42,KRUIN-GAT+.34),(u,y+.42,KRUIN-GAT+sqrt(GAT**2-u*u)),.022,'Gietijzer',n=5)
    for z in (.36,.66):
        k = sqrt(GAT**2-z*z)
        q.tube((-k,y+.42,KRUIN-GAT+z),(k,y+.42,KRUIN-GAT+z),.022,'Gietijzer',n=5)
    # Two pennants with the three saltires of Breda, clear of the embrasures.
    for t in (-1,1):
        u = t*2.72
        q.tube((u-.34,y-.136,1.87),(u+.34,y-.136,1.87),.027,'Goud',n=6)
        polygon(q,[(u-.261,1.86),(u-.261,.872),(u,.638),(u+.261,.872),(u+.261,1.86)],
                y-.14,.071,'Scheepsrood')
        for x,z in ((u-.132,1.54),(u+.132,1.54),(u,1.21)):
            for s in (-1,1):
                q.tube((x-.084,y-.151,z-s*.085),(x+.084,y-.151,z+s*.085),.025,'Wit',n=4)
        lamp('Spanjaardsgat • doek',xyz(*q.point(u,-.93,.421)),13.,.57,'ffdfbf',
             xyz(*q.point(u,y,1.384))).visible_glossy = False
    for t in (-1,1):                                                       # the canal behind it
        q.block(t*(GAT+.14),y+dik+3.2,-.5,.3,6.6,1.04,'Kaaimuur')
        q.block(t*(GAT+.2),y+dik+3.2,.03,.5,6.6,.05,'Arduin')
    q.block(0,y+dik+6.5,-.5,2.6,.3,1.04,'Kaaimuur')


p = city_parts()
toren(p,-WL/2,0.)
toren(p,WL/2,0.)
p.draw('Spanjaardsgat • torens',0,0,0)
p = city_parts()
poortmuur(p)
p.draw('Spanjaardsgat • poort',0,0,0)


group('12  •  Kasteel')
def kasteel():
    """The palace of the Nassaus, a military academy since 1828: four wings around a court, pale plaster under slate."""
    b = city_parts()
    q = Vak(b)
    W, L, e, h, nok = 13.4, 11., 3., 2.85, 1.35
    for u,v,w,l in ((0,-(L-e)/2,W,e),(0,(L-e)/2,W,e),(-(W-e)/2,0,e,L-2*e),((W-e)/2,0,e,L-2*e)):
        q.block(u,v,h/2-.1,w,l,h+.2,'Pleister')
    def ring(m, z):
        a, c = W/2+m, L/2+m
        return [(-a,-c,z),(a,-c,z),(a,c,z),(-a,c,z)]
    rings(q,[ring(.09,h),ring(.09,h+.06),ring(-e/2,h+nok),ring(-e-.05,h+.03)],'Leien',False)
    for z,uit,hoog,m in ((.1,.05,.24,'Arduin'),(.98,.03,.05,'Natuursteen'),(1.9,.03,.05,'Natuursteen'),(h-.05,.07,.13,'Wit')):
        for f,span,far,k in zijden(q,W,L):
            f.block(0,-far-uit/2,z,span if k%2 else span+2*uit,uit,hoog,m)
    for f,span,far,k in zijden(q,W,L):
        n = 14 if k%2 == 0 else 11
        for i in range(n):
            u = ((i+.5)/n-.5)*(span-.3)
            for j,(z,y) in enumerate(((.26,.58),(1.08,.68),(2.,.56))):
                if k == 0 and abs(u) < 1.2:
                    continue
                raam(f,u,-far,z,.36,y,'Wit',2 if k == 0 else 1)
        for i in range(6 if k%2 == 0 else 4):                              # dormers
            u = ((i+.5)/(6 if k%2 == 0 else 4)-.5)*(span-1.6)
            if k == 0 and abs(u) < 1.6:
                continue
            kapel(f,u,-far-.05,.34,h+.06,nok/(e/2),.42,.42,'Wit','Lood')
        for i in range(3 if k%2 == 0 else 2):
            schouw(f,(i-(1. if k%2 == 0 else .5))*3.6+1.1,-far+e/2+.1,h+nok-.3,h+nok+.45,.2)
    f = Vak(q,0,-L/2)                                                      # the middle bays under a pediment
    f.block(0,-.12,h/2+.05,2.5,.3,h+.1,'Pleister')
    for u in (-1.18,-.44,.44,1.18):
        f.block(u,-.3,1.05+h/2-.5,.13,.08,h-1.,'Natuursteen')
    polygon(f,[(-1.36,h+.1),(1.36,h+.1),(0,h+.8)],-.34,.5,'Natuursteen')
    zadel(f,0,.5,2.7,1.9,h+.12,.72,'Leien',None,.06)
    vlak(f,-.42,.42,.04,.86,-.285,'Natuursteen')
    vlak(f,-.31,.31,.04,.78,-.297,'2f4a3c')
    for u in (-.8,0.,.8):
        for z in (1.08,2.):
            raam(f,u,-.27,z,.34,.62,'Wit',2)
    lathe(f,0,-.36,[(h+.26,.01),(h+.26,.15),(h+.5,.15)],'Goud',10)
    lathe(q,0,-(L-e)/2,[(h+nok-.25,.42),(h+nok+.5,.42),(h+nok+.54,.52),(h+nok+.62,.46),(h+nok+.86,.42),(h+nok+1.05,.22),(h+nok+1.12,.12),(h+nok+1.36,.02)],'Lood',8,pi/8)
    for k in range(8):
        galm(Vak(q,0,-(L-e)/2,0,k*pi/4),0,-.39,h+nok+.02,.16,.4,'Lichtraam','Wit')
    q.vertical(0,-(L-e)/2,h+nok+1.3,h+nok+2.2,.018,'Wit',n=5)
    return b


KX, KD, KT = -13., 7.8, -.1
kasteel().draw('Kasteel van Breda',KX,KD,grond(KD)+.06,KT)
vlaggen = [(*Vak(None,KX,KD,0.,KT).point(0.,-4.),grond(KD)+6.44,.95,('b3282d','f4f1ea','24458c'))]
vlaggen = [(x,d,z,w,m) for x,d,_,z,w,m in vlaggen]
p = city_parts()                          # Huis Brecht, the oldest house of the castle, painted white
huis(p,-2.6,9.4,.32,2.1,3.2,1.5,2,'Creme','Pannen oud','trap',1.35,lijst='Natuursteen',luiken='8f2f28',schouwen=2)
huis(p,-.2,12.2,.32,2.8,2.,1.1,2,'Creme','Pannen oud','lijst',.9,kapellen=2)
p.draw('Huis Brecht',0,0,0)


group('13  •  Haven en Prinsenkade')
muren = ('Baksteen','Baksteen donker','Baksteen licht','Creme','Baksteen bruin','Wit','Baksteen geel','Baksteen')
daken = ('Pannen','Pannen donker','Pannen zwart','Pannen','Leien','Pannen oud')
doek = ('c8392c','2f6f8f','3f8f6a','d9a441','8f2f28','35506b')


def rij(p, plek, breedtes, seed, l=(3.1,3.7), h=(1.75,2.2), lagen=None, stijlen=('trap','klok','hals','tuit','lijst'), fijn=2, cafe=0., eerste=None):
    """Houses side by side. plek(s, back) gives the place and the turn of a house s metres along the row."""
    r, s, vorige = Random(seed), 0., (None,None,None)
    for i,w in enumerate(breedtes):
        e, k = r.uniform(*l), r.uniform(*h)
        x, d, t = plek(s+w/2,e/2+r.uniform(-.05,.08))
        s += w
        kleur = r.choice([m for m in muren if m != vorige[0]]), r.choice([m for m in daken if m != vorige[1]]), r.choice([m for m in stijlen if m != vorige[2]])
        if eerste and i < len(eerste):
            kleur = eerste[i]
        vorige = kleur
        huis(p,x,d,t,w,e,k,lagen or max(2,round(k/.64)),kleur[0],kleur[1],kleur[2],lijst='Natuursteen' if kleur[0] in ('Wit','Creme') else r.choice(('Wit','Creme')),
             fijn=fijn,kapellen=r.choice((1,2)) if kleur[2] == 'lijst' else 0,schouwen=r.choice((1,1,2)),cafe=r.choice(doek) if r.random() < cafe else None,
             band=r.choice((None,None,'Creme')),luiken=r.choice((None,None,None,'2f5a45','8f2f28')) if kleur[0] in ('Wit','Creme','Baksteen geel') else None)
    return s


GEVELLIJN = 3.5                           # from the water to the fronts along the Haven
def aan_haven(s, terug):
    x, d, a = haven.at(HAVEN0+s,GEVELLIJN+terug)
    return x, d, a


HAVEN0 = haven.bij(x=6.7)
p = city_parts()
s0 = 0.                                   # the first houses stay low, the tower of the church rises behind them
for w,l,h,lagen,muur_,dak,stijl,rise,look in (
        (1.5,3.,1.5,2,'Wit','Pannen','trap',1.1,dict(lijst='Natuursteen',luiken='2f5a45',cafe='c8392c')),
        (1.95,2.5,1.02,1,'Creme','Pannen oud','lijst',.62,dict(lijst='Natuursteen',cafe='2f6f8f',kapellen=2,schouwen=2)),
        (1.7,3.1,1.5,2,'Baksteen','Pannen zwart','klok',1.2,dict(cafe='d9a441')),
        (1.55,3.2,1.62,2,'Baksteen geel','Pannen donker','hals',1.2,dict(cafe='3f8f6a',luiken='2f5a45'))):
    x, d, t = aan_haven(s0+w/2,l/2)
    huis(p,x,d,t,w,l,h,lagen,muur_,dak,stijl,rise,**look)
    s0 += w
lengte = s0+rij(p,lambda s,terug: aan_haven(s0+s,terug),(2.,1.75,2.1,1.7,2.2,1.8,1.95,2.2,1.75,2.,2.1),17,l=(2.9,3.4),h=(1.4,1.85),cafe=.8,
                eerste=(('Baksteen donker','Pannen','trap'),('Creme','Leien','klok'),('Baksteen','Pannen','lijst')))
p.draw('Haven • gevels',0,0,0)


def dwars(kant, d0, o, turn=0.):
    """A street that leaves the water to one side. Its fronts look towards the viewer."""
    oever = links if kant < 0 else rechts
    x0, _, _ = oever.at(oever.bij(d=d0))
    def plek(s, terug):
        return x0+kant*(o+s)*cos(turn)-terug*sin(turn), d0+terug*cos(turn)+kant*(o+s)*sin(turn), turn
    return plek


p = city_parts()
for i,(kant,d0,o,breed,fijn) in enumerate(((1,-22.4,5.2,(2.2,2.,2.4,2.1,2.3),2),(1,-34.6,5.2,(2.1,2.4,1.9,2.2,2.2),2),(1,-46.4,5.2,(2.3,2.,2.2,2.2),2),(1,-57.6,5.2,(2.,2.3,2.1,2.,2.3),1),
                                           (1,-68.4,5.2,(2.2,2.1,2.2,2.),1),(-1,-39.4,4.8,(2.2,2.4,2.,2.2,2.3),2),(-1,-50.6,4.8,(2.1,2.3,2.2,2.2),2),(-1,-61.8,4.8,(2.3,2.,2.2,2.1),1),(-1,-72.4,4.8,(2.,2.3,2.2,2.1),1))):
    rij(p,dwars(kant,d0,o,.05*kant),breed,31+i,fijn=fijn,cafe=.5 if d0 in (-22.4,-34.6) and kant > 0 else 0.)
p.draw('Prinsenkade • huizen',0,0,0)


group('14  •  Stad')
town = bd.City('Stad',1252,near=10.,far=88.,top=.436,level=0.,turn=.34,shrink=.4,start=10.,storey=.56,pitch=.41,street=.5,cell=(8.2,7.),haze=(.03,.24))
town.base = lambda d: grond(d)-.03
polder = bd.plain('Baronie',1469,near=30.,far=178.,top=.42,turn=.5,shrink=.32,cell=(5.,12.),haze=(.06,.32),fill=False)
polder.base = lambda d: grond(d)-.06


def zet(name, u, top, parts, turn=.1, **look):
    return town.put(parts,*town.spot(u,top),turn,name=name,**look)


def grote_kerk():
    """97 m of pale stone: three square stages, an open octagon and a bulb with a lantern. In tens of metres, the west front towards -v."""
    b, m, licht = city_parts(), 'Kerksteen', 'Kerksteen licht'
    for i,(z0,z1,w,pijler) in enumerate(((0.,2.45,1.6,.3),(2.45,4.05,1.44,.26),(4.05,5.55,1.3,.22))):
        b.block(0,0,(z0+z1)/2,w,w,z1-z0,m)
        for s in (-1,1):
            for t in (-1,1):                                               # two buttresses on every corner
                b.block(s*(w/2-.13),t*(w/2+.05),(z0+z1)/2-.05,pijler*.72,pijler,z1-z0-.1,licht)
                b.block(s*(w/2+.05),t*(w/2-.13),(z0+z1)/2-.05,pijler,pijler*.72,z1-z0-.1,licht)
        b.block(0,0,z1,w+.2,w+.2,.09,licht)
        for k in (0,1,3):
            f = Vak(b,0,0,0,k*pi/2)
            if i == 0 and k == 0:
                galm(f,0,-w/2,.05,.5,.72,'Eik',licht)
                galm(f,0,-w/2,.98,.66,1.28,'Kerkraam',licht,3)
            elif i == 0:
                for u in (-.24,.24):
                    galm(f,u,-w/2,.5,.3,1.65,m,licht,1)
            elif i == 1:
                for u in (-.25,.25):
                    galm(f,u,-w/2,2.62,.3,1.24,'Galmgat',licht,1)
            else:
                for u in (-.23,.23):
                    galm(f,u,-w/2,4.16,.28,.9,'Galmgat',licht,1)
                f.tube((0,-w/2-.05,5.27),(0,-w/2+.02,5.27),.24,'Goud',n=16)
                f.tube((0,-w/2-.062,5.27),(0,-w/2-.04,5.27),.2,'27384e',n=16)
                f.block(0,-w/2-.07,5.35,.03,.012,.16,'Goud')
                f.block(.05,-w/2-.07,5.27,.12,.012,.03,'Goud')
    for i in range(7):                                                     # the parapet
        for s in (-1,1):
            b.block((i/6-.5)*1.42,s*.71,5.7,.09,.06,.2,licht)
            b.block(s*.71,(i/6-.5)*1.42,5.7,.06,.09,.2,licht)
    for s in (-1,1):
        for t in (-1,1):                                                   # pinnacles that lean on the octagon
            b.block(s*.66,t*.66,5.85,.2,.2,.62,licht)
            lathe(b,s*.66,t*.66,[(6.16,.17),(6.2,.17),(6.78,.01)],licht,4,pi/4)
            b.tube((s*.6,t*.6,5.98),(s*.36,t*.36,6.5),.045,licht,n=4)
    r = .56
    lathe(b,0,0,[(5.55,r),(5.86,r)],m,8,pi/8)
    lathe(b,0,0,[(6.98,r),(7.2,r),(7.22,r+.1),(7.3,r+.1)],licht,8,pi/8)
    for k in range(8):
        a, f = k*pi/4+pi/8, Vak(b,0,0,0,k*pi/4)
        b.vertical(r*cos(a),r*sin(a),5.8,7.05,.09,licht,n=6)
        lathe(b,(r+.06)*cos(a),(r+.06)*sin(a),[(7.26,.05),(7.42,.05),(7.6,.005)],licht,4)
        y, w = -r*cos(pi/8), r*sin(pi/8)
        for s in (-1,1):                                                   # spandrels leave a pointed arch between the piers
            f.face([(s*w,y,6.55),(s*w,y,7.),(0,y,7.),(s*.02,y,6.96),(s*.5*w,y,6.82)][::s],licht)
        f.block(0,y,6.2,.035,.05,1.5,licht)
        f.block(0,y,6.3,2*w,.05,.05,licht)
    lathe(b,0,0,[(5.8,.2),(7.1,.2)],'Galmgat',8,pi/8)
    lathe(b,0,0,[(7.28,.54),(7.4,.5),(7.54,.55),(7.72,.64),(7.92,.66),(8.1,.58),(8.26,.42),(8.4,.27),(8.52,.2)],'Lood',12)
    for k in range(8):
        a = k*pi/4+pi/8
        q = [(7.4,.5),(7.54,.55),(7.72,.64),(7.92,.66),(8.1,.58),(8.26,.42),(8.4,.27)]
        for (z,m0),(Z,M0) in zip(q,q[1:]):
            b.tube((m0*cos(a),m0*sin(a),z),(M0*cos(a),M0*sin(a),Z),.022,'Goud',n=3)
        b.vertical(.17*cos(a),.17*sin(a),8.5,8.86,.03,licht,n=4)
    lathe(b,0,0,[(8.84,.24),(8.9,.25),(8.98,.13),(9.05,.13),(9.13,.21),(9.22,.22),(9.32,.14),(9.42,.06),(9.86,.012)],'Lood',10)
    lathe(b,0,0,[(9.56,.01),(9.61,.065),(9.66,.01)],'Goud',8)
    b.block(.08,0,9.84,.2,.02,.1,'Goud')
    # The church behind the tower: nave, transept, choir and a ring of chapels.
    def schip(q, w, l, h, rise, n, kant=(-1,), luchtboog=True):
        """A vessel along v from 0, with buttresses and pointed windows on the sides that show."""
        q.block(0,l/2,h/2,w,l,h,m)
        zadel(q,0,l/2,w,l,h,rise,'Leien',m,.06)
        q.block(0,l/2,h,w+.1,l,.07,licht)
        for s in kant:
            f = Vak(q,0,l/2,0,-pi/2 if s < 0 else pi/2)
            for i in range(n):
                galm(f,((i+.5)/n-.5)*l*s,-w/2,.3*h,.5*l/n,.62*h,'Kerkraam',licht,1)
            for i in range(n+1):
                f.block((i/n-.5)*l,-w/2-.06,.46*h,.12,.16,.92*h,licht)
                lathe(f,(i/n-.5)*l,-w/2-.06,[(.92*h,.09),(1.05*h,.09),(1.3*h,.005)],licht,4,pi/4)
    schip(Vak(b,0,.7),1.5,3.8,2.55,1.05,5)
    schip(Vak(b,0,5.7),1.5,2.6,2.55,1.05,3)
    for s in (-1,1):                                                       # aisles with a gable over every bay
        for v0,l,n in ((.7,3.8,4),(5.7,2.2,3)):
            q = Vak(b,s*1.2,v0)
            q.block(0,l/2,.72,.95,l,1.44,m)
            for i in range(n):
                g = Vak(q,0,(i+.5)*l/n,0,pi/2)
                zadel(g,0,0,l/n,.98,1.44,.5,'Leien',licht,.0)
                if s < 0:
                    f = Vak(q,0,(i+.5)*l/n,0,-pi/2)
                    galm(f,0,-.475,.32,.5*l/n,1.2,'Kerkraam',licht,1)
                    f.block(-.5*l/n,-.52,.7,.12,.16,1.4,licht)
                    lathe(f,-.5*l/n,-.52,[(1.4,.09),(1.6,.09),(1.95,.005)],licht,4,pi/4)
    q = Vak(b,-2.1,5.1,0,-pi/2)                                            # the transept with a tall window in its front
    q.block(0,2.1,1.28,1.5,4.2,2.56,m)
    zadel(q,0,2.1,1.5,4.2,2.55,1.1,'Leien',m,.05)
    polygon(q,[(-.84,2.5),(.84,2.5),(0,3.78)],-.08,.12,licht)
    galm(q,0,-.09,.62,.92,2.1,'Kerkraam',licht,3)
    for s in (-1,1):
        q.block(s*.78,-.04,1.4,.2,.22,2.8,licht)
        lathe(q,s*.78,-.04,[(2.8,.14),(3.1,.14),(3.7,.005)],licht,4,pi/4)
    lathe(b,0,8.3,[(0,.98),(2.55,.98),(2.62,1.04),(3.55,.03)],'Kerksteen',8,pi/8)
    lathe(b,0,8.3,[(2.58,1.05),(3.6,.03)],'Leien',8,pi/8)
    lathe(b,0,8.3,[(0,1.65),(1.4,1.65),(1.45,1.7),(1.95,1.)],'Kerksteen',8,pi/8)
    lathe(b,0,5.1,[(3.3,.2),(4.,.2),(4.04,.28),(4.14,.3),(4.3,.14),(4.36,.1),(4.9,.01)],'Lood',8,pi/8)       # the ridge turret
    return b


def koepel():
    """The round prison of 1886 under its dome, 38 m high, behind a gatehouse. In tens of metres."""
    b = city_parts()
    lathe(b,0,0,[(0,2.65),(1.42,2.65),(1.46,2.76),(1.6,2.76)],'Baksteen',32)
    for j in range(3):
        for k in range(26):
            a = pi+pi*(k+.5)/26
            f = Vak(b,0,0,0,a+pi/2)
            vlak(f,-.06,.06,.22+.42*j,.44+.42*j,-2.665,'honey' if (k*7+j*3)%4 == 0 else 'smoke')
    koep = [(1.6+1.75*sin(t),2.62*cos(t)) for t in (pi/2*i/9 for i in range(9))]
    lathe(b,0,0,[*koep,(3.34,.46)],'Lood',32)
    for k in range(16):
        a = 2*pi*k/16
        for (z,r),(Z,R) in zip(koep,koep[1:]+[(3.34,.46)]):
            b.tube((r*cos(a),r*sin(a),z),(R*cos(a),R*sin(a),Z),.035,'Zink',n=3)
    lathe(b,0,0,[(3.3,.42),(3.62,.42),(3.66,.5),(3.9,.05)],'Zink',12)
    lathe(b,0,0,[(3.36,.43),(3.56,.43)],'Lichtraam',12)
    b.block(0,-3.3,.62,3.4,1.1,1.24,'Baksteen donker')
    zadel(b,0,-3.3,1.1,3.4,1.24,.5,'Pannen zwart','Baksteen donker',.05,pi/2)
    for s in (-1,1):
        b.block(s*.75,-3.9,.9,.5,.5,1.8,'Baksteen')
        lathe(b,s*.75,-3.9,[(1.8,.4),(2.4,.01)],'Leien',4,pi/4)
        for z in (.4,.9,1.35):
            vlak(b,s*.75-.08,s*.75+.08,z,z+.22,-4.162,'honey')
    return b


def begijnhof():
    """White and brick cottages around a herb garden, with a chapel."""
    b, r = city_parts(), Random(1535)
    b.block(0,0,.02,6.4,4.4,.04,'Gras')
    for v in (-1.,0.,1.):
        b.block(0,v,.05,5.6,.2,.02,'Grind')
    for i in range(9):
        for v in (-.55,.5):
            b.block(-2.6+.65*i,v,.07,.44,.44,.08,('Haag','7f9d50','9a62a8','5f8f4a')[r.randrange(4)])
    for i in range(7):
        huis(b,-3.+1.*i,2.6,0.,1.,1.3,.72,1,r.choice(('Creme','Baksteen','Wit')),r.choice(('Pannen','Pannen donker')),'lijst',.72,fijn=1,z=0.,kapellen=1)
    for s in (-1,1):
        for i in range(4):
            huis(b,s*3.9,-1.7+1.*i,-s*pi/2,1.,1.3,.72,1,r.choice(('Creme','Baksteen')),r.choice(('Pannen','Pannen donker')),'lijst',.72,fijn=1,z=0.)
    return b


KERK = 7.55/9.86                          # the scale of the tower
kerk = grote_kerk()
kerk.block(0,4.4,-.6,3.6,10.4,1.2,'Kerksteen')
kerk.vs = [(KERK*u,KERK*v,KERK*w) for u,v,w in kerk.vs]
KERKX, KERKD = 7.35, 16.6
bd.put(kerk,'Grote Kerk',KERKX,KERKD,grond(KERKD)-.02,pi/4,flood=.42,haze=.02)
town.reserve(*Vak(None,KERKX,KERKD,0.,pi/4,KERK).point(-.3,4.4)[:2],5.4*KERK,12.*KERK,pi/4)
for u,top,h,w,look in ((-20.2,.468,3.1,1.,dict(style='stone',tone='b98468')),(-18.6,.462,2.5,1.2,dict(style='glass')),(15.4,.462,2.7,1.1,dict(style='slab'))):
    zet('Hoogbouw',u,top,bd.skyscraper(h,w,**look),.5,haze=.1)
zet('Koepelgevangenis',-2.4,.458,koepel(),.12,scale=.62,flood=.16,haze=.07)
zet('Begijnhof',-1.2,.478,begijnhof(),.24,scale=.7,haze=.04)
zet('Sint-Antoniuskathedraal',5.15,.468,bd.church(3.7,1,wall='cream',trim='stone',roof='slate',cap='slate',head='dome',slim=1.1),pi-.7,flood=.3,haze=.05)


def stadsrand(x):
    return 77.-.24*abs(x-4.)


def aan_wal(x, d):
    """The town begins behind the houses on the quay and behind the park of the castle, and ends where the farmland begins."""
    if d > stadsrand(x):
        return False
    if x > 3.6:
        return d > langs_haven(x)+GEVELLIJN+8.
    return d > (19.5 if x > -6. else 22.5)


wijkrng = Random(23)


def wijken(x, d):
    r = wijkrng.random()
    if d < 36. and -20. < x < -3.:
        return 'park'                                                      # the Valkenberg
    if d < 48.:
        return 'old' if r < .72 else 'quarter' if r < .92 else 'park'
    if d < 68.:
        return 'quarter' if r < .4 else 'old' if r < .62 else 'villas' if r < .84 else 'industry' if r < .88 else 'park'
    return ('villas','field','villas','park','field','copse','quarter','villas')[int(8*r)]


town.fill(wijken,where=aan_wal,apron=.5,walls=('ae6048','c98a6a','8f4f3d','eae0cf','d9b98c','b87258'),roofs=('b0593f','8f4938','565a64','bf6c4c'),
          old=('gabled','gabled','gable'),floors=(2,3,3),roof=('gable','gable','hip','flat'),lit=.34,glow=1.1,lamps=0,rise=.55,leafy=.8)
town.stats()


group('15  •  Baronie')
def verte(name, u, top, parts, haze=.3, turn=.2, **look):
    """Paint a thing on the plain, u metres from the middle of the frame."""
    x, d = polder.spot(u,top)
    bd.put(parts,name,x,d,polder.ground(x,d)-.05,turn,haze=haze,paint=True,**look)


polder.avenue([(-64.,84.),(-34.,92.),(-12.,87.),(10.,96.),(34.,88.),(70.,99.)],.8,lamps=False)
polder.avenue([(-70.,112.),(-30.,104.),(6.,113.),(40.,103.),(80.,115.)],.8,lamps=False)
polder.fill(kinds=lambda x,d: wijkrng.choices(('field','copse','village'),(.88,.09,.03))[0],
            where=lambda x,d: d > stadsrand(x)-3.,lamps=0,leafy=.3)
for u,top,h,m in ((-21.7,.434,2.4,'6f4a35'),(-4.1,.4325,2.3,'8a5a44'),(9.9,.433,2.4,'6f4a35')):
    verte('Molen',u,top,bd.windmill(h,wall=m),.1,.35)
for i,(u,top,h) in enumerate(((-19.4,.4275,1.4),(-13.6,.4245,1.2),(-7.6,.4255,1.3),(2.1,.4245,1.1),(9.6,.4265,1.4),(14.6,.4255,1.5),(17.2,.424,1.2))):
    verte('Dorpskerk',u,top,bd.church(h,1,wall='brick',trim='stone',roof='slate',cap='slate',head='spire' if i%3 else 'needle',storeys=2),.24,pi+.3*(i%3))
bd.hills('Boswachterij Dorst',[(-40,.4),(-26,.3),(-18,.5),(-11,.3),(-5,.12),(1,-.3)],d=172.,foot=.4202,haze=.3,detail=.5,seed=31)
bd.hills('Chaamse bossen',[(-3,-.3),(1,.12),(5,.3),(9,.22),(14,.3),(20,.2),(40,.3)],d=180.,foot=.4198,haze=.4,detail=.5,seed=12)
bd.hills('Ulvenhouts Bos',[(5.,-.3),(7.2,.16),(9.4,.46),(11.6,.5),(13.6,.24),(15.,-.2),(16,-.3)],d=150.,foot=.4232,haze=.2,detail=.6,seed=9,canopy=.1)
bd.hills('Mastbos',[(14.6,-.3),(16.,.2),(18.4,.74),(21.6,.86),(25.,.8),(40,.9)],d=140.,foot=.4245,haze=.14,detail=.6,seed=4,woods=('2f4a3c','54704a'),canopy=.12)
for i,u in enumerate((17.4,18.8,20.2,21.6)):
    verte('Windturbines A16',u,.4215,bd.turbine(4.4,angle=.5+.8*i,tone='c3cbd0'),.1,.3)


group('16  •  Schepen')
SPANT = (-.5,-.475,-.43,-.36,-.24,-.08,.1,.24,.33,.4,.45,.48,.5)
zomer = ('c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0')
haar = ('49342a','322a23','c9a279')


def romp(q, L, B, kleur, boord, boeg, hek, achter, band='Mosterd', dek='Eik', onder='Scheepsrood'):
    """A hull with its bow towards +u. boord is the height of the gunwale at the stern, in the waist and at the bow."""
    def breed(t):
        if t > .5-boeg:
            return max(.05,(1-((t-.5+boeg)/boeg)**2.3)**.6)
        return 1-(1-achter)*max(0.,(-.5+hek-t)/hek)**1.8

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
    for s in (-1,.12,1):
        for t in (-1,1):
            q.block(u+s*(l/2-.02),t*(b/2-.02),z+.65*h,.045,.045,.44*h,m)
    for s in (-1,1):
        q.block(u+s*(l/2-.02),.03,z+.65*h,.045,.045,.44*h,m)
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


def zwaard(q, u, b, z):
    """The leeboards of a flat-bottomed ship."""
    for s in (-1,1):
        pts = [(u+.62*(1-cos(a))/2*1.5-.1,z-.36*sin(a)*(.6+.4*(1-cos(a))/2)) for a in (pi*i/8 for i in range(9))]
        q.face([(x,s*(b+.05),h) for x,h in (pts if s < 0 else pts[::-1])],'Eik')
        q.face([(x,s*(b+.015),h) for x,h in (pts[::-1] if s < 0 else pts)],'Eik')


def mens(q, u, v, z, kleur, h=.4, hoofd=None):
    """Someone on board."""
    for s in (-1,1):
        q.tube((u,v+s*.075*h,z),(u,v+s*.045*h,z+.46*h),.055*h,'293445',n=4)
    q.vertical(u,v,z+.4*h,z+.8*h,.12*h,kleur,.15*h,n=6)
    q.vertical(u,v,z+.8*h,z+.96*h,.065*h,'d9a27c',.085*h,n=6)
    q.vertical(u,v,z+.92*h,z+1.01*h,.1*h,hoofd or lot.choice(haar),.06*h,n=6)


def zeil(q, hals, schoot, piek, klauw, bol, m=('Tanzeil','Tanzeil licht'), n=7, k=6):
    """A sail between tack, clew, peak and throat, filled by the wind to a depth of bol along v."""
    def op(s, t):
        u, v, w = ((a*(1-s)+b*s)*(1-t)+(e*(1-s)+c*s)*t for a,b,c,e in zip(hals,schoot,piek,klauw))
        return u, v+bol*4*s*(1-s)*(.45+.55*sin(pi*min(1.,.15+.85*t))), w
    for i in range(n):
        for j in range(k):
            vier = op(i/n,j/k), op((i+1)/n,j/k), op((i+1)/n,(j+1)/k), op(i/n,(j+1)/k)
            for e,r in ((.007,1),(-.007,-1)):
                q.face([(u,v+e,w) for u,v,w in vier][::r],m[i%2])


def tuig(q, L, B, u, z, H, lij, hoek=.6, kluiver=0.):
    """Mast, boom, a short bent gaff and tanned sails, set to the side lij = 1 or -1 of the ship."""
    G, g, top = .5*L, .25*L, z+.7*H
    rond = lambda t, h, k=1.: (u-.06-t*cos(k*hoek),lij*t*sin(k*hoek),h)
    q.vertical(u,0,z,z+H,.045,'Mast',.02,n=7)
    q.vertical(u,0,z+H,z+H+.07,.03,'Goud',n=6)
    q.vertical(u,0,z+H-.13,z+H-.039,.052,'Festivallicht',n=6)
    # An oil lantern hanging from the shroud on the quay side.
    q.tube((u-.4,.46*B,z+.4),(u-.56,.46*B,z+.4),.021,'Gietijzer',n=5)
    lathe(q,u-.51,.46*B,[(z+.21,.066),(z+.32,.084),(z+.39,.036)],'Festivallicht',7)
    lichten.append((q.point(u-.55,.44*B,z+.565),.19))
    lamp('Tjalk • zeil',xyz(*q.point(u-.41,.49*B,z+.739)),13.,.24,'ffc57e',
         xyz(*q.point(u-.66,-.46*B,z+H*.42))).visible_glossy = False
    q.tube(rond(0,z+.5),rond(G,z+.66),.028,'Mast',n=5)
    for (a,b),(c,e) in zip(((0.,0.),(.45,.27),(.8,.42)),((.45,.27),(.8,.42),(1.,.47))):
        q.tube(rond(a*g,top+b*g*1.6,.9),rond(c*g,top+e*g*1.6,.9),.026,'Mast',n=5)
    zeil(q,rond(.05,z+.56),rond(.96*G,z+.72),rond(.97*g,top+.7*g,.9),rond(.04,top-.02),lij*.24)
    zeil(q,(.49*L,0,z+.42),(u-.2,lij*.44*B,z+.6),(u-.02,lij*.03,z+.9*H),(u+.05,0,z+.92*H),lij*.2,n=5)
    if kluiver:
        q.tube((.44*L,0,z+.36),(.5*L+kluiver,0,z+.62),.034,'Mast',.02,n=6)
        zeil(q,(.5*L+.94*kluiver,0,z+.68),(u+.46*L*.5,lij*.3*B,z+.86),(u+.03,lij*.03,z+.985*H),(u+.08,0,z+.995*H),lij*.2,n=5)
        q.tube((.5*L+kluiver,0,z+.62),(u,0,z+H-.02),.006,'Rubber',n=3)
    for a,c in ((.5*L,0.),(u-.4,.5*B),(u-.4,-.5*B),(u+.1,-lij*.5*B)):
        q.tube((u,0,z+H-.1),(a,c,z+.08),.006,'Rubber',n=3)
    q.tube(rond(G,z+.66),(u,0,z+H-.05),.006,'Rubber',n=3)
    for e,r in ((.004,1),(-.004,-1)):                                      # a pennant that streams to the lee side
        q.face([(u,e,z+H+.05),(u-.5*cos(hoek),lij*.5*sin(hoek)+e,z+H-.02),(u,e,z+H-.09)][::r],'Rood')


def vlag_achter(q, u, z, w=.6, m=('b3282d','f4f1ea','24458c')):
    q.tube((u+.04,0,z-.02),(u-.12,0,z+.72),.014,'Eik',n=4)
    x, d, h = q.point(u-.12,0,z+.7)
    vlaggen.append((x,d,h,w,m))


MATEN = {'tjalk':(5.6,1.62),'bol':(4.4,1.66),'steil':(5.4,1.36),'luxe':(6.4,1.32),'sleper':(4.4,1.4)}


def schip(p, x, d, a, soort, kleur, band='Mosterd', luik='Scheepsgroen', wal=None, vlag=True):
    """One of the old barges. wal = (shore, metres along it) ties it to the quay with two lines and a gangway."""
    L, B = MATEN[soort]
    q = Vak(p,x,d,grond(d)+peil,a)
    if soort == 'sleper':
        hoog = romp(q,L,B,kleur,(.36,.26,.7),.28,.26,.62,band,'Scheepsrood')
        roef(q,-.1*L,.2*L,.8,.22,.44,'Creme','Eik',3,'Eik')
        hut(q,.11*L,.66,.62,.7,.52,'Eik','Wit')
        lathe(q,-.05*L,0,[(.66,.16),(1.3,.14)],'Teer',12)
        lathe(q,-.05*L,0,[(1.,.158),(1.14,.154)],'Rood',12)
        q.vertical(.02*L,0,1.1,1.9,.022,'Eik',n=5)
        for t in (-.3,-.18,-.06,.06,.18,.29):
            for w in (-1,1):
                q.tube((t*L,w*.5*B,hoog(t)-.17),(t*L,w*(.5*B+.08),hoog(t)-.17),.09,'Rubber',n=9)
    elif soort == 'luxe':
        hoog = romp(q,L,B,kleur,(.46,.26,.74),.2,.2,.5,band)
        luiken(q,-.1*L,.29*L,.9,.2,luik)
        hut(q,-.19*L,.24,.66,.88,.7,'Eik','Wit')
        roef(q,-.45*L,-.26*L,.82,.32,.32,'Wit',luik,3)
        q.vertical(.34*L,0,.3,2.1,.034,'Mast',.018,n=6)
        q.tube((.4*L,-.22,.6),(.4*L,.22,.6),.08,'Gietijzer',n=8)
    else:
        rond = soort != 'steil'
        hoog = romp(q,L,B,kleur,(.46,.26,.54) if rond else (.4,.24,.56),.32 if rond else .2,.3 if rond else .2,.4,band)
        roef(q,-.4*L,-.14*L,.6*B,.24,.4,'Wit' if rond else 'Creme',luik,3)
        luiken(q,-.1*L,.22*L,.62*B,.2,luik)
        u, H, G = .29*L, {'tjalk':3.1,'bol':2.7,'steil':2.9}[soort], .5*L
        q.vertical(u,0,.2,.2+H,.04,'Mast',.018,n=6)
        q.vertical(u,0,.2+H,.27+H,.026,'Goud',n=6)
        q.tube((u-.08,0,.82),(u-G,0,1.02),.024,'Mast',n=5)
        q.tube((u-.12,0,.93),(u-.94*G,0,1.12),.075,'Tanzeil',.05,n=7)       # the sail is furled on the boom
        q.tube((u-G,0,1.02),(u,0,.12+H),.006,'Rubber',n=3)
        for b,c in ((.49*L,0.),(u-.4,.44*B),(u-.4,-.44*B)):
            q.tube((u,0,.1+H),(b,c,.3),.006,'Rubber',n=3)
        zwaard(q,-.02*L,.52*B,.36)
        q.tube((-.5*L,0,.5),(-.4*L,0,.62),.03,'Eik',n=5)
        q.face([(-.53*L,.0,-.1),(-.47*L,.0,-.1),(-.485*L,.0,.56),(-.53*L,.0,.5)],'Eik')
        pot(q,-.12*L,-.2*B,.24,.8)
    if vlag:
        vlag_achter(q,-.5*L,hoog(-.5))
    if wal:
        oever, s = wal
        k = 1 if abs(cos(a-oever.at(s)[2])) == cos(a-oever.at(s)[2]) else -1
        e, land_, h = Vak(p,x,d,grond(d)+peil,oever.at(s)[2]), oever.kant, -peil+.03
        for t in (-.42,.42):
            X, D, _ = oever.at(s+t*L,.17)
            e.tube((.93*t*L,land_*.18*B,.42),(e.c*(X-x)+e.s*(D-d),e.c*(D-d)-e.s*(X-x),h+.07),.01,'Creme',n=3)
        v0, v1, u = land_*.34*B, land_*(B/2+.6), -k*.12*L
        e.face([(u-.13,v0,.34),(u+.13,v0,.34),(u+.13,v1,h),(u-.13,v1,h)][::land_],'Vlonder')
        for w in (-.13,.13):
            e.tube((u+w,v0,.56),(u+w,v1,h+.22),.012,'Wit',n=3)
    return q


def aan(p, oever, s, soort, kleur, keer=1, o=None, **look):
    """Moor a barge along a shore. keer = -1 turns its bow."""
    x, d, a = oever.at(s,-(MATEN[soort][1]/2+.16) if o is None else o)
    return schip(p,x,d,a+(0. if keer > 0 else pi),soort,kleur,wal=(oever,s) if o is None else None,**look)


def turfschip(p, x, d, a):
    """The peat barge with which the town was taken in 1590, its mast lowered for the gate."""
    L, B = 5.2, 1.62
    q = Vak(p,x,d,grond(d)+peil,a)
    hoog = romp(q,L,B,'Teer',(.46,.27,.56),.32,.3,.42,'Mosterd')
    roef(q,-.4*L,-.2*L,.6*B,.24,.34,'Creme','Scheepsgroen',3)
    r, u0, u1, b = Random(1590), -.15*L, .29*L, .66*B
    q.block((u0+u1)/2,0,.27,u1-u0+.08,b+.08,.16,'Eik')
    for j in range(5):                                                     # sods of peat, stacked
        nu, nv = 14-2*j, 8-(3*j+1)//2
        q.block((u0+u1)/2,0,.32+.085*j,(nu-1)*.16,(nv-1)*.13,.085,'Turf')
        for i in range(nu):
            for k in range(nv):
                if i in (0,nu-1) or k in (0,nv-1) or j == 4:
                    f = Vak(q,(u0+u1)/2+(i-(nu-1)/2)*.162+r.uniform(-.008,.008),(k-(nv-1)/2)*.13,.345+.085*j+r.uniform(-.006,.006),r.uniform(-.1,.1))
                    f.block(0,0,0,.14,.11,.075,r.choice(('Turf','Turf','5b4434','6a4f3b')))
    q.block(.31*L,0,.5,.16,.2,.5,'Eik')
    q.tube((.31*L,0,.72),(-.64*L,0,1.12),.05,'Mast',.028,n=7)
    q.tube((.22*L,.02,.83),(-.5*L,.02,1.13),.085,'Tanzeil',.06,n=8)
    for s in (-1,1):
        q.tube((-.43*L,s*.16,.42),(-.43*L,0,1.02),.02,'Eik',n=4)
    zwaard(q,-.02*L,.52*B,.36)
    q.face([(-.54*L,.0,-.1),(-.47*L,.0,-.1),(-.485*L,.0,.56),(-.54*L,.0,.5)],'Eik')
    q.tube((-.5*L,0,.54),(-.4*L,.12,.7),.03,'Eik',n=5)
    mens(q,-.43*L,.2,.4,'3f5a78',.44,'2f3a4c')
    mens(q,.37*L,-.3*B,.4,'b7a27c',.44,'7a2f2b')
    q.tube((.42*L,-.36*B,1.05),(.2*L,-.72*B,-.35),.016,'Mast',n=4)
    vlag_achter(q,-.5*L,hoog(-.5),.6,('d9822b','f4f1ea','24458c'))
    return q


def bootje(q, L, kleur, soort, volk=5):
    """A cruiser, an open sloop with people or a small yacht."""
    B = .37*L if soort != 'jacht' else .3*L
    romp(q,L,B,kleur,(.22,.18,.32),.42,.1,.84,'Eik' if kleur == 'Wit' else 'Wit','Vlonder','Scheepsblauw' if kleur == 'Wit' else 'Scheepsrood')
    if soort == 'kruiser':
        q.block(.1*L,0,.25,.34*L,.66*B,.2,'Wit')
        voet, dak = [(-.09*L,-.31*B),(.17*L,-.29*B),(.17*L,.29*B),(-.09*L,.31*B)], [(-.09*L,-.27*B),(.08*L,-.25*B),(.08*L,.25*B),(-.09*L,.27*B)]
        rings(q,[[(u,v,.35) for u,v in voet],[(u,v,.52) for u,v in dak]],'cool')
        rings(q,[[(1.06*u,1.06*v,.52) for u,v in dak],[(1.06*u,1.06*v,.555) for u,v in dak]],'Wit')
        q.block(-.27*L,0,.2,.12*L,.6*B,.12,lot.choice(('Scheepsblauw','Rood','Creme')))
    elif soort == 'jacht':
        q.block(.02*L,0,.25,.4*L,.52*B,.14,'Wit')
        q.block(.02*L,0,.26,.36*L,.54*B,.05,'cool')
        q.vertical(.1*L,0,.2,2.,.02,'Zink',.012,n=5)
        q.tube((.08*L,0,.56),(-.36*L,0,.56),.055,lot.choice(('Scheepsblauw','Rood','Zeil')),.04,n=6)
        for u,v in ((.49*L,0.),(.08*L,.45*B),(.08*L,-.45*B),(-.49*L,0.)):
            q.tube((.1*L,0,1.96),(u,v,.24),.005,'Rubber',n=3)
    else:
        q.block(0,0,.13,.72*L,.62*B,.06,'Eik')
        q.block(-.05*L,0,.24,.12*L,.2*B,.2,'Wit')
        for u,v,m in ((-.25,.12,'c9503f'),(-.24,-.14,'3f6a8f'),(.14,.13,'e2ad55'),(.16,-.13,'5e7f63'),(.3,.0,'f1e6d2'))[:volk]:
            q.vertical(u*L,v*L,.16,.34,.045,m,.055,n=6)
            q.vertical(u*L,v*L,.35,.42,.032,'d9a27c',.036,n=6)
            q.vertical(u*L,v*L,.4,.45,.042,lot.choice(haar),.026,n=6)


def kano(p, x, d, a, kleur):
    q = Vak(p,x,d,grond(d)+peil,a)
    rings(q,[[(u,v*b,z) for v,z in ((-1.,.07),(-.6,0.),(.6,0.),(1.,.07),(0.,.1))] for u,b in ((-.62,.01),(-.4,.075),(0.,.11),(.4,.075),(.62,.01))],kleur)
    for u in (-.17,.2):
        q.vertical(u,0,.05,.2,.04,'3f6a8f' if u < 0 else 'f1e6d2',.05,n=6)
        q.vertical(u,0,.2,.28,.03,'d9a27c',.034,n=6)
        q.vertical(u,0,.26,.3,.036,lot.choice(haar),.022,n=6)
        q.tube((u+.09,-.28,.1),(u+.07,.28,.28),.009,'Eik',n=4)


def vaar(x, d, a, L, B, kracht=.8):
    """Give a moving ship its wake. Returns the place and the course again."""
    VAART.append((x+.5*L*cos(a),d+.5*L*sin(a),a,L,.46*B,kracht))
    return x, d, a


def waterpodium():
    """A floating jazz quartet below the water gate."""
    p = city_parts()
    x,d,turn = -1.016,-10.062,-.193
    q = Vak(p,x,d,grond(d)+peil,turn)
    romp(q,4.76,1.765,'Scheepsblauw',(.35,.314,.397),.169,.19,.681,'Mosterd','Eik')
    q.block(-.153,0,.314,3.826,1.556,.095,'Scheepsrood')
    q.block(-.153,0,.374,3.88,1.58,.05,'Mast')
    stage = Vak(q,0,0,.4)
    for u in (-1.981,1.677):
        for v in (-.722,.722):
            stage.vertical(u,v,0,1.409,.032,'Gietijzer',n=6)
            lathe(stage,u,v,[(1.38,.032),(1.43,.076),(1.519,.025)],'Festivallicht',7)
        stage.tube((u,-.725,1.347),(u,.725,1.347),.024,'Gietijzer',n=5)
        lamp('Jazz • spots',xyz(*stage.point(u,-.474,1.32)),21.,.29,'ffd6a2',
             xyz(*stage.point(.31*u,0,.35))).visible_glossy = False
    def festoon(t):
        return -1.981+3.658*t,.722,1.35-1.132*t*(1-t)
    for i in range(16):
        stage.tube(festoon(i/16),festoon((i+1)/16),.012,'Gietijzer',n=3)
        x,v,z = festoon((i+.5)/16)
        lathe(stage,x,v,[(z-.107,.012),(z-.058,.046),(z,.018)],'Festivallicht',6)
    for j in range(11):
        lathe(stage,-1.91+.34*j,-.819,[(-.153,.034),(-.099,.052),(-.064,.026)],'Festivallicht',6)
    for u in (-1.7,1.38):
        stage.block(u,-.519,.136,.208,.16,.274,'Teer')
        stage.tube((u,-.59,.125),(u,-.62,.125),.069,'Antraciet',n=8)

    def player(u,v,angle,arms,jacket='Zeil',seated=False):
        f = Vak(stage,u,v,0.,angle)
        h = .272 if seated else .385
        for side,hand in zip((-1,1),arms):
            knee = (.061*side,-.169 if seated else -.043,.179)
            f.tube((.04*side,0,h),knee,.047,'Teer',.038,6)
            f.tube(knee,(.079*side,knee[1],.027),.041,'Teer',.031,6)
            elbow = (.133*side,-.06,h+.086)
            f.tube((.065*side,0,h+.199),elbow,.04,jacket,.027,6)
            f.tube(elbow,hand,.029,jacket,.018,6)
            f.tube(hand,(hand[0],hand[1]-.035,hand[2]),.026,'c67f53',n=6)
        if seated:
            f.vertical(0,0,.01,h-.02,.08,'Eik',n=7)
        lathe(f,0,0,[(h-.04,.08),(h+.183,.104),(h+.23,.055)],jacket,8)
        f.vertical(0,-.018,h+.218,h+.346,.048,'c67f53',.063,8)
        lathe(f,0,0,[(h+.321,.114),(h+.343,.116),(h+.345,.078),(h+.403,.062)],'eabf72',9)
        return f

    # A raised piano lid and a bank of keys, a bass, a trumpet and a small drum kit.
    f = player(-1.41,.15,pi/2,((-.11,-.24,.333),(.105,-.24,.319)),seated=True)
    f.block(0,-.453,.26,.64,.32,.465,'Teer')
    f.block(0,-.271,.305,.56,.18,.033,'Wit')
    for i in range(13):
        f.block(-.252+.042*i,-.301,.331,.018,.08,.019,'Teer')
    f.tube((-.29,-.32,.493),(-.29,-.67,.681),.018,'Goud',n=4)
    f.face([(-.342,-.284,.494),(.342,-.284,.494),(.342,-.704,.7),(-.342,-.704,.7)],'Antraciet')
    f = player(-.553,.255,.13,((.053,-.136,.389),(.104,-.158,.756)),'c34d31')
    lathe(f,.034,-.177,[(.042,.029),(.109,.126),(.211,.138),(.319,.083),
                         (.39,.108),(.463,.069),(.493,.017)],'aa4e25',10,stretch=.55)
    f.tube((.034,-.201,.124),(.154,-.171,.909),.023,'Teer',.016,5)
    f = player(.16,-.203,.31,((-.028,-.19,.618),(.026,-.163,.614)))
    f.tube((0,-.055,.659),(0,-.25,.678),.014,'Goud',n=6)
    f.tube((0,-.25,.678),(0,-.413,.733),.021,'Goud',.092,9)
    f.tube((0,-.412,.733),(0,-.418,.734),.068,'8e511a',n=8)
    f = player(.935,.321,-.25,((-.125,-.26,.32),(.143,-.21,.381)),seated=True)
    f.tube((0,-.452,.188),(0,-.253,.188),.184,'Scheepsrood',n=14)
    f.tube((0,-.466,.188),(0,-.439,.188),.169,'Zeil',n=14)
    for s in (-1,1):
        f.vertical(.268*s,-.278,.01,.436,.012,'Zink',n=5)
        f.vertical(.238*s,-.218,.186,.301,.113,'Scheepsrood',n=10)
        f.vertical(.238*s,-.218,.302,.314,.117,'Zeil',n=10)
        f.vertical(.268*s,-.278,.429,.457,.154,'Goud',.034,n=12)
    p.draw('Jazz • waterpodium',0,0,0)


waterpodium()
p = city_parts()
turfschip(p,*vaar(4.2,-5.4,WA+pi/2+.03,5.2,1.62))
p.draw('Turfschip',0,0,0)
p = city_parts()                          # two barges under sail, the wind comes over the left shoulder
q = Vak(p,*(lambda x,d,a: (x,d,grond(d)+peil,a))(*vaar(-1.6,-43.5,2.36,6.,1.8)))
hoog = romp(q,6.,1.8,'Teer',(.5,.3,.62),.32,.3,.42,'Mosterd')
roef(q,-2.4,-.9,1.08,.26,.38,'Wit','Scheepsgroen',3)
luiken(q,-.6,1.2,1.1,.22,'Scheepsgroen')
tuig(q,6.,1.8,1.1,.24,4.6,-1,1.16,1.1)
zwaard(q,-.1,.94,.4)
q.face([(-3.2,.0,-.1),(-2.82,.0,-.1),(-2.9,.0,.6),(-3.2,.0,.54)],'Eik')
q.tube((-3.,0,.56),(-2.4,.1,.72),.03,'Eik',n=5)
mens(q,-2.62,.3,.42,'3f5a78',.44,'2f3a4c')
mens(q,-.2,-.62,.3,'c9503f',.42)
mens(q,2.1,.3,.4,'e2ad55',.42)
vlag_achter(q,-3.,.48,.7)
q = Vak(p,*(lambda x,d,a: (x,d,grond(d)+peil,a))(*vaar(5.3,-23.4,2.2,4.3,1.5)))
romp(q,4.3,1.5,'Scheepsgroen',(.4,.26,.56),.34,.28,.44,'Mosterd')
roef(q,-.3,.7,.8,.22,.3,'Creme','Eik',2)
tuig(q,4.3,1.5,.8,.2,3.3,-1,1.2)
zwaard(q,-.1,.78,.36)
mens(q,-1.5,.2,.32,'d98a70',.42)
mens(q,-1.,-.3,.3,'f1e6d2',.42)
vlag_achter(q,-2.15,.38,.5)
p.draw('Zeilende tjalken',0,0,0)
p = city_parts()
for oever,s,soort,kleur,keer,look in (
        (rechts,65.4,'tjalk','Scheepsgroen',1,dict(band='Creme',luik='Scheepsrood')), (rechts,57.6,'luxe','Scheepsblauw',-1,dict(vlag=False,band='Wit',luik='Scheepsgrijs')),
        (rechts,49.4,'bol','Teer',1,dict(vlag=False,luik='Creme')), (rechts,42.2,'sleper','Teer',1,dict(band='Rood')), (rechts,35.2,'steil','Scheepsrood',-1,dict(vlag=False,band='Creme')),
        (rechts,26.6,'luxe','Teer',1,dict(vlag=False,luik='Scheepsrood')), (links,51.6,'steil','Scheepsblauw',-1,dict(vlag=False,band='Creme',luik='Scheepsrood')),
        (links,43.6,'tjalk','Teer',1,dict()), (links,35.2,'luxe','Scheepsgroen',-1,dict(vlag=False,band='Wit',luik='Scheepsgrijs')), (links,27.,'bol','Scheepsrood',1,dict(luik='Creme'))):
    aan(p,oever,s,soort,kleur,keer,**look)
p.draw('Oude haven • schepen',0,0,0)
p = city_parts()                          # small boats: along the Haven, behind the bridge and in the lower corners
r = Random(77)
for oever,s,o,L,kleur,soort,keer in (
        (haven,4.6,-.62,2.3,'Wit','kruiser',1), (haven,7.2,-.62,2.1,'Scheepsblauw','sloep',-1), (haven,12.6,-.62,2.5,'Wit','jacht',1), (haven,15.4,-.62,2.3,'Scheepsgroen','sloep',1),
        (haven,18.2,-.62,2.6,'Wit','kruiser',-1), (haven,21.2,-.62,2.4,'Scheepsrood','jacht',1), (haven,24.,-.62,2.3,'Wit','kruiser',1), (haven,27.,-.62,2.4,'Creme','sloep',1),
        (rechts,93.6,-.62,2.4,'Scheepsblauw','kruiser',1), (rechts,96.6,-.62,2.2,'Wit','jacht',-1), (rechts,99.4,-.62,2.4,'Creme','sloep',1), (rechts,102.4,-.62,2.4,'Wit','kruiser',1),
        (rechts,20.6,-.6,2.3,'Scheepsgroen','sloep',1), (rechts,17.6,-.62,2.5,'Wit','kruiser',-1), (rechts,14.6,-.62,2.4,'Scheepsblauw','jacht',1),
        (links,21.4,-.62,2.4,'Wit','kruiser',1), (links,18.4,-.6,2.3,'Scheepsblauw','sloep',-1), (links,15.2,-.62,2.4,'Wit','jacht',1), (links,75.6,-.6,1.9,'Eik','sloep',1)):
    x, d, a = oever.at(s,o)
    bootje(Vak(p,x,d,grond(d)+peil,a+(0. if keer > 0 else pi)),L,kleur,soort,0)
for x,d,a,L,kleur in ((1.2,-29.5,4.5,2.7,'Scheepsblauw'),(-6.6,-13.4,.5,2.3,'Wit')):
    x, d, a = vaar(x,d,a,L,.37*L,1.)
    bootje(Vak(p,x,d,grond(d)+peil,a),L,kleur,'sloep')
for x,d,a,m in ((-3.2,-20.6,1.2,'e07f3f'),(-4.3,-22.,1.35,'c8392c'),(2.3,-62.,1.7,'d9b23c')):
    vaar(x,d,a,1.3,.2,.4)
    kano(p,x,d,a,m)
p.draw('Sloepen en kano’s',0,0,0)


group('17  •  Kades')
def kadetrap(p, oever, s, lang=2.2, b=.66, keer=1):
    """Stone steps along the quay wall, down to a landing just above the water."""
    x, d, a = oever.at(s)
    e, n, k = Vak(p,x,d,grond(d),a), 7, -oever.kant
    for i in range(n):
        h = peil+.12+(i+1)/n*(-peil-.1)
        e.block(keer*(i+.5-n/2)*lang/n,k*(b/2+.03),(h+peil-.4)/2,lang/n,b,h-peil+.4,'Arduin' if i%2 else 'Stoep')
    e.block(keer*(-lang/2-.42),k*(b/2+.03),(peil*2-.28)/2,.84,b,.52,'Arduin')
    for i in (0,n//2,n):
        u, h = keer*(i/n-.5)*lang, peil+.12+i/n*(-peil-.1)
        e.vertical(u,k*(b-.02),h,h+.36,.014,'Gietijzer',n=4)
    e.tube((keer*-.5*lang,k*(b-.02),peil+.46),(keer*.5*lang,k*(b-.02),.36),.016,'Gietijzer',n=5)


def bolder(p, x, d):
    z = grond(d)
    lathe(p,x,d,[(z,.06),(z+.04,.06),(z+.06,.04),(z+.16,.038),(z+.18,.06),(z+.23,.05)],'Gietijzer',7)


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
            q.vertical(s*.23,0,.11,.27,.045,lot.choice(zomer),.055,n=6)
            q.vertical(s*.23,0,.28,.35,.032,'d9a27c',.036,n=6)
            q.vertical(s*.23,0,.33,.38,.042,lot.choice(haar),.026,n=6)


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
    q.vertical(-.03,0,.305,.34,.026,lot.choice(haar),.016,n=6)


def auto(p, x, d, a, kleur=None, z=.02):
    q, kleur = Vak(p,x,d,grond(d)+z,a), kleur or lot.choice(('b23a33','e9e6df','2d3f59','8b9198','3b3d42','e4e2dc','4c6b58','c9ccce'))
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


def boogbrug(name, a, b, w, hoog, bogen, banen, palen, watt=0.):
    """A brick bridge on round arches from a to b. bogen: (middle, half span), banen: strips of the deck, palen: posts along u."""
    p, L = city_parts(), hypot(b[0]-a[0],b[1]-a[1])
    q = Vak(p,(a[0]+b[0])/2,(a[1]+b[1])/2,grond((a[1]+b[1])/2),atan2(b[1]-a[1],b[0]-a[0]))
    voet = peil+.1
    dek = lambda u: .02+hoog*(1-(2*u/L)**2)

    def welf(u, c, r):
        return voet+(dek(c)-.2-voet)*sqrt(max(0.,1-((u-c)/r)**2))
    us = {-L/2,L/2}
    for c,k in bogen:
        us |= {c+k*cos(pi*i/12) for i in range(13)}
        for s in (-1,1):
            e = [(c+s*k,-w/2,-1.3),(c+s*k,w/2,-1.3),(c+s*k,w/2,voet),(c+s*k,-w/2,voet)]
            q.face(e if s < 0 else e[::-1],'Baksteen donker')
        for t in (-1,1):                                                   # the ring of the arch
            for i in range(12):
                p0, p1 = ((c+k*cos(pi*j/12),k*cos(pi*j/12)) for j in (i,i+1))
                h0, h1 = welf(p0[0],c,k), welf(p1[0],c,k)
                f = [(p0[0],t*(w/2+.02),h0),(p0[0]+.1*p0[1]/k,t*(w/2+.02),h0+.13),(p1[0]+.1*p1[1]/k,t*(w/2+.02),h1+.13),(p1[0],t*(w/2+.02),h1)]
                q.face(f if t > 0 else f[::-1],'Natuursteen')
    us = sorted(us)
    for s,t in zip(us,us[1:]):
        boog = next(((c,k) for c,k in bogen if abs((s+t)/2-c) < k),None)
        S, T = (welf(s,*boog),welf(t,*boog)) if boog else (-1.3,-1.3)
        for v0,v1,m in banen:
            q.face([(s,v0,dek(s)),(t,v0,dek(t)),(t,v1,dek(t)),(s,v1,dek(s))],m)
        q.face([(s,-w/2,S),(t,-w/2,T),(t,-w/2,dek(t)),(s,-w/2,dek(s))],'Baksteen')
        q.face([(t,w/2,T),(s,w/2,S),(s,w/2,dek(s)),(t,w/2,dek(t))],'Baksteen')
        if boog:
            q.face([(s,w/2,S),(t,w/2,T),(t,-w/2,T),(s,-w/2,S)],'Baksteen donker')
    n = round(L/.42)
    for s in (-1,1):
        for i in range(n):
            u, t = ((i+k)/n*L-L/2 for k in (0,1))
            v, e = s*(w/2-.05), .3
            q.face([(u,v-.05*s,dek(u)),(t,v-.05*s,dek(t)),(t,v-.05*s,dek(t)+e),(u,v-.05*s,dek(u)+e)][::-s],'Baksteen')
            q.face([(u,v+.05*s,dek(u)),(t,v+.05*s,dek(t)),(t,v+.05*s,dek(t)+e),(u,v+.05*s,dek(u)+e)][::s],'Baksteen')
            q.face([(u,v-.08,dek(u)+e),(t,v-.08,dek(t)+e),(t,v+.08,dek(t)+e),(u,v+.08,dek(u)+e)],'Natuursteen')
        for u in palen:
            q.block(u,s*(w/2-.05),dek(u)+.2,.24,.24,.5,'Natuursteen')
            x, d, z = q.point(u,s*(w/2-.05),dek(u)+.44)
            lantaarn(p,x,d,.72,watt if s < 0 else 0.,z)
    for u,m in ((-.9,'3f6a8f'),(.8,'c9503f'),(2.4,'e2ad55')):              # cyclists on the bridge
        x, d, z = q.point(u,.36 if u > 0 else -.36,dek(u)+.02)
        fiets(p,x,d,q.hoek+(0. if u < 0 else pi),z,rijder=m)
    p.draw(name,0,0,0)
    return q, dek


x, d, a = haven.at(haven.bij(x=10.2),.6)
bx, bd_ = x+10.*sin(a), d-10.*cos(a)
brug, brugdek = boogbrug('Brug over de Haven',(x,d),(bx,bd_),2.1,.78,((0.,1.34),(-3.05,1.16),(3.05,1.16)),((-1.05,-.68,'Stoep'),(-.68,.68,'Klinkers'),(.68,1.05,'Stoep')),(-3.4,0.,3.4),1.2)
SL, SR = links.bij(d=-36.), rechts.bij(d=-8.)      # where the paved quays end
strook(erf,links,0.,SL,.28,1.85,'Kade')
strook(erf,links,0.,SL,1.85,3.7,'Klinkers')
strook(erf,links,0.,SL,3.7,4.75,'Stoep',.03)
strook(erf,links,SL,links.bij(x=-26.),1.1,1.75,'Grind')
strook(erf,rechts,0.,SR,.28,1.85,'Kade')
strook(erf,rechts,0.,SR,3.95,5.1,'Stoep',.03)
strook(erf,rechts,SR,rechts.lengte-8.,.28,1.6,'Kade')
strook(erf,haven,1.2,haven.lengte-6.,.28,1.25,'Kade')
strook(erf,haven,HAVEN0-1.7,haven.lengte-6.,1.25,3.45,'Stoep',.03)
p = city_parts()
for oever,s,keer,lang in ((rechts,61.6,1,2.),(rechts,30.7,-1,1.5),(links,30.9,1,1.7),(haven,2.5,-1,2.2),(rechts,90.6,1,2.2)):
    kadetrap(p,oever,s,lang,keer=keer)
for oever,s0,s1,o in ((links,1.,SL,.17),(rechts,1.,84.,.17),(haven,1.6,34.,.17),(rechts,91.,110.,.17)):
    for s in stappen(s0,s1,2.3):
        bolder(p,*oever.at(s,o)[:2])
for oever,s0,s1,o in ((links,3.,SL-1.,.95),(rechts,3.,82.,.95),(links,SL+2.,links.bij(x=-20.),2.1)):
    for s in stappen(s0,s1,5.2):
        x, d, a = oever.at(s,o)
        bankje(p,x,d,a+(0. if oever.kant > 0 else pi))
p.draw('Kades • trappen en bolders',0,0,0)


group('18  •  Kasteeltuin en park')
crowns = Batch([foliage('Blad '+h,h) for h in
                ('2c472c','3b5e33','527b39','6f9641','93ab4c','4b6f45','7c9f56','a3b765','c3c979','345a3c','587f3f','5d2f33','7c4140','94554a')])
twigs, wood = city_parts(), Random(5038)
linde, wilg, kastanje, berk, beuk = (1,2,3,4), (5,6,7,8), (0,1,10,3), (10,3,4,7), (11,11,12,13)
kern = city_parts()
bloei = Batch([foliage('Bloem '+h,h) for h in ('d8506a','f0b83c','f4ead2','9a62a8','e07f3f','4f7f3f','6f9f4c')])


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


def boom(x, d, h, spread=1., tint=linde, takken=20, n=11, leaf=.8):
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


def struik(x, d, h, tint=linde, n=6):
    """A round shrub down to the ground."""
    z = grond(d)
    span = TreeSpan(x,d,z,crowns,twigs)
    for j in range(n):
        a, w = 2.4*j, .42*h*sqrt(j/n)
        twijg(xyz(x+w*cos(a),d+w*sin(a),z+h*(.62-.36*j/n)),.42*h,.4*h,tint,8,.8)
    span.finish()


def riet(x, d, n, b, h=.55):
    """Reeds in the shallow water."""
    span = TreeSpan(x,d,grond(d),crowns,twigs)
    for _ in range(n):
        X, D, k = x+wood.gauss(0,b), d+wood.gauss(0,.5*b), h*wood.uniform(.6,1.15)
        q, a = xyz(X,D,grond(D)+peil-.05), wood.uniform(0,pi)
        s, tip = xyz(cos(a),sin(a),0)*.017, q+up*k+xyz(wood.uniform(-.2,.04),wood.uniform(-.06,.1),0)*k
        crowns.face([q-s,q+s,tip+s*.2,tip-s*.2],wood.choice((2,3,4,7)))
    span.finish()


def bos():
    global twigs
    twigs.draw('Crown clusters • branches',0,0,0)
    twigs = city_parts()
    crowns.flush('Crown clusters')['breeze'] = .34


def haag(punten, h=.3, b=.2, tint=(5,2,1,3), dicht=85):
    """A clipped hedge: small leaves on a dark core."""
    for (x0,d0),(x1,d1) in zip(punten,punten[1:]):
        L, a = hypot(x1-x0,d1-d0), atan2(d1-d0,x1-x0)
        z = grond((d0+d1)/2)
        Vak(kern,x0,d0,z,a).block(L/2,0,.45*h,L,.84*b,.94*h,'Haag')
        for _ in range(round(L*dicht)):
            t, s = wood.random(), wood.choice((-1,0,0,1))
            w, y = (wood.uniform(-.5,.5)*b, h*wood.uniform(.92,1.06)) if s == 0 else (s*b*.46, h*wood.uniform(.08,.96))
            c = xyz(x0+(x1-x0)*t-sin(a)*w,d0+(d1-d0)*t+cos(a)*w,z+y)
            e = Vector([wood.uniform(-1,1) for _ in range(3)]).normalized()*wood.uniform(.04,.075)
            f = e.orthogonal().normalized()*e.length*.6
            crowns.face([c-e,c-f,c+e,c+f],wood.choice(tint))


def perk(x, d, a, b, n, kleuren, turn=0., z=.03):
    """A bed of flowers."""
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


def lelies(p, x, d, a, b, n, turn=0.):
    """Water lilies, here and there in flower."""
    for i in range(n):
        r_, t = sqrt((i+.5)/n), 2.4*i
        u, v, k, g = a*r_*cos(t)+wood.uniform(-.05,.05), b*r_*sin(t)+wood.uniform(-.05,.05), wood.uniform(.065,.12), wood.uniform(0,2*pi)
        X, D = x+u*cos(turn)-v*sin(turn), d+u*sin(turn)+v*cos(turn)
        z = grond(D)+peil+.036+.012*(i%3)
        p.face([(X+k*cos(g+2*pi*j/8),D+k*sin(g+2*pi*j/8),z) for j in range(8)],wood.choice(('Lelieblad','Lelieblad','6f9a4c')))
        if i%6 == 2:
            lathe(p,X,D,[(z+.01,.02),(z+.06,.055),(z+.075,.03)],wood.choice(('f7f1ec','f7f1ec','e9a7b8')),6)


tuin = lambda u, v: Vak(None,KX,KD,0.,KT).point(u,v)[:2]          # -v in front of the castle, which begins at -5.5
for u0,u1,v0,v1,m in ((-9.,7.2,-7.1,-5.55,'Grind'),(-.55,.55,-15.,-7.1,'Grind'),(-8.4,-.55,-11.35,-10.65,'Grind'),(.55,6.,-11.35,-10.65,'Grind')):
    vs = stappen(v0,v1,1.2)
    vlakte(erf,[tuin(u0,v) for v in vs],[tuin(u1,v) for v in vs],stappen(0.,1.,.25) if u1-u0 > 3. else (0.,1.),m,.014)
for a,b in (((-7.6,-1.),(-10.2,-7.6)),((1.,5.4),(-10.2,-7.6)),((-7.6,-1.),(-14.,-11.8)),((1.,4.4),(-14.,-11.8))):      # box around four lawns
    for u0,u1,v0,v1 in ((a[0],a[1],b[0],b[0]),(a[0],a[1],b[1],b[1]),(a[0],a[0],b[0],b[1]),(a[1],a[1],b[0],b[1])):
        haag([tuin(u0,v0),tuin(u1,v1)],.2,.17,dicht=60)
    u, v, l = sum(a)/2, sum(b)/2, a[1]-a[0]
    perk(*tuin(u,v),.36*l,.3,round(70*l*.5),((0,2),(1,4),(3,2),(0,1))[round(abs(u*3))%4],KT)
bos()
for u,v,h in ((-10.6,-8.4,1.5),(-11.2,-11.8,1.7),(-10.8,-14.6,1.5),(7.,-9.4,1.05),(-14.4,-8.6,2.),(-14.8,-12.6,1.9),(-18.6,-10.4,2.2),(-13.,-5.,1.9),(-16.8,-4.,2.3),(-21.,-6.,2.5)):
    boom(*tuin(u,v),h,1.,linde if h < 1.8 else kastanje)
bos()
for u,v,h in ((-9.6,-1.5,2.9),(-10.4,2.6,3.2),(-12.6,.6,3.),(-15.,4.,3.4),(-19.,1.,3.3),(-24.,3.,3.6),(-13.,7.,3.4)):   # old trees beside the castle
    boom(*tuin(u,v),h,1.,wood.choice((linde,kastanje,beuk)),24,11)
bos()
for x,d,h,t in ((-5.7,2.7,1.5,linde),(-5.4,6.4,1.9,kastanje),(1.3,9.2,1.6,berk),(-4.8,11.6,2.2,linde),(2.4,10.2,1.7,linde),(-6.4,14.6,2.7,kastanje),(-4.2,17.,2.6,linde),(2.9,13.4,1.9,linde),(-1.6,16.8,2.3,berk)):
    boom(x,d,h,1.,t)
bos()
for s in stappen(5.,48.,6.2):             # limes along both quays
    boom(*links.at(s,1.45)[:2],wood.uniform(1.95,2.3),.95,linde,24,12)
bos()
for s in stappen(4.6,80.,6.2):
    boom(*rechts.at(s,1.45)[:2],wood.uniform(1.95,2.3),.95,linde,24,12)
bos()
for x,d,h,t in ((-13.2,-20.6,2.2,linde),(-16.4,-19.4,2.4,kastanje),(-19.8,-20.4,2.3,berk),(-15.,-23.4,2.6,beuk),(-18.4,-24.2,2.6,linde),(-22.4,-22.4,2.7,kastanje),(-12.4,-26.4,2.3,berk),(-24.6,-19.4,2.6,linde),
                (-12.,-30.6,2.5,linde),(-10.6,-34.4,2.2,kastanje)):
    boom(x,d,h,1.,t)
treurwilg(-10.4,-22.6,2.5,.2)
treurwilg(-10.,-28.4,2.3,.2)
bos()
for x,d,h in ((12.6,-17.4,1.8),(13.2,-13.6,1.7),(13.,-9.8,1.6),(16.4,-14.8,2.3),(19.6,-13.6,2.4),(22.6,-14.4,2.5),(24.6,-10.,2.4),(16.4,-9.,1.9),(20.4,-8.2,2.)):
    boom(x,d,h,1.,wood.choice((linde,linde,kastanje)))
for x in (12.6,16.6,20.4,24.2):
    x, d, _ = haven.at(haven.bij(x=x),.9)
    boom(x,d,1.35,.85,linde,16,9)
for s in (96.4,101.,105.6):
    boom(*rechts.at(s,1.3)[:2],1.4,.9,linde,16,9)
bos()
for i,d0 in enumerate((-29.6,-41.,-52.4,-63.4)):          # gardens between the rows: only the crowns show above the roofs
    for x,h in ((16.8+.8*(i%2),2.6),(20.6-.6*(i%2),2.8),(24.2,2.7)):
        boom(x,d0,h+.5,1.,wood.choice((linde,kastanje,berk)),18,10)
bos()
for d0 in (-45.,-56.4,-67.4):
    for x,h in ((-14.6,3.2),(-18.6,3.3),(-22.,3.1)):
        boom(x-.2,d0,h,1.,wood.choice((linde,kastanje,berk)),18,10)
bos()
p = city_parts()
for x,d,a,b,n,t in ((-8.3,-24.6,.55,1.3,46,.2),(-7.9,-30.,.5,1.2,38,.15),(-13.6,-14.,1.6,.45,40,0.),(-21.,-11.,2.2,.5,54,.06),(-9.6,-10.8,1.1,.45,30,.4),(-17.6,-13.6,1.2,.4,26,0.)):
    lelies(p,x,d,a,b,n,t)
for x,d,n,b in ((-9.6,-23.6,60,.22),(-9.1,-26.6,70,.26),(-8.5,-29.6,60,.2),(-8.3,-31.6,50,.2),(-11.4,-15.9,60,.24),(-15.4,-14.6,60,.34),(-20.6,-14.9,70,.4),(-7.9,-6.9,40,.2)):
    riet(x,d,n,b)
bos()
for x,d,h in ((-5.6,-12.2,.5),(-6.4,-11.3,.9),(-4.9,-12.9,.2),(-12.4,-12.6,2.6),(-13.4,-11.9,2.9),(1.4,-15.8,2.2),(.6,-16.6,2.5)):       # swans
    q = Vak(p,x,d,grond(d)+peil,h)
    q.tube((-.1,0,.04),(.08,0,.045),.055,'Wit',.04,n=6)
    q.tube((.08,0,.06),(.12,0,.17),.014,'Wit',n=5)
    q.tube((.12,0,.17),(.165,0,.155),.016,'Mosterd',.008,n=5)
for x,d,h in ((-7.4,-21.6,.4),(-7.1,-22.2,.7),(-7.6,-22.7,.2),(-6.9,-33.2,1.4),(-6.6,-32.6,1.),(3.6,-23.,3.),(3.9,-22.4,2.7),(8.6,-12.4,3.3),(8.2,-12.,3.6),(-2.2,-57.6,1.2),(-1.8,-57.,.9)):       # ducks
    q = Vak(p,x,d,grond(d)+peil,h)
    q.tube((-.07,0,.03),(.05,0,.035),.036,'8d7a63',.028,n=6)
    q.tube((.05,0,.04),(.07,0,.08),.02,'2f5a45',.02,n=5)
    q.tube((.07,0,.08),(.105,0,.074),.012,'Mosterd',.006,n=4)
p.draw('Lelies, zwanen en eenden',0,0,0)
kern.draw('Heggen',0,0,0)
bloei.flush('Terrace flowers')['breeze'] = .3


group('19  •  Mensen en terrassen')
r = Random(404)
wandel = []
p = city_parts()
for s in stappen(HAVEN0-1.,29.,1.5):      # terraces along the Haven
    if abs(haven.at(s,1.9)[0]-10.) > .9:
        x, d, a = haven.at(s+r.uniform(-.1,.1),1.95)
        parasol(p,x,d,.45,.76,doek[int(s/4.4)%6] if int(s/1.5)%2 else 'Zeil')
        tafel(p,x+.06,d-.08,a+r.uniform(-.5,.5),r.choice((1,2,2)))
for oever,s0,o in ((rechts,60.4,3.),(rechts,48.2,3.),(rechts,24.,3.),(links,44.6,2.9),(links,20.8,2.9)):      # and in front of the corner houses
    for i in range(4):
        for k in (0,1):
            x, d, a = oever.at(s0+1.2*i+r.uniform(-.2,.2)+.35*k,o+.95*k+r.uniform(-.12,.12))
            parasol(p,x,d,r.uniform(.4,.48),.78,'Zeil' if (i+k)%2 else doek[int(s0)%6])
            tafel(p,x+.06,d-.08,a+r.uniform(-.5,.5),r.choice((1,2,2)))
for x,d,kleur in ((15.6,-.6,'c8392c'),(17.6,.5,'2f6f8f'),(19.6,1.5,'d9a441'),(21.6,2.3,'3f8f6a'),(13.4,-5.2,'3f8f6a'),(15.4,-4.4,'c8392c'),(17.6,-3.6,'d9a441'),(19.8,-2.6,'2f6f8f'),(22.,-1.8,'c8392c')):
    kraam(p,x,d,.42,kleur)
    wandel += [(x-.5+k,d-.72,grond(d)+.01,n) for k,n in ((.1,1),(.7,2))]
p.draw('Terrassen en markt',0,0,0)
for n,oever,s0,s1,o0,o1 in ((34,links,1.,SL,.45,2.4),(14,links,1.,SL,3.8,4.6),(56,rechts,1.,86.,.45,2.4),(26,rechts,2.,70.,4.1,5.),(30,haven,2.,34.,.45,1.3),(16,haven,HAVEN0,34.,2.8,3.3),(12,links,SL+1.,links.bij(x=-22.),1.2,1.7)):
    for _ in range(n):
        x, d, _a = oever.at(r.uniform(s0,s1),r.uniform(o0,o1))
        wandel.append((x,d,grond(d)+.03,r.choice((1,2,2,3))))
for _ in range(14):
    x, d = tuin(r.uniform(-8.,6.4),r.uniform(-6.9,-6.))
    wandel.append((x,d,grond(d)+.02,r.choice((1,2,2))))
for u,v,n in ((-.2,-8.6,2),(.2,-12.4,3),(-4.,-11.,2),(3.4,-11.,1)):
    x, d = tuin(u,v)
    wandel.append((x,d,grond(d)+.02,n))
for _ in range(16):
    wandel.append((r.uniform(12.2,14.6),r.uniform(-18.,-6.),.02,r.choice((1,2,3))))
strollers('Bredanaars',9,wandel,zomer,.4)
p = city_parts()
for oever,s,o,k in ((rechts,18.,2.5,1),(rechts,27.6,2.7,-1),(rechts,39.,2.5,1),(rechts,44.,2.8,-1),(rechts,56.4,2.5,1),(rechts,68.8,2.6,1),(rechts,74.,2.8,-1),(links,13.,2.6,-1),(links,24.6,2.5,1),(links,39.6,2.7,-1),(links,55.,1.4,1),
                    (haven,3.2,.9,1),(haven,9.4,.95,-1),(haven,14.,.9,1),(haven,20.,.95,-1)):
    x, d, a = oever.at(s,o)
    fiets(p,x,d,a+(0. if k > 0 else pi),grond(d)+.035,rijder=r.choice(zomer))
for oever,s,n in ((rechts,33.6,12),(rechts,55.4,12),(links,29.4,12),(rechts,75.,10),(haven,5.4,8)):          # rows of parked bicycles
    for i in range(n):
        if r.random() < .88:
            x, d, a = oever.at(s+.15*i,3.65 if oever is not haven else .62)
            fiets(p,x,d,a+pi/2+r.uniform(-.1,.1),grond(d)+.035)
for oever,s,o,k in ((rechts,10.4,2.7,1),(rechts,14.6,2.6,-1),(rechts,41.,2.7,1),(rechts,65.6,2.7,-1),(links,16.4,2.5,-1),(links,36.,2.5,1),(rechts,78.4,3.2,1)):
    x, d, a = oever.at(s,o)
    auto(p,x,d,a+(0. if k > 0 else pi),z=.03)
for oever,o,s1 in ((rechts,3.62,74.),(links,3.42,46.)):           # cars along the kerb, tubs with flowers against the houses
    for s in stappen(3.,s1,1.12):
        if r.random() < .5 and all(abs(s-t) > 3.4 for t in ((61.8,49.6,25.4) if oever is rechts else (46.,22.2))):
            x, d, a = oever.at(s,o)
            auto(p,x,d,a+(0. if r.random() < .5 else pi),z=.03)
    for s in stappen(2.6,s1,.83):
        if r.random() < .6:
            pot(p,*oever.at(s,4.95 if oever is rechts else 4.6)[:2],.02,r.uniform(1.1,1.7))
p.draw('Fietsen en auto’s',0,0,0)
for i,(x,d,z,w,m) in enumerate(vlaggen):
    tricolour('Vlag %d'%(i+1),x,d,z,w,m,.3-.14*(i%3))


group('20  •  Licht')
p = city_parts()
for i,s in enumerate(stappen(2.4,SL-1.,4.6)):
    lantaarn(p,*links.at(s,.62)[:2],1.1,1.3 if i%4 != 2 else 0.)
for i,s in enumerate(stappen(2.4,82.,4.6)):
    lantaarn(p,*rechts.at(s,.62)[:2],1.1,1.3 if i%5 != 3 else 0.)
for i,x in enumerate((5.6,8.,12.4,15.4,18.6,21.8,25.)):
    lantaarn(p,*haven.at(haven.bij(x=x),1.35)[:2],1.05,1.4 if i != 5 else 0.)
for u,v in ((-8.,-7.3),(-4.6,-7.3),(-1.,-7.3),(1.,-7.3),(4.6,-7.3),(-.8,-14.4),(.8,-14.4),(-8.2,-11.)):
    lantaarn(p,*tuin(u,v),1.,1.1 if u in (-8.,-1.,4.6,.8) else 0.)
for x,d,k in ((-12.6,-18.,1.1),(-18.,-18.,1.1),(14.4,-2.6,1.2),(18.4,-.8,1.2),(23.,1.,1.2)):
    lantaarn(p,x,d,1.1,k)
p.draw('Lantaarns',0,0,0)
for (x,d,z),k in lichten:
    # The lantern glass shows in the water, not the light source inside it.
    lamp('Breda • licht',xyz(x,d,z),40.*k,.1,'ffc47c').visible_glossy = False
for (x,d,z),(X,D,Z),k in (((-10.4,-13.6,1.9),(-6.2,-6.,1.),190.),((-1.6,-13.4,1.9),(-4.6,-5.4,1.),170.),((2.2,-8.6,1.9),(-1.,.4,.9),130.),((8.4,-4.6,1.9),(3.6,3.,1.2),190.),
                          ((-13.,-9.6,1.1),(-13.,2.2,2.2),150.)):
    lamp('Schijnwerper',xyz(x,d,z),k,.5,'ffe2ba',xyz(X,D,Z)).visible_glossy = False


# The ground and the water come last: the quays and the wakes are known now.
land.draw('Road bed',0,0,0)
erf.draw('Road bed • paden',0,0,0)
zerk.draw('Quay coping',0,0,0)
wand.draw('Kaaimuren',0,0,0)
water_leggen()

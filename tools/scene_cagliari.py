"""Cagliari. The Castello on its limestone hill, seen over the Molentargius lagoon towards the west (bearing about 265 degrees).

From this side the cathedral shows its rear: apse, transept, dome and bell tower, while its white front looks away onto Piazza
Palazzo. Left to right stand Bonaria (250 degrees), the Bastion of Saint Remy (261), the Elephant tower (263), the cathedral (264)
and the tower of San Pancrazio (267), whose open side with the timber floors faces into the Castello. The Castello is drawn about
two and a half times larger than the true angle of view, Bonaria has moved in towards the middle, and Saint Remy is turned a little
towards the viewer. The Devil's Saddle lies far outside the picture, to the south.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tan
from random import Random

import bpy
import numpy as np
from mathutils import Vector

from country_homes import Frame, finish
from hillside import aim_camera, color, far_mesh, foliage, key, lamp, moments, sunrise, sunset

inclina, distanza = radians(11.5), focus
aim_camera(xyz(0.,-distanza*cos(inclina),3.6+distanza*sin(inclina)),11.5,480.)
sc['orbit_target'] = tuple(xyz(0.,8.,3.))

import backdrop as bd  # reads the camera above
from civic import arch, archivolt, lathe, saloon, strollers

lens = bd.Lens()

# --- Materials -------------------------------------------------------------------------------------------------------
for name,tone,shade in (
        ('Intonaco crema','f3e3c0','dcc698'), ('Intonaco rosa','eebfa9','d69c84'), ('Intonaco giallo','f2d596','d9b46e'), ('Intonaco bianco','f7f1e3','e2d7c2'),
        ('Intonaco salmone','e6a988','ca8564'), ('Intonaco ocra','dfb274','bf8d50'), ('Intonaco grigio','dcd6c8','bdb5a4'), ('Intonaco avorio','f4e9d2','dccdab'),
        ('Pietra','d9c7a3','b7a27b'), ('Pietra chiara','ebdfc4','cfbf9d'), ('Lastre','cdbd9f','a99a7c'), ('Cemento','c9c3b6','a59e90'), ('Terrazza','c89a78','a87657'),
        ('Terrazza grigia','bfb8aa','9d9587'), ('Asfalto','8b8580','6f6a66'), ('Legno','9b7450','6d4f34'), ('Legno grigio','a1937e','7b6e5c'),
        ('Corteccia','8a6a52','5f4636'), ('Corteccia palma','9a7f62','6f5842'), ('Mattone','b8674a','8e4a35'), ('Ruggine','a0573a','74402c'), ('Paglia','cfb27a','a38450')):
    surface(name,tone,.84,texture=(shade,(2.2,2.4,2.7),.012))
for name,tone,shade,course in (('Calcare bianco','f4ecda','ddd0b4',.12), ('Bastione','e0cba2','b89f74',.135), ('Bastione chiaro','e8dabb','cab78f',.135)):
    city_bond(surface(name,tone,.84,texture=(shade,(1.6,1.7,2.1),.018)),True,course=course)
for name,tone,shade in (('Coppi','cf7b52','a2513a'), ('Coppi chiari','d9976c','b36f4c'), ('Coppi bruni','b96d4c','8c4a34')):
    city_pantiles(name,tone,shade,rib=.1,course=.055)
for name,tone in (('Bianco','fbf7ec'), ('Verde persiana','4c7159'), ('Bruno persiana','83593d'), ('Grigio persiana','a9a698'), ('Porta','6a4a35'),
                  ('Tenda verde','4d8a68'), ('Tenda rossa','c8604a'), ('Tenda blu','4f7ba3'), ('Tenda gialla','e2b04a'), ('Tenda crema','efe0bf'),
                  ('Fenicottero','f4705f'), ('Fenicottero chiaro','fb9c86'), ('Fenicottero vivo','de2c40'), ('Zampe','d3303c'), ('Penna nera','29262b'), ('Penna bianca','fbf8f0'),
                  ('Zampe rosse','dd5a55'), ('Azzurro','4f8fc0'), ('Blu','2b4f7f'), ('Nero','2b2b2f'), ('Salvia','8aa085'), ('Corda','d8c7a0')):
    mat = surface(name,tone,.6)
    if name.startswith('Fenicottero') or name == 'Penna bianca':
        # Soft bounce off the open water. Keep the black tips and legs dark.
        bs = mat.node_tree.nodes['Principled BSDF']
        bounce = {'Fenicottero':'ffabb1','Fenicottero chiaro':'ffcede','Fenicottero vivo':'ed647d','Penna bianca':'deebff'}
        bs.inputs['Emission Color'].default_value = color(bounce[name])
        for frame,phase in moments:
            key(bs.inputs['Emission Strength'],'default_value',dict(dawn=.01,day=0.,evening=0.,dusk=.025,night=.066)[phase],frame)
surface('Lanterna di ottone','ffcf7e',.32,glow=3.9)
surface('Trattore','257071',.46,.18)
surface('Ferro','474a4c',.45,.45)
surface('Cupola','a9b7a8',.5,.1,('8b9b8e',(1.6,1.6,2.2),.006))
surface('Sale','fdf9f3',.75,texture=('e6dcde',(2.6,2.6,2.6),.02))
surface('Oro','eebb4a',.3,.6)

for family,tones in (
        ('Pino',('2b4a2b','386034','4a753f','608b48','789f53','94b062','b0c273')),
        ('Tamerice',('59684b','6b7a58','7f8e67','95a178','aab187','c3bc9b','d9b8a6')),
        ('Canna',('5a6636','6f7c40','8a914c','a8a357','c4b066','d6c07f','e8d6a4')),
        ('Salicornia',('5d4a34','74523c','8f5943','a9644c','b97a56','a7935a','c4ab74')),
        ('Macchia',('3f5230','4f6539','627845','778a50','8f9d5e','a9ad70','c0bd86')),
        ('Leccio',('2c4328','395433','4a683d','5e7d48','769357','92a96a','b0bf83')),
        ('Palma',('35512f','456638','587b42','6e8f4e','86a35c','a1b56e','bcc583'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


# --- Drawing tools ---------------------------------------------------------------------------------------------------
class Posto(city_parts):
    """Local axes inside a shared mesh: u to the right along a front, v away from the viewer, w up."""
    def __init__(self, dove, x=0., d=0., z=0., giro=0., k=1.):
        super().__init__()
        self.dove, self.at, self.c, self.s, self.k = dove, (x,d,z), cos(giro)*k, sin(giro)*k, k

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.dove.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def disegna(p, nome, liscio=True, soffio=0.):
    """Hand a batch over as one object with smooth shading."""
    if p.vs:
        ob = mesh(nome,[xyz(*v) for v in p.vs],p.fs,[city_material(m) for m in p.slots],liscio,p.ids)
        if soffio:
            ob['breeze'] = soffio


def riquadro(q, u, y, z, w, h, m):
    """A flat panel on the plane y of a front, u its middle and z its foot."""
    q.add([(u-w/2,y,z),(u+w/2,y,z),(u+w/2,y,z+h),(u-w/2,y,z+h)],((0,1,2,3),),m)


def visto(x, d, a):
    """Whether any tab shows the side of a house whose front is turned by a."""
    return max(sin(a)*(o-x) for o in (-3.,11.5))+cos(a)*(186.+d) > 0.


def urta(p, q, aria=.1):
    """Whether two plots (x, d, width, depth, turn) run into each other."""
    def angoli(r):
        x, d, w, l, a = r
        w, l = w/2+aria/2, l/2+aria/2
        return [(x+u*w*cos(a)-v*l*sin(a),d+u*w*sin(a)+v*l*cos(a)) for u in (-1,1) for v in (-1,1)]
    A, B = angoli(p), angoli(q)
    for a in (p[4],p[4]+pi/2,q[4],q[4]+pi/2):
        s, t = ([x*cos(a)+d*sin(a) for x,d in r] for r in (A,B))
        if max(s) <= min(t) or max(t) <= min(s):
            return False
    return True


def morbido(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def curva(punti, passo=.6):
    """Even samples of a smooth line through the points."""
    P, fine = np.array(punti,float), []
    n = len(P)
    for i in range(n-1):
        a, b, c, e = (P[max(0,min(n-1,i+k))] for k in (-1,0,1,2))
        for t in np.arange(0.,1.,.05):
            fine.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3))
    fine = np.array(fine+[P[-1]])
    s = np.concatenate(([0.],np.cumsum(np.hypot(*np.diff(fine,axis=0).T))))
    q = np.linspace(0.,s[-1],max(2,round(s[-1]/passo)+1))
    return np.stack([np.interp(q,s,fine[:,j]) for j in range(P.shape[1])],1)


def distanza_da(linea, X, D):
    """Distance of many points from a line."""
    best = np.full(np.shape(X),1e9)
    for a,b in zip(linea[:-1],linea[1:]):
        v = b-a
        t = np.clip(((X-a[0])*v[0]+(D-a[1])*v[1])/(v@v),0.,1.)
        best = np.minimum(best,np.hypot(X-a[0]-t*v[0],D-a[1]-t*v[1]))
    return best


def maglia(nome, X, D, Z, usa, m, campi={}, liscio=True):
    """A sheet of ground over a grid of points. Cells without any marked corner are left out."""
    n = X.shape[1]
    i, j = np.nonzero(usa[:-1,:-1]|usa[1:,:-1]|usa[1:,1:]|usa[:-1,1:])
    facce = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    presi, indietro = np.unique(facce,return_inverse=True)
    P = np.stack((X.ravel(),D.ravel(),Z.ravel()),1)[presi]
    ob = mesh(nome,[xyz(*p) for p in P.tolist()],indietro.reshape(-1,4).tolist(),m,liscio)
    for campo,valori in campi.items():
        ob.data.attributes.new(campo,'FLOAT','POINT').data.foreach_set('value',np.clip(valori,0.,1.).astype(np.float32).ravel()[presi])
    return ob


def terreno(nome, tono, ombra, strati, grana=(2.2,2.2,2.2), rilievo=.02):
    """Ground that takes further tones from fields of the mesh. Each layer is (field, tone, shade, grain)."""
    m = surface(nome,tono,.92,texture=(ombra,grana,rilievo))
    g = bd._Graph(m)
    fuori = g.bs.inputs['Base Color'].links[0].from_socket
    for campo,a,b,scala in strati:
        n = g.noise(scala,3.5)
        q = g.node('Attribute',attribute_name=campo).outputs['Fac']
        orlo = g.node('MapRange',g.math('ADD',q,g.math('MULTIPLY',g.math('SUBTRACT',n,.5),.9)),.36,.64,0.,1.).outputs[0]
        fuori = g.blend(orlo,fuori,g.blend(g.node('MapRange',n,.34,.66,0.,1.).outputs[0],color(b),color(a)))
    g.set(g.bs.inputs['Base Color'],fuori)
    return m


# --- The lagoon: size of things, dams, islets, banks ------------------------------------------------------------------
def taglia(d):
    """Size of birds, people and plants on the lagoon. They shrink faster than the picture does."""
    return np.exp(-(np.asarray(d)+60.)/42.)


_d = np.linspace(-92.,30.,1221)
_t = np.array([lens.see(0.,d,0.)[1] for d in _d.tolist()])


def riga(top):
    """Depth where the level lagoon appears at a height of the frame."""
    return np.interp(top,_t[::-1],_d[::-1])


ARGINE = curva([(10.,-86.),(7.7,-73.),(5.7,-61.),(4.3,-49.),(3.4,-38.),(3.1,-29.),(2.8,-20.),(1.6,-12.),(.2,-6.),(-.8,-.6)])
ARGINE2 = curva([(-30.,-35.),(-20.,-29.5),(-13.,-21.),(-8.2,-12.),(-5.6,-5.),(-4.9,-.8)])
ARGINE3 = curva([(3.2,-29.6),(8.,-29.6),(14.4,-28.2),(24.,-25.),(38.,-22.5)],1.2)
ARGINE4 = curva([(14.4,-28.2),(13.3,-20.),(11.4,-12.)],1.2)
DIGHE = (ARGINE,1.02,.4,.5), (ARGINE2,.66,.32,.3), (ARGINE3,.36,.24,0.), (ARGINE4,.36,.24,0.)
ISOLE = ((-6.6,-37.,1.9,1.2,.2), (-13.2,-52.,2.6,1.9,.24), (-2.3,-27.,1.2,.7,.12), (-11.8,-15.5,1.9,.8,.18), (17.4,-14.,2.4,.9,.18), (-7.1,-63.,2.2,2.6,.24),
         (-14.5,-75.,6.,6.4,.26), (-21.,-60.,3.6,4.4,.26), (-24.,-40.,3.,3.4,.26), (21.5,-47.,3.,4.2,.24), (19.6,-72.,3.6,5.6,.24), (-2.9,-9.8,1.3,.45,.1), (24.5,-12.,3.,1.2,.2))
PIAZZALE = 7.2,-10.2,4.5,2.35


def salina(X, D):
    """Distance inside the one salt pan, between the main dam and the yard of the saltworks."""
    return np.minimum(np.minimum(X-np.interp(D,ARGINE[:,1],ARGINE[:,0]),np.interp(D,ARGINE4[:,1],ARGINE4[:,0])-X),np.minimum(D-np.interp(X,ARGINE3[:,0],ARGINE3[:,1]),-11.-D))


def laguna(X, D):
    """Height of the dams and islets above the water, and the fields that colour them."""
    K = taglia(D)
    n1, n2 = bd._fractal(X/K*.55,D/K*.55,11,3), bd._fractal(X/K*2.1,D/K*2.1,23,3)
    Z, via = -.45*K, np.zeros(X.shape)
    for linea,largo,alto,passo in DIGHE:
        q = distanza_da(linea,X,D)/K+.12*n1+.05*n2
        Z = np.maximum(Z,K*(alto-(alto+.45)*morbido((q-largo)/.5)))
        if passo:
            via = np.maximum(via,1.-morbido((q-passo)/.14))
    for x,d,a,b,alto in ISOLE:
        e = np.hypot((X-x)/a,(D-d)/b)+.4*n1+.14*n2
        Z = np.maximum(Z,K*(alto-(alto+.45)*morbido((e-.45)/.85)))
    x, d, a, b = PIAZZALE
    q = np.hypot(np.maximum(np.abs(X-x)-a+.8,0.),np.maximum(np.abs(D-d)-b+.8,0.))-.8+.12*n1
    piazza = 1.-morbido(q/.3+.5)
    Z = np.maximum(Z,.13-.3*morbido(q/.32))
    asciutto = np.clip(Z/K,0.,1.)
    sottile = np.minimum(distanza_da(ARGINE3,X,D),distanza_da(ARGINE4,X,D)) < 1.1*K
    crosta = morbido(salina(X,D)/K+1.2)*(1.-morbido((asciutto-.1)/.12))
    campi = dict(Via=np.maximum(via,.9*piazza),Fango=1.-morbido((asciutto-.02)/.13),
                 Sale=np.maximum(crosta,piazza*morbido((.8-np.hypot((X-9.6)/2.2,(D+10.2)/2.)+.5*n1)/.4)),
                 Verde=morbido((.8*n1+n2+.24)/.3)*(1.-via),Rossa=.8*morbido((n2-.1)/.2)*(1.-via)*(asciutto > .1)*np.where(sottile,.3,1.))
    return Z, campi


def quota(x, d):
    """Height of the ground on the lagoon at one point."""
    return float(laguna(np.array([[x]]),np.array([[d]]))[0][0,0])


RX, RD = (-32.,-20.,-14.,-8.,-3.,3.,8.,12.,16.,22.,32.), (-4.6,-3.4,-2.5,-1.6,-1.1,-1.1,-1.8,-3.1,-4.4,-5.8,-7.)


def costa(x):
    """The line that the shore road follows."""
    return np.interp(x,RX,RD)


def riva(x):
    """The far shore of the lagoon."""
    return costa(x)+.26*np.sin(1.1*x+.7)+.15*np.sin(2.7*x+1.9)


MONTE = 16.8,6.6,5.8,4.4,1.6


def terra(x, d):
    """The ground between the lagoon and the Castello, with the pine-clad Monte Urpinu on the right."""
    a, b, r, q, h = MONTE
    return -.3+.48*morbido((d-riva(x)+.55)/1.1)+h*np.exp(-((x-a)/r)**2-((d-b)/q)**2)


# --- The town behind: it starts at the foot of the hill ----------------------------------------------------------------
citta = bd.City('Cagliari',271,near=14.,far=104.,top=.411,level=.15,turn=.24,shrink=.36,cell=(7.2,6.),storey=.35,pitch=.31,street=.46,haze=(.07,.4),sky=.1,start=10.6)
citta.hill(MONTE[0],MONTE[1],MONTE[2],MONTE[4],MONTE[3])
citta.hill(-9.2,23.9,3.2,1.7,2.7)                                                           # Bonaria
citta.hill(23.6,60.,5.6,2.6,7.)                                                             # San Michele


# --- Castello: line of the ramparts, height of the plateau -------------------------------------------------------------
MURA = ((-5.7,14.2), (-4.7,13.1), (-3.5,12.9), (-3.1,13.5), (-2.,13.4), (-1.7,12.3), (2.,12.2), (2.4,13.3), (4.2,13.5), (4.6,12.6), (7.1,12.8), (7.6,14.2), (10.4,15.2), (13.2,16.6), (15.6,18.8))


def ciglio(x):
    """Height of the plateau behind the ramparts."""
    return np.interp(x,(-7.4,-6.5,-5.8,-3.,0.,2.5,4.6,7.1,10.,13.,15.6,18.5),(.1,1.3,2.85,3.25,3.5,3.5,3.65,3.65,3.15,2.4,1.6,.4))


def fronte(x):
    return np.interp(x,[p[0] for p in MURA],[p[1] for p in MURA])


def piede(x):
    """The line at the foot of the hill, where the lower wall stands."""
    return np.interp(x,(-7.4,-2.9,-2.3,-1.,3.,7.5,11.,15.,18.6),(12.8,12.2,10.1,9.9,9.9,10.2,12.2,15.2,18.6))


def terrapieno(x):
    return np.interp(x,(-7.4,-3.1,-2.5,8.4,11.5,14.),(.2,.3,1.05,1.1,.75,.2))


def scarpa(x):
    """Foot of the upper rampart: lower on the bastions, on bare rock between them."""
    return ciglio(x)-np.interp(x,(-7.4,-3.5,-3.1,-2.,-1.7,2.,2.4,4.2,4.6,7.1,7.6,10.6,15.6),(1.9,1.75,.95,.9,1.75,1.75,.75,.8,1.65,1.6,.85,.7,.5))


def colle(x, d):
    """Whether the hill of the Castello stands here."""
    return -6.1 < x < 18.4 and piede(x)-.5 < d < fronte(x)+(12.4 if x < 9. else 12.4-.9*(x-9.))


def castello():
    """Terrace, limestone and plateau in one sheet. The walls hide its steps."""
    xs = np.arange(-5.68,18.7,.115)
    righe = []
    for x in xs.tolist():
        a, b, T, P, F = piede(x), fronte(x), terrapieno(x), ciglio(x), scarpa(x)
        base = float(terra(x,a))
        dietro = b+(9.2 if x < 9. else 9.2-.72*(x-9.))
        nodi = ((a-.9,base-.12,0,0,1), (a-.03,base+.01,0,0,1), (a+.05,T-.03,0,0,1), (a+1.05,T,0,.2,1), (a+1.3,T+.3,.5,.9,0), (b-.4,F-.16,1,.35,0), (b-.02,F+.2,0,.2,0),
                (b+.12,P-.05,0,0,1), (dietro,P-.25,0,0,1), (dietro+1.4,.45*P,.4,.8,0), (dietro+3.1,-.9,0,1,0))
        punti = []
        for (p,q),n in zip(zip(nodi,nodi[1:]),(2,2,5,4,28,3,2,9,3,3)):
            for t in np.linspace(0.,1.,n,endpoint=False):
                punti.append([p[i]+(q[i]-p[i])*t for i in range(5)])
        righe.append(punti+[list(nodi[-1])])
    A = np.array(righe)
    X, D, Z, roccia, verde, piano = np.broadcast_to(xs[:,None],A.shape[:2]), A[...,0], A[...,1], A[...,2], A[...,3], A[...,4]
    crepe = np.abs(bd._fractal(X*1.25+.35*Z,Z*.7+7.,31,3))
    banchi = np.sin(9.*Z+2.2*bd._fractal(X*.6,Z*.8,37,3))
    fine = bd._fractal(X*2.3,Z*2.7,41,2)
    D = D+roccia*(.95*crepe-.42+.09*banchi+.3*fine)
    Z = Z+roccia*.12*bd._fractal(X*2.2,D*2.2,43,3)
    macchia = verde*(.7+1.15*bd._fractal(X*1.2,D*1.4+Z*1.8,47,3))
    m = terreno('Calcare vivo','ecdfc2','bfa67a',(('Crepa','8f7853','ab926a',5.),('Verde','6f8248','96a062',3.2),('Piano','cfbf9f','e0d2b3',2.6)),(3.,3.,6.5),.06)
    bd._fade(m,(9.,.02,24.,.1),.1)
    maglia('Castle hill',X,D,Z,np.ones(X.shape,bool),'Calcare vivo',dict(Verde=macchia,Piano=piano,Crepa=roccia*(.95*morbido((.12-crepe)/.09)+.42*morbido((banchi-.62)/.2)+.5*morbido((-.12-fine)/.12))))
    return X, D, Z, macchia*(roccia > .1)


# --- Water ----------------------------------------------------------------------------------------------------------
def specchio():
    """A still sheet that mirrors a painted sky of its own: the camera looks down, so reflections never meet the real one."""
    m = material('Fjord')
    g = bd._Graph(m)
    for presa in ('Base Color','Normal'):
        for legame in list(g.bs.inputs[presa].links):
            g.nt.links.remove(legame)
    P = g.node('NewGeometry').outputs['Position']
    x = g.node('VectorMath',P,(C,-S,0.),operation='DOT_PRODUCT').outputs['Value']
    d = g.node('VectorMath',P,(S,C,0.),operation='DOT_PRODUCT').outputs['Value']
    def grana(a, b, dettaglio=2.5):
        return g.node('TexNoise',g.node('CombineXYZ',g.math('MULTIPLY',x,a),g.math('MULTIPLY',d,b)).outputs[0],None,1.,dettaglio,.55).outputs[0]
    brezza = g.node('MapRange',grana(.05,.3,3.),.46,.62,0.,1.).outputs[0]                      # calm water between streaks of breeze
    onda = g.nt.nodes['Bump']
    onda.inputs['Distance'].default_value = .02
    for presa,valore in (('Height',grana(1.1,7.5)),('Strength',g.math('MULTIPLY_ADD',brezza,.24,.03))):
        for legame in list(onda.inputs[presa].links):
            g.nt.links.remove(legame)
        g.set(onda.inputs[presa],valore)
    g.nt.links.new(onda.outputs[0],g.bs.inputs['Normal'])
    campo = lambda nome: g.node('Attribute',attribute_name=nome).outputs['Fac']
    tinta = g.blend(g.node('MapRange',grana(.16,.7,4.),.4,.66,0.,.6).outputs[0],color('d3e2e1'),color('bcd2c8'))
    tinta = g.blend(campo('Basso'),tinta,color('b9ab8c'))
    tinta = g.blend(g.math('MULTIPLY',campo('Rosa'),g.node('MapRange',grana(.3,.8,4.),.34,.64,.3,.8).outputs[0]),tinta,color('efa9ac'))
    g.set(g.bs.inputs['Base Color'],tinta)
    g.set(g.bs.inputs['Metallic'],g.math('SUBTRACT',.76,g.math('MULTIPLY',campo('Rosa'),.3)))
    for presa,valore in (('Roughness',.045),('Specular IOR Level',.5)):
        g.bs.inputs[presa].default_value = valore
    # The path of light lies below the setting sun, and at dawn below the rising one.
    raggio = g.math('DIVIDE',g.math('MULTIPLY',x,focus/lens.c),g.math('SUBTRACT',d,lens.d))
    largo = g.math('DIVIDE',g.math('SUBTRACT',raggio,g.daily(dict(night=sunset,dawn=sunrise,day=sunset,evening=sunset,dusk=sunset))),1.35)
    fascia = g.math('EXPONENT',g.math('MULTIPLY',g.math('MULTIPLY',largo,largo),-1.))
    fascia = g.math('MULTIPLY',fascia,g.node('MapRange',d,-76.,-6.,.2,1.).outputs[0])
    g.bs.inputs['Emission Color'].default_value = color('ffc890')
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',g.math('MULTIPLY',fascia,g.node('MapRange',grana(1.5,6.5,2.),.5,.66,0.,1.).outputs[0]),
                                                  g.daily(dict(night=.03,dawn=.9,day=0.,evening=1.9,dusk=.25))))
    bd._fade(m,(26.,0.,66.,.3),.3)
    # The painted sky, for reflections only.
    cielo = surface('Cielo specchiato','ffffff')
    g = bd._Graph(cielo)
    dove = g.node('TexCoord').outputs['Generated']
    fasi = dict(dawn=(('ffd6aa','fbbfa4','dcaec4','a9acdc','8496da'),1.3), day=(('d9eef9','aedaf4','7cc1ec','55a4e3','3b86d4'),1.2), evening=(('f5b58b','d39ea2','9c8dc1','6c82ca','4e71bd'),1.14),
                dusk=(('ff9c74','d97f8c','9a6a9f','5d58a0','3d478f'),.66), night=(('5a598f','414b86','2c3a6e','1b2a5e','111c48'),.44))
    rampa = g.node('ValToRGB',g.node('SeparateXYZ',dove).outputs[2])
    passi = rampa.color_ramp.elements
    passi[0].position, passi[1].position = .3, .86
    for p in (.42,.55,.7):
        passi.new(p)
    for i,passo in enumerate(passi):
        for quando,fase in moments:
            tinte, forza = fasi[fase]
            key(passo,'color',color(tinte[i],forza),quando)
    nubi = g.node('MapRange',g.node('TexNoise',g.node('VectorMath',dove,(9.,1.,30.),operation='MULTIPLY').outputs[0],None,1.,4.,.55).outputs[0],.5,.68,0.,1.).outputs[0]
    velo = g.node('RGB')
    for quando,fase in moments:
        tinta, forza = dict(dawn=('ffd2b8',1.4),day=('ffffff',1.5),evening=('e9b3ac',1.25),dusk=('e98f92',.7),night=('6a6796',.4))[fase]
        key(velo.outputs[0],'default_value',color(tinta,forza),quando)
    luce = g.node('Emission',g.blend(g.math('MULTIPLY',nubi,.5),rampa.outputs[0],velo.outputs[0]),1.)
    g.nt.links.new(luce.outputs[0],g.nt.nodes['Material Output'].inputs['Surface'])
    ob = far_mesh('Sky • specchio',[xyz(u,330.,w) for u,w in ((-360.,0.),(360.,0.),(360.,190.),(-360.,190.))],[(0,1,2,3)],cielo)
    ob.visible_camera, ob.visible_glossy = False, True


def acqua():
    specchio()
    d = riga(np.linspace(1.135,.5655,132))
    largo = np.array([lens.reach(q)+2.5 for q in d.tolist()])
    X = -largo[None,:]+(2.*largo+9.)[None,:]*np.linspace(0.,1.,160)[:,None]                   # the last tab looks farther to the right
    D = np.broadcast_to(d,X.shape)
    K = taglia(D)
    Z, _ = laguna(X,D)
    rosa = morbido(salina(X,D)/(.5*K)+.5)
    basso = np.clip(.75*morbido((Z/K+.42)/.4)+.4*(bd._fractal(X/K*.35,D/K*.6,53,4)-.08),0.,.8)*(1.-rosa)
    maglia('Stagno di Molentargius',X,D,np.zeros(X.shape),np.ones(X.shape,bool),'Fjord',dict(Rosa=rosa,Basso=basso))


def argini():
    terreno('Argine','c2ad7c','a18c5c',(('Verde','7d8a48','a6a35c',2.4),('Rossa','a0644c','bb8d68',3.),('Via','e3cfa6','cdb688',2.),('Fango','6c5f4a','8f7e60',2.2),('Sale','fbf6f0','eadfdd',3.)),(3.,3.,3.),.03)
    us = np.arange(-26.4,28.,.135)
    d = riga(np.arange(1.128,.5735,-.0031))
    X = us[:,None]/np.array([lens.scale(q) for q in d.tolist()])[None,:]
    D = np.broadcast_to(d,X.shape)
    Z, campi = laguna(X,D)
    maglia('Shore',X,D,Z,(Z > -.05*taglia(D))&(D < riva(X)+.4),'Argine',campi)
    return X, D, Z, campi


def sponda():
    """The far bank, the shore road and the ground under the blocks of flats."""
    terreno('Suolo','cbb78e','ab966b',(('Verde','7f9150','a7ab65',2.2),('Bosco','66773f','8e9455',1.8),('Selciato','c4b69c','d8ccb4',1.6),('Via','9a938b','878079',2.)),(2.6,2.6,2.6),.02)
    us = np.arange(-27.,28.,.2)
    t = np.concatenate((np.arange(-1.3,2.4,.17),np.arange(2.4,20.,.4)))
    X = np.broadcast_to(us[:,None],(us.size,t.size))
    D = np.minimum(costa(X)+t[None,:],11.05)
    Z = terra(X,D)
    monte = np.exp(-((X-MONTE[0])/MONTE[2])**2-((D-MONTE[1])/MONTE[3])**2)
    n = bd._fractal(X*.7,D*.9,61,3)
    bosco = morbido((monte-.05+.1*n)/.07)*morbido((D-costa(X)-2.7)/.3)
    giardino = morbido((3.35-np.abs(X+.35))/.5)*morbido((D-costa(X)-2.6)/.3)
    oltre = morbido((D-costa(X)-1.1)/.2)
    via = np.maximum(morbido((.42-np.abs(D-costa(X)-6.05))/.1)*(np.abs(X+.4) > 3.4),morbido((.58-np.abs(X+4.95))/.1)*oltre)
    maglia('Bank',X,D,Z,np.ones(X.shape,bool),'Suolo',dict(Verde=np.maximum((1.-oltre)*(.7+n),giardino*(.62+1.2*n)),Bosco=bosco,Selciato=oltre*(1.-bosco)*(1.-giardino),Via=via*(1.-bosco)))
    f = city_parts()
    xs = np.arange(-27.,28.01,.5)
    for a,b in zip(xs,xs[1:]):
        def bordo(x, o):
            return x, float(costa(x))+o, float(terra(x,costa(x)+o))
        for o0,o1,z,m in ((1.35,2.25,.012,'Asfalto'),(2.25,2.31,.045,'Lastre')):
            f.face([(u,v,w+z) for u,v,w in (bordo(a,o0),bordo(b,o0),bordo(b,o1),bordo(a,o1))],m)
        f.face([(u,v,w+.016) for u,v,w in (bordo(a+.08,1.785),bordo(a+.3,1.785),bordo(a+.3,1.81),bordo(a+.08,1.81))],'Bianco')
    f.draw('Road bed',0,0,0)


# --- Houses ---------------------------------------------------------------------------------------------------------
VETRI, LUCI = ('cool','smoke','cool','cool','curtain','smoke'), ('honey','amber','honey')


def finestra(f, u, y, z, w, h, rng, *, telaio='Bianco', persiana=None, rullo=None, luce=.3, davanzale=True):
    """A window on the plane y: surround and pane with shutters that are open or closed, or a roller blind."""
    riquadro(f,u,y-.007,z-.02,w+.05,h+.045,telaio)
    if persiana and rng.random() < .28:
        riquadro(f,u,y-.014,z,w,h,persiana)
    else:
        riquadro(f,u,y-.014,z,w,h,rng.choice(LUCI if rng.random() < luce else VETRI))
        if persiana:
            for s in (-1,1):
                riquadro(f,u+s*(.77*w+.01),y-.018,z-.005,.48*w,h+.01,persiana)
        elif rullo and (q := rng.choice((0.,0.,.3,.45,.7))):
            riquadro(f,u,y-.02,z+h*(1.-q),w,h*q,rullo)
    if davanzale:
        f.block(u,y-.02,z-.032,w+.09,.036,.02,telaio)


def balcone(f, u, y, z, w, fuori=.17, alto=.16, m='Bianco', ferro=False):
    """Slab and parapet of a balcony. z is its floor."""
    f.block(u,y-fuori/2,z-.016,w,fuori,.032,m)
    if ferro:
        for s in (-1,1):
            f.block(u+s*(w/2-.012),y-fuori/2,z+alto-.008,.012,fuori-.02,.012,'Ferro')
        f.block(u,y-fuori+.014,z+alto-.008,w-.036,.012,.012,'Ferro')
        n = max(3,round(w/.055))
        for i in range(n+1):
            riquadro(f,u+(i/n-.5)*(w-.03),y-fuori+.016,z,.007,alto-.014,'Ferro')
    else:
        f.block(u,y-fuori+.018,z+alto/2,w-.012,.022,alto,m)
        for s in (-1,1):
            f.block(u+s*(w/2-.017),y-fuori/2+.015,z+alto/2,.022,fuori-.032,alto,m)


def tenda(f, u, y, z, w, fuori, cala, m):
    """An awning, seen from above and from the front."""
    f.add([(u-w/2,y-.01,z),(u+w/2,y-.01,z),(u+w/2,y-fuori,z-cala),(u-w/2,y-fuori,z-cala),(u+w/2,y-fuori,z-cala-.035),(u-w/2,y-fuori,z-cala-.035)],((3,2,1,0),(5,4,2,3)),m)


def tetto(q, w, l, z, alza, m, gronda=.07, orlo='Bianco'):
    """A hipped roof of clay tiles with its eaves. The ridge runs along the longer side."""
    if l > w:
        q, w, l = Posto(q,giro=pi/2), l, w
    a, b = w/2+gronda, l/2+gronda
    r = max(.03,a-.92*b)
    q.add([(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z),(-r,0,z+alza),(r,0,z+alza)],((0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)),m)
    q.add([(i*a,j*b,z+k) for k in (-.028,0.) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(3,2,1,0)),orlo)


def edificio(p, x, d, z, giro, w, l, n, rng, *, h=.4, muro='Intonaco crema', bordo='Bianco', copri='piano', persiana='Verde persiana', rullo=None, balconi=0, lunghi=False, ferro=False,
             tende=0., negozi=False, fondo=.7, luce=.3, passo=.42, vano=(.36,.5), fasce=False, attico=False, coppi='Coppi', parapetto=.15, arredi=True):
    """A house or a block of flats, w wide and l deep, of n storeys of h. At giro 0 its front faces the viewer."""
    q, alto = Posto(p,x,d,z,giro), n*h+.07
    a, b = w/2, l/2
    q.add([(i*a,j*b,k) for k in (-fondo,alto) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)),muro)
    colonne = None
    for lato in range(4):
        if not visto(x,d,giro+lato*pi/2):
            continue
        f = Posto(q,giro=lato*pi/2)
        lungo, y = (w,-b) if lato%2 == 0 else (l,-a)
        m = max(1,round(lungo/passo))
        campata = .95*lungo/m
        us = [(i+.5-m/2)*campata for i in range(m)]
        davanti = lato == 0
        if davanti and balconi:
            colonne = set(rng.sample(range(m),min(m,balconi)))
        for j in range(n):
            zz = j*h
            if j == 0 and negozi and davanti:
                stoffa = rng.choice(('Tenda verde','Tenda crema','Tenda rossa','Tenda crema'))
                for u in us:
                    riquadro(f,u,y-.008,zz+.03,.88*campata,.62*h,rng.choice(('honey','smoke','cool','amber','smoke')))
                    if rng.random() < .55:
                        tenda(f,u,y,zz+.78*h,campata*.94,.17,.07,stoffa)
                f.block(0,y-.012,zz+.93*h,lungo+.02,.05,.045,bordo)
                continue
            if lunghi and davanti and j:
                balcone(f,0.,y,zz+.06,lungo*.94,.2,.17,bordo,ferro)
            for i,u in enumerate(us):
                porta = davanti and j and (lunghi or (colonne and i in colonne))
                if porta and not lunghi:
                    balcone(f,u,y,zz+.06,campata*.96,.17,.16,bordo,ferro)
                if porta:
                    finestra(f,u,y,zz+.075,.42*campata+.02,.7*h,rng,persiana=None,rullo=rullo or 'Bianco',luce=luce,davanzale=False)
                    if rng.random() < tende:
                        tenda(f,u,y,zz+.92*h,campata*.94,.21,.11,rng.choice(('Tenda verde','Tenda crema','Tenda gialla','Tenda rossa','Tenda crema')))
                else:
                    finestra(f,u,y,zz+(.8-vano[1])*h,vano[0]*campata+.01,vano[1]*h,rng,persiana=persiana,rullo=rullo,luce=luce)
    if fasce:
        for j in range(1,n):
            q.block(0,0,j*h+.02,w+.024,l+.024,.028,bordo)
    q.block(0,0,alto-.02,w+.07,l+.07,.05,bordo)
    if copri == 'coppi':
        tetto(q,w+.04,l+.04,alto+.012,.2*min(w,l)+.05,coppi)
        q.block(a*rng.choice((-.4,.4)),b*.2,alto+.24,.1,.13,.3,muro)
        return alto
    q.block(0,0,alto+.008,w-.03,l-.03,.012,rng.choice(('Terrazza','Terrazza','Terrazza grigia')))
    t = .05
    for s in (-1,1):
        q.block(0,s*(b-t/2-.006),alto+parapetto/2,w-.012,t,parapetto,muro)
        q.block(s*(a-t/2-.006),0,alto+parapetto/2,t,l-2*t-.012,parapetto,muro)
    if attico:
        edificio(q,.12*w,.14*l,alto,0.,.62*w,.55*l,1,rng,h=h*.92,muro=muro,bordo=bordo,persiana=persiana,rullo=rullo,luce=luce,passo=passo,vano=vano,arredi=False,fondo=0.)
    elif arredi:
        u = a*rng.choice((-.5,.5))
        q.block(u,.3*b,alto+.17,.36*min(w,1.6),.42*l,.34,muro)
        q.block(u,.3*b,alto+.35,.36*min(w,1.6)+.05,.42*l+.05,.03,bordo)
        if rng.random() < .6:
            q.vertical(-u*.8,.2*b,alto+.07,alto+.28,.08,'Bianco',n=8)
        if rng.random() < .7:
            q.vertical(-u*.3,.4*b,alto,alto+.55,.006,'Ferro',n=3)
            for k in range(3):
                q.block(-u*.3,.4*b,alto+.36+.07*k,.2-.04*k,.006,.006,'Ferro')
    return alto


# --- Works of defence and towers --------------------------------------------------------------------------------------
def muraglia(q, punti, base, cima, *, inclinata=.08, m='Bastione', parapetto=.17, spesso=.11, passo=.7):
    """A battered rampart along (x, d) points from left to right: wall, cordon, parapet and coping. The outside faces the viewer."""
    P, N = [Vector(p) for p in punti], []
    for i in range(len(P)):
        ns = []
        for j in (i-1,i):
            if 0 <= j < len(P)-1:
                e = (P[j+1]-P[j]).normalized()
                ns.append(Vector((e.y,-e.x)))
        N.append(ns[0] if len(ns) == 1 else (ns[0]+ns[1])/max(.35,1.+ns[0].dot(ns[1])))
    for p,r,n,o in zip(P,P[1:],N,N[1:]):
        k = max(1,round((r-p).length/passo))
        sezioni = []
        for i in range(k+1):
            c, e = p.lerp(r,i/k), n.lerp(o,i/k)
            z0, z1 = base(c.x), cima(c.x)
            sezioni.append((c,e,z0,z1,c+e*(inclinata*(z1-z0))))
        for (a,na,a0,a1,ga),(b,nb,b0,b1,gb) in zip(sezioni,sezioni[1:]):
            q.face([(ga.x,ga.y,a0-.15),(gb.x,gb.y,b0-.15),(b.x,b.y,b1),(a.x,a.y,a1)],m)
            for o0,o1,h0,h1,mat in ((0.,.035,-.062,-.05,'Pietra chiara'),(.035,.035,-.05,-.005,'Pietra chiara'),(.035,-.004,-.005,.004,'Pietra chiara'),(-.004,-.004,0.,parapetto,m),
                                    (.012,.012,parapetto,parapetto+.03,'Pietra chiara'),(.012,-spesso,parapetto+.03,parapetto+.034,'Pietra chiara'),(-spesso,-spesso,parapetto+.03,-.1,m)):
                pa, pb, qa, qb = a+na*o0, b+nb*o0, a+na*o1, b+nb*o1
                q.face([(pa.x,pa.y,a1+h0),(pb.x,pb.y,b1+h0),(qb.x,qb.y,b1+h1),(qa.x,qa.y,a1+h1)],mat)


def torre_pisana(q, h, w, l, aperto):
    """San Pancrazio and the Elephant tower: three closed walls of white limestone, four timber levels on the open side.
    aperto is the open side, 0 the front and 3 the left."""
    m, t = 'Calcare bianco', .15*w
    fianchi = {3: ((0,w,-l/2,0.,0.),(1,l,-w/2,t,t),(2,w,-l/2,0.,0.)), 0: ((1,l,-w/2,0.,t),(2,w,-l/2,0.,0.),(3,l,-w/2,t,0.))}[aperto]
    for k,lungo,y,da,a in fianchi:
        f = Posto(q,giro=k*pi/2)
        f.block((da-a)/2,y+t/2,h/2-.2,lungo-da-a,t,h+.4,m)
        for i in range(4):                                                                  # corbels that once carried a gallery
            u = ((i+.5)/4-.5)*(lungo-.12)
            f.block(u,y-.035,.795*h,.07*w,.07,.05*h/3.6,'Pietra chiara')
            f.block(u,y-.02,.775*h,.06*w,.04,.05*h/3.6,'Pietra chiara')
        for z in (.33*h,.66*h):
            f.block(0,y-.006,z,lungo+.012,.03,.022,'Pietra chiara')
        for u in (-.2,.2):
            for z in (.2,.45,.72):
                riquadro(f,u*lungo,y-.006,z*h,.035*w,.075*h,'reveal')
    for i,z in enumerate((.2,.4,.6,.8)):
        q.block(0,0,z*h,w-2*t-.01,l-2*t-.01,.03,'Legno')
        g = Posto(q,giro=aperto*pi/2)
        lungo, y = (w,-l/2) if aperto == 0 else (l,-w/2)
        g.block(0,y+.03,z*h,lungo-2*t-.012,.05,.05,'Legno')
        for s in (-.35,0.,.35):
            g.block(s*lungo*.8,y+.02,z*h+.11,.014,.014,.16,'Legno')
        g.block(0,y+.02,z*h+.19,lungo-2*t-.02,.012,.012,'Legno')
        s = 1 if i%2 else -1
        g.tube((s*.22*lungo,y+.1,z*h-.17*h),(-s*.2*lungo,y+.1,z*h),.016,'Legno',n=4)
    q.block(0,0,h-.03,w-.01,l-.01,.05,m)
    for s in (-1,1):
        q.block(0,s*(l/2-.035),h+.071,w,.07,.14,m)
        q.block(s*(w/2-.035),0,h+.071,.07,l-.14,.14,m)
    q.block(.14*w,.1*l,h+.17,.42*w,.42*l,.34,m)
    q.block(.14*w,.1*l,h+.35,.48*w,.48*l,.035,'Pietra chiara')
    riquadro(q,.14*w,.1*l-.21*l-.006,h+.06,.1*w,.18,'reveal')


def cattedrale(q):
    """Santa Maria from behind: apse, choir, transept, the octagonal drum with its dome, the bell tower beyond on the right."""
    m, c = 'Pietra chiara', 'Bianco'
    q.block(0,-.55,.72,1.5,1.5,1.9,'Bastione chiaro')
    q.block(0,-.55,1.69,1.58,1.58,.06,m)
    for z0,z1,r0,r1,mat in ((-.3,1.36,.56,.56,'Bastione chiaro'),(1.36,1.42,.6,.6,m),(1.42,1.68,.62,.05,'Coppi')):
        lathe(q,0,-1.3,[(z0,r0),(z1,r1)],mat,18)
    for a in (-.62,0.,.62):
        f = Posto(q,0,-1.3,0,a)
        arch(f,0,-.566,.5,.17,.56,.085,c)
        arch(f,0,-.572,.53,.12,.48,.06,'smoke')
        for s in (-1,1):
            f.block(s*.17,-.56,.6,.035,.03,1.5,m)
    q.add([(-.79,-1.34,1.72),(.79,-1.34,1.72),(0,-1.34,2.06),(-.79,.3,1.72),(.79,.3,1.72),(0,.3,2.06)],((0,2,5,3),(1,4,5,2)),'Coppi')
    q.add([(-.75,-1.3,1.72),(.75,-1.3,1.72),(0,-1.3,2.03)],((0,1,2),),'Bastione chiaro')
    # Transept and the lower chapels beside the choir.
    q.block(0,.55,.78,3.1,1.1,1.96,'Intonaco avorio')
    q.block(0,.55,1.79,3.18,1.18,.06,m)
    tetto(Posto(q,0,.55),3.1,1.1,1.83,.3,'Coppi')
    for s in (-1,1):
        q.block(s*1.12,-.35,.42,.74,.72,1.24,'Intonaco avorio')
        q.block(s*1.12,-.35,1.06,.8,.78,.05,m)
        tetto(Posto(q,s*1.12,-.35),.74,.72,1.09,.2,'Coppi')
        arch(q,s*1.12,-.717,.35,.16,.42,.08,'smoke')
        for u in (.8,1.12,1.44):
            arch(q,s*u,-.008,1.24,.13,.36,.065,'smoke')
        q.block(s*1.5,-.015,.8,.08,.03,1.9,m)
        q.block(s*.79,-.72,.62,.07,.1,1.7,m)
    # Drum, dome and lantern above the crossing.
    lathe(q,0,.55,[(1.7,.84),(2.05,.84)],'Bastione chiaro',8,pi/8)
    lathe(q,0,.55,[(2.05,.88),(2.1,.88)],m,8,pi/8)
    lathe(q,0,.55,[(2.1,.76),(2.68,.76)],'Intonaco avorio',8,pi/8)
    for i in range(8):
        f, r = Posto(q,0,.55,0,i*pi/4), .76*cos(pi/8)
        arch(f,0,-r-.008,2.2,.24,.4,.12,c)
        arch(f,0,-r-.014,2.22,.17,.35,.085,'smoke')
        Posto(q,0,.55,0,(i+.5)*pi/4).block(0,-.765,2.39,.07,.05,.58,m)
    lathe(q,0,.55,[(2.68,.83),(2.72,.85),(2.76,.85)],m,24)
    cupola = [(2.76+.66*sin(a),.79*cos(a)) for a in (0.,.2,.42,.64,.86,1.08,1.28)]
    lathe(q,0,.55,cupola,'Cupola',24)
    for i in range(8):
        a = i*pi/4+pi/8
        for (z,r),(zz,rr) in zip(cupola,cupola[1:]):
            q.tube((r*1.005*cos(a),.55+r*1.005*sin(a),z),(rr*1.005*cos(a),.55+rr*1.005*sin(a),zz),.022,m,n=4)
    z = cupola[-1][0]
    lathe(q,0,.55,[(z-.03,.22),(z+.03,.22)],m,12)
    lathe(q,0,.55,[(z+.03,.13),(z+.27,.13)],m,8,pi/8)
    for i in range(4):
        arch(Posto(q,0,.55,0,i*pi/2),0,-.13,z+.07,.07,.16,.035,'smoke')
    lathe(q,0,.55,[(z+.27,.17),(z+.3,.17),(z+.36,.12),(z+.42,.03)],'Cupola',12)
    q.vertical(0,.55,z+.4,z+.62,.011,'Oro',n=5)
    q.block(0,.55,z+.55,.1,.014,.018,'Oro')
    q.block(0,2.4,.75,1.5,2.6,1.9,'Intonaco avorio')
    q.add([(-.8,1.1,1.7),(.8,1.1,1.7),(0,1.1,2.04),(-.8,3.7,1.7),(.8,3.7,1.7),(0,3.7,2.04)],((0,2,5,3),(1,4,5,2)),'Coppi')
    # The bell tower on the north side.
    f = Posto(q,1.32,2.3)
    f.block(0,0,1.28,.78,.78,2.96,'Bastione chiaro')
    for z in (.85,1.65,2.42):
        f.block(0,0,z,.83,.83,.04,m)
    for k in range(4):
        g = Posto(f,giro=k*pi/2)
        for u in (-.13,.13):
            arch(g,u,-.397,1.93,.17,.42,.085,'reveal')
            arch(g,u,-.397,1.15,.1,.3,.05,'reveal')
        g.vertical(0,-.4,1.91,2.25,.022,m,n=6)
        for s in (-1,1):
            g.block(s*.36,-.392,1.28,.06,.03,2.94,m)
    f.block(0,0,2.79,.88,.88,.06,m)
    f.block(0,0,2.9,.7,.7,.18,'Bastione chiaro')
    f.block(0,0,3.0,.76,.76,.04,m)
    f.add([(-.36,-.36,3.02),(.36,-.36,3.02),(.36,.36,3.02),(-.36,.36,3.02),(0,0,3.36)],((0,1,4),(1,2,4),(2,3,4),(3,0,4)),'Coppi')
    f.vertical(0,0,3.34,3.56,.01,'Oro',n=5)
    f.block(0,0,3.49,.09,.012,.016,'Oro')


def saint_remy(q):
    """The bastion: stairs up to the big arch between coupled columns, the covered walk beside it, the terrace with its balustrade."""
    m, c, H = 'Calcare bianco', 'Bianco', 2.5
    for s in (-1,1):
        q.block(s*1.72,.75,H/2-.3,1.94,1.5,H+.6,'Bastione chiaro')
        q.block(s*1.72,.75,.95,2.,1.56,.07,c)
        q.block(s*1.72,.75,H,2.02,1.58,.09,c)
        for i in range(4):
            u = s*(1.02+.47*i)
            arch(q,u,-.008,1.12,.3,1.08,.15,c)
            arch(q,u,-.015,1.12,.23,1.02,.115,'smoke' if i%2 else 'honey')
            q.block(u+s*.235,-.02,1.7,.05,.05,1.44,c)
            arch(q,u,-.01,.12,.2,.6,.1,'reveal')
        for i in range(12):
            q.vertical(s*(.82+.165*i),-.02,H+.05,H+.2,.02,c,n=5)
        q.block(s*1.72,-.02,H+.21,1.96,.06,.03,c)
        q.block(s*.53,.55,1.26,.42,1.2,3.12,m)
    q.block(0,.556,2.72,.64,1.196,.2,m)
    archivolt(q,0,-.05,2.3,.32,.32,.07,1.2,c,14)
    for i in range(12):
        a, b = pi*i/12, pi*(i+1)/12
        q.add([(.32*cos(a),-.048,2.3+.32*sin(a)),(.32*cos(b),-.048,2.3+.32*sin(b)),(.32*cos(b),-.048,2.63),(.32*cos(a),-.048,2.63)],((3,2,1,0),),m)
    riquadro(q,0,1.,.8,.64,1.9,'Bastione')
    for s in (-1,1):
        for u in (.42,.66):
            q.vertical(s*u,-.14,.98,2.62,.045,c,.038,n=10)
            q.block(s*u,-.14,.92,.13,.13,.12,c)
            q.block(s*u,-.14,2.66,.12,.12,.09,c)
        q.block(s*.54,-.13,2.76,.46,.2,.1,c)
    q.block(0,.5,2.86,1.66,1.36,.1,c)
    q.block(0,.55,3.12,1.44,1.2,.42,m)
    q.block(0,.55,3.36,1.56,1.32,.07,c)
    riquadro(q,0,-.058,2.98,.9,.28,c)
    for i in range(12):
        q.block(0,-.12-.13*i,.22-.037*i,1.5,.135,1.22-.074*i,'Lastre')
    for s in (-1,1):
        q.add([(s*.75+t,y,z) for t in (-.04,.04) for y,z in ((-1.75,-.2),(-1.75,.14),(-.06,1.02),(-.06,-.2))],((0,3,2,1),(4,5,6,7),(1,2,6,5),(0,1,5,4)),c)


def bonaria(q):
    """The basilica on its hill: portico at the head of the stairs, nave, dome; the small old sanctuary with its squat tower beside it."""
    m, c = 'Calcare bianco', 'Bianco'
    q.block(0,.9,.35,1.02,1.9,1.5,m)
    q.block(0,.9,1.12,1.08,1.96,.05,c)
    q.add([(-.5,0,1.15),(.5,0,1.15),(0,0,1.4),(-.5,1.86,1.15),(.5,1.86,1.15),(0,1.86,1.4)],((0,2,5,3),(1,4,5,2),(0,1,2),(4,3,5)),'Coppi chiari')
    q.block(0,1.15,.35,1.62,.62,1.42,m)
    q.block(0,1.15,1.08,1.68,.68,.05,c)
    tetto(Posto(q,0,1.15),1.62,.62,1.11,.16,'Coppi chiari')
    for s in (-1,1):
        f = Posto(q,giro=s*pi/2)
        for u in (.25,.6,1.65):
            arch(f,s*u,-.517,.5,.13,.42,.065,'smoke')
    # Portico, pediment and the loggia above.
    q.block(0,-.2,-.12,1.16,.42,.36,c)
    for u in (-.48,-.17,.17,.48):
        q.vertical(u,-.32,.06,.78,.045,c,.038,n=8)
    q.block(0,-.2,.83,1.16,.42,.1,c)
    q.add([(-.58,-.41,.88),(.58,-.41,.88),(0,-.41,1.08),(-.58,0,.88),(.58,0,.88),(0,0,1.08)],((0,1,2),(0,2,5,3),(1,4,5,2)),c)
    arch(q,0,-.008,.06,.24,.55,.12,'honey')
    # Drum and dome.
    lathe(q,0,1.15,[(1.2,.42),(1.62,.42)],m,16)
    lathe(q,0,1.15,[(1.62,.47),(1.68,.47)],c,16)
    for i in range(8):
        arch(Posto(q,0,1.15,0,i*pi/4),0,-.424,1.3,.1,.24,.05,'smoke')
    lathe(q,0,1.15,[(1.68+.46*sin(a),.44*cos(a)) for a in (0.,.25,.5,.75,1.,1.25)],'Cupola',18)
    lathe(q,0,1.15,[(2.1,.13),(2.32,.13)],m,8)
    lathe(q,0,1.15,[(2.32,.16),(2.36,.16),(2.5,.02)],'Cupola',10)
    q.vertical(0,1.15,2.48,2.66,.009,'Oro',n=4)
    # The stairs go down the slope in two broad flights.
    for i in range(16):
        q.block(0,-.46-.1*i,-.35-.054*i,1.3,.105,.7,'Lastre')
    for s in (-1,1):
        q.add([(s*.68+t,y,z) for t in (-.035,.035) for y,z in ((-2.05,-1.6),(-2.05,-.77),(-.42,.09),(-.42,-1.6))],((0,3,2,1),(4,5,6,7),(1,2,6,5),(0,1,5,4)),c)
    # The old sanctuary.
    q.block(1.35,1.,-.05,.7,1.3,1.3,'Pietra')
    q.add([(1.,.35,.6),(1.7,.35,.6),(1.35,.35,.8),(1.,1.65,.6),(1.7,1.65,.6),(1.35,1.65,.8)],((0,2,5,3),(1,4,5,2),(0,1,2),(4,3,5)),'Coppi bruni')
    q.block(1.95,1.5,.1,.5,.5,2.,'Bastione')
    q.block(1.95,1.5,1.12,.56,.56,.05,'Pietra chiara')
    for k in range(4):
        arch(Posto(q,1.95,1.5,0,k*pi/2),0,-.257,.72,.12,.26,.06,'reveal')


# --- The saltworks ----------------------------------------------------------------------------------------------------
def idrovora(q):
    """The old pumping house: a plain plastered hall with tall arched windows, a boiler shed and a brick chimney."""
    m, c, W, L, H = 'Intonaco ocra', 'Pietra chiara', 2.9, 1.45, 1.22
    q.block(0,0,H/2-.1,W,L,H+.2,m)
    q.block(0,0,.07,W+.05,L+.05,.14,'Pietra')
    q.block(0,0,H-.02,W+.08,L+.08,.06,c)
    for s in (-1,1):
        for t in (-1,1):
            for i in range(6):
                q.block(s*(W/2-.045),t*(L/2-.045),.22+.17*i,.13 if i%2 else .1,.13 if i%2 else .1,.12,c)
    a, b, z = W/2+.1, L/2+.1, H+.02
    q.add([(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z),(-a,0,z+.46),(a,0,z+.46)],((0,1,5,4),(2,3,4,5)),'Coppi')
    q.add([(-W/2,-L/2,z),(-W/2,L/2,z),(-W/2,0,z+.43),(W/2,-L/2,z),(W/2,L/2,z),(W/2,0,z+.43)],((0,2,1),(3,4,5)),m)
    q.add([(-a,-b,z-.03),(a,-b,z-.03),(a,-b,z-.002),(-a,-b,z-.002)],((0,1,2,3),),c)
    for s in (-1,1):
        q.add([(s*a,-b,z-.03),(s*a,0,z+.43),(s*a,b,z-.03),(s*a,b,z),(s*a,0,z+.46),(s*a,-b,z)],((0,1,4,5),(1,2,3,4)) if s > 0 else ((5,4,1,0),(4,3,2,1)),c)
    q.tube((-a,0,z+.465),(a,0,z+.465),.028,'Coppi bruni',n=6)
    for u in (-1.1,-.55,.55,1.1):
        arch(q,u,-L/2-.008,.3,.3,.7,.15,c)
        arch(q,u,-L/2-.015,.33,.23,.62,.115,'honey' if u in (-.55,1.1) else 'amber' if u == -1.1 else 'smoke')
        for t in (-.04,.04):
            q.block(u+t,-L/2-.02,.6,.012,.008,.54,c)
        for t in (.5,.68,.83):
            q.block(u,-L/2-.02,t,.22,.007,.012,c)
        q.block(u,-L/2-.03,.29,.36,.06,.03,c)
    arch(q,0,-L/2-.008,.02,.46,.9,.23,c)
    arch(q,0,-L/2-.015,.02,.37,.83,.185,'Porta')
    q.block(0,-L/2-.02,.4,.012,.008,.76,'Legno')
    arch(q,0,-L/2-.03,.67,.35,.17,.17,'amber')
    for i in range(1,6):
        a = pi*i/6
        q.tube((0,-L/2-.04,.67),(.172*cos(a),-L/2-.04,.67+.17*sin(a)),.009,'Legno',n=4)
    for u in (-1.3,1.3):
        q.tube((u,-L/2,.98),(u,-.94,1.06),.018,'Ferro',n=6)
        lathe(q,u,-.94,[(1.01,.063),(1.06,.035),(1.09,.014)],'Trattore',8)
        lathe(q,u,-.94,[(.92,.032),(.94,.045),(1.007,.046)],'Lanterna di ottone',8)
    for s in (-1,1):
        f = Posto(q,giro=s*pi/2)
        for u in (-.32,.32):
            arch(f,u,-W/2-.008,.3,.3,.7,.15,c)
            arch(f,u,-W/2-.015,.33,.23,.62,.115,'smoke')
        lathe(f,0,0,[(0,.001),(.001,.001)],c,3)
        f.tube((0,-W/2-.012,H+.16),(0,-W/2+.02,H+.16),.1,c,n=14)
        f.tube((0,-W/2-.02,H+.16),(0,-W/2,H+.16),.07,'smoke',n=14)
    # Boiler shed on the right with its lean-to roof, and the chimney behind it.
    q.block(W/2+.45,.12,.36,.9,1.1,.92,'Intonaco avorio')
    q.add([(W/2+.005,-.5,1.06),(W/2+.98,-.5,.83),(W/2+.98,.74,.83),(W/2+.005,.74,1.06),(W/2+.005,-.5,1.02),(W/2+.98,-.5,.79),(W/2+.98,.74,.79)],((0,1,2,3),(4,5,1,0),(5,6,2,1)),'Coppi bruni')
    q.block(W/2+.45,-.44,.34,.26,.02,.62,'Verde persiana')
    lathe(q,W/2+.5,.95,[(-.1,.2),(.5,.2),(.5,.16),(2.25,.105)],'Mattone',12)
    lathe(q,W/2+.5,.95,[(2.25,.14),(2.33,.14),(2.33,.11),(2.4,.1)],'Mattone',12)
    # Iron pipes run from the front down to the pan.
    for u in (-.86,-.68):
        q.tube((u,-L/2-.03,.16),(u,-L/2-.5,.16),.045,'Ruggine',n=8)
        q.tube((u,-L/2-.5,.16),(u,-L/2-1.02,-.1),.045,'Ruggine',n=8)


def chiusa(q):
    """A small sluice: two stone piers, a timber gate, its rack and handwheel, a plank across."""
    for s in (-1,1):
        q.block(s*.3,0,.1,.14,.4,.7,'Pietra')
        q.block(s*.3,0,.46,.18,.44,.04,'Pietra chiara')
        q.block(s*.3,0,.72,.05,.05,.5,'Legno')
    q.block(0,0,.08,.46,.05,.52,'Legno grigio')
    q.block(0,0,.98,.74,.07,.06,'Legno')
    q.vertical(0,0,.3,1.2,.014,'Ferro',n=6)
    ruota = [(.12*cos(i*pi/6),.12*sin(i*pi/6),1.12) for i in range(13)]
    for a,b in zip(ruota,ruota[1:]):
        q.tube(a,b,.012,'Ruggine',n=4)
    for i in range(2):
        q.tube((-.12*cos(i*pi/2),-.12*sin(i*pi/2),1.12),(.12*cos(i*pi/2),.12*sin(i*pi/2),1.12),.008,'Ruggine',n=4)
    q.block(0,.16,.5,.9,.16,.025,'Legno grigio')


def vagoncino(q, carico=True):
    """A tipper wagon of the salt railway."""
    q.add([(-.2,-.09,.12),(.2,-.09,.12),(.2,.09,.12),(-.2,.09,.12),(-.24,-.16,.32),(.24,-.16,.32),(.24,.16,.32),(-.24,.16,.32)],((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)),'Ruggine')
    if carico:
        q.add([(-.23,-.15,.315),(.23,-.15,.315),(.23,.15,.315),(-.23,.15,.315),(-.08,0,.41),(.08,0,.41)],((0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)),'Sale')
    q.block(0,0,.095,.46,.14,.03,'Ferro')
    for u in (-.14,.14):
        for s in (-1,1):
            q.tube((u,s*.1,.05),(u,s*.075,.05),.05,'Ferro',n=8)


def trattore(q):
    """A narrow-gauge shunter, in profile between the white heaps and their reflections."""
    q.block(0,0,.14,.85,.38,.08,'Ferro')
    q.block(0,0,.205,.91,.41,.05,'Tenda rossa')
    for x in (-.24,.24):
        for s in (-1,1):
            q.tube((x,s*.077,.08),(x,s*.135,.08),.08,'Nero',n=10)
            q.tube((x,s*.134,.08),(x,s*.146,.08),.043,'Tenda rossa',n=8)
    q.block(-.21,0,.33,.35,.36,.21,'Trattore')
    q.block(.18,0,.338,.418,.316,.226,'Trattore')
    for u in (.08,.13,.18,.23,.28):
        riquadro(q,u,-.16,.276,.019,.13,'Nero')
    for x in (-.369,-.052):
        for v in (-.158,.158):
            q.block(x,v,.586,.032,.045,.308,'Trattore')
    q.block(-.21,0,.578,.26,.282,.255,'honey')
    q.block(-.21,0,.734,.45,.444,.045,'Tenda crema')
    lathe(q,.305,.055,[(.443,.023),(.64,.023),(.66,.033)],'Ferro',6)
    q.tube((.36,0,.439),(.4,0,.439),.057,'Ferro',n=8)
    q.tube((.399,0,.439),(.414,0,.439),.046,'Lanterna di ottone',n=8)
    q.block(-.396,0,.29,.035,.145,.065,'Lanterna di ottone')


def mucchio(p, x, d, r, h, seme):
    """A heap of white salt with run-off furrows and a scar where it is dug away."""
    rng = Random(seme)
    n, k = 26, 8
    fasi = [(rng.uniform(0.,6.28),rng.uniform(.6,1.)) for _ in range(5)]
    vs = [(x,d,h*.98+.1)]
    for j in range(1,k+1):
        t = j/k
        for i in range(n):
            a = 2*pi*i/n
            onda = sum(w*sin((c+2)*a+f+2.1*t) for c,(f,w) in enumerate(fasi))/5
            s = r*t**.9*(1.+.13*onda*t)
            vs.append((x+s*cos(a),d+.82*s*sin(a),.1+h*((1.-t)**1.08*.98+.02)*(1.+.07*onda*(1.-t))-(.12 if j == k else 0.)))
    fs = [(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n) for j in range(1,k) for i in range(n)]
    p.add(vs,fs,'Sale')


def barchino(q, m='Verde persiana'):
    """A flat-bottomed boat of the salt workers, its bow towards +u."""
    f = ((-.5,.13,.0,.13),(-.3,.17,-.02,.12),(0.,.18,-.02,.12),(.3,.13,.0,.14),(.52,.02,.07,.19))
    for (u,w,a,b),(v,r,c,e) in zip(f,f[1:]):
        for s in (-1,1):
            lati = [(u,s*w*.8,a),(v,s*r*.8,c),(v,s*r,e),(u,s*w,b)]
            q.face(lati if s < 0 else lati[::-1],m)
            q.face([(x,y*.9,z+.006) for x,y,z in (lati[::-1] if s < 0 else lati)],'Legno')
            q.tube((u,s*w,b),(v,s*r,e),.012,'Bianco',n=4)
        q.face([(u,-w*.74,a+.025),(v,-r*.74,c+.025),(v,r*.74,c+.025),(u,w*.74,a+.025)],'Legno')
    q.face([(-.5,-.104,0.),(-.5,-.13,.13),(-.5,.13,.13),(-.5,.104,0.)],m)
    for u in (-.25,.1):
        q.block(u,0,.09,.07,.3,.015,'Legno')
    q.tube((-.45,.05,.12),(.4,-.06,.16),.01,'Legno',n=4)


# --- Birds ----------------------------------------------------------------------------------------------------------
CORPO = ((-.30,.600,.003),(-.22,.645,.036),(-.13,.690,.070),(-.03,.720,.092),(.07,.725,.088),(.14,.735,.062),(.185,.765,.036))
COLLI = dict(
    erto=((.215,.815,.024),(.215,.875,.019),(.19,.93,.0175),(.17,.985,.017),(.175,1.035,.018),(.205,1.07,.024),(.245,1.075,.026),(.28,1.055,.018),(.305,1.02,.0145),(.31,.985,.010),(.298,.955,.003)),
    esse=((.23,.80,.024),(.255,.85,.019),(.245,.905,.0175),(.215,.95,.017),(.205,.99,.018),(.225,1.025,.024),(.262,1.03,.026),(.295,1.01,.018),(.318,.975,.0145),(.322,.94,.010),(.31,.91,.003)),
    pesca=((.225,.745,.026),(.262,.70,.020),(.285,.62,.0175),(.295,.50,.017),(.29,.36,.017),(.28,.22,.018),(.268,.11,.024),(.24,.055,.026),(.205,.035,.018),(.165,.04,.012),(.135,.07,.004)),
    riposo=((.205,.80,.028),(.20,.84,.024),(.17,.858,.022),(.13,.862,.021),(.08,.855,.022),(.04,.843,.025),(.01,.83,.026),(-.02,.815,.024),(-.04,.80,.02),(-.06,.79,.014),(-.08,.78,.004)))
ZAMPE = dict(
    erto=(((0,.03,.66),(.015,.032,.33),(-.005,.034,-.04)),((.02,-.03,.66),(.05,-.032,.34),(.045,-.034,-.04))),
    esse=(((0,.03,.66),(-.05,.032,.34),(-.13,.034,-.04)),((.03,-.03,.66),(.12,-.032,.37),(.07,-.034,-.04))),
    pesca=(((-.01,.03,.66),(-.02,.032,.33),(-.07,.034,-.04)),((.02,-.03,.66),(.06,-.032,.34),(.075,-.034,-.04))),
    riposo=(((.01,.012,.66),(.02,.01,.33),(.0,.01,-.04)),))
TONI = (dict(sopra='Fenicottero',ala='Fenicottero vivo',sotto='Fenicottero chiaro',collo='Fenicottero chiaro'), dict(sopra='Fenicottero chiaro',ala='Fenicottero vivo',sotto='Fenicottero chiaro',collo='Fenicottero chiaro'),
        dict(sopra='Fenicottero vivo',ala='Fenicottero vivo',sotto='Fenicottero',collo='Fenicottero'), dict(sopra='Penna bianca',ala='Fenicottero',sotto='Penna bianca',collo='Penna bianca'))


def corpo(passi, n, tinta, stretto=.84):
    """A smooth body through (x, z, radius) steps in the plane of flight."""
    P, R = np.array([p[:2] for p in passi]), [p[2] for p in passi]
    T = np.gradient(P,axis=0)
    T /= np.linalg.norm(T,axis=1)[:,None]
    vs = [(x-tz*r*cos(a),stretto*r*sin(a),z+tx*r*cos(a)) for (x,z),(tx,tz),r in zip(P.tolist(),T.tolist(),R) for a in (2*pi*j/n for j in range(n))]
    fs, ms = [], []
    for i in range(len(P)-1):
        for j in range(n):
            k = (j+1)%n
            fs.append((i*n+j,(i+1)*n+j,(i+1)*n+k,i*n+k))
            ms.append(tinta(i,abs((j+.5)/n-.5)))
    return vs, fs, ms


def zampa(punti, r, n, m):
    vs, fs = [], []
    for x,y,z in punti:
        vs += [(x+r*cos(2*pi*j/n),y+r*sin(2*pi*j/n),z) for j in range(n)]
    for i in range(len(punti)-1):
        for j in range(n):
            k = (j+1)%n
            fs.append((i*n+j,(i+1)*n+j,(i+1)*n+k,i*n+k))
    return vs, fs, [m]*len(fs)


def fondi(*pezzi):
    vs, fs, ms = [], [], []
    for v,f,m in pezzi:
        k = len(vs)
        vs += v
        fs += [tuple(k+i for i in q) for q in f]
        ms += m
    return np.array(vs,float), fs, ms


_uccelli = {}


def fenicottero(posa, tono, fine):
    """A flamingo of about one unit in height, looking towards +x. fine 2 is for birds next to the viewer."""
    if (chi := (posa,tono,fine)) not in _uccelli:
        t, n, aperte = TONI[tono], (4,5,9)[fine], posa == 'ali'
        posa = 'erto' if aperte else posa
        collo = [(*p,'collo' if posa == 'riposo' else k) for p,k in zip(COLLI[posa],['collo']*7+['becco']*2+['punta']*2)]
        passi = [(*p,'corpo') for p in CORPO]
        if fine < 2:
            passi = [passi[i] for i in (0,2,3,5,6)]
            collo = [collo[i] for i in ((1,3,5,6,8,10) if fine else (2,5,6,8,10))]
        passi += collo
        def tinta(i, giro):
            tipo = passi[i+1][3]
            if tipo == 'corpo':
                if not aperte and .12 < giro < .28 and passi[i][0] < .05:                                   # the folded wing with its dark edge
                    return 'Penna nera' if passi[i+1][0] < -.1 else t['ala']
                return t['sotto'] if giro <= .13 else t['sopra']
            return dict(collo=t['collo'],becco='Fenicottero vivo',punta='Penna nera')[tipo]
        zampe = [zampa(p,(.022,.016,.0125)[fine],3 if fine < 2 else 5,'Zampe') for p in ZAMPE[posa]]
        if aperte:
            zampe.append(ali_piatte(lambda x, y, s, giu: (.35*x+giu+.12*y*y,s*(.03+.74*y),.79+1.1*x+.34*sin(2.3*y))))
        _uccelli[chi] = fondi(corpo([p[:3] for p in passi],n,tinta),*zampe)
    return _uccelli[chi]


def ali_piatte(punto):
    """Two spread wings: red coverts in front, a row of black flight feathers behind. punto(x, y, side, thickness) bends them."""
    vs, fs, ms = [], [], []
    ys, davanti = (.03,.14,.26,.40,.54,.67), (.10,.118,.115,.095,.06,.012)
    penne = [([(davanti[i],ys[i]),(davanti[i+1],ys[i+1]),(-.045,ys[i+1]),(-.045,ys[i])],'Fenicottero vivo') for i in range(5)]
    for i in range(9):
        y, t = .067+.075*i, (i/8)**2
        x, o = -.165+.06*t, y+.17*t
        penne.append(([(-.045,y-.037),(-.045,y+.037),(x+.012,o+.033),(x-.008,o),(x+.012,o-.033)],'Penna nera'))
    for s in (-1,1):
        for giro,m in penne:
            for giu in (0.,.012):
                k = len(vs)
                vs += [punto(x,y,s,giu) for x,y in giro]
                f = tuple(range(k,k+len(giro)))
                fs.append(f if (s > 0) == (giu == 0.) else f[::-1])
                ms.append(m)
    return vs, fs, ms


def trampoliere(specie, n=5):
    """Black-winged stilts and little egrets."""
    if specie not in _uccelli:
        passi = ((-.36,.655,.003),(-.2,.69,.04),(-.05,.72,.068),(.08,.74,.06),(.16,.79,.034),(.2,.87,.025),(.22,.94,.036),(.265,.955,.028),(.3,.945,.011),(.44,.915,.004))
        nero = specie == 'cavaliere'
        def tinta(i, giro):
            return 'Penna nera' if i > 7 or (nero and i < 3 and giro > .22) else 'Penna bianca'
        m = 'Zampe rosse' if nero else 'Penna nera'
        _uccelli[specie] = fondi(corpo(passi,n,tinta),*(zampa(((x,y,.68),(x+.02,y,.36),(x-.02,y,-.05)),.018,3,m) for x,y in ((0.,.03),(.05,-.03))))
    return _uccelli[specie]


def folaga():
    if 'folaga' not in _uccelli:
        passi = ((-.55,.12,.01),(-.33,.1,.13),(0.,.08,.19),(.28,.12,.14),(.4,.3,.07),(.48,.42,.085),(.6,.42,.05),(.74,.38,.01))
        _uccelli['folaga'] = fondi(corpo(passi,6,lambda i, giro: 'Penna bianca' if i > 5 else 'Penna nera'))
    return _uccelli['folaga']


def in_volo(tono, ali):
    """A flamingo in flight: neck and legs stretched, black flight feathers behind the red coverts."""
    if (chi := ('volo',tono,ali)) not in _uccelli:
        t = TONI[tono]
        passi = ((-.66,.02,.004),(-.3,0.,.013),(-.14,0.,.03),(-.05,0.,.072),(.06,.005,.075),(.16,.01,.036),(.32,0.,.021),(.5,-.015,.020),(.6,-.005,.029),(.66,-.015,.021),(.72,-.045,.012),(.735,-.075,.003))
        nomi = ('Zampe','Zampe',t['sotto'],t['sopra'],t['sopra'],t['collo'],t['collo'],t['collo'],'Fenicottero vivo','Penna nera','Penna nera')
        a, b = ali
        piume = ali_piatte(lambda x, y, s, giu: (x,s*y,min(y,.4)*tan(a)+max(0.,y-.4)*tan(b)-giu))
        _uccelli[chi] = fondi(corpo(passi,6,lambda i, giro: nomi[i]),piume)
    return _uccelli[chi]


def posa(p, modello, x, d, z, k, a):
    """Add a bird to a batch at a point, k times its unit size and heading a."""
    V, fs, ms = modello
    c, s, n = k*cos(a), k*sin(a), len(p.vs)
    p.vs.extend((x+c*u-s*v,d+s*u+c*v,z+k*w) for u,v,w in V.tolist())
    p.fs.extend(tuple(n+i for i in f) for f in fs)
    p.ids.extend(p.slots.setdefault(m,len(p.slots)) for m in ms)


# Flocks: x, depth, half width, half depth, birds. The first three stand beyond the price chart of the phone, the two flocks of VICINI below it.
STORMI = ((-4.5,-7.4,1.3,2.3,11), (-.9,-7.4,1.05,2.3,10), (1.95,-5.,1.2,2.2,8),
          (-8.4,-8.6,1.1,2.2,7), (-14.,-8.4,2.6,1.7,14), (-17.,-14.5,3.2,2.4,12), (18.4,-9.4,3.,1.4,14), (16.6,-19.5,3.,2.2,11), (24.,-17.,3.,2.,7), (8.6,-20.,2.4,3.,7),
          (6.,-25.,1.4,1.8,3), (-3.4,-20.5,2.8,2.6,8), (.9,-30.,1.2,2.6,5), (-11.,-28.5,2.,2.4,7), (-2.4,-37.5,2.,2.6,7), (-8.2,-43.,1.6,2.4,4), (17.,-38.,2.6,3.6,6), (13.5,-58.,2.,2.8,5))
VICINI = (('pesca',0,-4.8,-53.6,.15), ('pesca',1,-3.2,-53.4,3.), ('pesca',2,-1.85,-54.,3.3), ('pesca',0,-3.95,-55.5,.3), ('pesca',0,-2.35,-56.,.05), ('erto',1,-4.45,-57.1,.3), ('esse',0,-3.2,-57.7,2.9),
          ('pesca',0,-1.55,-57.,.2), ('pesca',0,.25,-53.5,.1), ('pesca',1,1.75,-53.2,3.2), ('pesca',0,3.,-54.,2.9), ('ali',0,1.1,-55.9,1.4), ('pesca',0,2.5,-56.2,.2), ('erto',2,-.3,-57.,.3),
          ('pesca',0,.42,-58.1,3.3), ('pesca',1,2.,-58.4,-.15), ('esse',0,3.35,-58.1,3.05), ('ali',0,-1.4,-9.3,1.4))


def uccelli():
    rng, presi = Random(2604), []
    vicini, lontani, altri = city_parts(), city_parts(), city_parts()
    def uno(come, tono, u, v, verso):
        k = float(taglia(v))
        presi.append((u,v,k))
        grande = 1.17*(1.75+.13*min(1.,max(0.,(-44.-v)/14.)))
        posa(vicini if v < -17. else lontani,fenicottero(come,tono,2 if v < -30. else 1),u,v,0.,grande*k*rng.uniform(.92,1.07),verso)
    for uccello in VICINI:
        uno(*uccello)
    for j,(x,d,largo,lungo,n) in enumerate(STORMI):
        verso, fatti = pi*(rng.random() < .5)+rng.gauss(0.,.25), 0
        for _ in range(80*n):
            if fatti == n:
                break
            a, r = rng.uniform(0.,2*pi), sqrt(rng.random())
            u, v = x+largo*r*cos(a), d+lungo*r*sin(a)
            k = float(taglia(v))
            if quota(u,v) > -.07*k or any(hypot(u-p,.62*(v-q)) < .5*(k+s)*.66 for p,q,s in presi):
                continue
            fatti += 1
            uno(rng.choice(('pesca','pesca','pesca','pesca','erto','esse') if j < 3 else ('pesca','pesca','pesca','erto','esse','esse','riposo')),rng.choice((0,0,0,1,1,2)),u,v,verso+rng.gauss(0.,.38)+pi*(rng.random() < .25))
    for specie,taglio,dove in (('cavaliere',.52,((2.9,-46.5,3),(-5.2,-34.6,4),(-1.2,-25.6,4),(2.4,-15.4,4),(4.4,-14.6,5),(-10.4,-14.,3),(12.6,-31.,3))),('garzetta',.62,((-8.9,-59.4,1),(-3.6,-27.6,1),(-7.,-14.,2),(14.6,-15.8,2),(1.9,-33.,1)))):
        for x,d,n in dove:
            for _ in range(n):
                u, v = x+rng.uniform(-.8,.8), d+rng.uniform(-.8,.8)
                k, z = float(taglia(v)), quota(u,v)
                if z < .12*k:
                    posa(altri,trampoliere(specie),u,v,max(0.,z),taglio*1.17*k,rng.uniform(0.,2*pi))
    for x,d,n in ((-9.5,-33.,6),(4.6,-37.5,5),(-6.,-24.,7),(11.,-37.,4),(1.6,-20.,4)):
        for _ in range(n):
            u, v = x+rng.uniform(-1.6,1.6), d+rng.uniform(-1.4,1.4)
            k = float(taglia(v))
            if quota(u,v) < -.2*k:
                posa(altri,folaga(),u,v,-.02*k,.3*k,rng.uniform(-.5,.5)+pi*(rng.random() < .5))
    disegna(vicini,'Fenicotteri')
    disegna(lontani,'Fenicotteri • stormi')
    disegna(altri,'Cavalieri, garzette e folaghe')
    volo = city_parts()
    for u,top,d,k,verso in ((-6.35,.3665,-30.,.56,.05),(-5.6,.3625,-30.5,.56,0.),(-4.85,.359,-31.,.56,.04),(-4.1,.3575,-31.5,.56,-.03),(-3.35,.361,-32.,.56,.02)):
        x, z = lens.at(u,top,d)
        posa(volo,in_volo(rng.choice((0,1)),rng.choice(((.45,.15),(.15,-.35),(-.2,-.5),(.6,.35)))),x,d,z,k/lens.scale(d,z),verso)
    disegna(volo,'Fenicotteri in volo')


# --- Plants ---------------------------------------------------------------------------------------------------------
def pino(x, d, h, rng, nome='Pinus pinea • lungostagno', n=7, z=None, fitto=False):
    """An umbrella pine: a leaning trunk that forks high up under a flat, dense crown."""
    f = Frame('Tronchi',x,d,(float(terra(x,d)) if z is None else z)-.05,rng.uniform(0.,360.))
    r, lean = h*rng.uniform(.42,.52), rng.uniform(.02,.12)*h
    fork = (lean*.5,0.,.56*h)
    f.tube((0.,0.,0.),fork,.036*h**.8,'Corteccia',.026*h**.8,n=6)
    for i in range(4):
        a = 1.57*i+rng.random()
        f.tube(fork,(lean+.52*r*cos(a),.52*r*sin(a),.8*h),.02*h**.8,'Corteccia',.009*h**.8,n=4)
    crown = f.child(lean,0.,0.,name=nome)
    first = len(crown.parts.faces)
    for i in range(n):
        a, q = 2.39996*i+rng.random(), r*.72*sqrt((i+.2)/n)
        s = r*rng.uniform(.4,.52)
        crown.spray(q*cos(a),q*sin(a),h*(.9-.06*(q/r)**2)+rng.uniform(-.02,.02)*h,s,s,s*.42,'Pino %d'%rng.choice((2,3,3,4)),rng,n=6,close=fitto)
    crown.finish_crown(first)


def tondo(x, d, h, rng, famiglia='Leccio', nome='Courtyard trees • Cagliari', n=4, z=None):
    """A round tree with an open crown: holm oak, ficus, or a bushy tamarisk when the family says so."""
    f = Frame('Tronchi',x,d,(float(terra(x,d)) if z is None else z)-.04,rng.uniform(0.,360.))
    basso = famiglia == 'Tamerice'
    for i in range(3 if basso else 1):
        a = 2.1*i+rng.random()
        f.tube((0.,0.,0.),(.16*h*cos(a)*basso,.16*h*sin(a)*basso,.5*h),.032*h,'Corteccia',.018*h,n=5)
    crown = f.child(name=nome)
    first = len(crown.parts.faces)
    for i in range(n):
        a, q = 2.39996*i+rng.random(), (.27 if basso else .2)*h*sqrt((i+.15)/n)
        r = h*rng.uniform(.25,.33)
        crown.spray(q*cos(a),q*sin(a),h*((.44 if basso else .58)+.26*rng.random()),r*(1.1 if basso else 1.),r,r*(.8 if basso else .86),'%s %d'%(famiglia,rng.choice((2,3,3,4))),rng,n=6)
    crown.finish_crown(first)


def palma(x, d, h, rng, nome='Promenade leaves • palme', z=None, n=14):
    """A fan of arching fronds on a slim trunk."""
    f = Frame('Tronchi',x,d,(float(terra(x,d)) if z is None else z)-.04,rng.uniform(0.,360.))
    lean = rng.uniform(-.05,.05)*h
    f.tube((0.,0.,0.),(.4*lean,0.,.4*h),.042*h,'Corteccia palma',.033*h,n=7)
    f.tube((.4*lean,0.,.4*h),(lean,0.,.76*h),.033*h,'Corteccia palma',.031*h,n=7)
    f.lump(lean,0.,.775*h,.055*h,.055*h,.06*h,'Corteccia palma',n=6)
    crown = f.child(lean,0.,.79*h,name=nome)
    first = len(crown.parts.faces)
    for i in range(n):
        a, alza, lungo = 2.39996*i, 1.2-1.75*i/n+rng.uniform(-.1,.1), h*rng.uniform(.33,.41)
        r = z0 = 0.
        costola = []
        for j in range(5):
            costola.append((r,z0,(.12,.75,1.,.7,.05)[j]*.15*lungo))
            r += .25*lungo*cos(alza)
            z0 += .25*lungo*sin(alza)
            alza -= .42
        tono = 'Palma %d'%min(5,max(0,round(3.6-3.2*i/n+rng.uniform(-.7,.7))))
        ca, sa = cos(a), sin(a)
        for s in (-1,1):
            orlo = [(ca*(q+.35*w)-s*sa*w,sa*(q+.35*w)+s*ca*w,t-.55*w) for q,t,w in costola]
            for (q,t,_),(q1,t1,_),o,o1 in zip(costola,costola[1:],orlo,orlo[1:]):
                giro = [(ca*q,sa*q,t),(ca*q1,sa*q1,t1),o1,o]
                crown.face(giro if s > 0 else giro[::-1],tono)
    crown.finish_crown(first)


def canne(p, x, d, z, h, largo, n, rng):
    """A clump of common reed, its plumes bent by the same wind."""
    for _ in range(n):
        a, r = rng.uniform(0.,2*pi), largo*sqrt(rng.random())
        u, v, alto, w = x+r*cos(a), d+.8*r*sin(a), h*rng.uniform(.62,1.08), .0105*h
        cima = u+alto*rng.uniform(.06,.2), v+alto*rng.uniform(-.06,.06), z+alto
        tono = rng.choice((0,1,1,2,2,3))
        p.face([(u-w,v,z-.05*h),(u+w,v,z-.05*h),(cima[0]+.3*w,cima[1],cima[2]),(cima[0]-.3*w,cima[1],cima[2])],'Canna %d'%tono)
        for _ in range(3):
            t, giro, lungo = rng.uniform(.22,.8), rng.uniform(0.,2*pi), alto*rng.uniform(.22,.4)
            b = [q+(c-q)*t for q,c in zip((u,v,z),cima)]
            ux, uy, alza = cos(giro), sin(giro), rng.uniform(.1,.75)*lungo
            p.face([(b[0],b[1],b[2]-1.3*w),(b[0]+.55*lungo*ux,b[1]+.55*lungo*uy,b[2]+alza),(b[0]+lungo*ux,b[1]+lungo*uy,b[2]+.8*alza),(b[0]+.5*lungo*ux,b[1]+.5*lungo*uy,b[2]+alza+1.8*w)],'Canna %d'%min(6,tono+rng.choice((0,1,1))))
        if rng.random() < .66:
            t = rng.choice((4,5,5,6))
            for k in range(6 if h > 1.2 else 3):
                l, giu = h*rng.uniform(.09,.17), rng.uniform(-.35,.8)
                b = Vector((cima[0]-.012*h*k,cima[1],cima[2]-(.012+.02*k)*h))
                q = b+Vector((.8*l,rng.uniform(-.45,.45)*l,giu*l-.03*h))
                m, s = (b+q)/2, Vector((-.3*giu,.1,.95))*(.0085*h)
                p.face([b,m-s,q,m+s],'Canna %d'%min(6,t+(k%3 == 0)))


def cuscini(p, X, D, Z, dove, n, h, famiglia, rng, foglie=9):
    """Tufts of low plants where a field of the ground allows them."""
    i, j = np.nonzero(dove)
    for k in rng.sample(range(i.size),min(n,i.size)):
        x, d, z = X[i[k],j[k]], D[i[k],j[k]], Z[i[k],j[k]]
        alto = h*float(taglia(d))*rng.uniform(.6,1.25)
        for _ in range(foglie):
            a, r = rng.uniform(0.,2*pi), alto*rng.uniform(.1,.9)
            u, v, w = x+.5*r*cos(a), d+.5*r*sin(a), .11*alto
            p.face([(u-w,v,z-.1*alto),(u+w,v,z-.1*alto),(u+.8*r*cos(a)+.4*w,v+.8*r*sin(a),z+alto*rng.uniform(.6,1.)),(u+.8*r*cos(a)-.4*w,v+.8*r*sin(a),z+alto*rng.uniform(.45,.8))],'%s %d'%(famiglia,rng.choice((1,2,3,3,4,5,6))))


def tamerice(x, d, h, rng, z, rami=17, nome='Crown clusters • tamerici'):
    """A tamarisk: crooked stems and a cloud of thin arching plumes, some still tipped with pale pink flowers."""
    f = Frame('Tronchi',x,d,z-.04*h,rng.uniform(0.,360.))
    crown = f.child(name=nome)
    first, cime = len(crown.parts.faces), []
    for i in range(4):
        a = 1.7*i+rng.random()
        ginocchio = Vector((.08*h*cos(a),.08*h*sin(a),.26*h))
        cima = Vector((rng.uniform(.14,.26)*h*cos(a+.5),rng.uniform(.14,.26)*h*sin(a+.5),rng.uniform(.56,.72)*h))
        f.tube((0.,0.,0.),ginocchio,.026*h,'Corteccia',.02*h,n=5)
        f.tube(ginocchio,cima,.02*h,'Corteccia',.008*h,n=4)
        cime.append((ginocchio.lerp(cima,.45),cima))
    for i in range(rami):
        sotto, sopra = cime[i%4]
        p = sotto.lerp(sopra,rng.random()**.6)
        a, alza = 2.39996*i+rng.uniform(-.4,.4), rng.uniform(.15,1.25)
        passo, giu = h*rng.uniform(.034,.052), rng.uniform(.13,.26)
        fiore, chiaro = rng.random() < .3, rng.uniform(-.6,.6)
        for j in range(9):
            q = p+Vector((cos(a)*cos(alza),sin(a)*cos(alza),sin(alza)))*passo
            alza -= giu
            s, w = (-1 if j%2 else 1), h*(.05 if j < 6 else .034)
            fianco = Vector((-sin(a)*s,cos(a)*s,.3))
            crown.face([p,p+(q-p)*.4+fianco*w,q+fianco*(1.7*w)-Vector((0.,0.,.5*w)),q],'Tamerice %d'%(6 if fiore and j > 5 else max(0,min(5,round(6.2*q.z/h-2.1+.12*j+chiaro)))))
            p = q
    crown.finish_crown(first)


ABITI = (('Tenda blu','Blu'),('Tenda rossa','Bruno persiana'),('Bianco','Grigio persiana'),('Tenda gialla','Blu'),('Salvia','Bruno persiana'),('Azzurro','Bianco'),('Tenda crema','Nero'),('Intonaco rosa','Blu'))


def persona(p, x, d, z, h, a, rng, *, fa='cammina', cappello=None):
    """Somebody on the dam, looking towards +x turned by a: walking, standing, or riding a bicycle."""
    maglietta, calzoni = rng.choice(ABITI)
    pelle, capelli = rng.choice(('d9a583','c98f6c','b57c5a','e3b391')), rng.choice(('49342a','322a23','8b6a45','b9b2a8'))
    bici, pezzi = fa == 'pedala', []
    alto, avanti = (.12,.1) if bici else (0.,0.)
    for s in (-1,1):
        passo = {'cammina':.09*s,'sta':0.,'pedala':.05*s}[fa]
        anca, ginocchio = (0.,.05*s,.47+alto), (.035+.5*passo+(.09 if bici else 0.),.052*s,.26+alto*(1.+.4*s))
        caviglia = (passo-.012+(.03 if bici else 0.),.05*s,.045+alto*(.55+.45*s))
        for u,v,r,q,m in ((anca,ginocchio,.056,.04,calzoni),(ginocchio,caviglia,.04,.026,calzoni),(caviglia,(caviglia[0]+.075,caviglia[1],caviglia[2]-.025),.027,.02,'Bruno persiana')):
            vs, fs, ms = zampa((u,v),r,6,m)
            vs[6:] = [tuple(c+(w-c)*q/r for w,c in zip(k,v)) for k in vs[6:]]
            pezzi.append((vs,fs,ms))
        spalla, gomito = (avanti,.105*s,.785+.6*alto), (avanti-.02+.1*bici-.35*passo,.135*s,.63+.7*alto)
        mano = (avanti+.045+.16*bici-.6*passo,.115*s,.50+1.1*alto) if fa != 'sta' else (.12,.06*s,.7)
        for u,v,r,q,m in ((spalla,gomito,.03,.025,maglietta),(gomito,mano,.022,.018,pelle)):
            vs, fs, ms = zampa((u,v),r,5,m)
            vs[5:] = [tuple(c+(w-c)*q/r for w,c in zip(k,v)) for k in vs[5:]]
            pezzi.append((vs,fs,ms))
    busto = [(0.,.43+alto,.05),(0.,.47+alto,.074),(.25*avanti,.56+.9*alto,.066),(.7*avanti,.69+.7*alto,.077),(avanti,.785+.6*alto,.07),(avanti,.82+.6*alto,.03)]
    pezzi.append(corpo(busto,8,lambda i, giro: calzoni if i == 0 else maglietta,1.45))
    q, w = avanti*1.15, .6*alto
    pezzi.append(corpo([(q,.81+w,.026),(q,.85+w,.027),(q+.006,.87+w,.043),(q+.01,.905+w,.054),(q+.004,.945+w,.05),(q-.004,.975+w,.03),(q-.006,.985+w,.004)],8,lambda i, giro: capelli if i > 3 or (i > 1 and giro > .27) else pelle,.9))
    if cappello:
        pezzi.append(corpo([(q,.925+w,.09),(q,.935+w,.092),(q,.945+w,.056),(q,.985+w,.05),(q,.995+w,.004)],10,lambda i, giro: cappello,1.))
    if rng.random() < .4 and not bici:
        pezzi.append(corpo([(-.11,.55,.01),(-.115,.565,.05),(-.115,.72,.052),(-.1,.755,.01)],6,lambda i, giro: 'Bruno persiana',1.5))
    if bici:
        for u in (-.27,.29):
            cerchio = [(u+.165*cos(i*pi/7),0.,.17+.165*sin(i*pi/7)) for i in range(15)]
            for k in range(14):
                pezzi.append(zampa((cerchio[k],cerchio[k+1]),.011,3,'Nero'))
        for u,v in (((-.27,0.,.17),(-.06,0.,.42)),((-.06,0.,.42),(.2,0.,.44)),((.2,0.,.5),(.29,0.,.17)),((.02,0.,.17),(-.06,0.,.52)),((.02,0.,.17),(.2,0.,.44)),((-.27,0.,.17),(.02,0.,.17))):
            pezzi.append(zampa((u,(v[0]+1e-4,v[1],v[2])),.011,4,'Tenda rossa'))
        pezzi.append(zampa(((.21,-.1,.56),(.21,.1,.561)),.012,4,'Nero'))
    posa(p,fondi(*pezzi),x,d,z,h,a)


# --- The lagoon -----------------------------------------------------------------------------------------------------
group('08  •  Stagno di Molentargius')
acqua()
piana = argini()


def vegetazione_dello_stagno(rng):
    X, D, Z, campi = piana
    K, libero = taglia(D), (campi['Via'] < .25)&(campi['Sale'] < .4)&(D < riva(X)-.2)
    cannuccia, erbe = city_parts(), city_parts()
    asciutto = libero&(Z > .05*K)
    cuscini(erbe,X,D,Z,asciutto&(campi['Rossa'] > .45),330,.2,'Salicornia',rng)
    cuscini(erbe,X,D,Z,asciutto&(campi['Verde'] > .5),330,.24,'Macchia',rng)
    # Reed beds: in the corner next to the viewer, on the islets, and in clumps at the edges of the dams.
    for x,d,a,b,alto in ISOLE:
        k = float(taglia(d))
        for _ in range(26 if d < -58. else 13 if d < -30. else 9):
            g, r = rng.uniform(0.,2*pi), sqrt(rng.random())
            u, v = x+.8*a*r*cos(g), d+.8*b*r*sin(g)
            q = float(taglia(v))
            canne(cannuccia,u,v,max(quota(u,v),-.1*q),2.*q*rng.uniform(.8,1.15),.34*q,11 if d < -58. else 8,rng)
    for linea,n in ((ARGINE,22),(ARGINE2,16),(ARGINE3,9),(ARGINE4,8)):
        for _ in range(n):
            i = rng.randrange(6,len(linea)-6)
            t = linea[i+1]-linea[i-1]
            t /= np.hypot(*t)
            k = float(taglia(linea[i][1]))
            lato = rng.choice((-1,1))*(1.28 if linea is ARGINE else .8 if linea is ARGINE2 else .5)*k
            u, v = linea[i][0]-lato*t[1], linea[i][1]+lato*t[0]
            canne(cannuccia,u,v,max(quota(u,v),-.08*k),1.5*k*rng.uniform(.7,1.15),.36*k,9,rng)
    for _ in range(95):
        u = rng.uniform(-23.,25.)
        if min(abs(u+4.9),abs(u+.8)) > .5:
            canne(cannuccia,u,float(riva(u))-rng.uniform(.25,.75),-.05,rng.uniform(.36,.62),.26,9,rng)
    disegna(cannuccia,'Crown clusters • canneto',False,.36)
    disegna(erbe,'Crown clusters • salicornia',False,.2)


vegetazione_dello_stagno(Random(11))
uccelli()

group('09  •  Saline e argini')


def saline(rng):
    p = city_parts()
    x, d = 5.05, -9.9
    idrovora(Posto(p,x,d,quota(x,d)-.02,.16))
    chiusa(Posto(p,3.15,-12.1,.02,.2,.9))
    p.draw('Idrovora delle saline',0,0,0)
    p = city_parts()
    for x,d,r,h,seme in ((8.25,-9.5,.95,.92,1),(9.9,-10.6,1.15,1.12,2),(10.6,-8.7,.8,.66,3),(8.62,-11.04,.5,.36,4)):
        mucchio(p,x,d,r,h,seme)
    disegna(p,'Mucchi di sale')
    p = city_parts()
    z = quota(7.,-12.)+.012
    for s in (-1,1):                                                                        # the salt railway along the front of the yard
        p.tube((6.3,-11.92+s*.075,z+.02),(11.2,-11.92+s*.075,z+.02),.012,'Ruggine',n=4)
    for i in range(24):
        p.block(6.4+.2*i,-11.92,z,.045,.26,.02,'Legno')
    for x,carico in ((7.,True),(7.55,True),(8.1,False)):
        vagoncino(Posto(p,x,-11.92,z+.03),carico)
        p.tube((x+.21,-11.92,z+.135),(x+.36,-11.92,z+.135),.018,'Ferro',n=5)
    trattore(Posto(p,8.93,-11.92,z+.03))
    # Planks, a barrow way and stacked timber beside the hall.
    for i in range(3):
        p.block(2.95+.02*i,-9.3,z+.03+.05*i,.24,.9-.1*i,.04,'Legno grigio')
    # Fence of weathered posts with a rope along the path, thinner with distance.
    for lato in (-1,1):
        prima, i = None, 7.
        while i < len(ARGINE)-9:
            j = int(i)
            t = ARGINE[j+1]-ARGINE[j]
            q, n = ARGINE[j]+t*(i-j), t/np.hypot(*t)
            k = float(taglia(q[1]))
            u, v = q[0]-lato*.74*k*n[1], q[1]+lato*.74*k*n[0]
            if lato > 0 or v > -40.:
                z = quota(u,v)
                p.vertical(u,v,z-.1*k,z+.6*k,.036*k,'Legno grigio',.03*k,n=5)
                cima = Vector((u,v,z+.5*k))
                if prima is not None:
                    mezzo = (prima+cima)/2-Vector((0.,0.,.1*k))
                    p.tube(prima,mezzo,.013*k,'Corda',n=3)
                    p.tube(mezzo,cima,.013*k,'Corda',n=3)
                prima = cima
            i += 1.7*k/.6
    # Old mooring poles out in the water.
    for x,d,h in ((-5.2,-43.5,1.5),(-4.7,-44.4,1.2),(-9.4,-22.,1.4),(-9.,-21.4,1.1),(6.6,-34.,1.3),(7.2,-33.6,1.),(-6.6,-13.4,1.3),(-6.3,-13.,1.)):
        k = float(taglia(d))
        p.tube((x,d,-.3*k),(x+.06*k,d,h*k),.05*k,'Legno grigio',.04*k,n=6)
    for x,d,a,m in ((-6.75,-12.35,.5,'Verde persiana'),(-7.4,-13.,.75,'Azzurro'),(3.6,-14.1,1.5,'Salvia')):
        barchino(Posto(p,x,d,-.02,a,2.6*float(taglia(d))),m)
    p.draw('Saline',0,0,0)


saline(Random(5))

for x,d,h in ((6.4,-65.5,1.5),(2.85,-44.2,1.5),(4.9,-36.8,1.8),(1.95,-24.6,2.),(4.25,-24.,1.9),(.75,-12.8,2.),(-.6,-6.9,2.1),(1.,-5.9,2.),(-10.6,-16.4,2.),(-16.,-25.4,2.),(2.95,-8.4,2.2),(11.3,-12.,2.),(13.6,-25.4,1.8),(-13.6,-53.,1.8),(17.6,-13.7,2.1)):
    tamerice(x,d,h*float(taglia(d)),Random(round(97*x+31*d)),max(.02,quota(x,d)),52)


def capanno(x, d, k, a):
    """A hide of the birdwatchers on stilts, thatched with reed, with a plank walk to the dam."""
    p = city_parts()
    q = Posto(p,x,d,0.,a,k)
    for u in (-.42,.42):
        for v in (-.3,.3):
            q.vertical(u,v,-.4,1.25,.03,'Legno grigio',n=6)
    q.block(0,0,.42,1.,.76,.05,'Legno grigio')
    for i in range(7):
        q.block(0,-.33,.5+.1*i,.96,.035,.088,'Legno grigio' if i%2 else 'Legno') if i != 4 else None
        q.block(-.45,0,.5+.1*i,.035,.62,.088,'Legno' if i%2 else 'Legno grigio')
        q.block(.45,0,.5+.1*i,.035,.62,.088,'Legno grigio' if i%2 else 'Legno')
    q.block(0,-.3,.9,.86,.01,.1,'reveal')
    q.add([(-.6,-.52,1.12),(.6,-.52,1.12),(.6,.52,1.12),(-.6,.52,1.12),(-.42,0,1.5),(.42,0,1.5)],((0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4),(3,2,1,0)),'Paglia')
    q.tube((-.44,0,1.5),(.44,0,1.5),.035,'Paglia',n=6)
    for i in range(12):
        q.block(.62+.16*i,.1,.42-.012*i,.145,.3,.025,'Legno grigio' if i%3 else 'Legno')
        if i%4 == 1:
            for v in (-.05,.25):
                q.vertical(.62+.16*i,v,-.4,.72,.018,'Legno grigio',n=5)
    p.draw('Capanno',0,0,0)


capanno(.05,-23.2,1.02,-.06)

group('10  •  Lungostagno')
sponda()
MURI = ('Intonaco crema','Intonaco rosa','Intonaco avorio','Intonaco giallo','Intonaco bianco','Intonaco salmone','Intonaco crema','Intonaco rosa')
STRADE = (-5.95,-3.95), (-3.95,2.75)


def palazzine(rng):
    """Two rows of cream and pink blocks of flats between the lagoon and the hill, with a garden of pines in front of the cathedral."""
    p = city_parts()
    posti, lotti, muri = [], [], ('Intonaco rosa','Intonaco crema','Intonaco giallo','Intonaco avorio','Intonaco salmone','Intonaco crema','Intonaco rosa','Intonaco bianco','Intonaco ocra')
    for fila,(o,piani) in enumerate(((4.1,(3,4,5,5,6,7)),(7.75,(4,5,5,6,7)))):
        x = -25.+.8*fila
        while x < (9.2 if fila == 0 else 9.4):
            w = rng.uniform(1.5,2.9)
            c = x+w/2
            if any(a-w/2 < c < b+w/2 for a,b in (STRADE if fila == 0 else ((-6.05,-3.8),(-3.8,2.4)))):
                x += .2
                continue
            l = rng.uniform(1.7,2.2)
            d = float(costa(c))+o
            if fila and c > -8.6:
                d = min(d,float(piede(c))-.5-l/2)
            n = rng.choice(piani)
            if -9. < c < 9.4:
                n = min(n,5 if fila == 0 else 4 if c > 0. else 5)
            giro = atan2(float(costa(c+1.)-costa(c-1.)),2.)
            if any(urta((c,d,w,l,giro),r) for r in lotti):
                x += .1
                continue
            lotti.append((c,d,w,l,giro))
            edificio(p,c,d,float(terra(c,d))-.02,giro,w,l,n,rng,h=.36,muro=muri[len(posti)%len(muri)],vano=(.45,.56),fasce=rng.random() < .6,persiana=None,rullo=rng.choice(('Bianco','Verde persiana','Grigio persiana','Tenda crema')),
                     balconi=rng.choice((1,2,2,3)),lunghi=rng.random() < .35,ferro=rng.random() < .4,tende=.2,negozi=fila == 0 and rng.random() < .75,attico=rng.random() < .4,luce=.3)
            posti.append((c,d,w,l))
            x += w+rng.choice((.1,.12,.4,.6))
    p.draw('Palazzine',0,0,0)
    return posti


palazzi = palazzine(Random(31))


def verde_in_basso(rng):
    # The garden in front of the terrace, seen over the end of the main dam.
    for x,d,h in ((-2.15,2.7,1.75),(-1.2,4.7,1.95),(1.55,2.5,1.7),(2.25,4.6,1.9),(-2.35,6.7,1.8),(.35,6.6,1.6),(1.6,7.7,1.75),(-3.35,4.6,1.75),(-3.2,8.2,1.6)):
        pino(x,d,h,rng,'Pinus pinea • giardino',8,fitto=True)
    for x,d,h in ((-.4,3.1,1.2),(.6,4.5,1.25),(-.35,5.7,1.15)):
        palma(x,d,h,rng,n=15)
    # Palms along the street up to the bastion.
    for i in range(5):
        for x in (-5.72,-4.18):
            palma(x+.02*i,1.6+1.55*i,1.05-.03*i,rng)
    # Pines and tamarisks between road and lagoon, palms on the pavement.
    for _ in range(300):
        x = rng.uniform(-24.,25.)
        o = rng.choice((.35,2.75))
        d = float(costa(x))+o+rng.uniform(-.1,.1)
        if min(abs(x+4.9),abs(x+.8)) < .9 or any(hypot(x-a,.8*(d-b)) < 1.15 for a,b in fatti):
            continue
        fatti.append((x,d))
        if o < 1.:
            (tamerice(x,d,rng.uniform(.62,.85),rng,float(terra(x,d)),26) if rng.random() < .6 else pino(x,d,rng.uniform(1.15,1.5),rng,n=5))
        elif rng.random() < .55:
            palma(x,d,rng.uniform(1.,1.3),rng)
        elif rng.random() < .6:
            tondo(x,d,rng.uniform(.7,.95),rng,n=3)
    # Trees in the gaps behind the first row.
    for _ in range(400):
        x, d = rng.uniform(-24.,10.5), rng.uniform(3.,9.6)
        d += float(costa(x))+1.1
        if d > float(piede(x) if x > -7.4 else 10.4)-.4 or -6.1 < x < 2.9 or any(abs(x-a) < w/2+.42 and abs(d-b) < l/2+.42 for a,b,w,l in palazzi) or any(hypot(x-a,d-b) < 1.05 for a,b in fatti):
            continue
        fatti.append((x,d))
        (pino(x,d,rng.uniform(1.3,1.8),rng,n=5) if rng.random() < .5 else tondo(x,d,rng.uniform(.8,1.15),rng,n=3))
    # Monte Urpinu.
    for _ in range(900):
        x, d = rng.uniform(10.6,26.),rng.uniform(-1.,12.5)
        if exp(-((x-MONTE[0])/MONTE[2])**2-((d-MONTE[1])/MONTE[3])**2) < .075 or d < float(costa(x))+3.2 or any(hypot(x-a,d-b) < .92 for a,b in fatti) or colle(x,d+.6):
            continue
        fatti.append((x,d))
        pino(x,d,rng.uniform(1.1,1.65),rng,'Pinus pinea • Monte Urpinu',5)


fatti = []
verde_in_basso(Random(404))

group('11  •  Castello')
roccia = castello()
p = city_parts()
muraglia(p,MURA,lambda x: float(scarpa(x)),lambda x: float(ciglio(x)))
muraglia(p,[(-2.75,12.3)]+[(x,float(piede(x))) for x in np.arange(-2.3,12.8,1.).tolist()],lambda x: .1,lambda x: float(terrapieno(x)),m='Bastione chiaro',parapetto=.12,inclinata=.04)
for x in np.arange(-1.7,8.2,.62).tolist():                                                   # blind arches in the wall of the lower terrace
    e = float(piede(x+.1)-piede(x-.1))/.2
    f = Posto(p,x,float(piede(x))-.05,.12,atan2(e,1.))
    arch(f,0,-.0,.05,.4,.84,.2,'Pietra')
    arch(f,0,-.008,.05,.3,.74,.15,'reveal')
bd.put(p,'Bastioni',0,0,0,haze=.04,flood=.36)

p = city_parts()
cattedrale(Posto(p,0,0,0,0,1.))
bd.put(p,'Cattedrale di Santa Maria',.1,15.05,3.5,.16,haze=.04,flood=.5)
for nome,h,w,l,lato,dove in (('Torre di San Pancrazio',3.4,1.08,1.02,3,(5.7,14.5,3.61,.42)), ("Torre dell'Elefante",3.,1.05,1.02,0,(-2.75,18.2,3.2,.45))):
    p = city_parts()
    torre_pisana(p,h,w,l,lato)
    bd.put(p,nome,*dove,haze=.04,flood=.5)
p = city_parts()
saint_remy(Posto(p,0,0,0,0,.98))
bd.put(p,'Bastione di Saint Remy',-4.95,11.,.3,-.3,flood=.5)


def case(rng):
    """Tall old houses and pale palaces behind the parapets, in three rows."""
    p = city_parts()
    for fila,(o,piani) in enumerate(((.72,(3,4,4,5)),(2.7,(4,5,5)),(4.7,(4,5,5,6)))):
        x = -5.5+.3*fila
        while x < 12.5:
            w = rng.uniform(.8,1.4)
            c = x+w/2
            l = rng.uniform(1.,1.4)
            d = float(fronte(c))+o+l/2-.4
            if any(a-w/2 < c < b+w/2 and d < f for a,b,f in ((-1.95,2.15,18.8),(2.2,4.6,15.2),(4.7,6.7,16.3),(-3.6,-2.2,30.) if fila == 2 else (0,0,0))):
                x += .2
                continue
            n = rng.choice(piani)-(1 if c > 7.5 else 0)
            edificio(p,c,d,float(ciglio(c))-.04,rng.uniform(-.05,.12),w,l,n,rng,h=.335,muro=rng.choice(MURI+('Intonaco ocra','Intonaco grigio')),bordo=rng.choice(('Bianco','Pietra chiara')),
                     copri=rng.choice(('coppi','piano','coppi')),persiana=rng.choice(('Verde persiana','Bruno persiana','Verde persiana','Grigio persiana')),balconi=rng.choice((0,1,1,2)),ferro=True,
                     passo=.36,luce=.3,coppi=rng.choice(('Coppi','Coppi chiari','Coppi bruni')))
            x += w+rng.choice((.02,.02,.05,.3))
    for x,o,w,l,n in ((13.6,3.1,1.3,1.2,3),(15.5,3.3,1.2,1.3,3),(12.9,5.4,1.4,1.2,4),(14.7,5.6,1.3,1.2,3),(17.,4.2,1.1,1.1,2)):
        edificio(p,x,float(fronte(x))+o,float(ciglio(x))-.1,.3,w,l,n,rng,h=.335,muro=rng.choice(MURI),copri=rng.choice(('coppi','coppi','piano')),persiana='Verde persiana',balconi=1,ferro=True,passo=.36,coppi=rng.choice(('Coppi','Coppi chiari')))
    edificio(p,3.4,14.5,3.47,.04,2.3,1.3,3,Random(5),h=.5,muro='Intonaco giallo',copri='coppi',persiana='Verde persiana',passo=.33,bordo='Pietra chiara')      # Palazzo Regio
    bd.put(p,'Case di Castello',0,0,0,haze=.08)


case(Random(77))


def verde_del_colle(rng):
    for x in np.arange(-1.9,8.6,1.05).tolist():
        tondo(x+rng.uniform(-.15,.15),float(piede(x))+.55,rng.uniform(.72,.95),rng,n=3,z=float(terrapieno(x)))
    for x in (8.3,9.,9.9,10.8,11.6,12.6,13.6):
        pino(x,float(fronte(x))+.45,rng.uniform(.85,1.15),rng,'Pinus pinea • Castello',4,float(ciglio(x))-.05)
    for x,o,h in ((13.05,.9,1.1),(13.75,1.1,1.),(14.45,.8,1.15),(15.05,1.1,1.),(15.7,.8,1.1),(16.2,1.2,.9),(16.75,.9,1.),(12.35,1.1,1.1),(17.3,1.1,.85),(14.75,2.5,1.1),(16.45,2.7,1.),(17.6,2.2,.9),(18.,1.,.8)):
        pino(x,float(fronte(x))+o,h,rng,'Pinus pinea • Castello',5,float(ciglio(x))-.06)
    for x,d in ((-4.6,13.65),(-1.6,13.1),(2.05,13.),(4.9,13.3)):
        tondo(x,d,.62,rng,n=3,z=float(ciglio(x))-.05)
    X, D, Z, macchia = roccia
    i, j = np.nonzero(macchia > .42)
    for k in rng.sample(range(i.size),min(150,i.size)):
        x, d, z = X[i[k],j[k]], D[i[k],j[k]], Z[i[k],j[k]]
        r = rng.uniform(.12,.26)
        f = Frame('Crown clusters • macchia',x,d,z,rng.uniform(0.,360.))
        first = len(f.parts.faces)
        f.lump(0.,0.,.18*r,.62*r,.62*r,.34*r,'Macchia %d'%rng.choice((1,2,2)),rng,n=6)
        for _ in range(22):
            a, v = rng.uniform(0.,2*pi), rng.uniform(0.,1.35)
            q = (.55*r*cos(a)*cos(v),.55*r*sin(a)*cos(v),.18*r+.36*r*sin(v))
            u, w = .5*r, .12*r
            f.face([q,(q[0]+.5*u*cos(a)-w*sin(a),q[1]+.5*u*sin(a)+w*cos(a),q[2]+.42*u),(q[0]+u*cos(a),q[1]+u*sin(a),q[2]+rng.uniform(.3,.8)*u),(q[0]+.5*u*cos(a)+w*sin(a),q[1]+.5*u*sin(a)-w*cos(a),q[2]+.42*u)],'Macchia %d'%rng.choice((2,3,3,4,5,6)))
        f.finish_crown(first)


verde_del_colle(Random(909))

group('12  •  Città e golfo')
COSTA = (-30.,.469), (-12.,.471), (-8.4,.4695), (-5.4,.467), (-3.,.44), (4.,.428), (10.,.418), (30.,.4155)


def bonaria_libera(x, d):
    """Below 1 on the green hill of Bonaria, where no houses stand."""
    return ((x+10.2)/3.2)**2+((d-23.4)/2.8)**2


def abitato(x, d):
    if colle(x,d) or bonaria_libera(x,d) < 1.:
        return False
    u, t = lens.see(x,d,citta.base(d))
    return t > np.interp(u,*zip(*COSTA)) and not (-4.8 < u < 8. and t > .4285)                 # the harbour, and what the Castello hides


def colle_di_bonaria():
    """The basilica stands free on its hill. The stairs run down towards the harbour, between lawns and a few pines."""
    p, z, rng = city_parts(), citta.base(24.)+1.66, Random(27)
    bonaria(p)
    bd.put(p,'Santuario di Bonaria',-9.9,24.,z,-1.2,haze=.1,flood=.6,scale=1.05)
    citta.reserve(-8.7,24.,3.2,3.2,-1.2)
    m = terreno('Prato di Bonaria','87985a','6c7d46',(('Selciato','c9bda2','d9cfb8',2.),),(2.4,2.4,2.4),.03)
    bd._fade(m,.1,.1)
    X, D = np.meshgrid(np.arange(-14.2,-6.2,.16),np.arange(20.,27.4,.16),indexing='ij')
    lontano, dosso = bonaria_libera(X,D), 1.7*np.exp(-((X+9.2)/3.2)**2-((D-23.9)/2.7)**2)
    Z = np.array([citta.base(d) for d in D[0].tolist()])[None,:]+np.minimum(dosso,1.6)+.02-.4*morbido((lontano-1.)/.4)
    maglia('Worked earth',X,D,Z,lontano < 1.4,'Prato di Bonaria',dict(Selciato=np.maximum(morbido((dosso-1.36)/.16),morbido((.75-np.hypot(X+12.3,(D-23.1)*1.2))/.3))))
    for x,d,h in ((-9.3,21.5,.85),(-8.2,21.7,.95),(-10.3,21.7,.75),(-7.2,22.6,.9),(-6.9,23.7,.85),(-13.,22.,.8),(-13.1,24.5,.85),(-12.1,25.3,.9),(-10.9,25.5,.95)):
        pino(x,d,h,rng,'Pinus pinea • Bonaria',5,citta.ground(x,d))


colle_di_bonaria()
p = bd.castle(3.2,3.6,wall='Bastione',towers=3,keep=False,style='fort')
citta.put(p,23.4,60.,.3,name='Castello di San Michele',flood=.5,sink=.1)
citta.fill(kinds=lambda x,d: 'quarter' if d < 40. else 'old' if (x*7+d*3)%5 < 2 else 'quarter',walls=('f2dfba','ebbba2','f0d293','f5eedd','dfa283','e9d8b8','d8cdb8'),roofs=('b86a4a','a65a41','c98a66','b9a48c','a89a86'),
           roof=('hip','flat','flat'),old=('hip','flat','gable'),rise=.17,floors=(3,4,4,5,6),cypress=.08,pines=.34,where=abitato,fit=True,lamps=5,parks=.05,apron=.0)
citta.stats()

def suolo():
    """Paving beneath the town beside the hill. The kit only lays floors under whole blocks, which leaves gaps along the ramparts and at the harbour."""
    x, d = np.arange(-30.,33.,.6), np.arange(10.7,31.3,.6)
    X, D = np.meshgrid(x,d,indexing='ij')
    base = np.broadcast_to([citta.base(q) for q in d.tolist()],X.shape)
    dossi = np.array([[citta.ground(u,v)-citta.base(v) for v in d.tolist()] for u in x.tolist()])
    largo = np.array([lens.reach(v)+1. for v in d.tolist()])
    Z = base-.08+.6*dossi-.4*morbido((D-29.)/1.6)
    maglia('Gravel',X,D,Z,(np.abs(X-lens.x) < largo)&((X < -5.)|(X > 8.)),bd._matter('a59a90',citta.haze,citta.sky,shade=.82,grain=.8,pools=.5))


suolo()

# The harbour is modelled as far as the ships stand in it. The gulf beyond is painted.
FONDO = 62.


def specchio_del_porto(d):
    return citta.base(d)-.22


def porto():
    d = np.append(np.arange(30.,FONDO,1.6),FONDO)
    # Continue below the eastern end of the breakwater. The last camera
    # can see past the open side of the Pisan tower to the harbour below.
    us = np.linspace(-26.,-2.5,48)
    X = np.array([[lens.at(u,lens.see(0.,q,specchio_del_porto(q))[1],q)[0] for q in d.tolist()] for u in us.tolist()])
    D = np.broadcast_to(d,X.shape)
    Z = np.broadcast_to(np.array([specchio_del_porto(q) for q in d.tolist()]),X.shape)
    maglia('Porto',X,D,Z,np.ones(X.shape,bool),'Fjord')


porto()


def sul_mare(u, top):
    d = 30.
    while d < FONDO-1. and lens.see(0.,d,specchio_del_porto(d))[1] > top:
        d += .2
    return lens.at(u,top,d)[0], d, specchio_del_porto(d)


nave = bd.ship(2.5,'ferry',hull='f4f1ea',tone='faf7f0')
nave.block(-.12,0,.12,1.9,.51,.045,'Blu')
bd.put(nave,'Traghetto',*sul_mare(-6.1,.4325),-.12,haze=.04)
bd.put(bd.ship(4.2,'cruise',hull='f6f3ec',tone='faf7f0'),'Nave da crociera',*sul_mare(-12.7,.4285),.1,haze=.12)
for u,top,l in ((-11.1,.4475,.7),(-9.9,.444,.7),(-14.9,.4405,.7),(-15.8,.434,.6),(-16.9,.4435,.8)):
    bd.put(bd.ship(l,'sail'),'Vela',*sul_mare(u,top),.3,haze=.1)


def molo():
    """The outer breakwater, where the calm harbour ends, with a small light on each head of the entrance."""
    p, d = city_parts(), FONDO-.7
    z = specchio_del_porto(d)
    for u0,u1 in ((-27.,-10.9),(-9.8,-3.)):
        x0, x1 = (lens.at(u,lens.see(0.,d,z)[1],d)[0] for u in (u0,u1))
        p.block((x0+x1)/2,d,z+.12,x1-x0,.7,.4,'Cemento')
        p.block((x0+x1)/2,d+.25,z+.42,x1-x0,.16,.24,'Pietra chiara')
        rng = Random(3)
        for i in range(round((x1-x0)/.5)):
            p.block(x0+.5*i+rng.uniform(0.,.3),d-.45+rng.uniform(-.1,.1),z+.02,rng.uniform(.25,.45),.4,rng.uniform(.16,.34),'Pietra')
    bd.put(p,'Molo di Levante',0,0,0,haze=.2)
    for u,banda in ((-11.05,'c2412f'),(-9.65,'4c8a5a')):
        bd.put(bd.lighthouse(.85,bands=banda),'Fanale',lens.at(u,lens.see(0.,d,z)[1],d)[0],d,z+.3,haze=.12)


molo()
bd.water('Golfo degli Angeli',near=FONDO,far=120.,level=specchio_del_porto(FONDO),top=.4045,deep='6f93a6',haze=(.2,.5),glitter=2.4)

group('13  •  Monti del Sulcis')
bd.mountains('Monte Linas',[(-30,.1),(8.5,.12),(12.,.6),(16.,1.15),(19.5,1.45),(23.,1.8),(26.,1.3),(30,.7)],d=205.,foot=.405,haze=.56,sky=.18,rugged=.8,seed=4)
bd.mountains('Monti del Sulcis',[(-30,.8),(-24.5,1.5),(-20.6,1.95),(-18.4,2.3),(-16.2,1.6),(-13.6,1.85),(-11.4,1.4),(-9.7,1.9),(-8.7,2.4),(-7.95,1.55),(-7.3,1.25),(-6.7,1.55),(-6.,2.2),(-5.1,1.75),(-3.9,1.4),(-2.9,1.6),(-2.,1.95),(-1.1,1.5),(-.1,1.12),(1.4,1.),(2.6,1.5),(3.6,1.36),(4.6,1.),(5.6,1.06),(6.6,.85),(7.4,.7),(8.6,.95),(9.8,1.),(11.8,.6),(14.,.42),(17,.2),(30,.06)],
             d=172.,foot=.405,haze=.36,sky=.1,rugged=1.,rock=('8d8ea2','666a86'),cover=('5d6f7a','6f8078'),treeline=.6,seed=9)
bd.hills('Colline di Capoterra',[(-30,.4),(-22,.62),(-17,.4),(-12,.7),(-8.6,.45),(-4,.55),(1,.36),(6,.42),(10,.2),(16,.12),(30,.08)],d=140.,foot=.4055,haze=.3,seed=3,lights=60)

group('14  •  Vita e luci')


def gente():
    rng, p = Random(61), city_parts()
    paglia = 'Paglia'
    for d,o,n,fa in ((-52.,.05,2,'cammina'),(-43.,-.16,1,'pedala'),(-41.2,.14,1,'pedala'),(-33.,.1,2,'cammina'),(-26.,-.2,2,'sta'),(-18.5,.1,1,'cammina'),(-14.,-.1,2,'cammina'),(-9.6,.08,2,'cammina'),(-6.4,0.,3,'cammina'),(-3.6,0.,2,'cammina')):
        k, j = float(taglia(d)), int(np.argmin(np.abs(ARGINE[:,1]-d)))
        t = ARGINE[j+1]-ARGINE[j-1]
        verso = atan2(t[1],t[0])+pi*(rng.random() < .5)
        for i in range(n):
            u, v = float(ARGINE[j][0])+(o+.42*(i-(n-1)/2))*k, d+rng.uniform(-.2,.2)*k
            persona(p,u,v,quota(u,v)-.01*k,1.36*k*rng.uniform(.92,1.05),(pi+.3 if fa == 'sta' else verso)+rng.uniform(-.2,.2),rng,fa=fa,cappello=paglia if rng.random() < .35 else None)
    for x,n in ((-6.9,2),(-10.4,1)):
        for i in range(n):
            u, v = x+.17*i, float(np.interp(x+.17*i,ARGINE2[:,0],ARGINE2[:,1]))
            persona(p,u,v,quota(u,v),.4,2.5+rng.uniform(-.3,.3),rng)
    for x,d,a in ((3.55,-11.6,-1.2),(3.8,-11.8,1.9),(7.35,-11.1,2.6),(9.1,-8.9,-2.)):              # the salt workers
        persona(p,x,d,quota(x,d),.42,a,rng,fa='sta',cappello=paglia)
    disegna(p,'Passanti')
    tinte = ['c2513b','4f7ba3','e2b04a','f3ead8','4c7159','8a5a83','d98a6b','35506e']
    strollers('Passeggio sul lungostagno',84,[(x,float(costa(x))+2.62,float(terra(x,costa(x)+2.62)),rng.choice((1,2,2,3))) for x in (rng.uniform(-20.,20.) for _ in range(34))],tinte,.215)
    strollers('Passeggio a Saint Remy',85,[(-4.9,3.4,.2,3),(-5.1,6.,.2,2),(-4.7,8.3,.2,3),(-.7,2.2,.2,2),(.2,3.6,.2,2),(-2.9,2.6,.2,3)],tinte,.215)


gente()
rng = Random(17)
for i,x in enumerate((-22.6,-17.8,-13.1,-9.4,-6.9,-2.7,1.9,4.4,8.8,13.4,18.2)):
    o = 1.58 if i%2 else 2.02
    e = float(costa(x+.5)-costa(x-.5))
    saloon('Auto • %02d'%i,x,float(costa(x))+o,float(terra(x,costa(x)+o))+.014,.54,atan2(e,1.)+(0. if i%2 else pi),rng.choice(('f2efe8','b9bdc0','c2513b','3e6a94','35383c','e2b04a')))
for x in np.arange(-24.4,25.,1.9).tolist():
    city_lamp(x,float(costa(x))+2.42,float(terra(x,costa(x)+2.42)),.92,'modern',16.)
for x,d in ((-3.1,3.6),(-1.6,6.2),(1.1,5.8),(2.3,3.3),(.9,8.8),(-5.62,3.),(-4.28,6.),(-5.62,8.4)):              # garden and street up to the bastion
    city_lamp(x,d,float(terra(x,d)),.7,'globe',6.)
for x in (-1.4,.7,2.8,4.9,7.):                                                               # lower terrace
    city_lamp(x,float(piede(x))+.3,float(terrapieno(x)),.6,'globe',5.)
for u in (-1.3,1.3):
    lamp('Idrovora • lanterna',xyz(5.05+u*cos(.16)+.19,-11.08+u*sin(.16),quota(5.05,-9.9)+.9),3.,.075,'ffbe76')
lamp('Trattore • faro',xyz(9.68,-12.,quota(7.,-12.)+.46),1.65,.09,'ffcf92')
lamp('Saint Remy • arco',xyz(-4.95,11.2,2.1),7.,.08,'ffbd74')

for ob in bpy.data.objects:                                                                  # the panes shine in the water, not the bulbs behind them
    if ob.type == 'LIGHT':
        ob.visible_glossy = False

finish()

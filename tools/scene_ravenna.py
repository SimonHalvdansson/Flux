"""Ravenna: Sant'Apollinare in Classe on the plain south of the town.

The viewer stands above the meadows west-north-west of the basilica and looks east-south-east, 108 degrees, towards the coast.
From left to right follow the thin line of the sea (85), the museum in the former sugar factory (103), the round bell tower,
the front of the church (108) and the coastal pine wood (127).

Moved or composed: the church is turned 13 degrees to the right of the line of sight, so that its long south side shows. The Roman
street with its foundations and mosaic, the ditch with the little bridge, the kiosk, the farm and the crops stand close together in
front of it. The museum is shifted to the left, clear of the bell tower, and the pine wood begins farther left than its bearing.
The shapes of the museum and of the farms are free, and the sea shows a little more than it would from the ground.
"""
from math import atan2, ceil, cos, floor, hypot, pi, radians, sin, sqrt, tau
from random import Random

import bmesh
import numpy as np

from hillside import aim_camera, focus

pitch, target = 14.8, 5.1
tilt = radians(pitch)
aim_camera(xyz(0.,-focus*cos(tilt),target+focus*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,2.,target))

import backdrop as bd  # reads the camera above
from civic import lathe, strollers
from hillside import Batch, TreeSpan, color, foliage


class Romagna(bd.City):
    """Farmland whose villages gather round a square brick bell tower."""
    def _village(self, quad, m, look):
        x, d = (sum(q[i] for q in quad)/4 for i in (0,1))
        k = m.storey/.36
        if self.free(x,d,1.2*k,1.8*k):
            self.put(bd.church(2.5*k,wall='brick',head='pyramid',cap='redtile',storeys=3),x,d,self.rng.uniform(-.5,.3),flood=.15)
        self._villas(quad,m,look)


lens = bd.Lens()
griglia = radians(-13.5)        # the Roman grid: church, road, ditch, ruins and fields keep to it
CU, SU = cos(griglia), sin(griglia)
PONTE = 1.,-15.                 # the little bridge is the origin of the plan
ORIZZONTE, DIPINTO = .434, 44.  # the edge of the plain from the top of the frame, and where the painted distance begins
ARIA = 15.,0.,116.,.56          # no air up to the church, then more and more of it up to the horizon
campagna = Romagna('Pianura',942,near=20.,far=116.,top=ORIZZONTE,level=0.,turn=griglia,shrink=.34,cell=(9.4,5.6),storey=.36,pitch=.3,street=.1,warp=.12,
                   haze=(.04,.56),sky=.12,paint=DIPINTO,start=DIPINTO-1.)


def piano(u, v):
    """A place on the plan: u metres along the ditch to the right, v metres beyond it."""
    return PONTE[0]+CU*u-SU*v, PONTE[1]+SU*u+CU*v


def carta(x, d):
    """The other way round, also for whole arrays."""
    x, d = x-PONTE[0], d-PONTE[1]
    return CU*x+SU*d, CU*d-SU*x


def terra(d):
    """The meadows are level. Far behind the church the plain sinks towards the horizon."""
    return 0. if d <= campagna.near else campagna.base(d)


def grande(d):
    """People, plants and farms grow a little towards the viewer. The church and all behind it keep their size."""
    return 1.+.012*max(0.,-d-6.)


def in_vista(x, d, margin=.8):
    return abs(x) < lens.reach(d)+margin


def dolce(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


# --- Materials -------------------------------------------------------------------------------------------------------


def fascia(g, valore, basso, alto, fino=1.):
    return g.node('MapRange',valore,basso,alto,0.,fino).outputs[0]


def mattone(name, chiaro, scuro, rosso, chiazza, corso=.075, colate=.3):
    """Thin old bricks in courses, paler and redder by the metre, with streaks below the roofs."""
    g = bd._Graph(city_bond(surface(name,chiaro,.86,texture=(scuro,(2.,2.,2.6),.018)),course=corso))
    base = g.bs.inputs['Base Color']
    out = base.links[0].from_socket
    out = g.blend(fascia(g,g.noise(1.,3.,(.45,.45,5.5)),.44,.66,.45),out,color(rosso))
    out = g.blend(fascia(g,g.noise(1.,4.,(.62,.62,.8)),.5,.7,.5),out,color(chiazza))
    out = g.blend(fascia(g,g.noise(1.,3.,(2.4,2.4,.3)),.56,.78,colate),out,color('7a5b49'))
    g.set(base,out)
    return name


mattone('Mattone classense','c48b69','8a533d','aa5838','ecbc92',.063,.44)
mattone('Mattone chiaro','daaa85','b67854','c58964','efd0a4',.075,.16)
mattone('Mattone in ombra','7d4831','512d29','864231','945642')
mattone('Rudere','c98f73','a06a52','b57a5f','d9b397',.085,.35)
for name,tone,shade in (('Coppi antichi','bd6743','67372c'), ('Coppi','c9764f','924c34'), ('Coppi chiari','d39570','a5664a')):
    city_pantiles(name,tone,shade,rib=.12,course=.075)
for name,tone,shade in (('Marmo','ece4d6','cfc2ae'), ('Pietra','cfc3b0','a89a86'), ('Crema','f1e0c0','d9c196'), ('Ocra','e8b672','c98f50'), ('Rosa','e6b198','cc8b70')):
    surface(name,tone,.82,texture=(shade,(2.4,2.6,2.9),.012))
for name,tone,rough,metal in (('Ferro','3b3e42',.45,.35), ('Ombra','372d28',.85,0.), ('Legno','8a5b3d',.7,0.), ('Legno chiaro','bf9467',.7,0.), ('Portone','6e4630',.6,0.), ('Transenna','cfc4ac',.7,0.)):
    surface(name,tone,rough,metal)
alabastro = surface('Alabastro','342722',.65,glow=.12)
alabastro.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color('ffbd74')
vetro = surface('Vetro ambrato','282123',.64,glow=.47)
vetro.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color('ffa240')
surface('Bronzo scuro','514135',.54,.51,texture=('262923',(3.,4.,5.),.013))


def prato(name, scuro, chiaro, secco):
    """Meadow. Gravel paths, bare soil, dry grass and poppies show where the attributes of the mesh ask for them."""
    g = bd._Graph(surface(name,chiaro,.93))
    campo = lambda label: g.node('Attribute',attribute_name=label).outputs['Fac']
    grana, media, vasta = g.noise(6.4,4.), g.noise(1.3,3.), g.noise(.2,2.)
    out = g.blend(fascia(g,g.math('MULTIPLY_ADD',grana,.55,g.math('MULTIPLY',media,.45)),.38,.62),color(scuro),color(chiaro))
    arido = g.math('MULTIPLY_ADD',g.math('SUBTRACT',vasta,.5),1.6,campo('Secco'))
    out = g.blend(fascia(g,g.math('MULTIPLY_ADD',g.math('SUBTRACT',grana,.5),.7,arido),.3,.8,.85),out,color(secco))
    nudo = g.math('MULTIPLY_ADD',g.math('SUBTRACT',grana,.5),.9,campo('Terra'))
    out = g.blend(fascia(g,nudo,.36,.64),out,g.blend(media,color('8d6b4c'),color('b8926a')))
    bordo = g.math('MULTIPLY_ADD',g.math('SUBTRACT',grana,.5),.3,campo('Via'))
    out = g.blend(g.node('MapRange',bordo,-.05,.06,1.,0.).outputs[0],out,g.blend(fascia(g,g.noise(9.,3.),.35,.65),color('c4ae88'),color('e6d6b6')))
    # Poppies, a few daisies and yellow vetch among them.
    at = g.node('NewGeometry').outputs['Position']
    fiore = g.node('TexVoronoi',at,None,6.2)
    sorte = g.node('SeparateColor',fiore.outputs['Color'])
    punto = g.math('LESS_THAN',fiore.outputs['Distance'],.34)
    cresce = g.math('LESS_THAN',sorte.outputs[0],g.math('MULTIPLY',campo('Papaveri'),fascia(g,media,.34,.6)))
    tinta = g.blend(g.math('GREATER_THAN',sorte.outputs[1],.8),color('dd3322'),g.blend(g.math('GREATER_THAN',sorte.outputs[2],.5),color('f6efdc'),color('ecc33e')))
    out = g.blend(g.math('MULTIPLY',punto,cresce),out,tinta)
    g.set(g.bs.inputs['Base Color'],out)
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .5, .035
    g.set(bump.inputs['Height'],grana)
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    return name


prato('Prato','62823a','93ad4e','bfb167')
bd._fade(material('Prato'),ARIA,.12)
prato('Riva','4d7231','7f9f42','a9a55c')


def basolato(name):
    """The paving of the Roman road: big polygonal slabs of grey trachyte, hollowed by wheels, with earth in the joints."""
    g = bd._Graph(surface(name,'b0a490',.7))
    at = g.node('NewGeometry').outputs['Position']
    storto = g.node('VectorMath',g.node('TexNoise',at,None,1.4,2.).outputs['Color'],(.22,.22,0.),operation='MULTIPLY').outputs[0]
    bent = g.node('VectorMath',g.node('VectorMath',at,storto).outputs[0],(2.05,2.05,0.),operation='MULTIPLY').outputs[0]
    pezzo = g.node('SeparateColor',g.node('TexVoronoi',bent,None,1.).outputs['Color'])
    orlo = g.node('TexVoronoi',bent,None,1.,feature='DISTANCE_TO_EDGE').outputs['Distance']
    tinta = g.blend(pezzo.outputs[0],color('958a78'),color('cdc2aa'))
    tinta = g.blend(g.math('GREATER_THAN',pezzo.outputs[1],.78),tinta,color('b09a80'))
    tinta = g.blend(fascia(g,g.noise(3.1,4.),.4,.7,.35),tinta,color('7d7361'))
    tinta = g.blend(g.node('MapRange',orlo,.025,.085,1.,0.).outputs[0],tinta,g.blend(g.noise(2.,2.),color('57503d'),color('7d8449')))
    g.set(g.bs.inputs['Base Color'],tinta)
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .6, .04
    g.set(bump.inputs['Height'],fascia(g,orlo,0.,.16))
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    return name


basolato('Basolato')
fosso = material('Fjord').copy()          # the ditch lies still
fosso.name = 'Acqua ferma'
nt = fosso.node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .004
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .06
ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('34442b'), color('7c8f63')


# --- Tools -----------------------------------------------------------------------------------------------------------

class Posto(city_parts):
    """Local axes inside a shared mesh: u across, v away from the front, w up. Buildings keep their real metres."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., k=1.):
        super().__init__()
        self.into, self.at, self.k = into, (x,d,z), k
        self.c, self.s = cos(turn)*k, sin(turn)*k

    def point(self, u, v, w=0.):
        x, d, z = self.at
        p = x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w
        return self.into.point(*p) if isinstance(self.into,Posto) else p

    def add(self, vs, fs, m):
        x, d, z = self.at
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def morbida(points, passo=.7):
    """Evenly spaced points on a smooth curve through the given ones."""
    pts, fitti = [points[0],*points,points[-1]], []
    for row in zip(pts,pts[1:],pts[2:],pts[3:]):
        for i in range(16):
            t = i/16
            fitti.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(*row)))
    fitti.append(tuple(points[-1]))
    run = [0.]
    for p,q in zip(fitti,fitti[1:]):
        run.append(run[-1]+hypot(q[0]-p[0],q[1]-p[1]))
    n, out, j = max(2,round(run[-1]/passo)), [], 0
    for i in range(n+1):
        s = run[-1]*i/n
        while j < len(run)-2 and run[j+1] < s:
            j += 1
        t = (s-run[j])/max(1e-9,run[j+1]-run[j])
        out.append(tuple(p+(q-p)*t for p,q in zip(fitti[j],fitti[j+1])))
    return out


def lontano(X, Y, points):
    """Distance of every point of an array from a line."""
    best = np.full(np.shape(X),1e9)
    for (a,b),(c,e) in zip(points,points[1:]):
        l = max(1e-9,(c-a)**2+(e-b)**2)
        t = np.clip(((X-a)*(c-a)+(Y-b)*(e-b))/l,0.,1.)
        best = np.minimum(best,np.hypot(X-a-t*(c-a),Y-b-t*(e-b)))
    return best


def riquadro(X, Y, u0, u1, v0, v1):
    """Signed distance from a rectangle of the plan, negative inside."""
    a, b = np.maximum(u0-X,X-u1), np.maximum(v0-Y,Y-v1)
    return np.where((a < 0)&(b < 0),np.maximum(a,b),np.hypot(np.maximum(a,0.),np.maximum(b,0.)))


# ---------------------------------------------------------------------------------------------------------------------
group('09  •  Pianura')
KC = .282                       # metres of the picture for one metre of the basilica
CHIESA = carta(-.45,1.6)          # the middle of its front on the plan
STRADA, RIVA = 1.15, 1.3        # half the width of the Roman road and of the ditch with its banks
ciclabile = morbida([(-52.,6.2),(-38.,5.),(-26.,4.4),(-16.,3.3),(-6.,2.6),(1.5,2.6),(8.,3.),(11.,5.4),(12.2,9.6),(12.4,16.),(12.4,28.),(12.4,44.),(12.4,74.)],1.)
sagrato = morbida([(0.,1.2),(-.4,4.4),(-2.6,8.2),(-4.7,11.2),(CHIESA[0],13.9)],.5)
ROVINE = [(1.75,6.4,-7.3,-3.3), (1.75,5.3,-11.6,-7.9), (1.75,4.7,-16.6,-12.2), (-6.9,-1.75,-8.1,-3.1), (-5.5,-1.75,-13.3,-8.7), (-7.5,-1.75,-19.6,-14.), (-4.7,-1.75,-25.2,-20.3)]
AIA = 5.5,14.4,-21.8,-13.       # the farmyard
campi = [(2.4,13.8,-60.,-22.7,'Terra dei girasoli'), (14.8,44.,-62.,-27.,'Stoppie'), (7.6,34.,-11.8,-2.3,'Vigna'), (16.,40.,-25.4,-13.2,'Medica'),
         (-34.,-9.3,-24.4,-2.6,'Frutteto'), (-42.,-9.3,-62.,-26.6,'Grano')]


def filari(name, foglia, ombra, suolo_, passo, *, lungo='v', quota=.5, sfuma=.22, grana=5.5, rotto=.7, rilievo=.05, macchie=.16):
    """A field with rows at `passo` metres. foglia and ombra are the light and the dark of the crop, suolo_ shows between the rows."""
    g = bd._Graph(surface(name,foglia,.93))
    P = g.node('NewGeometry').outputs['Position']
    a = g.node('VectorMath',P,tuple(xyz(CU,SU,0.) if lungo == 'v' else xyz(-SU,CU,0.)),operation='DOT_PRODUCT').outputs['Value']
    riga = g.math('MULTIPLY_ADD',g.math('SINE',g.math('MULTIPLY',a,tau/passo)),.5,.5)
    pianta = g.math('ADD',riga,g.math('MULTIPLY',g.math('SUBTRACT',g.noise(grana,3.),.5),rotto*2.))
    t = g.node('MapRange',pianta,quota-sfuma,quota+sfuma,0.,1.).outputs[0]
    verde = g.blend(fascia(g,g.noise(grana*2.1,2.),.36,.66),color(ombra),color(foglia))
    tono = g.node('VectorMath',g.blend(t,color(suolo_),verde),operation='SCALE')
    g.set(tono.inputs['Scale'],g.node('MapRange',g.noise(.42,2.),.3,.7,1.-macchie,1.+macchie).outputs[0])
    g.set(g.bs.inputs['Base Color'],tono.outputs[0])
    bump = g.node('Bump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .6, rilievo
    g.set(bump.inputs['Height'],t)
    g.set(g.bs.inputs['Normal'],bump.outputs[0])
    return name


filari('Terra dei girasoli','8a6a4a','6d5038','9c7a54',.62,quota=.5,grana=6.,rilievo=.04)
filari('Stoppie','e0c27c','bd9854','ad8a52',.3,quota=.42,grana=9.,rotto=.5,rilievo=.03,macchie=.1)
filari('Vigna','8fae55','6a8c40','a88a5e',1.25,quota=.62,sfuma=.2,grana=6.,rotto=.35,rilievo=.03,macchie=.1)
filari('Medica','7fae4a','4f7f34','5c6b33',.2,quota=.24,grana=7.,rotto=.8,rilievo=.03,macchie=.14)
filari('Frutteto','86a651','5f8239','a08258',2.1,quota=.34,sfuma=.3,grana=5.,rotto=.6,rilievo=.03,macchie=.14)
filari('Grano','eccb76','c89a46','a97c3c',.14,quota=.32,grana=8.,rotto=.5,rilievo=.03,macchie=.1)


def manto(name, us, vs, m, alto=0.):
    """The land on the grid of the plan, without the cells that never come into view."""
    U, V = np.meshgrid(us,vs,indexing='ij')
    X, D = PONTE[0]+CU*U-SU*V, PONTE[1]+SU*U+CU*V
    reach = np.vectorize(lens.reach)(D)+3.
    vista = (np.abs(X) < reach)&(D < DIPINTO+1.6)
    keep = vista[1:,1:]|vista[:-1,1:]|vista[1:,:-1]|vista[:-1,:-1]
    keep &= (D[1:,1:] < DIPINTO+1.6)&(D[:-1,1:] < DIPINTO+1.6)
    Z = np.vectorize(terra)(D)+alto
    n = V.shape[1]
    i, j = np.nonzero(keep)
    faces = np.stack((i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    ob = mesh(name,[xyz(*p) for p in np.stack((X.ravel()[used],D.ravel()[used],Z.ravel()[used]),1).tolist()],back.reshape(-1,4).tolist(),m,True)
    via = np.minimum(lontano(U,V,ciclabile)-.62,lontano(U,V,sagrato)-.72)
    via = np.minimum(via,riquadro(U,V,CHIESA[0]-17.6*KC,CHIESA[0]+17.6*KC,CHIESA[1]-13.*KC,CHIESA[1]-6.*KC))
    via = np.minimum(via,riquadro(U,V,*AIA))
    nudo = np.zeros(U.shape)
    for box in ROVINE:
        nudo = np.maximum(nudo,dolce(.5-riquadro(U,V,*box)/.8)*.62)
    prati = dolce(riquadro(U,V,CHIESA[0]-13.,CHIESA[0]+13.,4.2,60.)/3.)
    dati = dict(Via=via,Terra=nudo,Secco=.16+.3*dolce((V+30.)/-26.)*(V < 0),Papaveri=np.where(V < 0.,.62,.34)*prati*dolce((via-.2)/.8)*(1.-.6*nudo))
    for label,values in dati.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.astype(np.float32).ravel()[used])
    return ob


def tratti(a, b, passo):
    return np.linspace(a,b,max(2,round((b-a)/passo)+1))


def suolo():
    manto('Plain',tratti(-46.,46.,.62),tratti(-62.,-RIVA,.62),'Prato')
    manto('Plain',tratti(-52.,46.,.62),tratti(RIVA,72.,.62),'Prato')
    p = city_parts()
    for i in range(-24,24):
        for (a,z),(b,w) in (((-RIVA,0.),(-.78,-.36)),((-.78,-.36),(.78,-.36)),((.78,-.36),(RIVA,0.))):
            pts = [piano(2.*i,a),piano(2.*i+2.,a),piano(2.*i+2.,b),piano(2.*i,b)]
            if any(in_vista(x,d,3.) for x,d in pts):
                p.face([(x,d,h) for (x,d),h in zip(pts,(z,z,w,w))],'Riva')
    ob = p.draw('Canal bank',0,0,0)
    ob.data.attributes.new(name='Via',type='FLOAT',domain='POINT').data.foreach_set('value',[9.]*len(ob.data.vertices))
    q = city_parts()
    q.face([(*piano(u,v),-.17) for u,v in ((-48.,-1.05),(48.,-1.05),(48.,1.05),(-48.,1.05))],fosso)
    q.draw('Fosso',0,0,0)
    p = city_parts()
    for u0,u1,v0,v1,m in campi:
        for a,b in zip(tratti(u0,u1,3.),tratti(u0,u1,3.)[1:]):
            for c,e in zip(tratti(v0,v1,3.),tratti(v0,v1,3.)[1:]):
                pts = [piano(u,v) for u,v in ((a,c),(b,c),(b,e),(a,e))]
                if any(in_vista(x,d,2.6) for x,d in pts):
                    p.face([(x,d,.022) for x,d in pts],m)
    p.draw('Crop rotation',0,0,0)
    p = city_parts()
    p.face([(*piano(u,v),.03) for u,v in ((-STRADA,-60.),(STRADA,-60.),(STRADA,-1.7),(-STRADA,-1.7))],'Basolato')
    p.draw('Road bed',0,0,0)


suolo()


# ---------------------------------------------------------------------------------------------------------------------
group('10  •  Sant’Apollinare in Classe')


def volta(luce, u):
    """Height of the upper edge of an opening at u."""
    c, w, _, imposta, tondo = luce
    return imposta+(sqrt(max(0.,w*w/4-(u-c)**2)) if tondo else 0.)


def traforo(q, at, u0, u1, sotto, sopra, luci, m, spessore, *, dentro=None, passo=0., arco=8, tagli=(), altro=None, retro=None):
    """A wall with real openings. at(u, y, z) places a point, y runs into the wall. sopra may be a function of u.

    luci are (middle, width, sill, spring line, arched). passo cuts a curved wall into strips. altro takes the
    reveals into a batch of their own, retro is the finish of the inner face, for a wall that one can look through.
    """
    alto, r_ = sopra if callable(sopra) else lambda u: sopra, altro or q

    def piano_(points, m):
        q.face([at(u,0.,z) for u,z in points],m)
        if retro:
            r_.face([at(u,spessore,z) for u,z in points][::-1],retro)
    segni = {u0,u1,*tagli}
    if passo:
        n = ceil((u1-u0)/passo)
        segni.update(u0+(u1-u0)*i/n for i in range(n))
    for c,w,_,_,tondo in luci:
        segni.update(c-w/2*cos(pi*i/arco) for i in range(arco+1)) if tondo else segni.update((c-w/2,c+w/2))
    segni = sorted(segni)
    segni = [u for i,u in enumerate(segni) if i == 0 or u-segni[i-1] > 1e-4]
    for a,b in zip(segni,segni[1:]):
        luce = next((l for l in luci if abs((a+b)/2-l[0]) < l[1]/2),None)
        if not luce:
            piano_([(a,sotto),(b,sotto),(b,alto(b)),(a,alto(a))],m)
            continue
        p, r, s = volta(luce,a), volta(luce,b), luce[2]
        if s > sotto+.001:
            piano_([(a,sotto),(b,sotto),(b,s),(a,s)],m)
            r_.face([at(a,0.,s),at(b,0.,s),at(b,spessore,s),at(a,spessore,s)],dentro or m)
        if min(alto(a),alto(b)) > max(p,r)+.001:
            piano_([(a,p),(b,r),(b,alto(b)),(a,alto(a))],m)
        r_.face([at(a,0.,p),at(a,spessore,p),at(b,spessore,r),at(b,0.,r)],dentro or m)
    for c,w,s,imposta,_ in luci:
        l, r = c-w/2, c+w/2
        if not any(abs(e+f/2-l) < 1e-3 and g <= s and h >= imposta for e,f,g,h,_ in luci):
            r_.face([at(l,0.,s),at(l,spessore,s),at(l,spessore,imposta),at(l,0.,imposta)],dentro or m)
        if not any(abs(e-f/2-r) < 1e-3 and g <= s and h >= imposta for e,f,g,h,_ in luci):
            r_.face([at(r,spessore,s),at(r,0.,s),at(r,0.,imposta),at(r,spessore,imposta)],dentro or m)


def vetrata(q, at, luce, y, m='Alabastro', grata='Transenna', righe=4, arco=8):
    """The pane of an arched window with a lattice of stone in front of it."""
    c, w, s, imposta, tondo = luce
    giro = [(c+w/2*cos(pi*i/arco),imposta+w/2*sin(pi*i/arco)) for i in range(arco+1)] if tondo else [(c+w/2,imposta),(c-w/2,imposta)]
    q.face([at(u,y,z) for u,z in [(c-w/2,s),(c+w/2,s),*giro]],m)
    if grata:
        t = .024*w
        for u in (c-.17*w,c+.17*w):
            z = volta(luce,u)
            q.face([at(u-t,y-.05,s),at(u+t,y-.05,s),at(u+t,y-.05,z),at(u-t,y-.05,z)],grata)
        for i in range(righe):
            z = s+(imposta-s)*(i+.86)/righe
            q.face([at(c-w/2,y-.06,z-t),at(c+w/2,y-.06,z-t),at(c+w/2,y-.06,z+t),at(c-w/2,y-.06,z+t)],grata)


def ghiera(q, at, luce, largo, sporge, m, n=10, gambe=0.):
    """A raised band round the arch of an opening. gambe lets it run down the sides."""
    c, w, _, imposta, _ = luce
    r, R = w/2, w/2+largo
    giro = [(c+R,imposta-gambe,c+r,imposta-gambe)] if gambe else []
    giro += [(c+R*cos(pi*i/n),imposta+R*sin(pi*i/n),c+r*cos(pi*i/n),imposta+r*sin(pi*i/n)) for i in range(n+1)]
    giro += [(c-R,imposta-gambe,c-r,imposta-gambe)] if gambe else []
    for (a,b,e,f),(s,t,g,h) in zip(giro,giro[1:]):
        q.face([at(e,-sporge,f),at(a,-sporge,b),at(s,-sporge,t),at(g,-sporge,h)],m)
        q.face([at(a,-sporge,b),at(a,0.,b),at(s,0.,t),at(s,-sporge,t)],m)
        q.face([at(e,0.,f),at(e,-sporge,f),at(g,-sporge,h),at(g,0.,h)],m)


def lesena(q, at, u, w, z0, z1, sporge, m):
    """A flat pilaster strip. z1 may be a pair when its top follows a slope."""
    a, b = z1 if isinstance(z1,tuple) else (z1,z1)
    l, r = u-w/2, u+w/2
    q.face([at(l,-sporge,z0),at(r,-sporge,z0),at(r,-sporge,b),at(l,-sporge,a)],m)
    q.face([at(l,0.,z0),at(l,-sporge,z0),at(l,-sporge,a),at(l,0.,a)],m)
    q.face([at(r,-sporge,z0),at(r,0.,z0),at(r,0.,b),at(r,-sporge,b)],m)
    q.face([at(l,-sporge,a),at(r,-sporge,b),at(r,0.,b),at(l,0.,a)],m)


def fascione(q, at, u0, u1, z, h, sporge, m, sotto=0., salita=(0.,0.)):
    """A projecting band along a wall, level or along a slope."""
    a, b = z+salita[0], z+salita[1]
    q.face([at(u0,-sporge,a),at(u1,-sporge,b),at(u1,-sporge,b+h),at(u0,-sporge,a+h)],m)
    q.face([at(u0,-sotto,a),at(u1,-sotto,b),at(u1,-sporge,b),at(u0,-sporge,a)],m)
    q.face([at(u0,-sporge,a+h),at(u1,-sporge,b+h),at(u1,0.,b+h),at(u0,0.,a+h)],m)
    q.face([at(u0,0.,a),at(u0,-sporge,a),at(u0,-sporge,a+h),at(u0,0.,a+h)],m)
    q.face([at(u1,-sporge,b),at(u1,0.,b),at(u1,0.,b+h),at(u1,-sporge,b+h)],m)


def dentelli(q, at, u0, u1, z, h, passo, sporge, m, salita=(0.,0.)):
    """Bricks set on edge below a cornice."""
    n = max(1,round((u1-u0)/passo))
    for i in range(n):
        a, b = u0+(u1-u0)*(i+.25)/n, u0+(u1-u0)*(i+.75)/n
        y, w = (z+salita[0]+(salita[1]-salita[0])*(c-u0)/(u1-u0) for c in (a,b))
        q.face([at(a,-sporge,y),at(b,-sporge,w),at(b,-sporge,w+h),at(a,-sporge,y+h)],m)
        q.face([at(a,0.,y),at(b,0.,w),at(b,-sporge,w),at(a,-sporge,y)],m)
        q.face([at(b,-sporge,w),at(b,0.,w),at(b,0.,w+h),at(b,-sporge,w+h)],m)
        q.face([at(a,0.,y),at(a,-sporge,y),at(a,-sporge,y+h),at(a,0.,y+h)],m)


def falda(q, a, b, c, d, m, t=.22, sotto='Legno'):
    """A slope of the roof through its four corners, eaves first, as a slab with a visible edge."""
    down = lambda p: (p[0],p[1],p[2]-t)
    q.face([a,b,c,d],m)
    q.face([down(d),down(c),down(b),down(a)],sotto)
    for p,r in ((a,b),(b,c),(c,d),(d,a)):
        q.face([down(p),down(r),r,p],m)


NAVATA, LUNGA, LATO, ARDICA = 7.7, 57., 15.3, 6.6      # half the nave, its length, half the church, depth of the porch
GRONDA, COLMO = 16.6, 20.8
CAMPATE = 13


def colonnina(q, u, v, z0, z1, r=.13, m='Marmo'):
    """A slender marble column with base and impost block."""
    lathe(q,u,v,[(z0,1.7*r),(z0+.14,1.7*r),(z0+.2,1.1*r),(z1-.42,r),(z1-.34,1.2*r),(z1-.2,1.9*r)],m,8)
    q.block(u,v,z1-.1,4.2*r,.62,.2,m)


def basilica():
    p = city_parts()
    q = Posto(p,*piano(*CHIESA),0.,griglia,KC)
    fronte = lambda u,y,z: (u,y,z)
    # The front of the nave: two broad strips, three arches on marble columns, a stepped cornice along the gable.
    colmo = lambda u: GRONDA+.75+(COLMO-GRONDA)*(1.-abs(u)/NAVATA)
    luci = [(1.72*i,1.36,10.3,13.35,True) for i in (-1,0,1)]
    traforo(q,fronte,-NAVATA,NAVATA,0.,colmo,luci+[(s*.86,.3601,10.3,12.95,False) for s in (-1,1)],'Mattone classense',.75,tagli=(0.,),dentro='Mattone in ombra')
    for luce in luci:
        vetrata(q,fronte,luce,.62,'Vetro ambrato',grata='Ferro')
        ghiera(q,fronte,luce,.32,.18,'Mattone chiaro',10)
    # The putlog holes run in courses above the three-light window.
    for z,n in ((15.,5),(17.2,3)):
        for i in range(-n,n+1):
            q.block(1.14*i,-.018,z,.2,.062,.21,'Mattone in ombra')
    for s in (-1,1):
        colonnina(q,s*.86,.34,10.3,13.15)
        q.block(s*2.72,.34,13.1,.36,.7,.22,'Marmo')
        lesena(q,fronte,s*(NAVATA-.85),1.7,0.,tuple(colmo(s*(NAVATA-.85)+t*.85)-.62 for t in (-1,1)),.34,'Mattone classense')
        for z,h,o in ((-.62,.3,.48),(-.32,.32,.68)):
            u0, u1 = (-NAVATA-.02,0.) if s < 0 else (0.,NAVATA+.02)
            fascione(q,fronte,u0,u1,0.,h,o,'Mattone chiaro',salita=(colmo(u0)+z,colmo(u1)+z))
        u0, u1 = (-NAVATA,0.) if s < 0 else (0.,NAVATA)
        dentelli(q,fronte,u0+.05,u1-.05,0.,.26,.52,.22,'Mattone chiaro',(colmo(u0)-.9,colmo(u1)-.9))
        # Tiles cap the gable.
        a, b = (s*(NAVATA+.1),colmo(NAVATA)-.02), (0.,colmo(0.)-.02)
        corners = [(a[0],-.68,a[1]+.03),(a[0],.7,a[1]+.03),(b[0],.7,b[1]+.03),(b[0],-.68,b[1]+.03)]
        falda(q,*(corners[::-1] if s > 0 else corners),'Coppi antichi',.16,'Mattone chiaro')
    fascione(q,fronte,-2.95,2.95,9.98,.32,.36,'Marmo')
    fascione(q,fronte,-2.85,2.85,9.81,.17,.21,'Mattone in ombra')
    q.face([(-NAVATA,.76,10.),(NAVATA,.76,10.),(NAVATA,.76,colmo(NAVATA)-.1),(0.,.76,colmo(0.)-.1),(-NAVATA,.76,colmo(NAVATA)-.1)][::-1],'Mattone classense')
    # The fronts of the aisles, half hidden by the porch.
    for s in (-1,1):
        alto = lambda u: 12.35-(abs(u)-NAVATA)*.46
        a, b = sorted((s*NAVATA,s*LATO))
        q.face([(a,.05,0.),(b,.05,0.),(b,.05,alto(b)),(a,.05,alto(a))],'Mattone classense')
        fascione(q,lambda u,y,z: (u,y+.05,z),a,b,0.,.36,.22,'Mattone chiaro',salita=(alto(a)-.36,alto(b)-.36))
    # Two roofs in steps.
    for s in (-1,1):
        z = GRONDA+.62
        eave = [(s*(NAVATA+.62),.72,GRONDA+.3),(s*(NAVATA+.62),LUNGA+.3,GRONDA+.3)]
        top = [(0.,LUNGA+.3,COLMO+.34),(0.,.72,COLMO+.34)]
        falda(q,*((eave+top) if s > 0 else [eave[1],eave[0],top[1],top[0]]),'Coppi antichi')
        eave = [(s*(LATO+.6),.12,8.3),(s*(LATO+.6),LUNGA,8.3)]
        top = [(s*NAVATA,LUNGA,11.95),(s*NAVATA,.12,11.95)]
        falda(q,*((eave+top) if s > 0 else [eave[1],eave[0],top[1],top[0]]),'Coppi antichi')
    for i in range(54):
        a=.75+(LUNGA-.45)*i/54
        q.tube((0.,a,COLMO+.38),(0.,a+(LUNGA-.45)/54,COLMO+.38),
               .24,'Coppi chiari' if i%4 else 'Coppi',.19,n=8)
    # The long sides: a blind arcade on flat strips, a window in every bay, a cornice of bricks on edge.
    passo = LUNGA/CAMPATE
    for s in (1,-1):
        for semi,z0,z1,sill,imposta,raggio in ((LATO,0.,8.2,2.9,5.05,1.5),(NAVATA,11.6,GRONDA,12.75,14.35,1.42)):
            lato = (lambda u,y,z,k=semi: (k-y,u,z)) if s > 0 else (lambda u,y,z,k=semi: (-k+y,LUNGA-u,z))
            fondo = lambda u,y,z: lato(u,y+.4,z)
            if s < 0:                    # nobody sees the north side
                q.face([lato(0.,0.,z0),lato(LUNGA,0.,z0),lato(LUNGA,0.,z1),lato(0.,0.,z1)],'Mattone classense')
                continue
            nicchie = [((i+.5)*passo,passo-.95,z0+(.5 if z0 == 0. else .02),imposta+.05,True) for i in range(CAMPATE)]
            traforo(q,lato,0.,LUNGA,z0,z1,[(c,w,a,z1-1.15-w/2,True) for c,w,a,b,_ in nicchie],'Mattone classense',.4,arco=10,dentro='Mattone in ombra')
            finestre = [(c,raggio+.24,sill-.19,imposta,True) for c,*_ in nicchie]
            traforo(q,fondo,0.,LUNGA,z0,z1-.6,finestre,'Mattone classense',.5,dentro='Mattone in ombra')
            for i,luce in enumerate(finestre):
                vetrata(q,fondo,luce,.45,'Vetro ambrato' if (i+sill)%4<2 else 'Alabastro',grata='Ferro')
                ghiera(q,fondo,luce,.26,.13,'Mattone chiaro',8)
                u=luce[0]
                fascione(q,fondo,u-1.15,u+1.15,sill-.42,.23,.29,'Pietra')
            fascione(q,lato,0.,LUNGA,z1-.38,.38,.48,'Mattone in ombra')
            fascione(q,lato,0.,LUNGA,z1-.86,.16,.17,'Mattone in ombra')
            dentelli(q,lato,0.,LUNGA,z1-.7,.32,.56,.3,'Mattone chiaro')
    # The end of the nave with the apse. Only the last tab sees a corner of it.
    q.face([(NAVATA,LUNGA,0.),(-NAVATA,LUNGA,0.),(-NAVATA,LUNGA,GRONDA),(0.,LUNGA,COLMO),(NAVATA,LUNGA,GRONDA)],'Mattone classense')
    for s in (-1,1):
        a, b = sorted((s*NAVATA,s*LATO))
        q.face([(b,LUNGA,0.),(a,LUNGA,0.),(a,LUNGA,11.7 if s > 0 else 8.2),(b,LUNGA,8.2 if s > 0 else 11.7)],'Mattone classense')
        q.block(s*11.6,LUNGA+3.,4.2,6.6,6.,8.4,'Mattone classense')
        lathe(q,s*11.6,LUNGA+3.,[(8.4,5.),(10.6,.1)],'Coppi antichi',4,pi/4)
    lathe(q,0.,LUNGA,[(0.,6.),(12.4,6.)],'Mattone classense',10,pi/10)
    lathe(q,0.,LUNGA,[(12.4,6.5),(12.6,6.5),(15.8,.1)],'Coppi antichi',10,pi/10)
    # The porch across the whole width: arched windows in pairs between flat strips, the door in the middle.
    ardica = lambda u,y,z: (u,y-ARDICA,z)
    mezza = LATO+.7
    assi = 4.9,8.75,12.6
    luci = [(s*(a+t*.74),1.22,1.5,3.25,True) for s in (-1,1) for a in assi for t in (-1,1)]
    porta = 0.,2.7,.0,3.2,True
    traforo(q,ardica,-mezza,mezza,0.,5.6,luci+[porta]+[(s*a,.2601,1.5,2.95,False) for s in (-1,1) for a in assi],'Mattone classense',.6,dentro='Mattone in ombra')
    for luce in luci:
        vetrata(q,ardica,luce,.54,'Vetro ambrato' if abs(luce[0])<6 else 'Alabastro',grata='Ferro',righe=3)
    for s in (-1,1):
        for a in assi:
            colonnina(q,s*a,-ARDICA+.3,1.5,3.12,.1)
            ghiera(q,ardica,(s*a,2.9,0.,3.42,True),.24,.145,'Mattone in ombra',12,gambe=1.92)
            fascione(q,ardica,s*a-1.5,s*a+1.5,1.23,.27,.26,'Marmo')
            fascione(q,ardica,s*a-1.5,s*a+1.5,.96,.27,.17,'Mattone in ombra')
        a,b=sorted((s*1.75,s*mezza))
        fascione(q,ardica,a,b,0.,.38,.24,'Pietra')
        for u in (2.85,6.82,10.68,mezza-.45):
            lesena(q,ardica,s*u,.9,0.,4.95,.2,'Mattone classense')
        q.block(s*1.55,-ARDICA-.05,1.6,.42,.5,3.2,'Marmo')
        q.block(s*.68,-ARDICA+.52,1.55,1.3,.1,3.1,'Portone')
        for i in range(3):
            q.block(s*.68,-ARDICA+.46,.62+i*.96,.98,.05,.72,'Legno')
        # The narrow ends.
        side = (lambda u,y,z: (mezza-y,u-ARDICA,z)) if s > 0 else (lambda u,y,z: (-mezza+y,-u,z))
        alto = (lambda u: 5.6+2.6*u/ARDICA) if s > 0 else (lambda u: 8.2-2.6*u/ARDICA)
        luce = 3.3,2.2,1.5,3.1,True
        traforo(q,side,0.,ARDICA,0.,alto,[luce],'Mattone classense',.5)
        vetrata(q,side,luce,.4,righe=3)
        ghiera(q,side,luce,.26,.07,'Mattone chiaro',10)
    ghiera(q,ardica,porta,.42,.3,'Marmo',12)
    ghiera(q,ardica,(0.,3.54,0.,3.2,True),.17,.12,'Mattone in ombra',12)
    q.face([(1.35*cos(pi*i/12),-ARDICA+.44,3.2+1.35*sin(pi*i/12)) for i in range(13)],'Alabastro')
    q.block(0.,-ARDICA+.3,3.14,2.7,.4,.24,'Marmo')
    q.block(0.,-ARDICA-.6,.09,4.4,1.3,.18,'Pietra')
    fascione(q,ardica,-mezza,mezza,5.22,.38,.45,'Mattone in ombra')
    dentelli(q,ardica,-mezza,mezza,4.96,.26,.5,.24,'Mattone chiaro')
    falda(q,(-mezza-.4,-ARDICA-.75,5.62),(mezza+.4,-ARDICA-.75,5.62),(mezza+.4,-.02,8.55),(-mezza-.4,-.02,8.55),'Coppi antichi',.2)
    for i in range(90):
        u=(i-44.5)*(2*mezza+.8)/90
        q.tube((u,-ARDICA-.83,5.61),(u,-ARDICA-.27,5.84),.123,'Coppi chiari' if i%3 else 'Coppi',.096,n=6)
    p.draw('Sant’Apollinare in Classe',0,0,0)


basilica()


def liscia(ob):
    """Round walls: weld the strips and let the light run over them."""
    shape = bmesh.new()
    shape.from_mesh(ob.data)
    bmesh.ops.remove_doubles(shape,verts=shape.verts,dist=2e-4)
    for face in shape.faces:
        face.smooth = True
    shape.to_mesh(ob.data)
    shape.free()
    return ob


TORRE = -20.6,13.4              # on the plan of the basilica, clear of the north aisle
RAGGIO = 3.2


def campanile():
    """The round bell tower: slits below, then single, paired and triple openings, wider from storey to storey."""
    x, d = Posto(None,*piano(*CHIESA),0.,griglia,KC).point(*TORRE)[:2]
    muro, resto, tetto = city_parts(), city_parts(), city_parts()
    q, r = Posto(muro,x,d,0.,griglia,KC), Posto(resto,x,d,0.,griglia,KC)
    giro = tau*RAGGIO

    def tondo(u, y, z):
        a = u/RAGGIO-1.25*pi
        return (RAGGIO-y)*cos(a), (RAGGIO-y)*sin(a), z
    piani = [(5.2,6.5,.42,1), (9.3,10.9,.78,1), (13.6,15.4,1.,1), (17.9,19.9,.98,2), (22.3,24.4,1.08,2), (26.8,29.,.92,3), (31.3,33.7,1.,3)]
    luci, colonne = [], []
    for sill,imposta,w,n in piani:
        for k in range(4):
            c = giro*(k+.5)/4
            for i in range(n):
                luci.append((c+(i-(n-1)/2)*(w+.24),w,sill,imposta,True))
            for i in range(n-1):
                luci.append((c+(i-(n-2)/2)*(w+.24),.2401,sill,imposta-.4,False))
                colonne.append((c+(i-(n-2)/2)*(w+.24),sill,imposta-.2))
    basso = 0.
    for i,(sill,imposta,w,n) in enumerate(piani):
        cima = 36.2 if i == len(piani)-1 else sill+(piani[i+1][0]-sill)*.86
        here = [l for l in luci if basso < l[2] < cima]
        traforo(q,tondo,0.,giro,basso,cima,here,'Mattone classense',.95,passo=.52,arco=6,altro=r,dentro='Mattone in ombra' if i < 3 else 'Mattone classense',retro='Mattone in ombra')
        for luce in here:
            if luce[4]:
                ghiera(r,tondo,luce,.24 if n > 1 else .3,.06,'Mattone chiaro',8)
        for c,a,b in colonne:
            if basso < a < cima:
                px, py, _ = tondo(c,.42,0.)
                colonnina(r,px,py,a,b,.11)
        r.face([((RAGGIO-.94)*cos(tau*k/20),(RAGGIO-.94)*sin(tau*k/20),max(.1,sill-.5)) for k in range(20)],'Legno')
        if i:
            lathe(r,0.,0.,[(basso-.16,RAGGIO-.05),(basso-.12,RAGGIO+.12),(basso+.12,RAGGIO+.12),(basso+.16,RAGGIO-.05)],'Mattone chiaro',38,caps=False)
        basso = cima
    lathe(r,0.,0.,[(-.2,RAGGIO+.32),(1.5,RAGGIO+.3),(1.75,RAGGIO-.05)],'Mattone classense',38,caps=False)
    for i in range(38):                       # a cornice of bricks on edge, then the shallow cone of tiles
        a = tau*i/38
        Posto(r,(RAGGIO+.08)*cos(a),(RAGGIO+.08)*sin(a),35.35,a).block(0.,0.,0.,.36,.27,.4,'Mattone chiaro')
    lathe(r,0.,0.,[(35.55,RAGGIO-.05),(35.6,RAGGIO+.3),(35.95,RAGGIO+.36),(36.2,RAGGIO+.36),(36.2,RAGGIO-.4)],'Mattone chiaro',38,caps=False)
    lathe(Posto(tetto,x,d,0.,griglia,KC),0.,0.,[(36.18,RAGGIO+.3),(36.2,RAGGIO+.68),(36.42,RAGGIO+.66),(38.55,.12)],'Coppi antichi',30,caps=False)
    lathe(r,0.,0.,[(38.4,.3),(38.75,.3),(38.95,.12),(39.05,.2),(39.2,.05)],'Marmo',8)
    r.block(0.,0.,39.75,.1,.1,1.3,'Ferro')
    r.block(0.,0.,39.95,.7,.1,.1,'Ferro')
    liscia(muro.draw('Campanile',0,0,0))
    resto.draw('Campanile • trifore',0,0,0)
    tetto.draw('Campanile • tetto',0,0,0)


campanile()


# ---------------------------------------------------------------------------------------------------------------------
group('11  •  Classe romana')
scavo = Random(7)
surface('Malta','d8c8ac',.9,texture=('b9a588',(3.,3.,3.),.014))


def muretto(q, a, b, alto, spesso=.26, m='Rudere', cima='Malta', passo=.42):
    """A foundation wall whose courses have crumbled to different heights. The top is capped with mortar."""
    l = hypot(b[0]-a[0],b[1]-a[1])
    f = Posto(q,a[0],a[1],0.,atan2(b[1]-a[1],b[0]-a[0]))
    n, t = max(1,round(l/passo)), spesso/2
    alti, h = [], alto
    for _ in range(n):
        h = min(1.45*alto,max(.45*alto,h+alto*scavo.choice((-.3,-.16,0.,0.,.14,.28))))
        alti.append(round(h/.05)*.05+.002*scavo.randint(0,4))
    for i,h in enumerate(alti):
        u, v = l*i/n, l*(i+1)/n
        f.face([(u,-t,-.05),(v,-t,-.05),(v,-t,h),(u,-t,h)],m)
        f.face([(v,t,-.05),(u,t,-.05),(u,t,h),(v,t,h)],m)
        f.face([(u,-t,h),(v,-t,h),(v,t,h),(u,t,h)],cima)
        k = alti[i+1] if i+1 < n else -.05
        if abs(k-h) > .001:
            w = [(v,-t,min(h,k)),(v,t,min(h,k)),(v,t,max(h,k)),(v,-t,max(h,k))]
            f.face(w if h > k else w[::-1],m)
    f.face([(0.,t,-.05),(0.,-t,-.05),(0.,-t,alti[0]),(0.,t,alti[0])],m)


def pilastro(q, u, v, h, w=.36, m='Rudere'):
    q.block(u,v,h/2-.03,w,w,h+.06,m)
    q.face([(u-w/2-.02,v-w/2-.02,h+.004),(u+w/2+.02,v-w/2-.02,h+.004),(u+w/2+.02,v+w/2+.02,h+.004),(u-w/2-.02,v+w/2+.02,h+.004)],'Malta')


def tronco(q, u, v, h, r=.13, capitello=False):
    """What is left of a marble column, on its square base."""
    q.block(u,v,.05,3.*r,3.*r,.12,'Pietra')
    rows = [(.11,1.35*r),(.16,1.35*r),(.2,1.08*r),(h,.98*r)]
    if capitello:
        rows += [(h+.03,1.15*r),(h+.12,1.25*r),(h+.24,1.75*r),(h+.3,1.75*r)]
    lathe(q,u,v,rows,'Marmo',10)


def rovine():
    """Store rooms, porticoes and a chapel of the harbour town on both sides of its paved street."""
    p = city_parts()
    q = Posto(p,*PONTE,0.,griglia)
    for k,(u0,u1,v0,v1) in enumerate(ROVINE):
        h = (.42,.34,.46,.4,.3,.5,.36)[k]
        lato = u0 if u0 > 0 else u1             # the wall along the street, with a doorway
        fuori = u1 if u0 > 0 else u0
        c = .5*(v0+v1)+scavo.uniform(-.5,.5)
        muretto(q,(lato,v0),(lato,c-.42),h)
        muretto(q,(lato,c+.42),(lato,v1),h)
        muretto(q,(fuori,v0),(fuori,v1),1.12*h)
        a, b = min(lato,fuori)+.14, max(lato,fuori)-.14
        for v in (v0+.13,v1-.13):
            muretto(q,(a,v),(b,v),1.05*h)
        q.face([(lato-.13,c-.42,.05),(lato+.13,c-.42,.05),(lato+.13,c+.42,.05),(lato-.13,c+.42,.05)],'Pietra')
    for u,v0,v1 in ((3.3,-16.4,-12.4),(-4.6,-19.4,-14.2)):        # cross walls
        muretto(q,(u,v0+.1),(u,v1-.1),.33,.22)
    for i in range(3):
        for u in (3.2,4.9):
            pilastro(q,u,-6.4+1.1*i,(.52,.3,.42,.64,.36,.5)[2*i+(u > 4.)])
    for i in range(4):
        for u in (-6.3,-3.1):
            pilastro(q,u,-18.7+1.3*i,(.34,.6,.44,.3,.56,.4,.7,.36)[2*i+(u > -4.)])
    for i in range(5):                          # a portico along the street
        tronco(q,-2.5,-7.55+.98*i,(1.15,.42,1.62,.7,1.5)[i],.12,i in (2,4))
    for i,(u,v,a) in enumerate(((-5.2,-5.4,.5),(-4.4,-6.6,1.9),(3.9,-14.,.9))):       # fallen drums
        f = Posto(q,u,v,.15,a)
        f.tube((-.42,0.,0.),(.42,0.,0.),.13,'Marmo',n=10)
    # A chapel with its apse and a floor of mosaic.
    n = 9
    for i in range(n):
        a, b = -pi/2+pi*i/n, -pi/2+pi*(i+1)/n
        muretto(q,(5.42+1.05*cos(a),-9.75+1.05*sin(a)),(5.42+1.05*cos(b),-9.75+1.05*sin(b)),.4,.22,passo=1.)
    p.draw('Classe • rovine',0,0,0)


rovine()


def mosaico(name):
    """A floor of small dark and pale stones: circles in squares, faded by the weather."""
    g = bd._Graph(surface(name,'e4d8c2',.8))
    P = g.node('NewGeometry').outputs['Position']
    a, b = (g.node('VectorMath',P,tuple(v),operation='DOT_PRODUCT').outputs['Value'] for v in (xyz(CU,SU,0.),xyz(-SU,CU,0.)))
    u, v = (g.math('SUBTRACT',g.math('PINGPONG',g.math('ADD',t,60.),.27),.135) for t in (a,b))
    r = g.math('SQRT',g.math('ADD',g.math('MULTIPLY',u,u),g.math('MULTIPLY',v,v)))
    segno = g.math('LESS_THAN',g.math('PINGPONG',r,.045),.016)
    logoro = g.node('MapRange',g.noise(2.6,3.),.36,.6,.25,.95).outputs[0]
    g.set(g.bs.inputs['Base Color'],g.blend(g.math('MULTIPLY',segno,logoro),g.blend(g.noise(5.,3.),color('d9c9ab'),color('efe4cf')),color('5b5350')))
    return name


mosaico('Mosaico')


def ponte():
    """A low brick bridge carries the street over the ditch to the meadow of the church."""
    dorso = lambda v: .035+.44*cos(pi/2*min(1.,abs(v)/2.3))**1.6
    q = Posto(p := city_parts(),*PONTE,0.,griglia)
    passi_ = tratti(-2.3,2.3,.23)
    for s in (-1,1):
        lato = (lambda u,y,z: (1.36-y,u,z)) if s > 0 else (lambda u,y,z: (-1.36+y,-u,z))
        traforo(q,lato,-2.3,2.3,-.42,lambda u: dorso(u)+.3,[(0.,1.2,-.42,-.2,True)],'Rudere',1.36,tagli=passi_,arco=10)
        ghiera(q,lato,(0.,1.2,-.42,-.2,True),.13,.03,'Mattone chiaro',12)
        for a,b in zip(passi_,passi_[1:]):
            x, y = s*1.36, s*1.18
            q.face([(y,a,dorso(a)+.3),(y,a,dorso(a)),(y,b,dorso(b)),(y,b,dorso(b)+.3)][::s],'Rudere')
            l, r = sorted((s*1.4,s*1.14))
            q.face([(l,a,dorso(a)+.35),(r,a,dorso(a)+.35),(r,b,dorso(b)+.35),(l,b,dorso(b)+.35)],'Pietra')
            for e in (l,r):
                w = [(e,a,dorso(a)+.29),(e,b,dorso(b)+.29),(e,b,dorso(b)+.35),(e,a,dorso(a)+.35)]
                q.face(w if e == r else w[::-1],'Pietra')
    for a,b in zip(passi_,passi_[1:]):
        q.face([(-1.18,a,dorso(a)),(1.18,a,dorso(a)),(1.18,b,dorso(b)),(-1.18,b,dorso(b))],'Basolato')
    for u in (-1.27,1.27):
        for v in (-2.36,2.36):
            q.block(u,v,.2,.32,.32,.5,'Pietra')
    p.draw('Ponticello',0,0,0)
    # Kerb stones along the street, sunk and tilted with the centuries.
    p = city_parts()
    q = Posto(p,*PONTE,0.,griglia)
    for u in (-STRADA-.07,STRADA+.07):
        v = -2.6
        while v > -52.:
            l = scavo.uniform(.5,.86)
            if in_vista(*piano(u,v)) and scavo.random() < .93:
                Posto(q,u+scavo.uniform(-.02,.02),v-l/2,.035,scavo.uniform(-.03,.03)).block(0.,0.,0.,.19,l-.05,.13+scavo.uniform(-.02,.03),'Pietra')
            v -= l
    p.draw('Strada • cordoli',0,0,0)
    p = city_parts()
    q = Posto(p,*PONTE,0.,griglia)
    q.face([(1.95,-11.35,.045),(5.12,-11.35,.045),(5.12,-8.1,.045),(1.95,-8.1,.045)],'Mosaico')
    p.draw('Classe • mosaico',0,0,0)


ponte()


# ---------------------------------------------------------------------------------------------------------------------
group('12  •  Chiosco')
for name,tone,rough in (('Riga verde','3f8f63',.55), ('Tela','f8f2e4',.75), ('Banco','e9c58f',.6), ('Lavagna','2e3634',.7), ('Acciaio','c2c8cb',.36), ('Gomma','2a2a2d',.75), ('Corallo','e2664c',.7), ('Persiana verde','4b7257',.6),
                        ('Rosso trattore','c8402c',.4), ('Crosta','e8c58c',.7)):
    surface(name,tone,rough)
for name,tone,glow in (('Globo','ffe6b0',5.2), ('Vano','ffd08a',1.6)):
    surface(name,tone,.35,glow=glow)
luci_ = []                      # (place, target or None, watts, size, tint) of the lamps that really shine


def ombrellone(q, u, v, r, m, k=1.):
    """A parasol with eight panels in turns, over a round table with stools."""
    q.vertical(u,v,0.,2.35*k,.035*k,'Legno chiaro',n=5)
    for i in range(8):
        a, b = tau*i/8, tau*(i+1)/8
        c, d = (u+r*cos(a),v+r*sin(a),1.98*k), (u+r*cos(b),v+r*sin(b),1.98*k)
        t = m if i%2 else 'Tela'
        q.face([c,d,(u,v,2.42*k)],t)
        q.face([(c[0],c[1],c[2]-.16*k),(d[0],d[1],d[2]-.16*k),d,c],t)
    lathe(q,u,v,[(.66*k,.44*k),(.71*k,.46*k)],'Tela',10)
    for i in range(4):
        a = tau*(i+.3)/4
        lathe(q,u+.78*k*cos(a),v+.78*k*sin(a),[(0.,.15*k),(.4*k,.17*k),(.44*k,.17*k)],('Riga verde','Legno chiaro')[i%2],6)


def chiosco(u, v, turn, k):
    """A kiosk for piadina: striped boards, a hatch with a warm light, an awning and tables in the shade."""
    p = city_parts()
    x, d = piano(u,v)
    q = Posto(p,x,d,.03,griglia+turn,k)
    w, l, h = 4.4, 2.7, 2.7
    q.block(0.,0.,.09,w+.3,l+.3,.18,'Pietra')
    n = 12
    vano = -1.5,1.5,1.05,2.12
    for i in range(n):                       # the boards of the front leave room for the hatch
        a, b, m = -w/2+w*i/n, -w/2+w*(i+1)/n, 'Riga verde' if i%2 else 'Tela'
        if a >= vano[0]-.01 and b <= vano[1]+.01:
            q.face([(a,-l/2,.18),(b,-l/2,.18),(b,-l/2,vano[2]),(a,-l/2,vano[2])],m)
            q.face([(a,-l/2,vano[3]),(b,-l/2,vano[3]),(b,-l/2,h),(a,-l/2,h)],m)
        else:
            q.face([(a,-l/2,.18),(b,-l/2,.18),(b,-l/2,h),(a,-l/2,h)],m)
        q.face([(b,l/2,.18),(a,l/2,.18),(a,l/2,h),(b,l/2,h)],m)
    for i in range(8):
        a, b, m = -l/2+l*i/8, -l/2+l*(i+1)/8, 'Riga verde' if i%2 else 'Tela'
        q.face([(w/2,a,.18),(w/2,b,.18),(w/2,b,h),(w/2,a,h)],m)
        q.face([(-w/2,b,.18),(-w/2,a,.18),(-w/2,a,h),(-w/2,b,h)],m)
    a, b, c, e = vano
    q.face([(a,-l/2+1.2,c),(b,-l/2+1.2,c),(b,-l/2+1.2,e),(a,-l/2+1.2,e)],'Vano')
    q.face([(a,-l/2,e),(b,-l/2,e),(b,-l/2+1.2,e),(a,-l/2+1.2,e)][::-1],'Tela')
    q.face([(a,-l/2,c),(b,-l/2,c),(b,-l/2+1.2,c),(a,-l/2+1.2,c)],'Banco')
    for s in (a,b):
        q.face([(s,-l/2,c),(s,-l/2+1.2,c),(s,-l/2+1.2,e),(s,-l/2,e)][::1 if s < 0 else -1],'Tela')
    q.block(0.,-l/2-.2,1.02,3.3,.44,.09,'Legno chiaro')
    for i,t in enumerate((-.9,-.5,.2,.7)):    # jars, a pile of piadine and the cook
        lathe(q,t,-l/2-.12,[(1.07,.09),(1.24,.1)] if i%2 else [(1.07,.17),(1.16,.17)],('Crosta','Corallo')[i%2],8)
    for t,m in ((-.45,'Corallo'),(.75,'Tela')):
        q.vertical(t,-l/2+.5,1.05,1.68,.19,m,.16,n=7)
        q.vertical(t,-l/2+.5,1.7,1.95,.11,'d79a78',.1,n=7)
        q.vertical(t,-l/2+.5,1.93,2.04,.13,'Tela',.12,n=7)
    q.block(0.,0.,h+.08,w+.5,l+.5,.17,'Tela')
    q.block(0.,0.,h+.2,w+.2,l+.2,.08,'Riga verde')
    q.vertical(1.5,.6,h+.2,h+1.1,.13,'Acciaio',n=8)
    q.vertical(1.5,.6,h+1.12,h+1.2,.22,'Acciaio',.05,n=8)
    for i in range(10):                      # the awning with its scalloped edge
        a, b, m = -1.9+.38*i, -1.52+.38*i, 'Tela' if i%2 else 'Riga verde'
        q.face([(a,-l/2-1.35,2.12),(b,-l/2-1.35,2.12),(b,-l/2-.02,2.62),(a,-l/2-.02,2.62)],m)
        q.face([(a,-l/2-1.35,2.12),(a+.03,-l/2-1.35,1.95),((a+b)/2,-l/2-1.35,1.88),(b-.03,-l/2-1.35,1.95),(b,-l/2-1.35,2.12)],m)
    for s in (-1,1):
        q.tube((s*1.88,-l/2-1.34,2.1),(s*1.88,-l/2-.02,2.1),.02,'Ferro',n=4)
    q.block(-1.86,-l/2-.05,1.55,.55,.07,.95,'Lavagna')
    for i in range(4):
        q.block(-1.86+(.05 if i%2 else -.03),-l/2-.09,1.84-.18*i,.32,.02,.035,'Tela')
    tavoli = [(-4.1,-2.3,1.35,'Riga verde'),(-1.5,-4.4,1.4,'Corallo'),(1.9,-4.1,1.35,'Riga verde'),(4.9,-3.,1.4,'Corallo'),(5.6,.9,1.3,'Riga verde')]
    for a,b,r,m in tavoli:
        ombrellone(q,a,b,r,m)
    pali = [(-5.6,-.8),(-4.,-5.4),(.2,-6.5),(4.8,-5.6),(7.,-1.2)]
    for a,b in pali:
        q.vertical(a,b,0.,3.1,.045,'Legno chiaro',n=5)
    catena = [(-w/2,-l/2,h+.1),*[(a,b,3.05) for a,b in pali],(w/2,-l/2,h+.1)]
    for (a,b,c),(e,f,g) in zip(catena,catena[1:]):        # a string of bulbs over the tables
        m = 9
        fune = [(a+(e-a)*i/m,b+(f-b)*i/m,c+(g-c)*i/m-1.6*(i/m)*(1-i/m)) for i in range(m+1)]
        for s,t in zip(fune,fune[1:]):
            q.tube(s,t,.012,'Ferro',n=3)
        for s in fune[1:-1]:
            lathe(q,s[0],s[1],[(s[2]-.17,.02),(s[2]-.09,.075),(s[2]-.01,.03)],'Globo',5)
    p.draw('Chiosco',0,0,0)
    luci_.append((q.point(0.,-l/2+.7,1.95),None,9.,.12,'ffc27a'))
    luci_.append((q.point(-1.6,-3.9,2.9),None,16.,.3,'ffcf93'))
    luci_.append((q.point(3.,-3.4,2.9),None,14.,.3,'ffcf93'))
    return q


banco = chiosco(4.1,7.1,.1,.52)


# ---------------------------------------------------------------------------------------------------------------------
group('13  •  Podere')
for name,tone,shade in (('Paglia','e2c274','b8944c'), ('Paglia in ombra','b9974f','92733a')):
    surface(name,tone,.92,texture=(shade,(6.,6.,6.),.02))
vetri = ('cool','smoke','cool','curtain','honey')
podere = Random(31)


def finestra(q, at, u, z, w, h, vetro=None, scuri='Persiana verde', bordo='Crema'):
    """A window set into the wall, with a pale surround and open shutters."""
    q.face([at(u-w/2-.12,-.03,z-.12),at(u+w/2+.12,-.03,z-.12),at(u+w/2+.12,-.03,z+h+.12),at(u-w/2-.12,-.03,z+h+.12)],bordo)
    q.face([at(u-w/2,-.045,z),at(u+w/2,-.045,z),at(u+w/2,-.045,z+h),at(u-w/2,-.045,z+h)],vetro or podere.choice(vetri))
    for a,b,c,d in ((-.035,.035,0.,h),(-w/2,w/2,.6*h,.66*h)):
        q.face([at(u+a,-.06,z+c),at(u+b,-.06,z+c),at(u+b,-.06,z+d),at(u+a,-.06,z+d)],'Crema')
    fascione(q,at,u-w/2-.18,u+w/2+.18,z-.22,.12,.14,'Pietra')
    if scuri:
        for s in (-1,1):
            lesena(q,at,u+s*(.75*w+.1),.5*w,z-.04,z+h+.04,.08,scuri)


def gelosia(q, at, u, z, w, h, n=6, m=5):
    """A lattice of bricks that lets the air through to the hay."""
    q.face([at(u-w/2,-.02,z),at(u+w/2,-.02,z),at(u+w/2,-.02,z+h),at(u-w/2,-.02,z+h)],'Ombra')
    for j in range(m+1):
        y = z+h*j/m
        fascione(q,at,u-w/2,u+w/2,y-.045,.09,.07,'Mattone chiaro')
    for j in range(m):
        for i in range(n):
            a = u-w/2+w*(i+(.3 if j%2 else .8))/n
            if a+.06 < u+w/2:
                y0, y1 = z+h*j/m+.045, z+h*(j+1)/m-.045
                q.face([at(a-.06,-.055,y0),at(a+.06,-.055,y0),at(a+.06,-.055,y1),at(a-.06,-.055,y1)],'Mattone chiaro')


def due_falde(q, w, l, z, alto, m, sporto=.6, muro=None):
    """A gabled roof with its ridge along u."""
    a, b = w/2+.45, l/2+sporto
    z0 = z-alto*sporto/(l/2)
    falda(q,(-a,-b,z0+.2),(a,-b,z0+.2),(a,0.,z+alto+.2),(-a,0.,z+alto+.2),m)
    falda(q,(a,b,z0+.2),(-a,b,z0+.2),(-a,0.,z+alto+.2),(a,0.,z+alto+.2),m)
    q.tube((-a,0.,z+alto+.2),(a,0.,z+alto+.2),.17,'Coppi chiari',n=6)
    for s in (-1,1):
        if muro:
            q.face([(s*w/2,-s*l/2,z-.02),(s*w/2,s*l/2,z-.02),(s*w/2,0.,z+alto)],muro)


def camino(q, u, v, z0, z1, m='Mattone chiaro'):
    q.block(u,v,(z0+z1)/2,.62,.62,z1-z0,m)
    q.block(u,v,z1+.08,.8,.8,.16,'Pietra')
    for s in (-1,1):
        q.block(u+s*.26,v,z1+.3,.12,.5,.3,m)
    q.block(u,v,z1+.5,.86,.86,.1,'Coppi')


def rotoballa(q, u, v, r=.72, turn=0., w=1.25, z=0.):
    f = Posto(q,u,v,z+r-.03,turn)
    f.tube((-w/2,0.,0.),(w/2,0.,0.),r,'Paglia',n=14)
    for s in (-1,1):
        for e,m in ((.98,'Paglia in ombra'),(.55,'Paglia')):
            f.face([(s*(w/2+(.01 if e > .6 else .02)),e*r*cos(tau*i/12),e*r*sin(tau*i/12)) for i in range(12)][::s],m)


def ruota(q, u, v, r, w, mozzo='Crema'):
    q.tube((u,v-w/2,r),(u,v+w/2,r),r,'Gomma',n=14)
    for s in (-1,1):
        q.face([(u+.55*r*cos(tau*i/10),v+s*(w/2+.012),r+.55*r*sin(tau*i/10)) for i in range(10)][::-s],mozzo)


def trattore(q):
    """A small red tractor, its nose along +u."""
    for s in (-1,1):
        ruota(q,-.75,s*.72,.74,.4)
        ruota(q,1.15,s*.62,.44,.26)
    q.block(.55,0.,.86,2.2,.62,.62,'Rosso trattore')
    q.block(1.68,0.,.84,.08,.5,.44,'Ferro')
    q.block(-.75,0.,.98,.9,.9,.3,'Rosso trattore')
    for s in (-1,1):
        q.block(-.75,s*.78,1.54,1.1,.44,.07,'Rosso trattore')
    q.block(-.72,0.,1.25,.44,.46,.12,'Ferro')
    q.block(-.95,0.,1.5,.09,.46,.5,'Ferro')
    q.tube((-.05,0.,1.1),(-.28,0.,1.48),.03,'Ferro',n=4)
    q.vertical(.95,.18,1.15,1.95,.045,'Ferro',n=6)
    for s in (-1,1):
        q.vertical(-1.05,s*.48,1.2,2.45,.035,'Ferro',n=4)
        q.vertical(.0,s*.48,1.1,2.45,.03,'Ferro',n=4)
    q.block(-.52,0.,2.49,1.3,1.2,.07,'Tela')


def casa_colonica(q):
    """A long farmhouse of Romagna: dwelling on the left, cowshed and hayloft on the right, all below one roof."""
    w, l, h = 17.6, 8.6, 6.1
    davanti = lambda u,y,z: (u,y-l/2,z)
    destra = lambda u,y,z: (w/2-y,u,z)
    archi = [(4.05,3.3,0.,2.35,True),(7.55,1.9,0.,2.35,True)]
    traforo(q,davanti,-w/2,w/2,0.,h,archi,'Ocra',.6,dentro='Mattone chiaro',tagli=(1.6,))
    q.face([(1.6,-l/2+3.6,0.),(w/2-.3,-l/2+3.6,0.),(w/2-.3,-l/2+3.6,4.1),(1.6,-l/2+3.6,4.1)],'Crema')
    q.face([(1.6,-l/2+.6,4.1),(w/2-.3,-l/2+.6,4.1),(w/2-.3,-l/2+3.6,4.1),(1.6,-l/2+3.6,4.1)][::-1],'Legno')
    for luce in archi:
        ghiera(q,davanti,luce,.3,.05,'Mattone chiaro',12,gambe=2.3)
    q.face([destra(-l/2,0.,0.),destra(l/2,0.,0.),destra(l/2,0.,h),destra(-l/2,0.,h)],'Ocra')
    q.face([(-w/2,l/2,0.),(-w/2,-l/2,0.),(-w/2,-l/2,h),(-w/2,l/2,h)],'Ocra')
    q.face([(w/2,l/2,0.),(-w/2,l/2,0.),(-w/2,l/2,h),(w/2,l/2,h)],'Ocra')
    for a,b in ((-w/2,-3.3),(-1.9,1.95)):
        fascione(q,davanti,a,b,0.,.5,.04,'Pietra')
    fascione(q,davanti,-w/2,w/2,3.24,.18,.07,'Mattone chiaro')
    for u in (-7.4,-4.9,-.6):
        finestra(q,davanti,u,1.25,.95,1.3)
    for u in (-7.4,-4.9,-2.6,-.4):
        finestra(q,davanti,u,4.05,.85,1.1)
    q.face([(-2.6-.62,-l/2-.03,0.),(-2.6+.62,-l/2-.03,0.),(-2.6+.62,-l/2-.03,2.45),(-2.6-.62,-l/2-.03,2.45)],'Crema')
    q.face([(-2.6-.48,-l/2-.05,.12),(-2.6+.48,-l/2-.05,.12),(-2.6+.48,-l/2-.05,2.3),(-2.6-.48,-l/2-.05,2.3)],'Portone')
    q.block(-2.6,-l/2-.3,.06,1.6,.6,.12,'Pietra')
    gelosia(q,davanti,4.05,4.15,2.5,1.25)
    gelosia(q,davanti,7.3,4.15,1.5,1.25,4)
    gelosia(q,destra,0.,3.9,2.4,1.3)
    finestra(q,destra,-2.6,1.2,.9,1.2,scuri=None)
    finestra(q,destra,2.2,1.2,.9,1.2,scuri=None)
    due_falde(q,w,l,h,2.3,'Coppi',muro='Ocra')
    camino(q,-5.6,1.1,h+1.2,h+3.2)
    camino(q,-.9,-1.2,h+1.2,h+2.9)
    # Hay and a cart in the shade of the arches.
    for i,(u,v) in enumerate(((3.4,-1.9),(4.9,-1.7),(7.4,-1.8))):
        rotoballa(q,u,v,.7,.2*i,1.2)
    # A pergola in front of the kitchen.
    for u in (-6.4,-4.4,-1.2):
        for v in (-l/2-2.7,):
            q.vertical(u,v,0.,2.55,.07,'Legno chiaro',n=5)
    for v in (-l/2-2.7,-l/2-1.35,-l/2-.1):
        q.tube((-6.8,v,2.6),(-.8,v,2.6),.05,'Legno chiaro',n=4)
    for i in range(6):
        q.tube((-6.6+1.12*i,-l/2-2.95,2.67),(-6.6+1.12*i,-l/2-.05,2.67),.035,'Legno chiaro',n=4)
    q.block(-3.6,-l/2-1.6,.78,3.2,.9,.07,'Tela')
    for s in (-1,1):
        q.block(-3.6,-l/2-1.6+s*.8,.44,3.,.3,.06,'Legno chiaro')
        q.block(-3.6+s*1.3,-l/2-1.6,.39,.1,.7,.76,'Legno')


def fienile(q):
    """An open barn on brick pillars, full of round bales."""
    w, l, h = 9.6, 6.4, 4.6
    for u in (-w/2+.3,0.,w/2-.3):
        for v in (-l/2+.3,l/2-.3):
            q.block(u,v,h/2,.6,.6,h,'Mattone chiaro')
    q.face([(-w/2+.6,l/2-.35,0.),(w/2-.6,l/2-.35,0.),(w/2-.6,l/2-.35,h),(-w/2+.6,l/2-.35,h)],'Mattone classense')
    for v in (-l/2+.3,l/2-.3):
        q.block(0.,v,h-.02,w-.14,.34,.36,'Legno')
    due_falde(q,w,l,h+.1,1.9,'Coppi chiari',muro='Legno')
    for z,row in enumerate(((-3.6,-2.2,-.8,.8,2.2,3.6),(-2.9,-1.5,1.5,2.9),(-2.2,2.2))):
        for u in row:
            rotoballa(q,u,.6,.72,pi/2+podere.uniform(-.06,.06),2.6,1.25*z)


def pozzo(q):
    lathe(q,0.,0.,[(0.,.72),(.85,.7),(.85,.52),(.3,.5)],'Mattone chiaro',12)
    lathe(q,0.,0.,[(.84,.78),(.95,.78)],'Pietra',12,caps=False)
    for s in (-1,1):
        q.vertical(s*.66,0.,.8,2.1,.06,'Legno',n=5)
    q.tube((-.8,0.,1.75),(.8,0.,1.75),.07,'Legno chiaro',n=6)
    falda(q,(-1.,-.8,2.),(1.,-.8,2.),(1.,0.,2.5),(-1.,0.,2.5),'Coppi',.1)
    falda(q,(1.,.8,2.),(-1.,.8,2.),(-1.,0.,2.5),(1.,0.,2.5),'Coppi',.1)
    lathe(q,.1,0.,[(1.1,.13),(1.4,.17)],'Acciaio',8)


def bucato(q, a, b, colori, alto=1.75):
    """Washing between two poles."""
    for u,v in (a,b):
        q.vertical(u,v,0.,alto+.1,.045,'Legno chiaro',n=5)
    q.tube((*a,alto),(*b,alto),.012,'Ferro',n=3)
    n = len(colori)
    for i,t in enumerate(colori):
        s, e = (i+.12)/n, (i+.86)/n
        g = podere.uniform(.6,1.1)
        (u0,v0),(u1,v1) = [(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k) for k in (s,e)]
        q.face([(u0,v0,alto-g),(u1,v1,alto-g),(u1,v1,alto),(u0,v0,alto)],t)


def gallina(q, u, v, turn, m='Tela', k=1.):
    f = Posto(q,u,v,0.,turn,k)
    f.tube((-.2,0.,.28),(.14,0.,.26),.12,m,.14,n=6)
    f.tube((-.18,0.,.3),(-.36,0.,.5),.08,m,.03,n=5)
    f.tube((.14,0.,.3),(.24,0.,.52),.08,m,.055,n=5)
    f.block(.25,0.,.6,.1,.03,.08,'Rosso trattore')
    for s in (-1,1):
        f.tube((0.,s*.05,.18),(0.,s*.05,0.),.015,'Crosta',n=3)


KP = .42
CASA_Q = Posto(None,*piano(9.35,-14.8),.0,griglia,KP)
FIENILE_Q = Posto(None,*piano(15.7,-19.4),.0,griglia-.5*pi+.06,KP)


def fattoria():
    p = city_parts()
    for fn,(u,v),turn,z in ((casa_colonica,(9.35,-14.8),0.,0.),(fienile,(15.7,-19.4),-.5*pi+.06,0.),(pozzo,(6.6,-18.6),.3,.0),(trattore,(12.3,-19.),2.7,.02)):
        fn(Posto(p,*piano(u,v),z,griglia+turn,KP))
    q = Posto(p,*piano(10.,-20.),.0,griglia,KP)
    for i,(u,v,t) in enumerate(((-5.5,1.7,.4),(-3.9,1.4,.1),(9.4,1.2,1.2))):
        rotoballa(q,u,v,.74,t)
    rotoballa(q,-4.7,1.6,.74,.25,1.25,1.24)
    bucato(q,(-9.6,3.4),(-5.4,4.4),('f8f2e4','e2664c','f8f2e4','6f9fc4','f1e0c0'))
    for i in range(11):
        gallina(q,podere.uniform(-2.4,3.2),podere.uniform(1.2,5.4),podere.uniform(0.,tau),('Tela','Coppi','Tela','Legno')[i%4],1.25)
    p.draw('Podere',0,0,0)
    # Round bales on the stubble.
    p = city_parts()
    r = Random(12)
    for i in range(60):
        u, v = r.uniform(15.4,42.), r.uniform(-58.,-28.)
        x, d = piano(u,v)
        if in_vista(x,d) and (u-15.)%4.2 > .9 and all(hypot(u-a,v-b) > 3.1 for a,b in balle):
            balle.append((u,v))
            rotoballa(Posto(p,x,d,.02,griglia,KP*1.15*grande(d)),0.,0.,.76,r.uniform(-.25,.25)+.5*pi*(r.random() < .3))
    p.draw('Rotoballe',0,0,0)


balle = []
fattoria()


# ---------------------------------------------------------------------------------------------------------------------
group('14  •  Museo')


def museo():
    """The former sugar factory: three tall brick gables towards us and a long wing with arched windows."""
    p = city_parts()
    q = Posto(p,k=.15)
    fronte = lambda u,y,z: (u,y,z)
    fine = lambda u,y,z: (56.-y,u,z)
    arretra = lambda s: (lambda u,y,z: (u,y+s,z))
    cotto, chiaro, tetto = 'Mattone classense', 'Mattone chiaro', 'Coppi antichi'

    def ala(u0, u1, n, h, colmo, y0, l, fino):
        """A stretch of the hall with n arched windows between flat strips."""
        w, at = (u1-u0)/n, arretra(y0)
        luci = [(u0+(i+.5)*w,.46*w,1.3,h-3.1-.23*w,True) for i in range(n)]
        traforo(q,at,u0,u1,0.,h,luci,cotto,.7,arco=6)
        for i,luce in enumerate(luci):
            vetrata(q,at,luce,.5,('smoke','honey','cool','smoke','curtain')[i*7%5],'Crema',4,6)
            ghiera(q,at,luce,.5,.14,chiaro,6)
        for i in range(n+1):
            lesena(q,at,min(u1-.45,max(u0+.45,u0+i*w)),.9,0.,h-.9,.3,cotto)
        fascione(q,at,u0,u1,h-.9,.9,.5,chiaro)
        a, b = y0-.9, y0+l/2
        falda(q,(u0-.4,a,h),(u1+.4,a,h),(u1+.4,b,colmo),(u0-.4,b,colmo),tetto,.3)
        falda(q,(u1+.4,y0+l+.9,h),(u0-.4,y0+l+.9,h),(u0-.4,b,colmo),(u1+.4,b,colmo),tetto,.3)
        for u in fino:
            q.face([(u,y0,0.),(u,y0+l,0.),(u,y0+l,h),(u,b,colmo-.1),(u,y0,h)][::1 if u > 0 else -1],cotto)

    ala(-34.,29.,14,8.6,12.4,3.,18.,())
    ala(-56.,-34.,4,11.2,15.6,1.,22.,(-56.,-34.))
    # Three gables side by side, each with one great window and a round one above it.
    for i in range(3):
        a, b = 29.+9.*i, 38.+9.*i
        c = (a+b)/2
        alto = lambda u,c=c: 12.6+4.6*(1.-abs(u-c)/4.5)
        luce = c,3.7,1.2,7.6,True
        traforo(q,fronte,a,b,0.,alto,[luce],cotto,.8,arco=8,tagli=(c,))
        vetrata(q,fronte,luce,.55,('honey','smoke','honey')[i],'Crema',5,8)
        ghiera(q,fronte,luce,.55,.16,chiaro,8,gambe=6.4)
        q.face([(c+.95*cos(tau*k/12),-.05,13.+.95*sin(tau*k/12)) for k in range(12)],'smoke')
        ghiera(q,fronte,(c,1.9,0.,13.,True),.35,.1,chiaro,8)
        for u in (a+.5,b-.5):
            lesena(q,fronte,u,1.,0.,12.4,.35,cotto)
        for s in (-1,1):
            u0, u1 = (a,c) if s < 0 else (c,b)
            fascione(q,fronte,u0,u1,-.7,.8,.55,chiaro,salita=(alto(u0),alto(u1)))
            falda(q,*([(b+.2,-.7,12.6),(b+.2,29.,12.6),(c,29.,17.3),(c,-.7,17.3)] if s > 0 else [(a-.2,29.,12.6),(a-.2,-.7,12.6),(c,-.7,17.3),(c,29.,17.3)]),tetto,.3)
        q.face([(b,29.,0.),(a,29.,0.),(a,29.,12.6),(c,29.,17.2),(b,29.,12.6)],cotto)
    luci = [(4.+5.25*i,2.5,1.3,7.2,True) for i in range(5)]
    traforo(q,fine,0.,29.,0.,12.4,luci,cotto,.7,arco=6)
    for i,luce in enumerate(luci):
        vetrata(q,fine,luce,.5,('smoke','honey','smoke','cool','honey')[i],'Crema',4,6)
        ghiera(q,fine,luce,.45,.14,chiaro,6)
    fascione(q,fine,0.,29.,11.7,.8,.5,chiaro)
    # The entrance of today: a plain canopy of steel and glass in front of the wing.
    q.block(12.,-2.4,4.4,17.,7.,.35,'Pietra')
    for u in (4.4,9.4,14.4,19.4):
        q.vertical(u,-5.4,0.,4.3,.14,'Acciaio',n=6)
    q.face([(4.,1.6,.1),(20.,1.6,.1),(20.,1.6,4.2),(4.,1.6,4.2)],'honey')
    x, d = piano(-23.4,31.)
    bd.put(p,'Museo',x,d,terra(d+1.)-.03,griglia,haze=.1,flood=.3)


museo()


# ---------------------------------------------------------------------------------------------------------------------
group('15  •  Campi')
for name,*rest in (('Grano lontano','eccb76','c89a46','a97c3c',.34), ('Girasoli lontani','f3c02e','9a8f2c','66752f',.5), ('Medica lontana','86ad50','587f39','5c6b33',.3),
                   ('Bietole','7ea450','557b39','9a7c58',.56), ('Arato','b58f6c','94704f','7f5f45',.44), ('Vigneto lontano','87a64e','5a7a38','bba070',.95), ('Fieno lontano','c9bd6c','a59a4e','8c8a44',.62)):
    filari(name,*rest,quota=.45,rotto=.45,grana=3.4,rilievo=.03,macchie=.12)
    bd._fade(material(name),ARIA,.12)
COLTURE = {'g':'Grano lontano','s':'Girasoli lontani','m':'Medica lontana','b':'Bietole','a':'Arato','v':'Vigneto lontano','f':'Fieno lontano'}
# The long, narrow fields of the Roman land survey: columns and rows of the plan with one crop each.
COLONNE = [-62.,-55.6,-49.4,-43.6,-37.8,-32.2,-26.6,-21.4,-16.4], [-31.8,-26.4,-21.6,-17.2,-12.8,-8.6,-4.6,-.8,3.,7.,11.3], [13.6,18.,22.8,28.,33.6,39.6]
FILE = [(9.4,17.6),(18.2,27.4)], [(38.6,48.4),(49.2,60.4),(61.2,76.)], [(8.,20.),(20.8,34.),(34.8,48.4),(49.2,62.),(62.8,78.)]
RACCOLTI = ['gmsvgbas','smvasgvm'], ['mgasvbgmsa','gbvmgasvbg','ambgvsmgab'], ['vgmsb','smgva','gvbms','masgb','bgmas']
lotti = [(a+.28,b-.28,v0,v1,COLTURE[c]) for us,vs,rows in zip(COLONNE,FILE,RACCOLTI) for (v0,v1),row in zip(vs,rows) for a,b,c in zip(us,us[1:],row)]


def appoderamento():
    p = city_parts()
    for u0,u1,v0,v1,m in lotti:
        us, vs = tratti(u0,u1,2.), tratti(v0,v1,2.)
        for a,b in zip(us,us[1:]):
            for c,e in zip(vs,vs[1:]):
                pts = [piano(u,v) for u,v in ((a,c),(b,c),(b,e),(a,e))]
                if max(d for _,d in pts) < DIPINTO+1. and any(in_vista(x,d,2.6) for x,d in pts):
                    p.face([(x,d,terra(d)+.03) for x,d in pts],m)
    p.draw('Crop rotation',0,0,0)


appoderamento()


def cascina(x, d, w, l, h, turn, muro, tetto, k, *, ala=True, seme=0):
    """A farmhouse in the middle distance, with a lower wing and a few windows."""
    p, r = city_parts(), Random(seme)
    q = Posto(p,k=k)
    for cu,cv,a,b,c in ((0.,0.,w,l,h),(.5*w+3.2,.6,6.8,.8*l,.56*h))[:2 if ala else 1]:
        f = Posto(q,cu,cv)
        for s in (-1,1):
            f.face([(-s*a/2,s*b/2,0.),(-s*a/2,-s*b/2,0.),(-s*a/2,-s*b/2,c),(-s*a/2,0.,c+.24*b),(-s*a/2,s*b/2,c)][::-1],muro)
            f.face([(s*a/2,s*b/2,0.),(-s*a/2,s*b/2,0.),(-s*a/2,s*b/2,c),(s*a/2,s*b/2,c)],muro)
            falda(f,(-s*(a/2+.5),-s*(b/2+.6),c-.2),(s*(a/2+.5),-s*(b/2+.6),c-.2),(s*(a/2+.5),0.,c+.25*b),(-s*(a/2+.5),0.,c+.25*b),tetto,.24)
        n = max(2,round(a/3.2))
        for i in range(n):
            u = -a/2+a*(i+.5)/n
            for z in (1.2,4.3)[:2 if c > 5. else 1]:
                f.face([(u-.62,-b/2-.04,z-.12),(u+.62,-b/2-.04,z-.12),(u+.62,-b/2-.04,z+1.5),(u-.62,-b/2-.04,z+1.5)],'Crema')
                f.face([(u-.46,-b/2-.07,z),(u+.46,-b/2-.07,z),(u+.46,-b/2-.07,z+1.36),(u-.46,-b/2-.07,z+1.36)],r.choice(('smoke','cool','honey','smoke','Persiana verde')))
        for v in (-.22*b,.22*b):
            f.face([(a/2+.05,v-.5,1.3),(a/2+.05,v+.5,1.3),(a/2+.05,v+.5,2.7),(a/2+.05,v-.5,2.7)],'smoke')
    q.block(-.2*w,.1*l,h+.24*l+.5,.9,.9,1.6,'Mattone chiaro')
    bd.put(p,'Cascina',x,d,terra(d)-.04,turn,haze=campagna.air(d),flood=.12)


CASCINE = [(9.3,25.,13.,8.4,6.4,griglia,'Ocra','Coppi',.17), (-3.1,30.5,12.,8.,6.2,griglia+.1,'Rosa','Coppi antichi',.15), (15.6,31.,15.,9.,6.6,griglia,'Crema','Coppi',.155),
           (-9.4,38.5,13.,8.,6.2,griglia,'Crema','Coppi chiari',.135), (21.2,19.,14.,8.6,6.4,griglia-.1,'Rosa','Coppi',.18), (-26.8,35.,13.,8.,6.,griglia,'Ocra','Coppi antichi',.14), (5.6,40.,12.,8.,6.,griglia+.12,'Ocra','Coppi antichi',.13)]
for i,c in enumerate(CASCINE):
    cascina(*c,seme=i)


# ---------------------------------------------------------------------------------------------------------------------
group('20  •  Alberi')
bosco = Random(45)
toni = ['2d4827','41652c','5b7d36','7a9840','9bae4e','24392a','31503a','486c43','5c8a4c','79a554','a6bd62','b7c184','38582f','688c3c','e9b95c','c9574a']
crowns = Batch([bd._fade(foliage('Foglia '+h,h),ARIA,.12) for h in toni])
twigs = city_parts()
for name,tone in (('Corteccia','6e5743'),('Corteccia di pino','8a6249')):
    surface(name,tone,.9)
    bd._fade(material(name),ARIA,.12)
CHIOME = {'pino':(12,1,13,2,3),'cipresso':(5,5,6,6,7),'pioppo':(1,2,2,3,9),'noce':(1,1,2,3,3),'tiglio':(1,2,3,4),'pesco':(7,8,9,10),'siepe':(1,1,2,3),'vite':(1,2,3,10),'canna':(8,9,10,11)}


def nucleo(x, d, rows, tone, n=8):
    """A dark core, so that no light shows through the leaves. rows are (z, r)."""
    giri = [[xyz(x+r*cos(tau*k/n),d+r*sin(tau*k/n),z) for k in range(n)] for z,r in rows]
    for a,b in zip(giri,giri[1:]):
        for k in range(n):
            crowns.face([a[k],a[(k+1)%n],b[(k+1)%n],b[k]],tone)
    crowns.face(giri[-1],tone)
    crowns.face(giri[0][::-1],tone)


def ciuffo(p, r, h, shade, n, leaf=1., extra=3):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+bosco.uniform(-.4,.4), bosco.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        tip = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(tip,1.08-leaf)
        mid, t = base.lerp(tip,.52)+up*.1*h*leaf, side*r*leaf*bosco.uniform(.2,.33)
        crowns.face([base,mid-t,tip,mid+t],bosco.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(extra):
            q = p.lerp(tip,bosco.uniform(.35,1.05))
            e = q+(out*.3+side*bosco.choice((-.42,.42))+up*bosco.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*bosco.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            crowns.face([q,m-w,e,m+w],bosco.choice(shade[1:] if u > -.1 else shade[:2]))


def pino(x, d, h, n=108, largo=.4):
    """An umbrella pine: a bare trunk that forks high up below a broad, flat crown."""
    z, a0, r = terra(d), bosco.uniform(0.,tau), h*largo*bosco.uniform(.93,1.07)
    lean = h*bosco.uniform(.02,.09)
    cx, cd = x+lean*cos(a0), d+lean*sin(a0)
    span = TreeSpan(x,d,z,crowns,twigs)
    fork = x+.6*lean*cos(a0), d+.6*lean*sin(a0), z+.56*h
    twigs.tube((x,d,z-.1),fork,.034*h,'Corteccia di pino',.023*h,7)
    for i in range(6):
        a, q = tau*i/6+a0, r*bosco.uniform(.45,.72)
        twigs.tube(fork,(cx+q*cos(a),cd+q*sin(a),z+.82*h),.014*h,'Corteccia di pino',.006*h,4)
    nucleo(cx,cd,[(z+h*t,r*w) for t,w in ((.74,.4),(.772,.85),(.835,.92),(.905,.68),(.95,.22))],0,10)
    for j in range(n):
        t, a = sqrt((j+.6)/n), 2.4*j+a0
        q = .93*r*t
        ciuffo(xyz(cx+q*cos(a),cd+q*sin(a),z+h*(.945-.15*t**2.5)+bosco.uniform(-.014,.014)*h),.155*r,.05*h,CHIOME['pino'],8,.9,3)
    span.finish()


def cipresso(x, d, h, n=230):
    """A slender cypress. Its leaves lie close and point up."""
    z, r, giro, b = terra(d), h*bosco.uniform(.082,.1), bosco.uniform(0.,tau), bosco.uniform(-.02,.02)*h
    span = TreeSpan(x,d,z,crowns,twigs)
    twigs.tube((x,d,z-.1),(x,d,z+.14*h),.02*h,'Corteccia',.016*h,5)
    profilo = lambda t: r*min(1.,(t+.05)/.2)**.6*(1.-max(0.,(t-.28)/.74)**1.7)+.006*h
    nucleo(x,d,[(z+h*(.07+.9*t),.84*profilo(t)) for t in (0.,.1,.3,.55,.78,.95)],5,7)
    for j in range(n):
        t = ((j+.5)/n)**.86
        a, q = 2.39996*j+giro, profilo(t)*bosco.uniform(.9,1.08)
        p = xyz(x+q*cos(a)+b*t*t,d+q*sin(a),z+h*(.05+.88*t))
        l, s = .105*h*bosco.uniform(.75,1.2)*(1.-.35*t), xyz(-sin(a),cos(a),0)*.021*h
        e = p+up*l+xyz(cos(a),sin(a),0)*l*bosco.uniform(.02,.2)
        m = p.lerp(e,.4)
        crowns.face([p,m-s,e,m+s],bosco.choice(CHIOME['cipresso']))
    span.finish()


def albero(x, d, h, shade, sprigs=20, n=10, spread=1., leaf=.8, crown=.32):
    """A round tree. crown is where the leaves begin, as a share of the height."""
    g = terra(d)
    span = TreeSpan(x,d,g,crowns,twigs)
    twigs.tube((x,d,g-.1),(x,d,g+(crown+.1)*h),.027*h,'Corteccia',.015*h,5)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+bosco.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), g+h*(crown+(.86-crown)*t)
        if j%2 == 0:
            twigs.tube((x,d,g+(crown+.04)*h),c,.011*h,'Corteccia',.004*h,3)
        k = h*bosco.uniform(.16,.2)*(18/sprigs)**.36
        ciuffo(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def pioppo(x, d, h, wide=.085, n=22):
    """A Lombardy poplar: a dense spindle of upright sprays round a dark core."""
    g, shade = terra(d), CHIOME['pioppo']
    span = TreeSpan(x,d,g,crowns,twigs)
    twigs.tube((x,d,g-.1),(x,d,g+.2*h),.022*h,'Corteccia',n=4)
    nucleo(x,d,[(g+z*h,t*wide/.066*h) for z,t in ((.07,.03),(.18,.055),(.45,.061),(.75,.04),(.95,.006))],1,6)
    for j in range(n):
        t, a = (j+.5)/n, 2.4*j
        w = h*wide*min(1.,4*(t+.05))*(1.04-t)**.45
        ciuffo(xyz(x+w*cos(a),d+w*sin(a),g+h*(.07+.86*t)),h*.05*(1.2-.7*t)*(wide/.066)**.6,h*.1,shade,6)
    span.finish()


def cespuglio(x, d, h, shade, n=6):
    for j in range(n):
        a = 2.4*j
        ciuffo(xyz(x+.44*h*sqrt(j/n)*cos(a),d+.3*h*sqrt(j/n)*sin(a),terra(d)+h*(.66-.42*j/n)),.34*h,.34*h,shade,8,.72,2)


def raccogli(name='Crown clusters'):
    """Hand the leaves collected so far to one object, so that no mesh grows too large."""
    global twigs
    twigs.draw(name+' • rami',0,0,0)
    twigs = city_parts()
    leaves = crowns.flush(name)
    if leaves:
        leaves['breeze'] = .3


def siepi():
    """Poplars and hedges on the borders of the far fields."""
    r = Random(77)
    piante = []
    for u,v0,v1,passo,h in ((-32.2,10.,27.,1.15,2.5),(-26.4,39.,60.,1.3,2.7),(-12.8,38.8,60.,1.25,2.6),(-4.6,40.,48.4,1.2,2.3),(-.8,49.4,60.,1.2,2.5),(3.,39.,60.4,1.25,2.7),(11.3,36.,60.,1.2,2.8),(-21.6,49.,60.,1.2,2.5)):
        v = v0
        while v < v1:
            piante.append((*piano(u+r.uniform(-.06,.06),v),h*r.uniform(.88,1.12),'pioppo'))
            v += passo*r.uniform(.92,1.08)
    for u0,u1,v,passo in ((-30.,-1.,48.8,1.3),(-60.,-22.,18.,1.1),(-31.,11.,60.8,1.1),(3.4,11.2,37.6,.9),(-62.,-16.5,27.9,1.2),(-31.6,-14.,38.1,1.)):
        u = u0
        while u < u1:
            if r.random() < .78:
                piante.append((*piano(u,v+r.uniform(-.1,.1)),r.uniform(.34,.62),'siepe'))
            if r.random() < .13:
                piante.append((*piano(u,v+r.uniform(-.1,.1)),r.uniform(1.,1.6),'noce'))
            u += passo*r.uniform(.5,1.1)
    for x,d,w,*_ in CASCINE:                    # shade round the farms
        for _ in range(7):
            piante.append((x+r.choice((-1,1))*r.uniform(1.6,2.8),d+r.uniform(-.6,1.8),r.uniform(1.1,1.9),r.choice(('noce','tiglio','pioppo','cipresso'))))
    for u in range(13):                         # young limes in front of the museum
        piante.append((*piano(-31.4+1.35*u,28.7),r.uniform(.95,1.15),'tiglio'))
    for x,d,h,kind in sorted(piante,key=lambda q: q[1]):
        if not in_vista(x,d,1.) or not 4. < d < DIPINTO-.4:
            continue
        if kind == 'pioppo':
            pioppo(x,d,h,n=18)
        elif kind == 'cipresso':
            cipresso(x,d,1.2*h,90)
        elif kind == 'siepe':
            cespuglio(x,d,h,CHIOME['siepe'],5)
        else:
            albero(x,d,h,CHIOME[kind],12,8,1.15,.86,.26)
    raccogli()


siepi()


def file_(a, b, passo, lungo='v'):
    """The middles of the rows that filari() paints with this distance between a and b."""
    o = CU*PONTE[0]+SU*PONTE[1] if lungo == 'v' else CU*PONTE[1]-SU*PONTE[0]
    return [passo*(k+.25)-o for k in range(floor((a+o)/passo)-1,ceil((b+o)/passo)+1) if a+.2*passo < passo*(k+.25)-o < b-.2*passo]


def viti():
    """Rows of vines with posts, wires and leaves down to the ground."""
    r, pali = Random(9), city_parts()
    for u in file_(7.6,34.,1.25):
        vs = [v for v in tratti(-11.6,-2.6,.3) if in_vista(*piano(u,v),.5)]
        if len(vs) < 6:
            continue
        a, b = vs[0], vs[-1]
        k = grande(piano(u,(a+b)/2)[1])
        for v in tratti(a,b,1.5):
            pali.vertical(*piano(u,v),0.,.74*k,.022,'Legno chiaro',n=4)
        for z in (.4,.66):
            pali.tube((*piano(u,a),z*k),(*piano(u,b),z*k),.008,'Ferro',n=3)
        for v in tratti(a+.3,b-.3,.9):
            x, d = piano(u,v)
            span = TreeSpan(x,d,0.,crowns,twigs)
            twigs.tube((x,d,-.05),(x,d,.42*k),.03,'Corteccia',.018,4)
            for _ in range(74):
                t = r.random()
                c = xyz(*piano(u+r.gauss(0.,.075),v+r.uniform(-.47,.47)),k*(.24+.56*t))
                s, m = r.uniform(0.,tau), r.uniform(.085,.14)*k
                o, w, g = xyz(cos(s),sin(s),r.uniform(-.5,.3)), xyz(-sin(s),cos(s),0.), r.uniform(-.25,.25)
                crowns.face([c-o*m*.7,c-w*m*.6+up*g*m,c+o*m*.8,c+w*m*.6-up*g*m],r.choice((1,1,2,2,3) if t < .5 else (2,3,3,4,10)))
            span.finish()
    pali.draw('Pali delle viti',0,0,0)


def pesche():
    """The peach orchard: low open trees with fruit among the leaves."""
    r = Random(10)
    for u in file_(-34.,-9.3,2.1):
        for v in tratti(-23.4,-3.6,1.86):
            x, d = piano(u+r.uniform(-.08,.08),v+r.uniform(-.1,.1))
            if not in_vista(x,d,1.):
                continue
            h = 1.38*grande(d)*r.uniform(.9,1.1)
            span = TreeSpan(x,d,0.,crowns,twigs)
            twigs.tube((x,d,-.05),(x,d,.3*h),.036*h,'Corteccia',.028*h,5)
            for j in range(5):
                a = tau*j/5+r.random()
                e = x+.27*h*cos(a), d+.27*h*sin(a), h*r.uniform(.56,.68)
                twigs.tube((x,d,.27*h),e,.022*h,'Corteccia',.008*h,4)
                for q in (e,(x+.13*h*cos(a+.6),d+.13*h*sin(a+.6),.76*h)):
                    ciuffo(xyz(*q),.2*h,.2*h,CHIOME['pesco'],9,.86,3)
                    for _ in range(r.randint(1,2)):
                        b, g = r.uniform(-pi,0.), .04*h
                        c = xyz(q[0]+.19*h*cos(b),q[1]+.19*h*sin(b),q[2]+r.uniform(-.1,.13)*h)
                        for f in (xyz(1.,0.,0.),xyz(0.,1.,0.)):
                            crowns.face([c-up*g,c+f*g*.8-up*g*.3,c+f*g*.7+up*g*.7,c-f*g*.7+up*g*.7,c-f*g*.8-up*g*.3],r.choice((14,14,15)))
            span.finish()


GIRASOLE = Batch([foliage('Girasole '+h,h) for h in ('4c7034','6f9440','8fb04f','f7b400','ffcc24','6b4424','96683a')])


def girasoli():
    """Sunflowers that turn their heads to us and to the evening sun."""
    r, n = Random(11), 0
    for u in file_(2.4,13.8,.62):
        for v in tratti(-60.,-23.,.5):
            x, d = piano(u+r.uniform(-.06,.06),v+r.uniform(-.1,.1))
            if not in_vista(x,d,.4) or d < -63.5:
                continue
            k = grande(d)
            h, c = .78*k*r.uniform(.86,1.12), xyz(x,d,0.)
            GIRASOLE.face([c-xyz(.016,0.,.03),c+xyz(.016,0.,-.03),c+up*h],0)
            for j in range(7):
                a, t = 2.4*j+r.uniform(-.3,.3), .2+.62*j/7
                o, s, p, l = xyz(cos(a),sin(a),-.12), xyz(-sin(a),cos(a),0.), c+up*h*t, .24*k*(1.1-.5*t)
                GIRASOLE.face([p,p+o*l*.5+s*l*.32+up*l*.12,p+o*l,p+o*l*.5-s*l*.32+up*l*.12],r.choice((0,1,1,2)))
            a, w = -pi/2+r.uniform(-.2,.75), .135*k*r.uniform(.88,1.12)
            o, s, q = xyz(cos(a),sin(a),.42), xyz(-sin(a),cos(a),0.), xyz(-.42*cos(a),-.42*sin(a),1.)
            m = c+up*h+o*.05*k
            for j in range(11):                  # petals, then the seeds
                b, e, g = tau*j/11, tau*(j+.46)/11, tau*(j-.46)/11
                GIRASOLE.face([m+(s*cos(g)+q*sin(g))*w*.38,m+(s*cos(e)+q*sin(e))*w*.38,m+(s*cos(b+.12)+q*sin(b+.12))*w*.98-o*.012,m+(s*cos(b-.12)+q*sin(b-.12))*w*.98-o*.012],3+j%2)
            GIRASOLE.face([m+(s*cos(tau*j/9)+q*sin(tau*j/9))*w*.46+o*.016 for j in range(9)],5)
            GIRASOLE.face([m+(s*cos(tau*j/7)+q*sin(tau*j/7))*w*.24+o*.024 for j in range(7)],6)
            n += 1
    ob = GIRASOLE.flush('Terrace flowers • girasoli')
    ob['breeze'] = .22
    print('GIRASOLI',n,flush=True)


PRATI = Batch([foliage('Campo '+h,h) for h in ('5f8638','83a548','a9b75c','d6301f','ef5636','f6efdc','ecc33e','6f7fc8')])


def erboso(u, v, margine=.16):
    """Open grass: neither road nor path, water, ruins, farmyard, field or church."""
    if abs(v) < RIVA+margine or v < 0 and abs(u) < STRADA+.24+margine:
        return False
    if any(a-margine < u < b+margine and c-margine < v < e+margine for a,b,c,e in (*ROVINE,AIA,*(f[:4] for f in campi),*(f[:4] for f in lotti))):
        return False
    if abs(u-CHIESA[0]) < 18.*KC+margine and CHIESA[1]-13.*KC-margine < v < CHIESA[1]+66.*KC or hypot(u+11.1,v-19.6) < 1.5:
        return False
    return min(float(lontano(u,v,ciclabile))-.62,float(lontano(u,v,sagrato))-.72) > margine and hypot(u-4.3,v-6.3) > 3.4


def papaveri():
    """Poppies, daisies and tufts of grass in the meadows, thicker in some places than in others."""
    r = Random(12)
    zone = [(-9.2,2.2,-27.,-1.4,3400,1.), (1.3,8.,-24.,-1.4,1700,1.), (-26.,11.,1.4,3.4,900,.8), (-9.4,8.,3.2,12.,1700,.8), (-9.2,2.2,-58.,-27.,2300,1.), (-17.,-9.,3.,16.,700,.7), (1.,11.,8.,15.,700,.7)]
    for u0,u1,v0,v1,n,rosso in zone:
        for _ in range(n):
            u, v = r.uniform(u0,u1), r.uniform(v0,v1)
            x, d = piano(u,v)
            folto = sin(.9*u+1.3)*sin(.71*v+.4)+.6*sin(2.1*u-1.4*v)
            if not in_vista(x,d,.4) or not erboso(u,v):
                continue
            k, c = grande(d)*r.uniform(.8,1.2), xyz(x,d,-.01)
            for j in range(3):                  # a tuft of blades
                a, l = r.uniform(0.,tau), .17*k*r.uniform(.6,1.2)
                s, e = xyz(-sin(a),cos(a),0.)*.014*k, xyz(cos(a),sin(a),0.)*l*.4+up*l
                PRATI.face([c-s,c+s,c+e],r.choice((0,0,1,2)))
            if folto > .1 and r.random() < .85*rosso:
                for _ in range(r.randint(1,3)):
                    a, h = r.uniform(0.,tau), .2*k*r.uniform(.75,1.2)
                    p = c+xyz(cos(a),sin(a),0.)*.1*k*r.random()
                    q, w, m = p+up*h, .062*k*r.uniform(.8,1.2), (3,3,3,4,4,5,6,7)[r.randrange(8)]
                    PRATI.face([p-xyz(.006*k,0.,0.),p+xyz(.006*k,0.,0.),q],0)
                    for f in range(3):
                        b = a+tau*f/3
                        o, s = xyz(cos(b),sin(b),0.), xyz(-sin(b),cos(b),0.)
                        PRATI.face([q,q+o*w*.7-s*w*.62+up*w*.5,q+o*w*1.05+up*w*.62,q+o*w*.7+s*w*.62+up*w*.5],m)
    ob = PRATI.flush('Ground cover • papaveri')
    ob['breeze'] = .2


def canne():
    """Reeds in clumps along the ditch, away from the bridge."""
    r = Random(13)
    for _ in range(230):
        u, s = r.uniform(-24.,24.), r.choice((-1,1,1))
        x, d = piano(u,s*r.uniform(.8,1.14))
        if not in_vista(x,d,.4) or abs(u) < 2.4 or sin(.8*u)+sin(1.7*u+2.*s) < -.2:
            continue
        for j in range(9):
            h, a = r.uniform(.42,.82)*(1. if s > 0 else .66), r.uniform(0.,tau)
            c = xyz(x+.2*cos(2.4*j)*sqrt(j/3),d+.1*sin(2.4*j)*sqrt(j/3),-.27)
            t, w = c+up*h+xyz(cos(a),sin(a),0.)*.2*h, xyz(-sin(a),cos(a),0.)*.024
            crowns.face([c-w,c+w,c.lerp(t,.6)+w,t,c.lerp(t,.6)-w],r.choice(CHIOME['canna']))
            if j%4 == 0:                         # the brown heads of bulrushes
                PRATI.face([t-xyz(.026,0.,.02),t+xyz(.026,0.,-.02),t+xyz(.02,0.,.13),t+xyz(-.02,0.,.13)],2)


PINI = [(9.7,3.1,4.6),(12.4,.4,4.9),(13.3,8.4,4.5),(16.6,4.2,4.8),(8.3,-4.,4.3),(-9.9,1.6,4.6),(-13.4,-1.4,4.9),(-12.6,3.6,4.3),(-17.4,-.4,4.7),(15.4,12.6,4.3),(11.4,14.8,4.1)]
CIPRESSI = [(-7.9,-1.7,3.5),(-8.7,-.9,3.3),(-7.6,9.4,3.1),(-8.3,10.6,3.3),(-8.9,11.9,3.),(-9.6,13.1,3.2),(14.4,-4.4,3.7),(15.2,-2.6,3.6),(16.1,-.8,3.5)]


def vicino():
    piante = [(*q,'pino') for q in PINI]+[(*q,'cipresso') for q in CIPRESSI]
    for u,v,h,kind in ((14.9,-13.7,3.1,'noce'),(4.75,-17.6,1.9,'tiglio'),(18.6,-16.4,2.5,'noce'),(-8.1,-8.2,2.3,'noce'),(-8.4,-11.4,1.9,'tiglio'),(-8.3,-24.2,2.6,'noce'),(-10.6,1.9,1.8,'tiglio'),
                       (9.6,1.9,1.5,'pesco'),(6.6,-2.2,1.1,'pesco'),(-8.7,-28.6,1.8,'tiglio'),(1.9,-24.8,.8,'pesco')):
        piante.append((*piano(u,v),h*grande(piano(u,v)[1]),kind))
    for x,d,h,kind in sorted(piante,key=lambda q: q[1]):
        if kind == 'pino':
            pino(x,d,h)
        elif kind == 'cipresso':
            cipresso(x,d,h)
        else:
            albero(x,d,h,CHIOME[kind],26,11,1.2,.82,.28)
    # Frame the nave with an umbrella pine at the turn of the lane and
    # two smaller ones beyond the campanile. Keep the middle of the lawn open.
    pino(6.54,-1.75,4.12,114,.375)
    pino(-7.94,5.3,4.08,102,.368)
    pino(-8.92,7.36,5.01,114,.37)
    for x,d,h in ((7.8,4.28,2.92),(8.2,5.74,3.39),(7.9,6.65,2.8)):
        cipresso(x,d,h,176)
    raccogli('Pinus pinea')
    for (u,v),(s,t),h in (((-9.05,-25.),(-9.05,-2.9),.5),((14.3,-60.),(14.3,-27.2),.6),((-8.9,-60.),(-8.9,-27.4),.55),((16.,-12.6),(34.,-12.6),.5),((15.4,-26.2),(36.,-26.2),.55),((7.2,-11.6),(7.2,-3.),.36)):
        n = round(hypot(s-u,t-v)/(.6*h))       # wild hedges between the fields
        r = Random(round(10*u))
        for i in range(n+1):
            x, d = piano(u+(s-u)*i/n+r.uniform(-.1,.1),v+(t-v)*i/n+r.uniform(-.12,.12))
            if in_vista(x,d) and r.random() < .72:
                cespuglio(x,d,h*r.uniform(.6,1.3)*grande(d),CHIOME['siepe'])
    for f in range(420):                        # the vine over the pergola of the farm
        a, b = bosco.uniform(-6.9,-.7), bosco.uniform(-7.3,-4.35)
        c, s, m = xyz(*CASA_Q.point(a,b,2.7+bosco.uniform(-.16,.3))), bosco.uniform(0.,tau), KP*bosco.uniform(.2,.36)
        o, w = xyz(cos(s),sin(s),bosco.uniform(-.3,.3)), xyz(-sin(s),cos(s),0.)
        crowns.face([c-o*m,c-w*m*.7,c+o*m,c+w*m*.7],bosco.choice(CHIOME['vite']))
    pesche()
    viti()
    canne()
    raccogli('Orchard canopies')


vicino()
girasoli()
papaveri()


# ---------------------------------------------------------------------------------------------------------------------
group('21  •  Vita')
panni = ['c94b3c','f2ece0','3f6f9f','e0b04a','5d8a5a','d9d2c4','8a4f7d','2f4858','e58b6b','7fb0c4']


def bufale():
    """Seven bronze silhouettes on the grass, in two groups either side of the walk."""
    p = city_parts()
    for u,v,a,chin in [(-10.3,8.76,.14,.38),(-8.8,8.17,2.91,.89),(-8.06,7.25,.53,.32),
                       (-9.81,6.41,-.14,1.),(-.96,10.88,-.47,.41),(.4,9.75,2.86,1.06),
                       (1.33,11.08,3.45,.34)]:
        q = Posto(p,*piano(u,v),0.,a,.373)
        dark='Bronzo scuro'
        # Curved back and heavy shoulders, tapering towards the belly.
        profile=[(-1.,1.01,.14,.29),(-.84,1.11,.39,.44),
                 (-.28,1.03,.42,.48),(.38,1.09,.43,.52),(.65,1.16,.36,.42)]
        rings=[(x,ry*cos(tau*j/8),h+rz*sin(tau*j/8))
               for x,h,ry,rz in profile for j in range(8)]
        faces=[(j+i,j+k,j+k+8,j+i+8) for j in range(0,32,8)
               for i in range(8) for k in [(i+1)%8]]
        q.add(rings,faces+[tuple(range(7,-1,-1)),tuple(range(32,40))],dark)
        q.tube((.36,0.,1.26),(.97,0.,chin+.21),.32,dark,.25)
        q.tube((.97,0.,chin+.21),(1.29,0.,chin-.12),.24,dark,.16)
        q.tube((-.96,0.,1.25),(-1.14,.06,.47),.039,dark,.063,5)
        for s in (-1,1):
            for b in (-1,1):
                knee=(b*.77,.24*s,.53)
                q.tube((b*.62-.07,.22*s,1.02),knee,.17,dark,.093,6)
                q.tube(knee,(b*(.78-.13*s),.25*s,-.01),.083,dark,.065,5)
            q.tube((1.04,.1*s,chin+.29),(.84,.52*s,chin+.35),.073,dark,.051,6)
            q.tube((.84,.52*s,chin+.35),(.78,.56*s,chin+.56),.051,dark,.014,6)
    p.draw('Bufale',0.,0.,0.)


bufale()


def gente():
    """Visitors, about half a metre tall like the doors ask for, and a little larger towards us."""
    r = Random(21)
    davanti = CHIESA[1]-9.6*KC
    gruppi = [(CHIESA[0]-3.1,davanti,0.,3),(CHIESA[0]+.9,davanti-.4,0.,2),(CHIESA[0]+3.3,davanti+.2,0.,2),(-3.3,9.2,0.,2),(-1.1,5.6,0.,3),(.15,.1,.47,2),(-.5,-3.6,.035,2),(.4,-6.8,.035,3),(-.3,-10.4,.035,1),(.35,-14.6,.035,2),
              (-.45,-19.4,.035,3),(.3,-26.6,.035,2),(-3.9,-4.4,0.,2),(-3.3,-10.4,0.,1),(-6.2,-16.8,0.,2),(3.4,-9.6,.05,2),(3.4,3.9,0.,2),(7.3,5.4,0.,2),(-13.,3.1,0.,2),(-19.4,3.7,0.,1),(12.3,11.4,0.,2),(-7.6,-21.,0.,2)]
    for i,(u,v,z,n) in enumerate(gruppi):
        x, d = piano(u,v)
        strollers(f'Visitatori • {i+1}',30+i,[(x,d,z+.004,n)],panni,.49*grande(d))
    for i,(u,v,n) in enumerate(((9.3,-17.9,1),(11.2,-19.4,1),(-13.6,-7.4,2),(13.,-9.,1),(17.7,-6.4,2))):      # at work
        x, d = piano(u,v)
        strollers(f'Contadini • {i+1}',60+i,[(x,d,.004,n)],['7f9a5a','c9b083','5b7894'],.5*grande(d))


def ciclista(p, x, d, z, k, turn, maglia):
    """A person riding upright on a bicycle."""
    q = Posto(p,x,d,z,turn,k)
    for u in (-.052,.052):
        ring = [(u+.034*cos(tau*i/12),0.,.035+.034*sin(tau*i/12)) for i in range(12)]
        for a,b in zip(ring,ring[1:]+ring[:1]):
            q.tube(a,b,.0028,'Gomma',n=3)
    for a,b in (((-.052,0.,.035),(-.012,0.,.082)),((-.012,0.,.082),(.036,0.,.078)),((.036,0.,.088),(.052,0.,.035)),((.036,0.,.078),(-.002,0.,.035)),((-.052,0.,.035),(-.002,0.,.035))):
        q.tube(a,b,.0024,maglia,n=3)
    q.tube((.04,-.02,.094),(.04,.02,.094),.0026,'Gomma',n=3)
    spalla = -.004,0.,.158
    q.tube((-.014,0.,.092),spalla,.0125,maglia,.0165,7)
    q.tube((.0,0.,.162),(.009,0.,.188),.0085,'c1845a',.0095,6)
    q.tube((.006,0.,.184),(.012,0.,.194),.0125,'Paglia',.006,6)
    for s in (-1,1):
        q.tube((spalla[0],s*.017,.154),(.038,s*.018,.096),.0045,'c1845a',n=4)
        g = (.024,s*.011,.072) if s > 0 else (.018,s*.011,.092)
        f = (-.004,s*.012,.02) if s > 0 else (.006,s*.012,.05)
        q.tube((-.012,s*.008,.092),g,.0082,'293445',.0065,5)
        q.tube(g,f,.006,'c1845a',.0045,5)


def pedali():
    p = city_parts()
    maglie = 'c94b3c','2f7fae','e0b04a','f2efe8','3f8f63','8a4f7d'
    for i,(u,s,m) in enumerate(((-16.6,1,0),(-14.6,1,3),(-7.6,-1,1),(-5.2,1,2),(3.2,-1,4),(5.3,-1,5),(9.6,1,1),(12.1,1,0))):
        j = min(range(1,len(ciclabile)-1),key=lambda j: abs(ciclabile[j][0]-u))
        a, b = ciclabile[j-1], ciclabile[j+1]
        t = atan2(b[1]-a[1],b[0]-a[0])
        x, d = piano(ciclabile[j][0]+s*.24*sin(t),ciclabile[j][1]-s*.24*cos(t))
        ciclista(p,x,d,.01,2.75*grande(d),griglia+t+(0. if s > 0 else pi),maglie[m])
    p.draw('Ciclisti',0,0,0)


gente()
pedali()


# ---------------------------------------------------------------------------------------------------------------------
group('22  •  Luci')
surface('Palo','474b4c',.5,.3)


def lampioncino(p, u, v, k=1., watts=0.):
    """A low lamp beside a path: a post with a round hood."""
    x, d = piano(u,v)
    q = Posto(p,x,d,terra(d),griglia,k)
    q.vertical(0.,0.,-.05,.78,.018,'Palo',.014,n=5)
    lathe(q,0.,0.,[(.78,.03),(.8,.05),(.88,.055),(.9,.03)],'Globo',8)
    lathe(q,0.,0.,[(.9,.1),(.915,.1),(.95,.02)],'Palo',8)
    if watts:
        luci_.append(((x,d,1.02*k),None,watts,.07,'ffcf94'))


def panchina(p, u, v, turn, k=.5):
    q = Posto(p,*piano(u,v),0.,griglia+turn,k)
    q.block(0.,0.,.44,1.7,.42,.07,'Legno chiaro')
    q.block(0.,.24,.76,1.7,.06,.3,'Legno chiaro')
    for s in (-1,1):
        q.block(s*.66,.03,.2,.09,.42,.42,'Palo')


def pannello(p, u, v, turn, k=.56):
    """A sloping board that explains the ruins."""
    q = Posto(p,*piano(u,v),0.,griglia+turn,k)
    for s in (-1,1):
        q.vertical(s*.4,.06,0.,.95,.035,'Palo',n=4)
    q.face([(-.56,-.24,.84),(.56,-.24,.84),(.56,.2,1.2),(-.56,.2,1.2)],'Crema')
    for a,b,m in ((-.48,-.06,'Coppi chiari'),(.02,.48,'Riga verde')):
        q.face([(a,-.18,.9),(b,-.18,.9),(b,.12,1.146),(a,.12,1.146)],m)


def luci():
    p = city_parts()
    fronte = CHIESA[1]-13.6*KC
    for i,(u,v) in enumerate([(CHIESA[0]+s*o,fronte) for o in (1.5,4.6) for s in (-1,1)]+[(-4.9,8.9),(-1.6,8.3),(-1.5,4.6),(1.2,4.2)]):
        lampioncino(p,u,v,1.,10.)
    for i in range(3,len(ciclabile)-3,4):
        u, v = ciclabile[i]
        if in_vista(*piano(u,v),-.2) and v < 26. and not -3. < u < 2.6 and not 3. < u < 8.6:
            lampioncino(p,*((u,v+.98) if u < 9. else (u+.98,v)),1.05,7. if i%8 == 3 else 0.)
    for v in (-4.8,-10.2,-16.6,-23.):
        for s in (-1,1):
            lampioncino(p,s*(STRADA+.42),v+.5*s,1.05*grande(piano(0.,v)[1]),15.)
    for u,v,a in ((-7.6,3.9,0.),(-9.4,3.9,0.),(9.3,4.9,.5),(-7.3,10.2,-.4),(-2.8,11.4,.5)):
        panchina(p,u,v,a)
    for u,v,a in ((-1.55,-8.45,0.),(1.5,-7.6,0.),(-1.6,-13.6,0.)):
        pannello(p,u,v,a)
    p.draw('Lampioncini e panchine',0,0,0)
    # Floodlights: the front, the long side, the bell tower and its openings, the museum behind.
    q = Posto(None,*piano(*CHIESA),0.,griglia,KC)
    fari = city_parts()
    for a,b,w,s in (((-11.,-24.,2.6),(-5.,0.,9.5),150.,.26),((11.,-24.,2.6),(5.,0.,9.5),150.,.26),((0.,-9.,8.6),(0.,0.,15.),30.,.2),((-32.,1.,2.6),(-20.6,13.4,17.),112.,.26),((-17.6,-3.,8.6),(-20.6,13.4,28.),56.,.2),((-29.,-2.,2.6),(-20.6,13.4,33.),110.,.26),
                    ((26.,8.,2.6),(15.,8.,6.),50.,.26),((26.,22.,2.6),(15.,22.,6.),50.,.26),((26.,36.,2.6),(15.,36.,6.),50.,.26),((26.,50.,2.6),(15.,50.,6.),50.,.26),((17.4,14.,10.),(7.7,16.,15.),20.,.2),((17.4,34.,10.),(7.7,36.,15.),20.,.2)):
        luci_.append((q.point(*a),q.point(*b),w,s,'ffc987'))
        if a[2] < 3.:
            f = Posto(fari,*q.point(a[0],a[1])[:2],0.,atan2(b[1]-a[1],b[0]-a[0])+griglia)
            f.vertical(-.1,0.,-.05,.56,.025,'Palo',n=5)
            f.block(-.1,0.,.68,.1,.3,.24,'Palo')
    fari.draw('Proiettori',0,0,0)
    luci_.append((q.point(0.,-4.6,3.4),None,5.,.1,'ffc27a'))
    for z in (24.4,29.,33.6):
        luci_.append((q.point(-20.6,13.4,z-1.),None,10.4,.12,'ffbf73'))
    for a,b,w in (((4.2,-2.4,2.2),None,7.),((-3.6,-6.2,2.3),None,6.),((-2.6,-5.2,2.7),None,4.),((8.4,-9.,4.2),(6.,-8.,0.),26.)):
        luci_.append((CASA_Q.point(*a),CASA_Q.point(*b) if b else None,w,.12,'ffc27a'))
    luci_.append((FIENILE_Q.point(0.,-1.2,3.8),None,8.,.14,'ffc27a'))
    for u,v in ((-3.6,-5.8),(-3.,-11.),(-4.8,-17.2),(3.3,-9.8),(3.4,-5.6)):
        luci_.append(((*piano(u,v),.7),None,15.,.08,'ffc27a'))
    for i,(at,to,w,s,tint) in enumerate(luci_):
        lamp(f'Luce {i+1}',xyz(*at),w,s,tint,xyz(*to) if to else None).visible_camera = False
    print('LUCI',len(luci_),flush=True)


luci()


# ---------------------------------------------------------------------------------------------------------------------
group('30  •  Orizzonte')


def pineta(name, seme, d0, d1, u0, u1, r, haze, toni, passo=.8):
    """A belt of umbrella pines at the edge of the plain: flat crowns over the shade of their trunks."""
    b = bd.City(name,seme,near=20.,far=116.,top=ORIZZONTE,shrink=.34,haze=(haze,haze),paint=0.)
    b.base = campagna.base
    file_ = np.linspace(d0,d1,7)
    for d in file_:
        a, e = u0/lens.scale(d,b.base(d)), u1/lens.scale(d,b.base(d))
        x = a+b.rng.uniform(0.,r)
        while x < e:
            if b.rng.random() < .93:
                b.trees.append((x,d+b.rng.uniform(-.4,.4),b.base(d)-.08,r*b.rng.uniform(.8,1.2)*(1.+.12*sin(.23*x+seme))))
            x += passo*r*b.rng.uniform(.7,1.3)
    b.species = 0.,.93
    b._crowns([bd._matter(t,haze,.12,shade=.55,grain=4.2,bump=.09,rough=.95) for t in toni])
    d, n = file_[2], 90
    a, e = u0/lens.scale(d,b.base(d)), u1/lens.scale(d,b.base(d))
    p = city_parts()
    for i in range(n):
        x, y = a+(e-a)*i/n, a+(e-a)*(i+1)/n
        p.face([(x,d,b.base(d)-.3),(y,d,b.base(d)-.3),(y,d,b.base(d)+1.45*r),(x,d,b.base(d)+1.45*r)],bd._matter(toni[0],haze,.12))
    p.draw(f'Valley • {name} • ombra',0,0,0).visible_shadow = False


def lontananza():
    """The painted distance: fields with hedges and farms, two belts of the pine wood, the thin line of the coast."""
    bd.water('Adriatico',near=106.,far=190.,level=campagna.base(116.)-.05,top=ORIZZONTE-.0085,deep='a9bfc6',haze=(.2,.36),sky=.6,glitter=1.)
    campagna.farmland = lambda x,d: campagna.rng.choices(('field','copse','village'),(.88,.07,.05))[0]
    campagna.fill(kinds=campagna.farmland,paving='93905a',lamps=0,glow=.12,leafy=.8,crops=('8a9a54','d8c07a','a9a85a','6f8a4c','e0cb88','dcb544','b79a68'),
                  roofs=('b0664a','9a5844','8c4c3a'),walls=('efe6d6','e6d3b0','d9b48e','d39a7c'),cypress=.3,pines=.08)
    # Under the near fields the painted land goes on downwards, for the tabs that look past their edge.
    p, d = city_parts(), DIPINTO+1.2
    for i in range(-14,14):
        for j in range(4):
            a, b, c, e = 4.6*i, 4.6*i+4.6, terra(d)+.05-1.7*j, terra(d)+.05-1.7*(j+1)
            p.face([(a-.5*(j+1),d-.9*(j+1),e),(b-.5*(j+1),d-.9*(j+1),e),(b-.5*j,d-.9*j,c),(a-.5*j,d-.9*j,c)],bd._matter(('8a9a54','a9a85a','6f8a4c','c9b46a')[(3*i+j)%4],.24,.12))
    p.draw('Valley • Pianura • piede',0,0,0).visible_shadow = False
    pineta('Pineta di Classe',5,70.,80.,3.4,27.,.4,.3,('2f4a2c','466a3c','66874c'),.6)
    pineta('Pineta del litorale',8,94.,104.,-4.5,27.,.44,.5,('36523a','4a6a42','68875a'),.6)
    pineta('Pineta di ponente',11,92.,99.,-27.,-16.,.38,.5,('36523a','4a6a42','68875a'),.6)


lontananza()

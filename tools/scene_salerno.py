"""Salerno. The castle of Arechi high above the old town and its gulf, seen from over the sea.

The camera hangs over the Tyrrhenian Sea a good kilometre off the Lungomare and looks north-north-west, bearing 340 degrees. The coast runs from
west-north-west to east-south-east, so the sea wall comes towards the viewer on the right. From the left: Vietri at the beginning of the Amalfi coast
(291 degrees), the cranes of the port (311), San Liberatore with its cross (about 315), the maritime station on its pier (327), the castle (344), the
bell tower of the cathedral (358) and the Picentini mountains (46). The evening sun stands on the left.

The frame holds some 60 degrees of the horizon and more depth than fits. Vietri and the Picentini are moved in, the ground between the sea wall and
the castle is pressed together, and the castle, the bell tower, the station and the boats are drawn larger than the houses. The aqueduct and the
Minerva garden stand where they can be seen between the roofs, the bell tower of the Annunziata beside the Crescent.

Drawn from memory are the plan of the castle and the place of its watch-tower, the storeys of the bell tower, the
shell of the station, the bays of the Crescent, the arches of the aqueduct, the ridges. The palaces of the seafront, the houses, the stalls, the
merry-go-round, the pontoons and all boats are free inventions. Nothing carries a name.
"""
from math import atan2, ceil, cos, degrees, exp, hypot, pi, radians, sin, sqrt, tan
from random import Random

import bpy
import numpy as np

from city_kit import city_bond, city_pantiles, city_parts, city_paving
from civic import tricolour
from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

china, mira = 11.6, 5.4
aim_camera(xyz(0.,-focus*cos(radians(china)),mira+focus*sin(radians(china))),china,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,mira))

import backdrop as bd  # reads the camera

lens = bd.Lens()
mare = -.7                              # the sea. The Lungomare lies at nought
orlo = .455                             # where the modern town ends in the frame


# --- Materials ---------------------------------------------------------------------------------

for nome,tono,ombra in (
        ('Ocra','e4b062','bb863f'), ('Rosa antico','e7b7a0','c69079'), ('Crema','f4e4c1','d9c397'), ('Mattone','c67457','9c553e'), ('Paglierino','f0d08a','cfa85e'), ('Bianco sporco','f7f0e0','dacfb8'), ('Pesca','efc49e','cd9b73'),
        ('Salmone','e49c7e','bb7559'), ('Salvia','c9d0b0','a1ad88'), ('Stucco','f8f1e0','dccfb5'), ('Travertino','eadcbf','c6b28c'), ('Intonaco','efe5cf','cfbf9f'), ('Cemento bianco','f3f1ea','d9d7cf'), ('Cemento','c9c5bb','a29d92'),
        ('Cotto','c37e58','98583b'), ('Lastra','cfc3ad','aa9c84'), ('Terrazzo','d9cdb8','b7a98f'), ('Banchina','bdb2a0','978b78'), ('Asfalto','7a797c','605f63'), ('Pietra lavica','6d6964','524e4a'), ('Tufo','cfb07a','a68a58'),
        ('Corteccia','8a705a','5e4937'), ('Stipite','a38768','745d44'), ('Legno','a9774e','7b5236'), ('Tavola','c69a68','9a7347'), ('Scoglio','b7ad9c','857b6b'), ('Scoglio scuro','7d7568','5c554b'), ('Rete','8e5b43','6d4331'), ('Calcare','cbc6ba','9a958a')):
    surface(nome,tono,.82,texture=(ombra,(2.5,2.8,3.1),.012))
city_bond(surface('Laterizio','c08a62',.86,texture=('9b6645',(2.6,2.8,3.1),.012)),course=.1)
for nome,tono in (
        ('Bianco','fdfaf2'), ('Rosso','d2382f'), ('Azzurro','3f86c4'), ('Celeste','83bfde'), ('Blu','234a80'), ('Blu notte','1b2f52'), ('Verde','2f8e62'), ('Verde bottiglia','2a5747'), ('Giallo','f7ca3f'), ('Arancio','ee8038'), ('Turchese','3fb1ae'),
        ('Rosa','e88ea3'), ('Lilla','a99acb'), ('Nero','27282d'), ('Pelle','dea079'), ('Pelle scura','a56e4b'), ('Pelle chiara','edba97'), ('Capelli','38291f'), ('Capelli chiari','a67e4d'), ('Tela','f7f0df'), ('Panna','f1e3c2'), ('Portone','6b4530'),
        ('Persiana','4f7f63'), ('Persiana chiara','93ab97'), ('Persiana bruna','8a6247'), ('Cornice','f6efdf'), ('Buio','463c36'), ('Antivegetativa','8f3c30'), ('Grigio','b9bdbe'), ('Gomma','2a2a2f'), ('Limone','f8dc4a'), ('Scocca','e9ebea'),
        ('Maiolica verde','3d8f63'), ('Maiolica gialla','efc04a'), ('Maiolica blu','3b74a6')):
    surface(nome,tono,.55)
surface('Ferro','2d3135',.45,.4)
surface('Zinco','aaaaa6',.5,.25)
surface('Inox','cfd4d6',.25,.7)
surface('Bronzo','6d5f44',.45,.4)
surface('Cristallo','2a4552',.14,.35)
surface('Lampada','ffe3ae',.32,glow=7.)
city_paving(material('Lastra'),.62,.42,radians(-30.))
tegole = [city_pantiles('Coppi '+nome,tono,ombra,rib=.15,course=.09) for nome,tono,ombra in
          (('rossi','c5734b','8a4730'), ('vecchi','b97a58','80513a'), ('chiari','d6966a','a36645'), ('bruni','a8684a','744332'))]
# The sails let some of the light through.
for nome,tono,ombra in (('Vela panna','f6e8c8','e3cfa4'), ('Vela panna 2','eedcb4','d8c193'), ('Vela bianca','fbf8ef','e8e2d2'), ('Vela bianca 2','f3efe3','ddd6c4')):
    foliage(nome,tono,(ombra,(1.4,1.4,.7),.004))


def luminoso(nome, tono, ruvido, metallo, luce, ore):
    """A surface with a light of its own that follows the hours."""
    bs = surface(nome,tono,ruvido,metallo).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(luce)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',ore.get(phase,0.),frame)


luminoso('Fanale rosso','d8322b',.35,0.,'ff2a1c',dict(dawn=.5,day=.05,evening=.2,dusk=3.,night=5.))
luminoso('Fanale verde','1f9a5c',.35,0.,'22ff86',dict(dawn=.5,day=.05,evening=.2,dusk=3.,night=5.))
luminoso('Lampara','fff1cf',.25,0.,'ffe6ae',dict(dawn=1.4,day=.1,evening=1.2,dusk=6.,night=10.))
luminoso('Vetrata','2d4a56',.13,.35,'ffd79a',dict(dawn=.3,day=0.,evening=.08,dusk=1.1,night=1.8))
luminoso('Vetro della nave','22333f',.15,.35,'ffc274',dict(dawn=.35,day=0.,evening=.1,dusk=1.1,night=1.7))

vetri = []
for i,(base,ombra,luce,forza) in enumerate((
        ('4d6c82','2c4055','986549',.02), ('57666f','303640','c78747',.05), ('43586b','272e3e','ffc065',.6),
        ('46474e','212229','ffbe73',1.6), ('534740','2a2328','ef8b35',1.2), ('585450','2b2931','ffd291',2.1))):
    vetri.append('Vetro %d'%i)
    bs = surface(vetri[-1],base,.24,.2,(ombra,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(luce)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.3,'day':.015,'evening':.3,'dusk':.85,'night':1.05}[phase]*forza,frame)

for famiglia,toni in (
        ('Palma',('2c4a2b','3a5e31','4a7238','5f883f','78994a','93af59','b2c272')),
        ('Pino',('1f3a27','2a4b2e','395f35','4b723c','628646','7c9a51','9caf62')),
        ('Leccio',('22402a','2d5430','3c6838','4f7c3e','67934a','83a857','a4be69')),
        ('Macchia',('33502c','44652f','587a37','6f8f42','88a24e','a5b45f','c2c47c')),
        ('Olivo',('46573f','596b4c','6d7e5a','83926a','9aa67d','b1ba93','c6ccab')),
        ('Cipresso',('1d3727','27462e','335837','446b40','5a7f4a','749355','90a765')),
        ('Limone verde',('244a29','31602f','417639','558b42','6da04c','8ab45a','a9c76c')),
        ('Buganvillea',('7c1f52','9b2962','b83774','ce4d88','dc6b9b','e88fb1','f1b2c7'))):
    for i,tono in enumerate(toni):
        foliage('%s %d'%(famiglia,i),tono,(toni[max(0,i-1)],(9.,9.,9.),.02))
for i,tono in enumerate(('d3322f','e85f7d','f0b040','f6f1e6')):
    foliage('Fiore %d'%i,tono,(tono,(9.,9.,9.),.02))
foliage('Limone maturo','f7d93c',('f7d93c',(9.,9.,9.),.02))


def vetro(rng, acceso=False):
    return vetri[rng.choice((2,3,3,4,4,5) if acceso else (0,0,1,1,2,2,3,3,4,5))]


def conci(nome, tono, ombra, corso=.12, lungo=.32, pioggia=.3):
    """Squared stone. The courses follow a wall whatever its bearing, every block has a tone of its own and rain has left streaks."""
    g = bd._Graph(surface(nome,tono,.88,texture=(ombra,(1.3,1.3,2.2),.012)))
    geo = g.node('NewGeometry')
    P, N = geo.outputs['Position'], geo.outputs['True Normal']
    z = g.math('DIVIDE',g.node('SeparateXYZ',P).outputs[2],corso)
    fila = g.math('FLOOR',z)
    x = g.math('DIVIDE',g.node('SeparateXYZ',g.node('VectorMath',N,P,operation='CROSS_PRODUCT').outputs[0]).outputs[2],lungo)
    x = g.math('ADD',x,g.math('MULTIPLY',g.math('SINE',g.math('MULTIPLY',fila,2.4)),.9))
    proprio = g.node('TexWhiteNoise',g.node('CombineXYZ',g.math('FLOOR',x),fila,0.).outputs[0]).outputs['Value']
    def orlo_(v, misura):
        f = g.math('FRACT',v)
        return g.math('MULTIPLY',g.math('MINIMUM',f,g.math('SUBTRACT',1.,f)),misura)
    giunto = g.node('MapRange',g.math('MINIMUM',orlo_(x,lungo),orlo_(z,corso)),.002,.011,.72,1.).outputs[0]
    colata = g.node('MapRange',g.noise(1.,4.,(2.6,2.6,.4)),.5,.74,1.,1.-pioggia).outputs[0]
    base = g.bs.inputs['Base Color'].links[0].from_socket
    luce = g.math('MULTIPLY',g.math('MULTIPLY',giunto,colata),g.node('MapRange',proprio,0.,1.,.86,1.1).outputs[0])
    g.set(g.bs.inputs['Base Color'],g.blend(1.,base,g.node('CombineXYZ',luce,luce,luce).outputs[0],'MULTIPLY'))


conci('Pietra del castello','cabfae','928474',.12,.3)
conci('Pietra scura','b9ae98','8b806b',.12,.28,.35)
conci('Muro a secco','cdbf9f','a08f6e',.1,.22,.2)
conci('Pietra del molo','c3b8a4','968a75',.19,.5,.35)


# --- The lie of the land -------------------------------------------------------------------------

def suave(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def smax(a, b, k=.3):
    """The higher of two grounds, with a rounded seam."""
    return np.logaddexp(a/k,b/k)*k


def riva(x):
    """Depth of the sea wall. The coast bends towards the viewer on the right."""
    return -3.2-.5*x-.0105*x*x


def piega(x):
    """Bearing of the sea wall, in radians."""
    return np.arctan(-.5-.021*x)


def dentro(x, t):
    """The point t metres inland of the sea wall."""
    a = float(piega(x))
    return x-t*sin(a), riva(x)+t*cos(a)


def passi(x0, x1, passo):
    """Places along the sea wall at an even distance."""
    out, x = [], x0
    while x < x1:
        out.append(x)
        x += passo*cos(float(piega(x)))
    return out


cima = -.6, 21.6, 6.3                  # middle of the castle and the height of its ground
bastiglia = 5.5, 25., 5.05              # the watch-tower on the ridge behind it
sagrato = 5., 9.5                       # foot of the bell tower
citta = bd.City('Salerno',994,near=14.,far=86.,top=orlo,level=2.45,turn=.42,shrink=.36,cell=(8.4,6.8),storey=.44,pitch=.34,street=.5,haze=(.03,.4),start=12.6)


def piana(x, d):
    """The old town climbs from the seafront. Beyond the port the ground lies below the sea."""
    t = np.maximum(0.,d-riva(x)-8.)
    return 3.2*(1.-np.exp(-.094*t))-5.*suave((-18.95-x)/1.4)


def colle(x, d):
    """The steep hill of the castle, with a lower ridge to the right."""
    u = np.maximum(0.,np.abs(x-cima[0])-4.9)*np.where(x < cima[0],1.04,1.)
    v = np.maximum(0.,cima[1]-1.8-d)*.63+np.maximum(0.,d-cima[1]-2.)*1.1
    q = np.hypot(u,v)
    z = cima[2]-q-.35*(1.-np.exp(-3.*q))
    dorso = bastiglia[2]-np.hypot((x-bastiglia[0])*1.1,(d-bastiglia[1])*np.where(d < bastiglia[1],.62,1.1))
    return smax(z,dorso)


def ponente(x, d):
    """On the left the flank of San Liberatore behind the port, and the headland of Vietri."""
    tetto = np.interp(x,(-40.,-24.,-20.,-18.,-15.,-12.,-9.5,-7.),(3.2,3.1,2.5,2.7,3.4,2.5,1.2,.0))
    fianco = np.minimum(.3*(d-11.4),tetto+.06*(d-20.))-1.2*np.maximum(0.,d-26.)
    a, b = -.561*(x+19.2)+.828*(d-9.6), .828*(x+19.2)+.561*(d-9.6)           # along the spine of the headland, and across it
    dorso = 1.7+np.where(a > 0.,.3,2.2)*np.minimum(a,6.5)-.5*np.maximum(0.,a-8.)-np.where(b < 0.,1.25,.8)*np.maximum(0.,np.abs(b)-.6)
    return smax(fianco,dorso)


valle = np.linspace(8.,40.,65)
valle = valle,np.array([citta.ground(0.,float(v)) for v in valle])      # floor of the valley below the modern town


def suolo(x, d):
    """Height of the ground."""
    z = piana(x,d)
    z = z+(np.interp(d,valle[0],valle[1])-z)*suave((x-8.)/3.)*suave((d-9.)/5.)
    return smax(smax(z,colle(x,d)),ponente(x,d))


def quota(x, d):
    return float(suolo(x,d))


# --- Pieces -------------------------------------------------------------------------------------

def pannello(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def piano(f, x, d, z, w, l, mat):
    f.face([(x+i*w*.5,d+j*l*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prisma(f, giro, z0, z1, mat, tetto=None):
    """Upright walls over a counterclockwise outline, with a lid."""
    for a,b in zip(giro,giro[1:]+giro[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in giro],tetto or mat)


def pianta(w, l, x=0., d=0.):
    """An outline of width w whose front stands at depth d, l deep."""
    return [(x-w*.5,d),(x+w*.5,d),(x+w*.5,d+l),(x-w*.5,d+l)]


def tornio(f, livelli, mat, n=8, fase=None, tappo=True, x=0., d=0.):
    """Stack regular polygons given as (height, radius)."""
    fase = pi/n if fase is None else fase
    giro = [(cos(fase+2*pi*i/n),sin(fase+2*pi*i/n)) for i in range(n)]
    f.shape([(x+r*u,d+r*v,z) for z,r in livelli for u,v in giro],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(livelli)-1) for i in range(n)]
            +([tuple(range(n*len(livelli)-n,n*len(livelli)))] if tappo else []),mat)


def falde(f, w, l, z, p, mat, muro, gronda=.06, x=0., d=0.):
    """A tiled roof with its ridge along x over a house whose front stands at depth d."""
    h, basso, a, b = p*l*.5, z-p*gronda, x-w*.5-.03, x+w*.5+.03
    f.face([(a,d-gronda,basso),(b,d-gronda,basso),(b,d+l*.5,z+h),(a,d+l*.5,z+h)],mat)
    f.face([(b,d+l+gronda,basso),(a,d+l+gronda,basso),(a,d+l*.5,z+h),(b,d+l*.5,z+h)],mat)
    f.face([(x+w*.5,d,z),(x+w*.5,d+l,z),(x+w*.5,d+l*.5,z+h)],muro)
    f.face([(x-w*.5,d+l,z),(x-w*.5,d,z),(x-w*.5,d+l*.5,z+h)],muro)
    f.face([(a,d-gronda,basso-.03),(b,d-gronda,basso-.03),(b,d-gronda,basso),(a,d-gronda,basso)],'Cotto')
    f.tube((a,d+l*.5,z+h+.006),(b,d+l*.5,z+h+.006),.022,mat,n=5)
    return z+h


def padiglione(f, w, l, z, p, mat, gronda=.07, x=0., d=0.):
    """A hipped roof over a rectangle whose front stands at depth d."""
    a, b = w*.5+gronda, l*.5+gronda
    m = min(a,b)
    r, q, basso, h, c = max(.03,a-m), max(.03,b-m), z-p*gronda, p*m, d+l*.5
    giro = [(x-a,c-b,basso),(x+a,c-b,basso),(x+a,c+b,basso),(x-a,c+b,basso)]
    if a > b:
        s, t = (x-r,c,basso+h), (x+r,c,basso+h)
        lati = ([giro[0],giro[1],t,s],[giro[1],giro[2],t],[giro[2],giro[3],s,t],[giro[3],giro[0],s])
        creste = ((0,s),(1,t),(2,t),(3,s))
    else:
        s, t = (x,c-q,basso+h), (x,c+q,basso+h)
        lati = ([giro[0],giro[1],s],[giro[1],giro[2],t,s],[giro[2],giro[3],t],[giro[3],giro[0],s,t])
        creste = ((0,s),(1,s),(2,t),(3,t))
    for lato in lati:
        f.face(lato,mat)
    for i in range(4):
        u, v = giro[i], giro[(i+1)%4]
        f.face([(*u[:2],basso-.03),(*v[:2],basso-.03),v,u],'Cotto')
    f.tube(s,t,.022,mat,n=5)
    for i,e in creste:
        f.tube(giro[i],e,.018,mat,n=4)
    return basso+h


def centina(w, n=8, acuto=0.):
    """An arch from left to right above its springing. acuto draws it to a point."""
    if not acuto:
        return [(-.5*w*cos(pi*i/n),.5*w*sin(pi*i/n)) for i in range(n+1)]
    r, c, m = w*(.5+acuto), w*acuto, n//2
    fine = atan2(sqrt(r*r-c*c),c)
    destra = [(r*cos(fine*i/m)-c,r*sin(fine*i/m)) for i in range(m+1)]
    return [(-x,z) for x,z in destra]+[(x,z) for x,z in destra[-2::-1]]


def arco(f, x, z, w, h, mat, d=0., n=8, cornice=None, bordo=.045, acuto=0.):
    """An arched opening. h is the height of the springing above the sill z."""
    if cornice:
        k = 1.+2.*bordo/w
        f.face([(x+u*k,d-.008,z+h+v*k) for u,v in centina(w,n,acuto)][::-1]+[(x-.5*w*k,d-.008,z-.02),(x+.5*w*k,d-.008,z-.02)],cornice)
    f.face([(x+u,d-.014,z+h+v) for u,v in centina(w,n,acuto)][::-1]+[(x-.5*w,d-.014,z),(x+.5*w,d-.014,z)],mat)


class Mappa:
    """The ground that is taken, on a raster of 10 cm."""
    def __init__(self, x0, x1, d0, d1):
        self.x0, self.d0 = x0, d0
        self.presa = np.zeros((round((x1-x0)*10),round((d1-d0)*10)),bool)

    def celle(self, x, d, w, l, giro=0.):
        u, v = np.meshgrid(np.linspace(-.5*w,.5*w,max(2,ceil(w/.08))),np.linspace(-.5*l,.5*l,max(2,ceil(l/.08))))
        c, s = cos(giro), sin(giro)
        i = ((x+u*c-v*s-self.x0)*10).astype(int).clip(0,self.presa.shape[0]-1)
        return i, ((d+u*s+v*c-self.d0)*10).astype(int).clip(0,self.presa.shape[1]-1)

    def libera(self, *posto):
        return not self.presa[self.celle(*posto)].any()

    def prendi(self, *posto):
        self.presa[self.celle(*posto)] = True


posti = Mappa(-34.,40.,-32.,34.)


# What stands in front hides the lower storeys behind it. The array holds, for every 10 cm across, the height at depth nought of the line of sight.
velo = np.full(800,-9.)
calo = tan(radians(china))


def vista(x, d, w):
    """The lowest point of a front that shows above the roofs before it."""
    i, j = (int((x+s*.5*w+40.)*10) for s in (-1,1))
    return float(np.min(velo[max(0,i):max(1,j)]))-d*calo


def copri(x, d, w, z):
    i, j = (int((x+s*.5*w+40.)*10) for s in (-1,1))
    velo[max(0,i):max(1,j)] = np.maximum(velo[max(0,i):max(1,j)],z+d*calo)


# --- The sea -----------------------------------------------------------------------------------------

# What is afloat: (kind, x, d, heading, length, strength of the wake).
flotta = [('latina',-1.2,-36.,197.,5.4,.6), ('gozzo',4.8,-29.5,202.,3.2,.4), ('lampara',-6.2,-26.5,24.,3.1,.3), ('rete',3.7,-46.5,14.,3.2,.25), ('traghetto',-12.6,-19.5,186.,4.8,1.1),
          ('yacht',13.6,-37.,166.,4.4,.6), ('gozzo',-13.2,-39.5,20.,3.1,.4), ('deriva',-9.6,-31.8,158.,1.5,.4), ('deriva',-11.6,-29.4,152.,1.5,.4), ('deriva',-16.2,-31.,166.,1.5,.4)]
molo = (-8.3,.1), (.42,-.907), (-.907,-.42), 11.5, 3.                    # the pier: root of its right edge, direction, direction across to the left, length, width
diga = [(-36.,-9.4),(-24.,-7.2),(-15.6,-5.4)]                              # the outer breakwater, its head last
calata = 6.6                                                               # depth of the quay in the port


def sul_molo(s, t):
    """A point on the pier: s metres out, t metres from its right edge."""
    a, v, n = molo[:3]
    return a[0]+v[0]*s+n[0]*t, a[1]+v[1]*s+n[1]*t


def dalla_linea(X, D, linea):
    """Distance from a line of points."""
    out = np.full(np.shape(X),99.)
    for a,b in zip(linea,linea[1:]):
        u, v = b[0]-a[0], b[1]-a[1]
        t = np.clip(((X-a[0])*u+(D-a[1])*v)/(u*u+v*v),0.,1.)
        out = np.minimum(out,np.hypot(X-a[0]-t*u,D-a[1]-t*v))
    return out


def materia_del_mare():
    """Deep blue, turquoise over the sand, with silky lanes, foam and the path of the low sun."""
    g = bd._Graph(material('Fjord'))
    nodi = g.nt.nodes
    nodi['Bump'].inputs['Distance'].default_value = .024
    for voce,valore in (('Roughness',.15),('Metallic',.26),('Specular IOR Level',.36)):
        g.bs.inputs[voce].default_value = valore
    rampa = g.bs.inputs['Base Color'].links[0].from_node
    rampa.color_ramp.elements[0].color = color('083a6d')
    rampa.color_ramp.elements[1].color = color('1763a0')
    campo = lambda nome: g.node('Attribute',attribute_name=nome).outputs['Fac']
    tono = rampa.outputs[0]
    for nome,colore in (('Posidonia','0a3354'),('Fondale','49bcb8'),('Brezza','78b2d6')):
        tono = g.blend(campo(nome),tono,color(colore))
    g.set(g.bs.inputs['Base Color'],tono)
    def grana(scala, basso, alto):
        return g.node('MapRange',g.noise(1.,2.6,scala),basso,alto).outputs[0]
    sole = g.math('ADD',*(g.math('MULTIPLY',campo(nome),g.daily({fase: quote.get(fase,0.) for _,fase in moments}))
                          for nome,quote in (('Ponente',dict(evening=1.3,dusk=.16)),('Levante',dict(dawn=.8)))))
    g.set(g.bs.inputs['Emission Strength'],g.math('MULTIPLY',sole,grana((1.5,4.6,1.),.52,.68)))
    g.bs.inputs['Emission Color'].default_value = color('ffc78a')
    pizzo = g.math('SMOOTH_MIN',g.math('MULTIPLY',campo('Schiuma'),grana((3.4,3.4,1.),.2,.5)),g.math('MULTIPLY',campo('Schiuma'),grana((10.,10.,1.),.26,.46)),.1)
    bianca = g.node('BsdfDiffuse',color('f5fbfa'))
    misto = g.node('MixShader',pizzo)
    g.set(misto.inputs[1],g.bs.outputs[0])
    g.set(misto.inputs[2],bianca.outputs[0])
    g.set(nodi['Material Output'].inputs['Surface'],misto.outputs[0])


def bagnato(x, d):
    """Whether there is water at a point."""
    if x > -12.4:
        a = sul_molo(0.,3.)
        return d < riva(x)+.5 or x < a[0] and d < calata
    return d < calata+.3 if x > -19.1 else d < 14.


def tirreno():
    """The sheet of water, from the lower edge of the frame up to the sea wall, the port and the foot of the cliffs."""
    materia_del_mare()
    righe, passo = [-69.], .16
    while righe[-1] < 14.:
        righe.append(righe[-1]+passo)
        passo = .18+.2*min(1.,(righe[-1]+69.)/60.)
    d = np.array(righe)
    u = np.linspace(-1.,1.,201)
    largo = np.array([lens.reach(v)+2.6 for v in righe])
    D, X = d[:,None]*np.ones_like(u), largo[:,None]*u
    k = np.array([lens.scale(v,mare) for v in righe])[:,None]
    fuori = np.where(X > -11.4,riva(X)-D,calata-D)                                # metres from the shore, along the depth
    porto = np.clip((X+30.)/6.,0.,1.)*np.clip((-12.-X)/3.,0.,1.)*np.clip((D+5.)/2.,0.,1.)
    calma = 1.-.75*porto
    Z = calma*(.016*np.sin(.8*X+3.1*D+.7*np.sin(.746*X+.681*D))+.011*np.cos(.947*X-4.7*D+.5*np.cos(1.413*X-.841*D)))
    rotto = np.clip(.5+.7*np.sin(.9*X+1.1)+.4*np.sin(2.1*X-.6*D),.15,1.)
    onda = lambda q, centro, largo_: np.exp(-((q-centro-.1*np.sin(3.*X+2.*D))/largo_)**2)
    schiuma = .75*rotto*onda(fuori*np.cos(piega(X)),np.where(np.abs(X) < 2.9,2.35,np.where(X < 10.4,1.3,.05)),.17)*(X > -8.6)
    schiuma = np.maximum(schiuma,.85*rotto*onda(dalla_linea(X,D,diga),1.3,.2))
    capo = ponente(X,D)
    schiuma = np.maximum(schiuma,.9*np.exp(-((capo-mare+.12)/.17)**2)*(X < -18.6)*rotto)
    for a,b,r in ((-20.9,1.9,.75),(-22.4,.3,.55)):                                 # round the stacks
        schiuma = np.maximum(schiuma,.9*onda(np.hypot(X-a,D-b),r+.12,.13))
    for tipo,x,dd,rotta,l,forza in flotta:
        t = radians(rotta)
        s, v = (X-x)*cos(t)+(D-dd)*sin(t), np.abs((D-dd)*cos(t)-(X-x)*sin(t))
        w, q, dietro = {'latina': .145, 'traghetto': .13}.get(tipo,.17), .47*l-s, np.maximum(0.,-s-.3*l)
        baffi = np.exp(-((v-.03*l-.3*q)/(.07+.045*np.maximum(0.,q)))**2)*np.exp(-np.maximum(0.,q)/(1.1*l))*(q > 0.)*(v > w*l)
        fianco = w*l*(1.-np.clip((s/l-.1)/.42,0.,1.)**1.6)
        bordo = np.exp(-(np.maximum(0.,v-fianco)/.1)**2)*np.clip(q/.1,0.,1.)*(s > -.52*l)
        scia = np.exp(-(v/(.05+.75*w*l+.06*dietro))**2)*np.exp(-dietro/(1.25*l+.6))*(s < -.38*l)
        schiuma = np.maximum(schiuma,forza*np.maximum(np.maximum(.8*baffi,.6*bordo),scia))
        Z += .03*forza*baffi
    macchia = np.clip(.5+1.5*bd._fractal(.2*X+.1*D,.16*D-.05*X,31,3),0.,1.)
    lontano = np.where(X > -8.,fuori,9.)
    fondale = .8*np.exp(-np.maximum(0.,lontano-1.4)/(2.2+1.9*macchia))*np.clip((X+8.)/2.,0.,1.)*(1.-.55*np.clip((X-10.)/2.,0.,1.))
    fondale = np.maximum(fondale,.4*np.exp(-np.maximum(0.,mare-capo)/.5)*(X < -18.4))
    posidonia = np.clip(1.9*bd._fractal(.13*X+3.,.21*D+1.,47,4)+.05,0.,1.)*np.clip((lontano-3.)/4.,0.,1.)
    seta = np.clip(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X),0.,1.)*np.clip(.5+.5*np.cos(.31*D-.23*X+.8),0.,1.)
    sentiero = lambda u0: np.exp(-((X*k-u0)/(.65+.045*np.maximum(0.,-D)))**2)*np.clip((lontano-1.)/6.,0.,1.)
    campi = dict(Schiuma=np.clip(schiuma,0.,1.), Fondale=np.clip(fondale,0.,1.), Posidonia=.55*posidonia, Brezza=np.clip(.34*seta**1.5,0.,.4), Ponente=sentiero(sunset), Levante=sentiero(sunrise))
    n = len(u)
    asciutto = ~np.vectorize(bagnato)(X,D)
    i, j = np.meshgrid(np.arange(len(d)-1),np.arange(n-1),indexing='ij')
    q = (i*n+j).ravel()
    facce = np.stack((q,q+1,q+n+1,q+n),1)
    facce = facce[~asciutto.ravel()[facce].all(1)]
    usati, nuovi = np.unique(facce,return_inverse=True)
    punti = np.stack((X.ravel(),D.ravel(),(mare+Z).ravel()),1)[usati]
    ob = mesh('Tirreno',[xyz(*p) for p in punti.tolist()],nuovi.reshape(-1,4).tolist(),'Fjord',True)
    for nome,valori in campi.items():
        ob.data.attributes.new(name=nome,type='FLOAT',domain='POINT').data.foreach_set('value',valori.ravel()[usati].astype(np.float32))


# --- The ground ---------------------------------------------------------------------------------------

via_al_castello = [(-3.2,13.6),(.4,14.7),(3.4,15.9),(.2,16.8),(-3.9,17.7),(-.8,18.5),(1.9,19.),(.5,19.75)]


def materia_del_monte():
    """Grass and scrub over pale limestone, with the lanes of the town and the track to the castle."""
    g = bd._Graph(surface('Pendio','8d9d56',.93))
    campo = lambda nome: g.node('Attribute',attribute_name=nome).outputs['Fac']
    def toni(a, b, scala):
        return g.blend(g.node('MapRange',g.noise(1.,5.,scala),.36,.64).outputs[0],color(a),color(b))
    def manto(nome, scala, bordo=.13, ampio=.9):
        quota_ = g.math('MULTIPLY_ADD',g.noise(1.,4.,scala),ampio,campo(nome))
        return g.node('MapRange',quota_,.5*ampio+.5-bordo,.5*ampio+.5+bordo).outputs[0]
    fuori = toni('7f954c','aab163',(1.7,1.7,1.7))
    macchia = g.blend(1.,toni('3f5d31','6a8442',(3.4,3.4,3.4)),g.node('MapRange',g.noise(1.,3.,(7.,7.,7.)),.42,.6,.78,1.12).outputs[0],'MULTIPLY')
    fuori = g.blend(manto('Macchia',(1.5,1.5,1.5)),fuori,macchia)
    roccia = toni('d2cab8','938a76',(3.,3.,7.))
    for scala,basso,alto,buio in (((.7,.7,5.5),.44,.52,.72),((2.6,2.6,.9),.36,.44,.8)):
        roccia = g.blend(1.,roccia,g.node('MapRange',g.noise(1.,7.,scala),basso,alto,buio,1.).outputs[0],'MULTIPLY')
    fuori = g.blend(manto('Roccia',(1.4,1.4,3.),.07),fuori,roccia)
    fuori = g.blend(manto('Terra',(1.3,1.3,1.3),.2),fuori,toni('c6a877','dcc597',(2.,2.,2.)))
    fuori = g.blend(manto('Vicolo',(2.,2.,2.),.1,.3),fuori,toni('c8bba4','a99b85',(2.4,2.4,2.4)))
    fuori = g.blend(campo('Sentiero'),fuori,toni('e8d9b8','cfbb93',(3.,3.,3.)))
    g.set(g.bs.inputs['Base Color'],fuori)


def base_del_terreno(x):
    """Where the modelled ground begins, behind the pavement or in the water."""
    return np.where(x > -12.2,riva(x)+5.98,np.interp(x,(-40.,-20.6,-19.15,-19.1,-12.3,-12.2),(3.5,4.6,8.2,10.35,10.35,7.4)))


def terreno():
    """From the old town up to the castle, the flank above the port and the headland of Vietri."""
    materia_del_monte()
    x = np.concatenate((np.arange(-34.,-22.,.5),np.arange(-22.,12.,.24),np.arange(12.,40.1,.7)))
    t = np.linspace(0.,1.,108)
    base = base_del_terreno(x)
    X = np.repeat(x[:,None],len(t),1)
    D = base[:,None]+(31.5-base[:,None])*t**1.08
    monte = np.clip((colle(X,D)-piana(X,D))/.8,0.,1.)
    fianco = np.clip((-9.4-X)/.8,0.,1.)*np.clip((D-10.7)/.5,0.,1.)
    fianco = np.maximum(fianco,1.*(X < -18.9))
    selvatico = np.maximum(monte,fianco)
    corda = dalla_linea(X,D,via_al_castello)
    Z = suolo(X,D)
    Z = Z+selvatico*np.clip(corda/.5,.15,1.)*(.17*bd._fractal(.8*X,.8*D,12,4)+.09*bd._fractal(2.3*X,2.3*D,13,3))
    spiana = np.exp(-(np.hypot(np.maximum(0.,np.abs(X-cima[0])-4.4),np.maximum(0.,np.abs(D-cima[1])-1.6))/.6)**2)
    Z = Z*(1.-spiana)+spiana*np.minimum(Z,cima[2]-.05)
    Z = Z-.7*np.maximum(0.,D-27.)*(1.-suave((X-9.6)/1.5))-.03-.09*suave((X-8.)/3.)*suave((D-12.)/2.)
    # Behind the containers the hillside begins above the flat port yard.
    # Follow the first row with a stone retaining wall down to the paving.
    wall = Frame('Porto • muro di sostegno')
    for i in range(len(x)-1):
        if -19.3 < x[i] < -12.3:
            a,b = [(float(x[j]),float(base[j]),max(.0,float(Z[j,0]))+.023) for j in (i,i+1)]
            wall.face([(*a[:2],-.16),(*b[:2],-.16),b,a],'Pietra del molo')
    gx, gd = np.gradient(Z,x,axis=0), np.gradient(Z,axis=1)/np.gradient(D,axis=1)
    ripido = np.hypot(gx,gd)
    fin = bd._fractal(.5*X+7.,.5*D,21,3)
    vicino = np.exp(-(np.hypot(np.maximum(0.,np.abs(X-cima[0])-5.),np.maximum(0.,np.abs(D-cima[1])-2.))/1.1)**2)
    borgo = np.clip((15.2-D)/.8,0.,1.)*np.clip((X+9.6)/.5,0.,1.)
    borgo = np.maximum(borgo*(1.-np.clip(1.6*selvatico-.1,0.,1.)),suave((X-9.)/.8))
    campi = dict(Vicolo=borgo, Macchia=np.clip(.55*selvatico+.6*fin,0.,1.),
                 Roccia=np.clip((ripido-.74)*1.1,0.,.7)*selvatico+.3*vicino*monte+.45*np.clip((ripido-1.)*2.,0.,1.)*(X < -18.),
                 Terra=np.clip(.25*monte+.7*np.exp(-(corda/.45)**2),0.,1.), Sentiero=np.clip((.17-corda)/.05,0.,1.)*monte)
    n = len(t)
    i, j = np.meshgrid(np.arange(len(x)-1),np.arange(n-1),indexing='ij')
    q = (i*n+j).ravel()
    ob = mesh('Castle hill',[xyz(*p) for p in np.stack((X.ravel(),D.ravel(),Z.ravel()),1).tolist()],np.stack((q,q+n,q+n+1,q+1),1).tolist(),'Pendio',True)
    for nome,valori in campi.items():
        ob.data.attributes.new(name=nome,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(valori,0.,1.).ravel().astype(np.float32))


def montagne():
    """Four planes of mountains, each paler than the one before: green hills, San Liberatore, the limestone ridges, and far off the Lattari and the Picentini."""
    piede = .472
    lontane = dict(rock=('a9a3a0','7f7a80'),cover=('4f6e4c','728a57'),detail=.62)
    bd.mountains('Lattari',[(-31,5.3),(-26,5.5),(-22.5,5.3),(-20.4,6.),(-19.2,6.3),(-18.1,5.6),(-17,5.9),(-15.2,4.9),(-12.6,4.6),(-10.4,4.2),(-8.6,4.1),(-7.2,3.6),(-5.4,3.4),(-3,3.),(2,2.4)],178.,piede,haze=.47,sky=.17,rugged=.62,treeline=.66,seed=11,lights=(22,-21,-8),**lontane)
    bd.mountains('Picentini',[(-2,2.6),(3,3.),(5,3.3),(6.8,3.9),(8.3,4.8),(9.4,4.3),(10.9,3.9),(12.6,4.7),(14.2,5.7),(15.4,5.1),(16.9,6.),(18.3,5.4),(19.8,5.7),(21.5,5.),(24,4.6),(31,4.2)],208.,piede,haze=.52,sky=.2,rugged=.66,snow=5.05,treeline=.6,seed=12,**lontane)
    bd.mountains('Calcari',[(-10,1.8),(-7.6,2.6),(-6,3.1),(-4,3.4),(0,3.6),(4,3.4),(5.8,3.),(7.2,3.35),(8.6,2.9),(10.2,3.5),(12.,3.9),(13.6,3.3),(15.8,2.9),(18,3.5),(20,3.9),(22,3.5),(31,3.)],142.,piede,haze=.31,sky=.12,rugged=.56,rock=('beb5a6','8e877b'),cover=('4a7040','7a9650'),treeline=.74,seed=13,detail=.7,lights=(44,4,21))
    cono = bd.mountains('San Liberatore',[(-22,1.6),(-18.4,2.3),(-16.2,3.4),(-14.4,4.5),(-13.2,5.2),(-12.6,5.5),(-11.8,5.),(-10.6,4.),(-9.3,3.1),(-7.8,2.5),(-6,2.),(-2,1.4)],116.,piede,haze=.17,sky=.08,rugged=.6,rock=('bdb29c','887f6c'),cover=('446a38','74913f'),treeline=.78,seed=14,extent=23.,detail=.68)
    colli = bd.hills('Colli',[(-31,1.9),(-21,2.1),(-17,2.6),(-14.6,2.3),(-12,2.5),(-9.5,2.),(-7.6,2.),(-5,2.3),(0,2.9),(4,2.7),(6,2.1),(7.6,2.3),(9.4,1.9),(11,2.2),(13.4,2.7),(15.6,2.2),(17.8,2.),(20,2.6),(22,2.4),(31,2.)],94.,piede,haze=.09,woods=('3b6232','7a9a45'),canopy=.06,seed=15,detail=.8,lights=(70,6,21))
    # The cross on San Liberatore, a village and its church on the hills to the right.
    croce = city_parts()
    croce.block(0.,0.,.17,.035,.035,.42,'Cemento bianco')
    croce.block(0.,0.,.27,.2,.035,.035,'Cemento bianco')
    bd.put(croce,'Croce',*cono.crest(-12.6),0.,haze=.15,paint=True)
    r = Random(6)
    n = 0
    for u0,t0,quante_ in ((7.6,.36,9),(13.3,.34,12),(19.4,.36,10)):
        for _ in range(quante_):
            u, t = u0+r.gauss(0.,.62), t0+r.uniform(-.15,.15)
            paese = city_parts()
            w, h = r.uniform(.2,.34), r.uniform(.15,.27)
            paese.block(0.,0.,.5*h-.06,w,.2,h+.12,r.choice(('Crema','Paglierino','Bianco sporco','Rosa antico','Stucco','Ocra')))
            paese.add([(-.55*w,-.12,h),(.55*w,-.12,h),(.55*w,.12,h),(-.55*w,.12,h),(-.5*w,0.,h+.08),(.5*w,0.,h+.08)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],'Coppi rossi')
            for k in range(2):
                paese.block((k-.5)*.4*w,-.101,.55*h,.05,.006,.07,'Buio')
            bd.put(paese,'Paesi %d'%n,*colli.slope(u,t),r.uniform(-.35,.35),haze=.14,flood=.1,paint=True,scale=1.15)
            n += 1
        chiesa = city_parts()
        chiesa.block(0.,0.,.3,.13,.13,.7,'Crema')
        chiesa.add([(-.08,-.08,.65),(.08,-.08,.65),(.08,.08,.65),(-.08,.08,.65),(0.,0.,.85)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Coppi rossi')
        bd.put(chiesa,'Paesi • campanile %d'%n,*colli.slope(u0+.1,t0-.02),0.,haze=.14,flood=.2,paint=True,scale=1.15)


# --- Planting ------------------------------------------------------------------------------------------

def palma(f, h, rng, vicina=True):
    """A date palm of the seafront: a stout stem with old leaf bases, long feathered fronds, the lowest ones hanging, and dates."""
    storto, r = rng.uniform(-.05,.05)*h, .042*h**.7
    f.tube((0.,0.,-.05),(storto*.4,0.,h*.5),r*1.25,'Stipite',r*.9,n=7 if vicina else 5)
    f.tube((storto*.4,0.,h*.5),(storto,0.,h),r*.9,'Stipite',r*1.25,n=7 if vicina else 5)
    chioma = f.child(storto,0.,h,name='Crown clusters • palme')
    prima = len(chioma.parts.faces)
    chioma.lump(0.,0.,-.03,r*1.9,r*1.9,r*2.2,'Palma 1',rng,n=6)
    quante, passi_ = (22,6) if vicina else (15,4)
    for i in range(quante):
        a, y = 2.39996*i+rng.uniform(-.12,.12), i/(quante-1.)
        lunga = .6*h**.5*rng.uniform(.88,1.12)*(1.-.18*y)
        mat = 'Palma %d'%min(6,int(1.+3.4*y+rng.random()*1.9))
        def punto(t):
            q = lunga*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),lunga*((.44+.8*y)*t-(1.16-.55*y)*t*t)
        spina = [punto(j/passi_) for j in range(passi_+1)]
        for j in range(passi_):
            p, q = spina[j], spina[j+1]
            u, v = [(.07 if vicina else .13)*lunga*sin(pi*(.08+.9*k/passi_)) for k in (j,j+1)]
            for s in (-1,1):
                bordo = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                chioma.face([p,q,bordo[1],bordo[0]][::s],mat)
                if vicina and j:
                    leaf(chioma,p,lunga*(.3-.023*j),lunga*.048,a+s*(1.15-.075*j),-lunga*(.1+.02*j),mat)
    if vicina:
        for a in (.6,2.7,4.6):
            chioma.lump(.17*lunga*cos(a),.17*lunga*sin(a),-.13*lunga,.05*lunga,.05*lunga,.12*lunga,'Arancio',rng,n=5,bands=2)
    chioma.finish_crown(prima)


def chioma(f, nome, famiglia, h, r, rng, *, quanti=7, piatta=.65, tronco=True, toni=(2,4), n=6):
    """A crown made of sprays on a trunk."""
    if tronco:
        f.tube((0.,0.,-.06),(.03*h,0.,h*.62),.05*h**.7,'Corteccia',.03*h**.7,n=6)
    c = f.child(name=nome)
    prima = len(c.parts.faces)
    for i in range(quanti):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/quanti)
        s = r*rng.uniform(.42,.58)
        c.spray(q*cos(a),q*sin(a),h*.78+(r*.3-q*.42)*piatta+rng.uniform(-.04,.04)*h,s,s,s*(piatta+.05),'%s %d'%(famiglia,rng.randint(*toni)),rng,n=n)
    c.finish_crown(prima)


def pino(f, h, rng, quanti=6):
    """An umbrella pine: a bare trunk that forks below a wide flat crown."""
    for s in (-1,1):
        f.tube((.02*h,0.,.5*h),(.02*h+s*.2*h,.08*s*h,.76*h),.022*h**.7,'Corteccia',.012*h**.7,n=4)
    chioma(f,'Pinus pinea','Pino',h,.45*h,rng,quanti=quanti,piatta=.34)


def cipresso(f, h, rng, n=4):
    f.tube((0.,0.,-.06),(0.,0.,.2*h),.03*h**.7,'Corteccia',n=5)
    c = f.child(name='Crown clusters • cipressi')
    prima = len(c.parts.faces)
    for i in range(n):
        t = (i+.4)/n
        r = .1*h*(1.12-.86*t)
        c.spray(0.,0.,h*(.12+.84*t),r,r,.72*h/n,'Cipresso %d'%(1+i//2),rng,n=4)
    c.finish_crown(prima)


def limone(f, h, rng, frutti=10, quanti=4):
    """A lemon tree with a round crown full of fruit."""
    f.tube((0.,0.,-.03),(0.,0.,h*.6),.03*h,'Corteccia',.022*h,n=5)
    c = f.child(name='Crown clusters • limoni')
    prima = len(c.parts.faces)
    r = .36*h
    for i in range(quanti):
        a, q, s = 2.39996*i+rng.random(), .45*r*sqrt(i/3.), r*rng.uniform(.66,.78)
        c.spray(q*cos(a),q*sin(a),h*.74+(.2*r if i == 0 else 0.),s,s,s*.86,'Limone verde %d'%rng.randint(2,4),rng,n=5)
    for i in range(frutti):
        a, t = 2.39996*i, 1.-1.6*(i+.5)/frutti
        q = sqrt(1.-t*t)*.98
        c.lump(r*q*cos(a),r*q*sin(a),h*.74+.8*r*t,.05*h,.05*h,.06*h,'Limone maturo',n=5,bands=2)
    c.finish_crown(prima)


def cespuglio(nome, x, d, z, r, famiglia, rng, toni=(1,2,2,3,4), basso=.62, n=5):
    """A cushion of leaves on the ground."""
    f = Frame(nome,x,d,z-.12*r,rng.uniform(0.,360.))
    prima = len(f.parts.faces)
    f.spray(0.,0.,.4*r,r,r*rng.uniform(.7,1.),basso*r,'%s %d'%(famiglia,rng.choice(toni)),rng,n=n)
    f.finish_crown(prima)


def vasi(f, punti, rng, k=1.):
    """Terracotta pots with flowers, given as (x, d, z)."""
    g = f.child(name='Terrace flowers • vasi')
    for x,d,z in punti:
        f.box(x,d,z+.03*k,.075*k,.07*k,.06*k,'Cotto')
        g.lump(x,d,z+.09*k,.065*k,.055*k,.05*k,'Leccio %d'%rng.randint(3,5),rng,n=5,bands=2)
        g.lump(x+rng.uniform(-.02,.02)*k,d-.02*k,z+.115*k,.05*k,.045*k,.035*k,'Fiore %d'%rng.choice((0,0,1,1,2,3)),rng,n=5,bands=2)


# --- Joinery and street life -----------------------------------------------------------------------------

def finestra(f, x, z, w, h, rng, *, cornice='Cornice', persiane=None, aperte=True, d=0., acceso=False, cimasa=False):
    """A window in a painted surround with two leaves, and louvred shutters that stand open or are pulled to."""
    pannello(f,x,d-.006,z+h*.5,w+.07,h+.07,cornice)
    if persiane and not aperte:
        for s in (-1,1):
            pannello(f,x+s*w*.25,d-.014,z+h*.5,w*.48,h,persiane)
    else:
        for s in (-1,1):
            pannello(f,x+s*w*.245,d-.012,z+h*.5,w*.43,h*.93,vetro(rng,acceso))
        if persiane:
            for s in (-1,1):
                f.box(x+s*w*.78,d-.014,z+h*.5,w*.46,.02,h*1.02,persiane)
    if cimasa:
        f.box(x,d-.025,z+h+.065,w+.14,.05,.026,cornice)


def balcone(f, x, z, w, rng, *, fondo=.17, d=0., fiori=.5, lastra='Cornice'):
    """A balcony with an iron rail."""
    f.box(x,d-fondo*.5,z-.02,w,fondo,.036,lastra)
    f.box(x,d-fondo,z+.21,w,.015,.015,'Ferro')
    n = max(4,round(w/.085))
    for i in range(n+1):
        pannello(f,x+w*(i/n-.5)*.98,d-fondo-.002,z+.1,.01,.21,'Ferro')
    for s in (-1,1):
        f.box(x+s*w*.5,d-fondo*.5,z+.21,.013,fondo,.013,'Ferro')
    if rng.random() < fiori:
        vasi(f,[(x+w*u,d-fondo+.05,z) for u in ((-.3,.28) if w < .45 else (-.38,-.05,.36))],rng,.9)


def bottega(f, x, z, w, h, rng, d=0., tenda=None):
    """A shop front below an awning."""
    pannello(f,x,d-.006,z+h*.5,w+.08,h+.05,rng.choice(('Travertino','Cornice','Portone')))
    n = 2 if w < .5 else 3
    for i in range(n):
        pannello(f,x+w*((i+.5)/n-.5),d-.012,z+h*.46,w/n-.025,h*.86,vetro(rng,True))
    if tenda:
        tendone(f,x,d,z+h+.02,w+.14,.3,.13,tenda,strisce=2*n+1)


def tendone(f, x, d, z, w, esce, cala, mat, altra='Tela', strisce=5):
    """A striped awning that slopes down from a wall, with a valance."""
    for i in range(strisce):
        a, b, m = x+w*(i/strisce-.5), x+w*((i+1)/strisce-.5), altra if i%2 else mat
        f.face([(a,d-esce,z-cala),(b,d-esce,z-cala),(b,d,z),(a,d,z)],m)
        f.face([(a,d-esce-.003,z-cala-.045),(b,d-esce-.003,z-cala-.045),(b,d-esce,z-cala),(a,d-esce,z-cala)],m)
    f.face([(x+w*.5,d-esce,z-cala),(x+w*.5,d,z-cala),(x+w*.5,d,z)],mat)
    f.face([(x-w*.5,d,z-cala),(x-w*.5,d-esce,z-cala),(x-w*.5,d,z)],mat)


def ombrellone(f, r, tela, altra='Tela', h=.6, lati=8):
    """A sunshade in two colours on a white pole."""
    f.tube((0.,0.,-.05),(0.,0.,h+.1),.012,'Bianco',n=4)
    giro = [(r*cos(2*pi*i/lati),r*sin(2*pi*i/lati),h) for i in range(lati)]
    for i in range(lati):
        m = tela if i%2 else altra
        f.face([giro[i],giro[(i+1)%lati],(0.,0.,h+.32*r)],m)
        f.face([(*giro[i][:2],h-.05),(*giro[(i+1)%lati][:2],h-.05),giro[(i+1)%lati],giro[i]],m)


def lampione(f, h=1.1, bracci=2, luce=True, watt=4.):
    """A cast-iron lamp post with lanterns on curved arms."""
    tornio(f,[(-.03,.06*h),(.05*h,.06*h),(.08*h,.034*h),(.22*h,.02*h),(.86*h,.014*h)],'Ferro',6)
    for s in ((-1,1) if bracci == 2 else (1,)):
        q = s*.16*h
        f.line([(0.,0.,.8*h),(.5*q,0.,.93*h),(q,0.,.95*h)],.011*h,'Ferro',n=4)
        f.lump(q,0.,.87*h,.045*h,.045*h,.05*h,'Lampada',n=6)
        tornio(f,[(.91*h,.06*h),(.94*h,.04*h),(.96*h,.01*h)],'Ferro',6,x=q)
    if luce:
        f.light('Lampione',(0.,-.03,.8*h),watt*h*h,.1*h,'ffc27c')


vestiti = ('Bianco','Bianco','Azzurro','Rosso','Giallo','Celeste','Verde','Rosa','Lilla','Blu','Arancio','Turchese','Tela')
costumi = ('Rosso','Azzurro','Giallo','Turchese','Arancio','Rosa','Verde','Blu','Nero','Bianco','Lilla')
pelli = ('Pelle','Pelle','Pelle chiara','Pelle scura')
chiome = ('Capelli','Capelli','Capelli chiari','Nero')


def testa(f, rng, x, d, z, h, pelle, paglia=.16):
    f.lump(x,d,z,.065*h,.07*h,.085*h,pelle,n=6,bands=2)
    if rng.random() < paglia:
        tornio(f,[(z+.05*h,.15*h),(z+.065*h,.15*h),(z+.07*h,.075*h),(z+.13*h,.06*h)],'Panna',7,x=x,d=d)
    else:
        f.tube((x,d+.012*h,z+.02*h),(x,d+.012*h,z+.1*h),.077*h,rng.choice(chiome),.045*h,n=6)


def persona(f, rng, h=.33):
    """Someone on a stroll, in trousers, shorts or a summer dress."""
    h *= rng.uniform(.88,1.08)
    pelle, tessuto = rng.choice(pelli), rng.choice(vestiti)
    passo, gonna, corti = rng.uniform(.03,.11)*h, rng.random() < .32, rng.random() < .45
    sotto = pelle if gonna or corti else rng.choice(('Blu','Panna','Grigio','Bianco'))
    for s in (-1,1):
        f.tube((s*.05*h,s*passo,0.),(s*.045*h,0.,.46*h),.036*h,sotto,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*passo,.46*h),.028*h,pelle,n=3)
    if gonna:
        f.tube((0.,0.,.27*h),(0.,0.,.56*h),.15*h,tessuto,.085*h,n=6)
    elif corti:
        f.tube((0.,0.,.32*h),(0.,0.,.52*h),.115*h,rng.choice(costumi),.1*h,n=6)
    f.tube((0.,0.,.5*h),(0.,0.,.8*h),.09*h,tessuto,.118*h,n=6)
    testa(f,rng,0.,0.,.9*h,h,pelle)


def gente(f, gruppi, rng, h=.33):
    """Couples and small groups around (x, d, z, how many) of a frame."""
    for x,d,z,n in gruppi:
        a = rng.uniform(0.,2*pi)
        for k in range(n):
            r = (k-(n-1)*.5)*.18
            persona(f.child(x+r*cos(a)+rng.uniform(-.03,.03),d+r*sin(a)+rng.uniform(-.03,.03),z,rng.uniform(0.,360.)),rng,h*(.66 if n > 2 and k == n-1 else 1.))


def seduto(f, rng, h=.34, z=.1, tessuto=None, braccia=0.):
    """Someone on a seat whose top is at z, looking towards negative depth. braccia stretches the arms forward."""
    pelle, tessuto = rng.choice(pelli), tessuto or rng.choice(vestiti)
    f.tube((0.,.02*h,z),(0.,.04*h,z+.36*h),.1*h,tessuto,.118*h,n=6)
    for s in (-1,1):
        f.tube((s*.055*h,.0,z+.05*h),(s*.07*h,-.24*h,z+.05*h),.055*h,rng.choice((pelle,'Blu','Panna')),.045*h,n=4)
        f.tube((s*.07*h,-.24*h,z+.05*h),(s*.07*h,-.24*h,max(.0,z-.2*h)),.042*h,pelle,n=3)
        f.tube((s*.115*h,.03*h,z+.32*h),(s*.1*h,(-.12-braccia)*h,z+.16*h+.1*braccia*h),.028*h,pelle,n=3)
    testa(f,rng,0.,.03*h,z+.46*h,h,pelle)


def bagnante(f, rng, posa, h=.36):
    """Someone in a swimsuit: lying on a towel, standing, or in the sea up to the shoulders."""
    pelle, costume, lei = rng.choice(pelli), rng.choice(costumi), rng.random() < .5
    if posa == 'steso':
        f.box(0.,0.,.008,.24,.54,.016,rng.choice(costumi))
        f.lump(0.,.06,.045,.07,.12,.04,costume if lei else pelle,n=6)
        f.lump(0.,-.06,.04,.065,.06,.036,costume,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.033,-.08,.035),(s*.045,-.25,.026),.024,pelle,.017,n=4)
            f.tube((s*.065,.14,.038),(s*.1,.0,.024),.014,pelle,n=3)
        f.lump(0.,.215,.048,.037,.042,.04,rng.choice(chiome),n=6,bands=2)
        return
    h *= rng.choice((.66,.92,1.,1.,1.06))
    passo = rng.uniform(.03,.13)*h
    f = f.child(0.,0.,-.62*h if posa == 'acqua' else 0.)
    for s in (-1,1):
        if posa != 'acqua':
            f.tube((s*.05*h,s*passo,0.),(s*.045*h,0.,.46*h),.036*h,pelle,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.17*h,-s*passo,.46*h) if posa != 'acqua' else (s*.34*h,-.1*h,.66*h),.03*h,pelle,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.56*h),.095*h,costume,.09*h,n=6)
    f.tube((0.,0.,.56*h),(0.,0.,.8*h),.085*h,costume if lei else pelle,.115*h,n=6)
    testa(f,rng,0.,0.,.9*h,h,pelle,.08)


def tavolino(f, rng, sedie=3):
    """A round table. About half of the chairs are taken."""
    tornio(f,[(-.01,.014),(.155,.014),(.156,.1),(.172,.1)],'Bianco',8)
    tono, a = rng.choice(('Legno','Azzurro','Bianco','Verde bottiglia')), rng.uniform(0.,360.)
    for i in range(sedie):
        g = f.child(0.,0.,0.,a+360.*i/sedie)
        g.box(0.,-.2,.045,.075,.075,.09,tono)
        g.box(0.,-.244,.15,.085,.012,.13,tono)
        if rng.random() < .5:
            seduto(g.child(0.,-.19,0.,180.),rng,.32,.09)


def panchina(f, w=.5):
    """A bench of stone and slats."""
    for s in (-1,1):
        f.box(s*w*.36,0.,.05,.06,.14,.1,'Travertino')
    f.box(0.,-.01,.108,w,.13,.016,'Legno')
    f.box(0.,.068,.19,w,.018,.11,'Legno')
    for s in (-1,1):
        f.box(s*w*.36,.072,.15,.03,.02,.16,'Ferro')


def automobile(f, tono, rng, furgone=False):
    """A small car, bow towards +x."""
    l, w = (.78,.32) if not furgone else (.95,.36)
    h = .125 if not furgone else .2
    f.box(0.,0.,.05+h*.5,l,w,h,tono)
    a, b = (-.42*l,.2*l) if not furgone else (-.48*l,.3*l)
    z0, z1 = .05+h, .05+h+(.12 if not furgone else .17)
    base = [(a,-w*.46),(b,-w*.46),(b,w*.46),(a,w*.46)]
    cima_ = [(a+.08,-w*.38),(b-.14,-w*.38),(b-.14,w*.38),(a+.08,w*.38)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*base[i],z0),(*base[j],z0),(*cima_[j],z1),(*cima_[i],z1)],'Cristallo')
    f.face([(*p,z1) for p in cima_],tono)
    for x in (-.3*l,.3*l):
        for s in (-1,1):
            f.tube((x,s*w*.36,.055),(x,s*w*.52,.055),.055,'Gomma',n=8)
            f.face([(x+.03*cos(t),s*w*.523,.055+.03*sin(t)) for t in (pi*i/3 for i in range(6))][::-s],'Zinco')
    for s in (-1,1):
        f.box(l*.5,s*w*.32,.12,.012,.05,.03,'Lampada')
        f.box(-l*.5,s*w*.34,.125,.012,.05,.03,'Fanale rosso')


# --- The castle of Arechi ----------------------------------------------------------------------------------

def merli(f, a, b, z, spesso=.13, largo=.19, vuoto=.14, alto=.2, mat='Pietra del castello', angolo=False):
    """Battlements along the outer edge of a wall from a to b. angolo puts a post on the corner at a and leaves the one at b to the next side."""
    lungo = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child(a[0],a[1],z,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    da = .5*vuoto
    if angolo:
        g.box(.5*spesso,spesso*.5,alto*.5,spesso,spesso,alto,mat)
        g.box(.5*spesso-.0075,spesso*.5,alto+.012,spesso+.015,spesso+.03,.024,'Travertino')
        da = spesso+vuoto
        lungo -= spesso
    n = max(1,round((lungo-da)/(largo+vuoto)))
    passo = (lungo-da)/n
    for i in range(n):
        x = da+i*passo+.5*(passo-vuoto)
        g.box(x,spesso*.5,alto*.5,passo-vuoto,spesso,alto,mat)
        g.box(x,spesso*.5,alto+.012,passo-vuoto+.03,spesso+.03,.024,'Travertino')


def cortina(f, a, b, z0, z1, spesso=.34, mat='Pietra del castello', feritoie=True, sotto=.9, basso=None):
    """A curtain wall. z0 is the ground at its foot. The foot spreads and goes on below the ground. Returns nothing."""
    lungo = hypot(b[0]-a[0],b[1]-a[1])
    g = f.child(a[0],a[1],0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    g.face([(0.,-.16,z0-sotto),(lungo,-.16,z0-sotto),(lungo,0.,z0+.28),(0.,0.,z0+.28)],mat)
    g.face([(0.,0.,z0+.28),(lungo,0.,z0+.28),(lungo,0.,z1),(0.,0.,z1)],mat)
    g.face([(lungo,spesso,z0-.1),(0.,spesso,z0-.1),(0.,spesso,z1),(lungo,spesso,z1)],mat)
    piano(g,lungo*.5,spesso*.5,z1,lungo,spesso,'Terrazzo')
    g.box(lungo*.5,-.012,z1-.05,lungo,.035,.035,'Travertino')
    merli(f,a,b,z1,mat=mat)
    if feritoie:
        # The weathered base and the pale course above it carry round each corner.
        g.box(lungo*.5,-.02,z0+.264,lungo,.065,.069,'Tufo')
        for i in range(max(1,int(lungo/.75))):
            x = lungo*(i+.5)/max(1,int(lungo/.75))
            pannello(g,x,-.008,z0+.28+.52*(z1-z0-.28),.047,.25,'Buio')


def torre(f, x, d, giro, w, z0, z1, mat='Pietra del castello', sotto=1., finestre=(), alto=.21):
    """A square tower with a spreading foot, a corbelled crown and battlements."""
    g = f.child(x,d,0.,giro)
    h, p = w*.5, .1
    basso = [(-h-p,-h-p),(h+p,-h-p),(h+p,h+p),(-h-p,h+p)]
    su = [(-h,-h),(h,-h),(h,h),(-h,h)]
    for i in range(4):
        j = (i+1)%4
        g.face([(*basso[i],z0-sotto),(*basso[j],z0-sotto),(*su[j],z0+.32),(*su[i],z0+.32)],mat)
        g.face([(*su[i],z0+.32),(*su[j],z0+.32),(*su[j],z1-.16),(*su[i],z1-.16)],mat)
    k = h+.045
    corona = [(-k,-k),(k,-k),(k,k),(-k,k)]
    for i in range(4):
        j = (i+1)%4
        g.face([(*su[i],z1-.16),(*su[j],z1-.16),(*corona[j],z1-.09),(*corona[i],z1-.09)],'Travertino')
    prisma(g,corona,z1-.09,z1,mat,'Terrazzo')
    for i in range(4):
        merli(g,corona[i],corona[(i+1)%4],z1,.11,.17,.12,alto,mat,True)
        if w>.7:
            mensole = g.child(0.,0.,0.,i*90.)
            for u in np.linspace(.096-h,h-.096,round(w/.23)):
                mensole.box(float(u),-h-.016,z1-.205,.083,.108,.157,'Pietra scura')
    for lato,u,z,ww,hh in finestre:
        q = g.child(0.,0.,0.,90.*lato)
        arco(q,u,z,ww,hh,'Buio',-h,6,'Travertino',.03)
    return g


def castello():
    """The long pale walls on the top of the hill, with the keep, the halls inside and the lower wall with its gate."""
    x0, d0, z = cima
    f = Frame('Castello',x0,d0,z)
    giro = [(-4.7,-.9),(-2.6,-1.65),(.2,-1.75),(2.6,-1.45),(4.6,-.7),(4.5,1.1),(2.2,1.7),(-2.2,1.75),(-4.6,1.)]
    alti = (1.12,1.24,1.24,1.12,1.05,1.1,1.1,1.1,1.05)
    for i,(p,q) in enumerate(zip(giro,giro[1:]+giro[:1])):
        davanti = i < 4 or i == 8
        cortina(f,p,q,0.,alti[i],sotto=1.1 if davanti else .5,feritoie=davanti)
    f.face([(*p,.12) for p in giro],'Lastra')
    torre(f,-4.55,-.72,22.,.98,0.,1.86,finestre=((0,0.,1.1,.1,.16),))
    torre(f,-2.6,-1.5,8.,.8,0.,1.6,finestre=((0,0.,1.,.09,.15),))
    torre(f,2.62,-1.32,-14.,.86,0.,1.56,finestre=((0,0.,.98,.09,.15),))
    torre(f,4.42,-.55,-28.,1.02,0.,1.8,finestre=((0,0.,1.05,.1,.16),(3,0.,1.05,.1,.16)))
    torre(f,4.3,1.05,20.,.8,0.,1.56)
    torre(f,-4.4,.95,-14.,.82,0.,1.5)
    # The keep with two-light windows, and a stair turret beside it.
    m = torre(f,1.25,.18,3.,1.62,.0,2.42,alto=.24)
    for lato in (0,3,1):
        q = m.child(0.,0.,0.,90.*lato)
        for u in (-.42,.42):
            arco(q,u,1.62,.2,.2,'Travertino',-.81,8,'Travertino',.035)
            for s in (-1,1):
                arco(q,u+s*.047,1.63,.075,.17,'Buio',-.816,6)
        for u in (-.42,0.,.42):
            pannello(q,u,-.815,1.05,.04,.17,'Buio')
        q.box(0.,-.82,1.48,1.6,.03,.03,'Travertino')
    torre(f,.18,.45,3.,.52,.0,2.0,alto=.17,finestre=((0,0.,1.5,.07,.12),))
    # The halls: walls with windows, tiled roofs.
    for x,d,w,l,h,giro_,tetto in ((-1.55,-.25,2.35,1.05,1.42,2.,'due'),(-3.35,.12,1.3,.95,1.3,14.,'due'),(2.95,.25,1.35,1.05,1.36,-10.,'quattro')):
        g = f.child(x,d,0.,giro_)
        prisma(g,pianta(w,l),0.,h,'Intonaco')
        n = round(w/.36)
        for i in range(n):
            arco(g,w*((i+.5)/n-.5),1.0,.12,.14,'Buio',0.,6,'Travertino',.025)
        if tetto == 'due':
            falde(g,w,l,h,.42,'Coppi vecchi','Intonaco')
        else:
            padiglione(g,w,l,h,.42,'Coppi rossi')
    # The lower wall, which follows the slope, and the gate where the track arrives.
    linea = [(-4.6,-2.45),(-3.1,-3.),(-1.3,-3.35),(.62,-3.42)], [(1.5,-3.4),(2.9,-3.15),(4.3,-2.4),(5.05,-1.35)]
    for tratto in linea:
        punti = []
        for p,q in zip(tratto,tratto[1:]):
            m = max(1,round(hypot(q[0]-p[0],q[1]-p[1])/.8))
            punti += [(p[0]+(q[0]-p[0])*j/m,p[1]+(q[1]-p[1])*j/m) for j in range(m)]
        punti.append(tratto[-1])
        for p,q in zip(punti,punti[1:]):
            terra = min(quota(x0+p[0],d0+p[1]),quota(x0+q[0],d0+q[1]))-z
            alto = max(quota(x0+p[0],d0+p[1]+.2),quota(x0+q[0],d0+q[1]+.2))-z+.42
            cortina(f,p,q,terra,alto,.2,'Pietra scura',False,.35)
    terra = quota(x0+1.05,d0-3.45)-z
    for s in (-1,1):
        torre(f,1.06+s*.5,-3.42,0.,.4,terra,terra+1.02,'Pietra scura',.5,alto=.13)
    g = f.child(1.06,-3.4,terra)
    prisma(g,pianta(.62,.24),-.3,.82,'Pietra scura','Terrazzo')
    arco(g,0.,0.,.32,.32,'Buio',0.,8,'Travertino',.05)
    merli(g,(-.3,0.),(.3,0.),.82,.1,.12,.09,.13,'Pietra scura')
    # The flag on the keep, visitors on the walls, floodlights.
    f.tube((1.25,.18,2.4),(1.25,.18,3.12),.016,'Bianco',.01,n=5)
    f.lump(1.25,.18,3.13,.022,.022,.022,'Bronzo',n=5,bands=2)
    p = f.p(1.25,.18,3.1)
    tricolour('Castello • bandiera',p.x*C-p.y*S,p.x*S+p.y*C,p.z,.52,('2e8f57','f6f3ea','cf3a35'),radians(-8.),vertical=True)
    rng = Random(4)
    g = f.child(name='Castello • gente')
    for x,d in ((-3.7,-1.1),(-1.2,-1.55),(-.9,-1.55),(1.4,-1.46),(3.4,-1.),(3.55,-.95)):
        persona(g.child(x,d,1.18,rng.uniform(-60.,60.)),rng,.27)
    for x,d,w,tx,tz in ((-3.7,-2.55,15.,-3.7,1.3),(-1.3,-2.95,20.,-1.1,1.1),(1.7,-2.95,24.,1.4,1.6),(3.9,-2.1,14.,4.1,1.3),(-1.6,-4.7,13.,-1.3,-.4),(3.1,-4.5,12.,2.6,-.4)):
        qx, qd = x0+x, d0+d
        lamp('Castello • riflettore',xyz(qx,qd,quota(qx,qd)+.42),w,.25,'ffd49a',xyz(x0+tx,d0-.7,z+tz))
    f.light('Castello • luce',(-1.,-1.3,1.7),5.,.14,'ffbf74')
    f.light('Castello • luce',(1.25,-1.35,1.75),6.,.14,'ffbf74')


def bastiglia_():
    """The small watch-tower on the ridge behind the castle."""
    x, d, _ = bastiglia
    f = Frame('Bastiglia',x,d,quota(x,d),-8.)
    prisma(f,[(-.62,-.5),(.62,-.5),(.62,.55),(-.62,.55)],-.6,.42,'Pietra scura','Terrazzo')
    for i,(a,b) in enumerate((((-.62,-.5),(.62,-.5)),((.62,-.5),(.62,.55)),((-.62,.55),(-.62,-.5)))):
        merli(f,a,b,.42,.09,.13,.1,.12,'Pietra scura')
    torre(f,.05,.05,0.,.62,0.,1.22,'Pietra del castello',.3,((0,0.,.78,.09,.14),),.15)
    f.light('Bastiglia',(-.2,-.75,.6),5.,.12,'ffc27c')


# --- The cathedral of Saint Matthew ----------------------------------------------------------------------------

def campanile(f):
    """Two storeys of travertine, two of brick with paired arches, and a round top with interlaced arches below a small dome."""
    h = .51
    piani = ((-.9,1.,h,'Travertino'),(1.,1.95,.49,'Travertino'),(1.95,2.8,.475,'Laterizio'),(2.8,3.55,.46,'Laterizio'))
    for k,(z0,z1,w,mat) in enumerate(piani):
        prisma(f,[(-w,-w),(w,-w),(w,w),(-w,w)],z0,z1,mat,'Travertino')
        f.box(0.,0.,z1-.02,2*w+.09,2*w+.09,.05,'Travertino')
        f.box(0.,0.,z1-.065,2*w+.05,2*w+.05,.04,mat)
        for lato in range(4):
            q = f.child(0.,0.,0.,90.*lato)
            if k == 0:
                arco(q,0.,.05,.24,.34,'Portone',-w,8,'Pietra lavica',.05)
                for s in (-1,1):
                    q.box(s*(w-.04),-w-.004,.45,.1,.03,1.,'Travertino')
            elif k == 1:
                arco(q,0.,1.22,.42,.26,'Buio',-w,10,'Cornice',.05)
                q.box(0.,-w-.012,1.36,.035,.035,.3,'Travertino')
            else:
                base, alta = z0+.14, .34 if k == 2 else .3
                pannello(q,0.,-w-.002,base-.03,.8,.03,'Travertino')
                for s in (-1,1):
                    arco(q,s*.2,base,.27,alta,'Buio',-w,8,'Travertino',.045)
                    q.tube((s*.2,-w-.02,base),(s*.2,-w-.02,base+alta+.03),.018,'Travertino',n=6)
                    for e in (-1,1):
                        arco(q,s*.2+e*.064,base,.1,alta-.02,'Buio',-w-.006,6)
                for x in (-.38,0.,.38):
                    q.box(x,-w-.008,base+.5*alta,.045,.02,alta,'Travertino')
    # The round top: twelve columns carry pointed arches that cross each other.
    r, z0, z1 = .41, 3.55, 4.2
    tornio(f,[(z0,r+.06),(z0+.05,r+.06),(z0+.05,r),(z1,r)],'Laterizio',24)
    n = 12
    for i in range(n):
        a = 2*pi*i/n
        c, s = cos(a), sin(a)
        f.tube(((r+.02)*c,(r+.02)*s,z0+.05),((r+.02)*c,(r+.02)*s,z0+.36),.014,'Travertino',n=5)
        punti = []
        for j in range(9):
            t = j/8.
            b = a+2.*2*pi/n*t                                     # every arch springs over the next column but one
            punti.append(((r+.022)*cos(b),(r+.022)*sin(b),z0+.36+.23*sin(pi*t)**.8))
        f.line(punti,.013,'Travertino' if i%2 else 'Pietra lavica',n=4)
        if i%2 == 0:
            q = f.child(0.,0.,0.,degrees(a)+90.)
            pannello(q,0.,-r-.006,z0+.2,.11,.24,'Buio')
    tornio(f,[(z1,r+.055),(z1+.05,r+.055),(z1+.05,r-.01)],'Travertino',24)
    tornio(f,[(z1+.05,r-.02),(z1+.14,r-.035),(z1+.25,r-.11),(z1+.34,r-.22),(z1+.39,.06),(z1+.4,.02)],'Coppi chiari',24)
    f.lump(0.,0.,z1+.43,.045,.045,.045,'Bronzo',n=6)
    f.tube((0.,0.,z1+.44),(0.,0.,z1+.68),.01,'Ferro',n=4)
    f.box(0.,0.,z1+.6,.11,.014,.014,'Ferro')


def duomo():
    """The bell tower, the court with its two storeys of arches, nave, transept and the three apses to the right."""
    x, d = sagrato
    z = quota(x,d)+.06
    f = Frame('Duomo',x,d,z,-20.)
    campanile(Frame('Campanile',x,d,z,-20.))
    # The court. Its near range is seen from outside, the far one through the opening above it.
    a, b, c, e = -2.3, .75, .52, 3.2
    f.face([(a,c,.02),(b,c,.02),(b,e,.02),(a,e,.02)],'Lastra')
    for x0_,x1_,y0,y1,h in ((a,b,c,c+.5,1.08),(a,a+.5,c+.5,e-.5,1.08),(a,b,e-.5,e,1.3)):
        prisma(f,[(x0_,y0),(x1_,y0),(x1_,y1),(x0_,y1)],-1.,h,'Stucco','Coppi vecchi')
        f.box((x0_+x1_)*.5,(y0+y1)*.5,h+.012,x1_-x0_+.08,y1-y0+.08,.03,'Travertino')
    q = f.child(0.,e-.5,0.)
    for i in range(6):                                                  # the far arcade with antique columns, round stilted arches and two-light windows above
        u = a+.62+(b-a-.75)*(i+.5)/6.
        arco(q,u,.03,.31,.36,'Buio',0.,8,'Pietra lavica' if i%2 else 'Travertino',.03)
        q.tube((u-.2,-.03,.03),(u-.2,-.03,.4),.022,'Travertino',n=6)
        for s in (-1,1):
            arco(q,u+s*.08,.76,.11,.2,'Buio',0.,6,'Travertino',.02)
    q = f.child(0.,c,0.)
    for i in range(5):
        u = a+.42+(b-.42-a-1.02)*(i+.5)/5.
        arco(q,u,.1,.26,.3,'Buio' if i == 2 else 'Intonaco',0.,8,'Travertino',.04)
        finestra(q,u,.68,.14,.2,Random(i),cornice='Travertino')
    f.box((a+b)*.5,c-.012,.6,b-a,.03,.035,'Travertino')
    tornio(f,[(.02,.3),(.12,.3),(.12,.05),(.3,.05),(.3,.17),(.33,.17)],'Travertino',12,x=-.8,d=1.8)
    # Aisles and nave.
    x0_, x1_ = b, 4.6
    prisma(f,[(x0_,.45),(x1_,.45),(x1_,3.3),(x0_,3.3)],-1.4,1.02,'Stucco')
    f.face([(x0_-.04,.39,1.),(x1_+.04,.39,1.),(x1_+.04,1.25,1.3),(x0_-.04,1.25,1.3)],'Coppi vecchi')
    f.face([(x1_+.04,3.36,1.),(x0_-.04,3.36,1.),(x0_-.04,2.5,1.3),(x1_+.04,2.5,1.3)],'Coppi vecchi')
    for x_,s in ((x0_,-1),(x1_,1)):
        f.face([(x_,.45,1.02),(x_,1.25,1.3),(x_,1.25,1.02)][::-s],'Stucco')
        f.face([(x_,2.5,1.02),(x_,2.5,1.3),(x_,3.3,1.02)][::-s],'Stucco')
    f.box((x0_+x1_)*.5,.43,.96,x1_-x0_+.06,.05,.05,'Travertino')
    g = f.child(0.,.45,0.)
    for i in range(6):
        u = x0_+.36+(x1_-x0_-.62)*i/5.
        finestra(g,u,.5,.17,.3,Random(20+i),cornice='Travertino',cimasa=True)
        g.box(u+.31,-.012,.46,.06,.035,1.,'Travertino')
    prisma(f,[(x0_,1.25),(x1_,1.25),(x1_,2.5),(x0_,2.5)],1.,2.06,'Stucco')
    g = f.child(0.,1.25,0.)
    for i in range(7):
        u = x0_+.3+(x1_-x0_-.55)*i/6.
        arco(g,u,1.46,.15,.24,'Vetro 1',0.,8,'Travertino',.03)
        g.box(u+.27,-.01,1.66,.045,.03,.72,'Travertino')
    f.box((x0_+x1_)*.5,1.235,2.03,x1_-x0_+.05,.05,.05,'Travertino')
    n = f.child((x0_+x1_)*.5,1.25,0.)
    falde(n,x1_-x0_,1.25,2.06,.5,'Coppi rossi','Stucco')
    # The front of the nave above the court.
    g = f.child(x0_-.01,1.875,0.,-90.)
    arco(g,0.,1.5,.3,.18,'Vetro 1',0.,10,'Travertino',.05)
    # The transept and the apses.
    t0, t1 = 4.55, 5.5
    prisma(f,[(t0,.12),(t1,.12),(t1,3.63),(t0,3.63)],-1.6,2.02,'Stucco')
    m = .5*(t0+t1)
    f.face([(t0-.07,.06,1.98),(m,.06,2.3),(m,3.69,2.3),(t0-.07,3.69,1.98)],'Coppi rossi')
    f.face([(m,.06,2.3),(t1+.07,.06,1.98),(t1+.07,3.69,1.98),(m,3.69,2.3)],'Coppi rossi')
    f.face([(t0,.12,2.02),(t1,.12,2.02),(m,.12,2.31)],'Stucco')
    f.tube((m,.05,2.31),(m,3.7,2.31),.022,'Coppi rossi',n=5)
    g = f.child(m,.12,0.)
    arco(g,0.,1.2,.3,.34,'Vetro 1',0.,10,'Travertino',.05)
    tornio(g,[(1.93,.001)],'Travertino',4,tappo=False)
    g.box(0.,-.012,1.02,t1-t0+.05,.035,.04,'Travertino')
    for s in (-1,1):
        g.box(s*(t1-t0-.07)*.5,-.008,.45,.08,.03,3.1,'Travertino')
    for y,r,h in ((.62,.4,1.1),(1.87,.56,1.42),(3.12,.4,1.1)):
        giro = [(t1+r*sin(pi*i/12),y-r*cos(pi*i/12)) for i in range(13)]
        for p,q in zip(giro,giro[1:]):
            f.face([(*p,-1.7),(*q,-1.7),(*q,h),(*p,h)],'Laterizio')
            f.face([(t1+1.06*(p[0]-t1),y+1.06*(p[1]-y),h-.03),(t1+1.06*(q[0]-t1),y+1.06*(q[1]-y),h-.03),(t1,y,h+.32)],'Coppi vecchi')
        for i in range(0,13,2):
            p = giro[i]
            f.tube((*p,-.5),(*p,h-.08),.022,'Travertino',n=5)
        for i in range(1,12,2):
            p = giro[i]
            pannello(f.child(p[0],p[1],0.,degrees(pi*i/12)),0.,-.012,h-.42,.1,.3,'Buio')
    # Lights on the walls, people on the square in front.
    f.light('Campanile • luce',(-.5,-1.6,1.),26.,.25,'ffcf94',(0.,0.,3.))
    f.light('Campanile • luce',(1.25,-1.5,.9),20.,.25,'ffcf94',(.1,-.2,2.6))
    f.light('Duomo • luce',(3.,-.9,.9),16.,.2,'ffcf94',(3.,.9,1.5))
    f.light('Duomo • cortile',(-.75,1.9,.75),8.,.15,'ffbf74')


# --- The old town ------------------------------------------------------------------------------------------------

intonaci = ('Ocra','Rosa antico','Crema','Crema','Mattone','Paglierino','Paglierino','Bianco sporco','Bianco sporco','Pesca','Salmone','Salvia','Stucco')
scuri = ('Persiana','Persiana','Persiana chiara','Persiana bruna',None)


def panni(f, x, d, z, w, rng):
    """Washing on a line."""
    f.tube((x-w*.5,d,z),(x+w*.5,d,z),.004,'Ferro',n=3)
    n = max(3,round(w/.15))
    for i in range(n):
        if rng.random() < .88:
            u, h = x+w*((i+.5)/n-.5), rng.uniform(.13,.22)
            f.face([(u-.055,d-.004,z-.005),(u-.055,d-.016,z-h),(u+.055,d-.012,z-h),(u+.055,d-.004,z-.005)],rng.choice(('Bianco','Bianco','Celeste','Rosso','Giallo','Rosa','Tela')))


def terrazza(f, w, l, z, muro, rng, viva=True):
    """A flat roof behind a parapet, with a stair hut, washing, a pergola or a sunshade and pots."""
    s, h = .07, .17
    for x,d,p,q in ((0.,s*.5,w,s),(0.,l-s*.5,w,s),(-w*.5+s*.5,l*.5,s,l-2*s),(w*.5-s*.5,l*.5,s,l-2*s)):
        f.box(x,d,z+h*.5,p,q,h,muro)
    piano(f,0.,l*.5,z+.012,w-2*s,l-2*s,rng.choice(('Terrazzo','Terrazzo','Cotto')))
    if not viva:
        return z+h
    e = rng.choice((-1,1))
    if w > 1.3:
        x = e*(w*.5-.34)
        f.box(x,l*.7,z+.23,.46,.5,.46,muro)
        f.box(x,l*.7,z+.475,.54,.58,.03,'Cotto')
        pannello(f,x,l*.7-.256,z+.18,.16,.34,rng.choice(('Portone','Persiana')))
    k = rng.random()
    if k < .4:
        x0_ = -e*.1*w
        for u in (-.38,.38):
            f.tube((x0_+u,l*.4,z),(x0_+u,l*.4,z+.36),.01,'Ferro',n=3)
        panni(f,x0_,l*.4,z+.35,.76,rng)
    elif k < .6:
        ombrellone(f.child(-e*.16*w,l*.42,z+.01,rng.uniform(0.,90.)),.32,rng.choice(('Tela','Panna','Celeste','Arancio')),'Tela',.42)
        f.box(-e*.16*w+.2,l*.42,z+.07,.12,.12,.12,'Bianco')
    elif k < .85:                                                  # a pergola with a vine
        x0_ = -e*.14*w
        for u in (-.34,.34):
            for v in (.2,.62):
                f.tube((x0_+u,l*v,z),(x0_+u,l*v,z+.36),.013,'Legno',n=3)
            f.tube((x0_+u,l*.14,z+.37),(x0_+u,l*.68,z+.37),.012,'Legno',n=3)
        g = f.child(name='Trailing flowers • pergole')
        for u in (-.24,.02,.26):
            g.spray(x0_+u,l*.42,z+.41,.2,.26*l,.07,'%s %d'%(rng.choice(('Limone verde','Limone verde','Buganvillea')),rng.randint(2,4)),rng,n=5)
    vasi(f,[(w*rng.uniform(-.42,.42),.11,z+h-.02) for _ in range(rng.choice((0,1,2)))],rng)
    if rng.random() < .4:
        x = -e*(w*.5-.15)
        f.tube((x,l*.75,z),(x,l*.75,z+.62),.008,'Zinco',n=3)
        for v,u in ((.58,.1),(.52,.15),(.46,.2)):
            f.box(x,l*.75,z+v,u,.007,.007,'Zinco')
    return z+h


def casa(f, w, l, piani, piano_, rng, *, tetto='falde', da=-9., muro=None, viva=True, sotto=.9):
    """A narrow house. da is the height from which its front shows above the roofs before it."""
    muro = muro or rng.choice(intonaci)
    h = piano_*piani+.12
    prisma(f,pianta(w,l),-sotto,h,muro,'Terrazzo')
    cornice = 'Cornice' if muro not in ('Stucco','Bianco sporco','Crema') else rng.choice(('Travertino','Cornice','Pesca'))
    n = max(1,round(w/.52))
    persiane, nobile, entra = rng.choice(scuri), rng.random() < .5, rng.randrange(n)
    fine = piano_/.4
    for i in range(piani):
        z = piano_*i+.05
        if z+.3*fine < da:
            continue
        for j in range(n):
            x = w*((j+.5)/n-.5)
            if i == 0:
                if j == entra:
                    arco(f,x,0.,.2*fine,.24*fine,rng.choice(('Portone','Persiana','Verde bottiglia')),0.,6,'Travertino',.035)
                elif rng.random() < .5:
                    bottega(f,x,0.,.3*fine,.28*fine,rng,tenda=rng.choice(('Rosso','Verde',None,None)) if viva else None)
                else:
                    finestra(f,x,z+.1,.13*fine,.17*fine,rng,cornice=cornice)
            elif nobile and (i+j)%2 == 1:
                finestra(f,x,z+.005,.15*fine,.29*fine,rng,cornice=cornice,persiane=persiane)
                balcone(f,x,z,min(.36,w/n*.8),rng,fondo=.13)
            else:
                finestra(f,x,z+.08,.14*fine,.21*fine,rng,cornice=cornice,persiane=persiane,aperte=rng.random() < .75)
    if viva and da < h-.7 and rng.random() < .22 and w > 1.:
        panni(f,0.,-.1,h-piano_*.55,w*.7,rng)
    if tetto == 'falde':
        f.box(0.,-.02,h-.03,w,.055,.045,cornice)
        cima_ = falde(f,w,l,h,rng.uniform(.32,.42),rng.choice(tegole),muro)
        if rng.random() < .5:
            x, d = rng.uniform(-.3,.3)*w, l*rng.uniform(.36,.44)
            f.box(x,d,h+.24,.12,.12,.4,muro)
            f.box(x,d,h+.45,.17,.17,.025,'Cotto')
        return cima_
    if tetto == 'padiglione':
        f.box(0.,-.02,h-.03,w,.055,.045,cornice)
        return padiglione(f,w,l,h,.36,rng.choice(tegole))
    f.box(0.,-.012,h-.01,w+.02,.035,.03,cornice)
    return terrazza(f,w,l,h,muro,rng,viva)


via_duomo = [(1.75,1.6),(2.6,4.),(3.6,6.6),(4.5,7.9)]                       # the lane from the seafront up to the bell tower
minerva = -4.7, 15.4                                                     # the terraced garden
porta = -2.7, 8.3                                                        # the bell tower of the Annunziata
arcate = 1.9, 13.1                                                        # the aqueduct


def riserva():
    """Keep the plots of the monuments and of the lanes free."""
    x, d = sagrato
    c, s = cos(radians(-20.)), sin(radians(-20.))
    posti.prendi(x+1.55*c-1.55*s,d+1.55*s+1.55*c,9.,4.7,radians(-20.))
    posti.prendi(x+.4*c+1.3*s,d+.4*s-1.3*c,3.8,2.2,radians(-20.))                 # the square in front of the tower
    for (a,b),(e,g) in zip(via_duomo,via_duomo[1:]):
        posti.prendi((a+e)*.5,(b+g)*.5,hypot(e-a,g-b)+.2,.55,atan2(g-b,e-a))
    posti.prendi(minerva[0],minerva[1]+.6,5.,3.6)
    posti.prendi(arcate[0],arcate[1],4.5,.7,radians(-5.))
    posti.prendi(porta[0]-.55,porta[1]+.6,2.6,2.3,.8*float(piega(porta[0])))
    copri(sagrato[0],sagrato[1]-.6,1.1,quota(*sagrato)+4.4)


def centro_storico(rng):
    """Rows of narrow houses that follow the coast, climb the slope and leave lanes between them. Built from the front to the back."""
    f = Frame('Centro storico')
    n = 0
    luci = []
    for riga in range(15):
        t = 8.05+1.62*riga
        x = -11.6+rng.uniform(0.,.8)
        while x < 27.:
            nuovo = x > 10.5
            w, l = (rng.uniform(1.35,2.3),1.42) if nuovo else (rng.uniform(.95,1.85),rng.uniform(1.18,1.4))
            passo = w*cos(float(piega(x)))+(rng.uniform(.28,.4) if rng.random() < .24 else .02)
            xm = x+.5*w*cos(float(piega(x)))
            su = float(np.clip((t-8.)/14.,0.,1.))
            X, D = dentro(xm,t)
            giro = float(piega(xm))*(1.-.6*su)
            x += passo
            if X > 27. or D > (11.2 if X > 11. else 12.4) and X > 7.4 or X < -8.6 and D > 12.2:
                continue
            cx, cd = X-.5*l*sin(giro), D+.5*l*cos(giro)
            erto = float(colle(cx,cd)-piana(cx,cd))
            if erto > 1.5 or D > 15.2 or erto > .3 and float(dalla_linea(np.array([cx]),np.array([cd]),via_al_castello)[0]) < .95 or float(ponente(cx,cd)) > quota(cx,cd)-.02 and D > 12.:
                continue
            if erto > .5:
                w, giro = min(w,1.35), .5*giro
            if not posti.libera(cx,cd,w-.06,l-.06,giro):
                continue
            posti.prendi(cx,cd,w,l+.1,giro)
            z = quota(X,D)
            c, s = cos(giro), sin(giro)
            z = min(z,quota(X-.5*w*c,D-.5*w*s),quota(X+.5*w*c,D+.5*w*s))
            storey = .42-.06*su
            piani = rng.choice((3,3,4,4,5) if su < .35 else (2,3,3,4) if erto < .5 else (2,2,3))
            if nuovo:
                piani, storey = rng.choice((4,4,5,5,6)), .43
            elif -.8 < X < 4.4 and D > 8.4:                          # low houses in front of the aqueduct
                piani = 2 if D > 9.8 else min(piani,3)
            g = Frame('Centro storico • fila %d'%riga,X,D,z,degrees(giro))
            da = vista(X,D,w)-z
            sorte = rng.random()
            tetto = ('falde' if sorte < .56 else 'padiglione' if sorte < .68 else 'terrazza') if not nuovo else 'padiglione' if sorte < .4 else 'terrazza'
            cima_ = casa(g,w,l,piani,storey,rng,tetto=tetto,da=da,viva=da < storey*piani+.3 and X < 15.)
            copri(X,D+.4*l,w,z+cima_-.06)
            n += 1
            if da < .5 and rng.random() < .3:
                luci.append((X-.35*s*-1.,D-.35*c,z+.62))
    return n,luci


def vicoli(rng, luci):
    """Arches over the lanes, steps, lamps and people."""
    f = Frame('Vicoli')
    for (a,b),(e,g) in zip(via_duomo,via_duomo[1:]):
        for t in (.3,.75):
            x, d = a+(e-a)*t, b+(g-b)*t
            gente(f,[(x,d,quota(x,d),2)],rng,.29)
    x, d = via_duomo[1]
    q = f.child(x,d,quota(x,d),-14.)
    for s in (-1,1):
        q.box(s*.34,0.,.5,.12,.4,1.,'Intonaco')
    q.box(0.,0.,1.12,.8,.4,.3,'Intonaco')
    q.box(0.,0.,1.285,.86,.46,.03,'Cotto')
    x, d = sagrato
    c, s = cos(radians(-20.)), sin(radians(-20.))
    for u,v,n in ((-1.4,-1.1,2),(-.7,-1.7,3),(.9,-1.3,2),(1.9,-1.,1),(2.6,-.9,2)):
        X, D = x+u*c-v*s, d+u*s+v*c
        gente(f,[(X,D,quota(X,D)+.02,n)],rng,.29)
    for k,(x,d,z) in enumerate(luci[:10]):
        lamp('Vicoli • lume',xyz(x,d,z),7.,.1,'ffb765')


def annunziata(x, d):
    """The baroque bell tower at the lower gate of the old town, with a tiled onion cap."""
    z = quota(x,d)
    f = Frame('Annunziata',x,d,z,degrees(float(piega(x)))*.8)
    prisma(f,pianta(1.5,1.7,-1.05,.1),-.6,1.35,'Paglierino','Terrazzo')
    padiglione(f,1.5,1.7,1.35,.34,'Coppi vecchi',x=-1.05,d=.1)
    arco(f,-1.05,.02,.24,.34,'Portone',.1,8,'Cornice',.05)
    arco(f,-1.05,.82,.22,.18,'Vetro 1',.1,8,'Cornice',.04)
    for u in (-1.72,-.4):
        f.box(u,.085,.68,.09,.04,1.36,'Cornice')
    for z0,z1,w in ((-.6,1.45,.33),(1.45,2.2,.31),(2.2,2.85,.285)):
        prisma(f,pianta(2*w,2*w,0.,.3-w),z0,z1,'Pesca','Cornice')
        f.box(0.,.3,z1,2*w+.09,2*w+.09,.05,'Cornice')
        for lato in range(4):
            q = f.child(0.,.3,0.,90.*lato)
            for s in (-1,1):
                q.box(s*(w-.045),-w-.008,.5*(z0+z1),.07,.02,z1-z0,'Cornice')
            if z0 > 0.:
                arco(q,0.,z0+.16,.22,.26,'Buio',-w,8,'Cornice',.035)
    tornio(f,[(2.87,.27),(3.14,.27),(3.14,.31),(3.18,.31)],'Pesca',8,d=.3)
    for i in range(8):
        arco(f.child(0.,.3,0.,45.*i),0.,2.93,.09,.1,'Buio',-.25,6)
    profilo = [(3.18,.26),(3.27,.31),(3.38,.295),(3.48,.185),(3.58,.1),(3.67,.055)]
    n = 16
    for j,((z0,r0),(z1,r1)) in enumerate(zip(profilo,profilo[1:])):
        for i in range(n):
            a, b = 2*pi*i/n, 2*pi*(i+1)/n
            f.face([(r0*cos(a),.3+r0*sin(a),z0),(r0*cos(b),.3+r0*sin(b),z0),(r1*cos(b),.3+r1*sin(b),z1),(r1*cos(a),.3+r1*sin(a),z1)],('Maiolica verde','Maiolica gialla')[(i+j)%2])
    f.lump(0.,.3,3.71,.05,.05,.055,'Bronzo',n=6)
    f.tube((0.,.3,3.73),(0.,.3,3.95),.01,'Ferro',n=3)
    f.light('Annunziata',(-.3,-.7,.8),8.,.14,'ffcf94')


def giardino_della_minerva(rng):
    """Terraces of herbs held by dry walls, with citrus trees, a stair along them and a pergola on white pillars."""
    x, d = minerva
    f = Frame('Giardino della Minerva',x,d,0.,-4.)
    verde = f.child(name='Terrace flowers • Minerva')
    foglie = f.child(name='Trailing flowers • Minerva')
    for i in range(4):
        y, w = -.75+.8*i, (4.3,4.,3.5,2.7)[i]
        u0 = -.12*i
        z = quota(x,d+y)+.13
        f.box(u0,y+.42,z-.5,w,.84,1.,'Muro a secco')
        piano(f,u0,y+.42,z+.004,w-.08,.76,'Terrazzo')
        n = round(w/.62)
        for j in range(n):
            u = u0+w*((j+.5)/n-.5)
            if i == 1 and j < 3:
                continue
            f.box(u,y+.36,z+.025,w/n-.13,.34,.05,'Tufo')
            for k in range(5):                                       # every bed holds one or two kinds of herb
                m = rng.choice((('Leccio 5','Olivo 5'),('Limone verde 4','Leccio 4'),('Olivo 4','Fiore 3'),('Limone verde 5','Fiore 1'))[(i+j)%4])
                verde.lump(u+rng.uniform(-.3,.3)*w/n,y+.36+rng.uniform(-.1,.1),z+.07,rng.uniform(.06,.1),rng.uniform(.06,.09),rng.uniform(.05,.11),m,rng,n=5,bands=2)
        for j in range(4):                                           # capers and vines hang over the walls
            foglie.spray(u0+w*rng.uniform(-.47,.47),y-.02,z-rng.uniform(.0,.1),rng.uniform(.13,.24),.07,rng.uniform(.1,.17),'%s %d'%(rng.choice(('Leccio','Limone verde','Macchia')),rng.randint(2,5)),rng,n=5)
        if i == 1:                                                    # the pergola
            for j in range(4):
                for v in (.12,.66):
                    f.box(u0-w*.5+.24+.52*j,y+v,z+.28,.075,.075,.56,'Stucco')
            for v in (.12,.66):
                f.box(u0-w*.5+1.02,y+v,z+.58,1.8,.05,.05,'Legno')
            for j in range(8):
                f.box(u0-w*.5+.16+.245*j,y+.39,z+.62,.03,.66,.03,'Legno')
            for j in range(5):
                foglie.spray(u0-w*.5+.3+.38*j,y+.39,z+.68,.25,.34,.1,'%s %d'%(('Limone verde','Buganvillea','Limone verde','Leccio','Limone verde')[j],rng.randint(2,4)),rng,n=5)
        for u in ((-.4,-.05,.38),(.2,.42),(-.42,-.1,.3),(-.38,.02,.4))[i]:
            limone(f.child(u0+u*w,y+.64,z,rng.uniform(0.,360.)),rng.uniform(.56,.74),rng)
    for i in range(15):                                              # the long stair with its low wall
        y = -.75+3.1*i/15.
        z = quota(x+2.36-.055*i,d+y+.1)
        f.box(2.36-.055*i,y+.1,z-.12,.34,.21,.44,'Lastra')
        f.box(2.55-.055*i,y+.1,z-.05,.06,.21,.5,'Muro a secco')
    persona(f.child(-.3,-.2,quota(x,d-.3)+.14),rng,.28)
    persona(f.child(.6,1.4,quota(x,d+1.)+.2),rng,.28)
    f.light('Giardino della Minerva',(-.8,.4,quota(x,d)+.9),6.,.12,'ffc27c')
    # Oranges and cypresses close the garden on both sides.
    for u,v,h in ((-2.75,-.5,.8),(-2.6,.5,1.),(-2.5,1.5,.9),(-2.1,2.4,1.05),(2.75,1.4,.95),(2.5,2.2,1.05),(1.6,2.75,.9),(2.78,-.2,.8),(2.72,.55,.84),(.4,2.9,1.),(-.9,2.85,.85)):
        X, D = x+u, d+v
        if (abs(u) > 2.4) == (h > .87):
            cipresso(Frame('Monte • alberi',X,D,quota(X,D),rng.uniform(0.,360.)),h*1.15,rng)
        else:
            chioma(Frame('Monte • alberi',X,D,quota(X,D),rng.uniform(0.,360.)),'Evergreen canopy • monte','Leccio',h,h*.44,rng,quanti=5,n=5)


def acquedotto():
    """The medieval aqueduct: two ranks of narrow pointed arches across a lane."""
    x, d = arcate
    f = Frame('Acquedotto medievale',x,d,quota(x,d),-5.)
    n, passo, h = 5, .8, 1.78
    def rango(z0, z1, molla, w, mat, spesso):
        """A wall with n pointed openings, front, back and soffits."""
        arcata = centina(w,10,.28)
        for e in (-1,1):
            y = e*spesso*.5
            for i in range(n):
                u = passo*(i-.5*(n-1))
                sin_, des = u-.5*passo, u+.5*passo
                f.face([(sin_,y,z0),(u-.5*w,y,z0),(u-.5*w,y,molla),(sin_,y,molla)][::-e],mat)
                f.face([(u+.5*w,y,z0),(des,y,z0),(des,y,molla),(u+.5*w,y,molla)][::-e],mat)
                m = len(arcata)//2
                cima_ = molla+arcata[m][1]
                for k in range(m):
                    p, q = arcata[k], arcata[k+1]
                    f.face([(sin_ if k == 0 else u+p[0],y,molla+p[1]),(u+p[0],y,molla+p[1]),(u+q[0],y,molla+q[1]),(sin_,y,molla+q[1])][::-e] if k == 0 else [(sin_,y,molla+p[1]),(u+p[0],y,molla+p[1]),(u+q[0],y,molla+q[1]),(sin_,y,molla+q[1])][::-e],mat)
                    p, q = arcata[-1-k], arcata[-2-k]
                    f.face([(u+p[0],y,molla+p[1]),(des,y,molla+p[1]),(des,y,molla+q[1]),(u+q[0],y,molla+q[1])][::-e],mat)
                f.face([(sin_,y,cima_),(des,y,cima_),(des,y,z1),(sin_,y,z1)][::-e],mat)
        for i in range(n):
            u = passo*(i-.5*(n-1))
            giro = [(u-.5*w,z0)]+[(u+a,molla+b) for a,b in arcata]+[(u+.5*w,z0)]
            for p,q in zip(giro,giro[1:]):
                f.face([(p[0],-spesso*.5,p[1]),(p[0],spesso*.5,p[1]),(q[0],spesso*.5,q[1]),(q[0],-spesso*.5,q[1])][::-1],'Pietra scura')
        for e in (-1,1):
            f.face([(e*.5*n*passo,-e*spesso*.5,z0),(e*.5*n*passo,e*spesso*.5,z0),(e*.5*n*passo,e*spesso*.5,z1),(e*.5*n*passo,-e*spesso*.5,z1)],mat)
    rango(-.6,1.32,.62,.52,'Laterizio',.24)
    f.box(0.,0.,h-.28,n*passo,.2,.36,'Pietra scura')
    f.box(0.,0.,h-.09,n*passo+.04,.25,.04,'Travertino')
    v = f.child(name='Trailing flowers • acquedotto')
    rng = Random(8)
    for u in (-1.5,.3,1.3):
        v.spray(u,-.13,h-.2,.14,.06,.16,'Leccio %d'%rng.randint(2,4),rng,n=5)
    f.light('Acquedotto',(.4,-.8,.4),7.,.12,'ffc27c')


# --- The seafront ---------------------------------------------------------------------------------------------------

fronte = 5.12                            # metres from the sea wall to the palaces

def palazzo(f, w, l, muro, rng, *, piani=6, piano_=.47, tetto='terrazza', bugnato='Travertino', persiane='Persiana', tende=None, stile=0):
    """A palace of the seafront: shops in the ground floor, balconies and shutters above, a heavy cornice."""
    h = piano_*piani+.2
    base = piano_+.1
    prisma(f,pianta(w,l),-.4,h,muro,'Terrazzo')
    prisma(f,pianta(w+.03,l*.5,0.,-.015),-.4,base,bugnato,bugnato)
    for z in (.14,.28,.42):
        f.box(0.,-.012,z,w+.034,.012,.012,'Cornice' if bugnato != 'Cornice' else 'Travertino')
    f.box(0.,-.03,base+.012,w+.07,.08,.045,'Cornice')
    n = 5 if w < 3. else 6
    passo = (w-.3)/n
    cx = [passo*(j-.5*(n-1)) for j in range(n)]
    for j,x in enumerate(cx):
        if j == n//2:
            arco(f,x,0.,.28,.28,'Portone',-.016,8,'Cornice',.05)
        elif stile == 1:
            arco(f,x,.0,.32,.24,vetro(rng,True),-.016,8,'Cornice',.045)
        else:
            bottega(f,x,.0,.37,.36,rng,-.016,None if tende is None or j%2 else tende)
    for i in range(1,piani):
        z = base+.05+piano_*(i-1)
        for j,x in enumerate(cx):
            centro = abs(j-.5*(n-1)) < .8
            if stile == 0:
                balconi = i == 1 or centro or (i+j)%2 == 0
            elif stile == 1:
                balconi = i in (1,3) or j in (0,n-1)
            else:
                balconi = (j%2 == 0) != (i%2 == 0)
            aperte = rng.random() < .78
            if balconi:
                finestra(f,x,z,.18,.35,rng,persiane=persiane,aperte=aperte,cimasa=i < 3,acceso=rng.random() < .1)
                if not (stile == 1 and i == 1):
                    balcone(f,x,z,min(.42,passo*.86),rng,fondo=.16,fiori=.42)
            else:
                finestra(f,x,z+.09,.17,.25,rng,persiane=persiane,aperte=aperte,cimasa=i < 3)
        if stile == 1 and i == 1:
            balcone(f,0.,z,w*.92,rng,fondo=.17,fiori=1.)
        if i in (2,piani-1):
            f.box(0.,-.014,z-.045,w+.03,.03,.03,'Cornice')
        if tende and i < piani-1:
            for j,x in enumerate(cx):
                if rng.random() < .14:
                    tendone(f,x,-.02,z+.39,.34,.2,.1,tende,strisce=3)
    for s in (-1,1):
        for i in range(8):
            z = base+.1+i*(h-base-.2)/8.
            f.box(s*(w*.5-.045),-.01,z+.08,.09,.03,.13,'Cornice')
    f.box(0.,-.05,h-.06,w+.14,.13,.05,'Cornice')
    f.box(0.,-.03,h-.12,w+.09,.08,.06,muro)
    for j in range(round(w/.16)):
        f.box(-w*.5+.08+.16*j,-.07,h-.105,.05,.07,.04,'Cornice')
    if tetto == 'tegole':
        return padiglione(f,w-.02,l,h-.02,.34,rng.choice(tegole))
    s = .07
    for x,d,p,q in ((0.,s*.5,w,s),(0.,l-s*.5,w,s),(-w*.5+s*.5,l*.5,s,l-2*s),(w*.5-s*.5,l*.5,s,l-2*s)):
        f.box(x,d,h+.081,p,q,.16,'Cornice' if stile == 1 else muro)
    piano(f,0.,l*.5,h+.012,w-2*s,l-2*s,'Cotto')
    # A set-back flat on the roof with its terrace.
    e = rng.choice((-1,1))
    a, b = w*rng.uniform(.42,.56), l*.42
    g = f.child(e*(w*.5-a*.5-.12),l*.42,h)
    prisma(g,pianta(a,b),0.,.46,rng.choice(('Bianco sporco','Stucco',muro)),'Terrazzo')
    for j in range(3):
        pannello(g,a*((j+.5)/3-.5),-.008,.2,a/3-.1,.32,vetro(rng,True))
    g.box(0.,-.1,.47,a+.1,b*.4+.2,.03,'Cornice')
    if rng.random() < .6:
        tendone(g,0.,-.01,.44,a*.9,.36,.09,tende or 'Panna',strisce=7)
    vasi(f,[(w*(-.44+.88*k/5.),.12,h+.14) for k in range(6)],rng,1.1)
    x = -e*w*.3
    f.tube((x,l*.6,h),(x,l*.6,h+.66),.008,'Zinco',n=3)
    for v,u in ((.62,.1),(.56,.15),(.5,.2)):
        f.box(x,l*.6,h+v,u,.007,.007,'Zinco')
    if rng.random() < .5:
        ombrellone(f.child(-e*w*.18,l*.35,h+.02),.32,'Tela','Tela',.42)
    return h+.46


def municipio(f, w, l, rng):
    """The large town hall in pale stone, with tall pilasters and a low tower over the middle. Plain on purpose."""
    h = 3.1
    prisma(f,pianta(w,l),-.4,h,'Travertino','Terrazzo')
    prisma(f,pianta(w*.36,l,0.,-.1),-.4,h+.42,'Travertino','Terrazzo')
    n = 11
    for i in range(n):
        x = w*((i+.5)/n-.5)
        d = -.1 if abs(x) < .18*w else 0.
        if d:
            arco(f,x,0.,.24,.5,'Buio' if i != n//2 else 'Portone',d,8,'Cornice',.04)
        else:
            arco(f,x,0.,.2,.36,vetro(rng,True),d,8,'Cornice',.04)
        for z,hh in ((.98,.34),(1.5,.3),(1.98,.26),(2.42,.22)):
            finestra(f,x,z,.15,hh,rng,d=d,cornice='Cornice')
        if d:
            f.box(x-.5*w/n,d-.02,1.75,.07,.05,1.75,'Cornice')
    f.box(.5*w/n*3,-.12,1.75,.07,.05,1.75,'Cornice')
    f.box(0.,-.14,.92,w*.36,.2,.05,'Cornice')
    f.box(0.,-.03,h-.05,w+.08,.1,.06,'Cornice')
    f.box(0.,-.14,h+.38,w*.36+.08,.12,.06,'Cornice')
    f.box(0.,-.02,.84,w+.05,.06,.05,'Cornice')
    g = f.child(0.,.5,h+.4)
    prisma(g,pianta(.62,.62),0.,.52,'Travertino','Cornice')
    tornio(g,[(.16+.36,.001)],'Travertino',4,tappo=False)
    g.face([(.17*cos(a),-.012,.28+.17*sin(a)) for a in (pi*i/8 for i in range(16))],'Bianco')
    for a,r in ((1.2,.14),(2.7,.095)):
        g.tube((0.,-.022,.28),(r*cos(a),-.022,.28+r*sin(a)),.009,'Nero',n=4)
    for s,palette in ((-.3,('2e8f57','f6f3ea','cf3a35')),(.3,('2f57a8','2f57a8','2f57a8'))):
        p = f.p(s,-.2,1.62)
        f.tube((s,-.1,1.),(s,-.2,1.66),.01,'Ferro',n=4)
        tricolour('Municipio • bandiera',p.x*C-p.y*S,p.x*S+p.y*C,p.z,.42,palette,radians(-24.),vertical=True)


def palazzi(rng):
    """The row of palaces along the promenade."""
    x, k = -2.75, 0
    muri = ('Ocra','Rosa antico','municipio','Crema','Mattone','Paglierino','Pesca','Bianco sporco','Rosa antico','Ocra','Salmone','Crema','Paglierino')
    tende = ('Verde',None,None,'Arancio',None,'Rosso','Verde',None,'Azzurro',None,'Verde',None,None)
    tinte = ('Persiana','Persiana bruna',None,'Persiana','Persiana chiara','Persiana','Persiana bruna','Persiana','Persiana','Persiana chiara','Persiana','Persiana bruna','Persiana')
    while x < 33.:
        muro = muri[k%len(muri)]
        w = 4.2 if muro == 'municipio' else rng.uniform(2.75,3.3)
        a = float(piega(x+.4*w))
        xm = x+.5*w*cos(a)
        X, D = dentro(xm,fronte)
        a = float(piega(xm))
        f = Frame('Lungomare • palazzo %d'%k,X,D,0.,degrees(a))
        l = 2.2
        if muro == 'municipio':
            municipio(f,w,l,rng)
            cima_ = 3.5
        else:
            cima_ = palazzo(f,w,l,muro,rng,piani=(6,6,6,6,6,5)[k%6],tetto=('terrazza','tegole','terrazza','terrazza','tegole')[k%5],persiane=tinte[k%len(tinte)],tende=tende[k%len(tende)],stile=k%3,bugnato=('Travertino','Cornice','Travertino')[k%3])
        for i in range(4):
            u, v = w*((i+.5)/4-.5), .5*l
            copri(X+u*cos(a)-v*sin(a),D+u*sin(a)+v*cos(a),w*.26,2.95)
        posti.prendi(X-.5*l*sin(a),D+.5*l*cos(a),w,l+.3,a)
        if k%2 == 0 and X < 18.:
            f.light('Lungomare • vetrine',(-.2*w,-.5,.42),6.,.12,'ffc27c')
        x = xm+.5*w*cos(a)+(.3 if k%3 == 1 else .05)
        k += 1


# --- The Lungomare --------------------------------------------------------------------------------------------------

def lungo(x, t, z=0., giro=0., nome='Lungomare'):
    """A frame on the promenade, t metres from the sea wall, its x axis along the coast to the right."""
    X, D = dentro(x,t)
    return Frame(nome,X,D,z,degrees(float(piega(x)))+giro)


strada = [dentro(float(x),4.06) for x in np.arange(36.,-1.95,-1.)]+[(-1.15,2.25),(-1.95,3.55),(-2.75,4.95),(-4.4,6.05),(-7.,6.6),(-10.,7.3),(-12.7,8.1)]


def nastro(nome, linea, largo, mat, z):
    """A strip of even width along a line."""
    fuori = []
    for i,(x,d) in enumerate(linea):
        a, b = linea[max(0,i-1)], linea[min(len(linea)-1,i+1)]
        u, v = b[0]-a[0], b[1]-a[1]
        q = .5*largo/hypot(u,v)
        fuori += [xyz(x-v*q,d+u*q,z),xyz(x+v*q,d-u*q,z)]
    return mesh(nome,fuori,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(linea)-1)],mat)


def pavimento():
    """All paving at one height: promenade, square, quays and the yard of the port. The street lies a hair above it."""
    sinistra = sul_molo(0.,3.)
    xs = np.concatenate(([sinistra[0],-10.,-9.,-8.3],np.arange(-8.,36.6,.6)))
    fronte_ = [float(riva(x)) if x > -8.3 else sinistra[1]+(molo[0][1]-sinistra[1])*(x-sinistra[0])/(molo[0][0]-sinistra[0]) for x in xs]
    dietro = [float(riva(x))+6.7 if x > -4. else 7.6 for x in xs]
    m = 9
    punti = [xyz(float(x),a+(b-a)*j/m,0.) for x,a,b in zip(xs,fronte_,dietro) for j in range(m+1)]
    mesh('Hand-laid limestone paving',punti,[(i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1) for i in range(len(xs)-1) for j in range(m)],'Lastra')
    mesh('Worked earth',[xyz(x,d,z) for x,d,z in ((-19.3,calata,0.),(sinistra[0],calata,0.),(sinistra[0],10.9,0.),(-19.3,10.9,0.))],[(0,1,2,3)],'Cemento')
    nastro('Road bed',strada,1.24,'Asfalto',.008)
    f = Frame('Strada • segni')
    for i in range(3,len(strada)-1):
        (a,b),(c,e) = strada[i-1], strada[i]
        l = hypot(c-a,e-b)
        g = f.child(a,b,.012,degrees(atan2(e-b,c-a)))
        for j in range(max(1,round(l/.5))):
            piano(g,(j+.4)*.5,0.,0.,.24,.022,'Bianco')
    for x in (-.4,5.9,12.4,18.8):
        g = lungo(x,4.06,.012,nome='Strada • segni')
        for j in range(7):
            piano(g,0.,-.54+.18*j,0.,.42,.08,'Bianco')
    # The walls down to the water.
    f = Frame('Quay coping')
    giro = [(-19.3,calata),(sinistra[0],calata),sinistra]
    for a,b in zip(giro,giro[1:]):
        f.face([(*b,-1.3),(*a,-1.3),(*a,0.),(*b,0.)][::-1],'Pietra del molo')
    xs = np.arange(-8.3,36.6,.6)
    for a,b in zip(xs,xs[1:]):
        p, q = (float(a),float(riva(a))), (float(b),float(riva(b)))
        f.face([(*p,-1.3),(*q,-1.3),(*q,0.),(*p,0.)],'Pietra del molo')


def spiaggia():
    """The small town beach below the wall: grey-gold sand, dark where the last wave has left it."""
    g = bd._Graph(surface('Sabbia','e6cfa4',.92,texture=('c9ac7f',(.9,.9,.9),.012)))
    umido = g.node('Attribute',attribute_name='Bagnata').outputs['Fac']
    base = g.bs.inputs['Base Color'].links[0].from_socket
    g.set(g.bs.inputs['Base Color'],g.blend(umido,base,color('8f7750')))
    g.set(g.bs.inputs['Roughness'],g.node('MapRange',umido,0.,1.,.92,.3).outputs[0])
    xs, ts = np.linspace(-3.,3.,49), np.linspace(.0,-3.3,23)
    punti, umidi = [], []
    for x in xs:
        chiuso = min(1.,(3.-abs(x))/.45)
        for t in ts:
            z = -.12-.24*(-t)-.018*sin(5.*x+3.*t)*(t < -.2)-.6*(1.-chiuso)*min(1.,-t)
            punti.append(xyz(*dentro(float(x),float(t)),z))
            umidi.append(min(1.,max(0.,(-.5+.03*sin(4.*x)-z)/.07)))
    n = len(ts)
    ob = mesh('Shore',punti,[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(xs)-1) for j in range(n-1)],'Sabbia',True)
    ob.data.attributes.new(name='Bagnata',type='FLOAT',domain='POINT').data.foreach_set('value',np.array(umidi,np.float32))


def sulla_sabbia(x, t):
    return -.12+.24*t


def scogliera(rng):
    """Boulders below the wall and the outer breakwater with its light."""
    f = Frame('Scogliera')
    def masso(x, d, z, r):
        g = f.child(x,d,z,rng.uniform(0.,360.))
        g.lump(0.,0.,0.,r*rng.uniform(.9,1.25),r*rng.uniform(.75,1.),r*rng.uniform(.6,.85),rng.choice(('Scoglio','Scoglio','Scoglio scuro','Calcare')),rng,n=6,bands=3)
    for x0_,x1_,file in ((-8.1,-3.,2),(3.,10.6,3)):
        for k in range(file):
            for x in passi(x0_,x1_,.27):
                r = rng.uniform(.13,.23)
                X, D = dentro(x+rng.uniform(-.08,.08),-.16-.24*k)
                masso(X,D,-.36-.17*k+rng.uniform(-.05,.05),r)
    for (a,b),(c,e) in zip(diga,diga[1:]):
        l = hypot(c-a,e-b)
        n = round(l/.3)
        for i in range(n):
            t = (i+.5)/n
            x, d = a+(c-a)*t, b+(e-b)*t
            for k in range(-3,4):
                if abs(k) == 3 or i%2 == 0 or k in (-2,-1):
                    masso(x-(e-b)/l*.33*k+rng.uniform(-.06,.06),d+(c-a)/l*.33*k+rng.uniform(-.06,.06),mare+.44-.13*abs(k)+rng.uniform(-.05,.05),rng.uniform(.19,.3))
        g = f.child(a,b,0.,degrees(atan2(e-b,c-a)))
        g.box(l*.5,.0,mare+.35,l,1.25,.7,'Pietra del molo')
        g.box(l*.5,.28,mare+.78,l,.2,.3,'Cemento')
    for i in range(16):
        a = 2*pi*i/16
        masso(diga[-1][0]+.72*cos(a),diga[-1][1]+.72*sin(a),mare+.08,rng.uniform(.22,.32))
    g = Frame('Diga • fanale',*diga[-1],mare+.7)
    tornio(g,[(-.6,.55),(.1,.5),(.1,.13),(.75,.1),(.75,.16),(.79,.16)],'Rosso',12)
    tornio(g,[(.79,.08),(.95,.08),(.95,.11),(1.05,.01)],'Bianco',10)
    g.lump(0.,0.,.87,.07,.07,.07,'Fanale rosso',n=6)


def aiuola(x, w, rng, vicina):
    """A long flower bed with a stone kerb, clipped hedges, palms in front and behind, sometimes an old tree."""
    f = lungo(x,2.,nome='Lungomare • aiuola')
    l = 1.5
    f.box(0.,0.,.03,w,l,.06,'Travertino')
    piano(f,0.,0.,.064,w-.12,l-.12,'Leccio 5')
    h = f.child(name='Clipped hedges • Lungomare')
    n = round(w/.22)
    for v in (-.5*l+.14,.5*l-.14):
        for i in range(n):
            h.lump(-w*.5+.13+(w-.26)*i/(n-1.),v,.12,.13,.075,.1,'Leccio %d'%rng.randint(2,4),rng,n=5,bands=2)
    g = f.child(name='Terrace flowers • Lungomare')
    for _ in range(int(9*w/2.6)):
        g.lump(rng.uniform(-.42,.42)*w,rng.uniform(-.3,.3)*l,.1,.1,.08,.055,rng.choice(('Fiore 0','Fiore 1','Fiore 1','Fiore 2','Fiore 3','Buganvillea 4')),rng,n=5,bands=2)
    for u,v,k in ((-.27*w,-.42,0),(.25*w,-.4,0),(-.02*w,.4,1),(.45*w,.38,2)):
        q = f.child(u+rng.uniform(-.1,.1),v,.06,rng.uniform(0.,360.))
        if k == 0:
            palma(q,rng.uniform(1.8,2.45),rng,vicina)
        elif k == 2:
            palma(q,rng.uniform(1.5,2.),rng,False)
        elif rng.random() < .55:
            chioma(q,'Evergreen canopy • Lungomare','Leccio',rng.uniform(1.25,1.55),rng.uniform(.58,.74),rng,quanti=8,piatta=.6)
        else:
            pino(q,rng.uniform(1.8,2.1),rng,7)


def giostra(f, rng):
    """A merry-go-round with a striped roof, a mirrored drum and twelve horses."""
    r = .72
    tornio(f,[(.0,r+.05),(.07,r+.05),(.07,r)],'Rosso',20)
    piano(f,0.,0.,.074,.9,.9,'Tavola')
    tornio(f,[(.07,.17),(.8,.17)],'Panna',12)
    for i in range(6):
        g = f.child(0.,0.,0.,60.*i+15.)
        pannello(g,0.,-.172,.42,.13,.5,('Celeste','Giallo','Rosa')[i%3])
    n = 16
    giro = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    for i in range(n):
        a, b, m = giro[i], giro[(i+1)%n], 'Bianco' if i%2 else 'Rosso'
        f.face([(a[0]*(r+.1),a[1]*(r+.1),.84),(b[0]*(r+.1),b[1]*(r+.1),.84),(b[0]*.1,b[1]*.1,1.2),(a[0]*.1,a[1]*.1,1.2)],m)
        f.face([(a[0]*(r+.1),a[1]*(r+.1),.72),(b[0]*(r+.1),b[1]*(r+.1),.72),(b[0]*(r+.1),b[1]*(r+.1),.84),(a[0]*(r+.1),a[1]*(r+.1),.84)],'Giallo' if i%2 else 'Bianco')
        f.lump(a[0]*(r+.115),a[1]*(r+.115),.78,.017,.017,.017,'Lampada',n=5,bands=2)
    tornio(f,[(1.19,.11),(1.26,.07),(1.33,.09),(1.4,.01)],'Giallo',8)
    for i in range(12):
        a, e = 2*pi*i/12, .52 if i%2 else .375
        px, pd = e*cos(a), e*sin(a)
        q = f.child(px,pd,.1+.05*(i%3),degrees(a)+90.)
        f.tube((px,pd,.07),(px,pd,.8),.009,'Giallo',n=4)
        m = ('Bianco','Panna','Grigio','Legno')[i%4]
        q.lump(0.,0.,.17,.12,.045,.05,m,n=6,bands=3)
        q.tube((.09,0.,.18),(.15,0.,.28),.028,m,.022,n=5)
        q.tube((.14,0.,.285),(.205,0.,.255),.024,m,.016,n=5)
        for u in (-.075,.075):
            for s in (-1,1):
                q.tube((u,s*.025,.15),(u+.03*s,s*.025,.03),.012,m,n=3)
        q.box(0.,0.,.215,.07,.07,.02,('Rosso','Azzurro','Verde')[i%3])
        if i%2:
            seduto(q.child(0.,0.,.0,90.),rng,.2,.22)
    f.light('Giostra',(0.,-.45,.66),7.,.12,'ffcf8a')


def banco_dei_limoni(f, rng):
    """A market stall with crates of lemons under a striped awning."""
    for s in (-1,1):
        for d in (-.22,.22):
            f.tube((s*.55,d,0.),(s*.55,d,.72 if d > 0 else .62),.013,'Legno',n=4)
    tendone(f,0.,.26,.76,1.3,.62,.15,'Giallo',strisce=9)
    for j,(d,z) in enumerate(((-.2,.18),(.0,.27),(.2,.36))):
        for i in range(4):
            x = -.42+.28*i
            f.box(x,d,z-.04,.25,.18,.08,'Tavola')
            for k in range(7):
                f.lump(x+rng.uniform(-.09,.09),d+rng.uniform(-.055,.055),z+.02+.014*(k > 4),.034,.026,.026,'Limone' if (i+j)%4 else 'Arancio',n=5,bands=2)
    f.box(0.,.02,.09,1.12,.5,.12,'Verde')
    for x in (-.5,-.2,.18,.46):                                             # bunches with leaves hang from the awning
        f.lump(x,-.3,.55,.045,.045,.06,'Limone',n=5,bands=2)
        f.lump(x+.03,-.3,.6,.05,.04,.03,'Leccio 4',n=5,bands=2)
    persona(f.child(.1,.42,0.),rng,.34)
    f.light('Limoni',(0.,-.1,.62),4.5,.08,'ffd08a')


def carretto_dei_gelati(f, rng):
    """An ice-cream cart on two wheels with a sunshade."""
    f.box(0.,0.,.25,.62,.32,.26,'Celeste')
    f.box(0.,0.,.39,.68,.38,.03,'Bianco')
    for i,m in enumerate(('Rosa','Panna','Verde','Arancio')):
        tornio(f,[(.405,.055),(.44,.055)],'Inox',8,x=-.22+.145*i)
        f.lump(-.22+.145*i,0.,.45,.048,.048,.04,m,n=7,bands=3)
    for s in (-1,1):
        f.line([(.0+.16*cos(a),s*.18,.16+.16*sin(a)) for a in (2*pi*i/12 for i in range(13))],.013,'Rosso',n=4)
        for k in range(3):
            a = pi*k/3
            f.tube((-.15*cos(a),s*.18,.16-.15*sin(a)),(.15*cos(a),s*.18,.16+.15*sin(a)),.007,'Rosso',n=3)
    ombrellone(f.child(.0,.05,.38),.52,'Rosa','Bianco',.55,10)
    persona(f.child(.12,.36,0.),rng,.34)
    f.tube((-.42,-.1,.35),(-.31,-.05,.35),.012,'Ferro',n=4)


def reti_ad_asciugare(f, w, rng):
    """Fishing nets hung over poles to dry, with floats along the edge."""
    n = max(2,round(w/.6))
    for i in range(n+1):
        f.tube((w*(i/n-.5),0.,0.),(w*(i/n-.5),0.,.5),.014,'Legno',n=4)
    f.tube((-w*.5-.04,0.,.49),(w*.5+.04,0.,.49),.011,'Legno',n=4)
    m = round(w/.09)
    for e in (-1,1):
        giu = [.1+.05*sin(7.*i/m*w+e)+rng.uniform(-.015,.015) for i in range(m+1)]
        for i in range(m+1):
            x = w*(i/m-.5)
            f.tube((x,e*.012,.49),(x,e*.1,giu[i]),.0042,'Rete',n=3)
        for k in (.25,.5,.75,1.):
            f.line([(w*(i/m-.5),e*(.012+.088*k),.49+(giu[i]-.49)*k) for i in range(m+1)],.0036,'Rete',n=3)
        for i in range(0,m+1,2):
            f.lump(w*(i/m-.5),e*.1,giu[i],.019,.019,.019,'Arancio',n=5,bands=2)


def passeggino(f, tono):
    f.box(0.,0.,.12,.13,.09,.06,tono)
    f.box(-.04,0.,.18,.07,.09,.07,tono)
    for x in (-.05,.06):
        for s in (-1,1):
            f.tube((x,s*.045,.03),(x,s*.058,.03),.03,'Gomma',n=7)
    f.tube((-.06,0.,.14),(-.14,0.,.24),.008,'Ferro',n=3)


def bimbo_con_pallone(f, rng):
    persona(f,rng,.22)
    f.lump(.22,-.05,.045,.045,.045,.045,rng.choice(('Rosso','Giallo','Arancio')),n=7,bands=4)


def lungomare(rng):
    """The promenade: parapet and lamps on the edge, benches, two rows of palms with old trees, stalls and strollers."""
    f = Frame('Lungomare • parapetto')
    pali = passi(-7.9,34.,.62)
    alto = [(*dentro(x,.07),.25) for x in pali]
    for p,q in zip(alto,alto[1:]):
        f.tube(p,q,.0125,'Ferro',n=4)
        f.tube((*p[:2],.15),(*q[:2],.15),.008,'Ferro',n=3)
    for x,p in zip(pali,alto):
        f.tube((*p[:2],0.),p,.012,'Ferro',n=4)
    for i,x in enumerate(passi(-7.,34.,.62)):
        if i%5 == 0:
            lungo(x,.09,nome='Lungomare • parapetto').box(0.,0.,.15,.13,.13,.3,'Travertino')
    for i,x in enumerate(passi(-6.4,33.,2.75)):
        lampione(lungo(x,.42,nome='Lungomare • lampioni'),1.15,2,x < 23.,7.5)
    speciali = (7.1,)
    x = -1.9
    while x < 33.:
        if any(abs(x-s) < 1.75 for s in speciali):
            x += .35
            continue
        aiuola(x,2.5,rng,x < 11.5)
        x += 3.2*cos(float(piega(x)))
    giostra(lungo(7.1,1.95,nome='Lungomare • giostra'),rng)
    banco_dei_limoni(lungo(2.55,.82,nome='Lungomare • limoni'),rng)
    carretto_dei_gelati(lungo(4.75,.78,nome='Lungomare • gelati'),rng)
    reti_ad_asciugare(lungo(-1.15,.42,nome='Lungomare • reti'),1.7,rng)
    reti_ad_asciugare(lungo(10.3,.42,nome='Lungomare • reti'),1.9,rng)
    for i,x in enumerate(passi(-6.9,30.,1.45)):
        if min(abs(x-s) for s in (2.55,4.75,7.1)) < .85:
            continue
        g = lungo(x,1.08,nome='Lungomare • panchine')
        panchina(g,.52)
        if i%3 != 1 and x < 20.:
            for u in ((-.12,.1) if i%2 else (.08,)):
                seduto(g.child(u,-.01,.0),rng,.33,.116)
    g = Frame('Lungomare • gente')
    for i,x in enumerate(passi(-7.4,27.,.62)):
        if abs(x-7.1) < .2 or rng.random() < .22:
            continue
        t = rng.choice((.5,.62,.75,.86,3.05,3.2,3.3))
        if min(abs(x-s) for s in (2.55,4.75)) < .8 and t < 1.:
            t = .32
        X, D = dentro(x,t)
        gente(g,[(X,D,.0,rng.choice((1,2,2,3)))],rng)
    for x,t in ((-.3,.6),(6.2,.85),(8.5,.7)):
        bimbo_con_pallone(lungo(x,t,nome='Lungomare • bimbi',giro=rng.uniform(0.,360.)),rng)
    for x,t,m in ((.9,.66,'Azzurro'),(9.3,.62,'Rosso'),(12.6,.6,'Verde')):
        passeggino(lungo(x,t,nome='Lungomare • bimbi',giro=rng.uniform(-20.,20.)),m)
    for x,n in ((7.9,2),(6.4,3),(3.3,3),(5.4,2)):
        X, D = dentro(x,1.05)
        gente(g,[(X,D,0.,n)],rng)
    # Traffic.
    k = 0
    for x in passi(-.9,34.,1.22):
        for s,t in ((0.,3.76),(180.,4.36)):
            if rng.random() < .5 and min(abs(x-z) for z in (-.4,5.9,12.4,18.8)) > .75:
                automobile(lungo(x,t,.012,s,'Automobili • lungomare'),rng.choice(('Bianco','Bianco','Rosso','Grigio','Celeste','Blu','Giallo','Nero','Scocca','Verde')),rng,k%9 == 4)
                k += 1


def bagni(rng):
    """Bathers, sunshades and boats on the sand."""
    f = Frame('Spiaggia • ombrelloni')
    g = Frame('Spiaggia • gente')
    tende = ('Azzurro','Rosso','Giallo','Verde','Arancio','Azzurro')
    for i,(x,t) in enumerate(((-2.1,.62),(-1.2,1.),(-.25,.66),(.7,1.05),(1.55,.66),(2.3,1.02))):
        X, D = dentro(x,-t)
        z = sulla_sabbia(x,-t)
        ombrellone(f.child(X,D,z,rng.uniform(0.,60.)),.34,tende[i],'Tela',.46)
        a = degrees(float(piega(x)))
        bagnante(g.child(*dentro(x+.3,-t-.12),z-.02,a+rng.uniform(150.,200.)),rng,'steso')
        if i%2:
            bagnante(g.child(*dentro(x-.32,-t+.05),z,a+rng.uniform(150.,200.)),rng,'steso')
    for x,t in ((-1.6,1.55),(-.6,1.6),(.2,1.7),(1.2,1.5),(1.35,1.62),(2.2,1.45)):
        bagnante(g.child(*dentro(x,-t),sulla_sabbia(x,-t),rng.uniform(0.,360.)),rng,'piedi')
    for x,t in ((-1.3,2.4),(-.9,2.7),(.4,2.6),(1.1,3.1),(1.4,3.0),(2.,2.5)):
        bagnante(g.child(*dentro(x,-t),mare+.0,rng.uniform(0.,360.)),rng,'acqua')


# --- Square, Crescent and maritime station ------------------------------------------------------------------------------

emiciclo = dentro(-7.6,1.2)              # middle of the Crescent


def crescent():
    """The large half ring of flats round the square, with white columns on its hollow front."""
    giro_ = degrees(float(piega(-7.6)))
    f = Frame('Crescent',*emiciclo,0.,giro_)
    r0, r1, h, n = 3.3, 4.3, 2.72, 32
    punto = lambda r, a: (r*cos(a),r*sin(a))
    for i in range(n):
        a, b = pi*i/n, pi*(i+1)/n
        m = .5*(a+b)
        pa, pb, qa, qb = punto(r0,a), punto(r0,b), punto(r1,a), punto(r1,b)
        f.face([(*pb,0.),(*pa,0.),(*pa,h),(*pb,h)],'Stucco')
        f.face([(*qa,-.3),(*qb,-.3),(*qb,h),(*qa,h)],'Stucco')
        f.face([(*pa,h),(*qa,h),(*qb,h),(*pb,h)],'Terrazzo')
        for ra,rb,z0,z1 in ((r0-.09,r0+.06,h-.16,h),(r0-.05,r0+.05,h,h+.1),(r1-.06,r1+.06,h-.04,h+.1),(r0-.075,r0+.02,.62,.7)):   # cornices and parapets
            c = [punto(ra,a),punto(rb,a),punto(rb,b),punto(ra,b)]
            f.face([(*c[3],z0),(*c[0],z0),(*c[0],z1),(*c[3],z1)],'Cemento bianco')
            f.face([(*c[1],z0),(*c[2],z0),(*c[2],z1),(*c[1],z1)],'Cemento bianco')
            f.face([(*c[0],z1),(*c[1],z1),(*c[2],z1),(*c[3],z1)],'Cemento bianco')
        rng = Random(i)
        w = 2*r0*sin(.5*pi/n)
        g = f.child(*punto(r0,m),0.,degrees(m)-90.)                                   # looks at the middle of the ring
        arco(g,0.,.0,w*.62,.36,'Buio' if i%4 else 'Vetrata',0.,8,'Travertino',.03)
        for k in range(4):
            z = .8+.42*k
            pannello(g,0.,-.008,z+.14,w*.6,.3,'Travertino')
            for s in (-1,1):
                pannello(g,s*w*.145,-.013,z+.14,w*.25,.26,vetro(rng,rng.random() < .16))
            g.box(0.,-.03,z-.03,w*.66,.06,.02,'Cemento bianco')
            if k in (0,2):
                pannello(g,0.,-.062,z+.05,w*.62,.012,'Ferro')
                pannello(g,0.,-.062,z+.0,w*.62,.012,'Ferro')
        q = f.child(*punto(r0-.03,a),0.,degrees(a))
        if i:
            tornio(q,[(.7,.108),(.75,.108),(.77,.092),(1.6,.086),(2.42,.074),(2.46,.1),(2.56,.112)],'Cemento bianco',10)
    for e in (1,-1):                                                              # the two ends towards the sea
        a, b = (e*r0,0.), (e*r1,0.)
        p, q = (a,b) if e > 0 else (b,a)
        f.face([(*p,-.3),(*q,-.3),(*q,h+.1),(*p,h+.1)],'Stucco')
        g = f.child(e*.5*(r0+r1),0.,0.)
        rng = Random(77+e)
        for x in (-.24,.24):
            arco(g,x,0.,.24,.34,vetro(rng,True),0.,8,'Travertino',.03)
            for k in range(4):
                finestra(g,x,.8+.42*k,.2,.28,rng,cornice='Travertino')
        for x in (-.47,0.,.47):
            g.box(x,-.03,1.63,.085,.06,1.9,'Cemento bianco')
        g.box(0.,-.04,h-.08,1.08,.1,.16,'Cemento bianco')
        g.box(0.,-.03,.66,1.04,.07,.07,'Cemento bianco')
    rng = Random(5)
    for i in range(9):                                                            # plant rooms on the roof
        a = pi*(i+.5)/9
        g = f.child(*punto(3.85,a),h,degrees(a)-90.)
        g.box(0.,0.,.13,.42,.34,.26,'Stucco')
        g.box(0.,0.,.275,.5,.42,.03,'Cemento')
    # The square: rings in the paving, a low fountain, planters, people.
    for r,m in ((2.75,'Travertino'),(2.05,'Travertino'),(1.35,'Travertino')):
        k = 44
        for i in range(k):
            a, b = 2*pi*i/k, 2*pi*(i+1)/k
            c = [punto(r-.05,a),punto(r+.05,a),punto(r+.05,b),punto(r-.05,b)]
            if min(p[1] for p in c) > -.85:
                f.face([(*p,.005) for p in c],m)
    tornio(f,[(0.,.62),(.09,.62),(.09,.55),(.05,.55)],'Travertino',24)
    f.face([(.55*cos(2*pi*i/24),.55*sin(2*pi*i/24),.06) for i in range(24)],'Vetro 1')
    for i in range(7):
        a = 2*pi*i/7
        f.tube((.3*cos(a),.3*sin(a),.05),(.2*cos(a),.2*sin(a),.36),.012,'Bianco',.004,n=4)
    for a in (.55,1.25,1.9,2.6):
        g = f.child(*punto(2.4,a),0.,degrees(a))
        g.box(0.,0.,.08,.4,.4,.16,'Cemento bianco')
        chioma(g.child(0.,0.,.14),'Evergreen canopy • piazza','Leccio',.95,.36,rng,quanti=5,piatta=.8,toni=(2,4))
    gente(Frame('Piazza • gente',*emiciclo,0.,giro_),[(1.1,.3,0.,2),(-1.3,.6,0.,3),(.6,-.8,0.,2),(-.5,1.2,0.,2),(1.9,1.1,0.,2),(-1.9,-.5,0.,2),(-2.7,.6,0.,1),(2.7,.2,0.,2),(-.9,-.65,0.,1),(.2,2.2,0.,2)],rng,.3)
    for a,r in ((.24,2.2),(.4,2.62),(.62,2.86),(2.5,2.86),(2.74,2.62)):                # a café in the arcade
        g = f.child(*punto(r,a),0.,degrees(a))
        tavolino(g,rng)
        if r != 2.62:
            ombrellone(g.child(.0,.0,.17),.3,'Verde','Tela',.42)
    for a in (.42,1.05,2.1,2.75):
        x, d = punto(2.95,a)
        f.light('Crescent • portico',(x,d,.55),8.,.14,'ffce92')


def stazione():
    """The maritime station: a white shell like an oyster, rising towards the sea, with bands of glass between base and roof."""
    x, d = sul_molo(3.7,1.5)
    f = Frame('Stazione marittima',x,d,0.,degrees(atan2(molo[1][1],molo[1][0])))                    # x runs out to sea, d towards the right edge of the pier
    n = 34
    s = np.linspace(0.,1.,n+1)
    lungo_ = 6.9
    largo = .5*(1.05+1.55*np.sin(pi*np.clip(.1+.62*s,0.,1.))**1.1)                       # half width of the walls
    colmo = .62+.86*suave(s*1.05)+.1*np.sin(2.6*pi*s)                                    # height of the crest
    piega_ = .34*np.sin(1.7*pi*s-.35)                                                  # the crest wanders from side to side
    taglio = .34+.24*suave((s-.15)/.7)                                                  # top of the glass on either side
    def sezione(i):
        X, w, H, c, q = lungo_*float(s[i]), float(largo[i]), float(colmo[i]), float(piega_[i]), float(taglio[i])
        X1 = X+.75*float(suave((s[i]-.8)/.2))                                             # the roof reaches out over the front
        base = [(X,-w,0.),(X,-w*1.01,.13),(X,-w*1.08,q)]
        tetto = [(X1,-w*1.24,q+.02),(X1,-w*1.22,q+.13)]
        for k in range(1,12):
            v = -1.22+2.44*k/12.
            u = v*w
            cima_ = c*w
            t = (u-cima_)/(w*1.22+cima_) if u < cima_ else (u-cima_)/(w*1.22-cima_)
            tetto.append((X1,u,q+.13+(H-q-.13)*(1.-abs(t)**(1.22 if u < cima_ else 2.1))))
        tetto += [(X1,w*1.22,q+.13),(X1,w*1.24,q+.02)]
        return base, tetto, [(X,w*1.08,q),(X,w*1.01,.13),(X,w,0.)]
    file = [sezione(i) for i in range(n+1)]
    m = len(file[0][1])
    punti = [p for riga in file for p in riga[1]]
    f.shape(punti,[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(n) for j in range(m-1)],'Cemento bianco')
    for i in range(n):
        a, b = file[i], file[i+1]
        for lato in (0,2):
            p, q = a[lato], b[lato]
            for k,mat in enumerate(('Cemento bianco','Vetrata') if lato == 0 else ('Vetrata','Cemento bianco')):
                f.face([p[k],q[k],q[k+1],p[k+1]],mat)
            k = 1 if lato == 0 else 0
            if i%2 == 0:
                f.tube(p[k],p[k+1],.012,'Cemento bianco',n=4)
        # The underside of the eaves.
        f.face([a[0][2],b[0][2],b[1][0],a[1][0]],'Cemento bianco')
        f.face([a[1][-1],b[1][-1],b[2][0],a[2][0]],'Cemento bianco')
    # The front towards the sea, all glass under the lip of the roof, and the closed rear.
    base, tetto, altra = file[-1]
    X = base[0][0]
    fronte_ = [(X,p[1]*.86,max(.02,p[2]-.05)) for p in tetto[1:-1]]
    f.face([(X,-float(largo[-1])*1.02,0.),(X,float(largo[-1])*1.02,0.)]+fronte_[::-1],'Vetrata')
    for k in range(1,len(fronte_)-1,2):
        f.tube((X+.01,fronte_[k][1],0.),(X+.01,*fronte_[k][1:]),.014,'Cemento bianco',n=4)
    f.tube((X+.012,fronte_[1][1],.5),(X+.012,fronte_[-2][1],.5),.014,'Cemento bianco',n=4)
    f.face([*tetto],'Cemento bianco')
    base, tetto, altra = file[0]
    f.face([base[0],*[(0.,p[1]*.9,p[2]-.02) for p in tetto[1:-1]],altra[-1]],'Vetrata')
    f.face([*tetto][::-1],'Cemento bianco')
    for v in (-.22,.12):                                                        # long rooflights, sunk between the folds
        for i in range(5,31):
            X0, X1 = lungo_*float(s[i]), lungo_*float(s[i+1])
            z = [float(np.interp((v+.035*o)*float(largo[i+j]),[p[1] for p in file[i+j][1][1:-1]],[p[2] for p in file[i+j][1][1:-1]]))+.012 for j,o in ((0,-1),(1,-1),(1,1),(0,1))]
            y = [(v+o)*float(largo[i+j]) for j,o in ((0,-.035),(1,-.035),(1,.035),(0,.035))]
            f.face([(X0,y[0],z[0]),(X1,y[1],z[1]),(X1,y[2],z[2]),(X0,y[3],z[3])],'Vetrata')
    # A ramp from the land, passengers, bollards.
    f.face([(-1.5,-.4,.012),(-.02,-.42,.3),(-.02,.42,.3),(-1.5,.4,.012)][::-1],'Cemento')
    for e in (-1,1):
        f.face([(-1.5,e*.41,-.01),(-.02,e*.43,-.01),(-.02,e*.43,.36),(-1.5,e*.41,.1)][::e],'Cemento bianco')
    f.light('Stazione marittima',(1.6,-1.5,.6),7.,.14,'ffdca8')
    f.light('Stazione marittima',(5.,-1.75,.7),9.,.16,'ffdca8')
    f.light('Stazione marittima',(7.9,0.,.75),12.,.2,'ffdca8')


def banchina(rng):
    """The pier below the station: walls, bollards, lamps and people who wait for the boat."""
    l, w = molo[3:]
    p = [sul_molo(0.,0.),sul_molo(l,0.),sul_molo(l,w),sul_molo(0.,w)]
    mesh('Open forum',[xyz(*q,0.) for q in p],[(3,2,1,0)],'Banchina')
    f = Frame('Molo')
    for a,b in ((p[0],p[1]),(p[1],p[2]),(p[2],p[3])):
        f.face([(*a,-1.35),(*b,-1.35),(*b,0.),(*a,0.)][::-1],'Pietra del molo')
        g = f.child(*a,0.,degrees(atan2(b[1]-a[1],b[0]-a[0])))
        q = hypot(b[0]-a[0],b[1]-a[1])
        g.box(q*.5,.09,.025,q,.18,.05,'Travertino')
        for i in range(round(q/.9)):
            x = (i+.5)*q/round(q/.9)
            tornio(g,[(.05,.035),(.13,.03),(.135,.055),(.16,.055)],'Ferro',8,x=x,d=.1)
            g.tube((x+.4,-.05,-.16),(x+.4,-.05,-.46),.05,'Gomma',n=7)
    for s,t in ((1.2,.3),(3.,.24),(10.9,.4),(10.9,2.6)):
        lampione(f.child(*sul_molo(s,t),0.,90.),.95,1,s > 10. and t < 1.,5.)
    g = f.child(name='Molo • gente')
    for s,t,n in ((1.,1.2,2),(2.,1.9,3),(2.7,.7,2),(10.9,1.4,3),(11.1,2.,2),(10.8,.9,2)):
        gente(g,[(*sul_molo(s,t),0.,n)],rng,.3)
    g = f.child(*sul_molo(l-.22,w-.24),0.)                                        # green on the right of the harbour mouth, red on the left
    tornio(g,[(.0,.1),(.55,.075),(.55,.11),(.58,.11)],'Bianco',10)
    g.lump(0.,0.,.65,.055,.055,.07,'Fanale verde',n=7,bands=4)
    for s,t,m in ((11.05,1.75,'Rosso'),(11.0,1.15,'Azzurro'),(2.35,1.65,'Giallo')):
        x, d = sul_molo(s,t)
        f.box(x,d,.05,.09,.05,.1,m)


# --- The port and Vietri --------------------------------------------------------------------------------------------------

def scafo(f, l, b, sezioni, fasce, coperta='Tavola', *, slancio=.05, pesca=.05, orlo_=None, liscio=0):
    """A hull along x with its bow towards +x. sezioni: (position, share of the half beam, height of the deck) in hull lengths,
    fasce: (share of the height, colour) from the waterline up. Returns the point of the skin at (position, share of the height, side)."""
    if liscio:                                                    # more frames, on a curve through the given ones
        a, b_, c = [np.array(v) for v in zip(*sezioni)]
        fitto = np.linspace(a[0],a[-1],161)
        peso = np.minimum(1.,np.minimum(fitto-a[0],a[-1]-fitto)/.06)
        def curva(v):
            y = np.interp(fitto,a,v)
            for _ in range(3):
                y = y+peso*(np.convolve(np.pad(y,6,mode='edge'),np.ones(13)/13.,'valid')-y)
            return y
        b_, c = curva(b_), curva(c)
        sezioni = [tuple(float(v[i]) for v in (fitto,b_,c)) for i in range(0,161,160//liscio)]
    us, ks, hs = zip(*sezioni)
    def pelle(u, q, s, fuori=0.):
        k, h = float(np.interp(u,us,ks)), float(np.interp(u,us,hs))
        piede = .88-.5*max(0.,(u-.1)/.42)**1.3
        w = k*(piede+(1.-piede)*max(0.,q)**.8) if q >= 0. else .55*k*piede
        return float(u-slancio*max(0.,(u-.2)/.31)*(1.-max(0.,q)))*l, s*(b*.5*w+fuori), h*l*q if q >= 0. else -pesca*l
    tagli = [-1.,0.]+[q for q,_ in fasce]
    toni = [fasce[0][1]]+[m for _,m in fasce]
    for u0,u1 in zip(us,us[1:]):
        for s in (-1,1):
            for q0,q1,m in zip(tagli,tagli[1:],toni):
                quadro = [pelle(u0,q0,s),pelle(u1,q0,s),pelle(u1,q1,s),pelle(u0,q1,s)]
                f.face(quadro[::-s],m)
        if coperta:
            f.face([pelle(u0,1.,-1),pelle(u1,1.,-1),pelle(u1,1.,1),pelle(u0,1.,1)],coperta)
    f.face([pelle(us[0],q,-1) for q in reversed(tagli)]+[pelle(us[0],q,1) for q in tagli],fasce[-1][1])
    if orlo_:
        for s in (-1,1):
            f.line([pelle(u,1.,s) for u in us],.008*l,orlo_,n=4)
    return pelle


def cabina(f, sotto, z0, sopra, z1, mat, coperchio=None):
    """A deckhouse between two outlines, each given from aft to the bow as (x, half width)."""
    def giro(linea):
        return [(x,-w) for x,w in linea]+[(x,w) for x,w in reversed(linea)]
    a, b = giro(sotto), giro(sopra)
    for i in range(len(a)):
        j = (i+1)%len(a)
        f.face([(*a[i],z0),(*a[j],z0),(*b[j],z1),(*b[i],z1)],mat)
    f.face([(*p,z1) for p in b],coperchio or 'Bianco')


def porto(rng):
    """Two harbour cranes, containers and a car carrier at the quay."""
    for x,d,giro,tono in ((-14.1,8.5,.12,'2f6fae'),(-17.5,8.7,-.1,'d8562f')):
        bd.put(bd.crane(3.7,'harbour',tone=tono),'Porto • gru',x,d,0.,giro)
    f = Frame('Porto • container',-15.6,9.7,0.,2.)
    toni = ('Mattone','Blu','Verde bottiglia','Arancio','Grigio','Celeste','Rosso','Cotto')
    for i in range(10):
        for k in range(rng.choice((1,2,3,3))):
            f.box(-3.1+.68*i,.0,.13+.262*k,.62,.25,.25,rng.choice(toni))
        for k in range(rng.choice((0,1,2))):
            f.box(-3.1+.68*i,.42,.13+.262*k,.62,.25,.25,rng.choice(toni))
    for x in (-12.6,-13.4):
        automobile(Frame('Automobili • porto',x,7.3,0.,rng.uniform(-10.,10.)),'Bianco',rng,True)
    # The car carrier: a tall box with a rounded bow. No name on it.
    s = Frame('Porto • traghetto per auto',-16.1,5.4,mare,180.)
    l, b = 7.,1.75
    pelle = scafo(s,l,b,((-.5,.94,.2),(-.4,1.,.2),(0.,1.,.2),(.2,1.,.2),(.33,.86,.2),(.42,.56,.203),(.475,.28,.207),(.5,.04,.21)),((.08,'Antivegetativa'),(.52,'Blu notte'),(.56,'Bianco'),(1.,'Bianco')),'Grigio',slancio=.06,liscio=20)
    for lato in (-1,1):
        for u in np.arange(-.44,.32,.045):
            u = float(u)
            s.face([pelle(u,q,lato,.01) for u,q in ((u,.72),(u+.018,.72),(u+.018,.8),(u,.8))][::-lato],'Vetro della nave')
    s.box(-.02*l,0.,.212*l,.74*l,b*.9,.024*l,'Bianco')
    s.box(.33*l,0.,.235*l,.09*l,b*.88,.052*l,'Bianco')
    s.box(.375*l,0.,.242*l,.012*l,b*.8,.02*l,'Vetro della nave')
    s.box(-.3*l,.12*b,.25*l,.06*l,.3*b,.06*l,'Blu notte')
    s.box(-.3*l,.12*b,.283*l,.05*l,.24*b,.012*l,'Nero')
    for u in (-.16,.0,.16):
        s.box(u*l,0.,.23*l,.05*l,.2*b,.014*l,'Grigio')
    s.tube((.33*l,0.,.26*l),(.33*l,0.,.33*l),.01*l,'Bianco',n=4)
    s.box(.33*l,0.,.305*l,.01*l,.5*b,.008*l,'Bianco')
    for lato in (-1,1):
        s.box(.2*l,lato*.47*b,.214*l,.075*l,.09*b,.024*l,'Arancio')
        s.box(-.02*l,lato*.452*b,.236*l,.74*l,.006,.004*l,'Bianco')
        for i in range(24):
            s.box((-.385+.0318*i)*l,lato*.452*b,.23*l,.003*l,.006,.016*l,'Bianco')
        for u in (-.41,-.385,-.36):
            s.face([pelle(u,q,lato,.012) for u,q in ((u,.6),(u+.014,.6),(u+.014,.68),(u,.68))][::-lato],'Blu notte')
    s.box(-.5*l-.02,0.,.115*l,.03,.7*b,.12*l,'Grigio')
    for i in range(5):
        s.box((-.24+.09*i)*l,-.25*b,.232*l,.03*l,.1*b,.02*l,'Bianco')
    s.light('Porto',(.33*l,.7*b,.2*l),14.,.2,'ffd9a0')
    lamp('Porto • riflettore',xyz(-14.8,7.4,1.9),26.,.25,'ffd09a')
    lamp('Porto • riflettore',xyz(-18.,7.6,1.9),22.,.25,'ffd09a')


def vietri(rng):
    """The first town of the Amalfi coast: houses on the back of the headland, a dome in green and yellow tiles, a round watch-tower, lemons and two rocks in the sea."""
    f = Frame('Vietri')
    def lungo_dorso(a, b):
        """a metres up the spine, b across it (positive to the right and back)."""
        return -19.2-.561*a+.828*b, 9.6+.828*a+.561*b
    presi = []
    k = 0
    for a in np.arange(.3,7.6,.78):
        for b in (.1,-.85,1.05,-1.7,1.9):
            if rng.random() < .13:
                continue
            x, d = lungo_dorso(float(a)+rng.uniform(-.15,.15),b+rng.uniform(-.1,.1))
            if hypot(x+20.35,d-11.6) < .95 or abs(b) > 1.6 and a > 6.:
                continue
            w, l, giro = rng.uniform(.72,1.05), rng.uniform(.72,.95), rng.uniform(-14.,14.)
            z = min(quota(x-.4*w,d),quota(x+.4*w,d),quota(x,d+.3))
            g = Frame('Vietri • casa %d'%(k//9),x,d-.4,z,giro)
            casa(g,w,l,rng.choice((2,2,3)),.36,rng,tetto=rng.choice(('falde','terrazza','terrazza','padiglione')),da=-.2,viva=False,sotto=1.4,muro=rng.choice(('Bianco sporco','Crema','Paglierino','Rosa antico','Pesca','Stucco','Ocra')))
            k += 1
    # The church of Saint John with its tiled dome and bell tower.
    x, d = -20.35, 11.5
    g = Frame('Vietri • chiesa',x,d,quota(x,d)+.1,10.)
    prisma(g,pianta(1.,1.5),-1.6,.95,'Crema','Cotto')
    g.face([(-.5,-.002,.95),(.5,-.002,.95),(0.,-.002,1.24)],'Crema')
    arco(g,0.,.02,.2,.28,'Portone',0.,8,'Cornice',.04)
    for s in (-1,1):
        g.box(s*.44,-.015,.45,.08,.04,1.,'Cornice')
    g.box(0.,-.02,.95,1.06,.06,.05,'Cornice')
    tornio(g,[(.94,.42),(1.3,.42),(1.3,.47),(1.35,.47)],'Crema',8,x=0.,d=.85)
    for i in range(8):
        q = g.child(0.,.85,0.,45.*i)
        arco(q,0.,1.02,.1,.12,'Buio',-.39,6,'Cornice',.02)
    n, righe = 16, 6
    for j in range(righe):
        for i in range(n):
            t0, t1 = .5*pi*j/righe, .5*pi*(j+1)/righe
            a, b = 2*pi*i/n, 2*pi*(i+1)/n
            p = lambda t, u: (.45*cos(t)*cos(u),.85+.45*cos(t)*sin(u),1.35+.5*sin(t))
            g.face([p(t0,a),p(t0,b),p(t1,b),p(t1,a)],('Maiolica verde','Maiolica gialla','Maiolica verde','Maiolica blu')[(i+j)%4])
    tornio(g,[(1.84,.07),(1.97,.07),(1.99,.09),(2.06,.01)],'Crema',8,x=0.,d=.85)
    g.tube((0.,.85,2.05),(0.,.85,2.2),.01,'Ferro',n=3)
    q = g.child(.78,.2,0.)
    prisma(q,pianta(.36,.36),-1.4,1.75,'Paglierino','Cornice')
    for z in (.6,1.12,1.6):
        q.box(0.,.18,z,.42,.42,.04,'Cornice')
    for lato in range(4):
        arco(q.child(0.,.18,0.,90.*lato),0.,1.22,.12,.14,'Buio',-.18,6,'Cornice',.025)
    tornio(q,[(1.75,.2),(1.82,.2),(1.95,.12),(2.08,.02)],'Maiolica verde',8,x=0.,d=.18)
    # The watch-tower on the point.
    x, d = lungo_dorso(-.55,-.2)
    z = quota(x,d)
    g = Frame('Vietri • torre di guardia',x,d,z)
    tornio(g,[(-.9,.62),(.5,.46),(1.15,.42),(1.18,.47),(1.34,.47)],'Pietra scura',14)
    for i in range(9):
        a = 2*pi*i/9
        g.child(.43*cos(a),.43*sin(a),1.42,degrees(a)).box(0.,0.,0.,.08,.17,.16,'Pietra scura')
    for a in (-1.9,-1.1):
        pannello(g.child(0.,0.,0.,degrees(a)+90.),0.,-.45,.78,.07,.14,'Buio')
    # Broken rock along the waterline, scrub in the cliff, and stacks in front of it.
    s = Frame('Scogli • faraglioni')
    def battigia(x):
        """Depth at which the headland comes out of the sea."""
        a, b = 2., 14.
        for _ in range(16):
            m = .5*(a+b)
            a, b = (m,b) if quota(x,m) < mare+.02 else (a,m)
        return a
    for x in np.arange(-24.6,-19.2,.21):
        x = float(x)
        d = battigia(x)
        if d < 3.:
            continue
        for k in range(2):
            r = rng.uniform(.16,.34)
            q = d+rng.uniform(-.2,.05)+.42*k
            g = s.child(x+rng.uniform(-.1,.1),q,max(mare,quota(x,q))+.05,rng.uniform(0.,360.))
            g.lump(0.,0.,0.,r*rng.uniform(1.,1.4),r,r*rng.uniform(.7,1.15),rng.choice(('Scoglio scuro','Scoglio','Scoglio','Calcare')),rng,n=7,bands=4)
    for _ in range(46):
        x = rng.uniform(-24.4,-19.4)
        d = battigia(x)+rng.uniform(.5,1.9)
        cespuglio('Macchia canopy • ponente',x,d,quota(x,d),rng.uniform(.15,.3),'Macchia',rng)
    for x,d,r,h in ((-20.9,1.9,.62,1.55),(-22.4,.3,.45,1.),(-20.2,2.6,.3,.55)):
        for k in range(4):
            t = k/4.
            s.lump(x+rng.uniform(-.06,.06),d+rng.uniform(-.06,.06),mare+h*(t+.05),r*(1.12-.62*t),r*(1.05-.6*t),h*.3,('Scoglio scuro','Scoglio','Calcare','Calcare')[k],rng,n=9,bands=5)
        cespuglio('Macchia canopy • faraglioni',x,d,mare+h*1.12,r*.5,'Macchia',rng)
    lamp('Vietri • lume',xyz(-19.6,9.8,quota(-19.6,9.8)+.9),14.,.16,'ffbf78')
    lamp('Vietri • lume',xyz(-20.9,11.,quota(-20.9,11.)+1.3),14.,.16,'ffbf78')


def viadotti():
    """The old railway on stone arches above the port, the motorway on tall piers higher up. Behind both the slope goes on."""
    f = Frame('Viadotto della ferrovia',-15.4,14.2,0.,-3.)
    z, n, passo = 2.05, 8, .78
    for i in range(n):
        u = passo*(i-.5*(n-1))
        giro = [(u+a,z-.62+b) for a,b in centina(.56,10)]
        for k in range(10):
            p, q = giro[k], giro[k+1]
            f.face([(p[0],-.14,p[1]),(q[0],-.14,q[1]),(q[0],-.14,z),(p[0],-.14,z)],'Pietra scura')
            f.face([(p[0],-.14,p[1]),(p[0],.14,p[1]),(q[0],.14,q[1]),(q[0],-.14,q[1])],'Pietra scura')
    for i in range(n+1):
        u = passo*(i-.5*n)
        f.box(u,0.,z-1.6,.22,.28,3.2,'Pietra scura')
    f.box(0.,-.0,z+.03,n*passo+.3,.4,.06,'Travertino')
    f.box(0.,-.18,z+.1,n*passo+.3,.03,.09,'Travertino')
    # A short regional train in plain colours.
    for i in range(3):
        x = -.6+1.02*i
        f.box(x,.02,z+.24,.98,.2,.26,'Scocca')
        f.box(x,-.083,z+.28,.84,.012,.09,'Cristallo')
        f.box(x,-.083,z+.17,.98,.012,.05,'Verde')
        f.box(x,.02,z+.38,.9,.16,.03,'Grigio')
    # The motorway crosses the valley behind and goes on behind the hill of the castle.
    g = Frame('Viadotto dell’autostrada',-10.1,27.4,0.,3.)
    z, l = 3.5, 11.6
    g.box(0.,0.,z,l,.34,.07,'Cemento bianco')
    for e in (-1,1):
        g.box(0.,e*.165,z+.06,l,.014,.06,'Cemento bianco')
    for i in range(9):
        u = l*((i+.5)/9-.5)
        g.box(u,0.,z-1.55,.13,.17,3.1,'Cemento')
        g.box(u,0.,z-.07,.2,.3,.07,'Cemento')
    rng = Random(3)
    for i in range(12):
        x = -5.4+.95*i+rng.uniform(-.2,.2)
        for e in (-1,1):
            if rng.random() < .6:
                g.box(x+e*.2,e*.08,z+.075,.2,.075,.05,rng.choice(('Bianco','Rosso','Grigio','Blu','Celeste')))
                g.box(x+e*.2,e*.08,z+.115,.11,.066,.04,'Cristallo')


def fianco_del_monte(rng):
    """Houses, lemon terraces and trees on the slope above the port and round Vietri."""
    presi = [(-20.35,11.8,1.3),(-19.,9.4,.8)]
    def libero(x, d, r):
        return all(hypot(x-a,d-b) > r+c for a,b,c in presi)
    k = 0
    for _ in range(1500):                                           # houses
        x, d = rng.uniform(-24.,-8.4), rng.uniform(11.4,24.)
        if x < -17.4 and (d < 19.6 or rng.random() < .6):
            continue
        if not libero(x,d,.62) or float(ponente(x,d)) < float(piana(x,d))-.3 and d > 15.5:
            continue
        if d < 14.9 and -18.6 < x < -12.1 or float(colle(x,d)) > float(piana(x,d)) and x > -9.:
            continue
        if rng.random() < .5*max(0.,d-16.)/8.:
            continue
        presi.append((x,d,.62))
        w, l = rng.uniform(.85,1.3), rng.uniform(.8,1.05)
        z = min(quota(x-.4*w,d-.4),quota(x+.4*w,d-.4))
        g = Frame('Ponente • case %d'%(k//9),x,d-.4,z,rng.uniform(-16.,10.))
        da = vista(x,d-.4,w)-z
        piani = rng.choice((2,3,3,4)) if d < 16. else rng.choice((2,2,3))
        cima_ = casa(g,w,l,piani,.37,rng,tetto=rng.choice(('falde','falde','terrazza','padiglione')),da=da,viva=False,sotto=1.2)
        copri(x,d,w,z+cima_-.1)
        k += 1
        if k >= 46:
            break
    # Terraces with lemon trees, held by dry walls that follow the contour.
    f = Frame('Limoneti • muri')
    def curva(x, z, d0, d1):
        """Where the slope reaches the height z."""
        a, b = d0, d1
        if quota(x,a) > z or quota(x,b) < z:
            return None
        for _ in range(18):
            m = .5*(a+b)
            a, b = (m,b) if quota(x,m) < z else (a,m)
        return .5*(a+b)
    for x0_,x1_,z0,z1,d0,d1 in ((-24.4,-20.4,.05,1.2,6.,13.),(-13.6,-9.8,1.75,3.,15.2,20.)):
        for z in np.arange(z0,z1,.3):
            linea = []
            for x in np.arange(x0_,x1_,.32):
                d = curva(float(x),float(z),d0,d1)
                if d is None or not libero(float(x),d,.12):
                    if len(linea) > 2:
                        tratto(f,linea,rng)
                    linea = []
                    continue
                linea.append((float(x),d,float(z)))
            if len(linea) > 2:
                tratto(f,linea,rng)
    n = 0
    for _ in range(2600):                                           # trees and scrub
        x, d = rng.uniform(-24.,-7.6), rng.uniform(6.2,27.)
        z = quota(x,d)
        if z < mare+.5 or not libero(x,d,.2) or d < 11.2 and x > -19.2 or abs(d-14.2) < .45 and x < -12.:
            continue
        if x > -9. and d < 14.:
            continue
        presi.append((x,d,.16))
        sorte, h = rng.random(), rng.uniform(.5,.85)
        if sorte < .16:
            cipresso(Frame('Ponente • alberi',x,d,z,rng.uniform(0.,360.)),h*1.35,rng)
        elif sorte < .34:
            pino(Frame('Ponente • alberi',x,d,z,rng.uniform(0.,360.)),h*1.25,rng,4)
        elif sorte < .55:
            chioma(Frame('Ponente • alberi',x,d,z,rng.uniform(0.,360.)),'Olive crowns • ponente','Olivo',h*.85,h*.42,rng,quanti=4,n=5)
        else:
            cespuglio('Macchia canopy • ponente',x,d,z,rng.uniform(.18,.36),'Macchia',rng)
        n += 1
        if n >= 215:
            break


def tratto(f, linea, rng):
    """One lemon terrace: the wall in front, a level strip, and trees on it."""
    for (a,b,z),(c,e,_) in zip(linea,linea[1:]):
        f.face([(a,b-.2,z-.34),(c,e-.2,z-.34),(c,e-.2,z+.02),(a,b-.2,z+.02)],'Muro a secco')
        f.face([(a,b-.2,z+.02),(c,e-.2,z+.02),(c,e+.12,z+.02),(a,b+.12,z+.02)],'Terrazzo')
    for i,(x,d,z) in enumerate(linea):
        if i%2:
            limone(Frame('Limoneti',x,d-.03,z+.02,rng.uniform(0.,360.)),rng.uniform(.34,.44),rng,4,3)


def monte_del_castello(rng):
    """Scrub, olives, cypresses, pines and rocks on the steep hill, the track with its walls."""
    x0, d0, _ = cima
    presi = [(minerva[0]+u,minerva[1]+.8,1.5) for u in (-1.4,0.,1.4)]+[(arcate[0]+u,arcate[1],.7) for u in (-1.6,-.5,.6,1.7)]+[(bastiglia[0],bastiglia[1],.75)]
    corda = lambda x, d: float(dalla_linea(np.array([x]),np.array([d]),via_al_castello)[0])
    def adatto(x, d, r):
        if float(colle(x,d)) < float(piana(x,d))+.15 or corda(x,d) < .24+.5*r or not all(hypot(x-a,d-b) > .8*(r+c) for a,b,c in presi):
            return False
        return not (abs(x-x0) < 5.2 and -3.9+.17*abs(x-x0-1.) < d-d0 < 2.4) and posti.libera(x,d,.3,.3)
    n = 0
    for _ in range(1800):
        x, d = rng.uniform(-9.6,10.), rng.uniform(11.5,24.5)
        h = rng.uniform(.62,1.05)
        if not adatto(x,d,.26*h):
            continue
        z, sorte = quota(x,d), rng.random()
        presi.append((x,d,.3*h))
        f = Frame('Monte • alberi',x,d,z,rng.uniform(0.,360.))
        if d > 17.2 and sorte < .5:
            cipresso(f,h*1.25,rng)
        elif sorte < .34:
            pino(f,h*1.15,rng,5)
        elif d < 17. and sorte < .8:
            chioma(f,'Olive crowns • monte','Olivo',h*.8,h*.42,rng,quanti=5,n=5)
        else:
            chioma(f,'Evergreen canopy • monte','Leccio',h*.9,h*.44,rng,quanti=5,toni=(1,4),n=5)
        n += 1
        if n >= 92:
            break
    n = 0
    for _ in range(5200):
        x, d, r = rng.uniform(-9.8,10.2), rng.uniform(11.5,25.), rng.uniform(.13,.34)
        if not adatto(x,d,.6*r):
            continue
        presi.append((x,d,.6*r))
        cespuglio('Macchia canopy • monte',x,d,quota(x,d),r,rng.choice(('Macchia','Macchia','Leccio')),rng)
        n += 1
        if n >= 300:
            break
    f = Frame('Monte • rocce')
    n = 0
    for _ in range(4000):
        x, d, r = rng.uniform(-8.6,8.6), rng.uniform(13.,24.6), rng.uniform(.14,.36)
        erto = hypot(quota(x+.3,d)-quota(x-.3,d),quota(x,d+.3)-quota(x,d-.3))/.6
        vicino = max(abs(x-x0)-4.9,0.)+max(d0-2.-d,0.) < 1.6
        if erto < .55 or not adatto(x,d,.7*r) and not (vicino and corda(x,d) > .5 and rng.random() < .3 and d < d0-3.7) or rng.random() < (.2 if vicino else .72):
            continue
        presi.append((x,d,.7*r))
        g = f.child(x,d,quota(x,d)+.02*r,rng.uniform(-25.,25.))
        g.lump(0.,0.,0.,r*1.25,r*.8,r*rng.uniform(.55,.95),rng.choice(('Calcare','Calcare','Scoglio')),rng,n=8,bands=4)
        n += 1
        if n >= 95:
            break
    for _ in range(60):                                              # the slope falls to the valley on the right
        x, d, h = rng.uniform(6.8,8.9), rng.uniform(13.2,25.5), rng.uniform(.6,1.)
        if any(hypot(x-a,d-b) < .8*(.3*h+c) for a,b,c in presi):
            continue
        presi.append((x,d,.3*h))
        g = Frame('Monte • alberi',x,d,quota(x,d),rng.uniform(0.,360.))
        if rng.random() < .3:
            cipresso(g,h*1.2,rng)
        else:
            chioma(g,*(('Olive crowns • monte','Olivo') if rng.random() < .5 else ('Evergreen canopy • monte','Leccio')),h*.85,h*.45,rng,quanti=5,n=5)
    # Low walls hold the bends of the track.
    f = Frame('Monte • muretti')
    for (a,b),(c,e) in zip(via_al_castello,via_al_castello[1:]):
        l = hypot(c-a,e-b)
        m = max(2,round(l/.45))
        for i in range(m):
            p, q = [(a+(c-a)*t,b+(e-b)*t) for t in (i/m,(i+1)/m)]
            zp, zq = quota(*p), quota(*q)
            y = .2
            f.face([(p[0],p[1]-y,zp-.45),(q[0],q[1]-y,zq-.45),(q[0],q[1]-y,zq+.06),(p[0],p[1]-y,zp+.06)] if c > a else [(q[0],q[1]-y,zq-.45),(p[0],p[1]-y,zp-.45),(p[0],p[1]-y,zp+.06),(q[0],q[1]-y,zq+.06)],'Muro a secco')
    for i,(x,d) in enumerate(via_al_castello[1:-1]):
        if i%2 == 0:
            lampione(Frame('Monte • lampioni',x,d+.1,quota(x,d)),.62,1,i in (0,2,4),7.)


# --- Boats ----------------------------------------------------------------------------------------------------------------

def telo(f, angoli, pancia, toni, m=9, k=6, cucitura=None):
    """A bellied sail over four corners (tack, clew, peak, throat). pancia is the draught along each axis, toni alternate from cloth to cloth."""
    a, b, c, d = [np.array(p,float) for p in angoli]
    v = np.array(pancia,float)
    def punto(u, t):
        return tuple(((a*(1-u)+b*u)*(1-t)+(d*(1-u)+c*u)*t+v*sin(pi*u**.85)*(.25+.75*sin(pi*(.12+.8*t)))*(1.-.35*t)).tolist())
    rete = [[punto(i/k,j/m) for i in range(k+1)] for j in range(m+1)]
    for j in range(m):
        for i in range(k):
            f.face([rete[j][i],rete[j][i+1],rete[j+1][i+1],rete[j+1][i]],toni[i%len(toni)])
    if cucitura:
        for i in range(1,k):
            f.line([rete[j][i] for j in range(m+1)],.0055,cucitura,n=3)
    return punto


def pozzo(f, pelle, us, q, fianco, fondo_):
    """The inside of an open boat: a floor at the share q of the height and the planking above it."""
    for u0,u1 in zip(us,us[1:]):
        a, b = [pelle(u,q,-1,-.03) for u in (u0,u1)]
        c, d = [pelle(u,q,1,-.03) for u in (u1,u0)]
        f.face([a,b,c,d],fondo_)
        for s in (-1,1):
            f.face([pelle(u0,q,s,-.03),pelle(u1,q,s,-.03),pelle(u1,1.,s,-.022),pelle(u0,1.,s,-.022)][::s],fianco)
            f.face([pelle(u0,1.,s,-.022),pelle(u1,1.,s,-.022),pelle(u1,1.,s),pelle(u0,1.,s)][::s],fianco)


def cesta(f, x, d, z, r, dentro_, rng):
    """A wicker basket or a crate with the catch, or with cork floats."""
    tornio(f,[(z,.8*r),(z+1.1*r,r),(z+1.1*r,.86*r)],'Tufo',9,x=x,d=d,tappo=False)
    for i in range(7):
        a = 2.4*i
        f.lump(x+.5*r*cos(a)*(i > 0),d+.5*r*sin(a)*(i > 0),z+1.12*r,.32*r,.26*r,.2*r,dentro_,rng,n=5,bands=2)


def mucchio_di_reti(f, x, d, z, rx, rd, rng):
    """A heap of brown net with cork floats."""
    f.lump(x,d,z+.05,rx,rd,.14,'Rete',rng,n=9,bands=4)
    f.lump(x+.3*rx,d-.2*rd,z+.12,.55*rx,.55*rd,.11,'Rete',rng,n=8,bands=3)
    for i in range(11):
        a = 2.4*i
        q = sqrt((i+.5)/11.)
        f.lump(x+.95*rx*q*cos(a),d+.95*rd*q*sin(a),z+.2-.13*q*q,.042,.042,.034,'Arancio' if i%3 else 'Tufo',n=6,bands=2)


def lampara_(f, x, d, z, k=1.):
    """A brass lamp with a wide shade on a bracket."""
    f.tube((x,d,z),(x,d,z+.3*k),.014*k,'Bronzo',n=5)
    f.line([(x,d,z+.3*k),(x-.05*k,d,z+.36*k),(x-.13*k,d,z+.36*k)],.012*k,'Bronzo',n=4)
    f.lump(x-.13*k,d,z+.25*k,.055*k,.055*k,.07*k,'Lampara',n=8,bands=4)
    tornio(f,[(z+.28*k,.12*k),(z+.33*k,.05*k),(z+.36*k,.02*k)],'Bronzo',9,x=x-.13*k,d=d)


def vela_latina(x, d, rotta, l, rng):
    """The wooden fishing boat with her cream lateen sail: a high stem, a short mast that leans forward and a yard longer than the hull."""
    f = Frame('Vela latina',x,d,mare,rotta)
    b = .285*l
    sezioni = ((-.5,.22,.158),(-.46,.46,.146),(-.38,.72,.13),(-.24,.92,.117),(-.06,1.,.111),(.12,.98,.114),(.26,.84,.124),(.37,.58,.14),(.45,.3,.158),(.505,.03,.176))
    pelle = scafo(f,l,b,sezioni,((.1,'Antivegetativa'),(.2,'Bianco'),(.62,'Azzurro'),(.7,'Giallo'),(.86,'Bianco'),(1.,'Legno')),None,slancio=.045,orlo_='Legno',liscio=32)
    pozzo(f,pelle,[-.44+.0544*i for i in range(17)],.56,'Tavola','Tavola')
    f.face([pelle(u,.97,-1,-.02) for u in (-.5,-.46,-.42)]+[pelle(u,.97,1,-.02) for u in (-.42,-.46,-.5)],'Legno')
    f.face([pelle(u,.97,-1,-.02) for u in (.33,.37,.45,.505)]+[pelle(u,.97,1,-.02) for u in (.505,.45,.37,.33)],'Legno')
    fondo_ = .56*.113*l
    for u in np.arange(-.36,.34,.07):                                             # ribs and thwarts
        for s in (-1,1):
            f.tube(pelle(float(u),.58,s,-.045),pelle(float(u),.96,s,-.035),.014,'Legno',n=4)
    for u in (-.27,-.03,.2):
        w = abs(pelle(u,.86,1,-.03)[1])
        f.box(u*l,0.,.86*.113*l,.05*l,2*w,.03,'Tavola')
    f.tube((.475*l,0.,.02*l),(.525*l,0.,.235*l),.021*l,'Legno',.015*l,n=6)              # stem and stern post
    f.lump(.527*l,0.,.24*l,.02*l,.02*l,.016*l,'Rosso',n=7,bands=3)
    f.tube((-.485*l,0.,.02*l),(-.51*l,0.,.185*l),.017*l,'Legno',.013*l,n=6)
    # Rudder and tiller.
    f.box(-.535*l,0.,.045*l,.04*l,.02*l,.17*l,'Legno')
    f.tube((-.525*l,0.,.18*l),(-.36*l,.03*l,.205*l),.0075*l,'Legno',n=5)
    # Mast, yard and sail, which stands out to the side of the viewer.
    v = 1.
    piede, cima_ = (.1*l,0.,.05*l), (.165*l,0.,.735*l)
    f.tube(piede,cima_,.0165*l,'Legno',.0115*l,n=8)
    f.lump(.166*l,0.,.745*l,.017*l,.017*l,.017*l,'Giallo',n=7,bands=3)
    basso, alto = (.6*l,v*.012*l,.17*l), (-.4*l,v*.075*l,1.2*l)
    nodo = tuple(a+(c-a)*.44 for a,c in zip(basso,alto))
    meta = (nodo[0],nodo[1],nodo[2]+.012*l)
    f.tube(basso,meta,.0085*l,'Legno',.0125*l,n=7)
    f.tube(meta,alto,.0125*l,'Legno',.0055*l,n=7)
    for t in (.36,.4,.44,.48,.52):                                                 # the two spars lashed together
        p = tuple(a+(c-a)*t for a,c in zip(basso,alto))
        f.tube((p[0]-.004*l,p[1],p[2]+.006*l),(p[0]+.004*l,p[1],p[2]+.016*l),.0155*l,'Tela',n=7)
    scotta = (-.385*l,v*.15*l,.235*l)
    velo_ = telo(f,((basso[0]-.02*l,basso[1],basso[2]+.012*l),scotta,(alto[0]+.018*l,alto[1],alto[2]-.03*l),(alto[0]+.024*l,alto[1],alto[2]-.032*l)),(-.02*l,v*.115*l,-.01*l),('Vela panna','Vela panna 2'),20,12,'Tufo')
    rosa_dei_venti(f,velo_,l)
    for t,m,r in ((.032,'Antivegetativa',.007),(.052,'Tufo',.004)):
        f.line([velo_(i/24,t) for i in range(25)],r*l,m,n=5)
    for t in np.arange(.04,.98,.055):                                              # lashings along the yard
        p = tuple(a+(c-a)*float(t) for a,c in zip(basso,alto))
        q = velo_(0.,min(.99,float(t)))
        f.tube(p,q,.0032*l,'Tela',n=3)
    for u in np.arange(.1,.98,.1):                                                 # reef points
        p = velo_(float(u),.17)
        f.tube((p[0],p[1]+.012,p[2]+.01),(p[0]+.008*l,p[1]+.02,p[2]-.055*l),.0019*l,'Tufo',n=3)
    f.tube(scotta,(-.44*l,.05*l,.16*l),.0036*l,'Tufo',n=4)
    f.tube(nodo,(cima_[0],cima_[1],cima_[2]-.01*l),.005*l,'Tufo',n=4)
    for s in (-1,1):
        f.tube(cima_,pelle(-.02,1.,s),.0032*l,'Tufo',n=3)
    f.tube(cima_,(-.3*l,0.,.13*l),.0032*l,'Tufo',n=3)
    f.line([basso,(.57*l,0.,.16*l),(.5*l,0.,.18*l)],.0036*l,'Tufo',n=3)
    f.face([(alto[0],alto[1],alto[2]+.0*l),(alto[0]+.0*l,alto[1],alto[2]+.05*l),(alto[0]-.115*l,alto[1]-.02*l,alto[2]+.022*l)],'Rosso')
    # What lies on board, and the crew.
    z = fondo_
    mucchio_di_reti(f,.24*l,.0,z+.02,.42,.34,rng)
    for u,w,m in ((-.14,.12,'Inox'),(-.12,-.13,'Celeste'),(.04,.2,'Inox')):
        cesta(f,u*l,w*l*.5,z,.13,m,rng)
    f.box(-.2*l,.0,z+.08,.3,.4,.15,'Tavola')
    for i in range(6):
        f.lump(-.2*l+.09*(i%3-1),-.09+.17*(i//3),z+.17,.07,.022,.022,'Inox',n=6,bands=2)
    lampara_(f,-.455*l,.055*l,.155*l,1.15)
    lampara_(f,-.455*l,-.055*l,.155*l,1.15)
    for s in (-1,1):                                                              # cork fenders and a coil of rope
        for u in (-.1,.16):
            p = pelle(u,.9,s,.05)
            f.tube(p,(p[0],p[1],p[2]-.26),.045,'Tufo',n=7)
    f.line([(.42*l+.09*cos(a),.09*sin(a),.158*l+.004*i) for i,a in enumerate(2*pi*j/8 for j in range(17))],.016,'Tufo',n=4)
    g = f.child(name='Vela latina • equipaggio')
    marinaio(g.child(-.4*l,.0,.105*l,90.),rng,.74,'Rosso','siede')
    marinaio(g.child(-.05*l,.03*l,z,150.),rng,.74,'Bianco','piedi')
    marinaio(g.child(.13*l,.055*l,.098*l,200.),rng,.74,'Blu','siede')
    f.light('Vela latina',(-.44*l,.1*l,.213*l),14.,.14,'ffc164')
    f.light('Vela latina • riflesso',(-.17*l,.34*l,.245*l),45.,.52,'ffca85',(-.16*l,.105*l,.5*l))


def rosa_dei_venti(f, telo, l):
    """A wind rose in ochre and brick red, painted across the curved panels of the lateen sail."""
    def punto(a, r):
        t = .348+r*cos(a)
        # Measure distance from the leech, compensating for the narrowing cloth.
        u = 1.-(.264-r*sin(a))/(1.-t)
        x, d, z = telo(u,t)
        return x,d+.003*l,z

    for i in range(8):
        a = i*pi/4
        for s,m in ((-1,'Antivegetativa'),(1,'Tufo')):
            # Split the long points so the ink follows the belly of the sail.
            def coppia(t):
                return punto(a,.035+t*(.093 if i%2 else .138)),punto(a+s*(1-t)*pi/8,.049+t*(.079 if i%2 else .124))
            p,q = coppia(0.)
            for k in range(1,5):
                r,w = coppia(k/4)
                f.face(([p,q,r] if k==4 else [p,q,w,r])[::s],m)
                p,q = r,w
            f.face([punto(a,0.),punto(a+s*pi/8,.049),punto(a,.035)][::s],'Blu')
        f.line([punto(a+pi*(j+1)/40,.107) for j in range(9)],l*.0029,'Tufo',n=4)


def marinaio(f, rng, h, maglia, posa='piedi'):
    """A fisherman with rolled-up trousers and a straw hat or a cap."""
    pelle = rng.choice(('Pelle','Pelle scura'))
    if posa == 'siede':
        for s in (-1,1):
            f.tube((s*.06*h,.0,.05*h),(s*.09*h,-.24*h,.07*h),.058*h,'Panna',.046*h,n=6)
            f.tube((s*.09*h,-.24*h,.07*h),(s*.09*h,-.27*h,-.16*h),.04*h,pelle,.03*h,n=5)
        z = 0.
    else:
        for s in (-1,1):
            f.tube((s*.06*h,s*.05*h,.0),(s*.058*h,s*.02*h,.22*h),.03*h,pelle,.04*h,n=5)
            f.tube((s*.058*h,s*.02*h,.2*h),(s*.05*h,0.,.47*h),.047*h,'Panna',.06*h,n=6)
        z = .43*h
    f.tube((0.,.0,z+.02*h),(0.,-.02*h,z+.37*h),.092*h,maglia,.118*h,n=8)
    f.tube((0.,-.02*h,z+.37*h),(0.,-.02*h,z+.43*h),.1*h,maglia,.04*h,n=8)
    if maglia != 'Rosso':
        for k in (.1,.18,.26):
            f.tube((0.,-.005*h-.05*k*h,z+k*h),(0.,-.005*h-.05*k*h,z+(k+.035)*h),(.1+.07*k)*h,'Blu' if maglia == 'Bianco' else 'Bianco',n=8)
    for s in (-1,1):
        a, b, c = (s*.115*h,-.02*h,z+.35*h), (s*.17*h,-.13*h,z+.2*h), (s*.07*h,-.27*h,z+.22*h)
        f.tube(a,b,.036*h,maglia,.03*h,n=5)
        f.tube(b,c,.028*h,pelle,.024*h,n=5)
    f.lump(0.,-.03*h,z+.51*h,.06*h,.068*h,.08*h,pelle,n=8,bands=4)
    if rng.random() < .6 and h > .5:
        tornio(f,[(z+.545*h,.15*h),(z+.56*h,.15*h),(z+.565*h,.072*h),(z+.62*h,.055*h)],'Panna',10,d=-.02*h)
    else:
        f.lump(0.,-.01*h,z+.56*h,.07*h,.075*h,.045*h,'Rosso',n=8,bands=3)


def gozzo(x, d, rotta, l, rng, tipo, toni):
    """An open boat of the coast, pointed at both ends. tipo: awning, lamps or net."""
    f = Frame('Gozzo • '+tipo,x,d,mare,rotta)
    a, b_, c = toni
    b = .33*l
    sezioni = ((-.5,.1,.185),(-.45,.4,.165),(-.36,.7,.148),(-.2,.94,.135),(0.,1.,.132),(.2,.93,.139),(.34,.68,.155),(.44,.36,.177),(.5,.06,.2))
    pelle = scafo(f,l,b,sezioni,((.14,'Antivegetativa'),(.24,'Bianco'),(.74,a),(.84,b_),(1.,c)),None,slancio=.035,orlo_='Legno',liscio=20)
    pozzo(f,pelle,[-.45+.0742*i for i in range(13)],.5,'Tavola','Tavola')
    for u0,u1 in ((-.5,-.38),(.34,.5)):
        m = [u for u in (-.5,-.45,-.38) if u0 <= u <= u1] if u0 < 0 else [.34,.44,.5]
        f.face([pelle(u,.96,-1,-.02) for u in m]+[pelle(u,.96,1,-.02) for u in reversed(m)],'Legno')
    for u in (-.22,.02,.24):
        f.box(u*l,0.,.8*.134*l,.07*l,2*abs(pelle(u,.8,1,-.03)[1]),.03,'Tavola')
    f.tube((.475*l,0.,.03*l),(.525*l,0.,.265*l),.022*l,b_,.016*l,n=6)
    f.tube((-.485*l,0.,.03*l),(-.505*l,0.,.21*l),.018*l,'Legno',.014*l,n=6)
    z, k = .5*.134*l, .235*l
    g = f.child(name='Gozzo • equipaggio')
    if tipo == 'tenda':
        tenda = b_ if a == 'Bianco' else a
        for u in (-.3,.16):
            for s in (-1,1):
                f.tube(pelle(u,1.,s,-.02),(u*l,s*.13*l,.46*l),.0075*l,'Bianco',n=5)
        n = 8
        for i in range(n):
            u0, u1 = [(-.35+.56*j/n)*l for j in (i,i+1)]
            for s0,s1,z0,z1 in ((-.17,0.,.445,.485),(0.,.17,.485,.445)):
                f.face([(u0,s0*l,z0*l),(u1,s0*l,z0*l),(u1,s1*l,z1*l),(u0,s1*l,z1*l)],'Bianco' if i%2 else tenda)
            for s in (-1,1):
                f.face([(u0,s*.172*l,.4*l),(u1,s*.172*l,.4*l),(u1,s*.17*l,.445*l),(u0,s*.17*l,.445*l)][::-s],'Bianco' if i%2 else tenda)
        for u,s,m in ((-.2,.05,'Rosso'),(-.2,-.06,'Bianco'),(.03,.05,'Turchese'),(.03,-.05,'Rosa')):
            seduto(g.child(u*l,s*l,.115*l,90. if u < 0 else -90.),rng,k,.0,m)
        f.box(-.52*l,0.,.13*l,.05*l,.07*l,.14*l,'Grigio')
        f.light('Gozzo',(-.08*l,.0,.4*l),3.5,.07,'ffcf8a')
    elif tipo == 'lampare':
        for u,s in ((-.44,-.05),(-.44,.05),(-.36,0.)):
            lampara_(f,u*l,s*l,.16*l,1.15)
        mucchio_di_reti(f,.1*l,.0,z+.01,.3,.26,rng)
        cesta(f,-.12*l,.05*l,z,.1,'Inox',rng)
        marinaio(g.child(-.02*l,-.05*l,.118*l,80.),rng,.6,'Bianco','siede')
        marinaio(g.child(.29*l,0.,z,200.),rng,.6,'Rosso','piedi')
        for s in (-1,1):
            f.tube((-.05*l,s*.1*l,.17*l),(-.3*l,s*.42*l,-.01*l),.0075*l,'Tavola',n=5)
        f.light('Lampara',(-.56*l,.1*l,.3*l),8.,.07,'ffe0a0')
    else:
        mucchio_di_reti(f,-.13*l,.02*l,z+.01,.34,.3,rng)
        marinaio(g.child(-.33*l,.0,.115*l,90.),rng,.62,'Blu','siede')
        marinaio(g.child(.12*l,.06*l,z,175.),rng,.62,'Bianco','piedi')
        for w,m in ((-.08,'Inox'),(.09,'Celeste')):
            cesta(f,.3*l,w*l,z,.1,m,rng)
        # The net goes over the side; its floats draw a wide arc on the water.
        arco_ = [(.05*l-2.1*sin(t),-.17*l-.95*(1.-cos(t))) for t in (1.15*pi*i/20 for i in range(21))]
        f.line([(.05*l,-.15*l,z+.24)]+[(px,py,.012) for px,py in arco_],.007,'Rete',n=3)
        for px,py in arco_[1:]:
            f.lump(px,py,.02,.042,.042,.036,'Arancio',n=6,bands=3)


def traghetto(x, d, rotta, l, rng):
    """The white ferry to Amalfi: two decks with benches in the open air."""
    f = Frame('Traghetto',x,d,mare,rotta)
    b = .235*l
    pelle = scafo(f,l,b,((-.5,.9,.1),(-.4,.97,.1),(-.1,1.,.102),(.15,.95,.11),(.3,.72,.122),(.41,.4,.136),(.51,.02,.152)),((.1,'Antivegetativa'),(.5,'Bianco'),(.66,'Azzurro'),(1.,'Bianco')),'Grigio',slancio=.07,liscio=20)
    for s in (-1,1):
        for u in np.arange(-.34,.24,.075):
            u = float(u)
            f.face([pelle(u,q,s,.008) for u,q in ((u,.74),(u+.04,.74),(u+.04,.9),(u,.9))][::-s],'Vetro della nave')
    def ponte(linea, z0, z1, mat, rientro=.0, coperchio=None):
        cabina(f,[(u*l,w*l) for u,w in linea],z0*l,[((u-rientro)*l,max(.003,w-.4*rientro)*l) for u,w in linea],z1*l,mat,coperchio)
    casa1 = [(-.36,.092),(.02,.092),(.16,.08),(.25,.05),(.285,.02)]
    ponte(casa1,.1,.122,'Bianco')
    ponte(casa1,.122,.158,'Vetro della nave',.006)
    for u in np.arange(-.34,.17,.052):
        for s in (-1,1):
            f.box(float(u)*l,s*.0915*l,.14*l,.009*l,.006*l,.038*l,'Bianco')
    ponte([(-.46,.103),(-.2,.104),(.05,.102),(.2,.085),(.3,.05),(.34,.015)],.158,.168,'Bianco',0.,'Tavola')
    casa2 = [(.02,.055),(.12,.055),(.19,.042),(.225,.015)]
    ponte(casa2,.168,.18,'Bianco')
    ponte(casa2,.18,.207,'Vetro della nave',.01)
    ponte([(.0,.062),(.12,.062),(.2,.046),(.235,.015)],.207,.214,'Bianco')
    f.box(.07*l,0.,.235*l,.012*l,.05*l,.045*l,'Bianco')
    f.box(.07*l,0.,.262*l,.01*l,.075*l,.006*l,'Bianco')
    f.tube((.07*l,0.,.25*l),(.066*l,0.,.31*l),.003*l,'Bianco',n=4)
    g = f.child(name='Traghetto • passeggeri')
    for i in range(7):
        u = -.42+.058*i
        for s in (-1,1):
            f.box(u*l,s*.045*l,.176*l,.014*l,.062*l,.006*l,'Azzurro')
            f.box((u-.008)*l,s*.045*l,.186*l,.004*l,.062*l,.016*l,'Azzurro')
            for w in (.028,.06):
                if rng.random() < .62:
                    seduto(g.child(u*l,s*w*l,.168*l,90.),rng,.24,.05)
    for s in (-1,1):
        us = [-.455+.046*i for i in range(11)]
        for z in (.18,.192):
            f.line([(u*l,s*.1025*l,z*l) for u in us],.0014*l,'Bianco',n=3)
        for u in us:
            f.tube((u*l,s*.1025*l,.167*l),(u*l,s*.1025*l,.192*l),.0014*l,'Bianco',n=3)
    persona(g.child(.4*l,.02*l,.137*l,60.),rng,.26)
    persona(g.child(-.44*l,-.03*l,.101*l,60.),rng,.26)
    f.tube((-.485*l,0.,.1*l),(-.5*l,0.,.185*l),.0025*l,'Legno',n=4)
    p = f.p(-.5*l,0.,.182*l)
    tricolour('Traghetto • bandiera',p.x*C-p.y*S,p.x*S+p.y*C,p.z,.38,('2e8f57','f6f3ea','cf3a35'),radians(10.),vertical=True)
    f.light('Traghetto',(-.1*l,.0,.15*l),4.,.1,'ffd9a0')
    f.light('Traghetto',(-.25*l,.13*l,.2*l),5.,.1,'ffd9a0')


def barca_a_vela(f, l, rng, tono='Bianco', filetto='Blu', vele=False, vicina=False):
    """A cruising yacht, at her berth with the sail under its cover or under white canvas."""
    pelle = scafo(f,l,.29*l,((-.5,.78,.13),(-.36,.93,.122),(-.16,1.,.117),(.06,.98,.12),(.25,.78,.132),(.4,.43,.148),(.51,.02,.168)),((.1,'Antivegetativa'),(.2,filetto),(.86,tono),(1.,filetto)),'Tavola',liscio=20 if vicina else 0)
    cabina(f,[(-.14*l,.08*l),(.2*l,.062*l),(.29*l,.024*l)],.118*l,[(-.135*l,.066*l),(.14*l,.05*l),(.2*l,.02*l)],.17*l,'Bianco')
    for s in (-1,1):
        pannello(f.child(.02*l,s*.0755*l,0.,90.+90.*s-4.*s),0.,.0,.147*l,.22*l,.02*l,'Vetro 3')
    f.box(-.29*l,0.,.128*l,.25*l,.14*l,.02*l,'Tavola')
    mx, alto = .09*l, 1.3*l
    f.tube((mx,0.,.1*l),(mx,0.,alto),.013*l,'Inox',.009*l,n=5)
    for h,w in ((.56,.09),(.92,.065)):
        f.tube((mx,-w*l,h*l),(mx,w*l,h*l),.0045*l,'Inox',n=3)
    for s in ((-1,) if vele else (-1,1)):                          # the sails lie against the shrouds on the near side
        f.line([(mx-.02*l,s*.135*l,.12*l),(mx,s*.09*l,.56*l),(mx,s*.065*l,.92*l),(mx,0.,1.25*l)],.0028*l,'Zinco',n=3)
    if vicina:
        for s in (-1,1):
            us = [-.44+.085*i for i in range(12)]
            f.line([(*pelle(u,1.,s,-.03)[:2],pelle(u,1.,s)[2]+.055*l) for u in us],.0022*l,'Inox',n=3)
            for u in us:
                p = pelle(u,1.,s,-.03)
                f.tube(p,(*p[:2],p[2]+.055*l),.0018*l,'Inox',n=3)
    if vele:
        v = vele
        f.tube((mx,0.,.24*l),(-.38*l,.11*v*l,.25*l),.01*l,'Inox',n=5)
        telo(f,((mx-.015*l,0.,.27*l),(-.37*l,.11*v*l,.27*l),(mx-.05*l,.004*l,1.27*l),(mx-.012*l,0.,1.27*l)),(-.01*l,v*.075*l,0.),('Vela bianca','Vela bianca 2') if vicina else ('Vela bianca',),14 if vicina else 7,8 if vicina else 4,'Tufo' if vicina else None)
        telo(f,((.47*l,0.,.18*l),(-.04*l,.13*v*l,.2*l),(mx+.02*l,0.,1.15*l),(mx+.025*l,0.,1.14*l)),(0.,v*.075*l,0.),('Vela bianca','Vela bianca 2') if vicina else ('Vela bianca',),13 if vicina else 6,7 if vicina else 4,'Tufo' if vicina else None)
    else:
        f.tube((mx-.01*l,0.,.27*l),(-.35*l,0.,.285*l),.026*l,filetto if filetto != 'Bianco' else 'Blu',.02*l,n=6)
        f.tube((.49*l,0.,.19*l),(mx+.01*l,0.,1.2*l),.012*l,rng.choice(('Tela','Tela',filetto)),.006*l,n=4)
        f.box(-.14*l,0.,.2*l,.1*l,.15*l,.06*l,rng.choice(('Blu',filetto,'Tela')))


def deriva(x, d, rotta, l, rng):
    """A small dinghy of the sailing school with one square-headed sail."""
    f = Frame('Derive',x,d,mare,rotta)
    scafo(f,l,.44*l,((-.5,.8,.17),(-.2,1.,.165),(.15,.95,.17),(.38,.72,.185),(.5,.42,.2)),((.7,'Bianco'),(1.,'Azzurro')),'Panna',slancio=.03)
    f.tube((.3*l,0.,.15*l),(.29*l,0.,1.15*l),.014*l,'Tavola',n=5)
    f.tube((.29*l,0.,.32*l),(-.42*l,.14*l,.34*l),.011*l,'Tavola',n=5)
    telo(f,((.28*l,.01,.36*l),(-.42*l,.14*l,.38*l),(-.3*l,.1*l,1.42*l),(.27*l,.01,1.1*l)),(0.,.07*l,0.),(rng.choice(('Vela bianca','Vela panna')),),7,5)
    marinaio(f.child(-.18*l,-.07*l,.19*l,0.,name='Derive • gente'),rng,.42,rng.choice(('Rosso','Blu')),'siede')


def motoscafo(f, l, rng, tono='Bianco', filetto='Azzurro'):
    """A motor cruiser with a raked windscreen."""
    scafo(f,l,.33*l,((-.5,.86,.13),(-.3,.97,.13),(0.,1.,.138),(.2,.85,.152),(.36,.55,.17),(.46,.24,.185),(.51,.02,.197)),((.14,'Antivegetativa'),(.62,tono),(.76,filetto),(1.,tono)),'Bianco')
    f.box(-.33*l,0.,.137*l,.27*l,.24*l,.018*l,'Tavola')
    cabina(f,[(-.2*l,.11*l),(.12*l,.09*l),(.22*l,.05*l)],.14*l,[(-.17*l,.09*l),(.02*l,.075*l),(.07*l,.04*l)],.26*l,'Cristallo')
    f.box(-.09*l,0.,.268*l,.24*l,.2*l,.016*l,'Bianco')
    f.box(-.4*l,0.,.17*l,.09*l,.2*l,.05*l,rng.choice(('Tela','Blu','Panna')))


def gozzetto(f, l, rng):
    """A small moored rowing boat with thwarts, or under a tarpaulin."""
    a, b = rng.choice((('Azzurro','Bianco'),('Bianco','Rosso'),('Verde','Bianco'),('Bianco','Azzurro'),('Rosso','Bianco'),('Giallo','Azzurro'),('Celeste','Bianco')))
    sezioni = ((-.5,.3,.19),(-.4,.68,.17),(-.15,.97,.155),(.1,.97,.157),(.32,.66,.175),(.45,.26,.2),(.5,.05,.215))
    pelle = scafo(f,l,.36*l,sezioni,((.16,'Antivegetativa'),(.78,a),(1.,b)),None,slancio=.03,orlo_='Legno')
    if rng.random() < .35:
        f.shape([pelle(u,1.,s) for u in (-.45,-.15,.1,.32,.46) for s in (-1,1)]+[(u*l,0.,.27*l) for u in (-.42,-.15,.1,.32,.42)],
                [(2*i+0,2*i+2,10+i+1,10+i) for i in range(4)]+[(2*i+3,2*i+1,10+i,10+i+1) for i in range(4)],rng.choice(('Panna','Blu','Verde bottiglia')))
        return
    pozzo(f,pelle,[-.42,-.15,.1,.32,.44],.45,'Tavola','Tavola')
    for u in (-.25,.05,.27):
        f.box(u*l,0.,.8*.158*l,.09*l,2*abs(pelle(u,.8,1,-.03)[1]),.025,'Tavola')
    if rng.random() < .6:
        f.box(-.53*l,0.,.17*l,.08*l,.09*l,.17*l,rng.choice(('Grigio','Nero')))


def pontili(rng):
    """Pontoons with moored boats in front of the palaces on the right."""
    f = Frame('Pontili')
    for k,x in enumerate((11.4,15.4,19.6)):
        X, D = dentro(x,0.)
        giro = degrees(float(piega(x)))-90.                                       # runs out to sea
        l = (9.2,9.8,9.)[k]
        g = f.child(X,D,mare,giro)
        g.box(l*.5,0.,.2,l,.62,.1,'Tavola')
        for s in (-1,1):
            g.box(l*.5,s*.3,.2,l,.04,.13,'Bianco')
        for i in range(8):
            g.box(.7+(l-1.)*i/7.,0.,.09,.5,.56,.14,'Grigio')
        for i in range(6):
            for s in (-1,1):
                a = .5+(l-.8)*i/5.
                g.tube((a,s*.36,-.4),(a,s*.36,.72),.036,'Legno',n=6)
        for i in range(4):
            a = 1.3+(l-1.6)*i/3.
            g.box(a,.0,.42,.09,.09,.34,'Bianco')
            g.box(a,.0,.61,.1,.1,.05,'Lampada')
        if k < 2:
            g.light('Pontili',(.6*l,0.,1.),6.,.1,'ffd69a')
        gente(g.child(name='Pontili • gente'),[(2.2,.0,.255,2),(.55*l,.05,.255,1),(.86*l,.0,.255,2)],rng,.32)
        g.face([(-.3,-.24,.72),(-.3,.24,.72),(.9,.24,.26),(.9,-.24,.26)][::-1],'Tavola')
        for s in (-1,1):
            a = 1.55
            while a < l-.3:
                tipo = rng.choice(('gozzo','gozzo','gozzo','vela','vela','motore'))
                lungo_ = {'gozzo': rng.uniform(1.,1.35), 'vela': rng.uniform(1.75,2.2), 'motore': rng.uniform(1.4,1.8)}[tipo]
                passo = {'gozzo': .56, 'vela': .74, 'motore': .7}[tipo]
                a += .5*passo
                if rng.random() < .1 or a > l-.2:
                    a += .5*passo
                    continue
                q = g.child(a,s*(.46+.5*lungo_),0.,90.*s+rng.uniform(-3.,3.),name='Pontili • barche %d'%(2*k+(s > 0)))
                if tipo == 'gozzo':
                    gozzetto(q,lungo_,rng)
                elif tipo == 'vela':
                    barca_a_vela(q,lungo_,rng,rng.choice(('Bianco','Bianco','Panna','Blu notte')),rng.choice(('Blu','Azzurro','Verde bottiglia','Rosso')))
                else:
                    motoscafo(q,lungo_,rng,'Bianco',rng.choice(('Azzurro','Blu','Rosso','Turchese')))
                a += .5*passo


def canoa(f, rng, tono):
    """A sea kayak with its paddler."""
    l = 1.5
    scafo(f,l,.22,((-.5,.03,.1),(-.36,.55,.075),(-.12,1.,.068),(.12,1.,.068),(.36,.55,.078),(.5,.03,.105)),((.5,tono),(1.,'Bianco')),tono,slancio=.02,pesca=.03)
    g = f.child(name='Canoe • gente')
    h, pelle, m = .46, rng.choice(pelli), rng.choice(('Rosso','Arancio','Giallo','Turchese'))
    g.tube((-.05,0.,.09),(-.02,0.,.09+.36*h),.1*h,m,.12*h,n=7)
    testa(g,rng,.0,0.,.09+.47*h,h,pelle,.3)
    a, b = (.17,-.44,.36), (.2,.44,.05)
    f.tube(a,b,.0095,'Nero',n=4)
    for p,t in ((a,-1.),(b,1.)):
        f.lump(p[0],p[1]+t*.045,p[2]-t*.03,.028,.075,.05,'Giallo',n=6,bands=2)
    for s,t in ((-1,.33),(1,.67)):
        q = tuple(u+(v-u)*t for u,v in zip(a,b))
        g.tube((-.01,s*.11*h,.09+.33*h),q,.03*h,pelle,.024*h,n=4)


def gabbiano(f, w):
    """A gull that glides."""
    f.lump(0.,0.,0.,.085*w,.23*w,.07*w,'Bianco',n=6)
    f.tube((0.,-.2*w,.01*w),(0.,-.31*w,-.005*w),.032*w,'Giallo',.01*w,n=4)
    f.face([(-.05*w,.18*w,.0),(.05*w,.18*w,.0),(.075*w,.32*w,.0),(-.075*w,.32*w,.0)],'Bianco')
    for s in (-1,1):
        f.face([(s*.05*w,-.1*w,.03*w),(s*.3*w,-.14*w,.13*w),(s*.3*w,.03*w,.12*w),(s*.05*w,.1*w,.03*w)][::s],'Grigio')
        f.face([(s*.3*w,-.14*w,.13*w),(s*.62*w,.0,.08*w),(s*.3*w,.03*w,.12*w)][::s],'Grigio')
        f.face([(s*.5*w,-.055*w,.1*w),(s*.66*w,.02*w,.072*w),(s*.5*w,-.0*w,.1*w)][::s],'Nero')


def vita_sul_mare(rng):
    """The fleet, swimmers along a line of buoys, kayaks, gulls."""
    for tipo,x,d,rotta,l,_ in flotta:
        if tipo == 'latina':
            vela_latina(x,d,rotta,l,rng)
        elif tipo == 'gozzo':
            gozzo(x,d,rotta,l,rng,'tenda',('Azzurro','Bianco','Giallo') if x > 0. else ('Bianco','Verde','Rosso'))
        elif tipo == 'lampara':
            gozzo(x,d,rotta,l,rng,'lampare',('Verde','Giallo','Bianco'))
        elif tipo == 'rete':
            gozzo(x,d,rotta,l,rng,'rete',('Bianco','Rosso','Azzurro'))
        elif tipo == 'traghetto':
            traghetto(x,d,rotta,l,rng)
        elif tipo == 'deriva':
            deriva(x,d,rotta,l,rng)
        else:
            barca_a_vela(Frame('Barca a vela',x,d,mare,rotta),l,rng,'Bianco','Blu',vele=1.,vicina=True)
            g = Frame('Barca a vela • gente',x,d,mare,rotta)
            for u,s,a in ((-.3,.06,0.),(-.24,-.06,180.),(-.4,.03,90.)):
                seduto(g.child(u*l,s*l,.13*l,a),rng,.44,.05)
    f = Frame('Boe')
    linea = [(-3.9,-7.6),(-1.6,-8.8),(.8,-9.8),(3.2,-10.5),(5.6,-11.1)]
    punti = []
    for (a,b),(c,e) in zip(linea,linea[1:]):
        punti += [(a+(c-a)*i/6.,b+(e-b)*i/6.) for i in range(6)]
    punti.append(linea[-1])
    f.line([(x,d,mare+.03) for x,d in punti],.008,'Bianco',n=3)
    for i,(x,d) in enumerate(punti):
        r = .1 if i%6 == 0 else .062
        f.lump(x,d,mare+.03,r,r,r,'Arancio' if i%6 == 0 else 'Bianco' if i%2 else 'Rosso',n=8,bands=4)
    g = Frame('Mare • nuotatori')
    for x,d in ((-2.6,-7.3),(-1.9,-7.),(.2,-8.4),(1.1,-8.9),(2.1,-9.),(4.2,-9.9),(-.6,-6.7),(2.9,-8.2)):
        bagnante(g.child(x,d,mare,rng.uniform(0.,360.)),rng,'acqua',.4)
    for x,d,rotta,m in ((-3.2,-14.2,170.,'Arancio'),(-4.7,-15.3,166.,'Giallo'),(1.7,-15.2,12.,'Rosso'),(7.6,-20.,190.,'Turchese')):
        canoa(Frame('Canoe',x,d,mare+.01,rotta),rng,m)
    g = Frame('Gabbiani')
    for x,d,z,giro,rollio in ((-3.6,-27.,3.2,120.,.3),(3.5,-24.,3.9,60.,-.2),(4.7,-25.5,3.1,75.,.15),(-7.2,-16.,3.4,140.,.1),(8.6,-28.,3.,40.,-.2),(-14.,-26.,3.5,100.,.2)):
        gabbiano(g.child(x,d,z,giro),.62)
    for x,d in ((-15.4,-5.1),(-16.3,-5.8)):
        gabbiano(g.child(x,d,mare+1.05,rng.uniform(0.,360.)),.4)


# --- Everything in its place ---------------------------------------------------------------------------------------------------

rng = Random(1218)
group('01  •  Mountains')
montagne()
group('02  •  Modern town')
citta.fill(('quarter','quarter','estate','quarter','villas'),walls=('f0dcb6','e9c9a4','f4ead2','e2b48c','ead7bb','d9a583'),roofs=('c47a55','b46c4b','cfc2aa','d3c6af'),trees=('3f6238','587a42','78924c'),
           roof=('flat','hip','flat'),floors=(3,4,4,5),rise=.18,lit=.26,lamps=4,cypress=.16,pines=.3,paving='a79f94',lawn='7f8f55',slabs=(5,6,7),
           where=lambda x, d: x > 8.9+.3*max(0.,14.5-d) and (d > 14.6 or x > 11.5) and float(colle(x,d)) < float(citta.ground(x,d))+.05)
group('03  •  Ground and sea')
terreno()
tirreno()
pavimento()
spiaggia()
group('04  •  Seafront')
riserva()
palazzi(rng)
group('05  •  Cathedral')
duomo()
group('06  •  Old town')
annunziata(*porta)
giardino_della_minerva(rng)
acquedotto()
quante,luci = centro_storico(rng)
vicoli(rng,luci)
group('07  •  Castle of Arechi')
castello()
bastiglia_()
monte_del_castello(rng)
group('08  •  Lungomare')
lungomare(rng)
bagni(rng)
scogliera(rng)
pontili(rng)
group('09  •  Port and station')
crescent()
stazione()
banchina(rng)
porto(rng)
group('10  •  Vietri')
vietri(rng)
viadotti()
fianco_del_monte(rng)
group('11  •  On the water')
vita_sul_mare(rng)
finish()
print('Case del centro',quante,'  lampade',sum(o.type == 'LIGHT' for o in sc.objects),'  oggetti',len(sc.objects))

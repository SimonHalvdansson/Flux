"""Olsztyn. The two railway viaducts over the wooded valley of the Łyna, with the castle of the chapter behind them.

The camera looks south-south-east, at about 165 degrees, up the valley. The little river flows south to north, so it comes
towards the viewer. The railway crosses the valley nearly at right angles; its western end, on the right, lies a little farther
away. By bearing the order behind it is, from left to right: planetarium 122, town hall 125, High Gate 145, St James's 151 and the
castle 163 degrees, practically in line with the viaducts. The panorama on the left is squeezed together, its order is kept.
The castle shows its north-western side with the round tower at the western corner, St James's its long north side with the tower
at the western end, on the right. The evening sun stands on the right.

Moved: the amphitheatre lies beyond the castle and is drawn below the viaducts, on the left bank in the picture. The lake on the
right stands for the lakes south of the town and is far nearer than any of them. The mill, the weir, the footbridges, the boat
hire, the allotments and the livery of the train are made up.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 13., 190., 4.8
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,480.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from civic import archivolt, lathe, polygon, rings, saloon, strollers
from hillside import TreeSpan, color, foliage

OŚ = .17                        # the railway against the picture plane
GÓRNA, DOLNA = -.22, -.74       # the river above and below the weir, the meadows by the viaducts are at 0
TOR = 4.76                      # the walkways of the viaducts, 21.5 m above the river at .235 to the metre
los = Random(1353)

for name,tone,shade in (
        ('Tynk kremowy','f3e2bd','d6bd90'), ('Tynk ochra','e9c07a','c99a55'), ('Tynk róż','e3a98f','c1856e'), ('Tynk zielony','bccaa2','92a57c'),
        ('Tynk błękitny','b9ccd2','8ea6b0'), ('Tynk biały','f7f0e2','dcd1bd'), ('Tynk łososiowy','ecc09a','cc9670'), ('Tynk blend','ead8bd','cbb08f'),
        ('Głaz','98928a','6b6660'), ('Bruk','978d83','726960'), ('Płyty','c9beac','a69a87'), ('Żwir','d2c09d','ae9876'), ('Tłuczeń','8b837b','655e58'),
        ('Grządka','6d5138','4c3828'), ('Beton','bdb6a8','968f82'), ('Piasek','dcc89f','bda67a')):
    surface(name,tone,.8,texture=(shade,(2.2,2.4,2.9),.014))
city_bond(surface('Granit','aaa39a',.75,texture=('7f7870',(3.3,3.5,4.2),.018)),True)
city_bond(surface('Granit jasny','c8c0b2',.75,texture=('a29a8c',(3.3,3.5,4.2),.012)),True)
for name,tone,shade in (('Dachówka','cb5a38','98402a'), ('Dachówka ciemna','a84c33','783424'), ('Dachówka jasna','d9774d','ae5533'), ('Dachówka stara','ab6750','794838')):
    city_pantiles(name,tone,shade,rib=.12,course=.075)
for name,tone,shade in (('Dachówka zamku','c4583a','8f3d29'), ('Dachówka kościoła','b9573e','87402d')):
    city_pantiles(name,tone,shade,rib=.09,course=.06)
surface('Patyna','79ab93',.5,.25,('4d8170',(3.1,3.3,1.4),.012))
surface('Złoto','f2c05c',.3,.7)
surface('Żelazo','30363a',.45,.35)
surface('Żeliwo','3d4a47',.5,.3)
surface('Stal','93a0a4',.5,.3,('67757b',(2.2,2.2,2.2),.006))
surface('Szyna','8d7f76',.4,.5)
surface('Drewno','8a5d3d',.65,texture=('5a3925',(4.,4.,.6),.012))
surface('Drewno jasne','b98a58',.7,texture=('835c37',(3.,3.,.7),.012))
surface('Drewno mokre','4f3b2c',.45,texture=('30231a',(4.,4.,.6),.012))
surface('Podkład','5b4a3e',.8)
surface('Biała woda','f4f9f8',.5,texture=('dfeceb',(5.,5.,5.),.02))
surface('Woda w spadku','8fb7ab',.2)
surface('Latarnia','ffe0a6',.3,glow=5.4)


def gładko(t):
    t = np.clip(t,0.,1.)
    return t*t*(3-2*t)


def cegła(name, tone, shade, *, row=.085, width=.24, joint='e4c8a8', share=.45):
    """Brickwork with uneven firing and pale joints that turn round the corners."""
    g = bd._Graph(surface(name,tone,.82,texture=(shade,(1.2,1.4,1.8),.012)))
    split = g.node('SeparateXYZ',g.nt.nodes['Texture Coordinate'].outputs['Object']).outputs
    brick = g.node('TexBrick',g.node('CombineXYZ',g.math('ADD',split[0],split[1]),split[2]).outputs[0])
    brick.squash, brick.squash_frequency = .5, 2
    for socket,v in (('Scale',1.),('Brick Width',width),('Row Height',row),('Mortar Size',.075*row),('Mortar Smooth',.6),
                     ('Bias',-.25),('Color1',color('ffffff')),('Color2',color('b39388'))):
        brick.inputs[socket].default_value = v
    base = g.bs.inputs['Base Color']
    fired = g.blend(.8,base.links[0].from_socket,brick.outputs['Color'],'MULTIPLY')
    g.set(base,g.blend(g.math('MULTIPLY',brick.outputs['Fac'],share),fired,color(joint)))


for name,tone,shade,row in (('Cegła mostu','bb6e53','914e3b',.1), ('Cegła mostu ciemna','8a4b3a','68392c',.1), ('Cegła mostu jasna','cc8866','a7694c',.1),
                            ('Cegła','c97852','a35a3d',.085), ('Cegła jasna','dc9b6c','bb7a50',.085), ('Cegła ciemna','94503a','733c2c',.085),
                            ('Cegła zamku','c06a49','984a34',.07), ('Cegła kościoła','b9664a','904836',.07), ('Cegła młyna','b67055','8d513e',.09)):
    cegła(name,tone,shade,row=row,width=2.8*row)


def trawnik(name, tone, shade, sucha, haze=None):
    """Grass: tufts, and larger patches where it stands drier."""
    g = bd._Graph(surface(name,tone,.9,texture=(shade,(2.4,2.6,3.),.02)))
    base = g.bs.inputs['Base Color']
    plama = g.node('MapRange',g.noise(.33,4.),.42,.7,0.,.75).outputs[0]
    g.set(base,g.blend(plama,base.links[0].from_socket,color(sucha)))
    if haze:
        bd._fade(material(name),haze,.1)


MGŁA = 6.,0.,60.,.34           # the air over everything behind the railway
trawnik('Trawa','7f9a48','577437','a9a75c')
trawnik('Trawa dalsza','7f9a48','577437','96a052',MGŁA)
bd._fade(surface('Żwir dalszy','d2c09d',.8,texture=('ae9876',(2.2,2.4,2.9),.014)),MGŁA,.1)
dachy = ('Dachówka','Dachówka ciemna','Dachówka jasna','Dachówka','Dachówka stara')
tynki = ('Tynk kremowy','Tynk ochra','Tynk róż','Tynk zielony','Tynk błękitny','Tynk biały','Tynk łososiowy')
szyby = ('cool','smoke','honey','cool','curtain','cool','amber','smoke','cool','honey')
lato = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']


class Działka(city_parts):
    """Local axes inside a shared mesh: u along the front, v away from the viewer, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at_, self.turn = into, (x,d,z), turn+(into.turn if isinstance(into,Działka) else 0.)
        self.c, self.s, self.k = cos(turn)*scale, sin(turn)*scale, scale

    def local(self, u, v, w=0.):
        x, d, z = self.at_
        return x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w

    def point(self, u, v, w=0.):
        p = self.local(u,v,w)
        return self.into.point(*p) if isinstance(self.into,Działka) else p

    def add(self, vs, fs, m):
        self.into.add([self.local(*v) for v in vs],fs,m)


class Linia:
    """A smooth line through (x, d) points. at(s, o) lies s metres along it and o metres to its left."""
    def __init__(self, points, step=.5):
        way = np.array(bd._walk(points,step))
        self.p, self.t = way[:,:2], way[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])

    def at(self, s, o=0.):
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def rzut(self, x, d):
        """The signed distance from the line, positive on its left, and the station of the nearest point."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        off, way = [], []
        for part in np.array_split(q,max(1,len(q)//3000)):
            r = part[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            away = r-t[:,:,None]*b
            far = np.hypot(away[:,:,0],away[:,:,1])
            k, i = far.argmin(1), np.arange(len(part))
            off.append(far[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
            way.append(self.s[k]+t[i,k]*(self.s[k+1]-self.s[k]))
        off, way = np.concatenate(off), np.concatenate(way)
        return (float(off[0]),float(way[0])) if np.ndim(x) == 0 else (off.reshape(np.shape(x)),way.reshape(np.shape(x)))

    def przy(self, d):
        """The station where a line that runs along the valley passes the depth d."""
        n = int(np.argmin(np.abs(self.p[:,1]-d)))
        return float(self.s[n])


# --- The lie of the land --------------------------------------------------------------------------------------------------

# Seen by the river, that is on its way towards the viewer. Its left, positive bank is on the right in the picture.
nurt = Linia([(9.2,62.),(9.2,52.),(9.9,44.),(9.6,36.),(8.7,29.),(7.2,22.6),(3.9,17.4),(.4,13.6),(-1.,9.),(-.78,4.53),(0.,0.),(.2,-4.),(-.8,-9.),(-2.6,-13.5),
              (-4.1,-17.2),(-4.3,-20.4),(-3.1,-24.),(-.9,-29.),(1.,-35.),(1.9,-41.),(1.9,-48.),(.8,-55.),(-.6,-62.),(-1.3,-70.),(-1.3,-90.)])
JAZ = nurt.przy(-23.2)
miasto = bd.City('Olsztyn',1353,near=26.,far=96.,top=.4125,level=1.1,turn=.27,shrink=.42,cell=(8.4,7.2),storey=.5,pitch=.4,haze=(.05,.42),paint=62.,start=20.)
lens = miasto.lens
ZAMEK = -.2,24.4                # the middle of the castle
WIDOWNIA = -4.9,-35.4           # the stage of the amphitheatre
ZABAWA = 10.4,-17.              # the playground
NASYP, ROZSTAW = 11.4, 4.6      # where the embankment begins, and from track to track
BRZEG = 53.                     # the near shore of the lake


def kraj(d):
    """The level of the town, which falls away from the viewer beyond the first rows."""
    return np.interp(d,_d,_z)


_d = np.linspace(-90.,120.,421)
_z = np.array([miasto.base(q) for q in _d])


def koryto(d):
    """The level of the river above the weir. Its valley is deep by the viaducts and ends flat at the lake."""
    return kraj(d)-np.interp(d,(18.,40.),(1.1-GÓRNA,.24))


def pół(s):
    """Half the width of the river."""
    return np.interp(s-JAZ,(-72.,-55.,-40.,-29.,-22.,-14.,-5.,0.,3.,8.,20.,32.,45.,70.),(1.2,1.,1.3,1.4,1.4,1.7,2.1,2.1,2.2,1.8,1.75,2.,2.3,2.5))


def lustro(x, d, s):
    """The water level at a point of the river."""
    return np.where(np.asarray(s) < JAZ,koryto(d),DOLNA)


def oś(x, d):
    """From the scene to the axes of the railway, u along the front viaduct and v away from the viewer."""
    return x*cos(OŚ)+d*sin(OŚ), d*cos(OŚ)-x*sin(OŚ)


def rzędy(x, d):
    """Polar place on the slope of the amphitheatre: radius, and 1 inside its fan."""
    r, a = np.hypot(x-WIDOWNIA[0],d-WIDOWNIA[1]), np.arctan2(d-WIDOWNIA[1],x-WIDOWNIA[0])%tau
    return r, gładko((a-1.55)/.3)*gładko((3.75-a)/.3)*gładko((6.4-r)/1.1)


def rzeźba(x, d):
    """The height of the ground."""
    x, d = np.broadcast_arrays(np.asarray(x,float),np.asarray(d,float))
    o, s = nurt.rzut(x,d)
    z = -.42*(1-gładko((d+27.)/8.))
    z = z+3.5*gładko((np.interp(d,(-95.,-62.,-46.,-34.,-25.,-20.,-12.,-4.,6.),(-7.6,-7.2,-7.4,-7.2,-8.6,-8.7,-7.6,-6.8,-7.))-x)/7.6)
    z = z+np.interp(d,(-60.,-30.,-12.,0.),(1.,1.2,1.7,2.4))*gładko((x-np.interp(d,(-70.,-12.,0.),(6.6,6.4,6.8)))/9.5)
    r, w = rzędy(x,d)
    z = z*(1-w)+(-.36+.405*np.clip(r-1.5,0.,3.4))*w
    w = gładko((3.3-np.hypot(x-ZABAWA[0],d-ZABAWA[1]))/1.1)
    z = z*(1-w)+1.12*w
    # Behind the railway the ground rises from the river to the town, and to the castle on its mound.
    tył = kraj(d)-.05-(kraj(d)-koryto(d)-.22)*(1-gładko((np.abs(o)-2.2)/5.))
    w = gładko((1.22-np.hypot((x-ZAMEK[0])/6.7,(d-ZAMEK[1])/5.9))/.5)
    tył = tył*(1-w)+1.35*w
    z = z+(tył-z)*gładko((d-7.)/6.)
    u, v = oś(x,d)
    wał = 4.62-np.hypot(np.maximum(0.,NASYP-np.abs(u)),np.maximum(0.,np.maximum(-1.2-v,v-ROZSTAW-1.2)))/.94
    z = np.maximum(z,wał)+np.maximum(.4-np.abs(z-wał),0.)**2/1.6
    e, brzeg = np.abs(o)-pół(s), np.where(s < JAZ,koryto(d),0.)
    brzeg = np.where(s < JAZ,brzeg,GÓRNA+(DOLNA-GÓRNA)*gładko((s-JAZ)/1.1))-.05
    t = gładko(e/1.1)
    return np.where(e > 0.,brzeg*(1-t)+z*t,brzeg+np.maximum(.9*e,-.8))


def ląd(x, d):
    """Where the blocks of the town may stand: left of the castle and behind it."""
    if hypot((x-ZAMEK[0])/7.4,(d-ZAMEK[1])/6.6) < 1. or d < 18.5:
        return False
    return x < (-5.6 if d < 31. else 3.4)


def oczka(*parts):
    q = np.unique(np.round(np.concatenate([np.arange(*p) for p in parts]),3))
    return q[np.concatenate([[True],np.diff(q) > .15])]


XS = oczka((-42.,-10.4,.8),(-10.4,10.4,.36),(10.4,42.1,.8))
DS = oczka((-68.,8.,.44),(8.,30.,.7),(30.,BRZEG+.8,1.3))
WYS = rzeźba(*np.meshgrid(XS,DS,indexing='ij'))


def grunt(x, d):
    """The height of the ground as it is drawn, between the corners of the grid."""
    i, j = np.clip(np.searchsorted(XS,x)-1,0,len(XS)-2), np.clip(np.searchsorted(DS,d)-1,0,len(DS)-2)
    a, b = (x-XS[i])/(XS[i+1]-XS[i]), (d-DS[j])/(DS[j+1]-DS[j])
    z = (WYS[i,j]*(1-a)+WYS[i+1,j]*a)*(1-b)+(WYS[i,j+1]*(1-a)+WYS[i+1,j+1]*a)*b
    return float(z) if np.ndim(x) == 0 else z


def siatka(name, xs, ds, keep, z, m):
    """The cells of a grid that are kept, as one smooth sheet."""
    n = len(ds)
    i, j = np.nonzero(keep)
    quad = np.stack([i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1],1)
    used, back_ = np.unique(quad,return_inverse=True)
    vs = [xyz(float(xs[k//n]),float(ds[k%n]),float(z[k//n,k%n])) for k in used]
    return mesh(name,vs,back_.reshape(-1,4).tolist(),m,True)


group('09  •  Dolina Łyny')
x, d = np.meshgrid((XS[1:]+XS[:-1])/2,(DS[1:]+DS[:-1])/2,indexing='ij')
w_mieście = np.array([[all(ląd(a+i,b+j) for i in (-2.6,0.,2.6) for j in (-2.6,0.,2.6)) and b > 12. for b in d[0]] for a in x[:,0]])
widać = (np.abs(x) < np.array([lens.reach(q)+4.6 for q in d[0]])) & ~w_mieście
siatka('Continuous park',XS,DS,widać & (d < 7.6),WYS,'Trawa')
siatka('Sedge meadow',XS,DS,widać & (d >= 7.6),WYS,'Trawa dalsza')


# --- The river ------------------------------------------------------------------------------------------------------------

def fala(x, d):
    t = .6*np.sin(.52*d+.7*x)+.5*np.sin(.7*x-.35*d)
    return .012*np.sin(.9*x+2.1*d+t)+.008*np.cos(1.7*x-3.1*d+.7*t)+.004*np.sin(5.2*d+1.6*x+t)


def rzeka():
    """Two sheets, above and below the weir. Sand shows near the banks, white water below the weir."""
    g = bd._Graph(material('Fjord'))
    g.nt.nodes['Bump'].inputs['Distance'].default_value = .022
    g.bs.inputs['Roughness'].default_value = .1
    base = g.bs.inputs['Base Color']
    toń = base.links[0].from_socket
    toń.node.color_ramp.elements[0].color, toń.node.color_ramp.elements[1].color = color('24504c'), color('6d9a86')
    g.set(base,g.blend(g.node('Attribute',attribute_name='Płycizna').outputs['Fac'],toń,color('9c9468')))
    out = g.nt.nodes['Material Output'].inputs['Surface']
    smugi = g.node('MapRange',g.noise(1.,2.6,(5.2,4.4,1.)),.3,.52,0.,1.).outputs[0]
    share = g.node('Attribute',attribute_name='Piana').outputs['Fac']
    white = g.math('MULTIPLY',share,g.math('ADD',smugi,g.node('MapRange',share,.75,.95,0.,1.).outputs[0],clamp=True),clamp=True)
    g.set(out,g.node('MixShader',white,out.links[0].from_socket,g.node('BsdfDiffuse',color('f3f8f7')).outputs[0]).outputs[0])
    for name,s0,s1 in (('Łyna powyżej jazu',nurt.przy(BRZEG+1.4),JAZ),('Łyna poniżej jazu',JAZ+.5,nurt.przy(DS[0]+.1))):
        ss, k = np.linspace(s0,s1,round((s1-s0)/.3)), np.linspace(-1.,1.,19)
        O = k[None,:]*(pół(ss)+.42)[:,None]
        P = np.array([[nurt.at(float(s),float(o))[:2] for o in row] for s,row in zip(ss,O)])
        X, D, S_ = P[...,0], P[...,1], np.broadcast_to(ss[:,None],O.shape)
        w_głąb, spad_ = pół(S_)-np.abs(O), S_-JAZ
        płytko = .75*gładko(1.-w_głąb/.6)
        piana = np.where(spad_ > .4,np.exp(-(np.maximum(0.,spad_-1.4)/2.1)**1.3),0.)*(.55+.45*np.clip(1.5+np.sin(4.6*O+1.3*np.sin(1.2*spad_))-.3*np.maximum(0.,spad_-1.),0.,1.))
        n = len(k)
        ob = mesh(name,[xyz(*q) for q in zip(X.ravel().tolist(),D.ravel().tolist(),(lustro(X,D,S_-.4)+fala(X,D)).ravel().tolist())],
                  [(i*n+j,i*n+n+j,i*n+n+j+1,i*n+j+1) for i in range(len(ss)-1) for j in range(n-1)],'Fjord',True)
        for label,values in (('Piana',piana),('Płycizna',płytko)):
            ob.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',values.astype(np.float32).ravel())


rzeka()


def na_wodzie(x, d):
    """The surface of the water where a boat or a bird sits."""
    return float(lustro(x,d,nurt.rzut(x,d)[1]))+float(fala(x,d))


def nad(s, o, z=0.):
    """A point s metres below the weir and o metres right of the middle of the river, as the picture shows it."""
    x, d, _ = nurt.at(JAZ+s,o)
    return x, d, z


# --- Small parts that return everywhere -----------------------------------------------------------------------------------

def ostry(w, h, n=4):
    """The outline of a lancet from its sill: two corners, then the head from right to left."""
    s = h-.866*w
    bok = [(w*cos(i*pi/3/n)-w/2,s+w*sin(i*pi/3/n)) for i in range(n+1)]
    return [(-w/2,0.),(w/2,0.),*bok,*((-u,z) for u,z in bok[-2::-1])]


def okrągły(w, h, n=8, flach=1.):
    """The same with a round head, or a segmental one if flach is below 1."""
    r = w/2*flach
    return [(-w/2,0.),(w/2,0.),*((w/2*cos(pi*i/n),h-r+r*sin(pi*i/n)) for i in range(n+1))]


def pole(f, u, y, z, obrys, m):
    f.face([(u+a,y,z+b) for a,b in obrys],m)


def okno(f, u, y, z, w, h, rama='Tynk biały', fein=1, szyba=None, łuk=False):
    """A window on the wall v = y. fein = 2 adds the sill and the bars, łuk gives it a segmental head."""
    k = .034
    kształt = (lambda w,h: okrągły(w,h,6,.4)) if łuk else (lambda w,h: [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)])
    pole(f,u,y-.012,z-k,kształt(w+2*k,h+2*k),rama)
    pole(f,u,y-.022,z,kształt(w,h),szyba or los.choice(szyby))
    if fein > 1:
        f.block(u,y-.04,z-.055,w+.14,.08,.04,rama)
        f.block(u+.03*w,y-.028,z+h/2,.024,.014,h,rama)
        f.block(u,y-.026,z+.62*h,w,.012,.024,rama)


def arkada(f, y, u0, u1, z0, z1, n, w, h, m, gł=.08, dół=0., tło=None, szyba=None, kształt=ostry, słupki=0):
    """A layer of masonry with n recesses, in front of the plane y+gł. tło is the finish at their back."""
    t = (u1-u0)/n
    osie = [u0+(i+.5)*t for i in range(n)]
    g = [u0,*(o+s*w/2 for o in osie for s in (-1,1)),u1]
    for a,b in zip(g[::2],g[1::2]):
        f.block((a+b)/2,y+gł/2,(z0+z1)/2,b-a,gł,z1-z0,m)
    łuk = kształt(w,h)[:1:-1]
    for i,o in enumerate(osie):
        if dół:
            f.block(o,y+gł/2,z0+dół/2,w,gł,dół,m)
        polygon(f,[(o+w/2,z1),(o-w/2,z1),*((o+u,z0+dół+z) for u,z in łuk)],y,gł,m)
        if tło:
            pole(f,o,y+gł-.006,z0+dół,kształt(w,h),tło)
        if szyba:
            k = .1*w if tło else 0.
            pole(f,o,y+gł-.014,z0+dół+k,kształt(w-2*k,h-2*k),szyba if isinstance(szyba,str) else szyba[i%len(szyba)])
            for j in range(słupki):
                f.block(o+((j+1.06)/(słupki+1)-.5)*w,y+gł-.03,z0+dół+.43*h,.05*w+.012,.03,.86*h,'Tynk blend')
    return osie


def blanki(q, u0, u1, y, z, gr, m, w=.2, h=.2):
    """Battlements along a wall top."""
    n = max(1,round((u1-u0)/(1.9*w)))
    for i in range(n+1):
        u = u0+w/2+(u1-u0-w)*i/n
        q.block(u,y,z+h/2,w,gr,h,m)
        q.block(u,y,z+h+.015,w+.04,gr+.05,.04,'Dachówka ciemna')


def zęby(q, w, z, rise, n, y, gr, m, okap='Cegła jasna', over=.06, u0=0., sterczyny=False, wnęki=0, tynk='Tynk blend'):
    """A crow-stepped gable on a wall of width w. sterczyny sets a pinnacle on every step, wnęki puts lancets between them."""
    a, s = w/2, w/2/n
    bok = [(a-s*k,z+rise*(k+t)/n+(over if t else over*(k > 0))) for k in range(n) for t in (0,1)]
    polygon(q,[(u0+u,h) for u,h in ((-a,z),*bok,*((-u,h) for u,h in bok[:0:-1]))],y,gr,m)
    for k in range(n):
        top = z+rise*(k+1)/n+over
        for t in (-1,1) if k < n-1 else (0,):
            u = u0+t*(a-s*(k+.5))
            q.block(u,y+gr/2,top+.018,(s if t else 2*s)+.04,gr+.06,.045,okap)
            if sterczyny:
                r = min(.3*s,.09)
                q.block(u,y+gr/2,top+.04+1.5*r,2*r,2*r,3.2*r,m)
                lathe(q,u,y+gr/2,[(top+4.2*r,1.7*r),(top+7.4*r,.02)],'Dachówka ciemna',4,pi/4)
            if wnęki:
                h = rise*(k+1)/n*(.86 if t else .8)
                b = min(.5*s if t else s,.16)
                if h > 1.6*b:
                    pole(q,u,y-.012,z+.03,ostry(b+.05,h+.03),'Cegła ciemna')
                    pole(q,u,y-.02,z+.05,ostry(b,h),tynk)


def spad(q, w, l, h, rise, m, wall=None, okap=.07, wzdłuż=False, listwa='Drewno'):
    """A saddle roof over a body of w x l whose eaves are at h. The ridge runs away from the front, or along it."""
    r = Działka(q,0.,0.,0.,pi/2) if wzdłuż else q
    if wzdłuż:
        w, l = l, w
    a, b, k = w/2, l/2, 2*rise/w
    A, e = a+okap, h-k*okap
    for t in (-1,1):
        r.face([(t*A,t*-b,e),(t*A,t*b,e),(0,t*b,h+rise),(0,t*-b,h+rise)],m)
        if wall:
            r.face([(t*-a,t*b,h),(t*a,t*b,h),(0,t*b,h+rise)][::-t],wall)
        r.block(t*A,0,e+.01,.05,l,.05,listwa)
    r.block(0,0,h+rise+.01,.1,l,.06,m)


def lukarna(q, u, v, z, w, f, d, k, dach, wall='Drewno', szyba='reveal'):
    """A gabled dormer whose front stands at v, on a slope of pitch k."""
    back_, crest = v+f/k, f+.5*w
    far = v+crest/k
    q.face([(u-w/2,v,z),(u+w/2,v,z),(u+w/2,v,z+f),(u,v,z+crest),(u-w/2,v,z+f)],wall)
    q.face([(u-.3*w,v-.012,z+.03),(u+.3*w,v-.012,z+.03),(u+.3*w,v-.012,z+.9*f),(u-.3*w,v-.012,z+.9*f)],szyba)
    q.face([(u+w/2,v,z),(u+w/2,back_,z+f),(u+w/2,v,z+f)],wall)
    q.face([(u-w/2,v,z+f),(u-w/2,back_,z+f),(u-w/2,v,z)],wall)
    e, o = w/2+.04, z+f-.035
    q.face([(u+e,v-.05,o),(u+e,back_,o),(u,far,z+crest+.02),(u,v-.05,z+crest+.02)],dach)
    q.face([(u,v-.05,z+crest+.02),(u,far,z+crest+.02),(u-e,back_,o),(u-e,v-.05,o)],dach)


def komin(q, u, v, z0, z1, m='Cegła ciemna'):
    q.block(u,v,(z0+z1)/2,.17,.22,z1-z0,m)
    q.block(u,v,z1,.23,.28,.05,'Tynk blend')
    for s in (-1,1):
        q.vertical(u,v+.06*s,z1+.02,z1+.12,.035,'Dachówka',.03,6)


# --- The viaducts ---------------------------------------------------------------------------------------------------------

group('10  •  Wiadukty kolejowe')
R, PRZĘSŁO, FILAR = 2.2, 5.65, 1.25                 # radius of the arches, from axis to axis, width of a pier
WEZGŁOWIE, KORONA, PÓŁ = 2.2, TOR-.1, .95           # springing, top of the brickwork, half the depth
KONIEC = 11.5                                       # the ends of the abutments


def tor(p, v0):
    """The axes of one viaduct: u to the right, v away from its middle."""
    return Działka(p,-v0*sin(OŚ),v0*cos(OŚ),0.,OŚ)


def wiadukt(p, v0):
    q, m = tor(p,v0), 'Cegła mostu'
    łuki = [(c-R*cos(pi*i/28),WEZGŁOWIE+R*sin(pi*i/28)) for c in (-PRZĘSŁO,0.,PRZĘSŁO) for i in range(29)]
    polygon(q,[(KONIEC,KORONA),(-KONIEC,KORONA),(-KONIEC,WEZGŁOWIE),*łuki,(KONIEC,WEZGŁOWIE)],-PÓŁ,2*PÓŁ,m)
    przyczółek = KONIEC-PRZĘSŁO-R
    for u,w in ((-KONIEC+przyczółek/2,przyczółek),(-PRZĘSŁO/2,FILAR),(PRZĘSŁO/2,FILAR),(KONIEC-przyczółek/2,przyczółek)):
        q.block(u,0,WEZGŁOWIE/2-.65,w,2*PÓŁ,WEZGŁOWIE+1.3,m)
        def krąg(z, k):
            a, b = w/2+k, PÓŁ+k
            return [(u-a,-b,z),(u+a,-b,z),(u+a,b,z),(u-a,b,z)]
        rings(q,[krąg(-1.3,.14),krąg(.36,.12),krąg(.47,.012)],'Granit')
        rings(q,[krąg(WEZGŁOWIE-.14,.07),krąg(WEZGŁOWIE-.02,.07)],'Granit jasny')
    for s in (-1,1):
        f = Działka(q,0,0,0,0. if s < 0 else pi)
        for u,w in ((-PRZĘSŁO/2,.42),(PRZĘSŁO/2,.42),(-KONIEC+.5,.9),(KONIEC-.5,.9),(-8.4,.5),(8.4,.5)):
            f.block(u,-PÓŁ-.045,(.47+4.4)/2,w,.13,4.4-.47,m)
            f.block(u,-PÓŁ-.06,4.3,w+.1,.16,.1,'Cegła mostu jasna')
        for c in (-PRZĘSŁO,0.,PRZĘSŁO):
            # Two rings of headers round every arch.
            archivolt(f,c,-PÓŁ-.05,WEZGŁOWIE,R+.004,R+.004,.3,.06,'Cegła mostu ciemna',28)
            archivolt(f,c,-PÓŁ-.085,WEZGŁOWIE,R+.3,R+.3,.08,.1,'Cegła mostu jasna',28)
        for u in (-9.95,9.95):
            pole(f,u,-PÓŁ-.012,.6,okrągły(1.5,3.2,12),'Cegła mostu ciemna')
            archivolt(f,u,-PÓŁ-.05,3.05,.75,.75,.14,.06,'Cegła mostu jasna',14)
        f.block(0,-PÓŁ-.035,4.45,2*KONIEC,.11,.08,'Cegła mostu jasna')
        n = round(2*KONIEC/.27)
        for i in range(n):
            f.block(-KONIEC+(i+.5)*2*KONIEC/n,-PÓŁ-.07,KORONA-.085,.13,.16,.17,m)
        # Granite slabs carry the walkways. Between cast-iron posts run three plain bars.
        y = -PÓŁ-.15
        n = round(2*KONIEC/.82)
        for i in range(n+1):
            lathe(f,-KONIEC+.1+(2*KONIEC-.2)*i/n,y,[(TOR,.06),(TOR+.05,.055),(TOR+.07,.03),(TOR+.3,.024),(TOR+.32,.046),(TOR+.36,.046),(TOR+.42,.012)],'Żeliwo',6)
        for z,r in ((.1,.013),(.2,.013),(.31,.02)):
            f.tube((-KONIEC+.1,y,TOR+z),(KONIEC-.1,y,TOR+z),r,'Żeliwo',n=4)
    q.block(0,0,TOR-.05,2*KONIEC,2*PÓŁ+.5,.1,'Granit jasny')


def torowisko(v0):
    """Ballast, sleepers and rails, on the viaduct and on over the embankments."""
    q = tor(None,v0)
    rows = (-.62,TOR-.17),(-.46,TOR+.07),(.46,TOR+.07),(.62,TOR-.17)
    grid_mesh('Gravel',96,3,lambda i,j: xyz(*q.local(-38.+76.*i/96,*rows[j])),'Tłuczeń')
    p = city_parts()
    q = tor(p,v0)
    for i in range(round(56./.24)):
        q.block(-28.+.24*i,0,TOR+.085,.09,.62,.04,'Podkład')
    for s in (-.17,.17):
        q.block(0,s,TOR+.125,76.,.034,.05,'Szyna')
    p.draw('Tory',0,0,0)


def sieć(p, v0, bok):
    """Masts and wires of the electrified line."""
    q = tor(p,v0)
    for u in (-25.,-14.,-PRZĘSŁO/2,8.4,19.6,30.):
        q.vertical(u,bok*.82,TOR-.1,TOR+1.75,.04,'Stal',.028,6)
        q.tube((u,bok*.82,TOR+1.6),(u,-.05*bok,TOR+1.48),.018,'Stal',n=4)
        q.tube((u,bok*.82,TOR+1.3),(u,.1*bok,TOR+1.48),.012,'Stal',n=4)
    for z in (1.34,1.56):
        q.tube((-38.,0,TOR+z),(38.,0,TOR+z),.008,'Żelazo',n=3)


def pociąg(p, v0, u0, n=3):
    """A regional train in an invented livery: white over blue, with yellow doors."""
    q, L, w, z0 = tor(p,v0), 4.5, .37, TOR+.16
    przekrój = [(-w,.13),(w,.13),(w+.02,.42),(w,.76),(.7*w,.92),(.3*w,.97),(-.3*w,.97),(-.7*w,.92),(-w,.76),(-w-.02,.42)]
    for i in range(n):
        u = u0+(i-(n-1)/2)*(L+.08)
        def spant(e, k, h):
            return [(e,k*a,z0+.13+(b-.13)*h) for a,b in przekrój]
        nos = [(0.,.8,.62),(.1,.93,.84),(.42,1.,1.)]
        lewy = nos if i == 0 else [(0.,1.,1.)]
        prawy = nos[::-1] if i == n-1 else [(0.,1.,1.)]
        rings(q,[spant(u-L/2+a,k,h) for a,k,h in lewy]+[spant(u+L/2-a,k,h) for a,k,h in prawy],'Lakier biały')
        for s in (-1,1):
            f = Działka(q,u,0,0,0. if s < 0 else pi)
            y = -w-.026
            a, b = -L/2+(.62 if (i == 0) == (s < 0) and i in (0,n-1) and n > 1 else .1), L/2-(.62 if (i == n-1) == (s < 0) and i in (0,n-1) and n > 1 else .1)
            f.face([(a,y+.002,z0+.17),(b,y+.002,z0+.17),(b,y-.006,z0+.34),(a,y-.006,z0+.34)],'Lakier błękit')
            f.face([(a,y-.008,z0+.36),(b,y-.008,z0+.36),(b,y-.009,z0+.4),(a,y-.009,z0+.4)],'Lakier żółty')
            f.face([(a,y-.012,z0+.46),(b,y-.012,z0+.46),(b,y-.002,z0+.72),(a,y-.002,z0+.72)],'smoke')
            for k in range(9):
                c = a+.16+(b-a-.32)*(k+.5)/9
                if k in (2,6):
                    f.face([(c-.17,y-.02,z0+.15),(c+.17,y-.02,z0+.15),(c+.17,y-.014,z0+.76),(c-.17,y-.014,z0+.76)],'Lakier żółty')
                    f.face([(c-.11,y-.028,z0+.44),(c+.11,y-.028,z0+.44),(c+.11,y-.022,z0+.7),(c-.11,y-.022,z0+.7)],'cool')
                else:
                    f.face([(c-.17,y-.018,z0+.49),(c+.17,y-.018,z0+.49),(c+.17,y-.012,z0+.69),(c-.17,y-.012,z0+.69)],('honey','cool','amber','cool')[(k+i)%4])
        for e in (-.31*L,.31*L):
            q.block(u+e,0,z0+.07,.7,.5,.14,'Żelazo')
        if i < n-1:
            q.block(u+L/2+.04,0,z0+.5,.12,.56,.66,'Żelazo')
        q.block(u+.2,0,z0+.99,1.3,.42,.07,'Stal')
    for s in (-1,1):
        e = u0+s*(n*(L+.08)/2-.04)
        q.face([(e-s*.012,-s*.22,z0+.44),(e-s*.012,s*.22,z0+.44),(e-s*.075,s*.23,z0+.68),(e-s*.075,-s*.23,z0+.68)],'smoke')
        for t in (-.2,.2):
            lathe(Działka(q,e,t,z0+.3),0,0,[(-.03,.035),(.03,.035)],'Latarnia',6)
    for a,c in (((0,1.),(.2,1.2)),((.2,1.2),(0.,TOR+1.33-z0))):
        q.tube((u0+a[0],0,z0+a[1]),(u0+c[0],0,z0+c[1]),.014,'Żelazo',n=4)
    q.tube((u0,-.2,TOR+1.325),(u0,.2,TOR+1.325),.014,'Żelazo',n=4)


for name,tone in (('Lakier biały','f3f0e8'),('Lakier błękit','2f62a6'),('Lakier żółty','f3bf35'),('Lakier czerwień','c43f31')):
    surface(name,tone,.35)
for v0 in (0.,ROZSTAW):
    p = city_parts()
    wiadukt(p,v0)
    p.draw('Wiadukt północny' if v0 == 0. else 'Wiadukt południowy',0,0,0)
    torowisko(v0)
p = city_parts()
sieć(p,0.,-1)
sieć(p,ROZSTAW,1)
p.draw('Sieć trakcyjna',0,0,0)
p = city_parts()
pociąg(p,ROZSTAW,-1.6)
p.draw('Pociąg',0,0,0)


# --- The weir and the mill ------------------------------------------------------------------------------------------------

group('11  •  Jaz i młyn')
SZER = -2.44, 1.28                                  # the weir, across the river
MŁYN = nurt.at(JAZ+1.75,3.56)[:2]
KU_RZECE = .42                                      # how far the mill turns its river front to the viewer


def jaz():
    """The weir. Green water bends over the crest, then it breaks up: opaque, modelled water."""
    lico = ((-.34,GÓRNA+.006),(-.05,GÓRNA+.012),(.1,GÓRNA-.04),(.22,GÓRNA-.17),(.36,-.52),(.5,DOLNA+.05),(.72,DOLNA+.12),(1.,DOLNA+.1),(1.35,DOLNA+.05),(1.8,DOLNA+.02))
    n = 54
    def vertex(i, j):
        o = SZER[0]+(SZER[1]-SZER[0])*i/n
        s, z = lico[j]
        smuga = sin(7.3*o)+.7*sin(13.1*o+1.7)+.5*sin(23.*o+.6)
        s += .035*smuga*min(1.,max(0.,(j-1)/3))*(1. if j < 6 else 2.2)
        z += (.018*smuga+.03*sin(9.*o+5.*s)*sin(17.*o-3.*s))*max(0.,min(1.,(j-2)/3))
        return xyz(*nad(s,o,z))
    grid_mesh('Jaz • przelew',n,2,vertex,'Woda w spadku')
    grid_mesh('Jaz • biała woda',n,len(lico)-3,lambda i,j: vertex(i,j+2),'Biała woda')
    p, r = city_parts(), Random(22)
    for i in range(170):
        # Flakes of foam drift away from the foot of the weir.
        t = r.random()**1.5
        s, o = 1.5+5.6*t, r.uniform(-1.,1.)*(2.-.25*t)-.3*(1-t)
        a, w = r.uniform(.2,.6)*(1-.5*t), r.uniform(.05,.15)*(1-.55*t)
        pts = [nad(s+e*a/2,o+f*w/2)[:2] for e,f in ((-1,-.7),(-.2,-1.1),(1,-.2),(.7,.6),(0,1.),(-.9,.5))]
        p.face([(x,d,DOLNA+float(fala(x,d))+.014) for x,d in pts],'Biała woda')
    p.draw('Jaz • piana',0,0,0)


def głaz(p, x, d, z, r, h, m='Głaz'):
    a0, rr = los.uniform(0,6.), [r*los.uniform(.75,1.2) for _ in range(7)]
    def ring(k, c):
        return [(x+k*q*cos(a0+tau*i/7),d+k*q*sin(a0+tau*i/7),z+c*los.uniform(.85,1.1)) for i,q in enumerate(rr)]
    rings(p,[ring(1.,-.2),ring(.94,.55*h),ring(.55,h)],m)


jaz()
p = city_parts()
for o0,o1,s0,s1,top in ((-2.86,-2.42,-1.1,1.9,.05),(1.26,1.52,-.9,3.1,.04)):
    # The cheek on the left bank, and the pier between the weir and the mill race.
    (a,b,_), (c,e,_) = nad(s0,(o0+o1)/2), nad(s1,(o0+o1)/2)
    q = Działka(p,(a+c)/2,(b+e)/2,0.,atan2(e-b,c-a))
    L = hypot(c-a,e-b)
    q.block(0,0,(top-1.5)/2,L,o1-o0,top+1.5,'Granit')
    q.block(0,0,top+.035,L+.08,o1-o0+.08,.07,'Granit jasny')
for i in range(46):
    s, side = los.uniform(.5,6.5), los.choice((-1,-1,-1,1))
    o = side*(float(pół(JAZ+s))+los.uniform(-.25,.2))
    if side < 0 or s > 5.4:
        x, d, _ = nad(s,o)
        głaz(p,x,d,DOLNA-.05,los.uniform(.14,.3),los.uniform(.14,.34),los.choice(('Głaz','Granit','Granit jasny')))
for s,o,r in ((1.15,-1.35,.2),(1.5,.35,.24),(1.9,-.5,.17),(2.6,-1.6,.22),(2.3,.9,.17)):
    głaz(p,*nad(s,o)[:2],DOLNA-.06,r,1.1*r,'Granit')
p.draw('Jaz • kamienie',0,0,0)


def koło(q, u, v, z, r, w):
    """An undershot wheel on an axle along u."""
    n = 24
    for s in (-1,1):
        k = u+s*w/2
        ring = [(k,v+r*cos(tau*i/n),z+r*sin(tau*i/n)) for i in range(n)]
        for rr,t in ((1.,.034),(.84,.026)):
            pts = [(k,v+rr*(b-v),z+rr*(c-z)) for _,b,c in ring]
            for a,b in zip(pts,pts[1:]+pts[:1]):
                q.tube(a,b,t,'Drewno',n=4)
        for i in range(8):
            a = tau*(i+.3)/8
            q.tube((k,v,z),(k,v+.86*r*cos(a),z+.86*r*sin(a)),.024,'Drewno',n=4)
        lathe(Działka(q,k,v,z),0,0,[(-.05,.07),(.05,.07)],'Żelazo',8)
    for i in range(20):
        a = tau*(i+.15)/20
        c, s, t = cos(a), sin(a), .03
        q.face([(u-w/2,v+.8*r*c,z+.8*r*s),(u+w/2,v+.8*r*c,z+.8*r*s),(u+w/2,v+1.05*r*c-t*s,z+1.05*r*s+t*c),(u-w/2,v+1.05*r*c-t*s,z+1.05*r*s+t*c)],'Drewno jasne')
        q.face([(u-w/2,v+.8*r*c+.02*s,z+.8*r*s-.02*c),(u-w/2,v+1.05*r*c-t*s+.02*s,z+1.05*r*s+t*c-.02*c),(u+w/2,v+1.05*r*c-t*s+.02*s,z+1.05*r*s+t*c-.02*c),(u+w/2,v+.8*r*c+.02*s,z+.8*r*s-.02*c)],'Drewno')
    q.tube((u-w/2-.12,v,z),(u+w/2+.3,v,z),.045,'Żelazo',n=6)


def młyn():
    """A brick water mill of three floors, with the wheel on the river side and an inn in its annexe."""
    b, m = city_parts(), 'Cegła młyna'
    w, l, h, rise = 2.5, 3.1, 2.15, 1.35
    b.block(0,0,h/2-.35,w,l,h+.7,m)
    b.block(0,0,-.42,w+.12,l+.12,1.5,'Granit')
    spad(b,w,l,h,rise,'Dachówka stara',m,okap=.13)
    for k,(a,c,n) in enumerate(((w,l,3),(l,w,4),(w,l,3),(l,w,4))):
        f = Działka(b,0,0,0,k*pi/2)
        y = -c/2
        for s in (-1,1):
            f.block(s*(a/2-.11),y-.02,(.33+h-.12)/2,.24,.07,h-.12-.33,m)
        for z in (.92,1.52):
            f.block(0,y-.02,z,a-.46,.06,.05,'Cegła jasna')
        f.block(0,y-.03,h-.08,a+.06,.1,.09,'Cegła jasna')
        for i in range(n):
            u = (i-(n-1)/2)*(a-.5)/n
            for j,z in enumerate((.46,1.05,1.64)):
                if (k,j) == (0,0) and i == 1:
                    continue
                if (k,j) == (3,0) and i in (1,2):
                    continue
                okno(f,u,y,z,.27,.36,'Tynk blend',2,łuk=True)
        if k == 0:
            pole(f,0,y-.02,.3,okrągły(.46,.62,6,.5),'Tynk blend')
            pole(f,0,y-.03,.3,okrągły(.38,.58,6,.5),'Drewno')
        if k in (0,2):
            # The gable: a hoist door under its beam, two small windows, and raking corbels.
            pole(f,0,y-.014,h+.12,okrągły(.42,.6,6,.4),'Tynk blend')
            pole(f,0,y-.024,h+.15,okrągły(.34,.53,6,.4),'Drewno')
            for s in (-1,1):
                okno(f,s*.62,y,h+.1,.2,.26,'Tynk blend',1,łuk=True)
            f.block(0,y-.24,h+.92,.08,.5,.09,'Drewno')
            f.tube((0,y-.42,h+.88),(0,y-.42,h+.42),.01,'Żelazo',n=3)
            f.block(0,y-.42,h+.36,.13,.13,.14,'Drewno jasne')
            for s in (-1,1):
                for i in range(7):
                    t = (i+.6)/7.4
                    f.block(s*(w/2)*(1-t),y-.03,h-.1+rise*t,.07,.06,.09,'Cegła jasna')
    for v in (-.75,.15,1.05):
        # Skylights over the granary, on both slopes.
        for s in (-1,1):
            q, e = Działka(b,0,0,0,-pi/2 if s < 0 else pi/2), 2*rise/w
            for o,f,m_ in ((.03,.19,'Tynk blend'),(.045,.14,('honey','cool')[v > 0])):
                y0, y1 = -w/2+.45-f*.9, -w/2+.45+f*.9
                q.face([(v*s-f,y0,h+e*(y0+w/2)+o),(v*s+f,y0,h+e*(y0+w/2)+o),(v*s+f,y1,h+e*(y1+w/2)+o),(v*s-f,y1,h+e*(y1+w/2)+o)],m_)
    komin(b,.42,.95,h+.3,4.55,'Cegła ciemna')
    b.block(.42,.95,4.0,.34,.38,1.05,'Cegła ciemna')
    koło(b,-w/2-.34,-.42,.03,.8,.36)
    # The flume brings the water from the sluice to the wheel.
    for s in (-1,1):
        b.block(-w/2-.34+s*.27,1.35,-.18,.05,2.5,.3,'Drewno mokre')
        b.block(-w/2-.34+s*.27,2.1,.28,.08,.1,1.1,'Drewno')
    b.block(-w/2-.34,2.1,.8,.72,.13,.1,'Drewno')
    b.block(-w/2-.34,2.1,.04,.46,.05,.62,'Drewno jasne')
    b.block(-w/2-.34,1.35,-.31,.5,2.5,.04,'Drewno mokre')
    b.block(-w/2-.34,1.2,-.225,.48,1.75,.03,'Woda w spadku')
    # The annexe with the inn, and its terrace.
    q = Działka(b,w/2+.95,.35,0.)
    q.block(0,0,.42,1.9,2.2,1.24,'Tynk kremowy')
    q.block(0,0,-.2,2.,2.3,1.05,'Granit')
    q.face([(-.95,-1.22,1.),(1.04,-1.22,1.),(1.04,1.2,1.62),(-.95,1.2,1.62)],'Dachówka stara')
    q.face([(-.95,-1.1,1.),(-.95,1.1,1.),(-.95,1.1,1.6)],'Tynk kremowy')
    q.face([(.95,-1.1,1.02),(.95,1.1,1.02),(.95,1.1,1.58)],'Tynk kremowy')
    q.block(0,-1.22,.99,2.,.05,.06,'Drewno')
    for u in (-.62,0.,.62):
        okno(q,u,-1.1,.42 if u else .34,.3 if u else .34,.4 if u else .5,'Drewno',2 if u else 1,'honey' if u else 'Drewno')
    q.block(0,-1.75,-.3,2.1,1.3,1.36,'Granit')
    q.block(0,-1.75,.4,2.14,1.34,.05,'Drewno jasne')
    for i in range(8):
        q.vertical(-1.03+2.06*i/7,-2.38,.42,.72,.016,'Żelazo',n=4)
    q.tube((-1.03,-2.38,.71),(1.03,-2.38,.71),.018,'Drewno',n=4)
    for u,kolor in ((-.6,'Markiza czerwona'),(.35,'Markiza biała')):
        q.vertical(u,-1.8,.42,1.18,.016,'Drewno jasne',n=5)
        lathe(q,u,-1.8,[(1.02,.44),(1.05,.43),(1.24,.03)],kolor,8,pi/8)
        lathe(q,u+.02,-1.8,[(.62,.17),(.65,.17)],'Drewno jasne',10)
        for a in range(4):
            q.block(u+.27*cos(a*pi/2+.5),-1.8+.27*sin(a*pi/2+.5),.5,.11,.11,.14,'Żelazo')
    return b


surface('Markiza czerwona','c4493a',.7)
surface('Markiza biała','f4ecdc',.7)
surface('Gniazdo','8d7351',.9,texture=('57432d',(9.,9.,5.),.03))
x, d = MŁYN
młyn().draw('Młyn',x,d,0.,KU_RZECE)


def bocian(p, x, d, z, turn, k=1., klekot=False):
    """A white stork on its long legs."""
    q = Działka(p,x,d,z,turn,k)
    for s in (-1,1):
        q.tube((0,s*.03,0),(0,s*.03,.3),.009,'Dziób',n=3)
    q.tube((-.16,0,.3),(.08,0,.4),.045,'Tynk biały',.062,n=7)
    q.tube((-.27,0,.27),(-.06,0,.37),.02,'Pióra',.05,n=6)
    q.tube((.08,0,.4),(.13,0,.58),.036,'Tynk biały',.022,n=6)
    lathe(q,.135,0,[(.56,.012),(.59,.033),(.63,.03),(.655,.008)],'Tynk biały',7)
    q.tube((.15,0,.61),(.33,0,.56) if not klekot else (.2,0,.8),.014,'Dziób',.003,n=4)


surface('Dziób','c9472f',.5)
surface('Pióra','2b2a2c',.6)
p = city_parts()
q = Działka(p,*MŁYN,0.,KU_RZECE)
q.block(.42,.95,4.6,.62,.5,.05,'Drewno')
lathe(q,.42,.95,[(4.62,.3),(4.7,.42),(4.8,.45),(4.83,.36),(4.8,.05)],'Gniazdo',11)
for i in range(26):
    a = tau*i/26+los.uniform(-.1,.1)
    e = a+los.uniform(.5,.9)
    q.tube((.42+.42*cos(a),.95+.42*sin(a),4.68+los.uniform(0,.1)),(.42+.47*cos(e),.95+.47*sin(e),4.76+los.uniform(-.02,.08)),.012,'Drewno',n=3)
x, d, _ = q.local(.32,.95)
bocian(p,x,d,4.8,2.9,1.25)
x, d, _ = q.local(.56,.9)
bocian(p,x,d,4.8,.35,1.2,True)
p.draw('Bociany',0,0,0)


# --- The castle and the old town ------------------------------------------------------------------------------------------

group('12  •  Zamek kapituły')
KU_NAM = -.26                                       # the streets of the old town, seen from the north-north-west


def zamek():
    """The castle from the north-west: two wings with stepped gables, a wall with the gate, the tower at the western corner."""
    b, m = city_parts(), 'Cegła zamku'

    def skrzydło(u0, v0, w, l, h, rise, n, osie):
        q = Działka(b,u0,v0,0.)
        q.block(0,0,h/2-.6,w,l,h+1.2,m)
        q.block(0,0,-.35,w+.16,l+.16,1.2,'Granit')
        spad(q,w,l,h,rise,'Dachówka zamku',m,okap=.06)
        for s in (-1,1):
            f = Działka(q,0,0,0,0. if s < 0 else pi)
            y = -l/2
            zęby(f,w+.1,h-.02,rise+.08,n,y-.06,.2,m,'Cegła jasna',.07,sterczyny=True,wnęki=1)
            f.block(0,y-.045,h-.07,w+.12,.1,.09,'Cegła jasna')
            for u in ((-.27*w,.27*w) if w > 1.6 else (0.,)):
                okno(f,u,y,.42*h,.21,.3,'Tynk blend',1,łuk=True)
                pole(f,u,y-.012,.66*h,ostry(.36,.66),'Tynk blend')
                pole(f,u,y-.022,.66*h+.03,ostry(.24,.56),'cool' if u < 0 else 'honey')
            for s2 in (-1,1):
                f.block(s2*(w/2-.02),y-.07,.42*h,.24,.2,.84*h,m)
                f.face([(s2*(w/2-.02)-.12,y-.17,.84*h),(s2*(w/2-.02)+.12,y-.17,.84*h),(s2*(w/2-.02)+.12,y,.84*h+.2),(s2*(w/2-.02)-.12,y,.84*h+.2)],'Dachówka ciemna')
        for s in (-1,1):
            f = Działka(q,0,0,0,s*pi/2)
            y = -w/2
            f.block(0,y-.03,h-.05,l+.06,.08,.1,'Cegła jasna')
            for i in range(osie):
                u = (i-(osie-1)/2)*(l-.7)/osie
                okno(f,u,y,.3*h,.18,.26,'Tynk blend',1,łuk=True)
                pole(f,u,y-.012,.56*h,ostry(.4,.78),'Cegła ciemna')
                pole(f,u,y-.022,.56*h+.04,ostry(.27,.64),('cool','honey','smoke','amber')[i%4])
            for i in range(osie+1):
                u = (i-osie/2)*(l-.7)/osie
                f.block(u,y-.08,.4*h,.17,.18,.8*h,m)
                f.face([(u-.085,y-.17,.8*h),(u+.085,y-.17,.8*h),(u+.085,y,.8*h+.2),(u-.085,y,.8*h+.2)],'Dachówka ciemna')
        for v in (-.24*l,.2*l):
            komin(q,-.12*w,v,h+.55*rise,h+rise+.34)
        return q

    skrzydło(-2.5,.35,1.95,5.4,2.75,1.9,5,5)
    skrzydło(1.5,.3,1.75,4.4,2.25,1.65,5,4)
    # The wall with the gate, a covered walk behind its battlements, and the wall at the back of the court.
    b.block(-.45,-1.75,.65,2.4,.34,2.6,m)
    b.block(-.45,-1.75,-.3,2.5,.5,1.,'Granit')
    f = Działka(b,-.45,-1.92,0.)
    pole(f,0,-.012,.12,ostry(.86,1.36),'Tynk blend')
    pole(f,0,-.024,.12,ostry(.72,1.24),'Cegła ciemna')
    pole(f,0,-.036,.12,ostry(.5,.98),'Drewno mokre')
    f.block(0,-.03,1.62,2.4,.08,.07,'Cegła jasna')
    blanki(b,-1.6,.7,-1.86,1.95,.12,m,.17,.2)
    b.face([(-1.6,-1.62,1.92),(.7,-1.62,1.92),(.7,-1.1,2.3),(-1.6,-1.1,2.3)],'Dachówka zamku')
    b.block(-.45,2.3,.7,2.4,.34,2.5,m)
    # The tower: a square foot, a round shaft with a frieze, the corbelled top under a tiled cone.
    q, r = Działka(b,3.02,-1.95,0.), .62
    q.block(0,0,.75,1.42,1.42,3.3,m)
    q.block(0,0,-.35,1.56,1.56,1.2,'Granit')
    for k in range(4):
        f = Działka(q,0,0,0,k*pi/2)
        f.block(0,-.73,2.3,1.5,.06,.09,'Cegła jasna')
        pole(f,0,-.722,.9,ostry(.34,.9),'Tynk blend')
        pole(f,0,-.732,1.2,ostry(.13,.42),'reveal')
    rings(q,[[(e*.71,g*.71,2.4) for e,g in ((-1,-1),(1,-1),(1,1),(-1,1))],[(e*.45,g*.45,2.78) for e,g in ((-1,-1),(1,-1),(1,1),(-1,1))]],'Dachówka ciemna',False)
    lathe(q,0,0,[(2.3,r),(4.72,r)],m,24,caps=False)
    for z in (3.1,3.9):
        lathe(q,0,0,[(z,r+.005),(z+.01,r+.035),(z+.07,r+.035),(z+.08,r+.005)],'Cegła jasna',24,caps=False)
    for i in range(18):
        f = Działka(q,0,0,0,tau*i/18)
        pole(f,0,-r-.008,4.08,ostry(.15,.5),'Tynk blend')
        f.block(0,-r-.05,4.78,.08,.14,.16,'Cegła jasna')
        if i%2 == 0:
            f.block(0,-r-.16,5.2,.2,.05,.34,m)
    for a,z in ((-.35,3.35),(.5,2.85),(.15,2.55),(-.1,3.62)):
        pole(Działka(q,0,0,0,a),0,-r-.008,z,ostry(.1,.3),'reveal')
    lathe(q,0,0,[(4.84,r+.13),(5.03,r+.15),(5.03,r-.1)],m,24,caps=False)
    lathe(q,0,0,[(5.0,r+.02),(5.36,r+.02)],'Cegła ciemna',24,caps=False)
    lathe(q,0,0,[(5.36,r+.25),(5.44,r+.2),(6.35,.02)],'Dachówka zamku',24)
    q.tube((0,0,6.3),(0,0,6.72),.018,'Złoto',.008,n=5)
    q.face([(0,-.004,6.5),(.26,-.004,6.53),(.26,-.004,6.62),(0,-.004,6.66)],'Złoto')
    q.face([(0,.004,6.5),(0,.004,6.66),(.26,.004,6.62),(.26,.004,6.53)],'Złoto')
    # An outer wall round the foot of the hill.
    for (a,c),(e,g) in (((-4.3,-1.9),(-3.7,-3.5)),((-3.7,-3.5),(1.5,-3.5)),((1.5,-3.5),(2.2,-2.9))):
        L = hypot(e-a,g-c)
        f = Działka(b,(a+e)/2,(c+g)/2,0.,atan2(g-c,e-a))
        f.block(0,0,-.2,L+.1,.24,1.5,'Cegła ciemna')
        f.block(0,0,-.55,L+.16,.32,1.,'Granit')
        f.face([(-L/2-.05,-.18,.53),(L/2+.05,-.18,.53),(L/2+.05,0,.66),(-L/2-.05,0,.66)],'Dachówka ciemna')
        f.face([(L/2+.05,.18,.53),(-L/2-.05,.18,.53),(-L/2-.05,0,.66),(L/2+.05,0,.66)],'Dachówka ciemna')
    return b


def jakub():
    """Saint James's from the north: the massive tower with its rows of blind windows, and the long nave to the east of it."""
    b, m = city_parts(), 'Cegła kościoła'
    w, h, pas_ = 1.34, 4.7, .74
    b.block(0,0,h/2-.3,w-.12,w-.12,h+.6,m)
    for k in range(4):
        f = Działka(b,0,0,0,k*pi/2)
        e = w/2 if k%2 == 0 else w/2-.06
        for j in range(6):
            z = .25+j*pas_
            if j:
                arkada(f,-w/2,-e,e,z,z+pas_,5,.16,.56,m,.06,.08,'Tynk blend','reveal' if j in (3,5) else None)
            f.block(0,-w/2-.02,z,2*e+.06,.08,.055,'Cegła jasna')
        f.block(0,-w/2+.03,.13,2*e,.06,.24,m)
        f.block(0,-w/2-.03,h,2*e+.1,.12,.08,'Cegła jasna')
    pole(b,0,-w/2-.012,-.1,ostry(.62,1.02),'Tynk blend')
    pole(b,0,-w/2-.024,-.1,ostry(.5,.92),'Drewno')
    spad(b,w,w-.1,h,.92,'Dachówka kościoła',m,okap=.02)
    for s in (0,pi):
        zęby(Działka(b,0,0,0,s),w+.02,h+.02,.98,4,-w/2-.02,.16,m,'Cegła jasna',.06,sterczyny=True,wnęki=1)
    # The hall of the nave runs to the left.
    q = Działka(b,-w/2-2.05,0.,0.)
    L, W, H, rise = 4.1, 2.3, 1.95, 1.75
    q.block(0,0,H/2-.3,L,W,H+.6,m)
    spad(q,L,W,H,rise,'Dachówka kościoła',m,okap=.08,wzdłuż=True)
    for s in (0,pi):
        f = Działka(q,0,0,0,s)
        f.block(0,-W/2-.04,H-.05,L,.1,.1,'Cegła jasna')
        for i in range(6):
            u = (i-2.5)*L/6
            pole(f,u,-W/2-.012,.42,ostry(.4,1.3),'Tynk blend')
            pole(f,u,-W/2-.022,.47,ostry(.29,1.19),('cool','smoke','honey')[i%3])
        for i in range(7):
            u = (i-3)*(L-.14)/6
            f.block(u,-W/2-.1,.66,.13,.24,1.5,m)
            f.face([(u-.065,-W/2-.22,1.41),(u+.065,-W/2-.22,1.41),(u+.065,-W/2,1.66),(u-.065,-W/2,1.66)],'Dachówka ciemna')
    zęby(Działka(q,-L/2,0,0,-pi/2),W+.06,H,rise+.06,6,-.06,.16,m,'Cegła jasna',.06,sterczyny=True,wnęki=1)
    q.vertical(-.6,0,H+rise,H+rise+.5,.09,'Patyna',.07,8)
    lathe(q,-.6,0,[(H+rise+.45,.13),(H+rise+1.05,.012)],'Patyna',8)
    return b


def brama():
    """The High Gate: four floors of blind windows over a pointed passage, under a stepped gable."""
    b, m = city_parts(), 'Cegła'
    w, l, h = 1.5, 1.2, 3.1
    b.block(0,0,h/2-.3,w-.12,l-.12,h+.6,m)
    for k,(a,c) in enumerate(((w,l),(l,w),(w,l),(l,w))):
        f = Działka(b,0,0,0,k*pi/2)
        e = a/2 if k%2 == 0 else a/2-.06
        for j,z in enumerate((1.3,1.92,2.5)):
            arkada(f,-c/2,-e,e,z,z+.6 if j < 2 else h,5 if k%2 == 0 else 4,.17,.44,m,.06,.08,'Tynk biały','reveal' if j == 1 else None)
        f.block(0,-c/2+.03,.62,2*e,.06,1.36,m)
        for z in (1.28,1.9,h):
            f.block(0,-c/2-.02,z,2*e+.06,.08,.06,'Cegła jasna')
        if k%2 == 0:
            pole(f,0,-c/2-.012,-.1,ostry(.82,1.24),'Cegła jasna')
            pole(f,0,-c/2-.024,-.1,ostry(.64,1.1),'reveal')
    spad(b,w,l-.1,h,.86,'Dachówka',m,okap=.03)
    for s in (0,pi):
        zęby(Działka(b,0,0,0,s),w+.02,h+.02,.92,4,-l/2-.02,.15,m,'Cegła jasna',.06,sterczyny=True,wnęki=1,tynk='Tynk biały')
    return b


def ratusz():
    """The new town hall: pale plaster, a red mansard roof, and the slim clock tower with its copper helm."""
    b, m = city_parts(), 'Tynk kremowy'
    w, l, h = 5.6, 1.9, 1.9
    b.block(0,0,h/2-.3,w,l,h+.6,m)
    b.block(0,0,.02,w+.08,l+.08,.6,'Granit jasny')
    a, c = w/2+.07, l/2+.07
    rings(b,[[(-a,-c,h),(a,-c,h),(a,c,h),(-a,c,h)],[(-a+.24,-c+.24,h+.6),(a-.24,-c+.24,h+.6),(a-.24,c-.24,h+.6),(-a+.24,c-.24,h+.6)],
             [(-a+.75,-.04,h+.95),(a-.75,-.04,h+.95),(a-.75,.04,h+.95),(-a+.75,.04,h+.95)]],'Dachówka')
    for s in (0,pi):
        f = Działka(b,0,0,0,s)
        f.block(0,-l/2-.05,h-.04,w+.16,.14,.09,'Tynk biały')
        f.block(0,-l/2-.02,.95,w+.02,.06,.05,'Tynk biały')
        for i in range(12):
            u = (i-5.5)*w/12.2
            for z,k in ((.42,.36),(1.12,.42)):
                okno(f,u,-l/2,z,.2,k,'Tynk biały',1)
        for i in range(7):
            lukarna(f,(i-3)*w/7.6,-l/2+.03,h+.1,.24,.24,.2,2.4,'Dachówka ciemna','Tynk kremowy')
        # The gable in the middle of the front.
        f.block(.9,-l/2-.09,h/2+.1,1.3,.2,h+.2,m)
        polygon(f,[(1.6,h+.18),(1.42,h+.55),(1.2,h+.72),(1.1,h+1.05),(.9,h+1.18),(.7,h+1.05),(.6,h+.72),(.38,h+.55),(.2,h+.18)],-l/2-.2,.2,m)
        for u in (.5,.9,1.3):
            okno(f,u,-l/2-.19,1.08,.22,.56,'Tynk biały',1)
        okno(f,.9,-l/2-.2,h+.34,.24,.34,'Tynk biały',1)
    q = Działka(b,-1.05,-l/2+.1,0.)
    q.block(0,0,2.1,.86,.86,5.,m)
    for k in range(4):
        f = Działka(q,0,0,0,k*pi/2)
        for z in (1.95,2.7,3.95,4.58):
            f.block(0,-.45,z,.96,.08,.07,'Tynk biały')
        for z in (2.15,2.95):
            okno(f,0,-.43,z,.22,.46,'Tynk biały',1)
        okno(f,0,-.43,4.08,.3,.42,'Tynk biały',1,'reveal')
        lathe_ = [(.25*cos(tau*i/18),3.66+.25*sin(tau*i/18)) for i in range(18)]
        f.face([(u,-.436,z) for u,z in lathe_],'Złoto')
        f.face([(u*.86,-.444,3.66+(z-3.66)*.86) for u,z in lathe_],'Tarcza')
        f.tube((0,-.45,3.66),(.0,-.45,3.82),.014,'Żelazo',n=3)
        f.tube((0,-.452,3.66),(.1,-.452,3.62),.014,'Żelazo',n=3)
    lathe(q,0,0,[(4.6,.62),(4.72,.6),(4.95,.44),(5.02,.3),(5.05,.27),(5.45,.27),(5.48,.36),(5.6,.3),(5.78,.13),(5.95,.05),(6.5,.012)],'Patyna',12,pi/12)
    q.tube((0,0,6.4),(0,0,6.75),.014,'Złoto',n=4)
    return b


def planetarium():
    """A white drum with slim ribs, and the dome of the star theatre."""
    b = city_parts()
    lathe(b,0,0,[(-.4,1.5),(1.05,1.5),(1.07,1.62),(1.22,1.62),(1.25,1.5),(1.27,1.2)],'Tynk biały',36)
    lathe(b,0,0,[(1.2,1.12),(1.5,1.08),(1.85,.9),(2.12,.62),(2.26,.32),(2.31,.03)],'Kopuła',36)
    for i in range(28):
        f = Działka(b,0,0,0,tau*i/28)
        f.block(0,-1.55,.45,.05,.1,1.2,'Tynk blend')
        pole(f,.17,-1.512,.5,[(-.1,0),(.1,0),(.1,.42),(-.1,.42)],('honey','cool','smoke')[i%3])
    b.block(0,-1.75,.3,1.5,.6,.1,'Tynk biały')
    return b


def szczyt(q, w, z, rise, y, gr, m, styl):
    """The gable of a burgher's house: stepped, curved, or a plain triangle with a small pediment."""
    a = w/2
    if styl == 0:
        return zęby(q,w,z,rise,3,y,gr,m,'Tynk biały',.05)
    if styl == 1:
        bok = [(a,z),(a,z+.1*rise),(.82*a,z+.2*rise),(.74*a,z+.38*rise),(.56*a,z+.5*rise),(.5*a,z+.72*rise),(.34*a,z+.84*rise),(.2*a,z+rise)]
    else:
        bok = [(a,z),(a,z+.08*rise),(.36*a,z+.72*rise),(.36*a,z+.86*rise),(.12*a,z+rise)]
    polygon(q,bok+[(-u,h) for u,h in bok[::-1]],y,gr,m)
    for u,h in bok[2::2 if styl == 1 else 1]:
        for s in (-1,1):
            q.block(s*u,y+gr/2,h+.03,.12*w,gr+.05,.05,'Tynk biały')


def kamienica(q, w, l, h, rise, m, dach, styl, n=3):
    """A gabled house on the market, with an arcade along the pavement."""
    f0 = .74
    q.block(0,.16,f0/2-.1,w,l-.32,f0+.2,'Tynk blend')
    q.block(0,0,(h+f0)/2,w,l,h-f0,m)
    arkada(q,-l/2,-w/2,w/2,-.1,f0+.02,n,.74*w/n,.68,m,.16,.1,None,kształt=okrągły)
    for i in range(n):
        pole(q,(i-(n-1)/2)*w/n,-l/2+.31,.02,[(-.2*w/n*1.5,0),(.2*w/n*1.5,0),(.2*w/n*1.5,.42),(-.2*w/n*1.5,.42)],los.choice(('honey','amber','smoke','honey')))
    q.block(0,-l/2-.03,f0+.05,w+.02,.08,.05,'Tynk biały')
    q.block(0,-l/2-.03,h-.02,w+.03,.1,.07,'Tynk biały')
    k = max(1,round((h-f0-.1)/.5))
    for j in range(k):
        for i in range(n):
            okno(q,(i-(n-1)/2)*w/n,-l/2,f0+.13+j*(h-f0-.08)/k,.19,.3,'Tynk biały',1)
    spad(q,w,l-.1,h,rise-.08,dach,m,okap=.03)
    szczyt(q,w,h,rise,-l/2-.02,.12,m,styl)
    for s in ((-.17*w,.17*w) if w > 1.05 else (0.,)):
        okno(q,s,-l/2-.02,h+.13,.16,.24,'Tynk biały',1)
    komin(q,.2*w,.2*l,h+.5*rise,h+rise+.1)


surface('Tarcza','f6efdf',.5,glow=.25)
surface('Kopuła','c9d2d4',.35,.35,('a9b5b8',(2.,2.,1.4),.008))


def stań(parts, name, u, d, turn, haze, flood=.3, scale=1., z=None, clear=.35):
    """Stand a building where it appears at u in the picture."""
    x = lens.x+u/lens.scale(d,1.)
    if z is None:
        return miasto.put(parts,x,d,turn,name=name,haze=haze,flood=flood,scale=scale,clear=clear)
    miasto.reserve(x,d,1.,1.)
    return bd.put(parts,name,x,d,z,turn,haze=haze,flood=flood,scale=scale)


bd.put(zamek(),'Zamek Kapituły Warmińskiej',*ZAMEK,1.3,.42,haze=.05,flood=.34,scale=.96)
miasto.reserve(*ZAMEK,10.,8.6,.42)
group('13  •  Stare Miasto')
stań(jakub(),'Kościół Świętego Jakuba',-6.35,38.5,KU_NAM,.1,.34,.93)
stań(brama(),'Wysoka Brama',-8.9,28.4,KU_NAM,.055,.4)
stań(ratusz(),'Nowy Ratusz',-16.9,30.,-.12,.075,.5)
stań(planetarium(),'Planetarium',-20.4,45.,0.,.15,.4)
r = Random(1378)
u = -5.0
for i in range(9):
    # Arcaded houses in a row, with the gate in between.
    if i == 3:
        u = -10.35
    w = (1.08,1.0,1.14,1.12,.98,1.16,1.02,1.1,1.)[i]
    b = city_parts()
    kamienica(b,w,1.9,(1.75,2.1,1.65,1.8,2.15,1.7,2.05,1.75,1.9)[i],(1.05,.9,1.15,1.05,.95,1.1,.95,1.05,1.)[i],
              ('Tynk ochra','Tynk błękitny','Tynk róż','Tynk kremowy','Tynk zielony','Tynk łososiowy','Tynk biały','Tynk róż','Tynk ochra')[i],dachy[i%5],(1,0,2,0,1,2,0,1,2)[i],3 if w > 1.05 else 2)
    d = 30.+.27*(u+7.5)*-1.
    stań(b,f'Kamienica {i+1}',u-w*.43,d,KU_NAM,.06,.5,clear=.02)
    u -= w*.86


# --- Towers and blocks further out, and the fabric of the town ------------------------------------------------------------

group('14  •  Śródmieście i osiedla')
BLOKI = (11.2,49.,2.2,1.4,.3),(13.2,46.,2.2,2.5,.25),(15.9,49.5,2.8,1.4,.2),(18.4,46.5,2.3,2.6,.2),(21.4,49.,2.8,1.4,.2)
for u,d,h,w,turn in (*BLOKI,(-13.6,62.,3.2,2.6,.3),(-4.1,68.,3.2,2.6,.3)):
    stań(bd.skyscraper(h,w,1.,style='slab'),f'Blok {u}',u,d,turn,None,0.)
for u,d,h in ((-12.4,47.,3.8),(-2.6,55.,3.4),(16.9,43.5,3.3),(-18.2,72.,3.4)):
    stań(bd.church(h,1,wall='brick',roof='redtile',head='spire',pointed=True),f'Kościół {u}',u,d,KU_NAM,None,.3)
stań(bd.chimney(4.7,steam=1.4),'Komin ciepłowni',-10.6,58.,0.,None,0.)


def dzielnice(x, d):
    r = miasto.rng
    if d < 44.:
        return 'old' if r.random() < .7 else 'quarter'
    if d < 62.:
        return r.choice(('quarter','quarter','villas','estate'))
    if d < 78.:
        return r.choice(('villas','estate','copse','quarter','copse'))
    return r.choice(('villas','copse','village','field','copse','copse'))


miasto.fill(dzielnice,walls=('f0dcb4','e3b985','d59a7a','ece2d0','c9a27f','dcc7a2','bccab0','c58468'),roofs=('b85a3e','a24a35','c46c4b','8f4a39','9c5c47'),
            roof=('gable','hip','flat'),old=('gable','gabled','gable'),parks=.08,squares=.02,lamps=4,where=ląd,fit=True,rise=.5,slabs=(4,5,8,10),lit=.27)
miasto.stats()

# --- The horizon: woods with lakes between them ---------------------------------------------------------------------------

group('15  •  Lasy i jeziora')


def jezioro(name, near, far, z_przodu, z_tyłu, **options):
    return bd.water(name,near=near,far=far,level=lens.at(0.,z_przodu,near)[1],top=z_tyłu,**options)


krzywe = jezioro('Jezioro Kortowskie',BRZEG,106.,.4276,.4025,left=2.4,deep='4d86a8',haze=(.06,.26),glitter=1.5)
bd.hills('Las Miejski',[(-27,.62),(-21,.5),(-14,.62),(-7,.55),(-2.,.5),(2.6,.62),(5.2,.4),(6.4,-.1)],d=98.,foot=.4152,haze=.3,seed=5,canopy=.1,woods=('33513c','587046'))
bd.hills('Półwysep',[(9.4,-.12),(10.6,.22),(13.,.42),(16.4,.36),(18.6,.05),(20.2,.02),(22.,.34),(27,.6)],d=88.,foot=.4115,haze=.24,seed=6,canopy=.12,woods=('33513c','587046'))
bd.hills('Lasy nad jeziorem',[(-27,.5),(-22,.7),(-16,.62),(-11.4,.5),(-9.,.24),(-5.2,.23),(-3.4,.6),(2.,.66),(7.,.42),(12.,.56),(14.4,.1),(18.6,.08),(20.4,.44),(27,.6)],
         d=110.,foot=.4032,haze=.42,seed=9,canopy=.09,woods=('3a5a4a','5f7a56'))
łańskie = jezioro('Jezioro Łańskie',114.,130.,.4,.3942,deep='6d9ab4',haze=(.24,.42),glitter=2.)
puszcza = bd.hills('Puszcza',[(-27,.62),(-20,.86),(-14,.95),(-8,.7),(-2.,.88),(4.,.68),(9.,.56),(14.,.76),(20.,.96),(27,.8)],d=134.,foot=.3946,haze=.55,seed=14,canopy=.08,woods=('46645c','6c8670'))
# Sails on the lakes, and a slim mast that stands on the last ridge, a little sunk in.
for u,top,l,turn in ((4.5,.4142,1.,.4),(5.7,.4186,1.25,2.8),(6.8,.4095,.85,.3),(8.4,.4162,1.1,.5),(14.4,.4135,1.05,.3),(17.4,.4095,.9,2.7),(19.9,.4145,1.1,.3)):
    krzywe.put(bd.ship(l,'sail'),*krzywe.spot(u,top),turn,name=f'Żaglówka {u}',haze=.12)


def maszt(h):
    b = city_parts()
    for i in range(8):
        b.vertical(0,0,h*i/8,h*(i+1)/8,.075-.004*i,'d9523c' if i%2 else 'f2ece2',.071-.004*i,n=5)
    for z in (.45,.85):
        for a in range(3):
            c = tau*a/3+.4
            b.tube((0,0,h*z),(1.5*z*cos(c),1.5*z*sin(c),0.),.012,'9aa3a8',n=3)
    b.block(0,0,h+.05,.12,.12,.1,'Latarnia')
    return b


x, d, z = puszcza.crest(-15.5)
bd.put(maszt(5.4),'Maszt',x,d,z-.25,haze=.5,paint=True)


# --- Banks, paths and footbridges -----------------------------------------------------------------------------------------

group('16  •  Park nad Łyną')
surface('Ziemia','8c7f55',.95,texture=('6a6040',(3.,3.,3.),.02))
bd._fade(surface('Ziemia dalsza','8c7f55',.95,texture=('6a6040',(3.,3.,3.),.02)),MGŁA,.1)
surface('Asfalt','7d7974',.85,texture=('66625e',(4.,4.,4.),.006))


def wstęga(name, line, s0, s1, brzegi, z, m, n=4, step=.32):
    """A strip along a line. brzegi gives its two edges at a station, z the height at a point and a share across."""
    k = max(2,round((s1-s0)/step))
    def vertex(i, j):
        s = s0+(s1-s0)*i/k
        a, b = brzegi(s)
        x, d, _ = line.at(s,a+(b-a)*j/n)
        return xyz(x,d,z(x,d,j/n,s))
    return grid_mesh(name,k,n,vertex,m)


def ścieżka(points, w=.8, lift=.045, m='Żwir', name='Towpath', s0=0., s1=None):
    """A path that lies on the ground. Its edges dip into the turf."""
    line = Linia(points)
    if points[0][1] < DS[0]:
        s0 = line.przy(DS[0]+.3)                    # as far as the ground
    wstęga(name,line,s0,line.s[-1] if s1 is None else s1,lambda s: (-w/2,w/2),lambda x,d,t,s: grunt(x,d)+(lift if 0. < t < 1. else -.03),m,6)
    return line


for side in (-1,1):
    for name,s0,s1,m in (('Bank',nurt.przy(BRZEG-.4),nurt.przy(8.),'Ziemia dalsza'),('Bank',nurt.przy(8.),JAZ-.3,'Ziemia'),('Bank',JAZ+(.7 if side < 0 else 3.4),nurt.przy(DS[0]+.3),'Ziemia')):
        # A bank of bare earth hides the seam between turf and water.
        def lico(x, d, t, s, side=side):
            woda = float(lustro(x,d,s))
            return float(np.interp(t,(0.,.3,.62,1.),(woda-.16,woda+.05,max(woda+.12,float(rzeźba(x,d))+.035),float(rzeźba(x,d))-.05)))
        wstęga(name,nurt,s0,s1,lambda s: (side*(float(pół(s))-.16),side*(float(pół(s))+.4+.07*sin(1.7*s)+.04*sin(4.1*s))),lico,m,5)

lewa = ścieżka([(-4.7,-90.),(-4.5,-66.),(-3.5,-54.),(-2.5,-46.),(-2.7,-39.),(-3.2,-32.6),(-4.4,-28.4),(-6.3,-25.),(-7.4,-20.6),(-7.,-16.),(-5.5,-11.),(-5.,-4.),(-5.57,-1.),(-6.35,3.6),(-6.6,8.4)],.86)
prawa = ścieżka([(4.5,-90.),(4.9,-66.),(4.7,-54.),(5.1,-46.),(4.5,-39.9),(4.8,-33.),(5.2,-27.6),(5.,-21.),(4.,-13.),(4.7,-5.),(5.57,1.),(4.8,5.6),(4.6,8.4)],.86)
ścieżka([(-6.6,8.4),(-6.9,12.),(-5.6,15.4),(-2.4,17.6),(-.2,16.2)],.8,m='Żwir dalszy')
ścieżka([(4.6,8.4),(4.7,11.6),(2.4,13.6)],.8,m='Żwir dalszy')
ścieżka([(4.7,11.),(8.8,13.4),(12.4,19.),(13.2,28.),(12.6,38.),(14.6,48.)],.8,.05,'Żwir dalszy')
ścieżka([(-9.6,-29.3),(-7.4,-27.6),(-6.1,-25.4)],.6,.052)
aleja = ścieżka([(5.1,-26.),(8.6,-25.),(13.,-21.),(18.,-15.),(24.,-10.),(34.,-6.)],.9,.052)
ulica = ścieżka([(-14.2,-90.),(-14.,-62.),(-14.2,-46.),(-14.5,-34.),(-15.2,-22.),(-15.7,-13.),(-18.4,-7.4),(-26.,-4.6),(-42.,-3.8)],1.5,.05,'Asfalt','Road bed')
schody = Linia([(-7.6,-21.6),(-9.4,-21.2),(-12.,-21.2),(-14.5,-21.6)])


def pomost(q, L, w, rise, *, deck='Drewno jasne', rail='Drewno', lampy=True, z0=0.):
    """An arched wooden footbridge along u."""
    n = round(L/.16)
    def z(u):
        return z0+rise*(1-(2*u/L)**2)
    for i in range(n):
        u = -L/2+(i+.5)*L/n
        q.block(u,0,z(u)-.025,L/n*.86,w,.05,deck)
    k = 12
    for s in (-1,1):
        us = [-L/2+L*i/k for i in range(k+1)]
        for a,b in zip(us,us[1:]):
            q.tube((a,s*(w/2-.1),z(a)-.12),(b,s*(w/2-.1),z(b)-.12),.075,'Drewno mokre',n=4)
            for h,r in ((.24,.018),(.44,.028)):
                q.tube((a,s*w/2,z(a)+h),(b,s*w/2,z(b)+h),r,rail,n=4)
            m_ = (a+b)/2
            q.vertical(m_,s*w/2,z(m_)-.06,z(m_)+.44,.014,rail,n=4)
        for u in us:
            q.vertical(u,s*w/2,z(u)-.16,z(u)+.5,.028,rail,n=5)
        for u in (-.24*L,.24*L):
            q.vertical(u,s*(w/2-.08),-1.5,z(u)-.1,.07,'Drewno mokre',n=6)
    for u in (-.24*L,.24*L):
        q.block(u,0,z(u)-.22,.12,w+.1,.14,'Drewno mokre')
        for s in (-1,1):
            q.tube((u,s*(w/2-.08),-.5),(u,-s*(w/2-.08),z(u)-.25),.03,'Drewno mokre',n=4)
    for s in (-1,1):
        q.block(s*(L/2+.12),0,z0-.5,.34,w+.3,1.,'Granit')
        q.block(s*(L/2+.12),0,z0+.0,.4,w+.36,.06,'Granit jasny')


MOSTEK, DALEKI = nurt.przy(-40.)-0., nurt.przy(15.2)
p = city_parts()
for s,L,rise in ((MOSTEK,5.6,.62),(DALEKI,4.6,.4)):
    x, d, a = nurt.at(s)
    pomost(Działka(p,x,d,float(grunt(*nurt.at(s,pół(s)+.9)[:2]))+.06,a+pi/2),L,1.,rise)
p.draw('Kładki',0,0,0)


# --- The amphitheatre -----------------------------------------------------------------------------------------------------

group('17  •  Amfiteatr')
SCENA = -.12                                        # the floor of the stage


def widownia():
    p, r = city_parts(), Random(1961)
    X, D = WIDOWNIA
    goście = []
    for i in range(7):
        rr = 1.95+.42*i
        z = float(-.36+.405*max(0.,rr-1.5))
        a0, a1 = 1.74, 3.52
        n = round(rr*(a1-a0)/.34)
        for j in range(n):
            a = a0+(a1-a0)*(j+.5)/n
            if abs(a-2.63) < .16/rr+.05:
                # Steps lead up through the middle.
                continue
            q = Działka(p,X+rr*cos(a),D+rr*sin(a),z,a+pi/2)
            q.block(0,0,-.05,.345,.2,.34,'Granit jasny')
            q.block(0,-.01,.14,.325,.2,.035,'Drewno jasne')
            if r.random() < .36:
                goście.append((X+rr*cos(a),D+rr*sin(a),z+.155,a+pi))
        for k in range(3):
            e = rr-.14+.14*k
            q = Działka(p,X+e*cos(2.63),D+e*sin(2.63),float(-.36+.405*max(0.,e-1.5)),2.63+pi/2)
            q.block(0,0,-.02,.42,.15,.2,'Płyty')
    # The stage, two masts with lights, loudspeakers.
    lathe(p,X,D,[(-.7,1.42),(SCENA-.04,1.42),(SCENA-.03,1.36),(SCENA,1.36)],'Granit jasny',36)
    lathe(p,X,D,[(SCENA,1.3),(SCENA+.02,1.3)],'Drewno jasne',36)
    for a in (1.36,4.):
        c = X+1.55*cos(a), D+1.55*sin(a)
        p.vertical(*c,-.5,1.75,.03,'Stal',.022,6)
        p.tube((c[0],c[1],1.7),(c[0]+.5*cos(a+pi),c[1]+.5*sin(a+pi),1.74),.018,'Stal',n=4)
        for k in (.18,.45):
            p.block(c[0]+k*cos(a+pi),c[1]+k*sin(a+pi),1.64,.1,.1,.12,'Żelazo')
        p.block(X+1.2*cos(a),D+1.2*sin(a),SCENA+.2,.18,.16,.38,'Żelazo')
    return p, goście


def siedzący(p, x, d, z, turn, shirt, k=1.):
    """Somebody seated. turn is the direction of the gaze."""
    q = Działka(p,x,d,z,turn,k)
    q.vertical(0,0,0.,.2,.05,shirt,.056,n=6)
    lathe(q,.005,0,[(.2,.02),(.235,.04),(.28,.038),(.31,.012)],los.choice(('c1845a','d9a57c','b87a52')),6)
    for s in (-.03,.03):
        q.tube((0,s,.03),(.12,s,.04),.024,'293445',n=4)
        q.tube((.12,s,.04),(.13,s,-.1),.02,'293445',n=4)


def muzyk(p, x, d, z, turn, shirt, gra):
    """A musician of the evening's concert."""
    q = Działka(p,x,d,z,turn)
    for s in (-1,1):
        q.tube((0,s*.045,0),(0,s*.025,.19),.024,'2c3138',n=4)
    q.vertical(0,0,.18,.36,.05,shirt,.062,n=7)
    lathe(q,0,0,[(.36,.02),(.4,.042),(.45,.04),(.48,.012)],'c1845a',7)
    if gra == 'bas':
        lathe(q,.12,.03,[(.02,.03),(.05,.08),(.14,.06),(.2,.07),(.26,.02)],'9a5a32',8)
        q.tube((.12,.03,.24),(.1,.03,.52),.012,'5a3925',n=4)
    elif gra == 'gitara':
        q.tube((.08,-.05,.23),(.09,.16,.33),.012,'5a3925',n=4)
        q.tube((.075,-.11,.2),(.085,.0,.25),.05,'b87a42',.04,n=6)
    elif gra == 'śpiew':
        q.vertical(.13,0,0,.36,.008,'30363a',n=4)
        q.block(.12,0,.37,.03,.03,.04,'30363a')


p, goście = widownia()
for i,(x,d,z,a) in enumerate(goście):
    siedzący(p,x,d,z,a,los.choice(lato))
for (a,r_),shirt,gra in zip(((2.2,.35),(3.1,.7),(1.5,.75),(5.2,.55)),('c9503f','f1e6d2','39506a','2c3138'),('śpiew','gitara','bas','bas')):
    muzyk(p,WIDOWNIA[0]+r_*cos(a),WIDOWNIA[1]+r_*sin(a),SCENA+.02,2.6,shirt,gra)
x, d = WIDOWNIA[0]+.75*cos(4.4), WIDOWNIA[1]+.75*sin(4.4)
for a,b,r_,h,m in ((0,0,.12,.16,'c9503f'),(.17,.06,.08,.12,'c9503f'),(-.15,.1,.09,.2,'c9503f')):
    lathe(p,x+a,d+b,[(SCENA+.02,r_),(SCENA+h,r_),(SCENA+h+.01,r_*.9)],m,10)
p.draw('Amfiteatr',0,0,0)


# --- Trees ----------------------------------------------------------------------------------------------------------------

group('18  •  Lipy, olchy i wierzby')
ODCIENIE = ('2f4a2a','40642f','587f38','759842','9db253','4f7048','7b9a55','9fb062','bcc27a','2c4f33','6a8b3f','a99a4e','c9ad5a','3b6a3c')
liście = Batch([foliage('Liście '+h,h) for h in ODCIENIE])
for h in ODCIENIE:
    bd._fade(foliage('Liście dalsze '+h,h),MGŁA,.1)
dalsze = Batch([material('Liście dalsze '+h) for h in ODCIENIE])
gałęzie, drzewny = city_parts(), Random(1353)
lipa, olcha, wierzba, dąb, brzoza, owoc, trzcina = (0,1,2,3), (9,0,13,10), (5,6,7,8), (0,1,13,10), (2,3,4,7), (1,2,10,3), (6,7,10,3,11,12)


def pęk(p, r, h, shade, n, leaf=1., na=None, boki=3):
    """Leaves round the end of a branch, the young ones on top."""
    na = na or liście
    for j in range(n):
        a, u = 2.4*j+drzewny.uniform(-.4,.4), drzewny.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        end = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(end,1.08-leaf)
        mid, t = base.lerp(end,.52)+up*.1*h*leaf, side*r*leaf*drzewny.uniform(.2,.33)
        na.face([base,mid-t,end,mid+t],drzewny.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(boki):
            q = p.lerp(end,drzewny.uniform(.35,1.05))
            e = q+(out*.3+side*drzewny.choice((-.42,.42))+up*drzewny.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*drzewny.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            na.face([q,m-w,e,m+w],drzewny.choice(shade[1:] if u > -.1 else shade[:2]))


def drzewo(x, d, h, spread=1., shade=lipa, sprigs=24, n=11, leaf=.8, z=None, na=None, boki=3):
    z = grunt(x,d) if z is None else z
    na = na or liście
    span = TreeSpan(x,d,z,na,gałęzie)
    gałęzie.tube((x,d,z-.12),(x,d,z+.42*h),.027*h,'Bark',.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+drzewny.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            gałęzie.tube((x,d,z+.36*h),c,.011*h,'Bark',.004*h,4)
        k = h*drzewny.uniform(.16,.2)*(18/sprigs)**.36
        pęk(xyz(*c),k*spread,k,shade,n,leaf,na,boki)
    span.finish()


def wierzbowe(x, d, h, lean=0., gęsto=1.):
    """A willow whose strands hang almost to the water."""
    z = grunt(x,d)
    span = TreeSpan(x,d,z,liście,gałęzie)
    X, D = x+lean*h*.5, d+.06*h
    gałęzie.tube((x,d,z-.12),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(30):
        a, w = 2.4*j, h*.36*sqrt((j+.5)/30)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-1.*(w/h)**1.6)
        if j%2:
            gałęzie.tube((X,D,z+.46*h),c,.012*h,'Bark',.004*h,4)
        pęk(xyz(*c),.12*h,.1*h,wierzba,14,.8)
    for j in range(round(170*gęsto)):
        a, w = 2.4*j+drzewny.uniform(-.2,.2), h*(.16+.31*sqrt(drzewny.random()))
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.92-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        shade = drzewny.choice(wierzba)
        for i in range(drzewny.randint(6,10)):
            e = q-up*.056*h+out*drzewny.uniform(-.004,.014)*h+side*drzewny.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.03*h-up*.03*h
                liście.face([q,q.lerp(t,.5)-out*.01*h-side*.004*h,t,q.lerp(t,.5)+out*.01*h+side*.004*h],shade if i%3 else drzewny.choice(wierzba))
            q = e
    span.finish()


def krzew(x, d, r, shade=None, na=None, n=13, k=14):
    z = grunt(x,d)
    na = na or liście
    span = TreeSpan(x,d,z,na,gałęzie)
    shade = shade or drzewny.choice((lipa,wierzba,brzoza,olcha))
    for j in range(k):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/k)
        pęk(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*drzewny.uniform(.7,1.)),.42*r,.36*r,shade,n,.8,na)
    span.finish()


def gaj(name='Crown clusters'):
    global gałęzie
    gałęzie.draw(name+' • gałęzie',0,0,0)
    gałęzie = city_parts()
    liście.flush(name)['breeze'] = .34


def rozsiej(n, area, odstęp, wolne, seed):
    """Random places in a box (x0, x1, d0, d1) that keep apart from each other and pass a test."""
    r, out = Random(seed), []
    for _ in range(60*n):
        x, d = r.uniform(*area[:2]), r.uniform(*area[2:])
        if len(out) == n:
            break
        if wolne(x,d) and all(hypot(x-a,d-b) > odstęp for a,b in out):
            out.append((x,d))
    return out


def przy_ścieżce(x, d, w=.8):
    return min(abs(line.rzut(x,d)[0]) for line in (lewa,prawa,aleja,ulica,schody)) < w


def nad_wodą(x, d, w=.8):
    o, s = nurt.rzut(x,d)
    return abs(o) < float(pół(s))+w


# The wooded slope on the left, thick above and open towards the path.
def na_skarpie(x, d):
    r_, w = rzędy(x,d)
    return not przy_ścieżce(x,d,1.05) and not nad_wodą(x,d,1.2) and w < .02 and x < np.interp(d,(-64.,-40.,-22.,-10.,-4.),(-7.6,-7.6,-9.2,-8.4,-9.6))


for i,(x,d) in enumerate(rozsiej(34,(-13.,-7.2,-62.,-5.5),2.05,na_skarpie,3)):
    h = drzewny.uniform(2.3,3.3)
    drzewo(x,d,h,drzewny.uniform(.98,1.16),drzewny.choice((lipa,dąb,olcha,lipa,brzoza)),26,11,.84)
gaj()
# Limes and alders on the right, kept low where the evening sun comes in.
for x,d,h,shade in ((6.5,-52.,3.,lipa),(6.9,-46.4,2.9,lipa),(6.4,-41.6,2.7,lipa),(6.9,-36.4,2.6,lipa),(9.4,-19.6,2.5,brzoza),(8.7,-10.6,2.1,brzoza),(11.6,-12.6,2.5,dąb),
                    (16.6,-19.4,2.7,lipa),(20.6,-15.4,2.8,lipa),(14.6,-8.4,2.4,olcha),(18.4,-6.4,2.6,lipa),(22.6,-22.,2.9,dąb),(21.4,-33.,3.1,dąb),(20.4,-42.,3.1,olcha),(19.4,-52.,3.2,lipa),(12.2,-61.,3.4,dąb),(16.4,-60.,3.4,lipa),
                    (14.2,-14.6,2.4,brzoza),(15.4,-4.9,2.2,lipa),(12.4,-5.6,1.9,olcha),(19.6,-10.8,2.6,dąb),(23.4,-9.4,2.7,lipa),(13.6,-24.6,2.3,lipa),(18.4,-25.8,2.6,brzoza),(25.4,-18.6,2.8,olcha)):
    drzewo(x,d,h,1.1,shade,30,12,.8)
for x,d,h in ((3.95,-31.6,2.1),(-6.9,-13.4,2.3),(-2.8,-3.9,1.5),(3.6,-9.2,1.5)):
    drzewo(x,d,h,.86,olcha,22,11,.84)
gaj()
for x,d,h,lean in ((-5.9,-56.5,4.3,.1),(7.,-58.,4.4,-.1),(4.2,-45.2,2.6,-.12),(-1.,-47.6,2.3,.14),(-6.6,-18.2,2.2,.16)):
    wierzbowe(x,d,h,lean,1. if h > 3 else .7)
gaj()
# Shrubs on the embankments, at the feet of the abutments and under the trees of the slope.
r = Random(1873)
for i in range(46):
    s = r.choice((-1,1))
    u, v = s*r.uniform(8.7,21.), r.choice((r.uniform(-5.2,-2.),r.uniform(-4.4,-1.6)))
    x, d = u*cos(OŚ)-v*sin(OŚ), u*sin(OŚ)+v*cos(OŚ)
    if not przy_ścieżce(x,d,.7) and grunt(x,d) < 4.3:
        krzew(x,d,r.uniform(.34,.62),None,None,9,9)
for x,d in rozsiej(30,(-13.2,-6.4,-60.,-6.),1.35,lambda x,d: na_skarpie(x,d),8):
    krzew(x,d,r.uniform(.36,.6),r.choice((lipa,olcha,brzoza,dąb)),None,9,9)
for s,o,q in ((-10.5,2.6,.4),(-16.,2.4,.36),(-7.,-2.7,.42),(-13.,-2.3,.4),(8.4,2.5,.44),(12.2,2.3,.4),(9.6,-2.5,.4),(19.,2.6,.46),(24.,-2.5,.44),(28.,2.7,.5),(33.,-2.6,.5)):
    x, d, _ = nad(s,o)
    krzew(x,d,q,r.choice((wierzba,olcha)),None,10,10)
gaj()


# The park behind the railway, in thinner air.
def w_parku(x, d):
    if nad_wodą(x,d,.9) or hypot((x-ZAMEK[0])/5.4,(d-ZAMEK[1])/5.) < 1. or oś(x,d)[1] < ROZSTAW+3.4:
        return False
    u = x*lens.scale(d,0.)
    if abs(u) < 7.6 and d < 13.:
        return False                                # the arches stay open
    if -8. < x < 8. and d < 17.:
        return drzewny.random() < .5
    if 3.4 < u < 10.2 and d > 24.:
        return False                                # and so does the view of the lake
    if x < -5.6 and d > 17.4 or any(abs(u-a) < .6*w+.5 and abs(d-b) < 1.9 for a,b,_,w,_ in BLOKI):
        return False
    return min(abs(q.rzut(x,d)[0]) for q in parkowe) > .7


parkowe = [Linia(q) for q in ([(-6.6,8.),(-6.9,12.),(-5.6,15.4),(-2.4,17.6),(-.2,16.2)],[(4.6,8.),(4.7,11.6),(2.4,13.6)],[(4.7,11.),(8.8,13.4),(12.4,19.),(13.2,28.),(12.6,38.),(14.6,48.)])]
for x,d in rozsiej(150,(-32.,33.,7.6,51.),1.5,w_parku,21):
    near = abs(x) < 8. and d < 20.
    h = drzewny.uniform(1.1,1.5) if near else drzewny.uniform(1.6,2.4)*(1. if d < 28. else .8)
    drzewo(x,d,h,1.12,drzewny.choice((lipa,dąb,olcha,lipa,brzoza)),13,8,.95,None,dalsze,2)
for a in range(26):
    # Low growth round the foot of the castle hill.
    c = tau*(a+.5)/26
    x, d = ZAMEK[0]+5.5*cos(c)+drzewny.uniform(-.3,.3), ZAMEK[1]+5.*sin(c)+drzewny.uniform(-.3,.3)
    if d < 27. and x > -5.8:
        drzewo(x,d,drzewny.uniform(.95,1.45),1.15,drzewny.choice((lipa,brzoza,dąb)),11,8,1.,None,dalsze,2)
for x,d,h in ((5.4,31.,.9),(6.6,36.4,.9),(11.4,33.4,1.),(5.6,43.,.8),(11.6,45.,.9),(7.4,49.6,.7),(11.3,50.6,.8),(5.2,50.,.8)):
    drzewo(x,d,h,1.2,wierzba if h < .85 else lipa,11,8,1.,None,dalsze,2)
for x,d in rozsiej(95,(3.7,17.,29.,BRZEG-.2),.85,lambda x,d: not nad_wodą(x,d,.35) and hypot((x-ZAMEK[0])/6.,(d-ZAMEK[1])/5.4) > 1. and abs(parkowe[2].rzut(x,d)[0]) > .5,31):
    # Thickets between the park and the shore, low enough to leave the lake in sight.
    krzew(x,d,drzewny.uniform(.26,.42)*(1.25 if d < 40. else 1.),drzewny.choice((lipa,olcha,wierzba,brzoza)),dalsze,7,5)
gałęzie.draw('Crown clusters • gałęzie w parku',0,0,0)
gałęzie = city_parts()
dalsze.flush('Crown clusters • park')['breeze'] = .3


def trzciny(x, d, z, h=.6, n=12):
    """A clump of reeds with brown heads."""
    for _ in range(n):
        a, b, k = x+drzewny.uniform(-.28,.28), d+drzewny.uniform(-.24,.24), h*drzewny.uniform(.6,1.15)
        root = xyz(a,b,z-.08)
        bend, w = xyz(drzewny.uniform(-.06,.2)*k,drzewny.uniform(-.1,.1)*k,0), xyz(1,drzewny.uniform(-.6,.6),0)*.02
        liście.face([root-w,root+w,root+up*k+bend],drzewny.choice(trzcina[:4]))
        if drzewny.random() < .35:
            top = root+up*(k+.08)+bend
            liście.face([top-w*.9,top+w*.9,top+up*.14+w*.4,top+up*.14-w*.4],drzewny.choice((11,12)))


for i in range(250):
    s = drzewny.uniform(-20.,48.)
    side = drzewny.choice((-1,1))
    if -1.6 < s < 3.8 or abs(s+JAZ-MOSTEK) < 1.2 or sin(.9*s+2.*side)+.5*sin(2.3*s) < -.25:
        continue
    o = side*(float(pół(JAZ+s))+drzewny.uniform(-.3,.25))
    x, d, _ = nad(s,o)
    trzciny(x,d,float(lustro(x,d,JAZ+s)),drzewny.uniform(.38,.66))


def na_łące(x, d):
    return not nad_wodą(x,d,.6) and not przy_ścieżce(x,d,.62) and rzędy(x,d)[1] < .02 and hypot(x-MŁYN[0]-.8,d-MŁYN[1]) > 2.6


r = Random(77)
for i in range(2700):
    # Tufts of tall grass, thick on the banks and round the trees.
    x, d = r.uniform(-14.,17.), r.uniform(-62.,-1.)
    if not na_łące(x,d) or r.random() > (.9 if nad_wodą(x,d,1.7) else .45):
        continue
    z = grunt(x,d)
    for _ in range(7):
        a, b, k = x+r.uniform(-.16,.16), d+r.uniform(-.12,.12), r.uniform(.1,.27)
        root, w = xyz(a,b,z-.03), xyz(1,r.uniform(-.7,.7),0)*.016
        liście.face([root-w,root+w,root+up*k+xyz(r.uniform(-.1,.12),0,0)],r.choice((1,2,3,4,10,11)))
liście.flush('Crown clusters • trzciny')['breeze'] = .3
kwiaty = Batch([foliage('Kwiat '+h,h) for h in ('d9452f','f3c936','f8f1e2','7f62a6','5d86c4')])
for i in range(420):
    x, d = r.uniform(-10.,13.), r.uniform(-60.,-3.)
    if not na_łące(x,d) or sin(.55*x+1.1)+sin(.4*d+.6*x) < -.4:
        continue
    shade = r.choice((0,1,2,2,3,4))
    for _ in range(7):
        a, b = x+r.uniform(-.3,.3), d+r.uniform(-.2,.2)
        q, k = xyz(a,b,grunt(a,b)+r.uniform(.08,.2)), r.uniform(.022,.036)
        for j in range(3):
            c = pi*j/3
            kwiaty.face([q+xyz(cos(c)*e*k,sin(c)*e*k,f*k) for e,f in ((-1,0),(0,-.7),(1,0),(0,.7))],shade)
kwiaty.flush('Quayside planting • łąka')['breeze'] = .2


# --- Houses above the slope, allotments and a playground -------------------------------------------------------------------

group('19  •  Zatorze i ogródki')


def willa(b, w, l, h, rise, m, dach, wariant=0):
    """A house of one or two floors under a tiled roof. The front is at -l/2, the ridge runs along it."""
    b.block(0,0,h/2-.3,w,l,h+.6,m)
    b.block(0,0,-.35,w+.06,l+.06,1.,'Głaz')
    spad(b,w,l,h,rise,dach,m,okap=.13,wzdłuż=True)
    floors = max(1,round(h/.72))
    for k,(a,c) in enumerate(((w,l),(l,w),(w,l),(l,w))):
        f = Działka(b,0,0,0,k*pi/2)
        n = max(2,round(a/.68))
        for j in range(floors):
            z = .3+j*(h-.12)/floors
            for i in range(n):
                u = (i-(n-1)/2)*(a-.3)/n
                if j == 0 and k == 0 and i == n//2:
                    f.block(u,-c/2-.04,.38,.36,.1,.7,'Tynk biały')
                    pole(f,u,-c/2-.095,.06,[(-.13,0),(.13,0),(.13,.56),(-.13,.56)],'Drewno')
                    f.block(u,-c/2-.24,.02,.5,.44,.14,'Granit')
                    f.block(u,-c/2-.2,.79,.56,.42,.05,dach)
                    continue
                okno(f,u,-c/2,z,.26,.36,'Tynk biały',2)
                for s in (-1,1) if wariant%2 else ():
                    f.block(u+s*.21,-c/2-.02,z+.18,.1,.035,.38,('Okiennica zielona','Drewno')[wariant//2%2])
        if k in (1,3):
            okno(f,0,-c/2,h+.14,.24,.3,'Tynk biały',2)
    for u in ((-.26*w,.26*w) if w > 2.2 else (0.,)):
        lukarna(b,u,-l/2+.2,h+.2*2*rise/l,.42,.3,.2,2*rise/l,dach,m)
    komin(b,.28*w,.1*l,h+.5*rise,h+rise+.3)
    if wariant%3 == 1:
        # A glazed veranda on the side of the slope.
        q = Działka(b,-.2*w,-l/2-.34,0.)
        q.block(0,0,.0,.98,.66,.36,'Granit')
        q.block(0,0,.42,.92,.6,.62,'Tynk biały')
        for i in range(4):
            pole(q,(i-1.5)*.22,-.31,.3,[(-.08,0),(.08,0),(.08,.36),(-.08,.36)],('honey','cool','honey','amber')[i])
        q.face([(-.54,-.4,.74),(.54,-.4,.74),(.54,.32,.98),(-.54,.32,.98)],dach)


surface('Okiennica zielona','5d7f5c',.7)
surface('Żywopłot','4d6e35',.95,texture=('35502a',(7.,7.,7.),.05))
p = city_parts()
domy = []
for i,(x,d,w,l,h,rise,turn) in enumerate(((-17.9,-48.6,2.6,1.9,1.35,1.05,1.2),(-18.2,-41.6,2.2,1.8,.8,1.1,1.16),(-18.3,-35.,2.7,1.9,1.45,1.05,1.22),(-18.7,-28.4,2.2,1.8,.8,1.15,1.14),
                                          (-19.1,-21.8,2.6,1.9,1.4,1.1,1.2),(-19.5,-15.2,2.3,1.8,.85,1.15,1.1),(-22.6,-9.6,2.6,1.9,1.4,1.05,.7),(-23.6,-25.,2.4,1.8,1.4,1.,1.2),(-23.2,-38.,2.4,1.8,.8,1.1,1.2),(-17.6,-56.,2.4,1.9,1.4,1.05,1.2))):
    z = grunt(x,d)
    q = Działka(p,x,d,z,turn)
    willa(q,w,l,h,rise,('Tynk kremowy','Tynk łososiowy','Tynk biały','Tynk zielony','Tynk ochra','Tynk błękitny','Tynk kremowy','Tynk róż','Tynk ochra','Tynk zielony')[i],dachy[(i*2+1)%5],i)
    domy.append((x,d,turn))
    # A hedge along the pavement, open in front of the door.
    for s in (-1,1):
        q.block(s*(.32+w*.36),-l/2-1.05,.16,w*.7-.1,.24,.62,'Żywopłot')
p.draw('Wille',0,0,0)
for x,d,h,shade in ((-21.2,-45.,2.6,owoc),(-20.6,-31.6,2.4,owoc),(-21.6,-18.6,2.5,lipa),(-16.7,-44.8,1.5,owoc),(-17.2,-31.8,1.5,owoc),(-17.6,-18.4,1.6,brzoza),(-20.4,-52.4,2.8,dąb),(-16.6,-38.4,1.4,brzoza),(-26.4,-14.,2.8,lipa),(-19.4,-11.4,1.8,owoc),(-29.6,-9.4,2.6,dąb),(-24.4,-32.,2.7,lipa)):
    drzewo(x,d,h,1.12,shade,18,10,.9)
gaj()
for i,(s,o,m) in enumerate(((36.,-.52,'e9e6df'),(41.5,.5,'b8403a'),(49.,-.52,'35557a'),(55.,.5,'c9b48a'),(62.,-.5,'5d7f5a'),(68.5,.5,'e9e6df'),(76.,.5,'35557a'))):
    x, d, a = ulica.at(s,o)
    saloon('Auto',x,d,grunt(x,d)+.055,.9,a+(pi if o > 0 else 0.),m)


def altana(q, m, dach):
    """A hut on an allotment."""
    q.block(0,0,.34,1.0,.8,.92,m)
    spad(q,1.,.8,.8,.36,dach,m,okap=.1,wzdłuż=True)
    okno(q,-.24,-.4,.34,.24,.24,'Tynk biały',2)
    pole(q,.24,-.412,.02,[(-.11,0),(.11,0),(.11,.56),(-.11,.56)],'Drewno')
    q.block(0,-.66,-.02,1.05,.5,.1,'Drewno jasne')


grządki = Batch([foliage('Warzywa '+h,h) for h in ('86a55c','6f9048','a9bf5b','8fae49','4f7a3c','7d9a45','f3c936','c9503f','8d5f86','5e7f3c')])


def sadzonka(x, d, z, rodzaj):
    """One plant in a bed: cabbage, lettuce, tall beans, flowers or potatoes."""
    r, h, tony = ((.085,.09,(0,1)),(.07,.07,(2,3)),(.075,.14,(4,5)),(.05,.46,(4,9)),(.07,.2,(6,7,8)))[rodzaj]
    for k in range(5):
        a = tau*k/5+drzewny.uniform(-.3,.3)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        root, top = xyz(x,d,z-.02), h*drzewny.uniform(.75,1.15)
        m = tony[k%len(tony)] if rodzaj < 4 or k > 2 else 5
        grządki.face([root,root+(out*.6-side*.45)*r+up*.6*top,root+out*r+up*top,root+(out*.6+side*.45)*r+up*.6*top],m)


surface('Szkło szklarni','bcd3d2',.2)
p = city_parts()
działki, r = [], Random(5)
for i in range(3):
    for j in range(7):
        x, d = 10.6+3.3*i+.04*(j-3), -52.5+4.*j+.32*i
        if hypot(x-MŁYN[0],d-MŁYN[1]) < 8. or aleja.rzut(x,d)[0] < 1.9 and aleja.rzut(x,d)[0] > -30. and d > -29.5:
            continue
        działki.append((x,d))
        q = Działka(p,x,d,0.,.1)
        def na(u, v, z=0.):
            a, b, _ = q.local(u,v)
            return u, v, grunt(a,b)+z
        # A hut in the back corner, beds in front of it, a picket fence round the plot.
        s = -1 if (i+j)%2 else 1
        u, v, z = na(s*.8,1.05)
        altana(Działka(q,u,v,z,.12*s),('Drewno jasne','Tynk zielony','Tynk ochra','Drewno','Tynk błękitny')[(i+2*j)%5],dachy[(i+j)%5])
        for k in range(4):
            u0, v0 = -1.02+.66*k, -.72
            zz = max(na(u0+.25*a,v0+.75*b)[2] for a in (-1,1) for b in (-1,1))
            q.block(u0,v0,zz-.07,.5,1.5,.24,'Grządka')
            rodzaj = (k+2*j+i)%5
            for v in range(8):
                for s2 in (-1,1):
                    a, b, _ = q.local(u0+.12*s2,v0-.63+.18*v)
                    sadzonka(a,b,zz+.05,rodzaj)
            if rodzaj == 3:
                # Beans climb on poles.
                for v in range(4):
                    q.tube((u0-.12,v0-.6+.4*v,zz),(u0+.02,v0-.6+.4*v,zz+.5),.01,'Drewno jasne',n=3)
                    q.tube((u0+.12,v0-.6+.4*v,zz),(u0-.02,v0-.6+.4*v,zz+.5),.01,'Drewno jasne',n=3)
        if (i+j)%3 == 0:
            u, v, z = na(-s*.85,1.05)
            g = Działka(q,u,v,z)
            g.block(0,0,.1,.7,.9,.4,'Szkło szklarni')
            spad(g,.7,.9,.3,.24,'Szkło szklarni','Szkło szklarni',okap=.02,listwa='Tynk biały')
        for a,b,c,e in ((-1.5,-1.75,1.5,-1.75),(1.5,-1.68,1.5,1.75),(-1.5,1.75,-1.5,-1.68)):
            n = 10
            for k in range(n+1) if a*c < 0. else range(n):
                u, v, z = na(a+(c-a)*k/n,b+(e-b)*k/n)
                q.block(u,v,z+.14,.05,.05,.42,'Tynk biały' if i != 1 else 'Drewno jasne')
            for h in (.14,.28):
                pts = [na(a+(c-a)*k/5,b+(e-b)*k/5,h) for k in range(6)]
                for e0,e1 in zip(pts,pts[1:]):
                    q.tube(e0,e1,.018,'Tynk biały' if i != 1 else 'Drewno jasne',n=4)
p.draw('Ogródki działkowe',0,0,0)
grządki.flush('Quayside planting • ogródki')['breeze'] = .12
for x,d in działki:
    for u,v in ((-1.15,.35),(1.2,.3)):
        if r.random() < .72:
            drzewo(x+u+.1,d+v,r.uniform(.95,1.4),1.25,r.choice((owoc,brzoza,lipa)),11,9,1.)
gaj()


def plac_zabaw(x, d):
    """A playground on sand: swings, a tower with a slide, a sand pit and a spring horse."""
    p, z = city_parts(), grunt(x,d)+.05
    q = Działka(p,x,d,z,.35)
    lathe(q,0,0,[(-.4,2.05),(-.02,2.05),(-.02,1.94)],'Drewno jasne',28)
    lathe(q,0,0,[(-.1,1.95),(.0,1.95)],'Piasek',28)
    for u in (-1.25,-.05):
        for s in (-1,1):
            q.tube((u,-.3+s*.32,0),(u,-.3,1.05),.028,'Drewno jasne',n=5)
    q.tube((-1.3,-.3,1.05),(0.,-.3,1.05),.032,'Drewno jasne',n=5)
    for u in (-.95,-.38):
        for s in (-.09,.09):
            q.tube((u+s,-.3,1.04),(u+s,-.3,.3),.008,'Żelazo',n=3)
        q.block(u,-.3,.29,.24,.12,.03,'c9503f')
    for i in (-1,1):
        for j in (-1,1):
            q.vertical(.95+.27*i,.5+.27*j,0,1.25,.032,'Drewno jasne',n=5)
    q.block(.95,.5,.62,.6,.6,.05,'Drewno jasne')
    rings(q,[[(.95-.38,.5-.38,1.24),(.95+.38,.5-.38,1.24),(.95+.38,.5+.38,1.24),(.95-.38,.5+.38,1.24)],[(.94,.49,1.66),(.96,.49,1.66),(.96,.51,1.66),(.94,.51,1.66)]],'c9503f')
    q.face([(.78,.22,.64),(1.12,.22,.64),(1.12,-.82,.07),(.78,-.82,.07)],'Lakier żółty')
    for s in (.78,1.12):
        q.tube((s,.22,.7),(s,-.82,.13),.022,'Lakier błękit',n=4)
    lathe(q,-.6,.95,[(.0,.5),(.14,.5),(.15,.42),(.1,.4)],'Drewno jasne',12)
    q.vertical(.2,1.2,0,.2,.05,'Żelazo',n=6)
    q.tube((.02,1.2,.28),(.4,1.2,.3),.07,'Lakier błękit',.06,n=7)
    q.tube((.38,1.2,.3),(.46,1.2,.46),.045,'Lakier błękit',.05,n=6)
    p.draw('Plac zabaw',0,0,0)
    return z


z_placu = plac_zabaw(*ZABAWA)


# --- On the river ---------------------------------------------------------------------------------------------------------

group('20  •  Kajaki, kaczki i spacerowicze')


def kajak(p, x, d, a, kolor, ludzie=1, z=None, faza=0):
    """A kayak on the water, or lying on the bank at height z."""
    q = Działka(p,x,d,na_wodzie(x,d)-.01 if z is None else z,a,1.06)
    L = 1.32+.38*(ludzie > 1)
    rings(q,[[(u*L,v*b,h) for v,h in ((-1.,.08),(-.6,-.03),(.6,-.03),(1.,.08),(0.,.12))] for u,b in ((-.5,.008),(-.31,.085),(0.,.12),(.31,.085),(.5,.008))],kolor)
    for i,u in enumerate((0.,) if ludzie < 2 else (-.27,.25)):
        q.face([(u+.15*cos(tau*j/8),.07*sin(tau*j/8),.124) for j in range(8)],'reveal')
        if ludzie:
            q.vertical(u,0,.07,.27,.055,('d9562f','e9b53c')[(i+faza)%2],.065,n=6)
            lathe(q,u,0,[(.27,.02),(.3,.045),(.35,.043),(.385,.012)],'c1845a',7)
            lathe(q,u,0,[(.335,.048),(.375,.036),(.395,.01)],('49342a','c9a279','322a23')[(i+faza)%3],7,caps=False)
            s = (-1)**(i+faza)
            q.tube((u+.13,-.46,.24+.17*s),(u+.13,.46,.24-.17*s),.012,'Drewno jasne',n=4)
            for e in (-1,1):
                q.face([(u+.13,e*.4,.235-e*.15*s),(u+.13,e*.52,.21-e*.2*s),(u+.13,e*.54,.27-e*.2*s),(u+.13,e*.42,.285-e*.15*s)],'Lakier żółty')
                q.tube((u+.02,e*.06,.23),(u+.12,e*.18,.24-e*.07*s),.02,('d9562f','e9b53c')[(i+faza)%2],n=4)


def kaczka(p, x, d, turn, k=.23, samica=False):
    q = Działka(p,x,d,na_wodzie(x,d),turn,k)
    umriss = ((-.5,0.),(-.3,-.2),(.12,-.25),(.4,-.13),(.48,0.),(.4,.13),(.12,.25),(-.3,.2))
    rings(q,[[(s*u+v,s*w,z) for u,w in umriss] for z,s,v in ((-.06,.8,0.),(.1,1.,0.),(.24,.78,-.03),(.32,.3,-.1))],'9a7d5c' if samica else 'b9b2a8')
    q.tube((.3,0.,.12),(.45,0.,.42),.13,'7a5f43' if samica else '6d4a34',.08,6)
    lathe(q,.47,0.,[(.36,.05),(.44,.12),(.54,.105),(.6,.03)],'8a6c4c' if samica else '2f6d4c',6)
    q.block(.63,0.,.46,.15,.09,.045,'Lakier żółty')


def czapla(p, x, d, z, turn, k=1.):
    """A grey heron in the shallows."""
    q = Działka(p,x,d,z,turn,k)
    for s in (-1,1):
        q.tube((0,s*.025,-.1),(0,s*.025,.3),.009,'8a7f66',n=3)
    q.tube((-.17,0,.27),(.07,0,.38),.04,'8c979f',.055,n=6)
    for a,b in zip(((.05,.38),(.13,.47),(.09,.58),(.12,.67)),((.13,.47),(.09,.58),(.12,.67),(.17,.68))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.02,'d9dde0',.018,n=5)
    q.tube((.17,0,.68),(.29,0,.665),.012,'d9a23a',.003,n=4)


def wędkarz(p, x, d, z, turn, coat):
    """An angler with a long rod, on a folding stool."""
    q = Działka(p,x,d,z,turn)
    q.vertical(0,0,-.05,.18,.05,'443b3a',n=6)
    q.tube((0,.03,.17),(.17,.03,.16),.028,'443b3a',n=4)
    q.vertical(0,0,.17,.34,.055,coat,.06,n=7)
    lathe(q,0,0,[(.34,.02),(.37,.043),(.42,.043),(.45,.055),(.47,.012)],'a98b5c',7)
    q.tube((.03,0,.26),(1.35,0,.72),.01,'Drewno',.004,n=3)
    q.block(-.2,.12,.03,.14,.1,.14,'3f6a8f')


def rower(p, x, d, z, turn, shirt):
    """Somebody on a bicycle."""
    q = Działka(p,x,d,z,turn,1.08)
    for u in (-.13,.13):
        q.tube((u,-.008,.09),(u,.008,.09),.09,'iron',n=12)
    for a,b in (((-.13,.09),(-.04,.22)),((-.04,.22),(.1,.23)),((-.02,.09),(.1,.23)),((.13,.09),(.09,.29))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.011,shirt,n=4)
    q.tube((-.05,0,.24),(.02,0,.41),.055,shirt,.065,n=6)
    q.tube((.01,0,.39),(.1,0,.3),.02,shirt,n=4)
    q.tube((-.05,0,.24),(.02,0,.11),.027,'293445',n=4)
    lathe(q,.03,0,[(.42,.02),(.46,.045),(.52,.043),(.55,.01)],'c1845a',7)


def ławka(p, x, d, z, turn):
    q = Działka(p,x,d,z,turn)
    for u in (-.24,.24):
        q.block(u,0,.05,.04,.18,.2,'Żelazo')
        q.tube((u,.08,.12),(u,.13,.36),.016,'Żelazo',n=4)
    for v in (-.06,.05):
        q.block(0,v,.165,.66,.09,.028,'Drewno jasne')
    for h,v in ((.25,.112),(.33,.128)):
        q.block(0,v,h,.66,.022,.06,'Drewno jasne')


def pies(p, x, d, z, turn, m):
    q = Działka(p,x,d,z,turn)
    q.tube((-.09,0,.12),(.07,0,.135),.036,m,.042,n=6)
    q.tube((.07,0,.15),(.12,0,.2),.026,m,n=5)
    q.tube((.1,0,.2),(.18,0,.18),.028,m,.014,n=5)
    q.tube((-.09,0,.13),(-.16,0,.2),.012,m,.005,n=4)
    for u in (-.07,.06):
        for s in (-.02,.02):
            q.tube((u,s,.11),(u,s,0),.011,m,n=4)


p = city_parts()
for i,(s,o,skręt,kolor,n) in enumerate(((22.6,-.35,.1,'d9452f',2),(27.2,.75,-.08,'f0b93a',1),(31.4,-.5,.14,'2f74b5',2),(36.,.55,.05,'d9452f',1),(-11.8,.3,.12,'f0b93a',1),(-7.6,-.6,-.1,'2f74b5',2),(-14.6,-.4,.05,'d9452f',1))):
    x, d, a = nurt.at(JAZ+s,o)
    kajak(p,x,d,a+skręt,kolor,n,None,i)
    # Two thin lines of broken water astern.
    for side in (-1,1):
        for k in range(3):
            q = Działka(p,x,d,0.,a+skręt)
            u0 = -.78-.42*k
            pts = [q.local(u0+u,side*(.1+.09*k+v))[:2] for u,v in ((-.14,.03),(.0,-.012),(.14,-.02),(.02,.026))]
            p.face([(e,f,na_wodzie(e,f)+.013) for e,f in (pts if side > 0 else pts[::-1])],'Biała woda')
for s,o,t,f in ((5.6,-.9,.4,0),(6.1,-.45,.7,1),(6.7,-1.1,.2,1),(13.4,.7,2.4,0),(13.9,1.05,2.7,1),(-5.2,.9,1.2,0),(-5.7,1.25,.8,1),(-9.4,-.9,3.4,0),(-9.9,-.55,3.1,1),(18.6,-1.,.5,0),(19.1,-.7,.2,1)):
    x, d, _ = nad(s,o)
    kaczka(p,x,d,-pi/2+t,.23,bool(f))
x, d, _ = nad(9.6,-1.52)
czapla(p,x,d,DOLNA+.05,-.5,1.35)
x, d, _ = nad(-17.,1.35)
czapla(p,x,d,GÓRNA+.05,2.6,1.25)
for s,o,t,c in ((11.2,2.35,pi-.35,'5e7f63'),(-13.6,-2.35,.2,'39506a'),(25.6,2.3,pi+.1,'c9503f')):
    x, d, _ = nad(s,o)
    wędkarz(p,x,d,grunt(x,d)+.03,t,c)

# The landing stage of the boat hire, with its hut.
PRZYSTAŃ = 28.6
x, d, a = nad(PRZYSTAŃ,-float(pół(JAZ+PRZYSTAŃ))-.55)[0], nad(PRZYSTAŃ,-float(pół(JAZ+PRZYSTAŃ))-.55)[1], nurt.at(JAZ+PRZYSTAŃ)[2]+pi/2
q = Działka(p,x,d,0.,a)
for i in range(11):
    q.block(.08+.17*i,0,-.3,.15,.86,.04,'Drewno jasne')
for u in (.12,.95,1.78):
    for v in (-.38,.38):
        q.vertical(u,v,-1.4,-.02 if u > .5 else -.24,.036,'Drewno mokre',n=6)
for i,(v,c) in enumerate(((-.62,'f0b93a'),(.64,'2f74b5'))):
    e, f, _ = q.local(1.25,v)
    kajak(p,e,f,a+.06*(-1)**i,c,0)
hx, hd = -5.7,-44.6
q = Działka(p,hx,hd,grunt(hx,hd),.55)
q.block(0,0,.4,1.7,1.1,1.1,'Drewno jasne')
spad(q,1.7,1.1,.95,.5,'Dachówka stara','Drewno jasne',okap=.12,wzdłuż=True)
pole(q,-.3,-.562,.36,[(-.38,0),(.38,0),(.38,.42),(-.38,.42)],'honey')
q.block(-.3,-.66,.34,.9,.24,.05,'Drewno')
q.block(.52,-.56,.4,.34,.03,.72,'Drewno')
for i,c in enumerate(('d9452f','f0b93a','2f74b5','f1e6d2')):
    e, f, _ = q.local(1.3+.32*i,-.2+.05*i)
    kajak(p,e,f,1.75,c,0,grunt(e,f)+.05)
siedzący(p,*q.local(-.3,-1.1)[:2],grunt(hx,hd)+.16,-1.,'c9503f')
p.draw('Na wodzie',0,0,0)

p, r = city_parts(), Random(1353)
ławki = []
for line,side,stacje in ((lewa,-1,(-52.,-43.4,-24.,-14.,-7.6)),(prawa,1,(-50.,-43.,-30.4,-16.6,-9.6,-3.4))):
    for d0 in stacje:
        s = line.przy(d0)
        x, d, a = line.at(s,side*.74)
        turn = a+(0. if side > 0 else pi)
        ławka(p,x,d,grunt(x,d)+.02,turn+pi if False else turn)
        ławki.append((x,d,turn))
        for k in range(r.choice((0,1,2))):
            e, f, _ = Działka(None,x,d,0.,turn).local(-.16+.3*k,-.02)
            siedzący(p,e,f,grunt(x,d)+.2,turn-pi/2,r.choice(lato))
for line,d0,o,shirt,back_ in ((prawa,-24.,.18,'c9503f',0),(prawa,-47.6,-.2,'3f6a8f',1),(lewa,-19.,.16,'e2ad55',1),(lewa,-57.,-.18,'5e7f63',0),(aleja,None,.1,'8d5f86',0)):
    x, d, a = line.at(9.4 if d0 is None else line.przy(d0),o)
    rower(p,x,d,grunt(x,d)+.05,a+back_*pi,shirt)
# Picnics on the meadow.
for x,d,t,c in ((8.,-21.6,.4,'c9503f'),(7.9,-13.8,-.3,'3f6a8f'),(-1.4,-43.6,.2,'e2ad55'),(12.6,-23.2,.9,'5e7f63')):
    z = grunt(x,d)+.05
    q = Działka(p,x,d,z,t)
    q.block(0,0,-.02,.95,.75,.06,c)
    q.block(0,0,-.012,.5,.77,.062,'Tynk biały')
    q.block(.1,.06,.09,.2,.14,.14,'Drewno jasne')
    for u,v,w in ((-.3,-.24,.9),(.36,.2,3.6),(-.26,.26,-.8)):
        e, f, _ = q.local(u,v)
        siedzący(p,e,f,z+.07,t+w,r.choice(lato))
for line,d0,o,m in ((lewa,-49.,.3,'5a3925'),(prawa,-35.6,-.34,'d9c9a8'),(prawa,-12.,.3,'30282a')):
    x, d, a = line.at(line.przy(d0),o)
    pies(p,x,d,grunt(x,d)+.05,a,m)
q = Działka(p,*MŁYN,0.,KU_RZECE)
for u in (-.6,.35):
    for k in range(3):
        a = k*pi/2+.5
        e, f, _ = q.local(1.25+.95+u+.29*cos(a),.35-1.8+.29*sin(a))
        siedzący(p,e,f,.58,KU_RZECE+a+pi,r.choice(lato))
p.draw('Ławki i pikniki',0,0,0)

spacer = []
for line,d0,d1,n in ((lewa,-60.,5.,17),(prawa,-60.,6.,19)):
    for i in range(n):
        d_ = d0+(d1-d0)*(i+r.uniform(.2,.8))/n
        x, d, _ = line.at(line.przy(d_),r.uniform(-.26,.26))
        spacer.append((x,d,0.,r.choice((1,2,2,2,3))))
for s in (4.6,7.6,13.2,16.4):
    x, d, _ = aleja.at(s,r.uniform(-.2,.2))
    spacer.append((x,d,0.,r.choice((1,2,3))))
strollers('Spacerowicze',7,spacer,lato,.4,ground=lambda x,d,z: grunt(x,d)+.045)
daleko = [(x,d,0.,n) for x,d,n in ((-6.7,10.4,2),(-5.9,14.6,1),(-3.4,17.,2),(4.6,9.8,2),(3.2,13.,1),(6.8,12.2,2),(10.6,15.8,2),(-6.8,12.8,3),(1.9,14.6,2))]
strollers('Spacerowicze w parku',8,daleko,lato,.38,ground=lambda x,d,z: grunt(x,d)+.05)
z_mostka = float(grunt(*nurt.at(MOSTEK,pół(MOSTEK)+.9)[:2]))+.06
def na_mostku(x, d, z):
    o = nurt.rzut(x,d)[0]
    return z_mostka+.62*(1-(2*o/5.6)**2)
strollers('Na kładce',9,[(*nurt.at(MOSTEK+e,o)[:2],0.,n) for o,e,n in ((-1.5,-.2,2),(.3,.26,1),(1.4,-.1,2))],lato,.4,ground=na_mostku)
strollers('Plac zabaw • dzieci',10,[(ZABAWA[0]+u,ZABAWA[1]+v,z_placu,n) for u,v,n in ((-.5,.5,2),(.3,-1.2,2),(1.35,-.5,1),(-1.3,-1.,1),(-1.9,1.9,2))],lato,.3)
strollers('Działkowcy',11,[(x+.3,d-1.62,0.,1) for x,d in działki[::3]]+[(x,d,0.,2) for x,d in ((-15.9,-47.6),(-16.4,-26.4),(-13.2,-17.),(-13.1,-37.5))],lato,.38,ground=lambda x,d,z: grunt(x,d)+.02)


# --- Lights ---------------------------------------------------------------------------------------------------------------

group('21  •  Latarnie')


def latarnia(p, x, d, z, h=1.05):
    lathe(p,x,d,[(z-.1,.05),(z+.07,.045),(z+.12,.025),(z+.97*h,.016)],'Żelazo',6)
    lathe(p,x,d,[(z+.95*h,.04),(z+.98*h,.075),(z+1.05*h,.086),(z+1.12*h,.066)],'Latarnia',8)
    lathe(p,x,d,[(z+1.12*h,.1),(z+1.17*h,.022)],'Żelazo',8)


p, światła = city_parts(), []
for line,side,stacje in ((lewa,1,(-58.,-50.,-42.4,-32.6,-26.,-20.,-14.,-7.4,-2.6,6.2)),(prawa,-1,(-57.,-49.6,-43.,-35.,-28.6,-21.4,-14.4,-7.4,-2.4,6.4))):
    for i,d0 in enumerate(stacje):
        x, d, _ = line.at(line.przy(d0),side*.72)
        z = grunt(x,d)
        latarnia(p,x,d,z)
        światła.append((x-.12*side,d-.06,z+.92,66.))
for i,s in enumerate((3.6,8.4,13.2,18.)):
    x, d, _ = aleja.at(s,.75)
    latarnia(p,x,d,grunt(x,d))
    światła.append((x,d-.12,grunt(x,d)+.92,58. if i%2 else 0.))
for i,s in enumerate((36.,44.,52.,60.,68.,76.)):
    x, d, _ = ulica.at(s,-1.05)
    latarnia(p,x,d,grunt(x,d),1.3)
    światła.append((x-.12,d,grunt(x,d)+1.16,76. if i%2 else 0.))
for s,o,w in ((MOSTEK,-3.,56.),(MOSTEK,3.,0.)):
    # A lamp at each end of the footbridge.
    x, d, _ = nurt.at(s-.72,o)
    z = float(grunt(*nurt.at(s,float(pół(s))+.9)[:2]))+.06
    latarnia(p,x,d,z,1.)
    światła.append((x,d-.12,z+.88,w))
p.draw('Latarnie',0,0,0)
for x,d,z,watts in światła:
    if watts:
        lamp('Park • latarnia',xyz(x,d,z),watts,.1,'ffc47c')


def reflektor(q, u, v, z, watts, cel, size=.3, tint='ffcf98'):
    lamp('Reflektor',xyz(*q.local(u,v,z)),watts,size,tint,xyz(*q.local(*cel))).visible_glossy = False


for v0 in (0.,ROZSTAW):
    q = tor(None,v0)
    for u,cel,watts in ((-PRZĘSŁO/2,(-PRZĘSŁO/2,-1.,2.8),70.),(PRZĘSŁO/2,(PRZĘSŁO/2,-1.,2.8),70.)):
        x, d, _ = q.local(u,-2.3)
        reflektor(q,u,-2.3,max(.2,grunt(x,d)+.25),watts if v0 == 0. else .7*watts,cel)
    for c in (-PRZĘSŁO,0.,PRZĘSŁO) if v0 == 0. else (-PRZĘSŁO,PRZĘSŁO):
        # The vaults, from below.
        reflektor(q,c+1.7*(1 if c <= 0 else -1),0.,.35,56.,(c-.4,0.,4.4),.25)
q = tor(None,0.)
for u in (-5.8,5.8):
    # Two soft floodlights from the meadow for the spandrels.
    x, d, _ = q.local(u,-9.)
    reflektor(q,u,-9.,grunt(x,d)+1.3,200.,(1.06*u,-1.,3.7),.45)
q = Działka(None,*MŁYN,0.,KU_RZECE)
reflektor(q,-.2,-3.6,.25,70.,(0.,-1.5,1.7))
reflektor(q,-2.7,-1.6,-.4,26.,(-1.6,-.4,.3),.2)
lamp('Młyn • taras',xyz(*q.local(2.1,-1.3,1.02)),22.,.12,'ffc98a')
lamp('Scena',xyz(WIDOWNIA[0]+.9,WIDOWNIA[1]-.9,1.62),60.,.2,'ffd9a8',xyz(WIDOWNIA[0]-.1,WIDOWNIA[1]+.1,0.)).visible_glossy = False
lamp('Widownia',xyz(WIDOWNIA[0]-2.4,WIDOWNIA[1]+1.6,1.9),34.,.2,'ffc98a').visible_glossy = False
x, d = ZAMEK
for u,v,watts,cel in ((-3.6,-7.4,120.,(-2.4,-2.,3.)),(1.2,-7.4,110.,(1.4,-1.6,2.8)),(5.6,-6.2,110.,(3.,-2.,4.6))):
    q = Działka(None,x,d,0.,.42)
    reflektor(q,u,v,1.5,watts,cel,.4)

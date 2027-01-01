"""Granada • from the white houses of the Albaicín across the Darro to the Alhambra.

The camera looks south-south-east, bearing 160 degrees, from above the Mirador de San Nicolás.
Everything on the ridge keeps its order and is turned as that viewpoint sees it: the Generalife,
Comares and the Nasrid palaces, Charles V, the Alcazaba with the Vela tower, then the cathedral
and the Vega. Distances along the ridge are drawn together. The Sierra Nevada stands 19 degrees
too far to the right, which brings Mulhacén and Veleta in behind the palaces.
"""
from bisect import bisect
from functools import lru_cache
from math import atan2, copysign, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

from city_plots import Plots
from civic import frieze, lathe, saloon, strollers, tyre_offset
from hillside import TreeSpan, aim_camera, color, foliage, lamp, leaves, lighting, material, mesh, surface, xyz

pitch, distance, target = 11.6, 232., 3.9
aim_camera(xyz(0,-distance*cos(radians(pitch)),target+distance*sin(radians(pitch))),pitch,480.)
sc['orbit_target'] = tuple(xyz(0,0,target))
import backdrop as bd

bd.air(evening='c4a0b4')
lens = bd.Lens()


def smooth(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


# --- Lines on the map --------------------------------------------------------------------

class Senda:
    """A rounded polyline by arc length. Offsets are metres to the right of it."""
    def __init__(self, points, rounds=3):
        for _ in range(rounds):
            points = ([points[0]]+[(a+t*(u-a),b+t*(v-b)) for (a,b),(u,v) in zip(points,points[1:])
                                   for t in (.25,.75)]+[points[-1]])
        self.p, self.s = points, [0.]
        for (a,b),(u,v) in zip(points,points[1:]):
            self.s.append(self.s[-1]+hypot(u-a,v-b))
        self.length = self.s[-1]

    def at(self, s, u=0.):
        """The point (x, d) and the bearing at station s."""
        i = min(max(bisect(self.s,s)-1,0),len(self.p)-2)
        def heading(j):
            (a,b),(c,d) = self.p[max(0,j-1)],self.p[min(len(self.p)-1,j+1)]
            return atan2(d-b,c-a)
        (a,b),(c,d) = self.p[i],self.p[i+1]
        t = (s-self.s[i])/(self.s[i+1]-self.s[i])
        h = heading(i)+(heading(i+1)-heading(i))*t
        return a+t*(c-a)+u*sin(h), b+t*(d-b)-u*cos(h), h

    @lru_cache(None)
    def near(self, x, d):
        """Signed offset and station of the nearest point. The line runs on beyond its last point."""
        best = 1e9, 0., 0.
        for i,((a,b),(u,v)) in enumerate(zip(self.p,self.p[1:])):
            n = self.s[i+1]-self.s[i]
            p, q = (u-a)/n, (v-b)/n
            t = min(n if i < len(self.p)-2 else 1e9,max(0.,(x-a)*p+(d-b)*q))
            r = hypot(x-a-t*p,d-b-t*q)
            if r < best[0]:
                best = r, copysign(r,(x-a)*q-(d-b)*p), self.s[i]+t
        return best[1:]

    def station(self, x):
        """Arc length where the line reaches an x."""
        return next(s for (a,_),s in zip(self.p,self.s) if a >= x)


# The Darro runs from the upper left to Plaza Nueva. The other line is the brow of the Alhambra hill.
RIO = Senda([(-62,25),(-46,14),(-30,1.),(-22,-5.),(-15,-9.2),(-8,-11.2),(0,-12.2),(7,-12.9),(13,-13.),(19,-12.6)])
CEJA = Senda([(-13.6,30),(-14.6,20),(-15.4,13.),(-14.8,7.),(-13.2,3.6),(-11.4,1.9),(-9.6,.7),(-7.6,-.3),(-5.6,-1.5),(-3.4,-2.6),
              (-.9,-4.1),(2.,-5.),(4.6,-5.9),(6.8,-6.1),(8.1,-4.7),(8.7,-1.5),(8.8,5.),(8.6,14.),(8.,24.),(7.,46.)])


def cauce(x):
    """Half the width of the river: open at the Paseo de los Tristes, a narrow channel in the town."""
    return .62+.4*smooth((-2.5-x)/4)


def orilla(x):
    """Level of the street along the river, which falls towards the city."""
    return 2.2*smooth((-10-x)/55)


@lru_cache(None)
def monte(x, d):
    """The Alhambra hill: a plateau behind the walls, a steep wooded slope below them."""
    z = 4.35+.5*smooth((-10-x)/6)-.55*smooth((d+1)/9)-.2*smooth((x-3)/4)-7.*smooth((d-17)/18)
    z -= 3.6*smooth((d-3)/9)*smooth((x-3)/4)   # the valley of the Sabika behind the Alcazaba
    e, low = CEJA.near(x,d)[0], orilla(x)
    if e <= 0:
        return z
    r = max(.05,-RIO.near(x,d)[0]-cauce(x)-.6)
    w = min(e+r,10.-6.3*smooth((x-5)/4.5))
    if e > w:
        return low-.3*(e-w)*smooth((d+5)/3)
    z = low+(z-low)*(1-e/w)**1.75
    # Tajo de San Pedro. Two converging faces break through the wooded
    # slope. Cut narrow gullies along the fall line of the conglomerate.
    q = x-1.4-.112*(e-1.)
    if abs(q)>2.62 or e>4.4:
        return z
    exposed = 1.-smooth((abs(q)-1.481)/1.139)
    lip = .562+.513*abs(q)+.05*sin(7.*q)+.026*sin(19.*q)
    cut = smooth((e-lip)/.767)*(1.-smooth((e-1.85)/2.55))
    line = q+.063*sin(3.8*e+q)
    rough = .081*sin(7.81*line)+.09*sin(17.56*line)+.062*cos(4.*e+3.1*q)
    return z+exposed*(rough*smooth((e-.41)/.446)-cut*(1.516-.27*abs(q)))


@lru_cache(None)
def cerro(x, d):
    """The slopes of the Generalife and the Cerro del Sol on the left."""
    q = max(0.,-RIO.near(x,d)[0]-cauce(x)-.6)
    z = 4.5*(1-exp(-(q/14.)**1.5))+1.*exp(-((x+21)/6)**2-((d-29)/6)**2)-.3*max(0.,d-29)
    return orilla(x)+z*smooth((-12.4-x)/5.5)


def ladera(x, d):
    """The Albaicín climbs gently towards the viewer, Sacromonte rises on the left."""
    u = RIO.near(x,d)[0]
    z = orilla(x)+(.065*min(27.,max(0.,u-3.))+.018*max(0.,u-30.))*(1-.8*smooth((x-9)/16))
    return z+4.4*exp(-((x+38)/11)**2-((d+15)/12)**2)+1.3*exp(-((x+.6)/10)**4-((d+47)/6.5)**2)


def suelo(x, d):
    return ladera(x,d) if RIO.near(x,d)[0] > 0 else max(monte(x,d),cerro(x,d))


def steps(a, b, step):
    n = max(1,round((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def banda(b, senda, stations, section, mat):
    """Sweep a cross-section of (offset, height) along a line. Offsets may be functions of x, heights of (x, d)."""
    rows = []
    for s in stations:
        rows.append([])
        for u,z in section:
            x, d, _ = senda.at(s,u(senda.at(s)[0]) if callable(u) else u)
            rows[-1].append((x,d,z(x,d) if callable(z) else z))
    for p,q in zip(rows,rows[1:]):
        for k in range(len(section)-1):
            b.face([p[k],p[k+1],q[k+1],q[k]],mat)


# --- Materials ---------------------------------------------------------------------------

city_bond(surface('Tapial','da9d6c',.9,texture=('a9694a',(.8,.8,1.9),.035)))
surface('Tapial claro','e4b589',.9,texture=('c48f64',(1.3,1.3,2.6),.03))
city_bond(surface('Ladrillo','bd7a54',.86,texture=('96563b',(1.6,1.6,1.6),.02)))
city_bond(surface('Sillar','e2c79c',.8,texture=('c4a273',(1.1,1.1,1.6),.02)),True)
surface('Solado','c3a078',.9,texture=('a17e5b',(2.4,2.4,2.4),.01))
surface('Alberca','4b8f8c',.08,.3,('2f6a6c',(1.2,1.2,1.2),.004))
CAL = [surface('Cal '+a,a,.85,texture=(b,(1.2,1.2,1.7),.006)) for a,b in
       (('fbf7ee','ebe1d0'),('f5eddf','e0d3bd'),('f0e4cf','d8c6aa'),('ecd6b2','d2b78e'),('e6bf97','cd9f76'),('dba98b','bf8a6e'))]
TEJA = [city_bond(surface('Teja '+a,a,.84,texture=(b,(1.7,1.7,1.7),.025)),course=.038)
        for a,b in (('bf8c65','845e45'),('ab7956','714f3b'),('cda077','946d4f'),('94705a','634b41'),('b57857','7d5340'))]
city_bond(surface('Teja azul','4f8a94',.4,.1,texture=('2f5c68',(1.7,1.7,1.7),.02)),course=.05)
city_paving(surface('Empedrado','b9ab98',.9,texture=('958672',(1.9,1.9,1.9),.012)),.4,.3,.2)
city_paving(surface('Losa','d3c3a8',.86,texture=('b3a084',(2.2,2.2,2.2),.008)),.5,.36,-.05)
surface('Hierba','7f8a4b',.92,texture=('576435',(1.5,1.5,1.5),.05))
surface('Tierra','8f6d4b',.95,texture=('6b4f35',(2.4,2.4,2.4),.03))
surface('Albero','d9bd8b',.92,texture=('b99a69',(2.2,2.2,2.2),.012))
city_bond(surface('Mampuesto','b3a084',.9,texture=('86745c',(2.2,2.2,2.2),.03)),True)


def talud(name, light, dark, under, leaf):
    """Ochre conglomerate where the slope is steep, undergrowth everywhere else."""
    mat = surface(name,light,.92,texture=(dark,(1.4,1.4,2.8),.08))
    nt = mat.node_tree
    new, link = nt.nodes.new, nt.links.new
    bs = nt.nodes['Principled BSDF']
    bare = bs.inputs['Base Color'].links[0].from_socket
    geo, axes, noise = new('ShaderNodeNewGeometry'), new('ShaderNodeSeparateXYZ'), new('ShaderNodeTexNoise')
    link(geo.outputs['Normal'],axes.inputs[0])
    noise.inputs['Scale'].default_value = 1.3
    noise.inputs['Detail'].default_value = 4.
    link(geo.outputs['Position'],noise.inputs['Vector'])
    field = new('ShaderNodeMath')
    field.operation = 'MULTIPLY_ADD'
    link(noise.outputs[0],field.inputs[0])
    field.inputs[1].default_value = .5
    link(axes.outputs[2],field.inputs[2])
    share = new('ShaderNodeMapRange')
    share.inputs['From Min'].default_value, share.inputs['From Max'].default_value = .9,1.05
    link(field.outputs[0],share.inputs[0])
    grass = new('ShaderNodeValToRGB')
    a, b = grass.color_ramp.elements
    a.position, b.position, a.color, b.color = .35,.65,color(under),color(leaf)
    link(noise.outputs[0],grass.inputs[0])
    blend = new('ShaderNodeMixRGB')
    for s,v in zip(blend.inputs,(share.outputs[0],bare,grass.outputs[0])):
        link(v,s)
    link(blend.outputs[0],bs.inputs['Base Color'])


talud('Ladera','c79a69','93683f','505c2e','7f8347')
surface('Tajo • sol','d8ab82',.92,texture=('925f42',(2.47,1.84,8.6),.071))
surface('Tajo • sombra','c99c76',.93,texture=('835338',(2.47,1.84,8.6),.071))
plots = Plots()

group('10  •  Terreno y Darro')


def malla(name, xs, ds, height, keep, mat, zone=None):
    """A ground mesh on the crossings of two lists of coordinates."""
    index, vs, fs = {}, [], []
    for i,x in enumerate(xs):
        for j,d in enumerate(ds):
            if keep(x,d):
                index[i,j] = len(vs)
                vs.append(xyz(x,d,height(x,d)))
    ids = []
    for (i,j),k in index.items():
        q = index.get((i+1,j)),index.get((i+1,j+1)),index.get((i,j+1))
        if None not in q:
            fs.append((k,*q))
            if zone:
                ids.append(zone((xs[i]+xs[i+1])*.5,(ds[j]+ds[j+1])*.5))
    return mesh(name,vs,fs,mat,True,ids)


def tajo(x,d):
    if not (-1.3<x<4.3 and -9.4<d<-4.1):
        return 0
    e = CEJA.near(x,d)[0]
    q = x-1.4-.33*(e-1.)+.136*sin(5.*e)
    if .559+.487*abs(q)+.091*sin(8.3*q)<e<3.46+.24*sin(3.83*q) and abs(q)<1.97:
        return 1 if q<0. else 2
    return 0


agua = lambda x,d: orilla(x)-.7+.5*smooth((-2.5-x)/1.6)
ancho = lambda x,d: abs(x) < min(66.,lens.reach(d)+5)
malla('Road bed',steps(-66,66,1.1),steps(-94,30,1.1),
      lambda x,d: ladera(x,d) if RIO.near(x,d)[0] > cauce(x)+.75 else agua(x,d)-.5,
      lambda x,d: ancho(x,d) and RIO.near(x,d)[0] > -1.2,'Empedrado')
malla('Castle hill',steps(-66,-17,1.1)[:-1]+steps(-17,-2,.5)[:-1]+steps(-2,5,.145)+steps(5,12.,.5)[1:]+steps(12.,48,1.2)[1:],
      steps(-15,-9,.5)[:-1]+steps(-9,-4,.135)+steps(-4,8,.5)[1:]+steps(8,40,1.)[1:],
      lambda x,d: max(monte(x,d),cerro(x,d)) if RIO.near(x,d)[0] < -cauce(x)-.45 else agua(x,d)-.5,
      lambda x,d: ancho(x,d) and RIO.near(x,d)[0] < 1.2 and (x < 14 or d < 1),
      ['Ladera','Tajo • sol','Tajo • sombra'],tajo)

wasser = material('Fjord')
bs = wasser.node_tree.nodes['Principled BSDF']
ramp = bs.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2b5048'),color('6f9a80')
bs.inputs['Roughness'].default_value = .16
fin = RIO.station(14.2)
curso = steps(0.,fin,1.1)
nivel = lambda h: lambda x,d: orilla(x)+h
orla = lambda k,o: lambda x: k*(cauce(x)+o)
b = city_parts()
banda(b,RIO,curso,[(orla(-1,.04),agua),(0.,agua),(orla(1,.04),agua)],'Fjord')
b.draw('Darro',0,0,0)
b = city_parts()
banda(b,RIO,curso,[(orla(-1,.18),nivel(-.3)),(orla(-1,.18),nivel(.2)),(orla(-1,0.),nivel(.2)),(orla(-1,0.),nivel(-1.3))],'Mampuesto')
pretil = lambda x,d: orilla(x)+.03+.17*smooth((x+4.6)/.8)
banda(b,RIO,curso,[(orla(1,0.),nivel(-1.3)),(orla(1,0.),pretil),(orla(1,.16),pretil),(orla(1,.16),nivel(-.2))],'Mampuesto')
b.draw('Pretil del Darro',0,0,0)
b = city_parts()
banda(b,RIO,steps(0.,RIO.station(14.4),1.1),[(orla(1,.15),nivel(.02)),(2.7,nivel(.05)),(2.7,nivel(-.3))],'Losa')
b.draw('Carrera del Darro',0,0,0)


# --- Walls, roofs and openings -----------------------------------------------------------

def giro(x, d, a, z=0.):
    """From the axes of a building to the scene."""
    c, s = cos(a), sin(a)
    return lambda u,v,h=0.: (x+u*c-v*s,d+u*s+v*c,z+h)


def caja(b, P, u0, u1, v0, v1, z0, z1, mat, tapa=True):
    e = (u0,v0),(u1,v0),(u1,v1),(u0,v1)
    for p,q in zip(e,e[1:]+e[:1]):
        b.face([P(*p,z0),P(*q,z0),P(*q,z1),P(*p,z1)],mat)
    if tapa:
        b.face([P(*p,z1) for p in e],mat)


def cubierta(b, P, a, q, h, alza, mat, faldon=None, vuelo=.09, u=0., v=0.):
    """Tiles over a plan of 2a x 2q with the ridge along u. faldon is the run of the hips, 0 makes gables."""
    faldon = min(a,q) if faldon is None else min(a,faldon)
    y, top = h-vuelo*alza/q, h+alza
    e, ax, qx = (a-faldon if faldon else a+.05), a+(vuelo if faldon else .05), q+vuelo
    R = lambda i,j,z: P(u+i,v+j,z)
    for s in (1,-1):
        ridge = [R(s*e,0,top),R(-s*e,0,top)] if e > .02 else [R(0,0,top)]
        b.face([R(-s*ax,-s*qx,y),R(s*ax,-s*qx,y)]+ridge,mat)
        if faldon:
            b.face([R(s*ax,-s*qx,y),R(s*ax,s*qx,y),R(s*e,0,top)],mat)


def vano(b, P, a, q, lado, u, z, w, h, mat, arco=False, marco=None, g=.03, o=.012):
    """An opening on side 0 (front), 1 (right), -1 (left) or 2 (back) of a plan of 2a x 2q."""
    def ort(i, j, k):
        return {0:P(i,-q-k,j),1:P(a+k,i,j),-1:P(-a-k,-i,j),2:P(-i,q+k,j)}[lado]
    def forma(e):
        r = w/2+e
        if not arco:
            return [(-r,-e),(r,-e),(r,h+e),(-r,h+e)]
        return [(-r,-e),(r,-e),(r,h-w/2),(.7*r,h-w/2+.7*r),(0,h-w/2+r),(-.7*r,h-w/2+.7*r),(-r,h-w/2)]
    if marco:
        b.face([ort(u+i,z+j,o) for i,j in forma(g)],marco)
        o += .012
    b.face([ort(u+i,z+j,o) for i,j in forma(0.)],mat)


def almena(b, x, y, z, a, mat, w=.17, t=.13, h=.15):
    """A merlon with its pointed cap."""
    c, s = cos(a), sin(a)
    q = [(x+u*c-v*s,y+u*s+v*c) for u,v in ((-w/2,-t/2),(w/2,-t/2),(w/2,t/2),(-w/2,t/2))]
    b.add([(*p,z-.02) for p in q]+[(*p,z+h) for p in q]+[(x,y,z+h+.6*w)],
          [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,8),(5,6,8),(6,7,8),(7,4,8)],mat)


def torre(b, w, l, alto, hondo, mat='Tapial', paso=.31, x=0., y=0., pretil=.16, almenas=True):
    """A square tower, slightly battered, with a terrace behind its merlons. Its base goes hondo below 0."""
    a, q, g, e, top = w/2, l/2, .02*(alto+hondo), .13, alto+pretil
    plan = lambda k: [(x-a+k,y-q+k),(x+a-k,y-q+k),(x+a-k,y+q-k),(x-a+k,y+q-k)]
    lo, hi, inn = plan(-g), plan(0.), plan(e)
    for i in range(4):
        j = (i+1)%4
        b.face([(*lo[i],-hondo),(*lo[j],-hondo),(*hi[j],top),(*hi[i],top)],mat)
        b.face([(*hi[i],top),(*hi[j],top),(*inn[j],top),(*inn[i],top)],mat)
        b.face([(*inn[j],alto),(*inn[i],alto),(*inn[i],top),(*inn[j],top)],mat)
        if almenas:
            p, r = plan(e/2)[i], plan(e/2)[j]
            n = max(2,round(hypot(r[0]-p[0],r[1]-p[1])/paso))
            for k in range(n):
                almena(b,p[0]+(r[0]-p[0])*k/n,p[1]+(r[1]-p[1])*k/n,top,i*pi/2,mat)
    b.face([(*p,alto) for p in inn],'Solado')


def lienzo(b, puntos, corona, mat='Tapial', espesor=.26, almenas=True, hondo=.5, paso=.31):
    """A curtain wall along (x, d) points, its outer face to the right, founded in the slope."""
    for (a,c),(u,v) in zip(puntos,puntos[1:]):
        n = hypot(u-a,v-c)
        e = (u-a)/n, (v-c)/n
        f = e[1], -e[0]
        top = lambda t: corona(a+e[0]*t,c+e[1]*t) if callable(corona) else corona
        m = max(1,round(n/.6))
        rows = []
        for i in range(m+1):
            t = n*i/m
            x, d = a+e[0]*t, c+e[1]*t
            foot = min(suelo(x,d),suelo(x+.3*f[0],d+.3*f[1]))-hondo
            z, g = top(t), .02*(top(t)-foot)
            rows.append([(x+g*f[0],d+g*f[1],foot),(x,d,z),(x-espesor*f[0],d-espesor*f[1],z),
                         (x-espesor*f[0],d-espesor*f[1],z-.7)])
        for p,q in zip(rows,rows[1:]):
            for k in range(3):
                b.face([p[k],q[k],q[k+1],p[k+1]],mat)
        m = max(1,round(n/paso)) if almenas else 0
        for i in range(m):
            t = n*(i+.5)/m
            almena(b,a+e[0]*t-.07*f[0],c+e[1]*t-.07*f[1],top(t),atan2(e[1],e[0]),mat)


def pabellon(b, x, d, a, w, l, z, h, alza, muro=0, teja=0, faldon=None, huecos=(), hondo=1.):
    """A tiled hall. huecos are rows of (side, count, height, width, high, material, arched)."""
    P, A, Q = giro(x,d,a,z), w/2, l/2
    muro = CAL[muro] if isinstance(muro,int) else muro
    caja(b,P,-A,A,-Q,Q,-hondo,h,muro,False)
    cubierta(b,P,A,Q,h,alza,TEJA[teja],faldon)
    for k in (1,-1) if faldon == 0 else ():
        b.face([P(k*A,-k*Q,h),P(k*A,k*Q,h),P(k*A,0,h+alza-.02)],muro)
    for lado,n,y,ww,hh,mat,arco in huecos:
        largo = w if lado in (0,2) else l
        for i in range(n):
            vano(b,P,A,Q,lado,((i+.5)/n-.5)*largo,y,ww,hh,mat,arco)
    return P


group('11  •  Murallas de la Alhambra')
b = city_parts()
lienzo(b,[(-14.0,18.),(-14.6,13.),(-14.3,9.),(-13.4,5.4),(-12.2,3.),(-11.4,1.7)],lambda x,d: monte(x,d)+.75)
lienzo(b,[(-5.7,-1.4),(-3.6,-2.7),(-1.9,-3.1),(-.3,-3.7)],lambda x,d: 5.05)
lienzo(b,[(-.1,-4.1),(2.6,-4.9),(4.7,-5.7),(6.7,-5.9),(7.9,-4.6),(8.4,-1.8),(8.5,2.),(8.4,8.)],lambda x,d: 4.75)
lienzo(b,[(1.4,-2.9),(3.,-3.4),(4.6,-3.8)],6.)
lienzo(b,[(6.4,-1.6),(4.8,.3),(2.4,1.2)],5.7)
lienzo(b,[(2.2,1.2),(1.5,.4),(1.2,-1.6)],6.2)
b.draw('Murallas',0,0,0)


def alzar(name, x, d, a, w, l, techo, mat='Tapial', huecos=(), **more):
    """One of the towers in the wall. techo is the level of its terrace."""
    b = city_parts()
    z = suelo(x,d)
    P = giro(0,0,0)
    torre(b,w,l,techo-z,1.6,mat,**more)
    for lado,u,y,ww,hh,m,arco in huecos:
        # The lower openings sit further out on the battered base.
        vano(b,P,w/2,l/2,lado,u,y-z,ww,hh,m,arco,marco='Ladrillo' if w>1.6 else None,
             g=.041,o=.018+.02*(techo+.16-y))
    if w>1.6:
        agujales(b,w,l,techo-z)
    b.draw(name,x,d,z,a)
    return z


def agujales(b,w,l,h):
    """Short horizontal runs of putlog holes, following the batter of the tower."""
    p = giro(0,0,0)
    for side,width in ((0,w),(1,l),(-1,l)):
        n = max(3,round(width/.285))
        for row in range(7):
            z = h-.197-.504*row
            if z<.122:
                break
            for k in range(n):
                u = ((k+.5)/n-.5)*width
                if .117 < abs(u) < .34 or (7*row+3*k+side)%6==0:
                    continue
                vano(b,p,w/2,l/2,side,u,z,.048,.039,'Tierra',o=.011+.02*(h+.16-z))


for name,x,d,a,w,l,techo in (('Torre de los Picos',-14.6,10.4,-.3,1.05,1.,6.7),
                             ('Torre del Cadí',-14.3,15.2,-.3,.8,.7,6.5),
                             ('Torre de Mohamed',-1.9,-2.7,-.36,1.05,1.,6.15),
                             ('Torre de los Hidalgos',2.0,-3.1,-.2,.74,.6,6.45),
                             ('Torre de la Pólvora',3.3,-3.45,-.2,.7,.6,6.4),
                             ('Torre Quebrada',1.5,.1,-.2,1.2,1.3,7.),
                             ('Torre Adarguera',3.3,1.1,-.2,1.1,1.1,6.8),
                             ('Puerta de las Armas',3.6,-5.3,-.24,1.3,1.1,5.7)):
    alzar(name,x,d,a,w,l,techo,huecos=((0,0.,techo-.75,.12,.3,'reveal',True),))

# The keep, the round bastion at its foot and the watch tower.
alzar('Torre del Homenaje',.75,-2.4,-.22,1.85,1.85,7.95,huecos=((0,-.4,7.2,.13,.3,'reveal',True),(0,.4,7.2,.13,.3,'reveal',True),
      (0,0.,6.2,.13,.3,'reveal',True),(1,0.,7.2,.13,.3,'reveal',True),(1,0.,6.1,.13,.3,'reveal',True)))
b = city_parts()
lathe(b,0,0,[(-2.,.82),(1.2,.72),(1.36,.72),(1.36,.58),(1.2,.58)],'Tapial claro',16)
b.draw('Torre del Cubo',-.35,-3.9,4.2,0)
VELA = 5.4,-3.7,-.16
alzar('Torre de la Vela',*VELA,2.56,2.56,7.9,huecos=[(f,u,y,.14,.34,'reveal',True) for f in (0,1) for u,y in ((-.62,7.),(.62,7.),(0.,6.1),(0.,5.2))])

group('12  •  Palacios nazaríes')
COMARES = -7.6,-.6,-.56
b = city_parts()
torre(b,3.05,2.75,4.1,3.6,paso=.3)
agujales(b,3.05,2.75,4.1)
for f in (-1,0,1,2):
    half = 1.375 if f%2 else 1.525
    for u in (-.92,0.,.92):
        k = u*half/1.525
        for s in ((-.13,.13) if u == 0 else (0.,)):
            vano(b,giro(0,0,0),1.525,1.375,f,k+s,.62,.2 if u == 0 else .3,.62,'honey' if u == 0 else 'curtain',True,'stone',.045,.075)
    for i in range(5):
        vano(b,giro(0,0,0),1.525,1.375,f,(i-2)*.27,1.72,.12,.28,'reveal',True,o=.06)
    for u in (-.75,.75):
        vano(b,giro(0,0,0),1.525,1.375,f,u,2.82,.12,.24,'reveal',o=.05)
b.draw('Torre de Comares',*COMARES[:2],4.35,COMARES[2])

b = city_parts()
A = COMARES[2]
C = giro(*COMARES)
arcos = lambda n,y=.5,lado=0: (lado,n,y,.13,.32,'reveal',True)
ven = lambda n,y,lado=0: (lado,n,y,.13,.2,'smoke',False)
for u,v,w,l,h,alza,muro,teja,huecos in (
        (.3,2.0,3.3,1.0,1.75,.34,3,1,()),                                  # Sala de la Barca
        (-1.3,4.3,.9,3.6,1.35,.26,1,0,()),(2.0,4.3,.9,3.6,1.35,.26,1,2,()),  # wings of the Myrtles
        (3.15,.75,2.2,1.5,1.5,.36,1,0,(ven(4,.85),ven(4,.35),ven(3,.8,1))),   # Mexuar
        (4.4,1.7,1.6,1.9,1.15,.3,2,3,(ven(3,.6),ven(3,.6,1))),
        (5.4,.9,2.4,.55,.75,.18,1,2,(arcos(8,.12),)),                        # gallery of Machuca
        (-2.75,.35,2.6,.62,1.35,.2,2,1,(arcos(7,.85),ven(5,.35))),            # rooms of Charles V
        (-3.4,2.5,2.2,2.0,1.45,.42,1,0,(ven(3,.9),)),                        # Dos Hermanas
        (-5.2,3.3,2.0,1.6,1.1,.34,3,2,(ven(3,.5),))):
    x, d, _ = C(u,v)
    pabellon(b,x,d,A,w,l,monte(x,d),h,alza,muro,teja,huecos=huecos)
x, d, _ = C(-3.4,2.5)
lathe(b,x,d,[(6.0,.5),(6.45,.5)],CAL[1],8)
lathe(b,x,d,[(6.42,.6),(6.8,.04)],TEJA[1],8)
b.draw('Palacios nazaríes',0,0,0)


def mirador(name, x, d, a, w, l, techo, mat='Tapial', alza=.34, arcos=3):
    """A tower that ends in an open gallery under a tiled roof."""
    b, z = city_parts(), monte(x,d)
    P, h = giro(0,0,0), techo-z
    g = .05
    caja(b,P,-w/2-g,w/2+g,-l/2-g,l/2+g,-1.8,h-.52,mat)
    caja(b,P,-w/2,w/2,-l/2,l/2,h-.52,h,CAL[2],False)
    for f in (-1,0,1):
        largo = w if f == 0 else l
        for i in range(arcos):
            vano(b,P,w/2,l/2,f,((i+.5)/arcos-.5)*(largo-.08),h-.42,.66*largo/arcos,.36,'amber' if i == 1 and f == 0 else 'reveal',True)
    vano(b,P,w/2+g,l/2+g,0,0.,h-1.15,.14,.3,'reveal',True)
    cubierta(b,P,w/2,l/2,h,alza,TEJA[1])
    b.draw(name,x,d,z,a)


mirador('Peinador de la Reina',-11.3,1.35,-.5,.95,.95,6.55)
mirador('Torre de Machuca',-3.75,-2.55,-.45,1.1,1.05,5.95)
mirador('Torre de las Damas',-13.15,5.1,-.55,1.05,1.05,6.5,'Tapial claro')

group('13  •  Palacio de Carlos V')
b = city_parts()
S, H = 5.9, 2.35
P = giro(0,0,0)
caja(b,P,-S/2,S/2,-S/2,S/2,-1.,H,'Sillar',False)
for z,k,h in ((.06,.08,.18),(1.12,.05,.1),(1.24,.07,.05),(H-.06,.08,.12),(H+.03,.13,.08)):
    for f in range(4):
        q = giro(0,0,f*pi/2)
        caja(b,q,-S/2-k,S/2+k,-S/2-k,-S/2+.1,z-h/2,z+h/2,'stone' if h < .1 else 'Sillar')
n = 15
for f in range(4):
    q = giro(0,0,f*pi/2)
    for i in range(n+1):
        u = (i/n-.5)*(S-.16)
        caja(b,q,u-.055,u+.055,-S/2-.035,-S/2,.15,1.07,'Sillar',False)
        caja(b,q,u-.045,u+.045,-S/2-.045,-S/2,1.27,H-.12,'stone',False)
    for i in range(n):
        u = ((i+.5)/n-.5)*(S-.16)
        for z,h in ((.3,.34),(.78,.17),(1.4,.38),(1.95,.17)):
            vano(b,P,S/2,S/2,(0,1,2,-1)[f],u,z,.17,h,'smoke' if h < .2 else ('cool','curtain','cool','amber')[(3*i+f)%4],h < .2,'stone',.02)
# The roof slopes from the square outside to the round court.
R, K, m = 1.92, 2.45, 48
for i in range(m):
    a0, a1 = tau*i/m, tau*(i+1)/m
    def borde(a, r, square=False):
        t = r/max(abs(cos(a)),abs(sin(a))) if square else r
        return t*cos(a), t*sin(a)
    out = [borde(a,S/2+.1,True) for a in (a0,a1)]
    mid = [borde(a,K) for a in (a0,a1)]
    inn = [borde(a,R) for a in (a0,a1)]
    b.face([(*out[0],H+.07),(*out[1],H+.07),(*mid[1],H+.36),(*mid[0],H+.36)],TEJA[2])
    b.face([(*mid[0],H+.36),(*mid[1],H+.36),(*inn[1],H+.12),(*inn[0],H+.12)],TEJA[0])
    b.face([(*inn[1],0),(*inn[0],0),(*inn[0],H+.12),(*inn[1],H+.12)],'Sillar')
lathe(b,0,0,[(H-.12,1.5),(H+.1,1.5),(H+.1,1.94)],'stone',m,caps=False)
for i in range(32):
    a = tau*(i+.5)/32
    b.vertical(1.5*cos(a),1.5*sin(a),1.1,H-.1,.045,'stone',.04,n=6)
b.draw('Palacio de Carlos V',-2.5,8.2,3.85,-.55)
plots.reserve(-2.5,8.2,6.4,6.4,-.55,fixed=True)

# Santa María de la Alhambra, its brick tower under a slate spire.
b = city_parts()
pabellon(b,0,0,0,3.4,2.1,0,2.1,.5,3,1,huecos=(ven(4,1.3),))
pabellon(b,.2,-.0,pi/2,3.,1.3,0,2.3,.42,3,0)
caja(b,P,-1.05,-.25,-1.75,-.95,-1.,3.35,'Ladrillo')
for z in (1.7,2.5,3.35):
    caja(b,P,-1.1,-.2,-1.8,-.9,z-.03,z+.03,'stone')
for f in (-1,0,1):
    for u in (-.16,.16):
        vano(b,giro(-.65,-1.35,0),.4,.4,f,u,2.65,.16,.46,'reveal',True)
lathe(b,-.65,-1.35,[(3.36,.56),(3.5,.4),(4.35,.02)],'slate',8,pi/8)
b.draw('Santa María de la Alhambra',.9,13.6,3.7,-.5)

group('14  •  Generalife')
b = city_parts()
GEN = -16.3,15.5,.24
G = giro(*GEN)
ztg = suelo(*GEN[:2])+.1
galeria = lambda n: ((0,n,.12,.2,.42,'reveal',True),)
for u,v,w,l,h,alza,huecos in ((-2.7,.2,1.5,1.3,1.5,.34,((0,5,.1,.17,.42,'reveal',True),(0,5,.95,.13,.26,'smoke',False),(1,3,.95,.13,.26,'smoke',False))),
                              (-2.9,.35,.8,.8,2.15,.3,((0,3,1.72,.16,.28,'reveal',True),(1,3,1.72,.16,.28,'reveal',True))),
                              (.1,-.25,4.2,.5,.78,.14,galeria(13)),(.1,-.3,.72,.72,1.15,.24,((0,3,.75,.15,.26,'reveal',True),)),
                              (.1,1.5,4.2,.6,.95,.18,((0,11,.55,.1,.2,'smoke',False),)),
                              (2.8,.2,1.3,1.5,1.3,.32,((0,4,.12,.17,.4,'reveal',True),(0,4,.82,.13,.24,'smoke',False),(1,3,.8,.13,.24,'smoke',False)))):
    x, d, _ = G(u,v)
    pabellon(b,x,d,GEN[2],w,l,ztg,h,alza,0,0 if u else 2,huecos=huecos,hondo=1.6)
b.draw('Generalife',0,0,0)
plots.reserve(*GEN[:2],7.6,3.6,GEN[2],fixed=True)

b = city_parts()
torre(b,1.1,.9,.8,.6,'Tapial claro',almenas=False)
P = giro(0,0,0)
caja(b,P,-1.5,-.5,-.25,-.05,-.5,.5,'Tapial claro')
caja(b,P,.5,1.3,.1,.3,-.5,.38,'Tapial claro')
vano(b,P,.55,.45,0,0.,.1,.24,.46,'reveal',True,o=.04)
b.draw('Silla del Moro',-20.6,28.2,suelo(-20.6,28.2),.2)
plots.reserve(-20.6,28.2,4.,2.,.2,fixed=True)
b = city_parts()
x, d = -9.4,12.6
pabellon(b,x,d,-.35,3.2,1.6,3.9,1.35,.34,1,1,huecos=(ven(5,.9),))
pabellon(b,x-1.2,d-.4,-.35,.9,.9,3.9,2.3,.32,2,0,huecos=((0,3,1.75,.16,.36,'reveal',True),(1,3,1.75,.16,.36,'reveal',True)))
b.draw('San Francisco',0,0,0)
plots.reserve(x,d,3.8,2.6,-.35,fixed=True)

group('15  •  Carrera del Darro')


def puente(name, x, luz=1.5):
    """A stone bridge with one round arch and a hump."""
    s = RIO.station(x)
    x, d, h = RIO.at(s)
    b, z = city_parts(), orilla(x)
    lado = lambda v,t: (t,v)
    n = 14
    for t in (-.36,.36):
        for i in range(n):
            v0, v1 = (-1.3+2.6*k/n for k in (i,i+1))
            hump = lambda v: .3-.14*(v/1.3)**2
            bajo = lambda v: -.95+(.98*sqrt(max(0.,1-(v/.62)**2)) if abs(v) < .62 else -.3)
            q = [(t,v0,bajo(v0)),(t,v1,bajo(v1)),(t,v1,hump(v1)+.17),(t,v0,hump(v0)+.17)]
            b.face(q if t > 0 else q[::-1],'Mampuesto')
            k = t-.08*copysign(1,t)
            b.face([(t,v0,hump(v0)+.17),(t,v1,hump(v1)+.17),(k,v1,hump(v1)+.17),(k,v0,hump(v0)+.17)][::1 if t < 0 else -1],'Losa')
            b.face([(k,v0,hump(v0)),(k,v1,hump(v1)),(k,v1,hump(v1)+.17),(k,v0,hump(v0)+.17)][::-1 if t > 0 else 1],'Mampuesto')
            if t > 0:
                b.face([(-k,v0,hump(v0)),(k,v0,hump(v0)),(k,v1,hump(v1)),(-k,v1,hump(v1))],'Losa')
    b.draw(name,x,d,z,h)


for name,x in (('Puente del Aljibillo',-15.),('Puente de las Chirimías',-7.2),('Puente de Espinosa',5.),('Puente de Cabrera',8.6)):
    puente(name,x)

# San Pedro y San Pablo stands between the river and the hill, in brick and rubble.
x, d = 2.9,-9.8
b = city_parts()
z = suelo(x,d)
pabellon(b,0,.1,0,3.5,1.5,0,1.45,.34,'Mampuesto',2,huecos=(ven(4,.95),ven(2,.9,1)),hondo=1.4)
pabellon(b,-.5,-.75,0,1.9,.7,0,.75,.16,2,0,huecos=(ven(3,.32),),hondo=1.4)
P = giro(0,0,0)
for u in (-1.7,-.6,.5,1.62):
    caja(b,P,u-.07,u+.07,-.74,-.6,-1.,1.42,'Ladrillo')
caja(b,P,-1.77,1.77,-.68,-.62,1.34,1.45,'Ladrillo')
caja(b,P,1.35,2.1,-1.15,-.4,-1.4,2.15,'Ladrillo',False)
for y in (.95,1.62,2.13):
    caja(b,P,1.31,2.14,-1.19,-.36,y,y+.06,'stone')
for f in (-1,0,1):
    vano(b,giro(1.725,-.775,0),.375,.375,f,0,1.72,.26,.34,'reveal',True)
cubierta(b,giro(1.725,-.775,0),.375,.375,2.19,.32,TEJA[1])
b.draw('San Pedro y San Pablo',x,d,z,-.06)
plots.reserve(x+.2,d-.2,4.4,2.4,-.06,fixed=True)

# The little tower beside the bridge, and the empty hotel under the trees.
b = city_parts()
x, d, h = RIO.at(RIO.station(-5.7),2.25)
caja(b,P,-.42,.42,-.4,.4,-.8,1.5,CAL[3],False)
for y in (.62,1.08):
    caja(b,P,-.45,.45,-.43,.43,y,y+.05,'stone')
for f in (-1,0,1):
    for u in (-.18,.18):
        vano(b,P,.42,.4,f,u,1.18,.14,.26,'reveal',True)
    vano(b,P,.42,.4,f,0,.74,.13,.22,'smoke')
cubierta(b,P,.42,.4,1.5,.24,TEJA[0])
b.draw('Casa de las Chirimías',x,d,orilla(x)+.05,h)
plots.reserve(x,d,1.,1.,h,fixed=True)
b = city_parts()
x, d, h = RIO.at(RIO.station(-11.6),-2.6)
pabellon(b,0,0,0,2.8,1.,0,1.25,.28,3,3,huecos=(ven(6,.78),ven(6,.26)),hondo=1.4)
pabellon(b,1.012,-.12,0,.8,1.15,0,1.62,.24,3,3,huecos=(ven(2,1.24),ven(2,.78)),hondo=1.4)
b.draw('Hotel Reúma',x,d,suelo(x,d)-.05,h)
plots.reserve(x,d,3.4,1.9,h,fixed=True)

# Santa Ana with its slender tower, Plaza Nueva and the court of the Chancillería. From here the river is covered.
x, d = 12.3,-9.7
b = city_parts()
pabellon(b,0,0,0,3.2,1.6,0,1.35,.36,1,0,huecos=(ven(5,.8),),hondo=1.4)
caja(b,giro(0,0,0),1.45,2.,-1.05,-.5,-1.4,2.85,'Ladrillo',False)
for f in (-1,0,1):
    for y in (1.4,1.95,2.5):
        for u in (-.11,.11):
            vano(b,giro(1.725,-.775,0),.275,.275,f,u,y,.13,.32,'reveal' if y > 2 else 'Alberca',True)
caja(b,giro(0,0,0),1.41,2.04,-1.09,-.46,2.36,2.42,'stone')
cubierta(b,giro(1.725,-.775,0),.275,.275,2.85,.42,'Teja azul',vuelo=.07)
b.draw('Santa Ana',x,d,suelo(x,d),-.05)
plots.reserve(x+.3,d-.2,4.2,2.4,-.05,fixed=True)
b = city_parts()
PLAZA = 17.6,-12.3,.05
P = giro(*PLAZA)
caja(b,P,-3.3,5.4,-1.9,3.35,-.6,.06,'Losa')
caja(b,P,5.4,21.4,-1.88,3.33,-.6,.04,'Empedrado')      # its sides stay inside the kerbs
for v0,v1 in ((-1.9,-.9),(1.5,3.35)):
    caja(b,P,5.4,21.4,v0,v1,-.3,.1,'Losa')
lathe(b,*P(.6,.2)[:2],[(.05,.62),(.3,.62),(.3,.52),(.2,.52)],'stone',12)
lathe(b,*P(.6,.2)[:2],[(.2,.07),(.62,.06),(.64,.26),(.7,.28),(.7,.05),(.95,.04)],'stone',10)
b.face([(P(.6,.2)[0]+.52*cos(i*tau/12),P(.6,.2)[1]+.52*sin(i*tau/12),.24) for i in range(12)],'Alberca')
b.draw('Plaza Nueva y Reyes Católicos',0,0,0)
plots.reserve(*P(9.05,.7)[:2],25.2,5.5,.05,fixed=True)
x, d, a = 17.6,-19.4,.04
b = city_parts()
for u,v,w,l in ((0,-1.8,4.8,1.2),(0,1.8,4.8,1.2),(-1.8,0,1.2,2.4),(1.8,0,1.2,2.4)):
    pabellon(b,u,v,0 if w > l else pi/2,max(w,l),min(w,l),0,1.65,.3,2,0,0 if w < l else None,
             huecos=(ven(9,1.05),ven(9,.3),ven(3,1.05,1),ven(3,.3,1)) if w > l else (),hondo=1.4)
b.draw('Chancillería',x,d,suelo(x,d)+.1,a)
plots.reserve(x,d,5.6,5.4,a,fixed=True)

group('16  •  Albaicín')
GLAS = ('cool','smoke','cool','cool','curtain','smoke','amber','honey')
macetas = city_parts()


class Barrio:
    """Houses of one quarter in a single object, each on its own step of the slope."""
    def __init__(self, name, seed):
        self.name, self.rng, self.b = name, Random(seed), city_parts()

    def cabe(self, x, d, w, t, rot):
        c, s = cos(rot), sin(rot)
        for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)):
            a, b = x+u*w*c-v*t*s, d+u*w*s+v*t*c
            if RIO.near(a,b)[0] < 2.8:
                return False
        return abs(x) < lens.reach(d)+2 and plots.fits(x,d,w-.4,t-.4,rot)

    def casa(self, x, d, w, t, rot, n, *, libre=False, torreon=None, muro=None):
        """A white house with its ridge along the lane. The side towards the viewer gets the openings."""
        r, b = self.rng, self.b
        rot = (rot+pi/2)%pi-pi/2
        if not libre and not self.cabe(x,d,w-.05,t-.05,rot):
            return False
        plots.reserve(x,d,w-.1,t-.1,rot,fixed=libre)
        a, q, s = w/2, t/2, .5*r.uniform(.94,1.08)
        P = giro(x,d,rot)
        z = min(suelo(*P(u,v)[:2]) for u in (-a,a) for v in (-q,q))+.04
        P = giro(x,d,rot,z)
        h = n*s+r.uniform(.02,.16)
        cal = muro or r.choices(CAL,(7,6,4,2,1.1,.7))[0]
        teja = r.choices(TEJA,(5,4,3,2,2))[0]
        caja(b,P,-a,a,-q,q,-.7,h,cal,False)
        plana = torreon is None and r.random() < .1
        if plana:
            caja(b,P,-a+.09,a-.09,-q+.09,q-.09,h-.16,h-.15,TEJA[4])
            for u0,u1,v0,v1 in ((-a,a,-q,-q+.09),(-a,a,q-.09,q),(-a,-a+.09,-q+.09,q-.09),(a-.09,a,-q+.09,q-.09)):
                b.face([P(u0,v0,h),P(u1,v0,h),P(u1,v1,h),P(u0,v1,h)],cal)
        else:
            alza = min(.27*t,.62)*r.uniform(.9,1.15)
            faldon = 0 if r.random() < .5 else None
            cubierta(b,P,a,q,h,alza,teja,faldon)
            if faldon == 0:
                for k in (1,-1):
                    b.face([P(k*a,-k*q,h),P(k*a,k*q,h),P(k*a,0,h+alza-.02)],cal)
            e = a if faldon == 0 else max(.05,a-min(a,q))
            caja(b,P,-e,e,-.035,.035,h+alza-.03,h+alza+.02,TEJA[2])
            for _ in range(r.choice((0,1,1,2))):
                u, v = r.uniform(-.75,.75)*max(e,.3), r.choice((-1,1))*r.uniform(.1,.4)*q
                caja(b,P,u-.1,u+.1,v-.08,v+.08,h,h+alza+r.uniform(.06,.2),cal)
        # Windows on the front and on the end that the viewer sees.
        madera = r.choice(('timber','timber','4a5d4a','6d4a35','reveal'))
        for lado,span in ((0,w),(-1 if rot > 0 else 1,t if abs(sin(rot)) > .16 else 0.)):
            bays = max(2,round(span/.62)) if span else 0
            for i in range(bays):
                u = ((i+.5)/bays-.5)*span
                for j in range(n):
                    if r.random() < (.35 if j == 0 else .12):
                        continue
                    y, high = (j+.32)*s, .4*s
                    glas = r.choice(GLAS)
                    balcon = j == 1 and lado == 0 and r.random() < .3
                    if balcon:
                        y, high = (j+.06)*s, .62*s
                    vano(b,P,a,q,lado,u,y,.21,high,glas,False,madera,.025,.01)
                    if balcon:
                        caja(b,P,u-.2,u+.2,-q-.17,-q,y-.04,y,'stone')
                        b.face([P(u-.2,-q-.17,y),P(u+.2,-q-.17,y),P(u+.2,-q-.17,y+.2),P(u-.2,-q-.17,y+.2)],'iron')
                    if j and r.random() < .3:
                        tono = r.choice(('d8375a','e23c34','e8587a','f0a13a'))
                        for f in range(3):
                            g = u+(f-1)*.1
                            v = -q-(.2 if balcon else .06)
                            if lado == 0:
                                macetas.face([P(g-.06,v,y-.05),P(g+.06,v,y-.05),P(g+.05,v-.05,y+.07),P(g-.05,v-.05,y+.06)],tono if f != 1 else '4f7a35')
        if r.random() < .75:
            u = r.uniform(-.3,.3)*w
            vano(b,P,a,q,0,u,0.,.26,.44,r.choice(('timber','6d4a35','35557a')),r.random() < .4,'stone',.04,.012)
        # A raised room with a view, as on many houses of the quarter.
        if torreon or (torreon is None and not plana and w > 2. and r.random() < .16):
            k, m = r.choice((-1,1)), .5
            u0 = k*(a-m-.02)
            y0, y1 = h, h+.62
            Q = giro(*P(u0,0)[:2],rot,z)
            caja(b,Q,-m,m,-min(m,q-.03),min(m,q-.03),y0-.1,y1,cal,False)
            qq = min(m,q-.03)
            for lado,span in ((0,2*m),(-1 if rot > 0 else 1,2*qq)):
                for i in range(3):
                    vano(b,Q,m,qq,lado,((i+.5)/3-.5)*span*.92,y0+.16,.17,.36,r.choice(('reveal','smoke','amber')),True)
            cubierta(b,Q,m,qq,y1,.27,teja)
        return True

    def draw(self):
        self.b.draw(self.name,0,0,0)


def tapia(b, puntos, h=.6, cal=0, cerrada=False):
    """A white garden wall with a coping of tiles, stepped down the slope."""
    puntos = puntos+puntos[:1] if cerrada else puntos
    for (a,c),(u,v) in zip(puntos,puntos[1:]):
        n = hypot(u-a,v-c)
        m = max(1,round(n/1.3))
        for i in range(m):
            p, q = (a+(u-a)*i/m,c+(v-c)*i/m), (a+(u-a)*(i+1)/m,c+(v-c)*(i+1)/m)
            P = giro((p[0]+q[0])/2,(p[1]+q[1])/2,atan2(v-c,u-a),max(suelo(*p),suelo(*q)))
            w = n/m/2
            caja(b,P,-w,w,-.05,.05,-.6,h,CAL[cal],False)
            for s in (-1,1):
                b.face([P(-s*w,-s*.1,h-.02),P(s*w,-s*.1,h-.02),P(s*w,0,h+.07),P(-s*w,0,h+.07)],TEJA[0])


# Reserved for the churches, the mirador and the mosque.
PASEO = RIO.station(-9.6)
for x,d,w,l,a in ((-.6,-46.2,10.,6.4,0.),(8.,-49.6,7.,4.6,-.1),(-9.6,-46.8,6.6,6.2,.1),(-2.4,-27.6,4.8,3.6,-.1),
                  (*RIO.at(PASEO,5.5)[:2],10.6,6.,RIO.at(PASEO)[2])):
    plots.reserve(x,d,w,l,a,fixed=True)

suerte = Random(410)
jardines, patios = [], []
onda = lambda s,u: .85*sin(.19*s+.31*u)+.5*sin(.41*s-.17*u+1.1)


def calle(s, u):
    """The lanes follow the river and wander a little."""
    e = min(max(0.,s),RIO.length-.01)
    x, d, h = RIO.at(e,u+onda(s,u)*smooth((u-3)/8))
    return x+(s-e)*cos(h), d+(s-e)*sin(h)


casas = Barrio('Albaicín',1492)
u0 = 3.1
while u0 < 78:
    hondo = suerte.uniform(5.6,6.8)
    s = suerte.uniform(-3,2)
    while s < RIO.length+16:
        largo = suerte.uniform(7.,11.5)
        mid = calle(s+largo/2,u0+hondo/2)
        t = suerte.uniform(2.1,2.6)
        abierto = u0 < 15 and -15. < mid[0] < -4.
        jardin = abierto or suerte.random() < (.52 if u0 < 14 else .43)
        filas = ((u0+t/2,t),(u0+hondo-t/2,t))
        if abierto:
            filas = ()
        elif jardin:
            # A carmen: one house, the rest of the block is a walled garden.
            filas = (filas[suerte.random() < .4],)
        for u,tt in filas:
            q = s
            cabo = s+(suerte.uniform(2.6,4.4) if jardin else largo)
            while q < cabo-1.2:
                w = min(suerte.uniform(1.7,3.3),cabo-q)
                if cabo-q-w < 1.2:
                    w = cabo-q
                p0, p1 = calle(q,u), calle(q+w,u)
                casas.casa((p0[0]+p1[0])/2,(p0[1]+p1[1])/2,w,tt*suerte.uniform(.94,1.1),
                           atan2(p1[1]-p0[1],p1[0]-p0[0])+suerte.uniform(-.05,.05),
                           suerte.choice((1,2,2) if u0 < 7 else (2,2,2,3,3)))
                q += w
        if jardin:
            jardines.append((s,largo,u0,hondo,filas[0][0] if filas else None,cabo-s if filas else 0.))
        else:
            patios.append((s,largo,u0+t,hondo-2*t))
        s += largo+suerte.uniform(.7,1.1)
    u0 += hondo+suerte.uniform(.8,1.15)
# Fill what the blocks have left over.
for _ in range(2600):
    s, u = suerte.uniform(0,RIO.length+14), suerte.uniform(4.,78.)
    x, d = calle(s,u)
    p, q = calle(s-.5,u), calle(s+.5,u)
    if u < 16 and -15. < x < -4. or any(s0-.4 < s < s0+l+.4 and a-.3 < u < a+h+.3 for s0,l,a,h,*_ in jardines):
        continue
    casas.casa(x,d,suerte.uniform(1.6,2.6),suerte.uniform(1.7,2.3),atan2(q[1]-p[1],q[0]-p[0])+suerte.choice((0,0,pi/2)),suerte.choice((1,2,2,2,3)))
x = 14.4
while x < 34:
    w = suerte.uniform(1.8,3.)
    casas.casa(x+w/2,-7.9+.05*(x-14.4)+suerte.uniform(-.12,.12),w,2.3,.05+suerte.uniform(-.03,.03),suerte.choice((2,3,3,4)),libre=True,muro=suerte.choice(CAL))
    x += w
casas.draw()

group('17  •  Mirador de San Nicolás')
MX, MD, MZ = -.6, -46.2, ladera(-.6,-46.2)+.12
b = city_parts()
P = giro(MX,MD,0.,MZ)
caja(b,P,-4.9,4.9,-3.1,3.1,-1.6,0.,'Losa')
for u0,u1,v0,v1 in ((-4.9,4.9,2.9,3.1),(-4.9,-4.7,-1.,2.9),(4.7,4.9,-1.,2.9)):
    caja(b,P,u0,u1,v0,v1,0.,.2,'Mampuesto')
    caja(b,P,u0-.03,u1+.03,v0-.03,v1+.03,.2,.25,'stone')
# The stone cross in the middle of the square.
for k in range(3):
    caja(b,P,-.5+.12*k,.5-.12*k,-.5+.12*k,.5-.12*k,.1*k,.1*(k+1),'stone')
b.vertical(*P(0,0)[:2],MZ+.3,MZ+1.35,.055,'stone',.045,n=8)
caja(b,P,-.045,.045,-.045,.045,1.35,1.75,'stone')
caja(b,P,-.17,.17,-.045,.045,1.52,1.61,'stone')
b.draw('Mirador de San Nicolás',0,0,0)

b = city_parts()
z = ladera(8.,-49.6)
pabellon(b,0,0,0,5.6,2.3,0,2.05,.5,1,0,huecos=(ven(5,1.3),ven(2,1.2,1)),hondo=1.4)
pabellon(b,1.4,-1.5,0,1.8,1.1,0,1.2,.3,0,3,huecos=(ven(2,.6),),hondo=1.4)
caja(b,giro(0,0,0),-3.75,-2.8,-1.25,-.3,-1.4,3.1,CAL[3],False)
for y in (1.4,2.3,3.05):
    caja(b,giro(0,0,0),-3.79,-2.76,-1.29,-.26,y-.03,y+.03,'Ladrillo')
for f in (-1,0,1):
    vano(b,giro(-3.275,-.775,0),.475,.475,f,0,2.42,.28,.5,'reveal',True,'Ladrillo',.05)
    vano(b,giro(-3.275,-.775,0),.475,.475,f,0,1.65,.1,.3,'reveal')
cubierta(b,giro(-3.275,-.775,0),.475,.475,3.1,.4,TEJA[0],vuelo=.1)
b.draw('Iglesia de San Nicolás',8.,-49.6,z,-.1)

# The new mosque: white halls around a garden and a square minaret.
b = city_parts()
z = ladera(-9.6,-46.8)
pabellon(b,.8,1.3,0,4.6,2.2,0,1.3,.4,0,1,huecos=((0,6,.35,.2,.55,'smoke',True),),hondo=1.4)
pabellon(b,-1.9,-.8,pi/2,2.4,1.5,0,1.15,.32,0,3,huecos=((-1,3,.35,.18,.45,'smoke',True),),hondo=1.4)
caja(b,giro(0,0,0),1.7,2.65,-.35,.6,-1.4,3.25,CAL[0],False)
for y,h in ((2.35,.06),(3.2,.1)):
    caja(b,giro(0,0,0),1.66,2.69,-.39,.64,y,y+h,'Ladrillo')
for f in (-1,0,1):
    for u in (-.2,.2):
        vano(b,giro(2.175,.125,0),.475,.475,f,u,2.52,.2,.48,'reveal',True,'Ladrillo',.04)
    vano(b,giro(2.175,.125,0),.475,.475,f,0,1.3,.12,.3,'reveal',True)
caja(b,giro(0,0,0),1.95,2.4,-.1,.35,3.25,3.75,CAL[0],False)
cubierta(b,giro(2.175,.125,0),.225,.225,3.75,.26,TEJA[1],vuelo=.06)
b.vertical(2.175,.125,4.,4.25,.02,'bronze',.01,n=5)
b.draw('Mezquita Mayor',-9.6,-46.8,z,.1)

# San Juan de los Reyes keeps the minaret of a mosque.
b = city_parts()
z = ladera(-2.4,-27.6)
pabellon(b,.5,.2,0,3.6,1.9,0,1.8,.44,2,2,huecos=(ven(4,1.1),),hondo=1.4)
caja(b,giro(0,0,0),-2.2,-1.4,-1.1,-.3,-1.4,3.3,'Ladrillo',False)
for f in (-1,0,1):
    for y in (1.5,2.1):
        for u in (-.17,.17):
            vano(b,giro(-1.8,-.7,0),.4,.4,f,u,y,.2,.42,'Tapial claro',True)
    vano(b,giro(-1.8,-.7,0),.4,.4,f,0,2.76,.26,.4,'reveal',True)
cubierta(b,giro(-1.8,-.7,0),.4,.4,3.3,.34,TEJA[1])
b.draw('San Juan de los Reyes',-2.4,-27.6,z,-.1)

group('18  •  Ciudad y Vega')
town = bd.City('Granada',1526,near=12.,far=106.,top=.437,level=-.02,start=-6.,turn=.36,shrink=.42,cell=(8.2,6.6),
               storey=.46,pitch=.35,street=.48,haze=(.05,.46))
# Behind the hill the ground goes on as orchards and suburbs, which only the last tab shows.
llano = lambda x,d: x > (12.-.1*max(0.,d-12) if d < 31 else -17.) and (monte(x,d) < .1 or d > 18)
azar = Random(3)


def barrios(x, d):
    if d > 64 or x < 8.4:
        return azar.choice(('field','field','copse','field','villas'))
    q = azar.random()
    if q < .07:
        return 'park'
    return 'old' if d < 30 else 'quarter' if q < .93 else 'estate'


def catedral():
    """The choir with its great dome looks this way. Only one of the two towers was built."""
    b, w, t = city_parts(), 'e8d2a8', 'b99873'
    b.block(0,.6,.45,3.3,4.6,.9,w)
    frieze(b,0,.6,[(.9,3.4,4.7),(1.12,2.2,4.4)],t)
    b.block(0,.6,.8,1.9,4.6,1.6,w)
    frieze(b,0,.6,[(1.6,2.,4.7),(1.95,.2,4.4)],t)
    b.block(0,-.1,.85,3.3,1.,1.7,w)
    frieze(b,0,-.1,[(1.7,3.4,1.1),(2.,3.,.12)],t)
    lathe(b,0,-1.7,[(0,1.55),(.85,1.55),(1.1,1.16),(1.75,1.16),(1.8,1.24),(1.86,1.24)],w,12)
    lathe(b,0,-1.7,[(1.86,.92),(2.42,.92),(2.46,1.),(2.52,1.)],w,12)
    lathe(b,0,-1.7,[(2.5,.96),(2.72,.86),(2.95,.62),(3.08,.3),(3.12,.1)],t,12)
    lathe(b,0,-1.7,[(3.1,.13),(3.34,.12),(3.5,.02)],w,8)
    for i in range(12):
        a = (i+.5)*tau/12
        vano(b,giro(0,-1.7,a),0,.92*cos(pi/12),0,0,1.98,.2,.36,'curtain',True)
        vano(b,giro(0,-1.7,a),0,1.16*cos(pi/12),0,0,1.25,.16,.34,'cool',True)
        x, y = 1.5*cos(a+pi/12), -1.7+1.5*sin(a+pi/12)
        if y < -1.2:
            b.vertical(x,y,.8,1.5,.08,w,.05,n=5)
            b.vertical(x,y,1.5,1.75,.07,w,.0,n=5)
    for s in (-1,1):
        for i in range(6):
            vano(b,giro(0,.6,0),1.65,2.3,s,(i-2.5)*.72,.3,.2,.4,'cool',True)
            vano(b,giro(0,.6,0),.95,2.3,s,(i-2.5)*.72,1.2,.18,.28,'cool',True)
    P = giro(1.35,2.7,0)
    caja(b,P,-.5,.5,-.5,.5,0,3.,w)
    for z in (1.1,2.05,3.):
        caja(b,P,-.56,.56,-.56,.56,z-.04,z+.04,'cream')
    for f in (-1,0,1):
        for u,z,h in ((0,1.25,.5),(-.2,2.2,.6),(.2,2.2,.6)):
            vano(b,P,.5,.5,f,u,z,.24,h,'smoke',True)
    caja(b,P,-.4,.4,-.4,.4,3.,3.5,w)
    cubierta(b,P,.4,.4,3.5,.26,t,vuelo=.05)
    return b


town.hill(14.4,3.4,2.9,1.5)
b = city_parts()
torre(b,1.15,1.1,1.75,.9,paso=.26)
torre(b,.85,.8,1.35,.9,x=-1.15,y=.1,paso=.26)
torre(b,.8,.8,1.3,.9,x=1.15,y=.25,paso=.26)
b.block(0,.5,.3,3.,.3,1.7,'Tapial')
town.put(b,14.4,3.4,-.35,name='Torres Bermejas',haze=.05,flood=.25,scale=.9)
town.put(catedral(),10.75,25.6,-.17,name='Catedral',haze=.08,flood=.45,scale=1.)
town.put(bd.church(3.6,2,wall='efdcb8',trim='stone',roof=TEJA[0],cap='slate',head='pyramid',nave=.9),*town.spot(13.4,.452),.35,
         name='Basílica de las Angustias',flood=.35)
town.put(bd.church(2.9,1,wall='e0c49a',trim='stone',roof=TEJA[2],cap=TEJA[3],head='pyramid',nave=1.1,clock=False),*town.spot(6.9,.447),.7,
         name='San Matías',flood=.3)
town.put(bd.skyscraper(1.5,1.9,1.8,style='ribbon',tone='ddd6c8',lit=.4),*town.spot(16.9,.4475),.3,name='El Cubo')
town.put(bd.skyscraper(2.9,2.1,.42,style='slab',tone='f3f0e8',lit=.3),*town.spot(18.9,.447),.3,name='Museo Memoria de Andalucía')
for u,top in ((5.6,.4425),(10.9,.4415),(15.2,.443),(20.6,.4425)):
    town.put(bd.church(2.3,1,wall='white',trim='stone',roof=TEJA[0],cap=TEJA[1],head='pyramid',nave=1.1,clock=False),*town.spot(u,top),.5,flood=.25)
town.fill(kinds=barrios,where=llano,walls=('f6ecd9','efdcb9','e6c69b','fbf5ea','dfb48c','eadfca'),roofs=('b17a56','9b6a4b','bf8d64','8d6650'),
          rise=.2,roof=('hip','gable','flat'),old=('hip','gable','flat'),cypress=.2,pines=.12,lamps=5,floors=(3,4,4),slabs=(4,5),drape=True)
town.stats()

group('19  •  Sierra Nevada')
bd.hills('Almijara',[(-31,.3),(0,.4),(8,.7),(11,1.),(14.,.75),(17.,1.15),(20,.8),(24,1.1),(31,.8)],
         d=205.,foot=.4355,haze=.62,sky=.2,rugged=.5,seed=5,detail=.6)
# The snow has a light of its own: pink in the evening, and by day a sun from the side with blue shadows,
# so that it stands off the pale sky.
luz = dict(lighting)
for phase,v,sol,k,cielo,q in (('evening',luz['evening'][0],'ff9d8c',1.,'c3b6ee',1.),('day',(1.05,-.2,.72),'fffaf2',1.5,'8ab8f4',.6)):
    lighting[phase] = v,sol,k*luz[phase][2],cielo,q*luz[phase][4],luz[phase][5]
bd.mountains('Sierra Nevada',[(-31,2.4),(-26,2.7),(-21.5,3.),(-18,2.8),(-15,3.35),(-12.8,3.1),(-11.3,3.9),(-10,3.45),(-8.4,4.15),(-7.1,3.5),
                              (-5.6,3.5),(-4.3,4.1),(-3,3.45),(-1.6,3.25),(-.2,2.95),(1.1,2.65),(2.6,2.8),(4.2,2.1),(6.,1.6),(8.,1.05),(10.,.6),(14.,.3),(31,.2)],
             d=186.,foot=.4355,haze=.323,sky=.155,rugged=.608,snow=2.094,treeline=.2,rock=('847c89','635c72'),
             cover=('6d7a6a','8b8a6c'),seed=12,spread=12.8,detail=1.45)
lighting.update(luz)
bd.mountains('Dornajo y Huenes',[(-31,2.),(-25,2.2),(-20,1.7),(-15,1.9),(-11,1.35),(-7.6,1.55),(-4.6,1.1),(-2,1.35),(.8,1.6),(2.6,1.25),(5,1.),(7.6,.62),(10,.3),(31,.1)],
             d=152.,foot=.436,haze=.24,sky=.08,rugged=.6,treeline=.62,rock=('b9a68c','8d7c70'),cover=('5d6c4c','84875a'),seed=31,detail=.85)
bd.hills('Lomas de Monachil',[(-31,1.2),(-24,1.),(-16,.8),(-9,.7),(-4,.75),(0,.6),(3.5,.75),(6.8,.5),(9.4,.32),(12,.2),(31,.1)],
         d=128.,foot=.4365,haze=.15,woods=('55683f','96935a'),seed=8,detail=.75,lights=(60,3.,12.))

group('20  •  Arboledas')
leaves.palette += [foliage('Leaf '+h,h) for h in ('21382b','3c5c3b','cda544','b07a34','75865a','9aa67d')]
laub, holz, up = Random(77), city_parts(), xyz(0,0,1)
TONOS = ((4,0,2),(0,2,1),(4,2,1),(0,2,2),(0,2,3),(4,0,2),(2,1,3))
OTONO = ((8,7,3),(2,7,3),(8,7,7))
OLIVO = ((9,9,10),)


def copa(c, r, h, ton, n):
    """One mass of a crown: a rounded heart in a broken fringe of leaf sprays."""
    dark, mid, light = ton
    turn = laub.random()
    aros = [[c+xyz(k*r*cos(a),k*r*sin(a),h*(t+laub.uniform(-.12,.12))) for a in ((i+o)*tau/6+turn for i in range(6))]
            for k,t,o in ((.7,-.34,0.),(.76,.26,.5))]
    low, top = c-up*h*.66, c+up*h*.72
    for i in range(6):
        j = (i+1)%6
        leaves.face([low,aros[0][j],aros[0][i]],dark)
        leaves.face([aros[0][i],aros[0][j],aros[1][i]],dark if i%2 else mid)
        leaves.face([aros[0][j],aros[1][j],aros[1][i]],mid)
        leaves.face([aros[1][i],aros[1][j],top],laub.choice((mid,mid,light)))
    for i in range(n):
        a = i*2.399+laub.uniform(-.2,.2)
        t = laub.uniform(-.55,1.)
        reach = xyz(cos(a),sin(a),0)*r*sqrt(1-t*t)+up*h*t
        bud, tip = c+reach*.62, c+reach*laub.uniform(1.,1.24)
        medio = bud.lerp(tip,.5)+up*h*.13
        v = xyz(-sin(a),cos(a),0)*r*laub.uniform(.15,.26)
        tone = laub.choice((mid,light,light,mid) if t > .1 else (mid,dark))
        leaves.face([bud,medio+v,tip,medio-v],tone)
        if i%2:
            for k in (-1,1):
                stem = medio+v*k*.4
                end = tip+k*v*laub.uniform(.6,1.1)+up*h*laub.uniform(-.11,.09)
                body = stem.lerp(end,.42)+up*h*.08
                w = v*laub.uniform(.3,.55)
                leaves.face([stem,body+w,end,body-w],laub.choice((mid,tone,light)))


def arbol(x, d, h, weite=1., z=None, ton=None, fein=1):
    """A broadleaf tree: fein 0 for far woods, 1 for the slopes, 2 for gardens near the viewer."""
    z = suelo(x,d) if z is None else z
    span = TreeSpan(x,d,z,leaves,holz)
    ton = ton or laub.choice(TONOS)
    holz.tube((x,d,z-.12),(x+laub.uniform(-.03,.03)*h,d,z+.5*h),.034*h,'Bark',.016*h,n=5)
    # Rings of boughs as (reach, height, radius), the lowest first.
    masses = (([(.2,.4,.24)]*3+[(.06,.7,.25)]),([(.21,.4,.225)]*5+[(.11,.66,.22)]*2+[(.0,.85,.16)]),
              ([(.2,.5,.215)]*5+[(.0,.68,.27)]+[(.12,.8,.18)]*3))[fein]
    turn = laub.uniform(0,tau)
    for i,(out,hoch,r) in enumerate(masses):
        a = turn+i*tau/((3,5,5)[fein] if i < 5 else 2.3)+laub.uniform(-.25,.25)
        out, r = out*h*weite*laub.uniform(.85,1.15), r*h*weite*laub.uniform(.88,1.14)
        copa(xyz(x+out*cos(a),d+out*sin(a),z+h*hoch*laub.uniform(.96,1.04)),r,.86*r/weite**.5,ton,
             (7,9,22 if d < -40 else 14)[fein])
    span.finish()


def cipres(x, d, h, z=None, n=30):
    """A slender Italian cypress: a dark spindle with sprays that point upwards."""
    z = suelo(x,d) if z is None else z
    span = TreeSpan(x,d,z,leaves,holz)
    holz.tube((x,d,z-.12),(x,d,z+.12*h),.02*h,'Bark',.018*h,n=5)
    r, turn, m = .078*h*laub.uniform(.88,1.16), laub.uniform(0,tau), 7
    perfil = ((.05,.42),(.18,.84),(.38,1.),(.6,.86),(.8,.55),(1.,.02))
    grueso = lambda t: next(a+(b-a)*(t-p)/(q-p) for (p,a),(q,b) in zip(perfil,perfil[1:]) if t <= q)
    aros = [[xyz(x+r*k*cos(a)*w,d+r*k*sin(a)*w,z+h*t) for a,w in
             ((turn+(i+.5*(j%2))*tau/m,laub.uniform(.88,1.1)) for i in range(m))] for j,(t,k) in enumerate(perfil)]
    for p,q in zip(aros,aros[1:]):
        for i in range(m):
            leaves.face([p[i],p[(i+1)%m],q[(i+1)%m],q[i]],laub.choice((5,5,4,6)))
    for i in range(n):
        a, t = i*2.399+turn, laub.uniform(.06,.93)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        c = xyz(x,d,z+h*t)+out*r*grueso(t)*.86
        tip = c+out*r*laub.uniform(.22,.4)+up*h*laub.uniform(.07,.12)
        w = side*r*laub.uniform(.22,.36)
        leaves.face([c,c.lerp(tip,.45)+w,tip,c.lerp(tip,.45)-w],laub.choice((5,6,6,2)))
    span.finish()


def bosque(count, x0, x1, d0, d1, h, abstand, ok, art=None):
    """Trees at random with a least distance, from the back to the front."""
    found = []
    for _ in range(count*24):
        x, d = laub.uniform(x0,x1),laub.uniform(d0,d1)
        k = h*laub.uniform(.78,1.25)
        lim = ok(x,d)
        if not lim or len(found) >= count:
            continue
        k = min(k,k if lim is True else lim)
        if k > .45 and all(hypot(x-a,d-c) > abstand*(k+e)/2 for a,c,e in found):
            found.append((x,d,k))
    for x,d,k in sorted(found,key=lambda t: -t[1]):
        art(x,d,k)


def umbria(x, d):
    """Room for a crown on the wooded slope. Below the walls the trees stay low."""
    if RIO.near(x,d)[0] > -cauce(x)-.7 or not plots.fits(x,d,.7,.7):
        return False
    e = CEJA.near(x,d)[0]
    if e < .45 or (abs(x-1.4) < 1.32+.172*e and .3 < e < 3.9):
        return False
    if hypot(x-COMARES[0],d-COMARES[1]) < 2.35:
        return False
    # The top of the crown stays below the foot of the towers.
    return max(.1,3.7+.55*(x < -9.5)-suelo(x,d)+.17*max(0.,-3.-d)+.1)


tinte = lambda: laub.choice(OTONO) if laub.random() < .07 else None
bosque(430,-15.4,12.,-13.6,3.,1.75,.5,umbria,lambda x,d,h: arbol(x,d,h,1.08,ton=tinte()))

verja = city_parts()     # hedges
suelo_j = city_parts()   # lawns and gravel
muros = city_parts()
bug = city_parts()


def alberca(b, x, d, w, l, a, z=None):
    """A pool with a stone rim."""
    P = giro(x,d,a,suelo(x,d)+.02 if z is None else z)
    caja(b,P,-w/2-.1,w/2+.1,-l/2-.1,l/2+.1,-.3,.1,'stone')
    b.face([P(u,v,.112) for u,v in ((-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2))],'Alberca')


def buganvilla(x, d, z, w, h, a, tono='c93a86'):
    """Bougainvillea hanging over a wall."""
    P = giro(x,d,a,z)
    for _ in range(round(34*w)):
        u, y = laub.uniform(-w/2,w/2), laub.uniform(-h,.12)*laub.random()**.5
        v, k = -laub.uniform(.02,.14), laub.uniform(.05,.1)
        t = laub.uniform(0,pi)
        e, f = k*cos(t), k*sin(t)
        bug.face([P(u-e,v,y-f),P(u+f,v-.03,y-e),P(u+e,v,y+f),P(u-f,v+.02,y+e)],laub.choice((tono,tono,'a62a72','e06aa6','4f7a35')))


def parra(x, d, w, l, a):
    """A vine on a timber frame."""
    z = suelo(x,d)
    P = giro(x,d,a,z)
    for u in (-w/2,0.,w/2):
        for v in (-l/2,l/2):
            muros.tube(P(u,v,-.1),P(u,v,.62),.025,'timber',n=4)
        muros.tube(P(u,-l/2-.1,.62),P(u,l/2+.1,.62),.02,'timber',n=4)
    span = TreeSpan(x,d,z,leaves)
    for _ in range(46):
        u, v, y = laub.uniform(-w/2-.1,w/2+.1), laub.uniform(-l/2-.1,l/2+.1), .64+laub.uniform(0,.12)
        t, k = laub.uniform(0,tau), laub.uniform(.1,.18)
        c, e, f = xyz(*P(u,v,y)), xyz(cos(t),sin(t),0)*k, xyz(-sin(t),cos(t),0)*k*.7
        leaves.face([c-e,c-f+up*.03,c+e,c+f+up*.05],laub.choice((0,2,2,1)))
    span.finish()


surface('Boj','4f6d34',.93,texture=('314a24',(3.2,3.2,3.2),.06))
FLOR = ('e8587a','d8375a','f3c6d0','f0a13a','f6ead0','9b6bb0','e23c34')


def macizo(x, d, w, l, a, tipo):
    """A bed in a low box hedge, planted with roses, herbs or vegetables."""
    P = giro(x,d,a,suelo(x,d)+.03)
    suelo_j.face([P(u*w/2,v*l/2,.03) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],'Hierba' if tipo < 2 else 'Tierra')
    for u0,u1,v0,v1 in ((-w/2,w/2,-l/2,-l/2+.11),(-w/2,w/2,l/2-.11,l/2),(-w/2,-w/2+.11,-l/2+.11,l/2-.11),(w/2-.11,w/2,-l/2+.11,l/2-.11)):
        caja(verja,P,u0,u1,v0,v1,-.1,.16,'Boj')
    if tipo == 0:
        tonos = laub.sample(FLOR,2)
        for _ in range(round(11*w*l)):
            u, v = laub.uniform(-.38,.38)*w, laub.uniform(-.36,.36)*l
            k, t = laub.uniform(.06,.1), laub.uniform(0,pi)
            c, q = k*cos(t), k*sin(t)
            macetas.face([P(u-c,v-q,.06),P(u+c,v+q,.06),P(u+.8*c,v+.8*q,.22),P(u-.8*c,v-.8*q,.2)],'5b7f3a')
            macetas.face([P(u-k,v-.6*k,.2),P(u+k,v-.6*k,.2),P(u+.7*k,v+.7*k,.25),P(u-.7*k,v+.7*k,.25)],laub.choice(tonos))
    elif tipo == 2:
        for i in range(max(2,round(l/.28))):
            v = -l/2+.2+i*.26
            if v < l/2-.14:
                caja(macetas,P,-w/2+.18,w/2-.18,v-.05,v+.05,0,.12,laub.choice(('6f8f3e','4f7a35','8aa04c')))


def carmen(s0, largo, u0, hondo, uh, wh):
    """The walled garden of a block beside its house: beds, a pool, a vine, cypresses along the walls."""
    at = lambda i,j: calle(s0+i*largo,u0+j*hondo)
    n, m = max(3,round(largo/1.6)), 3
    i0 = 0. if uh is None else (wh+.1)/largo
    centro = at((1+i0)/2,.5)
    if abs(centro[0]) > lens.reach(centro[1])+1.5:
        return
    finish = laub.choice(('Albero','Albero','Empedrado'))
    for i in range(n):
        for j in range(m):
            q = [at(a/n,c/m) for a,c in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            suelo_j.face([(x,d,suelo(x,d)+.035) for x,d in q],finish)
    alto = laub.uniform(.42,.62)
    borde = [at(i/n,0.) for i in range(n+1)]+[at(1.,j/m) for j in range(1,m+1)]+[at(1-i/n,1.) for i in range(1,n+1)]+[at(0.,1-j/m) for j in range(1,m)]
    libre = lambda p: plots.fits(*p,.12,.12)
    for p,q in zip(borde,borde[1:]+borde[:1]):
        if libre(p) or libre(q):
            tapia(muros,[p,q],alto)
            if laub.random() < .16:
                x, d = (p[0]+q[0])/2, (p[1]+q[1])/2
                h = atan2(q[1]-p[1],q[0]-p[0])%pi
                buganvilla(x,d-.08,suelo(x,d)+alto,1.2,alto*.8,h-pi if h > pi/2 else h,laub.choice(('c93a86','c93a86','d9633b')))
    nx, ny = max(1,round((1-i0)*largo/2.2)), max(2,round(hondo/1.9))
    fuente = laub.randrange(nx), ny//2
    vid = laub.randrange(nx), laub.choice((0,ny-1))
    for i in range(nx):
        for j in range(ny):
            f = lambda k,l: at(i0+(1-i0)*(i+k)/nx,.07+.86*(j+l)/ny)
            (x,d), (x0,d0), (x1,d1) = f(.5,.5), f(.12,.5), f(.88,.5)
            a, w, l = atan2(d1-d0,x1-x0), hypot(x1-x0,d1-d0), .74*.86*hondo/ny
            if not plots.fits(x,d,w,l,a):
                continue
            if (i,j) == fuente:
                alberca(muros,x,d,.9*w,.42*l,a)
                plots.reserve(x,d,w,.7*l,a,fixed=True)
            elif (i,j) == vid:
                parra(x,d,.95*w,.8*l,a)
                plots.reserve(x,d,w,l,a,fixed=True)
            else:
                tipo = laub.choice((0,0,1,1,2))
                macizo(x,d,w,l,a,tipo)
                if tipo == 1:
                    arbol(x,d,laub.uniform(.9,1.5),1.15,fein=2 if d < -30 else 1)
                    plots.reserve(x,d,w,l,a,fixed=True)
    for i in range(2*nx+1):
        for v in (.045,.955):
            p = at(i0+(1-i0)*(.02+.96*i/(2*nx)),v)
            if laub.random() < .3 and plots.fits(*p,.34,.34):
                cipres(*p,laub.uniform(1.6,3.)*(1 if p[1] < -24 else .85))
                plots.reserve(*p,.34,.34,fixed=True)


for j in jardines:
    carmen(*j)
for s0,largo,u0,hondo in patios:
    for _ in range(laub.randint(2,5)):
        p = calle(s0+laub.uniform(.8,largo-.8),u0+hondo*laub.uniform(.2,.8))
        if plots.fits(*p,.7,.7) and abs(p[0]) < lens.reach(p[1])+1:
            (cipres(*p,laub.uniform(2.,3.1)) if laub.random() < .3 else arbol(*p,laub.uniform(1.1,1.9),1.,fein=2 if p[1] < -30 else 1))
            plots.reserve(*p,.6,.6,fixed=True)

# Hackberries shade both ends of the mirador.
for u,v,h in ((-4.1,1.7,1.7),(-4.2,-1.2,1.8),(4.1,1.8,1.6),(4.2,-.6,1.75),(-2.4,2.2,1.5)):
    arbol(MX+u,MD+v,h,1.1,z=MZ,fein=2)

# The orchards of the Generalife on their terraces, olives and woods above them.
huerta = city_parts()
for k,q in enumerate((5.2,7.6,10.,12.4,14.8)):
    est = steps(RIO.station(-44.+2*k),RIO.station(-18.2+.5*k),1.)
    banda(huerta,RIO,est,[(-q-2.1,lambda x,d: cerro(x,d)+.05),(-q,lambda x,d: cerro(x,d)+.05)],('Hierba','Albero','Hierba','Ladera','Albero')[k])
    banda(muros,RIO,est,[(-q-.02,lambda x,d: cerro(x,d)+.16),(-q+.12,lambda x,d: cerro(x,d)+.16),(-q+.14,lambda x,d: cerro(x,d)-.4)],'Mampuesto')
    for i,s in enumerate(est):
        for u in (-q-.7,-q-1.5):
            x, d, _ = RIO.at(s+.5*(u < -q-1),u)
            if laub.random() < .8:
                arbol(x,d,laub.uniform(.7,1.05),1.1,z=cerro(x,d),fein=0,ton=laub.choice(((0,2,1),(2,1,3),(9,9,10))))
est = steps(RIO.station(-44.),RIO.station(-17.6),1.25)
banda(huerta,RIO,est,[(-24.6,lambda x,d: cerro(x,d)+.05),(-20.6,lambda x,d: cerro(x,d)+.05),(-17.1,lambda x,d: cerro(x,d)+.05)],'Albero')
for i,s in enumerate(est):
    for k in range(5):
        x, d, _ = RIO.at(s+.6*(k%2)+laub.uniform(-.1,.1),-18.-1.45*k)
        if hypot(x-GEN[0],d-GEN[1]) > 5.2 and abs(x) < lens.reach(d)+2 and x < GEN[0]-1:
            arbol(x,d,laub.uniform(.75,1.),1.2,z=cerro(x,d),fein=0,ton=OLIVO[0])
huerta.draw('Field • huertas',0,0,0)


def soto(x, d):
    """Woods above and beside the Generalife."""
    if RIO.near(x,d)[0] > -cauce(x)-1. or not plots.fits(x,d,.8,.8) or CEJA.near(x,d)[0] < .8:
        return False
    q = -RIO.near(x,d)[0]-cauce(x)-.6
    if -46 < x < GEN[0]-.5 and 16.6 < q < 24.8 or -46 < x < -17 and 4.6 < q < 16.7 and d < GEN[1]+1.5:
        return False
    u, v = x-GEN[0], d-GEN[1]
    if abs(u) < 4.6 and -7 < v < 1.5:
        return False
    return abs(x) < lens.reach(d)+3


bosque(330,-46,-12.,-4.,34.,1.6,.72,soto,lambda x,d,h: arbol(x,d,h,1.15,fein=0,ton=laub.choice(OLIVO*2+TONOS)))
for k in range(9):
    x, d, _ = G(-4.4+k*1.05,-1.5-.15*(k%2))
    cipres(x,d,laub.uniform(1.3,2.),n=16)
for u,v in ((-4.2,1.2),(-3.7,2.4),(-1.6,2.6),(-.4,2.9),(.9,2.7),(2.1,2.8),(3.9,1.8),(4.3,.6),(4.6,-.6)):
    x, d, _ = G(u,v)
    cipres(x,d,laub.uniform(2.,2.9),n=16)

# The gardens inside the walls and the tall trees behind the palaces.
for x,d,h in ((-12.4,6.4,1.9),(-11.6,8.,2.2),(-10.4,6.8,1.8),(-12.9,8.6,2.1),(-9.6,8.6,2.),(-11.,10.4,2.4),(-12.6,11.6,2.2)):
    cipres(x,d,h,n=20)


def alameda(x, d):
    if x > 5. and d > .5:
        # The slope above the city. The crowns stay low enough to leave the cathedral free.
        z = monte(x,d)
        if abs(CEJA.near(x,d)[0]) < .5 or hypot(x-10.8,d-25.) < 4.4 or x > 11.6-.1*max(0.,d-12):
            return False
        return max(.1,(4.6 if x > 7.8 else 5.4)-.2*(d-3)-z)
    if CEJA.near(x,d)[0] > -.9 or not plots.fits(x,d,.9,.9):
        return False
    if d < 11.5 and not (x < -9 and d > 5.5) and not (2.6 < x < 9 and d > 3.6):
        return False
    return hypot(x-.9,d-13.6) > 2.4


bosque(380,-15.,12.,.5,30.,1.75,.72,alameda,lambda x,d,h: arbol(x,d,h,1.1,fein=0,ton=tinte()))
for x,d,h in ((-1.56,-5.26,1.93),(-1.11,-5.04,1.42),(-.842,-5.36,1.039),
              (3.85,-6.68,1.309),(4.38,-6.95,1.89),(4.75,-7.17,1.572)):
    cipres(x,d,h,n=19)
for k in range(6):
    arbol(*giro(*PLAZA)(6.4+2.5*k,2.1)[:2],laub.uniform(.95,1.15),1.1,z=.08)
macetas.draw('Albaicín • geraniums',0,0,0)
muros.draw('Tapias',0,0,0)
suelo_j.draw('Field • cármenes',0,0,0)
verja.draw('Clipped hedges',0,0,0)
bug.draw('Bougainvillea',0,0,0)
holz.draw('Bark',0,0,0)

group('21  •  Vida')
gente = Random(9)
ROPA = ('a83e35','2f4f6f','d8a33c','e9e2d4','3f6a4a','7b4a6b','c66b3d','45526b','d9c7a2')


def corro(name, seed, orte, z, alto=.3):
    """Small groups of people at (x, d). z gives the ground there."""
    strollers(name,seed,[(x,d,z(x,d),gente.choice((1,2,2,3,3,4))) for x,d in orte],ROPA,alto,ground=lambda u,v,_: z(u,v))


terraza = lambda x,d: MZ
corro('Mirador • gente',1,[(MX+gente.uniform(-4.4,4.4),MD+2.7-abs(gente.gauss(0,.55))) for _ in range(26)]
      +[(MX+gente.uniform(-4.4,4.4),MD+gente.uniform(-2.4,1.6)) for _ in range(20)],terraza)
calzada = lambda x,d: orilla(x)+.05
en = lambda s,u: RIO.at(s,u)[:2]
corro('Paseo de los Tristes • gente',2,[en(PASEO+gente.uniform(-5,5),gente.uniform(3.,8.)) for _ in range(26)],lambda x,d: max(calzada(x,d),ladera(x,d)+.02))
corro('Carrera del Darro • gente',3,[en(s+gente.uniform(-.8,.8),gente.uniform(1.4,2.5)) for s in steps(RIO.station(-20),RIO.station(17),1.5)],calzada)
corro('Plaza Nueva • gente',4,[(gente.uniform(14.8,22.4),gente.uniform(-13.8,-10.6)) for _ in range(20)],lambda x,d: .07)
corro('Callejas • gente',5,[p for p in ((gente.uniform(-26,26),gente.uniform(-72,-18)) for _ in range(420))
                            if plots.fits(*p,.5,.5) and RIO.near(*p)[0] > 3.][:60],lambda x,d: ladera(x,d)+.02)
VP = giro(*VELA)
corro('Torre de la Vela • gente',6,[VP(gente.uniform(-1.,1.),gente.uniform(-1.05,.6))[:2] for _ in range(6)],lambda x,d: 7.9,.27)


def sombrilla(b, x, d, z, tela, r=.36):
    """A parasol over a round table."""
    b.tube((x,d,z),(x,d,z+.62),.014,'timber',n=4)
    b.vertical(x,d,z+.22,z+.25,.13,'joinery',n=8)
    e = [(x+r*cos(i*tau/8),d+r*sin(i*tau/8),z+.5) for i in range(8)]
    for i in range(8):
        b.face([e[i],e[(i+1)%8],(x,d,z+.66)],tela)
    for i in range(4):
        b.block(x+.24*cos(i*tau/4+.5),d+.24*sin(i*tau/4+.5),z+.08,.09,.09,.16,'timber')


b = city_parts()
for i in range(16):
    x, d = en(PASEO-4.4+.95*(i%8)+.3*(i//8),4.4+1.15*(i//8))
    sombrilla(b,x,d,max(calzada(x,d),ladera(x,d)+.02),('efe6d2','c4553b')[(i//3)%2])
for i in range(5):
    x, d = 15.6+1.1*i,-10.7
    sombrilla(b,x,d,.07,'efe6d2')
b.draw('Terrazas',0,0,0)

# Taxis wait beside the square, one of the small red buses leaves for the hill.
P = giro(*PLAZA)
corro('Reyes Católicos • gente',7,[P(5.8+1.1*k,2.75)[:2] for k in range(13)],lambda x,d: .1)
for u,v,tono,taxi in ((6.3,1.1,'white',True),(7.3,1.1,'white',True),(8.3,1.1,'white',True),(13.6,.95,'7f8f9c',False),(11.4,-.35,'a83e35',False),(15.6,-.35,'white',True)):
    saloon('Reyes Católicos • coches',*P(u,v)[:2],.04-tyre_offset(.74),.74,PLAZA[2]+(pi if v < 0 else 0),tono,taxi=taxi)
b, Q = city_parts(), giro(0,0,0)
for z0,z1,e,mat in ((.06,.21,0.,'c5322c'),(.21,.37,.012,'smoke'),(.37,.46,0.,'c5322c')):
    caja(b,Q,-.52+e,.52-e,-.18+e,.18-e,z0,z1,mat)
for u in (-.51,-.18,.16,.5):
    caja(b,Q,u-.015,u+.015,-.179,.179,.2,.38,'c5322c',False)
for u in (-.32,.32):
    b.tube((u,-.185,.075),(u,.185,.075),.075,'iron',n=10)
b.draw('Microbús',*P(10.6,1.05)[:2],.04,PLAZA[2])

# Four flags fly from the Vela tower, its bell hangs in an open gable.
b = city_parts()
for k,(u,v,bandas) in enumerate(((-1.06,-1.02,('2f7d46','f6f2ea','2f7d46')),(-.54,-1.02,('c8332c','f0c02f','f0c02f','c8332c')),
                                (.587,-1.02,('2c4c9c',)),(1.09,-1.02,('b32d33','2f7d46')))):
    x, d, _ = VP(u,v)
    b.vertical(x,d,7.8,9.25,.018,'joinery',.012,n=5)
    alto = .4/len(bandas)
    for j,tela in enumerate(bandas):
        for i in range(5):
            (p,q),(e,f) = ((.091*g,.091*sin(1.5*g+k)*min(1,g)) for g in (i,i+1))
            b.face([(x+p,d+q,9.2-alto*(j+1)-.015*i),(x+e,d+f,9.2-alto*(j+1)-.015*(i+1)),
                    (x+e,d+f,9.2-alto*j-.015*(i+1)),(x+p,d+q,9.2-alto*j-.015*i)],tela)
P = giro(*VP(-.042,.55)[:2],VELA[2],7.9)
for u in (-.3,.3):
    caja(b,P,u-.09,u+.09,-.1,.1,0,.95,'Ladrillo',False)
    caja(b,P,u-.122,u+.122,-.124,.121,.78,.91,'Tapial claro')
frontis = [(-.39,.95),(.39,.95),(.39,1.086),(0,1.339),(-.39,1.086)]
for v in (-.1,.1):
    b.face([P(u,v,z) for u,z in (frontis if v < 0 else frontis[::-1])],'Ladrillo')
b.face([P(-.478,-.163,1.032),P(0,-.163,1.339),P(0,.163,1.339),P(-.478,.163,1.032)],TEJA[0])
b.face([P(.478,-.163,1.032),P(.478,.163,1.032),P(0,.163,1.339),P(0,-.163,1.339)],TEJA[0])
lathe(b,*P(0,0)[:2],[(8.273,.043),(8.331,.043),(8.336,.187),(8.414,.123),
                       (8.626,.106),(8.692,.042),(8.913,.042)],'bronze',12)
b.tube(P(-.442,0.,.778),P(.442,0.,.778),.048,'timber',n=6)
lamp('Campana',xyz(*P(0.,.184,.524)),1.31,.117,'ffbf77')
b.draw('Banderas y campana de la Vela',0,0,0)

group('22  •  Luz')
postes = city_parts()


def farol(x, d, power=0., h=.95, z=None):
    """An iron street lantern. Only some carry a real lamp, the others just a bright head."""
    z = suelo(x,d) if z is None else z
    postes.vertical(x,d,z-.05,z+h,.022,'iron',.014,n=5)
    postes.vertical(x,d,z+h-.02,z+h+.11,.04,'opal',.065,n=6)
    postes.vertical(x,d,z+h+.11,z+h+.17,.085,'iron',.015,n=6)
    if power:
        lamp('Farol',xyz(x,d,z+h-.04),power,.12,'ffbe78')


W = 30.
for i,s in enumerate(steps(RIO.station(-21.),RIO.station(13.5),2.4)):
    x, d = en(s,cauce(RIO.at(s)[0])+.34)
    farol(x,d,W if i%3 == 1 else 0.,z=calzada(x,d))
for i,u in enumerate((-4.4,-2.2,0.,2.2,4.4)):
    farol(MX+u,MD+2.6,W if i%2 == 0 else 0.,z=MZ)
    farol(MX+u,MD-2.7,W if i%2 else 0.,z=MZ)
for i in range(5):
    farol(15.+1.7*i,-13.9,W if i%2 == 0 else 0.,z=.06)
luces = [p for p in ((gente.uniform(-27,27),gente.uniform(-76,-18)) for _ in range(900)) if plots.fits(*p,.4,.4) and RIO.near(*p)[0] > 3.2]
puestas = []
for p in luces:
    if len(puestas) < 64 and all(hypot(p[0]-q[0],p[1]-q[1]) > 3.4 for q in puestas):
        puestas.append(p)
        farol(*p,1.2*W if len(puestas)%4 == 1 else 0.)


def foco(ort, ziel, power, size=.3, tint='ffcb8a'):
    """A floodlight at (x, d, z), aimed at another point."""
    lamp('Foco',xyz(*ort),power,size,tint,xyz(*ziel)).data.spread = 1.7


foco((-11.2,-7.2,5.3),(-8.4,-1.4,5.4),105.,.5)
foco((-4.2,-6.8,5.2),(-6.3,-1.4,5.8),64.,.5)
foco((-2.2,-8.,5.1),(-3.,-2.4,4.8),42.,.5)
foco((1.,-9.2,5.3),(.8,-3.,6.),72.,.5)
foco((4.4,-10.2,5.3),(4.9,-5.,6.2),92.,.5)
foco((9.6,-7.8,5.2),(6.6,-4.,6.),52.,.5)
foco((-1.6,2.6,4.6),(-2.4,5.6,5.6),60.,.6)
foco((1.9,3.4,4.6),(.2,6.2,5.6),50.,.6)
foco((-12.4,-1.,3.6),(-11.4,1.4,5.6),30.)
foco((-15.2,3.2,5.6),(-13.2,5.,6.),24.)
foco((-15.,11.4,4.8),(-16.6,14.9,6.),40.,.5)
foco((.4,10.8,6.2),(.3,12.6,7.6),20.)
foco((3.8,-12.9,.9),(4.4,-10.6,2.),20.)
foco((13.2,-12.4,.8),(13.9,-10.4,2.4),24.)
foco((2.9,-52.2,3.4),(4.8,-50.2,4.8),34.)
foco((-7.6,-50.2,3.4),(-7.5,-46.8,5.4),34.)
foco((-5.2,-30.4,2.),(-4.2,-28.2,3.6),26.)
postes.draw('Faroles',0,0,0)

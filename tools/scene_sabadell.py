"""Sabadell. The Torre de l'Aigua on the edge of the Ripoll valley, looking north-west (bearing about 310 degrees).

The viewer hovers over the kitchen gardens on the east bank, some 600 m from the tower. The stream comes from the upper
right, passes the seven arches of the Pont de la Salut beside the Molí d'en Torrella and spills over a weir. Above the
terraced gardens stands the water tower of 1918 with its eight concrete piers, behind it the Taulí hospital and the town.
On the horizon La Mola and, right of it, Montcau, the folds of the Obac in the middle and Montserrat pale on the left.

Drawn nearer the middle than the bearings from this viewpoint ask for: the bridge and the mill by some 10 degrees, the
towers of Eix Macià by 22, Montserrat by 15 and Sant Fèlix, which stands a kilometre south-west of the tower, by 60.
The valley is about half as deep as it should be. The lower mill, the gardens and the look of the houses are free.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from country_homes import Frame, finish, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, surface

pitch, target = 15., 5.4
angle = radians(pitch)
aim_camera(xyz(0.,-focus*cos(angle),target+focus*sin(angle)),pitch,470.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
skyline = .432


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade,rough,bump in (
        ('Crema','f1e4c4','d8c296',.82,.012), ('Crema fosca','dcc79c','b99e6c',.84,.012), ('Ceràmica vermella','bb412d','96301f',.5,.004), ('Ceràmica rogenca','c64e34','a33a25',.5,.004), ('Ceràmica verda','3f8058','2a5a3e',.46,.004),
        ('Pedra','cbb797','a08a6b',.86,.016), ('Pedra seca','b79c78','7f6748',.92,.05), ('Pedra vella','a98f6e','765f45',.92,.05), ('Conglomerat','c08e6b','8f6048',.9,.03),
        ('Totxo','b3603f','87432c',.86,.012), ('Totxo clar','c87f55','a05a3a',.86,.012), ('Totxo fosc','8c4530','642d21',.86,.012), ('Formigó','c4bcae','9d9486',.86,.012),
        ('Voravia','cdc2b0','ab9f8c',.87,.01), ('Sauló','dcc096','bd9a6b',.92,.012), ('Asfalt','6b696d','514f55',.88,.01), ('Asfalt clar','838081','696668',.88,.01),
        ('Argila','b67a55','7d4b35',.94,.05), ('Gespa','7f9a48','577334',.95,.02), ('Terra','80593b','573a27',.95,.03), ('Terra clara','a67f58','7b5a3e',.95,.03),
        ('Camí','cfae80','a98659',.93,.014), ('Teula','bd6a44','8e462e',.82,.02), ('Teula clara','cf875b','a65f3e',.82,.02), ('Terrat','bb7050','93563a',.84,.012),
        ('Estuc crema','eddbb6','d0b98e',.84,.01), ('Estuc ocre','dcae6e','bb8a4d',.84,.01), ('Estuc blanc','efe8da','d2c8b6',.84,.01), ('Estuc rosa','dba489','ba7f66',.84,.01), ('Estuc gris','c6c0b5','a39c90',.84,.01), ('Estuc terra','c98d68','a66b4b',.84,.01),
        ('Canyís','d8b878','a88446',.9,.03), ('Canya','c9ad6a','94783f',.85,.02), ('Fusta','8a5f3d','5c3c26',.8,.012), ('Fusta vella','a08d76','75654f',.88,.014), ('Uralita','b9b4a8','8f897c',.88,.02),
        ('Escorça','83684e','54402e',.9,.03), ('Escorça clara','b1a48b','847661',.9,.03), ('Roca 0','b08a6b','7a5b46',.92,.05), ('Roca 1','c7a985','917355',.92,.05), ('Còdol','bdb4a4','8b8375',.86,.03)):
    surface(name,tone,rough,texture=(shade,(3.,3.2,3.6),bump))
for name,tone in (
        ('Blanc','f7f3ea'), ('Vermell','c8372b'), ('Blau','2f69a8'), ('Blau clar','7db2d6'), ('Marí','27374f'), ('Verd','3f7f54'), ('Verd fosc','2f5a41'), ('Groc','f0c140'), ('Taronja','e67b2e'), ('Rosa','dd7f97'),
        ('Lila','9c8cc4'), ('Gris','b6b4ae'), ('Gris fosc','5f6166'), ('Beix','d9c8a6'), ('Palla','e6cd8c'), ('Pell','d9a07a'), ('Pell fosca','a56d49'), ('Cabell','392a22'), ('Cabell clar','a67f50'),
        ('Goma','29292d'), ('Persiana','6f8a6d'), ('Ombra','372e2a')):
    surface(name,tone,.6)
surface('Ferro','30353a',.42,.4)
surface('Ferro clar','8f9599',.45,.4)
surface('Zinc','aeb2b4',.35,.5)
surface('Daurat','d9a441',.3,.7)
surface('Vidre fosc','2c3a46',.16,.35)
surface('Fanal','ffd693',.32,glow=6.)
surface('Pilot','ff4030',.32,glow=3.)
surface('Lumbre','ffc27a',.4,glow=2.6)

vidres = []
for i,(tone,shade,tint,gain) in enumerate((
        ('5b7488','35485a','986549',.02), ('66747e','37404d','c78747',.05), ('4e6274','2d3445','ffc065',.6),
        ('4c4b4e','232329','ffbe73',1.6), ('5a4c43','2c2428','ef9340',1.2), ('67605c','2d2b32','ffd291',2.1))):
    vidres.append('Vidre %d'%i)
    bs = surface(vidres[-1],tone,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Pi',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a')),
        ('Alzina',('22382a','2e4a30','3d5d38','4f7142','64864e','7d9b5e','9bb277')),
        ('Plàtan',('33512c','456632','587c39','6f9144','88a653','a3bb62','bdcc78')),
        ('Pollancre',('3a5632','4c6c38','628542','7b9c4f','96b260','afc574','c8d68d')),
        ('Olivera',('45543a','586848','6c7c57','82906a','99a57f','b0b996','c5cbad')),
        ('Xiprer',('1c3323','27442b','345533','436639','547643','698c51','809f61')),
        ('Hort',('2f4f27','406a2f','558237','6d9a42','88b052','a5c568','c1d584')),
        ('Col',('3d5a4a','4f7159','64896b','7c9f7e','97b494','b1c7aa','c9d8c0'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('d3344a','ee7f94','f6c2c4','f7efe0','f2b84a','e2572f','b8406f')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def vessant():
    """Grass that gives way to red clay where the ground is steep."""
    mat = surface('Vessant','8d9b52',.95)
    nt = mat.node_tree
    new, link = nt.nodes.new, nt.links.new
    bs, geo = nt.nodes['Principled BSDF'], new('ShaderNodeNewGeometry')

    def noise(scale, detail=4.):
        n = new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = scale, detail
        link(geo.outputs['Position'],n.inputs['Vector'])
        return n.outputs[0]

    def span(value, low, high):
        n = new('ShaderNodeMapRange')
        n.interpolation_type = 'SMOOTHSTEP'
        link(value,n.inputs[0])
        n.inputs[1].default_value, n.inputs[2].default_value = low, high
        return n.outputs[0]

    def blend(t, a, b):
        n = new('ShaderNodeMix')
        n.data_type = 'RGBA'
        for i,v in ((0,t),(6,a),(7,b)):
            link(v,n.inputs[i]) if hasattr(v,'node') else setattr(n.inputs[i],'default_value',v)
        return n.outputs[2]

    def add(a, b, gain=1.):
        n = new('ShaderNodeMath')
        n.operation = 'MULTIPLY_ADD'
        link(a,n.inputs[0])
        link(b,n.inputs[2])
        n.inputs[1].default_value = gain
        return n.outputs[0]
    up = new('ShaderNodeSeparateXYZ')
    link(geo.outputs['Normal'],up.inputs[0])
    fine = noise(3.4,6.)
    grass = blend(span(noise(.32),.38,.62),blend(span(fine,.3,.7),color('5d7336'),color('8c9d4e')),blend(span(fine,.3,.7),color('8a8547'),color('b9aa62')))
    strata = blend(span(noise(.7),.42,.58),color('b07650'),color('deab70'))
    clay = blend(span(fine,.29,.66),color('80472b'),strata)
    link(blend(span(add(noise(1.5),up.outputs[2],-.42),.52,.66),clay,grass),bs.inputs['Base Color'])
    bump = new('ShaderNodeBump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .4,.06
    link(fine,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    bd._fade(mat,(14.,0.,104.,.44),.1)


vessant()


def escuma():
    """Green stream water that breaks into foam where the mesh says so."""
    mat = surface('Whitewater','2f4a40',.1)
    nt = mat.node_tree
    new, link = nt.nodes.new, nt.links.new
    bs = nt.nodes['Principled BSDF']

    def node(kind, *values, out=0, **options):
        n = new('ShaderNode'+kind)
        for k,v in options.items():
            setattr(n,k,v)
        for i,v in enumerate(values):
            if v is not None:
                link(v,n.inputs[i]) if hasattr(v,'node') else setattr(n.inputs[i],'default_value',v)
        return n.outputs[out]
    way = node('Attribute',attribute_name='Corrent',out='Vector')
    share = node('Attribute',attribute_name='Escuma',out='Fac')

    def noise(scale, detail):
        n = new('ShaderNodeTexNoise')
        link(node('VectorMath',way,scale,operation='MULTIPLY'),n.inputs['Vector'])
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Roughness'].default_value = 1., detail, .62
        return n.outputs[0]
    maths = lambda op,a,b: node('Math',a,b,operation=op)
    field = maths('ADD',maths('MULTIPLY',noise((3.1,.9,1.),4.),.6),maths('MULTIPLY',noise((9.,4.,1.),5.),.4))
    foam = node('MapRange',field,maths('SUBTRACT',.74,maths('MULTIPLY',share,.5)),maths('SUBTRACT',.84,maths('MULTIPLY',share,.42)),interpolation_type='SMOOTHSTEP')

    def blend(t, a, b):
        n = new('ShaderNodeMix')
        n.data_type = 'RGBA'
        for i,v in ((0,t),(6,a),(7,b)):
            link(v,n.inputs[i]) if hasattr(v,'node') else setattr(n.inputs[i],'default_value',v)
        return n.outputs[2]
    link(blend(foam,color('34504a'),blend(node('MapRange',noise((12.,1.4,1.),3.),.36,.62),color('9ab4b2'),color('eef2ee'))),bs.inputs['Base Color'])
    link(maths('ADD',.09,maths('MULTIPLY',foam,.5)),bs.inputs['Roughness'])
    bump = new('ShaderNodeBump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .6,.05
    link(field,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])


escuma()
nt = material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value = .012
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .1
ramp = nt.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color, ramp.elements[1].color = color('2b4a42'), color('5f8578')


def vidre(rng, warm=False):
    return vidres[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

def smooth(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    n, fine = len(points), []
    for i in range(n-1):
        p = [points[max(0,min(n-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(tuple(points[-1][:2]))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        l = hypot(q[0]-p[0],q[1]-p[1])
        while walked < l:
            t = walked/l
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= l
    # The heading of a sample is the mean of its neighbours, or the offsets would show a fan at every knot.
    return [(x,d,atan2(b[1]-a[1],b[0]-a[0])) for (x,d,_),a,b in zip(out,out[:1]+out,out[1:]+out[-1:])]


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def ribbon(f, line, a, b, z, mat, edge=0.):
    """The strip between two offsets of a sampled line, with a short upright edge if asked."""
    for p,q in zip(line,line[1:]):
        (x,d),(u,v),(s,t),(g,h) = beside(p,b),beside(q,b),beside(q,a),beside(p,a)
        f.face([(x,d,z),(u,v,z),(s,t,z),(g,h,z)],mat)
        if edge:
            f.face([(x,d,z-edge),(u,v,z-edge),(u,v,z),(x,d,z)],mat)
            f.face([(s,t,z-edge),(g,h,z-edge),(g,h,z),(s,t,z)],mat)


def signed(line, x, d):
    """Metres from places to a polyline, positive on its right-hand side."""
    # Each tree and house samples one point. Avoid allocating arrays
    # at every segment of the river when planting the valley.
    if not np.ndim(x) and not np.ndim(d):
        x, d, best, side = float(x), float(d), 1e9, 1.
        for p,q in zip(line,line[1:]):
            u, v = q[0]-p[0], q[1]-p[1]
            t = max(0.,min(1.,((x-p[0])*u+(d-p[1])*v)/max(1e-9,u*u+v*v)))
            a, b = x-p[0]-t*u, d-p[1]-t*v
            r = hypot(a,b)
            if r < best-1e-9:
                side = 1. if a*v-b*u >= 0. else -1.
            best = min(best,r)
        return side*best
    x, d = np.asarray(x,float), np.asarray(d,float)
    best, side = np.full(np.broadcast(x,d).shape,1e9), np.ones(np.broadcast(x,d).shape)
    for p,q in zip(line,line[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = np.clip(((x-p[0])*u+(d-p[1])*v)/max(1e-9,u*u+v*v),0.,1.)
        a, b = x-p[0]-t*u, d-p[1]-t*v
        r = np.hypot(a,b)
        side = np.where(r < best-1e-9,np.where(a*v-b*u >= 0.,1.,-1.),side)
        best = np.minimum(best,r)
    return side*best


def suau(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


# --- The valley --------------------------------------------------------------------------------

cingle = [(-52.,-27.6),(-36.,-19.5),(-27.,-15.),(-19.,-10.6),(-12.,-6.6),(-6.,-3.4),(-1.6,-1.7),(2.2,-.1),(4.4,3.2),(5.2,8.5),(5.6,16.),(6.5,28.),(8.2,44.),(10.4,62.),(12.8,84.),(14.4,104.),(15.6,122.)]
riu = [(-56.,-62.),(-34.,-47.),(-24.,-38.6),(-16.,-33.),(-8.,-27.6),(-1.,-23.),(5.,-18.4),(10.,-12.8),(12.8,-6.4),(14.5,.5),(13.4,9.),(14.6,18.),(13.7,27.),(16.4,37.),(16.2,47.),(19.4,58.),(19.6,70.),(22.8,84.),(24.,100.),(27.,122.)]
carretera = [(-37.1,-17.3),(-28.1,-12.8),(-20.2,-8.4),(-13.2,-4.5),(-9.2,-2.3),(-6.6,.2),(-5.2,4.),(-3.2,8.4),(.4,11.6),(4.,12.2),(6.2,9.6),(7.,5.6),(7.4,1.8),(7.9,-1.),(8.7,-3.),(10.6,-4.96)]
vora, llera, caldes = smooth(cingle,.4), smooth(riu,.4), smooth(carretera,.4)
vora_, llera_, caldes_ = [p[:2] for p in vora[::4]], [p[:2] for p in llera[::4]], [p[:2] for p in caldes[::3]]

fons = 5.8                                          # depth of the valley
feixes = (1.9,3.7,5.6,7.6,9.6,12.4)                     # where the walls of the terraces stand, metres from the edge
cotes = (-2.6,-3.2,-3.85,-4.5,-5.15,-5.74)
eix = radians(28.)                                  # the edge left of the tower
resclosa = (3.,-19.9)                               # the weir
llit = 1.7                                          # half the width of the stream
tauler = -2.75                                      # height of the road on the bridge
TORRE = (-1.5,2.)

town = bd.City('Centre',1877,near=14.,far=104.,top=skyline,level=-.09,turn=.5,shrink=.38,cell=(6.8,5.8),storey=.6,pitch=.36,street=.5,haze=(.03,.44),sky=.1,start=-6.)
_d = np.linspace(-70.,130.,401)
_z, _k = np.array([town.base(d)+.09 for d in _d]), np.array([town.size(d) for d in _d])


def llarg(x, d):
    """Metres along the edge, 0 below the tower."""
    return (np.asarray(x,float)-TORRE[0])*cos(eix)+(np.asarray(d,float)-TORRE[1])*sin(eix)


def avall(x, d):
    """Metres along the stream, negative below the weir."""
    return (np.asarray(x,float)-resclosa[0])*.79+(np.asarray(d,float)-resclosa[1])*.61


def mig(d):
    """Half the width of the stream, before it shrinks with the distance."""
    return np.interp(d,(6.,36.,120.),(llit,1.25,1.1))


def rampa(d):
    """Height of the Caldes road on its way down to the bridge."""
    return np.interp(d,(-2.9,-1.,1.8,5.6,9.6,12.2),(tauler,-2.45,-1.9,-1.1,-.3,0.))


def cota(x, d):
    """Height of the ground, for numbers or arrays."""
    x, d = np.asarray(x,float), np.asarray(d,float)
    r, q = signed(vora_,x,d), signed(llera_,x,d)
    base, k = np.interp(d,_d,_z), np.interp(d,_d,_k)
    deep = fons*k*(1.-.92*suau((d-46.)/54.))                     # the valley runs out before the skyline
    a, b = np.maximum(r,0.), np.abs(q)
    west = -deep*(1.-(1.-np.clip(a/np.maximum(a+b,.1)/.55,0.,1.))**1.7)
    steps = np.interp(a,(0.,.25,1.8,1.9,3.68,3.72,5.58,5.62,7.58,7.62,9.58,9.62,12.38,12.42,16.),(0.,-.15,-2.55,-2.6,-2.64,-3.2,-3.24,-3.85,-3.89,-4.5,-4.54,-5.15,-5.19,-5.74,-fons))
    l = llarg(x,d)
    w = suau((l+15.)/1.8)*suau((2.6-l)/1.6)
    gully = (.13*np.sin(2.3*l+1.7*np.sin(.9*l))+.08*np.sin(4.9*l+a))*np.sin(pi*np.clip((a-.15)/2.,0.,1.))*(d < 12.)
    west, steps = west+gully, steps+gully
    west = west*(1.-w)+steps*w
    s = np.abs(signed(caldes_,x,d))
    road = suau((2.-s)/.8)*(d < 14.)*(r > -.6)
    west = west*(1.-road)+(rampa(d)-.15)*road
    e = b/k
    m = suau((d+9.)/10.)
    near = np.interp(e,(0.,10.5,10.6,17.1,17.2,60.),(-fons,-5.7,-5.25,-5.15,-4.7,-4.3))
    east = (1.-m)*near-m*(deep-(deep-.05*k)*suau((e-2.6)/5.4))
    z = np.where(q < 0.,west,east)
    # The bed of the stream, deeper below the weir.
    bed, half = 1.05+.35*suau((-avall(x,d)+.3)/.6)*(d < 14.), mig(d)
    return base+np.where(e < half+.3,np.minimum(z,-deep),z)-k*bed*suau((half+.2-e)/1.)


def terra(x, d):
    return float(cota(x,d))


def ribera():
    """The valley as one net of ribs that follow the edge, the terraces, the stream and the far bank."""
    east = (.7,1.27,1.5,2.5,3.7,5.1,6.7,8.8,8.9,10.9,13.1,15.4,15.5,17.9,20.9,24.3,28.3,33.3,39.3,46.3)
    walls = [.12,.25,.6,1.,1.4,1.8,1.9,2.6,3.2]+[v for a in feixes[1:] for v in (a-.02,a+.02)+((a+.6,a+1.2) if a < 12. else ())]
    line = [p for p in vora if p[0] > -36. and -28. < p[1] < 15.]+[p for p in vora if 15.4 < p[1] < 121.][::2]
    index, ends = [], []
    for p in line:
        ends.append(min(walls[-1],-float(signed(llera_,p[0],p[1]))-(mig(p[1])+1.7)*town.size(p[1])))
        x, d = beside(p,ends[-1])
        index.append(min(range(len(llera)),key=lambda i: hypot(llera[i][0]-x,llera[i][1]-d)))
    # Even steps along the stream, or ribs that share a foot would fold.
    index = [sum(index[max(0,min(len(index)-1,i+j))] for j in range(-7,8))/15.+.004*i for i in range(len(index))]
    ribs = []
    for p,end,at in zip(line,ends,index):
        i = min(len(llera)-2,int(at))
        q = tuple(u+(v-u)*(at-i) for u,v in zip(llera[i],llera[i+1]))
        k, m, half = town.size(p[1]), town.size(q[1]), float(mig(q[1]))
        (x,d), bank = beside(p,end), beside(q,-(half+.7)*m)
        rib = [beside(p,v*k) for v in ((-7.,-3.) if p[1] > 15. else (-.5,-.3))]+[beside(p,0.)]+[beside(p,v*end/walls[-1]) for v in walls]
        rib += [(x+(bank[0]-x)*t,d+(bank[1]-d)*t) for t in (.25,.5,.75)]
        rib += [beside(q,v*m) for v in (-half-.7,-half-.4,-half-.15,-half+.1,-half+.5,-.5,.5,half-.5,half-.1,half+.15,half+.4)]+[beside(q,(half+v)*m) for v in east]
        ribs.append(rib)
    X, D = np.array([[p[0] for p in rib] for rib in ribs]), np.array([[p[1] for p in rib] for rib in ribs])
    Z = cota(X,D)
    Z[:,:2] -= .16*np.interp(D[:,:2],_d,_k)*np.where(D[:,2:3] > 15.,1.,2.4)
    count, first = X.shape[1], 3+len(walls)+3
    for i in range(0,len(ribs)-1,100):
        n = min(100,len(ribs)-1-i)
        points = [tuple(xyz(X[a,b],D[a,b],Z[a,b])) for a in range(i,i+n+1) for b in range(count)]
        faces = [(a*count+b,a*count+b+count,a*count+b+count+1,a*count+b+1) for a in range(n) for b in range(count-1)]
        # The gravel towpath follows a rib of the bank. The width shrinks
        # at the same rate as the stream, with no separate coplanar mesh.
        def bank_material(a,b):
            if b == first+11 and 1.8 < D[i+a,b] < 86.:
                return 2
            return int(first+4 <= b < first+6)
        mesh('Bank',points,faces,['Vessant','Còdol','Sauló'],True,
             [bank_material(a,b) for a in range(n) for b in range(count-1)])


def aigua(name, line, half, level, mat='Fjord', n=6):
    """A ribbon of water, as wide as the stream if half is None. level is a function of (x, d)."""
    points, faces = [], []
    for p in line:
        for j in range(n+1):
            x, d = beside(p,(2.*j/n-1.)*(half or float(mig(p[1]))+.3)*town.size(p[1]))
            points.append(tuple(xyz(x,d,level(p[0],p[1]))))
    for i in range(len(line)-1):
        for j in range(n):
            faces.append((i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j,i*(n+1)+j))
    return mesh(name,points,faces,[mat],True)


def corrent(name, rows, foam):
    """Broken water from rows of points. foam gives the share of white for every row."""
    points, way, share, along = [], [], [], 0.
    for j,row in enumerate(rows):
        if j:
            along += hypot(*(a-b for a,b in zip(row[len(row)//2],rows[j-1][len(row)//2])))
        for i,p in enumerate(row):
            points.append(tuple(xyz(*p)))
            way.append((.9*(i/(len(row)-1.)-.5)*4.,along,0.))
            share.append(foam[j])
    n = len(rows[0])
    faces = [(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(len(rows)-1) for i in range(n-1)]
    ob = mesh(name,points,faces,['Whitewater'],True)
    ob.data.attributes.new('Corrent','FLOAT_VECTOR','POINT').data.foreach_set('vector',[v for p in way for v in p])
    ob.data.attributes.new('Escuma','FLOAT','POINT').data.foreach_set('value',share)


def bressol(rng):
    """The weir: a stone sill, the sheet of water that slides over it and the race below."""
    at = min(llera,key=lambda p: hypot(p[0]-resclosa[0],p[1]-resclosa[1]))
    f, half = Frame('Resclosa',at[0],at[1],0.,degrees(at[2])), llit+.35
    f.shape([(x,y,z) for y in (-half,half) for x,z in ((.35,-7.3),(.35,-6.05),(.1,-6.),(-.16,-6.01),(-1.2,-6.5),(-1.2,-7.3))],
            [tuple(range(6)),tuple(range(11,5,-1))]+[(i,i+6,(i+1)%6+6,(i+1)%6) for i in range(6)],'Pedra')
    for s in (-1,1):
        f.box(-.35,s*(half+.12),-6.35,2.7,.26,1.6,'Pedra')
        f.box(-.35,s*(half+.12),-5.53,2.8,.34,.07,'Conglomerat')
    # The gate of the channel, with its screw.
    g = f.child(.75,half+.12,-5.5)
    for x in (-.24,.24):
        g.box(x,0.,.2,.06,.08,.5,'Fusta')
    g.box(0.,0.,.46,.62,.1,.06,'Fusta')
    g.box(0.,.02,.1,.42,.03,.42,'Fusta vella')
    g.tube((0.,0.,.2),(0.,0.,.72),.016,'Ferro',n=5)
    g.line([(.1*cos(pi*i/4.),.1*sin(pi*i/4.),.7) for i in range(9)],.012,'Ferro',n=4)
    n, sheet, foam = 28, [], []
    for x,z,w in ((.9,-5.935,.04),(.35,-5.94,.12),(.12,-5.95,.2),(-.1,-5.97,.42),(-.3,-6.04,.66),(-.55,-6.16,.8),(-.8,-6.28,.88),(-1.05,-6.4,.96),(-1.25,-6.47,1.),(-1.5,-6.48,1.)):
        row = []
        for i in range(n+1):
            y = (2.*i/n-1.)*(half-.02)
            t = (.03*sin(7.*y+9.*x)+.022*sin(17.*y-5.*x))*min(1.,max(0.,.2-x))
            q = f.p(x-.4*t,y,z+t)
            row.append((q.x*C-q.y*S,q.x*S+q.y*C,q.z))
        sheet.append(row)
        foam.append(w)
    corrent('Resclosa • salt',sheet,foam)
    race, foam = [], []
    for p in [p for p in llera if -38. < float(avall(p[0],p[1])) < -1.1][::-1]:
        r = -float(avall(p[0],p[1]))-1.1
        row = []
        for i in range(17):
            x, d = beside(p,(1.-i/8.)*(llit+.35))
            row.append((x,d,-6.5+(.05*sin(4.1*x+2.3*d)+.03*sin(9.*x-7.*d))*max(.12,1.-r/7.)))
        race.append(row)
        foam.append(max(.16,.96-.17*r))
    corrent('Ripoll • avall',race,foam)
    # Boulders below the weir and along the water.
    k = Frame('Ripoll • rocs')
    for i in range(46):
        p = rng.choice([p for p in llera if -20. < float(avall(p[0],p[1])) < 16.]) if i > 13 else rng.choice([p for p in llera if -5. < float(avall(p[0],p[1])) < -1.6])
        x, d = beside(p,rng.choice((-1,1))*(llit+rng.uniform(-.3,.5)) if i > 13 else rng.uniform(-1.5,1.5))
        t = rng.uniform(.12,.27)
        z = -6.5 if float(avall(x,d)) < 0. else -5.95
        k.lump(x,d,z+.1*t,t,t*rng.uniform(.7,1.),t*rng.uniform(.5,.8),rng.choice(('Còdol','Roca 1','Còdol')),rng,n=7)


# --- Torre de l'Aigua ----------------------------------------------------------------------------

def anells(f, rows, mat, close=True):
    """Walls between closed loops of equal length, from the lowest to the highest."""
    n = len(rows[0])
    faces = [(j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i) for j in range(len(rows)-1) for i in range(n)]
    f.shape([p for row in rows for p in row],faces+([tuple(range((len(rows)-1)*n,len(rows)*n))] if close else []),mat)


def octagon(r, z):
    """The corners of an octagon that measures r to its sides. One side faces the viewer."""
    k = r/cos(pi/8.)
    return [(k*cos(pi/8.+pi/4.*i),k*sin(pi/8.+pi/4.*i),z) for i in range(8)]


def fust(g, rows, mat):
    """An upright of rectangular section from (z, middle, width, depth) rows, the depth along d."""
    anells(g,[[(-.5*w,c-.5*t,z),(.5*w,c-.5*t,z),(.5*w,c+.5*t,z),(-.5*w,c+.5*t,z)] for z,c,w,t in rows],mat)


def torre():
    """Eight leaning piers with a stair winding between them, the tank, the lookout and the tiled dome."""
    f = Frame('Torre de l’Aigua',*TORRE,.04,11.)
    f.z = f.z*.965                                  # so that ball and foot both stay clear of time and chart
    for r,z in ((2.,.07),(1.86,.14)):
        anells(f,[octagon(r,-.1),octagon(r,z)],'Pedra')
    k = 1./cos(pi/8.)
    def pier(z):
        """Middle line of the piers at a height."""
        return 1.62-.5*(z-.14)/5.2
    for i in range(8):
        g = f.child(turn=45.*i+22.5-90.)
        fust(g,[(.1,pier(.1),.36,.42),(.42,pier(.4),.35,.4),(.48,pier(.45),.28,.33)],'Pedra')
        fust(g,[(.44,pier(.44),.25,.3),(5.2,pier(5.2),.18,.22)],'Crema')
        for z in (1.75,3.4):
            fust(g,[(z,pier(z),.27,.31),(z+.09,pier(z),.27,.31)],'Crema fosca')
        fust(g,[(5.12,pier(5.1),.23,.27),(5.24,pier(5.1),.23,.27),(5.34,pier(5.1),.29,.34),(5.42,pier(5.1),.29,.34)],'Crema')
        fust(g,[(5.4,1.13,.19,.24),(5.86,1.2,.2,.46)],'Crema')
    # The stair climbs one and a half turns, a flight from pier to pier.
    flights, rise = 12, 5.2/12.
    for j in range(flights):
        z = .14+rise*j
        a, b = [radians(45.*(j+e)-67.5) for e in (0,1)]
        r, s = pier(z)-.17, pier(z+rise)-.17
        p, q = (r*cos(a),r*sin(a)), (s*cos(b),s*sin(b))
        l, turn = hypot(q[0]-p[0],q[1]-p[1]), degrees(atan2(q[1]-p[1],q[0]-p[0]))
        g = f.child(*p,z,turn)
        g.shape([(0.,0.,-.05),(l,0.,rise-.05),(l,.26,rise-.05),(0.,.26,-.05),(0.,0.,.02),(l,0.,rise+.02),(l,.26,rise+.02),(0.,.26,.02)],
                [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Crema fosca')
        for i in range(6):
            g.box(l*(i+.5)/6.,.13,rise*(i+.5)/6.+.02,l/6.+.01,.244,rise/6.+.02,'Crema')
        for y in (0.,.26):
            g.tube((0.,y,.3),(l,y,rise+.3),.012,'Ferro',n=4)
            for i in range(5):
                t = (i+.5)/5.
                g.tube((l*t,y,rise*t),(l*t,y,rise*t+.3),.007,'Ferro',n=3)
        g.box(0.,.13,.0,.3,.34,.07,'Crema')
    f.tube((0.,0.,.1),(0.,0.,5.9),.075,'Ferro clar',n=8)
    f.tube((.2,.1,.1),(.2,.1,5.9),.035,'Ferro clar',n=6)
    # The tank, eight-sided outside and round within.
    anells(f,[octagon(r,z) for r,z in ((.5,5.84),(1.24,5.84),(1.32,5.92),(1.32,6.02),(1.24,6.06),(1.2,6.16))],'Crema',False)
    anells(f,[octagon(1.16,6.1),octagon(1.13,7.8)],'Crema')
    anells(f,[octagon(r,z) for r,z in ((1.17,7.74),(1.22,7.82),(1.34,7.9),(1.4,7.96),(1.4,8.04))],'Crema')
    for i in range(8):
        g = f.child(turn=45.*i+22.5-90.)
        fust(g,[(6.1,1.16*k,.24,.12),(7.78,1.13*k,.22,.12)],'Crema')
        fust(g,[(8.04,1.02*k,.24,.22),(9.12,1.*k,.22,.22)],'Crema')
        g = f.child(turn=45.*i).child(0.,-1.145)
        g.box(0.,-.005,6.95,.58,.03,1.22,'Pedra')
        for x in (-.31,-.105,.105,.31):
            g.box(x,-.02,6.95,.05,.05,1.3,'Crema')
        for z in (6.3,7.6):
            g.box(0.,-.02,z,.66,.05,.07,'Crema')
        # An opening of the lookout, square with a shallow arch, and its iron balcony.
        h = f.child(turn=45.*i).child(0.,-1.)
        arch = [(.27*cos(pi*t/6.),8.78+.09*sin(pi*t/6.)) for t in range(7)]
        h.prism([(.27,8.04),(.42,8.04),(.42,9.12),(-.42,9.12),(-.42,8.04),(-.27,8.04)]+arch[::-1],-.06,.12,'Crema')
        for x in (-.31,.31):
            h.tube((x,-.31,8.04),(x,-.31,8.4),.013,'Ferro',n=4)
            h.tube((x,-.31,8.39),(x,-.06,8.39),.011,'Ferro',n=4)
        for z in (8.1,8.39):
            h.tube((-.31,-.31,z),(.31,-.31,z),.013,'Ferro',n=4)
        for j in range(7):
            x = -.255+.085*j
            h.line([(x,-.31,8.1),(x,-.345,8.18),(x,-.31,8.39)],.006,'Ferro',n=3)
    anells(f,[octagon(r,z) for r,z in ((.98,9.1),(1.1,9.14),(1.22,9.22),(1.28,9.27),(1.28,9.34),(1.14,9.38))],'Crema')
    # The dome: glazed panels in two reds between green ribs, a green lozenge on every side.
    rows = ((9.36,1.13),(9.44,1.13),(9.6,1.115),(9.76,1.055),(9.92,.975),(10.08,.88),(10.24,.77),(10.4,.64),(10.55,.495),(10.7,.34),(10.86,.2))
    cuts = (0.,.12,.31,.5,.69,.88,1.)
    for j,((z,r),(y,s)) in enumerate(zip(rows,rows[1:])):
        low, high = octagon(r,z), octagon(s,y)
        for i in range(8):
            at = lambda ring,t: tuple(p+(q-p)*t for p,q in zip(ring[i],ring[(i+1)%8]))
            for m,(a,b) in enumerate(zip(cuts,cuts[1:])):
                green = m in (0,5) or j in (0,9) or j in (3,4) and m in (2,3)
                f.face([at(low,a),at(low,b),at(high,b),at(high,a)],'Ceràmica verda' if green else ('Ceràmica vermella','Ceràmica rogenca')[(j+m)%2])
            f.tube(low[i],high[i],.035,'Ceràmica verda',n=5)
    anells(f,[octagon(r,z) for r,z in ((.2,10.84),(.27,10.88),(.27,10.95),(.17,10.97),(.17,11.1),(.23,11.12),(.23,11.16))],'Crema')
    anells(f,[octagon(r,z) for r,z in ((.21,11.16),(.09,11.38),(.04,11.56))],'Ceràmica verda')
    f.lump(0.,0.,11.64,.1,.1,.1,'Daurat',n=10,bands=6)
    f.tube((0.,0.,11.7),(0.,0.,12.05),.012,'Ferro',.005,4)
    # Lamps at the foot of the piers and on their capitals, one in the stair and one in the lookout.
    for a in (-150.,-90.,-30.,-210.):
        c, s = cos(radians(a)), sin(radians(a))
        f.light('Focus de la torre',(2.6*c,2.6*s,.14),58.,.2,'ffd9a4',(1.1*c,1.1*s,4.4))
        f.box(2.6*c,2.6*s,.07,.14,.14,.12,'Ferro')
    for a in (-168.75,-123.75,-78.75,-33.75,11.25):
        c, s = cos(radians(a)), sin(radians(a))
        f.light('Focus del dipòsit',(2.05*c,2.05*s,5.3),26.,.2,'ffd9a4',(1.12*c,1.12*s,7.5))
    for a in (-135.,-90.,-45.):
        c, s = cos(radians(a)), sin(radians(a))
        f.light('Focus de la cúpula',(1.9*c,1.9*s,8.7),9.,.15,'ffe2b8',(.7*c,.7*s,10.2))
    f.light('Escala',(0.,.1,2.6),12.,.12,'ffc27c')
    f.light('Mirador',(0.,0.,8.75),12.,.12,'ffc27c')


# --- Pont de la Salut ------------------------------------------------------------------------------

pont_at, pont_turn = (8.7,-3.), -46.


def pont():
    """Seven brick arches on thick piers, with the wider concrete deck of 1953."""
    f = Frame('Pont de la Salut',*pont_at,0.,pont_turn)
    R, pier, w, n = 1.42, .95, 1.5, 12
    first, pitch_ = 2.2, 2.*R+pier
    crown = tauler-.42
    spring = crown-R
    ends = first+7*pitch_-pier
    def wall(x0, x1, low, high, mat='Conglomerat'):
        for s in (-1,1):
            quad = [(x0,s*.5*w,low[0]),(x1,s*.5*w,low[1]),(x1,s*.5*w,high),(x0,s*.5*w,high)]
            f.face(quad if s < 0 else quad[::-1],mat)
    wall(-.6,first,(-7.4,-7.4),tauler-.1)
    wall(ends,ends+4.,(-7.4,-7.4),tauler-.1)
    for i in range(7):
        c = first+R+pitch_*i
        arc = [(c-R*cos(pi*k/n),spring+R*sin(pi*k/n)) for k in range(n+1)]
        for (a,b),(p,q) in zip(arc,arc[1:]):
            wall(a,p,(b,q),tauler-.1)
            f.face([(a,.5*w,b),(p,.5*w,q),(p,-.5*w,q),(a,-.5*w,b)],'Totxo')
        rim = [(c-(R+.2)*cos(pi*k/n),spring+(R+.2)*sin(pi*k/n)) for k in range(n+1)]
        for s in (-1,1):
            y, o = s*.5*w, s*(.5*w+.035)
            for (a,b),(p,q),(g,h),(u,v) in zip(arc,arc[1:],rim,rim[1:]):
                front, top, low = [(a,o,b),(p,o,q),(u,o,v),(g,o,h)], [(g,o,h),(u,o,v),(u,y,v),(g,y,h)], [(a,y,b),(p,y,q),(p,o,q),(a,o,b)]
                for quad in (front,top,low):
                    f.face(quad if s < 0 else quad[::-1],'Totxo clar')
        if i < 6:
            x = c+R+.5*pier
            wall(c+R,c+R+pier,(spring,spring),tauler-.1)
            f.box(x,0.,.5*(spring-7.6),pier,w,spring+7.6,'Conglomerat')
            f.box(x,0.,spring+.02,pier+.12,w+.12,.12,'Totxo clar')
            f.box(x,0.,-6.6,pier+.2,w+.3,1.7,'Pedra')
    for x in (first-.06,ends+.06):
        f.box(x,0.,spring+.02,.2,w+.12,.12,'Totxo clar')
    # Deck, brackets, kerbs and railings.
    l, m = ends+4.6, .5*(ends+4.)-.3
    f.box(m,0.,tauler-.08,l,2.36,.14,'Formigó')
    f.box(m,0.,tauler-.004,l,1.66,.03,'Asfalt')
    for s in (-1,1):
        f.box(m,s*1.,tauler+.03,l,.34,.09,'Voravia')
        for i in range(round(l/.62)):
            f.box(-.3+.62*i,s*.97,tauler-.22,.09,.42,.15,'Formigó')
        for i in range(round(l/1.24)+1):
            f.box(min(l-.6,-.55+1.24*i),s*1.14,tauler+.22,.07,.07,.36,'Formigó')
        for z in (.18,.28,.38):
            f.tube((-.6,s*1.14,tauler+z),(l-.6,s*1.14,tauler+z),.014 if z < .3 else .02,'Ferro clar',n=4)
    for i in range(round(l/.8)):
        f.box(.1+.8*i,0.,tauler+.014,.36,.03,.008,'Blanc')
    for i in range(6):
        g = f.child(2.4+4.74*i,1.08 if i%2 else -1.08,tauler+.06)
        fanal(g,1.25,i in (0,1,2,3,4),24.,0.)
    return f


# --- Trees -----------------------------------------------------------------------------------

def pi_pinyer(f, h, r, rng, count=11):
    """An umbrella pine: a leaning trunk that forks high up under a flat, dense crown."""
    lean = rng.uniform(.02,.12)*h
    fork = (lean*.5,0.,.58*h)
    f.tube((0.,0.,-.06),fork,.032*h**.8,'Escorça',.022*h**.8,n=6)
    for i in range(4):
        a = 1.57*i+rng.random()
        f.tube(fork,(lean+.56*r*cos(a),.56*r*sin(a),.82*h),.016*h**.8,'Escorça',.008*h**.8,n=4)
    crown = f.child(lean,0.,0.,name='Pinus pinea • cingle')
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.74*sqrt((i+.2)/count)
        s = r*rng.uniform(.34,.44)
        crown.spray(q*cos(a),q*sin(a),h*(.91-.07*(q/r)**2)+rng.uniform(-.02,.02)*h,s,s,s*.52,'Pi %d'%rng.choice((2,3,3,4)),rng,n=6)
    crown.finish_crown(first)


def pi_blanc(f, h, r, rng, count=9):
    """An Aleppo pine: an open, uneven crown on a bent trunk."""
    lean = rng.uniform(-.1,.1)*h
    f.line([(0.,0.,-.06),(.3*lean,0.,.34*h),(lean,0.,.8*h)],.026*h**.85,'Escorça',n=5)
    crown = f.child(name='Pinus pinea • cingle')
    first = len(crown.parts.faces)
    for i in range(count):
        t = (i+.5)/count
        a, q = 2.39996*i+rng.random(), r*(.66-.46*t)*rng.uniform(.6,1.05)
        s = r*rng.uniform(.5,.64)*(1.05-.35*t)
        crown.spray(lean*(.4+.6*t)+q*cos(a),q*sin(a),h*(.36+.56*t),s,s,s*.66,'Pi %d'%rng.choice((3,3,4,4,5)),rng,n=6)
    crown.finish_crown(first)


def xiprer(f, h, rng):
    f.tube((0.,0.,-.03),(0.,0.,.3*h),.024*h,'Escorça',.016*h,n=5)
    crown = f.child(name='Crown clusters • xiprers')
    first = len(crown.parts.faces)
    for i in range(6):
        s = h*(.105-.013*i)
        crown.spray(.01*h*sin(2.*i),0.,h*(.18+.144*i),s,s,.13*h,'Xiprer %d'%(1+(i+rng.randint(0,2))%4),rng,n=5)
    crown.finish_crown(first)


def arbre(f, h, r, rng, family='Plàtan', count=8, name='Crown clusters • arbres', flat=.8, bark='Escorça clara', fruit=None):
    """A broadleaf tree: a forked trunk under a crown of sprays."""
    lean = rng.uniform(-.03,.03)*h
    fork = (lean,0.,.42*h)
    f.tube((0.,0.,-.06),fork,.024*h**.9+.01,bark,.018*h**.9,n=6)
    middle = h-r*flat*.86
    for i in range(3):
        a = 2.1*i+rng.random()
        f.tube(fork,(lean+.4*r*cos(a),.4*r*sin(a),middle),.014*h**.9,bark,.006*h**.9,n=4)
    crown = f.child(lean,0.,0.,name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.15)/count)
        s = r*rng.uniform(.4,.52)
        crown.spray(q*cos(a),q*sin(a),middle+(.34*r-.72*q)*flat+rng.uniform(-.06,.06)*r,s,s,s*flat*1.05,'%s %d'%(family,rng.choice((2,2,3,3,4))),rng,n=6)
    for i in range(16 if fruit else 0):
        a, z = 2.39996*i, rng.uniform(-.5,.4)
        q = .92*r*sqrt(1.-z*z)
        crown.lump(q*cos(a),q*sin(a),middle+z*r*flat,.045,.045,.045,fruit,n=5,bands=2)
    crown.finish_crown(first)


def pollancre(f, h, rng):
    """A poplar by the water, tall and narrow."""
    f.tube((0.,0.,-.1),(0.,0.,.5*h),.03*h**.8,'Escorça clara',.012*h**.8,n=6)
    crown = f.child(name='Crown clusters • pollancres')
    first = len(crown.parts.faces)
    for i in range(9):
        t = (i+.5)/9.
        s = h*.15*sin(pi*(.18+.74*t))*rng.uniform(.9,1.1)
        a, q = 2.4*i+rng.random(), .3*s
        crown.spray(q*cos(a),q*sin(a),h*(.24+.72*t),s,s,.1*h,'Pollancre %d'%rng.choice((2,3,3,4)),rng,n=6)
    crown.finish_crown(first)


def mata(f, r, rng, family='Alzina', bloom=None):
    """A shrub, some of them in flower."""
    crown = f.child(name='Crown clusters • mates')
    first = len(crown.parts.faces)
    for i in range(2):
        a = 3.1*i+rng.random()
        crown.spray(.36*r*cos(a),.36*r*sin(a),.55*r,.7*r,.7*r,.6*r,'%s %d'%(family,rng.choice((2,3,3,4))),rng,n=6)
    if bloom is not None:
        for i in range(18):
            a, z = 2.39996*i, rng.uniform(.25,1.)
            q = r*1.02*sqrt(max(.05,1.-(1.35*z-.5)**2))
            leaf(crown,(q*cos(a),q*sin(a),1.1*r*z+.1*r),.3*r,.2*r,a+rng.uniform(-1.,1.),.12*r,'Flor %d'%bloom)
    crown.finish_crown(first)


def canyar(f, r, h, rng, count=16):
    """A stand of giant reed: canes with arching leaves and pale plumes."""
    crown = f.child(name='Bank scrub • canyar')
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i, r*sqrt((i+.3)/count)
        x, d, tall = q*cos(a), q*sin(a), h*rng.uniform(.7,1.05)
        lean, turn = rng.uniform(.04,.2)*tall, rng.uniform(0.,2.*pi)
        u, v = x+lean*cos(turn), d+lean*sin(turn)
        crown.tube((x,d,-.06),(u,v,tall),.012,'Hort 4',.006,3)
        for j in range(5):
            t = .28+.16*j+rng.uniform(-.04,.04)
            leaf(crown,(x+(u-x)*t,d+(v-d)*t,tall*t),rng.uniform(.2,.32)*h,.028*h,2.4*j+turn+rng.random(),rng.uniform(-.02,.12)*h,'%s %d'%(rng.choice(('Pollancre','Hort')),rng.randint(2,5)))
        if i%3 == 0:
            crown.lump(u,v,tall+.09,.028,.028,.12,'Palla',rng,n=5)
    crown.finish_crown(first)


def atzavara(f, r, rng):
    """An agave on the dry slope."""
    g = f.child(name='Terrace flowers • atzavares')
    for i in range(13):
        a, lift = 2.39996*i, .25+.75*i/13.
        l = r*(1.05-.3*lift)
        c, s = cos(a), sin(a)
        tip, mid = (l*c*(1.2-lift),l*s*(1.2-lift),l*lift*1.1), (.45*l*c,.45*l*s,.42*l*lift+.05*r)
        for side in (-1,1):
            e = (mid[0]-side*.13*r*s,mid[1]+side*.13*r*c,mid[2]+.05*r)
            g.face([(0.,0.,0.),e,tip][::side],'Col %d'%(2+(i+(side > 0))%3))


def figuera_de_moro(f, r, rng):
    """A prickly pear: pads upon pads."""
    g = f.child(name='Terrace flowers • figueres de moro')
    for i in range(5):
        a, x, d, z, s = 1.26*i+rng.random(), 0., 0., .1*r, .34*r
        for j in range(3):
            lean = rng.uniform(.1,.5)
            x, d, z = x+s*lean*cos(a), d+s*lean*sin(a), z+s*.9
            g.child(x,d,z,rng.uniform(0.,180.)).lump(0.,0.,0.,.62*s,.14*s,.72*s,'Col %d'%rng.choice((1,2,2,3)),n=7,bands=4)
            a += rng.uniform(-1.,1.)
            s *= .86


# --- People and small things -------------------------------------------------------------------

cloths = ('Blanc','Blanc','Blau','Vermell','Groc','Verd','Blau clar','Rosa','Lila','Marí','Taronja','Beix','Gris')


def persona(f, rng, h=.41, coat=None, hat=False):
    h *= rng.uniform(.9,1.08)
    coat = coat or rng.choice(cloths)
    legs, skin = rng.choice(('Marí','Marí','Gris fosc','Beix','Fusta','Blau')), rng.choice(('Pell','Pell','Pell fosca'))
    step = rng.uniform(.02,.1)*h
    if rng.random() < .2 and not hat:
        f.tube((0.,0.,.2*h),(0.,0.,.5*h),.15*h,coat,.08*h,n=6)
        legs = skin
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.04*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,coat,.12*h,n=6)
    f.lump(0.,0.,.9*h,.062*h,.068*h,.082*h,skin,n=6,bands=3)
    if hat:
        f.tube((0.,0.,.95*h),(0.,0.,.97*h),.17*h,'Palla',.16*h,8)
        f.tube((0.,0.,.96*h),(0.,0.,1.04*h),.085*h,'Palla',.07*h,7)
    else:
        f.lump(0.,.018*h,.93*h,.07*h,.07*h,.07*h,rng.choice(('Cabell','Cabell','Cabell','Cabell clar','Gris','Beix')),n=6,bands=3)


def banc(f):
    """A slatted bench, seen from its front."""
    for i in range(2):
        f.box(0.,-.04+.08*i,.13,.56,.06,.02,'Fusta')
    f.box(0.,.09,.23,.56,.02,.08,'Fusta')
    for s in (-1,1):
        f.line([(s*.22,-.06,0.),(s*.22,-.05,.12),(s*.22,.08,.12),(s*.22,.1,.28)],.01,'Ferro',n=3)


def fanal(f, h=1.1, light=True, watts=6., arm=0.):
    """A lamp post, with its head on an arm along x if asked."""
    f.tube((0.,0.,0.),(0.,0.,.12*h),.034,'Ferro',.026,6)
    f.tube((0.,0.,.1*h),(0.,0.,h),.018,'Ferro',.012,5)
    if arm:
        f.line([(0.,0.,.94*h),(.6*arm,0.,1.02*h),(arm,0.,1.02*h)],.01,'Ferro',n=4)
    f.tube((arm,0.,.97*h),(arm,0.,1.03*h),.05,'Fanal',.035,7)
    f.tube((arm,0.,1.03*h),(arm,0.,1.07*h),.065,'Ferro',.02,7)
    if light:
        f.light('Fanal',(arm,0.,.92*h),watts,.1,'ffc583')


paints = ('Blanc','Blanc','Gris','Gris','Gris fosc','Vermell','Blau','Marí','Beix','Blau clar')


def cotxe(f, paint, l=.98, van=False):
    """A small car, nose towards +x."""
    f.box(0.,0.,.155*l,l,.42*l,.13*l,paint)
    top = .42*l if van else .35*l
    a, b, c, e = (-.48,.32,-.46,.2) if van else (-.42,.28,-.3,.1)
    low = [(a*l,-.2*l),(b*l,-.2*l),(b*l,.2*l),(a*l,.2*l)]
    up = [(c*l,-.165*l),(e*l,-.165*l),(e*l,.165*l),(c*l,.165*l)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*l),(*low[j],.22*l),(*up[j],top),(*up[i],top)],paint if van and i != 1 else 'Vidre fosc')
    f.box((c+e)*.5*l,0.,top+.008*l,(e-c)*l+.02*l,.35*l,.025*l,paint)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*l,s*.17*l,.085*l),(u*l,s*.216*l,.085*l),.085*l,'Goma',n=8)
    for s in (-1,1):
        f.box(.5*l,s*.14*l,.17*l,.012*l,.08*l,.04*l,'Fanal')
        f.box(-.5*l,s*.15*l,.18*l,.012*l,.07*l,.04*l,'Pilot')


def autobus(f, l=2.7):
    """A town bus, nose towards +x."""
    f.box(0.,0.,.19*l,l,.23*l,.24*l,'Verd')
    f.box(0.,0.,.225*l,l*1.004,.236*l,.095*l,vidres[4])
    for i in range(7):
        f.box((i/6-.5)*.97*l,0.,.225*l,.014*l,.24*l,.1*l,'Verd')
    f.box(0.,0.,.315*l,.97*l,.22*l,.02*l,'Blanc')
    f.box(-.1*l,0.,.335*l,.3*l,.15*l,.03*l,'Gris')
    for u in (-.32,.32):
        for s in (-1,1):
            f.tube((u*l,s*.09*l,.05*l),(u*l,s*.12*l,.05*l),.05*l,'Goma',n=8)


# --- Houses ------------------------------------------------------------------------------------------

pintures = (('Estuc crema','Estuc blanc'),('Estuc ocre','Estuc blanc'),('Estuc blanc','Estuc gris'),('Totxo','Estuc blanc'),('Totxo clar','Estuc crema'),('Estuc rosa','Estuc blanc'),('Estuc gris','Estuc blanc'),('Estuc terra','Estuc crema'),('Estuc blanc','Estuc ocre'))
tendals = ('Verd','Verd fosc','Taronja','Vermell','Groc','Blau','Beix','Blanc')


def tendal(f, x, d, z, w, l, drop, cloth):
    """A striped awning that slopes down towards the viewer."""
    n = max(3,round(w/.12))
    for i in range(n):
        a, b = x-.5*w+w*i/n, x-.5*w+w*(i+1)/n
        f.shape([(a,d,z),(b,d,z),(b,d-l,z-drop),(a,d-l,z-drop),(a,d-l,z-drop-.06),(b,d-l,z-drop-.06)],[(3,2,1,0),(4,5,2,3)],cloth if i%2 == 0 else 'Blanc')


def terrat(f, w, l, z, rng, trim, tone):
    """A roof in use: tiles, parapet, stair head, washing, an awning, tanks and pots."""
    f.box(0.,l*.5,z+.01,w-.1,l-.1,.03,rng.choice(('Terrat','Terrat','Terrat','Estuc gris')))
    for x,d,a,b in ((0.,.035,w,.07),(0.,l-.035,w,.07),(-w*.5+.03,l*.5,.06,l-.14),(w*.5-.03,l*.5,.06,l-.14)):
        f.box(x,d,z+.11,a,b,.22,tone)
        f.box(x,d,z+.235,a+.01 if a > .1 else a-.004,b+.02,.03,trim)
    x, d = rng.choice((-.23,.23))*w, l*rng.uniform(.6,.72)
    f.box(x,d,z+.3,.5,.66,.6,tone)
    f.box(x,d,z+.62,.58,.74,.05,rng.choice(('Teula','Estuc gris',trim)))
    f.box(x-(.255 if x > 0. else -.255),d-.1,z+.24,.02,.22,.44,'Persiana')
    kind = rng.random()
    if kind < .4:
        for s in (-1,1):
            f.tube((s*w*.36,l*.26,z),(s*w*.36,l*.26,z+.46),.01,'Ferro',n=3)
        f.tube((-w*.36,l*.26,z+.45),(w*.36,l*.26,z+.45),.005,'Ferro',n=3)
        for i in range(5):
            f.box(w*(-.28+.14*i),l*.26,z+.33-.015*(i%2),w*.1,.01,.21-.035*(i%3),rng.choice(('Blanc','Blanc','Blau clar','Vermell','Groc','Rosa')))
    elif kind < .75:
        cloth, y = rng.choice(tendals), l*.46
        for s in (-1,1):
            f.tube((s*w*.37,y-.7,z),(s*w*.37,y-.7,z+.42),.01,'Ferro clar',n=3)
            f.tube((s*w*.37,y,z),(s*w*.37,y,z+.56),.01,'Ferro clar',n=3)
        tendal(f,0.,y,z+.56,w*.8,.74,.13,cloth)
        f.box(-.1*w,y-.4,z+.14,.3,.22,.02,'Blanc')
        f.tube((-.1*w,y-.4,z),(-.1*w,y-.4,z+.14),.012,'Blanc',n=4)
    else:
        for i in range(2):
            f.tube((w*(-.22+.36*i),l*.28,z),(w*(-.22+.36*i),l*.28,z+.36),.15,rng.choice(('Uralita','Estuc blanc','Blau clar')),.15,9)
    f.box(-x*.7,l*.87,z+.12,.26,.17,.2,'Blanc')
    if rng.random() < .6:
        g, y = f.child(name='Terrace flowers • terrats'), rng.choice((.17,l-.17))
        for i in range(rng.randint(3,6)):
            u = w*rng.uniform(-.4,.4)
            f.tube((u,y,z+.02),(u,y,z+.13),.05,'Teula clara',.065,6)
            g.lump(u,y,z+.24,.11,.1,.13,'Alzina %d'%rng.choice((2,3,4)),rng,n=6)
            if rng.random() < .5:
                g.lump(u+.03,y-.05,z+.31,.05,.05,.05,'Flor %d'%rng.choice((0,1,4,6)),rng,n=5,bands=2)
    f.tube((x,d,z+.6),(x,d,z+1.25),.008,'Ferro',n=3)
    for k in range(3):
        f.tube((x-.13,d,z+1.04+.08*k),(x+.13,d,z+1.04+.08*k),.005,'Ferro',n=3)


def teulada(f, w, l, z, rise, trim, wall):
    """Two tiled slopes with their rows of channels, ridge along the street."""
    tone, other = 'Teula', 'Teula clara'
    e = .1
    f.box(0.,l*.5,z+.02,w+.03,l+2*e,.05,trim)
    for (d0,d1),flip in (((-e,l*.5),1),((l+e,l*.5),-1)):
        f.face([(-w*.5-.02,d0,z+.05),(w*.5+.02,d0,z+.05),(w*.5+.02,d1,z+.05+rise),(-w*.5-.02,d1,z+.05+rise)][::flip],tone)
        n = max(4,round(w/.17))
        for i in range(n):
            x = w*((i+.5)/n-.5)
            f.shape([(x-.045,d0,z+.05),(x+.045,d0,z+.05),(x+.045,d1,z+.05+rise),(x-.045,d1,z+.05+rise),(x,d0,z+.1),(x,d1,z+.1+rise)],[(0,4,5,3)[::flip],(4,1,2,5)[::flip],(0,1,4)[::flip]],other if i%3 == 1 else tone)
    foot = z+.05+rise*e/(l*.5+e)
    for s in (-1,1):
        x = s*w*.5
        f.face([(x,0.,z),(x,l,z),(x,l,foot),(x,l*.5,z+.05+rise),(x,0.,foot)][::s],wall)
    f.tube((-w*.5-.03,l*.5,z+.07+rise),(w*.5+.03,l*.5,z+.07+rise),.045,other,n=5)
    if w > 1.:
        f.box(.26*w,.68*l,z+.4+.4*rise,.2,.2,.56,wall)
        f.box(.26*w,.68*l,z+.7+.4*rise,.26,.26,.04,trim)


def casa(f, w, l, floors, rng, flat=None, side=0):
    """A narrow town house, front at -d: door and window below, balconies above. side shows a flank."""
    tone, trim = rng.choice(pintures)
    s, low = .68, .8
    top, bays = low+s*floors, max(1,round(w/.72))
    f.box(0.,l*.5,top*.5-.2,w,l,top+.4,tone)
    f.box(0.,-.01,.12,w-.01,.03,.24,'Pedra')
    door = rng.randrange(bays)
    for i in range(bays):
        x = w*((i+.5)/bays-.5)
        if i == door:
            f.box(x,-.012,.33,.27,.03,.6,rng.choice(('Fusta','Persiana','Verd fosc','Ferro')))
            f.box(x,-.02,.66,.36,.05,.05,trim)
        elif rng.random() < .35:
            f.box(x,-.012,.31,w/bays*.72,.03,.56,rng.choice(('Persiana','Gris','Fusta','Ferro clar')))
        else:
            f.box(x,-.012,.44,.32,.03,.38,vidre(rng,True))
            f.box(x,-.02,.23,.4,.05,.04,trim)
    modern = floors > 2
    cloth = rng.choice(tendals)
    for j in range(floors):
        z = low+s*j
        f.box(0.,-.012,z-.01,w,.035,.04,trim)
        if modern:
            f.box(0.,-.16,z+.02,w*.92,.32,.05,trim)
            f.box(0.,-.31,z+.13,w*.92,.02,.2,tone if j%2 else trim)
        for i in range(bays):
            x = w*((i+.5)/bays-.5)
            f.box(x,-.01,z+.32,.34,.02,.52,trim)
            f.box(x,-.018,z+.3,.26,.03,.46,vidre(rng))
            if not modern:
                if rng.random() < .4:
                    f.box(x,-.03,z+.42,.27,.025,.24,'Persiana')
                if j == 0 or rng.random() < .3:
                    f.box(x,-.09,z+.05,.46,.18,.03,trim)
                    f.box(x,-.175,z+.27,.46,.012,.014,'Ferro')
                    for k in range(5):
                        f.box(x-.2+.1*k,-.175,z+.16,.01,.01,.22,'Ferro')
        if modern and rng.random() < .75:
            tendal(f,0. if bays < 3 or rng.random() < .5 else rng.choice((-.25,.25))*w,-.02,z+.6,w*(.88 if bays < 3 else .5),.34,.14,cloth)
    if side:
        g = f.child(side*w*.5,l*.5,0.,90.*side)
        for j in range(floors+1):
            for x in (-.27*l,.2*l):
                if rng.random() < .7:
                    g.box(x,-.01,(low+s*(j-1) if j else .1)+.36,.26,.03,.38,vidre(rng))
    f.box(0.,-.03,top-.02,w+.02,.1,.07,trim)
    if flat if flat is not None else rng.random() < .68 or modern:
        terrat(f,w,l,top,rng,trim,tone)
        if not modern:
            for i in range(max(3,round(w/.2))):
                f.box(w*((i+.5)/max(3,round(w/.2))-.5),-.02,top+.12,.05,.05,.18,trim)
            f.box(0.,-.02,top+.236,w,.07,.04,trim)
    else:
        teulada(f,w,l,top,.24*l,trim,tone)
    return top


def illes(rng):
    """Three rows of houses along the edge of the plateau, left of the tower."""
    line = [p for p in vora if -38. < p[0] < -4.6]
    def row(offset, turn, storeys, name, stop=0.):
        g, walked, i = Frame(name), 0, 0
        while walked < len(line)-3:
            w = rng.choice((1.25,1.3,1.4,1.5,1.6,2.1,2.4))
            k = min(len(line)-1,walked+round(w/.4))
            p, q = beside(line[walked],offset), beside(line[k],offset)
            if q[0] > stop:
                break
            a, w = atan2(q[1]-p[1],q[0]-p[0]), hypot(q[0]-p[0],q[1]-p[1])*1.003
            casa(g.child(.5*(p[0]+q[0]),.5*(p[1]+q[1]),0.,degrees(a)+turn),w,2.3+rng.uniform(-.15,.2),storeys[i%len(storeys)]+(w > 2.),rng,side=1 if turn == 0. else -1)
            walked, i = k, i+1
    row(-3.7,0.,(1,1,2,1,2,1,1,2,1,2,3,1),'Cases • passeig',-6.4)
    row(-9.6,180.,(2,1,2,2,1,3,2,1,2),'Cases • carrer',-8.)
    row(-11.5,0.,(1,2,1,2,2,1,3,2),'Cases • segona fila',-8.6)


# --- Gardens --------------------------------------------------------------------------------------------

def canyis(f, a, b, h, rng):
    """A reed fence between two points, uneven at the top."""
    n = max(2,round(hypot(b[0]-a[0],b[1]-a[1])/.11))
    turn = degrees(atan2(b[1]-a[1],b[0]-a[0]))
    w = hypot(b[0]-a[0],b[1]-a[1])/n
    z = lambda t: a[2]+(b[2]-a[2])*t
    for i in range(n):
        t, tall = (i+.5)/n, h*rng.uniform(.9,1.1)
        f.child(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z(t),turn).box(0.,0.,.5*tall-.04,w*.96,.018,tall+.08,rng.choice(('Canyís','Canyís','Canya')))
    for i in range(0,n+1,8):
        t = i/n
        f.tube((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z(t)-.1),(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z(t)+h*1.18),.013,'Fusta',n=4)


def hort(f, w, l, kind, rng):
    """A bed of w x l metres, its rows along x, the front at d = 0."""
    g = f.child(name='Terrace flowers • horts')
    f.box(0.,.5*l,-.03+.0008*(int(w*317.+l*211.)%8),w,l,.09,'Terra' if rng.random() < .7 else 'Terra clara')      # neighbours overlap
    step = {'enciam':.2,'col':.27,'tomaquera':.4,'mongetera':.46,'carxofa':.42,'carbassa':.5,'blat':.26,'flors':.22,'guaret':.18}[kind]
    n = max(1,int((l-.08)/step))
    for j in range(n):
        d = step*(j+.5)+.5*(l-n*step)
        f.shape([(-.5*w+.04,d-.07,.015),(.5*w-.04,d-.07,.015),(.5*w-.04,d+.07,.015),(-.5*w+.04,d+.07,.015),(-.5*w+.04,d,.06),(.5*w-.04,d,.06)],[(0,1,5,4),(4,5,2,3),(0,4,3),(1,2,5)],'Terra')
        if kind == 'guaret':
            continue
        if kind in ('tomaquera','mongetera'):
            tall = .36 if kind == 'tomaquera' else .5
            m = max(2,round(w/.24))
            for i in range(m+1):
                x = (i/m-.5)*(w-.14)
                for s in (-1,1):
                    f.tube((x,d+s*.09,.03),(x,d-s*.02,tall+.06),.007,'Canya',n=3)
            f.tube((-.5*w+.05,d,tall),(.5*w-.05,d,tall),.008,'Canya',n=3)
            for i in range(round(w/.15)):
                x = (i+.5)*.15-.5*w
                for z in (.12,.27) if kind == 'tomaquera' else (.12,.27,.42):
                    g.lump(x+rng.uniform(-.03,.03),d+rng.uniform(-.03,.03),z,.092,.08,.09,'Hort %d'%rng.choice((1,2,2,3)),rng,n=4,bands=2)
                if kind == 'tomaquera' and rng.random() < .7:
                    g.lump(x,d-.08,rng.uniform(.1,.28),.028,.028,.028,'Vermell',n=5,bands=2)
            continue
        gap = {'enciam':.17,'col':.24,'carxofa':.36,'carbassa':.27,'blat':.13,'flors':.14}[kind]
        for i in range(int((w-.1)/gap)):
            x = (i+.5)*gap-.5*int((w-.1)/gap)*gap+rng.uniform(-.015,.015)
            if kind == 'enciam':
                g.lump(x,d,.085,.062,.062,.05,('Hort 5','Hort 4','Flor 6')[(j//2)%3] if j%4 else 'Hort 5',rng,n=5,bands=2)
            elif kind == 'col':
                g.lump(x,d,.1,.095,.095,.07,'Col %d'%rng.choice((3,4)),rng,n=6,bands=2)
                g.lump(x,d,.13,.05,.05,.05,'Hort 6',rng,n=4,bands=2)
            elif kind == 'carxofa':
                for k in range(7):
                    leaf(g,(x,d,.05),.22,.06,.9*k+rng.random(),.16,'Col %d'%rng.choice((3,4,5)))
            elif kind == 'carbassa':
                g.lump(x,d+rng.uniform(-.09,.09),.09,.13,.12,.06,'Hort %d'%rng.choice((2,3)),rng,n=6,bands=2)
                if rng.random() < .3:
                    g.lump(x,d-.13,.08,.07,.07,.055,'Taronja',n=6)
            elif kind == 'blat':
                g.tube((x,d,.03),(x,d,.42),.01,'Hort 4',.006,3)
                for k in range(4):
                    leaf(g,(x,d,.12+.08*k),.17,.03,2.4*k+rng.random(),.05,'Hort %d'%rng.choice((3,4,5)))
            elif kind == 'flors':
                g.lump(x,d,.1,.05,.05,.06,'Hort %d'%rng.choice((2,3)),rng,n=5,bands=2)
                g.lump(x,d,.17,.04,.04,.035,'Flor %d'%(j%7),rng,n=5,bands=2)


def bassa(f, w=.9, l=.62, h=.26):
    """A square water tank with a pipe."""
    for x,d,a,b in ((0.,0.,w,.07),(0.,l,w,.07),(-.5*w+.035,.5*l,.07,l-.07),(.5*w-.035,.5*l,.07,l-.07)):
        f.box(x,d,.5*h-.06,a,b,h+.12,'Formigó')
    f.child(name='Basses • aigua').face([(-.5*w+.06,.03,h-.05),(.5*w-.06,.03,h-.05),(.5*w-.06,l-.03,h-.05),(-.5*w+.06,l-.03,h-.05)],'Fjord')
    f.line([(.5*w-.1,l+.03,0.),(.5*w-.1,l+.03,h+.12),(.5*w-.1,l-.12,h+.12)],.014,'Ferro clar',n=4)


def barraca(f, rng, w=.92, l=.72):
    """A tool shed made of what was at hand, under a sheet of corrugated roofing."""
    h = .5
    walls = rng.choice((('Fusta vella','Fusta'),('Uralita','Verd'),('Fusta','Blau clar'),('Estuc blanc','Verd fosc')))
    f.shape([(-.5*w,0.,-.06),(.5*w,0.,-.06),(.5*w,l,-.06),(-.5*w,l,-.06),(-.5*w,0.,h),(.5*w,0.,h),(.5*w,l,h+.14),(-.5*w,l,h+.14)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],walls[0])
    f.box(-.18*w,-.012,.2,.24,.025,.42,walls[1])
    f.box(.24*w,-.012,.28,.2,.025,.16,vidre(rng))
    n = 9
    for i in range(n):
        a, b = (i/n-.5)*(w+.16), ((i+1)/n-.5)*(w+.16)
        m = .5*(a+b)
        f.shape([(a,-.1,h),(m,-.1,h+.03),(b,-.1,h),(b,l+.06,h+.17),(m,l+.06,h+.2),(a,l+.06,h+.17)],[(0,1,4,5),(1,2,3,4)],'Uralita' if i%4 else 'Zinc')
    f.tube((.5*w+.12,.1,-.03),(.5*w+.12,.1,.24),.09,rng.choice(('Blau','Fusta','Ferro clar')),.09,8)


cultius = ('enciam','col','tomaquera','mongetera','carxofa','carbassa','blat','flors','enciam','tomaquera','col','guaret')


def marge(f, line, r, z0, z1, rng):
    """A dry-stone wall that holds a terrace, with some stones standing proud."""
    for p,q in zip(line,line[1:]):
        (x,d),(u,v),(s,t),(g,h) = beside(p,r+.07),beside(q,r+.07),beside(q,r-.1),beside(p,r-.1)
        f.face([(x,d,z0-.15),(u,v,z0-.15),(u,v,z1+.05),(x,d,z1+.05)],'Pedra seca')
        f.face([(x,d,z1+.05),(u,v,z1+.05),(s,t,z1+.05),(g,h,z1+.05)],'Pedra seca')
        for i in range(3):
            c, e = beside(p,r+.075)
            f.child(c,e,0.,degrees(p[2])).box(rng.uniform(0.,.4),0.,z0+.02+(z1-z0)*(i+rng.uniform(.2,.8))/3.,rng.uniform(.13,.26),rng.uniform(.03,.07),rng.uniform(.09,.15),rng.choice(('Pedra seca','Pedra vella','Pedra vella')))


def horta(rng):
    """The terraces below the tower: walls, beds, fences, tanks, sheds and fruit trees."""
    f, soil = Frame('Horts'), Frame('Troncs')
    walls = [p for p in vora if -13.6 < float(llarg(p[0],p[1])) < 1.5]
    for r,z0,z1 in zip(feixes[1:],cotes[1:],(-2.64,-3.24,-3.89,-4.54,-5.19)):
        marge(f,walls,r,z0,z1,rng)
    places = {(1,3):'barraca',(2,1):'bassa',(3,4):'barraca',(0,2):'bassa',(3,1):'bassa',(1,0):'bassa',(4,2):'barraca'}
    n = 0
    for i,(a,b,z) in enumerate(zip(feixes,feixes[1:],cotes)):
        room = b-a-.36
        s, j = -13.2+.4*(i%2), 0
        while s < -.4:
            w = min(rng.uniform(1.9,2.9),1.3-s)
            p = min(vora,key=lambda c: abs(float(llarg(c[0],c[1]))-s-.5*w))
            x, d = beside(p,b-.26)
            if i == 4 and x > -2.6:
                break                                       # the mill stands here
            g = f.child(x,d,z-.02-.02*(i < 4),degrees(p[2]))
            kind = places.get((i,j))
            if kind == 'bassa':
                bassa(g.child(-.5*w+.55,.5))
                hort(g.child(.5,.0),w-1.3,room-.1,rng.choice(cultius),rng)
            elif kind == 'barraca':
                barraca(g.child(-.5*w+.6,.6),rng)
                hort(g.child(.62,.0),w-1.4,room-.1,rng.choice(cultius),rng)
            else:
                hort(g,w-.34,room-.1,cultius[n%len(cultius)],rng)
                n += 1
            if (i+j)%2 == 0:
                canyis(f,(*camera_plan(g,.5*w,-.02),z),(*camera_plan(g,.5*w,room-.06),z),.42,rng)
            if (i*3+j)%4 == 1:
                q = camera_plan(g,.5*w-.2,room-.1)
                arbre(soil.child(*q,z-.04,rng.uniform(0.,360.)),rng.uniform(.95,1.3),rng.uniform(.42,.56),rng,rng.choice(('Olivera','Plàtan','Hort')),6,'Orchards • fruiters',fruit=rng.choice((None,None,'Taronja')))
            s, j = s+w, j+1


def camera_plan(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


# --- Mills -------------------------------------------------------------------------------------------------

def xemeneia(f, h, r):
    """A round factory chimney: a square foot, a tapering shaft and a corbelled head."""
    f.box(0.,0.,.06*h-.2,2.7*r,2.7*r,.12*h+.4,'Totxo')
    f.box(0.,0.,.125*h,2.95*r,2.95*r,.02*h,'Totxo clar')
    ring = lambda z,q: [(q*cos(2*pi*i/14),q*sin(2*pi*i/14),z) for i in range(14)]
    anells(f,[ring(z*h,q*r) for z,q in ((.13,1.2),(.18,1.06),(.92,.62))],'Totxo')
    anells(f,[ring(z*h,q*r) for z,q in ((.9,.66),(.92,.78),(.95,.86),(.97,.86),(1.,.7))],'Totxo clar')
    for t in (.3,.45,.6,.75,.86):
        q = r*(1.05-.43*(t-.18)/.74)
        anells(f,[ring(z*h,q*1.05) for z in (t,t+.008)],'Ferro')


def nau(f, w, l, h, rise, wall='Estuc crema', trim='Totxo clar', rows=2, rng=None, cols=None, name=None):
    """A gabled mill building with regular windows, its long front at d = 0 and the ridge along x."""
    f.box(0.,.5*l,.5*h-.3,w,l,h+.6,wall)
    n = cols or max(2,round(w/.62))
    for j in range(rows):
        z = h*(j+.55)/rows
        for i in range(n):
            x = w*((i+.5)/n-.5)
            f.box(x,-.012,z,.3,.03,h/rows*.62,trim)
            f.box(x,-.02,z,.22,.035,h/rows*.52,vidre(rng))
    for s in (-1,1):
        g = f.child(s*.5*w,.5*l,0.,90.*s)
        for j in range(rows):
            for x in (-.25*l,.25*l):
                g.box(x,-.012,h*(j+.55)/rows,.3,.03,h/rows*.62,trim)
                g.box(x,-.02,h*(j+.55)/rows,.22,.035,h/rows*.52,vidre(rng))
        g.lump(0.,-.01,h+.42*rise,.11,.03,.11,'Ombra',n=8)
    teulada(f,w,l,h,rise,trim,wall)


def moli(rng):
    """Molí d'en Torrella: the long mill, its lower wings towards the stream and the chimney of the 1920s."""
    f = Frame('Molí d’en Torrella',1.4,-13.6,terra(1.4,-13.6),36.)
    nau(f,6.2,2.5,2.05,.72,rows=3,rng=rng,cols=10)
    for x,w,l,h in ((-1.9,1.7,1.7,1.1),(1.7,2.1,1.5,1.25)):
        nau(f.child(x-.5*w+.5*w,-l+.02).child(0.,.5*l,0.,90.).child(0.,-.5*w),l,w,h,.42,'Estuc ocre' if x < 0. else 'Estuc crema',rows=2 if x > 0. else 1,rng=rng,cols=2)
    xemeneia(f.child(3.9,1.9),7.,.33)
    f.box(-.2,-.95,-.36,1.68,1.88,.8,'Pedra seca')
    f.box(-.2,-.95,.045,1.6,1.8,.03,'Sauló')
    cotxe(f.child(-.2,-.98,.06,80.),'Blanc',1.05,True)
    f.light('Molí',(-.1,-.5,1.),9.,.12,'ffc27c')
    f.light('Molí',(3.2,-1.,1.1),9.,.12,'ffc27c')


def fabrica(rng):
    """The lower mill: brick, saw-tooth roofs with glass to the north and a tall chimney."""
    x, d = -16.4,-20.6
    f = Frame('Fàbrica del riu',x,d,-5.6,28.)
    naves, w, l, h = 5, 1.55, 4.6, 1.15
    span = naves*w
    f.box(0.,.5*l,.5*h-.3,span,l,h+.6,'Totxo')
    for i in range(naves):
        a = -.5*span+w*i
        # The glass looks north, to the right of the picture. The long slope is tiled.
        f.shape([(a,0.,h),(a+w,0.,h),(a+w,0.,h+.68),(a,l,h),(a+w,l,h),(a+w,l,h+.68)],[(0,1,2),(4,3,5)],'Totxo')
        f.face([(a-.02,-.06,h+.01),(a+w+.02,-.06,h+.7),(a+w+.02,l+.06,h+.7),(a-.02,l+.06,h+.01)],'Teula')
        f.face([(a+w,0.,h),(a+w,l,h),(a+w,l,h+.66),(a+w,0.,h+.66)],vidres[i%2])
        for k in range(6):
            f.box(a+w+.01,l*(k+.5)/6.,h+.33,.02,.03,.66,'Ferro')
        f.box(a+.5*w,-.02,.5*h,.09,.05,h,'Totxo clar') if i else None
        for u in (.28,.72):
            f.box(a+u*w,-.012,.56,.36,.03,.62,'Totxo clar')
            f.box(a+u*w,-.02,.55,.28,.035,.54,vidre(rng,True))
    f.box(0.,-.02,h,span+.04,.05,.06,'Totxo clar')
    nau(f.child(-.5*span-1.75,.3),3.4,2.6,2.1,.7,'Totxo clar','Estuc crema',3,rng,5)
    xemeneia(f.child(.5*span+.8,2.2),8.4,.36)
    f.box(-1.2,-1.05,-.3,12.4,2.1,.66,'Pedra seca')
    f.box(-1.2,-1.05,.035,12.3,2.,.03,'Sauló')
    cotxe(f.child(1.6,-1.2,.05,186.),'Blau',1.25,True)
    cotxe(f.child(-2.7,-.8,.05,90.),'Blanc',1.1,True)
    for i in range(7):
        f.box(3.1+.3*(i%3),-.55-.26*(i//3),.17+.2*(i//6),.24,.2,.22,rng.choice(('Fusta','Beix','Fusta vella')))
    f.light('Fàbrica',(-1.6,-1.1,.8),9.,.12,'ffc27c')
    f.light('Fàbrica',(2.4,-1.1,.8),9.,.12,'ffc27c')


# --- Roads, square and park ------------------------------------------------------------------------------------

def pista(name, line, a, b, mat, z, lift=.02, edge=0.):
    """A strip of road between two offsets of a line, at the height z(x, d) of its middle."""
    f = Frame(name)
    for p,q in zip(line,line[1:]):
        h, i = z(p[0],p[1])+lift, z(q[0],q[1])+lift
        (x,d),(u,v),(s,t),(g,e) = beside(p,b),beside(q,b),beside(q,a),beside(p,a)
        f.face([(x,d,h),(u,v,i),(s,t,i),(g,e,h)],mat)
        if edge:
            f.face([(x,d,h-edge),(u,v,i-edge),(u,v,i),(x,d,h)],mat)
            f.face([(s,t,i-edge),(g,e,h-edge),(g,e,h),(s,t,i)],mat)


cruilla = min(i for i,p in enumerate(caldes) if p[0] > 0. and float(signed(vora_,p[0],p[1])) > -.4)   # where the road leaves the plateau
inici = min(i for i,p in enumerate(caldes) if p[0] > -7.2)
baixada = caldes[cruilla-2:-6]


def places(rng):
    """The Caldes road round the tower and down to the bridge, the square and the lawns on both sides."""
    dalt = lambda x,d: -.03
    camber = lambda x,d: float(rampa(d)) if x > 0. else -.03
    pista('Road bed • baixada',baixada,-.92,.92,'Asfalt',lambda x,d: float(rampa(d))-.03,.0)
    pista('Voreres • baixada',caldes[inici:cruilla-1],-1.2,-.88,'Voravia',dalt,.07,.1)
    pista('Voreres • baixada',caldes[inici:cruilla-1],.88,1.2,'Voravia',dalt,.07,.1)
    pista('Voreres • baixada',baixada,.9,1.16,'Voravia',camber,.05,.2)
    marks = Frame('Road bed • marques')
    for p in caldes[2:-7:3]:
        z = camber(p[0],p[1]) if p[1] < 11.8 and p[0] > 4. else -.03
        marks.child(p[0],p[1],z+.012,degrees(p[2])).box(0.,0.,0.,.42,.035,.012,'Blanc')
    # A stone parapet along the drop.
    g = Frame('Baixada • ampit')
    for p,q in zip(baixada,baixada[1:]):
        (x,d),(u,v) = beside(p,-1.02),beside(q,-1.02)
        z, w = camber(*p[:2]), camber(*q[:2])
        for k,(h,t,mat) in enumerate(((.24,.13,'Conglomerat'),(.27,.18,'Pedra'))):
            l, turn = hypot(u-x,v-d), atan2(v-d,u-x)
            c, n = cos(turn), sin(turn)
            low = -.3 if k == 0 else .22
            pts = [(x-n*o,d+c*o,z+e) for e in (low,h) for o in (-t/2,t/2)]+[(u-n*o,v+c*o,w+e) for e in (low,h) for o in (-t/2,t/2)]
            g.shape(pts,[(0,2,6,4),(1,5,7,3),(2,3,7,6)],mat)
    for i in range(3,len(baixada)-2,7):
        p = baixada[i]
        fanal(g.child(*beside(p,1.32),camber(*p[:2])-.02,degrees(p[2])-90.),1.3,True,15.,.3)
    # Lawns: around the tower and between the road and the hospital.
    inner = [beside(p,1.2) for p in caldes[inici+2:cruilla-2]]
    rim = [beside(p,-1.62) for p in vora if inner[0][0]-.2 < p[0] and p[1] < inner[-1][1]-.4]
    outer = [beside(p,-1.2) for p in caldes[inici+1:cruilla]]
    f = Frame('Continuous park • Taulí')
    f.face([(*p,.05) for p in rim+inner[::-1]],'Gespa')
    f.face([(*p,.05) for p in outer[::-1][1:]+[(-8.8,15.6),(-8.64,17.05),(5.55,17.05),(5.4,13.2)]][::-1],'Gespa')
    # The round square of the tower, its paths and a clipped hedge.
    x, d = TORRE
    ring = lambda r,z,n=48: [(x+r*cos(2*pi*i/n),d+r*sin(2*pi*i/n),z) for i in range(n)]
    f = Frame('Plaça de la Torre')
    f.face(ring(2.95,.075),'Voravia')
    anells(f,[ring(2.95,-.02),ring(2.95,.075)],'Voravia',False)
    f.face(ring(2.6,.085),'Sauló')
    for u,v,end in ((3.4,-.2,4.4),(-1.4,3.6,4.1)):         # the third way out opens on the pavement itself
        a, l = atan2(v,u), .5*(2.6+end)
        f.child(x+cos(a)*l,d+sin(a)*l,.068,degrees(a)).box(0.,0.,0.,end-2.6,.66,.02,'Sauló')
    h = Frame('Clipped hedges • plaça')
    for i in range(40):
        a = 2*pi*(i+.5)/40.
        if any(abs((a-atan2(v,u)+pi)%(2*pi)-pi) < .3 for u,v in ((-3.6,1.2),(3.4,-.2),(-1.4,3.6))) or -2.5 < (a+pi)%(2*pi)-pi < -.7:
            continue
        h.child(x+2.76*cos(a),d+2.76*sin(a),.07,degrees(a)+90.).box(0.,0.,.1,.46,.16,.2,'Alzina %d'%(3+i%2))


def senyera(x, d, h, w):
    """The Catalan flag on a mast in the square."""
    from civic import tricolour
    f = Frame('Plaça • pal',x,d,.05)
    f.box(0.,0.,.06,.26,.26,.14,'Pedra')
    f.tube((0.,0.,.1),(0.,0.,h),.026,'Blanc',.014,8)
    f.lump(0.,0.,h+.03,.035,.035,.035,'Daurat',n=7)
    tricolour('Plaça • senyera',x+.03,d,h-.01,w,('f2c12e','cf3a2c')*4+('f2c12e',),.25)


def passeig(rng):
    """The promenade on the edge: a railing, benches, lamps and nettle trees."""
    line = [p for p in vora if -36. < p[0] and p[1] < 9.2]
    f, soil = Frame('Passeig • mobiliari'), Frame('Troncs')
    for p,q in zip(line,line[1:]):
        (x,d),(u,v) = beside(p,-.12),beside(q,-.12)
        for z in (.14,.24,.34):
            f.tube((x,d,.03+z),(u,v,.03+z),.009 if z < .3 else .014,'Ferro',n=4)
        f.tube((x,d,.02),(x,d,.38),.013,'Ferro',n=4)
    for i,p in enumerate(line[4::9]):
        x, d = beside(p,-1.32)
        if x < -5. or x > 1.5:
            f.box(x,d,.035,.3,.3,.02,'Terra')
            arbre(soil.child(x,d,.03,rng.uniform(0.,360.)),rng.uniform(1.25,1.5),rng.uniform(.46,.56),rng,'Plàtan',6,'Plane trees • passeig')
    for i,p in enumerate(line[8::9]):
        x, d = beside(p,-1.25)
        fanal(f.child(x,d,.03),1.15,x > -25.,26.)
        x, d = beside(p,-.62)
        banc(f.child(x,d,.03,degrees(p[2])+180.*(i%2)))


def mirador(rng):
    """The dry-stone lip of the promenade, with flowering shrubs spilling over the wall."""
    wall, soil = Frame('Passeig • mur de pedra'), Frame('Troncs')
    rim = [p for p in vora if -14.8 < float(llarg(*p[:2])) < 2.24]
    marge(wall,rim,.37,-.81,-.045,rng)
    for i,p in enumerate(rim):
        if i%10 in (4,5,6,7):
            continue
        for j in range(1+i%3):
            r = .28+.205*j
            x,d = beside(p,r)
            root = soil.child(x,d,max(terra(x,d),-.04) if j == 0 else terra(x,d)-.03)
            mata(root,rng.uniform(.22,.34),rng,'Alzina',(None,1,6,3)[(i//7)%4] if j < 2 else None)
    # At this height the allotment walls run almost parallel to the
    # railings. A few fruit trees break up the long face of bare clay.
    for i,p in enumerate(rim[3:-3:7]):
        x,d = beside(p,1.91)
        arbre(soil.child(x,d,terra(x,d)-.07,rng.uniform(0.,360.)),rng.uniform(1.65,2.27),
              rng.uniform(.62,.88),rng,'Olivera' if i%3 else 'Plàtan',7)
    line = [p for p in vora if -36. < p[0] and p[1] < 9.2]
    for i,p in enumerate(p for p in line[6::9] if p in rim):
        x,d = beside(p,-.52)
        persona(wall.child(x,d,.032,degrees(p[2])-90.),rng,.43,hat=i%3 == 0)
        if i%2 == 0:
            x,d = beside(p,-.86)
            persona(wall.child(x,d,.032,degrees(p[2])-90.),rng,.36)


def parc(rng):
    """Umbrella pines, cypresses and shrubs behind the tower, on the lawns of the hospital."""
    soil = Frame('Troncs')
    # Leave a continuous way through the lawn to the twin paths at the lake.
    path = smooth([(-5.23,6.25),(-5.83,7.16),(-5.68,8.31),(-6.02,10.08),
                   (-7.05,11.33),(-7.48,13.29),(-7.01,15.21),(-7.36,17.14)],.26)
    ribbon(Frame('Gravel • camí del llac'),path,-.245,.245,.069,'Sauló',.038)
    garden = Frame('Camí • fanals')
    for i,p in enumerate(path):
        if i in (5,16,29,37):
            fanal(garden.child(*beside(p,-.4),.05),1.14,True,5.)
        elif i in (8,9,18,32):
            persona(garden.child(*beside(p,.05),.065,degrees(p[2])-90.),rng,.4,hat=i==18)
        if i%10 < 6:
            mata(soil.child(*beside(p,.47),.043),rng.uniform(.135,.24),rng,'Alzina',i//10%4)
    for x,d,h,r in ((-3.7,6.9,2.9,1.15),(-1.3,8.7,3.2,1.25),(1.3,9.2,3.,1.15),(3.2,7.8,3.1,1.2),(3.3,4.6,2.7,1.05),(-9.6,12.6,3.3,1.3),(-3.,13.6,3.4,1.3),(-.2,15.2,3.,1.15),(4.,14.9,3.2,1.2)):
        pi_pinyer(soil.child(x,d,.02,rng.uniform(0.,360.)),h,r,rng)
    for x,d,h in ((-2.4,14.9,2.9),(-2.,15.3,2.5),(2.2,14.7,2.8),(-10.6,14.6,3.),(1.9,5.7,2.2),(-11.2,14.,2.6)):
        xiprer(soil.child(x,d,.02,rng.uniform(0.,360.)),h,rng)
    for x,d,h,r in ((-7.2,8.6,1.5,.65),(-8.6,8.2,2.,.85),(-10.4,10.6,1.9,.8),(1.6,15.8,1.9,.8),(-5.8,1.7,1.7,.7),(-6.2,5.6,1.8,.75),(-.2,11.,.1,.1)):
        if h > .5:
            arbre(soil.child(x,d,.02,rng.uniform(0.,360.)),h,r,rng,rng.choice(('Alzina','Plàtan')),8)
    for x,d in ((1.9,2.),(2.3,1.),(-4.6,2.9),(.3,6.3),(-2.8,6.2),(2.3,8.4),(-.1,13.5),(-6.6,13.9),(3.,12.9+1.),(1.5,3.6),(2.8,2.9)):
        mata(soil.child(x,d,.02),rng.uniform(.2,.34),rng,rng.choice(('Alzina','Plàtan')),rng.choice((None,2,3,6,1)))


def llums():
    """Lamps along the paths of the park and by the sheds."""
    f = Frame('Parc • fanals')
    for x,d in ((-4.,4.6),(-1.9,6.4),(1.5,7.6),(3.2,10.),(-6.9,7.4),(-5.,11.4),(.8,13.5)):
        fanal(f.child(x,d,.05),1.1,True,17.)
    for x,d,z in ((-9.2,-10.2,-2.),(-4.8,-18.9,-5.),(-3.4,-26.4,-5.),(5.4,-26.6,-4.7),(-13.,-31.6,-5.)):
        f.light('Hort',(x,d,z+.35),7.,.1,'ffbf78')


def cingles(rng):
    """Planting on the slopes: pines, broom, agaves and prickly pears on the clay."""
    soil, taken = Frame('Troncs'), []
    def free(x, d, gap):
        r, q = float(signed(vora_,x,d)), -float(signed(llera_,x,d))
        l = float(llarg(x,d))
        if r < .3 or q < llit+.7 or abs(float(signed(caldes_,x,d))) < 1.5 and x > 3.:
            return None
        if -15.2 < l < 2.8 and r > 1.75 or hypot((x+16.6)/6.6,(d+20.)/4.2) < 1. or hypot((x-1.4)/5.2,(d+13.2)/4.4) < 1.:
            return None
        u, v = (x-pont_at[0])*.695-(d-pont_at[1])*.719, (x-pont_at[0])*.719+(d-pont_at[1])*.695
        if u > -.8 and abs(v) < 1.7 or any(hypot(x-a,d-b) < .5*(gap+c) for a,b,c in taken):
            return None
        return r
    def plant(count, gap, box, tree, low=.3, high=99.):
        done = 0
        for _ in range(count*30):
            x, d = rng.uniform(*box[0]), rng.uniform(*box[1])
            r = free(x,d,gap)
            if r is None or not low < r < high:
                continue
            taken.append((x,d,gap))
            tree(soil.child(x,d,terra(x,d)-.04,rng.uniform(0.,360.)))
            done += 1
            if done == count:
                return
    right, left, under = ((3.,13.5),(-9.,15.5)), ((-30.,-11.),(-27.,-5.)), ((-14.,3.6),(-10.5,.6))
    plant(15,1.7,right,lambda f: pi_blanc(f,rng.uniform(1.6,2.5),rng.uniform(.6,.85),rng),3.1)
    plant(13,1.9,left,lambda f: pi_blanc(f,rng.uniform(1.7,2.6),rng.uniform(.65,.9),rng),2.2)
    plant(5,2.4,left,lambda f: pi_pinyer(f,rng.uniform(2.2,2.8),rng.uniform(.85,1.05),rng),3.4)
    plant(6,1.2,left,lambda f: xiprer(f,rng.uniform(1.6,2.3),rng),2.8)
    plant(44,.5,under,lambda f: mata(f,rng.choice((.18,.24,.3,.36)),rng,rng.choice(('Alzina','Olivera','Plàtan','Olivera')),rng.choice((None,None,None,4,4))),.45,1.65)
    plant(18,.5,under,lambda f: atzavara(f,rng.uniform(.24,.4),rng),.3,1.6)
    plant(12,.55,under,lambda f: figuera_de_moro(f,rng.uniform(.5,.75),rng),.6,1.5)
    plant(34,.7,right,lambda f: mata(f,rng.uniform(.2,.36),rng,rng.choice(('Alzina','Olivera')),rng.choice((None,None,4))),.4)
    plant(10,.7,right,lambda f: atzavara(f,rng.uniform(.24,.36),rng),.4,2.6)
    plant(34,.8,left,lambda f: mata(f,rng.uniform(.22,.38),rng,rng.choice(('Alzina','Olivera')),rng.choice((None,None,4))),.4)


def riberes(rng):
    """Reeds and poplars along the water. The near bank stays low, so that the stream shows."""
    soil = Frame('Troncs')
    def on_bridge(x, d):
        u, v = (x-pont_at[0])*.695-(d-pont_at[1])*.719, (x-pont_at[0])*.719+(d-pont_at[1])*.695
        return u > -.8 and -2.4 < v < 1.6
    for p in llera[::2]:
        l = float(avall(p[0],p[1]))
        if not -40. < l < 36. or -3.2 < l < 2.4:
            continue
        for side,chance,tall in ((-1,.72,1.15),(1,.42,.62)):
            if rng.random() > chance:
                continue
            x, d = beside(p,side*(llit+rng.uniform(.25,.8)))
            if on_bridge(x,d) or side < 0 and hypot((x-1.6)/3.4,(d+16.8)/2.6) < 1.:
                continue
            canyar(soil.child(x,d,terra(x,d)-.05,rng.uniform(0.,360.)),rng.uniform(.25,.42),tall*rng.uniform(.75,1.05),rng,12)
    for x,d,h in ((-23.6,-33.,4.4),(-21.8,-31.4,4.9),(-20.,-30.6,4.2),(19.6,-4.4,4.4),(20.8,-1.,4.8),(18.4,4.6,4.),(19.4,8.4,4.3),(17.6,13.,3.9),(9.2,6.4,3.3),(9.6,10.,3.5),(23.,-6.4,4.6)):
        if on_bridge(x,d):
            print('POPLAR ON THE BRIDGE',x,d)
        pollancre(soil.child(x,d,terra(x,d)-.05),h,rng)
    for x,d,h,r in ((21.6,2.2,2.2,.95),(23.4,.4,2.4,1.),(21.8,7.4,2.1,.9),(16.9,8.6,1.9,.8),(18.9,-8.6,2.1,.9),(22.4,-11.4,2.2,.95),(10.3,1.4,1.9,.8)):
        if on_bridge(x,d):
            print('TREE ON THE BRIDGE',x,d)
        arbre(soil.child(x,d,terra(x,d)-.05,rng.uniform(0.,360.)),h,r,rng,rng.choice(('Plàtan','Alzina','Pollancre')),8)


def parc_fluvial(rng):
    """Sunny clearings and pockets of woodland above the path along the Ripoll."""
    soil, walkers = Frame('Troncs'), Frame('Caminants')
    # The path is part of Bank. Set walkers to its middle, and the reeds
    # between its edge and the water. Keep a few gaps to see the bends.
    for i,p in enumerate(p for p in llera if 3. < p[1] < 68.):
        d = p[1]
        k, half = town.size(d), float(mig(d))
        if i in (12,13,31,51,52,79,92):
            x,y = beside(p,(half+.97)*k)
            persona(walkers.child(x,y,terra(x,y)-.025,degrees(p[2])-90.),rng,.42*k,hat=i%3 == 0)
        if i%2 or cos(.75*d) > .84:
            continue
        for side in (-1,1):
            if rng.random() < (.25 if side < 0 else .53):
                continue
            x,y = beside(p,side*(half+.39)*k)
            root = soil.child(x,y,terra(x,y)-.045,rng.uniform(0.,360.))
            if side < 0 and d < 36. and i%6 == 0:
                canyar(root,.43*k,.91*k,rng,6)
            else:
                mata(root,rng.uniform(.24,.47)*k,rng,'Olivera' if side > 0 else 'Plàtan')
    # The two sides read quite differently: a line of light poplars
    # in the damp valley bottom and stone pines backlit along the rim.
    for i,p in enumerate(p for p in llera[::4] if 12.5 < p[1] < 63.):
        k = town.size(p[1])
        x,d = beside(p,-k*(float(mig(p[1]))+rng.uniform(.97,1.94)))
        root = soil.child(x,d,terra(x,d)-.09,rng.uniform(0.,360.))
        if i%6 in (0,1,3):
            arbre(root,rng.uniform(2.1,3.6)*k,.61*k,rng,'Pollancre',5,flat=1.96)
        else:
            mata(root,.7*k,rng,'Alzina')
    for p in [p for p in vora if 13.8 < p[1] < 56.][::5]:
        k = town.size(p[1])
        x,d = beside(p,-k*rng.uniform(.32,1.12))
        if 22. < d < 26. or 37. < d < 42.:
            continue
        pi_pinyer(soil.child(x,d,terra(x,d)-.11,rng.uniform(0.,360.)),rng.uniform(2.4,3.6)*k,
                  rng.uniform(1.,1.43)*k,rng,7)
    for p in [p for p in vora if 14. < p[1] < 51.][::2]:
        k = town.size(p[1])
        for band in (1.25,3.1,4.55):
            if sin(.77*p[1]-.32*band)+rng.random() < .09:
                continue
            x,d = beside(p,k*(band+rng.uniform(-.54,.54)))
            if float(signed(llera_,x,d)) > -3.35*k:
                continue
            root = soil.child(x,d,terra(x,d)-.13,rng.uniform(0.,360.))
            if rng.random() < .63:
                mata(root,rng.uniform(.48,1.01)*k,rng,rng.choice(('Alzina','Olivera')))
            else:
                pi_blanc(root,rng.uniform(1.78,2.65)*k,rng.uniform(.72,1.04)*k,rng,6)


def horta_est(rng):
    """The kitchen gardens on the near bank, in rows along the stream with a track between them."""
    f, soil = Frame('Horts • est'), Frame('Troncs')
    line = [p for p in llera if -34. < float(avall(p[0],p[1])) < 15.]
    pista('Gravel • camí de ribera',line,3.1,3.75,'Camí',lambda x,d: -5.77,.03)
    pista('Gravel • camí dels horts',line,10.75,11.5,'Camí',lambda x,d: -5.25,.04)
    n = 0
    for j,(a,b,z) in enumerate(((4.3,6.9,-5.78),(7.3,10.1,-5.72),(11.9,14.3,-5.24),(14.7,16.9,-5.18),(17.5,20.1,-4.72),(20.5,23.2,-4.66),(23.6,26.4,-4.62))):
        i, k = 2+3*(j%2), 0
        while i < len(line)-9:
            w = rng.uniform(2.5,3.6)
            i, at = i+round(w/.4*(1.-.5*(b/40.))), line[min(len(line)-1,i+round(.5*w/.4))]
            x, d = beside(at,b)
            u, v = (x-pont_at[0])*.695-(d-pont_at[1])*.719, (x-pont_at[0])*.719+(d-pont_at[1])*.695
            see = lens.see(x,d,z)
            if v > -3.4-.9*(b-a) or abs(see[0]) > 25. or see[1] > 1.06 or hypot(x-15.4,d+27.6) < 3.6:
                continue
            g = f.child(x,d,z,degrees(at[2]))
            n, k = n+1, k+1
            if n%9 == 4:
                bassa(g.child(-.5*w+.6,.4))
                hort(g.child(.55,.0),w-1.4,b-a-.2,cultius[(n*5)%len(cultius)],rng)
            elif n%9 == 8:
                barraca(g.child(-.5*w+.65,.7),rng)
                hort(g.child(.66,.0),w-1.5,b-a-.2,cultius[(n*5)%len(cultius)],rng)
            else:
                hort(g,w-.36,b-a-.2,cultius[(n*5)%len(cultius)],rng)
            if k%2 == 0:
                canyis(f,(*camera_plan(g,.5*w,0.),z),(*camera_plan(g,.5*w,b-a-.2),z),.42,rng)
            if n%7 == 3:
                canyis(f,(*camera_plan(g,-.5*w+.1,b-a-.06),z),(*camera_plan(g,.5*w-.1,b-a-.06),z),.42,rng)
            if n%4 == 1:
                q = camera_plan(g,.5*w-.12,rng.uniform(.4,b-a-.3))
                arbre(soil.child(*q,z-.04,rng.uniform(0.,360.)),rng.uniform(1.,1.45),rng.uniform(.44,.62),rng,rng.choice(('Olivera','Plàtan','Hort')),6,'Orchards • fruiters',fruit=rng.choice((None,None,'Taronja','Vermell')))


def sequia(rng):
    """The race that leaves the weir, waters the gardens on the flood plain and drives the lower mill."""
    f, soil = Frame('Horts • plana'), Frame('Troncs')
    bank = [p for p in llera if -21.6 < float(avall(p[0],p[1])) < .7][::4]
    away = lambda p: np.interp(-float(avall(p[0],p[1])),(-.7,1.,4.,8.,13.,17.,19.,21.),(2.2,2.4,3.1,3.7,3.8,3.4,2.7,1.2))
    line = smooth([beside(p,-float(away(p))) for p in bank],.4)
    flat = lambda x,d: -5.66-1.35*float(suau((-avall(x,d)-18.4)/2.6))         # its tail falls back into the stream
    aigua('Sèquia Monar • aigua',line,.19,lambda x,d: flat(x,d)-.04,n=2)
    for a,b in ((-.3,-.19),(.19,.3)):
        pista('Sèquia Monar • murs',line,a,b,'Pedra',flat,.03,.7)
    track = [p for p in llera if -17.5 < float(avall(p[0],p[1])) < -4.2]
    pista('Gravel • camí del molí',track,-8.,-7.3,'Camí',lambda x,d: -5.74,.03)
    beds, i, n = [p for p in llera if -16.4 < float(avall(p[0],p[1])) < -3.4], 0, 0
    while i < len(beds)-6:
        w = rng.uniform(2.4,3.2)
        i, at, n = i+round(w/.4), beds[min(len(beds)-1,i+round(.5*w/.4))], n+1
        g = f.child(*beside(at,-4.5),-5.79,degrees(at[2]))
        if n == 3:
            barraca(g.child(-.5*w+.62,.7),rng)
            hort(g.child(.6,0.),w-1.4,2.3,'tomaquera',rng)
        else:
            hort(g,w-.34,2.4,('col','mongetera','','carxofa','enciam','blat')[n%6] or 'col',rng)
        canyis(f,(*camera_plan(g,.5*w,0.),-5.79),(*camera_plan(g,.5*w,2.3),-5.79),.42,rng)
        x, d = camera_plan(g,rng.uniform(-.8,.8),4.5)
        if x > -11.:
            arbre(soil.child(x,d,-5.8,rng.uniform(0.,360.)),rng.uniform(1.2,1.5),rng.uniform(.5,.62),rng,rng.choice(('Olivera','Plàtan')),7,'Orchards • fruiters',fruit=rng.choice((None,'Taronja','Vermell')))


def cases_est(rng):
    """A farmhouse among the gardens on the right."""
    f = Frame('Masia de la horta',15.6,-28.,-4.75,34.)
    nau(f,3.3,2.3,1.5,.5,'Estuc ocre','Pedra',2,rng,5)
    nau(f.child(2.35,.3),1.4,1.7,.95,.34,'Pedra','Totxo clar',1,rng,2)
    f.box(-.35,-.02,.3,.42,.05,.6,'Fusta')
    f.box(.2,-1.,-.32,4.6,1.9,.68,'Pedra seca')
    f.box(.2,-1.,.03,4.5,1.8,.03,'Sauló')
    for i in range(4):
        f.tube((-1.3+.9*i,-1.1,.0),(-1.3+.9*i,-1.1,.72),.022,'Fusta',n=5)
    for y in (-1.12,-.62,-.12):
        f.tube((-1.45,y,.73),(1.55,y,.73),.014,'Fusta',n=4)
    g = f.child(name='Crown clusters • parra')
    first = len(g.parts.faces)
    for i in range(12):
        g.spray(-1.2+.24*i,-.6+.3*sin(2.*i),.8,.26,.3,.1,'Hort %d'%rng.choice((3,4)),rng,n=6)
    g.finish_crown(first)
    f.light('Masia',(0.,-.6,.62),6.,.1,'ffc27c')
    soil = Frame('Troncs')
    for x,d,h in ((13.4,-25.6,2.6),(13.9,-25.1,2.2),(18.8,-25.6,2.5)):
        xiprer(soil.child(x,d,-4.8),h,rng)
    pi_pinyer(soil.child(12.9,-28.6,-4.8,40.),2.7,1.15,rng)


def colla(spots, rng):
    """Couples and small groups around (x, d, how many)."""
    f = Frame('Gent')
    for x,d,count in spots:
        a = rng.uniform(0.,2*pi)
        for i in range(count):
            r = (i-(count-1)*.5)*.21
            u, v = x+r*cos(a)+rng.uniform(-.04,.04), d+r*sin(a)+rng.uniform(-.04,.04)
            z = .035 if float(signed(vora_,u,v)) < -.05 else terra(u,v)
            if hypot(u-TORRE[0],v-TORRE[1]) < 2.6:
                z = .085
            persona(f.child(u,v,z,rng.uniform(0.,360.)),rng,.41 if i < 2 or rng.random() < .5 else .28)


def transit(rng):
    """Cars and the bus on the road along the edge, down the slope and over the bridge."""
    f = Frame('Trànsit')
    def at(i, off, back):
        p = caldes[i]
        x, d = beside(p,off)
        z = float(rampa(d)) if x > 4. and d < 11.8 else -.03
        g = f.child(x,d,z,degrees(p[2])+(180. if back else 0.))
        if x > 4. and d < 11.4:                               # lean with the road
            e = caldes[min(len(caldes)-1,i+1)]
            slope = (float(rampa(e[1]))-float(rampa(p[1])))/max(.01,hypot(e[0]-p[0],e[1]-p[1]))*(-1. if back else 1.)
            g.x = (g.x+slope*g.z).normalized()
            g.z = g.x.cross(g.d).normalized()
        return g
    n = len(caldes)
    for t,off,back in ((.16,.42,False),(.235,-.42,True),(.31,.42,False),(.41,-.42,True),(.52,-.42,True),(.6,.42,False),(.72,-.42,True),(.83,.42,False),(.91,-.42,True)):
        cotxe(at(round(t*n),off,back),rng.choice(paints),rng.uniform(.92,1.02),rng.random() < .2)
    autobus(at(round(.67*n),.44,False),2.5)
    # Parked along the houses.
    line = [p for p in vora if -36. < p[0] < -7.4]
    for i,p in enumerate(line[3::3]):
        x, d = beside(p,-3.12)
        if rng.random() < .62:
            cotxe(f.child(x,d,-.03,degrees(p[2])),rng.choice(paints),rng.uniform(.9,1.),rng.random() < .15)


# --- Assembly ------------------------------------------------------------------------------------------------

group('10  •  Vall del Ripoll')
ribera()
nivell = lambda x,d: float(np.interp(d,_d,_z))-(5.8*(1.-.92*float(suau((d-46.)/54.)))+.15)*town.size(d)
aigua('Ripoll • amunt',[p for p in llera if float(avall(p[0],p[1])) > .15 and p[1] < 116.][::2],None,nivell)
bressol(Random(1862))

group('11  •  Torre de l’Aigua')
torre()

passeig(Random(1922))
mirador(Random(1934))
places(Random(1918))
parc(Random(1967))
llums()
senyera(2.6,.7,2.7,.95)

group('12  •  Pont i molins')
pont_ = pont()
moli(Random(1880))
fabrica(Random(1871))

group('13  •  Horts')
horta(Random(1918))
sequia(Random(1890))
horta_est(Random(1930))
cases_est(Random(1700))
cingles(Random(1862))
riberes(Random(1944))
parc_fluvial(Random(2002))

group('14  •  Passeig i cases')
f = Frame('Road bed • plataforma')
edge = [p for p in vora if p[0] > -44. and p[1] < 16.6]
f.face([(*beside(p,-.02),-.03) for p in edge]+[(-8.6,17.,-.03)]+[(*beside(p,-14.9),-.03) for p in edge[::-1] if p[0] < -4.],'Asfalt')
g = Frame('Passeig • voreres')
ribbon(g,[p for p in edge if p[1] < 9.4],-1.5,-.04,.03,'Voravia',.12)
illes(Random(1897))
transit(Random(1953))

group('15  •  Ciutat')


def eix_verd(d):
    """Middle and half width of the green axis that ends at the glass towers of Eix Macià."""
    return -6.2-.05*(d-17.), (1.7+1.2*float(suau((d-26.)/5.)))*town.size(d)


def eix_macia(rng):
    """Lawns from the hospital park to the boating lake of the Parc de Catalunya."""
    soil, rows = Frame('Troncs'), [16.4+.7*i for i in range(56)]
    def at(d, t, up=.05):
        x, half = eix_verd(d)
        return x+t*half, d, town.ground(x+t*half,d)+up
    def strip(name, a, b, mat, up):
        mesh(name,[tuple(xyz(*at(d,t,up))) for d in rows for t in (a,b)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(rows)-1)],[mat],True)
    strip('Continuous park • Eix Macià',-1.,1.,'Gespa',.05)
    for a,b in ((-2.6,-.97),(.97,2.6)):
        strip('Continuous park • Eix Macià',a,b,'Gespa',-.13)
    seam = [(x,d) for d in (15.6,17.,18.5,20.,21.5,23.) for x in (-34.,-26.,-18.,-10.,-2.,2.,5.4)]
    mesh('Road bed',[tuple(xyz(x,d,town.ground(x,d)-.15)) for x,d in seam],[(i*7+j,i*7+j+1,i*7+j+8,i*7+j+7) for i in range(5) for j in range(6)],['Asfalt clar'],True)
    for t in (-.74,.62):
        strip('Gravel • passeig',t,t+.12,'Sauló',.075)
    n, (x,_) = 40, eix_verd(40.)
    shore = lambda q,up: [tuple(xyz(x+.62*q*1.9*cos(2*pi*i/n)-.03*8.*sin(2*pi*i/n)-.12,40.+8.2*q*sin(2*pi*i/n),town.ground(x,40.+8.2*q*sin(2*pi*i/n))+up)) for i in range(n)]
    mesh('Llac • vora',shore(1.1,.08),[tuple(range(n))],['Voravia'])
    lake = [shore(q,.1) for q in (1.,.66,.33)]
    mesh('Llac • aigua',[p for r in lake for p in r],[(j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i) for j in range(2) for i in range(n)]+[tuple(range(2*n,3*n))],['Fjord'],True)
    f = Frame('Llac • barques')
    for u,v,turn,tone in ((-.45,35.6,20.,'Blanc'),(.5,38.4,-35.,'Blanc'),(-.2,41.8,70.,'Blau clar'),(.55,44.,10.,'Blanc'),(-.6,46.,-20.,'Blanc'),(.1,36.9,120.,'Vermell')):
        g, e = f.child(x+u,v,town.ground(x,v)+.13,turn), .62
        g.shape([(e*a,e*b,e*c) for a,b,c in ((-.3,-.1,.1),(.2,-.11,.1),(.38,0.,.12),(.2,.11,.1),(-.3,.1,.1),(-.24,-.06,-.04),(.2,-.06,-.04),(.2,.06,-.04),(-.24,.06,-.04))],[(0,1,6,5),(1,2,6),(2,3,7),(2,7,6),(3,4,8,7),(4,0,5,8),(5,6,7,8)],tone)
        g.lump(-.02,0.,.1,.035,.035,.07,rng.choice(cloths),n=5)
    for i in range(16):
        d = 18.2+1.05*i*(1.+.055*i)
        k = town.size(d)
        for t in (-.93,.92):
            if d < 54.:
                u, v, z = at(d,t,0.)
                arbre(soil.child(u,v,z,rng.uniform(0.,360.)),rng.uniform(1.15,1.4)*k,rng.uniform(.4,.5)*k,rng,'Plàtan',5,'Plane trees • Eix Macià')


def sant_felix():
    """The octagonal Baroque belfry, its last stage in terracotta, and the Gothic church beside it."""
    from civic import frieze, lathe
    b, clay = city_parts(), 'cf8d66'
    def stage(z0, z1, r, mat):
        lathe(b,0.,0.,[(z0,r),(z1,r)],mat,8,pi/8.)
        lathe(b,0.,0.,[(z1-.07,r),(z1-.03,r+.07),(z1+.03,r+.07)],'stone' if mat != clay else clay,8,pi/8.)
    def openings(z, h, w, r):
        for i in range(8):
            a = pi/4.*i
            c, s, o = cos(a), sin(a), r*cos(pi/8.)+.012
            arch = [(-.5*w,-.5*h),(.5*w,-.5*h)]+[(.5*w*cos(pi*k/6.),.5*h+.5*w*sin(pi*k/6.)) for k in range(7)]
            b.face([(o*s+u*c,-o*c+u*s,z+v) for u,v in arch],'smoke')
    for z0,z1,r in ((-.3,1.35,.6),(1.35,2.4,.57),(2.4,3.45,.55)):
        stage(z0,z1,r,'sandstone')
    openings(2.86,.46,.18,.55)
    openings(1.85,.2,.1,.57)
    lathe(b,0.,0.,[(3.46,.62),(3.64,.62)],'stone',8,pi/8.)
    stage(3.46,4.2,.46,clay)
    openings(3.8,.3,.16,.46)
    lathe(b,0.,0.,[(4.2,.46),(4.38,.4),(4.52,.27),(4.6,.12)],'b8744f',8,pi/8.)
    lathe(b,0.,0.,[(4.58,.1),(4.82,.1),(4.84,.15),(5.05,.01)],clay,8,pi/8.)
    b.block(-1.7,.35,.75,2.4,1.25,1.9,'sandstone')
    for y,flip in ((-.33,1),(1.03,-1)):
        b.face([(-2.95,y,1.66),(-.45,y,1.66),(-.45,.35,2.12),(-2.95,.35,2.12)][::flip],'b56a4a')
    for x,flip in ((-2.9,-1),(-.5,1)):
        b.face([(x,-.275,1.7),(x,.975,1.7),(x,.35,2.1)][::flip],'sandstone')
    for i in range(5):
        b.block(-.8-.47*i,-.36,.6,.12,.2,1.7,'stone')
        if i < 4:
            b.block(-1.03-.47*i,-.285,1.,.13,.03,.7,'smoke')
    lathe(b,-2.95,.35,[(-.3,.56),(1.5,.56)],'sandstone',8,pi/8.)
    lathe(b,-2.95,.35,[(1.5,.62),(1.86,.02)],'b56a4a',8,pi/8.)
    return b


def ciutat(x, d):
    """Where the town of the kit takes over from the houses along the edge."""
    k = town.size(d)
    r, q = float(signed(vora_,x,d)), float(signed(llera_,x,d))
    m, half = eix_verd(d)
    if 14. < d < 55. and abs(x-m) < half+.25*k:
        return False
    if r > -1.1*k:
        return q > 9.3*k and d > 2.
    if d < 17. and x > -10.8:
        return False
    return not (r > -14.6 and d < 13.)


def barri(x, d):
    if float(signed(vora_,x,d)) > 0.:
        return 'quarter' if d < 60. else 'industry' if (x*.31+d*.17)%5. < 1.4 else 'estate'
    if d < 60. and x < -5.:
        return 'old'
    if d > 88.:
        return 'villas'
    return 'estate' if (x*.27+d*.19)%6. < 1. else 'quarter'


eix_macia(Random(1992))
town.put(sant_felix(),*town.spot(-8.1,.474),.3,name='Sant Fèlix',flood=.35,haze=.05,scale=1.04)
town.put(bd.skyscraper(5.4,1.6,1.6,style='glass'),*town.spot(-5.6,.447),.35,name='Torre Millenium',haze=.12)
town.put(bd.skyscraper(4.2,1.4,1.4,style='glass'),*town.spot(-4.5,.449),.35,name='Eix Macià',haze=.12)
for i,(u,top,w,l,h) in enumerate(((1.55,.497,4.7,2.,2.83),(3.2,.487,3.3,2.2,3.6),(3.2,.474,5.4,2.2,4.32))):
    x, d = town.spot(u,top)
    town.put(bd.skyscraper(h,w,l,style='ribbon' if i%2 else 'slab',podium=False),x,d,.5,name='Hospital Parc Taulí %d'%i,haze=.05)
for i,(u,top,h) in enumerate(((-12.6,.468,4.4),(-16.8,.45,3.6),(1.,.446,3.2),(-2.6,.452,3.4),(-10.2,.455,3.5),(18.6,.452,3.6))):
    town.put(bd.chimney(h,r=.05*h,tone='b0634a',bands=None,lights=False),*town.spot(u,top),0.,name='Xemeneia %d'%i)
veg, soil = Random(7), Frame('Troncs')
for i in range(640):
    d = veg.uniform(14.5,96.)
    k = town.size(d)
    x = veg.uniform(4.,32.)
    r, q = float(signed(vora_,x,d)), float(signed(llera_,x,d))
    if not (r > .3*k and abs(q) > (float(mig(d))+1.5)*k and q < 9.*k and abs(lens.see(x,d,0.)[0]) < 25.):
        continue
    if d > 52.:
        town.tree(x,d,veg.choice((.56,.65,.78,.9))*k,terra(x,d)-.05)
    elif i%3 == 0 or r < 1.6*k and d < 34.:
        g = soil.child(x,d,terra(x,d)-.04,veg.uniform(0.,360.))
        pi_blanc(g,veg.uniform(1.6,2.3)*k,veg.uniform(.6,.8)*k,veg,5 if d < 34. else 3) if i%2 else arbre(g,veg.uniform(1.4,2.)*k,veg.uniform(.6,.85)*k,veg,veg.choice(('Alzina','Pollancre')),5 if d < 34. else 3)
spark = town.spark
town.spark = lambda x,d,height=1.: None if abs(x-eix_verd(d)[0]) < eix_verd(d)[1]+.1 and d < 56. else spark(x,d,height)
town.fill(barri,walls=('f0e6d2','ead4ac','dcb68a','f1ebdf','c98f6c','d9c8ab','bb7f62'),roofs=('b9674a','c57a55','a9583e','cf8f68','b0694c'),roof=('flat','flat','gabled','flat'),
          old=('gabled','flat','gabled','flat'),rise=.17,floors=(2,2,3,3,4),slabs=(4,5,6,8),trees=('4d6638','688045','3c5736','7f8f4d'),lawn='7f9150',crops=('7f9150','8a9a58'),paving='b5a592',
          lit=.32,lamps=4,leafy=.8,cypress=.08,pines=.3,where=ciutat,fit=True)
town.stats()

group('16  •  Sant Llorenç del Munt')
bd.air(day='9fb8d6',evening='a896bd')
foot = skyline+.001
bd.mountains('Montserrat',[(-31,1.),(-24.,1.2),(-19.,1.5),(-16.4,1.9),(-15.2,2.35),(-14.6,2.1),(-13.9,2.6),(-13.4,2.3),(-12.8,2.75),(-12.2,2.4),(-11.6,2.85),(-11.,2.5),(-10.4,2.95),(-9.9,2.55),(-9.3,2.8),(-8.8,2.4),(-8.2,2.6),(-7.6,2.1),(-6.8,2.),(-5.8,1.5),(-4.,1.),(0.,.8),(10.,.6),(31.,.6)],
             208.,foot,haze=.52,rugged=.9,rock=('b7a9ab','8d838f'),treeline=.4,sky=.16,seed=4,detail=.85)
bd.mountains('Montcau i Obac',[(-31,1.2),(-22,1.3),(-14,1.3),(-9.,1.5),(-5.4,1.8),(-3.2,2.1),(-1.6,1.9),(.4,2.05),(2.4,2.),(5.,2.2),(7.4,2.3),(8.4,2.7),(9.2,3.25),(9.8,3.2),(10.6,2.7),(11.8,2.2),(14.,1.9),(17.,1.7),(21.,1.4),(26.,1.2),(31.,1.)],
             184.,foot,haze=.38,rugged=.7,rock=('b88f80','8b6a68'),cover=('4f6a55','6d8058'),treeline=.8,canopy=.03,sky=.1,seed=7,detail=.8)
mola = bd.mountains('La Mola',[(-31,.8),(-12.,.8),(-4.,1.),(0.,1.3),(2.4,1.8),(3.6,2.5),(4.1,3.3),(4.5,3.62),(5.6,3.74),(6.7,3.66),(7.,3.4),(7.4,2.6),(8.2,2.),(10.,1.6),(13.,1.3),(18.,1.1),(24.,.9),(31,.8)],
                    164.,foot,haze=.25,rugged=.5,rock=('c39a86','94716a'),cover=('46624a','66784e'),treeline=.68,canopy=.03,sky=.07,seed=11,detail=.85)
bd.hills('Castellar',[(-31,.9),(-25,.8),(-20,1.),(-15,.8),(-11,.95),(-7,.75),(-3,.95),(1,.8),(4.6,1.1),(9,.95),(13,1.3),(17,1.1),(21,1.5),(25,1.3),(31,1.6)],
         130.,foot,haze=.17,woods=('40594a','647650'),canopy=.09,rugged=.4,lights=50,seed=5,detail=.8)

group('17  •  Gent')
colla([(-3.4,.4,2),(.6,.3,2),(-.2,-.6,1),(-3.9,2.6,1),(1.,3.,2),(-2.6,4.6,2),(-8.8,-4.2,2),(-11.4,-5.7,1),(-14.6,-7.4,3),(-17.6,-9.1,2),(-21.,-10.9,2),(-6.2,-2.7,2),(-4.4,-1.9,1),(-1.6,-1.,2),(-24.6,-12.9,2),
       (-6.6,12.6,2),(.4,14.4,1),(-3.,10.,2)],Random(31))
pagesos = Frame('Gent')
rng = Random(77)
for x,d in ((-9.2,-10.),(-6.4,-9.7),(-4.2,-11.4),(-9.8,-14.6),(-3.6,-6.3),(-1.4,-24.9-3.),(4.2,-25.2),(-6.8,-33.),(9.,-19.6),(1.2,-31.6),(-12.6,-36.)):
    g = pagesos.child(x,d,terra(x,d),rng.uniform(0.,360.))
    persona(g,rng,.41,hat=True)
    g.tube((.09,-.1,0.),(.05,-.02,.42),.008,'Fusta',n=4)
    g.box(.09,-.14,.012,.07,.09,.014,'Ferro')
finish()

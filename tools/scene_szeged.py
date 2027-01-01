"""Szeged. The Votive Church above the Tisza, seen from the bathing beach of Újszeged.

The camera stands over the left bank, just upstream of the Downtown Bridge, and looks west-south-west, 245 degrees and 11.5
down. The river runs away from the viewer to the left, south-west, and the bridge crosses it from the near left to the town.
The church turns its choir and its dome towards the river, its two towers stand beyond them. The order is the true one: bridge
243 degrees, church 245, museum 273, synagogue 280. The panorama is squeezed from some 80 degrees and the river to two thirds
of its width, so the museum and the theatre stand closer to the bridge than they do. Behind the town lies the Great Plain, flat to the horizon. The evening sun stands on the right.
"""
from math import atan2, ceil, cos, exp, hypot, pi, radians, sin, sqrt, tau
from random import Random

import numpy as np

from hillside import aim_camera

pitch, distance, target = 11.5, 190., 4.69
tilt = radians(pitch)
aim_camera(xyz(0.,-distance*cos(tilt),target+distance*sin(tilt)),pitch,450.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))

import backdrop as bd  # reads the camera above
from civic import archivolt, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, color, foliage, key, moments

VÍZ, RAKPART = -1.35, -.78       # the river and the lower quay, the streets of the town are at 0
kocka = Random(1879)
lens = bd.Lens()

for name,tone,shade in (
        ('Vakolat sárga','f2cd7c','d3a653'), ('Vakolat krém','f6e5bf','dac392'), ('Vakolat vaj','f3dc9f','d6b872'), ('Vakolat fehér','f8f1e2','ddd1bb'),
        ('Vakolat barack','efc193','cf996a'), ('Vakolat zöld','c5cfa6','a1ae80'), ('Vakolat szürke','d7cfc1','b3a998'), ('Vakolat rózsa','e2a68b','c08067'),
        ('Mészkő','ecdfc5','cdbb9b'), ('Lábazat','b4a894','938673'), ('Kövezet','bcaf9b','9b8d79'), ('Sétány','d3c5ab','b5a486'), ('Aszfalt','7c7873','625f5b'),
        ('Rakpartkő','c0b39d','988b75'), ('Homok','e6d2a4','c9b07c'), ('Nedves homok','c3a876','a48a5b'), ('Gyep','86a24e','5f7f38'), ('Part füve','8b9d55','677b3b'),
        ('Murva','dccba6','bda781'), ('Bádog','7f8c92','636f75'), ('Meszelt fal','fbf6ea','e4dac6'), ('Csónakfa','a8733f','7b4f28')):
    surface(name,tone,.8,texture=(shade,(2.2,2.4,2.9),.014))
city_bond(surface('Rézsűkő','b5a892',.84,texture=('8b7f6b',(3.1,3.3,3.9),.02)),True)
city_bond(surface('Hídkő','cdbfa4',.8,texture=('a4967b',(2.6,2.8,3.4),.016)),True)
for name,tone,shade in (('Cserép','bf5f3f','92432c'), ('Cserép régi','9f5842','743d2d'), ('Cserép világos','cd7a50','a4583a'), ('Cserép barna','8a5444','63392d')):
    city_pantiles(name,tone,shade,rib=.12,course=.075)
city_bond(surface('Pala','64757d',.55,texture=('46555c',(1.2,1.4,2.1),.016)),course=.1)
city_bond(surface('Kupolapala','8fa3ab',.5,texture=('6c8089',(1.2,1.4,2.1),.014)),course=.12)
surface('Rézpatina','76a893',.5,.25,('4f7d6b',(3.1,3.3,1.4),.012))
surface('Arany','f3c35b',.28,.7)
surface('Vas','2f3639',.45,.35)
surface('Acél','a7b7ae',.5,.25,('84958c',(2.4,2.4,2.4),.006))
surface('Festett fehér','f4f2ea',.45)
surface('Fa','96683f',.65,texture=('674327',(4.,4.,.6),.012))
surface('Deszka','bd9462',.7,texture=('8b6740',(4.,.7,4.),.01))
surface('Nád','bfa066',.85,texture=('8d713f',(5.,5.,1.1),.03))
surface('Lámpás','ffe0a6',.3,glow=5.2)
surface('Parázs','ff8a35',.5,glow=4.6)
surface('Halászlé','c43d1b',.25)
surface('Paprika','c9261c',.32)
surface('Hab','eef3ec',.45)
surface('Medence','6fc6cc',.08,texture=('97d8da',(2.,2.,2.),.006))
# The tall windows of the church are dark by day and glow when it is lit inside.
surface('Dómablak','2c3b4a',.16)
üveg = material('Dómablak').node_tree.nodes['Principled BSDF']
üveg.inputs['Emission Color'].default_value = color('ffb05a')
for frame, phase in moments:
    key(üveg.inputs['Emission Strength'],'default_value',dict(night=1.3,dusk=.95,dawn=.1,evening=.03).get(phase,0.),frame)


def tégla(name, tone, shade, *, row=.07, width=.2, joint='d3ab8c', share=.32, band=None):
    """Brickwork with uneven firing. band = (first height, distance, thickness) lays courses of pale stone into it."""
    nt = surface(name,tone,.84,texture=(shade,(1.2,1.4,1.8),.01)).node_tree
    add, link, shader = nt.nodes.new, nt.links.new, nt.nodes['Principled BSDF']
    split, along, uv = add('ShaderNodeSeparateXYZ'), add('ShaderNodeMath'), add('ShaderNodeCombineXYZ')
    brick, fired, pointed, part = (add('ShaderNode'+k) for k in ('TexBrick','MixRGB','MixRGB','Math'))
    link(nt.nodes['Texture Coordinate'].outputs['Object'],split.inputs[0])
    for k in (0,1):
        link(split.outputs[k],along.inputs[k])
    link(along.outputs[0],uv.inputs[0])
    link(split.outputs[2],uv.inputs[1])
    link(uv.outputs[0],brick.inputs['Vector'])
    brick.squash, brick.squash_frequency = .5, 2
    for socket,v in (('Scale',1.),('Brick Width',width),('Row Height',row),('Mortar Size',.07*row),('Mortar Smooth',.6),
                     ('Bias',-.2),('Color1',color('ffffff')),('Color2',color('b08c80'))):
        brick.inputs[socket].default_value = v
    fired.blend_type, fired.inputs[0].default_value = 'MULTIPLY', .7
    link(shader.inputs['Base Color'].links[0].from_socket,fired.inputs[1])
    link(brick.outputs['Color'],fired.inputs[2])
    part.operation, part.inputs[1].default_value = 'MULTIPLY', share
    link(brick.outputs['Fac'],part.inputs[0])
    link(part.outputs[0],pointed.inputs[0])
    link(fired.outputs[0],pointed.inputs[1])
    pointed.inputs[2].default_value = color(joint)
    last = pointed
    if band:
        z0, step, thick = band
        shift, turn, low, last = add('ShaderNodeMath'), add('ShaderNodeMath'), add('ShaderNodeMath'), add('ShaderNodeMixRGB')
        for node,op,v in ((shift,'SUBTRACT',z0),(turn,'FLOORED_MODULO',step),(low,'LESS_THAN',thick)):
            node.operation, node.inputs[1].default_value = op, v
        link(split.outputs[2],shift.inputs[0])
        link(shift.outputs[0],turn.inputs[0])
        link(turn.outputs[0],low.inputs[0])
        link(low.outputs[0],last.inputs[0])
        link(pointed.outputs[0],last.inputs[1])
        last.inputs[2].default_value = color('e2d0ae')
    link(last.outputs[0],shader.inputs['Base Color'])


tégla('Dómtégla','8c3f2e','642b20',band=(.32,.44,.052))
tégla('Klinker','a45640','7a3b2b')
falak = ('Vakolat sárga','Vakolat krém','Vakolat vaj','Vakolat fehér','Vakolat barack','Vakolat krém','Vakolat sárga','Vakolat zöld','Vakolat szürke','Vakolat vaj','Vakolat rózsa')
tetők = ('Cserép','Cserép régi','Cserép','Cserép világos','Cserép régi','Cserép barna')
szobák = ('cool','smoke','cool','curtain','honey','cool','amber','smoke','cool','honey')


class Telek(city_parts):
    """Local axes inside a shared mesh: u to the right, v away from the front, w up."""
    def __init__(self, into, x=0., d=0., z=0., turn=0., scale=1.):
        super().__init__()
        self.into, self.at, self.k, self.a = into, (x,d,z), scale, turn+getattr(into,'a',0.)
        self.c, self.s = cos(turn)*scale, sin(turn)*scale

    def local(self, u, v, w=0.):
        x, d, z = self.at
        return x+self.c*u-self.s*v, d+self.s*u+self.c*v, z+self.k*w

    def point(self, u, v, w=0.):
        p = self.local(u,v,w)
        return self.into.point(*p) if isinstance(self.into,Telek) else p

    def add(self, vs, fs, m):
        self.into.add([self.local(*v) for v in vs],fs,m)

    def seen(self, least=.03):
        """Whether a wall along u shows its front to the camera."""
        x, d, _ = self.point(0,0,0)
        return (sin(self.a)*(lens.x-x)-cos(self.a)*(lens.d-d))/hypot(lens.x-x,lens.d-d) > least


def sima(t):
    t = min(1.,max(0.,t))
    return t*t*(3-2*t)


class Vonal:
    """A smooth line through (x, d) points. at(s, o) lies s metres along it and o metres to its left."""
    def __init__(self, points, step=.5):
        way = np.array(bd._walk(points,step))
        self.p, self.t = way[:,:2], way[:,2:]
        self.s = np.concatenate([[0.],np.cumsum(np.hypot(*np.diff(self.p,axis=0).T))])

    def at(self, s, o=0.):
        x, d, u, v = (float(np.interp(s,self.s,q)) for q in (*self.p.T,*self.t.T))
        return x-v*o, d+u*o, atan2(v,u)

    def hol(self, x):
        """The station at x, for a line that runs from left to right."""
        return float(np.interp(x,self.p[:,0],self.s))

    def od(self, x, d):
        """The signed distance from the line, positive on its left. Takes numbers or arrays."""
        q, a, b = np.stack([np.ravel(x),np.ravel(d)],1).astype(float), self.p[:-1], np.diff(self.p,axis=0)
        out = []
        for part in np.array_split(q,max(1,len(q)//3000)):
            r = part[:,None,:]-a
            t = np.clip((r*b).sum(2)/(b*b).sum(1),0,1)
            away = r-t[:,:,None]*b
            far = np.hypot(away[:,:,0],away[:,:,1])
            k = far.argmin(1)
            i = np.arange(len(part))
            out.append(far[i,k]*np.where(b[k,0]*r[i,k,1]-b[k,1]*r[i,k,0] >= 0,1.,-1.))
        out = np.concatenate(out)
        return float(out[0]) if np.ndim(x) == 0 else out.reshape(np.shape(x))


# Both lines are the edge of the water and come out of the distance towards the viewer. The town lies on the left of its
# line, the beach on the right of the other. Downstream the river turns away behind the woods.
jobb = Vonal([(-24.5,84.),(-21.2,66.),(-19.,50.),(-17.9,37.),(-17.3,26.),(-16.7,17.),(-15.5,9.),(-13.4,1.6),(-8.1,-6.),(-2.2,-14.1),(3.7,-22.2),
              (7.4,-25.6),(13.,-27.8),(21.,-29.6),(32.,-31.2),(60.,-34.)])
bal = Vonal([(-33.,84.),(-29.2,62.),(-26.4,44.),(-25.3,28.),(-24.9,14.),(-24.,3.),(-22.2,-6.),(-18.6,-14.4),(-13.6,-21.6),(-8.6,-27.6),(-3.2,-33.2),
             (2.6,-39.2),(8.2,-45.6),(13.6,-52.6),(18.6,-60.4),(25.,-72.),(33.,-88.)])
NEAR, FAR, TOP = 17., 78., .457
city = bd.City('Szeged',1879,near=NEAR,far=FAR,top=TOP,level=-.03,turn=.3,shrink=.42,cell=(8.8,7.6),storey=.44,haze=(.03,.36),paint=60.,start=-14.)


def talaj(d):
    """The streets are level as far as NEAR, then the ground falls away from the viewer with the town."""
    return city.base(d)-city.base(NEAR) if d > NEAR else 0.


def part(x, o=0.):
    """A point o metres inland of the town's waterside: x, d and the bearing of the bank."""
    return jobb.at(jobb.hol(x),o)


def túl(x, t=0.):
    """The same on the near bank, t metres from the water."""
    return bal.at(bal.hol(x),-t)


# --- The river ------------------------------------------------------------------------------------------------------------

group('09  •  Tisza')


def hullám(x, d):
    t = .6*sin(.52*d+.7*x)+.5*sin(.7*x-.35*d)
    return .012*sin(.5*x+1.5*d+t)+.007*cos(1.4*x-2.6*d+.7*t)+.004*sin(4.7*d+1.3*x+t)


def vízszint(x, d):
    k = city.size(d)
    return VÍZ*k+talaj(d)+k*hullám(x,d)


def homokpart(x):
    """The width of the sand. It ends below the bridge, where willows stand by the water."""
    return 1.5+4.9*sima((x+12.5)/5.)+1.2*exp(-((x-4.)/5.)**2)


def tisza():
    """One sheet for the whole river, cut out along the banks. It keeps the shallows in an attribute."""
    nt = material('Fjord').node_tree
    nt.nodes['Bump'].inputs['Distance'].default_value = .02
    shader = nt.nodes['Principled BSDF']
    shader.inputs['Roughness'].default_value = .085
    ramp = shader.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = color('4a5a38'), color('8f9963')
    shoal, blend = nt.nodes.new('ShaderNodeAttribute'), nt.nodes.new('ShaderNodeMixRGB')
    shoal.attribute_name = 'Sekély'
    nt.links.new(shoal.outputs['Fac'],blend.inputs[0])
    nt.links.new(ramp.outputs[0],blend.inputs[1])
    blend.inputs[2].default_value = color('c4ad76')
    nt.links.new(blend.outputs[0],shader.inputs['Base Color'])
    xs, ds = np.arange(-46.,46.1,.5), np.concatenate([np.arange(-90.,-8.,.38),np.arange(-8.,66.,.8)])
    x, d = np.meshgrid((xs[1:]+xs[:-1])/2,(ds[1:]+ds[:-1])/2,indexing='ij')
    reach = np.array([lens.reach(max(q,-80.))+2. for q in d[0]])
    keep = (jobb.od(x,d) < .8) & (bal.od(x,d) > -.9) & (np.abs(x) < reach)
    index, vs, fs = {}, [], []
    def corner(i, j):
        if (i,j) not in index:
            index[i,j] = len(vs)
            vs.append((float(xs[i]),float(ds[j])))
        return index[i,j]
    for i,j in zip(*np.nonzero(keep)):
        fs.append(tuple(corner(*q) for q in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))))
    sheet = mesh('Tisza',[xyz(x,d,vízszint(x,d)) for x,d in vs],fs,'Fjord',True)
    off = bal.od(np.array([q[0] for q in vs]),np.array([q[1] for q in vs]))
    sheet.data.attributes.new('Sekély','FLOAT','POINT').data.foreach_set('value',[.85*sima(1-o/2.4) if q[1] < -14. else .3*sima(1-o) for o,q in zip(off,vs)])
    # Far downstream the air lies over the water.
    bd._fade(material('Fjord'),(6.,0.,60.,.3),.1)


tisza()


# --- The banks ------------------------------------------------------------------------------------------------------------

group('10  •  Rakpart')


def sáv(name, line, s0, s1, profile, m, step=.7, smooth=True):
    """Sweep a section of (offset, height) points along a line. It shrinks and sinks with the distance."""
    n = max(2,round((s1-s0)/step))
    def vertex(i, j):
        s = s0+(s1-s0)*i/n
        o, z = profile[j]
        d = line.at(s)[1]
        k = city.size(d)
        x, d, _ = line.at(s,(o(s) if callable(o) else o)*k)
        return xyz(x,d,z*k+talaj(d))
    ob = grid_mesh(name,n,len(profile)-1,vertex,m)
    if not smooth:
        ob.data.polygons.foreach_set('use_smooth',[False]*len(ob.data.polygons))
    return ob


VÉG = jobb.hol(58.)
ALSÓ, FELSŐ = 2.5, 3.9            # from the water: the foot and the head of the stairs
messze = jobb.hol(-18.6)
# Beyond the steps the graded bank continues into the flood-plain woods.
# Tuck the low end under the river to cover the sawtooth edge of its grid.
sáv('Continuous park',jobb,jobb.hol(-21.7),messze+.54,
    [(-.67,-2.1),(.25,-.95),(1.7,-.41),(5.8,-.09),(11.2,-.16)],'Gyep',1.2)
sáv('Quay coping',jobb,messze,VÉG,[(-.35,-2.1),(0.,-1.36),(.5,-.8)],'Rézsűkő',smooth=False)
sáv('Quay coping',jobb,messze,VÉG,[(.46,-.86),(.46,-.73),(.74,-.73),(.74,-.8)],'Mészkő',smooth=False)
sáv('Road bed',jobb,messze,VÉG,[(.72,RAKPART),(ALSÓ+.02,RAKPART)],'Kövezet')
FOK = 5
lépcső = [(ALSÓ,RAKPART-.02)]
for i in range(FOK):
    o0, z1 = ALSÓ+(FELSŐ-ALSÓ)*i/FOK, RAKPART-RAKPART*(i+1)/FOK
    lépcső += [(o0,z1),(o0+(FELSŐ-ALSÓ)/FOK,z1)]
sáv('Rakparti lépcső',jobb,messze,VÉG,lépcső,'Rakpartkő',smooth=False)
sáv('Road bed',jobb,messze,VÉG,[(FELSŐ,0.),(5.86,0.)],'Sétány')
sáv('Road bed',jobb,messze,VÉG,[(5.84,-.004),(7.62,-.004)],'Aszfalt')
sáv('Road bed',jobb,messze,VÉG,[(7.6,0.),(9.2,0.)],'Sétány')


# --- Building blocks ------------------------------------------------------------------------------------------------------

def hasáb(q, u0, u1, v0, v1, z0, z1, m):
    q.block((u0+u1)/2,(v0+v1)/2,(z0+z1)/2,u1-u0,v1-v0,z1-z0,m)


def nyereg(q, u0, u1, v0, v1, z, rise, a=0., b=0., m='Cserép', wall='Vakolat krém', o=.07, cap=None):
    """A steep roof with its ridge along u. a and b are the lengths of the hips, 0 makes a gable."""
    v, top = (v0+v1)/2, z+rise
    low = z-o*rise/((v1-v0)/2)
    A, B = (o if a else 0.), (o if b else 0.)
    e = [(u0-A,v0-o,low),(u1+B,v0-o,low),(u1+B,v1+o,low),(u0-A,v1+o,low)]
    r = [(u0+a,v,top),(u1-b,v,top)]
    q.face([e[0],e[1],r[1],r[0]],m)
    q.face([e[2],e[3],r[0],r[1]],m)
    q.face([e[1],e[2],r[1]],m if b else wall)
    q.face([e[3],e[0],r[0]],m if a else wall)
    if u1-b-u0-a > .1:
        q.block((u0+a+u1-b)/2,v,top+.01,u1-b-u0-a+.03,.07,.05,cap or ('Cserép régi' if m.startswith('Cserép') else m))


def ablak(f, u, y, z, w, h, trim='Vakolat fehér', glass=None, rich=True, k=.03):
    """A window on the wall v = y, with a frame k wide. Rich ones have a hood, a sill and a mullion off the middle."""
    a, b = y-.4*k, y-.8*k
    f.face([(u-w/2-k,a,z-k),(u+w/2+k,a,z-k),(u+w/2+k,a,z+h+k),(u-w/2-k,a,z+h+k)],trim)
    f.face([(u-w/2,b,z),(u+w/2,b,z),(u+w/2,b,z+h),(u-w/2,b,z+h)],glass or kocka.choice(szobák))
    if rich:
        f.block(u,y-1.1*k,z+h+1.6*k,w+3.6*k,2.2*k,1.1*k,trim)
        f.block(u,y-.9*k,z-1.1*k,w+2.6*k,1.8*k,.8*k,trim)
        f.block(u+.04*w,y-.95*k,z+h/2,.5*k,.34*k,h,trim)


def ív(w, h, n=8):
    """The outline of a round-headed opening from its sill: two corners, then the head from right to left."""
    r = w/2
    return [(-r,0.),(r,0.),*((r*cos(pi*i/n),h-r+r*sin(pi*i/n)) for i in range(n+1))]


def íves(f, u, y, z, w, h, trim='Mészkő', glass='Dómablak', b=.045, out=.04, n=8, bars=False):
    """A round-headed window or door in a raised frame of pale stone."""
    r = w/2
    f.face([(u+a,y-.25*out,z+c) for a,c in ív(w,h,n)],glass)
    archivolt(f,u,y-out,z+h-r,r,r,b,out,trim,n)
    for s in (-1,1):
        f.block(u+s*(r+b/2),y-out/2,z+(h-r)/2,b,out,h-r,trim)
    f.block(u,y-.7*out,z-.4*b,w+3*b,1.4*out,.8*b,trim)
    if bars:
        f.block(u+.03*w,y-.45*out,z+.47*h,.07*w,.12*out,.92*h,trim)


def ívsor(f, u0, u1, y, z, n, m='Mészkő', out=.035, drop=1.):
    """A Lombard frieze: a row of small arches below a cornice whose underside is at z."""
    w = (u1-u0)/n
    r = .36*w
    for i in range(n):
        c = u0+(i+.5)*w
        top, spring = z, z-.18*w*drop-r
        arc = [(c-w/2,spring-.14*w*drop),(c-r,spring-.14*w*drop),*((c-r*cos(pi*k/4),spring+r*sin(pi*k/4)) for k in range(5)),(c+r,spring-.14*w*drop),(c+w/2,spring-.14*w*drop)]
        for (a,s),(b,t) in zip(arc,arc[1:]):
            if b-a > 1e-6:
                f.face([(a,y-out,s),(b,y-out,t),(b,y-out,top),(a,y-out,top)],m)


def óra(f, y, z, r):
    """A clock face with its ring, hour marks and hands at ten past seven."""
    f.face([(1.13*r*cos(tau*i/20),y-.012,z+1.13*r*sin(tau*i/20)) for i in range(20)],'Vas')
    f.face([(r*cos(tau*i/20),y-.02,z+r*sin(tau*i/20)) for i in range(20)],'Óralap')
    for i in range(12):
        a = tau*i/12
        f.face([(e*cos(a)*r-s*.03*r*sin(a),y-.026,z+e*sin(a)*r+s*.03*r*cos(a)) for e,s in ((.76,-1),(.92,-1),(.92,1),(.76,1))],'Vas')
    for a,l,w,o in ((radians(30.),.74,.035,.032),(radians(-125.),.5,.05,.037)):
        f.face([(e*cos(a)*r-s*w*r*sin(a),y-o,z+e*sin(a)*r+s*w*r*cos(a)) for e,s in ((-.12,-1),(l,-1),(l,1),(-.12,1))],'Vas')


def rózsa(f, u, y, z, r, n=8):
    """A rose window: a ring of stone, dark glass and a wheel of spokes."""
    f.face([(u+r*cos(tau*i/20),y-.012,z+r*sin(tau*i/20)) for i in range(20)],'Dómablak')
    archivolt(f,u,y-.045,z,r,r,.05,.045,'Mészkő',20,0.,tau)
    for i in range(n):
        a = tau*(i+.5)/n
        f.face([(u+e*r*cos(a)-s*.018*sin(a),y-.024,z+e*r*sin(a)+s*.018*cos(a)) for e,s in ((.2,-1),(.99,-1),(.99,1),(.2,1))],'Mészkő')
    f.face([(u+.22*r*cos(tau*i/10),y-.03,z+.22*r*sin(tau*i/10)) for i in range(10)],'Mészkő')


def kereszt(q, u, v, z, h, m='Arany'):
    lathe(q,u,v,[(z-.02,.012),(z+.05,.045),(z+.1,.045),(z+.16,.012)],m,8)
    q.block(u,v,z+.12+h/2,.026,.026,h,m)
    q.block(u,v,z+.12+.66*h,.44*h,.024,.027,m)


# --- The Votive Church ----------------------------------------------------------------------------------------------------

group('11  •  Fogadalmi templom')
surface('Óralap','fbf7ea',.4,glow=.5)
DÓM, DT = (-1.4,4.), .15
T, M, D, K = 'Dómtégla', 'Mészkő', 'Pala', 'Kupolapala'


def párkány(q, u0, u1, v0, v1, z, h=.07, out=.06, m='Mészkő'):
    """A moulding round a rectangular block, its underside at z."""
    hasáb(q,u0-out,u1+out,v0-out,v1+out,z,z+h,m)


def szentély(q):
    """The choir towards the river: a low ambulatory, the tall apse with its dwarf gallery, the gable of the choir."""
    c, n = -2.95, 12
    lathe(q,0,c,[(-.05,2.1),(.16,2.1),(.18,2.03),(1.42,2.03)],T,n,pi/12)
    lathe(q,0,c,[(1.42,2.11),(1.5,2.11),(1.52,2.08),(2.02,1.35)],D,n,pi/12)
    lathe(q,0,c,[(1.4,1.33),(3.0,1.33)],T,n,pi/12)
    lathe(q,0,c,[(3.0,1.4),(3.08,1.42),(3.1,1.41),(3.92,.04)],D,n,pi/12)
    lathe(q,0,c,[(2.96,1.41),(3.04,1.425)],M,n,pi/12)
    lathe(q,0,c,[(2.5,1.355),(2.55,1.355)],M,n,pi/12)
    for k in range(-3,4):
        f = Telek(q,0,c,0,k*pi/6)
        low, high = -2.03*cos(pi/12), -1.33*cos(pi/12)
        if abs(k) < 3:
            íves(f,0,low,.42,.3,.72,out=.035)
        ívsor(f,-.5,.5,low,1.42,5)
        for s in (-1,1):
            f.block(s*.5,low-.015,.8,.07,.06,1.24,M)
        if abs(k) < 3:
            íves(f,0,high,1.98+(.0 if abs(k) < 2 else .06),.24,.5,b=.035,out=.03,n=6)
            # The dwarf gallery: dark arches between little columns.
            for i in range(3):
                f.face([(.19*(i-1)+a,high-.008,2.6+b) for a,b in ív(.12,.3,6)],'reveal')
            ívsor(f,-.33,.33,high,2.97,3,out=.03,drop=.5)
            for i in range(4):
                f.block(.19*(i-1.5),high-.03,2.72,.028,.05,.26,M)
    # The bay between apse and crossing, with a side aisle on either hand.
    hasáb(q,-1.4,1.4,c,-1.3,0.,3.3,T)
    for s in (-1,1):
        hasáb(q,*sorted((s*1.35,s*2.3)),-2.7,-1.3,0.,1.42,T)
        q.face([(s*2.38,-2.78,1.4),(s*2.38,-1.3,1.4),(s*1.39,-1.3,1.98),(s*1.39,-2.78,1.98)][::s],D)
        q.face([(s*2.38,-2.78,1.4),(s*1.39,-2.78,1.98),(s*1.39,-2.78,1.4)][::s],T)
        f = Telek(q,s*2.3,-1.95,0,s*pi/2)
        íves(f,0,0.,.42,.3,.7)
        f = Telek(q,s*1.4,-2.1,0,s*pi/2)
        for u in (-.42,.42):
            íves(f,u,0.,2.05,.24,.78,n=6)
        ívsor(f,-.85,.85,0.,3.22,8)
    párkány(q,-1.4,1.4,c,-1.3,3.22)
    gerinc(q,-1.4,1.4,c,-1.3,3.29,1.1,fríz=True)


def gerinc(q, u0, u1, v0, v1, z, rise, *, fríz=False, front=True):
    """A slate roof with its ridge away from the viewer. The gable faces the viewer, under a raking band of stone."""
    c, o = (u0+u1)/2, .08
    h = (u1-u0)/2
    low = z-o*rise/h
    for s,e in ((-1,u0-o),(1,u1+o)):
        q.face([(e,v0-.05,low),(c,v0-.05,z+rise),(c,v1,z+rise),(e,v1,low)][::-s],D)
    q.block(c,(v0+v1)/2,z+rise+.01,.07,v1-v0+.1,.05,D)
    if front:
        q.face([(u0,v0,z),(u1,v0,z),(c,v0,z+rise)],T)
        for s in (-1,1):
            a, b = (c+s*(h+.05),z-.05*rise/h), (c,z+rise+.02)
            t = .11
            pts = [(a[0],v0-.07,a[1]-t),(a[0],v0-.07,a[1]),(b[0],v0-.07,b[1]),(b[0],v0-.07,b[1]-1.3*t)]
            q.face(pts[::s],M)
            q.face([(a[0],v0-.07,a[1]-t),(b[0],v0-.07,b[1]-1.3*t),(b[0],v0,b[1]-1.3*t),(a[0],v0,a[1]-t)][::s],M)
        if fríz:
            for i in range(3):
                íves(Telek(q,c,v0,0),.27*(i-1),0.,z+.1+(.12 if i == 1 else 0.),.13,.36,b=.03,out=.03,n=6)


def kereszthajó(q):
    """The transept, its arms end in gables with a rose. Behind it follow nave and aisles."""
    a, b, h = 3.1, 1.42, 3.35
    hasáb(q,-a,a,-b,b,0.,h,T)
    párkány(q,-a,a,-b,b,h-.08)
    nyereg(q,-a,a,-b,b,h,1.12,m=D,wall=T,o=.09,cap=D)
    for s in (-1,1):
        f = Telek(q,s*a,0,0,s*pi/2)
        rózsa(f,0,0.,2.5,.42)
        for u in (-.7,0.,.7):
            íves(f,u,0.,.75,.28,.95)
        for i in range(3):
            íves(f,.3*(i-1),0.,h+.1+(.16 if i == 1 else 0.),.14,.4,b=.03,out=.03,n=6)
        for t in (-1,1):
            pts = [(t*(b+.08),-.05,h-.13),(t*(b+.08),-.05,h-.02),(0.,-.05,h+1.14),(0.,-.05,h+.98)]
            f.face(pts[::t],M)
            f.block(t*(b-.07),-.02,h/2,.15,.07,h-.1,M)
        # The long wall towards the river: two tall windows on each arm, pilasters at the ends.
        g = Telek(q,s*2.29,-b,0)
        for u in (-.34,.34):
            íves(g,u,0.,1.95 if s*u < 0 else 1.35,.27,1.02 if s*u < 0 else 1.62)
        ívsor(g,-.74,.74,0.,h-.08,7)
        g.block(s*.77,-.02,h/2,.15,.07,h-.1,M)
    hasáb(q,-1.4,1.4,b-.05,4.6,0.,h,T)
    hasáb(q,-2.5,2.5,b-.05,4.4,0.,1.9,T)
    for s in (-1,1):
        q.face([(s*1.49,b,h-.06),(s*1.49,4.6,h-.06),(0.,4.6,h+1.12),(0.,b,h+1.12)][::s],D)
        q.face([(s*2.58,b,1.86),(s*2.58,4.4,1.86),(s*1.4,4.4,2.55),(s*1.4,b,2.55)][::s],D)
        f = Telek(q,s*1.4,2.9,0,s*pi/2)
        for i in range(4):
            íves(f,(i-1.5)*.72,0.,2.62,.24,.5,n=6)
        f = Telek(q,s*2.5,2.9,0,s*pi/2)
        for i in range(4):
            íves(f,(i-1.5)*.72,0.,.6,.24,.8,n=6)


def kupola(q):
    """The crossing: a square base with four stair turrets, the octagonal drum and the slate dome with its lantern."""
    a = 1.4
    hasáb(q,-a,a,-a,a,3.3,4.5,T)
    párkány(q,-a,a,-a,a,4.44,.07,.05)
    for s in (-1,1):
        for t in (-1,1):
            u, v = s*(a-.02), t*(a-.02)
            lathe(q,u,v,[(3.2,.3),(5.02,.3)],T,8,pi/8)
            lathe(q,u,v,[(5.0,.35),(5.07,.36)],M,8,pi/8)
            lathe(q,u,v,[(4.36,.315),(4.41,.315)],M,8,pi/8)
            lathe(q,u,v,[(5.07,.35),(5.62,.02)],K,8,pi/8)
            for i in range(8):
                f = Telek(q,u,v,0,pi*i/4)
                if i in (0,1,7,2,6):
                    f.face([(x,-.3*cos(pi/8)-.012,4.56+z) for x,z in ív(.09,.32,6)],'reveal')
    R = 1.5
    r = R*cos(pi/8)
    lathe(q,0,0,[(4.42,R+.05),(4.6,R+.05),(4.62,R),(5.64,R)],T,8,pi/8)
    lathe(q,0,0,[(5.6,R+.09),(5.68,R+.12),(5.72,R+.12)],M,8,pi/8)
    for i in range(8):
        f = Telek(q,0,0,0,pi*i/4)
        if i in (0,1,2,6,7):
            for u in (-.27,.27):
                íves(f,u,-r,4.74,.26,.64,bars=True)
        ívsor(f,-.52,.52,-r,5.6,6)
        g = Telek(q,0,0,0,pi*(i+.5)/4)
        g.block(0,-R+.02,5.08,.13,.1,1.06,M)
    profil = ((5.72,1.6),(5.78,1.57),(6.02,1.4),(6.26,1.15),(6.48,.84),(6.66,.52),(6.76,.32))
    lathe(q,0,0,profil,K,8,pi/8)
    for i in range(8):
        a = pi/8+pi*i/4
        for (z0,r0),(z1,r1) in zip(profil[1:],profil[2:]):
            q.tube((r0*cos(a),r0*sin(a),z0),(r1*cos(a),r1*sin(a),z1),.032,M,n=5)
        f = Telek(q,0,0,0,pi*i/4)
        if i in (0,2,6):
            # Small dormers on the dome.
            f.block(0,-1.3,6.06,.2,.26,.26,M)
            f.face([(x,-1.436,5.98+z) for x,z in ív(.11,.18,6)],'reveal')
            for s in (-1,1):
                f.face([(s*.14,-1.46,6.16),(0,-1.46,6.3),(0,-.95,6.3),(s*.14,-.95,6.16)][::-s],K)
            f.face([(-.12,-1.434,6.18),(.12,-1.434,6.18),(0,-1.434,6.29)],M)
    lathe(q,0,0,[(6.72,.34),(6.8,.35),(6.82,.25),(7.14,.25)],M,8,pi/8)
    for i in range(8):
        f = Telek(q,0,0,0,pi*i/4)
        f.face([(x,-.25*cos(pi/8)-.01,6.86+z) for x,z in ív(.1,.24,6)],'honey')
    lathe(q,0,0,[(7.13,.31),(7.18,.31),(7.24,.24),(7.5,.03)],K,8,pi/8)
    kereszt(q,0,0,7.5,.3)


def torony(q, u, v):
    """One of the two towers: pilaster strips, storeys between Lombard friezes, belfry, clocks and a pointed spire."""
    a = .74
    t = Telek(q,u,v)
    hasáb(t,-a,a,-a,a,0.,7.1,T)
    for z,h,o in ((1.86,.07,.05),(3.28,.07,.05),(4.82,.08,.06),(6.2,.07,.05),(7.06,.1,.09)):
        párkány(t,-a,a,-a,a,z,h,o)
    for side in range(4):
        f = Telek(t,0,0,0,side*pi/2)
        if side == 2:
            continue
        for s in (-1,1):
            f.block(s*(a-.075),-a-.018,3.5,.17,.052,7.1,T)
        íves(f,0,-a,2.1,.26,.9,n=6)
        ívsor(f,-.56,.56,-a,3.28,5)
        for s in (-1,1):
            íves(f,s*.24,-a,3.62,.24,.86)
        ívsor(f,-.56,.56,-a,4.82,5)
        for i in range(3):
            # The bells hang behind open arches with louvres.
            c = .36*(i-1)
            íves(f,c,-a,5.06,.25,.88,glass='reveal')
            for k in range(3):
                f.block(c,-a-.004,5.18+.16*k,.24,.03,.03,'Fa')
        ívsor(f,-.56,.56,-a,6.2,5)
        óra(f,-a-.012,6.66,.3)
        for s in (-1,1):
            f.face([(s*.52+x,-a-.008,6.4+z) for x,z in ív(.1,.46,6)],'reveal')
        # A stone gable carries the cornice up into the spire, with a dormer in it.
        f.face([(-.34,-a-.03,7.16),(.34,-a-.03,7.16),(0,-a-.03,7.72)],T)
        for s in (-1,1):
            f.face([(s*.41,-a-.05,7.15),(s*.31,-a-.05,7.15),(0,-a-.05,7.66),(0,-a-.05,7.84)][::-s],M)
            f.face([(s*.41,-a-.05,7.15),(0,-a-.05,7.84),(0,-.3,7.84),(s*.41,-.52,7.15)][::-s],D)
        f.face([(x,-a-.034,7.22+z) for x,z in ív(.13,.28,6)],'reveal')
    for s in (-1,1):
        for e in (-1,1):
            p_ = s*(a-.08), e*(a-.08)
            lathe(t,*p_,[(7.12,.15),(7.62,.15)],T,8,pi/8)
            lathe(t,*p_,[(7.6,.19),(7.66,.19)],M,8,pi/8)
            lathe(t,*p_,[(7.66,.18),(8.2,.012)],D,8,pi/8)
    R = .74
    lathe(t,0,0,[(7.14,R),(7.3,.68),(9.44,.03)],D,8,pi/8)
    for i in range(8):
        w = pi/8+pi*i/4
        t.tube((.685*cos(w),.685*sin(w),7.3),(.03*cos(w),.03*sin(w),9.44),.024,M,.012,n=5)
    for z,r in ((8.02,.47),(8.72,.258)):
        lathe(t,0,0,[(z,r+.02),(z+.035,r+.01)],M,8,pi/8,caps=False)
    kereszt(t,0,0,9.42,.36)


def dóm(p):
    q = Telek(p,*DÓM,0.,DT)
    szentély(q)
    kereszthajó(q)
    kupola(q)
    for s in (-1,1):
        torony(q,s*2.2,4.95)
    # The front with the great rose looks away from the river, only its gable shows between the towers.
    hasáb(q,-1.5,1.5,4.3,5.5,0.,4.7,T)
    q.face([(-1.5,4.3,4.7),(1.5,4.3,4.7),(0,4.3,5.9)],T)
    for s in (-1,1):
        q.face([(s*1.56,4.24,4.64),(0,4.24,5.98),(0,5.5,5.98),(s*1.56,5.5,4.64)][::-s],D)
    hasáb(q,-2.6,2.6,-3.,4.5,-.02,.12,'Lábazat')


p = city_parts()
dóm(p)
p.draw('Fogadalmi templom',0,0,0)


# --- People, cars and lamps used all over the picture ---------------------------------------------------------------------

ruhák = ['c9503f','f1e6d2','3f6a8f','e2ad55','5e7f63','8d5f86','d98a70','eff0ea','39506a','b7c3b0']
fények = ('b8322b','e8e4dc','31475f','8d959c','2c3136','d9a43a','5f7f8c','efece6','f4f1ea','6f1f24')


def ember(q, u, v, z, h, shirt, pants='39465a', hat=None, skin='c1845a', step=.035):
    """Somebody standing or walking."""
    for s in (-1,1):
        q.tube((u+s*step*h/.42,v,z),(u+s*.012,v,z+.46*h),.042*h,pants,n=4)
    q.vertical(u,v,z+.4*h,z+.81*h,.11*h,shirt,.14*h,n=7)
    q.vertical(u,v,z+.81*h,z+.97*h,.06*h,skin,.085*h,n=7)
    if hat:
        lathe(q,u,v,[(z+.93*h,.19*h),(z+.955*h,.19*h),(z+.97*h,.1*h),(z+1.05*h,.07*h)],hat,9)
    else:
        q.vertical(u,v,z+.93*h,z+1.01*h,.095*h,'3b2c25',.06*h,n=7)


def kerékpáros(p, x, d, z, turn, shirt, k=1.1):
    """Somebody on a bicycle."""
    q = Telek(p,x,d,z,turn,k)
    for u in (-.15,.15):
        for i in range(12):
            a, b = tau*i/12, tau*(i+1)/12
            q.tube((u+.1*cos(a),0,.105+.1*sin(a)),(u+.1*cos(b),0,.105+.1*sin(b)),.009,'Vas',n=3)
        for i in range(3):
            c = pi*i/3+.3
            q.tube((u-.1*cos(c),0,.105-.1*sin(c)),(u+.1*cos(c),0,.105+.1*sin(c)),.003,'zinc',n=3)
    for a,b in (((-.15,.105),(-.05,.26)),((-.05,.26),(.12,.27)),((-.02,.1),(.12,.27)),((-.15,.105),(-.02,.1)),((-.02,.1),(-.05,.27)),((.15,.105),(.11,.32))):
        q.tube((a[0],0,a[1]),(b[0],0,b[1]),.011,shirt,n=4)
    q.tube((.11,-.05,.33),(.11,.05,.33),.009,'Vas',n=4)
    q.block(-.055,0,.285,.09,.045,.022,'Vas')
    q.tube((-.05,0,.29),(.02,0,.47),.056,shirt,.068,n=7)
    for s in (-1,1):
        q.tube((.01,s*.05,.44),(.11,s*.045,.34),.018,shirt,.014,n=4)
        q.tube((-.05,s*.03,.29),(.045,s*.035,.2+.03*s),.032,'39465a',.024,n=5)
        q.tube((.045,s*.035,.2+.03*s),(-.01,s*.035,.08+.04*s),.022,'39465a',.016,n=5)
    lathe(q,.035,0,[(.47,.02),(.51,.046),(.56,.045),(.6,.012)],'c1845a',8)
    lathe(q,.03,0,[(.55,.052),(.585,.045),(.612,.01)],shirt,8)


def autó(p, x, d, z, a, paint, k=1.75):
    """A small car, its nose along the bearing a."""
    q = Telek(p,x,d,z,a,k)
    rings(q,[[(u*c,v*c,w) for u,v in ((-.2,-.08),(.2,-.08),(.2,.08),(-.2,.08))] for w,c in ((.03,.94),(.06,1.),(.1,.98))],paint)
    rings(q,[[(u,v,w) for u,v in r] for w,r in ((.1,((-.15,-.07),(.09,-.07),(.09,.07),(-.15,.07))),(.155,((-.11,-.058),(.03,-.058),(.03,.058),(-.11,.058))))],'cool')
    q.block(-.04,0,.158,.14,.11,.008,paint)
    for u in (-.12,.12):
        for s in (-1,1):
            q.tube((u,s*.062,.032),(u,s*.085,.032),.032,'Vas',n=8)
    for v in (-.05,.05):
        q.block(.198,v,.075,.012,.03,.022,'opal')
        q.block(-.198,v,.075,.012,.03,.022,'c0392b')


def busz(p, x, d, z, a, paint, band, long=1.7):
    """A town bus."""
    q, m = Telek(p,x,d,z,a), long/2
    q.block(0,0,.12,long,.4,.14,band)
    q.block(0,0,.36,long,.4,.34,paint)
    q.block(0,0,.545,long-.08,.34,.035,'Vakolat fehér')
    q.block(-.2*long,0,.585,.3*long,.24,.05,'Vakolat szürke')
    for s in (-1,1):
        n = 7
        for i in range(n):
            a0, a1 = -m+.06+(long-.12)*i/n+.015, -m+.06+(long-.12)*(i+1)/n-.015
            low = .2 if i in (1,5) and s < 0 else .29
            q.face([(a0,s*.204,low),(a1,s*.204,low),(a1,s*.204,.48),(a0,s*.204,.48)][::-s],'cool' if i%3 else 'honey')
        for u in (-.3*long,.32*long):
            q.tube((u,s*.15,.075),(u,s*.206,.075),.075,'Vas',n=10)
    q.face([(m+.004,-.17,.24),(m+.004,.17,.24),(m+.004,.17,.5),(m+.004,-.17,.5)],'cool')
    q.face([(-m-.004,.17,.3),(-m-.004,-.17,.3),(-m-.004,-.17,.48),(-m-.004,.17,.48)],'cool')
    for v in (-.14,.14):
        q.block(m,v,.15,.014,.06,.04,'opal')
        q.block(-m,v,.17,.014,.05,.04,'c0392b')


def lámpaoszlop(p, x, d, z, h, turn=0., arms=2):
    """A cast-iron lamp post with one lantern or two."""
    q = Telek(p,x,d,z,turn)
    lathe(q,0,0,[(-.03,.06),(.05,.06),(.08,.035),(.3*h,.024),(.32*h,.034),(.34*h,.022),(h,.016)],'Vas',7)
    for s in ((-1,1) if arms == 2 else (0,)):
        if s:
            q.tube((0,0,h-.14),(s*.17,0,h-.04),.012,'Vas',n=4)
            q.tube((s*.17,0,h-.04),(s*.17,0,h+.02),.012,'Vas',n=4)
        w = h+(.02 if s else 0.)
        lathe(q,s*.17,0,[(w,.03),(w+.03,.045),(w+.14,.062)],'Lámpás',6)
        lathe(q,s*.17,0,[(w+.135,.08),(w+.15,.08),(w+.2,.025),(w+.24,.008)],'Vas',6)


def pad(p, x, d, z, turn):
    """A bench with iron ends."""
    q = Telek(p,x,d,z,turn)
    for u in (-.3,.3):
        for a,b in (((-.1,0.),(-.06,.17)),((.1,0.),(.09,.17)),((.09,.17),(.15,.34)),((-.06,.17),(.09,.17))):
            q.tube((u,a[0],a[1]),(u,b[0],b[1]),.012,'Vas',n=4)
    for i in range(3):
        q.block(0,-.06+.07*i,.175,.68,.05,.022,'Fa')
    for i in range(2):
        q.block(0,.115+.02*i,.25+.07*i,.68,.02,.05,'Fa')


# --- The Downtown Bridge --------------------------------------------------------------------------------------------------
# s runs from the promenade of the town towards Újszeged. The near side of the deck is -v.

group('12  •  Belvárosi híd')
HÍDFŐ, HÍDTENGELY, HÍDSZÉL = part(-.4,3.9)[:2], .6283, .86
PILLÉR = (3.7,9.1,13.9,18.1)
_pálya = np.array(bd._walk([(-3.,0.),(0.,.02),(3.7,.34),(8.,.6),(11.,.67),(14.,.61),(18.1,.45),(22.,.27),(27.,.05),(33.,-.28),(40.,-.42)],.25))


def pálya(s):
    """The height of the road on the bridge."""
    return float(np.interp(s,_pálya[:,0],_pálya[:,1]))


def híd(p):
    b = Telek(p,*HÍDFŐ,0.,HÍDTENGELY)
    w, end = HÍDSZÉL, 37.
    n = round((end+.3)/.4)
    st = [-.3+(end+.3)*i/n for i in range(n+1)]
    for s,t in zip(st,st[1:]):
        a, e, z, y = -t, -s, pálya(t), pálya(s)
        def lap(v0, v1, up, m):
            b.face([(a,v0,z+up),(e,v0,y+up),(e,v1,y+up),(a,v1,z+up)],m)
        lap(-.54,.54,0.,'Aszfalt')
        for k in (-1,1):
            lap(*sorted((k*.54,k*w)),.035,'Sétány')
            c = k*.54
            b.face([(a,c,z),(e,c,y),(e,c,y+.035),(a,c,z+.035)][::k],'Mészkő')
            for low,high,o,m in ((-.17,.06,w,'Acél'),(-.2,-.17,w+.03,'Acél')):
                b.face([(a,k*o,z+low),(e,k*o,y+low),(e,k*o,y+high),(a,k*o,z+high)][::-k],m)
            b.face([(a,k*(w-.03),z+.06),(e,k*(w-.03),y+.06),(e,k*w,y+.06),(a,k*w,z+.06)][::-k],'Acél')
            b.face([(a,k*(w+.03),z-.17),(e,k*(w+.03),y-.17),(e,k*w,y-.17),(a,k*w,z-.17)][::-k],'Acél')
        b.face([(a,w,z-.2),(e,w,y-.2),(e,-w,y-.2),(a,-w,z-.2)],'Acél')
    for i in range(44):
        s = .5+.8*i
        b.face([(-s-.4,-.012,pálya(s+.4)+.004),(-s,-.012,pálya(s)+.004),(-s,.012,pálya(s)+.004),(-s-.4,.012,pálya(s+.4)+.004)],'opal')
    # Railings: a post at every spandrel, thin bars between two rails.
    v = w-.05
    for k in (-1,1):
        for i in range(round(end/.42)):
            s, t = .42*i, .42*(i+1)
            z, y = pálya(s), pálya(t)
            b.block(-s,k*v,z+.17,.035,.035,.3,'Acél')
            for h,r in ((.3,.018),(.09,.009)):
                b.tube((-s,k*v,z+h),(-t,k*v,y+h),r,'Acél',n=4)
            if s < 29.:
                for j in range(1,5):
                    e = s+.42*j/5
                    b.vertical(-e,k*v,pálya(e)+.09,pálya(e)+.3,.006,'Acél',n=3)
    # Three flat arches of plate girders, smaller towards Újszeged. Posts carry the deck.
    for s0,s1 in zip(PILLÉR,PILLÉR[1:]):
        lo, hi = s0+.3, s1-.3
        crown = pálya((lo+hi)/2)-.4
        def ív_alja(s):
            t = (s-lo)/(hi-lo)
            return -.8+(crown+.8)*(1-(2*t-1)**2)
        def vastag(s):
            return .15+.12*abs(2*(s-lo)/(hi-lo)-1)
        m = 20
        for c in (-.64,0.,.64):
            for i in range(m):
                s, t = lo+(hi-lo)*i/m, lo+(hi-lo)*(i+1)/m
                a, e, z, y = -t, -s, ív_alja(t), ív_alja(s)
                Z, Y = z+vastag(t), y+vastag(s)
                for k in (-1,1):
                    b.face([(a,c+k*.05,z),(e,c+k*.05,y),(e,c+k*.05,Y),(a,c+k*.05,Z)][::-k],'Acél')
                    # Flanges stand out a little below and above.
                    b.face([(a,c+k*.075,z-.012),(e,c+k*.075,y-.012),(e,c+k*.075,y+.02),(a,c+k*.075,z+.02)][::-k],'Acél')
                b.face([(a,c+.075,z-.012),(e,c+.075,y-.012),(e,c-.075,y-.012),(a,c-.075,z-.012)],'Acél')
                b.face([(a,c-.07,Z),(e,c-.07,Y),(e,c+.07,Y),(a,c+.07,Z)],'Acél')
            for i in range(round((hi-lo)/.42)+1):
                s = lo+.04+(hi-lo-.08)*i/round((hi-lo)/.42)
                z0, z1 = ív_alja(s)+vastag(s)-.02, pálya(s)-.19
                if z1-z0 > .03:
                    b.block(-s,c,(z0+z1)/2,.045,.07,z1-z0,'Acél')
        for i in range(1,8):
            s = lo+(hi-lo)*i/8
            b.block(-s,0,ív_alja(s)+.06,.05,1.3,.07,'Acél')
    # Piers of pale stone with pointed cutwaters.
    for i,s in enumerate(PILLÉR):
        c = Telek(b,-s,0.)
        def plan(k, o):
            return [(-.3*k-o,-.8),(0.,-1.32*k-o),(.3*k+o,-.8),(.3*k+o,.8),(0.,1.32*k+o),(-.3*k-o,.8)]
        def szint(z, k, o=0.):
            return [(u,v,z) for u,v in plan(k,o)]
        rings(c,[szint(-2.3,1.12),szint(-1.32,1.08),szint(-.98,1.04)],'Rézsűkő',False)
        rings(c,[szint(-.98,1.1),szint(-.9,1.1)],'Mészkő')
        rings(c,[szint(-.9,1.),szint(-.66,.98)],'Hídkő',False)
        rings(c,[szint(-.66,1.12),szint(-.58,1.12),szint(-.46,.62)],'Mészkő')
        top = pálya(s)-.17
        c.block(0,0,(top-.62)/2,.42,1.56,top+.62,'Hídkő')
        c.block(0,0,top-.05,.54,1.84,.1,'Mészkő')
        for k in (-1,1):
            # A stone plinth on the deck carries the candelabra.
            c.block(0,k*(HÍDSZÉL+.04),(top+pálya(s)+.36)/2,.34,.24,pálya(s)+.36-top,'Hídkő')
            c.block(0,k*(HÍDSZÉL+.04),pálya(s)+.385,.42,.32,.05,'Mészkő')
    # The abutment, and slim supports under the ramp on the beach.
    c = Telek(b,-.1,0.)
    c.block(0,0,-.32,.7,1.9,.62,'Hídkő')
    for k in (-1,1):
        c.block(0,k*(HÍDSZÉL+.06),.19,.6,.3,.42,'Hídkő')
        c.block(0,k*(HÍDSZÉL+.06),.42,.68,.38,.06,'Mészkő')
    for i in range(7):
        s = 20.7+2.6*i
        if pálya(s) < -.24:
            break
        top = pálya(s)-.2
        b.block(-s,0,top-.07,.2,1.7,.16,'Hídkő')
        for k in (-1,1):
            b.vertical(-s,k*.55,-1.7,top-.13,.12,'Hídkő',.1,n=9)
    return b


p = city_parts()
híd_ = híd(p)
HÍDLÁMPA = [(0.,1),(6.4,0),(11.5,0),(16.,0),(20.7,0),(23.3,0),(25.9,0),(28.5,0),(31.1,0)]+[(s,1) for s in PILLÉR]
for s,plinth in HÍDLÁMPA:
    for k in (-1,1):
        alap = pálya(s)+(.45 if s == 0. else .41 if plinth else .05)
        lámpaoszlop(p,*híd_.local(-s-(.1 if s == 0. else 0.),k*(HÍDSZÉL+(.05 if plinth else -.1)))[:2],alap,.86 if plinth else 1.16,HÍDTENGELY+pi/2)
p.draw('Belvárosi híd',0,0,0)

p = city_parts()
for s,v,way,kind in ((5.2,-.27,0,'kék'),(24.4,.27,1,'piros')):
    x, d, _ = híd_.local(-s,v)
    q = Telek(p,x,d,pálya(s)+.005,HÍDTENGELY+pi*(1-way))
    rise = (pálya(s+.4)-pálya(s-.4))/.8*(-1 if way else 1)
    busz(q,0,0,0.,0.,*(('eef1ee','3f77a8') if kind == 'kék' else ('f2ede0','b23a2e')))
for i,(s,way) in enumerate(((1.9,1),(8.4,0),(9.9,1),(11.6,0),(13.2,1),(15.4,1),(17.2,0),(19.5,1),(21.9,0),(27.6,0),(29.4,1))):
    x, d, _ = híd_.local(-s,.27 if way else -.27)
    autó(p,x,d,pálya(s)+.006,HÍDTENGELY+pi*(1-way),fények[(3*i+1)%len(fények)])
for i,(s,k,way) in enumerate(((3.1,-1,0),(7.4,-1,1),(12.4,1,1),(14.7,-1,0),(18.9,-1,1),(22.6,-1,0))):
    x, d, _ = híd_.local(-s,k*.67)
    kerékpáros(p,x,d,pálya(s)+.037,HÍDTENGELY+pi*(1-way),ruhák[(3*i)%len(ruhák)],.92)
p.draw('Forgalom a hídon',0,0,0)
r = Random(48)
strollers('Gyalogosok • híd',48,[(*híd_.local(-s,k*.68)[:2],pálya(s)+.036,n) for s,k,n in ((1.2,-1,2),(4.6,-1,1),(5.6,1,2),(8.5,-1,2),(10.4,-1,2),(11.2,1,1),(13.1,-1,1),(16.3,-1,3),(17.4,1,2),(20.,-1,2),(24.1,-1,1),(26.4,-1,2))],ruhák,.34)


# --- The town behind the quay ---------------------------------------------------------------------------------------------

group('13  •  Belváros')
foglalt = bd.Plots()


def talajlap(name, m, z, where, box=(-26.,31.,-26.,24.), n=.5):
    """A sheet of small squares wherever where(x, d) says so. It follows the fall of the ground."""
    xs, ds = np.arange(box[0],box[1]+n/2,n), np.arange(box[2],box[3]+n/2,n)
    index, vs, fs = {}, [], []
    def corner(i, j):
        if (i,j) not in index:
            index[i,j] = len(vs)
            vs.append(xyz(xs[i],ds[j],z+talaj(ds[j])))
        return index[i,j]
    x, d = np.meshgrid((xs[1:]+xs[:-1])/2,(ds[1:]+ds[:-1])/2,indexing='ij')
    for i,j in zip(*np.nonzero(where(x,d))):
        fs.append(tuple(corner(*q) for q in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))))
    return mesh(name,vs,fs,m,True)


def lap(name, points, z, m):
    """A flat sheet through (x, d) points, anticlockwise seen from above."""
    return mesh(name,[xyz(x,d,z) for x,d in points],[tuple(range(len(points)))],m)


talajlap('Road bed','Kövezet',-.012,lambda x,d: (jobb.od(x,d) > 8.7) & (d < 19.))
utcák = [Vonal(q) for q in (((3.3,-13.9),(2.95,-9.),(2.9,-4.),(3.15,.8),(4.2,4.4),(5.6,8.6),(7.4,13.5),(9.,18.6)),
                            ((2.9,-4.3),(4.6,-4.2),(8.,-5.45),(11.5,-6.2),(16.,-7.),(20.6,-8.),(29.,-10.4)),
                            ((12.,-6.2),(12.4,-1.),(12.8,3.4),(14.6,11.3),(16.,18.6)),
                            ((4.2,4.6),(8.5,4.3),(12.9,3.4),(17.,2.4),(21.6,1.),(30.,-.9)),
                            ((20.2,-7.8),(20.9,-3.),(21.6,1.1),(22.7,9.5),(24.,18.6)))]
for i,út in enumerate(utcák):
    sáv('Road bed',út,.25 if i in (1,2,3,4) else 0.,float(út.s[-1]),[(.6,.004*i+.004),(-.6,.004*i+.004)][::-1],'Aszfalt',.5)


def oszlop(q, u, v, z0, z1, r, m='Mészkő'):
    """A column on a round base. Its capital flares below a square slab."""
    h = z1-z0
    lathe(q,u,v,[(z0,1.35*r),(z0+.04*h,1.35*r),(z0+.06*h,1.05*r),(z0+.5*h,.98*r),(z0+.84*h,.84*r),(z0+.86*h,.98*r),(z0+.96*h,1.35*r)],m,12)
    q.block(u,v,z1-.02*h,2.9*r,2.9*r,.04*h,m)


def kémény(q, u, v, z0, z1, m='Klinker'):
    q.block(u,v,(z0+z1)/2,.15,.2,z1-z0,m)
    q.block(u,v,z1+.015,.2,.25,.05,'Lábazat')
    for e in (-.05,.05):
        q.vertical(u,v+e,z1+.03,z1+.11,.03,'Cserép régi',.026,n=6)


def múzeum(p):
    """The Móra Ferenc Museum: a pale front, columns before the middle of it, a broad stair down to the quay."""
    q = Telek(p,6.75,-7.75,0.,-.55)
    w, l, h = 2.2, 1.5, 2.05
    fal, kő = 'Vakolat krém', 'Mészkő'
    hasáb(q,-w-.06,w+.06,-l-.06,l+.06,-.04,.4,'Lábazat')
    hasáb(q,-w,w,-l,l,.38,h,fal)
    for z,t,o in ((.4,.05,.09),(1.72,.045,.04),(h-.02,.12,.12)):
        párkány(q,-w,w,-l,l,z,t,o,kő)
    hasáb(q,-w+.02,w-.02,-l+.02,l-.02,h+.1,h+.24,fal)
    nyereg(q,-w+.16,w-.16,-l+.16,l-.16,h+.2,.42,1.15,1.15,m='Bádog',cap='Bádog',o=.0)
    hasáb(q,-.95,.95,-.62,.62,h+.3,h+.72,fal)
    párkány(q,-.95,.95,-.62,.62,h+.7,.05,.06,kő)
    nyereg(q,-.95,.95,-.62,.62,h+.75,.26,.55,.55,m='cool',cap='Bádog',o=.02)
    # Tall round-headed windows between pilasters, small ones in the plinth.
    f = Telek(q,0.,-l,0.)
    g = Telek(q,w,0.,0.,pi/2)
    for s in (-1,1):
        for u in (1.36,1.86):
            íves(f,s*u,0.,.66,.26,.92,trim=kő,glass='cool',bars=True)
            f.face([(s*u+a,-.068,.1+b) for a,b in ((-.1,0.),(.1,0.),(.1,.18),(-.1,.18))],'reveal')
        for u in (1.13,1.61,2.12):
            f.block(s*u,-.02,1.1,.1,.06,1.34,kő)
    for i in range(5):
        u = .56*(i-2)
        íves(g,u,0.,.66,.26,.92,trim=kő,glass='cool' if i%2 else 'curtain',bars=True)
        g.face([(u+a,-.068,.1+b) for a,b in ((-.1,0.),(.1,0.),(.1,.18),(-.1,.18))],'reveal')
        g.block(u-.28,-.02,1.1,.1,.06,1.34,kő)
    g.block(1.42,-.02,1.1,.1,.06,1.34,kő)
    # The portico.
    hasáb(q,-1.16,1.16,-l-.62,-l,-.04,.44,kő)
    f.face([(-1.05,-.012,.46),(1.05,-.012,.46),(1.05,-.012,1.76),(-1.05,-.012,1.76)],'Vakolat vaj')
    for u in (-.5,0.,.5):
        íves(f,u,-.014,.45,.3,1.08,trim=kő,glass='timber')
    for u in (-1.02,-.76,-.25,.25,.76,1.02):
        oszlop(q,u,-l-.5,.44,1.76,.066)
    hasáb(q,-1.16,1.16,-l-.62,-l,1.76,2.02,kő)
    hasáb(q,-1.25,1.25,-l-.71,-l,2.02,2.1,kő)
    hasáb(q,-1.08,1.08,-l-.56,-l+.24,2.1,2.4,fal)
    hasáb(q,-1.13,1.13,-l-.61,-l+.28,2.4,2.45,kő)
    hasáb(q,-.6,.6,-l-.5,-l+.18,2.45,2.62,fal)
    hasáb(q,-.65,.65,-l-.55,-l+.22,2.62,2.67,kő)
    for u,k in ((-.92,.9),(.92,.9),(0.,1.35)):
        z = 2.67 if u == 0. else 2.45
        lathe(q,u,-l-.2,[(z,.09*k),(z+.05*k,.09*k),(z+.09*k,.035*k),(z+.16*k,.08*k),(z+.25*k,.095*k),(z+.29*k,.05*k),(z+.35*k,.012)],kő,9)
    for i in range(7):
        z = .44*(1-(i+1)/7.6)
        hasáb(q,-1.02,1.02,-l-.62-.13*(i+1),-l-.62-.13*i,-.04,z,kő)
    for s in (-1,1):
        q.block(s*1.12,-l-1.02,.2,.2,.84,.48,kő)
        lámpaoszlop(q,s*1.12,-l-1.3,.44,.62,0.,1)
    for u,v in ((-1.5,.8),(1.55,.75)):
        kémény(q,u,v,h+.2,h+.86,'Vakolat vaj')
    foglalt.reserve(6.75,-7.75,4.8,3.6,-.55,fixed=True)


def színház(p):
    """The theatre: a rounded front in two storeys, the house behind it and the tower over its stage."""
    q = Telek(p,15.2,-13.2,0.,-.2)
    fal, kő, tető = 'Vakolat vaj', 'Vakolat fehér', 'Bádog'
    # The curved front.
    c, R = -1.3, 1.55
    lathe(q,0,c,[(-.05,R+.06),(.14,R+.06),(.16,R),(2.02,R)],fal,20,pi/20)
    for z,o in ((.92,.07),(1.94,.12)):
        lathe(q,0,c,[(z,R),(z+.02,R+o),(z+.09,R+o),(z+.1,R)],kő,20,pi/20,caps=False)
    lathe(q,0,c,[(2.04,R+.04),(2.18,R+.04),(2.2,R-.1)],kő,20,pi/20,caps=False)
    lathe(q,0,c,[(2.12,R-.04),(2.3,R-.22),(2.62,.72),(2.72,.3),(2.76,.08)],tető,20,pi/20)
    lathe(q,0,c,[(2.72,.1),(2.8,.14),(2.9,.1),(3.05,.012)],'Arany',9)
    for i in range(-4,5):
        f = Telek(q,0,c,0,pi*i/10)
        r = R*cos(pi/20)
        íves(f,0,-r,.12,.26,.68,trim=kő,glass='honey' if i%2 else 'cool',b=.035)
        íves(f,0,-r,1.1,.24,.68,trim=kő,glass='cool' if i%2 else 'honey',b=.035,bars=True)
        g = Telek(q,0,c,0,pi*(i+.5)/10)
        for z0,z1 in ((.16,.92),(1.04,1.94)):
            g.block(0,-R-.01,(z0+z1)/2,.075,.07,z1-z0,kő)
    # The house, two stair towers and the stage.
    hasáb(q,-1.95,1.95,-1.1,1.6,-.05,2.05,fal)
    párkány(q,-1.95,1.95,-1.1,1.6,1.98,.1,.1,kő)
    nyereg(q,-1.95,1.95,-1.1,1.6,2.1,.72,1.,1.,m=tető,cap=tető,o=.02)
    hasáb(q,-1.35,1.35,1.4,3.5,0.,3.05,fal)
    párkány(q,-1.35,1.35,1.4,3.5,2.98,.1,.09,kő)
    nyereg(q,-1.35,1.35,1.4,3.5,3.1,.7,.62,.62,m=tető,cap=tető,o=.02)
    for s in (-1,1):
        hasáb(q,*sorted((s*1.5,s*2.2)),-1.5,-.75,-.05,2.3,fal)
        párkány(q,*sorted((s*1.5,s*2.2)),-1.5,-.75,2.24,.08,.08,kő)
        lathe(q,s*1.85,-1.12,[(2.32,.36),(2.44,.4),(2.6,.34),(2.76,.16),(2.86,.09),(2.95,.1),(3.12,.012)],tető,12)
        f = Telek(q,s*1.85,-1.5,0.)
        íves(f,0,0.,.2,.26,.6,trim=kő,glass='cool')
        íves(f,0,0.,1.1,.26,.74,trim=kő,glass='honey')
        g = Telek(q,s*1.95,.3,0.,s*pi/2)
        for i in range(3):
            for z in (.2,1.1):
                íves(g,.62*(i-1),0.,z,.24,.62,trim=kő,glass='cool' if i%2 else 'curtain',b=.035)
        g = Telek(q,s*1.35,2.5,0.,s*pi/2)
        for i in range(3):
            g.face([(.5*(i-1)+a,-.012,2.3+b) for a,b in ív(.2,.4,6)],'reveal')
    foglalt.reserve(15.2,-12.6,4.8,6.6,-.2,fixed=True)


def vár(p):
    """What is left of the castle: a low wing on a wall of old brick."""
    q = Telek(p,10.7,-13.9,0.,-.42)
    hasáb(q,-1.5,1.5,-.62,.62,-.05,.36,'Klinker')
    hasáb(q,-1.42,1.42,-.55,.55,.34,.98,'Vakolat sárga')
    párkány(q,-1.42,1.42,-.55,.55,.94,.07,.07,'Vakolat fehér')
    nyereg(q,-1.42,1.42,-.55,.55,1.,.52,.5,.5,m='Bádog',cap='Bádog',o=.06)
    f = Telek(q,0.,-.55,0.)
    for i in range(6):
        u = .44*(i-2.5)
        íves(f,u,0.,.46,.2,.38,trim='Vakolat fehér',glass='cool' if i%2 else 'honey',b=.03,out=.03)
    g = Telek(q,1.42,0.,0.,pi/2)
    for u in (-.25,.25):
        íves(g,u,0.,.46,.2,.38,trim='Vakolat fehér',glass='cool',b=.03,out=.03)
    hasáb(q,-1.9,2.6,-1.02,-.86,-.05,.26,'Klinker')
    foglalt.reserve(10.7,-14.,3.6,2.2,-.42,fixed=True)


p = city_parts()
múzeum(p)
p.draw('Múzeum',0,0,0)
p = city_parts()
színház(p)
vár(p)
p.draw('Színház és vár',0,0,0)


def ház(p, x, d, w, l, h, floors, wall, roof, a=0., style='hip', rise=.6, *, shop=False, attic=0, stacks=1, rich=True, corner=False):
    """A plastered town house, w x l on plan and h to the eaves. Only walls in sight have windows."""
    q = Telek(p,x,d,0.,a)
    s, m, n = h/floors, w/2, l/2
    trim = 'Vakolat fehér' if wall != 'Vakolat fehér' else 'Vakolat vaj'
    hasáb(q,-m,m,-n,n,-.03,h,wall)
    hasáb(q,-m-.02,m+.02,-n-.02,n+.02,-.03,.11,'Lábazat')
    for side in range(4):
        f, span = Telek(q,*((0.,-n),(m,0.),(0.,n),(-m,0.))[side],0.,side*pi/2), l if side%2 else w
        if not f.seen():
            continue
        bays = max(2,round(span/.46))
        t, gate = span/bays, int(abs(5*x+3*d))%bays if side == 0 else -1
        for j in range(floors):
            for i in range(bays):
                u = (i+.5)*t-span/2
                if j == 0 and i == gate:             # the gateway to the yard
                    íves(f,u,0.,.02,min(.32,.72*t),.8*s,trim,kocka.choice(('timber','timber','5f4a3c')),.035,.03,6)
                elif shop and j == 0 and side == 0:
                    f.face([(u+e*.4*t,-.026,b) for e,b in ((-1,.12),(1,.12),(1,.7*s),(-1,.7*s))],kocka.choice(('honey','amber','cool','honey','smoke')))
                    f.block(u,-.05,.76*s,.84*t,.1,.05,kocka.choice(('b8433a','3f7a72','d9a43a','5b6f8f','efe6d2')))
                elif rich and side == 0 and j == 1 and floors > 1 and wall in ('Vakolat sárga','Vakolat vaj','Vakolat rózsa'):
                    íves(f,u,0.,(j+.22)*s,min(.21,.46*t),.6*s,trim,kocka.choice(szobák),.03,.03,6)
                else:
                    ablak(f,u,0.,(j+.26)*s,min(.2,.44*t),.52*s,trim,rich=rich and side == 0)
        if floors > 1:
            f.block(0,-.01,s*.99,span+.03,.05,.05,trim)
        if rich and side == 0:
            for k in (-1,1):
                f.block(k*(span/2-.05),-.012,h/2+.03,.09,.045,h-.14,trim)
    q.block(0,0,h-.02,w+.15,l+.15,.09,trim)
    if style == 'manzárd':
        r0, r1 = .7*rise, min(m,n)-.1
        rows = ((h+.02,-.06),(h+.02+r0,.16),(h+.02+rise,r1))
        for (z0,i0),(z1,i1) in zip(rows,rows[1:]):
            lo, hi = ([(-m+i,-n+i,z),(m-i,-n+i,z),(m-i,n-i,z),(-m+i,n-i,z)] for z,i in ((z0,i0),(z1,i1)))
            for k in range(4):
                q.face([lo[k],lo[(k+1)%4],hi[(k+1)%4],hi[k]],roof if z0 == rows[0][0] else 'Bádog')
        i = r1
        q.face([(-m+i,-n+i,h+.02+rise),(m-i,-n+i,h+.02+rise),(m-i,n-i,h+.02+rise),(-m+i,n-i,h+.02+rise)],'Bádog')
    else:
        e = 0. if style == 'gable' else min(m-.06,.85*n)
        nyereg(q,-m,m,-n,n,h+.02,rise,e,e,roof,wall)
    for i in range(attic):
        u = ((i+.5)/attic-.5)*(w-.4)
        v, z, deep, tall = (-n+.05,h+.1*rise,.4,.44*rise) if style == 'manzárd' else (-.7*n,h+.26*rise,.6*n,.2)
        q.block(u,v+deep/2,z+tall/2,.24,deep,tall,trim)
        q.face([(u-.07,v-.012,z+.16*tall),(u+.07,v-.012,z+.16*tall),(u+.07,v-.012,z+.84*tall),(u-.07,v-.012,z+.84*tall)],kocka.choice(szobák))
        for k in (-1,1):
            q.face([(u+k*.16,v-.05,z+tall-.03),(u,v-.05,z+tall+.12),(u,v+deep,z+tall+.12),(u+k*.16,v+deep,z+tall-.03)][::k],roof)
        q.face([(u-.12,v-.004,z+tall),(u+.12,v-.004,z+tall),(u,v-.004,z+tall+.1)],trim)
    for i in range(stacks):
        kémény(q,(.3 if i else -.27)*w*kocka.uniform(.7,1.2),kocka.uniform(.05,.3)*l,h+.35*rise,h+rise+kocka.uniform(.1,.2),kocka.choice(('Klinker','Klinker','Vakolat vaj')))
    if corner:
        # A round corner tower with a little dome, as the builders of 1900 liked it.
        u, v = corner*(m-.16), -n+.16
        lathe(q,u,v,[(.9*s,.2),(1.1*s,.36),(h+.34,.36)],wall,12)
        lathe(q,u,v,[(h+.3,.42),(h+.4,.42)],trim,12)
        lathe(q,u,v,[(h+.4,.38),(h+.56,.42),(h+.74,.36),(h+.9,.18),(h+1.,.08),(h+1.1,.09),(h+1.3,.012)],'Rézpatina',12)
        for j in range(1,floors):
            for k in range(-1,3):
                g = Telek(q,u,v,0.,k*pi/4)
                g.face([(b,-.362,(j+.26)*s+c) for b,c in ((-.07,0.),(.07,0.),(.07,.52*s),(-.07,.52*s))],kocka.choice(szobák))


def házsor(p, A, B, *, w=(1.8,3.), l=(1.6,2.1), h=(1.15,2.05), inset=(0.,0.), shop=0., gaps=.05, styles=('hip','gable','gable','manzárd','hip','gable'), rich=True):
    """Houses side by side from A to B. The street is on the right hand."""
    t, at = atan2(B[1]-A[1],B[0]-A[0]), inset[0]
    long, last, first = hypot(B[0]-A[0],B[1]-A[1])-inset[1], None, True
    while at < long-.9:
        wide = kocka.uniform(*w)
        if long-at-wide < 1.2:
            wide = long-at
        deep = kocka.uniform(*l)
        u, v = at+wide/2, deep/2
        x, d = A[0]+u*cos(t)-v*sin(t), A[1]+u*sin(t)+v*cos(t)
        end = long-at-wide < .5
        at += wide+(kocka.uniform(.4,.9) if kocka.random() < gaps else .02)
        if not foglalt.fits(x,d,wide-.12,deep-.12,t):
            continue
        foglalt.reserve(x,d,wide,deep,t,fixed=True)
        style, tall = kocka.choice(styles), kocka.uniform(*h)
        wall = kocka.choice([m for m in falak if m != last])
        last, c = wall, 0
        if rich and wide > 2. and tall > 1.4 and (first or end) and kocka.random() < .4:
            c, style = (-1 if first else 1), 'manzárd'
        first = False
        ház(p,x,d,wide,deep,tall,max(2,round(tall/.52)),wall,kocka.choice(tetők) if style != 'manzárd' else kocka.choice(('Pala','Cserép régi','Pala','Cserép barna')),t,style,
            deep*kocka.uniform(.28,.4)*(1.15 if style == 'manzárd' else 1.),shop=kocka.random() < shop,
            attic=kocka.choice((0,1,2,2)) if style != 'manzárd' else max(1,round(wide/.7)),stacks=kocka.choice((1,1,2)),rich=rich,corner=c)


udvarok = []                                # the yards, for their trees


def tömb(name, corners, seed, rows=(1,1,1,1), rich=True, **kind):
    """A block of houses round its yard. Corners run anticlockwise from the near left one."""
    global kocka
    keep, kocka = kocka, Random(seed)
    x, d = sum(q[0] for q in corners)/4, sum(q[1] for q in corners)/4
    lap('Continuous park',[(x+(a-x)*.62,d+(b-d)*.6) for a,b in corners],.03,'Gyep')
    p, (a,b,c,e) = city_parts(), corners
    for (m,n),inset,built,fine in zip(((a,b),(c,e),(b,c),(e,a)),((0.,0.),(0.,0.),(2.1,2.1),(2.1,2.1)),(rows[0],rows[2],rows[1],rows[3]),(rich,False,False,rich)):
        if built:
            házsor(p,m,n,inset=inset,rich=fine,**kind)
    p.draw(name,0,0,0)
    udvarok.append(corners)
    kocka = keep


for i,(corners,seed,shop) in enumerate(((((4.7,-2.75),(11.3,-4.55),(11.7,2.55),(5.2,3.5)),11,.6),
                                        (((13.,-5.3),(19.4,-6.5),(20.5,.2),(13.5,2.1)),14,.4),
                                        (((6.1,5.35),(12.2,4.5),(14.,11.2),(8.5,13.)),23,.5),
                                        (((13.9,4.1),(20.8,2.3),(21.8,9.2),(15.4,11.)),17,.3),
                                        (((21.4,-7.1),(28.4,-9.2),(29.,-2.),(22.2,-.1)),31,.3),
                                        (((22.7,1.9),(30.,.2),(31.,7.2),(23.7,8.9)),19,.2),
                                        (((19.9,-17.9),(28.6,-19.6),(29.4,-12.),(20.6,-9.4)),29,.4))):
    tömb(f'Belváros {i+1}',corners,seed,shop=shop,rich=i < 3 or i == 6)


# --- Dóm tér and the university ---------------------------------------------------------------------------------------------

group('14  •  Dóm tér')


def szárny(p, x, d, turn, w, l, h=1.85, rise=.72, arches=(0,1,2,3), ends=(1.,1.)):
    """A wing of dark brick with round arches of pale stone, w wide along its bearing and l deep."""
    q = Telek(p,x,d,talaj(d+.4*l),turn)
    m, n = w/2, l/2
    hasáb(q,-m,m,-n,n,-.03,h,'Klinker')
    hasáb(q,-m-.02,m+.02,-n-.02,n+.02,-.7,.1,'Lábazat')
    for side in arches:
        f, span = Telek(q,*((0.,-n),(m,0.),(0.,n),(-m,0.))[side],0.,side*pi/2), l if side%2 else w
        if not f.seen(.015):
            continue
        bays = max(2,round(span/.52))
        t = span/bays
        for i in range(bays):
            u = (i+.5)*t-span/2
            íves(f,u,0.,.1,.66*t,.72,glass='reveal' if i%3 else 'honey',b=.04,n=6)
            for s in (-1,1):
                ablak(f,u+s*.2*t,0.,1.06,.2*t,.34,'Mészkő',rich=False,k=.02)
            f.face([(u-.4*t,-.01,1.52),(u+.4*t,-.01,1.52),(u+.4*t,-.01,1.62),(u-.4*t,-.01,1.62)],'Mészkő')
        f.block(0,-.01,.94,span+.03,.05,.05,'Mészkő')
    párkány(q,-m,m,-n,n,h-.05,.08,.07)
    long, wide = (m,n) if w >= l else (n,m)
    r = Telek(q,0.,0.,0.,0. if w >= l else pi/2)
    nyereg(r,-long,long,-wide,wide,h+.02,rise,*(min(long-.06,.9*wide)*e for e in ends),m='Cserép régi',wall='Klinker')
    for u in (-.5,.45):
        kémény(r,u*long,.1,h+.3*rise,h+rise+.2)
    foglalt.reserve(x,d,w,l,turn,fixed=True)


p = city_parts()
templom = Telek(city_parts(),*DÓM,0.,DT)
for u,v,w,l in ((5.35,10.6,1.5,12.4),(.5,17.8,11.2,1.6)):
    szárny(p,*templom.point(u,v)[:2],DT,w,l)
for s0,s1,o,w in ((14.6,19.4,10.4,1.6),(19.9,27.6,10.5,1.7)):
    # The faculties along the river stand downstream of the church.
    s = jobb.hol(-15.9)-(s0+s1)/2+14.6
    x, d, a = jobb.at(s,o)
    szárny(p,x,d,a+pi/2,w,s1-s0,2.1)
p.draw('Dóm tér',0,0,0)


# --- Secondary landmarks --------------------------------------------------------------------------------------------------

group('15  •  Templomok és tornyok')


def zsinagóga(p):
    """The New Synagogue: a cream house under gables on all four sides, corner turrets, a high drum and a great ribbed dome."""
    q = Telek(p)
    fal, kő, K = 'Vakolat krém', 'Mészkő', 'Kupolapala'
    hasáb(q,-2.1,2.1,-2.1,2.1,-.4,1.85,fal)
    párkány(q,-2.1,2.1,-2.1,2.1,1.8,.08,.07,kő)
    for u in (-1,1):
        for v in (-1,1):
            a, b = u*1.95, v*1.95
            lathe(q,a,b,[(-.3,.36),(2.35,.36)],fal,8,pi/8)
            lathe(q,a,b,[(2.33,.42),(2.42,.42)],kő,8,pi/8)
            lathe(q,a,b,[(2.42,.38),(2.6,.4),(2.8,.3),(2.98,.11),(3.06,.05),(3.3,.01)],K,8,pi/8)
    for side in range(4):
        f = Telek(q,0.,0.,0.,side*pi/2)
        hasáb(f,-1.15,1.15,-2.4,-1.,0.,2.35,fal)
        f.face([(-1.15,-2.4,2.35),(1.15,-2.4,2.35),(0.,-2.4,3.35)],fal)
        for s in (-1,1):
            f.face([(s*1.27,-2.5,2.26),(0.,-2.5,3.42),(0.,-.8,3.42),(s*1.27,-.8,2.26)][::-s],K)
            f.face([(s*1.27,-2.5,2.16),(s*1.27,-2.5,2.27),(0.,-2.5,3.42),(0.,-2.5,3.28)][::s],kő)
        rózsa(f,0.,-2.4,1.95,.46,10)
        for u in (-.62,0.,.62):
            íves(f,u,-2.4,.12,.34,.98,trim=kő)
        for s in (-1,1):
            íves(f,s*1.55,-2.1,.35,.28,1.1,trim=kő)
    # Two tiers carry the dome. Little gables stand round the foot of the drum.
    lathe(q,0,0,[(2.2,1.66),(3.35,1.66)],fal,16,pi/16)
    lathe(q,0,0,[(3.33,1.76),(3.42,1.76)],kő,16,pi/16)
    lathe(q,0,0,[(3.42,1.42),(4.18,1.42)],fal,16,pi/16)
    lathe(q,0,0,[(4.16,1.5),(4.25,1.52)],kő,16,pi/16)
    for i in range(16):
        f = Telek(q,0.,0.,0.,tau*i/16)
        r = 1.42*cos(pi/16)
        íves(f,0.,-r,3.5,.24,.56,trim=kő,b=.03,out=.03,n=6)
        if i%2 == 0:
            f.block(0,-1.66,3.02,.5,.2,.75,fal)
            f.face([(-.32,-1.8,3.38),(.32,-1.8,3.38),(0.,-1.8,3.78)],kő)
            for s in (-1,1):
                f.face([(s*.34,-1.82,3.37),(0.,-1.82,3.8),(0.,-1.3,3.8),(s*.34,-1.3,3.37)][::-s],K)
            f.face([(a,-1.768,2.8+b) for a,b in ív(.24,.5,6)],'Dómablak')
    profil = [(4.25,1.5),(4.42,1.55),(4.7,1.52),(5.05,1.37),(5.4,1.08),(5.68,.72),(5.88,.36)]
    lathe(q,0,0,profil,K,24)
    for i in range(12):
        a = tau*i/12
        for (z0,r0),(z1,r1) in zip(profil,profil[1:]):
            q.tube((r0*cos(a),r0*sin(a),z0),(r1*cos(a),r1*sin(a),z1),.035,kő,n=4)
    lathe(q,0,0,[(5.84,.42),(5.92,.42),(5.93,.3),(6.3,.3),(6.31,.38),(6.36,.38),(6.52,.28),(6.68,.08),(6.95,.012)],kő,12)
    for i in range(6):
        f = Telek(q,0.,0.,0.,tau*i/6)
        f.face([(a,-.31,5.98+b) for a,b in ív(.12,.27,6)],'reveal')


def szerb(p):
    """The little Serbian church beside the Votive Church, in ochre, its choir towards the river."""
    q = Telek(p)
    fal, kő = 'Vakolat sárga', 'Vakolat fehér'
    hasáb(q,-.62,.62,-1.1,1.1,-.03,1.35,fal)
    lathe(q,0.,-1.1,[(-.03,.5),(1.2,.5)],fal,12)
    lathe(q,0.,-1.1,[(1.18,.56),(1.24,.56),(1.62,.05)],'Cserép régi',12)
    párkány(q,-.62,.62,-1.1,1.1,1.3,.07,.06,kő)
    nyereg(Telek(q,0.,0.,0.,pi/2),-1.1,1.1,-.62,.62,1.37,.68,.4,0.,m='Cserép régi',wall=fal)
    g = Telek(q,.62,0.,0.,pi/2)
    for i in range(3):
        íves(g,.62*(i-1),0.,.45,.2,.6,trim=kő,b=.03,out=.03)
    for u in (-.93,-.31,.31,.93):
        g.block(u,-.012,.7,.09,.05,1.2,kő)
    for k in (-1,0,1):
        f = Telek(q,0.,-1.1,0.,k*pi/6*1.6)
        íves(f,0.,-.485,.45,.16,.46,trim=kő,b=.03,out=.03,n=6)
    hasáb(q,-.42,.42,1.,1.84,-.03,2.5,fal)
    for z in (1.42,2.45):
        párkány(q,-.42,.42,1.,1.84,z,.07,.06,kő)
    for side in (0,1,3):
        f = Telek(q,0.,1.42,0.,side*pi/2)
        íves(f,0.,-.42,1.72,.22,.54,trim=kő,glass='reveal',b=.03,out=.03)
    lathe(q,0.,1.42,[(2.5,.5),(2.62,.5),(2.78,.36),(2.9,.34),(3.04,.4),(3.2,.34),(3.36,.16),(3.5,.07),(3.66,.05)],'Rézpatina',12)
    kereszt(q,0.,1.42,3.62,.3)


def városháza(p):
    """The town hall with its slender yellow tower and a roof of coloured tiles."""
    q = Telek(p)
    fal, kő = 'Vakolat sárga', 'Vakolat fehér'
    hasáb(q,-2.6,2.6,-.9,.9,-.4,2.,fal)
    párkány(q,-2.6,2.6,-.9,.9,1.94,.1,.1,kő)
    nyereg(q,-2.6,2.6,-.9,.9,2.05,1.,.75,.75,m='Cserép barna')
    f = Telek(q,0.,-.9,0.)
    for i in range(10):
        u = .5*(i-4.5)
        if abs(u) > .5:
            for z,h in ((.15,.5),(.85,.6),(1.55,.3)):
                ablak(f,u,0.,z,.22,h,kő,rich=False)
    hasáb(q,-.62,.62,-1.1,.3,-.4,2.5,fal)
    párkány(q,-.62,.62,-1.1,.3,2.45,.1,.09,kő)
    hasáb(q,-.46,.46,-.9,.02,2.5,4.3,fal)
    for z in (3.3,4.25):
        párkány(q,-.46,.46,-.9,.02,z,.08,.08,kő)
    t = Telek(q,0.,-.44,0.)
    for side in (0,1,3):
        g = Telek(t,0.,0.,0.,side*pi/2)
        íves(g,0.,-.46,2.66,.24,.5,trim=kő,glass='reveal',b=.03,out=.03)
        óra(g,-.47,3.72,.24)
    lathe(t,0.,0.,[(4.33,.5),(4.46,.5),(4.7,.3),(4.76,.24),(5.12,.24),(5.14,.32),(5.2,.32),(5.34,.26),(5.5,.1),(5.7,.05),(6.05,.01)],'Rézpatina',8,pi/8)


p = city_parts()
szerb(Telek(p,3.15,6.35,0.,DT))
p.draw('Szerb templom',0,0,0)
foglalt.reserve(3.15,6.5,1.7,3.8,DT,fixed=True)

p = city_parts()
zsinagóga(p)
x, d = city.spot(7.35,.505)
city.put(p,x,d,.42,name='Új zsinagóga',scale=.86,flood=.5)
p = city_parts()
városháza(p)
x, d = city.spot(12.6,.497)
city.put(p,x,d,-.12,name='Városháza',scale=.86,flood=.4)
x, d = city.spot(-8.2,.468)
city.put(bd.church(5.2,1,wall='e9d9b4',roof='8d4a39',head='helm'),x,d,.5,name='Alsóvárosi templom',flood=.4)
x, d = city.spot(2.9,.473)
city.put(bd.church(4.6,1,wall='e6c98f',roof='94503d',head='spire'),x,d,-.3,name='Plébániatemplom',flood=.3)
x, d = city.spot(16.8,.468)
city.put(bd.church(5.,2,wall='efe3c8',roof='8d4a39',head='helm'),x,d,.2,name='Rókusi templom',flood=.3)


# --- The town beyond ------------------------------------------------------------------------------------------------------

def szabad(x, d):
    """Where the kit may build: inland of the quay and behind the houses drawn by hand."""
    o = jobb.od(x,d)
    if o < 9.6*city.size(d) or (d < 19. and x > -8.8):
        return False
    return foglalt.fits(x,d,.7,.7)


sors = Random(1879)


def milyen(x, d):
    """Close blocks in the centre, houses with gardens by the river, slabs of flats to the north-west."""
    u = x*lens.scale(d,city.base(d))
    if d > 47. and u > 9.5 and sors.random() < .55:
        return 'estate'
    if d > 52. or (u < -6. and d > 34.):
        return sors.choice(('villas','villas','old','park'))
    return sors.choice(('quarter','old','quarter','old','quarter','villas','park' if d > 26. else 'quarter'))


# Flood-plain woods close the river where it turns away.
r = Random(66)
for i in range(150):
    d = r.uniform(57.,76.) if i%3 else r.uniform(40.,60.)
    x = r.uniform(-46.,-14.)
    if (d > 67. or bal.od(x,d) < -1. or jobb.od(x,d) > 6.) and foglalt.fits(x,d,.6,.6):
        city.tree(x,d,r.uniform(.42,.78)*city.size(d)*1.5)
for i in range(74):
    city.tree(-36.+.33*i,r.uniform(66.8,70.5),r.uniform(.3,.52))
city.fill(milyen,walls=('f0dcb8','f3d28e','efe6d6','e8c49a','f0dfae','d9c7a8','c9cfae'),roofs=('b0583e','9c4a36','c06a48','8a5443','a8654c','7c4d40'),
          roof=('gable','hip','gable','hip'),parks=.08,squares=.04,lamps=4,where=szabad,leafy=.85)


# --- The Bertalan Bridge and the river's end ------------------------------------------------------------------------------

p = city_parts()
(x0,d0), (x1,d1) = jobb.at(jobb.hol(-18.1),2.)[:2], bal.at(bal.hol(-25.9),-2.)[:2]
hídszög = atan2(d1-d0,x1-x0)
q = Telek(p,x0,d0,0.,hídszög)
hossz = hypot(x1-x0,d1-d0)
z = talaj((d0+d1)/2)
for a,b,h,m in ((0.,1.,.0,'Mészkő'),(0.,1.,-.16,'Hídkő')):
    q.block((a+b)/2*hossz,0.,z+.12+h,(b-a)*hossz+3.,1.05 if h == 0. else .8,.07 if h == 0. else .26,m)
for i in range(1,4):
    q.block(hossz*i/4,0.,z-.75,.26,.7,1.5,'Hídkő')
for k in (-1,1):
    q.block(hossz/2,k*.5,z+.26,hossz+3.,.02,.03,'Acél')
for i in range(9):
    q.vertical(hossz*(i+.5)/9,.46,z+.14,z+.95,.018,'Vas',.012,5)
    q.block(hossz*(i+.5)/9,.4,z+.95,.05,.14,.03,'Lámpás')
for i,m in enumerate(('e8e4dc','b8322b','31475f','d9a43a')):
    q.block(hossz*(.16+.2*i),(-.2,.2)[i%2],z+.24,.36,.18,.12,m)
p.draw('Bertalan híd',0,0,0)


# --- The Great Plain ------------------------------------------------------------------------------------------------------

group('16  •  Alföld')
alföld = bd.plain('Alföld',11,near=76.,far=176.,level=city.base(76.)-.05,top=.421,turn=.2,haze=(.24,.64),
                  crops=('b9b46a','9aa860','c9bd7c','8aa05a','d2c48c','a4ae68'))


# The plain goes on below the edge of the town, for the tabs that look over it, and behind the end of the river.
q = city_parts()
szintek = [(82.,alföld.ground(0.,82.)-.06),(76.,city.base(76.)-.14),(70.,city.base(70.)-.14),(66.2,city.base(66.2)-.5),(62.,city.base(62.)-1.6),(54.,city.base(54.)-3.4)]
for (d1,z1),(d0,z0) in zip(szintek,szintek[1:]):
    for i in range(20):
        a, b = -80.+8.*i, -72.+8.*i
        q.face([(a,d0,z0),(b,d0,z0),(b,d1,z1),(a,d1,z1)],('8b965c','939a62')[i%2])
bd.put(q,'Ártér',0.,0.,0.,0.,haze=city.air(70.),paint=True)


def gémeskút(q, u, v, k=1.):
    """A draw well: a forked post, the long sweep and the bucket pole."""
    q.vertical(u,v,0.,1.15*k,.05*k,'Fa',.035*k,5)
    q.tube((u-.95*k,v,.55*k),(u+.95*k,v,1.72*k),.035*k,'Fa',.022*k,5)
    q.vertical(u+.92*k,v,.3*k,1.68*k,.014*k,'Fa',n=4)
    q.block(u+.92*k,v,.2*k,.42*k,.42*k,.42*k,'Vakolat fehér')
    q.block(u-.95*k,v,.5*k,.16*k,.12*k,.16*k,'Fa')


def tanya(k=1., wells=True):
    """A whitewashed farmhouse with its porch, a barn and a draw well."""
    q = city_parts()
    f = Telek(q,0.,0.,0.,0.,k)
    hasáb(f,-1.5,1.5,-.55,.55,-.1,.72,'Vakolat fehér')
    nyereg(f,-1.5,1.5,-.55,.55,.7,.62,.3,.3,m='Nád',cap='Nád',o=.12)
    for u in (-.95,-.3,.45,1.05):
        f.face([(u-.12,-.56,.22),(u+.12,-.56,.22),(u+.12,-.56,.5),(u-.12,-.56,.5)],'smoke')
    hasáb(f,2.1,3.7,-.3,.75,-.1,.6,'Fa')
    nyereg(f,2.1,3.7,-.3,.75,.6,.5,0.,0.,m='Cserép régi',wall='Fa',cap='Cserép régi')
    if wells:
        gémeskút(f,-2.7,-.35,1.15)
    return q


def alföldi(u, d, parts, name, turn=0., *, scale=1., sink=.05):
    """Stand something on the plain at u in the frame."""
    x = lens.x+u/lens.scale(d,alföld.ground(0.,d))
    return bd.put(parts,name,x,d,alföld.ground(x,d)-sink,turn,haze=alföld.air(d),paint=True,scale=scale)


for i,(u,d,turn,k) in enumerate(((2.3,98.,.25,.6),(-7.6,99.,-.25,.58),(4.3,109.,-.2,.5),(-12.2,101.,.2,.58),(-17.6,99.,.1,.58),(-20.9,107.,-.2,.52),(13.4,106.,-.2,.52),(20.2,104.,.1,.52))):
    alföldi(u,d,tanya(),f'Tanya {i+1}',turn,scale=k)
for i,(u,d,h,head) in enumerate(((-15.6,122.,2.5,'helm'),(-7.4,140.,2.9,'spire'),(3.9,128.,2.6,'helm'),(11.2,146.,3.,'spire'),(16.6,126.,2.5,'helm'),(21.2,142.,2.9,'spire'))):
    alföldi(u,d,bd.church(h,1,wall='efe6d2',roof='9a5a45',head=head),f'Falu temploma {i+1}',.2*(-1)**i)
r = Random(5)
for u0,u1,d0,d1,h in ((-21.,-13.6,84.,89.,1.35),(3.4,7.8,90.,87.,1.3),(14.2,19.4,88.,86.,1.3),(-9.6,-6.,101.,103.,1.35),(9.4,13.8,106.,103.,1.35),(-19.,-14.,116.,119.,1.5),(17.6,22.4,113.,110.,1.4)):
    # Rows of poplars along the roads.
    q, n = city_parts(), round(abs(u1-u0)/.36)
    for i in range(n):
        t = (i+r.uniform(-.2,.2))/n
        d = d0+(d1-d0)*t
        x = lens.x+(u0+(u1-u0)*t)/lens.scale(d,alföld.ground(0.,d))
        z, k = alföld.ground(x,d), h*r.uniform(.75,1.15)
        lathe(q,x,d,[(z-.05,.05),(z+.12*k,.06),(z+.16*k,.13*k),(z+.5*k,.15*k),(z+.82*k,.08*k),(z+k,.01)],'5f7d45',6,r.uniform(0,1),caps=False)
    bd.put(q,f'Nyárfasor {round(u0)}',0.,0.,0.,0.,haze=alföld.air((d0+d1)/2),paint=True)


# --- The bathing beach of Újszeged ----------------------------------------------------------------------------------------

group('17  •  Partfürdő')


def homok(s):
    return homokpart(bal.at(s)[0])


def parti(t, w):
    """The height of the near bank, t metres from the water where the sand is w wide."""
    if t < 0:
        return VÍZ+.36*t
    return VÍZ+.51*(1-(1-t/w)**1.6) if t < w else min(-.4,-.84+.0125*(t-w))


def föld(x, d):
    """The ground of the near bank at any point."""
    k = np.hypot(bal.p[:,0]-x,bal.p[:,1]-d).argmin()
    return parti(-bal.od(x,d),homokpart(bal.p[k,0]))


def fövény(x, t):
    """A point on the beach: t metres inland from the water's edge at x. Gives x, d, height and the bearing of the bank."""
    a, b, turn = túl(x,t)
    return a, b, parti(t,homokpart(x)), turn


def nedves(name):
    """Sand turns dark and smooth where the river wets it."""
    nt = material(name).node_tree
    add, link, shader = nt.nodes.new, nt.links.new, nt.nodes['Principled BSDF']
    place, split, wet, blend = add('ShaderNodeNewGeometry'), add('ShaderNodeSeparateXYZ'), add('ShaderNodeMapRange'), add('ShaderNodeMixRGB')
    link(place.outputs['Position'],split.inputs[0])
    link(split.outputs[2],wet.inputs[0])
    for i,v in ((1,-1.16),(2,-1.27),(3,0.),(4,.8)):
        wet.inputs[i].default_value = v
    link(wet.outputs[0],blend.inputs[0])
    link(shader.inputs['Base Color'].links[0].from_socket,blend.inputs[1])
    blend.inputs[2].default_value = color('b3966a')
    link(blend.outputs[0],shader.inputs['Base Color'])


nedves('Homok')
END = float(bal.s[-1])
KEZDET = float(np.interp(-60.,-bal.p[:,1],bal.s))      # beyond this the ground is painted
arány = (1.03,.86,.7,.55,.42,.3,.2,.11,.05,0.)
sáv('Fine shingle',bal,KEZDET,END,[((lambda s,f=f: -f*homok(s)),parti(f*4.,4.) if f <= 1. else -.86) for f in arány]+[(.5,parti(-.5,4.)),(1.7,parti(-1.7,4.))],'Homok',.6)
sáv('Continuous park',bal,KEZDET,END,[((lambda s,k=k: -homok(s)-k),min(-.4,-.84+.0125*k)) for k in (66.,50.,35.2,26.,18.,12.,7.,3.,0.)],'Gyep',.8)


def ösvény(name, points, wide, m, lift):
    """A path over the grass."""
    line = Vonal(points)
    n = max(2,round(float(line.s[-1])/.5))
    def vertex(i, j):
        x, d, _ = line.at(line.s[-1]*i/n,(.5-j)*wide)
        return xyz(x,d,föld(x,d)+lift)
    grid_mesh(name,n,1,vertex,m)
    return line


# The terrace of the inn and the paths to it.
CSÁRDA, CST = (-3.5,-44.7), .1
def terasz(x, d):
    return ((x+1.7)/5.7)**4+((d+48.9)/3.8)**4 < 1.


def folt(name, m, x, d, a, b, lift, power=4., rows=7, n=56):
    """A paved patch with rounded corners that lies on the near bank."""
    def at(i, j):
        c, k = tau*i/n, j/rows
        u, v = cos(c), sin(c)
        X, D = x+k*a*abs(u)**(2/power)*(1 if u > 0 else -1), d+k*b*abs(v)**(2/power)*(1 if v > 0 else -1)
        return xyz(X,D,föld(X,D)+lift)
    vs = [at(0,0)]+[at(i,j) for j in range(1,rows+1) for i in range(n)]
    fs = [(0,1+i,1+(i+1)%n) for i in range(n)]
    fs += [(1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n) for j in range(1,rows) for i in range(n)]
    return mesh(name,vs,fs,m,True)


folt('Gravel','Murva',-1.7,-48.9,5.7,3.8,.03)
út1 = ösvény('Gravel',[(-7.,-49.),(-10.5,-46.5),(-13.2,-41.),(-14.6,-35.),(-16.6,-31.),(-21.,-27.5),(-27.,-24.)],1.1,'Murva',.024)
út2 = ösvény('Gravel',[(-3.6,-52.),(-3.,-56.),(-.5,-60.5),(3.,-66.),(5.,-74.)],1.2,'Murva',.027)
út3 = ösvény('Gravel',[(-.6,-59.8),(-6.,-60.4),(-13.,-58.6),(-20.,-57.4),(-28.,-58.)],1.,'Murva',.021)

# A boardwalk runs along the head of the sand.
p = city_parts()
s0, s1 = bal.hol(-15.5), bal.hol(20.5)
n = round((s1-s0)/.17)
r = Random(4)
for i in range(n):
    s = s0+(s1-s0)*i/n
    w = homok(s)
    x, d, a = bal.at(s,-(w+.2))
    q = Telek(p,x,d,parti(w+.2,w),a)
    q.block(0,r.uniform(-.03,.03),.05,.145,1.02,.035,'Deszka' if i%3 else 'Fa')
for k in (-.36,.36):
    for i in range(round((s1-s0)/.8)):
        s = s0+.8*i
        w = homok(s)
        (x0,d0,_), (x1,d1,_) = bal.at(s,-(w+.2+k)), bal.at(s+.8,-(homok(s+.8)+.2+k))
        p.tube((x0,d0,parti(w,w)+.02),(x1,d1,parti(w,w)+.02),.03,'Fa',n=4)
p.draw('Fövenysétány',0,0,0)


# --- The inn, its terrace and the kettles of fish soup --------------------------------------------------------------------

group('18  •  Halászcsárda')
bőrök = ('d9a27a','c98d63','e3b48f','b87a52')


def ülő(p, x, d, z, a, shirt, pants='39465a', hat=None, h=.44, bench=.2):
    """Somebody seated, facing the bearing at which -v points."""
    q, k = Telek(p,x,d,z,a), h/.44
    for s in (-1,1):
        q.tube((s*.045,.02,bench+.03),(s*.05,-.16*k,bench+.03),.036*k,pants,.03*k,n=5)
        q.tube((s*.05,-.16*k,bench+.03),(s*.05,-.17*k,.02),.028*k,pants,.022*k,n=4)
        q.tube((s*.075*k,0.,bench+.2*k),(s*.055*k,-.17*k,bench+.13*k),.021*k,shirt,.016*k,n=4)
    q.vertical(0,.01,bench,bench+.21*k,.06*k,shirt,.078*k,n=7)
    skin = bőrök[int(97*abs(x+d))%4]
    lathe(q,0,0,[(bench+.2*k,.022*k),(bench+.225*k,.05*k),(bench+.29*k,.05*k),(bench+.32*k,.018*k)],skin,8)
    if hat:
        lathe(q,0,0,[(bench+.275*k,.09*k),(bench+.285*k,.09*k),(bench+.29*k,.05*k),(bench+.335*k,.035*k)],hat,9)
    else:
        lathe(q,0,.008,[(bench+.255*k,.053*k),(bench+.3*k,.05*k),(bench+.335*k,.015*k)],('3b2c25','6b4a30','c9a279','2b2320')[int(53*abs(x-d))%4],8)


def paprikafüzér(q, u, v, z, long, r=.065, seed=1):
    """A string of red peppers."""
    s = Random(seed)
    n = round(long/.026)
    for i in range(n):
        a, h = 2.4*i, z-long*(i+.3)/n
        o = r*(.8+.35*sin(pi*(i+.5)/n))
        q.tube((u+.3*o*cos(a),v+.3*o*sin(a),h),(u+o*cos(a),v+o*sin(a),h-.075),.021,'Paprika' if s.random() < .8 else '9d1d18',.004,n=4)
    q.vertical(u,v,z-.03,z+.06,.007,'Fa',n=3)


def csárda(p):
    """A whitewashed inn under thatch. Strings of paprika dry on its porch."""
    q = Telek(p,*CSÁRDA,föld(*CSÁRDA),CST)
    m, n, h, o = 1.85, .8, 1.0, .82
    fal, kék = 'Meszelt fal', '4f7fa8'
    hasáb(q,-m,m,-n,n,-.1,h,fal)
    hasáb(q,-m-.02,m+.02,-n-.02,n+.02,-.1,.14,kék)
    hasáb(q,-m-.05,m+.05,-n-o,-n,-.1,.07,'Deszka')
    f = Telek(q,0.,-n,0.)
    f.face([(-.2,-.012,.07),(.2,-.012,.07),(.2,-.012,.76),(-.2,-.012,.76)],kék)
    for s in (-1,1):
        f.block(s*.225,-.012,.42,.05,.04,.72,fal)
        for u in (.72,1.38):
            ablak(f,s*u,0.,.36,.26,.34,fal,('honey','amber')[int(u)],rich=False)
            f.block(s*u+.013,-.03,.53,.02,.012,.34,fal)
            for k in (-1,1):
                f.block(s*u+k*.215,-.03,.53,.12,.025,.38,kék)
    f.block(0,-.012,.79,.5,.05,.05,fal)
    g = Telek(q,m,0.,0.,pi/2)
    for u in (-.36,.36):
        ablak(g,u,0.,.36,.24,.34,fal,'honey',rich=False)
        for k in (-1,1):
            g.block(u+k*.2,-.03,.53,.11,.025,.38,kék)
    # The porch: posts with braces, a beam, and the paprika between them.
    posts = [-m+.04+(2*m-.08)*i/5 for i in range(6)]
    for u in posts:
        q.block(u,-n-o+.1,.46,.075,.075,.82,'Fa')
        for k in (-1,1):
            if abs(u+k*.2) < m:
                q.tube((u,-n-o+.1,.62),(u+k*.2,-n-o+.1,.84),.022,'Fa',n=4)
    q.block(0,-n-o+.1,.88,2*m+.1,.085,.08,'Fa')
    i = 0
    for a,b in zip(posts,posts[1:]):
        for t in (.26,.5,.74):
            if not (abs(a+b) < .1 and t == .5):
                paprikafüzér(q,a+(b-a)*t,-n-o+.09,.83,.42 if t != .5 else .52,seed=i)
            i += 1
    # The thatch, thick at its eaves, hipped at both ends.
    a, b, front, back, top = m+.2, .62, -n-o-.12, n+.2, 2.02
    ridge = -.18
    lo = [(-a,front,.86),(a,front,.86),(a,back,.9),(-a,back,.9)]
    up = [(-a,front,.99),(a,front,.99),(a,back,1.03),(-a,back,1.03)]
    r = [(-m+b,ridge,top),(m-b,ridge,top)]
    for k in range(4):
        q.face([lo[k],lo[(k+1)%4],up[(k+1)%4],up[k]],'Nád')
    q.face([up[0],up[1],r[1],r[0]],'Nád')
    q.face([up[2],up[3],r[0],r[1]],'Nád')
    q.face([up[1],up[2],r[1]],'Nád')
    q.face([up[3],up[0],r[0]],'Nád')
    q.face(lo[::-1],'Fa')
    q.block(0,ridge,top+.01,2*(m-b)+.12,.2,.09,'Fa')
    for i in range(9):
        u = (m-b)*(i-4)/4
        for s in (-1,1):
            q.tube((u,ridge-s*.06,top+.14),(u+.02,ridge+s*.14,top-.08),.018,'Fa',n=3)
    q.block(.75,.32,1.86,.24,.24,.7,fal)
    q.block(.75,.32,2.23,.3,.3,.05,'Klinker')


def asztal(p, x, d, z, turn, long=1.5, guests=6, seed=1):
    """A long table with a checked cloth, bowls of soup and benches on both sides."""
    q, r = Telek(p,x,d,z,turn), Random(seed)
    w, top = .52, .32
    for u in (-.4*long,.4*long):
        for s in (-1,1):
            q.tube((u,s*.2,0.),(u,-s*.1,top-.02),.02,'Fa',n=4)
    q.block(0,0,top-.02,long,w,.03,'Fa')
    n, k = round(long/.13), 4
    for i in range(n):
        for j in range(k):
            u, v = -long/2+long*i/n, -w/2+w*j/k
            q.face([(u,v,top),(u+long/n,v,top),(u+long/n,v+w/k,top),(u,v+w/k,top)],('c8322b','Vakolat fehér')[(i+j)%2])
        u = -long/2+long*i/n
        for s in (-1,1):
            q.face([(u,s*(w/2+.004),top-.1),(u+long/n,s*(w/2+.004),top-.1),(u+long/n,s*(w/2+.004),top),(u,s*(w/2+.004),top)][::-s],('c8322b','Vakolat fehér')[(i+(s > 0))%2])
    for s in (-1,1):
        q.block(0,s*.46,.19,long,.17,.03,'Deszka')
        for u in (-.38*long,.38*long):
            q.block(u,s*.46,.09,.05,.13,.18,'Fa')
    each = max(1,guests//2)
    for i in range(guests):
        s, u = (-1,1)[i%2], (i//2+.5)*long/each-long/2+r.uniform(-.05,.05)
        ülő(q,u,s*.46,0.,0. if s > 0 else pi,r.choice(ruhák),r.choice(('39465a','6b5a48','2f3a44','8a7a62')),r.choice((None,None,None,'e3c987')))
        lathe(q,u,s*.14,[(top+.002,.03),(top+.035,.062)],'Vakolat fehér',9,caps=False)
        q.face([(u+.054*cos(tau*e/8),s*.14+.054*sin(tau*e/8),top+.028) for e in range(8)],'Halászlé')
        q.vertical(u+.1,s*.08,top,top+.07,.016,'f2dfa0',.02,n=6)
    q.block(.06*long,.01,top+.03,.16,.09,.055,'c08a4c')
    lathe(q,-.2*long,.0,[(top,.03),(top+.06,.05),(top+.12,.028),(top+.15,.032)],'4f7fa8',8)


def bogrács(p, x, d, z, k=1., seed=1):
    """A kettle of fish soup on a tripod over the embers."""
    q, r = Telek(p,x,d,z,.4*seed,k), Random(seed)
    for i in range(3):
        a = tau*i/3+.3
        q.tube((.5*cos(a),.5*sin(a),0.),(.03*cos(a+.4),.03*sin(a+.4),1.3),.024,'Fa',.018,n=5)
    q.vertical(0,0,.74,1.24,.01,'Vas',n=4)
    prof = [(.3,.05),(.32,.17),(.4,.27),(.52,.315),(.6,.3),(.63,.33),(.645,.33)]
    lathe(q,0,0,prof,'Vas',16)
    q.face([(.3*cos(tau*i/16),.3*sin(tau*i/16),.652) for i in range(16)],'Halászlé')
    for i in range(7):
        a, o = r.uniform(0,tau), .22*sqrt(r.random())
        q.block(o*cos(a),o*sin(a),.656,.07,.045,.016,r.choice(('f0d9b4','e9c79a','4f8a45','d9462a')))
    for i in range(8):
        # The handle of the kettle.
        a, b = pi*i/8, pi*(i+1)/8
        q.tube((.32*cos(a),0,.62+.2*sin(a)),(.32*cos(b),0,.62+.2*sin(b)),.011,'Vas',n=4)
    for i in range(9):
        a = tau*i/9
        q.block(.36*cos(a),.36*sin(a),.03,.13,.12,.1,r.choice(('Lábazat','8b8478','a39a8a')))
    for i in range(5):
        a = 1.3*i
        q.tube((.24*cos(a),.24*sin(a),.05),(-.2*cos(a),-.2*sin(a),.08+.02*i),.036,'5a3d28',.03,n=5)
    for i in range(9):
        a, o = 2.4*i, .2*sqrt((i+.5)/9)
        q.block(o*cos(a),o*sin(a),.1,.075,.075,.05,'Parázs')


def szárító(p, x, d, z, turn, long=1.9):
    """A rack of paprika strings in the sun."""
    q = Telek(p,x,d,z,turn)
    for s in (-1,1):
        q.vertical(s*long/2,0,0.,1.2,.035,'Fa',.028,5)
        for k in (-1,1):
            q.tube((s*long/2,k*.26,0.),(s*long/2,0,.8),.02,'Fa',n=4)
    q.tube((-long/2-.08,0,1.16),(long/2+.08,0,1.16),.028,'Fa',n=5)
    n = round(long/.2)
    for i in range(n):
        paprikafüzér(q,-long/2+long*(i+.5)/n,0.,1.1,.74+.1*((i*7)%3),.075,seed=40+i)


p = city_parts()
csárda(p)
p.draw('Halászcsárda',0,0,0)
p = city_parts()
for i,(x,d,turn,long,n) in enumerate(((-5.1,-48.4,.12,1.7,6),(-2.7,-48.1,.08,1.7,6),(-5.4,-50.6,.05,1.7,6),(-2.9,-50.4,.16,1.7,6),(-.3,-51.4,-.35,1.7,4),(2.1,-51.6,.3,1.5,4),(-4.4,-52.4,.02,1.5,2))):
    asztal(p,x,d,föld(x,d)+.034,turn,long,n,i+3)
p.draw('Terasz',0,0,0)
BOGRÁCS = ((-.2,-48.2,1.),(1.25,-48.9,1.12),(2.6,-48.,1.))
p = city_parts()
for i,(x,d,k) in enumerate(BOGRÁCS):
    bogrács(p,x,d,föld(x,d)+.03,k,i+1)
for i,(x,d,k) in enumerate(BOGRÁCS):
    bd.plume(f'Bogrács {i+1}',x,d,föld(x,d)+.03+.66*k,(.95,.8,.9)[i]*k,mouth=.2*k,lean=.35,wide=.15,haze=0.,seed=i+3,paint=False)
szárító(p,.9,-46.4,föld(.9,-46.4)+.02,-.12,2.3)
szárító(p,-7.3,-47.2,föld(-7.3,-47.2)+.02,.5,1.6)
for x,d,a in ((-.75,-48.75,'e'),(3.3,-48.5,'b')):
    # The cooks in their aprons, each with a long ladle.
    z = föld(x,d)+.03
    ember(p,x,d,z,.5,'eff0ea','44546a',hat='e3c987' if a == 'e' else None)
    p.block(x,d-.06,z+.27,.1,.02,.2,'Vakolat fehér')
    q = min(BOGRÁCS,key=lambda b: hypot(b[0]-x,b[1]-d))
    p.tube((x,d,z+.36),(q[0]+.1*(x-q[0]),q[1]+.1*(d-q[1]),z+.7),.013,'Fa',n=4)
for x,d,turn in ((-1.5,-46.75,.5),(4.1,-49.7,1.1)):
    # Fire wood in stacks.
    q = Telek(p,x,d,föld(x,d)+.02,turn)
    for i in range(3):
        for j in range(5-i):
            q.tube((-.32,(j-(4-i)/2)*.105,.05+.09*i),(.32,(j-(4-i)/2)*.105,.05+.09*i),.05,'8a5f3a' if (i+j)%2 else 'a77a4c',n=6)
p.draw('Bográcsok és paprika',0,0,0)


# --- Bathers ----------------------------------------------------------------------------------------------------------------

group('19  •  Strandolók')
ernyők = (('d8432f','Vakolat fehér'),('f0b93a','Vakolat fehér'),('2f8f96','Vakolat fehér'),('3f6fae','f0e3c4'),('e2703a','f3e2b8'),('5fa05a','Vakolat fehér'))
fürdőruhák = ('c9503f','2f8f96','e2ad55','3f6a8f','8d5f86','1f3550','e86a5a')


def napernyő(p, x, d, z, a, b, r=.62, h=1.02, tilt=(0.,0.)):
    """A beach umbrella in two colours."""
    X, D = x+tilt[0]*h, d+tilt[1]*h
    p.tube((x,d,z-.08),(X,D,z+h+.14),.017,'Festett fehér',n=5)
    n = 12
    def rim(i, k, up):
        c = tau*i/n+.13
        return X+k*r*cos(c), D+k*r*sin(c), z+h+up-.35*(tilt[0]*k*r*cos(c)+tilt[1]*k*r*sin(c))
    for i in range(n):
        m = a if i%2 else b
        p.face([rim(i,1.,-.12),rim(i+1,1.,-.12),rim(i+1,.62,.03),rim(i,.62,.03)],m)
        p.face([rim(i,.62,.03),rim(i+1,.62,.03),(X,D,z+h+.12)],m)
        p.face([rim(i+1,1.,-.12),rim(i,1.,-.12),rim(i,1.01,-.18),rim(i+1,1.01,-.18)][::-1],m)
        p.face([rim(i+1,1.,-.125),rim(i,1.,-.125),(X,D,z+h+.02)],b)


def napozó(p, x, d, z, turn, towel, suit, seed=0, stripe='Vakolat fehér', body=True):
    """A towel on the sand and somebody asleep on it."""
    q = Telek(p,x,d,z+.02,turn)
    for i in range(6):
        q.face([(-.45+.15*i,-.17,.0),(-.3+.15*i,-.17,.0),(-.3+.15*i,.17,.0),(-.45+.15*i,.17,.0)],towel if i%2 else stripe)
    if not body:
        q.block(-.3,.02,.05,.14,.2,.09,('e2ad55','3f6a8f','c9503f')[seed%3])
        return
    skin = bőrök[seed%4]
    q.tube((-.16,0,.05),(.08,0,.05),.055,suit,.05,n=6)
    q.tube((-.2,0,.05),(-.12,0,.055),.05,skin,.056,n=6)
    for s in (-1,1):
        q.tube((.06,s*.032,.045),(.36,s*.045,.03),.034,skin,.02,n=5)
        q.tube((-.16,s*.065,.045),(-.02,s*.12,.025),.018,skin,.014,n=4)
    lathe(q,-.27,0,[(.005,.02),(.03,.046),(.075,.046),(.1,.016)],('3b2c25','c9a279','6b4a30')[seed%3],8)


def fürdőző(p, x, d, z, h, suit, seed=0, a=0.):
    """Somebody in swimwear, standing or at a stroll."""
    q, skin = Telek(p,x,d,z,a), bőrök[seed%4]
    for s in (-1,1):
        q.tube((s*.06*h,(.05 if seed%2 else 0.)*s*h,0.),(s*.035*h,0,.46*h),.036*h,skin,.05*h,n=5)
        q.tube((s*.13*h,0,.78*h),(s*.17*h,(-.08 if (seed+s)%3 else .1)*h,.5*h),.03*h,skin,.022*h,n=4)
    q.vertical(0,0,.42*h,.56*h,.095*h,suit,.09*h,n=7)
    q.vertical(0,0,.56*h,.82*h,.088*h,suit if seed%3 == 0 else skin,.115*h,n=7)
    lathe(q,0,0,[(.82*h,.035*h),(.86*h,.075*h),(.95*h,.08*h),(1.*h,.03*h)],skin,8)
    lathe(q,0,.012*h,[(.9*h,.084*h),(.97*h,.08*h),(1.02*h,.03*h)],('3b2c25','c9a279','6b4a30','2b2320')[seed%4],8)


def kabin(p, x, d, z, turn, m):
    """A striped changing hut on short stilts."""
    q = Telek(p,x,d,z,turn)
    w, h = .37, 1.02
    for u in (-.3,.3):
        for v in (-.3,.3):
            q.block(u,v,.04,.07,.07,.28,'Fa')
    hasáb(q,-w,w,-w,w,.16,h+.12,'Festett fehér')
    for side in range(4):
        f = Telek(q,0.,0.,0.,side*pi/2)
        if not f.seen():
            continue
        for i in range(4):
            u = -w+(2*w)*(i+.5)/4
            if side or i in (0,3):
                f.face([(u-w/8,-w-.006,.17),(u+w/8,-w-.006,.17),(u+w/8,-w-.006,h+.11),(u-w/8,-w-.006,h+.11)],m)
    f = Telek(q,0.,-w,0.)
    f.face([(-.17,-.01,.17),(.17,-.01,.17),(.17,-.01,.92),(-.17,-.01,.92)],m)
    f.face([(-.06,-.016,.66),(.06,-.016,.66),(.06,-.016,.8),(-.06,-.016,.8)],'smoke')
    f.block(.12,-.02,.52,.02,.02,.05,'Vas')
    f.face([(-w,-.002,h+.12),(w,-.002,h+.12),(0,-.002,h+.42)],m)
    for s in (-1,1):
        q.face([(s*(w+.09),-w-.1,h+.06),(0,-w-.1,h+.47),(0,w+.08,h+.47),(s*(w+.09),w+.08,h+.06)][::-s],'Festett fehér')
        q.face([(s*(w+.09),-w-.1,h+.01),(0,-w-.1,h+.42),(0,-w-.1,h+.47),(s*(w+.09),-w-.1,h+.06)][::s],m)
    q.block(0,-w-.14,.1,.4,.2,.05,'Deszka')


p = city_parts()
r = Random(1879)
for i,(x,t) in enumerate(((-7.6,2.3),(-5.4,3.2),(-3.4,2.2),(-1.6,3.6),(.2,2.3),(2.2,3.9),(3.6,2.4),(7.6,2.6),(8.8,4.6),(10.2,2.4),(11.6,4.3),(12.9,2.3),(14.6,3.8),(16.2,2.3),(17.8,3.8),(19.6,2.4),(5.6,4.9),(22.,3.6))):
    x, d, z, a = fövény(x,t)
    c = ernyők[i%len(ernyők)]
    napernyő(p,x,d,z,*c,r.uniform(.58,.7),r.uniform(.98,1.1),(r.uniform(-.08,.08),r.uniform(-.1,.02)))
    for j in range(r.choice((1,2,2,3))):
        o, e = r.uniform(.45,.85)*(-1)**j, r.uniform(-.35,.35)
        X, D = x+o*cos(a)-e*sin(a), d+o*sin(a)+e*cos(a)
        napozó(p,X,D,föld(X,D),a+pi/2+r.uniform(-.25,.25)+pi*(r.random() < .5),r.choice(('d8432f','2f8f96','f0b93a','3f6fae','8d5f86')),r.choice(fürdőruhák),r.randrange(12),body=r.random() < .8)
for i,(x,t) in enumerate(((-6.4,.7),(-4.3,1.3),(-2.5,.5),(-2.1,.6),(1.2,1.2),(1.6,1.1),(4.6,1.1),(6.4,3.6),(6.7,3.4),(9.4,1.2),(11.,.6),(13.8,1.2),(14.1,1.4),(17.,1.),(18.7,1.3),(4.4,3.9),(-8.6,3.1),(9.9,3.7),(13.4,4.8),(16.9,5.),(21.,1.2),(2.9,5.2),(-.4,5.1))):
    x, d, z, a = fövény(x,t)
    fürdőző(p,x,d,z,r.uniform(.42,.5) if i%5 else .32,fürdőruhák[i%7],i,r.uniform(0,tau))
for i,(x,t) in enumerate(((-6.,-.5),(-3.6,-.8),(-3.,-1.3),(-.6,-.6),(1.5,-1.1),(3.4,-.7),(3.9,-1.5),(9.,-.7),(9.6,-1.2),(12.3,-.6),(15.4,-1.),(17.4,-.6),(-1.6,-2.2),(5.2,-3.),(11.4,-2.6))):
    # Bathers in the shallows, up to the waist and deeper.
    x, d, _, a = fövény(x,t)
    fürdőző(p,x,d,max(VÍZ-.62*.46,VÍZ+.36*t),.48,fürdőruhák[(3*i)%7],i,r.uniform(0,tau))
p.draw('Strandolók',0,0,0)

p = city_parts()
for i in range(7):
    x, d, z, a = fövény(-10.4+.78*i,homokpart(-10.4+.78*i)+1.35)
    kabin(p,x,d,z,a,('c9433a','2f7f9a','e0a53a','4f9a6a')[i%4])
for i in range(8):
    x, d, z, a = fövény(10.4+.78*i,homokpart(10.4+.78*i)+1.35)
    kabin(p,x,d,z,a,('2f7f9a','c9433a','4f9a6a','e0a53a')[i%4])
p.draw('Kabinok',0,0,0)


# --- Trees and planting ---------------------------------------------------------------------------------------------------

group('20  •  Platánok, füzek és nyárfák')
lomb = Batch([foliage('Lomb '+h,h) for h in
              ('31502b','42682f','5c8839','7ca144','a2b955','517b49','7f9f5b','a4b567','c0c17c','396239','6d8d3f','ab9a4c','cfa654')])
ágak, kertész = city_parts(), Random(1883)
platán, nyárlevél, fűzlevél, tölgy, nyír = (0,1,2,3), (1,9,2,3), (5,6,7,8), (0,1,9,10), (2,3,4,7)


def pamacs(p, r, h, shade, n, leaf=1.):
    """Leaves round the end of a branch, the young ones on top."""
    for j in range(n):
        a, u = 2.4*j+kertész.uniform(-.4,.4), kertész.uniform(-.85,1.)
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        end = p+out*r*sqrt(1-.8*u*u)+up*h*u
        base = p.lerp(end,1.08-leaf)
        mid, t = base.lerp(end,.52)+up*.1*h*leaf, side*r*leaf*kertész.uniform(.2,.33)
        lomb.face([base,mid-t,end,mid+t],kertész.choice(shade[1:] if u > .15 else shade[:2]))
        for _ in range(3):
            q = p.lerp(end,kertész.uniform(.35,1.05))
            e = q+(out*.3+side*kertész.choice((-.42,.42))+up*kertész.uniform(-.3,.24))*r*leaf
            w = (e-q).cross(up).normalized()*r*leaf*kertész.uniform(.1,.17)
            m = q.lerp(e,.6)+up*.05*r*leaf
            lomb.face([q,m-w,e,m+w],kertész.choice(shade[1:] if u > -.1 else shade[:2]))


def fa(x, d, z, h, spread=1., shade=platán, sprigs=24, n=11, leaf=.8, bark='Bark'):
    span = TreeSpan(x,d,z,lomb,ágak)
    ágak.tube((x,d,z-.12),(x,d,z+.42*h),.027*h,bark,.015*h,6)
    for j in range(sprigs):
        t, a = (j+.5)/sprigs, 2.4*j+kertész.uniform(-.2,.2)
        w = spread*h*.3*sin(pi*(.24+.7*t))*(1. if j%3 else .45)
        c = x+w*cos(a), d+w*sin(a), z+h*(.32+.54*t)
        if j%2 == 0:
            ágak.tube((x,d,z+.36*h),c,.011*h,bark,.004*h,4)
        k = h*kertész.uniform(.16,.2)*(18/sprigs)**.36
        pamacs(xyz(*c),k*spread,k,shade,n,leaf)
    span.finish()


def nyárfa(x, d, z, h):
    span = TreeSpan(x,d,z,lomb,ágak)
    ágak.tube((x,d,z-.12),(x,d,z+.8*h),.02*h,'Bark',.004*h,5)
    for j in range(46):
        t, a = (j+.5)/46, 2.4*j
        w = h*.085*min(1.,3.4*(t+.08))*(1.08-t)**.55
        pamacs(xyz(x+w*cos(a),d+w*sin(a),z+h*(.09+.85*t)),h*.066*(1.15-.6*t),h*.085,nyárlevél,7)
    span.finish()


def fűzfa(x, d, z, h, lean=0.):
    """A willow whose strands hang almost to the ground."""
    span = TreeSpan(x,d,z,lomb,ágak)
    X, D = x+lean*h*.5, d+.06*h
    ágak.tube((x,d,z-.12),(X,D,z+.5*h),.04*h,'Bark',.024*h,6)
    for j in range(34):
        a, w = 2.4*j, h*.36*sqrt((j+.5)/34)
        c = X+w*cos(a), D+w*sin(a), z+h*(.9-1.*(w/h)**1.6)
        if j%2:
            ágak.tube((X,D,z+.46*h),c,.012*h,'Bark',.004*h,4)
        pamacs(xyz(*c),.12*h,.1*h,fűzlevél,15,.8)
    for j in range(190):
        a, w = 2.4*j+kertész.uniform(-.2,.2), h*(.16+.31*sqrt(kertész.random()))
        q = xyz(X+w*cos(a),D+w*sin(a),z+h*(.92-1.05*(w/h)**1.6))
        out, side = xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        shade = kertész.choice(fűzlevél)
        for i in range(kertész.randint(6,11)):
            e = q-up*.056*h+out*kertész.uniform(-.004,.014)*h+side*kertész.uniform(-.01,.01)*h
            for s in (-1,1):
                t = e+side*s*.03*h-up*.03*h
                lomb.face([q,q.lerp(t,.5)-out*.01*h-side*.004*h,t,q.lerp(t,.5)+out*.01*h+side*.004*h],shade if i%3 else kertész.choice(fűzlevél))
            q = e
    span.finish()


def bokor(x, d, z, r, shade=None):
    span = TreeSpan(x,d,z,lomb,ágak)
    shade = shade or kertész.choice((platán,fűzlevél,nyír))
    for j in range(16):
        a, w = 2.4*j, r*.72*sqrt((j+.5)/16)
        pamacs(xyz(x+w*cos(a),d+w*sin(a),z+r*(1.05-.9*(w/r)**2)*kertész.uniform(.7,1.)),.42*r,.36*r,shade,13,.8)
    span.finish()


def liget(name='Crown clusters'):
    """Hand over what has grown so far."""
    global ágak
    ágak.draw(name+' • ágak',0,0,0)
    ágak = city_parts()
    lomb.flush(name)['breeze'] = .34


# Plane trees on the promenade, with room for the bridge and for a view of the church.
KAPU = jobb.hol(-.4)
SOR = [KAPU+q for q in (-24.6,-22.4,-20.2,-18.,-15.8,-13.6,-11.4,-9.2,-7.,-4.8,-2.7,3.3,5.5,7.7,9.9,12.1,14.3,16.5,18.7,20.9,23.1,25.3,27.5,29.7,31.9)]
for i,s in enumerate(SOR):
    x, d, _ = jobb.at(s,5.)
    fa(x,d,.0,1.62+.16*sin(2.3*i),1.12,platán,34,12,.7)
for i in range(9):
    # Downstream the row goes on, smaller with the distance.
    x, d, _ = jobb.at(KAPU-27.2-2.5*i,5.)
    k = city.size(d)
    fa(*jobb.at(KAPU-27.2-2.5*i,5.*k)[:2],talaj(d),(1.7+.15*sin(2.*i))*k,1.15,platán,17,9,.98)
liget()

# Lawns and trees between the church, the museum and the theatre.
for s0,s1,o0,o1 in ((-21.5,-14.6,9.35,11.2),):
    sáv('Continuous park',jobb,KAPU+s0,KAPU+s1,[(o0,.022),(o1,.022)],'Gyep')
lap('Continuous park',[(1.05,-4.7),(2.05,-5.9),(2.05,1.3),(.95,.6)],.022,'Gyep')
lap('Continuous park',[(9.4,-13.6),(12.2,-16.5),(12.55,-14.3),(12.4,-11.8),(11.,-11.),(9.3,-11.4)],.022,'Gyep')
lap('Continuous park',[(18.1,-17.6),(19.4,-18.1),(19.5,-10.4),(17.95,-10.2)],.022,'Gyep')
TÉR = [(1.55,-3.6,1.25),(1.6,-1.2,1.3),(1.65,.7,1.2),(-7.6,3.2,1.7),(-7.9,6.2,1.8),(-6.3,1.6,1.5),(-8.6,9.4,1.8),(-6.6,8.2,1.6),
       (5.35,8.6,1.6),(4.75,9.3,1.5),(5.9,11.8,1.7),(6.5,14.6,1.7),(5.1,13.4,1.6),(4.6,16.2,1.7),(8.4,15.3,1.6),(9.5,14.2,1.6),
       (9.3,-14.6,1.7),(12.4,-15.2,1.8),(9.2,-12.1,1.6),(12.6,-12.4,1.7),(11.3,-11.6,1.6),(19.1,-14.6,1.9),(18.9,-17.5,1.8),(18.4,-11.2,1.7),(12.6,-9.,1.6),(14.6,-8.6,1.5),(17.6,-8.9,1.6),
       (3.95,-2.4,1.2),(4.1,-.2,1.2),(4.25,2.,1.2)]
for i,(x,d,h) in enumerate(TÉR):
    fa(x,d,talaj(d),h,1.1,(platán,tölgy,nyír,platán)[i%4],22,10,.84)
r = Random(7)
for corners in udvarok:
    x, d = sum(q[0] for q in corners)/4, sum(q[1] for q in corners)/4
    for _ in range(4):
        X, D = x+r.uniform(-1.5,1.5), d+r.uniform(-1.2,1.2)
        if abs(X) < 24.:
            fa(X,D,0.,r.uniform(1.2,1.7),1.1,r.choice((platán,tölgy,nyír)),14,9,.95)
for x,d,k in ((.95,-3.7,.24),(1.35,-5.1,.26),(1.2,-2.3,.22),(-5.4,.4,.28),(-6.1,2.8,.3),(-6.9,4.6,.3),(9.9,-15.6,.3),(11.6,-15.9,.3),(4.6,8.,.26)):
    bokor(x,d,0.,k)
liget()

# The near bank: willows by the sand, poplars behind the camp, old oaks at the edge of the picture.
for x,d,h,lean in ((-9.7,-39.3,3.5,.1),(-14.6,-30.6,3.9,.12),(-21.4,-24.4,3.6,.1),(-24.6,-13.,3.4,.12),(23.6,-66.4,4.2,-.1),(16.4,-62.6,3.6,.06)):
    fűzfa(x,d,föld(x,d),h,lean)
liget()
for x,d,h in ((-18.7,-34.6,6.4),(-20.4,-36.8,7.),(-17.4,-37.2,5.8),(-22.,-33.2,6.6),(-23.6,-38.4,7.2),(-21.8,-41.6,6.6),(-25.6,-30.,6.2),(-27.,-22.,5.6)):
    nyárfa(x,d,föld(x,d),h)
for x,d,h,k in ((-8.9,-63.4,3.4,tölgy),(-14.6,-61.6,3.8,platán),(-20.6,-55.4,4.2,tölgy),(-19.6,-47.6,3.6,nyír),(7.6,-62.2,3.,nyír),(3.6,-67.6,3.6,tölgy),(-23.8,-50.,4.4,platán),(-29.,-14.,3.8,tölgy),(-28.4,-4.,3.6,platán),(-28.2,6.,3.4,tölgy)):
    fa(x,d,föld(x,d),h,1.15,k,48,16,.74)
for x,d,k in ((-6.9,-44.9,.42),(-.9,-44.6,.36),(-9.4,-51.6,.55),(-7.7,-53.6,.45),(-12.4,-44.6,.5),(5.2,-53.8,.45),(-16.,-41.,.6),(-13.2,-35.2,.55),(-11.4,-33.4,.42),(8.,-59.4,.5),(-4.8,-57.4,.4),(1.2,-56.8,.42)):
    bokor(x,d,föld(x,d),k)
liget()


def nádas(x, d, z, h=.75, n=13):
    """A clump of reeds with brown heads."""
    for _ in range(n):
        a, b, k = x+kertész.uniform(-.3,.3), d+kertész.uniform(-.26,.26), h*kertész.uniform(.6,1.15)
        root = xyz(a,b,z-.08)
        bend, w = xyz(kertész.uniform(-.06,.2)*k,kertész.uniform(-.1,.1)*k,0), xyz(1,kertész.uniform(-.6,.6),0)*.022
        lomb.face([root-w,root+w,root+up*k+bend],kertész.choice((6,7,10,3)))
        if kertész.random() < .4:
            top = root+up*(k+.1)+bend
            lomb.face([top-w*.9,top+w*.9,top+up*.16+w*.4,top+up*.16-w*.4],11)


for i in range(120):
    x = kertész.uniform(-24.6,-13.6) if i%3 else kertész.uniform(19.5,27.)
    a, b, z, _ = fövény(x,kertész.uniform(-.5,.35))
    nádas(a,b,z,kertész.uniform(.45,.85))
for _ in range(520):
    # Tufts of longer grass.
    x, d = kertész.uniform(-24.,12.), kertész.uniform(-68.,-28.)
    if -bal.od(x,d) > homokpart(max(-24.,min(20.,x+5.)))+1.6 and not terasz(x,d) and min(abs(q.od(x,d)) for q in (út1,út2,út3)) > .75:
        z = föld(x,d)
        for _ in range(6):
            root, w = xyz(x+kertész.uniform(-.14,.14),d+kertész.uniform(-.12,.12),z-.03), xyz(1,kertész.uniform(-.6,.6),0)*.016
            lomb.face([root-w,root+w,root+up*kertész.uniform(.1,.24)+xyz(kertész.uniform(-.05,.07),kertész.uniform(-.05,.05),0)],kertész.choice((2,3,4,6,10)))
lomb.flush('Crown clusters • fű és nád')['breeze'] = .3

virág = Batch([foliage('Virág '+h,h) for h in ('d8344a','ef6f86','f6c93a','fbf3e4','8a5fb0','e8622f','5b83c6','6b4a2a','5c8839','7ca144')])


def virágágy(x, d, z, rx, rd, h, shades, n, green=True):
    """Flowers over a low cushion of leaves."""
    for i in range(n):
        a, b = x+kertész.uniform(-rx,rx), d+kertész.uniform(-rd,rd)
        q, k, s = xyz(a,b,z+h*kertész.uniform(.6,1.15)), kertész.uniform(.03,.05), kertész.choice(shades)
        for i in range(3):
            c = pi*i/3
            virág.face([q+xyz(cos(c)*e*k,sin(c)*e*k,f*k) for e,f in ((-1,0),(0,-.7),(1,0),(0,.7))],s)
        if green:
            c = kertész.uniform(0,tau)
            virág.face([xyz(a,b,z-.02),xyz(a+.05*cos(c),b+.05*sin(c),z+.5*h),xyz(a+.1*cos(c),b+.1*sin(c),z+.75*h),xyz(a+.03*sin(c),b-.03*cos(c),z+.5*h)],kertész.choice((8,9)))


def napraforgó(x, d, z, h):
    """A sunflower that looks at the viewer."""
    a = kertész.uniform(-.5,.5)
    w = xyz(.014,0,0)
    head = xyz(x+.06*sin(a),d-.05,z+h)
    virág.face([xyz(x,d,z-.05)-w,xyz(x,d,z-.05)+w,head+w,head-w],8)
    for k in range(4):
        t, s = .25+.17*k, (-1)**k
        c = xyz(x,d,z+h*t)
        virág.face([c,c+xyz(s*.09,-.05,.05),c+xyz(s*.17,-.06,-.01),c+xyz(s*.08,-.03,-.03)],8+k%2)
    side, tall = xyz(cos(a),sin(a),0), xyz(.0,.3,.95)
    for k in range(9):
        c, e = tau*k/9, tau*(k+.5)/9
        virág.face([head+(side*cos(c-.3)+tall*sin(c-.3))*.045,head+(side*cos(c)+tall*sin(c))*.12,head+(side*cos(c+.3)+tall*sin(c+.3))*.045],2)
    virág.face([head-xyz(0,.012,0)+(side*cos(tau*k/8)+tall*sin(tau*k/8))*.055 for k in range(8)],7)


for i in range(26):
    # A row of sunflowers beside the inn.
    x, d = -7.4+kertész.uniform(-.75,.95), -46.1+kertész.uniform(-.25,.25)
    napraforgó(x,d,föld(x,d),kertész.uniform(.62,.95))
for i in range(16):
    x, d = -.75+kertész.uniform(-.3,.5), -45.6+kertész.uniform(-.3,.2)
    napraforgó(x,d,föld(x,d),kertész.uniform(.55,.85))
for x,d,rx,rd,k,n in ((-6.4,-54.4,1.1,.4,(0,1,3),70),(-1.2,-54.2,1.,.35,(2,5,3),64),(4.6,-52.9,.5,.4,(0,5,2),34),(-9.6,-48.9,.8,.4,(4,6,3),50),(-5.,-61.8,1.2,.4,(2,5,0),64),(1.6,-62.4,.7,.4,(4,1,3),44),(-11.6,-57.2,1.,.4,(0,2,3),56)):
    virágágy(x,d,föld(x,d)+.02,rx,rd,.16,k,n)
for s in (-21.,-19.2,-17.4):
    x, d, _ = jobb.at(KAPU+s,9.75)
    virágágy(x,d,.03,.5,.22,.13,((0,1),(2,3),(5,2),(4,3))[int(s)%4],30)
for x,d in ((1.5,-2.6),(1.5,-4.6)):
    virágágy(x,d,.03,.3,.4,.13,(0,3),26)
virág.flush('Quayside planting • virágok')['breeze'] = .18


# --- On the water -----------------------------------------------------------------------------------------------------------

group('21  •  Hajók és csónakok')
r = Random(77)


def törzs(q, L, b, rows, form=((-.5,.6),(-.47,.8),(-.36,.95),(-.1,1.),(.12,.98),(.3,.8),(.42,.48),(.5,.04)), sheer=.2):
    """A hull through rows of (z, share of the beam, finish of the strake below)."""
    def ring(z, k):
        side = [(u*L*(1-.05*(1-k)),v*b*k,z+sheer*max(0.,u)**2*L/3) for u,v in form]
        return [(u,-v,z) for u,v,z in side]+[(u,v,z) for u,v,z in side[::-1]]
    for (a,k,_),(c,e,m) in zip(rows,rows[1:]):
        rings(q,[ring(a,k),ring(c,e)],m,False)
    return ring


def fülke(q, u0, u1, b, z, h, m, nose=.35, glass=.5):
    """A cabin with a rounded front and a band of windows."""
    def plan(k, o=0.):
        side = [(u0-o,k*.86*b),(u0+.12-o,k*b),(u1-nose+o,k*b),(u1-.3*nose+o,k*.78*b),(u1+o,k*.4*b)]
        return [(u,-v) for u,v in side]+[(u,v) for u,v in side[::-1]]
    rings(q,[[(u,v,z+t*h) for u,v in plan(k)] for t,k in ((0.,1.),(1.,.95))],m)
    rings(q,[[(u,v,z+h+t) for u,v in plan(k,.07)] for t,k in ((0.,1.05),(.04,1.05))],'Festett fehér')
    low, high = z+(.5-glass/2)*h+.06*h, z+(.5+glass/2)*h+.06*h
    n = max(2,round((u1-nose-u0-.2)/.3))
    for s in (-1,1):
        for i in range(n):
            a, c = (u0+.18+(u1-nose-u0-.22)*(i+e)/n for e in (.12,.88))
            y = s*(b*.985+.008)
            q.face([(a,y,low),(c,y,low),(c,y,high),(a,y,high)][::-s],r.choice(('cool','honey','cool','cool','honey')))


def hajó(p, x, d, turn, L, hull, decks=1, flag=True, guests=8):
    """An excursion boat."""
    q, b = Telek(p,x,d,vízszint(x,d),turn), .1*L if decks > 1 else .14*L
    ring = törzs(q,L,b,((-.12,.72,None),(.1,.94,hull),(.26,1.,hull),(.36,1.03,'Festett fehér')))
    q.face(ring(.31,.98),'Deszka')
    z = .3
    for k in range(decks):
        fülke(q,-.4*L+.04*L*k,(.27-.07*k)*L,b*(.8-.07*k),z,.42,'Festett fehér')
        z += .46
    for s in (-1,1):
        for t in (.12,.24):
            q.tube((-.38*L,s*b*.72,z+t),(.1*L,s*b*.72,z+t),.01,'Festett fehér',n=3)
        for i in range(9):
            q.vertical((-.38+.06*i)*L,s*b*.72,z,z+.24,.009,'Festett fehér',n=3)
    fülke(q,.02*L,.02*L+.5,b*.46,z,.34,'Festett fehér',.16,.56)
    for i in range(guests):
        u, v = (-.34+.32*(i+.5)/guests)*L, .42*b*(-1)**i
        ember(q,u,v,z+.02,.36,r.choice(ruhák),r.choice(('39465a','6b5a48')))
    if decks > 1:
        # An awning over the open deck.
        for i in range(5):
            a, c = (-.4+.075*i)*L, (-.4+.075*(i+1))*L
            q.face([(a,-b*.78,z+.62),(c,-b*.78,z+.62),(c,0.,z+.72),(a,0.,z+.72)],('c9433a','Vakolat fehér')[i%2])
            q.face([(a,0.,z+.72),(c,0.,z+.72),(c,b*.78,z+.62),(a,b*.78,z+.62)],('c9433a','Vakolat fehér')[i%2])
        for u in (-.4,-.21,-.025):
            for s in (-1,1):
                q.vertical(u*L,s*b*.72,z,z+.64,.012,'Festett fehér',n=4)
    q.vertical(-.47*L,0,.34,1.02,.013,'Festett fehér',n=4)
    if flag:
        X, D, Z = q.local(-.47*L,0,1.)
        tricolour(f'Hajózászló {round(x)}',X,D,Z,.42,ZÁSZLÓ,turn+pi)
    return q


ZÁSZLÓ = ('c8342f','f4f0e6','3f7d4c')


def csónak(p, x, d, z, turn, L, hull, crew=0, tilt=0.):
    """An open rowing boat, afloat or on the sand."""
    q, b = Telek(p,x,d,z,turn), .16*L
    ring = törzs(q,L,b,((-.08,.6,None),(.06,.86,hull),(.18,1.,hull),(.205,1.06,'Deszka')),sheer=.3)
    q.face(ring(.05,.8),'Fa')
    for u in (-.26,-.02,.2):
        q.block(u*L,0,.13,.07*L,1.6*b,.025,'Deszka')
    for i in range(crew):
        ülő(q,(-.02,.24,-.28)[i]*L,0.,-.06,-pi/2 if i == 0 else pi/2,ruhák[(i*3+round(L*7))%len(ruhák)],h=.42)
    if crew:
        for s in (-1,1):
            q.tube((-.02*L+.06,s*.05,.34),(-.02*L+.2,s*(b+.42),.02),.011,'Deszka',n=4)
    else:
        for s in (-1,1):
            q.tube((-.3*L,s*.5*b,.18),(.28*L,s*.3*b,.17),.012,'Deszka',n=4)


def kajak(p, x, d, turn, tone, vests, hat='f3f0e6', L=1.28, bate=1):
    """A kayak with one paddler or a whole crew, blades in time."""
    q = Telek(p,x,d,vízszint(x,d),turn,1.1)
    n = len(vests)
    form = ((-.5,.02),(-.36,.05),(-.18,.085),(.04,.1),(.22,.08),(.38,.045),(.5,.012))
    def ring(k, z, sheer):
        side = [(u*L*(.9+.1*k),v*k,z+sheer*(2*u)**4) for u,v in form]
        return [(u,-v,w) for u,v,w in side]+[(u,v,w) for u,v,w in side[::-1]]
    rings(q,[ring(.7,-.05,.03),ring(1.,.03,.05),ring(1.,.055,.05)],tone,False)
    rings(q,[ring(1.,.055,.05),ring(.5,.09,.045),ring(.04,.1,.045)],'Vakolat fehér',False)
    for i,vest in enumerate(vests):
        c = -.03 if n == 1 else (i-(n-1)/2)*.56
        lathe(q,c+.02,0,[(.08,.075),(.125,.07),(.13,.045)],'Vas',9)
        q.vertical(c,0,.1,.33,.062,vest,.08,n=8)
        q.vertical(c+.005,0,.33,.44,.03,'c1845a',.042,n=7)
        lathe(q,c+.005,0,[(.4,.05),(.44,.052),(.485,.035),(.5,.006)],hat,9)
        lo, hi = (c+.18,-.44*bate,.06), (c+.1,.4*bate,.42)
        q.tube(lo,hi,.009,'Vas',n=4)
        for s,t in ((-1,.36),(1,.66)):
            hand = tuple(a+(b-a)*(t if bate > 0 else 1-t) for a,b in zip(lo,hi))
            q.tube((c,s*.07,.3),hand,.021,vest,.017,n=5)
        for (a,b,h),(e,f,g) in ((lo,hi),(hi,lo)):
            k = 1/hypot(e-a,f-b,g-h)
            u = tuple((m-o)*k*.17 for m,o in zip((a,b,h),(e,f,g)))
            for s in (1,-1):
                q.face([(a-.2*u[0],b-.2*u[1],h-.2*u[2]),(a+.4*u[0]+.045,b+.4*u[1],h+.4*u[2]),(a+u[0],b+u[1],h+u[2]),(a+.4*u[0]-.045,b+.4*u[1],h+.4*u[2])][::s],hat)


def sodor(p, x, d, turn, L, b, seed, reach=1.5, n=24):
    """The quiet wash behind a boat, on the water itself."""
    s_ = Random(seed)
    for i in range(n):
        t = i/n
        for s in (-1,1):
            u, v = -.5*L-reach*t-s_.uniform(0,.1), s*(b+.16*reach*t+s_.uniform(-.03,.03))
            a, w = s_.uniform(.05,.13)*(1.1-t)*reach**.5, s_.uniform(.008,.016)*(1.2-t)*reach
            pts = [(u+e*a,v+f*w-s*e*a*.16) for e,f in ((-1,-.5),(0,-1.),(1,0.),(0,1.),(-.8,.6))]
            line = [(x+m*cos(turn)-o*sin(turn),d+m*sin(turn)+o*cos(turn)) for m,o in pts]
            p.face([(e,f,vízszint(e,f)+.012) for e,f in line],'Hab')


def hattyú(p, x, d, turn, k=1.):
    q = Telek(p,x,d,vízszint(x,d)-.02,turn,k)
    rings(q,[[(u+a*cos(j*pi/5),b*sin(j*pi/5),h+.05*max(0.,-cos(j*pi/5))*(i > 1)) for j in range(10)] for i,(u,a,b,h) in enumerate(((0.,.18,.09,-.03),(0.,.25,.125,.06),(-.03,.23,.115,.13),(-.06,.13,.06,.18)))],'fbfaf5')
    q.tube((-.2,0,.12),(-.33,0,.19),.05,'fbfaf5',.01,n=6)
    neck = ((.19,.08),(.27,.19),(.25,.32),(.27,.41),(.33,.42))
    for (a,b),(c,e) in zip(neck,neck[1:]):
        q.tube((a,0,b),(c,0,e),.034,'fbfaf5',.03,n=7)
    q.tube((.33,0,.42),(.4,0,.395),.024,'e58a3c',.008,n=5)


def kacsa(p, x, d, turn, k=1., drake=True):
    q = Telek(p,x,d,vízszint(x,d)-.012,turn,k)
    body, back = ('b9b3a8','5e5347') if drake else ('8f7352','6f583e')
    rings(q,[[(u+a*cos(j*pi/4),b*sin(j*pi/4),h) for j in range(8)] for u,a,b,h in ((0.,.1,.05,-.02),(0.,.135,.068,.03),(-.012,.12,.058,.07),(-.02,.06,.03,.088))],body)
    q.tube((-.09,0,.05),(-.17,0,.085),.03,back,.008,n=5)
    q.tube((.08,0,.05),(.1,0,.115),.026,'eceae2' if drake else body,.022,n=6)
    lathe(q,.105,0,[(.1,.018),(.125,.034),(.155,.032),(.175,.008)],'2f6b4a' if drake else '7d6446',7)
    q.tube((.13,0,.135),(.175,0,.128),.014,'e0a93c',.008,n=4)


def vízen(x, t):
    """A point on the river, t metres off the beach at x."""
    return túl(x,-t)[:2]


def sárkányhajó(p, x, d, turn):
    """A dragon boat clearing the bathing floats. Paired paddlers take the stroke from the drum."""
    q = Telek(p,x,d,vízszint(x,d),turn)
    lacquer, gold, jade, ivory = 'b02b26','ffbf38','147875','ffefc6'
    length = 5.6
    ring = törzs(q,length,.324,((-.075,.76,None),(.087,.97,jade),(.157,1.,lacquer),
                                (.18,1.023,gold),(.198,1.,lacquer)),
                 form=((-.5,.12),(-.425,.63),(-.31,.92),(-.15,1.),(.14,1.),
                       (.31,.91),(.42,.6),(.5,.035)),sheer=.17)
    q.face(ring(.15,.98),'Fa')
    # Stagger the shoulders slightly along each bench.
    for i in range(8):
        u = (i-3.5)*.452
        q.block(u,0,.19,.095,.58,.028,'Deszka')
        for s in (-1,1):
            v = .147*s
            skin = bőrök[(i+s)%len(bőrök)]
            lean = .082+.014*sin(1.4*i+s)
            q.tube((u,v,.19),(u+lean,v,.402),.066,jade,.084,n=6)
            q.tube((u+.65*lean,v,.32),(u+lean,v,.403),.083,gold,.09,n=6)
            q.vertical(u+lean,v,.4,.498,.038,skin,.053,n=6)
            q.vertical(u+lean-.01,v,.48,.547,.069,ivory if i%2 else lacquer,.031,n=6)
            # The outer hand is down the shaft, with the inner hand across the chest.
            low, high = (u-.067,.51*s,.09), (u+.296,.25*s,.485)
            grip = tuple(a+.49*(b-a) for a,b in zip(low,high))
            for hand,side in ((grip,1),(high,-1)):
                q.tube((u+lean,v+s*side*.069,.383),hand,.026,skin,.018,n=5)
            q.tube(low,high,.012,'Vas',n=4)
            q.tube((u-.18,.59*s,-.045),low,.051,gold,.032,n=4)
            q.tube((u-.235,.61*s,.026),(u-.112,.536*s,.037),.009,'Hab',.026,n=4)
    # Drummer facing aft, red drum with a hide top, standing sweep at the stern.
    ülő(q,2.21,0,.052,-pi/2,lacquer,hat=gold,h=.49)
    lathe(q,1.92,0,[(.203,.102),(.389,.137),(.416,.142)],lacquer,10)
    q.vertical(1.92,0,.417,.44,.142,ivory,n=10)
    for s in (-1,1):
        q.tube((2.04,.053*s,.405),(1.908,.067*s,.505+s*.048),.012,'Fa',n=5)
    skin = bőrök[0]
    q.vertical(-2.18,0,.17,.41,.057,'39465a',n=6)
    q.vertical(-2.18,0,.41,.646,.077,lacquer,.095,n=6)
    q.vertical(-2.18,0,.646,.75,.06,skin,n=6)
    q.vertical(-2.18,0,.721,.783,.081,ivory,.041,n=7)
    q.tube((-2.18,-.051,.61),(-2.36,-.213,.484),.027,skin,n=5)
    q.tube((-2.17,.042,.583),(-2.52,-.172,.391),.025,skin,n=5)
    q.tube((-2.265,-.205,.54),(-3.017,-.16,.083),.019,'Fa',n=5)
    q.tube((-2.965,-.16,.12),(-3.26,-.15,-.041),.044,'Fa',.069,n=5)
    # Curled tail and upturned dragon head, with paired horns and a white jaw.
    q.tube((-2.68,0,.17),(-2.818,0,.376),.087,jade,.115,n=6)
    q.tube((-2.818,0,.376),(-3.046,0,.532),.126,gold,.007,n=6)
    q.tube((2.69,0,.18),(2.85,0,.57),.123,lacquer,.098,n=7)
    q.tube((2.75,0,.54),(3.122,0,.55),.135,gold,.092,n=7)
    q.tube((2.85,0,.45),(3.108,0,.423),.068,ivory,.041,n=5)
    for s in (-1,1):
        q.tube((2.855,.085*s,.605),(2.627,.164*s,.802),.044,lacquer,.005,n=5)
        q.tube((2.92,.078*s,.583),(2.91,.147*s,.593),.052,ivory,.043,n=7)
        q.tube((2.93,.141*s,.589),(2.93,.158*s,.589),.031,'Vas',n=6)
        q.tube((2.913,.09*s,.528),(2.67,.196*s,.413),.028,jade,.004,n=5)
    for u in (-2.55,2.52):
        q.vertical(u,0,.18,.615,.016,'Fa',n=5)
        lathe(q,u,0,[(.59,.04),(.645,.073),(.71,.055),(.726,.01)],'Lámpás',8)
        q.vertical(u,0,.716,.758,.075,lacquer,.031,n=7)
    sodor(p,x,d,turn,length,.29,63,2.41,30)
    return q


p = city_parts()
SÉTAHAJÓ = (6.24,-32.08,-.62)
hajó(p,*SÉTAHAJÓ,5.2,'3f77a8',1,guests=10)
sodor(p,*SÉTAHAJÓ,5.2,.42,9,3.32,39)
# Ships at the town quay: a floating restaurant above the bridge, two smaller ones below it.
for s,L,hull,decks in ((12.2,6.6,'2f4a5e',2),(-9.2,4.4,'8a3a32',1),(-27.,3.8,'3f6a58',1)):
    x, d, a = jobb.at(KAPU+s,-.52-(.1*L if decks > 1 else .14*L))
    q = hajó(p,x,d,a,L,hull,decks,guests=6)
    X, D, A = jobb.at(KAPU+s-.6,1.)
    g = Telek(p,x,d,VÍZ,a)
    g.tube((-.6,.1*L,.42),(-.6,.1*L+1.7,.6),.03,'Deszka',n=4)
    g.tube((-.3,.1*L,.42),(-.3,.1*L+1.7,.6),.03,'Deszka',n=4)
    g.face([(-.62,.1*L,.45),(-.28,.1*L,.45),(-.28,.1*L+1.7,.63),(-.62,.1*L+1.7,.63)],'Deszka')
p.draw('Hajók',0,0,0)

p = city_parts()
for x,d,turn,c,v,h,b in ((9.6,-37.6,2.38,'d9482f',('e8b23a',),'f3f0e6',1),(12.6,-41.2,2.3,'3a78b0',('d9482f',),'e8b23a',-1),(-.46,-22.43,-.91,'e8b23a',('3a78b0',),'d9482f',1),(-8.6,-17.5,2.2,'4f9a5e',('e8622f',),'f3f0e6',-1),
                          (-8.7,-13.1,2.2,'d9482f',('3f7d4c','c8342f','f4f0e6','3f7d4c'),'f3f0e6',1),(-15.4,-6.4,-1.1,'e8b23a',('d9482f',),'f3f0e6',1),(17.6,-37.4,2.7,'f4f0e6',('3a78b0','e8b23a'),'d9482f',1),(-20.4,4.,-1.4,'d9482f',('4f9a5e',),'f3f0e6',1)):
    L = 1.28+.62*(len(v)-1)
    kajak(p,x,d,turn,c,v,h,L,b)
    sodor(p,x,d,turn,1.1*L,.06,round(10*x+99),1.3)
for x,t,turn,k in ((-7.7,1.7,2.3,1.15),(-6.9,2.2,2.7,1.1),(7.1,2.6,.6,1.2),(7.9,2.9,.2,1.1),(20.4,1.6,2.,1.2)):
    hattyú(p,*vízen(x,t),turn,k)
for x,t,turn,n in ((-9.2,1.4,2.4,4),(6.5,3.9,.3,4),(14.4,3.4,2.8,5),(-13.6,1.6,2.,4),(1.9,5.2,2.6,3)):
    x, d = vízen(x,t)
    for i in range(n):
        a, b = x-.34*i*cos(turn)+r.uniform(-.14,.14), d-.34*i*sin(turn)+r.uniform(-.2,.2)
        kacsa(p,a,b,turn+r.uniform(-.3,.3),1.3 if i < 2 else r.uniform(.8,1.2),i%2 == 0)
for x,t,turn,L,c,crew in ((15.6,6.2,.4,1.6,'8a5a3a',2),(-11.4,3.8,-1.,1.5,'4f7f8c',1)):
    x, d = vízen(x,t)
    csónak(p,x,d,vízszint(x,d),turn,L,c,crew)
    sodor(p,x,d,turn,L,.14,5,1.)
for i in range(26):
    # The line of floats round the bathing water.
    x, d = vízen(-6.6+.92*i,4.4+.3*sin(.9*i))
    lathe(p,x,d,[(vízszint(x,d)-.05,.03),(vízszint(x,d)+.01,.085),(vízszint(x,d)+.08,.07),(vízszint(x,d)+.115,.015)],'e8622f' if i%2 else 'Vakolat fehér',8)
p.draw('Kajakok és hattyúk',0,0,0)
p = city_parts()
SÁRKÁNY = sárkányhajó(p,-.86,-25.85,-.71)
p.draw('Sárkányhajó',0,0,0)


# --- The jetty, and what stands on the beach and the lawn -------------------------------------------------------------------

p = city_parts()
MÓLÓ = 5.
x0, d0, a = túl(MÓLÓ,1.1)
q = Telek(p,x0,d0,0.,a)          # v runs out over the water
for i in range(34):
    q.block(0.,.155*i,-1.02,.92,.135,.035,'Deszka' if i%4 else 'Fa')
for i in range(20):
    q.block(-1.42+.15*i,5.7,-1.02,.135,.95,.035,'Deszka' if i%4 else 'Fa')
for v in (.4,1.8,3.2,4.6):
    for s in (-1,1):
        q.vertical(s*.42,v,-2.1,-.8,.045,'Fa',n=6)
for u in (-1.36,-.1,1.36):
    for v in (5.28,6.12):
        q.vertical(u,v,-2.3,-.78,.05,'Fa',n=6)
for s in (-1,1):
    q.tube((1.42,5.5+.3*s*.5,-1.6),(1.42,5.5+.3*s*.5,-.72),.014,'zinc',n=4)
for i in range(4):
    q.tube((1.42,5.35,-1.42+.17*i),(1.42,5.65,-1.42+.17*i),.011,'zinc',n=3)
for u,v,t,c in ((-.95,1.9,1.72,'3f7f9a'),(-1.05,3.6,1.5,'c9433a'),(1.1,2.6,1.45,'e0a53a'),(1.05,4.2,1.65,'4f9a6a')):
    x, d, _ = q.local(u,v)
    csónak(p,x,d,vízszint(x,d),a+t,1.5,c)
for u,v,t,c in ((-2.2,5.2,.3,'e8622f'),(2.3,5.7,-.2,'f0b93a'),(2.4,4.3,.1,'2f8f96')):
    # Pedal boats: two floats, a seat for two and a sun roof.
    x, d, _ = q.local(u,v)
    b = Telek(p,x,d,vízszint(x,d),a+t+pi/2)
    for s in (-1,1):
        törzs(Telek(b,0.,s*.23,0.),1.25,.085,((-.06,.6,None),(.06,1.,c),(.13,.9,'Festett fehér')),sheer=.5)
    b.block(-.05,0,.15,.8,.44,.03,'Festett fehér')
    for s in (-1,1):
        b.block(-.16,s*.12,.23,.18,.19,.12,c)
        b.block(-.27,s*.12,.34,.04,.19,.22,c)
        b.vertical(-.3,s*.22,.15,.78,.012,'zinc',n=4)
        b.vertical(.12,s*.22,.15,.78,.012,'zinc',n=4)
    b.block(-.09,0,.79,.62,.56,.03,c)
for i,(u,v) in enumerate(((.2,5.9),(-1.1,5.6),(-.2,3.1),(.15,1.5))):
    x, d, _ = q.local(u,v)
    fürdőző(p,x,d,-1.,.46,fürdőruhák[(2*i+1)%7],i+2,1.2*i)
p.draw('Csónakmóló',0,0,0)

p = city_parts()
for i,(x,t,turn,L,c) in enumerate(((-4.6,3.9,.2,1.6,'4f9a6a'),(-9.8,1.5,.9,1.7,'8a5a3a'),(-9.1,1.9,1.,1.6,'3f7f9a'),(19.,4.7,.3,1.6,'c9433a'))):
    x, d, z, a = fövény(x,t)
    csónak(p,x,d,z+.06,a+turn,L,c)
for i,(x,t,c) in enumerate(((6.9,1.5,'e8b23a'),(7.2,1.75,'d9482f'),(7.5,2.,'3a78b0'),(7.8,2.25,'4f9a5e'))):
    # Hired kayaks lie side by side on the sand.
    x, d, z, a = fövény(x,t)
    q = Telek(p,x,d,z+.05,a+pi/2+.15,1.1)
    form = ((-.64,.02),(-.46,.05),(-.22,.09),(.05,.105),(.28,.085),(.48,.05),(.64,.012))
    def ring(k, w):
        side = [(u*(.9+.1*k),v*k,w+.05*(u/.64)**2) for u,v in form]
        return [(u,-v,h) for u,v,h in side]+[(u,v,h) for u,v,h in side[::-1]]
    rings(q,[ring(.7,-.05),ring(1.,.03),ring(1.,.055)],c,False)
    rings(q,[ring(1.,.055),ring(.5,.09),ring(.04,.1)],'Vakolat fehér',False)
    q.face([(.16*cos(tau*e/10)-.02,.06*sin(tau*e/10),.104) for e in range(10)],'Vas')
# The life guard's chair with its flag.
x, d, z, a = fövény(-.9,1.6)
q = Telek(p,x,d,z,a+pi)
for u in (-1,1):
    for v in (-1,1):
        q.tube((u*.3,v*.3,-.1),(u*.2,v*.2,.98),.03,'Festett fehér',n=5)
    for h in (.32,.64):
        q.tube((u*.27,-.27,h),(u*.27,.27,h),.018,'Festett fehér',n=4)
for h in (.18,.36,.54,.72,.9):
    q.tube((-.26+.07*h,-.29+.07*h,h),(.26-.07*h,-.29+.07*h,h),.018,'Festett fehér',n=4)
q.block(0,0,.99,.56,.56,.04,'c9433a')
q.block(0,.24,1.18,.5,.04,.34,'c9433a')
for u in (-1,1):
    q.vertical(u*.24,.25,1.,1.72,.016,'Festett fehér',n=4)
    q.vertical(u*.24,-.2,1.,1.72,.016,'Festett fehér',n=4)
q.face([(-.36,-.36,1.68),(.36,-.36,1.68),(.36,0.,1.84),(-.36,0.,1.84)],'c9433a')
q.face([(-.36,0.,1.84),(.36,0.,1.84),(.36,.38,1.68),(-.36,.38,1.68)],'Vakolat fehér')
ülő(q,0,.06,.8,0.,'c9433a','c9433a',h=.44,bench=.21)
# Sandcastle and its builders.
x, d, z, a = fövény(9.7,1.05)
q = Telek(p,x,d,z,.4)
for u,v,h,k in ((0.,0.,.42,.13),(-.26,-.12,.26,.09),(.26,-.1,.27,.09),(-.24,.2,.25,.09),(.25,.22,.24,.085)):
    lathe(q,u,v,[(-.05,k*1.35),(h,k),(h+.01,k*1.2),(h+.05,k*1.2),(h+.18,.01)],'Nedves homok',9)
for u0,v0,u1,v1 in ((-.26,-.12,.26,-.1),(.26,-.1,.25,.22),(.25,.22,-.24,.2),(-.24,.2,-.26,-.12)):
    q.tube((u0,v0,.04),(u1,v1,.04),.07,'Nedves homok',n=6)
q.vertical(0,0,.58,.76,.006,'Fa',n=3)
q.face([(0.,0.,.75),(.12,0.,.71),(0.,0.,.67)],'c9433a')
q.face([(0.,0.,.67),(.12,0.,.71),(0.,0.,.75)],'c9433a')
for i,(u,v) in enumerate(((-.6,.1),(.55,-.3),(.2,.6))):
    ülő(q,u,v,0.,atan2(v,u)-pi/2,fürdőruhák[i+1],bőrök[i],h=.32,bench=.03)
p.draw('Strandélet',0,0,0)

# The pool of the baths, its loungers, and tents under the trees.
p = city_parts()
MX, MD, MT = -14.6, -51.2, .1
q = Telek(p,MX,MD,0.,MT)
w, l, z = 2.9, 1.35, föld(MX,MD)+.1
for s in (-1,1):
    hasáb(q,-w-.5,w+.5,*sorted((s*l,s*(l+.5))),z-.6,z,'Mészkő')
    hasáb(q,*sorted((s*w,s*(w+.5))),-l,l,z-.6,z,'Mészkő')
q.face([(-w,-l,z-.09),(w,-l,z-.09),(w,l,z-.09),(-w,l,z-.09)],'Medence')
for s in (-1,1):
    e, g = w-.014, l-.014
    q.face([(s*e,-g,z-.3),(s*e,g,z-.3),(s*e,g,z-.012),(s*e,-g,z-.012)][::-s],'9ad3d6')
    q.face([(-e,s*g,z-.3),(e,s*g,z-.3),(e,s*g,z-.012),(-e,s*g,z-.012)][::s],'9ad3d6')
for i,(u,v) in enumerate(((-1.9,.3),(-.8,-.5),(.5,.4),(1.4,-.2),(2.2,.6))):
    q.vertical(u,v,z-.12,z+.08,.06,bőrök[i%4],.075,n=7)
    lathe(q,u,v,[(z+.08,.03),(z+.11,.052),(z+.17,.05),(z+.2,.015)],('3b2c25','c9a279','c9433a')[i%3],8)
for i in range(6):
    u, s = -2.6+1.04*i, (-1)**i
    f = Telek(q,u,-l-1.05,z-.12,pi/2+.1*s)
    f.block(0,0,.13,.62,.27,.04,'Festett fehér')
    f.face([(.3,-.13,.15),(.62,-.13,.36),(.62,.13,.36),(.3,.13,.15)][::-1],'Festett fehér')
    f.face([(.3,-.13,.15),(.62,-.13,.36),(.62,.13,.36),(.3,.13,.15)],'Festett fehér')
    for e in (-.24,.24):
        f.block(e,0,.06,.04,.24,.13,'Festett fehér')
    if i%2 == 0:
        f.face([(-.28,-.1,.156),(.28,-.1,.156),(.28,.1,.156),(-.28,.1,.156)],('d8432f','2f8f96','f0b93a')[i//2])
for i,(u,c) in enumerate(((-2.1,0),(0.,2),(2.1,1))):
    x, d, _ = q.local(u,l+1.)
    napernyő(p,x,d,föld(x,d),*ernyők[c],.66,1.06)
for i,(x,d,turn,c) in enumerate(((-10.7,-53.4,.5,'e8622f'),(-9.1,-54.9,-.2,'3f8f9a'),(-11.8,-55.4,.9,'e0a53a'),(-7.2,-55.9,.3,'5b83c6'),(-9.8,-51.9,-.5,'6a9a4f'))):
    # Dome tents, one half open.
    q = Telek(p,x,d,föld(x,d)-.02,turn)
    prof = [(.0,.62),(.2,.58),(.4,.45),(.54,.27),(.6,.08)]
    for k in range(10):
        for (z0,r0),(z1,r1) in zip(prof,prof[1:]):
            a0, a1 = tau*k/10, tau*(k+1)/10
            m = 'smoke' if k == 7 and z0 < .4 else c if k%5 else 'Vakolat fehér'
            q.face([(r0*cos(a0),.85*r0*sin(a0),z0),(r0*cos(a1),.85*r0*sin(a1),z0),(r1*cos(a1),.85*r1*sin(a1),z1),(r1*cos(a0),.85*r1*sin(a0),z1)],m)
    q.face([(.08*cos(tau*k/10),.068*sin(tau*k/10),.6) for k in range(10)],c)
p.draw('Medence és sátrak',0,0,0)


# --- Life in the town -------------------------------------------------------------------------------------------------------

group('22  •  Városi élet')
p = city_parts()
r = Random(1996)
for i in range(-6,34):
    # Traffic on the road along the river, in two lanes.
    way = i%2
    s = KAPU-26.+1.75*i+r.uniform(-.4,.4)
    if abs(s-KAPU) < 1.2 or r.random() < .12:
        continue
    x, d, a = jobb.at(s,7.18 if way else 6.3)
    if i in (9,25):
        busz(p,x,d,.001+talaj(d),a+pi*way,*(('f2ede0','b23a2e') if way else ('eef1ee','3f77a8')))
    elif i not in (10,8,24,26):
        autó(p,x,d,.001+talaj(d),a+pi*way,fények[r.randrange(10)])
for i,út in enumerate(utcák):
    s = r.uniform(1.,2.) if i else 5.2
    while s < út.s[-1]-1.:
        way = r.random() < .5
        x, d, a = út.at(s,.29 if way else -.29)
        if abs(x) < 23. and d < 17.:
            autó(p,x,d,.004*i+.006,a+pi*way,fények[r.randrange(10)])
        s += r.uniform(1.5,3.4)
p.draw('Forgalom',0,0,0)

p = city_parts()
for i,s in enumerate((-20.,-17.2,-13.6,-9.6,-5.6,4.6,8.9,13.,17.5,22.,26.4)):
    x, d, a = jobb.at(KAPU+s,4.35)
    pad(p,x,d,.002,a)
    if i%2 == 0:
        ülő(p,x-.12*cos(a),d-.12*sin(a),0.,a,r.choice(ruhák),h=.4,bench=.18)
        ülő(p,x+.14*cos(a),d+.14*sin(a),0.,a,r.choice(ruhák),h=.4,bench=.18)
for i,(s,k) in enumerate(((-18.6,1),(-15.,2),(-12.,3),(-10.2,1),(-7.6,2),(-3.6,3),(3.6,2),(5.4,3),(6.8,1),(9.6,2),(10.8,3),(14.2,2),(16.,1),(19.4,3),(21.2,2),(24.,1),(-6.4,4),(12.,4),(8.,4))):
    # People sit on the steps above the river.
    o = ALSÓ+(FELSŐ-ALSÓ)*(k+.62)/FOK
    x, d, a = jobb.at(KAPU+s,o)
    for j in range(r.choice((1,2,2,3))):
        ülő(p,x+.2*j*cos(a),d+.2*j*sin(a),RAKPART-RAKPART*(k+1)/FOK,a,r.choice(ruhák),r.choice(('39465a','6b5a48','8a7a62')),h=.4,bench=.0)
for i,(s,way,shirt) in enumerate(((-19.4,0,'e2ad55'),(-14.4,1,'3f6a8f'),(-8.4,0,'d9482f'),(6.4,1,'eff0ea'),(11.4,0,'5e7f63'),(18.4,1,'8d5f86'),(24.6,0,'d9835a'))):
    x, d, a = jobb.at(KAPU+s,5.55 if way else 4.0)
    kerékpáros(p,x,d,.002,a+pi*way,shirt,1.)
for i,(line,s,o,way) in enumerate(((út1,5.,.1,0),(út1,14.6,-.2,1),(út2,3.4,0.,0),(út3,9.4,.1,1))):
    x, d, a = line.at(s,o)
    kerékpáros(p,x,d,föld(x,d)+.03,a+pi*way,ruhák[(3*i+2)%10],1.05)
p.draw('Padok és kerékpárok',0,0,0)

séta = []
for i in range(46):
    s, o = KAPU+r.uniform(-26.,31.), r.choice((4.1,4.5,5.4,8.1,8.7,8.4))
    if abs(s-KAPU) > 1.3:
        x, d, _ = jobb.at(s,o+r.uniform(-.12,.12))
        séta.append((x,d,talaj(d)+.002,r.choice((1,2,2,3))))
for i in range(30):
    x, d, _ = jobb.at(KAPU+r.uniform(-24.,30.),r.uniform(1.15,2.2))
    séta.append((x,d,RAKPART+talaj(d)+.002,r.choice((1,2,2,3))))
strollers('Sétálók • rakpart',31,séta,ruhák,.36)
tér = [(x,d,.002,n) for x,d,n in ((4.6,-9.9,3),(5.5,-10.9,2),(3.9,-7.,2),(6.6,-11.7,2),(2.,-7.2,2),(1.95,2.2,1),(-5.4,-2.4,2),(-6.6,-.6,3),(8.6,-10.9,2),(13.1,-16.1,3),(14.6,-16.9,2),(16.4,-16.7,3),(17.4,-15.6,2),(10.4,-16.1,2),
                                   (4.15,-3.5,2),(5.4,-3.5,2),(7.4,-4.1,3),(10.2,-4.9,2),(5.,.6,2),(4.75,3.4,2),(7.4,4.9,2),(3.2,8.9,2),(6.9,10.6,2),(5.4,10.6,2),(7.4,16.4,2),(12.3,-7.,2),(15.8,-6.4,2),(19.2,-7.2,2))]
strollers('Sétálók • belváros',32,tér,ruhák,.34)
part_ = [(*út1.at(s,o)[:2],0.,n) for s,o,n in ((2.4,.2,2),(8.6,-.2,2),(11.6,.2,3),(17.4,0.,2),(22.,.1,1))]+[(*út2.at(s,o)[:2],0.,n) for s,o,n in ((1.4,.2,2),(5.6,-.2,2),(9.,.2,1))]+[(*út3.at(s,o)[:2],0.,n) for s,o,n in ((5.,.1,2),(12.6,-.1,2))]
strollers('Sétálók • Újszeged',33,part_,ruhák,.42,ground=lambda x,d,z: föld(x,d)+.03)
sor_ = []
for x in (-10.4,-7.2,-4.8,-2.4,1.2,4.4,7.8,12.2,15.6,18.2):
    a, b, z, _ = fövény(x,homokpart(x)+.2)
    sor_.append((a,b,z+.07,r.choice((1,2,2))))
strollers('Sétálók • fövény',34,sor_,ruhák,.42)

# Stalls with striped awnings on the lower quay, where the town cooks its fish soup every September.
p = city_parts()
csíkok = (('c9433a','Vakolat fehér'),('3f7f9a','Vakolat fehér'),('e0a53a','f7efdc'),('4f8a5f','Vakolat fehér'))
for i,s in enumerate((-17.6,-15.9,-14.2,5.6,7.2,18.6,20.2,21.8,23.4)):
    x, d, a = jobb.at(KAPU+s,2.02)
    q = Telek(p,x,d,RAKPART,a)
    m, k = csíkok[i%4]
    for u in (-.52,.52):
        for v,h in ((-.32,.72),(.34,.86)):
            q.vertical(u,v,0.,h,.018,'Fa',n=4)
    q.block(0,-.22,.2,1.02,.28,.4,'Deszka')
    q.block(0,.34,.42,1.04,.03,.84,k)
    for j in range(6):
        a0, a1 = -.6+.2*j, -.6+.2*(j+1)
        c = m if j%2 else k
        q.face([(a0,-.5,.66),(a1,-.5,.66),(a1,.4,.92),(a0,.4,.92)],c)
        q.face([(a0,-.5,.57),(a1,-.5,.57),(a1,-.5,.66),(a0,-.5,.66)],c)
    for j in range(7):
        q.block(-.42+.14*j,-.22+.05*(-1)**j,.43,.1,.09,.06,r.choice(('c9261c','e0a53a','5c8839','f0e3c4','d9835a')))
    ember(q,.12,.12,0.,.38,r.choice(ruhák),hat=None)
p.draw('Vásári bódék',0,0,0)

# Flags of the country at the head of the bridge, by the museum and on the beach.
p = city_parts()
for i,(x,d,z,h,w) in enumerate(((*jobb.at(KAPU-2.2,4.3)[:2],0.,2.9,.92),(*jobb.at(KAPU+2.4,4.3)[:2],0.,2.9,.92),(8.75,-11.7,0.,2.7,.85),(-6.05,-47.75,föld(-6.05,-47.75),2.5,.8))):
    p.vertical(x,d,z,z+h,.022,'Festett fehér',.014,6)
    lathe(p,x,d,[(z+h-.01,.02),(z+h+.03,.04),(z+h+.08,.03),(z+h+.1,.006)],'Arany',7)
    tricolour(f'Zászló {i+1}',x+.02,d,z+h-.05,w,ZÁSZLÓ,.18)
p.draw('Zászlórudak',0,0,0)


# --- Light --------------------------------------------------------------------------------------------------------------------

group('23  •  Fények')
p = city_parts()
RAKLÁMPA = (-25.8,-21.3,-16.9,-12.5,-8.1,-3.75,3.1,6.6,11.,15.4,19.8,24.2,28.6)
for s in RAKLÁMPA:
    x, d, a = jobb.at(KAPU+s,4.05)
    lámpaoszlop(p,x,d,talaj(d),1.3,a,2)
for s in (-30.4,-35.,-39.6,-44.):
    x, d, a = jobb.at(KAPU+s,4.05)
    lámpaoszlop(p,x,d,talaj(d),1.2*city.size(d),a,2)
UTCAI = [(0,.7,-.95),(0,6.6,.95),(0,13.,.95),(0,19.6,-.95),(1,4.4,-.9),(1,9.4,-.9),(1,15.,-.9),(1,20.,-.9),(2,5.4,.9),(3,4.6,.9),(3,10.6,.9),(3,16.,.9)]
for i,s,o in UTCAI:
    x, d, a = utcák[i].at(s,o)
    lámpaoszlop(p,x,d,talaj(d),1.25,a,1)
for x,d in ((3.3,-7.4),(12.9,-16.6),(17.9,-16.2),(-5.6,-1.3),(-7.4,1.6)):
    lámpaoszlop(p,x,d,0.,1.2,.3,1)
STRANDLÁMPA = [(x,*fövény(x,homokpart(x)+.95)[:3]) for x in (-9.,-3.2,1.8,8.6,17.,20.)]
for _,x,d,z in STRANDLÁMPA:
    lámpaoszlop(p,x,d,z,1.3,.2,1)
KERTI = [(*út1.at(s,.8)[:2],0) for s in (4.,11.4,19.)]+[(*út2.at(s,-.85)[:2],0) for s in (4.6,)]+[(*út3.at(s,.75)[:2],0) for s in (8.,16.)]
for x,d,_ in KERTI:
    lámpaoszlop(p,x,d,föld(x,d),1.3,.3,1)
# Strings of bulbs above the terrace.
izzó = [(-6.9,-49.6,.0),(-4.1,-49.4,0.),(-1.3,-49.6,0.),(1.2,-50.4,0.),(3.4,-50.4,0.)]
for x,d,_ in izzó:
    p.vertical(x,d,föld(x,d),föld(x,d)+1.62,.02,'Fa',.016,5)
for (x0,d0,_),(x1,d1,_) in zip(izzó,izzó[1:]):
    for i in range(8):
        t, e = i/8, (i+1)/8
        a, b = (( x0+(x1-x0)*k,d0+(d1-d0)*k,föld(x0,d0)+1.6-.9*k*(1-k)) for k in (t,e))
        p.tube(a,b,.006,'Vas',n=3)
        lathe(p,a[0],a[1],[(a[2]-.075,.008),(a[2]-.045,.026),(a[2]-.01,.012)],'Lámpás',6)
p.draw('Lámpaoszlopok',0,0,0)


def fény(name, x, d, z, watts, tint='ffc47c', size=.1):
    # The lanterns themselves glow and shine in the river, the lamps in them need not.
    ob = lamp(name,xyz(x,d,z),watts,size,tint)
    ob.visible_glossy = False
    return ob


def reflektor(x, d, z, watts, goal, size=.3, tint='ffd2a0'):
    lamp('Reflektor',xyz(x,d,z),watts,size,tint,xyz(*goal)).visible_glossy = False


for s in RAKLÁMPA[1:-1]:
    x, d, _ = jobb.at(KAPU+s,3.95)
    fény('Rakpart • lámpa',x,d,1.5,56.)
for s in (0.,3.7,9.1,13.9,18.1,23.3):
    fény('Híd • kandeláber',*híd_.local(-s,-.7,pálya(s)+1.5),40.,'ffd09a')
for i,s,o in UTCAI[:10]:
    if i < 3:
        x, d, _ = utcák[i].at(s,o*.86)
        fény('Utca • lámpa',x,d,1.4,38.)
for _,x,d,z in STRANDLÁMPA[:5]:
    fény('Fövény • lámpa',x,d,z+1.5,40.)
for x,d,_ in (KERTI[1],KERTI[3],KERTI[4]):
    fény('Kert • lámpa',x,d,föld(x,d)+1.5,40.)
for x,d in ((-4.,-49.4),(.0,-50.2)):
    fény('Terasz • izzók',x,d,föld(x,d)+1.45,34.,'ffbf74',.2)
fény('Tornác',CSÁRDA[0]+.1,CSÁRDA[1]-1.25,föld(*CSÁRDA)+.72,12.,'ffb468',.2)
for x,d,_ in BOGRÁCS:
    fény('Parázs',x,d-.1,föld(x,d)+.2,9.,'ff8a3c',.1)
# The Votive Church: its choir from the green, towers and dome from the roofs.
def dompont(u, v, z):
    c, s = cos(DT), sin(DT)
    return DÓM[0]+c*u-s*v, DÓM[1]+s*u+c*v, z
for u,v,z,w,goal in ((-2.6,-6.6,.15,64.,(-1.2,-3.,2.2)),(2.7,-6.4,.15,64.,(1.2,-3.,2.2)),(-4.9,-2.6,.15,60.,(-2.9,0.,3.)),(4.9,-2.7,.15,60.,(2.9,0.,3.)),
                    (-1.9,-1.5,3.9,30.,(-.4,-.6,6.)),(1.9,-1.5,3.9,30.,(.4,-.6,6.)),(-2.3,1.,4.8,74.,(-2.2,4.6,7.6)),(2.3,1.,4.8,74.,(2.2,4.6,7.6)),(-5.2,2.4,.2,56.,(-2.6,5.,5.6)),(5.4,2.2,3.,60.,(2.6,5.,6.4))):
    reflektor(*dompont(u,v,z),w,dompont(*goal),.4)
for x,d,z,w,goal in ((4.35,-11.3,.12,34.,(6.2,-8.9,1.6)),(8.6,-11.9,.12,26.,(8.2,-9.,1.4)),(13.4,-17.6,.12,40.,(14.9,-14.2,1.6)),(16.9,-17.8,.12,40.,(15.6,-14.2,1.6)),(1.9,4.3,.12,18.,(3.1,6.2,2.))):
    reflektor(x,d,z,w,goal,.4)
# The arches of the bridge are lit from the piers.
for s,w in ((6.4,34.),(11.5,30.),(16.,28.)):
    reflektor(*híd_.local(-s,-2.7,-1.15),w,híd_.local(-s,-.7,pálya(s)-.3),.8,'ffe0b4')
fény('Medence',MX,MD,föld(MX,MD)+.4,26.,'8fe6ea',.5)
x, d, _ = SÉTAHAJÓ
fény('Hajó',x-.4,d-.1,VÍZ+1.25,14.,'ffd9a0')
for u in (-2.55,2.52):
    fény('Sárkányhajó',*SÁRKÁNY.local(u,-.08,.705),4.6,'ffb364',.14)
x, d, _ = jobb.at(KAPU+12.,-1.6)
fény('Étteremhajó',x,d,VÍZ+1.75,18.,'ffd9a0')

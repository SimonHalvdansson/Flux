"""Rostock. Warnemünde from above the Baltic, looking due south (bearing 180 degrees): west, the resort and the evening sun are on the right,
the port and the power station on the left, the Hanseatic city stands eleven kilometres up the Warnow in the middle.

Liberties: distances shrink towards the horizon. The Alter Strom runs slantwise to show the gables of its captains' houses, the cruise ship lies
on the inner side of its pier, and shipyard, port and old town stand closer together than they do."""
from math import atan2, ceil, cos, degrees, exp, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from city_kit import city_bond, city_pantiles, city_paving
from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, moments, sunrise, sunset

pitch, target = 14., 3.2
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
KANTE, FERNE, skyline = 3., 100., .418         # the land is level up to KANTE and meets the skyline at FERNE


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Putz weiß','f4efe4','d9d0c0'), ('Putz creme','ecdcb8','cfb88a'), ('Putz gelb','e9c884','c79f58'), ('Putz blau','b4cbd8','8caabb'), ('Putz rosa','e4bda4','c0937a'),
        ('Putz grün','c2cdb0','98a583'), ('Putz grau','c8c6bf','a09d97'), ('Klinker','a8573f','7f3f2d'), ('Klinker hell','c58e5e','9c6a41'), ('Klinker dunkel','7d4636','57302a'),
        ('Gesims','ddd5c6','b3a994'), ('Rahmen','f7f3ea','dcd5c6'), ('Beton','c8c4ba','98938a'), ('Granit','b8ada0','8b8276'), ('Kaimauer','94897c','655c52'), ('Spundwand','7c5a48','503a31'),
        ('Pflaster','c9bca8','a89a86'), ('Platten','ddd2bd','baad96'), ('Asphalt','70727a','53545c'), ('Kies','c3b69f','9a8d78'), ('Rasen','7f9e52','58763a'), ('Düne','b9b27f','8b9360'),
        ('Steg','c0a883','93795a'), ('Eiche','b3835c','83593c'), ('Holz','8a6246','5c3e2c'), ('Rinde','75604c','4d3e30'), ('Korb','d0a868','a67c42'), ('Findling','9d958b','6f685f'), ('Teerpappe','61646b','45474e'),
        ('Hallenblech','dfe4e6','b7bfc4'), ('Hallenblau','7d9fb8','5a7c96'), ('Grundierung','a5523c','7c3828'), ('Schüttgut','6a5f58','48403b')):
    surface(name,tone,.78,texture=(shade,(2.5,2.8,3.1),.012))
for name in ('Klinker','Klinker hell','Klinker dunkel'):
    city_bond(material(name))
city_paving(material('Platten'),.62,.62,radians(8.))
for name,tone,shade in (('Pfannen rot','c1583b','96402b'), ('Pfannen hell','d06a45','a54c30'), ('Pfannen braun','94503c','6d3829'), ('Schiefer','5f6771','444b54')):
    city_pantiles(name,tone,shade)
for name,tone in (
        ('Marinegrau','a9b3b9'), ('Marinegrau dunkel','75828b'), ('Weiß','fbf9f3'), ('Rot','cb3429'), ('Blau','2a62a6'), ('Hellblau','6aa9cf'), ('Nachtblau','1f3560'), ('Grün','2f8159'), ('Gelb','f3bf3a'), ('Orange','ea752c'), ('Schwarz','26272c'),
        ('Unterwasser','8f3b2e'), ('Ocker','dba84f'), ('Segeltuch','f7f1e3'), ('Lohe','a4502f'), ('Haut','dba078'), ('Haut hell','efc0a0'), ('Haut dunkel','a46d4a'), ('Haar','3a2a22'), ('Haar blond','b28f5c'),
        ('Gummi','2a2a2e'), ('Tür','4c3a30'), ('Lila','9d8fc4'), ('Rosa','dc6a8b'), ('Türkis','3fb3ae'), ('Glasurgrün','1d4a3c'), ('Kranblau','2f74b8'), ('Kranblau dunkel','235a94'), ('Krangelb','e9b52f')):
    surface(name,tone,.5)
surface('Glasur','fbfaf5',.3,texture=('e9e6dc',(1.6,1.6,5.),.004))              # the white glazed facing of the lighthouse
surface('Schale','f6f3ec',.55,texture=('dfd9cc',(1.2,1.2,1.2),.006))
surface('Eisen','2e3335',.42,.4)
surface('Edelstahl','c3c9cb',.25,.7)
surface('Zink','a6afb2',.45,.4,texture=('7c878a',(2.,2.,2.),.006))
surface('Kupfer','6fae97',.6,texture=('4c8a74',(2.,2.,2.),.01))
surface('Gold','e2b13e',.3,.75)
surface('Glas','2f4756',.18,.3)
surface('Glasdach','a9c3cb',.16,.25)
surface('Laterne','ffd693',.32,glow=6.)
surface('Weißlicht','fff0c8',.3,glow=8.)
surface('Rotlicht','ff3a2c',.32,glow=6.)
surface('Grünlicht','36e79a',.32,glow=5.)
surface('Leuchtfeuer','fff3cf',.2,glow=26.)


def leuchten(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


fenster = []
for i,(base,shade,tint,gain) in enumerate((
        ('4d6a7e','2d4154','986549',.02), ('5c6f7d','323b4a','c78747',.05), ('465d70','293240','ffc065',.6),
        ('4a4b50','232329','ffbe73',1.6), ('564a43','2a2327','ef9340',1.25), ('625c5b','2b2a32','ffcf8c',2.))):
    fenster.append('Fenster %d'%i)
    surface(fenster[-1],base,.24,.2,(shade,(6.,6.,2.),.001))
    leuchten(fenster[-1],tint,gain,(.5,.02,.5,.95,1.05))

for family,tones in (
        ('Linde',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Buche',('28452c','365734','486b3a','5f8143','779650','92ab5e','aebf72')),
        ('Kiefer',('26402f','325039','426347','557653','6d8c60','87a16f','a3b684')),
        ('Strauch',('3c5733','4f6d3a','648343','7c994f','96ac5f','b0bf74','c9cf8d')),
        ('Strandhafer',('6f8050','84935b','98a467','adb377','c1c089','d3cc9c','e2d9b0'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('c33d5e','f2b63c','8d8fd0','f0e6d2','e08aa8')):
    foliage('Blüte %d'%i,tone,(tone,(9.,9.,9.),.02))


def scheibe(rng, warm=False):
    return fenster[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


# --- The lie of the land ---------------------------------------------------------------------

def _hang():
    """Heights of the land over depth. Every ten metres climb the frame by about a hundredth, right to the horizon."""
    d = np.linspace(-90.,130.,1101)
    v0 = lens.see(0.,KANTE,0.)[1]
    s0, w = (lens.see(0.,KANTE-.1,0.)[1]-lens.see(0.,KANTE+.1,0.)[1])/.2, 8.
    s1 = (v0-skyline-s0*w)/(FERNE-KANTE-w)
    t = np.clip(d-KANTE,0.,FERNE-KANTE)
    v = v0-s1*t-(s0-s1)*w*(1.-np.exp(-t/w))
    return d, np.array([0. if e <= KANTE else lens.at(0.,float(q),e)[1] for e,q in zip(d.tolist(),v)])


_d, _z = _hang()


def boden(d):
    return np.interp(d,_d,_z) if np.ndim(d) else float(np.interp(d,_d,_z))


def klein(d):
    """How much things shrink on their way to the horizon."""
    k = np.exp(-.95*np.clip((np.asarray(d,float)-6.)/94.,0.,1.))
    return k if np.ndim(d) else float(k)


def frei(d):
    """Height of the quays above the water."""
    k = np.interp(d,(-12.,16.,40.,100.),(1.,.55,.36,.2))
    return k if np.ndim(d) else float(k)


def wasser(d):
    return boden(d)-frei(d)


def ease(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def curve(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(tuple(points[-1]))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def quer(line, d):
    """x of a (x, d) line at a depth."""
    for (x,a),(y,b) in zip(line,line[1:]):
        if d <= b:
            return x+(y-x)*(d-a)/(b-a) if d > a else x
    return line[-1][0]


uferlinie = curve([(-3.4,-27.4),(1.,-27.8),(5.,-27.3),(9.4,-25.4),(13.6,-21.8),(17.6,-16.2),(21.4,-9.),(25.2,0.),(29.4,11.),(34.6,25.),(42.,42.),(52.,64.)],.25)
promenade = curve([(-2.5,-10.2),(1.,-11.3),(5.4,-11.7),(9.4,-10.6),(13.,-7.8),(16.2,-3.4),(19.2,2.6),(22.4,10.6),(26.6,21.),(32.6,35.),(42.,56.)],.25)
westkai = [(-1.7,-9.8),(-1.7,-4.),(-1.9,1.),(-2.7,5.),(-4.1,9.),(-5.6,13.),(-6.8,16.4)]           # the town's side of the Alter Strom, from its mouth
ostkai = [(-4.7,-10.8),(-4.6,-5.),(-4.9,0.),(-5.7,4.5),(-7.1,8.6),(-8.6,12.6),(-9.9,16.2),(-10.4,18.)]
neukai = [(-6.4,-12.2),(-7.,-8.),(-7.5,-3.),(-8.,2.),(-8.9,6.5),(-10.3,10.8),(-11.8,15.),(-12.6,18.2)]      # west bank of the Neuer Strom
westmole = curve([(-2.3,-9.8),(-2.4,-18.),(-2.9,-28.),(-3.7,-38.),(-4.9,-47.)],.5)
ostmole = curve([(-15.4,-9.4),(-13.6,-16.),(-10.4,-23.),(-7.4,-28.6)],.5)
schiff = -6.2, 28.1, -128.                     # the cruise ship: middle and bearing of the bow
terminal = [(-1.3,37.4),(-2.6,36.6),(-11.6,25.2),(-10.4,24.4),(-2.2,34.8),(-1.6,31.),(-1.6,24.),(-3.,19.8),(-5.2,18.)]
festland = ([p[:2] for p in promenade[::4]]+[(80.,100.),(80.,104.),(-80.,104.),(-80.,54.),(-24.,58.),(-15.5,65.),(-10.6,74.),(-8.8,82.),(-7.6,88.5),(-3.4,88.),(-2.2,80.),(-.9,70.),
             (.2,60.),(-1.2,53.),(-1.8,49.6),(-3.8,49.),(-3.8,38.6)]+terminal+westkai[::-1])
mittelmole = ostkai+neukai[::-1]
hohe_duene = [(-80.,-30.),(-36.,-18.),(-26.,-13.),(-19.6,-10.6),(-15.6,-9.6),(-14.6,-4.),(-14.8,4.),(-15.8,12.),(-17.6,20.),(-20.,28.),(-26.,35.),(-80.,40.)]


def innen(loop, X, D):
    """True for the points inside an outline."""
    inside = np.zeros(np.shape(X),bool)
    for (a,b),(p,q) in zip(loop,loop[1:]+loop[:1]):
        if b != q:
            inside ^= ((b > D) != (q > D)) & (X < (p-a)*(D-b)/(q-b)+a)
    return inside


def dicht(loop, step, closed=True):
    """The outline with extra points, so that no edge is longer than step."""
    out = []
    for (a,b),(p,q) in zip(loop,loop[1:]+loop[:1] if closed else loop[1:]):
        n = max(1,ceil(hypot(p-a,q-b)/step))
        out += [(a+(p-a)*i/n,b+(q-b)*i/n) for i in range(n)]
    return out if closed else out+[loop[-1]]


def flaeche(name, loop, mat, step=1.6, lift=-.05):
    """Ground inside an outline, in small enough triangles to follow the falling land."""
    rim = dicht(loop,step)
    xs, ds = zip(*rim)
    X, D = np.meshgrid(np.arange(min(xs)+.5*step,max(xs),step),np.arange(min(ds)+.5*step,max(ds),step))
    use = innen(rim,X,D)
    px, pd = np.array(xs), np.array(ds)
    X, D = X[use], D[use]
    clear = np.array([np.min((px-x)**2+(pd-d)**2) > (.45*step)**2 for x,d in zip(X,D)],bool) if len(X) else use[use]
    points = [Vector(p) for p in rim+list(zip(X[clear].tolist(),D[clear].tolist()))]
    n = len(rim)
    vs, _, fs, *_ = delaunay_2d_cdt(points,[(i,(i+1)%n) for i in range(n)],[],1,1e-4)
    return mesh(name,[xyz(p.x,p.y,boden(p.y)+lift) for p in vs],[tuple(f) for f in fs],mat)


def abstand(line, X, D):
    """Distance of points from a polyline."""
    best = np.full(np.shape(X),1e9)
    for p,q in zip(line,line[1:]):
        u, v = q[0]-p[0], q[1]-p[1]
        t = np.clip(((X-p[0])*u+(D-p[1])*v)/max(1e-9,u*u+v*v),0.,1.)
        best = np.minimum(best,np.hypot(X-p[0]-t*u,D-p[1]-t*v))
    return best


def offshore(X, D):
    """How far points lie out at sea from the waterline, and where along the beach."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    px, pd, ph = np.array(uferlinie).T
    off, along = np.empty(X.size), np.empty(X.size)
    for k in range(0,X.size,8000):
        x, d = X.ravel()[k:k+8000,None], D.ravel()[k:k+8000,None]
        i = np.argmin((x-px)**2+(d-pd)**2,axis=1)
        u, v = x[:,0]-px[i], d[:,0]-pd[i]
        off[k:k+8000] = np.copysign(np.hypot(u,v),u*np.sin(ph[i])-v*np.cos(ph[i]))
        along[k:k+8000] = .25*i
    return off.reshape(X.shape), along.reshape(X.shape)


def sand(X, D, off=None):
    """Height of the beach. It rises slowly from the water to the foot of the dunes."""
    off = offshore(X,D)[0] if off is None else off
    lift = np.where(off < 0.,.8*(1.-np.exp(np.minimum(0.,off)/5.))+.012*np.sin(1.7*X+.6*D)*np.cos(1.3*D-.4*X)*np.clip(-off,0.,1.),-.09*off)
    return wasser(np.asarray(D,float))+frei(np.asarray(D,float))*lift


def strandort(t, q):
    """A point on the beach: t metres along the promenade, q from the waterline (0) to the dunes (1), and the way to the sea in degrees."""
    n = len(promenade)-1
    p = promenade[min(n,int(4*t))]
    i = min(len(uferlinie)-1,int(round(4*t*(len(uferlinie)-1)/n)))
    u = uferlinie[i]
    x, d = u[0]+(p[0]-u[0])*q, u[1]+(p[1]-u[1])*q
    return x, d, float(sand(np.array([x]),np.array([d]))[0]), degrees(atan2(p[1]-u[1],p[0]-u[0]))-90.


# --- Building blocks ---------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def lathe(f, levels, mat, n=8, phase=None, lid=True):
    """Stack regular polygons given as (height, radius)."""
    phase = pi/n if phase is None else phase
    ring = [(cos(phase+2*pi*i/n),sin(phase+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def ribbon(f, line, r0, r1, z, mat):
    """A strip between two offsets of a sampled line, level or z above the ground if z is a pair (ground, z)."""
    for a,b in zip(line,line[1:]):
        f.face([(x,d,z if isinstance(z,float) else z[0](d)+z[1]) for x,d in (beside(a,r1),beside(b,r1),beside(b,r0),beside(a,r0))],mat)


# --- The Baltic, the two arms of the river and the Warnow ------------------------------------

# What is under way, as (x, d, heading, length, strength of the wake).
fahrt = [(-8.2,-10.,-75.,8.2,1.),(3.4,-46.,200.,2.6,.6),(11.8,-40.,170.,2.3,.5),(-6.4,-36.,-100.,2.4,.8),(-14.4,-44.,20.,3.4,.8),(17.4,-31.,214.,2.,.5),(-11.8,37.,-66.,2.8,.7),(8.6,-51.5,16.,1.8,.4)]
brecher = ((.8,.05,1.,.4),(2.1,.09,1.,2.1),(3.9,.12,.9,4.4),(6.1,.13,.7,.9),(8.9,.11,.42,3.3))       # distance from the waterline, height, share of foam and phase


def meer_material():
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.12),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0d4a6c')
    ramp.color_ramp.elements[1].color = color('20769c')
    out = ramp.outputs[0]
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def product(a, b):
        node = add('ShaderNodeMath')
        node.operation = 'MULTIPLY'
        link(a,node.inputs[0])
        link(b,node.inputs[1])
        return node.outputs[0]
    # The sheet falls towards the horizon but mirrors the sky as level water does.
    fall, back, level = add('ShaderNodeAttribute'), add('ShaderNodeVectorMath'), add('ShaderNodeVectorMath')
    fall.attribute_name = 'Gefälle'
    back.operation, level.operation = 'MULTIPLY_ADD', 'NORMALIZE'
    back.inputs[1].default_value = tuple(xyz(0.,1.,0.))
    link(fall.outputs['Vector'],back.inputs[0])
    link(add('ShaderNodeNewGeometry').outputs['Normal'],back.inputs[2])
    link(back.outputs[0],level.inputs[0])
    link(level.outputs[0],tree.nodes['Bump'].inputs['Normal'])
    for label,tone in (('Flach','62b9a9'),('Wind','6ca6c2')):
        mix = add('ShaderNodeMixRGB')
        link(field(label),mix.inputs[0])
        link(out,mix.inputs[1])
        mix.inputs[2].default_value = color(tone)
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])
    def grain(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.8
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The path of light lies below the setting sun, and at dawn below the rising one.
    path = add('ShaderNodeMixRGB')
    link(field('Abend'),path.inputs[1])
    link(field('Morgen'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
    link(product(path.outputs[0],grain((2.6,2.6,1.),.5,.66)),bs.inputs['Emission Strength'])
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.55,'evening':1.3,'dusk':.16}.get(phase,0.)),frame)
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f4fbfa')
    lace = add('ShaderNodeMath')
    lace.operation = 'SMOOTH_MIN'
    lace.inputs[2].default_value = .1
    link(product(field('Schaum'),grain((3.2,3.2,1.),.2,.5)),lace.inputs[0])
    link(product(field('Schaum'),grain((10.,10.,1.),.26,.46)),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def kielwasser(X, D):
    """White water behind whatever is under way."""
    out = np.zeros(X.shape)
    fein = np.interp(D,(-42.,-41.,-24.,-23.,-6.,-5.,24.,26.),(.3,.12,.12,.22,.22,.34,.34,.7))       # no finer than the rows of the sheet
    for x,d,turn,l,power in fahrt:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        back = np.maximum(0.,-s-.3*l)
        arms = np.exp(-((np.abs(v)-.13*l-.24*(back+.3*l))/(fein+.03*back))**2)*np.exp(-back/(1.3*l))*(s < .42*l)
        trail = np.exp(-(v/(np.maximum(fein,.06+.1*l)+.1*back))**2)*np.exp(-back/(2.*l))*(s < -.36*l)
        out = np.maximum(out,power*np.maximum(.8*arms,trail))
    return out


def meer():
    """Surf along the beach, calm water between the moles, wind on the Warnow."""
    meer_material()
    points, faces, fields = [], [], []
    for rows,n in ((np.concatenate([np.arange(a,b-1e-6,s) for a,b,s in ((-80.,-58.,1.4),(-58.,-42.,.5),(-42.,-24.,.24),(-24.,-6.,.32),(-6.,25.,.5))]+[[25.]]),230),
                   (np.arange(25.,91.1,1.1),110)):
        t = np.linspace(-1.,1.,n+1)[:,None]
        X = np.array([lens.reach(d)+3. for d in rows])*t
        D = np.broadcast_to(rows,X.shape)
        off, s = offshore(X,D)
        wm = abstand(westmole,X,D)
        x_mole = np.interp(D,[p[1] for p in westmole[::-1]],[p[0] for p in westmole[::-1]])
        strand = ease((X-x_mole-.5)/1.2)*(D < 30.)*np.where(D < -47.,0.,1.)                    # no breakers between the moles
        Z = .013*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.008*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D))
        Z = Z*np.interp(D,(-30.,-8.,30.,60.),(1.,.5,.35,.1))
        foam = np.zeros(X.shape)
        size = np.interp(D,(-10.,40.),(1.,.6))
        for reach,h,share,phase in brecher:
            bend = reach*(1.+.15*np.sin(.41*s+phase)+.1*np.sin(.93*s+2.3*phase)+.05*np.sin(2.3*s))
            q = (off-bend*size)/size
            whole = np.clip(.55+.75*np.sin(.33*s+1.7*phase)+.4*np.sin(.83*s+phase),0.,1.)*strand      # how much of the crest has broken
            crest = np.where(q < 0.,np.exp(-(q/.15)**2),np.exp(-(q/.48)**2))
            Z += h*size*crest*(.5+.5*whole)*(off > 0.)*strand
            foam = np.maximum(foam,share*whole*np.maximum(np.exp(-((q+.09)/.14)**2),.62*np.exp(-np.maximum(0.,q)/.6)*(q > -.09)))
        wash = off+.13+.14*np.sin(1.1*s)+.09*np.sin(2.7*s+.6)
        foam = np.maximum(foam,np.exp(-(wash/.15)**2)*strand)
        foam = np.maximum(foam,.4*np.exp(-((off-.55-.12*np.sin(1.7*s))/.11)**2)*strand)
        for line in (westmole,ostmole):
            foam = np.maximum(foam,.85*np.exp(-((abstand(line,X,D)-1.36-.1*np.sin(3.*X+2.*D))/.15)**2)*np.clip((-12.-D)/4.,0.,1.))
        foam = np.maximum(foam,kielwasser(X,D))
        Z += .024*np.clip((1.3-off)/1.3,0.,1.)*strand                                          # the last wave runs up the sand
        swell = np.sin(1.6*(.34*X+.94*D)+.7*np.sin(.2*X+.3*D))
        offen = ease((-D-26.)/8.)*ease((off-5.)/6.)
        Z += .024*swell*offen
        u = X*np.array([lens.scale(d,wasser(d)) for d in rows])
        away = np.clip((D-10.)/60.,0.,1.)
        flecken = np.clip(.5+1.5*bd._fractal(.2*X+.1*D,.16*D-.05*X,31,3),0.,1.)
        bank = np.exp(-((off-5.-1.1*np.sin(.17*s)-.5*np.sin(.41*s+1.))/1.5)**2)*flecken          # the sandbank off the beach
        fields.append(dict(
            Schaum=np.clip(foam,0.,1.),
            Flach=np.clip((.86*np.exp(-np.maximum(0.,off)/(2.6+1.6*flecken))+.34*bank)*strand,0.,1.),
            Wind=np.clip((.08+.34*away)*(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.31*D-.05*X+1.))+.2*away+.1*np.maximum(0.,swell)*offen,0.,.6),
            **{label:np.exp(-((u-at)/(.8+.03*np.maximum(0.,-20.-D)))**2)*np.interp(D,(-70.,-28.,20.,80.),(.25,1.,.8,1.)) for label,at in (('Abend',sunset),('Morgen',sunrise))}))
        k, m = len(points), X.shape[1]
        points += [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(wasser(D)+Z).ravel()),1).tolist()]
        # Leave out the cells that lie well below the land.
        dry = innen(festland,X,D) & (abstand(festland+festland[:1],X,D) > 1.4)
        dry |= innen(hohe_duene,X,D) & (abstand(hohe_duene+hohe_duene[:1],X,D) > 1.4)
        dry |= (off < -2.2) & (X > x_mole+1.6) & (D < 60.) & (D > -27.)
        cover = dry[:-1,:-1] & dry[1:,:-1] & dry[1:,1:] & dry[:-1,1:]
        i, j = np.nonzero(~cover)
        q = k+i*m+j
        faces += np.stack((q,q+m,q+m+1,q+1),1).tolist()
        slope = np.array([(wasser(d+.2)-wasser(d-.2))/.4 for d in rows])
        fields[-1]['Gefälle'] = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3))
    used = np.zeros(len(points),bool)
    used[np.array(faces).ravel()] = True
    new = np.cumsum(used)-1
    ob = mesh('Ostsee',[p for p,u in zip(points,used) if u],[tuple(f) for f in new[np.array(faces)].tolist()],'Fjord',True)
    for label in fields[0]:
        vector = label == 'Gefälle'
        values = np.concatenate([f[label].reshape(-1,3) if vector else f[label].ravel() for f in fields])[used]
        ob.data.attributes.new(label,'FLOAT_VECTOR' if vector else 'FLOAT','POINT').data.foreach_set('vector' if vector else 'value',values.astype(np.float32).ravel())


def strand():
    """Broad beach of fine white sand, dark and shining where the last wave has just left it."""
    tree = surface('Sand','f4e6c8',.9,texture=('e4d0a8',(.9,.9,.9),.012)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    wet, mix, gloss, ripple, band = [add('ShaderNode'+k) for k in ('Attribute','MixRGB','MapRange','TexNoise','MapRange')]
    wet.attribute_name = 'Nass'
    # Trampled sand: fine dimples that catch the low light.
    ripple.inputs['Scale'].default_value, ripple.inputs['Detail'].default_value = 5.5, 3.
    link(add('ShaderNodeNewGeometry').outputs['Position'],ripple.inputs[0])
    link(ripple.outputs['Fac'],band.inputs[0])
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = .3, .7
    band.inputs['To Min'].default_value, band.inputs['To Max'].default_value = .86, 1.04
    shade = add('ShaderNodeVectorMath')
    shade.operation = 'SCALE'
    link(bs.inputs['Base Color'].links[0].from_socket,shade.inputs[0])
    link(band.outputs[0],shade.inputs['Scale'])
    link(wet.outputs['Fac'],mix.inputs[0])
    link(shade.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('a88c62')
    link(mix.outputs[0],bs.inputs['Base Color'])
    link(wet.outputs['Fac'],gloss.inputs[0])
    gloss.inputs['To Min'].default_value, gloss.inputs['To Max'].default_value = .92, .16
    link(gloss.outputs[0],bs.inputs['Roughness'])
    ni, nj = 260, 52
    a, b = np.array([p[:2] for p in uferlinie]), np.array([p[:2] for p in promenade])
    t = np.linspace(0.,1.,ni+1)
    U, P = (np.stack([np.interp(t*(len(c)-1),np.arange(len(c)),c[:,k]) for k in (0,1)],1) for c in (a,b))
    s = np.linspace(-.1,1.03,nj+1)
    X, D = [U[:,None,k]+(P[:,None,k]-U[:,None,k])*s for k in (0,1)]
    off, along = offshore(X,D)
    Z = sand(X,D,off)
    ob = grid_mesh('Shore',ni,nj,lambda i,j: xyz(float(X[i,j]),float(D[i,j]),float(Z[i,j])),'Sand')
    edge = np.clip((off+1.05+.35*np.sin(.7*along)+.2*np.sin(1.9*along+1.))/.45,0.,1.)
    ob.data.attributes.new(name='Nass',type='FLOAT',domain='POINT').data.foreach_set('value',edge.ravel().astype(np.float32))


def ufermauer(name, line, wand='Kaimauer', rand='Granit', breite=.2, step=.9):
    """A quay along a stretch of bank, with the water on the right-hand side, and its coping with mitred corners."""
    f = Frame(name)
    line = [p for i,p in enumerate(line) if not i or hypot(p[0]-line[i-1][0],p[1]-line[i-1][1]) > 1e-6]
    line = dicht(line,step,False)
    way = [atan2(q-b,p-a) for (a,b),(p,q) in zip(line,line[1:])]
    way = [way[-1],*way,way[0]] if line[0] == line[-1] else [way[0],*way,way[-1]]
    gehrung = []                                   # from each point to the inner edge of the coping
    for (a,b),s,t in zip(line,way,way[1:]):
        bend = (t-s+pi)%(2*pi)-pi
        e = breite*klein(b)/max(.45,cos(.5*bend))
        gehrung.append((-e*sin(s+.5*bend),e*cos(s+.5*bend)))
    for (a,b),(p,q),(u,v),(s,t) in zip(line,line[1:],gehrung,gehrung[1:]):
        f.face([(a,b,wasser(b)-.3*frei(b)),(p,q,wasser(q)-.3*frei(q)),(p,q,boden(q)-.05),(a,b,boden(b)-.05)],wand)
        if rand:
            f.face([(a-.2*u,b-.2*v,boden(b)-.06),(p-.2*s,q-.2*t,boden(q)-.06),(p-.2*s,q-.2*t,boden(q)+.04),(a-.2*u,b-.2*v,boden(b)+.04)],rand)
            f.face([(a-.2*u,b-.2*v,boden(b)+.04),(p-.2*s,q-.2*t,boden(q)+.04),(p+s,q+t,boden(q)+.04),(a+u,b+v,boden(b)+.04)],rand)


def gelaender(f, r, z, h, n, mat='Weiß', rings=2, dick=.013):
    """A round railing with n posts."""
    at = [(r*cos(2*pi*i/n),r*sin(2*pi*i/n)) for i in range(n)]
    for i,(x,d) in enumerate(at):
        p, q = at[(i+1)%n]
        f.tube((x,d,z),(x,d,z+h),dick,mat,n=4)
        for k in range(rings):
            s = z+h*(k+1)/rings
            f.tube((x,d,s),(p,q,s),dick*(1.25 if k == rings-1 else .8),mat,n=3)


def laterne(f, h=.72, watts=3., licht=True):
    f.tube((0.,0.,0.),(0.,0.,h),.02*h,'Eisen',.014*h,n=5)
    f.tube((0.,0.,h),(0.,0.,1.06*h),.03*h,'Eisen',.1*h,n=6)
    f.lump(0.,0.,1.11*h,.075*h,.075*h,.06*h,'Laterne',n=7)
    if licht:
        f.light('Laterne',(0.,-.02,.96*h),watts*h*h,.12*h,'ffc27c')


def flagge(f, h, l, tuch, wind=0., n=8, m=4, hoch=.62):
    """A flag on its pole. tuch is a colour, or a function of the squares counted from the lower hoist. hoch is the hoist for a fly of one."""
    f.tube((0.,0.,0.),(0.,0.,h),.011+.006*h,'Weiß',.008,n=5)
    w = hoch*l
    def at(i, j):
        u = i/n
        return u*l*cos(wind)+.012,u*l*sin(wind)+.07*l*sin(5.*u+wind)*u,h-w+w*j/m-.1*l*u*u
    for i in range(n):
        for j in range(m):
            f.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],tuch(i,j) if callable(tuch) else tuch)


def deutsch(i, j):
    return ('Gelb','Rot','Schwarz')[j]


def rostock(i, j):
    return ('Rot','Weiß','Hellblau')[j]


def mecklenburg(i, j):
    """Thirteen stripes: four of ultramarine, three of white, one of yellow, three of white, four of red."""
    return 'Rot' if j < 4 else 'Weiß' if j < 7 else 'Gelb' if j < 8 else 'Weiß' if j < 11 else 'Blau'


# --- The lighthouse ----------------------------------------------------------------------------

turm = 1.7, 0.


def leuchtturm():
    """The lighthouse of 1897: a round shaft faced with white glazed bricks and thin green bands, two galleries and a dark dome."""
    f = Frame('Leuchtturm',*turm)
    n = 32
    lathe(f,[(-.05,1.52),(.14,1.52)],'Granit',n)
    lathe(f,[(.14,1.4),(.3,1.4)],'Granit',n)
    lathe(f,[(.3,1.28),(.86,1.24),(.9,1.29),(1.,1.29)],'Granit',n)
    lathe(f,[(1.,1.17),(1.9,1.11)],'Glasur',n)
    lathe(f,[(1.9,1.11),(1.97,1.2),(2.06,1.2),(2.1,1.08)],'Glasurgrün',n,lid=False)
    def r(z):
        return .8+.27*(1.-min(1.,(z-2.1)/3.95))**1.45
    levels = [2.1+3.95*i/12 for i in range(13)]
    lathe(f,[(z,r(z)) for z in levels],'Glasur',n,lid=False)
    for z in (2.62,3.3,3.98,4.66,5.34):
        for e,h in ((0.,.055),(.1,.028)):
            lathe(f,[(z+e,r(z+e)+.002),(z+e,r(z+e)+.012),(z+e+h,r(z+e+h)+.012),(z+e+h,r(z+e+h)+.002)],'Glasurgrün',n,lid=False)
    # Frieze, consoles and the lower gallery.
    lathe(f,[(5.86,r(5.86)),(5.86,.84),(6.06,.85),(6.12,.92),(6.18,.92)],'Glasurgrün',n,lid=False)
    for i in range(24):
        a = 2*pi*i/24
        g = f.child(0.,0.,0.,degrees(a)+90.)
        g.shape([(s*.034,-y,z) for s in (-1,1) for y,z in ((.86,6.),(1.2,6.38),(1.2,6.46),(.86,6.46))],
                [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2)],'Granit')
    lathe(f,[(6.18,.92),(6.46,1.08)],'Glasur',n,lid=False)
    lathe(f,[(6.46,1.26),(6.56,1.29),(6.6,1.29)],'Granit',n)
    gelaender(f,1.21,6.6,.36,28,'Eisen',3,.011)
    # The slimmer upper shaft, the gallery below the lantern and the lantern itself.
    lathe(f,[(6.6,.74),(6.78,.72)],'Granit',n,lid=False)
    lathe(f,[(6.78,.68),(7.9,.635)],'Glasur',n,lid=False)
    for z in (7.02,7.62):
        lathe(f,[(z,.676),(z,.69),(z+.05,.688),(z+.05,.66)],'Glasurgrün',n,lid=False)
    for i in range(16):
        g = f.child(0.,0.,0.,360.*i/16+90.)
        g.shape([(s*.028,-y,z) for s in (-1,1) for y,z in ((.64,7.74),(.92,8.02),(.92,8.08),(.64,8.08))],
                [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2)],'Granit')
    lathe(f,[(7.86,.64),(8.08,.78)],'Glasur',n,lid=False)
    lathe(f,[(8.08,.97),(8.16,.99),(8.19,.99)],'Granit',n)
    gelaender(f,.92,8.19,.32,22,'Eisen',3,.01)
    lathe(f,[(8.19,.53),(8.38,.53),(8.4,.55),(8.44,.55)],'Glasur',20)
    lathe(f,[(8.44,.3),(8.52,.37),(8.7,.4),(8.88,.37),(8.98,.3)],'Leuchtfeuer',16)
    for i in range(14):
        a = 2*pi*(i+.5)/14
        x, d = .495*cos(a), .495*sin(a)
        f.tube((x,d,8.44),(x,d,9.02),.016,'Eisen',n=4)
    for z in (8.63,8.82):
        lathe(f,[(z,.488),(z,.503),(z+.022,.503),(z+.022,.488)],'Eisen',14,lid=False)
    lathe(f,[(9.02,.5),(9.02,.64),(9.08,.65),(9.14,.61),(9.28,.5),(9.42,.35),(9.51,.2),(9.54,.13),(9.68,.12),(9.71,.17),(9.75,.15),(9.8,.03)],'Glasurgrün',20)
    f.lump(0.,0.,9.87,.07,.07,.08,'Gold',n=9,bands=5)
    f.tube((0.,0.,9.9),(0.,0.,10.2),.012,'Eisen',.006,n=4)
    f.face([(.01,0.,10.06),(.2,0.,10.09),(.2,0.,10.15),(.01,0.,10.18)],'Gold')
    # Windows of the stairs above each other, the portal and its steps towards the square.
    for a,zs in ((-26.,(2.86,3.54,4.22,4.9,5.56)),(64.,(3.2,3.88,4.56,5.24)),(154.,(2.9,4.2))):
        g = f.child(0.,0.,0.,a)
        for i,z in enumerate(zs):
            y = r(z)
            g.box(0.,-y+.02,z,.28,.1,.46,'Granit')
            g.box(0.,-y+.02,z+.25,.34,.14,.05,'Glasurgrün')
            panel(g,0.,-y-.034,z,.17,.34,fenster[(4,2,5,3,2)[i]])
            g.box(0.,-y-.036,z,.018,.008,.34,'Rahmen')
        for z in (7.32,):
            panel(g,0.,-.672,z,.17,.3,fenster[5])
            g.box(0.,-.655,z+.18,.26,.05,.045,'Granit')
    g = f.child(0.,0.,0.,-26.)
    g.box(0.,-1.2,.99,.98,.5,1.7,'Glasur')
    g.prism([(-.6,1.84),(.6,1.84),(0.,2.24)],-1.52,.6,'Glasurgrün')
    g.prism([(-.44,1.86),(.44,1.86),(0.,2.14)],-1.535,.02,'Glasur')
    panel(g,0.,-1.456,.84,.56,1.2,'Eiche')
    panel(g,0.,-1.462,1.34,.44,.26,fenster[5])
    for s in (-1,1):
        g.tube((s*.4,-1.5,.16),(s*.4,-1.5,1.82),.055,'Granit',n=8)
    for i in range(3):
        g.box(0.,-1.5-.09*(3-i),.05+.075*i,1.3-.16*i,.26+.1*(3-i),.09,'Granit')
    f.light('Leuchtfeuer',(0.,-1.3,9.),20.,.25,'fff0c8')
    for a,watts,z in ((-60.,42.,5.2),(14.,42.,5.6),(-24.,60.,8.4)):          # the shaft is lit from below at night
        t = radians(a)
        f.light('Turm',(3.*sin(t),-3.*cos(t),.4),watts,.3,'ffdcaa',(0.,0.,z))


# --- The Teepott -------------------------------------------------------------------------------

def teepott(rng):
    """Three concrete shells that sag to low corners and sweep up to raised tips, above a round glass pavilion."""
    f = Frame('Teepott',5.55,-4.75,0.,14.)
    weit, tief, mitte, spitze = 3.3, 1.2, 2.45, 3.3                  # reach of the low corners, heights of corners, centre and tips
    def dach(u, v):
        return (1.-u)*(1.-v)*mitte+(u*(1.-v)+(1.-u)*v)*tief+u*v*spitze
    n = 12
    for k in range(3):
        a, b = radians(-90.+120.*k), radians(30.+120.*k)
        def at(u, v, low=0.):
            m = (1.-.085*(u**3*sin(pi*v)+v**3*sin(pi*u)))*(1.+.17*(u*v)**2)*weit
            return m*(u*cos(a)+v*cos(b)),m*(u*sin(a)+v*sin(b)),dach(u,v)-low
        g = [at(i/n,j/n) for i in range(n+1) for j in range(n+1)]
        h = [at(i/n,j/n,.075) for i in range(n+1) for j in range(n+1)]
        q = [(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)]
        f.shape(g,q,'Schale')
        f.shape(h,[e[::-1] for e in q],'Putz weiß')
        rand = [at(1.,j/n) for j in range(n+1)]+[at(i/n,1.) for i in range(n-1,-1,-1)]
        for p,r in zip(rand,rand[1:]):
            f.face([(p[0],p[1],p[2]-.075),(r[0],r[1],r[2]-.075),(r[0],r[1],r[2]),p],'Weiß')
        # The low corner rests on a raking pier.
        c, s = cos(a), sin(a)
        f.shape([(rad*c-e*w*s,rad*s+e*w*c,z) for rad,w,z in ((weit+.42,.34,-.02),(weit-.02,.34,-.02),(weit-.42,.13,tief+.02),(weit+.02,.13,tief-.04)) for e in (-1,1)],
                [(0,1,7,6),(1,3,5,7),(3,2,4,5),(2,0,6,4)],'Putz weiß')
    def decke(t):
        """Underside of the shell above the glass wall in direction t."""
        k = int(((degrees(t)+90.)%360.)//120.)
        a, b = radians(-90.+120.*k), radians(30.+120.*k)
        det = cos(a)*sin(b)-cos(b)*sin(a)
        x, d = glas*cos(t)/weit, glas*sin(t)/weit
        u, v = (x*sin(b)-d*cos(b))/det, (d*cos(a)-x*sin(a))/det
        return dach(max(0.,u),max(0.,v))-.06
    glas, stufen = 2.46, 48
    f.light('Teepott',(1.6,-3.1,1.2),7.,.2,'ffc98a',(1.2,-2.2,.3))
    for i in range(stufen):
        a, b = 2*pi*i/stufen, 2*pi*(i+1)/stufen
        (x,d),(p,q) = [(glas*cos(t),glas*sin(t)) for t in (a,b)]
        z, w = decke(a), decke(b)
        light = fenster[rng.choice((2,3,5,4,2))]
        f.face([(x,d,.3),(p,q,.3),(p,q,1.08),(x,d,1.08)],light)
        if min(z,w) > 1.3:
            f.face([(x,d,1.24),(p,q,1.24),(p,q,w),(x,d,z)],fenster[rng.choice((2,5,3,2))])
        f.face([(x*1.005,d*1.005,0.),(p*1.005,q*1.005,0.),(p*1.005,q*1.005,.3),(x*1.005,d*1.005,.3)],'Putz grau')
        f.tube((x*1.008,d*1.008,.28),(x*1.008,d*1.008,z),.02,'Weiß',n=4)
    lathe(f,[(1.08,2.46),(1.08,2.74),(1.2,2.74),(1.2,2.46)],'Putz weiß',stufen,0.,lid=False)
    lathe(f,[(1.21,2.44),(1.215,.1)],'Platten',24,0.)
    gelaender(f,2.69,1.2,.24,36,'Edelstahl',2,.009)
    # Terrace towards the sea with parasols and guests.
    lathe(f,[(-.04,4.3),(.1,4.3)],'Granit',36)
    lathe(f,[(.1,4.24),(.104,4.2)],'Steg',36)
    for i in range(15):
        a = radians(-172.+176.*i/14)
        if abs((degrees(a)+90.)) < 9.:
            continue
        schirm(f.child(3.7*cos(a),3.7*sin(a),.105),rng,('Weiß','Hellblau','Weiß','Gelb')[i%4],1.08)
    for i in range(44):
        a = radians(-180.+188.*i/43)
        if -104. < degrees(a) < -76.:
            continue
        x, d = 4.2*cos(a), 4.2*sin(a)
        p, q = 4.2*cos(a+radians(188./43)), 4.2*sin(a+radians(188./43))
        f.tube((x,d,.1),(x,d,.36),.011,'Weiß',n=4)
        f.tube((x,d,.36),(p,q,.36),.014,'Weiß',n=3)
    for i in range(3):
        f.box(0.,-4.36-.16*i,.05-.045*i,1.3,.18,.09,'Granit')


# --- Hotel Neptun ------------------------------------------------------------------------------

hotel = 7.9, 10.6


def neptun(rng):
    """The slab of 1971 with its narrow end to the sea and saw-tooth balconies that turn every room towards the water."""
    f = Frame('Hotel Neptun',*hotel,boden(8.6),40.)
    w, l, h, n = 1.62, 3.9, .392, 17
    sockel = 1.02
    f.box(0.,.2,.5,3.5,5.6,1.04,'Putz weiß')
    f.box(0.,.2,1.05,3.7,5.8,.07,'Weiß')
    f.box(0.,.2,1.1,3.4,5.5,.04,'Rasen')
    for a,m,t in ((0.,5.6,3.5),(90.,3.5,5.6),(-90.,3.5,5.6)):
        g = f.child(0.,.2,0.,a).child(0.,-m*.5)
        k = round(t/.3)
        for z in (.3,.78):
            for i in range(k):
                panel(g,((i+.5)/k-.5)*t*.95,-.01,z,.24,.32,fenster[rng.choice((2,3,5,4))])
        g.box(0.,-.02,.54,t,.05,.07,'Hellblau')
    oben = sockel+n*h
    f.box(0.,0.,(sockel+oben)*.5,w,l,oben-sockel,'Putz weiß')
    bays = 9
    p = l/bays
    for s in (-1,1):
        # Local axis along the wall, seen from outside: the sea lies towards negative depth of the building.
        def at(y, out, z):
            return s*(w*.5+out),y,z
        for j in range(n):
            z = sockel+j*h
            for i in range(bays):
                y0, y1 = -l*.5+i*p, -l*.5+(i+1)*p
                quad = lambda *q: q if s > 0 else q[::-1]
                f.face(quad(at(y0+.04,.012,z+.05),at(y1-.02,.012,z+.05),at(y1-.02,.012,z+h-.05),at(y0+.04,.012,z+h-.05)),scheibe(rng,rng.random() < .3))
                # Each balcony is a wedge, deepest at its landward side.
                a, b = at(y0,.02,z), at(y1,.25,z)
                c, e = at(y0,.02,z+.17), at(y1,.25,z+.17)
                f.face(quad(a,b,e,c),'Weiß' if (i+j)%7 else 'Putz blau')
                f.face(quad(at(y1,.25,z),at(y1,0.,z),at(y1,0.,z+h),at(y1,.25,z+h*.86)),'Putz weiß')
                f.face(quad(at(y0,0.,z),at(y1,0.,z),at(y1,.25,z),at(y0,.02,z))[::-1],'Putz grau')
                f.face(quad(at(y0,.02,z+.05),at(y1,.25,z+.05),at(y1,0.,z+.05),at(y0,0.,z+.05)),'Putz grau')
    for s in (-1,1):
        g = f.child(0.,0.,0.,0. if s < 0 else 180.).child(0.,-l*.5)
        for j in range(n):
            z = sockel+(j+.5)*h
            for x in (-.42,.42):
                panel(g,x*w,-.012,z,.2,.24,scheibe(rng,rng.random() < .3))
            panel(g,0.,-.012,z,.3,.25,scheibe(rng,True))
            g.box(0.,-.07,z-.12,.42,.14,.09,'Weiß')
        for x in (-.26,.26):
            g.box(x*w,-.02,(sockel+oben)*.5,.05,.06,oben-sockel,'Hellblau')
    # The glazed bar on the top floor with its roof that slides open.
    f.box(0.,0.,oben+.03,w+.42,l+.3,.08,'Weiß')
    f.box(0.,.1,oben+.24,w*.86,l*.86,.36,'Fenster 5')
    for i in range(11):
        f.box(0.,.1+(i/10-.5)*l*.86,oben+.24,w*.875,.03,.37,'Weiß')
    f.box(0.,.1,oben+.45,w*.98,l*.94,.07,'Weiß')
    f.box(.1,.7,oben+.6,w*.5,1.,.26,'Putz grau')
    f.box(-.2,-.7,oben+.52,.5,.4,.1,'Zink')
    f.tube((.1,.7,oben+.7),(.1,.7,oben+1.25),.016,'Edelstahl',.008,n=4)
    f.lump(.1,.7,oben+1.26,.026,.026,.03,'Rotlicht',n=6,bands=2)
    f.light('Neptun',(-3.6,-3.4,1.1),60.,.5,'ffe2b4',(0.,0.,6.))
    f.light('Neptun',(3.2,-3.6,1.1),40.,.5,'ffe2b4',(0.,0.,6.))
    # Porch and forecourt with flags.
    f.box(0.,-3.3,.62,1.6,1.4,.08,'Weiß')
    for x in (-.66,.66):
        f.tube((x,-3.85,0.),(x,-3.85,.6),.03,'Edelstahl',n=6)
    for i,(tuch,m) in enumerate(((deutsch,3),(mecklenburg,15),('Hellblau',3),(rostock,3))):
        flagge(f.child(1.5+.5*i,-3.9,0.,-60.),1.7,.5,tuch,.2,5,m)


# --- The moles and their lights ----------------------------------------------------------------

def molenfeuer(f, h, farbe, licht, tint):
    """A slim round tower with one coloured band, a gallery and its lantern."""
    lathe(f,[(-1.5,1.12),(.06,1.03),(.14,1.03)],'Beton',20)
    lathe(f,[(.16,.62),(.3,.6)],'Granit',18)
    hull = lambda z: .4-.1*(z-.3)/(h-.3)
    for a,b,tone in ((.3,.36*h,farbe),(.36*h,.62*h,'Weiß'),(.62*h,.86*h,farbe)):
        lathe(f,[(a,hull(a)),(b,hull(b))],tone,18,lid=False)
    lathe(f,[(.86*h,hull(.86*h)),(.9*h,.5),(.93*h,.5)],'Weiß',18)
    gelaender(f,.46,.93*h,.24,14,'Weiß',2,.011)
    lathe(f,[(.93*h,.22),(.98*h,.22)],'Weiß',12)
    lathe(f,[(.98*h,.17),(1.1*h,.17)],licht,12)
    lathe(f,[(1.1*h,.27),(1.13*h,.27),(1.19*h,.08),(1.24*h,.02)],farbe,12)
    f.box(0.,-hull(.3)+.05,.6,.27,.14,.62,'Weiß')
    panel(f,0.,-hull(.3)-.026,.585,.19,.56,'Tür')
    f.box(0.,-hull(.5*h)+.02,.5*h,.17,.07,.26,'Granit')
    panel(f,0.,-hull(.5*h)-.019,.5*h,.12,.21,fenster[4])
    f.light('Molenfeuer',(0.,-.7,1.2*h),9.,.12,tint)


def mole(name, line, w, rng, h=0.):
    """A mole: a paved crown between slopes of rubble."""
    f, k = Frame(name), Frame(name+' • Findlinge')
    for i,(a,b) in enumerate(zip(line,line[1:])):
        c, e, g, m = beside(a,-w*.5), beside(b,-w*.5), beside(a,w*.5), beside(b,w*.5)
        f.face([(*c,h),(*e,h),(*m,h),(*g,h)][::-1],'Platten' if i%9 else 'Granit')
        f.face([(*g,-1.6),(*m,-1.6),(*m,h),(*g,h)],'Kaimauer')
        f.face([(*c,-1.6),(*c,h),(*e,h),(*e,-1.6)],'Kaimauer')
        for s in (-1,1):
            p, q, r, t = beside(a,s*w*.5), beside(b,s*w*.5), beside(b,s*(w*.5-.13)), beside(a,s*(w*.5-.13))
            quad = [(*p,h+.05),(*q,h+.05),(*r,h+.05),(*t,h+.05)]
            f.face(quad if s < 0 else quad[::-1],'Granit')
            side = [(*p,h),(*q,h),(*q,h+.05),(*p,h+.05)]
            f.face(side if s > 0 else side[::-1],'Granit')
        for s in (-1.,1.):
            for _ in range(4):
                t, o = rng.random(), w*.5+rng.uniform(.04,.62)
                x, d = beside((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]),s*o)
                r = rng.uniform(.17,.31)
                k.lump(x,d,-.98+.72*(w*.5+.72-o)+rng.uniform(-.1,.06),r*rng.uniform(.9,1.4),r*rng.uniform(.8,1.2),r*.8,rng.choice(('Findling','Findling','Granit')),rng,n=5)


def molen(rng):
    mole('Westmole',westmole,1.5,rng)
    mole('Ostmole',ostmole,1.2,rng)
    molenfeuer(Frame('Molenfeuer West',*westmole[-1][:2],.0),2.75,'Grün','Grünlicht','5af0b0')
    molenfeuer(Frame('Molenfeuer Ost',*ostmole[-1][:2],.0),2.45,'Rot','Rotlicht','ff5a48')
    f = Frame('Westmole • Laternen')
    for i,p in enumerate(westmole[5::8]):
        laterne(f.child(*beside(p,-.58),0.),1.02,4.6,i in (1,3,5,7))
    for i,p in enumerate(ostmole[5::9]):
        laterne(f.child(*beside(p,.44),0.),.9,4.,i in (1,3))
    leute('Westmole • Spaziergänger',[(*beside(p,rng.uniform(-.38,.38)),0.,rng.choice((1,2,2,3))) for p in westmole[2:-3:3] if rng.random() < .86],rng,.33)
    leute('Ostmole • Spaziergänger',[(*beside(p,rng.uniform(-.3,.3)),0.,rng.choice((1,2))) for p in ostmole[3:-3:7]],rng,.33)
    f = Frame('Angler')
    for i in (9,17,30,41,53,62,69):
        p = westmole[min(i,len(westmole)-4)]
        g = f.child(*beside(p,-.6),0.,degrees(p[2])+(90. if i%2 else 84.))
        mensch(g,rng,.33)
        g.tube((.06,-.08,.17),(.1,-.95,.56),.008,'Eiche',.004,n=3)
        g.box(.2,.12,.05,.12,.09,.1,rng.choice(('Blau','Grün','Weiß')))
    f = Frame('Bänke')
    for i in range(10,len(westmole)-8,13):
        bank(f.child(*beside(westmole[i],.5),0.,degrees(westmole[i][2])+90.),.62)


# --- People and street furniture ---------------------------------------------------------------

stoffe = ('Weiß','Blau','Rot','Gelb','Hellblau','Grün','Rosa','Lila','Nachtblau','Orange','Türkis')


def mensch(f, rng, h=.33):
    h *= rng.uniform(.88,1.1)
    cloth, legs = rng.choice(('Weiß','Weiß')+stoffe), rng.choice(('Nachtblau','Nachtblau','Putz creme','Tür','Blau'))
    skin, step = rng.choice(('Haut','Haut','Haut hell','Haut dunkel')), rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Haar','Haar blond','Holz','Putz creme')),.045*h,n=6)


def leute(name, spots, rng, h=.33):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.5*h
            mensch(f.child(x+r*cos(a)+rng.uniform(-.03,.03),d+r*sin(a)+rng.uniform(-.03,.03),z,rng.uniform(0.,360.)),rng,h)


def radler(f, rng, h=.34):
    """A cyclist riding towards +x."""
    for x in (-.3,.3):
        f.tube((x*h,-.012,.2*h),(x*h,.012,.2*h),.2*h,'Gummi',n=10)
        f.tube((x*h,-.014,.2*h),(x*h,.014,.2*h),.15*h,'Zink',n=10)
    f.line([(-.3*h,0.,.2*h),(-.06*h,0.,.55*h),(.26*h,0.,.56*h),(.3*h,0.,.2*h)],.02*h,rng.choice(('Rot','Blau','Schwarz','Türkis','Weiß')),n=4)
    cloth, skin = rng.choice(('Weiß','Gelb','Rot','Hellblau','Grün','Orange')), 'Haut'
    for s in (-1,1):
        f.line([(-.08*h,s*.05*h,.66*h),(.1*h,s*.06*h,.5*h),(.02*h,s*.06*h,(.24-.08*s)*h)],.045*h,'Nachtblau',n=4)
        f.tube((.06*h,s*.09*h,.98*h),(.27*h,s*.1*h,.68*h),.03*h,skin,n=3)
    f.tube((-.08*h,0.,.62*h),(.05*h,0.,1.04*h),.1*h,cloth,.12*h,n=6)
    f.lump(.09*h,0.,1.15*h,.075*h,.07*h,.085*h,skin,n=6,bands=2)
    f.lump(.08*h,0.,1.19*h,.085*h,.08*h,.07*h,rng.choice(('Haar','Haar blond','Weiß','Rot')),n=6,bands=2)


def bank(f, w=.5):
    f.box(0.,0.,.11,w,.15,.03,'Eiche')
    f.box(0.,.08,.2,w,.025,.09,'Eiche')
    for s in (-1,1):
        f.box(s*w*.38,0.,.05,.03,.13,.1,'Eisen')


def schirm(f, rng, tuch, k=1.):
    """A café table below a parasol, with its guests."""
    f.tube((0.,0.,0.),(0.,0.,.5*k),.012*k,'Weiß',n=5)
    lathe(f,[(.4*k,.3*k),(.42*k,.29*k),(.54*k,.012)],tuch,8)
    f.tube((0.,0.,.15*k),(0.,0.,.165*k),.1*k,'Weiß',n=8)
    for a in (20.,140.,260.):
        g = f.child(0.,0.,0.,a+rng.uniform(-20.,20.)).child(0.,-.18*k)
        g.box(0.,0.,.07*k,.09*k,.09*k,.02*k,'Eiche')
        g.box(0.,-.04*k,.13*k,.09*k,.015*k,.1*k,'Eiche')
        if rng.random() < .8:
            g.tube((0.,0.,.08*k),(0.,0.,.19*k),.032*k,rng.choice(stoffe),.026*k,n=5)
            g.lump(0.,0.,.22*k,.022*k,.022*k,.028*k,'Haut',n=5,bands=2)
            g.lump(0.,-.006*k,.235*k,.025*k,.025*k,.024*k,rng.choice(('Haar','Haar blond','Holz')),n=5,bands=2)


def auto(f, l, lack, van=False):
    """A small car, its nose towards +x."""
    k = l
    f.box(0.,0.,.155*k,k,.42*k,.13*k,lack)
    top = .42*k if van else .36*k
    a, b, c, e = ((-.48,.3,-.46,.18) if van else (-.4,.26,-.28,.1))
    low = [(a*k,-.2*k),(b*k,-.2*k),(b*k,.2*k),(a*k,.2*k)]
    up = [(c*k,-.165*k),(e*k,-.165*k),(e*k,.165*k),(c*k,.165*k)]
    for i in range(4):
        j = (i+1)%4
        f.face([(*low[i],.22*k),(*low[j],.22*k),(*up[j],top),(*up[i],top)],lack if van and i != 1 else 'Glas')
    f.box((c+e)*.5*k,0.,top+.008*k,(e-c)*k+.02*k,.35*k,.025*k,lack)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*k,s*.17*k,.085*k),(u*k,s*.216*k,.085*k),.085*k,'Gummi',n=7)
    for s in (-1,1):
        f.box(.5*k,s*.14*k,.17*k,.012*k,.08*k,.04*k,'Weißlicht')
        f.box(-.5*k,s*.15*k,.18*k,.012*k,.07*k,.04*k,'Rotlicht')


lacke = ('Weiß','Schwarz','Zink','Blau','Rot','Nachtblau','Weiß','Hellblau','Zink','Gelb','Grün')


def baum(f, family, h, r, rng, count=11, name='Crown clusters • Linden', stamm=True):
    """A full broadleaf crown made of sprays, dark below and pale at the top, on a short trunk."""
    if stamm:
        f.tube((0.,0.,-.05),(.02*h,0.,h*.6),.045*h**.7,'Rinde',.026*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        t = (i+.5)/count
        a = 2.39996*i+.7*rng.random()
        q = .7*r*sqrt(max(.03,1.-(2.*t-.9)**2))*rng.uniform(.82,1.1)
        size = r*rng.uniform(.44,.58)*(1.-.2*t)*(11./count)**.2
        crown.spray(q*cos(a),q*sin(a),h*(.4+.5*t),size,size,.86*size,'%s %d'%(family,min(5,max(1,1+round(2.6*t)+rng.randint(0,1)))),rng,n=6)
    crown.finish_crown(first)


def kiefer(f, h, rng):
    """A wind-bent coastal pine: a leaning trunk below flat tufts."""
    lean = .16*h
    f.line([(0.,0.,-.05),(.3*lean,0.,.4*h),(lean,0.,.8*h)],.028*h,'Rinde',n=5)
    crown = f.child(name='Crown clusters • Kiefern')
    first = len(crown.parts.faces)
    for i in range(5):
        a = 2.4*i+rng.random()
        q, s = .2*h*sqrt((i+.2)/5), h*rng.uniform(.17,.24)
        crown.spray(lean+q*cos(a),q*sin(a),h*(.98-.055*i),s,s,.42*s,'Kiefer %d'%rng.randint(2,4),rng,n=6)
    crown.finish_crown(first)


def busch(f, r, rng, bloom=None):
    g = f.child(name='Terrace flowers • Beete')
    g.lump(0.,0.,r*.8,r,r,r*.85,'Strauch %d'%rng.randint(1,3),rng,n=7)
    if bloom is not None:
        for i in range(5):
            a = 2.4*i+rng.random()
            g.lump(r*.72*cos(a),r*.72*sin(a),r*rng.uniform(.8,1.5),r*.26,r*.26,r*.24,'Blüte %d'%bloom,rng,n=5,bands=2)


# --- Houses ------------------------------------------------------------------------------------

def zugewandt(f, x, d):
    """True if a wall of the frame with this normal can be seen from the camera."""
    return (x*f.x+d*f.d).dot(xyz(0.,1.,0.)) < .06


def sattel(g, b, t, h, rise, wand, dach, over=.09, dick=.045):
    """A pitched roof over a gable of width b. The ridge runs t metres along +d, the gable walls are included."""
    g.prism([(-b*.5,h),(b*.5,h),(0.,h+rise)],0.,t,wand)
    k = rise/(b*.5)
    for s in (-1,1):
        e, low = s*(b*.5+over), h-over*k
        vs = [(e,-over,low),(0.,-over,h+rise),(0.,t+over,h+rise),(e,t+over,low)]
        vs = vs+[(x,d,z+dick) for x,d,z in vs]
        fs = [(4,5,6,7),(3,2,1,0),(0,4,7,3),(0,1,5,4),(2,3,7,6)]
        g.shape(vs,fs if s < 0 else [q[::-1] for q in fs],dach)


def walm(f, w, l, h, rise, dach, over=.1):
    """A hipped roof centred on the frame."""
    a, b = w*.5+over, l*.5+over
    if a >= b:
        r = max(.03,a-.8*b)
        ridge = [(-r,0.,h+rise),(r,0.,h+rise)]
    else:
        r = max(.03,b-.8*a)
        ridge = [(0.,-r,h+rise),(0.,r,h+rise)]
    p, q = ridge
    c = [(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h)]
    for face in (([c[0],c[1],q,p],[c[2],c[3],p,q],[c[1],c[2],q],[c[3],c[0],p]) if a >= b else ([c[1],c[2],q,p],[c[3],c[0],p,q],[c[0],c[1],p],[c[2],c[3],q])):
        f.face(face,dach)
    f.face(c[::-1],'Gesims')


def reihe(g, w, z, count, size, rng, warm=False, bank_=False):
    """A row of windows on a wall that looks towards -d, centred on the frame."""
    for i in range(count):
        x = ((i+.5)/count-.5)*w
        panel(g,x,-.007,z,size[0]+.05,size[1]+.05,'Rahmen')
        panel(g,x,-.013,z,*size,scheibe(rng,warm))
        if bank_:
            g.box(x,-.03,z-size[1]*.5-.035,size[0]+.08,.05,.025,'Rahmen')


def haus(f, w, l, h, wand, dach, rng, *, trauf=False, steil=1.02, gauben=0, laden=False, glas=(.17,.25), schorn=True, nah=False):
    """A house with its front at d=0. trauf turns the ridge parallel to the street, otherwise the gable faces it."""
    f.box(0.,l*.5,h*.5-.08,w,l,h+.16,wand)
    b, t = (l,w) if trauf else (w,l)
    rise = steil*b*.5
    g = f.child(w*.5,l*.5,0.,90.) if trauf else f
    sattel(g,b,t,h,rise,wand,dach)
    n = max(1,round(h/.62))
    s = h/n
    for x,d,a,m,q in ((0.,0.,0.,w,trauf),(w*.5,l*.5,90.,l,not trauf),(-w*.5,l*.5,-90.,l,not trauf)):
        e = f.child(x,d,0.,a)
        if not zugewandt(e,0.,-1.):
            continue
        k = max(1,round((m-.12)/.36))
        for j in range(n):
            if j == 0 and a == 0.:
                if laden:
                    panel(e,0.,-.012,.3,.86*m,.42,fenster[rng.choice((3,5,4))])
                    e.box(0.,-.09,.56,.92*m,.2,.04,rng.choice(('Rot','Blau','Weiß','Grün','Gelb')))
                    continue
                panel(e,0.,-.008,.27,.26,.54,'Rahmen')
                panel(e,0.,-.014,.25,.2,.48,rng.choice(('Tür','Blau','Grün','Eiche','Rot')))
                for u in (-1,1):
                    reihe(e.child(u*(.25*m+.08)),.5*m-.2,.36,max(1,k//2),glas,rng,bank_=nah)
                continue
            reihe(e,m-.1,(j+.58)*s,k,glas,rng,bank_=nah)
        if not q:                                   # windows in the gable
            if b > 1.1:
                reihe(e,b*.52,h+.27*rise,2,(.15,.22),rng)
            if rise > .7:
                reihe(e,.2,h+.66*rise,1,(.1,.13),rng)
    if trauf:
        for i in range(gauben):
            x = ((i+.5)/gauben-.5)*w*.86
            z = h+.42*rise
            e = f.child(x,.42*l*.5-.1)
            e.box(0.,.16,z,.3,.36,.3,'Rahmen')
            panel(e,0.,-.026,z+.01,.18,.2,scheibe(rng))
            sattel(e.child(0.,-.02),.36,.36,z+.14,.17,'Rahmen',dach,.03,.02)
    if schorn:
        x, d = (rng.uniform(-.3,.3)*w,l*.5) if trauf else (.02,rng.uniform(.4,.8)*l)
        f.box(x,d,h+rise+.06,.15,.17,.36,'Klinker')
        f.box(x,d,h+rise+.25,.19,.21,.035,'Beton')
    return h+rise


def veranda(f, w, d, h, rng, farbe='Weiß'):
    """The glazed wooden porch in front of a captain's house."""
    f.box(0.,-d*.5,.1,w,d,.24,farbe)
    f.box(0.,-d*.5,.22+(h-.28)*.5,w-.05,d-.05,h-.28,fenster[rng.choice((2,3,5,4))])
    n = max(4,round(w/.17))
    for i in range(n+1):
        f.box((i/n-.5)*(w-.02),-d+.012,.22+(h-.28)*.5,.026,.03,h-.28,farbe)
    for s in (-1,1):
        for j in range(1,3):
            f.box(s*(w*.5-.012),-d+d*j/2.4,.22+(h-.28)*.5,.03,.026,h-.28,farbe)
    f.box(0.,-d+.008,.22+(h-.28)*.66,w,.03,.022,farbe)
    f.box(0.,-d*.5-.02,h-.03,w+.08,d+.08,.06,farbe)


def kapitaenshaus(f, w, l, h, wand, dach, rng, balkon=False):
    """A captain's house on the Alter Strom: gable, glazed porch, a door beside it."""
    top = haus(f,w,l,h,wand,dach,rng,steil=1.12,nah=True)
    vh = min(.66,h*.92)
    veranda(f.child(.0,0.),w*.84,.44,vh,rng)
    if balkon:                                       # a railing on top of the porch
        for i in range(9):
            f.box((i/8-.5)*w*.82,-.42,vh+.1,.018,.018,.2,'Weiß')
        f.box(0.,-.42,vh+.2,w*.85,.028,.024,'Weiß')
        for s in (-1,1):
            f.box(s*w*.41,-.22,vh+.2,.024,.42,.024,'Weiß')
    for s in (-1,1):                                 # verge boards follow the slope
        f.beam((s*(w*.5+.09),-.1,h-.1),(0.,-.1,top+.02),.075,.02,'Rahmen')


def villa(f, w, l, n, wand, dach, rng, *, h=.56, eckturm=0, lauben=True):
    """A white resort house of four or five floors with tiers of verandas in front."""
    top = n*h+.16
    f.box(0.,l*.5,top*.5-.08,w,l,top+.16,wand)
    f.box(0.,l*.5,top+.02,w+.16,l+.16,.07,'Rahmen')
    f.box(0.,l*.5,.17+h,w+.05,l+.05,.04,'Rahmen')
    walm(f.child(0.,l*.5),w,l,top+.055,.36*min(w,l),dach)
    for x,d,a,m in ((0.,0.,0.,w),(w*.5,l*.5,90.,l),(-w*.5,l*.5,-90.,l)):
        e = f.child(x,d,0.,a)
        if zugewandt(e,0.,-1.):
            for j in range(n):
                reihe(e,m-.16,.16+(j+.52)*h,max(2,round((m-.2)/.38)),(.18,.31 if j else .34),rng,j == 0)
    if lauben and zugewandt(f,0.,-1.):               # carved wooden loggias
        b = .52*w
        for j in range(n-1):
            z = .16+(j+1)*h
            f.box(0.,-.2,z-.02,b,.42,.045,'Rahmen')
            for i in range(9):
                f.box((i/8-.5)*(b-.03),-.4,z+.1,.016,.016,.18,'Weiß')
            f.box(0.,-.4,z+.2,b,.03,.026,'Weiß')
            for i in range(4):
                f.box((i/3-.5)*(b-.04),-.395,z-.5*h,.036,.036,h,'Weiß')
        z = .16+(n-1)*h
        for i in range(4):
            f.box((i/3-.5)*(b-.04),-.395,z+.5*h,.036,.036,h,'Weiß')
        sattel(f.child(0.,-.44),b+.06,.46,z+h,.34,'Rahmen',dach,.05,.03)
    if eckturm:
        g = f.child(eckturm*w*.5,.1)
        lathe(g,[(-.1,.36),(top+.36,.36)],wand,10)
        for j in range(n+1):
            for a in (-45.,0.,45.):
                panel(g.child(0.,0.,0.,a),0.,-.352,.16+(j+.5)*h,.13,.28,scheibe(rng))
        lathe(g,[(top+.36,.44),(top+.44,.44),(top+.7,.26),(top+1.15,.015)],rng.choice(('Kupfer','Schiefer',dach)),10)
    return top


belegt = []                                           # reserved ground as (x, d, radius)


def frei_fuer(x, d, r):
    return all(hypot(x-a,d-b) > r+q for a,b,q in belegt)


strasse = curve([(-1.7,-6.),(-1.9,1.),(-2.7,5.),(-4.1,9.),(-5.4,13.),(-6.4,17.),(-7.2,21.),(-7.8,25.),(-8.2,30.),(-8.4,38.),(-8.4,46.)],.1)
waende = ('Putz weiß','Putz weiß','Putz creme','Putz creme','Putz gelb','Klinker','Klinker','Putz blau','Putz rosa','Klinker hell','Putz grün','Putz grau')
daecher = ('Pfannen rot','Pfannen rot','Pfannen rot','Pfannen hell','Pfannen hell','Pfannen braun','Schiefer')


def alter_strom(rng):
    """Captains' houses in a row above the quay, their gables and glazed porches towards the boats."""
    farben = [('Putz weiß','Pfannen rot'),('Putz gelb','Pfannen hell'),('Klinker','Pfannen braun'),('Putz blau','Pfannen rot'),('Putz creme','Pfannen rot'),('Putz weiß','Schiefer'),('Klinker hell','Pfannen hell'),
              ('Putz rosa','Pfannen rot'),('Putz weiß','Pfannen hell'),('Klinker','Pfannen rot'),('Putz grün','Pfannen braun'),('Putz creme','Pfannen hell'),('Putz weiß','Pfannen rot')]
    f = Frame('Am Strom • Kapitänshäuser')
    s, k = 107, 0
    while s < len(strasse) and strasse[s][1] < 15.6:
        p = strasse[s]
        x, d = beside(p,1.75*klein(p[1]))
        q = klein(d)
        w, l, h = rng.uniform(1.62,1.86)*q, 2.5*q, rng.choice((.72,.78,1.18,.8,1.26))*q
        kapitaenshaus(f.child(x,d,boden(d),degrees(p[2])+189.),w,l,h,*farben[k%len(farben)],rng,k%3 == 1)
        m = beside(p,(1.75+1.25)*klein(p[1]))
        belegt.append((*m,1.15*q))
        s += round((w+.12)/.1)
        k += 1


def ort(rng):
    """The village behind the Alter Strom: low houses along lanes, a few taller hotels, trees in the yards."""
    f = Frame('Warnemünde • Häuser')
    laub = Frame('Warnemünde • Bäume')
    rand = festland+festland[:1]
    for zeile,(front,links) in enumerate(((5.5,False),(6.7,True),(10.6,False),(11.8,True),(15.7,False),(16.9,True),(20.8,False),(22.,True),(25.9,False))):
        s = 60+rng.randint(0,12)
        while s < len(strasse):
            p = strasse[s]
            k = klein(p[1])
            x, d = beside(p,front*k)
            q = klein(d)
            trauf = rng.random() < .42
            w, l = (rng.uniform(1.7,2.5) if trauf else rng.uniform(1.35,1.75))*q, rng.uniform(1.65,1.9)*q
            s += max(8,round((w+rng.choice((.06,.1,.34))*q)/.1))
            m = beside(p,(front+(.95 if links else -.95))*k)
            if not (3.6 < d < 35.) or not frei_fuer(*m,1.02*q) or m[0] > quer([(a,b) for a,b,_ in promenade],m[1])-8.2 or m[0] < -9.:
                continue
            if not innen(festland,np.array([m[0]]),np.array([m[1]]))[0] or abstand(rand,np.array([m[0]]),np.array([m[1]]))[0] < 1.5*q:
                continue
            gross = rng.random() < .16
            haus(f.child(x,d,boden(d)-.02,degrees(p[2])+(180. if links else 0.)+rng.uniform(-2.,2.)),w,l,(rng.uniform(1.5,1.9) if gross else rng.choice((.68,.74,.8,1.24,1.3)))*q,
                 rng.choice(waende),rng.choice(daecher),rng,trauf=trauf,gauben=rng.choice((0,1,2,2)) if trauf else 0,laden=zeile in (0,1) and rng.random() < .35,glas=(.17*q,.25*q))
            belegt.append((*m,.95*q))
            if rng.random() < .34:                    # a tree in the yard behind
                a, b = beside(p,(front+(2.35 if links else -2.35))*k)
                if frei_fuer(a,b,.3) and 3.6 < b < 34.:
                    baum(laub.child(a,b,boden(b)),'Linde',1.5*q*rng.uniform(.8,1.2),.62*q,rng,9 if b < 18. else 6)


def kirche(rng):
    """The neo-Gothic parish church, seen from the north: tower on the right, choir on the left."""
    x, d = 3.95, 19.6
    belegt.append((x-.6,d,2.3))
    bd.put(bd.church(5.8,wall='brick',trim='stone',roof='slate',cap='copper',head='spire',nave=.62,crossing='turret',slim=1.12),'Kirche Warnemünde',x-.9,d,boden(d),radians(72.))
    uhr = Frame('Kirchturmuhr',x-.9,d,boden(d),72.).child(0.,-2.14,1.872)
    for k in range(4):
        g = uhr.child(0.,0.,0.,90.*k)
        if zugewandt(g,0.,-1.):
            ring = [(.236*sin(pi*i/8),-.522,.236*cos(pi*i/8)) for i in range(17)]
            g.line(ring,.014,'Schwarz',n=4)
            for a,r,dick in ((305.,.12,.02),(60.,.19,.014)):          # ten past ten
                g.tube((0.,-.524,0.),(r*sin(radians(a)),-.524,r*cos(radians(a))),dick,'Schwarz',.6*dick,n=4)
    f = Frame('Kirchplatz')
    for i in range(9):
        a = radians(200.+17.*i)
        baum(f.child(x-.4+2.5*cos(a),d+1.6*sin(a),boden(d+1.6*sin(a))),'Linde',1.25,.55,rng,7)


def laternen_im_ort(rng):
    """Street lamps between the houses, most of them hidden behind the roofs."""
    f = Frame('Warnemünde • Laternen')
    for x,d,watts in ((1.6,6.2,1.),(3.6,9.4,1.),(.4,12.6,1.),(4.2,15.4,1.2),(-1.6,17.4,1.),(1.2,22.6,1.),(8.,18.,1.2),(11.8,14.,1.2),(14.6,18.6,1.),(10.4,25.,1.),(6.4,27.4,1.)):
        k = klein(d)
        f.child(x,d,boden(d)).light('Laterne',(0.,0.,1.7*k),16.*watts*k*k,.3,'ffb56a')
    f.child(3.3,17.2,boden(17.)).light('Kirche',(0.,0.,.4),34.,.3,'ffcf98',(0.,2.6,3.6))


def kurhaus(rng):
    """The low white Kurhaus of the 1920s in its garden behind the promenade."""
    x, d = 11.7, .2
    belegt.append((x,d,3.))
    f = Frame('Kurhaus',x,d,0.,46.)
    f.box(0.,1.2,.66,5.4,1.9,1.5,'Putz weiß')
    f.box(0.,1.2,1.44,5.6,2.1,.08,'Rahmen')
    walm(f.child(0.,1.2),5.4,1.9,1.48,.62,'Pfannen rot')
    # The rounded hall towards the sea.
    lathe(f.child(0.,.3),[(-.1,1.25),(1.62,1.25)],'Putz weiß',28)
    lathe(f.child(0.,.3),[(1.62,1.34),(1.7,1.34)],'Rahmen',28)
    lathe(f.child(0.,.3),[(1.7,1.3),(2.2,.5),(2.34,.02)],'Kupfer',28)
    for i in range(15):
        a = radians(-168.+156.*i/14)
        g = f.child(0.,.3,0.,degrees(a)+90.)
        panel(g,0.,-1.256,.72,.19,1.05,fenster[(5,3,2,4)[i%4]])
        g.tube((.13,-1.27,.05),(.13,-1.27,1.6),.028,'Weiß',n=5)
    for s in (-1,1):
        g = f.child(s*2.,.25)
        reihe(g,1.3,.42,4,(.2,.5),rng,True)
        reihe(g,1.3,1.1,4,(.2,.3),rng)
    for i,y in enumerate((-2.7,2.7)):
        g = f.child(y,1.2,0.,90. if y > 0. else -90.)
        if zugewandt(g,0.,-1.):
            reihe(g,1.5,.42,4,(.2,.44),rng,True)
            reihe(g,1.5,1.1,4,(.2,.3),rng)
    for i in range(12):
        schirm(f.child((i%6-2.5)*.72,-1.75-.62*(i//6),.0),rng,('Weiß','Rot')[i%2],1.)
    f.light('Kurhaus',(-1.8,-2.4,.4),16.,.3,'ffd9a4',(-.6,.3,1.2))
    for i in range(16):
        busch(f.child((i/15-.5)*5.2,-2.9+.1*sin(1.7*i),.0),.16,rng,(0,1,3,4)[i%4])


def seeseite(rng):
    """Promenade, dunes, the Seestraße and the row of villas and hotels that follows the bend of the beach."""
    f = Frame('Seepromenade')
    lines = promenade[52:]
    ribbon(f,promenade[3:],-2.1,-.06,(boden,-.022),'Platten')
    ribbon(f,lines,-3.9,-2.1,(boden,-.03),'Rasen')
    ribbon(f,lines,-5.7,-3.9,(boden,-.024),'Asphalt')
    ribbon(f,lines,-6.6,-5.7,(boden,-.012),'Platten')
    for r in (-3.9,-5.7):
        ribbon(f,lines,r-.04,r+.04,(boden,.01),'Granit')
    for p in lines[4::6]:
        x, d = beside(p,-4.8)
        f.child(x,d,boden(d)-.016,degrees(p[2])).box(0.,0.,0.,.7,.05,.008,'Weiß')
    licht = Frame('Seepromenade • Laternen')
    laub = Frame('Seepromenade • Bäume')
    wagen = Frame('Seestraße • Autos')
    for i,p in enumerate(promenade[8::15]):
        x, d = beside(p,-.36)
        if d < 26.:
            laterne(licht.child(x,d,boden(d)),1.1*klein(d),4.4,i%2 == 0 and d < 16.)
    for i,p in enumerate(lines[2::8]):
        x, d = beside(p,-3.05)
        if d < 48.:
            baum(laub.child(x,d,boden(d)),'Linde',1.45*klein(d)*rng.uniform(.85,1.15),.64*klein(d),rng,10 if d < 6. else 7 if d < 20. else 5)
    for i in range(24):
        p = lines[min(len(lines)-1,6+int(i*8.3)+rng.randint(0,4))]
        x, d = beside(p,-4.35 if i%2 else -5.25)
        if d < 44.:
            auto(wagen.child(x,d,boden(d)-.02,degrees(p[2])+(0. if i%2 else 180.)),.66*klein(d),lacke[rng.randrange(len(lacke))],rng.random() < .2)
    leute('Seepromenade • Gäste',[(*beside(p,rng.uniform(-1.8,-.4)),0.,rng.choice((1,2,2,3))) for p in promenade[6:120:3] if rng.random() < .8],rng,.33)
    rad = Frame('Seepromenade • Radfahrer')
    for i in (30,58,74,96,118,131):
        p = promenade[i]
        radler(rad.child(*beside(p,-1.95),boden(p[1])-.02,degrees(p[2])+(0. if i%4 else 180.)),rng)
    sitz = Frame('Seepromenade • Bänke')
    for p in promenade[10:150:9]:
        bank(sitz.child(*beside(p,-1.72),boden(p[1])-.02,degrees(p[2])),.6)
    f = Frame('Seestraße • Villen')
    s, k = 46, 0
    while s < len(lines):
        p = lines[s]
        x, d = beside(p,-6.75)
        q = klein(d)
        if d > 50.:
            break
        w, l, n = rng.uniform(1.9,3.)*q, rng.uniform(1.8,2.2)*q, (3,4,3,5,2,4,3,3,4,2)[k%10]
        m = beside(p,-6.75-l*.5)
        luecke = rng.choice((.3,.5,1.5,1.9))
        s += round((w+luecke*q)/.25)
        if not frei_fuer(*m,.45*w):
            continue
        if luecke > 1.:                              # a garden between the houses
            a, b = beside(lines[min(len(lines)-1,s-round((.5*w+.5*luecke*q)/.25))],-7.5)
            baum(laub.child(a,b,boden(b)),'Buche',1.9*q,.8*q,rng,9 if b < 12. else 6)
        villa(f.child(x,d,boden(d)-.02,degrees(p[2])),w,l,n,('Putz weiß','Putz creme','Putz weiß','Putz gelb','Putz blau','Putz weiß','Putz rosa','Putz grau')[k%8],('Pfannen rot','Schiefer','Pfannen hell','Pfannen braun','Schiefer')[k%5],rng,
              h=.56*q,eckturm=rng.choice((0,0,-1,1)),lauben=rng.random() < .8)
        belegt.append((*m,.6*w))
        k += 1


def duenen(rng):
    """A bank of sand held by marram grass, brushwood fences and boardwalks to the beach."""
    line = promenade[44:]
    n, m = len(line)-1, 12
    def at(i, j):
        p, v = line[i], j/m
        r = -.08+2.7*v
        x, d = beside(p,r)
        s = .25*i
        low = float(sand(np.array([x]),np.array([d]))[0])
        weg = min(abs((s-3.+4.6)%9.2-4.6)/.62,1.)               # cut by the boardwalks
        e = min(1.,i/7.)*weg**2*klein(d)
        crest = (.36+.14*sin(.9*s)+.09*sin(2.3*s+1.))*sin(pi*min(1.,v*1.06))**1.25*(1.+.25*sin(3.1*s+5.*v))
        z = boden(d)-.03+(low-boden(d)+.01)*float(ease((v-.1)/.8))
        return xyz(x,d,z+e*crest)
    grid_mesh('Shore turf',n,m,at,'Düne')
    gras = Frame('Terrace flowers • Strandhafer')
    zaun = Frame('Dünenzaun')
    stege = Frame('Strandzugänge')
    for i in range(n*11):
        p = line[rng.randrange(n)]
        s = .25*line.index(p)
        if abs((s-3.+4.6)%9.2-4.6) < .62 or s < 1.2 or p[1] > 34.:
            continue
        v = rng.uniform(.16,.84)
        x, d = beside(p,-.08+2.7*v)
        low = float(sand(np.array([x]),np.array([d]))[0])
        z = boden(d)-.03+(low-boden(d)+.01)*float(ease((v-.1)/.8))+klein(d)*(.36+.14*sin(.9*s)+.09*sin(2.3*s+1.))*sin(pi*min(1.,v*1.06))**1.25*(1.+.25*sin(3.1*s+5.*v))
        h = rng.uniform(.13,.27)*klein(d)
        for j in range(5):
            a = 2*pi*(j+rng.random())/5
            u, w = .34*h*cos(a), .34*h*sin(a)
            e, g = .07*h*sin(a), -.07*h*cos(a)
            gras.face([(x-e,d-g,z-.02),(x+e,d+g,z-.02),(x+u+.12*h,d+w,z+h)],'Strandhafer %d'%rng.randint(1,5))
    for i,p in enumerate(line[3::3]):
        x, d = beside(p,2.75)
        z = float(sand(np.array([x]),np.array([d]))[0])
        s = .25*(3+3*i)
        if abs((s-3.+4.6)%9.2-4.6) < .8 or d > 30.:
            continue
        zaun.tube((x,d,z-.05),(x,d,z+.3),.018,'Holz',n=4)
        g, e = beside(line[min(n,6+3*i)],2.75)
        w = float(sand(np.array([g]),np.array([e]))[0])
        for h in (.12,.24):
            zaun.tube((x,d,z+h),(g,e,w+h),.007,'Holz',n=3)
    for i in range(12,n,37):                                     # every 9.2 metres
        p = line[i]
        if p[1] > 34.:
            break
        for j in range(26):
            r = -.02+.16*j
            x, d = beside(p,r)
            z = max(float(sand(np.array([x]),np.array([d]))[0]),boden(d)-.03-.09*r)+.05
            stege.child(x,d,z,degrees(p[2])).box(0.,0.,0.,.74*klein(d),.13,.035,'Steg')


def vorplatz(rng):
    """The square around the lighthouse and the Teepott, with steps down to the beach."""
    f = Frame('Leuchtturmplatz')
    lathe(f.child(*turm,-.045),[(-.02,3.1),(.026,3.1)],'Platten',40)
    lathe(f.child(*turm,-.045),[(0.,2.2),(.034,2.2)],'Granit',36)
    lathe(f.child(*turm,-.045),[(0.,2.08),(.042,2.08)],'Platten',36)
    stufen = promenade[3:47]                       # from the wall of the mole to the first dune
    for k in range(4):
        r, z = .3*k, -.024-.062*k
        ribbon(f,stufen,r if k else -.09,r+.3,z,'Granit' if k%2 else 'Platten')
        for a,b in zip(stufen,stufen[1:]):
            p, q = beside(a,r+.3), beside(b,r+.3)
            f.face([(*p,z-.1),(*q,z-.1),(*q,z),(*p,z)],'Granit')
    g = Frame('Leuchtturmplatz • Flaggen')
    for i,(tuch,m) in enumerate(((mecklenburg,15),(rostock,3),(deutsch,3))):
        flagge(g.child(-.1+.66*i,-8.4-.12*i,0.,-14.),2.3,.72,tuch,.2,6,m)
    laub = Frame('Leuchtturmplatz • Bäume')
    for x,d,h in ((-.7,-2.2,1.6),(-.55,1.4,1.5),(4.5,1.5,1.8),(5.7,2.6,2.),(4.2,4.4,1.7),(7.2,2.,1.8),(8.9,1.4,1.7),(6.4,5.,1.9),(9.4,4.2,1.8),(10.6,6.2,1.9),(11.6,8.,1.9)):
        if frei_fuer(x,d,.2):
            baum(laub.child(x,d,boden(d)),'Linde',h,.76,rng,14)
            belegt.append((x,d,.5))
    licht = Frame('Leuchtturmplatz • Laternen')
    for x,d in ((-1.1,-6.4),(-1.2,-1.),(1.4,-8.6),(3.4,2.6),(9.4,-7.6)):
        laterne(licht.child(x,d,0.),1.15,4.6)
    leute('Leuchtturmplatz • Besucher',[(rng.uniform(-.9,2.2),rng.uniform(-9.4,-2.),0.,rng.choice((1,2,2,3,4))) for _ in range(20)]
          +[(rng.uniform(2.6,9.),rng.uniform(-10.6,-9.6),-.02,rng.choice((1,2,2,3))) for _ in range(9)]
          +[(turm[0]+2.4*cos(a),turm[1]-2.4*abs(sin(a)),0.,2) for a in (.4,.9,1.5,2.3,2.8)],rng,.33)
    for i in range(7):
        bank(f.child(turm[0]+2.7*cos(radians(200.+22.*i)),turm[1]+2.7*sin(radians(200.+22.*i)),-.01,290.+22.*i),.62)
    for x,d,tuch in ((-.5,-7.2,'Rot'),(3.,-9.,'Blau')):          # an ice-cream cart and a smoked-fish stand
        h = f.child(x,d,-.02,rng.uniform(-20.,20.))
        h.box(0.,0.,.22,.62,.36,.36,'Weiß')
        h.box(0.,-.01,.34,.64,.38,.05,tuch)
        for u in (-.26,.26):
            h.tube((u,0.,.3),(u,0.,.78),.014,'Weiß',n=4)
        lathe(h,[(.74,.46),(.78,.45),(.94,.02)],tuch,4,0.)
        mensch(h.child(.1,.32,0.,180.),rng,.33)


def am_kai(rng):
    """The promenade on the quay of the Alter Strom."""
    f, laub, licht = Frame('Am Strom • Kai'), Frame('Am Strom • Linden'), Frame('Am Strom • Laternen')
    ufermauer('Am Strom • Kaimauer',festland[festland.index((-80.,54.)):],breite=.21,step=1.2)      # the whole bank, from the Warnow to the mouth
    k = [p for p in strasse if -8.6 < p[1] < 16.]
    for i,p in enumerate(k[14::17]):
        q = klein(p[1])
        if i%2 == 0 and p[1] > 1.:
            baum(laub.child(*beside(p,.92*q),boden(p[1])),'Linde',1.2*q,.44*q,rng,9)
        elif i%2:
            laterne(licht.child(*beside(p,.36*q),boden(p[1])),.95*q,4.4,i%4 == 1)
    leute('Am Strom • Spaziergänger',[(*beside(p,rng.uniform(.4,1.15)*klein(p[1])),boden(p[1]),rng.choice((1,2,2,3))) for p in k[10::5] if rng.random() < .75],rng,.32)
    for i,p in enumerate(k[8::13]):
        q = klein(p[1])
        x, d = beside(p,.12*q)
        f.tube((x,d,boden(d)),(x,d,boden(d)+.13*q),.045*q,'Eisen',.06*q,n=6)
    for i,p in enumerate(k[30::21]):                             # café tables in front of the porches
        q = klein(p[1])
        if p[1] > 4.:
            schirm(f.child(*beside(p,1.1*q),boden(p[1])),rng,('Weiß','Rot','Blau','Gelb')[i%4],.86*q)


# --- Boats and ships -----------------------------------------------------------------------------

def rumpf(f, l, beam, farbe, streifen, sheer=1., spiegel=False, deck='Eiche'):
    """Swept hull along x with a sheer stripe, a gunwale and an inboard side."""
    last = None
    for u,b,h in ((-.49,.72 if spiegel else .3,.97),(-.4,.9 if spiegel else .66,.87),(-.2,.99,.8),(0.,1.,.76),
                  (.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.72,-.035*l),(.95,.4*top),(1.02,.88*top),(1.05,top),(.9,top),(.86,.76*top))
        flanks = [[((u*.98 if j < 2 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate(('Unterwasser',farbe,farbe,streifen,streifen,'Holz')):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],farbe)
        last = flanks


def tuch(f, a, b, c, bauch, mat, n=4, streifen=None):
    """A bellied triangular sail between tack a, clew b and head c."""
    rows = []
    for j in range(n+2):
        t = j/(n+1.)
        row = []
        for i in range(n+1):
            u = i/n
            p = [a[k]+(b[k]-a[k])*u*(1.-t)+(c[k]-a[k])*t for k in range(3)]
            q = sin(pi*u)*(1.-t)*sin(pi*min(1.,.3+.7*t))
            row.append(tuple(p[k]+bauch[k]*q for k in range(3)))
        rows.append(row)
    for j,(low,up) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            f.face([low[i],low[i+1],up[i+1],up[i]],streifen if streifen and j in (1,2) else mat)


def yacht(f, l, band, wind=1., segel=True):
    """A sailing yacht under way or moored with its sails stowed."""
    rumpf(f,l,.29*l,'Weiß',band,.85,True)
    f.box(-.02*l,0.,.13*l,.36*l,.17*l,.06*l,'Weiß')
    f.box(0.,0.,.135*l,.27*l,.176*l,.026*l,'Glas')
    m = 1.32*l
    f.tube((.08*l,0.,.1*l),(.08*l,0.,m),.01*l,'Edelstahl',.006*l,n=4)
    f.tube((.08*l,0.,.23*l),(-.4*l,.06*l*wind,.25*l),.012*l,'Edelstahl',n=4)
    if not segel:
        f.tube((.06*l,0.,.27*l),(-.36*l,.05*l*wind,.285*l),.026*l,band,n=5)
        for x in (.5,-.48):
            f.tube((.08*l,0.,.98*m),(x*l,0.,.13*l),.004*l,'Edelstahl',n=3)
        return
    tuch(f,(.06*l,0.,.27*l),(-.39*l,.07*l*wind,.28*l),(.07*l,0.,.99*m),(0.,.09*l*wind,0.),'Segeltuch',4,band)
    tuch(f,(.5*l,0.,.17*l),(.02*l,.13*l*wind,.24*l),(.1*l,0.,.9*m),(0.,.08*l*wind,0.),'Segeltuch',4)


def gaffel(f, l, segel='Lohe', masten=2, gesetzt=True, rumpffarbe='Schwarz'):
    """A gaff-rigged coaster or Zeesen boat with tanned sails."""
    rumpf(f,l,.25*l,rumpffarbe,'Weiß',1.05)
    f.box(-.24*l,0.,.16*l,.16*l,.12*l,.09*l,'Eiche')
    f.box(.12*l,0.,.13*l,.2*l,.11*l,.04*l,'Grün')
    f.tube((.46*l,0.,.18*l),(.74*l,0.,.26*l),.012*l,'Eiche',.006*l,n=5)
    stand = ((.17,.92),(-.2,.8)) if masten == 2 else ((.08,1.),)
    for x,h in stand:
        f.tube((x*l,0.,.05*l),(x*l,0.,h*l),.014*l,'Eiche',.007*l,n=6)
        for s in (-1,1):
            f.tube((x*l,0.,.72*h*l),((x-.03)*l,s*.12*l,.14*l),.003*l,'Schwarz',n=3)
        foot, reach = .25*l, .33*l if masten == 2 else .5*l
        a, b, c, e = (x*l-.02*l,0.,foot),(x*l-reach,.05*l,foot+.02*l),(x*l-.78*reach,.07*l,.8*h*l),(x*l-.02*l,0.,.63*h*l)
        f.tube(a,b,.01*l,'Eiche',n=4)
        if not gesetzt:
            f.tube((a[0],0.,foot+.03*l),(b[0],b[1],foot+.045*l),.025*l,segel,n=5)
            continue
        f.tube(e,c,.008*l,'Eiche',n=4)
        g = [[tuple((p[k]+(q[k]-p[k])*u)+(.05*l*sin(pi*u)*sin(pi*(.2+.7*t)) if k == 1 else 0.) for k in range(3)) for u in (0.,.33,.67,1.)]
             for t,p,q in [(t,[a[k]+(e[k]-a[k])*t for k in range(3)],[b[k]+(c[k]-b[k])*t for k in range(3)]) for t in (0.,.3,.65,1.)]]
        for low,up in zip(g,g[1:]):
            for i in range(3):
                f.face([low[i],low[i+1],up[i+1],up[i]],segel)
        tuch(f,e,(c[0],c[1],c[2]+.01*l),(x*l,0.,.97*h*l),(0.,.02*l,0.),segel,2)
    x, h = stand[0]
    f.tube((x*l,0.,.95*h*l),(.73*l,0.,.26*l),.003*l,'Schwarz',n=3)
    if gesetzt:
        tuch(f,(.72*l,0.,.27*l),(.24*l,.07*l,.24*l),(x*l+.02*l,0.,.86*h*l),(0.,.05*l,0.),segel if masten == 1 else 'Segeltuch',3)
        tuch(f,(.52*l,0.,.21*l),(.2*l,.05*l,.23*l),(x*l+.01*l,0.,.7*h*l),(0.,.04*l,0.),segel,3)


def kutter(f, l, farbe, dach='Orange', netz=True):
    """A Baltic fishing cutter: high bow, wheelhouse aft, a net drum and red floats."""
    rumpf(f,l,.31*l,farbe,'Weiß',1.3,True)
    f.box(-.2*l,0.,.27*l,.22*l,.17*l,.24*l,'Weiß')
    f.box(-.2*l,0.,.335*l,.226*l,.176*l,.06*l,'Glas')
    f.box(-.2*l,0.,.4*l,.26*l,.21*l,.02*l,dach)
    f.tube((-.2*l,0.,.4*l),(-.21*l,0.,.72*l),.012*l,'Weiß',.008*l,n=5)
    f.tube((-.21*l,-.09*l,.6*l),(-.21*l,.09*l,.6*l),.006*l,'Weiß',n=4)
    f.lump(-.21*l,0.,.72*l,.012*l,.012*l,.012*l,'Weißlicht',n=5,bands=2)
    f.tube((.14*l,0.,.15*l),(.14*l,0.,.62*l),.013*l,'Ocker',.009*l,n=5)
    f.tube((.14*l,0.,.24*l),(-.06*l,0.,.52*l),.009*l,'Ocker',n=4)
    for a,b in (((.14*l,0.,.61*l),(.49*l,0.,.27*l)),((.14*l,0.,.61*l),(-.2*l,0.,.7*l)),((.14*l,0.,.61*l),(-.06*l,0.,.52*l))):
        f.tube(a,b,.0035*l,'Schwarz',n=3)
    f.tube((-.42*l,-.1*l,.2*l),(-.42*l,.1*l,.2*l),.055*l,'Grün',n=9)
    if netz:
        for i in range(7):
            f.lump(.02*l+.028*l*i,(-1)**i*.05*l,.17*l,.02*l,.02*l,.02*l,'Orange' if i%3 else 'Gelb',n=6,bands=2)
        for x,y in ((.24,-.06),(.26,.05),(.32,0.)):       # fish boxes
            f.box(x*l,y*l,.17*l,.07*l,.06*l,.05*l,'Hellblau' if y < 0. else 'Weiß')
    f.tube((.02*l,.1*l,.14*l),(.02*l,.1*l,.3*l),.022*l,'Orange',.02*l,n=5)
    f.lump(.02*l,.1*l,.33*l,.022*l,.022*l,.026*l,'Haut',n=5,bands=2)


def fahrgastschiff(f, l, band='Blau'):
    """An excursion boat of the harbour tours with an open sun deck."""
    rumpf(f,l,.24*l,'Weiß',band,.9)
    f.box(-.04*l,0.,.15*l,.7*l,.19*l,.1*l,'Weiß')
    f.box(-.04*l,0.,.205*l,.74*l,.21*l,.012*l,band)
    for s in (-1,1):
        g = f.child(-.04*l,s*.095*l,0.,90.+90.*s)
        for i in range(12):
            panel(g,(i/11-.5)*.64*l,-.004*l,.155*l,.042*l,.05*l,fenster[(3,5,4)[i%3]])
        f.box(-.12*l,s*.1*l,.25*l,.56*l,.005*l,.005*l,'Edelstahl')
    for i in range(14):                                    # guests on the benches
        x, y = (-.38+.036*i)*l, (-.06,0.,.06)[i%3]*l
        f.tube((x,y,.21*l),(x,y,.255*l),.012*l,stoffe[(3*i)%len(stoffe)],n=5)
        f.lump(x,y,.268*l,.009*l,.009*l,.011*l,'Haut',n=5,bands=2)
    f.box(.2*l,0.,.25*l,.13*l,.15*l,.08*l,'Weiß')
    panel(f.child(.267*l,0.,0.,90.),0.,-.003*l,.262*l,.13*l,.04*l,'Glas')
    f.tube((.17*l,0.,.29*l),(.16*l,0.,.42*l),.006*l,'Weiß',n=4)
    f.lump(.16*l,0.,.42*l,.01*l,.01*l,.01*l,'Weißlicht',n=5,bands=2)


def lotsenboot(f, l):
    """The pilots' orange and white launch."""
    rumpf(f,l,.3*l,'Orange','Weiß',1.05,True)
    prism(f,[(-.3*l,-.1*l),(.1*l,-.1*l),(.2*l,0.),(.1*l,.1*l),(-.3*l,.1*l)],.11*l,.3*l,'Weiß')
    prism(f,[(-.24*l,-.103*l),(.1*l,-.103*l),(.2*l,0.),(.1*l,.103*l),(-.24*l,.103*l)],.2*l,.265*l,'Glas','Weiß')
    f.tube((-.12*l,0.,.3*l),(-.15*l,0.,.5*l),.01*l,'Weiß',n=4)
    f.box(-.13*l,0.,.42*l,.02*l,.16*l,.02*l,'Weiß')


def tonne(f, h, farbe):
    """A lateral buoy of the fairway."""
    lathe(f,[(-.1*h,.24*h),(.08*h,.24*h),(.14*h,.12*h),(.8*h,.05*h)],farbe,8)
    f.lump(0.,0.,.9*h,.08*h,.08*h,.09*h,'Rotlicht' if farbe == 'Rot' else 'Grünlicht',n=6)


def schiffsrumpf(f, l, b, stations, bands, deck='Weiß', rake=.36, z0=-.02):
    """A big ship's hull: stations are (u, share of the beam, height), bands (height share, tone) from the water up."""
    last = None
    tones = ['Unterwasser']+[t for _,t in bands]
    def schott(flanks, vorn):
        for j,tone in enumerate(tones):
            quad = [flanks[0][j],flanks[1][j],flanks[1][j+1],flanks[0][j+1]]
            f.face(quad if vorn else quad[::-1],tone)
    for u,q,h in stations:
        rails = [(.84,z0),(.94,0.)]+[(.95+.05*(z/h),z) for z,_ in bands[:-1]]+[(1.,h)]
        lean = max(0.,u-.24)*rake
        flanks = [[((u-lean*(1.-max(0.,z)/h))*l,s*q*w*b,z*l) for w,z in rails] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate(tones):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            schott(flanks,False)
        last = flanks
    schott(last,True)


def deckshaus(f, l, a, e, w, z0, z1, mat, nose=.03, heel=.01):
    """A tier of the superstructure with bevelled corners, from a to e along the ship."""
    prism(f,[(a*l,-.8*w),((a+heel)*l,-w),((e-nose)*l,-w),(e*l,-.45*w),(e*l,.45*w),((e-nose)*l,w),((a+heel)*l,w),(a*l,.8*w)],z0*l,z1*l,mat)


def kreuzfahrer(f, l, rng):
    """A white cruise ship, bow towards +x: tiers of balconies, orange lifeboats, a glazed pool deck and a blue funnel."""
    b = .066*l
    schiffsrumpf(f,l,b,((-.5,.86,.052),(-.47,.97,.052),(-.4,1.,.052),(.2,1.,.052),(.3,.93,.054),(.38,.74,.058),(.44,.47,.064),(.485,.17,.07),(.5,.02,.073)),((.009,'Nachtblau'),(.013,'Hellblau'),(1.,'Weiß')))
    step = .0137
    tiers = ((-.485,.35),(-.485,.35),(-.48,.345),(-.475,.34),(-.47,.33),(-.462,.32),(-.45,.31),(-.44,.3),(-.43,.29))
    for k,(a,e) in enumerate(tiers):
        z = .052+step*k
        w = b*(.8 if k == 0 else 1. if k < 8 else .94)
        deckshaus(f,l,a,e,w,z,z+step*.99,'Weiß')
        if k:
            deckshaus(f,l,a-.004,e+.004,w*1.03,z-.0014,z+.0014,'Weiß')
        n = round((e-a-.05)*l/.24)
        for s in (-1,1):
            g = f.child((a+e-.02)*.5*l,s*w,0.,90.+90.*s)
            if not zugewandt(g,0.,-1.):
                continue
            for i in range(n):
                x = ((i+.5)/n-.5)*(e-a-.05)*l
                if k == 0:
                    panel(g,x,-.006,(z+.45*step)*l,.17,.1,scheibe(rng,True))
                    continue
                panel(g,x,-.006,(z+.5*step)*l,.2,.78*step*l,fenster[rng.choice((0,1,2,2,3,3,4,5,5))])
                g.box(x+.12,-.025,(z+.5*step)*l,.016,.05,.9*step*l,'Weiß')
            if k:                                         # glass parapets in front of the cabins
                g.box(0.,-.052,(z+.2*step)*l,(e-a-.05)*l,.008,.28*step*l,'Glasdach' if k%3 else 'Hellblau')
        g = f.child(e*l,0.,0.,90.)
        for i in range(5):
            panel(g,(i-2)*w*.18,-.006,(z+.5*step)*l,w*.15,.6*step*l,scheibe(rng,True))
        g = f.child(a*l,0.,0.,-90.)
        if zugewandt(g,0.,-1.):
            for i in range(7):
                panel(g,(i-3)*w*.22,-.006,(z+.5*step)*l,w*.18,.6*step*l,scheibe(rng,True))
    top = .052+step*len(tiers)
    for s in (-1,1):
        g = f.child(0.,s*b*.82,0.,90.+90.*s)
        if zugewandt(g,0.,-1.):
            for i in range(9):                            # lifeboats in their recess
                x = -s*(-.36+.074*i)*l
                g.lump(x,-.055,.0585*l,.029*l,.0085*l,.0062*l,'Orange',n=8,bands=4)
                g.box(x,-.055,.0632*l,.05*l,.014*l,.0036*l,'Weiß')
            panel(g,-s*.06*l,-b*.21,(.052+5*step)*l,.05*l,6.6*step*l,fenster[5])            # the glazed atrium
            for i in range(6):
                g.box(-s*.06*l+(i/5-.5)*.05*l,-b*.215,(.052+5*step)*l,.018,.02,6.6*step*l,'Weiß')
    # Bridge with wings, glass roof over the pool, slide, funnel and masts.
    f.box(.292*l,0.,(top-1.5*step)*l,.03*l,2.3*b,.8*step*l,'Weiß')
    panel(f.child(.3076*l,0.,0.,90.),0.,-.004,(top-1.45*step)*l,2.24*b,.42*step*l,'Glas')
    deckshaus(f,l,-.42,.27,.86*b,top,top+.0025,'Steg')
    deckshaus(f,l,-.04,.25,.74*b,top+.0025,top+.017,'Glasdach')
    for i in range(12):
        f.box((-.03+.0235*i)*l,0.,(top+.0105)*l,.003*l,1.5*b,.0165*l,'Weiß')
    deckshaus(f,l,.12,.255,.6*b,top+.017,top+.028,'Weiß')
    f.box(-.33*l,0.,(top+.0035)*l,.1*l,b,.006*l,'Weiß')
    f.box(-.33*l,0.,(top+.0045)*l,.08*l,.72*b,.006*l,'Türkis')
    f.line([((-.4+.012*i)*l,.46*b*cos(1.1*i),(top+.044-.0042*i)*l) for i in range(10)],.0035*l,'Gelb',n=6)
    f.prism([(-.25*l,top*l),(-.13*l,top*l),(-.155*l,(top+.052)*l),(-.25*l,(top+.062)*l)],-.3*b,.6*b,'Nachtblau')
    f.prism([(-.2505*l,(top+.03)*l),(-.1435*l,(top+.03)*l),(-.148*l,(top+.0385)*l),(-.2505*l,(top+.0385)*l)],-.31*b,.62*b,'Weiß')
    for x in (-.235,-.21,-.18):
        f.tube((x*l,0.,(top+.05)*l),((x-.004)*l,0.,(top+.071)*l),.0065*l,'Schwarz',n=7)
    f.tube((.2*l,0.,(top+.028)*l),(.192*l,0.,(top+.072)*l),.006*l,'Weiß',.003*l,n=6)
    f.box(.195*l,0.,(top+.052)*l,.007*l,.045*l,.004*l,'Weiß')
    for x,s,r in ((.09,-.5,.0105),(.09,.5,.0105),(-.09,-.5,.009),(-.09,.5,.009)):
        f.lump(x*l,s*b,(top+.017+r)*l,r*l,r*l,r*l,'Weiß',n=9,bands=5)
    for i in range(34):                                   # travellers along the rail
        x, y = rng.uniform(-.4,-.05)*l, rng.choice((-1,1))*rng.uniform(.6,.8)*b
        f.tube((x,y,(top+.0025)*l),(x,y,(top+.0095)*l),.0022*l,rng.choice(stoffe),n=4)
    for s in (-1,1):
        for i in range(26):
            f.lump((-.41+.0265*i)*l,s*.86*b,(top+.01)*l,.018,.018,.018,'Laterne',n=4,bands=2)


def faehrschiff(f, l, rng):
    """A double-ended hybrid ferry to Denmark with a rotor sail amidships."""
    b = .1*l
    schiffsrumpf(f,l,b,((-.5,.3,.092),(-.46,.72,.09),(-.4,.94,.088),(-.3,1.,.088),(.3,1.,.088),(.4,.94,.09),(.46,.72,.095),(.5,.3,.1)),((.022,'Nachtblau'),(.028,'Türkis'),(1.,'Weiß')),rake=.12)
    for k,(a,e,w) in enumerate(((-.42,.42,.98),(-.38,.38,.98),(-.33,.34,.9),(-.2,.26,.62))):
        z, h = .09+.032*k, .031
        deckshaus(f,l,a,e,w*b,z,z+h,'Weiß',.03,.03)
        deckshaus(f,l,a-.005,e+.005,w*b*1.02,z+h-.003,z+h+.0012,'Türkis' if k == 1 else 'Weiß',.03,.03)
        n = round((e-a-.08)*l/.3)
        for s in (-1,1):
            g = f.child((a+e)*.5*l,s*w*b,0.,90.+90.*s)
            if zugewandt(g,0.,-1.):
                for i in range(n):
                    panel(g,((i+.5)/n-.5)*(e-a-.08)*l,-.006,(z+.5*h)*l,.2,.13,scheibe(rng,True))
        for s in (-1,1):
            g = f.child((e if s > 0 else a)*l,0.,0.,90.*s)
            if zugewandt(g,0.,-1.):
                for i in range(6):
                    panel(g,(i-2.5)*.15*w*b,-.006,(z+.52*h)*l,.12*w*b,.13,'Glas' if k == 3 else scheibe(rng,True))
    top = .09+.032*4
    for s in (-1,1):                                      # seams of the closed bow doors, the bridge
        g = f.child(s*.5*l,0.,0.,90.*s)
        for x in (-.2,0.,.2):
            g.box(x*b,-.002*l,.061*l,.022,.02,.062*l,'Zink')
        g.box(0.,-.002*l,.0925*l,.42*b,.02,.022,'Zink')
        f.box(s*.2*l,0.,(top+.012)*l,.07*l,1.9*b,.022*l,'Weiß')
        panel(f.child(s*(.2+.0355)*l,0.,0.,90.*s),0.,-.003,(top+.014)*l,1.86*b,.013*l,'Glas')
    lathe(f.child(-.02*l,0.,top*l),[(0.,.03*l),(.01*l,.03*l),(.012*l,.021*l),(.2*l,.021*l),(.201*l,.028*l),(.208*l,.028*l)],'Weiß',14)
    f.box(-.13*l,0.,(top+.02)*l,.05*l,.9*b,.045*l,'Türkis')
    for y in (-.3,.3):
        f.tube((-.13*l,y*b,(top+.04)*l),(-.135*l,y*b,(top+.066)*l),.006*l,'Schwarz',n=6)
    f.tube((.1*l,0.,top*l),(.1*l,0.,(top+.09)*l),.004*l,'Weiß',n=4)
    f.box(.1*l,0.,(top+.06)*l,.006*l,.05*l,.004*l,'Weiß')
    f.lump(.1*l,0.,(top+.092)*l,.005*l,.005*l,.005*l,'Weißlicht',n=5,bands=2)
    for i in range(24):
        x, y = rng.uniform(-.3,.3)*l, rng.choice((-1,1))*rng.uniform(.66,.84)*b
        f.tube((x,y,(.09+.032*3)*l),(x,y,(.09+.032*3+.02)*l),.0045*l,rng.choice(stoffe),n=4)


def moewe(f, k, lift):
    f.lump(0.,0.,0.,.085*k,.03*k,.032*k,'Weiß',n=5)
    for s in (-1,1):
        f.face([(.045*k,s*.02*k,.01),(.02*k,s*.13*k,.02+lift),(-.03*k,s*.13*k,.02+lift),(-.045*k,s*.02*k,.01)][::s],'Weiß')
        f.face([(.02*k,s*.13*k,.02+lift),(-.05*k,s*.27*k,.01+.6*lift),(-.03*k,s*.13*k,.02+lift)][::s],'Zink')


# --- Life on the beach -----------------------------------------------------------------------------

def strandkorb(f, k, stoff):
    """A hooded wicker chair for two, striped inside."""
    f.box(0.,0.02*k,.19*k,.66*k,.5*k,.36*k,'Korb')
    f.box(0.,-.28*k,.09*k,.6*k,.14*k,.1*k,'Weiß')
    f.box(0.,-.02*k,.39*k,.56*k,.42*k,.05*k,stoff)
    vs = [(s*.34*k,y*k,z*k) for s in (-1,1) for y,z in ((.27,.36),(.4,.98),(.28,1.12),(-.14,1.06),(-.2,.9),(-.06,.36))]
    f.shape(vs,[(0,1,2,3,4,5),(11,10,9,8,7,6),(0,6,7,1),(1,7,8,2),(2,8,9,3)],'Korb')
    for i in range(5):                                    # striped cushion and lining
        x = (i-2)*.126*k
        tone = stoff if i%2 == 0 else 'Weiß'
        f.face([(x-.063*k,.2*k,.42*k),(x+.063*k,.2*k,.42*k),(x+.063*k,.32*k,1.*k),(x-.063*k,.32*k,1.*k)],tone)
        f.face([(x-.063*k,.32*k,1.*k),(x+.063*k,.32*k,1.*k),(x+.063*k,-.13*k,1.035*k),(x-.063*k,-.13*k,1.035*k)],tone)
        f.box(x,-.165*k,1.*k,.126*k,.02*k,.1*k,tone)


def gast(f, rng, pose, h=.35, handtuch=True):
    """Someone in a swimsuit: standing, sitting, lying on a towel or up to the waist in the sea."""
    h *= rng.choice((.68,.94,1.,1.,1.06)) if pose != 'lie' else 1.
    skin, suit = rng.choice(('Haut','Haut','Haut hell','Haut hell','Haut dunkel')), rng.choice(stoffe[1:])
    woman, hair = rng.random() < .5, rng.choice(('Haar','Haar blond','Haar blond'))
    k = h/.47
    if pose in ('lie','sit') and handtuch:
        f.box(0.,0.,.008,.27*k,.6*k,.016,rng.choice(stoffe))
    if pose == 'lie':
        f.lump(0.,.06*k,.045*k,.075*k,.13*k,.042*k,skin if not woman else suit,n=6,bands=3)
        f.lump(0.,-.06*k,.04*k,.07*k,.06*k,.038*k,suit,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.035*k,-.08*k,.035*k),(s*.05*k,-.26*k,.028*k),.026*k,skin,.018*k,n=4)
        f.lump(0.,.23*k,.05*k,.04*k,.045*k,.042*k,hair,n=6,bands=2)
        return
    if pose == 'sit':
        f.tube((0.,.06*k,.02),(0.,.1*k,.21*k),.055*k,skin if not woman else suit,.065*k,n=6)
        f.lump(0.,.05*k,.045*k,.075*k,.07*k,.045*k,suit,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.035*k,.03*k,.045*k),(s*.045*k,-.1*k,.12*k),.03*k,skin,.025*k,n=4)
            f.tube((s*.045*k,-.1*k,.12*k),(s*.045*k,-.2*k,.02),.025*k,skin,.018*k,n=4)
        f.lump(0.,.1*k,.265*k,.036*k,.04*k,.044*k,skin,n=6,bands=2)
        f.tube((0.,.11*k,.27*k),(0.,.11*k,.315*k),.042*k,hair,.026*k,n=6)
        return
    if pose == 'swim':
        f.lump(0.,0.,.03*k,.1*k,.06*k,.04*k,suit,n=6,bands=2)
        f.lump(.1*k,0.,.07*k,.045*k,.045*k,.05*k,hair,n=6,bands=2)
        f.tube((.06*k,.03*k,.05*k),(.2*k,.1*k,.02*k),.02*k,skin,n=4)
        return
    low = .4*h if pose == 'wade' else 0.                  # up to the thighs in the water
    for s in (-1,1):
        f.tube((s*.05*h,rng.uniform(-.06,.06)*h,-low),(s*.045*h,0.,.46*h-low),.04*h,skin,.05*h,n=4)
        f.tube((s*.11*h,0.,.76*h-low),(s*.17*h,rng.uniform(-.1,.1)*h,.46*h-low),.028*h,skin,n=3)
    f.tube((0.,0.,.42*h-low),(0.,0.,.55*h-low),.1*h,suit,.095*h,n=6)
    f.tube((0.,0.,.55*h-low),(0.,0.,.8*h-low),.09*h,suit if woman else skin,.12*h,n=6)
    f.lump(0.,0.,.9*h-low,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h-low),(0.,.01*h,1.*h-low),.076*h,hair,.045*h,n=6)


def sonnenschirm(f, rng, k):
    a, b = rng.choice((('Weiß','Blau'),('Weiß','Rot'),('Gelb','Orange'),('Hellblau','Weiß'),('Grün','Weiß'),('Rosa','Weiß')))
    lean = rng.uniform(-.16,.16)
    f.tube((0.,0.,0.),(lean*k,0.,.92*k),.012*k,'Weiß',n=4)
    n = 8
    ring = [(lean*k+.46*k*cos(2*pi*i/n),.46*k*sin(2*pi*i/n),.74*k) for i in range(n)]
    for i in range(n):
        f.face([ring[i],ring[(i+1)%n],(lean*k,0.,.96*k)],a if i%2 else b)


def strandleben(rng):
    """Rows of wicker chairs, towels, a lifeguard tower, nets and people down to the water's edge."""
    koerbe, volk, dinge = Frame('Strandkörbe'), Frame('Badegäste'), Frame('Strandsachen')
    lang = .25*(len(promenade)-1)
    # Paths across the sand stay clear.
    wege = [12.+9.2*i for i in range(9)]
    def frei_weg(t, w=.62):
        return min(abs(t-q) for q in wege) > w and abs(t-1.6) > .5
    def an_der_mole(x, d, r):
        return x < 6. and abstand(westmole,np.array([x]),np.array([d]))[0] < r
    besetzt = []
    farben = ('Blau','Blau','Rot','Grün','Hellblau','Gelb','Nachtblau','Orange')
    turmort = (10.2,46.)
    felder = ((21.,.44),(33.4,.42))
    for r in range(8):
        t = .9+.5*(r%2)
        while t < lang:
            p = promenade[min(len(promenade)-1,int(4*t))]
            u = uferlinie[min(len(uferlinie)-1,int(round(4*t*(len(uferlinie)-1)/(len(promenade)-1))))]
            k, breit = klein(p[1]), hypot(p[0]-u[0],p[1]-u[1])
            q = 1.-((1.7 if p[0] < 9.4 else 3.2)+1.26*r)*k/breit
            t0 = t
            t += 1.02*k*rng.uniform(.94,1.1)
            if q*breit < 3.3*k or p[1] > 30.:
                continue
            x, d, z, way = strandort(t0,q)
            if not frei_weg(t0) or rng.random() < .12 or an_der_mole(x,d,1.75) or any(abs(t0-a) < 1.75 and abs(q-b) < .13 for a,b in felder):
                continue
            strandkorb(koerbe.child(x+rng.uniform(-.06,.06),d+rng.uniform(-.06,.06),z-.01,way+rng.choice((-22.,-14.,-8.,0.,8.))),.56*k,farben[rng.randrange(len(farben))])
            besetzt.append((x,d,.42*k))
            if rng.random() < .5:
                a, b, c, way = strandort(t0+rng.uniform(-.2,.2),q-.6*k/breit)
                gast(volk.child(a,b,c,rng.uniform(0.,360.)),rng,rng.choice(('lie','sit','sit','stand')),.35*k)
    for _ in range(330):
        t, q = rng.uniform(.6,lang*.94), rng.betavariate(1.1,2.3)*.86+.02
        x, d, z, way = strandort(t,q)
        k = klein(d)
        if d > 32. or an_der_mole(x,d,1.7) or any(hypot(x-a,d-b) < r+.12 for a,b,r in besetzt) or any(abs(t-a) < 1.6 and abs(q-b) < .12 for a,b in felder):
            continue
        pose = rng.choice(('stand','stand','sit')) if q < .14 else rng.choice(('lie','lie','sit','stand'))
        gast(volk.child(x,d,z,rng.uniform(0.,360.)),rng,pose,.35*k,q > .14)
        if q > .16 and rng.random() < .2:
            sonnenschirm(dinge.child(x+.2,d+.1,z),rng,.66*k)
        elif q > .16 and rng.random() < .16:
            a = dinge.child(x+.26,d,z,rng.uniform(0.,180.))
            tone = rng.choice(stoffe[1:])
            for w in (0.,72.,144.,216.,288.):           # a canvas windbreak
                e = a.child(.34*cos(radians(w*.5)),.34*sin(radians(w*.5)))
                e.box(0.,0.,.09,.02,.2,.18,tone if w%144. else 'Weiß')
        besetzt.append((x,d,.2*k))
    # Bathers in the shallows and swimmers behind the first breakers.
    for _ in range(130):
        t, out = rng.uniform(1.6,lang*.72), rng.choice((.3,.7,1.2,1.7,2.4,3.2,4.4,5.4))*rng.uniform(.8,1.25)
        i = min(len(uferlinie)-1,int(round(4*t*(len(uferlinie)-1)/(len(promenade)-1))))
        x, d = beside(uferlinie[i],out)
        if d > 26. or an_der_mole(x,d,1.8):
            continue
        gast(volk.child(x,d,wasser(d)+.02,rng.uniform(0.,360.)),rng,'stand' if out < .45 else 'wade' if out < 1.9 else 'swim',.35*klein(d))
    # The lifeguards' tower with its red and yellow flag.
    x, d, z, way = strandort(10.6,.2)
    f = Frame('Rettungsturm',x,d,z,way)
    for a in (-1,1):
        for b in (-1,1):
            f.tube((a*.46,b*.4,-.1),(a*.34,b*.3,1.05),.035,'Weiß',n=5)
    f.box(0.,0.,1.07,1.1,.98,.06,'Steg')
    f.box(0.,.06,1.42,.76,.68,.66,'Weiß')
    panel(f,0.,-.29,1.46,.6,.36,'Glas')
    f.box(0.,.04,1.8,1.02,.96,.07,'Rot')
    for i in range(6):
        f.box(.62+.11*i,.2,.95-.17*i,.14,.4,.03,'Steg')
    for u in (-.52,.52):
        f.tube((u,-.46,1.1),(u,-.46,1.36),.012,'Weiß',n=4)
    f.tube((-.52,-.46,1.36),(.52,-.46,1.36),.014,'Weiß',n=4)
    flagge(f.child(-.48,.4,1.1),1.7,.5,lambda i,j: 'Gelb' if j < 2 else 'Rot',.3,5,4)
    mensch(f.child(.32,-.38,1.1,20.),rng,.33)
    # Volleyball nets with two teams.
    for a,b in felder:
        x, d, z, way = strandort(a,b)
        k = klein(d)
        g = dinge.child(x,d,z,way+90.)
        for s in (-1,1):
            g.tube((0.,s*.85*k,-.05),(0.,s*.85*k,.72*k),.02*k,'Eiche',n=5)
        for h in (.44,.52,.6,.68):
            g.tube((0.,-.85*k,h*k),(0.,.85*k,h*k),.006*k,'Weiß',n=3)
        for i in range(8):
            mensch_ = volk.child(*[(x+u*cos(radians(way))-v*sin(radians(way))) if c == 0 else (d+u*sin(radians(way))+v*cos(radians(way))) for u,v in [(rng.uniform(-.7,.7)*k,(.3+.75*rng.random())*k*(1 if i%2 else -1))] for c in (0,1)],z,rng.uniform(0.,360.))
            gast(mensch_,rng,'stand',.36*k)
    # Pedal boats and dinghies drawn up on the sand.
    for i in range(6):
        x, d, z, way = strandort(5.2+.62*i,.1)
        g = dinge.child(x,d,z,way+90.+rng.uniform(-6.,6.))
        for s in (-1,1):
            g.lump(0.,s*.13,.07,.36,.07,.07,('Gelb','Blau','Rot')[i%3],n=8,bands=4)
        g.box(-.05,0.,.15,.3,.26,.05,'Weiß')
        g.box(-.2,0.,.24,.04,.26,.16,('Gelb','Blau','Rot')[i%3])
    for i in range(5):
        x, d, z, way = strandort(26.4+.7*i,.12)
        if d < 22.:
            f = Frame('Jollen',x,d,z+.06,way+90.)
            rumpf(f,.95,.32,'Weiß',('Blau','Rot','Türkis')[i%3],.7,True)
            f.tube((.12,0.,.05),(.12,0.,1.3),.01,'Edelstahl',n=4)


def auf_see(rng):
    """Everything that floats in front of the beach and between the moles."""
    f = Frame('Fähre')
    x, d, way, l, _ = fahrt[0]
    faehrschiff(f.child(x,d,wasser(d),way),l,rng)
    f = Frame('Segelboote')
    for (x,d,way,l,_),art in zip(fahrt[1:],('zeese','yacht','lotse','zweimaster','yacht','ausflug','yacht')):
        g = f.child(x,d,wasser(d)+.01,way)
        if art == 'zeese':
            gaffel(g,l,'Lohe',1,True,'Eiche')
        elif art == 'zweimaster':
            gaffel(g,l,'Lohe',2)
        elif art == 'lotse':
            lotsenboot(g,l)
        elif art == 'ausflug':
            fahrgastschiff(g,l,'Rot')
        else:
            yacht(g,l,rng.choice(('Blau','Rot','Türkis')),rng.choice((-1.,1.)))
    for x,d,way,l in ((-18.6,-39.,30.,1.7),(-21.,-31.,160.,1.4),(14.6,-52.,150.,1.6),(21.,-38.,20.,1.7),(-11.4,-53.,-20.,1.9),(23.4,-23.,-160.,1.3)):
        yacht(f.child(x,d,wasser(d)+.01,way),l,rng.choice(('Blau','Rot','Grün','Orange')),rng.choice((-1.,1.)))
    f = Frame('Tonnen')
    for x,d,h,tone in ((-1.2,-49.6,.95,'Grün'),(-9.4,-44.,.95,'Rot'),(-10.6,-33.4,.8,'Rot')):
        tonne(f.child(x,d,wasser(d)),h,tone)
    for i in range(16):                                   # yellow floats keep boats away from the swimmers
        t = 3.+2.6*i
        k = min(len(uferlinie)-1,int(4*t))
        x, d = beside(uferlinie[k],7.6)
        f.lump(x,d,wasser(d)+.05,.1,.1,.1,'Gelb',n=7,bands=4)
    f = Frame('Stehpaddler')
    for x,d,way in ((6.4,-34.4,10.),(7.6,-35.6,-14.),(14.2,-29.4,40.),(-.6,-38.4,80.)):
        g = f.child(x,d,wasser(d)+.03,way)
        g.lump(0.,0.,0.,.46,.11,.03,rng.choice(('Weiß','Türkis','Gelb')),n=9,bands=3)
        gast(g.child(0.,0.,.03,90.),rng,'stand',.36)
        g.tube((.1,-.12,.02),(.02,.02,.4),.008,'Eiche',n=3)
    f = Frame('Möwen')
    for i in range(34):
        x, d, z = ((rng.uniform(-9.,-2.),rng.uniform(-48.,-34.),rng.uniform(1.4,4.6)) if i < 12 else (rng.uniform(-6.6,-2.),rng.uniform(-8.,6.),rng.uniform(1.6,4.4)) if i < 24
                   else (rng.uniform(2.,16.),rng.uniform(-30.,-16.),rng.uniform(1.6,4.)))
        moewe(f.child(x,d,z,rng.uniform(0.,360.)),1.,rng.uniform(-.03,.08))


# --- Alter Strom, Mittelmole and Hohe Düne ---------------------------------------------------------

def liegeplaetze(rng):
    """Cutters, excursion boats and yachts along both quays of the Alter Strom, between their mooring piles."""
    f, pfahl = Frame('Alter Strom • Boote'), Frame('Alter Strom • Dalben')
    west, ost = curve([p for p in westkai],.1), curve([p for p in ostkai],.1)
    for line,seite,folge,start in ((west,-1.,('kutter','ausflug','yacht','kutter','zeese','kutter','yacht','kutter'),16),
                                   (ost,1.,('ausflug','kutter','kutter','yacht','ausflug','kutter','zeese','kutter','yacht'),22)):
        i, k = start, 0
        while k < len(folge) and i < len(line)-8:
            art, q = folge[k], klein(line[i][1])
            l = dict(kutter=2.15,ausflug=2.9,yacht=1.55,zeese=1.9)[art]*q*rng.uniform(.93,1.07)
            j = min(len(line)-1,i+round(.5*l/.1))
            p = line[j]
            breit = dict(kutter=.33,ausflug=.36,yacht=.25,zeese=.27)[art]*q
            x, d = beside(p,seite*(breit+.1))
            g = f.child(x,d,wasser(d)+.01,degrees(p[2])+(180. if seite < 0. else 0.)+rng.uniform(-3.,3.))
            if art == 'kutter':
                kutter(g,l,('Blau','Rot','Grün','Nachtblau','Türkis')[(k+int(seite > 0.))%5],('Orange','Weiß','Blau')[k%3])
            elif art == 'ausflug':
                fahrgastschiff(g,l,('Blau','Rot')[k%2])
            elif art == 'zeese':
                gaffel(g,l,'Lohe',1,False,'Eiche')
            else:
                yacht(g,l,('Blau','Rot','Türkis')[k%3],1.,False)
            a, b = beside(line[min(len(line)-1,i+round((l+.17)/.1))],seite*(2.1*breit+.14))
            pfahl.tube((a,b,wasser(b)-.3),(a,b,boden(b)+.02*q),.055*q,'Holz',n=6)
            pfahl.tube((a,b,boden(b)+.02*q),(a,b,boden(b)+.08*q),.058*q,'Weiß',.03*q,n=6)
            i += round((l+.34)/.1)
            k += 1
    # A trawler comes home up the middle, a couple rows across.
    kutter(f.child(-3.15,-7.4,wasser(-7.4)+.01,82.),1.9,'Blau','Weiß')


def bruecke():
    """The low swing bridge between the town and the Mittelmole."""
    a, b = (quer(westkai,14.4)+.3,14.4), (quer(ostkai,15.2)-.3,15.2)
    h = boden(14.8)+.13
    turn = degrees(atan2(b[1]-a[1],b[0]-a[0]))
    n = hypot(b[0]-a[0],b[1]-a[1])
    f = Frame('Drehbrücke',(a[0]+b[0])*.5,(a[1]+b[1])*.5,h,turn)
    f.box(0.,0.,0.,n,.86,.1,'Weiß')
    f.box(0.,0.,.055,n,.7,.02,'Steg')
    f.tube((0.,0.,-1.),(0.,0.,-.05),.3,'Granit',n=12)
    for s in (-1,1):
        f.line([(-.5*n,s*.4,.3),(.5*n,s*.4,.3)],.014,'Weiß',n=4)
        f.line([(-.34*n,s*.4,.05),(0.,s*.4,.62),(.34*n,s*.4,.05)],.03,'Weiß',n=5)
        for i in range(13):
            x = (i/12-.5)*n
            f.tube((x,s*.4,.05),(x,s*.4,.3),.01,'Weiß',n=4)
    for x,d in ((-.9,.14),(-.2,-.16),(.7,.1),(1.2,-.12)):
        mensch(f.child(x,d,.065,80.),Random(round(9*x)),.29)


def auf_der_mittelmole(rng):
    """The spit between the two arms of the river: fish market, sheds, parked cars and rows of lindens."""
    flaeche('Quay coping',mittelmole,'Pflaster',1.2)
    ufermauer('Mittelmole • Kai',mittelmole+mittelmole[:1])
    f, laub, licht = Frame('Mittelmole • Häuser'), Frame('Mittelmole • Bäume'), Frame('Mittelmole • Laternen')
    def quer_(d, t):
        """Between the Alter Strom (0) and the Neuer Strom (1)."""
        a, b = quer(ostkai,d), quer(neukai,d)
        return a+(b-a)*t
    def richtung(d):
        return degrees(atan2(2.,quer(ostkai,d+1.)-quer(ostkai,d-1.)))
    # The green tip with its flagpole and benches.
    gruen = [(quer_(d,t),d) for d,t in ((-11.,.2),(-11.3,.8),(-8.6,.86),(-7.2,.5),(-8.6,.14))]
    flaeche('Mittelmole • Rasen',gruen,'Rasen',.7,-.025)
    flagge(Frame('Mittelmole • Flagge',quer_(-9.6,.5),-9.6,0.,-20.),2.1,.7,rostock,.2,6,3)
    for i in range(7):
        a = 2*pi*i/7
        busch(f.child(quer_(-9.6,.5)+.34*cos(a),-9.6+.34*sin(a),0.),.13,rng,i%4)
    for x,d in ((.22,-10.6),(.8,-10.4),(.5,-8.)):
        bank(f.child(quer_(d,x),d,0.,rng.choice((170.,190.))),.6)
    # Car park in the middle.
    wagen = Frame('Mittelmole • Autos')
    for i in range(12):
        d = -6.4+.56*i
        for t,s in ((.36,0.),(.72,180.)):
            if rng.random() < .85:
                auto(wagen.child(quer_(d,t),d,0.,s+4.),.6,lacke[rng.randrange(len(lacke))],rng.random() < .25)
    # Sheds and the fish market along the Alter Strom.
    for d,w,l,h,wand,dach in ((1.8,2.3,1.15,.78,'Klinker','Pfannen rot'),(4.6,2.1,1.1,.74,'Putz weiß','Pfannen braun'),(7.4,2.6,1.2,1.3,'Klinker','Pfannen hell'),(10.6,2.3,1.1,.8,'Putz gelb','Pfannen rot'),(13.4,2.,1.1,.78,'Klinker','Pfannen rot')):
        q = klein(d)
        x = quer(ostkai,d)-.86*q
        haus(f.child(x,d,boden(d)-.01,richtung(d)),w*q,l*q,h*q,wand,dach,rng,trauf=True,laden=True)
        g = f.child(x,d,boden(d),richtung(d))
        for i in range(3):                               # stalls on the quay
            e = g.child((i-1)*.7*q,-.44*q)
            e.box(0.,0.,.13*q,.5*q,.24*q,.26*q,'Weiß')
            e.box(0.,-.02,.27*q,.46*q,.2*q,.03*q,'Hellblau')
            for u in (-.24,.24):
                e.tube((u*q,-.1*q,0.),(u*q,-.1*q,.52*q),.012*q,'Weiß',n=4)
            e.face([(-.32*q,-.24*q,.48*q),(.32*q,-.24*q,.48*q),(.32*q,.2*q,.62*q),(-.32*q,.2*q,.62*q)],('Rot','Blau','Weiß')[(i+round(d))%3])
        belegt.append((x-.5,d,1.))
    for d,w,l,h in ((3.4,2.2,1.2,1.24),(9.,2.4,1.2,.8),(12.4,2.,1.2,1.2),(16.,1.6,1.1,.76)):
        q = klein(d)
        haus(f.child(quer(neukai,d)+.5*q+l*q,d,boden(d)-.01,richtung(d)),w*q,l*q,h*q,rng.choice(('Klinker','Putz weiß','Klinker hell')),rng.choice(('Pfannen rot','Teerpappe','Pfannen braun')),rng,trauf=True)
    for i,d in enumerate((-7.6,-5.4,-3.2,-1.,.4,3.,6.2,8.8,11.8,14.8,16.8)):
        q = klein(d)
        for t in ((.1,.92) if d < 1. else (.93,)):
            baum(laub.child(quer_(d,t),d,boden(d)),'Linde',1.35*q*rng.uniform(.85,1.15),.56*q,rng,11 if d < 6. else 8)
    for i,d in enumerate((-10.,-6.2,-2.,2.6,6.6,10.4)):
        laterne(licht.child(quer_(d,.05),d,boden(d)),.95*klein(d),4.4,i in (0,2,4))
    leute('Mittelmole • Leute',[(quer_(d,rng.uniform(.02,.1)),d,boden(d),rng.choice((1,2,2,3))) for d in [-10.+1.05*i for i in range(25)]],rng,.31)
    # The little car ferry that crosses to Hohe Düne all day.
    d = 6.4
    f = Frame('Autofähre',-12.1,d,wasser(d),8.)
    prism(f,[(-1.5,-.3),(-1.2,-.44),(1.2,-.44),(1.5,-.3),(1.5,.3),(1.2,.44),(-1.2,.44),(-1.5,.3)],-.1,.2,'Blau','Asphalt')
    for s in (-1,1):
        f.box(0.,s*.42,.27,2.3,.05,.16,'Weiß')
        f.beam((s*1.5,0.,.2),(s*1.86,0.,.34),.03,.56,'Zink')
    f.box(0.,.3,.6,.5,.2,.7,'Weiß')
    f.box(0.,.28,1.03,.62,.32,.2,'Glas')
    f.box(0.,.28,1.15,.7,.4,.04,'Weiß')
    for i in range(5):
        auto(f.child((i-2)*.52,-.14,.2),.44,lacke[(3*i+1)%len(lacke)],i == 2)


def marineschiff(f, l):
    """A grey navy ship with a pyramid mast and a gun on the bow."""
    schiffsrumpf(f,l,.066*l,((-.5,.86,.05),(-.3,1.,.052),(.1,1.,.056),(.3,.72,.066),(.43,.32,.078),(.5,.02,.088)),((.01,'Schwarz'),(1.,'Marinegrau')),'Marinegrau dunkel')
    for a,e,z0,z1,w in ((-.34,.2,.05,.09,.058),(-.05,.18,.09,.125,.05),(-.28,-.12,.09,.115,.046)):
        deckshaus(f,l,a,e,w*l,z0,z1,'Marinegrau')
    panel(f.child(.181*l,0.,0.,90.),0.,-.002,.112*l,.07*l,.012*l,'Glas')
    f.tube((.02*l,0.,.12*l),(.02*l,0.,.2*l),.03*l,'Marinegrau',.008*l,n=4)
    f.tube((.02*l,0.,.2*l),(.02*l,0.,.25*l),.004*l,'Marinegrau dunkel',n=4)
    f.box(-.2*l,0.,.125*l,.07*l,.06*l,.03*l,'Marinegrau dunkel')
    f.lump(.29*l,0.,.075*l,.02*l,.018*l,.016*l,'Marinegrau',n=8,bands=3)
    f.tube((.3*l,0.,.078*l),(.37*l,0.,.086*l),.004*l,'Marinegrau dunkel',n=5)


def hohe_duene_(rng):
    """The spit on the far side: marina, white resort buildings, a street with lindens, pines and the naval quay."""
    flaeche('Continuous park',hohe_duene,'Rasen',2.2)
    ufermauer('Hohe Düne • Ufer',hohe_duene[:-1],'Kaimauer','Granit',.26)
    weg = curve([(-60.,3.),(-40.,3.4),(-30.,2.6),(-23.,2.),(-19.2,4.),(-17.6,8.4),(-18.6,14.),(-21.4,21.),(-25.,29.)],.4)
    f = Frame('Hohe Düne • Wege')
    ribbon(f,weg,-.52,.52,(boden,-.03),'Asphalt')
    for r in (-.95,.95):
        ribbon(f,weg,r-.4,r+.4,(boden,-.036),'Platten')
    for p in weg[2::3]:
        f.child(p[0],p[1],boden(p[1])-.022,degrees(p[2])).box(0.,0.,0.,.5,.04,.008,'Weiß')
    kai = curve([(-44.,-19.4),(-36.,-16.4),(-26.4,-11.6),(-20.,-9.2),(-16.6,-8.2)],.4)
    ribbon(f,kai,-.9,1.,(boden,-.034),'Platten')
    platz = [(-16.,3.6),(-15.4,7.4),(-17.6,8.6),(-18.2,4.4)]                       # landing of the car ferry
    flaeche('Gravel',platz,'Asphalt',1.,-.032)
    haeuser = [(-18.9,-5.6,3.3,1.5,4,24.),(-22.9,-7.4,3.5,1.5,4,26.),(-27.2,-9.4,3.6,1.5,4,26.),(-31.9,-11.4,3.8,1.6,4,22.),(-19.6,-1.6,2.8,1.4,3,16.),(-23.2,-2.6,3.,1.4,3,18.),(-27.2,-3.6,3.2,1.5,3,16.),(-31.8,-5.,3.2,1.5,3,14.)]
    f = Frame('Hohe Düne • Häuser')
    for i,(x,d,w,l,n,turn) in enumerate(haeuser):
        villa(f.child(x,d,boden(d)-.02,turn),w,l,n,('Putz weiß','Putz creme','Putz weiß','Putz blau')[i%4],('Schiefer','Pfannen rot','Pfannen hell')[i%3],rng,h=.54,lauben=n == 4)
        belegt.append((x-.6*sin(radians(turn)),d+.7,.55*w))
    for x,d,turn in ((-21.,5.2,176.),(-23.4,5.,178.),(-25.8,4.8,180.),(-28.2,4.8,180.),(-19.6,11.6,110.),(-20.3,14.2,106.),(-22.4,8.4,6.),(-24.8,8.2,4.),(-27.4,8.,4.),(-23.4,12.,8.),(-26.,11.8,4.)):
        k = klein(d)
        haus(f.child(x,d,boden(d)-.02,turn),rng.uniform(1.6,2.2)*k,1.6*k,rng.choice((.72,.8,1.2))*k,rng.choice(waende),rng.choice(daecher),rng,trauf=True,gauben=rng.choice((0,1,2)))
        belegt.append((x+.8*sin(radians(turn)),d-.8*cos(radians(turn)),1.3*k))
    wagen, laub, licht = Frame('Hohe Düne • Autos'), Frame('Hohe Düne • Bäume'), Frame('Hohe Düne • Laternen')
    for i,p in enumerate(weg[70::7]):
        k = klein(p[1])
        auto(wagen.child(*beside(p,.26 if i%2 else -.26),boden(p[1])-.025,degrees(p[2])+(0. if i%2 else 180.)),.58*k,lacke[(5*i)%len(lacke)],i%4 == 1)
    for i in range(6):
        auto(wagen.child(-16.5+.05*i,4.4+.62*i,boden(4.4+.62*i)-.028,6.),.54,lacke[(3*i+2)%len(lacke)],i == 3)
    for i,p in enumerate(weg[60::9]):
        k = klein(p[1])
        x, d = beside(p,1.55 if i%2 else -1.55)
        if d > -9. and frei_fuer(x,d,.2):
            baum(laub.child(x,d,boden(d)),'Linde',1.4*k,.58*k,rng,9)
            belegt.append((x,d,.4))
    for i,p in enumerate(kai[14::11]):
        laterne(licht.child(*beside(p,.7),0.),1.,4.4,i in (2,3))
    leute('Hohe Düne • Gäste',[(*beside(p,rng.uniform(-.6,.6)),0.,rng.choice((1,2,2))) for p in kai[16::4]],rng,.31)
    rand = hohe_duene+hohe_duene[:1]
    for i in range(420):
        x, d = rng.uniform(-40.,-16.),rng.uniform(-8.,34.)
        p, q = np.array([x]), np.array([d])
        if abs(x) > lens.reach(d) or not innen(hohe_duene,p,q)[0] or abstand(weg,p,q)[0] < 1.6 or abstand(rand,p,q)[0] < 1.1 or not frei_fuer(x,d,.45) or abstand(kai,p,q)[0] < 1.6:
            continue
        if hypot(x+20.8,d-18.6) < 2.4 or innen(platz,p,q)[0]:
            continue
        k = klein(d)
        belegt.append((x,d,.34 if d > 15. else .55))
        if rng.random() < (.62 if d > 14. else .3):
            kiefer(laub.child(x,d,boden(d),rng.uniform(-30.,30.)),2.1*k*rng.uniform(.8,1.2),rng)
        else:
            baum(laub.child(x,d,boden(d)),'Buche',1.75*k*rng.uniform(.8,1.2),.76*k,rng,8 if d < 10. else 6)
    # Pontoons of the marina, sheltered by the eastern mole.
    steg, boote = Frame('Hohe Düne • Stege'), Frame('Hohe Düne • Yachten')
    for k,(x,d) in enumerate(((-18.6,-12.6),(-22.,-14.2),(-25.6,-15.8),(-29.4,-17.6))):
        turn = 62.
        g = steg.child(x,d,wasser(d)+.16,turn-180.)           # runs out to sea
        n = 9
        g.box(3.3,0.,0.,6.6,.42,.06,'Steg')
        for i in range(5):
            g.tube((1.4*i+.4,.24,-.6),(1.4*i+.4,.24,.5),.05,'Holz',n=5)
        for i in range(n):
            for s in (-1,1):
                if rng.random() < .1:
                    continue
                l = rng.uniform(.95,1.35)
                yacht(boote.child(*[(g.origin.x*C-g.origin.y*S),(g.origin.x*S+g.origin.y*C)],wasser(d)+.01,turn-180.).child(.6+.72*i,s*(.3+.5*l),0.,-90.*s),l,rng.choice(('Blau','Weiß','Rot','Türkis')),1.,False)
    f = Frame('Marinestützpunkt')
    for x,d,l,way in ((-15.65,14.6,5.,-78.),(-17.75,22.2,4.4,-74.)):
        marineschiff(f.child(x,d,wasser(d),way),l)
    g = f.child(-20.8,17.4,boden(18.)-.04,8.)
    g.box(0.,1.2,.45,3.,2.2,.9,'Hallenblech')
    sattel(g.child(0.,.1),3.,2.2,.9,.3,'Hallenblech','Zink',.06,.05)
    for i in range(3):
        panel(g,(i-1)*.95,.088,.36,.74,.66,'Hallenblau')


# --- Passenger quay and shipyard ---------------------------------------------------------------------

def passagierkai(rng):
    """The cruise ship at its pier, with the terminal and its gangways behind the hull."""
    x, d, way = schiff
    f = Frame('Kreuzfahrtschiff',x,d,wasser(d),way)
    kreuzfahrer(f,11.4,rng)
    for u,v,w,z in ((-3.8,2.2,26.,.5),(.4,2.2,26.,.5),(3.9,2.,18.,.5)):
        f.light('Bordwand',(u,v,z+.1),w,.3,'ffe9cc',(u,.6,1.2))
    g = Frame('Terminal',x,d,boden(d),way-180.)                      # x' runs from the bow towards the stern
    hang = lambda u: boden(d+u*sin(radians(way-180.)))-boden(d)
    for i in range(7):
        u = -3.6+1.3*i
        z = hang(u)
        g.box(u,1.92,z+.34,1.24,.86,.72,'Weiß')
        panel(g.child(u,0.),0.,1.48,z+.36,1.1,.5,fenster[(5,3,5)[i%3]])
        g.shape([(u-.68,1.4,z+.72),(u+.68,1.4,z+.72+.02),(u+.68,2.44,z+.72),(u-.68,2.44,z+.72),(u,1.4,z+.92),(u,2.44,z+.92)],[(0,1,4),(3,5,2),(0,4,5,3),(4,1,2,5)],'Zink')
    for u in (-1.6,2.4):
        g.box(u,1.12,hang(u)+.62,.22,.62,.16,'Glasdach')
        g.tube((u,1.24,hang(u)),(u,1.24,hang(u)+.56),.03,'Weiß',n=5)


def portalkran(f, w, h):
    """The big gantry crane of the shipyard: a stiff leg on the right, a hinged one on the left."""
    g = .1*h
    f.box(0.,0.,h-g*.5,w+1.,.4,g,'Kranblau')
    f.box(0.,0.,h-g-.02,w+1.04,.48,.05,'Kranblau dunkel')
    f.box(0.,0.,h+.02,w+1.04,.48,.05,'Kranblau dunkel')
    n = round((w+1.)/.42)
    for i in range(n+1):
        f.box((i/n-.5)*(w+.95),0.,h-g*.5,.03,.425,g,'Kranblau dunkel')
    for s in (-1,1):
        f.beam((w*.5,s*.9,.2),(w*.5-.08,s*.16,h-g),.42,.28,'Kranblau')
        f.tube((-w*.5,s*.9,.2),(-w*.5+.06,s*.05,h-g),.1,'Kranblau',.12,n=8)
        for x in (-w*.5,w*.5):
            f.box(x,s*.9,.14,.3,.52,.16,'Kranblau dunkel')
    f.box(w*.5-.03,0.,.36*h,.32,1.16,.18,'Kranblau')
    f.tube((-w*.5+.02,-.54,.42*h),(-w*.5+.02,.54,.42*h),.06,'Kranblau',n=6)
    f.box(.17*w,0.,h+.16,1.,.5,.22,'Weiß')
    f.box(-.2*w,0.,h-g-.12,.7,.5,.16,'Weiß')
    for x in (-.4,.4):
        for e in (-.1,.1):
            f.tube((x-.2*w+e,0.,h-g),(x-.2*w+.4*e,0.,.62*h),.012,'Eisen',n=3)
    f.box(-.2*w,0.,.6*h,1.1,.1,.07,'Gelb')
    f.box(-.2*w,0.,.52*h,.95,.8,.07*h,'Weiß')
    for i in range(4):
        panel(f,-.2*w+(i-1.5)*.2,-.406,.525*h,.12,.12,'Glas')
    for x in (-w*.5-.46,w*.5+.46):
        f.lump(x,0.,h+.12,.06,.06,.07,'Rotlicht',n=6)
    for i in range(6):
        f.lump((i/5-.5)*w*.9,-.24,h-g-.06,.045,.045,.04,'Weißlicht',n=5,bands=2)
    f.light('Portalkran',(-.2*w,-2.4,h-1.8),26.,.3,'dfe9ff',(0.,0.,h-.3))


def werft(rng):
    """Building halls, slewing cranes and a new hull below the gantry crane."""
    d = 43.4
    k = klein(d)
    portalkran(Frame('Portalkran',-1.05,d,boden(d),6.),3.5,4.7)
    f = Frame('Werft')
    for x,e,w,l,h,wand in ((2.9,42.4,2.6,3.4,2.1,'Hallenblau'),(5.4,44.2,2.6,3.6,1.6,'Hallenblech'),(3.6,48.,3.,3.,1.5,'Hallenblech'),(7.4,41.,2.,2.6,1.2,'Klinker'),(-.4,49.2,2.2,2.,1.,'Klinker')):
        g = f.child(x,e,boden(e)-.03,6.)
        g.box(0.,0.,h*.5,w,l,h,wand)
        sattel(g.child(0.,-l*.5),w,l,h,.12*w,wand,'Zink',.06,.05)
        panel(g,0.,-l*.5-.012,.42*h,.62*w,.8*h,'Weiß' if wand == 'Hallenblau' else 'Hallenblau')
        for i in range(5):
            g.box((i/4-.5)*.62*w,-l*.5-.02,.42*h,.03,.02,.8*h,'Zink')
        for i in range(7):
            panel(g,(i/6-.5)*.88*w,-l*.5-.012,.92*h,.09*w,.1*h,fenster[(3,5,4)[i%3]])
    rumpf(f.child(-3.,40.2,boden(40.2)+.06,166.),3.2,1.,'Grundierung','Grundierung',1.1,True)
    for x,e,h,turn in ((-3.3,46.6,2.6,.5),(1.1,46.4,2.9,2.4),(.6,39.6,2.2,-.6)):
        bd.put(bd.crane(h*k*1.2,'slewing',tone='e0a92e' if h > 2.5 else '3c7fb4'),'Werft • Kräne',x,e,boden(e),turn,haze=.08)


# --- Port, power station and the Hanseatic city -----------------------------------------------------

def steht(name, parts, u, d, turn=0., s=1., **look):
    """Stand something at u in the frame, its measures given in units of the frame."""
    k = lens.scale(d,boden(d))
    bd.put(parts,name,u/k,d,boden(d)-.02,turn,scale=s/k,**look)


def ort_im_bild(u, d):
    return u/lens.scale(d,boden(d))


def ueberseehafen(rng):
    """Quays with cranes, silos and ferries on the east bank, the power station with its single tower behind them."""
    for u,d,h,turn,tone in ((-20.4,62.,1.5,.3,'3c6e8f'),(-18.6,62.6,1.7,-.4,'3c6e8f'),(-14.8,66.,1.6,.4,'3f7d5c'),(-13.2,67.4,1.7,-.2,'3c6e8f'),(-11.6,71.,1.5,.5,'3f7d5c')):
        steht('Überseehafen • Kräne',bd.crane(h,'harbour',tone=tone),u,d,turn,haze=.14)
    steht('Überseehafen • Schwerlastkran',bd.gantry(2.5,2.3,tone='e4b03a',trolley='e9e4d8'),-16.6,69.,.35,haze=.14)
    f = Frame('Überseehafen')
    for i in range(9):                                               # grain silos
        u, d = -12.5+.36*(i%5), 78.+1.2*(i//5)
        k = 1/lens.scale(d,boden(d))
        lathe(f.child(u*k,d,boden(d)-.05),[(0.,.17*k),(.95*k,.17*k),(1.03*k,.05*k)],'Putz weiß',10)
    for i in range(10):                                              # tank farm
        u, d = -21.2+.62*(i%5)+.3*(i//5), 80.+2.2*(i//5)
        k = 1/lens.scale(d,boden(d))
        lathe(f.child(u*k,d,boden(d)-.05),[(0.,.26*k),(.32*k,.26*k),(.38*k,.03*k)],'Weiß' if i%3 else 'Hallenblech',12)
    for i in range(12):                                              # heaps of coal and gravel
        u, d = rng.uniform(-10.8,-8.9), rng.uniform(75.,79.)
        k = 1/lens.scale(d,boden(d))
        f.child(u*k,d,boden(d)-.05).tube((0.,0.,0.),(0.,0.,.24*k),.34*k,rng.choice(('Schüttgut','Kies','Schüttgut')),.03*k,n=9)
    for u,d,w,h,tone in ((-17.6,74.,1.4,.34,'Hallenblech'),(-15.8,75.,1.3,.3,'Hallenblau'),(-14.,73.,1.2,.32,'Klinker'),(-19.6,73.4,1.5,.32,'Hallenblech'),(-22.,71.,1.4,.34,'Hallenblau')):
        k = 1/lens.scale(d,boden(d))
        g = f.child(u*k,d,boden(d)-.05,14.)
        g.box(0.,0.,.5*h*k,w*k,.9*k,h*k,tone)
        sattel(g.child(0.,-.45*k),w*k,.9*k,h*k,.12*k,tone,'Zink',.03,.03)
    for u,d,l,kind,hull,way in ((-19.4,57.2,3.4,'ferry','f4f1ea',.1),(-14.6,61.,2.8,'cargo','2f4f74',.5),(-11.2,67.,2.3,'container','7a2f2a',.82),(-23.6,55.,3.,'cargo','4a5a50',.06)):
        k = 1/lens.scale(d,boden(d))
        bd.put(bd.ship(l*k,kind,hull=hull),'Überseehafen • Schiffe',u*k,d,wasser(d),way,haze=.12)
    # The power station: flue gas leaves through the cooling tower, so there is no chimney.
    steht('Kraftwerk • Kühlturm',bd.cooling_tower(2.9,steam=2.1),-8.05,85.,haze=.17)
    u, d = -9.55, 85.6
    k = 1/lens.scale(d,boden(d))
    g = Frame('Kraftwerk',u*k,d,boden(d)-.05,12.)
    g.box(0.,0.,.8*k,.7*k,.7*k,1.6*k,'Hallenblau')
    g.box(0.,0.,1.63*k,.6*k,.6*k,.08*k,'Hallenblech')
    g.box(-.75*k,.1*k,.42*k,.95*k,.8*k,.84*k,'Hallenblech')
    g.box(.6*k,.1*k,.5*k,.5*k,.6*k,1.*k,'Hallenblech')
    for i in range(6):
        g.box(0.,-.352*k,(.2+.25*i)*k,.7*k,.012,.03*k,'Hallenblech')
    g.lump(0.,0.,1.7*k,.05*k,.05*k,.05*k,'Rotlicht',n=6,bands=2)


def giebelhaus(f, w, l, h, wand, dach, rng, art='sattel'):
    """A small gabled house of the old town, seen from afar."""
    if art == 'treppe':                                              # stepped brick gable
        sattel(f,w,l,h,.62*w,wand,dach,.02,.03)
        for i in range(4):
            f.box(0.,-.03,h+.31*w*i*.5+.02,w*(1.02-.25*i),.08,.17*w,wand)
    else:
        sattel(f,w,l,h,.56*w,wand,dach,.03,.03)
    f.box(0.,l*.5,h*.5-.1,w,l,h+.2,wand)
    n, m = max(2,round(h/.34)), max(2,round(w/.26))
    for j in range(n):
        for i in range(m):
            panel(f,((i+.5)/m-.5)*w*.92,-.012,(j+.5)*h/n,.11,.17,scheibe(rng))


def altstadt(rng):
    """Rostock on its hill above the river: warehouses on the quay, rows of brick gables, St Peter's needle and the bulk of St Mary's."""
    f = Frame('Rostock • Giebelhäuser')
    waende_ = ('Klinker','Klinker','Klinker','Klinker dunkel','Klinker dunkel','Klinker hell','Klinker hell','Putz weiß','Putz creme','Putz gelb')
    for d,lo,hi,s in ((89.4,-6.7,-2.2,1.),(91.4,-7.1,-1.7,1.05),(93.6,-7.4,-1.2,1.1),(96.,-7.6,-.8,1.1),(98.4,-7.8,-.4,1.1)):
        k = 1/lens.scale(d,boden(d))
        u = lo
        while u < hi:
            w = rng.uniform(.26,.44)*s
            h = rng.uniform(.26,.54)*s*(.72 if -4.6 < u < -2.9 and d < 94. else 1.)
            giebelhaus(f.child((u+.5*w)*k,d+rng.uniform(-.25,.25),boden(d)-.04,rng.uniform(-12.,12.)),w*k,.7*k,h*k,rng.choice(waende_),rng.choice(('Pfannen rot','Pfannen rot','Pfannen hell','Pfannen braun')),rng,'treppe' if rng.random() < .3 else 'sattel')
            u += w+rng.uniform(.0,.05)
    steht('St. Petri',bd.church(2.95,wall='brick',roof='redtile',cap='copper',head='needle',nave=.36,slim=1.),-5.75,93.,radians(66.),haze=.24,flood=.5)
    # St Mary's: a cross of equal arms, a west block as wide as the nave with a small lantern on top.
    u, d = -3.7, 94.4
    k = 1.42/lens.scale(d,boden(d))
    g = Frame('St. Marien',u*k/1.42,d,boden(d)-.05,58.)
    wand = 'Klinker hell'
    hoch, first = .86*k, 1.28*k
    for a,t,b in ((0.,1.5*k,.42*k),(90.,1.34*k,.4*k)):
        e = g.child(0.,0.,0.,a)
        e.box(0.,0.,hoch*.5,b,t,hoch,wand)
        sattel(e.child(0.,-t*.5),b,t,hoch,first-hoch,wand,'Pfannen rot',.02,.03)
        for y in (-.5,.5):
            r = e.child(0.,y*t,0.,0. if y < 0. else 180.)
            if zugewandt(r,0.,-1.):
                panel(r,0.,-.012,.5*k,.2*k,.56*k,'Fenster 2')
                for x in (-.05,.05):
                    r.box(x*k,-.02,.5*k,.012*k,.02,.56*k,wand)
    for s in (-1,1):                                                 # aisles
        g.box(s*.31*k,.1*k,.24*k,.2*k,1.3*k,.48*k,wand)
        g.box(s*.31*k,.1*k,.5*k,.22*k,1.32*k,.05*k,'Kupfer')
    g.box(0.,-.86*k,.7*k,.86*k,.36*k,1.4*k,'Klinker')
    for z in (.4,.72,1.04):
        g.box(0.,-.86*k,z*k,.88*k,.38*k,.025*k,'Putz weiß')
        for i in range(4):
            panel(g,(i-1.5)*.2*k,-1.055*k,(z+.16)*k,.08*k,.18*k,'Schwarz')
            panel(g.child(.43*k,-.86*k,0.,90.),(i-1.5)*.08*k,-.02,(z+.16)*k,.04*k,.18*k,'Schwarz')
    e = g.child(0.,-.86*k)
    walm(e.child(0.,0.),.86*k,.36*k,1.4*k,.26*k,'Kupfer',.03)
    lathe(e,[(1.6*k,.1*k),(1.78*k,.1*k)],'Klinker',8)
    lathe(e,[(1.78*k,.13*k),(1.86*k,.09*k),(2.2*k,.008*k)],'Kupfer',8)
    lathe(g,[(first-.02*k,.05*k),(first+.1*k,.05*k),(first+.34*k,.005*k)],'Kupfer',6)
    g.light('St. Marien',(-2.2*k,-2.6*k,.2*k),150.,.6,'ffc98f',(0.,0.,.9*k))
    # St Nicholas' long roof, the Kröpelin Gate, the turrets of the town hall and a gabled tower of the fifties.
    steht('St. Nikolai',bd.church(1.55,wall='brick',roof='redtile',cap='copper',head='pyramid',nave=.75,slim=1.3),-6.5,95.4,radians(70.),haze=.26)
    steht('Kröpeliner Tor',bd.tower(1.7,.34,wall='redbrick',head='tent',cap='copper',share=.66,clock=False),-2.35,95.2,.3,haze=.24,flood=.4)
    u, d = -4.75, 92.6
    k = 1/lens.scale(d,boden(d))
    g = Frame('Rathaus',u*k,d,boden(d)-.05,8.)
    g.box(0.,0.,.32*k,.84*k,.3*k,.64*k,'Putz rosa')
    for i in range(7):
        x = (i/6-.5)*.78*k
        g.box(x,-.06*k,.72*k,.05*k,.05*k,.34*k,'Klinker')
        g.tube((x,-.06*k,.88*k),(x,-.06*k,1.02*k),.036*k,'Kupfer',.002,n=4)
    u, d = -2.95, 93.4
    k = 1/lens.scale(d,boden(d))
    g = Frame('Lange Straße',u*k,d,boden(d)-.05,20.)
    g.box(0.,0.,.5*k,.36*k,.3*k,1.*k,'Klinker')
    sattel(g.child(0.,-.15*k),.36*k,.3*k,1.*k,.2*k,'Klinker','Pfannen rot',.02,.02)
    for j in range(7):
        for i in range(3):
            panel(g,(i-1)*.1*k,-.152*k,(.12+.13*j)*k,.05*k,.07*k,scheibe(rng))
    for u,d,l,kind in ((-5.9,86.6,.8,'cargo'),(-4.4,87.2,.7,'sail'),(-3.7,86.8,.55,'sail'),(-5.1,85.4,.5,'sail')):
        k = 1/lens.scale(d,boden(d))
        bd.put(bd.ship(l*k,kind,hull='5a4436'),'Stadthafen • Schiffe',u*k,d,wasser(d),.2,haze=.14)


def hinterland(rng):
    """Woods, estates and fields on both sides of the Warnow, a ridge of beeches and wind farms on the horizon."""
    flaeche('Field',[(-3.4,88.4),(-2.,80.),(-.7,70.),(.4,60.),(-1.,53.),(-1.5,50.4),(9.2,50.),(9.2,36.),(6.,35.4),(6.,33.),(31.,33.),(80.,60.),(80.,100.),(-3.4,100.)],'Rasen',2.4,-.03)
    flaeche('Plain',[(-80.,56.),(-24.,60.),(-16.,67.),(-11.4,75.),(-9.4,82.),(-8.2,89.),(-8.2,100.),(-80.,100.)],'Rasen',3.,-.03)
    def u_(x, d):
        return x*lens.scale(d,boden(d))
    def rechts(x, d):
        u = u_(x,d)
        if (3.4 < u < 6.4 and 70. < d < 84.) or (12.4 < u < 15.4 and 80. < d < 92.) or (17.6 < u < 21. and 68. < d < 80.):
            return 'estate'
        if d > 84. and u < 5.5:
            return 'quarter'
        if d > 60. and (8. < u < 11. or u > 19.):
            return 'field'
        return 'villas' if d < 44. and u > 9. else 'copse'
    stadt = bd.City('Rostock • Westen',18,near=36.,far=FERNE,top=skyline,level=boden(36.),turn=.3,shrink=.5,cell=(6.4,5.),storey=.36,pitch=.3,haze=(.04,.4))
    stadt.ground = lambda x,d: boden(d)
    ufer = [(88.,-3.),(80.,-1.7),(70.,-.4),(60.,.7),(53.,-.7)]
    def wo(x, d):
        if d < 50.:
            return x > 9.4 and d > 35.6
        rand_ = np.interp(d,(53.,60.,70.,80.,88.),(-.7,.7,-.4,-1.7,-3.))
        return x > rand_+.9 and not (d > 87. and u_(x,d) < .2)
    stadt.fill(rechts,where=wo,fit=True,rise=.5,walls=('e9e2d4','dcd6ca','cfd6d8','e6d3b8','cdb9a6'),slabs=(4,5,5,8),lamps=0,lit=.3,leafy=.6)
    stadt.stats()
    hafen = bd.City('Rostock • Osten',7,near=60.,far=FERNE,top=skyline,level=boden(60.),turn=-.2,shrink=.6,cell=(6.4,5.),storey=.34,pitch=.3,haze=(.1,.4))
    hafen.ground = lambda x,d: boden(d)
    def links(x, d):
        u = u_(x,d)
        return 'copse' if d > 87. or u < -23. else 'industry'
    hafen.fill(links,where=lambda x,d: d > 72. and u_(x,d) < -10.6 and (d > 82. or u_(x,d) < -13.4) or d > 88. and u_(x,d) < -8.,fit=True,rise=.4,lamps=0,lit=.25,leafy=.6)
    hafen.stats()
    bd.hills('Wald',[(-31.,.5),(-26.,.74),(-21.,.56),(-15.,.72),(-10.,.4),(-6.,.3),(-1.,.34),(5.,.5),(9.,.86),(13.,.66),(18.,1.1),(23.,.9),(31.,1.2)],150.,skyline+.0004,haze=.42)
    for i,u in enumerate((-20.6,-18.9,-17.3,-14.9,-13.6,-12.3,4.15,5.2,10.2,11.5,12.9,15.6,17.1,18.8)):
        steht('Windräder',bd.turbine(1.95+.25*(i%3),angle=.3+.7*i),u,98.6+.2*(i%4),haze=.12)
    # Boats on the wide water, the museum freighter on the west bank.
    f = Frame('Warnow • Boote')
    for x,d,way,l in ((-13.4,44.,20.,1.4),(-6.4,60.,170.,1.2),(-3.2,66.,20.,1.1),(-7.6,73.,190.,1.),(-17.6,50.,160.,1.4)):
        yacht(f.child(x,d,wasser(d)+.01,way),l,rng.choice(('Blau','Rot','Orange')),rng.choice((-1.,1.)))
    bd.put(bd.ship(3.6,'cargo',hull='3a4148'),'Traditionsschiff',-1.9,66.,wasser(66.),1.42,haze=.12)


# --- Build ---------------------------------------------------------------------------------------------

nah = [m for m in ('Putz weiß','Putz creme','Putz gelb','Putz blau','Putz rosa','Putz grün','Putz grau','Klinker','Klinker hell','Klinker dunkel','Gesims','Rahmen','Beton','Granit','Kaimauer','Pflaster','Platten',
                   'Asphalt','Kies','Rasen','Holz','Rinde','Teerpappe','Hallenblech','Hallenblau','Grundierung','Schüttgut','Pfannen rot','Pfannen hell','Pfannen braun','Schiefer','Weiß','Rot','Blau','Hellblau','Nachtblau',
                   'Gelb','Orange','Schwarz','Segeltuch','Zink','Kupfer','Glas','Glasdach','Kranblau','Kranblau dunkel','Fenster 0','Fenster 1','Fenster 2','Fenster 3','Fenster 4','Fenster 5')]
haze(nah+['%s %d'%(k,i) for k in ('Linde','Buche','Kiefer') for i in range(7)],24.,110.,.35)

group('09  •  Ostsee')
meer()
group('10  •  Strand und Molen')
strand()
flaeche('Bank',festland,'Pflaster')
molen(Random(3))
strandleben(Random(5))
auf_see(Random(8))
group('11  •  Leuchtturm und Teepott')
leuchtturm()
teepott(Random(4))
belegt += [(*turm,3.),(5.55,-4.75,4.4),(hotel[0],hotel[1],3.3)]
neptun(Random(6))
kurhaus(Random(9))
kirche(Random(2))
group('12  •  Warnemünde')
alter_strom(Random(11))
seeseite(Random(12))
vorplatz(Random(14))
duenen(Random(16))
ort(Random(13))
am_kai(Random(15))
laternen_im_ort(Random(25))
group('13  •  Alter Strom und Hohe Düne')
liegeplaetze(Random(17))
bruecke()
auf_der_mittelmole(Random(18))
hohe_duene_(Random(19))
group('14  •  Warnow und Werft')
passagierkai(Random(20))
werft(Random(21))
group('15  •  Rostock')
ueberseehafen(Random(22))
altstadt(Random(23))
hinterland(Random(24))
finish()

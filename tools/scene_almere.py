"""Almere. The Kunstlinie theatre on the Weerwater, from above the south shore looking north (bearing about 352 degrees).

The waterfront follows from left to right in its true order: Silverline, The Wave, the pier, Side by Side, the Esplanade
with its beach, the theatre standing in the lake and the hospital. Behind it lie Alsop's block, the Citadel with a meadow
on its roof (350), the Carlton (346) beside the railway, the library (12) and the courts of La Défense. The dyke runs from
the south-west to the north-east, so the Markermeer is a wedge that narrows to the right.

The waterfront and the centre are pushed together. The Green Cathedral, which stands 8 km behind the viewer, is folded in
on the east shore. The turbines form two unbroken rows, and the tulips flower while the grain is ripe. The beds in front
recall the Floriade, which was held on this shore.
"""
from math import atan2, cos, degrees, exp, floor, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from civic import tricolour
from country_homes import Frame, finish
from hillside import aim_camera, camera, color, focus, foliage, key, mesh, moments, sunrise, sunset

pitch, target = 13.5, 2.9
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
peil = -.4                              # the lake. The quay is at zero
kim, stadsrand = .3985, .432            # the horizon of the Markermeer and the far edge of the town in the frame
raster, kant = 7.5, 4.3                 # the quay, the theatre and all streets are turned by this. The quay passes x=0 at this depth
cr, sr = cos(radians(raster)), sin(radians(raster))


def ease(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)


def kade(s, t):
    """A point s metres along the quay of the centre and t metres inland."""
    return s*cr-t*sr, kant+s*sr+t*cr


def langs(x, d):
    """The quay's coordinates (s, t) of a point."""
    d = d-kant
    return x*cr+d*sr, d*cr-x*sr


def stad(name, s, t, z=0., turn=0.):
    return Frame(name,*kade(s,t),z,raster+turn)


def dijk(u):
    """Where the crest of the dyke appears in the frame. It nears the horizon to the right."""
    return .4158-.0005*u


# --- Materials -------------------------------------------------------------------------------

for name,tone,shade in (
        ('Baksteen rood','a85b43','7f3f30'), ('Baksteen bruin','6b4a3c','4a3129'), ('Baksteen geel','cdb083','a98b61'), ('Stuc wit','f1ece1','d6cfc2'), ('Stuc grijs','bfbdb6','98958f'),
        ('Beton','c2bdb3','969086'), ('Antraciet','55575b','3c3d41'), ('Zwarte steen','34353a','222327'), ('Klinkers','b39a86','8f7663'), ('Tegels','cfc6b8','aba092'),
        ('Blauw asfalt','5d7f9e','466582'), ('Asfalt','6c6d73','52535a'), ('Gras','7f9b50','5a7838'), ('Gazon','a4bd68','87a552'), ('Zand','ecd8ae','cdb27f'), ('Schelpen','e8dfcb','cdc1a8'),
        ('Grind','b4b0a8','938f88'), ('Bitumen','5e5d60','47464a'), ('Dakpan','b5573c','8a3c2b'), ('Vlonder','c39a6c','966d44'), ('Bamboe','b98a50','8a5f33'),
        ('Schors','6f5b48','493a2d'), ('Ceder','b0714a','83492c'), ('Aarde','6e5842','513f2e')):
    surface(name,tone,.78,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Wit','fbf8f0'), ('Rood','cf3730'), ('Marine','223a68'), ('Blauw','2f6fae'), ('Hemelsblauw','74b0d0'), ('Geel','f1bd3d'), ('Oranje','ee7a30'), ('Groen','2f8a62'), ('Limoen','a8c545'),
        ('Zwart','27282d'), ('Doek','f6efe0'), ('Huid','dda27b'), ('Huid donker','a36c49'), ('Haar','3b2b23'), ('Blond','b8955f'), ('Rubber','2c2c31'), ('Roze','de7290'), ('Turkoois','42b2ad'), ('Paars','7a559c')):
    surface(name,tone,.55)
surface('Zilver','b9c1c7',.3,.5,('98a3ab',(2.2,2.2,2.6),.004))
surface('Zilver licht','dfe5e8',.28,.45,('c6cfd5',(2.2,2.2,2.6),.004))
surface('Staal','b3bcbf',.5,.2,('98a3a8',(2.2,2.2,2.6),.006))
surface('Staal donker','4d5a62',.5,.2,('3d484f',(2.2,2.2,2.6),.006))
surface('IJzer','2f3438',.42,.4)
surface('Mast','c9ccca',.8)
surface('Glas','2d4657',.18,.3)
surface('Zonnepaneel','2a3a58',.2,.35)
surface('Lantaarn','ffd796',.32,glow=6.)
surface('Rood licht','ff3b2d',.32,glow=6.)
surface('Groen licht','37e89b',.32,glow=6.)
surface('Wit licht','fff1cc',.3,glow=8.)


def gloed(name, tint, gain, tones):
    """Let a surface glow by the hour. tones holds the strength from dawn to night."""
    bs = material(name).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',gain*tones[('dawn','day','evening','dusk','night').index(phase)],frame)


ramen = []
for i,(base,shade,tint,gain) in enumerate((
        ('4d6b7f','2c4153','986549',.02), ('5d7280','313c4b','c78747',.05), ('466072','28323f','ffc065',.6),
        ('4c4d53','242429','ffbe73',1.6), ('594d47','2b2428','f0984a',1.25), ('655f5e','2c2b33','ffd292',2.))):
    ramen.append('Raam %d'%i)
    surface(ramen[-1],base,.22,.2,(shade,(6.,6.,2.),.001))
    gloed(ramen[-1],tint,gain,(.4,.02,.2,.95,1.05))
# The rooms of the theatre behind its glass, and the glass in front of its solid walls.
for name,tone,tint,gain in (('Foyer 0','f7efe0','ffe3b4',1.),('Foyer 1','efe3cf','ffd08c',1.25),('Foyer 2','dfe5e4','e8f0ee',.8),('Foyer 3','d9b48a','ffab5c',1.05)):
    surface(name,tone,.6)
    gloed(name,tint,gain,(.55,.1,.62,1.,1.15))
for i,(tone,shade,gain) in enumerate((('86a7b6','6d92a4',.05),('a2c0ca','88abb9',.07),('bcd3d8','a2c0c9',.1),('6c90a2','54788c',.04),('d5e3e3','bfd2d5',.14),('eaf0ec','d6e2e0',.18))):
    surface('Glaswand %d'%i,tone,.12,.42,(shade,(1.7,1.7,1.2),.001))
    gloed('Glaswand %d'%i,'cfe4ee',gain,(.6,.0,.5,1.4,2.2))

for family,tones in (
        ('Linde',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Wilg',('44583f','587049','708857','8aa068','a3b67d','bccb95','d4deb2')),
        ('Populier',('2a4429','3a5a32','4f743b','668c44','80a24f','9bb75d','b8cb74')),
        ('Riet',('4d5a30','65743a','83903f','a3a44c','bfae5c','d2bb74','e6d29a'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


def ruit(rng, warm=False):
    return ramen[rng.choice((0,1,2,3,3,4,5) if warm else (0,0,0,0,1,1,1,2,3,5))]


# --- The lake and its shores -------------------------------------------------------------------

# The shoreline in (x, d), without the quay of the centre: down the west side, along the south and up the east.
oever = [(-31.,2.),(-27.,-2.4),(-22.6,-6.),(-19.4,-11.),(-18.2,-17.5),(-18.,-24.6),(-16.6,-30.5),(-13.4,-35.4),(-10.4,-39.6),(-8.,-44.6),(-5.6,-49.2),(-2.,-51.4),(2.,-50.6),(5.6,-47.6),(9.2,-44.),
         (13.,-40.2),(17.,-37.4),(22.,-35.6),(28.,-34.4),(34.,-30.),(33.,-24.),(27.,-21.4),(21.6,-19.6),(17.2,-16.6),(14.6,-12.4),(14.,-7.6),(15.4,-3.4),(18.4,0.),(22.,2.8),(26.,5.4),(31.,8.)]
fietspad = [(-30.,-22.),(-24.4,-30.),(-20.8,-38.),(-16.4,-45.),(-12.,-51.),(-7.,-55.8),(-1.,-57.8),(5.,-56.2),(10.4,-51.8),(15.,-46.8),(20.,-43.6),(28.,-41.6)]


def curve(points, step):
    """Even samples of a smooth line through the points, as (x, d, heading)."""
    fine = []
    for i in range(len(points)-1):
        p = [points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        for j in range(12):
            t = j/12.
            fine.append(tuple(.5*(2*p[1][a]+(p[2][a]-p[0][a])*t+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*t*t
                                  +(3*p[1][a]-p[0][a]-3*p[2][a]+p[3][a])*t**3) for a in (0,1)))
    fine.append(points[-1])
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


waterlijn = curve(oever,.8)
omtrek = np.array([p[:2] for p in waterlijn]+[kade(33.,0.),kade(-31.5,0.)])
lijnen = np.concatenate((omtrek,np.roll(omtrek,-1,0)-omtrek),1).T    # start and direction of every side


def aan_wal(X, D):
    """Distance to the shoreline, positive on land."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    out = []
    for x,y in zip(np.array_split(X.ravel(),X.size//4096+1),np.array_split(D.ravel(),X.size//4096+1)):
        (a,b,u,v), x, y = lijnen, x[:,None], y[:,None]
        t = np.clip(((x-a)*u+(y-b)*v)/(u*u+v*v),0.,1.)
        near = np.hypot(x-a-t*u,y-b-t*v).min(1)
        across = ((b > y) != (b+v > y))&(x < a+(y-b)*u/np.where(v == 0.,1e-9,v))
        out.append(np.where(across.sum(1)%2,-near,near))
    return np.concatenate(out).reshape(X.shape)


def wal(x, d):
    return float(aan_wal([x],[d])[0])


def maaiveld(X, D):
    """Height of the shores: a beach that dips below the lake, then gently rolling park."""
    s = aan_wal(X,D)
    t = np.clip((s+2.)/4.6,0.,1.)
    return peil-.36+.78*t*t*(3.-2.*t)+.1*np.clip((s-3.)/6.,0.,1.)*(1.+np.sin(.31*X+.17*D)*np.cos(.23*D-.11*X))


def grond(x, d):
    return float(maaiveld(np.array([x]),np.array([d]))[0])


def zand(x, d):
    return float(strandzone([x],[d])[0])


def strandzone(X, D):
    """Where the shores are sand: the beach in front, the one of Filmwijk in the east and a strip in the west."""
    X, D = np.asarray(X,float), np.asarray(D,float)
    s = aan_wal(X,D)
    def spot(a, b, r, q, deep):
        return np.clip(1.6*np.exp(-((X-a)/r)**2-((D-b)/q)**2)-.35,0.,1.)*np.clip((deep-s)/1.6,0.,1.)
    return np.clip(spot(4.2,-49.,7.,7.,6.4)+spot(17.6,-1.,4.,4.,2.8)+spot(-20.4,-9.,3.,4.,2.6),0.,1.)


def grondsoort():
    """Grass, with sand on the beaches, dry patches and wet earth along the water."""
    tree = surface('Oever','7f9d4e',.92,texture=('5d7d39',(1.6,1.6,1.6),.03)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for label,scale,low,high in (('Droog',1.8,'9aa556','c0b56b'),('Nat',3.,'5b5a3c','857a55'),('Zand',2.6,'d3b988','efdcb4')):
        share, noise, shade, mix, size = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','ValToRGB','MixRGB','VectorMath')]
        share.attribute_name = label
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = (scale,)*3
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 4.
        for e,at,tone in zip(shade.color_ramp.elements,(.34,.66),(low,high)):
            e.position, e.color = at, color(tone)
        link(noise.outputs['Fac'],shade.inputs[0])
        link(share.outputs['Fac'],mix.inputs[0])
        link(out,mix.inputs[1])
        link(shade.outputs[0],mix.inputs[2])
        out = mix.outputs[0]
    link(out,bs.inputs['Base Color'])


def vlak(name, X, D, Z, use, mat, fields):
    """A mesh over the marked cells of a grid, with fields for its material."""
    n = X.shape[1]
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = np.stack([np.broadcast_to(q,X.shape).ravel()[used] for q in (X,D,Z)],1)
    ob = mesh(name,[xyz(*p) for p in points.tolist()],back.reshape(-1,4).tolist(),mat,True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(np.broadcast_to(values,X.shape),0.,1.).astype(np.float32).ravel()[used])
    return ob


def hoeken(mask, how=np.logical_or):
    """Whether any (or all) corners of the cells of a grid are marked."""
    return how(how(mask[:-1,:-1],mask[1:,:-1]),how(mask[1:,1:],mask[:-1,1:]))


def oevers():
    grondsoort()
    X, D = np.meshgrid(np.linspace(-36.,36.,145),np.linspace(-86.,14.,201),indexing='ij')
    s = aan_wal(X,D)
    T = (D-kant)*cr-X*sr
    breed = np.abs(X) < 21.09/(focus/(focus+D*cos(angle)))*1.42+1.5
    vlak('Shore',X,D,maaiveld(X,D),hoeken(s > -1.6)&hoeken((T < .05)&breed,np.logical_and),'Oever',
         dict(Zand=strandzone(X,D),Nat=.9*np.clip(1.-np.abs(s-.1)/1.1,0.,1.),Droog=.8*np.clip(bd._fractal(X/9.,D/12.,31,3)*3.+.1,0.,1.)*np.clip((s-2.)/3.,0.,1.)))


# Boats under way: x, d, heading, length and wake.
boten = [(-5.6,-15.4,-24.,2.3,.6),(3.4,-18.6,152.,2.3,.6),(-10.4,-8.6,-14.,1.8,.4),(9.6,-10.4,196.,1.9,.4),(-11.8,-22.6,58.,2.7,.7),(7.4,-24.8,36.,2.8,.7),(-1.2,-25.8,164.,2.5,.6),(-15.4,-13.6,-30.,2.,.4),(-13.4,-1.6,172.,1.5,.3),(17.,-26.4,170.,2.6,.6)]


def meer():
    """The lake, with lanes of wind, wakes and the light of the low sun."""
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('17506a')
    ramp.color_ramp.elements[1].color = color('317b91')
    def field(label):
        node = add('ShaderNodeAttribute')
        node.attribute_name = label
        return node.outputs['Fac']
    def math(op, a, b):
        node = add('ShaderNodeMath')
        node.operation = op
        for socket,v in zip(node.inputs,(a,b)):
            if isinstance(v,float):
                socket.default_value = v
            else:
                link(v,socket)
        return node
    mix = add('ShaderNodeMixRGB')
    link(field('Wind'),mix.inputs[0])
    link(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('86b7c6')
    link(mix.outputs[0],bs.inputs['Base Color'])
    def grain(scale, low, high):
        noise, band, size = add('ShaderNodeTexNoise'), add('ShaderNodeMapRange'), add('ShaderNodeVectorMath')
        size.operation = 'MULTIPLY'
        size.inputs[1].default_value = scale
        link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
        link(size.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., 2.6
        band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = low, high
        link(noise.outputs['Fac'],band.inputs[0])
        return band.outputs[0]
    # The sun sets on one side and rises on the other. Each has a path of its own.
    parts = []
    for label,share in (('Avond',dict(evening=1.3,dusk=.16)),('Ochtend',dict(dawn=.8))):
        node = math('MULTIPLY',field(label),1.)
        for frame,phase in moments:
            key(node.inputs[1],'default_value',share.get(phase,0.),frame)
        parts.append(node.outputs[0])
    sun = math('ADD',*parts).outputs[0]
    link(math('MULTIPLY',sun,grain((2.4,2.4,1.),.5,.67)).outputs[0],bs.inputs['Emission Strength'])
    bs.inputs['Emission Color'].default_value = color('ffc98a')
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f2fbfa')
    link(math('MULTIPLY',field('Schuim'),grain((5.2,5.2,1.),.2,.6)).outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    rows = -62.+76.*np.linspace(0.,1.,216)**.92
    X, D = np.meshgrid(np.linspace(-1.,1.,181),rows,indexing='ij')
    X = X*(31.+.1*(D+62.))
    roll = .7*np.sin(.746*X+.681*D)+.4*np.cos(1.413*X-.841*D)
    froth = np.zeros(X.shape)
    for a,b,yaw,l,power in boten:
        c, s = cos(radians(yaw)), sin(radians(yaw))
        back, side = -((X-a)*c+(D-b)*s)-.2*l, np.abs((D-b)*c-(X-a)*s)
        k = np.maximum(0.,back)
        rim = np.exp(-((side-.13*l-.2*k)/(.07+.03*k))**2)*((back > 0.)|(side > .1*l))
        froth = np.maximum(froth,(back > -.6*l)*power*(rim+.9*np.exp(-(side/(.1*l+.04*k))**2)*(back > 0.))*np.exp(-k/(1.5*l+1.)))
    shore = aan_wal(X,D)
    froth = np.minimum(1.,np.maximum(froth,.3*np.exp(-((shore+.12)/.16)**2)*strandzone(X,D)))
    away = np.clip((D+30.)/40.,0.,1.)
    U = X*focus/(focus+D*cos(angle))
    light = {label:np.exp(-((U-place)/(1.1+.035*np.maximum(0.,16.-D)))**2)*np.clip((D+56.)/30.,0.,1.) for label,place in (('Avond',sunset),('Ochtend',sunrise))}
    Z = peil+.013*np.sin(.8*X+3.3*D+roll)+.008*np.cos(.947*X-5.2*D+.67*roll)+.02*froth
    T = (D-kant)*cr-X*sr
    vlak('Weerwater',X,D,Z,hoeken((shore < 1.1)&(T < .3)),'Fjord',
         dict(Schuim=froth,Wind=np.clip((.08+.34*away)*(.5+.5*np.sin(.52*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.27*D-.05*X+1.))+.08*away,0.,.6),**light))


# --- Building blocks -------------------------------------------------------------------------

def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over an outline, with a lid."""
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat)
    f.face([(*p,z1) for p in loop],top or mat)


def lathe(f, levels, mat, n=8, lid=True):
    """Stack regular polygons given as (height, radius)."""
    ring = [(cos(pi/n+2*pi*i/n),sin(pi/n+2*pi*i/n)) for i in range(n)]
    f.shape([(r*u,r*v,z) for z,r in levels for u,v in ring],
            [(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in range(len(levels)-1) for i in range(n)]
            +([tuple(range(n*len(levels)-n,n*len(levels)))] if lid else []),mat)


def zijden(f, w, l):
    """The four walls of a w by l block as (frame at the middle of the wall, width), the front first."""
    return [(f.child(0.,-l*.5),w),(f.child(w*.5,0.,0.,90.),l),(f.child(0.,l*.5,0.,180.),w),(f.child(-w*.5,0.,0.,-90.),l)]


def blok(f, w, l, n, h, muur, rng, *, z=0., raam=(.5,.56), takt=.34, dak='Bitumen', warm=False, rand=.1):
    """A block of n storeys with punched windows and a flat roof behind a parapet."""
    top = z+n*h
    f.box(0.,0.,(z+top)*.5,w,l,top-z,muur)
    for g,wide in zijden(f,w,l):
        k = max(1,round(wide/takt))
        for j in range(n):
            for i in range(k):
                panel(g,((i+.5)/k-.5)*wide,-.006,z+(j+.52)*h,raam[0]*wide/k,raam[1]*h,ruit(rng,warm))
        g.box(0.,.03,top+rand*.5,wide,.06,rand,muur)
    f.face([(i*(w*.5-.05),j*(l*.5-.05),top+.02) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],dak)
    return top


def lantaarn(f, h=1.3, watts=0., arm=0.):
    """A lamp post, with a real light if watts is given."""
    f.tube((0.,0.,0.),(0.,0.,h),.016*h,'Staal donker',.01*h,n=5)
    if arm:
        f.tube((0.,0.,.97*h),(0.,-arm,h),.009*h,'Staal donker',n=4)
    f.lump(0.,-arm,1.02*h,.05*h,.05*h,.03*h,'Lantaarn',n=7,bands=2)
    if watts:
        f.light('Lantaarn',(0.,-arm-.04,.94*h),watts,.12,'ffc27c')


def mens(f, rng, h=.3, zit=False):
    h *= rng.uniform(.88,1.08)
    cloth = rng.choice(('Wit','Wit','Blauw','Rood','Geel','Hemelsblauw','Groen','Roze','Marine','Oranje','Turkoois'))
    legs, skin = rng.choice(('Marine','Marine','Stuc grijs','Zwart','Huid')), rng.choice(('Huid','Huid','Huid','Huid donker'))
    if zit:
        for s in (-1,1):
            f.tube((s*.05*h,.1*h,.06*h),(s*.07*h,-.36*h,.05*h),.045*h,legs,n=4)
        o = -.36*h
    else:
        o, step = 0., rng.uniform(.02,.1)*h
        for s in (-1,1):
            f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
            f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h+o),(0.,0.,.8*h+o),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h+o,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h+o),(0.,.01*h,h+o),.076*h,rng.choice(('Haar','Blond','Ceder','Wit')),.045*h,n=6)


def mensen(name, spots, rng, h=.3):
    """Couples and small groups around (x, d, z, how many)."""
    f = Frame(name)
    for x,d,z,count in spots:
        a = rng.uniform(0.,2*pi)
        for k in range(count):
            r = (k-(count-1)*.5)*.6*h
            mens(f.child(x+r*cos(a)+rng.uniform(-.04,.04),d+r*sin(a)+rng.uniform(-.04,.04),z,rng.uniform(0.,360.)),rng,h)


def boom(name, x, d, z, h, r, family, rng, count=13, korrel=.45, close=False):
    """A broadleaf tree: a short trunk below a full crown of sprays, paler towards the top. korrel is the size of a spray."""
    f = Frame(name+' • stammen',x,d,z)
    f.tube((0.,0.,-.05),(.02*h,0.,h*.44),.042*h**.7,'Schors',.028*h**.7,n=6)
    crown = f.child(name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    for i in range(count):
        c = 1.-2.*(i+.5)/count
        a, q = 2.39996*i+rng.uniform(-.3,.3), (1.-.98*korrel)*r*sqrt(max(0.,1.-.86*c*c))*rng.uniform(.85,1.12)
        k = r*korrel*rng.uniform(.88,1.12)
        crown.spray(q*cos(a),q*sin(a),h*(.6+.27*c+rng.uniform(-.02,.02)),k,k,.35*h*korrel*rng.uniform(.9,1.1),
                    '%s %d'%(family,max(1,min(5,round(3.1+1.3*c+rng.uniform(-.8,.8))))),rng,n=6,close=close)
    crown.finish_crown(first)


def populier(name, x, d, z, h, rng, count=5, slank=1.):
    """A Lombardy poplar."""
    f = Frame(name+' • stammen',x,d,z)
    f.tube((0.,0.,-.05),(0.,0.,.4*h),.016*h,'Schors',.01*h,n=5)
    crown = f.child(name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    for i in range(count):
        t = (i+.5)/count
        s = slank*h*(.075+.05*sin(pi*min(1.,t*1.15)))
        crown.spray(.02*h*sin(2.4*i),.015*h*cos(3.1*i),h*(.17+.76*t),s,s,h*.6/count,'Populier %d'%max(1,min(5,round(2.2+1.8*t+rng.uniform(-.7,.7)))),rng,n=6)
    crown.finish_crown(first)


# --- The theatre -------------------------------------------------------------------------------

def glasdoos(f, w, l, h, rng, z=0., foyer=()):
    """A hall whose solid walls stand behind a skin of tall glass panels. On the sides listed in foyer you look into the lobby."""
    hal, top = .46*h, z+h+.1
    f.box(0.,0.,z+.5*hal,w-1.,l-1.,hal,'Foyer 1')
    f.box(0.,0.,z+hal,w-.05,l-.05,.05,'Wit')
    f.box(0.,0.,z+.5*(hal+h),w-.12,l-.12,h-hal,'Stuc grijs')
    for side,(g,wide) in enumerate(zijden(f,w,l)):
        n, m = max(4,round(wide/.29)), max(2,round(h/.62))
        for i in range(n):
            u = ((i+.5)/n-.5)*wide
            shade, cut = rng.choice((0,0,1,1,2,3,3)), .5*(i%2)
            levels = [0.,*((j+.5+cut)*(h+.1)/m for j in range(m) if (j+.5+cut) < m-.2),h+.1]
            if side in foyer:
                levels = [hal,*(q for q in levels if q > hal+.15)]
                if rng.random() < .14:
                    panel(g,u,-.004,z+.5*hal,wide/n-.012,hal-.03,'Glaswand %d'%rng.choice((0,1,3)))
            for a,b in zip(levels,levels[1:]):
                panel(g,u,-.004,z+.5*(a+b),wide/n-.012,b-a-.014,'Glaswand %d'%max(0,min(5,shade+rng.choice((0,0,0,1,-1))+(a > .72*h))))
            g.box(u-wide*.5/n,-.012,z+.5*(h+.1),.014,.04,h+.1,'Zilver licht')
        if side in foyer:
            for i in range(round(wide/.8)):
                mens(g.child(rng.uniform(-.44,.44)*wide,rng.uniform(.12,.4),z+.01,rng.uniform(0.,360.)),rng,.25)
            for i in range(round(wide/.45)):
                g.lump(rng.uniform(-.46,.46)*wide,rng.uniform(.14,.36),z+hal*rng.uniform(.55,.8),.03,.03,.03,'Lantaarn',n=6,bands=2)
            if h > 2.:                      # the stairs to the hall
                g.beam((-.36*wide,.3,z+.05),(.3*wide,.3,z+hal-.05),.12,.3,'Wit')
                for i in range(3):
                    t = .2+.26*i
                    mens(g.child((-.36+.66*t)*wide,.24,z+.1+t*(hal-.1),90.),rng,.24)
    for g,wide in zijden(f,w,l):
        g.box(0.,.02,top,wide+.03,.05,.03,'Wit')
    f.box(0.,0.,z+h+.01,w-.1,l-.1,.02,'Grind')
    if h > 1.5:                             # plant on the roof
        for i in range(3):
            f.box((i-1)*.27*w,.22*l,z+h+.09,.2*w,.12*l,.16,('Staal','Stuc grijs','Staal')[i])
        for i in range(round(l/.6)-2):
            for j in range(round(w/1.)):
                q = f.child((j-.5*(round(w/1.)-1))*.92,-.42*l+.5+.42*i,z+h+.03)
                if -.42*l+.5+.42*i < .06*l:
                    q.face([(-.4,-.15,.02),(.4,-.15,.02),(.4,.15,.11),(-.4,.15,.11)],'Zonnepaneel')


def kunstlinie(rng):
    """The glazed slice, one storey high, that reaches out over the lake, and the three halls that rise from it."""
    W, L, vloer, dak = 10.6, 10.8, -.2, .66
    f = stad('Kunstlinie',1.7,-4.6)
    patios = ((1.6,-2.7,1.6,1.1),(-.6,-.9,1.,1.7),(4.1,-3.2,.9,.9),(-4.3,.2,.8,1.3),(-.3,3.6,.8,1.3))
    xs = sorted({-W*.5,W*.5,*(x+s*w*.5 for x,_,w,_ in patios for s in (-1,1))})
    ys = sorted({-L*.5,L*.5,*(y+s*l*.5 for _,y,_,l in patios for s in (-1,1))})
    for a,b in zip(xs,xs[1:]):
        for c,e in zip(ys,ys[1:]):
            if not any(abs((a+b)*.5-x) < w*.5 and abs((c+e)*.5-y) < l*.5 for x,y,w,l in patios):
                f.face([(a,c,dak),(b,c,dak),(b,e,dak),(a,e,dak)],'Grind')
    f.box(0.,0.,vloer+.04,W,L,.08,'Stuc wit')
    f.box(0.,0.,dak-.09,W-.1,L-.1,.02,'Foyer 2')
    for i in range(6):
        for j in range(6):
            f.box((i-2.5)*1.9,(j-2.5)*1.9,-.5,.12,.12,.6,'Zwarte steen')
    for g,wide in zijden(f,W,L):
        g.box(0.,.03,dak-.02,wide+.03,.08,.14,'Wit')
        n = round(wide/.265)
        for i in range(n+1):
            g.box((i/n-.5)*wide,.015,.5*(vloer+dak),.013,.03,dak-vloer-.1,'Zilver licht')
        for i in range(n):
            if rng.random() < .24:
                panel(g,((i+.5)/n-.5)*wide,.01,.5*(vloer+dak)-.02,wide/n-.014,dak-vloer-.2,'Glaswand %d'%rng.choice((0,1,2,3)))
        # White rooms set back behind the glass, with gaps to look through.
        u = -wide*.5+.9
        while u < wide*.5-1.:
            w = min(rng.uniform(.5,1.7),wide*.5-.9-u)
            panel(g,u+w*.5,rng.uniform(.75,1.15),.5*(vloer+dak)-.03,w,dak-vloer-.16,rng.choice(('Foyer 0','Foyer 0','Foyer 1','Foyer 2','Foyer 3')))
            u += w+rng.choice((0.,0.,.18,.3))
        for i in range(round(wide/.6)):
            g.lump((i+.5)*.6-wide*.5+rng.uniform(-.1,.1),rng.uniform(.16,.6),dak-.2,.025,.025,.02,'Lantaarn',n=5,bands=2)
        for i in range(round(wide/.55)):
            mens(g.child(rng.uniform(-.48,.48)*wide,rng.uniform(.14,.6),vloer+.08,rng.uniform(0.,360.)),rng,.27)
        for i in range(round(wide/1.3)):        # tables of the café and pots with green
            u, v = rng.uniform(-.46,.46)*wide, rng.uniform(.2,.6)
            g.tube((u,v,vloer+.08),(u,v,vloer+.2),.012,'IJzer',n=4)
            g.tube((u,v,vloer+.2),(u,v,vloer+.215),.09,rng.choice(('Rood','Wit','Geel')),n=8)
    f.box(0.,0.,.5*(vloer+dak)-.06,W-2.6,L-2.6,dak-vloer-.2,'Foyer 1')
    for x,y,w,l in patios:
        f.box(x,y,vloer+.1,w,l,.06,'Gras')
        for g,wide in zijden(f.child(x,y),w,l):
            g.box(0.,-.02,dak+.02,wide+.06,.05,.07,'Wit')
            g.face([(-wide*.5,0.,vloer+.1),(wide*.5,0.,vloer+.1),(wide*.5,0.,dak),(-wide*.5,0.,dak)][::-1],'Foyer 1')
        for i in range(2 if max(w,l) > 1.2 else 1):
            o = (i-.5)*.8 if max(w,l) > 1.2 else 0.
            boom('Patio',*lokaal(f.p(x+o*(w > l),y+o*(l >= w),vloer+.12)),1.3,.34,'Linde',rng,5)
    for i in range(7):
        for j in range(8):
            x, y = -4.6+1.53*i, -4.8+1.36*j
            if all(abs(x-a) > w*.5+.25 or abs(y-b) > l*.5+.25 for a,b,w,l in patios+((2.4,2.,4.4,5.),(-2.9,2.7,2.9,3.4),(-3.,-2.8,2.3,2.1))):
                f.box(x,y,dak+.04,.34,.34,.06,'Wit')
                f.box(x,y,dak+.075,.27,.27,.02,'Glaswand 2')
    glasdoos(f.child(2.4,2.),4.4,5.,3.3,rng,dak,(0,3))
    glasdoos(f.child(-2.9,2.7),2.9,3.4,1.95,rng,dak,(0,3))
    glasdoos(f.child(-3.,-2.8),2.3,2.1,1.05,rng,dak,(0,3))
    for u,v in ((-3.9,-4.8),(-1.3,-4.8),(1.3,-4.8),(3.9,-4.8),(-4.7,-1.4),(-4.7,2.4)):
        f.light('Kunstlinie',(u,v,.34),15.,.3,'ffe0ae')


def lokaal(q):
    """Camera-local coordinates of a point in the world."""
    return C*q.x-S*q.y, S*q.x+C*q.y, q.z


# --- The waterfront ----------------------------------------------------------------------------

def silverline(rng):
    """Sixteen storeys in ribbed aluminium on a base of black stone. The upper seven reach out towards the lake."""
    f, h = stad('Silverline',-15.2,2.9), .4
    f.box(0.,0.,.24,3.2,2.9,.6,'Zwarte steen')
    for z,n,l,o in ((.54,9,2.,.4),(.54+9*h,7,2.8,0.)):
        g = f.child(0.,o)
        w, top = 2.5, z+n*h
        g.box(0.,0.,.5*(z+top),w,l,top-z,'Zilver')
        for p,wide in zijden(g,w,l):
            k = round(wide/.31)
            for i in range(k):
                u = ((i+.5)/k-.5)*wide
                for s in (-.5,-.28,.28):
                    p.box(u+s*wide/k,-.012,.5*(z+top),.028,.03,top-z,'Zilver licht')
                for j in range(n):
                    panel(p,u,-.006,z+(j+.52)*h,.4*wide/k,.6*h,ruit(rng))
        g.box(0.,0.,top+.03,w+.06,l+.06,.06,'Zilver licht')
    f.box(.3,.4,.54+16*h+.2,1.2,1.,.36,'Zilver')


def golf(rng):
    """The Wave: seven storeys behind a skin of silver aluminium that swells and recedes."""
    f = stad('The Wave',-10.6,2.3)
    w, l, h, n = 4.7, 2.1, .38, 7
    f.box(0.,.05,.5*n*h,w-.16,l-.2,n*h,'Zilver')
    def skin(p, wide):
        cols = round(wide/.13)
        def at(i, j, k):
            """Column i of storey j, at the foot (0), the belly (1) or the crest (2) of its band."""
            a = i/cols-.5
            swell, end = 2.*pi*a*wide/2.35+1.25*j, ease((.5-abs(a))*wide/.6)
            out = min(.17,.06*wide)*(1.+sin(swell))+(.045 if k == 1 else 0.)
            return a*(wide+.04), -.02-out*end, (j+(0.,.3,.56)[k])*h+.045*end*sin(swell+.9)
        for j in range(n+1):
            for i in range(cols):
                for k in (0,1):
                    if j < n or k == 0:
                        p.face([at(i,j,k),at(i+1,j,k),at(i+1,j,k+1),at(i,j,k+1)],'Zilver licht' if k == 0 else 'Zilver')
                if j < n:
                    mat = 'Zilver' if (i+2*j)%6 == 5 else ruit(rng)
                    p.face([at(i,j,2),at(i+1,j,2),at(i+1,j+1,0),at(i,j+1,0)],mat)
        for i in range(cols):               # the roof reaches out to the skin
            a, b = at(i,n,1), at(i+1,n,1)
            p.face([(*a[:2],n*h+.06),(*b[:2],n*h+.06),((i+1.)/cols*wide-.5*wide,0.,n*h+.06),(i/cols*wide-.5*wide,0.,n*h+.06)],'Grind')
    for p,wide in zijden(f,w,l):
        skin(p,wide)
    f.box(0.,0.,n*h+.045,w,l,.03,'Grind')
    f.box(.4,.2,n*h+.2,1.5,.7,.26,'Zilver')


def side_by_side(rng):
    """Two towers at right angles in strips of green and blue industrial glass, framed in black."""
    f, h = stad('Side by Side',-5.5,3.1), .37
    strips = []
    for i,(tone,shade,tint,gain) in enumerate((('bfe0d2','9cc9ba','bfe8d8',.14),('8fc6c6','6facae','a5dfe4',.12),('dfeedd','c2dbc6','e0f0d4',.24),('78b0b2','578f95','8fd0dd',.1),('4c6470','33454f','ffc77e',1.),('a8d3b6','85ba98','c4ecc8',.18))):
        strips.append('Glasstrook %d'%i)
        surface(strips[-1],tone,.2,.2,(shade,(2.,2.,1.),.001))
        gloed(strips[-1],tint,gain,(.4,.0,.2,1.,1.2))
    for x,y,w,l,n in ((-1.35,-.2,1.3,3.1,19),(.75,.75,2.7,1.3,17)):
        g = f.child(x,y)
        top = .5+n*h
        g.box(0.,0.,.5*top,w,l,top,'Zwart')
        for p,wide in zijden(g,w,l):
            k = round(wide/.17)
            for j in range(n):
                run = rng.randrange(6)
                for i in range(k):
                    if rng.random() < .42:
                        run = rng.choice((0,0,0,1,1,2,2,3,4,5,5))
                    panel(p,((i+.5)/k-.5)*wide*.97,-.006,.5+(j+.5)*h-.01,.97*wide/k-.012,h*(.74 if j%3 == 2 else .86),strips[run])
            for j in range(0,n+1,3):
                p.box(0.,.0,.5+j*h,wide+.03,.05,.05,'Zwart')
            p.box(0.,-.006,.26,wide*.9,.02,.36,'Raam 3')
        g.box(0.,0.,top+.03,w+.04,l+.04,.1,'Zwart')
    f.box(.2,.2,.25,3.2,2.6,.5,'Zwarte steen')


def golfsteiger(rng):
    """The wooden pier of the Schipperplein, whose strips of deck roll like the swell and end in a crest with a stern light."""
    f = stad('Golfsteiger',-7.9,.15)
    length, k = 10.4, 78
    planks = 7
    def lift(t, i):
        a = t/length
        swell = (.05+.13*a)*sin(2*pi*t/2.6+.5*sin(1.3*i))
        return .05+swell+(.55*ease((a-.82)/.18))
    for i in range(planks):
        x0, x1 = (i-planks*.5)*.15+.012, (i+1-planks*.5)*.15-.012
        points = [(x,-length*j/k,lift(length*j/k,i)+z) for j in range(k+1) for x,z in ((x0,0.),(x1,0.),(x1,-.05),(x0,-.05))]
        f.shape(points,[(4*j+a,4*j+4+a,4*j+4+(a+1)%4,4*j+(a+1)%4) for j in range(k) for a in range(4)],'Vlonder' if i%3 else 'Bamboe')
    for j in range(8):
        for s in (-1,1):
            f.tube((s*.42,-.9-1.25*j,-.9),(s*.42,-.9-1.25*j,lift(.9+1.25*j,3)-.05),.035,'Schors',n=5)
    end = f.child(0.,-length,lift(length,3))
    for s,mat in ((-1,'Rood licht'),(0,'Wit licht'),(1,'Groen licht')):
        end.lump(s*.16,.05,.16,.085,.085,.11,mat,n=8,bands=3)
    end.box(0.,.05,.02,.6,.2,.06,'IJzer')
    spots = [(rng.uniform(-.3,.3),-t) for t in (1.,1.7,2.9,3.6,4.8,5.9,6.4,7.6)]
    for x,y in spots:
        mens(f.child(x,y,lift(-y,3),rng.uniform(0.,360.)),rng,.29)
    f.light('Golfsteiger',(0.,-3.4,1.1),7.,.12,'ffc27c')
    f.light('Golfsteiger',(0.,-8.,1.2),7.,.12,'ffc27c')


def ziekenhuis(rng):
    """The Flevoziekenhuis: a ribbon of dark brick with round corners around a white oval."""
    f = stad('Flevoziekenhuis',15.6,6.4)
    def oval(a, b, n=36, p=.6):
        return [(a*abs(cos(q))**p*(1 if cos(q) >= 0 else -1),b*abs(sin(q))**p*(1 if sin(q) >= 0 else -1)) for q in (2*pi*(i+.5)/n for i in range(n))]
    for a,b,n,h,muur,z in ((4.4,2.1,4,.36,'Baksteen bruin',0.),(2.5,1.2,2,.4,'Stuc wit',1.44)):
        for j in range(n):
            low, up_ = z+(j+.4)*h, z+(j+.86)*h
            prism(f,oval(a,b),z+j*h,low,muur)
            loop = oval(a-.05,b-.05)
            for i,(p,q) in enumerate(zip(loop,loop[1:]+loop[:1])):
                f.face([(*p,low),(*q,low),(*q,up_),(*p,up_)],ruit(rng,True) if (i+j)%4 else muur)
            prism(f,oval(a,b),up_,z+(j+1)*h,muur,'Grind')
    f.box(-1.2,-2.05,.34,1.5,.6,.68,'Foyer 2')
    f.box(-1.2,-2.3,.7,1.9,.9,.05,'Wit')
    for x,y,w,l in ((1.6,.4,.8,.6),(-1.9,.2,.6,.6)):
        f.box(x,y,2.4,w,l,.3,'Stuc grijs')


def citadel(rng):
    """The shopping block of the Citadel: a sloping meadow on its roof with small houses along the edges."""
    x, d = citadel_plek
    f = Frame('Citadel',x,d,stadskern.ground(x,d)-.02,raster)
    w, l = 8., 6.
    def dak(u, v):
        return .95+.95*ease((v/l+.5)*1.1)*(1.-.35*(2.*u/w)**2)
    for i in (-1,1):
        for j in (-1,1):
            g = f.child(i*w*.26,j*l*.26)
            a, b = w*.46, l*.46
            g.box(0.,0.,.45,a,b,.9,'Stuc grijs')
            for p,wide in zijden(g,a,b):
                k = round(wide/.3)
                for q in range(k):
                    panel(p,((q+.5)/k-.5)*wide,-.006,.28,.24,.44,rng.choice(('Raam 3','Raam 5','Raam 2')))
                    if q%2:
                        panel(p,((q+.5)/k-.5)*wide,-.006,.7,.22,.2,ruit(rng))
    n, m = 20, 16
    def at(i, j):
        u, v = (i/n-.5)*w, (j/m-.5)*l
        return u, v, dak(u,v)
    for i in range(n):
        for j in range(m):
            if i not in (9,10) or j > 11:
                f.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],'Gras')
    f.face([(u,v,.4) for u,v in ((-.42,-l*.5),(.42,-l*.5),(.42,l*.3),(-.42,l*.3))],'Schelpen')
    for s in (-1,1):
        f.face([(s*w*.05,-l*.5,.4),(s*w*.05,l*.25,.4),(s*w*.05,l*.25,dak(0.,l*.25)),(s*w*.05,-l*.5,dak(0.,-l*.5))][::s],'Stuc wit')
    f.face([(-.42,l*.25,.4),(.42,l*.25,.4),(.42,l*.25,dak(0.,l*.25)),(-.42,l*.25,dak(0.,l*.25))],'Stuc wit')
    rim = [(i,0) for i in range(n+1)]+[(n,j) for j in range(1,m+1)]+[(i,m) for i in range(n-1,-1,-1)]+[(0,j) for j in range(m-1,0,-1)]
    for a,b in zip(rim,rim[1:]+rim[:1]):
        p, q = at(*a), at(*b)
        f.face([(p[0],p[1],.85),(q[0],q[1],.85),q,p],'Beton')
    spots = [(s*(w*.5-.4),-l*.5+.5+.7*j) for s in (-1,1) for j in range(8)]+[(-w*.5+1.2+.68*i,l*.5-.4) for i in range(9)]+[(-w*.5+1.2+.7*i,-l*.5+.4) for i in (0,1,2,6,7,8)]
    for u,v in spots:
        g = f.child(u,v,dak(u,v)-.05)
        g.box(0.,0.,.25,.48,.5,.5,rng.choice(('Baksteen rood','Rood','Stuc wit','Ceder','Baksteen rood')))
        g.box(0.,0.,.51,.52,.54,.03,'Antraciet')
        for p,wide in zijden(g,.48,.5):
            panel(p,-.06,-.006,.3,.2,.26,ruit(rng,True))
    blok(f.child(.3,-.35),.95,.95,6,.36,'Turkoois',rng,z=.9,takt=.24,raam=(.62,.62),dak='Grind',warm=True)
    for i in range(9):
        u, v = rng.uniform(-3.,3.), rng.uniform(-1.8,1.8)
        mens(f.child(u,v,dak(u,v),rng.uniform(0.,360.)),rng,.2)
    for u in (-2.4,2.6):
        f.light('Citadel',(u,-l*.5-.9,1.),14.,.2,'ffd9a0')


def alsop(rng):
    """Alsop's entertainment block: a cedar hotel on stilts, two potatoes and a front of coloured glass."""
    x, d = -10.8, 14.8
    f = Frame('Alsop',x,d,stadskern.ground(x,d)-.02,raster)
    f.box(0.,.4,.35,5.8,2.2,.7,'Stuc grijs')
    tones = ('Rood','Oranje','Geel','Limoen','Groen','Turkoois','Hemelsblauw','Blauw','Paars','Roze')
    for i in range(30):
        panel(f,-2.8+.193*i,-.71,.38,.175,.62,tones[(i*3+i//4)%10])
    g = f.child(.5,.3,1.25)
    g.box(0.,0.,.85,4.2,1.5,1.7,'Ceder')
    for p,wide in zijden(g,4.2,1.5):
        for i in range(round(wide/.3)):
            for j in range(4):
                if rng.random() < .8:
                    panel(p,((i+.5)/round(wide/.3)-.5)*wide,-.006,.26+.42*j,.13,.24,ruit(rng,True))
    for i in range(7):
        f.tube((-1.4+.62*i,-.2,.7),(-1.4+.62*i+rng.uniform(-.14,.14),-.2,1.26),.035,'Staal donker',n=5)
    f.lump(-2.5,-.7,.62,.85,.75,.62,'Bamboe',n=12,bands=6)
    f.lump(2.9,-.5,.56,.95,.8,.56,'Zilver',n=12,bands=6)


def bibliotheek(rng):
    """The new library: a wedge of dark concrete with ribbons of light."""
    x, d = bieb_plek
    f = Frame('Nieuwe Bibliotheek',x,d,stadskern.ground(x,d)-.02,raster+5.)
    low, high = [(-1.6,-1.1),(1.7,-1.2),(1.5,1.2),(-1.6,1.1)], (.95,1.75,1.8,1.)
    for k in range(4):
        a, b, p, q = low[k], low[(k+1)%4], high[k], high[(k+1)%4]
        n = 7
        for j in range(n):
            m = 8 if j%2 else 1
            for i in range(m):
                s, t = i/m, (i+1)/m
                c, e = [tuple(a[o]+(b[o]-a[o])*v for o in (0,1)) for v in (s,t)]
                y, w = p+(q-p)*s, p+(q-p)*t
                f.face([(*c,y*j/n),(*e,w*j/n),(*e,w*(j+1)/n),(*c,y*(j+1)/n)],rng.choice(('Raam 3','Raam 5','Raam 2')) if j%2 else 'Antraciet')
    f.face([(*p,z) for p,z in zip(low,high)],'Grind')
    for i in range(4):
        u = -1.1+.7*i
        f.box(u,.1,.95+.24*(u+1.6)+.06,.4,1.3,.08,'Glaswand 2')


def wtc(rng):
    """The Carlton with its fire-red fins, 120 m high, beside the lower offices around the station."""
    x, d = stadskern.spot(-1.5,.4575)
    f = Frame('Carlton',x,d,stadskern.ground(x,d)-.05,raster+4.)
    def toren(g, w, l, n, h, dicht):
        top = n*h
        g.box(0.,0.,.5*top,w,l,top,'Glaswand 3')
        for p,wide in zijden(g,w,l):
            c = 2*round(wide/.2)
            for j in range(n):
                for i in range(c//2):
                    panel(p,((i+.5)/(c//2)-.5)*wide,-.004,(j+.55)*h,wide/(c//2)*.94,.7*h,ruit(rng) if rng.random() < .55 else 'Glaswand %d'%rng.choice((0,1,3)))
            for i in range(c+1):
                last = n if i%4 == 0 else rng.randint(round(dicht*n)-1,n-1)
                p.box((i/c-.5)*wide,-.02,.5*last*h,.022,.05,last*h,'Rood')
        g.box(0.,0.,top+.02,w+.05,l+.05,.05,'Rood')
        return top
    top = toren(f,1.6,1.3,33,.19,.4)
    f.tube((.2,0.,top),(.2,0.,top+1.1),.045,'Staal',.015,n=5)
    f.lump(.2,0.,top+1.12,.05,.05,.05,'Rood licht',n=5,bands=2)
    toren(f.child(1.7,.1),1.7,1.3,12,.19,.7)
    toren(f.child(-1.35,-.2),1.1,1.2,6,.19,.8)
    stadskern.reserve(x,d,5.4,2.4,radians(raster))
    for u,top,h,w,l,style,tone in ((-3.4,.4555,4.4,1.4,1.4,'ribbon','d8c4a2'),(1.9,.4535,2.4,1.7,1.2,'glass','3b3d44'),(3.8,.454,2.6,1.4,1.2,'fins','f2f0ea'),(-9.4,.4545,3.4,1.5,1.3,'ribbon','e6ded0'),(-16.6,.456,2.8,1.6,1.3,'glass','7f97a6'),(12.6,.4525,3.,1.4,1.2,'stone','cfa27c')):
        stadskern.put(bd.skyscraper(h,w,l,style=style,tone=tone,podium=False,pitch=.2,storey=.24),*stadskern.spot(u,top),radians(raster),haze=.08)


def la_defense(rng):
    """The offices of La Défense: silver outside, with courts of glass whose colour shifts through the rainbow."""
    x, d = stadskern.spot(7.6,.4535)
    f = Frame('La Défense',x,d,stadskern.ground(x,d)-.02,raster-3.)
    shades = []
    for i,(tone,tint) in enumerate((('d8433c','ff5a48'),('ee7f35','ff9a4a'),('f3c43f','ffdc6a'),('9fc648','c0ec6a'),('3f9e78','5fe0a8'),('3f8fc0','62bef0'),('5a5fb4','8088f0'),('a3509c','e070d6'))):
        shades.append('Folie %d'%i)
        surface(shades[-1],tone,.18,.35)
        gloed(shades[-1],tint,.22,(.5,.1,.6,1.,1.3))
    w, h = 6.2, .36
    # A long wing with three shorter ones in front of it, around two courts that open towards the lake.
    for k,(a,b,p,q,n) in enumerate(((0.,1.3,w,.8,5),(-w*.5+.35,-.2,.7,2.2,4),(w*.5-.35,-.2,.7,2.2,4),(.2,-.2,.7,2.2,3))):
        f.box(a,b,.5*n*h,p,q,n*h,'Zilver')
        f.box(a,b,n*h+.02,p+.04,q+.04,.04,'Grind')
        for side,(g,wide) in enumerate(zijden(f.child(a,b),p,q)):
            m = max(2,round(wide/.17))
            inside = side == 0 and k == 0 or side == 1 and k in (1,3) or side == 3 and k in (2,3)
            for j in range(n):
                for i in range(m):
                    t = (i+.5)/m
                    panel(g,(t-.5)*wide,-.006,(j+.52)*h,wide/m*.94,h*(.88 if inside else .5),shades[int((t*(12 if k == 0 else 4)+j*.9+k*2)%8)] if inside else ruit(rng))
    f.light('La Défense',(0.,-2.4,.9),16.,.2,'fff0d8',(0.,1.,.9))
    stadskern.reserve(x,d,w+.6,4.4,radians(raster))


# --- Boats -------------------------------------------------------------------------------------

waait = 24.                             # where the wind blows to. All sails and flags follow it


def doekvlak(f, points, mat):
    """A face of thin cloth, turned towards the viewer."""
    a, b, c = (f.p(*q) for q in points[:3])
    f.face(points if (b-a).cross(c-a).dot(camera.location-a) > 0. else points[::-1],mat)


def romp(f, l, beam, kleur, streep, sheer=1., spiegel=True, dek='Vlonder'):
    """Swept hull along x with a sheer stripe and a gunwale."""
    last = None
    for u,b,h in ((-.49,.72 if spiegel else .3,.97),(-.4,.9 if spiegel else .66,.87),(-.2,.99,.8),(.05,1.,.76),(.27,.8,.86),(.42,.42,1.06),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.95,.3*top),(1.02,.85*top),(1.05,top))
        flanks = [[((u*.98 if j < 1 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,side in enumerate(flanks):
                for j,tone in enumerate((kleur,kleur,streep)):
                    quad = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],dek)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],kleur)
        last = flanks


def zeil(f, a, b, c, bolling, mat, n=4, banen=None):
    """A bellied triangular sail between tack a, clew b and head c. banen gives rows of the cloth another colour."""
    rows = []
    for j in range(n+2):
        t = j/(n+1.)
        row = []
        for i in range(n+1):
            u = i/n
            q = sin(pi*u)*(1.-t)*sin(pi*min(1.,.3+.7*t))
            row.append(tuple(a[k]+(b[k]-a[k])*u*(1.-t)+(c[k]-a[k])*t+bolling[k]*q for k in range(3)))
        rows.append(row)
    for j,(low,up_) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            doekvlak(f,[low[i],low[i+1],up_[i+1],up_[i]] if j < n else [low[i],low[i+1],up_[i]],(banen or {}).get(j,mat))


def tuig(yaw):
    """The side on which the sails stand for a course, and the angle of the boom."""
    rel = radians(waait-yaw)
    return (1 if sin(rel) > 0. else -1), radians(14.+58.*(1.+cos(rel))*.5)


def zeiler(f, l, s, x, vest):
    """A sailor who sits on the windward rail."""
    f.tube((x*l,-s*.1*l,.13*l),(x*l,-s*.19*l,.16*l),.035*l,'Marine',n=4)
    f.tube((x*l,-s*.17*l,.15*l),(x*l,-s*.21*l,.31*l),.045*l,vest,.04*l,n=6)
    f.lump(x*l,-s*.215*l,.355*l,.03*l,.03*l,.035*l,'Huid',n=6,bands=2)
    f.lump(x*l,-s*.21*l,.375*l,.032*l,.032*l,.024*l,'Haar',n=6,bands=2)


def zwaardboot(x, d, yaw, l, romp_, streep, doek='Doek', banen=None, spinaker=None, crew=2, name='Zeilboten'):
    """An open sailing boat with a main sail, a jib and perhaps a spinnaker in the given colours."""
    f = Frame(name,x,d,peil+.02,yaw)
    s, b = tuig(yaw)
    romp(f,l,.34*l,romp_,streep,.8)
    m, top, e = .12*l, 1.42*l, .56*l
    f.tube((m,0.,.08*l),(m,0.,top),.011*l,'Mast',.007*l,n=4)
    clew = m-e*cos(b), s*e*sin(b), .3*l
    f.tube((m,0.,.28*l),clew,.009*l,'Mast',n=4)
    zeil(f,(m-.02*l,0.,.31*l),clew,(m,0.,.98*top),(0.,s*.1*l,0.),doek,5,banen)
    zeil(f,(.49*l,0.,.15*l),(m-.1*l,s*(.1+.1*b)*l,.22*l),(m+.02*l,0.,.8*top),(0.,s*.08*l,0.),doek,4)
    for i in range(crew):
        zeiler(f,l,s,-.14-.13*i,('Oranje','Geel','Rood')[i])
    if spinaker:
        def at(i, j):
            u, t = i/3.-1., j/6.
            wide = .36*l*sin(pi*(.1+.6*t))
            return .4*l+.34*l*sin(pi*min(1.,.1+.85*t))*(1.-.45*u*u), s*.16*l*t+u*wide, .86*top-t*(.86*top-.34*l)+.05*l*u*u*t
        for j in range(6):
            for i in range(6):
                doekvlak(f,[at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],spinaker[(i if len(spinaker) > 2 else j//2)%len(spinaker)])


def optimist(f, l, doek, s=1., bemand=True):
    """A child's dinghy below its sprit sail."""
    prism(f,[(-.5*l,-.2*l),(.4*l,-.17*l),(.5*l,0.),(.4*l,.17*l),(-.5*l,.2*l)],-.02*l,.15*l,'Wit','Vlonder')
    f.tube((.28*l,0.,.1*l),(.28*l,0.,.98*l),.016*l,'Mast',n=5)
    doekvlak(f,[(.27*l,0.,.27*l),(-.45*l,.2*s*l,.26*l),(-.36*l,.27*s*l,1.2*l),(.27*l,0.,.93*l)],doek)
    if bemand:
        f.tube((-.16*l,-.1*s*l,.14*l),(-.17*l,-.12*s*l,.36*l),.06*l,'Oranje',.05*l,n=6)
        f.lump(-.17*l,-.12*s*l,.42*l,.045*l,.045*l,.05*l,'Huid',n=6,bands=2)


def sloep(f, l, kleur, rng, gasten=4):
    """An open launch with cushions and a party on board."""
    romp(f,l,.36*l,kleur,'Wit',.95)
    f.box(-.05*l,0.,.125*l,.62*l,.22*l,.02*l,'Bamboe')
    f.box(.02*l,0.,.18*l,.09*l,.1*l,.09*l,'Wit')
    for i in range(gasten):
        a = -.32+.62*i/max(1,gasten-1)
        g = f.child(a*l,(-1)**i*.09*l,.1*l,rng.uniform(0.,360.))
        g.tube((0.,0.,0.),(0.,0.,.12*l),.04*l,rng.choice(('Rood','Wit','Hemelsblauw','Geel','Roze')),.035*l,n=6)
        g.lump(0.,0.,.155*l,.026*l,.026*l,.032*l,'Huid',n=6,bands=2)
        g.lump(0.,.004*l,.17*l,.028*l,.028*l,.02*l,rng.choice(('Haar','Blond')),n=6,bands=2)


def supper(f, h, plank, rng):
    """Somebody standing on a paddle board."""
    l = 1.75*h
    prism(f,[(-.5*l,-.05*l),(-.3*l,-.11*l),(.2*l,-.11*l),(.5*l,0.),(.2*l,.11*l),(-.3*l,.11*l),(-.5*l,.05*l)],-.02,.05*h,plank)
    mens(f.child(0.,0.,.05*h,90.),rng,h)
    f.tube((.2*h,.16*h,1.05*h),(.24*h,.2*h,-.05*h),.018*h,'Zwart',n=4)


def zwaan(f, k):
    """A mute swan."""
    f.lump(0.,0.,.06*k,.22*k,.12*k,.1*k,'Wit',n=8,bands=4)
    f.lump(-.12*k,0.,.12*k,.16*k,.1*k,.07*k,'Wit',n=7,bands=3)
    f.line([(.17*k,0.,.07*k),(.24*k,0.,.2*k),(.2*k,0.,.33*k),(.25*k,0.,.4*k)],.03*k,'Wit',n=5)
    f.lump(.28*k,0.,.405*k,.055*k,.036*k,.036*k,'Wit',n=6,bands=2)
    f.tube((.31*k,0.,.4*k),(.38*k,0.,.375*k),.018*k,'Oranje',.006*k,n=4)


def vloot(rng):
    """The boats under way. Their wakes are drawn by meer()."""
    looks = (('Wit','Rood','Doek',None,None),('Wit','Blauw','Doek',{0:'Rood',1:'Rood'},None),('Marine','Wit','Doek',None,None),('Wit','Oranje','Doek',{1:'Blauw',2:'Blauw'},None),
             ('Rood','Wit','Doek',None,('Rood','Geel','Wit')),('Wit','Marine','Doek',{0:'Oranje',1:'Oranje'},('Turkoois','Wit')),('Geel','Wit','Hemelsblauw',None,None),('Marine','Wit','Rood',None,None),('Wit','Groen','Doek',{2:'Limoen',3:'Limoen'},None),('Wit','Rood','Geel',None,None))
    for (x,d,yaw,l,_),look in zip(boten,looks):
        zwaardboot(x,d,yaw,l,*look)
    f = Frame('Optimisten')
    for i,(x,d,yaw) in enumerate(((-1.6,-33.4,40.),(.9,-35.2,52.),(-3.8,-31.,48.),(3.4,-33.,36.),(1.8,-38.4,44.))):
        optimist(f.child(x,d,peil+.02,yaw),1.05,('Doek','Rood','Geel','Doek','Turkoois')[i],tuig(yaw)[0])
    sloep(Frame('Sloepen',11.4,.4,peil+.02,196.),1.7,'Marine',rng)
    sloep(Frame('Sloepen',-12.6,-3.6,peil+.02,12.),1.6,'Groen',rng)
    for x,d,h in ((-4.9,-21.6,.42),(6.4,-36.6,.5),(7.7,-35.6,.5)):
        supper(Frame('Suppers',x,d,peil+.02,rng.uniform(150.,210.)),h,rng.choice(('Turkoois','Geel','Oranje')),rng)
    for i,(x,d) in enumerate(((-14.,-31.4),(-13.2,-32.),(-12.6,-31.),(12.6,-9.),(12.,-8.2))):
        zwaan(Frame('Zwanen',x,d,peil,rng.uniform(-40.,40.)+(180. if i%2 else 0.)),1.3 if x < 0. else .9)
    f = Frame('Zwemmers')
    for i in range(9):
        x = rng.uniform(.4,8.)
        d = -47.6+.35*abs(x-1.)+rng.uniform(.6,2.8)
        g = f.child(x,d,peil,rng.uniform(0.,360.))
        g.lump(0.,0.,.07,.07,.07,.09,'Huid',n=7,bands=3)
        g.lump(0.,.012,.1,.075,.075,.07,rng.choice(('Haar','Blond','Rood')),n=7,bands=2)
        g.tube((0.,-.06,.02),(.05,-.24,.1),.03,'Huid',n=4)


def meeuwen(rng):
    f = Frame('Meeuwen')
    for i in range(22):
        x, d, z = (rng.uniform(-9.,-4.),rng.uniform(-8.,2.),rng.uniform(1.,3.6)) if i < 9 else (rng.uniform(-9.,6.),rng.uniform(-40.,-24.),rng.uniform(1.,4.))
        g, lift, k = f.child(x,d,z,rng.uniform(0.,360.)), rng.uniform(-.03,.08), .8 if d > -10. else 1.1
        g.lump(0.,0.,0.,.085*k,.03*k,.032*k,'Wit',n=5)
        for s in (-1,1):
            g.face([(.045*k,s*.02*k,.01),(.02*k,s*.13*k,.02+lift),(-.03*k,s*.13*k,.02+lift),(-.045*k,s*.02*k,.01)][::s],'Wit')
            g.face([(.02*k,s*.13*k,.02+lift),(-.05*k,s*.27*k,.01+.6*lift),(-.03*k,s*.13*k,.02+lift)][::s],'Staal')


# --- The south shore ---------------------------------------------------------------------------

def lengte(d):
    """How tall people are drawn at this depth."""
    return .27+.0072*max(0.,-d)


def lint(name, line, w, mat, lift=.035, o=0.):
    """A ribbon over the ground along a sampled line."""
    f = Frame(name)
    edges = [[beside(p,o+k*w) for k in (-.5,0.,.5)] for p in line]
    for a,b in zip(edges,edges[1:]):
        for i in (0,1):
            f.face([(*q,grond(*q)+lift) for q in (a[i+1],b[i+1],b[i],a[i])][::-1],mat)


def fietser(f, h, rng):
    """A cyclist riding towards +x."""
    for x in (-.32,.32):
        f.tube((x*h,-.012*h,.2*h),(x*h,.012*h,.2*h),.2*h,'Rubber',n=11)
        f.tube((x*h,-.022*h,.2*h),(x*h,.022*h,.2*h),.155*h,'Staal',n=11)
    f.line([(-.32*h,0.,.2*h),(-.08*h,0.,.55*h),(.26*h,0.,.57*h),(.32*h,0.,.2*h)],.02*h,rng.choice(('Rood','Blauw','Zwart','Turkoois','Wit')),n=4)
    for s in (-1,1):
        f.line([(-.1*h,s*.05*h,.68*h),(.1*h,s*.06*h,.52*h),(.02*h,s*.06*h,(.26-.08*s)*h)],.045*h,'Marine',n=4)
        f.tube((.04*h,s*.09*h,1.*h),(.25*h,s*.1*h,.7*h),.03*h,'Huid',n=3)
    f.tube((-.1*h,0.,.64*h),(.02*h,0.,1.06*h),.1*h,rng.choice(('Wit','Geel','Rood','Hemelsblauw','Groen','Oranje')),.12*h,n=6)
    f.lump(.05*h,0.,1.17*h,.075*h,.07*h,.085*h,'Huid',n=6,bands=2)
    f.lump(.04*h,0.,1.21*h,.085*h,.08*h,.07*h,rng.choice(('Haar','Blond','Wit')),n=6,bands=2)


def riet(f, h, rng):
    """A clump of common reed with its plumes."""
    def blad(a, b, bend, wide, mat):
        mid = tuple(.5*(p+q) for p,q in zip(a,b))
        mid = mid[0]-bend*.4*(b[0]-a[0]), mid[1]-bend*.4*(b[1]-a[1]), mid[2]+bend*(b[2]-a[2])
        f.face([(a[0]-.6*wide,a[1],a[2]),(a[0]+.6*wide,a[1],a[2]),(mid[0]+wide,mid[1],mid[2]),(mid[0]-wide,mid[1],mid[2])],mat)
        f.face([(mid[0]-wide,mid[1],mid[2]),(mid[0]+wide,mid[1],mid[2]),b],mat)
    first = len(f.parts.faces)
    for _ in range(10):
        a, r = rng.uniform(0.,2*pi), .19*h*sqrt(rng.random())
        foot = r*cos(a), r*sin(a), -.12*h
        out, up_ = rng.uniform(.04,.3)*h, rng.uniform(.6,1.02)*h
        blad(foot,(foot[0]+out*cos(a)+.06*h,foot[1]+out*sin(a),up_),rng.uniform(.02,.16),.016*h*rng.uniform(.8,1.3),'Riet %d'%rng.choice((0,1,1,2,2,3,3,4)))
    for _ in range(3):
        a, r = rng.uniform(0.,2*pi), .17*h*sqrt(rng.random())
        x, d, z = r*cos(a), r*sin(a), rng.uniform(.98,1.2)*h
        f.face([(x-.006*h,d,0.),(x+.006*h,d,0.),(x+.035*h,d,z-.1*h),(x+.025*h,d,z-.1*h)],'Riet 4')
        f.face([(x+.03*h,d,z-.13*h),(x+.062*h,d,z-.04*h),(x+.08*h,d,z+.05*h),(x+.022*h,d,z-.03*h)],'Riet %d'%rng.choice((4,5,5,6)))
    f.finish_crown(first)


steiger = (-11.2,-39.4), (-2.4,-35.6)   # the jetty of the sailing school
brug = [(28.,-21.4),(22.4,-20.9),(17.,-21.4),(13.2,-23.8),(12.,-27.8),(13.6,-32.),(13.4,-36.6),(10.6,-41.),(9.1,-44.8),(9.2,-47.6)]


def rietkragen(rng):
    """Reed beds along the shores, open at the beaches, the jetty and the bridge."""
    for i,p in enumerate(waterlijn[:-4]):
        x, d = p[:2]
        if abs(x) > 24. or zand(x,d) > .2 or any(hypot(x-a,d-b) < r for a,b,r in ((*steiger[0],1.6),(9.,-44.2,1.5),(17.4,-16.6,1.9))):
            continue
        near = x < 0. and d < -28. or x > 9. and d < -33.
        open_ = .5+.5*sin(.62*i+1.3*sin(.23*i))
        for _ in range(round((15. if near else 8.)*(.35+.65*open_))):
            a, b = beside(p,-rng.uniform(-1.4,.9)*(1. if near else .7))
            a, b = a+rng.uniform(-.4,.4), b+rng.uniform(-.4,.4)
            g = Frame('Crown clusters • riet %d'%(0 if x < -8. else 1 if x < 9. else 2 if d < -30. else 3),a,b,max(peil-.1,grond(a,b)),rng.uniform(-25.,25.))
            riet(g,(.5+.019*max(0.,-d))*rng.uniform(.75,1.2),rng)


def zeilschool(rng):
    """The jetty of the sailing school with its boats, and the shed on the bank."""
    (a,b),(p,q) = steiger
    n, turn = hypot(p-a,q-b), degrees(atan2(q-b,p-a))
    f = Frame('Zeilschool • steiger',a,b,peil,turn)
    k = round(n/.2)
    for i in range(k):
        f.box((i+.5)*n/k,0.,.34,n/k-.018,1.,.05,'Vlonder' if i%7 else 'Bamboe')
    for s in (-1,1):
        f.box(n*.5,s*.42,.28,n,.07,.09,'Schors')
        for i in range(6):
            f.tube((.5+i*(n-.7)/5.,s*.54,-.9),(.5+i*(n-.7)/5.,s*.54,.62),.055,'Schors',n=6)
            f.tube((.5+i*(n-.7)/5.,s*.54,.62),(.5+i*(n-.7)/5.,s*.54,.66),.06,'Wit',n=6)
    boats = Frame('Zeilschool • boten',a,b,peil+.02,turn)
    for i,(u,s,l,tone,sail) in enumerate(((2.6,-1,2.3,'Wit',None),(4.2,-1,2.2,'Marine',None),(5.8,-1,2.3,'Wit','Rood'),(7.4,-1,2.2,'Rood',None),(3.4,1,2.1,'Wit','Doek'),(5.1,1,2.1,'Geel',None),(6.8,1,2.1,'Wit','Hemelsblauw'))):
        g = boats.child(u,s*(.62+.5*l),0.,-90.*s+rng.uniform(-4.,4.))
        romp(g,l,.33*l,tone,'Wit' if tone != 'Wit' else 'Blauw',.8)
        g.tube((.12*l,0.,.08*l),(.12*l,0.,1.4*l),.011*l,'Mast',.007*l,n=4)
        g.tube((.1*l,0.,.28*l),(-.42*l,.02*l,.29*l),.035*l,'Blauw' if not sail else 'Mast',n=5)
        for e in (.49,-.47):
            g.tube((.12*l,0.,1.34*l),(e*l,0.,.13*l),.004*l,'IJzer',n=3)
        if sail:
            zeil(g,(.1*l,0.,.31*l),(-.42*l,.05*l,.31*l),(.12*l,0.,1.36*l),(0.,.05*l,0.),sail,4)
    for i,(u,v) in enumerate(((1.4,.1),(3.1,-.2),(4.9,.22),(6.4,-.1),(8.3,.1),(8.8,-.25),(9.1,.2))):
        mens(f.child(u,v,.37,rng.uniform(0.,360.)),rng,.55)
    for u in (1.2,5.2,9.2):
        lantaarn(f.child(u,.5,.36),1.3,11.)
    x, d = -13.6, -41.4
    g = Frame('Zeilschool • loods',x,d,grond(x,d)-.05,22.)
    g.box(0.,0.,.75,3.,2.,1.5,'Ceder')
    g.prism([(-1.65,1.42),(1.65,1.42),(1.65,1.5),(0.,2.2),(-1.65,1.5)],-1.2,2.4,'Zilver')
    for i in range(3):
        panel(g,-.95+.95*i,-1.006,.72,.6,.86,('Raam 3','Wit','Raam 5')[i])
    panel(g.child(1.5,0.,0.,90.),0.,-.006,.6,.9,1.2,'Marine')
    g.box(0.,-1.6,.06,3.2,1.2,.08,'Vlonder')
    for i in range(3):
        optimist(Frame('Zeilschool • boten',x-2.6+1.2*i,d-2.6-.3*i,grond(x-2.6+1.2*i,d-2.6-.3*i)+.03,70.),1.15,('Rood','Doek','Geel')[i],1.,False)


def weerwaterbrug(rng):
    """The winding footbridge between Filmwijk and the south shore, low above the water, with sides of bamboo."""
    line = curve(brug,.42)
    n = len(line)-1
    def z(i):
        return .1+.62*sin(pi*min(1.,max(0.,i/n)))**.7
    f, side = Frame('Weerwaterbrug'), Frame('Weerwaterbrug • bamboe')
    w = .62
    for i in range(n):
        a, b = line[i], line[i+1]
        p, q, r, s = beside(a,-w), beside(b,-w), beside(b,w), beside(a,w)
        f.face([(*s,z(i)),(*r,z(i+1)),(*q,z(i+1)),(*p,z(i))],'Vlonder' if i%2 else 'Bamboe')
        for o,flip in ((-w,1),(w,-1)):
            g, h = beside(a,1.18*o), beside(b,1.18*o)
            for k,way in ((1.,1),(.93,-1)):     # both faces of the boards
                c, e, u, v = beside(a,k*o), beside(b,k*o), beside(a,(k+.18)*o), beside(b,(k+.18)*o)
                side.face([(*c,z(i)-.16),(*e,z(i+1)-.16),(*v,z(i+1)+.5),(*u,z(i)+.5)][::flip*way],('Bamboe','Vlonder','Bamboe','Ceder')[i%4])
            f.tube((*g,z(i)+.52),(*h,z(i+1)+.52),.022,'Staal donker',n=4)
        if i%6 == 3:
            for o in (-.4,.4):
                x, d = beside(a,o)
                f.tube((x,d,-1.2),(x,d,z(i)-.05),.06,'Schors',n=6)
        if i%5 == 2:
            for o in (-w,w):
                x, d = beside(a,.96*o)
                f.lump(x,d,z(i)+.12,.03,.03,.03,'Lantaarn',n=5,bands=2)
        if i%18 == 9:
            Frame('Weerwaterbrug • licht',a[0],a[1],z(i)).light('Weerwaterbrug',(0.,0.,1.1),16.,.15,'ffcf90')
    for i in (6,13,14,23,31,38,39,50,58,66):
        if i < n:
            x, d = beside(line[i],rng.uniform(-.3,.3))
            g = Frame('Weerwaterbrug • mensen',x,d,z(i)+.01,degrees(line[i][2])+(0. if i%2 else 180.))
            (fietser if i in (13,38,58) else lambda f,h,r: mens(f,r,h))(g,lengte(d)*.92,rng)


def strand(rng):
    """Bathers, towels and windbreaks on the beach, and boats pulled up on the sand."""
    f, doek, count = Frame('Strand • mensen'), Frame('Strand • spullen'), 0
    taken = [(9.1,-47.2),(9.2,-46.),(8.2,-48.6),(9.,-48.8)]     # the end of the bridge and the paddle boards
    schermen = []
    for _ in range(1500):
        x, d = rng.uniform(-3.4,9.6), rng.uniform(-56.5,-43.)
        s, kind = wal(x,d), count%5
        if count > 25 or not .7 < s < 4.6 or zand(x,d) < .55 or any(hypot(x-a,d-b) < 1.05 for a,b in taken) or (
                kind == 4 and any(hypot(x-a,d-b) < 2.4 for a,b in schermen)):
            continue
        taken.append((x,d))
        z, h = grond(x,d), lengte(d)
        if kind in (0,1,3):
            g = doek.child(x,d,z+.02,rng.uniform(-40.,40.))
            for k in (0,1):
                g.box(.42*k*h*1.4,0.,.012,.5*h,1.1*h,.018,rng.choice(('Rood','Turkoois','Geel','Doek','Roze','Blauw')))
                if rng.random() < .75:
                    mens(f.child(x+.42*k*h*1.4,d+.2*h,z+.03,rng.uniform(-30.,30.)),rng,h,True)
            if kind == 0:
                g.tube((-.5*h,.3*h,0.),(-.42*h,.3*h,1.35*h),.02*h,'Wit',n=4)
                p = g.child(-.42*h,.3*h,1.02*h)
                tint = rng.choice(('Rood','Geel','Turkoois','Oranje'))
                for k in range(8):
                    a, b = 2*pi*k/8, 2*pi*(k+1)/8
                    p.face([(.85*h*cos(a),.85*h*sin(a),0.),(.85*h*cos(b),.85*h*sin(b),0.),(0.,0.,.34*h)],tint if k%2 else 'Doek')
        elif kind == 2:
            mensen('Strand • mensen',[(x,d,z,rng.choice((1,2,2)))],rng,h)
        else:                               # a windbreak of striped cloth
            schermen.append((x,d))
            g = doek.child(x,d,z,rng.uniform(-24.,24.))
            for k in range(8):
                g.box((k-3.5)*.3*h,0.,.32*h,.3*h,.012,.6*h,('Blauw','Doek')[k%2])
            for k in range(5):
                g.tube(((k-2)*.6*h,0.,0.),((k-2)*.6*h,0.,.74*h),.018*h,'Schors',n=4)
        count += 1
    for i,(x,d,turn,tone) in enumerate(((-3.2,-52.6,64.,'Doek'),(-2.2,-53.3,58.,'Rood'),(10.4,-46.2,120.,'Geel'))):
        optimist(Frame('Strand • boten',x,d,grond(x,d)+.04,turn),1.5,tone,1.,False)
    for i in range(3):
        g = Frame('Strand • boten',8.+.42*i,-48.6-.1*i,grond(8.,-48.6)+.06,76.)
        prism(g,[(-1.1,-.09),(-.6,-.2),(.5,-.2),(1.1,0.),(.5,.2),(-.6,.2),(-1.1,.09)],0.,.07,('Turkoois','Geel','Roze')[i])


tulpenveld = []


def tulpen(line, rng):
    """Curved beds of tulips along the path, on what was the ground of the Floriade."""
    f, bed = Frame('Terrace flowers • tulpen'), Frame('Tulpenbedden')
    n = len(line)
    for a,b,tones in ((.385,.47,('Rood','Geel','Paars')),(.505,.60,('Roze','Doek','Rood')),(.635,.70,('Geel','Oranje','Paars')),(.745,.80,('Doek','Roze','Rood'))):
        part = line[int(a*n):int(b*n)]
        for j,tone in enumerate(tones):
            o = 1.35+.62*j
            for p in part:
                tulpenveld.append(beside(p,o))
                for _ in range(9):
                    u, v = beside(p,o+rng.uniform(-.24,.24))
                    u, v = u+rng.uniform(-.25,.25), v+rng.uniform(-.1,.1)
                    z, h = grond(u,v), rng.uniform(.26,.36)
                    f.face([(u-.012,v,z),(u+.012,v,z),(u+.01,v,z+h)],'Linde 3')
                    f.face([(u+.01,v,z),(u+.05,v-.02,z),(u+.09*rng.choice((-1,1)),v,z+.7*h)],'Linde %d'%rng.choice((2,3,4)))
                    f.tube((u,v,z+h-.02),(u,v,z+h+.075),.032,tone,.042,n=5)
            for p,q in zip(part,part[1:]):
                bed.face([(*w,grond(*w)+.025) for w in (beside(p,o+.29),beside(q,o+.29),beside(q,o-.29),beside(p,o-.29))],'Aarde')


def strandtent(rng):
    """The beach bar beside the bridge, below strings of lamps."""
    x, d = 13.2, -45.4
    f = Frame('Strandtent',x,d,grond(x,d)-.04,-34.)
    f.box(0.,0.,.06,3.4,2.6,.1,'Vlonder')
    f.box(.4,.55,.75,2.4,1.2,1.3,'Ceder')
    panel(f,.4,-.056,.85,2.,.62,'Raam 5')
    f.box(.4,-.2,1.44,2.9,2.1,.07,'Doek')
    f.box(.4,-.16,.46,2.1,.16,.08,'Bamboe')
    for i in range(4):
        mens(f.child(-1.3+.75*i,-.75+.2*(i%2),.12,rng.uniform(-60.,60.)),rng,.55)
    for u,v,tint in ((-1.2,-1.05,'Turkoois'),(1.5,-1.1,'Rood')):
        p = f.child(u,v,.1)
        p.tube((0.,0.,0.),(0.,0.,1.15),.02,'Wit',n=4)
        lathe(p,[(1.,.62),(1.02,.6),(1.26,.03)],tint,8)
    masten = ((-1.65,-1.25),(1.65,-1.25),(1.65,1.25))
    for u,v in masten:
        f.tube((u,v,0.),(u,v,1.9),.022,'Wit',n=4)
    for a,b in zip(masten,masten[1:]):
        snoer = [(a[0]+(b[0]-a[0])*t/8.,a[1]+(b[1]-a[1])*t/8.,1.88-1.1*(t/8.)*(1.-t/8.)) for t in range(9)]
        f.line(snoer,.008,'IJzer',n=3)
        for p in snoer[1:-1]:
            f.lump(*p,.035,.035,.035,'Lantaarn',n=5,bands=2)
    f.light('Strandtent',(-.2,-.7,1.3),20.,.2,'ffcb82')
    for i in range(5):                      # bicycles left in the grass
        fiets = Frame('Strandtent • fietsen',x+1.9+.34*i,d-2.5+.3*i,grond(x+1.9+.34*i,d-2.5+.3*i),62.)
        for u in (-.2,.2):
            fiets.tube((u,-.008,.13),(u,.008,.13),.13,'Rubber',n=11)
            fiets.tube((u,-.011,.13),(u,.011,.13),.1,'Staal',n=11)
        fiets.line([(-.2,0.,.13),(-.05,0.,.36),(.17,0.,.37),(.2,0.,.13)],.014,('Rood','Zwart','Blauw','Turkoois','Wit')[i],n=4)


def picknick(rng):
    """Families on rugs in the grass."""
    f, kleed = Frame('Picknick • mensen'), Frame('Picknick • kleden')
    for x,d,turn,tone in ((-8.4,-50.6,20.,'Rood'),(-11.4,-47.4,-30.,'Turkoois'),(16.8,-50.6,15.,'Geel'),(-15.8,-52.6,40.,'Blauw')):
        z = grond(x,d)
        kleed.child(x,d,z,turn).box(0.,0.,.035,1.3,1.,.03,tone)
        kleed.child(x+.15,d+.1,z+.05,turn).box(0.,0.,.08,.24,.18,.15,'Bamboe')
        for k in range(3):
            a = 2.*pi*k/3.+.4
            mens(f.child(x+.42*cos(a),d+.36*sin(a),z+.05,degrees(a)-90.),rng,.55,True)


def oeverpad(rng):
    """The blue cycle path around the lake, with benches, lamps and cyclists, and meadow flowers in the grass."""
    line = curve(fietspad,.5)
    lint('Road bed',line,1.5,'Blauw asfalt')
    tulpen(line,rng)
    streep = Frame('Fietspad • strepen')
    for i in range(0,len(line)-1,3):
        a, b = line[i], line[i+1]
        streep.face([(*q,grond(*q)+.042) for q in (beside(a,.03),beside(b,.03),beside(b,-.03),beside(a,-.03))],'Wit')
    n = len(line)
    for i,share in enumerate((.2,.33,.42,.47,.56,.63,.7,.83)):
        p = line[int(share*n)]
        x, d = beside(p,.36 if i%2 else -.36)
        fietser(Frame('Fietsers',x,d,grond(x,d)+.04,degrees(p[2])+(0. if i%2 else 180.)),lengte(d),rng)
    for i,share in enumerate((.25,.36,.44,.52,.6,.67,.75)):
        p = line[int(share*n)]
        x, d = beside(p,-1.05)
        lantaarn(Frame('Fietspad • lantaarns',x,d,grond(x,d),degrees(p[2])),2.2,60.,.3)
        x, d = beside(line[int(share*n)+3],-1.3)
        g = Frame('Fietspad • banken',x,d,grond(x,d),degrees(p[2])+180.)
        g.box(0.,0.,.24,1.1,.32,.05,'Ceder')
        g.box(0.,.17,.45,1.1,.05,.2,'Ceder')
        for s in (-1,1):
            g.box(s*.42,0.,.12,.06,.28,.24,'IJzer')
        if i%2:
            mens(g.child(.2,-.02,.02),rng,.56,True)
    spots = []
    for share in (.38,.5,.58,.66):
        x, d = beside(line[int(share*n)],rng.uniform(-.5,.5))
        spots.append((x,d,grond(x,d)+.04,2))
    mensen('Wandelaars',spots,rng,.6)
    f = Frame('Terrace flowers • berm')
    gras = Frame('Crown clusters • berm')
    for _ in range(1500):
        x, d = rng.uniform(-22.,22.), rng.uniform(-72.,-36.)
        s = wal(x,d)
        if s < 1.6 or zand(x,d) > .12 or min(hypot(x-p[0],d-p[1]) for p in line[::2]) < 1.05 or any(hypot(x-a,d-b) < 1.9 for a,b in tulpenveld):
            continue
        z = grond(x,d)
        if sin(.7*x+.3*d)+.7*sin(.9*d-.5*x) > .2:
            tone = ('Wit','Geel','Wit','Paars','Rood')[int(3.+2.2*sin(.31*x-.23*d))%5]
            for _ in range(3):
                a, b = x+rng.uniform(-.25,.25), d+rng.uniform(-.25,.25)
                f.lump(a,b,z+rng.uniform(.1,.2),.035,.035,.026,tone,n=5,bands=2)
        first = len(gras.parts.faces)
        for _ in range(4):
            a, h = rng.uniform(0.,2*pi), rng.uniform(.16,.36)
            u, v = x+.1*cos(a), d+.1*sin(a)
            gras.face([(u-.02,v,z-.03),(u+.02,v,z-.03),(u+.12*cos(a)+.03,v+.1*sin(a),z+h)],'Linde %d'%rng.choice((2,3,4,4,5)))
        gras.finish_crown(first)


def wilg(name, x, d, h, rng):
    """A weeping willow, with strands that hang to the grass."""
    z = grond(x,d)
    f = Frame(name+' • stammen',x,d,z)
    f.tube((0.,0.,-.1),(.04*h,0.,.55*h),.05*h,'Schors',.03*h,n=7)
    crown = f.child(name='Crown clusters • '+name)
    first = len(crown.parts.faces)
    for i in range(34):
        a, c = 2.39996*i, 1.-1.7*(i+.5)/34
        r = .33*h*sqrt(max(0.,1.-c*c))
        crown.spray(r*cos(a),r*sin(a),h*(.72+.17*c),.11*h,.11*h,.075*h,'Wilg %d'%max(1,min(5,round(3.+1.4*c+rng.uniform(-.7,.7)))),rng,n=6,close=True)
    for i in range(560):
        a, r = 2.39996*i, h*rng.uniform(.16,.43)
        t, o = h*rng.uniform(.56,.8), h*rng.uniform(.05,.46)
        c, s, w = cos(a), sin(a), h*rng.uniform(.0045,.0095)
        top, end = (.88*r*c,.88*r*s,t), (1.05*r*c,1.05*r*s,o)
        mid = tuple(p+.4*(q-p) for p,q in zip(top,end))
        mid = mid[0]+.03*h*c, mid[1]+.03*h*s, mid[2]
        mat = 'Wilg %d'%rng.choice((1,2,2,3,3,4,5))
        crown.face([top,(mid[0]-s*w,mid[1]+c*w,mid[2]),(mid[0]+s*w,mid[1]-c*w,mid[2])],mat)
        crown.face([(mid[0]+s*w,mid[1]-c*w,mid[2]),(mid[0]-s*w,mid[1]+c*w,mid[2]),end],mat)
    crown.finish_crown(first)


def struik(x, d, r, rng):
    """A shrub, with blossom on some."""
    f = Frame('Crown clusters • struiken',x,d,grond(x,d))
    first = len(f.parts.faces)
    for i in range(12):
        a, c = 2.39996*i, 1.-1.3*(i+.5)/12
        q = .62*r*sqrt(max(0.,1.-c*c))
        f.spray(q*cos(a),q*sin(a),r*(.42+.36*c),.36*r,.36*r,.3*r,'Linde %d'%max(1,min(5,round(2.8+1.3*c+rng.uniform(-.6,.6)))),rng,n=6)
    f.finish_crown(first)
    bloem = rng.choice(('Wit','Roze','Geel',None))
    if bloem:
        g = Frame('Terrace flowers • struiken',x,d,grond(x,d))
        for i in range(26):
            a, c = 2.39996*i, rng.uniform(-.1,1.)
            q = .98*r*sqrt(1.-c*c)
            g.lump(q*cos(a),q*sin(a),r*(.42+.68*c),.06*r**.5,.06*r**.5,.05*r**.5,bloem,rng,n=5,bands=2)


def park(rng):
    """Trees on the shores: willows and poplars in the corners of the picture, lighter groups further back."""
    for x,d,h in ((-16.6,-45.2,6.4),(18.2,-42.6,5.6),(-19.4,-33.4,5.4)):
        wilg('Wilgen %d'%int(x > 0.),x,d,h,rng)
    for i in range(7):
        x, d = -21.2+.32*i, -31.4+3.1*i
        populier('Populieren west',x,d,grond(x,d),rng.uniform(6.,7.2),rng,11)
    for x,d,h,r,family in ((-20.6,-40.,5.2,1.7,'Linde'),(-20.4,-50.,5.6,1.9,'Linde'),(-14.6,-57.,3.9,1.3,'Wilg'),(21.,-50.,5.4,1.8,'Linde'),(17.4,-55.4,4.6,1.5,'Linde'),(22.4,-43.,5.,1.6,'Linde'),(-9.6,-62.4,3.2,1.1,'Linde'),
                           (12.4,-60.8,3.,1.,'Wilg'),(-22.6,-26.,4.6,1.5,'Linde'),(-22.4,-14.,3.8,1.3,'Linde'),(-24.,-7.6,3.4,1.2,'Linde')):
        boom('Oeverpark %d'%int(x > 0.),x,d,grond(x,d),h,r,family,rng,46,.29)
    for x,d,r in ((-18.8,-47.6,.8),(-13.,-54.8,.6),(-12.2,-43.6,.6),(-15.6,-42.6,.7),(15.4,-45.,.7),(14.4,-54.2,.7),(19.6,-46.6,.8),(-21.6,-58.4,1.1),(-17.8,-62.,1.),(21.6,-58.6,1.1),(17.8,-62.6,1.),(-5.6,-64.8,.8),(3.4,-66.,.8),(8.4,-64.2,.7)):
        struik(x,d,r,rng)


# --- Filmwijk and the Green Cathedral ------------------------------------------------------------

def kathedraal(rng):
    """The Green Cathedral: poplars on the plan of a Gothic church, in a clearing of the wood. The nave is seen along its axis."""
    X, D, turn = 17.7, -9.6, -3.
    kerk = Frame('Groene Kathedraal',X,D,0.,turn)
    def zet(u, v):
        return lokaal(kerk.p(u,v,0.))[:2]
    schip, beuk, stap = .98, 1.78, .84
    rijen = [-5.1+stap*i for i in range(11)]
    dwars = [v for v in rijen if .6 < v < 2.2]
    bomen = [(s*schip,v) for v in rijen for s in (-1,1)]+[(s*beuk,v) for v in rijen for s in (-1,1) if v not in dwars]
    bomen += [(s*(beuk+.78*k),v) for k in (1,2) for v in (dwars[0]-.42,dwars[-1]+.42) for s in (-1,1)]
    top = rijen[-1]
    bomen += [(o*sin(a),top+o*cos(a)+.2) for o,k in ((schip,3),(beuk,7)) for a in (radians(-75.+150.*i/(k-1)) for i in range(k))]
    weide, pad = Frame('Continuous park'), Frame('Groene Kathedraal • schelpenpad')
    def vloer(part, loop, lift, mat):
        part.face([(*(q := zet(*p)),grond(*q)+lift) for p in loop],mat)
    for i in range(24):                     # the lawn follows the ground in small pieces
        for j in range(9):
            u, v = -3.15+.7*j, -6.6+.55*i
            vloer(weide,[(u,v),(u+.7,v),(u+.7,v+.55),(u,v+.55)],.03,'Gazon')
    for a,b in zip(rijen,rijen[1:]):        # the ribs of the vaults, drawn on the floor in shells
        for p,q in (((-schip,a),(schip,b)),((schip,a),(-schip,b)),((-beuk,a),(-schip,a)),((schip,a),(beuk,a)),((-schip,a),(schip,a))):
            n = hypot(q[0]-p[0],q[1]-p[1])
            u, v = (q[1]-p[1])/n*.06, -(q[0]-p[0])/n*.06
            vloer(pad,[(p[0]+u,p[1]+v),(q[0]+u,q[1]+v),(q[0]-u,q[1]-v),(p[0]-u,p[1]-v)][::-1],.05,'Schelpen')
    for u,v in bomen:
        x, d = zet(u,v)
        populier('Groene Kathedraal',x,d,grond(x,d),rng.uniform(2.3,2.5),rng,3,.8)
    for i in range(4):
        x, d = zet((-1)**i*.3,-5.4+1.9*i)
        mens(Frame('Groene Kathedraal • bezoekers',x,d,grond(x,d)+.05,rng.uniform(0.,360.)),rng,.3)
    for v,watts in ((-3.6,15.),(1.4,18.),(4.,14.)):
        Frame('Groene Kathedraal • licht',*zet(0.,v),0.).light('Groene Kathedraal',(0.,0.,.6),watts,.2,'ffe2a8')
    placed = []
    c, s = cos(radians(turn)), sin(radians(turn))
    for _ in range(900):
        x, d = rng.uniform(14.2,25.), rng.uniform(-17.6,-1.4)
        u, v = (x-X)*c+(d-D)*s, (d-D)*c-(x-X)*s
        clear = max(abs(u)-(3.5 if .2 < v < 2.6 else 2.3),v-6.3,-9.-v)
        if len(placed) < 40 and clear > .3 and wal(x,d) > .9 and all(hypot(x-a,d-b) > 1. for a,b in placed) and not (u < 0. and v < 1.) and not (d > -4. and x < 21.):
            placed.append((x,d))
            h = rng.uniform(1.5,2.1)*(1.1 if u > 0. else .8)
            boom('Bos',x,d,grond(x,d),h,.42*h,rng.choice(('Linde','Linde','Populier')),rng,9)


def rijtje(f, n, w, l, lagen, steen, dak, rng, plat=False):
    """A terrace of n houses with a front garden, looking towards -y."""
    h = .36
    for i in range(n):
        u, up_ = (i-(n-1)*.5)*w, lagen+(rng.random() < .25)
        g = f.child(u,0.,0.)
        mat = steen if rng.random() < .7 else rng.choice(('Stuc wit','Ceder','Baksteen geel'))
        top = up_*h
        g.box(0.,0.,.5*top-.1,w-.01,l,top+.2,mat)
        for p,wide in zijden(g,w,l):
            for j in range(up_):
                for o in ((-.25,.25) if wide < .75 else (-.3,0.,.3)):
                    panel(p,o*wide,-.006,(j+.52)*h,.3*w,.58*h,ruit(rng,True))
        panel(g,-.3*w,-l*.5-.012,.15,.2*w,.3,rng.choice(('Rood','Marine','Groen','Geel')))
        if plat:
            g.box(0.,0.,top+.02,w,l,.05,'Bitumen')
            if rng.random() < .5:
                g.box(.1*w,.1*l,top+.14,.5*w,.4*l,.22,'Stuc wit')
        else:
            g.face([(-.5*w,-.54*l,top-.02),(.5*w,-.54*l,top-.02),(.5*w,0.,top+.42),(-.5*w,0.,top+.42)],dak)
            g.face([(.5*w,.54*l,top-.02),(-.5*w,.54*l,top-.02),(-.5*w,0.,top+.42),(.5*w,0.,top+.42)],dak)
            for s in (-1,1):
                g.face([(s*.5*w,-.5*l*s,top),(s*.5*w,.5*l*s,top),(s*.5*w,0.,top+.4)],mat)
            if rng.random() < .55:
                g.face([(-.4*w,-.46*l,top+.075),(.4*w,-.46*l,top+.075),(.4*w,-.14*l,top+.335),(-.4*w,-.14*l,top+.335)],'Glas')


def filmwijk(rng):
    """The houses of the Filmwijk behind the beach on the east shore."""
    for x,d,turn,n,lagen,steen,dak,plat in ((20.6,-1.6,38.,7,2,'Baksteen rood','Dakpan',False),(23.4,-3.6,38.,7,2,'Baksteen bruin','Bitumen',True),(24.6,1.2,38.,5,3,'Stuc wit','Bitumen',True)):
        rijtje(Frame('Filmwijk',x,d,grond(x,d)-.02,turn),n,.68,1.05,lagen,steen,dak,rng,plat)
    spots = []
    for i in range(14):
        x, d = 17.4+rng.uniform(-1.4,2.6), -1.6+rng.uniform(-1.6,1.4)
        if zand(x,d) > .4 and .3 < wal(x,d) < 2.6:
            spots.append((x,d,grond(x,d),rng.choice((1,2,2))))
    mensen('Lumièrestrand',spots,rng,.28)
    for x,d in ((17.6,-3.4),(19.6,-3.3),(21.6,-.2),(23.2,1.6),(19.,-5.4),(22.4,-5.8)):
        boom('Filmwijk',x,d,grond(x,d),rng.uniform(1.6,2.1),.6,'Linde',rng,8)
    for x,d in ((17.,-3.),(19.6,-.4),(22.,1.4)):
        lantaarn(Frame('Filmwijk • lantaarns',x,d,grond(x,d)),1.1,7.)


# --- Life along the quay -------------------------------------------------------------------------

def stadsstrand(rng):
    """The town beach below the Esplanade, with its pavilion."""
    f = Frame('Fine shingle')
    n, m = 12, 7
    def at(i, j):
        s, t = -7.1+3.3*i/n, .7-2.9*j/m
        return *kade(s,t), .03-.52*ease(j/m)*(1.+.12*sin(2.1*i))
    for i in range(n):
        for j in range(m):
            f.face([at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)],'Zand')
    g = stad('Strand22',-4.7,1.45)
    g.box(0.,0.,.28,1.5,.8,.5,'Ceder')
    panel(g,0.,-.41,.28,1.36,.34,'Raam 5')
    g.box(0.,-.1,.55,1.8,1.2,.05,'Wit')
    g.box(-.1,-.75,.05,2.1,.7,.05,'Vlonder')
    for i in range(3):
        p = g.child(-.8+.7*i,-.85,.06)
        p.tube((0.,0.,0.),(0.,0.,.42),.01,'Wit',n=4)
        lathe(p,[(.36,.27),(.37,.26),(.46,.02)],('Rood','Doek','Oranje')[i],8)
    spots = []
    for i in range(15):
        s, t = rng.uniform(-6.8,-4.),rng.uniform(-1.05,.3)
        spots.append((*kade(s,t),.03-.52*ease((.7-t)/2.9),rng.choice((1,2,2,3))))
    mensen('Stadsstrand • mensen',spots,rng,.25)


def kadeleven(rng):
    """Trees, lamps, people and moored boats along the quay and on the Esplanade."""
    for i in range(12):
        s = 8.2+1.32*i
        boom('Kade oost',*kade(s,1.35),0.,rng.uniform(1.25,1.5),.42,'Linde',rng,7)
    for i in range(6):
        boom('Kade west',*kade(-24.4+1.36*i,1.5),0.,rng.uniform(1.25,1.5),.42,'Linde',rng,7)
    for s,t in ((-2.9,2.6),(-2.9,4.),(-2.9,5.4),(-1.1,3.6),(-1.1,5.2),(.7,3.),(.7,4.6),(2.5,2.6),(2.5,4.2),(4.3,3.2),(4.3,4.8),(6.1,2.6),(6.1,4.2),(7.6,3.),(-8.3,3.6),(-8.3,5.),(-13.,1.2),(-7.7,1.6)):
        boom('Esplanade',*kade(s,t),0.,rng.uniform(1.2,1.45),.42,rng.choice(('Linde','Linde','Populier')),rng,7)
    for i,s in enumerate((-22.,-19.4,-17.,-13.2,-11.,-8.9,-6.6,7.7,10.2,12.7,15.2,17.7,20.2)):
        lantaarn(stad('Kade • lantaarns',s,.5),1.05,8. if i%2 == 0 or i in (5,7) else 0.)
    for i,(s,t) in enumerate(((-3.,1.9),(.2,2.2),(3.4,1.9),(6.6,1.8),(-.4,6.2),(3.4,6.2))):
        lantaarn(stad('Esplanade • lantaarns',s,t),1.15,9. if i in (0,2,3,4) else 0.)
    spots = [(*kade(rng.uniform(7.4,21.),rng.uniform(.35,1.7)),.01,rng.choice((1,2,2,3))) for _ in range(18)]
    spots += [(*kade(rng.uniform(-23.,-6.8),rng.uniform(.35,.9)),.01,rng.choice((1,2,2))) for _ in range(16)]
    spots += [(*kade(rng.uniform(-3.2,7.4),rng.uniform(1.5,6.4)),.01,rng.choice((1,2,2,3))) for _ in range(28)]
    mensen('Kade • mensen',spots,rng,.26)
    for i in range(6):
        s = rng.uniform(-22.,20.)
        if not -4. < s < 7.4:
            fietser(stad('Kade • fietsers',s,1.05,.01,0. if i%2 else 180.),.27,rng)
    for i,s in enumerate((8.6,10.8,13.2,15.4,17.6,-17.6,-20.2,-12.2)):
        sloep(stad('Kade • sloepen',s,-.42,peil+.02,4. if i%2 else 184.),1.5,('Wit','Marine','Rood','Groen')[i%4],rng,2 if i%3 else 0)
    for i in range(4):
        vlag(stad('Esplanade • vlaggen',-3.4+.5*i,1.3),1.9,.62,(('Rood','Wit','Blauw'),('Groen','Wit'),('Geel','Blauw'),('Rood','Wit','Blauw'))[i])


def plantsoen(rng):
    """Lawns, hedges and parked cars between the boulevard and the first houses."""
    gras, rand_ = Frame('Continuous park'), Frame('Worn stone')
    for a,b,t0,t1 in ((-26.,-17.4,2.2,4.4),(8.2,11.,2.2,5.6),(11.6,20.2,2.2,3.9),(21.,27.,2.2,5.),(-13.,-8.6,4.,5.)):
        loop = [(a,t0),(b,t0),(b,t1),(a,t1)]
        gras.face([(*kade(*q),.045) for q in loop],'Gras')
        for p,q in zip(loop,loop[1:]+loop[:1]):
            rand_.face([(*kade(*p),0.),(*kade(*q),0.),(*kade(*q),.05),(*kade(*p),.05)],'Beton')
        for i in range(round((b-a)*1.1)):
            s, t = rng.uniform(a+.3,b-.3), rng.uniform(t0+.3,t1-.3)
            f = Frame('Clipped hedges • plantsoen',*kade(s,t),.04,raster)
            h = rng.uniform(.14,.24)
            f.box(0.,0.,.5*h,rng.uniform(.4,.9),.2,h,'Linde %d'%rng.choice((2,3)))
            for k in range(5):
                f.lump(rng.uniform(-.4,.4),-.22,.05,.05,.05,.05,rng.choice(('Roze','Wit','Geel','Rood')),n=5,bands=2)
        for i in range(round((b-a)*.42)):
            boom('Plantsoen',*kade(rng.uniform(a+.4,b-.4),rng.uniform(t0+.5,t1-.3)),.03,rng.uniform(1.1,1.5),.44,rng.choice(('Linde','Populier','Wilg')),rng,7)
    f = Frame('Road bed')
    f.face([(*kade(s,t),.006) for s,t in ((-34.,5.2),(-17.2,5.2),(-17.2,6.1),(-34.,6.1))],'Asfalt')
    f.face([(*kade(s,t),.006) for s,t in ((20.6,5.6),(36.,5.6),(36.,6.5),(20.6,6.5))],'Asfalt')
    for i in range(12):
        s = -25.+1.*i if i < 7 else 21.2+1.1*(i-7)
        auto(stad('Auto\'s',s,5.42 if i < 7 else 5.82,.01,180.*(i%2)),.62,rng.choice(('Wit','Staal','Rood','Marine','Blauw','Zwart')))


def auto(f, l, lak):
    """A small car, its nose towards +x."""
    f.box(0.,0.,.155*l,l,.42*l,.13*l,lak)
    low, up_ = ([(a*l,-b*l),(c*l,-b*l),(c*l,b*l),(a*l,b*l)] for a,c,b in ((-.4,.26,.2),(-.28,.1,.165)))
    for i in range(4):
        f.face([(*low[i],.22*l),(*low[(i+1)%4],.22*l),(*up_[(i+1)%4],.36*l),(*up_[i],.36*l)],'Glas')
    f.box(-.09*l,0.,.368*l,.4*l,.35*l,.025*l,lak)
    for u in (-.3,.3):
        for s in (-1,1):
            f.tube((u*l,s*.17*l,.085*l),(u*l,s*.216*l,.085*l),.085*l,'Rubber',n=7)


def vlag(f, h, l, banen):
    f.tube((0.,0.,0.),(0.,0.,h),.012+.005*h,'Wit',.008,n=5)
    tricolour('Vlaggen',*lokaal(f.p(0.,0.,.985*h)),l,banen,radians(waait))


class Polderstad(bd.City):
    """A town on the grid of the polder: terraces in strict rows, and blocks with a straight canal between lines of trees."""
    grachten = []

    def tree(self, x, d, r, z=None):
        if not any(all((q[0]-p[0])*(d-p[1]) > (q[1]-p[1])*(x-p[0]) for p,q in zip(g,g[1:]+g[:1])) for g in self.grachten):
            super().tree(x,d,r,z)

    def _villas(self, quad, m, look):
        rng = self.rng
        style = dict(bays=(8,10,12),roof=rng.choice(('gable','gable','flat')),rise=.5)
        def at(s, t):
            return tuple((quad[0][k]*(1.-s)+quad[1][k]*s)*(1.-t)+(quad[3][k]*(1.-s)+quad[2][k]*s)*t for k in (0,1))
        for t in (.02,.37,.72):
            self._row(at(0.,t),at(1.,t),2,(2,2,3),m,style)
            for i in range(round(5*self.leafy)):
                x, d = at((i+.5)/5.,t+.25)
                self.tree(x,d,m.storey*rng.uniform(.5,.95))

    def _park(self, quad, m, look):
        def at(s, t):
            return tuple((quad[0][k]*(1.-s)+quad[1][k]*s)*(1.-t)+(quad[3][k]*(1.-s)+quad[2][k]*s)*t for k in (0,1))
        rows = [[(*(q := at(s,-.1+1.2*j/4.)),self.ground(*q)+.03*self.size(q[1])) for s in (.3,.72)] for j in range(5)]
        self.grachten.append([*rows[0],*rows[-1][::-1]])
        for (a,b),(p,q) in zip(rows,rows[1:]):
            self.batch(a[1],'river').face([a,b,q,p],bd._wet(self.haze,self.sky,'3a6880'))
        for s in (.08,.2,.82,.95):
            for i in range(6):
                self.tree(*at(s,(i+.5)/6.),m.storey*self.rng.uniform(.8,1.1))


def bestemming(x, d):
    """What a block becomes, by its place on the grid of the polder: the centre, terraces, canals and belts of wood."""
    a, b = stadskern.plan(x,d)
    a, b = floor((a*cr+b*sr)/stadskern.cell[0]), floor((b*cr-a*sr)/stadskern.cell[1])
    if a%5 == 2:
        return 'park'
    if d < 34.:
        return 'quarter' if d < 24. or a%3 else 'copse'
    return 'copse' if b%6 == 1 or (a*7+b*3)%19 == 0 else 'estate' if (a+2*b)%7 == 0 else 'villas'


def station(rng):
    """Almere Centrum: yellow trains on the viaduct below a glass roof on red trusses."""
    t = 30.
    f = stad('Spoorviaduct',0.,t)
    x, d = kade(0.,t)
    z = max(stadskern.ground(*kade(s,t)) for s in (-30.,-15.,0.,15.,30.))+.26
    f.box(0.,0.,z-.06,84.,1.3,.14,'Beton')
    for i in range(56):
        f.box(-40.+1.46*i,0.,z-.5,.16,1.,.8,'Beton')
    for i in range(28):
        f.tube((-40.+3.*i,.62,z),(-40.+3.*i,.62,z+.6),.016,'Staal donker',n=4)
        f.tube((-40.+3.*i,.62,z+.56),(-40.+3.*i,-.5,z+.56),.011,'Staal donker',n=4)
    for s,y,n in ((-14.,-.34,4),(6.4,.34,4),(21.,-.34,4)):
        for i in range(n):
            g = f.child(s+1.42*i,y,z+.02)
            g.box(0.,0.,.17,1.38,.3,.28,'Geel')
            g.box(0.,0.,.2,1.385,.31,.1,'Raam 5')
            g.box(0.,0.,.32,1.3,.24,.03,'Staal')
            for q in (-.46,.46):
                g.box(q,0.,.17,.12,.315,.25,'Marine')
    g = stad('Station',-2.2,t,z)
    for i in range(8):
        a = -3.6+1.03*i
        for y in (-.95,.95):
            g.tube((a,y,-.5),(a,y,.8),.035,'Rood',n=5)
        g.line([(a,-1.15,.78),(a,-.6,.98),(a,0.,1.05),(a,.6,.98),(a,1.15,.78)],.03,'Rood',n=5)
    for i in range(14):
        for (y0,z0),(y1,z1) in zip(((-1.2,.8),(-.6,1.),(0.,1.08),(.6,1.)),((-.6,1.),(0.,1.08),(.6,1.),(1.2,.8))):
            a = -3.7+.53*i
            g.face([(a,y0,z0),(a+.5,y0,z0),(a+.5,y1,z1),(a,y1,z1)],'Glaswand %d'%rng.choice((0,1,2)))
    g.light('Station',(-1.4,0.,.7),12.,.2,'ffe6bd')
    g.light('Station',(1.8,0.,.7),12.,.2,'ffe6bd')
    stadskern.reserve(x,d,90.,1.9,radians(raster))


# --- The horizon -------------------------------------------------------------------------------

def windmolen(f, h, hoek):
    """A wind turbine, h to the tip of its upper blade, with the rotor towards the south-west."""
    hub, r = .64*h, .36*h
    f.tube((0.,0.,0.),(0.,0.,hub),.021*h,'Molen',.012*h,n=8)
    f.box(0.,.02*h,hub+.006*h,.034*h,.09*h,.034*h,'Molen')
    f.lump(0.,-.035*h,hub,.019*h,.02*h,.019*h,'Molen',n=7,bands=3)
    for k in range(3):
        a = hoek+2.*pi*k/3.
        c, s = cos(a), sin(a)
        blad = [(.03,-.009),(.17,-.021),(1.,-.004),(1.,.003),(.2,.012),(.03,.009)]
        for y,way in ((-.045,1),(-.036,-1)):
            f.face([(r*t*c-h*u*s,y*h,hub+r*t*s+h*u*c) for t,u in blad][::way],'Molen')
    f.box(0.,.045*h,hub+.034*h,.016*h,.016*h,.02*h,'Rood licht')


def horizon(rng):
    """Strips of tulips and grain, the dyke with its turbines and the Markermeer."""
    y0, rand_ = kim-.0023, stadsrand+.011  # the vanishing line of the polder, and its near edge behind the last houses
    def aan(u, top):
        d = 112.+40.*(rand_-top)/(rand_-kim)
        x, z = lens.at(u,top,d)
        return x, d, z
    land = Frame('Valley • Polder')
    fog = (110.,.06,152.,.2)
    tones = [bd._matter(t,fog,shade=.86,grain=2.4).name for t in ('d0302f','6c9340','efb92c','7d9f48','dd5f8c','c9a94a','f2e6d4','5f8a3e','8a4aa3','d6b752','ea7a2a','759a44','947c52')]
    flee = -34.                         # where the strips would meet. They run at right angles to the dyke
    edges = [-60.+1.55*i for i in range(66)]
    for i,(a,b) in enumerate(zip(edges,edges[1:])):
        def dichtbij(q):
            """Where the edge of a strip leaves the picture, below or on the right."""
            k = min((rand_-y0)/(dijk(q)-y0),74./(q-flee) if q > flee else 9.)
            return flee+(q-flee)*k, y0+(dijk(q)-y0)*k
        if a > -30. and dijk(b)-y0 > .0012:
            land.face([aan(*q) for q in (dichtbij(a),dichtbij(b),(b,dijk(b)),(a,dijk(a)))],tones[(i*5+i//3)%len(tones)])
    onder = Frame('Valley • Polderland')
    dyke = Frame('Valley • Oostvaardersdijk')
    gras, talud, kruin = (bd._matter(t,fog,shade=.84,grain=1.6).name for t in ('86a257','5f7f45','a9a99c'))
    for i in range(68):
        u, v = -34.+i, -33.+i
        onder.face([(p[0],p[1],p[2]-.02) for p in (aan(u,rand_+.07),aan(v,rand_+.07),aan(v,rand_),aan(u,rand_))],gras)
        for lo,hi,mat in ((.0014,-.0002,talud),(-.0002,-.0006,kruin)):
            dyke.face([(p[0],p[1]-1.,p[2]) for p in (aan(u,dijk(u)+lo),aan(v,dijk(v)+lo),aan(v,dijk(v)+hi),aan(u,dijk(u)+hi))],mat)
    # Woods and farms between the strips, and the lake of the Noorderplassen in the west.
    bos = Frame('Valley • Polderbos')
    groen = [bd._matter(t,fog,shade=.6,grain=5.).name for t in ('4f6f44','5f7f4c','456340')]
    for i in range(520):
        q = rng.uniform(-30.,24.)
        k = rng.random()**1.6
        top = dijk(q)+.0012+(stadsrand+.002-dijk(q))*k
        u = q+rng.uniform(-3.,3.)
        if sin(.9*q+3.*k)+.6*sin(2.3*q-5.*k) > .35 and top < stadsrand+.003:
            x, d, z = aan(u,top)
            r = rng.uniform(.1,.2)*(1.+.8*k)
            bos.lump(x,d-1.2,z+.5*r,1.5*r,r,.9*r,rng.choice(groen),rng,n=6,bands=3)
    plas = Frame('Valley • Noorderplassen')
    nat = bd._wet(fog,.2,'5b86a0').name
    loop = [(-30.,.0052),(-24.,.0066),(-17.,.0072),(-10.,.0066),(-4.6,.005),(-3.4,.0036),(-6.,.0026),(-12.,.0022),(-20.,.002),(-30.,.002)]
    plas.face([(p[0],p[1]-.9,p[2]) for p in (aan(u,dijk(u)+o) for u,o in loop)],nat)
    zee = bd.water('Markermeer',near=154.,far=236.,level=lens.at(0.,rand_,154.)[1],top=kim,deep='3f6f8a',haze=(.06,.34),glitter=2.4)
    for u,o,l in ((-15.5,.014,1.3),(-11.4,.009,.9),(-8.6,.0135,1.2),(-1.2,.0075,.9),(1.4,.0105,1.1),(4.4,.005,.7),(6.,.0085,1.),(8.6,.0045,.7),(11.4,.0062,.8),(-18.6,.0095,1.)):
        zee.put(bd.ship(l,'sail'),*zee.spot(u,kim+o),rng.choice((.4,2.7,.2,3.)),haze=.06)
    oever_ = Frame('Valley • Waterland')
    tone = bd._matter('5f7f86',(230.,.4,240.,.5)).name
    last = None
    for i in range(150):
        u = -32.+.25*i
        q = max(0.,.0017*(.5+.5*rng.random())*min(1.,(5.5-u)/6.))
        now = lens.at(u,kim+.0004,235.), lens.at(u,kim-q,235.)
        if last and u < 5.5:
            oever_.face([(last[0][0],235.,last[0][1]),(now[0][0],235.,now[0][1]),(now[1][0],235.,now[1][1]),(last[1][0],235.,last[1][1])],tone)
        last = now
    x, z = lens.at(-9.7,kim+.0002,228.)
    bd.put(bd.lighthouse(1.15,bands=None),'Paard van Marken',x,228.,z,haze=.12,paint=True)
    # Two rows of turbines along the dyke, evenly spaced on the ground and therefore closing up in the frame.
    surface('Molen','f6f4ee',.5)
    for row,(start,step,lift) in enumerate(((34.4,6.4,.0002),(37.4,8.2,.0046))):
        for i in range(13):
            y = start+step*i
            u = (dijk(0.)-y0-1./y)/.0005
            if -24. < u < 24.:
                x, z = lens.at(u,dijk(u)+lift*52./y,108.)
                windmolen(Frame('Windpark • %d'%(row*3+int(u > -7.)+int(u > 9.)),x,108.+.2*row,z,-24.),154./y/lens.scale(108.),rng.uniform(0.,2.))


# -------------------------------------------------------------------------------------------------

rng = Random(1976)
group('09  •  Weerwater')
stadskern = Polderstad('Almere',36,near=10.,far=104.,top=stadsrand,level=-.03,turn=radians(raster),shrink=.36,cell=(8.4,6.2),storey=.36,pitch=.3,street=.4,warp=.02,haze=(.0,.3),start=7.)
citadel_plek, bieb_plek = (-.9,17.6), (7.7,14.2)
oevers()
meer()
vloot(rng)
meeuwen(rng)
group('10  •  Kunstlinie')
kunstlinie(rng)
group('11  •  Waterfront')
silverline(rng)
golf(rng)
side_by_side(rng)
golfsteiger(rng)
ziekenhuis(rng)
f = Frame('Quay coping')
for a,b,mat,z in ((0.,.22,'Beton',0.),(.22,1.9,'Tegels',0.),(1.9,9.,'Klinkers',-.005)):
    f.face([(*kade(s,t),z) for s,t in ((-34.,a),(36.,a),(36.,b),(-34.,b))],mat)
f.face([(*kade(s,0.),z) for s,z in ((-34.,-1.2),(36.,-1.2),(36.,0.),(-34.,0.))],'Beton')
stadsstrand(rng)
kadeleven(rng)
plantsoen(rng)
group('12  •  Zuidoever')
rietkragen(rng)
zeilschool(rng)
weerwaterbrug(rng)
strand(Random(7))
strandtent(rng)
picknick(rng)
oeverpad(rng)
park(rng)
group('13  •  Filmwijk en Groene Kathedraal')
kathedraal(rng)
filmwijk(rng)
group('14  •  Centrum')
citadel(rng)
alsop(rng)
bibliotheek(rng)
wtc(rng)
la_defense(rng)
station(rng)
for s,t,w,l in ((-15.2,2.9,3.6,3.2),(-10.6,2.3,5.4,2.8),(-5.5,3.1,4.4,3.8),(1.7,-4.6,11.,11.2),(15.6,6.4,9.6,5.)):
    stadskern.reserve(*kade(s,t),w,l,radians(raster))
for x,d,w,l in ((*citadel_plek,9.,9.6),(-10.8,14.8,6.6,3.4),(*bieb_plek,4.2,3.4)):
    stadskern.reserve(x,d,w,l,radians(raster))
stadskern.fill(bestemming,walls=('ece6da','d9c7a6','a9614a','c8c4bc','8a5a48','e9ddc8'),roofs=('b0623f','7a7678','a5563f','8d8a88','c07a50'),roof='flat',floors=(2,3,3,4),
               where=lambda x,d: langs(x,d)[1] > 5.,lamps=5,lit=.32,leafy=1.,slabs=(4,5,6),trees=('44623f','547347','6b8650','3a5540'),lawn='7f9a55')
stadskern.stats()
group('15  •  Markermeer')
horizon(rng)
finish()

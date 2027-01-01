"""Santander. The royal summer palace on the Magdalena peninsula, from above the open sea towards the south-west (bearing about 234 degrees).

North lies to the right and towards the viewer. The palace shows its north front, with the carriage porch, in the evening sun and
its east end in the shade; the two octagonal towers stand on the south side behind the ridge. The island of Mouro lies nearest, behind
the headland follow the mouth of the bay with the sands of El Puntal, the quays of the city and, on the right, El Sardinero.
Drawn nearer the middle than they are: Peña Cabarga by some 30 degrees, El Sardinero with the casino and the Camello by 14, El Puntal by 7.
The palace is turned 12 degrees so that its north front shows. The fronts of the Paseo de Pereda look south, away from here: the glazed
houses of Puertochico, which look east, stand for them, and the Palacio de Festivales is turned to show its glass.
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from country_homes import Frame, finish, haze
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, target = 13.5, .6
angle = radians(pitch)
aim_camera(xyz(0., -focus*cos(angle), target+focus*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera

lens = bd.Lens()
nivel, offing, skyline = -3.9, 96., .396
mar = lens.recede(9.,nivel,offing,skyline)          # behind the headland the bay climbs the frame to the foot of the hills
norte = 54.                                         # turns a frame so that its façade looks due north
palacio_at, giro = (-1.5,1.6), 42.                  # the middle of the palace, and the turn of its north front
cg, sg = cos(radians(giro)), sin(radians(giro))
faro_at, cerda_at = (-3.5,-26.3), (-8.4,-5.1)       # the lights of Mouro and La Cerda


# --- Materials -------------------------------------------------------------------------------

def courses(name, warm, cool, joint, height, ways, long=2.3, offset=.5, blend=.6, rough=.82, gap=.045, mottle=(2.3,2.6,3.4)):
    """Coursed stone or slates. The rows run along the horizontal direction ways."""
    mat = surface(name,warm,rough,texture=(cool,mottle,.012))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    where = add('ShaderNodeNewGeometry').outputs['Position']
    along = add('ShaderNodeVectorMath')
    along.operation = 'DOT_PRODUCT'
    along.inputs[1].default_value = ways
    link(where,along.inputs[0])
    split, uv = add('ShaderNodeSeparateXYZ'), add('ShaderNodeCombineXYZ')
    link(where,split.inputs[0])
    link(along.outputs['Value'],uv.inputs[0])
    link(split.outputs[2],uv.inputs[1])
    bond = add('ShaderNodeTexBrick')
    bond.offset = offset
    link(uv.outputs[0],bond.inputs[0])
    for slot,value in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(joint)),('Scale',1.),
                       ('Brick Width',long*height),('Row Height',height),('Mortar Size',gap*height),('Mortar Smooth',.7)):
        bond.inputs[slot].default_value = value
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = blend
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])


_ejes = Frame('Ejes',0.,0.,0.,giro)
escuadra = _ejes.x+_ejes.d           # follows both pairs of walls of the palace
courses('Mampostería','bfa27a','957850','7b6446',.085,escuadra,1.7,.42,.62,gap=.07)
courses('Sillería','ecdcba','d6c298','b9a27a',.13,escuadra,2.,.5,.4)
courses('Pizarra','66758c','4c5a70','333d4f',.07,escuadra,1.4,.5,.72,.5,.08)
courses('Muelle','cdbf9f','ab9b78','83745a',.2,xyz(.5,1.,0.))
courses('Muralla','c8ab78','a3824f','7d6340',.11,xyz(1.,.35,0.),1.8,.4)
for name,tone,shade in (
        ('Sillar','eedfbf','cdb88f'), ('Sillar claro','f8edd5','e0cda6'), ('Cal','f9f5ea','ded7c8'), ('Marfil','f3e6cb','d6c096'), ('Ocre','e4b56b','bb873f'),
        ('Caliza','c4a474','8f744b'), ('Caliza clara','dfc698','b29562'), ('Caliza gris','b9ad97','857963'), ('Caliza mojada','625a4d','38332b'),
        ('Losa','dccba8','b9a47e'), ('Grava','e8d5ac','c9b080'), ('Asfalto','a19a90','827b75'), ('Tierra','cda873','a47d49'), ('Arena clara','f0d9a8','d5b67c'),
        ('Césped','86b04f','5e8a3a'), ('Seto','4d7a3a','345a2b'), ('Madera','a06c42','67452b'), ('Roble','744a2c','482c1c'), ('Corteza','7a5b42','4b3828'),
        ('Teja','c86a42','9b4d30'), ('Barro','c06f4a','955031'), ('Plomo','8e97a2','69727e'), ('Cobre verde','9fc9b0','719f8a'), ('Hormigón','cfcabd','a39e91')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for name,tone in (
        ('Blanco','fbf8f0'), ('Rojo','cc3029'), ('Azul','246bb0'), ('Celeste','6db4da'), ('Azul marino','21385d'), ('Verde','2b8056'), ('Amarillo','f6c53c'), ('Naranja','ee7a2b'),
        ('Rosa','de6d8f'), ('Violeta','8f7cc0'), ('Turquesa','3bb6af'), ('Gris','b9b8b3'), ('Piel','dba078'), ('Piel morena','ae7450'), ('Piel clara','edbb98'), ('Pelo','3a2a22'), ('Pelo claro','a8804e'),
        ('Goma','2b2b2f'), ('Quilla','8c3c2f'), ('Sombra','40362d'), ('Red','3a7f8c'), ('Foca','4b4a4d'), ('Granate','7c2830')):
    surface(name,tone,.6)
surface('Nácar','eef0f4',.24,.25,('d3dbe8',(9.,9.,9.),.004))
surface('Piscina','4fb9c4',.08,.2)
surface('Hierro','2e3335',.42,.4)
surface('Acero','c8cdce',.28,.6)
surface('Cristal oscuro','2b3a48',.16,.35)
surface('Cristal del teatro','3d5563',.14,.4)
surface('Vela','fbf6ea',.7)
surface('Farol','ffd693',.32,glow=6.)
surface('Luz de popa','ffe7b2',.32,glow=7.)
surface('Luz roja','ff3a2c',.32,glow=6.)
surface('Luz verde','36e79a',.32,glow=5.)

vidrios = []
for i,(base,shade,tint,gain) in enumerate((
        ('5b7a90','35485c','986549',.02), ('697a86','37404f','c78747',.05), ('4e657a','2d3445','ffc065',.6),
        ('454b54','20232b','ff9f45',1.3), ('4c4544','272228','f08f38',1.15), ('49505c','252833','ffae58',1.5))):
    vidrios.append('Vidrio %d'%i)
    bs = surface(vidrios[-1],base,.2,.1,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.45,'day':.02,'evening':.34,'dusk':.8,'night':.85}[phase]*gain,frame)
bs = surface('Vidriera','8fa8b5',.16,.3,('6f8a9a',(4.,4.,4.),.001)).node_tree.nodes['Principled BSDF']
bs.inputs['Emission Color'].default_value = color('ffd9a0')
for frame,phase in moments:
    key(bs.inputs['Emission Strength'],'default_value',dict(dawn=.12,day=.02,evening=.1,dusk=.42,night=.5)[phase],frame)
bs = surface('Lente del faro','f4e6c4',.18,.1,('c9b98f',(5.,5.,3.),.001)).node_tree.nodes['Principled BSDF']
bs.inputs['Emission Color'].default_value = color('ffe0a0')
for frame,phase in moments:
    key(bs.inputs['Emission Strength'],'default_value',dict(dawn=3.,day=.2,evening=2.6,dusk=7.,night=9.)[phase],frame)

for family,tones in (
        ('Pino',('1f3a2a','2b4d32','3a6239','4e7841','668e49','84a653','a3bc64')),
        ('Tamarindo',('4c6a48','5f7f52','76965f','8fab6c','a8bd7c','c1cc90','d8c9a4')),
        ('Mata',('38502c','4a6833','60803b','789845','91ab50','abba5c','c3c06c')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78')),
        ('Plátano',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))
for i,tone in enumerate(('6f8fd6','8f7ccb','e58fb4','f3e9ef','d9588c')):
    foliage('Flor %d'%i,tone,(tone,(9.,9.,9.),.02))


def brillo(f, name, at, watts, radius, tone, toward=None, **share):
    """A lamp that follows its own hours, given as share of its power by phase."""
    ob = lamp(name,f.p(*at),watts,radius,tone,f.p(*toward) if toward else None)
    for frame,phase in moments:
        key(ob.data,'energy',watts*(dict(dawn=.3,day=0.,evening=.2,dusk=.8,night=1.)|share)[phase],frame)


def vidrio(rng, warm=False):
    return vidrios[rng.choice((2,3,3,4,4,5) if warm else (0,0,1,1,2,2,3,3,4,5))]


# --- Plan geometry ---------------------------------------------------------------------------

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
    fine.append(tuple(points[-1][:2]))
    out, walked = [], 0.
    for p,q in zip(fine,fine[1:]):
        n = hypot(q[0]-p[0],q[1]-p[1])
        while walked <= n and n > 1e-9:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def world(f, x, d):
    """Camera-local position of a point in a frame."""
    p = f.p(x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


def panel(f, x, d, z, w, h, mat):
    f.face([(x+i*w*.5,d,z+j*h*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def prism(f, loop, z0, z1, mat, top=None):
    """Upright walls over a counterclockwise outline, with a lid."""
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


def spaced(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    out = []
    for a,b,step in pieces:
        out += list(np.linspace(a,b,max(1,round((b-a)/step)),endpoint=False))
    return np.array(out+[pieces[-1][1]])


# --- The coast and the lie of the land -------------------------------------------------------

# The shore with the water on the right hand: from the port along the quays and the beaches of the bay, round the headland and past the Camello to El Sardinero.
costa = [(-6.,96.),(-4.,92.),(-.5,88.5),(3.,85.5),(6.4,82.),(8.1,78.),(9.3,73.5),(9.7,69.5),(9.7,65.5),(9.4,61.5),(8.9,58.),(8.3,55.),(7.7,52.6),(7.1,50.9),(7.2,49.6),(8.6,47.7),(10.,45.8),(10.8,44.3),(10.4,42.9),(9.,42.),(7.5,41.2),
         (7.1,39.),(6.7,36.),(6.2,33.),(5.6,30.),(4.6,27.),(3.1,24.2),(1.5,21.2),(-.1,18.4),(-2.1,15.6),(-3.9,13.4),(-5.7,11.4),(-7.2,8.8),(-8.5,6.),(-9.6,3.),(-10.4,.2),(-10.8,-2.6),(-10.4,-5.),(-9.2,-6.9),(-7.4,-8.),
         (-5.7,-9.3),(-4.5,-8.7),(-3.1,-9.8),(-1.2,-10.1),(.6,-9.2),(2.2,-8.2),(3.8,-8.8),(5.5,-8.6),(7.1,-7.2),(8.7,-5.7),(9.3,-4.),(8.7,-2.5),(8.9,-1.),(9.9,0.),(10.3,1.9),(9.9,4.),(9.2,6.2),(8.5,8.4),(7.8,10.6),(7.7,12.4),
         (8.6,13.7),(10.1,13.9),(10.9,13.6),(11.3,14.6),(11.5,16.),(12.2,17.8),(13.8,19.7),(16.,21.1),(18.4,21.7),(19.9,21.3),(21.2,22.7),(22.,25.),(24.2,27.4),(27.2,28.8),(31.,29.2),(36.,30.),(60.,32.)]
puntal = [(-46.,13.),(-34.,17.5),(-27.,20.5),(-21.5,23.),(-17.,25.4),(-13.4,27.4),(-10.6,29.),(-9.,30.4),(-9.,32.2),(-10.6,33.4),(-14.,34.),(-18.,34.6),(-22.,36.8),(-27.,40.),(-46.,46.)]
mouro = [(-3.7+3.5*cos(t)*(1.+.13*cos(2.*t+.6)+.07*sin(5.*t)),-26.5+2.1*sin(t)*(1.+.16*sin(3.*t)+.08*cos(5.*t))) for t in np.linspace(0.,2*pi,25).tolist()]
escollos = ((1.2,-27.8,.85,.55,.5),(-8.5,-25.4,.8,.5,.55),(-.9,-30.1,.6,.36,.28),(-7.6,-29.3,.55,.36,.3),(-7.2,-11.6,.75,.5,.5),(2.7,-11.1,.85,.5,.55),(4.,-10.5,.45,.3,.3),(9.8,-7.6,.8,.5,.55),(-12.2,-4.6,.6,.45,.4),(11.7,2.8,.5,.4,.3),(10.4,10.7,1.1,.5,.16))    # reefs as (x, d, half axes, height)
piscinas = ((7.75,-2.9,.95,.62,20.,-3.,False),(6.1,-4.9,.7,.5,-10.,-2.05,True))      # pools as (x, d, half axes, turn, level, whether for penguins)
arenales = ((-3.,14.6,2.1),(.7,19.8,2.7),(4.3,26.8,3.8),(9.,13.9,1.7),(11.8,16.9,1.4),(13.4,19.4,2.2),(16.,21.1,2.4),(18.2,21.7,.9),(22.2,25.,1.9),(25.,27.8,2.5),(29.,29.1,3.),(34.,29.7,3.))      # beaches as (x, d, radius)


def arenal(x, d):
    """Share of sand along the shore, 0 on the rocks."""
    return np.clip(2.6*np.max([1.2-((x-a)**2+(d-b)**2)/r/r for a,b,r in arenales],axis=0),0.,1.)


def orilla(points, rough, seed, tail=()):
    """The closed outline of a piece of land. Rocks break up the line, sand and quays keep it smooth."""
    x, d, h = np.array(curve(points,.25)).T
    s = .25*np.arange(x.size)
    out = rough(x,d)*(.62*bd._fractal(.38*s,0.*s+.5,seed,4,.62)-.03)
    return np.concatenate((np.stack((x+out*np.sin(h),d-out*np.cos(h)),1),np.array(tail).reshape(-1,2)))


lindes = (orilla(costa,lambda x,d: (1.-arenal(x,d))*np.interp(d,(20.,34.),(1.,0.))*np.interp(d,(-9.,6.),(1.,.7)),11,[(60.,130.),(-6.,130.)]),
          orilla(puntal,lambda x,d: 0.*x+.8,5), orilla(mouro,lambda x,d: 0.*x+.9,23)[:-1],
          *(orilla([(x+a*cos(t),d+b*sin(t)) for t in np.linspace(0.,2*pi,13).tolist()],lambda x,d: 0.*x+.45,40+k)[:-1] for k,(x,d,a,b,_) in enumerate(escollos)))
_arena = np.convolve(np.pad(arenal(*lindes[0].T),3,mode='edge'),np.ones(7)/7.,mode='valid')
centros = np.array([(0.,0.),(0.,0.),(-3.7,-26.5),*(e[:2] for e in escollos)])
cimas = np.array([0.,0.,0.,*(e[4] for e in escollos)])


def offshore(X, D):
    """How far points lie out at sea, negative on land, how far along the shore, and which shore it is."""
    x, d = np.ravel(X), np.ravel(D)
    off, run, which = np.full(x.size,1e9), np.zeros(x.size), np.zeros(x.size,int)
    for n,line in enumerate(lindes):
        px, pd = line.T
        qx, qd = np.roll(px,-1), np.roll(pd,-1)
        level = np.where(np.abs(qd-pd) < 1e-9,1e-9,qd-pd)
        for k in range(0,x.size,5000):
            a, b = x[k:k+5000,None], d[k:k+5000,None]
            i = np.argmin((a-px)**2+(b-pd)**2,axis=1)
            near = np.full(len(a),1e9)
            for j in (i-1,i):
                u, v = qx[j]-px[j], qd[j]-pd[j]
                t = np.clip(((a[:,0]-px[j])*u+(b[:,0]-pd[j])*v)/np.maximum(1e-9,u*u+v*v),0.,1.)
                near = np.minimum(near,np.hypot(a[:,0]-px[j]-t*u,b[:,0]-pd[j]-t*v))
            inside = np.count_nonzero(((pd > b) != (qd > b)) & (a < px+(qx-px)*(b-pd)/level),axis=1)%2
            near = np.where(inside,-near,near)
            best = near < off[k:k+5000]
            for old,new in ((off,near),(run,.25*i),(which,n)):
                old[k:k+5000] = np.where(best,new,old[k:k+5000])
    return tuple(v.reshape(np.shape(X)) for v in (off,run,which))


def blando(run, which):
    """Share of sand on the nearest stretch of the shore. El Puntal is nothing else."""
    return np.where(which == 1,1.,np.where(which > 1,0.,_arena[np.clip(np.round(4.*run).astype(int),0,len(_arena)-1)]))


def playa(X, D):
    """How wide the sands are."""
    return np.where((X > 11.)&(D < 33.),2.75,np.where(X > 8.,1.9,1.5))


_ds = np.arange(-90.,150.,.5)
_mar = np.array([mar(d) for d in _ds])


def swell_line(D):
    return np.interp(D,_ds,_mar)


def en_palacio(X, D):
    """Plan position in the axes of the palace: along its length towards the west, and away from its north front."""
    a, b = X-palacio_at[0], D-palacio_at[1]
    return a*cg+b*sg, b*cg-a*sg


def meseta(X, D):
    """The lawns of the headland: level round the palace and its forecourt, falling away to the cliffs, the pools and the neck."""
    u, v = en_palacio(X,D)
    r = np.minimum(np.hypot(np.maximum(np.abs(u)-7.2,0.),np.maximum(np.maximum(v-3.1,-2.7-v),0.)),
                   np.maximum(0.,np.hypot((u+1.4)/3.3,(v+4.7)/3.)-1.)*3.)
    right, back = ease((X-4.2)/4.)*ease((8.-D)/5.), ease((D-5.)/6.)
    roll = .14*bd._fractal(.3*X,.3*D,6,3)*ease(r/2.)
    return -(1.45+1.35*right+.95*back)*ease(r/(3.4+1.5*right+2.4*back))-.9*ease((-6.9-u)/2.6)-.05*r+roll


def peninsula(X, D):
    """1 on the headland, 0 in the town."""
    return ease((14.8-D+.35*(X-3.))/3.5)


def beds(Z, dip, face, step=.3):
    """Cut a slope into the ledges of its limestone beds where face asks for it."""
    t = (Z+dip)/step
    f = t-np.floor(t)
    return Z+face*(step*(np.floor(t)+ease((f-.32)/.36))-dip-Z)


def relieve(X, D, off, run, which):
    """Height of the ground: cliffs in thick beds round the headland, dunes on El Puntal and the town on its ridge."""
    sea, inland = swell_line(D), -off
    rough = bd._fractal(.55*X,.55*D,5,4)
    soft = blando(run,which)
    cape = peninsula(X,D)
    # The headland, and lower cliffs between the beaches.
    town = np.interp(D,(14.,22.,34.,50.,64.,80.,96.),(.9,1.8,2.4,2.2,1.8,.9,.3))*ease((inland-1.1)/6.5)
    town = town*np.where((D > 32.)&(D < 54.),1.-.8*ease((11.6-X)/2.6)*ease((D-33.)/3.)*ease((54.-D)/4.),1.)          # low ground round the little harbour
    town = np.interp(D,(30.,35.),(.75,.42))+town+.75*np.exp(-((X-11.7)**2+(D-66.8)**2)/4.)
    top = (meseta(X,D)-sea)*cape+town*(1.-cape)
    # Steep buttresses and gullies where the turf comes down between them.
    wide = np.interp(top,(.7,2.2),(.6,1.))*(1.12+.75*bd._noise(.42*X+3.,.42*D,61))
    cliff = top*np.interp((inland+.34*rough)/wide,(0.,.12,.4,.54,.9,1.02,1.45,1.7),(0.,.24,.34,.58,.67,.87,.95,1.))
    cliff = beds(cliff,.06*X+.05*D,ease((1.7*wide-inland)/.4)*(D < 34.))
    quay = ease((D-33.4)/1.2)*(X < 16.)
    high = cliff+(np.maximum(.42,top)-cliff)*quay
    strand = playa(X,D)
    sand = .03+.12*np.minimum(inland,strand)
    sand = sand+(high-sand)*ease((inland-strand)/np.where(strand > 2.,.25,.8))
    high = high+(sand-high)*soft
    for x,d,a,_,_,level,_ in piscinas:          # terraces cut into the slope
        high = high+(np.minimum(high,level-sea)-high)*ease((1.16*a+.45-np.hypot(X-x,D-d))/.35)
    # El Puntal: a bar of sand with dunes along its back.
    dunes = .03+.11*np.minimum(inland,1.5)+.34*ease((inland-1.)/1.4)*np.clip(.55+1.3*bd._fractal(.42*X,.42*D,8,3),0.,1.3)
    # Mouro: tilted beds, broken into steps and clefts, level only under the light. The reefs are the last of such islands.
    crown = 1.32+.2*(D+26.5)-.12*(X+3.7)+.6*bd._fractal(.62*X,.62*D,9,3)
    crown = crown+(1.56-crown)*np.exp(-(((X-faro_at[0])/1.25)**2+((D-faro_at[1])/1.05)**2)**2)
    isla = np.maximum(.35,crown)*np.interp(inland+.3*rough,(0.,.08,.28,.4,.68,.8,1.1),(0.,.3,.4,.66,.74,.94,1.))
    isla = beds(isla,.12*X-.16*D,ease((1.25-inland)/.3),.25)
    reef = cimas[which]*np.interp(inland+.16*rough,(-.05,.05,.18,.3),(0.,.5,.62,1.))
    high = np.where(which == 1,dunes,np.where(which == 2,isla,np.where(which > 2,reef,high)))
    floor = -.3-.4*np.maximum(0.,off)*(1.-.7*np.where(which == 1,1.,soft))
    return sea+np.where(off > 0.,floor,high)


paso, oeste, sur = .25, -38., -32.
_x, _d = np.meshgrid(np.arange(oeste,40.,paso),np.arange(sur,106.,paso),indexing='ij')
_off, _tramo, _cual = offshore(_x,_d)
altura, afuera, blandura = relieve(_x,_d,_off,_tramo,_cual).tolist(), _off.tolist(), blando(_tramo,_cual).tolist()


def raster(field, x, d):
    u, v = min(len(field)-1.001,max(0.,(x-oeste)/paso)), min(len(field[0])-1.001,max(0.,(d-sur)/paso))
    i, j = int(u), int(v)
    u, v = u-i, v-j
    return (1.-u)*((1.-v)*field[i][j]+v*field[i][j+1])+u*((1.-v)*field[i+1][j]+v*field[i+1][j+1])


def suelo(x, d):
    """The ground under a point."""
    return raster(altura,x,d)


def fondo(x, d):
    """Metres from the shore, positive on land."""
    return -raster(afuera,x,d)


def arena(x, d):
    """The share of sand on the shore nearest to a point."""
    return raster(blandura,x,d)


# --- Turf, rock and sand ---------------------------------------------------------------------

def shaded(tree, out, label, scale, low, high, span=(.34,.66), detail=4.):
    """Blend a mottled tone over a colour where a field of the mesh says so."""
    add, link = tree.nodes.new, tree.links.new
    share, noise, shade, mix, size = [add('ShaderNode'+k) for k in ('Attribute','TexNoise','ValToRGB','MixRGB','VectorMath')]
    share.attribute_name = label
    size.operation = 'MULTIPLY'
    size.inputs[1].default_value = scale
    link(add('ShaderNodeNewGeometry').outputs['Position'],size.inputs[0])
    link(size.outputs[0],noise.inputs[0])
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 1., detail
    for e,(at,tone) in zip(shade.color_ramp.elements,((span[0],low),(span[1],high))):
        e.position, e.color = at, color(tone)
    link(noise.outputs['Fac'],shade.inputs[0])
    link(share.outputs['Fac'],mix.inputs[0])
    link(out,mix.inputs[1])
    link(shade.outputs[0],mix.inputs[2])
    return mix.outputs[0]


def coast_material():
    """Atlantic turf over ochre limestone in beds, grey where it is weathered, dark at the waterline, with sand in the coves."""
    tree = surface('Costa','8ab352',.9,texture=('5f8c3b',(1.1,1.1,1.1),.03)).node_tree
    bs = tree.nodes['Principled BSDF']
    out = bs.inputs['Base Color'].links[0].from_socket
    for look in (('Mata',(3.4,3.4,3.4),'44662f','7f9c45'), ('Tierra',(1.6,1.6,1.6),'a98654','cfb07a'), ('Roca',(1.5,1.5,3.),'94682f','e3bd80',(.32,.64),6.), ('Gris',(1.8,1.8,3.6),'81765f','c3b595',(.34,.62),6.),
                 ('Arena',(1.4,1.4,1.4),'e0bd82','f6deae'), ('Calle',(2.,2.,2.),'b3a68f','d0c4a9'), ('Mojada',(4.,4.,7.),'3a3226','6f5f47')):
        out = shaded(tree,out,*look)
        if look[0] == 'Gris':
            out = shaded(tree,out,'Vetas',(.6,.6,8.5),'ecd2a0','6b4f2b',(.42,.7),3.)
    tree.links.new(out,bs.inputs['Base Color'])


def terreno(name, xs, ds, keep=None, fine=True, sunk=0.):
    """A piece of ground over uneven rows and columns, with what covers it painted on."""
    X, D = np.meshgrid(xs,ds,indexing='ij')
    off, run, which = offshore(X,D)
    Z = relieve(X,D,off,run,which)-sunk
    sea, inland, soft = swell_line(D), -off, blando(run,which)
    U, V = X, D
    quay = ease((D-33.4)/1.2)*(X < 16.)*(which == 0)
    if fine:
        # Broken rock: push the faces of the cliffs about.
        face = (1.-soft)*(1.-quay)*ease((1.9-inland)/.7)*ease((inland+.5)/.4)
        if name == 'Headland':
            path = np.array([p[:2] for line in (acceso,ronda) for p in line[::2]])
            clear = np.array([np.hypot(x-path[:,0],d-path[:,1]).min() for x,d in zip(X.ravel(),D.ravel())])
            face = face*ease((clear.reshape(X.shape)-.5)/.35)
        a, b, c = [bd._fractal(1.25*X+7.*k,1.25*D,20+k,3) for k in range(3)]
        U, V, Z = X+.2*face*a, D+.2*face*b, Z+.09*face*c
    n = len(ds)
    use = np.zeros((len(xs)-1,n-1),bool)
    near = off < np.where(quay > .5,-.2,.9)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        use |= near[i:len(xs)-1+i,j:n-1+j]
    if keep:
        use &= keep(.25*(X[1:,1:]+X[:-1,1:]+X[1:,:-1]+X[:-1,:-1]),.25*(D[1:,1:]+D[:-1,1:]+D[1:,:-1]+D[:-1,:-1]))
    i, j = np.nonzero(use)
    faces = np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1)
    used, back = np.unique(faces,return_inverse=True)
    points = [xyz(*p) for p in np.stack((U.ravel()[used],V.ravel()[used],Z.ravel()[used]),1).tolist()]
    ob = mesh(name,points,back.reshape(-1,4).tolist(),'Costa',True)
    normal = np.empty(3*len(faces),np.float32)
    ob.data.polygons.foreach_get('normal',normal)
    ob.data.polygons.foreach_set('use_smooth',(normal[2::3] > .84).tolist())          # broken faces catch the light one by one
    rise = np.hypot(np.gradient(Z,axis=0)/np.gradient(xs)[:,None],np.gradient(Z,axis=1)/np.gradient(ds)[None,:])
    wild = .5*bd._fractal(1.1*X,1.1*D,32,3)
    strand = np.where(which == 1,1.6,playa(X,D)+.1)
    rock = np.where(off > 0.,1.,np.maximum(ease((rise-.92+.4*wild)/.4),ease((.45+.5*wild-inland)/.3))*ease((2.5-inland)/.5))*(1.-soft)*(1.-quay)
    rock = np.where(which > 2,1.,np.where(which == 2,np.maximum(rock,ease((.62+wild-inland*.35)/.3)),rock))
    earth = ease((1.35+1.4*wild-inland)/.5)*(1.-soft)*(1.-quay)
    grey = rock*ease((bd._fractal(.55*X+.3*D,.55*D,37,3)+.12)/.3)
    bush = ease((bd._fractal(.62*X+.2*D,.8*D,33,5,.62)+.3*wild+.02)/.3)*(1.-soft)
    marram = np.where(which == 1,ease((inland-1.2+wild)/.6)*ease((bd._fractal(.9*X,.9*D,35,3)+.25)/.3),0.)
    plaza = ease((2.5-np.hypot(X-9.2,D-20.2))/.4)
    street = np.where(which == 0,np.maximum(plaza,(1.-peninsula(X,D))*ease((inland-.1)/.4)*np.where(quay > .5,1.,ease((D-40.)/5.))),0.)
    fields = dict(Roca=rock,Gris=.8*grey,Vetas=rock*np.clip(.3+.6*ease((rise-.35)/.9),0.,1.),Tierra=.7*earth*(1.-rock),Mata=np.maximum(np.where(which == 1,.8*marram,.55*bush),0.)*(1.-rock),
                  Arena=np.maximum(soft*ease((inland+.6)/.3)*ease((strand+.35+.4*wild-inland)/.4),np.where(which == 1,1.-.75*marram,0.)),
                  Calle=street,Mojada=(1.-.6*soft)*ease((sea+.24+.3*wild-Z)/.18)*(1.-quay))
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',np.clip(values,0.,1.).ravel()[used])
    return ob


def tierras():
    coast_material()
    terreno('Headland',spaced((-11.8,11.2,.15)),spaced((-10.4,-4.8,.11),(-4.8,8.4,.19),(8.4,16.4,.26)))
    terreno('Bank',spaced((-1.,11.2,.3)),spaced((16.4,34.,.3)),fine=False)
    terreno('Bank',spaced((11.2,26.,.4),(26.,46.,1.)),spaced((9.6,34.,.4)),fine=False)
    terreno('Bank',spaced((-9.,46.,.9)),spaced((34.,offing+2.,.9)),fine=False)
    terreno('Shore',spaced((-40.,-20.,.8),(-20.,-8.2,.34)),spaced((12.,48.,.36)),fine=False)
    terreno('Outer skerry',spaced((-8.,.6,.11)),spaced((-29.6,-23.6,.095)),lambda x,d: np.hypot((x+3.7)/4.7,(d+26.5)/3.1) < 1.)
    for x,d,a,b,_ in escollos:
        terreno('Outer skerry',np.linspace(x-a-.7,x+a+.7,round((a+.7)/.055)),np.linspace(d-b-.7,d+b+.7,round((b+.7)/.055)),lambda u,v,x=x,d=d,a=a,b=b: np.hypot((u-x)/(a+.55),(v-d)/(b+.55)) < 1.)


# --- The Cantabrian Sea ----------------------------------------------------------------------

# What is under way. The regatta as (x, d, heading, length, band of the sail, spinnaker): one leg beats to the right into the north wind, the other runs back before it.
regata = [(x,d,(146. if spi else 8.)+turn,l,band,spi) for x,d,l,turn,band,spi in (
    (2.3,-15.6,1.5,-4.,'Rojo',('Rojo','Blanco')), (5.4,-13.5,1.35,3.,'Azul',None), (8.1,-17.,1.55,5.,'Azul marino',('Amarillo','Azul')), (10.9,-12.7,1.3,-3.,'Verde',None),
    (3.7,-21.4,1.7,-2.,'Rojo',None), (6.7,-24.,1.8,2.,'Verde',('Verde','Blanco')), (11.2,-21.6,1.7,-6.,'Azul',('Naranja','Blanco')), (1.7,-31.,2.,4.,'Azul marino',('Azul','Blanco')),
    (8.6,-31.,2.,5.,'Azul',None), (15.,-16.,1.5,-1.,'Rojo',None), (16.,-25.8,1.8,3.,'Azul marino',('Rosa','Blanco')), (20.4,-19.,1.6,-3.,'Verde',('Celeste','Blanco')),
    (-12.8,-16.,1.5,2.,'Azul',('Rojo','Amarillo')), (-16.2,-22.6,1.7,-4.,'Rojo',None), (-13.,-35.,2.1,1.,'Verde',('Violeta','Blanco')))]
lancha, pesquero = (4.4,-39.4,168.,3.3), (-4.6,-43.4,22.,2.8)            # the passenger boat and the fishing boat as (x, d, heading, length)
transbordador = -9.4,44.,196.,3.5                                        # the ferry in the channel
rumos = [(x,d,turn,l,.5) for x,d,turn,l,*_ in regata]+[(*lancha,1.),(*pesquero,1.),(*transbordador,.7)]

# Lines of surf: distance from the shore, height, share of foam and phase.
rompientes = ((1.1,.1,1.,.4),(2.5,.13,.95,2.1),(4.4,.14,.75,4.4),(6.8,.12,.5,.9))


def sea_material():
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .024
    for slot,value in (('Roughness',.13),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('083f68')
    ramp.color_ramp.elements[1].color = color('19719f')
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
    fall.attribute_name = 'Caida'
    back.operation, level.operation = 'MULTIPLY_ADD', 'NORMALIZE'
    back.inputs[1].default_value = tuple(xyz(0.,1.,0.))
    link(fall.outputs['Vector'],back.inputs[0])
    link(add('ShaderNodeNewGeometry').outputs['Normal'],back.inputs[2])
    link(back.outputs[0],level.inputs[0])
    link(level.outputs[0],tree.nodes['Bump'].inputs['Normal'])
    for label,tone in (('Bajo','36bfb3'),('Viento','66a6c8')):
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
    link(field('Sol'),path.inputs[1])
    link(field('Alba'),path.inputs[2])
    for frame,phase in moments:
        key(path.inputs[0],'default_value',float(phase=='dawn'),frame)
    link(product(path.outputs[0],grain((2.6,2.6,1.),.5,.66)),bs.inputs['Emission Strength'])
    for frame,phase in moments:
        key(bs.inputs['Emission Color'],'default_value',color('ffc98a',{'dawn':.5,'evening':1.4,'dusk':.16}.get(phase,0.)),frame)
    white, surf = add('ShaderNodeBsdfDiffuse'), add('ShaderNodeMixShader')
    white.inputs[0].default_value = color('f4fbfa')
    lace = add('ShaderNodeMath')
    lace.operation = 'SMOOTH_MIN'
    lace.inputs[2].default_value = .1
    link(product(field('Espuma'),grain((2.9,2.9,1.),.2,.5)),lace.inputs[0])
    link(product(field('Espuma'),grain((7.5,7.5,1.),.24,.44)),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def abierto(X, D):
    """How much of the swell reaches a place: all in front, next to nothing in the bay."""
    return (1.-.94*ease((D-2.)/9.)*(X < np.where(D < 24.,5.2,13.)))*np.interp(D,(20.,60.),(1.,.8))


def wakes(X, D):
    """White water behind the boats under way."""
    out = np.zeros(X.shape)
    for x,d,turn,l,power in rumos:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        back = np.maximum(0.,-s-.3*l)
        reach = 1. if power < .6 else 1.5
        arms = np.exp(-((np.abs(v)-.13*l-.22*(back+.3*l))/(.13+.025*back))**2)*np.exp(-back/(reach*l))*(s < .42*l)
        trail = np.exp(-(v/(.07+.09*l+.05*back))**2)*np.exp(-back/(1.2*reach*l))*(s < -.36*l)
        out = np.maximum(out,power*np.maximum(.8*arms,trail))
    return out


def waters(name, X, D):
    """The sea with its swell, the surf round Mouro and along the cliffs, the shallows and the path of the sun."""
    off, s, which = offshore(X,D)
    soft = blando(s,which)
    open_to, isla = abierto(X,D), which > 1
    # The swell comes in from the north and breaks on the side of the island that faces it.
    a, b = X-centros[which,0], D-centros[which,1]
    luff = np.where(isla,np.clip(.55+.55*(.81*a-.59*b)/np.maximum(.4,np.hypot(a,b)),0.,1.),.6)
    size = np.where(which == 2,1.,np.where(isla,.5,1.))
    wild = np.clip(.5+.9*bd._fractal(.32*X,.32*D,41,3),0.,1.)
    calm = np.interp(D,(-20.,30.,60.),(1.,.6,.2))
    Z = calm*(.012*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.007*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    foam = open_to*np.exp(-(np.maximum(0.,off-.12)/((.3+.7*wild)*(.6+luff+1.1*isla*luff)*size))**2)
    # White water left behind by the last waves, in long drifts.
    drift = bd._fractal(.8*X+.3*D,1.7*D-.2*X,43,4)
    foam = np.maximum(foam,.95*open_to*ease((drift-.06)/.2)*np.exp(-np.maximum(0.,off)/((1.3+2.3*luff*isla)*size+1.*soft)))
    for reach,h,share,phase in rompientes:
        small = np.where(D > 24.,.5,1.)
        bend = reach*small*(1.+.16*np.sin(.31*s+phase)+.09*np.sin(.83*s+2.3*phase)+.05*np.sin(2.1*s))
        q = (off-bend)/small**.5
        strong = np.where(isla,(which == 2)*ease((luff-.35)/.4),np.where(soft > .3,1.,1.05-.16*reach))
        whole = np.clip(.45+.85*np.sin(.33*s+1.7*phase)+.4*np.sin(.79*s+phase),0.,1.)*open_to**1.5*np.clip(strong,0.,1.)
        crest = np.where(q < 0.,np.exp(-(q/.2)**2),np.exp(-(q/.6)**2))
        Z += h*(1.+.9*(which == 2)*luff)*small*crest*(.35+.65*whole)*open_to*(off > 0.)*np.where(which > 2,.3,1.)
        foam = np.maximum(foam,share*whole*np.maximum(np.exp(-((q+.1)/.19)**2),.62*np.exp(-np.maximum(0.,q)/.7)*(q > -.1)))
    phase = 1.45*(.81*X-.59*D)+.8*np.sin(.17*X+.24*D)+.35*np.sin(.41*X-.13*D)
    swell = np.sin(phase)+.24*np.cos(2.*phase)
    outside = ease((off-1.2)/5.)*open_to
    Z += .07*swell*outside*np.clip((60.-D)/50.,0.,1.)
    caps = ease((bd._fractal(1.1*X+.5*D,2.3*D,47,3)-.6)/.16)*ease((bd._fractal(.16*X,.2*D,48,2)-.1)/.2)*ease((swell+.1)/.6)
    foam = np.maximum(foam,.5*caps*outside*np.clip((8.-D)/14.,0.,1.))
    foam = np.maximum(foam,wakes(X,D))
    away = np.clip((D-6.)/50.,0.,1.)
    scale = np.array([lens.scale(d,mar(d)) for d in D[0]])
    u = X*scale
    fields = dict(
        Espuma=np.clip(1.3*foam,0.,1.),
        Bajo=np.clip(np.maximum(np.exp(-np.maximum(0.,off)/np.where(isla,2.6*size,np.where(D > 24.,1.6,2.9)))*(.74+.3*soft+.2*bd._fractal(.5*X,.5*D,45,3)),
                                .62*ease((bd._fractal(.13*X+.05*D,.2*D,46,3)+.02)/.36)*np.exp(-np.maximum(0.,off-1.)/7.)*(D < 26.)),0.,.95),
        Viento=np.clip((.06+.5*away)*(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.31*D-.05*X+1.))+.16*away+.13*np.maximum(0.,swell)*outside,0.,.62),
        **{label: np.exp(-((u-at)/(.5+.019*np.maximum(0.,offing-D)))**2)*np.interp(D,(-50.,-30.,30.),(.16,.5,1.)) for label,at in (('Sol',sunset),('Alba',sunrise))})
    n = X.shape[1]
    level = np.array([mar(d) for d in D[0]])
    points = [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(level+Z).ravel()),1).tolist()]
    used = np.zeros((X.shape[0]-1,n-1),bool)
    for i,j in ((0,0),(1,0),(1,1),(0,1)):
        used |= off[i:X.shape[0]-1+i,j:n-1+j] > np.where(D[i:X.shape[0]-1+i,j:n-1+j] > 34.,-1.2,-.6)
    # Keep the distant swell under the coarse cells of the far headland.
    used |= (D[:-1,:-1] > 82.) & (off[:-1,:-1] > -3.)
    i, j = np.nonzero(used)
    ob = mesh(name,points,np.stack((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1),1).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel())
    slope = np.array([(mar(d+.2)-mar(d-.2))/.4 for d in D[0]])
    fall = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3))
    ob.data.attributes.new('Caida','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())


def cantabrico():
    sea_material()
    rows = spaced((-66.,-36.,.42),(-36.,-6.,.21),(-6.,12.,.27),(12.,32.,.4),(32.,60.,.7),(60.,offing+3.,1.2))
    reach = np.array([lens.reach(d)+3. for d in rows])
    t = np.linspace(-1.,1.,181)[:,None]
    waters('Mar Cantábrico',reach*t,np.broadcast_to(rows,(181,rows.size)))


# --- The Palacio de la Magdalena -------------------------------------------------------------

def inset(loop, r):
    """Move the sides of a counterclockwise outline inwards by r, outwards if r is negative."""
    out = []
    for k in range(len(loop)):
        (a,b), (c,e), (g,h) = loop[k-1], loop[k], loop[(k+1)%len(loop)]
        u, v = (c-a,e-b), (g-c,h-e)
        m, n = hypot(*u), hypot(*v)
        p, q = (-u[1]/m,u[0]/m), (-v[1]/n,v[0]/n)
        s = r/max(.3,1.+p[0]*q[0]+p[1]*q[1])
        out.append((c+s*(p[0]+q[0]),e+s*(p[1]+q[1])))
    return out


def side(f, a, b, z=0.):
    """A frame at the middle of the line a-b that looks to its right, and the length of the line."""
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,degrees(atan2(b[1]-a[1],b[0]-a[0]))), hypot(b[0]-a[0],b[1]-a[1])


def muro(f, a, b, z0, z1, mat='Mampostería'):
    f.face([(a,0.,z0),(b,0.,z0),(b,0.,z1),(a,0.,z1)],mat)


def ventana(f, x, z, w, h, rng, lights=2, warm=False, trim='Sillar claro', t=.045):
    """A mullioned window. Every light is a pane of its own with one bar above the middle."""
    m, glass = .03, vidrio(rng,warm)
    for s in (-1,1):
        f.box(x+s*(w+t)*.5,-.012,z+h*.5,t,.036,h,trim)
    f.box(x,-.016,z+h+t*.5,w+2.*t+.03,.046,t,trim)
    f.box(x,-.024,z-t*.5,w+2.*t+.05,.062,t,trim)
    a = (w-(lights-1)*m)/lights
    for i in range(lights):
        c = x-w*.5+a*.5+i*(a+m)
        panel(f,c,-.005,z+h*.5,a,h,glass)
        panel(f,c,-.0095,z+.62*h,a,.015,'Blanco')
        if i:
            f.box(c-(a+m)*.5,-.009,z+h*.5,m,.03,h,trim)


def cantonera(f, x, s, z0, z1):
    """Long and short quoins up the end of a wall. s points into the wall."""
    n = round((z1-z0)/.13)
    for k in range(n):
        w = (.18,.1)[k%2]
        f.box(x+s*(w*.5-.016),-.004,z0+(k+.5)*(z1-z0)/n,w,.032,.118,'Sillar')


def fajas(f, a, b, plinth=True):
    """Plinth, string course and cornice of a wall."""
    c, l = (a+b)*.5, b-a
    if plinth:
        f.box(c,-.012,.09,l+.05,.05,.3,'Sillería')
    f.box(c,-.012,1.1,l+.04,.05,.055,'Sillar claro')
    f.box(c,-.02,2.205,l+.06,.07,.07,'Sillar claro')


def pinon(f, x, half, z, top, mat='Mampostería', finial=True):
    """A gable with a stone coping on kneelers and a ball on top."""
    f.face([(x-half,0.,z),(x+half,0.,z),(x,0.,top)],mat)
    for s in (-1,1):
        f.beam((x+s*(half+.05),.03,z+.02),(x,.03,top+.075),.075,.17,'Sillar claro')
        f.box(x+s*(half+.03),.028,z-.01,.16,.18,.1,'Sillar claro')
    if finial:
        f.box(x,.03,top+.1,.1,.12,.12,'Sillar claro')
        f.lump(x,.03,top+.22,.055,.055,.065,'Sillar claro',n=7,bands=4)


def tejado(f, x0, x1, half, z, top, over=.09, sides=(-1,1)):
    """Two slopes of slate with the ridge along x, gutters and a lead roll."""
    k = (top-z)/half
    for s in sides:
        quad = [(x0,s*(half+over),z-over*k),(x1,s*(half+over),z-over*k),(x1,0.,top),(x0,0.,top)]
        f.face(quad if s < 0 else quad[::-1],'Pizarra')
        f.box((x0+x1)*.5,s*(half+over),z-over*k-.012,x1-x0,.05,.05,'Plomo')
    f.tube((x0,0.,top+.012),(x1,0.,top+.012),.03,'Plomo',n=6)


def buhardilla(f, x, d, z, rng, w=.46, h=.44, deep=.9):
    """A gabled dormer looking to -d, its sill at z."""
    g, top = f.child(x,d,z), h+.36*w+.12
    muro(g,-w*.5,w*.5,-.12,h,'Sillería')
    g.face([(-w*.5,0.,h),(w*.5,0.,h),(0.,0.,top)],'Sillería')
    for s in (-1,1):
        cheek = [(s*w*.5,0.,-.12),(s*w*.5,deep,h),(s*w*.5,0.,h)]
        g.face(cheek[::s],'Pizarra')
        slope = [(s*(w*.5+.06),-.06,h-.05),(s*(w*.5+.06),deep,h-.05),(0.,deep,top+.03),(0.,-.06,top+.03)]
        g.face(slope[::s],'Pizarra')
        g.beam((s*(w*.5+.07),-.045,h-.04),(0.,-.045,top+.045),.05,.05,'Sillar claro')
    ventana(g,0.,.04,w-.16,h-.1,rng,2)


def mirador(f, x, w, out, top, floors, rng, warm=False):
    """A canted stone bay with mullioned windows on every side and a parapet."""
    g = f.child(x)
    loop = [(-w*.5,0.),(-w*.27,-out),(w*.27,-out),(w*.5,0.)]
    prism(g,loop,-.1,top,'Sillería','Plomo')
    for lift,r,h in ((1.08,.03,.06),(top-.06,.045,.07)):
        prism(g,inset(loop,-r),lift,lift+h,'Sillar claro')
    for (a,b),lights in zip(zip(loop,loop[1:]),(1,3,1)):
        s, l = side(g,a,b)
        for z,h in floors:
            ventana(s,0.,z,l-(.18 if lights == 3 else .24),h,rng,lights,warm)
        s.box(0.,-.012,.09,l+.03,.05,.3,'Sillería')
        n = max(2,round(l/.17))
        for i in range(n):
            s.box((i-(n-1)*.5)*l/n,.02,top+.07,.6*l/n,.06,.12,'Sillar claro')
        s.box(0.,.02,top+.155,l+.04,.09,.05,'Sillar')


def chimenea(f, x, d, z, h, pots=3, turn=0.):
    """A tall stack with a moulded cap and clay pots."""
    g, w = f.child(x,d,z,turn), .11+.088*pots
    g.box(0.,0.,.16,w+.06,.28,.32,'Sillar')
    g.box(0.,0.,h*.5,w,.21,h,'Sillería')
    for lift,r,t in ((h-.2,.05,.045),(h-.02,.09,.06)):
        g.box(0.,0.,lift,w+r,.21+r,t,'Sillar claro')
    for i in range(pots):
        u = (i-(pots-1)*.5)*.1
        g.tube((u,0.,h),(u,0.,h+.15),.037,'Barro',.031,n=7)
        g.tube((u,0.,h+.13),(u,0.,h+.16),.043,'Barro',n=7)


def torreon(f, x, d, r, eave, tip, rng):
    """An octagonal tower with a belfry storey and a bell-cast roof of slate."""
    g, flat = f.child(x,d), r*cos(pi/8)
    lathe(g,[(1.5,r),(eave,r)],'Mampostería',8)
    for k in range(8):
        a = pi/8+k*pi/4
        g.tube((r*cos(a),r*sin(a),1.6),(r*cos(a),r*sin(a),eave),.05,'Sillar',n=6)
    for z,out,h in ((eave-.78,.035,.06),(eave-.09,.05,.05),(eave-.04,.1,.06)):
        lathe(g,[(z,r+out),(z+h,r+out)],'Sillar claro',8)
    for turn in (-135,-90,-45,0,45):
        s = g.child(0.,0.,0.,turn).child(0.,-flat)
        ventana(s,0.,eave-.66,.34,.46,rng,2)
        ventana(s,0.,eave-1.5,.3,.44,rng,2)
    high = tip-eave
    levels = [(eave+.02,r+.15),(eave+.1*high,.82*r+.02),(eave+.45*high,.42*r+.02),(tip,.015)]
    lathe(g,levels,'Pizarra',8,lid=False)
    for k in range(8):
        a = pi/8+k*pi/4
        g.line([(q*cos(a),q*sin(a),z+.01) for z,q in levels],.016,'Plomo',n=4)
    g.tube((0.,0.,tip-.06),(0.,0.,tip+.34),.02,'Plomo',.008,n=5)
    g.lump(0.,0.,tip+.02,.045,.045,.05,'Plomo',n=7,bands=4)
    return g


def balaustrada(f, a, b, z, h=.2, mat='Sillar claro', pitch=.095, ends=(True,True)):
    """Stone balusters between two rails, with piers at the ends."""
    s, l = side(f,a,b,z)
    s.box(0.,0.,.02,l,.075,.04,mat)
    s.box(0.,0.,h-.02,l,.085,.04,mat)
    n = max(1,round(l/pitch))
    for i in range(n):
        u = (i+.5-n*.5)*l/n
        s.tube((u,0.,.04),(u,0.,.5*h),.021,mat,.013,n=4)
        s.tube((u,0.,.5*h),(u,0.,h-.04),.013,mat,.019,n=4)
    for e,u in zip(ends,(-l*.5,l*.5)):
        if e:
            s.box(u,0.,h*.5+.02,.11,.11,h+.05,mat)


def portico(f, rng):
    """The carriage porch: coupled columns, an entablature and the terrace of the main floor on top."""
    g = f.child(-1.4,-4.2)
    g.box(0.,-.72,.03,2.24,1.4,.07,'Losa')
    for x in (-.94,-.7,.7,.94):
        for d in (-1.28,-.1) if abs(x) > .9 else (-1.28,):
            g.box(x,d,.18,.17,.17,.26,'Sillar')
            g.tube((x,d,.31),(x,d,.86),.058,'Sillar claro',.048,n=9)
            g.tube((x,d,.31),(x,d,.35),.075,'Sillar claro',.062,n=9)
            g.box(x,d,.885,.155,.155,.05,'Sillar claro')
    g.box(0.,-1.28,.985,2.1,.21,.15,'Sillería')
    for s in (-1,1):
        g.box(s*.945,-.585,.985,.21,1.16,.15,'Sillería')
    g.box(0.,-.69,1.085,2.24,1.44,.05,'Sillar claro')
    corner = 1.02
    balaustrada(g,(-corner,-1.32),(corner,-1.32),1.11,.22)
    balaustrada(g,(-corner,-.06),(-corner,-1.32),1.11,.22,ends=(True,False))
    balaustrada(g,(corner,-1.32),(corner,-.06),1.11,.22,ends=(False,True))
    for x in (-corner,corner):
        g.lump(x,-1.32,1.45,.065,.065,.075,'Sillar claro',n=8,bands=4)
    for k in range(3):
        g.box(0.,-.1-.09*(2-k),.08+.05*k,1.1-.16*k,.2+.18*(2-k),.05,'Sillar claro')
    # The door with its fanlight, and a lantern under the vault.
    g.box(0.,-.02,.62,.98,.07,.98,'Sillar claro')
    for s in (-1,1):
        g.box(s*.165,-.06,.56,.31,.04,.66,'Roble')
        g.box(s*.165,-.083,.4,.2,.012,.22,'Madera')
        panel(g,s*.41,-.058,.6,.11,.56,vidrios[5])
    panel(g,0.,-.058,.99,.72,.12,vidrios[5])
    g.tube((0.,-.72,.92),(0.,-.72,1.06),.008,'Hierro',n=3)
    g.lump(0.,-.72,.84,.07,.07,.09,'Farol',n=8,bands=4)
    brillo(g,'Pórtico',(0.,-.72,.68),13.,.12,'ffc27c',dawn=.3,evening=.25)


def armas(f, x, z):
    """The royal arms on the gable: a shield with its crown between two scrolls."""
    f.box(x,-.03,z,.5,.05,.46,'Sillar claro')
    f.prism([(x-.11,z+.1),(x-.11,z-.06),(x,z-.17),(x+.11,z-.06),(x+.11,z+.1)][::1],-.075,.03,'Sillar')
    for s in (-1,1):
        f.lump(x+s*.17,-.06,z-.02,.05,.03,.12,'Sillar',n=6,bands=4)
    f.lump(x,-.06,z+.16,.09,.03,.05,'Sillar',n=7,bands=3)


def palacio(rng):
    """The summer palace of 1912: a long body with a wing to the north, gables, stacks and two towers on the side of the bay."""
    f = Frame('Palacio de la Magdalena',*palacio_at,0.,giro)
    ea, rid = 2.24, 3.7
    low, main = (.42,.5), (1.29,.62)
    # Walls to the north, from east to west: pavilion, link, wing, link, pavilion.
    for a,b,d in ((-6.3,-4.2,-1.8),(-4.2,-2.8,-1.45),(-2.8,0.,-4.2),(0.,3.8,-1.45),(3.8,6.3,-1.92)):
        g = f.child(0.,d)
        muro(g,a,b,-.2,ea)
        fajas(g,a,b)
        if d != -1.45:
            cantonera(g,a,1,.24,2.17)
            cantonera(g,b,-1,.24,2.17)
    # The ends and returns. Only those to the east are ever seen.
    east = f.child(-6.3,0.,0.,-90.)
    muro(east,-1.45,1.8,-.2,ea)
    fajas(east,-1.45,1.8)
    cantonera(east,1.8,-1,.24,2.17)
    cantonera(east,-1.45,1,.24,2.17)
    wing = f.child(-2.8,0.,0.,-90.)
    muro(wing,1.45,4.2,-.2,ea)
    fajas(wing,1.45,4.2)
    cantonera(wing,4.2,-1,.24,2.17)
    for x,a,b in ((-4.2,-1.8,-1.45),(0.,-4.2,-1.45),(6.3,-1.92,1.45)):
        muro(f.child(x,0.,0.,90.),a,b,-.2,ea)
    muro(f.child(3.8,0.,0.,-90.),1.45,1.92,-.2,ea)
    muro(f.child(0.,1.45,0.,180.),-6.3,6.3,-.2,ea)
    # Roofs. The cross gables run through the long ridge.
    tejado(f,-6.22,6.24,1.45,ea,rid)
    for x,half,a,b,top in ((-5.25,1.05,-1.74,1.6,rid-.06),(-1.4,1.4,-4.14,0.,rid-.09),(5.05,1.25,-1.86,1.7,rid+.05)):
        tejado(f.child(x,0.,0.,90.),a,b,half,ea,top,.05 if half == 1.05 else .09)
    pinon(f.child(0.,-1.8),-5.25,1.05,ea,rid-.02)
    pinon(f.child(0.,-4.2),-1.4,1.4,ea,rid-.05)
    pinon(f.child(0.,-1.92),5.05,1.25,ea,rid+.09)
    pinon(east,0.,1.45,ea,rid+.02)
    pinon(f.child(6.3,0.,0.,90.),0.,1.45,ea,rid+.02)
    # The pavilion at the east end.
    g = f.child(0.,-1.8)
    ventana(g,-5.25,.4,.74,.54,rng,3)
    ventana(g,-5.25,1.27,.74,.68,rng,3,True)
    ventana(g,-5.25,2.5,.36,.44,rng,2)
    mirador(east,-.1,1.42,.4,2.02,(low,main),rng,True)
    for x in (1.28,-1.14):
        ventana(east,x,*low[:1],.32,low[1],rng)
        ventana(east,x,main[0],.32,main[1],rng)
    ventana(east,0.,2.5,.44,.5,rng,2)
    # The links with their dormers.
    g = f.child(0.,-1.45)
    for x in (-3.84,-3.16,.46,1.4,2.34,3.28):
        ventana(g,x,*low[:1],.38,low[1],rng)
        ventana(g,x,main[0],.38,main[1],rng,2,x in (1.4,-3.16))
    for x in (-3.5,.93,2.81):
        buhardilla(f,x,-1.3,2.42,rng)
    # The wing: the terrace door over the porch and the arms of the king in the gable.
    g = f.child(0.,-4.2)
    ventana(g,-1.4,1.17,.42,.8,rng,2,True)
    for x in (-2.28,-.52):
        ventana(g,x,main[0],.36,main[1],rng,2,True)
    ventana(g,-1.4,2.34,.44,.36,rng,2)
    armas(g,-1.4,3.05)
    for x in (2.,2.84,3.66):
        ventana(wing,x,*low[:1],.36,low[1],rng)
        ventana(wing,x,main[0],.36,main[1],rng)
    buhardilla(f.child(-1.4,0.,0.,-90.),2.84,-1.24,2.42,rng)
    portico(f,rng)
    # The pavilion at the west end.
    g = f.child(0.,-1.92)
    mirador(g,5.05,1.5,.42,2.08,(low,main),rng,True)
    ventana(g,5.05,2.5,.6,.46,rng,3)
    # Towers and stacks.
    torreon(f,-2.2,1.75,.76,4.2,5.35,rng)
    mast = torreon(f,2.5,1.75,.8,4.7,6.,rng)
    mast.tube((0.,0.,6.2),(0.,0.,7.05),.016,'Blanco',.01,n=5)
    for x,d,z,h,pots,turn in ((-6.02,.66,2.7,1.45,3,90.),(-4.78,.1,2.9,1.4,3,0.),(-2.62,-2.9,2.3,1.75,3,90.),(-.1,-1.9,2.3,1.8,3,90.),
                              (.3,.3,3.1,1.25,3,0.),(1.85,-.3,3.1,1.3,4,0.),(3.7,-.5,2.8,1.55,3,0.),(6.02,.2,3.2,1.15,3,90.)):
        chimenea(f,x,d,z,h,pots,turn)
    # The flag of Spain streams away from the north wind.
    x, d = world(mast,0.,0.)
    bandera('Bandera del palacio',x,d,7.03,.72,atan2(.59,-.81),lambda u,v: 'c8102e' if v < .25 or v > .75 else 'ffc72c')
    return f


def focos():
    """Projectors on the walls and the towers. In the evening the sun does the work."""
    f = Frame('Focos del palacio',*palacio_at,0.,giro)
    for name,at,watts,to in (('pabellón este',(-5.25,-5.,.75),40.,(-5.25,-1.8,1.7)),('ala norte',(-1.4,-8.4,1.1),54.,(-1.4,-4.2,2.1)),('cuerpo oeste',(1.9,-4.6,1.1),26.,(1.9,-1.45,2.)),
                             ('pabellón oeste',(5.3,-5.,1.3),24.,(5.05,-1.9,2.2)),('testero',(-9.6,-.2,.7),40.,(-6.3,0.,1.7)),('torre este',(-3.7,-.4,3.6),9.,(-2.4,1.4,4.1)),('torre oeste',(1.1,.2,3.9),11.,(2.3,1.4,4.6))):
        brillo(f,'Palacio • '+name,at,watts,.4,'ffc98c',to,dawn=.12,evening=.04,dusk=.65)


def bandera(label, x, d, z, width, rot, paint):
    """A flag in the breeze. paint(u, v) names the colour of a cell."""
    from city_kit import city_parts
    cols, rows = 16, 9
    b = city_parts()
    vertices = []
    for i in range(cols+1):
        u = i/cols
        for j in range(rows+1):
            v = j/rows
            curl = sin(u*7.7+.7*v)+.26*sin(u*14.6-v*1.3)
            vertices.append((width*(.945+.022*curl)*u,.13*width*u*curl,-width*(v*.64+u*(.09+.075*curl))))
    cells = {}
    for i in range(cols):
        for j in range(rows):
            t = i*(rows+1)+j
            cells.setdefault(paint((i+.5)/cols,(j+.5)/rows),[]).append((t,t+1,t+rows+2,t+rows+1))
    for tint,faces in cells.items():
        used = sorted(set(v for quad in faces for v in quad))
        local = {v:i for i,v in enumerate(used)}
        b.add([vertices[i] for i in used],[tuple(local[k] for k in quad) for quad in faces],tint)
    b.draw(label,x,d,z,rot)['breeze'] = 1.


# --- The headland ----------------------------------------------------------------------------

glorieta = (1.71,-4.05)              # the middle of the turning circle in front of the porch
acceso = curve([(8.3,18.9),(6.5,17.2),(5.6,14.6),(5.8,11.8),(6.8,8.9),(7.7,6.2),(7.95,3.6),(7.6,1.3),(6.8,-.6),(5.4,-2.3),(3.9,-3.3),(2.9,-3.7)],.22)
ronda = curve([(.55,-4.55),(-.6,-5.2),(-2.4,-5.65),(-4.8,-5.35),(-6.9,-4.3),(-8.2,-2.4),(-8.5,0.),(-7.8,2.6),(-6.2,5.2),(-3.9,7.6),(-1.2,9.8),(1.6,12.2),(3.9,13.9),(5.5,14.4)],.22)
plots = []                           # what has to stay free of trees, as (x, d, radius)


def cinta(f, line, a, b, lift, mat, parts=3, ground=None):
    """A strip laid over the ground between two offsets from a sampled line. Kerbs and paths reach into the ground at their edges."""
    ground = ground or suelo
    rows = []
    for p in line:
        row = []
        for j in range(parts+1):
            x, d = beside(p,a+(b-a)*j/parts)
            row.append((x,d,ground(x,d)+lift))
        rows.append(row)
    for low,up in zip(rows,rows[1:]):
        for j in range(parts):
            f.face([low[j],low[j+1],up[j+1],up[j]],mat)
        if mat not in ('Asfalto','Blanco'):
            for j,(a,b) in ((0,(low,up)),(parts,(up,low))):
                f.face([(*a[j][:2],a[j][2]-lift-.12),a[j],b[j],(*b[j][:2],b[j][2]-lift-.12)],mat)


def al_camino(x, d):
    """Distance from the nearest road on the headland."""
    return min(min(hypot(x-p[0],d-p[1]) for line in (acceso,ronda) for p in line[::3]),.2+min(hypot(x-p[0],d-p[1]) for p in senda[::2]))


def libre(x, d, gap=.2):
    """Whether a spot is free of buildings, roads and the palace."""
    u, v = en_palacio(x,d)
    return (abs(u) > 6.6+gap or not -6.2-gap < v < 2.7+gap) and all(hypot(x-a,d-b) > r+gap for a,b,r in plots) and al_camino(x,d) > .4+gap


def caminos():
    """The road round the headland, the gravel in front of the porch and the walk along the cliffs."""
    f = Frame('Caminos de la Magdalena')
    for line in (acceso,ronda):
        cinta(f,line,-.34,.34,.065,'Asfalto')
        for s in (-1,1):
            cinta(f,line,s*.34 if s > 0 else -.4,.4 if s > 0 else -.34,.08,'Losa',1)
    g = Frame('Glorieta',*glorieta,suelo(*glorieta)+.05,giro)
    ring = [(cos(2*pi*i/40),sin(2*pi*i/40)) for i in range(40)]
    for r,z,mat in ((1.62,0.,'Grava'),(.72,.05,'Sillar'),(.64,.08,'Césped')):
        g.shape([(r*u,r*v,q) for q in (-.3,z) for u,v in ring],[(i,(i+1)%40,40+(i+1)%40,40+i) for i in range(40)]+[tuple(range(40,80))],mat)
    g.face([(-1.7,1.,.004),(1.7,1.,.004),(1.7,1.62,.004),(-1.7,1.62,.004)],'Grava')


senda = curve([(-7.5,-5.6),(-5.6,-6.7),(-3.6,-7.2),(-1.4,-7.5),(.6,-6.7),(2.4,-6.),(4.2,-6.3),(5.8,-5.9),(6.9,-4.4)],.2)


def senda_del_acantilado(rng):
    """The gravel walk along the edge of the cliffs, with its rail, benches and a lookout."""
    f = Frame('Senda del acantilado')
    cinta(f,senda,-.15,.15,.035,'Grava',2)
    for i in range(0,len(senda)-3,3):
        a, b = beside(senda[i],.24), beside(senda[i+3],.24)
        p, q = suelo(*a), suelo(*b)
        f.tube((*a,p-.05),(*a,p+.17),.018,'Madera',n=4)
        for h in (.09,.16):
            f.tube((*a,p+h),(*b,q+h),.009,'Madera',n=3)
    x, d = .7,-7.35
    z = suelo(.7,-6.75)
    g = Frame('Mirador',x,d,z,8.)
    loop = [(-.75,.45),(-.75,-.1),(-.4,-.5),(.4,-.5),(.75,-.1),(.75,.45)]
    prism(g,loop,-.9,.05,'Muralla','Losa')
    for (a,b),k in zip(zip(loop,loop[1:]),range(5)):
        balaustrada(g,a,b,.05,.17,pitch=.09,ends=(True,k == 4))
    for u,v in ((-.4,.05),(.1,-.2),(.45,.1)):
        persona(g.child(u,v,.05,rng.uniform(-60.,60.)),rng)
    for i in (9,20,46,56):
        u, v = beside(senda[i],-.3)
        s = Frame('Bancos',u,v,suelo(u,v),degrees(senda[i][2]))
        s.box(0.,0.,.075,.34,.1,.018,'Madera')
        s.box(0.,.055,.13,.34,.015,.06,'Madera')
        for k in (-.13,.13):
            s.box(k,0.,.035,.02,.09,.07,'Hierro')


def hortensias(rng):
    """Hydrangeas round the circle and along the foot of the walls, low hedges beside the drive."""
    f = Frame('Hydrangea • palacio')
    def bush(x, d, z, s):
        f.lump(x,d,z+.45*s,s,s,.6*s,'Mata %d'%rng.choice((2,3)),rng,n=7)
        for _ in range(9):
            a, b = rng.uniform(0.,2*pi), rng.uniform(.1,.95)
            f.lump(x+.95*s*b*cos(a),d+.95*s*b*sin(a),z+s*(1.02-.45*b*b),.24*s,.24*s,.2*s,'Flor %d'%rng.choice((0,0,1,2,2,3,4)),rng,n=5,bands=2)
    z = suelo(*glorieta)+.12
    for i in range(16):
        a, r = 2.4*i, .5*sqrt((i+.5)/16)
        bush(glorieta[0]+r*cos(a),glorieta[1]+r*sin(a),z,.12)
    p = Frame('Setos • palacio',*palacio_at,0.,giro)
    for a,b,d in ((-6.1,-4.4,-2.02),(-4.05,-2.95,-1.66),(.2,3.65,-1.66)):
        for i in range(round((b-a)/.24)):
            x, y = world(p,a+.12+.24*i,d-.02)
            bush(x,y,0.,rng.uniform(.1,.14))
    for i in range(12):
        x, y = world(p,-6.55,1.3-.26*i)
        if abs(1.3-.26*i-.1) > .75:
            bush(x,y,0.,rng.uniform(.1,.14))


def farola(x, d, h=.8, z=None):
    f = Frame('Farolas',x,d,suelo(x,d) if z is None else z)
    f.tube((0.,0.,0.),(0.,0.,.14*h),.035*h,'Hierro',n=6)
    f.tube((0.,0.,.14*h),(0.,0.,.86*h),.017*h,'Hierro',n=5)
    f.box(0.,0.,.87*h,.09*h,.09*h,.02*h,'Hierro')
    f.lump(0.,0.,.94*h,.05*h,.05*h,.065*h,'Farol',n=6,bands=3)
    return f


def persona(f, rng, h=.27):
    """A visitor in summer clothes."""
    h *= rng.uniform(.88,1.1)
    cloth, legs, skin = rng.choice(('Blanco','Rojo','Azul','Celeste','Amarillo','Verde','Rosa','Naranja','Turquesa')), rng.choice(('Azul marino','Azul marino','Cal','Azul','Piel')), rng.choice(('Piel','Piel clara','Piel morena'))
    for s in (-1,1):
        f.tube((s*.05*h,s*.06*h,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.11*h,cloth,.12*h,n=5)
    f.lump(0.,0.,.9*h,.07*h,.07*h,.085*h,skin,n=5,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.078*h,rng.choice(('Pelo','Pelo','Pelo claro','Cal','Rojo')),.045*h,n=5)


def visitantes(rng):
    """People on the terrace, along the roads and at the edge of the cliffs."""
    for line,n in ((acceso,16),(ronda,22)):
        for _ in range(n):
            x, d = beside(rng.choice(line),rng.choice((-1,1))*rng.uniform(.46,.75))
            for _ in range(rng.choice((1,2,2,3))):
                a, b = x+rng.gauss(0.,.13), d+rng.gauss(0.,.13)
                persona(Frame('Visitantes',a,b,suelo(a,b)+.03,rng.uniform(0.,360.)),rng)
    for _ in range(26):
        a, r = rng.uniform(0.,2*pi), rng.uniform(.9,1.5)
        x, d = glorieta[0]+r*cos(a), glorieta[1]+r*sin(a)
        if en_palacio(x,d)[1] < -5.8:
            persona(Frame('Visitantes',x,d,suelo(x,d)+.05,rng.uniform(0.,360.)),rng)


def trenecito():
    """The little train that takes visitors round the headland: an engine and three open coaches."""
    i = min(range(len(acceso)),key=lambda k: hypot(acceso[k][0]-6.8,acceso[k][1]+.6))
    for k,(back,l) in enumerate(((0.,.62),(.8,.72),(1.62,.72),(2.44,.72))):
        x, d, h = acceso[i-round(back/.22)]
        f = Frame('Tren turístico',x,d,suelo(x,d)+.05,degrees(h))
        for s in (-1,1):
            for u in (-.3,.3):
                f.tube((u*l,s*.15,.06),(u*l,s*.19,.06),.06,'Goma',n=8)
        f.box(0.,0.,.13,l,.36,.12,'Blanco' if k else 'Azul')
        f.box(0.,0.,.2,l+.01,.37,.03,'Azul' if k else 'Blanco')
        if k:
            for u in (-.45,-.15,.15,.45):
                for s in (-1,1):
                    f.tube((u*l,s*.165,.2),(u*l,s*.165,.47),.011,'Blanco',n=4)
            f.box(0.,0.,.49,l+.05,.42,.03,'Celeste')
            for u in (-.28,.02,.3):
                for s in (-1,1):
                    f.lump(u*l,s*.09,.27,.045,.045,.07,('Rojo','Amarillo','Blanco','Verde','Rosa','Naranja')[(k+int(10*u)+s)%6],n=5,bands=2)
                    f.lump(u*l,s*.09,.37,.028,.028,.032,'Piel',n=5,bands=2)
        else:
            f.box(-.12,0.,.36,.3,.34,.24,'Azul')
            f.box(-.12,0.,.39,.31,.28,.12,'Cristal oscuro')
            f.box(-.12,0.,.39,.24,.35,.12,'Cristal oscuro')
            f.box(-.12,0.,.5,.4,.42,.03,'Celeste')
            f.box(.18,0.,.24,.24,.28,.12,'Azul')
            f.tube((.2,0.,.3),(.2,0.,.42),.028,'Hierro',.035,n=7)


def faro(f, z0, h, r0, r1, mat='Cal'):
    """A white tower with its gallery, lantern and dome."""
    lathe(f,[(z0,r0*1.12),(z0+.05,r0*1.12),(z0+.05,r0),(h,r1),(h+.02,r1*1.5),(h+.07,r1*1.5)],mat,16)
    for i in range(12):
        a = 2*pi*i/12
        f.tube((1.42*r1*cos(a),1.42*r1*sin(a),h+.07),(1.42*r1*cos(a),1.42*r1*sin(a),h+.2),.008,'Hierro',n=3)
    g = f.child(0.,0.,h+.19)
    for i in range(12):
        a, b = 2*pi*i/12, 2*pi*(i+1)/12
        g.tube((1.42*r1*cos(a),1.42*r1*sin(a),0.),(1.42*r1*cos(b),1.42*r1*sin(b),0.),.01,'Hierro',n=3)
    lathe(f,[(h+.07,.86*r1),(h+.14,.86*r1)],mat,12)
    lathe(f,[(h+.14,.74*r1),(h+.14+1.5*r1,.74*r1)],'Lente del faro',12)
    for i in range(6):
        a = pi/12+2*pi*i/6
        f.tube((.78*r1*cos(a),.78*r1*sin(a),h+.12),(.78*r1*cos(a),.78*r1*sin(a),h+.15+1.5*r1),.012,'Plomo',n=3)
    top = h+.14+1.5*r1
    lathe(f,[(top,.95*r1),(top+.03,.95*r1),(top+.35*r1,.7*r1),(top+.62*r1,.28*r1),(top+.8*r1,.06*r1)],'Plomo',12)
    f.tube((0.,0.,top+.75*r1),(0.,0.,top+1.5*r1),.012,'Hierro',n=4)


def la_cerda(rng):
    """The harbour light on the tip of the headland: a white tower at one end of the keeper's house."""
    x, d = cerda_at
    f = Frame('Faro de La Cerda',x,d,suelo(x,d)-.02,-14.)
    f.box(0.,0.,.02,2.3,1.5,.12,'Losa')
    faro(f.child(-.5,0.),.05,1.62,.2,.15)
    f.box(.26,.06,.36,.96,.66,.6,'Cal')
    f.box(.26,.06,.68,1.06,.76,.05,'Sillar')
    f.shape([(-.3,-.35,.7),(.82,-.35,.7),(.82,.47,.7),(-.3,.47,.7),(.02,.06,.96),(.5,.06,.96)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Teja')
    s = f.child(0.,-.27)
    for u in (.02,.52):
        ventana(s,u,.3,.15,.24,rng,1,True,'Sillar',.03)
    panel(s,.27,-.006,.24,.16,.36,'Azul')
    for a,b in (((-1.1,-.7),(1.1,-.7)),((-1.1,.7),(-1.1,-.7)),((1.1,-.7),(1.1,.7))):
        s, l = side(f,a,b)
        s.box(0.,0.,.16,l,.07,.2,'Cal')
    brillo(f,'Faro de La Cerda',(-.5,-.62,.5),6.,.08,'ffd09a',(-.5,0.,1.1),evening=.1,dawn=.2)
    plots.append((x,d,1.5))


def mouro_light(rng):
    """The light of Mouro: a white tower rising from the middle of the round keepers' house."""
    x, d = faro_at
    f = Frame('Faro de Mouro',x,d,suelo(x,d)-.03,-20.)
    lathe(f,[(-.4,.98),(.06,.98)],'Muralla',20)
    lathe(f,[(.05,.8),(.62,.8)],'Cal',20)
    lathe(f,[(.6,.86),(.67,.86)],'Sillar',20)
    lathe(f,[(.66,.84),(.8,.42)],'Plomo',20)
    for k in range(20):
        turn = 18.*k
        s = f.child(0.,0.,0.,turn).child(0.,-.8*cos(pi/20))
        if k == 1:
            panel(s,0.,-.006,.3,.15,.4,'Azul')
            s.box(0.,-.012,.52,.21,.03,.03,'Sillar')
        elif k%2 and sin(radians(turn-20.-90.)) < .2:
            ventana(s,0.,.24,.1,.22,rng,1,k%4 == 1,'Sillar',.024)
    faro(f,.6,2.34,.27,.2)
    for z in (1.15,1.7):
        g = f.child(0.,0.,0.,12.).child(0.,-.262+.03*(z-1.15))
        ventana(g,0.,z,.055,.14,rng,1,True,'Sillar',.018)
    brillo(f,'Faro de Mouro',(1.3,-1.5,.3),34.,.3,'ffe2b8',(0.,0.,1.7),evening=.06,dawn=.16,dusk=.7)
    # A rail along the steps to the landing.
    for i in range(12):
        t = i/11.
        a, b = x+.8+1.6*t, d-.5-.5*t
        z = suelo(a,b)
        g = Frame('Escalera de Mouro',a,b,z+.03,-17.)
        g.box(0.,0.,0.,.18,.34,.08,'Losa')
        if i%3 == 0:
            g.tube((0.,-.18,0.),(0.,-.18,.3),.012,'Blanco',n=3)


def carabela(f, l, paint, rng):
    """One of the old ships drawn up on the shore: a round hull with castles, three masts and furled sails."""
    last = None
    for u,b,keel,top in ((-.5,.5,.16,.42),(-.4,.74,.06,.4),(-.24,.92,.02,.33),(-.05,1.,0.,.26),(.14,.95,.01,.27),(.3,.7,.05,.33),(.42,.36,.12,.38),(.5,.04,.22,.4)):
        r = .15*l*b
        ring = [(0.,keel),(.55*r,keel+.035),(.95*r,keel+.12),(1.02*r,.6*top+.4*keel),(.88*r,top)]
        part = [[(u*l,s*w,z*l) for w,z in ring] for s in (-1,1)]
        if last:
            for k in (0,1):
                for j,tone in enumerate((paint,paint,'Madera','Ocre')):
                    quad = [last[k][j],part[k][j],part[k][j+1],last[k][j+1]]
                    f.face(quad if k == 0 else quad[::-1],tone)
            f.face([(p[0],.94*p[1],p[2]-.03*l) for p in (last[0][-1],part[0][-1],part[1][-1],last[1][-1])],'Madera')
        else:
            f.face(part[0]+part[1][:0:-1],paint)
        last = part
    f.tube((.44*l,0.,.38*l),(.74*l,0.,.56*l),.012*l,'Madera',.006*l,n=5)
    for x,h,yards in ((.28,.92,(.6,.8)),(.02,1.14,(.62,.86,1.02)),(-.32,.8,())):
        f.tube((x*l,0.,.26*l),(x*l,0.,h*l),.014*l,'Madera',.007*l,n=5)
        f.lump(x*l,0.,.78*h*l,.035*l,.035*l,.03*l,'Madera',n=6,bands=2)
        for z in yards:
            w = .2*l*(1.35-.45*z)
            f.tube((x*l,-w,z*l),(x*l,w,z*l),.007*l,'Madera',n=4)
            f.tube((x*l,-.86*w,(z+.018)*l),(x*l,.86*w,(z+.018)*l),.017*l,'Vela',n=5)
        for s in (-1,1):
            f.tube((x*l,0.,.76*h*l),((x-.06)*l,s*.13*l,.28*l),.0035*l,'Hierro',n=3)
            f.tube((x*l,0.,.76*h*l),((x+.03)*l,s*.13*l,.28*l),.0035*l,'Hierro',n=3)
    f.tube((-.46*l,-.02*l,.5*l),(-.18*l,.02*l,.78*l),.007*l,'Madera',n=4)
    f.tube((-.45*l,-.02*l,.52*l),(-.19*l,.02*l,.79*l),.015*l,'Vela',n=5)
    # Oil lamps on the castles and a low, warm wash over the folded sails.
    for x,z in ((-.432,.406),(.36,.348)):
        f.tube((x*l,0.,(z-.061)*l),(x*l,0.,(z+.132)*l),.012*l,'Madera',n=5)
        f.lump(x*l,0.,(z+.116)*l,.024*l,.024*l,.036*l,'Luz de popa',n=6,bands=2)
    brillo(f,'Carabela • velas',(.02*l,-.46*l,.375*l),4.8,.15,'ffbf78',(.05*l,0.,.77*l))
    for u in (-.3,-.05,.2):
        f.box(u*l,0.,.02*l,.03*l,.34*l,.09*l,'Hormigón')


def museo_del_mar(rng):
    """The shore of the little zoo: the pools of the seals and the penguins and three old ships on their cradles."""
    for x,d,turn,l,paint in ((9.35,2.3,64.,1.75,'Roble'),(9.05,4.3,76.,1.65,'Granate'),(8.95,.45,46.,1.6,'Madera')):
        carabela(Frame('Carabelas',x,d,suelo(x,d)+.02,turn),l,paint,rng)
        plots.append((x,d,1.1))
    for x,d,a,b,turn,_,penguins in piscinas:
        z = suelo(x,d)
        f = Frame('Piscinas del zoo',x,d,z,turn)
        ring = [(cos(2*pi*i/22),sin(2*pi*i/22)) for i in range(22)]
        for k,(r,q,h,mat) in enumerate(((1.16,-.5,.2,'Caliza gris'),(1.02,.2,.12,'Hormigón'))):
            f.shape([(a*r*u,b*r*v,w) for w in ((q,h) if k == 0 else (.2,.2)) for u,v in ring],[(i,(i+1)%22,22+(i+1)%22,22+i) for i in range(22)]+([tuple(range(22,44))] if k == 0 else []),mat)
        f.shape([(a*u,b*v,.206) for u,v in ring],[tuple(range(22))],'Piscina')
        for i in range(24):
            t = 2*pi*i/24+rng.uniform(-.1,.1)
            s = rng.uniform(.08,.15)
            f.lump(1.1*a*cos(t),1.1*b*sin(t),.2,s,s,.8*s,rng.choice(('Caliza','Caliza clara','Caliza gris')),rng,n=6)
        for u,v,s in ((.1,.12,.3),(-.35,.1,.2),(.36,-.05,.18)):
            f.lump(u*a,v*b,.2,s,.7*s,.55*s,'Caliza clara',rng,n=7)
        for i in range(7):
            t, r = rng.uniform(0.,2*pi), rng.uniform(.1,.6)
            u, v = r*a*cos(t), r*b*sin(t)
            if penguins:
                f.lump(u,v,.33,.035,.035,.075,'Sombra',n=5,bands=3)
                f.lump(u,v-.018,.32,.025,.025,.055,'Blanco',n=5,bands=2)
            else:
                f.child(u,v,.3,rng.uniform(0.,360.)).lump(0.,0.,0.,.14,.05,.05,'Foca',n=7,bands=3)
        for i in range(9):
            t = pi*(1.02+.12*i)
            persona(f.child(1.42*a*cos(t),1.5*b*sin(t),suelo(*world(f,1.42*a*cos(t),1.5*b*sin(t)))-z+.02,rng.uniform(0.,360.)),rng)
        plots.append((x,d,1.5*a))


def camello():
    """The rock like a resting camel that gives the little beach its name, looking out to sea from the edge of the surf."""
    rng = Random(5)
    f = Frame('Rocas • El Camello',10.3,10.7,mar(10.7)+.05,-10.)
    for x,d,z,a,b,c in ((0.,0.,.22,.72,.33,.3),(-.04,0.,.52,.25,.2,.24),(.6,0.,.36,.16,.13,.25),(.74,0.,.64,.1,.09,.22),(.91,0.,.84,.19,.1,.1),(-.62,.03,.14,.26,.26,.2),(.36,-.27,.06,.34,.14,.14),(-.42,-.25,.05,.3,.14,.13)):
        f.lump(x,d,z,a,b,c,'Caliza' if z > .1 else 'Caliza mojada',rng,n=10,bands=5)


def losa(f, l, w, h, rng, wet=False):
    """A slab broken from a bed of limestone: a flat top, a rough edge and an undercut foot."""
    n = rng.choice((5,6,7))
    turns = [2*pi*(i+rng.uniform(-.26,.26))/n for i in range(n)]
    size = [rng.uniform(.8,1.12) for _ in turns]
    tilt = rng.uniform(-.04,.04), rng.uniform(-.03,.05)
    level = lambda k,z: [(.5*l*k*q*cos(a),.5*w*k*q*sin(a),z+tilt[0]*l*cos(a)+tilt[1]*w*sin(a)) for a,q in zip(turns,size)]
    points = level(.92,-.3*h)+level(1.,.7*h)+level(.94,h)
    edge, top = ('Caliza mojada',rng.choice(('Caliza gris','Caliza mojada'))) if wet else (rng.choice(('Caliza','Caliza','Caliza gris')),rng.choice(('Caliza clara','Caliza clara','Caliza gris')))
    f.shape(points,[(n*j+i,n*j+(i+1)%n,n*j+n+(i+1)%n,n*j+n+i) for j in (0,1) for i in range(n)],edge)
    f.face(points[2*n:],top)


def rocas(rng):
    """Slabs fallen from the beds: at the foot of the cliffs, on their ledges and round Mouro."""
    f = Frame('Rocas')
    for line,step,big in ((lindes[0],1,1.),(lindes[2],1,1.25)):
        for x,d in line[::step].tolist():
            if d > 23. or x > 26. or not abs(lens.see(x,d,mar(d))[0]) < 24.5 or line is lindes[0] and arena(x,d) > .3 or line is lindes[0] and x < 5.4 and d > 9.:
                continue
            crowd = float(bd._noise(np.array([.6*x]),np.array([.6*d]),97)[0])
            for _ in range(0 if crowd < -.25 else 1 if crowd < .1 else 2):
                r, a = abs(rng.gauss(0.,.34))*big, rng.uniform(0.,2*pi)
                u, v = x+r*cos(a), d+r*sin(a)
                inland = fondo(u,v)
                if inland > .5:
                    continue
                wet = inland < .16
                s = rng.uniform(.14,.36)*big*(1.5 if rng.random() < .14 else 1.)
                g = f.child(u,v,max(mar(v)-.02,suelo(u,v)),rng.uniform(0.,360.))
                if rng.random() < .55:
                    g.lump(0.,0.,.1*s,s*rng.uniform(.7,1.),s*rng.uniform(.5,.8),s*rng.uniform(.4,.7),'Caliza mojada' if wet else rng.choice(('Caliza','Caliza gris')),rng,n=6)
                else:
                    losa(g,s*rng.uniform(1.1,1.8),s,s*rng.uniform(.28,.5),rng,wet)


# --- Planting --------------------------------------------------------------------------------

def pino(x, d, h, rng, name, count=8):
    """A maritime pine: a leaning trunk that forks under a broad, layered crown."""
    f = Frame('Troncos de los pinos',x,d,suelo(x,d)-.04,rng.uniform(0.,360.))
    r, lean = h*rng.uniform(.36,.46), rng.uniform(.02,.1)*h
    fork = (lean*.5,0.,.5*h)
    f.tube((0.,0.,0.),fork,.034*h**.8,'Corteza',.024*h**.8,n=6)
    for i in range(3):
        a = 2.09*i+rng.random()
        f.tube(fork,(lean+.5*r*cos(a),.5*r*sin(a),.76*h),.018*h**.8,'Corteza',.009*h**.8,n=4)
    crown = f.child(lean,0.,0.,name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.7*sqrt((i+.2)/count)
        s = r*rng.uniform(.42,.56)
        crown.spray(q*cos(a),q*sin(a),h*(.9-.2*(q/r)**2)+rng.uniform(-.05,.03)*h,s,s,s*.55,'Pino %d'%rng.choice((2,3,3,4)),rng,n=6)
    crown.finish_crown(first)


def tamarisco(x, d, h, rng, name='Crown clusters • tamariscos', z=None):
    """A tamarisk: a crooked stem under a feathery grey-green crown."""
    f = Frame('Troncos de los tamariscos',x,d,(suelo(x,d) if z is None else z)-.02,rng.uniform(0.,360.))
    f.tube((0.,0.,0.),(.1*h,0.,.55*h),.05*h,'Corteza',.03*h,n=4)
    crown = f.child(.1*h,0.,0.,name=name)
    first = len(crown.parts.faces)
    for i in range(4):
        a = 1.57*i+rng.random()
        crown.spray(.2*h*cos(a),.2*h*sin(a),h*rng.uniform(.68,.84),.3*h,.3*h,.24*h,'Tamarindo %d'%rng.choice((2,3,3,4)),rng,n=5)
    crown.finish_crown(first)


def mata(f, x, d, s, rng, family='Mata', tones=(1,4)):
    """One low bush."""
    first = len(f.parts.faces)
    g = f.child(x,d,suelo(x,d)+.2*s)
    g.spray(0.,0.,0.,1.3*s,1.3*s,.8*s,'%s %d'%(family,rng.randint(*tones)),rng,n=5)
    g.finish_crown(first)


def pinares(rng):
    """The pines of the headland: a wood on the west and south, groups on the lawns and the wood at the neck."""
    grove = []
    def plant(x, d, h, name, gap=.7):
        if x > 2.4 and d > 1.5:
            # The tops stay below the sands and the quays of the bay.
            h = min(h,(lens.see(x,d,suelo(x,d))[1]-.4865)*lens.rise/lens.scale(d,-2.))
        if h > .7 and fondo(x,d) > .8 and libre(x,d,.15) and all(hypot(x-a,d-b) > gap for a,b in grove):
            grove.append((x,d))
            pino(x,d,h,rng,name)
            return True
    for x,d,h in ((-8.9,1.4,1.7),(-9.3,2.7,1.8),(-8.,3.7,1.8),(-9.4,-.6,1.5),(-7.3,1.2,1.6),(-7.1,4.9,1.9),(-8.7,5.,1.8),(-9.6,-2.3,1.3),
                  (5.4,2.3,1.5),(6.2,3.1,1.7),(6.8,2.,1.5),(5.7,4.2,1.8),(6.7,4.4,1.7),(5.,5.4,1.7),(6.1,5.5,1.9),(6.9,5.9,1.8),(5.5,6.6,1.9),(6.2,7.1,1.8),(4.7,7.4,1.7),(6.6,.5,1.4),(5.8,1.1,1.3),(8.4,-4.9,1.2)):
        plant(x,d,h,'Pinus pinea • explanada')
    tries = 0
    while len(grove) < 84 and tries < 3000:
        tries += 1
        x, d = (rng.uniform(4.6,9.2),rng.uniform(2.6,13.4)) if rng.random() < .7 else (rng.uniform(-8.5,9.4),rng.uniform(3.6,20.))
        if x+.6*(d-9.) < 2.6-1.2*(d > 10.) and d < 10. and x > -5.:
            continue                          # hidden behind the palace
        if arena(x,d) > .5 and fondo(x,d) < 2.2:
            continue
        plant(x,d,rng.uniform(1.3,1.9),'Pinus pinea • pinar',.78)
    print('PINES',len(grove),'of them right of the palace',sum(x > 3. for x,_ in grove),flush=True)
    for x,d,h in ((4.1,-5.9,.8),(5.2,-5.6,.85),(3.2,-6.6,.75),(-3.3,-6.9,.8),(-6.1,-6.2,.85),(-7.,-5.7,.8),(7.9,-4.4,.8),(8.4,-1.2,.8),(6.9,-1.9,.85),(8.2,5.6,.9)):
        if libre(x,d,.1):
            tamarisco(x,d,h,rng)
    f = Frame('Crown clusters • matorral')
    n = 0
    for _ in range(6000):
        if n > 130:
            break
        x, d = rng.uniform(-11.,10.4), rng.uniform(-9.,14.)
        inland = fondo(x,d)
        if not .9 < inland < 2.6 or not libre(x,d,.1) or arena(x,d) > .3 or float(bd._fractal(np.array([.62*x+.2*d]),np.array([.8*d]),33,5,.62)[0]) < -.05:
            continue
        n += 1
        for _ in range(rng.choice((1,2,3))):
            a, b = x+rng.gauss(0.,.25), d+rng.gauss(0.,.2)
            if fondo(a,b) > .7:
                mata(f,a,b,rng.uniform(.1,.2),rng)


# --- The city --------------------------------------------------------------------------------

ribera = curve(costa,.3)


def tramo(a, b):
    """The part of the shore between the places nearest to two points."""
    i, j = sorted(min(range(len(ribera)),key=lambda k: hypot(ribera[k][0]-x,ribera[k][1]-d)) for x,d in (a,b))
    return ribera[i:j+1]


def lejos(d):
    """How much smaller things are drawn in the distance than on the headland."""
    return float(np.interp(d,(8.,24.,50.,90.),(1.,.86,.62,.42)))


def arco(f, x, z, w, h, glass, trim='Sillar claro', t=.03, n=8):
    """A round-headed opening that springs at height h over its sill."""
    line = [(x-w*.5,z)]+[(x-w*.5*cos(pi*i/n),z+h+w*.5*sin(pi*i/n)) for i in range(n+1)]+[(x+w*.5,z)]
    f.face([(u,-.006,v) for u,v in reversed(line)],glass)
    points, faces = [], []
    for i,(u,v) in enumerate(line):
        a, b = line[max(0,i-1)], line[min(len(line)-1,i+1)]
        p, q = b[0]-a[0], b[1]-a[1]
        s = t/max(1e-5,hypot(p,q))
        points += [(u-q*s*e,-.004-.03*k,v+p*s*e) for e,k in ((0.,0.),(0.,1.),(1.,1.),(1.,0.))]
        if i:
            k = 4*(i-1)
            faces += [(k+j,k+j+1,k+j+5,k+j+4) for j in range(3)]
    f.shape(points,faces,trim)


def bloque(f, x, d, w, l, z0, z1, mat, bays, floors, rng, side_bays=0, lit=.4, trim='Cal', wide=.5, tall=.56, roof=None):
    """A plain building with rows of windows on its front and on its left end."""
    f.box(x,d,(z0+z1)*.5,w,l,z1-z0,mat)
    if roof:
        f.box(x,d,z1+.02,w+.05,l+.05,.04,roof)
    storey = (z1-z0)/floors
    for g,span,n in ((f.child(x,d-l*.5),w,bays),(f.child(x-w*.5,d,0.,-90.),l,side_bays)):
        for i in range(n):
            for j in range(floors):
                u, z, p = (i+.5-n*.5)*span/n, z0+(j+.52)*storey, span/n
                panel(g,u,-.006,z,wide*p,tall*storey,vidrio(rng,rng.random() < lit))


def cupula(f, x, d, z, r, mat, trim='Cal', h=1.15):
    """A small ribbed dome with its lantern."""
    g = f.child(x,d,z)
    lathe(g,[(0.,1.08*r),(.12*r,1.08*r),(.12*r,.98*r),(.12*r+.42*h*r,.86*r),(.12*r+.74*h*r,.56*r),(.12*r+.95*h*r,.24*r)],mat,12)
    lathe(g,[(.1*r+.95*h*r,.22*r),(.12*r+1.22*h*r,.2*r),(.12*r+1.5*h*r,.03*r)],trim,8)
    g.tube((0.,0.,1.45*h*r),(0.,0.,2.1*h*r),.03*r,'Plomo',.01*r,n=4)


def casino(rng):
    """The white casino of El Sardinero with its stairway and its two domed turrets."""
    x, d = 9.,20.6
    z = suelo(x,d)
    f = Frame('Gran Casino',x,d,z,30.)
    f.box(0.,0.,-.15,2.9,1.62,1.,'Sillar')
    f.box(0.,-1.12,-.3,1.74,.66,.6,'Sillar')
    f.box(0.,.1,.78,2.62,1.3,.9,'Cal')
    f.box(0.,-.18,.86,1.36,1.1,1.06,'Cal')
    for lift,w,l,y,h in ((1.22,2.72,1.4,.1,.06),(1.38,1.46,1.2,-.18,.07)):
        f.box(0.,y,lift,w,l,h,'Sillar claro')
    g = f.child(0.,-.73)
    for i in range(3):
        arco(g,(i-1)*.42,.42,.28,.5,vidrio(rng,True),'Sillar claro',.03)
    for i in range(4):
        u = (i-1.5)*.42
        g.tube((u,-.05,.38),(u,-.05,1.3),.032,'Cal',.028,n=8)
    for s in (-1,1):
        g = f.child(s*.86,-.55)
        for i in range(2):
            arco(g,(i-.5)*.2 if s < 0 else (i-.5)*.2,.44,.12,.42,vidrio(rng,True),'Sillar claro',.02)
        t = f.child(s*1.16,-.5)
        t.box(0.,0.,.86,.44,.44,1.12,'Cal')
        t.box(0.,0.,1.42,.52,.52,.06,'Sillar claro')
        for turn in (-90.,0.):
            w = t.child(0.,0.,0.,turn).child(0.,-.22)
            arco(w,0.,.46,.15,.34,vidrio(rng,True),'Sillar claro',.02)
            arco(w,0.,1.08,.12,.1,vidrio(rng,True),'Sillar claro',.018)
        lathe(t,[(1.44,.2),(1.62,.2)],'Cal',10)
        for k in range(6):
            a = 2*pi*k/6
            t.box(.2*cos(a),.2*sin(a),1.53,.05,.05,.14,'Vidrio 5')
        cupula(t,0.,0.,1.62,.22,'Cobre verde')
    balaustrada(f,(-.66,-.74),(.66,-.74),1.42,.13,'Cal',.07)
    e = f.child(-1.31,.1,0.,-90.)
    for i in range(4):
        arco(e,(i-1.5)*.26,.44,.13,.42,vidrio(rng,True),'Sillar claro',.02)
    for k in range(5):
        f.box(0.,-.98-.07*(4-k),.02+.07*k,1.3+.12*(4-k),.42,.07,'Sillar claro')
    brillo(f,'Casino',(0.,-1.9,.5),9.,.25,'ffd39c',(0.,-.6,1.),evening=.08,dawn=.12)
    plots.append((x,d,1.9))


def hotel_real(rng):
    """The white grand hotel on its hill above the beaches of the bay."""
    x, d = 10.9,32.4
    f = Frame('Hotel Real',x,d,suelo(x,d)-.05,10.)
    bloque(f,0.,0.,2.7,.9,-.3,1.3,'Cal',11,5,rng,3,.45,wide=.46,roof='Sillar claro')
    def mansarda(x, d, w, l, z, h):
        a, b, c, e = w*.5+.03, l*.5+.03, w*.5-.1, l*.5-.12
        f.shape([(x+u*p,d+v*q,y) for y,p,q in ((z,a,b),(z+h,c,e)) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Pizarra')
    mansarda(0.,0.,2.6,.86,1.34,.26)
    for s in (-1,1):
        bloque(f,s*1.16,-.14,.56,1.06,-.3,1.42,'Cal',2,5,rng,3,.45,roof='Sillar claro')
        mansarda(s*1.16,-.14,.56,1.06,1.46,.36)
    bloque(f,0.,-.1,.74,1.,-.3,1.46,'Cal',3,5,rng,0,.6,roof='Sillar claro')
    f.box(0.,-.82,-.1,2.9,.6,.26,'Sillar')
    balaustrada(f,(-1.45,-1.1),(1.45,-1.1),.03,.12,'Cal',.1)
    plots.append((x,d,1.8))


def festivales(rng):
    """The festival palace: a block between four corner towers under green copper, with a great pane towards the bay."""
    x, d = 7.75,34.6
    f = Frame('Palacio de Festivales',x,d,suelo(x,d)-.05,-40.)
    f.box(0.,0.,.5,1.7,1.5,1.1,'Marfil')
    for i in range(6):
        f.box(0.,0.,.12+.16*i,1.716,1.516,.035,'Caliza')
    for u in (-.82,.82):
        for v in (-.72,.72):
            f.box(u,v,.68,.42,.42,1.44,'Marfil')
            f.box(u,v,1.42,.46,.46,.08,'Cobre verde')
            lathe(f.child(u,v),[(1.46,.31),(1.74,.05)],'Cobre verde',4)
    f.shape([(-.62,-.76,1.04),(.62,-.76,1.04),(.62,.76,1.04),(-.62,.76,1.04),(-.5,-.4,1.3),(.5,-.4,1.3),(.5,.5,1.3),(-.5,.5,1.3)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Cobre verde')
    f.shape([(-.3,-.775,.12),(.3,-.775,.12),(.5,-.775,.92),(-.5,-.775,.92)],[(0,1,2,3)],'Cristal del teatro')
    for i in range(5):
        u = (i-2)*.17
        f.beam((.62*u,-.785,.12),(u*1.02,-.785,.92),.014,.012,'Blanco')
    for z in (.3,.5,.72):
        w = .3+.2*(z-.12)/.8
        f.box(0.,-.785,z,2.*w,.012,.012,'Blanco')
    f.box(0.,-1.05,.02,2.1,.7,.16,'Losa')
    plots.append((x,d,1.5))


def centro_botin():
    """The arts centre on its stilts over the water: two rounded shells of pearly discs, split by a gap for the light."""
    x, d = 6.7,54.6
    f = Frame('Centro Botín',x,d,mar(d),norte)
    k = 1.1
    def shell(u, w, deep, z0, z1):
        """A long body with a rounded section, open at the end over the bay."""
        n, h, ring = 9, z1-z0, []
        for i in range(n+1):
            a = pi*i/n
            ring.append((u-cos(a)*w*.5*(1. if abs(cos(a)) > .98 else 1.),z0+h*.42+sin(a)*h*.58))
        for i in range(1,n):
            a = pi*i/n
            ring.append((u+cos(a)*w*.5,z0+h*.42-sin(a)*h*.42))
        m = len(ring)
        rows = [(-deep*.5,1.),(deep*.36,1.),(deep*.5,.84)]
        points = [(u+(p-u)*q,y,z0+h*.45+(z-z0-h*.45)*q) for y,q in rows for p,z in ring]
        f.shape(points,[(m*j+i,m*j+(i+1)%m,m*j+m+(i+1)%m,m*j+m+i) for j in (0,1) for i in range(m)]+[tuple(range(2*m,3*m))],'Nácar')
        # The glass wall stands a little behind the rim.
        f.face([(u+(p-u)*.9,-deep*.5+.05,z0+h*.45+(z-z0-h*.45)*.88) for p,z in ring],'Vidriera')
        for i in range(1,6):
            c = u+(i/6-.47)*w*.84
            q = sqrt(max(0.,1.-((c-u)/(w*.45))**2))
            f.tube((c,-deep*.5+.045,z0+h*.42-.36*h*q),(c,-deep*.5+.045,z0+h*.42+.5*h*q),.009,'Blanco',n=3)
        f.tube((u-.43*w,-deep*.5+.04,z0+.46*h),(u+.43*w,-deep*.5+.04,z0+.46*h),.014,'Blanco',n=3)
        for i in range(m):
            (a,b), (c,e) = ring[i], ring[(i+1)%m]
            f.face([(a,-deep*.5,b),(c,-deep*.5,e),(u+(c-u)*.9,-deep*.5+.04,z0+h*.45+(e-z0-h*.45)*.88),(u+(a-u)*.9,-deep*.5+.04,z0+h*.45+(b-z0-h*.45)*.88)],'Cal')
        for v in (-.38,-.12,.14,.38):
            for s in (-.32,.32):
                f.tube((u+s*w,v*deep,-.2),(u+s*w,v*deep,z0+.1),.022,'Blanco',n=5)
    shell(-.62*k,1.02*k,1.7*k,.34*k,1.02*k)
    shell(.62*k,1.22*k,2.05*k,.34*k,1.2*k)
    for i in range(6):
        f.box(0.,-.7+.24*i,.5+.05*i,.2,.16,.02,'Acero')
    plots.append((x,d,1.7))


def galerias(rng):
    """The tall houses over the little harbour, their fronts glazed with white bays, and the arch of the bank beyond them."""
    a, b = (7.95,49.95), (11.05,45.8)
    f = Frame('Casas de Puertochico',0.,0.,0.)
    row, total = side(f,a,b)
    u = -total*.5
    while u < total*.5-.4:
        w = min(rng.uniform(.74,.94),total*.5-u)
        x, d = world(row,u+w*.5,.45)
        g = row.child(u+w*.5,0.,suelo(x,d)-.05)
        u += w+.004
        h, floors = rng.uniform(1.08,1.36), 5
        g.box(0.,.45,h*.5,w-.01,.9,h,rng.choice(('Marfil','Cal','Sillar','Ocre')))
        g.box(0.,.45,h+.02,w+.02,.94,.05,'Sillar claro')
        g.shape([(-w*.5,0.,h+.04),(w*.5,0.,h+.04),(w*.5,.9,h+.04),(-w*.5,.9,h+.04),(-w*.42,.24,h+.21),(w*.42,.24,h+.21),(w*.42,.66,h+.21),(-w*.42,.66,h+.21)],
                [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],rng.choice(('Pizarra','Teja','Teja')))
        storey = h/(floors+.15)
        for i in range(3):
            arco(g,(i-1)*w*.31,.03,.17*w,.5*storey,vidrio(rng,True),'Sillar claro',.014,6)
        # Bays of white joinery, glazed from side to side.
        for c,bw in ((-.26,.4),(.26,.4)) if rng.random() < .6 else ((0.,.86),):
            tall = h-storey*1.18
            g.box(c*w,-.045,storey*1.1+tall*.5,bw*w,.09,tall,'Blanco')
            m = max(3,round(bw*w/.085))
            for j in range(1,floors):
                for i in range(m):
                    panel(g,c*w+(i+.5-m*.5)*bw*w/m*.96,-.096,storey*(j+.62),.74*bw*w/m,.6*storey,vidrio(rng))
    # The bank: two wings joined by a tall arch with figures on top, seen from behind.
    x, d = 10.2,58.6
    f = Frame('El arco del banco',x,d,suelo(x,d)-.05,norte)
    for s in (-1,1):
        bloque(f,s*.86,0.,.94,1.1,0.,1.92,'Marfil',5,7,rng,4 if s < 0 else 0,.4,roof='Sillar claro')
    n = 8
    ring = [(-.39,.3)]+[(-.39*cos(pi*i/n),1.2+.39*sin(pi*i/n)) for i in range(n+1)]+[(.39,.3)]
    for (a,b),(c,e) in zip(ring,ring[1:]):
        for y in (-.53,.53):
            face = [(a,y,b),(c,y,e),(c,y,1.76),(a,y,1.76)]
            f.face(face if y < 0 else face[::-1],'Marfil')
        f.face([(a,-.53,b),(a,.53,b),(c,.53,e),(c,-.53,e)],'Sillar')
    f.box(0.,0.,1.8,.86,1.08,.1,'Marfil')
    f.box(0.,0.,2.,2.66,1.16,.09,'Sillar claro')
    f.box(0.,0.,2.12,.7,.7,.16,'Marfil')
    for u in (-1.15,-.42,.42,1.15):
        f.lump(u,-.42,2.16,.06,.06,.14,'Plomo',n=6,bands=3)
    plots.append((x,d,1.5))


def catedral(rng):
    """The cathedral on its hill: a plain Gothic hall, a low lantern over the crossing and the square tower like a keep."""
    x, d = 11.6,66.4
    f = Frame('Catedral',x,d,suelo(x,d)-.05,norte-24.)
    f.box(0.,0.,.62,2.4,.86,1.24,'Sillar')
    f.box(-.1,.02,.32,2.7,1.5,.64,'Sillar')
    f.shape([(-1.26,-.5,1.22),(1.26,-.5,1.22),(1.26,.5,1.22),(-1.26,.5,1.22),(-1.26,0.,1.56),(1.26,0.,1.56)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],'Teja')
    f.shape([(-1.5,-.8,.64),(1.3,-.8,.64),(1.3,-.42,.86),(-1.5,-.42,.86)],[(0,1,2,3)],'Teja')
    for i in range(6):
        u = -1.02+.41*i
        f.box(u,-.47,.7,.07,.14,1.1,'Sillar claro')
        if i < 5:
            arco(f.child(0.,-.43),u+.2,.86,.14,.2,vidrio(rng),'Sillar claro',.02,6)
            arco(f.child(0.,-.73),u+.2,.2,.15,.2,vidrio(rng),'Sillar claro',.02,6)
    lathe(f.child(-.42,0.),[(1.2,.42),(1.92,.42),(1.92,.48),(1.98,.48),(2.16,.06)],'Sillar',8)
    t = f.child(1.02,-.5)
    t.box(0.,0.,1.24,.76,.76,2.5,'Sillar')
    for z in (1.1,1.8,2.46):
        t.box(0.,0.,z,.83,.83,.06,'Sillar claro')
    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
        t.box(.36*u,.36*v,1.24,.09,.09,2.42,'Sillar claro')
    lathe(t,[(2.49,.6),(2.68,.05)],'Teja',4)
    for turn in (-90.,0.):
        g = t.child(0.,0.,0.,turn).child(0.,-.38)
        for u in (-.17,.17):
            arco(g,u,1.96,.17,.22,'Sombra','Sillar claro',.025,6)
    brillo(f,'Catedral',(1.7,-2.6,1.),16.,.3,'ffcf96',(.9,-.5,1.7),dawn=.12,evening=.03)
    plots.append((x,d,1.5))


def puertochico(rng):
    """The little harbour of the fishing quarter, now full of yachts."""
    f = Frame('Puertochico')
    for x,d,turn,l in ((7.9,44.,-53.,2.7),(9.1,44.9,-53.,2.4)):
        g = f.child(x,d,mar(d),turn)
        slope = sin(radians(turn))*(mar(d+.5*l)-mar(d-.5*l))/l
        for i in range(6):
            u = (i-2.5)*l/6
            g.child(u,0.,slope*u).box(0.,0.,.05,l/6+.01,.1,.05,'Madera')
            for s in (-1,1):
                amarrado(g.child(u,s*.28,slope*u+.02,90.*s),rng.uniform(.34,.46),rng)


def amarrado(f, l, rng, sail=True):
    """A yacht at its berth, sails furled. Few faces, there are many of them."""
    prism(f,[(-.5*l,-.13*l),(.12*l,-.15*l),(.36*l,-.09*l),(.52*l,0.),(.36*l,.09*l),(.12*l,.15*l),(-.5*l,.13*l)],-.02*l,.13*l,rng.choice(('Blanco','Blanco','Blanco','Azul marino')),'Blanco')
    f.box(-.02*l,0.,.16*l,.4*l,.17*l,.07*l,'Blanco')
    f.box(-.02*l,0.,.165*l,.34*l,.176*l,.03*l,'Cristal oscuro')
    if sail:
        h = l*rng.uniform(1.2,1.45)
        f.tube((.08*l,0.,.13*l),(.08*l,0.,h),.014*l,'Acero',.008*l,n=3)
        f.tube((.08*l,0.,.27*l),(-.38*l,0.,.28*l),.028*l,rng.choice(('Azul marino','Azul','Verde','Rojo')),n=4)


def sombrilla(f, x, d, z, r, tone, tilt=0.):
    f.tube((x,d,z),(x+tilt*r,d,z+1.5*r),.05*r,'Blanco',n=3)
    f.shape([(x+tilt*r,d,z+1.75*r)]+[(x+tilt*r+r*cos(pi*i/4),d+r*sin(pi*i/4),z+1.2*r-tilt*r*cos(pi*i/4)*.5) for i in range(8)],[(0,1+i,1+(i+1)%8) for i in range(8)],tone)


def playas(rng):
    """Parasols and bathers on the sands, and the walk with its white balustrade above El Sardinero."""
    f, g = Frame('Sombrillas'), Frame('Bañistas')
    for a,b,n,wide in (((11.5,15.9),(18.6,21.7),92,2.5),((21.4,23.4),(34.,29.8),64,2.5),((8.1,13.2),(10.3,13.9),16,1.5),((.6,19.8),(5.4,29.4),46,1.5)):
        line = tramo(a,b)
        for _ in range(n):
            p, r = rng.choice(line), rng.uniform(.75,wide-.1)
            x, d = beside(p,-r)
            if arena(x,d) < .8 or abs(lens.see(x,d,mar(d))[0]) > 24.:
                continue
            k = lejos(d)
            sombrilla(f,x,d,suelo(x,d),.2*k,rng.choice(('Rojo','Blanco','Azul','Amarillo','Naranja','Turquesa','Verde','Rosa')),rng.uniform(-.25,.25))
            if rng.random() < .8:
                u, v = x+rng.uniform(.15,.4)*k, d+rng.uniform(-.3,.3)*k
                if rng.random() < .5:
                    persona(g.child(u,v,suelo(u,v),rng.uniform(0.,360.)),rng,.27*k)
                else:
                    g.child(u,v,suelo(u,v)+.02,rng.uniform(0.,360.)).box(0.,0.,0.,.3*k,.13*k,.02,rng.choice(('Rojo','Azul','Amarillo','Blanco','Verde')))
    # The walk with its white balustrade runs on behind the point of Piquío, and behind it the avenue.
    w = Frame('Paseo del Sardinero')
    line = curve([(11.2,15.),(11.5,16.2),(12.25,17.9),(13.85,19.8),(16.,21.15),(18.2,22.2),(20.2,23.6),(22.1,25.4),(24.2,27.5),(27.2,28.85),(31.,29.25),(36.,30.05)],.3)
    cinta(w,line,-3.62,-2.86,.05,'Losa',3)
    avenue = [p for p in line if p[0] > 13.4]
    cinta(w,avenue,-5.7,-4.9,.05,'Asfalto',3)
    for a,b in ((-4.9,-4.82),(-5.78,-5.7)):
        cinta(w,avenue,a,b,.075,'Losa',1)
    for i in range(2,len(avenue)-2,4):
        cinta(w,avenue[i:i+3],-5.315,-5.285,.058,'Blanco',1)
    for i in range(0,len(line)-4,4):
        if 17.6 < line[i][0] < 21.8:
            continue
        a, b = beside(line[i],-2.78), beside(line[i+4],-2.78)
        z = .5*(suelo(*beside(line[i],-3.1))+suelo(*beside(line[i+4],-3.1)))
        s, l = side(w,b,a,z)
        s.box(0.,0.,-.3,l+.01,.12,.8,'Sillar')
        for u in range(round(l/.12)):
            s.box((u+.5)*l/round(l/.12)-l*.5,0.,.17,.035,.035,.14,'Blanco')
        s.box(0.,0.,.26,l+.01,.08,.035,'Blanco')
        if i%8 == 0:
            farola(*beside(line[i],-3.05))
        tamarisco(*beside(line[i+2],-4.25),rng.uniform(.62,.8),rng,'Crown clusters • Sardinero')
    for _ in range(34):
        p = rng.choice(line)
        x, d = beside(p,-rng.uniform(2.98,3.5))
        persona(Frame('Paseantes',x,d,suelo(x,d)+.06,rng.uniform(0.,360.)),rng,.25)
    for i in range(6,len(avenue)-4,7):
        x, d = beside(avenue[i],-5.13 if i%2 else -5.47)
        coche(Frame('Coches',x,d,suelo(x,d)+.06,degrees(avenue[i][2])+(0. if i%2 else 180.)),rng,i in (13,34))


def coche(f, rng, bus=False):
    """A small car, or one of the blue buses of the city."""
    l, w, h = (.82,.22,.26) if bus else (.4,.18,.09)
    paint = 'Azul' if bus else rng.choice(('Blanco','Gris','Rojo','Azul marino','Celeste','Granate','Blanco'))
    f.box(0.,0.,.05+h*.5,l,w,h,paint)
    if bus:
        f.box(0.,0.,.22,l+.006,w+.006,.09,'Cristal oscuro')
        f.box(0.,0.,.32,l*.96,w*.92,.02,'Blanco')
    else:
        f.shape([(u*l,v*w,z) for z,a,b,c in ((.14,-.36,.26,.46),(.205,-.26,.12,.38)) for u,v in ((a,-c),(b,-c),(b,c),(a,c))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Cristal oscuro')
        f.face([(u*l,v*w,.206) for u,v in ((-.26,-.38),(.12,-.38),(.12,.38),(-.26,.38))],paint)
    for u in (-.32,.32):
        for v in (-1,1):
            f.tube((u*l,v*w*.36,.045),(u*l,v*w*.52,.045),.045,'Goma',n=7)


def piquio(rng):
    """The gardens on the point between the two beaches."""
    f = Frame('Jardines de Piquío')
    line = tramo((18.3,21.7),(21.2,22.7))
    for p,q in zip(line[::3],line[3::3]):
        a, b = beside(p,-.7), beside(q,-.7)
        z = max(suelo(*a),suelo(*b))
        s, l = side(f,b,a,z)
        s.box(0.,0.,-.05,l+.01,.1,.3,'Sillar')
        s.box(0.,0.,.24,l+.01,.07,.03,'Blanco')
        for u in range(round(l/.12)):
            s.box((u+.5)*l/round(l/.12)-l*.5,0.,.16,.035,.035,.14,'Blanco')
    for x,d,h in ((18.9,23.1,.95),(19.9,22.8,.9),(20.6,23.9,1.),(19.3,24.2,1.05)):
        tamarisco(x,d,h,rng,'Crown clusters • Piquío')
        plots.append((x,d,.5))


def en_ciudad(x, d):
    """Where houses may stand: behind the quays and the beaches, not on the headland, and only a village at the root of El Puntal."""
    inland = fondo(x,d)
    if x < -8. and d < 50.:
        return x < -21.5 and inland > 1.6
    if d < 17.4 or abs(x) > 46. or x < 7.6 and d < 24.:
        return False
    return inland > (1.5 if d > 33. and x < 16. else 6.1 if x > 9.4 and d < 40. else 1.9+1.4*arena(x,d))


def ciudad(rng):
    casino(rng)
    hotel_real(rng)
    festivales(rng)
    centro_botin()
    galerias(rng)
    catedral(rng)
    puertochico(rng)
    t = bd.City('Santander',1755,near=17.,far=offing,top=skyline,level=mar(17.),turn=.52,shrink=.36,cell=(4.6,3.7),storey=.27,pitch=.23,street=.34,haze=(.03,.42),start=17.)
    t.ground = lambda x,d: suelo(x,d)+.03
    spark = t.spark
    t.spark = lambda x,d,*rest: spark(x,d,*rest) if d > 44. else None          # nearer lamps stand on posts
    t.put(bd.stadium(4.,3.2,.72,tone='e6e2da',roof='2f8c5c',masts=4),19.4,34.,.3,name='Campos de Sport',flood=.25)
    for x,d,r in plots:
        t.reserve(x,d,1.75*r,1.75*r,0.)
    t.reserve(9.85,48.2,5.6,1.9,-.93)
    t.reserve(8.6,47.2,5.4,1.4,-.93)
    def kinds(x, d):
        if x < -8. and d < 50.:
            return 'villas'
        n = float(bd._noise(np.array([.17*x]),np.array([.2*d]),77)[0])
        if d > 78. and x < 9.5:
            return 'industry'
        if d < 27. or x < 11.6 and d < 47.:
            return 'villas' if n < .5 or x < 10. else 'quarter'
        if x > 15. and n > .18:
            return 'estate'
        return 'park' if n < -.52 else 'quarter'
    t.fill(kinds,walls=('f7f1e4','f1e6d0','ead6b4','e6c79c','dcb48c','efe9de','d8c8ae'),roofs=('b85c3c','a9523a','c46c46','9c4c36','6b7180'),roof=('hip','hip','flat','mansard'),
           floors=(4,5,5,6,7),slabs=(7,8,10,12),where=en_ciudad,fit=True,lamps=4,lit=.42,leafy=1.1,pines=.25,trees=('4a7040','5f8747','7b9c50','3f6340'),lawn='86a857',paving='c4b9a2')
    t.stats()
    return t


def puerto():
    """Cranes and sheds of the port at the head of the bay."""
    for x,d,turn in ((.9,89.4,.2),(2.2,88.4,.2),(3.4,87.4,.2)):
        bd.put(bd.crane(1.7,'harbour',tone='3c6e8f'),'Puerto de Raos',x,d,suelo(x,d),turn,haze=.4)


def el_puntal(rng):
    """The long bar of sand across the bay: dunes, a wood towards Somo and boats at anchor in its lee."""
    for _ in range(46):
        x = rng.uniform(-34.,-17.)
        d = float(np.interp(x,(-34.,-27.,-17.),(29.,30.,30.)))+rng.uniform(-5.,4.)
        if fondo(x,d) > 2.2 and abs(lens.see(x,d,mar(d))[0]) < 24.5:
            pino(x,d,rng.uniform(.8,1.2),rng,'Pinus pinea • Somo',4)
    f = Frame('Fondeadero del Puntal')
    for _ in range(26):
        x, d = rng.uniform(-23.,-10.5), rng.uniform(34.5,41.)
        if fondo(x,d) < -.7:
            amarrado(f.child(x,d,mar(d)+.02,rng.uniform(130.,160.)),rng.uniform(.4,.6),rng,rng.random() < .7)
    for _ in range(16):
        x, d = rng.uniform(-24.,-9.6), rng.uniform(17.,30.)
        if -1.8 < fondo(x,d) < -.6:
            amarrado(f.child(x,d,mar(d)+.02,rng.uniform(130.,160.)),rng.uniform(.36,.5),rng,rng.random() < .4)
    s = Frame('Sombrillas')
    for _ in range(26):
        x, d = rng.uniform(-22.,-9.4), rng.uniform(22.,32.)
        if .4 < fondo(x,d) < 1.4:
            sombrilla(s,x,d,suelo(x,d),.17,rng.choice(('Rojo','Blanco','Azul','Amarillo','Verde')))


# --- Boats -----------------------------------------------------------------------------------

def casco(f, l, beam, paint, stripe, sheer=1., transom=False, deck='Madera'):
    """Swept hull along x with a sheer stripe, a gunwale and an inboard side."""
    last = None
    for u,b,h in ((-.49,.72 if transom else .3,.97),(-.4,.9 if transom else .66,.87),(-.2,.99,.8),(0.,1.,.76),
                  (.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.72,-.035*l),(.95,.4*top),(1.02,.88*top),(1.05,top),(.9,top),(.86,.76*top))
        flanks = [[((u*.98 if j < 2 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,part in enumerate(flanks):
                for j,tone in enumerate(('Quilla',paint,paint,stripe,stripe,'Madera')):
                    quad = [last[k][j],part[j],part[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],paint)
        last = flanks


def vela(f, a, b, c, belly, mat, n=4, stripe=None):
    """A bellied triangular sail between tack a, clew b and head c."""
    rows = []
    for j in range(n+2):
        t, row = j/(n+1.), []
        for i in range(n+1):
            u = i/n
            q = sin(pi*u)*(1.-t)*sin(pi*min(1.,.3+.7*t))
            row.append(tuple(a[k]+(b[k]-a[k])*u*(1.-t)+(c[k]-a[k])*t+belly[k]*q for k in range(3)))
        rows.append(row)
    for j,(low,up) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            f.face([low[i],low[i+1],up[i+1],up[i]],stripe if stripe and j == 1 else mat)


def tripulante(f, x, d, z, l, tone):
    f.tube((x,d,z),(x,d-.01*l,z+.075*l),.026*l,tone,.031*l,n=5)
    f.lump(x,d-.01*l,z+.1*l,.02*l,.02*l,.024*l,'Piel',n=5,bands=2)
    f.tube((x,d-.01*l,z+.105*l),(x,d-.01*l,z+.125*l),.022*l,'Blanco',.012*l,n=5)


def velero(f, l, band, wind=1., spinnaker=None, *, regatta=False):
    """A racing dinghy with its crew sitting out."""
    casco(f,l,.29*l,'Blanco',band,.72,True)
    m = 1.36*l
    f.tube((.08*l,0.,.08*l),(.05*l,.05*l*wind,m),.011*l,'Acero',.006*l,n=4)
    f.tube((.08*l,0.,.2*l),(-.4*l,.08*l*wind,.22*l),.012*l,'Acero',n=4)
    vela(f,(.06*l,0.,.23*l),(-.39*l,.09*l*wind,.24*l),(.045*l,.05*l*wind,.99*m),(0.,.1*l*wind,0.),'Vela',4,band)
    crew = {'Rojo':'Azul marino','Azul':'Naranja','Verde':'Rojo'}.get(band,'Amarillo')
    for x in (-.3,-.17):
        tripulante(f,x*l,-.12*l*wind,.12*l,l,crew)
    if regatta:
        # The burgee has the white over red of Cantabria. Let it stream with the
        # prevailing wind on both legs of the course, clear of the head of the sail.
        tip = (.05*l,.05*l*wind,m)
        f.tube(tip,(tip[0],tip[1],m+.113*l),.006*l,'Acero',n=4)
        for z,cloth in ((.107,'Blanco'),(.013,'Rojo')):
            f.face([(tip[0],tip[1],m+.06*l),(tip[0],tip[1],m+z*l),
                    (tip[0]-.19*l*wind,tip[1]+.052*l*wind,m+.047*l)],cloth)
        f.lump(*tip,.016*l,.016*l,.019*l,'Luz de popa',n=5,bands=2)
        f.lump(-.465*l,0.,.144*l,.019*l,.021*l,.019*l,'Luz de popa',n=5,bands=2)
        for s,tone in ((1,'Luz roja'),(-1,'Luz verde')):
            f.lump(.315*l,s*.091*l,.135*l,.018*l,.018*l,.018*l,tone,n=5,bands=2)
        brillo(f,'Regata • cubierta',(-.095*l,-.035*l,.208*l),1.33*l,.066,'ffdda1',
               (.05*l,0.,.72*l),evening=.04)
    if not spinnaker:
        vela(f,(.5*l,0.,.14*l),(.02*l,.13*l*wind,.2*l),(.09*l,.04*l*wind,.9*m),(0.,.09*l*wind,0.),'Vela',4)
        return
    rows = []
    for j in range(8):
        t = j/7.
        w = .36*l*(1.-.9*t**2.2)
        rows.append([(.42*l+.34*l*sin(pi*(.12+.72*t))*cos(1.35*u)-.28*l*t*t,wind*(.1*l+w*sin(1.35*u)),.28*l+(.89*m-.28*l)*t) for u in (-1.,-.66,-.33,0.,.33,.66,1.)])
    for j,(low,up) in enumerate(zip(rows,rows[1:])):
        for i in range(6):
            if band == 'Verde':
                stripe = j in (1,4)
            elif band == 'Azul marino':
                stripe = (j-i//2)%5 in (1,2)
            else:
                stripe = (i in (2,3)) != (j > 4)
            f.face([low[i],low[i+1],up[i+1],up[i]],spinnaker[0] if stripe else spinnaker[1])
    tack, clew = sorted((rows[0][0],rows[0][-1]),key=lambda p: abs(p[1]))
    f.tube((.09*l,0.,.22*l),tack,.008*l,'Acero',n=4)
    f.tube(clew,(-.42*l,.06*l*wind,.13*l),.004*l,'Hierro',n=3)


def lancha_de_pasaje(rng):
    """The little wooden boat that crosses the bay: a white hull with a green band, benches under a long roof and a flag astern."""
    x, d, turn, l = lancha
    f = Frame('Lancha de pasaje',x,d,mar(d)+.02,turn)
    casco(f,l,.3*l,'Blanco','Verde',1.12,True)
    for s in (-1,1):
        f.box(-.03*l,s*.115*l,.155*l,.62*l,.012*l,.075*l,'Madera')
        for i in range(8):
            f.tube(((-.33+.09*i)*l,s*.118*l,.15*l),((-.33+.09*i)*l,s*.112*l,.34*l),.0055*l,'Blanco',n=4)
    f.box(-.03*l,0.,.348*l,.7*l,.285*l,.018*l,'Blanco')
    f.box(-.03*l,0.,.334*l,.68*l,.268*l,.014*l,'Verde')
    f.box(.2*l,0.,.24*l,.1*l,.19*l,.17*l,'Madera')
    for s in (-1,1):
        panel(f.child(.2*l,s*.0965*l,0.,0. if s < 0 else 180.),0.,-.002,.275*l,.075*l,.06*l,'Cristal oscuro')
    panel(f.child(.251*l,0.,0.,90.),0.,-.002,.275*l,.15*l,.06*l,'Cristal oscuro')
    for i in range(6):
        u = (-.3+.085*i)*l
        for s in (-1,1):
            if rng.random() < .9:
                tone = rng.choice(('Rojo','Blanco','Azul','Celeste','Amarillo','Rosa','Naranja','Turquesa'))
                f.tube((u,s*.07*l,.14*l),(u,s*.07*l,.225*l),.022*l,tone,.026*l,n=6)
                f.lump(u,s*.07*l,.25*l,.018*l,.018*l,.022*l,rng.choice(('Piel','Piel clara','Piel morena')),n=6,bands=3)
    for u in (-.22,.08):
        for s in (-1,1):
            f.lump(u*l,s*.155*l,.085*l,.022*l,.012*l,.03*l,'Goma',n=7,bands=3)
    f.tube((.02*l,0.,.35*l),(.02*l,0.,.52*l),.007*l,'Blanco',n=4)
    f.lump(.02*l,0.,.53*l,.011*l,.011*l,.014*l,'Luz de popa',n=5,bands=3)
    f.lump(.24*l,0.,.375*l,.03*l,.05*l,.016*l,'Naranja',n=7,bands=3)
    f.tube((-.46*l,0.,.13*l),(-.5*l,0.,.36*l),.006*l,'Madera',n=4)
    u, v = world(f,-.5*l,0.)
    bandera('Bandera de la lancha',u,v,mar(d)+.37*l,.13*l,atan2(.59,-.81),lambda a,b: 'fbf8f0' if b < .5 else 'c8102e')
    brillo(f,'Lancha de pasaje',(-.05*l,0.,.3*l),2.6,.06,'ffcf90',dawn=.2,evening=.12)


def barco_de_pesca(rng):
    """An inshore fishing boat on its way home with its gulls."""
    x, d, turn, l = pesquero
    f = Frame('Barco de pesca',x,d,mar(d)+.02,turn)
    casco(f,l,.35*l,'Azul','Rojo',1.25,True)
    f.box(.12*l,0.,.26*l,.23*l,.2*l,.24*l,'Blanco')
    for s in (-1,1):
        for i in range(2):
            panel(f.child((.07+.1*i)*l,s*.1005*l,0.,0. if s < 0 else 180.),0.,-.002,.31*l,.07*l,.06*l,'Cristal oscuro')
    panel(f.child(.2355*l,0.,0.,90.),0.,-.002,.31*l,.16*l,.06*l,'Cristal oscuro')
    f.box(.12*l,0.,.385*l,.29*l,.24*l,.018*l,'Rojo')
    f.tube((.06*l,0.,.39*l),(.06*l,0.,.72*l),.011*l,'Blanco',n=5)
    f.tube((-.34*l,0.,.14*l),(-.34*l,0.,.56*l),.013*l,'Amarillo',n=5)
    f.tube((-.34*l,0.,.54*l),(-.02*l,0.,.46*l),.009*l,'Amarillo',n=4)
    f.tube((.06*l,0.,.68*l),(-.34*l,0.,.55*l),.003*l,'Hierro',n=3)
    f.lump(-.2*l,0.,.16*l,.1*l,.09*l,.05*l,'Red',rng,n=9,bands=4)
    for i in range(9):
        f.lump((-.27+.05*(i%5))*l,(-.095+.19*(i//5))*l,.165*l,.02*l,.02*l,.022*l,('Naranja','Amarillo','Blanco')[i%3],n=6,bands=3)
    f.box(-.08*l,.03*l,.15*l,.09*l,.07*l,.05*l,'Celeste')
    for u,v,tone in ((-.3,-.06,'Amarillo'),(-.08,-.07,'Naranja')):
        f.tube((u*l,v*l,.12*l),(u*l,v*l,.25*l),.024*l,tone,.028*l,n=6)
        f.lump(u*l,v*l,.275*l,.018*l,.018*l,.022*l,'Piel',n=6,bands=3)
    for u in (-.2,.05,.26):
        for s in (-1,1):
            f.lump(u*l,s*(.182-.06*max(0.,u))*l,.09*l,.03*l,.014*l,.035*l,'Goma',n=8,bands=4)
    f.lump(.06*l,0.,.735*l,.014*l,.014*l,.018*l,'Luz de popa',n=6,bands=3)
    for a,b,c,t,k,bank in ((-.9,.2,1.1,20.,.42,.1),(-1.5,-.4,.8,-10.,.45,-.08),(-1.9,.5,1.5,35.,.38,.14),(-.6,-.7,1.6,5.,.4,-.12),(.3,.6,1.9,50.,.36,.06),(-2.6,0.,1.1,15.,.42,-.05),(-1.2,.9,2.2,-20.,.34,.1)):
        gaviota(f.child(a,b,c,t,name='Gaviotas'),k,bank)


def gaviota(f, l, bank):
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Blanco',n=6,bands=3)
    for s in (-1,1):
        f.shape([(.07*l,0.,.02*l),(-.09*l,0.,.02*l),(.08*l,s*.3*l,(.12+bank*s)*l),(-.05*l,s*.3*l,(.12+bank*s)*l),(-.06*l,s*.62*l,(.04+2.*bank*s)*l)],[(0,1,3,2),(2,3,4)],'Gris')
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Blanco',n=5,bands=2)
    f.tube((.24*l,0.,.03*l),(.31*l,0.,.02*l),.014*l,'Amarillo',.004*l,n=3)


def ferry():
    """The white ferry from the north on its way up the channel."""
    x, d, turn, l = transbordador
    f = Frame('Transbordador',x,d,mar(d)+.01,turn)
    plan = [(-.5,-.085),(.26,-.09),(.42,-.055),(.5,0.),(.42,.055),(.26,.09),(-.5,.085)]
    prism(f,[(u*l,v*l) for u,v in plan],-.03*l,.03*l,'Azul marino')
    prism(f,[(u*l*1.004,v*l*1.03) for u,v in plan],.03*l,.085*l,'Blanco')
    f.box(-.08*l,0.,.115*l,.74*l,.17*l,.06*l,'Blanco')
    f.box(-.06*l,0.,.165*l,.62*l,.15*l,.04*l,'Blanco')
    f.box(.12*l,0.,.2*l,.2*l,.16*l,.035*l,'Blanco')
    for z,a,b,w in ((.105,-.43,.27,.1705),(.128,-.43,.27,.1705),(.166,-.35,.23,.1505)):
        for s in (-1,1):
            g = f.child((a+b)*.5*l,s*w*.5*l,0.,0. if s < 0 else 180.)
            panel(g,0.,-.003,z*l,(b-a)*l,.009*l,'Vidrio 4')
    panel(f.child(.221*l,0.,0.,90.),0.,-.003,.203*l,.14*l,.016*l,'Cristal oscuro')
    for s in (-1,1):
        for i in range(4):
            f.lump((-.24+.1*i)*l,s*.087*l,.15*l,.032*l,.012*l,.012*l,'Naranja',n=6,bands=3)
    f.box(-.24*l,0.,.225*l,.11*l,.08*l,.1*l,'Azul')
    f.box(-.24*l,0.,.262*l,.112*l,.082*l,.022*l,'Rojo')
    f.box(-.24*l,0.,.279*l,.1*l,.07*l,.012*l,'Hierro')
    f.tube((.1*l,0.,.21*l),(.1*l,0.,.31*l),.006*l,'Blanco',n=4)


def boya(x, d, r=.2):
    f = Frame('Boyas',x,d,mar(d)-.05)
    f.tube((0.,0.,0.),(0.,0.,2.6*r),r,'Naranja',.86*r,n=12)
    f.tube((0.,0.,1.1*r),(0.,0.,1.6*r),1.02*r,'Blanco',.96*r,n=12)
    f.tube((0.,0.,2.59*r),(0.,0.,3.04*r),.23*r,'Hierro',n=6)
    f.lump(0.,0.,3.1*r,.26*r,.26*r,.33*r,'Luz roja',n=6,bands=2)
    brillo(f,'Boya',(0.,0.,3.2*r),1.9,.064,'ff5231')


def barcos(rng):
    for x,d,turn,l,band,spi in regata:
        velero(Frame('Regata',x,d,mar(d)+.02,turn),l,band,-1. if spi else 1.,spi,regatta=True)
    boya(13.3,-14.3)
    boya(-.6,-18.6)
    lancha_de_pasaje(rng)
    barco_de_pesca(rng)
    ferry()
    for x,d,z,turn,l,bank in ((-6.2,-12.4,-.9,150.,.4,.1),(-5.,-13.4,-.4,170.,.36,-.08),(4.6,-11.6,-1.2,20.,.36,.12),(-1.6,-23.,-.6,200.,.42,.08),(-7.6,-24.2,-1.,140.,.4,-.1),(-9.6,-9.,-.5,160.,.34,.06)):
        gaviota(Frame('Gaviotas',x,d,z,turn),l,bank)
    f = Frame('Veleros de la bahía')
    for x,d,l,band in ((-13.6,51.,.95,'Azul'),(-3.4,56.,.85,'Rojo'),(1.8,52.,.85,'Azul marino'),(-17.,62.,.8,'Rojo'),(-7.,69.,.7,'Azul'),(2.6,70.,.66,'Verde'),(-12.,78.,.6,'Azul')):
        velero(f.child(x,d,mar(d)+.02,18.),l,band)


# --- The hills and the Picos de Europa -------------------------------------------------------

def horizonte():
    """From left to right: Peña Cabarga with its monument, the green hills behind the bay and, over the city, the snow of the Picos de Europa."""
    bd.mountains('Picos de Europa',[(-31.,.6),(-22.8,.7),(-14.,.9),(-8.,.85),(-4.,1.15),(-1.4,1.3),(.4,1.45),(2.,1.15),(3.2,1.05),(4.1,1.5),(4.8,2.),(5.2,1.85),(5.8,2.55),(6.15,2.35),(6.6,2.95),(7.,2.65),(7.5,3.3),(7.85,3.),(8.25,3.35),(8.7,2.8),
                                    (9.2,3.05),(9.7,2.5),(10.3,2.8),(10.9,2.3),(11.6,2.5),(12.5,1.95),(13.5,2.15),(14.7,1.6),(16.,1.65),(18.,1.2),(22.8,1.05),(31.,.8)],205.,skyline,haze=.55,sky=.2,rugged=.85,snow=1.25,
                 rock=('7f8296','5a6178'),cover=('5f7468','75846a'),treeline=.3,mist=.34,seed=31,detail=1.2)
    bd.hills('Sierra del Dobra',[(-31.,.5),(-22.8,.6),(-15.,.7),(-9.,.75),(-4.,.95),(0.,.8),(3.,1.),(5.4,.8),(8.4,1.2),(11.,1.),(14.,1.3),(18.,1.),(22.8,1.1),(31.,.9)],170.,skyline,haze=.4,woods=('4c6e5c','7d9a62'),seed=14,detail=.8)
    cabarga = bd.hills('Peña Cabarga',[(-31.,.5),(-22.8,.7),(-17.,.95),(-13.,1.4),(-10.4,1.8),(-8.8,2.15),(-7.6,2.3),(-6.6,2.05),(-5.2,1.5),(-3.8,1.),(-2.,.62),(0.,.45),(4.,.35),(12.,.3),(31.,.3)],142.,skyline,haze=.28,
                       woods=('41674c','84a35c'),seed=9,lights=(50,-20.,-1.),rugged=.42)
    bd.hills('Trasmiera',[(-31.,.7),(-22.8,.75),(-18.,.55),(-13.,.6),(-9.,.42),(-5.,.4),(-1.,.32),(3.,.36),(6.,.5),(9.,.46),(13.,.6),(17.,.5),(22.8,.7),(31.,.6)],120.,skyline,haze=.2,woods=('3f6a44','8fb05c'),seed=21,lights=(90,-22.,22.))
    from city_kit import city_parts
    b = city_parts()
    b.vertical(0.,0.,0.,.62,.07,'e8e4da',n=8)
    b.vertical(0.,0.,.62,.72,.12,'e8e4da',n=8)
    b.vertical(0.,0.,.72,1.05,.05,'d6d2c8',n=6)
    x, d, z = cabarga.crest(-7.55)
    k = 1./lens.scale(142.)
    bd.put(b,'Monumento al Indiano',x,d-.4,z-.05,0.,haze=.24,flood=.4,paint=True,scale=.62*k)


# -----------------------------------------------------------------------------------------------------

rng = Random(1912)
group('09  •  Mar Cantábrico')
horizonte()
cantabrico()
group('10  •  Palacio de la Magdalena')
tierras()
palacio(rng)
focos()
group('11  •  Península de la Magdalena')
caminos()
senda_del_acantilado(rng)
la_cerda(rng)
mouro_light(rng)
museo_del_mar(rng)
camello()
hortensias(rng)
trenecito()
visitantes(rng)
rocas(rng)
pinares(rng)
for line,first,out in ((acceso,12,.52),(ronda,8,-.52)):
    for i in range(first,len(line)-8,17):
        f = farola(*beside(line[i],out))
        if line[i][1] < 4.:
            brillo(f,'Farola del parque',(0.,-.12,.7),3.4,.05,'ffc887',dawn=.2,evening=.06)
group('12  •  Regata')
barcos(rng)
group('13  •  Santander')
ciudad(rng)
puerto()
playas(rng)
piquio(rng)
el_puntal(rng)
haze(['Costa','Cal','Marfil','Ocre','Sillar','Sillar claro','Teja','Pizarra','Plomo','Cobre verde','Nácar','Blanco','Losa','Asfalto','Madera','Muelle','Vidriera','Cristal del teatro','Cristal oscuro',*vidrios],15.,96.,.36)
finish()

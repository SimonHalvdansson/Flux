"""Badalona. The Pont del Petroli, from above the beach towards the south-west (bearing about 242 degrees).

The coast runs off to the upper left on 216 degrees. The old oil pier leaves it square, on 126, and comes back to the lower
left: groups of slim piles, a deck 6 m above the sea, and since 2026 a round steel head, 13 m across with an opening in the
middle. By the railway stands the brick distillery of Anís del Mono. Beyond follow the marina, the three chimneys of the
Besòs power station and Barcelona, from the Fòrum and the towers of the Olympic port over Montjuïc, Glòries and the Sagrada
Família to Collserola with its mast and Tibidabo.
Drawn otherwise than they are: the pier is shortened to a third and the beach in front widened, the distillery stands 60 m
farther along the railway, the panorama of Barcelona is drawn together by some 40 per cent, and the row of chimneys, almost
end-on from here, is turned until all three show.
"""
from math import atan2, ceil, cos, degrees, exp, floor, hypot, pi, radians, sin, sqrt
from random import Random

import numpy as np

from country_homes import Frame, _box, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, lamp, moments, sunrise, sunset

pitch, distance, target = 15., 215., 3.
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 470.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd  # reads the camera
from city_kit import city_parts
from civic import lathe as turned

lens = bd.Lens()
offing, skyline = 104., .4265
mar = lens.recede(4.,0.,offing,skyline)           # the sea falls away behind the pier, so that its horizon climbs the frame
gir = 26.                                         # the coast bears this far to the left of the line of sight
cota, alt = .95, 1.6                              # the promenade and the deck of the pier above the sea
arrel, llarg, radi, ull = (10.7,-.6), 19.6, 2.05, .8         # root of the pier, length to the middle of its head, radius of the head and of its opening


# --- Materials -------------------------------------------------------------------------------

def aparell(name, warm, cool, joint, course, ways, long=2.3, blend=.6, gap=.05):
    """Courses of brick or stone. The rows run along the horizontal direction ways."""
    mat = surface(name,warm,.8,texture=(cool,(2.3,2.6,3.9),.012))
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
    link(uv.outputs[0],bond.inputs[0])
    for slot,value in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(joint)),('Scale',1.),
                       ('Brick Width',long*course),('Row Height',course),('Mortar Size',gap*course),('Mortar Smooth',.7)):
        bond.inputs[slot].default_value = value
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = blend
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])


_eixos = Frame('Eixos',0.,0.,0.,gir-90.)
quadre = _eixos.x+_eixos.d                        # follows the walls along the coast and those square to it
aparell('Maó','b75f41','974630','cda98a',.055,quadre)
aparell('Maó clar','cf946a','b27250','dcc0a0',.055,quadre)
for name,tone,shade in (
        ('Calç','f8f3e8','ded5c3'), ('Arrebossat','f0e4cd','d2c0a0'), ('Ocre','e4b160','bf8a40'), ('Salmó','e3a98a','c08064'), ('Blau cel','a9c8d6','7c9fb0'), ('Verd aigua','b4cfbc','88a892'),
        ('Groc pàl·lid','f0d592','cfae66'), ('Terracota','cc7f57','9c573a'), ('Gris','c8c4ba','9a958a'), ('Pedra','ddd0b4','b3a382'), ('Pedra clara','efe6d2','cdbfa2'),
        ('Formigó','c6c0b3','99927f'), ('Formigó moll','6f6b57','494a3c'), ('Formigó de la tèrmica','a69a88','7a6f61'), ('Buit','4c4640','332f2c'),
        ('Teula','c96f48','984c31'), ('Teula clara','d98a62','ad6040'), ('Teula vella','ac6547','7b4430'), ('Terrat','c98d6d','a26a4e'), ('Terrat gris','bdb5a6','938b7c'),
        ('Rajola verda','66886a','45654d'), ('Rajola bruna','8c5f3c','643f28'),
        ('Paviment','e0d3bc','bfb094'), ('Paviment fosc','b7ab96','948872'), ('Carril bici','c4715a','9c5540'), ('Asfalt','66666c','4c4b51'), ('Llosa','c9bca2','a19377'),
        ('Balast','9b8d7c','6d6154'), ('Travessa','b2aa9a','8a8273'), ('Escorça','7c6350','503e30'), ('Fusta','a87a52','7c5536'), ('Fusta clara','d3ab78','ad8556'), ('Fusta grisa','cdb898','ab9474'), ('Gespa','7f9c50','5a783a'),
        ('Escullera','b3a48c','7f7362'), ('Escullera clara','cbbda3','998a72'), ('Escullera molla','6a6253','464238'), ('Canyís','d8bd84','a98a55')):
    surface(name,tone,.8,texture=(shade,(2.5,2.8,3.1),.012))
for i,(tone,shade) in enumerate((('b98f66','936a45'),('a87d56','83593a'),('c69d74','a07850'))):
    surface('Tarima %d'%i,tone,.7,texture=(shade,(5.,5.,3.),.008))
for name,tone in (
        ('Blanc','fbf8f0'), ('Vermell','cc3329'), ('Blau','2369ad'), ('Blau clar','66abd2'), ('Blau marí','22365a'), ('Verd','2f8558'), ('Groc','f6c33c'), ('Taronja','ee7a2b'),
        ('Rosa','de6d8f'), ('Lila','9c8cc6'), ('Turquesa','3cb5ae'), ('Tovallola','f1e0bd'), ('Pell','dba078'), ('Pell morena','a9704c'), ('Pell clara','edbb98'), ('Cabell','3a2a22'), ('Cabell clar','a8804e'),
        ('Goma','2a2a2e'), ('Obra viva','8f3b2e'), ('Porta','5d4030')):
    surface(name,tone,.6)
surface('Vela','f8f3e6',.7)
surface('Ferro','2e3335',.42,.4)
surface('Acer','c3c9cb',.28,.6)
surface('Acer pintat','93a1a8',.45,.3)
surface('Bronze','7a5630',.34,.6)
surface('Or','e0ad45',.35,.5)
surface('Vidre fosc','2b3a48',.16,.35)
surface('Vidre de barana','a9c3c9',.2,.15)
surface('Fanal','ffd693',.32,glow=6.)
surface('Llum de barana','ffd08a',.32,glow=6.)
surface('Llum del tren','ffe9bd',.32,glow=4.5)
surface('Llum vermella','ff3a2c',.32,glow=9.)
surface('Llum verda','36e79a',.32,glow=6.)

vidres = []
for i,(base,shade,tint,gain) in enumerate((
        ('5b7a90','35485c','986549',.02), ('697a86','37404f','c78747',.05), ('4e657a','2d3445','ffc065',.6),
        ('4c4d50','232329','ffbe73',1.6), ('5a4d45','2c2428','ef9340',1.2), ('676260','2d2b34','ffd291',2.1))):
    vidres.append('Vidre %d'%i)
    bs = surface(vidres[-1],base,.24,.2,(shade,(6.,6.,2.),.001)).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',{'dawn':.55,'day':.02,'evening':.72,'dusk':.95,'night':1.05}[phase]*gain,frame)

for family,tones in (
        ('Tamariu',('4d6350','5e755a','71886a','889e7c','9fb28e','b5c5a1','ccd7b8')),
        ('Plàtan',('2f4d2c','406134','54783c','6b8f45','84a552','9fba60','bccd76')),
        ('Baladre',('35543a','466a42','5f854c','7c9d5c','cf7f9d','e29db4','f2c6d0')),
        ('Palma',('2c4a33','3c6238','53752f','6f8c3a','8aa647','aabb58','c3cf78')),
        ('Pi',('24402c','315335','41673b','557c42','6c914b','86a558','a2b86a'))):
    for i,tone in enumerate(tones):
        foliage('%s %d'%(family,i),tone,(tones[max(0,i-1)],(9.,9.,9.),.02))


def glow(f, name, at, watts, radius, tone, toward=None, **share):
    """A lamp that follows its own hours, given as share of its power by phase."""
    ob = lamp(name,f.p(*at),watts,radius,tone,f.p(*toward) if toward else None)
    for frame,phase in moments:
        key(ob.data,'energy',watts*(dict(dawn=.3,day=0.,evening=.2,dusk=.8,night=1.)|share)[phase],frame)


def vidre(rng, warm=False):
    return vidres[rng.choice((2,3,3,4,4,5) if warm else (0,0,0,1,1,2,2,3,4,5))]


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
        while walked <= n:
            t = walked/n
            out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])))
            walked += step
        walked -= n
    return out+[(*fine[-1],out[-1][2])]


def beside(p, r):
    """A point r metres to the right of a sampled line."""
    return p[0]+r*sin(p[2]), p[1]-r*cos(p[2])


def across(line, d):
    """The x of a line of (d, x) points at depth d."""
    return float(np.interp(d,*zip(*line)))


def world(f, x, d):
    """Camera-local position of a point in a frame."""
    p = Frame.p(f,x,d,0.)
    return p.x*C-p.y*S, p.x*S+p.y*C


# --- The coast and the lie of the land -------------------------------------------------------

costa, enfora = (-sin(radians(gir)),cos(radians(gir))), (-cos(radians(gir)),-sin(radians(gir)))


def platja(t, o=0.):
    """A point t metres along the coast from the root of the pier towards Barcelona and o metres out to sea."""
    return arrel[0]+costa[0]*t+enfora[0]*o, arrel[1]+costa[1]*t+enfora[1]*o


def far(d):
    """How much things shrink on their way to the horizon."""
    return exp(-.92*min(1.,max(0.,(d-4.)/100.)))


# The edge of the promenade and the waterline, from the viewer to the horizon.
passeig = curve([(19.6,-78.),(18.,-62.),(16.4,-48.),(15.3,-35.),(14.2,-23.),(12.7,-10.5)]+[platja(8.*i) for i in range(9)]+[(-20.4,72.),(-17.8,86.),(-14.,106.)],.25)
vora = curve([(-7.4,-78.),(-3.2,-62.5),(0.,-50.5),(2.2,-38.),(3.7,-25.),(4.7,-13.),(5.35,-3.2)]
             +[platja(t,o) for t,o in ((8.,5.7),(15.,5.2),(18.6,4.6),(20.3,2.6),(21.8,1.5),(26.,1.5),(31.,1.5),(32.8,2.4),(35.,3.2),(40.,3.3),(46.,2.9),(52.,2.7),(58.,2.6),(64.,2.3))]
             +[(-21.8,72.),(-19.,86.),(-15.,106.)],.25)
dic = curve([platja(t,o) for t,o in ((20.1,.2),(20.1,3.),(20.3,5.6),(21.7,7.2),(24.4,7.7),(27.5,7.7),(30.6,7.7))],.4)              # the mole of the marina
passeig_x = sorted((d,x) for x,d,_ in passeig)
vora_x = sorted((d,x) for x,d,_ in vora)
_d = np.linspace(-90.,130.,881)
_z = np.array([mar(d) for d in _d])
_arrel = min(range(len(passeig)),key=lambda i: hypot(passeig[i][0]-arrel[0],passeig[i][1]-arrel[1]))


def nivell(D):
    return np.interp(D,_d,_z)


def terra(x, d):
    """Ground ashore: the plain sinks with the sea, Barcelona climbs to the foot of Collserola."""
    i = x-across(passeig_x,d)
    return float(nivell(d))+cota*far(d)+1.3*float(ease((i-10.)/34.)*ease((d-22.)/70.))


def vial(t, r=0.):
    """A point t metres along the promenade from the pier, negative towards the viewer, and r metres inland of its edge."""
    k = min(len(passeig)-2.,max(0.,_arrel+4.*t))
    i = int(k)
    p, q = passeig[i], passeig[i+1]
    return beside((p[0]+(k-i)*(q[0]-p[0]),p[1]+(k-i)*(q[1]-p[1]),p[2]),r)


def rumb(t):
    """Heading of the promenade in degrees."""
    return degrees(passeig[int(min(len(passeig)-1,max(0,_arrel+4*t)))][2])


def offshore(X, D):
    """How far points lie out at sea from the waterline, and where along the beach."""
    px, pd, ph = np.array(vora).T
    off, s = np.empty(X.size), np.empty(X.size)
    for k in range(0,X.size,8000):
        x, d = X.ravel()[k:k+8000,None], D.ravel()[k:k+8000,None]
        i = np.argmin((x-px)**2+(d-pd)**2,axis=1)
        u, v = x[:,0]-px[i], d[:,0]-pd[i]
        off[k:k+8000] = np.copysign(np.hypot(u,v),v*np.cos(ph[i])-u*np.sin(ph[i]))
        s[k:k+8000] = .25*i
    return off.reshape(X.shape), s.reshape(X.shape)


def sorra_z(off):
    """Height of the sand above the sea at a distance from the waterline."""
    return np.where(off < 0.,.56*(1.-np.exp(np.minimum(0.,off)/3.6)),-.1*off)


def on_sand(x, d):
    """Level of the beach and distance from the water, negative ashore."""
    off, _ = offshore(np.array([x]),np.array([d]))
    return float(sorra_z(off)[0])*far(d)+float(nivell(d)), float(off[0])


def in_view(x, d, z=1., margin=1.6):
    return abs(lens.see(x,d,z)[0]) < 23.+margin


def spaced(*pieces):
    """Rows of a grid from (start, end, step) pieces."""
    return np.concatenate([np.arange(a,b-1e-6,s) for a,b,s in pieces]+[[pieces[-1][1]]])


# --- Building in the falling land ----------------------------------------------------------------

class Pendent(Frame):
    """A frame that goes down with the land behind the pier. Heights count from the promenade, or from the sea."""
    def __init__(self, name, x=0., d=0., z=0., turn=0., sea=False):
        super().__init__(name,x,d,z,turn)
        self.sea = sea

    def p(self, x, d, z):
        q = Frame.p(self,x,d,z)
        e = q.x*S+q.y*C
        return q+self.z*(float(nivell(e))+(0. if self.sea else cota*far(e)))

    def child(self, x=0., d=0., z=0., turn=0., name=None):
        other = Frame.child(self,x,d,z,turn,name)
        level, other.__class__, other.sea = Frame.p(self,x,d,z), Pendent, self.sea
        other.origin = level
        return other

    def box(self, x, d, z, w, length, h, mat):
        self.shape([(x+i*w*.5,d+j*length*.5,z+k*h*.5) for k in (-1,1) for j in (-1,1) for i in (-1,1)],_box,mat)


def al_passeig(name, t, r, z=0.):
    """A frame that looks out to sea from r metres inland. x runs towards the viewer."""
    return Pendent(name,*vial(t,r),z,rumb(t)+180.)


def sweep(f, line, section, mats):
    """Draw a cross-section of (r, z) points along a sampled line: up the left side, over the top and down the right."""
    mats = [mats]*(len(section)-1) if isinstance(mats,str) else mats
    for p,q in zip(line,line[1:]):
        for (a,z0),(b,z1),mat in zip(section,section[1:],mats):
            if mat:
                f.face([(*beside(p,a),z0),(*beside(p,b),z1),(*beside(q,b),z1),(*beside(q,a),z0)],mat)


def tram(t0, t1, step=1.):
    """Samples of the promenade between two places, for sweep()."""
    n = max(1,round((t1-t0)/step))
    return [(*vial(t0+(t1-t0)*i/n),radians(rumb(t0+(t1-t0)*i/n))) for i in range(n+1)]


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


# --- The pier: where its piles stand -----------------------------------------------------------

pont = Frame('Pont del Petroli',*arrel,0.,180.+gir)          # x runs out to sea, +d looks north-east towards the viewer
trams = [1.4+2.22*i for i in range(8)]                       # groups of piles, the first three in the sand


def rasant(u):
    """Level of the deck, which climbs from the promenade."""
    return cota+.062+(alt-cota-.062)*float(ease(u/3.))


cames = []                                                   # feet of the piles as (x, d, radius)
for _u in trams:
    cames += [(*world(pont,_u+i*.3,j*.34),.07) for i in (-1,1) for j in (-1,1)]
for _i in range(11):
    _a, _r = (2*pi*(_i+.5)/8,1.5) if _i < 8 else (2*pi*(_i-8)/3+.5,1.02)
    cames.append((*world(pont,llarg+_r*cos(_a),_r*sin(_a)),.12))


# --- The Mediterranean -------------------------------------------------------------------------

# What is under way, as (x, d, heading, length, strength of the wake).
rumbs = [(-13.4,-15.5,62.,1.9,1.),(-11.2,9.,38.,2.,.8),(-20.,-33.,150.,1.3,.4),(-15.6,-41.,205.,1.3,.4),(-18.2,-6.,170.,1.3,.4),(-5.6,-41.5,28.,1.3,.35)]
# The leaders of the patí regatta are beyond the yellow swimming line.
# One course table keeps each wake attached to its own pair of hulls.
regata = ((-11.22,-22.1,146.,1.93,'Vermell'),(-7.95,-26.8,155.,2.03,'Blau'),
          (-9.47,-32.52,150.,2.10,'Groc'),(-13.8,-35.1,142.,1.96,'Turquesa'))
breakers = ((.5,.04,1.,.4),(1.3,.065,.95,2.1),(2.5,.07,.6,4.4))        # distance from the waterline, height, share of foam and phase


def mar_material():
    tree = material('Fjord').node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    tree.nodes['Bump'].inputs['Distance'].default_value = .02
    for slot,value in (('Roughness',.12),('Metallic',.28),('Specular IOR Level',.36)):
        bs.inputs[slot].default_value = value
    ramp = bs.inputs['Base Color'].links[0].from_node
    ramp.color_ramp.elements[0].color = color('0b4b74')
    ramp.color_ramp.elements[1].color = color('1c7ba8')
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
    fall.attribute_name = 'Caiguda'
    back.operation, level.operation = 'MULTIPLY_ADD', 'NORMALIZE'
    back.inputs[1].default_value = tuple(xyz(0.,1.,0.))
    link(fall.outputs['Vector'],back.inputs[0])
    link(add('ShaderNodeNewGeometry').outputs['Normal'],back.inputs[2])
    link(back.outputs[0],level.inputs[0])
    link(level.outputs[0],tree.nodes['Bump'].inputs['Normal'])
    for label,tone in (('Baixos','5cc7b8'),('Vent','69aac8')):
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
    link(field('Ponent'),path.inputs[1])
    link(field('Llevant'),path.inputs[2])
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
    link(product(field('Escuma'),grain((3.2,3.2,1.),.2,.5)),lace.inputs[0])
    link(product(field('Escuma'),grain((10.,10.,1.),.26,.46)),lace.inputs[1])
    link(lace.outputs[0],surf.inputs[0])
    link(bs.outputs[0],surf.inputs[1])
    link(white.outputs[0],surf.inputs[2])
    link(surf.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


def wakes(X, D):
    """White water behind whatever is under way."""
    out = np.zeros(X.shape)
    for x,d,turn,l,power in rumbs:
        t = radians(turn)
        s, v = (X-x)*cos(t)+(D-d)*sin(t), (D-d)*cos(t)-(X-x)*sin(t)
        back = np.maximum(0.,-s-.3*l)
        arms = np.exp(-((np.abs(v)-.13*l-.24*(back+.3*l))/(.12+.03*back))**2)*np.exp(-back/(1.5*l))*(s < .42*l)
        trail = np.exp(-(v/(.06+.1*l+.1*back))**2)*np.exp(-back/(2.4*l))*(s < -.36*l)
        out = np.maximum(out,power*np.maximum(.8*arms,trail))
    # A sailing patí draws two short, narrow lines without the prop wash.
    for x,d,turn,l,_ in regata:
        t = radians(turn)
        s = ((X-x)*cos(t)+(D-d)*sin(t))/l
        v = np.abs((D-d)*cos(t)-(X-x)*sin(t))/l
        aft = np.maximum(0.,.16-s)
        wash = np.exp(-((v-.14-.081*aft)/(.053+.021*aft))**2)
        out = np.maximum(out,.68*wash*np.exp(-.7*aft*aft)*(s<.28))
    return out


def mediterrani():
    """Clear and green over the sand, small waves along the beach, blue out to the horizon."""
    mar_material()
    rows = spaced((-78.,-20.,.42),(-20.,5.,.22),(5.,24.,.34),(24.,60.,.6),(60.,offing+3.,1.))
    # Beyond the sand mesh the sea must reach the seawall, including the
    # concave stretch below the solar pergola at the far left.
    right = np.array([across(vora_x,d)+1.2 if d<56. else across(passeig_x,d)+.86 for d in rows])
    left = np.array([-lens.reach(d)-3. for d in rows])
    t = np.linspace(0.,1.,161)[:,None]
    X = right+(left-right)*(.36*t+.64*t**1.8)
    D = np.broadcast_to(rows,X.shape)
    off, s = offshore(X,D)
    along, out = (X-arrel[0])*costa[0]+(D-arrel[1])*costa[1], (X-arrel[0])*enfora[0]+(D-arrel[1])*enfora[1]
    port = ((along > 20.1) & (along < 32.4) & (out > -1.) & (out < 7.7)).astype(float)              # still water behind the mole
    surf = np.where(along < 26.,np.clip((20.-along)/1.6,0.,1.),np.clip((along-32.6)/2.,0.,1.))      # and no waves beside it
    calm = np.interp(D,(-20.,30.,60.),(1.,.6,.2))*(1.-.85*port)
    size = np.interp(D,(4.,60.,104.),(1.,.6,.4))
    Z = calm*(.013*np.sin(.8*X+3.3*D+.7*np.sin(.746*X+.681*D))+.008*np.cos(.947*X-5.2*D+.5*np.cos(1.413*X-.841*D)))
    foam = np.zeros(X.shape)
    for reach,h,share,phase in breakers:
        reach, h = reach*size, h*size
        bend = reach*(1.+.16*np.sin(.41*s+phase)+.1*np.sin(.93*s+2.3*phase)+.05*np.sin(2.3*s))
        q = (off-bend)/size
        whole = np.clip(.5+.8*np.sin(.36*s+1.7*phase)+.4*np.sin(.83*s+phase),0.,1.)*surf            # how much of the crest has broken
        crest = np.where(q < 0.,np.exp(-(q/.13)**2),np.exp(-(q/.4)**2))
        Z += h*crest*(.5+.5*whole)*(off > 0.)*surf
        foam = np.maximum(foam,share*whole*np.maximum(np.exp(-((q+.07)/.12)**2),.6*np.exp(-np.maximum(0.,q)/.45)*(q > -.07)))
    wash = off+.12+.13*np.sin(1.1*s)+.08*np.sin(2.7*s+.6)
    foam = np.maximum(foam,np.exp(-(wash/(.13*size))**2)*surf)
    for x,d,r in cames:
        q = np.hypot(X-x,D-d)
        foam = np.maximum(foam,.75*np.exp(-((q-r-.05)/.1)**2)*(off > .3))
    for (x,d,_),(a,b,_) in zip(dic[4:],dic[5:]):                                                # white water at the foot of the rocks
        u, v = a-x, b-d
        w = np.clip(((X-x)*u+(D-d)*v)/(u*u+v*v),0.,1.)
        q = np.hypot(X-x-w*u,D-d-w*v)
        foam = np.maximum(foam,.9*np.exp(-((q-1.55-.1*np.sin(3.*X+2.*D))/.17)**2)*((X-x)*v-(D-d)*u < 0.))
    foam = np.maximum(foam,wakes(X,D))
    Z += .02*np.clip((1.2-off)/1.2,0.,1.)*surf                                                  # the last wave runs up the sand
    swell = np.sin(1.7*(.42*X-.9*D)+.7*np.sin(.2*X+.3*D))                                       # a long swell from the south
    open_to = ease((off-3.)/6.)*(1.-port)
    Z += .022*swell*open_to*np.clip((50.-D)/40.,0.,1.)
    away = np.clip((D-6.)/50.,0.,1.)
    scale = np.array([lens.scale(d,mar(d)) for d in rows])
    u = X*scale
    patch = np.clip(.5+1.5*bd._fractal(.2*X+.1*D,.16*D-.05*X,31,3),0.,1.)
    bar = np.exp(-((off-4.4-1.1*np.sin(.17*s)-.5*np.sin(.41*s+1.))/1.5)**2)*patch                # the sandbank off the beach, in patches
    fields = dict(
        Escuma=np.clip(foam,0.,1.),
        Baixos=np.clip(.86*np.exp(-np.maximum(0.,off)/((2.2+1.6*patch)*size))*(1.-.7*port)+.3*bar*(D < 12.),0.,1.),
        Vent=np.clip((.07+.46*away)*(.5+.5*np.sin(.62*D+.9*np.sin(.11*X+.4)+.07*X)*np.cos(.31*D-.05*X+1.))+.14*away+.1*np.maximum(0.,swell)*open_to,0.,.6),
        **{label: np.exp(-((u-at)/(.7+.02*np.maximum(0.,30.-D)))**2)*np.interp(D,(-60.,-24.,6.),(0.,.6,1.)) for label,at in (('Ponent',sunset),('Llevant',sunrise))})
    n = X.shape[1]
    points = [xyz(*p) for p in np.stack((X.ravel(),D.ravel(),(nivell(D)+Z).ravel()),1).tolist()]
    i, j = np.meshgrid(np.arange(X.shape[0]-1),np.arange(n-1),indexing='ij')
    k = (i*n+j).ravel()
    ob = mesh('Mediterrani',points,np.stack((k,k+1,k+n+1,k+n),1).tolist(),'Fjord',True)
    for label,values in fields.items():
        ob.data.attributes.new(name=label,type='FLOAT',domain='POINT').data.foreach_set('value',values.ravel())
    slope = np.array([(mar(d+.2)-mar(d-.2))/.4 for d in rows])
    fall = np.broadcast_to((slope/np.hypot(1.,slope))[None,:,None],(*X.shape,3))
    ob.data.attributes.new('Caiguda','FLOAT_VECTOR','POINT').data.foreach_set('vector',fall.astype(np.float32).ravel())


def mar_obert():
    """Water behind the horizon. It only shows when a tilt lifts the eye over the near sea."""
    d = 146.
    z = lens.at(0.,skyline+.0008,d)[1]
    tree = surface('Mar obert','000000',1.).node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value = 0.
    bs.inputs['Emission Strength'].default_value = 1.
    place, split, rise, mix = (tree.nodes.new('ShaderNode'+k) for k in ('NewGeometry','SeparateXYZ','MapRange','MixRGB'))
    rise.inputs['From Min'].default_value, rise.inputs['From Max'].default_value = z-2.7, z
    for out,into in ((place.outputs['Position'],split.inputs[0]),(split.outputs[2],rise.inputs[0]),
                     (rise.outputs[0],mix.inputs[0]),(mix.outputs[0],bs.inputs['Emission Color'])):
        tree.links.new(out,into)
    tones = dict(dawn=('4a6d97','747f98'),day=('8eb2cc','a0b6c3'),evening=('6891b6','8297ac'),dusk=('384c78','3a4a75'),night=('143a69','0d345f'))
    for frame,phase in moments:
        for slot,tone in zip((1,2),tones[phase]):
            key(mix.inputs[slot],'default_value',color(tone),frame)
    f = Frame('Valley • Mar obert')
    corners = [lens.at(u,top,d) for u,top in ((-40.,skyline+.0008),(12.,skyline+.0008),(12.,.62),(-40.,.62))]
    f.face([(x,d,y) for x,y in corners[::-1]],'Mar obert')


def sorra():
    """Coarse golden sand, dark and shining where the last wave has just left it."""
    tree = surface('Sorra','edd0a0',.9,texture=('d9b782',(.9,.9,.9),.012)).node_tree
    add, link = tree.nodes.new, tree.links.new
    bs = tree.nodes['Principled BSDF']
    wet, mix, gloss, ripple, band = [add('ShaderNode'+k) for k in ('Attribute','MixRGB','MapRange','TexNoise','MapRange')]
    wet.attribute_name = 'Molla'
    # Trampled sand: fine dimples that catch the low light.
    ripple.inputs['Scale'].default_value, ripple.inputs['Detail'].default_value = 5.5, 3.
    link(add('ShaderNodeNewGeometry').outputs['Position'],ripple.inputs[0])
    link(ripple.outputs['Fac'],band.inputs[0])
    band.inputs['From Min'].default_value, band.inputs['From Max'].default_value = .3, .7
    band.inputs['To Min'].default_value, band.inputs['To Max'].default_value = .84, 1.05
    shade = add('ShaderNodeVectorMath')
    shade.operation = 'SCALE'
    link(bs.inputs['Base Color'].links[0].from_socket,shade.inputs[0])
    link(band.outputs[0],shade.inputs['Scale'])
    link(wet.outputs['Fac'],mix.inputs[0])
    link(shade.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value = color('9c7a50')
    link(mix.outputs[0],bs.inputs['Base Color'])
    link(wet.outputs['Fac'],gloss.inputs[0])
    gloss.inputs['To Min'].default_value, gloss.inputs['To Max'].default_value = .92, .16
    link(gloss.outputs[0],bs.inputs['Roughness'])
    rows = spaced((-78.,-20.,.5),(-20.,24.,.34),(24.,60.,.7))
    left = np.array([across(vora_x,d)-1.4 for d in rows])
    right = np.array([across(passeig_x,d)+.12 for d in rows])
    t = np.linspace(0.,1.,57)[:,None]
    X = left+(right-left)*(.55*t+.45*t**1.6)
    D = np.broadcast_to(rows,X.shape)
    off, s = offshore(X,D)
    k = np.array([far(d) for d in rows])
    Z = sorra_z(off)*k+.012*np.sin(1.3*X+.4*D)*np.cos(.9*D-.3*X)*np.clip(-off,0.,1.)
    ob = grid_mesh('Shore',X.shape[0]-1,X.shape[1]-1,lambda i,j: xyz(X[i,j],D[i,j],float(nivell(D[i,j])+Z[i,j])),'Sorra')
    edge = np.clip((off+.95+.3*np.sin(.7*s)+.18*np.sin(1.9*s+1.))/.4,0.,1.)
    ob.data.attributes.new(name='Molla',type='FLOAT',domain='POINT').data.foreach_set('value',edge.ravel())


def terreny():
    """The ground under everything ashore."""
    rows = spaced((-78.,0.,1.),(0.,40.,1.),(40.,offing+3.,2.2))
    def at(i, j):
        d = rows[j]
        r = across(passeig_x,d)+.12
        x = r+(lens.reach(d)+4.-r)*(i/30)**1.25
        return xyz(x,d,terra(x,d)-.05)
    grid_mesh('Bank',30,len(rows)-1,at,'Llosa')


# --- People ------------------------------------------------------------------------------------

teles = ('Blanc','Blau','Vermell','Groc','Blau clar','Verd','Rosa','Lila','Blau marí','Taronja','Turquesa')


def person(f, rng, h=.42):
    h *= rng.uniform(.88,1.1)
    cloth = rng.choice(('Blanc',)+teles)
    legs, skin = rng.choice(('Blau marí','Blau marí','Calç','Blau','Pell')), rng.choice(('Pell','Pell','Pell clara','Pell morena'))
    step = rng.uniform(.02,.1)*h
    for s in (-1,1):
        f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.045*h,legs,.055*h,n=4)
        f.tube((s*.11*h,0.,.76*h),(s*.15*h,-s*step,.44*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.8*h),.1*h,cloth,.12*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,rng.choice(('Cabell','Cabell','Cabell clar','Tovallola')),.045*h,n=6)


def bather(f, rng, pose, h=.43, towel=True):
    """Someone in a swimsuit: standing, sitting, lying on a towel or up to the waist in the sea."""
    h *= rng.choice((.68,.94,1.,1.,1.06)) if pose != 'lie' else 1.
    skin, suit = rng.choice(('Pell','Pell','Pell clara','Pell morena')), rng.choice(teles)
    woman, hair = rng.random() < .5, rng.choice(('Cabell','Cabell','Cabell clar'))
    k = h/.47
    if pose in ('lie','sit') and towel:
        cloth, edge = rng.choice(teles), rng.choice(('Blanc','Tovallola','Groc'))
        f.box(0.,0.,.008,.27,.6,.016,cloth)
        for d in (-.2,.2):
            f.box(0.,d,.012,.284,.06,.016,edge)
    if pose == 'lie':
        f.lump(0.,.06,.045,.075,.13,.042,skin if not woman else suit,n=6,bands=3)
        f.lump(0.,-.06,.04,.07,.06,.038,suit,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.035,-.08,.035),(s*.05,-.26,.028),.026,skin,.018,n=4)
            f.tube((s*.07,.15,.04),(s*.11,.0,.025),.015,skin,n=3)
        f.lump(0.,.23,.05,.04,.045,.042,hair,n=6,bands=2)
        return
    if pose == 'sit':
        f.tube((0.,.06*k,.02),(0.,.1*k,.21*k),.055*k,skin if not woman else suit,.065*k,n=6)
        f.lump(0.,.05*k,.045*k,.075*k,.07*k,.045*k,suit,n=6,bands=2)
        for s in (-1,1):
            f.tube((s*.035*k,.03*k,.045*k),(s*.045*k,-.1*k,.12*k),.03*k,skin,.025*k,n=4)
            f.tube((s*.045*k,-.1*k,.12*k),(s*.045*k,-.2*k,.02),.025*k,skin,.018*k,n=4)
            f.tube((s*.065*k,.1*k,.19*k),(s*.06*k,-.05*k,.12*k),.017*k,skin,n=3)
        f.lump(0.,.1*k,.265*k,.036*k,.04*k,.044*k,skin,n=6,bands=2)
        f.tube((0.,.11*k,.27*k),(0.,.11*k,.315*k),.042*k,hair,.026*k,n=6)
        return
    low = .42*h if pose == 'wade' else 0.
    step = rng.uniform(.03,.13)*h
    f = f.child(0.,0.,-low)
    if pose != 'wade':
        for s in (-1,1):
            f.tube((s*.05*h,s*step,0.),(s*.045*h,0.,.46*h),.036*h,skin,.055*h,n=4)
    for s in (-1,1):
        f.tube((s*.11*h,0.,.76*h),(s*.17*h,-s*step,.46*h) if pose != 'wade' else (s*.3*h,-.08*h,.62*h),.03*h,skin,n=3)
    f.tube((0.,0.,.42*h),(0.,0.,.55*h),.095*h,suit,.09*h,n=6)
    f.tube((0.,0.,.55*h),(0.,0.,.8*h),.085*h,suit if woman and rng.random() < .5 else skin,.115*h,n=6)
    if woman:
        f.tube((0.,0.,.68*h),(0.,0.,.75*h),.108*h,suit,.118*h,n=6)
    f.lump(0.,0.,.9*h,.065*h,.07*h,.085*h,skin,n=6,bands=2)
    f.tube((0.,.01*h,.92*h),(0.,.01*h,1.*h),.076*h,hair,.045*h,n=6)


def cyclist(f, rng, k=.75):
    """k metres of model for every metre below: the rider is as tall as the people on foot."""
    r, tone = .1, rng.choice(('Vermell','Blau','Verd','Blau marí','Groc'))
    cloth, skin = rng.choice(teles), rng.choice(('Pell','Pell clara','Pell morena'))
    q = lambda *points: [tuple(k*v for v in p) for p in points]
    for x in (-.15,.15):
        f.line(q(*((x+r*cos(2*pi*i/9),0.,r+r*sin(2*pi*i/9)) for i in range(10))),.009*k,'Goma',n=3)
    f.line(q((-.15,0.,r),(-.03,0.,r),(.1,0.,.27),(-.06,0.,.27),(-.03,0.,r)),.009*k,tone,n=3)
    f.line(q((.15,0.,r),(.1,0.,.3),(.14,0.,.33)),.009*k,tone,n=3)
    for s in (-1,1):
        f.line(q((-.06,s*.02,.3),(.05,s*.025,.22),(-.02+.03*s,s*.025,.08)),.02*k,'Blau marí',n=4)
        f.tube(*q((.03,s*.045,.47),(.13,s*.045,.34)),.014*k,skin,n=3)
    f.tube(*q((-.06,0.,.28),(.03,0.,.5)),.046*k,cloth,.054*k,n=6)
    f.lump(.06*k,0.,.56*k,.033*k,.03*k,.04*k,skin,n=6,bands=2)
    f.tube(*q((.05,0.,.575),(.05,0.,.62)),.037*k,rng.choice(('Blanc','Vermell','Cabell')),.02*k,n=6)


# --- El Pont del Petroli -------------------------------------------------------------------------

def rail(f, points, lights=1):
    """Steel posts, wires and a timber handrail along (x, d, z) points, with a small light at the foot of the posts."""
    for i,(x,d,z) in enumerate(points):
        f.tube((x,d,z-.05),(x,d,z+.27),.014,'Acer',n=4)
        if lights and i%lights == 0:
            f.box(x,d,z+.05,.042,.042,.03,'Llum de barana')
    for (a,b,z),(p,q,y) in zip(points,points[1:]):
        for h in (.08,.15,.21):
            f.tube((a,b,z+h),(p,q,y+h),.005,'Acer',n=3)
        f.tube((a,b,z+.28),(p,q,y+.28),.024,'Fusta clara',n=4)


def seat(f, w=.6):
    for d,z,h in ((0.,.15,.03),(.075,.25,.09)):
        f.box(0.,d,z,w,.17 if h < .05 else .02,h,'Fusta clara')
    for s in (-1,1):
        f.box(s*.4*w,.02,.07,.03,.14,.14,'Ferro')


def pont_del_petroli(rng):
    """Two joined concrete T-beams on raking piles, and the ring of 2026 on its eleven tubes."""
    f, w, end = pont, .84, llarg-radi+.1
    # The deck: concrete below, planks on top.
    steps = [.04+(end-.04)*i/40 for i in range(41)]
    section = ((-.5,-.02),(-.5,-.09),(-.36,-.1),(-.34,-.23),(-.17,-.23),(-.15,-.1),(.15,-.1),(.17,-.23),(.34,-.23),(.36,-.1),(.5,-.09),(.5,-.02))
    for a,b in zip(steps,steps[1:]):
        lo, hi = rasant(a), rasant(b)
        for (p,z),(q,y) in zip(section,section[1:]):
            f.face([(a,p*w,lo+z),(b,p*w,hi+z),(b,q*w,hi+y),(a,q*w,lo+y)],'Formigó')
    n = round((end+.18)/.13)
    for i in range(n):
        a, b = [-.18+(end+.18)*(i+k)/n for k in (.04,.96)]
        f.face([(a,-w*.5,rasant(a)),(b,-w*.5,rasant(b)),(b,w*.5,rasant(b)),(a,w*.5,rasant(a))],'Tarima %d'%rng.choice((0,0,1,2)))
    for s in (-1,1):
        rail(f,[(u,s*w*.47,rasant(u)) for u in np.arange(.15,end-.05,.42).tolist()],2)
    for u in trams:
        top = rasant(u)-.23
        f.box(u,0.,top-.06,.26,.94,.13,'Formigó')
        for i in (-1,1):
            for j in (-1,1):
                foot, knee = (u+i*.3,j*.34), (u+i*.07,j*.3)
                mid = tuple(foot[k]+(knee[k]-foot[k])*(1.3+.24)/(top+1.24) for k in (0,1))
                f.tube((*foot,-1.3),(*mid,.3),.062,'Formigó moll',n=7)
                f.tube((*mid,.3),(*knee,top-.1),.06,'Formigó',n=7)
    # The head: a steel ring with sloping flanks that lets the waves through, decked in timber.
    g, m = f.child(llarg,0.,0.), 48
    def at(r, i, z):
        return r*cos(2*pi*i/m), r*sin(2*pi*i/m), alt+z
    flank = ((radi,0.),(radi,-.09),(radi-.42,-.31),(ull+.3,-.31),(ull,-.07),(ull,0.))
    for i in range(m):
        for (p,z),(q,y) in zip(flank,flank[1:]):
            g.face([at(p,i,z),at(q,i,y),at(q,i+1,y),at(p,i+1,z)],'Acer pintat')
        for k in range(4):
            p, q = [ull+(radi-ull)*(k+e)/4 for e in (.02,.98)]
            j = .5*(k%2)
            g.face([at(p,i+j+.03,.004),at(q,i+j+.03,.004),at(q,i+j+.97,.004),at(p,i+j+.97,.004)],'Tarima %d'%rng.choice((0,0,1,2)))
    for i in range(11):
        a, r = (2*pi*(i+.5)/8,1.5) if i < 8 else (2*pi*(i-8)/3+.5,1.02)
        x, d = r*cos(a), r*sin(a)
        g.tube((x,d,-1.3),(x,d,.28),.102,'Formigó moll',n=10)
        g.tube((x,d,.28),(x,d,alt-.28),.1,'Acer pintat',n=10)
    gap = .5*w/radi
    rail(g,[((radi-.06)*cos(a),(radi-.06)*sin(a),alt) for a in np.linspace(-pi+gap,pi-gap,33).tolist()],1)
    rail(g,[((ull+.05)*cos(a),(ull+.05)*sin(a),alt) for a in np.linspace(0.,2*pi,17).tolist()],2)
    # The weather station on its mast.
    g.tube((1.8,-.55,alt),(1.8,-.55,alt+1.5),.022,'Blanc',.014,n=6)
    g.tube((1.6,-.55,alt+1.42),(2.,-.55,alt+1.42),.01,'Blanc',n=4)
    for x in (1.6,2.):
        g.lump(x,-.55,alt+1.48,.045,.045,.03,'Ferro',n=6,bands=2)
    g.box(1.8,-.55,alt+.95,.12,.09,.14,'Blanc')
    for a in (-150.,-40.,40.,150.):
        t = radians(a)
        seat(g.child(1.12*cos(t),1.12*sin(t),alt,a-90.),.5)
    folk = Frame('Passejants del pont',*arrel,0.,180.+gir)
    for _ in range(26):
        u = rng.uniform(.6,end-.3)
        person(folk.child(u,rng.uniform(-.27,.27),rasant(u)+.005,rng.choice((90.,-90.))+rng.uniform(-25.,25.)),rng)
    for _ in range(17):
        a, r = rng.uniform(-2.7,2.7), rng.choice((1.83,1.8,1.45,1.05))
        person(folk.child(llarg+r*cos(a),r*sin(a),alt+.01,degrees(a)-90.+rng.uniform(-30.,30.)),rng)
    for u in (2.6,6.,9.4,12.8,16.2):
        glow(f,'Pont del Petroli',(u,0.,rasant(u)+.42),5.,.08,'ffc582')
    for a in (-1.6,0.,1.6):
        glow(f,'Plataforma del pont',(llarg+1.4*cos(a),1.4*sin(a),alt+.42),6.,.08,'ffc582')


# --- Palms, tamarisks and street trees --------------------------------------------------------------

def palm(f, h, rng, near=True):
    """Feathered fronds close by, plain folded ones farther off."""
    lean = rng.uniform(-.05,.05)*h
    r = .042*h**.6
    f.tube((0.,0.,-.02),(lean*.4,0.,h*.5),r*1.15,'Escorça',r*.9,n=7 if near else 5)
    f.tube((lean*.4,0.,h*.5),(lean,0.,h),r*.9,'Escorça',r*.85,n=7 if near else 5)
    crown = f.child(lean,0.,h,name='Crown clusters • palmeres')
    first = len(crown.parts.faces)
    crown.lump(0.,0.,0.,r*1.6,r*1.6,r*1.8,'Palma 1',rng,n=6)
    count = 22 if near else 15
    for i in range(count):
        a, y = 2.39996*i, i/(count-1.)
        length = .62*h**.55*rng.uniform(.86,1.12)*(1.-.22*y)
        mat = 'Palma %d'%min(6,int(1.2+3.4*y+rng.random()*1.8))
        def at(t):
            q = length*t*(1.-.18*y*t)
            return q*cos(a),q*sin(a),length*((.5+.75*y)*t-(1.15-.55*y)*t*t)
        steps = 7 if near else 4
        spine = [at(j/steps) for j in range(steps+1)]
        for j in range(steps):
            p, q = spine[j], spine[j+1]
            u, v = [(.07 if near else .15)*length*sin(pi*(.08+.9*k/steps)) for k in (j,j+1)]
            for s in (-1,1):
                edge = [(p[0]-s*u*sin(a),p[1]+s*u*cos(a),p[2]-.6*u),(q[0]-s*v*sin(a),q[1]+s*v*cos(a),q[2]-.6*v)]
                crown.face([p,q,edge[1],edge[0]][::s],mat)
                if near and j:
                    leaf(crown,p,length*(.3-.022*j),length*.045,a+s*(1.15-.07*j),-length*(.1+.02*j),mat)
    crown.finish_crown(first)


def tree(f, name, family, h, r, rng, count=7, flat=.62):
    """A broadleaf crown made of sprays around a short trunk."""
    f.tube((0.,0.,-.02),(.03*h,0.,h*.62),.05*h**.7,'Escorça',.03*h**.7,n=6)
    crown = f.child(name=name)
    first = len(crown.parts.faces)
    for i in range(count):
        a, q = 2.39996*i+rng.random(), r*.62*sqrt((i+.3)/count)
        s = r*rng.uniform(.4,.56)
        crown.spray(q*cos(a),q*sin(a),h*.78+(r*.3-q*.42)*flat+rng.uniform(-.04,.04)*h,s,s,s*flat,'%s %d'%(family,rng.randint(2,4)),rng,n=6)
    crown.finish_crown(first)


# --- El Passeig Marítim ---------------------------------------------------------------------------------

fi = 33.                                                     # where the promenade ends, beyond the marina


def fanal(f, h=1.5, light=False, watts=9.):
    """The lamps of the promenade: a white post with two arms."""
    lathe(f,[(0.,.05),(.1,.045),(.14,.026),(h*.96,.016)],'Blanc',6)
    for s in (-1,1):
        f.line([(0.,0.,h*.9),(0.,s*.14,h*.98),(0.,s*.28,h*.97)],.011,'Blanc',n=4)
        f.lump(0.,s*.3,h*.95,.065,.065,.045,'Fanal',n=7)
    if light:
        glow(f,'Fanals del passeig',(0.,0.,h*.86),watts,.14,'ffca8a',evening=.3)


def stairs(f, w, z0, z1, mat='Pedra clara'):
    """Steps from the promenade down to the sand, towards -d."""
    n = max(4,round((z0-z1)/.075))
    for i in range(n):
        z = z0-(z0-z1)*(i+1)/(n+1)
        f.box(0.,-.02-.11*(i+.5),(z+z1)*.5-.15,w,.11,z-z1+.3,mat)


accessos = (-52.,-36.5,-22.,-9.,8.5)                         # stairs to the beach, with a boardwalk over the sand


def passeig_maritim(rng):
    f = Pendent('Passeig Marítim')
    near = [t for t in np.arange(-70.,fi,1.).tolist()]
    line = tram(-70.,fi,.75)
    sweep(f,line,((-.06,-.95),(-.06,.05),(.16,.05),(.16,.0)),('Pedra clara','Blanc','Blanc'))             # sea wall and coping
    sweep(f,line,((.16,.0),(1.42,.0)),'Paviment')
    sweep(f,line,((1.42,.004),(1.94,.004)),'Carril bici')
    sweep(f,line,((1.94,.0),(2.4,.0)),'Paviment fosc')
    for r in (1.42,1.94):
        sweep(f,line,((r-.02,.012),(r+.02,.012)),'Blanc')
    for t in np.arange(-69.5,fi,1.5).tolist():                                                        # bands of darker slabs
        if in_view(*vial(t)):
            f.face([(*vial(t,.2),.008),(*vial(t,1.38),.008),(*vial(t+.1,1.38),.008),(*vial(t+.1,.2),.008)],'Paviment fosc')
    for t in accessos:
        g = al_passeig('Escales a la platja',t,-.06)
        x, d = vial(t,-.7)
        z = on_sand(x,d)[0]-float(nivell(d))-cota*far(d)
        stairs(g,1.3,.05,z)
        # Planks over the sand.
        h = Frame('Passeres de la platja')
        reach = -on_sand(*vial(t))[1]-3.1
        for i in range(max(0,int((reach-.7)/.2))):
            r = -.75-.2*i
            p = [vial(t+s*.3,r-e) for s,e in ((-1,.17),(1,.17),(1,0.),(-1,0.))]
            h.face([(x,d,on_sand(x,d)[0]+.03) for x,d in p][::-1],'Fusta grisa')
        x, d = vial(t+.55,-.75-.2*max(0,int((reach-.7)/.2)))
        k = Frame('Dutxes',x,d,on_sand(x,d)[0])
        k.box(0.,0.,.015,.44,.44,.03,'Formigó')
        k.tube((0.,0.,0.),(0.,0.,.62),.022,'Acer',n=6)
        k.tube((0.,0.,.6),(.1,-.05,.6),.012,'Acer',n=4)
    n = 0
    for t in np.arange(-68.7,fi,3.4).tolist():
        if in_view(*vial(t),1.) and min(abs(t-a) for a in accessos) > .9:
            fanal(al_passeig('Fanals del passeig',t,.3),1.55*far(vial(t)[1]),n%2 == 0 or -8. < t < 26.,30.)
            n += 1
    for t in np.arange(-66.,fi,3.4).tolist():
        if in_view(*vial(t),1.) and min(abs(t-a) for a in accessos) > 1.:
            seat(al_passeig('Bancs del passeig',t,.5),.7)
    folk = Pendent('Passejants')
    for k in range(105):
        t = rng.uniform(-66.,fi-1.) if k%3 else rng.uniform(-6.,14.)
        x, d = vial(t,rng.uniform(.35,1.35))
        if in_view(x,d,.5,.2):
            person(folk.child(x,d,.005,rng.choice((0.,180.))+rumb(t)+90.+rng.uniform(-25.,25.)),rng,.42*far(d))
    bikes = Pendent('Ciclistes')
    for i,t in enumerate(np.arange(-63.,fi-3.,5.3).tolist()):
        x, d = vial(t+rng.uniform(-1.5,1.5),1.56+.24*(i%2))
        if in_view(x,d,.5,.2):
            cyclist(bikes.child(x,d,.01,rumb(t)+180.*(i%2)),rng,.75*far(d))
    # Palms towards the sea, tamarisks along the railway.
    for i,t in enumerate(np.arange(-68.4,fi,2.35).tolist()):
        t += rng.uniform(-.25,.25)
        x, d = vial(t,.86 if i%2 else .74)
        if in_view(x,d,3.,2.) and min(abs(t-a) for a in accessos) > .5 and not -.7 < t < 6. and not (5. < t < 24. and i%2):
            g = Pendent('Troncs de les palmeres',x,d,0.,rng.uniform(0.,360.))
            g.box(0.,0.,.004,.42,.42,.012,'Escorça')
            palm(g,rng.uniform(2.1,2.9)*far(d)*(.84 if t > 4. else 1.),rng,d < 10.)
    for i,t in enumerate(np.arange(-68.,fi,1.9).tolist()):
        t += rng.uniform(-.4,.4)
        x, d = vial(t,2.2)
        if in_view(x,d,2.,1.5) and not -1. < t < 1.2 and not 3.4 < t < 24.6:
            tree(Pendent('Troncs dels tamarius',x,d,0.,rng.uniform(0.,360.)),'Crown clusters • tamarius','Tamariu',rng.uniform(.95,1.3)*far(d),rng.uniform(.55,.75)*far(d),rng,6,.7)


def baladres():
    """Oleanders along the wall of the railway, most of them in flower."""
    f, rng = Pendent('Quayside planting • baladres'), Random(83)
    for t in np.arange(-66.,fi-.5,1.15).tolist():
        x, d = vial(t+rng.uniform(-.25,.25),2.22)
        if in_view(x,d,.4,.8):
            k = far(d)*rng.uniform(.85,1.2)
            f.spray(x,d,.17*k,.33*k,.24*k,.2*k,'Baladre %d'%rng.choice((2,3,4,4)),rng,n=6)


def front_del_besos(rng):
    """Beyond the marina the path goes on behind the narrower beaches, past the power station and the Fòrum."""
    f, line = Pendent('Front litoral del Besòs'), tram(fi-.6,96.,1.5)
    sweep(f,line,((-.22,-.95),(-.02,.1),(.14,.1),(.14,.02),(1.3,.02)),('Escullera clara','Blanc','Blanc','Paviment'))
    for i,t in enumerate(np.arange(fi+1.,66.,1.9).tolist()):
        x, d = vial(t,.6)
        k = far(d)
        if 38. < t < 49.6:                                           # the wharf of the power station
            continue
        if i%3 == 2:
            g = Pendent('Fanals del port',x,d,0.)
            g.tube((0.,0.,0.),(0.,0.,1.3*k),.02,'Blanc',n=4)
            g.lump(0.,0.,1.32*k,.06*k,.06*k,.05*k,'Fanal',n=5,bands=2)
        else:
            palm(Pendent('Troncs de les palmeres',x,d,0.,rng.uniform(0.,360.)),rng.uniform(1.4,1.8)*k,rng,False)
    # Umbrella pines where the tracks turn inland behind the power station.
    for t,r,h in ((34.6,2.4,1.5),(35.8,4.9,1.6),(36.8,2.9,1.4),(37.8,4.2,1.7),(38.8,2.2,1.5),(39.6,3.6,1.8),(40.4,5.,1.6),(41.2,2.8,1.5),(41.6,4.4,1.7),(38.6,5.6,1.6),(42.6,5.6,1.8),(36.2,1.5,1.3)):
        x, d = vial(t,r)
        tree(Pendent('Troncs dels pins',x,d,0.,rng.uniform(0.,360.)),'Pinus pinea • front litoral','Pi',h*far(d)*1.1,.75*far(d),rng,6,.5)


def el_mico():
    """The monkey of the label, cast in bronze: he sits on a block of concrete with the bottle in his left hand."""
    x, d = vial(4.5,.62)
    f = Pendent('El mico',x,d,0.,rumb(4.5)+180.)
    f.box(0.,0.,.27,.52,.5,.54,'Formigó')
    f.box(0.,-.255,.3,.3,.012,.2,'Bronze')
    g = f.child(0.,0.,.54)
    g.lump(0.,.05,.12,.17,.17,.12,'Bronze',n=8,bands=4)                      # seat
    g.lump(0.,.05,.32,.14,.12,.2,'Bronze',n=8,bands=4)                       # chest
    g.lump(0.,.0,.57,.095,.1,.11,'Bronze',n=8,bands=4)                       # head
    g.lump(0.,-.085,.54,.05,.04,.045,'Bronze',n=6,bands=3)
    for s in (-1,1):
        g.lump(s*.1,.02,.58,.03,.02,.04,'Bronze',n=5,bands=2)
        g.line([(s*.1,.0,.1),(s*.16,-.2,.24),(s*.13,-.24,.02)],.045,'Bronze',n=6)
    g.line([(-.13,.03,.44),(-.24,-.08,.32),(-.15,-.22,.3)],.035,'Bronze',n=6)
    g.line([(.13,.03,.44),(.25,-.05,.36),(.2,-.18,.46)],.035,'Bronze',n=6)
    g.tube((.2,-.18,.36),(.2,-.18,.54),.035,'Bronze',.03,n=8)
    g.tube((.2,-.18,.54),(.2,-.18,.62),.014,'Bronze',n=6)
    glow(f,'El mico',(-.5,-.7,.12),3.,.06,'ffcf9a',(0.,0.,.9),dawn=.2,evening=.1)


# --- The railway --------------------------------------------------------------------------------------------

vies = (3.02,3.98)                                           # the two tracks, metres inland of the edge of the promenade


def ferrocarril():
    """The line of 1848 between the promenade and the town, with its catenary."""
    f, line = Pendent('Ferrocarril de la costa'), tram(-70.,40.,.9)
    sweep(f,line,((2.4,.0),(2.4,.24),(2.48,.24),(2.48,.0)),'Calç')
    sweep(f,line,((2.48,-.03),(2.62,.05),(4.38,.05),(4.52,-.03)),'Balast')
    sweep(f,line,((4.52,.0),(4.52,.42),(4.6,.42),(4.6,.0)),'Arrebossat')
    g = Pendent('Vies')
    for r in vies:
        for t in np.arange(-69.,36.,.34).tolist():
            if in_view(*vial(t,r)):
                g.face([(*vial(t,r-.3),.056),(*vial(t,r+.3),.056),(*vial(t+.13,r+.3),.056),(*vial(t+.13,r-.3),.056)],'Travessa')
        for s in (-.19,.19):
            sweep(g,line,((r+s-.018,.05),(r+s-.018,.1),(r+s+.018,.1),(r+s+.018,.05)),'Acer')
    c = Pendent('Catenària')
    posts = np.arange(-66.,38.,5.6).tolist()
    for t in posts:
        for r,s in ((2.62,1),(4.4,-1)):
            x, d = vial(t,r)
            if not in_view(x,d,1.5):
                continue
            c.tube((x,d,0.),(x,d,1.62),.022,'Acer pintat',.016,n=5)
            y, e = vial(t,r+s*.42)
            c.tube((x,d,1.5),(y,e,1.5),.011,'Acer pintat',n=4)
            c.tube((x,d,1.3),(y,e,1.44),.008,'Acer pintat',n=3)
    for a,b in zip(posts,posts[1:]):
        for r in vies:
            for (p,z),(q,y) in (((a,1.28),(b,1.28)),((a,1.47),((a+b)*.5,1.35)),(((a+b)*.5,1.35),(b,1.47))):
                c.tube((*vial(p,r),z),(*vial(q,r),y),.005,'Ferro',n=3)


def tren(t0, r, cars=4, l=4.7):
    """A suburban train of Rodalies: white, orange at the doors and the ends, lit within."""
    f, w = Pendent('Tren de Rodalies'), .34
    for c in range(cars):
        a, b = t0+c*(l+.12), t0+c*(l+.12)+l
        line = tram(a,b,.9)
        sweep(f,line,((r-w*.9,.14),(r-w,.24),(r-w,.42),(r-w,.68),(r-w*.97,.8),(r-w*.62,.95),(r+w*.62,.95),(r+w*.97,.8),(r+w,.14)),
              ('Ferro','Taronja','Blanc','Blanc','Blanc','Gris','Gris','Blanc'))
        for t,turned_to in ((a,-1),(b,1)):
            loop = [(-w*.95,.14),(w*.95,.14),(w*.97,.8),(w*.62,.95),(-w*.62,.95),(-w*.97,.8)]
            f.face([(*vial(t,r+u),z) for u,z in (loop if turned_to < 0 else loop[::-1])],'Blanc')
        n = 9
        for k in range(n):
            u, v = a+l*(k+.14)/n, a+l*(k+.86)/n
            door = k in (2,6)
            for s in (-1,1):
                p, q = (v,u) if s < 0 else (u,v)
                e = r+s*(w+.006)
                if door:
                    f.face([(*vial(p,e),.2),(*vial(q,e),.2),(*vial(q,e),.74),(*vial(p,e),.74)],'Taronja')
                    f.face([(*vial(p+.06*(q-p),e+s*.004),.46),(*vial(q-.06*(q-p),e+s*.004),.46),(*vial(q-.06*(q-p),e+s*.004),.68),(*vial(p+.06*(q-p),e+s*.004),.68)],'Vidre fosc')
                else:
                    f.face([(*vial(p-.16*(q-p),e),.43),(*vial(q+.16*(q-p),e),.43),(*vial(q+.16*(q-p),e),.7),(*vial(p-.16*(q-p),e),.7)],'Vidre fosc')
                    f.face([(*vial(p,e+s*.004),.46),(*vial(q,e+s*.004),.46),(*vial(q,e+s*.004),.67),(*vial(p,e+s*.004),.67)],'Llum del tren')
        f.box(*vial((a+b)*.5,r),1.,.4,.4,.1,'Gris')
    # The cab towards the viewer.
    g = al_passeig('Tren de Rodalies',t0,r).child(0.,0.,0.,90.)
    panel(g,0.,-.012,.62,.56,.28,'Vidre fosc')
    panel(g,0.,-.01,.33,.6,.24,'Taronja')
    for s in (-1,1):
        g.box(s*.24,-.02,.3,.08,.02,.05,'Llum del tren')
    x, d = vial(t0+2.*(l+.12)+1.2,r)
    f.line([(x-.02,d-.2,1.),(x+.02,d+.1,1.16),(x-.02,d-.12,1.28)],.012,'Ferro',n=4)


# --- La fàbrica de l'Anís del Mono ---------------------------------------------------------------------------

def arch(f, x, z, w, h, mat, d=0., n=6):
    """A window with a round head."""
    r = w*.5
    f.face([(x-r,d,z),(x+r,d,z)]+[(x+r*cos(pi*i/n),d,z+h-r*.8+r*.8*sin(pi*i/n)) for i in range(n+1)],mat)


def gable_roof(f, x0, x1, d0, d1, z, rise, mat='Teula', along=True, over=.07):
    """Two slopes over a rectangle, the ridge along x or along d, and the two gables."""
    a, b, c, e = x0-over, x1+over, d0-over, d1+over
    drop = over*rise/(.5*((d1-d0) if along else (x1-x0)))
    if along:
        m = (d0+d1)*.5
        f.face([(a,c,z-drop),(b,c,z-drop),(b,m,z+rise),(a,m,z+rise)],mat)
        f.face([(b,e,z-drop),(a,e,z-drop),(a,m,z+rise),(b,m,z+rise)],mat)
        return [[(x1,d0,z),(x1,d1,z),(x1,m,z+rise)],[(x0,d1,z),(x0,d0,z),(x0,m,z+rise)]]
    m = (x0+x1)*.5
    f.face([(a,e,z-drop),(a,c,z-drop),(m,c,z+rise),(m,e,z+rise)],mat)
    f.face([(b,c,z-drop),(b,e,z-drop),(m,e,z+rise),(m,c,z+rise)],mat)
    return [[(x0,d0,z),(x1,d0,z),(m,d0,z+rise)],[(x1,d1,z),(x0,d1,z),(m,d1,z+rise)]]


def fabrica(rng):
    """The distillery of 1870: brick wings round courtyards, and a pavilion with a mansard of glazed tiles in the middle."""
    f = al_passeig('Fàbrica Anís del Mono',17.4,5.1)
    def wing(x0, x1, d0, d1, h, bays, rise=.55, along=True, roof='Teula'):
        x, l = (x0+x1)*.5, x1-x0
        f.box(x,(d0+d1)*.5,h*.5-.3,l,d1-d0,h+.6,'Maó')
        for z,q in ((h-.05,.1),(h*.5+.02,.045),(.09,.12)):
            f.box(x,(d0+d1)*.5,z,l+.1,d1-d0+.1,q,'Pedra clara')
        for g in gable_roof(f,x0,x1,d0,d1,h,rise,roof,along):
            f.face(g,'Maó')
        for i in range(bays+1):
            f.box(x0+l*i/bays,d0-.03,h*.5,.13,.1,h,'Maó clar')
        for i in range(bays):
            u = x0+l*(i+.5)/bays
            for z,q in ((.2,.52*(h*.5-.2)+.24),(h*.5+.12,.5*h-.32)):
                arch(f,u,z-.03,l/bays*.56,q+.07,'Pedra clara',d0-.012)
                arch(f,u,z,l/bays*.44,q,vidre(rng),d0-.02)
                f.box(u,d0-.024,z+q*.45,.018,.008,q*.86,'Blanc')
        return x0, x1, d0, d1, h
    wing(-5.2,-1.15,0.,1.9,1.9,5)
    wing(1.15,5.2,0.,1.9,1.9,5)
    # The long end of the L, towards the viewer.
    f.box(4.3,3.7,.85-.3,1.8,3.6,2.3,'Maó')
    for g in gable_roof(f,3.4,5.2,1.9,5.5,1.7,.5,'Teula vella',False):
        f.face(g,'Maó')
    for i in range(4):
        g = f.child(5.2,2.35+.88*i,0.,90.)
        for z,q in ((.2,.56),(.98,.5)):
            arch(g,0.,z-.03,.5,q+.07,'Pedra clara',-.012)
            arch(g,0.,z,.4,q,vidre(rng),-.02)
    f.box(4.3,3.7,1.66,1.92,3.72,.08,'Pedra clara')
    g = f.child(5.2,.95,0.,90.)                                                 # gable end of the front wing
    for u in (-.55,0.,.55):
        for z,q in ((.2,.6),(1.07,.56)):
            arch(g,u,z-.03,.42,q+.07,'Pedra clara',-.012)
            arch(g,u,z,.32,q,vidre(rng),-.02)
    arch(g,0.,1.98,.24,.3,'Pedra clara',-.012)
    arch(g,0.,2.,.18,.25,vidres[4],-.02)
    # Sheds behind, round the courtyard.
    for x0,x1,d0,d1,h in ((-5.2,-2.9,1.9,5.6,1.5),(-2.9,-.6,2.5,5.6,1.5),(-.4,3.2,4.1,5.7,1.6)):
        f.box((x0+x1)*.5,(d0+d1)*.5,h*.5-.3,x1-x0,d1-d0,h+.6,'Maó')
        for g in gable_roof(f,x0,x1,d0,d1,h,.42,'Teula clara' if x0 < -3. else 'Teula',x1-x0 > 3.):
            f.face(g,'Maó')
    # The pavilion.
    w, h, out = 2.3, 2.35, -.24
    f.box(0.,1.05+out*.5,h*.5-.3,w,2.1-out,h+.6,'Maó')
    for z,q in ((h-.05,.14),(h*.5+.12,.06),(.1,.14)):
        f.box(0.,1.05+out*.5,z,w+.14,2.1-out+.14,q,'Pedra clara')
    for u in (-1.05,-.52,.52,1.05):
        f.box(u,out-.04,h*.5,.14,.12,h,'Maó clar')
    arch(f,0.,.02,.94,1.28,'Pedra clara',out-.014,10)                             # the glazed doorway with the medallion of the brand
    arch(f,0.,.02,.78,1.18,vidres[5],out-.022,10)
    for u in (-.2,0.,.2):
        f.box(u,out-.026,.5,.02,.01,.98,'Porta')
    f.box(0.,out-.026,.74,.78,.01,.03,'Porta')
    for u in (-.79,.79):
        for z,q in ((.24,.72),(1.5,.6)):
            arch(f,u,z-.03,.34,q+.07,'Pedra clara',out-.014)
            arch(f,u,z,.26,q,vidre(rng,True),out-.022)
    m = f.child(0.,out-.03,1.78)
    for r,mat,e in ((.3,'Pedra clara',0.),(.24,'Rajola verda',-.01),(.13,'Or',-.02)):
        m.face([(r*cos(2*pi*i/16),e,r*sin(2*pi*i/16)) for i in range(16)],mat)
    n = 6
    for i in range(n):                                                          # rows of glazed tiles, green and brown
        k, q = [(i+e)/n for e in (0.,1.)]
        a, b = [(w*.5+.1-.42*v**1.5,1.05-out*.5+.1-.42*v**1.5,h+.02+.95*v) for v in (k,q)]
        c = 1.05+out*.5
        ring = [[(s*p[0],c+e*p[1],p[2]) for s,e in ((-1,-1),(1,-1),(1,1),(-1,1))] for p in (a,b)]
        for j in range(4):
            f.face([ring[0][j],ring[0][(j+1)%4],ring[1][(j+1)%4],ring[1][j]],'Rajola bruna' if i == 4 else 'Rajola verda')
    c, (p,q,z) = 1.05+out*.5, b
    f.box(0.,c,z+.03,2.*p+.1,2.*q+.1,.08,'Pedra clara')
    f.box(0.,c,z+.1,2.*p-.1,2.*q-.1,.08,'Teula vella')
    for u in (-.55,.55):
        g = f.child(u,out+.04,h+.12)
        g.box(0.,.1,.2,.34,.34,.44,'Pedra clara')
        arch(g,0.,.06,.22,.34,vidres[4],-.08)
        g.lump(0.,.02,.44,.2,.12,.08,'Pedra clara',n=8,bands=4)
    f.tube((0.,c,z+.1),(0.,c,z+1.),.018,'Blanc',.01,n=5)
    for u in (-3.2,3.2):
        glow(f,'Fàbrica Anís del Mono',(u,-.5,.15),7.,.12,'ffb878',(u,.4,1.6),dawn=.3,evening=.12)
    glow(f,'Fàbrica Anís del Mono',(0.,-1.,.5),9.,.12,'ffc48a',(0.,.4,2.),dawn=.3,evening=.12)


# --- La platja ---------------------------------------------------------------------------------------------------

ocupat = []                                                  # what stands on the sand already, as (x, d, radius)


def lliure(x, d, r):
    if any(hypot(x-a,d-b) < r+q for a,b,q in ocupat):
        return False
    ocupat.append((x,d,r))
    return True


def parasol(f, r, cloth, other='Blanc', h=.6):
    f.tube((0.,0.,-.05),(.04,0.,h+.12),.011,'Blanc',n=4)
    for i in range(8):
        a, b = 2*pi*i/8, 2*pi*(i+1)/8
        f.face([(r*cos(a)+.03,r*sin(a),h-.04*cos(a)),(r*cos(b)+.03,r*sin(b),h-.04*cos(b)),(.04,0.,h+.13)],cloth if i%2 else other)


tendals = (('Vermell','Blanc'),('Blau','Blanc'),('Groc','Blanc'),('Verd','Blanc'),('Taronja','Groc'),('Turquesa','Blanc'),('Blau clar','Blau'),('Rosa','Blanc'),('Groc','Groc'),('Vermell','Vermell'),('Lila','Blanc'))


def banyistes(rng):
    """Towels and sunshades on the dry sand, a few people at the water's edge and in the sea."""
    folk, shade = Frame('Banyistes'), Frame('Para-sols')
    def place(x, d, k, party):
        z, off = on_sand(x,d)
        if off > -1.35 or x > across(passeig_x,d)-.95 or not in_view(x,d,.4,.3) or not lliure(x,d,.62*k):
            return False
        turn = rng.uniform(0.,360.)
        if party:
            parasol(shade.child(x,d,z,rng.uniform(0.,360.)),.4*k,*rng.choice(tendals),h=.6*k)
        for i in range(rng.choice((1,2,2,3)) if party else 1):
            a = radians(turn)+2.1*i
            u, v = x+(.42*k*cos(a) if party else 0.), d+(.42*k*sin(a) if party else 0.)
            g = folk.child(u,v,on_sand(u,v)[0],rng.uniform(-40.,40.)+(180. if rng.random() < .5 else 0.)+20.)
            bather(g,rng,rng.choice(('lie','lie','sit','sit','stand')) if party else rng.choice(('stand','stand','lie','sit')),.43*k)
        return True
    n = 0
    for _ in range(1500):
        d = rng.uniform(-64.,-3.6)
        q = rng.random()                                             # most of them close to the water
        n += place(across(vora_x,d)+1.4+(across(passeig_x,d)-across(vora_x,d)-2.4)*q**1.35,d,1.,n%4 != 3)
        if n > 112:
            break
    n = 0
    for _ in range(500):
        t = rng.uniform(2.4,18.8)
        n += place(*platja(t,rng.uniform(.9,4.6)),far(9.),n%3 != 2)
        if n > 34:
            break
    # Where the waves run out.
    for i in range(64):
        d = rng.uniform(-62.,11.)
        off = rng.uniform(-.7,1.)
        x = across(vora_x,d)-off
        if abs(d+2.6) > 1.3:
            z, off = on_sand(x,d)
            if off < .35:
                bather(folk.child(x,d,max(z,float(nivell(d))-.05),rng.uniform(0.,360.)),rng,'stand')
            else:
                bather(folk.child(x,d,float(nivell(d))+.02,rng.uniform(0.,360.)),rng,'wade')
    # Swimmers inside the line of buoys.
    swim = Frame('Nedadors')
    for _ in range(17):
        d = rng.uniform(-58.,7.)
        x = across(vora_x,d)-rng.uniform(2.6,8.)
        if min(hypot(x-a,d-b) for a,b,_ in cames) < .8:
            continue
        g = swim.child(x,d,float(nivell(d)),rng.uniform(0.,360.))
        skin = rng.choice(('Pell','Pell clara','Pell morena'))
        g.lump(0.,0.,.05,.045,.045,.06,rng.choice(('Cabell','Cabell','Cabell clar','Groc','Vermell')),n=6,bands=3)
        g.lump(-.09,0.,.01,.1,.06,.03,skin,n=6,bands=2)
        g.line([(-.02,.06,.02),(.09,.1,.09),(.19,.07,.0)],.018,skin,n=4)


def ranxo(rng):
    """Sunbeds for hire under thatched shades, in rows square to the sea."""
    f = Frame('Hamaques')
    for i in range(5):
        for j in range(3):
            x, d = 6.6+.12*i+1.5*j, -41.6+1.62*i-.3*j
            z, _ = on_sand(x,d)
            lliure(x,d,.75)
            g = f.child(x,d,z,-8.)
            g.tube((0.,0.,-.05),(0.,0.,.66),.02,'Fusta',n=5)
            lathe(g,[(.56,.5),(.6,.44),(.74,.12),(.8,.03)],'Canyís',9)
            for s in (-1,1):
                b = g.child(s*.28,-.02,0.)
                b.box(0.,-.06,.12,.22,.46,.03,'Blau')
                b.face([(-.11,.17,.13),(.11,.17,.13),(.11,.32,.27),(-.11,.32,.27)],'Blau')
                for u in (-.09,.09):
                    for v in (-.24,.12):
                        b.box(u,v,.055,.02,.02,.11,'Blanc')
                if rng.random() < .45:
                    b.lump(0.,.02,.17,.07,.13,.04,rng.choice(teles),n=6,bands=2)
                    b.tube((0.,-.06,.16),(0.,-.24,.15),.045,rng.choice(('Pell','Pell morena')),.03,n=5)
                    b.lump(0.,.2,.23,.04,.045,.045,'Cabell',n=6,bands=2)


def voleibol(x, d, turn, rng):
    """A net on the sand, lines of blue tape and players waiting for the serve."""
    z, _ = on_sand(x,d)
    f = Frame('Voleibol platja',x,d,z,turn)
    lliure(x,d,1.7)
    for s in (-1,1):
        f.tube((0.,s*1.1,-.05),(0.,s*1.1,.68),.022,'Blau marí',n=6)
    for h in (.38,.45,.52,.59,.66):
        f.tube((0.,-1.1,h),(0.,1.1,h),.008 if h in (.38,.66) else .004,'Groc' if h in (.38,.66) else 'Blanc',n=3)
    for i in range(1,12):
        v = -1.1+2.2*i/12
        f.tube((0.,v,.38),(0.,v,.66),.003,'Blanc',n=3)
    for a,b in (((-1.9,-.95),(1.9,-.95)),((1.9,-.95),(1.9,.95)),((1.9,.95),(-1.9,.95)),((-1.9,.95),(-1.9,-.95))):
        u, v = b[0]-a[0], b[1]-a[1]
        n = hypot(u,v)
        f.box((a[0]+b[0])*.5,(a[1]+b[1])*.5,.03,max(.04,abs(u)),max(.04,abs(v)),.012,'Blau')
    for u,v in ((-1.2,-.45),(-1.,.5),(1.05,-.4),(1.35,.45)):
        bather(f.child(u,v,.0,90. if u < 0 else -90.),rng,'stand')


def socorristes():
    """The chair of the lifeguards with the green flag, and their hut."""
    x, d = 5.4, -24.6
    z, _ = on_sand(x,d)
    f = Frame('Torre de vigilància',x,d,z,62.)
    lliure(x,d,.8)
    for u in (-1,1):
        for v in (-1,1):
            f.tube((u*.3,v*.3,-.05),(u*.17,v*.17,.82),.026,'Blanc',n=5)
    for h in (.25,.5):
        for s in (-1,1):
            f.box(s*.24,0.,h,.03,.44,.03,'Blanc')
    f.box(0.,0.,.84,.5,.46,.05,'Vermell')
    f.box(0.,.16,1.02,.36,.04,.34,'Vermell')
    f.box(0.,.02,.95,.36,.3,.04,'Vermell')
    bather(f.child(0.,.02,.96),Random(4),'sit',.38,False)
    f.tube((-.23,.23,.84),(-.23,.23,1.75),.012,'Blanc',n=4)
    f.face([(-.23,.23,1.5),(.16,.25,1.48),(.16,.25,1.72),(-.23,.23,1.74)],'Verd')
    parasol(f.child(.1,.1,.95),.42,'Vermell','Blanc',.55)
    x, d = 9.7, -27.4
    z, _ = on_sand(x,d)
    f = Frame('Salvament',x,d,z,-72.)
    lliure(x,d,1.1)
    f.box(0.,0.,.42,1.1,.8,.72,'Blanc')
    f.box(0.,0.,.8,1.24,.94,.05,'Vermell')
    panel(f,-.2,-.41,.4,.3,.56,'Vermell')
    panel(f,.27,-.41,.52,.34,.24,vidres[2])
    for w,h in ((.24,.07),(.07,.24)):
        panel(f.child(.55,0.,0.,90.),0.,-.006,.45,w,h,'Vermell')


def xiringuito(rng):
    """The beach bar: slatted timber under a flat canopy, stools, tables and strings of lamps."""
    x, d = 8.35, -18.4
    z, _ = on_sand(x,d)
    f = Frame('Xiringuito',x,d,z,-66.)
    for u in (-1.6,0.,1.6):
        lliure(*world(f,u,-.5),1.25)
    f.box(0.,-.45,.03,4.,2.6,.1,'Tarima 0')
    f.box(0.,.3,.5,2.3,.85,.86,'Fusta clara')
    for i in range(9):
        f.box(0.,-.13,.12+.045*i,2.32,.012,.024,'Fusta')
    panel(f,0.,-.136,.7,2.1,.3,vidres[5])
    f.box(0.,-.2,.53,2.3,.22,.04,'Blanc')
    for i in range(5):
        f.lump(-.8+.4*i,-.02,.62,.035,.035,.07,('Verd','Taronja','Vermell','Verd','Groc')[i],n=5,bands=2)
    for u in (-1.85,1.85):
        for v in (-1.6,.8):
            f.tube((u,v,.05),(u,v,1.12),.028,'Blanc',n=5)
    f.box(0.,-.4,1.14,3.9,2.6,.05,'Canyís')
    f.box(0.,-1.72,1.12,3.94,.05,.12,'Turquesa')
    for i in range(5):
        g = f.child(-.8+.4*i,-.42,.08)
        g.tube((0.,0.,0.),(0.,0.,.26),.014,'Ferro',n=4)
        g.tube((0.,0.,.26),(0.,0.,.29),.07,'Turquesa',n=8)
        if i in (0,1,3):
            person(g.child(0.,.02,.08,rng.uniform(-20.,20.)),rng,.4)
    for u,v in ((-1.35,-1.25),(0.,-1.3),(1.35,-1.2),(-2.6,-1.),(2.6,-.9)):
        g = f.child(u,v,.08 if abs(u) < 2 else 0.)
        g.tube((0.,0.,0.),(0.,0.,.22),.016,'Ferro',n=4)
        g.tube((0.,0.,.22),(0.,0.,.24),.16,'Blanc',n=9)
        if abs(u) > 2:
            parasol(g,.46,'Turquesa','Blanc',.66)
        for k in range(3):
            a = 2.1*k+u
            g.box(.27*cos(a),.27*sin(a),.09,.1,.1,.02,'Fusta')
            if rng.random() < .75:
                bather(g.child(.28*cos(a),.28*sin(a),-.02,degrees(a)-90.),rng,'sit',.4,False)
    for a,b in (((-1.85,-1.6),(1.85,-1.6)),((-1.85,-1.6),(-3.1,-1.9)),((1.85,-1.6),(3.1,-1.8))):
        for i in range(9):
            q = i/8.
            f.lump(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q,1.08-.16*sin(pi*q)+(.05 if abs(b[0]) > 2 else 0.),.022,.022,.026,'Fanal',n=5,bands=2)
    for u in (-3.1,3.1):
        f.tube((u,-1.9 if u < 0 else -1.8,0.),(u,-1.9 if u < 0 else -1.8,1.16),.02,'Blanc',n=5)
    glow(f,'Xiringuito',(-1.,-.9,.9),7.,.12,'ffc07a',evening=.35)
    glow(f,'Xiringuito',(1.,-.9,.9),7.,.12,'ffc07a',evening=.35)


# --- Boats -----------------------------------------------------------------------------------------------------------

def canvas(f, a, b, c, belly, mat, n=4, stripe=None):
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
            f.face([low[i],low[i+1],up[i+1],up[i]],stripe if stripe and j == 2 else mat)


def hull(f, l, beam, paint, stripe, sheer=1., transom=False, deck='Fusta'):
    """Swept hull along x with a sheer stripe, a gunwale and an inboard side."""
    last = None
    for u,b,h in ((-.49,.72 if transom else .3,.97),(-.4,.9 if transom else .66,.87),(-.2,.99,.8),(0.,1.,.76),
                  (.2,.9,.82),(.36,.64,.97),(.46,.27,1.14),(.512,.013,1.34)):
        r, top = beam*.5*b, h*sheer*l*.143
        rails = ((.0,-.11*l),(.72,-.035*l),(.95,.4*top),(1.02,.88*top),(1.05,top),(.9,top),(.86,.76*top))
        flanks = [[((u*.98 if j < 2 else u)*l,s*r*w,z) for j,(w,z) in enumerate(rails)] for s in (-1,1)]
        if last:
            for k,part in enumerate(flanks):
                for j,tone in enumerate(('Obra viva',paint,paint,stripe,stripe,'Fusta')):
                    quad = [last[k][j],part[j],part[j+1],last[k][j+1]]
                    f.face(quad[::-1] if k else quad,tone)
            f.face([last[0][-1],flanks[0][-1],flanks[1][-1],last[1][-1]],deck)
        else:
            f.face(flanks[0]+flanks[1][:0:-1],paint)
        last = flanks


def pati(f, l, band, wind=0., rng=None, racing=False):
    """The patí de vela, born on this beach: two slender hulls, five benches, one raked mast and a single sail without a boom."""
    for s in (-1,1):
        rings = [(-.5,.014,.07),(-.3,.05,.075),(0.,.056,.08),(.3,.044,.09),(.5,.006,.13)]
        points = [(u*l,s*.14*l+k*w*l,z*l*e) for u,w,z in rings for k,e in ((-1,1.),(1,1.),(.6,.0),(-.6,.0))]
        f.shape(points,[(4*j+i,4*j+(i+1)%4,4*j+4+(i+1)%4,4*j+4+i) for j in range(4) for i in (1,2,3)],'Blanc')
        for (u,w,z),(v,q,y) in zip(rings,rings[1:]):
            f.face([(u*l,s*.14*l-w*l,z*l),(v*l,s*.14*l-q*l,y*l),(v*l,s*.14*l+q*l,y*l),(u*l,s*.14*l+w*l,z*l)],band)
    for u in (-.34,-.2,-.04,.1,.24):
        f.box(u*l,0.,.1*l,.055*l,.36*l,.016*l,'Fusta clara')
    head = (-.13*l,.03*l*wind,1.2*l)
    f.tube((.09*l,0.,.1*l),head,.011*l,'Acer',.006*l,n=5)
    for s in (-1,1):
        f.tube((.02*l,s*.16*l,.1*l),(-.07*l,.02*l*wind,.9*l),.003*l,'Ferro',n=3)
    f.tube((.42*l,0.,.1*l),(-.05*l,.02*l*wind,.86*l),.003*l,'Ferro',n=3)
    if wind:
        if racing:
            # A dyed lower panel, a narrow cream band, then white sailcloth.
            a,b,c = (.075*l,0.,.17*l),(-.47*l,.14*l*wind,.16*l),(-.12*l,.03*l*wind,1.17*l)
            def at(u,t):
                y = .14*l*wind*(1-t)*sin(pi*u)*sin(pi*(.26+.69*t))
                return tuple((a[k]+(b[k]-a[k])*u)*(1-t)+t*c[k]+(y if k==1 else 0.) for k in range(3))
            last = 0.
            for t,m in ((.18,band),(.216,'Blanc'),(.28,band),(.47,'Vela'),(.63,'Vela'),(.7,band),(.86,'Vela'),(1.,'Vela')):
                for j in range(6):
                    u,v = j/6,(j+1)/6
                    edge = [at(u,last),at(v,last),at(v,t)]
                    f.face(edge+[at(u,t)] if t<1. else edge,m)
                last = t
            f.tube((.04*l,0.,.1*l),a,.007*l,'Ferro',n=3)
            f.tube((-.38*l,0.,.1*l),b,.005*l,'Ferro',n=3)
            f.face([head,(-.33*l,.05*l*wind,1.165*l),(-.128*l,.03*l*wind,1.136*l)],band)
        else:
            canvas(f,(.075*l,0.,.17*l),(-.47*l,.12*l*wind,.16*l),(-.12*l,.03*l*wind,1.17*l),(0.,.11*l*wind,0.),'Vela',5,band)
        if rng:
            bather(f.child(-.24*l,-.13*l*wind,.1*l,180. if wind > 0 else 0.),rng,'sit',.42,False)


def llagut(f, l, paint, stripe, rng):
    """A small boat of the local fishermen, a nose at the bow and nets amidships."""
    hull(f,l,.36*l,paint,stripe,1.25,False,'Fusta')
    for u in (-.22,.06):
        f.box(u*l,0.,.13*l,.07*l,.29*l,.022*l,'Fusta clara')
    f.tube((.47*l,0.,.14*l),(.5*l,0.,.27*l),.022*l,stripe,n=5)
    f.lump(-.08*l,0.,.14*l,.09*l,.1*l,.05*l,rng.choice(('Taronja','Turquesa')),rng,n=6,bands=2)


def trawler(f, l, paint, stripe):
    """An inshore fishing boat with its wheelhouse forward, a mast and nets astern."""
    hull(f,l,.36*l,paint,stripe,1.2,True)
    f.box(.1*l,0.,.25*l,.24*l,.2*l,.22*l,'Blanc')
    f.box(.12*l,0.,.3*l,.22*l,.208*l,.07*l,'Vidre fosc')
    f.box(.1*l,0.,.37*l,.3*l,.24*l,.02*l,stripe)
    f.tube((-.04*l,0.,.34*l),(-.04*l,0.,.78*l),.012*l,'Blanc',n=4)
    f.tube((-.04*l,0.,.5*l),(-.4*l,0.,.62*l),.009*l,'Blanc',n=4)
    for i in range(6):
        f.lump((-.2-.07*(i%3))*l,(-.07+.12*(i//3))*l,.15*l,.045*l,.045*l,.045*l,('Taronja','Turquesa','Verd')[i%3],n=6,bands=2)
    for x,tone in ((.3,'Groc'),(-.3,'Blau')):
        f.lump(x*l,.06*l,.21*l,.03*l,.03*l,.05*l,tone,n=5,bands=2)
        f.lump(x*l,.06*l,.28*l,.024*l,.024*l,.028*l,'Pell',n=5,bands=2)
    f.lump(-.04*l,0.,.8*l,.02*l,.02*l,.02*l,'Fanal',n=5,bands=2)


def launch(f, l):
    """A motor boat, white with a blue band."""
    hull(f,l,.34*l,'Blanc','Blau',1.05,True,'Fusta clara')
    f.shape([(-.05*l,-.12*l,.12*l),(.2*l,-.1*l,.13*l),(.2*l,.1*l,.13*l),(-.05*l,.12*l,.12*l),(-.05*l,-.1*l,.25*l),(.06*l,-.09*l,.25*l),(.06*l,.09*l,.25*l),(-.05*l,.1*l,.25*l)],
            [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'Vidre fosc')
    f.box(0.,0.,.262*l,.16*l,.22*l,.018*l,'Blanc')
    for x,d,tone in ((-.16,-.06,'Vermell'),(-.28,.07,'Blau clar')):
        f.tube((x*l,d*l,.1*l),(x*l,d*l,.2*l),.034*l,tone,.04*l,n=6)
        f.lump(x*l,d*l,.232*l,.024*l,.024*l,.03*l,'Pell',n=6,bands=2)


def moored(f, l, band, rng, sail=True):
    """A yacht at its berth, sails furled. Few faces, there are many of them."""
    prism(f,[(-.5*l,-.13*l),(.12*l,-.15*l),(.36*l,-.09*l),(.52*l,0.),(.36*l,.09*l),(.12*l,.15*l),(-.5*l,.13*l)],-.02*l,.13*l,rng.choice(('Blanc','Blanc','Blanc','Blau marí')),'Blanc')
    f.box(-.02*l,0.,.16*l,.4*l,.17*l,.07*l,'Blanc')
    f.box(-.02*l,0.,.165*l,.34*l,.176*l,.03*l,'Vidre fosc')
    if not sail:
        f.box(-.08*l,0.,.25*l,.24*l,.17*l,.12*l,'Blanc')
        f.box(-.06*l,0.,.255*l,.21*l,.176*l,.05*l,'Vidre fosc')
        return
    h = l*rng.uniform(1.25,1.5)
    f.tube((.08*l,0.,.13*l),(.08*l,0.,h),.013*l,'Acer',.009*l,n=4)
    f.tube((.08*l,0.,.27*l),(-.38*l,0.,.28*l),.026*l,band,n=5)
    f.tube((.09*l,-.09*l,.72*h),(.09*l,.09*l,.72*h),.005*l,'Acer',n=3)
    for x in (.5,-.48):
        f.tube((.08*l,0.,.98*h),(x*l,0.,.13*l),.004*l,'Acer',n=3)


def yacht(f, l, band, wind=1.):
    """A keelboat on the wind."""
    hull(f,l,.25*l,'Blanc',band,.8,True)
    f.box(-.02*l,0.,.12*l,.3*l,.14*l,.05*l,'Blanc')
    m = 1.34*l
    f.tube((.08*l,0.,.1*l),(.05*l,.05*l*wind,m),.01*l,'Acer',.006*l,n=4)
    f.tube((.08*l,0.,.22*l),(-.4*l,.07*l*wind,.24*l),.011*l,'Acer',n=4)
    canvas(f,(.06*l,0.,.26*l),(-.39*l,.08*l*wind,.27*l),(.045*l,.05*l*wind,.99*m),(0.,.09*l*wind,0.),'Vela',4,band)
    canvas(f,(.5*l,0.,.16*l),(.02*l,.13*l*wind,.22*l),(.09*l,.04*l*wind,.9*m),(0.,.08*l*wind,0.),'Vela',4)
    for x in (-.33,-.2):
        f.tube((x*l,-.08*l*wind,.12*l),(x*l,-.09*l*wind,.19*l),.024*l,'Blau marí',.03*l,n=6)
        f.lump(x*l,-.09*l*wind,.22*l,.02*l,.02*l,.025*l,'Pell',n=6,bands=2)


def paddler(f, rng, kind, tone):
    """Someone on a board, standing, or sitting in a kayak."""
    f.shape([(-.6,0.,.03),(-.2,-.1,.02),(.2,-.1,.02),(.6,0.,.05),(.2,.1,.02),(-.2,.1,.02),(0.,0.,.07 if kind == 'board' else .1)],
            [(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)],tone)
    if kind == 'board':
        bather(f.child(-.02,0.,.06,-90.+rng.uniform(-14.,14.)),rng,'stand',.45)
        f.tube((.16,-.2,.0),(.05,-.06,.5),.011,'Fusta',n=4)
        f.tube((.19,-.23,-.03),(.16,-.2,.1),.03,'Blanc',.02,n=4)
        return
    for x in ((-.12,.2) if kind == 'pair' else (-.02,)):
        vest = rng.choice(('Vermell','Blau','Groc','Verd'))
        f.tube((x,0.,.06),(x,0.,.26),.055,vest if vest != tone else 'Blau marí',n=6)
        f.lump(x,0.,.32,.04,.04,.05,rng.choice(('Pell','Pell morena')),n=6,bands=2)
        f.lump(x-.005,0.,.35,.042,.042,.03,'Cabell',n=6,bands=2)
        f.tube((x+.08,-.32,.1),(x+.08,.32,.28),.01,'Blanc',n=4)
        for s,h in ((-1,.1),(1,.28)):
            f.box(x+.08,s*.34,h,.02,.13,.05,'Blanc')


def gull(f, l, bank):
    f.lump(0.,0.,0.,.2*l,.07*l,.06*l,'Blanc',n=6,bands=3)
    for s in (-1,1):
        f.shape([(.07*l,0.,.02*l),(-.09*l,0.,.02*l),(.08*l,s*.3*l,(.12+bank*s)*l),(-.05*l,s*.3*l,(.12+bank*s)*l),(-.06*l,s*.62*l,(.04+2.*bank*s)*l)],[(0,1,3,2),(2,3,4),(1,0,2,3),(3,2,4)],'Gris')
    f.lump(.2*l,0.,.03*l,.055*l,.045*l,.045*l,'Blanc',n=5,bands=2)


def sea_at(u, d):
    """The x of a place on the water that appears at u in the frame."""
    return u/lens.scale(d,mar(d))


def embarcacions(rng):
    """Catamarans of the sailing club, boards and kayaks in the bay, fishermen on their way home and ships off Barcelona."""
    # On the sand in front of the club, two with their sails up to dry.
    f = Frame('Patins de vela')
    for i,(x,d,turn,band,wind) in enumerate(((2.5,-57.4,170.,'Vermell',.8),(3.3,-54.6,174.,'Groc',0.),(4.,-51.8,168.,'Blau',.7),(4.7,-49.,176.,'Turquesa',0.),(5.4,-46.2,171.,'Taronja',.8),(6.,-43.4,174.,'Verd',0.))):
        z, _ = on_sand(x,d)
        lliure(x,d,1.05)
        for u in (-.3,.3):
            f.child(x,d,z,turn).box(u,0.,.03,.09,.6,.07,'Fusta')
        pati(f.child(x,d,z+.05,turn),1.6,band,wind)
    for x,d,turn,band,wind in ((-20.,-33.,150.,'Blau',1.),(-15.6,-41.,205.,'Vermell',-1.),(-18.2,-6.,170.,'Groc',1.),(-5.6,-41.5,28.,'Taronja',1.)):
        pati(Frame('Patins de vela',x,d,.0,turn),1.5,band,wind,rng)
    g = Frame('Pesca de baixura',-13.4,-15.5,.04,62.)
    launch(g,1.9)
    trawler(Frame('Pesca de baixura',-11.2,9.,mar(9.)+.03,38.),2.,'Blau','Blanc')
    for x,d,turn,paint,stripe in ((-1.2,8.6,24.,'Blanc','Blau'),(-4.4,11.8,8.,'Verd','Blanc'),(-13.2,3.4,70.,'Vermell','Blanc'),(1.2,6.9,40.,'Blau clar','Blanc')):
        llagut(Frame('Llaguts',x,d,mar(d)+.03,turn),1.2,paint,stripe,rng)
    f = Frame('Caiacs i taules de surf de rem')
    for x,d,turn,kind,tone in ((-2.6,-51.6,38.,'board','Turquesa'),(-4.5,-49.4,30.,'board','Taronja'),(-4.4,-30.,64.,'board','Groc'),(-1.6,-26.4,52.,'kayak','Vermell'),(-3.2,-24.6,46.,'pair','Groc'),
                               (-12.4,-27.6,12.,'board','Blanc'),(-1.7,-9.6,74.,'board','Vermell'),(.4,-8.2,80.,'kayak','Taronja'),(-13.,-5.,40.,'pair','Blau clar'),(-3.4,2.4,20.,'board','Groc'),(-9.4,-20.4,205.,'kayak','Groc')):
        paddler(f.child(x,d,float(nivell(d))+.02,turn),rng,kind,tone)
    skippers = Random(2146)
    for x,d,a,l,band in regata:
        boat = Frame('Gran Premi • patí de vela',x,d,.001,a)
        pati(boat,l,band,-1.,skippers,racing=True)
    # Yellow buoys mark off the water for swimmers.
    f = Frame('Boies')
    for i in range(33):
        d = -63.+2.3*i
        x = across(vora_x,d)-9.2-.5*sin(.8*i)
        if hypot(x-world(pont,llarg,0.)[0],d-world(pont,llarg,0.)[1]) < 2.9 or abs(world(pont,0.,0.)[1]+(x-arrel[0])*enfora[1]/enfora[0]-d) < 1.2:
            continue
        f.lump(x,d,float(nivell(d))+.03,.1,.1,.09,'Groc',n=7,bands=3)
    for u,d,turn,l,band in ((-19.4,24.,200.,2.6,'Blau'),(-15.2,40.,185.,2.7,'Vermell'),(-21.6,46.,20.,2.8,'Blau marí'),(-12.7,33.,176.,2.5,'Verd')):
        yacht(Frame('Velers',sea_at(u,d),d,mar(d)+.02,turn),l*far(d),band,1. if turn > 90. else -1.)
    for u,d,l,kind,tone,turn in ((-19.4,96.,4.6,'container','2f5f86',.1),(-14.6,99.,3.,'cargo','7a3b32',3.),(-17.,98.,3.4,'cruise','f2efe8',.05)):
        bd.put(bd.ship(l,kind,hull=tone),'Vaixells • '+kind,sea_at(u,d),d,mar(d)-.05,turn,haze=.34,flood=.2)
    f = Frame('Gavines')
    for x,d,z,l in ((1.2,-47.,2.6,.62),(2.6,-45.6,3.1,.6),(-.6,-44.2,2.2,.58),(-12.,8.4,2.4,.5),(-10.4,9.8,3.1,.5),(-12.6,11.,1.9,.5),(-9.6,-11.6,3.4,.5),(-3.4,-6.4,3.9,.5),(-14.6,-22.,2.6,.56),(4.6,3.4,4.4,.46)):
        gull(f.child(x,d,z+float(nivell(d)),rng.uniform(0.,360.)),l,rng.uniform(-.12,.12))


# --- El Port de Badalona -------------------------------------------------------------------------------------------------

def port(rng):
    """The marina: a mole of boulders with a light on its head, pontoons, a quay and the harbour office."""
    f, top = Pendent('Dic de recer',sea=True), .6
    sweep(f,dic,((-.95,-1.2),(-.95,top+.42),(-.62,top+.42),(-.62,top),(.75,top),(.75,-1.2)),('Escullera','Pedra clara','Escullera','Llosa','Escullera'))
    x, d, h = dic[-1]
    g = f.child(x,d,0.)
    lathe(g,[(-1.2,1.15),(top,1.1)],'Escullera',14,lid=False)
    g.face([(1.1*cos(2*pi*i/14),1.1*sin(2*pi*i/14),top+.004) for i in range(14)],'Llosa')
    for (z0,r0),(z1,r1),mat in (((0.,.24),(.16,.22),'Pedra clara'),((.16,.16),(.5,.15),'Verd'),((.5,.15),(.78,.14),'Blanc'),((.78,.14),(1.1,.13),'Verd'),((1.1,.19),(1.15,.19),'Blanc'),((1.15,.08),(1.3,.08),'Llum verda'),((1.3,.11),(1.4,.02),'Verd')):
        lathe(g,[(top+z0,r0),(top+z1,r1)],mat,10)
    glow(g,'Dic de recer',(-.4,-.4,top+1.2),3.,.08,'7dffc0',dawn=.5,evening=.3)
    rocks = Pendent('Escullera del port',sea=True)
    for i,p in enumerate(dic):
        for _ in range(4):
            r = -.95-abs(rng.gauss(0.,.42))
            x, d = beside(p,r)
            s = rng.uniform(.17,.32)
            z = max(-.12,.5-.66*(-r-.95))+rng.uniform(-.08,.08)
            rocks.child(x+rng.uniform(-.15,.15),d+rng.uniform(-.15,.15),z,rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*rng.uniform(.65,.95),s*rng.uniform(.55,.85),
                'Escullera molla' if z < .08 and rng.random() < .7 else rng.choice(('Escullera','Escullera clara')),rng,n=5,bands=3)
    for i in range(30):
        a = rng.uniform(.3*pi,1.9*pi)
        r, s = 1.12+abs(rng.gauss(0.,.36)), rng.uniform(.18,.33)
        z = max(-.12,.46-.66*(r-1.12))
        rocks.child(dic[-1][0]+r*cos(a),dic[-1][1]+r*sin(a),z,rng.uniform(0.,360.)).lump(0.,0.,0.,s,s*.8,s*.72,'Escullera molla' if z < .06 else rng.choice(('Escullera','Escullera clara')),rng,n=5,bands=3)
    folk, posts = Pendent('Passejants del port',sea=True), Pendent('Fanals del port',sea=True)
    for i in range(3,len(dic)-3,3):
        x, d = beside(dic[i],rng.uniform(-.4,.5))
        person(folk.child(x,d,top,rng.uniform(0.,360.)),rng,.36)
    for n,i in enumerate(range(5,len(dic)-2,8)):
        g = posts.child(*beside(dic[i],-.5),top)
        g.tube((0.,0.,0.),(0.,0.,.95),.018,'Blanc',n=5)
        g.lump(0.,0.,.98,.05,.05,.04,'Fanal',n=6)
        if n%2 == 0:
            glow(g,'Fanals del port',(0.,0.,.86),7.,.1,'ffca8a',evening=.3)
    # The quay along the promenade.
    q = Pendent('Moll del port')
    line = tram(20.6,32.,.8)
    sweep(q,line,((-1.62,-1.9),(-1.62,.03),(-1.5,.03),(-1.5,.0),(.0,.0)),('Pedra clara','Blanc','Blanc','Paviment fosc'))
    for t,w,h,tone in ((22.4,1.5,.62,'Blanc'),(24.6,1.7,.5,'Blanc'),(26.8,1.7,.5,'Calç'),(29.,1.7,.5,'Blanc')):
        g = al_passeig('Port de Badalona',t,-.86)
        g.box(0.,.3,h*.5-.05,w,.62,h+.1,tone)
        g.box(0.,.24,h+.03,w+.16,.86,.05,'Acer pintat')
        for i in range(4):
            panel(g,w*((i+.5)/4-.5),-.016,h*.42,w*.2,h*.62,vidres[(3,4,2,5)[i]])
        panel(g.child(w*.5,.3,0.,90.),0.,-.008,h*.45,.36,h*.5,vidres[2])
        g.shape([(-w*.5,-.02,h*.86),(w*.5,-.02,h*.86),(w*.5,-.34,h*.72),(-w*.5,-.34,h*.72)],[(0,3,2,1)],'Blau')
    g = al_passeig('Port de Badalona',21.3,-.7)                                    # the harbour office with its lookout
    g.box(0.,.2,.6,.7,.7,1.3,'Blanc')
    for z in (.3,.72):
        for u in (-.18,.18):
            panel(g,u,-.158,z,.2,.26,vidre(rng,True))
            panel(g.child(.35,.2,0.,90.),u,-.008,z,.2,.26,vidre(rng,True))
    g.box(0.,.2,1.36,.8,.8,.26,'Vidre 3')
    for u in (-1,1):
        for v in (-1,1):
            g.box(u*.4,.2+v*.4,1.36,.04,.04,.26,'Blanc')
    g.box(0.,.2,1.52,.96,.96,.06,'Blanc')
    g.tube((0.,.2,1.5),(0.,.2,2.1),.014,'Acer',n=4)
    pier, boats = Pendent('Pantalans',sea=True), Pendent('Port de Badalona • velers',sea=True)
    bands = ('Blau','Blau marí','Blanc','Vermell','Verd','Turquesa')
    for t in (22.5,25.,27.5,30.):
        a, b = platja(t,1.6), platja(t,6.)
        h = pier.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,.12,180.+gir)
        h.box(0.,0.,0.,4.4,.24,.07,'Tarima 2')
        for o in np.arange(2.05,6.2,.55).tolist():
            for s in (-1,1):
                if rng.random() < .1:
                    continue
                l = rng.uniform(.98,1.3)
                x, d = platja(t+s*(.16+.52*l),o)
                moored(boats.child(x,d,.02,90.+gir+(180. if s > 0 else 0.)+rng.uniform(-2.,2.)),l,rng.choice(bands),rng,rng.random() < .86)
        h.box(1.9,0.,.2,.05,.05,.36,'Blanc')
        h.box(1.9,0.,.4,.07,.07,.05,'Fanal')


# --- The seafront of Badalona ----------------------------------------------------------------------------------------------

def finestra(f, x, z, w, h, rng, trim='Blanc', shutters=None):
    panel(f,x,-.01,z+h*.5,w+.07,h+.07,trim)
    panel(f,x,-.016,z+h*.5,w,h,vidre(rng))
    if shutters:
        for s in (-1,1):
            f.box(x+s*(w*.5+.055),-.02,z+h*.5,.09,.02,h,shutters)


def balco(f, x, z, w):
    f.box(x,-.09,z,w,.2,.03,'Pedra clara')
    f.box(x,-.185,z+.19,w,.014,.016,'Ferro')
    for i in range(6):
        f.box(x+w*(i/5-.5)*.96,-.185,z+.1,.012,.012,.18,'Ferro')


def terrat(f, w, l, top, tone, rng):
    """A roof terrace with red tiles, parapet, stair head, washing and a boiler."""
    for x,d,a,b in ((0.,.03,w,.06),(0.,l-.03,w,.06),(-w*.5+.03,l*.5,.06,l-.12),(w*.5-.03,l*.5,.06,l-.12)):
        f.box(x,d,top+.09,a,b,.2,tone)
    f.box(0.,l*.5,top+.01,w-.12,l-.12,.02,'Terrat')
    x = rng.choice((-.25,.25))*w
    f.box(x,l*.62,top+.24,.5,.6,.46,tone)
    f.box(x,l*.62,top+.49,.58,.68,.04,'Terrat')
    panel(f,x,l*.62-.31,top+.2,.18,.34,'Porta')
    kind = rng.random()
    if kind < .4:
        f.tube((-x-.2,l*.3,top+.4),(-x+.2,l*.3,top+.4),.07,'Acer',n=7)
        f.shape([(-x-.2,l*.24,top+.08),(-x+.2,l*.24,top+.08),(-x+.2,l*.34,top+.34),(-x-.2,l*.34,top+.34)],[(0,1,2,3),(3,2,1,0)],'Vidre fosc')
    elif kind < .8:
        for s in (-.34,.34):
            f.tube((-x+s,l*.4,top),(-x+s,l*.4,top+.34),.01,'Ferro',n=3)
        f.tube((-x-.34,l*.4,top+.33),(-x+.34,l*.4,top+.33),.004,'Ferro',n=3)
        for i in range(4):
            f.box(-x-.25+.16*i,l*.4,top+.24,.12,.01,.17,rng.choice(('Blanc','Blanc','Blau clar','Groc','Rosa','Vermell')))
    f.tube((x,l*.62,top+.5),(x,l*.62,top+1.),.009,'Ferro',n=3)
    for k in range(3):
        f.tube((x-.12,l*.62,top+.8+.07*k),(x+.12,l*.62,top+.8+.07*k),.006,'Ferro',n=3)


def bloc(f, w, l, floors, kind, rng, s=.47):
    """Flats by the railway: balconies with awnings on the new ones, iron balconies on the old."""
    top = .52+s*floors
    tone, trim = {'nou':(rng.choice(('Calç','Arrebossat','Gris')),'Blanc'),'mao':('Maó clar','Calç'),'antic':(rng.choice(('Ocre','Salmó','Groc pàl·lid','Blau cel','Verd aigua','Terracota')),'Pedra clara')}[kind]
    f.box(0.,l*.5,top*.5-.2,w,l,top+.4,tone)
    n = max(2,round(w/.62))
    for i in range(n):
        x = w*((i+.5)/n-.5)
        panel(f,x,-.012,.25,w/n*.74,.44,rng.choice(('Porta','Vidre fosc',vidres[4],vidres[3])))
    f.box(0.,-.03,.52,w+.02,.09,.05,trim)
    bays = max(2,round(w/.56))
    awning = rng.choice(('Verd','Taronja','Verd','Tovallola','Blau'))
    for j in range(floors):
        z = .54+s*j
        for i in range(bays):
            x = w*((i+.5)/bays-.5)
            if kind == 'antic':
                finestra(f,x,z+.05,.2,.32,rng,trim,'Verd' if tone in ('Groc pàl·lid','Salmó','Calç') else None)
                balco(f,x,z+.03,.36)
            else:
                panel(f,x,-.012,z+.21,w/bays*.7,.35,vidre(rng))
                if rng.random() < .42:
                    f.shape([(x-w/bays*.42,-.02,z+.43),(x+w/bays*.42,-.02,z+.43),(x+w/bays*.42,-.34,z+.27),(x-w/bays*.42,-.34,z+.27)],[(0,3,2,1),(0,1,2,3)],awning)
        if kind != 'antic':
            f.box(0.,-.12,z+.012,w*.97,.26,.04,trim)
            f.box(0.,-.234,z+.114,w*.95,.02,.16,trim if kind == 'mao' or j%2 else 'Vidre de barana')
    g = f.child(w*.5,l*.5,0.,90.)
    for j in range(floors):
        for x in (-.28*l,.05*l,.33*l):
            if rng.random() < .72:
                panel(g,x,-.008,.54+s*j+.23,.16,.24,vidre(rng))
    f.box(0.,l*.5,top-.02,w+.1,l+.1,.06,trim)
    terrat(f,w,l,top,tone if kind != 'mao' else 'Calç',rng)
    return top


def facana_maritima(rng):
    """Low fishermen's houses and flats along the track, on both sides of the distillery."""
    t, i = -68., 0
    looks = ('nou','antic','antic','mao','nou','antic','nou','antic','antic','mao')
    while t < 38.:
        w = (2.3,1.35,1.45,2.2,2.5,1.4,2.2,1.3,1.5,2.1)[i%10]
        if 10.6 < t+w*.5 < 23.4:                                     # the distillery
            t = 23.6
            continue
        kind = looks[i%10]
        floors = (5,2,3,4,6,2,4,3,2,5)[i%10] if t < 10. else (2,2,3,3,3,2,3,2,2,3)[i%10]
        x, d = vial(t+w*.5,5.9)
        if in_view(x,d,2.,3.):
            k = far(d)
            f = al_passeig('Façana marítima',t+w*.5,6.1)
            bloc(f,w*.98,2.3,floors,kind,Random(17*i+5),.47*k)
        t += w
        i += 1
    # The street between the track and the houses, with parked cars.
    f = Pendent("Carrer d'Eduard Maristany")
    line = tram(-70.,38.,1.)
    sweep(f,line,((4.6,.012),(5.62,.012)),'Asfalt')
    sweep(f,line,((5.62,.0),(5.62,.03),(6.1,.03)),'Paviment fosc')
    cars = Pendent('Cotxes')
    for i,t in enumerate(np.arange(-66.,36.,1.32).tolist()):
        if rng.random() < .62 and in_view(*vial(t,5.35)):
            g = cars.child(*vial(t+rng.uniform(-.1,.1),5.38),.014,rumb(t)+rng.choice((0.,180.)))
            l, paint = 1.02*far(vial(t,5.3)[1]), rng.choice(('Blanc','Blanc','Gris','Gris','Vermell','Blau','Blau marí','Groc','Vidre fosc'))
            g.box(0.,0.,.15*l,l,.42*l,.13*l,paint)
            low, up = [(-.4*l,-.2*l),(.26*l,-.2*l),(.26*l,.2*l),(-.4*l,.2*l)], [(-.28*l,-.165*l),(.1*l,-.165*l),(.1*l,.165*l),(-.28*l,.165*l)]
            for k in range(4):
                g.face([(*low[k],.215*l),(*low[(k+1)%4],.215*l),(*up[(k+1)%4],.35*l),(*up[k],.35*l)],'Vidre fosc')
            g.face([(*p,.352*l) for p in up],paint)
            for u in (-.3,.3):
                for s in (-1,1):
                    g.tube((u*l,s*.17*l,.085*l),(u*l,s*.216*l,.085*l),.085*l,'Goma',n=7)
    for i,t in enumerate(np.arange(-64.,34.,4.1).tolist()):
        x, d = vial(t,4.85)
        if in_view(x,d,2.):
            f = Pendent('Fanals del carrer',x,d,0.,rumb(t)+180.)
            f.tube((0.,0.,0.),(0.,0.,1.3),.018,'Ferro',.012,n=5)
            f.tube((0.,0.,1.28),(0.,.26,1.36),.011,'Ferro',n=4)
            f.lump(0.,.28,1.34,.06,.04,.025,'Fanal',n=6,bands=2)
            if i%3 == 0:
                glow(f,'Fanals del carrer',(0.,.3,1.2),14.,.12,'ffc07a')
        x, d = vial(t+2.05,5.8)
        if in_view(x,d,2.) and not 8. < t < 23.:
            tree(Pendent('Troncs dels plàtans',x,d,0.,rng.uniform(0.,360.)),'Crown clusters • plàtans','Plàtan',1.5*far(d),.62*far(d),rng,6,.9)


# --- Les Tres Xemeneies ----------------------------------------------------------------------------

central = (-6.85,42.1)                                         # the middle stack
eix = (-.788,.616)                                           # the row of stacks, opened towards the viewer


def tres_xemeneies():
    """Three stacks of 90 m on boiler blocks as tall, with 20 m of steel on top, and the long turbine hall."""
    turn = atan2(eix[1],eix[0])-pi
    h = 5.75
    for i in (-1,0,1):
        x, d = central[0]+1.78*i*eix[0], central[1]+1.78*i*eix[1]
        b = city_parts()
        k, w, l = .44*h, .98, .84
        b.block(0.,0.,k*.5-.2,w*.8,l*.8,k+.4,'Buit')
        for u in (-.5,-.17,.17,.5):                                               # the concrete skeleton that carried the boiler
            for v in (-.5,.5):
                b.block(u*w,v*l,k*.5-.2,.1,.1,k+.4,'Formigó de la tèrmica')
        for v in (-.17,.17):
            for u in (-.5,.5):
                b.block(u*w,v*l,k*.5-.2,.1,.1,k+.4,'Formigó de la tèrmica')
        for j in range(6):
            b.block(0.,0.,k*(j+1)/6-.04,w+.12,l+.12,.09,'Formigó de la tèrmica')
        n = 20
        for z0,z1,r0,r1,mat in ((k,.9*h,.245,.17,'Formigó de la tèrmica'),(.9*h,.905*h,.205,.205,'Formigó de la tèrmica'),(.905*h,h,.148,.142,'Acer pintat')):
            b.vertical(0.,0.,z0,z1,r0,mat,r1,n=n)
        for z in (.905*h,.66*h):
            for a in (0.,2.1,4.2):
                b.block(.2*cos(a),.2*sin(a),z,.055,.055,.055,'Llum vermella')
        bd.put(b,'Tres Xemeneies • %d'%(i+2),x,d,terra(x,d)-.02,turn,haze=.08,flood=.13)
    x, d = central[0]-1.32*eix[1], central[1]+1.32*eix[0]
    b = city_parts()
    b.block(0.,0.,.3,5.,1.,1.5,'Formigó de la tèrmica')
    for i in range(12):
        for s in (-1,1):
            b.block(-2.2+.4*i,s*.505,.52,.27,.02,.62,'Vidre 1')
        b.block(-2.4+.4*i,0.,.5,.06,1.08,1.06,'Formigó de la tèrmica')
    b.block(0.,0.,1.07,5.1,1.1,.07,'Terrat gris')
    bd.put(b,'Tèrmica • sala de turbines',x,d,terra(x,d)-.02,turn,haze=.08,flood=.1)


# --- Barcelona ----------------------------------------------------------------------------------------

def ashore(x, d):
    """Where the blocks of the kit may stand."""
    i = x-across(passeig_x,d)
    if hypot(x-central[0],d-central[1]) < 3.1:
        return False
    return i > (10.2 if d < 33. else 4.6 if d < 44. else 1.7)


def daylight(tone, dusk, power):
    """A cladding that lights up in its own colour when it gets dark."""
    name = 'Glòries • '+tone
    bs = surface(name,tone,.3,.15).node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(dusk)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',power*dict(dawn=.4,day=0.,evening=.5,dusk=.9,night=1.)[phase],frame)
    return name


def glories():
    """The round tower at Glòries: red at the foot and blue above, a rounded top of glass."""
    b = city_parts()
    tones = [daylight(*q) for q in (('a8574a','ff4a3a',1.4),('8f6a86','d24a8a',1.3),('6f86b0','5a6cff',1.5),('8fb2cf','4aa0ff',1.4))]
    def r(z):
        return .118*(1. if z < .56 else sqrt(max(0.,1.-((z-.56)/.46)**2)))
    levels = [i/16 for i in range(17)]
    for i,(p,q) in enumerate(zip(levels,levels[1:])):
        turned(b,0,0,[(p,r(p)),(q,max(.004,r(q)))],tones[min(3,int(p*4.6))],14)
    return b


def sagrada_familia():
    """The basilica as it stands since 2026, with the tower of Jesus and its cross above the seventeen others."""
    b, stone, pale = city_parts(), 'cdb692', 'e3d3b4'
    b.block(0,0,.13,.62,.24,.3,stone)
    b.block(0,0,.13,.22,.5,.3,stone)
    def spire(x, y, h, r, mat=stone, tip='e9c25a'):
        b.vertical(x,y,0.,.62*h,r,mat,.82*r,n=8)
        b.vertical(x,y,.62*h,.95*h,.82*r,mat,.16*r,n=8)
        b.vertical(x,y,.95*h,h,.3*r,tip,.12*r,n=6)
    spire(0,0,.93,.075,pale)
    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
        spire(.105*u,.105*v,.78,.042,pale)
    spire(.25,0,.8,.055,pale)
    for u in (-.115,-.04,.04,.115):
        for v in (-.27,.27):
            spire(u,v,.62-1.1*abs(u)+.04,.03)
    for v in (-.12,-.04,.04,.12):
        spire(-.36,v,.68-.9*abs(v),.032)
    shine = bd._spark('fff0d0',5.)
    b.block(0,0,.965,.02,.02,.07,shine)
    b.block(0,0,.97,.06,.02,.02,shine)
    return b


def hotel_arts():
    """A glass shaft inside a white steel frame, crossed over three storeys at a time."""
    b = city_parts()
    w = .2
    b.block(0,0,.49,w*.86,w*.86,.98,bd.facade('7d97a8',.05,.05,pane=(.8,.7),frame='8fa4b0',glass=('4c6b80','9ab8c8'),lit=.4))
    for u in (-.5,.5):
        for v in (-.5,.5):
            b.block(u*w,v*w,.5,.018,.018,1.,'f1f1ec')
    for i in range(7):
        b.block(0,0,.02+.163*i,w+.014,w+.014,.012,'f1f1ec')
    return b


def torre_mapfre():
    b = city_parts()
    b.block(0,0,.49,.19,.19,.98,bd.facade('6f7f8c',.05,.05,pane=(1.1,.55),frame='c5ccd0',glass=('2f4252','7f98a8'),lit=.4))
    b.block(0,0,1.,.12,.12,.04,'9aa4aa')
    return b


def hotel_vela():
    """The sail-shaped hotel at the mouth of the harbour."""
    b = city_parts()
    skin = bd.facade('a9bcc8',.06,.055,pane=(1.1,.62),frame='d7e0e4',glass=('5d7d92','b5cbd6'),lit=.45)
    outline = [(-.24,0.),(.24,0.)]+[(.24-.4*(i/9)**2.4,i/9) for i in range(1,10)]+[(-.24,1.)]
    for v,flip in ((-.07,False),(.07,True)):
        loop = [(u,v,z) for u,z in outline]
        b.face(loop[::-1] if flip else loop,skin)
    for (u,z),(q,y) in zip(outline,outline[1:]+outline[:1]):
        b.face([(u,.07,z),(q,.07,y),(q,-.07,y),(u,-.07,z)],'c3d1d8')
    b.block(0,0,.05,.8,.2,.1,'dfe4e6')
    return b


def pergola():
    """The photovoltaic pergola of the Fòrum: a tilted sheet of cells on four concrete legs."""
    b = city_parts()
    lo, hi, w, l = .36, 1.02, .8, .52
    top = [(-w,-l,lo),(w,-l,lo),(w,l,hi),(-w,l,hi)]
    b.face(top,'33506e')
    b.face([(x,y,z-.03) for x,y,z in top[::-1]],'c9c4b8')
    for i in range(9):
        u = -w+2*w*i/8
        b.tube((u,-l,lo+.01),(u,l,hi+.01),.012,'dfe3e4',n=4)
    for i in range(6):
        v = i/5
        b.tube((-w,-l+2*l*v,lo+(hi-lo)*v+.01),(w,-l+2*l*v,lo+(hi-lo)*v+.01),.01,'dfe3e4',n=4)
    for u,v,q in ((-.55,-.35,.2),(.5,-.3,-.2),(-.4,.35,-.25),(.6,.4,.2)):
        z = lo+(hi-lo)*(v+l)/(2*l)
        b.tube((u+q,v,-.1),(u,v,z-.02),.05,'c8c0b0',.035,n=6)
    return b


def tibidabo():
    """The church of the Sacred Heart: a dark crypt, a pale church with five towers, and the gilded Christ on top."""
    b, stone, dark = city_parts(), 'd3c6ae', '9a8b77'
    b.block(0,0,.12,.62,.44,.24,dark)
    b.block(0,0,.36,.44,.34,.26,stone)
    for u in (-1,1):
        for v in (-1,1):
            b.vertical(.17*u,.12*v,.24,.6,.04,stone,n=6)
            b.vertical(.17*u,.12*v,.6,.7,.04,stone,.004,n=6)
    b.vertical(0,0,.45,.74,.075,stone,.06,n=8)
    b.vertical(0,0,.74,.86,.05,stone,.02,n=8)
    b.vertical(0,0,.86,.98,.02,'e0ad45',.014,n=6)
    b.block(0,0,.945,.11,.016,.018,'e0ad45')
    return b


def castell():
    """The fortress on top of Montjuïc."""
    b = city_parts()
    b.add([(-.5,-.2,0.),(.5,-.2,0.),(.5,.2,0.),(-.5,.2,0.),(-.44,-.15,.13),(.44,-.15,.13),(.44,.15,.13),(-.44,.15,.13)],
          [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'c9b28c')
    b.block(.05,0,.17,.4,.16,.1,'d8c49e')
    b.block(.2,0,.27,.06,.06,.14,'d8c49e')
    return b


def barcelona():
    t = bd.City('Barcelona',246,near=4.,far=offing,top=skyline,level=cota,turn=.52,shrink=.3,cell=(6.2,5.),storey=.42,pitch=.32,street=.46,haze=(.0,.38),start=-38.)
    t.ground = lambda x,d: terra(x,d)+.02
    def stand(parts, u, d, size, name, turn=0., flood=.3, haze=None):
        """A landmark that is size frame metres high and appears at u."""
        k = 1./lens.scale(d,mar(d))
        t.put(parts,u*k,d,turn,name=name,scale=size*k,flood=flood,haze=haze,clear=.1)
    stand(glories(),-2.55,88.,1.62,'Torre Glòries',flood=0.,haze=.2)
    stand(sagrada_familia(),.35,92.,2.5,'Sagrada Família',.5,.62,.18)
    stand(hotel_arts(),-8.72,86.,1.72,'Hotel Arts',.4,0.,.24)
    stand(torre_mapfre(),-8.06,88.,1.7,'Torre Mapfre',.4,0.,.24)
    stand(hotel_vela(),-12.1,90.,1.05,'Hotel Vela',.1,0.,.26)
    stand(pergola(),-10.1,56.,1.05,'Pèrgola del Fòrum',-.35,.2,.16)
    for u,d,h,w,style,crown,tone in ((-7.35,70.,1.05,.3,'slab','flat','e4ded2'),(-6.95,74.,1.25,.26,'glass','flat','8ea2b0'),(-7.8,78.,1.1,.34,'ribbon','flat','e0dcd2'),
                                     (-3.55,72.,1.05,.36,'slab','flat','dfd3c0'),(-1.5,84.,1.02,.32,'glass','flat','8b9dab'),(-9.4,80.,.95,.3,'fins','flat','d6d2c8')):
        k = 1./lens.scale(d,mar(d))
        t.put(bd.skyscraper(h*k,w*k,style=style,crown=crown,tone=tone,pitch=.13,storey=.15,podium=False),u*k,d,.4,name='Diagonal Mar',haze=.24,clear=.1)
    def kinds(x, d):
        n, q = (float(bd._noise(np.array([a*x]),np.array([b*d]),seed)[0]) for a,b,seed in ((.15,.17,61),(.9,1.1,83)))
        if x > -2. and 24. < d < 90. and n > (.3 if x < 9. else .16):
            return 'estate' if q > -.24 else 'park'                  # the housing estates on both banks of the Besòs
        if d > 14. and q > .52:
            return 'park'
        return 'old' if d < 30. and n < -.12 else 'quarter'
    t.fill(kinds,walls=('f3e8d2','ecd6ae','dfb88a','d29a7a','e9dcc6','c9b79b','d6a07c','f1e6d3'),roofs=('d09a7a','c07a5a','c98866','b9a894','ce9d80'),roof=('hip','hip','flat'),old=('hip','flat','hip'),
           rise=.07,floors=(3,3,4,4,5),slabs=(6,7,8,9),where=ashore,fit=True,lamps=4,lit=.38,leafy=.7,pines=.25,trees=('4d6638','6b8245','3c5736','7f8f4d'),paving='b9ac9c')
    t.stats()
    return t


def horitzo():
    """Montjuïc above the harbour, the hills of the city and Collserola behind them."""
    down = -.9
    m = bd.hills('Montjuïc',[(-31.,down),(-11.,down),(-10.5,-.1),(-10.2,.55),(-9.7,1.12),(-9.,1.5),(-8.2,1.74),(-7.4,1.78),(-6.5,1.58),(-5.4,1.2),(-4.3,.82),(-3.,.45),(-1.7,.2),(-.4,.05),(1.5,down),(31.,down)],
                 124.,skyline-.0004,haze=.46,detail=.8,seed=4,skirt=0.)
    c = bd.hills('Collserola',[(-31.,down),(-3.6,down),(-2.6,.02),(-1.2,.3),(0.,.52),(2.,1.),(3.4,1.6),(4.1,1.78),(5.2,1.74),(6.2,2.1),(7.2,2.42),(8.2,2.78),(9.1,2.6),(11.,2.45),(13.,2.25),(15.,2.45),(17.5,2.2),(20.,2.55),(23.,2.3),(31.,1.9)],
                 148.,skyline-.0004,haze=.6,detail=.9,seed=7)
    bd.hills('Tres Turons',[(-31.,down),(1.9,down),(2.8,.3),(3.7,1.),(4.5,1.42),(5.2,1.5),(5.9,1.36),(6.7,1.44),(7.5,1.62),(8.3,1.5),(9.4,1.2),(10.8,1.3),(12.4,1.56),(14.4,1.42),(16.6,1.2),(19.,1.4),(23.,1.2),(31.,1.1)],
             130.,skyline-.0004,haze=.4,woods=('4d6a4a','7f8f5a'),detail=.8,seed=11,lights=(150,3.,23.))
    k = 1./lens.scale(148.,mar(104.))
    x, d, z = c.crest(6.75)
    bd.put(bd.tv_tower(1.,pod=.4,wide=.95,tone='a4a7aa',mast='bdb8b0'),'Torre de Collserola',x,d-.6,z-.05,0.,haze=.14,paint=True,scale=2.1*k)
    x, d, z = c.crest(8.2)
    bd.put(tibidabo(),'Tibidabo',x,d-.6,z-.04,-.35,haze=.18,flood=.7,paint=True,scale=.98*k)
    k = 1./lens.scale(124.,mar(104.))
    x, d, z = m.crest(-7.55)
    bd.put(castell(),'Castell de Montjuïc',x,d-.6,z-.04,.1,haze=.3,flood=.5,paint=True,scale=1.*k)


# -----------------------------------------------------------------------------------------------------

rng = Random(1965)
group('09  •  El Mediterrani')
horitzo()
mar_obert()
mediterrani()
sorra()
terreny()
group('10  •  El Pont del Petroli')
pont_del_petroli(rng)
el_mico()
group('11  •  La platja i el passeig')
passeig_maritim(rng)
baladres()
front_del_besos(rng)
socorristes()
xiringuito(rng)
voleibol(9.6,-46.6,74.,rng)
voleibol(12.2,-32.4,78.,rng)
ranxo(rng)
embarcacions(rng)
banyistes(rng)
group('12  •  Badalona')
ferrocarril()
tren(4.6,vies[0])
tren(-49.,vies[1])
fabrica(rng)
facana_maritima(rng)
port(rng)
group('13  •  Barcelona')
tres_xemeneies()
barcelona()
haze([m for m in ('Maó','Maó clar','Calç','Arrebossat','Ocre','Salmó','Blau cel','Verd aigua','Groc pàl·lid','Terracota','Gris','Pedra','Pedra clara','Teula','Teula clara','Teula vella','Terrat','Terrat gris','Rajola verda',
                  'Rajola bruna','Paviment','Paviment fosc','Asfalt','Llosa','Balast','Sorra','Escullera','Escullera clara','Blanc','Acer','Acer pintat')],8.,64.,.4)
finish()

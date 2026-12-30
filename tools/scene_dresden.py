"""Dresden. From the Elbe embankment to the old stone bell above Neumarkt.

The view leads south by west, about 190 degrees. Upstream, with Loschwitz and Saxon Switzerland,
is on the left. The opera and the Zwinger are on the right, the Ore Mountains straight ahead.
In front lie the Elbe meadows of the Neustadt on a summer evening: the open-air cinema, a beer garden at
the head of the bridge, a balloon being filled and the Golden Rider, a gravel spit with anglers below the
bridge, and a paddle steamer, a ferry, a raft and canoes on the river."""
from math import atan2, ceil, cos, pi, radians, sin, sqrt
from random import Random

import numpy as np
from mathutils import Vector

from city_kit import city_parts
from civic import arch as opening, frieze, lathe, rings
from country_homes import Frame, finish, haze, leaf
from hillside import Batch, TreeSpan, aim_camera, color, foliage, key, moments


pitch, distance, target = 10.897, 231.431, 4.83
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 467.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
import backdrop as bd
origin, turn = (-.821,-.134), -5.417
cs, sn = cos(radians(turn)), sin(radians(turn))
city = Frame('Terrassenufer', *origin, .0, turn)
quay, high = .437, 1.467


class Scaled(Frame):
    """A frame whose axes are not one metre long. Bars and poles become thinner or thicker with it."""
    def child(self,*args,**named):
        f = super().child(*args,**named)
        f.__class__, f.size = Scaled, self.size
        return f

    def beam(self,a,b,width,depth,mat):
        super().beam(a,b,width*self.size,depth,mat)

    def tube(self,a,b,radius,mat,end=None,n=7):
        super().tube(a,b,radius*self.size,mat,None if end is None else end*self.size,n)

    def light(self,name,at,watts,radius,tone='ffbc71',toward=None):
        super().light(name,at,watts*self.size**2,radius*self.size,tone,toward)


def scaled(f,size):
    f = f.child()
    f.x, f.d, f.z = (size*axis for axis in (f.x,f.d,f.z))
    f.__class__, f.size = Scaled, size
    return f


bond = city.child(3.317,9.171,high,17.43,name='Frauenkirche')
# The bell stands 91 m tall, twice as high as the Academy beside it. Its cross ends just below the cards.
church = scaled(bond,1.08)


def ashlar(name, warm, cool, mortar, frame, course, brick=False):
    """Align the stone courses with the walls, including on the turned church."""
    mat = surface(name,warm,.731,texture=(cool,(7.,6.,14.),.019))
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    coords = add('ShaderNodeNewGeometry').outputs['Position']
    along = add('ShaderNodeVectorMath')
    along.operation = 'DOT_PRODUCT'
    along.inputs[1].default_value = frame.x+frame.d
    link(coords,along.inputs[0])
    split = add('ShaderNodeSeparateXYZ')
    link(coords,split.inputs[0])
    uv = add('ShaderNodeCombineXYZ')
    link(along.outputs['Value'],uv.inputs[0])
    link(split.outputs[2],uv.inputs[1])
    bond = add('ShaderNodeTexBrick')
    link(uv.outputs[0],bond.inputs[0])
    for attr,val in (('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(mortar)),
                     ('Scale',1.),('Brick Width',(2.364 if brick else 2.83)*course),
                     ('Row Height',course),('Mortar Size',(.064 if brick else .031)*course),
                     ('Mortar Smooth',.761)):
        bond.inputs[attr].default_value = val
    bs = tree.nodes['Principled BSDF']
    body = add('ShaderNodeMixRGB')
    body.inputs[0].default_value = .761
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(bond.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])
    relief = add('ShaderNodeBump')
    relief.invert = True
    relief.inputs['Strength'].default_value = .523
    relief.inputs['Distance'].default_value = .097*course
    link(bond.outputs['Fac'],relief.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket,relief.inputs['Normal'])
    link(relief.outputs[0],bs.inputs['Normal'])


ashlar('Quay wall','c8ac85','8b705c','806755',city,.104)
ashlar('Fortress wall','d8bf9c','977964','947961',city,.127)
ashlar('Pillnitz stone','f8d8a5','d5b58c','b49572',city,.094)
ashlar('Old blocks','8f7056','413933','625041',bond,.086)
ashlar('Bähr sandstone','f9d9aa','d7ad79','c19a6f',bond,.083)
ashlar('Reclaimed stone','ebc793','b78c65','ad865d',bond,.083)
for name,tone,shade in (
        ('Porcelain','fffcf3','f1e5d6'), ('White lime','f8eee6','e4d7cb'),
        ('Cold lime','eee8e2','bfbebd'), ('Limestone','fff1d3','d7bc9f'),
        ('Undercoat','d5c9c3','a69389'), ('Pale courses','decfc3','bfa99a'),
        ('Sandstone','f6d39e','d3ab7c'), ('Granite','af9683','877160'),
        ('Ash grey','aea09a','796862'), ('Mica','ab8580','775953'),
        ('Porphyry','ad7970','744d41'), ('Basalt','726567','483e41'),
        ('Arch shade','3a2726','191419'), ('Tar','292627','121015'),
        ('Tin sheet','87929b','474f5b'), ('Grey seams','677280','333c4c'),
        ('Lead','4d5667','272b37'), ('Zinc','c4bdb0','887867'),
        ('Maroon','af4f38','702d27'), ('Clay','d37743','954827'),
        ('Copper roof','56897b','27554b'), ('Sea patina','38786c','204742'),
        ('Old copper','3a5751','20383c'), ('Roof ribs','75a596','4d7d74'),
        ('Golden ochre','f7bf67','da9431'), ('Lemon','ffd982','e7ae49'),
        ('Mustard','e5a44f','bf752f'), ('Butter','fff3c2','f1d18f'),
        ('Ochre wash','f4d29e','d7b277'), ('Pale blue','c1d6dc','7995a3'),
        ('Elbe blue','8eb1bf','557f93'), ('Rose','f2b7a7','d68e7c'),
        ('Seafoam','bbcdbe','89a293'), ('Celadon','a2bfa4','638771'),
        ('Empire cream','ffe6bf','f6d295'), ('Cream paint','fff3dd','e5ceb8'),
        ('Cafe brick','c37855','9a513c'), ('Shutter','534747','2a292e'),
        ('Cobble I','bab4ae','897e77'), ('Cobble II','b7aca6','7f7071'),
        ('Cobble III','c3b8b1','948883'), ('Pavement','c9bfb4','a69a8c'),
        ('Oak','9e653a','5b311e'), ('Mast','c18143','794424'),
        ('Walnut','723a23','321913'), ('Jetty','bc885e','805332')):
    surface(name,tone,.698,texture=(shade,(11.,9.,17.),.021))

for name,tone,shade in (
        ('Carved stone','ffebc4','e0bf90'), ('Buff','edc99d','c79670'),
        ('Cornice','fcd7a7','cb996f'), ('Old stone','8b6d56','4a3d35'),
        ('Moulding','ffe5b9','d5a979'), ('Carving','f4cb94','ba915c'),
        ('Shadow','8e755a','5b4638'), ('Hollow','694e3d','302827'),
        ('Pitch','372b2b','20181c'), ('Rafter','6a3931','401b1b'),
        ('Russet tile','cf5738','96331c'), ('Dark tile','af503b','652126'),
        ('Baroque rose','edb6a3','cf7867'), ('Jade','93bfb4','5e997e'),
        ('Lime tree','685042','3a2f27'), ('Trunk','42312d','281e19')):
    surface(name,tone,.716,texture=(shade,(13.,12.,19.),.017))
surface('Green copper','387769',.423,.317,('19463f',(6.,8.,12.),.017))
surface('Copper seam','699c86',.387,.347)
surface('Burnished bronze','64462b',.382,.474,('2a2926',(5.,7.,11.),.011))
surface('Bronze figure','3b625d',.397,.456,('182624',(14.,13.,16.),.013))
surface('Sculpture','cdcdc4',.509,.143,('9a9992',(16.,16.,16.),.011))
surface('Gold leaf','ffb81e',.25,.531,glow=.631)
surface('Gilt','ffcb4d',.27,.574,glow=.416)
surface('Clock dial','fff0b7',.396,.128,glow=.438)
surface('Enamel','1b2232',.258,.293)
surface('Lapis','192233',.281,.268)
surface('Cast iron','302926',.433,.451)
surface('Tin','c8c8c2',.316,.531)
surface('Lamp glass','ffcf6b',.314,glow=6.661)
surface('Amber','ffad2a',.32,glow=3.19)
surface('Boat windows','ffcd84',.273,glow=1.424)
surface('Smoke glass','273746',.269,.467)
surface('Signal red','ff3025',.271,glow=4.697)
surface('Signal green','31ed9c',.297,glow=4.671)
surface('Canvas','ffdda3',.619)
surface('Sail','f7ecd4',.527,glow=.087)
surface('Wheel green','205546',.443)
surface('Paddle trim','2b7059',.367)
surface('Fan casing','fff2cf',.411,.091)
surface('Saloon','f4c16c',.418,.116)
surface('Saloon rail','be6a24',.431)
surface('Hopper','eecc62',.471)
surface('Pennant','179353',.543)
surface('Academy glass','bedcd8',.237,.32,('57898b',(6.,8.,9.),.014),glow=.067)
surface('Prism','90bab4',.26,.379,('396875',(8.,6.,9.),.016),glow=.097)
surface('Dome iron','42605c',.447,.461)
surface('Compass','782b1b',.327)
surface('White paint','fff9ea',.412)
surface('Black paint','14222e',.397)
surface('Deck','ba7941',.492,texture=('613e21',(11.,32.,7.),.013))
surface('Varnish','924925',.324,texture=('432012',(8.,19.,7.),.009))
surface('Cord','655342',.461)
surface('Hull red','943927',.499)
surface('Waterline','69251c',.343)
surface('Orange','ff6819',.547,glow=.124)
surface('Tangerine','ed4911',.579,glow=.087)
surface('Canary','ffb21c',.428)
surface('Scarlet','c83123',.534)
surface('Emerald','1a7656',.561)
surface('Teal','166d84',.47)
surface('Wool','9e5945',.624)
surface('Skin','e8a670',.57)
surface('Lilac','ae60bb',.529)
surface('Berries','e63247',.537,glow=.129)
surface('Carnation','f07286',.572)
surface('Moss','778537',.671,texture=('2f4525',(13.,11.,9.),.019))
for family,tones in (
        ('Lime',('1c331e','294927','3c5b2a','546e28','70852f','90a833','b7c148')),
        ('Birch',('263d29','3f5428','647631','80902a','98a337','b4c647','cdda67'))):
    leaves = []
    for i,tone in enumerate(tones):
        name = '%s leaf %d'%(family,i)
        foliage(name,tone,(tones[max(0,i-1)],(14.,13.,14.),.029))
        leaves.append(name)
    haze(leaves,9.,38.,.293)

panes = []
for i, (base, shade, tint, gain) in enumerate((
        ('405463', '182331', '986549', .026), ('584b46', '241f27', 'c78747', .072),
        ('394d58', '222635', 'ffc065', .547), ('35444a', '17171e', 'ffbe73', 1.69),
        ('514139', '251d23', 'ef8b35', 1.226), ('605957', '262331', 'ffd291', 2.27),
        ('584c48', '2d2120', 'ffb36c', .213))):
    panes.append('Apartment %d' % i)
    mat = surface(panes[-1], base, .247, .218, (shade, (13., 14., 2.), .001))
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame, phase in moments:
        light = {'dawn': .631, 'day': .021, 'evening': .812, 'dusk': .913, 'night': 1.01}[phase]
        key(bs.inputs['Emission Strength'], 'default_value', light*gain, frame)

haze(panes+['Golden ochre','Lemon','Mustard','Butter','Ochre wash','Pale blue','Elbe blue',
            'Rose','Seafoam','Celadon','Empire cream','Cream paint','Copper roof','Cafe brick',
            'Maroon','Tin sheet','Grey seams'],11.,36.,.394)


def pane(rng, warm=False):
    choices = (1, 2, 2, 3, 3, 4, 5, 6) if warm else (0, 0, 0, 1, 1, 1, 2, 3, 4, 5, 6, 6)
    return panes[rng.choice(choices)]


def radial(r, a, z=0.):
    return r*sin(a), -r*cos(a), z


def spoke(f, r, a, z=0.):
    return f.child(*radial(r, a, z), turn=a*180./pi)


def profile(f, levels, mat, n=16, phase=0., closed=False):
    """A section of circular or polygonal masonry specified as (height, radius)."""
    vs = [radial(r, phase+i*2*pi/n, z) for z, r in levels for i in range(n)]
    fs = []
    for i in range(n):
        for j in range(len(levels)-1):
            k, t = j*n+i, j*n+(i+1)%n
            fs.append((k, t, t+n, k+n))
    if closed:
        fs += [tuple(reversed(range(n))), tuple(range(len(vs)-n, len(vs)))]
    f.shape(vs, fs, mat)


def panel(f, x, d, z, w, h, mat):
    f.face([(x+dx*w*.5, d, z+dz*h*.5) for dx, dz in ((-1,-1), (1,-1), (1,1), (-1,1))], mat)


def hip(f, width, depth, rise, mat, inset=None):
    a, b = width*.5, depth*.5
    u = a-min(a*.856, b*.76) if inset is None else a-inset
    f.shape([(-a,-b,0.), (a,-b,0.), (a,b,0.), (-a,b,0.), (-u,0.,rise), (u,0.,rise)],
            [(0,1,5,4), (1,2,5), (2,3,4,5), (3,0,4)], mat)


def clock(f, r, warm=True):
    # Ring of gold mosaic, enamel marks and two separately turned hands.
    field, ink = ('Clock dial', 'Enamel') if warm else ('Lapis', 'Gilt')
    for d, q, mat in ((.031,1.161,'Porcelain'), (.051,1.093,'Enamel'),
                      (.071,1.043,'Gilt'), (.082,.944,field)):
        f.tube((0.,-.003,0.), (0.,-d,0.), r*q, mat, n=32)
    for i in range(12):
        a = i*pi/6.
        start = .591 if i%3==0 else .709
        f.beam((start*r*sin(a),-.092,start*r*cos(a)),
               (.878*r*sin(a),-.092,.878*r*cos(a)), r*.079, .016, ink)
        if warm:
            f.tube((.494*r*sin(a),-.09,.494*r*cos(a)), (.494*r*sin(a),-.103,.494*r*cos(a)),
                   r*.039, 'Gilt', n=5)
    for a, size, thickness in ((-1.079,.58,.097), (.897,.837,.071)):
        f.beam((-.178*r*sin(a),-.113,-.178*r*cos(a)),
               (size*r*sin(a),-.113,size*r*cos(a)), r*thickness, .022, ink)
    f.tube((0.,-.11,0.), (0.,-.144,0.), .117*r, 'Gilt', n=9)


def arch(f, w, h, rise, frame, mat, glass=None, *, n=8, pointed=False, deep=False):
    """An arch with a cut stone reveal, springing at h. The sill is at zero."""
    contour = [(-w*.5,0.)]
    for i in range(n+1):
        t = 2.*i/n-1.
        z = (1.-abs(t)**1.31)**.793 if pointed else sqrt(max(0.,1.-t*t))
        contour.append((w*.5*t, h+rise*z))
    contour.append((w*.5,0.))
    if glass:
        f.face([(x,-.011,z) for x,z in reversed(contour)], glass)
    if frame:
        vs, faces = [], []
        section = ((.0,.0), (.0,.91), (.34,1.39), (1.,.73), (1.,.0)) if deep else (
            (0.,.0), (.0,.946), (1.,.618))
        for i,(x,z) in enumerate(contour):
            a, b = contour[max(0,i-1)], contour[min(len(contour)-1,i+1)]
            u, v = b[0]-a[0], b[1]-a[1]
            s = frame/max(.00001,sqrt(u*u+v*v))
            vs.extend((x-v*s*edge, -.004-frame*depth, z+u*s*edge) for edge,depth in section)
            if i:
                for j in range(len(section)-1):
                    k = (i-1)*len(section)+j
                    faces.append((k,k+1,k+1+len(section),k+len(section)))
        f.shape(vs, faces, mat)


def star(f, radius, mat='Gilt', n=8):
    points = []
    for j in range(2*n):
        a = j*pi/n
        r = radius*(.437 if j%2 else 1.)
        points.append((r*sin(a),r*cos(a)))
    f.prism(points[::-1],-.038,.046,mat)


def paver(f,x,d,z,width,depth,mat):
    f.face([(x+width*i*.5,d+depth*j*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def finial(f,r,h):
    f.tube((.0,.0,-.173*h),(.0,.0,.091*h),.794*r,'Old copper',.661*r,n=10)
    f.lump(0.,0.,.197*h,r,r,1.036*r,'Gold leaf',n=10,bands=4)
    f.box(.0,.0,.631*h,.057*h,.053*h,.741*h,'Gold leaf')
    f.box(.0,.0,.739*h,.417*h,.061*h,.061*h,'Gold leaf')
    for s in (-1,1):
        f.lump(.201*h*s,.0,.739*h,.039*h,.04*h,.039*h,'Gilt',n=5)
    f.lump(.0,.0,.987*h,.041*h,.041*h,.047*h,'Gilt',n=6)



def elbe():
    tree = material('Fjord').node_tree
    cold,warm = tree.nodes['Color Ramp'].color_ramp.elements
    cold.color,warm.color = color('1c4058'),color('3d7378')
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = .119
    bs.inputs['Metallic'].default_value = .259
    tree.nodes['Bump'].inputs['Distance'].default_value = .014
    def ripple(i,j):
        x,d = i-50.,1.9-(207-j)*.27
        swell = .713*sin(.791*x+.519*d)+.617*cos(.913*x-.631*d)
        z = .0097*sin(1.076*x+3.781*d+swell)+.0061*cos(.947*x-5.894*d+.671*swell)
        z += .0036*sin(.694*x+9.418*d+swell)
        return xyz(x,d,z)
    grid_mesh('Elbe',100,207,ripple,'Fjord')


def rail(f,w,h,n,mat='Cast iron',cap=None):
    for i in range(n+1):
        u = w*(i/n-.5)
        f.box(u,.0,.5*h,.019,.019,h,mat)
    for z in (.231*h,h):
        f.box(.0,.0,z,w+.019,.023,.023,(cap or mat) if z==h else mat)


def pediment(f,w,r,wall='Cornice',edge='Carved stone',trim=True):
    f.prism([(-.5*w,.0),(.5*w,.0),(.0,r)],.0,.097,wall)
    f.box(.0,-.033,.0,w+.067,.119,.049,edge)
    for s in (-1,1):
        f.beam((s*w*.531,-.027,-.017),(.0,-.027,r+.013),.053,.134,edge)
        if trim:
            f.beam((s*w*.449,-.064,.0),(.0,-.064,r-.037),.024,.059,'Carving')


def arched_pane(f,w,h,glass,trim='Carved stone',dark='Walnut',detail=True):
    rise = min(w*.569,h*.341)
    arch(f,w,h-rise,rise,.039 if detail else .026,trim,glass,n=8,deep=detail)
    f.box(.0,-.016,.0,w+.113,.093,.047,trim)
    if detail:
        for i in (-1,0,1):
            t = w*.23*i
            u = h-.137*abs(i)*rise
            panel(f,t,-.024,.5*u,.017 if not i else .011,u,dark)
        for i in range(1,6):
            panel(f,.0,-.021,(h-rise)*i/5.,w,.016,dark)


def pilaster(f,w,h,mat='Moulding',fine=True):
    f.box(.0,.0,.5*h,w,.736*w,h,mat)
    for z,a,b,tone in (
            (.061,1.446,.123,'Cornice'),(.151,1.216,.066,'Carved stone'),
            (h-.206,1.174,.041,'Cornice'),(h-.129,1.291,.116,'Carving'),
            (h-.034,1.444,.071,'Carved stone')):
        f.box(.0,.0,z,w*a,.783*w*a,b,tone)
    if fine:
        for s in (-1,1):
            f.tube((.47*s*w,-.387*w,h-.124),(.47*s*w,-.571*w,h-.124),
                   .184*w,mat,n=8)
            f.tube((.47*s*w,-.51*w,h-.124),(.47*s*w,-.59*w,h-.124),
                   .071*w,'Shadow',n=7)


def oculus(f,rx,rz,mat,edge='Cornice'):
    vs,fs = [],[]
    n = 14
    for j in range(n):
        a,b = j*pi*2./n,(j+1)*pi*2./n
        for u,d in ((1.,-.013),(1.07,-.046),(1.281,-.031),(1.327,.0)):
            vs.append((rx*cos(a)*u,d,rz*sin(a)*u))
        for k in range(3):
            i,t = j*4+k,((j+1)%n)*4+k
            fs.append((i,i+1,t+1,t))
    f.shape(vs,fs,edge)
    f.face(vs[::4],mat)
    f.box(.0,-.021,.0,2.*rx,.013,.013,'Hollow')
    f.box(.0,-.021,.0,.013,.013,2.*rz,'Hollow')


def surviving_blocks(f,w,rows,rng,prob,exclude=()):
    """Scattered pieces of the darkened original sandstone between new courses."""
    for j in range(rows):
        h = .083
        z = (j+.5)*h
        x = -.5*w+.079+(j%2)*.077
        while x<.5*w-.076:
            a = rng.uniform(.151,.263)
            if rng.random()<prob and all(abs(x-u)>.5*b+.051 for u,b in exclude):
                panel(f,x,-.009,z,min(a-.011,w-2.*abs(x)),h-.007,
                      rng.choice(('Old stone','Old stone','Shadow','Buff','Carving')))
            x += a


def staircase(f,rng):
    """Four narrow stone towers with balustrades and dark curved caps."""
    w = .971
    for z,b,h,tone in (
            (1.394,.94,2.791,'Bähr sandstone'),(.119,1.097,.239,'Old blocks'),
            (.781,1.039,.063,'Cornice'),(2.683,1.067,.129,'Moulding'),
            (2.794,1.14,.099,'Carved stone'),(2.900,1.061,.109,'Shadow'),
            (3.279,.853,.729,'Reclaimed stone'),(3.666,.987,.097,'Moulding'),
            (3.956,.791,.587,'Bähr sandstone')):
        f.box(.0,.0,z,b*w,b*w,h,tone)
    for j in range(4):
        g = spoke(f,.47*w,j*pi*.5)
        for s in (-1,1):
            pilaster(g.child(s*.363,d=-.029,z=.167),.139,2.477,'Buff',j!=2)
        q = g.child(d=-.013)
        if j!=2:
            arched_pane(q.child(z=.166),.316,.573,'Walnut','Cornice','Shadow',False)
            arched_pane(q.child(z=1.181),.311,1.097,pane(rng,True),'Moulding')
            pediment(q.child(z=2.36,d=-.06),.543,.156)
            surviving_blocks(g,.69,32,rng,.176,((.0,.34),))
        rail(g.child(z=2.896,d=-.021),.93,.223,8,'Carving','Carved stone')
        oculus(g.child(z=3.273,d=.016),.151,.171,pane(rng,True))
        for s in (-1,1):
            g.box(s*.331,.026,3.284,.109,.11,.723,'Moulding')
            g.box(s*.357,.028,3.936,.096,.116,.497,'Cornice')
            g.lump(s*.349,.0,3.721,.071,.079,.117,'Carving',n=6)
        arched_pane(g.child(d=.041,z=3.782),.217,.383,'Hollow','Carving','Walnut',False)
        pediment(g.child(z=4.213,d=.046),.756,.196,'Moulding')
        oculus(g.child(d=-.013,z=4.278),.061,.051,'Lapis')
    profile(f,((4.203,.461),(4.267,.471),(4.419,.317),(4.478,.196),
               (4.624,.136),(4.703,.176),(4.731,.171),(4.773,.114),
               (4.94,.027)),'Lead',8,pi/8.)
    for j in range(8):
        a = (j+.5)*pi*.25
        f.line([radial(r,a,z) for z,r in ((4.263,.484),(4.433,.329),
                                            (4.496,.206),(4.639,.146))],
               .017,'Grey seams',n=5)
    f.lump(.0,.0,4.964,.066,.066,.079,'Gold leaf',n=7)
    f.tube((.0,.0,4.957),(.0,.0,5.213),.024,'Cast iron',.009,n=6)
    f.lump(.0,.0,5.174,.034,.034,.041,'Gilt',n=6)


def nave():
    rng = Random(1743)
    # The square central space is chamfered at the four stairs. Alternate
    # sandstone pilasters and tall arched windows continue around all sides.
    f = church.child(name='Frauenkirche • Treppenhäuser')
    profile(f,((.0,2.463),(.181,2.463),(.237,2.399),(2.886,2.399),
               (2.941,2.473),(3.016,2.473),(3.083,2.394)),
            'Bähr sandstone',8,pi/8.,closed=True)
    for k in range(4):
        a = pi*.5*k
        q = spoke(f,2.139,a+pi*.25)
        staircase(q,rng)
        w = 2.031
        g = spoke(f,2.223,a)
        # A broad arched portal is surmounted by an oval and a carved pediment.
        g.box(.0,.011,1.511,w,.131,3.021,'Reclaimed stone')
        for z,h,b,tone in (
                (.127,.241,2.29,'Old blocks'),(.267,.076,2.191,'Cornice'),
                (.946,.123,2.151,'Moulding'),(1.047,.067,2.273,'Carving'),
                (2.789,.103,2.211,'Cornice'),(2.888,.121,2.267,'Moulding'),
                (3.011,.074,2.351,'Carved stone')):
            g.box(.0,-.059,z,b,.219,h,tone)
        p = g.child(d=-.073)
        for s in (-1,1):
            pilaster(p.child(x=s*.921,z=.093),.151,2.636,'Carved stone',k!=2)
            pilaster(p.child(x=s*.279,z=1.051),.096,1.669,'Moulding',False)
            arched_pane(p.child(x=s*.584,z=.293),.331,.523,pane(rng))
            arched_pane(p.child(x=s*.581,z=1.263),.331,1.261,pane(rng,True))
            p.box(s*.581,-.031,1.123,.437,.137,.144,'Cornice')
            p.box(s*.581,-.019,2.601,.463,.096,.044,'Carved stone')
        arched_pane(p.child(z=.134),.383,.691,'Walnut','Carving','Hollow')
        p.box(.0,-.067,.373,.026,.041,.454,'Gold leaf')
        for u in (-.149,.149):
            p.box(u,-.059,.339,.087,.031,.317,'Oak')
        p.box(.0,-.147,.063,.971,.347,.131,'Granite')
        p.box(.0,-.281,.041,1.131,.367,.071,'Pale courses')
        pediment(p.child(z=.849,d=-.041),.663,.13)
        arched_pane(p.child(z=1.379),.359,1.274,panes[5])
        oculus(p.child(z=1.214),.129,.09,'Gilt')
        pediment(g.child(z=3.077,d=-.121),2.297,.716,'Bähr sandstone')
        oculus(g.child(d=-.18,z=3.328),.221,.181,panes[3])
        for s in (-1,1):
            p.lump(s*.394,-.121,3.211,.161,.067,.107,'Carving',n=7)
            p.tube((s*.247,-.119,3.413),(s*.81,-.114,3.108),
                   .044,'Buff',.019,n=7)
            p.lump(.963*s,-.124,3.154,.061,.067,.143,'Cornice',n=7)
        profile(p.child(d=-.051,z=3.731),((.0,.097),(.156,.116),(.219,.031)),
                'Carving',8,closed=True)
        p.lump(.0,-.051,3.976,.057,.06,.087,'Carved stone',n=6)
        if k!=2:
            surviving_blocks(p,w,34,rng,.166,((.0,.39),(-.58,.34),(.58,.34)))
            for s in (-1,1):
                p.light('Neumarkt',(1.211*s,-.476,.33),5.2,.217,'ffcd8c',
                        (.879*s,.0,2.477))


def bell_dome():
    """The Steinerne Glocke. A concave lower curve sweeps into the drum
    and the rounded upper bell. Radial dormers stand proud of both surfaces.
    """
    f = church.child(name='Frauenkirche • Steinerne Glocke')
    rng = Random(2005)
    lower = ((2.791,2.113),(3.037,2.169),(3.187,2.023),(3.311,1.917),
             (3.583,1.677),(3.961,1.493),(4.319,1.393),(4.547,1.364))
    upper = ((4.61,1.364),(4.757,1.349),(5.001,1.414),(5.296,1.469),
             (5.671,1.49),(5.943,1.467),(6.164,1.417),(6.364,1.343),
             (6.593,1.214),(6.817,1.036),(6.973,.881),(7.08,.701))
    profile(f,lower,'Bähr sandstone',48)
    profile(f,upper,'Bähr sandstone',48)
    for z0,z1,r,tone in (
            (4.519,4.604,1.427,'Cornice'),(4.604,4.681,1.466,'Carved stone'),
            (4.681,4.734,1.409,'Buff'),(6.927,6.994,.913,'Carved stone'),
            (6.994,7.051,.891,'Cornice'),(7.041,7.147,.817,'Moulding'),
            (7.137,7.236,.877,'Carved stone')):
        profile(f,((z0,r),(z1,r)),tone,32,closed=True)
    # Narrow ribs on the upper dome between each pair of window axes.
    for i in range(8):
        a = i*pi/4.
        s = a+pi/8.
        for levels in (lower,upper):
            f.line([radial(r+.011,s,z) for z,r in levels],.036,'Cornice',n=6)
        g = spoke(f,1.721,a,3.393)
        g.box(.0,.253,.346,.471,.566,.714,'Reclaimed stone')
        arched_pane(g.child(d=-.041,z=.087),.269,.547,pane(rng,True))
        pediment(g.child(d=-.033,z=.74),.593,.186,'Carving')
        g.box(.0,.244,.711,.533,.611,.059,'Moulding')
        q = spoke(f,1.471,a,5.091)
        q.box(.0,.061,.344,.394,.211,.754,'Buff')
        arched_pane(q.child(z=.014,d=-.057),.246,.619,pane(rng,True),
                    'Moulding','Hollow')
        q.box(.0,-.036,-.056,.416,.131,.103,'Cornice')
        pediment(q.child(d=-.061,z=.717),.447,.151,'Cornice')
        q.lump(.0,-.064,.849,.049,.063,.069,'Carving',n=6)
        # Little hooded upper lights on the shoulder below the lantern.
        u = spoke(f,1.307,a,6.387)
        u.box(.0,.053,.113,.237,.237,.244,'Cornice')
        oculus(u.child(z=.116,d=-.074),.083,.091,'Hollow','Carving')
        pediment(u.child(d=-.021,z=.26),.299,.097,'Carving','Carved stone',False)
        if cos(a)>.0:
            f.light('Kuppel',radial(2.236,s,4.777),5.6,.333,'ffce83',
                    radial(1.471,s,5.94))
    # Dark re-used blocks are set into the rounded courses, rather than decals.
    for j in range(12):
        z0 = 4.807+j*.114
        for i in range(36):
            if rng.random()>.063:
                continue
            a = (i+.5*(j%2))*pi/18.
            z1 = z0+.097
            def radius(z):
                for (u,r0),(v,r1) in zip(upper,upper[1:]):
                    if z<=v:
                        return r0+(r1-r0)*(z-u)/(v-u)+.011
            f.face([radial(radius(z),a+t,z) for t,z in (
                (-.071,z0),(.071,z0),(.071,z1),(-.071,z1))],
                rng.choice(('Carving','Shadow','Old stone','Buff')))


def lantern():
    f = church.child(z=7.226,name='Frauenkirche • Laterne')
    profile(f,((-.039,.789),(.011,.807),(.059,.751),(.103,.747)),
            'Granite',24,closed=True)
    for j in range(8):
        a = j*pi*.25
        q = spoke(f,.441,a+pi/8.)
        q.tube((.0,.0,.0),(.0,.0,1.153),.081,'Moulding',.066,n=9)
        for z0,z1,r,tone in (
                (.0,.154,.107,'Cornice'),(.149,.203,.097,'Carved stone'),
                (.941,.997,.089,'Cornice'),(.991,1.073,.114,'Carving'),
                (1.061,1.123,.131,'Moulding')):
            profile(q,((z0,r),(z1,r)),tone,8,closed=True)
        u = spoke(f,.411,a,.799)
        arch(u,.231,.114,.115,.047,'Moulding',deep=True)
        rail(spoke(f,.673,a,.093),.551,.174,7,'Carving','Carved stone')
        f.lump(*radial(.727,a+pi/8.,.271),.047,.047,.067,'Cornice',n=6)
        if j%2==0:
            q.light('Aussicht',(.0,.211,.344),.394,.161,'ffbc70')
    profile(f,((1.061,.557),(1.173,.537),(1.207,.591),(1.267,.586),
               (1.277,.621),(1.33,.623),(1.357,.486)),
            'Carved stone',16,closed=True)
    top = ((1.304,.516),(1.399,.506),(1.537,.479),(1.631,.424),
           (1.713,.319),(1.799,.177),(1.854,.116),(1.961,.089))
    profile(f,top,'Lead',24)
    for j in range(8):
        a = j*pi*.25
        f.line([radial(r+.013,a,z) for z,r in top[:-1]],.019,'Grey seams',n=5)
        if j%2==0:
            oculus(spoke(f,.501,a,1.471),.079,.094,'Tar','Tin sheet')
    q = f.child(z=1.914)
    profile(q,((.0,.136),(.076,.144),(.111,.086),(.217,.054)),'Old copper',12)
    finial(q.child(z=.134),.116,.633)
    star(q.child(z=.606,d=.023),.093,'Gold leaf',8)
    for s in (-1,1):
        q.line([(.0,.0,.374),(.083*s,.0,.461),(.0,.0,.547)],.016,'Gold leaf',n=5)


def edge(x):
    """How far back the pavement of the terrace reaches. The city of the backdrop takes over there."""
    for end,d in ((-23.,8.2),(-12.,10.2),(.2,9.4),(6.8,13.2),(12.9,9.6),(21.4,15.),(26.6,11.2)):
        if x<end:
            return d
    return 17.6


def river_walls():
    f = city.child(name='Road bed')
    ends = (-57.,-23.,-12.,.2,6.8,12.9,21.4,26.6,57.)
    for a,b in zip(ends,ends[1:]):
        d = edge(.5*(a+b))+2.5
        f.face([(a,1.503,high),(b,1.503,high),(b,d,high),(a,d,high)],'Pavement')
    q = city.child(name='Festung')
    q.box(.0,1.361,-.329,109.,4.637,1.514,'Quay wall')
    paver(f,.0,.846,quay,109.,3.589,'Pavement')
    q.box(.0,-.976,.413,109.,.174,.081,'Carved stone')
    q.box(.0,2.379,.931,109.,1.863,1.032,'Fortress wall')
    q.box(.0,1.413,1.433,108.976,.193,.071,'Cornice')


def visitor(f,rng,h=.201,seated=False):
    h *= rng.uniform(.857,1.134)
    cloth = rng.choice(('Teal','Canary','Lapis','Scarlet','White paint',
                        'Emerald','Orange','Wool','Lapis','Seafoam','Black paint'))
    top = f.child(z=(-.193*h if seated else .0))
    for s in (-1,1):
        a = (.079*h*s,.0,.381*h)
        end = (.094*h*s,-.217*h,.193*h) if seated else (.093*h*s,.119*h*s,.0)
        top.tube(a,end,.068*h,'Lapis',.052*h,n=4)
        top.tube((.116*h*s,.0,.729*h),(.173*h*s,-.119*h,h*.41),.056*h,cloth,n=4)
    top.tube((.0,.0,.361*h),(.0,.0,.779*h),.147*h,cloth,.131*h,n=6)
    top.lump(.0,.0,.881*h,.114*h,.117*h,.153*h,'Skin',n=6,bands=2)
    hat = rng.choice(('Sail','Walnut','Walnut','Lapis','Mast','Black paint','Orange'))
    top.tube((.0,.0,.923*h),(.0,.0,1.027*h),.133*h,hat,.076*h,n=6)


def lifering(f,r):
    for j in range(12):
        a,b = j*pi/6.,(j+1)*pi/6.
        f.beam((r*cos(a),.0,r*sin(a)),(r*cos(b),.0,r*sin(b)),r*.41,r*.343,
               'Orange' if j%3 else 'White paint')


def flag(f,w,h,colors):
    for j,tone in enumerate(colors):
        for i in range(7):
            def point(k,u):
                t = k/7.
                return (-w*t,.119*w*sin(7.77*t)*t,
                        -h*(j+u)/len(colors)-.31*h*t+.143*h*sin(7.*t))
            f.face([point(i,.0),point(i+1,.0),point(i+1,1.),point(i,1.)],tone)


def paddle_housing(f):
    """A red wheel behind the fan-shaped grille."""
    for j in range(12):
        a = j*pi/6.
        x,z = .511*cos(a),.511*sin(a)
        f.tube((.0,.0,.0),(x,.0,z),.019,'Scarlet',n=4)
        f.tube((x,-.061,z),(x,.19,z),.059,'Scarlet',n=4)
    f.tube((.0,-.047,.0),(.0,.397,.0),.087,'Cast iron',n=8)
    n = 24
    for k in range(n):
        def rim(t,r,d):
            return r*cos(pi*t/n),d,r*sin(pi*t/n)
        for r1,r2,d1,d2,tone in (
                (.59,.691,-.113,-.113,'Fan casing'),(.679,.693,-.116,.273,'White paint'),
                (.672,.696,-.122,-.122,'Paddle trim'),(.096,.179,-.117,-.117,'Fan casing'),
                (.161,.634,-.034,-.034,'Pitch'),(.194,.237,-.122,-.122,'Wheel green')):
            f.face([rim(k,r1,d1),rim(k,r2,d2),rim(k+1,r2,d2),rim(k+1,r1,d1)],tone)
        if k%3!=0:
            f.beam(rim(k,.193,-.118),rim(k,.613,-.118),.033,.043,'Fan casing')
        if k%2==0:
            f.tube(rim(k,.593,-.035),rim(k,.213,-.051),.01,'Scarlet',n=4)
    f.box(.0,-.106,-.013,1.431,.117,.089,'Wheel green')
    f.box(.0,-.134,.059,1.429,.116,.074,'Fan casing')
    f.tube((.0,-.103,.046),(.0,-.139,.046),.167,'Fan casing',n=16)
    f.tube((.0,-.137,.046),(.0,-.171,.046),.111,'Gilt',n=12)
    f.tube((.0,-.163,.046),(.0,-.181,.046),.077,'Paddle trim',n=12)
    for k in (-1,1):
        f.box(k*.764,.041,.167,.13,.431,.447,'Cream paint')
        f.box(k*.764,-.183,.211,.097,.023,.229,'Wheel green')
        f.box(k*.771,-.16,.401,.151,.117,.041,'Varnish')


def steamer_hull(f,strakes=('Hull red','Tar','Wheel green','White paint','Varnish','Paddle trim','Gold leaf')):
    # A long, shallow iron hull. The forefoot and the elliptical stern each
    # have their own tangent. The sheer is almost level around the wheel boxes.
    sections = ((-5.174,.037,.314),(-5.066,.266,.311),(-4.849,.449,.296),
                (-4.539,.524,.279),(-3.891,.556,.264),(-2.213,.574,.246),
                (-.617,.58,.246),(1.169,.581,.246),(2.879,.527,.251),
                (3.937,.413,.29),(4.647,.237,.339),(5.183,.017,.413))
    last = None
    for x,r,h in sections:
        shape = ((1.,.0,-.286),(.97,.863,-.203),(.993,.954,.034),
                 (.995,.983,.094),(.997,1.,h-.061),(1.,1.016,h-.044),
                 (1.,1.014,h),(1.,.99,h+.017))
        rings = [[(x*k,r*s*a,z) for k,a,z in shape] for s in (-1,1)]
        if last:
            for j,side in enumerate(rings):
                for i,tone in enumerate(strakes):
                    face = [last[j][i],side[i],side[i+1],last[j][i+1]]
                    f.face(face[::-1] if j else face,tone)
            f.face([last[0][-1],rings[0][-1],rings[1][-1],last[1][-1]],'Deck')
            if x<-4.286 or x>3.817:
                for j,side in enumerate(rings):
                    a,b = last[j][-1],side[-1]
                    for z in (.111,.207):
                        f.tube((a[0],a[1],a[2]+z),(b[0],b[1],b[2]+z),
                               .014,'Paddle trim' if z<.16 else 'Varnish',n=5)
                    for p in (a,b):
                        f.tube(p,(p[0],p[1],p[2]+.216),.013,'Fan casing',n=5)
        else:
            f.face(rings[0]+rings[1][1:][::-1],'Cream paint')
        last = rings
    f.face(rings[1]+rings[0][1:][::-1],'Cream paint')


def excursions():
    """One of the old steamers lies at her berth below the terrace."""
    paddle_steamer(city.child(.784,-3.453,.0,-1.376,name='Raddampfer'),Random(1879))


def paddle_steamer(f,rng,under_way=False):
    """A restored Elbe paddle steamer with a glazed saloon and awnings aft."""
    if under_way:
        steamer_hull(f,('Hull red','Wheel green','White paint','White paint','Paddle trim','White paint','Varnish'))
    else:
        steamer_hull(f)
    f.box(-.261,.0,.321,8.17,1.044,.171,'Wheel green')
    for s in (-1,) if under_way else (-1,1):
        g = f.child(d=.811*s,z=.196,turn=180. if s>0 else .0)
        paddle_housing(g)
        for x in (-3.919,-3.337,-2.761,-2.166,-1.611,-1.129,
                  1.119,1.647,2.173,2.627,3.111,3.506):
            q = f.child(x,.567*s)
            q.tube((.0,.0,.174),(.0,.039*s,.174),.063,'Gilt',n=9)
            q.tube((.0,.031*s,.174),(.0,.047*s,.174),.044,'Lapis',n=9)
    # White casings with mahogany window frames line the main deck.
    for x,w,n in ((-2.703,3.441,13),(2.339,2.81,11)):
        g = f.child(x)
        g.box(.0,.0,.544,w,.931,.449,'White paint')
        g.box(.0,.0,.781,w+.147,1.101,.081,'Fan casing')
        g.box(.0,.0,.834,w+.083,1.096,.039,'Deck')
        for s in (-1,1):
            q = g.child(d=.473*s,turn=180. if s>0 else .0)
            if under_way and s>0:
                # Only the rail shows on the side away from the viewer.
                rail(q.child(d=-.063,z=.841),w,.197,n,'Fan casing','Paddle trim')
                continue
            q.box(.0,-.006,.58,w-.059,.031,.324,'Varnish')
            for j in range(n):
                u = ((j+.5)/n-.5)*(w-.077)
                panel(q,u,-.024,.587,(w-.077)/n-.036,.243,
                      rng.choice(('Boat windows','Smoke glass',pane(rng,True))))
                q.box(u,-.03,.604,(w-.077)/n,.017,.017,'Mast')
            q.box(.0,-.071,.757,w+.191,.039,.039,'Wheel green')
            q.box(.0,-.057,.393,w+.121,.031,.049,'White paint')
            lifering(q.child(.351*w,-.086,.456),.083)
            g.box(s*w*.503,.0,.586,.039,.313,.371,'Varnish')
            rail(q.child(d=-.063,z=.841),w,.197,n,'Fan casing','Paddle trim')
    # Engine room and a black, cream-banded stack, with a small steam whistle.
    f.box(.0,.0,.623,1.956,1.137,.616,'White paint')
    f.box(.0,.0,.943,2.046,1.346,.071,'Paddle trim')
    f.box(-.36,.0,1.111,1.204,.776,.269,'Cream paint')
    f.box(-.36,.0,1.249,1.286,.817,.041,'Saloon rail')
    stack = f.child(-.393,.0,1.249)
    for a,b,r,tone in (
            (.0,.171,.216,'Wheel green'),(.13,1.31,.163,'Black paint'),(.87,1.03,.171,'Fan casing'),
            (.84,.872,.176,'Paddle trim'),(1.028,1.06,.176,'Paddle trim'),
            (1.29,1.34,.187,'Black paint'),(1.338,1.352,.155,'Tar')) if under_way else (
            (.0,.171,.216,'Wheel green'),(.13,.821,.167,'Fan casing'),
            (.823,1.18,.169,'Black paint'),(.819,.857,.177,'Saloon rail'),
            (1.136,1.196,.191,'Black paint'),(1.19,1.209,.163,'Tar')):
        stack.tube((-.11*a,.0,a),(-.11*b,.0,b),r,tone,n=16)
    stack.tube((.241,.0,.037),(.241,.0,.716),.029,'Burnished bronze',n=8)
    stack.tube((.241,.0,.697),(.241,.0,.836),.061,'Gilt',n=9)
    for s in (-1,1):
        f.tube((-.474,.133*s,2.079),(-1.211,.517*s,.864),.007,'Cord',n=4)
        f.tube((-.474,.133*s,2.079),(.714,.533*s,.933),.007,'Cord',n=4)
        for x in (-.784,-.576,-.363,-.15,.053):
            f.box(x,.401*s,1.129,.16,.034,.131,'Lapis')
    pilot = f.child(.719,z=.967)
    pilot.box(.0,.0,.216,.591,.891,.459,'Varnish')
    pilot.box(.0,.0,.471,.714,.994,.067,'White paint')
    for i in range(4):
        g = spoke(pilot,.307 if i%2 else .457,i*pi*.5)
        for j in range(-1,2):
            w = .261 if i%2 else .176
            panel(g,j*w,.0,.297,w-.029,.193,panes[3] if j!=1 else 'Smoke glass')
    for s in (-1,1):
        pilot.lump(.0,s*.476,.453,.049,.044,.046,
                   'Signal green' if s<0 else 'Signal red',n=7)
    # The open observation deck is shaded at one end. Varied passenger poses
    # break up the straight bright lines of the canopy and the upper handrails.
    f.box(-2.957,.0,1.367,2.733,1.097,.044,'Sail')
    f.box(-2.957,.0,1.331,2.761,1.116,.047,'Paddle trim')
    for s in (-1,1):
        for j in range(8):
            f.box(-4.281+j*.383,.507*s,1.09,.021,.021,.527,'White paint')
        for x in (-3.919,-3.421,-2.923,-2.316,-1.723,1.476,2.017,2.561,3.137):
            f.box(x,.263*s,.911,.273,.327,.119,'Varnish')
            if rng.random()<.81:
                visitor(f.child(x,.321*s,.891,turn=180. if s>0 else .0),rng,.216,True)
    for x in (1.124,1.761,2.811,3.349,-1.174,-1.496):
        visitor(f.child(x,-.159,.847,turn=rng.uniform(-96.,109.)),rng,.217)
    for x,z,colors in ((-5.036,1.113,('Black paint','Scarlet','Canary')),
                       (4.71,1.59,('White paint','Pennant'))):
        f.tube((x,.0,.313),(x-.071,.0,z),.016,'Mast',.011,n=6)
        f.lump(x-.071,.0,z,.031,.031,.037,'Gold leaf',n=6)
        if not under_way:
            flag(f.child(x-.071,.0,z-.026),.397,.199,colors)
    if under_way:
        # A fine evening: the decks are full, everybody stands at the rail to wave across.
        for x in (-4.62,-4.31,-4.02,-3.62,-2.71,-2.2,-1.86,1.33,1.62,2.03,2.32,2.66,3.02,3.52,3.93,4.22):
            for s in (-1,1):
                if rng.random()<.72:
                    deck = .331 if abs(x)>3.75 else .853
                    visitor(f.child(x+rng.uniform(-.07,.07),s*(.35 if abs(x)>4. else .45),deck,turn=(180. if s>0 else .0)+rng.uniform(-30.,30.)),rng,.23)
        for x in (-2.9,2.4):
            f.light('Dampfer',(x,-.75,.9),.75,.2,'ffc37c')
        return
    for x in (-3.647,-1.933,1.663,3.177):
        f.light('Dampfer',(x,-.397,.746),.267,.119,'ffc37c')


def muse(f,h,pose,mat='Bronze figure'):
    f.tube((.0,.0,.0),(.0,.0,h*.193),h*.173,mat,.113*h,n=6)
    f.tube((.0,.0,h*.061),(.0,.0,h*.567),h*.196,mat,.131*h,n=8)
    f.tube((.0,.0,h*.547),(.0,.0,h*.801),h*.127,mat,.172*h,n=6)
    f.lump(.0,-.012*h,.896*h,.122*h,.115*h,.151*h,mat,n=6)
    for side in (-1,1):
        lift = side==(1 if pose%2 else -1)
        f.line([(.133*h*side,.0,h*.741),(.228*h*side,-.063*h,.611*h),
                (.321*h*side,-.266*h,h*(.889 if lift else .426))],.059*h,mat,n=5)
        if lift and pose:
            f.tube((.321*h*side,-.266*h,.12*h),(.321*h*side,-.266*h,1.188*h),
                   .027*h,'Burnished bronze',n=4)
    if not pose:
        f.tube((.0,.0,h*.949),(.0,.0,h*1.024),.162*h,mat,n=7)


def fama(f):
    """Gilded messenger, with one leg trailing behind the supporting globe."""
    g = f.child(turn=11.)
    g.lump(.0,.0,.061,.093,.093,.094,'Gold leaf',n=8)
    for s in (-1,1):
        g.tube((.066*s,.041*s,.163 if s<0 else .091),(.0,.0,.35),.031,'Gilt',.064,n=6)
        g.tube((.0,.0,.511),(.116*s,-.039,.604 if s<0 else .476),.029,'Gold leaf',n=6)
        wing = [(s*x,.061+w,z) for x,w,z in (
            (.029,.0,.441),(.169,.041,.651),(.347,.129,.696),
            (.279,.114,.581),(.323,.153,.611),(.264,.11,.523),
            (.197,.06,.403),(.061,.014,.379))]
        g.face(wing,'Gold leaf')
        for k in range(3):
            g.tube((.041*s,.069,.434+.057*k),(.244*s,.17,.513+.076*k),.017,'Gilt',n=4)
    g.tube((.037,.0,.163),(.0,.0,.356),.126,'Gold leaf',.067,n=8)
    g.tube((.0,.0,.35),(-.041,.0,.527),.061,'Gold leaf',.087,n=8)
    g.lump(-.057,-.013,.581,.067,.061,.079,'Gilt',n=7)
    g.tube((-.073,-.044,.59),(-.461,-.029,.819),.013,'Gilt',.041,n=7)
    g.tube((-.387,-.037,.777),(-.479,-.029,.83),.041,'Gold leaf',.079,n=8)


def prism_dome(f):
    """The folded glazed roof of the Kunstakademie, locally the Zitronenpresse."""
    rng = Random(1894)
    n = 8
    profile(f,((-.14,1.573),(.061,1.591),(.146,1.557),(.211,1.477),
               (.761,1.463),(.797,1.573),(.913,1.57)),
            'Pillnitz stone',n,pi/8.,closed=True)
    for j in range(n):
        p = spoke(f,1.363,j*pi/4.,.241)
        for k in (-1,0,1):
            arched_pane(p.child(k*.333),.201,.407,pane(rng,True),'Moulding','Rafter',False)
        for s in (-1,1):
            p.box(s*.514,.0,.229,.117,.134,.579,'Cornice')
            p.lump(s*.49,-.047,.571,.091,.119,.114,'Carving',n=7)
    profile(f,((.893,1.457),(.949,1.461),(.979,1.381)),'Old copper',32)
    rows = ((.941,1.386), (1.319,1.307), (1.696,1.136),
            (1.983,.947), (2.206,.647), (2.34,.319), (2.377,.163))
    count = 32
    def point(j,k):
        z,r = rows[k]
        fold = .897 if j%2 else 1.
        return radial(r*fold,j*pi*2./count,z)
    for j in range(count):
        for k in range(len(rows)-1):
            f.face([point(j,k),point(j+1,k),point(j+1,k+1),point(j,k+1)],
                   'Prism' if j%2 else 'Academy glass')
            if not k%2:
                f.tube(point(j,k),point(j+1,k),.017,'Dome iron',n=4)
        f.line([point(j,k) for k in range(len(rows))],.023,
               'Dome iron' if j%2 else 'Copper seam',n=5)
    profile(f,((2.349,.257),(2.429,.217),(2.467,.194),(2.54,.106)),
            'Old copper',16,closed=True)
    fama(f.child(z=2.541))
    for s in (-1,1):
        f.light('Fama',(1.211*s,-1.771,1.146),2.117,.34,'ffd775',(.0,.0,2.847))


def column(f,h,r,mat='Moulding',detail=True):
    f.tube((.0,.0,.117),(.0,.0,h-.131),r,mat,.854*r,n=10 if detail else 7)
    for z,tone in ((.057,'Cornice'),(h-.049,'Carved stone')):
        f.box(.0,.0,z,2.613*r,2.613*r,.114,tone)
    for z in (.117,h-.156):
        f.tube((.0,.0,z-.047),(.0,.0,z+.039),1.257*r,'Carving',n=9)
    if detail:
        for j in range(6):
            a = j*pi/3.
            x,d,z = radial(r,a,h-.104)
            f.lump(x,d,z,.377*r,.407*r,.691*r,'Carved stone',n=6,bands=2)


def academy_face(f,w,b,h,n,rng,main,plain=False):
    f.box(.0,.0,h*.5,w,b,h,'Pillnitz stone')
    for z,t,depth,mat in (
            (.139,.264,.041,'Granite'),(.317,.107,.077,'Carving'),
            (.894,.061,.066,'Cornice'),(.966,.076,.094,'Carved stone'),
            (h-.229,.119,.113,'Cornice'),(h-.119,.131,.174,'Moulding'),
            (h-.017,.073,.217,'Carved stone')):
        f.box(.0,.0,z,w+depth,b+depth,t,mat)
    bay = (w-.219)/n
    g = f.child(d=-b*.5-.026)
    for i in range(n):
        x = (i-(n-1)*.5)*bay
        q = g.child(x)
        arched_pane(q.child(z=.369),bay*.57,.416,pane(rng),'Buff','Hollow',False)
        arched_pane(q.child(z=1.237),bay*.636,h-1.713,pane(rng,True),
                    'Moulding','Walnut',not plain)
        q.box(.0,-.033,1.122,bay*.731,.094,.133,'Cornice')
        if main:
            oculus(q.child(z=h-.39,d=-.029),.097,.081,'Gilt')
    for i in range(n+1):
        x = (i-n*.5)*bay
        q = g.child(x)
        if main:
            column(q.child(d=-.206,z=.973),h-1.231,.107)
            q.box(.0,-.157,.49,.29,.377,.981,'Reclaimed stone')
        else:
            pilaster(q.child(d=-.047,z=.993),.141,h-1.247,'Cornice',False)
        if i%2==0 and not plain:
            q.lump(.0,-.061,h+.1,.084,.097,.141,'Buff',n=6)
    if main:
        f.box(.0,-.5*b-.157,h-.127,w+.31,.443,.249,'Cornice')
        pediment(g.child(d=-.339,z=h+.041),w+.141,.511,'Buff')
        oculus(g.child(d=-.401,z=h+.231),.167,.117,'Gilt')
        for side in (-1,1):
            p = g.child(side*.461*w,-.104,h+.041)
            p.box(.0,.0,.059,.216,.243,.164,'Buff')
            muse(p.child(z=.129),.421,0,'Gold leaf')
            g.light('Ateliers',(side*.36*w,-.671,.797),2.394,.273,'ffd28c',
                    (side*.36*w,.0,h))
        rail(g.child(z=.943,d=-.391),w-.196,.193,n*4,'Carving','Moulding')
    for s in (-1,1):
        side = f.child(x=s*(w*.5+.017),turn=s*90.)
        for j in range(4):
            u = (j-1.5)*b*.24
            arched_pane(side.child(u,z=1.269),b*.137,h-1.729,pane(rng),'Buff','Hollow',False)
    return f.child(z=h)


def academy():
    rng = Random(1893)
    f = city.child(-5.101,5.437,high,name='Kunstakademie')
    # The long studio wing opens to the terrace. A projecting portico masks
    # its middle bays and the octagonal hall stands a little behind it.
    for s in (-1,1):
        q = f.child(3.684*s)
        top = academy_face(q,3.819,3.144,2.771,5,rng,False)
        hip(top,3.877,3.187,.616,'Copper roof')
        for j in range(8):
            x = (j-3.5)*.461
            top.tube((x,-1.59,.019),(max(-1.,min(1.,x)),.0,.631),
                     .017,'Roof ribs',n=4)
        rail(top.child(d=-1.527),3.797,.174,19,'Buff','Moulding')
    top = academy_face(f.child(d=-.273),3.546,3.723,2.926,4,rng,True)
    hip(top,3.661,3.791,.463,'Sea patina')
    hall = f.child(-2.887,2.147)
    profile(hall,((.0,1.499),(3.224,1.499),(3.276,1.621)),
            'Pillnitz stone',8,pi/8.,closed=True)
    prism_dome(hall.child(z=3.244))
    for s in (-1,1):
        q = f.child(s*4.944,1.996)
        q.box(.0,.0,1.316,1.254,3.267,2.644,'Pillnitz stone')
        hip(q.child(z=2.636),1.379,3.321,.491,'Sea patina')
    q = f.child(.14,.113,3.167)
    profile(q,((.0,.517),(.196,.553),(.376,.417),(.489,.261),(.536,.031)),
            'Green copper',16)
    q.lump(.0,.0,.569,.061,.061,.081,'Gold leaf',n=6)


def mansard(f,w,b,h,tone='Green copper',seam='Copper seam',detail=True):
    """A gently flared hip, with a break in slope just below the top ridge."""
    section = ((.0,.0,.0),(.051,.016,.137),(.174,.061,.217),(.59,.154,.367),
               (.669,.162,.437),(.749,.186,.531),(1.,.5,.764))
    def ring(k):
        z,i,j = section[k]
        u = max(.031,.5*w-j*min(b,w)*.5)
        v = b*(.5-i)
        return [(-u,-v,z*h),(u,-v,z*h),(u,v,z*h),(-u,v,z*h)]
    for i in range(len(section)-1):
        low,top = ring(i),ring(i+1)
        for k in range(4):
            a = (k+1)%4
            if i==len(section)-2 and k%2:
                f.face([low[k],low[a],top[k]],tone)
            else:
                f.face([low[k],low[a],top[a],top[k]],tone)
    if not detail:
        return
    for s in (-1,1):
        for j in range(17):
            t = j/8.-1.
            points = []
            for k in range(len(section)):
                x,d,z = ring(k)[2]
                points.append((x*t,d*s,z+.009))
            f.line(points,.013,seam,n=4)
        x,d,z = ring(4)[2]
        f.box(.0,s*d,z,w-.431*b,.024,.034,seam)


def dormer(f,r,mat,glass):
    f.box(.0,.151,.143,r*1.693,.356,.27,'Moulding')
    panel(f,.0,-.033,.141,r*1.173,.197,glass)
    f.prism([(-r,.261),(r,.261),(.0,.409)],.116,.433,mat)
    f.box(.0,-.044,.143,.024,.031,.201,'Walnut')


def rococo(f,w,h):
    """A low shell pediment with scrolling shoulders and an oval cartouche."""
    arc = [(w*x,h*z) for x,z in (
        (.5,.0),(.49,.14),(.414,.13),(.347,.193),(.294,.349),(.331,.438),
        (.32,.533),(.24,.58),(.189,.611),(.164,.747),(.106,.916),(.057,.974))]
    f.prism(arc+[(.0,h)]+[(-x,z) for x,z in arc[::-1]],.0,.216,'Pillnitz stone')
    for s in (-1,1):
        path = [(x*s,-.114,z) for x,z in arc[1:]]+[(.0,-.114,h)]
        for a,b in zip(path,path[1:]):
            f.beam(a,b,.076,.131,'Carved stone')
        for x,z in ((.307,.427),(.198,.617)):
            f.tube((s*w*x,-.087,h*z),(s*w*x,-.174,h*z),.094,'Moulding',n=8)
            f.lump(s*w*x,-.176,h*z,.054,.041,.051,'Gilt',n=6)
    oculus(f.child(d=-.116,z=h*.413),w*.109,h*.253,'Hollow','Carving')
    f.lump(.0,-.111,h+.049,.073,.077,.107,'Gilt',n=6)


def sekundogenitur():
    rng = Random(1897)
    f = city.child(9.614,4.369,high,name='Sekundogenitur')
    w,b,h = 6.617,1.983,2.077
    f.box(.0,.0,h*.5,w,b,h,'Butter')
    for z,a,t in ((.129,.171,.264),(.743,.089,.069),(.843,.141,.106),
                  (1.931,.131,.117),(2.039,.192,.094)):
        f.box(.0,.0,z,w+a,b+a,t,'Moulding')
    top = f.child(z=h)
    mansard(top,w+.49,b+.213,.981)
    n = 11
    g = f.child(d=-.5*b-.013)
    for j in range(n):
        u = (j-5)*.583
        middle = abs(j-5)<2
        p = g.child(u,-.119 if middle else .0)
        if middle:
            p.box(.0,.071,h*.5,.584,.123,h,'Butter')
        arched_pane(p.child(z=.131),.302,.53,'Walnut' if j==5 else pane(rng))
        arched_pane(p.child(z=1.047),.303,.623,pane(rng,True),'Moulding','Hollow')
        p.box(.0,-.041,.897,.367,.106,.143,'Cornice')
        pediment(p.child(d=-.057,z=1.719),.452,.114,'Carving','Moulding',False)
        if j!=5:
            oculus(p.child(z=1.789,d=-.114),.054,.037,'Carved stone')
        if not middle:
            dormer(top.child(u,-b*.514,.134),.171,'Copper roof',pane(rng))
    for j in range(12):
        u = (j-5.5)*.583
        p = g.child(u,-.147 if abs(u)<1.17 else -.031)
        if abs(u)<1.17:
            column(p.child(z=.071),1.884,.08,'Carved stone',False)
        else:
            pilaster(p.child(z=.071),.124,1.843,'Cornice',False)
    g.box(.0,-.2,.807,2.04,.319,.091,'Moulding')
    g.box(.0,-.133,2.063,2.157,.344,.121,'Carved stone')
    rail(g.child(d=-.357,z=.814),1.973,.193,17,'Old copper','Gilt')
    rococo(g.child(d=-.174,z=2.037),2.153,.903)
    for s in (-1,1):
        p = f.child(x=3.323*s,turn=90.*s)
        for j in (-1,0,1):
            arched_pane(p.child(j*.491,z=.197),.311,.449,pane(rng),'Buff','Hollow',False)
            arched_pane(p.child(j*.491,z=1.076),.311,.597,pane(rng),'Cornice','Hollow',False)
        f.light('Bibliothek',(s*.896,-1.761,.227),2.257,.214,'ffcd91',(s*.944,-1.193,1.757))


def lamp(f,h=.799,twin=False,light=True):
    tone = 'Cast iron'
    profile(f,[(.0,.059),(.061,.059),(.073,.046),(.149,.031),(.177,.032),
               (.193,.023),(.243,.019),(h-.077,.011),(h,.013)],tone,7)
    for s in ((-1,1) if twin else (0,)):
        if s:
            f.line([(.0,.0,h-.207),(.116*s,.0,h-.147),(.134*s,.0,h+.019)],.012,tone,n=5)
            f.tube((.0,.0,h-.11),(.133*s,.0,h-.08),.009,'Tin',n=4)
        cap = f.child(.134*s,.0,h)
        cap.tube((.0,.0,-.014),(.0,.0,.019),.024,tone,.044,n=6)
        cap.tube((.0,.0,.019),(.0,.0,.131),.039,'Lamp glass',.057,n=6)
        cap.tube((.0,.0,.131),(.0,.0,.173),.071,tone,.016,n=6)
        cap.lump(.0,.0,.181,.014,.014,.023,'Gilt',n=5,bands=2)
    if light:
        f.light('Terrassenlicht',(.0,.0,h+.057),1.061 if twin else .641,.189,'ffb25e')


def bench(f):
    for x in (-.187,.187):
        f.box(x,.0,.041,.031,.123,.101,'Black paint')
        f.tube((x,.041,.0),(x,.077,.187),.013,'Black paint',n=4)
    for i in range(3):
        f.box(.0,-.054+.049*i,.109,.517,.039,.019,'Deck')
    for i in range(2):
        f.box(.0,.069+.007*i,.139+.037*i,.513,.019,.031,'Varnish')


def bollard(f):
    f.box(.0,.0,.017,.123,.076,.039,'Tar')
    f.tube((.0,.0,.031),(.0,.0,.111),.043,'Cast iron',.031,n=6)
    f.box(.0,.0,.111,.143,.061,.037,'Mustard')


def parasol(f,cloth,r,rng,lit=False):
    h = .467+.137*r
    f.tube((.0,.0,.0),(.0,.0,h+.157),.017,'Walnut',.011,n=6)
    f.tube((.0,.0,.0),(.0,.0,.039),.094,'Basalt',.069,n=7)
    for i in range(10):
        a,b = i*pi/5,(i+1)*pi/5
        c = (a+b)*.5
        sail = 'Sail' if i%2 else cloth
        tip = (0.,0.,h+.157)
        p,q = radial(r,a,h),radial(r,b,h)
        m = radial(.931*r,c,h+.024)
        f.face([tip,p,m,q],sail)
        f.face([p,radial(r,a,h-.053),radial(.941*r,c,h-.074),radial(r,b,h-.053),q,m],sail)
        if i%2:
            f.tube((0.,0.,h-.124),p,.008,'Pale courses',n=4)
    f.lump(0.,0.,h+.161,.019,.019,.026,'Gilt',n=6)
    f.tube((0.,0.,.144),(0.,0.,.172),.149,'White paint',n=8)
    for i in range(3):
        seat = spoke(f,.244,i*2.*pi/3)
        seat.tube((0.,0.,.0),(0.,0.,.107),.023,'Cast iron',n=4)
        seat.box(0.,0.,.107,.141,.141,.019,'Walnut')
        seat.box(0.,-.067,.161,.139,.019,.131,'Walnut')
        if rng.random()<.61:
            visitor(seat.child(z=.076,turn=175.),rng,.201,True)
    if lit:
        f.light('Café',(.011,-.067,.31),.707,.124,'ffd883')


def linden(f,h,r,rng,close=False):
    """Multi-stemmed street trees, the high edge catching the last of the light."""
    crown = f.child(name='Crown clusters • Brühlsche Terrasse')
    birch = rng.random()<.29
    bark,family = ('Lime tree','Birch') if birch else ('Trunk','Lime')
    lean = (rng.uniform(-.149,.172),rng.uniform(-.142,.186),h*.612)
    # The trunk stands on the bank. Its fork travels with the leaves so
    # that the dark, shaded twigs stay inside the canopy during a tilt.
    elbow = (.714*lean[0],.714*lean[1],h*.409)
    f.tube((.0,.0,-.117),elbow,h*.037,bark,h*.024,n=6)
    first = len(crown.parts.faces)
    crown.tube(elbow,lean,h*.025,bark,h*.019,n=5)
    count,fans = (14,28) if close else (9,20)
    summer = rng.choice((0,0,1,1,2))
    start = rng.random()*2.*pi
    for i in range(count):
        t = (i+.5)/count
        a = start+i*2.399
        radius = rng.uniform(.474,.841)*r*(1.-.617*t)
        x,d = lean[0]+radius*cos(a),lean[1]+radius*sin(a)
        z = h*(.504+.413*t)+rng.uniform(-.053,.054)
        size = rng.uniform(.49,.77)*r*(1.-.293*t)*(1. if close else 1.1)
        if t<.497 and close:
            crown.tube(elbow,(x,d,z),.021*h,bark,.008*h,n=4)
        # A shaded heart closes each cluster. Fans of tilted leaves break its outline, with the
        # palest new growth on top.
        tone = summer+int(2.841*t)+rng.randint(0,2)
        crown.lump(x,d,z,.47*size,.45*size,.47*size,'%s leaf %d'%(family,min(4,max(0,tone-1))),rng,n=5)
        for j in range(fans):
            q = a+j*2.399
            v = 2.*(j+rng.uniform(.1,.9))/fans-1.
            u = size*rng.uniform(.5,.78)
            base = x+u*sqrt(1.-v*v)*cos(q),d+u*sqrt(1.-v*v)*sin(q),z+u*v
            hue = tone+round(1.5*v)+rng.choice((-1,0,0,1))
            for k in (-1,0,1):
                long = size*rng.uniform(.25,.48)
                leaf(crown,base,long,.44*long,q+k*.95,size*(.33*v+rng.uniform(-.25,.2)),
                     '%s leaf %d'%(family,min(6,max(0,hue+(k==0)))))
    crown.finish_crown(first)


def terrace_steps(f,width,rng):
    rise,run = high-quay,1.659
    for i in range(17):
        h = rise*(i+1)/17.
        tone = rng.choice(('Pale courses','Carved stone','Undercoat','Pale courses'))
        f.box(.0,run*(i+.5)/17.,h*.5-.013,width,run/17.+.014,h+.026,tone)
    for s in (-1,1):
        g = f.child(width*.5*s,.0,.0,90.)
        g.prism([(-.066,.0),(run+.071,.0),(run+.071,rise+.167),(-.066,.149)],
                .0,.147,'Pillnitz stone')
        g.beam((-.101,.0,.186),(run+.117,.0,rise+.191),.096,.181,'Carved stone')
        for x,z in ((-.071,.0),(run+.119,rise)):
            q = g.child(x,z=z)
            q.box(.0,.0,.169,.267,.243,.341,'Buff')
            q.box(.0,.0,.31,.303,.314,.069,'Cornice')
            q.lump(.0,.0,.413,.101,.101,.117,'Moulding',n=7)
        for j in range(5):
            t = .25*j
            g.tube((t*run,.0,t*rise+.143),(t*run,.0,t*rise+.354),.013,'Cast iron',n=4)
        g.tube((.0,.0,.354),(run,.0,rise+.354),.019,'Gilt',n=5)
    for x,i in ((.43,3),(.19,9),(-.23,11)):
        visitor(f.child(x,run*(i+.5)/17.,rise*(i+1)/17.,rng.uniform(-36.,27.)),rng)


def bastion(f,a,b,rng):
    """Arched entrances to the old fortress, topped by a balustrade."""
    w = b-a
    n = max(1,round(w/1.787))
    bay = w/n
    for j in range(n):
        x = a+bay*(j+.5)
        p = f.child(x,1.409,quay)
        if abs(x)<23.:
            arch(p,.673,.354,.341,.096,'Pillnitz stone','Arch shade',n=10,deep=True)
            arch(p.child(d=-.011),.494,.337,.227,.043,'Old stone',
                 'Walnut' if j%3==1 else pane(rng,True),n=7)
            for t in (-1,0,1):
                p.box(.119*t,-.043,.189,.016,.021,.39,'Rafter')
            p.box(.0,-.049,.39,.477,.031,.018,'Walnut')
            p.prism([(-.064,.681),(.064,.681),(.1,.831),(-.1,.831)],
                    -.153,.11,'Moulding')
            for t in (-1,1):
                p.box(t*.369,-.104,.373,.137,.117,.069,'Carved stone')
            if j%3==0:
                p.light('Kasematten',(.0,-.239,.341),.396,.117,'ffac51',(.0,.0,.446))
    g = f.child((a+b)*.5,1.526,high)
    g.box(.0,.0,.033,w,.173,.081,'Buff')
    g.box(.0,.0,.26,w,.136,.061,'Carved stone')
    m = max(1,ceil(w/1.253))
    for j in range(m+1):
        p = g.child(w*(j/m-.5))
        p.box(.0,.0,.127,.134,.169,.24,'Cornice')
        p.box(.0,.0,.256,.157,.187,.06,'Moulding')
        if j<m and abs(a+j*w/m)<29.:
            rail(p.child(x=.5*w/m,z=.066),w/m,.161,8,'Carving')


def rietschel(f):
    f.box(.0,.0,.046,.747,.631,.089,'Granite')
    f.box(.0,.0,.137,.56,.494,.091,'Old stone')
    f.box(.0,.0,.431,.391,.349,.517,'Reclaimed stone')
    f.box(.0,.0,.617,.477,.411,.091,'Buff')
    for j in range(3):
        q = spoke(f,.297,j*2.094,.149)
        q.box(.0,.0,.071,.173,.217,.144,'Granite')
        muse(q.child(z=.116),.323,j,'Bronze figure')
    f.box(.0,.0,.736,.276,.276,.161,'Old stone')
    f.tube((.0,.0,.79),(.0,.0,.913),.106,'Bronze figure',.164,n=8)
    f.lump(.0,.0,.91,.204,.114,.097,'Bronze figure',n=8)
    f.lump(.0,.0,1.053,.107,.114,.147,'Bronze figure',n=8)


def promenade():
    rng = Random(1848)
    f = city.child(name='Brühlsche Terrasse')
    spans = ((-43.,-12.411),(-10.634,2.173),(4.366,15.217),
             (17.416,21.691),(24.313,43.))
    for a,b in spans:
        bastion(f,a,b,rng)
    for x,w in ((-11.523,1.774),(3.267,2.187),(16.317,2.196)):
        terrace_steps(f.child(x,-.231,quay),w,rng)
    pavement = city.child(name='Marble tiles • Terrassenufer')
    for i in range(182):
        x = (i-91)*.364
        for j in range(4):
            tone = rng.choice(('Cobble I','Cobble II','Cobble III','Pale courses'))
            paver(pavement,x,-.637+.281*j,quay+.011,.351,.273,tone)
        paver(pavement,x,1.887,high+.013,.347,.523,rng.choice(('Pavement','Pale courses')))
    for x in range(-31,32,2):
        if 1.<x<5.:
            continue
        bollard(f.child(x,-.893,quay))
        if (x+1)%4==0:
            lamp(f.child(x-.184,-.693,quay),.673,x%3==0,x%8==7 and abs(x)<18.)
    # Pale parasols and folding chairs to either side of the main stairs.
    for start,n,d,z in ((-6.946,5,.301,quay),(6.913,4,.4,quay),
                        (-4.268,4,2.659,high),(7.069,3,2.563,high),
                        (10.351,3,2.621,high),(-16.83,3,2.583,high)):
        for j in range(n):
            p = f.child(start+j*.983,d+rng.uniform(-.134,.141),z,turn=rng.uniform(-71.,71.))
            parasol(p,rng.choice(('Sail','Sail','Canvas','Butter')),.432,rng,j%3==0)
    rietschel(f.child(9.687,2.351,high))
    for i,x in enumerate((-21.,-17.747,-11.017,-8.347,-6.511,.813,4.876,9.133,13.17,17.13,19.81)):
        lamp(f.child(x,1.883,high),.823,True,i%2==0)
    for x in (-22.,-19.,-14.976,-8.311,-6.768,-5.117,-.071,1.539,5.613,8.737,13.214,17.974,20.946):
        bench(f.child(x,2.091,high))
    for x,d,n in ((-18.861,1.971,4),(-11.85,2.936,3),(-7.286,2.367,3),(-5.34,2.793,2),
                  (-2.01,2.057,3),(.047,2.413,3),(1.463,3.316,4),(2.813,2.811,2),
                  (4.246,2.457,3),(5.31,2.963,4),(8.34,2.076,2),(11.317,2.131,3),
                  (13.776,3.113,4),(16.994,2.033,3),(20.951,2.137,3)):
        for j in range(n):
            visitor(f.child(x+.219*j,d+.077*sin(1.61*j),high,turn=rng.uniform(-177.,179.)),rng)
    for x,d,n in ((-15.361,-.391,3),(-10.139,.164,3),(-7.961,-.319,2),(-4.183,-.427,2),
                  (-1.131,.043,4),(.819,-.341,2),(5.864,.213,3),(8.947,-.377,2),
                  (12.973,.169,2),(14.227,-.417,4),(19.716,.103,2)):
        for j in range(n):
            visitor(f.child(x+.197*j,d+.083*sin(j*1.913),quay,turn=rng.uniform(-146.,157.)),rng)
    for x,d,h,r in (
            (-27.764,2.529,2.661,1.079),(-23.661,2.443,2.396,.917),
            (-19.153,2.941,2.741,1.041),(-17.616,2.631,1.944,.691),
            (-13.687,2.51,2.113,.819),(-9.516,2.719,2.076,.811),
            (-8.411,2.511,1.716,.636),(-5.971,2.494,1.679,.66),
            (-.713,2.647,1.791,.721),(1.251,4.441,2.461,.813),
            (5.657,4.47,1.914,.733),(6.011,2.737,1.746,.634),
            (13.481,2.914,2.316,.897),(14.714,2.513,1.637,.719),
            (19.641,3.613,1.791,.751),(22.441,2.619,2.134,.964),
            (24.671,2.727,2.714,1.217)):
        q = f.child(x,d,high)
        profile(q,((.0,.24),(.044,.241),(.056,.214)),'Granite',10,closed=True)
        linden(q,h,r,rng)
    for x,d,h in ((-19.419,.123,1.717),(-13.164,.017,1.541),(-8.71,.174,1.671),
                  (-1.662,.513,1.146),(5.371,.277,1.312),(11.177,.379,1.767),
                  (14.716,.43,1.234),(17.977,.061,1.761),(20.877,.333,1.339)):
        q = f.child(x,d,quay)
        q.box(.0,.0,.036,.381,.381,.091,'Granite')
        linden(q,h,h*.311,rng)


def copper_hood(f,r,h,tone='Green copper',detail=False):
    levels = ((.0,1.),(.041,1.071),(.101,.991),(.224,.841),(.387,.511),
              (.481,.339),(.539,.311),(.591,.416),(.629,.41),(.689,.297),
              (.744,.174),(.969,.066),(1.,.037))
    profile(f,[(h*z,r*u) for z,u in levels],tone,16 if detail else 8,pi/8.)
    f.lump(.0,.0,h,r*.074,r*.074,r*.084,'Gold leaf',n=7)
    if detail:
        for j in range(8):
            a = j*pi/4.
            f.line([radial(r*u+.011,a,z*h) for z,u in levels[:8]],.014,'Roof ribs',n=4)


def kreuzkirche():
    """The darker church on the Altmarkt. Its tower stands over the west door, on the right."""
    x,d = town.spot(4.95,.4745)
    f = scaled(Frame('Kreuzkirche',x,d,town.ground(x,d),84.),.85)
    f.box(.0,1.161,1.683,4.304,3.633,3.369,'Old blocks')
    hip(f.child(d=1.196,z=3.321),4.477,3.789,1.179,'Lead')
    g = f.child(d=-.789)
    g.box(.0,.0,2.163,1.224,1.224,4.316,'Old blocks')
    for j in range(4):
        p = spoke(g,.624,j*pi/2.)
        for s in (-1,1):
            p.box(s*.529,.0,2.051,.137,.144,3.87,'Old stone')
            p.box(s*.526,-.017,3.791,.161,.176,.157,'Shadow')
        arched_pane(p.child(z=2.073),.413,1.144,'Hollow','Old stone','Shadow')
        for i in range(5):
            p.box(.0,-.049,2.191+.164*i,.396,.039,.064,'Walnut')
        for s in (-1,1):
            q = spoke(f.child(d=1.161),1.843 if j%2==0 else 2.177,j*pi/2.).child(s*1.173)
            arched_pane(q.child(z=.431),.514,2.584,panes[2],'Old stone','Hollow')
    for z in (3.351,3.986,4.321):
        g.box(.0,.0,z,1.377,1.364,.113,'Shadow')
    g = g.child(z=4.366)
    profile(g,((-.067,.636),(.0,.677),(.137,.637),(.213,.559),
               (1.061,.557),(1.114,.613),(1.229,.617),(1.279,.506)),
            'Old stone',8,pi/8.,closed=True)
    for i in range(8):
        a = i*pi/4.
        p = spoke(g,.516,a,.207)
        arch(p,.21,.479,.131,.043,'Shadow','Hollow',n=6)
        p.box(.0,.0,.71,.271,.081,.067,'Buff')
        q = spoke(g,.519,a+pi/8.,.171)
        q.tube((.0,.0,.0),(.0,.0,.851),.049,'Granite',n=6)
        if not i%2:
            clock(spoke(g,.65,a,-.627),.233,False)
    p = g.child(z=1.276)
    profile(p,((.0,.533),(.149,.541),(.463,.339),(.514,.244)),
            'Lead',16,closed=True)
    for i in range(8):
        x,d,z = radial(.213,i*pi*.25)
        p.tube((x,d,.517),(x,d,.939),.031,'Old stone',n=6)
    copper_hood(p.child(z=.927),.353,.896,'Lead')
    finial(p.child(z=1.786),.063,.344)


def albertinum():
    """Gallery of the Albertinum above the eastern end of the terrace."""
    rng = Random(1889)
    f = city.child(-17.407,6.834,high,name='Albertinum')
    w,b,h = 9.432,4.979,3.084
    f.box(.0,.0,h*.5,w,b,h,'Quay wall')
    for z,ledge,tone in (
            (.187,.333,'Granite'),(.719,.079,'Cornice'),(.917,.121,'Buff'),
            (2.814,.161,'Carving'),(2.97,.121,'Carved stone'),(3.123,.217,'Buff')):
        f.box(.0,.0,z,w+.156,b+.146,ledge,tone)
    for j in range(4):
        long = j%2==0
        p = spoke(f,.5*(b if long else w)+.017,j*pi/2.)
        n = 13 if long else 7
        bay = ((w if long else b)-.241)/n
        for i in range(n):
            q = p.child((i-.5*(n-1))*bay)
            arched_pane(q.child(z=1.237),bay*.606,1.257,pane(rng,True),
                        'Buff','Walnut',j==0)
            oculus(q.child(z=.523),.157,.114,pane(rng),'Carving')
            q.box(.0,-.013,2.657,bay*.761,.111,.061,'Cornice')
            if not i%2 and j!=2:
                q.lump(.0,-.063,2.673,.103,.061,.111,'Carving',n=6,bands=2)
        for i in range(n+1):
            q = p.child((i-.5*n)*bay)
            pilaster(q.child(z=1.074),.146,1.671,'Carving',False)
        rail(p.child(z=3.227),(w if long else b)-.31,.207,n*3,'Carving','Buff')
    # The high glass centre and the four pavilion roofs.
    f.box(.0,.0,3.274,8.34,3.677,.194,'Grey seams')
    hip(f.child(z=3.37),8.337,3.661,.447,'Prism')
    for j in range(-5,6):
        f.beam((j*.564,-1.831,3.379),(j*.557,.0,3.827),.037,.051,'Tin')
    for s in (-1,1):
        for k in (-1,1):
            q = f.child(3.881*s,1.663*k)
            q.box(.0,.0,1.687,1.973,1.964,3.396,'Pillnitz stone')
            q.box(.0,.0,3.391,2.137,2.107,.157,'Cornice')
            mansard(q.child(z=3.447),2.217,2.176,.864,'Lead','Grey seams',False)
            for i in (0,1 if s>0 else 3):
                if i==0 and k>0:
                    continue
                p = spoke(q,1.007,i*pi*.5)
                for u in (-.479,.0,.479):
                    arched_pane(p.child(u,z=1.276),.314,1.237,pane(rng,True),
                                'Moulding','Walnut',False)
                    arched_pane(p.child(u,z=.277),.301,.47,pane(rng),'Carving','Walnut',False)
                pediment(p.child(d=-.113,z=2.738),1.856,.434,'Carving')
                oculus(p.child(d=-.179,z=2.931),.139,.116,'Hollow')
                for u in (-.84,.84):
                    pilaster(p.child(u,z=.761),.157,1.974,'Cornice',False)
            q.lump(.0,.0,4.379,.107,.114,.139,'Old copper',n=6)
    g = f.child(d=-2.843)
    g.box(.0,.0,1.696,2.359,.877,3.371,'Pillnitz stone')
    g = g.child(d=-.457)
    for u in (-.714,.0,.714):
        arched_pane(g.child(u,z=.261),.537,1.027,'Walnut')
        arched_pane(g.child(u,z=1.661),.411,1.069,pane(rng,True))
    for u in (-1.039,-.367,.367,1.039):
        column(g.child(u,-.14,1.311),1.654,.094,'Carved stone',False)
    pediment(g.child(d=-.191,z=3.037),2.571,.583,'Carving')
    rail(g.child(d=-.193,z=1.291),2.216,.217,17,'Carving','Moulding')
    for j in range(4):
        g.box(.0,-.29+j*.069,.026+j*.053,2.271,.117,.053,'Pale courses')
    for s in (-1,1):
        g.light('Galerie',(.871*s,-.611,.69),2.391,.293,'ffd3a3',
                (.794*s,.0,2.911))


def staendehaus():
    """The arcaded river façade and copper cap of the old Landtag."""
    rng = Random(1907)
    f = city.child(16.947,6.43,high,name='Ständehaus')
    w,b,h = 6.309,4.183,3.464
    f.box(.0,.0,.5*h,w,b,h,'Fortress wall')
    for z in (.1,.876,1.071,2.227,3.279,3.483):
        f.box(.0,.0,z,w+.131,b+.137,.121,'Buff')
    for j in range(4):
        n = 9 if not j%2 else 6
        u = ((w if not j%2 else b)-.204)/n
        q = spoke(f,(b if not j%2 else w)*.5+.029,j*pi/2.)
        for i in range(n):
            g = q.child((i-(n-1)*.5)*u)
            arched_pane(g.child(z=.147),u*.694,.653,pane(rng),'Carving','Rafter',False)
            for z in (1.261,2.397):
                arched_pane(g.child(z=z),u*.561,.74,pane(rng),'Buff','Walnut',j==0)
            if j==0:
                pediment(g.child(d=-.047,z=2.063),u*.811,.133,'Carving','Moulding',False)
        for i in range(n+1):
            pilaster(q.child((i-.5*n)*u,z=1.103),.143,2.174,'Carving',False)
        rail(q.child(z=3.51),n*u,.194,3*n,'Buff','Carving')
    mansard(f.child(z=h),6.687,4.576,1.317,'Lead','Grey seams')
    for i in range(7):
        dormer(f.child(x=(i-3)*.721,d=-2.131,z=3.636),.203,'Lead',pane(rng))
    tower = f.child(-1.646,-1.136)
    tower.box(.0,.0,2.177,2.427,2.493,4.317,'Quay wall')
    for i in range(4):
        g = spoke(tower,1.251,i*pi/2.)
        for k in (-1,0,1):
            arched_pane(g.child(k*.617,z=.319),.457,1.037,'Hollow','Buff','Walnut',False)
            arched_pane(g.child(k*.617,z=1.717),.356,1.471,pane(rng,True))
            oculus(g.child(k*.617,z=3.661),.154,.149,'Hollow')
        for u in (-1.019,-.317,.317,1.019):
            pilaster(g.child(u,z=1.44),.167,1.913)
        g.box(.0,.0,4.293,2.687,.234,.147,'Moulding')
        pediment(g.child(d=-.086,z=4.367),2.591,.513,'Buff')
    top = tower.child(z=4.287)
    profile(top,((.0,1.349),(.294,1.336),(.544,1.264),(.753,1.143),
                 (1.067,.736),(1.193,.469),(1.257,.444),(1.33,.4)),
            'Green copper',24,closed=True)
    for i in range(12):
        a = i*pi/6.
        top.line([radial(r,a,z) for r,z in (
            (1.349,.261),(1.279,.549),(1.164,.747),(.746,1.074),(.476,1.207))],
            .023,'Roof ribs',n=4)
    for i in range(8):
        x,d,z = radial(.309,i*pi/4.)
        top.tube((x,d,1.263),(x,d,1.684),.043,'Moulding',n=6)
    copper_hood(top.child(z=1.656),.463,.811)
    top.tube((.0,.0,2.394),(.0,.0,2.943),.019,'Cast iron',n=6)
    flag(top.child(z=2.936),.557,.253,('White paint','Pennant'))


def hofkirche():
    """A tiered belfry on the river side of the Catholic court church."""
    rng = Random(1751)
    f = city.child(25.449,8.079,high,turn=-4.47,name='Hofkirche')
    w,b,h = 6.861,3.147,3.117
    f.box(.0,.0,h*.5,w,b,h,'Pillnitz stone')
    f.box(.0,.0,3.623,w-.437,2.273,1.491,'Pillnitz stone')
    for z,u,v in ((.137,w,b),(1.213,w,b),(3.17,w,b),(4.331,w-.387,2.371)):
        f.box(.0,.0,z,u+.153,v+.147,.137,'Moulding')
    hip(f.child(z=4.349),w-.131,2.629,.739,'Copper roof')
    for j in range(4):
        long = j%2==0
        n = 10 if long else 5
        a = (.5*b if long else .5*w)+.041
        q = spoke(f,a,j*pi*.5)
        dx = (w-.217)/n if long else (b-.199)/n
        for i in range(n):
            g = q.child((i-(n-1)*.5)*dx)
            arched_pane(g.child(z=.276),.343,.727,pane(rng),'Carving','Walnut',False)
            arched_pane(g.child(z=1.379),.334,1.231,pane(rng,True),'Moulding','Hollow',j==0)
            if long:
                arched_pane(g.child(d=.447,z=3.417),.361,.64,pane(rng),'Buff','Hollow',False)
        for i in range(n+1):
            p = q.child((i-n*.5)*dx)
            pilaster(p.child(z=.213),.147,2.69,'Cornice',False)
            p.box(.0,.0,3.309,.157,.149,.273,'Carving')
            if j!=2:
                muse(p.child(z=3.437),.324,i%2,'Moulding')
        rail(q.child(z=3.194),n*dx,.199,n*3,'Buff','Carving')
    g = f.child(-2.67,-.913)
    g.box(.0,.0,2.106,2.116,2.136,4.226,'Pillnitz stone')
    for j in range(4):
        q = spoke(g,1.084,j*pi/2.)
        arched_pane(q.child(z=.291),.74,1.543,'Walnut')
        arched_pane(q.child(z=2.196),.703,1.381,pane(rng,True))
        for side in (-1,1):
            column(q.child(side*.647,-.039,.269),3.479,.129,'Moulding',False)
            column(q.child(side*.914,-.031,.27),3.487,.106,'Carved stone',False)
        pediment(q.child(d=-.093,z=3.783),2.307,.549)
        oculus(q.child(d=-.151,z=3.961),.181,.119,'Gilt')
    # The successive open stages have progressively finer colonnades.
    for j,r,z,v in ((0,1.096,4.104,1.414),(1,.877,5.529,1.163),(2,.656,6.697,1.071)):
        p = g.child(z=z)
        profile(p,((-.06,r),(.081,1.086*r),(.151,r)),'Moulding',16,closed=True)
        profile(p,((v-.111,r),(v-.074,1.077*r),(v,1.051*r)),'Carved stone',16,closed=True)
        for i in range(8):
            q = spoke(p,r*.841,i*pi/4.+pi/8.,.09)
            column(q,v-.179,.084*r,'Moulding',False)
            q = spoke(p,r*.757,i*pi/4.,v*.497)
            arch(q,.367*r,.147,.23,.051,'Carved stone',n=7,deep=True)
            if not j and i%2:
                muse(q.child(d=-.461,z=-.411),.347,0,'Cornice')
        p.tube((.0,.0,.361),(.0,.0,.873),.19*r,'Burnished bronze',.147*r,n=10)
        p.light('Turm',(.0,-.371*r,.526),.411,.164,'ffbd77')
    copper_hood(g.child(z=7.714),.671,1.106,'Green copper',True)
    finial(g.child(z=8.814),.094,.577)


def schloss():
    f = city.child(16.967,12.171,high,name='Residenzschloss')
    rng = Random(1676)
    f.box(.0,.0,1.739,7.846,4.611,3.483,'Ochre wash')
    hip(f.child(z=3.464),8.044,4.816,1.571,'Russet tile')
    for j in range(11):
        x = (j-5)*.653
        p = f.child(x,-2.337)
        for k in range(4):
            panel(p,.0,.0,.456+k*.791,.266,.514,pane(rng))
        dormer(p.child(d=.397,z=3.791),.177,'Dark tile',pane(rng))
    tower = f.child(1.947,-.597)
    tower.box(.0,.0,2.651,1.674,1.693,5.34,'Fortress wall')
    for z in (4.641,5.227):
        tower.box(.0,.0,z,1.791,1.79,.131,'Cornice')
    p = tower.child(z=5.287)
    profile(p,((.0,.953),(.211,.914),(.217,.841),(1.336,.841),
               (1.403,.901),(1.526,.937)),'Pillnitz stone',8,pi/8.,closed=True)
    for i in range(8):
        g = spoke(p,.793,i*pi/4.,.417)
        if not i%2:
            clock(g.child(z=.397),.254,False)
        else:
            arched_pane(g,.274,.676,'Hollow','Carving','Walnut',False)
    profile(p,((1.501,.931),(1.637,.917),(1.784,.821),(2.134,.409),
               (2.266,.36),(2.356,.417)),'Sea patina',16,closed=True)
    for j in range(8):
        x,d,z = radial(.293,j*pi/4.)
        p.tube((x,d,2.339),(x,d,2.873),.036,'Old copper',n=6)
    copper_hood(p.child(z=2.842),.427,.946,'Sea patina',True)


def town_house(f,w,b,h,n,mat,roof,rng,detail=True):
    f.box(.0,.0,h*.5,w,b,h,mat)
    for z,tone,t in ((.107,'Buff',.211),(.771,'Moulding',.079),(h-.057,'Moulding',.127)):
        f.box(.0,.0,z,w+.079,b+.081,t,tone)
    stories = max(2,round((h-.781)*1.39))
    dx,dz = (w-.149)/n,(h-.943)/stories
    for j in range(stories+1):
        for i in range(n):
            x = (i-(n-1)*.5)*dx
            q = f.child(x,-.5*b-.011,.0)
            if not j:
                if detail:
                    arched_pane(q.child(z=.124),dx*.626,.519,
                                'Walnut' if i==0 else pane(rng,True),'Cornice','Walnut',False)
                else:
                    panel(q,.0,.0,.417,dx*.61,.539,pane(rng))
                continue
            z = .86+(j-.5)*dz
            q = q.child(z=z)
            panel(q,.0,.0,.0,dx*.596,.796*dz,'Carved stone')
            panel(q,.0,-.009,.0,dx*.467,.686*dz,pane(rng))
            panel(q,.0,-.021,.0,.019,.72*dz,'Moulding')
            panel(q,.0,-.023,.066,dx*.476,.017,'Moulding')
            if detail and j==1:
                q.box(.0,-.013,-.431*dz,dx*.716,.081,.041,'Cornice')
                if not i%2:
                    pediment(q.child(z=.419*dz,d=-.026),dx*.613,.097,
                             'Buff','Carved stone',False)
    for s in (-1,1):
        q = f.child(s*(w*.5+.016),.0,.0,s*90.)
        for i in range(3):
            for j in range(stories+1):
                z = .417 if not j else .86+(j-.5)*dz
                panel(q,(i-1)*b*.314,.0,z,.217,.47,pane(rng))
        if detail:
            pilaster(f.child((w*.5-.063)*s,-b*.5,.059),.114,h-.207,'Buff',False)
    rise = rng.uniform(.649,.941)
    top = f.child(z=h)
    mansard(top,w+.231,b+.167,rise,roof,'Rafter',False)
    for i in range(n-1):
        dormer(top.child((i-(n-2)*.5)*dx,-b*.511,.091),.137,roof,pane(rng))
    for side in ((-1,1) if w>2.73 else (1,)):
        top.box(.274*w*side,.173,rise*.563,.164,.177,rise*1.147,'Cafe brick')
        top.box(.274*w*side,.173,rise*1.139,.223,.231,.069,'Carving')


def old_town():
    rng = Random(1733)
    f = city.child(z=high,name='Neumarkt • Gassen')
    tints = ('Rose','Elbe blue','Golden ochre','Butter','White lime','Ochre wash',
             'Seafoam','Cream paint','Baroque rose','Limestone','Pale blue')
    tops = ('Dark tile','Russet tile','Maroon','Clay','Lead','Grey seams')
    for a,b,d,h,depth,count,fine in (
            (-38.41,-22.68,5.68,3.721,3.491,5,True),(6.751,12.99,7.399,2.773,2.573,3,True)):
        xs = [a]+[a+(b-a)*i/count+rng.uniform(-.269,.266) for i in range(1,count)]+[b]
        for j,(u,v) in enumerate(zip(xs,xs[1:])):
            w = v-u-.111
            z = h+rng.uniform(-.494,.311)
            p = f.child((u+v)*.5,d+rng.uniform(-.131,.163))
            mat = rng.choice(tints)
            roof = rng.choice(tops)
            town_house(p,w,depth,z,max(3,round(w/.533)),mat,roof,rng,fine)
    # Italienisches Dörfchen, the low pavilion between the river and the opera.
    town_house(f.child(33.7,5.1),7.4,1.8,1.35,11,'Butter','Lead',rng,False)
    for x,d,h,r in (
            (-35.21,3.113,2.817,.961),(-32.38,2.937,2.117,.771),
            (-30.061,2.131,2.733,1.169),(-26.317,2.831,1.641,.637),
            (-22.398,5.147,2.694,.917),(-21.027,3.103,2.411,.737),
            (-15.497,3.571,2.279,.819),(-14.779,3.633,1.981,.701),
            (-12.179,6.319,2.993,1.061),(-11.573,5.171,3.167,.944),
            (-11.579,7.881,3.496,1.014),(-10.711,10.131,3.314,.871),
            (-6.251,9.163,2.671,1.107),(-5.187,8.829,2.736,.843),
            (-2.979,8.377,2.426,.931),(.941,5.811,2.241,.813),
            (8.371,5.741,1.981,.634),(13.317,5.241,2.171,.697),
            (13.421,8.853,2.641,1.014),(17.171,3.216,1.896,.737),
            (20.787,4.377,2.379,.849),(27.431,4.275,2.179,.719),
            (28.977,4.577,2.441,.912),(30.02,2.917,3.053,1.177),
            (32.717,3.197,2.717,.966),(34.927,2.697,2.447,.793),
            (33.496,4.269,2.796,.837)):
        linden(f.child(x,d),h,r,rng)


# The road across the Elbe continues into a gentle bend on the Neustadt side.
bridge = city.child(23.116,2.386,.0,-105.7,name='Augustusbrücke')
spans = (4.499,5.753,6.453,6.863,6.761,6.873,5.617,5.373,4.487)
length = sum(spans)


def road(t,v=.0,z=.0):
    start,radius,end = length+4.311,16.077,radians(71.13)
    u = min(end,max(.0,(t-start)/radius))
    straight = max(.0,t-start-radius*end)
    x = min(t,start)+radius*sin(u)+straight*cos(u)
    d = radius*(1.-cos(u))+straight*sin(u)
    return x-v*sin(u),d+v*cos(u),z+high+.034


def course(x,d):
    """Nearest point and signed distance to the tramway on the near bank."""
    a = radians(-105.7)
    u = (x-23.116)*cos(a)+(d-2.386)*sin(a)
    v = -(x-23.116)*sin(a)+(d-2.386)*cos(a)
    start,radius,end = length+4.311,16.077,radians(71.13)
    if u<start and v<radius:
        return u,v
    a = max(.0,min(end,atan2(u-start,radius-v)))
    x0,v0 = start+radius*sin(a),radius*(1.-cos(a))
    t = start+radius*a+(u-x0)*cos(a)+(v-v0)*sin(a)
    return t,-(u-x0)*sin(a)+(v-v0)*cos(a)


def arch_span(g,width,rng):
    w = width-.621
    spring,top = .137,1.286
    n = 24
    def ring(i,d,v=.0):
        a = 2.*i/n-1.
        return (.5*w*a+v*.74*a,d,spring+(top-spring)*(1.-a*a)+v)
    for i in range(n):
        g.face([ring(i,-.997),ring(i+1,-.997),ring(i+1,.997),ring(i,.997)],'Shadow')
        for s in (-1,1):
            d = s*.991
            a,b = ring(i,d),ring(i+1,d)
            q = [a,b,(b[0],d,1.421),(a[0],d,1.421)]
            g.face(q if s<0 else q[::-1],'Fortress wall')
            tone = rng.choice(('Cornice','Pillnitz stone','Buff','Carving'))
            q = [ring(i,d*1.017),ring(i+1,d*1.017),
                 ring(i+1,d*1.017,.129),ring(i,d*1.017,.129)]
            g.face(q if s<0 else q[::-1],tone)
    g.box(.0,.0,1.431,width,2.163,.103,'Moulding')
    # Leave the ends open to the two circular lamp bays at each pier.
    run = width-2*.371
    for s in (-1,1):
        g.box(.0,1.003*s,1.521,run,.121,.073,'Old stone')
        g.box(.0,1.003*s,1.633,run,.129,.071,'Pillnitz stone')
        for j in range(ceil(run*5.737)):
            u = ((j+.5)/ceil(run*5.737)-.5)*run
            g.box(u,1.003*s,1.587,.094,.077,.087,'Fortress wall')
        if s<0:
            g.light('Brückenbogen',(.0,-1.627,.537),3.416,.493,'ffb86c',(.0,-.96,1.237))


def arch_pier(g,lit):
    g.box(.0,.0,.511,.661,1.987,1.884,'Quay wall')
    for s in (-1,1):
        p = g.child(d=.957*s)
        profile(p,((-.47,.431),(.217,.409),(.291,.387),(.329,.339),
                   (1.109,.33),(1.249,.357),(1.377,.434),(1.456,.454)),
                'Quay wall',12,closed=True)
        profile(p,((.267,.414),(.321,.396)),'Buff',12)
        profile(p,((1.411,.481),(1.481,.481)),'Moulding',12,closed=True)
        # Sweep the outer half of each roundel, facing out over the Elbe.
        arc = []
        for k in range(-4,5):
            x,d,_ = radial(.371,k*pi/8.)
            p.box(x,-s*d,1.554,.107,.131,.173,'Pillnitz stone')
            arc.append((x,-s*d,1.633))
        p.line(arc,.051,'Carved stone',n=5)
        lamp(p.child(d=.239*s,z=1.479),.838,False,lit and s<0)


def crossing():
    rng = Random(1910)
    f = bridge
    t = .0
    for j,w in enumerate(spans):
        p = f.child(t)
        arch_pier(p,j%2==0)
        arch_span(p.child(.5*w),w,rng)
        t += w
    arch_pier(f.child(t),False)
    f.box(length+2.21,.0,.417,5.003,2.074,2.084,'Fortress wall')
    # The surface, kerbs, rails and overhead wires all follow the same alignment.
    g = f.child(name='Road bed')
    for i in range(-3,172):
        a,b = .69*i,.69*(i+1)
        for u,v,z,tone in (
                (-1.021,-.637,.0,'Pavement'),(-.637,.637,.0,'Ash grey'),
                (.637,1.021,.0,'Pavement')):
            g.face([road(a,u,z),road(b,u,z),road(b,v,z),road(a,v,z)],tone)
        for s in (-1,1):
            u = .644*s
            g.face([road(a,u-.036,.019),road(b,u-.036,.019),
                    road(b,u+.036,.019),road(a,u+.036,.019)],'Moulding')
            for d in (.17*s,.376*s):
                g.face([road(a,d-.019,.013),road(b,d-.019,.013),
                        road(b,d+.019,.013),road(a,d+.019,.013)],'Lead')
                f.tube(road(a,d,.029),road(b,d,.029),.014,'Tin',n=4)
    for i in range(-1,25):
        t = max(-1.913,.617+4.044*i)
        f.tube(road(t,-.667),road(t,-.667,.991),.019,'Old copper',.016,n=6)
        f.tube(road(t,-.667,.903),road(t,.403,.903),.013,'Old copper',n=4)
        f.tube(road(t,-.667,.684),road(t,-.164,.906),.011,'Old copper',n=4)
        if i>=0:
            for d in (-.273,.273):
                f.tube(road(max(-1.913,t-4.044),d,.889),road(t,d,.889),.006,'Cast iron',n=4)
    for t,n in ((2.71,3),(6.144,2),(9.671,2),(13.461,3),(16.917,2),(24.451,2),
                (28.46,4),(31.337,2),(37.17,2),(46.826,3),(50.71,2),(54.671,1)):
        s = rng.choice((-1,1))
        for j in range(n):
            visitor(f.child(*road(t+.227*j,.836*s),turn=rng.uniform(-134.,-57.)),rng,.201+.115*max(.0,min(1.,(t-16.)/38.)))


def streetcar():
    """A small Dresden tram, with deep black window bands and yellow skirts."""
    rng = Random(1995)
    f = bridge.child(*road(41.63,-.273,.037),name='Straßenbahn')
    lengths = (1.291,.841,1.121,.841,1.291)
    u = -.5*(sum(lengths)+.116*4)
    for k,w in enumerate(lengths):
        body = f.child(u+w*.5)
        body.box(.0,.0,.273,w,.426,.373,'Canary')
        body.box(.0,.0,.311,w+.021,.439,.194,'Lapis')
        body.box(.0,.0,.424,w+.029,.447,.046,'Canary')
        body.box(.0,.0,.469,w-.024,.431,.066,'Zinc')
        body.box(.0,.0,.527,w*.69,.317,.071,'Grey seams')
        body.box(.0,.0,.117,w-.193,.349,.103,'Tar')
        for s in (-1,1):
            g = body.child(d=.226*s,turn=180. if s>0 else .0)
            n = max(3,round(w/.239))
            width = (w-.071)/n
            for j in range(n):
                x = (j-(n-1)*.5)*width
                tone = rng.choice(('Boat windows',panes[3],'Smoke glass',panes[5]))
                if (j+k)%4==1:
                    g.box(x,-.003,.249,width-.014,.033,.314,'Black paint')
                    panel(g,x,-.023,.294,width-.043,.193,tone)
                    g.box(x,-.023,.249,.021,.019,.311,'Black paint')
                else:
                    panel(g,x,-.011,.306,width-.031,.151,tone)
            for x in (-.346*w,.346*w):
                g.tube((x,.145,.075),(x,.055,.075),.069,'Cast iron',n=12)
        if k:
            body.box(-w*.5-.059,.0,.281,.13,.379,.337,'Cast iron')
            for j in range(3):
                body.box(-w*.5-.093+j*.039,.0,.28,.016,.414,.37,'Grey seams')
        if k in (0,4):
            s = 1 if k==4 else -1
            p = body.child(x=s*(w*.5+.047),turn=s*90.)
            p.box(.0,.0,.196,.431,.123,.174,'Canary')
            p.box(.0,-.014,.341,.416,.103,.197,'Enamel')
            p.box(.0,-.07,.389,.286,.023,.033,'Amber')
            for i in (-1,1):
                p.box(.129*i,-.079,.211,.086,.034,.041,
                      'Lamp glass' if s>0 else 'Signal red')
        u += w+.116
    for s in (-1,1):
        f.line([(-1.841,s*.089,.536),(-2.161,s*.079,.679),(-1.943,s*.081,.851)],
               .014,'Enamel',n=5)
    f.box(-1.943,.0,.847,.039,.387,.024,'Tar')


def ease(t):
    t = min(1.,max(.0,t))
    return t*t*(3.-2.*t)


def shore(x):
    """The water's edge. On the left the meadow reaches out into the river, for the open-air cinema."""
    return 9.5*ease((1.-x)/14.)-49.781+.031*x+1.117*sin(.144*x-.013)+.573*cos(.472*x-.873)


def bank_level(x,d):
    """A path by the water, then a slope flat enough to be seen from behind, and the causeway of the road."""
    t = shore(x)-d
    if t<.0:
        return .5*max(-1.1,t)-.02
    side = ease((abs(course(x,d)[1])-1.36)/2.6)
    # Level ground for the rows of the cinema, so that they stand clear of each other.
    flat = 6.*ease((-5.-x)/4.)
    s = min(1.,max(.0,(t-2.6-flat)/(10.6-.6*flat)))
    h = .44*ease(t/1.1)+.06*ease((t-1.1)/1.2)-.02+(high-.48)*.5*(s+ease(s))
    h += ease((t-3.-flat)/4.)*(.15*sin(.33*x+.417*d)+.07*cos(.63*x-.491*d))
    dam = .547*ease(t/1.1)-.02+(high-.527)*ease((t-1.713)/1.196)
    return dam+(h-dam)*side


class Figure:
    """A number in a material, so that the plan of the meadow reads like plain arithmetic."""
    def __init__(self,tree,socket):
        self.tree,self.socket = tree,socket

    def do(self,op,*rest,clamp=False):
        n = self.tree.nodes.new('ShaderNodeMath')
        n.operation,n.use_clamp = op,clamp
        for slot,v in zip(n.inputs,(self,*rest)):
            if isinstance(v,Figure):
                self.tree.links.new(v.socket,slot)
            else:
                slot.default_value = v
        return Figure(self.tree,n.outputs[0])

    def __add__(self,v): return self.do('ADD',v)
    def __sub__(self,v): return self.do('SUBTRACT',v)
    def __mul__(self,v): return self.do('MULTIPLY',v)
    __radd__,__rmul__ = __add__,__mul__
    def __rsub__(self,v): return self*-1.+v

    def below(self,edge,soft=.03):
        """1 below the edge, 0 above it, with a soft change of the given width."""
        return ((edge-self)*(1./soft)).do('ADD',.5,clamp=True)

    def above(self,edge,soft=.03):
        return 1.-self.below(edge,soft)

    def near(self,middle,half,soft=.05):
        return (self-middle).do('ABSOLUTE').below(half,soft)


class Plan:
    """Draws on the ground: x and d of the city frame, and the distance t from the water."""
    def __init__(self,ob,places):
        self.tree = ob.data.materials[0].node_tree
        ob.data.attributes.new('Plan','FLOAT_VECTOR','POINT').data.foreach_set('vector',[v for p in places for v in p])
        n = self.tree.nodes.new('ShaderNodeAttribute')
        n.attribute_name = 'Plan'
        self.place = n.outputs['Vector']
        split = self.tree.nodes.new('ShaderNodeSeparateXYZ')
        self.tree.links.new(self.place,split.inputs[0])
        self.axes = [Figure(self.tree,s) for s in split.outputs]
        self.shader = self.tree.nodes['Principled BSDF']
        self.tone = self.shader.inputs['Base Color'].links[0].from_socket

    def scaled(self,x,d):
        n = self.tree.nodes.new('ShaderNodeVectorMath')
        n.operation = 'MULTIPLY'
        self.tree.links.new(self.place,n.inputs[0])
        n.inputs[1].default_value = (x,d,.0)
        return n.outputs[0]

    def noise(self,x,d,detail=2.):
        n = self.tree.nodes.new('ShaderNodeTexNoise')
        self.tree.links.new(self.scaled(x,d),n.inputs['Vector'])
        n.inputs['Scale'].default_value,n.inputs['Detail'].default_value = 1.,detail
        return Figure(self.tree,n.outputs[0])

    def flowers(self,x,d):
        """The distance to the nearest of many scattered points, and random figures of that point."""
        n = self.tree.nodes.new('ShaderNodeTexVoronoi')
        self.tree.links.new(self.scaled(x,d),n.inputs['Vector'])
        n.inputs['Scale'].default_value = 1.
        split = self.tree.nodes.new('ShaderNodeSeparateColor')
        self.tree.links.new(n.outputs['Color'],split.inputs[0])
        return Figure(self.tree,n.outputs['Distance']),[Figure(self.tree,s) for s in split.outputs]

    def curve(self,figure,points):
        """A smooth course through the given points, as one figure of another."""
        (a,b),(low,top) = ((min(v),max(v)) for v in zip(*points))
        n = self.tree.nodes.new('ShaderNodeFloatCurve')
        line = n.mapping.curves[0].points
        for i,(u,v) in enumerate(sorted(points)):
            u,v = (u-a)/(b-a),(v-low)/(top-low)
            if i in (0,1):
                line[i].location = u,v
            else:
                line.new(u,v)
        n.mapping.update()
        self.tree.links.new(((figure-a)*(1./(b-a))).socket,n.inputs['Value'])
        return Figure(self.tree,n.outputs[0])*(top-low)+low

    def paint(self,tone,share):
        n = self.tree.nodes.new('ShaderNodeMixRGB')
        self.tree.links.new(share.socket,n.inputs[0])
        self.tree.links.new(self.tone,n.inputs[1])
        n.inputs[2].default_value = color(tone)
        self.tone = n.outputs[0]

    def finish(self):
        self.tree.links.new(self.tone,self.shader.inputs['Base Color'])


# The lay of the land on the Neustadt side, in the frame of the city.
stage_at,stage_turn = (-12.55,-44.75),radians(15.)
rider_at = 12.1,-74.3
garden = 1.15,5.75,-61.7,-55.2
balloon_at = 1.3,-80.3
descent = ((-52.,4.4),(-55.,2.4),(-58.5,.1),(-62.,-.9),(-66.,-2.3),(-71.,-5.4),(-76.,-8.6),(-81.,-9.9),(-88.,-10.6),(-100.,-9.6))
slant = ((-58.,24.5),(-62.,22.6),(-66.,19.3),(-70.,14.8),(-74.,10.9),(-78.,8.3),(-83.,7.3),(-89.,8.1),(-101.,10.4))


def cycleway(x):
    """Metres of lawn between the water and the riverside cycle path."""
    return 6.1+1.1*sin(.21*x+.6)+.5*sin(.47*x)


def unmown(x,d,t):
    """How far the grass at a place has been left to flower: above 0 it stands long. Works for numbers and in the material."""
    wave = lambda v: v.do('SINE') if isinstance(v,Figure) else sin(v)
    clear = lambda a,b,r,s: ((x-a)*(x-a)*(1./r**2)+(d-b)*(d-b)*(1./s**2))*.5-.5
    swell = wave(.55*x+.31*d+.7)*.4+wave(.38*x-.52*d+2.)*.36+wave(.17*x+.11*d)*.24+.05
    return smallest(swell,(t-14.5-1.7*wave(.31*x))*.3,clear(4.4,-79.6,4.9,2.6),clear(*rider_at,2.9,2.7),clear(-4.4,-65.6,2.6,2.),clear(-7.9,-81.6,2.2,1.4))


def smallest(first,*rest):
    for v in rest:
        first = first.do('MINIMUM',v) if isinstance(first,Figure) else min(first,v)
    return first


def meadow_ground():
    """One rolling surface, with everything that is mown, trodden or in flower painted on it."""
    surface('Elbwiesen','8fae52',.849,texture=('5d7a35',(2.4,3.6,6.),.05))
    rows = [-1.1,-.5,.0,.3,.6,.9,1.2,1.7,2.2,2.7]+[3.2+.62*i for i in range(16)]
    rows += [rows[-1]+1.09*(i+1) for i in range(76-len(rows))]
    places = []
    def turf(i,j):
        x,t = (i-62)*.8,rows[75-j]
        d = shore(x)-t
        places.append((x,d,t))
        return city.p(x,d,bank_level(x,d))
    p = Plan(grid_mesh('Road bed',124,75,turf,'Elbwiesen'),places)
    x,d,t = p.axes
    fine,broad = p.noise(3.3,3.3),p.noise(.21,.27,3.)
    rough = (fine-.5)*.3
    # Hay meadow where the ground is left alone, mown stripes where people lie on the grass.
    lawn = t+broad*7.-(x*.31).do('SINE')*1.7
    long = (unmown(x,d,t)+(fine-.5)*.5).above(.04,.22)
    patch = p.noise(.37,.55,2.)
    p.paint('abc166',patch.above(.53,.16)*.6)
    p.paint('6b8f3e',patch.below(.43,.14)*.55)
    p.paint('9db85a',((x*.8+d)*2.9).do('SINE').above(.0,.6)*broad.above(.5,.1)*.3)
    p.paint('bcae62',long*(fine*.7+.25))
    p.paint('637d31',long*p.noise(8.,2.6).below(.47,.1)*.6)
    for size,share,radius,tones in ((4.6,.42,.23,('fffaf0','ffd84d','fffaf0')),(3.1,.34,.21,('d8412f','7f6cc0','f6c83e')),(4.4,.2,.2,('fffaf0','ffe27a','fffaf0'))):
        away,(a,c,e) = p.flowers(size,size)
        where = long if share>.2 else lawn.above(9.,2.)*(1.-long)
        for k,tone in enumerate(tones):
            p.paint(tone,away.below(radius,.1)*where*c.above(1.-share,.01)*a.above(k/3.,.01)*a.below((k+1)/3.,.01))
    # Paths of sandy gravel with a trodden margin, the paler asphalt of the cycle path.
    abs_ = lambda v: v.do('ABSOLUTE')
    along = t-((x*.21+.6).do('SINE')*1.1+(x*.47).do('SINE')*.5+6.1)
    down = (x-p.curve(d,descent))*.86
    over = (x-p.curve(d,slant))*.72
    inland = t.above(5.,.3)
    for way,half,tone,limit in ((down,.33,'d6c4a0',inland),(over,.31,'d6c4a0',inland),(along,.36,'c9beae',None),(t-1.85,.62,'dccdb0',None)):
        way = abs_(way+rough*.25)
        share = lambda s: s*limit if limit else s
        p.paint('95894f',share(way.below(half+.12,.24)*.75))
        p.paint(tone,share(way.below(half,.05)))
        p.paint('b3a180',share(way.below(half,.05)*fine.below(.45,.14)*.4))
    # Gravel under the chestnuts, trodden grass in front of the stage, setts round the Golden Rider.
    x0,x1,d0,d1 = garden
    yard = (x+rough).above(x0,.12)*(x+rough).below(x1,.12)*(d+rough).above(d0,.12)*(d+rough).below(d1,.12)
    p.paint('d3bf97',yard)
    p.paint('ab9670',yard*fine.below(.47,.15)*.5)
    def ring(at):
        a,b = x-at[0],d-at[1]
        return (a*a+b*b).do('SQRT')
    house = ring((stage_at[0]+.9,stage_at[1]-3.1))+rough*3.
    p.paint('c2b078',house.below(3.1,1.4)*(.45+fine*.45))
    pit = ring(rider_at)
    p.paint('8f8757',pit.below(1.98,.3)*.7)
    p.paint('d9c8ab',pit.below(1.84,.05))
    p.paint('98886f',(pit*3.4).do('FRACT').below(.13,.07)*pit.below(1.84,.05)*.65)
    p.finish()


# --- Life on the meadows and on the river ---
# Near things are built in real metres and reduced to the scale of the place where they stand:
# .21 of the model's metres to the metre on the river, .26 at the lower edge of the picture.

idle = Random(1206)
coats = ('f6efe1','c93f30','2c6096','e6ae3a','3f8068','dd8f9c','5f6f92','eadcbd','b64f72','37476a','86acc2','df7139','fbf7ec','7a9a4a')
trousers = ('2a3648','473d3a','4d5d5b','5d4637','7083a0','cbb68f','d8ccb2')
skins = ('ecb089','e0a47a','c98c62','ecb089','8c5b43')
hairs = ('4b362b','2e2722','c9a27b','8a5a35','d8c39a','a69e96','4b362b')

surface('Rubber','25272c',.7)
surface('Steel','a9b0b2',.45,.5)
surface('Bright timber','c99a5f',.66,texture=('8d6135',(9.,1.6,3.),.004))
surface('Dark timber','6d4a31',.72,texture=('3e2a1e',(9.,1.6,3.),.005))
surface('Stage black','23262d',.62)
surface('Stage canvas','f8f4ea',.6,texture=('ddd6c6',(3.,3.,3.),.003),glow=.1)
surface('Cloth red','c23a2b',.63,texture=('94281e',(7.,7.,3.),.004),glow=.05)
surface('Cloth cream','fff4d8',.6,texture=('ead3a4',(7.,7.,3.),.004),glow=.09)
surface('Boat white','f7f2e7',.42,.08)
surface('Boat blue','2a5a92',.45,.1)
surface('Ferry yellow','f4bf2c',.43,.05)
surface('Raft grey','8b9298',.58)
surface('Raft orange','e8682a',.55)
surface('Bulb','ffd68a',.31,glow=5.4)
for name,tone in (('Wash white','eef5f3'),('Wash pale','b2d0d6'),('Wash thin','789fae')):
    surface(name,tone,.5)


def evening_glass(name,glass,light,rough=.24,**levels):
    """Panes and pictures that keep their own colour by day and light up from dusk."""
    shader = surface(name,light,rough,.1,glow=1.).node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = color(glass)
    for frame,phase in moments:
        key(shader.inputs['Emission Strength'],'default_value',levels[phase],frame)


evening_glass('Cabin pane','3b6072','ffb056',day=.01,evening=.12,dusk=1.1,night=1.05,dawn=.12)
evening_glass('Hatch pane','6f7f7c','ffb75e',day=.05,evening=.6,dusk=1.5,night=1.5,dawn=.4)
# A scene of the film: evening sky, the low sun, hills one behind the other and a sail.
film = (('Film sky','8fa9c4','5b86d8'),('Film glow','e6c3a6','ff9a4e'),('Film sun','f7ead2','fff0b4'),('Film hills','7d8ba6','6a4c96'),
        ('Film woods','4f5f78','2c2f63'),('Film lake','9fb4c6','e07a55'),('Film sail','f2ece0','ffe3ba'))
for name,glass,light in film:
    evening_glass(name,glass,light,.5,day=.04,evening=.62,dusk=1.15,night=1.2,dawn=.35)
# The balloon glows from its burner after dark.
silk = tuple('Ballon '+name for name in ('red','orange','yellow','cream','green','blue'))
for name,tone in zip(silk,('c93f30','e87a2c','f5c43b','fdf0cf','3d8a72','2c6096')):
    evening_glass(name,tone,tone,.6,day=.02,evening=.05,dusk=.26,night=.28,dawn=.05)
# Flat colours need few texels. The houses behind keep their share of the texture.
for name,share in (('Rubber',.3),('Steel',.4),('Bright timber',.6),('Dark timber',.6),('Stage black',.4),('Stage canvas',.5),
                   ('Cloth red',.6),('Cloth cream',.6),('Boat white',.6),('Boat blue',.5),('Ferry yellow',.5),('Raft grey',.4),
                   ('Raft orange',.5),('Cabin pane',.6),('Wash white',.3),('Wash pale',.3),('Wash thin',.3)):
    material(name)['bake_density'] = share


def scale_at(d):
    """What a metre measures at this distance. Near things are drawn larger than the lens would have them."""
    return .21+.055*ease((-34.-d)/46.)


class Plot(city_parts):
    """Axes of its own inside a shared batch: x ahead or right, d to the left or away, z up, at scale k."""
    def __init__(self,into,x=0.,d=0.,z=0.,turn=0.,k=1.):
        super().__init__()
        self.into,self.origin,self.k = into,(x,d,z),k
        self.c,self.s = k*cos(turn),k*sin(turn)

    def where(self,x,d,z=0.):
        u,v,w = self.origin
        p = u+self.c*x-self.s*d,v+self.s*x+self.c*d,w+self.k*z
        return self.into.where(*p) if isinstance(self.into,Plot) else p

    def add(self,vs,fs,m):
        u,v,w = self.origin
        self.into.add([(u+self.c*x-self.s*d,v+self.s*x+self.c*d,w+self.k*z) for x,d,z in vs],fs,m)

    def strip(self,rows,m,closed=False):
        n = len(rows[0])
        self.add([p for row in rows for p in row],
                 [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                  for j in range(len(rows)-1) for i in range(n if closed else n-1)],m)

    def pipe(self,path,r,m,n=3):
        for a,b in zip(path,path[1:]):
            self.tube(a,b,r,m,n=n)

    def sleeve(self,a,b,r,m,tip,n=4):
        """A limb without ends: they are hidden in the body, the hand or the ground."""
        p,q = Vector(a),Vector(b)
        axis = (q-p).normalized()
        side = axis.orthogonal().normalized()
        other = axis.cross(side)
        disc = [side*cos(i*2.*pi/n)+other*sin(i*2.*pi/n) for i in range(n)]
        self.strip([[p+u*r for u in disc],[q+u*tip for u in disc]],m,True)


def drawn(b,name):
    """Set a batch down in the axes of the city."""
    return b.draw(name,*origin,.0,radians(turn))


def on_grass(b,x,d,turn=0.,k=1.,lift=0.):
    return Plot(b,x,d,bank_level(x,d)+lift,turn,k*scale_at(d))


def afloat(b,x,d,turn=0.,k=1.):
    return Plot(b,x,d,0.,turn,k*scale_at(d))


def glow_at(name,q,p,watts,radius,tone='ffbf74',toward=None):
    city.light(name,q.where(*p),watts,radius,tone,toward and q.where(*toward))


def rounds(q,rows,m,n=4,lid=True):
    """An upright round body through rings of (x, d, z, radius along x, radius along d), from below."""
    disc = [(cos(2.*pi*i/n),sin(2.*pi*i/n)) for i in range(n)]
    q.strip([[(x+a*c,d+b*s,z) for c,s in disc] for x,d,z,a,b in rows],m,True)
    if lid:
        x,d,z,a,b = rows[-1]
        q.face([(x+a*c,d+b*s,z) for c,s in disc],m)


def spindle(q,rows,m,n=6):
    """A round body that lies along x, through rings of (x, d, z, half width, half height), from the tail."""
    disc = [(cos(2.*pi*i/n),sin(2.*pi*i/n)) for i in range(n)]
    q.strip([[(x,d+a*c,z+b*s) for c,s in disc] for x,d,z,a,b in rows],m,True)
    x,d,z,a,b = rows[-1]
    q.face([(x,d+a*c,z+b*s) for c,s in disc],m)


def folk(q,x,d,z,turn,pose='stand',h=1.75,coat=None,legs=None,hat=None,hands=None,r=idle):
    """Somebody who stands at height z, or sits on an edge or on the ground at that height, looking along turn."""
    f = Plot(q,x,d,z,turn,h*r.uniform(.93,1.06))
    coat,legs,skin = coat or r.choice(coats),legs or r.choice(trousers),r.choice(skins)
    w = 0. if pose=='stand' else -.42
    step = r.uniform(-.1,.1)
    for s in (-1,1):
        if pose=='stand':
            f.sleeve((s*step,s*.055,0),(0,s*.05,.48),.042,legs,.06)
        elif pose=='ride':
            f.sleeve((0,s*.055,.03),(.2,s*.06,-.12+.1*s),.052,legs,.04)
            f.sleeve((.2,s*.06,-.12+.1*s),(.06,s*.06,-.42+.1*s),.04,legs,.03)
        else:
            f.sleeve((0,s*.055,.045),(.25,s*.07,.05),.056,legs,.046)
            f.sleeve((.25,s*.07,.07),(.47,s*.09,.035) if pose=='ground' else (.28,s*.065,-.2),.043,legs,.03)
    rounds(f,[(0,0,w+.44,.08,.104),(0,0,w+.6,.068,.09),(.005,0,w+.77,.074,.126),(0,0,w+.835,.034,.05)],coat,lid=False)
    for i,s in enumerate((-1,1)):
        a,b,g = hands[i] if hands else (r.uniform(.03,.2),s*.145,.5)
        f.sleeve((0,s*.122,w+.79),(a,b,w+g),.035,coat if r.random()<.6 else skin,.025,3)
    rounds(f,[(.012,0,w+.81,.034,.036),(.02,0,w+.9,.06,.056),(.014,0,w+.96,.046,.043)],skin,lid=False)
    rounds(f,[(-.014,0,w+.88,.06,.06),(-.004,0,w+.955,.066,.063),(0,0,w+1.005,.03,.03)],hat or r.choice(hairs))
    return f


def guest(q,x,d,z,turn,h=1.75,r=idle,arms=False,coat=None):
    """The part of a seated person that shows above a table, a bench or a gunwale, or from behind."""
    f = Plot(q,x,d,z,turn,h*r.uniform(.93,1.06))
    coat = coat or r.choice(coats)
    rounds(f,[(0,0,0,.09,.105),(0,0,.32,.074,.128),(0,0,.41,.035,.05)],coat,lid=False)
    if arms:
        for s in (-1,1):
            f.tube((0,s*.122,.36),(r.uniform(-.05,.2),s*r.uniform(.12,.2),.07),.035,coat,.026,3)
    rounds(f,[(.015,0,.4,.047,.045),(.018,0,.52,.052,.048)],r.choice(skins),lid=False)
    rounds(f,[(-.012,0,.47,.06,.06),(0,0,.59,.034,.034)],r.choice(hairs))
    return f


def onlooker(q,x,d,z,turn,h,r):
    """Coat and hair of somebody in a full row, seen from behind."""
    f = Plot(q,x,d,z,turn,h*r.uniform(.93,1.06))
    rounds(f,[(0,0,0,.09,.115),(0,0,.33,.075,.125),(0,0,.42,.03,.045)],r.choice(coats),lid=False)
    rounds(f,[(0,0,.41,.05,.05),(0,0,.52,.062,.06),(0,0,.61,.03,.03)],r.choice(hairs))


def lying(q,x,d,z,turn,r=idle,h=1.75):
    """Somebody stretched out in the grass, head at +x."""
    f = Plot(q,x,d,z,turn,h)
    skin,coat,legs = r.choice(skins),r.choice(coats),r.choice(trousers)
    for s in (-1,1):
        f.sleeve((-.5,s*.07,.03),(-.04,s*.05,.055),.035,legs,.055)
        f.sleeve((.3,s*.12,.05),(.5,s*.17,.04),.03,skin,.024,3)
    spindle(f,[(-.1,0,.06,.09,.055),(.3,0,.065,.12,.06),(.4,0,.06,.05,.04)],coat,5)
    spindle(f,[(.41,0,.06,.045,.045),(.48,0,.07,.055,.058),(.55,0,.065,.03,.035)],r.choice(hairs),5)


def dog(q,x,d,z,turn,tone,k=.95):
    f = Plot(q,x,d,z,turn,k)
    spindle(f,[(-.36,0,.42,.05,.05),(-.3,0,.42,.11,.11),(.12,0,.42,.12,.14),(.3,0,.5,.07,.09),(.42,0,.68,.08,.09),(.66,0,.66,.035,.035)],tone,5)
    for a in (-.26,.2):
        for s in (-1,1):
            f.tube((a,s*.07,.38),(a+.02,s*.07,0),.034,tone,.026,3)
    f.tube((-.34,0,.46),(-.54,0,.7),.028,tone,.012,3)


def bicycle(q,x,d,z,turn,tone,rider=None,lean=.1,k=1.08):
    """A bicycle on its stand, or with somebody in the saddle."""
    f = Plot(q,x,d,z,turn,k)
    lean = 0. if rider else lean
    p = lambda a,b,s=0.: (a,s+lean*b,b)
    for c in (-.53,.53):
        for e in (-.025,.025):
            ring_ = [[p(c+a*cos(i*pi/4.),.345+a*sin(i*pi/4.),e) for i in range(8)] for a in (.27,.36)]
            f.strip(ring_[::1 if e>0 else -1],'Rubber',True)
    for a,b,r in (((-.53,.345),(-.06,.3),.024),((-.06,.3),(-.2,.88),.028),((-.06,.3),(.36,.78),.03),
                  ((-.12,.55),(.34,.86),.026),((-.53,.345),(-.15,.7),.022),((.53,.345),(.32,1.05),.028)):
        f.tube(p(*a),p(*b),r,tone,n=3)
    f.tube(p(.27,1.08,-.27),p(.27,1.08,.27),.024,'Rubber',n=3)
    f.block(*p(-.22,.93),.28,.17,.08,'Rubber')
    if rider:
        folk(f,-.2,0,.97,0,'ride',1.7,rider,hands=((.27,-.13,.49),(.27,.13,.49)))


def shade_of(q,x,d,z,r,h,tones,n=8):
    """A parasol."""
    q.vertical(x,d,z,z+h,.05,'Dark timber',n=4)
    for i in range(n):
        a,c = i*2.*pi/n+.2,(i+1)*2.*pi/n+.2
        e,f = ((x+r*cos(t),d+r*sin(t)) for t in (a,c))
        m = tones[i%len(tones)]
        q.face([(*e,z+.8*h),(*f,z+.8*h),(x,d,z+1.03*h)],m)
        q.face([(*e,z+.71*h),(*f,z+.71*h),(*f,z+.8*h),(*e,z+.8*h)],m)


def spark(q,x,d,z,r,m='Bulb'):
    """A small light, hanging from z."""
    q.add([(x,d,z),(x,d,z-2.*r),*((x+.9*r*cos(t*pi/2.),d+.9*r*sin(t*pi/2.),z-r) for t in range(4))],
          [(0,2+t,2+(t+1)%4) for t in range(4)]+[(1,2+(t+1)%4,2+t) for t in range(4)],m)


def garland(q,a,b,sag,n,r=.12):
    """Bulbs on a wire between two points."""
    a,b = Vector(a),Vector(b)
    at = lambda t: a.lerp(b,t)-Vector((0.,0.,4.*sag*t*(1.-t)))
    q.pipe([at(i/6.) for i in range(7)],.022,'Rubber')
    for i in range(n):
        spark(q,*at((i+.5)/n),r)


def bloom(q,x,d,z,r,m):
    """One round flower head or a clipped tuft."""
    q.add([(x,d,z+.8*r),(x,d,z-.8*r),*((x+r*cos(i*pi/2.+9.*z),d+r*sin(i*pi/2.+9.*z),z) for i in range(4))],
          [(0,2+i,2+(i+1)%4) for i in range(4)]+[(1,2+(i+1)%4,2+i) for i in range(4)],m)


def park_seat(q,x,d,z,turn,long=2.):
    """A bench whose sitters look along turn."""
    f = Plot(q,x,d,z,turn-pi/2.)
    for i in range(3):
        f.block(0,-.18+.18*i,.45,long,.14,.06,'Bright timber')
    for i in range(2):
        f.block(0,-.34-.04*i,.66+.2*i,long,.05,.14,'Bright timber')
    for s in (-1,1):
        f.block(s*long*.38,-.05,.2,.08,.5,.42,'Stage black')


def cloth(name,q,p,long,high,turn,paint,n=6):
    """A flag with its hoist at p, blown out along turn. paint gives the colour of a square."""
    b = city_parts()
    f = Plot(b,*q.where(*p),turn,q.k)
    def at(i,j):
        t = i/n
        return long*t,.075*long*t*sin(6.6*t+.8*j/n),-high*j/n-.12*long*t*t
    for i in range(n):
        for j in range(n):
            f.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],paint(i,j))
    drawn(b,name)['breeze'] = 1.


def german(i,j): return ('25272c','c3322b','f0b52f')[j//2]
def saxon(i,j): return 'f8f3e8' if j<3 else '2f7a48'
def dresden_colours(i,j): return '2a2a2c' if j<3 else 'f0b52f'


def hull(q,plan,lines,floor,deck,rake=lambda u,w: 0.):
    """Bow at +x. plan lists (x, half beam), lines run up from the keel as (share of the beam, height, strake above)."""
    lines = [(k,z if callable(z) else (lambda u,z=z: z),m) for k,z,m in lines]
    rows = [[[(u+rake(u,z(u)),s*k*b,z(u)) for u,b in plan] for s in (-1,1)] for k,z,_ in lines]
    for a,b,(_,_,m) in zip(rows,rows[1:],lines):
        q.strip([a[0],b[0]],m)
        q.strip([b[1],a[1]],m)
        for i in (0,-1):
            q.face([a[0][i],b[0][i],b[1][i],a[1][i]][::-1 if i else 1],m)
    k = lines[-1][0]
    q.strip([[(u+rake(u,floor),s*k*b,floor) for u,b in plan] for s in (-1,1)],deck)


def outline(L,B,full=.16,fine=2.3,stern=.3,round_=.1):
    """Half the beam at t, from -.5 at the stern to .5 at the bow."""
    def half(t):
        if t>full:
            return B/2.*max(.03,1.-((t-full)/(.5-full))**fine)**.78
        return B/2.*(1.-stern*(max(0.,round_-.5-t)/round_)**2)
    return half


def wash(name,x,d,turn,L,B,n=50,k=1.,bow=1.,trail=1.,wheels=False,wide=1.):
    """White water at the stem, two waves that open out and a churned trail, in slivers that thin out astern."""
    b,r = city_parts(),Random(round(100*L+n))
    q = Plot(b,x,d,0.,turn)
    laid = []
    def sliver(u,v,t,l,w,a):
        # Slivers that cross lie at heights of their own.
        taken = {h for p,s,e,h in laid if (p-u)**2+(s-v)**2<(l+e)**2}
        level = next(h for h in range(99) if h not in taken)
        laid.append((u,v,l,level))
        w *= wide
        c,s,z = cos(a),sin(a),.034+.0044*level
        q.face([(u-l*c,v-l*s,z),(u+w*s,v-w*c,z),(u+l*c,v+l*s,z),(u-w*s,v+w*c,z)],
               ('Wash white','Wash pale','Wash thin')[min(2,max(0,int(3.*t)))])
    for s in (-1,1):
        for i in range(n):
            t = (i+.8*r.random())/n
            e = (1.-.45*t)*r.uniform(.7,1.3)*k
            sliver((.47-(.95+.6*trail)*t)*L,s*B*(.24+1.35*t**.85)*bow+r.uniform(-.14,.14)*t*B,1.1*t,.42*e,(.034+.02*t)*e,
                   pi-s*atan2(1.35*B*bow,1.6*L))
        if wheels:
            for i in range(n//2):
                t = r.random()
                e = (1.-.4*t)*r.uniform(.6,1.2)*k
                sliver((-.03-.5*t)*L,s*B*(.62+.16*t+r.uniform(-.13,.13)),.9*t,.4*e,.06*e,r.uniform(-.12,.12))
    for i in range(round(1.6*n)):
        t = r.random()**1.5
        e = (1.-.35*t)*r.uniform(.6,1.25)*k
        sliver(-.49*L-.9*trail*L*t,B*r.uniform(-.34,.34)*(1.+.5*t),t*r.uniform(.6,1.25),.38*e,.05*e,r.uniform(-.1,.1))
    foam = drawn(b,name)
    foam.visible_shadow = foam.visible_glossy = False


def elbe_ferry(q,r):
    """The small passenger ferry from bank to bank: yellow and white, glazed all round, with an open deck aft."""
    L,B = 15.5,5.
    half = outline(L,B,.18,2.4,.35,.14)
    top = lambda u: 1.05+.35*max(0.,2.*u/L)**2
    plan = [(t*L,half(t)) for t in (-.5,-.46,-.3,0.,.18,.3,.4,.46,.5)]
    hull(q,plan,[(.75,-.5,'Hull red'),(.94,.18,'Black paint'),(.975,.42,'Ferry yellow'),(.99,lambda u: top(u)-.16,'Boat white'),
                 (1.,top,'Boat white'),(.94,top,'Boat white'),(.93,.7,'')],.7,'Deck',lambda u,w: 1.6*w*max(0.,2.*u/L-.5)**2)
    q.block(.9,0,1.75,7.4,3.7,2.1,'Boat white')
    for s in (-1,1):
        for i in range(7):
            u = -2.3+1.03*i
            pts = [(u-.42,s*1.875,1.35),(u+.42,s*1.875,1.35),(u+.42,s*1.875,2.5),(u-.42,s*1.875,2.5)]
            q.face(pts if s<0 else pts[::-1],'Cabin pane')
        for i in range(3):
            v = -1.15+1.15*i
            pts = [(.9+s*3.725,v-.46,1.35),(.9+s*3.725,v+.46,1.35),(.9+s*3.725,v+.46,2.5),(.9+s*3.725,v-.46,2.5)]
            q.face(pts if s>0 else pts[::-1],'Cabin pane')
        q.block(-5.2,s*1.5,1.12,3.2,.5,.1,'Bright timber')
        for u in (-6.2,-5.4,-4.6):
            if r.random()<.8:
                guest(q,u,s*1.5,1.17,-s*pi/2.,1.7,r)
        for u in (-6.7,-3.5):
            q.vertical(u,s*1.95,.7,2.9,.05,'Boat white',n=4)
    q.block(-.9,0,2.92,12.6,4.5,.18,'Ferry yellow')
    q.block(-.9,0,3.03,12.,4.,.06,'Boat white')
    q.block(3.,0,3.5,1.5,1.9,.9,'Boat white')
    for s in (-1,1):
        q.face([(3.+s*.765,-.8,3.2),(3.+s*.765,.8,3.2),(3.+s*.765,.8,3.8),(3.+s*.765,-.8,3.8)][::s],'Cabin pane')
        q.face([(2.4,s*.965,3.2),(3.6,s*.965,3.2),(3.6,s*.965,3.8),(2.4,s*.965,3.8)][::-s],'Cabin pane')
    q.block(3.,0,4.02,1.8,2.2,.12,'Ferry yellow')
    q.vertical(2.2,0,3.06,5.6,.06,'Boat white',n=4)
    q.vertical(2.2,0,5.6,5.85,.13,'Bulb',n=5)
    for u,v,a in ((5.4,.8,.2),(5.6,-.9,-.3),(-7.,.2,pi),(-3.9,-.2,.4)):
        folk(q,u,v,.7,a,r=r)
    q.vertical(-7.6,0,1.,3.3,.05,'Boat white',n=4)
    return -7.6,0,3.3


def motor_yacht(q,r):
    """A white cabin cruiser on its way to the marina."""
    L,B = 11.5,3.7
    half = outline(L,B,.02,2.2,.12,.3)
    top = lambda u: .95+.55*max(0.,2.*u/L)**2
    hull(q,[(t*L,half(t)) for t in (-.5,-.3,0.,.14,.27,.36,.43,.47,.5)],
         [(.7,-.45,'Hull red'),(.9,.14,'Boat blue'),(.93,.3,'Boat white'),(1.,top,'Boat white'),(.94,top,'Boat white'),(.93,.6,'')],
         .6,'Deck',lambda u,w: .5*w*max(0.,2.*u/L-.2)**2)
    def box_(z0,z1,w0,w1,a0,a1,b0,b1,m):
        low = [(a0,-w0,z0),(b0,-w0,z0),(b0,w0,z0),(a0,w0,z0)]
        high_ = [(a1,-w1,z1),(b1,-w1,z1),(b1,w1,z1),(a1,w1,z1)]
        q.strip([low,high_],m,True)
        q.face(high_,m)
    box_(.7,1.55,1.45,1.35,-1.9,-1.8,3.5,2.9,'Boat white')
    box_(1.55,2.35,1.33,1.15,-1.8,-1.7,2.8,1.1,'Cabin pane')
    q.block(-.4,0,2.41,4.5,2.7,.12,'Boat white')
    q.vertical(-1.3,0,2.46,3.8,.05,'Boat white',n=4)
    q.vertical(-1.3,0,3.8,3.98,.09,'Bulb',n=5)
    q.block(3.7,.2,1.33,1.3,1.5,.1,'Cloth cream')
    lying(q,3.7,.25,1.4,0.,r)
    for u,v,a in ((-3.2,.6,.1),(-3.6,-.7,.4),(-4.6,.2,.2)):
        guest(q,u,v,.95,a,r=r)
    q.vertical(-5.6,0,.9,2.6,.04,'Boat white',n=4)
    return -5.6,0,2.6


def raft(q,r):
    """A rubber raft, drifting: a party of nine with a parasol, a crate of beer and two paddles at work."""
    L,B = 5.6,2.5
    path = [(L*.5*cos(a)*(1. if abs(cos(a))<.8 else 1.04),(B*.5)*(1. if sin(a)>0 else -1.)*abs(sin(a))**.55)
            for a in (2.*pi*i/22 for i in range(22))]
    for ring_,z,m in ((.27,.16,'Raft grey'),(.24,.5,'Raft orange')):
        rows = []
        for j in range(6):
            t = 2.*pi*j/6
            rows.append([(u*(1.+ring_*cos(t)/2.6),v*(1.+ring_*cos(t)/1.25),z+ring_*sin(t)) for u,v in path])
        for a,b in zip(rows,rows[1:]+rows[:1]):
            q.strip([a,b],m,True)
    q.face([(u*.9,v*.82,.2) for u,v in path],'Raft grey')
    for u in (-1.2,.1,1.35):
        q.tube((u,-.9,.42),(u,.9,.42),.2,'Raft grey',n=6)
    for i,(u,v,a) in enumerate(((-2.1,.75,-1.2),(-2.1,-.75,1.),(-1.15,1.02,-pi/2.),(-1.1,-1.02,pi/2.),(.1,1.04,-1.8),(.2,-1.04,1.4),(1.3,1.,-2.2),(1.4,-.98,2.),(2.35,.1,pi))):
        guest(q,u,v,.72,a,r=r,arms=True)
    for v in (-1.,1.):
        q.tube((.3,v*1.05,1.35),(.9,v*2.2,.12),.03,'Bright timber',n=3)
        q.block(.93,v*2.25,.05,.2,.34,.04,'Ferry yellow')
    q.block(-.55,.05,.42,.42,.32,.34,'Boat blue')
    q.block(-.55,.05,.62,.36,.26,.08,'e6ae3a')
    shade_of(q,.65,0.,.3,1.25,2.3,('Cloth red','Cloth cream'))
    for i in range(7):
        t = i/6
        q.face([(-2.6+4.9*t,-1.24,1.02),(-2.35+4.9*t,-1.24,1.02),(-2.47+4.9*t,-1.27,.76)],('c93f30','e6ae3a','2c6096','fbf7ec')[i%4])
    q.tube((-2.7,-1.2,1.04),(2.7,-1.2,1.04),.015,'Rubber',n=3)


def canoe(q,tone,crew=2,r=idle):
    """An open canoe on tour, with the bags amidships."""
    L,B = 5.1,.98
    plan = [(t*L,B/2.*max(.04,1.-abs(2.*t)**2.4)**.85) for t in (-.5,-.46,-.37,-.24,-.08,.08,.24,.37,.46,.5)]
    rim = lambda u: .36+.3*abs(2.*u/L)**4
    hull(q,plan,[(.55,-.14,tone),(.92,.06,tone),(1.,rim,'Bright timber'),(1.03,lambda u: rim(u)+.05,'Bright timber'),
                 (.86,lambda u: rim(u)+.05,'Bright timber'),(.8,.08,'')],.08,'Bright timber')
    seats = (-1.55,1.45) if crew==2 else (-1.6,.1,1.5)
    for i,u in enumerate(seats):
        q.block(u,0,.3,.22,.74,.05,'Dark timber')
        guest(q,u,0,.33,0.,r=r,arms=False)
        e = (-1)**i
        q.tube((u+.2,-e*.05,1.18),(u+.55,e*.92,-.05),.025,'Bright timber',n=3)
        q.block(u+.56,e*.95,0.,.2,.1,.4,'Bright timber')
        for s in (-1,1):
            q.tube((u+.02,s*.2,.92),(u+.26,e*(.12+.2*(s==e)),.95-.22*(s==e)),.05,skins[0],.04,3)
    q.block(-.2 if crew==2 else -.75,0,.3,.8 if crew==2 else .5,.6,.42,'2f6a55')
    q.block(.45 if crew==2 else .75,.05,.27,.4,.5,.34,'c93f30')


def rowing_boat(q,tone,load=False):
    L,B = 4.3,1.5
    half = outline(L,B,.0,2.2,.4,.45)
    top = lambda u: .42+.2*max(0.,2.*u/L)**2
    hull(q,[(t*L,half(t)) for t in (-.5,-.3,0.,.2,.35,.45,.5)],
         [(.6,-.16,tone),(.88,.08,tone),(1.,top,'Bright timber'),(1.02,lambda u: top(u)+.06,'Bright timber'),
          (.88,lambda u: top(u)+.06,'Bright timber'),(.8,.12,'')],.12,'Deck')
    for t in (-.3,.05,.3):
        q.block(t*L,0,.34,.25,B*(.8 if t<.2 else .6),.06,'Bright timber')
    if load:
        q.block(-.9,.1,.4,.5,.4,.3,'2f6a55')


def swan(q,x,d,turn,k=1.9):
    f = Plot(q,x,d,0.,turn,k)
    spindle(f,[(-.42,0,.24,.02,.02),(-.33,0,.17,.1,.07),(-.12,0,.12,.17,.14),(.1,0,.1,.155,.125),(.26,0,.12,.07,.08)],'fbf8f0',7)
    f.pipe([(.2,0,.14),(.31,0,.25),(.29,0,.41),(.275,0,.55),(.32,0,.63),(.39,0,.62)],.04,'fbf8f0',5)
    f.tube((.38,0,.625),(.51,0,.58),.034,'dc6c39',.008,5)


def duck(q,x,d,turn,drake,k=1.5):
    f = Plot(q,x,d,0.,turn,k)
    spindle(f,[(-.3,0,.12,.015,.015),(-.18,0,.07,.09,.07),(.03,0,.06,.105,.085),(.19,0,.075,.045,.055)],'b5a996' if drake else '6d5a45',6)
    f.tube((.14,0,.08),(.18,0,.23),.04,'2c6149' if drake else '5a4936',.05,5)
    f.tube((.18,0,.225),(.31,0,.2),.032,'e4ab3a',.018,4)


def gull(q,x,d,z,turn,k=1.25):
    """A gull on stretched wings."""
    f = Plot(q,x,d,z,turn,k)
    spindle(f,[(-.3,0,.02,.02,.02),(-.1,0,0,.08,.07),(.14,0,.02,.07,.07),(.26,0,.04,.04,.04)],'fbf8f0',5)
    f.tube((.26,0,.04),(.36,0,.02),.02,'e4ab3a',.006,3)
    for s in (-1,1):
        for (u0,v0,w0),(u1,v1,w1),b0,b1,m in (((.1,.05,.04),(.14,.36,.16),.2,.18,'fbf8f0'),((.14,.36,.16),(-.1,.78,.1),.18,.04,'aab2ba')):
            f.face([(u0,s*v0,w0),(u0-b0,s*v0,w0),(u1-b1,s*v1,w1),(u1,s*v1,w1)][::s],m)


def heron(q,x,d,z,turn,k=1.15):
    """A grey heron, standing still in the shallows."""
    f = Plot(q,x,d,z,turn,k)
    for s in (-1,1):
        f.tube((0,s*.05,.5),(.02,s*.06,-.1),.016,'6b6252',n=3)
    spindle(f,[(-.34,0,.52,.02,.02),(-.12,0,.58,.1,.09),(.1,0,.64,.1,.11),(.2,0,.7,.05,.06)],'8f9ba6',6)
    f.pipe([(.18,0,.7),(.24,0,.86),(.16,0,1.),(.22,0,1.12)],.035,'dfe2e2',4)
    f.tube((.2,0,1.12),(.52,0,1.08),.03,'d9a441',.008,4)


def river_buoy(q,tone='c23a2b'):
    """A fairway buoy that leans in the current."""
    lean = lambda z: .34*z
    for z0,z1,r0,r1 in ((-.5,.55,.8,.8),(.55,.75,.8,.25),(.75,2.2,.22,.18),(2.2,2.9,.5,.5),(2.9,3.05,.5,.1)):
        q.tube((lean(z0),0,z0),(lean(z1),0,z1),r0,tone,r1,9)
    q.tube((lean(1.1),0,1.1),(lean(1.6),0,1.6),.26,'fbf7ec',.25,9)


def heading(x,line):
    """The direction of a line d = line(x) towards larger x."""
    return atan2(line(x+.05)-line(x-.05),.1)


def bikeway(x):
    return shore(x)-cycleway(x)


def level_in(q,x,d):
    """Height of the ground under a point of a frame, in the frame's own metres."""
    u,v,_ = q.where(x,d)
    return (bank_level(u,v)-q.where(0,0,0)[2])/q.k


def street(t,v=.0):
    """A place on the roadway in the frame of the city, and the direction towards Neustadt."""
    a = radians(-105.7)
    (x,d,_),(u,w,_) = road(t,v),road(t+.05,v)
    return (23.116+x*cos(a)-d*sin(a),2.386+x*sin(a)+d*cos(a),atan2(w-d,u-x)+a)


def open_air_cinema():
    """The summer nights on the bank: screen and stage under a steel arch, rows of benches up the meadow."""
    b = city_parts()
    q = on_grass(b,*stage_at,stage_turn,.86)
    r = Random(1991)
    z0 = min(level_in(q,x,d) for x in (-15,0,15) for d in (-3,7))
    q.block(0,2.,.45+.5*z0,27.,9.4,1.9-z0,'Stage black')
    q.block(0,2.,1.46,27.4,9.8,.12,'Dark timber')
    n = 18
    arc = lambda i,k,d: (16.*k*cos(pi*i/n),d,-.4+15.6*k*sin(pi*i/n))
    rear = [arc(i,.985,6.6) for i in range(n+1)]
    q.face(rear,'Stage black')
    for i in range(n):
        q.face([arc(i,1.,7.2),arc(i+1,1.,7.2),arc(i+1,1.,-3.2),arc(i,1.,-3.2)],'Stage canvas')
        q.face([arc(i,.988,-3.),arc(i+1,.988,-3.),arc(i+1,.988,6.8),arc(i,.988,6.8)],'Raft grey')
        for k in (1.012,.93):
            q.tube(arc(i,k,-3.5),arc(i+1,k,-3.5),.15,'Steel',n=4)
        q.tube(arc(i,1.012 if i%2 else .93,-3.5),arc(i+1,.93 if i%2 else 1.012,-3.5),.1,'Steel',n=3)
    # The picture: sky, afterglow, the low sun, two ranges of hills, a lake with a sail.
    w,h,low = 9.6,8.4,2.7
    q.block(0,.3,low+.5*h,2.*w+.7,.3,h+.7,'Stage black')
    def picture(pts,m,layer):
        q.face([(x*w,.1-.045*layer,low+h*z) for x,z in pts],m)
    picture([(-1,0),(1,0),(1,1),(-1,1)],'Film sky',0)
    picture([(-1,.3),(1,.3),(1,.66),(.3,.74),(-.4,.7),(-1,.6)],'Film glow',1)
    picture([(.36+.105*cos(a),.66+.12*sin(a)) for a in (2.*pi*i/14 for i in range(14))],'Film sun',2)
    picture([(-1,.3),(1,.3),(1,.52),(.72,.62),(.45,.5),(.1,.55),(-.25,.44),(-.6,.6),(-1,.5)],'Film hills',3)
    picture([(-1,.26),(1,.26),(1,.4),(.55,.36),(.2,.41),(-.3,.34),(-.7,.42),(-1,.38)],'Film woods',4)
    picture([(-1,0),(1,0),(1,.29),(-1,.29)],'Film lake',5)
    picture([(-.55,.14),(-.2,.14),(-.26,.09),(-.49,.09)],'Film woods',6)
    picture([(-.4,.16),(-.12,.16),(-.4,.66)],'Film sail',6)
    picture([(-.43,.16),(-.43,.6),(-.56,.16)],'Film sail',6)
    for s in (-1,1):
        for i in range(6):
            q.block(s*(11.7+.1*i*(i>3)),-2.6-.12*i*(i>3),10.4-.72*i,1.5,.8,.62,'Stage black')
        q.block(s*12.,-2.6,2.5,2.2,1.2,2.1,'Stage black')
        for i in range(4):
            spark(q,s*(4.+3.*i),-3.5,arc(0,.93,0)[2]+15.6*.93*sqrt(1.-((4.+3.*i)/14.88)**2)-.05,.2)
    q.block(0,-1.9,1.75,3.4,1.2,.5,'Stage black')
    drawn(b,'Filmnächte • Bühne')
    glow_at('Leinwand',q,(0,-2.5,6.),4.6,.5,'ffc894',(0,-14.,1.5))

    b = city_parts()
    q = on_grass(b,*stage_at,stage_turn,.86)
    rows = 10
    for j in range(rows):
        R = 26.+1.75*j
        for part in (-1,0,1):
            for k in (-1,0,1):
                a = (part*.98+k*.31)*8.6/R
                x,d = R*sin(a),13.2-R*cos(a)
                z = level_in(q,x,d)
                f = Plot(q,x,d,z,a)
                f.block(0,0,.4,2.56,.42,.1,'Bright timber')
                f.block(0,0,.17,.14,.3,.36,'Stage black')
                for i in range(4):
                    if r.random()<(.86 if j<7 else .66)-.12*abs(part):
                        onlooker(f,-.95+.63*i,.0,.46,pi/2.+r.uniform(-.25,.25),1.75 if r.random()<.88 else 1.3,r)
    for x,d,a in ((-4.35,-17.5,pi/2.),(4.45,-22.,-pi/2.),(4.3,-26.4,pi/2.),(-4.3,-31.3,pi/2.),(-4.9,-31.7,1.2)):
        folk(q,x,d,level_in(q,x,d),a+r.uniform(-.2,.2),r=r)
    # White peaked tents with drinks and popcorn, bulbs from mast to mast round the rows.
    for x,d,a in ((-15.2,-24.5,.5),(-13.3,-30.3,.35),(14.6,-27.2,-.45)):
        f = Plot(q,x,d,level_in(q,x,d),a)
        for u in (-1.9,1.9):
            for v in (-1.9,1.9):
                f.vertical(u,v,-.6,2.5,.07,'Boat white',n=4)
        f.strip([[(e*u,e*v,z) for u,v in ((-2.1,-2.1),(2.1,-2.1),(2.1,2.1),(-2.1,2.1))] for e,z in ((1.,2.3),(1.,2.65),(.5,3.4),(.16,4.4),(.02,5.2))],'Stage canvas',True)
        f.block(0,-1.7,.55,3.6,.5,1.1,('Cloth red','Boat blue','Ferry yellow')[int(abs(x))%3])
        f.block(0,-1.7,1.14,3.8,.66,.07,'Boat white')
        f.block(0,1.7,1.2,3.6,.06,2.,'Stage black')
        for u in (-1.2,-.4,.4,1.2):
            spark(f,u,-1.75,2.4,.13)
        folk(f,-.5,-.9,0,-pi/2.,r=r)
        folk(f,.6,-2.7,0,pi/2.,r=r)
        folk(f,.1,-3.1,0,pi/2.+.3,r=r)
    masts = []
    for x,d in ((-15.6,-6.5),(-14.2,-17.),(-11.,-34.),(0.,-35.6),(11.4,-34.),(14.8,-19.),(16.2,-7.)):
        z = level_in(q,x,d)
        q.vertical(x,d,z-.4,z+5.2,.08,'Dark timber',.06,5)
        masts.append((x,d,z+5.1))
    for a,c in zip(masts,masts[1:]):
        garland(q,a,c,.75,12,.13)
    drawn(b,'Filmnächte • Reihen am Ufer')
    glow_at('Lichterkette',q,(6.,-33.,6.5),2.4,.4,'ffc47e')
    for i,(x,d,paint) in enumerate(((-18.4,-5.,dresden_colours),(-17.6,-10.5,saxon),(18.6,-6.,dresden_colours),(17.9,-12.5,saxon))):
        b = city_parts()
        f = on_grass(b,*q.where(x,d)[:2],0.)
        f.vertical(0,0,-.3,8.,.07,'Boat white',.05,5)
        drawn(b,'Filmnächte • Fahnenmast')
        cloth('Filmnächte • Fahne',f,(0,0,7.9),2.9,1.5,-.35+.08*i,paint)


def beer_garden():
    """Long tables under chestnuts and bulbs, at the head of the bridge."""
    x0,x1,d0,d1 = garden
    b = city_parts()
    r = Random(1516)
    k = scale_at(.5*(d0+d1))
    n = 0
    for i in range(5):
        for j in range(3):
            if i==4 and j<2:
                continue
            x = x0+.85+1.45*j+.16*(i%2)
            d = d0+.72+1.2*i+r.uniform(-.06,.06)
            q = on_grass(b,x,d,r.uniform(-.08,.08))
            q.block(0,0,.76,2.3,.62,.07,'Bright timber')
            for v in (-.72,.72):
                q.block(0,v,.45,2.3,.3,.06,'Bright timber')
                q.block(0,v,.2,1.7,.06,.4,'Dark timber')
                for u in (-.85,-.28,.28,.85):
                    if r.random()<.68:
                        guest(q,u,v,.48,(-pi/2. if v>0 else pi/2.)+r.uniform(-.4,.4),r=r)
            q.block(0,0,.37,1.7,.08,.72,'Dark timber')
            for u in (-.7,-.15,.5):
                q.vertical(u,.12*(-1)**n,.8,.99,.06,'e9b04a',n=5)
            if n%2==0:
                shade_of(q,0,0,.76,1.75,2.4,('Cloth red','Cloth cream') if n%4 else ('Cloth cream','Cloth cream'))
            n += 1
    # The bar: a timber hut with a tiled roof, its hatch towards the tables.
    q = on_grass(b,x0+1.35,d1-.3,.06)
    q.block(0,0,1.3,7.4,3.6,3.,'Bright timber')
    for u in (-2.3,0.,2.3):
        q.face([(u-.95,-1.83,1.05),(u+.95,-1.83,1.05),(u+.95,-1.83,2.35),(u-.95,-1.83,2.35)],'Hatch pane')
    q.block(0,-2.05,1.,7.2,.7,.1,'Boat white')
    for z,m in ((2.85,'Russet tile'),(2.72,'Dark timber')):
        pts = [(-4.1,-2.9,z),(4.1,-2.9,z),(4.1,0,z+1.75),(-4.1,0,z+1.75)]
        q.face(pts if z>2.8 else pts[::-1],m)
        pts = [(4.1,2.4,z),(-4.1,2.4,z),(-4.1,0,z+1.75),(4.1,0,z+1.75)]
        q.face(pts if z>2.8 else pts[::-1],m)
    for s in (-1,1):
        q.face([(s*3.71,-1.8,2.6),(s*3.71,1.8,2.6),(s*3.71,0,4.35)][::s],'Bright timber')
        q.face([(s*4.1,-2.9,2.72),(s*4.1,-2.9,2.85),(s*4.1,0,4.6),(s*4.1,0,4.47)][::-s],'Dark timber')
    for i in range(9):
        spark(q,-3.8+.95*i,-2.94,2.7,.12)
    for u,v,a in ((-1.9,-3.1,pi/2.),(-1.2,-3.3,pi/2.+.3),(.4,-3.,pi/2.),(2.4,-3.2,pi/2.-.3)):
        folk(q,u,v,level_in(q,u,v),a,r=r)
    for x,d,a,tone in ((x0+2.3,d0+2.45,.4,'fbf7ec'),(x0+3.9,d1-1.5,-1.9,'fbf7ec')):
        f = folk(on_grass(b,x,d),0,0,0,a,coat=tone,legs='2a3648',hands=((.3,-.12,.62),(.3,.12,.62)),r=r)
        f.block(.32,0,.65,.2,.32,.03,'Steel')
    tops = []
    for x,d in ((x0+.05,d0+.1),(x1-.05,d0+.25),(x0+.05,d0+3.1),(x1-.05,d0+3.4),(x0+3.2,d1-.1),(x1-.1,d1-.5)):
        q = on_grass(b,x,d)
        q.vertical(0,0,-.3,4.9,.07,'Dark timber',.05,5)
        tops.append(q.where(0,0,4.8))
    q = Plot(b,0,0,0,0,k)
    for i,j in ((0,1),(0,3),(2,1),(2,3),(2,4),(3,5),(4,5),(0,2),(1,3)):
        garland(q,*[tuple(v/k for v in tops[e]) for e in (i,j)],.55,11,.13)
    drawn(b,'Biergarten am Brückenkopf')
    for x,d in ((x0+1.5,d0+1.9),(x0+3.2,d0+4.4)):
        glow_at('Biergarten',on_grass(b,x,d),(0,0,4.6),1.9,.3,'ffc078')


def balloon():
    """A hot-air balloon being filled for the evening flight: the envelope on the grass, basket, fan and crew."""
    b = city_parts()
    r = Random(1783)
    q = on_grass(b,*balloon_at,.16,.88)
    ground = lambda x,d: level_in(q,x,d)
    waist = ((0.,.17),(.06,.22),(.15,.4),(.27,.67),(.4,.88),(.52,.99),(.62,1.),(.72,.93),(.81,.77),(.89,.54),(.95,.32),(1.,.06))
    m = 24
    rows = []
    for j,(t,w) in enumerate(waist):
        x,R = 21.*t,7.6*w
        ring_ = []
        for i in range(m):
            a = 2.*pi*i/m-pi/2.
            puff = 1.+(.028 if i%2 else -.02)+.012*sin(5.*a+7.*t)
            v = R*cos(a)*1.08*puff
            z = R*(.5+.74*sin(a)*puff)
            ring_.append((x+.5*sin(a)*w,v,max(.08,z)+ground(x,v)))
        rows.append(ring_)
    for j,(low,top) in enumerate(zip(rows,rows[1:])):
        for i in range(m):
            q.face([low[i],low[(i+1)%m],top[(i+1)%m],top[i]],silk[(i//2+j)%6 if 2<j<9 else (2 if i//2%2 else 3) if j>8 else (5 if i//2%2 else 3)])
    q.face(rows[-1],silk[0])
    # The basket lies on its side, its burner turned to the open mouth.
    f = Plot(q,-3.9,0,ground(-3.9,0),0.)
    f.block(-.7,0,.75,1.5,1.7,1.4,'Bright timber')
    f.block(.06,0,.75,.12,1.84,1.54,'Dark timber')
    f.face([(.125,-.7,.2),(.125,.7,.2),(.125,.7,1.3),(.125,-.7,1.3)],'Stage black')
    for v in (-.75,.75):
        for z in (.15,1.4):
            f.tube((.1,v,z),(1.35,v*.6,.72+(z-.75)*.6),.05,'Steel',n=4)
    f.block(1.4,0,.75,.24,1.,.8,'Steel')
    for i in range(0,m,3):
        q.tube((-2.5,.4*cos(2.*pi*i/m-pi/2.),ground(-2.5,0)+.75+.35*sin(2.*pi*i/m-pi/2.)),rows[0][i],.03,'Rubber',n=3)
    f = Plot(q,-3.4,-3.3,ground(-3.4,-3.3),.75)
    f.tube((-.3,0,.95),(.3,0,.95),.85,'Cloth red',n=10)
    f.tube((.31,0,.95),(.33,0,.95),.72,'Stage black',n=10)
    for s in (-1,1):
        f.tube((0,s*.7,.4),(0,s*.95,0),.06,'Steel',n=4)
    for x,v,a,hands in ((-.6,2.1,-.7,((.25,-.1,.95),(.3,.1,.8))),(-.7,-2.1,.6,((.25,-.1,.8),(.3,.1,.95))),(-5.4,-.6,.2,None),(-4.6,-4.,.9,None),
                        (22.9,.4,pi,((.32,-.05,.62),(.36,.05,.6))),(13.,-10.4,1.4,None),(11.6,-10.9,1.7,None),(-1.6,5.6,-.6,None)):
        folk(q,x,v,ground(x,v),a,hands=hands,coat='e87a2c' if hands else None,r=r)
    for x,v,h in ((12.3,-10.5,1.2),(10.7,-11.2,1.3)):
        folk(q,x,v,ground(x,v),1.55,h=h,r=r)
    q.tube((21.4,0,ground(21.4,0)+.5),(22.6,.4,ground(22.6,.4)+1.05),.03,'fbf7ec',n=3)
    # Van and open trailer of the crew.
    for x,v,a in ((-10.4,3.9,.35),):
        f = Plot(q,x,v,ground(x,v),a)
        van(f,'f4efe4','e87a2c')
        f = Plot(q,x-5.6*cos(a),v-5.6*sin(a),ground(x-5.6,v-2.),a)
        f.block(0,0,.72,3.4,1.9,.12,'Steel')
        for s in (-1,1):
            f.block(0,s*.92,1.05,3.4,.07,.6,'Steel')
            f.tube((-.2,s*.96,.34),(-.2,s*1.12,.34),.34,'Rubber',n=8)
        f.block(1.68,0,1.05,.07,1.9,.6,'Steel')
        f.tube((1.7,0,.6),(3.1,0,.5),.05,'Steel',n=4)
        f.block(-2.,0,.42,.9,1.8,.06,'Steel')
        f.block(.5,.1,1.05,1.3,1.1,.55,'2f6a55')
    drawn(b,'Ballonstart auf den Elbwiesen')


def van(q,tone,stripe):
    q.block(-.35,0,1.35,4.3,1.95,1.7,tone)
    q.strip([[(u,s*.975,z) for u,z in ((1.8,.5),(1.8,2.2),(2.15,1.5),(2.75,1.25),(2.75,.5))] for s in (-1,1)],tone)
    for s in (-1,1):
        q.face([(u,s*.975,z) for u,z in ((1.8,.5),(2.75,.5),(2.75,1.25),(2.15,1.5),(1.8,2.2))][::-s],tone)
        q.face([(u,s*.99,z) for u,z in ((.75,1.35),(1.95,1.35),(1.75,2.),(.75,2.))][::-s],'Smoke glass')
        q.block(-.9,s*.985,1.12,3.,.02,.22,stripe)
        for u in (-1.6,1.75):
            q.tube((u,s*.82,.36),(u,s*1.02,.36),.36,'Rubber',n=8)
        q.block(2.76,s*.68,.88,.05,.36,.2,'Amber')
    q.face([(2.12,-.85,1.56),(2.12,.85,1.56),(1.84,.85,2.14),(1.84,-.85,2.14)],'Smoke glass')


def little_car(q,tone,roof='f4efe4'):
    """One of the small two-stroke saloons that people here still take out on a fine evening."""
    q.strip([[(u,s*y,z) for u,y,z in ((-1.72,.66,.35),(-1.76,.7,.62),(-1.62,.7,.86),(-.95,.7,.92),(.55,.7,.9),(1.55,.68,.82),(1.74,.66,.62),(1.72,.64,.35))]
             for s in (-1,1)],tone)
    for s in (-1,1):
        side = [(-1.72,.66,.35),(1.72,.64,.35),(1.74,.66,.62),(1.55,.68,.82),(.55,.7,.9),(-.95,.7,.92),(-1.62,.7,.86),(-1.76,.7,.62)]
        q.face([(u,s*y,z) for u,y,z in side][::-s],tone)
        for u in (-1.1,1.12):
            q.tube((u,s*.6,.29),(u,s*.735,.29),.29,'Rubber',n=8)
            q.tube((u,s*.735,.29),(u,s*.75,.29),.15,'Steel',n=6)
        q.face([(u,s*y,z) for u,y,z in ((-1.2,.69,.92),(.62,.69,.92),(.16,.56,1.36),(-.86,.56,1.36))][::-s],'Smoke glass')
        q.tube((1.7,s*.46,.68),(1.78,s*.46,.68),.13,'Amber',n=6)
        q.block(-1.765,s*.52,.66,.04,.2,.14,'Signal red')
    q.face([(-1.2,.69,.92),(-1.2,-.69,.92),(-.86,-.56,1.36),(-.86,.56,1.36)],'Smoke glass')
    q.face([(.62,-.69,.92),(.62,.69,.92),(.16,.56,1.36),(.16,-.56,1.36)],'Smoke glass')
    q.block(-.35,0,1.385,1.14,1.18,.055,roof)
    for s in (-1,1):
        q.block(-.36,s*.66,1.12,.07,.05,.42,roof)
    q.block(1.77,0,.4,.07,1.36,.12,'Steel')
    q.block(-1.79,0,.4,.07,1.36,.12,'Steel')


def golden_rider():
    """The gilded king of the Neustadt, his horse rearing on a tall plinth, riding away from the old town."""
    b = city_parts()
    q = on_grass(b,*rider_at,-2.3,.98)
    plinth = [(1.95,1.35,-.4),(1.95,1.35,.28),(1.65,1.05,.3),(1.65,1.05,.62),(1.42,.86,.64),(1.3,.74,.95),(1.15,.62,1.25),(1.1,.6,3.2),(1.36,.78,3.5),(1.36,.78,3.72)]
    rings(q,[[(-x,-w,z),(x,-w,z),(x,w,z),(-x,w,z)] for x,w,z in plinth],'Pillnitz stone')
    for s in (-1,1):
        q.block(0,s*.61,2.2,1.5,.05,1.1,'Carved stone')
    g,z = 'Gold leaf',3.72
    f = Plot(q,-.1,0,z,0.,1.12)
    # The horse stands on its hind legs, the tail touches the plinth.
    path = ((-.78,.98,.3,.3),(-.62,1.02,.4,.42),(-.3,1.22,.38,.42),(.05,1.45,.36,.42),(.36,1.72,.36,.44),(.56,1.98,.28,.38),(.68,2.3,.19,.27),(.78,2.6,.15,.22),(.92,2.78,.13,.18))
    rows = []
    for i,(x,h,w,t) in enumerate(path):
        (a,c),(e,d_) = (path[max(0,i-1)][:2],path[min(len(path)-1,i+1)][:2])
        l = sqrt((e-a)**2+(d_-c)**2)
        nx,nz = -(d_-c)/l,(e-a)/l
        rows.append([(x+nx*t*sin(p),w*cos(p),h+nz*t*sin(p)) for p in (2.*pi*j/8 for j in range(8))])
    f.strip(rows,g,True)
    f.face(rows[0][::-1],g)
    f.tube((.86,0,2.8),(1.32,0,2.5),.15,g,.09,6)
    for s in (-1,1):
        f.tube((.84,s*.08,2.9),(.86,s*.1,3.12),.05,g,.01,4)
        f.pipe([(-.62,s*.26,.95),(-.36,s*.28,.52),(-.62,s*.28,.26),(-.52,s*.28,0)],.1,g,5)
        f.pipe([(.5,s*.2,1.72),(.98,s*.22,1.78+.12*s),(1.02,s*.22,1.36+.12*s)],.08,g,5)
    f.pipe([(-.95,0,1.14),(-1.22,0,.96),(-1.28,0,.45),(-1.12,0,.02)],.11,g,5)
    # Rider in scale armour, wig and baton.
    rounds(f,[(-.08,0,1.6,.26,.32),(-.1,0,1.9,.2,.24),(-.06,0,2.3,.22,.32),(-.06,0,2.48,.1,.12)],g,7)
    rounds(f,[(-.04,0,2.46,.15,.17),(-.03,0,2.68,.17,.18),(-.03,0,2.86,.1,.1)],g,7)
    for s in (-1,1):
        f.pipe([(-.05,s*.26,1.66),(.24,s*.42,1.36),(.12,s*.44,.94),(.28,s*.44,.9)],.09,g,5)
    f.pipe([(-.05,-.3,2.32),(.2,-.5,2.05),(.48,-.42,2.3)],.075,g,5)
    f.tube((.4,-.46,2.2),(.62,-.36,2.55),.035,g,n=4)
    f.pipe([(-.05,.3,2.32),(.12,.4,2.),(.42,.16,2.05)],.075,g,5)
    r = Random(1732)
    # A round bed, four benches and people who look up at him.
    for i in range(60):
        a,w = 2.399*i,3.1+1.15*((i*7)%10)/10.
        x,d = w*cos(a),w*sin(a)*.94
        bloom(q,x,d,level_in(q,x,d)+.2,.24,('c93f30','f5c43b','fdf0cf','6f8f3a','c93f30')[i%5])
    for i in range(22):
        a = 2.*pi*i/22
        Plot(q,4.7*cos(a),4.5*sin(a),level_in(q,4.7*cos(a),4.5*sin(a)),a+pi/2.).block(0,0,.14,1.3,.2,.34,'Moulding')
    for i in range(5):
        a = .35+2.*pi*i/5
        x,d = 7.2*cos(a),7.2*sin(a)
        f = Plot(q,x,d,level_in(q,x,d),0)
        park_seat(f,0,0,0,a+pi)
        for e in ((-.5,.3),(.1,),(),(-.6,0.,.55),(.4,-.2))[i]:
            folk(f,-e*sin(a+pi),e*cos(a+pi),.5,a+pi+r.uniform(-.2,.2),'sit',r=r)
    for x,d,a in ((5.6,-2.2,2.7),(5.9,-1.2,3.),(-5.9,2.4,-.3),(3.2,-6.,1.9),(2.2,-6.3,1.6)):
        folk(q,x,d,level_in(q,x,d),a,r=r)
    bicycle(q,8.2,-2.9,level_in(q,8.2,-2.9),1.,'2c6096')
    drawn(b,'Goldener Reiter')
    glow_at('Goldener Reiter',q,(6.4,-4.2,.9),4.4,.3,'ffcb80',(.2,0,6.))


def sun_leaves(label,tones,power):
    """Foliage with a little light of its own, so that no crown near the viewer turns into a dark lump."""
    result = [foliage(label+' '+tone,tone) for tone in tones]
    for m,tone in zip(result,tones):
        shader = m.node_tree.nodes['Principled BSDF']
        shader.inputs['Emission Color'].default_value = color(tone)
        for frame,phase in moments:
            gain = dict(day=.24,evening=.44,dawn=.31,night=.02,dusk=.09)[phase]
            key(shader.inputs['Emission Strength'],'default_value',power*gain,frame)
    return result


# Middle of the crown, half its width and half its height as shares of the tree, boughs, leaves on
# each and their size, bark, then the tones from the shade up to the light. Blossom comes last.
kinds = {
    'Linde':    (.63,.255,.36,42,44,.030,'Lime tree',('3c5a22','4f7029','658434','809b3d','a0b34e')),
    'Kastanie': (.60,.30,.36,48,42,.032,'Trunk',('355426','47692a','5c7f32','74933b','8fa849')),
    'Birke':    (.60,.185,.385,32,34,.025,'Birch bark',('5d7d33','7a993f','95ae4c','b3c161','c9cf7c')),
    'Pappel':   (.55,.105,.455,42,42,.021,'Lime tree',('3f6029','56772f','6e8d38','87a045','a4b557')),
    'Blutbuche':(.60,.27,.36,42,42,.030,'Trunk',('4b2730','65333a','7f4244','99564c','b0715a')),
    'Weide':    (.62,.30,.36,40,34,.034,'Lime tree',('5f7a35','7a9443','94ab52','adbd66','c5cd7f')),
}
surface('Birch bark','ddd5c6',.7,texture=('6d655c',(5.,5.,22.),.003))

# Where the trees of the near bank stand, in loose groups of two or three kinds, and their height.
grove = (
    # Poplars and limes along the left edge, behind the benches of the cinema.
    ('Pappel',-19.,-54.6,5.8),('Pappel',-18.1,-55.8,6.3),('Pappel',-19.9,-56.6,5.4),('Linde',-16.6,-58.,3.6),('Birke',-15.7,-59.1,2.8),
    # The left meadow.
    ('Linde',-7.6,-69.6,3.8),('Birke',-6.3,-70.9,3.),('Kastanie',-8.9,-71.3,3.3),
    ('Linde',-14.9,-73.4,4.),('Blutbuche',-13.4,-75.4,3.5),('Birke',-15.7,-75.9,3.2),
    ('Kastanie',-12.9,-86.4,4.2),('Linde',-11.,-88.,3.7),('Kastanie',-7.2,-91.2,4.4),('Linde',-5.2,-92.8,3.8),('Birke',-8.7,-92.4,3.2),
    # Chestnuts round the beer garden.
    ('Kastanie',.2,-55.4,3.3),('Kastanie',-.1,-59.8,3.6),('Kastanie',2.7,-53.3,3.1),('Kastanie',5.4,-53.7,2.8),
    # Below, on either side of the balloon.
    ('Linde',-.6,-90.4,3.8),('Birke',.9,-91.4,3.1),('Kastanie',12.1,-89.4,4.3),('Linde',14.1,-88.2,3.5),('Birke',10.6,-88.2,2.9),
    # Poplars where the road turns, limes and a copper beech inside the bend.
    ('Pappel',20.4,-67.,5.9),('Pappel',21.6,-68.2,5.4),('Pappel',19.5,-68.7,5.),('Linde',22.9,-69.8,3.5),
    ('Linde',12.7,-63.4,3.2),('Blutbuche',14.5,-64.6,3.5),('Birke',11.6,-64.9,2.6),
    # Right of the bridge: willows and birches by the water, poplars at the edge.
    ('Weide',17.5,-53.6,3.6),('Birke',15.7,-54.4,3.),('Birke',19.2,-55.4,2.7),('Weide',27.2,-51.8,3.4),
    ('Pappel',29.7,-55.4,5.7),('Pappel',31.,-56.4,6.2),('Pappel',28.6,-57.2,5.2),('Linde',26.6,-58.6,3.6),('Linde',32.1,-60.,3.9),
    # The lower right corner.
    ('Kastanie',19.2,-80.8,4.4),('Linde',21.2,-82.2,3.7),('Birke',17.7,-82.4,3.1),('Linde',24.9,-78.6,3.8),('Birke',26.4,-80.,3.2),('Blutbuche',29.2,-82.8,4.),
    ('Linde',17.4,-87.4,3.8),('Kastanie',24.4,-87.6,4.5),('Linde',26.4,-89.2,3.8),('Linde',30.6,-71.4,3.6),('Birke',31.6,-72.8,3.),
)
# Flowering shrubs that tie the groups to the ground: place, height and the tones of their blossom.
blossoms = {'rose':('dc3d5c','ed7588','ffb199'),'lilac':('9b7cc0','b99ad6','d9c3ea'),'white':('fff8e6','fdeed2','ffffff'),'gold':('f7bb36','ffda61','ffe797')}
thicket = (
    (-15.5,-60.2,.8,'rose'),(-17.6,-58.9,.9,None),(-6.9,-72.2,.8,'lilac'),(-8.,-72.4,.7,None),(-14.2,-77.2,.9,'white'),(-12.4,-77.,.7,'rose'),
    (-11.8,-88.6,.9,'rose'),(-6.2,-93.4,.8,'white'),(-.8,-56.9,.6,'white'),(-.9,-61.2,.7,'rose'),(.1,-92.6,.9,'gold'),(13.2,-90.2,.9,'rose'),(11.2,-89.9,.7,None),
    (13.4,-65.9,.7,'white'),(15.4,-65.6,.6,'gold'),(20.8,-70.1,.8,'gold'),(22.3,-71.2,.8,None),(18.4,-56.4,.7,'lilac'),(16.6,-55.6,.6,None),
    (29.9,-58.4,.9,'rose'),(27.4,-59.8,.8,'white'),(20.2,-83.3,.9,'lilac'),(18.5,-83.6,.8,None),(25.7,-81.3,.9,'white'),(18.6,-88.6,.8,None),
    (25.4,-90.,.9,'rose'),(30.,-73.6,.8,'lilac'),(27.9,-52.9,.6,None),
)


def near_tree(leaf,wood,x,d,h,kind,r):
    """A tree of many small leaves on boughs in a loose shell. Little grows inside, where no light reaches."""
    mid,wide,tall,boughs,per,size,bark,tones = kinds[kind]
    foot = Vector((x,d,bank_level(x,d)))
    root = city.p(*foot)
    along = lambda v: city.x*v.x+city.d*v.y+city.z*v.z
    span = TreeSpan(*city_place(x,d),foot.z,leaf)
    fork = foot+Vector((r.uniform(-.025,.025),r.uniform(-.025,.025),mid-.7*tall))*h
    wood.tube(foot-Vector((0,0,.05*h)),foot.lerp(fork,.12),.027*h,bark,.02*h,8)
    wood.tube(foot.lerp(fork,.12),fork,.02*h,bark,.015*h,7)
    for i in range(6):
        a = 2.399*i+r.uniform(-.2,.2)
        end = foot+Vector((.66*wide*cos(a),.66*wide*sin(a),mid+tall*(.13*i-.36)))*h
        knee = fork.lerp(end,.5)+Vector((0,0,.02*h))
        wood.tube(fork,knee,.01*h,bark,.007*h,3)
        wood.tube(knee,end,.007*h,bark,.002*h,3)
    spin = r.uniform(0,6.)
    weeping = kind=='Weide'
    for i in range(boughs):
        t = 1.-2.*(i+.5)/boughs
        if weeping:
            t = abs(t)**.7
        a = 2.399*i+spin
        ring_ = sqrt(1.-t*t)*(1.-.22*max(0.,t))
        f = r.uniform(.72,1.)
        c = root+along(Vector((wide*f*ring_*cos(a),wide*f*ring_*sin(a),mid+f*tall*t)))*h
        shades = (2,3,3,4,4) if t>.45 else (1,2,3,3,4) if t>-.1 else (0,1,1,2) if t>-.6 else (0,0,1)
        if weeping:
            # Long whips that hang from the dome almost to the grass.
            fall = r.uniform(.62,1.)*(mid+f*tall*t-.12)
            for j in range(per+12):
                s = (j+r.random())/(per+12)
                p = c+along(Vector((.05*cos(a)*sin(pi*s)+r.uniform(-.022,.022),.05*sin(a)*sin(pi*s)+r.uniform(-.022,.022),-fall*s)))*h
                angle = r.uniform(0,2.*pi)
                way = along(Vector((.35*cos(angle),.35*sin(angle),-1.)))
                leaf.leaf(p,p+way*h*size*r.uniform(1.,1.5),.32*size*h,angle+pi/2.,r.choice((1,2,3,3,4) if s<.6 else (0,1,2,3)),0.)
            continue
        for j in range(per):
            angle = r.uniform(0,2.*pi)
            way = Vector((cos(angle),sin(angle),r.uniform(-.8,1.05)))
            stem = c+along(way)*h*r.uniform(.006,.05+.1*wide)
            tip = stem+along(way)*h*size*r.uniform(.75,1.1)-Vector((0,0,.006*h))
            leaf.leaf(stem,tip,r.uniform(.4,.55)*size*h,angle+pi/2.,r.choice(shades),h*.008)
        if kind=='Kastanie' and t>-.35 and r.random()<.8:
            # The white candles stand upright on the outer twigs.
            p = c+along(Vector((.05*cos(a),.05*sin(a),.02)))*h
            for g in range(3):
                e = g*pi/3.+spin
                side = along(Vector((cos(e),sin(e),0.)))*.011*h
                top = p+Vector((0,0,.062*h))
                leaf.face([p-side,p+side,top],len(tones))
    span.finish()


def city_place(x,d):
    """Camera-local place of a point in the frame of the city."""
    return origin[0]+x*cs-d*sn,origin[1]+x*sn+d*cs


def near_trees():
    r = Random(1893)
    leaves = {}
    for kind,row in kinds.items():
        palette = sun_leaves('Elbwiesen '+kind,row[-1],.5)
        if kind=='Kastanie':
            palette += sun_leaves('Elbwiesen Kerzen',('fbf3df',),.4)
        leaves[kind] = Batch(palette)
    wood = city_parts()
    for kind,x,d,h in grove:
        near_tree(leaves[kind],wood,x,d,h,kind,r)
    drawn(wood,'Elbwiesen • Stämme')
    tones = ('4a6a2c','6a8a38','8aa649','a5b95c')
    colours = [c for row in blossoms.values() for c in row]
    bush = Batch(sun_leaves('Elbwiesen Busch',tones,.45)+sun_leaves('Elbwiesen Blüte',colours,.3))
    along = lambda v: city.x*v.x+city.d*v.y+city.z*v.z
    for x,d,h,flower in thicket:
        z = bank_level(x,d)
        span = TreeSpan(*city_place(x,d),z,bush)
        root = city.p(x,d,z)
        for i in range(170 if flower else 240):
            a,t = 2.399*i,(i+.5)/240
            p = Vector((.95*sqrt(t)*cos(a),.72*sqrt(t)*sin(a),.98*sqrt(max(0.,1.-t))*r.uniform(.72,1.)))*h
            w = r.uniform(0,2.*pi)
            way = Vector((cos(w),sin(w),r.uniform(-.2,.9)))
            s = root+along(p)
            bush.leaf(s,s+along(way)*.15*h,.048*h,w+pi/2.,min(3,max(0,int(4.*p.z/h+r.uniform(-1.2,.8)))),.02*h)
        if flower:
            first = len(tones)+colours.index(blossoms[flower][0])
            for i in range(110):
                a,t = 2.399*i+1.,(i+.5)/110
                p = Vector((.99*sqrt(t)*cos(a),.76*sqrt(t)*sin(a),1.02*sqrt(max(0.,1.-t))+.03))*h
                s = root+along(p)
                w = r.uniform(0,2.*pi)
                side = along(Vector((cos(w),sin(w),r.uniform(-.2,.3))))*.055*h
                up_ = along(Vector((-.4*sin(w),.4*cos(w),1.)))*.05*h
                bush.face([s-side,s+up_,s+side,s-up_],first+r.randrange(3))
        span.finish()
    for kind,batch in leaves.items():
        batch.flush('Crown clusters • Elbwiesen '+kind)['breeze'] = .34
    bush.flush('Crown clusters • Elbwiesen Sträucher')['breeze'] = .3


def hay_meadow():
    """Tufts and flower heads where the meadow is mown late, clear of the paths, the blankets and the trees."""
    r = Random(715)
    grass = Batch(sun_leaves('Elbwiesen Halm',('5c7a31','7d9a42','a5b257','cdbb73','e0cf94'),.35)+
                  sun_leaves('Elbwiesen Blume',('fff8e4','ffd84d','dd4433','7f72c4'),.3))
    way = lambda d,line: float(np.interp(-d,[-v[0] for v in line],[v[1] for v in line]))
    held = [(x,d,.62) for x,d,*_ in picnics]+[(x,d,.2) for _,x,d,_ in grove]+[(x,d,.5) for x,d,*_ in thicket]
    n = 0
    while n<1900:
        x,d = r.uniform(-26.5,38.),r.uniform(-97.,-62.)
        if unmown(x,d,shore(x)-d)<.12 or abs(course(x,d)[1])<1.7 or abs(x-way(d,descent))*.86<.62 or abs(x-way(d,slant))*.72<.56:
            continue
        if any((x-a)**2+(d-b)**2<c*c for a,b,c in held):
            continue
        n += 1
        z = bank_level(x,d)
        h = r.uniform(.2,.42)
        tone = min(4,max(0,int(r.gauss(2.2,1.1))))
        for k in range(4):
            a = 2.4*k+r.random()
            lean,tall = r.uniform(.15,.6),h*r.uniform(.6,1.)
            foot = city.p(x+.05*cos(a),d+.05*sin(a),z-.03)
            tip = city.p(x+(.05+lean*h)*cos(a),d+(.05+lean*h)*sin(a),z+tall)
            grass.leaf(foot,tip,.022,a+pi/2.-radians(turn),max(0,min(4,tone+r.choice((-1,0,0,1)))),.02)
            if k==0 and r.random()<.6:
                s = .045
                bud = 5+r.choice((0,0,1,1,2,3))
                grass.face([tip+city.x*s,tip+city.d*s+city.z*.02,tip-city.x*s,tip-city.d*s+city.z*.03],bud)
    grass.flush('Ground cover • Elbwiesen')


# The gravel spit that low water lays bare below the bridge, from its hooked tip to the bank on the
# right: middle line, half width and height.
spit = ((18.9,-38.7,.1,.0),(19.5,-37.4,.42,.12),(20.8,-36.3,.8,.24),(22.9,-35.5,1.15,.33),(25.6,-35.2,1.5,.4),(28.6,-35.6,1.85,.46),
        (32.,-36.6,2.2,.52),(36.,-38.2,2.6,.56),(41.,-40.6,3.,.6))


def along_spit(s):
    """Middle, half width, height and direction at s, counted in points of the list."""
    i = min(len(spit)-2,int(s))
    t = s-i
    p,q,u,v = (Vector(spit[max(0,min(len(spit)-1,i+k))]) for k in (0,1,-1,2))
    at = lambda t: .5*(2.*p+(q-u)*t+(2.*u-5.*p+4.*q-v)*t*t+(3.*p-u-3.*q+v)*t**3)
    a,b = at(t),at(t+.02)
    return a,atan2(b[1]-a[1],b[0]-a[0])


spine = [along_spit(.1*i) for i in range(81)]


def spit_level(x,d):
    """Height of the gravel, below the water beside it."""
    p = min((v for v,_ in spine),key=lambda v: (v[0]-x)**2+(v[1]-d)**2)
    s = sqrt((p[0]-x)**2+(p[1]-d)**2)/p[2]
    return p[3]-(p[3]+.02)*s**1.8 if s<1. else -.02-.34*(s-1.)*p[2]


def gravel_spit():
    """Pebbles, reeds and a willow bush, and the anglers who have rowed over."""
    surface('Elbkiesel','cdbb96',.86,texture=('8f7d62',(7.,7.,7.),.03))
    places = []
    def ground(i,j):
        p,a = spine[i]
        s = 2.3*(j/14.-.5)
        ragged = 1.+.09*sin(1.1*i+2.*(s>0))+.07*sin(.43*i)
        x,d = p[0]-p[2]*s*ragged*sin(a),p[1]+p[2]*s*ragged*cos(a)
        z = p[3]-(p[3]+.02)*abs(s)**1.8 if abs(s)<1. else -.02-.4*(abs(s)-1.)*p[2]
        places.append((x,d,abs(s)))
        return city.p(x,d,z+.03*sin(2.7*x+1.3*d)*sin(3.1*d)*max(0.,1.-abs(s)))
    p = Plan(grid_mesh('Gravel',80,14,ground,'Elbkiesel'),places)
    x,d,s = p.axes
    fine = p.noise(5.,5.)
    p.paint('8b7c62',(s+(fine-.5)*.3).above(.8,.14)*.8)
    p.paint('e3d5b3',(s+(fine-.5)*.5).near(.55,.12,.16)*.6)
    grass = (p.noise(.9,1.6,3.)+(x-27.)*.03-s*.22).above(.5,.09)
    p.paint('8ba24f',grass*.85)
    p.paint('6c8639',grass*fine.below(.47,.12)*.6)
    p.finish()
    b = city_parts()
    r = Random(39)
    at = lambda x,d,a=0.,k=1.: Plot(b,x,d,spit_level(x,d),a,k*scale_at(d))
    def across(i,s):
        """A place on the spit: i along its middle line, s from the river side (1) to the backwater (-1)."""
        p,a = spine[i]
        return p[0]-p[2]*s*sin(a),p[1]+p[2]*s*cos(a)
    for i in range(52):
        q = at(*across(r.randrange(8,72),r.uniform(-.95,.95)),r.uniform(0,3.))
        s = r.uniform(.2,.6)
        rounds(q,[(0,0,-.1,s,.7*s),(.02,0,.24*s,.9*s,.62*s),(.03,.02,.5*s,.5*s,.36*s)],r.choice(('b7a88c','cdbd9d','9c907d')),5)
    # Three anglers with their rods out over the river, a folding chair, a green umbrella and the boat.
    for i,s,a,pose in ((20,.5,2.,'stand'),(37,.45,1.6,'sit'),(52,.5,1.25,'stand')):
        x,d = across(i,s)
        q = at(x,d,a)
        z = .42 if pose=='sit' else 0.
        folk(q,0,0,z,0.,pose,coat=r.choice(('5c7345','6b6a4a','37476a')),hat=r.choice(('4a5a38','8a6a45')),hands=((.3,-.1,.62),(.34,.1,.66)),r=r)
        if pose=='sit':
            q.block(-.02,0,.38,.5,.5,.07,'2f6a55')
            for s in (-1,1):
                q.tube((-.25,s*.22,0),(.22,s*.22,.38),.03,'Steel',n=3)
        q.pipe([(.5,0,1.05+.4*z),(2.6,.05,2.4),(4.6,.12,3.05)],.035,'Rubber')
        q.tube((4.6,.12,3.05),(7.4,.2,-.1-spit_level(x,d)/q.k),.012,'fbf7ec',n=3)
        q.block(-.7,.5,.2,.5,.34,.36,r.choice(('2c6096','3f8068')))
    q = at(*across(38,.12))
    shade_of(q,0,0,0,1.7,2.5,('4f7043','6f9450'))
    q = at(*across(29,-.42),2.75)
    rowing_boat(q,'2f6a55')
    folk(at(*across(31,.1),.4),0,0,0,0.,r=r)
    dog(at(*across(25,.1),.3),0,0,0,0.,'8a5a35')
    # A fire of driftwood in a ring of stones, somebody on a log beside it.
    q = at(*across(45,-.3),.3)
    q.tube((-1.1,-.9,.2),(1.,-1.1,.2),.2,'a59a87',n=6)
    folk(q,-.4,-1.,.4,pi/2.,'sit',r=r)
    folk(q,.4,-1.,.4,pi/2.+.3,'sit',r=r)
    for i in range(6):
        a = i*pi/3.
        rounds(q,[(.5*cos(a),.5*sin(a),0,.16,.16),(.5*cos(a),.5*sin(a),.2,.1,.1)],'9c907d',4)
    rounds(q,[(0,0,0,.26,.26),(.03,0,.3,.16,.16),(.0,.03,.62,.03,.03)],'Amber',5)
    for i,s,a in ((13,.1,.4),(9,-.2,2.6),(58,-.5,.2)):
        q = at(*across(i,s),a)
        spindle(q,[(-.36,0,.2,.02,.02),(-.12,0,.24,.11,.1),(.1,0,.28,.1,.11),(.22,0,.36,.05,.05)],'fbf8f0',5)
        q.tube((.2,0,.36),(.36,0,.35),.03,'e4ab3a',.01,3)
    heron(Plot(b,20.4,-38.2,-.04,.6,scale_at(-38.)),0,0,0,0.)
    drawn(b,'Kiesbank • Angler')
    reeds = Batch(sun_leaves('Elbwiesen Schilf',('6d7f3a','8f9a4a','b3ad62','cfc083'),.4))
    # Reeds on the side of the backwater and in tufts along the near bank.
    stands = [(*across(i,s),n,w) for i,s,n,w in ((26,-1.02,26,.4),(33,-1.05,40,.5),(41,-1.,34,.55),(56,-1.02,60,.8),(66,-1.,60,.9),(48,1.02,26,.45))]
    stands += [(x,shore(x)+.05,n,w) for x,n,w in ((-24.4,40,.7),(-18.6,26,.5),(-3.6,30,.6),(11.,26,.5),(15.4,40,.8),(19.6,34,.6),(24.4,44,.9),(29.6,50,1.))]
    for x0,d0,n,w in stands:
        for j in range(n):
            x,d = x0+r.gauss(0.,w),d0+r.gauss(0.,.13)
            z = max(-.1,spit_level(x,d) if d>shore(x)+1.5 else bank_level(x,d))
            for i in range(3):
                a = r.uniform(0,2.*pi)
                h = r.uniform(.36,.7)
                p,tip = city.p(x,d,z-.03),city.p(x+.12*cos(a),d+.12*sin(a),z+h)
                reeds.leaf(p,tip,.02,a,r.randrange(4),.0)
    bush = Batch(sun_leaves('Elbwiesen Weidicht',('5f7a35','7a9443','94ab52','adbd66'),.45))
    for i,s,h in ((55,-.5,1.5),(60,-.15,2.3),(63,-.55,1.7),(68,-.2,2.7),(72,-.5,2.1),(34,-.62,.9)):
        x,d = across(i,s)
        span = TreeSpan(*city_place(x,d),.1,bush)
        for i in range(round(480*h)):
            a,t = r.uniform(0,2.*pi),r.random()
            p = Vector((.52*sqrt(t)*cos(a),.46*sqrt(t)*sin(a),.12+.88*(1.-t)**.6*r.uniform(.55,1.)))*h
            w = r.uniform(0,2.*pi)
            s = city.p(x+p.x,d+p.y,spit_level(x,d)+p.z)
            bush.leaf(s,s+Vector((.5*cos(w),.5*sin(w),r.uniform(.1,1.)))*.17,.024,w,min(3,int(4.*p.z/h*r.uniform(.6,1.1))),.01)
        span.finish()
    reeds.flush('Crown clusters • Elbwiesen Schilf')['breeze'] = .5
    bush.flush('Crown clusters • Elbwiesen Weidicht')['breeze'] = .34


def on_the_river():
    """What is under way between the old town and the meadows."""
    def launched(name,build,x,d,a,k,*rest):
        b = city_parts()
        q = afloat(b,x,d,a,k)
        p = build(q,*rest)
        drawn(b,name)
        return q,p
    r = Random(1836)
    x,d,a = -2.3,-15.4,19.
    size = 1.03
    f = scaled(city.child(x,d,.0,a,name='Raddampfer unter Dampf'),size)
    paddle_steamer(f,Random(1926),True)
    wash('Elbe • Kielwasser des Dampfers',x,d,radians(a),10.7,1.45,76,1.2,.8,.36,True,1.7)
    u = -.54*size
    bd.plume('Raddampfer unter Dampf',*city_place(x+u*cos(radians(a)),d+u*sin(radians(a))),2.6*size,1.75,mouth=.15,lean=-1.05,
             wide=.2,haze=.05,seed=4,paint=False)
    a = radians(-41.)
    q,p = launched('Elbfähre',elbe_ferry,-17.4,-23.4,a,1.16,r)
    cloth('Elbfähre • Flagge',q,p,1.7,1.05,pi-.5,saxon)
    wash('Elbe • Kielwasser der Fähre',-17.4,-23.4,a,3.8,1.25,34,.75,.8,.6,False,1.4)
    glow_at('Fähre',q,(-4.,0,2.4),1.1,.25,'ffc37c')
    a = radians(187.)
    q,p = launched('Motorboot',motor_yacht,27.2,-10.4,a,1.12,r)
    cloth('Motorboot • Flagge',q,p,1.3,.8,.25,german)
    wash('Elbe • Kielwasser des Motorboots',27.2,-10.4,a,2.7,.86,34,.66,1.,.9,False,1.5)
    launched('Schlauchboot • Floßfahrt',raft,-1.7,-33.6,.38,1.3,r)
    for x,d,a,tone,crew in ((21.6,-24.2,2.62,'c93f30',2),(24.1,-26.4,2.75,'2f6a55',3),(-10.8,-34.6,.33,'2c6096',2)):
        launched('Kanu',canoe,x,d,a,1.2,tone,crew,r)
        wash('Elbe • Kielwasser eines Kanus',x,d,a,1.3,.25,9,.32,.9,.7)
    b = city_parts()
    q = afloat(b,-23.6,-16.6,.3)
    river_buoy(q)
    for x,d,a in ((3.6,-43.2,2.5),(4.5,-43.9,2.9),(2.9,-44.4,2.2),(15.9,-41.6,.5),(17.,-42.2,.2),(30.6,-39.9,2.7),(31.5,-40.5,3.)):
        q = afloat(b,x,d)
        swan(q,0,0,a,r.uniform(1.7,2.))
    for i,(x,d,a) in enumerate(((-5.2,-42.3,2.),(-4.8,-42.9,2.3),(-5.7,-42.9,1.8),(5.2,-44.9,2.6),(5.7,-45.2,2.4),(16.4,-43.6,.8),(27.9,-39.2,.3),(28.5,-39.6,.1),(27.5,-39.9,.6))):
        duck(afloat(b,x,d),0,0,a,i%2==0)
    for x,d,z,a in ((-9.8,-20.6,1.2,.5),(-6.6,-24.2,1.7,2.6),(6.9,-30.3,1.35,.3),(20.4,-31.6,1.5,2.4),(23.9,-32.6,1.1,.7),(-14.8,-31.4,1.9,.9)):
        gull(Plot(b,x,d,z,0.,scale_at(d)),0,0,0,a)
    drawn(b,'Elbe • Schwäne und Möwen')
    wash('Elbe • Strömung an der Tonne',-23.6,-16.6,pi,.5,.3,7,.24,1.2,1.4)


def landing_stage():
    """A pontoon by the meadow, where the ferry and the canoes put in."""
    x = -6.75
    a = heading(x,shore)
    n = (-sin(a),cos(a))
    b = city_parts()
    r = Random(77)
    k = scale_at(-44.)
    q = Plot(b,x+1.25*n[0],shore(x)+1.25*n[1],0.,a,k)
    q.block(0,0,.2,13.,4.6,.9,'Steel')
    q.block(0,0,.69,13.3,4.9,.12,'Bright timber')
    for u in (-6.,-2.2,2.2,6.):
        for v in (-2.65,2.65):
            q.vertical(u,v,-1.,2.6 if v>0 else 1.6,.17,'Dark timber',n=6)
            q.vertical(u,v,2.6 if v>0 else 1.6,2.75 if v>0 else 1.75,.2,'Boat white',.08,6)
    # A shelter with a glowing pane, a ring and a lamp.
    q.block(-3.4,.9,3.1,4.2,2.1,.16,'Paddle trim')
    for u in (-5.3,-1.5):
        for v in (0.,1.8):
            q.block(u,v,1.9,.12,.12,2.4,'Boat white')
    q.face([(-5.2,1.75,1.4),(-1.6,1.75,1.4),(-1.6,1.75,2.8),(-5.2,1.75,2.8)],'Hatch pane')
    q.block(-3.4,1.4,1.2,3.4,.45,.08,'Bright timber')
    for u in (-4.5,-3.7,-2.5):
        folk(q,u,1.35,1.24,-pi/2.+r.uniform(-.3,.3),'sit',r=r)
    for u,v,e,h in ((-.3,.6,1.8,1.75),(.5,.9,1.4,1.75),(1.3,.4,2.,1.2),(2.6,1.2,1.5,1.75),(3.3,.9,1.7,1.75),(4.6,-.6,.3,1.75),(5.3,.6,1.2,1.75)):
        folk(q,u,v,.75,e,h=h,r=r)
    bicycle(q,1.9,-1.6,.75,.2,'c93f30')
    # Railed gangway from the path.
    for u in (3.6,5.2):
        q.pipe([(u,-2.3,1.8),(u,-6.8,3.5)],.05,'Steel')
        for i in range(5):
            q.vertical(u,-2.3-1.1*i,.7+.41*i,1.8+.41*i,.04,'Steel',n=3)
    q.face([(3.6,-7.4,2.45),(5.2,-7.4,2.45),(5.2,-2.2,.78),(3.6,-2.2,.78)],'Bright timber')
    canoe(Plot(q,-.5,3.6,-.05,.05,1.),'e6ae3a',2,r)
    rowing_boat(Plot(q,5.4,3.9,-.05,.2,1.),'2c6096')
    drawn(b,'Anleger Neustadt')
    glow_at('Anleger Neustadt',q,(-3.4,.4,2.7),1.5,.2,'ffbf74')


def blanket(q,wide,deep,tone,trim=None):
    """A cloth on the grass. Its corners follow the slope."""
    def sheet(w,d,lift,m):
        q.face([(x*w/2.,y*d/2.,level_in(q,x*w/2.,y*d/2.)+lift) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],m)
    sheet(wide,deep,.1,tone)
    if trim:
        sheet(wide*.72,deep*.68,.14,trim)


# Place, direction, how many people, the colours of the cloth and what lies beside it.
picnics = (
    (-4.2,-58.6,.4,4,'c93f30','f6efe1','dog'),(-2.7,-61.4,1.6,3,'2c6096','86acc2',''),(-8.4,-61.6,.3,3,'e6ae3a','f6efe1','bike'),
    (-11.6,-64.4,1.1,2,'3f8068','f6efe1',''),(3.2,-66.4,.5,4,'dd8f9c','f6efe1','bike'),(1.4,-72.3,.2,3,'e6ae3a','c93f30','dog'),
    (7.3,-70.6,2.,2,'86acc2',None,''),(12.6,-57.4,.7,3,'c93f30','f6efe1',''),(17.2,-59.4,1.4,4,'2c6096','f6efe1','bike'),
    (20.9,-57.6,.2,3,'f6efe1','c93f30',''),(25.1,-61.9,.8,3,'3f8068','eadcbd','dog'),(27.8,-66.4,1.9,2,'c93f30','e6ae3a',''),
    (15.6,-78.4,.4,3,'e6ae3a','f6efe1','bike'),(6.6,-86.2,1.2,3,'86acc2','f6efe1',''))


def picnic(b,x,d,a,people,tone,trim,r,extra=''):
    q = on_grass(b,x,d,a)
    blanket(q,2.9+.5*(people>3),2.3,tone,trim)
    for i in range(people):
        e = i*2.*pi/people+r.uniform(-.3,.3)
        u,v = 1.25*cos(e),.95*sin(e)
        folk(q,u,v,.14+level_in(q,u,v),e+pi+r.uniform(-.5,.5),'ground',1.25 if i==people-1 and people>2 else 1.75,r=r)
    q.block(.12,.1,.3,.5,.34,.28,'c98a45')
    q.vertical(-.3,.22,.14,.5,.06,'2f6b58',.03,5)
    if people>2:
        # A lantern for later on.
        q.vertical(.5,-.3,.14,.44,.1,'Bulb',n=5)
        q.vertical(.5,-.3,.44,.5,.13,'Rubber',.04,5)
    if 'dog' in extra:
        dog(q,2.4,-.6,level_in(q,2.4,-.6),2.6,'d9c49b')
    if 'bike' in extra:
        bicycle(q,-3.1,.5,level_in(q,-3.1,.5),1.2,'2c6096')
        bicycle(q,-3.5,.1,level_in(q,-3.5,.1),1.35,'c93f30')


def flock(b,r):
    """Sheep that keep the meadow short, with the shepherd and his dog."""
    for i in range(24):
        a,t = 2.399*i,sqrt((i+.6)/24)
        x,d = -7.9+2.5*t*cos(a)+r.uniform(-.2,.2),-81.4+1.7*t*sin(a)+r.uniform(-.2,.2)
        q = on_grass(b,x,d,r.gauss(.5,.7),1.12 if i%4 else .8)
        wool = r.choice(('f4ecdb','eadfc8','f7f1e4','d9ccb1'))
        spindle(q,[(-.62,0,.62,.08,.1),(-.5,0,.64,.27,.27),(-.1,0,.66,.33,.33),(.36,0,.68,.27,.28),(.5,0,.72,.12,.14)],wool,6)
        grazing = r.random()<.65
        f = Vector((.86,0,.26 if grazing else .98))
        q.tube((.42,0,.74),f,.13,wool if i%5 else '4a3d33',.085,5)
        q.tube(f,f+Vector((.17,0,-.12)),.09,'4a3d33' if i%3 else 'e6dac2',.05,5)
        for u in (-.36,.3):
            for s in (-1,1):
                q.tube((u,s*.15,.45),(u,s*.15,-.03),.04,'4a3d33',n=3)
    q = on_grass(b,-5.,-83.1,2.4)
    folk(q,0,0,0,0.,coat='4d5a45',legs='473d3a',hat='6b5a40',hands=((.34,-.16,.62),(.06,.15,.5)),r=r)
    q.tube((.6,-.3,-.05),(.6,-.3,1.75),.03,'Dark timber',n=3)
    dog(on_grass(b,-5.7,-79.6,-2.7),0,0,0,0.,'2b2723')


def ice_cream(b,r):
    """A little van with an awning and a cone on its roof, and a queue that reaches the path."""
    q = on_grass(b,-4.5,-65.4,.32)
    q.block(-.2,0,1.32,3.9,1.95,1.75,'a9d6c6')
    q.block(-.2,0,2.24,4.1,2.1,.1,'fff4dc')
    q.block(2.1,0,1.,.9,1.9,1.1,'a9d6c6')
    q.face([(1.76,-.86,1.56),(1.76,.86,1.56),(1.76,.86,2.1),(1.76,-.86,2.1)][::-1],'Smoke glass')
    q.face([(-1.6,-.985,1.2),(.9,-.985,1.2),(.9,-.985,2.05),(-1.6,-.985,2.05)],'Hatch pane')
    q.block(-.35,-1.12,1.14,2.7,.32,.07,'fff4dc')
    for i in range(6):
        u0,u1 = -1.75+.47*i,-1.28+.47*i
        q.face([(u0,-1.95,1.98),(u1,-1.95,1.98),(u1,-.98,2.2),(u0,-.98,2.2)],'Cloth red' if i%2 else 'Cloth cream')
        q.face([(u0,-1.95,1.8),(u1,-1.95,1.8),(u1,-1.95,1.98),(u0,-1.95,1.98)],'Cloth red' if i%2 else 'Cloth cream')
    for u in (-1.35,1.75):
        for s in (-1,1):
            q.tube((u,s*.8,.34),(u,s*1.,.34),.34,'Rubber',n=8)
    q.tube((-.9,0,2.3),(-.9,0,3.2),.06,'d9a45c',.34,7)
    for z,k,m in ((3.32,.4,'f7b6c0'),(3.68,.31,'fff4dc'),(3.98,.2,'8a5a3c')):
        rounds(q,[(-.9,0,z-.2,.6*k,.6*k),(-.9,0,z,k,k),(-.9,0,z+.22,.45*k,.45*k)],m,6)
    for u,v,a,h in ((-.7,-1.75,pi/2.,1.75),(-.2,-2.5,pi/2.,1.3),(.3,-2.7,pi/2.+.2,1.75),(-.1,-3.5,pi/2.,1.75),(.2,-4.3,pi/2.-.2,1.2),(.7,-4.4,pi/2.,1.75),(-2.9,-2.6,-.6,1.75),(-2.3,-3.1,2.4,1.3)):
        folk(q,u,v,level_in(q,u,v),a,h=h,r=r)
    for u,v in ((2.9,-3.4),(4.6,-1.6)):
        f = Plot(q,u,v,level_in(q,u,v))
        f.vertical(0,0,0,.72,.05,'Steel',n=4)
        f.vertical(0,0,.72,.78,.5,'Boat white',n=8)
        shade_of(f,0,0,.7,1.35,1.75,('f7b6c0','Cloth cream'))
        for a in (.4,2.6,4.5):
            f.block(.95*cos(a),.95*sin(a),.42,.38,.38,.06,'Bright timber')
            f.vertical(.95*cos(a),.95*sin(a),0,.4,.05,'Steel',n=3)
            guest(f,.95*cos(a),.95*sin(a),.46,a+pi,r=r)


def on_the_meadow():
    """Who spends the evening on the Elbe meadows: along the water, on the cycle path and on the grass."""
    r = Random(1896)
    b = city_parts()
    # Strollers on the path by the water, benches that look over at the old town.
    for x,a,n in ((-23.2,0,2),(-20.4,pi,1),(-16.9,0,3),(-3.4,pi,2),(-1.2,0,2),(1.3,pi,1),(3.6,0,2),(5.,0,1),(12.2,pi,2),(13.7,0,2),(16.6,0,1),(19.,pi,3),(21.8,0,2),(24.2,pi,1),(26.9,0,2)):
        d = shore(x)-1.8
        q = on_grass(b,x,d,heading(x,shore)+a)
        for i in range(n):
            folk(q,r.uniform(-.3,.3),.62*(i-(n-1)/2.),0,r.uniform(-.15,.15),h=1.25 if i==2 else 1.75,r=r)
    for x,seats in ((-21.7,(-.5,.2)),(-1.9,(-.6,0.,.55)),(2.5,(-.3,.35)),(14.8,(.1,)),(20.4,(-.55,-.05,.5)),(23.2,()),(25.6,(-.4,.3))):
        q = on_grass(b,x,shore(x)-2.65,heading(x,shore)+pi/2.)
        park_seat(q,0,0,0,0.)
        for e in seats:
            folk(q,0,e,.5,r.uniform(-.25,.25),'sit',r=r)
    # Some sit in the grass on the edge, their feet towards the river.
    for x,n in ((-24.6,2),(-9.6,2),(-.2,3),(4.2,2),(11.4,2),(17.8,2),(22.6,4),(28.3,2)):
        for i in range(n):
            u = x+.13*i
            d = shore(u)-1.02
            folk(on_grass(b,u,d,heading(u,shore)+pi/2.),0,0,.02,r.uniform(-.4,.4),'ground',r=r)
    # The cycle path: riders both ways, two children behind their mother, runners.
    for x,a,tone,coat in ((-21.2,0,'2c6096','e6ae3a'),(-3.2,0,'3f8068','c93f30'),(-2.55,0,'37476a','86acc2'),(3.1,pi,'e6ae3a','2c6096'),
                          (12.6,0,'c93f30','fbf7ec'),(16.2,pi,'2c6096','df7139'),(21.7,0,'3f8068','f6efe1'),(26.1,pi,'37476a','e6ae3a')):
        d = bikeway(x)+(.16 if a else -.16)
        if abs(course(x,d)[1])<1.6:
            continue
        bicycle(on_grass(b,x,d,heading(x,bikeway)+a),0,0,0,0.,tone,coat)
    for x,a in ((-17.6,0.),(-7.1,pi),(14.2,0.),(14.45,0.),(24.4,pi)):
        folk(on_grass(b,x,bikeway(x),heading(x,bikeway)+a),0,0,0,0.,hands=((.22,-.13,.66),(.02,.14,.6)),r=r)
    for x,d,a,n,tone,trim,extra in picnics:
        picnic(b,x,d,a,n,tone,trim,r,extra)
    for x,d,a in ((-1.6,-63.7,.5),(5.2,-64.6,2.4),(15.2,-61.7,.9),(22.9,-60.2,2.8),(10.2,-59.6,.3)):
        q = on_grass(b,x,d,a)
        lying(q,0,0,level_in(q,0,0)+.03,0.,r)
    # Badminton, a football game and dogs with their people.
    for x,d,a,h in ((-6.2,-65.1,.3,1.75),(-4.9,-64.8,3.4,1.75),(22.4,-63.6,.2,1.3),(23.1,-63.1,2.9,1.35),(23.4,-64.2,1.9,1.25),(24.,-63.5,3.6,1.75),(19.9,-62.2,.7,1.75),(9.3,-66.7,1.2,1.75)):
        folk(on_grass(b,x,d,a),0,0,0,0.,h=h,hands=((.3,-.1,.85),(.05,.15,.6)) if h>1.7 else None,r=r)
    bloom(on_grass(b,22.9,-63.7),0,0,.15,.15,'fbf7ec')
    for x,d,a,tone in ((20.5,-62.5,.4,'8a5a35'),(8.8,-66.4,2.2,'2b2723'),(-9.4,-67.2,1.,'d9c49b')):
        dog(on_grass(b,x,d,a),0,0,0,0.,tone)
    # The kite lies ready in the grass, its tail laid out, the children wait for the wind.
    q = on_grass(b,15.3,-56.3,.5,1.15)
    tilt = lambda u,v,lift: (u,v,level_in(q,u,v)+lift)
    for pts,m in ((((0,1.6),(-1.5,.3),(0,.1)),'c93f30'),(((0,1.6),(0,.1),(1.5,.3)),'f5c43b'),(((-1.5,.3),(0,-2.2),(0,.1)),'2c6096'),(((1.5,.3),(0,.1),(0,-2.2)),'3f8068')):
        q.face([tilt(u,v,.12 if u else .42) for u,v in pts],m)
    q.pipe([tilt(.25*sin(1.7*i),-2.2-.75*i,.06) for i in range(8)],.03,'fbf7ec')
    for i in range(1,7):
        u,v = .25*sin(1.7*i),-2.2-.75*i
        q.face([tilt(u-.3,v-.1,.1),tilt(u-.3,v+.14,.12),tilt(u+.3,v-.1,.12),tilt(u+.3,v+.14,.1)],('c93f30','f5c43b','2c6096')[i%3])
    for u,v,a,h in ((2.3,1.4,-2.4,1.3),(-2.2,.9,-.2,1.2),(4.6,2.2,-2.7,1.75),(5.1,1.3,-2.9,1.75)):
        folk(q,u,v,level_in(q,u,v),a,h=h,r=r)
    # Walkers on the two trodden ways, down to the lower meadow and across to the road.
    for d,a,n in ((-60.3,0,2),(-68.2,pi,1),(-73.6,0,2),(-84.,pi,2)):
        x = float(np.interp(-d,[-v[0] for v in descent],[v[1] for v in descent]))
        q = on_grass(b,x,d,a-2.2)
        for i in range(n):
            folk(q,0,.62*(i-(n-1)/2.),0,r.uniform(-.2,.2),r=r)
    flock(b,r)
    ice_cream(b,r)
    drawn(b,'Elbwiesen • Leben auf der Wiese')
    # A tram ride away: small saloons on the causeway, one of them open to the evening.
    b = city_parts()
    for t,v,tone,way,roof in ((62.4,-.3,'8fb7c4',0.,'f4efe4'),(69.8,.31,'e9dcb8',pi,'e9dcb8'),(83.6,-.3,'d9a08a',0.,'f4efe4')):
        x,d,a = street(t,v)
        little_car(Plot(b,x,d,high+.055,a+way,.212),tone,roof)
    drawn(b,'Kleine Zweitakter')


def road_lights():
    for i in range(2,23,2):
        for s in (-1,1):
            lamp(bridge.child(*road(55.391+1.721*i,.919*s)),.864,False,i%8==0)
    for i,x in enumerate((-21.,-17.,-2.7,3.4,12.8,17.,21.2,25.4)):
        lamp(city.child(x,shore(x)-2.35,bank_level(x,shore(x)-2.35)),.98,False,False)


def near_bank():
    """The Elbe meadows of the Neustadt side on a summer evening."""
    meadow_ground()
    road_lights()
    open_air_cinema()
    beer_garden()
    balloon()
    golden_rider()
    near_trees()
    hay_meadow()
    on_the_meadow()
    gravel_spit()
    landing_stage()
    on_the_river()


def launch(f,w,tone,house=False):
    """Varnished launches tied alongside the floating pontoon."""
    last = None
    for x,r,z in ((-.491,.103,.101),(-.263,.129,.089),(.119,.134,.09),
                  (.321,.107,.099),(.443,.061,.113),(.514,.003,.146)):
        section = [(w*x,w*r*u,w*h) for u,h in (
            (-.63,-.047),(-1.,.043),(-1.,z),(-.97,z+.014),
            (.97,z+.014),(1.,z),(1.,.043),(.63,-.047))]
        if last:
            for k,paint in enumerate(('Tar',tone,'Varnish','Deck','Varnish',tone,'Tar')):
                f.face([last[k],section[k],section[k+1],last[k+1]],paint)
        else:
            f.face(section,tone)
        last = section
    f.face(section[::-1],tone)
    if house:
        f.box(-.091*w,.0,.163*w,.557*w,.224*w,.121*w,'Cream paint')
        for s in (-1,1):
            g = f.child(d=.114*s*w,turn=180. if s>0 else .0)
            for k in range(5):
                panel(g,s*w*(.277-.093*k),.0,w*.174,.079*w,.074*w,
                      'Smoke glass' if k%2 else 'Boat windows')
        f.box(-.091*w,.0,.232*w,.617*w,.259*w,.033*w,'White paint')
        f.box(-.267,.0,.261*w,.121*w,.119*w,.049*w,'Lapis')
        f.tube((.311*w,.0,.101*w),(.277*w,.0,.381*w),.014,'Mast',n=6)
        flag(f.child(.277*w,.0,.377*w),.267,.131,('White paint','Pennant'))
    else:
        for j in (-1,0,1):
            f.box(j*.237*w,.0,.113*w,.071*w,.244*w,.041,'Mast')
        for i in (-1,1):
            f.tube((-.319*w,.036*i,.146*w),(.161*w,.096*i,.119*w),.014,'Tin',n=5)
    f.tube((.396*w,.0,.13*w),(.669*w,.234*w,.277),.011,'Cord',n=4)
    f.box(.669*w,.234*w,.251,.121,.077,.063,'Cast iron')


def landing():
    rng = Random(1837)
    f = city.child(-19.876,-2.911,name='Anleger')
    f.box(.0,.0,.061,8.771,.997,.194,'Wheel green')
    f.box(.0,.0,.166,8.876,1.089,.093,'Moulding')
    for j in range(8):
        f.box(.0,(j-3.5)*.131,.223,8.841,.116,.024,rng.choice(('Jetty','Oak','Mast')))
    for s in (-1,1):
        for x in (-4.217,-1.917,.817,3.997):
            f.tube((x,.477*s,-.367),(x,.477*s,.603),.046,'Walnut',n=6)
            f.tube((x,.477*s,.573),(x,.477*s,.646),.049,'Pale courses',n=6)
        g = f.child(3.537*s,.473,.244,turn=90.)
        g.beam((.0,.0,.0),(1.591,.0,.197),.069,.556,'Grey seams')
        for a in (-1,1):
            g.tube((.0,.237*a,.237),(1.587,.237*a,.431),.019,'White paint',n=5)
            for j in range(6):
                g.box(.311*j,.241*a,.113+.039*j,.024,.024,.236,'White paint')
        lamp(f.child(2.574*s,.341,.231),.686,False,True)
    f.box(-.376,.147,.439,2.137,.544,.449,'Butter')
    f.box(-.376,.147,.681,2.163,.641,.061,'Paddle trim')
    for j in range(7):
        p = f.child(-1.234+j*.291,-.137,.467)
        panel(p,.0,.0,.0,.236,.273,pane(rng,True))
    rail(f.child(.0,.451,.214),6.006,.223,16,'White paint','Paddle trim')
    for k in (-3.047,-2.171,1.076,1.536,2.018,3.196):
        visitor(f.child(k,-.211,.23,turn=rng.uniform(-90.,121.)),rng)
    launch(f.child(-2.67,-.953),2.799,'Sail',True)
    launch(f.child(.241,-.854),1.943,'Copper roof')
    launch(f.child(2.613,-.883),1.917,'White paint')


# The city behind the terrace: a flat basin by the river, then the slopes that climb towards the south.
town = bd.City('Dresden',1206,near=16.,far=94.,top=.421,level=high-.03,turn=-.26,shrink=.4,cell=(9.2,7.6),
               storey=.52,pitch=.4,street=.6,haze=(.03,.37),start=8.)
lens = town.lens
rising = np.polyfit((16.,24.,34.,46.,58.,70.,82.,94.),(.5042,.4837,.4636,.4487,.4386,.4312,.4253,.421),4)
town.base = lambda d: town.level if d<16. else min(town.level,lens.at(.0,np.polyval(rising,min(d,94.)),d)[1])


def meadow(d):
    """The city ends here. To the left the Elbe comes down from Pirna between its meadows."""
    return float(np.interp(d,(20.,24.,34.,46.,60.,80.,95.),(-60.,-36.,-28.,-25.5,-24.5,-24.,-23.4)))


def beyond(x,d):
    """Where the backdrop may build: behind the palaces of the terrace."""
    x0,d0 = x-origin[0],d-origin[1]
    return cs*d0-sn*x0>edge(cs*x0+sn*d0) and x>meadow(d)


def district(x,d):
    if ((x+16.)/9.5)**2+((d-55.)/8.)**2<1.:
        return 'park'                       # Großer Garten
    r = town.rng.random()
    if d<28.:
        return 'square' if r<.05 else 'old'
    if d<50.:
        blocks = .3 if x<-8. else .1
        return 'estate' if r<blocks else 'park' if r<blocks+.08 else 'quarter'
    if d<68.:
        return 'villas' if x<-15. else 'estate' if r<.2 else 'park' if r<.3 else 'quarter'
    if d<80.:
        return 'villas' if r<.46 else 'park' if r<.7 else 'estate' if r<.8 else 'field' if r<.9 else 'quarter'
    return 'villas' if r<.3 else 'copse' if r<.56 else 'field'


def town_hall():
    """Neues Rathaus: the clock tower with the golden man on its copper cap."""
    b = city_parts()
    wall,tone = bd.facade('dccba9',.36,.5,pane=(.46,.62),lit=.5),'d9c7a3'
    for x,y,w,l,h in ((.0,1.3,6.,3.,1.8),(-2.4,-.3,1.3,1.1,2.),(2.4,-.3,1.3,1.1,2.)):
        b.block(x,y,.5*h,w,l,h,wall)
        frieze(b,x,y,[(h,w+.2,l+.2),(h+.75,w-.9,.14)],'8d4a3a')
    b.block(.0,-.35,1.7,1.,1.,3.4,tone)
    for a in (.0,pi/2.):
        for u in (-.24,.0,.24):
            x,y = (u,-.86) if not a else (.51,u-.35)
            b.block(x,y,2.45,.11 if not a else .03,.03 if not a else .11,1.3,'smoke')
    b.block(.0,-.35,3.43,1.24,1.24,.14,'efe2c6')
    for x in (-.5,.5):
        for y in (-.85,.15):
            b.vertical(x,y,3.48,3.86,.12,tone,n=6)
            lathe(b,x,y,[(3.86,.16),(4.02,.1),(4.12,.02)],'copper',6)
    b.block(.0,-.35,3.84,.8,.8,.7,tone)
    b.tube((.0,-.74,3.84),(.0,-.78,3.84),.26,'2f3b46',n=12)
    b.tube((.39,-.35,3.84),(.43,-.35,3.84),.26,'2f3b46',n=12)
    b.block(.0,-.79,3.92,.035,.02,.22,'Gilt')
    b.block(.08,-.79,3.84,.18,.02,.035,'Gilt')
    b.block(.0,-.35,4.22,.96,.96,.09,'efe2c6')
    lathe(b,.0,-.35,[(4.26,.58),(4.46,.54),(4.66,.35),(4.78,.2)],'copper',8,pi/8.)
    b.vertical(.0,-.35,4.76,5.,.14,'efe2c6',n=6)
    lathe(b,.0,-.35,[(5.,.2),(5.08,.12),(5.12,.05)],'copper',8)
    b.vertical(.0,-.35,5.1,5.42,.065,'Gilt',.05,6)
    b.tube((.0,-.35,5.34),(.2,-.35,5.44),.03,'Gilt',n=4)
    return b


def main_station():
    """Hauptbahnhof: three vaults under white membranes and the glass dome of the entrance."""
    b = city_parts()
    for y,w,h,l in ((-1.9,1.5,1.,8.4),(.0,2.3,1.6,9.6),(1.9,1.5,1.,8.4)):
        arc = [(y+.5*w*cos(k*pi/8.),h*(.32+.68*sin(k*pi/8.))) for k in range(9)]
        n = round(l/.8)
        for i in range(n):
            for j,tone in ((.0,'f6f3ec'),(.84,'9aa5ab')):
                a,c = ((i+t)/n*l-.5*l for t in (j,.84 if not j else 1.))
                b.add([(x,v,z) for v,z in arc for x in (a,c)],[(2*k,2*k+1,2*k+3,2*k+2) for k in range(8)],tone)
        for s in (-1,1):
            b.face([(s*.5*l,v,z) for v,z in arc[::s]],'honey')
        b.block(.0,y,.16*h,l,w,.32*h,'dccba9')
    b.block(-2.5,-3.,.6,2.4,1.1,1.2,'dccba9')
    lathe(b,-2.5,-3.,[(1.2,.8),(1.45,.76),(1.7,.55),(1.86,.24),(1.9,.05)],'Academy glass',14)
    return b


def semper_opera():
    """The curved front with the panther chariot above its porch, and the tall house of the stage."""
    b = city_parts()
    wall = bd.facade('dcc193',.46,.86,pane=(.6,.74),lit=.6)
    for z0,z1,r in ((.0,1.72,2.9),(1.9,2.58,2.3)):
        lathe(b,.0,.0,[(z0,r),(z1,r)],wall,28)
        lathe(b,.0,.0,[(z1,r+.14),(z1+.17,r+.14)],'ead6ad',28)
    lathe(b,.0,.0,[(2.75,2.36),(3.05,1.2)],'7f8c94',28)
    b.block(.0,1.9,.95,7.4,2.5,1.9,wall)
    b.block(.0,1.9,1.98,7.6,2.7,.16,'ead6ad')
    b.block(.0,2.5,1.95,4.3,3.9,3.9,wall)
    frieze(b,.0,2.5,[(3.9,4.6,4.2),(4.6,.16,3.7)],'75838c')
    b.block(.0,-2.86,1.35,1.3,.6,2.7,'ead6ad')
    opening(b,.0,-3.17,.9,.8,1.5,.4,'bronze',8)
    for x in (-.36,-.12,.12,.36):
        b.block(x,-3.02,2.92,.1,.42,.26,'bronze')
        b.block(x,-3.24,3.1,.08,.1,.24,'bronze')
    b.block(.0,-2.6,2.98,.4,.3,.5,'bronze')
    return b


def crown_gate():
    """Kronentor, the gate of the Zwinger: the Polish crown on an onion of copper and gold."""
    b = city_parts()
    tone,trim = 'eddcb8','f7ecd3'
    wall = bd.facade(tone,.42,1.1,pane=(.56,.74),lit=.6)
    for s in (-1,1):
        b.block(s*3.4,.0,.55,5.,.7,1.1,wall)
        b.block(s*3.4,.0,1.17,5.1,.8,.12,trim)
        for i in range(6):
            b.block(s*(1.1+.9*i),-.3,1.36,.09,.09,.28,trim)
    for z,w,h in ((.95,1.6,1.9),(2.5,1.2,1.)):
        b.block(.0,.0,z,w,.72*w,h,tone)
        b.block(.0,.0,z+.5*h,w+.2,.72*w+.2,.13,trim)
        opening(b,.0,-.36*w-.01,z-.5*h,.5*w,.86*h,.25*w,'honey',8)
    crown = ((3.06,.62),(3.2,.74),(3.45,.78),(3.7,.64),(3.88,.4),(4.02,.26),(4.14,.24))
    lathe(b,.0,.0,crown,'3c6a5e',12)
    for k in range(6):
        a = k*pi/3.
        for (z,r),(q,t) in zip(crown,crown[1:]):
            b.tube(((r+.02)*sin(a),(r+.02)*cos(a),z),((t+.02)*sin(a),(t+.02)*cos(a),q),.045,'Gilt',n=4)
    lathe(b,.0,.0,[(4.12,.34),(4.24,.36),(4.42,.3),(4.52,.1),(4.7,.03)],'Gilt',10)
    return b


def garden_palace():
    """Palais im Großen Garten under its steep slate roof."""
    b = city_parts()
    wall = bd.facade('e4d2ad',.34,.42,pane=(.5,.64),lit=.4)
    for x,w,l in ((.0,1.5,1.),(-1.,.9,1.5),(1.,.9,1.5)):
        b.block(x,.0,.45,w,l,.9,wall)
        frieze(b,x,.0,[(.9,w+.14,l+.14),(1.4,.5*w,.4*l)],'5f6b75')
    return b


def russian_church():
    """The blue onions of the Russian church south of the station."""
    b = city_parts()
    b.block(.0,.0,.5,1.5,1.2,1.,'e9dcc2')
    b.block(-1.,.0,.75,.6,.6,1.5,'e9dcc2')
    for x,y,z,r in ((.0,.0,1.,.3),(-.5,-.4,1.,.18),(.5,-.4,1.,.18),(-.5,.4,1.,.18),(.5,.4,1.,.18),(-1.,.0,1.5,.24)):
        b.vertical(x,y,z,z+1.7*r,.74*r,'f3ead8',n=8)
        lathe(b,x,y,[(z+1.7*r,.8*r),(z+2.2*r,1.15*r),(z+2.8*r,.9*r),(z+3.5*r,.2*r),(z+4.2*r,.04*r)],'2f62a3',10)
    return b


def observatory():
    """Beyer-Bau of the university, with the dome of its old observatory."""
    b = city_parts()
    wall = bd.facade('b26a4d',.3,.42,pane=(.42,.6),lit=.45)
    b.block(.0,.0,.65,4.6,1.1,1.3,wall)
    frieze(b,.0,.0,[(1.3,4.8,1.3),(1.75,4.1,.15)],'7a4538')
    b.block(.9,-.2,1.25,.8,1.,2.5,wall)
    b.block(.9,-.2,2.54,.94,1.14,.1,'e2d2b2')
    lathe(b,.9,-.2,[(2.58,.4),(2.8,.38),(3.,.25),(3.08,.04)],'copper',10)
    return b


def power_station():
    b = city_parts()
    for x,y,w,l,h,tone in ((.0,.0,2.6,1.6,1.3,'c4cbd0'),(-1.9,.2,1.4,1.4,.8,'b6574a'),(1.9,.1,1.4,1.6,.9,'8fa0ab')):
        b.block(x,y,.5*h,w,l,h,tone)
        b.block(x,y,h+.04,w+.08,l+.08,.08,'e8e6df')
    return b


def blue_wonder(l=11.,h=1.8,w=.6,road=.56):
    """The bridge of Loschwitz: chords that swing down from two pylons, all in pale blue steel."""
    b = city_parts()
    tone,a = '6f9dc2',3.*l/11.
    def chord(x):
        s = abs(x)
        if s<a:
            return road+.26+(h-road-.26)*(s/a)**1.8
        return road+.06+(h-road-.06)*max(.0,1.-(s-a)/(.5*l-a))**1.4
    b.block(.0,.0,road-.05,l,w,.1,tone)
    b.block(.0,.0,road+.02,l,.76*w,.04,'9b9791')
    xs = [l*(i/22.-.5) for i in range(23)]
    for y in (-.5*w,.5*w):
        for p,q in zip(xs,xs[1:]):
            b.tube((p,y,chord(p)),(q,y,chord(q)),.045,tone,n=4)
            b.tube((q,y,road),(q,y,chord(q)),.02,tone,n=3)
            up,down = (p,q) if abs(p)>abs(q) and abs(p)<=a or abs(p)<abs(q) and abs(p)>=a-.01 else (q,p)
            b.tube((up,y,chord(up)),(down,y,road),.017,tone,n=3)
    for x in xs[1::3]:
        b.block(x,-.6*w,road+.14,.05,.05,.05,'Lamp glass')
    for x in (-a,a):
        for y in (-.5*w,.5*w):
            b.tube((x,y,road),(x,y,h+.12),.07,tone,.05,n=5)
        b.block(x,.0,h,.12,w,.1,tone)
        b.block(x,.0,.18,.6,1.3*w,.66,'c3ae8a')
    return b


def streets():
    """The rest of Dresden, with the towers that rise from its roofs."""
    town.avenue([(8.9,22.),(10.2,35.),(11.5,47.),(12.3,55.)],2.)               # Prager Straße
    town.avenue([(-17.5,20.),(-18.2,33.),(-18.6,45.)],1.8)
    town.avenue([(19.5,20.),(22.,35.),(25.5,52.),(30.,74.)],1.8)               # Budapester Straße
    x,d = town.spot(4.95,.4745)
    town.reserve(x-.9,d,5.6,4.4,-.1)
    town.put(town_hall(),*town.spot(-1.75,.4655),.12,name='Neues Rathaus',flood=.4,scale=1.13)
    town.put(main_station(),*town.spot(7.5,.4385),-.3,name='Hauptbahnhof',flood=.2)
    town.put(bd.skyscraper(2.1,.8,11.,style='slab',tone='ece7dc',podium=False),9.1,41.,-.11,name='Prager Zeile')
    for x,d in ((14.5,38.5),(15.1,43.5),(15.7,48.5)):
        town.put(bd.skyscraper(2.1,2.9,.8,style='slab',tone='f1eee6',podium=False),x,d,-.1)
    town.put(crown_gate(),27.,24.,-.3,name='Zwinger',flood=.4)
    town.put(semper_opera(),32.6,11.6,-1.3,name='Semperoper',flood=.35)
    town.put(bd.stadium(7.6,6.2,1.25,tone='d9d6cf',roof='f5f3ee'),*town.spot(-9.7,.4525),.3,
             name='Rudolf-Harbig-Stadion')
    town.put(garden_palace(),*town.spot(-11.8,.4415),.2,name='Palais im Großen Garten',flood=.3)
    town.put(bd.church(2.9,2,wall='sandstone',head='helm'),*town.spot(-4.7,.4315),.5,name='Christuskirche',flood=.2)
    town.put(bd.church(2.6,wall='sandstone',head='dome'),*town.spot(7.2,.4285),-.5,name='Lukaskirche',flood=.2)
    town.put(russian_church(),*town.spot(5.8,.4315),.3,name='Russische Kirche',flood=.2)
    town.put(observatory(),*town.spot(8.6,.4262),-.1,name='Universität',scale=.74)
    x,d = town.spot(18.4,.4305)
    town.put(power_station(),x,d,-.15,name='Kraftwerk Nossener Brücke')
    for u,steam in ((-1.1,.0),(.0,1.5),(1.1,.0)):
        town.put(bd.chimney(3.,steam=steam),x+u,d+1.4,name='Kraftwerk • Kamin')
    town.fill(district,walls=('f1dfb6','e8c58c','efe6d8','dfa98c','c9d3d2','e9d3bd','d9c49a','efe2c4'),
              roofs=('a8553f','8f4a3a','9c5f4b','5b616d','775248','6d6a70','b26a50'),roof=('hip','gable','mansard'),
              old=('hip','mansard','gable'),floors=(2,3,3,4),where=beyond,apron=.3,lit=.34,lamps=4,leafy=1.05,
              trees=('43602f','5d7a3c','36523a','78893f'),slabs=(4,5,5,6),paving='b3a493')
    town.stats()


def elbe_valley():
    """Far left: the Elbe on its way from Pirna, the Blue Wonder and the slopes of Loschwitz."""
    surface('Elbauen','86a057',.87,texture=('4c6a35',(.9,.8,1.),.02))
    surface('Elbkies','cbbd98',.8)
    haze(['Elbauen','Elbkies'],40.,100.,.3)
    def lay(name,rows,lift,mat):
        vs = [xyz(x,d,town.ground(x,d)+lift) for d,a,b in rows for x in (a,b)]
        return mesh(name,vs,[(k,k+1,k+3,k+2) for k in range(0,len(vs)-2,2)],mat)
    lay('Elbauen',[(d,-lens.reach(d)-2. if d<79. else -31.,meadow(d)+2.5) for d in range(20,96,3)],-.08,'Elbauen')
    river = [(d,float(np.interp(d,(30.,40.,50.,60.,70.,80.,95.),(-41.,-38.5,-36.,-33.7,-31.7,-29.8,-27.4))),
              float(np.interp(d,(30.,95.),(5.2,2.4)))) for d in range(30,96,5)]
    lay('Elbufer',[(d,x-w-.5,x+w+.5) for d,x,w in river],-.055,'Elbkies')
    lay('Elbe oberhalb',[(d,x-w,x+w) for d,x,w in river],-.03,'Fjord')
    bd.put(blue_wonder(),'Blaues Wunder',-33.,64.,town.ground(-33.,64.)-.25,.06,haze=.12)
    for k in range(30):
        d = town.rng.uniform(26.,78.)
        x = meadow(d)-abs(town.rng.gauss(.0,2.2))
        town.tree(x,d,town.rng.uniform(.34,.6)*town.size(d))
    slopes = bd.hills('Loschwitz',[(-34,2.),(-28,1.85),(-24,1.65),(-21,1.4),(-18.8,1.1),(-17.2,.72),(-15.8,.2),
                                   (-14.6,-.4),(-12,-1.5),(31,-4.)],
                      d=87.,foot=.4225,haze=.1,seed=8,woods=('3d5b3c','6d8449'),lights=(130,-25.,-15.8))
    bd.put(bd.tv_tower(2.1,pods=1,pod=.6,wide=1.8,tone='ece7dd'),'Fernsehturm',*slopes.crest(-19.5),haze=.08,
           paint=True)
    vines = city_parts()
    for left,n in ((-20.6,13),(-18.2,10)):
        for i in range(n):
            u = left+.11*i
            (a,t),(b,q) = (lens.see(*slopes.slope(u+lean,share)) for lean,share in ((.0,.34),(-.12,.7)))
            vines.add([(x,78.6,z) for x,z in (lens.at(v,top,78.6) for v,top in (
                (b-.028,q),(b+.028,q),(a+.028,t),(a-.028,t)))],[(0,1,2,3)],'a5b05a')
    bd.put(vines,'Weinberge',0,0,0,haze=.14,paint=True)


def skyline():
    """Gathered from some 130 degrees: Lilienstein and Königstein, the Hoher Schneeberg, then the long
    crest of the Ore Mountains with the cone of the Geisingberg, and the Windberg above Freital."""
    bd.mountains('Erzgebirge',[(-31,.25),(-14,.3),(-8,.45),(-5,.62),(-3,.72),(-1.8,.8),(-1.15,1.18),(-.6,.86),(1.5,.8),
                               (3.6,.86),(5.4,.98),(7,1.08),(9,1.12),(10.4,1.26),(12.2,1.18),(14.5,1.24),(17,1.42),
                               (19.4,1.3),(22,1.34),(26,1.1),(31,.9)],
                 d=202.,foot=.416,haze=.4,rugged=.34,treeline=1.6,seed=3,cover=('3f5864','62787c'),detail=.7)
    bd.mountains('Sächsische Schweiz',[(-31,.25),(-14.6,.2),(-13.9,.3),(-13.2,.52),(-13.05,.9),(-12.,.94),(-11.85,.54),
                                       (-11.3,.3),(-10.9,.42),(-10.75,.66),(-9.75,.62),(-9.6,.4),(-9.2,.3),(-8.9,.46),
                                       (-8.8,.8),(-8.3,.82),(-8.15,.5),(-7.8,.34),(-7.5,.46),(-7.4,.68),(-7.,.64),
                                       (-6.85,.44),(-6.5,.5),(-6.3,1.),(-5.3,.86),(-5.1,.5),(-4.8,.55),(-4.6,1.04),
                                       (-3.3,1.06),(-3.1,.6),(-2.4,.3),(-1.5,-.3),(31,-1.)],
                 d=192.,foot=.4165,haze=.34,rugged=.3,treeline=.44,seed=5,rock=('a2948a','75707a'),
                 cover=('4d6660','6f8068'),detail=.9)
    bd.hills('Osterzgebirge',[(-31,-.6),(-10,-.2),(-7,.24),(-4.6,.4),(-3.6,.7),(-2.8,.42),(0,.46),(3,.5),(5,.68),(6.8,.82),
                              (8.6,.6),(11.4,.62),(12.1,.96),(14.4,1.),(15.3,.66),(18,.8),(21,.98),(25,.8),(31,.6)],
             d=150.,foot=.4165,haze=.25,seed=12,woods=('375443','6a8057'),detail=.7)
    bd.hills('Südhöhe',[(-31,-.8),(-13,-.6),(-10.6,.1),(-8,.36),(-4.6,.5),(-1.5,.56),(1.6,.44),(4.6,.54),(7,.66),(10,.74),
                        (13,.62),(16.5,.7),(20,.76),(24,.66),(31,.5)],
             d=112.,foot=.4217,haze=.1,seed=15,woods=('3f6239','a3aa62'),lights=(330,-9.,23.),detail=.8)


group('10  •  Neumarkt')
nave()
bell_dome()
lantern()
group('11  •  Terrassenufer')
elbe()
river_walls()
excursions()
academy()
sekundogenitur()
promenade()
group('12  •  Altstadt')
kreuzkirche()
albertinum()
staendehaus()
hofkirche()
schloss()
old_town()
skyline()
elbe_valley()
streets()
group('13  •  Augustusbrücke')
crossing()
streetcar()
landing()
near_bank()
finish()

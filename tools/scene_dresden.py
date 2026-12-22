"""Dresden. From the Elbe embankment to the old stone bell above Neumarkt."""
from math import atan2, ceil, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from mathutils import noise

from city_districts import District
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments


pitch, distance, target = 10.897, 231.431, 4.83
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 467.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
origin, turn = (-.821,-.134), -5.417
cs, sn = cos(radians(turn)), sin(radians(turn))
city = Frame('Terrassenufer', *origin, .0, turn)
quay, high = .437, 1.467
church = city.child(3.317,9.171,high,17.43,name='Frauenkirche')


def world(x, d):
    return origin[0]+cs*x-sn*d, origin[1]+sn*x+cs*d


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
ashlar('Old blocks','8f7056','413933','625041',church,.086)
ashlar('Bähr sandstone','f9d9aa','d7ad79','c19a6f',church,.083)
ashlar('Reclaimed stone','ebc793','b78c65','ad865d',church,.083)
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
        x,d = (i-171)*.291,17.164-(538-j)*.259
        swell = .713*sin(.791*x+.519*d)+.617*cos(.913*x-.631*d)
        z = .0097*sin(1.076*x+3.781*d+swell)+.0061*cos(.947*x-5.894*d+.671*swell)
        z += .0036*sin(.694*x+9.418*d+swell)
        return xyz(x,d,z)
    grid_mesh('Elbe',342,538,ripple,'Fjord')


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
                p.light('Neumarkt',(1.211*s,-.476,.33),3.641,.217,'ffcd8c',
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
            f.light('Kuppel',radial(2.236,s,4.777),3.471,.333,'ffce83',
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


def river_walls():
    # The quay and the bastion end at the edge of the rear hillside.
    f = city.child(name='Road bed')
    far = 26.137
    f.face([(x,d,high) for x,d in (
        (-57.,1.503),(57.,1.503),(57.,(far-origin[1]-57.*sn)/cs),
        (-57.,(far-origin[1]+57.*sn)/cs))],'Pavement')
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


def steamer_hull(f):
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
                for i,tone in enumerate(('Hull red','Tar','Wheel green','White paint',
                                         'Varnish','Paddle trim','Gold leaf')):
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
    """A restored Elbe paddle steamer with a glazed saloon and awnings aft."""
    rng = Random(1879)
    f = city.child(.784,-3.453,.0,-1.376,name='Raddampfer')
    steamer_hull(f)
    f.box(-.261,.0,.321,8.17,1.044,.171,'Wheel green')
    for s in (-1,1):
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
        flag(f.child(x-.071,.0,z-.026),.397,.199,colors)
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
    bark = 'Lime tree' if birch else 'Trunk'
    lean = (rng.uniform(-.149,.172),rng.uniform(-.142,.186),h*.612)
    # The trunk stands on the bank. Its fork travels with the leaves so
    # that the dark, shaded twigs stay inside the canopy during a tilt.
    elbow = (.714*lean[0],.714*lean[1],h*.409)
    f.tube((.0,.0,-.117),elbow,h*.037,bark,h*.024,n=6)
    crown.tube(elbow,lean,h*.025,bark,h*.019,n=6)
    count = 15 if close else 9
    summer = rng.choice((0,0,1,1,2))
    start = rng.random()*2.*pi
    detail = Random(round(7637*h+151*r))
    for i in range(count):
        t = (i+.5)/count
        a = start+i*2.399
        radius = rng.uniform(.474,.841)*r*(1.-.617*t)
        x = lean[0]+radius*cos(a)
        d = lean[1]+radius*sin(a)
        z = h*(.504+.413*t)+rng.uniform(-.053,.054)
        size = rng.uniform(.431,.761)*r*(1.-.293*t)
        if t<.497:
            crown.tube(elbow,(x,d,z),.021*h,bark,.008*h,n=5)
        tone = min(6,summer+int(2.841*t)+rng.randint(0,2))
        mat = ('Birch' if birch else 'Lime')+' leaf %d'%tone
        crown.spray(x,d,z,.917*size,.836*size,.971*size,mat,rng,close=close)
        if close:
            for j in range(13):
                q = a+j*2.393
                p = (x+size*.714*cos(q),d+size*.693*sin(q),z+rng.uniform(-.141,.127))
                if j%3==0:
                    v = size*rng.uniform(.297,.516)
                    crown.lump(*p,v,v*.913,v*.826,mat,rng,n=5,bands=2)
                leaf(crown,p,rng.uniform(.091,.164),.043,q,rng.uniform(-.161,.106),mat)
            if r>.743:
                # Broken, sunlit edges on the crowns beside the tramway.
                for j in range(6):
                    q = a+2.399*j
                    phi = detail.uniform(-.491,1.267)
                    radius = .873*size*cos(phi)
                    p = (x+radius*cos(q),d+.89*radius*sin(q),z+.856*size*sin(phi))
                    shade = min(6,max(0,tone+detail.choice((-1,0,0,1))+int(phi>.371)))
                    paint = ('Birch' if birch else 'Lime')+' leaf %d'%shade
                    v = size*detail.uniform(.191,.394)
                    crown.lump(*p,v,.833*v,v,paint,detail,n=5,bands=2)
                    leaf(crown,p,.983*v,.414*v,q,.463*v,paint)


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
            if j%2==0:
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
            lamp(f.child(x-.184,-.693,quay),.673,x%3==0,abs(x)<18.)
    # Pale parasols and folding chairs to either side of the main stairs.
    for start,n,d,z in ((-6.946,5,.301,quay),(6.913,4,.4,quay),
                        (-4.268,4,2.659,high),(7.069,3,2.563,high),
                        (10.351,3,2.621,high),(-16.83,3,2.583,high)):
        for j in range(n):
            p = f.child(start+j*.983,d+rng.uniform(-.134,.141),z,turn=rng.uniform(-71.,71.))
            parasol(p,rng.choice(('Sail','Sail','Canvas','Butter')),.432,rng,j%2==0)
    rietschel(f.child(9.687,2.351,high))
    for x in (-21.,-17.747,-11.017,-8.347,-6.511,.813,4.876,9.133,13.17,17.13,19.81):
        lamp(f.child(x,1.883,high),.823,True,abs(x)<22.)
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
        linden(q,h,r,rng,True)
    for x,d,h in ((-19.419,.123,1.717),(-13.164,.017,1.541),(-8.71,.174,1.671),
                  (-1.662,.513,1.146),(5.371,.277,1.312),(11.177,.379,1.767),
                  (14.716,.43,1.234),(17.977,.061,1.761),(20.877,.333,1.339)):
        q = f.child(x,d,quay)
        q.box(.0,.0,.036,.381,.381,.091,'Granite')
        linden(q,h,h*.311,rng,True)


def elevation(py,d):
    """Convert a desired skyline elevation into the level of the distant land."""
    return target+(py*(distance+d*cos(angle))-focus*d*sin(angle))/(
        focus*cos(angle)+py*sin(angle))


def grade(x,d):
    start = 26.137
    t = min(1.,max(.0,(d-start)/36.))
    k = focus/(distance+start*cos(angle)-(high-target)*sin(angle))
    low = ((high-target)*cos(angle)+start*sin(angle))*k
    u = x*focus/(distance+d*cos(angle))
    p = 1.487+.251*sin(.547*u+.087*d)-.424*exp(-((u-2.13)*.279)**2)
    py = (1.-t)*low+t*p
    return elevation(py,d)+t*(.141*sin(.69*x+.917*d)+.123*cos(.71*x-.47*d))


def elbtal():
    """The city recedes into the hollow between the Elbe hills."""
    rng = Random(1206)
    for i,name,base,tone,d,level in (
            (0,'Elbtal','729064','405f3d',86.,3.066),
            (1,'Saxon ridge','6c8295','4f617a',127.,3.457),
            (2,'Sandstone hills','8a9dbe','717ca2',171.,3.881)):
        surface(name,base,.831,texture=(tone,(1.341,1.276,1.46),.077))
        haze([name],24.,d+14.,.439+.087*i)
        def fold(a,b):
            u = (a/483.-.5)*74.
            t = 1.-b/23.
            depth = d-21.*t+1.743*sin(u*.514+1.091*t)
            w = u+.41*sin(4.*t+u*.491)
            broad = .319*sin(.344*w+i*.81)+.311*cos(.79*w-i*1.617)
            dip = exp(-((u-1.91)*.257)**2)
            crag = .167*noise.fractal((w*1.916,3.231*t,4.273*i),.841,2.197,4)
            trees = .123*noise.noise((w*7.691,11.73*t,1.717*i))
            py = level-.941*dip+(broad+crag+trees)*(.381+.62*(1.-dip))-1.817*t-2.837*t*t
            z = elevation(py,depth)
            x = u*(distance+depth*cos(angle)-(z-target)*sin(angle))/focus
            return xyz(x,depth,z)
        grid_mesh('Valley • %s'%name,483,23,fold,name)
    def bank(i,j):
        x,d = (i-87)*.871,26.129+j*.941
        return xyz(x,d,grade(x,d))
    grid_mesh('Valley • Elbtal floor',174,84,bank,'Elbtal')
    far = Frame('Valley • Bürgergärten')
    for j in range(9):
        dist = 29.477+4.711*j
        block = District('Valley • Vorstadt %d'%j,1206+j,.304+j*.046)
        x = -59.441+rng.uniform(-1.814,1.771)
        while x<59.:
            w = rng.uniform(1.373,3.677)
            b = rng.uniform(1.474,2.394)
            u,d = x+.5*w,dist+rng.uniform(-.473,.563)
            x += w+rng.uniform(.391,1.117)
            z = grade(u,d)-.861
            h = rng.uniform(1.731,2.967)
            style = rng.choice(('hip','gable','gable','front'))
            wall = rng.choice(('cream','rose','ochre','sage','stone','white'))
            roof = rng.choice(('tile','redtile','tile','slate','zinc'))
            block.house(u,d,z,w,b,h,3,wall,roof,rng.uniform(-.244,.171),
                        style=style,rise=rng.uniform(.377,.761),bays=max(3,round(w*1.66)),
                        chimneys=rng.randint(0,1),dormers=j<3)
            if rng.random()<.713:
                p = far.child(x-.27,d,grade(x,d))
                for k in range(5):
                    a = k*2.399
                    r = rng.uniform(.394,.776)
                    p.lump(.46*cos(a),.46*sin(a),1.776-.187*k,r,r,r,
                           'Lime leaf %d'%rng.randint(1,5),rng,n=5)
        for u in (-52.13,-31.71,14.76,41.61):
            if j not in (2,6):
                continue
            q = u+rng.uniform(-6.133,5.913)
            z = grade(q,dist)
            block.lantern(q,dist,z,4.737,.799,'stone','copper',dome=j==2)
    town = District('Altstadt • Kleine Gassen',1694,.236)
    for j,start in enumerate((16.776,20.261,23.491)):
        x = -41.871
        while x<41.:
            w,b = rng.uniform(1.637,3.461),rng.uniform(1.437,2.291)
            u = x+.5*w
            v = start+rng.uniform(-.206,.233)
            x += w+rng.uniform(.176,.391)
            bx,d = world(u,v)
            if d>24.714 or (j==0 and -6.741<u<.417):
                continue
            h = rng.uniform(1.693,2.653)
            if abs(bx-3.47)<3.119 or abs(bx+7.314)<2.393:
                h -= .269
            a = rng.uniform(-.071,.076)
            wall = rng.choice(('cream','white','stone','rose','sandstone','ochre'))
            roof = rng.choice(('tile','tile','redtile','slate','zinc'))
            town.house(bx,d,high,w,b,h,4,wall,roof,radians(turn)+a,
                       style=rng.choice(('hip','gable','front')),bays=max(3,round(1.9*w)),
                       rise=rng.uniform(.453,.817),chimneys=rng.randint(0,1),dormers=True)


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
    """The darker Altmarkt clock tower appears behind the Academy."""
    f = city.child(-2.934,15.511,high,turn=7.9,name='Kreuzkirche')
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
            (-38.41,-22.68,5.68,3.721,3.491,5,True),(-37.07,-22.613,9.273,3.313,2.693,5,False),
            (-36.174,-7.031,12.271,3.121,2.477,11,False),(-6.787,.064,11.761,2.887,2.121,3,True),
            (.491,12.286,13.694,2.66,2.037,5,False),
            (6.751,12.99,7.399,2.773,2.573,3,True),(6.829,12.707,10.636,2.963,2.683,2,True),
            (21.841,34.38,13.566,3.419,2.164,5,False),(29.867,38.414,6.716,3.419,3.17,3,True)):
        xs = [a]+[a+(b-a)*i/count+rng.uniform(-.269,.266) for i in range(1,count)]+[b]
        for j,(u,v) in enumerate(zip(xs,xs[1:])):
            w = v-u-.111
            z = h+rng.uniform(-.494,.311)
            p = f.child((u+v)*.5,d+rng.uniform(-.131,.163))
            mat = rng.choice(tints)
            roof = rng.choice(tops)
            town_house(p,w,depth,z,max(3,round(w/.533)),mat,roof,rng,fine)
    for x,d,h,r in (
            (-35.21,3.113,2.817,.961),(-32.38,2.937,2.117,.771),
            (-30.061,2.131,2.733,1.169),(-26.317,2.831,1.641,.637),
            (-22.398,5.147,2.694,.917),(-21.027,3.103,2.411,.737),
            (-15.497,3.571,2.279,.819),(-14.779,3.633,1.981,.701),
            (-12.179,6.319,2.993,1.061),(-11.573,5.171,3.167,.944),
            (-11.579,7.881,3.496,1.014),(-10.711,10.131,3.314,.871),
            (-6.251,9.163,2.671,1.107),(-5.187,8.829,2.736,.843),
            (-2.979,8.377,2.426,.931),(.941,5.811,2.241,.813),
            (.351,9.393,1.936,.647),(6.119,8.396,2.771,.719),
            (8.371,5.741,1.981,.634),(13.317,5.241,2.171,.697),
            (13.421,8.853,2.641,1.014),(17.171,3.216,1.896,.737),
            (20.787,4.377,2.379,.849),(27.431,4.275,2.179,.719),
            (28.977,4.577,2.441,.912),(30.02,2.917,3.053,1.177),
            (32.717,3.197,2.717,.966),(34.927,2.697,2.447,.793),
            (33.496,4.269,2.796,.837)):
        linden(f.child(x,d),h,r,rng,True)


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


def arch_pier(g):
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
        lamp(p.child(d=.239*s,z=1.479),.838,False,s<0)


def crossing():
    rng = Random(1910)
    f = bridge
    t = .0
    for j,w in enumerate(spans):
        p = f.child(t)
        arch_pier(p)
        arch_span(p.child(.5*w),w,rng)
        t += w
    arch_pier(f.child(t))
    f.box(length+2.21,.0,.417,5.003,2.074,2.084,'Fortress wall')
    # The surface, kerbs, rails and overhead wires all follow the same alignment.
    g = f.child(name='Road bed')
    for i in range(-3,172):
        a,b = .69*i,.69*(i+1)
        for u,v,z,tone in (
                (-1.021,-.637,.0,'Pavement'),(-.643,.643,.0,'Ash grey'),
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
            visitor(f.child(*road(t+.227*j,.836*s),turn=rng.uniform(-134.,-57.)),rng)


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


def shore(x):
    return -49.781+.031*x+1.117*sin(.144*x-.013)+.573*cos(.472*x-.873)


def bank_level(x,d):
    t = max(.0,shore(x)-d)
    dist = abs(course(x,d)[1])
    drift = min(1.,max(.0,dist-1.357))
    # A raised stone abutment blends into the verge beneath the tramway.
    u = max(.0,min(1.,(t-1.713-.523*drift)/(1.196+1.593*drift)))
    h = .527+(high-.527)*u*u*(3.-2.*u)
    fade = min(1.,max(.0,(t-4.477)/2.121))
    return h+fade*drift*(.183*sin(.33*x+.417*d)+.077*cos(.63*x-.491*d))


def near_bank():
    rng = Random(1721)
    surface('Elbwiesen','91ae56',.849,texture=('45562c',(3.,6.,11.),.086))
    f = city.child(name='Königsufer')
    def turf(i,j):
        x = (i-112)*.526
        d = shore(x)-.569*(156-j)
        return city.p(x,d,bank_level(x,d))
    grid_mesh('Field',224,156,turf,'Elbwiesen')
    p = f.child(name='Road bed')
    promenade = f.child(name='Marble tiles • Königsufer')
    for j in range(224):
        xa,xb = (j-112)*.526,(j-111)*.526
        a,b = shore(xa),shore(xb)
        for i in range(2):
            z,t,tone = ((-.336,.511,'Quay wall'),(.511,.559,'Pale courses'))[i]
            f.face([(xb,b,z),(xa,a,z),(xa,a,t),(xb,b,t)],tone)
        f.face([(xa,a-.177,.557),(xb,b-.177,.557),(xb,b,.557),(xa,a,.557)],'Moulding')
        p.face([(xa,a-1.763,.557),(xb,b-1.763,.557),(xb,b-.674,.557),(xa,a-.674,.557)],
               'Pavement')
        if abs(course(xa,a-.657)[1])>1.1:
            for y in (.591,1.847):
                promenade.face([(xa,a-y-.044,.549),(xb,b-y-.044,.549),
                                  (xb,b-y+.044,.549),(xa,a-y+.044,.549)],'Pale courses')
    for j in range(20):
        x = (j-10)*3.514
        d = shore(x)
        if abs(course(x,d-.6)[1])<1.737:
            continue
        heading = atan2(shore(x+.31)-shore(x-.31),.62)
        q = f.child(x,d-.349,.543,turn=180.+heading*180./pi)
        bench(q)
        if not j%3:
            visitor(q.child(z=.073),rng,.203,True)
        if j%2:
            lamp(q.child(x=.631),.843,False,True)
    for j in range(47):
        x = rng.uniform(-29.,31.)
        d = shore(x)-rng.uniform(.743,1.714)
        if abs(course(x,d)[1])>1.789:
            visitor(f.child(x,d,.559,rng.choice((-86.,81.))),rng)
    # Groups of mature limes and young river birches frame the reflection.
    for j in range(121):
        d = rng.uniform(-106.731,-55.143)
        x = rng.uniform(-31.774,29.419)+.097*(-d-41.)
        if abs(world(x,d)[0])>29.:
            continue
        if abs(course(x,d)[1])<1.994 or d>shore(x)-4.137:
            continue
        h = rng.uniform(1.33,3.579)
        linden(f.child(x,d,bank_level(x,d)),h,h*rng.uniform(.314,.439),rng,True)
    for x in (-16.946,-14.371,-11.634,-4.817,-2.67,.544,3.136,5.263,13.071,16.831,19.273,22.734):
        d = shore(x)-rng.uniform(2.379,3.873)
        if abs(course(x,d)[1])>1.817:
            h = rng.uniform(1.867,3.371)
            linden(f.child(x,d,bank_level(x,d)),h,h*.363,rng,True)
    for i in range(23):
        p = 55.391+1.721*i
        for s in (-1,1):
            if i%2==1:
                u,v,_ = road(p,1.614*s)
                a = radians(-105.7)
                x,d = 23.116+u*cos(a)-v*sin(a),2.386+u*sin(a)+v*cos(a)
                linden(bridge.child(u,v,bank_level(x,d)),rng.uniform(1.917,2.817),.791,rng,True)
            elif i>1:
                lamp(bridge.child(*road(p,.919*s)),.864,False,i%4==0)
    g = f.child(name='Ground cover • Elbwiesen')
    for j in range(1734):
        x = rng.uniform(-27.,38.)
        d = rng.uniform(-97.,-51.)
        if abs(course(x,d)[1])<1.24 or d>shore(x)-2.074:
            continue
        z = bank_level(x,d)
        p = (x,d,z-.047)
        h = rng.uniform(.117,.29)
        a = rng.uniform(-pi,pi)
        for k in range(5):
            leaf(g,p,h*rng.uniform(.431,.917),h*.143,a+k*2.394,
                 h*rng.uniform(.336,1.063),'Lime leaf %d'%rng.randint(2,6))
        if not j%4:
            mat = rng.choice(('White lime','Canary','Canary','Lilac','Carnation'))
            for i in range(5):
                u,a = h*.63,2.395*i
                tip = (x+u*cos(a),d+u*sin(a),z+h)
                g.face([(x-.033,d,z-.031),(x+.031,d,z-.023),tip],'Birch leaf 4')
                g.lump(*tip,.039,.037,.051,mat,n=4,bands=2)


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
elbtal()
kreuzkirche()
albertinum()
staendehaus()
hofkirche()
schloss()
old_town()
group('13  •  Augustusbrücke')
crossing()
streetcar()
near_bank()
landing()
finish()

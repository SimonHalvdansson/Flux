"""Wuppertal. A Kaiserwagen excursion above the Wupper in Barmen."""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin, sqrt, tanh
from random import Random

from mathutils import noise

from city_districts import District
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments


pitch, distance, target = 13.871, 276.317, 8.919
angle = radians(pitch)
aim_camera(xyz(0.,-distance*cos(angle),target+distance*sin(angle)),pitch,467.)
sc['orbit_target'] = tuple(xyz(0.,0.,target))
origin, turn = (1.647,.147), -35.717
cs, sn = cos(radians(turn)), sin(radians(turn))
city = Frame('Barmen',*origin,.0,turn)
high, far, near = 2.467,43.137,-113.61
left, right = -14.817,16.233
banks = 10.431


def world(x,d):
    return origin[0]+cs*x-sn*d,origin[1]+sn*x+cs*d


def centerline(t,n=.0):
    """Station and normal offset on the railway, in metres.

    A straight central bay lets all eight wheelsets sit on the rail.
    The two neighbouring spans lead away on arcs tangent to the central one.
    River, railway, bridge feet and paved paths all follow the same curve.
    """
    joint = left if t<left else right if t>right else t
    delta = t-joint
    curve = -.0193 if delta<.0 else .0113
    b = min(radians(28.),delta*curve)
    span = b/curve
    u = joint+sin(b)/curve+(delta-span)*cos(b)-n*sin(b)
    v = (1.-cos(b))/curve+(delta-span)*sin(b)+n*cos(b)
    x,d = world(u,v)
    return x,d,turn+degrees(b)


def along(t,n=.0,z=.0,angle=.0,name='Ufer'):
    x,d,yaw = centerline(t,n)
    return Frame(name,x,d,z,yaw+angle)


def ashlar(name, warm, cool, mortar, frame, course, brick=False):
    """Align the courses with the walls, including the river walls."""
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


ashlar('Ufermauer','a7998a','65594c','4a403e',city,.253)
ashlar('Roter Ziegel','b55537','883124','daa381',city,.121,True)
ashlar('Pale brick','e5b480','c99666','aa7661',city,.119,True)
ashlar('Footing','c9bdad','948475','5c514a',city,.36)
ashlar('Theater stone','f4dfbc','cebfae','b0a290',city,.267)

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
        ('Rose','efac86','cc7459'), ('Seafoam','bbcdbe','89a293'), ('Celadon','a2bfa4','638771'),
        ('Empire cream','ffe6bf','f6d295'), ('Cream paint','fff3dd','e5ceb8'),
        ('Cafe brick','c37855','9a513c'), ('Shutter','534747','2a292e'),
        ('Cobble I','bab4ae','897e77'), ('Cobble II','b7aca6','7f7071'),
        ('Cobble III','c3b8b1','948883'), ('Pavement','c9bfb4','a69a8c'),
        ('Oak','9e653a','5b311e'), ('Mast','c18143','794424'),
        ('Walnut','723a23','321913'), ('Teak','bc885e','805332')):
    surface(name,tone,.698,texture=(shade,(11.,9.,17.),.021))

for name,tone,shade in (
        ('Carved stone','ffebc4','e0bf90'), ('Buff','edc99d','c79670'),
        ('Cornice','fcd7a7','cb996f'), ('Old stone','8b6d56','4a3d35'),
        ('Moulding','ffe5b9','d5a979'), ('Carving','f4cb94','ba915c'),
        ('Shadow','8e755a','5b4638'), ('Hollow','694e3d','302827'),
        ('Pitch','372b2b','20181c'), ('Rafter','6a3931','401b1b'),
        ('Russet tile','cf5738','96331c'), ('Dark tile','af503b','652126'),
        ('Baroque rose','edb6a3','cf7867'), ('Jade','93bfb4','5e997e'),
        ('Plane tree','685042','3a2f27'), ('Trunk','42312d','281e19')):
    surface(name,tone,.716,texture=(shade,(13.,12.,19.),.017))
surface('Green copper','387769',.423,.317,('19463f',(6.,8.,12.),.017))
surface('Copper seam','699c86',.387,.347)
surface('Gold leaf','ffb81e',.25,.531,glow=.631)
surface('Gilt','ffcb4d',.27,.574,glow=.416)
surface('Lapis','192233',.281,.268)
surface('Cast iron','302926',.433,.451)
surface('Tin','c8c8c2',.316,.531)
surface('Lamp glass','ffcf6b',.314,glow=6.661)
surface('Amber','ffad2a',.32,glow=3.19)
surface('Brass','f2bd55',.321,.618)
surface('Smoke glass','273746',.269,.467)
surface('Canvas','ffdda3',.619)
surface('Sail','f7ecd4',.527,glow=.087)
surface('White paint','fff9ea',.412)
surface('Black paint','14222e',.397)
surface('Bark','795338',.492,texture=('613e21',(11.,32.,7.),.013))
surface('Varnish','924925',.324,texture=('432012',(8.,19.,7.),.009))
surface('Cord','655342',.461)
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
        ('Plane',('1a361b','304f1e','4f691f','65802b','849338','a0b238','cacf4b')),
        ('Poplar',('263d29','3f5428','647631','80902a','98a337','b4c647','d2de74'))):
    leaves = []
    for i,tone in enumerate(tones):
        name = '%s leaf %d'%(family,i)
        crown = foliage(name,tone,(tones[max(0,i-2)],(4.91,5.37,4.84),.183))
        crown.node_tree.nodes['Bump'].inputs['Strength'].default_value = .571
        leaves.append(name)
    haze(leaves,11.,46.,.133)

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

surface('Elberfeld green','679889',.446,.326,('346356',(11.,8.,7.),.016))
surface('Girder edge','99c0a4',.391,.314,('668d84',(9.,13.,6.),.009))
surface('Web','387567',.469,.319,('204742',(5.,12.,11.),.018))
surface('Rail','48585b',.337,.543,('242f31',(5.,12.,16.),.011))
surface('Bolt','a0a693',.28,.681)
surface('Wheel','413a35',.413,.578,('211e1b',(11.,16.,7.),.009))
surface('Hub','7b6961',.341,.671)
surface('Brunswick','27483f',.381,.259)
surface('Wine enamel','931024',.319,.243,('5b0917',(11.,13.,3.),.002),glow=.096)
surface('Maroon trim','4e1320',.349,.391)
surface('Parchment','ffdb8d',.419,.173,glow=.116)
surface('Pinstripe','ffc769',.251,.417,glow=.317)
surface('Cab roof','493e39',.441,.367,('211f1f',(1.,11.,13.),.009))
surface('Curtain','691624',.531,glow=.107)
surface('Velvet','65101c',.617)
surface('Bergisch green','2d5f42',.639,texture=('10351f',(5.,8.,26.),.013))
surface('Bronze','96714c',.333,.613,('624124',(11.,5.,8.),.013))
surface('Waterline','463f31',.811,texture=('2a301a',(11.,12.,17.),.059))
surface('Old slate','697278',.634,texture=('3a404a',(14.,7.,11.),.039))
surface('Cupola ribs','8ea59c',.364,.441)
surface('Blue slate','526173',.516,.2,('282c3e',(11.,8.,11.),.016))
surface('Panelling','e1c489',.573,texture=('b08b5b',(20.,17.,4.),.009))
surface('Park grass','8b9c43',.889,texture=('425d21',(8.31,7.61,9.113),.033))
surface('Alley gravel','d5b797',.817,texture=('b08e6d',(19.,18.,3.),.017))

for i,(name,tint,shade,gain) in enumerate((
        ('Crown glass','ffac3f','5f402e',1.927),('Oak glass','ffbb57','302937',.991),
        ('Cab glass','ffc367','203544',.334),('Balcony glass','ffce67','34434c',1.71))):
    mat = surface(name,shade,.289,.171,('2d2828',(1.7,2.,6.),.001))
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        scale = {'dawn':.647,'day':.147,'evening':.839,'dusk':1.164,'night':1.214}[phase]
        key(bs.inputs['Emission Strength'],'default_value',gain*scale,frame)
haze(panes+['Empire cream','Grey seams','Butter','Golden ochre','Lemon','Pale blue',
            'Seafoam','Cafe brick','Cream paint','Pale brick','Roter Ziegel','Old slate',
            'Theater stone','Blue slate','Clay','Maroon','Rose','Pavement'],12.,41.,.269)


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


def paver(f,x,d,z,width,depth,mat):
    f.face([(x+width*i*.5,d+depth*j*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def body(f,outline,z0,z1,mat):
    n = len(outline)
    pts = [(x,d,z) for z in (z0,z1) for x,d in outline]
    fs = [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    fs.extend((tuple(reversed(range(n))),tuple(range(n,2*n))))
    f.shape(pts,fs,mat)


def rafter(name,a,b,height,width,tone):
    """Square section in the vertical plane joining a to b."""
    x,y = b[0]-a[0], b[1]-a[1]
    p = Frame(name,a[0],a[1],a[2],degrees(atan2(y,x)))
    p.beam((.0,.0,.0),(hypot(x,y),.0,b[2]-a[2]),height,width,tone)


def truss(t0,t1,detail=True):
    """Hollow triangular frame. The running rails form the outer chords."""
    name = 'Schwebebahn • Fahrbrücken'
    half = (t1-t0)/24.
    def chord(t,n,z):
        x,d,_ = centerline(t,n)
        return x,d,z
    def bar(a,b,h,w,mat):
        rafter(name,chord(*a),chord(*b),h,w,mat)
    def crest(t):
        return 12.117+2.318*min(1.,(t-t0)/(half*3.),(t1-t)/(half*3.))
    for i in range(24):
        a,b = t0+i*half,t0+(i+1)*half
        h,k = crest(a),crest(b)
        bar((a,.0,11.671),(b,.0,11.671),.239,.237,'Web')
        bar((a,.0,h),(b,.0,k),.21,.234,'Girder edge')
        if i%2:
            bar((a,.0,11.69),(b,.0,k),.179,.16,'Elberfeld green')
        else:
            bar((a,.0,h),(b,.0,11.69),.179,.16,'Elberfeld green')
        if i%2==0:
            bar((a,.0,11.661),(a,.0,h),.113,.14,'Web')
        for s in (-1,1):
            r = s*2.
            for z,height,width,mat in ((11.619,.058,.209,'Girder edge'),
                                      (11.754,.307,.101,'Web'),(11.909,.063,.211,'Girder edge'),
                                      (11.972,.069,.117,'Rail')):
                bar((a,r,z),(b,r,z),height,width,mat)
            if i%2:
                bar((a,r,11.723),(b,.0,11.723),.113,.147,'Web')
            else:
                bar((a,.0,11.723),(b,r,11.723),.113,.147,'Web')
                bar((a,.0,11.738),(a,r,11.738),.123,.21,'Elberfeld green')
                bar((a,.0,h),(a,r-.217*s,11.76),.139,.171,'Girder edge')
                q = along(a,r,11.736,name=name)
                q.box(.0,.0,.0,.313,.171,.323,'Elberfeld green')
                if detail:
                    for x in (-.084,.084):
                        for z in (-.079,.079):
                            q.tube((x,s*.049,z),(x,s*.133,z),.029,'Bolt',n=5)
            rail = s*.576
            bar((a,rail,h),(b,rail,k),.137,.144,'Elberfeld green')
            if i%2==0:
                bar((a,rail,h),(a,.0,h),.094,.111,'Girder edge')
                bar((a,rail,h),(b,.0,k),.087,.116,'Web')
            else:
                bar((a,.0,h),(b,rail,k),.087,.116,'Web')
            if detail:
                bar((a,r-.213*s,11.477),(b,r-.213*s,11.477),.074,.094,'Cab roof')
                if i%4==0:
                    q = along(a,r-.213*s,11.437,name=name)
                    q.box(.0,.0,.121,.107,.107,.247,'Rail')
                    q.tube((.0,.0,.061),(.0,.0,.157),.141,'Porcelain',n=7)


def support(t,detail=True):
    """Splayed legs meet above the swept envelope, with pivot shoes on stone piers."""
    f = along(t,angle=90.,name='Schwebebahn • Portale')
    for s in (-1,1):
        q = f.child(9.017*s)
        for z,w,d,h,mat in ((.314,2.496,2.874,1.647,'Footing'),
                            (1.133,2.591,2.963,.231,'Pale courses'),
                            (1.476,2.217,2.573,.533,'Footing'),
                            (1.76,2.187,2.684,.213,'Limestone'),
                            (1.919,1.539,1.789,.126,'Rail'),
                            (2.071,1.213,1.477,.237,'Web')):
            q.box(.0,.0,z,w,d,h,mat)
        q.tube((.0,-.711,2.261),(.0,.716,2.261),.261,'Rail',n=10)
        q.tube((.0,-.771,2.261),(.0,-.617,2.261),.196,'Bolt',n=9)
        for x in (-.611,.611):
            for d in (-.671,.671):
                q.tube((x,d,1.936),(x,d,2.139),.097,'Wheel',n=6)
        def leg(i):
            u = i/10.
            return (9.017-5.913*u)*s,2.251+11.891*u,.314+.423*min(1.,4.*u)-.166*u
        for i in range(10):
            x,z,w = leg(i)
            x1,z1,w1 = leg(i+1)
            for side in (-1,1):
                a,b = x+w*side,z+.434*w*side*s
                u,v = x1+w1*side,z1+.434*w1*side*s
                f.beam((a,.0,b),(u,.0,v),.131,.836,'Elberfeld green')
                f.beam((a,-.394,b),(u,-.394,v),.197,.137,'Girder edge')
                f.beam((a,.361,b),(u,.361,v),.143,.16,'Girder edge')
                if i%2==0 and side>0:
                    f.beam((a,.0,b),(x-w*side,.0,z-.434*w*side*s),
                           .137,.66,'Web')
                if detail:
                    f.tube((a,-.397,b),(a,-.499,b),.041,'Bolt',n=5)
            u = -1 if i%2 else 1
            for d in (-.361,.361):
                f.beam((x+w*u,d,z+.434*w*u*s),
                       (x1-w1*u,d,z1-.434*w1*u*s),.157,.124,'Elberfeld green')
        a,z,_ = leg(10)
        f.beam((a,.0,z),(.0,.0,14.863),.481,.893,'Elberfeld green')
        f.beam((a,-.461,z+.214),(.0,-.461,15.071),.16,.131,'Girder edge')
        for x in (.437,1.117,2.117,2.797,3.571):
            f.tube((s*x,-.381,14.881-.25*x),(s*x,-.569,14.881-.25*x),.067,'Rail',n=6)
        f.tube((3.163*s,-.419,14.101),(3.163*s,-.499,14.101),.491,'Web',n=8)
        f.tube((3.163*s,-.467,14.101),(3.163*s,-.57,14.101),.237,'Bolt',n=8)
        f.beam((3.167*s,.0,14.023),(.443*s,.0,12.163),.196,.467,'Web')
    f.box(.0,.0,13.441,.817,.914,2.961,'Elberfeld green')
    for s in (-1,1):
        f.box(.0,.496*s,13.414,.971,.171,2.793,'Girder edge')
        for z in (12.661,13.717,14.237):
            f.tube((.0,.516*s,z),(.0,.627*s,z),.076,'Rail',n=6)
    f.box(.0,.0,12.093,1.141,1.337,.261,'Rail')
    f.tube((.0,.0,11.523),(.0,.0,12.043),.351,'Web',n=8)
    if detail:
        f.light('Brückenleuchte',(.0,.0,11.167),12.67,.641,'ffe691')
        f.tube((.0,.0,11.386),(.0,.0,11.543),.244,'Lamp glass',n=8)


def railway():
    posts = (-72.379,-43.811,left,right,45.613,75.316)
    for t0,t1 in zip(posts,posts[1:]):
        truss(t0,t1,t0>=-44. and t1<46.)
    for t in posts[1:-1]:
        support(t,abs(t)<42.)
    # Cross-light from the riverside. Keep the steelwork blue against the brass car trim.
    for t in (-25.61,-9.771,3.417,17.731,31.613):
        p = along(t)
        p.light('Wupper • Streiflicht',(-1.681,-6.763,13.291),71.714,4.107,
                '96dfff',(.0,-.144,12.71))


def bogie(f):
    """Two 900 mm flanged wheels on the rail, 1.10 m apart, inside a C yoke."""
    for s in (-1,1):
        x = .55*s
        axle = f.child(x,.0,.455)
        for d,r,w,mat in ((.0,.45,.171,'Wheel'),(.094,.486,.043,'Rail'),
                          (-.096,.484,.041,'Hub'),(-.13,.403,.057,'Wheel'),
                          (-.172,.271,.064,'Hub'),(-.191,.181,.073,'Wheel'),
                          (-.237,.117,.641,'Rail'),(-.454,.137,.111,'Hub'),
                          (-.496,.077,.114,'Bolt')):
            axle.tube((.0,d-w*.5,.0),(.0,d+w*.5,.0),r,mat,n=16 if r>.3 else 9)
        for j in range(8):
            a = j*pi*.25
            u,v = .316*sin(a),.316*cos(a)
            axle.tube((u,-.139,v),(u,-.207,v),.039,'Hub',n=5)
    f.box(.0,-.33,.713,1.733,.131,.113,'Hub')
    f.box(.0,-.338,.469,1.669,.173,.207,'Rail')
    f.box(.0,-.337,.119,1.784,.149,.151,'Wheel')
    for s in (-1,1):
        f.beam((.643*s,-.334,.723),(.814*s,-.334,.119),.094,.131,'Rail')
        f.beam((.0,-.339,-.14),(.597*s,-.334,.434),.139,.147,'Hub')
        f.beam((.0,-.339,.111),(.853*s,-.341,-.613),.087,.096,'Hub')
    for i in range(8):
        z = .296-.099*i
        f.tube((.0,-.19,z),(.0,-.178,z+.064),.163,'Wheel',n=8)
    f.box(.0,-.334,-.041,.251,.227,1.214,'Rail')
    f.box(.0,-.161,-.59,1.817,.563,.119,'Wheel')
    f.box(.0,.0,-.836,1.309,.784,.239,'Rail')
    f.tube((.0,-.493,-.591),(.0,.316,-.591),.146,'Brass',n=10)
    for j in (-1,1):
        p = f.child(j*.621)
        p.box(.0,.0,-.709,.091,.473,.276,'Hub')
        p.tube((.0,-.404,-.61),(.0,-.273,-.61),.066,'Tin',n=6)


def numerals(f,car):
    # Hand-painted enamel figures, read from either side of the hanging car.
    f.box(.0,-.036,.0,.661,.063,.469,'Maroon trim')
    path = ((.114,.161),(-.107,.161),(-.103,.021),(.063,.024),
            (.109,-.034),(.104,-.099),(.061,-.154),(-.061,-.157),(-.11,-.104))
    if car==22:
        path = ((-.099,.093),(-.031,.149),(.051,.147),(.11,.091),(.099,.053),
                (-.113,-.151),(.111,-.151))
    for dx in ((.0,) if car==5 else (-.146,.146)):
        f.line([(x+dx,-.079,z) for x,z in path],.026,'Pinstripe',n=5)
    for s in (-1,1):
        f.tube((s*.31,-.067,.0),(s*.31,-.094,.0),.029,'Brass',n=6)


def window(f,w,glass,rng,salon=True):
    """The salon windows have fanlights, curtains and a fleck of gold in each corner."""
    f.box(.0,-.019,.0,w,.057,1.044,'Varnish')
    panel(f,.0,-.061,.0,w-.089,.927,glass)
    panel(f,.0,-.079,.297,w-.041,.053,'Walnut')
    panel(f,.0,-.087,.349,w-.139,.044,'Pinstripe')
    for s in (-1,1):
        f.box(s*(w*.5-.021),-.059,.0,.026,.061,1.073,'Brass')
    if salon:
        for s in (-1,1):
            f.face([(s*(w*.5-.209),-.096,.261),(s*(w*.5-.039),-.096,.267),
                    (s*(w*.5-.034),-.096,-.447),(s*(w*.5-.153),-.096,-.447),
                    (s*(w*.5-.089),-.096,-.193)][::(-s)],'Curtain')
        if rng.random()<.61:
            x = rng.uniform(-.146,.149)
            f.lump(x,-.087,-.394,.147,.041,.087,'Maroon trim',n=7)
            f.lump(x,-.09,-.271,.083,.029,.101,'Wheel',n=7)
        f.lump(.0,-.101,.409,.046,.031,.041,'Lamp glass',n=6,bands=2)


def coach(train,car):
    rng = Random(3107+car)
    f = train.child(5.95 if car==5 else -5.95,-2.,8.5,name='Kaiserwagen • %d'%car)
    outline = [(-5.179,-1.05),(5.179,-1.05),(5.725,-.651),(5.725,.651),
               (5.179,1.05),(-5.179,1.05),(-5.725,.651),(-5.725,-.651)]
    for low,top,scale,mat in (
            (.0,.113,.96,'Wheel'),(.094,.167,1.007,'Maroon trim'),
            (.153,.961,1.,'Wine enamel'),(.196,.237,1.011,'Pinstripe'),
            (.897,.981,1.017,'Brass'),(.976,2.139,1.,'Parchment'),
            (2.123,2.287,1.,'Wine enamel'),(2.217,2.253,1.006,'Pinstripe'),
            (2.283,2.369,1.014,'Cab roof')):
        body(f,[(scale*x,scale*d) for x,d in outline],low,top,mat)
    for s in (-1,1):
        p = f.child(turn=90.*(s+1)).child(d=-1.061)
        p.box(.0,-.041,2.141,10.414,.16,.061,'Pinstripe')
        p.box(.0,-.054,.927,10.437,.17,.054,'Parchment')
        for j in range(8):
            g = p.child((j-3.5)*.973)
            window(g.child(z=1.553),.891,rng.choice(('Oak glass','Crown glass',
                                                      'Cab glass','Crown glass')),rng)
            panel(g,.0,-.017,.569,.849,.541,'Pinstripe')
            panel(g,.0,-.031,.569,.801,.481,'Wine enamel')
            for t in (-1,1):
                g.lump(t*.379,-.056,.761,.031,.021,.031,'Pinstripe',n=5,bands=2)
        for t in (-1,1):
            q = p.child(t*4.491)
            q.box(.0,-.021,1.163,1.107,.101,2.066,'Walnut')
            for j in (-1,1):
                v = q.child(j*.257,-.073)
                v.box(.0,-.007,1.137,.489,.057,2.014,'Wine enamel')
                window(v.child(d=-.037,z=1.553),.39,'Cab glass',rng,False)
                panel(v,.0,-.057,.574,.376,.617,'Pinstripe')
                panel(v,.0,-.074,.574,.33,.569,'Wine enamel')
                v.tube((j*.144,-.103,.771),(j*.144,-.103,1.091),.027,'Brass',n=6)
            q.box(.0,-.131,.143,1.213,.394,.094,'Rail')
            q.box(.0,-.123,2.126,1.237,.321,.091,'Maroon trim')
            for j in (-1,1):
                q.tube((j*.589,-.19,.471),(j*.589,-.19,1.861),.024,'Brass',n=6)
        numerals(p.child(d=-.044,z=.553),car)
        for x in (-3.947,-1.921,.0,1.921,3.947):
            p.box(x,-.041,1.537,.047,.077,1.093,'Parchment')
    # Glazed bevels, cab lights and the short coupling between the two saloons.
    for i in (1,2,3,5,6,7):
        a,b = outline[i],outline[(i+1)%len(outline)]
        theta = degrees(atan2(b[1]-a[1],b[0]-a[0]))
        p = f.child(.5*(a[0]+b[0]),.5*(a[1]+b[1]),turn=theta)
        if i in (2,6):
            window(p.child(z=1.551),1.167,'Cab glass',rng,False)
            p.box(.0,-.109,1.553,.051,.05,1.031,'Walnut')
            p.box(.0,-.11,2.147,1.396,.187,.097,'Maroon trim')
            p.box(.0,-.123,.117,1.52,.174,.199,'Wheel')
            if (car==5)==(i==2):
                for s in (-1,1):
                    p.tube((.473*s,-.011,.467),(.473*s,-.161,.467),
                           .103,'Lamp glass' if car==5 else 'Scarlet',n=10)
                if car==5:
                    for r,d,mat in ((.176,-.107,'Brass'),(.137,-.167,'Lamp glass')):
                        p.tube((.0,.0,.673),(.0,d,.673),r,mat,n=12)
                    p.light('Scheinwerfer',(.0,-.243,.639),4.71,.191,'fff0af',(.0,-1.941,.0))
                else:
                    numerals(p.child(z=.521),car)
            else:
                p.box(.0,-.193,.361,.421,.143,.173,'Rail')
        else:
            window(p.child(z=1.553),.594,'Cab glass',rng,False)
            panel(p,.0,-.019,.564,.531,.527,'Pinstripe')
            panel(p,.0,-.031,.564,.486,.477,'Wine enamel')
    for u in (-4.,4.):
        bogie(f.child(u,.0,3.5))
    f.box(.0,.0,2.413,10.934,1.754,.131,'Cab roof')
    f.box(.0,.0,2.469,7.637,1.341,.196,'Varnish')
    f.box(.0,.0,2.587,7.944,1.489,.074,'Cab roof')
    for i in range(24):
        x = (i-11.5)*.304
        for s in (-1,1):
            f.box(x,s*.671,2.521,.267,.043,.084,'Brass')
    for i in range(5):
        g = f.child((i-2)*1.343)
        g.tube((.0,.0,2.604),(.0,.0,2.739),.163,'Wheel',.181,n=7)
        g.tube((.0,.0,2.711),(.0,.0,2.799),.239,'Hub',.126,n=7)


def kaiserwagen():
    train = city.child(x=-.489)
    coach(train,5)
    coach(train,22)
    for x in (-5.95,5.95):
        train.light('Abendfahrt',(x+1.767,-8.631,7.261),69.317,3.417,'ffd492',
                    (x,-3.054,9.171))
    f = train.child(.0,-2.,8.861,name='Kupplung')
    for s in (-1,1):
        f.tube((-.259,.421*s,.0),(.259,.421*s,.0),.069,'Rail',n=8)
        f.line([(-.237,.319*s,.417),(.0,.311*s,.264),(.237,.313*s,.417)],
               .033,'Cab roof',n=5)


def wupper():
    tree = material('Fjord').node_tree
    cold,warm = tree.nodes['Color Ramp'].color_ramp.elements
    cold.color,warm.color = color('194455'),color('54756d')
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = .131
    bs.inputs['Metallic'].default_value = .239
    tree.nodes['Bump'].inputs['Distance'].default_value = .017
    def ripple(i,j):
        t,n = (i-257)*.279,(j-51)*.226
        x,d,_ = centerline(t,n)
        swell = .736*sin(.714*t+.719*n)+.613*cos(.819*t-.71*n)
        z = .0173*sin(2.77*t+.891*n+swell)+.0117*cos(4.87*t-.741*n+.791*swell)
        z += .0061*sin(8.421*t+.319*n+swell)
        return xyz(x,d,z)
    grid_mesh('Wupper',514,102,ripple,'Fjord')


def tuffi():
    """A little sandstone elephant in the current below the suspension
    railway. Place the stone between the piers in the view from the park."""
    surface('Tuffi • sandstone','c6ad91',.79,texture=('837566',(4.,4.,7.),.021))
    surface('Tuffi • ochre','a88b6f',.81,texture=('735c48',(4.,4.,6.),.017))
    surface('Kehrwasser','bddad4',.39)
    stone,shadow = 'Tuffi • sandstone','Tuffi • ochre'
    f = along(-3.51,.94,angle=16.,name='Wupper • Tuffistein')
    f.lump(.0,.0,.002,1.93,1.012,.22,'Waterline',n=14,bands=4)
    f.lump(-.27,.0,.917,1.28,.787,.936,stone,n=14,bands=8)
    f.lump(.847,.0,1.41,.782,.698,.809,stone,n=14,bands=8)
    for s in (-1,1):
        # Wide feet, carved ears with a fold at the rim, recessed eyes.
        for x in (-.98,.627):
            f.tube((x,s*.431,.027),(x+.036,s*.388,1.021),.326,stone,.377,n=9)
            f.lump(x+.041,s*.434,.133,.349,.368,.213,shadow,n=9,bands=4)
        f.lump(.577,s*.61,1.377,.478,.242,.566,shadow,n=10,bands=6)
        f.lump(.642,s*.654,1.431,.426,.238,.497,stone,n=10,bands=6)
        f.lump(1.323,s*.523,1.58,.077,.041,.07,'Bronze',n=7,bands=4)
        f.line([(1.21,s*.523,1.687),(1.314,s*.498,1.722),(1.411,s*.417,1.69)],.048,stone,n=5)
    trunk = [(1.317,.0,1.344,.328),(1.471,.0,.972,.256),(1.567,-.017,.683,.202),
             (1.789,-.051,.583,.171),(2.018,-.058,.728,.141),(2.103,-.067,1.019,.126)]
    for p,q in zip(trunk,trunk[1:]):
        f.tube(p[:3],q[:3],p[3],stone,q[3],n=9)
        f.lump(*p[:3],p[3],p[3],p[3],stone,n=9,bands=5)
    f.line([(-1.167,.0,1.368),(-1.58,-.217,.943),(-1.663,-.297,.533)],.072,stone,n=6)
    # Current split at the stone and short white crescents downstream.
    r = Random(1950)
    for i in range(41):
        side = r.choice((-1,1))
        a = r.uniform(-2.35,1.971)
        w = r.uniform(.19,1.08)
        radius = r.uniform(.85,1.51)
        points = []
        for j in range(7):
            x = a+w*j/6
            d = side*(radius+.124*sin(x*2.+radius)-.337*max(.0,x-1.)**2)
            points.append((x,d,.014+.012*cos(j*.7)))
        f.line(points,r.uniform(.009,.027),'Kehrwasser',n=3)
    f.light('Tuffi • Strahler',(1.383,-2.813,1.793),26.41,.637,'ffcc89',(.3,.0,1.11))


def bank_point(t,n,z):
    x,d,_ = centerline(t,n)
    return x,d,z


def apron():
    """Paving reaches under the last houses. The river walls follow the bend."""
    for sign,name in ((-1,'Road bed'),(1,'Towpath')):
        steps = 76 if sign<0 else 39
        def vertex(i,j):
            x,d,_ = centerline(i-71,banks*sign)
            fade = j/steps
            z = ((1.-fade)*near+fade*d if sign<0 else (1.-fade)*d+fade*far)
            return xyz(x,z,high)
        grid_mesh(name,142,steps,vertex,'Cobble II')
        f = Frame('Schwemmland')
        for n in range(-71,71):
            for top,base,inset,mat in ((.334,-.493,.0,'Waterline'),(2.31,.331,.0,'Ufermauer'),
                                       (high,2.294,-.144,'Limestone')):
                y = sign*(banks+inset)
                a,b = n,n+1
                f.face([bank_point(a,y,base),bank_point(b,y,base),
                        bank_point(b,y,top),bank_point(a,y,top)][::sign],mat)
                if inset:
                    for z,s in ((base,-1),(top,1)):
                        f.face([bank_point(a,y,z),bank_point(b,y,z),
                                bank_point(b,banks*sign,z),bank_point(a,banks*sign,z)][::(s*sign)],mat)


def opera_sign(f):
    # Small individual metal letters around the projecting lintel.
    strokes = {
        'O': (((0,1),(1,0),(4,0),(5,1),(5,7),(4,8),(1,8),(0,7),(0,1)),),
        'P': (((0,0),(0,8),(4,8),(5,7),(5,5),(4,4),(0,4)),),
        'E': (((5,8),(0,8),(0,0),(5,0)),((0,4),(4,4))),
        'R': (((0,0),(0,8),(4,8),(5,7),(5,5),(4,4),(0,4)),((2,4),(5,0))),
        'N': (((0,0),(0,8),(5,0),(5,8)),),
        'H': (((0,0),(0,8)),((5,0),(5,8)),((0,4),(5,4))),
        'A': (((0,0),(2,8),(3,8),(5,0)),((1,3),(4,3))),
        'U': (((0,8),(0,1),(1,0),(4,0),(5,1),(5,8)),),
        'S': (((5,7),(4,8),(1,8),(0,7),(0,5),(1,4),(4,4),(5,3),(5,1),(4,0),(1,0),(0,1)),)
    }
    for i,c in enumerate('OPERNHAUS'):
        p = spoke(f,5.531,(i-4)*.114)
        for stroke in strokes[c]:
            points = [((x-2.5)*.079,-.037,z*.076) for x,z in stroke]
            for a,b in zip(points,points[1:]):
                p.beam(a,b,.081,.071,'Brunswick')


def chandelier(f):
    """The foyer is deep enough to see the chandelier between the mullions."""
    f.tube((.0,.0,1.746),(.0,.0,-.877),.053,'Brass',n=9)
    for z,r,count in ((.277,1.021,19),(-.314,.729,13),(-.836,.397,9)):
        for j in range(count):
            p = spoke(f,r,j*2.*pi/count,z)
            p.tube((.0,.0,.0),(.0,r,.361),.029,'Brass',n=5)
            p.tube((.0,.0,.071),(.0,.0,-.261),.041,'Lamp glass',.087,n=5)
            p.lump(.0,.0,-.373,.046,.053,.124,'Lamp glass',n=5,bands=2)
        f.tube((.0,.0,z),(.0,.0,z+.071),r,'Gilt',n=count)
    f.light('Foyer',(.0,-.34,.11),54.7,1.271,'ffb950')


def opernhaus():
    """Rounded projection of the glass foyer and the stair towers flanking it."""
    f = city.child(-10.613,23.342,high,51.134,name='Opernhaus')
    rng = Random(140)
    f.box(.0,5.186,5.171,16.276,10.373,10.337,'Theater stone')
    for z,w,b,h,mat in ((.681,16.374,10.571,1.33,'Granite'),
                      (1.331,16.541,10.634,.184,'Limestone'),
                      (4.319,16.413,10.471,.271,'Pale courses'),
                      (9.873,16.43,10.584,.23,'Limestone'),
                      (10.289,16.713,10.878,.279,'Pale courses'),
                      (10.513,16.793,10.956,.164,'Blue slate')):
        f.box(.0,5.186,z,w,b,h,mat)
    hip(f.child(.0,5.186,10.551),16.34,10.571,1.211,'Blue slate')
    f.box(.0,7.463,11.274,10.041,4.771,.843,'Old slate')
    f.box(.0,7.463,11.741,10.227,4.934,.136,'Lead')
    for i in range(17):
        f.box((i-8)*.583,5.064,11.509,.373,.094,.253,'Smoke glass')
    for s in (-1,1):
        q = f.child(6.619*s,-.516)
        q.box(.0,.391,5.36,2.961,1.616,10.629,'Theater stone')
        q.box(.0,.233,10.697,3.194,1.443,.284,'Limestone')
        q.box(.0,.221,10.857,3.231,1.519,.117,'Blue slate')
        for z in (1.097,4.013,8.871):
            p = q.child(.0,-.466,z)
            p.box(.0,.0,.0,1.78,.117,1.637,'Sandstone')
            panel(p,.0,-.079,.0,1.539,1.479,pane(rng))
            for i in (-1,0,1):
                panel(p,.391*i,-.116,.0,.051,1.481,'Moulding')
            p.box(.0,-.167,-.832,1.901,.317,.139,'Limestone')
        for k in (-1,1):
            q.box(1.124*k,-.471,5.08,.076,.127,7.417,'Brass')
            q.box(1.124*k,-.503,4.959,.063,.113,3.709,'Lamp glass')
        q.light('Fassade',(-.361,-1.511,6.73),31.617,.791,'ffc064',(.0,.0,9.376))
        # Silkscreened banners on the stone piers, a sun and two moving ribbons.
        p = q.child(d=-.457,z=5.91)
        p.box(.0,.0,.0,1.877,.071,3.411,'Brass')
        panel(p,.0,-.053,.0,1.74,3.27,'Velvet' if s<0 else 'Lapis')
        p.tube((-.19*s,-.047,.611),(-.19*s,-.081,.611),.451,'Amber',n=14)
        for i in range(2):
            def point(j,w=.0):
                return .597*cos(.29*j+i)+w,-.104-.01*i,-1.471+j*.119
            for j in range(20):
                p.face([point(j),point(j,.171),point(j+1,.171),point(j+1)],
                       'Sail' if i==0 else 'Scarlet')
        g = f.child(8.167*s,5.281,turn=90.*s)
        for i in range(6):
            q = g.child((i-2.5)*1.536)
            for z in (1.776,4.297,7.653):
                p = q.child(z=z)
                p.box(.0,.0,.0,.971,.114,1.733,'Sandstone')
                panel(p,.0,-.084,.0,.834,1.527,pane(rng))
                p.box(.0,-.099,.0,.087,.077,1.547,'Carved stone')
                p.box(.0,-.073,-.824,1.137,.224,.141,'Pale courses')
    # Splayed stair across the full entrance, centred on the lower wind lobby.
    c = f.child(d=1.039)
    for i in range(7):
        r = 6.613-.207*i
        profile(c,[(.143*i,r),(.143*i+.16,r)],'Limestone' if i%2 else 'Pale courses',
                n=42,closed=True)
    for z,h,r,mat in ((1.01,2.744,4.389,'Cab glass'),(3.751,.241,5.317,'Pale courses'),
                      (3.86,.291,5.513,'Theater stone'),(4.143,.146,5.679,'Limestone'),
                      (4.281,.237,5.319,'Pale courses'),(9.86,.169,5.457,'Limestone'),
                      (10.021,.993,5.487,'Theater stone'),(11.007,.209,5.613,'Pale courses'),
                      (11.189,.117,5.651,'Blue slate')):
        profile(c,[(z,r),(z+h,r)],mat,n=48,closed=True)
    for i in range(-6,7):
        p = spoke(c,4.393,i*.191)
        p.box(.0,-.043,2.391,.811,.076,2.716,'Brunswick')
        panel(p,.0,-.106,2.393,.711,2.617,pane(rng,True))
        p.box(.334,-.169,1.916,.043,.157,.887,'Brass')
        p.box(.0,-.127,3.13,.837,.11,.069,'Walnut')
    c.box(.0,-1.146,7.186,9.517,.537,5.651,'Oak')
    c.box(.0,-1.451,6.92,8.579,.171,4.126,'Varnish')
    for j in range(-6,7):
        panel(c,.621*j,-1.566,7.149,.417,3.783,pane(rng,True))
    chandelier(c.child(.0,-3.346,8.297))
    for i in range(-5,6):
        a = i*.247
        p = spoke(c,5.199,a)
        for z in (4.931,5.467,8.911,9.641):
            p.box(.0,.0,z,1.327,.147,.069,'Brunswick')
        for x in (-.341,.341):
            p.box(x,.0,7.211,.041,.079,5.36,'Brunswick')
        for z in (4.719,9.403):
            panel(p,.0,.041,z,1.181,.337,'Crown glass')
        if abs(i)>1:
            panel(p,.0,.071,7.19,1.201,4.439,'Balcony glass' if i%3 else 'Oak glass')
            for j in (-1,1):
                panel(p,.137*j,.039,7.173,.021,4.443,'Brass')
    for i in range(-6,6):
        p = spoke(c,5.196,(i+.5)*.247)
        p.tube((.0,.0,4.327),(.0,.0,9.931),.141,'Theater stone',n=10)
        for z in (4.517,9.747):
            p.tube((.0,.0,z-.097),(.0,.0,z+.097),.181,'Limestone',n=9)
        if i%2:
            p.light('Foyer wall',(.0,-1.117,5.616),11.724,.947,'ffbe5d',(.0,.0,8.197))
    opera_sign(c.child(z=10.257))
    # Crimson theatre banners on the outer columns of the round foyer.
    for i in (-4,-3,3,4):
        p = spoke(c,5.51,(i+.5)*.247)
        p.tube((-.57,.0,9.36),(.57,.0,9.36),.045,'Gilt',n=6)
        for j in range(10):
            def tab(u,t):
                return (u+.11*t,.061*sin(6.*u+t*8.)-.14*t,9.33-3.58*t+.39*t*abs(u))
            p.face([tab(-.455,j/10),tab(.455,j/10),tab(.455,(j+1)/10),tab(-.455,(j+1)/10)],
                   'Gilt' if j in (1,8) else 'Wine enamel')
        p.light('Opernfahne',(.0,-1.374,8.411),4.91,.31,'ffda97',(.0,.0,7.331))
    for i in (-1,0,1):
        q = spoke(c,5.517,i*.371,10.517)
        q.light('Foyer • Gesims',(.0,-2.117,-.461),17.797,.711,'ffd794',(.0,.0,.0))
    profile(c,[(11.279,5.596),(11.719,4.291),(11.957,2.731),(12.017,.271)],
            'Blue slate',44,closed=True)
    for i in range(15):
        p = spoke(c,.0,(i-7)*.221)
        p.line([(.0,-5.603,11.291),(.0,-4.291,11.731),(.0,-2.731,11.977),
                (.0,-.191,12.041)],.051,'Cupola ribs',n=5)


def elevation(py,d):
    return target+(py*(distance+d*cos(angle))-focus*d*sin(angle))/(
        focus*cos(angle)+py*sin(angle))


def fold(u,t,i):
    """Layers of forest and little villas on the hills above Barmen."""
    p = u+.837*cos(.481*u+3.31*t)
    dip = .763*exp(-((u-3.731)*.193)**2)
    undulation = .61*sin(.347*p+.571*i)+.389*cos(.71*p+.719*i)+.21*sin(p*1.297-1.176*i)
    forest = noise.fractal((u*1.361,t*6.191,i*3.859),.781,2.137,4)
    tips = noise.fractal((u*8.693,t*23.39,i*11.371),.627,2.107,3)
    west = .991*exp(-((p+14.27-i)*.179)**2)
    east = 1.027*exp(-((p-12.931-1.151*i)*.184)**2)
    y = (6.316,7.771,8.671)[i]+undulation+west+east-dip
    if i==2:
        y -= .797*exp(-((u+2.374)*.519)**2)
    y += (.327-.066*i)*forest+.116*tips
    y -= 1.476*t+4.791*t*t
    d = (94.11,121.341,146.711)[i]-26.017*t+sin(.371*u+7.931*t)
    z = elevation(y,d)
    return u*(distance+d*cos(angle)-(z-target)*sin(angle))/focus,d,z


def woodlot(f,rng,r):
    tone = rng.choice(('Plane','Plane','Poplar'))
    hue = rng.choice((1,1,2,2,3,3,4))
    for j in range(7):
        a = j*2.399
        u = r*sqrt(j/8.)
        q = r*rng.uniform(.391,.751)
        v = 1.213-.119*j+rng.uniform(-.191,.24)
        mat = '%s leaf %d'%(tone,min(6,max(0,hue+rng.choice((-1,0,0,1))+(j<2))))
        f.lump(u*cos(a),u*sin(a),r*v,q,q*.87,q*1.139,mat,rng,n=5)


def bergisches_land():
    rng = Random(1892)
    trees = Frame('Valley • Siepen')
    tones = (('Barmer Anlagen','647239','233526'),('Scharpenacken','5a7650','1f3132'),
             ('Bergisches Land','486f70','414456'))
    for i,(name,light,shade) in enumerate(tones):
        surface(name,light,.867,texture=(shade,(1.61,1.993,1.829),.083))
        haze([name],21.,(98.,127.,151.)[i],.174+.176*i)
        def ridge(j,k):
            return xyz(*fold((j-424)*.0841,1.-k/31.,i))
        ob = grid_mesh('Valley • '+name,848,31,ridge,name)
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
        if i==2:
            continue
        suburb = District('Valley • Villen %d'%i,2631+i,.204+.136*i)
        for j in range(644-241*i):
            u,t = rng.uniform(-31.,31.),rng.uniform(.0,.853-.133*i)
            size = rng.uniform(.537,1.067)-.241*i
            x,d,z = fold(u,t,i)
            woodlot(trees.child(x,d,z-.431*size),rng,size)
        for j in range(117-49*i):
            u = rng.uniform(-30.,30.)
            t = rng.uniform(.063,.883-.186*i)
            if .0<u<8.31 and t<.19:
                continue
            scale = rng.uniform(.763,1.149)-.241*i
            x,d,z = fold(u,t,i)
            h = rng.uniform(1.937,2.914)*scale
            w,b = rng.uniform(1.917,3.261)*scale,rng.uniform(1.614,2.237)*scale
            wall = rng.choice(('sandstone','cream','ochre','rose','white','stone'))
            roof = rng.choice(('slate','zinc','slate','tile','slate'))
            suburb.house(x,d,z-.926*scale,w,b,h,3,wall,roof,rng.uniform(-.671,.279),
                         style=rng.choice(('front','hip','gable')),rise=.553*scale,
                         bays=4,chimneys=1,dormers=not i)
    for u,t in ((-8.081,.331),(-19.767,.461),(16.657,.379)):
        x,d,z = fold(u,t,0)
        town = District('Valley • Kirchtürme',round(3317+u*17),.347)
        town.house(x+.536,d+.271,z-1.161,3.517,2.611,2.737,2,'stone','slate',
                   radians(-19.),style='front',rise=1.113,bays=4,chimneys=0)
        town.lantern(x-.48,d-.773,z-.86,5.873,1.043,'brick','slate',rot=radians(-19.))


def terraces():
    def ground(x,d):
        k = min(1.,(d-far)/22.8)
        lo = ((high-target)*cos(angle)+far*sin(angle))*focus/(
            distance+far*cos(angle)-(high-target)*sin(angle))
        v = 3.63+.47*cos(.139*x-.178*d)+.27*sin(.344*x+.19*d)
        return elevation(lo*(1.-k)+v*k,d)-.027
    def vertex(i,j):
        x,d = (i-56)*1.331,far-.019+1.631*j
        return xyz(x,d,ground(x,d))
    grid_mesh('Valley • Gärten',112,24,vertex,'Barmer Anlagen')
    f = Frame('Valley • Laubbäume')
    rng = Random(214)
    for j in range(6):
        town = District('Valley • Oberbarmen %d'%j,1711+j,.166+.041*j)
        x = -61.317
        while x<61.7:
            w,b = rng.uniform(3.376,6.071),rng.uniform(2.961,4.281)
            u,d = x+.5*w,far+3.631+j*5.411+rng.uniform(-.494,.618)
            z = ground(u,d)-.951
            gap = rng.uniform(.341,1.617)
            x += w+gap
            if rng.random()>.197:
                tone = rng.choice(('stone','cream','brick','sandstone','ochre','white'))
                roof = rng.choice(('slate','zinc','tile','slate','redtile','slate'))
                h = rng.uniform(3.437,6.174)-j*.146
                town.house(u,d,z,w,b,h,3 if h<4.8 else 4,tone,roof,rng.uniform(-.294,.213),
                           style=rng.choice(('gable','hip','front')),rise=rng.uniform(.73,1.318),
                           bays=max(3,round(w*1.151)),chimneys=rng.randint(0,2),dormers=j<3)
            if gap>.916 or rng.random()<.439:
                xx = x-.531*gap
                woodlot(f.child(xx,d-.64*b,ground(xx,d-.64*b)-.39),rng,rng.uniform(1.49,2.49))


def horizon():
    bergisches_land()
    terraces()


def casement(f,w,h,glass,detail=False,open_shutters=False):
    f.box(.0,-.014,.0,w+.137,.114,h+.156,'Limestone')
    panel(f,.0,-.084,.0,w,h,glass)
    panel(f,.0,-.107,.0,.056,h,'White paint')
    bars = (-.27,.0,.267) if detail else (.136,)
    for t in bars:
        panel(f,.0,-.119,h*t,w,.037 if detail else .061,'White paint')
    f.box(.0,-.091,-h*.5-.077,w+.237,.211,.093,'Pale courses')
    if open_shutters:
        for s in (-1,1):
            p = f.child((.714*w+.103)*s)
            p.box(.0,-.051,.0,.387*w,.081,h+.113,'Bergisch green')
            for a in (-.364,.364):
                panel(p,.0,-.119,a*h,.374*w,.057,'Brunswick')


def geranium(f,rng):
    f.box(.0,-.157,.014,.739,.197,.171,'Dark tile')
    f.box(.0,-.184,.127,.811,.236,.117,'Moss')
    for j in range(11):
        p = rng.uniform(-.361,.361),rng.uniform(-.314,-.164),rng.uniform(.129,.227)
        f.lump(*p,.097,.073,.089,rng.choice(('Berries','Carnation','Sail','Scarlet')),
               rng,n=5,bands=2)


def mansard(f,w,b,h,roof,rng,grand=False):
    """Folded slate skirt with little pedimented dormers beneath the shallower upper pitch."""
    s = 1.251 if grand else .891
    levels = ((.0,-.067),(.143,.0),(1.219,.414),(1.311,.444),(1.966,1.241))
    for j,((t,q),(u,r)) in enumerate(zip(levels,levels[1:])):
        def corners(z,x):
            return [(a*(w*.5-x*s),k*(b*.5-.849*x*s),h+z*s) for a,k in
                    ((-1,-1),(1,-1),(1,1),(-1,1))]
        fs = [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
        if j==len(levels)-2:
            fs.append((4,5,6,7))
        f.shape(corners(t,q)+corners(u,r),fs,'Tin sheet' if j==2 else roof)
    for i in range(round(w/.293)):
        x = (i+.5)*.293-w*.5
        if abs(x)>w*.5-.619:
            continue
        f.tube((x,-.5*b-.09,h),(x,-.5*b+.347*s,h+1.279*s),.019,'Grey seams',n=4)
    count = max(2,round(w/1.737))
    for i in range(count):
        x = ((i+.5)/count-.5)*(w-.817)
        if grand and abs(x)<1.814:
            continue
        p = f.child(x,-b*.5+.141,h+.073)
        p.box(.0,.193,.543*s,.791,.744,1.071*s,'Lead')
        p.prism([(-.414,.963*s),(.414,.963*s),(.0,1.293*s)],-.197,.749,'Old slate')
        casement(p.child(d=-.176,z=.539*s),.469,.694*s,pane(rng),grand)
        for v in (-1,1):
            p.beam((v*.433,-.18,.987*s),(.0,-.18,1.316*s),.081,.207,'Zinc')
    for j in (-1,1):
        p = f.child(j*w*.276,.161,h+1.734*s)
        p.box(.0,.0,.24,.427,.361,1.013,'Roter Ziegel')
        p.box(.0,.0,.713,.573,.414,.114,'Mica')
        p.box(.0,.0,.771,.437,.289,.05,'Tar')


def engelshaus():
    f = along(6.991,20.881,high,name='Engels-Haus')
    w,b = 12.177,5.611
    rng = Random(1775)
    f.box(.0,.0,.546,w+.097,b+.157,1.106,'Footing')
    f.box(.0,.0,3.591,w,b,5.164,'Old slate')
    for z,a,h,mat in ((1.044,.171,.114,'Pale courses'),(3.593,.116,.119,'White paint'),
                      (5.893,.236,.17,'Limestone'),(6.101,.373,.261,'Carved stone')):
        f.box(.0,.0,z,w+a,b+a,h,mat)
    for j in (-1,1):
        for x in (-1,1):
            f.box(x*(w*.5-.08),j*(b*.5-.047),3.631,.207,.201,4.991,'White paint')
    for face in range(4):
        side = bool(face%2)
        span,depth = (b,w) if side else (w,b)
        count = 3 if side else 7
        q = f.child(turn=90.*face).child(d=-.5*depth)
        for i in range(count):
            x = span*.983*((i+.5)/count-.5)
            for j in (0,1):
                if face==0 and j==0 and abs(x)<.11:
                    continue
                p = q.child(x,.0,2.314+2.414*j)
                casement(p,.733,1.479,pane(rng),True,True)
                if face==0 and j==0 and i%2==0:
                    geranium(p.child(z=-.829),rng)
            if abs(x)>1.2:
                panel(q,x,-.036,.63,.63,.419,'Hollow')
                panel(q,x,-.05,.63,.049,.417,'Zinc')
    mansard(f,w,b,6.144,'Blue slate',rng,True)
    g = f.child(d=-b*.5)
    g.box(.0,.144,6.887,2.981,.557,1.741,'Old slate')
    g.prism([(-1.651,7.66),(1.651,7.66),(.0,8.781)],-.147,3.287,'Old slate')
    for s in (-1,1):
        g.beam((1.747*s,-.187,7.683),(.0,-.187,8.917),.173,.221,'White paint')
        casement(g.child(.51*s,-.147,6.887),.574,1.017,pane(rng,True),True)
    g.box(.0,-.159,7.641,3.397,.247,.134,'White paint')
    g.tube((.0,-.139,8.106),(.0,-.24,8.106),.249,'Parchment',n=10)
    g.tube((.0,-.239,8.106),(.0,-.259,8.106),.147,'Lapis',n=10)
    for i in range(7):
        g.box(.0,-1.617+i*.23,.076+i*.137,2.197,.691,.161,'Limestone')
    for s in (-1,1):
        g.tube((.98*s,-1.656,.651),(.98*s,-.317,1.446),.049,'Cast iron',n=6)
        for i in range(7):
            g.tube((.98*s,-1.641+.214*i,.1+.137*i),
                   (.98*s,-1.641+.214*i,.671+.134*i),.023,'Cast iron',n=5)
    g.box(.0,-.051,2.099,1.523,.174,2.273,'White paint')
    g.box(.0,-.171,1.819,1.214,.123,1.743,'Bergisch green')
    arch(g.child(d=-.171,z=2.677),1.313,.193,.417,.087,'White paint',panes[4])
    for x in (-.329,.329):
        g.box(x,-.237,1.839,.481,.114,1.339,'Brunswick')
        g.lump(.307*x,-.316,1.71,.049,.051,.047,'Gilt',n=6)
    g.light('Freitreppe',(.0,-1.397,1.416),13.991,.487,'ffbf6f',(.0,.0,2.781))


residences = (
    (-56.,17.,5.9,5.1,6.1,'Seafoam','Blue slate'),
    (-49.8,17.,5.65,5.5,7.1,'Pale brick','Maroon'),
    (-43.9,17.1,5.4,5.4,5.3,'Cold lime','Grey seams'),
    (-38.3,17.3,5.3,4.7,6.7,'Roter Ziegel','Blue slate'),
    (-33.4,17.7,5.96,5.1,6.9,'Butter','Maroon'),
    (-28.4,18.4,6.34,5.7,6.13,'Baroque rose','Grey seams'),
    (-23.1,17.92,6.72,4.97,5.86,'Pale blue','Blue slate'),
    (17.9,18.7,5.7,5.5,7.4,'Baroque rose','Grey seams'),
    (25.377,18.11,5.1,5.17,6.1,'White lime','Maroon'),
    (33.091,18.736,5.94,5.36,5.94,'Pale brick','Blue slate'),
    (41.98,18.25,6.67,5.88,7.41,'Roter Ziegel','Old slate'),
    (-46.,-19.2,6.17,5.2,6.34,'Roter Ziegel','Grey seams'),
    (-36.,-19.5,5.97,5.2,5.99,'White lime','Old slate'),
    (-24.,-20.1,6.63,4.97,5.71,'Rose','Dark tile'),
    (-12.691,-20.7,6.411,5.293,4.761,'Seafoam','Lead'),
    (30.771,-20.3,7.177,6.111,6.731,'Pale brick','Blue slate'),
    (37.341,-20.07,7.833,5.412,7.616,'Cold lime','Grey seams'),
    (44.211,-20.51,7.947,5.617,6.177,'Cafe brick','Lead'),
)


def townhouse(f,w,b,h,wall,roof,style,rng):
    """Wupper frontage. Stucco banding, small bay windows, slates and zinc."""
    floors = 3 if h>5.24 else 2
    step = h/floors
    paint = 'White paint' if style%3 else 'Limestone'
    f.box(.0,.0,h*.5,w,b,h,wall)
    for z,a,m in ((.259,.079,'Footing'),(.51,.116,'Pale courses'),
                  (h-.27,.071,paint),(h-.13,.151,paint),(h-.01,.217,'Zinc')):
        f.box(.0,.0,z,w+a,b+a,.471 if z<.4 else .144,m)
    for j in range(1,floors):
        f.box(.0,.0,j*step+.03,w+.064,b+.043,.111,'Limestone')
    for face in (0,1):
        wid,depth = (b,w) if face else (w,b)
        q = f.child(turn=90*face).child(d=-depth*.5)
        count = 3 if face else max(3,round(w/1.459))
        for sign in (-1,1):
            q.box(sign*(wid*.5-.131),-.034,h*.5,.18,.097,h-.39,paint)
        for j in range(floors):
            for i in range(count):
                x = (wid-.431)*((i+.5)/count-.5)
                p = q.child(x,z=j*step)
                if face==0 and i==count//2 and j==0:
                    p.box(.0,-.051,.951,1.231,.193,1.933,'Limestone')
                    panel(p,.0,-.161,.854,.997,1.714,'Varnish')
                    for u in (-.214,.214):
                        panel(p,u,-.179,1.17,.307,.735,pane(rng,True))
                        panel(p,u,-.174,.4,.317,.549,'Walnut')
                    p.box(.0,-.206,.076,1.396,.439,.139,'Pale courses')
                    continue
                if not face and i==count-1 and j>=1 and style%3==2:
                    p.box(-.231,-.259,step*.5,1.527,.574,step,wall)
                    p.box(-.231,-.319,.019,1.671,.693,.191,'Carved stone')
                    p.box(-.231,-.319,step-.017,1.64,.69,.121,'Grey seams')
                    p = p.child(-.231,-.55)
                glass = pane(rng,j==0)
                casement(p.child(z=step*.551),.697,step*.481,glass)
                if j==1 and not face:
                    p.box(.0,-.126,step*.873,1.113,.277,.113,paint)
                    if style%2:
                        p.child(z=step*.896).prism([(-.527,.0),(.527,.0),(.0,.214)],
                                                   -.231,.231,'Carved stone')
                    if rng.random()>.621:
                        geranium(p.child(z=step*.29),rng)
    if style%3==0:
        hip(f.child(z=h),w+.239,b+.241,1.827,roof)
        for s in (-1,1):
            p = f.child(w*.177*s,-.169*b,h+1.296)
            p.box(.0,.0,.44,.437,.433,1.471,'Roter Ziegel')
            p.box(.0,.0,1.117,.537,.511,.219,'Footing')
    elif style%3==1:
        f.prism([(-w*.5,h),(w*.5,h),(.0,h+2.134)],-.5*b,b,wall)
        for s in (-1,1):
            a,t = (w*.536*s,-.57*b,h-.05),(.0,-.57*b,h+2.231)
            p = (t[0],.56*b,t[2])
            q = (a[0],.56*b,a[2])
            f.face([a,t,p,q][::-s],roof)
            f.beam(a,t,.141,.166,paint)
        for x in (-.497,.497):
            casement(f.child(x,-.5*b,h+.771),.541,.813,pane(rng))
        f.box(-w*.137,.64,h+2.147,.471,.536,1.391,'Roter Ziegel')
    else:
        mansard(f,w,b,h,roof,rng)


def riverfront():
    rng = Random(1841)
    for i,(t,n,w,b,h,wall,roof) in enumerate(residences):
        f = along(t,n,high,name='Barmen • Gründerzeit')
        townhouse(f,w,b,h,wall,roof,i,rng)


def clearance(x,d):
    """Distance to the river wall at this easting. Used for houses on cross-streets."""
    lo,hi = -71.,71.
    for _ in range(13):
        t = (lo+hi)*.5
        if centerline(t)[0]<x:
            lo = t
        else:
            hi = t
    u,v,a = centerline(t)
    return (d-v)*cos(radians(a))


def quarters():
    """Short rows around alternating gardens and streets further back from the water."""
    rng = Random(1839)
    back = District('Barmen • Wichlinghausen',318,.119,spaced_dormers=True)
    near = District('Barmen • Unterbarmen',826,.061,spaced_dormers=True,roof_course=.177)
    row = District('Barmen • Hinterhäuser',129,.071,spaced_dormers=True,roof_course=.177)
    def lot(x,d,angle,w,b):
        floors = rng.choice((2,3,3,4)) if d>2. else rng.choice((2,2,3,3))
        if abs(x)<19. and d<far and d>28.:
            floors = min(floors,3)
        h = floors*rng.uniform(1.67,2.019)
        wall = rng.choice(('stone','brick','redbrick','cream','white','sandstone','ochre',
                           'blue','rose','cream','white'))
        roof = rng.choice(('slate','zinc','slate','tile','slate','redtile'))
        district = near if d<.0 else row if d<21. else back
        count = max(3,round(w*.729))
        style = rng.choice(('hip','gable','front','hip'))
        rise = rng.uniform(1.18,1.814)
        district.house(x,d,high,w,b,h,floors,wall,roof,radians(angle),
                       bays=count,style=style,rise=rise,chimneys=rng.randint(1,2),dormers=True)
        if d<.0 and (abs(x)<34. or d> -44.):
            f = Frame('Barmen • Schieferhäuser',x,d,high,angle)
            finishing(f,w,b,h,floors,count,rise,style,roof)
    # Two streets beyond the playhouse and the museum.
    for d,minx in ((7.43,36.),(15.19,26.),(22.88,18.17),(30.551,15.56),(39.769,-18.143)):
        x = minx
        while x<47.9:
            w,b = rng.uniform(4.317,6.061),rng.uniform(4.14,5.31)
            u,y = x+w*.5,d+rng.uniform(-.211,.237)
            if y>37. and -1.<u<13.:
                b = 3.417
                y += .321
            x += w+rng.uniform(1.021,2.197)
            lot(u,y,rng.uniform(-13.,6.),w,b)
    # Small courtyards and free-standing slates on the approaches to the park.
    for t,n,w,b in ((-40.,-29.,6.6,6.1),(-19.,-29.,5.4,5.7),(-10.,-29.,6.21,5.74),
                    (-2.,-29.,6.2,4.81),(32.,-29.,6.117,6.82),(39.,-29.,7.07,6.77),
                    (46.,-29.,6.81,5.317)):
        lot(*centerline(t,n),w,b)
    # The gardens below the bandstand step away in a new street grid.
    for i in range(12):
        turn = -11.61 if i<5 else 8.97
        x = -43.671+rng.uniform(.0,2.114)
        while x<39.7:
            w,b = rng.uniform(4.496,7.818),rng.uniform(4.41,6.14)
            u = x+w*.5
            d = -14.61-i*8.27+u*sin(radians(turn))+rng.uniform(-.237,.311)
            if i>=5:
                d -= 6.217
            x += w+rng.uniform(1.73,2.714)
            if d<-101. or clearance(u,d)>-38.71 or (-6.<u<12. and d>-53.):
                continue
            if rng.random()<.851:
                lot(u,d,turn+rng.uniform(-3.23,3.37),w,b)


def visitor(f,rng,h=1.047,seated=False,child=False):
    h *= rng.uniform(.86,1.121)*(.737 if child else 1.)
    cloth = rng.choice(('Teal','Canary','Lapis','Scarlet','White paint','Emerald',
                        'Orange','Wool','Lapis','Lilac','Black paint','Pale blue'))
    pants = rng.choice(('Black paint','Lapis','Teal','Walnut'))
    stance = rng.uniform(.0,.106)
    body = f.child(z=-.191*h if seated else .0)
    for side in (-1,1):
        s = side*h
        a = (.093*s,.0,.426*h)
        b = (.099*s,-.197*h,.347*h) if seated else (.097*s,.61*stance*s,.207*h)
        c = (.104*s,-.221*h,.153*h) if seated else (.113*s,stance*s,.0)
        body.tube(a,b,.064*h,pants,.057*h,n=4)
        body.tube(b,c,.051*h,pants,.043*h,n=4)
        body.tube((.121*s,.0,.721*h),(.187*s,-.076*h,.436*h),
                  .053*h,cloth,.041*h,n=5)
        body.lump(.183*s,-.079*h,.421*h,.044*h,.041*h,.054*h,'Skin',n=5,bands=2)
    body.tube((.0,.0,.363*h),(.0,.0,.753*h),.157*h,cloth,.141*h,n=6)
    body.lump(.0,-.034*h,.873*h,.123*h,.124*h,.163*h,'Skin',n=6)
    hair = rng.choice(('Walnut','Walnut','Mast','Black paint','Oak','Black paint','Zinc'))
    body.lump(.0,.017*h,.931*h,.149*h,.149*h,.137*h,hair,n=6)
    if rng.random()<.177:
        body.tube((.0,.0,.964*h),(.0,.0,1.049*h),.184*h,cloth,.116*h,n=6)
    if rng.random()<.251 and not child:
        body.box(.187*h,-.087*h,.309*h,.176*h,.263*h,.267*h,'Canvas')




def gaslight(f,twin=False,active=True):
    p = f.child(name='Wupper • Laternen')
    profile(p,[(.0,.153),(.113,.144),(.197,.105),(.591,.091),(.719,.041),
               (1.961,.033),(2.116,.089)],'Cast iron',8)
    for s in ((-1,1) if twin else (0,)):
        if s:
            p.line([(.0,.0,1.587),(.336*s,.0,1.743),(.391*s,.0,2.113)],
                   .029,'Cast iron',n=5)
            p.line([(.0,.0,1.803),(.214*s,.0,1.917),(.389*s,.0,1.909)],
                   .021,'Bronze',n=5)
        q = p.child(.391*s,.0,2.113)
        q.tube((.0,.0,-.047),(.0,.0,.029),.056,'Bronze',.126,n=6)
        q.tube((.0,.0,.021),(.0,.0,.367),.117,'Lamp glass',.181,n=6)
        q.tube((.0,.0,.359),(.0,.0,.517),.217,'Cast iron',.063,n=6)
        q.lump(.0,.0,.517,.037,.041,.067,'Gilt',n=5,bands=2)
    if active:
        p.light('Wupper • Laterne',(.0,.0,2.297),13.361 if twin else 9.029,.437,'ffb34f')


def bench(f,rng=None):
    for x in (-.743,.743):
        f.line([(x,-.171,.0),(x,-.171,.231),(x,.187,.239),(x,.191,.0)],
               .031,'Cast iron',n=5)
        f.tube((x,.171,.0),(x,.271,.659),.027,'Cast iron',n=4)
    for j in range(4):
        f.box(.0,-.133+.117*j,.261,2.019,.091,.061,'Teak')
    for j in range(3):
        f.box(.0,.193+.034*j,.397+.106*j,2.016,.051,.083,'Oak')
    if rng:
        visitor(f.child(-.441),rng,seated=True)
        if rng.random()>.37:
            visitor(f.child(.239),rng,seated=True)


def promenade():
    """Rails follow the arcs. A broad riverside walk wraps around the theatre gardens."""
    rng = Random(1908)
    path = Frame('Marble tiles • Wupper')
    rail = Frame('Wupper • Geländer')
    for s in (-1,1):
        for i in range(-58,56):
            for a,b,m in ((banks,10.82,'Pale courses'),(10.82,11.027,'Ash grey'),
                          (11.027,13.11,'Pavement'),(13.11,13.439,'Porphyry'),
                          (13.439,13.66,'Limestone')):
                path.face([bank_point(t,s*y,high+.017) for t,y in
                           ((i,a),(i+1,a),(i+1,b),(i,b))][::s],m)
        rail_n = s*10.667
        for i in range(-34,33):
            t = i*1.683
            p = along(t,rail_n,high,name='Wupper • Geländer')
            p.box(.0,.0,.359,.073,.071,.696,'Cast iron')
            p.box(.0,.0,.061,.13,.147,.119,'Lead')
            p.lump(.0,.0,.739,.083,.083,.097,'Bronze',n=5,bands=2)
            for h,r in ((.714,.036),(.229,.023)):
                a,b = [bank_point(v,rail_n,high+h) for v in (t,t+1.683)]
                rail.tube(a,b,r,'Cast iron',n=5)
        for i in range(-8,9):
            t = (i+.413)*6.137
            if min(abs(t-u) for u in (left,right))<2.39:
                continue
            gaslight(along(t,s*10.992,high),twin=i%3==1,active=abs(t)<34.)
        for i in range(-7,7):
            t = (i+.231)*6.371+rng.uniform(-1.,.944)
            seats = along(t,s*13.27,high+.027,180. if s<0 else .0,'Wupper • Bänke')
            bench(seats,rng if i%4==1 else None)
        for i in range(-4,5):
            t = (i+.17)*7.139+rng.uniform(-1.816,1.513)
            p = along(t,s*rng.uniform(11.71,12.417),high+.021,name='Abendspaziergang')
            a = rng.choice((-1.,1.))*rng.uniform(67.,129.)
            visitor(p.child(turn=a),rng)
            if rng.random()>.41:
                visitor(p.child(-.271,.567,turn=a+.17),rng,child=i%3==1)


def plane(f,h,r,rng,close=False):
    """Forked planes with light, mottled bark and sunlit edges."""
    crown = f.child(name='Crown clusters • Wupper')
    bark = rng.choice(('Plane tree','Trunk','Plane tree'))
    lean = (rng.uniform(-.16,.179),rng.uniform(-.108,.119),h*.446)
    f.tube((.0,.0,-.094),lean,.041*h,bark,.027*h,n=7)
    golden = rng.choice((0,0,1,1,1,2))
    start = rng.random()*2.*pi
    for i in range(16 if close else 10):
        a = start+i*2.399
        t = (i+.5)/(16 if close else 10)
        u = (1.-.609*t)*rng.uniform(.48,.971)*r
        x,d = (lean[0]+u*cos(a),lean[1]+u*sin(a))
        z = (.514+.439*t)*h+rng.uniform(-.146,.121)
        spread = rng.uniform(.367,.594)*r*(1.-.168*t)
        if i<5:
            elbow = (lean[0]+.644*u*cos(a),lean[1]+.644*u*sin(a),.5*h)
            crown.tube(lean,elbow,.026*h,bark,.017*h,n=5)
            crown.tube(elbow,(x,d,z+.11),.018*h,bark,.007*h,n=5)
            if i<2 and close:
                crown.tube(elbow,(x+.061,d-.247,z-.141),.011*h,bark,.006*h,n=4)
        tone = min(6,golden+int(2.641*t)+rng.randint(0,2))
        mat = 'Plane leaf %d'%tone
        crown.spray(x,d,z,spread,1.119*spread,1.081*spread,mat,rng,n=7,close=close)
        if close or not i%2:
            for j in range(11 if close else 4):
                q = a+j*2.411
                p = (x+spread*.923*cos(q),d+spread*.917*sin(q),z+spread*rng.uniform(-.449,.517))
                hue = min(6,max(0,tone+rng.choice((-1,0,1,1,1))))
                light = 'Plane leaf %d'%hue
                if j%3==0:
                    v = spread*rng.uniform(.19,.437)
                    crown.lump(*p,v,v*.913,v*.826,light,rng,n=5,bands=2)
                leaf(crown,p,spread*.419,.171*spread,q,spread*rng.uniform(-.219,.387),light)


def poplar(f,h,r,rng):
    crown = f.child(name='Crown clusters • Wupper')
    u,v = rng.uniform(-.139,.121),rng.uniform(-.109,.103)
    f.tube((.0,.0,-.046),(u,v,h*.943),h*.017,'Trunk',.007*h,n=6)
    high = rng.choice((1,1,0,2))
    for i in range(13):
        a = i*2.399
        t = (i+.5)/13
        s = sin(pi*(t+.146)*.853)
        w = rng.uniform(.443,.719)*r*s
        x,d = u*t+w*cos(a),v*t+w*sin(a)
        z = (.34+.617*t)*h
        if i<5:
            f.tube((u*t,v*t,z-.167*h),(x,d,z),.013*h,'Plane tree',.004*h,n=4)
        tone = min(6,high+int(3.536*t)+rng.randint(0,2))
        mat = 'Poplar leaf %d'%tone
        crown.spray(x,d,z,w*.939,w*.87,h*(.116+.061*s),mat,rng)


groves = (
    (13.734,((-51.41,3.73),(-46.913,3.33),(-42.337,4.16),(-36.513,5.27))),
    (14.347,(
             (-31.671,3.73),(-26.119,5.11),(-21.637,4.361),(-18.217,6.91),
             (-14.141,5.27),(-9.913,3.873),(-5.691,2.49),(-1.09,5.13),
             (3.013,5.73),(10.741,4.394),(14.716,6.317),(20.17,5.31),
             (25.671,4.61),(32.717,4.31),(38.931,4.719),(43.641,4.141))),
    (18.739,((-19.11,6.77),(-4.73,4.721),(-1.841,5.63),
             (13.864,6.131))),
    (24.441,((-21.677,6.41),(-1.841,7.37),(3.413,6.337),
             (14.611,7.136))),
    (-14.931,((-42.81,5.17),(-34.91,4.39),(-26.719,7.193),(-19.91,6.7),
              (-13.014,5.174),(-8.731,3.731),(-3.237,4.171),
              (22.419,3.479),(26.137,4.63),(31.941,6.414),(36.681,5.531),
              (42.679,6.314))),
    (-19.357,((-6.17,7.219),(-2.313,4.131),(4.117,2.471),(8.393,2.737),
              (15.471,2.311),(19.11,3.631),(24.313,5.837))),
    (-24.137,((-5.973,5.36),(.0,6.317),(6.841,5.017),(13.37,3.421),
              (19.17,3.841),(23.919,5.131),(28.673,7.39),(36.94,5.31))),
    (-30.891,((3.73,6.43),(8.613,6.41),(14.16,4.717),(26.471,6.39),(29.137,5.197))),
    (-37.237,((14.561,6.791),(18.413,5.31),(23.171,1.911),(27.919,5.371))),
)


def linden():
    rng = Random(1256)
    for n,sites in groves:
        for t,h in sites:
            f = along(t,n,high,name='Wupper • Stämme')
            if rng.random()<.224:
                poplar(f,h,h*rng.uniform(.143,.199),rng)
            else:
                detail = abs(t)<26. and abs(n)<33.
                plane(f,h,h*rng.uniform(.29,.377),rng,detail)


def millrace(f):
    """A little brick outfall in the retaining wall."""
    arch(f,1.91,.947,.849,.237,'Footing','Tar',n=13,deep=True)
    arch(f.child(d=-.041),1.696,.917,.761,.107,'Roter Ziegel',n=11)
    for x in range(-4,5):
        end = .91+.741*sqrt(1.-(x/4.6)**2)
        f.tube((.181*x,-.106,.017),(.181*x,-.106,end),.03,'Cast iron',n=5)
    for z in (.316,.926):
        f.box(.0,-.127,z,1.709,.067,.051,'Cast iron')
    f.box(.0,-.17,1.787,.264,.259,.371,'Limestone')


def rapids():
    rng = Random(1527)
    outlets = (-34.83,-8.883,11.437,37.71)
    for t in outlets:
        millrace(along(t,banks-.022,.01,name='Wupper • Auslass'))
    for t0 in (-48.176,-39.414,-29.476,-22.631,-17.039,-12.911,-4.817,3.193,
               8.173,14.131,19.627,24.313,33.913,41.077):
        f = along(t0,banks,.0,name='Wupper • Geröll')
        count = rng.randint(5,13)
        for j in range(count):
            x,d = rng.uniform(-2.491,2.39),-rng.uniform(.136,1.097)
            w = rng.uniform(.239,.769)
            m = rng.choice(('Porphyry','Granite','Ash grey','Basalt','Mica'))
            f.lump(x,d,.046,w,w*.697,w*rng.uniform(.409,.859),m,rng,n=6)
        if rng.random()<.179:
            continue
        for j in range(7):
            x,d = rng.uniform(-1.631,1.69),rng.uniform(-.513,-.094)
            w = rng.uniform(.241,.537)
            z = rng.uniform(.207,.614)
            mat = rng.choice(('Moss','Plane leaf 2','Plane leaf 3','Plane leaf 4'))
            f.lump(x,d,z,w,.831*w,w*.721,mat,rng,n=6)
            for k in range(9):
                a = rng.uniform(-.91,.917)-pi*.5
                p = x+w*.271*k/7.,d,z
                leaf(f,p,w*rng.uniform(.413,1.274),.084,a,rng.uniform(.079,.59),mat)
        if t0 in (-22.631,-4.817,8.173,24.313):
            for j in range(4):
                a = (-.571+.361*j,-.127,2.337)
                for k in range(13-abs(j-2)*3):
                    x,d,z = a
                    b = (x+rng.uniform(-.142,.144),-.186+.073*sin(k*.719),z-.122)
                    f.tube(a,b,.021,'Moss',n=4)
                    for s in (-1,1):
                        p = x,d-.014,z
                        mat = rng.choice(('Plane leaf 2','Plane leaf 3','Plane leaf 5'))
                        leaf(f,p,.176,.091,-1.591+1.337*s,rng.uniform(-.127,.0),mat)
                    a = b
    for t in (-33.43,-24.739,-7.781,.371,7.77,19.411,27.941):
        f = along(t,banks-.19,high-.637,name='Wupper • Licht')
        f.box(.0,.0,.0,.277,.197,.151,'Cast iron')
        f.box(.0,-.031,-.073,.216,.176,.041,'Amber')
        f.light('Bogenlicht',(.0,-.217,-.117),10.91,.491,'ffbb72',(.0,-.441,-1.737))


def finishing(f,w,b,h,floors,count,rise,style,roof):
    """Lead ridges, divided lights and the little half-glazed doors on the side streets."""
    step = h/floors
    q = f.child(d=-b*.5)
    trim = 'Cream paint' if int(w*10.)%3 else 'White lime'
    for j in range(floors):
        for i in range(count):
            x = w*((i+.5)/count-.5)
            if not j and i==count//2:
                continue
            z = step*(j+.493)
            width = min(.46*w/count,.45*step)
            panel(q,x,-.019*step,z,.057,.556*step,trim)
            panel(q,x,-.023*step,z+.11*step,width,.043,trim)
            panel(q,x,-.018*step,z-.331*step,width+.266*step,.063*step,'Pale courses')
    x = w*((count//2+.5)/count-.5)
    q.box(x,-.057,.926,1.089,.153,1.851,trim)
    panel(q,x,-.14,.863,.913,1.643,'Varnish' if count%2 else 'Bergisch green')
    for u in (-.211,.211):
        panel(q,x+u,-.157,1.164,.332,.723,'Smoke glass')
    q.box(x,-.171,.086,1.279,.441,.156,'Pale courses')
    for j in range(1,floors):
        q.box(.0,-.041,j*step+.039,w+.111,.114,.097,trim)
    mat = 'Clay' if roof in ('redtile','tile') else 'Grey seams'
    z = h+.008*step
    if style=='front':
        # Follow the same verge and ridge as the gable in District.house.
        a = w*.5+.047*step
        t = b*.5+.04*step
        for s in (-1,1):
            f.beam((s*a,-t,z),(.0,-t,z+rise),.144,.143,trim)
        f.tube((.0,-t,z+rise),(.0,t,z+rise),.083,mat,n=5)
    else:
        u = .5*w+.04*step
        end = u if style=='gable' else u-min(.86*(b*.5+.044*step),.82*u)
        f.tube((-end,.0,z+rise),(end,.0,z+rise),.081,mat,n=5)
        if style=='hip':
            for s in (-1,1):
                for t in (-1,1):
                    f.tube((s*u,t*(.5*b+.044*step),z),(s*end,.0,z+rise),.064,mat,n=5)


def orchestra(f):
    """A string trio, with music stands and a little upright bass."""
    for i in (-1,0,1):
        p = f.child(1.269*i,.29*abs(i),turn=-i*31.)
        for s in (-1,1):
            p.tube((.099*s,.0,.0),(.084*s,.0,.497),.057,'Lapis',n=5)
            p.tube((.117*s,.0,.873),(.191*s,-.147,.536 if i==1 else .741),
                   .059,'Black paint',n=5)
        p.tube((.0,.0,.436),(.0,.0,.926),.183,'Black paint',.166,n=6)
        panel(p,.0,-.17,.769,.107,.229,'White paint')
        p.lump(.0,-.049,1.021,.143,.131,.174,'Skin',n=7)
        p.lump(.0,.017,1.117,.17,.137,.127,'Walnut' if i else 'Teak',n=7)
        if i==1:
            q = p.child(.181,-.26)
            q.tube((.0,.0,.01),(.0,.0,.317),.023,'Cast iron',n=5)
            q.lump(.0,.0,.361,.29,.137,.233,'Mast',n=7)
            q.lump(.0,.0,.634,.221,.121,.191,'Oak',n=7)
            q.tube((.0,.0,.719),(.191,.0,1.391),.059,'Walnut',n=5)
            q.tube((.0,-.137,.317),(.141,-.069,1.391),.021,'Parchment',n=4)
            q.tube((-.497,-.177,.529),(.191,-.171,.733),.019,'Cord',n=4)
        else:
            q = p.child(.0,-.214,.831)
            q.lump(.0,.0,.0,.183,.121,.097,'Mast',n=7)
            q.lump(.191,.0,.024,.144,.11,.076,'Teak',n=7)
            q.tube((.0,.0,.0),(.497,.0,.084),.031,'Walnut',n=6)
            q.tube((-.197,-.136,-.219),(.241,-.136,.41),.021,'Cream paint',n=5)
        p = p.child(.436,-.613)
        p.tube((.0,.0,.0),(.0,.0,.727),.021,'Cast iron',n=4)
        p.box(.0,.0,.667,.429,.057,.277,'Cast iron')
        p.face([(-.2,.037,.551),(.2,.037,.551),(.2,-.073,.819),(-.2,-.073,.819)],'Sail')
    floor = f.child(x=.0,d=-1.461)
    floor.light('Musikpavillon',(.0,.0,1.246),18.741,.479,'ffb451',(.0,1.597,.747))


def music_box(f):
    """Garden concert beneath a ribbed, eight-sided copper clock roof."""
    for i in range(4):
        r = 3.416-.193*i
        profile(f,[(.159*i,r),(.159*i+.169,r)],'Carved stone' if i%2 else 'Pale courses',
                16,pi/16,True)
    profile(f,[(.641,2.744),(.741,2.777)],'Rafter',8,pi*.125,True)
    profile(f,[(3.349,2.813),(3.571,2.89),(3.661,3.023)],'Brunswick',8,pi*.125,True)
    for i in range(8):
        a = .25*pi*i
        p = spoke(f,2.62,a+pi*.125)
        profile(p,[(.731,.147),(.914,.147),(.97,.093),(1.194,.071),
                   (3.079,.073),(3.196,.127),(3.433,.14)],'Old copper',7)
        for z in (1.014,3.167):
            p.tube((.0,.0,z-.043),(.0,.0,z+.043),.107,'Brass',n=7)
        q = spoke(f,2.421,a)
        q.box(.0,.0,3.397,2.137,.239,.214,'Green copper')
        for u in (-1,1):
            q.line([(u*1.007,.0,2.526),(u*.843,.0,2.971),(u*.481,.0,3.267)],
                   .059,'Brunswick',n=6)
            q.tube((u*.811,.0,3.046),(u*.811,.0,3.39),.027,'Gilt',n=5)
        for j in range(7):
            q.lump((j-3)*.322,-.079,3.277,.044,.043,.069,'Lamp glass',n=5,bands=2)
        if i==0:
            continue
        for z in (.819,1.416):
            q.box(.0,.0,z,2.097,.057,.066,'Old copper')
        for j in range(7):
            q.box((j-3)*.249,.0,1.131,.031,.041,.587,'Brunswick')
    roof = [(3.637,3.129),(3.823,3.136),(4.09,2.143),(4.677,1.213),(4.911,.817)]
    profile(f,roof,'Green copper',16,pi*.125,True)
    for i in range(16):
        a = .125*pi*i
        f.line([radial(r+.014,a,z+.03) for z,r in roof],.039,'Copper seam',n=6)
    profile(f,[(4.81,.77),(4.967,.791),(5.974,.767),(6.011,.819)],
            'Brunswick',8,pi*.125,True)
    for a in (0.,pi*.5,pi,pi*1.5):
        p = spoke(f,.721,a,5.461)
        p.tube((.0,.0,.0),(.0,-.091,.0),.476,'Gilt',n=16)
        p.tube((.0,-.091,.0),(.0,-.114,.0),.401,'Crown glass',n=16)
        for j in range(12):
            v = pi*j/6.
            p.box(.327*sin(v),-.129,.327*cos(v),.034,.027,.053,'Black paint')
        p.beam((-.164,-.141,.14),(.0,-.141,.0),.066,.049,'Black paint')
        p.beam((.0,-.142,.0),(.227,-.142,.216),.039,.04,'Black paint')
    profile(f,[(5.994,.891),(6.173,.847),(6.461,.434),(6.679,.167),(6.86,.061)],
            'Sea patina',12,closed=True)
    f.lump(.0,.0,6.903,.136,.136,.193,'Gilt',n=8)
    orchestra(f.child(z=.741))


def courtyards():
    rng = Random(1138)
    for x,d,h in (
            (-32.65,-16.89,4.28),(-22.55,-24.69,4.17),(-22.92,-30.17,4.36),
            (-14.11,-32.45,4.44),(-28.29,-37.46,5.36),(-15.17,-40.14,4.71),
            (-20.62,-41.59,5.77),(-23.6,-47.5,5.98),(-17.47,-47.98,5.95),
            (17.9,-49.91,6.27),(11.97,-50.18,6.26),(-13.82,-52.82,5.84),
            (20.55,-54.44,4.84),(-25.54,-54.47,3.55),(14.49,-54.61,4.9),
            (-18.85,-54.7,4.38),(10.08,-54.77,6.1),(25.15,-55.16,5.17),
            (-1.65,-55.26,5.55),(5.8,-57.44,5.47),(-16.39,-59.08,4.27),
            (-6.92,-59.49,6.03),(29.09,-59.61,5.53),(-11.99,-59.64,5.65),
            (23.07,-62.18,6.33),(10.98,-64.49,5.57),(4.64,-65.5,3.76),
            (-5.93,-67.83,6.03),(-13.35,-68.38,6.05)):
        p = Frame('Wupper • Stämme',x,d,high)
        if rng.random()>.56:
            plane(p,h,h*.281,rng)
        else:
            poplar(p,h,h*.191,rng)
        if rng.random()>.63:
            gaslight(p.child(.641,-.547),active=d> -51.)


def bed(f,w,b,rng,mat):
    """Low planted ovals. Keep the soil and small blossoms with the ground pass."""
    g = f.child(name='Marble tiles • Rosen')
    for r,z,m in ((1.037,.051,'Pale courses'),(1.,.068,'Moss')):
        ring = [(w*cos(i*pi/14.)*r,b*sin(i*pi/14.)*r,z) for i in range(28)]
        g.face(ring,m)
    for i in range(round(w*11)):
        a = i*2.399
        t = rng.uniform(.534,.961)
        x,d = t*w*sin(a),t*b*cos(a)
        z = rng.uniform(.137,.231)
        p = (x,d,z)
        color = rng.choice(('Plane leaf 2','Plane leaf 4','Moss','Poplar leaf 1'))
        g.lump(*p,.291,.241,z*.917,color,rng,n=5,bands=2)
        for j in range(5):
            dx,dy = rng.uniform(-.193,.153),rng.uniform(-.137,.137)
            angle = j*2.399
            leaf(g,p,.239,.119,angle,.119,color)
            shade = rng.choice((mat,mat,'Sail'))
            g.lump(x+dx,d+dy,z*1.797,.087,.091,.087,shade,rng,n=4,bands=2)


def garden():
    rng = Random(1966)
    p = Frame('Marble tiles • Musikgarten')
    def strip(curve,count,width,z,paint):
        for j in range(count):
            points = [curve((j+k)/count,width*s) for k,s in
                      ((0,-1),(1,-1),(1,1),(0,1))]
            p.face([bank_point(t,n,high+z) for t,n in points],paint)
    def grass(t,s):
        x = .5+.5*tanh((t-.26)*7.)
        return 9.26+4.861*x-(.891-.19*x)*s,-35.91+22.213*t
    def path(t,s):
        return 19.28+3.919*cos(5.317*t)-s,-41.081+27.429*t
    def walk(t,s):
        return -5.273+36.177*t,-16.811-.917*sin(t*5.317)+s
    strip(grass,13,16.71,.029,'Park grass')
    for i,curve in enumerate((path,walk)):
        strip(curve,33,1.219,.032+i*.007,'Pale courses')
        strip(curve,33,1.061,.034+i*.007,'Alley gravel')
    clock = along(20.9,-30.317,high,19.217,'Marble tiles • Musikgarten')
    for r,z,m in ((6.017,.047,'Limestone'),(5.796,.054,'Alley gravel'),
                  (4.317,.064,'Ash grey'),(4.217,.071,'Pavement')):
        clock.face([radial(r,i*pi/29.,z) for i in range(58)],m)
    for i in range(6):
        a = (i-2.5)*.41
        facing = spoke(clock,5.39,a,.059).child(turn=180.,name='Abendkonzert')
        if i in (0,5):
            gaslight(facing,True)
            continue
        bench(facing,rng)
    for i in (-1,1):
        lamp = spoke(clock,4.067,i*.83,.059)
        gaslight(lamp)
        visitor(lamp.child(.454,-.36,turn=154.,name='Abendkonzert'),rng)
    for t,n,m in ((1.741,-15.041,'Scarlet'),(6.341,-15.173,'Berries'),
                  (10.617,-14.811,'Lilac'),(15.261,-14.831,'Scarlet'),
                  (19.261,-14.797,'Carnation'),(5.137,-19.736,'Carnation'),
                  (13.169,-20.231,'Berries'),(16.413,-23.776,'Lilac'),
                  (23.943,-24.761,'Lemon'),(11.131,-27.319,'Scarlet'),
                  (15.71,-34.177,'Lilac'),(23.11,-36.336,'Carnation')):
        bed(along(t,n,high),1.807,.887,rng,m)
    for t in (-24.61,-18.337,-12.461,-7.994,-2.817,3.139,10.913,14.713):
        mat = rng.choice(('Scarlet','Berries','Canary'))
        bed(along(t,14.381,high),1.394,.587,rng,mat)
    for t,n,a in ((2.33,-17.67,83.),(11.21,-17.41,-94.),(14.13,-16.89,-103.),
                  (15.17,-17.293,-94.),(19.71,-16.071,86.),(21.223,-15.991,-96.)):
        visitor(along(t,n,high+.046,a,'Abendkonzert'),rng)


group('10  •  Schwebebahn')
railway()
kaiserwagen()
group('20  •  Die Wupper')
wupper()
tuffi()
apron()
group('30  •  Engelsgarten')
opernhaus()
group('40  •  Bergisches Land')
horizon()
group('50  •  Bergische Häuser')
engelshaus()
riverfront()
quarters()
group('60  •  Uferstraße')
promenade()
linden()
rapids()
group('70  •  Musikgarten')
music_box(along(20.9,-30.317,high,19.217,'Musikpavillon'))
courtyards()
garden()
finish()

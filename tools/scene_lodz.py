"""Łódź. Enter the old cotton works from Ogrodowa, between mill and palace."""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from city_districts import District
from civic import lathe
from country_homes import Frame, finish, haze, leaf, street_linden
from hillside import aim_camera, color, foliage, key, moments


pitch, distance, target = 15.417, 183.64, 3.071
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 415.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
import backdrop as bd

origin, turn = (-.393,-2.134), 9.487
cs, sn = cos(radians(turn)), sin(radians(turn))
city = Frame('Ogrodowa', *origin, .0, turn)


def world(x, d):
    return origin[0]+cs*x-sn*d, origin[1]+sn*x+cs*d


def ashlar(name, warm, cool, mortar, frame, course, brick=False):
    """Turn the bond with the walls of the mill, even inside the gate."""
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



ashlar('Machine brick','c7572e','8c3421','d48356',city,.066,True)
ashlar('Fired brick','bb4b25','752319','c87049',city,.063,True)
ashlar('Red sandstone','d46a40','a14128','d68959',city,.079,True)
ashlar('Pale brick','ec8145','b54c2a','dc9657',city,.058,True)
ashlar('Old brick','ac5436','723328','b37558',city,.057,True)
ashlar('Coal brick','77321e','3a1614','844025',city,.057,True)
ashlar('Limestone wall','ffebc8','dcb88d','be9677',city,.173)
ashlar('Worn stone','b79986','846557','6d4c3b',city,.149)
for name,warm,cool in (
        ('Orange clay','da6b37','99311f'),('Burnt clay','973724','622018'),
        ('Terracotta','f39359','c95932'),('Portico shadow','511d1a','2b1718'),
        ('Sandstone','f8d7a9','d3ac77'),('Porcelain','fffbeb','e9d6c5'),
        ('Limestone','fff2d2','e7c897'),('Ivory','ffefc7','dbb992'),
        ('Pale carving','fff1d6','d6be9e'),('Shade','bf9c7c','8c6b52'),
        ('Cream paint','fae5c4','d3a879'),('Lemon','fbe087','e0ae51'),
        ('Honey wash','fbd09b','ca9652'),('Blush','f3b6a4','ce8671'),
        ('Parchment','eee3b3','c09d73'),('Muted blue','b3c9d1','8197ac'),
        ('Verdigris','8abcd1','517d87'),('Sage','becab1','7e977a'),
        ('Smoke grey','b8b2a1','877976'),('Ash grey','af9991','786561'),
        ('Pale courses','e3d6bf','9b8681'),('Granite','ba9b89','816557'),
        ('Cobble I','bdaea2','8e7b70'),('Cobble II','b4a399','7f6b63'),
        ('Cobble III','c9bbb2','a28d85'),('Basalt','6c5a58','4a4143'),
        ('Pavement','c3b5a6','a49685'),('Garnet','af755e','834438'),
        ('Lead','485062','232938'),('Tin sheet','888e99','515c70'),
        ('Slate','646e82','353c4e'),('Grey seams','7a8590','404c5a'),
        ('Dirty glass','827978','493e3d'),('Moss','6a8936','3e6229'),
        ('Old copper','396361','194043'),('Copper roof','4c847b','2b5550'),
        ('Sea patina','628f88','4a796e'),('Shutter','634039','2c1e21'),
        ('Walnut','78422b','3a1c15'),('Oak','ac7144','62381e'),
        ('Mast','c08953','815033'),('Teak','ba7942','874121')):
    surface(name,warm,.713,texture=(cool,(11.,13.,17.),.023))

surface('Green copper','458279',.418,.417,('1c4447',(8.,8.,13.),.016))
surface('Copper seam','91b897',.384,.36)
surface('Bronze','896347',.374,.413,('392a23',(9.,8.,11.),.009))
surface('Dark bronze','424240',.324,.551)
surface('Gilt','ffba37',.262,.477,glow=.314)
surface('Gold leaf','ffdb58',.261,.559,glow=.54)
surface('Clock dial','fff4ce',.331,.147,glow=.427)
surface('Enamel','221e24',.278,.286)
surface('Lapis','192137',.281,.268)
surface('Black paint','202530',.429)
surface('White paint','fff6e8',.416)
surface('Cast iron','1b1a1f',.391,.427)
surface('Iron edge','493730',.42,.337)
surface('Tin','cbbdb2',.318,.513)
surface('Zinc','938478',.411,.374)
surface('Brushed steel','f9e7ba',.271,.329,glow=.411)
surface('Lamp glass','ffd077',.319,glow=5.781)
surface('Carriage light','ffc569',.391,glow=1.617)
surface('Smoke glass','272f3c',.284,.423)
surface('Rose glass','ffaf66',.351,.219,glow=2.213)
surface('Amber','ffa845',.271,glow=3.241)
surface('Signal red','ff3025',.271,glow=4.697)
surface('Canvas','ffe0b1',.537)
surface('Sail','f9edce',.493)
surface('Canary','ffb82e',.384)
surface('Scarlet','c93528',.359)
surface('Teal','146081',.389)
surface('Emerald','21806c',.47)
surface('Wool','9a5042',.663)
surface('Orange','ff7428',.46)
surface('Lilac','ae679b',.563)
surface('Berries','dd2748',.571)
surface('Carnation','ec8191',.563)
surface('Skin','e5a16b',.55)
surface('Park lawn','8a9934',.81,texture=('53652a',(8.,9.,14.),.027))
surface('Rose cluster','f9b0b4',.647)
surface('Shallow pool','427981',.161,.24,('265363',(17.,27.,4.),.007))
surface('Jet','a0d5e2',.291,.243,glow=.337)
surface('Mist','edf7fc',.327,glow=.319)
for family,tones in (
        ('Lime',('1a3218','234221','385226','4b6f27','769331','91a63a','b7c558')),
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

haze(panes+['Cream paint','Parchment','Sage','Honey wash','Lemon','Muted blue',
            'Blush','Smoke grey','Tin sheet','Grey seams','Copper roof','Sea patina',
            'Old brick'],8.,32.,.361)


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


def spandrel(f, width, head, rise, thickness, mat, pointed=False, n=10, lintel=.098):
    """Solid stone above a passable opening, including the curved soffit."""
    z1 = head+rise+lintel
    mesh, faces = [], []
    for i in range(n+1):
        t = 2.*i/n-1.
        h = (1.-abs(t)**1.31)**.793 if pointed else sqrt(max(0.,1.-t*t))
        z = head+rise*h
        x = t*width*.5
        mesh.extend(((x,0.,z),(x,0.,z1),(x,thickness,z1),(x,thickness,z)))
        if i:
            for j in range(4):
                a,b = 4*(i-1)+j,4*(i-1)+(j+1)%4
                faces.append((a,a+4,b+4,b))
    faces += [(0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)]
    f.shape(mesh,faces,mat)


def ring(f,r,thickness,mat,n=16):
    inner = r-thickness
    pts = [(s*cos(2*pi*i/n),d,s*sin(2*pi*i/n))
           for i in range(n) for s,d in ((r,.0),(inner,.0),(inner,thickness),(r,thickness))]
    faces = []
    for i in range(n):
        for j in range(4):
            k,a = i*4+j,i*4+(j+1)%4
            faces.append((k,(k+4)%(n*4),(a+4)%(n*4),a))
    f.shape(pts,faces,mat)


def lettering(f):
    """The small, individually mounted lowercase letters above the arch."""
    glyphs = {
        'm': (1.36, [[(.0,.0),(.0,1.)],[(.0,.746),(.213,.986),(.493,.986),
                     (.684,.769),(.684,.0)],[(.684,.738),(.891,.978),
                     (1.177,.978),(1.364,.769),(1.364,.0)]]),
        'a': (.911, [[(.899,1.),(.899,.0)],[(.883,.731),(.717,.949),
                     (.364,1.),(.131,.863),(.0,.617),(.0,.337),
                     (.137,.113),(.381,.0),(.699,.016),(.891,.233)]]),
        'n': (.851, [[(.0,.0),(.0,1.)],[(.0,.717),(.246,.946),
                     (.571,1.),(.767,.856),(.856,.637),(.856,.0)]]),
        'u': (.867, [[(.0,1.),(.0,.311),(.083,.107),(.311,.0),
                     (.617,.026),(.857,.233)],[(.857,.0),(.857,1.)]]),
        'f': (.644, [[(.114,.0),(.114,1.191),(.241,1.334),
                     (.461,1.427),(.64,1.369)],[(.0,.936),(.479,.936)]]),
        'k': (.837, [[(.0,.0),(.0,1.419)],[(.039,.403),(.831,.999)],
                     [(.321,.641),(.847,.0)]]),
        't': (.553, [[(.126,1.261),(.126,.191),(.257,.037),
                     (.481,.016),(.563,.057)],[(.0,.919),(.529,.919)]]),
        'r': (.601, [[(.0,.0),(.0,.99)],[(.0,.574),(.16,.883),
                     (.344,.991),(.601,.991)]])}
    word = 'manufaktura'
    total = sum(glyphs[ch][0]+.263 for ch in word)-.263
    cursor = -.5*total
    for ch in word:
        width,paths = glyphs[ch]
        for path in paths:
            strokes = [((cursor+x)*.241,.0,z*.207) for x,z in path]
            for a,b in zip(strokes,strokes[1:]):
                f.beam(a,b,.037,.048,'Brushed steel')
        cursor += width+.263


def arch_courses(f,w,h,rise,mould,depth=.148,n=24,detail=False):
    """Concentric rings of individually raked voussoirs in front of the brick arch."""
    a = w*.5
    def pos(t,lip):
        return (a+lip*mould)*cos(t),h+(rise+lip*mould)*sin(t)
    for i in range(n):
        t,u = (i+.031)*pi/n,(i+.969)*pi/n
        outer = 1.197 if i==n//2 and n%2 else 1.
        poly = [pos(t,-.044),pos(t,outer),pos(u,outer),pos(u,-.044)]
        mat = ('Orange clay','Red sandstone','Orange clay','Terracotta','Orange clay')[i%5]
        f.prism(poly,-depth,depth+.016,mat)
        if detail:
            f.prism([pos(t,.519),pos(t,.61),pos(u,.61),pos(u,.519)],
                    -depth-.049,.079,'Burnt clay')
            f.prism([pos(t,1.),pos(t,1.26),pos(u,1.26),pos(u,1.)],
                    -depth-.019,.046,'Terracotta')
    for side in (-1,1):
        f.box(side*(a+.5*mould),-.5*depth,h*.5,mould,depth,h,'Red sandstone')
        f.box(side*(a+.686*mould),-.91*depth,h*.5,.211*mould,.392*depth,h,'Orange clay')
        f.box(side*(a+.476*mould),-.553*depth,h,.428*mould+mould,
              depth+.143,.109,'Burnt clay')


def scroll(p,r,inward=False):
    # The gate smith's C-scroll, cut on both sides of a wrought iron rail.
    curve = []
    for i in range(14):
        t = i/13.
        a = (-.5+t*1.608)*pi
        s = r*(1.-.796*t)
        curve.append((s*cos(a)*(-1. if inward else 1.),.0,s*sin(a)))
    for a,b in zip(curve,curve[1:]):
        p.beam(a,b,.017,.021,'Cast iron')


def iron_leaf(f,w,h,ornate):
    n = 11 if ornate else 6
    for x in (-w*.5,w*.5):
        f.box(x,.0,.5*h,.061,.077,h+.021,'Enamel')
        f.lump(x,.0,h+.061,.034,.039,.059,'Gilt',n=6)
    for t in (.0,.123,.683,.861,.974):
        f.box(.0,.0,t*h,w,.053,.046 if t==0. else .023,'Cast iron')
    for i in range(n+1):
        x = w*(i/n-.5)
        f.box(x,.0,h*.51,.023,.027,1.018*h,'Cast iron')
        f.tube((x,.0,h),(x,.0,h+.093),.029,'Iron edge',.004,n=4)
        if i<n:
            ring(f.child(x+.5*w/n,-.019,.919*h),.433*w/n,.013,'Cast iron',9)
        if i%2==0:
            f.box(x,.0,.671*h,.039,.048,.093,'Bronze')
    if ornate:
        for j in (-1,1):
            scroll(f.child(.264*w*j,-.024,.774*h),.153,j<0)
            scroll(f.child(.116*w*j,-.023,.341*h),.147,j>0)
        ring(f.child(.0,-.037,h*.469),.153,.021,'Cast iron',14)
        star(f.child(.0,.0,h*.469),.104,'Bronze',6)


def grille(f,w,h,rise,large):
    """A rigid radial fanlight above independently turned double gates."""
    r = w*.5
    f.box(.0,.0,h,w,.097,.087,'Enamel')
    f.box(.0,-.014,h+.103,w,.057,.034,'Cast iron')
    n = 22 if large else 12
    for i in range(n+1):
        a = pi*i/n
        p = r*cos(a)
        f.beam((p*.136,.0,h+.06*rise*sin(a)),(p,.0,h+rise*sin(a)),
               .027,.037,'Cast iron')
    for t in (.273,.694,.858,.963):
        pts = [(t*r*cos(i*pi/n),-.014,h+t*rise*sin(i*pi/n)) for i in range(n+1)]
        for a,b in zip(pts,pts[1:]):
            f.beam(a,b,.029,.044,'Cast iron')
    if large:
        for j in range(10):
            a = (j+.5)*pi/10.
            ring(f.child(r*.773*cos(a),-.044,h+.773*rise*sin(a)),.097,.019,'Cast iron',10)
        f.tube((.0,-.011,h+.487),(.0,-.084,h+.487),.281,'Bronze',n=18)
        f.tube((.0,-.084,h+.487),(.0,-.096,h+.487),.239,'Cast iron',n=18)
        star(f.child(z=h+.487,d=-.091),.201,'Gilt',8)
        for s in (-1,1):
            scroll(f.child(s*.516,-.057,h+.461),.227,s<0)
            scroll(f.child(s*.831,-.057,h+.287),.139,s>0)
    for s in (-1,1):
        # The large pair are open into the court, the wickets are shut.
        leaf = f.child(s*(r-.034),.0,.059,(-66. if s>0 else 66.) if large else .0)
        iron_leaf(leaf.child(-s*(r*.5-.034),.0),r-.066,h-.161,large)


def gatepost(f,w,h,principal):
    b = w*1.239
    f.box(.0,.0,.5*h,w,b,h,'Fired brick')
    for z,m,t,tone in ((.136,1.233,.286,'Worn stone'),(.289,1.176,.067,'Granite'),
                       (.412,1.069,.214,'Coal brick'),(.519,1.151,.069,'Red sandstone'),
                       (h*.507,1.13,.076,'Orange clay'),(h*.543,1.063,.081,'Burnt clay'),
                       (h-.31,1.037,.068,'Terracotta'),(h-.167,1.131,.097,'Burnt clay'),
                       (h-.061,1.27,.078,'Orange clay'),(h,1.377,.058,'Terracotta')):
        f.box(.0,.0,z,m*w,m*b,t,tone)
    p = f.child(d=-b*.5)
    for s in (-1,1):
        x = .31*s*w
        p.tube((x,-.021,.473),(x,-.021,h-.131),.117*w,'Red sandstone',n=8)
        for z in (.576,h-.244):
            p.tube((x,-.021,z-.073),(x,-.021,z+.046),.163*w,'Orange clay',n=8)
        f.box(.519*w*s,.0,h-.262,.057,w*.673,.232,'Red sandstone')
    p.box(.0,-.024,h*.516,w*.231,.071,h*.584,'Machine brick')
    p.box(.0,-.041,h-.317,w*.287,.083,.109,'Terracotta')
    top = f.child(z=h)
    top.box(.0,.0,.044,1.317*w,1.264*b,.086,'Burnt clay')
    top.box(.0,.0,.107,1.441*w,1.424*b,.083,'Lead')
    hip(top.child(z=.141),1.451*w,1.439*b,.27*w,'Slate',.694*w)
    if principal:
        p.tube((.0,-.061,h-.814),(.0,-.12,h-.814),.143,'Orange clay',n=10)
        star(p.child(d=-.123,z=h-.814),.104,'Burnt clay',6)
        z = .143+.284*w
        top.tube((.0,.0,z),(.0,.0,z+.193),.044,'Cast iron',.029,n=7)
        top.lump(.0,.0,z+.121,.106,.106,.104,'Dark bronze',n=8)
        top.tube((.0,.0,z+.204),(.0,.0,z+.364),.041,'Gilt',.004,n=6)
        lantern = f.child(d=-b*.5-.216,z=1.106)
        lantern.box(.0,.123,.0,.083,.331,.094,'Cast iron')
        lantern.tube((.0,.0,-.049),(.0,.0,.039),.048,'Bronze',.091,n=6)
        lantern.tube((.0,.0,.031),(.0,.0,.269),.083,'Lamp glass',.12,n=6)
        lantern.tube((.0,.0,.269),(.0,.0,.349),.137,'Cast iron',.036,n=6)
        lantern.lump(.0,.0,.354,.034,.034,.041,'Gilt',n=5)
        lantern.light('Brama',(.0,-.167,.159),1.847,.213,'ffb85d')


def pediment(f):
    """S-shaped shoulders and rolled brick archivolts around the big round clock."""
    f.box(.0,.0,3.764,3.193,.733,.269,'Machine brick')
    f.box(.0,.0,3.573,3.271,.881,.084,'Terracotta')
    f.box(.0,.0,3.653,3.201,.833,.071,'Burnt clay')
    f.box(.0,.0,3.919,3.017,.669,.193,'Red sandstone')
    f.box(.0,.0,3.991,3.203,.764,.083,'Orange clay')
    f.box(.0,.0,4.337,1.491,.67,.711,'Machine brick')
    for side in (-1,1):
        shoulder = [(.661,4.763),(.766,4.707),(.781,4.469),(.837,4.314),
                    (.937,4.19),(1.046,4.113),(1.216,4.037),(1.481,3.976)]
        if side<0:
            shoulder = [(-x,z) for x,z in shoulder]
        poly = [(.661*side,3.943)]+shoulder+[(1.481*side,3.943)]
        f.prism(poly[::-side],-.317,.637,'Fired brick')
        for a,b in zip(shoulder,shoulder[1:]):
            f.beam((a[0],-.017,a[1]),(b[0],-.017,b[1]),.087,.839,'Orange clay')
            f.beam((a[0],-.453,a[1]-.046),(b[0],-.453,b[1]-.046),
                   .046,.097,'Terracotta')
        p = f.child(.744*side,.0,4.574)
        p.box(.0,.0,.0,.211,.747,.091,'Orange clay')
        p.box(.0,.0,.111,.176,.713,.161,'Fired brick')
        p.box(.0,.0,.214,.237,.789,.093,'Terracotta')
    z = 4.711
    f.tube((.0,-.351,z),(.0,.351,z),.756,'Machine brick',n=32)
    for d,r,tone in ((-.384,.741,'Orange clay'),(-.419,.707,'Burnt clay'),
                     (-.437,.671,'Terracotta'),(-.471,.616,'Fired brick'),
                     (-.531,.557,'Portico shadow')):
        f.tube((.0,-.337,z),(.0,d,z),r,tone,n=32)
    p = f.child(.0,-.534,z)
    clock(p,.449)
    for j in range(25):
        a = pi*j/24
        x,h = cos(a),sin(a)
        p.beam((.589*x,.039,.589*h),(.697*x,.039,.697*h),.027,.086,'Orange clay')
    p.tube((.0,.537,.727),(.0,.537,.973),.024,'Cast iron',n=6)
    p.lump(.0,.537,.823,.079,.079,.091,'Dark bronze',n=7)
    p.lump(.0,.537,.953,.032,.032,.037,'Gilt',n=6)
    f.box(.0,-.577,3.693,3.287,.517,.064,'Iron edge')
    lettering(f.child(.0,-.783,3.737))
    for i in range(25):
        x = (i-12)*.117
        f.box(x,-.374,3.479,.063,.227,.126,'Orange clay')
    f.light('Clock',(.0,-1.434,3.731),4.238,.513,'ffcf89',(.0,-.413,4.553))


def gate():
    f = city.child(name='Ogrodowa • iron gates')
    spandrel(f.child(d=-.321),2.954,1.813,1.371,.643,'Machine brick',n=28,lintel=.476)
    arch_courses(f.child(d=-.326),2.954,1.813,1.371,.254,.177,31,True)
    arch_courses(f.child(d=.326,turn=180.),2.954,1.813,1.371,.191,.071,19)
    grille(f.child(d=.091),2.927,1.799,1.364,True)
    for s in (-1,1):
        gatepost(f.child(1.811*s),.707,3.621,True)
        gatepost(f.child(3.903*s),.546,2.696,False)
        wicket = f.child(2.896*s)
        spandrel(wicket.child(d=-.217),1.481,1.199,.657,.437,'Fired brick',
                 n=14,lintel=.491)
        arch_courses(wicket.child(d=-.221),1.481,1.199,.657,.183,.114,19,True)
        grille(wicket,1.463,1.194,.646,False)
        for z,w,t,mat in ((2.084,.526,.077,'Burnt clay'),(2.217,.551,.049,'Orange clay'),
                          (2.343,.636,.097,'Red sandstone'),(2.431,.678,.073,'Burnt clay'),
                          (2.511,.703,.081,'Slate')):
            wicket.box(.0,.0,z,1.531,w,t,mat)
        for j in range(9):
            x = (j-4)*.141
            wicket.box(x,-.23,2.291,.071,.123,.083,'Orange clay')
        f.light('Reveals',(s*1.331,.0,.266),3.551,.236,'ffae55',
                (1.126*s,.0,2.397))
        f.light('Keystone',(s*1.306,-1.724,.217),6.134,.571,'ffb664',
                (.737*s,-.211,2.961))
        wicket.light('Ogrodowa',(.0,-.67,.111),4.028,.391,'ffb361',(.0,-.227,1.839))
    pediment(f)


def ground():
    p = city.child(name='Road bed')
    p.face([(-48.34,-82.,.0),(48.34,-82.,.0),(48.34,18.8,.0),(-48.34,18.8,.0)],'Cobble I')


def iron_window(f,w,h,rise,glaze,deep=False,columns=3):
    """Cast-iron transom. The bars stop at the segmental arch, clear of the brick."""
    shadow = 'Portico shadow'
    if deep:
        arch_courses(f,w,h,rise,.071,.069,11)
    arch(f.child(d=-.017),w,h,rise,.031 if not deep else .044,
         'Burnt clay',shadow,n=8)
    arch(f.child(d=-.032,z=.027),w-.057,h-.06,rise-.021,.0,'Cast iron',glaze,n=8)
    for i in range(1,columns):
        x = (.5-i/columns)*(w-.047)
        height = h-.037+rise*sqrt(max(.0,1.-(2.*x/w)**2))
        panel(f,x,-.051,.5*height,.019 if i*2==columns else .012,height,'Cast iron')
    for j in range(3 if h>.507 else 2):
        y = (j+1)*h/(3 if h>.507 else 2)
        panel(f,.0,-.053,y,w-.009,.022 if (j+1)%2==0 else .013,'Cast iron')
    f.box(.0,-.039,.0,w+.154,.117,.046,'Red sandstone')
    if deep:
        f.box(.0,-.069,-.056,w+.097,.131,.063,'Burnt clay')
        f.box(.0,-.073,-.014,w+.147,.153,.034,'Terracotta')


def merlons(f,a,b,h,n,tone='Machine brick'):
    """Overhanging corbels, blind machicolations and the pierced crown of the stair towers."""
    for z,m,k,mat in ((h-.547,.116,.076,'Burnt clay'),(h-.477,.181,.069,'Orange clay'),
                      (h-.121,.211,.127,tone),(h-.017,.269,.067,'Pale brick'),
                      (h+.057,.294,.081,'Burnt clay'),(h+.117,.314,.071,'Red sandstone')):
        f.box(.0,.0,z,a+m,b+m,k,mat)
    f.box(.0,.0,h-.189,a+.027,b+.029,.407,'Portico shadow')
    f.box(.0,.0,h+.131,a+.1,b+.1,.067,'Lead')
    for j in range(4):
        w,depth = (a,b) if j%2==0 else (b,a)
        p = spoke(f,.5*depth,j*pi/2.,h)
        count = 2*n-2
        pitch = w/count
        for i in range(count):
            x = (i+.5-count*.5)*pitch
            p.box(x,-.024,-.321,pitch*.466,.139,.276,tone)
            p.box(x,-.091,-.199,pitch*.724,.138,.149,'Orange clay')
            p.box(x,-.117,-.137,pitch*.916,.149,.073,'Terracotta')
        for i in range(n):
            x = (i-.5*(n-1))*w/(n-1)
            p.box(x,.0,.246,.231,.231,.217,tone)
            p.box(x,.0,.344,.271,.276,.056,'Red sandstone')
            p.box(x,.0,.391,.284,.287,.047,'Burnt clay')


def stairs(f,w,b,h,rng,principal=True):
    """One of the staircase towers of the long cotton-spinning mill."""
    floors = 5 if principal else 4
    s = (h-1.697)/floors
    f.box(.0,.0,.5*h-.293,w,b,h-.389,'Fired brick')
    f.box(.0,.0,.19,w+.119,b+.133,.43,'Worn stone')
    for k in range(floors+1):
        z = .373+k*s
        if k%2==0:
            f.box(.0,.0,z-.044,w+.139,b+.139,.09,'Orange clay')
            f.box(.0,.0,z-.071,w+.169,b+.169,.056,'Burnt clay')
    for j in range(4):
        span,depth = (w,b) if j%2==0 else (b,w)
        q = spoke(f,.5*depth,j*pi/2.)
        for sign in (-1,1):
            p = q.child(.431*span*sign)
            p.box(.0,.0,.5*h-.296,.293,.196,h-.47,'Machine brick')
            for k in range(8):
                z = .531+k*(h-.994)/8.
                p.box(.0,-.067,z,.234,.12,.061,'Red sandstone')
                p.box(.0,-.079,z+.076,.197,.119,.081,'Orange clay')
            p.box(.0,-.043,h-.741,.371,.176,.187,'Red sandstone')
        for k in range(floors):
            z = .419+k*s
            p = q.child(z=z)
            if k==0 and j==0:
                arch(p.child(z=-.404),.916,.957,.443,.093,'Burnt clay','Shutter',n=10)
                arch_courses(p.child(z=-.404),.913,.956,.443,.139,.134,15,True)
                for i in (-1,1):
                    panel(p,.219*i,-.019,.143,.369,.627,panes[3])
                    panel(p,.219*i,-.022,.133,.029,.617,'Walnut')
                continue
            if k in (0,2,4):
                # Paired lights under a single, keyed arch.
                arch(p.child(d=-.007,z=.037),1.129,.619*s,.273*s,.064,
                     'Red sandstone','Portico shadow',n=10)
                arch_courses(p.child(z=.036),1.127,.619*s,.276*s,.086,.129,15)
                for sign in (-1,1):
                    iron_window(p.child(.246*sign,-.051,.127),.363,.463*s,.171,
                                pane(rng,True),False,2)
            else:
                iron_window(p.child(z=.087),.644,.519*s,.276,pane(rng,True),True,4)
            if k:
                p.box(.0,-.044,.016,1.239,.127,.066,'Orange clay')
        for i in range(4):
            x = (i-1.5)*.363
            q.box(x,-.027,h-1.016,.217,.109,.233,'Red sandstone')
            panel(q,x,-.086,h-1.016,.136,.141,'Coal brick')
        if j in (0,3):
            q.light('Stairwell',(.0,-1.284,.19),12.746,.719,
                    'ffab54',(.0,-.119,2.873))
    merlons(f,w,b,h-.437,6 if principal else 5)


def mill_face(f,w,h,floors,bays,rng,detail=True,mat='Machine brick'):
    pitch = w/bays
    step = (h-.349)/floors
    for i in range(bays):
        p = f.child((i+.5)*pitch-.5*w)
        if not i:
            p.box(-pitch*.5,.0,h*.5,.137,.216,h,mat)
        p.box(pitch*.5,.0,h*.5,.147,.217,h,mat)
        p.box(pitch*.5,-.077,h-.211,.209,.171,.317,'Red sandstone')
        p.box(pitch*.5,-.083,.276,.199,.206,.583,'Burnt clay')
        for k in range(floors):
            q = p.child(z=.309+k*step)
            w0 = min(.744,pitch*.646)
            color0 = pane(rng,(k==0 or i%5==3))
            if bays==7 and i==5 and k==2:
                color0 = panes[0]
            iron_window(q,w0,step*.537,step*.211,color0,detail and (k in (0,floors-1)),
                        4 if w0>.587 else 3)
            q.box(.0,-.036,-.114,w0+.039,.109,.079,'Fired brick')
            if detail:
                for j in (-1,1):
                    q.box(j*(w0*.5+.093),-.041,.343*step,.051,.11,.756*step,
                          'Red sandstone')
                if k in (1,3):
                    q.box(pitch*.5,-.081,-.116,.216,.137,.117,'Red sandstone')
    for z,t,k,tone in ((.117,.104,.171,'Worn stone'),(h-.127,.157,.099,'Burnt clay'),
                       (h-.047,.207,.071,'Terracotta'),(h,.181,.071,'Fired brick')):
        f.box(.0,-.046,z,w+.091,t,k,tone)
    for i in range(bays*4):
        f.box(((i+.5)/(4*bays)-.5)*w,-.069,h-.181,.083,.127,.094,'Orange clay')
    if detail:
        for x in (-.34*w,.09*w,.361*w):
            f.light('Brick wash',(x,-1.497,.187),10.176,.917,'ffb861',(x,.0,2.137))


def spinning_mill():
    rng = Random(1878)
    f = city.child(name='Przędzalnia • spinning mill')
    stairs(f.child(-5.061,5.711),2.393,2.456,7.419,rng)
    stairs(f.child(-18.147,5.779),2.096,2.157,6.199,rng,False)
    w,b,h = 12.386,3.571,5.473
    mill = f.child(-11.551,6.947)
    mill.box(.0,.0,h*.5,w,b,h,'Machine brick')
    mill_face(mill.child(d=-b*.5),w,h,5,13,rng)
    mill.box(.0,.0,h+.009,w+.143,b+.14,.079,'Lead')
    hip(mill.child(z=h+.047),w+.139,b+.157,.239,'Slate')
    # A continuous monitor roof lights the upper floor.
    mill.box(.0,.0,h+.299,w-.391,1.074,.52,'Iron edge')
    for i in range(34):
        p = mill.child(((i+.5)/34.-.5)*(w-.471),-.537,h+.247)
        panel(p,.0,-.013,.166,.283,.226,pane(rng,True))
    hip(mill.child(z=h+.547),w-.261,1.351,.173,'Lead',.027)
    for i in range(9):
        x = -5.33+1.331*i
        d = 1.139 if i%2 else -.947
        mill.tube((x,d,h+.1),(x,d,h+.474),.069,'Tin sheet',n=7)
        mill.tube((x,d,h+.437),(x,d,h+.503),.094,'Zinc',n=7)
    for x in (-14.486,-8.237):
        p = mill.child(x+11.551,-1.831)
        p.box(.0,.0,h*.5,.413,.379,h+.196,'Fired brick')
        p.box(.0,.0,h+.011,.614,.514,.117,'Red sandstone')
        hip(p.child(z=h+.066),.621,.623,.173,'Lead')


def high_weaving():
    rng = Random(1889)
    p = city.child(-.516,13.684,name='Tkalnia • weaving sheds')
    w,b,h = 6.857,7.669,3.607
    p.box(.0,.0,h*.5,w,b,h,'Old brick')
    facing = p.child(d=-b*.5)
    mill_face(facing,w,h,3,7,rng,False,'Old brick')
    mill_face(p.child(x=-w*.5,turn=-90.),b,h,3,7,rng,False,'Old brick')
    facing.prism([(-w*.5,h),(w*.5,h),(.0,h+1.416)],-.016,b,'Old brick')
    # Both pitched planes overhang the brick gable. Leave the end open
    # so the clerestory windows are visible from the courtyard.
    a = w*.5+.177
    for s in (-1,1):
        roof = [(.0,-b*.5-.217,h+1.564),(s*a,-b*.5-.217,h+.063),
                (s*a,b*.5+.169,h+.063),(.0,b*.5+.169,h+1.564)]
        p.face(roof[::s],'Grey seams')
    for s in (-1,1):
        facing.beam((s*(w*.5+.09),-.113,h),(.0,-.113,h+1.483),.126,.214,'Red sandstone')
        facing.beam((s*(w*.5+.149),-.114,h+.084),(.0,-.114,h+1.589),.097,.239,'Slate')
    for j in range(-2,3):
        q = facing.child(.817*j,-.031,h+.127)
        iron_window(q,.514,.659-.236*abs(j),.236,pane(rng,True),False)
    for k in range(13):
        d = ((k+.5)/13.-.5)*b
        for s in (-1,1):
            p.tube((s*a,d,h+.069),(.0,d,h+1.573),.019,'Tin sheet',n=5)
    # North lights follow the standing seams. The panes sit just proud of the slate.
    for s in (-1,1):
        def roof_level(t,d,lift):
            return s*a*t,d,h+1.564-1.501*t+lift
        for mid in (-3,2):
            low,high = (.5+mid)*b/13.-1.141,(.5+mid)*b/13.+1.141
            for t in (.347,.68):
                p.tube(roof_level(t,low,.049),roof_level(t,high,.049),.036,'Zinc',n=5)
            for k in range(5):
                d = low+(high-low)*k*.25
                p.tube(roof_level(.347,d,.052),roof_level(.68,d,.052),.029,'Lead',n=5)
                if k:
                    prev = d-(high-low)*.25
                    glass = panes[0] if (k+mid)%4 else panes[2]
                    p.face([roof_level(t,v,.044) for t,v in
                            ((.347,prev),(.68,prev),(.68,d),(.347,d))][::s],glass)
    for x,w,h,mat in ((-11.299,13.996,3.514,'Fired brick'),(8.657,10.927,3.191,'Old brick')):
        q = city.child(x,12.417,name='Tkalnia • weaving sheds')
        q.box(.0,.0,h*.5,w,4.659,h,mat)
        mill_face(q.child(d=-2.33),w,h,3,round(w/1.12),rng,False,mat)
        hip(q.child(z=h),w+.181,4.856,.576,'Slate',.143)


def smokestack(f,h,r,detail=True):
    """A battered shaft and corbelled lip, with iron bands and a ladder."""
    f.box(.0,.0,h*.083,2.621*r,2.621*r,h*.173,'Fired brick')
    f.box(.0,.0,h*.164,2.846*r,2.846*r,h*.027,'Red sandstone')
    n = 24 if detail else 16
    profile(f,[(.171*h,1.249*r),(.231*h,1.103*r),(.277*h,r),(.896*h,.681*r),
               (.917*h,.717*r),(.949*h,.726*r),(.97*h,.817*r),(h,.843*r)],
            'Machine brick',n)
    for i in range(11):
        t = .251+i*.0679
        a = r*(1.051-.51*(t-.251))
        profile(f,[(t*h-.023,a),(t*h+.023,a)],'Iron edge',n)
    profile(f,[(h-.091,.864*r),(h,.864*r),(h,.603*r),(h-.416,.571*r)],
            'Burnt clay',n)
    f.tube((.0,.0,h-.439),(.0,.0,h-.403),r*.584,'Portico shadow',n=n)
    if detail:
        for i in range(16):
            q = spoke(f,.761*r,i*pi/8,h*.951)
            q.box(.0,.0,.011,.069,.094,.159,'Terracotta')
        for s in (-1,1):
            f.tube((r*1.107,.074*s,h*.267),(.809*r,.074*s,h*.969),.011,'Cast iron',n=4)
        for i in range(39):
            t = i/38.
            x,z = (1.107-.298*t)*r,(.267+.702*t)*h
            f.tube((x,-.073,z),(x,.073,z),.009,'Cast iron',n=4)
        f.light('Chimney',(-1.273,-.719,1.411),14.760,.771,'ffa455',(.0,.0,4.881))


def works():
    spinning_mill()
    high_weaving()
    f = city.child(name='Bawełna • chimneys')
    smokestack(f.child(4.041,6.863),8.143,.542)
    smokestack(f.child(-14.173,15.699),5.637,.444,False)


def figure(f, h, mat, pose=1., ornate=False):
    """Folded robes, bent arms and an off-centre head for the statuary groups."""
    n = 16 if ornate else 9
    profile = ((.025, -.033, .166), (.214, .014, .129), (.397, -.016, .122),
               (.559, -.025, .092), (.681, .018, .118), (.757, .021, .106), (.814, .036, .038))
    vs, fs = [], []
    for j, (z, x, r) in enumerate(profile):
        for i in range(n):
            a = 2*pi*i/n
            k = j*n+i
            fold = r*(1.129 if i%2 else .867)
            vs.append((h*(x*pose+fold*cos(a)), h*(.78*fold*sin(a)+.015), z*h))
            if j:
                next_i = j*n+(i+1)%n
                fs.append((k-n, next_i-n, next_i, k))
    f.shape(vs, fs, mat)
    f.lump(.051*h*pose, .013*h, .883*h, .083*h, .083*h, h*.115, mat, n=9, bands=4)
    f.lump(.054*h*pose, .043*h, .923*h, .094*h, .088*h, h*.085, mat, n=7, bands=3)
    for side in (-1, 1):
        a = (h*.086*side, 0, h*.735)
        b = (h*.204*side, -.051*h, h*(.588 if side*pose>0 else .649))
        reach = (.341 if ornate else .153)*h
        c = (side*reach, -.151*h, (.553 if side*pose>0 else .733)*h)
        f.tube(a, b, .054*h, mat, .036*h, 6)
        f.tube(b, c, .037*h, mat, .026*h, 6)
        f.lump(*c, .032*h, .043*h, .036*h, mat, n=5, bands=2)



def corinthian(f,h,r,detail=True):
    """A tapered shaft, stacked torus base, acanthus leaves and offset volutes."""
    f.box(0.,0.,.037,2.727*r,2.727*r,.081,'Porcelain')
    neck = h-1.937*r
    profile(f,[(.074,r*1.246),(.097,r*1.337),(.124,r*1.292),
               (.136,r*1.13),(.164,r*1.181),(.191,r),
               (h*.314,.991*r),(neck,.827*r),(neck+.037,r*.971)],
            'Porcelain',14 if detail else 9)
    profile(f,[(neck+.017,.919*r),(neck+.697*r,1.01*r),(h-.067,1.261*r)],
            'Pale carving',10)
    f.box(.0,.0,h-.027,2.929*r,2.939*r,.081,'Porcelain')
    if not detail:
        return
    for i in range(8):
        a = i*pi/4
        q = spoke(f,.821*r,a,neck+.027)
        q.tube((0.,0.,0.),(0.,-.389*r,.867*r),.119*r,
               'Pale carving',.271*r,n=5)
        q.lump(.0,-.41*r,.921*r,.247*r,.274*r,.292*r,'Porcelain',n=5,bands=2)
        if i%2:
            q.tube((0.,-.393*r,.977*r),(0.,-.741*r,1.227*r),.131*r,
                   'Ivory',.164*r,n=5)
            q.lump(.0,-.798*r,1.178*r,.273*r,.288*r,.241*r,'Porcelain',n=6)


def urn(f):
    profile(f,[(.0,.084),(.047,.091),(.073,.037),(.149,.049),
               (.196,.091),(.289,.129),(.341,.099),(.36,.126),
               (.389,.126),(.419,.071),(.449,.029)],'Ivory',9)
    f.lump(.0,.0,.451,.046,.046,.067,'Porcelain',n=6,bands=2)


def festoon(f,w):
    for j in range(11):
        t = j/10.
        z = -.133*4*t*(1.-t)
        f.lump((t-.5)*w,.0,z,.071,.051,.047,'Sandstone',n=5,bands=2)
    for s in (-1,1):
        f.box(.484*w*s,.0,-.011,.08,.106,.096,'Pale carving')
        f.tube((.484*w*s,.0,.0),(.457*w*s,-.013,-.169),.044,'Ivory',.019,n=5)


def stone_rail(f,w,n):
    f.box(.0,.0,.024,w,.117,.057,'Ivory')
    f.box(.0,.0,.261,w+.031,.121,.067,'Pale carving')
    for i in range(n):
        p = f.child(((i+.5)/n-.5)*w)
        profile(p,[(.0,.039),(.057,.031),(.094,.043),(.143,.029),
                   (.197,.017),(.239,.029)],'Porcelain',6)


def ballroom(f,w,h,glass,arched=True,rich=True):
    rise = .49*w if arched else .057
    r = w*.5
    arch(f,w,h,rise,.076,'Ivory','Shade',deep=rich)
    arch(f.child(d=-.019,z=.023),w-.051,h-.061,rise*.926,.031,
         'Walnut',glass,n=9)
    f.box(.0,-.061,h,w+.161,.129,.043,'Pale carving')
    panel(f,.0,-.053,h*.5,.029,h,'Walnut')
    for j in range(3):
        panel(f,.0,-.054,h*(.294+j*.331),w,.027,'Walnut')
    if arched:
        for k in range(1,6):
            a = k*pi/6.
            f.beam((.0,-.047,h),(r*cos(a),-.047,h+rise*sin(a)),
                   .017,.027,'Walnut')
    f.box(.0,-.066,-.039,w+.231,.179,.091,'Pale carving')
    if rich:
        p = f.child(z=h+rise)
        p.prism([(-.063,-.03),(.063,-.03),(.101,.167),(-.101,.167)],
                -.164,.177,'Porcelain')
        for s in (-1,1):
            q = f.child(s*(r+.074))
            q.box(.0,-.021,h*.5,.056,.106,h,'Ivory')
            q.box(.0,-.041,h-.049,.109,.137,.134,'Pale carving')
            q.box(.0,-.041,.051,.111,.136,.114,'Pale carving')
            p.lump(.137*s,-.073,.061,.059,.051,.077,'Limestone',n=6)
            p.beam((s*.231,-.073,-.036),(s*.126,-.073,.047),.039,.066,'Limestone')


def stone_front(f,w,h,n,rng,grand=False,statues=False):
    bay = w/n
    for i in range(n):
        x = (i+.5)*bay-w*.5
        p = f.child(x)
        center = abs(x)<.4
        if center and grand:
            arch(p.child(z=.011),.711,.826,.316,.117,'Ivory','Walnut',deep=True)
            arch(p.child(z=.077,d=-.022),.597,.696,.326,.023,'Walnut',panes[2])
            for j in (-1,1):
                panel(p,j*.141,-.063,.427,.227,.622,'Walnut')
                panel(p,j*.141,-.072,.481,.202,.356,'Smoke glass')
                p.lump(j*.041,-.091,.347,.019,.019,.026,'Gilt',n=5)
        else:
            ballroom(p.child(z=.227),.523,.571,pane(rng),True,False)
        ballroom(p.child(z=1.643),min(.633,bay*.584),.971,pane(rng,True),True,True)
        if grand:
            stone_rail(p.child(d=-.234,z=1.439),bay,7)
            festoon(p.child(d=-.147,z=3.239),.719)
            p.box(.0,-.034,3.666,.699,.131,.413,'Ivory')
            p.box(.0,-.041,3.666,.563,.141,.317,'Sandstone')
            p.box(.0,-.057,3.666,.463,.141,.246,'Shade')
            panel(p,.0,-.137,3.667,.417,.209,pane(rng))
            panel(p,.0,-.144,3.666,.036,.227,'Walnut')
        else:
            p.box(.0,-.061,3.476,.629,.144,.291,'Pale carving')
            panel(p,.0,-.143,3.471,.501,.196,pane(rng))
            if i%2:
                p.prism([(-.411,3.071),(.411,3.071),(.0,3.226)],-.137,.156,'Limestone')
            else:
                festoon(p.child(d=-.127,z=3.197),.694)
        if statues and i%3==1:
            p.box(.0,-.263,h+.046,.374,.286,.196,'Ivory')
            figure(p.child(d=-.283,z=h+.114),.614,'Pale carving',(-1)**i)
    for j in range(n+1):
        x = w*(j/n-.5)
        p = f.child(x)
        p.box(.0,-.037,.726,.246,.137,1.346,'Limestone')
        for k in range(6):
            p.box(.0,-.079,.171+.189*k,.273,.107,.174,'Pale carving')
        if grand:
            corinthian(p.child(d=-.183,z=1.384),2.591,.097,j in (0,n))
            p.box(.0,-.091,4.009,.376,.391,.176,'Pale carving')
            if not j or j==n:
                p.box(.0,-.039,h+.107,.331,.347,.246,'Ivory')
                urn(p.child(d=-.034,z=h+.23))
        else:
            p.box(.0,-.063,2.543,.216,.164,2.41,'Ivory')
            p.box(.0,-.147,2.513,.137,.056,1.82,'Pale carving')
            p.box(.0,-.096,1.464,.301,.259,.137,'Porcelain')
            p.box(.0,-.096,3.593,.297,.237,.113,'Porcelain')
            p.box(.0,-.099,3.739,.387,.281,.114,'Limestone')
            p.lump(.0,-.243,3.537,.117,.089,.143,'Pale carving',n=6)
    for i in range(4*n):
        f.box(w*((i+.5)/(4*n)-.5),-.139,h-.069,.103,.191,.121,'Pale carving')


def mansion(f,w,b,h,n,rng,grand,wing=False):
    f.box(.0,.0,.5*h,w,b,h,'Limestone wall')
    m = .369 if grand else .136
    for z,lip,k,tone in ((.171,.181,.366,'Worn stone'),(.319,.196,.097,'Sandstone'),
                         (1.189,.216,.061,'Pale carving'),(1.251,.294,.097,'Ivory'),
                         (1.341,.361+m,.089,'Pale carving'),(h-.193,.171,.107,'Ivory'),
                         (h-.096,.263,.117,'Limestone'),(h-.021,.411,.071,'Porcelain'),
                         (h+.056,.516,.104,'Ivory'),(h+.129,.559,.057,'Lead')):
        f.box(.0,.0,z,w+lip,b+lip,k,tone)
    stone_front(f.child(d=-b*.5),w,h,n,rng,grand,True)
    if grand or wing:
        stone_front(f.child(x=-w*.5,turn=-90.),b,h,n if grand else 3,rng,grand)
    if grand:
        for j in range(4):
            f.box(.0,-b*.5-.486+.043*j,.021+.063*j,1.571-.067*j,.611-.104*j,.069,
                  'Pale courses')
    for s in (-1,1):
        p = f.child(s*w*.269,-b*.5)
        p.light('Ogrodowa marble',(.0,-1.291,.386),7.69,.574,'ffcc7e',
                (.0,-.276,3.044))


def mansard(f,w,b,h,rng):
    levels = ((.0,.0),(.146,.067),(.773,.369),(1.056,.649),(1.447,1.697))
    for j,((t,q),(u,r)) in enumerate(zip(levels,levels[1:])):
        def corners(z,x):
            return [(s*(w*.5-x),k*(b*.5-.689*x),h+z) for s,k in
                    ((-1,-1),(1,-1),(1,1),(-1,1))]
        fs = [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
        if j==len(levels)-2:
            fs.append((4,5,6,7))
        f.shape(corners(t,q)+corners(u,r),fs,'Lead' if j<3 else 'Slate')
    f.box(.0,.0,h+1.084,w-1.223,b-.783,.061,'Tin sheet')
    for i in range(round(w/.231)):
        x = (i+.5)*.231-w*.5
        if abs(x)>w*.5-.683:
            continue
        f.tube((x,-.5*b,h),(x,-.5*b+.429,h+1.071),.011,'Slate',n=4)
    for i in range(max(3,round(w/1.279))):
        d = max(3,round(w/1.279))
        x = ((i+.5)/d-.5)*(w-.691)
        p = f.child(x,-b*.5+.1,h+.066)
        p.box(.0,.114,.319,.639,.574,.673,'Slate')
        p.prism([(-.331,.617),(.331,.617),(.0,.963)],-.177,.59,'Slate')
        arch(p.child(d=-.186,z=.117),.333,.321,.194,.084,'Ivory',
             pane(rng,True),n=7,deep=True)
        p.box(.0,-.247,.381,.029,.037,.491,'Walnut')
        p.box(.0,-.244,.431,.363,.034,.031,'Walnut')
        p.lump(.0,-.227,.766,.067,.073,.161,'Pale carving',n=6)
        for s in (-1,1):
            p.beam((s*.344,-.161,.66),(.0,-.161,.981),.043,.144,'Tin sheet')
            p.lump(.261*s,-.156,.103,.113,.094,.101,'Pale carving',n=6)
    for j in (-1,1):
        p = f.child(j*w*.227,.181,h+1.089)
        p.box(.0,.0,.276,.284,.227,.851,'Grey seams')
        p.box(.0,.0,.726,.361,.314,.094,'Tin sheet')


def palace_dome(f):
    """Green standing seams rise to an octagonal lantern. A broken pediment
    carries the armorial cartouche and two allegorical figures."""
    base = f.child(z=4.297)
    profile(base,[(.0,1.733),(.199,1.743),(.343,1.497),(.511,1.473)],
            'Pale carving',24)
    levels = [(.391,1.643),(.497,1.617),(.589,1.411),(.869,1.383),
              (1.251,1.343),(1.593,1.197),(1.863,.984),(2.041,.691),(2.114,.436)]
    profile(base,levels,'Green copper',36)
    for k in range(18):
        a = k*pi/9.
        base.line([radial(r+.011,a,z) for z,r in levels],.019,
                  'Copper seam' if k%3 else 'Old copper',n=5)
    for side in (-1,1):
        p = base.child(side*1.026,-1.431,.153)
        p.box(.0,.0,.093,.447,.339,.191,'Pale carving')
        figure(p.child(z=.173,turn=-17.*side),.764,'Porcelain',-side,True)
        urn(base.child(1.171*side,1.139,.071))
    panel0 = base.child(.0,-1.594)
    panel0.prism([(-1.106,.034),(1.106,.034),(.91,.219),(.511,.679),
                  (.0,.969),(-.511,.679),(-.91,.219)],-.189,.416,'Ivory')
    for side in (-1,1):
        p = panel0.child(.837*side)
        p.lump(.0,-.236,.159,.201,.116,.134,'Limestone',n=6)
        p.beam((.0,-.231,.213),(-.374*side,-.231,.654),.126,.226,'Porcelain')
        p.lump(-.481*side,-.264,.669,.13,.089,.149,'Pale carving',n=8)
    shield = panel0.child(.0,-.241,.393)
    shield.tube((.0,.0,.0),(.0,-.117,.0),.341,'Sandstone',n=18)
    shield.tube((.0,-.116,.0),(.0,-.136,.0),.264,'Shade',n=18)
    ring(shield.child(d=-.174),.343,.077,'Porcelain',18)
    star(shield.child(d=-.149),.237,'Ivory')
    shield.lump(.0,-.081,.493,.116,.127,.143,'Limestone',n=7)
    p = base.child(z=2.107)
    profile(p,[(.0,.434),(.071,.477),(.137,.284),(.196,.211),(.484,.204),
               (.534,.289),(.604,.297),(.673,.181),(.817,.096)],'Old copper',8)
    for i in range(8):
        q = spoke(p,.194,i*pi/4.,.194)
        panel(q,.0,-.014,.139,.104,.206,panes[4])
        q.tube((.081,.0,.0),(.081,.0,.319),.029,'Copper seam',n=6)
    p.tube((.0,.0,.753),(.0,.0,1.278),.046,'Gilt',.009,n=8)
    p.lump(.0,.0,.926,.094,.091,.104,'Gold leaf',n=8)
    base.light('Copper',(-2.093,-1.711,.626),10.731,.913,'bbdcff',(.0,.0,1.113))


def palace():
    rng = Random(1903)
    f = city.child(7.431,1.059,name='Ogrodowa • Poznański Palace')
    mansion(f,3.237,3.163,4.216,3,rng,True)
    palace_dome(f)
    wing = f.child(5.903,.681)
    mansion(wing,8.591,3.674,3.921,8,rng,False)
    mansard(wing,8.993,4.073,4.061,rng)
    far = f.child(11.684,.331)
    mansion(far,3.046,3.614,4.017,3,rng,False)
    mansard(far,3.56,4.093,4.161,rng)
    # Return wing around the inner court.
    p = f.child(.614,4.541,.0,-90.)
    mansion(p,5.924,2.744,3.386,6,rng,False)
    mansard(p,6.323,3.141,3.53,rng)


def visitor(f,rng,h=.346,seated=False,child=False):
    h *= rng.uniform(.86,1.121)*(.737 if child else 1.)
    cloth = rng.choice(('Teal','Canary','Lapis','Scarlet','White paint','Emerald',
                        'Orange','Wool','Lapis','Sage','Black paint','Muted blue'))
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
    hair = rng.choice(('Walnut','Walnut','Mast','Black paint','Oak','Enamel','Zinc'))
    body.lump(.0,.017*h,.931*h,.149*h,.149*h,.137*h,hair,n=6)
    if rng.random()<.177:
        body.tube((.0,.0,.964*h),(.0,.0,1.049*h),.184*h,cloth,.116*h,n=6)
    if rng.random()<.251 and not child:
        body.box(.187*h,-.087*h,.309*h,.176*h,.263*h,.267*h,'Canvas')


def gaslight(f,h=1.196,twin=False,active=True):
    p = f.child(name='Ogrodowa • street lighting')
    profile(p,[(.0,.109),(.069,.107),(.1,.077),(.193,.069),(.271,.053),
               (.336,.053),(.379,.026),(h-.1,.021),(h-.047,.034),(h,.029)],
            'Cast iron',8)
    for s in ((-1,0,1) if twin else (0,)):
        if s:
            p.line([(.0,.0,h-.347),(.177*s,.0,h-.239),(.197*s,.0,h-.091)],
                   .019,'Cast iron',n=5)
            p.line([(.0,.0,h-.196),(.084*s,.0,h-.167),(.193*s,.0,h-.193)],
                   .013,'Bronze',n=5)
        q = p.child(.197*s,.0,h-.131*abs(s))
        q.tube((.0,.0,-.049),(.0,.0,.037),.034,'Bronze',.069,n=6)
        q.tube((.0,.0,.034),(.0,.0,.231),.063,'Lamp glass',.094,n=6)
        q.tube((.0,.0,.216),(.0,.0,.291),.12,'Cast iron',.039,n=6)
        q.lump(.0,.0,.294,.021,.021,.039,'Gilt',n=5,bands=2)
    if active:
        p.light('Ogrodowa',(.0,.0,h+.079),4.261 if twin else 3.029,.28,'ffa757')


def bench(f):
    for x in (-.274,.274):
        f.line([(x,-.071,.0),(x,-.071,.136),(x,.097,.141),(x,.091,.0)],
               .017,'Cast iron',n=5)
        f.tube((x,.071,.0),(x,.119,.336),.013,'Cast iron',n=4)
    for j in range(4):
        f.box(.0,-.078+.051*j,.153,.81,.043,.024,'Teak')
    for j in range(3):
        f.box(.0,.084+.014*j,.211+.051*j,.806,.023,.044,'Oak')


def tram_body(f,outline,z0,z1,mat):
    n = len(outline)
    pts = [(x,d,z) for z in (z0,z1) for x,d in outline]
    fs = [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    fs.extend((tuple(reversed(range(n))),tuple(range(n,2*n))))
    f.shape(pts,fs,mat)


def tram(f):
    """Heritage tram. Slatted doors, route disk and a diamond collector."""
    outline = [(-1.441,-.369),(1.441,-.369),(1.723,-.277),(1.773,-.161),
               (1.773,.161),(1.723,.277),(1.441,.369),(-1.441,.369),
               (-1.723,.277),(-1.773,.161),(-1.773,-.161),(-1.723,-.277)]
    f.box(.0,.0,.189,3.157,.524,.214,'Cast iron')
    for a,b,tone,m in ((.209,.263,'Burnt clay',1.009),(.263,.609,'Scarlet',1.),
                       (.594,.624,'Canary',1.013),(.621,1.013,'Cream paint',1.),
                       (1.014,1.054,'Canary',1.021),(1.053,1.112,'Lead',1.043),
                       (1.107,1.171,'Slate',.986)):
        tram_body(f,[(m*x,m*d) for x,d in outline],a,b,tone)
    f.box(.0,.0,1.161,2.277,.481,.143,'Tin sheet')
    f.box(.0,.0,1.239,2.414,.529,.064,'Lead')
    for s in (-1,1):
        p = f.child(turn=(s+1)*90.)
        for k in range(7):
            x = (k-3)*.281
            panel(p,x,-.381,.817,.256,.326,'Walnut')
            panel(p,x,-.389,.816,.223,.29,'Carriage light' if k%3!=1 else 'Smoke glass')
            panel(p,x,-.391,.89,.231,.027,'Oak')
            panel(p,x,-.396,.439,.213,.197,'Burnt clay')
            panel(p,x,-.407,.439,.19,.176,'Scarlet')
        for j in (-1,1):
            q = p.child(1.193*j,-.379)
            q.box(.0,.0,.613,.433,.031,.767,'Cast iron')
            for k in (-1,1):
                panel(q,.096*k,-.02,.607,.174,.711,'Teak')
                panel(q,.096*k,-.026,.797,.137,.291,'Smoke glass')
                panel(q,.096*k,-.031,.426,.08,.244,'Walnut')
                q.box(.233*k,-.046,.611,.018,.023,.613,'Gilt')
            q.box(.0,-.014,.216,.453,.14,.043,'Cast iron')
            for x in (.646,.917):
                p.tube((j*x,-.161,.151),(j*x,-.309,.151),.146,'Black paint',n=10)
                p.tube((j*x,-.316,.151),(j*x,-.327,.151),.091,'Iron edge',n=8)
        q = f.child(1.774*s,.0,.0,90.*s)
        panel(q,.0,-.011,.817,.28,.314,'Walnut')
        panel(q,.0,-.019,.817,.247,.277,'Carriage light')
        q.box(.0,-.067,.229,.713,.139,.067,'Cast iron')
        for j in (-1,1):
            # The short glazed bevels turn out toward the rails.
            theta = atan2(-.096,.283)*180./pi
            p = f.child(1.583*s,.323*j,.0,-theta*s*(-j)+90.*(1+j))
            panel(p,.0,-.011,.824,.261,.296,'Walnut')
            panel(p,.0,-.017,.824,.216,.261,'Smoke glass')
            q.lump(.171*j,-.031,.34,.039,.036,.041,'Signal red' if s>0 else 'Lamp glass',
                   n=6)
        q.tube((.0,-.011,.471),(.0,-.079,.471),.091,'Cast iron',n=10)
        q.tube((.0,-.079,.471),(.0,-.104,.471),.071,'Lamp glass',n=10)
        q.tube((.0,.126,1.222),(.0,.0,1.222),.159,'White paint',n=16)
        ring(q.child(d=-.019,z=1.222),.09,.021,'Enamel',16)
        if s<0:
            q.light('Headlight',(.0,-.301,.447),2.769,.24,'ffcd8d',(.0,-.961,.0))
    for j in (-1,1):
        p = f.child(d=.121*j)
        for s in (-1,1):
            p.line([(.0,.0,1.243),(.417*s,.0,1.481),(.0,.0,1.764)],.016,'Cast iron',n=4)
    f.box(.0,.0,1.769,.109,.567,.034,'Cast iron')


def ogrodowa():
    street = city.child(z=.009,name='Marble tiles • Ogrodowa')
    wire = city.child(name='Ogrodowa • tram line')
    # Double steel rails in the granite setts and a quieter walking lane by the palace.
    paver(street,.0,-3.736,.0,86.31,2.754,'Cobble II')
    for d in (-2.317,-5.163):
        paver(street,.0,d,.0,86.317,.127,'Pale courses')
    for d in (-3.181,-4.331):
        for s in (-1,1):
            paver(street,.0,d+.177*s,.007,86.37,.094,'Basalt')
            paver(street,.0,d+.177*s,.012,86.43,.041,'Tin')
        wire.tube((-43.139,d,1.823),(43.119,d,1.823),.007,'Cast iron',n=4)
    for j in range(-7,7):
        x = 6.193*j+2.719
        p = wire.child(x,-2.194)
        p.tube((.0,.0,.0),(.0,.0,2.29),.034,'Cast iron',.021,n=7)
        p.tube((.0,.0,.0),(.0,.0,.364),.071,'Iron edge',.046,n=6)
        p.lump(.0,.0,2.314,.039,.039,.066,'Gilt',n=6)
        p.tube((.0,.0,1.886),(.0,-2.43,1.886),.02,'Cast iron',n=4)
        p.tube((.0,.0,2.247),(.0,-2.43,1.886),.013,'Cast iron',n=4)
        for d in (-.987,-2.137):
            p.box(.0,d,1.843,.061,.041,.099,'Iron edge')
    for x in (-15.763,-.464,17.717):
        for j in range(8):
            paver(street,x,-2.479-.344*j,.004,1.363,.159,'Pale courses')
    for i in range(53):
        x = (i-26)*.754
        for j in range(3):
            paver(street,x,-1.964+j*.637,-.001,.729,.606,
                  'Cobble III' if (i+j*3)%7 else 'Pale courses')
    for x in (-17.647,-12.69,-9.413,-6.664,-2.106,4.856,8.917,12.961,17.129,21.146):
        gaslight(wire.child(x,-1.897),1.267,True)
    tram(city.child(3.736,-4.331,.026,name='Linia 0 • tram'))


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
            visitor(seat.child(z=.076,turn=175.),rng,.323,True)
    if lit:
        f.light('Dziedziniec',(.011,-.067,.31),.707,.124,'ffd883')


def linden(f,h,r,rng,close=False):
    street_linden(f,h,r,rng,close,name='Łódź')


def grille_run(f,width,count):
    for j in range(count+1):
        x = width*(j/count-.5)
        p = f.child(x)
        p.box(.0,.0,.496,.281,.314,1.173,'Old brick')
        p.box(.0,.0,.113,.336,.344,.249,'Worn stone')
        p.box(.0,.0,1.047,.349,.423,.111,'Red sandstone')
        hip(p.child(z=1.11),.397,.457,.146,'Lead')
        p.lump(.0,.0,1.249,.049,.049,.057,'Gilt',n=6)
        if j:
            w = width/count
            q = p.child(-.5*w)
            q.box(.0,.0,.087,w,.207,.171,'Worn stone')
            for z in (.191,.267,.781,.939):
                q.box(.0,.0,z,w,.057,.041,'Cast iron')
            n = max(4,round(w/.123))
            for k in range(n):
                u = w*((k+.5)/n-.5)
                q.box(u,.0,.579,.019,.027,.839,'Cast iron')
                if k%2==0:
                    q.tube((u,.0,.957),(u,.0,1.081),.031,'Iron edge',.006,n=4)


def laneway():
    """Keep the axial view through the wrought iron leaves open into the café court."""
    f = city.child(name='Bawełna • café court')
    rng = Random(703)
    grille_run(f.child(-11.736,.0),15.31,9)
    grille_run(f.child(4.986,.0),1.374,1)
    for x in (-18.414,-17.023,-15.373,-14.181,-12.934,-10.366,-8.93,-7.717,-5.681):
        parasol(f.child(x,3.879,.0,rng.uniform(-131.,139.)),
                rng.choice(('Canvas','Sail','Blush')),.491,rng,x in (-15.373,-10.366,-5.681))
    for x in (-5.691,-2.473,-1.441,1.657,2.637,4.864):
        parasol(f.child(x,8.846,.0,rng.uniform(-146.,149.)),
                rng.choice(('Cream paint','Sail','Canary')),.443,rng,x in (-2.473,4.864))
    for x in (-18.113,-13.761,-10.177,-7.131,-4.734):
        gaslight(f.child(x,2.717),1.249,True)
        bench(f.child(x+.597,1.447,.0,180.))
    for x in (-4.986,-1.287,1.156,3.134):
        gaslight(f.child(x,7.786),1.119)
    for j in range(45):
        x = rng.uniform(-18.647,-4.361)
        d = rng.uniform(1.217,3.213)
        visitor(f.child(x,d,.0,rng.uniform(-179.,171.)),rng)
    for j in range(33):
        x = rng.uniform(-3.479,2.917)
        d = rng.uniform(3.166,8.316)
        visitor(f.child(x,d,.0,rng.uniform(-179.,171.)),rng)
    for x,d,a in ((-.614,2.011,16.),(-.381,1.911,-46.),(.431,.763,167.),
                  (.719,.723,-137.),(-1.25,-1.297,-51.),(.427,-1.937,167.),
                  (.196,-1.737,191.),(1.417,-1.391,-101.)):
        visitor(f.child(x,d,.0,a),rng)
    for x in (-17.713,-15.337,-12.137,-7.899,-4.463,-3.93,-3.251,-2.517,
              2.431,3.117,4.13,5.249,7.029,8.14,10.211,11.294,13.311,15.73,18.19,20.34):
        for j in range(rng.randint(1,3)):
            visitor(f.child(x+.184*j,-1.447+rng.uniform(-.19,.217),.0,
                            rng.uniform(-117.,131.)),rng,child=(j==2))
    for x,d,h,r in (
            (-18.901,2.736,2.611,1.16),(-16.627,1.149,2.547,1.137),
            (-13.936,.931,2.519,1.043),(-11.616,1.141,3.211,1.126),
            (-9.274,1.367,2.749,.937),(-6.693,.947,2.13,.849),
            (-4.561,1.274,2.417,.917),(-2.461,3.937,2.874,.992),
            (2.947,4.341,2.413,.941),(5.127,2.117,2.943,.947),
            (5.511,4.147,2.814,.937),(5.016,7.447,2.493,.813)):
        linden(f.child(x,d),h,r,rng,True)
    for j,x in enumerate((9.779,12.997,16.143,19.79)):
        p = f.child(x,-1.063)
        p.box(.0,.0,.131,.69,.651,.277,'Worn stone')
        p.box(.0,.0,.264,.759,.711,.094,'Pale courses')
        linden(p.child(z=.279),1.613 if j%2 else 1.909,.609,rng,True)


def local(x, d):
    """Camera-local metres on the street grid of Ogrodowa."""
    a, b = x-origin[0], d-origin[1]
    return cs*a+sn*b, cs*b-sn*a


def cotton_mill(bays, floors, deep=4, k=1., *, brick='b04d2c', tower=1, stack=0.):
    """Raw brick, rows of tall windows, a crenellated stair tower and a stack. k is the size."""
    p,s = .37*k,.52*k
    b = city_parts()
    w,l,h = bays*p,deep*p,floors*s
    wall = bd.facade(brick,p,s,pane=(.52,.68),frame='dc9a6c',glass=('2f2b31','85868c'),lit=.4)
    pale,slate = 'd4946a','596070'
    b.block(.0,.0,h*.5-.5*k,w,l,h+k,wall)
    b.block(.0,.0,h+.04*k,w+.12*k,l+.12*k,.1*k,pale)
    b.add([(-.5*w,-.5*l,h+.09*k),(.5*w,-.5*l,h+.09*k),(.5*w,.5*l,h+.09*k),(-.5*w,.5*l,h+.09*k),
           (-.5*w,.0,h+.42*k),(.5*w,.0,h+.42*k)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],slate)
    if tower:
        x,y,t = tower*(.5*w-1.1*p),-.5*l,h+.95*k
        b.block(x,y,t*.5-.5*k,2.4*p,2.4*p,t+k,brick)
        for i in range(floors):
            b.block(x,y-1.21*p,(i+.55)*s,.9*p,.03*k,.6*s,'honey' if i%2 else '3a3136')
        b.block(x,y,t,2.7*p,2.7*p,.12*k,pale)
        for i in (-1,0,1):
            for j in (-1,0,1):
                if i or j:
                    b.block(x+i*1.08*p,y+j*1.08*p,t+.17*k,.5*p,.5*p,.24*k,brick)
    if stack:
        x = -tower*.36*w if tower else .3*w
        lathe(b,x,.72*l,[(-.5*k,.068*stack),(.1*stack,.056*stack),(.1*stack,.043*stack),(.9*stack,.029*stack),
                         (.92*stack,.038*stack),(stack,.04*stack),(stack,.026*stack)],'9d4a2f',10)
        for t in (.93,.97):
            lathe(b,x,.72*l,[(t*stack,.042*stack),((t+.012)*stack,.042*stack)],pale,10)
    b.lattice = p,s,bays,deep
    return b


def finishing_works():
    """The brick front goes on to the west: weaving sheds under a saw-tooth roof, a dye works behind."""
    rng = Random(1891)
    f = city.child(-24.745,7.214,name='Wykańczalnia • weaving sheds')
    n,a,b,h = 4,1.571,5.137,1.297
    f.box(.0,.0,h*.5,n*a,b,h,'Fired brick')
    f.box(.0,.0,.081,n*a+.117,b+.121,.173,'Worn stone')
    for i in range(n):
        x = (i-.5*n)*a
        # Glass stands upright on the west side of every bay.
        f.prism([(x,h),(x+a,h),(x,h+.877)],-.5*b,b,'Fired brick')
        f.face([(x-.041,-.5*b-.093,h+.941),(x+a+.027,-.5*b-.093,h+.021),
                (x+a+.027,.5*b+.093,h+.021),(x-.041,.5*b+.093,h+.941)],'Grey seams')
        f.beam((x,-.5*b-.031,h+.917),(x+a,-.5*b-.031,h+.011),.079,.113,'Red sandstone')
        for j in range(5):
            f.face([(x-.027,(j-2.42)*b/5.,h+.107),(x-.027,(j-2.42)*b/5.,h+.797),
                    (x-.027,(j-1.58)*b/5.,h+.797),(x-.027,(j-1.58)*b/5.,h+.107)],pane(rng))
        iron_window(f.child(x+.5*a,-.5*b,.349),.917,.571,.193,pane(rng,True),False,4)
        f.box(x+a,-.5*b-.043,h*.5,.191,.139,h,'Old brick')
    f.box(.0,-.5*b-.019,h-.017,n*a+.097,.119,.087,'Terracotta')
    for j in range(4):
        iron_window(f.child(.5*n*a,(j-1.5)*1.207,.349,90.),.877,.571,.193,pane(rng),False,4)
    q = city.child(-25.353,14.571,name='Farbiarnia • dye works')
    w,b,h = 7.989,4.219,3.267
    q.box(.0,.0,h*.5,w,b,h,'Fired brick')
    mill_face(q.child(d=-.5*b),w,h,3,8,rng,False,'Fired brick')
    mill_face(q.child(x=.5*w,turn=90.),b,h,3,4,rng,False,'Fired brick')
    hip(q.child(z=h),w+.177,b+.181,.547,'Slate',.143)
    smokestack(city.child(-20.171,11.213,name='Bawełna • chimneys'),5.913,.431,False)
    trees = city.child(name='Wykańczalnia • lindens')
    for x,d,r in ((-20.613,3.571,.913),(-23.217,3.143,.837),(-25.931,3.317,.881),(-28.641,3.061,.859)):
        linden(trees.child(x,d),rng.uniform(1.871,2.437),r,rng)


def zachodnia():
    """Zachodnia leaves northwards between the palace and the lawns of the Old Town park."""
    rng = Random(1951)
    street = city.child(23.341,8.619,.011,name='Marble tiles • Zachodnia')
    paver(street,.0,.0,.0,2.914,20.117,'Cobble II')
    for s in (-1,1):
        paver(street,1.479*s,.0,.002,.117,20.117,'Pale courses')
        for k in (-1,1):
            paver(street,.577*s+.177*k,.0,.004,.094,20.117,'Basalt')
            paver(street,.577*s+.177*k,.0,.009,.041,20.117,'Tin')
    tram(city.child(22.764,6.317,.031,90.,name='Linia 0 • tram'))
    lawn = city.child(z=.007,name='Marble tiles • park')
    paver(lawn,31.217,9.713,.0,11.917,16.914,'Park lawn')
    p = city.child(name='Park Staromiejski')
    for path in ([(25.1,3.131),(27.217,5.614),(30.114,7.213),(37.,8.117)],
                 [(25.1,12.917),(27.914,11.417),(29.614,8.919),(30.717,1.314)]):
        walkway(p,[(x,d,) for a,b in zip(path,path[1:]) for t in (.0,.25,.5,.75)
                   for x,d in ((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t),)]+[path[-1]],.883,'Cobble III')
    for x,d,r in ((26.217,2.119,.971),(28.814,3.317,1.043),(25.914,7.617,.917),(27.413,8.914,1.117),
                  (29.917,5.216,.931),(32.017,3.914,1.081),(26.117,10.717,1.037),(29.014,13.217,1.134),
                  (31.814,10.819,1.071),(26.316,14.917,1.012),(31.417,16.114,1.093),(28.317,17.014,.957)):
        linden(p.child(x,d),rng.uniform(2.119,2.917),r,rng)
    for x,d,lit in ((25.317,5.019,True),(28.217,6.913,True),(25.316,9.417,False),(29.217,10.316,False),
                    (25.319,16.317,False)):
        gaslight(p.child(x,d),1.213,False,lit)
    for x,d in ((27.013,5.917),(28.917,7.313),(28.213,10.619)):
        bench(p.child(x,d,.0,rng.uniform(-41.,37.)))
    for i in range(16):
        visitor(p.child(rng.uniform(25.017,30.014),rng.uniform(1.117,15.317),.0,rng.uniform(-177.,179.)),rng)


def heating_plant():
    """EC-3: the boiler house, its two banded stacks and the cooling towers."""
    b = city_parts()
    wall = bd.facade('cfc8bb',.2,.24,pane=(.8,.4),frame='b9b3a8',lit=.3)
    b.block(.0,.0,.55,3.2,1.1,1.5,wall)
    b.block(-.7,.1,1.35,1.5,.95,1.1,'d9d2c5')
    b.block(.9,.1,1.3,.9,.8,.5,'a9b2b8')
    return b


def horizon():
    """The camera looks due north. Zachodnia climbs past the palace to the twin spires of the Old
    Town. Behind the mills lie the tenements of Bałuty, the heating plant EC-3 to the north-west,
    the estates of Radogoszcz and the forest of Łagiewniki under the Łódź hills. The cathedral,
    Piotrkowska and the towers of the centre are behind the viewer."""
    town = bd.City('Bałuty',1423,start=10.,near=18.,far=93.,level=-.05,top=.405,turn=radians(turn),
                   cell=(9.4,8.),storey=.58,pitch=.42,shrink=.36,haze=(.04,.44))
    see = town.lens
    def skyline(u, top, parts, angle=radians(turn), **look):
        town.put(parts,*town.spot(u,top),angle,**look)
    town.avenue([world(23.34,10.),world(23.34,18.),world(23.2,30.),world(22.,46.),world(21.6,64.),world(23.,88.)],2.9,trees=False)
    x,d = town.spot(6.95,.4335)
    town.put(bd.church(5.7,2,wall='brick',roof='slate',cap='slate',head='needle',clock=False),x,d,.42,
             name='Wniebowzięcie NMP',flood=.3,haze=.1)
    # Traffic where the avenue comes into view beyond the palace roof.
    cars = city_parts()
    for v,side,tone,l,h in ((37.,-1,'c23a2c',2.6,.62),(33.2,1,'e8dccb',.6,.26),(35.6,1,'33424f',.6,.26),(41.3,1,'b33c30',.6,.26),
                            (44.,-1,'d9b23c',.6,.26),(47.6,1,'e8dccb',.6,.26),(49.3,-1,'4b6076',.6,.26),(54.,1,'c23a2c',2.4,.6)):
        x,d = world(23.2-.075*(v-30.)+.42*side,v)
        k = town.size(d)
        cars.block(x,d,town.ground(x,d)+k*(.12+.5*h),.42*k,l*k,h*k,tone)
        if h>.5:
            cars.block(x,d,town.ground(x,d)+k*(.12+.72*h),.44*k,.94*l*k,.3*h*k,'cream')
    cars = bd.veil(cars,.12).draw('Zachodnia • ruch',.0,.0,.0)
    # EC-3 on Pojezierska.
    skyline(-10.7,.4095,heating_plant(),name='EC-3 • kotłownia')
    for u,h,steam in ((-7.6,2.9,2.6),(-9.15,2.9,2.2)):
        skyline(u,.4092,bd.cooling_tower(h,steam=steam),name='EC-3 • chłodnia')
    skyline(-6.65,.4086,bd.chimney(5.2),name='EC-3 • komin')
    skyline(-10.2,.4082,bd.chimney(4.3),name='EC-3 • komin')
    # Mill after mill: Drewnowska, Limanowskiego and the Biedermann works.
    for u,top,bays,floors,side,stack in ((-18.6,.4475,11,4,1,5.),(-13.1,.4245,12,4,-1,3.6),(-3.4,.4195,10,3,-1,3.2),
                                         (4.6,.4215,11,4,1,3.6),(13.2,.4385,10,4,-1,4.6),(18.6,.4265,11,4,1,3.9)):
        x,d = town.spot(u,top)
        k = town.size(d)
        town.put(cotton_mill(bays,floors,4,k,tower=side,stack=stack*k*1.25),x,d,radians(turn),name='Fabryka')
    # Prefabricated slabs of Żubardź and Radogoszcz in front of the woods.
    estates = Random(1974)
    for i in range(24):
        u = -21.6+1.9*i+estates.uniform(-.5,.5)
        if abs(u+8.6)<3.1 or abs(u-6.95)<1.2:
            continue
        skyline(u,estates.choice((.4068,.4076,.4088)),
                bd.skyscraper(estates.uniform(1.5,2.5),estates.choice((1.,1.8,2.6)),.6,style='slab',podium=False,
                              pitch=.16,storey=.16,tone=estates.choice(('efe9de','e8dfcf','f3eee5','e3cdb9','dadfe0'))),
                radians(turn)+estates.choice((.0,.0,.5,-.4)),name=f'Radogoszcz {i+1}')
    rng = Random(1865)
    def kinds(x, d):
        u,v = local(x,d)
        if v < 29. and -36. < u < 20.:
            return None
        if abs(x*see.scale(d)-1.8) < 1.8:
            return 'quarter'      # no second chimney over the one by the gate
        if d < 46.:
            return rng.choice(('quarter','quarter','quarter','quarter','industry','park'))
        if d < 76.:
            return rng.choice(('quarter','quarter','quarter','estate','industry','quarter','park'))
        return rng.choice(('estate','villas','quarter','quarter','copse'))
    def where(x, d):
        u,v = local(x,d)
        return v > 18.4
    town.fill(kinds=kinds,where=where,leafy=.55,lit=.36,lamps=5,apron=.5,floors=(3,3,4,4),slabs=(4,5,5,8),rise=.24,
              roof=('hip','gable','flat','hip'),
              walls=('e8d3ae','d9b48c','b55c3f','efe4d0','c98a6c','a94f37','cfc3a6','bcc0aa'),
              roofs=('59616f','717a86','a4553f','5b4d4e','8a8d90','5f8c7f','94503f'))
    town.stats()
    far = bd.hills('Wzniesienia Łódzkie',[(-34,.75),(-22,.95),(-13,.8),(-5,.9),(1,.85),(6,1.2),(11,1.65),(16,2.05),(20,1.9),
                   (26,2.2),(34,1.9)],d=165.,foot=.4042,haze=.4,sky=.12,rugged=.2,seed=6)
    woods = bd.hills('Las Łagiewnicki',[(-34,.8),(-24,.62),(-17,.75),(-9,.58),(-3,.95),(1.5,1.22),(6,1.12),(10,1.3),(15,1.5),
             (20,1.25),(34,1.4)],d=126.,foot=.4045,haze=.22,sky=.06,rugged=.2,seed=3,canopy=.15)
    for i,(u,h) in enumerate(((-18.6,3.4),(-16.2,3.2),(-14.2,3.3),(10.6,3.1),(13.2,3.4),(17.4,3.2))):
        x,d,z = far.crest(u)
        bd.put(bd.turbine(h,angle=.4+i*.7),f'Wiatrak {i+1}',x,d-.2,z-.15,.2,haze=.26,paint=True)
    x,d,z = woods.slope(4.9,.5)
    bd.put(bd.church(2.7,0,wall='white',roof='redtile',crossing='turret'),'Klasztor w Łagiewnikach',x,d-.4,z-.1,.9,
           haze=.16,flood=.3,paint=True)


def fountain():
    """A line of illuminated water jets in a shallow bronze-rimmed reflecting pool."""
    rng = Random(361)
    f = city.child(-1.989,-15.014,name='Fontanna • jets')
    def rim(radius,z):
        return [(2.97*s+radius*sin(a),-radius*cos(a),z)
                for s in (1,-1) for a in (pi*(i/12.+(.0 if s>0 else 1.)) for i in range(13))]
    sections = ((1.346,-.021),(1.346,.046),(1.219,.047),(1.217,.1),(1.11,.131),
                (1.074,.219),(1.087,.271),(.941,.271),(.936,.157))
    for a,b,tone in zip(sections,sections[1:],
                        ('Granite','Pale courses','Granite','Shade',
                         'Basalt','Bronze','Pale carving','Bronze')):
        pts = rim(*a)+rim(*b)
        fs = [(j,(j+1)%26,26+(j+1)%26,26+j) for j in range(26)]
        f.shape(pts,fs,tone)
    f.face(rim(.941,.173),'Shallow pool')
    for j in range(-5,6):
        x = j*.624
        h = (.591+.991*exp(-(j*.714)**2))*(.784 if j%2 else 1.)
        q = f.child(x)
        q.tube((.0,.0,.154),(.0,.0,.247),.093,'Bronze',n=9)
        q.tube((.0,.0,.241),(.0,.0,.254),.087,'Jet',n=9)
        for k in range(5):
            a = k*2.39
            r = .013*k
            tip = .214+h*rng.uniform(.746,1.024)
            q.tube((r*cos(a),r*sin(a),.243),(r*1.263*cos(a),r*1.263*sin(a),tip),
                   .022,'Jet',.009,n=5)
        for i in range(26):
            a = 2.*pi*rng.random()
            r = rng.uniform(.026,.154)
            z = .247+h*(1.-rng.random()**2.571)
            q.lump(r*sin(a),r*cos(a),z,.016,.016,rng.uniform(.021,.054),
                   'Mist',n=4,bands=2)
        for s in (-1,1):
            q.tube((.0,.824*s,.151),(.0,.824*s,.234),.057,'Bronze',n=6)
            water = [(.04*sin(pi*t),s*(.824-.724*t),.179+.067*(1.-t)+
                      .73*(.719 if j%2 else 1.)*4*t*(1.-t)) for t in (i/12. for i in range(13))]
            q.line(water,.013,'Jet',n=4)
            for i in range(9):
                u = rng.uniform(-.173,.171)
                r = s*rng.uniform(.156,.289)
                q.lump(u,r,.183,.064,.039,.023,'Mist',n=4,bands=2)
        if j in (-4,-1,1,4):
            q.light('Fontanna',(.0,-.371,.373),1.367,.39,'aadfff')


def walkway(f,points,width,tone):
    """A band of paving with real stone edging at the switchbacks."""
    pavement = f.child(name='Marble tiles • walks')
    last = None
    for i,(x,d) in enumerate(points):
        a,b = points[max(0,i-1)],points[min(i+1,len(points)-1)]
        u,v = b[0]-a[0],b[1]-a[1]
        r = .5*width/hypot(u,v)
        row = [(x+s*r*v,d-s*r*u,.014) for s in (-1,1)]
        if last:
            pavement.face([last[0],last[1],row[1],row[0]],tone)
            for k in (0,1):
                f.tube(last[k],row[k],.041,'Pale courses',n=5)
        last = row


def posy(f,r,tone,rng):
    flowers = f.child(name='Ogrodowa • flower boxes')
    f.lump(.0,.0,.161*r,r,.789*r,.694*r,'Moss',rng,n=7)
    for i in range(9):
        t = i/9.
        a = 2.397*i
        x,d = r*(1.-t)*cos(a),r*.744*(1.-t)*sin(a)
        z = (.547+.419*t)*r+rng.uniform(-.044,.041)
        mat = 'Lime leaf %d'%rng.randint(2,6)
        leaf(flowers,(x,d,z-.077),.141,.059,a,.046,mat)
        color0 = tone if i%5 or tone=='Porcelain' else 'Rose cluster'
        flowers.lump(x,d,z,r*.211,r*.209,r*.214,color0,rng,n=5,bands=2)
        if i%2:
            flowers.lump(x-.019,d-.047,z+.031,r*.143,r*.131,r*.114,
                         'Rose cluster' if tone!='Porcelain' else tone,rng,n=4,bands=2)


def garden():
    """Open apron at the crossing, then scalloped drifts of hydrangeas and a fountain."""
    g = city.child(name='Ogrodowa • gardens')
    grass = city.child(z=.006,name='Marble tiles • lawns')
    rng = Random(791)
    paver(grass,-.711,-9.867,.0,23.071,7.093,'Park lawn')
    paver(grass,-1.417,-24.741,.0,25.964,12.339,'Park lawn')
    paver(grass,-1.491,-15.717,.0,11.647,4.607,'Pavement')
    # A pair of curved paths join the tram crossing to the pool and plane trees.
    approach = [(-.59-.937*sin(2.*pi*t)-1.367*t,-5.873-7.596*t)
                for t in (i/25. for i in range(26))]
    walkway(g,approach,2.381,'Pavement')
    ref = [(-2.147-2.353*t+1.896*sin(2.*pi*t),-18.511-12.714*t)
           for t in (i/32. for i in range(33))]
    walkway(g,ref,2.541,'Pavement')
    for j,x in enumerate((-9.241,6.991)):
        walk = [(x+.437*sin(3.*pi*t),-6.193-7.394*t) for t in (i/20. for i in range(21))]
        walkway(g,walk,1.373,'Cobble III')
        for k in range(4):
            p = g.child(x+(-1.367 if not j else 1.367),-6.991-k*1.829,.0)
            linden(p,rng.uniform(1.989,2.854),rng.uniform(.716,.966),rng,True)
        for k in range(3):
            p = g.child(x+(-1.441 if j else 1.443),-7.506-k*2.251,.0,90.*(1-2*j))
            bench(p)
            if k!=1:
                visitor(p.child(z=.116,turn=9.),rng,.313,True)
    for path in (approach,ref):
        for side in (-1,1):
            for k,(x,d) in enumerate(path):
                if k%2 and rng.random()<.267:
                    continue
                # The flower masses are tucked into the inner curves of the beds.
                u = x+side*rng.uniform(1.799,2.143)
                mat = ('Carnation','Porcelain','Berries','Lilac','Porcelain')[(k//5+side)%5]
                posy(g.child(u,d,.0),rng.uniform(.239,.436),mat,rng)
    for i in range(7):
        for side in (-1,1):
            x = side*(3.861+.743*i)-1.711
            d = -12.83+.237*sin(x)
            posy(g.child(x,d),rng.uniform(.341,.581),'Carnation' if i%4 else 'Porcelain',rng)
    for j,(x,d) in enumerate(((-3.116,-6.013),(.943,-6.123),(-2.916,-10.713),
                              (.357,-11.786),(-6.676,-13.989),(2.681,-13.797),
                              (-6.719,-16.196),(2.816,-16.061),(-8.614,-21.134),
                              (3.189,-20.741),(-2.284,-29.133))):
        gaslight(g.child(x,d),1.171,j in (0,1,4,5),j<8)
    for i in range(41):
        x = rng.uniform(-9.146,8.751)
        d = rng.uniform(-6.164,-5.263)
        visitor(g.child(x,d,.0,rng.uniform(-179.,179.)),rng,child=(i%7==0))
    for path in (approach,ref):
        for j in range(12):
            x,d = rng.choice(path[2:-2])
            visitor(g.child(x+rng.uniform(-.644,.688),d,.0,rng.uniform(-171.,161.)),rng)
    for j in range(29):
        d = rng.uniform(-17.74,-16.743)
        visitor(g.child(rng.uniform(-10.664,7.213),d,.0,rng.uniform(-151.,143.)),rng)
    for side in (-1,1):
        for k in range(5):
            x = (5.814+.821*sin(2.473*k))*side-2.611
            d = -19.47-2.381*k
            linden(g.child(x,d),rng.uniform(1.859,2.976),rng.uniform(.716,1.142),rng,k%2==0)
            posy(g.child(x+.834*side,d+.674),.664,'Porcelain',rng)
        for k in range(6):
            x = 10.461*side-3.173
            d = -19.641-k*2.141
            linden(g.child(x,d),rng.uniform(2.141,3.341),rng.uniform(.979,1.273),rng)
    for x,d in ((-5.517,-8.871),(-6.514,-11.177)):
        p = g.child(x,d)
        linden(p,rng.uniform(1.978,2.433),.817,rng,True)
        posy(p.child(d=-.641),.479,'Porcelain',rng)
    # Low, clipped shrubs on the east side preserve the view through to the tram.
    for k in range(6):
        p = g.child(4.06+.223*sin(k*1.97),-7.121-.889*k)
        linden(p,rng.uniform(.467,.731),.431,rng)
        posy(p.child(x=-.459),.381,'Rose cluster' if k%2 else 'Porcelain',rng)
    for x in (-8.331,-6.724,4.337,5.991):
        p = g.child(x,-15.596,.0,67.)
        bench(p)
        visitor(p.child(z=.121),rng,.343,True)
    fountain()


def shop(f,width,h,cloth,rng):
    # Four creased canvas gores, striped between the straight cast-iron stays.
    panel(f,.0,-.026,h*.5,width,h,'Walnut')
    for side in (-1,1):
        panel(f,side*width*.235,-.039,h*.49,width*.433,h*.891,pane(rng,True))
        f.tube((side*width*.5,-.013,.41*h),(side*width*.5,-.448,h-.089),
               .012,'Iron edge',n=4)
    panel(f,.0,-.051,h*.746,width,.026,'Walnut')
    for i in range(8):
        x,y = (i/8.-.5)*width,(i/8.-.375)*width
        mat = cloth if i%2 else 'Sail'
        f.face([(x,-.043,h+.064),(x,-.448,h-.069),(y,-.448,h-.069),
                (y,-.043,h+.064)],mat)
        panel(f,(x+y)*.5,-.448,h-.116,y-x,.094,mat)


def terrace(f,w,b,h,rng,wall,roof,workers=False):
    """Low workers' cottages on the west, rendered corner shops to the east."""
    f.box(.0,.0,h*.5,w,b,h,wall)
    sill = 'Terracotta' if workers else 'Limestone'
    f.box(.0,.0,.063,w+.083,b+.094,.141,'Worn stone')
    f.box(.0,.0,h-.117,w+.109,b+.117,.091,sill)
    f.box(.0,.0,h+.003,w+.157,b+.164,.074,'Slate')
    levels = 3 if h>2.341 else 2
    pitch = (h-.243)/levels
    for j in range(1,levels):
        f.box(.0,.0,.121+pitch*j,w+.059,b+.089,.051,sill)
    awning = rng.choice(('Teal','Canary','Scarlet','Emerald'))
    for side,span,heading in ((-1,w,.0),(1,w,180.),(1,b,90.),(-1,b,-90.)):
        p = f.child(.5*w*side if abs(heading)==90 else .0,
                    .5*b*side if abs(heading)!=90 else .0,.0,heading)
        count = max(3,round(span/.81))
        step = span/count
        for i in range(count):
            t = p.child((i+.5)*step-.5*span)
            for k in range(levels):
                if not k and not workers and heading in (.0,-90.):
                    shop(t,.943*step,.994*pitch,awning,rng)
                    continue
                door = not k and i==count//2 and heading in (.0,180.)
                y = .079 if door else .202
                height = .748*pitch+(.123 if door else .0)
                q = t.child(z=pitch*k+y)
                width = min(.4,step*.54)
                if workers and heading!=180.:
                    arch(q,width,height-.084,.084,.039,'Red sandstone',
                         'Walnut' if door else pane(rng),n=5)
                    panel(q,.0,-.051,.5*height,.023,height,'Parchment')
                    panel(q,.0,-.053,.627*height,width,.021,'Parchment')
                else:
                    panel(q,.0,-.011,.5*height,width+.046,height+.04,sill)
                    panel(q,.0,-.019,.5*height,width,height,pane(rng))
                    panel(q,.0,-.028,.5*height,.017,height,sill)
                    panel(q,.0,-.029,.657*height,width,.021,sill)
                if heading not in (180.,90.):
                    q.box(.0,-.04,.0,width+.143,.119,.044,sill)
                    if not workers:
                        q.box(.0,-.051,height+.037,width+.094,.121,.057,'Porcelain')
    rise = rng.uniform(.426,.694)
    hip(f.child(z=h+.033),w+.156,b+.173,rise,roof,.094 if workers else None)
    for i in range(1,round(w/.246)):
        x = (i/round(w/.246)-.5)*w
        edge = .094 if workers else (b+.173)*.38
        if abs(x)<w*.5-edge:
            f.tube((x,-b*.5-.081,h+.039),(x,.0,h+rise+.036),.012,
                   'Zinc' if workers else 'Grey seams',n=4)
    for x in (-w*.29,w*.273):
        h1 = h+rise+rng.uniform(.241,.446)
        f.box(x,.19,(h+h1)*.5,.219,.233,h1-h,'Machine brick')
        f.box(x,.19,h1,.297,.31,.086,'Pale courses')


def frontage():
    p = city.child(name='Ogrodowa • famuły')
    rng = Random(162)
    for x,d,w,b,h,wall,tone in (
            (-18.177,-8.239,8.537,2.496,1.681,'Machine brick','Slate'),
            (-26.382,-8.356,7.349,2.413,2.171,'Old brick','Grey seams'),
            (-20.174,-13.073,7.817,2.791,2.313,'Fired brick','Grey seams'),
            (-28.674,-13.017,8.619,2.653,2.431,'Old brick','Slate'),
            (-19.143,-17.771,7.299,2.633,2.413,'Machine brick','Slate'),
            (14.691,-8.143,4.456,2.341,1.767,'Honey wash','Copper roof'),
            (19.361,-8.347,4.437,2.487,2.141,'Blush','Slate'),
            (23.621,-8.377,3.684,2.431,2.819,'Parchment','Grey seams'),
            (16.589,-13.317,5.647,2.719,2.498,'Sage','Grey seams'),
            (21.749,-13.179,4.113,2.591,2.517,'Blush','Copper roof'),
            (15.069,-17.874,4.198,2.533,2.579,'Lemon','Slate')):
        terrace(p.child(x,d),w,b,h,rng,wall,tone,x<.0)
    # Little corner pavilion with a standing copper dome.
    q = p.child(13.421,-14.233)
    profile(q,((.0,.671),(2.191,.671),(2.277,.741),(2.339,.704)),'Parchment',10)
    for i in range(10):
        t = spoke(q,.639,(2*i+1)*pi/10)
        for j in range(3):
            arch(t.child(z=.091+.697*j),.294,.369,.147,.047,'Ivory',pane(rng),n=5)
    dome = ((2.33,.767),(2.694,.717),(2.943,.529),(3.161,.194),(3.249,.137),(3.293,.0))
    profile(q,dome,'Green copper',10)
    for i in range(10):
        q.line([radial(r,2*pi*i/10,z) for z,r in dome],.016,'Copper seam',n=4)
    q.tube((.0,.0,3.207),(.0,.0,3.611),.029,'Gilt',.007,n=6)
    q.lump(.0,.0,3.389,.081,.081,.081,'Gilt',n=5)
    for x in (-28.917,-25.913,-22.167,-19.633,21.863,25.583,29.347):
        linden(p.child(x,-1.139),rng.uniform(1.161,1.817),.643,rng)
        for i in range(2):
            visitor(p.child(x+.227+i*.194,-1.373,.0,rng.uniform(-179,171)),rng)
    for x in (-20.241,-17.714,-15.443,-12.994,11.491,14.171,17.497,20.663):
        linden(p.child(x,-6.186),rng.uniform(1.246,1.959),.683,rng)
    for j,x in enumerate((-13.271,11.143)):
        for k in range(7):
            d = -7.443-3.724*k
            gaslight(p.child(x,d),1.319,False,k<4)
            for i in range(3):
                visitor(p.child(x+(-.429 if j else .429)+rng.uniform(-.14,.206),
                                d-.229-.391*i,.0,rng.uniform(-176.,171.)),rng)
    for y in (-10.983,-15.821):
        for i in range(8):
            x = 11.784+1.041*i
            if y<-13 and i<2:
                continue
            parasol(p.child(x,y),('Scarlet','Sail','Canvas','Emerald')[i//2],.447,rng,i%5==0)
        for x in (-21.791,-19.071,-16.143,-14.231):
            linden(p.child(x,y),rng.uniform(1.236,2.341),rng.uniform(.597,.823),rng)
            bench(p.child(x+.619,y+.137,.0,-71.))
    for x in (-13.437,-11.847,-10.299,6.497,8.086,9.647):
        parasol(p.child(x,-14.781,.0,56.),'Canvas' if x<.0 else 'Sail',.539,rng,abs(x)<9)


def southern_blocks():
    # Gardens give way to an old cobbled avenue. Two ranges of tenements face one
    # another across the centre, terminating with smaller shop houses to the south.
    district = District('Śródmieście',937,.023)
    rng = Random(9327)
    walls = ('ochre','stone','redbrick','rose','cream','white','sage','sandstone','redbrick')
    roofs = ('slate','zinc','tile','slate','copper','zinc','redtile','slate')
    def block(x,d,w,b,angle=turn):
        u,v = world(x,d)
        h = rng.uniform(1.891,3.197)
        district.house(u,v,-.029,w,b,h,3 if h>=2.263 else 2,rng.choice(walls),
                       rng.choice(roofs),radians(angle),style=rng.choice(('gable','hip','hip','flat')),
                       rise=rng.uniform(.297,.693),bays=round(w/.726),
                       dormers=rng.random()<.66,chimneys=rng.randint(1,3))
    def row(left,right,d):
        x = left
        while x+2.817<right:
            w = min(right-x,rng.uniform(3.141,5.576))
            b = rng.uniform(2.259,2.699)
            block(x+.5*w,d+rng.uniform(-.144,.189),w,b)
            x += w+rng.uniform(.174,.661)
    row(26.47,38.,-8.46)
    row(24.417,36.,-13.19)
    row(17.79,33.,-17.826)
    row(-36.,-23.51,-17.89)
    for k in range(3):
        d = -22.137-k*4.229
        row(-36.,-15.864,d)
        row(13.217,34.,d+.287)
    p = city.child(name='Ogrodowa • southern avenue')
    grass = city.child(z=.008,name='Marble tiles • avenue')
    paver(grass,-5.319,-42.391,.0,5.866,18.667,'Cobble II')
    for s in (-1,1):
        x = -5.319+2.757*s
        paver(grass,x,-42.391,.001,.111,18.667,'Pale courses')
        for j in range(7):
            d = -33.961-j*2.817
            linden(p.child(x,d),rng.uniform(1.863,2.917),.934,rng)
        for j in range(4):
            d = -35.097-j*4.641
            a = -5.319+4.836*s
            block(a,d,rng.uniform(3.643,4.371),2.681,turn-90*s)
            if s<0:
                row(-34.,a-2.231,d)
            else:
                row(a+2.281,24.,d)
        for x in ((-12.961,-9.641,-6.639) if s<0 else (-2.371,2.486,7.714)):
            linden(p.child(x,-31.743),rng.uniform(1.759,2.477),.781,rng)
    for j in range(4):
        row(-33.,18.,-54.661-j*4.641)


def maluch(f,paint):
    """A little rear-engined Fiat 126p on the southern avenue."""
    for s in (-1,1):
        for d in (-.181,.189):
            f.tube((s*.111,d,.057),(s*.146,d,.057),.052,'Enamel',n=8)
            f.tube((s*.14,d,.057),(s*.15,d,.057),.031,'Tin',n=7)
        f.box(s*.131,-.109,.163,.037,.034,.027,'Black paint')
    f.box(.0,.0,.109,.279,.581,.107,paint)
    f.box(.0,-.007,.144,.282,.54,.059,paint)
    f.box(.0,.0,.073,.287,.613,.031,'Tin')
    f.box(.0,.0,.119,.286,.566,.018,'Enamel')
    for s in (-1,1):
        f.box(s*.093,-.291,.138,.057,.016,.037,'Carriage light')
        f.box(s*.097,.291,.131,.051,.017,.039,'Signal red')
        f.box(.0,s*.296,.101,.093,.013,.031,'Enamel')
    contour = ((-.179,.16,.138),(.236,.16,.138),(.188,.257,.116),(-.089,.257,.116))
    for s in (-1,1):
        glass = [(s*x,d,z) for d,z,x in contour]
        f.face(glass[::s],'Smoke glass')
        f.line(glass+[glass[0]],.009,paint,n=4)
        f.tube((s*.137,.067,.167),(s*.117,.067,.254),.008,'Tin',n=4)
    for a,b in ((0,3),(1,2)):
        f.face([(s*contour[k][2],contour[k][0],contour[k][1])
                for k,s in ((a,-1),(a,1),(b,1),(b,-1))],'Smoke glass')
    f.box(.0,.047,.261,.241,.293,.017,paint)


def boulevard():
    rng = Random(1996)
    road = city.child(-5.319,.0,.0,name='Ogrodowa • southern avenue')
    kerb = road.child(z=.021,name='Marble tiles • avenue')
    paver(kerb,.0,-42.553,.0,2.123,19.457,'Pavement')
    for side in (-1,1):
        paver(kerb,1.096*side,-42.553,.001,.073,19.457,'Pale courses')
        for i in range(3):
            d = -35.116-i*5.573
            gaslight(road.child(1.473*side,d),1.196,i==0,False)
            bench(road.child(2.073*side,d+.139,.0,-90.*side))
            for j in range(2):
                visitor(road.child(side*(1.313+.219*j),d-.759+.144*j,.0,
                                   rng.uniform(-176.,173.)),rng)
        for j in range(12):
            x = side*rng.uniform(1.234,2.046)
            d = rng.uniform(-51.176,-33.216)
            visitor(road.child(x,d,.0,rng.uniform(-176.,173.)),rng,child=(j%8==1))
    for d in (-33.529,-48.373):
        for i in range(8):
            paver(kerb,.247*(i-3.5),d,.006,.141,.763,'Pale courses')
    for i in range(14):
        paver(kerb,.0,-34.731-i*1.14,.009,.033,.531,'Pale courses')
    maluch(road.child(-.539,-36.141,.019,4.),'Scarlet')
    maluch(road.child(.517,-40.817,.019,178.),'Canary')
    maluch(road.child(-.477,-46.114,.019,-2.),'Teal')
    for x,d in ((-.731,-33.549),(-.621,-33.371),(.373,-48.281),(.291,-48.461)):
        visitor(road.child(x,d,.033,81.),rng)


group('10  •  Ogrodowa')
ground()
gate()
group('11  •  Manufaktura')
works()
group('12  •  Palace')
palace()
group('13  •  Ogrodowa street')
ogrodowa()
group('14  •  The court')
laneway()
group('15  •  Bałuty')
finishing_works()
zachodnia()
horizon()
group('16  •  Fountain gardens')
garden()
group('17  •  Workers’ housing')
frontage()
southern_blocks()
boulevard()
finish()

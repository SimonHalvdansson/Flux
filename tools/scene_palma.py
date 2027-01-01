"""Palma. La Seu above the ramparts, the royal palace and the Parc de la Mar.

The view is to the east-north-east, from the bay. The Serra de Tramuntana falls
from the left towards the plain, and the table of Randa closes it on the right.
Bellver and Galatzó are behind the viewer.
"""
from itertools import count
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from city_districts import District
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, foliage, key, moments

pitch, distance, target = 12.761, 198.471, 3.893
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 467.)
import backdrop as bd
sc['orbit_target'] = tuple(xyz(0., 0., target))
origin, turn = (-3.057,-.219), 38.324
cs, sn = cos(radians(turn)), sin(radians(turn))
high = 2.63
city = Frame('Ciutat Alta',*origin,high,turn)
seu = city.child(z=.201,turn=-90.,name='La Seu')
bay = 1.261
length = bay*8
town = bd.City('Palma',1229,near=6.,far=106.,top=.398,level=high+.02,turn=radians(turn)-.13,shrink=.4,
               cell=(9.4,8.),storey=.6,pitch=.48,street=.68,haze=(.03,.36),start=-17.,paint=76.)


def world(x, d):
    return origin[0]+cs*x-sn*d, origin[1]+sn*x+cs*d


def plan(x, d):
    """The inverse of world()."""
    x, d = x-origin[0], d-origin[1]
    return cs*x+sn*d, cs*d-sn*x


def ashlar(name, warm, cool, mortar, frame, course, brick=False):
    """Align the stone courses with the walls, including on detached chapels."""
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


ashlar('Marès','f5ce94','c08958','a47849',seu,.093)
ashlar('Marès daurat','ffd493','dea463','b1814e',seu,.097)
ashlar('Marès fosc','d6a469','ad7144','83502f',seu,.084)
ashlar('Pedra','dec39e','a97751','855c3a',city,.139)
ashlar('Muralla','c6a57d','906246','594532',city,.141)
ashlar('Palau','f1c486','ce9961','896744',city,.089)
for name,tone,shade in (
        ('Porcelain','fff9e6','f4e1c2'), ('White lime','fff4df','f1d6b3'),
        ('Limestone','f7ecda','cbbca6'), ('Pale courses','eedccb','d2b697'),
        ('Sandstone','f5d6a9','bd9067'), ('Ash grey','a49b96','77706b'),
        ('Porphyry','a0675a','704033'), ('Basalt','73677a','473f48'),
        ('Arch shade','342325','151119'), ('Pitch','3d2f29','231e19'),
        ('Maroon','b9472b','743121'), ('Clay','d47444','a35329'),
        ('Ochre wash','f0c998','ce9978'), ('Pale blue','bfd7e1','86a6b4'),
        ('Rose','f2a68b','d57c60'), ('Seafoam','c1d0bf','7d9784'),
        ('Celadon','a3bfa4','688775'), ('Cream paint','fff1cc','f2d39d'),
        ('Butter','fff1bd','efb965'), ('Blue grey','829bad','4d6475'),
        ('Coral','e77056','c43d2c'), ('Wine','bd402a','7d221f'),
        ('Albero','f6bc47','d89429'), ('Oxblood','922c20','581c1c'),
        ('Pavement','b5a6a1','867b74'), ('Slate','7a6f6d','4d484d'),
        ('Cobble','c4b8b0','958b88'), ('Grey stone','9e9391','6b615d'),
        ('Mast','c88943','7b4828'), ('Cedar','ae7648','874e2a'),
        ('Walnut','72401f','2e1810'), ('Wicker','bf7848','734023')):
    surface(name,tone,.732,texture=(shade,(9.,11.,18.),.021))

for name,tone,shade in (
        ('Carved stone','ffe9c7','ebc895'), ('Buff','edc99d','bf8c5f'),
        ('Cornice','ffdaae','d8a570'), ('Old stone','927154','513f33'),
        ('Moulding','ffe4b9','dcb481'), ('Carving','eabe8a','af8157'),
        ('Shadow','a4805d','765137'), ('Hollow','684b38','2b2627'),
        ('Russet tile','d35c2e','923619'), ('Dark tile','b05539','722b20'),
        ('Fresh tile','e0723a','b64923'), ('Sienna','ce8651','a06441'),
        ('Bark','645139','392725'), ('Trunk','47352e','2a201c')):
    surface(name,tone,.729,texture=(shade,(13.,12.,19.),.017))

surface('Bronze','846439',.347,.569,('3a3128',(7.,6.,12.),.013))
surface('Old copper','445a4e',.417,.373,('273932',(7.,8.,11.),.019))
surface('Cast brass','d5a953',.337,.449)
surface('Relief','ffdfaf',.698,texture=('c9a17e',(11.,13.,12.),.023))
surface('Gold leaf','ffb81e',.25,.531,glow=.631)
surface('Gilt','ffcb4d',.27,.574,glow=.416)
surface('Clock dial','fff0b7',.396,.128,glow=.438)
surface('Enamel','1b2232',.258,.293)
surface('Lapis','192233',.281,.268)
surface('Cast iron','302926',.433,.451)
surface('Tin','c8c8c2',.316,.531)
surface('Lamp glass','ffcf6b',.314,glow=6.661)
surface('Amber','ffad2a',.32,glow=3.19)
surface('Smoke glass','273746',.269,.467)
surface('Sail','f7ecd4',.527,glow=.087)
surface('White paint','fff9ea',.412)
surface('Black paint','14222e',.397)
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
surface('Azure','5678ca',.571)
surface('Indigo','3a467f',.426)
surface('Tangerine glaze','ff7b0f',.443,glow=.196)
surface('Marmalade','f4a925',.433,glow=.173)
surface('Bougainvillea','d71066',.479,glow=.133)
surface('Bougainvillea light','ff4f79',.494,glow=.19)
surface('Lemon grass','a1ab33',.743)
surface('Green shutters','265b46',.684,texture=('122f27',(3.,8.,26.),.012))
surface('Terracotta','ba633d',.614,texture=('894226',(8.,8.,11.),.022))
for family,tones in (
        ('Citrus',('17331a','24461a','365b1b','42681f','678727','8a9d35','c1c443')),
        ('Mulberry',('19291a','2e4222','436323','638224','7c9230','9faf3b','ccd361'))):
    leaves = []
    for i,tone in enumerate(tones):
        name = '%s leaf %d'%(family,i)
        foliage(name,tone,(tones[max(0,i-1)],(14.,13.,14.),.029))
        leaves.append(name)
    haze(leaves,7.,33.,.262)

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

haze(panes+['Rose','Ochre wash','Pale blue','Butter','Seafoam','Celadon','Cream paint',
            'Fresh tile','Clay','Dark tile','Russet tile','Wine','Albero','Coral','Maroon',
            'White lime','Blue grey'],7.,33.,.421)

vitrail = []
for j,(tone,tint) in enumerate((('80240f','ff8124'),('083761','3a91fa'),('b36117','ffbf46'),
                               ('5e0b1e','ff302c'),('35073c','b3426d'),('d58d43','ffcc68'))):
    name = 'Vitrall %d'%j
    vitrail.append(name)
    mat = surface(name,tone,.238,.231)
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        light = {'dawn':1.27,'day':.102,'evening':.611,'dusk':1.091,'night':1.467}[phase]
        key(bs.inputs['Emission Strength'],'default_value',light,frame)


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

def rail(f,w,h,n,mat='Cast iron',cap=None):
    for i in range(n+1):
        u = w*(i/n-.5)
        f.box(u,.0,.5*h,.019,.019,h,mat)
    for z in (.231*h,h):
        f.box(.0,.0,z,w+.019,.023,.023,(cap or mat) if z==h else mat)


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

posts = count()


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
    if light and next(posts)%5 in (0,2):
        # A little above the post, so that the light also reaches its neighbours.
        f.light('Farol',(.0,.0,h+.213),2.553 if twin else 1.517,.271,'ffb25e')


def bench(f):
    for x in (-.187,.187):
        f.box(x,.0,.041,.031,.123,.101,'Black paint')
        f.tube((x,.041,.0),(x,.077,.187),.013,'Black paint',n=4)
    for i in range(3):
        f.box(.0,-.054+.049*i,.109,.517,.039,.019,'Cedar')
    for i in range(2):
        f.box(.0,.069+.007*i,.139+.037*i,.513,.019,.031,'Walnut')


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


def mar():
    tree = material('Fjord').node_tree
    cold,warm = tree.nodes['Color Ramp'].color_ramp.elements
    cold.color,warm.color = color('11465e'),color('278e99')
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = .119
    bs.inputs['Metallic'].default_value = .259
    tree.nodes['Bump'].inputs['Distance'].default_value = .014
    def afloat(x,d):
        """The bay outside the quay, and the salt lake below the ramparts."""
        u,v = plan(x,d)
        upper,lower = bank(max(-16.454,min(14.578,u)))
        return v<boulevard(u)-2.6 or -16.9<u<15. and lower-.5<v<upper+.5
    def ripple(x,d):
        swell = .713*sin(.791*x+.519*d)+.617*cos(.913*x-.631*d)
        z = .0097*sin(1.076*x+3.781*d+swell)+.0061*cos(.947*x-5.894*d+.671*swell)
        z += .0036*sin(.694*x+9.418*d+swell)
        return xyz(x,d,z)
    def framed(x,d):
        """Whether the water is ever in the picture. The last tab swings the near end sideways."""
        return abs(x)<town.lens.reach(d)+3.+.1*max(.0,-d)
    cells = [(i,j) for j in range(538) for i in range(342)
             if framed((i-170.5)*.291,(j-537.5)*.259+23.631) and afloat((i-170.5)*.291,(j-537.5)*.259+23.631)]
    around = (0,0),(1,0),(1,1),(0,1)
    corners = {q:n for n,q in enumerate(dict.fromkeys((i+a,j+b) for i,j in cells for a,b in around))}
    mesh('Badia de Palma',[ripple((i-171)*.291,23.631-(538-j)*.259) for i,j in corners],
         [tuple(corners[i+a,j+b] for a,b in around) for i,j in cells],'Fjord',True)


def fillet(f, r, depth, thickness, mat, sides=24):
    """A closed moulding turned about the depth axis."""
    points, faces = [], []
    for i in range(sides):
        a = 2.*pi*i/sides
        for j in range(5):
            phi = 2.*pi*j/5.
            radius = r+thickness*cos(phi)
            points.append((radius*cos(a),depth+thickness*sin(phi),radius*sin(a)))
            k = i*5+j
            p = i*5+(j+1)%5
            faces.append((k,p,(p+5)%(sides*5),(k+5)%(sides*5)))
    f.shape(points,faces,mat)


def rose(f,r,east=False):
    """The west rose has a Marian monogram. Six crossing chords mark the east rose."""
    n = 24 if east else 32
    fillet(f,r*1.163,-.027,.093,'Cornice',n)
    fillet(f,r*1.047,-.082,.076,'Hollow',n)
    fillet(f,r,-.079,.033,'Carved stone',n)
    fillet(f,r*.241,-.083,.031,'Carved stone',n)
    fillet(f,r*.641,-.081,.02,'Sandstone',n)
    def p(radius,a,d=-.019):
        return radius*r*sin(a),d,radius*r*cos(a)
    palette = (1,3,2,0,4,5,0,1) if east else (2,0,3,2,1,2,0,5)
    for i in range(n):
        a,b = i*2.*pi/n,(i+1)*2.*pi/n
        for j,(lo,hi) in enumerate(((.0,.241),(.241,.611),(.611,.822),(.822,1.))):
            tone = vitrail[palette[(i+3*j)%len(palette)]]
            if lo:
                f.face([p(lo,a),p(lo,b),p(hi,b),p(hi,a)],tone)
            else:
                f.face([p(.0,.0),p(hi,b),p(hi,a)],vitrail[3])
        if i%2==0:
            f.beam(p(.219,a,-.054),p(1.,a,-.054),.031,.061,'Marès fosc')
        else:
            for side in (-1,1):
                c = a+side*2.*pi/n
                f.beam(p(.611,c,-.053),p(.966,a,-.053),.023,.047,'Shadow')
                f.beam(p(.242,c,-.047),p(.611,a,-.047),.021,.046,'Carved stone')
        if not east:
            f.lump(*p(1.152,a,-.11),.029,.027,.031,'Moulding',n=5,bands=2)
    if east:
        for i in range(6):
            a = pi/3.*i
            f.beam(p(.987,a,-.087),p(.987,a+2.*pi/3.,-.087),.036,.047,'Carved stone')
    else:
        for s in (-1,1):
            f.box(s*.089,-.116,.0,.026,.033,.194,'Gold leaf')
            f.beam((s*.094,-.117,.093),(.0,-.117,-.06),.03,.036,'Gold leaf')


def lancet(f,w,h,glass,trim='Cornice',ornate=False):
    rise = min(w*.793,h*.49)
    rim = min(.067,.136*w)
    arch(f,w,h-rise,rise,rim,trim,glass,n=8,pointed=True,deep=ornate)
    f.box(.0,-.026,-.014,w+rim*2.39,.127,.056,trim)
    if not ornate:
        panel(f,.0,-.027,h*.41,.021,h*.81,'Buff')
        return
    for s in (-1,1):
        arch(f.child(x=.228*s*w,d=-.031),.389*w,h-rise*.967,.284*w,
             .023,'Moulding',n=6,pointed=True)
    f.box(.0,-.041,(h-rise*.84)*.5,.043,.069,h-rise*.84,'Carved stone')
    fillet(f.child(z=h-.346*w),w*.114,-.041,.024,'Moulding',12)
    for i in range(2):
        panel(f,.0,-.067,(i+1)*(h-rise)/3.,w,.027,'Bronze')


def crocket(f,h,w,tone='Marès daurat',fine=False):
    """Square tabernacle with a tapering stone finial."""
    f.box(.0,.0,.194*h,w,w,.389*h,tone)
    f.box(.0,.0,.366*h,1.161*w,1.161*w,.081*h,'Cornice')
    f.tube((.0,.0,.371*h),(.0,.0,.884*h),.767*w,tone,.127*w,n=4)
    f.lump(.0,.0,.893*h,.191*w,.191*w,.043*h,'Carved stone',n=6,bands=2)
    if fine:
        f.box(.0,.0,.964*h,.116*w,.137*w,.116*h,'Cornice')
        f.box(.0,.0,.971*h,.586*w,.13*w,.033*h,'Moulding')
        for i in range(4):
            u = spoke(f,.497*w,i*pi/2.)
            arch(u.child(z=.039*h),.513*w,.161*h,.093*h,.016,'Buff','Shadow',n=4,pointed=True)
            for j in range(3):
                r = w*(.51-.113*j)
                f.lump(*radial(r,i*pi*.5,h*(.471+.141*j)),w*.16,w*.146,.049*h,
                       'Moulding',n=5,bands=2)


def ridge(f,w,h,depth):
    """Cusped coping on the triangular west gable."""
    f.prism([(-w*.5,.0),(w*.5,.0),(.0,h)],.0,depth,'Marès')
    f.box(.0,-.019,.027,w+.073,.097,.066,'Carved stone')
    for s in (-1,1):
        f.beam((w*s*.516,-.041,.0),(.0,-.041,h+.041),.087,.144,'Cornice')
        f.beam((w*s*.411,-.049,.0),(.0,-.049,h-.243),.053,.103,'Marès fosc')
        for i in range(1,9):
            r = i*.107
            f.lump(w*.489*(1.-r)*s,-.037,h*r+.071,.074,.081,.069,'Carved stone',
                   n=5,bands=2)
    for i in range(9):
        x = (i-4)*.079*w
        h0 = h*(.681-abs(x)*1.529/w)
        lancet(f.child(x,-.036,.119),.131,.834*h0,'Shadow','Marès daurat')


def main_turret(f):
    for i,(z,h,w) in enumerate(((.0,2.694,.467),(2.694,2.841,.429),(5.535,.684,.387))):
        g = f.child(z=z)
        g.box(.0,.019,h*.5,w,.486,h,'Marès daurat')
        g.box(.0,-.031,h-.039,w+.117,.653,.087,'Cornice')
        g.box(.0,-.026,.053,w+.093,.647,.119,'Carved stone')
        for s in (-1,1):
            g.tube((w*.39*s,-.247,.041),(w*.39*s,-.247,h-.061),.043,'Cornice',n=6)
        lancet(g.child(d=-.231,z=.197),.204,h-.371,'Shadow','Marès fosc')
    g = f.child(z=6.211)
    profile(g,[(.0,.417),(.073,.387),(.123,.297)],'Carved stone',8,pi/8,True)
    for i in range(4):
        u = spoke(g,.266,i*pi/2.)
        u.box(.0,.107,.354,.361,.224,.531,'Marès daurat')
        arch(u.child(z=.124),.154,.361,.137,.043,'Cornice','Hollow',n=6,pointed=True)
        crocket(g.child(*radial(.301,pi/4+i*pi/2,.011)),.944,.149,fine=True)
    profile(g,[(.621,.26),(.707,.317),(.744,.273),(.877,.211),(1.737,.044)],
            'Marès daurat',8,pi/8,True)
    for i in range(8):
        a = (i+.5)*pi/4
        g.tube(radial(.327,a,.696),radial(.054,a,1.757),.029,'Cornice',.019,n=5)
        for j in range(5):
            g.lump(*radial(.317-.053*j,a,.791+.193*j),.027,.041,.051,
                   'Carved stone',n=5,bands=2)
    finial(g.child(z=1.714),.067,.31)


def portal(f):
    """Twin leaves of carved walnut under the retained Renaissance portal."""
    for i in range(4):
        tone = ('Marès fosc','Moulding','Shadow','Marès daurat')[i]
        arch(f.child(d=-i*.051),1.311+.157*i,1.591,.741+.126*i,.093,tone,
             'Hollow' if not i else None,n=12,pointed=True,deep=True)
    for s in (-1,1):
        g = f.child(.261*s,-.071,.0)
        g.box(.0,.0,.679,.517,.094,1.354,'Walnut')
        for i in range(2):
            for j in range(5):
                x,z = (i-.5)*.231,.156+.253*j
                panel(g,x,-.056,z,.211,.223,'Cedar')
                panel(g,x,-.063,z,.166,.174,'Pitch')
                g.lump(x,-.071,z,.046,.031,.057,'Bronze',n=5,bands=2)
        for i in range(2):
            x = s*(.594+.146*i)
            g = f.child(x,-.157,.0)
            column(g,1.487,.071,'Marès daurat',False)
            g.box(.0,.0,.17,.184,.193,.333,'Sandstone')
            g.box(.0,-.011,1.407,.197,.211,.119,'Carved stone')
        figure(f.child(.336*s,-.157,1.534),.377,'Carved stone',-s)
    panel(f,.0,-.139,1.437,1.421,.109,'Cornice')
    f.box(.0,-.179,1.493,1.761,.197,.077,'Marès daurat')
    arch(f.child(d=-.123,z=1.514),.429,.291,.207,.049,'Cornice','Shadow')
    figure(f.child(d=-.209,z=1.529),.454,'Moulding',1.,True)
    for s in (-1,1):
        f.beam((s*1.067,-.234,1.727),(.0,-.234,3.061),.089,.149,'Cornice')
        for i in range(6):
            f.lump(s*(1.026-.16*i),-.273,1.859+.197*i,.063,.069,.061,
                   'Carved stone',n=5,bands=2)
    finial(f.child(d=-.237,z=3.013),.037,.189)


def western_front():
    f = seu.child(name='Portal major de Ponent')
    f.box(.0,.097,2.866,2.914,.426,5.749,'Marès')
    f.box(.0,-.134,5.734,2.977,.151,.141,'Cornice')
    f.box(.0,-.141,5.459,2.841,.104,.083,'Marès daurat')
    f.box(.0,-.141,3.19,2.841,.139,.084,'Marès daurat')
    ridge(f.child(d=-.146,z=5.749),2.887,1.583,.346)
    finial(f.child(d=-.073,z=7.277),.086,.447)
    rose(f.child(d=-.124,z=4.297),.921)
    portal(f.child(d=-.131))
    for s in (-1,1):
        g = f.child(s*1.436,-.171)
        main_turret(g)
        aisle = f.child(s*2.081)
        aisle.box(.0,.079,2.057,1.197,.411,4.113,'Marès')
        aisle.box(.0,-.116,2.237,1.137,.233,.107,'Cornice')
        aisle.box(.0,-.116,4.081,1.194,.234,.109,'Cornice')
        ridge(aisle.child(d=-.123,z=4.111),1.261,.729,.263)
        lancet(aisle.child(d=-.141,z=.346),.61,1.563,panes[0],ornate=True)
        lancet(aisle.child(d=-.141,z=2.457),.617,1.337,vitrail[0],ornate=True)
        for x,w,h in ((2.623,.389,4.677),(3.271,.316,3.586)):
            a = f.child(x*s)
            a.box(.0,-.113,h*.5,w,.619,h,'Marès daurat')
            for z in (.167,2.171,h-.084):
                a.box(.0,-.142,z,w+.11,.673,.097,'Cornice')
            for u in (-1,1):
                a.tube((.361*w*u,-.426,.107),(.361*w*u,-.426,h-.017),.037,'Cornice',n=5)
            crocket(a.child(d=-.119,z=h),1.17,w*.9,fine=True)
        f.light('Rosassa',(s*1.143,-1.849,3.274),5.989,.378,'ffba5e',
                (s*.634,-.131,5.314))
        g.light('Agulles',(.0,-.914,5.936),2.419,.337,'ffd493',(.0,.0,6.719))
        f.light('Immaculada',(s*.809,-1.031,.211),5.716,.346,'ffb96c',(.0,-.173,1.544))
    for j in range(6):
        h = .0335*(j+1)
        d = -1.09+j*.134
        f.box(.0,d+.61,-.201+h*.5,3.117-.079*j,1.239,h,'Pale courses')


def strut(f,x0,x1,head,foot,rise,w):
    """Open flying buttress. The soffit springs vertically from the outer pier."""
    z = head-rise
    for i in range(8):
        a,b = i/8.,(i+1)/8.
        shell = []
        for t in (a,b):
            x = x0+(x1-x0)*t
            lower = foot-.671+(.671+z-foot)*sqrt(max(.0,1.-t*t))
            shell.append((x,lower))
        shell.extend([(x1*(t)+(1.-t)*x0,(1.-t)*head+t*foot) for t in (b,a)])
        f.prism(shell,-.5*w,w,'Marès')
    f.beam((x0,.0,head),(x1,.0,foot),.097,w+.067,'Cornice')
    f.beam((x0,.0,head-.074),(x1,.0,foot-.074),.067,w+.031,'Marès daurat')


def buttress(f,detail):
    x = 3.324
    f.box(x,.0,2.107,.359,.319,4.231,'Marès daurat')
    f.box(x+.169,.0,1.131,.184,.397,2.263,'Marès')
    for z,w,b,h in ((.079,.591,.449,.191),(.474,.49,.43,.096),
                    (2.173,.574,.416,.094),(3.973,.424,.411,.081),
                    (4.216,.461,.421,.097)):
        f.box(x+.031,.0,z,w,b,h,'Cornice')
    f.prism([(x+.114,2.139),(x+.266,2.139),(x+.123,2.793)],-.166,.332,'Sandstone')
    f.box(x,.0,4.371,.32,.31,.287,'Marès')
    crocket(f.child(x,z=4.463),1.169,.289,'Marès daurat',detail)
    f.box(1.419,.0,5.064,.257,.237,1.741,'Marès daurat')
    f.box(1.396,.0,5.949,.379,.377,.159,'Cornice')
    crocket(f.child(1.417,z=6.021),.691,.213)
    f.box(2.594,.0,3.326,.17,.14,1.51,'Marès daurat')
    strut(f,1.394,3.329,5.803,4.271,.263,.224)
    strut(f,2.524,3.291,4.163,3.253,.211,.176)
    if detail:
        for s in (-1,1):
            f.box(3.487,.097*s,3.054,.061,.061,1.739,'Cornice')
        f.tube((3.523,.0,2.317),(3.881,.0,2.224),.041,'Shadow',.066,n=6)
        f.lump(3.859,.0,2.217,.089,.056,.077,'Carved stone',n=6)


def mirador(f):
    """The seaward entrance and its canopy below the paired gablets."""
    g = f.child(d=-.131)
    g.box(.0,.061,1.286,1.253,.136,2.597,'Marès')
    g.box(.0,.327,2.431,1.336,.74,.178,'Cornice')
    for i in range(4):
        arch(g.child(d=-i*.039),.73+.091*i,1.157,.431+.125*i,.061,
             ('Marès fosc','Cornice','Carving','Moulding')[i],
             glass=None if i else 'Walnut',n=10,pointed=True,deep=True)
    for i in range(2):
        for j in range(3):
            x,z = (i-.5)*.361,.204+.356*j
            panel(g,x,-.026,z,.316,.314,'Cedar')
            panel(g,x,-.029,z,.273,.254,'Pitch')
            g.lump(x,-.039,z,.047,.031,.047,'Bronze',n=6,bands=2)
    g.box(.0,-.061,.581,.081,.117,1.161,'Carved stone')
    g.box(.0,-.079,1.103,.834,.126,.086,'Marès daurat')
    for j in range(5):
        figure(g.child(.147*(j-2),-.066,1.131),.264,'Carved stone')
    ridge(g.child(d=-.073,z=2.459),1.193,.899,.331)
    for s in (-1,1):
        for i in range(2):
            x = (.47+.089*i)*s
            column(g.child(x,-.173),1.167,.043,detail=False)
        crocket(g.child(.534*s,-.073,2.451),.657,.156,fine=True)
    finial(g.child(d=.014,z=3.291),.071,.306)
    g.light('Mirador',(.0,-1.237,.137),5.513,.357,'ffba77',(.0,-.143,1.413))


def nave():
    nave = seu.child(name='Voltes i arcbotants')
    nave.box(.0,.5*length,2.913,2.669,length,5.841,'Marès')
    nave.box(.0,.5*length,5.831,2.844,length,.146,'Cornice')
    nave.box(.0,.5*length,5.921,2.491,length,.047,'Limestone')
    for s in (-1,1):
        tilt = 0. if s==1 else 180.
        quality = s==1
        nave.box(1.956*s,.5*length,2.016,1.323,length,4.059,'Marès')
        nave.box(1.946*s,.5*length,4.106,1.417,length,.097,'Cornice')
        nave.box(2.943*s,.5*length,1.091,.733,length,2.197,'Marès')
        nave.box(2.921*s,.5*length,2.209,.784,length,.096,'Cornice')
        for j in range(9):
            buttress(nave.child(d=j*bay,turn=tilt),quality)
        for j in range(8):
            d = bay*(j+.5)
            face = nave.child(d=d,turn=tilt+90.)
            lancet(face.child(d=-1.341,z=4.336),.487,1.204,panes[2],'Marès daurat',
                   quality)
            lancet(face.child(d=-2.629,z=2.474),.659,1.391,panes[2+j%2],'Cornice',quality)
            g = face.child(d=-3.317)
            if j==3 and quality:
                mirador(g)
            else:
                lancet(g.child(z=.44),.437,1.364,panes[(3*j+2)%7],'Marès daurat',quality)
                g.box(.0,.004,.24,1.234,.114,.136,'Pedra')
                g.box(.0,.014,1.993,1.24,.087,.076,'Cornice')
            if quality and j%2==0:
                g.light('Arcbotants',(-.263,-.741,.271),6.281,.414,'ffbe6f',
                        (-.393,.071,3.317))
                g.light('Volta',(-.389,-.84,2.246),3.616,.441,'ffcf85',
                        (-.533,.297,4.834))
        for j in range(8):
            x = 1.794*s
            nave.box(x,bay*j+.049,4.161,1.003,.066,.049,'Marès daurat')
    for j in range(1,8):
        nave.box(.0,bay*j,5.951,2.471,.064,.059,'Marès daurat')
    for x in (-1.274,1.274):
        nave.box(x,.5*length,6.011,.071,length,.197,'Marès daurat')


def apses():
    rng = Random(1309)
    f = seu.child(d=length,name='Capella Reial')
    end = f.child(turn=180.)
    end.box(.0,.0,3.067,2.671,.276,6.167,'Marès')
    end.box(.0,.0,6.147,2.743,.419,.116,'Cornice')
    rose(end.child(d=-.141,z=5.009),.821,True)
    for s in (-1,1):
        crocket(end.child(x=1.259*s,z=6.161),.536,.176)
    # Half octagons close the two side aisles and the two chapels on the axis.
    for x,d,r,b,h in ((-1.966,.0,.664,.067,3.831),(1.966,.0,.664,.067,3.831),
                      (.0,.0,1.298,2.031,3.803),(.0,2.317,.791,1.117,2.311)):
        g = f.child(x,d)
        if b>.1:
            g.box(.0,b*.5,h*.5,2.*r,b+.033,h,'Marès')
        g = g.child(d=b)
        profile(g,[(.0,r),(h,r)],'Marès',10,closed=True)
        profile(g,[(h-.136,r*1.037),(h-.041,r*1.041),(h+.026,r)],'Cornice',10,closed=True)
        profile(g,[(h+.027,r),(h+.041,r*.811),(h+.167,.221*r)],'Pale courses',10,closed=True)
        for i in range(5):
            a = (.6+.2*i)*pi
            x0,d0,_ = radial(.939*r,a)
            u = g.child(x0,d0,turn=a*180./pi)
            lancet(u.child(z=h*.546),.327*r,h*.337,pane(rng),'Cornice')
            pier = g.child(*radial(r,a-.1*pi))
            pier.box(.0,.0,.513*h,.139,.127,1.041*h,'Marès daurat')
            if i in (0,2,4):
                crocket(pier.child(z=1.014*h),.513,.129)
    for s in (-1,1):
        for i in range(3):
            u = f.child(1.297*s,.341+i*.727,turn=90.*s)
            lancet(u.child(z=1.091),.337,2.311,panes[3],'Cornice',s==1)
            u.box(-.353,.0,1.917,.141,.257,3.873,'Marès daurat')
            crocket(u.child(-.351,z=3.817),.579,.129)


def bell_tower():
    """Square north belfry with an open bell chamber and crenellated roof."""
    f = city.child(5.943,4.57,-.477,name='Campanar')
    w = 1.619
    f.box(.0,.0,2.776,w,w,5.576,'Marès fosc')
    f.box(.0,.0,5.617,w+.163,w+.163,.157,'Cornice')
    for i in range(4):
        a = i*pi*.5
        g = spoke(f,w*.5,a)
        for k in range(4):
            z = k*1.171+.489
            g.box(.0,.0,z,w+.151,.18,.097,'Marès daurat')
            lancet(g.child(x=.189*(-1)**k,z=z+.13),.173,.691,'Hollow')
        g.box(-w*.499,.071,6.056,.193,.211,.937,'Marès')
        for x in (-.403,.403):
            h = g.child(x,.0,5.674)
            spandrel(h,.594,.487,.211,.157,'Marès daurat')
            arch(h,.594,.487,.211,.057,'Cornice',n=6)
            h.tube((.0,.316,.493),(.0,.316,.294),.089,'Bronze',.156,n=7)
            h.tube((.0,.316,.301),(.0,.316,.256),.153,'Cast brass',.187,n=7)
            h.tube((.0,.316,.437),(.0,.316,.793),.061,'Walnut',n=5)
        g.box(.0,.071,6.054,.211,.211,.897,'Marès daurat')
        g.box(.0,.041,6.61,w+.11,.14,.197,'Pedra')
        for j in range(5):
            g.box((j-2)*.324,.014,6.773,.161,.226,.221,'Marès')
    f.box(.0,.0,6.493,w+.19,w+.19,.146,'Cornice')
    f.light('Campanar',(.0,-.446,5.841),2.673,.229,'ffb756')


def terrace():
    def level(i,j):
        u,d = world((i-48)*1.027,-6.437+20.3*(j/26.))
        return xyz(u,d,grade(u,d))
    grid_mesh('Road bed',96,26,level,'Pavement')
    f = city.child(name='Bastió')
    f.box(.0,-6.317,-1.426,98.61,.427,2.911,'Muralla')
    for x0,x1 in ((-49.3,-17.937),(-17.026,-1.297),(-.163,13.041),(14.147,49.3)):
        x = .5*(x0+x1)
        f.box(x,-6.319,.094,x1-x0,.436,.313,'Pedra')
        f.box(x,-6.371,.237,x1-x0,.473,.061,'Limestone')
    f.box(.0,-7.781,.134-high,98.61,2.71,.361,'Pedra')
    seu.box(.0,5.036,-.11,7.211,10.949,.237,'Pedra')
    seu.box(.0,11.173,-.11,3.093,4.789,.237,'Pedra')
    seu.box(.0,13.031,-.11,1.716,2.527,.237,'Pedra')
    for j in range(6):
        g = f.child(3.5*bay,-3.521-.117*j)
        g.box(.0,.0,.164-.016*j,1.343+.06*j,.154,.076+.033*j,'Cornice')


def grade(x,d):
    # The sea wall, the palace and the cathedral stand on one level. Behind them
    # the ground falls away with the streets of the town.
    dip = min(1.,max(.0,(plan(x,d)[1]+5.841)/8.713))
    return high+(town.ground(x,d)-town.level)*dip*dip*(3.-2.*dip)


def old_town():
    """The two rows of tall houses along the sea wall."""
    rng = Random(1737)
    near = District('Passeig de Dalt Murada',1351,.034)
    for row in range(2):
        d = -3.984+3.114*row
        for x,stop in ((-49.,-23.917),(18.661 if row==0 else 17.491,46.)):
            while x<stop:
                w,b = min(stop-x,rng.uniform(1.971,3.677)),rng.uniform(1.577,2.231)
                if w<1.417:
                    break
                u,v = x+.5*w,d+rng.uniform(-.251,.223)
                x += w+rng.uniform(.191,.416)
                wx,wd = world(u,v)
                if abs(wx)>39.481 or wd+.5*(w*sn+b*cs)>26.011:
                    continue
                tilt = radians(turn)+rng.uniform(-.046,.023)
                # Two floors on the right, where the town would hide the plain.
                floors = 2 if wd>10. else 3
                h = rng.uniform(1.764,3.376) if floors==3 else rng.uniform(1.376,1.904)
                wall = rng.choice(('white','stone','cream','ochre','sandstone','white','rose'))
                roof = rng.choice(('redtile','tile','tile','zinc','tile'))
                style = rng.choice(('hip','flat','hip','gable','hip'))
                rise = rng.uniform(.287,.511)
                floor = min(grade(*world(u+w*s,v+b*t)) for s in (-.517,.517)
                            for t in (-.517,.517))-.017
                near.house(wx,wd,floor,w,b,h,floors,wall,roof,tilt,style=style,
                           rise=rise,chimneys=rng.randint(0,2),bays=max(3,round(w*1.591)))
                if abs(wx)<32.:
                    g = Frame('Miradors',wx,wd,floor,tilt*180./pi)
                    shutters(g,w,b,h,rise,style,round(wx*123+wd),floors)


def palmera(p,rng,x,d,z,h):
    """A tall street palm. Its fronds are bent ribbons, the lowest of them dry and hanging."""
    lean = rng.uniform(-.05,.05)*h
    p.tube((x,d,z-.1),(x+lean,d,z+.9*h),.024*h,'8d7256',.018*h,n=5)
    tint = rng.sample(('4c6b34','5f7f3c','7d9348','3d5a33'),2)
    first = rng.uniform(0,1.)
    for j in range(17):
        a = first+j*2.399
        c,s = cos(a),sin(a)
        rise,reach,drop = ((.13,.15,-.02),(.07,.2,-.09),(-.02,.14,-.17))[min(2,j//6)]
        row = [(x+lean+r*c*h,d+r*s*h,z+(.9+q)*h,w*h) for r,q,w in
               ((.01,0,.008),(.45*reach,.8*rise+.02,.026),(.85*reach,.6*rise+.4*drop,.024),(reach,drop,.004))]
        for P,R in zip(row,row[1:]):
            p.face([(P[0]+s*P[3],P[1]-c*P[3],P[2]),(R[0]+s*R[3],R[1]-c*R[3],R[2]),
                    (R[0]-s*R[3],R[1]+c*R[3],R[2]),(P[0]-s*P[3],P[1]+c*P[3],P[2])],tint[j%2])


def moli(h,pump=None,tilt=.2):
    """A windmill of the plain, with six canvas sails or with the slatted wheel and tail of a pump."""
    p = city_parts()
    p.block(0,0,.1*h,.54*h,.44*h,.22*h,'ecd6ae')
    p.block(0,0,.215*h,.58*h,.48*h,.02*h,'c98d63')
    p.vertical(0,0,0,.62*h,.13*h,'efe0c0',.102*h,n=12)
    p.vertical(0,0,.62*h,.8*h,.125*h,'7d6354',.01*h,n=12)
    y,z,r = -.18*h,.66*h,.4*h
    p.tube((0,.02*h,z),(0,y-.03*h,z),.022*h,'7d6354',n=6)
    n = 14 if pump else 6
    inner,wide,skew = (.46,.27,.5) if pump else (.2,.2,.8)
    for k in range(n):
        a = tilt+k*2*pi/n
        c,s = cos(a),sin(a)
        def at(along,across):
            return along*r*c-across*r*s,y,z+along*r*s+across*r*c
        p.face([at(.02,-.022),at(1.,-.016),at(1.,.016),at(.02,.022)],'8a6a52')
        def cloth(corners,lift,mat):
            p.face([(u,v-lift*h,w) for u,v,w in (at(*q) for q in corners)],mat)
        cloth([(inner,.016),(.98,.016),(.98,.016+wide),(inner,.016+wide*skew)],.008,'fbf4e4')
        if pump:
            cloth([(.8,.0),(1.,.0),(1.,.03+wide),(.8,.03+wide*.83)],.016,pump)
    if pump:
        p.block(0,.32*h,z,.02*h,.56*h,.02*h,'7d6354')
        p.block(0,.56*h,z,.012*h,.2*h,.2*h,pump)
    return p


def gesa():
    """The slab of bronze glass on the eastern shore."""
    p,w,l,h = city_parts(),2.4,.8,3.38
    wall = bd.facade('3b312b',.2,.26,pane=(.88,.8),frame='55463a',glass=('2a2421','8f7355'),lit=.3)
    e = [(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]
    for a,b in zip(e,e[1:]+e[:1]):
        p.face([(*a,0),(*b,0),(*b,h),(*a,h)],wall)
    p.face([(*q,h) for q in e],'8d8378')
    p.block(0,0,h+.12,.5*w,.6*l,.24,'8d8378')
    p.lattice = .2,.26,12,4
    return p


def ciutat():
    """From the old town to the farms of the plain."""
    rng = Random(4129)
    marks = []
    def skyline(u,top,parts,angle=.3,ahead=5.,width=3.,**look):
        x,d = town.spot(u,top)
        marks.append(u)
        # Keep the houses in front of it from hiding its foot.
        town.reserve(x*(1-.004*ahead),d-.62*ahead,width,ahead,.1)
        town.put(parts,x,d,angle,**look)
    mares = dict(wall='e3bd87',trim='f0d5a6',roof='tile')
    skyline(-6.6,.4365,bd.church(4.7,1,cap='c9a06c',head='spire',storeys=3,**mares),.75,name='Santa Eulàlia',haze=.09,flood=.35)
    skyline(-9.6,.432,bd.church(3.7,1,cap='b9835a',head='pyramid',storeys=3,**mares),.5,name='Sant Nicolau',haze=.12,flood=.3)
    skyline(-13.2,.428,bd.church(4.,1,cap='c08a5c',head='pyramid',storeys=3,**mares),.9,name='Sant Miquel',haze=.14,flood=.3)
    skyline(6.9,.4345,bd.church(4.4,1,cap='b9835a',head='helm',storeys=3,**mares),-.5,name='Sant Francesc',haze=.09,flood=.35)
    skyline(13.3,.432,bd.church(3.6,1,cap='c08a5c',head='pyramid',storeys=2,**mares),.4,name='Monti-sion',haze=.12,flood=.3)
    # The old power company and the congress palace stand near the eastern shore.
    skyline(11.2,.4245,gesa(),.3,name='GESA',haze=.12)
    skyline(17.,.4235,bd.skyscraper(2.6,3.1,.9,style='slab',tone='efe6d4',pitch=.2,storey=.24),.25,name='Palau de Congressos',haze=.16)
    for u,top,h,w,tone in ((-20.2,.418,2.7,1.6,'e8d5b0'),(-16.4,.4155,2.5,1.8,'d9b48c'),(-11.4,.4165,2.4,1.7,'efe0c4'),
                           (-7.9,.4145,2.6,1.4,'e2c39c')):
        skyline(u,top,bd.skyscraper(h,w,.62*w,style='slab',tone=tone,pitch=.18,storey=.22),town.turn,3.,2.6,
                name='Eixample • torres',haze=.2)
    for k,(u,top,h,pump) in enumerate((
            (7.95,.413,3.5,None),(9.25,.4065,2.1,'c9574a'),(10.05,.4055,1.7,None),(12.9,.4125,3.1,None),
            (14.4,.407,2.1,'4f8f84'),(15.15,.4055,1.7,None),(18.8,.413,3.4,None),(20.1,.4065,2.1,'c9574a'),(21.4,.41,2.6,None))):
        skyline(u,top,moli(h,pump,.2+.3*k),rng.uniform(-.3,.3),9.,2.8,name='Pla de Sant Jordi • molí',
                haze=.14 if h>2.5 else .22,flood=.15)
    def kinds(x,d):
        u = town.lens.see(x,d,0)[0]
        if u>6.6 and d>42.:
            # The market gardens and pumps of Sant Jordi begin where the streets end.
            return rng.choice(('field','field','villas','field','copse') if d>52. else ('villas','field','park','villas'))
        if d<42.:
            return rng.choice(('old','old','old','quarter','old','square' if d>14. else 'old','park'))
        if d<74.:
            return rng.choice(('quarter','old','quarter','estate','old','park'))
        return rng.choice(('villas','quarter','estate','copse','field','industry') if u<5.5 and d<92. else
                          ('field','villas','copse','field'))
    def behind(x,d):
        u,v = plan(x,d)
        return v>7.3 or v>1.1 and not -14.3<u<18.4 or d>25.2 and v>-4.6
    # Palms along the streets and in the courtyards, in three steps of the haze.
    rows = [city_parts() for k in range(3)]
    for j in range(150):
        d = rng.uniform(-9.,66.)
        x = rng.uniform(-1,1)*town.lens.reach(d)
        u = town.lens.see(x,d,0)[0]
        if not behind(x,d) or not town.plots.fits(x,d,.6,.6) or min(abs(u-m) for m in marks)<.6:
            continue
        town.reserve(x,d,.6,.6)
        palmera(rows[min(2,max(0,int(d/22.)))],rng,x,d,town.ground(x,d),3.5*town.size(d)*rng.uniform(.8,1.15))
    for k,p in enumerate(rows):
        bd.put(p,'Palmeres',0,0,0,haze=town.air(11.+22.*k),sky=.1)
    town.fill(kinds=kinds,where=behind,rise=.21,roof=('hip','flat','hip'),old=('hip','gabled','flat','hip'),
              walls=('efd9b0','e6c390','f4ead6','dfb27c','ecd7ba','d99f74','f1e2c6'),
              roofs=('c4744f','cf8a5e','b5654a','c99a6e'),trees=('4b6a3a','3a5835','6a7f41','55743a'),
              crops=('b3a05c','93a058','c2ab6a','a98f58'),lawn='7f8c4a',paving='c4ad8c',leafy=1.05,cypress=.14,pines=.34,
              lit=.35,lamps=4,glow=.7,slabs=(5,6,7))
    town.stats()


def serra():
    """The wall of the Tramuntana, the two table hills of Alaró and the plain up to Randa."""
    bd.hills('Raiguer',[(-34,1.3),(-26,1.35),(-22,1.05),(-18,1.12),(-14,.8),(-10,.72),(-7,.55),(-4,.42),(0,.32),(5,.26),(34,.2)],
                       d=124.,foot=.397,haze=.24,woods=('5d7148','a39759'),canopy=.05,seed=6,lights=60,detail=.72)
    bd.mountains('Castell d’Alaró',[(-34,.2),(-13.6,.3),(-11.4,.7),(-10.1,1.15),(-9.5,1.5),(-9.25,2.1),(-8.05,2.22),(-7.85,1.55),
                 (-7.3,1.2),(-6.85,1.38),(-6.65,1.95),(-5.6,1.88),(-5.4,1.3),(-4.7,.85),(-3.6,.45),(-1,.2),(34,.05)],
                 d=150.,foot=.3965,haze=.33,sky=.06,rugged=.55,spread=4.2,treeline=.62,rock=('c2ad97','8f8590'),
                 cover=('5f7250','7f8a58'),seed=14,detail=.95)
    major = bd.mountains('Serra de Tramuntana',[(-34,2.5),(-27,3.1),(-24.4,2.5),(-22.6,2.95),(-21.2,3.3),(-20,2.75),(-18.4,2.6),(-16.8,3.05),
                 (-15.2,3.6),(-14.2,4.),(-13.3,3.5),(-12.3,2.8),(-11.6,3.),(-10.8,3.45),(-10.1,3.2),(-9.3,2.3),(-8.4,1.6),
                 (-7.2,1.35),(-6.,1.5),(-5.,1.25),(-3.8,.8),(-1.5,.55),(3,.3),(34,.1)],
                 d=188.,foot=.396,haze=.45,sky=.12,rugged=1.,rock=('aaa09c','77727f'),cover=('65755f','7f8763'),
                 treeline=.32,seed=9,detail=.9)
    # The white radar domes on the summit of Puig Major.
    p = city_parts()
    for x in (-.42,.3):
        for z0,z1,r0,r1 in ((0,.1,.13,.2),(.1,.24,.2,.17),(.24,.32,.17,.04)):
            p.vertical(x,-.1,z0,z1,r0,'f4f0e8',r1,n=10)
    bd.put(p,'Puig Major • radar',*major.crest(-14.2),haze=.4,paint=True)
    randa = bd.mountains('Massís de Randa',[(-34,0.),(4.2,.05),(5.8,.3),(6.9,.75),(7.6,1.35),(8.1,1.62),(9.3,1.7),(11,1.64),(12.4,1.68),
                 (13.,1.35),(14.2,.95),(16.,.62),(19,.5),(34,.35)],
                 d=162.,foot=.3965,haze=.36,sky=.08,rugged=.45,treeline=1.1,rock=('b9a28e','8b8290'),cover=('647552','8a8f5e'),
                 seed=21,detail=.85)
    p = city_parts()
    p.block(-.5,-.1,.12,.9,.5,.4,'e8d2a8')
    p.block(.1,-.1,.2,.3,.3,.6,'e8d2a8')
    for x,h in ((1.,1.1),(1.5,.8)):
        p.vertical(x,-.1,0,h,.045,'d9695a',.02,n=5)
    bd.put(p,'Santuari de Cura',*randa.crest(8.9),haze=.3,flood=.2,paint=True)
    bd.hills('Serres de Llevant',[(-34,0.),(-5,.2),(-2,.4),(1,.42),(4,.58),(6,.5),(9,.45),(15,.6),(17.4,.8),(18.8,1.25),(19.8,.9),
             (22,.65),(34,.5)],d=196.,foot=.396,haze=.52,sky=.14,woods=('6f7a72','8a8c74'),seed=4,detail=.6)


def merlons(f,w,h,count):
    f.box(.0,.0,.049,w,.174,.126,'Marès daurat')
    for j in range(count):
        x = w*((j+.5)/count-.5)
        f.box(x,.0,.536*h,w*.574/count,.163,.934*h,'Palau')
        f.box(x,.0,h,w*.667/count,.187,.043,'Cornice')


def mullion(f,w,h,mat='Hollow'):
    arch(f,w,h-w*.59,w*.59,.039,'Cornice','Marès fosc',n=8,pointed=True)
    for s in (-1,1):
        arch(f.child(.219*s*w,-.021),.379*w,h*.614,.227*w,.017,'Cornice',mat,
             n=6,pointed=True)
    f.box(.0,-.041,.301*h,.041,.061,.647*h,'Carving')
    f.box(.0,-.027,-.017,w+.119,.149,.047,'Cornice')
    f.lump(.0,-.048,h*.847,.041,.026,.046,'Hollow',n=7,bands=2)


def royal_tower(f,w,h,angel=False):
    f.box(.0,.0,.5*h,w,w,h,'Palau')
    for z,depth,dz in ((.196,.127,.393),(.439,.077,.064),(h-.611,.041,.056),
                       (h-.253,.151,.071),(h-.134,.13,.179),(h-.017,.171,.071)):
        f.box(.0,.0,z,w+depth,w+depth,dz,'Pedra' if z<.411 else 'Cornice')
    for j in range(4):
        g = spoke(f,w*.5,j*pi/2.)
        merlons(g.child(z=h),w+.081,.314,5)
        for k in range(5):
            g.box((k-2)*w*.203,-.061,h-.313,.113,.127,.166,'Carving')
        for k in range(2):
            x = (-1)**k*w*.147
            z = .819+k*.997
            panel(g,x,-.017,z,.113,.291,'Marès fosc')
            panel(g,x,-.027,z,.044,.239,'Hollow')
        mullion(g.child(d=-.019,z=h-1.283),.419,.536,panes[(j+3)%7])
        if angel:
            lancet(g.child(d=-.017,z=h-2.811),.287,.843,panes[2])
    if angel:
        g = f.child(z=h)
        hip(g,w,w,.569,'Dark tile',w*.499)
        g.tube((.0,.0,.417),(.0,.0,.986),.033,'Bronze',n=7)
        g.lump(.0,.0,.741,.114,.109,.133,'Bronze',n=8)
        figure(g.child(z=.873),.494,'Old copper',1.,True)
        for s in (-1,1):
            wing = [(.0,1.147),(.149*s,1.094),(.381*s,1.296),(.371*s,1.453),
                    (.167*s,1.343)]
            g.prism(wing if s==1 else wing[::-1],.039,.054,'Old copper')
        g.tube((.123,.0,1.126),(.467,.0,1.396),.013,'Gold leaf',.031,n=6)


def senyera(f):
    f.tube((.0,.0,.0),(.0,.0,1.767),.023,'Cedar',.014,n=7)
    f.lump(.0,.0,1.779,.043,.043,.051,'Gilt',n=6)
    def point(u,v):
        return (-.899*u,.161*sin(u*2.51*pi+v*.883)*u,1.727-.511*v-.103*u+.026*sin(u*7.))
    for i in range(12):
        for j in range(9):
            u,v = i/12.,j/9.
            tint = 'Scarlet' if j%2 else 'Canary'
            f.face([point(u,v),point(u+1./12.,v),point(u+1./12.,v+1./9.),
                    point(u,v+1./9.)],tint)


def almudaina():
    """Round lower arcade, pointed loggia and four pairs of windows above it."""
    p = city.child(-7.833,-2.347,name='Palau de l’Almudaina')
    p.box(.0,2.647,1.843,5.821,3.941,3.716,'Palau')
    p.box(.0,.396,1.281,5.743,.876,.107,'Pale courses')
    p.box(.0,.437,2.733,5.71,.831,.117,'Marès daurat')
    p.box(.0,.264,2.819,5.729,.617,.111,'Cornice')
    for k in range(7):
        x = (k-3)*.677
        f = p.child(x)
        for i,(w,head,rise,z,lintel) in enumerate(((.537,.849,.267,.0,.143),
                                                   (.561,.941,.316,1.323,.129))):
            g = f.child(z=z)
            spandrel(g,w,head,rise,.276,'Palau',bool(i),10,lintel)
            arch(g,w,head,rise,.043,'Cornice',n=8,pointed=bool(i))
            column(g.child(-.337,.137),head,.067,'Sandstone',False)
            g.box(-.338,.136,(head*2.+rise+lintel)*.5,.159,.284,rise+lintel+.013,'Palau')
            if not i:
                g.box(-.343,.134,.361,.162,.266,.727,'Marès daurat')
            arch(g.child(d=.657),.331,.571,.186,.041,'Cornice',panes[(k+3*i)%7],
                 pointed=bool(i))
            if k==3:
                g.light('Galeria',(.0,.324,.941),1.913,.243,'ffab52')
        rail(f.child(.0,.043,1.347),.631,.241,6)
    for i in range(4):
        x = (i-1.5)*1.21
        mullion(p.child(x,.661,2.947),.414,.511,panes[(3+i)%7])
    p.box(.0,2.653,3.723,5.933,4.093,.116,'Sandstone')
    hip(p.child(.0,2.653,3.781),6.031,4.157,.529,'Fresh tile')
    for i in range(43):
        p.box(.113*(i-21),.579,3.616,.051,.16,.117,'Marès fosc')
    for s in (-1,1):
        royal_tower(p.child(s*2.941,.334),1.217,4.173 if s>0 else 3.974)
        royal_tower(p.child(s*2.897,4.413),1.161,4.391)
        for j in range(3):
            for k in range(2):
                face = p.child(s*2.916,1.474+j*.927,.693+k*1.546,turn=90.*s)
                mullion(face,.417,.687,panes[(j+4*k)%7])
        p.light('Palau',(2.991*s,-1.179,.394),8.627,.417,'ffc768',
                (2.937*s,.041,2.963))
    royal_tower(p.child(-3.417,1.943),1.487,5.461,True)
    senyera(p.child(2.973,.337,4.149))
    # The queen's wing and the walled courtyard behind the royal apartments.
    p.box(-3.617,5.792,1.337,1.717,6.111,2.677,'Palau')
    hip(p.child(-3.617,5.792,2.677,90.),6.237,1.831,.39,'Russet tile')
    for j in range(7):
        g = p.child(-4.487,3.29+j*.771,turn=-90.)
        for k in range(2):
            mullion(g.child(z=.443+k*1.271),.393,.654,panes[(k*2+j)%7])
    p.box(.049,7.446,.969,5.744,.294,1.984,'Palau')
    merlons(p.child(.079,7.446,1.947),5.941,.294,17)
    p.box(2.974,6.081,1.136,.307,3.171,2.299,'Palau')
    merlons(p.child(2.974,6.171,2.283,90.),3.131,.281,11)
    royal_tower(p.child(2.96,7.413),1.031,3.627)
    chapel = p.child(-.417,6.173,z=.0,name='Capella de Santa Anna')
    chapel.box(.0,.0,1.344,3.849,1.624,2.694,'Marès daurat')
    hip(chapel.child(z=2.694),4.017,1.714,.647,'Dark tile')
    for j in range(4):
        lancet(chapel.child((j-1.5)*.816,-.819,1.263),.39,1.091,panes[2])
    finial(chapel.child(-1.143,.0,3.317),.051,.349)


def shutters(f,w,b,h,rise,style,seed,floors=3):
    """Deep green persianas and casting balconies in the streets off the sea wall."""
    rng = Random(seed)
    green = rng.choice(('Emerald','Old copper','Blue grey','Walnut','Celadon','Green shutters'))
    if style=='flat':
        for s in (-1,1):
            f.box(.0,.487*s*b,h+.129,w,.093,.174,'Limestone')
            f.box(.487*s*w,.0,h+.13,.114,b,.174,'White lime')
    else:
        f.tube((-.27*w,.0,h+rise),(.27*w,.0,h+rise),.037,'Clay',n=5)
    f.box(.0,.0,h-.056,w+.171,b+.169,.047,'Pale courses')
    count = max(3,round(w*1.591))
    pitch = w/count
    tall = h
    for i in range(count):
        g = f.child((i+.5)*pitch-w*.5,-.5*b-.031)
        h = tall*3./floors
        for j in range(1,floors):
            p = g.child(z=(j+.214)*h/3.)
            for s in (-1,1):
                p.box(.299*pitch*s,-.014,h*.093,.16*pitch,.051,.191*h,green)
            p.box(.0,-.011,-.009,.741*pitch,.121,.046,'Limestone')
            if j==1 and rng.random()<.54:
                p.box(.0,-.061,-.034,.806*pitch,.187,.047,'Carved stone')
                rail(p.child(d=-.141),.726*pitch,.174,5)
        if not i:
            g.box(.0,.0,.121*h,.627*pitch,.061,.34*h,'Marès fosc')
            panel(g,.0,-.041,.127*h,.541*pitch,.29*h,'Walnut')
        elif rng.random()<.59:
            mat = rng.choice(('Terracotta','Cream paint','Sail'))
            g.face([(-.47*pitch,-.29,.241*h),(.47*pitch,-.29,.241*h),
                    (.47*pitch,.0,.287*h),(-.47*pitch,.0,.287*h)],mat)
            panel(g,.0,-.291,.241*h-.027,.941*pitch,.057,mat)


def llotja():
    """Merchant hall, with four octagonal towers and ten smaller buttresses."""
    hall = city.child(-19.987,-2.441,name='Sa Llotja')
    w,b,h = 5.761,3.851,3.041
    hall.box(.0,.0,h*.5,w,b,h,'Palau')
    hall.box(.0,.0,.16,w+.14,b+.14,.321,'Pedra')
    hall.box(.0,.0,h-.097,w+.143,b+.136,.127,'Marès daurat')
    hall.box(.0,.0,h+.023,w-.111,b-.109,.077,'Pale courses')
    for s in (-1,1):
        for t in (-1,1):
            p = hall.child(s*w*.5,t*b*.5)
            profile(p,[(.0,.391),(.289,.386),(.343,.344),(3.139,.344),(3.164,.391),
                       (3.231,.391),(3.291,.32),(3.611,.32),(3.647,.361)],'Marès',8,pi/8,True)
            for i in range(8):
                g = spoke(p,.296,i*pi/4.)
                g.box(.0,.0,3.761,.161,.141,.247,'Cornice')
                panel(g,.0,-.033,3.467,.056,.161,'Hollow')
        for width,depth,n,turn in ((w,b,4,0.),(b,w,3,90.)):
            g = hall.child(turn=turn+(180. if s<0 else .0)).child(d=-depth*.5)
            merlons(g.child(z=h-.041),width,.227,n*5)
            for k in range(n-1):
                x = width*((k+1)/n-.5)
                butt = g.child(x)
                butt.box(.0,.0,1.581,.224,.291,3.197,'Marès daurat')
                butt.box(.0,.0,3.179,.273,.334,.097,'Cornice')
                crocket(butt.child(z=3.204),.391,.179)
            for k in range(n):
                x = width*((k+.5)/n-.5)
                if k==1 and turn==90.:
                    arch(g.child(x),.801,1.131,.657,.113,'Moulding','Walnut',
                         pointed=True,deep=True)
                    figure(g.child(x,-.086,1.899),.549,'Marès daurat',1.,True)
                    for u in (-1,1):
                        g.box(x+.183*u,-.047,.537,.323,.06,1.061,'Cedar')
                else:
                    a = g.child(x,-.017,.671)
                    lancet(a,.766 if n==4 else .617,1.953,panes[(k+3+n)%7],
                           'Cornice',True)
                    a.box(.0,-.021,-.067,.971,.19,.113,'Marès daurat')
            if s>0:
                for x in (-1.391,1.391):
                    g.light('Llotja',(x,-1.017,.217),5.417,.311,'ffc076',(x,.0,2.046))


def episcopal():
    rng = Random(1574)
    f = city.child(14.413,-3.723,name='Palau Episcopal')
    w,b,h = 6.313,1.916,2.414
    f.box(.0,.0,h*.5,w,b,h,'Palau')
    f.box(.0,.0,.147,w+.137,b+.153,.311,'Pedra')
    f.box(.0,.0,h-.041,w+.173,b+.181,.093,'Cornice')
    hip(f.child(z=h),w+.177,b+.176,.473,'Russet tile')
    g = f.child(d=-1.011)
    arch(g,.749,.673,.389,.091,'Marès daurat','Walnut',n=12,deep=True)
    for s in (-1,1):
        for k in range(3):
            x = s*(.967+k*.836)
            g.box(x,.0,.846,.341,.146,.484,'Marès fosc')
            panel(g,x,-.076,.847,.266,.4,'Hollow')
            mullion(g.child(x,.0,1.497),.51,.734,pane(rng))
    f.box(.0,-1.087,1.321,1.623,.437,.103,'Pale courses')
    rail(f.child(.0,-1.296,1.377),1.571,.261,16)
    lancet(g.child(z=1.417),.517,.871,panes[2],'Cornice',True)
    wing = f.child(1.593,3.334)
    wing.box(.0,.0,1.183,2.041,4.891,2.411,'Marès')
    hip(wing.child(z=2.41,turn=90.),5.063,2.194,.533,'Fresh tile')
    for j in range(6):
        mullion(wing.child(-1.023,(j-2.5)*.767,.937,-90.),.453,.857,pane(rng))
    tower = f.child(-2.831,-.117)
    tower.box(.0,.0,1.673,1.131,1.016,3.343,'Marès daurat')
    hip(tower.child(z=3.339),1.316,1.206,.413,'Fresh tile')
    for j in range(4):
        g = spoke(tower,.539,.5*pi*j)
        arch(g.child(z=2.451),.621,.46,.241,.069,'Cornice','Hollow')
    f.light('Bisbat',(.0,-2.136,.219),6.449,.364,'ffbd74',(.0,-1.061,1.579))


def cloisters():
    rng = Random(1346)
    f = city.child(-2.161,3.121,name='Estudi General')
    for x,d,w,b,h in ((.031,.0,2.394,4.251,2.121),(.557,3.24,5.691,1.611,2.367),
                      (14.017,3.26,7.737,1.567,2.137),(14.891,1.019,2.934,2.011,1.867)):
        px,pd = world(-2.161+x,3.121+d)
        g = f.child(x,d,grade(px,pd)-high-.267)
        g.box(.0,.0,h*.5,w,b,h,'Marès')
        g.box(.0,.0,h-.057,w+.119,b+.124,.161,'Cornice')
        hip(g.child(z=h),w+.176,b+.174,.476,'Fresh tile')
        n = round(w/.771)
        for k in range(n):
            mullion(g.child((k+.5)*w/n-w*.5,-.501*b,h*.54),.38,.71,pane(rng))
    for j in range(6):
        x = 3.817+.687*j
        f.box(x,2.847,.786,.686,.884,1.611,'Palau')
        arch(f.child(x,2.383,.131),.537,.789,.347,.067,'Carved stone',pane(rng))


def landing(f,x0,sign=1):
    """Wide steps parallel to the sea wall. The lower landing opens onto the lake."""
    top,low = high,.347
    for j in range(43):
        z = top-(top-low)*j/42.
        x = x0+sign*max(.0,j-1)*.177
        if j<2:
            if j:
                continue
            w = 1.227
            x -= sign*.491
        else:
            w = .18
        f.box(x,-7.101,(z+low)*.5-.016,w,1.244,z-low+.077,'Pedra')
        f.box(x,-7.119,z+.013,w+.024,1.243,.039,'Pale courses')
        # Stagger the parapet stones beneath the projecting limestone nosings.
        # Neighbouring blocks overlap slightly to survive the phone mesh grid.
        setback = .022 if not j else .011*(j%2)
        f.box(x,-7.741+setback,.5*(z+low)+.092,w if j else w-.033,.179,z-low+.228,'Muralla')
        f.box(x,-7.753,z+.231,w,.223,.077,'Limestone')
        if j%21==0:
            f.box(x,-7.737,z+.154,.291,.321,.346,'Pedra')
            lamp(f.child(x,-7.733,z+.316),.761,False,True)


def bastion(f,x,w,ext,h):
    outline = [(x-.5*w,-6.431),(x-.473*w,-6.641),(x-.29*w,-6.611-ext),
               (x+.244*w,-6.611-ext),(x+.474*w,-6.667),(x+.5*w,-6.431)]
    for z0,z1,mat in ((.287,h-.157,'Pedra'),(h-.157,h-.037,'Limestone'),
                      (h-.037,h,'Pale courses')):
        n = len(outline)
        points = [(u,d,z) for z in (z0,z1) for u,d in outline]
        faces = [tuple(range(n,2*n)),tuple(reversed(range(n)))]
        for i in range(n):
            j = (i+1)%n
            faces.append((i,j,n+j,n+i))
        f.shape(points,faces,mat)
    for i,((xa,da),(xb,db)) in enumerate(zip(outline,outline[1:])):
        g = f.child((xa+xb)*.5,(da+db)*.5,h,turn=atan2(db-da,xb-xa)*180./pi)
        length = hypot(xb-xa,db-da)
        g.box(.0,.0,.099,length+.093,.157,.219,'Pedra')
        g.box(.0,.0,.217+.009*(i%2),length+.099,.19,.054,'Cornice')
    for u in (x-.261*w,x+.213*w):
        g = f.child(u,-6.607-ext,h+.211)
        lamp(g,.737)
        if h>1.791 and u<x:
            g.light('Muralla',(.237*w,-1.016,-h+.344),9.217,.516,'ffc475',(.237*w,.0,-.373))


def ramparts():
    f = city.child(z=-high,name='Dalt Murada')
    f.box(.0,-7.817,.319,98.617,2.735,.059,'Pavement')
    f.box(.0,-9.137,.321,98.617,.16,.097,'Limestone')
    f.box(.0,-9.121,.04,98.617,.064,.187,'Old stone')
    f.box(.0,-6.536,.541,98.617,.104,.471,'Marès fosc')
    f.box(.0,-6.547,.791,98.617,.161,.094,'Pedra')
    f.box(.0,-6.536,2.474,98.617,.087,.141,'Sandstone')
    for j in range(70):
        x = (j-34.5)*1.403
        f.box(x,-7.824,.353,.019,2.563,.011,'Pale courses')
    for x,h in ((-34.,2.57),(-21.673,high),(-13.496,2.013),(2.917,high),
                (11.187,high),(23.831,2.537),(32.13,2.327),(39.93,high)):
        bastion(f,x,4.39 if x!=2.917 else 4.991,1.117,h)
    for x,sign in ((-1.239,-1),(14.031,1)):
        landing(f,x,sign)
    # The stair by the Llotja makes a longer descent past the west gardens.
    f.box(-17.479,-6.867,(high+.339)*.5,1.103,.791,high-.334,'Muralla')
    f.box(-17.479,-6.849,high,1.177,.817,.039,'Pale courses')
    for i in range(26):
        z = high-.09131*i
        f.box(-17.479,-7.317-i*.097,.5*(z+.347),1.103,.104,z-.317,'Pedra')
        f.box(-17.479,-7.337-i*.097,z+.019,1.113,.117,.041,'Limestone')
    for i in range(59):
        x = (i-29)*1.331
        if any(a<x<b for a,b in ((-25.,-20.),(-19.,-16.),(-16.,-11.),(-9.184,5.53),(8.3,27.))):
            continue
        f.box(x,-6.554,1.81,.084,.136,.234,'Hollow')
        f.box(x,-6.554,1.671,.131,.137,.067,'Pale courses')
    for x in (-30.97,-26.417,-18.719,-14.631,-10.317,-6.671,-3.713,.079,3.337,
              7.971,12.713,16.41,19.637,22.69,26.361,30.171):
        g = f.child(x,-8.737,.357)
        lamp(g,.881,True,abs(x)<23.)
        if -9.417<x<13.:
            g.light('Murada',(.0,.346,.133),7.247,.451,'ffb467',(.0,2.072,1.916))
    for x in (-26.131,-18.913,-12.471,-5.791,-2.836,2.687,12.631,16.411,21.941,25.713):
        bench(f.child(x,-8.031,.36))


def fountain():
    """A bundle of parabolic jets tapering into a drift of fine droplets."""
    surface('Spray','e4f3ee',.217,.119,glow=.333)
    surface('Plume','9fcbd5',.17,.297,glow=.194)
    surface('Brisa','82c9c9',.214,.091)
    rng = Random(1984)
    f = city.child(3.296,-10.763,-high,name='Brollador')
    f.tube((.0,.0,-.097),(.0,.0,.073),.231,'Bronze',.16,n=12)
    f.tube((.0,.0,.073),(.049,.013,1.486),.079,'Spray',.061,n=8)
    f.tube((.049,.013,1.486),(.106,.041,2.469),.061,'Spray',.009,n=7)
    for j in range(27):
        a = j*2.39996
        r = rng.uniform(.381,.773)
        h = rng.uniform(1.051,2.111) if j%3 else rng.uniform(2.273,2.751)
        x,d = r*cos(a),r*sin(a)
        def point(t):
            offset = .161*t*t
            slope = t*(1.-t)
            return x*(.03+t**1.91)+offset,d*(.03+t**1.91),h*slope*4.+.061*(1.-t)
        for k in range(12):
            if k>6 and rng.random()<.494:
                continue
            t = k/12.
            size = (.029-.023*t)*rng.uniform(.793,1.074)
            f.tube(point(t),point(t+.084),size,'Plume' if j%3==1 else 'Spray',size*.91,n=4)
        for k in range(11):
            t = rng.uniform(.39,.989)
            dx = rng.uniform(-.211,.214)*(t+.33)
            u,v,z = point(t)
            u += dx
            v += rng.uniform(-.167,.167)
            z += rng.uniform(-.123,.121)
            f.lump(u,v,z,.014,.013,.034,'Spray',n=4,bands=2)
        f.lump(x+.139,d,.043,.133,.111,.066,'Spray',rng,n=6,bands=2)
    for j in range(4):
        r = .656+.24*j
        for i in range(42):
            t = i*2.*pi/42.
            q = (i+1)*2.*pi/42.
            if rng.random()<.171*j:
                continue
            rad = r+rng.uniform(-.037,.049)
            width = rng.uniform(.019,.076)
            f.face([radial(rad,t,.031),radial(rad+width,t,.031),
                    radial(rad+width,q,.031),radial(rad,q,.031)],'Spray' if j<2 else 'Brisa')
    for x in (-.341,.379):
        f.light('Brollador',(x,-.21,.173),1.267,.261,'b6ebff',(.0,.0,1.967))


def palm(f,h,rng,near=True):
    """Arching fan of pinnate fronds, opening progressively around the crown."""
    tilt = rng.uniform(-.127,.112)
    r = h*.034
    f.tube((.0,.0,-.029),(tilt,.034,h),r,'Bark',r*.647,n=7)
    if near:
        for j in range(9):
            z = h*(j+1)*.103
            f.tube((tilt*z/h,.034*z/h,z),(tilt*z/h,.034*z/h,z+.041),
                   r*(1.107-.036*j),'Bark',r*(.916-.037*j),n=6)
    crown = f.child(tilt,.034,h,name='Crown clusters • palms')
    crown.lump(.0,.0,.0,.106,.103,.156,'Bark',rng)
    for i in range(17 if near else 12):
        a = i*2.39996
        length = h*rng.uniform(.351,.509)
        side = 1 if i%2 else -1
        y = i/(16. if near else 11.)
        mat = 'Mulberry leaf %d'%(int(y*2.9)+rng.randint(1,4))
        reach = length*(1.-.408*y)
        def point(t):
            radius = reach*t
            theta = a+t*.163*side
            z = length*((.846+y*.481)*t-(1.443-y*.881)*t*t)
            return radius*cos(theta),radius*sin(theta),z
        prev = point(.0)
        if near:
            strip = [(prev,prev)]
            for j in range(1,10):
                p = point(j/9.)
                x,d,z = p
                u = .079*length*sin(pi*j/9.)
                strip.append(((x-u*sin(a),d+u*cos(a),z-.031),(x+u*sin(a),d-u*cos(a),z-.031)))
                v,w = strip[-2],strip[-1]
                if j==1:
                    crown.face([v[0],w[1],w[0]],mat)
                elif j==9:
                    crown.face([v[0],v[1],w[0]],mat)
                else:
                    crown.face([v[0],v[1],w[1],w[0]],mat)
                if j%3==0:
                    crown.tube(prev,p,.014,mat,.009,4)
                    prev = p
                for s in (-1,1):
                    b = length*(.279-.017*j)*rng.uniform(.874,1.161)
                    leaf(crown,p,b,.056,a+s*(1.336-j*.066),-.047-.053*cos(j*.233),mat)
        else:
            strips = []
            for j in range(5):
                x,d,z = point(.25*j)
                w = length*(.016+.163*sin(.25*pi*j))
                strips.append([(x+s*w*sin(a),d-s*w*cos(a),z-abs(s)*.054)
                               for s in (-1,0,1)])
                if j:
                    for k in (0,1):
                        crown.face([strips[-2][k],strips[-1][k],
                                    strips[-1][k+1],strips[-2][k+1]],mat)


def olivera(f,h,rng,lush=True):
    """Cropped clusters of olive leaves, open below the canopy."""
    main = rng.uniform(-.066,.079),rng.uniform(-.11,.121),.511*h
    f.tube((.0,.0,-.047),main,.057*h,'Bark',.034*h,n=7)
    branches = f.child(name='Crown clusters • Oliveres')
    extent = rng.uniform(.327,.44)*h if lush else rng.uniform(.169,.231)*h
    for j in range(13 if lush else 8):
        a = j*2.39996
        r = extent*(.231+.691*rng.random())
        u,d = cos(a)*r,sin(a)*r
        z = h*(.939-.269*r/extent+rng.uniform(-.079,.096))
        q = extent*rng.uniform(.341,.621)
        k = min(5,max(1,int(z*11./h)-6+rng.randint(-1,2)))
        if j%2==0:
            p = (.71*u,.67*d,.891*z)
            f.tube(main,p,.029*h,'Bark',.021*h,n=5)
            f.tube(p,(u,d,z),.022*h,'Bark',.013*h,n=4)
        tone = 'Citrus leaf %d'%k
        branches.lump(u,d,z,q,q*.797,q*rng.uniform(.739,1.117),tone,rng,n=6)
        for i in range(13 if lush else 2):
            phi = rng.uniform(-1.09,1.391)
            t = 2.399*i
            p = u+cos(t)*q*cos(phi),d+sin(t)*q*cos(phi),z+sin(phi)*q*.816
            mat = 'Citrus leaf %d'%min(6,k+rng.choice((0,0,1)))
            leaf(branches,p,.096,.042,t,.139*sin(phi),mat)
            if i%4==1:
                branches.lump(*p,.113,.119,.119,mat,n=5,bands=2)


def cypress(f,h,rng):
    f.tube((.0,.0,-.026),(.0,.0,h*.761),h*.037,'Trunk',.063,n=7)
    q = f.child(name='Crown clusters • Xiprers')
    for i in range(6):
        z = h*(.314+.117*i)
        w = h*(.099+.031*sin(i*.793)-i*.008)
        q.lump(rng.uniform(-.044,.039),.0,z,w,w,h*.157,'Citrus leaf %d'%(1+i//2),rng,n=7)
    for j in range(39):
        t = rng.uniform(.321,.951)
        w = h*(.096+.041*sin(t*5.731))
        q.lump(*radial(w,j*2.399,h*t),w*.43,w*.47,w*.827,
               'Citrus leaf %d'%rng.randint(0,4),rng,n=5,bands=2)


def mirada():
    rng = Random(1895)
    tiles = city.child(name='Marble tiles • Mirador')
    paver(tiles,.0,-5.441,.011,73.491,1.267,'Limestone')
    for i in range(68):
        x = (i-33.5)*1.071
        paver(tiles,x,-5.449,.017,1.041,1.166,'Pale courses')
        paver(tiles,x,-5.449,.019,.914,1.086,'Cobble')
    paver(tiles,-2.29,.0,.013,3.713,8.216,'Pale courses')
    for j in range(15):
        paver(tiles,-2.29,(j-7)*.54,.016,3.679,.531,'Cobble')
    f = city.child(z=.021,name='Jardins del Mirador')
    for x,d,h in ((-17.33,-4.976,2.44),(-15.14,-4.613,3.127),(-12.681,-4.983,2.116),
                  (-11.311,-4.526,2.344),(-5.086,-4.351,2.471),(-1.511,-4.21,2.49),
                  (6.786,-4.661,1.894),(9.367,-4.471,2.331),(10.136,-4.863,2.041),
                  (17.91,-4.993,3.037),(18.073,-3.217,2.216)):
        palm(f.child(x,d),h,rng)
    for x,d,h in ((-15.461,-1.873,2.229),(-13.714,-3.671,1.673),(-13.861,-1.216,2.714),
                  (-12.671,-3.744,1.167),(-3.594,1.363,1.931),(-3.624,-2.16,1.297),
                  (-3.974,-3.887,.937),(-1.791,-3.413,1.423),(.103,-4.331,1.261),
                  (7.136,-4.191,1.414),(10.861,-3.273,2.011),(17.931,-3.749,1.571),
                  (14.157,-2.029,1.317),(-7.611,6.887,2.137)):
        olivera(f.child(x,d),h,rng)
    for x,d,h in ((-16.366,-2.793,2.846),(-15.521,.751,2.931),(-13.421,-2.43,3.591),
                  (-13.364,4.423,2.756),(-12.799,6.013,3.214),(11.127,3.681,2.446),
                  (10.773,4.943,3.269),(13.747,2.391,2.474),(14.486,2.531,2.617)):
        cypress(f.child(x,d),h,rng)
    for x in (-18.291,-14.141,-10.434,-7.676,-4.121,.133,3.17,5.431,8.191,11.313,
              13.871,16.513,20.813,24.914):
        lamp(f.child(x,-5.806),.804,True,abs(x)<16.)
    for j in range(41):
        x = rng.uniform(-14.411,13.041)
        y = rng.uniform(-5.667,-5.17)
        visitor(f.child(x,y,turn=rng.uniform(-183.,177.)),rng,.209)
    for i in range(17):
        d = -3.031+.366*i
        g = f.child(-2.387+rng.uniform(-.319,.517),d,turn=rng.uniform(-81.,191.))
        visitor(g,rng,.211)
        if i%3:
            visitor(g.child(.179,-.079),rng,.221)
    for x in (-10.33,-6.137,-2.443,.981,6.779,11.679,17.443):
        bench(f.child(x,-5.951))


def boulevard(x):
    return -16.741-10.97/(1.+exp(-(x+21.061)*.267))+.066*(x-6.671)


def bank(x):
    """Round the two ends of the saltwater mirror into two planted squares."""
    a = (x+11.413)/5.041 if x<-11.413 else max(.0,(x-7.761)/6.817)
    t = sqrt(max(.0,1.-a*a))
    mid = -14.921+.121*sin(.231*x)
    upper = (1.-t)*mid-9.173*t
    lower = mid-(mid+20.419-.374*cos(.116*x))*t
    return upper,lower


def parc():
    """The upper promenade, curved lake edge and low quay all meet at the same grade."""
    surface('Vorera','d2b79b',.744,texture=('ac8b68',(11.,17.,24.),.039))
    surface('Marítim','848285',.646,texture=('52525a',(11.,15.,7.),.026))
    surface('Bicicletes','c88664',.679,texture=('914430',(14.,16.,11.),.039))
    surface('Gespa','839835',.711,texture=('46612d',(13.,11.,16.),.021))
    surface('Escullera','827268',.791,texture=('554945',(5.,7.,13.),.081))
    road = city.child(z=-high,name='Parc de la Mar')
    # Include the tangent points as explicit vertices in the perimeter.
    stations = sorted(set([.25*i for i in range(-197,198)]+[-16.454,-11.413,7.761,14.578]))
    for i,(a,b) in enumerate(zip(stations,stations[1:])):
        ya,yb = boulevard(a),boulevard(b)
        ua,va = bank(a)
        ub,vb = bank(b)
        def strip(u,v,y,d,z,mat):
            road.face([(a,u,z),(b,v,z),(b,d,z),(a,y,z)],mat)
        def fascia(u,v,bottom,top,mat):
            road.face([(a,u,bottom),(b,v,bottom),(b,v,top),(a,u,top)],mat)
        strip(ua,ub,-9.106,-9.106,.341,'Vorera')
        strip(ya+1.27,yb+1.27,va,vb,.341,'Vorera')
        # The curb has a vertical face on each side. The asphalt continues
        # under both edges, including where the promenade turns away.
        strip(ya-1.528,yb-1.528,ya+1.44,yb+1.44,.302,'Marítim')
        if -16.454<=a<14.578:
            strip(ua,ub,ua+.119,ub+.119,.354,'Limestone')
            strip(va-.131,vb-.131,va,vb,.354,'Limestone')
            for u,v in ((ua,ub),(va,vb)):
                fascia(u,v,-.139,.191,'Pedra')
                fascia(u,v,.191,.354,'Pale courses')
        for low,high0,z,tone in ((-3.149,-2.971,.349,'Limestone'),
                                 (-2.971,-1.376,.341,'Pale courses'),
                                 (-1.376,-1.263,.351,'Pale courses'),
                                 (-1.263,1.256,.324,'Marítim'),
                                 (1.256,1.341,.351,'Limestone'),
                                 (1.397,1.993,.353,'Bicicletes'),
                                 (2.019,2.081,.357,'Limestone')):
            strip(ya+low,yb+low,ya+high0,yb+high0,z,tone)
        fascia(ya-3.149,yb-3.149,-.164,.131,'Escullera')
        fascia(ya-3.149,yb-3.149,.131,.349,'Pedra')
        fascia(ya-1.263,yb-1.263,.32,.351,'Limestone')
        fascia(ya-1.376,yb-1.376,.32,.351,'Limestone')
        fascia(ya-2.971,yb-2.971,.32,.349,'Limestone')
        fascia(ya+1.256,yb+1.256,.319,.351,'Limestone')
        if i%4<2:
            strip(ya-.017,yb-.017,ya+.017,yb+.017,.331,'White paint')
        if i%5:
            strip(ya+1.677,yb+1.677,ya+1.697,yb+1.697,.361,'White paint')
        for s in (-1,1):
            strip(ya+s*1.14,yb+s*1.14,ya+s*1.14+.043,yb+s*1.14+.043,.33,'Pale courses')
        if -16.031<a<12.113:
            strip(ya+2.416,yb+2.416,va-1.137,vb-1.137,.359,'Limestone')
            strip(ya+2.537,yb+2.537,va-1.266,vb-1.266,.366,'Gespa')
        if a<-20.491 or a>16.173:
            strip(-13.937,-13.937,-10.371,-10.371,.353,'Pale courses')
            strip(-13.761,-13.761,-10.519,-10.519,.359,'Gespa')


def tanca(f,w,h,rng,bloom=None):
    """Low flowering hedges with a broken upper edge."""
    f.box(.0,.0,.31*h,w,.311,.663*h,'Moss')
    n = max(4,round(2.916*w))
    for j in range(n):
        x = w*((j+.5)/n-.5)
        d = rng.uniform(-.036,.071)
        z = h*rng.uniform(.541,.843)
        mat = rng.choice(('Citrus leaf 2','Citrus leaf 3','Mulberry leaf 3','Citrus leaf 4'))
        f.lump(x,d,z,.216,.189,.481*h,mat,rng,n=6,bands=2)
        if bloom:
            for i in range(3):
                a = 2.399*i+j
                tone = 'Bougainvillea light' if rng.random()<.216 else bloom
                f.lump(x+.071*cos(a),d+.087*sin(a),z+.34*h,.103,.084,.089,tone,rng,n=5,bands=2)


def planter(f,x,d,w,rng,tone=None):
    g = f.child(x,d)
    g.box(.0,.0,.114,w,.613,.214,'Pedra')
    g.box(.0,.0,.226,w+.047,.673,.071,'Limestone')
    tanca(g.child(z=.26),w-.167,.31,rng,tone)


def avenue(x,width,name):
    d = boulevard(x)
    slope = (boulevard(x+.17)-boulevard(x-.17))/.34
    return city.child(x,d+width,.349-high,turn=atan2(slope,1.)*180./pi,name=name)


def garden():
    rng = Random(1757)
    f = city.child(z=.347-high,name='Jardins del Parc de la Mar')
    for j in range(16):
        x = -15.971+j*1.721
        g = f.child(x,bank(x)[1]-.717)
        if j%2:
            lamp(g,.874,True,j<11)
        else:
            bench(g.child(turn=180.))
        if j%4==1:
            visitor(g.child(.289,.127),rng,.217)
    for x in (-16.451,-6.23,6.17,15.334):
        visitor(f.child(x,-8.417),rng,.21)
    for j in range(19):
        x = -10.967+1.19*j
        visitor(f.child(x,-8.397,turn=rng.uniform(-160.,187.)),rng,.213)
    for x,w in ((-27.916,2.541),(-23.681,2.913),(-20.866,1.871),(-16.033,2.163),
                (-12.731,1.921),(-10.513,1.434),(-2.614,1.483),(.867,1.379),
                (6.426,1.897),(11.771,.871),(16.419,2.659),(21.619,3.111)):
        planter(f,x,-8.17,w,rng,rng.choice((None,'Berries','Bougainvillea','Sail')))
    for i in range(11):
        x = -14.721+i*2.469
        d = bank(x)[1]-1.831
        tanca(f.child(x,d),1.686,.343,rng,('Bougainvillea','Berries','Canary')[i%3])
        if i%3==1:
            olivera(f.child(x+.671,d-.887),rng.uniform(1.436,1.947),rng)
    for east in (-1,1):
        for i in range(6):
            x = (17.613+2.426*i)*east
            if east<0:
                x -= 3.67
            g = f.child(x,-12.261)
            if i%2:
                palm(g,rng.uniform(2.97,3.819),rng,abs(x)<25.)
            else:
                olivera(g,rng.uniform(1.671,2.691),rng)
            tanca(g.child(d=-1.124),1.613,.461,rng,'Bougainvillea' if i%2 else 'Lilac')
        for j in range(6):
            x = (15.717+j*2.831)*east
            if east<0:
                x -= 2.991
            g = f.child(x,-9.597)
            lamp(g,.899,False,j<3)
    for i in range(25):
        x = -40.197+2.577*i
        g = avenue(x,2.991,'Passeig Marítim')
        h = rng.uniform(2.394,3.741)
        if -18.<x<-8.:
            h = min(h,2.731)
        palm(g,h,rng,-29.<x<1.)
        if i%2==0:
            lamp(avenue(x+1.144,2.384,'Passeig Marítim'),1.167,True,-27.<x<2.)
        g = avenue(x,-1.693,'Passeig Marítim')
        if i%3==1:
            olivera(g,rng.uniform(1.363,2.176),rng,False)
        elif i%3==0:
            planter(g,.0,-.41,1.579,rng,'Berries' if i%2 else 'Sail')
        if i%2:
            lamp(avenue(x-.784,-2.931,'Passeig Marítim'),.967,True,-28.<x<1.)
    for j in range(49):
        g = avenue(rng.uniform(-32.417,4.561),rng.uniform(-2.871,-2.461),'Passeig Marítim')
        visitor(g.child(turn=rng.uniform(-146.,207.)),rng,.214)


def hull(f,length,beam,paint,stripe,sheer=1.,transom=False):
    """Swept hull. The short straight transom belongs to the ships."""
    sections = [(-.491,.766 if transom else .271,.966),(-.412,.91 if transom else .619,.871),
                (-.231,.989,.811),(-.043,1.,.771),(.164,.921,.814),(.348,.691,.961),
                (.459,.253,1.129),(.512,.013,1.343)]
    last = None
    for u,b,h in sections:
        r = beam*.5*b
        top = h*sheer*length*.143
        rails = [(u-.028*abs(u),.0,-.111*length),(u*.974,.691,-.039*length),
                 (u*.981,.867,.013*length),(u*.998,.966,.429*top),(u,1.,.571*top),
                 (u,1.034,.931*top),(u,1.061,top),(u,.926,top),(u,.867,.793*top)]
        points = [[(x*length,s*r*w,z) for x,w,z in rails] for s in (-1,1)]
        if last is not None:
            for k,side in enumerate(points):
                for j,tone in enumerate(('Hull red','Waterline',paint,stripe,paint,
                                         'Varnish','Varnish','Varnish')):
                    face = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(face[::-1] if k else face,tone)
            f.face([last[0][-1],points[0][-1],points[1][-1],last[1][-1]],'Deck')
        if u in (-.491,.512):
            end = points[0]+list(reversed(points[1][1:]))
            f.face(end if u==-.491 else end[::-1],paint)
        last = points


def sloop(f,l,accent,rng):
    hull(f,l,.316*l,'White paint',accent,.857,True)
    f.box(.03*l,.0,.116*l,.579*l,.226*l,.077*l,'White paint')
    f.box(.071*l,.0,.17*l,.291*l,.184*l,.054*l,'Smoke glass')
    f.box(.069*l,.0,.211*l,.324*l,.204*l,.029*l,'White paint')
    head = rng.choice((1.273,1.491,1.673,1.814))*l
    f.tube((.121*l,.0,.176*l),(.123*l,.0,head),.026,'Sail',.017,n=6)
    f.tube((.123*l,.0,.326*l),(-.326*l,.0,.339*l),.031,accent,.017,n=6)
    f.line([(-.434*l,.0,.131*l),(.123*l,.0,head-.041*l),(.499*l,.0,.166*l)],
           .005,'Cord',n=4)
    # The furled jib.
    f.tube((.487*l,.0,.193*l),(.139*l,.0,head-.119*l),.021,'Sail',.009,n=5)
    for s in (-1,1):
        f.tube((.123*l,.0,.8*head),(.046*l,s*.137*l,.093*l),.005,'Cord',n=4)
        for k in range(4):
            a = (k-1.5)*.099*l
            f.tube((a,.079*l*s,.129*l),(a,.133*l*s,.129*l),.014,'Marine blue',n=6)
        f.tube((.137*l,.0,.649*head),(.137*l,s*.139*l,.643*head),.013,'Sail',n=5)
    f.box(-.301*l,.0,.146*l,.213*l,.221*l,.034*l,accent)
    if rng.random()<.41:
        visitor(f.child(-.274*l,.0,.166*l,71.),rng,.177,True)
    f.lump(.123*l,.0,head,.019,.019,.026,'Lamp glass',n=5,bands=2)


def pontoons(f,x,d,b,boat_length,rng):
    """Timber floating fingers with piles, fairleads and individually moored hulls."""
    f.box(x,d-.5*b,.053,.414,b,.131,'Basalt')
    f.box(x,d-.5*b,.153,.458,b,.11,'Deck')
    for s in (-1,1):
        f.box(x+s*.214,d-.5*b,.166,.044,b,.113,'Varnish')
    for i in range(3):
        z = .347-.041*i
        f.box(x,d-.081-.164*i,z,.417,.17,.059,'Oak slats')
    for j in range(round(b*5.3)):
        f.box(x,d-.181*j,.207,.416,.017,.017,'Walnut')
    for i in range(5):
        y = d-.157-(b-.329)*i/4.
        f.tube((x,y,-.17),(x,y,.531),.087,'Tar',.067,n=7)
        f.tube((x,y,.501),(x,y,.563),.076,'Sail',.079,n=7)
    cap = f.child(x,d-b+.21,.531)
    cap.tube((.0,.0,.0),(.0,.0,.291),.023,'Cast iron',n=6)
    cap.tube((.0,.0,.279),(.0,.0,.391),.043,'Signal red' if x<-29. else 'Signal green',n=6)
    cap.tube((.0,.0,.391),(.0,.0,.426),.054,'Black paint',n=5)
    for s in (-1,1):
        count = int((b-1.37)/1.849)
        for j in range(count):
            if j%6==3 and s<0:
                continue
            y = d-1.417-j*1.849
            l = rng.uniform(.819,1.061)*boat_length
            # Leave room on the landward end where the road follows the cove.
            tip = x+s*(l+.641)
            if y+1.077>boulevard(tip)-3.141:
                continue
            g = f.child(x+s*(.546+.511*l),y,turn=(180. if s>0 else .0))
            accent = rng.choice(('Marine blue','Indigo','Berries','Teal','Emerald','Lapis'))
            if j%4==1:
                launch(g,l,accent)
            else:
                sloop(g,l,accent,rng)
            for t in (-1,1):
                g.tube((.449*l,t*.044*l,.114*l),(.519*l+.397,t*.397,.213),.009,'Cord',n=4)
                for k in range(3):
                    g.lump(((k-1)*.127-.034)*l,t*.163*l,.069*l,.041,.044,.077,'Sail',n=6)
    for j in range(4):
        y = d-rng.uniform(1.011,b-.664)
        visitor(f.child(x+.117,y,.223,90.),rng,.203)


def launch(f,length,accent):
    hull(f,length,.316*length,'Ship white',accent,.691,True)
    deck = .071*length
    f.box(.0,.0,deck,.5*length,.24*length,.036*length,'Ship white')
    f.box(-.061*length,.0,.129*length,.319*length,.187*length,.111*length,'White paint')
    f.box(-.014*length,.0,.176*length,.319*length,.191*length,.056*length,'Smoke glass')
    f.box(-.043*length,.0,.214*length,.383*length,.209*length,.026*length,'Ship white')
    f.box(-.334*length,.0,.113*length,.216*length,.148*length,.026*length,'Deck')
    for s in (-1,1):
        f.tube((-.411*length,.11*length*s,.139*length),(.017*length,.119*length*s,.139*length),
               .013,'Tin',n=5)
        for j in range(3):
            x = (.137*j-.341)*length
            f.tube((x,.11*length*s,.133*length),(x,.109*length*s,.087*length),.009,'Tin',n=4)
    f.tube((-.11*length,.0,.211*length),(-.171*length,.0,.314*length),.021,'Tin',n=5)
    f.lump(-.176*length,.0,.31*length,.057,.057,.039,'Lamp glass',n=7)


def llaut(f,l,accent,rigged,band=0):
    """Double-ended wooden llaüt. Both the bow and the stern sweep upwards."""
    last = None
    for i in range(15):
        t = 2.*i/14.-1.
        r = (.021+.979*(1.-t*t)**.711)*l*.164
        z = (.076+.046*t*t+.014*t)*l
        p = (.497*l*t,.0,.0)
        section = [(r*width,h) for width,h in ((.0,-.093*l),(.71,-.027*l),(.91,.009),
                                                (.997,.627*z),(1.,.844*z),(.981,z),(.831,z),
                                                (.776,.811*z))]
        ring = [[(p[0],s*w,h) for w,h in section] for s in (-1,1)]
        if last is not None:
            for side in range(2):
                for k,mat in enumerate(('Hull red','Waterline','Ship white',accent,'Ship white',
                                        'Varnish','Deck')):
                    quad = [last[side][k],ring[side][k],ring[side][k+1],last[side][k+1]]
                    f.face(quad[::-1] if side else quad,mat)
            f.face([last[0][-1],ring[0][-1],ring[1][-1],last[1][-1]],'Oak slats')
        if i in (0,14):
            panel0 = ring[0]+list(reversed(ring[1][1:]))
            f.face(panel0 if i==0 else panel0[::-1],'Ship white')
        last = ring
    for s in (-1,1):
        f.tube((s*l*.486,.0,-.037*l),(s*l*.497,.0,.154*l),.024,'Walnut',n=5)
        f.lump(.494*l,s*.019*l,.121*l,.026,.029,.031,'Cast brass',n=7)
        f.tube((.431*l,.039*l*s,.114*l),(.144*l,.143*l*s,.101*l),.011,'Tin',n=4)
    f.box(-.061*l,.0,.073*l,.47*l,.201*l,.073*l,'White paint')
    f.box(-.051*l,.0,.114*l,.317*l,.17*l,.019*l,'Deck')
    f.box(-.341*l,.0,.091*l,.133*l,.167*l,.029*l,accent)
    if not rigged:
        for s in (-1,1):
            f.tube((-.263*l,.111*l*s,.067*l),(-.263*l,.117*l*s,.204*l),.011,'Tin',n=5)
        f.box(-.264*l,.0,.211*l,.18*l,.243*l,.016*l,'Sail')
        return
    f.tube((.121*l,.0,.067*l),(.209*l,.0,.696*l),.024,'Mast',.017,n=7)
    f.tube((.596*l,.0,.211*l),(-.427*l,.0,1.363*l),.021,'Mast',.013,n=7)
    f.tube((.483*l,.0,.139*l),(.773*l,.0,.207*l),.016,'Walnut',.013,n=6)
    f.line([(-.47*l,.0,.107*l),(.207*l,.0,.671*l),(.751*l,.0,.201*l)],.008,'Cord',n=5)
    for s in (-1,1):
        f.tube((.197*l,.0,.644*l),(.034*l,s*.154*l,.091*l),.007,'Cord',n=4)
    def cloth(i,j):
        u,v = i/8.,j/11.
        x = (1.-v)*(.527-.984*u)-.391*v
        d = -.177*(1.-v)*sin(u*pi)*(1.+.123*v)-.018
        z = (.289+.019*u)*(1.-v)+1.313*v-.033*sin(u*pi)*(1.-v)
        return x*l,d*l,z*l
    for j in range(11):
        for i in range(8):
            quad = [cloth(i,j),cloth(i+1,j),cloth(i+1,j+1)]
            if j<10:
                quad.append(cloth(i,j+1))
            shade = accent if (j==0 and i<2) or (band==1 and j==2) or (band==2 and j in (4,5)) else 'Sail'
            f.face(quad,shade)
    for u in (0,8):
        f.tube(cloth(u,0),((.47 if u==0 else -.43)*l,.0,.121*l),.009,'Cord',n=4)
    for j in range(4):
        f.tube(cloth(j*2,0),cloth(j*2,11),.007,'Pale courses',n=4)
    visitor(f.child(-.277*l,.041,.097*l,71.),Random(1784),.197,True)
    # A triangular pennant lashes to the end of the long lateen yard.
    f.lump(-.427*l,0.,1.365*l,.022,.022,.032,'Lamp glass',n=6,bands=2)
    for j in range(5):
        def flag(u,t):
            return ((-.427-.215*u)*l,-.037*l*sin(5*u),l*(1.33-.05*u-.098*t*(1-u)))
        a,b = j/5,(j+1)/5
        q = [flag(a,0.),flag(b,0.)]+([flag(b,1.)] if j<4 else [])+[flag(a,1.)]
        f.face(q,'Canary' if j==1 else 'Scarlet')
    for sign,light in ((-1,'Signal green'),(1,'Signal red')):
        f.lump(.203*l,.132*l*sign,.118*l,.025,.021,.023,light,n=5,bands=2)
        for i in range(3):
            x = -.393-.26*i
            f.line([((x-.395*t)*l,sign*(.139+.083*i+.147*t)*l,.004+.01*sin(6*t+i))
                    for t in [j/7 for j in range(8)]],.013,'Spray',n=3)
    f.light('Llaüt • llum',(.014*l,-.251*l,.177*l),.41*l*l,.06*l,'ffc282',(.0,-.06*l,.561*l))


def moll_vell():
    surface('Marine blue','105188',.394)
    surface('Deck','b57a49',.519,texture=('60381f',(11.,33.,9.),.023))
    surface('Oak slats','c79969',.519,texture=('835731',(13.,36.,8.),.014))
    surface('Varnish','8d4128',.329,texture=('4a2b15',(8.,11.,24.),.011))
    surface('Cord','594b41',.441)
    surface('Hull red','942a13',.443)
    surface('Waterline','56251d',.427)
    surface('Ship white','fff9f1',.347,.139,('fdf7ee',(7.,17.,27.),.007),glow=.091)
    surface('Signal red','ff3925',.266,glow=3.11)
    surface('Signal green','41df95',.239,glow=3.71)
    surface('Tar','25252c',.444,.357)
    rng = Random(1873)
    f = city.child(z=-high,name='Moll Vell')
    for x,width,l in ((-42.571,12.44,2.331),(-33.717,15.813,2.691),(-24.611,10.931,2.446)):
        pontoons(f,x,boulevard(x)-3.061,width,l,rng)
    llaut(f.child(-23.217,-40.617,turn=-21.),2.123,'Marine blue',True,1)
    llaut(f.child(-29.25,-45.119,turn=-12.),2.457,'Hull red',True)
    llaut(f.child(-35.173,-40.483,turn=-32.),1.729,'Emerald',True,2)
    llaut(f.child(-37.771,-44.117,turn=-69.),1.607,'Emerald',False)
    launch(f.child(-20.617,-48.117,turn=-14.),2.714,'Emerald')
    launch(f.child(-14.347,-34.717,turn=34.),2.337,'Wine')
    llaut(f.child(-13.371,-41.491,turn=-219.),1.871,'Maroon',True)


def bicycle(f,rng):
    for u in (-.099,.099):
        f.tube((u,-.009,.061),(u,.009,.061),.061,'Cast iron',n=8)
        f.tube((u,-.011,.061),(u,.011,.061),.044,'Tin',n=8)
        f.tube((u,.0,.061),(.0,.0,.126),.009,'Scarlet',n=4)
    f.line([(.107,.0,.059),(.076,.0,.181),(.042,.0,.183)],.009,'Cast iron',n=4)
    f.tube((-.061,.0,.147),(-.017,.0,.222),.031,rng.choice(('Teal','Canary','Pale blue')),n=6)
    f.tube((-.011,.0,.21),(.073,.0,.176),.012,'Skin',n=4)
    f.tube((-.051,.0,.153),(.027,.0,.064),.019,'Lapis',n=4)
    f.lump(.0,.0,.249,.023,.027,.031,'Skin',n=6)
    f.lump(.0,.0,.267,.033,.034,.021,'White paint',n=6)


def hatchback(f,paint,taxi=False):
    for s in (-1,1):
        for t in (-1,1):
            x,d = s*.164,t*.112
            f.tube((x,d-.014,.054),(x,d+.014,.054),.054,'Tar',n=8)
            f.tube((x,d+.014*t,.054),(x,d+.017*t,.054),.033,'Tin',n=6)
        f.box(.267*s,.0,.067,.031,.231,.026,'Cast iron')
        f.box(-.273,.084*s,.104,.024,.063,.029,'Signal red')
        f.box(.267,.083*s,.108,.029,.064,.026,'Lamp glass')
    f.box(.0,.0,.101,.537,.216,.099,paint)
    f.prism([(-.243,.141),(.174,.141),(.087,.223),(-.191,.223)],-.106,.212,'Smoke glass')
    f.box(-.056,.0,.224,.31,.207,.023,paint)
    if taxi:
        f.box(-.014,.0,.251,.061,.117,.036,'Amber')
    for s in (-1,1):
        f.box(-.093,.107*s,.181,.019,.016,.083,paint)
        f.box(.076,.139*s,.156,.027,.046,.029,paint)
    if paint in ('Scarlet','White paint'):
        f.light('Llums',(.306,.0,.123),.714,.179,'ffdfa7',(.731,.0,.011))


def passeig():
    rng = Random(1692)
    for x,side,paint in ((-37.771,-1,'Butter'),(-32.917,1,'White paint'),(-29.476,1,'Blue grey'),
                         (-24.617,-1,'Scarlet'),(-21.213,1,'Sail'),(-16.117,-1,'Teal'),
                         (-11.881,1,'White paint'),(-7.363,-1,'Cream paint'),(-5.414,1,'Scarlet'),
                         (-1.097,-1,'Old copper'),(3.197,-1,'White paint'),(6.419,1,'Canary')):
        g = avenue(x,.61*side,'Avinguda de Gabriel Roca')
        hatchback(g.child(z=-.024,turn=180. if side>0 else .0),paint,paint=='White paint')
    for i,x in enumerate((-29.641,-26.971,-18.917,-18.481,-14.61,-10.137,-8.984,.341,1.561)):
        g = avenue(x,1.819 if i%2 else 1.573,'Ciclistes')
        bicycle(g.child(z=.006,turn=180. if i%2 else .0),rng)
    for x in (-30.147,-14.109,1.717):
        g = avenue(x,.0,'Passeig Marítim')
        for i in range(8):
            paver(g,.0,(i-3.5)*.283,-.011,.693,.144,'Pale courses')
        for s in (-1,1):
            g.box(.0,s*1.157,-.011,1.116,.079,.017,'Limestone')


def umbracle(f,rng):
    """A quiet pergola at the end of the water beside the old exchange."""
    for i in range(5):
        x = (i-2)*1.246
        for s in (-1,1):
            f.box(x,s*.671,.411,.088,.091,.839,'Sandstone')
            f.box(x,s*.671,.141,.137,.149,.277,'Pedra')
            f.box(x,s*.671,.79,.163,.143,.137,'Cornice')
        f.box(x,.0,.844,.101,1.697,.093,'Cedar')
    for s in (-1,1):
        f.box(.0,s*.671,.871,5.309,.111,.111,'Walnut')
        for x in (-2.163,-.831,.856,1.917):
            if s>0 or x>.0:
                tanca(f.child(x,.761*s,.877),.741,.161,rng,'Bougainvillea')
    for j in range(31):
        f.box((j-15)*.171,.0,.926,.056,1.996,.054,'Cedar')
    for j in range(4):
        x = (j-1.5)*1.246
        f.tube((x,.0,.014),(x,.0,.161),.026,'Old copper',n=6)
        f.tube((x,.0,.146),(x,.0,.174),.163,'Sail',n=8)
        for s in (-1,1):
            f.box(x+.269*s,.0,.071,.117,.131,.114,'Oak slats')
            if rng.random()<.814:
                visitor(f.child(x+.269*s,.0,.093,-90.*s),rng,.211,True)
        if j==1:
            f.light('Pèrgola',(.0,.0,.614),2.741,.261,'ffb971')


def planted_squares():
    rng = Random(1209)
    f = city.child(z=.355-high,name='Jardins de la Llotja')
    for x,d,turn in ((-21.074,-15.793,13.1),(18.383,-16.291,5.1),(-29.731,-15.213,-4.1)):
        g = f.child(x,d,turn=turn)
        umbracle(g,rng)
        for s in (-1,1):
            planter(g,3.191*s,-.431,.861,rng,'Berries')
            olivera(g.child(3.191*s,1.146),rng.uniform(1.539,2.468),rng)
            lamp(g.child(1.971*s,-1.327),.781)
        for j in range(8):
            visitor(g.child(rng.uniform(-2.179,2.079),rng.uniform(-1.916,-1.349),
                            turn=rng.uniform(-147.,179.)),rng,.213)
    for x in (-23.131,-20.664,-18.947,-16.771,-14.073,-11.731,
              -8.861,-6.471,-4.176,-1.173,.916,3.631,6.831,10.647):
        d = boulevard(x)+4.293
        g = f.child(x,d)
        for j in range(4):
            u,v = rng.uniform(-.776,.792),rng.uniform(-.117,.239)
            h = rng.uniform(.193,.393)
            g.lump(u,v,h*.5,.326,.279,h*.746,'Mulberry leaf %d'%rng.randint(2,5),rng,n=7)
            g.lump(u,v,h*1.084,.171,.168,.116,'Bougainvillea light',rng,n=6,bands=2)
    for x,d,h in ((-19.373,-12.439,2.413),(-18.139,-12.771,1.687),(-15.291,-10.427,1.361),
                  (-24.442,-11.257,2.451),(14.291,-11.467,1.931),(21.817,-12.149,1.847),
                  (14.97,-16.047,1.777),(16.114,-19.341,2.73),(15.487,-20.571,2.141)):
        olivera(f.child(x,d),h,rng)
    for x,d in ((-15.914,-10.853),(-13.731,-11.096),(-17.863,-19.617),(-19.341,-18.487),
                (-16.147,-20.173),(11.756,-21.347),(13.891,-20.317)):
        upper,lower = bank(x)
        if lower-.3<d<upper+.3:
            continue
        planter(f,x,d,1.041,rng,'Bougainvillea')


def pati():
    """The narrow streets hold a few tall cypresses and clipped olive canopies."""
    rng = Random(1625)
    d = -2.426
    for j in range(17):
        x = -30.431+j*3.917+rng.uniform(-.641,.661)
        if -25.<x<18.437 or rng.random()<.3:
            continue
        g = city.child(x,d,grade(*world(x,d))-high-.097,name='Patis')
        if j%3:
            cypress(g,rng.uniform(2.677,3.747),rng)
        else:
            olivera(g,rng.uniform(2.414,3.641),rng,False)


group('10  •  La Seu')
mar()
terrace()
western_front()
nave()
apses()
bell_tower()
group('20  •  Passeig de Dalt Murada')
old_town()
almudaina()
llotja()
episcopal()
cloisters()
ramparts()
mirada()
fountain()
group('40  •  Parc de la Mar')
parc()
garden()
moll_vell()
passeig()
planted_squares()
pati()
finish()
group('50  •  Ciutat de Mallorca')
ciutat()
group('60  •  Serra de Tramuntana')
serra()

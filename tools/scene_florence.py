"""Florence. Eight sails of terracotta above the marble of Santa Maria del Fiore.

The nave runs from east to west and shows its south side with the eastern tribune in front, so the
camera looks north-west by north, on a bearing of 326 degrees, as from Piazzale Michelangelo. The
evening sun stands on the left over the plain of Pistoia, Monte Morello rises to the right of the dome.
"""
from math import cos, hypot, pi, radians, sin, sqrt
from random import Random

from city_districts import District
from city_kit import city_parts
from civic import frieze, lathe, polygon
from country_homes import Frame, _parts, finish, haze, leaf
from hillside import aim_camera, color, foliage, key, moments

pitch, distance, target = 14.213, 233.913, 5.104
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 467.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
import backdrop as bd    # reads the camera
origin, turn = (3.719,-1.381), -33.967
cs, sn = cos(radians(turn)), sin(radians(turn))
high = .163
city = Frame('Piazza del Duomo',*origin,high,turn)
duomo = city.child(z=.171,name='Santa Maria del Fiore')
octant = pi/4.
drum = 3.164
rise = 4.123


def world(x, d):
    return origin[0]+cs*x-sn*d, origin[1]+sn*x+cs*d


def ashlar(name, warm, cool, mortar, frame, course, brick=False):
    """Align the stone courses with the walls, even around the square."""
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


ashlar('Pietra forte','c49d72','956942','633b22',city,.123)
ashlar('Pietra serena','9a9086','635949','4a453f',city,.084)
ashlar('Cotto','cf6a39','9b3821','764721',duomo,.091,True)
ashlar('Carrara','fff5df','e5d4c5','b49a88',duomo,.084)
ashlar('Prato','54635d','1e342f','383c34',duomo,.081)
ashlar('Maremma','d6a091','b1685e','8b4b3f',duomo,.091)
ashlar('Trani','f8e9c8','cfb088','b98866',duomo,.117)
ashlar('Santa Reparata','d7bd92','ab8054','806033',duomo,.114)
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
        ('Carved stone','fff4db','eadbcf'), ('Buff','edc99d','bf8c5f'),
        ('Cornice','f9ecd1','e5c8ae'), ('Old stone','927154','513f33'),
        ('Moulding','fff5de','e7d0b4'), ('Carving','eabe8a','af8157'),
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
    name = 'Vetrata %d'%j
    vitrail.append(name)
    mat = surface(name,tone,.238,.231)
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value = color(tint)
    for frame,phase in moments:
        light = {'dawn':.523,'day':.071,'evening':.611,'dusk':1.091,'night':1.467}[phase]
        key(bs.inputs['Emission Strength'],'default_value',light,frame)


surface('Verde antico','21453f',.439,.107,('152e2d',(6.,13.,12.),.009))
surface('Marmo rosso','ab6557',.489,.097,('905346',(7.,13.,9.),.013))
surface('Terracotta chiara','ed7943',.719,texture=('be4f28',(14.,27.,32.),.024))
surface('Terracotta scura','c6572a',.673,texture=('8d2615',(7.,21.,27.),.019))
surface('Mosaic','287571',.313,.259,glow=.157)
surface('Lampione','263131',.373,.411)
surface('Gelsomino','fff9d8',.741,glow=.176)
surface('Giglio','c71f30',.617,glow=.189)
surface('Lead','606269',.437,.491,('3b3b4b',(16.,4.,13.),.012))
haze(['Pietra forte','Pietra serena','Terracotta chiara','Terracotta scura',
      'Cotto','Santa Reparata','Green shutters'],7.,29.,.347)


def cotto():
    """Cylindrical bond follows each sail. Meridional joints narrow towards the lantern."""
    tile = surface('Impruneta','cc5d29',.751,texture=('862519',(11.,13.,23.),.021))
    tile['bake_density'] = 2.45
    nt = tile.node_tree
    new,link = nt.nodes.new,nt.links.new
    def math_op(op,a,b):
        node = new('ShaderNodeMath')
        node.operation = op
        link(a,node.inputs[0])
        if isinstance(b,float):
            node.inputs[1].default_value = b
        else:
            link(b,node.inputs[1])
        return node.outputs[0]
    delta = new('ShaderNodeVectorMath')
    delta.operation = 'SUBTRACT'
    delta.inputs[1].default_value = duomo.origin
    link(new('ShaderNodeNewGeometry').outputs['Position'],delta.inputs[0])
    terms = new('ShaderNodeSeparateXYZ')
    link(delta.outputs[0],terms.inputs[0])
    angle = math_op('ARCTAN2',terms.outputs[1],terms.outputs[0])
    u = math_op('MULTIPLY',angle,132./(2.*pi))
    z = terms.outputs[2]
    v = math_op('ADD',math_op('MULTIPLY',z,8.471),
                math_op('MULTIPLY',math_op('MULTIPLY',z,z),.187))
    uv = new('ShaderNodeCombineXYZ')
    link(u,uv.inputs[0])
    link(v,uv.inputs[1])
    brick = new('ShaderNodeTexBrick')
    link(uv.outputs[0],brick.inputs[0])
    for attr,val in (('Color1',color('b0381b')),('Color2',color('dd6231')),
                     ('Mortar',color('64220f')),('Scale',1.),('Brick Width',1.),
                     ('Row Height',1.),('Mortar Size',.067),('Mortar Smooth',.437)):
        brick.inputs[attr].default_value = val
    bs = nt.nodes['Principled BSDF']
    body = new('ShaderNodeMixRGB')
    body.inputs[0].default_value = .693
    link(bs.inputs['Base Color'].links[0].from_socket,body.inputs[1])
    link(brick.outputs['Color'],body.inputs[2])
    link(body.outputs[0],bs.inputs['Base Color'])
    normal = new('ShaderNodeBump')
    normal.invert = True
    normal.inputs['Strength'].default_value = .489
    normal.inputs['Distance'].default_value = .013
    link(brick.outputs['Fac'],normal.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket,normal.inputs['Normal'])
    link(normal.outputs[0],bs.inputs['Normal'])


cotto()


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
        f.light('Lampione',(.0,.0,h+.057),1.061 if twin else .641,.189,'ffb25e')


def bench(f):
    for x in (-.187,.187):
        f.box(x,.0,.041,.031,.123,.101,'Black paint')
        f.tube((x,.041,.0),(x,.077,.187),.013,'Black paint',n=4)
    for i in range(3):
        f.box(.0,-.054+.049*i,.109,.517,.039,.019,'Cedar')
    for i in range(2):
        f.box(.0,.069+.007*i,.139+.037*i,.513,.019,.031,'Walnut')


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


def campana(f,r):
    """A cast bell, with a pronounced lip, stock and hanging clapper."""
    f.box(.0,.0,.471*r,2.49*r,.431*r,.31*r,'Walnut')
    # Return the lip up the inside of the casting. The clapper hangs
    # from the crown and two iron straps wrap over the timber headstock.
    profile(f,[(.146*r,.261*r),(-.026*r,.418*r),(-.647*r,.723*r),
               (-.891*r,.841*r),(-.891*r,.931*r),(-.827*r,.991*r),(-.706*r,.967*r),
               (-.546*r,.776*r),(.057*r,.537*r),(.224*r,.439*r),(.26*r,.314*r)],
            'Bronze',16,closed=True)
    profile(f,[(-.779*r,r),(-.691*r,r*.981)],'Cast brass',16)
    profile(f,[(.158*r,.498*r),(.212*r,.472*r)],'Cast brass',16)
    f.tube((.0,.0,.211*r),(.0,.0,.397*r),.194*r,'Bronze',n=8)
    for s in (-1,1):
        f.box(.222*s*r,.0,.413*r,.086*r,.479*r,.491*r,'Cast iron')
    f.tube((.0,.0,.199*r),(.0,.0,-1.139*r),.083*r,'Pitch',n=6)
    f.lump(.0,.0,-1.083*r,.176*r,.176*r,.198*r,'Cast brass',n=6)


def octagon(f,r,z,h,mat,top=None):
    profile(f,[(z,r),(z+h,r if top is None else top)],mat,8,octant*.5,True)


def side(f,r,k,z=.0):
    return spoke(f,r*cos(octant*.5),k*octant,z)


def inlay(f,w,h,tint='Carrara',edge='Verde antico',depth=.0,stroke=.039):
    """Marble veneer and a narrow coloured band on a vertical surface."""
    panel(f,.0,depth-.009,.5*h,w,h,edge)
    panel(f,.0,depth-.014,.5*h,w-2.*stroke,h-2.*stroke,tint)


def diamond(f,w,h,mat):
    f.face([(-.5*w,.0,.0),(.0,.0,-.5*h),(.5*w,.0,.0),(.0,.0,.5*h)],mat)


def lancet(f,w,h,glass,detail=False):
    rise = .491*w
    arch(f,w,h-rise,rise,.056,'Verde antico',glass,pointed=True,n=8)
    arch(f.child(d=-.051),w*.904,h-rise-.021,rise*.871,.034,
         'Carved stone',n=8,pointed=True)
    f.box(.0,-.091,.451*(h-rise),.061,.061,.914*(h-rise),'Carrara')
    for s in (-1,1):
        f.box(s*(.5*w+.073),-.056,(h-rise)*.5,.053,.119,h-rise,'Moulding')
        if detail:
            arch(f.child(.223*w*s,-.059,h-.896*w),.351*w,.263*w,.227*w,
                 .027,'Moulding',pointed=True,n=6)
    f.box(.0,-.061,.0,w+.236,.169,.074,'Carved stone')
    if detail:
        fillet(f.child(z=h-.293*w),w*.097,-.091,.016,'Cornice',10)


def oculus(f,r,glass,trim='Verde antico',rich=False):
    for d,rad,mat in ((.027,r*1.206,'Prato'),(.043,r*1.13,'Carved stone'),
                      (.057,r*1.053,trim),(.071,r*.907,glass)):
        f.tube((.0,.0,.0),(.0,-d,.0),rad,mat,n=20 if rich else 12)
    if rich:
        fillet(f,r*1.109,-.089,.027,'Moulding')
        fillet(f,r*.917,-.083,.031,'Maremma')
        for j in range(12):
            a = j*pi/6.
            if j%3==0:
                f.tube((.0,-.077,.0),(.886*r*sin(a),-.077,.886*r*cos(a)),.009,'Lead',n=4)
            if r>.41:
                q = f.child(.611*r*sin(a),-.086,.611*r*cos(a))
                q.tube((.0,.0,.0),(.0,-.014,.0),.107*r,vitrail[j%6],n=7)
            q = f.child(1.139*r*sin(a),-.073,1.139*r*cos(a))
            q.lump(.0,.0,.0,.024,.027,.026,'Gilt',n=5,bands=2)


def tribuna():
    """Octagonal drum and the single finished marble loggia on its south-east face."""
    f = duomo.child(name='Tamburo')
    octagon(f,drum,0.,5.844,'Carrara')
    for z,r,b,tint in ((4.201,3.211,.121,'Prato'),(4.333,3.254,.111,'Carved stone'),
                       (4.434,3.186,.067,'Verde antico'),(5.656,3.221,.054,'Prato'),
                       (5.706,3.263,.104,'Cornice'),(5.799,3.161,.271,'Cotto'),
                       (6.057,3.203,.079,'Pietra forte'),(6.133,3.229,.109,'Carrara')):
        octagon(f,r,z,b,tint)
    for i in range(8):
        g = side(f,drum,i,4.501)
        inlay(g,2.296,1.133,'Trani','Prato')
        for s in (-1,1):
            p = g.child(.841*s,-.017,.094)
            inlay(p,.46,.926,'Carrara','Maremma')
            inlay(p.child(z=.077),.307,.768,'White lime','Prato',-.016)
            diamond(p.child(d=-.047,z=.46),.217,.341,'Maremma')
            g.box(1.144*s,-.033,.576,.084,.106,1.137,'Prato')
            g.box(1.14*s,-.091,.597,.037,.023,1.067,'White lime')
        oculus(g.child(d=-.031,z=.571),.46,panes[(0,6,1,1,2,1,3,0)[i]],rich=True)
        if i==1:
            loggia = g.child(d=-.294,z=1.287)
            for j in range(-5,6):
                p = loggia.child(j*.213)
                arch(p,.169,.191,.083,.027,'Carrara','Hollow',n=6)
                p.tube((-.11,-.036,-.017),(-.11,-.036,.207),.026,'White lime',n=6)
                p.box(-.111,-.041,.197,.091,.081,.031,'Carrara')
                p.box(.0,.093,-.061,.213,.411,.073,'Verde antico')
            for s in (-1,1):
                loggia.box(1.203*s,.119,.143,.101,.341,.367,'Moulding')
            loggia.box(.0,.091,-.009,2.511,.419,.079,'Carved stone')
            loggia.box(.0,.091,.317,2.537,.461,.113,'Carved stone')
            loggia.light('Ballatoio',(.117,-.767,-.619),5.941,.446,'ffd195',(.0,.0,.191))
        else:
            for j in range(-4,5):
                g.box(j*.247,.0,1.389,.096,.173,.126,'Santa Reparata')
        if i in (0,1,2):
            g.light('Tamburo',(.196,-1.673,.253),7.871,.893,'ffce97',(.0,.0,.897))


def roof_radius(z):
    # The arc starts vertically at the springing. Eight ruled sails meet
    # the lantern ring at the same radius, independent of tessellation.
    base,tip = 3.147,.713
    center = (rise*rise-base*base+tip*tip)/(2.*(base-tip))
    return sqrt((base+center)**2-z*z)-center


def vent(f,u,z,r):
    """Round vents follow the local slope of a terracotta sail."""
    factor = cos(octant*.5)
    depth = -factor*roof_radius(z)
    gradient = (roof_radius(z-.001)-roof_radius(z+.001))*factor/.002
    scale = 1./sqrt(1.+gradient*gradient)
    def point(i,q,d):
        a = i*pi/5.
        x = q*r*cos(a)
        v = q*r*sin(a)
        return u+x,depth+(v*gradient-d)*scale,z+(v+d*gradient)*scale
    f.face([point(i,.997,.019) for i in range(10)],'Arch shade')
    for i in range(10):
        f.face([point(i,.911,.023),point(i,1.341,.036),point(i+1,1.341,.036),
                point(i+1,.911,.023)],'Terracotta chiara')


def cupola():
    f = duomo.child(z=6.203,name='Cupola del Brunelleschi')
    levels = [(j*rise/27.,roof_radius(j*rise/27.)) for j in range(28)]
    profile(f,levels,'Impruneta',8,octant*.5,True)
    for k in range(8):
        rib = spoke(f,.0,(k+.5)*octant)
        vs,fs = [],[]
        for j,(z,r) in enumerate(levels):
            w = .103-.044*z/rise
            for u,q in ((-1.,-.611),(-1.,.328),(-.41,.881),(.41,.881),(1.,.328),(1.,-.611)):
                vs.append((u*w,-r-w*q,z))
            if j:
                for i in range(5):
                    t = (j-1)*6+i
                    fs.append((t,t+1,t+7,t+6))
        rib.shape(vs,fs,'Carved stone')
        rib.box(.0,-3.111,.104,.269,.257,.273,'Carrara')
        g = spoke(f,.0,k*octant)
        for z,r,w in ((.356,.059,.646),(1.933,.064,.437),(3.191,.041,.281)):
            for s in (-1,1):
                vent(g,w*s,z,r)
        if k in (0,1,2,3,7):
            g.light('Costoloni',(.0,-4.693,1.036),18.811,1.237,'ffcf98',(.0,-1.731,3.153))


def lanterna():
    f = duomo.child(z=10.317,name='Lanterna')
    for z,r,h,tint in ((-.041,.803,.117,'Trani'),(.071,.811,.101,'Carved stone'),
                        (.149,.771,.119,'Carrara'),(.244,.723,.057,'Pietra forte'),
                        (.291,.744,.109,'Moulding'),(.4,.427,1.021,'Hollow'),
                        (1.349,.557,.071,'Moulding'),(1.411,.641,.101,'Carrara'),
                        (1.507,.589,.033,'Verde antico')):
        octagon(f,r,z,h,tint)
    for i in range(8):
        g = side(f,.497,i,.337)
        arch(g.child(d=-.016),.224,.734,.167,.039,'Limestone',panes[(i+2)%7],n=8)
        g.box(.174,-.021,.546,.101,.201,1.074,'Carrara')
        r = spoke(f,.0,(i+.5)*octant,.314)
        r.tube((.0,-.541,.0),(.0,-.541,1.146),.074,'Moulding',.049,n=8)
        foot = r.child(d=-.641,turn=90.)
        section = [(-.111,.0),(.194,.0),(.121,.176),(.056,.237),
                   (-.017,.421),(-.057,.611),(-.063,.816),(-.111,.879)]
        foot.prism(section,-.073,.146,'Carved stone')
        foot.tube((.076,-.096,.129),(.076,.093,.129),.079,'Cornice',n=9)
        r.box(.0,-.527,1.013,.163,.141,.066,'Carved stone')
        r.tube((.0,-.499,1.166),(.0,-.079,2.011),.027,'Limestone',.016,n=5)
        if i%2==0:
            g.light('Lanterna',(.0,-.634,.177),1.961,.279,'ffcf90',(.0,.0,.793))
    octagon(f,.579,1.507,.811,'Moulding',.097)
    profile(f,[(2.244,.136),(2.301,.129),(2.356,.081),(2.431,.074)],'Cast brass',10)
    f.lump(.0,.0,2.489,.161,.161,.166,'Gold leaf',n=16,bands=7)
    f.box(.0,.0,2.819,.047,.043,.477,'Cast brass')
    f.box(.0,.0,2.93,.307,.049,.047,'Cast brass')


def giotto_base(f):
    """Two ranks of reliefs, then the niches of the prophets on the second storey."""
    f.box(.0,.0,1.633,1.711,1.711,3.257,'Carrara')
    for z,w,h,tint in ((.13,1.883,.269,'Trani'),(.273,1.927,.076,'Carved stone'),
                       (.341,1.881,.071,'Prato'),(.414,1.796,.061,'Carrara'),
                       (1.461,1.791,.139,'Carrara'),(1.521,1.827,.059,'Maremma'),
                       (1.607,1.873,.104,'Moulding'),(1.736,1.791,.083,'Prato')):
        f.box(.0,.0,z,w,w,h,tint)
    for i in range(4):
        face = f.child(turn=90.*i).child(d=-.859)
        panel(face,.0,-.014,.886,1.421,.97,'Prato')
        for u in range(-3,4):
            x = u*.201
            g = face.child(x,-.021)
            for z in (.47,.934):
                inlay(g.child(z=z),.183,.419,'Maremma','White lime',stroke=.023)
            if i in (0,1):
                g.tube((.0,-.021,.674),(.0,-.047,.674),.091,'Verde antico',n=6)
                g.tube((.0,-.043,.674),(.0,-.071,.674),.067,'Cornice',n=6)
                diamond(g.child(d=-.044,z=1.117),.177,.31,'Prato')
                diamond(g.child(d=-.051,z=1.117),.114,.236,'Moulding')
        if i==1:
            arch(face.child(d=-.146),.369,.734,.339,.087,'Carrara','Walnut',
                 pointed=True,deep=True)
            face.box(.0,-.244,.079,.581,.381,.161,'Pale courses')
        for j in range(4):
            niche = face.child((j-1.5)*.341,-.019,1.864)
            inlay(niche,.313,1.091,'Maremma','Prato',stroke=.026)
            arch(niche.child(d=-.039,z=.201),.211,.567,.234,.033,'Cornice',
                 'Hollow',pointed=True,n=6)
            niche.box(.0,-.09,.204,.227,.183,.073,'Carved stone')
            if i in (0,1):
                niche.tube((.0,-.131,.243),(.0,-.144,.683),.074,'Limestone',.051,n=7)
                niche.lump(.0,-.14,.731,.043,.053,.069,'Carved stone',n=6)
                niche.tube((-.053,-.163,.439),(.04,-.19,.611),.027,'Carved stone',n=5)
        if i in (0,1):
            face.light('Profeti',(.314,-.993,.293),8.237,.473,'ffcb8f',(.0,.0,1.991))


def giotto_loggia(f,h,upper):
    """Coupled bifore below, a very tall trifora above the Santa Reparata bell."""
    r = .854
    for s in (-1,1):
        for t in (-1,1):
            f.box(.779*s,.779*t,.5*h,.169,.169,h,'Carrara')
    f.box(.0,.0,h-.159,1.719,1.719,.349,'Carrara')
    f.box(.0,.0,.089,1.716,1.716,.186,'Carrara')
    for i in range(4):
        face = f.child(turn=90.*i).child(d=-r)
        rad = .579 if upper else .257
        head = h-1.077 if upper else h-.819
        crown = .591 if upper else .371
        xs = (.0,) if upper else (-.334,.334)
        aperture = .139 if upper else .167
        if not upper:
            face.box(.0,.086,.49*h,.157,.171,.969*h,'Trani')
            face.box(.0,-.037,.481*h,.049,.081,.927*h,'Prato')
        for s in (-1,1):
            g = face.child(.659*s)
            g.box(.0,.083,.5*h,aperture,.173,h,'Carrara')
            g.box(.0,-.027,.5*h,.051,.037,h-.11,'Prato')
        for x in xs:
            g = face.child(x,.0,.177)
            spandrel(g,rad*2.,head,crown,.169,'Carrara',True,8,.219)
            arch(g,rad*2.,head,crown,.076,'Verde antico',n=8,pointed=True,deep=True)
            arch(g.child(d=-.049),rad*1.917,head-.034,crown*.926,.041,'Carrara',
                 n=8,pointed=True)
            count = 3 if upper else 2
            width = 2*rad/count
            for j in range(count):
                k = (j-(count-1)*.5)*width
                if j>0:
                    g.tube((k-.5*width,.013,.0),(k-.5*width,.013,head-.047),
                           .036 if upper else .03,'Carved stone',n=7)
                arch(g.child(k,-.019,head-.171),width-.061,.116,.576*width,.029,
                     'Carved stone',n=6,pointed=True)
                if upper:
                    fillet(g.child(k,z=head+.239),.083,-.061,.019,'Moulding',12)
            if upper:
                fillet(g.child(z=head+.377),.116,-.037,.023,'Cornice',12)
            else:
                fillet(g.child(z=head+.193),.077,-.037,.024,'Moulding',10)
        if i in (0,1):
            face.light('Loggia',(.336,-1.547,.336),10.373,.779,'ffce97',(.0,.0,1.261))
    # Bring the bells below the window heads. Their axles sit in
    # bearings on braced oak frames, clear of the stone tracery.
    axle = h*.553
    frames = (-.559,.559) if upper else (-.56,.0,.56)
    for x in frames:
        f.box(x,.0,(axle+.167)*.5,.093,.122,axle-.071,'Walnut')
        f.box(x,.0,.237,.141,1.171,.119,'Walnut')
        f.box(x,.0,axle,.139,.177,.159,'Cast iron')
        for s in (-1,1):
            f.tube((x,s*.541,.253),(x,.0,axle-.143),.044,'Walnut',n=6)
    f.tube((-.634,.0,axle),(.634,.0,axle),.043,'Cast iron',n=8)
    f.box(.0,.0,.238,1.409,.119,.133,'Walnut')
    if upper:
        campana(f.child(z=axle-.471*.403),.403)
        f.light('Campana',(.179,-.523,.571),2.917,.437,'ffad56')
    else:
        for s in (-1,1):
            campana(f.child(.287*s,z=axle-.471*.181),.181)


def campanile():
    f = duomo.child(-11.461,-3.817,name='Campanile di Giotto')
    for j in range(3):
        f.box(.0,.0,.048*j-.111,2.294-.115*j,2.294-.115*j,.137,'Limestone')
    giotto_base(f)
    for z,h in ((3.147,1.811),(4.958,1.857),(6.815,2.477)):
        giotto_loggia(f.child(z=z),h,z>6.)
        for q,r,mat in ((-.159,1.831,'Verde antico'),(-.114,1.913,'Carved stone'),
                        (-.071,1.841,'Marmo rosso'),(.017,1.869,'Cornice'),
                        (.094,1.913,'Prato'),(.147,1.831,'Carrara')):
            f.box(.0,.0,z+q,r,r,.063,mat)
    for s in (-1,1):
        for t in (-1,1):
            g = f.child(.803*s,.803*t)
            for a,b in ((.071,1.431),(1.647,2.979),(3.31,4.781),
                        (5.101,6.636),(6.959,9.086)):
                octagon(g,.163,a,b-a,'Prato')
                for i in (0,1):
                    p = side(g,.164,i,a+.013)
                    inlay(p,.103,b-a-.039,'Marmo rosso','White lime',stroke=.024)
            for z in (.173,1.539,3.079,4.943,6.783,9.126):
                octagon(g,.201,z-.134,.084,'Carrara')
                octagon(g,.181,z-.057,.136,'Maremma')
                octagon(g,.217,z+.051,.097,'Carved stone')
    for z,w,h,tint in ((9.153,1.921,.071,'Prato'),(9.217,1.981,.097,'White lime'),
                       (9.319,2.081,.091,'Verde antico'),(9.387,2.174,.073,'Carrara'),
                       (9.431,2.233,.043,'Limestone')):
        f.box(.0,.0,z,w,w,h,tint)
    f.box(.0,.0,9.479,1.981,1.981,.071,'Pietra serena')
    for i in range(4):
        g = f.child(turn=i*90.).child(d=-1.064,z=9.47)
        for j in range(-6,7):
            x = .161*j
            g.box(x,.041,.11,.047,.081,.227,'Carved stone')
            g.box(x,.074,-.213,.089,.241,.227,'Carrara')
        g.box(.0,.041,.247,2.14,.114,.071,'White lime')
        g.box(.0,.041,.309,2.073,.077,.053,'Verde antico')
    f.tube((.0,.0,9.51),(.0,.0,10.269),.023,'Bronze',.013,n=6)
    f.lump(.0,.0,10.269,.034,.034,.036,'Gilt',n=6,bands=2)


def piazza():
    def vertex(i,j):
        return xyz((i-34)*1.317,15.705-(84-j)*1.304,high)
    grid_mesh('Road bed',68,84,vertex,'Pavement')
    for i in range(3):
        p = city.child(name='Sagrato')
        p.box(-6.064,.0,.061*i+.021,13.77-.159*i,5.511-.154*i,.073,'Limestone')
        octagon(p,5.447-.161*i,.054*i,.061,'Pale courses')


def chapel(g,width,j,detail):
    inlay(g.child(z=.27),width-.14,2.251,'Carrara','Prato',stroke=.067)
    for s in (-1,1):
        niche = g.child(width*.343*s,-.022,.419)
        inlay(niche,.181,1.554,'Trani','Maremma',stroke=.053)
        diamond(niche.child(d=-.044,z=.819),.117,.279,'Verde antico')
        if detail:
            niche.box(.0,-.044,.111,.139,.089,.217,'Limestone')
            niche.box(.0,-.044,1.547,.214,.133,.071,'Moulding')
    lancet(g.child(d=-.039,z=.677),.463,1.347,panes[(j+2)%7],detail)
    inlay(g.child(d=-.031,z=.329),.791,.249,'Maremma','Verde antico')
    if detail:
        for k in range(-2,3):
            diamond(g.child(.127*k,-.066,.451),.104,.127,'White lime')
        for s in (-1,1):
            g.beam((.431*s,-.117,1.763),(.0,-.117,2.296),.071,.087,'Carved stone')
            g.beam((.469*s,-.091,1.746),(.0,-.091,2.337),.047,.047,'Verde antico')
    p = g.child(width*.5,-.027)
    p.box(.0,.0,1.263,.177,.273,2.479,'Trani')
    p.box(.0,-.137,1.243,.109,.049,2.371,'Prato')
    p.box(.0,-.161,1.269,.041,.031,2.097,'Carrara')
    for z in (.391,1.823,2.397):
        p.box(.0,-.047,z,.247,.316,.089,'Moulding')
    p.tube((.0,-.084,2.497),(.0,-.084,2.957),.1,'Carrara',.024,n=8)


def apse(k):
    f = spoke(duomo,3.043,k*octant).child(name='Cappelle radiali')
    for z,h,r,mat in ((-.17,.063,2.581,'Limestone'),(-.109,.067,2.479,'Pale courses'),
                      (-.049,.054,2.383,'Limestone'),(.0,2.507,2.231,'Carrara'),
                      (.091,.127,2.331,'Trani'),(.219,.047,2.271,'Prato'),
                      (2.413,.066,2.297,'Prato'),(2.476,.096,2.326,'Carrara'),
                      (2.569,.063,2.279,'Verde antico'),(2.631,.084,2.356,'Moulding')):
        octagon(f,r,z,h,mat)
    octagon(f,2.331,2.699,.159,'Lead',1.301)
    for j in range(-2,3):
        g = side(f,2.231,j)
        detail = (j+k)%8 in (0,1,2,3,7)
        chapel(g,2.*2.231*sin(octant*.5),j+3*k,detail)
        if (j+k)%8 in (0,1,2):
            g.light('Cappella',(.411,-.996,.26),5.871,.461,'ffb459',(.0,.0,1.653))
        for i in range(-3,4):
            g.box(.203*i,-.104,2.521,.081,.093,.076,'Prato')
    for z,h,r,mat in ((2.727,1.227,1.339,'Carrara'),(2.781,.077,1.367,'Prato'),
                      (3.811,.087,1.379,'Verde antico'),(3.913,.076,1.461,'Cornice')):
        octagon(f,r,z,h,mat)
    for j in range(-2,3):
        g = side(f,1.339,j,2.874)
        inlay(g,.89,.916,'Trani','Prato')
        arch(g.child(d=-.029,z=.114),.43,.391,.314,.056,'Moulding',
             panes[(6*j+k)%7],n=8,pointed=True)
        g.box(.0,-.071,.417,.029,.079,.516,'Cornice')
        g.box(.501,-.039,.464,.093,.119,.899,'Prato')
        g.box(.501,-.093,.471,.051,.063,.869,'White lime')
        g.box(.0,-.086,.067,.496,.113,.087,'Prato')
        if j==0 and k in (0,2):
            g.light('Cappellina',(.336,-1.643,.627),8.37,.831,'ffca8f',(.0,.0,.664))
    rings = [(3.967+.993*sin(pi*i/18.),1.456*cos(pi*i/18.)) for i in range(9)]
    rings.append((4.974,.039))
    profile(f,rings,'Terracotta scura',8,octant*.5,True)
    for j in range(8):
        g = spoke(f,.0,(j+.5)*octant)
        g.line([(.0,-r-.011,z) for z,r in rings],.034,'Terracotta chiara',n=5)
    f.lump(.0,.0,4.983,.067,.069,.073,'Gilt',n=6)


def blind_tribune(k):
    """Blind, rounded exedrae fill the angles between the arms of the cathedral."""
    f = spoke(duomo,2.797,k*octant).child(name='Tribune morte')
    profile(f,[(.0,.994),(.334,1.061),(.423,.967),(3.679,.967),
               (3.781,.931)],'Carrara',16,pi/16.,True)
    for z,h,r,mat in ((.27,.059,1.057,'Prato'),(1.391,.099,1.013,'Maremma'),
                      (2.041,.099,1.017,'Prato'),(2.173,.117,1.047,'White lime'),
                      (3.441,.097,1.049,'Prato'),(3.533,.097,1.091,'Carved stone'),
                      (3.636,.083,1.123,'Pietra serena')):
        profile(f,[(z,r),(z+h,r)],mat,16,pi/16.,True)
    for j in range(-2,3):
        g = spoke(f,.957,j*.454)
        arch(g.child(z=2.363),.333,.706,.234,.046,'Trani','Pietra forte',n=6)
        g.tube((-.217,-.087,2.233),(-.217,-.087,3.413),.069,'Moulding',n=7)
        g.box(-.217,-.071,3.361,.177,.191,.117,'Carrara')
        inlay(g.child(z=.513),.316,1.204,'Trani','Prato')
        diamond(g.child(d=-.039,z=1.016),.214,.519,'Marmo rosso')
    profile(f,[(3.714,1.117),(3.814,1.023),(3.913,.913),(4.037,.733),
               (4.177,.451),(4.216,.021)],'Lead',16,pi/16.,True)


def trefoil():
    for k in (0,2,4):
        apse(k)
    for k in (1,3,5,7):
        blind_tribune(k)


def portal(f,w,h,gold=False):
    arch(f,w,h*.677,.267*h,.089,'Verde antico','Hollow',n=10,pointed=True,deep=True)
    g = f.child(d=-.093)
    arch(g,w-.087,h*.636,.261*h,.049,'Moulding','Mosaic',n=10,pointed=True)
    g.box(.0,-.054,h*.307,w-.121,.096,.619*h,'Cast brass' if gold else 'Walnut')
    for s in (-1,1):
        g.box((w+.217)*.5*s,-.011,h*.331,.093,.177,h*.671,'Carrara')
        g.tube(((w+.237)*.5*s,-.019,h*.649),((w+.237)*.5*s,-.019,h*.979),
               .073,'Trani',.017,n=7)
        g.beam((s*(w+.317)*.5,-.143,h*.717),(.0,-.143,h*1.096),
               .074,.127,'Moulding')
        for j in range(5):
            x,z = .209*w*s,(j+.5)*h*.121
            g.box(x,-.114,z,w*.361,.031,h*.104,'Bronze')
            g.box(x,-.137,z,w*.284,.023,h*.081,'Gilt' if gold else 'Cast brass')
    g.box(.0,-.109,h*.629,w+.384,.181,.089,'Carved stone')
    g.lump(.0,-.109,.749*h,.059,.059,.124,'Carved stone',n=6)
    g.lump(.0,-.109,.861*h,.056,.063,.067,'Carved stone',n=6)


def west_front():
    f = duomo.child(-12.536,.0,.0,-90.,'Facciata')
    f.box(.0,.054,1.924,4.817,.197,3.847,'Carrara')
    f.box(.0,.071,3.953,2.526,.217,1.837,'Carrara')
    for z,w in ((.297,4.943),(1.667,4.974),(3.463,4.897),(3.779,4.967),(4.754,2.607)):
        f.box(.0,-.049,z,w,.209,.061,'Prato')
        f.box(.0,-.061,z+.081,w,.277,.079,'Cornice')
    for s in (-1,0,1):
        h,w,r = (3.821,1.581,.377) if s else (4.786,2.601,.761)
        p = f.child(1.716*s,-.117)
        p.prism([(-.5*w,h),(.5*w,h),(.0,h+.856)],-.061,.183,'Carrara')
        portal(p,.781 if s else 1.131,1.479 if s else 2.108)
        q = p.child(z=h-r-.751)
        oculus(q,r,'Hollow',rich=not s)
        for j in range(12):
            a = j*pi/6.
            q.beam((0.,-.127,.0),(.876*r*sin(a),-.127,.876*r*cos(a)),
                   .021,.033,'Moulding')
        for v in (-1,1):
            p.beam((w*.5*v,-.093,h),(.0,-.093,h+.856),.127,.153,'White lime')
            p.beam((w*.417*v,-.099,h),(.0,-.099,h+.693),.057,.123,'Verde antico')
    for x in (-2.351,-1.179,1.179,2.351):
        f.box(x,-.123,2.137,.191,.214,4.287,'Carrara')
        f.box(x,-.223,2.111,.061,.053,3.991,'Prato')
        f.tube((x,-.171,4.153),(x,-.171,4.716),.093,'Trani',.011,n=6)


def aisles():
    f = duomo.child(-7.149,.0,name='Navate')
    f.box(.0,.0,1.659,10.766,4.631,3.326,'Carrara')
    f.box(.0,.0,3.917,10.719,2.327,1.781,'Carrara')
    for z,w,h,tint in ((.219,4.759,.183,'Trani'),(.356,4.681,.057,'Prato'),
                       (.961,4.689,.064,'Verde antico'),(2.961,4.713,.083,'Prato'),
                       (3.111,4.717,.071,'Maremma'),(3.193,4.777,.081,'Cornice'),
                       (3.291,4.831,.121,'Prato'),(3.367,4.879,.101,'White lime'),
                       (3.736,2.401,.066,'Verde antico'),(4.584,2.394,.067,'Prato'),
                       (4.671,2.469,.086,'White lime'),(4.773,2.519,.117,'Verde antico')):
        f.box(.0,.0,z,10.737,w,h,tint)
    for s in (-1,1):
        for j in range(4):
            x = -11.291+j*2.391
            turn = 180. if s>0 else .0
            p = duomo.child(x,2.317*s,.0,turn)
            inlay(p.child(z=.437),2.134,.439,'Trani','Maremma')
            inlay(p.child(z=1.061),2.131,1.811,'Carrara','Verde antico')
            for k in (-1,1):
                inlay(p.child(k*.823,-.041,1.164),.316,1.597,
                      'Maremma','Verde antico',stroke=.059)
                inlay(p.child(k*.823,-.071,1.377),.127,1.184,'Carrara','Trani',stroke=.027)
            if j in (1,3):
                portal(p.child(d=-.093),.674,2.116)
                arch(p.child(d=-.033,z=1.769),.896,.333,.641,.069,
                     'Trani','Hollow',n=8,pointed=True)
                oculus(p.child(d=-.081,z=2.433),.169,'Mosaic')
            else:
                lancet(p.child(d=-.067,z=1.094),.594,1.497,panes[4 if j else 2],True)
                for k in (-2,-1,0,1,2):
                    diamond(p.child(.391*k,-.059,.659),.193,.259,'Prato')
            for k in range(-4,5):
                p.box(k*.259,-.073,3.224,.141,.143,.166,'Carrara')
            p.box(-1.117,-.083,1.696,.151,.294,3.317,'Trani')
            p.box(-1.119,-.231,1.641,.084,.068,2.956,'Prato')
            g = duomo.child(x,1.166*s,3.793,turn)
            inlay(g,2.243,.731,'Trani','Verde antico')
            oculus(g.child(d=-.053,z=.374),.301,panes[(j+2)%7],rich=s<0)
            for k in (-1,1):
                inlay(g.child(k*.731,-.019,.101),.596,.537,
                      'Carrara','Marmo rosso',stroke=.064)
            if s<0 and j%2:
                p.light('Porta dei Canonici',(-.301,-1.291,.471),8.13,.377,
                        'ffb563',(.0,.0,1.881))
                g.light('Navata',(.171,-1.036,-.136),4.377,.467,
                        'ffc370',(.0,.0,.64))
        for k in range(18):
            v = k/17.
            x = -4.841+v*9.667
            f.tube((x,s*1.223,4.831),(x,.0,5.354),.018,'Terracotta scura',n=6)
        for a,b,z,r,mat in ((2.303,1.109,3.376,3.647,'Cotto'),
                            (1.247,.0,4.807,5.318,'Terracotta scura')):
            f.face([(-5.394,a*s,z),(5.394,a*s,z),(5.394,b*s,r),(-5.394,b*s,r)][::(-s)],mat)
        for j in range(70):
            x = -5.369+.154*j
            f.tube((x,1.239*s,4.801),(x,.0,5.321),.027,'Terracotta chiara',n=5)
    f.tube((-5.474,.0,5.343),(5.491,.0,5.343),.079,'Cotto',n=8)
    west_front()


def battistero():
    f = duomo.child(-17.133,.0,name='Battistero di San Giovanni')
    for j in range(3):
        octagon(f,1.976-.084*j,-.167+j*.063,.069,'Limestone')
    octagon(f,1.691,.0,2.901,'Carrara')
    for z,h,r,tone in ((.149,.107,1.731,'Prato'),(1.041,.091,1.751,'Verde antico'),
                       (1.16,.087,1.796,'Carved stone'),(2.287,.059,1.714,'Prato'),
                       (2.39,.09,1.799,'Carved stone'),(2.863,.067,1.777,'Verde antico'),
                       (2.923,.091,1.837,'White lime')):
        octagon(f,r,z,h,tone)
    for k in range(8):
        g = side(f,1.696,k)
        if k in (0,2,4):
            portal(g,.541,1.111,k==2)
        else:
            for j in range(-1,2):
                inlay(g.child(j*.391,z=.287),.346,.681,'Trani','Prato',stroke=.047)
        for j in (-1,0,1):
            p = g.child(j*.419,z=1.293)
            arch(p,.337,.694,.237,.037,'Prato','Trani',n=6)
            p.box(.0,-.063,.376,.161,.079,.443,panes[(j+k)%7])
            p.box(.0,-.117,.371,.024,.044,.449,'Prato')
            inlay(p.child(z=1.249),.373,.26,'Trani','Prato',stroke=.047)
        g.box(.587,.0,1.411,.101,.116,2.817,'Prato')
        g.box(.599,-.061,1.457,.033,.047,2.861,'White lime')
        if k in (0,2):
            g.light('Battistero',(.11,-1.161,.296),7.271,.396,
                    'ffc675',(.0,.0,1.671))
    octagon(f,1.831,3.014,.871,'Moulding',.364)
    for k in range(8):
        g = spoke(f,.0,(k+.5)*octant)
        g.tube((.0,-1.837,3.021),(.0,-.347,3.901),.034,'Prato',n=6)
    octagon(f,.369,3.871,.414,'Carrara')
    octagon(f,.417,4.263,.217,'Verde antico',.073)
    finial(f.child(z=4.436),.041,.307)


# --- Behind the first streets ------------------------------------------------------------
# North lies 34 degrees right of the line of sight. The order from left to right is the one from
# Piazzale Michelangelo: Santa Maria Novella, San Lorenzo, the market hall, San Marco, the Annunziata.

verge = 14.3
bd.air(evening='b2a1b6',day='a9c4e0')


class Quartieri(bd.City):
    """Broad eaves and brown-red tiles. Some houses carry an altana, a loggia for summer nights."""
    def _house(self,e,n,u,c,bays,deep,floors,m,style):
        w,q,h = bays*m.pitch,deep*m.pitch,m.storey
        def at(s,t,z):
            return e[0]*(u+s)+n[0]*(c+t),e[1]*(u+s)+n[1]*(c+t),z
        b = self.batch(at(w*.5,q*.5,0.)[1])
        start = len(b.vs)
        super()._house(e,n,u,c,bays,deep,floors,m,style)
        if m.k>2 or len(b.vs)==start or self.rng.random()>.15:
            return
        z = max(v[2] for v in b.vs[start:])-.62*h
        wall,roof = self.rng.choice(m.plain),self.rng.choice(m.roofs)
        s,t,a,k = w*self.rng.choice((.34,.5,.66)),q*.5,.86*m.pitch,.68*m.pitch
        ring = [(s-a,t-k),(s+a,t-k),(s+a,t+k),(s-a,t+k)]
        for (i,j),(o,g) in zip(ring,ring[1:]+ring[:1]):
            b.face([at(i,j,z),at(o,g,z),at(o,g,z+h),at(i,j,z+h)],wall)
            v,r = (g-j,i-o),.013/hypot(o-i,g-j)
            band = [(i+(o-i)*f+v[0]*r,j+(g-j)*f+v[1]*r) for f in (.13,.87)]
            b.face([at(*band[0],z+.45*h),at(*band[1],z+.45*h),at(*band[1],z+.9*h),at(*band[0],z+.9*h)],loggia_shade)
            i,j,o,g = (y+(y-x)*.2 for x,y in ((s,i),(t,j),(s,o),(t,g)))
            b.face([at(i,j,z+.98*h),at(o,g,z+.98*h),at(s,t,z+1.42*h)],roof)

    def tree(self,x,d,r,z=None):
        # One round crown each. The kit gives larger trees three.
        super().tree(x,d,min(r,.335/self.lens.scale(d)),z)


town = Quartieri('Firenze',1296,start=verge+.7,near=17.,far=100.,top=.442,level=high-.03,turn=.51,shrink=.42,
                 cell=(11.2,8.8),storey=.72,pitch=.57,street=.5,warp=.2,haze=(.03,.36),sky=.09)
loggia_shade = bd._matter('4b3a31',town.haze,town.sky)


def join(p,q,x=0.,y=0.,z=0.):
    """Add a second batch to the first."""
    k = len(p.vs)
    p.vs.extend((u+x,v+y,w+z) for u,v,w in q.vs)
    p.fs.extend(tuple(k+i for i in f) for f in q.fs)
    move = {i: p.slots.setdefault(m,len(p.slots)) for m,i in q.slots.items()}
    p.ids.extend(move[i] for i in q.ids)
    return p


def stand(name,parts,x,d,turn=0.,*,scale=1.,haze=None,flood=0.,clear=.3):
    """Set a monument on the falling ground. Its walls go on down to the lower side of the plot."""
    k = scale*town.size(d)
    parts.vs = [(k*x,k*y,-1.5 if abs(z)<1e-6 else k*z) for x,y,z in parts.vs]
    a,b,p,q = (f(v[i] for v in parts.vs) for f,i in ((min,0),(min,1),(max,0),(max,1)))
    c,s = cos(turn),sin(turn)
    def at(u,v):
        return x+u*c-v*s,d+u*s+v*c
    town.reserve(*at((a+p)*.5,(b+q)*.5),p-a+2.*clear,q-b+2.*clear,turn)
    z = .65*town.ground(*at((a+p)*.5,b))+.35*town.ground(*at((a+p)*.5,q))
    return bd.put(parts,name,x,d,z,turn,haze=town.air(d) if haze is None else haze,flood=flood,sky=town.sky)


def nave(p,x,y,w,l,eave,rise,wall,roof,over=.07):
    """Two walls and two gables under a tiled roof along y."""
    a,b = w*.5+over,l*.5+over
    p.block(x,y,eave*.5,w,l,eave,wall)
    p.add([(x+u,y+v,eave+k) for v in (-b,b) for u,k in ((-a,.0),(a,.0),(.0,rise))],[(0,3,5,2),(4,1,2,5)],roof)
    for s in (-1,1):
        p.face([(x-s*u,y+s*l*.5,eave+k) for u,k in ((-w*.5,.0),(w*.5,.0),(.0,rise*.95))][::-1],wall)


def corte(p,x,y,w,l,h,deep,wall,roof,rise=.3,court='77854d',over=.1):
    """Four wings round a court, with tiles that fall to both sides and a garden in the middle."""
    def ring(cut,z):
        return [(x+u*(w*.5-cut),y+v*(l*.5-cut),z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    foot,head,eave,top = ring(.0,.0),ring(.0,h),ring(-over,h-.05),ring(deep*.5,h+rise)
    low,well,floor = ring(deep+over,h-.05),ring(deep,h),ring(deep,.05)
    for i in range(4):
        j = (i+1)%4
        p.face([foot[i],foot[j],head[j],head[i]],wall)
        p.face([eave[i],eave[j],top[j],top[i]],roof)
        p.face([top[i],top[j],low[j],low[i]],roof)
        p.face([floor[j],floor[i],well[i],well[j]],wall)
    p.face(floor,court)


def finestre(p,x,y,w,l,rows,n,m,size,mats=('smoke','cool','honey'),sides=(0,1,3)):
    """Rows of round-headed windows on the sides that the viewer sees."""
    for a in sides:
        span,out,count = (w,l*.5,n) if a%2==0 else (l,w*.5,m)
        for j,z in enumerate(rows):
            for i in range(count):
                bd._pane(p,x,y,a*pi*.5,out+.014,((i+.5)/count-.5)*span,z,size[0],size[1],mats[(3*i+5*j+a)%len(mats)],steps=3)


tegole,mattone,marmo,serpentino = 'a9583c','d2a675','f3ead9','4d695c'


def novella():
    """Santa Maria Novella. Alberti's front in white and green, a long nave and a needle of brick."""
    p = city_parts()
    p.block(.0,5.5,.88,4.2,9.8,1.76,mattone)
    frieze(p,.0,5.5,[(1.76,4.4,10.),(2.24,2.3,9.9)],tegole)
    nave(p,.0,5.5,2.2,10.,2.8,.62,mattone,tegole)
    p.block(.0,8.7,1.36,6.4,2.1,2.72,mattone)
    frieze(p,.0,8.7,[(2.72,6.6,2.3),(3.3,5.7,.05)],tegole)
    nave(p,.0,11.,2.3,1.9,2.85,.6,mattone,tegole)
    for i in range(6):
        bd._pane(p,.0,5.5,pi*.5,1.115,1.35*(i-2.9),1.98,.24,.66,'smoke',True)
        bd._pane(p,.0,5.5,pi*.5,2.115,1.35*(i-2.9),.3,.3,1.05,'cool',True)
    polygon(p,[(-2.15,-1.),(2.15,-1.),(2.15,1.74),(1.66,1.9),(1.2,2.5),(1.17,3.2),(.0,3.96),(-1.17,3.2),
               (-1.2,2.5),(-1.66,1.9),(-2.15,1.74)],.34,.2,marmo)
    for z,w in ((1.29,4.3),(1.7,4.34),(2.45,2.4),(3.15,2.44)):
        p.block(.0,.32,z,w,.06,.07,serpentino)
    for i in range(11):
        bd._pane(p,.0,.34,.0,.012,.4*(i-5),1.4,.22,.21,serpentino,steps=2)
    for i in (-3,-2,-1,1,2,3):
        bd._pane(p,.0,.34,.0,.012,.62*i,.0,.4,.98,serpentino,True)
    for u in (-1.03,-.62,.62,1.03):
        p.block(u,.33,2.82,.11,.04,.62,serpentino)
    for u,z,r,m in ((.0,2.82,.4,serpentino),(.0,2.82,.3,'honey'),(.0,3.47,.17,'d9a441'),
                    (-1.62,2.12,.22,serpentino),(1.62,2.12,.22,serpentino)):
        p.face([(u+r*cos(i*pi/6),.325-.004*(m=='honey'),z+r*sin(i*pi/6)) for i in range(12)],m)
    bd._pane(p,.0,.34,.0,.014,.0,.0,.66,1.2,'6a4632')
    join(p,bd.tower(7.6,.94,wall=mattone,trim='ead9b9',head='needle',cap='b0694a',share=.72,storeys=5,clock=False),-1.9,10.2)
    corte(p,-4.9,5.7,4.8,5.4,1.35,1.,'e3c293',tegole)
    corte(p,-10.,6.6,4.8,6.8,1.35,1.,'dfb987',tegole)
    finestre(p,-4.9,5.7,4.8,5.4,(.7,),8,1,(.24,.36),sides=(0,))
    finestre(p,-10.,6.6,4.8,6.8,(.7,),8,1,(.24,.36),sides=(0,))
    return p


def mercato():
    """The market of 1874: stone arcades, then iron and glass in three steps."""
    p = city_parts()
    glass = bd.facade('9fb1ab',.19,.42,pane=(.84,.84),frame='74857f',glass=('67868e','b9d2d4'),lit=.62,glow=1.5)
    zinc,trim = 'a7b5b3','ecdcc0'
    p.block(.0,.0,.85,9.4,6.4,1.7,'d9a877')
    p.block(.0,.0,1.72,9.7,6.7,.12,trim)
    finestre(p,.0,.0,9.4,6.4,(.0,),13,9,(.46,1.28),('5a4a42','honey','5a4a42'))
    frieze(p,.0,.0,[(1.78,9.4,6.4),(2.05,7.9,4.9)],zinc)
    p.block(.0,.0,2.3,7.8,4.8,.6,glass)
    frieze(p,.0,.0,[(2.6,8.1,5.1),(2.95,6.6,2.3)],zinc)
    p.block(.0,.0,3.2,6.6,2.1,.56,glass)
    frieze(p,.0,.0,[(3.46,6.9,2.4),(3.95,6.6,.05)],zinc)
    # The cross nave ends in a fan window above the entrance.
    p.block(.0,.0,1.5,2.3,6.9,3.,trim)
    p.add([(u,v,z) for v in (-3.6,3.6) for u,z in ((-1.3,2.96),(1.3,2.96),(.0,3.62))],[(0,3,5,2),(4,1,2,5)],zinc)
    p.face([(-1.15,-3.46,2.96),(1.15,-3.46,2.96),(.0,-3.46,3.54)],trim)
    bd._pane(p,.0,.0,.0,3.47,.0,.0,1.5,2.75,'honey')
    return p


def medici():
    """Palazzo Medici Riccardi: rough stone below, smooth above, and a cornice three metres deep."""
    p = city_parts()
    corte(p,.0,.0,5.4,5.2,3.05,1.5,'d8b480',tegole,.34,'b9a184',.36)
    p.block(.0,.0,.5,5.5,5.3,1.02,'b98d5f')
    for z in (1.04,2.02):
        for y in (-2.62,2.62):
            p.block(.0,y,z,5.56,.12,.09,'ead6ae')
        for x in (-2.72,2.72):
            p.block(x,.0,z,.12,5.12,.09,'ead6ae')
    for i in range(4):
        s = 1 if i<2 else -1
        a,b = (5.96,.36) if i%2==0 else (.36,5.04)
        p.block(.0 if i%2==0 else 2.8*s,2.7*s if i%2==0 else .0,2.98,a,b,.26,'efddb6')
    finestre(p,.0,.0,5.4,5.2,(1.2,2.16),9,8,(.28,.6))
    finestre(p,.0,.0,5.5,5.3,(.0,),5,4,(.46,.76),('5b4433',))
    return p


def san_marco():
    """The pale front of San Marco, Savonarola's convent and the Accademia round their courts."""
    p = city_parts()
    nave(p,.0,3.5,2.5,7.,2.4,.55,'dcb888',tegole)
    p.block(.0,.0,1.25,3.,.34,2.5,marmo)
    polygon(p,[(-1.05,2.5),(1.05,2.5),(1.05,2.95),(.0,3.5),(-1.05,2.95)],-.17,.3,marmo)
    for z in (1.42,2.5):
        p.block(.0,-.05,z,3.2,.44,.09,'dccbb0')
    for u in (-1.3,-.6,.6,1.3):
        p.block(u,-.2,.72,.14,.08,1.4,'dccbb0')
    bd._pane(p,.0,.0,.0,.2,.0,.0,.5,1.05,'6a4632')
    for u in (-.95,.0,.95):
        bd._pane(p,.0,.0,.0,.2,u,1.6,.34,.66,'cool')
    for i in range(4):
        bd._pane(p,.0,3.5,pi*.5,1.265,1.6*(i-1.5),1.5,.3,.6,'smoke')
    join(p,bd.tower(4.7,.62,wall='d2ab7c',trim=marmo,head='dome',cap='9a6a4c',share=.84,storeys=3,clock=False),1.6,6.4)
    corte(p,4.1,2.6,5.,4.9,1.35,1.05,'ecd2a3',tegole)
    corte(p,9.,3.6,4.6,5.6,1.5,1.05,'e8c791',tegole)
    finestre(p,4.1,2.6,5.,4.9,(.75,),9,8,(.2,.34),sides=(0,1))
    finestre(p,9.,3.6,4.6,5.6,(.85,),8,9,(.2,.34),sides=(0,1))
    return p


def annunziata():
    """Santissima Annunziata: seven arches on the square, Alberti's low rotunda at the far end."""
    p = city_parts()
    p.block(.0,3.6,.8,4.2,6.8,1.6,'e0bd8b')
    frieze(p,.0,3.6,[(1.6,4.4,7.),(2.,2.5,6.9)],tegole)
    nave(p,.0,3.6,2.4,6.9,2.75,.55,'e6c797',tegole)
    p.block(.0,-.3,.75,5.4,1.1,1.5,'efdcb7')
    frieze(p,.0,-.3,[(1.5,5.7,1.4),(1.82,5.4,.1)],tegole)
    finestre(p,.0,-.3,5.4,1.1,(.0,),7,1,(.52,1.18),('5a4a42',),(0,))
    lathe(p,.0,8.6,[(.0,2.55),(1.35,2.55)],'e0bd8b',18)
    lathe(p,.0,8.6,[(1.35,2.7),(1.72,2.02)],tegole,18)
    lathe(p,.0,8.6,[(1.5,2.),(2.85,2.),(2.85,2.12),(2.95,2.12)],'ecd2a6',18)
    lathe(p,.0,8.6,[(2.95,2.18),(3.75,.3)],tegole,18)
    lathe(p,.0,8.6,[(3.7,.24),(4.05,.24)],marmo,8)
    lathe(p,.0,8.6,[(4.05,.32),(4.4,.02)],tegole,8)
    for k in range(9):
        bd._pane(p,.0,8.6,k*pi/4.5,2.01,.0,1.98,.32,.6,'smoke')
        bd._pane(p,.0,8.6,k*pi/4.5,2.56,.0,.3,.34,.72,'cool')
    join(p,bd.tower(4.6,.58,wall='d8b283',trim=marmo,head='pyramid',cap='9f5c40',share=.88,storeys=4,clock=False),-1.6,7.)
    corte(p,-4.7,3.4,4.4,4.8,1.45,1.,'ecd2a3',tegole)
    return p


def sinagoga():
    """Tempio Maggiore, bands of pink and white stone under a green copper dome."""
    p = city_parts()
    pale,pink,green = 'f0dcc3','d99a82','74a894'
    p.block(.0,.0,1.3,3.7,4.6,2.6,pale)
    p.block(.0,-.5,1.75,2.3,4.4,3.5,pale)
    for j in range(5):
        p.block(.0,.0,.3+.5*j,3.76,4.66,.13,pink)
    for j in range(2):
        p.block(.0,-.5,2.84+.44*j,2.36,4.46,.12,pink)
    frieze(p,.0,.0,[(2.6,3.9,4.8),(2.95,2.4,3.)],green)
    for s in (-1,1):
        p.block(1.5*s,-2.35,1.75,.8,.8,3.5,pale)
        for j in range(6):
            p.block(1.5*s,-2.35,.3+.56*j,.85,.85,.13,pink)
        lathe(p,1.5*s,-2.35,[(3.5,.36),(3.86,.36)],pale,8)
        lathe(p,1.5*s,-2.35,[(3.86,.43),(4.06,.45),(4.3,.34),(4.5,.13),(4.72,.02)],green,10)
        bd._pane(p,1.5*s,-2.35,.0,.43,.0,2.3,.3,.7,'smoke')
    for u in (-.62,.0,.62):
        bd._pane(p,.0,-.5,.0,2.21,u,.0,.46,1.2,'6a4632')
        bd._pane(p,.0,-.5,.0,2.21,u,1.6,.36,.85,'honey')
    finestre(p,.0,.0,3.7,4.6,(1.1,),3,5,(.32,.95),('smoke','honey'),(1,3))
    lathe(p,.0,.3,[(3.4,1.36),(4.1,1.36),(4.1,1.46),(4.2,1.46)],pale,16)
    for k in range(16):
        bd._pane(p,.0,.3,k*pi/8,1.35,.0,3.52,.2,.52,'smoke' if k%3 else 'honey')
    lathe(p,.0,.3,[(4.2,1.38),(4.62,1.44),(5.05,1.3),(5.45,.99),(5.8,.55),(6.02,.2),(6.16,.09)],green,20)
    lathe(p,.0,.3,[(6.1,.08),(6.3,.13),(6.45,.03),(6.9,.01)],'e0ad45',6)
    return p


def piazza_novella(x,d,turn,w=6.4,l=10.):
    """The long square in front of the church, two obelisks where the chariots turned."""
    p = city_parts()
    c,s = cos(turn),sin(turn)
    def at(u,v,z=.0):
        a,b = x+u*c-v*s,d+u*s+v*c
        return a,b,town.ground(a,b)+z
    def sheet(u,v,a,b,z,m):
        for j in range(4):
            lo,hi = v+b*(j/4-.5),v+b*((j+1)/4-.5)
            p.face([at(u-a*.5,lo,z),at(u+a*.5,lo,z),at(u+a*.5,hi,z),at(u-a*.5,hi,z)],m)
    sheet(.0,.0,w,l,.03,'c9b39a')
    for v in (-2.2,2.2):
        sheet(.0,v,3.4,2.9,.06,'74904f')
        q = at(.0,v)
        bd._square(p,*q[:2],[(q[2],.42),(q[2]+.3,.42),(q[2]+.3,.24),(q[2]+1.75,.13),(q[2]+1.95,.01)],'e9d3c2')
    town.reserve(x,d,w,l,turn)
    bd.put(p,'Piazza Santa Maria Novella',.0,.0,.0,haze=town.air(d),sky=town.sky)


def villa(w,h,tower=0.,wall='efdcb4',roof='a55d42'):
    """A Medici villa: a plain cube under low tiles, sometimes with the tower of an older castle."""
    p = city_parts()
    l = .66*w
    p.block(.0,.0,h*.5,w,l,h,wall)
    frieze(p,.0,.0,[(h,w*1.09,l*1.13),(h+.2*l,w*.6,.04)],roof)
    finestre(p,.0,.0,w,l,(.16*h,.6*h),6,4,(.07*w,.2*h),('5f5148','honey','5f5148'))
    if tower:
        q = .2*w
        bd._square(p,.0,.0,[(h,q),(tower*.86,q),(tower*.86,q*1.24),(tower,q*1.24)],wall)
        frieze(p,.0,.0,[(tower,q*1.36,q*1.36),(tower+.2*q,.04,.04)],roof)
        for a in (0,1,3):
            bd._pane(p,.0,.0,a*pi*.5,q*.63,.0,tower*.88,.4*q,.09*tower,'5f5148',steps=2)
    # A clipped terrace below the house.
    p.block(.0,-l*.95,-.3,w*1.7,l*.9,.7,'d9c6a0')
    p.block(.0,-l*.95,.06,w*1.6,l*.8,.04,'6f8449')
    return p


def fiesole(land,u):
    """The saddle of Fiesole: the slim cathedral tower and the houses round it, San Francesco above on the left."""
    k = 1./land.lens.scale(land.points[0,0,1])
    p = city_parts()
    rng = Random(1028)
    def at(v,t):
        return land.slope(v,t)
    x,d,z = at(u,.03)
    bd._square(p,x,d-.1,[(z-.3*k,.13*k),(z+.7*k,.12*k),(z+.7*k,.15*k),(z+.77*k,.15*k)],'d7b98d')
    for i in range(3):
        p.block(x+(i-1)*.05*k,d-.2*k,z+.79*k,.026*k,.03*k,.05*k,'d7b98d')
    p.block(x+.2*k,d-.05,z+.04*k,.42*k,.4,.26*k,'e2c79a')
    p.block(x+.2*k,d-.08,z+.19*k,.46*k,.44,.05*k,'a9684c')
    for i in range(44):
        v,t = u+rng.uniform(-1.35,1.5),rng.uniform(.02,.4)**1.2
        q,e,w = at(v,t)
        a,h = rng.uniform(.13,.25)*k,rng.uniform(.1,.17)*k
        p.block(q,e-.05,w+h*.3,a,.3,h*1.4,rng.choice(('efdcb7','e3bd8b','f3e8d4','d9a87a')))
        p.block(q,e-.07,w+h*1.06,a*1.12,.36,h*.28,rng.choice(('a9583c','95503a')))
        if rng.random()<.5:
            p.block(q+rng.uniform(-.2,.2)*a,e-.22,w+h*.55,.028*k,.04,.04*k,bd._lantern())
    x,d,z = land.crest(u-1.55)
    p.block(x,d-.1,z+.06*k,.62*k,.4,.24*k,'e8d3ab')
    p.block(x,d-.12,z+.2*k,.68*k,.44,.05*k,'9d5a41')
    p.block(x+.2*k,d-.2,z+.22*k,.1*k,.3,.5*k,'e2c79a')
    bd.veil(p,.2,.25,.06)
    ob = p.draw('Valley • Fiesole • paese',.0,.0,.0)
    ob.visible_shadow = False


def cipressi(land,name,rows,haze,seed):
    """Avenues of cypress up to the villas, painted with the slope they stand on."""
    p = city_parts()
    rng = Random(seed)
    k = 1./land.lens.scale(land.points[0,0,1])
    for u,t,U,T,n in rows:
        for i in range(n):
            f = i/max(1,n-1)
            x,d,z = land.slope(u+(U-u)*f+rng.uniform(-.03,.03),t+(T-t)*f)
            h = rng.uniform(.2,.34)*k
            p.vertical(x,d-.05,z-.1*h,z+h,.15*h,rng.choice(('2f4a30','3b5535')),.02*h,n=5)
    bd.veil(p,haze,.0,.06)
    ob = p.draw('Valley • %s • cipressi'%name,.0,.0,.0)
    ob.visible_shadow = False


def monti():
    """From the end of Montalbano over the snow above Pistoia and the bare Calvana to Monte Morello and Fiesole."""
    foot = .4395
    def plane(name,tops,d,make=bd.mountains,**look):
        return make(name,[(u,(foot-t)*town.lens.rise) for u,t in tops],d=d,foot=foot,detail=.66,**look)
    plane('Appennino pistoiese',((-31,.405),(-25,.402),(-21,.397),(-18.6,.3905),(-16.6,.394),(-14.4,.3865),(-13,.39),
          (-11.2,.3805),(-10.2,.385),(-8.9,.3765),(-7.7,.381),(-6.3,.376),(-5.2,.383),(-3.6,.3875),(-1.5,.393),(2,.399),
          (6,.4),(31,.405)),206.,haze=.37,sky=.12,snow=2.2,rugged=.8,treeline=.5,rock=('7f8499','5b6077'),seed=11)
    plane('Montalbano',((-31,.399),(-26,.4005),(-22.4,.4025),(-20,.406),(-17.4,.4125),(-14.6,.4205),(-11,.428),(-6,.437),(31,.4395)),
          182.,bd.hills,haze=.34,seed=5,woods=('4f6b5c','7b8a63'))
    plane('Calvana',((-31,.4395),(-9,.439),(-6.4,.4335),(-4.4,.4235),(-2.9,.4145),(-1.6,.4125),(.2,.4055),(1.8,.4),(3.6,.397),
          (5.6,.392),(7.4,.3945),(9.4,.391),(12,.395),(31,.4)),172.,haze=.33,seed=8,rugged=.42,treeline=.38,
          cover=('6f7d58','8f8f60'),rock=('9d9784','837f70'))
    morello = plane('Monte Morello',((-31,.4395),(-1.,.4395),(1.2,.434),(2.8,.4245),(4.2,.411),(5.4,.3975),(6.5,.3825),(7.5,.3725),
          (8.4,.3755),(9.9,.3675),(11.4,.3705),(12.8,.3785),(14.4,.3895),(16.2,.401),(18.4,.4085),(22,.412),(31,.414)),
          150.,haze=.29,seed=21,rugged=.52,treeline=1.05,cover=('42605a','68798a'),rock=('8c8a80','6f6f6a'),lights=(40,3.,14.))
    collina = plane('Fiesole',((-31,.4395),(1.8,.4395),(3.4,.436),(5.,.428),(6.6,.4185),(7.9,.4145),(9.4,.4165),(10.8,.4125),(12.4,.414),
          (14.2,.4065),(15.6,.4),(16.8,.3965),(17.9,.4025),(18.6,.403),(19.6,.3995),(20.8,.3945),(22.6,.3885),(25,.39),(31,.398)),
          124.,bd.hills,haze=.12,seed=34,woods=('4f6748','888a5e'),lights=(110,4.,22.))
    fiesole(collina,18.25)
    cipressi(collina,'Fiesole',((5.2,.4,6.5,.12,13),(7.3,.55,8.3,.1,13),(8.9,.4,9.9,.2,9),(10.3,.55,11.3,.15,12),(15.1,.5,16.6,.08,14),
             (12.4,.34,13.9,.16,11),(17.2,.62,18.1,.3,10),(19.4,.5,20.4,.2,10)),.13,7)
    cipressi(morello,'Morello',((3.9,.8,4.6,.6,8),(5.3,.62,6.1,.45,9),(9.6,.8,10.3,.6,8)),.28,9)
    for name,land,u,t,w,h,tower,haze in (('Villa La Petraia',morello,4.9,.55,2.,.9,2.,.26),('Villa di Careggi',collina,6.9,.18,2.1,.95,1.8,.12),
                                         ('Villa Stibbert',collina,10.2,.2,2.4,1.,0,.12),('Villa Salviati',collina,13.7,.3,2.3,1.,2.3,.13),
                                         ('Villa Medici',collina,16.2,.36,1.9,.9,0,.14)):
        x,d,z = land.slope(u,t)
        bd.put(villa(w,h,tower),name,x,d-.3,z-.12,haze=haze,flood=.3,paint=True,scale=.92)


def citta():
    """The old town as far as the ring of boulevards, then the suburbs below Monte Morello."""
    rng = Random(1865)
    for x,d,r,h,l in ((27.,82.,17.,1.6,9.),(46.,74.,14.,1.8,10.)):
        town.hill(x,d,r,h,l)
    x,d = town.spot(-14.3,.486)
    stand('Santa Maria Novella',novella(),x,d,-.36,flood=.2,scale=1.05)
    piazza_novella(x-.35*6.4,d-.94*6.4,-.36)
    stand('Mercato Centrale',mercato(),*town.spot(-1.9,.47),-.3,scale=1.06)
    stand('Palazzo Medici Riccardi',medici(),*town.spot(7.1,.4975),.46,flood=.25)
    stand('San Marco',san_marco(),*town.spot(8.2,.471),-.62,flood=.3,scale=1.08)
    stand('Santissima Annunziata',annunziata(),*town.spot(13.6,.487),-.86,flood=.18,scale=1.08)
    stand('Tempio Maggiore',sinagoga(),*town.spot(19.,.501),-.36,flood=.3,scale=1.05)
    # Planes follow the ring of 1865. Behind them and between the roofs stand walled gardens:
    # the Fortezza, the Semplici, the Gherardesca, the Orti Oricellari.
    for way,r in ((((-62.,45.),(-34.,48.),(-14.,49.),(4.,49.),(24.,46.),(62.,40.)),.82),
                  (((9.,20.),(17.,25.6),(30.,33.),(44.,41.)),.74),(((3.,52.),(5.,66.),(9.,80.),(12.,96.)),.8)):
        town.avenue(way,2.1,trees=False)
        for x,d,u,v in bd._walk(way,1.7):
            for s in (-1,1):
                k = town.size(d)
                town.tree(x-v*s*.85*k,d+u*s*.85*k,r*k*rng.uniform(.85,1.1))
    for u,top,n,w in ((-3.4,.4535,32,4.),(11.6,.479,30,3.4),(-10.6,.4775,20,2.6),(5.4,.4665,16,2.6),(16.6,.4685,26,3.6),(-18.4,.4705,24,3.4)):
        x,d = town.spot(u,top)
        k = town.size(d)
        for i in range(n):
            a,r = 2.4*i,w*k*sqrt((i+.5)/n)
            town.tree(x+1.25*r*cos(a),d+.8*r*sin(a),min(.5,k*rng.uniform(.5,.8)))
        town.reserve(x,d,2.6*w*k,1.7*w*k)

    def zona(x,d):
        if d<47.:
            return rng.choice(('old','old','quarter','old','quarter','old','park'))
        if town.ground(x,d)-town.base(d)>.7:
            return rng.choice(('villas','villas','copse'))
        if d<66.:
            return rng.choice(('quarter','quarter','quarter','villas','park'))
        if x<-9.:
            return rng.choice(('estate','quarter','industry','quarter','park'))
        return rng.choice(('quarter','villas','estate','quarter','park'))

    town.fill(kinds=zona,walls=('ecc98d','f2dfba','dca671','f5ead2','e6b98c','cf9862','f0d3a4'),
              roofs=('b05c3f','9d4f38','bd6d4a','8a4a37','a86047'),trees=('435f36','5f7c40','35522f','7e8c4b'),
              floors=(3,3,4),rise=.17,roof=('hip','hip','gable'),old=('hip','gable','gable'),lit=.33,lamps=5,
              cypress=.22,pines=.1,slabs=(4,5,6),paving='b3a294',lawn='768a4e',leafy=.62)
    town.stats()


def persiane(f,w,b,h,rise,floors,bays,style,seed,fine=True):
    """Shutter leaves, eaves and the windowsill pots above the shops."""
    rng = Random(seed)
    green = rng.choice(('Green shutters','Old copper','Green shutters','Walnut','Verde antico'))
    step = h/floors
    half,depth = w*.5+.04*step,b*.5+.044*step
    eave = h+.008*step
    if style=='hip':
        end = half-min(.86*depth,.82*half)
        for s in (-1,1):
            for t in (-1,1):
                f.tube((s*half,t*depth,eave+.011),(s*end,.0,eave+rise+.011),
                       .031,'Terracotta chiara',n=5)
    else:
        end = half
    f.tube((-end,.0,eave+rise+.019),(end,.0,eave+rise+.019),.049,'Terracotta scura',n=6)
    f.box(.0,.0,h-.069,w+.141,b+.137,.051,'Pale courses')
    coppi(f,w,b,h,rise,step,style,Random(seed+311))
    for side in (False,True):
        count = max(2,round(b*bays/w)) if side else bays
        pitch = (b if side else w)/count
        lead = f.child(.5*w+.021,turn=90.) if side else f.child(d=-.5*b-.026)
        for i in range(count):
            g = lead.child((i+.5-count*.5)*pitch)
            for j in range(1,floors):
                p = g.child(z=(j+.201)*step)
                for s in (-1,1):
                    panel(p,.349*pitch*s,-.017,.28*step,.153*pitch,.613*step,green)
                p.box(.0,-.01,-.019,.727*pitch,.087,.059,'Limestone')
                if fine and rng.random()<.193:
                    p.box(.0,-.094,.021,.619*pitch,.106,.083,'Terracotta')
                    p.box(.0,-.091,.089,.64*pitch,.121,.076,'Moss')
                    for x in (-.18,.0,.18):
                        p.lump(x*pitch,-.101,.163,.076,.061,.073,
                               rng.choice(('Giglio','Berries','Gelsomino')),rng,n=5,bands=2)
            if i==0:
                p = g.child(z=.019)
                p.box(.0,.0,.461*step,.673*pitch,.061,.921*step,'Buff')
                panel(p,.0,-.061,.416*step,.53*pitch,.854*step,'Walnut')
                panel(p,.0,-.073,.416*step,.017,.831*step,'Mast')
            elif rng.random()<.531 and fine:
                mat = rng.choice(('Sail','Sail','Wine','Green shutters','Canary'))
                g.face([(-.466*pitch,-.279,.731*step),(.466*pitch,-.279,.731*step),
                        (.466*pitch,.0,.879*step),(-.466*pitch,.0,.879*step)],mat)
                panel(g,.0,-.28,.731*step-.037,.931*pitch,.087,mat)
    if fine:
        # A ventilated chimney cap clears the actual hip at this pitch.
        pitch = 1.-.131*b/depth
        if style=='hip':
            pitch = min(pitch,(half-.317*w)/(half-end))
        top = rise*pitch+.287
        g = f.child(.317*w,.131*b,eave)
        g.box(.0,.0,top*.5-.041,.209,.184,top+.082,'Pietra forte')
        g.box(.0,.0,top,.254,.261,.079,'Terracotta')
        g.box(.0,.0,top+.17,.237,.243,.057,'Dark tile')
        for i in range(2):
            g.tube((-.046+i*.093,.0,top+.026),(-.046+i*.093,.0,top+.166),.027,'Walnut',n=5)


def house(town,x,d,w,b,h,seed,fine=False,face=True,top=None):
    rng = Random(seed)
    wall = rng.choice(('cream','ochre','rose','stone','cream','sandstone','ochre','white'))
    roof = rng.choice(('redtile','tile','redtile','tile','tile'))
    style = 'hip' if rng.random()<.716 else 'gable'
    rise = top if top is not None else rng.uniform(.278,.691)
    bays,floors = max(3,round(w*1.61)),4 if h>3.047 else 3 if h>1.873 else 2
    u,v = world(x,d)
    offset = rng.uniform(-1.437,1.714)
    town.house(u,v,high,w,b,h,floors,wall,roof,radians(turn+offset),style=style,rise=rise,
               bays=bays,chimneys=0 if fine else rng.randint(0,1))
    if face:
        p = city.child(x,d,turn=offset,name='Persiane e comignoli')
        persiane(p,w,b,h,rise,floors,bays,style,seed+147,fine)


def reserved(x,d,w,b):
    left,right = x-w*.5,x+w*.5
    near,far = d-b*.5,d+b*.5
    # The piazza and Baptistery, then the Cappelle Medicee precinct.
    if near<8.143 and far>-8.161 and left<11.241 and right>-21.811:
        return True
    if near<12.471 and far>5.641 and left<-23.271 and right>-32.674:
        return True
    if near<11.431 and far>1.469 and left<21.441 and right>14.251:
        return True
    if near<-8.1 and far>-11.844 and left<15.673 and right>-16.941:
        return True
    if near<-20.137 and far>-29.627 and left<24.713 and right>5.671:
        return True
    return False


def centro():
    """Turned blocks, with a view through the lower eastern roofs to the apse."""
    rng = Random(1486)
    streets = [District('San Giovanni',735,.013,roof_course=.073),
               District('San Marco',741,.091,roof_course=.073)]
    for j in range(-19,18):
        x = -47.013+rng.uniform(-.981,.769)
        d0 = -9.981+3.781*j
        while x<69.:
            w,b = rng.uniform(2.196,4.216),rng.uniform(2.296,3.166)
            q,d = x+w*.5,d0+rng.uniform(-.139,.146)
            x += w+rng.uniform(.141,.311)+(rng.uniform(.471,1.427) if rng.random()<.334 else .0)
            u,v = world(q,d)
            if v>26.114-.5*(w*abs(sn)+b*cs) or v<-82. or abs(u)>39.1+.167*v:
                continue
            if reserved(q,d,w,b):
                continue
            z = rng.uniform(1.291,3.571)
            if v>15.71:
                z *= .837
            if j in (-1,-2) and -8.831<q<17.491:
                z = min(2.241 if j==-1 else 2.617,z)
            if j==-6 and 12.711<q<22.68:
                z *= .654
            near = -83.<v<4. and abs(u)<19.341
            seed = rng.randrange(10000)
            if v<verge-.5*(w*abs(sn)+b*cs):
                house(streets[1 if v>6.7 else 0],q,d,w,b,z,seed,False,near)


def corona():
    """The street walls round the piazza step down at the near end."""
    row = District('Via dei Calzaiuoli',392,.021,roof_course=.073)
    rng = Random(145)
    for start,end,d,h in ((-20.939,10.931,6.561,2.691),(-21.427,-14.331,3.733,2.537),
                          (-21.416,-14.717,-5.749,2.493),(-16.817,15.646,-9.981,2.314)):
        x = start
        while x<end-2.041:
            w = min(end-x,rng.uniform(2.759,3.716))
            b = rng.uniform(2.181,2.714)
            if d==3.733:
                b *= .679
            q = x+.5*w
            depth = d+rng.uniform(-.173,.144)
            eaves = h+rng.uniform(-.349,.413)
            roof = rng.uniform(.391,.631)
            if d<-9. and -13.21<q<10.871:
                eaves -= .836+.106*cos(1.723*q)
                roof *= .783
                if -9.341<q< -6.047:
                    rng.randrange(9000)
                    x += w+.156
                    continue
            if d>5.77 and -5.71<q<4.771:
                x += w+.139
                continue
            house(row,q,depth,w,b,eaves,rng.randrange(9000),True,True,roof)
            x += w+.156
    for x,d,w,b,h in ((-20.191,-1.373,2.131,4.181,3.241),
                      (-8.843,3.974,3.991,1.789,2.141),(-4.997,4.081,3.437,1.941,1.983),
                      (9.251,2.693,3.34,3.417,2.81),(9.341,-5.437,3.46,3.861,1.917),
                      (9.767,-.731,3.161,2.931,2.447)):
        house(row,x,d,w,b,h,rng.randrange(6000),True)


def coppi(f,w,b,h,rise,step,style,rng):
    """Rows of overlapping clay barrel tile on the sunnier pitches."""
    a,depth = w*.5+.04*step,b*.5+.044*step
    inset = min(.86*depth,.82*a) if style=='hip' else .0
    e = h+.008*step+.007
    for side,count in ((False,round(w*9.7)),(True,round(b*9.7) if inset else 0)):
        span = depth if side else a
        # Terminate both edges of each cover tile on the raking hip.
        def pitch(u):
            if side:
                extent = 1.-abs(u)/depth
                return (a,u,e),(a-inset*extent,u,e+extent*rise)
            extent = min(1.,(a-abs(u))/max(.001,inset))
            return (u,-depth,e),(u,-depth*(1.-extent),e+extent*rise)
        for i in range(count):
            u = 2.*((i+.5)/count-.5)*span
            p,q = pitch(u-.024)
            v,y = pitch(u+.024)
            shade = rng.choice(('Terracotta scura','Russet tile','Terracotta',
                                'Terracotta chiara','Terracotta','Russet tile'))
            f.face([p,v,y,q],shade)
    if rng.random()<.227 and w>2.433:
        q = f.child(-.147*w,.0,h+rise-.081)
        q.box(.0,.0,-.074,.69,.699,.361,'Ochre wash')
        for s in (-1,1):
            for t in (-1,1):
                q.box(.287*s,.267*t,.301,.067,.067,.463,'Cedar')
            q.box(.287*s,.0,.496,.089,.727,.069,'Walnut')
        q.box(.0,.0,.533,.863,.797,.069,'Pale courses')
        hip(q.child(z=.562),.929,.909,.196,'Dark tile')
        q.box(.0,.0,.147,.66,.684,.113,'Moss')
        for i in range(5):
            q.lump((i-2)*.123,-.317,.211,.086,.093,.121,
                   rng.choice(('Gelsomino','Berries','Carnation')),n=5,bands=2)


def pino(f,h,rng,lush=False):
    """Flat topped umbrella pines and clipped fruit trees in the little courts."""
    trunk = (rng.uniform(-.063,.051),rng.uniform(-.061,.057),h*.607)
    f.tube((.0,.0,-.026),trunk,.023*h,'Bark',.014*h,n=6)
    crown = f.child(name='Crown clusters • Pini')
    detail = Random(round(1724.161*h))
    width = rng.uniform(.167,.283)*h
    count = 17 if lush else 9
    for i in range(count):
        a = 2.39996*i
        t = sqrt((i+.117)/count)
        r = t*width
        x,d,z = r*cos(a),r*sin(a),(.964-.167*t+rng.uniform(-.094,.083))*h
        q = rng.uniform(.311,.611)*width
        f.tube(trunk,(x,d,z),h*.011,'Trunk',h*.006,n=4)
        k = max(1,min(5,round(5.4-3.1*t+rng.uniform(-1.7,1.5))))
        crown.spray(x,d,z,q,.946*q,.973*q,'Mulberry leaf %d'%k,rng,n=6,close=lush)
        if lush or i%2==0:
            for j in range(5 if lush else 3):
                source = rng if lush else detail
                t = source.uniform(-.174,1.231)
                u = x+.91*q*cos(t)*cos(j*2.399)
                v = d+.91*q*cos(t)*sin(j*2.399)
                s = source.uniform(.218,.463)*q
                mat = 'Mulberry leaf %d'%min(6,max(0,k+source.randint(-1,2)))
                crown.lump(u,v,z+q*sin(t),s,s,s*.917,mat,source,n=5,bands=2)
    crown.lump(.0,.0,.788*h,width*.826,width*.779,.129*h,
               'Mulberry leaf 2',detail,n=8)
    for j in range(37 if lush else 23):
        a = 2.39996*j
        t = sqrt((j+.374)/(37 if lush else 23))
        r = t*width*1.23
        x,d = r*cos(a),r*sin(a)
        z = (.986-.151*t*t+detail.uniform(-.036,.049))*h
        q = detail.uniform(.136,.311)*width
        k = min(5,max(1,round(5.351-2.73*t+detail.uniform(-1.31,1.723))))
        crown.lump(x,d,z,q,q*.873,q*1.157,'Mulberry leaf %d'%k,detail,n=5,bands=2)
        for i in range(3):
            a = j+2.094*i
            leaf(crown,(x+q*cos(a),d+q*sin(a),z+.63*q),.091,.043,a,
                 detail.uniform(-.083,.167),'Mulberry leaf %d'%min(6,k+(i==2)))


def cypress(f,h,rng,lush=False):
    f.tube((.0,.0,-.026),(.0,.0,h*.731),h*.023,'Trunk',.034,n=5)
    q = f.child(name='Crown clusters • Cipressi')
    for i in range(6):
        z = h*(.328+.113*i)
        w = h*(.079+.023*sin(i*.793)-i*.007)
        q.spray(rng.uniform(-.044,.039),.0,z,w,w,h*.154,'Citrus leaf %d'%(i//2),rng,n=6,
                close=lush)
    for j in range(41 if lush else 9):
        t = rng.uniform(.321,.967)
        w = h*(.071+.027*sin(t*5.731))
        q.lump(*radial(w,j*2.399,h*t),w*.57,w*.56,w*.834,
               'Citrus leaf %d'%rng.randint(0,3),rng,n=5,bands=2)


def alberi():
    rng = Random(6724)
    p = city.child(name='Giardini')
    def avenue(rows,lower,upper):
        for j in rows:
            d = -9.981+3.781*(j+.5)
            x = -36.117
            while x<60.:
                x += rng.uniform(3.173,10.187)
                u,v = world(x,d)
                if abs(u)>34.1+.169*v or v>upper or v<=lower or reserved(x,d,.371,.381):
                    continue
                h = rng.uniform(2.413,4.627)
                near = -33.<v<4. and abs(u)<13.
                before = {n: (len(q.points),len(q.faces),len(q.crown_faces)) for n,q in _parts.items()}
                if -18.<d< -6.1 and -13.63<x<14.81:
                    h *= .619
                if -35.936<d< -30. and 11.73<x<23.81:
                    h *= .463
                if rng.random()<.539:
                    for i in range(rng.randint(1,3)):
                        if reserved(x+.793*i,d,.371,.381):
                            break
                        cypress(p.child(x+.793*i,d),h*rng.uniform(.86,1.04),rng,near)
                else:
                    pino(p.child(x,d),h*.942,rng,near)
                if v>verge-.4:
                    # The shapes of the other trees depend on this one. Take it away again.
                    for n,q in _parts.items():
                        i,k,s = before.get(n,(0,0,0))
                        del q.points[i:],q.faces[k:],q.slots[k:],q.crown_faces[s:]
    avenue(range(-14,16),-64.,24.71)
    avenue(range(-19,-8),-78.,-64.)
    for x,d,h in ((-13.915,-6.19,3.931),(-13.23,-6.547,3.116),(-.741,5.813,3.941),
                  (-1.716,6.193,4.369),(6.931,-1.311,3.371),(7.494,-1.827,3.91),
                  (7.171,-2.436,3.117),(10.847,-2.861,3.41),(11.661,-2.037,4.061)):
        cypress(p.child(x,d),h,rng,True)
    for x,d,h in ((-8.997,-10.791,1.779),(-13.797,3.44,3.993),(-14.373,-4.571,2.71),
                  (-.061,7.143,3.16),(11.34,-8.037,2.571),(5.683,1.991,3.037)):
        pino(p.child(x,d),h,rng,True)


def loggia(f,span,count,depth,rng,roundels=False,upper=False):
    """A Florentine loggia. The passage behind each arcade is open to the sides."""
    pitch = span/count
    spring = .976*pitch
    rise = .486*pitch
    r = .061*pitch
    top = spring+rise+.137
    wall = 'White lime' if roundels else 'Butter'
    f.box(.0,depth*.5-.143,.071,span+.39,depth+.39,.136,'Pietra serena')
    f.box(.0,depth*.5-.073,.163,span+.289,depth+.23,.087,'Limestone')
    f.box(.0,depth*.5,.218,span+.19,depth+.119,.061,'Pale courses')
    f = f.child(z=.247)
    f.box(.0,depth-.173,.5*top,span,.346,top,wall)
    f.box(.0,depth*.5,top-.021,span+.173,depth+.177,.124,'Pietra serena')
    f.box(.0,depth*.5,top+.057,span+.137,depth+.131,.073,'Pale courses')
    for i in range(count+1):
        p = f.child(i*pitch-.5*span)
        column(p.child(d=.086),spring,r,'Pietra serena',True)
        if roundels:
            q = p.child(z=spring+rise*.631)
            q.tube((.0,.0,.0),(.0,-.049,.0),.157,'Carved stone',n=12)
            q.tube((.0,-.041,.0),(.0,-.062,.0),.131,'Azure',n=12)
            q.lump(.0,-.069,-.021,.047,.039,.083,'Porcelain',n=5)
            q.lump(.0,-.073,.071,.031,.024,.033,'Porcelain',n=6,bands=2)
            for s in (-1,1):
                q.tube((.0,-.067,.0),(.099*s,-.067,.037),.017,'Porcelain',n=4)
        if i==count:
            continue
        p = p.child(pitch*.5)
        spandrel(p,pitch,spring,rise,.173,wall,lintel=.137)
        arch(p,pitch-.047,spring,rise-.027,.043,'Pietra serena',n=11)
        q = p.child(d=depth-.347)
        arch(q,.447*pitch,.619*pitch,.231*pitch,.059,'Pietra serena',
             'Walnut' if i in (1,count-2) else pane(rng,True))
        q.box(.0,-.053,.26,.511*pitch,.077,.527,'Walnut')
        q.box(.0,-.103,.516,.547*pitch,.073,.059,'Cedar')
        if i%2==1:
            p.tube((.0,.46,top),(.0,.46,spring+.113),.011,'Cast iron',n=5)
            p.lump(.0,.46,spring+.071,.054,.057,.093,'Lamp glass',n=6)
            p.light('Loggia',(.0,.43,spring+.067),.873,.189,'ffb255')
        if upper:
            q = p.child(.0,-.023,top+.543)
            q.box(.0,-.017,.0,.507,.061,.733,'Pietra serena')
            panel(q,.0,-.063,.0,.366,.611,pane(rng))
            panel(q,.0,-.073,.0,.031,.613,'Moulding')
            for z in (-.349,.363):
                q.box(.0,-.073,z,.624,.127,.053,'Pietra serena')
            q.prism([(-.311,.377),(.311,.377),(.0,.521)],-.103,.11,'Grey stone')
    if upper:
        f.box(.0,depth*.5,top+.614,span+.053,depth+.031,1.103,wall)
        top += 1.142
    f.box(.0,depth*.5,top+.113,span+.237,depth+.189,.131,'Carving')
    hip(f.child(d=depth*.5,z=top+.149),span+.347,depth+.317,.231*depth,'Dark tile')
    f.tube((-.5*span+.62*depth,.5*depth,top+.149+.231*depth),
           (.5*span-.62*depth,.5*depth,top+.149+.231*depth),.063,'Clay',n=6)


def arancio(f,rng):
    profile(f,[(.0,.116),(.229,.179),(.266,.207),(.336,.197)],'Terracotta',9,closed=True)
    f.tube((.0,.0,.251),(.011,.034,.871),.029,'Trunk',n=6)
    leaves = f.child(name='Crown clusters • Aranci')
    for j in range(13):
        a = j*2.39996
        t = .323*sqrt((j+.081)/13.)
        z = 1.316-.037*j+rng.uniform(-.079,.079)
        u,v = t*cos(a),t*sin(a)
        if j%3==1:
            f.tube((.011,.034,.671),(u,v,z),.019,'Bark',n=5)
        q = rng.uniform(.159,.237)
        tone = 'Citrus leaf %d'%max(1,min(5,rng.randint(4,6)-j//3))
        leaves.lump(u,v,z,q,.891*q,1.073*q,tone,rng,n=6)
        for i in range(6):
            b = 2.39996*i+a
            p = u+q*cos(b),v+.871*q*sin(b),z+q*rng.uniform(-.571,.689)
            if i==1 or (i==3 and j%3==0):
                leaves.lump(*p,.047,.047,.049,'Tangerine glaze',n=5,bands=2)
            leaf(leaves,p,.094,.056,b,.137*cos(b),tone)


def giardino():
    """A secluded cloister below the terracotta ridge, entered through an avenue of citrus."""
    f = city.child(15.147,-25.116,name='Cortile degli aranci')
    rng = Random(5942)
    loggia(f.child(d=2.467),11.737,11,1.867,rng,upper=True)
    for s in (-1,1):
        loggia(f.child(4.679*s,-.686,turn=-90.*s),5.821,6,1.139,rng)
        for j in range(3):
            cypress(f.child(6.437*s,-2.953+2.051*j),rng.uniform(3.341,4.671),rng,True)
        for i in range(4):
            arancio(f.child(4.003*s,-2.941+1.394*i),rng)
        for x in (1.721,3.124):
            arancio(f.child(x*s,1.861),rng)
        for d in (-2.276,.541):
            q = f.child(2.313*s,d)
            q.box(.0,.0,.073,2.113,1.231,.161,'Pale courses')
            q.box(.0,.0,.133,2.039,1.151,.183,'Moss')
            for i in range(9):
                for t in (-1,1):
                    q.lump(.221*(i-4),.412*t,.237,.159,.147,.169,
                           'Citrus leaf %d'%rng.randint(2,5),rng,n=5)
            for i in range(24):
                q.lump(rng.uniform(-.813,.813),rng.uniform(-.247,.247),.37,
                       .103,.116,.139,rng.choice(('Berries','Gelsomino','Marmalade')),rng,
                       n=5,bands=2)
        for d in (-3.426,1.917):
            lamp(f.child(1.111*s,d),.731)
    town = District('Orti',417,.0)
    for s in (-1,1):
        for d in (-2.327,.741,3.196):
            house(town,15.147+s*8.137,-25.116+d,1.917,2.169,rng.uniform(1.731,3.147),
                  rng.randrange(17031),True)
    ground = f.child(name='Marble tiles • Chiostro')
    paver(ground,.0,-.4,.014,9.74,6.774,'Carving')
    for i in range(-12,13):
        paver(ground,.375*i,-.4,.027,.034,6.714,'Limestone')
    for j in range(-9,10):
        paver(ground,.0,-.4+.371*j,.039,9.71,.034,'Limestone')
    q = f.child(d=-.739)
    profile(q,[(.049,.931),(.141,.931),(.189,.817),(.374,.841),
               (.397,.867),(.471,.866),(.47,.783),(.357,.771)],'Limestone',16,closed=True)
    q.tube((.0,.0,.36),(.0,.0,.383),.773,'Mosaic',n=16)
    profile(q,[(.357,.26),(.519,.198),(.679,.097),(.751,.184),
               (.851,.189),(.951,.479),(1.041,.491),(1.041,.43),(.976,.27)],'Bronze',12)
    q.tube((.0,.0,.937),(.0,.0,1.25),.093,'Bronze',.056,n=7)
    q.lump(.0,.0,1.296,.111,.111,.127,'Gilt',n=8)
    q.light('Fontana',(.211,-.397,.557),1.497,.331,'ffd093')
    for i in range(8):
        p = q.child(turn=45.*i)
        p.line([(.0,-.457,.999),(.0,-.543,.974),(.0,-.61,.861),(.0,-.687,.39)],
               .011,'Porcelain',n=4)
    for x,d in ((.731,-1.91),(-1.753,-.841),(-.837,.436),(-3.613,-2.541)):
        visitor(f.child(x,d,turn=rng.uniform(-85.,69.)),rng)


def san_lorenzo():
    f = city.child(-30.617,7.991,name='Cappelle Medicee')
    for z,h,r,mat in ((.0,2.413,1.632,'Pietra forte'),(2.387,.169,1.693,'Buff'),
                      (2.536,.391,1.51,'Pietra serena'),(2.91,1.083,1.437,'Santa Reparata'),
                      (3.969,.131,1.529,'Limestone')):
        octagon(f,r,z,h,mat)
    for k in range(-1,4):
        g = side(f,1.632,k)
        arch(g.child(z=.453),.723,1.077,.323,.079,'Buff','Hollow',n=7)
        for s in (-1,1):
            g.box(.51*s,-.013,1.233,.117,.153,2.293,'Pietra serena')
        g.box(.0,-.017,2.219,1.097,.161,.113,'Santa Reparata')
        q = side(f,1.443,k,2.996)
        arch(q.child(z=.071),.417,.511,.174,.069,'Buff',panes[3])
        for s in (-1,1):
            q.box(.417*s,-.016,.491,.071,.141,1.07,'Limestone')
    # The Chapel of the Princes has a broad, low crown with a narrow lantern.
    curve = [(4.06,1.473),(4.531,1.341),(4.944,1.103),(5.243,.827),(5.514,.399)]
    profile(f,curve,'Dark tile',8,octant*.5)
    for i in range(8):
        f.line([radial(r,octant*(i+.5),z) for z,r in curve],.041,'Buff',n=5)
    for z,h,r,mat in ((5.501,.091,.421,'Limestone'),(5.581,.374,.296,'Pietra forte'),
                      (5.933,.073,.354,'Moulding')):
        octagon(f,r,z,h,mat)
    octagon(f,.331,6.005,.315,'Old copper',.041)
    finial(f.child(z=6.317),.059,.287)
    g = city.child(-27.849,8.173,name='San Lorenzo')
    g.box(1.143,.0,.944,5.346,3.841,1.893,'Santa Reparata')
    g.box(.0,.0,1.231,2.041,4.537,2.467,'Pietra forte')
    hip(g.child(z=2.449,turn=90.),4.827,2.281,.389,'Terracotta')
    for s in (-1,1):
        q = g.child(2.287,1.483*s,1.876)
        hip(q,3.439,1.241,.294,'Terracotta')
    g.box(2.234,.0,1.337,3.38,1.917,2.671,'Pietra forte')
    hip(g.child(x=2.343,z=2.659),3.416,2.109,.377,'Dark tile',inset=0.)
    for i in range(5):
        arch(g.child(1.331+.52*i,-.977,2.061),.257,.277,.121,.039,'Limestone',panes[1],n=6)
    q = g.child(3.933,.0,turn=90.)
    q.prism([(-.974,2.627),(.974,2.627),(.0,3.113)],-.121,.169,'Pietra serena')
    for j in range(-1,2):
        arch(q.child(.893*j,-.073),.474,.897,.196,.061,'Buff','Walnut')
    oculus(q.child(z=2.143),.333,panes[2])
    profile(g,[(2.047,1.124),(2.962,1.131),(3.016,1.213),(3.154,1.196)],
            'Santa Reparata',12)
    profile(g,[(3.137,1.169),(3.445,1.087),(3.797,.879),(4.114,.589),(4.241,.201)],
            'Terracotta',12,closed=True)
    g.tube((.0,.0,4.206),(.0,.0,4.611),.199,'Limestone',.141,n=8)
    g.tube((.0,.0,4.571),(.0,.0,4.807),.19,'Dark tile',.011,n=8)
    g = city.child(-27.176,10.919,name='San Lorenzo')
    g.box(.0,.0,1.878,.931,.913,3.757,'Pietra forte')
    g.box(.0,.0,3.737,1.06,1.041,.111,'Limestone')
    hip(g.child(z=3.781),1.157,1.146,.597,'Dark tile')
    for i in range(2):
        q = g.child(turn=90.*i)
        for x in (-.166,.166):
            arch(q.child(x,-.471,2.807),.226,.49,.101,.047,'Pale courses','Hollow',n=6)
    # The real church lies two hundred metres behind the Baptistery. Smaller there, below the campanile.
    x,d = town.spot(-7.1,.485)
    k = .95*town.size(d)
    old,new = xyz(*world(-28.6,8.4),high),xyz(x,d,town.ground(x,d)-.12)
    surface('Tegole dei Principi','b9512c',.729,texture=('7d2d1c',(13.,12.,19.),.017))
    haze(['Tegole dei Principi'],7.,60.,.3)
    for q in (f,g):
        q.parts.points = [new+k*(v-old) for v in q.parts.points]
        q.parts.materials = {'Tegole dei Principi' if m=='Dark tile' else m: i for m,i in q.parts.materials.items()}
    Frame('Cappelle Medicee',x,d,town.ground(x,d)).light('Cappelle Medicee',(-3.1,-3.7,1.9),58.,.7,
                                                         'ffc27a',(-1.4,.7,2.8))
    town.reserve(x,d,9.*k,6.*k,radians(turn))


def innocenti():
    f = city.child(17.764,4.177,name='Ospedale degli Innocenti')
    rng = Random(1409)
    loggia(f,6.531,9,2.191,rng,roundels=True,upper=True)
    row = District('Santissima Annunziata',826,.061)
    for x,d,w,b,h in ((16.431,9.981,4.051,2.417,2.196),(20.063,9.947,2.893,2.419,2.411),
                      (15.297,7.553,1.641,1.953,2.171),(20.124,7.521,1.811,1.931,2.471)):
        house(row,x,d,w,b,h,rng.randrange(6104),True)
    pino(f.child(-.231,3.444),3.871,rng,True)
    for s in (-1,1):
        for i in range(2):
            lamp(f.child(s*(1.249+1.571*i),-.773),.827,True)
            bench(f.child(s*(1.657+1.614*i),-.839))
        arancio(f.child(3.339*s,-.644),rng)
        cypress(f.child(3.387*s,-1.81),3.198,rng)
        pino(f.child(2.31*s,-1.957),2.113,rng)
    for i in range(21):
        q = f.child(rng.uniform(-1.967,1.96),rng.uniform(-2.116,-.579),turn=rng.uniform(-90.,90.))
        visitor(q,rng)
    g = f.child(-.116,-1.94)
    for z,r,m in ((.0,.261,'Pietra serena'),(.113,.209,'Pale courses'),(.206,.157,'Buff')):
        g.box(.0,.0,z+.061,r*2,r*2,.123,m)
    profile(g,[(.296,.113),(.393,.187),(.463,.143),(.839,.123),
               (.927,.226),(.981,.227)],'Bronze',9,closed=True)
    g.lump(.0,.0,1.186,.163,.16,.239,'Old copper',n=7)
    g.lump(.0,-.026,1.467,.093,.11,.109,'Bronze',n=7)


def periferia():
    """Keep the lowest corners and the west end of the panorama in the same street grid."""
    rng = Random(2491)
    town = District('Oltrarno',4129,.014)
    distant = District('Porta al Prato',4137,.192)
    for j in range(-19,9):
        d = -9.981+3.781*j
        for s in (-1,1):
            x = -49.737 if d>-12. else -37.279
            if d>-12.:
                if s>0:
                    continue
                for i in range(2):
                    q = x-3.285*i
                    u,v = world(q,d)
                    if v<verge-2. and abs(u)<42.637:
                        house(distant,q,d,2.869,2.739,rng.uniform(2.143,3.251),
                              rng.randrange(10001),face=False)
                continue
            # Filter by projected coverage, leave a lane beside the existing eaves.
            while x<67.:
                x += 3.411
                u,v = world(x,d)
                if v> -58. or v< -85. or not 42.907+.167*v<s*u<46.16+.167*v:
                    continue
                house(town,x,d,2.837,2.44,rng.uniform(2.213,3.243),rng.randrange(3701),
                      face=False)


def parasol(f,cloth,r,rng,lit=False):
    h = .421+.129*r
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
        f.light('Caffè',(.011,-.067,.31),.707,.124,'ffd883')


def fioraia(f,shade,rng):
    f.box(.0,.0,.147,1.461,.624,.259,'Cedar')
    f.box(.0,.0,.291,1.571,.714,.054,'Limestone')
    for x in (-.691,.691):
        for d in (-.219,.219):
            f.box(x,d,.531,.036,.031,.531,'White paint')
    for i in range(11):
        x = .144*(i-5)
        tone = shade if i%2==0 else 'White paint'
        f.face([(x-.072,-.551,.583),(x+.072,-.551,.583),
                (x+.072,.311,.846),(x-.072,.311,.846)],tone)
        panel(f,x,-.558,.543,.144,.081,tone)
    for i in range(7):
        x = .187*(i-3)
        flower = rng.choice(('Bougainvillea','Berries','Sail','Lilac','Canary','Orange'))
        f.tube((x,-.377,.011),(x,-.377,.167),.073,'Wicker',.096,n=7)
        for j in range(3):
            a = 2.094*j
            p = x+cos(a)*.066,-.379+sin(a)*.077,.246+rng.uniform(-.013,.031)
            f.tube((x,-.377,.123),p,.047,'Moss',.039,n=4)
            f.lump(*p,.074,.069,.063,flower,rng,n=5,bands=2)
    f.light('Fiori',(.015,.011,.493),.877,.146,'ffc482')
    visitor(f.child(-.834,-.537),rng,.231)


def giglio(f):
    """The red lily on a white gonfalone, with its central petal turned up."""
    f.box(.0,.0,.647,.036,.037,1.323,'Bronze')
    f.tube((-.244,-.013,1.211),(.244,-.013,1.211),.012,'Cast brass',n=6)
    f.lump(.0,.0,1.334,.031,.031,.046,'Gilt',n=6)
    f.face([(-.183,-.036,1.214),(-.183,-.037,.666),(.0,-.039,.553),
            (.183,-.037,.666),(.183,-.036,1.214)],'White paint')
    diamond(f.child(.0,-.053,.966),.107,.349,'Giglio')
    panel(f,.0,-.059,.856,.186,.026,'Giglio')
    for s in (-1,1):
        f.line([(.044*s,-.051,.754),(.031*s,-.051,.863),(.077*s,-.051,.953),
                (.124*s,-.051,.936),(.133*s,-.051,.881)],.017,'Giglio',n=5)
        f.line([(.0,-.051,.856),(.0,-.051,.75),(.039*s,-.051,.703)],.013,'Giglio',n=5)


def piazza_life():
    f = city.child(name='Tra artisti e visitatori')
    rng = Random(7983)
    lines = f.child(name='Marble tiles • lastricato')
    paver(lines,-7.527,-4.581,.011,6.476,3.64,'Pietra serena')
    paver(lines,-2.557,-6.739,.016,18.937,1.53,'Grey stone')
    paver(lines,-8.094,-9.48,.013,2.493,5.449,'Pietra serena')
    for d in (-7.479,-6.041):
        paver(lines,-2.561,d,.026,18.931,.053,'Pale courses')
    for x in (-9.194,-6.944):
        paver(lines,x,-9.961,.021,.059,4.419,'Trani')
    for x,d in ((-13.681,-4.983),(-9.857,-5.506),(-7.561,-5.474),(-4.916,-5.493),
                (-2.666,-6.219),(2.647,-5.736),(5.346,-3.816),(6.238,.451),
                (-14.341,1.863),(-14.269,-2.13),(-6.947,-9.137)):
        lamp(f.child(x,d),.733,rng.randrange(3)==1)
    for x,d in ((-10.331,-5.54),(-7.031,-5.441),(-2.983,-6.317),(1.637,-5.891)):
        q = f.child(x,d)
        bench(q)
        visitor(q.child(z=.066),rng,.219,True)
    for x in (-12.897,-6.107):
        giglio(f.child(x,-6.014))
    for x,d,s in ((-12.639,-7.821,'Maroon'),(-11.47,-7.857,'Sail'),
                  (-10.301,-7.831,'Wine'),(6.527,1.011,'Cream paint'),
                  (6.53,2.121,'Albero'),(6.527,3.231,'Cream paint')):
        parasol(f.child(x,d),s,.539,rng,True)
    fioraia(f.child(-7.387,-9.483,.021,turn=90.),'Giglio',rng)
    for i in range(41):
        if i<17:
            x,d = rng.uniform(-9.91,-5.736),rng.uniform(-4.914,-3.091)
        elif i<28:
            x,d = rng.uniform(-11.711,4.961),rng.uniform(-7.279,-6.476)
        elif i<34:
            x,d = rng.uniform(4.906,5.977),rng.uniform(-3.17,-1.891)
        else:
            x,d = rng.uniform(-15.391,-13.419),rng.uniform(-3.46,1.91)
        p = f.child(x,d,.01,turn=rng.uniform(-95.,97.))
        visitor(p,rng,.216)
        if i%3:
            visitor(p.child(.141,-.061),rng,.219)
    for i in range(3):
        p = f.child(-9.439+.756*i,-6.167,.014,turn=21.-14.*i)
        for s in (-1,1):
            p.tube((.113*s,.0,.0),(.0,.039,.36),.011,'Cedar',n=5)
        p.tube((.0,.039,.36),(.0,.119,.0),.011,'Walnut',n=5)
        p.box(.0,.0,.23,.196,.017,.161,'Pale courses')
        panel(p,.0,-.017,.211,.163,.061,'Sienna')
        p.lump(-.038,-.014,.247,.033,.017,.034,'Terracotta scura',n=5,bands=2)
        visitor(p.child(-.19,-.01),rng)


group('10  •  Il Duomo')
piazza()
tribuna()
cupola()
lanterna()
campanile()
trefoil()
aisles()
battistero()
group('20  •  Da Montalbano a Fiesole')
monti()
group('30  •  La città')
san_lorenzo()
citta()
centro()
corona()
alberi()
giardino()
innocenti()
periferia()
piazza_life()
finish()

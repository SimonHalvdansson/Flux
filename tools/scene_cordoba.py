"""Córdoba. A walk over the Guadalquivir, from the reeds up to the Mezquita."""
from math import cos, exp, pi, radians, sin, sqrt
from random import Random

from mathutils import noise

from city_districts import District
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments


pitch, distance, target = 12.017, 241.831, 5.201
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 487.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
origin, turn = (-7.81,8.241), 10.921
cs, sn = cos(radians(turn)), sin(radians(turn))
city = Frame('La Judería', *origin, .0, turn)
bridge = Frame('Puente Romano', *origin, .0, -39.126)
spans = (1.749, 2.506, 2.849, 2.719, 2.881, 2.627, 2.669, 2.886,
         2.889, 2.746, 2.613, 2.487, 2.237, 2.091, 2.107, 1.882)
pier, width, high = 1.157, 1.794, 2.137
length = sum(spans)+pier*(len(spans)-1)+2.883


def world(x, d):
    return origin[0]+cs*x-sn*d, origin[1]+sn*x+cs*d


def ashlar(name, warm, cool, mortar, frame, course, brick=False):
    """Align the courses with the walls, including on the turned crossing."""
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


ashlar('Lajas del río','ccad80','9e7651','73523c',bridge,.141)
ashlar('Pilas','dbb883','99704f','694e36',bridge,.137)
ashlar('Toes','907761','503e39','493732',bridge,.147)
ashlar('Vaults','bd8b5a','916446','644537',bridge,.117)
ashlar('Muralla','d7b282','997451','594532',city,.137)
ashlar('Mezquita','efc580','cc9555','a16637',city,.093)
ashlar('Catedral','f0c897','d49561','975f3a',city,.071)
ashlar('Jambs','ffe3b1','d6a779','ac8358',city,.137)
for name,tone,shade in (
        ('White lime','fff4df','f1d6b3'),
        ('Limestone','f7ecda','cbbca6'), ('Pale courses','eedccb','d2b697'),
        ('Sandstone','f5d6a9','bd9067'), ('Ash grey','a49b96','77706b'),
        ('Arch shade','342325','151119'), ('Pitch','3d2f29','231e19'),
        ('Maroon','b9472b','743121'), ('Clay','d47444','a35329'),
        ('Ochre wash','f0c998','ce9978'), ('Pale blue','bfd7e1','86a6b4'),
        ('Seafoam','c1d0bf','7d9784'),
        ('Butter','fff1bd','efb965'), ('Blue grey','829bad','4d6475'),
        ('Albero','f6bc47','d89429'),
        ('Pavement','b5a6a1','867b74'), ('Slate','7a6f6d','4d484d'),
        ('Cobble','c4b8b0','958b88'), ('Grey stone','9e9391','6b615d'),
        ('Mast','c88943','7b4828'), ('Cedar','ae7648','874e2a'),
        ('Walnut','72401f','2e1810')):
    surface(name,tone,.732,texture=(shade,(9.,11.,18.),.021))

for name,tone,shade in (
        ('Carved stone','ffe9c7','ebc895'), ('Buff','edc99d','bf8c5f'),
        ('Cornice','ffdaae','d8a570'), ('Old stone','927154','513f33'),
        ('Moulding','ffe4b9','dcb481'), ('Carving','eabe8a','af8157'),
        ('Shadow','a4805d','765137'), ('Hollow','684b38','2b2627'),
        ('Russet tile','d35c2e','923619'), ('Dark tile','b05539','722b20'),
        ('Sienna','ce8651','a06441'),
        ('Bark','645139','392725'), ('Trunk','47352e','2a201c')):
    surface(name,tone,.729,texture=(shade,(13.,12.,19.),.017))

surface('Bronze','846439',.347,.569,('3a3128',(7.,6.,12.),.013))
surface('Old copper','445a4e',.417,.373,('273932',(7.,8.,11.),.019))
surface('Cast brass','d5a953',.337,.449)
surface('Relief','ffdfaf',.698,texture=('c9a17e',(11.,13.,12.),.023))
surface('Gold leaf','ffb81e',.25,.531,glow=.631)
surface('Gilt','ffcb4d',.27,.574,glow=.416)
surface('Lapis','192233',.281,.268)
surface('Cast iron','302926',.433,.451)
surface('Tin','c8c8c2',.316,.531)
surface('Lamp glass','ffcf6b',.314,glow=6.661)
surface('Sail','f7ecd4',.527,glow=.087)
surface('White paint','fff9ea',.412)
surface('Black paint','14222e',.397)
surface('Orange','ff6819',.547,glow=.124)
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
surface('Tangerine glaze','ff7b0f',.443,glow=.196)
surface('Marmalade','f4a925',.433,glow=.173)
surface('Bougainvillea','d71066',.479,glow=.133)
surface('Bougainvillea light','ff4f79',.494,glow=.19)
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

haze(panes+['Ochre wash','Pale blue','Butter','Seafoam',
            'Clay','Dark tile','Russet tile','Albero','Maroon',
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
        light = {'dawn':.523,'day':.071,'evening':.611,'dusk':1.091,'night':1.467}[phase]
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
        f.light('Farol',(.0,.0,h+.057),1.061 if twin else .641,.189,'ffb25e')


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



def campana(f,r):
    """A cast bell, with a pronounced lip, stock and hanging clapper."""
    f.box(.0,.0,.471*r,2.49*r,.431*r,.31*r,'Walnut')
    profile(f,[(-.891*r,.931*r),(-.827*r,.991*r),(-.706*r,.967*r),
               (-.546*r,.776*r),(.057*r,.537*r),(.224*r,.439*r),(.26*r,.314*r)],
            'Bronze',12,closed=True)
    profile(f,[(-.779*r,r),(-.673*r,r*.981)],'Cast brass',12)
    f.tube((.0,.0,-.847*r),(.0,.0,-1.139*r),.083*r,'Pitch',n=6)
    f.lump(.0,.0,-1.083*r,.176*r,.176*r,.198*r,'Cast brass',n=6)


def pantiles(f,w,b,h,tone,detail=False):
    inset = min(w*.471,b*.476)
    hip(f,w,b,h,tone,inset)
    a,c = .5*w,.5*b
    f.box(.0,.0,-.041,w-.039,b-.046,.116,'Cornice')
    f.box(.0,.0,.013,w,b,.059,'Dark tile')
    f.tube((-a+inset,.0,h),(a-inset,.0,h),.049,'Sienna',n=6)
    for s in (-1,1):
        for t in (-1,1):
            f.tube((a*s,c*t,.0),((a-inset)*s,.0,h),.047,'Sienna',n=6)
        if detail:
            n = round(w/.137)
            for j in range(1,n):
                x = (2.*j/n-1.)*a
                scale = min(1.,(a-abs(x))/inset)
                edge = (x,c*s,.009)
                peak = (x,c*s*(1.-scale),h*scale+.009)
                f.tube(edge,peak,.013,'Clay',n=4)



def guadalquivir():
    tree = material('Fjord').node_tree
    cold,warm = tree.nodes['Color Ramp'].color_ramp.elements
    cold.color,warm.color = color('19454f'),color('659083')
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = .119
    bs.inputs['Metallic'].default_value = .259
    tree.nodes['Bump'].inputs['Distance'].default_value = .014
    def ripple(i,j):
        x,d = (i-185)*.319,21.614-(521-j)*.284
        swell = .713*sin(.791*x+.519*d)+.617*cos(.913*x-.631*d)
        z = .0097*sin(1.076*x+3.781*d+swell)+.0061*cos(.947*x-5.894*d+.671*swell)
        z += .0036*sin(.694*x+9.418*d+swell)
        return xyz(x,d,z)
    grid_mesh('Guadalquivir',370,521,ripple,'Fjord')


def deck(x):
    t = min(1.,max(0.,(x-1.251)/(length-1.251)))
    return high+.493*(sin(t*pi)**1.113)-.217*t


def block(f,x0,x1,d,b,z0,z1,h,mat):
    slope = [(x0,z0-h),(x1,z1-h),(x1,z1),(x0,z0)]
    f.prism(slope,d-.5*b,b,mat)


def span(start,w,i,rng):
    """Ring stones and a real intrados. Four repaired bays have a Gothic crown."""
    pointed = i in (1,3,6,11)
    n = 18 if pointed else 15
    x = start+w*.5
    crown = deck(x)-rng.uniform(.329,.419)
    rise = min(crown-.133,.5*w*(1.148 if pointed else 1.011))
    def course(t,dr=.0):
        a = pi*t/n
        z = sin(a)
        if pointed:
            z *= 1.-.193*abs(cos(a))
        return x-(w*.5+dr)*cos(a),crown-rise+(rise+dr)*z
    d = width*.5
    for j in range(n):
        u,p = course(j)
        v,q = course(j+1)
        a,b = deck(u)-.061,deck(v)-.061
        for s in (-1,1):
            face = [(u,s*d,p),(v,s*d,q),(v,s*d,b),(u,s*d,a)]
            bridge.face(face if s<0 else face[::-1],'Lajas del río')
            drop = .261 if j==n//2 else rng.uniform(.188,.216)
            wedge = [(u,p),(v,q),course(j+1,drop),course(j,drop)]
            mat = rng.choice(('Cornice','Buff','Buff','Carving','Sandstone'))
            bridge.prism(wedge,s*d-.043+s*rng.uniform(.024,.034),.086,mat)
        bridge.face([(u,-d,p),(u,d,p),(v,d,q),(v,-d,q)],'Vaults')
    for s in (-1,1):
        bridge.light('Bóveda',(x+s*.283*w,-.817,.286),8.391,.214,'ffac58',
                     (x+.161*w*s,-.527,crown))


def tajamar(x,i):
    """Each pier presents a different cutwater to the current."""
    f = bridge.child(x)
    a,b = pier*.5,width*.5
    top = deck(x)-.061
    f.box(.0,.0,top*.5-.134,pier,width,top+.268,'Pilas')
    for s in (-1,1):
        face = f.child(.0,b*s,.0,180. if s>0 else .0)
        h = top-.847-.113*sin(i*1.613)
        rounded = ((i in (1,2,5,6,10,12,13)) == (s>0))
        if rounded:
            points = [(-a*cos(j*pi/10.),-.303-a*sin(j*pi/10.)) for j in range(11)]
        else:
            points = [(-a,-.327),(.0,-1.194),(a,-.327)]
        outline = [(-a,.0)]+points+[(a,.0)]
        n = len(outline)
        for lower,upper,r0,r1,mat in (
                (-.247,.173,1.066,1.066,'Toes'),(.173,.244,1.066,1.,'Old stone'),
                (.244,h,1.,1.,'Pilas'),(h,h+.046,1.,1.071,'Sandstone'),
                (h+.046,h+.124,1.071,1.071,'Cornice'),(h+.124,top-.081,1.045,.117,'Pilas')):
            vs = [(x*r,d*r,z) for r,z in ((r0,lower),(r1,upper)) for x,d in outline]
            fs = [(j,j+1,j+1+n,j+n) for j in range(n-1)]
            if r1<.1171:
                fs.append(tuple(range(n,2*n)))
            face.shape(vs,fs,mat)
        cap = face.child(z=h+.137)
        for r in (.967,.737,.507,.277):
            z = (.989-r)*(top-.218-h)
            line = [(x*r,d*r,z) for x,d in outline]
            cap.line(line,.013,'Shadow',n=4)


def rafael(f,h):
    figure(f,h,'Limestone',-1.,True)
    for s in (-1,1):
        edge = [(x*s*h,z*h) for x,z in ((.07,.67),(.099,.811),(.224,.944),(.403,.996),
                                                (.341,.781),(.193,.553),(.076,.431))]
        f.prism(edge[::-1] if s>0 else edge,.047*h,.089*h,'Carved stone')
        for i in range(3):
            f.tube((s*(.093+i*.027)*h,.113*h,.621*h),
                   (s*(.207+i*.088)*h,.11*h,(.827+i*.071)*h),.026*h,'Relief',.017*h,n=5)
    f.tube((-.29*h,-.15*h,.0),(-.36*h,-.15*h,.963*h),.016*h,'Cast brass',n=6)
    f.lump(-.36*h,-.15*h,.967*h,.029*h,.029*h,.041*h,'Gilt',n=6)


def shrine():
    f = bridge.child(length*.494,.731,deck(length*.494)+.01,-87.)
    for z,w,h,stone in ((.11,.461,.237,'Old stone'),(.267,.397,.083,'Limestone'),
                        (.486,.32,.377,'Limestone'),(.701,.434,.096,'Carved stone')):
        f.box(.0,.0,z,w,w,h,stone)
    rafael(f.child(z=.742),.539)
    panel(f,.0,-.163,.486,.247,.207,'Bronze')
    for i in range(4):
        f.tube((-.117+.069*i,-.229,.159),(-.117+.069*i,-.229,.233),
               .024,'Maroon',n=6)
        f.lump(-.117+.069*i,-.229,.24,.013,.013,.019,'Lamp glass',n=5,bands=2)


def crossing():
    rng = Random(1452)
    x = 1.417
    joints = []
    for i,w in enumerate(spans):
        span(x,w,i,rng)
        x += w
        if i!=len(spans)-1:
            joints.append(x+pier*.5)
            tajamar(joints[-1],i)
            x += pier
    for a,b in ((-.941,1.417),(x,length+1.39)):
        block(bridge,a,b,.0,width,deck(a)-.047,deck(b)-.047,2.77,'Muralla')
        block(bridge,a,b,.0,width+.079,.251,.251,.444,'Toes')
    count = 55
    for i in range(count):
        a,b = i*length/count,(i+1)*length/count
        p,q = deck(a),deck(b)
        block(bridge,a,b,.0,width,p,q,.13,'Pavement')
        for s in (-1,1):
            d = s*(width*.5-.087)
            block(bridge,a,b,d,.213,p+.184,q+.184,.274,'Sandstone')
            block(bridge,a,b,d,.239,p+.209,q+.209,.043,'Limestone')
            block(bridge,a,b,s*.557,.041,p+.006,q+.006,.016,'Pale courses')
    shrine()
    for j,x in enumerate(joints):
        bridge.light('Tajamar',(x,-2.281,.179),2.981,.253,'ffba6b',(x,-.918,1.971))
        for s in (-1,1):
            d = s*(width*.5-.088)
            bridge.box(x,d,deck(x)+.157,.193,.244,.317,'Carving')
            bridge.box(x,d,deck(x)+.313,.23,.266,.04,'Moulding')
            if j==7 and s==1:
                continue
            lamp(bridge.child(x,d,deck(x)+.327),.456,False,s<0)
    for i in range(33):
        x = rng.uniform(.317,length-.541)
        d = rng.uniform(-.544,.437)
        visitor(bridge.child(x,d,deck(x),rng.choice((-1,1))*rng.uniform(65.,113.)),rng,.283)
        if i%3==1:
            visitor(bridge.child(x+.06,d+.164,deck(x),-99.),rng,.267)


def riverfront():
    def plaza(i,j):
        x = i*.667-55.
        d = j*(34.713-origin[1]-x*sn)/(49.*cs)
        return xyz(*world(x,d),high)
    grid_mesh('Road bed',184,49,plaza,'Pavement')
    f = city.child(name='Ronda de Isasa')
    f.box(6.,.117,high*.5-.13,122.,.353,high+.26,'Muralla')
    f.box(6.,-.043,.081,122.,.331,.331,'Toes')
    f.box(6.,-.062,high-.054,122.,.199,.116,'Cornice')
    for x,w in ((-36.151,30.57),(-10.013,17.17),(34.417,65.617)):
        f.box(x,.053,high+.107,w,.264,.231,'Muralla')
        f.box(x,.053,high+.239,w,.297,.064,'Limestone')
    # The sill extends just into the plaza at the splayed bridgehead.
    paver(bridge,-.431,.0,high+.003,1.187,width,'Pavement')


def puerta():
    """The Doric pairs frame a square passage below a broken curved pediment."""
    f = bridge.child(-2.207,.0,high,74.817,name='Puerta del Puente')
    for s in (-1,1):
        f.box(1.164*s,.0,.946,1.061,.747,1.892,'Jambs')
        f.box(1.164*s,.0,.079,1.147,.921,.159,'Carving')
        for side in (-1,1):
            foot = f.child(1.164*s,.421*side,.0,180. if side>0 else .0)
            for i in range(4):
                foot.box(.0,.0,.111+i*.104,1.106,.228,.098,'Sandstone')
            foot.box(.0,.0,.49,1.137,.249,.083,'Carved stone')
            for offset in (-.291,.291):
                col = foot.child(offset,-.04,.53)
                column(col,1.337,.127,'Carved stone',False)
                for j in range(6):
                    a = j*pi*.167-.5*pi
                    col.tube(radial(.126,a,.149),radial(.101,a,1.231),.013,'Carving',n=4)
            panel(foot,.0,.037,.916,.259,.413,'Carving')
            panel(foot,.0,.026,.916,.224,.369,'Moulding')
            foot.lump(.0,-.014,1.367,.113,.056,.126,'Carved stone',n=8)
            foot.box(.0,-.047,1.52,.317,.193,.059,'Cornice')
    f.box(.0,.0,1.661,1.267,.746,.443,'Jambs')
    for s in (-1,1):
        d = s*.39-.039
        for i in range(-4,5):
            f.prism([((i-.467)*.134,1.452),((i+.467)*.134,1.452),
                     ((i+.467)*.154,1.859),((i-.467)*.154,1.859)],
                    d,.071,'Cornice' if i else 'Moulding')
    for z,w,b,h,mat in ((1.887,3.554,1.276,.119,'Moulding'),
                        (2.041,3.429,1.183,.213,'Carving'),
                        (2.179,3.628,1.347,.11,'Carved stone'),
                        (2.291,3.473,1.191,.142,'Jambs')):
        f.box(.0,.0,z,w,b,h,mat)
    for s in (-1,1):
        g = f.child(.0,.594*s,.0,180. if s>0 else .0)
        for i in range(-9,10):
            g.box(i*.174,.0,2.063,.071,.074,.147,'Moulding')
        panel(g,.0,-.013,2.282,1.463,.197,'Shadow')
        g.box(.0,-.047,2.277,1.297,.019,.067,'Sandstone')
        for t in (-1,1):
            g.line([(.796*cos(pi*j/22.)*t,.0,2.364+.437*sin(pi*j/22.))
                    for j in range(9)],.057,'Moulding',n=7)
        g.lump(.0,-.05,2.589,.261,.126,.283,'Relief',n=8,bands=4)
        g.lump(.0,-.143,2.58,.159,.079,.219,'Carving',n=8,bands=3)
        g.box(.0,-.227,2.58,.207,.029,.056,'Carved stone')
        g.box(.0,-.227,2.58,.053,.031,.317,'Carved stone')
        g.lump(.0,-.097,2.881,.134,.137,.093,'Carved stone',n=8,bands=3)
        for t in (-1,1):
            g.light('Hernán Ruiz',(-1.161*t,-.801,.157),8.397,.361,'ffbd6e',
                    (-1.137*t,.0,1.864))
    f.box(.0,.0,2.477,.651,1.219,.251,'Jambs')
    f.box(.0,.0,2.628,.501,1.187,.146,'Moulding')


def triunfo():
    f = city.child(-4.727,1.191,high,name='Triunfo de San Rafael')
    f.box(.0,.0,.194,1.093,1.039,.387,'Muralla')
    f.box(.0,.0,.423,1.219,1.137,.111,'Cornice')
    rng = Random(4138)
    for i in range(18):
        a = 2*pi*i/18.
        x,d,z = radial(rng.uniform(.256,.369),a,.57)
        f.lump(x,d,z,.191,.199,rng.uniform(.121,.317),'Old stone',rng,n=6)
    profile(f,[(.417,.417),(.691,.476),(.981,.369),(1.061,.436),
               (1.389,.269),(1.437,.349),(1.591,.349)],'Sandstone',10)
    column(f.child(z=1.537),1.236,.151)
    f.box(.0,.0,2.78,.453,.483,.106,'Cornice')
    rafael(f.child(z=2.831),.567)
    for i in range(3):
        g = spoke(f,.379,(i-1)*.639,1.001)
        figure(g,.457,'Pale courses')
    f.light('Santos',(.617,-.76,.193),11.17,.293,'ffad51',(.0,.0,2.461))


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


def balustrade(f,w,h=.304,count=11,stone='Cornice'):
    f.box(.0,.0,.034,w+.023,.144,.071,stone)
    f.box(.0,.0,h-.021,w+.046,.161,.054,'Carved stone')
    for i in range(count):
        x = w*((i+.5)/count-.5)
        f.tube((x,.0,.04),(x,.0,h*.531),.032,stone,.049,n=5)
        f.tube((x,.0,h*.516),(x,.0,h-.033),.049,stone,.021,n=5)


def orb(f,s=1.):
    f.box(.0,.0,.087*s,.174*s,.179*s,.187*s,'Cornice')
    f.tube((.0,.0,.173*s),(.0,.0,.371*s),.061*s,'Carving',.037*s,7)
    f.lump(.0,.0,.391*s,.067*s,.067*s,.081*s,'Bronze',n=6,bands=3)
    f.tube((.0,.0,.401*s),(.0,.0,.537*s),.027*s,'Gilt',.0,6)


def campanario():
    f = city.child(4.081,14.863,high+.133,name='Torre Campanario')
    f.box(.0,.0,.043,1.873,1.879,.467,'Muralla')
    f.box(.0,.0,1.913,1.769,1.769,3.913,'Catedral')
    for z,w,h,mat in ((.486,1.897,.173,'Carving'),(1.574,1.929,.107,'Moulding'),
                      (1.631,2.036,.046,'Cornice'),(3.586,1.849,.107,'Carving'),
                      (3.711,1.989,.137,'Moulding'),(3.809,2.139,.086,'Carved stone'),
                      (5.134,1.971,.117,'Carving'),(5.229,2.079,.097,'Carved stone'),
                      (5.299,2.149,.057,'Cornice'),(6.131,1.131,.071,'Cornice'),
                      (6.181,1.237,.051,'Moulding')):
        f.box(.0,.0,z,w,w,h,mat)
    for j in range(4):
        a = pi*.5*j
        g = spoke(f,.887,a)
        for s in (-1,1):
            g.box(.783*s,.0,2.451,.159,.086,2.167,'Jambs')
            g.box(.344*s,.0,2.451,.079,.059,2.167,'Carving')
            g.box(.784*s,-.031,3.433,.231,.167,.097,'Moulding')
        for z in (1.831,2.897):
            win = g.child(z=z)
            arch(win,.339,.356,.177,.071,'Moulding','Hollow')
            win.box(.0,-.033,-.014,.527,.089,.083,'Cornice')
            win.box(.0,-.043,.173,.033,.071,.396,'Buff')
        g.box(.0,-.083,2.536,.643,.297,.059,'Carving')
        balustrade(g.child(d=-.199,z=2.561),.613,.167,4)
        # Three bays of the serliana. The smaller bells hang in square openings.
        front = spoke(f,.937,a,3.847)
        spandrel(front,.617,.786,.309,.156,'Catedral',n=10,lintel=.193)
        arch(front,.617,.786,.309,.051,'Moulding',n=10)
        campana(front.child(.0,.089,.563),.244)
        for s in (-1,1):
            front.box(.373*s,.081,.629,.129,.154,1.26,'Catedral')
            front.box(.847*s,.084,.629,.197,.191,1.261,'Jambs')
            front.box(.574*s,.087,1.017,.387,.171,.479,'Mezquita')
            front.box(.596*s,.0,.814,.493,.147,.083,'Cornice')
            column(front.child(.386*s,-.031),.847,.063,'Catedral',False)
            column(front.child(.841*s,-.039),1.203,.067,'Moulding',False)
            campana(front.child(.594*s,.096,.431),.111)
            front.box(.594*s,-.041,1.021,.201,.056,.243,'Buff')
            front.box(.594*s,-.067,1.023,.13,.039,.178,'Cornice')
        front.box(.0,.0,1.203,1.957,.189,.051,'Moulding')
        balustrade(spoke(f,.979,a,5.311),1.891,.219,13)
        orb(front.child(x=-.942,z=1.469))
        upper = spoke(f,.517,a,5.321)
        spandrel(upper,.493,.423,.246,.141,'Catedral',lintel=.11)
        arch(upper,.493,.423,.246,.044,'Cornice')
        for s in (-1,1):
            upper.box(.387*s,.063,.396,.279,.164,.793,'Mezquita')
            column(upper.child(.379*s,-.033),.719,.06,'Moulding',False)
        campana(upper.child(.0,.086,.334),.173)
        orb(upper.child(-.467,.0,.866),.644)
        g.light('Campanas',(.0,-.954,3.317),14.871,.371,'ffbf6b',(.0,.0,4.644))
    profile(f,[(6.179,.494),(6.273,.481),(6.351,.423),(6.441,.311),
               (6.506,.171),(6.578,.139)],'Carving',14)
    profile(f,[(6.547,.187),(6.624,.197),(6.733,.119),(6.803,.151),
               (6.879,.17)],'Carved stone',10,closed=True)
    rafael(f.child(z=6.85),.526)
    f.light('Minarete',(-1.014,-1.241,1.271),8.369,.343,'ffc979',(.0,-.466,3.8))
    f.light('Custodio',(-.651,-1.137,5.637),16.661,.344,'ffcc78',(.0,.0,6.813))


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


def crucero():
    f = city.child(10.837,9.121,high,name='Capilla Mayor')
    # Choir, high chapel and transept rest on the lower tiled hall.
    g = f.child(-1.77)
    g.box(.0,.0,2.487,8.591,2.327,3.433,'Catedral')
    g.box(.0,.0,3.991,8.774,2.497,.139,'Cornice')
    pantiles(g.child(z=4.136),8.894,2.587,.543,'Dark tile',True)
    for s in (-1,1):
        side = g.child(d=1.169*s,z=1.631,turn=180. if s>0 else .0)
        for j in range(10):
            x = (j-4.5)*.841
            side.box(x-.421,.0,1.127,.176,.537,2.269,'Mezquita')
            side.box(x-.421,-.031,2.257,.216,.567,.077,'Cornice')
            side.box(x-.421,-.146,1.297,.239,.407,.113,'Carving')
            if abs(s*x+1.77)<1.16:
                continue
            window = side.child(x,-.01,.847)
            arched_pane(window,.373,1.096,vitrail[5 if j in (1,5,8) else 2])
            arch(side.child(x,-.019,.273),.68,1.571,.331,.059,'Moulding',n=10)
    # Broad buttresses surround the crossing and terminate in little pyramids.
    f.box(.0,.0,2.614,2.093,5.077,2.986,'Mezquita')
    pantiles(f.child(z=4.029,turn=90.),5.247,2.264,.513,'Sienna')
    for s in (-1,1):
        face = f.child(d=s*2.549,turn=180. if s>0 else .0)
        pediment(face.child(z=4.014),2.143,.513,'Mezquita','Cornice')
        oculus(face.child(z=3.529),.219,.223,vitrail[2])
        for i in (-1,0,1):
            arched_pane(face.child(x=.361*i,z=2.274),.217,.827,vitrail[2 if i else 0])
        for t in (-1,1):
            butt = face.child(x=.937*t)
            butt.box(.0,.0,2.934,.377,.537,2.217,'Catedral')
            butt.box(.0,.0,4.047,.433,.601,.114,'Cornice')
            hip(butt.child(z=4.117),.479,.667,.317,'Dark tile')
            orb(butt.child(z=4.297),.591)
        face.light('Capilla',(.0,-1.496,2.291),12.679,.349,'ffbb74',(.0,.0,3.426))
    # Eight-sided lantern. Its ribbed lead cap gives a second, lower silhouette.
    for z,h,r,mat in ((4.19,.627,1.301,'Mezquita'),(4.536,.107,1.367,'Moulding'),
                      (4.894,.637,1.227,'Catedral'),(5.197,.117,1.281,'Carving'),
                      (5.263,.063,1.391,'Cornice')):
        profile(f,[(z-.5*h,r),(z+.5*h,r)],mat,8,pi/8.,closed=True)
    profile(f,[(5.291,1.363),(5.593,.719),(5.764,.119)],'Slate',8,pi/8.)
    for j in range(8):
        a = j*pi*.25
        window = spoke(f,1.137,a,4.627)
        arched_pane(window,.261,.417,vitrail[2 if j%3 else 0],detail=False)
        for s in (-1,1):
            window.box(.387*s,.0,.256,.081,.137,.537,'Cornice')
        f.line([radial(r,a+pi*.125,z) for r,z in ((1.369,5.29),(.719,5.59),(.119,5.764))],
               .027,'Tin',n=5)
    finial(f.child(z=5.757),.091,.591)
    f.light('Crucero',(-.843,-1.981,4.771),8.121,.297,'ffc972',(.0,.0,5.29))
    g.light('Coro',(-2.126,-2.619,2.467),22.891,.707,'ffbd70',(-2.231,.0,3.8))


def gate(f,w):
    """Striped horseshoe arch with a recessed timber door and carved alfiz."""
    f.box(.0,.0,.831,w,.247,1.667,'Catedral')
    f.box(.0,.0,1.691,w+.103,.346,.081,'Cornice')
    h,r = .827,w*.307
    atlas = [(-.831*r,.0),(.831*r,.0)]
    for j in range(15):
        a = (j/14.-.5)*3.997
        atlas.append((r*sin(a),h+r*cos(a)))
        if j:
            p,q = a-3.997/14.,a
            stones = [(R*sin(A),h+R*cos(A)) for R,A in
                      ((r,p),(r,q),(r+.121,q),(r+.121,p))]
            f.prism(stones,-.187,.059,'Maroon' if j%2==0 else 'Carved stone')
    f.face([(x,-.129,z) for x,z in atlas],'Hollow')
    panel(f,.0,-.136,.367,1.583*r,.733,'Walnut')
    f.box(.0,-.166,.347,.041,.027,.691,'Bronze')
    for s in (-1,1):
        f.box(.387*w*s,-.141,.767,.087,.136,1.534,'Carving')
        f.box(.297*w*s,-.141,.353,.078,.113,.713,'Moulding')
        f.lump(.09*s,-.191,.443,.027,.016,.027,'Gilt',n=7)
    f.box(.0,-.139,1.376,.85*w,.121,.087,'Carving')
    for i in range(5):
        arch(f.child(.157*w*(i-2),-.126,1.439),.127*w,.086,.071,.029,
             'Moulding','Shadow',n=6)


def almena(f,scale=.227):
    outline = [(-.5,.0),(.5,.0),(.5,.491),(.298,.491),(.298,.769),(.0,1.071),
               (-.298,.769),(-.298,.491),(-.5,.491)]
    f.prism([(x*scale,z*scale) for x,z in outline],-.389*scale,.778*scale,'Catedral')


def mezquita():
    f = city.child(9.684,8.635,high+.063,name='Mezquita')
    w = .839
    f.box(.0,.0,.019,19*w+.154,7.879,.229,'Muralla')
    f.box(.0,.0,.846,19*w,7.617,1.717,'Mezquita')
    for i in range(19):
        tone = ('Dark tile','Sienna','Russet tile','Sienna')[i%4]
        g = f.child(w*(i-9),.0,1.73,90.)
        hip(g,7.671,w+.003,.317,tone,.281)
        g.tube((-3.573,.0,.317),(3.573,.0,.317),.039,'Clay',n=5)
        for side in (-1,1):
            g.tube((-3.816,w*.49*side,.013),(-3.535,.0,.317),.036,'Sienna',n=5)
    wall = f.child(d=-3.813)
    wall.box(.0,-.023,.111,19*w+.109,.356,.233,'Muralla')
    wall.box(.0,-.021,1.727,19*w+.07,.224,.107,'Moulding')
    for i in range(20):
        g = wall.child(w*(i-9.5))
        g.box(.0,-.107,.867,.264,.409,1.739,'Catedral')
        g.box(.0,-.117,1.737,.297,.481,.117,'Cornice')
        g.box(.0,-.199,.359,.314,.331,.734,'Muralla')
        almena(g.child(d=-.141,z=1.789))
        if i==19:
            break
        win = g.child(w*.5,-.019,.651)
        arch(win,.286,.379,.159,.073,'Carving','Shadow',n=8)
        arch(win.child(d=-.019,z=.021),.147,.287,.117,.031,'Moulding','Arch shade',n=8)
        for j in (1,2):
            almena(g.child(j*w/3.,-.043,1.779),.181)
    for j in (2,6,13,17):
        g = wall.child(w*(j-9.5),-.387)
        gate(g,1.529)
        g.light('Quibla',(.0,-.857,.153),9.731,.243,'ffbd67',(.0,.0,1.31))
    for s in (-1,1):
        g = f.child(s*.5*19*w,.0,.0,90.*s)
        g.box(.0,-.013,1.74,7.653,.231,.091,'Cornice')
        for i in range(9):
            g.box(.0-3.731+.932*i,-.037,.873,.29,.347,1.746,'Catedral')
            almena(g.child(.0-3.731+.932*i,-.039,1.786))
        gate(g.child(d=-.261),1.481)
    # Smaller tiled cupolas on the qibla side.
    for x,r,z in ((-3.313,.593,1.98),(-1.871,.714,2.113),(-.433,.596,1.98),
                  (5.183,.789,2.013)):
        g = f.child(x,-3.037,z)
        profile(g,[(-.331,r),(.197,r),(.216,r*1.083),(.281,r*1.083)],'Catedral',8,pi/8.)
        profile(g,[(.277,r*1.113),(.727,.079)],'Dark tile',8,pi/8.)
        for j in range(8):
            g.tube(radial(r*1.113,(j+.5)*pi/4.,.291),(.0,.0,.781),.031,'Sienna',n=5)
            arch(spoke(g,r*.927,j*pi*.25,-.053),.124,.133,.071,.031,
                 'Cornice','Arch shade',n=4)
        g.lump(.0,.0,.77,.071,.071,.113,'Gilt',n=6)


def elevation(py,d):
    """Convert a desired skyline elevation into the level of the distant land."""
    return target+(py*(distance+d*cos(angle))-focus*d*sin(angle))/(
        focus*cos(angle)+py*sin(angle))


def sierra():
    """Low folded ridges and olive groves above the old town."""
    for i,name,base,tone,d,py in (
            (0,'Olivares','8d9551','384438',89.,4.267),
            (1,'Las Ermitas','747861','344349',132.,4.786),
            (2,'Sierra Morena','8087a3','464259',184.,5.417)):
        surface(name,base,.861,texture=(tone,(.736,1.692,1.209),.091))
        haze([name],11.,d+11.,.431+.101*i)
        def fold(a,b):
            u = (a/611.-.5)*72.
            t = 1.-b/24.
            depth = d-34.87*t+1.473*sin(u*.31+2.718*t)
            w = u+1.073*t+.837*cos(3.17*t+u*.401)
            swell = .519*sin(w*.413+i*2.173)+.371*cos(.817*w-1.715*i)
            rock = noise.fractal((w*.637,2.411*t,4.227*i),.714,2.23,4)
            crown = noise.noise((w*8.792,5.113*t,5.627*i))
            highlands = .796*exp(-((w-13.717+i*1.923)*.191)**2)
            highlands += .657*exp(-((w+15.461+i*1.217)*.183)**2)
            dip = exp(-((u+3.723)*.167)**2)
            level = py+highlands-1.632*dip+swell*(1.-.611*dip)+.326*rock+.108*crown
            z = elevation(level-2.371*t-2.711*t*t,depth)
            x = u*(distance+depth*cos(angle)-(z-target)*sin(angle))/focus
            return xyz(x,depth,z)
        ridge = grid_mesh('Valley • %s'%name,611,24,fold,name)
        ridge.visible_shadow = ridge.visible_diffuse = ridge.visible_glossy = False


def grade(x,d):
    u = x*focus/(distance+d*cos(angle))
    t = min(1.,max(.0,(d-34.48)/11.47))
    py = 2.361+.397*sin(.216*u+.237*d)-.531*exp(-((u+3.381)*.119)**2)
    scatter = .127*sin(x*.639+d*.373)+.164*cos(x*.683-d*.591)
    return (high-.02)*(1.-t)+t*(elevation(py,d)+scatter)


def mirador():
    rng = Random(7104)
    def foothills(i,j):
        x,d = (i-89)*.863,34.477+.746*j
        return xyz(x,d,grade(x,d))
    grid_mesh('Valley • Santa Marina',178,87,foothills,'Olivares')
    slopes = Frame('Valley • Huerta de la Reina')
    for row in range(10):
        dist = 36.317+3.946*row
        town = District('Valley • Viana %d'%row,1439+row,.286+.048*row)
        x = -59.137+rng.uniform(-1.813,.281)
        while x<58.:
            w,b = rng.uniform(1.397,3.144),rng.uniform(1.147,2.231)
            u,d = x+.5*w,dist+rng.uniform(-.411,.371)
            gap = rng.uniform(.247,.419+.267*row)
            x += w+gap
            z = grade(u,d)-.639
            h = rng.uniform(1.431,2.641)-.069*row
            style = rng.choice(('flat','hip','flat','gable','hip'))
            wall = rng.choice(('cream','sandstone','ochre','rose','white','white','white'))
            roof = rng.choice(('tile','redtile','tile','zinc','tile'))
            town.house(u,d,z,w,b,h,3,wall,roof,rng.uniform(-.431,.471),
                       style=style,rise=rng.uniform(.207,.369),bays=max(3,round(w*1.57)),
                       chimneys=rng.randint(0,1),dormers=False)
            if rng.random()<.64:
                p = slopes.child(x-gap*.5,d,grade(x,d)-.211)
                if rng.random()<.46:
                    p.lump(.0,.0,.867,.281,.269,1.396,'Citrus leaf 1',rng,n=5)
                else:
                    for k in range(4):
                        a = k*2.399
                        r = rng.uniform(.296,.757)
                        p.lump(.536*cos(a),.561*sin(a),1.613-.214*k,r,.913*r,r*1.216,
                               'Mulberry leaf %d'%rng.randint(1,5),rng,n=5)
        if row in (1,4):
            for u in (-31.713,-17.631,13.71,26.147):
                x = u+rng.uniform(-3.717,3.984)
                town.lantern(x,dist,grade(x,dist)-.577,3.713,.861,'cream','tile',dome=row==4)


def juderia():
    rng = Random(1027)
    town = District('San Basilio',1298,.109)
    riverside = District('Ribera',1747,.051)
    for row in range(13):
        v = 2.164+2.756*row
        if row==0:
            blocks = ((-36.,-10.119),(24.336,52.))
        elif row<=2:
            blocks = ((-36.,-6.937),(22.217,52.))
        elif row<=5:
            blocks = ((-36.,.836),(18.519,52.))
        else:
            blocks = ((-36.,52.),)
        for x,stop in blocks:
            while x<stop:
                w,b = min(stop-x,rng.uniform(1.863,3.013)),rng.uniform(1.579,2.037)
                if w<1.26:
                    break
                u,d = x+w*.5,v+rng.uniform(-.163,.153)
                x += w+rng.uniform(.119,.311)
                wx,wd = world(u,d)
                if not -43.<wx<43. or wd+(w*sn+b*cs)*.563>34.699:
                    continue
                h = rng.uniform(1.674,2.879)+min(.413,.061*row)
                if row>=4:
                    h -= .627*exp(-((wx+1.39)*.071)**2)
                wall = rng.choice(('white','cream','ochre','sandstone','white','white','rose'))
                roof = rng.choice(('redtile','tile','tile','tile'))
                style = rng.choice(('hip','flat','gable','hip','flat'))
                rise = rng.uniform(.197,.387)
                bays = max(3,round(w*1.574))
                tilt = radians(turn)+rng.uniform(-.039,.024)
                block = riverside if row<=2 else town
                block.house(wx,wd,high-.043,w,b,h,3,wall,roof,tilt,style=style,
                            rise=rise,bays=bays,chimneys=rng.randint(0,2))
                if row==0 or (row==1 and -12.<u<25.):
                    g = Frame('Persianas',wx,wd,high-.043,tilt*180./pi).child(d=-.5*b-.027)
                    wood = rng.choice(('Green shutters','Walnut','Old copper','Blue grey'))
                    for j in range(bays):
                        pane = g.child(x=(j+.5)*w/bays-.5*w)
                        for k in (1,2):
                            for s in (-1,1):
                                pane.box(.286*w/bays*s,.0,h*(k+.471)/3.,
                                         .168*w/bays,.069,.197*h,wood)
                            pane.box(.0,.0,h*(k+.141)/3.,.713*w/bays,.194,.041,'Limestone')
                        if j%2==0:
                            pane.face([(-.303,-.341,.513),(.303,-.341,.513),
                                       (.303,.0,.692),(-.303,.0,.692)],'Butter')


def horizon():
    sierra()
    mirador()
    juderia()


def rail(f,w,h,n,mat='Cast iron',cap=None):
    for i in range(n+1):
        u = w*(i/n-.5)
        f.box(u,.0,.5*h,.019,.019,h,mat)
    for z in (.231*h,h):
        f.box(.0,.0,z,w+.019,.023,.023,(cap or mat) if z==h else mat)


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


def olivo(f,h,rng,lush=True):
    """Cropped clusters of olive leaves, open below the canopy."""
    main = rng.uniform(-.066,.079),rng.uniform(-.11,.121),.511*h
    f.tube((.0,.0,-.047),main,.057*h,'Bark',.034*h,n=7)
    branches = f.child(name='Crown clusters • Olivos')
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
    q = f.child(name='Crown clusters • Cipreses')
    for i in range(6):
        z = h*(.314+.117*i)
        w = h*(.099+.031*sin(i*.793)-i*.008)
        q.lump(rng.uniform(-.044,.039),.0,z,w,w,h*.157,'Citrus leaf %d'%(1+i//2),rng,n=7)
    for j in range(39):
        t = rng.uniform(.321,.951)
        w = h*(.096+.041*sin(t*5.731))
        q.lump(*radial(w,j*2.399,h*t),w*.43,w*.47,w*.827,
               'Citrus leaf %d'%rng.randint(0,4),rng,n=5,bands=2)


def naranjo(f,h,rng,fruit=True,box=True,lush=True):
    """A loose umbrella of citrus cut through with bright individual fruits."""
    if box:
        f.box(.0,.0,.126,.553,.549,.237,'Sienna')
        f.box(.0,.0,.246,.583,.587,.057,'Clay')
        f.box(.0,.0,.284,.493,.468,.036,'Pitch')
        f.box(.0,.0,.046,.596,.597,.049,'Cedar')
    x,d = rng.uniform(-.091,.061),rng.uniform(-.077,.137)
    trunk = (x,d,h*.467)
    f.tube((.0,.0,.013),trunk,.041*h,'Bark',.029*h,n=7)
    crown = f.child(x,d,h*.756,name='Crown clusters • Naranjos')
    # Street trees are clipped narrower than the oranges in the plazas.
    span = rng.uniform(.326,.429)*h*(.693 if not (lush or fruit) else 1.)
    family = 'Citrus' if fruit else 'Mulberry'
    crown.lump(.0,.0,.0,span*.78,span*.69,span*.741,family+' leaf 1',rng,n=7)
    n = 14 if lush else 9
    for j in range(n):
        a = 2.399*j
        dz = rng.uniform(.486,.673)-1.066*j/n
        r = span*(.347+.411*cos(dz*2.387)+rng.uniform(-.081,.117))
        b = span*rng.uniform(.33,.537)
        p = (r*cos(a),r*sin(a),span*dz)
        if j>n-6:
            f.tube(trunk,(x+p[0],d+p[1],h*.756+p[2]),.024*h,'Trunk',.011*h,n=5)
        c = min(6,max(0,int(2.81+2.919*dz)+rng.randint(-1,1)))
        crown.lump(*p,b,b*.949,b*rng.uniform(.823,1.147),family+' leaf %d'%c,rng,n=6)
        for k in range(12 if lush else 3):
            q = rng.uniform(-.537,.547)*pi
            u = a+2.413*k
            tip = p[0]+b*cos(u)*cos(q),p[1]+b*sin(u)*cos(q),p[2]+b*sin(q)
            mat = family+' leaf %d'%min(6,c+rng.randint(-1 if c else 0,2))
            if lush or k==1:
                leaf(crown,tip,.107,.041,u,rng.uniform(-.113,.114),mat)
            if fruit and k<4 and rng.random()<.49:
                tone = rng.choice(('Tangerine glaze','Marmalade','Orange'))
                size = rng.uniform(.033,.056)
                crown.lump(*tip,size,size*.98,size*1.122,tone,n=6,bands=2)
            elif lush and k%4==3:
                crown.lump(*tip,.114,.134,.117,mat,rng,n=5,bands=2)



def buganvilla(f,rng,h):
    g = f.child(name='Crown clusters • Buganvilla')
    cant = rng.uniform(-.407,.381)
    spread = rng.uniform(.633,1.391)
    for i in range(5):
        x0,d0,z0 = (.0,.019,.0)
        x = (i-2)*rng.uniform(.43,.59)*spread
        for j in range(9):
            u = j/8.
            a = x*(u*u*1.378-.378*u)+.111*sin(.891*j)+cant*u
            d = -.103-.067*cos(i*.596+j)
            z = (.37+.69*sin(.317*u*pi)+.113*sin(3.973*u+i))*h*u
            g.tube((x0,d0,z0),(a,d,z),.021,'Bark',.014,n=5)
            x0,d0,z0 = a,d,z
            if j<2:
                continue
            mat = 'Citrus leaf %d'%rng.randint(1,4)
            g.lump(a,d,z,.199,.183,.174,mat,rng,n=6,bands=3)
            for k in range(8):
                r = rng.uniform(.131,.211)
                angle = rng.uniform(.07,pi-.11)
                p = a+cos(angle)*r,d-sin(angle)*r,z+rng.uniform(-.11,.16)
                if k<4 and j>3:
                    bloom = 'Bougainvillea light' if rng.random()<.29 else 'Bougainvillea'
                    g.lump(*p,.067,.079,.049,bloom,rng,n=6,bands=2)
                else:
                    leaf(g,p,.113,.05,angle+pi,rng.uniform(-.119,.107),mat)


def loggia(f,n,w,h,mat):
    pitch = w/n
    rise = pitch*.409
    head = h-rise-.177
    for i in range(n):
        g = f.child((i+.5)*pitch-.5*w)
        spandrel(g,pitch,head,rise,.143,mat,n=8,lintel=.188)
        arch(g,pitch,head,rise,.044,'Cornice',n=8)
        column(g.child(-.5*pitch,.069),head+.079,.069,'Pale courses',False)
        g.box(.0,.07,h-.026,pitch,.204,.081,'Carving')
    column(f.child(.5*w,.069),head+.079,.069,'Pale courses',False)


def palacio():
    """A walled patio and cloister on the west side of the square."""
    rng = Random(3149)
    f = city.child(-3.419,6.061,high,name='San Basilio')
    f.box(.0,.0,1.079,5.591,2.986,2.263,'Jambs')
    pantiles(f.child(z=2.231),5.831,3.227,.619,'Russet tile',True)
    g = f.child(d=-1.497)
    for j in range(7):
        x = (j-3)*.743
        arched_pane(g.child(x,.0,1.319),.287,.627,pane(rng,True),detail=False)
        arched_pane(g.child(x,.0,.104),.377,.793,pane(rng),detail=False)
    g.box(.0,-.263,1.117,5.633,.677,.083,'Buff')
    loggia(g.child(d=-.663),7,5.317,1.113,'Jambs')
    rail(g.child(d=-.549,z=1.157),5.313,.231,36)
    g.light('Patio',(1.011,-.311,.384),2.67,.271,'ffa83d',(1.141,-.469,1.423))
    tower = f.child(-2.181,.611)
    tower.box(.0,.0,2.856,1.24,1.359,2.096,'Catedral')
    for j in range(4):
        side = spoke(tower,.679 if j%2==0 else .625,j*pi*.5,2.966)
        for s in (-1,1):
            arch(side.child(.17*s),.237,.511,.127,.054,'Cornice',pane(rng))
    pantiles(tower.child(z=3.867),1.573,1.684,.541,'Dark tile')
    tower.lump(.0,.0,4.414,.074,.069,.117,'Cast brass',n=6)
    buganvilla(g.child(x=-2.379,d=-.644),rng,2.053)


def posada():
    rng = Random(8197)
    f = city.child(20.051,4.627,high,-5.143,name='Posada')
    f.box(.0,.0,1.411,3.276,3.143,2.891,'White lime')
    f.box(.0,.0,.131,3.277,3.154,.261,'Albero')
    f.box(.0,.0,1.183,3.383,3.271,.114,'Albero')
    f.box(.0,.0,2.013,3.357,3.226,.049,'Ochre wash')
    pantiles(f.child(z=2.873),3.573,3.398,.519,'Dark tile',True)
    for s in (-1,1):
        f.box(.931*s,.184,3.443,.28,.311,.763,'White lime')
        f.box(.931*s,.184,3.8,.364,.417,.097,'Clay')
    for i in (0,3,1):
        g = spoke(f,1.639 if i else 1.577,i*pi*.5)
        for j in range(4):
            x = (j-1.5)*.757
            arched_pane(g.child(x,-.009,.123),.517,.826,pane(rng,True),'Albero',detail=False)
            for k in (1,2):
                p = g.child(x,-.016,.487+.797*k)
                p.box(.0,.0,.283,.439,.041,.613,'Albero')
                panel(p,.0,-.027,.28,.353,.531,pane(rng))
                p.box(.0,-.047,.276,.026,.033,.561,'White paint')
                p.box(.0,-.089,.0,.536,.224,.047,'Limestone')
                for side in (-1,1):
                    p.box(.279*side,-.033,.267,.131,.061,.579,'Green shutters')
                if i==0:
                    rail(p.child(d=-.174,z=.013),.531,.203,4)
        if i==1:
            continue
        loggia(g.child(d=-.767),4,3.249,1.021,'White lime')
        g.box(.0,-.428,1.077,3.457,.837,.13,'Albero')
        rail(g.child(d=-.754,z=1.137),3.323,.223,27)
        g.light('Mesón',(.933,-.363,.617),1.441,.367,'ffb049')
        buganvilla(g.child(x=-1.261,d=-.741),rng,2.484)


def patio():
    f = city.child(9.684,14.493,high,name='Patio de los Naranjos')
    rng = Random(7618)
    for s in (-1,1):
        g = f.child(x=s*7.706,d=.077,turn=90.*s)
        g.box(.0,.0,.786,4.217,.677,1.591,'Mezquita')
        pantiles(g.child(z=1.596),4.317,.77,.216,'Sienna')
    for x,w in ((-6.986,.776),(1.397,11.967)):
        g = f.child(x,1.533)
        g.box(.0,.0,.789,w,.791,1.604,'Mezquita')
        pantiles(g.child(z=1.614),w+.118,.879,.268,'Dark tile')
    for row in range(2):
        z = -.171+1.077*row
        for j in range(9):
            x = (j-4)*1.407
            if j==0 or j in (3,4):
                continue
            naranjo(f.child(x,z),rng.uniform(.916,1.327),rng,True,False,False)
    for x,d,h in ((-6.861,-.973,3.427),(-6.977,.427,3.916),(6.731,.221,4.013)):
        cypress(f.child(x,d),h,rng)
    palm(f.child(4.871,-1.037),3.317,rng)
    palm(f.child(-1.437,-.169),2.837,rng)


def paseo():
    rng = Random(10383)
    f = city.child(z=high,name='Ribera del Guadalquivir')
    tiles = f.child(name='Marble tiles • Ronda de Isasa')
    paver(tiles,10.369,.867,.009,16.815,1.346,'Cobble')
    paver(tiles,10.317,2.27,.011,16.631,1.37,'Pale courses')
    for j in range(13):
        x = 2.926+1.261*j
        q = tiles.child(x,2.277,.023,45.)
        paver(q,.0,.0,.0,.71,.71,'Pavement')
        paver(q,.0,.0,.011,.461,.461,'Limestone')
    for x,d,h in ((-9.847,1.617,3.3),(-8.631,2.269,4.017),(-7.997,2.577,2.811),
                  (-6.181,1.769,3.871),(.999,4.091,3.377),(1.492,3.841,2.539),
                  (16.92,3.419,2.947),(18.373,7.831,4.541),(18.047,10.171,3.771),
                  (21.846,1.726,3.681),(22.384,1.418,2.813)):
        cypress(f.child(x,d),h,rng)
    for x,d,h in ((-8.647,1.016,2.341),(-5.817,3.191,3.273),(4.063,1.336,2.367),
                  (12.251,1.321,2.216),(18.896,1.137,2.931),(23.721,2.137,3.149)):
        palm(f.child(x,d),h,rng)
    for x,h in ((-9.047,1.293),(-6.413,1.317),(-3.277,1.24),(1.893,1.337),
                (5.471,1.177),(7.103,1.311),(10.111,1.073),(14.917,1.266),
                (16.217,1.343),(18.037,1.071),(20.933,1.466),(23.083,1.771)):
        naranjo(f.child(x,.723),h,rng)
    for x,h in ((3.957,1.466),(8.717,1.217),(11.747,1.291),(15.311,1.157)):
        olivo(f.child(x,3.317),h,rng)
    for j in range(18):
        x = 1.863+j*1.146
        visitor(f.child(x+rng.uniform(-.247,.317),rng.uniform(1.723,2.777),.023,
                        rng.uniform(-99.,99.)),rng,.243)
    for x in (2.763,6.467,9.281,13.4,17.373,19.513):
        lamp(f.child(x,.317),.753,True)
    for x in (2.789,6.218,9.177,13.615,16.663):
        bench(f.child(x,1.117,.011,180.))
    # The clipped citrus trees in the open square give way to freely growing
    # palms and willows at both ends of the embankment.
    for start,count in ((-33.731,11),(24.73,14)):
        for i in range(count):
            x = start+i*2.193
            g = f.child(x,.437)
            if i%3==0:
                palm(g,rng.uniform(2.611,4.113),rng,False)
            else:
                naranjo(g,rng.uniform(1.583,2.341),rng,False,False,False)
            if i%2:
                lamp(f.child(x+.89,.354),.841,False,False)
    for x,d in ((-8.877,3.366),(-.251,8.771),(-4.459,8.97),(-6.419,8.543),
                (19.723,7.293),(21.174,8.113),(19.371,8.811)):
        olivo(f.child(x,d),rng.uniform(2.51,3.371),rng)
    for x,h in ((-17.871,1.791),(-8.384,2.183),(-7.411,1.686),(2.676,1.741),
                (5.561,2.104),(12.171,2.317),(13.091,1.611),(19.441,1.761),
                (21.467,1.981),(30.881,2.113),(34.871,1.685)):
        buganvilla(city.child(x,-.083,.237),rng,h)
    for x in (-16.337,-6.371,-2.171,16.531,19.373,24.717):
        spot = city.child(x,-1.217,.233)
        spot.light('Muralla',(.0,.0,.0),8.173,.289,'ffad53',(.0,1.216,2.173))


def waterwheel(f):
    """Open timber noria, with staggered braces and vessels between the rims."""
    def point(i,d,r):
        a = pi*i/16.
        return r*cos(a),d,r*sin(a)
    f.tube((.0,-.751,.0),(.0,.713,.0),.136,'Walnut',n=12)
    for s in (-1,1):
        d = .194*s
        f.tube((.0,d-.037,.0),(.0,d+.037,.0),.231,'Cedar',n=12)
        for i in range(32):
            f.beam(point(i,d,1.199),point(i+1,d,1.199),.114,.069,'Cedar')
            f.beam(point(i,d,.987),point(i+1,d,.987),.059,.073,'Walnut')
            if i%2==0:
                f.beam(point(i+2*s,d,.139),point(i,d,1.204),.059,.076,'Mast')
                f.beam(point(i,d,1.16),point(i+2*s,d,.58),.034,.041,'Cedar')
            if s>0:
                continue
            f.beam(point(i,.0,1.113),point(i,.0,1.409),.067,.466,'Walnut')
            f.tube(point(i+.523,.107,1.12),point(i+.417,.113,1.334),.066,'Terracotta',
                   .084,n=6)
    for i in range(8):
        f.beam(point(i*4,.0,.79),point(i*4+4,.0,.79),.049,.061,'Walnut')


def albolafia():
    f = city.child(-12.537,-2.111,name='Molino de la Albolafia')
    z = 1.173
    f.box(.0,.674,.287,4.176,.809,1.187,'Muralla')
    f.box(.0,.673,.051,4.419,1.011,.347,'Toes')
    for s in (-1,1):
        g = f.child(1.784*s)
        g.box(.0,.0,.536,.537,1.747,1.559,'Muralla')
        g.box(.0,.0,.071,.677,1.946,.416,'Toes')
        g.box(.0,.0,1.321,.629,1.819,.137,'Cornice')
        g.box(.0,-.617,1.483,.313,.149,.171,'Pilas')
        g.box(-.734*s,-.531,.964,1.349,.119,.091,'Walnut')
        g.box(-.734*s,-.531,1.291,1.353,.119,.116,'Cedar')
        g.beam((.0,-.537,.171),(-1.513*s,-.537,1.013),.117,.119,'Walnut')
    for j in range(3):
        g = f.child((j-1)*1.23,.434)
        spandrel(g,.894,1.731,.447,.457,'Muralla',n=9,lintel=.291)
        arch(g,.894,1.731,.447,.097,'Sandstone',n=9)
        g.box(-.613,.231,1.319,.339,.511,2.241,'Muralla')
    f.box(1.856,.661,1.319,.373,.511,2.241,'Muralla')
    f.box(.0,.657,2.457,4.031,.591,.173,'Limestone')
    f.box(.0,.417,2.606,4.013,.117,.139,'Carving')
    f.box(.0,-.509,.547,.627,.387,1.123,'Muralla')
    f.box(.0,-.467,1.071,.719,.479,.079,'Limestone')
    f.box(.0,-.583,1.291,.427,.261,.173,'Walnut')
    waterwheel(f.child(z=z))
    f.light('Noria',(-1.177,-1.747,.331),12.615,.467,'ffb260',(.0,.0,1.179))
    # Stepped stone towpath beside the wheel.
    g = f.child(-2.196,1.579)
    for j in range(22):
        top = high-j*.083
        g.box(-4.311+.197*j,.0,.5*top-.119,.201,1.179,top+.233,'Muralla')
        g.box(-4.311+.197*j,.0,top,.219,1.211,.057,'Sandstone')
    g.box(.173,.0,.083,.939,1.46,.469,'Muralla')
    g.box(.173,.0,.341,.961,1.49,.093,'Buff')
    for x in (-4.351,-2.383,-.423):
        z = high-(x+4.311)*.421
        g.box(x,-.576,z,.211,.21,.59,'Cornice')
    g.beam((-4.351,-.576,high+.289),(-.423,-.576,.767),.097,.123,'Walnut')


def southern_shore():
    """Carry the crossing right into the opposite bank beyond the wide frame."""
    z = deck(length)
    f = bridge.child(length+4.,.0,z,name='Campo de la Verdad')
    def edge(x):
        b = min(42.,max(.0,x))
        return -101.773+.719*sin(x*.87)+1.387*sin(x*.37)+.639*b+.0327*b*b
    def surface_level(x,d):
        t = min(1.,max(.0,(edge(x)-d)*.246))
        h = .131*sin(x*.761+d*.37)+.096*cos(x*.31-d*.519)
        return -.37+(2.169+h)*t
    def far_bank(i,j):
        x = (i-86)*.781
        d = -117.+(edge(x)+117.)*j/47.
        return xyz(x,d,surface_level(x,d))
    grid_mesh('Shore turf',172,47,far_bank,'Moss')
    rng = Random(6581)
    margin = Frame('Crown clusters • Margen sur')
    for i in range(284):
        x = rng.uniform(9.714,34.731)
        d = edge(x)-rng.uniform(.411,4.461)
        root = margin.child(x,d,surface_level(x,d)-.114)
        sedge(root,rng,rng.uniform(.447,1.147),rng.choice((None,None,'Lilac','Walnut')),False)
        if i%7==0:
            root.lump(.0,.0,.261,.494,.393,.377,'Citrus leaf %d'%rng.randint(1,5),rng)
    f.box(.0,.0,-1.481,8.673,11.141,2.946,'Muralla')
    f.box(.0,.0,.0,8.831,11.24,.123,'Pavement')
    f.box(-4.191,-3.373,.133,.271,4.337,.243,'Jambs')
    f.box(-4.191,3.373,.133,.271,4.337,.243,'Jambs')
    for s in (-1,1):
        tower = f.child(-.841,1.327*s)
        tower.box(.0,.0,1.647,1.764,1.702,3.343,'Muralla')
        tower.box(.0,.0,3.319,1.911,1.869,.137,'Cornice')
        for j in range(4):
            wall = spoke(tower,.867,j*.5*pi)
            arch(wall.child(z=1.927),.147,.391,.143,.053,'Cornice','Arch shade',n=6)
            for i in range(4):
                wall.box(-.864+.436*i,.0,3.467,.247,.183,.237,'Muralla')
    f.box(.541,.0,1.363,1.817,3.807,2.779,'Jambs')


def heron(f,h,white):
    """Kinked neck, pointed primary feathers and two fine legs at the water's edge."""
    coat = 'White paint' if white else 'Pale blue'
    wing = 'Sail' if white else 'Blue grey'
    for s in (-1,1):
        f.tube((s*.051*h,.121*h*s,-.17*h),(s*.044*h,.0,.477*h),.017*h,
               'Walnut',.023*h,n=5)
    f.lump(.0,.0,.457*h,.131*h,.296*h,.127*h,coat,n=8,bands=4)
    for s in (-1,1):
        f.tube((s*.093*h,-.06*h,.479*h),(s*.061*h,.36*h,.443*h),.089*h,
               wing,.013*h,7)
    n = [(0.,d*h,z*h) for d,z in ((-.177,.441),(-.236,.511),(-.259,.614),
         (-.214,.711),(-.181,.846),(-.21,.911),(-.277,.936))]
    f.line(n,.053*h,coat,n=6)
    f.lump(.0,-.276*h,.933*h,.061*h,.109*h,.057*h,coat,n=7,bands=3)
    f.tube((.0,-.327*h,.917*h),(.0,-.616*h,.872*h),.031*h,'Canary',.004*h,n=5)
    f.tube((-.069*h,-.313*h,.943*h),(.069*h,-.313*h,.943*h),.014*h,'Black paint',n=5)


def sedge(f,rng,h,bloom,detail):
    # Quads folded down their central vein, curving in the direction of flow.
    for i in range(19 if detail else 9):
        a = i*2.399
        k = rng.uniform(.381,.997)
        w = rng.uniform(.034,.081)*h
        mat = 'Mulberry leaf %d'%rng.randint(1,6)
        def section(t):
            r = (.031+t*t*.487)*h*(1.-.426*k)
            x,d = r*cos(a)-.087*h*t*t,r*sin(a)
            z = h*t*(k+.387*(1.-t))-.053
            return x,d,z
        p,q,r = section(.0),section(.533),section(1.)
        a,b = w*cos(a),-w*sin(a)
        left,right = (q[0]+b,q[1]-a,q[2]),(q[0]-b,q[1]+a,q[2])
        f.face([p,right,r],mat)
        f.face([p,r,left],mat)
        if i>2 or not bloom:
            continue
        x,d,z = r
        f.tube(p,(x,d,z+.183*h),.009,'Citrus leaf 4',n=4)
        if bloom=='Walnut':
            f.tube((x,d,z+.116*h),(x,d,z+.373*h),.031,'Walnut',.019,n=5)
        else:
            f.lump(x,d,z+.201*h,.046,.049,.094,bloom,rng,n=5,bands=2)
            f.lump(x-.017,d,z+.284*h,.033,.029,.059,'Carnation',n=5,bands=2)


def shoal(f,rx,rd,rng,kind='rush',cover=.49,detail=True):
    """An alluvial island. Stony upstream nose, grass and oleander on the bar."""
    n = 22
    low = 'Old stone'
    h = min(.243,.137*rx)
    angles = [(i*2.*pi/n,rng.uniform(.826,1.131)) for i in range(n)]
    for u,v,z0,z1,mat in ((1.037,.926,-.183,h*.427,low),(.926,.761,h*.427,h,'Moss')):
        vs = [(r*rx*t*cos(a),r*rd*t*sin(a),z) for t,z in ((u,z0),(v,z1))
              for a,r in angles]
        fs = [(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]
        if mat=='Moss':
            fs.append(tuple(range(n,2*n)))
        f.shape(vs,fs,mat)
    for a,r in angles:
        if rng.random()<.479:
            continue
        radius = rng.uniform(.099,.233)
        x,d = rx*r*cos(a),rd*r*sin(a)
        rock = rng.choice(('Pavement','Old stone','Grey stone','Ash grey','Sandstone'))
        f.lump(x,d,.009,radius*1.467,radius,radius*.936,rock,rng,n=6)
    if kind=='wood':
        for j in range(5):
            t = (j-2)*.314
            htree = cover*rng.uniform(1.337,2.643)
            olivo(f.child(t*rx,.17*rd*cos(j),h-.036),htree,rng,j in (1,3))
    shrubs = f.child(name='Crown clusters • Adelfas')
    for j in range(round(rx*2.71)):
        a = j*2.399
        rr = rng.uniform(.273,.73)
        x,d = rx*rr*cos(a),rd*rr*sin(a)
        k = rng.uniform(.247,.471)*cover
        for m in range(5):
            p = (x+k*.616*cos(m*2.399),d+k*.616*sin(m*2.399),h+k*(.93-.173*m))
            tone = 'Mulberry leaf %d'%rng.randint(1,5)
            shrubs.lump(*p,k,k*.941,k*.891,tone,rng,n=5)
            if m<2 and rng.random()<.487:
                bloom = rng.choice(('Berries','Bougainvillea light','Carnation'))
                for i in range(4):
                    phi = rng.uniform(.0,pi*2.)
                    shrubs.lump(p[0]+k*cos(phi),p[1]+k*sin(phi),p[2]+.173*k,
                                .057,.043,.069,bloom,rng,n=5,bands=2)
    bank = f.child(name='Crown clusters • Carrizos')
    for j in range(int((rx+rd)*(11.76 if detail else 5.417))):
        a = 2.39996*j
        r = rng.uniform(.647,1.129)
        z = h*max(.0,min(1.,(1.-r)*4.067))
        clump = bank.child(r*rx*cos(a),r*rd*sin(a),z-.037)
        c = rng.choice((None,None,None,None,None,'Walnut','Lilac','Carnation'))
        sedge(clump,rng,rng.uniform(.346,.994)*cover,c,detail)


def sotos():
    shore = Frame('Islas del Guadalquivir')
    rng = Random(13736)
    for x,d,rx,rd,k in ((-31.141,-1.211,5.123,1.716,1.713),
                        (-23.387,-.947,2.891,1.154,.921),(-18.043,-1.211,2.351,1.467,.431),
                        (-7.394,-1.491,3.361,1.671,.931),(-3.167,-1.247,1.677,1.583,.619),
                        (7.947,-.99,3.437,1.437,1.019),(14.264,-1.341,3.137,1.361,.846),
                        (20.581,-1.267,3.487,1.597,1.179),(28.71,-1.213,4.341,1.634,1.313),
                        (34.897,-1.417,2.431,1.677,.724),(43.597,-1.114,6.779,2.073,1.973)):
        world_x,world_d = world(x,d)
        g = shore.child(world_x,world_d,.0,turn-3.343)
        shoal(g,rx,rd,rng,'wood' if k>.567 else 'rush',k,False)
    for x,d,orient,rx,rd,k in (
            (-15.76,-12.311,11.,4.116,2.191,.773),(-10.743,-14.021,13.,2.791,1.071,.719),
            (-26.417,-17.911,27.,3.967,1.731,.793),(-12.153,-21.451,-16.,1.477,.839,.583),
            (-6.971,-23.934,-21.,1.17,.863,.597),(-4.961,-21.071,-11.,.917,.537,.424),
            (6.361,-31.437,14.,3.617,1.168,.831),(3.491,-33.416,11.,1.636,.817,.633),
            (19.719,-32.711,14.,3.371,1.606,.713),(22.966,-30.197,13.,1.738,.816,.531),
            (-19.337,-41.481,9.,5.217,2.041,1.216),(-8.837,-47.733,17.,2.813,1.611,.931),
            (-6.046,-46.917,7.,1.246,.731,.371),(-3.064,-42.169,15.,.841,.614,.477),
            (2.713,-59.619,-17.,3.341,1.071,.596),(6.461,-62.137,-29.,2.066,.866,.919),
            (-10.379,-71.317,13.,4.637,2.49,1.176),(-2.659,-79.711,17.,2.431,1.651,1.317)):
        shoal(shore.child(x,d,.0,orient),rx,rd,rng,'rush',k,True)
    for x,d,phi,h in ((-9.119,-15.417,71.,.359),(-9.841,-15.671,116.,.289),
                      (-5.177,-24.011,101.,.331),(4.996,-33.861,-41.,.316),
                      (-4.871,-45.841,67.,.399),(-5.264,-46.083,-76.,.327),
                      (1.841,-58.461,-67.,.449),(-1.719,-77.611,71.,.321)):
        rock = shore.child(x,d,.0,phi)
        rock.lump(.0,.0,-.034,.279,.37,.149,'Old stone',rng,n=7)
        heron(rock.child(z=.097),h,rng.random()<.769)
    for j in range(94):
        x,d = rng.choice(((-10.877,-15.537),(5.336,-33.491),(-8.238,-47.831),
                          (4.763,-61.734),(-8.971,-71.331)))
        r = rng.uniform(.094,.261)
        shore.lump(x+rng.uniform(-4.771,4.773),d+rng.uniform(-2.371,2.119),-.031,
                   1.583*r,r,.719*r,rng.choice(('Grey stone','Old stone','Shadow')),rng,n=6)


group('10  •  Puente Romano')
guadalquivir()
riverfront()
crossing()
puerta()
triunfo()
campanario()
mezquita()
crucero()
horizon()
palacio()
posada()
patio()
paseo()
albolafia()
southern_shore()
sotos()
finish()

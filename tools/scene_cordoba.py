"""Córdoba. A walk over the Guadalquivir, from the reeds up to the Mezquita.

The Roman Bridge runs north-west (about 320 degrees) to its gate and is drawn more slanted than it
is, so the camera looks north by west, about 347 degrees. West, with the Alcázar and the evening
sun, is on the left. San Nicolás, Malmuerta and Santa Marina stand in their true order. The station,
the hermitages (319 degrees) and Medina Azahara (277 degrees) are pulled in from further left.
"""
from copy import copy
from math import copysign, cos, degrees, pi, radians, sin, sqrt, tan
from random import Random

import numpy as np

from city_districts import District
from city_kit import city_pantiles
from country_homes import Frame, finish, haze, leaf
from hillside import TreeSpan, aim_camera, color, focus, foliage, key, moments


pitch, distance, target = 12.017, 241.831, 5.201
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 487.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
import backdrop as bd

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
surface('Alberca','1c4a48',.34)
surface('Seto','3f6a33',.85,texture=('23431f',(9.,9.,9.),.03))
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
        x,d = (i-92.5)*.638,21.614-(521-j)*.284
        swell = .713*sin(.791*x+.519*d)+.617*cos(.913*x-.631*d)
        z = .0097*sin(1.076*x+3.781*d+swell)+.0061*cos(.947*x-5.894*d+.671*swell)
        z += .0036*sin(.694*x+9.418*d+swell)
        return xyz(x,d,z)
    grid_mesh('Guadalquivir',185,521,ripple,'Fjord')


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
    # The last spans lie outside the picture, even from the outer tabs.
    for s in (-1,1) if i<13 else ():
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
        block(bridge,a-.012,b+.012,.0,width+.079,.251,.251,.444,'Toes')
    count = 55
    for i in range(count):
        a,b = i*length/count,(i+1)*length/count
        p,q = deck(a),deck(b)
        block(bridge,a,b,.0,width-.014,p,q,.13,'Pavement')
        for s in (-1,1):
            d = s*(width*.5-.087)
            block(bridge,a,b,d,.213,p+.184,q+.184,.274,'Sandstone')
            block(bridge,a,b,d,.239,p+.209,q+.209,.043,'Limestone')
            block(bridge,a,b,s*.557,.041,p+.006,q+.006,.016,'Pale courses')
    shrine()
    for j,x in enumerate(joints):
        if j<13:
            bridge.light('Tajamar',(x,-2.281,.179),2.981,.253,'ffba6b',(x,-.918,1.971))
        for s in (-1,1):
            d = s*(width*.5-.088)
            bridge.box(x,d,deck(x)+.157,.193,.244,.317,'Carving')
            bridge.box(x,d,deck(x)+.313,.23,.266,.04,'Moulding')
            if j==7 and s==1:
                continue
            lamp(bridge.child(x,d,deck(x)+.327),.456,False,s<0 and j<13)
    for i in range(33):
        x = rng.uniform(.317,length-.541)
        d = rng.uniform(-.544,.437)
        visitor(bridge.child(x,d,deck(x),rng.choice((-1,1))*rng.uniform(65.,113.)),rng,.283)
        if i%3==1:
            visitor(bridge.child(x+.06,d+.164,deck(x),-99.),rng,.267)


def border(x):
    """How far the squares and quays reach behind the river wall. The far city starts there."""
    line = ((-999.,11.6),(-10.2,11.6),(-9.5,9.9),(.4,9.9),(1.1,17.7),(18.5,17.7),(19.2,10.9),
            (22.4,10.9),(23.1,9.4),(999.,9.4))
    for (a,p),(b,q) in zip(line,line[1:]):
        if x<=b:
            return p+(q-p)*(x-a)/(b-a)


def riverfront():
    def plaza(i,j):
        x = i*.667-55.
        return xyz(*world(x,j*border(x)/30.),high)
    grid_mesh('Road bed',184,30,plaza,'Pavement')
    f = city.child(name='Ronda de Isasa')
    f.box(6.,.117,high*.5-.133,122.,.353,high+.254,'Muralla')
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


def ribera():
    """Shuttered houses along the quay, east of the inn. The city behind them is in the last section."""
    rng = Random(1027)
    row_houses = District('Ribera',1747,.051)
    for row in range(3):
        v,x = 2.164+2.756*row,25.1 if row else 24.336
        while x<52.:
            w,b = min(52.-x,rng.uniform(1.863,3.013)),rng.uniform(1.579,2.037)
            if w<1.26:
                break
            u,d = x+w*.5,v+rng.uniform(-.163,.153)
            x += w+rng.uniform(.119,.311)
            wx,wd = world(u,d)
            if wx>43.:
                break
            h = rng.uniform(1.674,2.879)+.061*row
            wall = rng.choice(('white','cream','ochre','sandstone','white','white','rose'))
            roof = rng.choice(('redtile','tile','tile','tile'))
            style = rng.choice(('hip','flat','gable','hip','flat'))
            bays = max(3,round(w*1.574))
            tilt = radians(turn)+rng.uniform(-.039,.024)
            row_houses.house(wx,wd,high-.043,w,b,h,3,wall,roof,tilt,style=style,
                             rise=rng.uniform(.197,.387),bays=bays,chimneys=rng.randint(0,2))
            if row==2 or (row==1 and u>30.):
                continue
            g = Frame('Persianas',wx,wd,high-.043,tilt*180./pi).child(d=-.5*b-.027)
            wood = rng.choice(('Green shutters','Walnut','Old copper','Blue grey'))
            for j in range(bays):
                pane = g.child(x=(j+.5)*w/bays-.5*w)
                for k in (1,2):
                    for s in (-1,1):
                        pane.box(.286*w/bays*s,.0,h*(k+.471)/3.,.168*w/bays,.069,.197*h,wood)
                    pane.box(.0,.0,h*(k+.141)/3.,.713*w/bays,.194,.041,'Limestone')
                if j%2==0:
                    pane.face([(-.303,-.341,.513),(.303,-.341,.513),(.303,.0,.692),(-.303,.0,.692)],'Butter')


def merlons(f,w,z,step=.33,mat='Catedral'):
    """Battlements along the top of a straight wall."""
    n = max(2,round(w/step))
    for i in range(n):
        f.box(w*((i+.5)/n-.5),.0,z+.1,.17,.13,.2,mat)


def torreon(f,r,h,n):
    """A corner tower of the Alcázar: square, eight-sided or round. r reaches to its sides."""
    k = 1./cos(pi/n)
    profile(f,[(-.1,1.09*r*k),(.31,1.06*r*k),(.43,r*k),(h-.37,.97*r*k),(h-.29,1.09*r*k),
               (h-.13,1.09*r*k),(h-.11,1.03*r*k),(h,1.03*r*k)],'Mezquita',n,pi/n,closed=True)
    sides = n if n<9 else 8
    for i in range(sides):
        a = 2.*pi*i/sides
        if n>8:
            for j in (0,1):
                spoke(f,.97*r,a+j*pi/sides).box(.0,.0,h+.1,.27,.13,.2,'Catedral')
        else:
            merlons(spoke(f,.97*r,a),2.*r*(.96 if n==4 else tan(pi/n)),h)
        for z in (.37*h,.72*h):
            slit = spoke(f,1.005*r,a,z)
            arch(slit,.13*r+.05,.29,.07,.043,'Cornice','Arch shade',n=5)


def alcazar():
    """The fortress of the Christian kings west of the bridge, with the pools of its gardens beside it."""
    rng = Random(1328)
    f = city.child(-15.3,7.3,high,name='Alcázar de los Reyes Cristianos')
    w,b = 8.9,6.7
    for a,long,out in ((0,w,b),(1,b,w),(2,w,b),(3,b,w)):
        g = spoke(f,.5*out,a*.5*pi)
        g.box(.0,.0,.19,long,.52,.4,'Muralla')
        g.box(.0,.0,1.12,long,.36,2.1,'Mezquita')
        g.box(.0,-.02,1.86,long,.42,.08,'Cornice')
        merlons(g.child(d=-.1),long,2.17)
    # The halls between the two courts.
    for x,d,u,v in ((.0,1.1,1.7,4.),(-2.9,2.25,3.4,1.5),(2.4,-2.3,3.5,1.3),(3.4,.6,1.5,4.2)):
        f.box(x,d,1.07,u,v,2.14,'White lime')
        pantiles(f.child(x,d,2.16,90. if v>u else 0.),max(u,v)+.13,min(u,v)+.13,.47,'Sienna')
    for x,d,r,h,n in ((-.5*w,-.5*b,.86,3.9,16),(.5*w,-.5*b,.94,3.3,4),
                      (-.5*w,.5*b,1.06,4.2,4),(.5*w,.5*b,1.05,4.9,8)):
        torreon(f.child(x,d),r,h,n)
    f.light('Alcázar',(-1.9,-5.2,.21),12.7,.41,'ffbd6d',(-1.4,-3.4,2.))
    f.light('Homenaje',(2.7,-4.9,.21),9.8,.37,'ffbd6d',(3.7,.4,3.4))
    for x,d,h in ((-2.7,-.5,2.9),(-1.7,-1.7,2.6),(1.5,.4,2.7)):
        cypress(f.child(x,d),h,rng)
    # Narrow pools run between clipped hedges, roses and rows of cypress.
    g = city.child(-24.8,1.9,high,name='Jardines del Alcázar')
    g.box(.0,4.6,.03,9.4,9.2,.06,'Albero')
    for x in (-2.9,.0,2.9):
        for k in range(2):
            pool = g.child(x,2.4+4.4*k)
            pool.box(.0,.0,.1,1.02,3.6,.16,'Limestone')
            pool.box(.0,.0,.12,.74,3.32,.16,'Alberca')
            for s in (-1,1):
                pool.box(.79*s,.0,.18,.33,3.7,.32,'Seto')
                pool.box(1.07*s,.0,.09,.2,3.5,.14,'Carnation' if (k+s)%2 else 'Bougainvillea')
    for j in range(5):
        for x in (-4.4,-1.45,1.45,4.4):
            cypress(g.child(x,.7+1.95*j),rng.uniform(1.5,2.2),rng)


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
        g.box(-4.311+.197*j,.0,.5*top-.119,.197,1.179,top+.233,'Muralla')
        g.box(-4.311+.197*j,.0,top,.219,1.211,.057,'Sandstone')
    g.box(.173,.0,.083,.939,1.46,.469,'Muralla')
    g.box(.173,.0,.341,.961,1.49,.093,'Buff')
    for x in (-4.351,-2.383,-.423):
        z = high-(x+4.311)*.421
        g.box(x,-.576,z,.211,.21,.59,'Cornice')
    g.beam((-4.351,-.576,high+.289),(-.423,-.576,.767),.097,.123,'Walnut')


def campo_de_la_verdad():
    """The far bridgehead with its gate towers. Only the last tab looks this way."""
    f = bridge.child(length+4.,.0,deck(length),name='Campo de la Verdad')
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
    """Shoals under the wall of the north bank."""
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


group('10  •  Puente Romano')
guadalquivir()
riverfront()
crossing()
puerta()
triunfo()
campanario()
mezquita()
crucero()
ribera()
alcazar()
palacio()
posada()
patio()
paseo()
albolafia()
campo_de_la_verdad()
sotos()
finish()


# --- The near bank, the old weir and the islands ---
# Laid out in the axes of the camera, d away from it. Near things are built in real metres and
# reduced to the scale of their place, from .19 of the model's metres at the mill to a third on
# the terrace: larger than the lens alone would have them.

idle = Random(1236)
coats = ('f6efe1','c93f30','2c6096','e6ae3a','3f8068','dd8f9c','5f6f92','eadcbd','b64f72','37476a','86acc2','df7139','fbf7ec','7a9a4a')
trousers = ('2a3648','473d3a','4d5d5b','5d4637','7083a0','cbb68f','d8ccb2')
skins = ('e6a67c','d99c70','c58a5f','e6a67c','8c5b43')
hairs = ('3a2a22','2b2420','5a3b28','2b2420','a27a4c','a69e96','3a2a22')

surface('Rubber','25272c',.7)
surface('Pale oak','c99a5f',.66,texture=('8d6135',(9.,1.6,3.),.004))
surface('River oak','6b4a33',.72,texture=('3c281c',(9.,1.6,3.),.005))
surface('Cobalt','1f55ad',.34,.05)
surface('Azulejo','f4efe4',.3,.05)
surface('Cloth cream','fff4d8',.6,texture=('ead3a4',(7.,7.,3.),.004),glow=.09)
surface('Cloth ochre','eeb24a',.6,texture=('cf8a2a',(7.,7.,3.),.004),glow=.05)
surface('Pebbles','f0d7a8',.7,texture=('d6b27d',(5.,5.,5.),.005))
surface('Soto','98a04c',.86,texture=('76843a',(3.,3.,3.),.02))
surface('Grava','dccaa9',.86,texture=('b39d7c',(3.,3.,3.),.02))
surface('Still water','5f97a0',.12,.1,('35737f',(4.,4.,3.),.004))
surface('Wet stone','8d7a62',.6,texture=('54463a',(6.,6.,6.),.02))
surface('White bark','d9d3c2',.72,texture=('8a8272',(5.,5.,20.),.003))
surface('Bulb','ffd68a',.31,glow=5.4)
city_pantiles('Teja','cf7d52','9c5233',rib=.13,course=.07)
for name,tone in (('Wash white','f3f7f4'),('Wash pale','bdd7d8'),('Wash thin','84a9ac')):
    surface(name,tone,.5)
# Flat colours need few texels. The houses behind keep their share of the texture.
for name,share in (('Rubber',.3),('Pale oak',.6),('River oak',.6),('Cobalt',.5),('Azulejo',.5),('Cloth cream',.6),('Cloth ochre',.6),
                   ('Wash white',.3),('Wash pale',.3),('Wash thin',.3)):
    material(name)['bake_density'] = share


def evening_glass(name,glass,light,rough=.24,**levels):
    """Panes that keep their own colour by day and light up from dusk."""
    shader = surface(name,light,rough,.1,glow=1.).node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = color(glass)
    for frame,phase in moments:
        key(shader.inputs['Emission Strength'],'default_value',levels[phase],frame)


evening_glass('Patio pane','5d6c74','ffb45a',day=.02,evening=.35,dusk=1.35,night=1.35,dawn=.25)


def ease(t):
    t = min(1.,max(.0,t))
    return t*t*(3.-2.*t)


def near_scale(d):
    """What a metre measures at this distance."""
    return .19+.145*ease((-8.-d)/62.)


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
    return b.draw(name,.0,.0,.0)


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


def lathe(q,x,d,rows,m,n=12):
    """A turned body through rings of (height, radius), from below."""
    disc = [(cos(2.*pi*i/n),sin(2.*pi*i/n)) for i in range(n)]
    q.strip([[(x+r*c,d+r*s,z) for c,s in disc] for z,r in rows],m,True)
    z,r = rows[-1]
    q.face([(x+r*c,d+r*s,z) for c,s in disc],m)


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
    q.vertical(x,d,z,z+h,.05,'River oak',n=4)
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


pot_tones = ('Cobalt','Terracotta','Cobalt','Scarlet')
geraniums = ('d8262c','e8436a','f4a3b5','d8262c','fdf3ec','ef6a3a')


def maceta(q,x,d,z,i,k=1.):
    """A flower pot on a wall or a step: the body, a tuft of leaves and a handful of flowers."""
    q.tube((x,d,z),(x,d,z+.36*k),.14*k,pot_tones[i%4],.21*k,6)
    bloom(q,x,d,z+.5*k,.27*k,('4f7f33','6a9a42','3f6d2e')[i%3])
    for j in range(5):
        a = 2.4*j+1.7*i
        bloom(q,x+.23*k*cos(a),d+.23*k*sin(a),z+(.52+.11*(j%3))*k,.12*k,geraniums[(i*5//3)%6])


def seat(q,x,d,z,turn,long=2.):
    """A bench whose sitters look along turn."""
    f = Plot(q,x,d,z,turn-pi/2.)
    for i in range(3):
        f.block(0,-.18+.18*i,.45,long,.14,.06,'Pale oak')
    for i in range(2):
        f.block(0,-.34-.04*i,.66+.2*i,long,.05,.14,'Pale oak')
    for s in (-1,1):
        f.block(s*long*.38,-.05,.2,.08,.5,.42,'Cast iron')


def hull(q,plan,lines,floor_,deck_,rake=lambda u,w: 0.):
    """Bow at +x. plan lists (x, half beam), lines run up from the keel as (share of the beam, height, strake above)."""
    lines = [(k,z if callable(z) else (lambda u,z=z: z),m) for k,z,m in lines]
    rows = [[[(u+rake(u,z(u)),s*k*b,z(u)) for u,b in plan] for s in (-1,1)] for k,z,_ in lines]
    for a,b,(_,_,m) in zip(rows,rows[1:],lines):
        q.strip([a[0],b[0]],m)
        q.strip([b[1],a[1]],m)
        for i in (0,-1):
            q.face([a[0][i],b[0][i],b[1][i],a[1][i]][::-1 if i else 1],m)
    k = lines[-1][0]
    q.strip([[(u+rake(u,floor_),s*k*b,floor_) for u,b in plan] for s in (-1,1)],deck_)


def wash(name,x,d,turn,L,B,n=50,k=1.,bow=1.,trail=1.,wide=1.):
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
    for i in range(round(1.6*n)):
        t = r.random()**1.5
        e = (1.-.35*t)*r.uniform(.6,1.25)*k
        sliver(-.49*L-.9*trail*L*t,B*r.uniform(-.34,.34)*(1.+.5*t),t*r.uniform(.6,1.25),.38*e,.05*e,r.uniform(-.1,.1))
    foam = drawn(b,name)
    foam.visible_shadow = foam.visible_glossy = False


def canoe(q,tone,r=idle):
    """An open canoe on tour, with the bags amidships."""
    L,B = 5.1,.98
    plan = [(t*L,B/2.*max(.04,1.-abs(2.*t)**2.4)**.85) for t in (-.5,-.46,-.37,-.24,-.08,.08,.24,.37,.46,.5)]
    rim = lambda u: .36+.3*abs(2.*u/L)**4
    hull(q,plan,[(.55,-.14,tone),(.92,.06,tone),(1.,rim,'Pale oak'),(1.03,lambda u: rim(u)+.05,'Pale oak'),
                 (.86,lambda u: rim(u)+.05,'Pale oak'),(.8,.08,'')],.08,'Pale oak')
    for i,u in enumerate((-1.55,1.45)):
        q.block(u,0,.3,.22,.74,.05,'River oak')
        guest(q,u,0,.33,0.,r=r)
        e = (-1)**i
        q.tube((u+.2,-e*.05,1.18),(u+.55,e*.92,-.05),.03,'Pale oak',n=3)
        q.block(u+.56,e*.95,0.,.2,.1,.4,'Pale oak')
        for s in (-1,1):
            q.tube((u+.02,s*.2,.92),(u+.26,e*(.12+.2*(s==e)),.95-.22*(s==e)),.05,skins[0],.04,3)
    q.block(-.2,0,.3,.8,.6,.42,'2f6a55')
    q.block(.45,.05,.27,.4,.5,.34,'c93f30')


def river_boat(q,tone,L=5.6,B=1.45):
    """The flat, square-ended boat of the river fishermen."""
    top = lambda u: .36+.26*(2.*u/L)**2
    hull(q,[(t*L,B/2.*(1.-.4*abs(2.*t)**2.6)) for t in (-.5,-.42,-.25,0.,.25,.42,.5)],
         [(.74,-.14,'River oak'),(.93,.08,tone),(1.,lambda u: top(u)-.07,'Pale oak'),(1.03,top,'Pale oak'),(.9,top,'Pale oak'),(.86,.1,'')],
         .1,'Pale oak',lambda u,w: .5*w*(2.*u/L)**3)
    for t in (-.31,.02,.3):
        q.block(t*L,0,.36,.3,B*.84,.06,'Pale oak')


def rowing_boat(q,tone):
    L,B = 4.3,1.5
    half = lambda t: B/2.*(max(.03,1.-(max(0.,t)/.5)**2.2)**.78 if t>0. else 1.-.4*(max(0.,-.05-t)/.45)**2)
    top = lambda u: .42+.2*max(0.,2.*u/L)**2
    hull(q,[(t*L,half(t)) for t in (-.5,-.3,0.,.2,.35,.45,.5)],
         [(.6,-.16,tone),(.88,.08,tone),(1.,top,'White paint'),(1.02,lambda u: top(u)+.06,'White paint'),
          (.88,lambda u: top(u)+.06,'White paint'),(.8,.12,'')],.12,'Pale oak')
    for t in (-.3,.05,.3):
        q.block(t*L,0,.34,.25,B*(.8 if t<.2 else .6),.06,'Pale oak')
    for s in (-1,1):
        q.tube((-1.5,s*.3,.46),(1.5,s*.34,.5),.035,'Pale oak',n=3)


def duck(q,x,d,turn,drake,k=.36):
    f = Plot(q,x,d,0.,turn,k)
    spindle(f,[(-.3,0,.12,.015,.015),(-.18,0,.07,.09,.07),(.03,0,.06,.105,.085),(.19,0,.075,.045,.055)],'b9ad9a' if drake else '7a6650',6)
    f.tube((.14,0,.08),(.18,0,.23),.04,'2c6149' if drake else '5a4936',.05,5)
    f.tube((.18,0,.225),(.31,0,.2),.032,'e4ab3a',.018,4)


def moorhen(q,x,d,turn,k=.33):
    """Sooty, with a white line along the flank and a red bill."""
    f = Plot(q,x,d,0.,turn,k)
    spindle(f,[(-.33,0,.17,.02,.03),(-.18,0,.09,.09,.08),(.03,0,.07,.105,.09),(.17,0,.09,.045,.055)],'23272b',6)
    for s in (-1,1):
        f.face([(-.16,s*.1,.12),(.06,s*.115,.1),(.06,s*.115,.13),(-.16,s*.1,.15)][::-s],'f4f1e8')
    f.face([(-.33,-.05,.15),(-.33,.05,.15),(-.36,0,.24)],'f4f1e8')
    f.tube((.13,0,.1),(.18,0,.24),.036,'23272b',.044,5)
    f.tube((.19,0,.245),(.3,0,.21),.03,'d8362a',.012,4)


def heron(q,x,d,z,turn,k=.4,grey=False):
    """A grey heron or a white egret, neck drawn into an S."""
    f = Plot(q,x,d,z,turn,k)
    coat,shade,bill,leg = ('a9b4bc','56616c','d9a33c','8a7a52') if grey else ('fffdf6','f3efe4','e0a83c','3a3630')
    for s in (-1,1):
        f.sleeve((.03*s,s*.03,-.1),(0,s*.028,.4),.016,leg,.016,3)
    spindle(f,[(-.3,0,.36,.02,.02),(-.12,0,.45,.09,.09),(.08,0,.53,.1,.11),(.2,0,.6,.045,.05)],coat,6)
    if grey:
        spindle(f,[(-.38,0,.32,.015,.015),(-.2,0,.4,.075,.04),(0.,0,.51,.108,.07)],shade,5)
    f.pipe([(.18,0,.6),(.27,0,.7),(.17,0,.82),(.23,0,.95)],.034,coat,4)
    f.tube((.2,0,.95),(.3,0,.97),.045,coat,.03,4)
    f.tube((.3,0,.965),(.56,0,.93),.02,bill,.004,3)


def cormorant(q,x,d,z,turn,k=.27):
    """On a stone after the hunt, the wings hung out to dry."""
    f = Plot(q,x,d,z,turn,k)
    rounds(f,[(-.12,0,.0,.05,.05),(-.06,0,.14,.12,.11),(.02,0,.34,.11,.11),(.09,0,.48,.05,.055)],'22262c',6)
    f.pipe([(.09,0,.46),(.15,0,.6),(.12,0,.74),(.17,0,.82)],.036,'22262c',4)
    f.tube((.16,0,.82),(.34,0,.84),.032,'d6b04a',.01,4)
    for s in (-1,1):
        f.face([(.06,s*.06,.44),(.1,s*.42,.52),(0,s*.46,.2),(-.02,s*.1,.16)][::s],'39434a')
        f.face([(.1,s*.42,.52),(.02,s*.78,.4),(-.05,s*.7,.12),(0,s*.46,.2)][::s],'22262c')


# The axes of the near bank: u along the river, away from the viewer, v towards the water.
at_x, at_d, bearing = 10.4,-62.6,radians(56.3)
ca, sa = cos(bearing), sin(bearing)
level = 1.15     # the paving of the terrace


def place(u,v):
    return at_x+ca*u-sa*v,at_d+sa*u+ca*v


def spot(b,u,v,z=None,turn=0.,k=1.):
    """Axes in real metres on the bank or, with a height, on the terrace. turn counts from u."""
    x,d = place(u,v)
    return Plot(b,x,d,ground(u,v) if z is None else z,bearing+turn,k*near_scale(d))


def course(points,step=.5):
    """A smooth line through the points."""
    line = []
    for i in range(len(points)-1):
        a,b,c,e = (Vector(points[min(len(points)-1,max(0,i+k))]) for k in (-1,0,1,2))
        n = max(1,round((c-b).length/step))
        for j in range(n):
            t = j/n
            line.append(.5*(2.*b+(c-a)*t+(2.*a-5.*b+4.*c-e)*t*t+(3.*b-a-3.*c+e)*t**3))
    return line+[Vector(points[-1])]


# The water's edge. In the middle it runs under the terrace.
waterline = course(((-62.,-40.),(-44.,-27.),(-34.,-17.5),(-28.,-11.5),(-23.4,-6.4),(-20.9,-3.2),(-19.,-1.3),(-14.,-1.),(-5.,-1.),(3.4,-1.),(5.8,-.6),
                    (8.,-.5),(11.,-1.1),(14.5,-2.2),(18.5,-2.3),(22.5,-1.),(27.,-.3),(33.,-.6),(40.,-1.4),(48.,-3.),(60.,-8.),(75.,-16.)))
senda = course(((-46.,-31.),(-32.,-20.4),(-23.,-14.4),(-14.,-11.9),(-6.,-12.9),(0.,-14.8),(8.,-15.2),(16.,-12.2),(24.,-9.6),(34.,-9.9),(46.,-15.)),1.)
lane = course(((-17.1,-3.2),(-16.1,-5.6),(-15.4,-8.6),(-14.9,-12.)),.5)


def apart(line,u,v):
    """Distance from a line, positive on its right."""
    p = np.array((u,v))-line[:-1]
    b = line[1:]-line[:-1]
    t = np.clip((p*b).sum(1)/(b*b).sum(1),0.,1.)
    away = p-b*t[:,None]
    i = (away*away).sum(1).argmin()
    return -copysign(sqrt((away[i]*away[i]).sum()),b[i,0]*p[i,1]-b[i,1]*p[i,0])


edges = {name: np.array([tuple(p) for p in line]) for name,line in (('water',waterline),('senda',senda),('lane',lane))}


def inland(u,v):
    return apart(edges['water'],u,v)


def ground(u,v):
    """Height of the bank. In front of the white wall it stays low as far as the path behind."""
    s = inland(u,v)
    at = (-1.6,-.5,0.,.4,1.,2.,4.,7.,10.,20.,45.)
    z = float(np.interp(s,at,(-.75,-.22,-.03,.08,.2,.35,.64,1.,1.08,1.16,1.4)))
    low = float(np.interp(s,(-1.6,-.5,0.,.4,1.,2.,6.,8.,11.5,20.,45.),(-.75,-.22,-.03,.07,.15,.2,.32,.52,1.01,1.14,1.4)))
    z += (low-z)*ease((-12.6-u)/(1.4+.45*max(0.,s-6.)))
    z += .035*ease((s-.6)/1.5)*(sin(.83*u+.6*v)+.7*sin(1.9*v-.4*u))
    return min(z,level-.06) if -14.3<u<4.6 and v>-8.3 else z


def note(ob,label,values):
    """Hand each vertex its place in the plan, for the paths and stones of the shader."""
    ob.data.attributes.new(label,'FLOAT_VECTOR','POINT').data.foreach_set('vector',[float(w) for v in values for w in v])


class Figure:
    """A number in a material, so that a plan can be written as plain arithmetic."""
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
    def above(self,edge,soft=.03): return 1.-self.below(edge,soft)
    def near(self,at,half,soft=.02): return (self-at).do('ABSOLUTE').below(half,soft)


class Plan:
    """Draws on the ground of a material, in the coordinates that note() stored."""
    def __init__(self,mat,label):
        self.tree = material(mat).node_tree
        self.shader = self.tree.nodes['Principled BSDF']
        self.place,self.axes = self.read(label)
        self.tone = self.shader.inputs['Base Color'].links[0].from_socket

    def read(self,label):
        n = self.tree.nodes.new('ShaderNodeAttribute')
        n.attribute_name = label
        split = self.tree.nodes.new('ShaderNodeSeparateXYZ')
        self.tree.links.new(n.outputs['Vector'],split.inputs[0])
        return n.outputs['Vector'],[Figure(self.tree,s) for s in split.outputs]

    def scaled(self,x,y):
        n = self.tree.nodes.new('ShaderNodeVectorMath')
        n.operation = 'MULTIPLY'
        self.tree.links.new(self.place,n.inputs[0])
        n.inputs[1].default_value = (x,y,0.)
        return n.outputs[0]

    def noise(self,x,y,detail=2.):
        n = self.tree.nodes.new('ShaderNodeTexNoise')
        self.tree.links.new(self.scaled(x,y),n.inputs['Vector'])
        n.inputs['Scale'].default_value,n.inputs['Detail'].default_value = 1.,detail
        return Figure(self.tree,n.outputs[0])

    def cells(self,x,y):
        """Distance to the nearest of many scattered points, and three random figures of that point."""
        n = self.tree.nodes.new('ShaderNodeTexVoronoi')
        self.tree.links.new(self.scaled(x,y),n.inputs['Vector'])
        n.inputs['Scale'].default_value = 1.
        split = self.tree.nodes.new('ShaderNodeSeparateColor')
        self.tree.links.new(n.outputs['Color'],split.inputs[0])
        return Figure(self.tree,n.outputs['Distance']),[Figure(self.tree,s) for s in split.outputs]

    def paint(self,tone,share):
        n = self.tree.nodes.new('ShaderNodeMixRGB')
        self.tree.links.new(share.socket,n.inputs[0])
        self.tree.links.new(self.tone,n.inputs[1])
        n.inputs[2].default_value = color(tone)
        self.tone = n.outputs[0]

    def speckle(self,size,share,radius,tones,where=None):
        """Round spots of several colours: pebbles, or flowers in a meadow."""
        away,(a,_,c) = self.cells(size,size)
        for k,tone in enumerate(tones):
            spots = away.below(radius,.12)*c.above(1.-share,.01)*a.above(k/len(tones),.01)*a.below((k+1)/len(tones),.01)
            self.paint(tone,spots if where is None else spots*where)

    def finish(self):
        self.tree.links.new(self.tone,self.shader.inputs['Base Color'])


def near_bank():
    """The bank from which the city is seen: shingle at the water, dry grass, and paths of yellow sand."""
    line = edges['water'][::2]
    side = np.gradient(line,axis=0)
    wide = np.ones(17)/17.
    side = np.stack([np.convolve(np.pad(side[:,k],8,mode='edge'),wide,'valid') for k in (0,1)],1)
    side /= np.hypot(side[:,0],side[:,1])[:,None]
    steps = (45.,36.,29.,24.,20.,17.2,15.4,14.,12.8,11.8,10.8,9.8,8.8,7.8,6.8,5.8,5.,4.2,3.5,2.9,2.3,1.8,1.4,1.,.7,.4,.15,-.1,-.4,-.8,-1.4)
    at = [[(p[0]+q[1]*s,p[1]-q[0]*s) for s in steps] for p,q in zip(line,side)]
    ob = grid_mesh('Bank',len(at)-1,len(steps)-1,lambda i,j: xyz(*place(*at[i][j]),ground(*at[i][j])),'Soto')
    flat = [p for row in at for p in row]
    note(ob,'Orilla',[(u,v,inland(u,v)) for u,v in flat])
    note(ob,'Sendas',[(apart(edges['senda'],u,v),apart(edges['lane'],u,v),0.) for u,v in flat])
    p = Plan('Soto','Orilla')
    u,v,s = p.axes
    way,walk,_ = p.read('Sendas')[1]
    fine,broad = p.noise(2.3,2.3),p.noise(.24,.24,3.)
    rough = (fine-.5)*.36
    dry = broad.above(.49,.12)
    p.paint('c4ba66',dry*.75)
    p.paint('6c8a38',broad.below(.43,.1)*.6)
    p.paint('dfcf8c',dry*p.noise(6.,2.2).below(.45,.12)*.55)
    p.paint('5d7a34',p.noise(5.,1.8).above(.6,.1)*.5)
    meadow = s.above(1.7,.5)*p.noise(.55,.55).above(.47,.07)
    p.speckle(3.2,.42,.27,('d8432f','f3ca35','fbf3e2','d8432f'),meadow)
    p.speckle(4.4,.34,.25,('fbf3e2','e98fb0','f3ca35'),meadow)
    # The paths: a trodden margin, then yellow sand.
    for off,half in ((way.do('ABSOLUTE')+rough*.5,.78),(walk.do('ABSOLUTE')+rough*.6,.5)):
        p.paint('a89a52',off.below(half+.18,.3)*.7)
        p.paint('e3c283',off.below(half,.07))
        p.paint('c9a05f',off.below(half,.07)*fine.below(.46,.14)*.5)
    court = (u+rough).above(-13.3,.5)*(u+rough).below(6.8,.4)*(v+rough).above(-12.1,.5)*v.below(-7.3,.1)
    p.paint('e7c98b',court)
    p.paint('cda565',court*fine.below(.46,.14)*.5)
    # Shingle along the water.
    beach = (s+rough*2.2).below(1.05,.35)
    p.paint('d3bf9b',beach)
    p.speckle(4.6,.8,.36,('a38f75','f2e6cd','b9a184','8f8577'),beach)
    p.paint('6c5d49',(s+rough*.3).below(.17,.12)*.8)
    p.finish()


# The terrace: its near and far end, its inner edge, the fountain and the beds of the orange trees.
near_end, far_end, inner = -14.,4.2,-7.5
fountain_at = (-4.6,-3.3)
beds = ((-11.5,-6.3),(-7.4,-6.5))
# The white house at the back of the terrace. Its door looks along the river, towards the viewer.
house_at = (1.9,-10.2)


def mirador():
    """The terrace over the river: pebble paving, a low white wall with pots, and steps down to the boats."""
    b = city_parts()
    q = Plot(b,at_x,at_d,.0,bearing)
    long,mid = far_end-near_end,.5*(near_end+far_end)
    q.block(mid,.5*inner,.3,long,-inner,1.6,'Muralla')
    q.block(mid,inner-.07,level-.07,long+.1,.18,.17,'Limestone')
    # Towards the river the wall is low enough to lean on. The far end stays open to the path.
    for x,d,w,l,e in ((mid,-.13,long,.24,0.),(far_end-.1,-1.9,.24,3.3,.045)):
        q.block(x,d,level+.1,w,l,.42,'White lime')
        q.block(x,d-e,level+.335,w+.09,l+.09-2.*e,.055,'Ochre wash')
    # The white wall of the near end, with its pots, stands clear of the garden below it.
    q.block(-14.1,-5.1,.5,.26,5.,1.96,'White lime')
    q.block(-14.1,-5.1,1.51,.36,5.1,.06,'Clay')
    q.block(-14.25,-5.1,.18,.05,4.96,.5,'Ochre wash')
    q.block(-14.1,-.13,.5,.26,.3,1.96,'White lime')
    q.block(-14.1,-.13,1.51,.36,.4,.06,'Clay')
    q.block(-14.1,-2.55,.5,.3,.34,2.14,'White lime')
    q.block(-14.1,-2.55,1.6,.4,.44,.06,'Clay')
    for i in range(8):
        # Every riser carries a line of blue tiles.
        u,z = -14.17-.36*i,level-.119*(i+1)
        q.block(u-.18,-1.38,.5*z-.2,.36,2.18,z+.4,'Limestone')
        q.face([(u-.367,-.31,z-.082),(u-.367,-2.45,z-.082),(u-.367,-2.45,z-.034),(u-.367,-.31,z-.034)],'Cobalt')
        q.block(u-.18,-.17,.5*z+.02,.36,.2,z+.76,'White lime')
        q.block(u-.18,-.17,z+.42,.38,.27,.05,'Ochre wash')
    # The landing, with rings and posts for the boats.
    q.block(-18.45,-1.3,-.18,3.2,3.7,.72,'Toes')
    q.block(-18.45,-1.3,.2,3.26,3.76,.05,'Limestone')
    drawn(b,'Mirador • muros')

    b = city_parts()
    q = Plot(b,at_x,at_d,.0,bearing)
    corners = ((near_end,inner),(far_end,inner),(far_end,.0),(near_end,.0))
    q.face([(u,v,level) for u,v in corners],'Pebbles')
    note(drawn(b,'Mirador • empedrado'),'Suelo',[(u,v,0.) for u,v in corners])
    # Two tones of river pebbles laid in a lattice of lozenges, with rings round the fountain.
    p = Plan('Pebbles','Suelo')
    u,v,_ = p.axes
    well = ((u-fountain_at[0])*(u-fountain_at[0])+(v-fountain_at[1])*(v-fountain_at[1])).do('SQRT')
    v0,v1,u0,u1 = inner+.62,-.82,near_end+.66,far_end-.66
    field = v.above(v0,.02)*v.below(v1,.02)*u.above(u0,.02)*u.below(u1,.02)
    a,c = ((u+v*.95)*.6).do('FRACT'),((u-v*.95)*.6).do('FRACT')
    grout = (a.near(.5,.05,.03)+c.near(.5,.05,.03)).do('MINIMUM',1.)
    knots = (a.near(0.,.15,.03)+a.near(1.,.15,.03))*(c.near(0.,.15,.03)+c.near(1.,.15,.03))
    p.paint('9b7f66',field*grout*.8)
    p.paint('c4774a',field*knots*.75)
    p.paint('f3e0b8',well.below(2.05,.03))
    for r0,r1,tone_ in ((1.12,1.26,'9b7f66'),(1.5,1.6,'c4774a'),(1.86,1.99,'9b7f66')):
        p.paint(tone_,well.above(r0,.02)*well.below(r1,.02)*.85)
    for at in (v0,v1):
        p.paint('9b7f66',v.near(at,.06)*u.above(u0-.06,.02)*u.below(u1+.06,.02)*.85)
    for at in (u0,u1):
        p.paint('9b7f66',u.near(at,.06)*v.above(v0-.06,.02)*v.below(v1+.06,.02)*.85)
    p.finish()


def pots():
    """Blue and red pots all over the white wall, along the low one and down the steps."""
    b = city_parts()
    n = 0
    for row,z in enumerate((.58,.94,1.27)):
        for j in range(9):
            v = -3.1-.5*j-.24*(row%2)
            if v<-7.45 or z<ground(-14.4,v)+.2:
                continue
            maceta(spot(b,-14.33,v,z-.1),0,0,0,n+row,1.05)
            n += 1
    for j in range(5):
        maceta(spot(b,-14.1,-3.1-1.02*j,1.54),0,0,0,j+1,1.15)
    for u in (-13.7,-12.2,-9.9,-7.5,-5.5,-3.1,-1.1,.9,2.6,3.9):
        maceta(spot(b,u,-.13,level+.36),0,0,0,n,1.1)
        n += 1
    for i in range(0,8,2):
        maceta(spot(b,-14.35-.36*i,-.17,level-.119*(i+1)+.44),0,0,0,i//2,1.)
    for u,v,k in ((-13.5,-6.9,1.9),(-12.9,-7.15,1.5),(-9.4,-7.1,1.8),(-5.4,-7.1,1.7),(-3.3,-7.1,1.6),(-1.2,-7.1,1.8),(3.7,-6.9,1.7),(3.2,-7.15,1.4),(-19.7,.1,1.4),(-17.3,-2.85,1.6)):
        maceta(spot(b,u,v,level if u>-14. else .225),0,0,0,n,k)
        n += 1
    # A border of flowers in drifts along the foot of the wall.
    r = Random(21)
    for i in range(120):
        v = r.uniform(-7.3,-2.9)
        u = -14.62-r.uniform(0,.55)
        t = sin(1.9*v)+r.uniform(-.7,.7)
        q = spot(b,u,v)
        bloom(q,0,0,r.uniform(.12,.42),r.uniform(.2,.3),r.choice(('5f8f3a','7ea64a')) if i%3==0 else ('d8262c','fdf3ec','f3b431','e8436a')[min(3,max(0,int(2*t+2)))])
    drawn(b,'Mirador • macetas')


def fountain(b):
    """A low basin of eight sides, faced with blue and white tiles."""
    q = Plot(spot(b,*fountain_at,level),0,0,0,pi/8.)
    lathe(q,0,0,[(-.05,3.),(.1,3.),(.12,2.7)],'Limestone',8)
    for i in range(8):
        a,c = i*pi/4.,(i+1)*pi/4.
        p,e = Vector((2.5*cos(a),2.5*sin(a),0)),Vector((2.5*cos(c),2.5*sin(c),0))
        for j in range(6):
            for k in range(2):
                pts = [(*p.lerp(e,t)[:2],z) for t,z in ((j/6,.12+.3*k),((j+1)/6,.12+.3*k),((j+1)/6,.42+.3*k),(j/6,.42+.3*k))]
                q.face(pts,'Cobalt' if (i+j+k)%2 else 'Azulejo')
    lathe(q,0,0,[(.72,2.62),(.82,2.62),(.83,2.15),(.55,2.12)],'Limestone',8)
    q.face([(2.14*cos(i*pi/4.),2.14*sin(i*pi/4.),.64) for i in range(8)],'Still water')
    lathe(q,0,0,[(.55,.32),(1.1,.16),(1.35,.24),(1.5,.95),(1.62,1.),(1.63,.86)],'Carved stone',12)
    q.face([(.88*cos(i*pi/6.),.88*sin(i*pi/6.),1.6) for i in range(12)],'Still water')
    lathe(q,0,0,[(1.55,.12),(1.85,.09),(2.,.18),(2.2,.03)],'Carved stone',8)


def guitarist(q,r):
    """The guitar player on his rush chair, the open case at his feet."""
    for u in (-.2,.2):
        for v in (-.2,.2):
            q.vertical(u,v,0,.95 if u<0 else .45,.03,'Cobalt',n=4)
    q.block(0,0,.46,.46,.46,.05,'Cloth ochre')
    for z in (.68,.9):
        q.block(-.2,0,z,.03,.42,.08,'Cobalt')
    folk(q,.02,0,.5,0.,'sit',1.75,'fbf7ec','25272c','25272c',hands=((.24,-.05,.66),(.2,.36,.74)),r=r)
    # The body stands on the right thigh, the neck points up to the left.
    f = Plot(q,.33,-.1,.86,0.)
    a = radians(24.)
    def at(v,z,x): return x,v*cos(a)-z*sin(a),v*sin(a)+z*cos(a)
    shape = [(-.3,0),(-.27,.15),(-.15,.23),(0,.2),(.1,.15),(.2,.17),(.27,.1),(.29,0),(.27,-.1),(.2,-.17),(.1,-.15),(0,-.2),(-.15,-.23),(-.27,-.15)]
    f.strip([[at(v,z,x) for v,z in shape] for x in (-.06,.06)],'8a4a24',True)
    f.face([at(v,z,.06) for v,z in shape],'e8a950')
    f.face([at(.06+.075*cos(i*pi/4.),.075*sin(i*pi/4.),.064) for i in range(8)],'Pitch')
    f.tube(at(.2,0,.05),at(.86,0,.03),.035,'River oak',n=4)
    f.tube(at(.86,0,.03),at(1.02,0,.02),.055,'Pitch',n=4)
    g = Plot(q,1.25,.45,0,.5)
    g.block(0,0,.07,1.15,.46,.14,'Pitch')
    g.block(0,0,.145,1.05,.38,.02,'Maroon')


def cafe_table(q,r,seats=3,shade=None):
    """A round table with its rush chairs."""
    q.vertical(0,0,0,.72,.075,'Cast iron',n=5)
    q.vertical(0,0,.72,.77,.48,'White paint',n=9)
    for i in range(4):
        g = Plot(q,0,0,0,i*pi/2.+r.uniform(-.25,.25))
        g.block(.86,0,.44,.42,.42,.05,'Cloth ochre')
        g.block(1.06,0,.76,.05,.42,.3,'Cobalt')
        for v in (-.17,.17):
            g.block(.86,v,.21,.36,.05,.42,'Cobalt')
        if i<seats:
            guest(g,.86,0,.47,pi+r.uniform(-.35,.35),r=r,arms=r.random()<.5)
        if i%2:
            g.vertical(.24,.1,.77,.97,.045,('e9b04a','c8402f')[i//2],n=4)
    if shade:
        shade_of(q,0,0,0,1.5,2.55,shade)


def on_the_terrace():
    """Who has come up here to look over at the city."""
    r = Random(1492)
    b = city_parts()
    fountain(b)
    # Along the low wall, in twos and threes.
    for u,turns,sizes in ((-13.1,(62.,),(1.75,)),(-11.2,(70.,58.),(1.78,1.68)),(-8.7,(66.,80.,60.),(1.75,1.2,1.7)),(-6.4,(48.,74.),(1.72,1.8)),
                          (-4.2,(60.,),(1.75,)),(-2.3,(72.,64.),(1.65,1.8)),(-.2,(66.,),(1.72,)),(1.5,(58.,78.,66.),(1.78,1.68,1.25)),(3.2,(62.,),(1.7,))):
        for i,(turn_,h) in enumerate(zip(turns,sizes)):
            q = spot(b,u+.24*i,-.45-.05*(i%2),level,radians(turn_))
            folk(q,0,0,0,0.,h=h,hands=((.2,-.1,.7),(.2,.1,.7)) if i%2==0 else None,r=r)
    # The guitar player, with his listeners in a half circle round him.
    g = spot(b,-10.1,-2.7,level,radians(208.),1.12)
    guitarist(g,r)
    folk(g,-.35,1.25,0,-.25,coat='c8402f',legs='c8402f',hands=((.25,-.05,.76),(.25,.05,.78)),r=r)
    for a,w,pose in ((-1.25,2.5,0),(-.8,2.9,1),(-.42,2.7,1),(.0,3.,1),(.42,2.7,1),(.85,2.9,0),(1.25,2.5,0)):
        x,d = w*cos(a),w*sin(a)
        folk(g,x,d,.02 if pose else 0.,a+pi+r.uniform(-.2,.2),'ground' if pose else 'stand',1.75 if w!=2.7 else 1.3,r=r)
    for i,(u,v,n) in enumerate(((-1.7,-5.9,3),(.4,-4.6,4),(2.7,-5.6,3),(2.9,-2.7,3),(-1.6,-2.9,2),(-3.4,-6.2,3))):
        cafe_table(spot(b,u,v,level,r.uniform(0,1.5)),r,n,('Cloth cream','Cloth ochre') if i%2 else ('Cloth cream','Cobalt'))
    q = spot(b,.7,-6.5,level,2.2)
    folk(q,0,0,0,0.,coat='fbf7ec',legs='25272c',hands=((.3,-.12,.62),(.3,.12,.62)),r=r).block(.32,0,.65,.2,.32,.03,'Tin')
    for u,v,a,sitters in ((-12.9,-4.9,140.,(-.6,.05)),(-7.1,-1.6,62.,(.1,)),(-9.4,-6.9,85.,(-.5,.5))):
        q = spot(b,u,v,level,radians(a))
        seat(q,0,0,0,0.)
        for y in sitters:
            folk(q,.05,y,.48,r.uniform(-.2,.2),'sit',r=r)
    for u,v,a,h in ((-5.9,-2.2,250.,1.72),(-6.1,-2.75,235.,1.2),(-3.,-1.5,60.,1.8),(-13.3,-3.5,190.,1.7),(-13.2,-3.95,170.,1.78),(-5.2,-4.8,100.,1.15),(1.2,-1.6,150.,1.75),(1.5,-1.85,330.,1.65)):
        folk(spot(b,u,v,level,radians(a)),0,0,0,0.,h=h,r=r)
    dog(spot(b,-7.8,-1.1,level,radians(20.)),0,0,0,0.,'c9a06a')
    # On the steps and the landing. A child throws bread to the ducks.
    for i,v,a,h in ((2,-1.7,175.,1.72),(3,-1.2,185.,1.2),(6,-2.1,5.,1.78)):
        folk(spot(b,-14.35-.36*i,v,level-.119*(i+1),radians(a)),0,0,0,0.,h=h,r=r)
    for u,v,a,h in ((-19.7,-1.,175.,1.2),(-19.4,-1.6,160.,1.7),(-18.2,-2.6,60.,1.8)):
        folk(spot(b,u,v,.225,radians(a)),0,0,0,0.,h=h,r=r)
    for u,v in ((-17.4,.38),(-19.6,.38),(-19.9,-2.7)):
        q = spot(b,u,v,.2)
        q.vertical(0,0,0,.6,.12,'Cast iron',.1,7)
        q.vertical(0,0,.6,.74,.18,'Cast iron',.12,7)
    drawn(b,'Mirador • gente')

    # Lanterns along the wall. Bulbs hang from the house to the trees and to the lanterns.
    posts = []
    f = Frame('Mirador • faroles')
    for u,v in ((-13.5,-7.),(-7.9,-.5),(-1.7,-.5),(3.7,-.5),(-6.2,-7.),(-19.75,.35)):
        x,d = place(u,v)
        z = level if u>-14. else .22
        lamp(f.child(x,d,z,degrees(bearing)),1.22,False,False)
        posts.append((x,d,z+1.28))
    b = city_parts()
    q = Plot(b)
    wall_ = [(*place(1.75,v),level+1.95) for v in (-8.1,-12.)]
    for a,c,n in ((posts[2],wall_[0],15),(posts[3],wall_[0],12),(posts[4],wall_[0],16),(posts[2],posts[4],18),(posts[0],posts[4],14),(posts[1],posts[4],15)):
        k = .25
        garland(Plot(q,0,0,0,0,k),*[tuple(w/k for w in p) for p in (a,c)],.75,n,.17)
    drawn(b,'Mirador • bombillas')
    here = Frame('Mirador • faroles')
    for u,v,z,watts in ((-10.4,-3.4,level+1.8,27.),(-4.9,-2.2,level+1.9,24.),(.9,-4.3,level+1.8,30.),(-16.6,-1.4,1.9,11.)):
        here.light('Mirador',(*place(u,v),z),watts,.24,'ffc074')


def casa():
    """A white house of the Campo de la Verdad, its wall full of flower pots."""
    x,d = place(*house_at)
    f = Frame('Casa de la Ribera',x,d,level,degrees(bearing)-90.)
    w,l,h = 5.2,3.7,2.15
    f.box(.0,.5*l,.5*h-.2,w,l,h+.4,'White lime')
    f.box(.0,.5*l,.12,w+.05,l+.05,.26,'Ochre wash')
    f.box(.0,.5*l,h-.03,w+.13,l+.13,.09,'Limestone')
    a,b_,r0 = .5*w+.045,.5*l+.2,.84
    for s in (-1,1):
        lower,upper_ = [(-a,.5*l+s*b_,h+.02),(a,.5*l+s*b_,h+.02)],[(a,.5*l,h+r0),(-a,.5*l,h+r0)]
        f.face((lower+upper_)[::-s],'Teja')
        f.face([(x_,y,z-.06) for x_,y,z in (lower+upper_)][::s],'Clay')
        f.face([(s*.5*w,.0,h),(s*.5*w,l,h),(s*.5*w,l,h+.085),(s*.5*w,.5*l,h+r0-.012),(s*.5*w,.0,h+.085)][::s],'White lime')
        for e in (-1,1):
            f.tube((s*a,.5*l+e*b_,h+.03),(s*a,.5*l,h+r0+.01),.045,'Clay',n=5)
    f.tube((-a,.5*l,h+r0),(a,.5*l,h+r0),.06,'Clay',n=6)
    f.box(1.5,.72*l,h+.62,.44,.4,1.1,'White lime')
    f.box(1.5,.72*l,h+1.2,.54,.5,.07,'Clay')
    door = f.child(.0,-.012)
    arch(door,.62,.72,.31,.13,'Ochre wash','Cobalt',n=8)
    for x_ in (-.155,.0,.155):
        door.box(x_,-.016,.44,.014,.012,.86,'Lapis')
    for x_,z,u,v in ((-1.55,.36,.5,.62),(1.55,.36,.5,.62),(-1.55,1.33,.42,.52),(.0,1.33,.42,.52),(1.55,1.33,.42,.52)):
        g = f.child(x_,.0,z)
        g.box(.0,-.018,.5*v,u+.2,.04,v+.2,'Ochre wash')
        panel(g,.0,-.043,.5*v,u,v,'Patio pane')
        if z<1.:
            for i in range(6):
                g.box((i/5.-.5)*u,-.105,.5*v,.016,.016,v+.08,'Cast iron')
            for e in (-.03,.5*v,v+.03):
                g.box(.0,-.1,e,u+.06,.03,.018,'Cast iron')
        else:
            for s in (-1,1):
                g.box(s*(.5*u+.13),-.06,.5*v,.22,.03,v+.03,'Cobalt')
            g.box(.0,-.1,-.06,u+.2,.18,.05,'Limestone')
    b = city_parts()
    q = Plot(b,x,d,level,bearing-pi/2.,near_scale(d))
    n = 0
    for i,(x_,z) in enumerate([(x_,z) for z in (.66,1.14,1.72) for x_ in (-2.36,-2.02,-.92,-.62,.62,.92,2.02,2.36)]+[(-1.55,1.27),(.0,1.27),(1.55,1.27),(-1.7,.28),(-1.4,.28),(1.4,.28),(1.7,.28)]):
        maceta(q,x_/q.k,-.1/q.k,(z-.1)/q.k,i*3+i//8,.86)
    for i,x_ in enumerate((-2.3,-1.95,-.62,.62,1.95,2.3)):
        maceta(q,x_/q.k,-.32/q.k,0.,i,1.5+.2*(i%2))
    drawn(b,'Casa de la Ribera • macetas')
    creeper(f.child(-2.5,-.03),1.15,2.05,Random(77))
    creeper(f.child(2.5,-.03),.8,1.7,Random(78))
    g = f.child(.55,-.16,1.02)
    g.box(.0,.04,.12,.05,.16,.03,'Cast iron')
    g.tube((.0,.0,.0),(.0,.0,.13),.045,'Lamp glass',.06,n=6)
    g.tube((.0,.0,.13),(.0,.0,.19),.075,'Cast iron',.02,n=6)
    f.light('Casa de la Ribera',(.4,-.95,1.25),3.2,.2,'ffbc6a')


# --- Trees and shrubs of many small leaves ---
def sun_leaves(label,tones,power=.5):
    """Foliage with a little light of its own, so that no crown near the viewer turns into a dark lump."""
    result = [foliage(label+' '+tone_,tone_) for tone_ in tones]
    for m,tone_ in zip(result,tones):
        shader = m.node_tree.nodes['Principled BSDF']
        shader.inputs['Emission Color'].default_value = color(tone_)
        for frame,phase in moments:
            gain = dict(day=.24,evening=.44,dawn=.31,night=.02,dusk=.09)[phase]
            key(shader.inputs['Emission Strength'],'default_value',power*gain,frame)
    return result


# Middle of the crown, half its width and half its height as shares of the tree, boughs, leaves on
# each and their size, bark, then the tones from the shade up to the light.
kinds = {
    'Sauce':   (.62,.30,.36,42,34,.034,'Trunk',('5f7a35','7a9443','94ab52','adbd66','c5cd7f')),
    'Álamo':   (.60,.20,.385,44,42,.027,'White bark',('4f7440','6c8f56','8bac6c','abc386','cbdaac')),
    'Fresno':  (.60,.27,.36,46,42,.028,'Trunk',('3a5f2b','4e7834','678f3e','83a64c','a0bb5c')),
    'Chopo':   (.55,.11,.455,46,42,.022,'Trunk',('4a6d2e','62843a','7b9944','94ab4e','b1bd61')),
    'Naranjo': (.68,.30,.29,44,46,.034,'Trunk',('2f5c28','41762e','578f36','74a842','97bf55')),
    'Ciprés':  (.53,.085,.46,46,38,.022,'Trunk',('2f5234','41693d','557f46','6c9550','86ab5f')),
    'Olivo':   (.62,.36,.32,38,42,.026,'Trunk',('566a4c','6f8761','899c78','a3b38e','bcc7a8')),
    'Higuera': (.55,.44,.38,28,30,.05,'Trunk',('3f6a30','568338','6f9c42','8ab352','a8c868')),
}
tamarisk_tones = ('5a7544','7a945a','9ab271','b9c78c','dca0ae','f0c6cc')
oleander_tones = ('3f5f2e','557537','6e8c43','8ba254','a7b569')
petals = (('b32560','d9437f','f07fa6'),('e98fb0','f6b6c8','fbd5de'),('f6f0dc','fbf6e8','fffdf2'))
reed_tones = ('66803a','86984a','a5ab5c','c2b873','e2d3a4','f1e7c9')
crowns = {name: Batch(sun_leaves('Sotos '+name,row[-1])) for name,row in kinds.items()}
crowns['Naranjo'].palette += ['Tangerine glaze','Marmalade']
crowns['Taray'] = Batch(sun_leaves('Sotos Taray',tamarisk_tones))
crowns['Adelfa'] = Batch(sun_leaves('Sotos Adelfa',oleander_tones+sum(petals,())))
crowns['Carrizo'] = Batch(sun_leaves('Sotos Carrizo',reed_tones,.45))
crowns['Palmera'] = Batch(sun_leaves('Sotos Palmera',('2f5427','456f31','5d8a3c','7ea34b','a6be62')))
wood = city_parts()


def near_tree(kind,x,d,z,h,r):
    """A tree of many small leaves on boughs in a loose shell. Little grows inside, where no light reaches."""
    mid,wide,tall,boughs,per,size,bark,tones = kinds[kind]
    leaf_ = crowns[kind]
    # A tall tree has more boughs. Its leaves stay as small as those of its neighbours.
    boughs,size = round(boughs*(h/3.4)**1.1),size*(3.4/h)**.5
    foot,root = Vector((x,d,z)),xyz(x,d,z)
    along = lambda v: xyz(v.x,v.y,v.z)
    span_ = TreeSpan(x,d,z,leaf_)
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
    weeping = kind=='Sauce'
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
            # Long whips that hang from the dome almost to the ground.
            fall = r.uniform(.62,1.)*(mid+f*tall*t-.12)
            for j in range(per+12):
                s = (j+r.random())/(per+12)
                p = c+along(Vector((.05*cos(a)*sin(pi*s)+r.uniform(-.022,.022),.05*sin(a)*sin(pi*s)+r.uniform(-.022,.022),-fall*s)))*h
                turn_ = r.uniform(0,2.*pi)
                way = along(Vector((.35*cos(turn_),.35*sin(turn_),-1.)))
                leaf_.leaf(p,p+way*h*size*r.uniform(1.,1.5),.32*size*h,turn_+pi/2.,r.choice((1,2,3,3,4) if s<.6 else (0,1,2,3)),0.)
            continue
        for j in range(per):
            turn_ = r.uniform(0,2.*pi)
            way = Vector((cos(turn_),sin(turn_),r.uniform(-.8,1.05)))
            stem = c+along(way)*h*r.uniform(.006,.05+.1*wide)
            tip = stem+along(way)*h*size*r.uniform(.75,1.1)-Vector((0,0,.006*h))
            leaf_.leaf(stem,tip,r.uniform(.4,.55)*size*h,turn_+pi/2.,r.choice(shades),h*.008)
        if kind=='Naranjo' and t>-.75:
            p = c+along(Vector((.07*cos(a),.07*sin(a),r.uniform(-.05,.02))))*h
            k = r.uniform(.02,.026)*h
            ring_ = [p+along(Vector((k*cos(g*pi/2.),k*sin(g*pi/2.),0))) for g in range(4)]
            for g in range(4):
                for s in (-1,1):
                    pts = [p+Vector((0,0,s*k)),ring_[g],ring_[(g+1)%4]]
                    leaf_.face(pts[::s],5+i%2)
    span_.finish()


def tamarisk(x,d,z,h,r,pink=.6):
    """Many leaning stems in feathery sprays, silver green below and pink with flowers on top."""
    leaf_ = crowns['Taray']
    span_ = TreeSpan(x,d,z,leaf_)
    root = xyz(x,d,z-.03)
    for i in range(6):
        t = 2.399*i+x
        foot,mid,end = (Vector((x+p*cos(t),d+p*sin(t),z-.03+q*h)) for p,q in ((.03,0),(.15*h,.36),(.32*h,.7+.04*(i%3))))
        wood.tube(foot,mid,.015*h,'Bark',.011*h,4)
        wood.tube(mid,end,.011*h,'Bark',.003*h,3)
    n = 60
    for i in range(n):
        # The sprays start low: the outer ones hang down to half a man's height.
        t = (i+.5)/n
        ang,ring_ = 2.399*i,.5*sqrt(t)*r.uniform(.85,1.1)
        crest = .98-.5*t*t-r.uniform(0,.62)*(1.-.5*t)
        c0 = root+xyz(ring_*cos(ang),ring_*sin(ang),crest)*h
        for j in range(14):
            b = ang+r.uniform(-1.5,1.5)
            stem = c0+xyz(r.uniform(-.06,.06),r.uniform(-.06,.06),r.uniform(-.07,.07))*h
            tip = stem+xyz(.08*cos(b),.08*sin(b),r.uniform(-.035,.06))*h
            lit = 1.15*(crest-.38)+r.uniform(-.12,.2)
            leaf_.leaf(stem,tip,.015*h,b+pi/2.,(5 if lit>.62 else 4) if lit>.44 and r.random()<pink else min(3,max(0,int(5.5*lit+1))),.006*h)
    span_.finish()


def date_palm(x,d,z,h,r):
    """A date palm: arching fronds of many leaflets, the lower ones hanging, dates in the crown."""
    leaf_ = crowns['Palmera']
    span_ = TreeSpan(x,d,z,leaf_)
    top = Vector((x+.05*h,d,z+h))
    path = [Vector((x,d,z-.05)),Vector((x-.012*h,d,z+.35*h)),Vector((x+.012*h,d,z+.7*h)),top]
    for i,(a,b) in enumerate(zip(path,path[1:])):
        wood.tube(a,b,(.027-.004*i)*h,'Bark',(.023-.003*i)*h,8)
    head = xyz(*top)
    for i in range(34):
        a,e = 2.399*i,1.32-2.1*(i/33.)**.85
        reach = h*(.33+.09*sin(1.7*i))
        def point(t):
            # A frond leaves the heart at the angle e and bends under its own weight.
            out,lift = reach*t*cos(e)+.16*reach*t*t,reach*(t*sin(e)-.62*t*t)
            return head+xyz(out*cos(a),out*sin(a),lift)
        rows = [point(k/12.) for k in range(13)]
        side = xyz(-sin(a),cos(a),0.)
        for k in (0,4,8):
            leaf_.face([rows[k]-side*.006*h,rows[k]+side*.006*h,rows[k+4]],1)
        for k in range(1,13):
            p,way = rows[k],(rows[k]-rows[k-1]).normalized()
            long = .3*reach*sin(pi*(.14+.8*k/12.))**.7
            tone_ = min(4,max(0,int(2.4+1.7*sin(e)+r.uniform(-.8,1.2))))
            for s in (-1,1):
                tip = p+(side*s*.82+way*.62-up*.26).normalized()*long
                leaf_.face([p-way*.009*h,p.lerp(tip,.5)+way*.007*h,tip],tone_)
                leaf_.face([p-way*.009*h,tip,p.lerp(tip,.5)-way*.012*h],max(0,tone_-1))
    for i in range(5):
        a = 1.3*i
        p = top+Vector((.05*h*cos(a),.05*h*sin(a),-.05*h))
        Plot(wood,*p).add(*pebble(.018*h,.018*h,.03*h,r,5),'Marmalade')
    span_.finish()


def creeper(f,w,h,r):
    """A bougainvillea that climbs a wall and spreads under the eaves."""
    leaf_ = crowns['Adelfa']
    span_ = TreeSpan(0,0,0,leaf_)
    span_.root = f.origin.copy()
    for s in (-.5,.0,.6):
        f.line([(.0,-.03,-.03),(.1*w*s,-.05,.3*h),(.45*w*s,-.05,.72*h)],.022,'Bark',n=4)
    for i in range(330):
        t = r.random()**.7
        half = w*(.14+.86*ease(1.2*t))*(1.-.35*max(0.,t-.8)/.2)
        x_,g = r.uniform(-1.,1.)*half,r.uniform(0,2.*pi)
        a = f.p(x_,-r.uniform(.02,.2),h*t)
        b = a+(f.x*cos(g)+f.z*sin(g)-f.d*.35).normalized()*r.uniform(.09,.15)
        leaf_.leaf(a,b,.045,g,r.choice((5,5,6,6,7)) if r.random()<.35+.5*t else r.choice((1,2,3,4)),.01)
    span_.finish()


def oleander(x,d,z,h,flower,r):
    """Many upright shoots with the flowers at their tips."""
    leaf_ = crowns['Adelfa']
    span_ = TreeSpan(x,d,z,leaf_)
    root = xyz(x,d,z)
    for i in range(46):
        t = (i+.5)/46
        a,ring_ = 2.399*i,.62*sqrt(t)
        c = root+xyz(ring_*cos(a),ring_*sin(a),.98-.62*t*t+r.uniform(-.08,.08))*h
        for j in range(6):
            b = r.uniform(0,2.*pi)
            stem = c+xyz(.07*cos(b),.07*sin(b),-.42*r.random())*h
            leaf_.leaf(stem,stem+xyz(.1*cos(b),.1*sin(b),.13)*h,.04*h,b+pi/2.,min(4,int(5*(1-.75*t)*r.uniform(.45,1.))),.012*h)
        if flower is not None and i%3!=1:
            for j in range(4):
                b = j*pi/2.+i
                leaf_.leaf(c+up*.03*h,c+xyz(.09*cos(b),.09*sin(b),.07)*h,.05*h,b+pi/2.,5+3*flower+r.randrange(3),.01*h)
    span_.finish()


def reeds(x,d,z,h,r,n=18,plumes=3):
    """A stand of reeds, a plume on every third stem."""
    leaf_ = crowns['Carrizo']
    span_ = TreeSpan(x,d,z,leaf_)
    root = xyz(x,d,z-.05)
    for i in range(n):
        t = r.uniform(0,2.*pi)
        foot = root+xyz(.24*cos(t)*r.random(),.24*sin(t)*r.random(),0)*h
        tip = foot+xyz(.14*cos(t)-.05,.14*sin(t),r.uniform(.68,1.))*h
        leaf_.leaf(foot,tip,.026*h,t,r.choice((0,1,1,2,2,3)),.02)
        leaf_.leaf(foot.lerp(tip,.45),foot.lerp(tip,.7)+xyz(.17*cos(t+1),.17*sin(t+1),.02)*h,.021*h,t+1+pi/2.,r.choice((1,2,2)),.02)
        if plumes and i%plumes==0:
            leaf_.leaf(tip-up*.02,tip+xyz(.05,.02,.2)*h,.034*h,t,r.choice((4,5,5)),.01)
    span_.finish()


def tufts(at,n,r,h=.34):
    """Long grass on the crown of an island."""
    for i in range(n):
        reeds(*at(r.uniform(-.82,.82),r.uniform(-.75,.7)),h*r.uniform(.7,1.3),r,7,0)


# --- The islands ---
def isle(name,x,d,turn_,long,wide,seed,crest=.3,ny=10):
    """An island of river gravel. The answer turns (a, b), both from -1 to 1, into a place and its height."""
    c,s = cos(turn_),sin(turn_)
    r = Random(seed)
    e = [r.uniform(0,6.28) for _ in range(5)]
    def at(a,b):
        half = wide*max(0.,1.-abs(a)**2.6)**.6*(1.+.16*sin(3.7*a+e[0])+.09*sin(9.*a+e[1]))
        p,q = long*a,.2*wide*sin(2.2*a+e[2])+half*b
        z = crest*max(0.,1.-abs(a)**3.)**.5*(1.-abs(b)**2.3)*(1.+.25*sin(2.6*a+e[4]))-.2*abs(b)**5-.07*abs(a)**9
        z += .03*sin(2.9*p+e[3]+1.7*q)*(1.-b*b)*(1.-abs(a)**4)
        return x+c*p-s*q,d+s*p+c*q,z
    nx = max(16,round(long/.16))
    flat = [at(2.*i/nx-1.,sin((2.*j/ny-1.)*pi/2.)) for i in range(nx+1) for j in range(ny+1)]
    note(grid_mesh(name,nx,ny,lambda i,j: xyz(*flat[i*(ny+1)+j]),'Grava'),'Isla',flat)
    return at


def island_ground():
    """River gravel at the edge, silt where it is wet, and grass wherever the floods seldom reach."""
    p = Plan('Grava','Isla')
    x,d,z = p.axes
    fine,broad = p.noise(2.6,2.6),p.noise(.5,.8,2.)
    p.speckle(6.5,.75,.36,('a08f78','f2e6cd','b9a184','8f8577'))
    p.speckle(3.6,.35,.33,('f6ecd6','9b8a74','c79f7a','837a6d'))
    green = (z+(broad-.5)*.3+(fine-.5)*.06).above(.155,.05)
    p.paint('aeb05c',green*.9)
    p.paint('6f8a3a',green*fine.above(.47,.12)*.85)
    p.speckle(3.4,.4,.27,('fbf3e2','f3ca35','d8432f'),green*broad.above(.5,.1))
    p.paint('77664f',z.below(.05,.05)*.75)
    p.paint('4f4538',z.below(.014,.03)*.6)
    p.finish()


def stones(b,at,n,r,big=.2):
    """Boulders that the river has rolled against the shore."""
    for i in range(n):
        x,d,z = at(r.uniform(-.96,.96),r.choice((-1,1))*r.uniform(.8,1.04))
        k = r.uniform(.4,1.)*big
        Plot(b,x,d,max(z,-.05),r.uniform(0,3.)).add(*pebble(k*1.4,k,k*.75,r),r.choice(('Old stone','Grey stone','Sandstone','Wet stone')))


def pebble(a,b,c,r,n=7):
    """Corners and faces of a worn stone that lies half in the ground."""
    vs = [(a*e*cos(2.*pi*i/n)*f,b*e*sin(2.*pi*i/n)*f,z*c) for e,z in ((.86,-.5),(1.,.1),(.62,.72)) for i in range(n)
          for f in (r.uniform(.85,1.15),)]
    fs = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(2) for i in range(n)]
    return vs+[(0,0,c)],fs+[(2*n+i,2*n+(i+1)%n,3*n) for i in range(n)]


def willow_island():
    """The larger of the two islands: willows, ashes and white poplars, tamarisks at the ends, reeds all round."""
    r = Random(816)
    at = isle('Gravel',-19.4,-27.4,radians(5.),6.4,2.8,31,.46)
    b = city_parts()
    for kind,a,c,h in (('Chopo',-.66,.12,4.2),('Sauce',-.42,-.02,4.1),('Fresno',-.2,.36,4.2),('Álamo',.04,.18,5.),('Sauce',.33,-.1,3.7),('Fresno',.5,.3,3.3)):
        near_tree(kind,*at(a,c),h,r)
    for a,c,h,pink in ((.72,.0,1.9,.7),(-.82,-.1,1.6,.35),(-.1,-.5,1.3,.15)):
        tamarisk(*at(a,c),h,r,pink)
    for a,c,h,flower in ((-.58,-.42,.9,0),(.14,-.52,.85,2),(.52,-.42,.8,0),(-.27,-.4,.75,None)):
        oleander(*at(a,c),h,flower,r)
    for i in range(46):
        a = r.uniform(-.95,.95)
        c = r.choice((-1,-1,1))*r.uniform(.72,.98)
        if c<0 and .56<a<.88:
            continue
        reeds(*at(a,c),r.uniform(.6,1.1),r)
    tufts(at,40,r)
    stones(b,at,36,r)
    # An egret fishes from the shingle, another at the far end.
    for a,c,t,k in ((.7,-1.02,3.5,.5),(.92,-.5,2.6,.46),(-.9,-1.,.4,.48)):
        x,d,z = at(a,c)
        heron(b,x,d,max(z,-.03),t,k)
    drawn(b,'Soto de los sauces • piedras')


def heronry():
    """Where the egrets roost. They sit all over the ashes and willows, a grey heron waits at the edge."""
    r = Random(4)
    at = isle('Fine shingle',18.1,-30.6,radians(-7.),4.7,2.05,57,.44)
    b = city_parts()
    trees = (('Fresno',-.36,.12,3.2),('Fresno',.06,.2,3.7),('Sauce',.46,-.02,3.1))
    for kind,a,c,h in trees:
        near_tree(kind,*at(a,c),h,r)
    shrubs = ((.24,-.42,1.5,.1),(-.16,-.42,1.4,.6),(.8,-.05,1.7,.65))
    for a,c,h,pink in shrubs:
        tamarisk(*at(a,c),h,r,pink)
    oleander(*at(-.62,.3),.9,0,r)
    oleander(*at(.6,-.5),.75,2,r)
    for i in range(32):
        c = r.choice((-1,-1,1))*r.uniform(.74,.98)
        a = r.uniform(-.93,.93)
        if not (c<0 and -.78<a<-.44):
            reeds(*at(a,c),r.uniform(.55,.95),r)
    tufts(at,26,r)
    # A dead tree bleached by the sun, its bare arms full of birds.
    x,d,z = at(-.72,-.3)
    q = Plot(b,x,d,z,0.,3.)
    q.tube((0,0,-.05),(.03,0,.42),.034,'White bark',.024,7)
    arms = []
    for i,(a,t0,t1,lift) in enumerate(((.3,.42,.36,.42),(1.9,.42,.3,.52),(3.4,.36,.4,.36),(4.6,.42,.24,.5),(5.6,.3,.3,.2),(2.7,.42,.12,.58))):
        s = (.03,0,.42 if t0>.4 else t0)
        m = (.5*t1*cos(a),.5*t1*sin(a),s[2]+.42*lift)
        e = (t1*cos(a),t1*sin(a),s[2]+lift)
        q.tube(s,m,.017,'White bark',.011,5)
        q.tube(m,e,.011,'White bark',.004,4)
        g = (m[0]+.15*cos(a+.9),m[1]+.15*sin(a+.9),m[2]+.16)
        q.tube(m,g,.007,'White bark',.003,3)
        arms += [e,g]
    for i,p in enumerate(arms):
        if i not in (3,5,8,11):
            heron(b,*q.where(*p)[:2],q.where(*p)[2]-.02,r.choice((.4,2.8,3.4,-.3)),.48)
    # On the crowns, mostly on the side that faces the viewer.
    for (kind,a,c,h),n in zip(trees,(5,6,5)):
        mid,wide,tall = kinds[kind][:3]
        x,d,z = at(a,c)
        for i in range(n):
            g,t = -pi/2.+(i-(n-1)/2.)*.62+r.uniform(-.15,.15),r.uniform(.05,.9)
            e = sqrt(1.-t*t)*.96
            heron(b,x+h*wide*e*cos(g),d+h*wide*e*sin(g),z+h*(mid+tall*t*.97)-.02,r.choice((.2,2.9,3.3,-.2)),.48)
    for a,c,h,_ in shrubs:
        x,d,z = at(a,c)
        heron(b,x+.1*h,d-.16*h,z+.93*h,r.choice((.2,3.)),.46)
    x,d,z = at(-.6,-1.04)
    heron(b,x,d,-.03,2.9,.7,True)
    x,d,z = at(.86,-.95)
    heron(b,x,d,-.03,.4,.5)
    stones(b,at,24,r)
    drawn(b,'Garcero • aves y piedras')


def islets():
    """What is left of the small ones, no two of a size, and a bare bar of shingle."""
    r = Random(58)
    b = city_parts()
    plots = {}
    for name,x,d,t,long,wide,seed,crest,n in (
            ('Shore',-25.4,-16.6,.35,2.3,.95,3,.3,14),('Compacted gravel',-4.6,-24.4,-.3,1.5,.55,9,.2,8),
            ('Worked earth',-20.9,-50.6,.2,3.7,1.6,12,.36,24),('Worn stone',-12.6,-70.4,-.18,2.5,1.05,21,.28,22),
            ('Channel',2.3,-49.6,-.5,2.1,.6,40,.16,3)):
        at = plots[name] = isle(name,x,d,t,long,wide,seed,crest,8)
        for i in range(n):
            a = r.uniform(-.88,.88)
            reeds(*at(a,r.choice((-1,-1,1))*r.uniform(.35,.95)),r.uniform(.6,1.15)*(1. if n>9 else .7),r)
        tufts(at,n//2,r,.3)
        stones(b,at,8+n//4,r,.18)
    near_tree('Sauce',*plots['Worked earth'](-.3,.1),2.6,r)
    tamarisk(*plots['Worked earth'](.36,.0),1.5,r,.75)
    oleander(*plots['Worked earth'](.05,-.45),.85,0,r)
    tamarisk(*plots['Shore'](.2,.1),1.4,r,.2)
    oleander(*plots['Worn stone'](.2,-.1),.95,2,r)
    cormorant(b,1.5,-49.2,.2,-.6,.42)
    heron(b,3.7,-50.5,-.03,2.7,.55)
    for x,d,t in ((-21.6,-52.6,.4),(-13.4,-72.1,2.8)):
        heron(b,x,d,-.03,t,.52)
    drawn(b,'Islotes • piedras')


# --- The weir, the mill and the boats ---
mill_at, mill_turn = (-4.3,-10.1), -50.
azud = (course(((-18.2,1.5),(-14.6,-1.3),(-10.9,-3.8),(-6.7,-6.2)),.3),
        course(((-.4,-13.4),(1.2,-19.6),(4.4,-27.6),(6.2,-36.),(9.8,-44.2),(11.4,-51.4),(13.7,-58.4)),.3))


def weir():
    """The old weir: a broken line of stones from bank to bank, the river sliding over it in a thin white band."""
    r = Random(1136)
    b,f = city_parts(),city_parts()
    laid = []
    rocks = ('Old stone','Wet stone','Grey stone','Lajas del río','Pilas','Wet stone','Old stone')
    def sliver(x,d,l,w,a,t):
        # Slivers that cross lie at heights of their own.
        taken = {h for p,s,e,h in laid[-220:] if (p-x)**2+(s-d)**2<(l+e)**2}
        layer = next(h for h in range(99) if h not in taken)
        laid.append((x,d,l,layer))
        c,s,z = cos(a),sin(a),.056+.0044*layer
        f.face([(x-l*c,d-l*s,z),(x+w*s,d-w*c,z),(x+l*c,d+l*s,z),(x-w*s,d+w*c,z)],('Wash white','Wash pale','Wash thin')[t])
    def a_flow(out,r):
        return atan2(out.y,out.x)+r.uniform(-.3,.3)
    for line in azud:
        # Where the floods have torn it open, the water runs through in a tongue.
        n = len(line)-1
        breaches = [(.3,.05),(.62,.045),(.86,.03)] if n>60 else [(.55,.09)]
        rows = []
        for i,(p,q) in enumerate(zip(line,line[1:])):
            e = (q-p).normalized()
            out = Vector((e.y,-e.x))      # downstream
            k = near_scale(p.y)/.2
            a = atan2(e.y,e.x)
            tongue = max([0.]+[1.-(abs(i/n-c)/w)**2 for c,w in breaches])
            open_ = tongue>0.
            bulge = .5+.5*sin(.37*i+2.)*sin(.13*i)
            if not open_ and r.random()<.93:
                size = r.uniform(.12,.2)*k*(1.+.55*bulge*r.random())
                m = p+out*r.uniform(-.1,.1)*k
                Plot(b,m.x,m.y,0.,a+r.uniform(-.5,.5)).add(*pebble(size*r.uniform(1.,1.7),size,r.uniform(.07,.2)*k,r),r.choice(rocks))
            for j in range(1 if open_ else 1+(bulge>.5)):
                if r.random()<(.35 if open_ else .75):
                    size = r.uniform(.05,.13)*k
                    m = p+out*r.uniform(-.24 if j else .14,.62)*k
                    Plot(b,m.x,m.y,0.,r.uniform(0,3.)).add(*pebble(size*1.4,size,r.uniform(.04,.12)*k,r),r.choice(rocks))
            wide = (.14+.06*(.5+.5*sin(1.7*i))+.08*bulge+.3*tongue)*k
            rows.append([(*(p-out*(.08*k if open_ else -.02*k)),.034),(*(p+out*wide),.034)])
            # The water draws out in streaks side by side, long in the breaches, short between the stones.
            lanes = 3 if open_ else 2
            pace = (q-p).length/lanes
            for j in range(lanes):
                near = p+e*pace*(j+r.uniform(.3,.7))+out*(wide-.03*k)
                run = ((.3+.95*tongue)*r.uniform(.6,1.15) if open_ else r.uniform(.16,.45)+.35*bulge*r.random())*k
                half,z = pace*r.uniform(.3,.5),.05+.005*((lanes*i+j)%6)
                way = out+e*r.uniform(-.12,.12)
                cut = r.uniform(.4,.62)
                for t0,t1,w0,w1,tone_ in ((0.,cut,1.,.8,'Wash white'),(cut+r.uniform(.04,.1),1.,.75,.0,'Wash pale' if open_ else 'Wash thin')):
                    a,c = near+way*run*t0,near+way*run*t1
                    m = a.lerp(c,.6)
                    ring_ = [a-e*half*w0,m-e*half*.9*w0,c-e*half*w1,c+e*half*w1,m+e*half*.9*w0,a+e*half*w0]
                    ring_ = ring_ if w1 else ring_[:3]+ring_[4:]
                    f.face([(*v,z) for v in ring_],tone_)
            if r.random()<(.5 if open_ else .25):
                m = near+out*run*r.uniform(1.05,1.5)+e*r.uniform(-.2,.2)
                sliver(m.x,m.y,r.uniform(.1,.24)*k,r.uniform(.02,.04)*k,a_flow(out,r),2)
        Plot(f).strip([[row[k] for row in rows] for k in (1,0)],'Wash white')
        # What is left of its sluices: three stumps of masonry, and reeds that have taken root.
        for t in ((.36,.55,.93) if n>60 else (.72,)):
            p,q = line[int(t*n)],line[int(t*n)+1]
            k = near_scale(p.y)/.2
            g = Plot(b,p.x,p.y,0.,atan2((q-p).y,(q-p).x),k)
            g.block(0,0,.1,.52,.44,.5,'Toes')
            g.block(-.05,0,.41,.36,.4,.16,'Pilas')
        for t in ((.2,.47,.5,.71,.74) if n>60 else (.28,.82)):
            p = line[int(t*n)]
            reeds(p.x,p.y,.05,r.uniform(.4,.6)*near_scale(p.y)/.2,r,12)
    # Three sluices of the mill, where the water comes out from under its vaults.
    here = Plot(f,*mill_at,0.,radians(mill_turn))
    for u in (-1.75,.0,1.75):
        for i in range(30):
            t = r.random()**1.3
            x,d,_ = here.where(u+r.uniform(-.38,.38)*(1.+.8*t),.7-2.5*t)
            sliver(x,d,r.uniform(.16,.34),r.uniform(.026,.052),radians(mill_turn-90.)+r.uniform(-.2,.2),min(2,int(2.6*t+r.uniform(0,.5))))
    x,d = line[int(.55*n)]
    cormorant(b,x,d,.49*near_scale(d)/.2,2.6,.36)
    x,d = line[int(.36*n)]
    heron(b,x,d,.49*near_scale(d)/.2,3.3,.46)
    drawn(b,'Azud de la Albolafia')
    foam = drawn(f,'Azud • espuma')
    foam.visible_shadow = foam.visible_glossy = False


def molino():
    """One of the old flour mills: three vaults for the water, a flat roof and a small raised chamber."""
    r = Random(1492)
    f = Frame('Molino de Enmedio',*mill_at,.0,mill_turn)
    w,l,top,low = 5.4,2.5,1.58,-.35
    opening,spring,rise = 1.06,.46,.5
    n = 12
    bays = (-1.75,.0,1.75)
    curve = [(-.5*opening*cos(pi*i/n),spring+rise*sin(pi*i/n)) for i in range(n+1)]
    for c in bays:
        for (x0,z0),(x1,z1) in zip(curve,curve[1:]):
            f.face([(c+x0,.0,z0),(c+x1,.0,z1),(c+x1,.0,top),(c+x0,.0,top)],'Lajas del río')
            f.face([(c+x0,l,top),(c+x1,l,top),(c+x1,l,z1),(c+x0,l,z0)],'Lajas del río')
            f.face([(c+x0,.0,z0),(c+x0,l,z0),(c+x1,l,z1),(c+x1,.0,z1)],'Vaults')
        arch(f.child(c),opening,spring,rise,.13,'Sandstone',n=10)
        arch(f.child(c,l,.0,180.),opening,spring,rise,.13,'Sandstone',n=8)
    edges_ = [-.5*w]+[c+s*.5*opening for c in bays for s in (-1,1)]+[.5*w]
    for a,c in zip(edges_[::2],edges_[1::2]):
        f.box(.5*(a+c),.5*l,.5*(top+low),c-a,l,top-low,'Lajas del río')
        f.box(.5*(a+c),.5*l,-.02,c-a+.1,l+.14,.62,'Toes')
        if c-a>.5:
            # Sloping buttresses keep the piers against the current, sharp ones against the floods.
            f.prism([(.5*(a+c)-.2,.29),(.5*(a+c)+.2,.29),(.5*(a+c)+.2,.86),(.5*(a+c)-.2,.86)],-.17,.18,'Pilas')
            f.face([(.5*(a+c)-.2,-.17,.86),(.5*(a+c)+.2,-.17,.86),(.5*(a+c)+.2,.0,1.08),(.5*(a+c)-.2,.0,1.08)],'Sandstone')
    f.box(.0,.5*l,top+.035,w+.14,l+.14,.09,'Cornice')
    f.box(.0,.5*l,top+.085,w-.05,l-.05,.03,'Pavement')
    for x,d,u,v in ((.0,.05,w+.02,.15),(.0,l-.05,w+.02,.15),(-.5*w+.06,.5*l,.15,l-.25),(.5*w-.06,.5*l,.15,l-.25)):
        f.box(x,d,top+.2,u,v,.25,'Pilas')
        f.box(x,d,top+.345,u+.05,v+(.05 if u>v else -.05),.045,'Cornice')
    room = f.child(-1.3,1.5,top+.09)
    room.box(.0,.0,.44,1.9,1.45,.9,'Lajas del río')
    room.box(.0,.0,.92,2.04,1.59,.08,'Cornice')
    room.box(.0,.0,1.,1.84,1.39,.1,'Pilas')
    arch(room.child(.35,-.735,.0),.36,.42,.18,.07,'Sandstone','Walnut',n=7)
    for g in (room.child(-.45,-.735,.42),room.child(.96,-.1,.4,90.)):
        panel(g,.0,-.012,.13,.22,.28,'Patio pane')
        for x,z,u,v in ((.0,-.03,.32,.05),(.0,.3,.32,.05),(-.135,.13,.05,.3),(.135,.13,.05,.3)):
            g.box(x,-.01,z,u,.05,v,'Sandstone')
    # The door is at the upper end, on a small quay of old millstones.
    g = f.child(.5*w,1.3,.0,90.)
    g.box(.05,-.62,.0,2.1,1.2,.62,'Toes')
    g.box(.05,-.62,.325,2.16,1.26,.05,'Limestone')
    arch(g.child(.35,-.01,.35),.46,.46,.23,.08,'Sandstone','Walnut',n=8)
    panel(g,-.55,-.012,.86,.24,.32,'Patio pane')
    for x,z,u,v in ((-.55,.675,.36,.05),(-.55,1.045,.36,.05),(-.695,.86,.05,.34),(-.405,.86,.05,.34)):
        g.box(x,-.01,z,u,.05,v,'Sandstone')
    b = city_parts()
    q = Plot(b,*mill_at,.0,radians(mill_turn))
    for x,d,z,t in ((3.42,2.24,.35,.2),(3.62,.62,.35,1.2)):
        lathe(Plot(q,x,d,z,t),0,0,[(0,.27),(.1,.27),(.11,.06),(.06,.05)],'Grey stone',12)
    k = near_scale(mill_at[1])
    for x,d,a,h in ((3.1,1.2,-.5,1.75),(3.28,1.32,-.7,1.65),(3.6,1.75,.2,1.75)):
        folk(Plot(q,x,d,.35,a,k),0,0,0,0.,h=h,r=r)
    # Somebody paints the bridge from the roof, egrets have the parapet for themselves.
    folk(Plot(q,1.5,1.7,top+.1,1.1,k),0,0,0,0.,coat='fbf7ec',hat='e0c48a',r=r)
    e = Plot(q,1.72,2.02,top+.1,1.1,k)
    for u,v in ((-.35,-.2),(.35,-.2),(0,.5)):
        e.tube((u,v,0),(.2*u,0,1.7),.04,'Pale oak',n=3)
    e.block(0,-.1,1.2,.9,.05,.7,'Sail')
    for x,d,a in ((-2.4,.02,.4),(.7,.02,2.6),(1.05,.02,.2),(2.62,.6,2.),(-.62,1.1,3.)):
        X,D,_ = q.where(x,d)
        heron(b,X,D,top+(.38 if x!=-.62 else 1.1),a+radians(mill_turn),.42)
    drawn(b,'Molino de Enmedio • visitantes')
    # Its island: boulders, a wild fig, tamarisks and reeds on the side away from the door.
    at = isle('Fine shingle',-3.4,-7.7,radians(mill_turn),4.7,1.9,8,.22,8)
    c = city_parts()
    for i in range(46):
        a,t = r.uniform(-1.,1.),r.choice((-1,-1,1))*r.uniform(.84,1.06)
        x,d,z = at(a,t)
        s = r.uniform(.07,.2)
        Plot(c,x,d,max(z,-.05),r.uniform(0,3.)).add(*pebble(1.4*s,s,.8*s,r),r.choice(('Old stone','Wet stone','Grey stone','Pilas')))
    drawn(c,'Molino de Enmedio • rocas')
    near_tree('Higuera',*at(-.84,.1),1.55,r)
    tamarisk(*at(-.93,-.25),1.15,r,.5)
    for a,t in ((-.9,-.7),(-.8,-.86),(-.72,.8),(-.62,-.9),(.86,.6),(.9,.1),(.93,-.4),(.84,-.8),(-.98,.2)):
        reeds(*at(a,t),r.uniform(.45,.75),r)
    # What grows on the old roof.
    x,d,_ = q.where(-2.35,.5)
    oleander(x,d,top+.08,.5,None,r)
    for x,d in ((2.3,2.2),(.3,2.3),(2.2,.4)):
        x,d,_ = q.where(x,d)
        reeds(x,d,top+.1,.32,r,9,0)
    f.light('Molino de Enmedio',(.2,-1.9,.32),8.4,.3,'ffb560',(-.1,.0,1.))
    f.light('Bóvedas del molino',(.0,1.2,.36),5.2,.24,'ffa850')


def afloat(b,px,pd,turn_,k=1.):
    return Plot(b,px,pd,.0,turn_,k*near_scale(pd))


def rower(q,r):
    """Oars at the end of their stroke."""
    guest(q,.1,0,.4,pi,r=r,coat='fbf7ec')
    for s in (-1,1):
        q.tube((-.35,s*.3,.95),(-.75,s*2.35,.02),.032,'Pale oak',n=3)
        q.block(-.77,s*2.5,.02,.16,.42,.05,'Pale oak')
        q.tube((.05,s*.2,.98),(-.34,s*.28,.94),.05,skins[0],.04,3)


def on_the_river():
    """Two canoes above the weir, a fisherman who stands in his flat boat, and the birds of the Sotos."""
    r = Random(1031)
    for i,(x,d,a,tone_) in enumerate(((3.5,-11.2,radians(163.),'c8402f'),(6.9,-16.6,radians(148.),'e3a22e'))):
        b = city_parts()
        canoe(afloat(b,x,d,a,1.45),tone_,r)
        drawn(b,'Piragua')
        k = 1.45*near_scale(d)
        wash('Piragua • estela',x,d,a,5.1*k,1.*k,12,.34,.9,.7)

    b = city_parts()
    x,d,a = -1.3,-38.4,radians(197.)
    q = afloat(b,x,d,a,1.15)
    river_boat(q,'3f7f62')
    f = folk(q,-1.75,0.,.12,.15,coat='f6efe1',legs='37476a',hat='e3c583',hands=((.26,.06,.84),(.2,.16,.6)),r=r)
    f.vertical(.0,0,.985,1.005,.15,'e3c583',.12,9)
    q.tube((-1.05,.42,3.3),(-1.95,.95,-.5),.035,'Pale oak',n=4)
    for u,v,s,m in ((.55,.1,.42,'Cloth ochre'),(.95,-.12,.36,'b98d4e'),(.3,-.2,.3,'86acc2')):
        Plot(q,u,v,.12,u).add(*pebble(1.2*s,s,.9*s,r),m)
    q.tube((-.55,.05,.1),(-.55,.05,.52),.26,'Mast',.32,8)
    dog(q,1.75,0,.12,.1,'8a5a35',.85)
    q.vertical(2.45,0,.5,1.5,.04,'River oak',n=4)
    spark(q,2.45,0,1.8,.16)
    drawn(b,'Barca del pescador')
    k = 1.15*near_scale(d)
    wash('Barca del pescador • estela',x,d,a,5.6*k,1.3*k,8,.28,.8,.5)

    b = city_parts()
    x,d,a = -4.4,-70.8,radians(24.)
    q = afloat(b,x,d,a,1.05)
    rowing_boat(q,'2c6096')
    rower(q,r)
    guest(q,-1.3,0,.4,0.,r=r,coat='c93f30')
    drawn(b,'Bote de remos')
    k = 1.05*near_scale(d)
    wash('Bote de remos • estela',x,d,a,4.3*k,1.5*k,10,.3,.7,.6)

    # Moored at the landing: the ferryman's flat boat and two small ones, their lines on the posts.
    b = city_parts()
    for u,v,a,build,tone_ in ((-18.7,.98,4.,river_boat,'c8402f'),(-20.75,-1.5,-80.,rowing_boat,'3f8068'),(-15.4,1.15,-3.,rowing_boat,'e6ae3a')):
        x,d = place(u,v)
        build(Plot(b,x,d,.0,bearing+radians(a),near_scale(d)),tone_)
    for a,c in (((-17.4,.38,.4),(-17.9,.8,.16)),((-19.6,.38,.4),(-19.5,.85,.16)),((-19.9,-2.7,.4),(-20.7,-2.1,.16)),((-17.4,.38,.42),(-16.1,1.1,.18))):
        p,q = (Vector((*place(u,v),z)) for u,v,z in (a,c))
        for i in range(5):
            b.tube(*(p.lerp(q,t)-Vector((0,0,.09*sin(pi*t))) for t in (i/5,(i+1)/5)),.012,'e9dcbd',n=3)
    drawn(b,'Mirador • barcas')

    b = city_parts()
    for x,d,n,t in ((-8.4,-61.2,5,.4),(-15.8,-42.6,4,2.9),(3.6,-33.6,3,.2),(11.6,-26.6,5,2.8),(-9.2,-20.4,3,.4),(-15.6,-81.6,5,.7),(15.9,-46.4,4,.6)):
        for i in range(n):
            k = (1.75-.2*i)*near_scale(d)
            duck(b,x+(.62*(i%3)-.6)*1.1+r.uniform(-.15,.15),d+.95*(i//2)+r.uniform(-.3,.3),t+r.uniform(-.35,.35),i%2==0,k)
    for u,v,t in ((-21.6,1.7,-20.),(-22.4,.8,20.),(-22.7,2.3,-10.),(-23.6,1.5,5.),(-23.4,.1,40.)):
        x,d = place(u,v)
        duck(b,x,d,bearing+radians(t),t>0,.52)
    for x,d,t in ((-9.4,-68.4,2.6),(-8.7,-67.6,2.9),(-15.9,-70.6,.3),(-17.2,-49.2,.1),(-16.5,-48.4,.3),(-21.4,-54.1,2.2),(13.1,-33.6,2.9),(12.5,-32.7,2.6),(-6.9,-25.4,2.9),(-.6,-51.8,.4)):
        moorhen(b,x,d,t,1.55*near_scale(d))
    drawn(b,'Aves del río')


def on_the_bank():
    """Willows and poplars above the terrace, oranges behind it, and people on the path."""
    r = Random(977)
    def grow(kind,u,v,h):
        near_tree(kind,*place(u,v),ground(u,v),h,r)
    # The orange trees of the terrace stand in round beds with tiled rims.
    b = city_parts()
    for u,v in beds:
        q = spot(b,u,v,level)
        lathe(q,0,0,[(-.05,1.5),(.36,1.5),(.42,1.56),(.48,1.56),(.49,1.28),(.4,1.26)],'Limestone',12)
        q.face([(1.27*cos(i*pi/6.),1.27*sin(i*pi/6.),.42) for i in range(12)],'Pitch')
        for i in range(12):
            a,c = i*pi/6.,(i+1)*pi/6.
            q.face([(1.515*cos(a),1.515*sin(a),.08),(1.515*cos(c),1.515*sin(c),.08),(1.515*cos(c),1.515*sin(c),.32),(1.515*cos(a),1.515*sin(a),.32)],'Cobalt' if i%2 else 'Azulejo')
            bloom(q,.95*cos(a),.95*sin(a),.55,.24,('d8262c','6a9a42','f4a3b5')[i%3])
        near_tree('Naranjo',*place(u,v),level+.1,2.2,r)
    for u,v,h in ((-10.6,-9.9,2.3),(-3.2,-10.4,2.3),(-17.4,-15.4,2.5),(-12.9,-15.7,2.4),(-8.6,-16.3,2.4),(-13.5,-18.9,2.6),(-9.2,-19.3,2.5),(-4.6,-17.6,2.4),(-18.,-19.4,2.7),(-22.9,-18.6,2.7)):
        grow('Naranjo',u,v,h)
    for kind,u,v,h in (('Sauce',9.9,-3.6,3.7),('Álamo',13.6,-6.,5.),('Fresno',15.6,-8.,4.2),('Álamo',17.6,-5.2,4.7),('Chopo',20.8,-6.6,5.6),('Chopo',22.2,-8.4,5.2),
                       ('Chopo',24.7,-5.6,5.1),('Sauce',28.6,-4.4,3.8),('Ciprés',7.1,-7.6,4.1),('Olivo',9.8,-12.2,2.5),('Olivo',13.8,-13.6,2.4), ('Fresno',18.9,-9.4,3.8)):
        grow(kind,u,v,h)
    for u,v,h,pink in ((7.7,-1.9,1.9,.7),(12.4,-2.6,2.1,.5),(19.4,-3.6,2.2,.7),(26.4,-2.4,2.,.6),(-25.6,-10.4,1.9,.7)):
        tamarisk(*place(u,v),ground(u,v),h,r,pink)
    for u,v,h,flower in ((7.2,-5.4,.9,0),(8.7,-6.6,.8,2),(11.4,-5.6,.9,1),(-16.2,-9.9,.8,0),(-19.3,-9.7,.9,2),(-21.6,-8.4,.85,0),(-24.4,-12.2,1.,1),(-11.4,-13.9,.75,0),(-3.6,-14.9,.8,2),
                         (-15.6,-14.,.75,1),(16.4,-9.4,.9,0),(-6.8,-15.,.7,None),(-20.6,-16.6,.9,0)):
        oleander(*place(u,v),ground(u,v),h,flower,r)
    for i in range(70):
        u = r.uniform(7.4,31.) if i<46 else r.uniform(-29.,-21.4)
        v = -1.+r.uniform(-1.2,.6)
        for _ in range(12):       # walk up to the water's edge
            v += .5*(inland(u,v)-r.uniform(-.1,.75))
        if not 9.9<u<13.2:
            reeds(*place(u,v),ground(u,v),r.uniform(.6,1.05),r)
    date_palm(*place(5.6,-10.2),ground(5.6,-10.2),6.,r)
    date_palm(*place(7.6,-11.6),ground(7.6,-11.6),3.9,r)

    # Canoes drawn up on the shingle, their crews beside them. An angler where the weir ends.
    for u,v,a,tone_ in ((11.4,-1.7,62.,'c8402f'),(12.2,-1.9,70.,'2c6096')):
        q = spot(b,u,v,None,radians(a),1.)
        hull(q,[(t*5.1,.49*max(.04,1.-abs(2.*t)**2.4)**.85) for t in (-.5,-.46,-.37,-.24,-.08,.08,.24,.37,.46,.5)],
             [(.55,-.02,tone_),(.92,.18,tone_),(1.,lambda u: .48+.3*abs(u/2.55)**4,'Pale oak'),(.86,lambda u: .5+.3*abs(u/2.55)**4,'Pale oak'),(.8,.2,'')],.2,'Pale oak')
    for u,v,a,pose,h in ((10.6,-2.4,60.,'ground',1.75),(10.3,-2.9,40.,'ground',1.7),(12.9,-2.7,110.,'stand',1.75),(8.4,-.5,75.,'stand',1.78)):
        q = spot(b,u,v,None,radians(a))
        folk(q,0,0,.04 if pose=='ground' else 0.,0.,pose,h,hands=((.3,-.03,.6),(.3,.08,.62)) if u<9. else None,r=r)
        if u<9.:
            tip = Vector((3.6,.1,2.9))
            q.tube((.4,0,1.),tip,.03,'River oak',.012,3)
            q.tube(tip,tip+Vector((1.3,.1,-3.4)),.008,'fbf7ec',n=3)
    # Along the path of yellow sand.
    line = [(p.x,p.y) for p in senda]
    for i,way,n in ((12,1,2),(18,-1,2),(22,1,1),(27,-1,3),(31,1,2),(36,-1,2),(43,1,2),(48,-1,1),(53,1,2),(58,-1,2),(63,1,2)):
        (u,v),(e,g) = line[i],line[i+1]
        a = atan2(g-v,e-u)+(0. if way>0 else pi)
        for j in range(n):
            folk(spot(b,u+.1*j,v+(.34*j-.2)*way,None,a),0,0,0,0.,h=1.75 if j<2 else 1.2,r=r)
    for i,way,tone_,coat in ((24,1,'c93f30','2c6096'),(25,1,'2c6096','f6efe1'),(40,-1,'e6ae3a','c93f30'),(15,-1,'3f8068','df7139')):
        (u,v),(e,g) = line[i],line[i+1]
        bicycle(spot(b,u,v-.45*way,None,atan2(g-v,e-u)+(0. if way>0 else pi)),0,0,0,0.,tone_,coat)
    for u,v,a in ((-7.6,-11.3,95.),(-12.3,-10.9,80.),(-19.7,-13.,60.)):
        q = spot(b,u,v,None,radians(a))
        seat(q,0,0,0,0.)
        folk(q,.05,-.4,.48,.1,'sit',r=r)
        if u>-10.:
            folk(q,.05,.45,.48,-.2,'sit',r=r)
    for i in range(3):
        bicycle(spot(b,-3.4+.32*i,-8.6,None,radians(100.)),0,0,0,0.,('c93f30','2c6096','3f8068')[i])
    # Supper on blankets between the orange trees and on the grass in front of the wall.
    for u,v,a,n,tone_,trim in ((-10.6,-14.6,.4,3,'c93f30','f6efe1'),(-15.4,-17.,1.2,4,'2c6096','86acc2'),(-6.2,-19.2,.2,3,'e6ae3a','f6efe1'),(-20.6,-12.,.9,3,'dd8f9c','f6efe1')):
        q = spot(b,u,v,ground(u,v)+.02,a)
        q.face([(-1.4,-1.1,.07),(1.4,-1.1,.07),(1.4,1.1,.07),(-1.4,1.1,.07)],tone_)
        q.face([(-1.05,-.8,.115),(1.05,-.8,.115),(1.05,.8,.115),(-1.05,.8,.115)],trim)
        for i in range(n):
            e = i*2.*pi/n+r.uniform(-.3,.3)
            folk(q,1.2*cos(e),.92*sin(e),.12,e+pi+r.uniform(-.5,.5),'ground',1.25 if i==n-1 and n>2 else 1.75,r=r)
        q.block(.12,.1,.3,.5,.34,.28,'c98a45')
    drawn(b,'Ribera • paseantes')


group('12  •  Mirador del Guadalquivir')
near_bank()
mirador()
pots()
on_the_terrace()
casa()
on_the_bank()
group('14  •  Azud, molinos y sotos')
island_ground()
willow_island()
heronry()
islets()
weir()
molino()
on_the_river()
drawn(wood,'Sotos • troncos')
for kind,batch in crowns.items():
    batch.flush('Crown clusters • Sotos '+kind)['breeze'] = .34
finish()


group('20  •  Hacia Sierra Morena')
bd.air(evening='b3a0b6',day='a9c3dc')
town = bd.City('Córdoba',1236,start=4.,near=19.,far=98.,top=.4175,level=high-.03,turn=radians(14.),
               shrink=.4,cell=(9.6,8.),storey=.64,pitch=.54,street=.5,warp=.24,haze=(.03,.34),sky=.08)
gold,light = 'Mezquita','Catedral'


def outside(x,d):
    """The far city starts behind the squares, the quay houses and the Alcázar."""
    a,b = x-origin[0],d-origin[1]
    u,v = cs*a+sn*b,cs*b-sn*a
    return v>border(u)+.15


def tone(name,shade=.6):
    return bd._matter(name,town.haze,town.sky,shade=shade)


def stand(name,parts,u,top,turn=0.,**look):
    town.put(parts,*town.spot(u,top),turn,name=name,**look)


def join(p,q,x=0.,y=0.,z=0.):
    """Add one batch of parts to another."""
    k,names = len(p.vs),list(q.slots)
    p.vs.extend((x+u,y+v,z+h) for u,v,h in q.vs)
    p.fs.extend(tuple(k+i for i in face) for face in q.fs)
    p.ids.extend(p.slots.setdefault(names[i],len(p.slots)) for i in q.ids)
    return p


def san_nicolas(h):
    """The Mudéjar tower: a square foot, an eight-sided shaft with battlements, a later belfry on top."""
    b = bd.tower(.87*h,.27*h,sides=8,head='merlons',wall=gold,trim='Cornice',share=.88,storeys=3)
    b.block(.0,.0,.13*h,.29*h,.29*h,.26*h,gold)
    join(b,bd.tower(.25*h,.1*h,wall=light,trim='Cornice',head='tent',cap='Dark tile',storeys=1,clock=False),z=.77*h)
    return join(b,bd.church(.7*h,0,wall='White lime',roof='Sienna',nave=.9),.38*h,.2*h)


def malmuerta(h):
    """The free-standing octagon of 1408 with the arch that led to the town wall."""
    b = bd.tower(h,.58*h,sides=8,head='merlons',wall=gold,trim='Cornice',share=.88,storeys=2)
    for x,w in ((.37,.13),(.93,.2)):
        b.block(x*h,.0,.3*h,w*h,.2*h,.6*h,gold)
    b.block(.65*h,.0,.69*h,.76*h,.2*h,.18*h,gold)
    for i in range(6):
        b.block((.35+.12*i)*h,-.07*h,.81*h,.06*h,.05*h,.07*h,light)
    return b


def fernandina(h,side=-1):
    """A parish church of the reconquest: buttressed front, rose window, one tower."""
    b = bd.church(h,0,wall=light,trim='Cornice',roof='Sienna',nave=.8)
    y = -.4*h
    for s in (-1,1):
        b.block(.27*h*s,.0,.09*h,.2*h,.74*h,.18*h,light)
        b.block(.155*h*s,y-.02*h,.19*h,.05*h,.07*h,.38*h,gold)
        bd.lathe(b,.155*h*s,y-.02*h,[(.38*h,.045*h),(.46*h,.002*h)],gold,4,pi/4.)
    for r,out,mat in ((.075,.012,'Moulding'),(.055,.016,'Hollow'),(.018,.02,'Moulding')):
        b.face([(r*h*cos(pi*i/6.),y-out*h,(.27+r*sin(pi*i/6.))*h) for i in range(12)],mat)
    return join(b,bd.tower(.95*h,.17*h,wall=gold,trim='Cornice',head='tent',cap='Dark tile',share=.82,
                           storeys=4,clock=False),.24*h*side,.1*h)


def palmera(x,d,h,rng):
    """A slim trunk under two ragged stars of fronds."""
    b,z = town.batch(d,'palmeras'),town.ground(x,d)
    b.vertical(x,d,z-.1,z+h,.032*h,tone('7a6047'),.021*h,n=5)
    n,a = 8,rng.uniform(.0,1.)
    for reach,tip,dip,mat in ((.36,.8,.98,tone('4d6b37')),(.27,1.13,1.01,tone('7c9447'))):
        star = [(x,d,z+1.05*h)]
        for i in range(2*n):
            r = reach*h*(1. if i%2==0 else .37)*rng.uniform(.87,1.13)
            t = a+i*pi/n
            star.append((x+r*cos(t),d+r*sin(t),z+h*(tip if i%2==0 else dip)))
        b.add(star,[(0,1+i,1+(i+1)%(2*n)) for i in range(2*n)],mat)
        a += .5*pi/n


town.avenue([(-35.5,20.),(-31.5,34.),(-28.,50.),(-24.5,64.)],2.2)     # Paseo de la Victoria
town.avenue([(12.9,20.),(13.4,34.),(13.9,49.)],1.6)                  # San Fernando
stand('San Nicolás de la Villa',san_nicolas(5.4),-7.3,.4465,.35,haze=.06,flood=.35)
stand('Torre de la Malmuerta',malmuerta(3.9),7.9,.4365,.25,haze=.08,flood=.24)
stand('Santa Marina',fernandina(4.),10.9,.4415,.4,haze=.08,flood=.35)
stand('San Lorenzo',fernandina(4.2,1),17.4,.4515,.6,haze=.06,flood=.35)
stand('San Hipólito',fernandina(3.1),-13.2,.44,.45,haze=.1,flood=.3)
b = bd.hall(8.8,5.,2.9,naves=1,wall='e9e2d6',roof='8fa3ae')
for s in (-1,1):
    b.block(6.2*s,.4,.8,3.8,3.4,1.6,bd.facade('e6dccb',.5,.55,pane=(.8,.6),lit=.7,haze=town.haze,sky=town.sky))
stand('Estación',b,-11.2,.4265,.12,haze=.12)
town.reserve(*town.spot(-11.2,.4315),9.,3.,.12)


def barrio(x,d):
    u = x*town.lens.scale(d)
    if d>80.:
        return rng.choice(('villas','villas','copse'))
    if d>52.:
        return rng.choice(('quarter','estate','quarter','park'))
    if d>26. and x<-29.5+.32*(d-20.):
        return rng.choice(('quarter','park','park'))
    return 'old'


def dressed(kind,first,last):
    """Whitewash in the old streets, more ochre and brick in the blocks of flats."""
    def build(quad,m,look):
        part = copy(m)
        part.walls,part.plain = m.walls[first:last],m.plain[first:last]
        getattr(bd.City,kind)(town,quad,part,look)
        for k in range(2):
            a,c = rng.uniform(.2,.8),rng.uniform(.2,.8)
            x,d = (quad[0][i]*(1-a)*(1-c)+quad[1][i]*a*(1-c)+quad[2][i]*a*c+quad[3][i]*(1-a)*c for i in (0,1))
            if rng.random()<.45 and town.free(x,d,.5,.5):
                palmera(x,d,m.storey*rng.uniform(3.4,4.7),rng)
    return build


rng = Random(711)
for i in range(22):      # shade behind the gardens of the Alcázar
    x,d = world(-27.4+.74*(i%11)+rng.uniform(-.2,.2),12.5+2.1*(i//11)+rng.uniform(-.5,.5))
    town.tree(x,d,rng.uniform(.5,.78))
town.reserve(*world(-23.4,13.6),9.,4.4,radians(turn))
town._old,town._quarter,town._estate = dressed('_old',0,7),dressed('_quarter',4,11),dressed('_estate',4,11)
town.fill(kinds=barrio,where=outside,
          walls=('f7f0e1','fbf4e6','f3e6cd','f8f1e3','f5ecd9','ecca95','efdcb9','e2b586','d39a75','f1e2c6','dcc7a6'),
          roofs=('b98059','ad6c49','c98f66','a0603f','c0946e'),rise=.18,roof=('flat','flat','hip'),
          old=('gable','hip','flat','gable'),cypress=.14,pines=.06,lit=.3,lamps=0,slabs=(5,6,7),apron=.5,
          paving='c2b19c',lawn='82914f')
town.stats()


def loma(name,line,d,foot,make=bd.mountains,**look):
    """A ridge from the (u, top) points of its skyline."""
    return make(name,[(u,(foot-t)*town.lens.rise) for u,t in line],d=d,foot=foot,**look)


woods = ('263c27','6a7440')
loma('La Arruzafa',[(-31,.4105),(-22,.4085),(-16,.405),(-10.5,.4025),(-5,.407),(0,.41),(5,.407),
      (10.5,.402),(16,.4055),(23,.4085),(31,.4105)],114.,.419,bd.hills,haze=.09,mist=.08,woods=('45592f','8b8c4e'),
     lights=70,detail=.7,seed=3)
spurs = loma('Cuesta del Reventón',[(-31,.4),(-26,.392),(-21.5,.396),(-17,.3835),(-13.6,.39),(-10.2,.3785),(-7.6,.387),
      (-5.4,.383),(-2.6,.3935),(.8,.3885),(3.4,.3955),(6.6,.38),(9.2,.388),(12.2,.3775),(15.6,.389),(19,.3845),
      (23.5,.395),(31,.4)],126.,.4185,haze=.12,mist=.09,rugged=.75,treeline=1.2,canopy=.05,cover=woods,
     rock=('b5a077','8b8860'),detail=.85,seed=11,lights=24)
sierra = loma('Las Ermitas',[(-31,.387),(-26,.381),(-22,.3745),(-18.6,.3755),(-15.4,.367),(-12.6,.3685),(-10.6,.3655),
      (-8.6,.364),(-6.2,.3605),(-4.6,.364),(-2.4,.3715),(-.2,.374),(2.6,.3695),(5,.3635),(7.4,.3645),(9.8,.3575),
      (12.4,.36),(15,.366),(18.4,.369),(22,.3765),(26,.3805),(31,.386)],148.,.418,haze=.21,mist=.1,rugged=.65,
     treeline=1.35,canopy=.05,cover=woods,rock=('ad9c78','85825f'),detail=.85,seed=17)
loma('Torreárboles',[(-31,.3735),(-24,.3695),(-17,.3625),(-13,.3635),(-6,.364),(-2.5,.3615),(1.5,.363),(6,.3625),
      (14,.3585),(20,.364),(31,.371)],176.,.4175,bd.hills,haze=.42,detail=.6,seed=21)


def retreat(h):
    """One of the white hermitages, with its bell gable and a cypress."""
    b = bd.city_parts()
    lime,tile = 'fdf8ec','b5643f'
    b.block(.0,.0,.3*h,h,.8*h,.6*h,lime)
    bd.frieze(b,.0,.0,[(.6*h,1.12*h,.92*h),(.92*h,.7*h,.02*h)],tile)
    b.block(-.3*h,-.38*h,.78*h,.26*h,.1*h,.62*h,lime)
    bd.lathe(b,.78*h,.1*h,[(.0,.1*h),(.35*h,.17*h),(1.3*h,.01*h)],'2c4229',6)
    return b


def sacred_heart(h):
    """The monument above the hermitages: Christ on a tall stepped pedestal."""
    b,stone,white = bd.city_parts(),'e4d6bd','fffaf0'
    for k,(w,z,t) in enumerate(((.5,.05,.1),(.36,.16,.12),(.24,.34,.26),(.29,.48,.04))):
        b.block(.0,.0,z*h,w*h,w*h,t*h,stone)
    bd.lathe(b,.0,.0,[(.5*h,.1*h),(.7*h,.07*h),(.84*h,.09*h),(.9*h,.03*h)],white,8)
    bd.lathe(b,.0,.0,[(.89*h,.02*h),(.93*h,.045*h),(.98*h,.035*h),(h,.005*h)],white,8)
    for s in (-1,1):
        b.tube((.06*h*s,.0,.83*h),(.23*h*s,-.04*h,.86*h),.032*h,white,.022*h,n=5)
    return b


def medina(w):
    """Medina Azahara: long terraces of pale stone, and the arches of the caliph's audience hall."""
    b,stone,grass = bd.city_parts(),'e3c79b','b9a35f'
    for k,(a,c) in enumerate(((-.5,.5),(-.44,.38),(-.3,.42))):
        x,l,z = .5*(a+c)*w,(c-a)*w,.42*k
        b.block(x,1.1*k,z+.05,l,.2,.75,stone)
        b.block(x,1.1*k+.62,z+.3,l,1.1,.2,grass)
        for i in range(round(l/1.1)):
            b.block(a*w+.5+1.1*i,1.1*k-.12,z+.02,.2,.12,.7,'d3b283')
    for x,l,n in ((-.13*w,.24*w,5),(.24*w,.18*w,4)):
        b.block(x,2.7,1.45,l,.5,.95,'f0dcb4')
        b.block(x,2.7,1.97,1.08*l,.62,.1,'b9704a')
        for i in range(n):
            bd._pane(b,x,2.7,0,.26,((i+.5)/n-.5)*l,1.02,.62*l/n,.72,'7a4a35')
    return b


hermits,(x,d,z) = bd.city_parts(),sierra.slope(-6.6,.1)
for u,t,h in ((-8.8,.2,.44),(-8.3,.35,.48),(-7.9,.1,.46),(-6.8,.33,.46),(-5.6,.07,.78),(-6.,.26,.5),
              (-5.2,.25,.44),(-4.7,.1,.46),(-7.2,.17,.42)):
    p,q,r = sierra.slope(u,t)
    join(hermits,retreat(h),p-x,q-.3-d,r-.06-z)
for i in range(13):
    p,q,r = sierra.slope(-6.7+.15*i,.06+.013*i)
    bd.lathe(hermits,p-x,q-.4-d,[(r-z-.05,.05),(r-z+.14,.09),(r-z+.62,.01)],'2c4229',5)
bd.put(hermits,'Desierto de Belén',x,d,z,haze=.16,flood=.2,paint=True)
bd.put(sacred_heart(1.65),'Sagrado Corazón',*sierra.crest(-6.4),haze=.1,flood=.4,paint=True)
x,d,z = spurs.slope(-16.4,.62)
bd.put(medina(9.6),'Medina Azahara',x,d-1.2,z,.05,haze=.12,flood=.25,paint=True)

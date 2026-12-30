"""Toulouse. Seven spans of Pont Neuf and the pink masonry of Saint-Cyprien."""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments


pitch, distance, target = 11.417, 211.473, 2.887
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 467.)
sc['orbit_target'] = tuple(xyz(0., 0., target))
import backdrop as bd
origin, turn = (.0,3.811), -3.617
cs, sn = cos(radians(turn)), sin(radians(turn))
city = Frame('Saint-Cyprien', *origin, .0, turn)
high = 1.391
church = city.child(2.061,7.436,high,11.717,name='Saint-Joseph de La Grave')
spans = (2.839,3.716,4.691,6.363,4.891,3.346,3.277)
pier = 1.337
half = .5*(sum(spans)+6*pier)
bank = 1.126
# Pont Neuf bears 75 degrees and the camera looks 228. The far end stands on the left
# bank under the water tower, and the bridge comes ashore at the lower left.
heel, bearing = (-4.3,4.54), 243.
along = cos(radians(bearing)), sin(radians(bearing))


def across(u, v=.0):
    """Camera metres of a point u along and v downstream of the middle of the bridge."""
    return heel[0]+(u+half)*along[0]-v*along[1], heel[1]+(u+half)*along[1]+v*along[0]


bridge = Frame('Pont Neuf',*across(.0),.0,bearing)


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


ashlar('Brique foraine','c5603a','933622','b68769',bridge,.046,True)
ashlar('Vaults','9e4436','6b352b','c79a7e',bridge,.049,True)
ashlar('Soubassement','b29a83','756358','6c5444',bridge,.112)
ashlar('Breakwater','e0ccae','bb9e7d','80675d',bridge,.143)
ashlar('Gabare','e59771','b65b3c','f7c592',city,.049,True)
ashlar('La Grave','e0986f','ac4930','c3926d',church,.044,True)
ashlar('Terre cuite','dd845f','ac4731','e1a872',city,.052,True)
ashlar('Hôtel-Dieu','eaa77e','d67d5b','e0b08e',city,.043,True)
ashlar('Toulouse brick','e68356','a8462d','e49a69',city,.053,True)
ashlar('Quay wall','cdb294','9a7562','896457',city,.134)
for name,tone,shade in (
        ('Limestone','fff1d3','d7bc9f'), ('Pale courses','decfc3','bfa99a'),
        ('Sandstone','f6d39e','d3ab7c'), ('Mast','c18143','794424'),
        ('Ash grey','aea09a','796862'), ('Mica','ab8580','775953'),
        ('Porphyry','ad7970','744d41'), ('Basalt','726567','483e41'),
        ('Arch shade','3a2726','191419'), ('Tar','292627','121015'),
        ('Maroon','af4f38','702d27'), ('Clay','d37743','954827'),
        ('Copper roof','56897b','27554b'), ('Old copper','3a5751','20383c'),
        ('Mustard','e5a44f','bf752f'), ('Butter','fff3c2','f1d18f'),
        ('Ochre wash','f4d29e','d7b277'), ('Pale blue','c1d6dc','7995a3'),
        ('Rose','efac86','cc7459'), ('Seafoam','bbcdbe','89a293'),
        ('Celadon','a2bfa4','638771'), ('Cream paint','fff3dd','e5ceb8'),
        ('Cobble I','bab4ae','897e77'), ('Cobble II','b7aca6','7f7071'),
        ('Cobble III','c3b8b1','948883'), ('Pavement','c9bfb4','a69a8c'),
        ('Walnut','723a23','321913'), ('Jetty','bc885e','805332')):
    surface(name,tone,.698,texture=(shade,(11.,9.,17.),.021))

for name,tone,shade in (
        ('Carved stone','ffebc4','e0bf90'), ('Buff','edc99d','c79670'),
        ('Cornice','fcd7a7','cb996f'), ('Carving','f4cb94','ba915c'),
        ('Shadow','8e755a','5b4638'), ('Hollow','694e3d','302827'),
        ('Pitch','372b2b','20181c'), ('Jade','93bfb4','5e997e'),
        ('Russet tile','cf5738','96331c'), ('Dark tile','af503b','652126'),
        ('Plane tree','685042','3a2f27'), ('Trunk','42312d','281e19')):
    surface(name,tone,.716,texture=(shade,(13.,12.,19.),.017))
surface('Copper seam','699c86',.387,.347)
surface('Gold leaf','ffb81e',.25,.531,glow=.631)
surface('Gilt','ffcb4d',.27,.574,glow=.416)
surface('Lapis','192233',.281,.268)
surface('Cast iron','302926',.433,.451)
surface('Tin','c8c8c2',.316,.531)
surface('Lamp glass','ffcf6b',.314,glow=6.661)
surface('Amber','ffad2a',.32,glow=3.19)
surface('Boat windows','ffcd84',.273,glow=1.424)
surface('Smoke glass','273746',.269,.467)
surface('Sail','f7ecd4',.527,glow=.087)
surface('White paint','fff9ea',.412)
surface('Black paint','14222e',.397)
surface('Deck','ba7941',.492,texture=('613e21',(11.,32.,7.),.013))
surface('Varnish','924925',.324,texture=('432012',(8.,19.,7.),.009))
surface('Cord','655342',.461)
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
for family,tones in (
        ('Plane',('1a361b','304f1e','4f691f','65802b','849338','a0b238','cacf4b')),
        ('Poplar',('263d29','3f5428','647631','80902a','98a337','b4c647','d2de74'))):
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
surface('Weathered seam','376455',.467,.314,('18392f',(6.,8.,12.),.021))
surface('Verdigris','83a487',.423,.29,('457359',(6.,8.,12.),.025))
surface('Copper tiles','799b85',.454,.317,('345f56',(11.,13.,14.),.019))
surface('Sky blue','6d91a4',.588)
surface('Bordeaux','81182b',.503)
surface('Ochre tile','d26532',.667,texture=('a44329',(17.,8.,9.),.041))
surface('Toulouse violet','8469cf',.649,glow=.087)
surface('Pastel','677aad',.628)
haze(panes+['Hôtel-Dieu','Toulouse brick','Terre cuite','Gabare','La Grave','Mustard',
            'Butter','Ochre wash','Pale blue','Rose','Seafoam','Celadon','Cream paint',
            'Maroon','Clay'],13.,37.,.341)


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

def garonne():
    tree = material('Fjord').node_tree
    cold,warm = tree.nodes['Color Ramp'].color_ramp.elements
    cold.color,warm.color = color('184252'),color('597e77')
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = .119
    bs.inputs['Metallic'].default_value = .259
    tree.nodes['Bump'].inputs['Distance'].default_value = .014
    def ripple(i,j):
        x,d = (i-171)*.291,7.286-(224-j)*.259
        swell = .713*sin(.791*x+.519*d)+.617*cos(.913*x-.631*d)
        z = .0097*sin(1.076*x+3.781*d+swell)+.0061*cos(.947*x-5.894*d+.671*swell)
        z += .0036*sin(.694*x+9.418*d+swell)
        return xyz(x,d,z)
    grid_mesh('Garonne',342,224,ripple,'Fjord')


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
        f.light('Lanternes',(.0,.0,h+.057),1.061 if twin else .641,.189,'ffb25e')


def bench(f):
    for x in (-.187,.187):
        f.box(x,.0,.041,.031,.123,.101,'Black paint')
        f.tube((x,.041,.0),(x,.077,.187),.013,'Black paint',n=4)
    for i in range(3):
        f.box(.0,-.054+.049*i,.109,.517,.039,.019,'Deck')
    for i in range(2):
        f.box(.0,.069+.007*i,.139+.037*i,.513,.019,.031,'Varnish')



def deck(x):
    # The highest section is offset toward the higher, eastern bank, the one near the viewer.
    r = (x-2.741)/(half+2.741)
    return high+max(.0,.947*(1.-r*r))


def lane(x,d,wheelbase):
    """Pitch the wheelbase to the actual gradient of the Pont Neuf."""
    a,b = deck(x-.5*wheelbase),deck(x+.5*wheelbase)
    f = bridge.child(x,d,.5*(a+b)+.021)
    f.x = (bridge.x*wheelbase+bridge.z*(b-a)).normalized()
    f.z = f.x.cross(f.d)
    return f


def block(f,x0,x1,d,b,z0,z1,h,mat):
    slope = [(x0,z0-h),(x1,z1-h),(x1,z1),(x0,z0)]
    f.prism(slope,d-.5*b,b,mat)


def span(x0,w,rng):
    """Pressed basket arches, with individual limestone voussoirs on each face."""
    x = x0+w*.5
    rise = deck(x)-.591
    spring = .076
    n = 2*round(2.567*w)+1
    def curve(t,dr=.0):
        a = pi*t/n
        return x-(.5*w+dr)*cos(a),spring+(rise+dr)*max(.0,sin(a))**.882
    front = ('Buff','Cornice','Carved stone','Limestone','Cornice')
    for i in range(n):
        u,p = curve(i)
        v,q = curve(i+1)
        top0,top1 = deck(u),deck(v)
        for s in (-1,1):
            d = s*bank
            face = [(u,d,p),(v,d,q),(v,d,top1),(u,d,top0)]
            bridge.face(face if s<0 else face[::-1],'Brique foraine')
            extra = .264 if i==n//2 else rng.uniform(.187,.207)
            block0,block1 = curve(i,extra),curve(i+1,extra)
            tone = rng.choice(front) if i!=n//2 else 'Carved stone'
            border = [(u,p),(v,q),block1,block0]
            bridge.prism(border,d-.038+s*(.039 if i==n//2 else .019),.076,tone)
        # The brick stops at the back of the voussoirs instead of lying on them.
        e = bank-(.0 if i==n//2 else .0193)
        bridge.face([(u,-e,p),(u,e,p),(v,e,q),(v,-e,q)],'Vaults')
    for i in (0,n):
        u,p = curve(i)
        bridge.face([(u,-bank,p),(u,bank,p),(u,bank,-.119),(u,-bank,-.119)],'Soubassement')
    if w>3.1:
        for s in (-1,1):
            bridge.light('Ocre',(x+s*w*.336,.928,.337),13.643,.431,
                         'ff963b',(x+s*w*.106,.763,rise))


def waterline(f,w,b,h,z,depth,material):
    """Six-sided cutwater with a sharper upstream nose."""
    outline = [(-w,-b),(.0,-b-depth),(w,-b),(w,b),(.0,b+depth*.77),(-w,b)]
    vs = [(x,d,z) for x,d in outline]+[(x,d,z+h) for x,d in outline]
    fs = [(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]+[tuple(range(6,12))]
    f.shape(vs,fs,material)


def flood_eye(x,rng):
    """Bore the flood relief all the way through the pier and key both rims."""
    f = bridge.child(x)
    z = deck(x)-.748
    r = .364
    hw = .5*pier
    n = 24
    vertices = []
    for i in range(n):
        a = 2.*pi*i/n
        u,v = cos(a),sin(a)
        norm = max(abs(u),abs(v))
        edge = hw*u/norm
        top = deck(x+edge) if v>=.0 else .159
        vertices.append(((edge,z+(top-z)*abs(v)/norm),(u,v)))
    for i,((ax,az),(u,v)) in enumerate(vertices):
        (bx,bz),(p,q) = vertices[(i+1)%n]
        a,b = (r*u,z+r*v),(r*p,z+r*q)
        e = bank-.0183
        f.face([(a[0],-e,a[1]),(b[0],-e,b[1]),(b[0],e,b[1]),(a[0],e,a[1])],'Vaults')
        for s in (-1,1):
            d = s*bank
            points = [(a[0],d,a[1]),(ax,d,az),(bx,d,bz),(b[0],d,b[1])]
            f.face(points if s<0 else points[::-1],'Brique foraine')
            m = r+.126
            tone = rng.choice(('Carved stone','Limestone','Cornice','Buff'))
            f.prism([a,(u*m,z+v*m),(p*m,z+q*m),b],d-.042+s*.024,.084,tone)
            if i==n//4:
                f.prism([(-.083,z+r),(.083,z+r),(.128,z+m+.083),(-.128,z+m+.083)],
                        d-.041+s*.067,.081,'Carved stone')
    height = max(.144,z-r-.436)
    waterline(f,hw+.056,bank+.094,.256,-.181,.774,'Soubassement')
    waterline(f,hw+.016,bank+.046,height,.067,.724,'Breakwater')
    waterline(f,hw+.057,bank+.113,.054,height+.067,.783,'Limestone')
    for s in (-1,1):
        h = height+.121
        v = .783 if s<0 else .603
        a,b = (-hw-.05,s*(bank+.113),h),(hw+.05,s*(bank+.113),h)
        nose = (.0,s*(bank+.113+v),h)
        apex = (.0,s*bank,h+.291)
        for points in ((a,nose,apex),(nose,b,apex),(a,apex,b)):
            f.face(points if s<0 else points[::-1],'Breakwater')
        if s>0:
            f.light('Ouïe',(.0,bank+1.037,h+.081),7.613,.393,'ffae62',(.0,bank,z+.497))


def crossing():
    rng = Random(1632)
    x = -half
    for i,w in enumerate(spans):
        span(x,w,rng)
        if i!=6:
            flood_eye(x+w+.5*pier,rng)
        x += w+pier
    first,last = -half-.6,23.43
    for end,outside in ((-half,first),(half,last)):
        a,b = sorted((end,outside))
        block(bridge,a,b,.0,bank*2.,deck(a)-.047,deck(b)-.047,2.831,'Brique foraine')
        block(bridge,a,b,.0,bank*2.+.046,.316,.316,.491,'Soubassement')
        for side in (-1,1):
            d = side*(bank+.027)
            bridge.box(end+(.137 if end>0. else -.137),d,deck(end)*.5,
                       .291,.151,deck(end),'Breakwater')
    a,b = first,last
    count = 43
    for i in range(count):
        u,v = a+(b-a)*i/count,a+(b-a)*(i+1)/count
        l,h = deck(u)+.021,deck(v)+.021
        block(bridge,u,v,.0,2.013,l,h,.126,'Ash grey')
        for s in (-1,1):
            block(bridge,u,v,s*.912,.471,l+.044,h+.044,.167,'Pavement')
            block(bridge,u,v,s*1.094,.159,l+.153,h+.153,.221,'Breakwater')
            block(bridge,u,v,s*1.094,.194,l+.176,h+.176,.044,'Limestone')
            if i%2:
                if s<0:
                    block(bridge,u+.207,v-.227,.0,.029,deck(u+.207)+.037,
                          deck(v-.227)+.037,.013,'Pale courses')
                mid = (u+v)*.5
                bridge.box(mid,s*1.091,deck(mid)+.164,.157,.207,.184,'Cornice')
                bridge.box(mid,s*1.091,deck(mid)+.267,.184,.231,.034,'Carved stone')
    for j in range(9):
        x = -17.183+4.436*j
        for s in (-1,1):
            lamp(bridge.child(x,s*.983,deck(x)+.067),.783,False,s==1 and j%2==0)
    for i in range(39):
        x = rng.uniform(-18.731,18.561)
        d = rng.choice((-1,1))*rng.uniform(.774,.875)
        visitor(bridge.child(x,d,deck(x)+.061,rng.uniform(-108.,101.)),rng,.241)


def stone_ring(f,r,z,h,mat='Cornice'):
    f.tube((.0,.0,z),(.0,.0,z+h),r,mat,n=48)


def chapel():
    rng = Random(1758)
    f = church
    # Octagonal piers carry the circular tambour. A shallow lower drum disappears
    # behind the old hospital roofs, leaving the arched windows visible above.
    profile(f,[(-.037,2.137),(.14,2.137),(.19,2.016),(2.164,2.016),
               (2.227,2.214),(2.391,2.214),(2.49,2.113),(3.97,2.113),
               (4.04,2.147)],'La Grave',48,pi/48,True)
    for h,r,tone in ((.21,2.073,'Cornice'),(2.156,2.141,'Carving'),
                     (2.32,2.253,'Buff'),(2.463,2.148,'Carved stone'),
                     (3.934,2.143,'Buff'),(4.041,2.253,'Cornice')):
        stone_ring(f,r,h,.054,tone)
    for i in range(8):
        a = .25*pi*i
        face = spoke(f,2.112,a)
        arched_pane(face.child(z=2.691),.453,1.139,pane(rng,i in (0,1,7)),
                    'Cornice','Hollow')
        arch(face.child(z=2.594,d=.061),.656,.957,.369,.057,'Brique foraine',deep=True)
        frame = spoke(f,2.075,a+pi/8,z=2.394)
        for s in (-1,1):
            u = .173*s
            frame.box(u,.0,.831,.221,.179,1.67,'La Grave')
            for z,w in ((.119,.296),(1.427,.253),(1.544,.31),(1.613,.342)):
                frame.box(u,-.051,z,w,.176,.081,'Buff')
        if i in (0,1,7):
            face.light('Tambour',(.284,-.617,2.411),6.417,.39,'ffad54',(.0,.0,3.641))
        base = spoke(f,2.023,a,z=.03)
        arched_pane(base,.907,1.934,pane(rng),'Buff','Hollow',False)
        base.box(.0,-.187,1.991,1.566,.489,.117,'Cornice')
        for s in (-1,1):
            base.box(.631*s,-.183,.999,.271,.382,2.,'La Grave')
        pediment(base.child(d=-.376,z=2.06),1.657,.361,'La Grave','Cornice',False)
    profile(f,[(4.077,2.156),(4.141,2.216),(4.177,2.213),(4.192,2.073)],
            'Weathered seam',48)
    # Slightly flattened copper cupola. Every fourth seam is a standing rib.
    def point(a,b,r=.0):
        ang = pi*.5*b
        return radial((2.087+r)*cos(ang),a,4.167+(1.613+r)*sin(ang))
    n = 56
    for i in range(n):
        a,b = i*2.*pi/n,(i+1)*2.*pi/n
        for j in range(10):
            t,u = .091*j,.091*(j+1)
            tone = rng.choice(('Copper tiles','Verdigris','Copper tiles','Copper tiles','Jade'))
            f.face([point(a,t),point(b,t),point(b,u),point(a,u)],tone)
        for j in range(10):
            t,u = .091*j,.091*(j+1)
            off = .026 if i%4==0 else .009
            half_angle = .013 if i%4==0 else .007
            edge = 'Weathered seam' if i%4==0 else 'Copper seam'
            f.face([point(a-half_angle,t,off),point(a+half_angle,t,off),
                    point(a+half_angle,u,off),point(a-half_angle,u,off)],edge)
            if i%4==0:
                f.face([point(a-half_angle,t),point(a-half_angle,t,off),
                        point(a-half_angle,u,off),point(a-half_angle,u)],edge)
    lantern = f.child(z=5.734)
    profile(lantern,[(-.089,.39),(.0,.393),(.019,.434),(.079,.434),
                     (.112,.348),(.133,.348)],'Old copper',24,closed=True)
    profile(lantern,[(.1,.238),(.493,.238)],'Boat windows',16)
    for i in range(8):
        cap = spoke(lantern,.283,.25*pi*i,z=.084)
        cap.tube((.0,.0,.0),(.0,.0,.437),.044,'Copper roof',.034,n=8)
        cap.tube((.0,.0,.359),(.0,.0,.406),.059,'Copper seam',n=8)
    profile(lantern,[(.447,.333),(.491,.397),(.527,.391),(.539,.326),
                     (.633,.297),(.727,.177),(.753,.077)],'Copper tiles',24,closed=True)
    finial(lantern.child(z=.745),.051,.32)


def quays():
    # The riverbank joins the distant slope at a fixed world depth.
    rear = [(x,9.6,high) for x in (56.,-56.)]
    # Bake the fountain paving onto its ground, including the circular
    # inlays that would obscure a separate chart of the bare pavement.
    road = city.child(name='Road bed')
    road.face([(-56.,.0,high),(56.,.0,high)]+rear,'Pavement')
    road.box(.0,-.026,1.357,112.,.254,.084,'Limestone')
    # Short bays retain the bond in the stonework along the waterline.
    wall = city.child(name='Quai • Saint-Cyprien')
    for i in range(16):
        x = (i-7.5)*7.
        wall.box(x,.031,.534,7.,.26,1.611,'Quay wall')
        wall.box(x,-.103,.123,7.,.033,.293,'Soubassement')


def eaves(f,w,b,rise,tone,rng,n=1):
    inset = min(.417*w,.371*b)
    hip(f,w,b,rise,tone,inset)
    f.box(.0,.0,-.017,w,b,.053,'Dark tile')
    f.box(.0,.0,-.077,w-.077,b-.067,.073,'Cornice')
    a,b = .5*w,.5*b
    f.tube((-a+inset,.0,rise),(a-inset,.0,rise),.041,'Clay',n=6)
    for u in (-1,1):
        for v in (-1,1):
            f.tube((a*u,b*v,.0),((a-inset)*u,.0,rise),.033,'Ochre tile',n=5)
    for i in range(n):
        position = (i+rng.uniform(.276,.724))/n
        x = (w-inset*1.97)*(position-.5)
        d = b*rng.uniform(-.52,.59)
        z = rise*(1.-abs(d)/b)
        h = rng.uniform(.317,.581)
        f.box(x,d,z+.157,.231,.219,h+.244,'Terre cuite')
        h = z+.29+h*.5
        f.box(x,d,h,.284,.26,.049,'Sandstone')
        for s in (-1,1):
            f.tube((x+.061*s,d,h+.014),(x+.061*s,d,h+.093),.047,'Clay',n=6)


def sash(f,w,h,glass,rng,trim='Cornice',shutters=None,detail=True):
    f.box(.0,.0,.0,w+.089,.031,h+.088,trim)
    panel(f,.0,-.021,.0,w+.039,h+.037,'Hollow')
    panel(f,.0,-.029,.0,w,h,glass)
    if detail:
        panel(f,.0,-.033,.0,.019,h,'Pale courses')
        for z in (-.167*h,.167*h):
            panel(f,.0,-.037,z,w,.012,'Pale courses')
        f.box(.0,-.024,-.5*h-.023,w+.104,.119,.047,trim)
    if shutters:
        for s in (-1,1):
            g = f.child(x=s*(.5*w+.043),d=-.032,turn=s*rng.uniform(-7.,29.))
            g.box(.21*s*w,.0,.0,.424*w,.033,h+.069,shutters)
            if detail:
                for z in (-.34*h,.34*h):
                    panel(g,.21*s*w,-.019,z,.382*w,.026,'Old copper')


def hospital_wing(f,w,b,h,n,roof,body,rng,center=False):
    """Warm Toulousain brick, repeated narrow lights and a tiled hip."""
    f.box(.0,.0,.5*h,w,b,h,body)
    rise = .496 if center else .419
    eaves(f.child(z=h),w+.19,b+.191,rise,roof,rng,3 if center else 1)
    for z in (.027,.471*h,h-.163):
        f.box(.0,.0,z,w+.057,b+.073,.067,'Buff' if center else 'Carving')
    for face,span,rows in ((f.child(d=-b*.5),w,n),(f.child(x=w*.5,turn=90.),b,4),
                           (f.child(x=-w*.5,turn=-90.),b,4)):
        is_front = rows==n
        pitch = span/rows
        for j in range(rows):
            u = (j+.5)*pitch-span*.5
            if center and is_front and abs(u)<.771:
                continue
            window = face.child(u)
            gallery = pane(rng)
            sash(window.child(z=h*.226),.423*pitch,h*.266,gallery,rng,
                 'Buff' if center else 'Carved stone',detail=is_front)
            sash(window.child(z=h*.668),.417*pitch,h*.257,pane(rng),rng,
                 'Buff',detail=is_front)
            if is_front and center:
                panel(window,.0,-.007,.872*h,.17,.096,'Hollow')
                for z in (.367,.941):
                    panel(window,pitch*.37,-.006,h*z,.031,.033,'Shadow')
    if center:
        centre = f.child(d=-.5*b)
        centre.box(.0,-.046,h*.474,1.694,.106,h*.947,'Gabare')
        arched_pane(centre.child(d=-.109,z=.167),1.07,h-.321,panes[3],
                    'Cornice','Old copper')
        for s in (-1,1):
            centre.box(.734*s,-.104,h*.451,.143,.137,h*.933,'Carving')
            centre.box(.734*s,-.131,h-.18,.204,.19,.151,'Cornice')
            f.box((w*.5-.069)*s,-.5*b,h*.5,.161,.107,h-.267,'Toulouse brick')
        centre.light('Verrière',(.0,-.841,.079),2.31,.271,'ffa85a',(.0,.0,h*.81))


def hotel_dieu():
    """The old hospital stands in the river between the bridgehead and the dome."""
    rng = Random(1679)
    f = city.child(.8,-.16,high,name='Hôtel-Dieu Saint-Jacques')
    w,b,h = 6.9,2.297,2.237
    f.box(.0,1.1,-.714,w+.087,2.487,1.483,'Quay wall')
    f.box(.0,-.144,-.143,w+.061,.113,.127,'Sandstone')
    f.box(.0,-.173,-1.236,w+.129,.121,.316,'Soubassement')
    for i in range(11):
        sash(f.child(x=(i-5)*.611,d=-.15,z=-.627),
             .197,.239,pane(rng),rng,'Carving',detail=False)
    hospital_wing(f.child(d=b*.5),w,b,h,13,'Dark tile','Hôtel-Dieu',rng,True)
    hospital_wing(f.child(.4,3.7,.0,90.),2.9,2.1,2.061,5,
                  'Maroon','Terre cuite',rng)
    # The flagged spur in the Garonne is the surviving pier of the old bridge.
    stump = f.child(.0,-.853,-high)
    waterline(stump,.642,.573,1.061,-.131,.391,'Soubassement')
    waterline(stump,.559,.537,.296,.93,.331,'Quay wall')
    waterline(stump,.576,.54,.101,1.221,.367,'Limestone')
    for i in range(7):
        x = (i-3)*.156
        z = rng.uniform(.031,.231)
        stump.box(x,.16,1.299+z*.5,.142,.447,z,'Breakwater')


def hospice():
    rng = Random(1845)
    f = city.child(7.3,2.893,high,name='Hospice de La Grave')
    w = 4.2
    hospital_wing(f,w,1.95,1.59,7,'Russet tile','Hôtel-Dieu',rng)
    wing = f.child(.5*w+1.108,-.093,.0,90.)
    hospital_wing(wing,2.941,2.077,1.911,5,'Clay','Terre cuite',rng)
    door = f.child(.5*w+1.108,-1.579)
    arch(door,.473,.547,.227,.069,'Sandstone','Walnut',deep=True)
    oculus(door.child(z=1.407),.151,.173,panes[4])
    f.box(-.5*w-.241,-.031,.651,.417,1.866,1.321,'Terre cuite')
    f.box(-.5*w-.241,-.031,1.327,.473,1.933,.114,'Clay')
    for x in (-.5*w+.124,.5*w-.11):
        f.box(x,-1.031,.719,.159,.144,1.419,'Gabare')
    path = f.child(.0,-1.471)
    for i in range(4):
        path.box(-1.191,-.067*i,.139-.043*i,.993,.611,.069,'Pale courses')


def clocher():
    """Saint-Nicolas, with the twin mitre arches of the octagonal belfry."""
    f = city.child(-2.3,13.1,high,10.49,name='Église Saint-Nicolas')
    f.box(.0,2.361,1.317,2.771,5.261,2.661,'Toulouse brick')
    hip(f.child(d=2.361,z=2.648),2.951,5.441,.497,'Maroon')
    for side in (-1,1):
        wall = f.child(1.3855*side,2.361,.0,90.*side)
        for i in range(5):
            wall.box((i-2)*1.227,-.087,1.147,.187,.231,2.327,'Gabare')
            if i<4:
                arch(wall.child((i-1.5)*1.227,-.007,.697),.317,.947,.361,.053,'Buff',
                     panes[(2*i+1)%7],pointed=True)
        arch(f.child(1.157*side,-.277,.697),.211,.947,.297,.047,'Buff',panes[4],pointed=True)
    f.box(.0,.0,1.522,1.847,1.844,3.061,'Terre cuite')
    for s in (-1,1):
        f.box(.832*s,-.914,1.489,.187,.167,2.978,'Toulouse brick')
        f.box(.832*s,-.914,2.857,.229,.211,.087,'Buff')
        sash(f.child(.324*s,-.934,2.502),.137,.429,panes[1],Random(1325),
             'Gabare',detail=False)
    arch(f.child(d=-.967,z=.019),.881,1.347,.579,.134,'Gabare','Pitch',pointed=True)
    oculus(f.child(d=-.951,z=2.57),.133,.143,'Hollow','Carving')
    f.box(.0,-.047,3.06,1.937,1.937,.137,'Buff')
    for level in range(2):
        h = 3.116+level*.84
        g = f.child(z=h)
        profile(g,[(.0,.969),(.059,.976),(.136,.894),(.723,.894),
                   (.77,.936),(.811,.956),(.859,.961)],'Terre cuite',8,pi/8,True)
        profile(g,[(.724,.913),(.771,.969),(.799,.967)],'Cornice',8,pi/8)
        for i in range(8):
            face = spoke(g,.827,pi*.25*i,z=.15)
            for side in (-1,1):
                p = face.child(x=side*.151)
                p.prism([(-.113,.0),(.113,.0),(.113,.354),(.0,.47),(-.113,.354)],
                        -.011,.01,'Arch shade')
                for s in (-1,1):
                    p.beam((.124*s,-.021,.359),(.0,-.021,.499),.043,.061,'Cornice')
                if i in (0,1,7):
                    p.box(.0,-.024,.204,.131,.014,.113,'Gilt')
    profile(f,[(4.793,.957),(4.847,.961),(5.371,.109),(5.391,.046)],'Dark tile',8,pi/8,True)
    finial(f.child(z=5.387),.044,.23)
    for s in (-1,1):
        f.light('Clocher',(1.137*s,-2.314,2.217),8.713,.337,'ffb463',(.231*s,-.871,4.317))


def plane(f,h,r,rng,close=False):
    """Forked platanes with light, mottled bark and sunlit edges."""
    crown = f.child(name='Crown clusters • Garonne')
    first = len(crown.parts.faces)
    bark = rng.choice(('Plane tree','Trunk','Plane tree'))
    lean = (rng.uniform(-.16,.179),rng.uniform(-.108,.119),h*.446)
    f.tube((.0,.0,-.094),lean,.041*h,bark,.027*h,n=7)
    golden = rng.choice((0,0,1,1,1,2))
    start = rng.random()*2.*pi
    detail = Random(round(9773*h+463*r))
    for i in range(16 if close else 10):
        a = start+i*2.399
        t = (i+.5)/(16 if close else 10)
        u = (1.-.609*t)*rng.uniform(.48,.971)*r
        x,d = (lean[0]+u*cos(a),lean[1]+u*sin(a))
        z = (.514+.439*t)*h+rng.uniform(-.146,.121)
        spread = rng.uniform(.367,.594)*r*(1.-.168*t)
        if i<5:
            elbow = (lean[0]+.644*u*cos(a),lean[1]+.644*u*sin(a),.5*h)
            # The fork sits inside the broad crown. Baking it with the
            # leaves keeps thin branches behind them in the oblique views.
            crown.tube(lean,elbow,.026*h,bark,.017*h,n=5)
            crown.tube(elbow,(x,d,z+.11),.018*h,bark,.007*h,n=5)
            if i<2 and close:
                crown.tube(elbow,(x+.061,d-.247,z-.141),.011*h,bark,.006*h,n=4)
        tone = min(6,golden+int(2.641*t)+rng.randint(0,2))
        mat = 'Plane leaf %d'%tone
        crown.spray(x,d,z,spread,1.119*spread,1.081*spread,mat,rng,n=7,close=close)
        if close or not i%2:
            for j in range(13 if close else 4):
                q = a+j*2.411
                p = (x+spread*.913*cos(q),d+spread*.879*sin(q),z+rng.uniform(-.139,.097))
                if j%3==0:
                    v = spread*rng.uniform(.29,.473)
                    crown.lump(*p,v,v*.913,v*.826,mat,rng,n=5,bands=2)
                leaf(crown,p,rng.uniform(.087,.16),.053,q,rng.uniform(-.161,.106),mat)
        if r>.817:
            for j in range(7):
                q = a+j*2.399
                phi = detail.uniform(-.471,1.283)
                radius = spread*cos(phi)
                p = x+.872*radius*cos(q),d+.956*radius*sin(q),z+.933*spread*sin(phi)
                v = spread*detail.uniform(.173,.387)
                shade = min(6,max(0,tone+detail.choice((-1,0,0,1))+int(phi>.429)))
                paint = 'Plane leaf %d'%shade
                crown.lump(*p,v,1.11*v,.88*v,paint,detail,n=5,bands=2)
                leaf(crown,p,v,.481*v,q,.393*v,paint)
    crown.finish_crown(first)


def poplar(f,h,r,rng):
    crown = f.child(name='Crown clusters • Garonne')
    first = len(crown.parts.faces)
    u,v = rng.uniform(-.139,.121),rng.uniform(-.109,.103)
    fork = (.293*u,.293*v,h*.271)
    f.tube((.0,.0,-.046),fork,h*.017,'Trunk',.014*h,n=6)
    crown.tube(fork,(u,v,h*.943),h*.014,'Trunk',.007*h,n=6)
    high = rng.choice((1,1,0,2))
    for i in range(13):
        a = i*2.399
        t = (i+.5)/13
        s = sin(pi*(t+.146)*.853)
        w = rng.uniform(.443,.719)*r*s
        x,d = u*t+w*cos(a),v*t+w*sin(a)
        z = (.34+.617*t)*h
        if i<5:
            crown.tube((u*t,v*t,z-.167*h),(x,d,z),.013*h,'Plane tree',.004*h,n=4)
        tone = min(6,high+int(3.536*t)+rng.randint(0,2))
        mat = 'Poplar leaf %d'%tone
        crown.spray(x,d,z,w*.939,w*.87,h*(.116+.061*s),mat,rng)
    crown.finish_crown(first)


def cours():
    rng = Random(1852)
    f = city.child(z=high,name='Quai de l’Exil-Républicain')
    for x,h,r in ((4.571,2.616,.397),(5.013,2.976,.379),
                  (6.217,2.904,.347),(6.731,2.37,.352),
                  (8.57,2.861,.407),(9.36,3.157,.351),(10.413,2.547,.343)):
        poplar(f.child(x,.356+rng.uniform(.0,.267)),h,r,rng)
    for x,d,h,r in ((11.187,1.017,2.347,.98),(12.567,1.221,2.819,1.117)):
        plane(f.child(x,d),h,r,rng)
    # Cours Dillon: planes in two rows above the river, upstream of the bridge.
    for i in range(17):
        x = -7.971-1.113*i
        plane(f.child(x+rng.uniform(-.191,.187),(.947 if i%2 else 2.963)+rng.uniform(-.173,.206)),
              rng.uniform(1.917,2.731),rng.uniform(.791,1.117),rng)
    for a,b in ((-41.,-5.78),(-3.44,-2.67),(4.28,41.)):
        f.box(.5*(a+b),-.031,.09,b-a,.144,.196,'Quay wall')
        f.box(.5*(a+b),-.031,.207,b-a,.173,.059,'Pale courses')
    for i in range(10):
        x = i*2.737+5.531
        lamp(f.child(x,.096),.671,False,i<5)
        bench(f.child(x+.637,.161))
    for i in range(12):
        x = -7.017-2.619*i
        lamp(f.child(x,.096),.671,False,i<3)
        if i%2:
            bench(f.child(x-.761,.161))
    for j in range(41):
        x = rng.uniform(4.891,19.681) if j<25 else rng.uniform(-22.7,-6.4)
        visitor(f.child(x,rng.uniform(.853,1.171),.0,rng.uniform(-97.,117.)),rng,.234)


def rive(x,d):
    """Depth behind the quay wall, whatever the turn of the far bank."""
    return cs*(d-origin[1])-sn*(x-origin[0])


def clocher_mur(h,wall='c0705a'):
    """A Toulousain parish church: the front is one tall gable, pierced for its bells."""
    b = city_parts()
    w,t = .4*h,.12*h
    outline = [(-w/2,0),(w/2,0),(w/2,.78*h),(.31*w,.8*h),(.31*w,.92*h),(0,h),(-.31*w,.92*h),(-.31*w,.8*h),(-w/2,.78*h)]
    n = len(outline)
    b.add([(x,y,z) for y in (-t/2,t/2) for x,z in outline],
          [tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i+n,(i+1)%n+n,(i+1)%n,i) for i in range(n)],wall)
    for x,z,q in ((-.24*w,.58*h,.14*h),(.24*w,.58*h,.14*h),(0,.79*h,.12*h)):
        for a in (.0,pi):
            bd._pane(b,.0,.0,a,.51*t,x if a==0 else -x,z,.2*w,q,'smoke',steps=3)
    b.block(.0,.0,.47*h,1.1*w,1.2*t,.03*h,'ead2ac')
    b.block(.0,.62*h,.16*h,1.02*w,1.2*h,.32*h,'cf7a5b')
    b.add([(s*.56*w,y,.32*h) for y in (.03*h,1.24*h) for s in (-1,1)]+[(.0,y,.42*h) for y in (.03*h,1.24*h)],
          [(1,3,5,4),(2,0,4,5),(0,1,4),(3,2,5)],'c4694c')
    return b


def beluga(l):
    """The whale-backed freighter that carries wings and fuselages between the plants."""
    b = city_parts()
    white,blue = 'f6f3ec','2f5f9c'
    def body(rows,mat,n=12):
        vs = [(x*l,q*l*cos(k*2*pi/n),z*l+q*l*sin(k*2*pi/n)) for x,z,q in rows for k in range(n)]
        b.add(vs,[(i*n+k,i*n+n+k,i*n+n+(k+1)%n,i*n+(k+1)%n) for i in range(len(rows)-1) for k in range(n)],mat)
    def fin(outline,t):
        n = len(outline)
        b.add([(x*l,y,z*l) for y in (-t*l,t*l) for x,z in outline],
              [tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i+n,(i+1)%n+n,(i+1)%n,i) for i in range(n)],blue)
    def wing(points):
        b.add([tuple(l*q for q in p) for p in points],[(0,1,2,3),(3,2,1,0)],'c3cbd3')
    body([(-.5,.078,.008),(-.47,.08,.026),(-.41,.084,.041),(-.3,.086,.046),(.2,.086,.046),(.36,.11,.03),(.5,.132,.01)],white)
    body([(-.4,.11,.01),(-.36,.128,.05),(-.28,.146,.072),(-.16,.15,.077),(.08,.15,.077),(.22,.138,.054),(.33,.124,.02)],white)
    fin(((.31,.13),(.47,.13),(.52,.33),(.44,.33)),.006)
    for s in (-1,1):
        b.block(-.462*l,s*.018*l,.092*l,.028*l,.02*l,.014*l,'smoke')
        wing(((-.1,s*.04,.07),(.07,s*.04,.07),(.2,s*.45,.1),(.14,s*.45,.1)))
        wing(((.4,s*.01,.15),(.5,s*.01,.15),(.55,s*.16,.16),(.5,s*.16,.16)))
        b.tube((-.1*l,s*.15*l,.05*l),(.0,s*.15*l,.05*l),.026*l,blue,n=8)
        b.vertical(.03*l,s*.04*l,0,.06*l,.011*l,'smoke',n=5)
    b.vertical(-.38*l,0,0,.06*l,.009*l,'smoke',n=5)
    return b


def hangar(w,l,h):
    """An assembly hall with a low vault and a blue band over its sliding doors."""
    b = city_parts()
    b.block(.0,.0,.36*h,w,l,.72*h,'e6e8ea')
    vs = [(.5*w*cos(k*pi/8),y,.72*h+.28*h*sin(k*pi/8)) for y in (-l/2,l/2) for k in range(9)]
    b.add(vs,[tuple(range(9)),tuple(range(17,8,-1))]+[(k,k+9,k+10,k+1) for k in range(8)],'cdd3d8')
    b.block(.0,-.5*l,.66*h,1.002*w,.02*h,.1*h,'2f5f9c')
    for i in range(6):
        b.block((i-2.5)*w*.158,-.503*l,.29*h,.15*w,.02*h,.56*h,'9fb0bd' if i%2 else 'honey')
    return b


garonne_amont = ((-80.,13.),(-52.,21.),(-38.,30.),(-31.,41.),(-27.4,54.),(-26.8,62.),(-26.6,68.),(-28.6,86.),(-33.,104.),(-42.,124.))


def suburbs(x):
    """Where the houses end. Sunflowers reach into the town on both sides of the dome."""
    return 61.-11.*exp(-((x+4.6)/3.6)**2)-13.*exp(-((x-10.8)/3.8)**2)


def plaine():
    """The left bank from the roofs of Saint-Cyprien to the terraces of the Garonne."""
    for x,d,w,l,a in ((.8,1.,7.3,2.6,0.),(1.2,3.6,2.6,3.4,0.),(7.3,2.9,5.2,2.4,0.),(10.51,2.8,2.6,3.5,0.),
                      (2.06,7.44,5.2,5.2,0.),(-2.3,13.1,2.6,2.6,10.5),(-2.73,15.42,3.4,6.,10.5),(-5.1,6.6,2.9,2.9,0.)):
        town.reserve(*world(x,d),w,l,radians(turn+a))
    # The Garonne comes round the foot of Pech David, past the island with the stadium.
    town.river(garonne_amont[:6],8.6)
    town.island(-27.6,57.,4.8,21.,.06,trees=18)
    town.reserve(-28.,49.4,6.,8.)
    # Avenues fan out over the plane trees of the boulevard that closes the old suburb.
    town.avenue([(27.,17.),(12.,22.),(-8.,28.),(-21.,32.)],1.9)
    town.avenue([(-4.4,13.2),(-4.5,24.),(-3.2,48.),(-1.4,66.)],1.7)
    town.avenue([(8.6,12.4),(12.,30.),(15.6,50.),(18.6,64.)],1.6)
    town.avenue([(-15.,14.),(-15.6,30.),(-17.4,48.),(-19.6,64.)],1.4)

    def skyline(u,top,parts,a=.3,**look):
        town.put(parts,*town.spot(u,top),a,**look)
    def slab(h,w,l,tone='e3cdb0'):
        return bd.skyscraper(h,w,l,style='slab',tone=tone,pitch=.15,storey=.17,podium=False)
    town.put(bd.stadium(4.4,3.6,1.1,masts=4,tone='e9e4da'),-27.7,55.,.1,name='Stadium',flood=.4)
    # Le Mirail: long blocks that meet three by three.
    for u,top,h,a in ((-11.2,.4222,1.7,.3),(-8.9,.4206,1.9,.95),(-4.9,.4212,1.9,.1),(-2.6,.4196,1.6,.7)):
        x,d = town.spot(u,top)
        for k,w in enumerate((2.9,2.5,2.1)):
            q = a+k*2.094
            town.put(slab(h-.22*k,w,.45),x+.54*w*cos(q),d+.54*w*sin(q),q,name='Le Mirail',clear=.1)
    # The bar of Les Arènes, 230 m long, towers over its neighbours.
    for i in range(4):
        skyline(11.9+.86*i,.4262-.0004*i,slab(2.3-.1*(i%2),1.5,.6,'e8d6c0'),.16-.1*(i%2),name='Le Cristal')
    for u,top,a in ((-12.6,.4334,.35),(6.1,.4329,.5),(9.6,.4262,-.3)):
        skyline(u,top,clocher_mur(2.3),a,name='Clocher-mur',flood=.12)
    skyline(20.8,.4157,hangar(5.6,4.,1.6),.16,name='Airbus')
    skyline(17.5,.4212,beluga(4.6),.2,name='Beluga',haze=.1)
    draw = Random(1911)
    def field(x,d):
        return x<-19. and d<50. or x*town.lens.scale(d)>13. and d>33.
    # Open lawns: no hedges on the airfield, few trees on the river meadow.
    plant = town.tree
    town.tree = lambda x,d,r,z=None: None if field(x,d) and (x>0. or draw.random()<.5) else plant(x,d,r,z)
    def quarters(x,d):
        if field(x,d):
            return 'field'
        if d<33.-.2*x:
            return 'square' if draw.random()<.07 else 'old'
        return draw.choice(('quarter','quarter','quarter','old','villas','park') if d<50. else
                           ('quarter','villas','villas','park'))
    town.fill(quarters,where=lambda x,d: rive(x,d)>6.7 and d<suburbs(x),floors=(2,3,3,4),roof=('hip','gable','hip'),
              old=('gable','hip','gable'),rise=.2,walls=('d98f6e','cf7a5b','e6b28c','f0d9b6','dc9b7d','efe0c8','c46f52'),
              roofs=('c4674a','b3573f','cf7a58','a9523c','d08a68'),trees=('55703a','71893f','466234','8a9a4c'),
              leafy=.75,cypress=.05,pines=.04,crops=('8d9c53','809350','9aa25a'),lamps=7,apron=.3,lit=.42,glow=.8)
    town.stats()


def sunflowers():
    """Fields and poplars as far as the first hills, painted on the sky."""
    land = bd.City('Plaine de la Garonne',1927,near=46.,far=123.,level=0.,top=skyfoot,turn=.3,shrink=.42,cell=(7.4,6.6),
                   storey=.36,pitch=.28,street=.07,warp=.24,haze=(.03,.24),paint=46.)
    land.base = town.base
    land.river(garonne_amont[5:],8.6,trees=False)
    land.spark = lambda *place: None
    # Nothing painted may stand in front of the modelled hangars.
    plant = land.tree
    land.tree = lambda x,d,r,z=None: None if d<84. and x*land.lens.scale(d)>12. else plant(x,d,r,z)
    draw = Random(1927)
    ground = [(x,d,town.base(d)-.5) for d in range(46,128,3) for x in (-90.,90.)]
    mesh('Valley • Plaine',[xyz(*p) for p in ground],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(ground)//2-1)],
         bd._matter('94a05a',land.haze,land.sky))
    land.fill(lambda x,d: draw.choices(('field','copse','villas'),(.93,.04,.03 if d>84. else .0))[0],where=lambda x,d: d>suburbs(x),
              crops=('f6b013','f3b81c','e3c065','7f9a48','f8b80f','a9ad58','f0ac1a'),paving='9a9c62',lawn='8a9a54',
              walls=('e6c3a0','d99a7a'),roofs=('c4674a','b3573f'),trees=('55733c','6f8a42','7f9448'),cypress=.85,
              leafy=.35,lamps=0,glow=.05)


def pyrenees():
    """The chain from Mont Valier to the Ossau as Toulouse sees it, by bearing and apparent height."""
    chain = ((181.5,1.23),(197.9,1.29),(204.7,1.22),(210.8,1.03),(216.6,.95),(218.2,.88),(221.,.82),(228.5,.61),
             (229.8,.78),(231.9,.72),(239.6,.47),(241.7,.3),(248.1,.04))
    bd.mountains('Pyrénées',bd.panorama([(b,a,1.) for b,a in chain],228.,tall=3.),d=208.,foot=skyfoot-.001,haze=.36,
                 sky=.1,snow=1.25,treeline=.34,rugged=.95,seed=9)
    midi = bd.mountains('Pic du Midi',[(-34,-2),(1.4,-1),(2.6,.2),(3.4,.75),(4.1,1.),(4.7,1.3),(5.4,2.),(6.,1.5),(6.7,1.15),
                                       (7.5,.75),(8.4,.5),(9.6,.2),(11,-1),(34,-2)],d=198.,foot=skyfoot-.001,haze=.3,
                        sky=.08,snow=1.05,treeline=.36,rugged=1.,seed=3,detail=.8)
    x,d,z = midi.crest(5.4)
    b = city_parts()
    b.block(x-.1,d,z+.05,.9,.4,.22,'e7e2d8')
    b.vertical(x+.32,d,z,z+1.1,.045,'d8d4cc',n=5)
    b.block(x+.32,d-.06,z+1.1,.1,.1,.1,bd._spark('ff8a5a',6.))
    bd.put(b,'Observatoire',.0,.0,.0,haze=.24,paint=True)
    bd.hills('Comminges',[(-34,.3),(-26,.4),(-19,.26),(-13,.36),(-8,.22),(-3,.32),(2,.2),(7,.3),(11,.46),(15,.72),
                          (19,.62),(24,.9),(34,.7)],d=172.,foot=skyfoot,haze=.34,sky=.08,woods=('5a7560','8f9c66'),
             seed=6,lights=40,detail=.8)


def pech_david():
    """The bluff over the Garonne, with the hospital, the mast and the cable car down to the river."""
    hill = bd.hills('Pech David',[(-34,2.5),(-28,2.7),(-23.5,2.45),(-20.4,2.3),(-18.,1.7),(-16.4,.8),(-15.2,.1),(-14.,-1.),
                                  (34,-2)],d=112.,foot=.416,haze=.2,seed=5,rugged=.35,lights=60,spread=5.,
                    detail=.8)
    for u,w,h in ((-22.6,3.4,1.5),(-21.2,1.5,2.),(-24.2,2.2,1.2)):
        bd.put(bd.skyscraper(h,w,.8,style='slab',tone='ece5d8',pitch=.16,storey=.18,podium=False),
               'CHU Rangueil',*hill.crest(u),.1,haze=.18,paint=True)
    x,d,z = hill.crest(-26.4)
    bd.put(bd.tv_tower(3.4,lattice=True),'Tour TDF',x,d,z,haze=.2,paint=True)
    b = city_parts()
    steel,cable = 'e8e6e1','5d6470'
    lens = town.lens
    way = []
    for u,top,h in ((-19.6,None,.9),(-16.9,.4095,2.6),(-14.6,.4135,2.6),(-12.2,.4155,.9)):
        if top is None:
            p = hill.crest(u)
        else:
            q = 108.
            p = lens.at(u,top,q)
            p = p[0],q,p[1]
        way.append((p[0],p[1]-.3,p[2]+h))
        if h>1.:
            for s in (-1,1):
                b.tube((p[0]+.3*s,p[1]-.3,p[2]-.4),(p[0],p[1]-.3,p[2]+h),.09,steel,n=5)
            b.block(p[0],p[1]-.3,p[2]+h,.9,.3,.14,steel)
        else:
            b.block(p[0],p[1],p[2]+.4,1.9,1.2,.9,steel)
            b.block(p[0],p[1]-.62,p[2]+.45,1.6,.04,.4,'honey')
    for (x0,d0,z0),(x1,d1,z1) in zip(way,way[1:]):
        def at(t):
            return x0+(x1-x0)*t,d0+(d1-d0)*t,z0+(z1-z0)*t-1.1*t*(1-t)
        for k in range(8):
            b.tube(at(k/8),at((k+1)/8),.035,cable,n=3)
        for t in (.28,.68):
            x,d,z = at(t)
            b.block(x,d,z-.36,.42,.4,.42,'c8372d' if t<.5 else 'f4f1ea')
            b.block(x,d-.21,z-.32,.34,.02,.18,'smoke')
    bd.put(b,'Téléo',.0,.0,.0,haze=.12,paint=True)


skyfoot = .404
town = bd.City('Saint-Cyprien',1208,start=10.2,near=13.,far=125.,level=high-.03,top=skyfoot,turn=-.2,shrink=.27,
               cell=(7.8,6.8),storey=.55,pitch=.4,haze=(.03,.4))


def maison(f,w,b,h,n,tone,roof,rng,close=True,rear=False):
    """Low, warm row houses, their shutter colours cut from the pastel palette."""
    f.box(.0,.0,h*.5,w,b,h,tone)
    f.box(.0,.0,.066,w+.029,b+.039,.134,'Quay wall')
    rise = rng.uniform(.367,.617)
    eaves(f.child(z=h),w+.134,b+.114,rise,roof,rng,rng.randint(0,2))
    wood = rng.choice(('Sky blue','Celadon','Emerald','Pale blue','Pastel','Bordeaux','Old copper'))
    bays = max(3,round(w/.684))
    pitch = w/bays
    floor = (h-.1)/n
    front = f.child(d=-b*.5)
    back = f.child(d=b*.5,turn=180.)
    for level in range(n):
        z = (level+.489)*floor
        for i in range(bays):
            x = (i+.5)*pitch-.5*w
            if rear:
                sash(back.child(x,.0,z),pitch*.323,floor*.529,pane(rng),rng,
                     'Cream paint',wood if level>0 else None,close)
            if not level and i==0:
                entry = front.child(x,-.004)
                arch(entry,.54*pitch,.56*floor,.17,.046,'Carving','Walnut',n=6)
                panel(entry,.0,-.014,.33*floor,.036,.647*floor,'Hollow')
                continue
            shutters = wood if (close and level) or rng.random()<.391 else None
            sash(front.child(x,.0,z),pitch*.337,floor*.536,pane(rng),rng,
                 'Cornice' if wood!='Celadon' else 'Cream paint',shutters,close)
            if close and level and rng.random()<.387:
                front.box(x,-.101,z-.221*floor,.47*pitch,.147,.067,'Maroon')
                front.lump(x,-.137,z-.153*floor,.223*pitch,.053,.051,'Moss',rng,n=5)
                for k in range(4):
                    mat = rng.choice(('Berries','Carnation','Lilac','Butter'))
                    front.lump(x+(k-1.5)*.091*pitch,-.167,z-.137*floor,
                               .032,.029,.037,mat,rng,n=5,bands=2)
        for side in (-1,1):
            side_wall = f.child(x=.5*w*side,turn=90.*side)
            for j in range(3):
                sash(side_wall.child((j-1)*b*.278,.0,z),.23,h*.52/n,
                     pane(rng),rng,'Carving',None,False)
    if close and rng.random()<.557:
        apron = front.child(z=floor*.838)
        for i in range(2*bays):
            x = (i*.5+.25)*pitch-w*.5
            cloth = 'Sail' if i%2 else wood
            apron.face([(x+t*pitch*.253,d,z) for t,d,z in
                       ((-1.,-.277,-.119),(1.,-.277,-.119),(1.,.0,.0),(-1.,.0,.0))],cloth)
            panel(apron,x,-.279,-.157,pitch*.501,.083,cloth)


def water_tower():
    """The round brick Château d’Eau by the western bridgehead."""
    f = city.child(-5.1,6.6,high,name='Château d’Eau')
    r = 1.066
    profile(f,[(.0,r+.186),(.326,r+.186),(.39,r),(3.141,r),(3.241,r+.157),
               (3.287,r+.157),(3.34,r+.067),(3.987,r+.067),(4.117,r+.14)],
            'Toulouse brick',32,0.,True)
    for z,w in ((.374,r+.163),(2.617,r+.047),(3.276,r+.161),(4.091,r+.169)):
        stone_ring(f,w,z,.067)
    for i in range(16):
        small = spoke(f,r+.066,i*pi/8.,3.417)
        arch(small,.167,.361,.084,.033,'Buff',panes[i%7])
        if i%4==0:
            tall = spoke(f,r,i*pi/8.,.733)
            arch(tall,.211,1.36,.114,.046,'Carving',panes[(i+3)%7])
    profile(f,[(4.114,r+.181),(4.183,r+.19),(4.666,.139),(4.763,.077)],
            'Dark tile',24,0.,True)
    f.lump(.0,.0,4.746,.077,.077,.084,'Old copper',n=8)
    for s in (-1,1):
        f.light('Château d’Eau',(1.291*s,-2.713,.291),11.317,.361,'ffb05a',(.257*s,-.961,2.671))


def pink_city():
    rng = Random(1849)
    tones = ('Terre cuite','Ochre wash','Gabare','Toulouse brick','Hôtel-Dieu','Rose','Butter')
    roofs = ('Ochre tile','Dark tile','Maroon','Russet tile','Clay')
    for a,b,row in ((11.757,39.,4.13),(-40.5,-7.8,4.876)):
        x = a
        while x<b-.11:
            width = min(rng.uniform(2.24,3.963),b-x)
            if width<1.451:
                break
            d = row+rng.uniform(-.384,.417)
            n = rng.choice((3,3,3,4))
            h = n*rng.uniform(.677,.861)
            depth = rng.uniform(2.109,2.683)
            u = x+width*.5
            detail = abs(u)<29.
            f = city.child(u,d,high,rng.uniform(-1.13,1.66),name='Saint-Cyprien • Maisons')
            maison(f,width,depth,h,n,rng.choice(tones),rng.choice(roofs),rng,detail)
            x += width+rng.uniform(.149,.319)
    water_tower()
    for i in range(16):
        x = 13.961+i*1.413
        plane(city.child(x,rng.uniform(.491,1.117),high),rng.uniform(1.631,2.619),
              rng.uniform(.537,.963),rng)
    for i in range(9):
        x = -38.867+1.481*i
        plane(city.child(x,rng.uniform(.671,1.776),high),rng.uniform(1.491,2.631),
              rng.uniform(.571,1.176),rng)


# The quay of the Daurade is square to the bridge and drops away to the right.
ashore = 19.7
shoreline = (across(ashore,-37.7),across(ashore,31.6),(15.217,-46.893),(25.391,-48.217),(54.,-49.614))
overpass = across(ashore,-1.17)[0],across(ashore,1.17)[0]
landings = (-13.5,-1),(-8.,1)


def route(x):
    """The edge of the right bank, from the quays upstream to the gardens."""
    for (a,p),(b,q) in zip(shoreline,shoreline[1:]):
        if a<=x<=b:
            return p+(q-p)*(x-a)/(b-a),(q-p)/(b-a)
    raise ValueError(x)


def bank_frame(x):
    y,slope = route(x)
    return Frame('Quai de la Daurade',x,y,high,atan2(slope,1.)*180./pi)


def lawn(x):
    """Grass behind the promenade. The houses by the bridge stand on paving."""
    a,b = across(27.,12.2)
    return min(route(x)[0]-4.147,b+(x-a)*along[1]/along[0])


def embankment():
    """Stone coping follows both sides of the bridge, meeting the land at grade."""
    f = Frame('Port de la Daurade')
    tile = Frame('Marble tiles • Port de la Daurade')
    gaps = []
    for x,side in landings:
        c = cos(atan2(route(x)[1],1.))
        gaps.append((x-(2.079*side+.424)*c,x-(2.079*side-.424)*c))
    xs = set(range(-54,55))|{x for x,_ in shoreline[1:-1]}
    xs = sorted(xs|{x for gap in (overpass,*gaps) for x in gap})
    # Share the quay profile exactly so the ground and wall stay joined at every bend.
    edge = [route(x)[0] for x in xs]
    grid_mesh('Road bed',len(xs)-1,32,
              lambda i,j:xyz(xs[i],-121.+(121.+edge[i])*j/32.,high),'Pavement')
    for a,b in zip(xs,xs[1:]):
        d,q = route(a)[0],route(b)[0]
        z = high
        under = overpass[0]<=a and b<=overpass[1]
        stairs = any(p<=a and b<=r for p,r in gaps)
        for base,top,tone in ((-.213,.367,'Soubassement'),(.367,1.29,'Terre cuite'),
                              (1.29,high,'Limestone'),(high,high+.189,'Brique foraine'),
                              (high+.189,high+.251,'Limestone')):
            if (under or stairs) and base>=high:
                break
            back = .093 if base<1.29 else .16
            points = [(a,d-back),(b,q-back),(b,q),(a,d)]
            f.shape([(x,y,h) for h in (base,top) for x,y in points],
                    [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],tone)
        # The paving stops where the ramp of the bridge crosses the promenade.
        if not under:
            for t,u,mat in ((.0,.23,'Pale courses'),(.23,2.641,'Cobble III'),
                            (2.641,2.763,'Cream paint'),(2.763,3.967,'Mica'),
                            (3.967,4.083,'Pale courses')):
                tile.face([(a,d-u,z+.015),(b,q-u,z+.015),
                           (b,q-t,z+.015),(a,d-t,z+.015)],mat)
    for x in (-31.77,-27.34,-24.137,-18.99,-15.37,-10.841,-6.664,-2.347,1.217,
              4.77,8.267,11.381,14.661,17.747,20.761,24.117,27.917,31.61):
        g = bank_frame(x)
        lamp(g.child(d=-.361),.899,twin=abs(x)<13.,light=abs(x)<21.)
        g.box(.0,-.101,.167,.29,.239,.336,'Cornice')
        g.box(.0,-.106,.347,.336,.31,.084,'Carved stone')


def landing():
    """Broad, low stairs from the gardens down to the docks."""
    rng = Random(1763)
    for x,side in landings:
        f = bank_frame(x)
        for i in range(21):
            z = .039-.061*i
            t = (i-10)*.161*side
            f.box(t,.651,(z-high)*.5,.17,1.316,z+high,'Quay wall')
            f.box(t,.651,z,.176,1.331,.077,'Pale courses')
            f.box(t,1.297,z+.116,.176,.143,.336,'Maroon')
            f.box(t,1.301,z+.306,.186,.173,.071,'Sandstone')
        f.box(-2.079*side,.611,-.641,.797,1.273,1.32,'Terre cuite')
        f.box(-2.079*side,.611,.037,.816,1.281,.073,'Pale courses')
        f.box(-2.079*side,1.247,.203,.861,.174,.313,'Brique foraine')
        f.box(-2.079*side,1.247,.39,.879,.217,.071,'Limestone')
        step = f.child(3.594*side,.676,-high)
        step.box(.0,.0,.089,3.886,1.381,.143,'Jetty')
        for i in range(24):
            step.box(.161*(i-11.5),.0,.171,.151,1.41,.044,rng.choice(('Deck','Mast','Jetty')))
        for u in (-1.717,.0,1.717):
            for d in (-.601,.601):
                step.tube((u,d,-.137),(u,d,.317),.064,'Walnut',n=8)
                step.tube((u,d,.304),(u,d,.357),.074,'Tin',n=8)
        for u in (-1.471,.781):
            visitor(step.child(u,.114,.186,rng.uniform(-67.,119.)),rng,.246)


def circle(f,r,z,mat,n=64):
    f.face([radial(r,i*2.*pi/n,z) for i in range(n)],mat)


def occitane(f):
    """Twelve bronze bosses around a voided Occitan cross in the garden paving."""
    for z,r,tone in ((.011,5.917,'Cobble II'),(.019,5.617,'Pale courses'),
                     (.027,5.497,'Porphyry'),(.036,5.071,'Sandstone'),
                     (.044,4.961,'Cobble III'),(.051,4.237,'Maroon'),
                     (.061,4.137,'Porphyry')):
        circle(f,r,z,tone)
    for i in range(40):
        a = i*pi/20.
        face = spoke(f,4.626,a)
        if i%5:
            circle(face,.071,.053,'Limestone',8)
        else:
            face.face([(.0,-.271,.053),(.147,.0,.053),(.0,.271,.053),(-.147,.0,.053)],
                      'Cornice')
    for i in range(4):
        arm = f.child(turn=i*90.)
        for s in (-1,1):
            edge = [(.31,-.31),(.397,-1.917),(.631,-2.649),(.97,-3.171),(.49,-3.483),(.0,-3.699)]
            inside = [(.14,-.14),(.227,-1.934),(.43,-2.633),(.711,-3.136),(.38,-3.339),(.0,-3.506)]
            for j in range(len(edge)-1):
                part = [edge[j],inside[j],inside[j+1],edge[j+1]]
                arm.face([(s*x,y,.073) for x,y in (part if s>0 else part[::-1])],'Sandstone')
            for x,d in ((.969*s,-3.17),(.0,-3.717)):
                if x==.0 and s<0:
                    continue
                circle(arm.child(x,d),.224,.079,'Carved stone',16)
                circle(arm.child(x,d),.134,.087,'Mustard',16)


def patio():
    surface('Daurade grass','86a440',.792,texture=('41602e',(1.981,3.731,4.191),.079))
    tile = Frame('Marble tiles • Croix occitane',.0,.0,high)
    park = Frame('Ground cover • Jardin de la Daurade',.0,.0,high)
    for a,b in ((-46.,-15.34),(-15.34,15.34),(15.34,54.)):
        for i in range(121):
            x = a+(b-a)*i/121.
            y = a+(b-a)*(i+1)/121.
            d,e = lawn(x),lawn(y)
            park.face([(x,-119.,.014),(y,-119.,.014),(y,e,.014),(x,d,.014)],'Daurade grass')
    # The walk ends on the promenade, short of the quay wall.
    for i in range(117):
        d = -117.+.621*i
        u = walk(d)
        v = walk(d+.621)
        for a,b,tone in ((-1.991,-1.871,'Pale courses'),(-1.871,1.871,'Cobble III'),
                         (1.871,1.991,'Pale courses')):
            tile.face([(u+a,d,.023),(u+b,d,.023),(v+b,d+.621,.023),(v+a,d+.621,.023)],tone)
    center = tile.child(.297,-55.491,.017,7.31)
    occitane(center)


def walk(d):
    return .291+sin((d+55.413)*.117)*3.017+.016*(d+55.57)


def wheels(f,w,r,h):
    for s in (-1,1):
        u = f.child(d=.5*s*w)
        u.tube((.0,-.024,h),(.0,.024,h),r,'Black paint',n=12)
        u.tube((.0,-.028,h),(.0,.028,h),r*.617,'Tin',n=8)
        u.tube((.0,-.031,h),(.0,.031,h),r*.297,'Lapis',n=8)


def minibus(f):
    """Short electric shuttle in ivory and plum."""
    f.box(.0,.0,.113,1.141,.326,.144,'Bordeaux')
    f.box(.0,.0,.276,1.131,.329,.193,'Cream paint')
    f.box(-.041,.0,.389,.997,.317,.071,'Cream paint')
    f.box(.049,.0,.444,.437,.246,.057,'Tin')
    f.box(.0,.0,.183,1.149,.341,.029,'Pastel')
    for s in (-1,1):
        wall = f.child(d=s*.167,turn=180. if s>0 else .0)
        for i in range(6):
            panel(wall,(i-2.5)*.181,.0,.281,.159,.141,
                  'Boat windows' if i in (1,2,5) else 'Smoke glass')
        end = f.child(x=s*.573,turn=90.*s)
        panel(end,.0,.0,.273,.286,.146,'Smoke glass')
        panel(end,.0,-.004,.357,.211,.043,'Amber')
        for u in (-1,1):
            panel(end,.106*u,-.011,.131,.069,.047,'Lamp glass' if s<0 else 'Scarlet')
        wheels(f.child(.366*s),.307,.076,.076)


def voiture(f,tone):
    """A small hatchback, headed for negative x like the shuttle."""
    f.box(.0,.0,.107,.697,.277,.107,tone)
    f.prism([(-.217,.157),(.287,.157),(.241,.271),(-.107,.271)],-.119,.238,'Smoke glass')
    f.box(.069,.0,.274,.331,.231,.016,tone)
    for s in (-1,1):
        end = f.child(x=.3505*s,turn=90.*s)
        for u in (-1,1):
            panel(end,.094*u,-.003,.121,.053,.037,'Lamp glass' if s<0 else 'Scarlet')
        wheels(f.child(.217*s),.239,.055,.055)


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


def tounis():
    """The quay upstream of the bridge. It leaves the picture at the lower left."""
    rng = Random(1759)
    for i in range(7):
        plane(bank_frame(-26.917-1.873*i).child(d=-5.137),rng.uniform(1.917,2.713),rng.uniform(.813,1.117),rng)
    for j in range(6):
        u,v = 26.913+(j%3)*3.411,-10.317-(j//3)*3.973
        maison(bridge.child(u,v,high,90.,name='Quai de Tounis'),3.157,2.837,rng.uniform(2.19,3.117),
               rng.choice((3,4)),rng.choice(('Hôtel-Dieu','Rose','Terre cuite','Butter')),
               rng.choice(('Clay','Maroon')),rng,False)


def bridgeheads():
    rng = Random(1749)
    f = bridge.child(z=high,name='Marble tiles • Rue de Metz')
    paver(f,36.741,.0,.038,26.627,2.031,'Ash grey')
    for i in range(13):
        paver(f,24.+i*2.,.0,.047,.674,.031,'Limestone')
    for s in (-1,1):
        paver(f,36.741,.911*s,.053,26.627,.371,'Pale courses')
    for i in range(8):
        paver(f,25.871,(i-3.5)*.177,.049,.621,.109,'Pale courses')
    for i in range(2):
        for j in range(4):
            u,v = 29.263+j*3.771,4.673*(1 if i==0 else -1)
            g = bridge.child(u,v,high,180.*i,name='Rue de Metz')
            tone = rng.choice(('Gabare','Hôtel-Dieu','Terre cuite','Rose','Butter'))
            maison(g,3.531,2.711,rng.uniform(2.79,3.683),4,tone,'Clay',rng,i==0 and j<2,rear=i==0)
            if j<3:
                plane(bridge.child(u-.727,v*.507,high),rng.uniform(1.643,2.661),
                      rng.uniform(.643,.991),rng)
    for u,v,h,r in ((21.77,-2.814,1.974,.713),(22.67,-6.437,1.961,.837),
                    (21.14,-7.978,2.617,1.141),(22.617,2.861,1.44,.671),
                    (23.714,5.614,1.847,.918),(24.191,7.461,1.391,.797),
                    (23.137,10.171,1.984,.863),(23.733,12.711,2.343,.916)):
        plane(bridge.child(u,v,high),h,r,rng)
    for j in range(3):
        u,v = 30.517+j*3.411,9.841
        tone = rng.choice(('Hôtel-Dieu','Rose','Ochre wash','Butter'))
        maison(bridge.child(u,v,high,name='Quai des arts'),3.157,2.837,
               rng.uniform(2.19,2.99),3,tone,rng.choice(('Clay','Maroon')),rng,False,rear=True)
    minibus(lane(-5.936,.331,.732))
    # Traffic keeps right: towards Saint-Cyprien on the downstream side.
    for u,d,tone in ((-14.217,-.337,'White paint'),(-10.741,.331,'Teal'),(-3.413,-.329,'Scarlet'),
                     (.617,.337,'Tin'),(2.031,.329,'Lapis'),(6.219,-.341,'White paint'),
                     (10.363,.333,'Canary'),(15.127,-.327,'Tin'),(19.871,.337,'Bordeaux')):
        voiture(lane(u,d,.434).child(turn=180. if d<.0 else .0),tone)
    for u,v in ((1.73,-.503),(2.176,-.551),(9.324,.571),(-13.782,-.529)):
        bicycle(lane(u,v,.198).child(turn=0. if v<0. else 180.),rng)
    # Round paved square at the western foot and the waterworks tower beyond.
    f = city.child(-5.9,3.4,high,name='Marble tiles • Saint-Cyprien')
    for z,r,mat in ((.009,1.734,'Mica'),(.041,1.674,'Pale courses'),
                    (.063,1.573,'Cobble I'),(.081,.699,'Cobble III')):
        circle(f,r,z,mat,40)
    jet = f.child(name='Fontaine')
    profile(jet,[(.081,.641),(.22,.64),(.261,.684),(.287,.687),(.287,.59),(.161,.571)],
            'Sandstone',24)
    circle(jet,.603,.217,'Sky blue',24)
    profile(jet,[(.18,.16),(.26,.141),(.333,.071),(.59,.061),(.671,.347),
                 (.727,.37),(.743,.317)],'Limestone',16,closed=True)
    jet.lump(.0,.0,.761,.108,.108,.133,'Gilt',n=9)
    for i in range(4):
        lamp(spoke(jet,1.631,(i+.373)*pi*.5),.719,light=i%2==0)
    for i in range(21):
        a = rng.uniform(.0,6.28)
        r = rng.uniform(.791,1.614)
        visitor(jet.child(*radial(r,a,.063),turn=rng.uniform(0.,360.)),rng,.231)
    for i in range(13):
        x = 10.181+1.589*i
        under = city.child(x,-.139,.171)
        if i in (2,6,10):
            arch(under,.743,.317,.344,.111,'Sandstone','Hollow',n=10,deep=True)
            for j in range(5):
                under.box((j-2)*.124,-.039,.246,.019,.043,.51,'Cast iron')
        elif rng.random()<.61:
            ivy(under,rng)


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

def punt(f,tone):
    """Small varnished rental skiffs, oars resting on the thwarts."""
    last = None
    for x,r,z in ((-.841,.017,.174),(-.619,.137,.151),(-.341,.194,.133),
                  (.0,.206,.126),(.374,.183,.139),(.601,.133,.147),(.863,.011,.181)):
        profile = [(x,r*u,h) for u,h in ((-.53,-.061),(-.947,.016),(-1.,z),
                                         (-.891,z+.011),(-.747,.057),(.747,.057),
                                         (.891,z+.011),(1.,z),(.947,.016),(.53,-.061))]
        if last:
            for i,mat in enumerate(('Tar',tone,'Pale courses','Varnish','Varnish',
                                    'Deck','Pale courses',tone,'Tar')):
                f.face([last[i],profile[i],profile[i+1],last[i+1]],mat)
        else:
            f.face(profile,tone)
        last = profile
    f.face(last[::-1],tone)
    for u in (-.414,.0,.407):
        f.box(u,.0,.117,.131,.393-.111*abs(u),.033,'Mast')
    for s in (-1,1):
        f.tube((.344,.063*s,.161),(-.437,.13*s,.164),.014,'Sail',n=5)
        f.box(-.461,.133*s,.168,.216,.059,.023,'Sail')


def moorings():
    rng = Random(1967)
    for x,sign in landings:
        g = bank_frame(x).child(3.594*sign,.676,-high)
        for i in (-1,1):
            if sign>0 and i>0:
                continue
            tone = rng.choice(('Teal','Maroon','White paint','Orange'))
            punt(g.child(.926*i,1.041,.0,turn=i*179.7),tone)
            for u in (.214,1.681):
                g.tube((u*i,1.024,.147),(1.717*i if u>1 else .0,.597,.249),.011,'Cord',n=4)


def park():
    rng = Random(1991)
    f = Frame('Jardin de la Daurade',.0,.0,high)
    # Paths thread between natural-looking groups, opening up toward the river.
    for x,d,h,r in ((-14.,-47.116,3.614,1.347),(-11.317,-50.147,2.79,1.491),
                    (-8.133,-49.646,2.729,1.119),(-6.716,-54.739,2.953,1.31),
                    (-7.883,-57.7,2.44,1.417),(-6.91,-62.233,2.483,1.136),
                    (6.187,-49.367,2.617,1.121),(8.041,-51.917,2.631,1.319),
                    (10.387,-51.141,2.981,1.337),(13.112,-52.971,2.919,1.421),
                    (7.133,-57.617,2.791,1.513),(6.514,-61.23,2.411,1.147),
                    (-15.311,-52.681,3.119,1.576),(-17.174,-54.377,2.839,1.287)):
        plane(f.child(x,d),h,r,rng,True)
    # A row behind the promenade, low enough to keep the arches in view.
    for x,b,h,r in ((-15.917,5.236,2.143,1.016),(-13.533,5.638,1.917,.977),(-11.119,5.576,2.417,1.077),
                    (-8.671,5.737,2.241,.967)):
        plane(bank_frame(x).child(d=-b,name='Jardin de la Daurade'),h,r,rng,True)
    planted = []
    for i in range(61):
        x = rng.uniform(-27.23,27.391)
        d = rng.uniform(-79.37,-47.617)
        if abs(x)<17.29 and (d>-62.847 or abs(walk(d)-x)<2.67):
            continue
        if abs(x)<5.714 and d>-71.311:
            continue
        if d>lawn(x)-.843 or abs(x-18.2)<4.617 and -71.<d<-53.7:
            continue
        if any((x-u)**2+(d-v)**2<2.73 for u,v in planted):
            continue
        planted.append((x,d))
        h = rng.uniform(1.717,3.317)
        r = h*rng.uniform(.326,.561)
        plane(f.child(x,d),h,r,rng,abs(x)<13. and i%2==0)
    for i in range(12):
        x = 19.67+1.431*i
        plane(f.child(x,route(x)[0]-5.231),rng.uniform(2.113,3.611),
              rng.uniform(.847,1.513),rng)
    for i in range(12):
        a = 2.*pi*(i+.417)/12.
        seat = spoke(f.child(.297,-55.491),5.617,a,z=.034)
        if i not in (0,1,5,6):
            bench(seat.child(turn=180.))
            if i%2==0:
                visitor(seat.child(z=.067,turn=177.),rng,.224,True)
            else:
                lamp(seat.child(x=.537),.86)
        visitor(spoke(f.child(.297,-55.491),4.826,a+.481,z=.056),rng,.231)
    for i in range(18):
        d = -65.91-1.131*i
        visitor(f.child(walk(d)+rng.uniform(-1.047,1.247),d,.021,rng.uniform(-67.,184.)),rng,.251)
        if i%3==0:
            lamp(f.child(walk(d)+1.691,d,.031),.963,False,True)
    for i in range(19):
        x = rng.uniform(-18.711,7.137)
        g = bank_frame(x)
        visitor(g.child(.0,rng.uniform(-2.474,-.974),.016,rng.uniform(-99.,91.)),rng,.219)
    for x in (-17.61,-14.314,-10.381,-7.617,-1.911,2.717,6.137,9.314,12.351,15.964):
        bench(bank_frame(x).child(d=-.471,z=.02,turn=180.))
    for j in range(3):
        g = bank_frame(-5.386+1.417*j)
        parasol(g.child(d=-1.837,z=.021),'Toulouse violet',.571,rng,True)
    for j in range(4):
        g = bank_frame(10.731+1.147*(j%2))
        parasol(g.child(d=-1.569-1.317*(j//2),z=.021),'Scarlet',.516,rng,not j)


def ivy(f,rng):
    for i in range(5):
        x = .233*i-.436
        length = rng.uniform(.174,.834)
        for j in range(6):
            t = j/5
            u = x+rng.uniform(-.066,.066)
            z = 1.211-length*t
            r = rng.uniform(.084,.173)*(1.-.53*t)
            f.lump(u,-.039,z,r,.081,r*1.121,'Moss',rng,n=6,bands=2)
            leaf(f,(u,-.101,z),.149,.051,rng.uniform(-2.9,-.7),-.057,'Plane leaf 4')


def culvert():
    """Barred outfalls and ivy on the quay of Saint-Cyprien, upstream of the bridge."""
    rng = Random(1721)
    for x in (-10.237,-17.673):
        f = city.child(x,-.139,.171)
        arch(f,.774,.339,.389,.111,'Cornice','Hollow',n=10,deep=True)
        for j in range(-2,3):
            f.box(.131*j,-.039,.273,.021,.043,.557-.047*j*j,'Cast iron')
    for x in (-36.39,-30.341,-28.973,-21.413,-14.219,-7.971,5.311,7.927):
        ivy(city.child(x,-.141,.17),rng)


def patch(f,r,tone,rng,near=False):
    """Violet beds on the lawns with darker leaves beneath the petals."""
    h = .306*r
    f.lump(.0,.0,.136*r,r,r*.889,h,'Moss',rng,n=7)
    for i in range(11 if near else 6):
        a = 2.399*i
        s = rng.uniform(.117,.841)*r
        p = (s*cos(a),s*sin(a),rng.uniform(.264,.447)*r)
        f.lump(*p,r*.334,r*.293,h*.569,'Plane leaf %d'%rng.randint(2,5),rng,n=5,bands=2)
        for j in range(3 if near else 2):
            q = a+j*2.431
            x,d,z = p[0]+r*.264*cos(q),p[1]+r*.257*sin(q),p[2]+.051*r
            leaf(f,(x,d,z),.229*r,.097*r,q,.194*r,'Poplar leaf 5')
            tip = (x,d,z+rng.uniform(.081,.193)*r)
            f.lump(*tip,r*.117,r*.113,r*.147,tone,rng,n=5,bands=2)


def violet_garden():
    rng = Random(1850)
    beds = Frame('Ground cover • Violettes de Toulouse',.0,.0,high+.041)
    edging = Frame('Jardin des plantes',.0,.0,high+.019)
    palette = ('Toulouse violet','Lilac','Toulouse violet','Berries','Carnation','Sail')
    for j in range(4):
        start = .237+.5*pi*j
        for k in range(12):
            a = start+.089*k
            x,d = (6.274*sin(a)+.297,-6.274*cos(a)-55.491)
            if (d< -60. or d> -51.28) and abs(walk(d)-x)<2.366:
                continue
            patch(beds.child(x,d),.387,palette[(j+k//6)%6],rng,True)
    for j in range(5):
        d = -63.447-4.671*j
        x = walk(d)
        for s in (-1,1):
            se = edging.child(x+s*2.661,d,.0,-73.*s)
            bench(se)
            if j%2:
                visitor(se.child(z=.074),rng,.224,True)
            for k in range(5):
                v = d-1.173-.621*k
                u = walk(v)+s*(2.721+rng.uniform(-.137,.441))
                patch(beds.child(u,v),rng.uniform(.316,.541),rng.choice(palette),rng,True)
    for i in range(276):
        x = rng.uniform(-23.761,23.431)
        d = rng.uniform(-89.713,-42.431)
        if d>lawn(x)-.984 or abs(x-walk(d))<3.61 or hypot(x-.297,d+55.491)<7.117:
            continue
        r = rng.uniform(.107,.331)
        a = rng.uniform(-3.14,3.14)
        p = beds.child(x,d)
        if i%6==0:
            patch(p,.57,rng.choice(palette),rng)
        for j in range(7):
            t = a+j*2.347
            point = (.264*cos(t),.176*sin(t),.017)
            leaf(p,point,r,.051,t,.093,'Plane leaf %d'%rng.randint(2,6))
    for i in range(15):
        angle = i*2.*pi/15
        u,v = 18.2+2.76*cos(angle),-58.3+2.76*sin(angle)
        patch(beds.child(u,v),.721,palette[(i//3)%6],rng)


def hull(f,stations,bottom,side,line):
    """Loft a hull through (x, half beam, sheer), stern first. line is the height of the boot top."""
    last = None
    for x,r,z in stations:
        ring = [(x,r*u,h) for u,h in ((-.71,-.091),(-.969,line),(-1.,z),(1.,z),(.969,line),(.71,-.091))]
        if last:
            for i,mat in enumerate((bottom,side,'Deck',side,bottom)):
                f.face([last[i],ring[i],ring[i+1],last[i+1]],mat)
        else:
            f.face(ring,side)
        last = ring


def vedette(f,rng):
    """A glazed sightseeing boat on its round from the quay of the Daurade."""
    hull(f,((-2.317,.337,.291),(-2.131,.421,.283),(-1.107,.473,.271),(.691,.471,.283),
            (1.519,.389,.314),(2.071,.217,.353),(2.393,.013,.397)),'Bordeaux','White paint',.073)
    f.box(-.437,.0,.459,3.071,.741,.357,'Smoke glass')
    for s in (-1,1):
        side = f.child(-.437,.374*s,.0,180. if s>0 else .0)
        for i in range(9):
            panel(side,(i-4)*.337,-.007,.463,.281,.267,panes[(3*i+2)%7 if i%3 else 3])
        side.box(.0,-.004,.301,3.093,.026,.053,'Bordeaux')
    f.box(-.437,.0,.659,3.217,.817,.047,'White paint')
    f.box(1.237,.0,.451,.397,.561,.331,'White paint')
    panel(f.child(1.441,.0,.0,90.),.0,-.003,.507,.497,.171,'Smoke glass')
    for s in (-1,1):
        f.tube((-1.917,.369*s,.859),(.971,.369*s,.859),.011,'Tin',n=4)
        for i in range(6):
            x = -1.917+.5776*i
            f.tube((x,.369*s,.68),(x,.369*s,.859),.009,'Tin',n=4)
    for i in range(9):
        visitor(f.child(-1.703+.293*i,rng.uniform(-.246,.239),.683,rng.uniform(.0,360.)),rng,.221,i%3==0)
    f.tube((-2.217,.0,.28),(-2.341,.0,.813),.012,'Tin',n=4)
    for i,tone in enumerate(('Lapis','White paint','Scarlet')):
        f.box(-2.391-.083*i,.0,.727,.083,.013,.151,tone)


def peniche(f,tone,rng):
    """A canal barge lived in at its mooring, with a wheelhouse aft and pots on the hatches."""
    hull(f,((-2.913,.327,.411),(-2.717,.437,.387),(-1.913,.463,.357),(1.891,.463,.357),
            (2.537,.411,.393),(2.887,.193,.447),(2.971,.017,.459)),'Maroon',tone,.139)
    for s in (-1,1):
        f.box(-.017,.4707*s,.317,3.843,.021,.047,'Butter')
    f.box(.363,.0,.423,2.917,.631,.153,'White paint')
    f.box(.363,.0,.511,2.997,.691,.031,'Celadon' if tone=='Lapis' else 'Bordeaux')
    for s in (-1,1):
        side = f.child(.363,.3155*s,.0,180. if s>0 else .0)
        for i in range(8):
            panel(side,(i-3.5)*.347,-.004,.429,.187,.081,pane(rng,True))
    f.box(-1.657,.0,.577,.723,.577,.471,'Varnish')
    f.box(-1.657,.0,.827,.831,.683,.037,'White paint')
    for turn,d,w in ((.0,.2885,.587),(180.,.2885,.587),(90.,.3615,.441),(-90.,.3615,.441)):
        panel(f.child(-1.657,.0,.0,turn),.0,-d-.005,.673,w,.187,pane(rng,True))
    for i in range(6):
        x = -.817+.471*i
        f.box(x,rng.uniform(-.197,.193),.561,.151,.117,.071,'Clay')
        f.lump(x,.0,.633,.113,.149,.081,rng.choice(('Moss','Berries','Moss','Carnation')),rng,n=5,bands=2)
    f.tube((2.417,.0,.39),(2.417,.0,.983),.013,'Mast',.008,n=5)


def eight(f,tone,rng):
    """A rowing eight and its cox, blades at the catch."""
    last = None
    for x,r in ((-1.527,.007),(-1.137,.046),(-.411,.066),(.531,.066),(1.129,.043),(1.517,.006)):
        ring = [(x,-r,.077),(x,-.6*r,-.011),(x,.6*r,-.011),(x,r,.077)]
        if last:
            for i in range(3):
                f.face([last[i],ring[i],ring[i+1],last[i+1]],tone)
            f.face([last[3],ring[3],ring[0],last[0]],'Sail')
        last = ring
    for i in range(9):
        x = 1.071-.243*i
        shirt = 'Toulouse violet' if i<8 else 'Canary'
        f.tube((x,.0,.071),(x+.021,.0,.209),.041,shirt,.034,n=5)
        f.lump(x+.027,.0,.244,.026,.027,.033,'Skin',n=5,bands=2)
        if i<8:
            s = 1 if i%2 else -1
            f.tube((x-.061,.047*s,.143),(x+.137,.587*s,.031),.008,'Sail',n=4)
            f.box(x+.151,.627*s,.027,.043,.123,.031,'Scarlet')


def boats():
    rng = Random(1968)
    vedette(Frame('Bateau toulousain',8.137,-8.361,.0,166.),rng)
    eight(Frame('Aviron',17.917,-18.347,.0,157.),'Sail',rng)
    eight(Frame('Aviron',2.367,-20.471,.0,151.),'Canary',rng)
    for x,tone,bow in ((22.917,'Lapis',.0),(29.613,'Black paint',180.)):
        peniche(city.child(x,-.731,.0,bow,name='Péniches'),tone,rng)
    for x,d,turn,tone in ((14.913,-26.137,23.,'Teal'),(23.361,-9.417,-31.,'Orange'),(21.717,-29.263,-12.,'White paint')):
        skiff = Frame('Barques',x,d,.0,turn)
        punt(skiff,tone)
        visitor(skiff.child(-.171,.0,.127,-90.),rng,.219,True)


def jetty():
    """A short floating pontoon for the river club and sculls lashed to the ends."""
    rng = Random(1985)
    frame = bank_frame(landings[1][0]).child(3.594,.676,-high)
    f = frame.child(1.61,3.971)
    f.box(.0,.0,.1,1.21,6.88,.114,'Jetty')
    for i in range(44):
        d = (i-21.5)*.156
        f.box(.0,d,.167,1.23,.147,.041,rng.choice(('Deck','Jetty','Mast')))
    g = f.child(d=3.79)
    g.box(-.144,.0,.113,5.631,1.046,.14,'Deck')
    for i in range(34):
        x = -.144+(i-16.5)*.164
        g.box(x,.0,.183,.157,1.071,.024,rng.choice(('Deck','Mast','Jetty')))
    for x,d in ((-2.831,-.47),(-2.831,.48),(-.91,.47),(.99,.47),(2.53,.47),(2.53,-.47)):
        g.tube((x,d,-.094),(x,d,.317),.057,'Walnut',n=7)
        g.tube((x,d,.304),(x,d,.387),.059,'White paint',n=7)
    for i,tone in enumerate(('Canary','Teal','Scarlet')):
        u = -1.914+i*1.801
        punt(g.child(u,.854,.0),tone)
        g.tube((u+.714,.809,.158),(u+.723,.507,.19),.011,'Cord',n=4)
    for u in (-1.731,.527,.963):
        visitor(g.child(u,.044,.197,rng.uniform(0.,340.)),rng,.242)
    g.box(-2.317,-.16,.394,.484,.299,.414,'Teal')
    g.box(-2.317,-.16,.611,.516,.324,.051,'Sail')
    for x in (-1.037,1.039):
        punt(f.child(x,1.93,.0,-90.),'Pale blue' if x>0 else 'Orange')
    parasol(g.child(1.914,-.047,.187),'Canary',.474,rng,True)


group('10  •  Pont Neuf')
garonne()
crossing()
# The river mirrors the lit vaults, not the lamps hidden under them.
for ob in sc.objects:
    if ob.type=='LIGHT' and ob.name.startswith(('Ocre','Ouïe')):
        ob.visible_glossy = False
group('20  •  Saint-Cyprien')
quays()
chapel()
hotel_dieu()
hospice()
clocher()
cours()
group('50  •  Coteaux')
pink_city()
plaine()
sunflowers()
pyrenees()
pech_david()
group('60  •  Les quais')
embankment()
landing()
patio()
bridgeheads()
tounis()
moorings()
park()
culvert()
jetty()
boats()
violet_garden()
finish()

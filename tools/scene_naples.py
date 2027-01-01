"""The tuff islet of Megaride seen across Santa Lucia, looking towards Vesuvius.

The view is due east, about 90 degrees. From the air above Mergellina (40.829 N, 14.219 E) the
castle and the volcano both lie at 93, and north is on the left. Monte Somma stands left of the
Gran Cono, the harbour left of the castle and the peninsula of Sorrento to the right.
What lies off to the sides is drawn nearer the middle: the port by some 20 degrees, Vomero by 30,
the Monti Lattari by 15 and Capri by 60.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt
from random import Random

import bmesh
import bpy
from mathutils import noise

from city_kit import city_parts
from civic import frieze, lathe, polygon
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, foliage, key, moments


pitch, distance, target = 15.89, 186.9, 1.881
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 436.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

import backdrop as bd

# The gulf falls away behind the castle, so that its far shore climbs the frame to the horizon.
sight = bd.Lens()
offing, skyline = 92., .4245
gulf = sight.recede(15.,0.,offing,skyline)

# South runs out along the length of the island. The castle faces west
# across open water. The little fishing village is sheltered on its east.
origin, turn = (.927,.277), 51.716
cs, sn = cos(radians(turn)), sin(radians(turn))
island = Frame('Megaride • tuff', *origin, .0, turn)


def world(x,d):
    return origin[0]+x*cs-d*sn, origin[1]+x*sn+d*cs


def tuff(name, warm, cool, mortar, course):
    """Fawn and ochre volcanic stone, darkening in patches near the salt line."""
    stone = surface(name,warm,.748,texture=(cool,(11.,11.,15.),.023))
    tree = stone.node_tree
    add, link = tree.nodes.new, tree.links.new
    shader = tree.nodes['Principled BSDF']
    position = add('ShaderNodeNewGeometry').outputs['Position']
    along = add('ShaderNodeVectorMath')
    along.operation = 'DOT_PRODUCT'
    along.inputs[1].default_value = island.x+island.d
    link(position,along.inputs[0])
    axes = add('ShaderNodeSeparateXYZ')
    link(position,axes.inputs[0])
    uv = add('ShaderNodeCombineXYZ')
    link(along.outputs['Value'],uv.inputs[0])
    link(axes.outputs[2],uv.inputs[1])
    brick = add('ShaderNodeTexBrick')
    link(uv.outputs[0],brick.inputs[0])
    for attr,val in [('Color1',color(warm)),('Color2',color(cool)),('Mortar',color(mortar)),
                     ('Scale',1.),('Brick Width',2.148*course),('Row Height',course),
                     ('Mortar Size',.052*course),('Mortar Smooth',.678)]:
        brick.inputs[attr].default_value = val
    base = add('ShaderNodeMixRGB')
    base.inputs[0].default_value = .71
    link(shader.inputs['Base Color'].links[0].from_socket,base.inputs[1])
    link(brick.outputs['Color'],base.inputs[2])
    streak = add('ShaderNodeVectorMath')
    streak.operation = 'MULTIPLY'
    streak.inputs[1].default_value = (3.267,3.185,1.141)
    link(position,streak.inputs[0])
    vein = add('ShaderNodeTexNoise')
    vein.inputs['Scale'].default_value = 1.183
    vein.inputs['Detail'].default_value = 4.417
    link(streak.outputs[0],vein.inputs[0])
    salt = add('ShaderNodeMath')
    salt.operation = 'MULTIPLY_ADD'
    link(axes.outputs[2],salt.inputs[0])
    salt.inputs[1].default_value = -.084
    link(vein.outputs['Fac'],salt.inputs[2])
    strength = add('ShaderNodeMapRange')
    strength.inputs['From Min'].default_value = .287
    strength.inputs['From Max'].default_value = .638
    strength.inputs['To Max'].default_value = .689
    link(salt.outputs[0],strength.inputs[0])
    weathering = add('ShaderNodeMixRGB')
    weathering.blend_type = 'MULTIPLY'
    link(strength.outputs[0],weathering.inputs[0])
    link(base.outputs[0],weathering.inputs[1])
    weathering.inputs[2].default_value = color('79513f')
    link(weathering.outputs[0],shader.inputs['Base Color'])
    relief = add('ShaderNodeBump')
    relief.invert = True
    relief.inputs['Strength'].default_value = .531
    relief.inputs['Distance'].default_value = .083*course
    link(brick.outputs['Fac'],relief.inputs['Height'])
    link(shader.inputs['Normal'].links[0].from_socket,relief.inputs['Normal'])
    link(relief.outputs['Normal'],shader.inputs['Normal'])


tuff('Ramaglietto','c99667','895636','936344',.106)
tuff('Neapolitan yellow tuff','edba73','ac7244','a07857',.088)
tuff('Tan bastion','dfab71','99633d','8b5e43',.113)
tuff('Warm blocks','edc185','a46b43','97684d',.079)
tuff('Pale blocks','f0cd94','c28b55','c49165',.077)
for name,base,shade in (
        ('Beach stone','dac29e','97755d'), ('Capstone','ffe1ab','bf8452'),
        ('Piperno','786454','47382e'), ('Arch shade','38221a','190e0e'),
        ('Dark wood','704021','35251b'), ('Cotto','cd6236','813423'),
        ('Limestone','fbf1d8','d3ac8a'), ('Sun-baked clay','e47a43','ad3b27'),
        ('Pavement','d1b88d','a88a6b'), ('Volcanic sand','a58c7b','73655f'),
        ('Ash rock','837364','4c413e'), ('Grotto','76594a','3a322f'),
        ('Calcite','d89761','825134'), ('Iron oxide','bb7846','5f422e'),
        ('Yellow rock','dfa66b','99633d'), ('Pale rock','c5aa92','665348'),
        ('Wet rock','675244','382b28'), ('Algae','7d6d30','343522'),
        ('Seawall','b89e8b','806858'), ('Quay top','d4bda3','b18260')):
    surface(name,base,.713,texture=(shade,(8.,9.,12.),.041))
surface('Gunmetal','302c28',.381,.414,('20181b',(4.,9.,3.),.024))
surface('Ironwork','493734',.391,.547)
surface('Brass','e5af49',.262,.642,glow=.367)
surface('Carriage oak','894728',.579,texture=('491e18',(5.,7.,13.),.011))
surface('Harbour light','ffcf74',.32,glow=5.986)
surface('Torch','ffa83b',.363,glow=3.729)
surface('Old glass','2e3031',.269,.221,('1a191b',(5.,5.,1.),.009))
surface('White paint','fffaec',.371)
surface('Sail','fff3d3',.546,glow=.081)
surface('Indigo','1b354c',.324)
surface('Napoli blue','228cd5',.381)
surface('Biscuit','e4c39a',.478)
surface('Lemon','ffb719',.372)
surface('Rosso','cf2a1e',.38)
surface('Verde','16804c',.42)
surface('Teal','177377',.531)
surface('Face','ca8462',.587)
surface('Rose','d64f65',.447)
surface('Pearl','efe5d6',.482)
surface('Cliff scrub','718129',.672,texture=('3b4720',(10.,11.,14.),.017))
surface('Flowering broom','e5a72e',.713)
surface('Hull red','922c23',.446)
surface('Varnish','985227',.302,texture=('592813',(4.,16.,9.),.009))
surface('Honey deck','ce8958',.542,texture=('945534',(4.,17.,13.),.017))
surface('Green signal','29e768',.286,glow=4.74)
surface('Red signal','ff4b29',.286,glow=4.74)
surface('Tin','bcc4bf',.337,.457)
surface('Canvas','ead7b9',.612,glow=.11)
surface('Glass','19334a',.221,.366)
surface('Net','658265',.611)
surface('Cord','756554',.421)
surface('Ferry windows','ffca85',.283,glow=1.748)
surface('Blue linen','a1c1d8')
surface('Maiolica','164bc7',.364,.121,glow=.218)
surface('Majolica gold','ffbe17',.293,.247,glow=.272)
surface('Lagoon','059797',.344,.131,glow=.226)
for name,tone,dark in (('Peach','ffb47f','dd795e'),('Butter','fad37f','e49c39'),
                       ('Straw','f1c295','c28665'),('Madder','d57e64','9a4939'),
                       ('Sea green','99b9a5','658a7b'),('Shutters','344d4a','213632'),
                       ('Roof sand','d3b69f','9e7e65'),('Roof pink','d08f71','9e5e51'),
                       ('Terracotta','cd6f49','a84d37'),('Dusty tile','be6b53','91482f')):
    surface(name,tone,.65,texture=(dark,(6.,7.,9.),.017))
for name,tone,dark in (('Salmon','ef9067','c86749'),('Cream','ffdda2','daaf76'),
                       ('Citron','f1b04a','d07d29'),('Ivory','ffecd1','dbbc95')):
    surface(name,tone,.69,texture=(dark,(3.,3.,5.),.013))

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

haze(panes+['Peach','Butter','Straw','Madder','Sea green','Shutters','Roof sand',
            'Roof pink','Terracotta','Dusty tile','Salmon','Cream','Citron','Ivory'],3.,23.,.159)
surface('Palm bark','956044',.821,texture=('594230',(6.,7.,17.),.027))
surface('Stone pine','754532',.766,texture=('36251d',(8.,9.,2.),.041))
surface('Bougainvillea','db3767',.691,texture=('a6125f',(16.,24.,13.),.029))
surface('Pink bracts','f2718d',.63,glow=.117)
for species,tones in (
        ('Palm',('233e33','325235','497333','638d37','7f9b42','a2ad45')),
        ('Pine',('162f27','213e2c','34532d','456635','6d802c','8b963f')),
        ('Cypress',('102620','1d3525','24442f','385839','4d6731','6a7f36'))):
    leaves = []
    for i,tone in enumerate(tones):
        mat = '%s leaf %d'%(species,i)
        leaves.append(mat)
        foliage(mat,tone,(tones[max(0,i-1)],(12.,13.,15.),.024))
    haze(leaves,8.,24.,.117)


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



def slab(f, x, d, z, w, length, mat):
    f.face([(x+a*w*.5,d+b*length*.5,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def edge(f, a, b, z=0.):
    dx,dy = b[0]-a[0],b[1]-a[1]
    return f.child((a[0]+b[0])*.5,(a[1]+b[1])*.5,z,atan2(dy,dx)*180./pi),hypot(dx,dy)


def offset(loop, amount):
    """Offset a convex or gently concave plan, preserving mitred corners."""
    normals = []
    for i,a in enumerate(loop):
        b = loop[(i+1)%len(loop)]
        scale = 1./hypot(b[0]-a[0],b[1]-a[1])
        normals.append(((a[1]-b[1])*scale,(b[0]-a[0])*scale))
    points = []
    for i,(x,d) in enumerate(loop):
        a,b = normals[i-1],normals[i]
        k = amount/max(.349,1.+a[0]*b[0]+a[1]*b[1])
        points.append((x+(a[0]+b[0])*k,d+(a[1]+b[1])*k))
    return points


def fort(f, loop, bottom, top, mat, slope=.0, cap=None):
    """A continuous battered curtain or keep, with the deck at 'top'."""
    n = len(loop)
    base = offset(loop,-slope*(top-bottom))
    vertices = [(x,y,bottom) for x,y in base]+[(x,y,top) for x,y in loop]
    f.shape(vertices,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],mat)
    f.face(vertices[n:],cap or mat)


def molding(f, loop, z, h, lip=.054, mat='Capstone'):
    inner,outer = offset(loop,.026),offset(loop,-lip)
    for i,(x,d) in enumerate(outer):
        j = (i+1)%len(outer)
        a,b,c,e = outer[i],outer[j],inner[j],inner[i]
        f.face([(*a,z),(*b,z),(*b,z+h),(*a,z+h)],mat)
        f.face([(*a,z+h),(*b,z+h),(*c,z+h),(*e,z+h)],mat)


def coping(f,path,outer,inner,z,h,mat,closed=False):
    """Mitre both edges of a low wall so its top is one continuous strip."""
    if closed:
        edge_points = lambda width: offset(path,width)
    else:
        a,b = path[:2]
        c,d = path[-2:]
        extended = [(2*a[0]-b[0],2*a[1]-b[1]),*path,(2*d[0]-c[0],2*d[1]-c[1])]
        edge_points = lambda width: offset(extended,width)[1:-1]
    left,right = edge_points(outer),edge_points(inner)
    for i in range(len(path) if closed else len(path)-1):
        j = (i+1)%len(path)
        a,b,c,d = left[i],left[j],right[j],right[i]
        for p,q in ((a,b),(c,d)):
            f.face([(*p,z),(*q,z),(*q,z+h),(*p,z+h)],mat)
        f.face([(*a,z+h),(*b,z+h),(*c,z+h),(*d,z+h)],mat)


def arched(f, w, h, stone, dark, reveal=.046, n=8, slope=.0):
    """An arched recess and radial voussoirs on a vertical or sloping face."""
    r = w*.5
    def point(t, radius, out):
        z = h+sin(t)*radius
        return radius*cos(t),z*slope-out,z
    outline = [(-r,-.013,0.),(r,-.013,0.)]
    outline += [point(i*pi/n,r,.013) for i in range(n+1)]
    if dark:
        f.face(outline,dark)
    if not reveal:
        return
    for s in (-1,1):
        f.beam((s*(r+.5*reveal),-.032,0.),(s*(r+.5*reveal),h*slope-.032,h),
               reveal,.071,stone)
    for i in range(n):
        a,b = i*pi/n,(i+1)*pi/n
        j = n//2
        k = 1.193 if i==j and n%2 else 1.
        outer = r+reveal*k
        d = .072*k
        f.shape([point(t,r0,y) for y in (d,.0) for t,r0 in
                 ((a,r),(a,outer),(b,outer),(b,r))],
                [(0,1,2,3),(3,0,4,7),(1,5,6,2)],stone)


def sloped_panel(f, x, d, z, w, h, slope, mat):
    f.face([(x+.5*w*s,d+.5*h*t*slope,z+.5*t*h)
            for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],mat)


def shot_holes(f, length, rows, slope, rng, close=False):
    """Putlog holes and narrow embrasures in the faces of the ramparts."""
    for depth in rows:
        slots = max(1,int(length/(.412 if close else .633)))
        for i in range(slots):
            u = length*((i+.5)/slots-.5)
            if rng.random()<.16:
                continue
            w = rng.uniform(.047,.096)
            h = w*rng.uniform(.874,1.481)
            sloped_panel(f,u,-depth*slope-.018,-depth,w,h,slope,'Arch shade')
            sloped_panel(f,u,-depth*slope-.019,-depth-h*.52,w*1.18,.021,slope,'Capstone')


def cannon(f):
    for s in (-1,1):
        f.box(s*.084,0.,.091,.062,.394,.143,'Carriage oak')
        for y in (-.129,.137):
            f.tube((s*.081,y,.058),(s*.169,y,.058),.07,'Gunmetal',n=8)
    f.tube((0.,.229,.169),(0.,-.412,.223),.076,'Gunmetal',.049,n=9)
    for y,r in ((.169,.084),(.0,.067),(-.381,.061)):
        z = .19-.082*y
        f.tube((0.,y-.017,z),(0.,y+.018,z),r,'Gunmetal',n=9)
    f.tube((0.,-.419,.223),(0.,-.431,.223),.032,'Arch shade',n=8)


def parapet(f, loop, z, height, mat, guns=(), gaps=(), crenels=False):
    """Low fortifications with occasional flared embrasures."""
    for i,p in enumerate(loop):
        if i in gaps:
            continue
        line,length = edge(f,p,loop[(i+1)%len(loop)],z)
        count = max(1,int(length/(1.014 if i in guns else .456))) if i in guns or crenels else 0
        h = height*(.441 if i in guns else .653) if count else height
        depth = .201 if i in guns else .14
        line.box(0.,.5*depth,h*.5,length+.043,depth,h,mat)
        line.box(0.,.5*depth,h+.013,length+.057,depth+.041,.029,'Capstone')
        if not count:
            continue
        gap = min(.331 if i in guns else .136,.41*length/count)
        for j in range(count+1):
            w = length/count-gap
            u = length*(j/count-.5)
            if j in (0,count):
                w *= .5
                u += w*.5*(1 if j==0 else -1)
            line.box(u,.5*depth,(h+height)*.5,w,depth,height-h,mat)
            line.box(u,.5*depth,height,w+.019,depth+.039,.029,'Capstone')
            if j<count and i in guns:
                cannon(line.child((j+.5)*length/count-length*.5,.217,h+.022))


def gate_light(f, z, strength=1.):
    f.box(0.,-.068,z-.111,.041,.157,.043,'Ironwork')
    f.box(0.,-.118,z,.091,.087,.159,'Harbour light')
    f.tube((0.,-.118,z+.079),(0.,-.118,z+.147),.094,'Ironwork',.013,n=4)
    f.light('Wall lantern',(0.,-.216,z-.026),strength,.174,'ffad56')


def flag(f):
    f.tube((0.,0.,0.),(0.,0.,1.518),.021,'Ironwork',.012,n=6)
    f.lump(0.,0.,1.54,.032,.033,.036,'Brass',n=5,bands=2)
    def silk(i,j):
        u,v = i/15.,j/6.
        return f.p(.72*u,-.054*u+.101*sin(7.223*u+v*.609)*u,
                   .968+.492*v+.073*sin(5.811*u)*u-.059*u*u)
    obj = grid_mesh('Tricolore',15,6,silk,['Verde','White paint','Rosso'])
    for k,p in enumerate(obj.data.polygons):
        p.material_index = k//30
    obj['breeze'] = 1.
    f.light('Mast floodlight',(.261,-.412,.222),3.896,.534,'ffefca',(.317,0.,1.178))


def sentinel(f):
    profile(f,[(0.,.066),(.174,.248),(.757,.247),(.811,.268),(.849,.266)],
            'Pale blocks',8,pi/8.)
    for i in range(8):
        p = spoke(f,.232,i*pi/4,.467)
        panel(p,0.,-.007,0.,.053,.173,'Arch shade')
    profile(f,[(.84,.273),(.981,.217),(1.041,.089),(1.101,.031)],'Piperno',8,pi/8.)
    f.lump(0.,0.,1.113,.047,.047,.068,'Capstone')


# The high part of the fortress follows a ramp over the two connected
# rock masses. Each row of rooms stops at the ramp, leaving an open passage.
curtain = [(-6.36,-1.562),(-5.306,-1.947),(-3.254,-1.995),(-2.703,-1.804),
           (-1.209,-1.831),(-.706,-2.072),(.841,-2.043),(1.326,-1.709),
           (3.169,-1.684),(3.616,-1.94),(5.136,-1.797),(5.785,-1.12),
           (5.923,.534),(5.227,1.297),(3.651,1.477),(1.09,1.536),
           (.512,1.902),(-1.16,1.894),(-1.711,1.637),(-5.252,1.587),(-6.482,.891)]
entrance = [(-7.362,-1.102),(-6.376,-1.637),(-4.916,-1.512),(-4.819,1.256),
            (-6.546,1.278),(-7.362,.917)]
battery = [(5.21,-1.419),(6.371,-1.388),(7.27,-1.802),(8.589,-1.522),
           (9.306,-.873),(9.413,.529),(8.596,1.331),(7.38,1.836),
           (6.094,1.181),(5.193,1.063)]


def scarp():
    f = island.child(name='Castel dell’Ovo • scarps')
    rng = Random(1693)
    fort(f,curtain,.227,1.372,'Tan bastion',.184,'Pavement')
    molding(f,curtain,1.316,.079,.052)
    for i,a in enumerate(curtain):
        face,length = edge(f,a,curtain[(i+1)%len(curtain)],1.372)
        shot_holes(face,length,(.259,.947),.184,rng)
        if i in (1,3,5,7,9,14,18):
            cells = max(2,round(length/.626))
            for j in range(cells):
                x = length*((j+.5)/cells-.5)
                window = face.child(x,-.723*.184,-.723)
                arched(window,.151,.234,'Piperno','Arch shade',.039,6,.184)
                for bar in (-1,0,1):
                    window.tube((bar*.049,-.028,0.),(bar*.049,.018,.251),.007,'Ironwork',n=4)
            if i%4==1:
                face.light('Tuff floodlight',(0.,-.782,-.793),4.86,.476,'ffad59',(0.,.0,.598))
    fort(f,battery,.038,.914,'Ramaglietto',.156,'Pavement')
    molding(f,battery,.873,.062,.047)
    parapet(f,battery,.933,.335,'Tan bastion',guns=(1,2,3,4,5,6,7),gaps=(9,))
    for i in range(7):
        f.box(5.826+i*.092,-.384,1.356-i*.067,.104,.912,.077,'Beach stone')
    for i in (1,3,5):
        p,q = battery[i],battery[i+1]
        face,length = edge(f,p,q,.914)
        shot_holes(face,length,(.264,.588),.156,rng)
        face.light('Battery pool',(0.,-.79,-.399),5.648,.497,'ffbc64',(0.,0.,.145))
    sentinel(f.child(9.289,.481,.753))
    sentinel(f.child(7.294,-1.701,.744))
    for x,d in ((7.494,.023),(7.817,.786),(6.628,-.693)):
        for j in range(3):
            for k in range(3-j):
                f.lump(x+.119*k,d+.103*j,.997,.061,.061,.062,'Gunmetal',n=6,bands=2)


def portale():
    rng = Random(1510)
    f = island.child(name='Castel dell’Ovo • ingresso')
    fort(f,entrance,.104,2.148,'Neapolitan yellow tuff',.141,'Pavement')
    molding(f,entrance,2.03,.123,.077)
    parapet(f,entrance,2.143,.328,'Neapolitan yellow tuff',guns=(0,4),gaps=(2,))
    for i,a in enumerate(entrance):
        face,length = edge(f,a,entrance[(i+1)%len(entrance)],2.148)
        if i!=5:
            shot_holes(face,length,(.361,.809,1.579),.141,rng)
            if i in (0,1):
                win = face.child(-.097,-.926*.141,-.926)
                arched(win,.19,.337,'Piperno',pane(rng,True),.036,6,.141)
            continue
        entry = face.child(0.,-.141*1.733,-1.733)
        arched(entry,.563,.513,'Piperno','Arch shade',.121,13,.141)
        arched(entry.child(0.,-.059),.458,.512,'Capstone','Arch shade',.037,9,.141)
        entry.box(0.,-.117,.029,.799,.424,.058,'Beach stone')
        for s in (-1,1):
            entry.box(s*.329,.018,.524,.179,.169,.079,'Capstone')
            entry.box(s*.329,-.019,.117,.17,.214,.19,'Piperno')
            gate_light(entry.child(s*.488,.051),.574,1.336)
            entry.box(s*.407,.063,.987,.094,.376,.276,'Piperno')
            cannon(entry.child(s*.589,-.519,.049,turn=s*23.))
        entry.box(0.,.037,1.163,1.067,.387,.126,'Capstone')
        entry.box(0.,.098,1.362,.92,.262,.314,'Warm blocks')
        entry.box(0.,.078,1.519,1.083,.351,.069,'Capstone')
        entry.prism([(-.116,1.389),(0.,1.286),(.116,1.389),(.098,1.489),(-.097,1.489)],
                    -.051,.087,'Piperno')
        entry.lump(0.,-.063,1.422,.073,.036,.049,'Brass',n=6)
        for x in (-.731,.731):
            sloped_panel(face,x,-.097,-.548,.089,.28,.141,'Arch shade')
        face.light('Gateway lantern',(0.,-1.026,-1.336),8.916,.625,'ffb765',(0.,0.,-.476))
    gatehouse = f.child(-5.969,-.456,2.148)
    gatehouse.box(0.,0.,.359,1.162,.867,.717,'Warm blocks')
    gatehouse.box(0.,0.,.731,1.276,.941,.082,'Capstone')
    for i in (-1,0,1):
        win = gatehouse.child(i*.356,-.443,.247)
        arched(win,.157,.209,'Piperno',pane(rng,True),.029,6)
    gatehouse.box(0.,0.,.803,1.191,.92,.087,'Pale blocks')
    gatehouse.box(-.137,-.231,.926,.3,.24,.171,'Pale blocks')
    gatehouse.box(-.137,-.231,1.029,.379,.312,.048,'Piperno')
    sentinel(f.child(-7.194,-1.065,1.961))


def parapeted_house(f, width, depth, height, rng, bays, mat='Warm blocks', tiles=False):
    """Windward windows have massive sills and smaller slits off the end walls."""
    w, b = width*.5, depth*.5
    box0 = [(-w,-b),(w,-b),(w,b),(-w,b)]
    fort(f,box0,-.037,height,mat,.031,'Pavement')
    molding(f,box0,height-.052,.074,.059)
    if tiles:
        hip(f.child(z=height+.013),width+.17,depth+.148,.318,'Cotto',.177)
        f.box(0.,0.,height+.337,width-.28,.076,.068,'Sun-baked clay')
    else:
        parapet(f,box0,height,.169,mat)
    for i,a in enumerate(box0):
        side,length = edge(f,a,box0[(i+1)%4],height)
        count = bays if not i%2 else max(1,round(depth/.559))
        shot_holes(side,length,(.196,),.031,rng)
        for j in range(count):
            pos = ((j+.5)/count-.5)*length
            if i%2==0:
                shade = pane(rng) if rng.random()<.82 else 'Arch shade'
                window = side.child(pos,-.023,-.694)
                arched(window,.164,.288,'Capstone',shade,.042,7,.031)
                window.box(0.,-.029,.007,.289,.114,.047,'Capstone')
                window.box(0.,-.026,.159,.024,.027,.322,'Ironwork')
            else:
                sloped_panel(side,pos,-.039,-.487,.096,.237,.031,'Arch shade')
        if i==0 and length>1.31:
            gate_light(side.child(length*.247,-.027,-.752),.193,.859)


def loggia(f, length, count, height):
    # A continuous line of stone arches with actual gaps to the inner gallery.
    step = length/count
    r = (step-.111)*.5
    h = height-r-.124
    for i in range(count):
        x = (i+.5)*step-length*.5
        p = f.child(x)
        arched(p,2*r,h,'Pale blocks',None,.061,9)
        for j in range(9):
            a,b = pi*j/9,pi*(j+1)/9
            p.face([(r*cos(b),.018,h+r*sin(b)),(r*cos(a),.018,h+r*sin(a)),
                    (r*cos(a),.018,height),(r*cos(b),.018,height)],'Warm blocks')
        if i%2:
            p.light('Arcade glow',(0.,.212,h*.664),.681,.131,'ffab56')
        p.box(0.,.419,h*.503,.284,.08,h+.056,'Dark wood')
    for i in range(count+1):
        p = f.child(i*step-length*.5,0.)
        p.box(0.,0.,h*.5,.083,.198,h,'Warm blocks')
        p.box(0.,0.,h,.147,.262,.084,'Capstone')
        p.box(0.,0.,.036,.17,.254,.121,'Piperno')
    f.box(0.,.329,height,length+.22,.889,.094,'Capstone')
    f.box(0.,.314,-.039,length+.219,.872,.143,'Pale blocks')
    f.box(0.,.573,height*.5,length,.233,height,'Piperno')
    f.box(0.,-.032,.094,length+.061,.097,.182,'Warm blocks')
    f.box(0.,-.031,.202,length+.09,.126,.044,'Capstone')


def normandia():
    f = island.child(-.464,-.028,1.379,name='Torre Normandia')
    rng = Random(1154)
    # Stone supports stand on either side of the road. The upper storey
    # spans it on a pair of dark arches cut from dense piperno.
    for s in (-1,1):
        f.box(0.,s*1.157,.574,1.823,1.368,1.187,'Tan bastion')
        p = f.child(0.,s*1.869,turn=90.+90.*s)
        for i in (-1,0,1):
            slit = p.child(i*.519)
            arched(slit.child(z=.331),.163,.293,'Piperno',pane(rng),.061,n=7)
        gate_light(p.child(.293),.837,1.113)
    for s in (-1,1):
        face = f.child(s*.911,0.,.429,s*90.)
        arched(face,.914,.291,'Piperno','Arch shade',.109,13)
        for p in (-1,1):
            face.box(p*.499,-.039,.197,.116,.231,.293,'Piperno')
            face.box(p*.516,-.031,.313,.178,.317,.081,'Capstone')
    plan = [(-.896,-1.841),(.896,-1.841),(.896,1.84),(-.896,1.84)]
    fort(f,plan,1.046,2.109,'Neapolitan yellow tuff',.031,'Pavement')
    molding(f,plan,1.071,.137,.106,'Capstone')
    molding(f,plan,2.087,.058,.056,'Capstone')
    parapet(f,plan,2.13,.293,'Warm blocks',crenels=True)
    for i,a in enumerate(plan):
        face,width = edge(f,a,plan[(i+1)%4],2.109)
        n = 5 if i%2 else 3
        for j in range(n):
            p = face.child((j-(n-1)*.5)*width/n,-.024,-.716)
            arched(p,.198,.31,'Piperno',pane(rng,j==1),.059,9,.031)
            p.box(0.,-.023,.03,.311,.136,.063,'Capstone')
            p.box(0.,-.031,.17,.028,.045,.363,'Ironwork')
        if i in (0,3):
            face.light('Tower wash',(0.,-1.271,-1.061),19.437,.94,'ffbc73',(0.,0.,-.271))
    f.box(.0,.318,2.263,.709,.73,.318,'Pale blocks')
    f.box(.0,.318,2.422,.788,.821,.056,'Capstone')
    flag(f.child(.0,.318,2.441,turn=-28.))


def cannone():
    f = island.child(name='Castel dell’Ovo • terrazza dei cannoni')
    rng = Random(1494)
    loop = [(2.617,-1.384),(3.698,-1.826),(5.127,-1.657),(5.631,-1.072),
            (5.716,.397),(5.207,1.178),(3.049,1.276),(2.691,.962)]
    fort(f,loop,1.299,2.651,'Neapolitan yellow tuff',.092,'Pavement')
    molding(f,loop,2.568,.121,.069)
    parapet(f,loop,2.668,.319,'Warm blocks',guns=(0,1,2,3,4,5),gaps=(7,))
    for i,a in enumerate(loop):
        face,length = edge(f,a,loop[(i+1)%len(loop)],2.651)
        shot_holes(face,length,(.26,.983),.092,rng)
        if length>1.036:
            arc = face.child(0.,-.721*.092,-.721)
            arched(arc,.182,.249,'Piperno',pane(rng,True),.039,7,.092)
        if i in (0,2,3):
            face.light('Bastion lamps',(0.,-.758,-1.103),6.749,.519,'ffb467',(0.,0.,-.317))
    sentinel(f.child(5.013,-1.603,2.423))
    keep = f.child(3.716,.018,2.657,name='Torre Maestra')
    parapeted_house(keep,1.372,1.843,1.139,rng,2,mat='Pale blocks')
    for side in (-1,1):
        keep.box(.334,.696*side,1.278,.327,.303,.261,'Warm blocks')
        keep.box(.334,.696*side,1.397,.401,.331,.056,'Capstone')
    keep.light('Keep doorway',(-1.641,-.671,.27),18.871,.757,'ffbe72',(-.719,0.,.733))
    keep.light('Maestra parapet',(1.247,-2.18,.147),12.44,.791,'ffd693',(.161,-.943,.724))


def castel():
    scarp()
    portale()
    rng = Random(1279)
    f = island.child(name='Castel dell’Ovo • caserme')
    for u,v,w,d,h,tile,stone in (
            (-4.411,-1.094,1.606,1.137,1.076,False,'Pale blocks'),
            (-3.103,1.026,3.307,1.051,1.123,True,'Tan bastion'),
            (1.612,-1.098,2.196,1.112,1.323,False,'Warm blocks'),
            (1.741,1.053,1.904,1.028,1.486,True,'Pale blocks')):
        parapeted_house(f.child(u,v,1.368),w,d,h,rng,round(w/.544),stone,tile)
    loggia(f.child(-2.488,-1.696,1.517),1.898,4,.886)
    loggia(f.child(1.573,1.584,1.483,180.),1.698,4,.853)
    f.box(-2.498,-1.192,1.439,2.096,1.141,.213,'Neapolitan yellow tuff')
    for i in range(48):
        x = -5.067+i*.161
        z = min(2.637,1.42+max(i-5,0)*.033)
        f.box(x,0.,(z+1.211)*.5,.167,.942,z-1.211,'Pavement')
        for s in (-1,1):
            f.box(x,s*.487,z+.084,.167,.089,.177,'Capstone')
    f.box(1.434,1.16,3.111,.121,.126,.679,'Piperno')
    f.box(1.434,1.163,3.347,.368,.117,.089,'Piperno')
    for u in (-4.591,-3.913,-.128,1.357,2.168):
        gate_light(f.child(u,-1.716,1.431),.326,1.231)
    for u,d in ((-6.336,-3.661),(-3.756,-4.091),(-1.415,-3.726),
                (2.241,-3.214),(4.119,-3.911),(7.198,-2.864)):
        f.light('Battery floodlights',(u,d,.716),18.64,1.116,
                'ffbb69',(u+.391,-1.603,1.863))
    normandia()
    cannone()


def boulder(f, rx, rd, h, rng, mat, n=7, solid=True):
    tilt = rng.uniform(-.223,.211)
    lean = rng.uniform(-.187,.263)
    points = []
    for z,size in ((-.28,.87),(.247,1.073),(.86,.681),(1.,.332)):
        for j in range(n):
            r = size*rng.uniform(.78,1.143)
            a = (j+rng.uniform(-.149,.151))*2*pi/n
            points.append((rx*(lean*z+r*cos(a)),rd*(tilt*z+r*sin(a)),
                           h*(z+rng.uniform(-.136,.081))))
    faces = []
    for i in range(3):
        for j in range(n):
            a,b = n*i+j,n*i+(j+1)%n
            faces.append((a,b,b+n,a+n))
    faces.append(tuple(range(3*n,4*n)))
    if solid:
        faces.append(tuple(reversed(range(n))))
    f.shape(points,faces,mat)


def scrub(f, r, rng):
    for j in range(4):
        x,d = rng.uniform(-.63,.63)*r,rng.uniform(-.42,.42)*r
        f.lump(x,d,r*.26,r*.573,r*.517,r*.393,'Cliff scrub',rng,n=6,bands=3)
        if j%2:
            f.lump(x,d,r*.611,r*.233,r*.27,r*.226,'Flowering broom',rng,n=5,bands=2)


def tufa():
    rng = Random(1671)
    spray = Random(1427)
    base = island.child(name='Megaride • rock garden')
    for loop,rise,breadth in ((entrance,.479,.413),(curtain,.966,.573),(battery,.483,.437)):
        rim = offset(loop,-.193)
        plinth = offset(loop,-.367)
        fort(base,plinth,-.223,.19,'Wet rock',.18)
        for i,a in enumerate(rim):
            if (loop==entrance and i>=3) or (loop==curtain and i>=17):
                continue
            p,length = edge(base,a,rim[(i+1)%len(rim)])
            count = max(2,int(length/.242))
            for k in range(count+1):
                x = length*(k/count-.5)+rng.uniform(-.07,.066)
                height = rise*rng.uniform(.26,1.121)*(.938+.197*cos(i*2.915+k*.511))
                tone = rng.choice(('Calcite','Yellow rock','Iron oxide','Pale rock','Iron oxide'))
                root = p.child(x,rng.uniform(-.261,.178),.028,rng.uniform(-41.,42.))
                boulder(root,rng.uniform(.157,.391),breadth*rng.uniform(.629,1.278),
                        height,rng,tone,n=6)
                if height>.62 and rng.random()<.163:
                    scrub(root.child(0.,-.071,height*.941),rng.uniform(.119,.296),rng)
                for j in range(2):
                    q = p.child(x+rng.uniform(-.14,.14),-breadth-rng.uniform(-.087,.33),
                                .0,rng.uniform(-71.,79.))
                    stone = rng.choice(('Ash rock','Grotto','Pale rock','Wet rock'))
                    boulder(q,rng.uniform(.084,.222),rng.uniform(.131,.299),
                            rng.uniform(.081,.406)*rise,rng,stone,n=5)
                if spray.random()<.57:
                    for j in range(9):
                        u,v = x+spray.uniform(-.19,.19),-breadth-spray.uniform(.131,.537)
                        r = spray.uniform(.041,.163)
                        z = spray.uniform(.019,.037)
                        p.face([(u-r,v,z),(u,v-.071,z+.009),(u+r,v+.031,z),(u+.034,v+.059,z+.006)],
                               spray.choice(('84b1b5','cee1d6','6d9b9e','ebf2e1')))


def visitor(f, rng, h=.181):
    h *= rng.uniform(.841,1.127)
    cloth = rng.choice(('Teal','Rosso','Napoli blue','Lemon','White paint','Indigo','Sail'))
    for s in (-1,1):
        f.tube((s*.089*h,s*.06*h,.0),(s*.076*h,0.,h*.433),.048*h,'Indigo',n=4)
    f.tube((0.,0.,.33*h),(0.,0.,.747*h),.153*h,cloth,.124*h,n=5)
    f.lump(0.,0.,.837*h,.134*h,.126*h,.173*h,'Face',n=6,bands=2)
    if rng.random()<.34:
        f.tube((0.,0.,.889*h),(0.,0.,.986*h),.19*h,'Sail',.087*h,n=6)


def lantern(f, h, twin=False, shine=True):
    profile(f,[(0.,.061),(.111,.059),(.147,.041),(.234,.036),(.277,.02),(h,.017)],
            'Ironwork',7)
    for s in ((-1,1) if twin else (0,)):
        if s:
            f.line([(0.,0.,h-.163),(.124*s,0.,h-.09),(.137*s,0.,h)],.017,'Ironwork',n=5)
        p = f.child(.137*s,0.,h)
        p.tube((0.,0.,-.013),(0.,0.,.036),.038,'Brass',.061,n=6)
        p.tube((0.,0.,.036),(0.,0.,.157),.039,'Harbour light',.067,n=6)
        p.tube((0.,0.,.154),(0.,0.,.221),.091,'Ironwork',.024,n=6)
        p.lump(0.,0.,.214,.023,.023,.028,'Brass',n=5,bands=2)
    if shine:
        f.light('Passeggiata',(0.,0.,h+.034),4.27 if twin else 3.48,.223,'ffb66a')


def causeway():
    rng = Random(1901)
    f = island.child(-11.658,-.09,name='Passaggio Castel dell’Ovo')
    f.box(0.,0.,.148,8.54,1.358,.462,'Seawall')
    f.box(0.,0.,.378,8.641,1.417,.072,'Beach stone')
    slab(f,0.,0.,.417,8.491,1.11,'Pavement')
    for s in (-1,1):
        for j in range(22):
            x = (j-10.5)*.389
            p = f.child(x,s*.697,.0,rng.uniform(0.,91.))
            boulder(p,.276,.263,rng.uniform(.183,.314),rng,
                    rng.choice(('Grotto','Pale rock','Ash rock','Beach stone')),n=5)
            p = f.child(x,s*rng.uniform(.901,1.053),0.,rng.uniform(0.,81.))
            boulder(p,.191,.197,rng.uniform(.087,.181),rng,
                    rng.choice(('Grotto','Pale rock','Wet rock')),n=5)
            f.box(x,s*.641,.448,.381,.143,.089,'Beach stone')
            f.box(x,s*.631,.498,.028,.027,.187,'Ironwork')
        f.box(0.,s*.631,.578,8.574,.027,.026,'Ironwork')
        for j in range(5):
            x = (j-2)*1.923+.168*s
            lantern(f.child(x,.589*s,.43,turn=90.),.597,twin=j==1)
    for i in range(26):
        x,d = rng.uniform(-4.22,3.747),rng.uniform(-.513,.502)
        visitor(f.child(x,d,.418,rng.uniform(0.,360.)),rng)


def forward_bastions():
    """Two angular returns in the sea wall, lowered for the guns on the west face."""
    rng = Random(1638)
    f = island.child(name='Castel dell’Ovo • rivellini')
    for j,(z,loop) in enumerate((
            (1.823,[(-5.984,-1.228),(-5.166,-2.446),(-3.759,-2.846),
                    (-3.133,-2.271),(-2.94,-1.368)]),
            (1.437,[(.604,-1.611),(1.426,-2.186),(2.332,-2.313),
                    (3.106,-1.77),(3.269,-1.182)]))):
        fort(f,loop,.139,z,'Ramaglietto',.227,'Pavement')
        molding(f,loop,z-.094,.116,.061)
        parapet(f,loop,z,.349,'Warm blocks',guns=(1,),gaps=(4,))
        for k in range(4):
            p = loop[k]
            wall,length = edge(f,p,loop[k+1],z)
            shot_holes(wall,length,(.249,.892),.227,rng)
            if k==1:
                for s in (-1,1):
                    port = wall.child(s*.211*length,-.671*.227,-.671)
                    arched(port,.129,.177,'Piperno','Arch shade',.041,6,.227)
                wall.light('Ravelin lamp',(-.17,-1.197,-.676),5.87,.481,'ffbb73',(0.,0.,-.334))
            for i in range(6):
                q = wall.child(length*(i/6.-.5),rng.uniform(-.369,-.224),-z)
                boulder(q,.27,.384,rng.uniform(.287,.641),rng,
                        rng.choice(('Calcite','Grotto','Iron oxide','Pale rock')))
        if j==0:
            sentinel(f.child(-5.168,-2.387,z-.161))
            gate_light(f.child(-4.207,-1.734,z),.358,1.138)
    for x,d,w,deep,h in ((-6.461,-1.971,.723,.573,.918),(-5.047,-3.176,.617,.467,.729),
                          (-4.257,-3.489,.896,.483,.467),(.121,-2.656,.736,.477,.889),
                          (3.859,-2.51,.889,.674,1.037),(4.878,-2.393,.784,.628,1.095),
                          (5.553,-1.997,.683,.418,.617),(8.331,-1.897,.587,.573,.403)):
        ridge = f.child(x,d,turn=rng.uniform(-17.,37.))
        boulder(ridge,w,deep,h,rng,rng.choice(('Yellow rock','Iron oxide','Pale rock')),n=8)
        for j in range(9):
            chip = ridge.child(rng.uniform(-w,w),-deep*rng.uniform(.248,1.432),0.,rng.uniform(-41.,41.))
            boulder(chip,rng.uniform(.104,.311),rng.uniform(.126,.33),
                    h*rng.uniform(.12,.786),rng,rng.choice(('Wet rock','Ash rock','Grotto')))
        if h>.779:
            scrub(ridge.child(z=h*.937),.236,rng)


def vesuvio():
    """The older Somma rim, the col and the younger cone, over Ercolano."""
    ridge = [(-42.,1.941),(-24.,2.689),(-14.8,3.509),(-10.,3.996),(-7.318,4.242),(-5.644,4.434),
             (-4.221,4.787),(-3.039,5.166),(-2.176,5.519),(-1.79,5.574),
             (-1.537,5.559),(-.683,5.311),(.025,5.137),(.431,5.171),
             (1.741,5.597),(2.288,5.784),(2.66,5.878),(2.872,5.861),
             (3.227,5.733),(4.971,5.146),(6.476,4.786),(7.783,4.546),
             (10.077,4.212),(13.11,3.711),(17.316,3.308),(23.,2.679),(42.,2.117)]
    def outline(u):
        for (x,h),(x1,h1) in zip(ridge,ridge[1:]):
            if u<=x1:
                return h+(h1-h)*(u-x)/(x1-x)
        return 3.046

    def mount(u,v):
        # Split a broad flank into radial ravines. The old rim is slightly
        # farther back and rougher than the smooth ash of Gran Cono.
        t = (v-.824)/.824
        q = u+t*.667*sin(u*.679+.374)
        a = (q-2.749)/(1.+1.237*abs(t))+.189*sin(3.14*q+v*11.314)
        channel = noise.fractal((1.547*a,4.663*v,1.417),.868,2.09,5)
        valley = noise.noise((.768*q,5.693*v,3.416))
        tread = noise.fractal((a*7.914,v*17.373,2.153),.789,2.427,4)
        peak = outline(q)+.037*channel+.037*valley+.016*tread
        py = 2.881+(peak-2.881)*(1.-abs(t)**.887)
        py += (.126*channel+.17*valley+.049*tread)*min(1.,abs(t)*6.4)
        py -= max(.0,t)*4.12
        return py,channel,valley,tread

    def project(u,d,py):
        py += .272
        dz = (py*(distance+d*cos(angle))-focus*d*sin(angle))/(focus*cos(angle)+py*sin(angle))
        k = (distance+d*cos(angle)-dz*sin(angle))/focus
        return xyz(u*k,d,target+dz)

    # Preserve the cool blue of the volcano across the five lighting times.
    surface('Vesuvian basalt','7a84a2',.919)
    tree = material('Vesuvian basalt').node_tree
    mix = tree.nodes.new('ShaderNodeMixRGB')
    attr = tree.nodes.new('ShaderNodeAttribute')
    attr.attribute_name = 'Sunlit lava'
    tree.links.new(attr.outputs['Fac'],mix.inputs[0])
    lower = tree.nodes.new('ShaderNodeMixRGB')
    moss = tree.nodes.new('ShaderNodeAttribute')
    moss.attribute_name = 'Woodland'
    tree.links.new(moss.outputs['Fac'],lower.inputs[0])
    tree.links.new(mix.outputs[0],lower.inputs[1])
    for frame,phase in moments:
        dark,light,gain = {
            'day':('416188','82a3bd',1.38),'night':('122444','325587',.584),
            'evening':('445884','aa8687',1.269),'dawn':('4b5480','d39ca2',1.13),
            'dusk':('2f3967','8c687e',.838)}[phase]
        key(mix.inputs[1],'default_value',color(dark,gain),frame)
        key(mix.inputs[2],'default_value',color(light,gain),frame)
        wood = {'day':'49666c','dawn':'67637b','evening':'574f59',
                'dusk':'3e3c4b','night':'101f33'}[phase]
        key(lower.inputs[2],'default_value',color(wood,gain),frame)
    grain = tree.nodes.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value = 13.12
    grain.inputs['Detail'].default_value = 3.71
    tree.links.new(tree.nodes.new('ShaderNodeNewGeometry').outputs['Position'],grain.inputs[0])
    surface0 = tree.nodes.new('ShaderNodeMixRGB')
    surface0.blend_type = 'MULTIPLY'
    surface0.inputs[0].default_value = .584
    tree.links.new(lower.outputs[0],surface0.inputs[1])
    tree.links.new(grain.outputs['Fac'],surface0.inputs[2])
    emission = tree.nodes.new('ShaderNodeEmission')
    tree.links.new(surface0.outputs[0],emission.inputs[0])
    tree.links.new(emission.outputs[0],tree.nodes['Material Output'].inputs[0])
    light,forest = [],[]
    def point(i,j):
        u,v = i*.059-12.98,j/64.
        py,b,c,t = mount(u,v)
        d = 94.2+v*(11.972+.621*sin(.637*u))
        grad = (outline(u-.173)-outline(u+.173))/.346
        mask = .256+grad*.441+b*.279+c*.292+t*.39
        light.append(max(0.,min(1.,.164+mask*(.238+.862*v))))
        forest.append(min(.913,max(0.,(4.749-py)*.56+b*.327+c*.421-t*.438)))
        return project(u,d,py)
    volcano = grid_mesh('Valley • Somma Vesuvius',446,64,point,'Vesuvian basalt')
    volcano.data.attributes.new('Sunlit lava','FLOAT','POINT').data.foreach_set('value',light)
    volcano.data.attributes.new('Woodland','FLOAT','POINT').data.foreach_set('value',forest)
    volcano.visible_shadow = volcano.visible_glossy = False

    rng = Random(1944)
    town = Frame('Valley • Ercolano')
    for i,tone in enumerate(('b49e98','c99682','8f7067','9b94a3','b7a284','675c60','514c57')):
        surface('Shoreside %d'%i,tone,.714)
    haze(['Shoreside %d'%i for i in range(7)],60.,99.,.217)
    surface('Far lamps','ffbb52',.341,glow=2.861)
    for j in range(9):
        u = -7.1+rng.uniform(-.714,.664)
        while u<13.8:
            w = rng.uniform(.061,.134)
            u += w+rng.uniform(-.012,.038)
            v = .211+.031*j+rng.uniform(-.013,.013)
            suburb = noise.fractal((.514*u,4.417*v,1.349),.829,2.01,4)
            quota = .741-j*.081+suburb*.641-.091*max(0.,abs(u-3.)-7.43)
            if rng.random()>quota:
                continue
            d = 94.2+v*(11.972+.621*sin(.637*u))
            x,z = sight.at(u,.5-(mount(u,v)[0]+.272)/sight.rise,d)
            f = town.child(x,d,z-.063,turn=rng.uniform(-15.,21.))
            w *= 1.36
            h = rng.uniform(.053,.166)
            f.box(0.,0.,h*.5-.128,w,.148,h+.256,'Shoreside %d'%rng.randint(0,4))
            f.box(0.,0.,h,w+.011,.162,.021,'Shoreside %d'%rng.randint(5,6))
            if rng.random()<.289:
                panel(f,.014,-.078,h*.47,.049,.039,'Far lamps')


# The far shore as (depth, place in the frame), from the harbour round the gulf to the horizon.
riviera = [(22.,-6.7),(26.,-5.3),(29.,-4.2),(32.,-3.),(35.,-1.9),(38.,-1.1),(42.,-.05),(45.,.6),
           (48.,1.7),(51.,3.3),(56.,5.7),(63.,8.),(72.,10.5),(81.,12.7),(88.,14.7),(offing,16.1)]
painted = 67.   # From this depth on the towns belong to the sky card.


def far_shore(d):
    """Water line of the far side, x at depth d."""
    for (a,u),(b,v) in zip(riviera,riviera[1:]):
        if d<=b:
            break
    return (u+(v-u)*max(0.,min(1.,(d-a)/(b-a))))/sight.scale(d,gulf(d))


def plain(x,d):
    """The ground behind the quays, rising a little inland."""
    return gulf(d)+.33+.61*(1.-exp(-.058*max(0.,far_shore(d)-x)))


def castel_nuovo():
    """The Maschio Angioino from the west, in metres. The marble arch of Alfonso of Aragon fills the gap
    between two of the round towers of piperno. The fifth tower, by the sea, is of yellow tuff."""
    b = city_parts()
    piperno,scarp,marble,tufa = '948b83','7f7770','f1ebde','d0ac72'
    def torre(x,y,h,tone,foot,r=8.6):
        lathe(b,x,y,[(-6.,1.4*r),(9.,1.1*r)],foot,16)
        lathe(b,x,y,[(9.,1.15*r),(10.,1.15*r),(10.,r),(h-5.,r),(h-3.,1.15*r),(h,1.15*r)],tone,16)
        for k in range(12):
            b.block(x+1.08*r*cos(k*pi/6),y+1.08*r*sin(k*pi/6),h+1.,2.4,2.4,2.4,tone)
        for a,z in ((-.8,.4),(-.8,.68),(-.1,.55),(.55,.36),(.55,.7)):
            bd._pane(b,x,y,a,1.01*r,0.,z*h,1.5,2.7,'smoke')
    def wall(x,y,w,l,h,tone):
        b.block(x,y,h/2,w,l,h,tone)
        for i in range(max(2,round(max(w,l)/4.6))):
            t = (i+.5)/max(2,round(max(w,l)/4.6))-.5
            for s in (-1,1):
                b.block(x+(t*w if w>l else s*.45*w),y+(s*.45*l if w>l else t*l),h+.9,2.2,2.2,1.9,tone)
    wall(-3.,0.,56.,5.,27.,piperno)
    wall(-31.,25.,5.,48.,25.,piperno)
    wall(30.,22.,5.,42.,25.,tufa)
    wall(0.,48.,60.,5.,25.,tufa)
    b.block(-13.,34.,17.,30.,26.,34.,tufa)
    frieze(b,-13.,34.,[(34.,32.,28.),(40.,8.,6.)],'a85a44')
    b.block(17.,37.,13.,22.,18.,26.,'dcc190')
    frieze(b,17.,37.,[(26.,24.,20.),(31.,14.,1.)],'b0624a')
    torre(-31.,0.,37.,piperno,scarp)
    torre(-3.,-1.,39.,piperno,scarp)
    torre(25.,0.,37.,piperno,scarp)
    torre(34.,45.,35.,tufa,'b8965f')
    torre(-30.,50.,34.,piperno,scarp)
    # Two arches, a row of niches and a curved gable one above the other.
    b.block(11.,-1.,17.5,11.4,6.5,35.,marble)
    for z,w in ((13.8,12.6),(25.4,12.6),(33.6,12.2)):
        b.block(11.,-1.3,z,w,7.4,1.1,marble)
    bd._pane(b,11.,-1.,0.,3.4,0.,0.,6.2,11.4,'smoke')
    bd._pane(b,11.,-1.,0.,3.4,0.,15.6,6.,8.4,'smoke')
    for i in range(4):
        bd._pane(b,11.,-1.,0.,3.4,(i-1.5)*2.5,27.,1.5,5.2,'9a8f80')
    polygon(b,[(11.-5.6,34.4),(11.+5.6,34.4),(11.+4.3,37.6),(11.,39.4),(11.-4.3,37.6)],-3.6,5.,marble)
    return b


def stazione():
    """The cruise terminal of 1936: two pale wings with a tall open hall between them."""
    b = city_parts()
    pale = bd.facade('efe7d8',.13,.15,pane=(.56,.6),lit=.44)
    for s in (-1,1):
        b.block(s*.98,0.,.25,1.42,.62,.5,pale)
        b.block(s*.98,0.,.52,1.47,.67,.05,'f4eee2')
        b.block(s*.29,-.02,.37,.2,.7,.74,'f4eee2')
    b.block(0.,.04,.33,.42,.56,.66,'smoke')
    b.block(0.,0.,.725,.8,.74,.06,'f4eee2')
    return b


def container():
    """Stacked boxes on the quay under the cranes."""
    b,rng = city_parts(),Random(1967)
    for i in range(15):
        x = (i%8-3.5)*.56+rng.uniform(-.04,.04)
        for j in range(rng.randint(1,4)):
            b.block(x,.42*(i//8),.06+.115*j,.47,.17,.11,
                    rng.choice(('a9583c','4d7488','c0a052','6d8463','9a958c','96463c','d8d2c6')))
    return b


def porto():
    """Round the gulf from Castel Nuovo to Torre del Greco."""
    town = bd.City('Napoli est',1631,start=24.,near=26.,far=89.,level=gulf(26.)+.33,top=.42,turn=.47,
                   shrink=.55,cell=(6.2,4.9),storey=.31,pitch=.255,street=.42,haze=(.05,.43),sky=.12,
                   paint=painted)
    town.ground = plain

    def raise_at(parts,name,u,d,turn=0.,**look):
        return town.put(parts,u/sight.scale(d,plain(0.,d)),d,turn,name=name,**look)

    raise_at(castel_nuovo(),'Castel Nuovo',-1.68,41.4,.17,scale=.056,flood=.36,sink=.1,haze=.06)
    town.reserve(-2.9,37.4,4.8,3.4,.17)

    # Glass and steel of the Centro Direzionale, over the station yards.
    for i,(u,d,h,w,l,style,crown,tone) in enumerate((
            (-5.22,74.,1.9,.8,.8,'stone','flat','cbb393'),(-4.78,70.,2.5,.85,.72,'glass','flat','6d8597'),
            (-4.33,76.,2.9,.62,.62,'fins','mast','b9b1a4'),(-3.92,69.,2.2,.95,.7,'ribbon','flat','a9b3b8'),
            (-3.46,72.,2.7,.56,.76,'glass','slope','5f7c92'),(-3.05,72.6,2.6,.56,.76,'glass','slope','5f7c92'),
            (-2.55,75.,2.1,.8,.7,'glass','notch','7a90a0'))):
        raise_at(bd.skyscraper(h,w,l,style=style,crown=crown,tone=tone,pitch=.17,storey=.2,lit=.4),
                 'Centro Direzionale • %d'%i,u,d,.3)

    # Campanili and domes from the Carmine to Torre del Greco.
    majolica = '7fa08e'
    raise_at(bd.tower(2.3,.38,wall='ead9b8',head='onion',cap='b98d45',share=.76,storeys=5),
             'Carmine Maggiore',1.25,54.5,.35,flood=.3)
    raise_at(bd.domed(1.6,1.05,wall='e9d3aa',cap=majolica,portico=False,wings=1.2),
             'Santa Croce al Mercato',-.2,58.,.3,flood=.26)
    raise_at(bd.church(1.7,1,wall='f0dfc0',roof='b0624a',cap='c79a45',head='dome',crossing='dome'),
             'San Giovanni a Teduccio',5.5,64.,.5,flood=.24)
    raise_at(bd.domed(1.75,1.15,wall='eed2a4',cap='6e94a0',portico=False,turrets=2),
             'San Ciro a Portici',7.45,70.,.36,flood=.27)
    raise_at(bd.church(1.8,1,wall='f1e3c8',roof='b0624a',cap=majolica,head='onion',crossing='dome'),
             'Santa Maria a Pugliano',9.35,75.5,.42,flood=.24)
    raise_at(bd.domed(1.75,1.1,wall='f2e4cc',cap='c2964a',portico=False,wings=1.3),
             'Santa Croce a Torre del Greco',11.1,81.,.3,flood=.27)
    raise_at(bd.tower(1.75,.33,wall='ead9b8',head='pyramid',cap='b0624a',share=.8,storeys=4),
             'Campanile di Torre del Greco',11.55,81.6,.3,flood=.2)

    corners = [(p*cos(.47)-q*sin(.47),p*sin(.47)+q*cos(.47)) for p in (-3.3,3.3) for q in (-2.6,2.6)]
    def ashore(x,d):
        k = town.size(d)
        return x*sight.scale(d)>-9.2 and all(
            d+k*q>23. and far_shore(d+k*q)-x-k*p>.5 for p,q in corners)
    draw = Random(1787)
    def quarter(x,d):
        town.where = None       # A block that lies ashore keeps all of its houses.
        if 47.<d<66. and far_shore(d)-x<6.8:
            return 'industry'
        chance = draw.random()
        if chance<.05:
            return 'park'
        if d<56.:
            return 'old' if chance<.7 else 'quarter'
        return 'old' if chance<.44 else 'quarter' if chance<.72 else 'estate' if chance<.8 else 'villas'
    town.fill(kinds=quarter,walls=('efd2a0','e6b48a','d79270','f2e5cd','cc8064','e3c79c','dcd0be'),
              roofs=('b96a4e','a95f4a','c67c5c','cdbca4'),trees=('4b6039','5d7040','3f5638','71804a'),
              roof=('hip','flat','hip'),old=('hip','flat','hip'),rise=.17,floors=(3,4,4,5),slabs=(6,7,8),
              cypress=.2,pines=.3,leafy=.7,lit=.36,lamps=3,paving='b3a595',lawn='76824f',where=ashore)
    town.stats()

    # Solid ground from the quays to the back of the town, and the wall along the water. The painted
    # part begins under the modelled one, so that no gap opens between them when the view turns.
    ground = bd._matter('ab9c8b',town.haze,town.sky,shade=.84,grain=.8,pools=.4)
    stone,coping = (bd._matter(t,town.haze,town.sky,shade=.8,grain=2.2) for t in ('9f8f7c','cdbfa8'))
    for name,begin,end,sunk in (('Litorale',22.,painted,.035),('Valley • Litorale',painted-13.,88.8,.12)):
        steps = [begin+(end-begin)*i/30 for i in range(31)]
        def point(i,j):
            d = steps[i]
            a,b = far_shore(d),-9.6/sight.scale(d)
            x = a+(min(a-1.,b)-a)*(j/9)**1.4
            return xyz(x,d,plain(x,d)-sunk)
        grid_mesh(name,30,9,point,ground)
        b = city_parts()
        for d,e in zip(steps,steps[1:]):
            x,y = far_shore(d)-sunk,far_shore(e)-sunk
            top,rear = plain(x,d)+.065-sunk,plain(y,e)+.065-sunk
            b.face([(x,d,gulf(d)-.3),(y,e,gulf(e)-.3),(y,e,rear),(x,d,top)],stone)
            b.face([(x,d,top),(y,e,rear),(y-.42,e,rear),(x-.42,d,top)],coping)
        ob = b.draw(name+' • banchina',0.,0.,0.)
        ob.rotation_euler.z = 0
        ob.data.transform(bd._to_world)
    b = city_parts()

    def molo(u,d,v,e,wide,top=.36):
        """A mole between two places in the frame, given with their depths."""
        x,y = u/sight.scale(d,gulf(d)),v/sight.scale(e,gulf(e))
        n = hypot(y-x,e-d)
        p,q = -(e-d)/n*wide/2,(y-x)/n*wide/2
        deck = [(x-p,d-q),(y-p,e-q),(y+p,e+q),(x+p,d+q)]
        z = [gulf(c)+top for c in (d,e,e,d)]
        b.face([(*a,h) for a,h in zip(deck,z)],coping)
        for i in range(4):
            j = (i+1)%4
            b.face([(*deck[i],z[i]-top-.3),(*deck[j],z[j]-top-.3),(*deck[j],z[j]),(*deck[i],z[i])],stone)
        return (x+y)/2,(d+e)/2,gulf((d+e)/2)+top,atan2(e-d,y-x)

    x,d,z,a = molo(.1,45.4,3.45,46.8,1.7)
    bd.put(stazione(),'Stazione Marittima',x-.3,d+.1,z-.01,a,haze=.09,flood=.22)
    molo(-1.3,39.2,-.1,40.2,.5)
    x,d,z,a = molo(2.9,51.6,6.1,58.2,1.9)
    for i,(t,tone) in enumerate(((-.4,'4a7394'),(-.13,'4a7394'),(.15,'b4543f'),(.42,'b4543f'))):
        dx,dd = cos(a),sin(a)
        r = t*7.4
        e = d+r*dd
        bd.put(bd.crane(1.75,'harbour',tone=tone,raised=i==2),'Terminal container • gru %d'%i,
               x+r*dx+.35*dd,e-.35*dx,gulf(e)+.35,a-pi/2,haze=.14)
    bd.put(container(),'Terminal container • cataste',x-.42*sin(a),d+.42*cos(a),gulf(d)+.36,a,haze=.13)
    ob = b.draw('Porto • moli',0.,0.,0.)
    ob.rotation_euler.z = 0
    ob.data.transform(bd._to_world)


def crociere():
    """A liner at the terminal, ferries for the islands, and ships waiting in the roads."""
    def at(parts,name,u,d,turn,**look):
        bd.put(parts,name,u/sight.scale(d,gulf(d)),d,gulf(d),turn,**look)
    at(bd.ship(4.4,'cruise',hull='31506e'),'Nave da crociera',1.72,44.,.09,haze=.06)
    at(bd.ship(1.7,'ferry',hull='2f5c86'),'Traghetto • Ischia',-.3,38.8,.28,haze=.05)
    at(bd.ship(2.2,'ferry',hull='b4452f'),'Traghetto • Capri',7.1,34.2,-.24,haze=.04)
    at(bd.ship(3.,'container',hull='35546c'),'Portacontainer • Vigliena',5.35,52.6,.95,haze=.12)
    at(bd.ship(3.1,'container',hull='7c3a30'),'Portacontainer in rada',15.6,63.,.21,haze=.2)
    at(bd.ship(2.3,'cargo',hull='46564f'),'Mercantile in rada',19.4,74.,2.9,haze=.25)
    at(bd.ship(1.6,'ferry',hull='e9edf0'),'Aliscafo',12.6,45.,.16,haze=.1)
    rng = Random(1926)
    for i,(u,d) in enumerate(((3.9,31.),(8.9,39.),(10.7,27.),(13.9,33.),(16.9,28.),(18.1,41.),(20.6,34.),(9.8,52.))):
        at(bd.ship(rng.uniform(.62,.9),'sail'),'Vele • %d'%i,u,d,rng.choice((.35,2.7))+rng.uniform(-.4,.4),haze=.03+.002*d)


def cut_to(name, found, left, right, shelve=0.):
    """Keep the part of a painted range between two places in the frame.

    shelve is the width over which both ends come down to the water.
    """
    for ob in [o for o in bpy.data.objects if o.name.startswith('Valley • '+name)]:
        rows = len(ob.data.vertices)//len(found.us) if ob.name.endswith(name) else 0
        shape = bmesh.new()
        shape.from_mesh(ob.data)
        away = []
        for v in shape.verts:
            if rows:
                x,d,z = found.points[v.index//rows,v.index%rows]
            else:
                q = ob.matrix_basis @ v.co
                x,d,z = xyz(1.,0.,0.).dot(q),xyz(0.,1.,0.).dot(q),q.z
            u,top = sight.see(x,d,z)
            inside = min(u-left,right-u)
            if inside<(0. if rows else shelve+.1):
                away.append(v)
            elif rows and inside<shelve and top<skyline:
                x,z = sight.at(u,skyline-(skyline-top)*(inside/shelve)**.62,d)
                v.co = xyz(x,d,z)
        bmesh.ops.delete(shape,geom=away,context='VERTS')
        shape.to_mesh(ob.data)
        shape.free()


def vomero():
    """The hill above Chiaia with the star fort of Sant'Elmo and the charterhouse below it."""
    top = [(-17.,1.7),(-14.3,2.2),(-12.4,2.42),(-10.6,2.76),(-9.95,2.94),(-8.6,2.88),(-8.15,2.46),
           (-7.65,1.93),(-7.1,1.18),(-6.5,.62),(-5.7,.2),(-4.4,.02)]
    hill = bd.hills('Vomero',top,97.,skyline,haze=.2,woods=('4d5f43','7a7d52'),canopy=.05,soft=False,
                    seed=5,lights=(230,-12.9,-7.7))
    cut_to('Vomero',hill,-16.5,-5.)
    b = city_parts()
    tufa,shade = 'd6b27b','b08d5e'
    # The points of the star show as folds in one long battered wall.
    plan = [(-48,-4),(-31,-27),(-13,-7),(6,-30),(23,-6),(45,-19),(50,14),(0,28),(-50,18)]
    n = len(plan)
    for z,k,w,q,mat in ((-14.,1.07,16.,1.,tufa),(16.,1.02,18.,1.02,shade)):
        b.add([(x*k,y*k,z) for x,y in plan]+[(x*q,y*q,w) for x,y in plan],
              [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n,2*n))],mat)
    b.block(8,8,20.,24,14,5.,'e4cb9e')
    b.block(-14,10,20.,8,9,8.,'dcc090')
    x,d,z = hill.crest(-9.28)
    bd.put(b,"Castel Sant'Elmo",x,d-.8,z-.12,.05,haze=.2,flood=.5,paint=True,scale=.0335)
    b = city_parts()
    pale = 'f1eadc'
    for x,y,w,l,h in ((0,0,62,16,15),(-20,9,24,18,20),(24,6,20,20,19)):
        b.block(x,y,h/2-9,w,l,h+18,pale)
        frieze(b,x,y,[(h,w+2,l+2),(h+4,max(2,w-l),1.)],'b67a60')
    for i in range(13):
        bd._pane(b,0,0,0.,8.1,(i-6)*4.6,4.,2.2,6.,'smoke')
    bd._square(b,-6,6,[(0,7),(30,7)],pale)
    bd._head(b,-6,6,30,7,9,'dome','8f9a7c')
    x,d,z = hill.slope(-8.42,.1)
    bd.put(b,'Certosa di San Martino',x,d-1.,z-.1,-.06,haze=.2,flood=.42,paint=True,scale=.032)


def penisola():
    """Monti Lattari in two planes down to Punta Campanella, then Capri beyond the strait."""
    rock = ('a59aa0','7f7787')
    cover = ('5d7263','78836a')
    ridge = [(6.,.35),(7.1,.86),(8.1,1.2),(9.1,1.31),(9.8,1.5),(10.5,1.56),(11.1,1.6),(11.55,1.95),(11.8,1.8),
             (12.1,2.02),(12.4,1.78),(12.75,1.72),(13.3,1.24),(13.9,1.02),(14.5,1.1),(15.1,.72),(15.6,.83),
             (16.2,.5),(16.7,.58),(17.1,.4),(17.55,.5),(17.95,.2),(18.15,.02)]
    far = bd.mountains('Monti Lattari',ridge,112.,skyline,haze=.5,sky=.16,rugged=.8,rock=rock,cover=cover,
                       treeline=.62,mist=.24,seed=44,detail=.8,lights=(40,13.,17.4))
    cut_to('Monti Lattari',far,5.2,18.3,.42)
    ridge = [(11.2,.2),(12.3,.62),(13.1,.9),(13.6,.74),(14.2,.42),(14.8,.52),(15.2,.36),(15.6,.4),(15.95,.21),
             (16.6,.17),(17.1,.2),(17.5,.12),(17.8,.02)]
    near = bd.mountains('Costiera sorrentina',ridge,105.,skyline,haze=.34,sky=.1,rugged=.62,rock=rock,cover=cover,
                        treeline=.86,mist=.16,seed=45,detail=.9,lights=(60,14.,17.4))
    cut_to('Costiera sorrentina',near,10.6,18.,.5)
    ridge = [(18.9,.02),(18.98,.5),(19.2,.62),(19.5,.5),(19.85,.27),(20.1,.25),(20.4,.44),(20.62,.86),(20.9,1.),
             (21.2,.84),(21.6,.5),(21.95,.27),(22.2,.02)]
    capri = bd.mountains('Capri',ridge,109.,skyline,haze=.52,sky=.18,rugged=.7,rock=rock,cover=cover,treeline=.4,
                         mist=.2,seed=46,lights=(16,19.9,20.5))
    cut_to('Capri',capri,18.8,22.4,.3)


# The waterfront curves past the mouth of the harbour, then over the
# lower edge of the portrait. The promenade and roadway share every bend.
lungomare = [(-5.318,-100.),(-.673,-77.),(3.78,-64.712),(4.922,-54.184),
             (4.323,-45.862),(1.537,-38.154),(-2.449,-30.437),(-5.812,-23.591),
             (-7.923,-17.323),(-8.417,-12.334),(-9.281,-9.725),(-11.248,-5.08),
             (-11.983,-.718),(-11.924,3.471),(-10.016,7.97),(-7.038,12.516),
             (-5.316,15.436),(-3.542,17.389),(-3.071,18.746),(-4.151,20.057),
             (-9.814,21.071),(-20.117,22.684),(-36.263,24.031),(-49.387,24.369)]


def shore(d):
    for (x0,d0),(x1,d1) in zip(lungomare,lungomare[1:]):
        if d<=d1:
            return x0+(x1-x0)*(d-d0)/(d1-d0)
    return lungomare[-1][0]


def hillside(x,d):
    h = max(0.,shore(d)-x-6.49)
    k = min(1.,max(.0,(d+37.)*.031))
    return .441+(.089+.137*k)*min(h,16.)+.328*k*(.29+.179*sin(.412*d-.344*x))*min(h,3.)


def quay():
    rng = Random(1931)
    base = Frame('Road bed')
    wall = Frame('Lungomare • blocks')
    coping(wall,lungomare,-.102,.124,.3435,.107,'Beach stone')
    walk = Frame('Marble tiles • Partenope')
    trees = []
    for i,(a,b) in enumerate(zip(lungomare,lungomare[1:])):
        x0,d0 = a
        x1,d1 = b
        widths = (0.,.189,1.051,1.188,2.463,2.631,4.817,6.491,9.,12.,16.,22.,31.,47.,66.)
        for j,(left,right) in enumerate(zip(widths,widths[1:])):
            points = [(x0-left,d0),(x1-left,d1),(x1-right,d1),(x0-right,d0)]
            road = 'Volcanic sand' if j==3 else ('Beach stone' if j in (0,2,4) else 'Quay top')
            base.face([(x,d,hillside(x,d)) for x,d in points],road)
        face,length = edge(wall,a,b)
        face.box(0.,.023,.113,length+.118,.183,.62,'Seawall')
        if i>19:
            continue
        count = max(2,round(length/.239))
        for j in range(count):
            u = length*((j+.5)/count-.5)
            face.box(u,-.073,.386,length/count-.013,.119,.096,'Capstone')
            if i in (8,9) and (i==9 and u<-length*.27 or i==8 and u>length*.38):
                continue
            root = face.child(u,-rng.uniform(.15,.397),.0,rng.uniform(-63.,63.))
            boulder(root,.267,.259,rng.uniform(.189,.391),rng,
                    rng.choice(('Wet rock','Pale rock','Grotto','Pale rock')),n=5)
        if i==0:
            continue
        line = walk.child((x0+x1)*.5-1.824,(d0+d1)*.5,.449,atan2(d1-d0,x1-x0)*180./pi)
        n = round(length/.721)
        for j in range(n):
            slab(line,length*((j+.5)/n-.5),0.,0.,.42,.041,'Limestone')
        n = round(length/.379)
        for j in range(n+1):
            u = (j/n-.5)*length
            if i in (8,9) and (i==9 and u<-length*.27 or i==8 and u>length*.38):
                continue
            face.box(u,.141,.558,.029,.034,.239,'Ironwork')
            if j<n:
                face.box(u+.503*length/n,.141,.638,length/n+.037,.025,.027,'Ironwork')
        n = max(1,round(length/2.577))
        for j in range(n):
            u = ((j+.5)/n-.5)*length
            if i in (8,9) and (i==9 and u<-length*.31 or i==8 and u>length*.37):
                continue
            p = face.child(u,.201,.451)
            lantern(p,.697,twin=i in (8,9,10),shine=i>=5 and j%2==0)
            for k in range(rng.randint(1,4)):
                visitor(p.child(rng.uniform(-.771,.79),rng.uniform(.114,.45),turn=rng.uniform(-77.,97.)),rng)
        if i in (2,4,6,7,10,11,12,13,14,15):
            for j in range(max(1,int(length/2.431))):
                d = d0+(d1-d0)*(j+.539)/max(1,int(length/2.431))
                trees.append((shore(d)-1.024,d,.448))
    return trees


def pier(f, path, width, z, rng, stone=True):
    for i,(p,q) in enumerate(zip(path,path[1:])):
        span,length = edge(f,p,q)
        span.box(0.,0.,z*.5-.066,length+.104,width,z+.128,'Seawall' if stone else 'Dark wood')
        span.box(0.,0.,z,length+.121,width+.06,.054,'Quay top' if stone else 'Beach stone')
        n = round(length/.317)
        for j in range(n):
            x = ((j+.5)/n-.5)*length
            if stone:
                a = span.child(x,-.518*width,0.,rng.uniform(-41.,41.))
                boulder(a,.291,.276,rng.uniform(.184,.378),rng,
                        rng.choice(('Ash rock','Beach stone','Grotto','Pale rock')),n=6)
            else:
                span.box(x,0.,z+.027,.019,width,.011,'Piperno')
            if j%3==0:
                span.tube((x,.321*width,z),(x,.321*width,z+.107),.038,'Ironwork',n=6)
        if stone and i%2==0:
            lantern(span.child(.0,.119,z+.033),.553,shine=i%4==0)


def beacon(p, red):
    metal = 'Rosso' if red else 'Verde'
    profile(p,[(.0,.391),(.218,.363),(.273,.276),(1.141,.201),(1.213,.334),
               (1.294,.327)],'Limestone',12)
    profile(p,[(.491,.272),(.717,.257)],metal,12)
    profile(p,[(1.275,.177),(1.646,.177)],'Harbour light',8)
    profile(p,[(1.602,.231),(1.681,.237),(1.811,.116),(1.836,.029)],metal,10)
    for i in range(8):
        p0 = spoke(p,.169,i*pi/4.,1.281)
        p0.box(0.,0.,.182,.031,.032,.376,'Ironwork')
        p0.box(0.,-.146,.094,.018,.022,.191,'Ironwork')
    profile(p,[(1.467,.344),(1.484,.344)],'Ironwork',12)
    p.light('Harbour mouth',(0.,0.,1.468),4.32,.26,'ff6a4a' if red else '5dffd4')


def striped(f, width, depth, cloth, drop=.12):
    count = 2*round(width/.262)+1
    for j in range(count):
        x,x1 = width*(j/count-.5),width*((j+1)/count-.5)
        tone = cloth if j%2==0 else 'Sail'
        f.face([(x,-depth,-drop),(x1,-depth,-drop),(x1,0.,0.),(x,0.,0.)],tone)
        panel(f,.5*(x+x1),-depth,-drop-.036,x1-x,.074,tone)
    for s in (-1,1):
        f.tube((s*width*.49,0.,-drop-.144),(s*width*.49,-depth,-drop),.011,'Ironwork',n=4)


def osteria(f, width, depth, h, tone, trim, rng):
    f.box(0.,depth*.5,h*.5,width,depth,h,tone)
    f.box(0.,depth*.5,h,width+.057,depth+.061,.073,'Limestone')
    hip(f.child(0.,depth*.5,h+.022),width+.081,depth+.121,.217,'Sun-baked clay',.186)
    for j in range(3):
        p = f.child((j-1)*width*.324)
        arched(p,.276,.264,'Limestone',pane(rng,True),.038,7)
        p.box(0.,-.039,.196,.026,.047,.376,'Dark wood')
        panel(p,0.,-.011,h-.268,.167,.278,pane(rng))
        p.box(0.,-.031,h-.401,.241,.073,.031,'Limestone')
        for s in (-1,1):
            panel(p,s*.116,-.015,h-.261,.067,.29,trim)
    striped(f.child(0.,-.024,.524),width*.96,.371,trim)
    f.light('Borgo trattoria',(0.,-.349,.247),1.537,.192,'ffbd6f')


def borgo():
    """Borgo Marinari and the arc of the breakwater behind its restaurants."""
    f = island.child(name='Borgo Marinari')
    rng = Random(1865)
    outline = [(-8.389,.538),(-6.712,.34),(-5.821,1.247),(-1.461,1.321),
               (-1.182,3.52),(-2.671,4.33),(-6.767,4.328),(-8.437,3.643)]
    fort(f,outline,-.069,.392,'Seawall',.128,'Pavement')
    molding(f,outline,.354,.058,.033,'Beach stone')
    for i,(x,d,h,w,mat,trim) in enumerate(((-7.591,1.817,1.458,1.069,'Salmon','Teal'),
                                           (-6.271,1.949,1.041,1.379,'Cream','Rosso'),
                                           (-4.951,2.121,1.386,1.164,'Citron','Napoli blue'),
                                           (-3.728,2.016,1.013,1.16,'Salmon','Rosso'),
                                           (-2.441,1.968,1.231,1.287,'Ivory','Verde'))):
        p = f.child(x,d,.397)
        osteria(p,w,1.161,h,mat,trim,rng)
        side = p.child(0.,1.169,turn=180.)
        for j in (-1,0,1):
            panel(side,j*w*.31,-.012,.273,.238,.336,pane(rng))
        if i==0:
            side = p.child(-w*.5,.563,turn=-90.)
            for j in (-1,0,1):
                for z in (.327,.913):
                    panel(side,j*.319,-.018,z,.167,.316,pane(rng))
            striped(side.child(z=.613),1.124,.366,'Rosso')
    for i in range(18):
        x,d = rng.uniform(-7.446,-1.696),rng.uniform(3.564,3.987)
        visitor(f.child(x,d,.399,turn=rng.uniform(-90.,170.)),rng)
    for i in range(5):
        lantern(f.child(-7.613+i*1.276,3.891,.395),.516,shine=i%2==0)
    breakwater = [(1.718,1.314),(3.149,2.537),(4.228,4.236),(4.512,5.812),
                  (4.027,7.554),(3.087,8.904),(1.729,9.714),(.373,10.014)]
    pier(f,breakwater,.481,.296,rng)
    beacon(f.child(.373,10.014,.329),True)
    pier(f,[(-7.419,3.896),(-7.511,6.873),(-6.184,7.759)],.337,.236,rng,False)
    for x,end in ((-5.169,7.68),(-2.896,8.113),(-.699,7.461),(1.688,6.292)):
        pier(f,[(x,3.259 if x< -1. else 1.458),(x,end)],.193,.156,rng,False)
    pier(f,[(-7.45,3.934),(2.801,3.934)],.239,.163,rng,False)


def hull(f, length, beam, paint, stripe, sheer=1., transom=False):
    """Plank, sheer stripe, rail and inboard edges follow a common set of stations."""
    sections = [(-.491,.686 if transom else .316,.966),(-.412,.868 if transom else .679,.871),
                (-.231,.979,.761),(-.043,1.,.711),(.164,.891,.739),(.348,.603,.927),
                (.459,.226,1.122),(.512,.013,1.353)]
    last = None
    for u,b,h in sections:
        r = beam*.5*b
        top = h*sheer*length*.143
        rails = [(u-.028*abs(u),.0,-.111*length),(u*.974,.691,-.039*length),
                 (u*.981,.867,.013*length),(u*.998,.966,.428*top),(u,1.,.615*top),
                 (u,1.034,.931*top),(u,1.061,top),(u,.926,top),(u,.867,top*.793)]
        points = [[(x*length,s*r*w,z) for x,w,z in rails] for s in (-1,1)]
        if last is not None:
            for k,side in enumerate(points):
                for j,tone in enumerate(('Hull red','Hull red',paint,stripe,paint,'Varnish','Varnish','Varnish')):
                    vertices = [last[k][j],side[j],side[j+1],last[k][j+1]]
                    f.face(vertices[::-1] if k else vertices,tone)
            f.face([last[0][-1],points[0][-1],points[1][-1],last[1][-1]],'Honey deck')
        if u in (-.491,.512):
            end = points[0]+list(reversed(points[1][1:]))
            f.face(end if u==-.491 else end[::-1],paint)
        last = points


def deck_lamp(f, length, s):
    p = (.117*length, .106*length*s, .193*length)
    f.lump(*p,.019,.018,.016,'Green signal' if s==1 else 'Red signal',n=5,bands=2)


def gozzo(f, length, paint, rng, detail=True):
    """Lateen fishing skiffs have a high bow, a long tiller and scrubbed benches."""
    l = length
    hull(f,l,.334*l,paint,'Sail',1.148)
    for j in (-1,0,1):
        f.box(j*.214*l,0.,.119*l,.078*l,.287*l,.021*l,'Varnish')
    f.box(-.463*l,0.,.098*l,.127*l,.113*l,.156*l,'Indigo')
    f.box(-.453*l,0.,.177*l,.137*l,.119*l,.048*l,'Tin')
    f.tube((.487*l,0.,.112*l),(.529*l,0.,.264*l),.019*l,paint,.013*l,n=5)
    if detail:
        for s in (-1,1):
            f.tube((-.341*l,s*.077*l,.148*l),(.187*l,s*.115*l,.133*l),.011,'Sail',n=4)
            f.box(-.307*l,s*.076*l,.144*l,.169*l,.046*l,.017*l,'Varnish')
        for j in range(4):
            f.lump((.037+.131*rng.random())*l,rng.uniform(-.065,.059)*l,.108*l,
                   .046*l,.057*l,.038*l,'Lemon' if j==0 else 'Net',rng,n=6,bands=2)


def spray_trail(f,l,seed):
    """A short V of foam. Long, thin sheets leave most of the water open."""
    rng = Random(seed)
    for s in (-1,1):
        for i in range(93):
            t = rng.random()
            x = (.387-t*1.719)*l
            y = s*l*(.131+.226*t+rng.gauss(.0,.024+.036*t))
            a = rng.uniform(.021,.073)*l
            v = rng.uniform(.009,.037)
            z = rng.uniform(.021,.037)
            f.face([(x-a,y+s*.027,z),(x,y-v,z+.006),(x+a,y-s*.016,z),(x,y+v,z+.008)],
                   rng.choice(('b7dada','dae8d9','87b2b5','6d9eaa') if t<.583 else ('8bb8bf','6796a3')))


def lampara(f,l):
    """Two work lights above the gunwale. One hand on the line, one on the
    net. A few cork floats are picked out in the reflected light."""
    oilskin = 'Lemon' if l>1.55 else 'Rosso'
    for s in (-1,1):
        a = (.269*l,s*.082*l,.136*l)
        c = (.296*l,s*.152*l,.346*l)
        f.tube(a,c,.018,'Tin',n=5)
        f.tube(c,(.426*l,s*.216*l,.316*l),.014,'Tin',n=5)
        f.tube((.426*l,s*.216*l,.287*l),(.426*l,s*.216*l,.329*l),.093,'Indigo',.046,n=9)
        f.tube((.426*l,s*.216*l,.278*l),(.426*l,s*.216*l,.301*l),.085,'Harbour light',.053,n=9)
    f.tube((.297*l,-.159*l,.346*l),(.297*l,.159*l,.346*l),.016,'Tin',n=5)
    f.light('Lampara',(.457*l,0,.22*l),13.18,.294,'ffdd91',(.593*l,0,.0))
    f.light('Coperta',(.046*l,-.134*l,.473*l),2.871,.19,'ffcf6e')
    p = f.child(-.141*l,0,.101*l,turn=-42.)
    for s in (-1,1):
        p.tube((s*.013,.052*s,.139),(-.063*s,.072*s,0),.037,'Indigo',.024,5)
        p.tube((.057,.049*s,.261),(.149,.079*s,.157+.039*s),.027,oilskin,.016,5)
        p.tube((.149,.079*s,.157+.039*s),(.209,.084*s,.141),.018,'bf6d33',n=4)
    p.tube((0,0,.127),(.067,0,.266),.072,oilskin,.077,7)
    p.lump(.089,0,.306,.048,.051,.062,'c77744',n=7,bands=3)
    p.lump(.087,0,.349,.061,.056,.041,'Indigo',n=7,bands=3)
    for j in range(7):
        u = -.173+j*.087
        p0=(u,-.131*l,.183*l-.046*cos(11*u))
        p1=(u-.039,-.261*l,.036)
        if j:
            f.tube(last,p0,.009,'Cord',n=4)
            f.tube(low,p1,.008,'Net',n=4)
            f.tube(last,p1,.005,'Net',n=3)
            f.tube(low,p0,.006,'Cord',n=3)
        last,low=p0,p1
    return low


def cianciolo(a,b):
    """The cork line sags between the two skiffs, clear of the passing launch."""
    f = Frame('Baia • rete e galleggianti')
    for i in range(31):
        t=i/30.
        x=a[0]+(b[0]-a[0])*t
        d=a[1]+(b[1]-a[1])*t-1.207*sin(t*pi)
        p=(x,d,.042+.013*cos(2.469*i))
        if i:
            f.tube(q,p,.008,'Varnish',n=3)
        if i%2==0:
            f.lump(*p,.066,.052,.049,'Sail' if i%4 else 'Rosso',n=6,bands=2)
        q=p


def pilot_house(f, length, color0, detail=True):
    l = length
    hull(f,l,.348*l,'White paint',color0,.963,True)
    f.box(-.131*l,0.,.142*l,.512*l,.282*l,.102*l,'White paint')
    f.box(-.073*l,0.,.24*l,.311*l,.239*l,.131*l,'White paint')
    f.box(-.088*l,0.,.315*l,.378*l,.297*l,.034*l,color0)
    f.box(-.088*l,0.,.337*l,.353*l,.284*l,.017*l,'Sail')
    for s in (-1,1):
        face = f.child(d=.122*l*s,turn=90.+s*90.)
        for i in range(3):
            panel(face,s*l*(.073+(i-1)*.094),-.003,.256*l,.076*l,.081*l,
                  panes[4] if detail and i==1 else 'Glass')
        face = f.child(x=l*(-.073+s*.157),turn=s*90.)
        for i in (-1,1):
            panel(face,i*.057*l,-.003,.256*l,.091*l,.079*l,'Glass')
        deck_lamp(f,l,s)
        if detail:
            line = []
            for x,d in ((.097,.161),(.239,.143),(.387,.091),(.466,.033)):
                z = .167+x*.114
                f.tube((x*l,d*l*s,(z-.091)*l),(x*l,d*l*s,z*l),.008,'Tin',n=4)
                line.append((x*l,d*l*s,z*l))
            f.line(line,.009,'Tin',n=4)
            for j in range(2):
                x = (-.289+j*.209)*l
                f.lump(x,.164*l*s,.097*l,.027*l,.024*l,.047*l,'White paint',n=5,bands=2)
    f.tube((-.094*l,0.,.337*l),(-.104*l,0.,.493*l),.014*l,'Tin',n=5)
    f.lump(-.103*l,0.,.495*l,.012*l,.012*l,.011*l,'Harbour light',n=6,bands=2)
    if detail:
        f.box(-.222*l,0.,.357*l,.052*l,.184*l,.038*l,'White paint')
        f.tube((.016*l,0.,.339*l),(-.013*l,0.,.612*l),.006,'Ironwork',n=4)
        f.light('Fishing launch',(.227*l,0.,.267*l),1.511,.163,'ffce8c')


def sail(f, foot, head, clew, side, length, stripe):
    """Convex sheets kept under tension along the luff and at the clew."""
    def p(u,t):
        v = [u*b+(1.-u)*a for a,b in zip(foot,clew)]
        x,d,z = [(1.-t)*a+t*b for a,b in zip(v,head)]
        bend = sin(pi*u)*sin(pi*(.293+.707*t))
        return (x,d+side*length*.084*bend,z-length*.027*bend*(1.-t))
    for i in range(8):
        for j in range(12):
            a,b = i/8.,(i+1)/8.
            h,k = j/12.,(j+1)/12.
            cloth = stripe if j==1 else ('Sail' if i%4 else 'Canvas')
            vs = [p(a,h),p(b,h),p(b,k)]
            if j<11:
                vs.append(p(a,k))
            f.face(vs,cloth)
    for a,b in ((foot,head),(foot,clew),(head,clew)):
        f.tube(a,b,.0037*length,'Cord',n=4)


def yacht(f, length, stripe, spread=False, detail=True):
    l = length
    hull(f,l,.282*l,'Sail',stripe,.837,True)
    f.box(-.046*l,0.,.129*l,.396*l,.188*l,.092*l,'White paint')
    for s in (-1,1):
        for j in (-1,0,1):
            panel(f,(-.046+j*.117)*l,.097*s*l,.142*l,.081*l,.041*l,
                  panes[5] if j==0 and detail else 'Glass')
    f.box(-.054*l,0.,.182*l,.391*l,.184*l,.023*l,'Canvas')
    head = (.014*l,.0,1.217*l)
    f.tube((.031*l,0.,.143*l),head,.011*l,'Tin',.004*l,n=6)
    f.tube((.027*l,0.,.231*l),(-.437*l,0.,.249*l),.012*l,'Varnish',n=5)
    for s in (-1,1):
        f.tube(head,(s*.437*l,0.,.143*l),.0033*l,'Cord',n=4)
        if detail:
            f.tube((.023*l,0.,.866*l),(.0,s*.141*l,.121*l),.0027*l,'Cord',n=4)
            for x in (-.183,-.264):
                f.lump(x*l,.144*l*s,.093*l,.023*l,.024*l,.049*l,'White paint',n=5,bands=2)
    if spread:
        sail(f,(.017*l,0.,.251*l),(.009*l,0.,1.147*l),(-.436*l,.038*l,.267*l),1.,l,stripe)
        sail(f,(.431*l,0.,.172*l),(.039*l,0.,1.159*l),(.074*l,-.064*l,.279*l),-1.,l,'Canvas')
    else:
        f.tube((.016*l,0.,.241*l),(-.386*l,0.,.259*l),.026*l,stripe,.012*l,n=5)
        for j in range(3):
            f.box((-.093-j*.101)*l,0.,.249*l,.016*l,.043*l,.047*l,'Sail')
    f.lump(*head,.013,.013,.011,'Harbour light',n=6,bands=2)
    if detail:
        f.tube((-.397*l,0.,.133*l),(-.413*l,0.,.283*l),.009,'Tin',n=4)
        for i,tone in enumerate(('Verde','White paint','Rosso')):
            panel(f,(-.445-i*.054)*l,0.,.231*l,.057*l,.083*l,tone)
        f.light('Running lights',(-.197*l,-.027,.241*l),1.227,.144,'ffde9a')
        f.light('Sail reflection',(-.017*l,-.131*l,.271*l),.814*l,.213,
                'fff0cb',(-.087*l,.0,.518*l))


def ferry(f, length):
    """A small two-deck passenger ferry on the route across the bay."""
    l = length
    hull(f,l,.248*l,'White paint','Napoli blue',.712,True)
    f.box(-.069*l,0.,.118*l,.766*l,.212*l,.108*l,'White paint')
    f.box(-.061*l,0.,.176*l,.818*l,.247*l,.022*l,'Napoli blue')
    f.box(-.074*l,0.,.214*l,.696*l,.187*l,.077*l,'White paint')
    f.box(-.068*l,0.,.256*l,.773*l,.212*l,.021*l,'White paint')
    f.box(.187*l,0.,.282*l,.163*l,.167*l,.069*l,'White paint')
    f.box(.186*l,0.,.319*l,.198*l,.19*l,.013*l,'Napoli blue')
    for s in (-1,1):
        face = f.child(turn=90.+90.*s)
        for k in range(13):
            u = (.063+.053*(k-6))*l*s
            for z,d in ((.131,.109),(.218,.096)):
                panel(face,u,-d*l,z*l,.038*l,.043*l,
                      'Ferry windows' if (k*3+int(z*500))%7!=1 else 'Glass')
        for k in range(3):
            panel(face,-(.187+.046*(k-1))*l*s,-.086*l,.298*l,.036*l,.027*l,'Glass')
        front = f.child(x=.271*l,turn=90.)
        panel(front,.037*s*l,-.004,.293*l,.062*l,.036*l,'Glass')
        for k in (-1,0,1):
            f.tube(((-.267+k*.091)*l,s*.087*l,.271*l),
                   ((-.267+k*.091)*l,s*.087*l,.299*l),.036*l,'Lemon',n=7)
        for k in range(11):
            f.box((-.341+.063*k)*l,s*.103*l,.285*l,.016,.016,.06*l,'Tin')
        f.box(-.017*l,.103*s*l,.314*l,.701*l,.019,.021,'Tin')
    f.tube((-.074*l,0.,.261*l),(-.089*l,0.,.367*l),.049*l,'Napoli blue',n=8)
    f.tube((-.089*l,0.,.362*l),(-.089*l,0.,.387*l),.049*l,'Indigo',n=8)
    f.tube((.191*l,0.,.322*l),(.181*l,0.,.459*l),.02,'White paint',n=6)
    f.lump(.181*l,0.,.459*l,.027,.027,.026,'Harbour light')
    f.light('Ferry bridge',(.317*l,-.11*l,.279*l),3.47,.341,'ffe8c8')


def fleet():
    rng = Random(1967)
    f = island.child(name='Borgo Marinari • berths')
    tones = ('Teal','Indigo','Rosso','Napoli blue','Indigo','Teal')
    for j,(u,count) in enumerate(((-6.364,5),(-4.067,6),(-1.81,6),(.52,4))):
        for k in range(count):
            x = u+rng.uniform(-.089,.093)
            d = 4.457+.538*k
            p = f.child(x,d,turn=rng.uniform(-6.,5.)+(180. if j%2 else 0.))
            length = rng.uniform(.873,1.338)
            tone = rng.choice(tones)
            if k%3==0:
                yacht(p,length,tone,detail=False)
            elif k%3==1:
                pilot_house(p,length*.871,tone,False)
            else:
                gozzo(p,length*.812,tone,rng,False)
            landing = (-7.463,-2.896,-2.896,1.688)[j]
            tied = (-.429*length,.0,.106*length)
            if k%3==1:
                tied = (-.377*length,.0,.111*length)
            if k%3==2:
                tied = (-.347*length,.0,.112*length)
            p.tube(tied,(-abs(landing-x),.0,.174),.008,'Cord',n=4)
    anchors = []
    for x,d,l,yaw,kind,tone in (
            (-6.037,-6.688,.868,16.,0,'Teal'),(-7.118,-6.113,.914,35.,0,'Rosso'),
            (-3.188,-9.16,1.197,17.,0,'Teal'),(-2.449,-10.152,.861,-6.,0,'Lemon'),
            (.367,-8.033,1.291,25.,0,'Rosso'),(1.474,-11.345,2.037,-21.,1,'Napoli blue'),
            (7.233,-9.137,2.287,-18.,2,'Rosso'),(3.473,-3.725,.993,37.,0,'Teal'),
            (10.341,11.373,1.476,14.,2,'Napoli blue'),(13.35,6.467,1.393,-29.,1,'Teal'),
            (18.353,12.477,4.772,-12.,3,'Napoli blue'),(25.711,14.34,1.377,-13.,2,'Rosso'),
            (26.138,4.137,1.638,19.,2,'Teal'),(18.187,-3.21,2.781,206.,2,'Teal'),
            (14.087,-9.678,.961,29.,0,'Rosso'),(22.361,-12.187,1.349,-32.,1,'Indigo'),
            (12.986,-18.997,1.591,48.,1,'Teal'),(6.286,-21.717,2.363,174.,1,'Rosso'),
            (4.128,-18.455,1.421,-164.,0,'Lemon'),(3.313,-20.27,.994,24.,0,'Napoli blue'),
            (-.581,-16.876,1.777,16.,0,'Teal'),(-4.317,-19.178,1.573,59.,0,'Indigo'),
            (17.161,-24.93,3.263,157.,2,'Napoli blue'),(22.546,-32.771,1.677,12.,1,'Rosso'),
            (9.693,-29.831,2.779,29.,2,'Indigo'),(5.337,-36.137,1.493,-33.,0,'Teal'),
            (13.142,-38.71,1.915,17.,0,'Lemon'),(17.48,-41.813,2.419,173.,1,'Napoli blue'),
            (8.176,-45.477,1.047,-19.,0,'Rosso'),(11.261,-51.469,1.912,-31.,1,'Teal'),
            (7.321,-56.781,1.16,43.,0,'Indigo'),(9.112,-61.239,2.107,7.,1,'Rosso')):
        p = Frame('Baia • boats',x,d,0.,yaw)
        if kind==0:
            gozzo(p,l,tone,rng)
            if x in (-.581,4.128):
                u,v,_ = lampara(p,l)
                a = radians(yaw)
                anchors.append((x+u*cos(a)-v*sin(a),d+u*sin(a)+v*cos(a)))
        elif kind==1:
            pilot_house(p,l,tone)
            if x in (1.474,6.286):
                spray_trail(p,l,round(731*l))
        elif kind==2:
            yacht(p,l,tone,True)
            if x in (7.233,9.693):
                spray_trail(p,l,round(173*l))
        else:
            ferry(p,l)
    cianciolo(*sorted(anchors))
    # A small flock banks over the line. Leave the sail outlines clear.
    for x,d,z,a,b in ((-.04,-14.51,.787,16.,.113),(1.184,-15.39,1.441,-32.,-.054),
                       (2.363,-16.741,.796,23.,.039)):
        bird = Frame('Baia • gabbiani',x,d,z,a)
        bird.lump(0,0,0,.053,.122,.039,'Sail',n=7,bands=2)
        bird.tube((0,-.073,.009),(0,-.168,.036),.029,'Sail',.017,5)
        bird.tube((0,-.149,.03),(0,-.224,.029),.014,'Majolica gold',.004,4)
        for s in (-1,1):
            pts = [(0,-.059,0),(.183*s,-.043,.111+s*b),(.351*s,.088,.063+s*b),
                   (.206*s,.092,.081+s*b),(0,.041,0)]
            bird.face(pts if s>0 else pts[::-1],'Sail')
            bird.face([pts[2],pts[3],(.431*s,.186,.009+s*b)],'Indigo')
            bird.face([(0,.046,.0),(.08*s,.239,.041),(0,.17,.017)],'Sail')
    for i in range(32):
        x,d = rng.uniform(-1.313,23.771),rng.uniform(-34.719,-5.676)
        p = Frame('Baia • buoys',x,d)
        p.lump(0.,0.,.042,.051,.051,.073,'Rosso' if i%2 else 'Sail',n=6,bands=2)


def balustrade(f, width, flowers, rng):
    f.box(0.,-.076,.0,width,.217,.044,'Limestone')
    f.box(0.,-.17,.142,width,.019,.022,'Ironwork')
    n = max(3,round(width/.089))
    for i in range(n+1):
        f.box(width*(i/n-.5),-.17,.071,.014,.018,.144,'Ironwork')
    if flowers:
        f.box(0.,-.145,.146,.707*width,.119,.071,'Cotto')
        for i in range(7):
            x = width*rng.uniform(-.286,.264)
            f.lump(x,-.167,.187,.047,.039,.047,rng.choice(('Verde','Rose','Verde','Rosso')),
                   rng,n=5,bands=2)


def clothesline(f, width, height, rng):
    for s in (-1,1):
        f.tube((width*.5*s,0.,0.),(width*.5*s,0.,height),.013,'Ironwork',n=5)
    f.line([(-width*.5,0.,height),(0.,0.,height-.061),(width*.5,0.,height)],.007,'Cord',n=4)
    n = max(3,int(width/.266))
    for i in range(n):
        x = width*((i+.5)/n-.5)
        z = height-.061+.121*abs(x)/width
        w,h = width*.419/n,rng.uniform(.159,.367)
        cloth = rng.choice(('Sail','Blue linen','Rosso','White paint','Rose','Sail'))
        f.face([(x-w,0.,z),(x-w,-.073,z-h),(x,-.069,z-h-.026),
                (x+w,-.04,z-h+.014),(x+w,0.,z)],cloth)


def logge(f, w, height, floors, rng, shutters, detail, shop=False, lane=False):
    step = height/floors
    count = max(3,round(w/.547))
    pitch0 = w/count
    balcony = (floors-2 if round(w*103)%2 else 2) if lane else -1
    if shop:
        gates = max(2,round(w/.691))
        for i in range(gates):
            u = ((i+.5)/gates-.5)*w
            bay = f.child(u)
            gap = min(.391,w*.713/gates)
            arched(bay,gap,.587*step,'Limestone',pane(rng,True),.05,n=7)
            bay.box(0.,-.039,.371*step,.026,.037,.716*step,'Dark wood')
        if detail==2 and rng.random()<.81:
            striped(f.child(0.,-.033,step+.036),w*.903,.312,rng.choice(('Rosso','Teal','Lemon')))
            f.light('Pizzeria',(0.,-.381,.286),2.4,.297,'ffca87')
    for j in range(1 if shop else 0,floors):
        z = (j+.482)*step
        for i in range(count):
            u = ((i+.5)/count-.5)*w
            opening = min(.189,pitch0*.389)
            h = step*(.671 if j in (1,2) else .583)
            if detail:
                panel(f,u,-.009,z,opening+.069,h+.084,'Limestone')
            panel(f,u,-.016,z,opening,h,pane(rng))
            if not detail and j in (floors-1,2):
                panel(f,u,-.023,z-h*.517,opening+.047,.033,'Limestone')
                if j==2 and i%2:
                    panel(f,u,-.028,z-h*.394,pitch0*.64,.039,'Shutters')
            if lane and j>=floors-3:
                for side in (-1,1):
                    panel(f,u+side*(opening*.734+.013),-.024,z,.371*opening,h,shutters)
                if j==balcony and 0<i<count-1:
                    slab(f,u,-.063,z-.54*h,pitch0*.911,.141,'Ivory')
                    panel(f,u,-.131,z-.107*h,pitch0*.872,.031,'Ironwork')
                    for side in (-1,1):
                        panel(f,u+side*.379*pitch0,-.131,z-.32*h,.024,.469*h,'Ironwork')
            if detail:
                for side in (-1,1):
                    panel(f,u+side*(opening*.756+.016),-.027,z,.378*opening,h,shutters)
            if detail>1:
                f.box(u,-.031,z,.018,.034,h,'Beach stone')
                f.box(u,-.044,z+h*.521,opening+.101,.082,.044,'Limestone')
                if j==1 or (j==3 and i%2==0) or (i==count//2 and j==floors-1):
                    balustrade(f.child(u,0.,z-h*.5),pitch0*.817,j==1 and i%2==0,rng)
            elif detail and j==2:
                panel(f,u,-.036,z-.12,pitch0*.789,.04,'Ironwork')
    if detail and height>1.3:
        for side in (-1,1):
            f.box(side*(w*.5-.044),-.016,height*.5,.078,.064,height,'Limestone')
        f.box(0.,-.016,step,w+.083,.081,.058,'Limestone')
    if detail==2 and floors>4 and rng.random()<.316:
        clothesline(f.child(0.,-.173,step*2.284),w*.686,.444,rng)


def terrace(f, w, depth, rng, detail, lane=False):
    box0 = [(-w*.5,-depth*.5),(w*.5,-depth*.5),(w*.5,depth*.5),(-w*.5,depth*.5)]
    mat = rng.choice(('Roof sand','Roof pink','Cotto','Quay top'))
    slab(f,0.,0.,.014,w,depth,mat)
    coping(f,box0,-.0305,.0585,.0025,.147,'Ivory',closed=True)
    house0 = f.child(w*rng.uniform(-.158,.183),depth*.146)
    house0.box(0.,0.,.146,w*.327,depth*.357,.261,'Cream')
    house0.box(0.,0.,.294,w*.347,depth*.381,.056,'Limestone')
    panel(house0,.061,-.182*depth,.149,.237,.168,'Shutters')
    pot = house0.child(-.067*w,.116*depth,.318)
    pot.tube((0.,0.,.0),(.0,.0,.147),.052,'Cotto',.043,n=6)
    pot.tube((0.,0.,.136),(.0,.0,.168),.066,'Piperno',n=6)
    if not detail:
        if lane:
            # Small roof gardens and drying laundry above the back streets.
            garden = Random(round(7733*w+129*depth))
            style = garden.random()
            if style<.376:
                clothesline(f.child(.011,-.321*depth),w*.671,.473,garden)
            elif style<.681:
                awning = house0.child(.0,-.191*depth,.321)
                striped(awning,w*.367,.438,garden.choice(('Indigo','Teal','Rosso','Lemon')),.067)
            elif style<.866:
                shade = f.child(.146*w,-.222*depth)
                shade.tube((0.,0.,.012),(0.,0.,.462),.021,'Dark wood',n=5)
                for i in range(8):
                    shade.face([(.0,.0,.496),radial(.336,i*pi/4,.379),
                                radial(.336,(i+1)*pi/4,.379)],'Sail' if i%2 else 'Napoli blue')
            for s in (-1,1):
                planter(f.child(s*.381*w,-.267*depth,.021),garden.uniform(.119,.196),garden)
        return
    panel(house0,-.087*w,-.182*depth,.138,.161,.19,'Dark wood')
    for x in (-.337*w,.337*w):
        f.box(x,-depth*.297,.097,.298,.274,.154,'Cotto')
        f.lump(x,-depth*.30,.271,.194,.167,.186,'Cliff scrub',rng,n=6)
    roof_garden = Random(round(w*7171))
    if detail==2 or roof_garden.random()<.636:
        planter(f.child(.371*w,depth*.352,.018),.289,roof_garden)
        for i in range(3):
            x = -.311*w+.216*i
            planter(f.child(x,-depth*.441,.049),.168,roof_garden)
    if rng.random()<.429:
        pergola = f.child(-.163*w,-.243*depth)
        for x in (-.168*w,.168*w):
            for d in (-.113*depth,.113*depth):
                pergola.box(x,d,.287,.036,.039,.547,'Dark wood')
        for i in range(8):
            x = (i-3.5)*.051*w
            pergola.box(x,0.,.553,.043*w,.279*depth,.047,
                        'Dark wood' if i%2 else 'Sail')
    elif rng.random()<.56:
        clothesline(f.child(0.,-.351*depth),w*.651,.619,rng)


def pantiles(f, w, depth, ridge):
    """Overlapping barrel caps, clipped to each of the four sloping planes."""
    a,b,corner = .5*w+.061, .5*depth+.0545, depth*.347
    def run(span, cut, start, end, sides):
        n = max(4,round(2.*span/.119))
        for i in range(n):
            along = span*((2.*i+1.)/n-1.)
            t = min(.99,(span-abs(along))/cut)
            width = .029
            line = []
            for j,dz in ((-1,0.),(0,.021),(1,.0)):
                q = along+j*width
                h = min(t,(span-abs(q))/cut)
                v = start+h*(end-start)
                if sides:
                    line.extend(((start,q,dz),(v,q,h*ridge+dz)))
                else:
                    line.extend(((q,start,dz),(q,v,h*ridge+dz)))
            faces = ((0,2,3,1),(2,4,5,3))
            if (start>0)!=sides:
                faces = tuple(t0[::-1] for t0 in faces)
            f.shape(line,faces,'Sun-baked clay' if i%3==1 else 'Terracotta')
    for s in (-1,1):
        run(a,corner,b*s,0.,False)
        run(b,b,a*s,(a-corner)*s,True)


def palazzo(f, w, depth, height, floors, rng, detail, shop=False, lane=False):
    tone = rng.choice(('Cream','Citron','Salmon','Ivory','Peach','Straw','Cream',
                       'Madder','Sea green','Straw','Peach','Butter','Salmon'))
    shutters = rng.choice(('Shutters','Indigo','Dark wood','Shutters','Teal','Indigo'))
    f.box(0.,0.,height*.5-.584,w,depth,height+1.168,tone)
    f.box(0.,0.,height-.036,w+.086,depth+.071,.092,'Limestone')
    if detail:
        f.box(0.,0.,height-.157,w+.071,depth+.071,.058,'Beach stone')
    for i in range(4):
        if not detail and i not in (0,1):
            continue
        face = spoke(f,.5*(w if i%2 else depth),i*pi/2.)
        q = (detail if i==0 else max(0,detail-1)) if i!=3 else detail
        logge(face,depth if i%2 else w,height,floors,rng,shutters,q,shop and i==0,
              lane=lane and not detail and i==0)
    roof = f.child(z=height)
    if rng.random()<(.518 if detail else .413):
        terrace(roof,w,depth,rng,detail,lane)
        return
    mat = rng.choice(('Cotto','Sun-baked clay','Terracotta','Dusty tile'))
    ridge = min(w*.271,depth*.261,rng.uniform(.363,.811))
    hip(roof,w+.122,depth+.109,ridge,mat,depth*.347)
    roof.box(0.,0.,ridge,max(.131,w-.673*depth),.061,.067,'Sun-baked clay')
    for s in (-1,1):
        for t in (-1,1):
            x = s*(w*.5+.061)
            roof.tube((x,(.5*depth+.0545)*t,.0),(x-s*depth*.347,0.,ridge),.033,
                      'Cotto',n=5)
        x = s*w*.273
        roof.box(x,depth*.124,ridge*.548,.141,.182,ridge+.203,'Ivory')
        roof.box(x,depth*.124,ridge*1.052+.122,.198,.219,.068,'Cotto')
        if detail:
            roof.box(x,depth*.124,ridge*1.052+.182,.119,.112,.11,'Piperno')
    if detail:
        pantiles(roof,w,depth,ridge)
    elif lane and round(w*963)%3==1:
        pantiles(roof,w,depth,ridge)


def cupola(f, radius):
    """Majolica lozenges between white ribs on the little lantern dome."""
    r = radius
    profile(f,[(0.,r*1.014),(.104,r*1.101),(.179,r*1.071),(.201,r)],'Limestone',24)
    dome = f.child(z=.199)
    for i in range(12):
        a = i*pi/6
        line = []
        for j in range(8):
            t = j*pi/15.5
            line.append(radial(r*cos(t)+.027,a,r*sin(t)*1.274))
        dome.line(line,.028,'Limestone',n=6)
    def p(i,j):
        t = j*pi/20.
        return radial(r*cos(t),i*pi/36,r*sin(t)*1.282)
    for i in range(72):
        for j in range(9):
            mat = ('Maiolica','Majolica gold','Lagoon')[(j+i%6)%3]
            dome.face([p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)],mat)
    top = dome.child(z=r*1.256)
    profile(top,[(0.,.201),(.059,.226),(.104,.194),(.398,.176),(.431,.201)],'Limestone',12)
    for i in range(6):
        face = spoke(top,.191,i*pi/3,.109)
        arched(face,.078,.211,'Capstone','Harbour light',.021,n=4)
    profile(top,[(.419,.209),(.518,.143),(.571,.071),(.592,.031)],'Majolica gold',12)
    top.box(0.,0.,.692,.029,.031,.284,'Brass')
    top.box(0.,0.,.738,.181,.031,.027,'Brass')


def santa_lucia():
    f = Frame('Santa Lucia • church',-8.611,15.668,.441,-24.338)
    f.box(0.,0.,.982,2.487,3.285,2.231,'Citron')
    f.box(0.,0.,2.077,2.607,3.39,.159,'Limestone')
    hip(f.child(z=2.154,turn=90.),3.539,2.671,.449,'Cotto',.612)
    for s in (-1,1):
        side = f.child(1.257*s,0.,0.,s*90.)
        for j in range(4):
            bay = side.child((j-1.5)*.772)
            arched(bay.child(z=.912),.311,.548,'Limestone',panes[3],.057,7)
            bay.box(0.,-.019,1.148,.031,.039,.742,'Dark wood')
            bay.box(.368,-.017,1.064,.108,.106,2.042,'Capstone')
        side.box(0.,-.043,.739,3.37,.12,.113,'Limestone')
    drum = f.child(0.,.244,2.364)
    profile(drum,[(0.,1.026),(.119,.942),(.772,.941),(.831,.977)],'Butter',12,pi/12)
    for i in range(12):
        p = spoke(drum,.916,i*pi/6.,.151)
        arched(p,.201,.372,'Limestone','Old glass',.053,7)
        p.box(.21,-.039,.267,.072,.113,.561,'Limestone')
    cupola(drum.child(z=.797),.946)
    gate = f.child(0.,-1.667)
    for p in (-1,0,1):
        arch0 = gate.child(p*.741)
        arched(arch0,.414,.651,'Limestone','Dark wood',.084,9)
        arched(arch0.child(z=1.216),.347,.366,'Limestone',panes[4],.067,7)
    for i in range(4):
        x = (i-1.5)*.751
        gate.tube((x,-.079,.017),(x,-.079,2.046),.094,'Ivory',n=8)
        for z in (.086,1.117,1.962):
            gate.box(x,-.087,z,.278,.231,.142,'Limestone')
    gate.prism([(-1.423,2.041),(1.423,2.041),(.0,2.764)],-.173,.431,'Limestone')
    gate.prism([(-1.136,2.119),(1.136,2.119),(.0,2.651)],-.187,.123,'Citron')
    gate.tube((0.,-.197,2.333),(0.,-.256,2.333),.159,'Brass',n=11)
    for s in (-1,1):
        gate.light('Arcade lamps',(s*.831,-.493,.364),8.818,.317,'ffca72',(s*.723,0.,2.193))
    drum.light('Majolica wash',(.971,-1.758,.432),12.236,.81,'ffdda7',(0.,0.,1.411))
    tower = f.child(-1.376,-.627)
    tower.box(0.,0.,1.523,.694,.751,3.328,'Ivory')
    for z in (1.319,2.417,3.151):
        tower.box(0.,0.,z,.819,.841,.101,'Limestone')
    for j in range(4):
        p = spoke(tower,.389,j*pi/2,2.544)
        arched(p,.271,.338,'Citron','Arch shade',.046,7)
    profile(tower,[(3.181,.573),(3.443,.376),(3.511,.33),(3.727,.146),(3.858,.024)],
            'Maiolica',8,pi/8)
    tower.lump(0.,0.,3.882,.054,.054,.063,'Brass')


def pine(f, h, r, rng, detail):
    """Pinus pinea. A tall twisting trunk forks under a broad umbrella."""
    crown = f.child(name='Crown clusters • umbrella pines')
    lean = rng.uniform(-.126,.116)
    branch = (lean,.036,.572*h)
    f.tube((0.,0.,-.371),branch,h*.032,'Stone pine',h*.019,n=6)
    center = (lean*1.273,.049,h-.241*r)
    crown.tube(branch,center,h*.021,'Stone pine',.009*h,n=5)
    offset = rng.uniform(-1.331,2.841)
    shade = rng.choice((0,0,1,1,2))
    n = 6 if detail else 4
    for i in range(n+1):
        a = offset+i*2.*pi/n
        spread = r*rng.uniform(.497,.739) if i<n else .0
        x,d = center[0]+spread*cos(a),center[1]+spread*sin(a)
        z = center[2]-spread*rng.uniform(.093,.496)
        radius = r*rng.uniform(.391,.657)
        if i<n:
            joint = (x*.573+lean*.427,d*.573,.741*h)
            crown.tube(branch,joint,.013*h,'Stone pine',.009*h,n=5)
            crown.tube(joint,(x,d,z),.012*h,'Stone pine',.004*h,n=4)
        color0 = shade+rng.choice((0,1,1,2))
        crown.lump(x,d,z,radius,.891*radius,.541*radius,'Pine leaf %d'%color0,rng,n=7)
        if detail or i==n:
            crown.lump(x+radius*.197,d,z+.294*radius,radius*.781,.679*radius,
                       .461*radius,'Pine leaf %d'%(color0+1),rng,n=6)
        if detail:
            for j in range(5):
                q = j*2.39+a
                p = (x+.719*radius*cos(q),d+.731*radius*sin(q),z+.194*radius)
                for k in (-1,1):
                    leaf(crown,p,.137,.057,q+.687*k,rng.uniform(-.136,.084),
                         'Pine leaf %d'%(color0+(k==1)))


def cypress(f, h, rng):
    crown = f.child(name='Crown clusters • cypresses')
    f.tube((0.,0.,-.397),(.0,.0,h*.483),h*.024,'Stone pine',h*.016,n=5)
    r = rng.uniform(.161,.283)
    for i in range(5):
        z = h*(.299+i*.139)
        size = r*(1.-.137*i)
        tone = rng.randint(0,2)+int(i*.631)
        crown.lump(.031*sin(i*1.92),0.,z,size,size*.966,.191*h,
                   'Cypress leaf %d'%tone,rng,n=6)


def palm(f, h, rng):
    tilt = rng.uniform(-.121,.106)
    f.tube((0.,0.,-.029),(tilt,.034,h),.051,'Palm bark',.038,7)
    for j in range(9):
        z = h*(j+1)*.103
        f.tube((tilt*z/h,.034*z/h,z),(tilt*z/h,.034*z/h,z+.041),
               .061-.0019*j,'Palm bark',.047-.0018*j,n=6)
    crown = f.child(tilt,.034,h,name='Crown clusters • palms')
    crown.lump(0.,0.,.0,.114,.103,.169,'Palm bark',rng)
    for i in range(15):
        a = i*2.39996
        length = h*rng.uniform(.293,.483)
        side = 1 if i%2 else -1
        mat = 'Palm leaf %d'%(i//5+rng.randint(0,3))
        reach = length*(1.-.398*i/14.)
        def point(t):
            r = reach*t
            theta = a+t*.116*side
            z = length*((.932+i*.033)*t-(1.457-i*.071)*t*t)
            return r*cos(theta),r*sin(theta),z
        prev = point(0.)
        for j in range(1,10):
            p = point(j/9.)
            if j%3==0:
                crown.tube(prev,p,.014,mat,.009,4)
                prev = p
            for s in (-1,1):
                span = length*(.283-.017*j)*rng.uniform(.874,1.168)
                leaf(crown,p,span,.043,a+s*(1.311-j*.071),-.052-.059*cos(j*.227),mat)


def planter(f, r, rng):
    f.tube((0.,0.,0.),(0.,0.,r*.775),r*.543,'Cotto',r*.757,n=8)
    f.tube((0.,0.,r*.759),(0.,0.,r*.891),r*.811,'Sun-baked clay',n=8)
    f.lump(0.,0.,r*.997,.874*r,.937*r,.649*r,'Cliff scrub',rng,n=5)
    for j in range(9):
        a = j*2.392
        x,d,z = radial(.681*r,a,r*rng.uniform(.911,1.536))
        f.lump(x,d,z,r*.419,r*.368,r*.393,
               'Bougainvillea' if j%3 else 'Pink bracts',rng,n=5,bands=2)


def streets():
    """Pack plots against the bending promenade, keeping cross streets open."""
    rng = Random(1647)
    plots = []
    def plot(x,d,w,depth,yaw):
        a = radians(yaw)
        c,s = cos(a),sin(a)
        return x,d,w*.5,depth*.5,c,s

    def clear(candidate):
        x,d,w,h,c,s = candidate
        for sign in (-1,1):
            for side in (-1,1):
                a,b = x+sign*w*c-side*h*s,d+sign*w*s+side*h*c
                if b>20.127 or a>shore(b)-2.519:
                    return False
        for u,v,r,t,p,q in plots:
            dx,dy = x-u,d-v
            if abs(dx)>7. or abs(dy)>7.:
                continue
            k = abs(c*p+s*q)
            l = abs(c*q-s*p)
            if (abs(dx*c+dy*s)<w+r*k+t*l+.096 and abs(-dx*s+dy*c)<h+r*l+t*k+.096
                    and abs(dx*p+dy*q)<r+w*k+h*l+.096 and abs(-dx*q+dy*p)<t+w*l+h*k+.096):
                return False
        return True

    plots.append(plot(-8.764,15.676,3.727,3.896,-24.338))
    d = -76.271
    for i in range(48):
        if d>18.947:
            break
        w = rng.uniform(2.653,3.748)
        depth = rng.uniform(2.191,2.977)
        yaw = atan2(2.,shore(d+1.)-shore(d-1.))
        s = max(.694,sin(yaw))
        x = shore(d)-2.867-.5*depth/s
        for k in range(6):
            candidate = plot(x,d,w,depth,yaw*180./pi)
            if clear(candidate):
                plots.append(candidate)
                z = hillside(x,d)
                name = 'Via Partenope • hotels'
                f = Frame(name,x,d,z,yaw*180./pi)
                height = rng.uniform(2.176,3.179)
                detail = 2 if -33.<d<17. else 1
                palazzo(f,w,depth,height,round(height/.469),rng,detail,shop=detail==2)
                break
            x -= .137
            w *= .949
        d += (w+rng.uniform(.143,.317))*s
    for j in range(29):
        d = 18.594-3.433*j
        x = shore(d)-3.028
        minimum = -34.372 if d>-57. else -16.882
        while x>minimum:
            w = rng.uniform(2.074,3.491)
            depth = rng.uniform(1.947,2.696)
            yaw = rng.uniform(-12.141,8.113)
            y = d+rng.uniform(-.419,.381)
            u = x-w*.5
            candidate = plot(u,y,w,depth,yaw)
            if not clear(candidate):
                x -= .778
                continue
            plots.append(candidate)
            height = rng.uniform(1.704,2.979)
            detail = int(-24.<u and y>-56. and rng.random()<.419)
            name = 'Pizzofalcone' if d>0. else 'Chiaia'
            f = Frame(name,u,y,hillside(u,y),yaw)
            palazzo(f,w,depth,height,round(height/.427),rng,detail,
                    lane=-69.<y<-22. and u>-13.719)
            x -= w+rng.uniform(.137,.628)

    # A broad stone pine needs room all the way to the eaves. Find the
    # nearest edge in each building's own axes, before adding the garden.
    def clearance(x,d):
        return min((hypot(max(.0,abs((x-u)*c+(d-v)*s)-w),
                          max(.0,abs((d-v)*c-(x-u)*s)-b))
                    for u,v,w,b,c,s in plots if abs(x-u)<5. and abs(d-v)<5.),default=2.)

    garden = Frame('Partenope • shade trees')
    rng = Random(1911)
    for x,d,z in trees:
        root = garden.child(x,d,z,turn=rng.uniform(-48.,57.))
        if -34.<d<-24. or 0.<d<8. or d<-53.:
            pine(root,rng.uniform(1.243,1.831),rng.uniform(.519,.736),rng,True)
        else:
            palm(root,rng.uniform(1.391,1.939),rng)
    for x,d,s in ((-5.517,17.816,1.142),(-6.271,17.581,.763),
                  (-6.269,18.761,.619),(-7.171,18.442,.693),
                  (-6.819,15.938,.49),(-4.549,18.6,.624)):
        pine(garden.child(x,d,.446),1.84*s,.663*s,rng,True)
    for j in range(116):
        d = 19.441-j*.743
        for k in range(9):
            u = shore(d)-rng.uniform(3.673,32.48)
            if u<(-31.1 if d>-43. else -13.6):
                continue
            width = rng.uniform(.251,.653)
            candidate = plot(u,d,width,width,0.)
            if not clear(candidate):
                continue
            room = clearance(u,d)
            if d<0. and u>-16.:
                # Favour the wider corners of the side streets. Twisting
                # umbrella pines go there while cypresses fill narrow gaps.
                for dx,dy in ((.367,.0),(-.367,.0),(.0,.476),(.0,-.476)):
                    space = clearance(u+dx,d+dy)
                    offset = plot(u+dx,d+dy,width,width,.0)
                    if space>room+.048 and clear(offset):
                        room,candidate = space,offset
            if room<.391:
                continue
            plots.append(candidate)
            u,y = candidate[:2]
            z = hillside(u,y)
            height = rng.uniform(1.916,3.361)
            p = garden.child(u,y,z)
            if room<.563 or rng.random()<.287:
                cypress(p,height,rng)
            else:
                radius = min(rng.uniform(.383,.657)+.424*width,(room-.176)*.684)
                pine(p,min(height,1.819+2.579*radius),radius,rng,u>-14.)
    # Above Pizzofalcone, back gardens merge into a grove along the crest.
    for j in range(49):
        u = -36.17+j*.473
        d = rng.uniform(20.23,21.469)
        z = hillside(u,d)
        h = rng.uniform(2.193,3.477)
        p = garden.child(u,d,z)
        if j%6==0:
            cypress(p,h*1.076,rng)
        else:
            pine(p,h,rng.uniform(.438,.916),rng,False)


def cinquecento(f, paint, van=False):
    """A round-roofed city car or a boxy little delivery van."""
    l = .521 if van else .411
    w = .198 if van else .173
    tire = .037 if van else .032
    f.box(0.,0.,.079,l,w,.099,paint)
    if van:
        f.box(-.107,0.,.157,.303,w,.151,paint)
        f.box(.131,0.,.174,.218,w*.963,.091,'Glass')
        f.box(.129,0.,.224,.232,w,.028,paint)
    else:
        # A glazed trapezoidal passenger cell, transverse curved roof line.
        f.prism([(-.179,.113),(.118,.113),(.061,.193),(-.107,.193)],
                -w*.473,w*.946,'Glass')
        f.box(-.027,0.,.196,.192,w*.954,.019,paint)
    for s in (-1,1):
        if van:
            f.box(-.102,w*.507*s,.151,.263,.014,.044,'Rosso')
        else:
            f.box(-.038,w*.481*s,.156,.019,.011,.076,paint)
        for t in (-1,1):
            x,y = t*l*.309,w*.441*s
            f.tube((x,y-.019,tire),(x,y+.019,tire),tire,'Gunmetal',n=7)
            f.tube((x,y+.021*s,tire),(x,y+.027*s,tire),tire*.541,'Tin',n=6)
        f.box(s*l*.496,.0,.047,.023,w*.986,.022,'Tin')
        f.lump(l*.501,.31*w*s,.091,.013,.023,.021,'Harbour light',n=6,bands=2)
        f.box(-l*.501,.32*w*s,.091,.012,.046,.039,'Red signal')


def scooter(f, paint):
    for s in (-1,1):
        x = .087*s
        f.tube((x,-.017,.031),(x,.017,.031),.032,'Gunmetal',n=7)
    f.box(0.,0.,.051,.193,.094,.033,paint)
    f.lump(-.071,0.,.083,.083,.069,.054,paint,n=6)
    f.box(-.054,0.,.123,.121,.093,.033,'Dark wood')
    f.tube((.101,0.,.039),(.066,0.,.184),.022,paint,n=5)
    f.tube((.066,-.073,.184),(.066,.073,.184),.011,'Tin',n=4)
    f.lump(.088,.0,.183,.023,.023,.028,'Harbour light',n=6,bands=2)
    f.tube((-.069,.0,.023),(-.044,-.066,-.006),.006,'Gunmetal',n=4)


def passeggiata():
    street = Frame('Via Partenope • traffic')
    for sign,stops in ((1,[(-64.37,'Lemon'),(-56.1,'Rosso'),(-44.43,'Pearl'),(-32.16,'Teal'),
                           (-22.71,'Blue linen'),(-15.94,'Pearl'),(-7.52,'Rosso'),
                           (1.613,'Delivery'),(3.579,'Napoli blue'),(8.141,'Ivory')]),
                       (-1,[(-62.18,'Cream'),(-59.14,'Napoli blue'),(-48.94,'Teal'),
                            (-40.16,'Delivery'),(-36.21,'Lemon'),(-19.68,'Rosso'),
                            (-11.54,'Ivory'),(-2.742,'Blue linen'),(10.76,'Teal')])):
        for d,paint in stops:
            yaw = atan2(1.,shore(d+.5)-shore(d-.5))*180./pi
            x = shore(d)-1.824+sign*.294
            p = street.child(x,d,.453,yaw+(0. if sign>0 else 180.))
            van = paint=='Delivery'
            cinquecento(p,'Ivory' if van else paint,van)
            if paint in ('Rosso','Delivery','Lemon'):
                p.light('Headlamps',(.351,0.,.106),.754,.163,'ffe7ad',(.671,0.,.0))
    rng = Random(1901)
    for d in (12.316,6.417,-.147,-17.465,-29.717,-48.217,-51.144,-61.381):
        yaw = atan2(1.,shore(d+.5)-shore(d-.5))*180./pi
        f = street.child(shore(d)-2.533,d,.449,yaw)
        for i in range(rng.randint(2,5)):
            scooter(f.child(i*.263,0.,0.,rng.uniform(116.,139.)),
                    rng.choice(('Teal','Lemon','Napoli blue','Rosso','Pearl')))
    # Break in the promenade and a zebra crossing by the castle causeway.
    for d in (-50.243,-33.811,-12.153,2.453,13.577):
        p = Frame('Marble tiles • Partenope',shore(d)-1.824,d,.456)
        for i in range(7):
            slab(p,(i-3)*.177,0.,.0,.108,.414,'White paint')
    for i in range(6):
        d = 15.611
        x = shore(d)-1.221-i*.234
        street.tube((x,d,.441),(x,d,.617),.037,'Piperno',.029,n=6)
        street.lump(x,d,.63,.039,.039,.043,'Capstone',n=5,bands=2)


def bay():
    tree = material('Fjord').node_tree
    a,b = tree.nodes['Color Ramp'].color_ramp.elements
    a.color,b.color = color('103954'),color('1e738f')
    tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .129
    tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .293
    tree.nodes['Bump'].inputs['Distance'].default_value = .017
    haze(['Fjord'],5.,offing,.38)

    # The sheet falls towards the horizon. It reflects the sky as level water does, or a sharp
    # line would cross the gulf where the fall begins.
    def node(kind, op, *values):
        n = tree.nodes.new(kind)
        n.operation = op
        for socket,v in zip(n.inputs,values):
            if hasattr(v,'is_output'):
                tree.links.new(v,socket)
            else:
                socket.default_value = v
        return n.outputs[0]
    fall = tree.nodes.new('ShaderNodeAttribute')
    fall.attribute_name = 'Fall'
    away = node('ShaderNodeVectorMath','MULTIPLY',fall.outputs['Vector'],tuple(xyz(0.,1.,0.)))
    level = node('ShaderNodeVectorMath','ADD',tree.nodes.new('ShaderNodeNewGeometry').outputs['Normal'],away)
    tree.links.new(node('ShaderNodeVectorMath','NORMALIZE',level),tree.nodes['Bump'].inputs['Normal'])

    # Even steps as far as the harbour mouth, then longer ones out to the horizon.
    rows = [15.-.213*(523-j) for j in range(523)]
    rows += [15.+(offing-15.)*(j/70)**1.3 for j in range(71)]

    def ripple(i,j):
        d = rows[j]
        x = (i-88)*.482*(1.+max(0.,d)*.006)
        swell = .74*sin(.861*x+.457*d)+.29*sin(.523*x-.953*d)
        wave = .015*sin(1.027*x+2.247*d+swell)+.01*cos(.722*x-4.288*d+.814*swell)
        wave += .006*sin(2.037*x+7.179*d+1.796*swell)
        return xyz(x,d,gulf(d)+wave*exp(-max(0.,d-15.)*.06))
    sheet = grid_mesh('Golfo',176,len(rows)-1,ripple,'Fjord')
    slope = [(gulf(d+.2)-gulf(d-.2))/.4 for d in rows]
    slope = [g/hypot(1.,g) for g in slope]*177
    sheet.data.attributes.new('Fall','FLOAT_VECTOR','POINT').data.foreach_set('vector',[g for g in slope for _ in range(3)])


group('10  •  Golfo di Napoli')
bay()
vesuvio()
vomero()
penisola()
porto()
crociere()
group('11  •  Megaride')
tufa()
castel()
causeway()
forward_bastions()
group('12  •  Porto di Santa Lucia')
trees = quay()
borgo()
fleet()
group('13  •  Chiaia')
santa_lucia()
streets()
passeggiata()

# Ninety lamps have to do. Every second one of the small lights stays, the glass of the others still glows.
for name in ('Passeggiata','Wall lantern','Pizzeria','Fishing launch','Running lights','Sail reflection','Headlamps'):
    row = sorted((o for o in bpy.data.objects if o.type=='LIGHT' and o.name.split('.')[0]==name),key=lambda o: o.name)
    for o in row[1::2]:
        bpy.data.objects.remove(o)
finish()

"""Málaga. The rising tiers of La Malagueta, with La Farola and the bay beyond."""
from math import atan2, cos, exp, hypot, pi, radians, sin, sqrt, tan
from random import Random

from mathutils import noise

from city_districts import District
from country_homes import Frame, finish, haze, leaf
from hillside import aim_camera, color, focus, foliage, key, moments


pitch, distance, target = 24.471, 184.81, 1.653
angle = radians(pitch)
aim_camera(xyz(0., -distance*cos(angle), target+distance*sin(angle)), pitch, 427.)
sc['orbit_target'] = tuple(xyz(0., 0., target))

origin, turn = (-.421,-.249), 9.793
cs, sn = cos(radians(turn)), sin(radians(turn))
city = Frame('La Malagueta', *origin, .0, turn)
plaza = .371
arena = city.child(z=plaza,name='La Malagueta • tendidos')
sides = 18
sector = 2.*pi/sides
outer = 6.984
span = 2.*outer*sin(sector*.5)/cos(sector*.5)


def world(x, d):
    return origin[0]+cs*x-sn*d, origin[1]+sn*x+cs*d


def ashlar(name, warm, cool, mortar, frame, course, brick=False, radius=None):
    """Wrap the brick bond around the ring, or run along both axes of a straight wall."""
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
    if radius:
        offset = add('ShaderNodeVectorMath')
        offset.operation = 'SUBTRACT'
        offset.inputs[1].default_value = frame.p(.0,.0,.0)
        link(coords,offset.inputs[0])
        angle = add('ShaderNodeMath')
        angle.operation = 'ARCTAN2'
        for i,axis in enumerate((frame.x,frame.d)):
            axis_distance = add('ShaderNodeVectorMath')
            axis_distance.operation = 'DOT_PRODUCT'
            axis_distance.inputs[1].default_value = axis
            link(offset.outputs[0],axis_distance.inputs[0])
            link(axis_distance.outputs['Value'],angle.inputs[i])
        run = add('ShaderNodeMath')
        run.operation = 'MULTIPLY'
        run.inputs[1].default_value = radius
        link(angle.outputs[0],run.inputs[0])
        link(run.outputs[0],uv.inputs[0])
    else:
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


ashlar('Ochre brick','eea664','b36531','e0a274',city,.041,True,outer)
ashlar('Roman brick','d37843','924528','e0a075',city,.039,True,outer)
ashlar('Face brick','ec9258','ba5a2a','ecb475',city,.036,True,outer)
ashlar('Old ochre','ffcf8d','dea45b','ebc786',city,.043,True,outer)
ashlar('Arena plinth','c3a584','98714d','c09c70',city,.091,False,outer)
ashlar('Gate stone','ffeecc','e9bd81','dfb785',city,.087,False,outer)
ashlar('Granite embankment','b69b8b','876d58','805f46',city,.139)
ashlar('Fortress wall','dda25f','b87848','cb9f70',city,.127)
for name,tone,shade in (
        ('Porcelain','fffcf3','f1e5d6'), ('White lime','f8eee6','e4d7cb'),
        ('Cold lime','eee8e2','bfbebd'), ('Limestone','fff1d3','d7bc9f'),
        ('Pale courses','decfc3','bfa99a'), ('Sandstone','f6d39e','d3ab7c'),
        ('Granite','af9683','877160'), ('Ash grey','aea09a','796862'),
        ('Mica','ab8580','775953'), ('Porphyry','ad7970','744d41'),
        ('Arch shade','3a2726','191419'), ('Tar','292627','121015'),
        ('Lead','4d5667','272b37'), ('Clay','d37743','954827'),
        ('Sea patina','38786c','204742'), ('Old copper','3a5751','20383c'),
        ('Golden ochre','f7bf67','da9431'), ('Lemon','ffd982','e7ae49'),
        ('Mustard','e5a44f','bf752f'), ('Rose','f2b7a7','d68e7c'),
        ('Seafoam','bbcdbe','89a293'), ('Apricot','ffe6bf','f6d295'),
        ('Cream paint','fff3dd','e5ceb8'), ('Cobble III','c3b8b1','948883'),
        ('Pavement','e3c9a4','b7916d'), ('Oak','9e653a','5b311e'),
        ('Mast','e8b359','9b6324'), ('Walnut','723a23','321913')):
    surface(name,tone,.697,texture=(shade,(11.,9.,17.),.019))
for name,tone,shade in (
        ('Sand','ffbf59','d98026'), ('Amber sand','ffcc6c','e69b33'),
        ('Albero','f6ad4e','d57a21'), ('Dune','ffdc9e','d9a765'),
        ('Lime line','fff1cc','efce92'), ('Travertine','f7dec6','c6b297'),
        ('Rosy stone','e2b996','b99066'), ('Pale carving','ffefcc','ecc28e'),
        ('Vermilion','de3921','9b1e19'), ('Oxide red','ba271a','760c0c'),
        ('Oxblood','871423','49171a'), ('Oiled timber','96522a','5c2b17'),
        ('Dark door','4f3024','2e1812'), ('Golden wood','c37733','7a3f1d'),
        ('White stucco','fff9ed','faf2d9'), ('Honey stucco','ffc375','e08b3a'),
        ('Terracotta','d77642','a43b1d'), ('Dusty tile','c56737','9f4a2e'),
        ('Rose clay','e4875f','b5462e'), ('Burnt clay','b34d28','79301b'),
        ('Sun-baked clay','ee9052','d45e2e'), ('Cotto','c55a2e','813829'),
        ('Tile edge','ffad71','d86a38'), ('Shutters','344a41','1a2923'),
        ('Sunshade','355c52','1c4438'), ('Myrtle','658128','3f5026'),
        ('Palm bark','a7653e','64442c')):
    surface(name,tone,.743,texture=(shade,(12.,14.,18.),.023))
surface('Gold leaf','ffb81e',.25,.531,glow=.631)
surface('Gilt','ffcb4d',.27,.574,glow=.416)
surface('Lapis','192233',.281,.268)
surface('Cast iron','302926',.433,.451)
surface('Tin','c8c8c2',.316,.531)
surface('Lamp glass','ffcf6b',.314,glow=6.661)
surface('Smoke glass','273746',.269,.467)
surface('Signal red','ff3025',.271,glow=4.697)
surface('Signal green','31ed9c',.297,glow=4.671)
surface('Sail','f7ecd4',.527,glow=.087)
surface('Marine blue','004988',.357)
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
surface('Snow paint','fffef6',.356,.119,glow=.067)
surface('Ship white','fff2dd',.379,.157,('fffdf5',(9.,11.,24.),.006),glow=.083)
surface('Keel red','cb412b',.531)
surface('Ironwork','292735',.367,.436)
surface('Sunlit iron','7e5b41',.31,.47)
surface('Velvet','8d1523',.611)
surface('Fired vent','933018',.739)
surface('Beach red','dc2514',.421)
surface('Gesso','fff7d4',.419,glow=.103)
surface('Lighthouse beam','fff4c3',.283,glow=7.381)
surface('Spindrift','bedfe8',.337,.163)
surface('Lagoon','0597a1',.31,.201)
surface('Glazed steel','557899',.343,.327)
surface('Port blue','2366b6',.44,.197)
surface('Concrete','beb0ab',.619)
surface('Bougainvillea','db3767',.691,texture=('a6125f',(16.,24.,13.),.029))
surface('Pink bracts','f2718d',.63,glow=.117)
surface('Magenta','f33b77',.577,glow=.149)
surface('Lilac bloom','b67fce',.597)
surface('Violet','9059c7',.581)
surface('Oranges','ff851f',.44,glow=.173)
for family,tones in (
        ('Palm',('274530','365d33','4a6a29','678337','81a12b','a2b74a','bfce71')),
        ('Pine',('1d3928','264126','365c27','487730','649343','8d9f46','aec05a')),
        ('Orange',('1c301a','375228','4a6521','53772c','6e8627','92ae3a','b5c93c')),
        ('Cypress',('193524','23432a','2c512d','416326','556426','678b35'))):
    leaves = []
    for i,tone in enumerate(tones):
        name = '%s leaf %d'%(family,i)
        foliage(name,tone,(tones[max(0,i-1)],(14.,13.,14.),.029))
        leaves.append(name)
    haze(leaves,9.,38.,.293)

panes = []
for i, (base, shade, tint, gain) in enumerate((
        ('426789', '24354d', '986549', .026), ('5a6673', '262534', 'c78747', .072),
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

haze(panes+['Golden ochre','Lemon','Mustard','Rose','Seafoam','Apricot','Cream paint',
            'Concrete','Port blue','Marine blue','Keel red'],9.,37.,.356)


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


def visitor(f,rng,h=.224,seated=False):
    h *= rng.uniform(.857,1.134)
    cloth = rng.choice(('Teal','Canary','Marine blue','Scarlet','White paint',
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


def arc(f,section,first,last,steps,mat,inward=False):
    """Turn a radial section around the ring. The terraces look towards the sand."""
    points,faces = [],[]
    n = len(section)
    for i in range(steps+1):
        a = first+(last-first)*i/steps
        points.extend(radial(r,a,z) for r,z in section)
        if i:
            for j in range(n-1):
                k = (i-1)*n+j
                index = (k,k+n,k+n+1,k+1)
                faces.append(index[::-1] if inward else index)
    f.shape(points,faces,mat)


def tendidos():
    """Golden albero, panelled barreras and individually stepped limestone benches."""
    f = arena
    profile(f,((.003,3.443),(.061,3.443)),'Amber sand',108,closed=True)
    for radius in (2.843,3.037):
        arc(f,((radius+.023,.066),(radius-.023,.066)),.0,2*pi,126,'Lime line')
    # A narrow service lane separates the red boards from the first row of seating.
    arc(f,((3.817,.096),(3.426,.096),(3.426,.063)),.0,2*pi,126,'Albero')
    arc(f,((3.843,.071),(3.843,.314),(3.901,.314)),.0,2*pi,126,'Oxide red',True)
    rng = Random(1876)
    for i in range(sides):
        a = sector*i
        for j in range(6):
            t = a+sector*(j/6.-.5)
            mat = 'Oxide red' if j==2 and i%4==1 else 'Vermilion'
            arc(f,((3.417,.039),(3.417,.27),(3.457,.27),(3.457,.069)),
                t,t+sector/6.,1,mat,True)
            arc(f,((3.409,.251),(3.409,.271),(3.46,.271)),t,t+sector/6.,1,'Lime line',True)
            if j%2==0:
                post = spoke(f,3.421,t)
                post.box(.0,.0,.173,.024,.047,.199,'Oxblood')
        if i in (0,4,9,13):
            # Recessed panels and the short, freestanding refuge in front of the lane.
            q = spoke(f,3.359,a)
            q.box(.0,.0,.181,.551,.051,.241,'Oxide red')
            q.box(.0,.0,.297,.579,.073,.023,'White lime')
            for s in (-1,1):
                q.box(.219*s,.027,.171,.031,.021,.193,'Vermilion')
        aisle = .0241
        start,end = a-.5*sector+aisle,a+.5*sector-aisle
        tunnel = i in (0,3,6,9,12,15)
        for j in range(16):
            # The tread and pale riser are separate surfaces, with a smoothed stone nosing.
            r,z = 3.847+j*.111,.266+.052*j
            portions = [(start,end,7)]
            if tunnel and j>=9:
                portions = [(start,a-.049,3),(a+.049,end,3)]
            for left,right,n in portions:
                arc(f,((r,z),(r,z+.047)),left,right,n,
                    'Rosy stone' if j%3 else 'Pale courses',True)
                arc(f,((r,z+.047),(r+.011,z+.052),(r+.111,z+.052)),
                    left,right,n,rng.choice(('Travertine','Cold lime','Pale courses')),True)
            t = a+.5*sector
            arc(f,((r,z-.017),(r,z+.027),(r+.111,z+.027),(r+.111,z+.052)),
                t-aisle,t+aisle,1,'Limestone',True)
            for side in (-1,1):
                u = t+side*aisle
                f.face([radial(r,u,z-.019),radial(r+.112,u,z-.019),
                        radial(r+.112,u,z+.051),radial(r,u,z+.051)],'Rosy stone')
        t = a+.5*sector
        for r,z in ((3.899,.266),(4.427,.523),(4.991,.807),(5.539,1.041)):
            f.tube(radial(r,t,z),radial(r,t,z+.169),.011,'Ironwork',n=5)
        f.tube(radial(3.899,t,.437),radial(5.539,t,1.207),.013,'Sunlit iron',n=5)
        if tunnel:
            u = spoke(f,5.53,a,.743).child(turn=180.)
            u.box(.0,.0,.176,.484,.077,.391,'Arch shade')
            u.box(.0,-.037,.387,.586,.077,.071,'Pale carving')
            u.box(.0,-.44,.014,.441,.827,.037,'Rosy stone')
            for s in (-1,1):
                u.beam((s*.233,-.807,.009),(s*.256,.027,.217),.051,.189,'Pale courses')
                u.beam((s*.226,-.797,.167),(s*.256,.011,.437),.029,.034,'Oxblood')
                for j in range(4):
                    r = 4.871+j*.174
                    h = .647+.093*j
                    f.tube(radial(r,a+.049*s,h),radial(r,a+.049*s,h+.219),
                           .011,'Ironwork',n=5)


def upper_boxes():
    """Two galleries of slender painted iron uprights and their curved corbels."""
    f = arena.child(name='La Malagueta • palcos')
    rng = Random(1893)
    for z in (1.091,1.641):
        arc(f,((6.971,z-.061),(5.579,z-.061),(5.579,z),(6.971,z)),
            .0,2.*pi,126,'Rosy stone',True)
        arc(f,((5.611,z-.061),(5.547,z-.06),(5.547,z+.031),(5.63,z+.031)),
            .0,2.*pi,126,'Oiled timber',True)
        for j in range(3):
            r = 5.771+.274*j
            arc(f,((r,z+.041*j),(r,z+.041*j+.067),(r+.267,z+.041*j+.067)),
                .0,2.*pi,126,'Travertine',True)
        for y in (.049,.173):
            arc(f,((5.557,z+y),(5.557,z+y+.021)),.0,2.*pi,126,
                'Golden wood' if y>.1 else 'Ironwork',True)
    for i in range(4*sides):
        a = sector*(i/4.-.5)
        p = spoke(f,5.591,a)
        for j in range(2):
            q = p.child(z=1.093+.553*j)
            q.tube((.0,.0,-.016),(.0,.0,.541),.027,'Oiled timber',.019,n=7)
            for z,r in ((.0,.043),(.473,.031),(.507,.046)):
                q.box(.0,.0,z,2*r,.077,.041,'Golden wood')
            # Fine rail standards along the two tiers.
            for k in range(1,4):
                r = spoke(f,5.557,a+sector*k/16.,1.093+.553*j)
                r.box(.0,.0,.094,.009,.017,.174,'Ironwork')
            for side in (-1,1):
                q.line([(.0,.0,.349),(side*.059,.0,.431),
                        (side*.144,.0,.47),(side*.236,.0,.494)],.016,'Golden wood',n=4)
            if not i%2:
                # The cast heads around the bearing plates catch the last orange light.
                q.lump(.0,.047,.457,.037,.039,.049,'Sunlit iron',n=5,bands=2)
                for s in (-1,1):
                    q.tube((s*.021,.044,.461),(s*.061,.061,.496),.013,
                           'Gilt',.004,n=4)
        if i%3==2:
            p.lump(.0,-.277,2.019,.041,.041,.039,'Lamp glass',n=6)
        if i%8==0:
            p.light('Palco',(.0,-.423,1.981),1.793,.197,'ffbd61')
        if i%4==2:
            p.light('Albero',(.0,-.097,2.043),8.439,.611,'ffe1a4',(.0,2.63,.0))
        if i in (2,9,14,24,32,46,53):
            for j in range(rng.randint(1,3)):
                visitor(p.child(-.096+.166*j,-.277,1.161,167.),rng,.197)
    # The presidential box is draped in carmine with a small gilded shield.
    f = spoke(f,5.513,pi,1.581).child(turn=180.)
    f.box(.0,.0,.039,1.334,.161,.111,'Vermilion')
    for j in range(16):
        x = (j-7.5)*.083
        z = -.091-.051*cos(.834*j)
        f.box(x,-.039,z*.5,.084,.041,.149-z,'Velvet' if j%2 else 'Oxide red')
        f.box(x,-.069,z,.084,.024,.037,'Gilt')
    f.box(.0,-.093,.073,.149,.037,.197,'Gilt')
    f.box(.0,-.123,.079,.113,.026,.173,'Vermilion')
    f.tube((.0,-.097,.101),(.0,-.144,.101),.043,'Gold leaf',n=7)


def roof():
    """True barrel tiles in eighteen tapered runs, with broad white firebreaks."""
    f = arena.child(name='La Malagueta • tejas')
    rng = Random(1912)
    ridge = 6.303
    def point(a,r,fraction,h):
        x = 2.*r*sin(sector*.5)/cos(sector*.5)*fraction
        return (r*sin(a)+x*cos(a),-r*cos(a)+x*sin(a),h)
    tile = ('Sun-baked clay','Terracotta','Rose clay','Cotto','Dusty tile')
    for j in range(sides):
        a = sector*j
        for r,z in ((5.444,2.159),(7.161,2.194)):
            inside = r<ridge
            h = 2.476
            p = [point(a,r,-.5,z),point(a,r,.5,z),point(a,ridge,.5,h),
                 point(a,ridge,-.5,h)]
            if inside:
                p.reverse()
            f.face(p,'Burnt clay')
            f.face([(x,d,z-.059) for x,d,z in reversed(p)],'Oiled timber')
            for k in range(30):
                t = (k+.5)/30.-.5
                u = point(a,r,t,z+.017)
                v = point(a,ridge,t,h+.017)
                f.tube(u,v,.039 if inside else .044,rng.choice(tile),.039,n=6)
            for k in range(1,5):
                t = k/5.
                q = r+(ridge-r)*t
                y = z+(h-z)*t+.047
                f.tube(point(a,q,-.5,y),point(a,q,.5,y),.009,'Dusty tile',n=4)
            f.beam(point(a,r,-.5,z-.017),point(a,r,.5,z-.017),.081,.071,'Tile edge')
            f.beam(point(a,r,.5,z+.041),point(a,ridge,.5,h+.047),.117,.071,'Pale carving')
        f.tube(point(a,ridge,-.5,2.514),point(a,ridge,.5,2.514),.057,'Sun-baked clay',n=8)
        if j%3==2:
            q = spoke(f,6.714,a,2.427)
            q.box(.0,.0,.0,.234,.193,.196,'Face brick')
            q.box(.0,.0,.101,.293,.237,.044,'Pale carving')
            q.box(.0,.0,.149,.183,.141,.073,'Fired vent')
            hip(q.child(z=.186),.286,.24,.093,'Cotto')


def lettering(f):
    """Individual gold capitals on the dark blue tile above the principal gate."""
    glyphs = {
        'L': ([(0,8),(0,0),(5,0)],),
        'A': ([(0,0),(3,8),(6,0)],[(1,3),(5,3)]),
        'M': ([(0,0),(0,8),(3,3),(6,8),(6,0)],),
        'G': ([(6,6),(5,8),(2,8),(0,6),(0,2),(2,0),(5,0),(6,1),(6,4),(3,4)],),
        'U': ([(0,8),(0,2),(2,0),(4,0),(6,2),(6,8)],),
        'E': ([(6,8),(0,8),(0,0),(6,0)],[(0,4),(5,4)]),
        'T': ([(0,8),(6,8)],[(3,8),(3,0)]),
    }
    word = 'LA MALAGUETA'
    f.box(.0,.0,.0,1.937,.047,.258,'Pale carving')
    f.box(.0,-.029,.0,1.881,.027,.217,'Lapis')
    for j,ch in enumerate(word):
        for path in glyphs.get(ch,()):
            p = [((j-5.5)*.154+.017*(x-3),-.051,.018*(z-4)) for x,z in path]
            for a,b in zip(p,p[1:]):
                f.beam(a,b,.023,.019,'Gilt')


def gate(f,rng,is_door,width=.464,main=False):
    """A shallow segmental brick arch and a fanlight with iron muntins."""
    h = .647 if is_door else .307
    rise = .183 if main else .159
    q = f.child(z=.049 if is_door else .384)
    arch(q,width,h,rise,.059,'Roman brick',pane(rng,main),n=10,deep=True)
    q.box(.0,-.057,h+.003,width+.173,.087,.047,'Pale carving')
    q.box(.0,-.054,h+rise+.019,.087,.081,.117,'White stucco')
    for side in (-1,1):
        x = side*(width*.5+.037)
        q.box(x,-.061,h-.044,.107,.083,.047,'Sandstone')
    for j in range(-2,3):
        a = j*pi/6.
        b = (width*.487*sin(a),-.024,h+rise*cos(a))
        q.beam((.0,-.024,h+.021),b,.016,.013,'Ironwork')
    if is_door:
        for s in (-1,1):
            leaf = q.child(x=.247*width*s,d=-.043)
            leaf.box(.0,.0,h*.497,.485*width,.044,h,'Dark door')
            for t in (-1,1):
                for z in (.154,.464):
                    x = .117*width*t
                    leaf.box(x,-.024,z,.198*width,.011,.253,'Oxide red' if main else 'Walnut')
            for z in (.037,.301,h-.043):
                leaf.box(.0,-.031,z,.484*width,.014,.037,'Oiled timber')
            if main:
                x = -.171*width*s
                leaf.tube((x,-.021,.327),(x,-.054,.327),.023,'Gilt',n=7)
                ring(leaf.child(x,-.059,.301),.034,.009,'Gold leaf',10)
        q.box(.0,-.073,-.024,width+.129,.193,.047,'Gate stone')
    else:
        for j in range(-2,3):
            q.box(j*.076,-.029,h*.5,.013,.021,h,'Ironwork')
        q.box(.0,-.053,.0,width+.157,.153,.061,'Pale carving')


def bays():
    """Four projecting entrances interrupt the regular polygon of brick arches."""
    f = arena.child(name='La Malagueta • galerías')
    rng = Random(1876)
    for i in range(sides):
        a = i*sector
        main = i in (0,5,9,14)
        offset = .163 if main else .0
        g = spoke(f,outer+offset,a)
        b = .214+offset
        g.box(.0,b*.5,.541,span,b,1.082,'White stucco')
        for z,h,mat,depth in (
                (.117,.234,'Arena plinth',.023),(.243,.039,'Pale carving',.034),
                (.921,.073,'Face brick',.043),(1.027,.149,'Honey stucco',.031),
                (1.109,.061,'Gate stone',.067),(1.157,.033,'Pale carving',.093),
                (1.204,.063,'Roman brick',.054),(2.067,.077,'Face brick',.084),
                (2.133,.063,'Gate stone',.117),(2.187,.043,'Roman brick',.137)):
            g.box(.0,(b-depth)*.5,z,span+.017,b+depth,h,mat)
        n = 4 if main else 3
        w = (span-.154)/n
        h = .497 if main else .436
        opening = w-.149
        rise = .457*opening
        spring = 1.236
        for j in range(n):
            x = (j-(n-1)*.5)*w
            q = g.child(x,.0,spring)
            spandrel(q,opening,h,rise,b,'Ochre brick',n=10,lintel=.814-h-rise)
            arch(q,opening,h,rise,.049,'White stucco',n=10,deep=True)
            q.box(.0,-.016,.173,opening+.061,.039,.038,'Pale carving')
            for k in range(6):
                xp = (k-2.5)*opening/6.
                q.box(xp,-.011,.067,.016,.024,.181,'Ironwork')
            if not main:
                gate(g.child(x,-.051),rng,j==1 or (i%3==0))
        for j in range(n+1):
            q = g.child(x=(j-.5*n)*w,z=1.236)
            q.box(.0,b*.5,.404,.149,b,.812,'Ochre brick')
            q.box(.0,.0,h*.5,.117,.074,h,'Pale carving')
            for z,width,height,mat in (
                    (.036,.176,.077,'Gate stone'),(h-.031,.181,.051,'Roman brick'),
                    (h+.017,.207,.041,'White stucco')):
                q.box(.0,-.033,z,width,.094,height,mat)
            if 0<j<n:
                disc = q.child(d=-.043,z=.689)
                disc.tube((.0,.049,.0),(.0,.0,.0),.093,'Pale carving',n=12)
                disc.tube((.0,.0,.0),(.0,-.013,.0),.062,'Terracotta',n=10)
                disc.tube((.0,-.013,.0),(.0,-.027,.0),.037,'Gilt',n=6)
                if not main:
                    g.box((j-.5*n)*w,-.027,.564,.087,.091,.846,'Old ochre')
        if main:
            gate(g.child(d=-.041),rng,True,.944,True)
            for s in (-1,1):
                gate(g.child(.877*s,-.043),rng,True,.361)
                g.box(.596*s,-.047,.476,.096,.146,.893,'Roman brick')
                for z in (.203,.673,.869):
                    g.box(.596*s,-.067,z,.143,.177,.043,'Sandstone')
                # Deep stepped returns at either end of the projected gate.
                g.box(1.164*s,.107,1.113,.171,.527,2.226,'Face brick')
                g.box(1.173*s,.081,2.283,.241,.481,.131,'Gate stone')
                hip(g.child(1.173*s,.081,2.349),.244,.487,.113,'Cotto')
            if i==0:
                lettering(g.child(d=-.159,z=1.061))
            else:
                g.box(.0,-.091,1.067,1.746,.141,.176,'Gate stone')
            g.light('Puerta',(.0,-.851,1.346),2.734,.336,'ffd7a2',
                    (.0,.0,1.159))
        if i%2:
            g.light('Fachada',(.0,-.441,.107),3.341,.361,'ffb458',(.0,.0,1.273))
        else:
            g.light('Galería',(.0,-.069,1.936),1.541,.289,'ffcb86')
        # One diagonal buttress straddles each joint between adjoining faces.
        q = spoke(f,outer/cos(sector*.5),a+sector*.5)
        q.box(.0,.069,1.069,.207,.356,2.139,'Roman brick')
        for z,h,w,mat in (
                (.117,.234,.257,'Arena plinth'),(.263,.053,.237,'Pale carving'),
                (.691,.063,.241,'Sandstone'),(1.131,.113,.269,'Gate stone'),
                (1.663,.061,.239,'Pale carving'),(2.07,.173,.254,'Old ochre')):
            q.box(.0,.046,z,w,.449,h,mat)


def harbour():
    tree = material('Fjord').node_tree
    cold,warm = tree.nodes['Color Ramp'].color_ramp.elements
    cold.color,warm.color = color('075073'),color('3d8ea9')
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = .157
    bs.inputs['Metallic'].default_value = .237
    tree.nodes['Bump'].inputs['Distance'].default_value = .017
    # Rotate the shading into bay coordinates. A headwind bends the chop
    # across both longer swells instead of following the default world axes.
    rotate = tree.nodes.new('ShaderNodeVectorRotate')
    rotate.rotation_type = 'Z_AXIS'
    rotate.inputs['Angle'].default_value = radians(31.)
    scale = tree.nodes['Vector Math']
    scale.inputs[1].default_value = (1.39,6.714,1.)
    tree.links.new(scale.inputs[0].links[0].from_socket,rotate.inputs['Vector'])
    tree.links.new(rotate.outputs[0],scale.inputs[0])
    tree.nodes['Noise Texture'].inputs['Distortion'].default_value = .159
    haze(['Fjord'],12.,29.,.421)
    def ripple(i,j):
        x = (i-170)*.229
        d = 26.941-(301-j)*.229
        swell = .711*sin(.746*x+.681*d)+.417*cos(1.413*x-.841*d)
        z = .0124*sin(1.076*x+3.781*d+swell)+.0071*cos(.947*x-5.894*d+.671*swell)
        z += .0046*sin(.794*x+11.718*d+swell)
        return xyz(x,d,z)
    grid_mesh('Mar de Alborán',340,301,ripple,'Fjord')


def paseo():
    f = city.child(name='Road bed')
    promenade(f)


def coast(route,x):
    for (a,d),(b,v) in zip(route,route[1:]):
        if a<=x<=b:
            return d+(v-d)*(x-a)/(b-a)
    raise ValueError(x)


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
        f.light('Farol',(.0,.0,h+.057),1.717 if twin else 1.069,.189,'ffb25e')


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



def palm(f,h,rng,near=True):
    """Arching fan of pinnate fronds, opening progressively around the crown."""
    tilt = rng.uniform(-.127,.112)
    r = h*.034
    f.tube((.0,.0,-.029),(tilt,.034,h),r,'Palm bark',r*.647,n=7)
    if near:
        for j in range(9):
            z = h*(j+1)*.103
            f.tube((tilt*z/h,.034*z/h,z),(tilt*z/h,.034*z/h,z+.041),
                   r*(1.107-.036*j),'Palm bark',r*(.916-.037*j),n=6)
    crown = f.child(tilt,.034,h,name='Crown clusters • palms')
    crown.lump(.0,.0,.0,.106,.103,.156,'Palm bark',rng)
    for i in range(17 if near else 12):
        a = i*2.39996
        length = h*rng.uniform(.351,.509)
        side = 1 if i%2 else -1
        y = i/(16. if near else 11.)
        mat = 'Palm leaf %d'%(int(y*2.9)+rng.randint(1,4))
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


def coast_road(x):
    # The promenade bends east along the shore, behind the arena.
    return 9.661+.0047*x*x+.033*x+13.841/(1.+exp((x+14.014)*.373))


def beach(x):
    width = 3.186+.279*sin(.613*x)+.303*cos(.297*x)
    return coast_road(x)+width*min(1.,max(.0,(7.491-x)*.314))


quay = [(7.491,coast_road(7.491)),(7.874,13.041),(8.143,13.439),
        (9.767,13.439),(10.327,12.911),(10.327,3.644),(10.807,3.164),
        (19.883,3.164),(20.417,3.698),(20.417,7.914),(22.047,9.113),
        (26.641,9.113),(27.911,10.914),(41.761,10.914)]


def promenade(f):
    rng = Random(1919)
    edge = city.child(name='Paseo • espigón')
    sand = city.child(name='Playa • La Malagueta')
    # Equally spaced sections of sand with a damp tidal line. Tiny white
    # folds at the waterline come and go along the length of the beach.
    strip = [(-41.327+i*(7.491+41.327)/274.) for i in range(275)]
    for i,(a,b) in enumerate(zip(strip,strip[1:])):
        d,v = coast_road(a),coast_road(b)
        f.face([(a,-23.741,plaza),(b,-23.741,plaza),(b,v,plaza),(a,d,plaza)],'Pavement')
        edge.face([(a,d,.0),(a,d,plaza),(b,v,plaza),(b,v,.0)],'Granite embankment')
        edge.tube((a,d,.384),(b,v,.384),.034,'Limestone',n=5)
        def point(x,t,z):
            return x,coast_road(x)*(1.-t)+beach(x)*t,z
        cross = ((.0,.237),(.319,.196),(.864,.066),(.996,.021),(1.114,-.073))
        for j,((t,y),(u,z)) in enumerate(zip(cross,cross[1:])):
            sand.face([point(a,t,y),point(b,t,y),point(b,u,z),point(a,u,z)],
                      'Dune' if j<2 else 'Sand')
        if a<6.861 and sin(a*3.849)+cos(a*8.27)>-.496:
            w = rng.uniform(.026,.086)
            sand.face([point(a,.98,.041),point(b,.983,.036),
                       point(b,1.016,.039),point(a,1.+w,.044)],'Spindrift')
    # On the western headland the avenue turns back to enclose a yacht basin.
    for (a,d),(b,v) in zip(quay,quay[1:]):
        if b>a+.001:
            f.face([(a,-23.741,plaza),(b,-23.741,plaza),(b,v,plaza),(a,d,plaza)],'Pavement')
        edge.face([(a,d,-.163),(a,d,plaza),(b,v,plaza),(b,v,-.163)],'Granite embankment')
        edge.tube((a,d,.374),(b,v,.374),.073,'Pale courses',n=5)
        for j in range(int(hypot(b-a,v-d)/1.246)):
            t = min(.97,(.5+j)*1.246/hypot(b-a,v-d))
            bollard(edge.child(a+t*(b-a),d+t*(v-d),plaza,90. if a==b else .0))
    # A dotted line of parasols and striped deckchairs tucks in below the wall.
    for i in range(43):
        x = -17.843+i*.538+rng.uniform(-.067,.046)
        if rng.random()<.264:
            continue
        d = coast_road(x)*.661+beach(x)*.339
        q = sand.child(x,d,.193,turn=rng.uniform(-37.,14.))
        h = rng.uniform(.217,.261)
        q.tube((.0,.0,-.09),(.0,.0,h+.071),.011,'Oak',n=5)
        tone = rng.choice(('Beach red','Lagoon','Canary','Marine blue','Orange'))
        for j in range(8):
            a,b = j*pi/4.,(j+1)*pi/4.
            q.face([(.0,.0,h+.079),radial(.183,a,h),radial(.183,b,h)],
                   tone if j%2 else 'White paint')
        for s in (-1,1):
            u = q.child(.111*s,.129,.0)
            u.box(.0,.0,.027,.133,.289,.043,'White paint')
            u.tube((-.071,-.033,.041),(-.071,-.09,.094),.013,'Oak',n=4)
            u.tube((.071,-.033,.041),(.071,-.09,.094),.013,'Oak',n=4)
            u.face([(-.071,-.033,.041),(-.071,-.09,.094),
                    (.071,-.09,.094),(.071,-.033,.041)],tone)
    for i in range(25):
        x = -24.47+i*1.314+rng.uniform(-.221,.211)
        if -2.3<x<-.17 or 3.17<x<3.83:
            continue
        d = coast_road(x)-.353
        q = edge.child(x,d,plaza)
        palm(q,rng.uniform(1.014,1.713),rng)
        if not i%2:
            lamp(q.child(.447,-.08),.621,light=i%4==2)
        if i%3==1:
            bench(q.child(x=.557,turn=179.))


def farola():
    """White conical light over the two-storey keeper's house, with two galleries."""
    rng = Random(1817)
    f = city.child(8.931,12.116,plaza,6.,name='La Farola')
    f.box(.0,.0,.351,1.741,1.481,.707,'White stucco')
    f.box(.0,.0,.096,1.779,1.517,.193,'Cold lime')
    for z in (.349,.693,.763):
        f.box(.0,.0,z,1.817,1.557,.053,'Porcelain')
    for i in range(4):
        w,d = (1.74,.74) if not i%2 else (1.481,.87)
        g = spoke(f,d,i*pi*.5)
        for x in (-.343*w,-.169*w,.0,.169*w,.343*w):
            for z in (.119,.469):
                p = g.child(x,-.012,z)
                if x==.0 and z<.2:
                    arch(p.child(z=-.119),.163,.237,.071,.017,'Pale courses',
                         'Shutters',n=6)
                else:
                    panel(p,.0,.0,.097,.117,.181,pane(rng))
                    p.box(.0,-.016,.0,.17,.063,.026,'Cold lime')
        for j in range(17):
            g.box((j-8.)*w/17.,.0,.851,.037,.073,.151,'White paint')
        g.box(.0,.0,.921,w,.113,.041,'Porcelain')
    profile(f,[(.659,.461),(.831,.446),(1.991,.297),(2.017,.307),
               (2.113,.41),(2.146,.41)],'Gesso',28,closed=True)
    for z,r in ((.951,.441),(1.089,.426),(1.922,.327),(2.031,.357)):
        profile(f,[(z-.029,r-.017),(z,r),(z+.041,r),(z+.051,r-.017)],'White lime',28)
    for j in range(8):
        g = spoke(f,.344,.25*pi*j,1.547)
        arch(g.child(d=-.014),.094,.143,.036,.018,'Cold lime',pane(rng),n=6)
    # Upper galleries, open rails, pale lantern, glazing bars and weather vane.
    for z,r in ((2.144,.441),(2.433,.34)):
        profile(f,[(z-.049,r-.089),(z-.023,r),(z,r)],'White paint',24,closed=True)
        for i in range(20):
            a,b = i*pi/10.,(i+1)*pi/10.
            f.tube(radial(r-.017,a,z),radial(r-.017,a,z+.131),.011,'Black paint',n=4)
            for y in (.066,.131):
                f.tube(radial(r-.017,a,z+y),radial(r-.017,b,z+y),.008,'Black paint',n=4)
    profile(f,[(2.139,.271),(2.413,.243)],'White stucco',20)
    profile(f,[(2.431,.219),(2.48,.219),(2.491,.184)],'Lead',16)
    f.tube((.0,.0,2.489),(.0,.0,2.693),.189,'Lighthouse beam',n=12)
    for i in range(12):
        a = i*pi/6.
        f.tube(radial(.193,a,2.483),radial(.193,a,2.716),.017,'Black paint',n=5)
    profile(f,[(2.687,.239),(2.734,.239),(2.817,.173),(2.863,.086),
               (2.877,.041)],'Old copper',20,closed=True)
    f.tube((.0,.0,2.841),(.0,.0,3.091),.017,'Ironwork',.009,n=6)
    f.lump(.0,.0,2.896,.051,.051,.059,'Gilt',n=6)
    f.light('La Farola',(.0,-.139,2.591),3.876,.347,'ffdda4')
    f.light('Torre',(.539,-.447,1.037),1.713,.227,'ffd4a6',(.0,.0,1.873))
    for x,d in ((7.863,11.016),(9.891,10.893),(9.964,12.404)):
        lamp(city.child(x,d,plaza),.696,True)


def headlands():
    """Fold three ridges into the light. The open interval is the Mediterranean."""
    tones = (('7299bf','5276a1'),('576e8a','33486a'),('3b554b','1e3742'))
    for j,(lit,shade) in enumerate(tones):
        name = 'Axarquía %d'%j
        surface(name,lit,.853,texture=(shade,(1.741,2.083,3.217),.049))
        haze([name],12.,51.,.839-.058*j)
        def vertex(i,k):
            u = (i-351)*.111
            t = k/14.
            d = 43.611-j*6.743+t*5.347
            folds = noise.fractal((u*.432,t*1.617,7.13*j),.836,2.09,4)
            grain = noise.fractal((u*3.387,4.67*t,3.361*j),.789,2.412,4)
            slope = 1./(1.+exp((u+1.323+j*4.138)*.347))
            peak = 2.663*exp(-((u+16.846+j*3.337)*.196)**2)
            peak += 2.114*exp(-((u+26.37)*.237)**2)
            h = 1.917-.476*j+peak+.246*sin(.813*u+j*.941)+.44*folds+.124*grain
            py = 6.993-.299*j+slope*h+.153*folds-4.981*(1.-t)**1.487
            dz = (py*(distance+d*cos(angle))-focus*d*sin(angle))/(focus*cos(angle)+py*sin(angle))
            x = u*(distance+d*cos(angle)-dz*sin(angle))/focus
            return xyz(x,d,target+dz)
        hills = grid_mesh('Valley • '+name,702,14,vertex,name)
        hills.visible_shadow = False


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



def cutter(f,l):
    hull(f,l,.281*l,'White paint','Marine blue',.717,True)
    f.box(-.034*l,.0,.094*l,.413*l,.194*l,.074*l,'White paint')
    f.box(-.047*l,.0,.143*l,.266*l,.16*l,.044*l,'Smoke glass')
    f.box(-.059*l,.0,.173*l,.282*l,.179*l,.024*l,'White paint')
    f.tube((.086*l,.0,.089*l),(.086*l,.0,1.217*l),.016,'Tin',.011,n=6)
    f.tube((.086*l,.0,.247*l),(-.377*l,.0,.271*l),.024,'Tin',n=6)
    f.line([(.493*l,.0,.103*l),(.086*l,.0,1.183*l),(-.481*l,.0,.114*l)],.006,'Cord',n=4)
    for s in (-1,1):
        f.tube((.086*l,.0,.813*l),(.0,s*.131*l,.087*l),.006,'Cord',n=4)
    # Two curved cloths cut as panels with a narrow blue foot stripe.
    for start,end,foot,head in ((-.371,.071,.264,1.143),(.103,.471,.146,1.129)):
        for i in range(6):
            for j in range(7):
                def cloth(a,b):
                    u,v = a/6.,b/7.
                    x = (1.-v)*(start+(end-start)*u)+.086*v
                    d = -.084*sin(u*pi)*(1.-v)-.023*sin(v*pi)
                    z = (1.-v)*(foot-.029*u)+v*head
                    return (x*l,d*l,z*l)
                pts = [cloth(i,j),cloth(i+1,j),cloth(i+1,j+1)]
                if j<6:
                    pts.append(cloth(i,j+1))
                f.face(pts,'Marine blue' if not j and start<.0 else 'Sail')
    f.lump(.086*l,.0,1.217*l,.017,.017,.021,'Signal red',n=6)


def yachts(f,l,accent,rng):
    hull(f,l,.316*l,'White paint',accent,.857,True)
    f.box(.03*l,.0,.116*l,.579*l,.226*l,.077*l,'White paint')
    f.box(.071*l,.0,.17*l,.291*l,.184*l,.054*l,'Smoke glass')
    f.box(.069*l,.0,.211*l,.324*l,.204*l,.029*l,'White paint')
    f.tube((.121*l,.0,.176*l),(.123*l,.0,1.273*l),.013,'Tin',.008,n=5)
    f.tube((.123*l,.0,.326*l),(-.326*l,.0,.339*l),.027,accent,.014,n=6)
    f.line([(-.434*l,.0,.131*l),(.123*l,.0,1.211*l),(.499*l,.0,.166*l)],
           .004,'Cord',n=4)
    for s in (-1,1):
        f.tube((.123*l,.0,1.017*l),(.046*l,s*.137*l,.093*l),.004,'Cord',n=4)
        for k in range(4):
            a = (k-1.5)*.099*l
            f.tube((a,.079*l*s,.129*l),(a,.133*l*s,.129*l),.014,'Marine blue',n=6)
        f.tube((.137*l,.0,.826*l),(.137*l,s*.139*l,.819*l),.009,'Tin',n=5)
    f.box(-.301*l,.0,.146*l,.213*l,.221*l,.034*l,accent)
    if rng.random()<.41:
        visitor(f.child(-.274*l,.0,.166*l,71.),rng,.177,True)
    f.lump(.123*l,.0,1.271*l,.016,.016,.023,'Lamp glass',n=5,bands=2)


def cruise_liner(f,rng):
    """Distant white hull, glazed balconies, stacked promenades and orange tenders."""
    hull(f,5.314,.974,'Ship white','Marine blue',.623,True)
    for j in range(5):
        length = 4.243-j*.183
        x = -.093-(.0 if j<3 else (j-2)*.181)
        z = .349+.137*j
        d = .381-j*.011
        f.box(x,.0,z,length,2.*d,.163,'Ship white')
        f.box(x,.0,z+.053,length+.066,2.*d+.086,.033,'Ship white')
        for s in (-1,1):
            g = f.child(x,s*d,z,180. if s>0 else .0)
            for k in range(27):
                u = length*((k+.5)/27.-.5)
                panel(g,u,-.009,-.021,.094,.081,pane(rng,j==2))
            g.box(.0,-.041,-.027,length,.012,.011,'White paint')
    for s in (-1,1):
        for j in range(6):
            x = -.946+j*.361
            f.lump(x,s*.421,.527,.166,.068,.063,'Orange',n=7)
        f.lump(1.538,s*.364,1.061,.027,.034,.034,
               'Signal green' if s>0 else 'Signal red',n=6)
    f.box(1.197,.0,.993,.846,.861,.127,'Marine blue')
    f.box(1.164,.0,1.079,.961,.939,.049,'White paint')
    f.box(.0,.0,1.044,.941,.619,.071,'White paint')
    f.box(-.189,.0,1.093,.443,.251,.037,'Lagoon')
    for x in (-1.18,-.937):
        f.tube((x,.0,.971),(x-.141,.0,1.339),.151,'Tangerine',.129,n=8)
        f.tube((x-.141,.0,1.329),(x-.159,.0,1.399),.128,'Black paint',n=8)
    for x in (.564,.846):
        f.tube((x,.0,1.027),(x,.0,1.247),.041,'Ship white',n=5)
        f.lump(x,.0,1.289,.116,.116,.113,'Ship white',n=8)
    f.tube((1.124,.0,1.031),(1.073,.0,1.577),.034,'White paint',.017,n=5)
    f.lump(1.073,.0,1.577,.027,.027,.031,'Lamp glass',n=5)


def gantry(f,h,raised):
    # Blue ship-to-shore cranes on the other side of the harbour mouth.
    for s in (-1,1):
        g = f.child(d=s*.407)
        for k in (-1,1):
            x = k*.771
            g.box(x,.0,.076,.463,.237,.171,'Glazed steel')
            g.beam((x,.0,.136),(k*.319,.0,.577*h),.153,.097,'Port blue')
            g.beam((k*.739,.0,.137),(-k*.317,.0,.541*h),.039,.073,'Glazed steel')
        g.box(.0,.0,1.071,1.261,.089,.086,'Port blue')
        g.box(-.047,.0,.547*h,.915,.113,.094,'Glazed steel')
        g.box(-.524,.0,.576*h,3.144,.093,.131,'Port blue')
        top = (-.113,.0,h)
        end = (1.041+(1.169 if raised else 2.514),.0,
               .581*h+(2.234 if raised else .016))
        g.beam((-.443,.0,.571*h),top,.083,.091,'Port blue')
        g.beam((.437,.0,.571*h),top,.083,.091,'Port blue')
        g.beam((1.041,.0,.576*h),end,.136,.093,'Port blue')
        for point in ((-2.061,.0,.639*h),(-1.084,.0,.573*h),(1.041,.0,.579*h),end):
            g.tube(top,point,.014,'Ironwork',n=4)
        g.lump(*end,.037,.037,.037,'Signal red',n=5,bands=2)
    f.box(-.123,.0,h,.213,.964,.131,'Port blue')
    f.box(-1.676,.0,.617*h,.821,.909,.263,'Glazed steel')
    f.box(.736,.0,.547*h,.433,.523,.221,'Mustard')
    f.box(.839,.0,.477*h,.183,.273,.139,'Smoke glass')
    for s in (-1,1):
        f.tube((.721,.139*s,.53*h),(.721,.139*s,.259*h),.009,'Cast iron',n=4)
    f.box(.721,.0,.267*h,.123,.677,.057,'Canary')
    f.lump(-.143,.0,h+.107,.037,.037,.049,'Signal red',n=5)


def marina():
    rng = Random(1923)
    f = city.child(name='Muelle Uno')
    for x,d,w,b,z in (
            (8.91,15.967,.713,5.117,.237),(13.117,18.113,7.737,.826,.284),
            (15.541,18.855,2.91,.663,.217),(25.776,12.031,7.947,5.886,.297),
            (31.123,14.691,14.394,3.047,.251)):
        f.box(x,d,(z-.197)*.5,w,b,z+.197,'Granite embankment')
        f.box(x,d,z,w+.051,b+.044,.077,'Concrete')
    for x,d in ((8.617,18.449),(17.048,19.127),(21.917,14.947)):
        q = f.child(x,d,.249)
        mat = 'Signal red' if x>19. else 'Signal green'
        q.tube((.0,.0,.0),(.0,.0,.391),.134,'White paint',.091,n=7)
        q.tube((.0,.0,.384),(.0,.0,.471),.091,mat,n=7)
    for j in range(46):
        x = 8.634+rng.uniform(-.157,.071) if j<18 else 8.694+(j-18)*.307
        d = 13.611+.269*j if j<18 else 18.599+rng.uniform(-.047,.111)
        f.lump(x,d,.087,.217,.243,.183,rng.choice(('Mica','Ash grey','Granite')),rng,n=6)
    cruise_liner(f.child(14.241,16.438,.0,177.37),rng)
    for x,d,angle,h,raised in (
            (22.674,11.423,161.,3.711,True),(23.347,13.789,156.,3.836,False),
            (26.149,14.484,111.,3.417,True),(29.711,14.784,109.,3.669,False)):
        gantry(f.child(x,d,.331,angle),h,raised)
    for j in range(9):
        for k in range(4):
            for i in range(rng.randint(1,3)):
                mat = rng.choice(('Marine blue','Cotto','Concrete','Teal','Scarlet','Golden ochre'))
                f.box(24.037+.771*j,9.269+.311*k,.461+i*.261,.717,.287,.247,mat)
    # Three timber jetties with azure canvas covers and an uneven forest of spars.
    for k,x in enumerate((12.161,15.231,18.367)):
        f.box(x,5.997,.056,.227,5.691,.159,'Deck')
        for j in range(7):
            f.tube((x,3.434+j*.883,-.147),(x,3.434+j*.883,.193),.049,'Varnish',n=6)
            for s in (-1,1):
                d = 3.671+j*.773+rng.uniform(-.109,.107)
                if rng.random()<.247:
                    continue
                p = f.child(x+s*.837,d,.0,(180. if s<0 else .0)+rng.uniform(-5.,6.))
                tone = rng.choice(('Marine blue','Canary','Berries','Teal','Emerald'))
                size = rng.uniform(.869,1.217)
                if rng.random()<.543:
                    yachts(p,size,tone,rng)
                else:
                    hull(p,size,size*.339,'White paint',tone,.583,True)
                    p.box(.0,.0,.093,size*.413,size*.219,.11,'Ship white')
                    p.box(.067,.0,.143,size*.216,size*.227,.069,tone)
    f = city.child(name='Bahía • veleros')
    for x,d,a,l in ((2.136,15.167,13.,1.761),(-3.477,17.849,139.,1.019),
                    (13.74,12.151,217.,1.327),(18.311,15.047,139.,1.216),
                    (4.876,21.611,4.,.976),(-11.631,22.966,91.,.811)):
        cutter(f.child(x,d,.0,a),l)
    # Low cargo vessel, outward bound beyond the last buoy.
    for x,d,a,l in ((.679,24.867,-21.,2.417),(19.349,20.812,146.,3.037)):
        q = f.child(x,d,.0,a)
        hull(q,l,l*.201,'Marine blue','Keel red',.626,True)
        q.box(-.301*l,.0,.33,.147*l,.137*l,.339,'Ship white')
        q.box(-.301*l,.0,.489,.153*l,.149*l,.059,'Smoke glass')
        q.box(-.301*l,.0,.526,.161*l,.169*l,.037,'Ship white')
        for j in range(5):
            q.box((j-1)*.115*l,.0,.21,.104*l,.154*l,.171,
                  rng.choice(('Marine blue','Cotto','Scarlet','Golden ochre')))
        q.tube((.383*l,.0,.167),(.379*l,.0,.617),.024,'Varnish',.014,n=5)
        q.lump(.379*l,.0,.617,.014,.014,.021,'Signal green',n=5)
        q.lump(-.301*l,.0,.566,.024,.023,.04,'Lamp glass',n=5)
    for x in (9.604,11.737,13.814,15.971):
        lamp(f.child(x,18.104,.323),.411)


def districts():
    """Rendered hotels curve back with the eastern beach. Lower, red-tiled
    blocks and patches of umbrella pine step towards the foot of Gibralfaro.
    """
    rng = Random(1921)
    clays = Random(1863)
    blocks = [District('Barrio • '+name,516+i,tint) for i,(name,tint) in enumerate(
        (('Pedregalejo',.291),('Caleta',.144),('Soho',.067),('Limonar',.037)))]
    groves = city.child(name='Crown clusters • Málaga')
    trunks = city.child(name='Troncos • Málaga')
    for side in (-1,0,1):
        for j in range(2 if not side else 8 if side>0 else 11):
            d = -16.721-j*3.537 if not side else -13.144+j*3.537
            if not side:
                lo,hi = -32.713,20.476
            elif side<0:
                lo,hi = -34.109,-11.643
            else:
                lo,hi = 14.047,34.337
            x = lo+rng.uniform(.016,.961)
            while x<hi-1.834:
                w = min(rng.uniform(2.117,3.949),hi-x-.117)
                b = rng.uniform(1.671,2.394)
                u = x+w*.5
                x += w+rng.uniform(.141,.387)
                if rng.random()<.081:
                    x += .993
                v = d+rng.uniform(-.217,.196)
                turn_out = rng.uniform(-2.11,2.71)
                if side<0:
                    limit = coast_road(u+w*.5)-.861
                elif side>0:
                    limit = (2.616 if u-w*.5<20.746 else 7.321)
                else:
                    limit = -14.814
                if v+b*.5+.114>limit:
                    continue
                tall = 7.483<v<16.753 and rng.random()<.413
                if tall:
                    h = rng.uniform(2.738,3.698)
                    floors = rng.randint(5,7)
                else:
                    floors = rng.choice((2,3,3,4,4))
                    h = rng.uniform(.443,.639)*floors
                wall = rng.choice(('white','cream','white','ochre','rose','sage','sandstone'))
                style = 'flat' if tall or rng.random()<.283 else 'hip'
                mat = rng.choice(('stone','zinc','terracotta')) if style=='flat' else (
                    rng.choice(('tile','redtile','redtile','terracotta')))
                i = 0 if v>13. else 1 if v>4. else 2 if side else 3
                p = world(u,v)
                rise = rng.uniform(.214,.413)
                blocks[i].house(*p,plaza-.011,w,b,h,floors,wall,mat,radians(turn+turn_out),
                                style=style,rise=rise,
                                bays=max(3,round(w/.514)),chimneys=rng.randint(0,2))
                if abs(u)<22.317 and v<12.:
                    q = city.child(u,v,plaza,turn_out,name='Barrio • azoteas')
                    roof_detail(q,w,b,h,h/floors,rise,style,clays)
                if rng.random()<.549:
                    a = u+rng.uniform(-w*.421,w*.411)
                    d0 = v-b*.5-.419
                    h = rng.uniform(.923,1.841)
                    if v>1.3 and rng.random()<.539:
                        palm(trunks.child(a,d0,plaza),h,rng,False)
                    else:
                        t = groves.child(a,d0,plaza+h)
                        trunks.tube((a,d0,plaza),(a,d0,plaza+h),.074,'Palm bark',.037,n=5)
                        for k in range(6):
                            theta = 2.397*k
                            r = rng.uniform(.213,.446)
                            t.spray(.376*cos(theta),.314*sin(theta),.243-.079*k,r,r,r*.973,
                                    'Pine leaf %d'%rng.randint(1,5),rng,n=5)


villas = (
    (-10.149, 6.637, 2.396,1.947,4,  6.,'Golden ochre'),
    ( -7.446, 6.937, 2.414,1.783,3,  9.,'White lime'),
    ( -5.086, 8.124, 1.877,1.361,2, 14.,'Apricot'),
    (-10.017, 3.617, 2.581,2.283,3, -7.,'Rose'),
    (-10.131, 1.071, 2.577,2.179,2, -7.,'White lime'),
    (-10.113,-2.361, 2.496,2.096,3, -6.,'Lemon'),
    ( -9.61, -5.175, 2.717,2.119,3, 14.,'Cream paint'),
    ( -7.441,-7.119, 2.314,1.877,2, 17.,'Apricot'),
    ( -9.997,-8.613, 2.817,2.181,3,  6.,'White lime'),
    ( -6.876,-10.293,2.331,1.901,2, 24.,'Rose'),
    ( -4.187,-12.213,2.641,1.971,3, 12.,'Lemon'),
    ( -8.196,-13.143,2.837,2.241,3, 14.,'Cream paint'),
    ( -1.241,-13.448,1.778,1.914,2,  8.,'White lime'),
    (  8.124, 6.534, 2.573,1.936,2,-18.,'White lime'),
    (  9.019, 3.891, 1.933,1.891,3,-13.,'Golden ochre'),
    (  9.886, 1.241, 2.573,1.981,3,  7.,'Cream paint'),
    ( 12.421, 1.136, 2.183,1.943,4,  6.,'Apricot'),
    (  9.953,-1.714, 2.076,2.376,2, 13.,'Golden ochre'),
    ( 12.408,-1.773, 2.067,2.381,3,  6.,'White lime'),
    (  9.319,-4.566, 2.753,2.086,2,  9.,'Rose'),
    ( 11.197,-7.617, 2.836,2.188,4,-26.,'White lime'),
    (  7.864,-7.833, 2.259,2.061,2,-27.,'Apricot'),
    (  5.317,-9.777, 2.369,1.861,2,-23.,'White lime'),
    (  9.089,-11.621,3.224,2.133,3,-16.,'Lemon'),
    (  5.938,-13.249,2.17, 2.183,2,-11.,'White lime'),
    (  3.044,-13.463,2.76, 2.294,3, -8.,'Rose'),
)


def cantilever(f,rng,width,bright=True):
    """Tiny wrought-iron balconies cast a second set of shadows on the shutters."""
    f.box(.0,-.066,.0,width,.176,.043,'Pale courses')
    f.box(.0,-.144,.149,width,.019,.019,'Ironwork')
    for j in range(6):
        f.box((j/5.-.5)*width,-.143,.077,.008,.009,.137,'Ironwork')
    for s in (-1,1):
        f.box(s*width*.5,-.077,.149,.016,.139,.017,'Ironwork')
    if bright and rng.random()<.376:
        f.box(.0,-.164,.093,width*.671,.061,.066,'Cotto')
        for j in range(6):
            r = rng.uniform(.024,.047)
            f.lump(width*(j-2.5)*.107,-.174,.128,r,r,r,
                   rng.choice(('Myrtle','Pink bracts','Magenta','Berries')),rng,n=5,bands=2)


def pantiles(f,w,b,rng):
    a,v = w*.5+.073,b*.5+.077
    e = a-.756*min(a,v)
    z = v*rng.uniform(.314,.447)
    corners = [(-a,-v,.0),(a,-v,.0),(a,v,.0),(-a,v,.0),(-e,.0,z),(e,.0,z)]
    f.shape(corners,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'Burnt clay')
    tiles = ('Cotto','Rose clay','Sun-baked clay','Terracotta','Dusty tile')
    # The length of each pantile run changes at the hip. The circular rolls
    # over the mitres stand proud of the flat pans below.
    for s in (-1,1):
        n = round(w/.109)
        for k in range(n):
            x = ((k+.5)/n-.5)*2.*a
            t = min(1.,(a-abs(x))/(a-e))
            f.tube((x,v*s,.017),(x,v*s*(1.-t),.016+z*t),.049,
                   rng.choice(tiles),.046,n=5)
        n = round(b/.123)
        for k in range(n):
            d = ((k+.5)/n-.5)*2.*v
            t = 1.-abs(d/v)
            f.tube((a*s,d,.019),((a-(a-e)*t)*s,d,.016+z*t),.051,
                   rng.choice(tiles),.044,n=5)
        for j in (-1,1):
            f.tube((a*s,v*j,.049),(e*s,.0,z+.041),.053,'Tile edge',n=6)
    f.tube((-e,.0,z+.049),(e,.0,z+.049),.054,'Sun-baked clay',n=6)
    if rng.random()<.691:
        q = f.child(x=.439*a*rng.choice((-1,1)),d=.269*v,z=z*.511)
        q.box(.0,.0,.217,.223,.19,.437,'White lime')
        q.box(.0,.0,.441,.253,.224,.046,'Terracotta')
        q.box(.0,.0,.489,.171,.139,.059,'Dark door')
        hip(q.child(z=.517),.281,.244,.073,'Cotto')


def villa(f,w,b,floors,wall,rng):
    story = rng.uniform(.511,.597)
    h = floors*story
    f.box(.0,.0,h*.5,w,b,h,wall)
    f.box(.0,.0,.096,w+.046,b+.059,.196,'Pale courses')
    trim = 'Porcelain' if wall!='White lime' else 'Pale carving'
    for z in (story,h-.059,h):
        f.box(.0,.0,z,w+.089,b+.079,.051,trim)
    shutters = rng.choice(('Shutters','Sea patina','Marine blue','Walnut'))
    awning = rng.choice(('Sunshade','Golden ochre','Scarlet','Marine blue'))
    for side in (0,1,-1):
        width,depth = (w,b) if side==0 else (b,w)
        g = spoke(f,depth*.5,side*pi*.5)
        n = max(3,round(width/.594))
        spacing = width/n
        for j in range(n):
            x = spacing*(j-(n-1)*.5)
            q = g.child(x,-.044,.0)
            if not side:
                shop = j!=n//2
                arch(q,.397*spacing if shop else .487*spacing,
                     .241 if shop else .347,.104,.034,trim,pane(rng,True) if shop else shutters,n=6)
                if shop:
                    q.box(.0,-.021,.083,.464*spacing,.047,.171,'Pale carving')
                    for k in range(5):
                        x0 = (k-2.5)*spacing*.159
                        x1 = x0+spacing*.159
                        mat = 'White paint' if k%2 else awning
                        q.face([(x0,.0,.434),(x0,-.214,.341),(x1,-.214,.341),(x1,.0,.434)],mat)
                        q.face([(x0,-.214,.341),(x0,-.214,.293),
                                (x1,-.214,.293),(x1,-.214,.341)],mat)
                else:
                    q.box(.0,-.011,.023,.63*spacing,.091,.049,'Gate stone')
            for k in range(0 if side else 1,floors):
                balcony = not side and k==1
                height = story*(.677 if balcony else .487)
                offset = story*(k+(.091 if balcony else .214))
                p = g.child(x,-.014,offset)
                width = spacing*.379
                panel(p,.0,.0,.5*height,width+.061,height+.067,trim)
                panel(p,.0,-.009,.5*height,width,height,pane(rng))
                p.box(.0,-.017,.5*height,.013,.016,height,trim)
                p.box(.0,-.024,.0,width+.093,.069,.029,trim)
                if side and rng.random()<.471:
                    continue
                for s in (-1,1):
                    p.box(.687*width*s,-.021,height*.5,width*.314,.029,height,shutters)
                if balcony:
                    cantilever(p,rng,.657*spacing)
    if rng.random()<.784:
        pantiles(f.child(z=h+.027),w,b,rng)
    else:
        # Limewashed azoteas, rooftop pavilions and an ochre parapet.
        p = f.child(z=h+.023)
        p.box(.0,.0,.009,w,b,.044,'Clay')
        for s in (-1,1):
            p.box(s*w*.5,.0,.086,.081,b,.173,'White stucco')
            p.box(.0,s*b*.5,.086,w,.081,.173,'White stucco')
        g = p.child(-.193*w,.193*b)
        g.box(.0,.0,.201,w*.357,b*.474,.43,'Limestone')
        panel(g,.0,-.239*b,.181,.219,.329,shutters)
        hip(g.child(z=.409),w*.409,b*.53,.163,'Cotto')
        for k in range(3):
            g = p.child(.271*w,k*.227-.341)
            g.tube((.0,.0,.0),(.0,.0,.111),.049,'Terracotta',.087,n=6)
            g.lump(.0,.0,.163,.094,.089,.101,'Myrtle',rng,n=6)


def blocks():
    rng = Random(1849)
    for x,d,w,b,h,a,wall in villas:
        name = 'Casas • '+('Limonar' if d<-8.137 else 'Paseo' if x>.0 else 'Caleta')
        villa(city.child(x,d,plaza,a,name=name),w,b,h,wall,rng)


palm_line = (
    (-8.111,4.633,1.463), (-8.042, .746,1.844), (-8.034,-1.647,1.583),
    (-7.661,-3.166,2.162), (-5.986,-5.729,2.176), (-4.671,-7.394,1.397),
    (-3.114,-8.719,1.872),
    (3.061,-8.697,1.687),(5.126,-6.874,2.317),(6.514,-5.354,1.986),
    (7.846,-3.024,1.983),(8.047,-1.377,1.847),(7.653,1.414,1.717),
    (6.691,4.611,1.569),(4.217,7.341,1.437),
    (8.484,9.127,1.231),(9.731,7.961,1.391),
    (-11.419,9.451,2.247),
    (-10.487,-11.144,2.244),(1.596,-12.114,2.356),
    (10.986,-9.427,2.167),(11.886,-5.731,1.837),(13.579,-8.633,2.281),
)
groves = (
    (-6.473,5.349,1.497,'Pine'),(-4.311,6.878,1.181,'Orange'),
    (-3.741,7.324,1.177,'Pine'),(-2.124,8.216,1.416,'Orange'),
    (-7.566,3.576,1.067,'Orange'),(-8.223,2.794,1.474,'Jacaranda'),
    (-7.093,-4.877,1.271,'Orange'),(-9.671,-6.87,1.397,'Jacaranda'),
    (-6.211,-8.651,1.464,'Orange'),(-4.814,-8.943,1.537,'Jacaranda'),
    (-4.487,-9.716,1.239,'Orange'),(-2.619,-10.047,1.391,'Orange'),
    (-1.743,-11.334,1.186,'Jacaranda'),(2.143,-10.863,1.083,'Orange'),
    (3.696,-10.618,1.377,'Jacaranda'),(4.541,-8.112,1.27,'Orange'),
    (5.713,-7.516,1.216,'Orange'),(7.49,-5.011,1.191,'Jacaranda'),
    (8.633,-3.21,1.113,'Orange'),(8.196,.596,1.391,'Pine'),
    (7.997,2.916,1.178,'Orange'),(7.946,5.267,1.314,'Orange'),
    (5.698,6.037,1.096,'Jacaranda'),(3.084,7.423,1.387,'Pine'),
    (1.826,7.921,1.387,'Orange'),(5.717,8.83,1.248,'Orange'),
)


def orange(f,h,rng,kind='Orange',lush=True):
    bloom = kind=='Jacaranda'
    family = 'Orange' if bloom else kind
    span = rng.uniform(.292,.434)*h
    x = rng.uniform(-.067,.073)
    f.tube((.0,.0,-.073),(x,.0,.674*h),.044*h,'Walnut',.026*h,n=6)
    q = f.child(x,.0,.796*h,name='Crown clusters • Málaga')
    q.lump(.0,.0,.0,span*.73,span*.79,span*.813,family+' leaf 1',rng)
    for j in range(13 if lush else 7):
        a = j*2.3999
        z = rng.uniform(.407,.633)-1.113*j/(13 if lush else 7)
        r = span*(.37+.398*cos(z*2.341)+rng.uniform(-.141,.151))
        b = span*rng.uniform(.351,.639)
        p = (r*cos(a),r*sin(a),span*z)
        if j<5:
            q.tube((.0,.0,-.191*h),p,h*.024,'Walnut',.019,n=5)
        mat = family+' leaf %d'%rng.randint(1,4)
        petals = rng.choice(('Lilac bloom','Violet','Lilac')) if bloom else mat
        height = b*rng.uniform(.741,1.262)
        q.spray(*p,b,b,height,petals,rng,close=lush,
                shades=('Violet','Lilac bloom','Lilac') if bloom else None)
        if not lush:
            continue
        for _ in range(8):
            phi = rng.uniform(-.164,.491)*pi
            theta = a+rng.uniform(-1.271,1.246)
            pos = p[0]+b*cos(theta)*cos(phi),p[1]+b*sin(theta)*cos(phi),p[2]+b*sin(phi)
            mat = family+' leaf %d'%rng.randint(0,6)
            leaf(q,pos,.117,.056,theta,rng.uniform(-.113,.114),petals if bloom else mat)
            if bloom and rng.random()<.596:
                q.lump(*pos,.053,.054,.069,rng.choice(('Lilac bloom','Violet')),rng,n=5,bands=2)
            elif kind=='Orange' and rng.random()<.091:
                q.lump(*pos,.023,.023,.024,'Oranges',n=6,bands=2)


def garden(f,rng,w):
    """Limestone troughs spill pink bougainvillea onto the warm pavement."""
    f.box(.0,.0,.107,w,.37,.23,'Gate stone')
    f.box(.0,.0,.229,w+.051,.414,.063,'Pale carving')
    f.box(.0,.0,.264,w-.073,.298,.017,'Walnut')
    q = f.child(z=.309,name='Crown clusters • Málaga')
    for j in range(round(w*7.431)):
        a = rng.uniform(-.473,.473)*w
        d = rng.uniform(-.176,.073)
        r = rng.uniform(.133,.221)
        q.lump(a,d,.0,r,r,r,'Orange leaf %d'%rng.randint(1,4),rng,n=6)
        for k in range(6):
            x = a+r*rng.uniform(-1.,1.)
            z = rng.uniform(-.043,r)
            mat = rng.choice(('Magenta','Bougainvillea','Pink bracts'))
            q.lump(x,d-r*.791,z,.049,.063,.061,mat,rng,n=5,bands=2)
            leaf(q,(x,d,z),.123,.054,rng.uniform(-pi,.0),.142,mat)


def parasol(f,rng,r,cloth):
    h = .269+.14*r
    f.tube((.0,.0,.0),(.0,.0,h+.106),.013,'White paint',.009,n=5)
    f.tube((.0,.0,.044),(.0,.0,.103),.051,'Varnish',.089,n=6)
    for i in range(10):
        a,b = i*pi/5,(i+1)*pi/5
        m = .5*(a+b)
        mat = cloth if i%2 else 'Snow paint'
        u,v = radial(r,a,h),radial(r,b,h)
        f.face([(.0,.0,h+.094),u,v],mat)
        f.face([u,radial(r,a,h-.031),radial(.976*r,m,h-.046),radial(r,b,h-.031),v],mat)
    for i in range(3):
        q = spoke(f,.159,i*2.*pi/3.)
        q.tube((.0,.0,.0),(.0,.0,.071),.023,'Black paint',n=4)
        q.box(.0,.0,.066,.081,.081,.024,'Deck')
        q.box(.0,-.043,.087,.071,.013,.079,'Varnish')
        if rng.random()<.667:
            visitor(q.child(z=.049,turn=179.),rng,.166,True)


def rosette(f):
    """An eight-pointed star in the marble walk leading to the main gate."""
    for k in range(8):
        a = k*pi/4.
        p = radial(.817,a,.049)
        left,right = radial(.486,a-pi/8.,.049),radial(.486,a+pi/8.,.049)
        f.face([(.0,.0,.049),left,p,right],'Teal' if k%2 else 'Marine blue')
        f.face([left,radial(.857,a-pi/8.,.049),p],'White lime')
        f.face([p,radial(.857,a+pi/8.,.049),right],'Pale carving')
    arc(f,((.871,.05),(.803,.05)),.0,2.*pi,48,'Lapis')
    arc(f,((.957,.046),(.874,.046)),.0,2.*pi,48,'White stucco')
    profile(f,((.047,.191),(.054,.191)),'Pale carving',12,closed=True)


def plaza_life():
    rng = Random(1914)
    f = city.child(z=plaza,name='Marble tiles • Puerta Grande')
    # Warm stone promenade with two jointed courses, divided into fan-shaped bays.
    for k in range(4*sides):
        a = sector*k/4.
        b = sector*(k+1)/4.
        arc(f,((8.331,.019),(7.013,.019)),a,b,4,'Travertine' if k%2 else 'Pavement')
        arc(f,((8.393,.027),(8.197,.027)),a,b,3,'Porphyry' if k%2 else 'Mica')
        arc(f,((8.261,.036),(8.234,.036)),a,b,3,'Porcelain')
        arc(f,((7.414,.031),(7.331,.031)),a,b,3,'Sandstone')
        arc(f,((8.196,.026),(7.333,.026)),a,a+.0039,1,'Pale courses')
    paver(f,.0,-9.711,.031,2.761,4.733,'Pale carving')
    for s in (-1,1):
        paver(f,s*1.221,-9.711,.036,.131,4.74,'Porphyry')
    rosette(f.child(d=-9.761))
    # Two paths continue the ceramic line toward the neighbourhood streets.
    for x,w in ((-11.47,.281),(13.764,.344)):
        paver(f,x,-6.476,.012,w,15.961,'Cobble III')
    paver(f,.0,-14.836,.014,57.134,.626,'Cobble III')
    for x in range(-27,28):
        paver(f,x,-14.859,.026,.337,.033,'Pale carving')
    edge = city.child(z=plaza+.021,name='Paseo • naranjos')
    for x,d,h in palm_line:
        q = edge.child(x,d)
        profile(q,((-.031,.276),(.031,.276),(.053,.313),(.073,.313),(.073,.213)),
                'Pale carving',12)
        profile(q,((-.019,.214),(.063,.214)),'Myrtle',12,closed=True)
        palm(q,h,rng)
    for x,d,h,kind in groves:
        orange(edge.child(x,d),h,rng,kind)
    for x,d,a,w in ((-5.823,-9.069,14.,1.637),(-2.411,-8.869,-16.,1.414),
                    (2.437,-9.154,21.,1.784),(5.354,-8.117,-11.,.881),
                    (8.186,-2.311,71.,1.186),(-8.393,.28,84.,1.719),
                    (-2.743,7.638,9.,.953),(3.137,7.894,-2.,1.371),
                    (-1.841,-11.971,3.,1.11)):
        garden(edge.child(x,d,.0,a),rng,w)
    for j in (-7,-5,-3,-1,1,3,5,7):
        a = j*.183
        q = spoke(edge,7.654,a)
        lamp(q,.776,twin=abs(j)==1)
        if abs(j)!=1:
            bench(q.child(.466))
    for x,d,a in ((-2.967,-8.217,-29.),(3.606,-7.893,28.),
                  (5.371,-6.329,43.),(-.74,-11.517,176.)):
        bench(edge.child(x,d,.0,a))
    for x,d in ((-1.593,-9.961),(1.579,-9.961),(-5.486,-7.931),
                (6.74,-6.79),(11.449,-4.177),(-10.737,-6.761)):
        lamp(edge.child(x,d),.953,True)
    for x,d,cloth in ((-6.975,-5.619,'Scarlet'),(-5.924,-6.916,'Sunshade'),
                      (-4.347,-10.463,'Golden ochre'),(-3.536,-10.767,'Scarlet'),
                      (3.413,-7.884,'Teal'),(4.079,-7.569,'Golden ochre'),
                      (6.614,-6.731,'Canary'),(10.939,-3.464,'Sunshade')):
        parasol(edge.child(x,d),rng,.317,cloth)
    # Tiny groups inside the circle, plus a few people talking outside the gate.
    for j in range(49):
        a = rng.uniform(-1.937,1.914)
        if abs(a)<.061:
            continue
        q = spoke(edge,rng.uniform(7.341,7.593),a)
        visitor(q.child(turn=rng.random()*360.),rng)
        if rng.random()<.327:
            visitor(q.child(x=.12,d=.019,turn=rng.random()*360.),rng)
    for x,d in ((-.396,-7.617),(.027,-8.067),(.43,-8.181),(-.744,-9.039),
                (-.196,-9.166),(.929,-9.661),(-.67,-10.194),(.831,-11.394)):
        visitor(edge.child(x,d,.0,rng.random()*360.),rng)


def hill_height(x,d):
    t = -d-22.117+.237*cos(.594*x)+.139*sin(1.381*x)
    if t<.0:
        return plaza+.221*t
    rise = .679+.286*sin(.419*x+.174*d)+.174*cos(.914*x-.538*d)
    return plaza+.123*t+min(1.,.481*t)*rise


rampart = [(-35.314,-30.841),(-26.437,-32.411),(-18.631,-27.837),
           (-12.817,-29.648),(-9.247,-34.867),(-4.667,-31.527),
           (.641,-32.913),(4.724,-28.446),(11.171,-29.718),
           (16.946,-33.451),(31.037,-28.611)]


def merlons(f,w,rng):
    n = max(2,round(w/.614))
    for j in range(n):
        x = ((j+.5)/n-.5)*w
        top = rng.uniform(.186,.273)
        f.box(x,.0,top*.5,w*.519/n,.219,top,'Fortress wall')
        hip(f.child(x,.0,top),w*.561/n,.233,.109,'Sandstone')


def curtain_wall():
    """A zigzag curtain frames the bay from the lower walk of Gibralfaro."""
    crest = 4.133
    rng = Random(1761)
    f = city.child(name='Gibralfaro • adarve')
    for i,((x,d),(u,v)) in enumerate(zip(rampart,rampart[1:])):
        w = hypot(u-x,v-d)
        a = atan2(v-d,u-x)*180./pi
        q = f.child((x+u)*.5,(d+v)*.5,crest,a)
        q.box(.0,.0,-1.647,w+.167,.931,3.294,'Fortress wall')
        q.box(.0,.0,-.014,w+.313,1.047,.097,'Gate stone')
        q.box(.0,.347,.131,w+.099,.211,.331,'Fortress wall')
        q.box(.0,-.381,.074,w+.194,.173,.173,'Sandstone')
        merlons(q.child(d=.347,z=.274),w,rng)
        q.box(.0,-.464,-.349,w+.117,.094,.089,'Old ochre')
        if i%2:
            q.light('Adarve',(.0,-.943,-1.347),3.147,.489,'ffa550',(.0,-.393,-.371))
        for j in range(rng.randint(0,4)):
            visitor(q.child(rng.uniform(-.264,.261)*w,.0,.027,rng.uniform(86.,196.)),rng)
    for i,(x,d) in enumerate(rampart[1:-1]):
        if i not in (2,5,7):
            profile(f.child(x,d),((1.139,.581),(crest+.043,.581)),
                    'Fortress wall',8,closed=True)
            continue
        # Bisect the two adjoining stretches of wall. On a tight bend
        # the walk meets the side of the tower well away from its centre.
        a,b = rampart[i]
        u,v = rampart[i+2]
        before,after = atan2(d-b,x-a),atan2(v-d,u-x)
        heading = .5*(before+after)
        q = f.child(x,d,crest+1.149,heading*180./pi)
        w = 2.317
        q.box(.0,.0,-1.974,w,w,3.931,'Fortress wall')
        q.box(.0,.0,-.011,w+.106,w+.106,.073,'Limestone')
        q.box(.0,.0,-.317,w+.073,w+.073,.057,'Sandstone')
        for j in range(4):
            s = spoke(q,w*.5-.096,j*pi*.5)
            s.box(.0,.0,.094,w,.207,.224,'Fortress wall')
            merlons(s.child(z=.194),w,rng)
            if j%2:
                offset = .5*w*tan((after if j==1 else before)-heading)
                arch(s.child(offset,-.098,-1.114),.371,.476,.171,.071,
                     'Gate stone','Arch shade',pointed=True,n=7)
            else:
                for a in (-.441,.441):
                    panel(s,a,-.101,-.797,.064,.379,'Arch shade')
        q.light('Torreón',(.0,-1.696,-1.736),3.733,.469,'ffcc8a',(.0,.0,-.497))


def hill():
    surface('Tierra parda','ac9843',.873,texture=('534432',(2.7,2.9,5.4),.049))
    def vertex(i,j):
        x,d = (i-61)*.691,-79.473+.597*j
        return city.p(x,d,hill_height(x,d))
    grid_mesh('Castle hill',122,99,vertex,'Tierra parda')
    curtain_wall()
    rng = Random(1931)
    f = city.child(name='Gibralfaro • pinos')
    crown = city.child(name='Crown clusters • Gibralfaro')
    twigs = Random(1920)
    for i in range(795):
        x,d = rng.uniform(-30.91,18.317),rng.uniform(-57.441,-21.717)
        if abs(d-coast(rampart,x))<1.761:
            continue
        z = hill_height(x,d)-.137
        t = f.child(x,d,z)
        if rng.random()<.166:
            r = rng.uniform(.217,1.073)
            t.lump(.0,.0,.0,r,1.237*r,.813*r,
                   rng.choice(('Sandstone','Mica','Ash grey','Granite')),rng,n=6)
            continue
        a = rng.uniform(-.297,.186)
        h = rng.uniform(.639,2.167)
        t.tube((.0,.0,-.16),(a,.0,h),.071,'Walnut',.039,n=5)
        q = crown.child(x+a,d,z+h)
        if rng.random()<.121:
            for k in range(6):
                r = h*(.214-.019*k)
                q.lump(.0,.0,h*(-.317+.164*k),r,r,.329*h,
                       'Cypress leaf %d'%rng.randint(0,4),rng,n=6)
        else:
            b = rng.uniform(.443,.879)
            q.lump(.0,.0,.0,b,.937*b,.697*b,'Pine leaf %d'%rng.randint(0,3),rng,n=6)
            for k in range(8):
                theta = 2.399*k
                r = b*rng.uniform(.314,.734)
                edge = b*(.271+k*.084)
                x0,d0,z0 = edge*cos(theta),edge*sin(theta),b*(.517-k*.091)
                shade = rng.randint(1,5)
                q.spray(x0,d0,z0,r,r,r*.846,'Pine leaf %d'%shade,rng,n=5)
                for _ in range(5):
                    t = theta+twigs.uniform(-1.921,1.893)
                    p = (x0+.803*r*cos(t),d0+.797*r*sin(t),z0+r*twigs.uniform(-.23,.61))
                    leaf(q,p,.641*r,.217*r,t,.249*r,'Pine leaf %d'%(shade+1))
    # A belt of trees softens the transition from city grid to rocky hillside.
    for i in range(53):
        x = -29.41+i*.861+rng.uniform(-.19,.207)
        q = f.child(x,-21.88+rng.uniform(-.197,.191),plaza)
        orange(q,rng.uniform(1.241,2.561),rng,
               rng.choice(('Orange','Orange','Pine','Jacaranda')),False)


def roof_detail(f,w,b,h,step,rise,style,rng):
    """The low blocks behind the square have the same roof scale as the villas."""
    if style=='flat':
        for s in (-1,1):
            f.box(.0,b*.5*s,h+.111,w,.067,.137,'White lime')
            f.box(w*.5*s,.0,h+.111,.067,b,.137,'White lime')
        f.box(w*.289,-b*.257,h+.139,.416,.357,.271,'Limestone')
        f.box(w*.289,-b*.257,h+.284,.489,.419,.067,'Rose clay')
        for j in range(4):
            z = h*(j+1)*.194
            f.box(.0,-.519*b,z,w*.879,.097,.033,'Pale courses')
    else:
        # Match the projecting eaves on the underlying District.house.
        a,t = w*.5+.04*step,b*.5+.044*step
        e = a-min(.86*t,.82*a)
        z = h-.011+.008*step
        f.tube((-e,.0,z+rise+.026),(e,.0,z+rise+.026),.044,'Tile edge',n=5)
        for s in (-1,1):
            for k in (-1,1):
                f.tube((a*s,t*k,z+.024),(e*s,.0,z+rise+.024),.039,'Cotto',n=5)
        n = round(w/.143)
        for j in range(n):
            x = ((j+.5)/n-.5)*2*a
            u = min(1.,(a-abs(x))/(a-e))
            f.tube((x,-t,z+.016),(x,t*(u-1.),z+u*rise+.016),
                   .033,rng.choice(('Terracotta','Dusty tile','Sun-baked clay')),n=4)
    f.box(.0,-.5*b,h-.073,.986*w,.137,.039,'Cream paint')


group('10  •  La Malagueta')
tendidos()
upper_boxes()
roof()
bays()
group('11  •  Paseo de la Farola')
harbour()
paseo()
farola()
headlands()
marina()
group('12  •  Gibralfaro')
districts()
blocks()
plaza_life()
hill()
finish()

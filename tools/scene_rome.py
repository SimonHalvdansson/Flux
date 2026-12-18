"""The Flavian Amphitheatre from the Forum. Run inside landscapes.py."""
from hillside import aim_camera, color, foliage, key, moments

# Look through the broken side into the arena while keeping the surviving
# orders between the time picker and price chart.
setback=24.
angle=23.35*pi/180
aim_camera(xyz(0,-177.193-setback*cos(angle),77.815+setback*sin(angle)),23.35,500+setback)

east, north = xyz(1,0,0), xyz(0,1,0)
cx, cd, rx, rd = .18, .2, 9.57, 7.22
arena_scale = .847
floor = -1.19
bearing = -.618
long_axis = xyz(cos(bearing),sin(bearing),0)
short_axis = xyz(-sin(bearing),cos(bearing),0)
origin = xyz(cx,cd,floor)
# The masonry drawings use different units for elevation and plan.
storey_scale = .671
levels = [0, 3.052, 5.993, 8.853, 12.819]
bays = 34
arc = 2*pi/bays


class Blocks(Batch):
    """Join the stone courses and architectural mouldings into solid meshes."""
    def __init__(self):
        super().__init__([])

    def index(self, mat):
        if mat not in self.palette:
            self.palette.append(mat)
        return self.palette.index(mat)

    def prism(self, front, rear, mat):
        offset, n = len(self.vs), len(front)
        self.vs.extend(front)
        self.vs.extend(rear)
        self.fs.append(tuple(range(offset,offset+n)))
        self.fs.append(tuple(reversed(range(offset+n,offset+2*n))))
        for i in range(n):
            a,b = offset+i,offset+(i+1)%n
            self.fs.append((a,a+n,b+n,b))
        self.ids.extend([self.index(mat)]*(2+n))

    def beam(self, a, b, r, mat, sides=8, end=None):
        normal = (b-a).normalized()
        v = (east if abs(normal.z)>.9 else up).cross(normal).normalized()
        w = normal.cross(v)
        spokes = [v*cos(2*pi*i/sides)+w*sin(2*pi*i/sides) for i in range(sides)]
        self.prism([b+u*(r if end is None else end) for u in spokes],
                   [a+u*r for u in spokes],mat)

    def block(self, p, x, y, z, mat):
        points = [p+(x*i+z*j)*.5 for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.prism([v-y*.5 for v in points],[v+y*.5 for v in points],mat)

    def panel(self, pts, mat):
        self.face(pts,self.index(mat))


def masonry(name, tones, stone_width, stone_height, radial=True):
    """Horizontal coursing around the entire ellipse. Keep the mottling in
    world space so it runs through the joints and across masonry repairs."""
    mat=surface(name,tones[0],.708,texture=(tones[1],(2.76,3.79,5.52),.027))
    graph=mat.node_tree
    def node(kind):
        return graph.nodes.new('ShaderNode'+kind)
    link=graph.links.new
    geometry=node('NewGeometry').outputs['Position']
    split=node('SeparateXYZ')
    link(geometry,split.inputs[0])
    xy=node('CombineXYZ')
    link(split.outputs['Z'],xy.inputs[1])
    if radial:
        coords=[]
        for vector,radius in [(long_axis,rx),(-short_axis,rd)]:
            project=node('VectorMath')
            project.operation='DOT_PRODUCT'
            link(geometry,project.inputs[0])
            project.inputs[1].default_value=vector
            scale=node('Math')
            scale.operation='MULTIPLY_ADD'
            link(project.outputs['Value'],scale.inputs[0])
            scale.inputs[1].default_value=1/radius
            scale.inputs[2].default_value=-vector.dot(origin)/radius
            coords.append(scale.outputs[0])
        angle=node('Math')
        angle.operation='ARCTAN2'
        link(coords[0],angle.inputs[0])
        link(coords[1],angle.inputs[1])
        length=node('Math')
        length.operation='MULTIPLY'
        link(angle.outputs[0],length.inputs[0])
        length.inputs[1].default_value=8.6
        link(length.outputs[0],xy.inputs[0])
    else:
        project=node('VectorMath')
        project.operation='DOT_PRODUCT'
        link(geometry,project.inputs[0])
        project.inputs[1].default_value=east+north
        link(project.outputs['Value'],xy.inputs[0])
    brick=node('TexBrick')
    link(xy.outputs[0],brick.inputs['Vector'])
    for slot,tone in zip(['Color1','Color2','Mortar'],tones):
        brick.inputs[slot].default_value=color(tone)
    for slot,value in [('Scale',1),('Brick Width',stone_width),('Row Height',stone_height),
                       ('Mortar Size',.0087),('Mortar Smooth',.02)]:
        brick.inputs[slot].default_value=value
    bs=graph.nodes['Principled BSDF']
    mix=node('MixRGB')
    mix.inputs[0].default_value=.72
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(brick.outputs['Color'],mix.inputs[2])
    # Rain staining and pockets of darker aggregate break up the courses.
    patina=node('TexNoise')
    link(geometry,patina.inputs['Vector'])
    patina.inputs['Scale'].default_value=2.371
    patina.inputs['Detail'].default_value=5
    patina.inputs['Roughness'].default_value=.716
    stain=node('MapRange')
    link(patina.outputs['Fac'],stain.inputs['Value'])
    stain.inputs['From Min'].default_value=.412
    stain.inputs['From Max'].default_value=.681
    stain.inputs['To Max'].default_value=.78
    tone=node('MixRGB')
    tone.blend_type='MULTIPLY'
    link(stain.outputs[0],tone.inputs[0])
    link(mix.outputs[0],tone.inputs[1])
    tone.inputs[2].default_value=color('aa8061')
    if radial:
        grain=node('VectorMath')
        grain.operation='MULTIPLY'
        grain.inputs[1].default_value=(3.738,3.738,.628)
        link(geometry,grain.inputs[0])
        streaks=node('TexNoise')
        streaks.inputs['Scale'].default_value=1.12
        streaks.inputs['Detail'].default_value=3
        link(grain.outputs[0],streaks.inputs['Vector'])
        shade=node('MapRange')
        shade.inputs['From Min'].default_value=.302
        shade.inputs['From Max'].default_value=.666
        shade.inputs['To Min'].default_value=.572
        shade.inputs['To Max'].default_value=1
        link(streaks.outputs[0],shade.inputs[0])
        overlay=node('MixRGB')
        overlay.blend_type='MULTIPLY'
        overlay.inputs[0].default_value=.823
        link(tone.outputs[0],overlay.inputs[1])
        link(shade.outputs[0],overlay.inputs[2])
        link(overlay.outputs[0],bs.inputs['Base Color'])
    else:
        link(tone.outputs[0],bs.inputs['Base Color'])
    bump=node('Bump')
    bump.invert=True
    bump.inputs['Strength'].default_value=.52
    bump.inputs['Distance'].default_value=.021
    link(graph.nodes['Bump'].outputs[0],bump.inputs['Normal'])
    link(brick.outputs['Fac'],bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])


masonry('Tivoli travertine',('d9c5a6','b8a490','856e58'),.434,.186)
masonry('Tufa',('c29a77','906449','835941'),.416,.154)
masonry('Roman brick',('bf7d52','87492f','c69d78'),.36,.09)
masonry('Buttress brick',('c5956d','a47953','b79574'),.279,.079)
surface('Tibur', 'e1c8a9', texture=('9b795c',(4,6,5),.028))
surface('Cut block', 'c9a88a', texture=('856446',(5,4,5),.032))
surface('Golden stone', 'c39976', texture=('77543c',(4,5,5),.017))
surface('Ochre stain', 'ab8063', texture=('68432f',(4,3,6),.036))
surface('Coffer shadow','493328')
surface('Basalt pavers','928379',texture=('494036',(9,10,4),.038))
# Pale, weathered setts on a diagonal pick up a faint joint pattern across
# the open apron. Reuse the masonry finish but lay the bond in the XY plane.
apron=city_bond(surface('Dusty paving','cabea7',texture=('a28c6b',(7,7,4),.02)),True)
joint=next(n for n in apron.node_tree.nodes if n.type=='TEX_BRICK')
apron.node_tree.links.new(apron.node_tree.nodes.new('ShaderNodeNewGeometry').outputs['Position'],
                          joint.inputs['Vector'])
joint.inputs['Brick Width'].default_value=.466
joint.inputs['Row Height'].default_value=.342
joint.inputs['Mortar Size'].default_value=.011
joint.inputs['Color2'].default_value=color('e5dfd8')
joint.inputs['Mortar'].default_value=color('ac9888')
surface('Arena','c19d68',texture=('8b6640',(2,4,2),.041))
surface('Meadow','b09a52',texture=('535329',(1.31,1.432,1),.158))
surface('Iron railing','3f382e',.471,.448)
surface('Chestnut slats','aa6d38',texture=('693a21',(4,13,8),.021))
surface('Gallery lantern','ffb657',.42,glow=11.3)
surface('Backlit brass','ca9b51',.363,.427)
surface('Weathered paving','c6b49e',texture=('887764',(7,9,5),.034))
surface('Chalk flags','e7d8bd',texture=('9c8d79',(6,8,5),.031))
surface('Lime mortar','aa977b',texture=('6c614e',(16,13,12),.063))
surface('Grey flags','bab4a9',texture=('716860',(9,12,7),.041))
surface('Pearl stone','eddfca',texture=('c6ad93',(6,6,5),.026))
surface('Fracture','d7c29c',texture=('98775d',(6,6,7),.076))
masonry('Laterizio',('b17654','8d573f','c1a583'),.293,.103,False)
masonry('Tufo',('b89873','926740','e1c7a7'),.62,.284,False)


def point(u, q, h):
    """Bay index, outward offset from the perimeter and height above the plaza."""
    plan=long_axis*((rx+q)*sin(u*arc))-short_axis*((rd+q)*cos(u*arc))
    return origin+arena_scale*(plan+up*(h*storey_scale if h>0 else h))


def extrude(batch, shape, q, thickness, mat):
    batch.prism([point(u,q,h) for u,h in shape],
                [point(u,q-thickness,h) for u,h in shape],mat)


def segment(batch, u, v, z, h, q, thickness, mat):
    extrude(batch,[(u,z),(v,z),(v,z+h),(u,z+h)],q,thickness,mat)


def ramp(batch, u, v, z, h, q, thickness, mat, steps=3):
    for i in range(steps):
        segment(batch,u+(v-u)*i/steps,u+(v-u)*(i+1)/steps,z,h,q,thickness,mat)


detail=Blocks()
stones=['Cut block','Tibur','Cut block','Golden stone']


def order(k, storey, q):
    # Tuscan, Ionic and Corinthian half-columns. Base and capital mouldings
    # catch a narrow line of light in front of the recessed archivolts.
    z=levels[storey]
    h=levels[storey+1]-z
    width=.111-.007*storey
    segment(detail,k-width,k+width,z,.188,q+.125,.152,'Cut block')
    a=point(k,q+.058,z+.174)
    b=point(k,q+.058,z+h*.788)
    detail.beam(a,b,.127,'Tibur',12,.105)
    upright=up*storey_scale
    for p,r,size in [(a,.15,.071),(a+upright*.079,.136,.056),(b-upright*.067,.132,.039)]:
        detail.beam(p,p+upright*size,r,'Cut block',12)
    detail.beam(b-upright*.046,b+upright*.077,.124,'Tibur',10,.174)
    segment(detail,k-.118,k+.118,z+h*.788+.062,.079,q+.211,.237,'Tibur')
    if storey:
        for sign in [-1,1]:
            u=k+sign*.077
            detail.beam(point(u,q+.052,z+h*.793),point(u,q+.184,z+h*.793),
                        .057,'Cut block',9)
    if storey==2:
        for sign in [-1,0,1]:
            u=k+sign*.047
            detail.beam(point(u,q+.144,z+h*.744),point(u,q+.194,z+h*.784),
                        .023,'Golden stone',5,.039)


def arch(k, storey, q, depth, host, finish, decorated=False):
    z=levels[storey]
    h=levels[storey+1]-z
    spring=z+.497*h
    rise=h*(.228 if decorated else .217)
    width=.317 if decorated else .302
    center=k+.5
    def curve(t,inset=0):
        return center-(width+inset)*cos(t*pi),spring+(rise+inset*1.702)*sin(t*pi)
    # Full barrel reveals, open at both ends. The masonry above each
    # semicircle is a single concave lintel rather than a stack of wedges.
    segment(host,k,center-width,z,spring-z,q,depth,finish)
    segment(host,center+width,k+1,z,spring-z,q,depth,finish)
    outline=[(k,spring)]+[curve(i/14) for i in range(15)]
    outline.extend([(k+1,spring),(k+1,z+h),(k,z+h)])
    extrude(host,outline,q,depth,finish)
    if decorated:
        for i in range(13):
            a,b=(i+.037)/13,(i+.963)/13
            key=i==6
            w=.106 if key else .083
            extrude(detail,[curve(a),curve(b),curve(b,w),curve(a,w)],
                    q+(.069 if key else .042),.093,'Tibur' if key else choose(stones))
        for side in [-1,1]:
            u=center+side*width
            a,b=sorted([u,u+side*.081])
            segment(detail,a,b,z,.142,q+.062,.094,'Tibur')
            segment(detail,a,b,z+.143,spring-z-.144,q+.036,.068,'Cut block')
            segment(detail,a-.026,b+.026,spring-.05,.086,q+.089,.151,'Tibur')
        order(k,storey,q)
        for i in range(8):
            u=k+rand(.05,.967)
            z0=rand(.14,.826)
            if .15<u-k<.85 and z0<.717: continue
            w=rand(.007,.017)
            segment(detail,u-w,u+w,z+h*z0,rand(.021,.052),q+.012,.013,'Ochre stain')
        # Continuous architrave, frieze and cornice stepping out over the bay.
        for off,size,lift,mat in [(.843,.084,.104,'Tibur'),(.879,.228,.067,'Cut block'),
                                  (.931,.069,.135,'Golden stone'),(.954,.092,.189,'Tibur'),
                                  (.987,.043,.212,'Cut block')]:
            ramp(detail,k,k+1,z+off*h,size,lift,lift+.117,mat)
    else:
        ramp(detail,k,k+1,z+.903*h,.176,q+.083,.126,'Golden stone',2)


def attic(k):
    z=levels[3]
    def crest(u):
        return levels[4]+1.395*sin(u*arc)+.056*cos(2.12*u)-max(0,-4-u)*.202
    panel=Blocks()
    # A row of square beam sockets and alternate rectangular windows.
    h=crest(k)-z
    segment(panel,k,k+1,z,.264,0,.646,'Tivoli travertine')
    for a,b in [(0,.393),(.536,1)]:
        segment(panel,k+a,k+b,z+.264,.218,0,.646,'Tivoli travertine')
    segment(panel,k,k+1,z+.482,.179,0,.646,'Tivoli travertine')
    opening=min(.871,h-.994)
    if k%2:
        segment(panel,k,k+.407,z+.661,opening,0,.624,'Tivoli travertine')
        segment(panel,k+.593,k+1,z+.661,opening,0,.624,'Tivoli travertine')
        segment(detail,k+.396,k+.603,z+.638,.069,.063,.76,'Tibur')
    else:
        segment(panel,k,k+1,z+.661,opening,0,.624,'Tivoli travertine')
    top=[(k,z+.661+opening),(k+1,z+.661+opening),(k+1,crest(k+1)),(k,crest(k))]
    extrude(panel,top,0,.624,'Tivoli travertine')
    segment(detail,k,k+1,z,2.041,-1.142,.193,'Golden stone')
    panel.flush('Velarium attic')
    ramp(detail,k,k+1,z+.487,.057,.064,.166,'Cut block')
    segment(detail,k-.081,k+.081,z+.082,crest(k)-z-.139,.083,.098,'Tibur')
    for i in range(4):
        u=k+(i+.5)/4
        h=crest(u)
        segment(detail,u-.052,u+.052,h-.513,.171,.227,.312,'Cut block')
        segment(detail,u-.031,u+.031,h-.596,.106,.159,.186,'Tibur')
        if i%2:
            segment(detail,u-.036,u+.036,h+.048,.111,.054,.3,'Golden stone')
    for i in range(28):
        u=k+rand(.046,.972)
        dz=.814+.186*int(rand(0,max(1,(crest(u)-z-1.36)/.186)))
        if k%2 and .368<u-k<.631 and dz<1.54: continue
        w=rand(.008,.023)
        segment(detail,u-w,u+w,z+dz,rand(.022,.059),.008,.017,choose(['Coffer shadow','Ochre stain']))
    for offset,height,q in [(-.318,.078,.094),(-.172,.159,.161),(-.026,.088,.201)]:
        a,b=crest(k)+offset,crest(k+1)+offset
        extrude(detail,[(k,a),(k+1,b),(k+1,b+height),(k,a+height)],
                q,q+.656,'Tibur' if offset>-.1 else 'Cut block')


group('09  •  Colosseum')
rng.seed(239)
for storey in range(3):
    end=3-storey
    for k in range(-11,end):
        host=Blocks()
        arch(k,storey,0,.619,host,'Tivoli travertine',True)
        host.flush('Outer arcade')
    order(end,storey,0)
for k in range(-9,0):
    attic(k)

# The lower ring survives around the exposed southeast side. Recessed
# piers, open galleries and the sloping buttress are modelled independently.
for j,k in enumerate([3,2,1,0]):
    z=levels[j]
    h=levels[j+1]-z
    wall=Blocks()
    extrude(wall,[(k-.092,z),(k+.447,z),(k+.103,z+h-.039),(k-.092,z+h-.039)],
            .153,.896,'Buttress brick')
    wall.flush('Valadier buttress')
    extrude(detail,[(k+.433,z),(k+.466,z),(k+.129,z+h),(k+.089,z+h)],
            .193,.981,'Tibur')
    segment(detail,k-.143,k+.494,z,.172,.211,.985,'Cut block')

interior=Blocks()
for k in range(-11,bays-11):
    for j in range(2):
        if 3-j<=k<=9:
            shell=Blocks()
            arch(k,j,-1.31,.457,shell,'Tufa')
            shell.flush('Exposed inner arcade')
        else:
            arch(k,j,-1.31,.457,interior,'Tufa')
    for j in [1,2]:
        if k<4-j:
            ramp(interior,k,k+1,levels[j]-.14,.122,-.53,.894,'Golden stone')
    if k<1:
        ramp(interior,k,k+1,levels[3]-.187,.163,-.567,.881,'Golden stone')
        segment(interior,k,k+.209,levels[2],levels[3]-levels[2],-1.367,.57,'Roman brick')
        segment(interior,k+.209,k+1,levels[2],.772+rand(.016,.562),-1.467,.42,'Tufa')
        ramp(interior,k,k+1,levels[3]-.488,.359,-1.389,.55,'Roman brick')
    segment(interior,k,k+.123,0,levels[1]+.536,-1.206,1.87,'Roman brick')
    segment(interior,k,k+.123,levels[1]+.536,levels[2]-levels[1]-.536,
            -1.206,1.083,'Roman brick')
    arch(k,0,-3.054,.427,interior,'Roman brick')
    segment(interior,k,k+1,levels[1],.405,-3.001,.472,'Tufa')
    # Broken upper enclosure and radial remnants of the gallery vaults.
    if k>=2:
        h=.768+.259*cos(.62*k)+.12*sin(1.359*k)
        z=levels[2]
        segment(interior,k,k+1,z,.144,-1.322,.479,'Tufa')
        for a,b in [(0,.369),(.627,1)]:
            segment(interior,k+a,k+b,z+.144,h-.144,-1.322,.479,'Tufa')
        if h>.61:
            segment(interior,k+.369,k+.627,z+h-.148,.148,-1.322,.479,'Roman brick')
        for j in range(4):
            if rand(0,1)<.31: continue
            segment(interior,k+j*.25,k+(j+1)*.25,z+h,rand(.038,.185),-1.358,.357,
                    choose(['Roman brick','Golden stone','Cut block']))
        segment(interior,k-.046,k+.017,z-.096,h*rand(.326,.681),-1.196,
                rand(.721,1.078),'Roman brick')
        for j in range(9):
            u=k+(j+.5)/9
            if .36<u-k<.625 and h<.61: continue
            segment(interior,u-.048,u+.05,z+h-.041,rand(.061,.183),
                    -1.301-rand(.0,.069),rand(.156,.351),choose(stones))
    segment(interior,k,k+1,levels[1]-.149,.135,-1.82,1.355,'Golden stone')
    # The exposed back of the arena descends in successive concentric rows.
    for j in range(8):
        ramp(interior,k,k+1,2.828-j*.249,.26,-3.391-j*.246,.279,
             'Cut block' if j%3 else 'Golden stone',2)
    segment(interior,k,k+1,-.151,1.242,-5.088,.297,'Roman brick')
    footprint=[xyz(cx,cd,floor-.084),point(k,-5.32,-.084),point(k+1,-5.32,-.084)]
    interior.prism(footprint,[v-up*.078 for v in footprint],'Arena')
    if k%3==0:
        segment(interior,k-.146,k+.146,.193,1.688,-3.838,.882,'Tufa')

group('10  •  Annular galleries')
detail.flush('Travertine orders and mouldings')
interior.flush('Ambulatory and arena wall')
slab(0,0,floor-.268,70.4,23.8,.252,'Dusty paving')
plinth=Blocks()
for k in range(-11,bays-11):
    q=.48 if k<3 else -.834
    for i in range(3):
        ramp(plinth,k,k+1,-.155+i*.053,.056,q-.081*i,.761,'Cut block')
    for j in range(7):
        u=k+j/7
        v=k+(j+1)/7-.006
        segment(plinth,u,v,-.167,.039,q+.25,.244,'Basalt pavers')
    if -10<=k<=9:
        for j in range(3 if k<1 else 2):
            if j>0 and (k+j)%4==1: continue
            face=-.961 if k<3-j else -2.182
            z=levels[j]
            p=point(k+.638,face,z+.592)
            torch=lamp('Ambulatory',p,rand(34,52) if j<2 else 27,.251,'ffb75b')
            for frame,phase in moments:
                if phase=='evening':
                    key(torch.data,'energy',[77,74,51][j],frame)
            plinth.beam(p-up*(.583*storey_scale),p-up*.092,.034,'Iron railing',6)
            plinth.beam(p-up*.094,p+up*.081,.041,'Gallery lantern',8)
            plinth.beam(p+up*.081,p+up*.124,.069,'Iron railing',6)
for k in [-7,-5,-3,-1]:
    lamp('Frieze wash',point(k,1.617,levels[3]+.117),43,1.641,'ffcb94',
         point(k,0,levels[3]+1.395))
for k in [-5.5,-1.5,1.5,5.5]:
    lamp('Facade wash',point(k,1.11,.176),54,.62,'ffcc86',
         point(k,0,1.738))
for k in [-6.51,-4.51,-2.51,-.51]:
    lamp('Attic gallery',point(k,-.557,levels[3]+.824),6.2,.096,'ffad63')
for k in [3.458,5.163,7.014]:
    lamp('Interior uplight',point(k,-.216,levels[2]-.516),6.8,.831,'ffbe75',
         point(k,-1.386,levels[2]+.746))
# Soft graze along the exposed cavea, just enough to read the steps at night.
for k in (10.43,15.81,20.17):
    lamp('Cavea',point(k,-5.975,2.098),22,1.948,'ffbc7e',point(k,-2.112,3.814))
# Soft reflected sunlight from the ochre walls on the east of the piazza.
bounce=lamp('Piazza bounce',xyz(13.87,-5.192,8.43),0,7.118,'ffbd83',xyz(5,-3.23,3.57))
for frame,phase in moments:
    key(bounce.data,'energy',{'dawn':671,'day':153,'evening':1609,'dusk':194}.get(phase,0),frame)
plinth.flush('Basalt curb and footings')


def trail(d):
    return 2.07+2.732*cos(.176*(d+29.14))+.21*sin(.11*d)


# A constant width and equally spaced railings let the camera supply the perspective.
path_radius = .904


def relief(x,d):
    near=max(0,-d-11.9)
    slope=min(1,near*.092)
    back_slope=max(0,d-11.91)
    bank=min(1,max(0,(abs(x-trail(d))-path_radius-.245)*.831))
    return (floor-.159-.207*near+slope*bank*(.31*sin(.42*x-.261*d)+.123*sin(.64*x+.237*d))
            -.313*back_slope+.297*sin(x*.37+d*.174)*min(1,back_slope*.094))


def terrain(x,d,h=0):
    return xyz(x,d,relief(x,d)+h)


group('11  •  Palatine hill')
grid_mesh('Open forum',214,144,lambda i,j:terrain((i-107)*.329,j*.348-61.9),'Meadow')
grid_mesh('Campagna',92,33,lambda i,j:terrain((i-46)*.806,j*.712+11.74),'Arena')


# The ochre blocks and lead cupolas along the skyline retain a softer
# palette than the foreground, without tinting the monument's travertine.
group('10  •  Roman rooftops')
surface('Lead dome','8795a3',.472,.376,('495666',(3,3,4),.006))
surface('Lead rib','aeb2ae',.371,.441)
surface('Drum','ffe6ba',texture=('c2a787',(5,3,2),.012))
surface('Bronze crown','b58b49',.324,.527)
surface('Monastery','d4a06f',texture=('985b3e',(4,6,3),.016))


def haze(mat):
    graph=mat.node_tree
    link=graph.links.new
    axis=graph.nodes.new('ShaderNodeVectorMath')
    axis.operation='DOT_PRODUCT'
    axis.inputs[1].default_value=north
    link(graph.nodes.new('ShaderNodeNewGeometry').outputs['Position'],axis.inputs[0])
    factor=graph.nodes.new('ShaderNodeMapRange')
    factor.interpolation_type='SMOOTHSTEP'
    factor.inputs['From Min'].default_value=4
    factor.inputs['From Max'].default_value=31
    factor.inputs['To Max'].default_value=.581
    link(axis.outputs['Value'],factor.inputs[0])
    mist=graph.nodes.new('ShaderNodeEmission')
    tones={'day':'b2d2ef','evening':'d9a8a1','dusk':'ae7b95','night':'3d4d77','dawn':'e9a990'}
    for f,phase in moments:
        key(mist.inputs['Color'],'default_value',color(tones[phase]),f)
    mix=graph.nodes.new('ShaderNodeMixShader')
    output=graph.nodes.get('Material Output').inputs['Surface']
    link(factor.outputs[0],mix.inputs[0])
    link(output.links[0].from_socket,mix.inputs[1])
    link(mist.outputs[0],mix.inputs[2])
    link(mix.outputs[0],output)


for name in ['Lead dome','Lead rib','Drum','Bronze crown','Monastery','Arena']:
    haze(material(name))
for alias in ['cream','ochre','rose','sandstone','white','terracotta','stone',
              'tile','redtile','joinery','cool','smoke','honey','amber','curtain','brick','bottle']:
    haze(city_material(alias))


def cupola(x,d,r,base):
    # A ribbed double shell with a colonnaded drum, a lantern and a copper finial.
    z=relief(x,d)-.036
    p=xyz(x,d,z+base)
    ornaments=Blocks()
    def at(a,radius,h):
        return p+xyz(radius*cos(a),radius*sin(a),h)*r
    def drum(low,high,radius,m,top=None,n=48):
        ob=rod(p+up*low*r,p+up*high*r,r*radius,m,None if top is None else r*top,n)
        for cap in ob.data.polygons[-2:]:
            cap.use_smooth=False
    slab(x,d,z+base*.5-.338,2.493*r,2.46*r,base+.676,'Monastery',.034*r)
    slab(x,d,z+base,2.537*r,2.5*r,.123*r,'Drum')
    drum(0,.837,.916,'Drum')
    drum(.014,.14,1.058,'Drum')
    drum(.818,.918,1.016,'Drum')
    drum(.934,1.056,.942,'Lead dome')
    drum(.915,.956,1.057,'Lead rib')
    def shell(a,t):
        return at(a,.972*cos(t*1.396),1.032+1.122*sin(t*1.396)+.109*t*t)
    n=16
    grid_mesh('Lead cupola',n*4,18,lambda i,j:shell(i*pi/(2*n),j/18),'Lead dome')
    for i in range(n):
        a=2*pi*i/n
        for j in range(9):
            ornaments.beam(shell(a,j/9),shell(a,(j+1)/9),.029*r,'Lead rib',5)
        for delta in [-.047,.047]:
            ornaments.beam(at(a+delta,.956,.121),at(a+delta,.956,.831),.041*r,'Drum')
        b=a+pi/n
        u,v=xyz(-sin(b),cos(b),0),xyz(cos(b),sin(b),0)
        ornaments.block(at(b,.914,.462),u*r*.169,-v*r*.068,up*r*.463,
                        city_material('smoke' if i%4 else 'honey'))
        ornaments.block(at(b,.946,.727),u*r*.239,-v*r*.112,up*r*.066,'Drum')
    drum(2.24,2.307,.224,'Lead rib')
    drum(2.307,2.573,.119,'Drum',n=16)
    drum(2.536,2.581,.166,'Lead rib',n=16)
    drum(2.572,2.757,.142,'Lead dome',.021,16)
    ornaments.beam(p+up*2.7*r,p+up*3.084*r,.026*r,'Bronze crown')
    tip=p+up*2.977*r
    ornaments.beam(tip-east*r*.116,tip+east*r*.116,.021*r,'Bronze crown')
    if r>.74:
        a=xyz(x,d-1.356*r,z+base*.942)
        ornaments.prism([a-east*1.41*r,a+east*1.41*r,a+up*.41*r],
                        [a-east*1.41*r+north*r,a+east*1.41*r+north*r,a+up*.41*r+north*r],'Drum')
        for i in range(7):
            q=a+east*(i-3)*.394*r
            ornaments.beam(q-up*base*.833,q,.068*r,'Drum')
    ornaments.flush('Lantern and drum')
    if r>.7:
        for a in [-.52,-1.82,-2.68]:
            lamp('Dome uplight',at(a,1.187,.158),9*r*r,.266*r,'ffd396',at(a,.8,1.4))


def campanile(x,d,z,h,w):
    tower=Blocks()
    slab(x,d,z+.36*h,w,w,.72*h,'Monastery',.031)
    def shaft(a,b,r,mat):
        tower.block(xyz(x,d,z+h*(a+b)*.5),east*w*r,north*w*r,up*h*(b-a),mat)
    for t in [.341,.491,.693,.872]:
        shaft(t,t+.017,1.116,'Drum')
    shaft(.782,.881,.496,'Coffer shadow')
    tower.beam(xyz(x,d,z+h*.748),xyz(x,d,z+h*.832),w*.307,'Backlit brass',12,w*.153)
    for i in [-1,1]:
        for j in [-1,1]:
            tower.block(xyz(x+i*w*.396,d+j*w*.396,z+h*.792),east*w*.22,north*w*.22,
                        up*.175*h,'Drum')
        for t in [.543,.62]:
            tower.block(xyz(x+i*w*.214,d-w*.501,z+h*t),east*w*.164,north*.027,up*.046*h,
                        city_material('smoke'))
    shaft(.875,.906,1.023,'Drum')
    tower.beam(xyz(x,d,z+.876*h),xyz(x,d,z+h),w*.716,'Lead dome',4,.037)
    tower.beam(xyz(x,d,z+h-.097),xyz(x,d,z+h+.179),.021,'Bronze crown')
    tower.flush('Bell tower')


rng.seed(10241)
churches=[(7.128,23.717,1.274,2.389),(5.012,25.292,.482,1.932),
          (9.211,25.078,.457,1.829),(-13.321,22.747,.838,1.949),
          (21.73,28.67,.737,1.774),(-5.411,29.44,.397,1.468)]
for church in churches: cupola(*church)
belfries=[(13.744,19.27,5.328,.914),(-17.614,25.711,4.678,.786),(2.111,28.373,3.557,.614)]
for x,d,h,w in belfries:
    z=relief(x,d)
    slab(x,d,z-.31,w,w,.677,'Drum')
    campanile(x,d,z,h,w)


# The roofs terrace down the far side of the piazza. Stone footings take
# up the change in level beneath each three- or four-storey house.
def palazzo(x,d,w,l,h,angle,wall,roof='hip',detail=1):
    z=relief(x,d)
    box(xyz(x,d,z-.491),(w*.997,l*.997,1.01),city_material(wall),.009,angle-yaw)
    city_house(x,d,z,w,l,h,wall,roof,angle,
               roof_mat=choose(['tile','redtile','tile']),roof_h=rand(.338,.612),
               floors=3 if h<2.91 else 4,bays=max(3,round(w/.676)),
               shutters='bottle' if detail else False,balconies=detail>0,dormers=False,
               chimney=rand(0,1)>.61,detail=detail,door=detail>0)


for row,depth in enumerate([31.33,26.97,22.78,18.711,14.474]):
    x=-35.
    while x<34:
        w=rand(2.288,3.864)
        mid=x+w*.5
        x+=w+rand(.109,.474)
        d=depth+rand(-.331,.379)+.281*sin(mid*.381)
        l=rand(1.923,2.642)
        if row>=3 and abs(mid)<(5.116 if row==3 else 8.431): continue
        if any(abs(mid-a)<w*.5+1.241*r and abs(d-b)<l*.5+1.245*r for a,b,r,_ in churches):
            continue
        if any(abs(mid-a)<w*.5+r*.625 and abs(d-b)<l*.5+r*.617 for a,b,_,r in belfries):
            continue
        wall=choose(['cream','ochre','rose','ochre','sandstone','cream'])
        h=rand(1.932,3.088)
        palazzo(mid,d,w,l,h,.184*cos(mid*.296+row)+rand(-.131,.139),wall,
                choose(['hip','hip','hip','gable']),1 if row>=3 else 0)


for x,d,w,l,h,rot in [(-14.97,4,4.89,4.386,3.812,-.261),
                       (14.814,5.727,5.79,4.752,4.514,.216),
                       (17.309,-.434,3.679,4.31,3.411,.22),
                       (-19.871,.814,4.629,4.241,4.171,-.197),
                       (21.641,1.487,4.173,4.184,4.219,.132)]:
    palazzo(x,d,w,l,h,rot,'ochre' if x<0 else 'cream',detail=2)
for hand in (-1,1):
    for i in range(5):
        x=(13.648+i*3.794)*hand
        palazzo(x,9.774-.637*i,3.786,2.814,rand(2.561,3.641),-.169*hand,
                choose(['cream','rose','ochre']),detail=1)
    for x,d in [(25.514,-.764),(29.217,-1.837),(32.912,-2.819)]:
        palazzo(x*hand,d,3.734,3.341,rand(2.518,4.178),-.262*hand,
                choose(['ochre','cream','sandstone']),detail=1)


# Basalt setts and the low iron barrier around the elliptical plaza.
group('11  •  Piazza del Colosseo')
rail=Blocks()
for k in range(-44,92):
    u,v=k/4,(k+1)/4
    for offset in [1.13,1.57]:
        segment(rail,u,v,-.159,.034,offset,.432,choose(
            ['Weathered paving','Grey flags','Grey flags','Basalt pavers']))
    # The two-tone outer paving follows the ellipse through the four entrances.
    for offset,width,mat in [(2.461,.875,'Weathered paving'),(2.579,.108,'Grey flags')]:
        segment(rail,u,v,-.178,.039,offset,width,mat)
    if 7<k<=11 or 75<k<=79 or 41<k<=44 or -27<k<=-24: continue
    rail.beam(point(u,1.298,-.147),point(u,1.298,.373),.021,'Iron railing',6)
    if k in (7,75,41,-27): continue
    for h in [.057,.311]:
        rail.beam(point(u,1.298,h),point(v,1.298,h),.019,'Iron railing',6)
# Join Via Sacra to the opening in the curved barrier with a broad fan
# of limestone. The promenade upstands and cross rails stop at the path.
entry=trail(-11.84)


def approach(a,b):
    start=xyz(entry+(a*2-1)*1.101,-11.849,floor-.091)
    return start.lerp(point(1.75+a*1.25,1.58,-.111),b)


for j in range(8):
    for i in range(6):
        a,b=i/6+.003,(i+1)/6-.003
        u,v=j/8+.002,(j+1)/8-.002
        p=[approach(a,u),approach(b,u),approach(b,v),approach(a,v)]
        mat='Grey flags' if i in (0,5) else ('Weathered paving' if (i+j)%4 else 'Chalk flags')
        rail.prism(p,[q-up*.079 for q in p],mat)
for side in (-1,1):
    for i in range(77):
        x=entry+side*(1.395+.438*i)
        rail.block(xyz(x,-10.552,floor-.138),east*.429,north*.361,up*.042,'Grey flags')
        rail.block(xyz(x,-11.665,floor-.141),east*.434,north*.453,up*.281,'Cut block')
        if i%3==0:
            post=x-side*.19
            rail.beam(xyz(post,-11.59,floor-.093),xyz(post,-11.59,floor+.472),.031,'Iron railing')
            for h in [.136,.392]:
                a=xyz(post,-11.59,floor+h)
                rail.beam(a,a+east*(side*1.314),.024,'Iron railing')
    # A shallow retaining wall wraps the rear gardens and hides their
    # sloping foundations at the edge of the flat piazza.
    for x,d,span,rot in [(4.86,10.66,6.078,0),(9.295,9.821,3.249,-.541)]:
        u=xyz(side*cos(rot),sin(rot),0)
        v=xyz(-sin(rot),side*cos(rot),0)
        p=xyz(side*x,d,floor)
        rail.block(p+up*.068,u*span,v*.526,up*.45,'Cut block')
        rail.block(p+up*.337,u*(span+.063),v*.607,up*.108,'Pearl stone')
for x,d,rot in [(-14.056,-4.557,-.193),(-11.783,-2.327,-.812),
                (14.283,-7.735,.172),(11.456,-7.217,.516)]:
    # A seat is about two visitors long. Bring the chairs, arms and
    # backboards into the same scale as the little figures at the gate.
    u=xyz(cos(rot),sin(rot),0)*.603
    v=xyz(-sin(rot),cos(rot),0)*.603
    z=up*.603
    p=xyz(x,d,floor-.142)
    for off in (-.603,.603):
        a=p+u*off
        rail.block(a+z*.157,u*.083,v*.251,z*.321,'Iron railing')
        rail.block(a+z*.292,u*.074,v*.532,z*.074,'Iron railing')
        rail.beam(a+z*.271+v*.188,a+z*.713+v*.281,.025,'Iron railing',6)
    for j in range(6):
        rail.block(p+z*.341+v*(j-2.5)*.079,u*1.706,v*.063,z*.043,'Chestnut slats')
    for j in range(3):
        rail.block(p+z*(.51+j*.089)+v*(.206+j*.017),u*1.706,v*.032,z*.074,'Chestnut slats')
rail.flush('Iron, basalt and park benches')
for x,d,h in [(-12.136,-6.329,1.989),(12.211,-8.311,2.064),(-16.048,-7.769,2.488),
              (16.577,-6.62,2.326),(-20.334,-8.049,2.415),(20.314,-7.663,2.281),
              (-9.841,.974,2.319),(9.813,-2.242,2.392),(-6.986,-9.116,1.982),(6.941,-9.316,1.915)]:
    city_lamp(x,d,floor-.132,.766*h,power=11)

# At the gate, along the iron barrier and between the old palazzi.
# Leave the arches clear so their lights still read at phone size.
from civic import strollers
apron_z=floor-.141
clothes=('75534f','824237','3b5877','454136','ece0c7','629b99','b84c32','e69837')
guests=[(x,d,apron_z,n) for x,d,n in (
        (-8.694,-7.717,2),(-8.426,-8.497,1),
        (-4.086,-9.384,2),(.982,-9.219,1),
        (4.682,-9.137,2),(5.379,-8.787,1),
        (9.829,-6.297,2),(13.784,-3.163,1),
        (-13.375,-.038,1),(-16.152,-3.682,2),(11.266,3.162,2))]
for a,b in ((.224,.36),(.433,.431),(.74,.908)):
    p=approach(a,b)
    guests.append((p.dot(east),p.dot(north),p.z,1))
strollers('Piazza • visitatori',722,guests,clothes,.503)

# A cast iron drinking fountain, the curved brass spout falling over a grate.
fountain=Blocks()
p=xyz(-8.62,-8.96,apron_z)
fountain.beam(p,p+up*.053,.148,'Basalt pavers',12)
fountain.beam(p+up*.04,p+up*.378,.077,'Iron railing',10,.062)
fountain.beam(p+up*.36,p+up*.401,.087,'Iron railing',10,.047)
a=p+up*.304
b=a+east*.112
c=b+east*.035-up*.069
fountain.beam(a,b,.026,'Backlit brass')
fountain.beam(b,c,.023,'Backlit brass')
fountain.block(p+east*.178+up*.015,east*.188,north*.188,up*.031,'Basalt pavers')
fountain.flush('Piazza • nasone')

# Two canvas parasols shelter the little pavement café at the palazzo.
surface('Tuscan canvas','b94d37',texture=('88382b',(6,7,5),.014))
surface('Canvas lining','ead9ba',texture=('c7b394',(4,6,5),.014))
tables=Blocks()
for i,(x,d) in enumerate([(-14.481,-1.311),(-16.221,-.718)]):
    p=xyz(x,d,apron_z)
    tables.beam(p,p+up*1.04,.016,'Chestnut slats',6)
    tables.beam(p+up*.201,p+up*.241,.194,'Canvas lining',12)
    tables.beam(p,p+up*.071,.123,'Basalt pavers',9)
    for j in range(12):
        a=.333*i+j*pi/6
        v=east*cos(a)+north*sin(a)
        w=east*cos(a+pi/6)+north*sin(a+pi/6)
        finish='Tuscan canvas' if (j+i)%2 else 'Canvas lining'
        f=p+up*.795+v*.615
        g=p+up*.795+w*.615
        tables.panel([p+up*1.041,f,g],finish)
        tables.panel([f,f-up*.071,g-up*.071,g],finish)
    for j in range(3):
        a=.69*i+j*2*pi/3
        v=east*cos(a)+north*sin(a)
        w=north*cos(a)-east*sin(a)
        foot=p+v*.319
        tables.beam(foot,foot+up*.146,.027,'Iron railing',5)
        tables.block(foot+up*.139,v*.159,w*.177,up*.028,'Chestnut slats')
        tables.block(foot+v*.079+up*.215,v*.025,w*.179,up*.137,'Chestnut slats')
tables.flush('Palazzo • caffè')


group('11  •  Via Sacra')
flags=Blocks()
rng.seed(14012)
def walk(u,d,z):
    return terrain(trail(d)+u*path_radius,d,z)


def paving(a,b,c,d,h,mat):
    # Clipped corners and a shaved rim leave a thin irregular joint.
    s,t=(b-a)*rand(.034,.157),(d-c)*rand(.055,.183)
    loop=[(a+s,c),(b-s*.7,c),(b,c+t),(b,d-t*.71),(b-s*.73,d),
          (a+s,d),(a,d-t),(a,c+t*.707)]
    edge=[walk(u,v,h-.034) for u,v in loop]
    center=walk((a+b)/2,(c+d)/2,h-.034)
    top=[p.lerp(center,.068)+up*.034 for p in edge]
    flags.prism(edge,[v-up*.119 for v in edge],mat)
    flags.panel(top,mat)
    for i in range(8):
        flags.panel([edge[i-1],edge[i],top[i],top[i-1]],mat)


grid_mesh('Road bed',10,263,lambda i,j:walk(-1.057+i*.2114,-11.837-.187*j,.036),'Lime mortar')
d=-11.803
while d>-60:
    length=rand(.329,.517)
    a=-1
    while a<.999:
        b=min(1,a+rand(.244,.583))
        if 1-b<.223: b=1
        paving(a+.007,b-.007,d-length+.01,d-.01,rand(.064,.103),
               choose(['Weathered paving','Chalk flags','Chalk flags','Grey flags']))
        a=b
    d-=length
for side in [-1,1]:
    d=-11.86
    while d>-60:
        length=rand(.379,.841)
        e=.193/path_radius
        a,b=sorted([side,side*(1+e)])
        paving(a,b,d-length+.009,d-.009,rand(.138,.161),'Cut block')
        d-=length
flags.flush('Hand-laid limestone paving')

# Three walkers follow the sweep of the Via Sacra across the excavations.
via=[]
for u,d in [(-.17,-15.231),(.35,-15.037),(.06,-29.416)]:
    x=trail(d)+u*path_radius
    via.append((x,d,relief(x,d)+.082,1))
strollers('Forum • Via Sacra',814,via,clothes,.49)


def verge(side,d,h):
    return terrain(trail(d)+side*(path_radius+.284),d,h)


crosses=Blocks()
for side in (-1,1):
    for k in range(30):
        d=-12.12-1.627*k
        a=verge(side,d,-.091)
        b=verge(side,d,.676)
        crosses.beam(a,b,.042,'Iron railing',4)
        crosses.beam(b,b+up*.044,.063,'Golden stone',4)
        if k%4==1:
            eye=b-up*.147
            crosses.beam(eye-up*.048,eye+up*.057,.051,'Gallery lantern',6)
            lamp('Walkway',eye-east*side*.146,9,.233,'ffb961',eye-east*side-up*.53)
        if k:
            crosses.beam(prev_b-up*.097,b-up*.097,.036,'Iron railing',5)
            crosses.beam(prev_b-up*.151,a+up*.158,.021,'Iron railing',4)
            crosses.beam(prev_a+up*.158,b-up*.151,.021,'Iron railing',4)
        prev_a,prev_b=a,b
crosses.flush('Forum guardrail')


def remains(x,d,turn,n,w,h,depth):
    # A discontinuous wall of Roman concrete faced in thin bricks. Successive
    # patches of exposed rubble have their own setbacks, spalls and sockets.
    u=xyz(cos(turn),sin(turn),0)
    v=xyz(-sin(turn),cos(turn),0)
    p=terrain(x,d)
    work=Blocks()
    for i in range(n):
        a=(i-(n-1)*.5)*w
        base=terrain(x+a*cos(turn),d+a*sin(turn),-.316)
        high=h*rand(.68,1.04)
        top=p+u*a+up*high
        if top.z<base.z+.448:
            top.z=base.z+.511
        width=w-rand(.004,.029)
        wall=depth*rand(.86,1.058)
        work.block(base.lerp(top,.5),u*width,v*wall,top-base,'Laterizio')
        if i%3==0:
            work.block(base.lerp(top,.273)-v*wall*.157,u*(width*.717),v*wall*.892,
                       (top-base)*.568,'Tufo')
        for setback in [-.3,0,.3]:
            block_h=rand(.079,.287)
            offset=rand(-.086,.086)
            work.block(top+u*width*setback+v*offset+up*block_h*.423,
                       u*width*rand(.209,.36),v*wall*rand(.66,.916),up*block_h,
                       choose(['Fracture','Golden stone','Cut block','Laterizio']))
        # A few headers jut from the exposed brick shell. Mortar and scraps
        # of facing stone hide the sharp edge where intact masonry ends.
        for j in range(7):
            t=rand(-.467,.467)
            q=top+u*width*t-v*(.452*wall+rand(0,.113))
            small=rand(.128,.312)
            work.block(q-up*rand(-.076,.267),u*small,v*.128,up*rand(.07,.137),
                       choose(['Fracture','Golden stone','Laterizio','Ochre stain']))
        for j in range(6):
            q=base+u*rand(-.514,.491)*width-v*(wall*.486+rand(0,.28))+up*.282
            size=rand(.136,.411)
            work.block(q,u*size,v*size*.78,up*size*.624,choose(stones))
        for j in range(2 if top.z>base.z+1.055 else 1):
            q=top-v*wall*.505+u*rand(-.3,.3)*width-up*(.269+j*.438)
            work.block(q,u*.122,v*.029,up*.139,'Coffer shadow')
    work.flush('Brick-faced Roman concrete')


rng.seed(68411)
ruins = [(-8.031,-17.53,-.246,6,1.318,1.378,1.292),
         (-7.256,-23.316,-.272,8,1.214,1.753,1.126),
         (-1.226,-26.281,-.197,4,1.308,1.094,1.147),
         (-4.481,-30.84,.234,2,1.167,1.18,1.637),
         (-3.632,-35.994,-.339,2,.883,1.4,1.573),
         (6.971,-19.221,.179,5,.941,1.082,1.286),
         (10.727,-22.926,.342,5,1.449,1.383,1.417),
         (9.89,-39.072,-.117,4,1.728,1.573,2.08),
         (8.338,-47.638,-.471,8,1.117,1.213,1.293),
         (-14.492,-32.413,.271,4,1.454,1.526,1.681),
         (-14.681,-48.619,-.316,6,1.183,2.223,1.913),
         (-19.744,-24.051,-.193,5,1.224,1.342,1.211),
         (19.823,-17.713,.278,5,1.231,1.14,1.078),
         (21.317,-31.831,-.321,4,1.378,1.792,1.078)]
for wall in ruins:
    remains(*wall)


def fragment(x,d,h,r,broken=False):
    # Entasis and the flutes are geometry, with a ragged fracture on top
    # of the smaller surviving drums. The base is turned on the same axis.
    p=terrain(x,d,-.093)
    def band(bottom,height,radius,mat='Pearl stone',taper=None):
        ob=rod(p+up*bottom,p+up*(bottom+height),radius,mat,taper,40)
        for cap in ob.data.polygons[-2:]:
            cap.use_smooth=False
    box(p+up*r*.22,(3.164*r,3.164*r,r*.779),'Cut block',.044,-yaw-.355)
    box(p+up*r*.792,(2.89*r,2.89*r,r*.39),'Fracture',.033,-yaw-.355)
    band(r*.97,r*.219,r*1.423)
    band(r*1.18,r*.231,r*1.35,'Tibur',1.116*r)
    band(r*1.387,r*.124,r*1.2,'Fracture')
    band(r*1.484,r*.156,r*1.132)
    shaft=h-r*(1.76 if broken else 2.681)
    def flute(i,j):
        a,t=i*pi/60,j/9
        rad=r*(1-.183*t+.037*sin(t*pi))*(.978+.039*cos(20*a))
        spall=(.153*cos(3*a)+.083*sin(7*a))*r*t**9 if broken else 0
        return p+xyz(cos(a)*rad,sin(a)*rad,1.63*r+t*shaft+spall)
    grid_mesh('Fluted shaft',120,9,flute,'Pearl stone')
    if h>3.98:
        lamp('Archaeological floodlight',p+xyz(-2.514*r,-3.437*r,1.941*r),69*r,
             1.682*r,'ffc188',p+up*h*.546)
    if broken:
        mesh('Exposed marble',[flute(i,9) for i in range(120)],[tuple(range(120))],'Fracture')
    else:
        band(h-1.108*r,.134*r,.927*r,'Cut block')
        band(h-.975*r,.642*r,.851*r,'Tibur',1.202*r)
        band(h-.356*r,.157*r,1.274*r,'Cut block')
        box(p+up*(h-.092*r),(r*2.669,r*2.669,.218*r),'Fracture',.041,-yaw-.355)
        reliefs=Blocks()
        for j in range(12):
            a=j*pi/6
            v=xyz(cos(a),sin(a),0)
            a0=p+up*(h-1.012*r)+v*.806*r
            a1=p+up*(h-.453*r)+v*1.16*r
            reliefs.beam(a0,a1,.083*r,'Pearl stone',6,.178*r)
            reliefs.beam(a1,a1+v*.163*r,.172*r,'Tibur',8)
        reliefs.flush('Acanthus')


columns = [
    (-8.271,-38.78,6.488,.559), (-6.813,-31.247,5.393,.471),
    (-5.12,-44.974,1.761,.577,True), (-12.612,-24.12,2.796,.425,True),
    (13.16,-29.842,4.737,.637,True), (15.714,-28.19,6.236,.529),
    (-19.014,-29.222,3.248,.571,True),
]
for column in columns:
    fragment(*column)

# Isolated fragments in the grass have lost their dressed corners and
# settled at different inclinations. Keep their bases below the ground.
rubble=Blocks()
rng.seed(3911)
for x,d,w,l in [(-7.467,-36.617,1.523,1.798),(-4.431,-42.941,1.721,2.087),
                (-6.116,-29.944,2.237,1.516),(-2.613,-34.668,.918,1.886),
                (6.276,-44.637,2.426,1.887),(8.38,-23.32,2.723,1.796),
                (12.572,-30.936,1.883,2.484),(-11.762,-24.402,1.441,3.533)]:
    for i in range(28):
        a=i*2.4
        reach=rand(.116,.989)
        q=x+reach*w*cos(a)
        t=d+reach*l*sin(a)
        p=terrain(q,t)
        r=rand(.143,.419)*(1.238-.572*reach)
        h=r*rand(.393,1.104)
        ring,base=[],[]
        for u,v in [(-.89,-.74),(.627,-.737),(1,-.261),(.941,.517),
                    (.462,.711),(-.713,.68),(-1,.334)]:
            term=xyz(u,v,0)*r
            ring.append(p+term*rand(.714,1.057)+up*h*rand(.513,1.168))
            base.append(p+term-up*.166)
        rubble.prism(ring,base,choose(['Golden stone','Ochre stain','Fracture','Tufo']))
rubble.flush('Collapsed masonry')
for x,d in [(8.517,-39.272),(-4.814,-24.291),(7.743,-48.927)]:
    lamp('Excavations',terrain(x-.887,d-2.613,1.817),36,1.791,'ffc98d',terrain(x,d,.631))


# Pinus pinea branches open into broad tables above the roofs. The smaller
# cypresses, olive trees and clumps of myrtle occupy the gaps in the ruins.
group('11  •  Garden of the Forum')
surface('Pine bark','785037',texture=('422f25',(8,7,1.47),.051))
surface('Pine shade','65752d',texture=('2b3b1e',(5,7,6),.086))
surface('Pine tips','899139',texture=('36461a',(6,7,7),.103))
surface('Cypress green','596131',texture=('1e311c',(6,6,5),.089))
surface('Olea','819363',texture=('41492b',(7,6,8),.104))
surface('Myrtle','7c8b36',texture=('343f1b',(7,7,6),.127))
surface('Crown','76864a',texture=('223824',(4,7,4),.103))
haze(material('Crown'))
boughs=Blocks()
# Keep fine interior branches in the crown layer so a change of angle
# cannot draw a naked fork in front of its own leaves.
twigs=Blocks()
outer_crown=[]
verdure=Batch(['Pine shade','Pine tips','Cypress green','Olea','Myrtle','Crown'])
sprays=Batch([foliage('Roman leaf '+s,s) for s in (
    '536329','8e9c3c','adb85d','47532e','a4b281','728554','3c4f23','263718')])

# Keep the distant stone pines in the same warm haze as the rooftops.
for m in ['Pine shade','Pine tips','Pine bark','Cypress green',*sprays.palette]:
    haze(material(m))


def foliage_clump(p,w,h,tone,tufts=0,needles=False):
    # Linked lobes make the darker canopy behind the fine, sunlit edges.
    n,m=8,4
    base=len(verdure.vs)
    start=len(verdure.fs)
    verdure.vs.append(p-up*h)
    phi=rand(0,2*pi)
    for j in range(1,m):
        t=(j/m-.5)*pi
        for i in range(n):
            a=2*pi*i/n
            rough=rand(.874,1.124)+.18*cos(3*a+2.1*t+phi)
            verdure.vs.append(p+xyz(w*cos(t)*cos(a),w*cos(t)*sin(a),h*sin(t))*rough)
            q=base+1+(j-1)*n+i
            r=base+1+(j-1)*n+(i+1)%n
            verdure.fs.append((base,r,q) if j==1 else (q-n,r-n,r,q))
            verdure.ids.append(tone)
    top=len(verdure.vs)
    verdure.vs.append(p+up*h)
    for i in range(n):
        verdure.fs.append((top-n+i,top-n+(i+1)%n,top))
        verdure.ids.append(tone)
    if needles or tone==5:
        # Sample the actual surface to attach every fan to the pine crown.
        # Isolate this detail from the placement of later trees and ruins.
        state=rng.getstate()
        count=17 if tone==5 else min(182,round(287*w))
        for _ in range(count):
            face=verdure.fs[rng.randrange(start,len(verdure.fs))]
            a,b,c=(verdure.vs[i] for i in (face[0],face[1],face[-1]))
            root=a.lerp(b.lerp(c,rand(0,1)),sqrt(rand(0,1)))
            v=(root-p).normalized()
            tangent=v.cross(up).normalized()
            shade=choose([0,0,1,1,6] if v.z>-.16 else [0,0,6,7])
            length=rand(.129,.254)*max(w,.322)
            stem=(v+up*.38).normalized()
            if tone==5:
                # Broader, muted sprays on the small planes among the houses.
                shoot=root+stem*(.37*w)
                edge=tangent*(.197*w)
                mid=root.lerp(shoot,.51)+up*(.077*w)
                sprays.face([root,mid+edge,shoot,mid-edge],choose([0,1,3,5,6]))
                continue
            for angle in (-.36,0,.36):
                direction=stem+tangent*(angle+rand(-.18,.18))+up*rand(-.09,.28)
                tip=root+direction*length
                side=direction.cross(north-up*.17).normalized()*(.158*length)
                sprays.face([root+side,tip,root-side],shade)
        rng.setstate(state)
    for _ in range(tufts):
        a=rand(0,2*pi)
        slope=rand(-.92,1)
        spread=w*sqrt(1-slope*slope)*rand(.854,1.171)
        root=p+xyz(spread*cos(a),spread*sin(a),h*slope)*.911
        size=w*rand(.119,.279)*(.578 if tone==2 else 1)
        shade=choose([6,7,7,0] if tone==2 else [3,5,5,4] if tone==3 else [0,0,6,1,1,2])
        for u in [a-.826,a,a+.613]:
            direction=xyz(cos(u),sin(u),slope+rand(-.18,.73)).normalized()
            head=root+direction*size
            side=direction.cross(north-up*.17).normalized()*size*.162
            if u==a:
                mid=root.lerp(head,.414)+up*.126*size
                sprays.face([root,mid+side,head,mid-side],shade)
            else:
                sprays.face([root+side,head,root-side],shade)


def trunk_curve(points,r,tip):
    # Sweep one textured bark surface through the major forks. Transport
    # the ring tangent along the centreline to keep the grain continuous.
    path=[points[0]*2-points[1],*points,points[-1]*2-points[-2]]
    count=4*(len(points)-1)
    def at(t):
        i=min(count//4-1,max(0,int(t)))
        t-=i
        p,a,b,q=path[i:i+4]
        return a+.5*t*((b-p)+t*((2*p-5*a+4*b-q)+t*(3*(a-b)-p+q)))
    u=north
    rings=[]
    for i in range(count+1):
        t=i*.25
        z=(at(t+.012)-at(t-.012)).normalized()
        u=(u-z*u.dot(z)).normalized()
        v=z.cross(u)
        radius=r+(tip-r)*(i/count)
        rings.append((at(t),radius*u,radius*v))
    def bark(i,j):
        p,u,v=rings[j]
        a=pi*i*.2
        twist=.06*sin(3*a+.41*j)+.053*cos(6*a)
        return p+(u*cos(a)+v*sin(a))*(1+twist)
    grid_mesh('Twisting trunk',10,count,bark,'Pine bark')


def branch(points,r,tip,layer=boughs):
    if layer is boughs and len(points)>=3 and r>.066:
        trunk_curve(points,r,tip)
        return
    for j,(a,b) in enumerate(zip(points,points[1:])):
        root=r+(tip-r)*j/(len(points)-1)
        top=r+(tip-r)*(j+1)/(len(points)-1)
        tangent=(b-a).normalized()
        layer.beam(a-tangent*root*.386,b+tangent*top*.386,root,'Pine bark',8,top)


def umbrella(x,d,h,r,lean,hero=False):
    p=terrain(x,d,-.14)
    heel=p+xyz(-.074*lean,.086,h*.097)
    knee=p+xyz(.151*lean,.218,h*.268)
    trunk=p+xyz(.232*lean+.107,-.024,h*.419)
    shoulder=p+xyz(.477*lean,-.16,h*.54)
    fork=p+xyz(.551*lean,.276,h*.635)
    branch([p,heel,knee,trunk,shoulder,fork],h*.028,h*.012)
    for j in range(5):
        toe=p+xyz(.057*cos(j*1.257),.057*sin(j*1.257),-.006)*h
        branch([p.lerp(heel,.572),toe],.016*h,.003*h)
    canopy=p+xyz(lean,-.146,h*.883)
    def crest(point):
        if not hero: return point
        u=(point-canopy).dot(east)/r
        return point-up*r*(.116*u+.054*u*u)
    for j in range(6):
        a=j*pi/3+rand(-.185,.217)
        v=xyz(cos(a),sin(a),0)
        side=xyz(-sin(a),cos(a),0)
        root=[fork,shoulder,fork,shoulder,trunk,fork][j]
        joint=canopy+v*.462*r-up*rand(.303,.493)*r
        elbow=root.lerp(joint,.533)+side*rand(-.118,.131)*r-v*.081*r
        if hero and h>12 and j==0:
            # The eastern bough reaches out over the wall before turning up.
            joint+=v*.196*r-up*.12*r
            elbow+=v*.234*r-up*.093*r
        branch([root,elbow,joint],h*rand(.011,.016),h*.006)
        for k in range(3):
            shift=[-.283,.271,.045][k]
            span=rand(.714,.871) if k<2 else rand(.087,.48)
            rise=rand(.112,.219)-.248*span
            end=crest(canopy+r*(v*span+side*shift+up*rise))
            origin=elbow.lerp(joint,rand(.248,1))
            wrist=origin.lerp(end,.497)+side*rand(-.14,.14)*r+v*.081*r
            knuckle=wrist.lerp(end,.56)+v*.098*r-up*r*.041
            branch([origin,wrist,knuckle,end],h*.007,h*.0018,twigs)
            for _ in range(5 if hero else 3):
                tip=end+r*(v*rand(-.161,.129)+side*rand(-.168,.19)+up*rand(-.094,.108))
                branch([wrist.lerp(knuckle,.716),tip],h*.0028,h*.0008,twigs)
                w=rand(.114,.189)*r
                h_tip=rand(.084,.127)*r
                foliage_clump(tip,w,h_tip,choose([0,0,1]),61 if hero else 13,needles=True)
                if hero and h>12 and span>.6:
                    outer_crown.append((tip,w,h_tip))
    if hero:
        # Outside each main scaffold, fine fans of twigs bear the outer
        # sprays. They extend the silhouette without another heavy bough.
        for i in range(13):
            a=i*2.39996
            v=xyz(cos(a),sin(a),0)
            side=xyz(-sin(a),cos(a),0)
            reach=r*rand(.667,1.104)
            root=fork if i%3 else shoulder
            join=root.lerp(canopy,.637)+v*reach*.412+side*rand(-.137,.181)*r
            wrist=crest(canopy+v*reach*.786-up*rand(.258,.279)*r)
            branch([root,join,wrist],.0034*h,.0012*h)
            for _ in range(5):
                tip=crest(canopy+v*reach+side*rand(-.176,.174)*r-up*rand(.042,.154)*r)
                joint=wrist.lerp(tip,.504)-up*.034*r+side*.027*r
                branch([wrist,joint,tip],h*.0021,.00076*h,twigs)
                w=rand(.062,.146)*r
                foliage_clump(tip,w,w*rand(.491,.917),choose([0,1]),31,needles=True)
                if hero and h>12:
                    outer_crown.append((tip,w,w*.7))


def cypress(x,d,h):
    p=terrain(x,d,-.117)
    axis=xyz(rand(-.023,.025),rand(-.022,.024),1)
    root=p+axis*h*.158
    boughs.beam(p,root,h*.021,'Pine bark',7,h*.019)
    twigs.beam(root,p+axis*h*.913,h*.019,'Pine bark',6,h*.006)
    breadth=h*rand(.069,.094)
    for i in range(21):
        t=i/20
        q=p+axis*(.136+.817*t)*h+east*h*.017*sin(t*4.27)
        w=breadth*(1.031-.726*t)*rand(.84,1.12)
        foliage_clump(q,w,min(.106*h,h*(.162-t*.106)),2,24 if d<0 else 6)


def olive(x,d,h,spread=1):
    p=terrain(x,d,-.086)
    root=p+xyz(-.041,0,.182)*h
    fork=p+xyz(.033,0,.311)*h
    branch([p,root,fork],h*.049,h*.023)
    for i in range(9):
        a=i*2.4
        v=xyz(cos(a),sin(a),0)
        seed=root.lerp(fork,rand(.0,.923))
        q=p+h*(v*rand(.132,.367)*spread+up*rand(.539,.889))
        elbow=seed.lerp(q,.436)+v*h*.067
        mid=elbow.lerp(q,.518)+xyz(.027,.031,0)*h
        branch([seed,elbow],.016*h,.011*h)
        branch([elbow,mid,q],.011*h,.002*h,twigs)
        for k in range(6):
            m=q+xyz(rand(-.138,.13),rand(-.127,.124),rand(-.094,.087))*h
            branch([mid,m],.006*h,.002*h,twigs)
            w=h*rand(.064,.115)
            foliage_clump(m,w,w*.924,3,22)


rng.seed(194)
umbrella(-12.131,-2.094,10.159,3.288,1.243,True)
umbrella(-10.784,-27.219,5.893,2.866,.663,True)
umbrella(14.37,-6.131,7.611,3.248,.763,True)
umbrella(3.847,20.917,4.637,1.432,.383)
umbrella(11.968,20.816,3.974,1.283,-.097)
umbrella(-7.914,16.811,4.126,1.514,-.248)
for x,d,h in [(9.416,-27.881,7.402),(7.697,-29.022,6.716),(6.624,-32.887,6.239),
              (7.557,-33.812,4.228),(-5.783,-19.497,4.175),(-14.638,-19.446,6.846),
              (11.282,-5.811,5.863),(-10.73,-2.726,4.41),(-11.691,-1.797,5.721),
              (5.12,20.119,3.616),(4.611,19.841,3.125),(-15.381,20.816,3.717)]:
    cypress(x,d,h)
for x,d,h in [(-2.047,-20.613,3.119),(9.31,-41.627,5.332),(-12.311,-41.054,4.167),
              (-16.273,-28.686,4.363),(14.716,-18.474,3.635),(-10.378,-9.568,3.319)]:
    olive(x,d,h)

# Small stands on the roof terraces sit on separate levels. Keep each
# group of stems with its canopy as the rows separate with eye position.
garden_stems = Blocks()
for d0,h0 in [(12.334,3.196),(16.764,3.717),(24.915,3.155),(29.196,3.013)]:
    for i in range(28):
        x=rand(-18.177,18.127)
        if (5.251<x<9.176 and d0>15) or (d0<13 and abs(x)<1.86): continue
        d=d0+rand(-.962,.765)
        h=h0*rand(.662,1.147)
        p=terrain(x,d)
        garden_stems.beam(p,p+up*h*.738,h*.024,'Pine bark',5)
        for j in range(12):
            a=j*2.4
            w=h*rand(.079,.157)
            reach=.093 if j>8 else .166
            q=p+xyz(reach*cos(a),reach*sin(a),rand(.514,.839)+(.123 if j>8 else 0))*h
            foliage_clump(q,w,w*rand(.816,1.231),5)


garden_stems.flush('Garden trunks')


def shrub(x,d,r,loose=False):
    # A clump buried in a ruin bakes almost black. Its crown and the wall
    # have different depths and separate as the viewer passes the ruin.
    reach = 1.44*r + .17
    for wx,wd,turn,n,w,_,depth in ruins:
        dx,dd = x-wx,d-wd
        if (abs(dx*cos(turn)+dd*sin(turn)) < n*w*.5+reach and
                abs(dd*cos(turn)-dx*sin(turn)) < depth*.55+reach):
            return
    for cx,cd,_,radius,*_ in columns:
        if (x-cx)**2+(d-cd)**2 < (radius*2.19 + reach)**2:
            return
    p=terrain(x,d,.141*r)
    for j in range(5):
        a=j*2.4
        w=r*rand(.396,.743)
        q=p+r*xyz(.574*cos(a),.574*sin(a),rand(.089,.402))
        foliage_clump(q,w,w*rand(.663,.973),3 if loose else 4,9)


rng.seed(74167)
for i in range(139):
    x=rand(-18,18)
    d=rand(-57.11,-12.513)
    r=rand(.213,.941)
    if abs(x-trail(d))<path_radius+r+.41: continue
    shrub(x,d,r,i%3==0)
for i in range(40):
    x=rand(-16.6,16.6)
    if -3.07<x<1.674: continue
    shrub(x,rand(-14.173,-12.069),rand(.241,.751))
for side in [-1,1]:
    for i in range(21):
        shrub(side*rand(17.511,22.36),rand(-35.997,-12.216),rand(.281,.955),i%3==0)
    for i in range(14):
        x,d=side*rand(17.275,32.847),rand(14.712,31.773)
        p=terrain(x,d)
        h=4.956-.073*d
        for j in range(9):
            a=j*2.4
            w=h*rand(.083,.176)
            foliage_clump(p+xyz(.174*cos(a),.174*sin(a),rand(.534,.847))*h,w,w*1.219,5)
cypress(-18.677,10.391,6.338)
cypress(19.652,-5.613,8.516)
cypress(20.641,-4.926,6.785)
cypress(-17.942,-15.39,7.237)
olive(-19.483,-6.146,4.638)
olive(-20.911,-26.679,4.641)
olive(19.264,-24.839,5.233)
for x,d,r in [(-12.131,-2.094,1.01),(14.37,-6.131,.942),
              (-10.73,-2.726,.624),(-11.691,-1.797,.741),(11.282,-5.811,.803),
              (-10.378,-9.568,.647),
              (-19.483,-6.146,.913),(19.652,-5.613,.809),(20.641,-4.926,.647)]:
    p=terrain(x,d)
    for j in range(16):
        a=2*pi*j/16
        v=xyz(cos(a),sin(a),0)
        side=xyz(-sin(a),cos(a),0)
        q=p+v*r
        boughs.block(q+up*.11,side*.394*r,-v*.184,up*.257,'Cut block')
        foliage_clump(p+v*.61*r+up*.201,r*.249,.257,4,8)

# Clip a line of evergreens to the inside of the angled garden wall.
for side in (-1,1):
    for i in range(18):
        x=2.313+i*.481
        d=11.316-.595*max(0,x-8.114)
        r=rand(.337,.552)
        foliage_clump(terrain(side*x,d,.291),r,r*rand(.713,1.161),4)

# Smaller, lighter terminal shoots soften the outline of the nearest
# pine, particularly where its crown is silhouetted against the sky.
rng.seed(94167)
for p,w,h in outer_crown:
    for j in range(2):
        a=rand(-pi*.814,pi*.183)+j*pi*.847
        rise=rand(-.413,.984)
        size=rand(.276,.539)*w
        radius=w*(.892-.238*rise*rise)
        tip=p+xyz(cos(a)*radius,sin(a)*radius,h*rise)
        foliage_clump(tip,size,size*rand(.686,1.129),choose([0,1,1]),9,needles=True)
boughs.flush('Twisted boughs')
twigs.flush('Evergreen canopy • branch tips')['breeze'] = .37
cover=verdure.flush('Evergreen canopy')
cover['breeze'] = .41
cover.data.polygons.foreach_set('use_smooth',[True]*len(cover.data.polygons))
sprays.flush('Pinus pinea and silvery olive')['breeze'] = .48


# Self-seeded oats and patches of flowering meadow amongst the excavations.
herbs=Batch([foliage('Forum '+tone,tone) for tone in
             ('707531','3a5022','b59a43','d2af64','758037','e9c976','fdedc4','cf5332','f19e3e')])


def oats(x,d,h,r,n):
    p=terrain(x,d,-.013)
    clump=sin(.49*x-.314*d)+.682*sin(.41*d+.097*x)
    colors=[0,1,4,0,2] if clump>.293 else [0,2,2,3,4,2,3]
    for j in range(n):
        a=j*2.438
        v=xyz(cos(a),sin(a),0)
        root=p+v*r*rand(.074,.518)
        mid=root+up*h*rand(.363,.718)+v*r*.128
        tip=mid+up*h*rand(-.199,.603)+v*r*rand(.187,.536)
        width=rand(.017,.033)
        side=xyz(-sin(a),cos(a),.139)*width
        tone=choose(colors)
        herbs.face([root-side,root+side,mid+side*.736,mid-side*.736],tone)
        herbs.face([mid-side*.736,mid+side*.736,tip],tone)
        if j==0 and clump<-.09:
            for turn in [-.372,0,.374]:
                herbs.leaf(tip,tip+up*h*.213+v*h*turn*.31,width,a+turn-yaw,5,.023)
        if j==2 and clump>1.205:
            for k in range(4):
                t=k*pi/2
                herbs.leaf(tip,tip+xyz(cos(t),sin(t),.31)*.073,.037,t+1.574-yaw,6,.013)
    if len(herbs.vs)>180000: herbs.flush('Wild oats')['breeze'] = .38


rng.seed(89383)
for i in range(3690):
    x,d=rand(-17.94,17.94),rand(-57,-12.062)
    if abs(x-trail(d))<path_radius+.48: continue
    height=rand(.197,.583)*(.567-.013*d)
    oats(x,d,height,rand(.413,.834),13)
for i in range(751):
    d=rand(-56.1,-12.38)
    x=trail(d)+choose([-1,1])*(path_radius+rand(.32,.997))
    oats(x,d,rand(.178,.559),rand(.141,.42),14)

# Small colonies of daisies and poppies on the sunny banks of the path.
for x,d,r,tone in [(-7.34,-43.56,1.33,6),(-4.14,-47.67,1.31,6),(-2.879,-40.15,.623,7),
                   (-3.286,-33.441,.679,6),(5.276,-41.764,.921,6),(3.927,-48.012,.586,7),
                   (4.092,-50.439,1.312,6),(9.008,-32.412,.796,7),(-8.144,-28.15,.673,6),
                   (-12.828,-28.42,.824,6),(14.443,-32.254,1.326,6),(-15.338,-35.512,.746,7)]:
    for i in range(round(29*r)):
        a=i*2.4
        reach=r*rand(.023,.942)
        q,t=x+reach*cos(a),d+reach*sin(a)
        if abs(q-trail(t))<path_radius+.388: continue
        basis=terrain(q,t)
        top=basis+xyz(rand(-.214,.24),rand(-.136,.175),rand(.261,.689))
        herbs.face([basis-east*.012,basis+east*.012,top+east*.008,top-east*.008],4)
        v=xyz(cos(a),sin(a),0)
        side=xyz(-sin(a),cos(a),0)
        herbs.leaf(basis.lerp(top,.468),basis.lerp(top,.591)+v*.172,.038,a-yaw+.5*pi,0,.026)
        w=rand(.046,.091)
        for j in range(5):
            s=a+j*2*pi/5
            rim=top+xyz(cos(s),sin(s),.246+.376*sin(s))*w
            herbs.leaf(top,rim,w*.47,s-yaw+.5*pi,tone,.016)
        herbs.face([top+side*.041+up*.016,top+v*.041+up*.016,top-side*.041+up*.016],8)
for i in range(456):
    x,d=rand(17.933,22.126)*choose([-1,1]),rand(-35.927,-12.132)
    oats(x,d,rand(.123,.489),rand(.383,.881),11)
herbs.flush('Forum meadow')['breeze'] = .38

# Carry the view over the last line of palazzi into the rolling Campagna.
# The ground follows the same receding grade as the streets around the forum.
from city_districts import District, ridge

group('14  •  Castelli Romani')
ridge('Alban Hills',618,59,-13.63,2.43,.659,('72687a','5f6275'))
latium = ridge('Roman farmland',297,45,-9.25,1.49,.506,
               ('928356','646241','5c5b37','666a41'),trees=288)
# Villas at the limit of the fields share their wooded ridge pass so
# the little foundations stay on the same hills during a dolly or tilt.
villas = District('Wooded ridge • Pasture villas',1482,.476)
rr = villas.rng
cypresses = city_parts()
for start in (-35,-31,-24,-19,-11,-7,2,13,18,22,34):
    x = start
    for _ in range(rr.randint(2,5)):
        d = rr.uniform(39.7,44.6)
        w = rr.uniform(1.02,1.72)
        x += w+rr.uniform(.04,.27)
        h = rr.uniform(.92,1.52)
        villas.house(x,d,latium(x,d)-.567,w,1.12,h,3,
                     rr.choice(('cream','ochre','rose','sandstone')),'tile',
                     rr.uniform(-.26,.36),style='hip',rise=.197,bays=3,chimneys=0)
        # Split dark groups of narrow cypresses against the limewash.
        yard = d-.873
        for i,(dx,hgt) in enumerate(((-.37,.787),(-.241,1.029),(.328,.716))):
            if sin(3.34*x+.72*d+i)<-.362:
                continue
            xx,dd=x+dx*w,yard+.121*sin(x+i)
            zz = latium(xx,dd)-.211
            rad = .124*hgt
            cypresses.vertical(xx,dd,zz,zz+.351,rad*.231,'493d2b',n=5)
            cypresses.vertical(xx,dd,zz+.277,zz+.704*hgt,rad*.841,'474832',rad,n=6)
            cypresses.vertical(xx,dd,zz+.704*hgt,zz+1.412*hgt,rad,'595e3b',rad*.127,6)
villas.finish(cypresses,0,0,0)

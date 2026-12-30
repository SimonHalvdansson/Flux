"""The Flavian Amphitheatre from the Forum. Run inside landscapes.py.

The viewer stands on the Velia and looks southeast, bearing 127: the outer wall that survives in the
north is on the left, Valadier's buttress faces us. Behind the arena follow the Caelian, the Lateran,
the walls of Aurelian, the Campagna with the Aqua Claudia, and the Alban Hills. Saint Peter's and the
Vittoriano are behind the viewer. The evening sun stands on the right.
"""
from math import hypot, tau
from random import Random

from hillside import aim_camera, color, foliage, key, moments

# Look through the broken side into the arena while keeping the surviving
# orders between the time picker and price chart.
setback=24.
angle=23.35*pi/180
aim_camera(xyz(0,-177.193-setback*cos(angle),77.815+setback*sin(angle)),23.35,500+setback)

import backdrop as bd
from city_kit import city_parts
from civic import archivolt, frieze, lathe, polygon

bd.air(evening='b39fb2')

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


# The ochre blocks round the piazza retain a softer palette than the foreground,
# without tinting the monument's travertine.
group('10  •  Roman rooftops')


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
    factor.inputs['From Max'].default_value=70
    factor.inputs['To Max'].default_value=.42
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


haze(material('Arena'))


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


rng.seed(10241)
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
                (14.283,-7.735,.172),(8.214,-8.937,.283)]:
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

def arco_di_costantino():
    """The Arch of Constantine in metres, both fronts alike: 21 m high, 25.9 wide and 7.4 deep."""
    b, body = city_parts(), 'Pearl stone'
    openings = ((-7.9,1.7,5.7),(0.,3.25,8.25),(7.9,1.7,5.7))
    outline = [(-12.4,0.)]
    for x,r,spring in openings:
        outline.append((x-r,0.))
        outline.extend((x-r*cos(i*pi/12),spring+r*sin(i*pi/12)) for i in range(13))
        outline.append((x+r,0.))
    polygon(b, outline+[(12.4,0.),(12.4,13.),(-12.4,13.)], -2.8, 5.6, body)
    frieze(b, 0, 0, [(13.,25.,5.9),(14.6,25.,5.9),(14.6,26.2,7.1),(15.4,26.6,7.5),(15.5,24.6,5.4)], 'Tibur')
    frieze(b, 0, 0, [(15.5,24.3,5.3),(20.,24.3,5.3)], body)
    frieze(b, 0, 0, [(20.,24.7,5.7),(20.4,25.6,6.6),(21.,25.8,6.8),(21.05,24.,5.)], 'Tibur')
    for s in (-1,1):
        def plate(x, z, w, h, out, finish):
            b.block(x, s*(2.8+out/2-.05), z, w, out+.1, h, finish)
        for x,r,spring in openings:
            archivolt(b, x, s*2.95-.15, spring, r, r, .62, .3, 'Tibur')
            plate(x, spring+r+.5, .8, 1.5, .5, 'Cut block')
            for t in (-1,1):
                plate(x+t*(r+.45), spring-.2, .9, .5, .3, 'Tibur')
        # Two roundels of Hadrian on porphyry over each side passage, with the long frieze below them.
        for x in (-7.9,7.9):
            plate(x, 10.75, 5., 2.9, .06, 'b77f6c')
            plate(x, 8.55, 5., .95, .16, 'Fracture')
            for t in (-1,1):
                disc = [(x+t*1.27+1.18*cos(i*tau/14),10.75+1.18*sin(i*tau/14)) for i in range(14)]
                polygon(b, disc, s*2.93-.07, .14, body)
                plate(x+t*1.27, 10.7, .55, 1.3, .3, 'Fracture')
        # The inscription between four reliefs of Marcus Aurelius.
        plate(0, 17.8, 7.6, 3.5, .1, 'Cut block')
        for i in range(5):
            plate(0, 19.-.6*i, 6.6-.9*(i%2), .22, .14, '7d6652')
        for x in (-9.4,-6.4,6.4,9.4):
            plate(x, 17.8, 2.5, 3.6, .1, 'Cut block')
            plate(x, 17.7, 2., 3., .16, 'Fracture')
            for t in (-.5,.1,.6):
                plate(x+t, 17.4-.2*t, .42, 2., .3, body)
        # Columns of yellow marble on tall pedestals. Captive Dacians stand above them.
        for x in (-11.,-4.8,4.8,11.):
            y = s*3.75
            for z,w,h,finish in ((.35,2.3,.7,'Cut block'),(2.,1.9,2.7,body),(3.5,2.3,.35,'Tibur')):
                b.block(x, y, z, w, w, h, finish)
            lathe(b, x, y, [(3.65,.78),(4.,.78),(4.1,.56),(11.5,.47),(11.6,.56),(12.7,.92),(13.,.95)], 'e3ba78', 12)
            for z,w,h,finish in ((13.8,1.7,1.6,body),(15.05,2.3,.8,'Tibur'),(16.1,1.5,1.2,'Cut block')):
                b.block(x, s*3.4, z, w, 1.9, h, finish)
            lathe(b, x, s*3.4, [(16.7,.62),(18.2,.5),(19.2,.62),(19.5,.24),(19.8,.34),(20.3,.1)], 'd8cbc3', 8)
    return b


# It spans the ancient road beside the arena. Turned some thirty degrees towards us, so that a front shows
# and not just its narrow side, and a fifth larger than the arena's scale would have it.
bd.put(arco_di_costantino(),'Arco di Costantino',10.72,-6.58,floor-.151,-.66,flood=.5,scale=.104)

# At the gate, along the iron barrier and between the old palazzi.
# Leave the arches clear so their lights still read at phone size.
from civic import strollers
apron_z=floor-.141
clothes=('75534f','824237','3b5877','454136','ece0c7','629b99','b84c32','e69837')
guests=[(x,d,apron_z,n) for x,d,n in (
        (-8.694,-7.717,2),(-8.426,-8.497,1),
        (-4.086,-9.384,2),(.982,-9.219,1),
        (4.682,-9.137,2),(5.379,-8.787,1),
        (9.093,-7.886,2),(13.784,-3.163,1),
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
        if k%4==1 and d>-41:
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
for x,d in [(8.517,-39.272),(-4.814,-24.291)]:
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
              (12.764,-3.318,5.863),(-10.73,-2.726,4.41),(-11.691,-1.797,5.721),
              (5.12,20.119,3.616),(4.611,19.841,3.125),(-15.381,20.816,3.717)]:
    cypress(x,d,h)
for x,d,h in [(-2.047,-20.613,3.119),(9.31,-41.627,5.332),(-12.311,-41.054,4.167),
              (-16.273,-28.686,4.363),(14.716,-18.474,3.635),(-10.378,-9.568,3.319)]:
    olive(x,d,h)

# A low stand behind the wall of the piazza, so that the city shows over it.
garden_stems = Blocks()
for i in range(28):
    x=rand(-18.177,18.127)
    if abs(x)<1.86: continue
    d=12.334+rand(-.962,.765)
    h=1.9*rand(.662,1.147)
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
cypress(-18.677,10.391,6.338)
cypress(19.652,-5.613,8.516)
cypress(20.641,-4.926,6.785)
cypress(-17.942,-15.39,7.237)
olive(-19.483,-6.146,4.638)
olive(-20.911,-26.679,4.641)
olive(19.264,-24.839,5.233)
for x,d,r in [(-12.131,-2.094,1.01),(14.37,-6.131,.942),
              (-10.73,-2.726,.624),(-11.691,-1.797,.741),(12.764,-3.318,.803),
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

group('14  •  Verso i Castelli')
# --- Beyond the arena, towards the southeast ----------------------------------------------
travertine, tiles, brick = 'efe2c8', 'b9623f', 'a9623f'


def tetto(p, x, y, w, l, z, h, mat=tiles, wall=None, across=False):
    """A gabled roof over w x l metres with its ridge along y, or along x."""
    vs = [(u,v,q) for v in (-l/2,l/2) for u,q in ((-w/2,z),(w/2,z),(0.,z+h))]
    vs = [(x-v,y+u,q) if across else (x+u,y+v,q) for u,v,q in vs]
    p.add(vs,[(0,2,5,3),(1,4,5,2)],mat)
    p.add(vs,[(0,1,2),(4,3,5)],wall or mat)


def settle(p, turn, slope, scale=1.):
    """Let a long building follow the falling ground, as if it were seen from a lower point."""
    c, s = cos(turn), sin(turn)
    p.vs = [(scale*x,scale*y,scale*(z-slope*(x*s+y*c))) for x,y,z in p.vs]
    return p


def statua(p, x, y, z, h, tone=travertine):
    """An apostle on a roof line: plinth, robe, shoulders, head and one raised arm."""
    p.block(x,y,z+.06*h,.3*h,.3*h,.12*h,tone)
    lathe(p,x,y,[(z+.12*h,.17*h),(z+.45*h,.13*h),(z+.74*h,.17*h),(z+.82*h,.06*h),(z+.88*h,.085*h),(z+h,.03*h)],tone,6)
    p.tube((x+.1*h,y,z+.72*h),(x+.3*h,y,z+.9*h),.045*h,tone,n=4)


def laterano():
    """San Giovanni in Laterano from its choir, in real metres. x points north and the front, with the
    statues of 1735, looks east: away from us, so that they stand against the hills."""
    p = city_parts()
    wall, trim = 'ecd3a4', 'f6e8cc'
    def windows(x, y, a, out, us, z, w, h, mat='cool'):
        for u in us:
            bd._pane(p,x,y,a,out,u,z,w,h,mat)
    # Aisles, nave and transept.
    p.block(0,-10,7.5,54,96,15,wall)
    frieze(p,0,-10,[(15,57,96.5),(20.5,22,96.5)],tiles)
    p.block(0,-10,18,21,96,20,wall)
    tetto(p,0,-10,23.4,97,28,6,wall=wall)
    for s in (-1,1):
        windows(0,-10,s*pi/2,10.6,[-42+12*i for i in range(8)],22,3.6,4.6)
        windows(0,-10,s*pi/2,27.1,[-42+12*i for i in range(8)],5,3.8,6.4)
    p.block(1,43,14.5,66,21,29,wall)
    tetto(p,1,43,23.4,68,29,7,wall=wall,across=True)
    windows(1,43,pi,10.6,(-28,-21,21,28),16.5,3.4,7.)
    windows(1,43,pi,10.6,(-28,-21,21,28),4.5,2.8,5.)
    # The Loggia of Blessings on the north side, with two bell towers.
    p.block(37,43,10.5,8,27,21,trim)
    for i in range(5):
        for z,h in ((1.,7.8),(11.4,7.4)):
            bd._pane(p,37,43,pi/2,4.1,(i-2)*5.1,z,3.5,h,'smoke')
    for y in (31.4,54.6):
        bd._square(p,34,y,[(0,7.4),(41,7.4)],wall)
        for z in (21,30.5,41):
            p.block(34,y,z,8.6,8.6,1.,trim)
        for k in range(4):
            for z,h in ((22.5,5.),(32,7.)):
                for u in (-1.6,1.6):
                    bd._pane(p,34,y,k*pi/2,3.8,u,z,2.1,h,'cool')
        bd._square(p,34,y,[(41,7.8),(57,.3)],'8f9a94')
        p.vertical(34,y,56,60,.35,'b58b49',n=4)
    # Choir and apse of 1884.
    p.block(0,60,13.5,27,17,27,wall)
    tetto(p,0,60,29,18,27,7,wall=wall)
    lathe(p,0,68,[(0,12.6),(25.5,12.6),(25.5,13.4),(27,13.4)],wall,20)
    lathe(p,0,68,[(27,13.6),(33.5,.6)],tiles,20)
    for k in range(9):
        a = pi+(k-4)*.33
        bd._pane(p,0,68,a,12.75,0,13.5,2.9,7.5,'cool')
        p.vertical(*bd._turned(0,68,a+.165,0,12.9),0,25.5,.7,trim,n=4)
    # The east front with Christ, the Baptist, the Evangelist and the doctors of the church.
    p.block(0,-62,21,57,11,42,'dcc49c')
    for z,w,l,h in ((20.5,58.5,12.5,1.5),(39.5,58.5,12.5,1.5),(43.4,58,11.6,3.2)):
        p.block(0,-62,z,w,l,h,travertine)
    polygon(p,[(-9,45),(9,45),(0,50.5)],-67,10,travertine)
    for i in range(15):
        statua(p,(i-7)*3.95,-61,45 if i!=7 else 50,9.4 if i!=7 else 11.2)
    # The palace of Sixtus V fills the corner towards the obelisk.
    p.block(60,-30,14.5,62,64,29,'e2b98a')
    p.block(60,-30,29.8,65,67,1.8,travertine)
    frieze(p,60,-30,[(30.7,63,65),(36,46,48)],tiles)
    for a,out,n in ((pi/2,31.2,11),(pi,32.2,11)):
        for i in range(n):
            for z,h in ((2.6,4.),(11.2,5.6),(20.6,5.)):
                bd._pane(p,60,-30,a,out,(i-(n-1)/2)*5.4,z,2.5,h,'honey' if (3*i+int(z))%7<3 else 'cool',steps=2)
        for z in (9.4,18.8):
            p.block(*bd._turned(60,-30,a,0,out),z,.6 if a<3 else 62,64 if a<3 else .6,.9,trim)
    bd._square(p,60,-30,[(30,8.5),(41.5,8.5)],wall)
    bd._square(p,60,-30,[(41.5,9.4),(45.5,.6)],tiles)
    # The obelisk of Thutmose III and the octagon of the baptistery.
    p.block(72,62,2.2,10,10,4.4,travertine)
    p.block(72,62,7.4,5.4,5.4,6.4,travertine)
    bd._square(p,72,62,[(10.5,4.),(44,2.5),(47.2,.1)],'c98a6b')
    p.vertical(72,62,47,50.6,.42,'b58b49',n=5)
    lathe(p,24,92,[(0,10.4),(11.5,10.4),(11.5,11.2),(12.6,11.2)],wall,8,pi/8)
    lathe(p,24,92,[(12.6,11),(16.4,4.4),(16.4,4),(20.5,4),(23.5,.3)],tiles,8,pi/8)
    return p


def campanile_romano(h, w=None, storeys=5):
    """A medieval bell tower of thin brick: open arches in threes, marble strings, discs of coloured glaze."""
    p = city_parts()
    w = w or .18*h
    base, step = .34*h, .61*h/storeys
    bd._square(p,0,0,[(0,w),(.95*h,w)],brick)
    for j in range(storeys+1):
        p.block(0,0,base+j*step-.008*h,1.07*w,1.07*w,.011*h,'dcc4a0')
    for k in range(4):
        for j in range(storeys):
            n = 3 if j else 1
            for i in range(n):
                bd._pane(p,0,0,k*pi/2,.503*w,(i-(n-1)/2)*.27*w,base+(j+.2)*step,.19*w,.56*step,'smoke')
            for u in (-.42,.42):
                bd._pane(p,0,0,k*pi/2,.506*w,u*w,base+(j+.42)*step,.085*w,.085*w,'4f8f86' if (j+k)%2 else 'ecdcbc')
    bd._square(p,0,0,[(.95*h,1.12*w),(h,.05*w)],tiles)
    p.vertical(0,0,h,1.06*h,.012*h,'3f382e',n=4)
    return p


def santo_stefano(h):
    """The round church of the fifth century: a low ring and the tall drum with its twenty-two windows."""
    p = city_parts()
    wall = 'dcc196'
    lathe(p,0,0,[(0,1.02*h),(.42*h,1.02*h)],wall,28)
    lathe(p,0,0,[(.42*h,1.06*h),(.62*h,.57*h)],tiles,28)
    lathe(p,0,0,[(.6*h,.54*h),(.93*h,.54*h),(.93*h,.57*h),(.95*h,.57*h)],wall,22)
    lathe(p,0,0,[(.95*h,.59*h),(1.14*h,.03*h)],tiles,22)
    for k in range(22):
        bd._pane(p,0,0,k*2*pi/22,.543*h,0,.68*h,.07*h,.17*h,'cool')
    for k in range(14):
        bd._pane(p,0,0,k*2*pi/14,1.022*h,0,.14*h,.07*h,.17*h,'smoke')
    p.block(-.9*h,-.75*h,.17*h,.8*h,.4*h,.34*h,wall)
    tetto(p,-.9*h,-.75*h,.5*h,.86*h,.34*h,.1*h,across=True)
    return p


def giovanni_e_paolo(h):
    """The Passionists' church on the Caelian: a gallery round the western apse, a pale dome on the north side."""
    p = city_parts()
    p.block(0,.5*h,.2*h,.52*h,1.1*h,.4*h,'d9a87a')
    tetto(p,0,.5*h,.58*h,1.14*h,.4*h,.12*h,wall='d9a87a')
    lathe(p,0,-.05*h,[(0,.2*h),(.36*h,.2*h)],brick,14)
    lathe(p,0,-.05*h,[(.36*h,.22*h),(.45*h,.02*h)],tiles,14)
    for k in range(9):
        bd._pane(p,0,-.05*h,(k-4)*.34,.203*h,0,.24*h,.05*h,.09*h,'ecdcbc')
    x, y = -.42*h, .52*h
    p.block(x,y,.23*h,.44*h,.44*h,.46*h,'ecd3a4')
    lathe(p,x,y,[(.46*h,.2*h),(.66*h,.2*h),(.66*h,.22*h),(.68*h,.22*h)],'f1ddb4',16)
    for k in range(8):
        bd._pane(p,x,y,k*pi/4,.202*h,0,.49*h,.055*h,.13*h,'cool')
    lathe(p,x,y,[(.68*h,.205*h)]+[(.68*h+.2*h*sin(a),.205*h*cos(a)) for a in (.25,.55,.85,1.15,1.4)],'a9b0b2',20)
    lathe(p,x,y,[(.87*h,.045*h),(.95*h,.045*h),(.98*h,.055*h),(1.02*h,.004*h)],'f1ddb4',8)
    return p


def quattro_coronati(h):
    """A convent built like a fortress: the great blind apse on its wall, a stout tower, small windows."""
    p = city_parts()
    p.block(0,.5*h,.28*h,2.7*h,.9*h,.56*h,'c98d62')
    frieze(p,0,.5*h,[(.55*h,2.78*h,.98*h),(.72*h,2.3*h,.06*h)],tiles)
    p.block(1.15*h,-.05*h,.2*h,.7*h,1.2*h,.4*h,'dcae7c')
    frieze(p,1.15*h,-.05*h,[(.39*h,.76*h,1.26*h),(.5*h,.06*h,.8*h)],tiles)
    lathe(p,-.3*h,0,[(0,.44*h),(.66*h,.4*h),(.68*h,.43*h)],'c98d62',18)
    lathe(p,-.3*h,0,[(.68*h,.44*h),(.84*h,.02*h)],tiles,18)
    for k in range(7):
        bd._pane(p,-.3*h,0,(k-3)*.42,.43*h,0,.34*h,.09*h,.16*h,'smoke')
    bd._square(p,-1.05*h,.35*h,[(0,.46*h),(.98*h,.44*h),(.98*h,.5*h),(1.02*h,.5*h)],brick)
    bd._square(p,-1.05*h,.35*h,[(1.02*h,.52*h),(1.16*h,.02*h)],tiles)
    for k in range(4):
        for u in (-.1,.1):
            bd._pane(p,-1.05*h,.35*h,k*pi/2,.225*h,u*h,.7*h,.11*h,.2*h,'smoke')
    for i in range(9):
        bd._pane(p,0,.5*h,0,.452*h,(i-4)*.27*h,.34*h,.05*h,.09*h,'cool')
    return p


def maria_maggiore(h):
    """Santa Maria Maggiore from the southwest: two domed chapels and the tallest bell tower of the city."""
    p = city_parts()
    wall = 'ead2a8'
    p.block(0,0,.19*h,1.35*h,.42*h,.38*h,wall)
    tetto(p,0,0,.48*h,1.4*h,.38*h,.09*h,wall=wall,across=True)
    p.block(-.62*h,0,.24*h,.3*h,.6*h,.48*h,'f3e6c9')
    for s in (-1,1):
        x, y = -.2*h, s*.42*h
        p.block(x,y,.2*h,.38*h,.38*h,.4*h,wall)
        lathe(p,x,y,[(.4*h,.165*h),(.54*h,.165*h),(.54*h,.18*h),(.56*h,.18*h)],'f3e6c9',12)
        for k in range(8):
            bd._pane(p,x,y,k*pi/4,.168*h,0,.42*h,.05*h,.09*h,'cool')
        bd._head(p,x,y,.56*h,.34*h,.36*h,'dome','8f9ca2','f3e6c9')
    for i in range(9):
        bd._pane(p,0,0,0,.212*h,(i-4)*.14*h,.24*h,.05*h,.1*h,'cool')
    x, y, w = .42*h, .3*h, .13*h
    bd._square(p,x,y,[(0,w),(.82*h,w)],brick)
    for j in range(5):
        z = .4*h+j*.084*h
        p.block(x,y,z,1.08*w,1.08*w,.009*h,'dcc4a0')
        for k in range(4):
            for u in (-.2,.2):
                bd._pane(p,x,y,k*pi/2,.505*w,u*w,z+.014*h,.24*w,.055*h,'smoke')
    bd._square(p,x,y,[(.82*h,1.14*w),(h,.02*w)],'8a8f8c')
    return p


def caracalla(h):
    """The Baths of Caracalla: roofless halls, piers as tall as a church and the arches left between them."""
    p = city_parts()
    seed = Random(216)
    for y,xs in ((0,(-2.2,-1.35,-.5,.4,1.2,2.1)),(1.1,(-1.9,-1.,-.1,.75,1.7))):
        tops = [h*seed.uniform(.62,1.) for _ in xs]
        for x,t in zip(xs,tops):
            for k in range(3):
                # The ragged head of a pier steps back course by course.
                p.block(x+.04*k,y,t*(.4+.27*k)-.1*t*(k>0),.46-.1*k,.62-.1*k,t*(.3 if k else .8),
                        ('b06a45','a25d3c','bb7a52')[k])
        for a,s,b,t in zip(xs,tops,xs[1:],tops[1:]):
            if seed.random() < .68:
                low, m, w = .62*min(s,t), (a+b)/2, (b-a-.4)/2
                arc = [(m+w*cos(i*pi/8),low-.2*h+.26*h*sin(i*pi/8)) for i in range(9)]
                polygon(p,[(m+w+.05,low-.2*h),(m+w+.05,low+.17*h),(m-w-.05,low+.14*h),(m-w-.05,low-.2*h)]+arc[::-1],
                        y-.2,.4,brick)
    p.block(0,.5,.12*h,5.2,2.2,.24*h,'a25d3c')
    return p


def palatino(h):
    """The brick vaults of the house of Tiberius on the slope of the Palatine, under the Farnese gardens."""
    p = city_parts()
    seed = Random(203)
    for z,y,n,s in ((0.,0.,12,1.),(.62*h,.62*h,9,.8)):
        step = .5*h*s
        for i in range(n):
            t = .72*h*s*(1. if seed.random()<.7 else seed.uniform(.62,.9))
            x = (i-n/2+.5)*step+(.5*h if z else 0.)
            p.block(x,y+.4*h,z+t/2-.2*h,step,.8*h,t+.4*h,('b06a45','a25d3c','b8774f')[i%3])
            p.block(x,y+.44*h,z+t+.02*h,.97*step,.74*h,.06*h,('7d8146','8a884c')[i%2])
            bd._pane(p,x,y+.4*h,0,.405*h,0,z+.02*h,.33*h*s,.56*h*s,'smoke')
    return p


def esedra(h):
    """The half dome that is left of Trajan's baths, in the park on the Oppian hill."""
    p = city_parts()
    lathe(p,0,0,[(0,.62*h),(.62*h,.62*h)],brick,14)
    lathe(p,0,0,[(.62*h,.62*h),(.84*h,.46*h),(.96*h,.2*h),(h,.04*h)],'b8774f',14)
    bd._pane(p,0,0,0,.63*h,0,.03*h,.86*h,.78*h,'smoke',steps=8)
    return p


def acquedotto(n, h, seed=52):
    """Arches of the Aqua Claudia, whole for a stretch and then only single piers."""
    p = city_parts()
    lost = Random(seed)
    step, stone = .5*h, 'c99b70'
    gone = [i>n*.62 and lost.random()<.42 for i in range(n)]
    for i in range(n+1):
        x = (i-n/2)*step
        whole = i<n and not gone[i] or i>0 and not gone[i-1]
        t = .68*h if whole else lost.uniform(.4,.72)*h
        p.block(x,0,t/2-.2*h,.16*h,.24*h,t+.4*h,'bd8a62')
        if i<n and not gone[i]:
            m, w = x+step/2, (step-.16*h)/2
            arc = [(m+w*cos(k*pi/6),.68*h+w*sin(k*pi/6)) for k in range(7)]
            polygon(p,[(m+step/2,.68*h),(m+step/2,.9*h),(m-step/2,.9*h),(m-step/2,.68*h)]+arc[::-1],-.12*h,.24*h,stone)
            p.block(m,0,.95*h,step,.3*h,.1*h,'d8b088')
    return p


def mura(points, h):
    """Aurelian's wall in brick with a square tower every hundred feet. points are (x, d, z)."""
    p = city_parts()
    for (a,b,c),(q,r,s) in zip(points,points[1:]):
        length = hypot(q-a,r-b)
        n = max(1,round(length/(2.6*h)))
        u, v = -(r-b)/length*.16*h, (q-a)/length*.16*h
        for side in (-1,1):
            face = [(a+side*u,b+side*v,c-.4*h),(q+side*u,r+side*v,s-.4*h),(q+side*u,r+side*v,s+.8*h),(a+side*u,b+side*v,c+.8*h)]
            p.face(face if side<0 else face[::-1],brick)
        p.face([(a-u,b-v,c+.8*h),(q-u,r-v,s+.8*h),(q+u,r+v,s+.8*h),(a+u,b+v,c+.8*h)],'c39a72')
        for i in range(n):
            t = (i+.5)/n
            x, y, z = a+(q-a)*t, b+(r-b)*t, c+(s-c)*t
            p.block(x,y,z+.36*h,.62*h,.62*h,1.52*h,'b06a45')
            p.block(x,y,z+1.13*h,.7*h,.7*h,.07*h,'c39a72')
            bd._pane(p,x,y,0,.315*h,0,z+.7*h,.12*h,.2*h,'smoke')
    return p


def pineta(name, trees, seed, tones, haze, sky):
    """Umbrella pines at (x, d, z, height): a bare trunk, spreading limbs, a flat crown of rounded lobes."""
    rng, vs, fs, ids = Random(seed), [], [], []
    def ring(x, d, z, r, n, a):
        k = len(vs)
        vs.extend((x+r*cos(a+i*2*pi/n),d+r*sin(a+i*2*pi/n),z) for i in range(n))
        return k
    def skin(a, b, n, mat):
        fs.extend((a+i,a+(i+1)%n,b+(i+1)%n,b+i) for i in range(n))
        ids.extend([mat]*n)
    def limb(p, q, r, t, n=4):
        a, b = ring(*p,r,n,0.), ring(*q,t,n,0.)
        skin(a,b,n,len(tones))
    for x,d,z,h in trees:
        lean, wide = rng.uniform(-.06,.06)*h, rng.uniform(.36,.46)*h
        fork = x+.6*lean, d, z+.6*h
        limb((x,d,z-.1*h),fork,.026*h,.017*h,5)
        near = h*bd.Lens().scale(d,z) > 1.7
        turn, n, m = rng.uniform(0.,6.28), 6 if near else 4, 7 if near else 5
        for k in range(n+1):
            a, out = turn+k*2*pi/n, 0. if k==n else .62*wide*rng.uniform(.85,1.12)
            r = wide*(.52 if k==n else rng.uniform(.42,.52))
            p, q = x+lean+out*cos(a), d+out*sin(a)
            base = z+h*(.8 if k==n else rng.uniform(.7,.75))
            if k%2 == 0:
                limb(fork,(p,q,base+.02*h),.012*h,.006*h,3)
            mat = rng.randrange(len(tones))
            b = rng.uniform(0.,1.)
            rows = [ring(p,q,base+t*h,r*s*rng.uniform(.93,1.07),m,b+.45*j) for j,(t,s) in
                    enumerate(((0.,.72),(.045,1.),(.115,.8),(.155,.4)) if near else ((0.,.9),(.07,1.),(.15,.45)))]
            fs.extend((tuple(rows[0]+i for i in reversed(range(m))),tuple(rows[-1]+i for i in range(m))))
            ids.extend((mat,mat))
            for u,v in zip(rows,rows[1:]):
                skin(u,v,m,mat)
    mesh(name,[xyz(*v) for v in vs],fs,
         [bd._matter(t,haze,sky,shade=.5,grain=3.6,bump=.08,rough=.95) for t in (*tones,'75543c')],True,ids)


def borgo(p, hill, places, seed):
    """Hill towns: pale houses stacked on a painted slope, with windows towards Rome. places are (u, t, n)."""
    draw, k = Random(seed), hill.lens.scale(hill.points[0,0,1])
    for u,t,n in places:
        for _ in range(n):
            x, d, z = hill.slope(u+draw.gauss(0.,.03*n**.5+.06),min(.9,max(.015,t+draw.gauss(0.,.035))))
            w, h = draw.uniform(.07,.13)/k, draw.uniform(.06,.11)/k
            p.block(x,d-.1,z+.3*h,w,w,1.4*h,draw.choice(('f1dfc0','e6c39a','ecd2b0')))
            p.block(x,d-.1,z+1.08*h,1.1*w,1.1*w,.24*h,'b0664a')
            if draw.random() < .6:
                p.face([(x+a*w,d-.62*w-.12,z+e*h) for a,e in ((-.24,.3),(.24,.3),(.24,.78),(-.24,.78))],
                       bd._spark('ffc06e',4.))


def verso_i_castelli():
    """The Caelian and the Lateran, the walls of Aurelian, the Campagna with its aqueduct, the Alban Hills."""
    rng = Random(753)
    town = bd.City('Celio e Laterano',1377,near=12.,start=11.95,far=130.,top=.393,level=floor-.19,turn=.36,
                   shrink=.34,cell=(10.6,8.8),storey=.78,pitch=.6,street=.6,warp=.17,haze=(.02,.5),paint=82.)
    scale = town.lens.scale

    def spot(u, d):
        """The place at depth d that appears u metres right of the middle of the frame."""
        return u/scale(d,town.base(d)), d

    def across(x, d):
        return x*scale(d,town.base(d))

    def fall(d):
        return .25*(town.base(d-2.)-town.base(d+2.))

    # The trees and houses that already stand on the far side of the piazza.
    for x,d in ((3.847,20.917),(11.968,20.816),(-7.914,16.811),(5.12,20.119),(4.611,19.841),(-15.381,20.816)):
        town.reserve(x,d,1.7,1.7)
    town.hill(*spot(7.,29.),7.,1.1,6.)
    town.hill(*spot(18.5,33.),9.,2.1,10.)
    town.hill(*spot(2.6,87.),9.,.45,7.)
    town.hill(*spot(-13.5,25.),8.,1.3,7.)

    # San Giovanni is too long for the steep view of this camera. Settled on the slope it looks as it
    # does from the Forum: two pointed towers, the long roof, and the statues over it.
    x, d = spot(-2.,50.5)
    yaw, size = -2.69, .08
    c, s = cos(yaw), sin(yaw)
    for u,v,w,l in ((0.,6.,82.,152.),(62.,-28.,72.,78.),(58.,62.,60.,62.)):
        town.reserve(x+size*(u*c-v*s),d+size*(u*s+v*c),size*w,size*l,yaw)
    bd.put(settle(laterano(),yaw,fall(d),size),'San Giovanni in Laterano',x,d,town.ground(x,d)-.05,yaw,
           haze=.05,flood=.5)
    for name,parts,u,d,yaw,air,flood in (
            ('Santi Quattro Coronati',quattro_coronati(2.3),2.1,33.5,.3,.04,.3),
            ('Santo Stefano Rotondo',santo_stefano(2.1),4.05,42.,.4,.05,.36),
            ('Santi Giovanni e Paolo',giovanni_e_paolo(4.3),9.6,27.5,.62,.02,.42),
            ('Santi Giovanni e Paolo • campanile',campanile_romano(4.7,storeys=6),6.2,31.,.35,.03,.45),
            ('Santa Croce in Gerusalemme',campanile_romano(3.9,storeys=4),-6.9,62.,.5,.12,.4),
            ('Santa Maria Maggiore',maria_maggiore(5.4),-17.6,47.,-.22,.08,.42),
            ('Terme di Traiano',esedra(2.5),-13.6,24.,.35,.04,.3),
            ('Terme di Caracalla',caracalla(3.),12.2,49.,-.3,.07,.4),
            ('Palatino',palatino(2.1),18.2,27.,-.42,.03,.42),
            ('San Giovanni Bosco',bd.domed(2.4,2.3,wall='eadcc2',cap='b9c0bd',wings=1.5),.75,80.,.2,.2,.3)):
        town.put(parts,*spot(u,d),yaw,name=name,haze=air,flood=flood)
    line = [(*spot(u,d),town.base(d)) for u,d in ((-1.,70.5),(1.6,67.5),(4.2,65.),(7.,64.5),(10.,67.),(15.,69.))]
    town.reserve(*spot(6.,66.5),26.,2.6,-.03)
    bd.put(mura(line,1.15),'Mura Aureliane',0.,0.,0.,haze=.14,flood=.28)
    # Via dei Santi Quattro climbs to the Lateran. Behind it Via Merulana, and the Appia Nuova from the gate.
    town.avenue([spot(u,d) for u,d in ((2.6,13.),(1.4,22.),(.3,31.),(-.6,40.),(-1.1,45.))],1.5)
    town.avenue([spot(u,d) for u,d in ((-5.4,45.),(-9.,44.),(-13.,43.),(-16.,42.))],1.7)
    town.avenue([spot(u,d) for u,d in ((-.3,62.),(-.05,68.),(.1,74.),(.2,81.))],2.)

    def zona(x, d):
        """Which quarter lies at (x, d)."""
        u = across(x,d)
        if d<25. and -6.4<u<5.:
            return 'field'   # hidden by the arena
        if d<28. and (6.4<u<8.8 or 15.<u<21.5) or 39.<d<52. and 9.8<u<14.5:
            return 'field'   # lawns that leave the view of the monuments open
        if d<54. and u>13.5 or d<26. and 5.<u<10. or 15.<d<32. and -16.<u<-10.:
            return 'park'
        if d>62.:
            return 'field' if u>.7 else 'quarter'
        if d>36. and u>3.4:
            return rng.choice(('park','park','villas','field'))
        return rng.choice(('quarter','quarter','old'))

    sow = town.tree
    town.tree = lambda x,d,r,z=None: sow(x,d,.66*r,z) if d>12.7 else None   # none on the piazza
    row = town._row
    def lower(a, b, deep, floors, m, style, **more):
        """Keep the roofs down in front of the Lateran and its neighbours, and free of dormers."""
        m.k = max(m.k,2)
        x, d = .5*(a[0]+b[0]), .5*(a[1]+b[1])
        u = across(x,d)
        if .2<u<6. and d>40.:
            floors = 1,2,2
        elif -8.5<u<5. and d<48. or 5.<=u<9.5 and d<40.:
            floors = 2,2,3
        elif 9.5<u<14.5 and 24.<d<46.:
            floors = 2,2,3   # the Baths of Caracalla look over these
        elif d>58.:
            floors = 3,4,4,5
        row(a,b,deep,floors,m,style,**more)
    town._row = lower
    glim = Random(1870)
    for i in range(540):
        # Lit windows and roof terraces, all that is left of the farther streets at night.
        d = 32.+46.*glim.random()**.8
        if i%5 < 2:
            town.spark(*spot(glim.uniform(-23.,-7.),d),glim.uniform(2.8,5.2))
        else:
            town.spark(*spot(glim.uniform(-7.,10.),d),glim.uniform(1.6,3.2))
    walls = 'f0cf9a','e8b07a','dd9468','f3dfc0','e9c592','d8a27e','c98560'
    roofs = 'c9804e','b8673f','d19a68','a9613d','bf8a5e','c46f45'
    greens = '4b6230','63773a','3c5230','7b8446'
    town.fill(zona,where=lambda x,d: d<82.,floors=(3,4,4,5),roof=('hip','hip','gable','flat'),
              old=('gable','hip','gable'),walls=walls,roofs=roofs,trees=greens,rise=.2,pines=.34,cypress=.16,
              paving='b39c80',lawn='8b8a4c',crops=('9a9450','8f8c48','a89a58'),lit=.42,glow=.6,lamps=0,apron=.5)
    town.stats()

    # Umbrella pines by the clump: the Caelian, the Oppian hill, the Palatine and the road to Brindisi.
    draw, pines = Random(312), []
    def plant(u, d, h):
        x, d = spot(u,d)
        if d>12.6 and town.plots.fits(x,d,.6,.6) and all(hypot(x-a,d-b)>.55*h for a,b,*_ in pines):
            pines.append((x,d,town.ground(x,d),h))
    for u,d,wide,deep,n,h in ((9.5,17.5,.9,2.5,3,3.1),(5.2,36.,.7,3.5,5,2.7),(5.6,48.,1.5,5.,12,2.5),(9.4,40.,1.4,6.,9,2.9),
                              (2.8,47.,.5,3.,4,2.3),(16.4,34.,3.,4.,16,3.2),(21.,33.,1.5,4.,8,3.2),(-13.6,20.,2.4,3.,9,3.2),
                              (-10.6,33.,1.,3.,6,2.8),(-.6,46.5,.5,1.,3,2.1)):
        for _ in range(3*n):
            if n:
                k = len(pines)
                plant(u+draw.gauss(0.,.5)*wide,d+draw.gauss(0.,.5)*deep,h*draw.uniform(.82,1.15))
                n -= len(pines)>k
    for i in range(30):
        t = i/29
        for side in (-1,1):
            plant(6.9-3.1*t+side*(.3-.2*t)+draw.uniform(-.04,.04),71.+11.*t,(1.7-.4*t)*draw.uniform(.85,1.15))
    pineta('Pini',pines,753,('4a6130','5b7238','3d5430'),town.haze,town.sky)

    # Fields and sheepfolds outside the walls, under the arches of the Aqua Claudia.
    agro = bd.City('Agro Romano',52,near=78.,far=130.,top=.393,turn=-.3,shrink=.5,cell=(7.,7.6),storey=.36,pitch=.28,
                   street=.08,warp=.22,haze=(.24,.5),paint=77.)
    agro.base, agro.bumps = town.base, town.bumps
    agro.spark = lambda *place: None
    mesh('Valley • Agro Romano',[xyz(x,d,town.base(d)-.12) for d in range(76,136,4) for x in (-96.,96.)],
         [(2*i,2*i+1,2*i+3,2*i+2) for i in range(14)],bd._matter('a5985a',agro.haze,agro.sky))
    for n,u,d,yaw,h,seed in ((13,2.9,87.,.3,1.65,52),(8,-6.6,92.,.3,1.6,7)):
        x, d = spot(u,d)
        parts = settle(acquedotto(n,h,seed),yaw,fall(d))
        bd.put(parts,'Acqua Claudia',x,d,town.ground(x,d)-.1,yaw,haze=.2,flood=.26,paint=True)
    agro.fill(lambda x,d: rng.choices(('field','copse','villas'),(.68,.2,.12))[0],where=lambda x,d: d>79.,
              crops=('c0a55c','a9a456','8f9852','b8945a','cdb670'),paving='a39a5c',lawn='8d8d50',
              walls=('f1e0c2','e6bd8c'),roofs=('b5603f','a4543a'),trees=greens,floors=(1,2,2),rise=.2,
              pines=.3,cypress=.2,leafy=.6,lamps=0,glow=.05)

    # The Alban Hills are one worn volcano. The outer rim carries Tuscolo on the left and Castel Gandolfo
    # over the crater lake on the right. Monte Faete and Monte Cavo stand in the middle.
    monti = bd.hills('Monti Prenestini',[(-34,1.),(-27,1.3),(-22,1.7),(-18.5,1.4),(-15.5,1.86),(-12.6,1.55),(-10.3,2.05),(-8.4,1.5),
                                         (-6.4,1.05),(-3.,.8),(2.,.4),(12.,.1),(20.,.05),(34.,.1)],
                     d=214.,foot=.3935,haze=.76,sky=.3,rugged=.5,detail=.7,seed=16)
    cavo = bd.hills('Monte Cavo',[(-34,.02),(-5.,.2),(-2.8,.7),(-1.3,1.3),(-.35,1.74),(.25,1.84),(.7,1.76),(1.15,1.84),(1.9,1.56),
                                  (3.2,1.16),(5.,.78),(7.5,.44),(10.5,.2),(15.,.04),(34.,.02)],
                    d=200.,foot=.3935,haze=.56,sky=.12,detail=.75,seed=949)
    tuscolo = bd.hills('Tuscolo',[(-34,.1),(-14,.12),(-9.,.3),(-6.4,.66),(-4.5,1.1),(-3.1,1.46),(-2.1,1.38),(-1.1,1.02),(.2,.72),
                                  (1.6,.4),(3.4,.12),(34.,.02)],
                       d=186.,foot=.3937,haze=.44,sky=.08,detail=.75,seed=670)
    lago = bd.hills('Lago Albano',[(-34,.02),(-2.,.08),(.2,.4),(1.6,.84),(2.8,1.12),(3.7,1.06),(4.7,.86),(6.4,.62),(9.,.38),(12.5,.2),
                                   (18.,.05),(34.,.02)],
                    d=174.,foot=.3939,haze=.36,sky=.06,detail=.75,seed=426)
    colli = bd.hills('Campagna',[(-34,.5),(-26,.34),(-19,.56),(-13,.36),(-8,.5),(-4.6,.72),(-2.2,.62),(-.6,.74),(1.,.6),(2.4,.7),
                                 (3.8,.5),(5.4,.44),(9.,.26),(13.5,.4),(18.,.56),(24.,.4),(34.,.6)],
                     d=156.,foot=.3941,haze=.26,sky=.04,detail=.75,seed=21)
    for name,hill,air,places in (
            ('Tivoli e Palestrina',monti,.66,((-14.4,.5,20),(-7.7,.42,14),(-19.,.6,10))),
            ('Rocca di Papa',cavo,.5,((.55,.2,26),(-.5,.42,9))),
            ('Frascati',tuscolo,.42,((-2.3,.34,24),(-3.7,.4,14),(-5.2,.42,10),(-.7,.3,12))),
            ('Marino',lago,.36,((1.75,.12,18),(2.95,.02,14),(4.1,.1,16),(5.6,.2,8))),
            ('Ciampino',colli,.26,((-3.6,.12,10),(-.4,.1,12),(2.2,.08,12),(4.6,.1,8),(-9.,.1,12)))):
        p = city_parts()
        borgo(p,hill,places,len(name))
        bd.put(p,name,0.,0.,0.,haze=air,flood=.2,paint=True)
    # The papal palace with its two observatory domes on the rim, and the masts on the holy mountain.
    p = city_parts()
    p.block(0,0,.1,1.05,.4,.6,'f0dcb4')
    for x in (-.32,.3):
        lathe(p,x,0,[(.38,.13),(.5,.13),(.6,.09),(.64,.01)],'c9d2d2',8)
    bd.put(p,'Castel Gandolfo',*lago.crest(3.05),.1,haze=.36,flood=.4,paint=True)
    p = city_parts()
    for x,h in ((-.45,.6),(0.,1.05),(.38,.75)):
        p.tube((x,0,-.2),(x,0,h),.035,'c9b8b0',.02,n=4)
        p.block(x,-.05,h,.11,.06,.11,bd._spark('ff4a2e',5.))
    bd.put(p,'Monte Cavo • antenne',*cavo.crest(1.12),0.,haze=.45,paint=True)


verso_i_castelli()

# The kit has copied its materials by now. Fade the houses round the piazza with the scene's own haze.
for alias in ['cream','ochre','rose','sandstone','white','terracotta','stone',
              'tile','redtile','joinery','cool','smoke','honey','amber','curtain','brick','bottle']:
    haze(city_material(alias))

"""A late-autumn view over the Old Town to Edinburgh Castle.

The camera stands above Victoria Street and looks due west, bearing 270 degrees: the Half Moon Battery and
the palace face it, the Royal Mile with St Giles' and the black steeple of the Tolbooth Kirk (The Hub) comes
down on the right, and the south lies on the left. The sun sets left of the castle, as it does in November.
Behind the rock, from the left: the Pentland Hills, the steeples of Bruntsfield and the West End, Corstorphine
Hill, the New Town above Princes Street, the Firth of Forth with its bridges and the Ochil Hills.
"""

from hillside import aim_camera, color, foliage, key, moments, palettes
from math import atan, hypot, sqrt, tan
from random import Random

import numpy as np

# Look over the curved shopfronts to the battlements on Castle Rock.
# The street, town houses and palace share the same 1:4 miniature scale.
aim_camera(xyz(0,-188.179,60.782),15.8)
import backdrop as bd   # reads the camera
east_axis=xyz(1,0,0)
north_axis=xyz(0,1,0)
bend=-.317
street_x=xyz(cos(bend),sin(bend),0)
street_d=xyz(-sin(bend),cos(bend),0)
market=xyz(.089,-10.617,.305)


def plan(point):
    return point.dot(east_axis),point.dot(north_axis)


def on_street(x,d):
    return market+street_x*x+street_d*d


# Sandstone courses use local object coordinates on each building. Add fine
# grain to the faces independently of the wider variation between the stones.
def ashlar(name, warm, cool, mortar, course):
    stone = surface(name,warm,.72)
    nt = stone.node_tree
    shader = nt.nodes['Principled BSDF']
    local = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    axes = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(local,axes.inputs[0])
    run = nt.nodes.new('ShaderNodeMath')
    run.operation = 'ADD'
    for i in (0,1):
        nt.links.new(axes.outputs[i], run.inputs[i])
    uv = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(run.outputs[0],uv.inputs[0])
    nt.links.new(axes.outputs[2],uv.inputs[1])
    bed = nt.nodes.new('ShaderNodeTexBrick')
    nt.links.new(uv.outputs[0],bed.inputs[0])
    for k, v in [('Color1',color(warm)), ('Color2',color(cool)), ('Mortar',color(mortar)),
                 ('Scale',1.),('Brick Width',course*2.32),('Row Height',course),
                 ('Mortar Smooth',.88), ('Mortar Size',course*.039)]:
        bed.inputs[k].default_value = v
    dust = nt.nodes.new('ShaderNodeTexNoise')
    dust.inputs['Scale'].default_value = 1.83/course
    dust.inputs['Detail'].default_value = 3.8
    nt.links.new(local,dust.inputs[0])
    soften = nt.nodes.new('ShaderNodeMixRGB')
    soften.blend_type='MULTIPLY'
    soften.inputs[0].default_value=.53
    nt.links.new(bed.outputs[0],soften.inputs[1])
    nt.links.new(dust.outputs['Fac'],soften.inputs[2])
    nt.links.new(soften.outputs[0],shader.inputs['Base Color'])
    depth = nt.nodes.new('ShaderNodeBump')
    depth.invert=True
    depth.inputs['Distance'].default_value=.056*course
    depth.inputs['Strength'].default_value=.49
    nt.links.new(bed.outputs[1],depth.inputs['Height'])
    nt.links.new(depth.outputs[0],shader.inputs['Normal'])
    return stone


keep = ashlar('Battered freestone','c0ad96','958777','7d7164',.093)
rampart = ashlar('Rampart blocks','c5b29b','8b7e70','7a706a',.122)
lintel = surface('Hewn ashlar','d6ba97',.81,texture=('a59078',(3,3,6),.021))
cap = surface('Weathered cap','ae9f8a',.79,texture=('786b62',(5,5,8),.019))
slate = surface('Ballachulish slate','5b6672',.39,.12,('192333',(3,3,10),.012))
lead = surface('Lead flashing','485058',.44,.47)
iron = surface('Cast iron','252830',.34,.61)
recess = surface('Window reveals','241f23',.72)
glass = surface('Castleglass','344051',.24,.42)
glow = surface('Castle candles','ffc375',.42,.08,glow=2.5)
soot = surface('Chimney stacks','8e7b68',.81,texture=('54483c',(5,5,8),.012))
blue = surface('Saltire blue','134b94',.69)
white = surface('Flag linen','fdf7e7',.63)

# Batch the fine trim and steps by collection for both Cycles and the studio.
box_faces = [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
class Details:
    def __init__(self):
        self.points, self.faces, self.slots, self.index = [], [], {}, []

    def shape(self, points, faces, mat):
        base=len(self.points)
        self.points.extend(points)
        self.faces.extend(tuple(base+i for i in f) for f in faces)
        self.index.extend([self.slots.setdefault(mat,len(self.slots))]*len(faces))

    def prism(self,p,x,d,z,mat):
        self.shape([p+x*i+d*j+z*k for k in (-.5,.5) for j in (-.5,.5)
                    for i in (-.5,.5)],box_faces,mat)

    def beam(self,a,b,radius,mat,sides=6,top=None):
        axis=b-a
        x=axis.orthogonal().normalized()
        y=axis.normalized().cross(x)
        rim=[x*cos(i*2*pi/sides)+y*sin(i*2*pi/sides) for i in range(sides)]
        points=[a+v*radius for v in rim]+[b+v*(radius if top is None else top) for v in rim]
        faces=[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
        self.shape(points,faces+[tuple(reversed(range(sides))),tuple(range(sides,2*sides))],mat)

    def emit(self,name,rounding=0):
        if not self.points: return
        obj=mesh(name,self.points,self.faces,list(self.slots),False,self.index)
        if rounding:
            mod=obj.modifiers.new('Soft arrises','BEVEL')
            mod.width=rounding
            mod.segments=1
            mod.use_clamp_overlap=False
        self.__init__()
        return obj


detail=Details()
solids=[]
surfaces=[]
class Front:
    """Local x along the wall, positive d into the building."""
    cuts=(0.,0.)
    def __init__(self,x,d,z,a=0):
        self.o=xyz(x,d,z)
        self.x=xyz(cos(a),sin(a),0)
        self.d=xyz(-sin(a),cos(a),0)
        self.a=a

    def end(self,side,w,length):
        cut=self.cuts[side>0]
        f=Front(0,0,0,self.a+side*pi/2-atan(cut))
        f.o=self.p(side*w/2+cut*length/2,length/2,0)
        return f

    def edge(self,side,w,d,z):
        return self.p(side*w/2+self.cuts[side>0]*d,d,z)

    def p(self,x,d,z):
        return self.o+self.x*x+self.d*d+up*z

    def part(self,x,d,z,w,l,h,mat):
        detail.prism(self.p(x,d,z),self.x*w,self.d*l,up*h,mat)

    def block(self,x,d,z,w,l,h,mat,r=.012):
        solids.append((self.p(x,d,z),(w,l,h),mat,r,self.a-yaw))


# Keep the upper flag clear of the 20:9 phone crop. The whole crag, its
# planting and the floodlights share the same elevation datum.
castle_level=2.62


def saltire(x,d,z,h,w=None):
    # Fit the white diagonal bands to the same billowing surface as the linen.
    anchor=xyz(x,d,z+castle_level)
    detail.beam(anchor,anchor+up*h,h*.009,iron,9)
    ball(anchor+up*h,(h*.019,)*3,'Brass')
    w=w or h*.66
    vs,fs,ids=[],[],[]
    prior=[]
    for i in range(41):
        t=i/40
        center=min(t,1-t)
        levels=[0,max(0,center-.077),min(.5,center+.077)]
        levels+=list(1-k for k in reversed(levels))
        column=[]
        for j,v in enumerate(levels):
            # At a diagonal crossing two band edges coalesce. Join them to
            # the same vertex instead of leaving a collapsed quad in the flag.
            if j and v==levels[j-1]:
                column.append(column[-1])
            else:
                column.append(len(vs))
                wave=sin(t*7.41-v*.71)
                vs.append(anchor+xyz(t*w,w*t*(.17*wave+.07),h*.962-w*(.618*v+.12*t-.049*wave*t)))
            if i and j:
                face=tuple(dict.fromkeys((prior[j-1],prior[j],column[j],column[j-1])))
                if len(face)>2:
                    fs.append(face)
                    ids.append(int(j in (2,4)))
        prior=column
    mesh('Saltire',vs,fs,[blue,white],True,ids)['breeze'] = 1.0
    lamp('Flag light',anchor+xyz(-.274,-1.892,h*.754),5.571,.844,'e3ebff',
         anchor+xyz(w*.517,0,h-w*.341))


group('10  •  Castle Rock')
def volcanic(name,warm,shade):
    # Deposit golden gorse on flatter shelves. The high-frequency erosion
    # field breaks up the transition independently of the rock mesh.
    m=surface(name,warm,.8,texture=(shade,(2.17,2.25,1.39),.179))
    nt=m.node_tree
    bs=nt.nodes['Principled BSDF']
    stone=bs.inputs['Base Color'].links[0].from_socket
    coord=nt.nodes.new('ShaderNodeTexCoord')
    bands=nt.nodes.new('ShaderNodeTexNoise')
    bands.inputs['Scale'].default_value=6.13
    bands.inputs['Detail'].default_value=4.21
    nt.links.new(coord.outputs['Object'],bands.inputs[0])
    # Hairline joints vary in width and meet at slight angles. A warped
    # distance field adds these to the mineral, beneath the moss cover.
    warp=nt.nodes.new('ShaderNodeVectorMath')
    warp.operation='SCALE'
    warp.inputs['Scale'].default_value=.094
    nt.links.new(bands.outputs['Color'],warp.inputs[0])
    sample=nt.nodes.new('ShaderNodeVectorMath')
    sample.operation='ADD'
    nt.links.new(coord.outputs['Object'],sample.inputs[0])
    nt.links.new(warp.outputs[0],sample.inputs[1])
    fractures=nt.nodes.new('ShaderNodeTexVoronoi')
    fractures.feature='DISTANCE_TO_EDGE'
    fractures.inputs['Scale'].default_value=2.13
    nt.links.new(sample.outputs[0],fractures.inputs[0])
    joint=nt.nodes.new('ShaderNodeMapRange')
    joint.inputs['From Min'].default_value=.006
    joint.inputs['From Max'].default_value=.071
    joint.inputs['To Min'].default_value=.645
    nt.links.new(fractures.outputs[0],joint.inputs[0])
    eroded=nt.nodes.new('ShaderNodeVectorMath')
    eroded.operation='SCALE'
    nt.links.new(stone,eroded.inputs[0])
    nt.links.new(joint.outputs[0],eroded.inputs['Scale'])
    stone=eroded.outputs[0]
    normal=nt.nodes.new('ShaderNodeNewGeometry')
    axes=nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(normal.outputs['Normal'],axes.inputs[0])
    field=nt.nodes.new('ShaderNodeMath')
    field.operation='MULTIPLY_ADD'
    nt.links.new(bands.outputs['Fac'],field.inputs[0])
    field.inputs[1].default_value=.84
    nt.links.new(axes.outputs[2],field.inputs[2])
    distribution=nt.nodes.new('ShaderNodeMapRange')
    distribution.inputs['From Min'].default_value=.865
    distribution.inputs['From Max'].default_value=1.28
    nt.links.new(field.outputs[0],distribution.inputs[0])
    grass=nt.nodes.new('ShaderNodeValToRGB')
    a,b=grass.color_ramp.elements
    a.position,b.position=.31,.72
    a.color,b.color=color('3a4525'),color('bb9f51')
    nt.links.new(bands.outputs[0],grass.inputs[0])
    blend=nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(distribution.outputs[0],blend.inputs[0])
    nt.links.new(stone,blend.inputs[1])
    nt.links.new(grass.outputs[0],blend.inputs[2])
    nt.links.new(blend.outputs[0],bs.inputs['Base Color'])
    bump=nt.nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.081
    bump.inputs['Strength'].default_value=.55
    nt.links.new(bands.outputs[0],bump.inputs['Height'])
    nt.links.new(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    return m


basalt=volcanic('Dolerite','7d736b','222631')
moss=volcanic('Mossy dolerite','8c875f','303126')


def ledge(a,t):
    # A volcanic plug with fluted vertical fractures, eroded shoulders and
    # ledges. Increase the radius more quickly near the base of the crag.
    u=a+.019*sin(4.73*t+3*a)+.184*t
    faceting=abs(sin(16*u+2.1*cos(8*u)))+.41*abs(sin(41*u+1.41*sin(7*u)))
    r=.928+.044*sin(8*u)+.04*cos(14*u)+.029*cos(29*u)+.063*faceting
    r+=.008*sin(96*u-2*t)+.011*sin(139*u+11*t)+.005*sin(211*u)
    knee=exp(-((t-.493-.156*sin(5*u)-.042*cos(11*u))/.08)**2)
    toe=exp(-((t-.29-.076*cos(14*u))/.066)**2)
    r+=.129*knee+.066*toe-.058*exp(-((t-.704)/.12)**2)
    x=-.77+cos(a)*(8.13+8.49*(1-t))*r
    d=23.6+sin(a)*(5.75+7.33*(1-t))*r
    z=-7.2+t*(11.27+1.34*sin(a*3.+1.18)*(1-t))
    z+=(1-.412*t)*(.52*cos(7*u)+.151*sin(18*u+t*19)+.086*cos(55*u+t*47))
    z+=.033*cos(137*u+53*t)
    return xyz(x,d,z+castle_level)


def crag():
    vs,fs,ids=[],[],[]
    steps,rows=437,77
    for j in range(rows):
        t=j/(rows-1)
        for i in range(steps):
            a=2*pi*i/steps
            vs.append(ledge(a,t))
        if j:
            for i in range(steps):
                k=j*steps+i
                l=j*steps+(i+1)%steps
                face=(k-steps,l-steps,l,k)
                fs.append(face)
                normal=(vs[l]-vs[k]).cross(vs[k]-vs[k-steps]).normalized()
                ids.append(int(normal.z>.612+.053*sin(i*.23+t*5)))
    fs.append(tuple(range((rows-1)*steps,rows*steps)))
    ids.append(1)
    rock=mesh('Castle Rock • dolerite',vs,fs,[basalt,moss],True,ids)
    rock.data.set_sharp_from_angle(angle=.57)


def shard(p,tangent,outward,w,h,tilt):
    # A fissured column splits into a rough base and a sloping cap. Each
    # cluster shares a bedding angle but the cracks stop at different heights.
    ring=[(-1,-1.46),(.82,-1.56),(1,.13),(.61,.83),(-.19,1.),(-.82,.71)]
    core=[(x*rand(.85,1.16),y*rand(.84,1.19)) for x,y in ring]
    n=len(core)
    strike=rand(-.19,.14)
    k=rand(-.27,.22)
    points=[]
    for level,scale in [(-.869,.818),(k,1.),(.391,.772),(.54,.587)]:
        center=p+up*(h*level)+tangent*(tilt*h*level)-outward*(.258*h*level)
        for x,y in core:
            q=center+(tangent*x+outward*y)*(w*scale*rand(.861,1.116))
            points.append(q+up*(x*strike+w*rand(-.065,.065)))
    faces=[]
    for j in range(3):
        for i in range(n):
            a=j*n+i
            b=j*n+(i+1)%n
            faces.extend([(a,a+n,b+n),(a,b+n,b)])
    faces.extend([tuple(range(n)),tuple(reversed(range(3*n,4*n)))])
    detail.shape(points,faces,basalt)


sprigs=[]


def outcrops():
    rng.seed(642)
    for a,t,width,tilt in [
        (-2.87,.59,1.22,-.42),(-2.67,.71,.97,-.46),(-2.45,.55,.85,.39),
        (-2.47,.811,.67,-.14),(-2.21,.8,1.19,.42),(-2.013,.631,.74,.19),
        (-1.96,.749,.81,.43),(-1.82,.866,.639,.26),(-1.72,.692,.94,-.29),
        (-1.58,.737,.856,-.42),(-1.441,.81,.81,-.31),(-1.34,.61,1.12,-.476),
        (-1.27,.76,.82,.167),(-1.039,.69,1.53,.43),(-.891,.499,.897,.636),
        (-.776,.742,.921,.152),(-.671,.535,1.272,.648),(-.46,.766,.932,.25),
        (-.188,.586,.93,-.53),(-.08,.641,1.24,-.26)]:
        out=xyz(cos(a),sin(a),0)
        tangent=xyz(-sin(a),cos(a),0)
        for i in range(7):
            frac=(i-3)/3
            b=a+.142*frac*width
            depth=t+frac*rand(-.06,.046)
            if i in (0,1,4,6):
                sprigs.append((b,depth+.045,width*.542))
            width_i=rand(.242,.566)*width
            h=min((.997-depth)*17,rand(1.31,2.47)*width)
            p=ledge(b,depth)+out*rand(-.12,.23)
            shard(p,tangent,out,width_i,h,tilt+rand(-.159,.157))
            for sign in (-1,1):
                q=p+(out*.661+tangent*sign*.469)*width_i-up*h*rand(.073,.397)
                shard(q,tangent,out,width_i*rand(.312,.71),h*rand(.293,.628),tilt*.69)
    detail.emit('Tilted faces of the dolerite plug')


def slot(front,x,v,z,w,h,mat,side=False):
    pane=front.part
    def part(dx,d,y,width,depth,height,m):
        if side: pane(x-d,v+dx,z+y,depth,width,height,m)
        else: pane(x+dx,v+d,z+y,width,depth,height,m)
    part(0,-.004,0,w+.042,.022,h+.055,recess)
    part(0,-.017,0,w,.011,h,mat)
    part(0,-.038,-h/2-.027,w+.108,.087,.046,lintel)
    part(0,-.029,h/2+.031,w+.077,.067,.05,cap)
    part(0,-.028,.038,w,.019,.019,lead)
    part(0,-.028,0,.017,.018,h,lead)


def peaked(front,w,l,z,h,mat,end):
    # Pitched roof with independently shaded stone gables.
    ridge=[front.p(x,d,z+y) for x in (-w/2,w/2) for d,y in ((0,0),(l,0),(l/2,h))]
    mesh('Great hall roof',ridge,[(0,1,2),(3,5,4),(0,3,5,2),(2,5,4,1)],
         [mat,end],False,[1,1,0,0])
    detail.beam(ridge[2],ridge[5],.038,lead,8)


def corner_turret(p,r,z):
    rod(p-up*.46,p,r*.33,cap,r,16)
    rod(p,p+up*.068,r*1.06,lintel,n=16)
    rod(p+up*.067,p+up*z,r,keep,n=16)
    rod(p+up*z,p+up*(z+.073),r*1.14,lead,n=16)
    rod(p+up*(z+.072),p+up*(z+.91),r*1.12,slate,.019,16)
    detail.beam(p+up*(z+.88),p+up*(z+1.06),.018,'Brass')
    ball(p+up*(z+1.051),(.035,)*3,'Brass')
    for i in range(6):
        a=pi/3*i
        dx,d=cos(a)*r,sin(a)*r
        detail.prism(p+xyz(dx,d,z*.58),xyz(-sin(a),cos(a),0)*.077,xyz(cos(a),sin(a),0)*.024,up*.16,recess)


def palace_bay(f,u,h):
    # A deep gabled oriel on the royal apartments. Its roof cuts into the
    # main slope below the flagpole, with carved skews on either side.
    f.part(u,-.078,h*.576,.856,.231,h*.929,keep)
    for v in (h-.836,h-1.676,h+.009):
        f.part(u,-.122,v,.979,.277,.071,lintel)
    for j in range(3):
        for k in (-1,1):
            slot(f,u+.19*k,-.191,h-.421-.839*j,.193,.448,glow if (j+k)%3==0 else glass)
    pts=[f.p(u+x,d,h+v) for d,peak in ((-.225,1.079),(1.194,.761))
         for x,v in ((-.521,.041),(.521,.041),(0,peak))]
    detail.shape(pts,[(0,1,2)],keep)
    detail.shape(pts,[(0,2,5,3),(2,1,4,5)],slate)
    for i in (0,1):
        detail.beam(pts[i],pts[2],.054,lintel,4)
    for side in (-1,1):
        p=f.p(u+side*.437,-.204,h-.753)
        detail.beam(p,p+up*.882,.061,cap,7)
        detail.beam(p+up*.874,p+up*1.151,.078,lead,6,.011)
    p=f.p(u,-.226,h+.31)
    detail.beam(p,p-f.d*.05,.162,lintel,12)
    detail.beam(p-f.d*.049,p-f.d*.069,.104,glass,12)
    detail.beam(pts[2],pts[2]+up*.186,.031,"Brass",6,.009)


def hall(x,d,z,w,l,h,a,n,bartizans=False):
    front=Front(x,d,z+castle_level,a)
    p,part=front.p,front.part
    front.block(0,l/2,h/2,w,l,h,keep,.024)
    for v in [.16,h-1.677,h-.839,h-.055]:
        part(0,l/2,v,w+.084,l+.09,.084,cap if v<1 else lintel)
    peak=min(.84,l*.36)
    peaked(front,w+.08,l,h,peak,slate,keep)
    for i in range(n):
        u=(i+.5)*w/n-w/2
        for j in range(3):
            slot(front,u,0,h-.42-.839*j,.196,.42,choose([glow,glass,glass,glass]))
        if i%2==1:
            part(u,.18,h+.143,.37,.345,.34,keep)
            part(u,-.004,h+.126,.174,.031,.235,glass)
            top=[p(u+dx,v,h+.292+dz) for v in (-.054,.508) for dx,dz in ((-.248,0),(.248,0),(0,.245))]
            detail.shape(top,[(0,1,2),(0,2,5,3),(1,4,5,2)],slate)
    for i in range(3):
        for j in range(3):
            slot(front,w/2,(i+.5)*l/3,h-.433-.839*j,.191,.405,choose([glow,glass,glass]),True)
    for i in range(max(2,int(w/1.36))):
        u=(i+.26)*w/max(2,int(w/1.36))-w/2
        part(u,l*.56,h+peak,.245,.243,.81,soot)
        part(u,l*.56,h+peak+.414,.309,.283,.061,cap)
        for side in (-1,1):
            part(u+side*.062,l*.56,h+peak+.495,.075,.095,.15,soot)
    if n==7:
        palace_bay(front,.69,h)
    if bartizans:
        for side in (-1,1):
            corner_turret(p(side*w*.5,0,h-.69),.227,.81)


def curtain(a,b,top,base=2.15,crenels=True):
    x,d=a
    angle=atan2(b[1]-d,b[0]-x)
    span=((b[1]-d)**2+(b[0]-x)**2)**.5
    f=Front(x,d,top+castle_level,angle)
    f.block(span/2,.32,(base-top)/2,span+.062,.64,top-base,rampart)
    f.part(span/2,.313,.007,span+.14,.749,.105,cap)
    f.part(span/2,.313,-.34,span+.085,.694,.055,lintel)
    count=max(1,round(span/.54))
    for i in range(count):
        u=span*(i+.5)/count
        if crenels: f.part(u,.29,.132,.296,.61,.27,rampart)
        if not i%2:
            f.part(u,-.009,-.22,.094,.052,.155,recess)
    return f


def battery(x,d,r,z):
    center=xyz(x,d,z+castle_level)
    def ring(bottom,high,radius,mat,tip=None):
        return rod(center+up*bottom,center+up*high,radius,mat,tip,n=56)
    ring(-4.37,-1.2,r+.41,rampart,r)
    ring(-1.2,0,r,rampart)
    for low,h,size in [(-1.27,.094,.069),(-.35,.068,.047),(0,.096,.086)]:
        ring(low,low+h,r+size,cap)
    for i in range(19):
        a=-pi+.042+(pi-.084)*i/18
        n=xyz(cos(a),sin(a),0)
        u=xyz(-sin(a),cos(a),0)
        p=center+n*r
        detail.prism(p-n*.157+up*.181,u*.214,n*.336,up*.192,keep)
        if i%3==1:
            detail.prism(p-up*.56,u*.172,n*.056,up*.248,recess)
            detail.beam(p-up*.578,p+n*.16-up*.571,.056,iron)


def castle():
    rng.seed(602)
    hall(-2.91,20.45,4.58,4.83,2.48,3.58,-.363,7,True)
    hall(.8,21.56,4.72,3.21,2.08,3.09,.321,5)
    hall(-5.31,23.3,4.21,2.29,1.78,3.15,.16,3,True)
    hall(3.45,22.33,4.09,2.42,1.69,2.89,-.419,3)
    hall(3.01,25.12,4.14,2.73,2.34,2.86,.326,4)
    edges=[(-7.7,22.51),(-6.4,19.74),(-3.95,18.63),(-1.45,18.16),
           (2.36,17.91),(4.7,18.8),(6.01,20.1),(7.35,20.5)]
    for i,(a,b) in enumerate(zip(edges,edges[1:])):
        curtain(a,b,[4.41,4.86,5.17,5.35,4.79,4.37,4.07][i])
    # Return both arms of the curtain along the crag. Its inner walk and
    # parapets are visible from the elevated camera and the wide view.
    outer=[edges[-1],(7.44,23.44),(6.18,26.37),(2.47,28.13),
           (-2.723,28.476),(-6.455,26.974),(-8.13,25.246),edges[0]]
    for a,b in zip(outer,outer[1:]):
        curtain(a,b,4.401)
    for x,d in [(6.23,26.3),(-6.386,26.912)]:
        p=xyz(x,d,4.451+castle_level)
        rod(p-up*2.48,p,.511,rampart,.459,n=16)
        rod(p,p+up*.117,.499,cap,n=16)
        for i in range(8):
            a=i*pi/4
            detail.prism(p+xyz(.391*cos(a),.391*sin(a),.223),
                         xyz(.186*cos(a),.186*sin(a),0),
                         xyz(-.176*sin(a),.176*cos(a),0),up*.232,rampart)
    battery(1.48,20.11,2.53,5.91)
    for x,d,z in [(-6.43,19.88,5.02),(-3.71,18.73,5.32),(4.61,18.87,4.96)]:
        p=xyz(x,d,z+castle_level)
        rod(p-up*2.1,p,.337,rampart,.286,n=16)
        rod(p,p+up*.106,.337,cap,n=16)
        rod(p+up*.104,p+up*.384,.325,slate,.024,16)
    saltire(-2.27,21.72,8.89,1.75)
    saltire(5.01,19.61,4.33,3.042,1.154)
    for source,target,power in [
        ((-3.23,19.95,10.228),(-1.62,21.7,10.23),8),
        ((-5.31,19.41,5.25),(-4.63,21.03,7.31),31),
        ((-2.63,18.731,5.64),(-2.84,20.81,7.41),43),
        ((.837,19.317,6.731),(.98,21.84,7.26),23),
        ((5.669,19.679,5.941),(3.39,22.73,6.74),32),
        ((-5.33,16.7,3.87),(-4.71,18.89,4.91),29),
        ((.517,15.624,3.677),(1.47,18.13,5.41),57),
        ((4.23,16.112,3.629),(4.36,18.63,4.61),49),
        ((6.21,17.49,3.981),(5.93,20.25,4.43),23)]:
        offset=up*castle_level
        lamp('Castle illumination',xyz(*source)+offset,power,1.24,'ffba6d',xyz(*target)+offset)


rock_start=set(sc.objects)
crag()
outcrops()
castle()
detail.emit('Palace • courses and mullions',.004)


def primary():
    # Flush each block of buildings before moving on to the next district.
    group('09  •  Royal Mile silhouettes')
    for item in solids:
        box(*item)
    for item in surfaces:
        mesh(*item)
    solids.clear()
    surfaces.clear()


primary()
rock=set(sc.objects)-rock_start

# At the head of the close the road bends behind a retaining wall.
# Stone setts follow the curve, with a slight camber and two paved footways.
granite=surface('Curb granite','c29c75',.49,texture=('917761',(5,6,8),.037))
marls=surface('Sandstone flags','d8b387',.57,texture=('8b715e',(3,4,6),.025))
setts=[surface('Setts '+str(i),a,.285+i*.044,.16,(b,(5,6,8),.029))
       for i,(a,b) in enumerate([('a58266','715342'),('b39a80','694b3a'),
                                 ('c2a385','7f6651'),('998577','665343'),
                                 ('ac8e73','84684f')])]
west=[(-13.13,-30),(-8.55,-17.3),(-2.62,-9.27),(1.49,-4.65),
      (4.25,-.26),(5.54,4.15),(5.32,8.33),(3.55,12.2)]
east=[(13.3,-32),(9.79,-24.4),(7.73,-16.4),(7.24,-12.71),
      (8.18,-8.11),(10.72,-2.23),(12.41,5.44),(15.74,12.2)]


def height(d):
    return -9.52+.139*d-.00079*d*d


def verge(path,d):
    j=0
    while j+2<len(path) and d>path[j+1][1]:
        j+=1
    a,b=path[j],path[j+1]
    l=b[1]-a[1]
    if d<a[1]:
        # Continue the curb past the last tenement, easing into a straight
        # approach instead of extrapolating the cubic around another bend.
        return a[0]+(b[0]-a[0])/l*11*(exp((d-a[1])/11)-1)
    t=(d-a[1])/l
    q,r=path[max(j-1,0)],path[min(j+2,len(path)-1)]
    u=l*(b[0]-q[0])/(b[1]-q[1])
    v=l*(r[0]-a[0])/(r[1]-a[1])
    return a[0]+(b[0]-a[0])*t*t*(3-2*t)+t*(1-t)*(u*(1-t)-v*t)


def gutter(d):
    return (verge(west,d)+1.17+2.91/(1+exp(.186*(d+16.6))),
            verge(east,d)-.91-1.03/(1+exp(.216*(d+15.1))))


def sett(s,t,a,b,mat):
    def point(r,d):
        d+=(.5-r)*2.23*exp(-((d+8)/9.9)**2)+.68*r*(1-r)
        l,h=gutter(d)
        return xyz(l+(h-l)*r,d,height(d)+.106*(1-(2*r-1)**2))
    offset=up*rand(-.016,.032)
    top=[point(r,d)+offset for d in (a,b) for r in (s,t)]
    detail.shape([p-up*.23 for p in top]+top,box_faces,mat)


def footstone(side,start,end,a,b,high,mat):
    off=rand(-.004,.009)
    top=[xyz(gutter(d)[side]+u*(2*side-1),d,height(d)+high+off)
         for d in (a,b) for u in ((start,end) if side else (end,start))]
    detail.shape([p-up*.27 for p in top]+top,box_faces,mat)


def causeway():
    group('11  •  Granite setts')
    rng.seed(426)
    # The setts open onto the upper end of the Grassmarket.
    d=-47.
    while d<13:
        span=gutter(d)[1]-gutter(d)[0]
        n=int(span/.41)
        stagger=rand(.22,.78)
        step=rand(.228,.285)
        for j in range(n+1):
            s=max(0,(j-stagger)/n)+.006/span
            t=min(1,(j+1-stagger)/n)-.006/span
            sett(s,t,d+.005,d+step-.004,choose(setts))
        d+=step
    detail.emit('Coursed granite setts',.047)
    for side in (0,1):
        for j in range(7 if not side else 5):
            d=-47.+rand(-1.1,0)
            while d<13:
                step=rand(.774,1.147)
                edge=-.083 if not j else .236+.779*(j-1)
                footstone(side,edge+.009,edge+(.31 if not j else .77),d+.007,d+step-.007,
                          .156 if not j else .14,granite if j%3==0 else marls)
                d+=step
        # Larger sandstone flags cover the forecourts outside the kerbs.
        start = .236+.779*(6 if not side else 4)
        for j in range(7):
            d=-47.+rand(-1.4,0)
            while d < -20:
                step=rand(.97,1.56)
                edge=start+j*1.23
                footstone(side,edge+.009,edge+1.219,d+.009,d+step-.009,.14,
                          granite if j in (0,7,18) else marls)
                d+=step
    detail.emit('Curb and paving flags',.021)


street_start = set(sc.objects)
causeway()

# Tenements. Copings, cills, dividing rails and hipped slate valleys are all
# local to each facade, so the houses can fan out around the bend.
freestone=[
    ashlar('Honey sandstone','cfaf89','967d66','726155',.476),
    ashlar('Grey sandstone','b7a48b','847568','6f604f',.422),
    ashlar('Old sandstone','b8a289','896a54','675447',.37),
    ashlar('Pale sandstone','dfbf9d','af947d','8c7566',.334)]
quoin=surface('Scabbled dressings','d5b999',.82,texture=('927659',(3,5,4),.023))
putty=surface('Window putty','edd1a5',.49)
sash=surface('Sash timber','a37b52',.56,texture=('674a39',(4,3,.6),.017))
shadow=surface('Inner panels','53382d',.62)
pot=surface('Chimney clay','d0915d',.6,texture=('7d4c33',(5,5,3),.029))
def luminous(name,lit,shade,glow):
    mat=surface(name,lit,.31,.09,(shade,(.67,.58,.42),.003),glow)
    tree=mat.node_tree
    shader=tree.nodes['Principled BSDF']
    tint=shader.inputs['Base Color'].links[0].from_socket
    # Sky reflections replace most of the amber tint in strong daylight.
    reflected=tree.nodes.new('ShaderNodeMixRGB')
    reflected.inputs[1].default_value=color('40546a')
    tree.links.new(tint,reflected.inputs[2])
    tree.links.new(reflected.outputs[0],shader.inputs['Base Color'])
    inside=tree.nodes.new('ShaderNodeVectorMath')
    inside.operation='SCALE'
    tree.links.new(tint,inside.inputs[0])
    tree.links.new(inside.outputs[0],shader.inputs['Emission Color'])
    for frame,phase in moments:
        opacity,gain={'day':(.071,.107),'evening':(.557,.971),'dusk':(.616,1.),
                      'night':(.673,1.),'dawn':(.363,.633)}[phase]
        if name=='Shop displays':
            opacity=.635+.355*opacity
            gain=.524+.466*gain
        key(reflected.inputs[0],'default_value',opacity,frame)
        key(inside.inputs['Scale'],'default_value',gain,frame)
    return mat


warm=luminous('Hearth glow','ffc15e','d56928',2.04)
cool=surface('Sky reflection','556375',.22,.37)
dull=luminous('Shaded panes','c47841','774230',1.26)
sills=[quoin,cap,lintel]
tiles=[surface('Slate course '+str(i),tone,.49,.15,(shade,(4,5,13),.017))
       for i,(tone,shade) in enumerate([('535e6c','2d3540'),('48576a','2f3443'),('646877','2e303c')])]


def sash_window(f,x,z,w,h,casing,lit=None,deep=False):
    m=lit if lit is not None else choose([warm,warm,dull,cool,glass])
    def add(u,v,y,width,depth,height,mat):
        f.part(x+w*u,w*v,z+h*y,w*width,w*depth,h*height,mat)
    # Recessed reveal, balance sash, cross rail, mullions, projecting cill.
    add(0,-.037,0,1.154,.081,1.056,recess)
    add(0,-.081,0,1,.031,1,m)
    if m==warm or m==dull:
        add(-.346,-.103,-.071,.131,.016,.852,choose([warm,dull]))
    for col in (-.487,.487):
        add(col,-.116,0,.058,.064,1.01,putty)
        add(col*1.208,-.101,0,.133,.203,1.113,casing)
    add(0,-.114,0,.038,.038,1,sash)
    add(0,-.124,.036,1.036,.039,.041,sash)
    for row in (-.46,-.219,.267,.474):
        add(0,-.114,row,.953,.038,.017,putty)
    add(0,-.143,-.57,1.455,.287,.084,casing)
    add(0,-.118,.56,1.408,.227,.103,casing)
    if deep:
        add(0,-.141,.61,1.48,.29,.042,lintel)
        for side in (-1,1):
            add(side*.541,-.099,-.655,.126,.171,.122,cap)


def chimney(f,x,d,z,w,h,n):
    # Clay chimney cans, each with a lip and dark open mouth.
    f.block(x,d,z+h*.49,w,w*.446,h*1.06,soot)
    f.part(x,d,z+h*.93,w*1.066,w*.49,w*.094,cap)
    f.part(x,d,z+h,w*1.1,w*.526,w*.059,quoin)
    for i in range(n):
        r=min(.163,w/n*.315)
        p=f.p(x+((i+.5)/n-.5)*w,d,z+h)
        v=up*r
        detail.beam(p,p+v*3.84,r,pot,10,r*.852)
        detail.beam(p+v*3.22,p+v*3.72,r*1.075,soot,10)
        detail.beam(p+v*3.71,p+v*3.96,r*.984,pot,10)
        detail.beam(p+v*3.91,p+v*3.99,r*.72,recess,10)


def roofscape(f,w,l,h,peak,gable,casing,wall):
    # A skew caps the party wall. Keep the ridge, tail of every slate
    # course and the back of the roof on that same mitre.
    def ends_at(t,z):
        return [f.edge(side,w+.054,t,z) for side in (-1,1)]
    def roof(start,end,third,fourth,rows):
        a,b=Vector(start),Vector(end)
        c,d=Vector(third),Vector(fourth)
        vs,fs,ids=[],[],[]
        for i in range(rows):
            t=i/rows
            next_t=(i+1)/rows
            k=len(vs)
            vs.extend([a.lerp(c,t),b.lerp(d,t),b.lerp(d,next_t)-up*.029,a.lerp(c,next_t)-up*.029])
            fs.append((k,k+1,k+2,k+3))
            ids.append(choose([0,1,2]))
            if i:
                fs.append((k-1,k-2,k+1,k))
                ids.append(3)
        surfaces.append(('Overlapping slate courses',vs,fs,tiles+[lead],False,ids))
    rows=max(8,round(peak*3.64))
    z=h+peak*.817
    a,b=ends_at(-.186,h)
    c,d=ends_at(l/2,z)
    y,q=ends_at(l,h)
    roof(a,b,c,d,rows)
    ends=[f.edge(side,w,t,v) for side in (-1,1) for t,v in ((0,h),(l/2,z),(l,h))]
    surfaces.append(('Roof and gable ends',ends+[c,d,q,y],[(0,1,2),(3,5,4),(6,7,8,9)],
                     [wall,slate],False,[0,0,1]))
    detail.beam(c,d,w*.011,lead,8)
    for front,ridge,back in ((a,c,y),(b,d,q)):
        detail.beam(front,ridge,.068,cap,4)
        detail.beam(ridge,back,.068,cap,4)
    f.part(0,-.084,h-.107,w*1.041,.316,.156,lead)
    f.part(0,-.047,h-.273,w*1.007,.209,.178,casing)
    for side in (-1,1):
        for j in range(4):
            f.part(side*w*(.46-.079*j),-.085,h-.392,.143,.191,.218,casing)
    if not gable:
        chimney(f,w*.289,l*.592,z-peak*.446,w*.312,peak*.726,4)
        return
    # The shoulder of the skews follows the roof, stepped on the street face.
    width=w*.414
    half=w*.112
    steps=6
    tread=(width-half)/steps
    rise=peak/steps
    skew=Details()
    for i in range(steps):
        x=width-(i+.5)*tread
        for side in (-1,1):
            skew.prism(f.p(x*side,.182,h+rise*(i+.51)/2),f.x*(tread+.005),
                       f.d*.477,up*(rise*(i+1.54)),wall)
            f.part(x*side,.188,h+rise*(i+1.025),tread*1.087,.589,.089,casing)
            f.part((x+tread*.32)*side,-.07,h+rise*(i+.433),tread*.366,.068,rise*.91,casing)
    skew.prism(f.p(0,.179,h+peak*.47),f.x*(half*2+.005),f.d*.478,up*(peak*1.12),wall)
    surfaces.append(('Stone crowsteps',skew.points,skew.faces,wall))
    roof(f.p(-width,.34,h),f.p(-width,l/2,h),f.p(0,.34,h+peak),
         f.p(0,l/2,h+peak),rows)
    roof(f.p(width,l/2,h),f.p(width,.34,h),f.p(0,l/2,h+peak),
         f.p(0,.34,h+peak),rows)
    # The transverse ridge stands higher than the main one.
    end=width*(1-(z-h)/peak)
    surfaces.append(('Rear of crowstep',[f.p(-end,l/2,z),f.p(0,l/2,h+peak),
                                         f.p(end,l/2,z)],[(0,1,2)],lead))
    detail.beam(f.p(0,.395,h+peak),f.p(0,l/2,h+peak),.088,lead,8)
    chimney(f,0,.349,h+peak-.17,w*.274,peak*.277+.28,5 if w>8 else 4)
    chimney(f,-w*.42,l*.366,h+peak*.2,w*.205,peak*.71,3)
    sash_window(f,0,h+peak*.334,w*.141,peak*.458,casing,warm,True)


def tenement(a,b,cuts,l,h,peak,ground,storeys,bays,wall,gable=True):
    x,d=(a[0]+b[0])/2,(a[1]+b[1])/2
    w=sqrt((b[0]-a[0])**2+(b[1]-a[1])**2)
    f=Front(x,d,height(max(a[1],b[1]))+.167,atan2(b[1]-a[1],b[0]-a[0]))
    f.cuts=cuts
    corners=[f.edge(side,w,t,z) for z in (-2.96,h) for t in (0,l) for side in (-1,1)]
    surfaces.append(('Sandstone tenement',corners,box_faces,wall))
    casing=choose(sills)
    f.part(0,-.018,-.617,w+.012,.094,1.643,cap)
    f.part(0,-.031,.192,w+.012,.144,.267,casing)
    floor_h=(h-ground)/storeys
    for i in range(storeys):
        for j in range(bays):
            u=(j-(bays-1)*.5)*w/bays
            width=min(w/bays*.493,floor_h*.443)
            sash_window(f,u,ground+(i+.461)*floor_h,width,floor_h*.594,casing,deep=not i)
    if ground:
        f.part(0,-.062,ground,w+.075,.203,.161,casing)
        f.part(0,-.043,ground+.142,w+.043,.18,.084,cap)
    for i in range(int(h/.56)):
        for side in (-1,1):
            wid=w*(.052 if i%2 else .082)
            f.part(side*(w-wid)*.5,-.021,(i+.5)*.56,wid,.097,.545,casing)
    roofscape(f,w,l,h,peak,gable,casing,wall)
    pipe=f.p(-w*.452,-.188,0)
    detail.beam(pipe-up*1.38,pipe+up*h,.076,iron,9)
    for i in range(int(h/1.54)):
        pt=pipe+up*(i*1.54)
        detail.beam(pt,pt+up*.115,.098,lead,9)
    return f,w


def end_wall(f,w,side,l,h,peak,floors):
    face=f.end(side,w,l)
    l*=hypot(1.,f.cuts[side>0])
    for i in range(floors):
        for col in (-1,0,1):
            if i or col:
                sash_window(face,col*l*.306,h*(i+.53)/floors,l*.151,h*.568/floors,quoin)
    sash_window(face,0,h+.231*peak,l*.122,peak*.348,cap)
    face.part(0,-.076,h-.15,l+.208,.193,.164,lintel)
    face.part(0,-.05,h-.378,l+.106,.184,.284,quoin)
    for sign in (-1,1):
        top=face.p(0,-.16,h+.815*peak)
        detail.beam(face.p(sign*l*.51,-.16,h),top,.104,cap,4)


def street_plots(path):
    # Bisect each turn in plan. Neighbours meet all the way from the
    # shopfront to the back court, even when one building is deeper.
    bearings=[atan2(b[1]-a[1],b[0]-a[0]) for a,b in zip(path,path[1:])]
    cuts=[0.]+[tan(.5*(b-a)) for a,b in zip(bearings,bearings[1:])]+[0.]
    return [(a,b,(cuts[i],-cuts[i+1])) for i,(a,b) in enumerate(zip(path,path[1:]))]


def terraces():
    group('11  •  Crow-stepped gables')
    rng.seed(131)
    west_flats=[]
    plots=street_plots(west)
    for i,(l,h,peak,ground,storeys,bays,color_index,stepped) in enumerate([
        (9.,12.19,3.41,0,3,4,1,False),
        (7.82,9.83,4.83,5.12,1,3,0,True),
        (6.36,8.17,3.45,4.02,1,2,2,True),
        (6.54,9.71,2.43,2.91,2,2,3,False),
        (5.7,8.54,2.1,2.36,2,2,1,False),
        (4.17,8.94,1.97,0,3,2,0,False),
        (4.,7.84,1.62,0,3,2,2,True)]):
        west_flats.append(tenement(*plots[i],l,h,peak,ground,
                                   storeys,bays,freestone[color_index],stepped))
    east_flats=[]
    plots=street_plots(east[2:4][::-1]+[(11.67,-24.4),(15.9,-30.4)])[::-1]
    for i,(l,h,peak,ground,storeys,bays,color_index,stepped) in enumerate([
        (8.7,14.13,4.01,0,3,3,0,False),
        (9.2,15.12,5.48,0,4,3,1,True),
        (8.13,11.21,2.49,0,4,2,0,False)]):
        east_flats.append(tenement(*plots[i],l,h,peak,ground,
                                   storeys,bays,freestone[color_index],stepped))
    end_wall(*west_flats[0],-1,9.,12.19,3.41,3)
    end_wall(*east_flats[0],1,8.7,14.13,4.01,3)
    end_wall(*east_flats[1],1,9.2,15.12,5.48,4)
    detail.emit('Skews, slate and sash windows',.013)
    return west_flats,east_flats


left,right=terraces()

# The bookshop and its neighbour have different joinery, sill heights and
# window displays. All fittings sit in front of the coursed masonry.
bottle=surface('Bottle green','245945',.38,.05,('102d2d',(7,7,.61),.008))
claret=surface('Claret red','913434',.37,.06,('4c1b23',(6,6,.81),.008))
pinewood=surface('Deal','bd854a',.51,.08,('6a4030',(5,6,.55),.015))
gilt=surface('Gilt mouldings','e4ab59',.24,.71)
brass=surface('Aged brass','ac8145',.31,.64)
interior=luminous('Shop displays','ffbd54','b44717',2.17)


def lantern_glass():
    # Each hexagonal light has its own coordinate system so the warm centre
    # of the flame rolls off towards the top and bottom of the shade.
    m=surface('Lamplight','ffbc51',.29,glow=4.24)
    nt=m.node_tree
    bs=nt.nodes['Principled BSDF']
    center=nt.nodes.new('ShaderNodeVectorMath')
    center.operation='SUBTRACT'
    nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Generated'],center.inputs[0])
    center.inputs[1].default_value=(.5,.5,.46)
    xy=nt.nodes.new('ShaderNodeVectorMath')
    xy.operation='MULTIPLY'
    nt.links.new(center.outputs[0],xy.inputs[0])
    xy.inputs[1].default_value=(.357,.357,1.084)
    distance=nt.nodes.new('ShaderNodeVectorMath')
    distance.operation='LENGTH'
    nt.links.new(xy.outputs[0],distance.inputs[0])
    tint=nt.nodes.new('ShaderNodeValToRGB')
    a,b=tint.color_ramp.elements
    a.position,b.position=.116,.621
    a.color,b.color=color('ffe598'),color('bb550e')
    tint.color_ramp.elements.new(.361).color=color('ffb740')
    nt.links.new(distance.outputs['Value'],tint.inputs[0])
    nt.links.new(tint.outputs[0],bs.inputs['Base Color'])
    nt.links.new(tint.outputs[0],bs.inputs['Emission Color'])
    return m


lampglass=lantern_glass()

spines=[surface('Bookcloth '+h,h,.69) for h in
        ('c28652','a7572d','d6b176','3d5351','5b3230','8c9a92','315970')]


def books(f,x,y,z,width,s):
    # Small clusters of upright bindings alternate with laid-open volumes.
    a=x-width/2
    for k in range(4):
        edge=a+width/4
        if k==1:
            for j in range(3):
                f.part(a+width*.124,y+.024*k,z+(.064+.119*j)*s,
                       width*.17,.169*s,.104*s,choose(spines))
        else:
            while a+.107*s<edge:
                t=rand(.092,.177)*s
                h=rand(.38,.724)*s
                f.part(a+t/2,y,z+h/2,t-.007,.171*s,h,choose(spines))
                f.part(a+t/2,y-.096*s,z+h*.73,t*.71,.024*s,.031*s,gilt)
                a+=t
        a=edge


def shop(f,w,h,wooden,hand):
    s=h/5.12
    def join(x,d,z,breadth,depth,size,m=wooden):
        f.part(x*w,-d*s,z*h,breadth*w,depth*s,size*h,m)
    join(0,.13,.308,1,.255,1.025)
    join(0,.286,.864,1,.456,.184)
    # Layered cornice with brass mouldings and painted inset.
    for v,breadth,depth,size,m in [
        (.984,1.029,.889,.042,lead),(.943,1.016,.741,.045,wooden),
        (.919,1.009,.722,.011,brass),(.806,.991,.68,.017,wooden),
        (.79,1,.698,.007,gilt),(.772,.995,.636,.023,wooden),
        (.136,1,.573,.031,wooden),(.118,1,.49,.009,brass),
        (-.055,.994,.593,.079,wooden),(-.242,1,.512,.317,cap)]:
        join(0,depth/2,v,breadth,depth,size,m)
    join(0,.526,.865,.901,.071,.093)
    for edge in (-1,1):
        join(edge*.448,.559,.864,.007,.037,.096,gilt)
        join(edge*.076,.578,.856,.091,.031,.004,brass)
    crest=f.p(0,-.581*s,h*.864)
    for i in range(6):
        v=(f.x*cos(i*pi/3)+up*sin(i*pi/3))*.131*s
        detail.beam(crest+v*.21,crest+v,.052*s,gilt,7,.016*s)
    # Pilasters divide the recessed entrance from the shop window.
    door=hand*.342
    glass_center=-hand*.119
    for x in (-.476,.476,hand*.218):
        join(x,.34,.371,.053,.49,.825)
        join(x,.598,.454,.026,.057,.605)
        for edge in (-1,1):
            join(x+edge*.019,.612,.452,.005,.043,.598,brass)
        join(x,.402,.097,.068,.581,.102)
        join(x,.402,.748,.071,.581,.048)
        join(x,.408,.717,.066,.604,.012,brass)
    join(door,.31,.36,.201,.173,.764)
    join(door,.396,.503,.159,.052,.361,dull)
    join(door,.407,.709,.153,.078,.061,interior)
    join(door,.427,.189,.152,.081,.177)
    join(door,.472,.189,.121,.04,.129,shadow)
    join(door,.483,.189,.113,.041,.11)
    join(door,.455,.536,.011,.067,.416)
    for v in (.332,.543,.673):
        join(door,.456,v,.166,.064,.009,brass if v==.673 else wooden)
    ball(f.p((door-hand*.067)*w,-.548*s,h*.299),(.083*s,)*3,gilt)
    join(door,.669,-.023,.218,1.14,.083,granite)
    join(door,.928,-.126,.236,1.673,.166,granite)
    join(glass_center,.285,.452,.633,.048,.618,interior)
    join(glass_center,.573,.143,.642,.574,.049)
    for z in (.423,.587):
        join(glass_center,.473,z,.628,.348,.016,pinewood)
    for i in range(4):
        u=glass_center+(i-1.5)*.151
        join(u,.467,.029,.144,.117,.124,shadow)
        join(u,.53,.029,.125,.069,.106)
        if wooden==bottle:
            books(f,u*w,-.496*s,.166*h,w*.141,s)
            books(f,u*w,-.483*s,.437*h,w*.131,s*.79)
        else:
            # Small brass and earthenware pots.
            for j in range(3):
                p=f.p((u+.043*(j-1))*w,-.487*s,.166*h)
                top=p+up*rand(.391,.668)*s
                r=rand(.093,.131)*s
                detail.beam(p,top,r,choose([brass,putty,pot]),12,r*.684)
                detail.beam(top,top+up*.087*s,.043*s,brass,9)
    for i in range(5):
        u=glass_center+(i-2)*.151
        join(u,.669,.457,.016,.087,.614)
        join(u,.717,.457,.004,.026,.61,brass)
    for v in (.423,.589,.676):
        join(glass_center,.671,v,.632,.093,.021)
    # Pools of interior light spill over the sill and onto the paving.
    for i in (-1,1):
        light=f.p((glass_center+i*.161)*w,-.878*s,h*.608)
        lamp('Window lights',light,67*s,1.27*s,'ff9d3d',light+f.d*.11-up*(h*.422))
    lamp('Shop spill',f.p(glass_center*w,-1.16*s,h*.318),89*s,1.36*s,'ffad58',
         f.p(0,-3.91*s,-.63*s))


def doorway(f,w,h):
    x=-w*.206
    f.part(x,-.082,h*.444,w*.312,.19,h*.96,recess)
    f.part(x,-.185,h*.426,w*.259,.145,h*.934,bottle)
    f.part(x,-.262,h*.721,w*.229,.054,h*.276,dull)
    f.part(x,-.316,h*.68,.043,.04,h*.291,brass)
    for i in (-1,1):
        f.part(x+w*.173*i,-.127,h*.425,.189,.264,h*.988,quoin)
        f.part(x+w*.059*i,-.279,h*.239,w*.089,.092,h*.394,bottle)
    f.part(x,-.123,h*.924,w*.412,.421,h*.075,lintel)
    f.part(x,-.279,-.283,w*.414,.874,.622,granite)
    ball(f.p(x+w*.078,-.387,h*.446),(.066,)*3,brass)
    sash_window(f,w*.216,.487*h,w*.216,h*.524,quoin,warm,True)


group('11  •  Old Town shopfronts')
rng.seed(368)
shop(*left[1],5.12,bottle,1)
shop(*left[2],4.02,claret,-1)
doorway(*left[3],2.91)
doorway(*left[4],2.36)
detail.emit('Bookshop and ironmonger',.009)

def lantern(p,s):
    # Tapered glazed lantern with iron glazing bars and a vented cap.
    def section(a,b,r,R,m=iron,n=12):
        detail.beam(p+up*s*a,p+up*s*b,r*s,m,n,R*s)
    section(-.182,0,.068,.39)
    section(-.024,.091,.369,.38,iron,6)
    u=up.orthogonal().normalized()
    v=up.cross(u)
    verts=[p+s*(up*z+(u*cos(i*pi/3)+v*sin(i*pi/3))*r)
           for z,r in ((.082,.289),(1.071,.537)) for i in range(6)]
    mesh('Lantern glass',verts,[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)],lampglass)
    section(1.054,1.137,.624,.648,iron,6)
    section(1.129,1.48,.616,.137,iron,6)
    section(1.475,1.621,.141,.108)
    section(1.601,1.676,.204,.074)
    section(1.66,1.86,.056,.013,brass)
    for i in range(6):
        a=i*pi/3
        r=up.orthogonal().normalized()
        n=(r*cos(a)+up.cross(r)*sin(a))*s
        detail.beam(p+n*.29+up*.078*s,p+n*.543+up*1.063*s,.04*s,iron,6)
        detail.beam(p+n*.612+up*1.142*s,p+n*.124+up*1.483*s,.023*s,brass,6)
        detail.beam(p+n*.61+up*1.136*s,p+n*.61+up*1.247*s,.024*s,iron,6,.006*s)


def bracket(f,u,z,s):
    def pt(y,v):
        return f.p(u,-y*s,z+v*s)
    def arc(a,b,r):
        detail.beam(pt(*a),pt(*b),r*s,iron,7)
    f.part(u,-.136*s,z-.573*s,.318*s,.295*s,1.24*s,iron)
    p=pt(1.592,0)
    arc((.19,-.264),(1.81,-.264),.071)
    arc((1.592,-.343),(1.592,.092),.091)
    arc((.276,-1.092),(1.187,-.265),.06)
    for center,upright in ((.558,-1),(.996,1)):
        prev=None
        for i in range(27):
            t=i/26
            a=t*2.44*pi
            r=.308*(1.-.813*t)
            q=center+sin(a)*r,-.567+upright*cos(a)*r
            if prev: arc(prev,q,.034)
            prev=q
    lantern(p,s)
    lamp('Wynd lantern',pt(.903,.621),126*s*s,.529*s,'ffb356')
    lamp('Lamp wash',pt(1.876,.275),138*s*s,.948*s,'ffb968',pt(2.712,-4.63))


def bollard(x,d,s):
    p=xyz(x,d,height(d)+.137)
    for low,high,r,t,m in [
        (0,.161,.161,.161,iron),(.159,.914,.129,.085,iron),(.861,.929,.116,.116,brass),
        (.916,1.103,.115,.16,iron),(1.103,1.17,.16,.106,iron),(1.17,1.302,.073,.014,iron)]:
        detail.beam(p+up*(low*s),p+up*(high*s),r*s,m,9,t*s)


group('12  •  Wrought iron')
bracket(left[0][0],left[0][1]*.391,7.66,.78)
bracket(left[2][0],left[2][1]*.447,4.87,.673)
bracket(left[4][0],-left[4][1]*.272,3.09,.55)
bracket(right[1][0],-right[1][1]*.421,6.77,.73)

for side,positions in enumerate(((-4.07,-.19,3.42,6.82),
                                 (-21.7,-14.16,-7.23,-2.11,5.22))):
    for d in positions:
        bollard(gutter(d)[side]+(.133 if side else -.133),d,.88)
detail.emit('Gaslights, scrolls and bollards')

def pend():
    # An arched passage turns into shadow at the head of the close.
    f=Front(6.36,9.78,height(9.78),-.219)
    r=1.173
    v=1.476
    for side in (-1,1):
        f.block(side*(r+4),1.25,1.141,8,2.5,4.11,freestone[1])
        for i in range(5):
            f.part(side*(r+.103),-.039,(i+.5)*v/5,.284,.127,v/5-.015,cap if i%2 else lintel)
    def arch(a,r,s):
        return f.p(r*cos(a),s,v+r*sin(a))
    for j in range(15):
        a,b=pi*j/15,pi*(j+1)/15
        # The soffit follows the voussoirs back into the wynd.
        pts=[arch(t,r,y) for y in (0,2.51) for t in (a,b)]
        detail.shape(pts+[q+up*(3.22-(q.z-f.o.z)) for q in pts],box_faces,freestone[1])
        pts=[arch(t,R,d) for d in (-.094,.021) for R in (r-.039,r+(.366 if j==7 else .226))
             for t in (a+.004,b-.004)]
        detail.shape(pts,box_faces,lintel if j%3==1 else cap)
    f.part(0,1.246,3.27,14.2,2.687,.181,quoin)
    for j in range(7):
        f.part(.84,2.516+j*.34,.163*j,4.43,.394,.219,granite)
    f.part(0,4.73,1.16,6.87,.381,4.25,shadow)
    f.part(.32,4.511,1.845,1.26,.11,1.963,claret)
    f.part(.32,4.421,2.296,.934,.084,.633,dull)
    lamp('Light below pend',f.p(.217,1.629,1.68),37,.56,'ffb457')
    detail.emit('Arch and doorway',.009)


stained=surface('Stained glass','a66a40',.322,.071,glow=.537)


def gable_window(f,x,v,w,h,peak):
    """Pointed transept with stone skews and a traceried rose."""
    f.block(x,v+.824,h*.492,w,1.647,h*1.016,rampart)
    pts=[f.p(x+u,d,z) for d in (v,v+2.613) for u,z in
         [(-.5*w,h),(.5*w,h),(0,h+peak)]]
    detail.shape(pts,[(0,1,2)],keep)
    detail.shape(pts,[(0,2,5,3),(2,1,4,5)],slate)
    for side,corner in [(-1,pts[0]),(1,pts[1])]:
        detail.beam(corner,pts[2],.084,lintel,5)
        f.part(x+side*.474*w,v-.029,h*.5,.175,.321,h+.32,keep)
        detail.beam(corner,corner+up*.792,.149,cap,7,.019)
    detail.beam(pts[2],pts[2]+up*.354,.027,cap)
    detail.beam(pts[2]+up*.248-f.x*.114,pts[2]+up*.248+f.x*.114,.027,cap)
    if w>2.34:
        center=f.p(x,v-.046,h-.237)
        for r,s,t,m in [(.227,.0,.08,lintel),(.198,.081,.11,stained)]:
            detail.beam(center-f.d*s,center-f.d*t,r*w,m,24)
        for i in range(8):
            axis=up*cos(i*pi/4)+f.x*sin(i*pi/4)
            detail.beam(center-f.d*.126,center-f.d*.126+axis*.195*w,.038,lead,5)
    else:
        for i in (-1,0,1):
            q=f.p(x+i*w*.227,v-.061,h-.341)
            tip=q+up*(.678-.173*abs(i))
            left,right=q-f.x*w*.084,q+f.x*w*.084
            detail.shape([left-up*.234,right-up*.234,right,tip,left],[(0,1,2,3,4)],glass)
            for side in (left,right):
                detail.beam(side,tip,.029,lintel,5)
    for i in (-1,0,1):
        f.part(x+i*w*.21,v-.026,h*.491,w*.161,.094,h*.402,glass)
        f.part(x+i*w*.21,v-.091,h*.496,.048,.075,h*.419,cap)


def high_kirk():
    # The crown of St Giles' picks up the skyline at the east end of the
    # landscape crop. Open, double-ribbed flying buttresses carry the lantern.
    group('11  •  High Kirk')
    f=Front(7.626,-2.91,-.938,-.194)
    # Terraced burial ground overlooking the closes.
    f.block(2.587,.45,-1.132,11.52,6.05,2.29,rampart)
    f.block(2.587,.45,.047,11.592,6.093,.157,cap)
    f.block(2.587,.45,.161,10.96,5.427,.125,turf)
    for j in range(15):
        x=-2.944+j*.793
        f.part(x,-2.544,.174,.183,.221,.618,cap)
        f.part(x,-2.544,.508,.238,.28,.077,lintel)
        if j<14:
            f.part(x+.396,-2.542,.391,.798,.118,.081,cap)
            f.part(x+.396,-2.542,.177,.798,.151,.357,keep)
            f.part(x,-2.623,-.937,.187,.243,2.126,cap)
    for side in (-1,1):
        f.part(2.577+side*5.722,.45,.218,.161,6.026,.432,cap)
    # Sandstone aisles and a slate nave link the crown to the High Street.
    nave=Front(0,0,0,f.a)
    nave.o=f.p(2.78,-.582,0)
    nave.block(0,1.628,1.51,9.68,3.26,3.586,rampart,.031)
    peaked(nave,9.837,3.277,3.303,1.273,slate,rampart)
    nave.block(0,-.338,1.104,9.764,.748,2.787,keep)
    nave.part(0,-.347,2.491,9.861,.862,.092,cap)
    for i in range(10):
        x=(i-4.5)*.955
        nave.part(x,-.743,1.335,.492,.116,1.284,glass if i%3 else glow)
        crest=nave.p(x,-.788,2.35)
        left=nave.p(x-.245,-.788,1.96)
        right=nave.p(x+.245,-.788,1.96)
        detail.shape([left,right,crest],[(0,1,2)],glass)
        for end in (left,right):
            detail.beam(end,crest,.044,lintel,6)
        for step in (-1,0,1):
            nave.part(x+.237*step,-.816,1.324,.058,.078,1.33,cap)
        p=nave.p(x+.463,-.728,0)
        nave.part(x+.463,-.794,1.276,.187,.329,2.98,rampart)
        detail.beam(p+up*2.684,p+up*3.192,.137,cap,7,.022)
    for x,w,h,t in [(-.42,2.378,3.498,1.481),(1.668,1.736,3.211,1.068),
                     (3.724,2.31,3.659,1.611)]:
        gable_window(nave,x,-1.414,w,h,t)
    for x in (-3.442,2.853):
        lamp('High Street',nave.p(x,-2.281,1.338),9.294,1.393,'ffbd74',nave.p(x,.036,1.873))
    w,h=1.93,6.832
    f.block(0,w/2,h/2,w,w,h,rampart)
    center=f.p(0,w/2,h)
    for z,wide,size,m in [(h-2.14,.153,.117,cap),(h-.355,.109,.123,lintel),
                          (h-.221,.219,.109,cap),(h-.092,.189,.208,rampart)]:
        f.part(0,w/2,z,w+wide,w+wide,size,m)
    for i in range(4):
        corner=center+(f.x*(1 if i%3==0 else -1)+f.d*(1 if i<2 else -1))*w*.504
        detail.beam(corner-up*2.93,corner+up*.114,.186,cap,8,.139)
        detail.beam(corner+up*.097,corner+up*.286,.167,rampart,8)
        detail.beam(corner+up*.284,corner+up*.752,.141,lead,8,.017)
        detail.beam(corner+up*.689,corner+up*.86,.022,brass,6)
    for i in range(8):
        a=i*pi/4
        direction=f.x*cos(a)+f.d*sin(a)
        cross=f.x*sin(a)-f.d*cos(a)
        radius=1.363 if i%2 else 1.034
        prev=center+direction*radius
        for j in range(1,12):
            t=j/11
            p=center+direction*(radius*(1.-t**1.82)+.13*t)+up*(1.373*t+.104*sin(pi*t))
            detail.beam(prev,p,.065,cap,7)
            detail.beam(prev+up*.063,p+up*.063,.028,quoin,6)
            if j%2==0:
                detail.beam(p,p+direction*.073+up*.157,.034,cap,6,.012)
            prev=p
        for side in (-1,1):
            detail.beam(prev+cross*.045*side,center+up*1.69,.048,cap,6)
    for face in (f,f.end(1,w,w)):
        for sign in (-1,1):
            x=sign*.324
            face.part(x,-.026,h-1.32,.48,.081,.993,recess)
            for u in (-.25,0,.25):
                face.part(x+u,-.087,h-1.27,.062,.117,1.044,cap)
            for i in range(6):
                face.part(x,-.077,h-1.797+i*.142,.454,.049,.039,lead)
            a,b,c=face.p(x-.24,-.101,h-.83),face.p(x+.24,-.101,h-.83),face.p(x,-.101,h-.496)
            detail.shape([a,b,c],[(0,1,2)],glass)
            for q in (a,b):
                detail.beam(q,c,.045,cap,6)
        for i in range(7):
            face.part((i-3)*.26,-.043,h+.071,.131,.121,.201,cap)
    for low,high,r,R,m in [(1.218,1.319,.231,.231,cap),(1.32,1.758,.17,.157,rampart),
                           (1.752,1.857,.236,.221,cap),(1.84,2.271,.175,.016,lead),
                           (2.26,2.625,.017,.013,gilt)]:
        detail.beam(center+up*low,center+up*high,r,m,8,R)
    detail.beam(center+up*2.474-f.x*.127,center+up*2.474+f.x*.127,.016,gilt)
    lamp('High Kirk',f.p(.134,-1.391,h-2.07),15,.927,'ffc878',f.p(0,.144,h-.115))
    lamp('Crown light',f.p(-1.024,-1.794,h+.882),17.492,.892,'ffd581',center+up*.746)
    detail.emit('Open stone crown')


def tolbooth_kirk():
    # The Hub at the head of the Royal Mile, just right of the castle and
    # black with soot. Its spire is the tallest of the Old Town.
    group('11  •  Tolbooth Kirk')
    f=Front(10.3,4.35,-2.4,.12)
    soot=ashlar('Sooted ashlar','625a53','48423e','35312f',.117)
    spire=surface('Sooted spire','4a4644',.8,texture=('2c2a2b',(4.1,4.1,9.3),.017))
    w,top=1.72,7.04
    f.block(0,w/2,top/2-.21,w,w,top+.42,soot)
    # The nave runs west, behind the tower.
    f.block(0,w+1.9,1.71,2.93,3.84,3.86,soot)
    detail.shape([f.p(x,d,z) for d in (w,w+3.87) for x,z in ((-1.57,3.6),(1.57,3.6),(0,5.31))],
                 [(0,3,5,2),(4,1,2,5),(3,4,5)],slate)
    for z,wide,size in ((2.61,.12,.11),(4.02,.19,.127),(6.83,.24,.104),(7.02,.31,.121)):
        f.part(0,w/2,z,w+wide,w+wide,size,cap)
    for face in (f,f.end(-1,w,w),f.end(1,w,w)):
        for side in (-1,1):
            x=.327*side
            face.part(x,-.024,5.21,.373,.083,1.871,recess)
            detail.shape([face.p(x-.186,-.066,6.14),face.p(x+.186,-.066,6.14),face.p(x,-.066,6.55)],[(0,1,2)],recess)
            for j in range(8):
                face.part(x,-.074,4.43+j*.224,.351,.053,.058,soot)
            for hand in (-1,1):
                detail.beam(face.p(x+.193*hand,-.077,4.27),face.p(x+.193*hand,-.077,6.13),.039,cap,5)
                detail.beam(face.p(x+.193*hand,-.077,6.12),face.p(x,-.077,6.573),.039,cap,5)
        face.part(0,-.024,3.31,.411,.079,.914,recess)
        for hand in (-1,1):
            detail.beam(face.p(.213*hand,-.071,3.76),face.p(0,-.071,4.),.037,cap,5)
        for j in range(7):
            face.part((j-3)*.257,-.021,7.18,.129,.098,.221,cap)
    for x in (-w/2,w/2):
        for d in (0,w):
            p=f.p(x,d,0)
            detail.beam(p-up*.4,p+up*7.13,.187,soot,8)
            detail.beam(p+up*7.13,p+up*7.24,.231,cap,8)
            detail.beam(p+up*7.23,p+up*8.77,.187,spire,8,.012)
    p=f.p(0,w/2,7.03)
    for a,b,r,t,m in [(0,.241,.86,.827,cap),(.24,7.21,.797,.037,spire),(7.2,7.67,.031,.017,gilt)]:
        rod(p+up*a,p+up*b,r,m,t,n=8)
    detail.beam(p+up*7.49-f.x*.154,p+up*7.49+f.x*.154,.021,gilt)
    for i in range(8):
        ray=f.x*cos(i*pi/4)+f.d*sin(i*pi/4)
        detail.beam(p+up*.24+ray*.801,p+up*7.21+ray*.039,.029,cap,5)
    # Gabled lucarnes climb the four sides of the spire that face the town.
    for z,size in ((.83,1.),(2.71,.63)):
        r=(.797-.105*z)*.924
        for i in range(4):
            face=Front(0,0,0,f.a+i*pi/2)
            face.o=p+up*z-face.d*r
            face.part(0,.071,.31*size,.39*size,.27,.62*size,spire)
            face.part(0,-.071,.29*size,.217*size,.031,.45*size,recess)
            peak=[face.p(x*size,d,h*size) for d in (-.091,.3) for x,h in ((-.257,.6),(.257,.6),(0,1.05))]
            detail.shape(peak,[(0,1,2),(0,2,5,3),(1,4,5,2)],cap)
    lamp('Tolbooth Kirk',f.p(-.84,-2.61,4.1),29.6,1.21,'ffc690',f.p(0,.3,8.4))
    detail.emit('Tolbooth steeple • finials and tracery')


def old_town():
    group('11  •  Rooftops beyond the wynd')
    rng.seed(411)
    # A few taller tenements rise out of the lower closes either side of the
    # castle. Distinct rooflines continue the city into the wide frame.
    pend()
    for x,d,w,l,h,z,roof,angle,storeys,bays in [
        (6.83,11.92,4.44,2.84,4.19,-4.91,'gable',-.22,4,4),
        (3.38,13.88,2.,2.62,4.44,-4.92,'step',-.12,3,2),
        (10.66,11.52,2.48,2.64,4.81,-4.85,'hip',-.26,4,3),
        (9.07,4.1,3.42,4.61,8.11,-9.61,'step',.33,4,3),
        (12.12,-.8,4.9,4.6,9.05,-9.9,'gable',.16,4,4),
        (17.05,2.74,3.28,5.24,9.727,-10.11,'hip',-.2,5,3),
        (-15.44,-6.94,5.67,4.12,10.382,-11.05,'gable',-.15,4,4),
        (-10.56,-3.07,3.56,4.17,9.804,-10.71,'step',-.69,4,3)]:
        city_house(x,d,z,w,l,h,choose([freestone[3],freestone[1],freestone[0]]),roof,
                   angle,floors=storeys,bays=bays,roof_mat='slate',detail=1,
                   chimney=2 if bays>3 else 1,trim_mat='stone',door=False,slate_dormers=True)
    for x,d,w,l,h,z,roof,angle,wall in [
        (-21.36,-8.38,4.21,4.96,11.74,-11.17,'gable',.17,1),
        (-26.13,-4.88,3.51,4.84,12.14,-11.29,'step',-.47,0),
        (21.09,1.79,3.9,5.03,10.72,-10.23,'gable',-.23,2),
        (26.13,.02,3.23,4.43,10.31,-10.13,'step',.28,1)]:
        city_house(x,d,z,w,l,h,freestone[wall],roof,angle,floors=4,bays=4,detail=1,
                   dormers=3,chimney=2,door=False,trim_mat='stone',roof_mat='slate',slate_dormers=True)

    # Continue around both corners so a wider lens still looks onto real
    # streets. Leave a narrow lane between the shops and the next terrace.
    for hand in (-1,1):
        for i in range(4):
            d=-27+2.3*i
            x=hand*(28.44+8.4*i)
            # Level footings meet the sloping pavement at the street corners.
            box(xyz(x,d,height(d)-.75),(8.04,7.44,1.55),cap,.026,.19*hand-yaw)
            city_house(x,d,height(d),8.,7.4,rand(10.5,13.2),freestone[i%3],
                       'step' if i%3 else 'gable',.19*hand,floors=4,bays=3,
                       roof_mat='slate',dormers=2,chimney=2,trim_mat='stone',detail=1,slate_dormers=True)


old_town()
primary()

# Individual stems and folded petals give the near baskets a soft silhouette.
leaf_colors=[foliage('Trailing ivy '+h,h) for h in
             ('345431','486324','89913e','799435','274929','97a655')]
petals=[foliage('Hanging blooms '+h,h) for h in
        ('fb71a5','da3267','9251be','ffdca4','e29aea','fe9277','b22957')]
autumn=[foliage('Rowan leaf '+h,h) for h in
        ('e69134','bd601d','cbb739','977120','da9621','f9c646','bc7220')]
berry=[surface('Sorbus berries '+h,h,.38) for h in ('cf3122','a72517','e75223')]
bark=surface('Silvered rowan bark','705133',.78,texture=('35271e',(7,7,1),.017))
soil=surface('Potting compost','422e2a',.87)


def leaf(p,axis,side,m):
    # Fold along the vein.
    center=p+axis*.47
    crease=axis.cross(side).normalized()*side.length*.37
    detail.shape([p,center-side,center+crease,p+axis,center+side],
                 [(0,1,2),(2,1,3),(3,4,2),(2,4,0)],m)


def floret(p,n,r,m):
    u=n.orthogonal().normalized()
    v=n.cross(u).normalized()
    rim=[]
    for i in range(10):
        direction=u*cos(i*pi/5)+v*sin(i*pi/5)
        rim.append(p+(direction*(.624 if i%2 else 1.14)+n*.259)*r)
    detail.shape([p]+rim,[(0,i+1,(i+1)%10+1) for i in range(10)],m)
    detail.shape([p+n*.19*r+(.233*r)*(u*cos(i*pi/2)+v*sin(i*pi/2))
                  for i in range(4)],[(0,1,2,3)],putty)


def flowers(p,r,species,trail):
    # Long stems drape over the iron pot. Shorter flowers face the light.
    for i in range(59):
        a=i*2.4
        n=xyz(cos(a),sin(a),0)
        side=xyz(-sin(a),cos(a),0)
        height=rand(.35,1.31)*(.68 if trail else 1.35)
        length=rand(.48,1.36)
        if i%5==0 and trail:
            length=rand(1.171,1.55)
            height=rand(-1.01,-.472)
        def stem(t,n=n,length=length,height=height):
            return p+r*(n*(.171+t*length)+up*(t*height+.496*sin(t*pi)))
        detail.beam(p,stem(.42),.021*r,leaf_colors[0],4)
        detail.beam(stem(.42),stem(1),.017*r,leaf_colors[0],4)
        for j in range(8):
            b=side*(1 if j%2 else -1)
            axis=(n*rand(.093,.316)+b*.269+up*rand(-.14,.25))*r
            leaf(stem(.374+j*.087),axis,n*r*.172,choose(leaf_colors))
        if i%4:
            for _ in range(3):
                pt=stem(1)+r*(side*rand(-.17,.18)+up*rand(.021,.244)-xyz(0,.087,0))
                floret(pt,(n+up*rand(-.39,1.)-xyz(0,.441,0)).normalized(),r*rand(.121,.199),
                       petals[choose(species)])


def hanging(f,u,z,s,species):
    p=f.p(u,-1.29*s,z)
    r=s*.613
    top=p+up*(1.312*s)
    detail.beam(top+f.d*1.31*s,top-f.d*.162*s,.047*s,iron,7)
    detail.beam(top+f.d*1.314*s-up*.681*s,top+f.d*.292*s,.039*s,iron,7)
    detail.beam(p-up*.738*r,p,r*.513,shadow,10,r)
    detail.beam(p-up*.151*r,p,r*1.031,iron,10)
    for i in range(3):
        a=i*2*pi/3
        detail.beam(top,p+xyz(cos(a),sin(a),0)*r,.017*s,iron,5)
    flowers(p,r,species,True)


def barrel(x,d,s,species):
    p=xyz(x,d,height(d)+.133)
    r=.635*s
    detail.beam(p,p+up*s*1.43,r,pinewood,17,r*1.05)
    detail.beam(p+up*s*1.418,p+up*s*1.465,r,soil,17)
    for i in range(17):
        n=xyz(cos(i*2*pi/17),sin(i*2*pi/17),0)
        detail.beam(p+n*r,p+up*s*1.43+n*r*1.053,.026*s,shadow,4)
    for t in (.102,.652,1.274):
        base=p+up*s*t
        detail.beam(base,base+up*.092*s,r*(1.041+t*.042),iron,17)
    flowers(p+up*s*1.441,.706*s,species,False)


group('12  •  Shop flowers')
rng.seed(764)
hanging(left[1][0],-left[1][1]*.489,3.71,.79,[0,1,2,4,3])
hanging(left[2][0],-left[2][1]*.472,2.71,.711,[0,1,2,4])
hanging(left[3][0],left[3][1]*.421,1.988,.437,[1,3,4,6])
barrel(-7.722,-18.93,.85,[1,3,3,5,6])
barrel(2.132,-4.44,.632,[0,1,3,4])
barrel(4.391,-.653,.515,[1,3,5,6])
detail.emit('Trailing flowers and barrel planters')['breeze'] = .32

def fruit(p,s):
    # Berry clusters hang below the fan of leaflets.
    stem=p+xyz(-.063,-.171,-.396)*s
    detail.beam(p,stem,.017*s,bark,5)
    for i in range(17):
        a=2.4*i
        t=(i/17)**.51
        r=(1.-t*.44)*.316*s
        c=stem+xyz(r*cos(a),r*sin(a),(.116-.409*t)*s)
        size=s*rand(.09,.129)
        detail.beam(stem,c,size*.089,bark,4)
        color=choose(berry)
        if s<.7:
            detail.beam(c-up*size,c+up*size,size,color,5,size*.753)
        else:
            rings=[c+xyz(cos(j*pi/3)*radius,sin(j*pi/3)*radius,z)*size
                   for z,radius in [(-.906,.461),(.0,1.),(.946,.47)] for j in range(6)]
            fs=[(i+j,i+(j+1)%6,i+(j+1)%6+6,i+j+6) for i in (0,6) for j in range(6)]
            detail.shape(rings,fs+[tuple(range(5,-1,-1)),tuple(range(12,18))],color)


def pinnate(p,axis,s):
    lateral=up.cross(axis).normalized()
    vec=axis*s
    bend=up*s*rand(.16,.37)
    def pt(t):
        return p+vec*t+bend*sin(pi*t)
    for i in range(3):
        detail.beam(pt(i/3),pt((i+1)/3),s*.013,bark,4)
    for i in range(5):
        t=i*.157+.272
        size=rand(.246,.387)*s*(1.11-t*.218)
        for j in (-1,1):
            direction=(lateral*j+axis*.664+up*rand(-.86,.21))*size
            leaf(pt(t),direction,axis*size*.317,choose(autumn))
    leaf(pt(1),(axis-up*.24)*s*.29,lateral*.086*s,choose(autumn))


def spray(p,s,n,berries):
    for i in range(n):
        a=2.398*i
        v=xyz(cos(a),sin(a),rand(-.671,1.362)).normalized()
        pinnate(p,v,s*rand(.67,1.33))
    if berries: fruit(p,s)


def rowan(p,h,width,branches):
    # Upright main stem, spreading scaffold branches and hand-sized sprays.
    x=xyz(1,0,0)
    d=xyz(0,1,0)
    weight=min(.397,h*.026)
    def trunk(t):
        return p+x*(width*(.091*sin(6.13*t)+.286*t))+d*(width*.152*sin(t*7.43))+up*(h*t)
    for i in range(11):
        t=i/11
        detail.beam(trunk(t),trunk(t+1/11),weight*(1-t),bark,8,weight*(1-t-.071))
    for i in range(branches):
        t=(i+.37)/branches
        start=.33+.564*t
        a=i*2.4+.49
        direction=x*cos(a)+d*sin(a)
        length=width*(1.13-.582*t)*rand(.817,1.192)
        root=trunk(start)
        end=root+direction*length+up*(h*(.286-.186*t))*rand(.791,1.276)
        mid=root.lerp(end,.528)+x*rand(-.108,.088)*width-up*(.043*h)
        r=weight*(.519-t*.137)
        detail.beam(root,mid,r,bark,7,r*.609)
        detail.beam(mid,end,r*.609,bark,7,r*.123)
        for j in range(3):
            factor=(j+1)/3
            origin=mid.lerp(end,factor)
            u=j*2.36+a
            q=origin+xyz(cos(u),sin(u),rand(.21,.826))*width*.279
            detail.beam(origin,q,r*.343,bark,6,r*.041)
            spray(q,width*rand(.226,.396),7,i%2==1)


group('12  •  Autumn rowans')
rng.seed(852)
rowan(xyz(-12.38,-8.74,-10.851),21.4,4.75,27)
rowan(xyz(5.823,5.716,-8.756),8.176,1.431,20)
for x,d,h in [(-21.81,-32.,10.84),(22.97,-33.,9.74)]:
    rowan(xyz(x,d,height(d)),h,3.74,17)
detail.emit('Old Town rowans')['breeze'] = .46
gorse=[foliage('Rock garden '+h,h) for h in
       ('556a32','495327','7d842e','9e9a3f','6c6f2d','6f812d','384c29','b3a640')]


def scramble(p,width,out):
    # Uneven clusters on the upper lips of outcrops soften the joins. A few
    # windblown tendrils fall down the rock face between neighbouring clumps.
    for i in range(5):
        a=2.4*i
        q=p+xyz(cos(a),sin(a),rand(-.31,.64))*width*.444
        r=width*rand(.376,.671)
        for j in range(35):
            angle=2.391*j
            direction=xyz(cos(angle),sin(angle),rand(-.73,1.34)).normalized()
            spread=xyz(-sin(angle),cos(angle),0)
            leaf(q+direction*r*.24,direction*(r*rand(.524,.896)),spread*r*.323,choose(gorse))
    for _ in range(2):
        start=p+out*width*rand(.2,.94)
        end=start+out*width*.439-up*width*rand(1.,2.67)
        for j in range(8):
            q=start.lerp(end,j/8)
            side=out.cross(up)*width
            leaf(q,(out*.264-up*.381)*width+side*(.34 if j%2 else -.34),
                 up*width*.234,choose(gorse))


# Warm bounce from the opposite facades reveals the planting beneath the
# cornices, which is in deep shade while the sun is low.
for pos,target,power,size in [
    ((-10.741,-13.53,-1.77),(-11.01,-9.68,4.612),219,3.61),
    ((-3.519,-20.28,-4.456),(-7.1,-17.621,-8.323),337,4.021),
    ((1.52,-12.14,-5.21),(-1.662,-9.611,-7.946),135,3.14),
    ((5.93,-6.92,-5.955),(2.983,-4.156,-7.456),109,3.27),
    ((7.561,.674,1.33),(5.33,6.251,-3.463),268,3.18)]:
    lamp('Reflected shop light',xyz(*pos),power,size,'ffd199',xyz(*target))

# The pavement, shopfronts, lanterns and planting were drawn in metres.
# Position the complete street as one rigid model, including the lights.
street_rotation=Matrix.Rotation(bend,3,'Z')
for ob in set(sc.objects)-street_start:
    ob.location=market+up*2.38+street_rotation@(ob.location*.25)
    ob.rotation_euler.rotate(street_rotation)
    if ob.type=='LIGHT':
        ob.data.exposure -= 4
        if ob.data.type=='AREA':
            ob.data.size *= .25
        else:
            ob.data.shadow_soft_size *= .25
    else:
        ob.scale *= .25


group('12  •  Herbaceous banks')
rng.seed(847)
for a,t,w in sprigs:
    out=xyz(cos(a),sin(a),0)
    scramble(ledge(a,t)+out*.348,w,out)
for _ in range(29):
    a=rand(-3.04,-.14)
    out=xyz(cos(a),sin(a),0)
    scramble(ledge(a,rand(.876,.973))+out*.106,rand(.164,.47),out)
ivy=detail.emit('Ivy and gorse on Castle Rock')
ivy['breeze'] = .18
# Turn the entire fortress, its two flags and its lights about the crag.
crag_rotation=Matrix.Rotation(-.224,3,'Z')


def on_rock(p):
    return xyz(-.214,14.438,0)+crag_rotation@(p-xyz(-.77,23.6,0))


for ob in rock|{ivy}:
    ob.location=on_rock(ob.location)
    ob.rotation_euler.rotate(crag_rotation)


# The West End and the New Town, on ground that falls away behind the rock.
# The November haze is greyer than the blue air of summer.
bd.air(day='b3c1d2')
town=bd.City('West End',1767,near=14.,far=104.,top=.45,level=-3.05,turn=.21,shrink=.4,cell=(10.8,8.2),
             storey=.7,pitch=.44,street=.6,haze=(.0,.31),start=12.6)
lens=town.lens


# A continuous slope under the town. The cobbled close meets a retaining
# wall above the gardens, then the ground rolls away to the New Town.
def ground(x,d):
    b=(xyz(x,d,0)-market).dot(street_d)
    apron=market.z+2.334+.25*height(4*max(b,-11.875))+.047*min(b+11.875,0.)
    gardens=-2.041-.053*d+.471*sin(.26*x+.13*d)+.233*cos(.28*d-.17*x)
    t=min(1.,max(0.,(b-4.085)/6.114))
    lie=apron+(gardens-apron)*t*t*(3-2*t)
    t=min(1.,max(0.,(d-7.4)/6.1))
    return lie+(town.base(d)-.04-lie)*t*t*(3-2*t)


town_start=set(sc.objects)
group('10  •  Castle Gardens')
turf=surface('Autumn grass','8c913d',.791,texture=('394424',(.51,.37,3.61),.044))
setts_ground=surface('Close paving','a48a76',.611,texture=('64554d',(1.425,1.688,2.14),.027))
vs,fs,ids=[],[],[]
# One row of the mesh runs exactly along the terrace edge, avoiding
# stair-steps where the paving gives way to grass.
for j in range(193):
    for i in range(113):
        x=(i-56)*.712
        wall=(market.dot(street_d)+4.18-x*street_d.dot(east_axis))/street_d.dot(north_axis)
        d=-63.4+(wall+63.4)*j/96 if j<96 else wall+(38.4-wall)*(j-96)/96
        vs.append(xyz(x,d,ground(x,d)))
        if i and j:
            k=len(vs)-1
            fs.append((k-114,k-113,k,k-1))
            ids.append(int(j<=96))
mesh('Castle slopes and paving',vs,fs,[turf,setts_ground],False,ids)


# Terraces follow one another round the bends, with masonry footings
# beneath the lower side of each house. Widths and floors stay constant.
group('11  •  Stepped closes')
rng.seed(753)
town_stone=[keep,cap,lintel,rampart,
            ashlar('Russet ashlar','b38565','93614e','71554a',.116),
            ashlar('Grey whin','9c988e','636260','59554f',.104),
            ashlar('Oatmeal harl','e4c697','c5a382','ad9983',.082)]
stone_roofs=[slate,lead,'slate',
             surface('Weathered slate','625a58',.51,.11,('333549',(3,3,10),.009)),
             surface('Blue slate','637380',.42,.17,('252e43',(3,3,10),.013))]
for tile in (slate,*stone_roofs[3:]):
    city_bond(tile,course=.081)
    tile['bake_density']=1.19
sills_far=[lintel,cap,quoin]


def terrace(a,b,count,floors,depth=2.41,skyline=False,built=True):
    delta=b-a
    angle=atan2(delta.dot(north_axis),delta.dot(east_axis))
    length=delta.length
    joints=[0]+[(i+rand(-.192,.191))/count for i in range(1,count)]+[1]
    for i in range(count):
        p=a.lerp(b,.5*(joints[i]+joints[i+1]))
        x,d=plan(p)
        near=abs(x)<10.1 and -23<d<-7.5
        # Each pitched eave projects beyond the wall. Leave a narrow
        # rainwater gap between the skews of neighbouring roof pitches.
        w=length*(joints[i+1]-joints[i])-.157
        n=choose(floors)
        h=n*rand(.719,.869)
        z=ground(x,d)+.026
        roof=choose(['gable','gable','hip','step','front'] if not skyline else ['hip','gable'])
        wall=choose(town_stone)
        l=depth*rand(.877,1.104)
        trim,tiles=choose(sills_far),choose(stone_roofs)
        if not built: continue
        box(xyz(x,d,z-.561),(w,l,1.149),wall,.016,angle-yaw)
        city_house(x,d,z,w,l,h,wall,roof,angle,floors=n,bays=max(2,round(w/.641)),
                   detail=2 if near else 1,chimney=2 if w>2.71 else 1,trim_mat=trim,
                   roof_mat=tiles,dormers=round(w/.973),slate_dormers=True)


# The rows beyond the gardens now belong to the town of the backdrop. Only
# their random numbers are drawn, which keeps every house below as it was.
for x,d,end,y,count in [(-37,43,-23,39,6),(-22,38,-8,41,6),(-7,42,17,39,9),(18,39,36,45,7),
                         (-37,32,-15,29,8),(-12,31,9,34,9),(10,34,32,29,9)]:
    terrace(xyz(x,d,0),xyz(end,y,0),count,[2,3,3],2.165,skyline=True,built=False)
for x,d,end,y,count in [(-34,22,-18,25,7),(-34,15,-16,19,7),(-29,11,-18,13,5),
                         (17.41,24,32,21,6),(16,18,33,14,7),(17,10,32,11,6),
                         (-29,5,-21,3,3),(-20,3,-12,5,3),(14.31,5,29,3,6),
                         (-15.51,.56,-8.639,1.741,3),(16.12,-1.58,28.54,-4.2,5)]:
    terrace(xyz(x,d,0),xyz(end,y,0),count,[3,3,4,4,5],2.263,built=d<13)
high_kirk()
tolbooth_kirk()
primary()


# Extend the wynds and closes on both sides of the shops. The rows
# framing the Grassmarket turn away from the road climbing up to the arch.
for x,d,end,y,count in [(-30,2.4,-19,2.7,4),(-17.3,3.7,-1.7,3.88,6),
                         (11.664,3.58,18.68,3.53,3),(19.21,3.47,29,2.77,4),
                         (-30,-2.5,-16,-1.1,6),(-15,-1.02,-7.6,-1.87,3),
                         (8.1,-1.46,24.31,-.64,7),
                         (-28,-6.42,-14.9,-5.38,6),(14.99,-5.41,25,-7,4),
                         (-30,-11,-13,-10.31,7),(-12.5,-10.33,-5.13,-10.71,3),
                         (5.1,-10.9,19,-11.08,6),(20.2,-11.47,27,-10.84,3)]:
    terrace(on_street(x,d),on_street(end,y),count,[3,4,4,5],2.175)
# Narrow closes break up the longer houses along the market. The small
# courts carry on into the near corners of the portrait and tablet views.
for x,d,end,y,count in [(-23,-15.427,-10.261,-16.168,5),(-9.631,-16.247,-2.857,-14.486,3),
                         (3.174,-14.632,13.812,-16.714,4),(14.89,-16.63,29.9,-15.7,6),
                         (-22.42,-21.226,-11.66,-21.67,4),(-10.57,-21.64,.832,-20.261,4),
                         (2.684,-19.62,15.721,-21.613,5),(17.3,-21.669,32,-19.42,6),
                         (-16.823,-27.614,-5.312,-26.683,4),(-4.3,-26.63,3.814,-25.224,3),
                         (6.295,-24.636,13.562,-26.384,3),(15.721,-26.68,29.874,-24.877,6),
                         (-14.15,-32.831,-3.314,-31.745,4),(-1.861,-32.043,8,-29.148,4),
                         (10.179,-29.319,20.364,-32.553,4),(21.494,-32.8,34.1,-30.474,5),
                         (-7.61,-36.721,6.476,-35.937,5),(7.467,-35.168,15,-36.852,3),
                         (15.916,-36.77,26.17,-37.716,4),(-5,-41.881,11.732,-41.662,7),
                         (13.213,-41.916,30.697,-42.714,7),(-3,-47.232,17.427,-45.713,8),
                         (18.637,-46.275,29.454,-46.724,4)]:
    terrace(on_street(x,d),on_street(end,y),count,[3,3,4],2.312)


# Short returns close the gable ends round the courtyards, leaving thin
# lanes through the blocks and windows down their exposed sides.
for a,b,c in [(-11.342,.171,2.456),(15.114,.652,2.119),
              (20.482,-4.37,-2.159),(-22.63,-4.636,-3.18),
              (-17.383,-9.012,-7.01),(19.37,-9.673,-7.769),
              (-12.037,-14.51,-11.894),(10.832,-14.873,-12.651),
              (-6.542,-19.496,-17.281),(14.41,-19.803,-17.91),
              (-3.046,-24.69,-22.367),(9.21,-23.81,-22.19),
              (-3.314,-30.197,-28.276),(17.064,-29.542,-27.98)]:
    terrace(on_street(a,b),on_street(a+.194,c),1,[2,3,3],1.894)
# On a tablet the camera can look one more street to either side.
for a,b,c,d,n in [(25.453,-.524,36.284,-.91,4),(26.173,-7.1,36.62,-6.16,4),
                  (28.362,-10.577,37.71,-11.38,4),(-32.81,-25.311,-18.177,-27.31,6),
                  (-25.095,-31.718,-15.691,-32.791,4)]:
    terrace(on_street(a,b),on_street(c,d),n,[3,4,4],2.238)
terrace(xyz(18.78,-6.816,0),xyz(33.71,-10.552,0),6,[3,4,4],2.084)


# Gravel walks descend through the gardens to the foot of Castle Rock.
walk=Details()
def path(points,width):
    for (x,d),(xx,dd) in zip(points,points[1:]):
        a,b=xyz(x,d,0),xyz(xx,dd,0)
        across=up.cross(b-a).normalized()*width*.5
        count=max(1,round((b-a).length/.471))
        prev=[]
        for i in range(count+1):
            p=a.lerp(b,i/count)
            edge=[]
            for hand in (-1,1):
                x,d=plan(p+across*hand)
                edge.append(xyz(x,d,ground(x,d)+.061))
            if i:
                walk.shape([prev[0],edge[0],edge[1],prev[1]],[(0,1,2,3)],cap)
            prev=edge


for hand,n in ((-1,6),(1,4)):
    path([(hand*x,d) for x,d in [(13.2,26.4),(14.116,18.082),(14.872,11.921),(13.439,7.712),
                                   (10.662,5.317),(5.21,3.81)][:n]],1.037)
walk.emit('Garden walks')

# At the foot of Victoria Street small canvas stalls face the open square.
# All heights here are in the same quarter-scale units as the church.
group('11  •  Grassmarket')
ochre=surface('Awning saffron','eab445',.741,texture=('bd7526',(6,4,8),.006))
canvas=surface('Awning ivory','fff1d5',.861,texture=('d4b191',(7,6,11),.009))


def paving(x,d):
    return xyz(*plan(on_street(x,d)),market.z+2.426+.25*height(4*d))


def market_stall(x,d,a,tint):
    pos=paving(x,d)
    f=Front(*plan(pos),pos.z,bend+a)
    f.part(0,0,.108,1.034,.586,.344,sash)
    f.part(0,-.069,.294,1.127,.792,.057,cap)
    for i in (-1,1):
        for j in (-1,1):
            f.part(.479*i,.214*j,.329,.044,.046,.924,soot)
        f.part(.481*i,0,.828,.051,.666,.049,soot)
    for i in range(9):
        cloth=tint if i%2 else canvas
        u=(i-4)*.132
        for sign in (-1,1):
            pts=[f.p(u+v,s,z) for s,z in [(0,.913),(.426*sign,.734)] for v in (-.066,.066)]
            detail.shape(pts,[(0,1,3,2)],cloth)
            f.part(u,.426*sign,.684,.132,.019,.104,cloth)
    for j in (-1,0,1):
        f.part(.338*j,-.171,.341,.293,.392,.088,shadow)
        for k in range(6):
            f.part(.338*j+.139*((k%2)-.5),-.158+.11*((k//2)-1),.416,
                   .118,.087,.072,choose([bottle,claret,ochre,pot]))
    lamp('Market lights',f.p(0,-.15,.614),.691,.133,'ffc371')


for x,d,a,tint in [(-2.091,-6.95,1.135,claret),(-2.796,-8.369,1.163,bottle),
                   (1.874,-7.878,-1.124,ochre),(2.391,-9.22,-1.127,claret)]:
    market_stall(x,d,a,tint)
detail.emit('Canvas canopies and produce',.004)
# An octagonal stone shaft marks the change in level above the square.
p=paving(.193,-10.447)
for z,h,r,t,m in [(-.173,.14,.693,.693,cap),(.14,.21,.566,.566,granite),
                  (.209,.283,.448,.448,cap),(.278,.738,.269,.238,rampart),
                  (.738,.812,.311,.297,lintel),(.812,1.488,.144,.089,keep),
                  (1.488,1.588,.146,.142,cap),(1.582,1.842,.084,.022,gilt)]:
    rod(p+up*z,p+up*h,r,m,t,n=8)
for a,b in [(-3.531,-9.238),(3.326,-10.141),(-1.06,-5.861),(-5.744,-8.577),
            (5.223,-8.891),(2.162,-11.532),(-.464,-13.673),(-5.162,-13.411)]:
    p=paving(a,b)
    city_lamp(*plan(p),p.z,1.115,'classic',1.94)


# Autumn colour links the sheltered gardens to the gorse on the rock.
group('12  •  Princes Street Gardens')
woods=[]
twigs=Random(261)
for light,dark in [('85943b','394219'),('c69334','744419'),('d39b38','81541c'),
                   ('ab4922','652b15'),('768332','293e16'),('506230','1b2b14')]:
    woods.append(foliage('Old Town • '+light,light,(dark,(8,11,9),.104)))
foliage_batch=Details()
wood=Details()


def grove(p,h,w,tone,foliage_batch=foliage_batch,wood=wood):
    fork=p+up*(h*.416)
    wood.beam(p-up*.19,fork,h*.034,bark,6,h*.024)
    for j in range(9):
        a=j*2.397
        r=w*rand(.439,.761)
        u=xyz(cos(a),sin(a),0)
        center=fork+up*(h*(.106+j*.044+rand(-.035,.057)))+u*w*(1.-j*.114)
        wood.beam(fork,center,h*.017,bark,5,.012)
        points=[]
        faces=[]
        for z,s in [(-.861,.371),(-.294,.911),(.263,1.),(.842,.511)]:
            for k in range(7):
                angle=a+k*2*pi/7+.38*z
                q=xyz(cos(angle)*s,sin(angle)*s,z)
                points.append(center+q*r*rand(.761,1.176))
                if z>-.8:
                    a0=len(points)-1
                    b0=a0+1 if k<6 else a0-6
                    faces.append((a0-7,b0-7,b0,a0))
        faces.extend([tuple(reversed(range(7))),tuple(range(21,28))])
        shade=tone if j<5 else choose([tone,tone,max(0,tone-1)])
        foliage_batch.shape(points,faces,woods[shade])
        # A few lifted sprays give each crown a dappled outer edge.
        if p.dot(north_axis)>25: continue
        for k in range(16 if p.dot(north_axis)<1 else 8):
            phi=a+k*2.399
            ray=xyz(cos(phi),sin(phi),twigs.uniform(-.49,.742)).normalized()
            across=up.cross(ray).normalized()
            root=center+ray*r*.609
            tip=root+(ray+up*twigs.uniform(-.224,.618))*r*twigs.uniform(.446,.794)
            mid=root.lerp(tip,.517)
            blade=across*r*.271
            foliage_batch.shape([root,mid-blade,tip,mid+blade],[(0,1,2,3)],woods[twigs.choice([shade,tone])])


rng.seed(673)
for i in range(47):
    a=rand(-3.18,-.056)
    t=rand(.142,.512)
    p=on_rock(ledge(a,t)-xyz(.173*cos(a),.173*sin(a),.173))
    if abs(p.dot(east_axis))<3 and t>.28: continue
    kirk=abs(p.dot(east_axis)-10.1)<2.2 and p.dot(north_axis)<10.6
    grove(p,rand(.741,1.728),rand(.416,.807),choose([0,1,4,4,5]),
          *(Details(),Details()) if kirk else (foliage_batch,wood))
# The short trees that root directly in rock fissures follow their ledge
# in the mobile surface bake. Keep the taller park trees independent.
wood.emit('Ledge scrub • stems')
scrub=foliage_batch.emit('Ledge scrub • rowans')
scrub['breeze']=.284
faces=scrub.data.polygons
faces.foreach_set('use_smooth',[True]*len(faces))
for x,d,r,n in [(-20.88,7.39,1.63,6),(-12.47,9.173,2.48,14),(-7,4,2.4,10),
                (.13,1.31,3.276,18),(5.37,1.66,2.93,11),(11.673,4.81,3.299,18),
                (14.34,14.83,3.63,10),(18,-5.93,2.713,12),(-3,-4.1,2.07,7)]:
    tone=choose([0,1,2,3,4,5])
    for j in range(n):
        a=rand(0,2*pi)
        radius=r*rand(.124,1.1)
        b,c=x+radius*cos(a),d+radius*sin(a)
        # No tree grows through the walls of the Tolbooth Kirk.
        kirk=abs(b-10.2)<2.1 and 3.2<c<10.4
        grove(xyz(b,c,ground(b,c)),rand(1.612,3.437),rand(.697,1.257),
              choose([tone,tone,0,2,3,5]),*(Details(),Details()) if kirk else (foliage_batch,wood))
# These trees made way for the town. Drawing them on a spare sheet leaves
# the random numbers, and with them the trees of the market, unchanged.
for i in range(109):
    x,d=rand(-33,33),choose([28.1,36.73,47.58])+rand(-.794,.671)
    grove(xyz(x,d,0),rand(1.184,2.696),rand(.537,1.11),choose([0,4,5]),Details(),Details())
for x,d in [(-16,-4.12),(-10.1,-3.29),(-7.23,1.319),(-2.47,1.519),(7.41,1.44),
            (9.267,-3.991),(14.3,-3.24),(-4.089,-12.74),(5.33,-13.85),(11.63,-12.87),
            (5.642,-19.026),(9.283,-18.681),(-3.471,-18.937),(3.02,-22.808),(12.34,-22.994),
            (6.53,-27.236),(8.331,-27.311),(-7.193,-29.566),(13.4,-33.292),
            (24.35,-9.263),(27.247,-4.435),(-10.2,-23.901),(-3.381,-12.637)]:
    b,c=plan(on_street(x,d))
    grove(xyz(b,c,ground(b,c)),rand(2.18,3.42),rand(.84,1.3),choose([0,1,2,3,3,5]))
# Princes Street Gardens below the north face of the rock, the slope of
# Johnston Terrace on the south side and the limes of the Meadows.
rng.seed(1902)
for x,d,r,n in [(12.7,12.6,1.7,6),(15.6,13.6,1.1,4),(12.6,18.4,1.5,5),(15.5,19.7,1.1,4),
                (12.2,23.8,1.6,5),(15.4,25.6,1.,3),(11.6,29.4,1.8,4),(-14.7,17.2,1.8,5),
                (-13.8,22.6,1.6,4),(-22.8,18.4,3.1,7),(-27.6,19.1,3.1,7)]:
    for j in range(n):
        a,radius=j*2.4+rand(-.5,.5),r*sqrt((j+.6)/n)
        b,c=x+radius*cos(a),d+1.15*radius*sin(a)
        grove(xyz(b,c,ground(b,c)),rand(1.4,2.5),rand(.55,.92),choose([0,1,1,2,2,3]))
wood.emit('Garden trunks')
autumn_crowns=foliage_batch.emit('Copper beeches and limes')
autumn_crowns['breeze']=.284
faces=autumn_crowns.data.polygons
faces.foreach_set('use_smooth',[True]*len(faces))


# Raking light picks out the crag below the floodlit batteries.
for x,d,h,a,b,z,power in [(-8.41,1.31,2.832,-5.639,8.59,4.862,21.4),
                          (-3.46,.45,1.627,-2.25,8.719,4.27,15.89),
                          (4.941,1.441,2.87,3.281,7.941,5.312,24.1)]:
    lamp('Rock floodlight',xyz(x,d-1.743,h+.91),power*2.74,2.461,'ffb56e',xyz(a,b,z))
lamp('Palace wash',xyz(-3.53,2.114,11.639),71.4,3.719,'ffcc9c',xyz(-2.109,11.266,9.285))
for x,d in [(-.31,-9.18),(1.74,-6.86),(-2.911,-7.814),(-3.71,-13.43)]:
    p=paving(x,d)
    lamp('Market pool',p+up*1.887,3.981,1.193,'ffb366',p)


near_town=set(sc.objects)-town_start

# --- West of the castle -------------------------------------------------------
# Degrees from due west: Hillend 73 and Scald Law 53 left, Barclay Church 37,
# Heriot's 34, Murrayfield 12, Usher Hall 8 left, St Mary's 0, Clermiston
# Tower 3, the Caledonian Hotel 4, the bridges 21 to 26, Fettes 34 and the
# Ochils 28 to 48 right. A degree takes .27 m of the picture on the left and
# .37 m on the right. What the rock would hide steps out beside it.


def lancets(b,x,y,w,rows,mat='smoke'):
    """Pairs of pointed openings on the four sides of a tower of width w."""
    for z,h,n in rows:
        for k in range(4):
            for i in range(n):
                bd._pane(b,x,y,k*pi/2,w/2+.012,(i-(n-1)/2)*.42*w,z,.24*w,h,mat,True)


def spire(b,x,y,z,w,h,mat,pins=.3):
    """An octagonal stone spire between four corner pinnacles."""
    bd.lathe(b,x,y,[(z,.56*w),(z+.05*h,.49*w),(z+h,.012*w)],mat,8,pi/8)
    for i in (-1,1):
        for j in (-1,1):
            bd.lathe(b,x+.44*w*i,y+.44*w*j,[(z-.12*h,.11*w),(z+.07*h,.11*w),(z+pins*h,.008*w)],mat,6)
    b.vertical(x,y,z+.97*h,z+1.06*h,.018*w,'d9a441',n=4)


def pitched(b,x,y,w,l,z,h,roof,wall,along=False):
    """A gabled roof over a block, its ridge towards the viewer or along the street."""
    if along:
        ends=[[(x+i*w/2,y+j*l/2,z) for j in (-1,1)]+[(x+i*w/2,y,z+h)] for i in (-1,1)]
        b.face([ends[0][0],ends[1][0],ends[1][2],ends[0][2]],roof)
        b.face([ends[1][1],ends[0][1],ends[0][2],ends[1][2]],roof)
        b.face([ends[0][1],ends[0][0],ends[0][2]],wall)
        b.face([ends[1][0],ends[1][1],ends[1][2]],wall)
    else:
        ends=[[(x+i*w/2,y+j*l/2,z) for i in (-1,1)]+[(x,y+j*l/2,z+h)] for j in (-1,1)]
        b.face([ends[0][0],ends[0][2],ends[1][2],ends[1][0]],roof)
        b.face([ends[0][1],ends[1][1],ends[1][2],ends[0][2]],roof)
        b.face(ends[0],wall)
        b.face([ends[1][1],ends[1][0],ends[1][2]],wall)


def st_marys():
    """St Mary's Cathedral from the east: the spire of the crossing before the two of the west front."""
    b=bd.city_parts()
    wall,dark,roof='776c61','5d554f','56606b'
    for x,y,w,l,h in ((0,0,1.04,5.2,1.55),(0,.2,3.1,.98,1.55)):
        b.block(x,y,h/2,w,l,h,wall)
        pitched(b,x,y,w*1.06,l*1.04,h,.78,roof,wall,along=w>l)
    for x in (-.86,.86):
        b.block(x,-.2,.5,.7,4.4,1.,wall)
    for i in range(3):
        bd._pane(b,0,0,0,2.612,(i-1)*.29,.42,.2,.86-.18*abs(i-1),'honey',True)
    for x,y,w,z,h in ((0,.2,1.02,3.14,3.86),(-.98,2.6,.74,2.62,2.5),(.98,2.6,.74,2.62,2.5)):
        b.block(x,y,z/2,w,w,z,dark)
        for q in (.52,.76,1.):
            b.block(x,y,q*z-.03,w*1.1,w*1.1,.07,wall)
        lancets(b,x,y,w,((.55*z,.19*z,2),(.79*z,.17*z,2)))
        spire(b,x,y,z,w,h,dark)
    return b


def usher_hall():
    """A round front of pale stone under a low copper dome."""
    b=bd.city_parts()
    wall=bd.facade('c2b6a2',.52,1.25,pane=(.42,.62),lit=.6)
    b.block(0,1.5,1.05,4.9,3.,2.1,wall)
    b.block(0,1.5,2.17,5.1,3.2,.14,'d3c7b3')
    bd.lathe(b,0,0,[(0,2.3),(2.2,2.3)],wall,24)
    bd.lathe(b,0,0,[(2.2,2.46),(2.38,2.46),(2.38,2.2),(2.72,2.2),(2.72,2.28),(2.8,2.28)],'d3c7b3',24)
    bd.lathe(b,0,0,[(2.8,2.18)]+[(2.8+1.02*sin(a),2.18*cos(a)) for a in (.28,.58,.9,1.2,1.42)],'copper',24)
    bd.lathe(b,0,0,[(3.79,.3),(4.,.27),(4.16,.03)],'copper',10)
    for k in range(5):
        bd._pane(b,0,0,(k-2)*.42,2.32,0,.1,.42,.95,'honey')
    return b


def caledonian():
    """The Caledonian Hotel, five floors of red sandstone with gables in the steep roof."""
    b=bd.city_parts()
    tone='a5553b'
    wall=bd.facade(tone,.42,.58,pane=(.44,.62),frame='c08a6c',lit=.42)
    for x,y,w,l,h in ((0,0,7.6,1.9,3.2),(-2.95,1.9,1.8,3.2,3.2)):
        b.block(x,y,h/2,w,l,h,wall)
        b.block(x,y,h+.03,w+.18,l+.18,.12,'b97456')
        bd.frieze(b,x,y,[(h+.09,w+.05,l+.05),(h+.83,max(.2,w-.86),max(.2,l-.86)),
                         (h+.97,max(.1,w-1.5),max(.1,l-1.5))],'59606b')
    for x,w in ((-3.1,1.3),(-1.05,.98),(1.05,.98),(3.1,1.3)):
        b.block(x,-.98,1.84,w,.16,3.68,wall)
        bd.polygon(b,[(x-w/2,3.68),(x+w/2,3.68),(x+.3*w,4.06),(x,4.5),(x-.3*w,4.06)],-1.05,.2,tone)
        bd._pane(b,x,0,0,1.075,0,3.62,.17*w,.36,'cool')
    for i in range(9):
        if i%3!=1: b.block((i-4)*.62,-.72,3.6,.24,.3,.4,tone)
    for x in (-2.1,0,2.1):
        b.block(x,.2,4.32,.52,.24,.56,'8d5140')
    return b


def register_house():
    """West Register House on Charlotte Square, a tall green dome over a columned porch."""
    return bd.domed(3.9,1.75,wall='bdb09c',cap='copper',wings=1.25,drum=.24)


def fettes():
    """Fettes College: a French chateau with a slim central steeple."""
    b=bd.city_parts()
    wall=bd.facade('b5a690',.3,.42,pane=(.42,.6),lit=.4)
    tone,roof='b5a690','4d5662'
    for x,y,w,l,h in ((0,0,5.4,1.,1.2),(-2.6,.1,1.1,1.5,1.42),(2.6,.1,1.1,1.5,1.42)):
        b.block(x,y,h/2,w,l,h,wall)
        pitched(b,x,y,w*1.02,l*1.08,h,.78,roof,tone,along=w>l)
    b.block(0,-.12,1.5,.78,.96,3.,tone)
    lancets(b,0,-.12,.8,((1.1,.5,2),(1.95,.7,2)))
    bd.frieze(b,0,-.12,[(3.,.92,1.08),(3.42,.5,.62)],roof)
    b.vertical(0,-.12,3.4,3.7,.2,tone,n=8)
    bd.lathe(b,0,-.12,[(3.7,.3),(4.9,.02)],roof,8)
    for x,y,h in ((-3.1,-.6,1.5),(-2.1,-.6,1.5),(2.1,-.6,1.5),(3.1,-.6,1.5),(-.46,-.62,2.9),(.46,-.62,2.9)):
        b.vertical(x,y,0,h,.17,tone,n=8)
        bd.lathe(b,x,y,[(h,.22),(h+.72,.01)],roof,8)
    return b


def heriots():
    """George Heriot's: a square Renaissance palace, a turreted tower on every corner."""
    b=bd.city_parts()
    tone,trim,roof='a2937d','b9ab94','55606c'
    wall=bd.facade(tone,.42,.72,pane=(.4,.56),lit=.42)
    for x,y,w,l in ((0,-1.7,4.6,.9),(0,1.7,4.6,.9),(-1.85,0,.9,2.6),(1.85,0,.9,2.6)):
        b.block(x,y,1.3,w,l,2.6,wall)
        pitched(b,x,y,w,l,2.6,.5,roof,tone,along=w>l)
    for i in (-1,1):
        for j in (-1,1):
            x,y=2.05*i,1.9*j
            b.block(x,y,1.8,1.3,1.3,3.6,wall)
            b.block(x,y,3.63,1.45,1.45,.12,trim)
            b.block(x,y,3.78,1.05,1.05,.2,'717a80')
            for u in (-1,1):
                for v in (-1,1):
                    q=x+.6*u,y+.6*v
                    b.vertical(*q,3.,3.92,.17,tone,n=8)
                    bd.lathe(b,*q,[(3.92,.21),(4.02,.2),(4.17,.09),(4.31,.015)],trim,8)
    # The clock tower over the gate carries an eight-sided lantern.
    b.block(0,-2.1,1.85,1.1,1.,3.7,tone)
    b.vertical(0,-2.1,3.6,4.35,.47,trim,n=8)
    for k in range(8): bd._pane(b,0,-2.1,k*pi/4+pi/8,.44,0,3.72,.19,.5,'smoke')
    bd.lathe(b,0,-2.1,[(4.35,.56),(4.55,.52),(4.82,.31),(4.94,.13),(5.16,.11),(5.28,.015)],'6f8688',8)
    return b


def crescent(r=4.5,n=9,floors=4):
    """A New Town crescent, open towards the viewer round its garden."""
    b=bd.city_parts()
    tone,roof='c3b6a1','58616c'
    h,l=.56*floors,1.2
    wall=bd.facade(tone,.36,.56,pane=(.42,.62),lit=.36)
    def at(i,q): return q*cos((.05+.9*i/n)*pi),.86*q*sin((.05+.9*i/n)*pi)
    for i in range(n):
        p,q=at(i,r),at(i+1,r)
        s,t=at(i,r+l),at(i+1,r+l)
        m,o=at(i,r+l/2),at(i+1,r+l/2)
        b.face([(*q,0),(*p,0),(*p,h),(*q,h)],wall)
        b.face([(*s,0),(*t,0),(*t,h),(*s,h)],wall)
        b.face([(*q,h),(*p,h),(*m,h+.36),(*o,h+.36)],roof)
        b.face([(*s,h),(*t,h),(*o,h+.36),(*m,h+.36)],roof)
        b.block((m[0]+p[0])/2,(m[1]+p[1])/2,h+.38,.26,.26,.5,'8f8171')
    for i,flip in ((0,1),(n,-1)):
        p,m,s=at(i,r),at(i,r+l/2),at(i,r+l)
        b.face([(*p,0),(*s,0),(*s,h),(*m,h+.36),(*p,h)][::flip],tone)
    b.face([(*at(i,.8*r),.05) for i in range(n+1)],'7c8a4b')
    return b


def forth_bridge(l=5.6,h=.78):
    """Three double cantilevers of red steel tubes, joined by short girders, and the approach viaducts."""
    b=bd.city_parts()
    red,pier='b2402c','b9a88f'
    w,road,arm,half=.16,.4*h,.127*l,.0155*l
    step=2*(arm+half)+.066*l
    centres=(-step,0,step)
    for c in centres:
        for y in (-w,w):
            for s in (-1,1):
                foot,top=(c+s*half,y,.02*h),(c+s*half,y*.42,h)
                b.tube(foot,top,.04*h,red,.034*h,n=5)
                upper=[(c+s*(half+arm*t),y*(.42+.2*t),h+(road+.13*h-h)*t) for t in (0,.25,.5,.75,1)]
                lower=[(c+s*(half+arm*t),y*(1.-.42*t),.05*h+(road-.05*h)*(1-(1-t)**1.8)) for t in (0,.25,.5,.75,1)]
                for a,q in zip(upper,upper[1:]): b.tube(a,q,.024*h,red,n=4)
                for a,q in zip(lower,lower[1:]): b.tube(a,q,.034*h,red,n=4)
                for k in range(4):
                    b.tube(lower[k],upper[k+1],.02*h,red,n=3)
                    b.tube(upper[k],lower[k+1],.014*h,red,n=3)
            b.tube((c-half,y*.42,h),(c+half,y*.42,h),.026*h,red,n=4)
            b.tube((c-half,y,.05*h),(c+half,y*.42,h),.018*h,red,n=3)
            b.tube((c+half,y,.05*h),(c-half,y*.42,h),.018*h,red,n=3)
        for s in (-1,1):
            b.vertical(c+s*half,0,-.1*h,.05*h,.13*h,pier,.1*h,8)
    end=step+arm+half
    for a,q in ((-step,0),(0,step)):
        m=(a+q)/2
        for z in (road,road+.13*h):
            b.block(m,0,z,.07*l,1.2*w,.026*h,red)
    b.block(0,0,road+.03*h,2*end,.9*w,.035*h,'7b4a40')
    for s,n in ((-1,6),(1,3)):
        reach=.052*l*n
        b.block(s*(end+reach/2),0,road+.02*h,reach,.8*w,.06*h,red)
        for k in range(n+1):
            b.block(s*(end+.052*l*k),0,road/2-.04*h,.022*h+.012*l,.9*w,road+.08*h,pier)
    for k in range(25):
        b.block((k/12-1)*end,-w*.7,road+.09*h,.012*l*.42,.02,.02,bd._spark('ffd08a',6.))
    return b


def queensferry(l=5.4,h=1.16):
    """Queensferry Crossing: three slim white masts, each with a fan of white cables."""
    b=bd.city_parts()
    road,white=.3*h,'f3f2ee'
    b.block(0,0,road,l,.09,.035*h,'dfe0de')
    for i in (-1,0,1):
        c=.255*l*i
        b.vertical(c,0,-.05*h,h,.026*h,white,.014*h,n=6)
        for s in (-1,1):
            for k in range(1,9):
                b.tube((c,0,h*(.56+.05*k)),(c+s*.0158*l*k,0,road),.0052*h,white,n=3)
    for k in range(-5,6):
        if abs(k)>3: b.block(.092*l*k,0,road/2,.012*l,.05,road,'d5d3cd')
    b.block(0,-.02,h*1.01,.03,.03,.03,bd._spark('ff4a30',7.))
    return b


def coast(u):
    """Where the town ends above the Firth, as a line in the picture."""
    return float(np.interp(u,(4.5,6.,8.,12.,16.,23.,32.),(.45,.4565,.461,.4665,.4695,.4745,.479)))


def beyond(x,d):
    """The town leaves out Castle Rock, the gardens at its foot, the older rows and the Firth."""
    u,top=lens.see(x,d,town.base(d))
    if u>4.5 and top<coast(u): return False
    if d<30 and ((x+.2)/14.6)**2+((d-14.4)/14.6)**2<1: return False
    if 9<x<16.6 and d<30: return False
    return d>(15.4 if x<0 else 13.)


def district(x,d):
    r=town.rng.random()
    if ((x+30)/9)**2+((d-24)/5.5)**2<1: return 'park'                    # The Meadows
    if x>0:
        if d<43: return 'square' if r<.05 else 'quarter'                    # New Town
        if d<49: return 'park' if r<.6 else 'quarter'                       # Water of Leith
        return 'park' if r<.16 else 'villas' if r<.3 else 'quarter'
    if d<48: return 'park' if r<.05 else 'quarter'
    if d<66: return 'industry' if r<.1 else 'estate' if r<.17 else 'park' if r<.28 else 'quarter'
    return 'villas' if r<.34 else 'park' if r<.5 else 'copse' if r<.62 else 'estate' if r<.7 else 'quarter'


def west_end():
    """The town, with the towers a local looks for."""
    town.avenue([(17.1,13.),(16.9,20.),(16.6,28.),(16.4,34.)],2.1)          # Princes Street
    town.avenue([(-15.4,16.),(-14.6,30.),(-13.8,44.)],1.5)                   # Lothian Road
    town.put(st_marys(),*town.spot(-7.85,.4975),.1,name="St Mary's Cathedral",flood=.12,haze=.14,scale=1.22)
    town.put(usher_hall(),*town.spot(-10.7,.5385),.2,name='Usher Hall',flood=.4,scale=.92)
    town.put(caledonian(),*town.spot(12.1,.5145),.16,name='Caledonian Hotel',flood=.28,scale=.88)
    town.put(bd.church(5.4,wall='a39581',cap='6d675f',roof='slate',head='tiers',slim=.9,nave=.62),
             *town.spot(9.8,.5385),.5,name="St Cuthbert's",flood=.35,haze=.06)
    town.put(bd.tower(4.5,.62,wall='b0a28e',head='pyramid',cap='8d8172',share=.8,clock=False),
             *town.spot(14.3,.5025),.3,name="St George's West",flood=.2)
    town.put(register_house(),*town.spot(15.6,.4985),.28,name='West Register House',flood=.4)
    x,d=town.spot(19.3,.4965)
    town.reserve(x,d-3.4,11.,5.,.08)
    town.put(crescent(),x,d,.08,name='New Town crescent',flood=.12)
    town.put(fettes(),*town.spot(18.,.4735),-.12,name='Fettes College',flood=.3,haze=.26,scale=.86)
    town.put(bd.gasometer(2.4,tone='4e7391'),*town.spot(21.3,.4765),name='Granton gasholder')
    town.put(bd.church(7.,wall='8a7e70',cap='7d7267',roof='slate',head='needle',slim=.74,nave=.5,clock=False),
             *town.spot(-16.4,.5235),.4,name='Barclay Church',flood=.08,haze=.12)
    town.put(bd.church(4.6,wall='9b8e7e',cap='6f675f',roof='slate',slim=.8,clock=False),
             *town.spot(-13.2,.498),-.5,name='Palmerston Place Church')
    x,d=town.spot(-12.,.467)
    town.reserve(x,d-5.2,9.4,5.4,.2)
    town.put(murrayfield(),x,d,.2,name='Murrayfield')
    town.fill(district,walls=('bfad90','ad9b80','cbb997','9d8e79','b5a182','93877a','c4b391'),
              roofs=('4c5663','58636f','444e5a','5f6871','515a62','676869'),roof=('gable','gable','hip'),
              floors=(4,4,4,5),rise=.27,frame='d8ccb6',pane=(.44,.6),where=beyond,apron=.3,lit=.33,lamps=6,
              trees=('b8862f','8d6a33','a85d2a','7f7a42','5f6a3a','7c6853'),leafy=1.15,slabs=(4,5,5),
              paving='9d958b',lawn='7f8a4a',crops=('8b8c50','a08f55','767f49'))
    town.stats()


def murrayfield():
    """The rugby ground, with a slim mast over each corner."""
    b=bd.stadium(7.6,5.6,2.3,tone='aeb3b8',roof='cdd2d6',masts=0)
    for i in (-1,1):
        for j in (-1,1):
            b.vertical(3.6*i,2.5*j,0,4.5,.06,'d8dade',n=5)
            b.block(3.56*i,2.48*j-.05,4.5,.34,.08,.17,bd._spark('ffe9c4',3.2))
    return b


def firth():
    """The Firth of Forth narrows on the left at Queensferry, where the bridges cross to Fife."""
    near,far,top=92.,176.,.4412
    level=lens.at(0.,.4765,near)[1]
    sea=bd.water('Firth of Forth',near=near,far=far,level=level,top=top,deep='35596c',haze=(.06,.36),
                 left=1.,glitter=.5)
    def afloat(parts,name,u,d,turn,haze,**options):
        return bd.put(parts,name,u/lens.scale(d,sea.base(d)),d,sea.base(d)-.02,turn,haze=haze,paint=True,**options)
    afloat(queensferry(),'Queensferry Crossing',7.4,164.,-.1,.2,scale=3.)
    afloat(forth_bridge(),'Forth Bridge',8.9,142.,-.14,.1,scale=2.5,flood=.4)
    afloat(bd.ship(1.7,'cargo',hull='54332e'),'Tanker off Hound Point',19.6,158.,2.9,.12)
    return sea


def horizon():
    """Long and smooth: the Pentlands fall away to the right, the Ochils stand beyond Fife."""
    south=bd.mountains('Pentland Hills',[(-31,1.9),(-26,2.2),(-22.6,2.5),(-20.8,2.95),(-19.8,3.),(-18.8,2.42),
                                         (-17.4,2.84),(-16.2,2.2),(-15.2,1.9),(-14.2,2.1),(-13.2,1.88),(-12.6,1.95),
                                         (-11.8,1.38),(-10.8,1.45),(-9.8,1.12),(-8.4,.86),(-6.8,.6),(-5.,.42),(0,.24),
                                         (4,.1),(6,-.3),(31,-1.5)],
                       d=205.,foot=.4488,haze=.3,rugged=.42,treeline=.3,seed=11,soft=True,detail=.75,
                       rock=('8a6d57','77704f'),cover=('5f7046','848650'),mist=.4)
    # The dry ski slope at Hillend, a pale line that is lit after dark.
    run,line,d=bd.city_parts(),[],south.points[0,0,1]-6.
    for i in range(9):
        t=.14+.085*i
        u,top=lens.see(*south.slope(-20.5+.5*t,t))
        line.append([(x,d,z) for x,z in (lens.at(u+w,top,d) for w in (-.05-.06*t,.05+.06*t))])
    for k,((a,b),(p,q)) in enumerate(zip(line,line[1:])):
        run.face([p,q,b,a],'b4b99c')
        run.block(b[0]+.1,d-.1,b[2],.06,.02,.06,bd._spark('fff0d0',5.))
    bd.put(run,'Hillend ski slope',0,0,0,haze=.22,paint=True)
    wooded=bd.hills('Corstorphine Hill',[(-31,-1.5),(-11.2,-.5),(-9.8,.1),(-8.4,.5),(-7.,.78),(-5.6,.92),(-3,1.),(2,.9),
                                         (4.4,.66),(5.6,.3),(6.6,-.2),(8.,-.8),(31,-2.)],
                    d=121.,foot=.4497,haze=.17,seed=4,woods=('5b5a38','8a6d3a'),canopy=.1,detail=.65,
                    lights=(60,-10.,5.))
    bd.put(bd.tower(1.,.27,wall='8f8474',head='merlons',share=.86,clock=False,storeys=3),'Clermiston Tower',
           *wooded.crest(-6.05),haze=.12,paint=True)
    bd.hills('Fife',[(-31,-1.5),(3.,-.6),(5.4,.2),(7.2,.42),(8.6,.3),(10.4,.26),(12.4,.44),(14.4,.36),(16.6,.55),
                     (18.8,.42),(21,.62),(24,.7),(31,.6)],
             d=190.,foot=.4414,haze=.26,seed=9,woods=('6a6d46','8f8450'),canopy=.03,detail=.65,lights=(48,6.,23.))
    # Dumyat rises steeply at the western end. Glens notch the long, level crest.
    bd.mountains('Ochil Hills',[(-31,-2.),(3.4,-.6),(4.9,.3),(5.9,.98),(6.5,1.1),(7.2,.94),(8.2,1.26),(9.2,1.36),
                                (9.8,1.26),(11.2,1.5),(12.6,1.6),(13.5,1.46),(14.6,1.55),(15.8,1.34),(17,1.3),
                                (18,1.04),(19.6,.92),(21.4,.66),(24,.56),(31,.4)],
                 d=232.,foot=.4412,haze=.44,rugged=.5,treeline=.22,seed=21,soft=False,detail=.7,
                 rock=('8c7a63','7c7a5b'),cover=('6f7a52','8b8a5c'),mist=.3)


group('12  •  West of the castle')
# George Heriot's stands on its terrace where the slope climbs to Lauriston.
box(xyz(-16.3,8.95,-1.5),(5.3,4.7,3.4),rampart,.02,.1-yaw)
bd.put(heriots(),"George Heriot's",-16.3,8.95,.18,.1,flood=.25,scale=.92)
west_end()
firth()
horizon()


# A band of haar settles into the gardens beyond the castle. Use optical
# depth so a house and the trees beside it fade at the same rate.
def low_mist(mat):
    nt=mat.node_tree
    output=nt.nodes.get('Material Output')
    source=output.inputs['Surface'].links[0].from_socket
    mist=nt.nodes.new('ShaderNodeEmission')
    for frame,phase in moments:
        key(mist.inputs[0],'default_value',color(palettes[phase][5],.776),frame)
    blend=nt.nodes.new('ShaderNodeMixShader')
    camera_data=nt.nodes.new('ShaderNodeCameraData')
    fade=nt.nodes.new('ShaderNodeMapRange')
    fade.interpolation_type='SMOOTHSTEP'
    for name,value in [('From Min',211.),('From Max',254.),('To Min',0.),('To Max',.714)]:
        fade.inputs[name].default_value=value
    nt.links.new(camera_data.outputs['View Z Depth'],fade.inputs[0])
    nt.links.new(fade.outputs[0],blend.inputs[0])
    nt.links.new(source,blend.inputs[1])
    nt.links.new(mist.outputs[0],blend.inputs[2])
    nt.links.new(blend.outputs[0],output.inputs['Surface'])


fading={m for ob in near_town if ob.type=='MESH' for m in ob.data.materials}
for mat in fading:
    low_mist(mat)

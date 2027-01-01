"""Wind farm among the skerries of the Norwegian coast. Built with the shared helpers in landscapes.py.

Behind the rotors: a fishing village and a farm on two islands joined by a road bridge, a wooded
ridge with a row of still turbines, and the fells on both sides of a fjord.
"""

from math import degrees, hypot, radians
from random import Random
from mathutils.bvhtree import BVHTree
from city_kit import city_parts
from civic import rings
from country_homes import Frame, finish
from hillside import aim_camera, color, foliage
from scene_paths import art

# Look down the chain of islets from across the cape. The longer lens keeps
# the third rotor legible and separates it from the headland behind it.
distance = 140 if 'wide' in args else 154
elevation = 13.7
angle = radians(elevation)
eye = xyz(-3.4, -distance*cos(angle), 4.24+distance*sin(angle))
aim_camera(eye, elevation, 290)
import backdrop as bd
import numpy as np
for i in range(5):
    bpy.data.objects.remove(sc.objects['Valley %d'%i])

# A headland facing the North Sea. The CSV is shared with the moving rotors.
table=art('wind')/'turbines.csv'
hubs=[tuple(map(float,row.split(','))) for row in table.read_text().splitlines()]
# All three installations use the same tower and rotor. The hub is just
# forward of the foundation, 36 degrees off the camera's centre line.
machine_scale=hubs[0][3]/4.66
axis=xyz(.588,.809,0)
lateral=xyz(.809,-.588,0)


def foundation(hub):
    x,d,z,_=hub
    return x+.588*.72*machine_scale,d+.809*.72*machine_scale,z-7.74*machine_scale


pad_x,pad_d,_=foundation(hubs[0])
group('09  •  West cape')
surface('Moor','859150',.83,texture=('394d31',(.72,.62,1.7),.061))
surface('Shingle','c8b99c',.79,texture=('786c57',(7,5,5),.032))
surface('Wheel track','d0c0a0',.77,texture=('a5967d',(8,10,7),.026))
surface('Verge','9d9561',.81,texture=('5d542f',(2.8,2,5),.027))
surface('Driftwood','aa8b6b',.76,texture=('514336',(9,11,1.4),.024))
surface('Rotor enamel','e5eeef',.32,.14)
surface('Rescue orange','e75f32',.37,.09)
surface('Enamel','fafafa',.23,.21)
surface('Signal','ff5726',.33,.05,glow=1.64)
surface('Teal','28697a',.34,.28)
# Enclose the channel with tapering, wooded granite headlands. A broken
# tidal band follows world height, including the low skerry in the middle.
# Leave open water on the port side even at maximum landscape orbit.
water(-1.65, -58, 54, setback=distance-focus+16)
surface('Tidal granite','777775',.62,texture=('343a42',(2.2,1.82,4.7),.095))
turf=surface('Cape turf','657443',.9,texture=('1f3929',(1.28,1.12,1.86),.09))
nt=turf.node_tree
base=nt.nodes['Principled BSDF'].inputs['Base Color']
tint=base.links[0].from_socket
coordinate=nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(nt.nodes['Texture Coordinate'].outputs['Object'],coordinate.inputs[0])
height=nt.nodes.new('ShaderNodeMath')
height.operation='MULTIPLY_ADD'
nt.links.new(nt.nodes['Noise Texture'].outputs[0],height.inputs[0])
height.inputs[1].default_value=.86
nt.links.new(coordinate.outputs['Z'],height.inputs[2])
tide=nt.nodes.new('ShaderNodeMapRange')
nt.links.new(height.outputs[0],tide.inputs[0])
tide.inputs['From Min'].default_value=-1.22
tide.inputs['From Max'].default_value=-.928
shore=nt.nodes.new('ShaderNodeMixRGB')
nt.links.new(tide.outputs[0],shore.inputs[0])
shore.inputs[1].default_value=color('343f3a')
nt.links.new(tint,shore.inputs[2])
nt.links.new(shore.outputs[0],base)

rng.seed(337)

for x,d,span,h in [(-30.2,33.5,16.8,2.1),(24,32,24,1.68),(-3.7,35,8.2,.79)]:
    def cape(u,v):
        ridge=(1-u*u)*(1-v*v)
        grain=.081*sin(28*u-v*7.1)+.053*cos(13*v+34*u)+.036*sin(46*u+24*v)
        return xyz(x+span*u, d+4*v+.58*sin(9*u),
                   -2.05+h*ridge*(1+.21*cos(13*u)+.12*sin(8*v+17*u)+grain))
    grid_mesh('Shore',142,56,lambda i,j:cape(i/71-1,j/28-1),'Cape turf')
    # Exposed granite clusters along the outcrops. Put the smallest, lowest
    # stones in the wet dark band and bury each shelf on its upslope side.
    for j in range(88):
        u,v=rand(-1,1),rand(-.95,.48)
        p=cape(u,v)
        if p.z < -1.84: continue
        r=rand(.15,.54) if p.z < -1.2 else rand(.09,.36)
        for k in range(4):
            scale=r if not k else r*rand(.24,.73)
            q=p if not k else cape(u+rand(-1.93,1.93)*r/span,v+rand(-1.48,1.26)*r/4)
            stone=rock(q-up*scale*.47,(scale*1.48,scale*1.31,scale*.76))
            if q.z< -1.375 or k==2:
                stone.data.materials[0]=material('Tidal granite')
    # Fine static ground cover is part of the distant lighting pass. Only
    # the taller tree crowns and the heath in front move in the wind.
    for j in range(3600):
        u,v=rand(-1,1),rand(-.98,.54)
        p=cape(u,v)
        if p.z< -1.57 or abs(x+span*u)>20*(1+d/focus): continue
        patch=.81+.36*sin(16*u+4.76*v)+.23*cos(23*u-7*v)
        height=patch*rand(.164,.417)
        tuft(p-up*.057,height,rand(.194,.375),14,1 if j%16==0 else 0)
    for j in range(22):
        u0=rand(-.87,.88)
        for m in range(7):
            u,v=u0+rand(-.087,.087),rand(-.56,.72)
            p=cape(u,v)
            if p.z< -1.32: continue
            if m<4:
                pine(p-up*.14,rand(1.19,2.68)*(1-.63*abs(u)),1.43)
            else:
                tuft(p-up*.084,rand(.21,.57),.4,43)
    tussock.flush('Headland sward')
rng.seed(917)

# A small cutter crossing the channel gives the towers a familiar scale.
# The two sails belly to the same side, with a strip of red canvas at the foot.
surface('Sail linen','e7d8ae',.76)
surface('Reef canvas','a44b33',.78)
sloop=Frame('Inlet • cutter',-9.46,7.4,-1.65,17.)
stations=[(-.778,.131,.161),(-.417,.223,.116),(.043,.239,.11),(.483,.17,.141),(.894,.013,.233)]
for side in (-1,1):
    for (x,w,h),(u,b,k) in zip(stations,stations[1:]):
        a,c=(x,w*side,h),(u,b*side,k)
        sloop.face([(x,.55*w*side,-.076),(u,.55*b*side,-.076),c,a][::-side],'Teal')
        sloop.face([a,c,(u,0,k),(x,0,h)][::-side],'Driftwood')
        sloop.tube(a,c,.023,'Enamel',n=5)
for sign,(x,w,h) in ((-1,stations[0]),(1,stations[-1])):
    sloop.face([(x,-.55*w,-.076),(x,.55*w,-.076),(x,w,h),(x,-w,h)][::sign],'Teal')
for (x,w,_),(u,b,_) in zip(stations,stations[1:]):
    sloop.face([(x,-.55*w,-.076),(x,.55*w,-.076),(u,.55*b,-.076),(u,-.55*b,-.076)],'Teal')
sloop.box(-.076,0,.18,.412,.313,.169,'Enamel')
sloop.box(-.076,0,.252,.45,.338,.074,'Teal')
sloop.tube((.192,0,.143),(.146,0,1.971),.027,'Driftwood',.014,n=6)
for foot,peak,side in ((-.787,1.867,-1),(.831,1.596,1)):
    def cloth(u,t):
        x=.165+side*.027+u*(foot-.165)
        return (x*(1-t)+.149*t,-(.034+.131*u+.115*sin(pi*u))*(1-t),
                (.353+.066*u)*(1-t)+peak*t)
    for i in range(5):
        a,b=i/5,(i+1)/5
        sloop.face([cloth(a,0),cloth(b,0),cloth(b,.071),cloth(a,.071)][::side],'Reef canvas')
        sloop.face([cloth(a,.071),cloth(b,.071),cloth(0.,1.)][::side],'Sail linen')
sloop.face([(.143,0,1.951),(-.138,.036,1.883),(.143,0,1.847)],'Rescue orange')
sloop.lump(.032,0,1.864,.032,.032,.048,'Light')
sloop.light('Masthead',(.03,-.074,1.864),1.35,.132)
sloop.light('Cabin',(-.147,-.234,.297),2.2,.214,'ffce88')
finish()

def track(d):
    return 4.5*cos(.144*d+.23+.00017*d*d)+.47*sin(.233*d-.22)+.104*d-.25
def sea_edge(d):
    inlet=-3.4+4.75*sin(.176*d-.3)-.245*max(0,-d-4)
    # Tuck a small cove behind the apron, leaving a clear channel between
    # the cape and the neighbouring turbine island.
    inlet+=5.83*exp(-((d-.44)/5.25)**2)+.26*cos(1.8*d)+.18*sin(3.4*d)
    return min(track(d)-2.47,inlet)-.39*max(0,-d-45)
def hill(x,d):
    dx=abs(x-track(d))
    crown=.27*sin(x*.73+d*.21)+.29*sin(.47*d-.3*x)+.07*cos(2.4*x+1.19*d)
    falloff=.52*max(0,sea_edge(d)-x)**1.49
    return (.41-.58*max(0,min(1,(-d-3.7)/8))+.11*sin(.29*d)+.072*sin(.12*d)
            +min(1,max(0,dx-1.09))*crown
            -min(4.3,falloff)-.46*max(0,d-3))
def land(x,d): return xyz(x,d,hill(x,d))
grid_mesh('Sloping meadow',360,530,lambda i,j:land((i/180-1)*32,j*.2-85),'Moor')

# A gravel double track, with an eroded crown and small incursions of grass.
def road(u,d):
    edge=.834+.047*sin(d*3.28+u*4.6)+.032*sin(d*6.11+u)
    x=track(d)+u*edge
    height=.019+.019*(1-u*u)+.005*sin(2.5*d+5*u)
    return land(x,d)+up*height
grid_mesh('Fine shingle',18,616,lambda i,j:road(i/9-1,-82+j*.133),'Shingle')
for side in (-1,1):
    def rut(i,j):
        d=j*.133-82
        return road(side*.49+(i/4-1)*(.21+.034*sin(d*1.1))+.046*cos(.93*d),d)+up*.008
    grid_mesh('Worn stone',8,616,rut,'Wheel track')
    grid_mesh('Marram fringe',5,616,lambda i,j:
              road(side*(1.04+.08*sin(.51*j))+(i/2.5-1)*.108,-82+j*.133)-up*.005,'Verge')
for i in range(744):
    d=rand(-80,-.1)
    u=choose([1,-1])*rand(.944,1.2)
    if i%6:
        tuft(road(u,d)-up*.064,rand(.089,.26),rand(.08,.23),18)
    else:
        r=rand(.04,.115)
        rock(road(u,d)-up*.046,(r*1.48,r,r*.66))
for i in range(223):
    d=rand(-80,-2)
    if sin(1.11*d)+sin(d*.67)>.31:
        tuft(road(rand(-.19,.19),d)-up*.024,rand(.038,.087),.084,12)
# A gravel working pad meets the path at the foot of the turbine.
grid_mesh('Tower apron',32,80,lambda i,j:land(pad_x+1.5*i/32*cos(j*pi/40),
          pad_d-.29+1.58*i/32*sin(j*pi/40))+up*.047,'Shingle')
def on_apron(x,d):
    return (x-pad_x)**2+(d-pad_d+.29)**2<2.54

for i in range(210):
    d=rand(-56,3.5)
    x=sea_edge(d)+rand(-2.36,.39)
    if abs(x-track(d))<1.5 or x < -20: continue
    r=rand(.21,.91)*(.88+.3*sin(d*1.73))
    if d>-1: r*=.61
    rock(land(x,d)-up*.25,(r,1.13*r,.69*r))
# Tall seed heads break the silhouette of the turning apron against the
# sound. Keep this fringe in the transparent foliage pass. Painting it
# down onto the ground clips everything rising above the skyline.
tussock.flush('Ornamental grasses')
for i in range(370):
    x,d=rand(pad_x-1.5,10.8),rand(-.67,6.43)
    if on_apron(x,d): continue
    tuft(land(x,d)-up*.071,rand(.27,.68),rand(.22,.43),36,choose([0,0,1,2]))
state=rng.getstate()
for i in range(143):
    x,d=rand(10.8,19.3),rand(1.01,4.65)
    tuft(land(x,d)-up*.065,rand(.21,.57),rand(.19,.31),27,choose([0,1,0,0,2]))
rng.setstate(state)
tussock.flush('Wind • Coastal foliage')

# Two receding islands on the other side of the sound.
for hub,l in zip(hubs[1:],(3.11,3.29)):
    x,d,h=foundation(hub)
    def island(u,v):
        return xyz(x+u*l,d+v*2.42,h-.066-.82*(u*u+v*v)
                   +.048*sin(7.3*u+4*v)+.061*cos(11.4*u-2.18*v))
    grid_mesh('Sea thrift',60,48,lambda i,j:island(i/18-1.6667,j/14-1.7143),'Cape turf')
    # Narrow granite seams emerge on the windward side of the smaller skerries.
    radius=((h+1.65)/.82)**.5
    for i in range(48):
        a=rand(0,2*pi)
        t=radius*rand(.56,.975)
        r=rand(.25,.912)*radius*.78
        for j in range(3):
            angle=a+(.069*j+.027*sin(a*11))
            reach=t+.146*sin(j*.91+i)
            size=r*(1-.267*j)
            p=island(cos(angle)*reach,sin(angle)*reach)
            if p.z< -1.83: continue
            ledge=rock(p-up*.38*size,(size*1.57,size*.98,size*.72))
            if p.z< -1.37 or i%3==0:
                ledge.data.materials[0]=material('Tidal granite')
    for i in range(2120):
        u,v=rand(-1.04,1.04),rand(-1.12,1.01)
        if abs(u)<.177 and abs(v)<.22: continue
        p=island(u,v)
        if p.z>-1.52:
            patch=.81+.29*sin(9*u+4.6*v)+.14*cos(19*v-11*u)
            tuft(p-up*.037,patch*rand(.157,.38),.24,17,1 if i%14==1 else 0)
for i in range(2560):
    x,d=choose([-1,1])*rand(14.5,26.8),rand(-52,7.8)
    if x > sea_edge(d):
        h=rand(.24,.71)
        tuft(land(x,d)-up*.062,h,h*.92,41,choose([0,0,0,1,2]))
        if i%21==0:
            r=rand(.36,.91)
            rock(land(x,d)-up*.09,(r,.86*r,r*.54))
# Heather and sea thrift grow in drifts across a shorter grazed sward.
rng.seed(2903)
for i in range(7150):
    x,d=rand(-15.2,15.2),rand(-76,4.09)
    if abs(x-track(d))<1.04 or x<sea_edge(d)-.45: continue
    if on_apron(x,d): continue
    shade=.38*sin(1.18*x+.82*d)+.31*cos(.46*x-1.34*d)+.31*cos(.8*d-.56*x)
    h=rand(.24,.72)*(.89+.32*shade)*(1 if d<0 else .73)
    bloom=(2 if shade>.46 else 1) if shade>.16 and i%5 else 0
    tuft(land(x,d)-up*.062,h,.9*h,42,bloom)
    if i%32==0:
        r=rand(.18,.75)
        rock(land(x,d)-up*.067,(r,1.16*r,.52*r))
    if len(tussock.vs)>260000: tussock.flush('Ornamental grasses')
for _ in range(81500):
    x,d=rand(-23,23),rand(-74,7.08)
    if abs(x-track(d))<.945 or x<sea_edge(d)-.24: continue
    if on_apron(x,d): continue
    a=rand(0,2*pi)
    p=land(x,d)-up*.026
    tussock.leaf(p,p+xyz(.075*cos(a)+.046,.092*sin(a),rand(.076,.231)),
                  .016,a+1.57,choose([0,1,1,2,3]),.035)
# A weathered post-and-wire fence protects the drop on the seaward side.
# Fine wires and fittings are lit by Cycles, leaving a small mobile mesh.
group('10  •  Trail fence')
prev=None
for i in range(55):
    d=-1.25-i*1.45
    x=track(d)-1.251
    p=land(x,d)
    if on_apron(x,d): continue
    angle=atan2(track(d-.1)-track(d+.1),.2)-yaw
    box(p+up*.287,(.102,.119,.88),'Driftwood',.015,angle)
    box(p+up*.734,(.109,.127,.026),'Slate',.005,angle)
    if i%5==3 or i==0:
        box(p+up*.802,(.085,.104,.117),'Amber',.01,angle)
        box(p+up*.868,(.133,.147,.025),'Slate',.007,angle)
        lamp('Trail',p+up*.82,9,.12)
        lamp('Wayfinding',p+up*.64+xyz(.093,0,0),24,.27,'ffb976',p+xyz(1.2,0,.01))
    if prev is not None:
        for h in (.341,.641):
            mid=p.lerp(prev,.5)+up*(h-.042)
            rod(p+up*h,mid,.015,'Driftwood',n=7)
            rod(prev+up*h,mid,.015,'Driftwood',n=7)
    prev=p


def gravel_ride(d,offset,k,jersey,paint,helmet,stroke):
    """A touring bike on the two contact points of one wheel track."""
    def point(t):
        return road(offset,t)+up*.008
    x=track(d)+offset*.84
    a=atan2(.24,track(d+.12)-track(d-.12))
    # Tilt the whole frame uphill, including the pedal axes. The wheelbase
    # is measured along the trail, so turns do not separate the wheels.
    rear,front=point(d-.54*k*sin(a)),point(d+.54*k*sin(a))
    f=Frame('West cape • cycle tour',x,d,0,degrees(a))
    f.origin=(rear+front)*.5
    f.x=(front-rear).normalized()
    f.z=f.x.cross(f.d).normalized()
    f.d=f.z.cross(f.x)
    f.x*=k
    f.d*=k
    f.z*=k
    carbon,tyre,skin='1c2436','171721','bd8567'
    for s in (-1,1):
        x=.54*s
        rim=[(x+.327*cos(i*pi/13),0,.36+.327*sin(i*pi/13)) for i in range(26)]
        f.line(rim+rim[:1],.037,tyre,5)
        for i in range(0,26,3):
            f.tube((x,0,.36),rim[i],.008,'Aluminium',n=4)
        f.tube((x,-.074,.36),(x,.074,.36),.044,carbon,n=6)
        y=s*.053
        f.line([(-.225,y,.742),(-.54,y,.36),(-.09,y,.309)],.022,paint)
        f.tube((.54,y,.36),(.375,y,.77),.024,paint)
    f.line([(-.229,0,.921),(-.09,0,.309),(.369,0,.746),(.313,0,.872),(-.207,0,.834)],.037,paint)
    f.line([(.37,0,.746),(.298,0,.961),(.454,0,1.012)],.029,carbon)
    f.tube((.45,-.257,1.018),(.45,.257,1.018),.032,carbon)
    f.tube((-.28,0,.92),(-.123,0,.92),.065,tyre,.045)
    f.lump(-.369,0,.862,.132,.079,.087,carbon)
    f.box(-.51,0,.871,.042,.107,.052,'Signal')
    f.lump(.498,0,.973,.059,.071,.066,'Light')
    f.light('Touring light',(.578,0,.975),21,.186,'fff3cc',(2.16,0,.042))
    f.light('Tail light',(-.582,0,.877),1.4,.164,'ff2215')
    # Helmet, shoulder panels and three rear pockets in the rider's shirt.
    f.lump(-.205,0,1.058,.171,.181,.147,carbon,n=9,bands=4)
    f.tube((-.164,0,1.111),(.211,0,1.384),.197,jersey,.162,9)
    f.lump(.192,0,1.368,.168,.23,.149,jersey,n=9,bands=4)
    for j in (-1,0,1):
        f.lump(-.182,j*.106,1.246,.08,.06,.092,paint)
    f.tube((.207,0,1.414),(.344,0,1.52),.089,skin)
    f.lump(.357,0,1.551,.139,.126,.153,skin,n=10,bands=4)
    f.lump(.315,0,1.58,.151,.138,.116,tyre)
    f.lump(.352,0,1.654,.214,.157,.124,helmet,n=10,bands=5)
    for j in (-1,1):
        f.lump(.338,j*.066,1.747,.118,.019,.019,carbon)
        f.lump(.464,j*.074,1.561,.058,.067,.035,carbon)
    for s in (-1,1):
        pedal=(-.09+.144*stroke*s,.125*s,.31+.104*stroke*s)
        ankle=(pedal[0]-.078,pedal[1],pedal[2]+.094)
        knee=(.032+stroke*s*.107,s*.148,.717+stroke*s*.107)
        f.tube((-.09,.032*s,.31),pedal,.023,carbon)
        f.tube((-.217,s*.083,1.049),knee,.117,carbon,.078)
        f.tube(knee,ankle,.078,skin,.045)
        f.lump(*knee,.086,.072,.073,carbon)
        f.lump(pedal[0]-.027,pedal[1],pedal[2]+.044,.142,.068,.067,'Enamel')
        arm=(.284,s*.252,1.158)
        hand=(.453,s*.226,1.023)
        f.tube((.188,s*.159,1.374),arm,.097,jersey,.069)
        f.tube(arm,hand,.071,skin,.047)
        f.lump(*hand,.068,.061,.06,carbon)


group('10  •  Coastal ride')
gravel_ride(-10.23,.34,.83,'ff4824','f9b42c','fff7da',1)
gravel_ride(-14.08,-.29,.88,'ffc82a','17818a','f55233',-1)

# An old blue waymarker on the inland verge, with two routes meeting
# beside the turn in the shingle. The painted chevron faces the riders.
d=-20.63
x=track(d)+1.16
marker=Frame('West cape • waymarker',x,d,hill(x,d),-17)
marker.box(0,0,.726,.122,.133,1.918,'Driftwood')
marker.box(0,0,1.695,.151,.163,.058,'Enamel')
for s,z,tint in ((-1,1.466,'256188'),(1,1.154,'be4331')):
    u=.33*s
    marker.box(u,-.101,z,1.08,.074,.253,tint)
    marker.face([(u+.53*s,-.135,z-.126),(u+.71*s,-.135,z),(u+.53*s,-.135,z+.126)],tint)
    marker.line([(u+.251*s,-.151,z-.078),(u+.36*s,-.151,z),(u+.251*s,-.151,z+.078)],.023,'Enamel')
    marker.box(u,-.148,z,.53,.015,.038,'Enamel')
finish()

# Wind-pruned heads of thrift in patches on the grass, never in the
# wheel tracks. Their short stems and flowers go in the ground painting.
flowers=Random(116)
for x0,d0,r in ((3.27,-12.4,1.42),(-.88,-7.01,.74),(-1.18,-17.36,1.6),
                (4.91,-20.61,1.98),(-1.53,-21.61,1.11),(-5.27,-10.25,.84),
                (7.42,-4.22,1.88),(-3.31,-27.19,1.56),(-2.37,-35.62,1.62)):
    for _ in range(round(24*r)):
        x=x0+r*flowers.gauss(0,.65)
        d=d0+r*flowers.gauss(0,.88)
        if abs(x-track(d))<1.07 or x<sea_edge(d)+.29 or on_apron(x,d):
            continue
        f=Frame('Marram fringe • thrift',x,d,hill(x,d))
        colour=flowers.choice(('eb5491','ffd067','ff98c4','ed7287','ffdacf'))
        for i in range(flowers.randrange(3,8)):
            a=i*2.399
            radius=.06*sqrt(i)
            top=(radius*cos(a),radius*sin(a),flowers.uniform(.16,.37))
            f.tube((0,0,-.051),top,.009,'627136',n=3)
            f.lump(*top,.051,.051,.045,colour,n=5,bands=3)
finish()

group('09  •  Turbine towers')
k=machine_scale
for index,(x,d,z,r) in enumerate(hubs):
    hub=xyz(x,d,z)
    center=hub+axis*.72*k
    base=xyz(*foundation(hubs[index]))
    rod(base-up*1.16,base+up*.09*k,.66*k,'Concrete',n=48)
    rod(base,center,.324*k,'Enamel',.169*k,64)
    for height,size in [(.09,.335),(.2,.332),(.3,.328)]:
        q=base+up*height*k
        rod(q,q+up*.062*k,size*k,'Teal',n=48)
    for f in (.31,.65,.94):
        q=base.lerp(center,f)
        rod(q,q+up*.019*k,(.331-.156*f)*k,'Aluminium',n=48)
    angle=atan2(lateral.y,lateral.x)
    box(center+axis*.095*k,(.567*k,1.23*k,.485*k),'Enamel',.105*k,angle)
    box(center+(axis*.143+up*.209)*k,(.514*k,1.04*k,.071*k),'Teal',.022*k,angle)
    for i in range(8):
        box(center+(axis*(.21+i*.045)+lateral*.284)*k,(.011*k,.022*k,.18*k),'Slate',.004*k,angle)
    rod(hub,hub+axis*.35*k,.18*k,'Blue steel',n=36)
    ball(hub,(.225*k,.225*k,.225*k),'Enamel')
    rotor_blades(index,hub,r,axis,lateral)
    for t in (.24,.41):
        p=center+axis*t*k+up*.224*k
        rod(p,p+up*.15*k,.019*k,'Slate',n=8)
    ball(center+axis*.41*k+up*.391*k,(.043*k,.043*k,.064*k),'Signal')
    lamp('Mast marker',center+axis*.41*k+up*.46*k,1.6*k,.12,'ff6735')
    lamp('Moonlit shaft',base+xyz(-.95,-.45,.6)*k,62*k,.8,'96cbff',base+up*3.61*k)
    for j in range(18):
        u=j*pi/9
        p=base+xyz(.494*cos(u),.494*sin(u),.081)
        rod(p,p+up*.044,.024,'Aluminium',n=6)
    box(base+xyz(0,-.31,.51),(.38,.067,.82),'Teal',.021,-yaw)
    box(base+xyz(0,-.36,.53),(.29,.039,.68),'Blue steel',.013,-yaw)
    box(base+xyz(0,-.38,.981),(.28,.12,.063),'Amber',.016,-yaw)
    lamp('Door',base+xyz(0,-.48,.93),4,.13)
    if index==0:
        lamp('Tower wash',base+xyz(-.72,-.79,.34),160,.29,'ffbc75',base+up*3.9)
        for i in range(4):
            box(base+xyz(0,-.59-i*.203,.094-i*.052),(.73,.224,.114),'Concrete',.017,-yaw)
        for side in [-1,1]:
            for u in (0,1):
                p=base+xyz(side*.348,-.53-u*.708,.141-u*.175)
                rod(p,p+up*.446,.012,'Aluminium',n=8)
            for h in (.21,.44):
                rod(p+up*h,p+xyz(0,.708,.175+h),.013,'Aluminium',n=8)


# --- The other side of the sound ---------------------------------------------------------------
#
# Islands with a fishing village and a road bridge are modelled as far as the open water goes. The
# fjord behind the bridge and the fells around it belong to the painted sky. Places are given as `u`
# and `v`, metres right of and above the middle of the portrait frame, so that everything finds its
# gap between the rotors. The landscape layout sees the same ground through its own camera.

SEA = -1.65
tilt = radians(elevation)
shore_eye = -3.4, -154*cos(tilt), 4.24+154*sin(tilt)
lens = bd.Lens()
bd.air(dawn='b8a3c0', day='96b6da', evening='a292b4', dusk='6c6292', night='213158')


def spot(u, v):
    """The place on the water at (u, v), as x and d."""
    x, d, z = shore_eye
    d += (z-SEA)*(focus*cos(tilt)+v*sin(tilt))/(focus*sin(tilt)-v*cos(tilt))
    return x+u*((d-shore_eye[1])*cos(tilt)+(z-SEA)*sin(tilt))/focus, d


def real(d):
    """Model metres for one real metre. The far shore is drawn smaller than it stands."""
    return .19-.0031*(d-33)


def fit(points):
    """A silhouette in the portrait frame, moved to where the landscape camera sees the same shore."""
    if 'wide' not in args:
        return points
    return [(u*(1.075 if abs(u) < 4 else 1+.3/abs(u)), v+.27*max(0., (6.6-v)/2.8)) for u, v in points]


class Island:
    """Rolling ground inside an outline of (u, v) points, with wet rock along the tide line."""

    def __init__(self, outline, knolls, seed, shelf=.5):
        a = np.array([spot(*q) for q in outline])
        for _ in range(3):
            b = np.roll(a, -1, 0)
            a = np.stack((.75*a+.25*b, .25*a+.75*b), 1).reshape(-1, 2)
        self.a, self.e = a, np.roll(a, -1, 0)-a
        self.knolls = [(*spot(u, v), r, q, h) for u, v, r, q, h in knolls]
        self.seed, self.shelf = seed, shelf

    def inland(self, x, d):
        """Metres from the shore, negative out on the water."""
        x, d = np.asarray(x, float)[..., None]-self.a[:, 0], np.asarray(d, float)[..., None]-self.a[:, 1]
        i, j = self.e.T
        t = np.clip((x*i+d*j)/(i*i+j*j), 0, 1)
        gap = np.hypot(x-t*i, d-t*j).min(-1)
        above = d > 0
        odd = ((above != (d > j)) & (x < i*d/np.where(j == 0, 1e-9, j))).sum(-1) % 2
        return np.where(odd == 1, gap, -gap)

    def height(self, x, d):
        x, d = np.asarray(x, float), np.asarray(d, float)
        n = lambda k, i: bd._noise(x*k, d*k, self.seed+i)
        s = self.inland(x, d)+.42*n(.7, 0)+.2*n(1.9, 3)
        z = np.where(s < 0, .7*s, self.shelf*(1-np.exp(-.8*np.maximum(s, 0)/self.shelf)))
        dry = 1-np.exp(-np.maximum(0, s)/1.1)
        for a, b, r, q, h in self.knolls:
            z = z+dry*h*np.exp(-((x-a)/r)**2-((d-b)/q)**2)
        return SEA+z+dry*(.2*n(.45, 5)+.1*n(1.3, 7)+.045*n(3.7, 9))

    def at(self, x, d):
        return float(self.height(x, d))

    def draw(self, name, mats, left, right, near, far, step=.34):
        """Leave out whatever lies under water, and the sea bed behind the end of the open water."""
        X, D = np.meshgrid(np.arange(left, right+step, step), np.arange(near, far+step, step), indexing='ij')
        Z = self.height(X, D)
        nx, ny = X.shape
        i, j = np.meshgrid(np.arange(nx-1), np.arange(ny-1), indexing='ij')
        k = (i*ny+j).ravel()
        faces = np.stack((k, k+ny, k+ny+1, k+1), 1)
        x, d, z = X.ravel(), D.ravel(), Z.ravel()
        faces = faces[z[faces].max(1) > np.where(d[faces].max(1) > 53.6, SEA+.02, SEA-.3)]
        used, faces = np.unique(faces, return_inverse=True)
        faces = faces.reshape(-1, 4)
        ob = mesh(name, [xyz(*q) for q in zip(x[used], d[used], z[used])], faces.tolist(), mats, True)
        return ob


def veiled(name, source, share, sky=.05):
    """A copy of one of the scene's materials behind (d0, share, d1, share) of air."""
    copy = material(source).copy()
    copy.name = name
    return bd._fade(copy, share, sky)


# --- Buildings and boats. p(a, q, h) turns real metres to the right, inwards and up into the scene.

def local(x, d, z, m, turn=0.):
    c, s = cos(turn), sin(turn)
    return lambda a, q, h: (x+m*(a*c-q*s), d+m*(a*s+q*c), z+m*h)


def solid(b, p, loops, mat, caps=True):
    """Loft rectangles, each (height, width, depth) or (height, width, depth, right, inwards)."""
    rows = []
    for h, w, l, *off in loops:
        a, q = (*off, 0., 0.)[:2]
        rows.append([p(a+i*w/2, q+j*l/2, h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    rings(b, rows, mat, caps)


def turned(b, p, a, q, profile, mat, sides=8, caps=True):
    """Round about the upright axis (a, q). The profile lists (height, radius)."""
    rings(b, [[p(a+r*cos((k+.5)*2*pi/sides), q+r*sin((k+.5)*2*pi/sides), h) for k in range(sides)] for h, r in profile], mat, caps)


def panel(b, f, u, low, wide, tall, mat, out=.06):
    """An opening on a wall. f(u, h, out) gives the points of that wall."""
    b.face([f(u-wide/2, low, out), f(u+wide/2, low, out), f(u+wide/2, low+tall, out), f(u-wide/2, low+tall, out)], mat)


def sash(b, f, u, low, wide, tall, mat, trim='f3eee2'):
    panel(b, f, u, low-.22, wide+.5, tall+.45, trim)
    panel(b, f, u, low, wide, tall, mat, .12)


for i, (tone, glow) in enumerate((('ffc672', 2.4), ('f5a552', 1.6), ('', 0.), ('', 0.))):
    pane = surface('Island window %d' % i, ('39434a', '39434a', '46525a', '2c343a')[i], .24, .1, glow=glow)
    if glow:
        pane.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = color(tone)


def timber(b, at, turn, w, l, floors, wall, roof, rng, *, gable=False, lit=.7, trim='f3eee2', base=-1.2, bays=3, door=None):
    """A weatherboarded house with white trim. `gable` turns the end of the ridge to the front."""
    p = local(*at, turn)
    eave, rise = 2.7*floors+.5, .36*(w if gable else l)+.4
    solid(b, p, [(base, w+.2, l+.2), (.3, w+.2, l+.2)], '8b8780')
    solid(b, p, [(.3, w, l), (eave, w, l)], wall, False)
    # Ends and slopes in the turned frame: e runs along the ridge, s across it.
    along, across = (l, w) if gable else (w, l)
    r = (lambda e, s, h: p(s, e, h)) if gable else (lambda e, s, h: p(e, -s, h))
    for i in (-1, 1):
        end = [r(i*along/2, -across/2, eave), r(i*along/2, across/2, eave), r(i*along/2, 0, eave+rise)]
        b.face(end if i < 0 else end[::-1], wall)
        slope = [r(e*(along/2+.5), i*(s*across/2+(.5 if s else 0)), eave+rise*(1-s)-(.36*s if s else 0)+.12) for e, s in ((-1, 1), (1, 1), (1, 0), (-1, 0))]
        b.face(slope if i > 0 else slope[::-1], roof)
        # Barge boards draw the edge of the roof, also from below.
        for e in (-1, 1):
            x = e*(along/2+.52)
            board = [r(x, i*(across/2+.5), eave-.25), r(x, 0, eave+rise+.14), r(x, 0, eave+rise-.42), r(x, i*(across/2+.5), eave-.75)]
            b.face(board, trim)
            b.face(board[::-1], trim)
    front, side = (lambda u, h, out: p(u, -l/2-out, h)), (lambda u, h, out: p(w/2+out, u, h))
    left_ = lambda u, h, out: p(-w/2-out, -u, h)
    pick = lambda: 'Island window %d' % (rng.choice((0, 0, 1)) if rng.random() < lit else rng.choice((2, 3)))
    for f, span, n in ((front, w, bays), (side, l, 2), (left_, l, 2)):
        for k in range(floors):
            for i in range(n):
                u = ((i+.5)/n-.5)*span*.92
                if f is front and k == 0 and door and i == n//2:
                    panel(b, f, u, .3, 1.7, 2.6, trim)
                    panel(b, f, u, .3, 1.15, 2.2, door, .12)
                    continue
                sash(b, f, u, 1.25+2.7*k, 1.2, 1.35, pick(), trim)
    if gable and rise > 2.2:
        sash(b, front, 0, eave+.35, 1.05, 1.15, pick(), trim)
    turned(b, r, .18*along, 0, [(eave+rise-.8, .55), (eave+rise+1.1, .5)], '8d5a48', 4)
    return p


def white_church(at, turn, share):
    """A timber long church: nave, lower choir and a west tower with a slated broach spire."""
    b, p = city_parts(), local(*at, turn)
    white, slate_, dark = 'f4f0e6', '4b525c', '2f3438'
    solid(b, p, [(-1.6, 9.6, 18.4), (.5, 9.6, 18.4)], '8e8a83')
    for w, l, q, eave, top in ((9., 17.6, 0., 5.2, 10.2), (6.4, 6.4, 11.6, 4.4, 8.2)):
        solid(b, p, [(-1., w, l, 0, q), (eave, w, l, 0, q)], white, False)
        for i in (-1, 1):
            end = [p(-w/2, q+i*l/2, eave), p(w/2, q+i*l/2, eave), p(0, q+i*l/2, top)]
            b.face(end if i < 0 else end[::-1], white)
            slope = [p(i*(w/2+.5), q+e*(l/2+.4), eave-.5) for e in (-1, 1)]+[p(0, q+e*(l/2+.4), top+.1) for e in (1, -1)]
            b.face(slope if i > 0 else slope[::-1], slate_)
    solid(b, p, [(-1.6, 5.4, 5.4, 0, -10.4), (.5, 5.4, 5.4, 0, -10.4)], '8e8a83')
    solid(b, p, [(.4, 4.9, 4.9, 0, -10.4), (12.6, 4.7, 4.7, 0, -10.4)], white, False)
    for h in (8.3, 12.5):
        solid(b, p, [(h, 5.3, 5.3, 0, -10.4), (h+.35, 5.3, 5.3, 0, -10.4)], white)
    solid(b, p, [(12.85, 5.9, 5.9, 0, -10.4), (14.4, 3.9, 3.9, 0, -10.4), (18.5, 2.3, 2.3, 0, -10.4), (26.5, .12, .12, 0, -10.4)], slate_)
    b.tube(p(0, -10.4, 26.2), p(0, -10.4, 28.4), .09*at[3], 'c9a14a', n=4)
    b.tube(p(-.6, -10.4, 27.6), p(.6, -10.4, 27.6), .08*at[3], 'c9a14a', n=4)
    fronts = (lambda u, h, out: p(u, -12.8-out, h)), (lambda u, h, out: p(2.4+out, -10.4+u, h)), (lambda u, h, out: p(-2.4-out, -10.4-u, h))
    for f in fronts:
        sash(b, f, 0, 9.3, 1.5, 2.4, dark, 'd9d4c8')
        sash(b, f, 0, 4.9, 1.1, 2., 'Island window 0', 'd9d4c8')
    panel(b, fronts[0], 0, .5, 2., 3.2, '6d3a2c')
    for s in (-1, 1):
        wall = lambda u, h, out: p(s*(4.5+out), s*u, h)
        for u in (-6.2, -2.1, 2.1, 6.2):
            sash(b, wall, u, 1.5, 1.35, 2.9, 'Island window 0', 'd9d4c8')
    bd.veil(b, share, .34).draw('White church', 0, 0, 0)


def boathouse(b, at, turn, rng, wall='9a3324', roof='4f5358', w=6., l=9.5):
    """A red naust with its white doors to the water and a slip of logs."""
    p = local(*at, turn)
    for q in (-l/2+.8, 0, l/2-.8):
        for a in (-w/2+.4, w/2-.4):
            solid(b, p, [(-2.4, .5, .5, a, q), (.3, .5, .5, a, q)], '6a5a49')
    solid(b, p, [(.2, w, l), (3.3, w, l)], wall)
    for i in (-1, 1):
        end = [p(-w/2, i*l/2, 3.3), p(w/2, i*l/2, 3.3), p(0, i*l/2, 6.)]
        b.face(end if i < 0 else end[::-1], wall)
        slope = [p(i*(w/2+.45), e*(l/2+.45), 2.95) for e in (-1, 1)]+[p(0, e*(l/2+.45), 6.12) for e in (1, -1)]
        b.face(slope if i > 0 else slope[::-1], roof)
        board = [p(i*(w/2+.45), -l/2-.48, 2.75), p(0, -l/2-.48, 6.15), p(0, -l/2-.48, 5.6), p(i*(w/2+.45), -l/2-.48, 2.2)]
        b.face(board if i > 0 else board[::-1], 'f3eee2')
    front = lambda u, h, out: p(u, -l/2-out, h)
    panel(b, front, 0, .3, 3.4, 2.9, 'f3eee2')
    for u in (-.78, .78):
        panel(b, front, u, .45, 1.35, 2.6, wall, .12)
    sash(b, front, 0, 3.9, .9, .9, 'Island window 0')
    for u in (-2.4, 2.4):
        sash(b, lambda v, h, out: p(w/2+out, v, h), u, 1.4, 1., 1.1, 'Island window %d' % rng.choice((0, 2)))
    for s in (-.8, .8):
        b.tube(p(s, -l/2, .1), p(s, -l/2-5., -2.), .16*at[3], '7c6b57', n=4)


def jetty(b, start, end, m, wide=2.2, top=1.4):
    """A plank jetty on posts between two places on the shore, with mooring piles."""
    (x, d), (i, j) = start, end
    p, n = local(x, d, SEA, m, atan2(j-d, i-x)-pi/2), hypot(i-x, j-d)/m
    solid(b, p, [(top-.25, wide, n, 0, n/2), (top, wide, n, 0, n/2)], 'a58f73')
    for k in range(max(2, round(n/3.))+1):
        for s in (-1, 1):
            q = n*k/max(2, round(n/3.))
            solid(b, p, [(-1.5, .34, .34, s*wide/2, q), (top+(.9 if k % 2 == 0 else -.1), .34, .34, s*wide/2, q)], '6a5a49')
    return p


def fishing_boat(name, at, turn, mat, share):
    """A sjark: high bow, white wheelhouse aft and a mast with its boom."""
    b, m = city_parts(), at[3]
    p = local(*at, turn)
    white, plan = 'f1ece0', ((-.5, -.36), (-.15, -.5), (.2, -.47), (.39, -.27), (.5, 0), (.39, .27), (.2, .47), (-.15, .5), (-.5, .36))
    rows = [[p(a*10.5*s, q*3.5*w, h+(1.9*max(0., a)**1.6*2.2 if h > .3 else 0.)) for a, q in plan] for h, s, w in ((-.5, .84, .6), (.3, .93, .9), (1.45, 1., 1.))]
    rings(b, rows[:2], '8d2f28', False)
    rings(b, rows[1:], mat, False)
    b.face([p(a*10.2, q*3.2, 1.2+1.4*max(0., a)**1.6*2.2) for a, q in plan], 'b9a98c')
    solid(b, p, [(1.2, 3., 2.3, -2.5), (3.9, 2.8, 2.1, -2.5)], white)
    solid(b, p, [(3.9, 3.3, 2.5, -2.5), (4.1, 3.3, 2.5, -2.5)], mat)
    for u in (-3.3, -1.8):
        panel(b, lambda a, h, out: p(a, -1.12-out, h), u, 2.7, .95, .8, 'Island window 0')
    b.tube(p(.4, 0, 1.2), p(.4, 0, 7.4), .09*m, white, .05*m, 4)
    b.tube(p(.4, 0, 2.4), p(3.6, 0, 5.2), .07*m, white, .04*m, 4)
    b.tube(p(-2.5, 0, 4.1), p(-2.5, 0, 6.2), .06*m, white, n=3)
    bd.veil(b, share).draw(name, 0, 0, 0)


def car_ferry(at, turn, share):
    """A double-ended ferry: open car deck between white sides, the saloon and one wheelhouse above."""
    b, p, m = city_parts(), local(*at, turn), at[3]
    white, navy, teal = 'f3efe5', '25384a', '2d6f7c'
    plan = ((-.5, -.26), (-.4, -.5), (.4, -.5), (.5, -.26), (.5, .26), (.4, .5), (-.4, .5), (-.5, .26))
    deck = lambda h, s: [p(a*34*s, q*9.6*(.6+.4*s), h) for a, q in plan]
    rings(b, [deck(-.6, .9), deck(.7, .95)], '8d2f28', False)
    rings(b, [deck(.7, .95), deck(2.6, 1.)], navy, False)
    b.face(deck(2.2, .99), '70706e')
    for s in (-1, 1):
        solid(b, p, [(2.6, 24, .5, 0, s*4.4), (6., 24, .5, 0, s*4.4)], white)
        solid(b, p, [(2.2, .5, 6.2, s*16.6), (5.4, .5, 5.6, s*18.4)], white)
    solid(b, p, [(6., 25, 9.4), (6.4, 25, 9.4)], white)
    solid(b, p, [(6.4, 17, 7.6), (9., 16.4, 7.2)], white)
    solid(b, p, [(6.5, 25.1, 9.5), (6.9, 25.1, 9.5)], teal)
    solid(b, p, [(9., 6.4, 7.8), (11.6, 5.4, 6.8)], white)
    solid(b, p, [(11.6, 6.2, 7.6), (11.9, 6.2, 7.6)], teal)
    solid(b, p, [(9., 2.2, 1.8, -5.6, 1.4), (12.4, 1.8, 1.5, -5.9, 1.4)], teal)
    for s in (-1, 1):
        def wall(deep):
            return lambda a, h, out: p(-s*a, s*(deep+out), h)
        for k in range(8):
            panel(b, wall(3.78), -6.9+1.97*k, 7.2, 1.35, 1.05, 'Island window 0')
        for k in range(3):
            panel(b, wall(3.84), -1.7+1.7*k, 10., 1.4, 1., 'Island window 1')
        for k in range(5):
            panel(b, wall(4.66), -9+4.5*k, 3.5, 2.6, 1.4, '3b4247')
    b.tube(p(0, 0, 11.9), p(0, 0, 16.5), .13*m, white, .06*m, 4)
    b.block(*p(0, 0, 16.5), .5*m, .5*m, .5*m, bd._spark('ffe2b0', 8.))
    for a, q, mat in ((-14.6, -1.6, 'a63a2c'), (-10.8, 1.4, 'd9d5cb'), (14.4, .2, '39587a')):
        solid(b, p, [(2.3, 4.2, 1.9, a, q), (3.1, 4.2, 1.9, a, q)], mat)
        solid(b, p, [(3.1, 2.8, 1.7, a-.2, q), (3.8, 2., 1.5, a-.2, q)], '2f3a42')
    bd.veil(b, share).draw('Car ferry', 0, 0, 0)



def lighthouse(at, turn, share):
    """A cast-iron tower in red with two white belts, its gallery and the keeper's house."""
    b, p, m = city_parts(), local(*at, turn), at[3]
    red, white = 'b02f23', 'f3eee4'
    turned(b, p, 0, 0, [(-2.6, 4.4), (.2, 3.7), (.2, 3.4)], '9b958b', 14)
    rows = [(0, 2.9), (3.2, 2.62), (6.4, 2.38), (9.6, 2.16), (12.8, 1.97), (16., 1.8)]
    for k, (lo, hi) in enumerate(zip(rows, rows[1:])):
        turned(b, p, 0, 0, [lo, hi], white if k in (1, 3) else red, 14, False)
    turned(b, p, 0, 0, [(16., 2.7), (16.4, 2.7)], '34383c', 14)
    for k in range(14):
        a, c = k*2*pi/14, (k+1)*2*pi/14
        b.tube(p(2.6*cos(a), 2.6*sin(a), 17.5), p(2.6*cos(c), 2.6*sin(c), 17.5), .07*m, white, n=3)
        if k % 2 == 0:
            b.tube(p(2.6*cos(a), 2.6*sin(a), 16.4), p(2.6*cos(a), 2.6*sin(a), 17.5), .06*m, white, n=3)
    turned(b, p, 0, 0, [(16.4, 1.45), (19.2, 1.45)], bd._spark('ffe4a8', 18.), 10, False)
    turned(b, p, 0, 0, [(19.2, 1.85), (20.4, 1.2), (21.2, .3), (22.3, .06)], red, 12)
    front = lambda u, h, out: p(u, -(2.75-.08*h)-out, h)
    panel(b, front, 0, .3, 1.3, 2.3, white)
    for h in (4.4, 7.6, 10.8):
        panel(b, front, 0, h, .8, 1.2, '2c343a')
    bd.veil(b, share, .13).draw('Lighthouse', 0, 0, 0)


def road_bridge(path, share):
    """A concrete girder that swings over the sound, thick above its two main piers. path lists (x, d, z)."""
    b, n = city_parts(), 48
    t = np.linspace(0, 1, len(path))
    way = np.stack([np.interp(np.linspace(0, 1, n+1), t, [q[i] for q in path]) for i in range(3)], 1)
    for _ in range(14):
        way[1:-1] = .25*way[:-2]+.5*way[1:-1]+.25*way[2:]
    concrete, rail, tar = 'd2cdc3', 'e6e2d8', '5c5e63'
    m, half = real(50.), .56
    side = np.gradient(way[:, :2], axis=0)
    side = np.stack((side[:, 1], -side[:, 0]), 1)/np.linalg.norm(side, axis=1)[:, None]
    piers = (.36, .64)
    rows = []
    for k in range(n+1):
        f = k/n
        deep = .11+.17*max(exp(-((f-q)/.075)**2) for q in piers)
        (x, d, z), (i, j) = way[k], side[k]
        ring = [(half, 0.), (half, -.07), (.55*half, -.1-deep), (-.55*half, -.1-deep), (-half, -.07), (-half, 0.)]
        rows.append([(x+i*a, d+j*a, z+h) for a, h in ring])
    for lo, hi in zip(rows, rows[1:]):
        for q in range(5):
            b.face([lo[q], hi[q], hi[q+1], lo[q+1]], concrete)
        b.face([lo[5], hi[5], hi[0], lo[0]], tar)
    for s in (0, 5):
        for lo, hi in zip(rows, rows[1:]):
            up_ = lambda v: (v[0], v[1], v[2]+.075)
            b.face([lo[s], hi[s], up_(hi[s]), up_(lo[s])], rail)
            b.face([up_(lo[s]), up_(hi[s]), hi[s], lo[s]], rail)
    for f in (.07, .15, .25, *piers, .75, .85, .93):
        k = round(f*n)
        (x, d, z), (i, j), thick = way[k], side[k], .085 if f in piers else .05
        turn = atan2(j, i)
        c, s = cos(turn), sin(turn)
        deep = .11+.17*max(exp(-((f-q)/.075)**2) for q in piers)
        for h0, h1, grow in ((SEA-.5, SEA+.12, 1.5 if f in piers else 1.2), (SEA+.12, z-.08-deep, 1.)):
            a, e = .5*half*grow, thick*grow
            loop = [(x+u*c-v*s, d+u*s+v*c) for u, v in ((-a, -e), (a, -e), (a, e), (-a, e))]
            rings(b, [[(*q, h0) for q in loop], [(*q, h1) for q in loop]], concrete)
    for k in range(3, n, 6):
        (x, d, z), (i, j) = way[k], side[k]
        x, d = x-i*half, d-j*half
        b.tube((x, d, z), (x, d, z+.42), .021, '7d8186', n=4)
        b.block(x+.06*i, d+.06*j, z+.43, .07, .07, .035, bd._spark('ffcf8a', 11.))
    bd.veil(b, share).draw('Road bridge', 0, 0, 0)
    return way


def fish_farm(places, share):
    """Black collars with their handrails, and the feed barge."""
    b = city_parts()
    for i, (u, v) in enumerate(places):
        x, d = spot(u, v)
        p, r = local(x, d, SEA+.004*(i % 4), real(d)), 4.
        ring = lambda k, s, h: p(r*s*cos(k*pi/10), r*s*sin(k*pi/10), h)
        for k in range(20):
            b.face([ring(k, 1.08, .45), ring(k+1, 1.08, .45), ring(k+1, .9, .45), ring(k, .9, .45)], '2f363c')
            b.face([ring(k, 1.08, -.4), ring(k+1, 1.08, -.4), ring(k+1, 1.08, .45), ring(k, 1.08, .45)], '2f363c')
            b.tube(ring(k, .96, 1.6), ring(k+1, .96, 1.6), .1*real(d), '9aa0a3', n=3)
            if k % 2 == 0:
                b.tube(ring(k, 1., .4), ring(k, .96, 1.6), .08*real(d), '9aa0a3', n=3)
    bd.veil(b, share).draw('Fish farm', 0, 0, 0)


HAZE = 40., .06, 62., .24
sound_turf = veiled('Sound turf', 'Cape turf', HAZE)

group('11  •  Islands across the sound')
# The village island on the left ends in the point where the bridge begins. The farm island faces it.
storoya = Island([(-34, 2.6), (-27, 2.95), (-22, 2.6), (-17, 3.0), (-13.4, 2.72), (-10.6, 3.02), (-8.2, 2.78), (-6.2, 2.9), (-4.9, 2.86),
                  (-3.9, 3.04), (-2.6, 3.16), (-1.5, 3.06), (-.4, 2.98), (.5, 3.08), (1.05, 3.36), (.9, 3.7), (.1, 4.05), (-.6, 4.5), (-1.4, 4.8),
                  (-9, 4.95), (-34, 4.95)],
                 [(-31, 4.2, 5., 3.2, 1.9), (-24.5, 4.3, 4.6, 3., 1.5), (-19, 4.3, 4.2, 3., 1.9), (-14, 4.35, 4., 2.8, 1.35), (-10.4, 4.4, 4., 2.6, 1.75),
                  (-6.6, 4.3, 3.6, 2.6, 1.2), (-3.1, 4., 2.2, 1.7, .72), (-1., 3.9, 2.2, 1.6, .5)], 3)
engoya = Island([(4.1, 3.55), (4.3, 3.24), (5.1, 3.02), (6.2, 3.12), (7.4, 2.92), (8.8, 3.05), (10.2, 2.8), (12.4, 3.), (15, 2.7), (18, 2.95),
                 (22, 2.6), (27, 2.9), (34, 2.6), (34, 4.95), (9, 4.95), (5.6, 4.7), (4.6, 4.2)],
                [(6.2, 4., 2.6, 2.2, .85), (9.2, 4.35, 3.4, 2.6, 1.3), (12.8, 4.3, 3.6, 2.8, 1.75), (17.4, 4.35, 4.4, 3., 1.4), (22, 4.3, 4.6, 3., 1.9),
                 (28, 4.3, 5., 3.2, 1.6)], 11)
storoya.draw('Northern shore', sound_turf, -62., .6, 43.5, 63.2)
engoya.draw('Northern shore', sound_turf, 2.6, 56., 43.5, 63.2)


# --- Laying out the islands ------------------------------------------------------------------------

clear = []      # (x, d, radius) that trees and boulders keep away from


def on(isle, u, v, room=0., lift=0.):
    """A plot on an island, as x, d, z and the size of a real metre. `room` keeps trees off it."""
    x, d = spot(u, v)
    if room:
        clear.append((x, d, room*real(d)))
    return x, d, isle.at(x, d)+lift, real(d)


def beach(isle, u, start=2.2):
    """Where the water ends at u, as v."""
    while isle.at(*spot(u, start)) < SEA+.03 and start < 5:
        start += .015
    return start


def lane(isle, points, wide=.3, name='Road bed', mat='Island road'):
    """A road draped over the ground through (u, v)."""
    way = bd._walk([spot(*q) for q in points], .3)
    clear.extend((x, d, wide+.35) for x, d, _, _ in way)

    def edge(i, j):
        x, d, a, c = way[i]
        x, d = x+(j/2-1)*wide*c, d-(j/2-1)*wide*a
        return xyz(x, d, isle.at(x, d)+.035)
    return grid_mesh(name, len(way)-1, 4, edge, mat)


def dyke(b, isle, points, mat):
    """A dry-stone wall through (u, v)."""
    way = [(x, d, isle.at(x, d)) for x, d, *_ in bd._walk([spot(*q) for q in points], .4)]
    for k, ((x, d, z), (i, j, e)) in enumerate(zip(way, way[1:])):
        h, r = .15*(1+.2*sin(7.*k)), .045
        b.add([(x, d-r, z-.05), (i, j-r, e-.05), (i, j-.6*r, e+h), (x, d-.6*r, z+h), (i, j+r, e+h), (x, d+r, z+h)], [(0, 1, 2, 3), (3, 2, 4, 5)], mat)


def boulders(b, isle, count, rng, reach=(-.25, .35), size=(.1, .34), tones=('a59a92', '8f8582', '7a7272')):
    """Rounded granite along the tide line, or a little inland."""
    i, j = isle.e.T
    around = np.sign((isle.a[:, 0]*j-isle.a[:, 1]*i).sum())
    long = np.hypot(i, j)
    for _ in range(count):
        k = rng.choices(range(len(long)), long)[0]
        s, f = around*rng.uniform(*reach)/long[k], rng.random()
        x, d = isle.a[k, 0]+f*i[k]-s*j[k], isle.a[k, 1]+f*j[k]+s*i[k]
        if d < 58 and not any(hypot(x-a, d-c) < r for a, c, r in clear):
            stone(b, x, d, max(SEA-.05, isle.at(x, d)), rng.uniform(*size), rng, rng.choice(tones))


def stone(b, x, d, z, r, rng, tone):
    spin, flat = rng.uniform(0, 6), rng.uniform(.5, .8)
    loops = [[(x+r*g*rng.uniform(.82, 1.18)*cos(spin+k*pi/3.5), d+.8*r*g*rng.uniform(.82, 1.18)*sin(spin+k*pi/3.5), z+r*h*flat) for k in range(7)]
             for h, g in ((-.5, 1.), (.25, 1.05), (.75, .8), (1., .35))]
    rings(b, loops, tone)


surface('Island road', 'a9a29a', .8, texture=('7d766f', (6, 6, 6), .012))
bd._fade(material('Island road'), HAZE, .05)
dice = Random(1851)
reds, whites = ('9a3022', '8d2a20', 'a63c28'), ('f1ece0', 'eee6d6', 'f4f0e8')
slate_, moss, tin = '4a4f57', '5b5f52', '7a5a50'

# The bridge leaves the village at the point and lands below the farm.
tip, landing = on(storoya, .42, 3.5, 6), on(engoya, 4.75, 3.62, 6)
mid = spot(2.55, 3.18)
span = [(*spot(.1, 3.62), storoya.at(*spot(.1, 3.62))+.05), (tip[0], tip[1], tip[2]+.18), (*spot(1.35, 3.34), SEA+1.35), (*mid, SEA+1.95),
        (*spot(3.7, 3.3), SEA+1.4), (landing[0], landing[1], landing[2]+.2), (*spot(5.15, 3.74), engoya.at(*spot(5.15, 3.74))+.05)]
road_bridge(span, .1)
lane(storoya, ((.12, 3.62), (-.6, 3.62), (-1.4, 3.42), (-2.4, 3.42), (-3.4, 3.34), (-4.6, 3.3), (-6., 3.45), (-7.6, 3.4), (-9.6, 3.6), (-12, 3.5), (-15, 3.6)))
lane(storoya, ((-2.05, 3.42), (-2.2, 3.62), (-2.75, 3.75)), .2)
lane(engoya, ((5.13, 3.74), (5.7, 3.72), (6.4, 3.5), (7.4, 3.4), (8.8, 3.5), (10.4, 3.36), (12.5, 3.55), (15, 3.4), (18, 3.5)))

# The village: cabins on stilts along the water, timber houses above the road, the church on its knoll.
town = city_parts()
for k, (u, wall, w) in enumerate(((-4.72, reds[0], 6.2), (-4.12, reds[1], 5.6), (-3.5, reds[2], 6.), (-1.78, reds[0], 6.), (-1.2, 'c8923c', 6.6), (-.6, reds[1], 5.8))):
    x, d = spot(u, beach(storoya, u)+.0)
    clear.append((x, d, 6*real(d)))
    at = x, d, SEA+.3, real(d)
    p = timber(town, at, .12-.05*k, w, 9., 1, wall, slate_ if k % 2 else moss, dice, gable=True, base=-.1, bays=2, door='f3eee2')
    solid(town, p, [(-.35, w+1.6, 14., 0, -2.), (.05+.12*(k % 2), w+1.6, 14., 0, -2.)], 'a08a70')
    for a in (-w/2, w/2):
        for q in (-8.2, -3., 2.):
            solid(town, p, [(-3.4, .4, .4, a, q), (-.3, .4, .4, a, q)], '5f5144')
# The fish landing: a long white shed with its quay.
u = -2.62
x, d = spot(u, beach(storoya, u))
at = x, d, SEA+.32, real(d)
clear.append((x, d, 9*real(d)))
p = timber(town, at, .05, 15., 9., 2, whites[0], tin, dice, base=-.4, bays=5, lit=1., door='2f5f73')
solid(town, p, [(-3., 21, 15., 0, -2.6), (.05, 21, 15., 0, -2.6)], '9d968c')
for a in (-9, -4.5, 0, 4.5, 9):
    solid(town, p, [(-3.2, .7, .5, a, -10.2), (.7, .7, .5, a, -10.2)], '4c443c')
for u, v, w, l, floors, wall, roof, turn, side_on in (
        (-4.5, 3.42, 10, 7.5, 2, whites[1], slate_, .16, False), (-3.72, 3.5, 9, 7.5, 2, 'd2a24c', slate_, .1, False), (-1.42, 3.6, 9.5, 7.6, 2, whites[2], moss, .22, False),
        (-.62, 3.8, 8.5, 7.2, 1, reds[2], slate_, .35, False), (-4.95, 3.7, 8, 9.5, 2, reds[1], moss, -.15, True), (-4.12, 3.82, 9.5, 7.4, 2, whites[0], slate_, .2, False),
        (-1.98, 3.86, 10.5, 8, 2, 'b9c0bd', slate_, .12, False), (-5.6, 3.5, 9, 7.2, 1, 'c8923c', slate_, .05, False), (-1.12, 3.96, 8, 7., 1, whites[1], tin, .3, False),
        (-6.5, 3.66, 9.5, 7.4, 2, whites[2], slate_, .1, False), (-7.1, 3.5, 11, 7.5, 1, reds[0], moss, .1, False),
        # Two smallholdings along the road to the west, seen on wide screens.
        (-11.3, 3.76, 9.5, 7.4, 2, whites[0], slate_, .15, False), (-12.5, 3.8, 15, 9, 1, reds[1], tin, .05, False), (-13.4, 3.62, 7, 6, 1, 'c8923c', moss, .3, False),
        (-17.6, 3.78, 9.5, 7.4, 2, 'd2a24c', slate_, .1, False), (-18.8, 3.82, 14, 9, 1, reds[0], moss, .1, False)):
    timber(town, on(storoya, u, v, 8), turn, w, l, floors, wall, roof, dice, gable=side_on, door=dice.choice(('2f5f73', '7a2f24', '3c5a48')))
bd.veil(town, .13).draw('Fishing village', 0, 0, 0)
x, d, z, m = on(storoya, -2.95, 3.95, 16)
white_church((x, d, z, 1.22*m), .55, .1)

# Breakwater with its beacon, and the boats behind it.
b = city_parts()
for k in range(46):
    f = k/45
    x, d = spot(-3.6+2.5*f, 2.76+.1*sin(pi*f)+.02*sin(9*f))
    stone(b, x, d, SEA-.03+.09*(k % 2), dice.uniform(.15, .24), dice, dice.choice(('9c928b', '857c79', '736c6d')))
x, d = spot(-1.06, 2.78)
b.tube((x, d, SEA), (x, d, SEA+.62), .045, 'f1ece0', n=6)
b.tube((x, d, SEA+.62), (x, d, SEA+.74), .055, bd._spark('63e08a', 9.), n=6)
bd.veil(b, .1).draw('Breakwater', 0, 0, 0)

# The farm across the bridge: a red barn with its ramp, a white house, a storehouse on pillars and walled fields.
farm = city_parts()
at = on(engoya, 7.35, 3.62, 13)
p = timber(farm, at, -.1, 22, 11, 2, reds[1], tin, dice, lit=.15, bays=5)
solid(farm, p, [(-1., 6, 9, -3, -9.5), (.2, 6, 9, -3, -9.5)], '8b8780')
timber(farm, on(engoya, 8.82, 3.62, 9), .15, 11, 8, 2, whites[0], slate_, dice, lit=1., door='3c5a48')
p = timber(farm, on(engoya, 6.55, 3.68, 6), .3, 5.6, 5.6, 2, '6f4a30', moss, dice, lit=.4, bays=1)
timber(farm, on(engoya, 9.85, 3.76, 8), -.2, 9, 7, 1, 'c8923c', slate_, dice)
timber(farm, on(engoya, 11.4, 3.62, 8), .1, 10, 7.6, 2, whites[1], slate_, dice, lit=1.)
timber(farm, on(engoya, 12.6, 3.7, 9), -.1, 14, 8, 1, reds[0], moss, dice, lit=.2)
for points in (((5.6, 3.3), (6.2, 3.42), (7., 3.24), (8., 3.26)), ((8., 3.26), (8.9, 3.4), (9.8, 3.24), (10.6, 3.3)), ((8., 3.26), (8.1, 3.44)),
               ((6.2, 3.42), (6.05, 3.62), (6.2, 3.95)), ((9.8, 3.78), (10., 3.98), (10.6, 4.1)), ((11.9, 3.5), (13., 3.3), (14.4, 3.42), (15.5, 3.28))):
    dyke(farm, engoya, points, '8d8781')
for k in range(9):
    x, d, z, m = on(engoya, 6.35+.17*(k % 5)+.1*(k//5), 3.3+.07*(k//5), 2)
    turned(farm, local(x, d, z, m, .6*k), 0, 0, [(-.2, .95), (1.45, .95)], 'e9e6df', 8)
for k in range(16):
    x, d, z, m = on(engoya, dice.uniform(8.3, 10.3), dice.uniform(3.3, 3.46))
    q = local(x, d, z, 1.3*m, dice.uniform(0, 6))
    solid(farm, q, [(.4, 1., .45), (.7, 1.3, .7), (1.15, 1.1, .5)], 'efe8da')
    solid(farm, q, [(.8, .35, .3, .8), (1.25, .25, .25, .9)], '3b332f')
bd.veil(farm, .14).draw('Farm on the sound', 0, 0, 0)

# On the near skerries: a lighthouse at the tip on the left, boathouses and cabins with their jetties.
near = city_parts()
capes = [BVHTree.FromPolygons([v.co for v in ob.data.vertices], [q.vertices for q in ob.data.polygons])
         for ob in sc.objects if ob.type == 'MESH' and ob.name.startswith('Shore')]


def rest(x, d):
    """The ground under a building on one of the capes."""
    hits = [t.ray_cast(xyz(x, d, 20), Vector((0, 0, -1)))[0] for t in capes]
    return max((h.z for h in hits if h), default=SEA)


lighthouse((-16.7, 33.2, max(rest(-16.7, 33.2), SEA+.3)+.1, .19), 0, .04)
for k in range(16):
    stone(near, -16.7+.85*cos(2.4*k), 33.2+.7*sin(2.4*k), SEA+.1+.02*(k % 3), dice.uniform(.24, .46), dice, dice.choice(('a39890', '8d8380', '7b7270')))
timber(near, (-18.7, 34.1, rest(-18.7, 34.1), .19), .15, 10, 7, 1, whites[0], reds[1], dice, lit=1., door='7a2f24')
boathouse(near, (-19.6, 31.7, rest(-19.6, 31.7)+.12, .19), -.1, dice)
jetty(near, (-19.6, 30.6), (-19.2, 28.6), .19)
boathouse(near, (.1, 33.2, max(rest(.1, 33.2), SEA+.3)+.1, .19), .22, dice)
jetty(near, (.9, 32.4), (1.7, 30.4), .19)
timber(near, (6.6, 32.9, rest(6.6, 32.9), .19), -.12, 9.5, 7, 1, reds[0], moss, dice, lit=1., door='f3eee2')
timber(near, (10.25, 32.6, rest(10.25, 32.6), .19), .18, 9, 7, 1, whites[1], slate_, dice, lit=1., door='2f5f73')
boathouse(near, (7.9, 30.4, max(rest(7.9, 30.4), SEA+.3)+.1, .19), .08, dice, 'b9782f')
jetty(near, (7.3, 29.6), (6.9, 27.4), .19)
bd.veil(near, .04).draw('Boathouses on the skerries', 0, 0, 0)

fishing_boat('Sjark • Havørn', (1.3, 30.1, SEA, .19), .5, '2f5f86', .03)
fishing_boat('Sjark • Brottsjø', (*spot(-2.2, 2.92), SEA, .15), .12, '2d6b58', .09)
fishing_boat('Sjark • Terna', (*spot(-3.05, 2.86), SEA, .15), 2.9, 'c9552f', .09)
fishing_boat('Sjark • Liv', (*spot(-1.5, 2.93), SEA, .15), -.2, '2f5f86', .09)
car_ferry((*spot(2.75, 2.62), SEA, .125), 2.95, .08)
fish_farm([(-7.3+.62*k-.16*j, 2.17+.17*j) for k in range(4) for j in range(2)], .07)

b = city_parts()
boulders(b, storoya, 190, dice)
boulders(b, engoya, 170, dice)
boulders(b, storoya, 40, dice, (1.2, 6.), (.25, .7))
boulders(b, engoya, 40, dice, (1.2, 6.), (.25, .7))
bd.veil(b, .13).draw('Granite on the shore', 0, 0, 0)

rng.seed(702)
wood = Batch([veiled('Sound pines '+h, foliage('Pine tone '+h, h).name, HAZE) for h in ('22332d', '2f4234', '3f5638', '546a3d', '7d8c4a')])


def spruce(isle, x, d, height):
    """Overlapping tiers with ragged skirts, or a cushion of juniper where the tree would be small."""
    p, phase = xyz(x, d, isle.at(x, d)), rand(0., 2*pi)
    if height < .42:
        h = rand(.15, .3)
        shrub = [p+xyz(.33*cos(a), .25*sin(a), h*rand(.29, .86)) for a in (phase+j*pi/3 for j in range(6))]
        for i in range(6):
            wood.face([shrub[i-1], shrub[i], p+up*h], choose([1, 2, 3]))
            wood.face([shrub[i], shrub[i-1], p-up*.33], 1)
        return
    shade = choose([0, 0, 1, 2])
    for k in range(3):
        top, base = p+up*height*(.53+.23*k), []
        for j in range(6):
            a = j*pi/3+phase+.46*k
            radius = (.31-.063*k)*height*rand(.76, 1.19)
            base.append(p+xyz(radius*cos(a), radius*sin(a), height*(.287*k+rand(-.123, .062))))
        for j in range(6):
            wood.face([base[j-1], base[j], top], min(4, shade+k+choose([0, 0, 1])))


def birch(isle, x, d, height):
    """A round crown of three clumps, light on top."""
    p = xyz(x, d, isle.at(x, d))
    for k in range(3):
        a, r = 2.1*k+rand(0, 1), height*rand(.24, .34)
        q = p+xyz(.2*height*cos(a), .2*height*sin(a), height*(.4+.17*k))
        rows = [[q+xyz(r*g*rand(.85, 1.15)*cos(i*pi/3), r*g*rand(.85, 1.15)*sin(i*pi/3), r*h) for i in range(6)] for h, g in ((-.8, .5), (0, 1.), (.75, .6))]
        for lo, hi, shade in zip(rows, rows[1:], (2, 3)):
            for i in range(6):
                wood.face([lo[i-1], lo[i], hi[i], hi[i-1]], shade)
        wood.face(rows[-1], 4)


for i in range(5200):
    x, d = rand(-58, 54), rand(45, 60.5)
    isle = storoya if x < 1.6 else engoya
    height = rand(.45, 1.2)*(.72+.38*sin(.36*x+.25*d)+.24*cos(.97*x-.37*d))
    if isle.at(x, d) < SEA+.32 or height < .16 or any(hypot(x-a, d-c) < r for a, c, r in clear):
        continue
    # Open ground around the village and the farm, and a bare shore.
    if isle.inland(x, d) < rand(.4, 2.4) or (isle is storoya and x > -14 and d < 54.5+rand(-1, 1.5)) or (isle is engoya and 8 < x < 24 and d < 53+rand(-1, 1.5)):
        if rand(0, 1) > .1:
            continue
        height *= .7
    spruce(isle, x, d, height)
for isle, spots in ((storoya, ((-3.35, 3.72), (-2.55, 3.75), (-4.3, 3.62), (-1.05, 3.68), (-5.2, 3.62), (-3.4, 3.92), (-2.3, 4.), (-1.6, 3.92), (-.2, 3.85), (-6., 3.78), (-3.05, 3.55))),
                    (engoya, ((8.32, 3.74), (9.36, 3.8), (6.9, 3.8), (9., 3.86), (11.9, 3.75), (10.9, 3.74), (12.1, 3.86)))):
    for u, v in spots:
        birch(isle, *spot(u, v), rand(.9, 1.35))
wood.flush('Coastal woodland')


# --- The fjord and the fells ---------------------------------------------------------------------

group('08  •  Fells')


def plane(name, d, foot, haze, line, **options):
    line = fit(line)
    foot = fit([(0., foot)])[0][1]
    return bd.mountains(name, [(u, v-foot) for u, v in line], d, .5-foot/lens.rise, haze=haze, **options)


# The sheet goes on at the level of the open water, so spurs that sink below it make their own shoreline.
# It begins well under the end of the modelled water, where the last tab looks behind that edge.
fjord = veiled('Fjord • haze', 'Fjord', (54., 0., 68., .4), .3)
grid_mesh('Valley • fjord', 120, 36, lambda i, j: xyz(-9+i*.2, 48.2+j*.5, SEA-(.1 if j < 12 else .012)), fjord)

plane('Skjerdingen', 118., 4.8, .5, (
    (-31, 7.2), (-24, 7.6), (-18, 7.1), (-12, 7.5), (-8, 7.2), (-4, 7.), (0, 6.6), (1.1, 6.9), (1.9, 7.4), (2.5, 7.95), (3.0, 7.6), (3.7, 7.1), (4.6, 6.9), (5.8, 6.7),
    (7.4, 6.4), (8.6, 6.6), (10, 6.9), (13, 7.3), (17, 7.), (22, 7.6), (31, 7.2)),
    rock=('8a8b98', '676b7c'), cover=('6b7a70', '74806c'), treeline=.25, snow=1.7, mist=.35, sky=.3, seed=12, detail=.7, spread=7.)
plane('Storfjellet', 96., 4.4, .3, (
    (-31, 7.), (-27, 7.9), (-23, 7.3), (-19.5, 8.3), (-17, 7.5), (-14, 8.1), (-12, 7.4), (-9.8, 8.), (-8.4, 7.1), (-7, 7.5), (-5.6, 7.3), (-4.3, 8.3), (-3.5, 8.5),
    (-2.6, 7.7), (-1.6, 7.9), (-.8, 7.2), (-.1, 6.6), (.6, 5.9), (1.3, 5.2), (1.9, 4.6), (2.6, 4.5), (3.2, 4.6), (3.9, 5.3), (4.6, 6.), (5.4, 6.6), (6.2, 6.5), (7.4, 6.35),
    (8.4, 6.6), (9.6, 7.4), (10.8, 8.), (11.8, 7.6), (13.2, 8.3), (15, 7.5), (17, 8.2), (19.5, 7.3), (23, 8.), (27, 7.3), (31, 7.8)),
    rock=('86828a', '55535f'), cover=('4d6350', '61744f'), treeline=.42, snow=2.9, mist=.35, sky=.12, seed=5, spread=8.)
plane('Nordneset', 64., 4.15, .2, (
    (-31, 5.9), (-26, 6.3), (-22, 5.8), (-17, 6.4), (-13, 5.9), (-10, 6.3), (-7, 5.7), (-4.4, 5.9), (-2.4, 5.7), (-1.2, 5.95), (-.2, 5.9), (.7, 5.55), (1.4, 5.1), (2., 4.6), (2.5, 4.2),
    (31, 4.15)),
    rock=('7a756f', '504d50'), cover=('3a5040', '56694a'), treeline=.75, rugged=.7, canopy=.045, mist=.15, sky=.06, seed=33, spread=3.6, lights=(26, -1.3, 1.5))
lia = plane('Lia', 61.5, 3.95, .16, (
    (-31, 3.95), (2.3, 3.95), (2.7, 4.25), (3.2, 4.75), (3.8, 5.1), (4.6, 5.3), (5.6, 5.2), (6.6, 5.35), (7.6, 5.25), (9, 5.6), (11, 6.), (14, 5.7), (18, 6.3), (23, 5.8), (31, 6.2)),
    rock=('7a756f', '504d50'), cover=('33493a', '4d6241'), treeline=.9, rugged=.5, canopy=.05, mist=.08, sky=.05, seed=21, spread=3.6)
for k in range(6):
    u = 4.5+1.15*k
    x, d, z = lia.crest(u)
    bd.put(bd.turbine((.86+.05*k)/lens.scale(d, z), angle=.4+1.7*k), 'Ridge turbine %d' % k, x, d-.3, z-.06, .5, haze=.2, paint=True)
for u, v, size in ((1.75, 4.05, 1.), (2.35, 4.5, .8), (3.1, 4.3, .7)):
    x, d = spot(u, v)
    bd.put(bd.ship(.62*size, 'sail'), 'Sail %.1f' % u, x, d, SEA, .4+u, haze=.12, paint=d > 53)
# A hamlet on the flat where the fjord bends out of sight.
hamlet = city_parts()
x, d = spot(2.3, 5.03)
rings(hamlet, [[(x+a*(1.9+.25*sin(5*t)+.2*cos(3*t))*cos(t), d+a*.9*sin(t), SEA+h) for t in (2*pi*j/26 for j in range(26))] for h, a in ((-.05, 1.), (.07, .93), (.17, .6), (.21, .2))], '56694a')
for k, (u, wall) in enumerate(((1.5, whites[0]), (1.78, reds[1]), (2.02, whites[1]), (2.36, 'd2a24c'), (2.62, whites[2]), (2.95, reds[0]))):
    x, d = spot(u, 5.02+.03*(k % 3))
    timber(hamlet, (x, d, SEA+.1+.04*(k % 3), .052), .2-.1*k, 10, 8, 1+k % 2, wall, slate_, dice, lit=1., bays=2)
bd.veil(hamlet, .3).draw('Valley • Fjord hamlet', 0, 0, 0).visible_shadow = False

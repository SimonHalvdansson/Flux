"""Wind farm. Built with the shared helpers in landscapes.py."""

from math import radians
from country_homes import Frame, finish
from hillside import aim_camera, color, key, moments, palettes

# Look down the chain of islets from across the cape. The longer lens keeps
# the third rotor legible and separates it from the headland behind it.
distance = 140 if 'wide' in args else 154
elevation = 13.7
angle = radians(elevation)
eye = xyz(-3.4, -distance*cos(angle), 4.24+distance*sin(angle))
aim_camera(eye, elevation, 290)
for i in range(5):
    layer=sc.objects['Valley %d'%i]
    layer.parent = sc.objects['Sun and sky']
    layer.location.z += i*.49*(1+(71-8*i)/focus)

# A headland facing the North Sea. The CSV is shared with the moving rotors.
table=Path(__file__).resolve().parents[1]/'app/src/main/assets/hillside/wind/turbines.csv'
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

# Carry the inlet beneath a continuous, tidal shore. Its lower slopes
# run into the mountain foot, with low shelves between wooded inlets.
def foreshore(x,t):
    bay = 42 + 3.33*sin(.169*x+.31) + 1.41*cos(.43*x) + .31*sin(1.39*x)
    d = bay + t
    grain = .092*sin(.77*x+d*.54) + .044*cos(2.34*x-d) + .017*sin(4*x+2.41*d)
    crest = .62 + .27*cos(.396*x+.14*d) + .145*sin(.72*x-d*.19) + grain
    slope = min(1,max(0,(t+1.5)*.081))
    shoulder = .39*sin(.176*x+.91)+.31*sin(.56*x+.19*d)+.12*cos(1.23*x-.11*d)
    # Keep the entire back edge of the water below the bank, even at the
    # deepest inlet. Bleed the rolling heath into the foothills above it.
    fold = 58.7+1.87*cos(.24*x)+1.33*sin(.57*x)+.38*sin(1.36*x)
    z = -1.94 + slope*(.81+crest) + grain + slope*slope*(.29+shoulder)
    z = max(z,-1.11+.12*sin(x+.24*d)-.79*max(0,53.2-d))-.48*max(0,d-fold)
    return xyz(x,d,z)

def coastal_mist(mat):
    nt=mat.node_tree
    mist=nt.nodes.new('ShaderNodeEmission')
    for frame,phase in moments:
        key(mist.inputs[0], 'default_value', color(palettes[phase][7],.88),frame)
    # Depth, rather than height, softens the tree line as the inlet curves
    # away. Match the slope and crown haze so roots sit within the bank.
    depth=nt.nodes.new('ShaderNodeVectorMath')
    depth.operation='DOT_PRODUCT'
    depth.inputs[1].default_value=xyz(0,1,0)
    nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],depth.inputs[0])
    air=nt.nodes.new('ShaderNodeMapRange')
    air.interpolation_type='SMOOTHSTEP'
    for i,value in enumerate((42.,59.,.59,.85),1):
        air.inputs[i].default_value=value
    nt.links.new(depth.outputs['Value'],air.inputs[0])
    mix=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(air.outputs[0],mix.inputs[0])
    nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
    nt.links.new(mist.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    return mat

bank=coastal_mist(surface('Coastal heath','667355',.85,texture=('223c39',(1.3,1.7,3.4),.047)))
grid_mesh('Northern shore',600,104,
          lambda i,j:foreshore(i*.184-55.2, .21*j-4 + .015*max(0,j-48)**2),bank)
rng.seed(702)
wood=Batch([coastal_mist(surface('Cape pines '+h,h)) for h in
            ('263434','344340','465344','535e41','4b6049')])


def stand(x,t):
    stand_height=.68+.38*sin(.36*x+.25*t)+.21*cos(.97*x-.37*t)
    p=foreshore(x,t)
    if p.z<-1.58 or stand_height<.15:
        return
    height=rand(.51,1.36)*stand_height
    phase=rand(0.,2*pi)
    # Open spaces between conifer stands have low, softer patches of scrub.
    if height<.47 or rand(0,1)<.24:
        h=rand(.17,.34)
        shrub=[p+xyz(.37*cos(a),.28*sin(a),h*rand(.29,.86))
               for a in (phase+j*pi/3 for j in range(6))]
        for i in range(6):
            wood.face([shrub[i-1],shrub[i],p+up*h],choose([1,2,3,4]))
            wood.face([shrub[i],shrub[i-1],p-up*.33],1)
        return
    # Overlapping tiers with ragged skirts interrupt the triangular outlines.
    shade=choose([0,0,1,2])
    for k in range(3):
        top=p+up*height*(.53+.23*k)
        base=[]
        for j in range(6):
            a=j*pi/3+phase+.46*k
            radius=(.342-.069*k)*height*rand(.76,1.19)
            base.append(p+xyz(radius*cos(a),radius*sin(a),height*(.287*k+rand(-.123,.062))))
        for j in range(6):
            wood.face([base[j-1],base[j],top],min(4,shade+k+choose([0,0,1])))


for i in range(5020):
    stand(rand(-50,50),rand(1.86,18.61))
wood.flush('Coastal woodland')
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
# Low grass continues around the edge of the turning apron.
for i in range(370):
    x,d=rand(pad_x-1.5,10.8),rand(-.67,6.43)
    if on_apron(x,d): continue
    tuft(land(x,d)-up*.071,rand(.27,.68),rand(.22,.43),36,choose([0,0,1,2]))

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

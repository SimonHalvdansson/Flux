"""Andalusian concentrating solar tower. Built in the landscapes.py namespace."""
from math import radians
from hillside import color, key, moments, palettes, pitch, foliage, focus, lift, aim_camera

east = xyz(1,0,0)
north = xyz(0,1,0)
datum = -.9

# A high, long lens opens up the concentric service roads and keeps the
# foreground mirrors at the same scale as the far side of the field.
distance, elevation, aim = (205.,16.7,2.93) if 'wide' in args else (221.,16.7,3.17)
camera_pitch = radians(elevation)
eye = xyz(0,-distance*cos(camera_pitch),aim+distance*sin(camera_pitch))
aim_camera(eye,elevation)
sky_rig = sc.objects['Sky'].parent


def verge(x):
    return -69.4 + .007*x*x + .37*sin(.52*x) - .096*x


def ground(x,d):
    undulation = .045*sin(x*.82+cos(d*.72)) + .041*cos(x*.57+d*1.38)
    ledge=min(1,max(0,(verge(x)-d)/5.4))
    bank=.38+.16*sin(.482*x+.083*d+.81*cos(.22*d))
    bank+=.124*cos(.283*x-.57*d+.32*sin(.4*x))+.07*sin(1.04*x-.22*d)
    grade = .032*d*min(1,max(0,(sqrt(x*x+d*d)-5.7)*.773))
    roughness = min(1,max(0,(abs(d)-7)*.12),max(0,29-d))
    return datum+grade + undulation*roughness + ledge*bank


def timed_emitter(name, tone, phases):
    m = surface(name,tone,.39,.23)
    bs = m.node_tree.nodes.get('Principled BSDF')
    for f, phase in moments:
        tint, power = phases[phase]
        key(bs.inputs['Emission Color'],'default_value',color(tint),f)
        key(bs.inputs['Emission Strength'],'default_value',power,f)
    return m


group('07  •  Albariza')
clay=surface('Dry clay','be8754',.891,texture=('64482f',(1.66,1.61,.96),.059))
grain=next(n.color_ramp for n in clay.node_tree.nodes if n.type=='VALTORGB')
grain.elements.new(.543).color=color('95653d')
surface('Lime dust','e0c799',.73,texture=('b08a5e',(1.8,2,1),.039))
surface('Limewash','f2dfba',.64,texture=('c7b193',(1.3,1.8,1.4),.012))
surface('Tower concrete','ead2af',.73,texture=('b8a389',(3.2,3.2,.99),.011))
surface('Dull bronze','736153',.44,.52)
surface('Steel','939196',.35,.55)
surface('Nickel','b8b3ae',.27,.706)

def soil(i,j):
    x,d = i*.25-40,j*.25-109
    return xyz(x,d,ground(x,d))


grid_mesh('Mirror field',320,552,soil,'Dry clay')

# Layered folds of the sierras. Move the lower vertices away from each
# crest along its fall line so the lit shoulders taper into the valley.
def sierra(x,i):
    u = x+i*7.35
    ridge = 9.922-i*.543-.26*cos(.77*u)+.128*sin(1.33*u)
    ridge += .037*cos(3.7*u)+.018*sin(8.8*u)+.009*cos(23*u)
    if i==1:
        ridge += .56*sin(.4*u+1.224)+.15*cos(1.09*x)
    if i==2: ridge += .414*sin(x*.67)+.168*cos(.653*x)
    return ridge


def mountains(i):
    d=73-i*5.47
    vs,fs,light=[],[],[]
    # Continue the slopes below the field and past the sides of the
    # reference view. An elevated orbit can see well beyond the last mirror.
    levels=[.127*j for j in range(21)]+[3.81,18.]
    for j in range(3073):
        x=j/32-48
        top=sierra(x,i)
        grade=2.4*(sierra(x-.108,i)-sierra(x+.108,i))
        grade+=3.2*(sierra(x-.035,i)-sierra(x+.035,i))
        for k,h in enumerate(levels):
            z=top-h*(1+.09*cos(2.63*x-i))
            drift=(.415*sin(x*.719+4.1*i)+.216*cos(1.04*x))*min(h,1.54)
            drift+=.033*cos(.9*x+13*h)*sin(x*4.87)
            vs.append(back(x+drift,z,d))
            u=x+h*.46*cos(x*.901+i)+.031*sin(3.26*x-8.14*h)
            gully=sin(u*4.41-1.12*h)+.71*sin(u*10.83+3.716*h)
            gully+=.51*sin(u*34.65-4.301*h)+.37*sin(u*81.6+h*10)
            face=.413*grade+.162*gully+.192*sin(u*1.69+i)
            light.append(.534+face*exp(-h*.721)+.117*sin(h*6.79-x*.52))
            if k and j:
                n=len(vs)-1
                fs.append((n-len(levels)-1,n-1,n,n-len(levels)))
    mat=atmosphere('Range • Sierra %d'%i,[(0,3+i),(1,4+i)])
    nt=mat.node_tree
    ramp=next(n for n in nt.nodes if n.type=='VALTORGB')
    stops=ramp.color_ramp.elements
    attr=next(n for n in nt.nodes if n.type=='ATTRIBUTE')
    emission=next(n for n in nt.nodes if n.type=='EMISSION')
    nt.links.new(attr.outputs['Fac'],ramp.inputs[0])
    nt.links.new(ramp.outputs[0],emission.inputs[0])
    shades={
        'night': (('42436b','45456c'),('373858','424467'),('303654','3a4056'),('242943','323853')),
        'dawn': (('bc9895','dab49c'),('977686','c48d78'),('786376','ac7059'),('695967','ae795b')),
        'day': (('aab2c5','cbcacf'),('999cac','baa998'),('85838b','cbad83'),('727071','c49163')),
        'evening': (('b09c9f','c9a89d'),('8a7982','c6957a'),('82707a','d39060'),('756367','ae8263')),
        'dusk': (('825574','9f6278'),('5b506a','946172'),('4f465b','755056'),('3c3959','664950'))}
    for f,phase in moments:
        for n,stop in enumerate(stops):
            key(stop,'color',color(shades[phase][i][n],1.09),f)
    hills=far_mesh('Sierra',vs,fs,mat)
    hills.parent=sky_rig
    attr=hills.data.attributes.new('Hillside light','FLOAT','POINT')
    attr.data.foreach_set('value',light)


for layer in range(4):
    mountains(layer)


# Continue the field grade to the first row of olive groves. The entire
# seam follows the same ground coordinates, including the wider side views.
def slope(x,d):
    a=min(1,max(0,(d-29)*.28))
    hills=.253*sin(.56*x+.42*d)+.141*cos(1.18*x-.43*d)+.051*sin(2.54*x+.66*d)
    hills+=.346*exp(-.107*(x-8.1)**2-.043*(d-45.92)**2)
    # The groves descend into a shallow valley beyond the last mirror,
    # leaving the sierra visible above the rooftops from the higher eye.
    return xyz(x,d,datum+.032*29-.114*(d-29)+hills*a)


def dusty(m):
    nt=m.node_tree
    geo=nt.nodes.new('ShaderNodeNewGeometry')
    dot=nt.nodes.new('ShaderNodeVectorMath')
    dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=north
    nt.links.new(geo.outputs['Position'],dot.inputs[0])
    distance=nt.nodes.new('ShaderNodeMapRange')
    for prop,value in [('From Min',29),('From Max',50),('To Min',.059),('To Max',.267)]:
        distance.inputs[prop].default_value=value
    nt.links.new(dot.outputs['Value'],distance.inputs[0])
    haze=nt.nodes.new('ShaderNodeEmission')
    for f,phase in moments:
        key(haze.inputs[0],'default_value',color(palettes[phase][3],.496),f)
    mix=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(distance.outputs[0],mix.inputs[0])
    nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
    nt.links.new(haze.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
    return m


group('07  •  Olive groves')
soil_colors=['b38845','d9ac67','bda852','8c873b','c99565','918045']
parcels=Batch([dusty(surface('Dryland '+h,h,texture=('805336',(1.6,2,1),.027))) for h in soil_colors])
orchard=Batch([dusty(surface('Arbequina '+h,h)) for h in ('405538','707f42','304033','544635')])


def olive(p,r):
    trunk = east*(.108*r)
    orchard.face([p-trunk,p+trunk,p+up*1.31*r],3)
    for i in range(3):
        c=p+east*(i-1)*r*.458+up*(1.27-.21*abs(i-1))*r
        base=c-up*.499*r
        top=c+up*rand(.51,.727)*r
        for j in range(6):
            def vertex(t):
                return c+east*(r*.617*cos(t*pi/3))+north*(r*.57*sin(t*pi/3))
            u,v=vertex(j),vertex(j+1)
            orchard.face([base,v,u],2)
            orchard.face([u,v,top],0 if j%3 else 1)


def strip(i,x):
    return 29+3.04*i+(.791*sin(x*.43+i*.9)+.41*cos(.71*x-i) if i else 0)


for j in range(7):
    def patch(x,u):
        d=strip(j,x)*(1-u)+strip(j+1,x)*u
        return x+.62*(u+j),d
    for i in range(440):
        x=i*.2-46
        tone=(int((x+22+j*1.35)/4.92)*5+j*2)%6
        for k in range(9):
            v=k/9
            points=[slope(*patch(x+u*.2,v+t/9)) for u,t in [(0,0),(1,0),(1,1),(0,1)]]
            parcels.face(points,tone)
    for i in range(158):
        for k in range(4):
            x,d=patch(i*.51-42.6+.066*k+rand(-.047,.047),.135+k*.236)
            if sin(x*.66+j*1.41)<-.684 or (3.67<x<11.8 and 43<d<49): continue
            olive(slope(x,d)-up*.039,rand(.125,.22))
for d in (30.94,38.16,42.86):
    for i in range(242):
        x=i*.25-30
        if cos(.59*x+.35*d)>.26: continue
        a=d+.56*sin(x*.86)+rand(-.282,.282)
        olive(slope(x,a)-up*.03,rand(.073,.193))
parcels.flush('Farm parcels')
orchard.flush('Olive crowns')

# Whitewashed houses and pantile roofs on the ridge above the groves.
town=Batch([dusty(surface('Cal','fff3dd')),dusty(surface('Pantile','b34f27')),
            dusty(surface('Terracotta','d27d50')),'Dull bronze','Amber'])


def house(x,d,w,h):
    p=slope(x,d)-up*.098
    skew=rand(-.41,.47)
    u=(east*cos(skew)+north*sin(skew))*w*.5
    v=(north*cos(skew)-east*sin(skew))*w*rand(.284,.519)
    e=p+up*h
    roof=e+up*(.181*w)
    for side in (-1,1):
        a,b=p+side*u-v,p+side*u+v
        town.face([a,b,e+side*u+v,roof+side*u,e+side*u-v],0)
        town.face([p+v*side-u,p+v*side+u,e+v*side+u,e+v*side-u],0)
        edge=e+v*side*1.09
        town.face([edge-u*1.061,edge+u*1.061,roof+u*1.061,roof-u*1.061],choose([1,2]))
        q=p+u*side*.486-v*1.031+up*(.59*h)
        town.face([q-u*.124,q+u*.124,q+u*.124+up*.091,q-u*.124+up*.091],4 if rng.random()<.31 else 3)


for j in range(5):
    for i in range(12):
        x=4.69+i*.564+rand(-.152,.13)+.139*j
        d=43.26+j*1.365+rand(-.42,.42)+.33*sin(x)
        if abs(x-8.14)*.14+abs(d-46.71)*.165>rand(.709,1.14): continue
        house(x,d,rand(.366,.713),rand(.223,.432))
town.flush('Pueblo blanco')
belfry=slope(8.13,48.01)
for z,w,h,m in [(.43,.244,.853,'Cal'),(.835,.299,.061,'Limewash'),
                (.992,.218,.267,'Limewash'),(1.141,.313,.065,'Pantile')]:
    box(belfry+up*z,(w,w,h),m,0,-yaw-.427)
for side in (-1,1):
    box(belfry+up*.99+east*.067*side-north*.101,(.059,.078,.182),'Amber',.007)
rod(belfry+up*1.173,belfry+up*1.496,.183,'Pantile',.009,n=4)
rod(belfry+up*1.43,belfry+up*1.612,.012,'Dull bronze',n=5)
for i in range(21):
    p=slope(rand(4.04,11.84),rand(42.12,45.71))-up*.043
    rod(p,p+up*rand(.31,.792),.083,'Arbequina 304033',.014,n=7)

receiver_height = 12.71
receiver_z = datum + receiver_height

# The diffuse aureole belongs to the atmosphere behind the tower. Key its
# brightness separately from the night lights and leave the receiver visible.
def aureole():
    nt=material('Sky gradient').node_tree
    emission=next(n for n in nt.nodes if n.type=='EMISSION')
    sky=emission.inputs[0].links[0].from_socket
    pos=nt.nodes.new('ShaderNodeNewGeometry')
    radius=nt.nodes.new('ShaderNodeVectorMath')
    radius.operation='DISTANCE'
    # Project the receiver onto the sky and measure the halo on the same
    # reference plane as the Android heat shimmer.
    height=receiver_z-aim
    centre=height*cos(camera_pitch)*focus/(distance-height*sin(camera_pitch))
    z=centre+3.76*cos(pitch)+lift
    target=sky_rig.matrix_world @ back(0,z,84)
    radius.inputs[1].default_value=target
    nt.links.new(pos.outputs['Position'],radius.inputs[0])
    projected=nt.nodes.new('ShaderNodeMath')
    projected.operation='DIVIDE'
    projected.inputs[1].default_value=(sky_rig.matrix_world @ back(1,z,84)-target).length
    nt.links.new(radius.outputs['Value'],projected.inputs[0])
    falloff=nt.nodes.new('ShaderNodeMath')
    falloff.operation='POWER'
    falloff.inputs[1].default_value=3.18
    nt.links.new(projected.outputs[0],falloff.inputs[0])
    atten=nt.nodes.new('ShaderNodeMath')
    atten.operation='ADD'
    atten.inputs[1].default_value=.993
    nt.links.new(falloff.outputs[0],atten.inputs[0])
    intensity=nt.nodes.new('ShaderNodeMath')
    intensity.operation='DIVIDE'
    nt.links.new(atten.outputs[0],intensity.inputs[1])
    for f,phase in moments:
        value={'night':0,'dawn':.52,'day':2.9,'evening':5.73,'dusk':.079}[phase]
        key(intensity.inputs[0],'default_value',value,f)
    bloom=nt.nodes.new('ShaderNodeVectorMath')
    bloom.operation='SCALE'
    bloom.inputs[0].default_value=(1,.552,.098)
    nt.links.new(intensity.outputs[0],bloom.inputs['Scale'])
    add=nt.nodes.new('ShaderNodeVectorMath')
    add.operation='ADD'
    nt.links.new(bloom.outputs[0],add.inputs[0])
    nt.links.new(sky,add.inputs[1])
    nt.links.new(add.outputs[0],emission.inputs[0])


aureole()

group('09  •  Solar receiver')
foot = xyz(0,0,datum)
rod(foot-up*.18,foot+up*11.15,.869,'Tower concrete',.632,n=56)
rod(foot-up*.074,foot+up*.72,.916,'Concrete',.895,n=52)
for z,h,r,mat in [(10.97,.166,.72,'Dull bronze'),(11.08,.132,.931,'Steel'),
                  (11.18,.053,.969,'Nickel')]:
    rod(foot+up*z,foot+up*(z+h),r,mat,n=40)
receiver = timed_emitter('Concentrated light','b89560',{
    'night':('ffc486',.017),'dawn':('ffc36d',3.7),'day':('fffad4',10.6),
    'evening':('ffcb5d',15.6),'dusk':('ff7c36',.77)})
turn = .58
a, b = east*cos(turn)-north*sin(turn), north*cos(turn)+east*sin(turn)


def plant(x,d,z,w,l,h,m,edge=.011):
    return box(foot+a*x+b*d+up*z,(w,l,h),m,edge,-yaw-turn)


plant(0,0,receiver_height,1.117,.955,1.901,receiver,.034)
plant(0,0,11.497,1.19,1.018,.52,'Nickel')
plant(0,0,13.72,1.168,1.04,.154,'Dull bronze')
plant(0,0,13.855,.785,.721,.117,'Steel')
rod(foot+up*13.88,foot+up*14.39,.023,'Dull bronze',.014,n=8)
signal=surface('Marker','ff4930',glow=2.21)
rod(foot+up*14.39,foot+up*14.446,.039,signal,n=8)

# Switch rooms, insulated pipework and the thermal store.
plant(-2.31,-1.78,.875,2.44,1.94,1.675,'Limewash',.023)
plant(-2.31,-3.44,.457,2.52,1.41,.894,'Limewash')
plant(-4.028,-1.91,.478,.945,2.28,.944,'Limewash')
plant(2.09,1.884,.489,3.09,1.571,.949,'Limewash')
tanks=[(1.39,-1.59,2.61,.359),(2.21,-.97,1.78,.348),(2.57,-2.07,2.12,.311)]
for s,t,h,r in tanks:
    p = foot+east*s+north*t
    rod(p,p+up*h,r,'Nickel',n=32)
    rod(p+up*h,p+up*(h+.073),r,'Steel',.207,n=28)
    rod(p+up*(h+.074),p+up*(h+.157),.122,'Steel',n=10)

group('07  •  Station apron')
surface('Apron','d1aa79',texture=('8d724f',(6,5,3),.053))
surface('Gate','746454',.43,.52)
surface('Copper tubing','ae7047',.322,.67)
surface('Vitrine','ffbc64',.27,.33,glow=1.37)
rod(foot-up*.236,foot+up*.023,5.78,'Lime dust',n=132)
rod(foot-up*.111,foot+up*.068,4.58,'Apron',n=132)
for az in range(54):
    t=az*pi/27
    u=east*cos(t)+north*sin(t)
    v=east*cos(t+.107)+north*sin(t+.107)
    rod(foot+u*4.532+up*.061,foot+v*4.532+up*.061,.036,'Limewash',n=5)


def conduit(points,r,finish):
    for p,q in zip(points,points[1:]):
        rod(p,q,r,finish,n=9)
    for p in points[1:-1]:
        ball(p,(r*1.04,)*3,finish)


for i,(s,t,h,r) in enumerate(tanks):
    p=foot+east*s+north*t
    for z in (.161,.201,h*.41,h*.725,h-.071):
        rod(p+up*z,p+up*(z+.028),r+.009,'Steel',n=22)
    for v in (-1,1):
        q=p-north*(r+.069)+east*.082*v
        rod(q+up*.089,q+up*(h+.115),.012,'Steel',n=5)
    for k in range(round(h/.118)):
        q=p-north*(r+.075)+up*(.16+.118*k)
        rod(q-east*.088,q+east*.088,.012,'Steel',n=5)
    # Feed and return elbows.
    for k in range(2):
        q=p+east*(.105*k)-north*(r+.22)
        z=h*(.66-.23*k)
        conduit([q+up*.091,q+up*(z-.062),q+north*.064+up*z,
                 q+north*.26+up*z],.029,'Copper tubing' if k else 'Nickel')
        rod(q+up*.504,q+up*.583,.049,'Steel',n=7)
for j in range(3):
    p=foot+east*.48-north*(.947+j*.211)+up*(1.077-j*.26)
    conduit([p+north*.311,p,p+east*.522,p+east*.587-up*.064,
             p+east*.587-up*.687],.049,'Steel')
for t in (-1.13,-1.54):
    for i in range(3):
        plant(-2.92+i*.62,t,1.891,.418,.324,.246,'Steel')
        plant(-2.92+i*.62,t,2.034,.445,.347,.051,'Aluminium')
        plant(-2.92+i*.62,t-.165,1.871,.273,.063,.129,'Slate')
# A single slab reaches down through the walls. Superimposing the finish
# and a second concrete lid caused black roofs in the landscape painting.
for x,y,z,w,l in [(-2.31,-1.78,1.791,2.53,2.02),(-2.31,-3.44,1.025,2.58,1.49),
                  (2.09,1.884,.962,3.15,1.635),(-4.028,-1.91,.959,1.014,2.371)]:
    for s in (-1,1):
        plant(x+s*w*.484,y,z,.084,l,.123,'Limewash')
        plant(x,y+s*l*.475,z,w,.081,.123,'Limewash')
    plant(x,y,z-.081,w,l,.132,'Tower concrete')


def window(x,y,z,side=False):
    def frame(u,v,w,l,h,m):
        if side: plant(x-v,y+u,z,l,w,h,m,.003)
        else: plant(x+u,y+v,z,w,l,h,m,.003)
    frame(0,0,.466,.057,.431,'Gate')
    frame(0,-.033,.393,.027,.338,'Vitrine')
    frame(0,-.057,.023,.019,.339,'Gate')


for i in range(3):
    window(-3.09+i*.735,-4.158,.522)
    window(-3.09+i*.735,-2.759,1.289)
    window(3.652,1.396+i*.493,.506,True)
for j in range(2):
    window(-1.034,-3.789+j*.594,.502,True)
    window(-1.076,-2.364+j*.681,1.29,True)
plant(-4.018,-3.061,.467,.551,.048,.785,'Gate')
plant(-4.013,-3.1,.654,.432,.048,.235,'Blue glass')
plant(-4.017,-3.206,.896,.812,.368,.058,'Steel')

# A warm wash along the shaft keeps the shape legible after sunset.
def wash(pos,target,power,size,tint):
    light=lamp('Station flood',pos,power,size,tint,target)
    light.data.spread=1.231
    for f,phase in moments:
        dim={'night':1.,'dawn':.44,'day':0,'evening':.175,'dusk':.804}[phase]
        key(light.data,'energy',dim*power,f)


for x,d,tint,watts in [(-1.119,-1.53,'ffc580',90),(1.251,-.731,'ffd09a',48)]:
    q=foot+east*x+north*d+up*.596
    wash(q,foot+up*5.84,watts,.323,tint)
    slab(x,d,datum+.389,.243,.268,.121,'Slate')
    slab(x,d,datum+.461,.222,.246,.026,'Amber')
wash(foot-east*.39-north*1.25+up*10.873,foot+up*7.18,24,.417,'f7d0a9')
wash(foot+east*1.18-north*.807+up*10.794,foot+up*6.44,18,.35,'f3b273')
wash(foot+east*1.815-north*3.68+up*.217,foot+east*1.529+up*2.281,21,.311,'ffa96b')
for x,d in [(-4.967,-.91),(4.874,.577),(-2.11,-4.423),(2.9,-3.821)]:
    p=foot+east*x+north*d
    rod(p,p+up*1.517,.021,'Gate',n=8)
    slab(x,d,datum+1.505,.188,.119,.049,'Light')
    slab(x,d,datum+1.543,.209,.139,.043,'Steel')
    wash(p+up*1.463,p*.63+foot*.37,13,.198,'ffbf71')
# Spill from the active panels catches the upper platform and rain hood.
for z,h in [(11.711,11.286),(13.638,13.902)]:
    source=lamp('Receiver rim',foot-north*.987+up*z,18,.311,'ffb74a',foot+up*h)
    for f,phase in moments:
        key(source.data,'energy',{'night':.23,'dawn':5,'day':9,'evening':22,'dusk':2}[phase],f)
# Keep small steelwork out of the projected shell.
for i in range(18):
    v=east*cos(i*pi/9)+north*sin(i*pi/9)
    q=foot+v*.906+up*11.213
    rod(q,q+up*.382,.014,'Dull bronze',n=5)
    for z in (.135,.36):
        t=east*cos((i+1)*pi/9)+north*sin((i+1)*pi/9)
        rod(q+up*z,foot+t*.906+up*(11.213+z),.011,'Dull bronze',n=5)
    if i%2==0:
        rod(foot+v*.68+up*10.68,q-up*.143,.035,'Dull bronze',n=5)
for z in (1.52,2.83,4.14,5.45,6.76,8.07,9.38):
    r = .869 - .237*(z+.18)/11.33
    rod(foot+up*z,foot+up*(z+.019),r+.002,'Concrete',n=60)
for j in range(6):
    z = 2.03+j*1.411
    r = .87-.237*z/11.33
    for i in range(3):
        v = .61+i*.992
        box(foot+r*(east*cos(v)-north*sin(v))+up*z,(.055,.044,.178),
            'Slate',.006,-yaw-v)
for z in (11.801,12.232,12.683,13.132,13.606):
    plant(0,-.48,z,1.116,.014,.014,'Limewash',0)
    plant(.56,0,z,.015,.954,.014,'Limewash',0)
for i in range(8):
    plant(-.55+i*.158,-.481,12.704,.017,.012,1.89,'Limewash',0)
    plant(.561,-.44+i*.126,12.704,.012,.017,1.89,'Limewash',0)

# Reflect the changing cloud bank into the polished facets. The normal of
# each plate shifts the sampled sky, preserving coherent reflections across
# all four silvered panes in a single heliostat.
def silver():
    m=surface('Silvered glass','87858b',.24,.82)
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    geo=nt.nodes.new('ShaderNodeNewGeometry')
    cloud=nt.nodes.new('ShaderNodeTexNoise')
    cloud.inputs['Detail'].default_value=3.2
    cloud.inputs['Scale'].default_value=.138
    cloud.inputs['Roughness'].default_value=.55
    offset=nt.nodes.new('ShaderNodeVectorMath')
    offset.operation='MULTIPLY_ADD'
    offset.inputs[1].default_value=(29,17,19)
    nt.links.new(geo.outputs['Normal'],offset.inputs[0])
    nt.links.new(geo.outputs['Position'],offset.inputs[2])
    nt.links.new(offset.outputs[0],cloud.inputs['Vector'])
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    u,v=ramp.color_ramp.elements
    u.position,v.position=.497,.612
    for f,phase in moments:
        shade,lit,amount={
            'night':('293b73','7caff1',.131),
            'dawn':('93879b','ffb876',.52),
            'day':('3079c0','fffdeb',.931),
            'evening':('354e7c','ffaf69',.957),
            'dusk':('605086','e57d66',.211)
        }[phase]
        key(u,'color',color(shade,amount),f)
        key(v,'color',color(lit,amount),f)
        # The moon hits one arc of parked mirrors squarely. Spread that
        # reflection into a soft band, keeping the sharp daylight glints.
        key(bs.inputs['Roughness'],'default_value',.51 if phase=='night' else .24,f)
    nt.links.new(cloud.outputs['Fac'],ramp.inputs[0])
    nt.links.new(ramp.outputs[0],bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.84
    return m


glint = timed_emitter('Glancing light','adaab4',{
    'night':('566ba2',.015),'dawn':('e6977b',.24),'day':('f4faff',1.22),
    'evening':('ffbd7f',2.963),'dusk':('ffa470',.39)})
edge_glint = timed_emitter('Reflected horizon','968f8b',{
    'night':('576593',.021),'dawn':('d6b290',.37),'day':('b9deff',.64),
    'evening':('ffb275',.841),'dusk':('d36651',.237)})
panels = Batch([silver(),glint,'Steel','Dull bronze','Concrete',edge_glint])


def square(p,u,v,index):
    panels.face([p-u-v,p+u-v,p+u+v,p-u+v],index)


def pier(p,w,h,index):
    u,v,r = east*w*.5,north*w*.5,up*h*.5
    square(p+r,u,v,index)
    square(p-v,u,r,index)
    square(p+u,v,r,index)
    square(p+v,-u,r,index)
    square(p-u,-v,r,index)


def heliostat(x,d,w):
    p = xyz(x,d,ground(x,d))
    pole = p+up*(.578*w)
    # One tracking pose across the five exposures. The mirror normal
    # bisects the sun and receiver directions at each azimuth drive.
    target = (xyz(0,0,receiver_z)-pole).normalized()
    normal = (target+sun_bearing).normalized()
    horizontal = up.cross(normal).normalized()
    vertical = normal.cross(horizontal)
    u = horizontal*(w*.5)
    v = vertical*(w*.336)
    # Four framed facets on one motorised yoke. Combine the distant panes.
    mount = pole+normal*(.072*w)
    square(mount,u,v,3)
    streak = 5.51+.164*d+.46*cos(.68*d)
    aligned = d>5 and abs(x-streak)<rand(-.281,2.6)
    rim = d>0 and abs(x-streak)<3.154+2.18*sin(31*x+d*3.88)
    glass = 1 if aligned else 5 if rim else 0
    if d<8:
        # Leave room for vertex quantisation between the frame and the facets.
        n=normal*(.011*w)
        for i in (-1,1):
            for j in (-1,1):
                square(mount+n+u*.5*i+v*.5*j,u*.488,v*.485,glass)
    else:
        square(mount+normal*(.011*w),u*.963,v*.942,glass)
    if -59 < d < -34 and abs(x)<15:
        box(p+up*.035*w,(.275*w,.223*w,.093*w),'Concrete',w*.005,-yaw-.22)
        rod(p+up*.075*w,pole,.045*w,'Nickel',n=12)
        # Flanged reducer, azimuth drive and the tilting yoke.
        for h,r,t in [(.077,.068,.009),(.228,.052,.014),(.242,.058,.037),
                      (.279,.061,.011),(.311,.067,.012)]:
            rod(p+up*h*w,p+up*(h+t)*w,r*w,'Steel' if h!=.242 else 'Dull bronze',n=12)
        c=p+up*.274*w
        rod(c-horizontal*.081*w,c+horizontal*.096*w,.033*w,'Dull bronze',n=9)
        rod(c+horizontal*.074*w,c+horizontal*.11*w,.039*w,'Nickel',n=9)
        for sign in (-1,1):
            q=mount+horizontal*(sign*.249*w)-vertical*.262*w-normal*(.026*w)
            rod(c+up*.051*w,q,.012*w,'Steel',n=6)
            rod(q,q+vertical*(.444*w),.017*w,'Steel',n=5)
    else:
        pier(p+up*.026*w,.262*w,.074*w,4)
        pier(p+up*.292*w,.074*w,.536*w,3)


group('07  •  Heliostat field')
# Fixed pitch and uniform hardware across the full field. Leave radial
# maintenance lanes between the groups of trackers.
lanes = (-.41,1.35,2.62,4.56)
sun_bearing = xyz(.21,-.95,.24).normalized()
ring_pitch = 3.11
rings = 20
service_ring = 6.76+2.5*ring_pitch
bay = .29
outer_ring = 6.76+10.5*ring_pitch
boundary = 6.76+(rings-.5)*ring_pitch


def on_lane(x,d,width):
    radius = sqrt(x*x+d*d)
    return (min(abs(radius-service_ring),abs(radius-outer_ring))<width
            or any(abs(x*cos(a)+d*sin(a))<width and x*sin(a)>d*cos(a) for a in lanes))


mirror_width = 1.234
for j in range(rings):
    radius = 6.76+ring_pitch*j
    count = round(2*pi*radius/(mirror_width*1.34))
    for i in range(count):
        t = (i+.5*(j%2))*2*pi/count
        x,d = radius*sin(t), -radius*cos(t)
        if d>27 or abs(x)>37: continue
        if on_lane(x,d,1.24): continue
        if j==3 and abs(t-bay)*radius<2.54: continue
        heliostat(x,d,mirror_width)
panels.flush('Heliostats')

# The inspection loop and radial tracks lie flush with the dry ground.
surface('Compacted clay','c39d72',.84,texture=('976b49',(2.4,2.1,1.2),.029))
surface('Limestone fines','d6b788',.79,texture=('a27954',(2.6,2.8,1),.047))


def access_road(length, point):
    n = round(length*5)
    grid_mesh('Service lane',n,4,
              lambda i,j: point(i/n,(j-2)*.247,.015),'Compacted clay')
    for sign in (-1,1):
        grid_mesh('Wheel rut',n,1,
                  lambda i,j: point(i/n,sign*(.191+.103*j),.019),'Limestone fines')


for angle,end in zip(lanes,(109,38,32,38)):
    def lane(t,offset,h):
        radius=5.67+t*(end-5.67)
        x=radius*sin(angle)+offset*cos(angle)
        d=-radius*cos(angle)+offset*sin(angle)
        return xyz(x,d,ground(x,d)+h)
    access_road(end-5.67,lane)


def circuit(t,offset,h,loop=service_ring):
    radius=loop-offset
    x,d=radius*sin(2*pi*t),-radius*cos(2*pi*t)
    return xyz(x,d,ground(x,d)+h+.012)


access_road(2*pi*service_ring,circuit)
# Gravel pull-off in the break in the fourth row.
grid_mesh('Pump bay',27,5,
          lambda i,j: circuit((bay+(i/27-.5)*.309)/(2*pi),-.432-j*.318,.013),
          'Limestone fines')


# A perimeter road links the outer rows to the main radial access lane.
def perimeter(t,offset,h):
    angle = 1.1*(t-.5)
    radius = boundary-offset
    x,d=radius*sin(angle),-radius*cos(angle)
    return xyz(x,d,ground(x,d)+h+.012)


access_road(1.1*boundary,perimeter)
access_road(2*pi*outer_ring,lambda t,w,z: circuit(t,w,z,outer_ring))

# The cleaning tanker runs tangentially along the inspection ring. Its
# folded washing arm clears the mirror rows on either side of the track.
group('11  •  Mirror maintenance')
surface('Pump red','dc4120',.42,.13)
surface('Cistern blue','158cb0',.38,.14)
surface('Cab glass','1a3543',.23,.44)
surface('Tyres','242028',.79)


def tanker(theta):
    x,d = service_ring*sin(theta), -service_ring*cos(theta)
    base = ground(x,d)+.055

    def location(u,v):
        return x+u*cos(theta)-v*sin(theta),d+u*sin(theta)+v*cos(theta)

    def q(u,v,z):
        return xyz(*location(u,v),base+z)

    def panel(u,v,z,w,l,h,m,edge=.008):
        box(q(u,v,z),(w,l,h),m,edge,theta-yaw)

    panel(0,0,.274,2.61,.651,.144,'Tyres')
    panel(-.987,0,.478,.708,.76,.501,'Pump red',.037)
    panel(-.986,0,.771,.679,.741,.341,'Cab glass',.037)
    panel(-.99,0,.958,.728,.787,.084,'Pump red',.022)
    panel(-1.354,0,.412,.049,.43,.233,'Tyres')
    panel(-1.358,0,.297,.088,.795,.077,'Nickel')
    panel(-.975,0,1.041,.117,.396,.071,'Vitrine')
    panel(.364,0,.37,1.83,.832,.088,'Pump red')
    rod(q(-.506,0,.696),q(1.211,0,.696),.329,'Limewash',n=18)
    for u in (-.455,.964):
        rod(q(u,0,.696),q(u+.072,0,.696),.347,'Cistern blue',n=18)
    for side in (-1,1):
        panel(-1.335,side*.292,.457,.04,.136,.084,'Light')
        panel(-.713,side*.359,.784,.107,.046,.337,'Pump red')
        panel(.35,side*.328,.693,1.418,.023,.093,'Cistern blue')
        panel(.003,side*.372,.288,.469,.091,.174,'Steel')
        panel(1.31,side*.29,.271,.059,.166,.091,'Marker')
        for u in (-1.007,.648,1.042):
            h=ground(*location(u,.337*side))-base+.192
            rod(q(u,side*.234,h),q(u,side*.411,h),.174,'Tyres',n=14)
            rod(q(u,side*.411,h),q(u,side*.429,h),.097,'Nickel',n=10)
    rod(q(1.28,0,.368),q(1.28,0,1.158),.063,'Gate',n=7)
    rod(q(1.28,0,1.151),q(-.514,0,1.097),.054,'Pump red',n=6)
    rod(q(-.51,-.452,1.095),q(-.51,.452,1.095),.055,'Steel',n=7)
    wash(q(-1.43,0,.449),q(-2.258,0,0),6.8,.31,'ffdc96')
    wash(q(.67,-.497,1.053),q(.47,-1.202,0),7.9,.323,'ffbc62')
    # A technician in a reflective vest, leaning in at the pump.
    for du in (-.084,.084):
        boot=xyz(*location(.55+du,-1.061),ground(*location(.55+du,-1.061))+.047)
        rod(boot,q(.55+du*.53,-1.032,.337),.054,'Cab glass',n=6)
        rod(q(.55+du*1.37,-1.019,.466),q(.55+du*1.67,-.747,.393),.036,'Gate',n=6)
    rod(q(.55,-1.032,.287),q(.55,-.991,.512),.129,'eeb816',.103,n=8)
    rod(q(.55,-1.021,.353),q(.55,-1.014,.398),.133,'Pearl',n=8)
    ball(q(.55,-.935,.617),(.097,.097,.112),'a36642')
    ball(q(.55,-.923,.687),(.111,.121,.081),'Pearl')


tanker(bay)

# Low amber pools mark the junctions and make the arc of the service
# road legible at night. Keep all the lights below the mirror drives.
def marker(x,d):
    p=xyz(x,d,ground(x,d))
    rod(p-up*.079,p+up*.298,.049,'Gate',n=7)
    rod(p+up*.294,p+up*.393,.061,'Vitrine',n=8)
    rod(p+up*.396,p+up*.433,.064,'Steel',n=8)
    wash(p+up*.323,p,2.83,.32,'ffaf64')


for t in (-1.07,-.79,-.54,-.28,-.067,.51,.73,.97):
    marker((service_ring-.56)*sin(t),-(service_ring-.56)*cos(t))
for t in (lanes[0],lanes[2]):
    for r in (6.71,11.04,17.26,21.46,25.63):
        marker(r*sin(t)+.586*cos(t),-r*cos(t)+.586*sin(t))

group('12  •  Esparto and sage')
dry_palette=[foliage('Esparto '+h,h) for h in ('c4944e','e2b86d','f7d385','a77543',
                                              '475043','656c50','738562','929d83','c2bca0')]
scrub=Batch(dry_palette)
moving=Batch(dry_palette)
shale=Batch(['a57248','b97544','895331','c89866','d9ac73'])


def pebble(p,r):
    z=r*rand(.335,.857)
    tip=p+up*z
    steps=5
    points=[]
    for j in range(steps):
        a=j*2*pi/steps+sin(r*215)
        points.append(p+xyz(cos(a),.79*sin(a),-.32)*r*rand(.71,1.131))
    shade=rng.randrange(len(shale.palette))
    for j,q in enumerate(points):
        shale.face([points[j-1],q,tip],shade)


def esparto(p,h,n,breeze=False):
    blades=moving if breeze else scrub
    az=rand(0,pi*2)
    wind=east*(.07+.119*sin(p.x*.78+p.y*.591))*h
    for i in range(n):
        a=az+i*2.39996
        span=rand(.17,1)
        direction=east*cos(a)+north*sin(a)
        root=p+direction*span*.171*h
        side=(north*cos(a)-east*sin(a))*rand(.013,.029)*min(h*1.33,1)
        reach=rand(.7,1.22)*h*(1.203-.546*span)
        end=root+direction*h*span*.564+up*reach*(1-.53*span)+wind
        arch=root+direction*h*span*.261+up*reach*1.14+wind*.41
        blades.arch(root,arch,end,side,choose([0,0,1,1,1,2,3]))
        if i%7==0 and h>.36:
            ear=end+up*reach*.346
            blades.face([root-side*.27,root+side*.27,ear],3)
            blades.leaf(ear,ear+up*.14*h+direction*.082*h,.024*h,a,2,.027)


def sage(p,h,n):
    for i in range(n):
        az=rand(0,2*pi)
        reach=rand(.05,.99)
        v=xyz(cos(az),sin(az),0)
        u=xyz(-sin(az),cos(az),0)
        tip=p+(up*rand(.71,1.18)*(1-.57*reach)+v*.891*reach)*h
        root=p+v*h*reach*.151
        scrub.face([root-u*.024*h,root+u*.024*h,tip],4)
        for j in range(5):
            q=root.lerp(tip,.309+j*.156)
            end=q+up*.14*h+v*.077*h+u*(.14*h*(-1 if j%2 else 1))
            scrub.leaf(q,end,h*.069,az,choose([4,5,6,7])+(1 if j==4 else 0),.045*h)


# Sparse dry ground between rows. The denser verge bends into the lower
# edge of the portrait, leaving a narrow dry wash between the shrubs.
for i in range(1904):
    x=rand(-24,24)
    d=rand(-60,25)
    if x*x+d*d<31.46 or on_lane(x,d,.75): continue
    h=rand(.081,.218)
    esparto(xyz(x,d,ground(x,d)-.027),h,11)
for i in range(117):
    a=rand(0,2*pi)
    r=rand(4.64,5.38)
    if on_lane(r*cos(a),r*sin(a),.91): continue
    p=foot+r*(east*cos(a)+north*sin(a))+up*.027
    sage(p,rand(.214,.427),23)
for i in range(197):
    t=rand(-1.15,1.15)
    r=service_ring+choose([-1,1])*rand(.719,.954)
    if r>service_ring and abs(t-bay)<.16: continue
    x,d=r*sin(t),-r*cos(t)
    if on_lane(x,d,.631): continue
    p=xyz(x,d,ground(x,d)-.039)
    if i%4==0: sage(p,rand(.21,.35),14)
    else: esparto(p,rand(.23,.43),23)
for i in range(1852):
    x,d=rand(-17,17),rand(-78,-22)
    if not on_lane(x,d,.61):
        pebble(xyz(x,d,ground(x,d)-.014),rand(.026,.103))
for i in range(1840):
    x=rand(-21,21)
    d=verge(x)-rand(-.46,35)
    if on_lane(x,d,.87): continue
    p=xyz(x,d,ground(x,d)-.041)
    if i%6==0: sage(p,rand(.227,.532),47)
    else: esparto(p,rand(.19,.458),52,i%9==0)
for i in range(130):
    x,d=rand(-18,14),rand(-57,-19)
    for j in range(3):
        a,b=x+rand(-.425,.425),d+rand(-.461,.461)
        if on_lane(a,b,.82): continue
        p=xyz(a,b,ground(a,b)-.023)
        esparto(p,rand(.128,.257),24,j==1 and i%3==0)
for i in range(97):
    x=rand(6.42,18)*choose([-1,1])
    d=rand(22.3,28.8)
    if x*x+d*d > 29*29 and not on_lane(x,d,.8):
        sage(xyz(x,d,ground(x,d)-.033),rand(.13,.34),22)
shale.flush('Shale chips')
scrub.flush('Dry thyme')
moving.flush('Wind • Esparto grass')

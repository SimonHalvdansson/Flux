"""Alicante • the castle, Explanada and leisure harbour.

The quays use local coordinates u along the paseo and v inland. The
rock, terraced fortifications and skyline sit in camera-axis metres.
"""
from math import atan2, hypot, radians
from mathutils.bvhtree import BVHTree
from mathutils.noise import noise
from random import Random
from city_districts import District
from civic import arch, archivolt, frieze, lathe, rings, saloon, strollers
from hillside import aim_camera, color, foliage, key, lighting, moments

incline=11.714
distance=246.733
eye=xyz(0,-distance*cos(radians(incline)),5.217+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=367)
port=(.167,1.611)
axis=radians(-28.67)
quay=.472


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(u,v,z=0):
    return *move(*port,axis,u,v),quay+z


def street(x,d):
    return move(0,0,-axis,x-port[0],d-port[1])


def draw(p,name,u=0,v=0,z=0,a=0):
    return p.draw(name,*site(u,v,z),axis+a)


def panel(p,x,y,z,w,L,h,m):
    p.block(x,y,z+h*.5,w,L,h,m)


def rail(p,x,y,z,X,Y,Z,r,m,n=5):
    p.tube((x,y,z),(X,Y,Z),r,m,n=n)


def pane(p,x,y,z,w,h,m):
    p.add([(x+u,y,z+v) for u,v in [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]],[(0,1,2,3)],m)


def oval(p,x,y,z,w,d,h,m,n=10):
    lathe(p,x,y,[(z+h*t,r*w) for t,r in [(-1,.114),(-.742,.707),
          (-.317,.941),(.231,.977),(.767,.633),(.992,.129)]],m,n,stretch=d/w)


def ease(t):
    s=min(1,max(0,t))
    return s*s*(3-2*s)


def bond(name,light,dark,w,h,stone=True):
    m=city_bond(surface(name,light,.733,texture=(dark,(1.713,2.367,2.193),.022)),stone)
    brick=next(n for n in m.node_tree.nodes if n.type=='TEX_BRICK')
    brick.inputs['Brick Width'].default_value=w
    brick.inputs['Row Height'].default_value=h
    brick.inputs['Mortar Size'].default_value=h*.042
    return m


surface('Pale stone','f4e9d0',.718,texture=('c0b09e',(.773,1.812,.723),.017))
surface('Lime','fff8df',.691,texture=('dfd3bb',(.831,.922,1.761),.019))
surface('Carved stone','e1d1b2',.671,texture=('a68f74',(1.313,.917,1.273),.026))
surface('Paving','cebdb0',.731,texture=('aa8762',(2.821,2.514,1.612),.017))
surface('Lead','426477',.521,.573,('233340',(.589,.911,.673),.013))
surface('Seams','7996a4',.411,.463,('476574',(.571,.723,.614),.014))
surface('Leaf gold','fada78',.342,.573,('bf7715',(.843,.758,1.172),.009),glow=.137)
surface('Old copper','62847d',.418,.371,('304d4e',(.783,.724,1.417),.016))
surface('Dark bronze','584840',.433,.51,('302323',(.819,1.316,.934),.013))
surface('Wrought iron','46474d',.417,.677,('171b23',(.873,.661,1.337),.011))
surface('Teak','8f5034',.716,texture=('592d21',(2.616,4.619,.373),.016))
surface('Oak','533427',.731,texture=('2a2024',(2.177,3.768,.476),.017))
surface('Lime frame','f7f1d8',.683,texture=('cbb593',(.651,.791,.573),.019))
surface('Lantern','ffe291',.337,glow=3.418)
surface('Warm glass','f9a845',.34,.194,('a55524',(.782,1.743,.415),.012),glow=1.641)
surface('Gallery glass','35465a',.461,.193,('1e2232',(.423,.673,1.171),.008))
surface('Embrasure','453336',.745,texture=('271e29',(2.114,1.243,.433),.019))
surface('Linen','fffbec',.737,texture=('d9caa3',(1.643,.697,.837),.027))
surface('Ivory','fff9ed',.611,texture=('e7d8cb',(.618,1.451,1.611),.018))
surface('Cornice','fff1d4',.631,texture=('d9be9b',(.716,1.328,.914),.029))
surface('Sandstone','fad4a1',.746,texture=('bd845a',(.763,.991,1.743),.025))
surface('Scree','bfa989',.787,texture=('7c604e',(1.441,2.663,1.284),.044))
surface('Caliche','d5b18d',.762,texture=('92705e',(.823,1.172,2.417),.06))
surface('Marl','b18f77',.811,texture=('695550',(.713,.946,2.931),.061))
surface('Calcarenite','f8d9aa',.783,texture=('bb895b',(1.215,1.693,3.813),.047))
surface('Scrub','869044',.801,texture=('4e552f',(.981,2.315,1.174),.052))
surface('Dust','e5c28e',.816,texture=('b38c6b',(2.611,2.837,.871),.031))
surface('Pantile','cf6741',.731,texture=('9d4825',(3.622,1.77,4.1),.024))
surface('Ridge tile','ee8558',.717,texture=('c54e29',(1.443,.783,1.375),.019))
bond('Ashlar','f6d39f','bc895f',.461,.233)
bond('Golden ashlar','e6b370','a16941',.427,.215)
bond('Coursed stone','d7b187','986c50',.346,.171)
bond('Fort parapet','eec58d','b97645',.316,.154)
bond('Pale paving','e9d9c1','bfa383',.741,.436)


group('09  •  Puerto de Alicante')
nt=material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value=.024
water_shader=nt.nodes['Principled BSDF']
water_shader.inputs['Roughness'].default_value=.106
ramp=water_shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color=color('124156')
ramp.elements[1].color=color('378897')


def shore(x):
    return port[1]+(x-port[0])*sin(axis)/cos(axis)


def pavement(i,j):
    x=(i-62)*.971
    start=shore(x)
    d=start+j/83*(39.771-start)
    return xyz(x,d,quay-.083*max(0,d-28.81)**1.576)


def waves(i,j):
    x=(i-191)*.313
    d=-119.714+j/484*(shore(x)+119.953)
    phase=.741*sin(.631*x+.281*d)+.649*cos(.671*x-1.412*d)
    h=.012*cos(.447*x+2.176*d+phase)+.009*sin(1.183*x-2.912*d+1.121*phase)
    h+=.006*sin(3.273*x+5.139*d+.713*sin(1.216*x))+.002*sin(9.61*d-2.11*x)
    return xyz(x,d,h)


grid_mesh('Bank',124,83,pavement,'Paving')
grid_mesh('Puerto • ripples',382,484,waves,'Fjord')
p=city_parts()
panel(p,0,.126,-.798,126,.392,.713,'Coursed stone')
panel(p,0,.031,-.126,126,.321,.126,'Cornice')
panel(p,0,-.067,-.424,126,.109,.066,'Sandstone')
draw(p,'Puerto • waterline')


group('10  •  El Benacantil')
# Pale sandstone and marl. Rock pushes through the scree in spurs
# that dip towards the sea. Leave a flat strip for the Explanada.
def terrain(x,d):
    u=x-4.314
    v=d-20.241+.143*u
    r=hypot(u/(17.417 if u<0 else 15.463),v/(8.114 if v<0 else 11.306))
    k=1-ease((r-.144)/.978)
    t=ease((street(x,d)[1]-10.7)/2.337)
    breaks=noise(Vector((.63*x,.84*d,1.273)))*.251+.311*sin(x*.913-d*.771)
    breaks+=.163*cos(2.813*x+1.41*d)+.461*noise(Vector((1.139*x,1.671*d,9.397)))
    return .418+t*(k*8.117+(4*k*(1-k))**.66*breaks)


def mountain(i,j):
    x,d=-16.513+i*.243,9.673+j*.251
    drop=.74*max(0,1.367-street(x,d)[1])+.563*max(0,d-28.33)
    return xyz(x,d,terrain(x,d)-drop)


grid_mesh('Castle hill',164,98,mountain,'Scree')
quarry=Random(6784)


def ledge(p,x,d,z,w,L,h,a,m):
    # Raised beds of limestone with an undercut lower edge, and
    # a common southwest dip broken up by near-vertical joints.
    n=quarry.choice((6,7))
    outline=[(w*cos(i*2*pi/n)*quarry.uniform(.756,1.171),
              L*sin(i*2*pi/n)*quarry.uniform(.821,1.221)) for i in range(n)]
    lean=quarry.uniform(.103,.477)
    rows=[]
    for r,t in ((.893,-.961),(1.,.117),(.653,.74),(.316,.91)):
        row=[]
        for u,v in outline:
            k=r*quarry.uniform(.851,1.109)
            X,D=move(x,d,a,u*k+lean*t*w,v*k+t*L*.396)
            H=z+h*(t+.116*v/L+.104*u/w+quarry.uniform(-.072,.081))
            row.append((X,D,H))
        rows.append(row)
    rings(p,rows,m)


p=city_parts()
rock=['Caliche','Marl','Caliche','Scree','Calcarenite','Calcarenite']
for i in range(431):
    x=quarry.uniform(-11.5,18.177)
    d=quarry.uniform(11.913,22.417)
    z=terrain(x,d)
    if not 1.061<z<6.681 or street(x,d)[1]<11.717:
        continue
    h=quarry.uniform(.226,1.053)*(.874+.161*sin(x*3.326+d))
    ledge(p,x,d,z-.116,.137+h*.531,h*.647,h,.611+.637*cos(x*.63),quarry.choice(rock))
# Ragged vertical buttresses beneath the lookout. The brow and
# projecting ledges of the Cara del Moro have a steeper seaward face.
for x,d,z,w,L,h,m in [
        (-2.13,16.786,3.137,1.426,1.423,1.915,'Marl'),
        (-.314,16.637,4.112,1.637,1.157,1.833,'Caliche'),
        (.413,15.881,3.274,1.144,1.211,2.116,'Calcarenite'),
        (1.137,16.117,4.846,1.097,1.148,1.311,'Marl'),
        (1.713,16.076,4.831,1.537,1.06,1.55,'Scree'),
        (2.392,15.671,4.037,1.091,.873,1.173,'Caliche'),
        (3.387,15.517,4.157,1.429,1.234,2.731,'Calcarenite'),
        (4.877,15.181,4.637,1.814,1.613,2.831,'Marl'),
        (4.283,14.841,5.394,1.247,1.023,1.661,'Caliche'),
        (5.318,14.671,4.892,1.866,.986,.733,'Calcarenite'),
        (6.043,15.243,6.066,1.63,1.564,1.114,'Caliche'),
        (6.65,14.37,3.717,1.527,.94,1.948,'Marl'),
        (6.113,14.117,2.698,1.476,.924,1.177,'Calcarenite'),
        (6.121,14.657,5.853,.968,1.248,1.127,'Calcarenite'),
        (7.971,15.133,4.139,1.971,1.134,1.68,'Scree'),
        (8.693,14.621,3.361,.697,1.164,1.072,'Calcarenite'),
        (9.838,15.174,3.811,1.337,1.067,1.791,'Caliche'),
        (11.471,15.55,4.677,1.418,1.431,1.349,'Marl'),
        (12.717,15.113,3.311,1.473,1.621,1.016,'Calcarenite')]:
    ledge(p,x,d,z,w,L,h,quarry.uniform(-.417,.411),m)
for _ in range(127):
    x=quarry.uniform(-3.471,12.727)
    d=quarry.uniform(13.11,16.213)
    z=terrain(x,d)
    if z<1.714:
        continue
    k=quarry.uniform(.244,.918)
    ledge(p,x,d,z+.218,k,k*.767,k*quarry.uniform(.431,1.391),-.734,quarry.choice(rock))

# A narrow spur of pale calcarenite crossing the vertical joint in
# the ochre marl. The foot is wedged into the lower bed.
spur=[]
for u,v,z,w,L in [(4.82,13.84,4.363,.213,.267),(4.913,13.733,4.977,.427,.441),
                   (4.985,14.173,5.864,.352,.493),(5.091,14.534,6.238,.158,.196)]:
    spur.append([(u+w*x,v+L*y,z+t) for x,y,t in [
        (-.917,-.383,-.107),(-.461,-1.,-.024),(.552,-.864,-.081),
        (1.086,.231,.117),(.319,1.028,.061),(-.816,.718,.047)]])
# Split the twisted faces before baking. These triangles describe
# the same illuminated edge in Cycles and in the handheld mesh.
faces=[]
for start in range(0,18,6):
    for j in range(6):
        a,b=start+j,start+(j+1)%6
        faces.extend(((a,b,b+6),(a,b+6,a+6)))
faces.extend((tuple(reversed(range(6))),tuple(range(18,24))))
p.add([v for row in spur for v in row],faces,'Calcarenite')
p.draw('Benacantil • strata',0,0,0)
rock_surface=BVHTree.FromPolygons(p.vs,p.fs)


group('11  •  Castillo de Santa Bárbara')
# The upper enclosure, parade ground and outworks are independent
# terraces. Their parapets follow the returns in plan so that the
# angled bastions frame the hill from the marina as well as the beach.
mason=Random(9946)
bastions=[]


def fort(label,points,h,wall,slots=2,top=.293):
    p=city_parts()
    n=len(points)
    normals=[]
    for i,(x,d) in enumerate(points):
        X,D=points[(i+1)%n]
        length=hypot(X-x,D-d)
        normals.append(((D-d)/length,(x-X)/length))
    offsets=[]
    for i,(u,v) in enumerate(normals):
        a,b=normals[i-1]
        k=1/max(.41,1+a*u+b*v)
        offsets.append(((a+u)*k,(b+v)*k))

    def edge(i,s,r):
        (x,d),(a,b)=points[i],offsets[i]
        (X,D),(A,B)=points[(i+1)%n],offsets[(i+1)%n]
        return x+(X-x)*s+r*(a+(A-a)*s),d+(D-d)*s+r*(b+(B-b)*s)

    rings(p,[[(*edge(i,0,w),z) for i in range(n)] for z,w in
             [(.063,.128*(h-.061)),(h-.211,.053),(h,.012)]],wall)
    p.add([(*points[i],h+.013) for i in range(n)],[tuple(range(n))],'Dust')
    for i,(x,d) in enumerate(points):
        X,D=points[(i+1)%n]
        L=hypot(X-x,D-d)
        a,b=normals[i]

        def strip(u,v,z,Z,t,T,m,back=-.136):
            rings(p,[[(*edge(i,s,r),H) for s,r in [(u,j),(v,j),(v,back),(u,back)]]
                     for H,j in [(z,t),(Z,T)]],m)

        strip(0,1,h-.119,h+.047,.083,.094,'Sandstone')
        strip(0,1,h+.033,h+.14,.038,.023,'Fort parapet',-.206)
        if b>.376:
            strip(0,1,h+.111,h+top,.027,.027,'Fort parapet')
            continue
        # Embrasures are cut through to the walk. Closely spaced
        # interruptions occur only at the lookout on the summit.
        count=max(1,round(L/slots))
        for j in range(count):
            u,v=j/count,(j+1)/count
            t=.213/count if L/count>.516 else 0
            strip(u+t*.5,v-t*.5,h+.121,h+top,.041,.026,'Fort parapet',-.206)
            strip(u+t*.5,v-t*.5,h+top-.034,h+top+.032,.057,.051,'Sandstone',-.223)
        for j in range(round(L*1.551)):
            t=mason.uniform(.11,.893)
            z=h-mason.uniform(.261,1.484)
            gap=min(.31/L,.176)
            width=.076+.116*(h-z)
            strip(t-gap*.5,t+gap*.5,z,z+mason.uniform(.047,.117),
                  width,width-.024,mason.choice(['Ashlar','Golden ashlar','Coursed stone']))
        if L>1.573:
            for j in range(round(L*.73)):
                t=(j+.369)/round(L*.73)
                z=h-mason.uniform(.41,.646)
                w=.062/L
                strip(t-w*.5,t+w*.5,z,z+.137,.083+.121*(h-z),.064+.121*(h-z),'Embrasure')
    p.draw('Santa Bárbara • '+label,0,0,0)
    bastions.append(BVHTree.FromPolygons(p.vs,p.fs))


fort('La Torreta',[(.287,19.312),(1.714,17.921),(2.377,17.169),(4.823,16.771),
    (6.441,17.071),(7.602,17.476),(8.44,19.617),(7.137,21.671),
    (4.639,22.704),(1.264,22.22),(-.276,21.518)],8.811,'Ashlar',1.016,.336)
fort('Baluarte de Santa Ana',[(7.239,18.913),(8.76,16.917),(9.777,16.663),
    (11.172,17.272),(11.109,19.176),(9.563,21.316),(7.83,21.066)],
    7.893,'Coursed stone',1.74)
fort('Baluarte de la Mina',[(10.832,17.842),(11.017,16.362),(12.917,15.816),
    (14.29,16.749),(13.854,18.447),(12.434,19.87),(10.72,20.283)],6.384,'Golden ashlar',2.14)
fort('Bon Repós',[(13.578,16.438),(14.129,14.661),(15.437,14.354),
    (17.421,15.34),(16.633,17.841),(15.606,18.313),(13.724,17.924)],4.328,'Coursed stone',1.54)
fort('Patio de Armas',[(-5.317,20.469),(-3.341,18.728),(-.163,17.941),
    (1.737,17.981),(1.17,21.331),(-.916,23.961),(-4.551,23.716)],7.213,'Golden ashlar',2.14)
fort('Baluarte de la Reina',[(-8.729,21.312),(-6.913,19.816),(-5.867,19.31),
    (-4.78,19.467),(-4.363,22.677),(-6.597,23.882),(-8.131,23.247)],5.315,'Ashlar',1.047)
fort('Muralla de Poniente',[(-12.418,23.262),(-11.941,22.131),(-9.212,20.891),
    (-7.453,20.482),(-7.483,21.91),(-10.944,23.217)],3.337,'Coursed stone',1.216,.257)


def watch(x,d,z,w,L,h,a,m,slits=3):
    p=city_parts()
    frieze(p,0,0,[(0,w+.221,L+.226),(.857*h,w,L),(h,w,L)],m)
    panel(p,0,0,h-.161,w+.111,L+.114,.064,'Sandstone')
    panel(p,0,0,h-.031,w+.049,L+.049,.067,'Carved stone')
    for i in range(slits):
        u=w*((i+.5)/slits-.5)
        arch(p,u,-L*.5-.079,h-.556,.117,.244,.079,'Embrasure',5)
        panel(p,u,-L*.5-.072,h-.578,.187,.151,.04,'Pale stone')
    p.draw('Santa Bárbara • garita',x,d,z,a)


watch(2.059,17.966,7.39,1.271,1.216,2.238,-.211,'Golden ashlar')
watch(6.733,17.633,7.818,1.317,.936,1.462,.344,'Ashlar',2)
watch(4.976,19.647,8.793,2.762,1.177,.883,-.113,'Ashlar',5)
watch(-1.743,19.387,6.987,1.717,.976,1.003,-.233,'Coursed stone',3)
watch(-5.767,19.994,4.212,1.361,1.125,1.763,-.414,'Golden ashlar',2)
watch(10.441,17.921,6.713,1.048,1.044,1.647,.397,'Golden ashlar',2)
watch(13.103,16.444,4.173,1.046,.94,2.677,.189,'Ashlar',2)


# Four equal-height bands give the central gold stripe twice the red.
p=city_parts()
flag=(3.253,18.814,10.513)
p.vertical(0,0,-1.846,.074,.024,'Lime',.014,n=6)
p.vertical(0,0,.067,.149,.029,'Leaf gold',.016,n=6)
p.draw('Santa Bárbara • mástil',*flag)
p=city_parts()
for i in range(18):
    for j in range(12):
        def cloth(a,b):
            u,v=a/18,b/12
            bend=sin(8.331*u+.937*v)+.214*sin(16.618*u-.647*v)
            return .937*u,.113*u*bend,-.612*(v+u*(.071+.047*bend))
        p.add([cloth(i+u,j+v) for u,v in ((0,0),(0,1),(1,1),(1,0))],
              [(0,1,2,3)],'e9292c' if j<3 or j>8 else 'ffcb25')
p.draw('Santa Bárbara • bandera',*flag,.221)['breeze']=1.



group('12  •  Serres alacantines')
def haze(tone,opacity):
    m=surface('Levante '+tone,tone,.86)
    nt=m.node_tree
    shader=nt.nodes['Principled BSDF']
    shader.inputs['Specular IOR Level'].default_value=.124
    tint=nt.nodes.new('ShaderNodeEmission')
    tones=dict(dawn='dbb2c8',day='99b9df',evening='9a93a4',dusk='925f78',night='25355a')
    for frame,phase in moments:
        key(tint.inputs[0],'default_value',color(tones[phase]),frame)
    mix=nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=opacity
    nt.links.new(shader.outputs[0],mix.inputs[1])
    nt.links.new(tint.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    return m


hills=Random(8629)
for j,(d0,z0,m) in enumerate([(62.417,-2.026,haze('717999',.722)),(53.422,-1.624,haze('876d6e',.597))]):
    jitter=[hills.uniform(-.051,.057) for i in range(961)]

    def horizon(i,k):
        x=(i-480)*.169
        d=d0+(k-11)*.483
        a=x+.174*(k-11)*cos(.367*x+.115*k)
        h=z0+1.027*cos(.277*a+1.613*j)+.797*sin(.153*a+.734*j)
        h+=.273*sin(.727*a+j)+.143*cos(1.473*a+3.141*j)+jitter[i]*exp(-.261*(k-11)**2)
        h+=2.317*exp(-((x+18.113)/10.263)**2)+1.917*exp(-((x-26.611)/11.711)**2)
        h-=1.143*exp(-((x-2.123)/8.419)**2)
        h+=.726*noise(Vector((.392*a,.477*d,.862)))+.294*noise(Vector((.996*a,.598*d,6.748)))
        return xyz(x,d,h-.053*(k-11)**2)

    grid_mesh('Wooded ridge • Serra d’Aitana',960,15,horizon,m)

group('13  •  Puertas y adarves')


def sentry(x,d,z,r):
    p=city_parts()
    lathe(p,0,0,[(-.913*r,.327*r),(-.139*r,1.129*r),(.09*r,1.144*r),
          (.172*r,r),(1.674*r,r),(1.713*r,1.134*r),(1.92*r,1.123*r)],'Ashlar',8)
    lathe(p,0,0,[(1.902*r,1.171*r),(2.461*r,.379*r),(2.549*r,.117*r)],'Golden ashlar',8)
    oval(p,0,0,2.639*r,.136*r,.136*r,.186*r,'Pale stone',6)
    pane(p,0,-1.013*r,.697*r,.206*r,.594*r,'Embrasure')
    p.draw('Fortaleza • vigía',x,d,z)


for x,d,z,r in [(1.747,17.883,8.918,.213),(7.557,17.494,8.872,.24),
                (10.976,17.217,7.918,.232),(13.989,16.663,6.387,.207),
                (15.388,14.361,4.337,.183),(-3.247,18.763,7.223,.24),
                (-8.711,21.373,5.367,.203),(-11.782,22.169,3.361,.217)]:
    sentry(x,d,z,r)


def gateway(x,d,z,w,h,a):
    p=city_parts()
    frieze(p,0,0,[(-h*.83,w*1.377,h),(.071,w*1.114,h*.871),
           (h,w*.997,h*.674)],'Golden ashlar')
    panel(p,0,-.023,h-.136,w*1.124,h*.747,.137,'Ashlar')
    arch(p,0,-h*.45,.061,.594*w,.773*h,.244*h,'Oak',9)
    archivolt(p,0,-h*.517,.061+.529*h,.301*w,.253*h,.099*w,h*.217,'Sandstone',9)
    panel(p,0,-h*.46,.162+.728*h,.149*w,.171*h,.162*h,'Pale stone')
    for s in (-1,1):
        panel(p,s*.347*w,-h*.461,.056,.087*w,.096*h,.553*h,'Ashlar')
    p.draw('Fortaleza • puerta',x,d,z,a)


gateway(-3.886,18.841,5.693,1.436,1.467,-.537)
gateway(9.304,16.682,6.686,.926,1.147,-.191)
gateway(14.879,14.621,3.533,.719,.773,-.121)
p=city_parts()
for x,d,z,w,L in [(-1.291,20.181,7.195,2.416,1.16),(-6.671,21.792,5.307,1.564,.613),
                  (4.187,21.331,8.739,1.948,.961),(9.797,19.131,7.778,1.641,.828)]:
    panel(p,x,d,z,w,L,.497,'Ashlar')
    frieze(p,x,d,[(z+.491,w+.134,L+.14),(z+.772,w-.33,.073)],'Pantile')
    panel(p,x,d,z+.753,w-.283,.137,.081,'Ridge tile')
    for i in (-1,0,1):
        arch(p,x+i*.271*w,d-.5*L-.017,z+.044,.176,.313,.083,'honey' if i==1 else 'Teak',5)
p.draw('Castillo • cubiertas',0,0,0)


# The western wall climbs from the streets to the old parade ground.
p=city_parts()
west=[(-14.931,22.294,1.164),(-12.934,21.842,1.814),(-11.873,22.112,2.748),
      (-10.318,21.124,3.343),(-9.718,20.493,3.639),(-8.417,20.947,4.557)]
for i,((x,d,z),(X,D,Z)) in enumerate(zip(west,west[1:])):
    length=hypot(X-x,D-d)
    n=max(2,round(length/.246))
    a=atan2(D-d,X-x)
    for j in range(n):
        height=z+(Z-z)*j/n
        for k in range(2):
            cap=(height+.227 if j%2==0 else height+.113)
            bottom,top=(.217,height) if k==0 else (height,cap)
            rings(p,[[(*move(x,d,a,(j+u)*length/n,v*r),h)
                  for u,v in [(0,-1),(1,-1),(1,1),(0,1)]] for h,r in
                  [(bottom,.246 if k==0 else .183),(top,.193 if k==0 else .142)]],
                  'Coursed stone' if k==0 else 'Ashlar')
    if i%2==0:
        p.vertical(x,d,.226,z+.379,.456,'Golden ashlar',.347,n=10)
        p.vertical(x,d,z+.316,z+.437,.384,'Sandstone',n=10)
p.draw('Castillo • lienzo oeste',0,0,0)


group('14  •  Paseo de la Explanada')
surface('Rojo Alicante','df7a65',.661,texture=('a64335',(6.173,7.461,3.217),.008))
surface('Negro Marquina','455164',.641,texture=('212534',(6.627,7.649,2.617),.011))
surface('Crema Marfil','fff1d7',.634,texture=('d1baa4',(7.712,6.811,3.514),.009))
surface('Carriageway','9a9391',.761,texture=('606064',(4.316,2.714,.419),.013))
surface('Garden','68853d',.797,texture=('3d552f',(3.427,4.713,.479),.022))
surface('Fuente','6bcbdd',.312,.26,('227b97',(4.331,3.274,.173),.019),glow=.427)
surface('Spray','ddfcff',.268,.147,glow=.691)
p=city_parts()


def patch(p,x,y,z,w,L,m):
    p.add([(x+s*.5*w,y+t*.5*L,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],m)


patch(p,0,.56,.007,116,1.061,'Pale paving')
patch(p,0,1.71,.01,116,1.276,'Carriageway')
for y in (1.096,2.324):
    patch(p,0,y,.017,116,.062,'Lime')
for i in range(-44,44):
    patch(p,1.294*i,1.71,.017,.544,.039,'Cornice')
patch(p,0,4.717,.018,116,4.713,'Pale paving')
# Inlaid red, ivory and dark marble in sinuous transverse courses.
# Each ribbon shares its exact boundary with its neighbour.
patterns=('Negro Marquina','Crema Marfil','Rojo Alicante','Crema Marfil')
for i in range(186):
    a=-1.497-.297*i
    for j in range(39):
        def edge(k):
            y=k/39
            shift=.154*sin(y*5.946*pi+.131)
            return (a+shift,2.396+4.627*y,.023)
        u,v,z=edge(j)
        U,V,Z=edge(j+1)
        p.add([(u-.297,v,z),(u,v,z),(U,V,Z),(U-.297,V,Z)],[(0,1,2,3)],patterns[i%4])
for y in (2.582,3.207,6.211,6.872):
    for i in range(23):
        x=-3.071-2.247*i
        patch(p,x,y,.026,1.721,.343,'Cornice')
        patch(p,x,y,.031,1.671,.291,'Garden')
for u in (-2.637,5.718,14.844,25.322,-17.641,-32.381):
    for i in range(6):
        patch(p,u,1.217+.201*i,.021,.537,.107,'Ivory')
draw(p,'Marble tiles • Explanada de España')


# The circular water jets in the smaller of the two planted islands.
p=city_parts()
lathe(p,0,0,[(.022,1.689),(.063,1.689),(.067,1.631),(.086,1.631)],'Garden',32)
lathe(p,0,0,[(.062,1.294),(.143,1.311),(.172,1.317),(.172,1.202),
      (.117,1.171)],'Lime',32)
p.vertical(0,0,.108,.133,1.173,'Fuente',n=32)
p.vertical(0,0,.122,.334,.241,'Pale stone',.199,n=14)
for i in range(16):
    a=i*pi/8
    x,y=cos(a),sin(a)
    for j in range(6):
        def jet(u):
            r=.922-.547*u
            return x*r,y*r,.136+1.571*u*(1-u)
        p.tube(jet(j/6),jet((j+1)/6),.013,'Spray',n=4)
    p.vertical(1.473*x,1.473*y,.081,.178,.127,'Scrub',.084,n=6)
for i in range(9):
    a=i*pi*2/9
    height=.811+.121*sin(i*17.24)
    p.tube((.084*cos(a),.084*sin(a),.273),(.116*cos(a),.116*sin(a),height),
           .027,'Fuente',.017,n=5)
    oval(p,.116*cos(a),.116*sin(a),height,.04,.04,.067,'Spray',6)
draw(p,'Puerta del Mar • fuente',1.376,5.816)


group('15  •  Casa Carbonell')
surface('French slate','405270',.473,.384,('293046',(.672,.831,.439),.014))
surface('Limestone','fff4e7',.698,texture=('d5b9a3',(.876,1.736,1.114),.017))
surface('Steel glass','6d8999',.276,.41,('23374e',(1.769,2.843,.873),.009))
surface('Salmon','ffb594',.689,texture=('d37b63',(.393,.613,.811),.024))
surface('Mandarin','f9995e',.713,texture=('c55233',(.633,.581,.677),.019))
surface('Ochre','ffc568',.742,texture=('d27f33',(.557,.661,.714),.019))
surface('Turrón','ffe5b6',.732,texture=('cd9867',(.719,.671,.615),.019))
surface('Lemon','ffdc91',.717,texture=('daaa57',(.729,.683,.616),.018))
surface('Blue wash','9aceec',.726,texture=('5d91b7',(.517,.623,.72),.017))
surface('Rose','e68872',.716,texture=('bf5037',(.561,.478,.717),.023))
surface('Sea green','68af9f',.736,texture=('367769',(.516,.644,.731),.019))
surface('Red cloth','db5241',.717,texture=('a32a28',(.613,.851,1.767),.022))
surface('Teal','2c7a81',.695,texture=('1b4851',(.731,.521,1.843),.026))
glass=['smoke','smoke','Steel glass','Gallery glass','curtain','honey','amber','cool']
window_rng=Random(7288)
house=(-8.253,7.384)


def casement(p,x,y,z,w,h,m='Ivory',arched=False,shutters=None):
    lights=window_rng.choice(glass)
    if arched:
        arch(p,x,y-.019,z-.031,w+.079,h+.087,.131,m,7)
        arch(p,x,y-.031,z,w,h,.121,lights,7)
    else:
        pane(p,x,y-.017,z-.036,w+.083,h+.072,m)
        pane(p,x,y-.029,z,w,h,lights)
    if shutters:
        for s in (-1,1):
            pane(p,x+s*(w*.71+.04),y-.031,z,w*.393,h,shutters)
    pane(p,x,y-.037,z,.019,h,'Lime frame')
    pane(p,x,y-.039,z+.694*h,w,.022,'Lime frame')
    panel(p,x,y-.043,z-.041,w+.124,.091,.043,m)


def balcony(p,x,y,z,w,stone=False,full=True):
    m='Pale stone' if stone else 'Wrought iron'
    panel(p,x,y-.068,z-.076,w+.041,.236,.073,'Cornice')
    panel(p,x,y-.168,z+.143,w+.017,.037,.024,m)
    if not full:
        panel(p,x,y-.168,z+.041,w,.026,.034,m)
    n=max(2,round(w/(.087 if full else .147)))
    for i in range(n+1):
        u=x+w*(i/n-.5)
        panel(p,u,y-.168,z-.007,.036 if stone else .018,.026,.151,m)
    for s in (-1,1):
        panel(p,x+s*w*.5,y-.091,z+.137,.031,.173,.029,m)


def awning(p,x,y,z,w,m,count):
    for i in range(count):
        u=x+w*(i/count-.5)
        v=u+w/count
        p.add([(u,y,z),(v,y,z),(v,y-.394,z-.121),(u,y-.394,z-.121),
               (u,y-.394,z-.197),(v,y-.394,z-.197)],
              [(0,3,2,1),(3,4,5,2)],m if i%2 else 'Linen')


def shop(p,x,y,w,h,m=None):
    arch(p,x,y-.022,.058,w*.79,h-.19,w*.201,window_rng.choice(
         ['Gallery glass','honey','amber','Warm glass','Steel glass']),8)
    panel(p,x,y-.041,.061,.027,.043,h-.211,'Dark bronze')
    panel(p,x,y-.063,h*.583,w*.737,.036,.021,'Teak')
    if m:
        awning(p,x,y-.015,h-.113,w*.973,m,7)


def cupola(p,x,y,z,r,h,m,trim,count=12):
    rows=[(z+h*sin(j*pi/15),r*cos(j*pi/15)) for j in range(8)]
    lathe(p,x,y,rows,m,count*2)
    lathe(p,x,y,[(z-h*.054,r*1.011),(z+h*.079,r*1.027)],trim,count*2)
    for j in range(count):
        a=j*2*pi/count
        for (Z,R),(H,Q) in zip(rows,rows[1:]):
            rail(p,x+R*cos(a),y+R*sin(a),Z,x+Q*cos(a),y+Q*sin(a),H,.012*r,trim,4)


def finial(p,x,y,z,h):
    lathe(p,x,y,[(z,.146*h),(z+.237*h,.183*h),(z+.311*h,.093*h),
          (z+.533*h,.123*h),(z+h,.017*h)],'Pale stone',7)
    oval(p,x,y,z+h*.839,h*.076,h*.076,h*.088,'Leaf gold',6)


# A first-floor piano nobile, giant pilasters and projecting glazed bays.
p=city_parts()
W,L=8.532,3.627
panel(p,0,.5*L,0,W,L,.817,'Sandstone')
panel(p,0,.5*L,.816,W,L,2.836,'Limestone')
for z,h,k,m in [(.751,.097,.13,'Cornice'),(1.454,.056,.063,'Carved stone'),
                (2.67,.061,.054,'Cornice'),(3.211,.101,.081,'Pale stone'),
                (3.539,.16,.053,'Cornice'),(3.697,.081,.158,'Ivory')]:
    panel(p,0,.5*L,z,W+k,L+k,h,m)
frieze(p,0,L*.5,[(3.754,W,L),(4.114,W-.722,L-.62)],'French slate')
panel(p,0,L*.5,4.103,W-.614,L-.577,.084,'Paving')
for j in range(13):
    x=(j-6)*(.99*W/13)
    shop(p,x,0,.637,.839,'Teal' if j not in (5,6,7) else 'Linen')
for j in (-5,-4,-3,-2,-1,0,1,2,3,4,5):
    x=j*.631
    if abs(j)==3:
        continue
    for k in range(4):
        z=.903+.594*k
        casement(p,x,0,z,.294,.458 if k==0 else .394,'Lime',k==3)
        if k==0:
            balcony(p,x,0,z,.548,True)
        elif k<3:
            balcony(p,x,0,z,.466,False,False)
    casement(p,x,0,3.339,.267,.187,'Ivory',True)
for s in (-1,1):
    for u in (1.39,2.412,3.311):
        x=s*u
        p.vertical(x,-.07,.838,3.108,.068,'Ivory',.054,n=7)
        panel(p,x,-.078,3.113,.217,.151,.103,'Cornice')
        for t in (-1,1):
            oval(p,x+.067*t,-.11,3.098,.061,.047,.061,'Pale stone',6)
    for i in range(7):
        x=s*(.241+i*.611)
        panel(p,x,-.084,3.691,.058,.137,.097,'Ivory')
        if i in (0,4,6):
            finial(p,x,-.031,3.759,.416)
draw(p,'Casa Carbonell • principal',*house)


for s in (-1,1):
    for x,r,tall in [(s*1.894,.497,True),(s*3.79,.437,False)]:
        p=city_parts()
        # The paired centre bays continue up through the mansard.
        # The outer projections stop at the parapet with small caps.
        y=.071
        frieze(p,0,y,[(.608,r*1.419,.117),(.883,r*2,.713)],'Pale stone')
        frieze(p,0,y,[(.883,r*1.916,.641),(3.614,r*1.916,.641)],'Ivory')
        for i in range(4):
            z=.903+.594*i
            panel(p,0,y-.041,z-.091,2.063*r,.683,.093,'Cornice')
            for j in (-1,0,1):
                casement(p,j*r*.607,y-.323,z+.017,r*.41,.437,'Ivory',i==3)
        panel(p,0,y-.019,3.178,2.254*r,.814,.153,'Lime')
        for t in (-1,1):
            panel(p,t*.839*r,y-.267,3.317,.099,.143,.426,'Carved stone')
        casement(p,0,y-.333,3.333,.746*r,.303,'Lime')
        panel(p,0,y,3.618,2.231*r,.827,.174,'Cornice')
        if tall:
            y=.184
            p.vertical(0,y,3.72,4.346,r,'Limestone',n=16)
            for i in range(12):
                a=i*pi/6
                u,v=r*.979*cos(a),r*.979*sin(a)
                p.vertical(u,y+v,3.821,4.232,.063,'Steel glass' if i%3 else 'honey',n=6)
                p.vertical(r*cos(a+.26),y+r*sin(a+.26),3.793,4.269,.041,'Lime',n=6)
            p.vertical(0,y,4.276,4.377,1.133*r,'Pale stone',n=16)
            cupola(p,0,y,4.374,r*1.067,.683,'French slate','Seams',10)
            for i in range(6):
                a=i*pi/3
                u,v=r*1.011*cos(a),r*1.011*sin(a)
                oval(p,u,y+v,4.589,.097,.097,.104,'Cornice',7)
                oval(p,u*1.091,y+v*1.091,4.592,.067,.068,.076,'Lead',6)
            p.vertical(0,y,5.026,5.217,.124,'Lime',n=8)
            cupola(p,0,y,5.21,.161,.126,'French slate','Seams',5)
            finial(p,0,y,5.318,.381)
        else:
            cupola(p,0,y,3.79,.393,.341,'Lead','Seams',6)
            finial(p,0,y,4.111,.277)
        draw(p,'Casa Carbonell • miradores',house[0]+x,house[1])


p=city_parts()
for i in range(5):
    u=(i+.5)*L/5-L*.5
    shop(p,u,0,.62,.84,'Teal')
    for j in range(4):
        z=.911+.594*j
        casement(p,u,0,z,.293,.417,'Lime',j==3)
        if j<3:
            balcony(p,u,0,z,.494,j==0,False)
draw(p,'Casa Carbonell • calle Cervantes',house[0]+W*.5,house[1]+L*.5,a=pi/2)


group('16  •  Palmeral')
surface('Date palm','9a7859',.813,texture=('63452e',(1.172,1.377,4.187),.061))
surface('Dry frond','927342',.781,texture=('6e5431',(1.417,1.513,3.661),.043))
grove=Random(634)
palms=city_parts()
fronds=Batch([foliage('Palm • '+h,h) for h in ['244323','385226','698634','93a743',
                                                '465024','65572c','839839','3a6834','9b732e']])


def palm(x,d,z,h):
    # A feather palm. Each curved rib sweeps up out of the crown
    # before dropping, the paired leaflets hanging below the midrib.
    r=h*.025
    close=abs(x)<18
    count=23 if close else 16
    root=Vector((x,d,z-.044))
    tilt=Vector((grove.uniform(-.083,.091),grove.uniform(-.064,.036),1))*h
    trunk=root+tilt*.817
    palms.tube(root,trunk,r,'Date palm',r*.724,n=8)
    for i in range(12):
        a=root+tilt*(.024+i*.063)
        palms.tube(a,a+tilt*.019,r*(.979-.021*i),'Dry frond',r*(1.103-.02*i),n=7)
    palms.tube(trunk-tilt*.111,trunk+tilt*.041,r*1.583,'Teak',r*1.977,n=9)
    for j in range(count):
        t=2.399*j+grove.uniform(-.17,.17)
        u=(j+.1)/count
        angle=grove.uniform(.134,.21)+.33*u
        drop=.433-.169*u
        length=(.214+.178*sin((u+.2)*pi))*grove.uniform(.913,1.117)
        body=grove.choice([0,1,4,5]) if u<.29 else grove.choice([0,1,7,2])
        tip=grove.choice([4,5,8]) if u<.17 else grove.choice([2,3,6,7])
        across=xyz(-sin(t),cos(t),0)
        out=xyz(cos(t),sin(t),0)

        def stem(v):
            return xyz(*trunk)+h*(up*((angle-drop*v)*v+.027*u)+out*(v*length))

        size=grove.uniform(.047,.073)*h
        for j0 in range(7):
            a,b=stem(j0/7),stem((j0+1)/7)
            w=across*h*(.009-.00093*j0)
            fronds.face([a-w,b-w*.72,b+w*.72,a+w],tip if j0>5 else body)
        segments=20 if close else 11
        for k in range(segments):
            s=.141+.859*k/segments
            w=size*(.923+.171*sin(4.427*s)-.614*s*s)*grove.uniform(.857,1.121)
            base=stem(s)
            for side in (-1,1):
                end=base+w*(out*(.486+.667*s)+across*side-up*(.221+.731*s))
                mid=base.lerp(end,.421)+up*.179*w
                q=out*((.226 if close else .311)*w)
                fronds.face([base,mid-q,end,mid+q],body if k%4 else tip)


def flush_palms():
    global palms
    palms.draw('Promenade leaves • palm trunks',0,0,0)
    palms=city_parts()
    fronds.flush('Promenade leaves • palm fronds')['breeze']=.447


# Four parallel rows along the Explanada, the palms of the two inner
# lines staggered to leave sight lines through to the shops.
for i,v in enumerate((2.582,3.207,6.211,6.872)):
    for j in range(22):
        u=-3.071-2.247*j
        if j%2==i%2 or j in (6,14):
            continue
        h=grove.uniform(1.866,2.398) if i in (0,3) else grove.uniform(1.575,2.046)
        palm(*site(u,v,.021),h)
    flush_palms()
for i in (-1,1):
    palm(*site(1.376+i*1.846,6.547),1.747)
for u,v,h in [(3.167,3.067,1.674),(-.431,3.296,1.972),
              (4.437,5.463,2.014),(5.714,3.431,2.187),(7.629,2.816,1.734)]:
    palm(*site(u,v,.027),h)
for j in range(16):
    u=9.138+j*2.237
    palm(*site(u,2.844,.017),grove.uniform(1.816,2.917))
    if j%2==0:
        palm(*site(u+.914,5.772,.024),grove.uniform(2.014,2.771))
flush_palms()


group('17  •  Fachadas de la marina')
shutters=['Old copper','Teak','Sea green','Lime frame','Lead']
rendered=['Salmon','Mandarin','Turrón','Lemon','Rose','Ochre','Limestone','Ivory']
cloth=['Red cloth','Teal','Sea green','Linen','Ochre']
frontage=Random(6413)


def pitched(p,x,d,z,w,L,h,m):
    a,b=.5*w,.5*L
    t=a-min(a*.88,b*.84)
    p.add([(x+u,d+v,z+r) for u,v,r in
          [(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-t,0,h),(t,0,h)]],
          [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)],m)
    rail(p,x-t,d,z+h,x+t,d,z+h,.037,'Ridge tile')


def azotea(p,w,L,h,style):
    # A return balustrade along the flat roof, and the small head
    # of the stair giving onto the sun terrace.
    panel(p,0,L*.5,h-.086,w+.093,L+.163,.117,'Cornice')
    panel(p,0,L*.5,h+.028,w-.061,L-.086,.043,'Paving')
    if style==1:
        pitched(p,0,L*.5,h+.071,w,L,.313,'Pantile')
    else:
        for s in (-1,1):
            panel(p,s*(w*.5-.074),L*.5,h+.036,.113,L,.19,'Ivory')
            panel(p,0,L*(.5+s*.471),h+.036,w,.103,.193,'Limestone')
        X=frontage.uniform(-.211,.178)*w
        panel(p,X,L*.579,h+.033,.734,.916,.361,'Limestone')
        panel(p,X,L*.579,h+.374,.809,.989,.067,'Ivory')
        if style==2:
            pitched(p,X,L*.579,h+.437,.887,1.01,.122,'Pantile')
        p.vertical(X-.523,L*.619,h+.027,h+.318,.136,'Lead',n=8)
    for i in range(2 if style==2 else 1):
        x=w*(.301-.594*i)
        panel(p,x,L*.367,h+.067,.214,.199,.328,'Limestone')
        panel(p,x,L*.367,h+.391,.29,.254,.083,'Carved stone')


def row_house(u,v,w,L,m,floors,n,style,*,open_side=False):
    h0=.793
    step=frontage.uniform(.524,.672)
    h=h0+floors*step+.144
    p=city_parts()
    panel(p,0,.5*L,0,w,L,h0,'Carved stone')
    panel(p,0,.5*L,h0,w,L,h-h0,m)
    panel(p,0,.5*L,h0-.037,w+.059,L+.113,.08,'Ivory')
    panel(p,0,.5*L,h-.196,w+.046,L+.109,.051,'Cornice')
    azotea(p,w,L,h,style)
    for s in (-1,1):
        panel(p,s*(.5*w-.051),-.014,h0,.103,.113,step*floors,'Limestone')
    pitch=w/n
    awn=frontage.choice(cloth)
    blinds=frontage.choice(shutters) if style==2 else None
    full=abs(u)<24
    for i in range(n):
        x=(i+.5)*pitch-.5*w
        shop(p,x,0,pitch,h0,awn if i!=0 or style==2 else None)
        for j in range(floors):
            z=h0+.096+step*j
            width=min(.287,.398*pitch)
            casement(p,x,0,z,width,step*.703,'Cornice',j==floors-1 and style==1,blinds)
            if style==0 and j!=floors-1 or style==1 and i in (0,n-1):
                balcony(p,x,0,z,pitch*.847,style==1 and j==0,full)
        if style==1:
            finial(p,x,.033,h+.111,.283)
    if style==2:
        for j in range(2):
            balcony(p,0,0,h0+.096+step*j,w-.083,j==0,full)
    if style==1:
        for s in (-1,1):
            x=s*(w-pitch)*.5
            panel(p,x,.121,h,.867,.829,.471,m)
            arch(p,x,-.313,h+.036,.342,.323,.139,'smoke',5)
            panel(p,x,.121,h+.451,.921,.883,.107,'Ivory')
            finial(p,x,.121,h+.551,.371)
    draw(p,'Explanada • '+m,u,v)
    if open_side:
        p=city_parts()
        for i in range(4):
            x=(i/4-.375)*L
            shop(p,x,0,L*.25,h0,awn)
            for j in range(floors):
                casement(p,x,0,h0+.097+step*j,.247,step*.624,'Cornice',False,blinds)
        draw(p,'Avenida • medianera',u+w*.5,v+L*.5,a=pi*.5)


# Casa Lamaignère and the taller houses on either side of the paseo.
row_house(-15.638,7.433,4.62,3.364,'Turrón',4,6,1,open_side=True)
u=-18.166
for i in range(10):
    w=frontage.uniform(3.31,5.182)
    row_house(u-.5*w,7.31+frontage.uniform(-.107,.194),w,frontage.uniform(2.916,3.681),
              rendered[(3*i+1)%8],frontage.choice([3,4,4,5]),round(w/.677),i%3,open_side=i%3==1)
    u-=w+(.83 if i%3==0 else .071)
u=2.396
for i in range(10):
    w=frontage.uniform(3.34,5.063)
    row_house(u+.5*w,7.281+.149*cos(i),w,frontage.uniform(2.171,3.316),
              rendered[(5*i+4)%8],(3 if i<2 else frontage.choice([4,5,6])),
              round(w/.716),(i+2)%3,open_side=i%3==0)
    u+=w+(.946 if i%3==0 else .093)


group('18  •  El Barrio')
surface('Azul Valencia','3d78b3',.343,.193,('173e80',(.914,1.773,.567),.024))
surface('Golden tile','fff2a1',.343,.287,('ef993a',(.912,1.74,.743),.013))
cathedral=(-12.417,22.573)
convent=District('San Nicolás',3947,.11)
p=city_parts()
panel(p,0,0,0,3.827,4.497,2.384,'Ashlar')
pitched(p,0,0,2.371,3.977,4.653,.393,'Pantile')
p.vertical(0,0,2.374,3.491,1.503,'Ashlar',n=8)
p.vertical(0,0,3.364,3.458,1.531,'Cornice',n=8)
p.vertical(0,0,3.404,3.897,1.188,'Sandstone',n=16)
for i in range(16):
    a=i*pi*.125
    x,d=1.151*cos(a),1.151*sin(a)
    if i%2:
        p.vertical(x,d,3.533,3.817,.081,'smoke',n=6)
    else:
        p.vertical(x,d,3.452,3.841,.083,'Pale stone',n=6)
cupola(p,0,0,3.891,1.218,1.216,'Azul Valencia','Seams',12)
lathe(p,0,0,[(5.023,.203),(5.156,.221),(5.239,.169),(5.431,.164)],'Pale stone',8)
cupola(p,0,0,5.414,.211,.237,'Azul Valencia','Golden tile',5)
rail(p,0,0,5.619,0,0,5.994,.022,'Dark bronze',6)
rail(p,-.116,0,5.883,.116,0,5.883,.021,'Dark bronze')
convent.finish(p,*cathedral,quay,-.271)
p=city_parts()
panel(p,0,0,0,.871,.887,3.814,'Ashlar')
panel(p,0,0,3.67,.958,.946,.173,'Cornice')
for s in (-1,1):
    for t in (-1,1):
        panel(p,.327*s,.336*t,3.824,.183,.188,.636,'Sandstone')
lathe(p,0,0,[(3.931,.161),(4.013,.134),(4.213,.094),(4.516,.041)],'Dark bronze',7)
panel(p,0,0,4.451,.946,.949,.207,'Ashlar')
pitched(p,0,0,4.638,1.031,1.033,.304,'Azul Valencia')
convent.finish(p,cathedral[0]-1.861,cathedral[1]-.383,quay,-.271)


# The pair of clock and bell towers behind the Puerta del Mar.
p=city_parts()
for s in (-1,1):
    x=1.886*s
    panel(p,x,0,0,.787,1.119,2.812,'Ashlar')
    panel(p,x,0,2.736,.837,1.147,.116,'Cornice')
    panel(p,x,0,2.843,.711,.886,.637,'Golden ashlar')
    panel(p,x,0,3.419,.818,.94,.087,'Pale stone')
    panel(p,x,0,3.492,.631,.744,.471,'Golden ashlar')
    for u in (-1,1):
        p.vertical(x+u*.296,-.354,3.481,3.99,.054,'Pale stone',n=6)
        finial(p,x+u*.326,-.376,3.972,.287)
    arch(p,x,-.383,3.539,.24,.329,.096,'Embrasure',7)
    if s==1:
        rail(p,x,-.435,3.133,x,-.478,3.133,.206,'Lime',14)
        rail(p,x,-.497,3.133,x-.094,-.497,3.246,.014,'Wrought iron')
        rail(p,x,-.497,3.133,x+.058,-.497,3.157,.016,'Wrought iron')
    else:
        arch(p,x,-.448,2.94,.214,.374,.103,'honey',6)
    panel(p,x,0,3.936,.744,.843,.11,'Cornice')
    cupola(p,x,0,4.033,.336,.367,'Lead','Seams',6)
    finial(p,x,0,4.381,.306)
    arch(p,x,-.573,.011,.399,.86,.164,'Embrasure',7)
    for z in (1.194,1.841):
        casement(p,x,-.562,z,.209,.384,'Cornice')
panel(p,0,.231,0,3.134,1.328,2.487,'Ashlar')
panel(p,0,.23,2.419,3.273,1.438,.159,'Cornice')
for i in range(-3,4):
    u=i*.418
    arch(p,u,-.447,.046,.311,.683,.126,'Oak' if i else 'Embrasure',6)
    casement(p,u,-.446,1.073,.201,.51,'Cornice',True)
    casement(p,u,-.446,1.813,.197,.37,'Cornice')
    finial(p,u,-.327,2.537,.234)
balcony(p,0,-.46,1.073,2.973,True,False)
draw(p,'Ayuntamiento • torres',-.67,10.327)


group('19  •  Santa Cruz')
town=Random(5532)
distant=District('Far mansards • l’Alacantí',7917,.447)
far=District('Benacantil • terraces',7923,.227)
old=District('El Barrio • casas',7927,.094)
white=['Ivory','Limestone','Turrón','Linen','Lime','Salmon','Limestone','Blue wash','Pale stone']
for i,d in enumerate((33.536,36.633,39.714)):
    x=-52
    while x<52:
        w=town.uniform(1.437,3.217)
        L=town.uniform(1.817,2.691)
        H=town.uniform(2.071,3.948)
        distant.house(x+w*.5,d,-.582,w,L,H,4,town.choice(white),'Paving',
                      style='flat',bays=3,chimneys=0,trim='Cornice')
        x+=w+town.uniform(.028,.116)


def district(v,L,width):
    u=-57.
    while u<47:
        w=town.uniform(.713,1.186)*width
        x,d,z=site(u+w*.5,v+L*.5)
        u+=w+town.choice((.071,.043,.107,.54))
        if d>32.483 or abs(x)>46.2 or terrain(x,d)>1.964:
            continue
        if abs(x-cathedral[0])<3.147 and abs(d-cathedral[1])<2.916:
            continue
        neighborhood=far if d>21.717 or abs(x)>28.631 else old
        style='hip' if town.random()<.271 else 'flat'
        if -9<x<16 and 10<d<24:
            floors=town.choice((2,3,3))
            H=town.uniform(1.337,2.216)
            m=town.choice(white)
        else:
            floors=town.choice((3,4,4,5))
            H=floors*town.uniform(.618,.857)
            m=town.choice(white+rendered)
        H+=max(0,terrain(x,d)-.607)
        neighborhood.house(x,d,quay-.042,w,L*town.uniform(.817,.983),H,floors,m,
                           'Pantile' if style=='hip' else 'Paving',axis,style=style,
                           chimneys=1 if style=='hip' else 0,trim='Cornice')


for j in range(11):
    district(11.471+j*3.691,3.132,3.284 if j<3 else 3.716)


group('20  •  Puerto deportivo')
surface('Marina white','fffbe8',.399,.169,('d7dbe2',(.751,.643,1.377),.009))
surface('Ultramarine','28467b',.377,.217,('122a4b',(1.614,.611,.914),.008))
surface('Sea blue','276991',.332,.181,('0c4162',(.924,1.167,.774),.01))
surface('Life orange','f77726',.366,.172,('b43b23',(.733,.452,.751),.008))
surface('Signal red','e74631',.371,.173,('a42125',(.44,.183,.67),.01))
surface('Cordage','c3ac93',.674,texture=('89755e',(1.172,1.674,.184),.014))
surface('Deck','d79455',.617,texture=('965832',(1.616,7.631,.464),.021))
surface('Planking','be895d',.633,texture=('786052',(5.431,.261,.869),.023))
surface('Steel','bdc9d2',.269,.751,('6e818e',(.869,.488,.263),.013))
surface('Rubber','32393f',.671,texture=('151e29',(2.17,1.54,.491),.012))
jetty_lights=[]


def life_ring(p,x,y,z,r):
    for i in range(12):
        def arc(j):
            return x+r*cos(j*pi/6),y,z+r*sin(j*pi/6)
        p.tube(arc(i),arc(i+1),r*.179,'Life orange' if i%3 else 'Lime',n=5)


def jetty(u,L):
    p=city_parts()
    # Floating pontoons, with short articulated brow up to the stone quay.
    panel(p,0,-.5*(L+.931),-.141,.571,L-.937,.261,'Rubber')
    panel(p,0,-.5*(L+.924),.104,.641,L-.896,.109,'Planking')
    p.add([(x,y,z) for x in (-.291,.291) for y,z in
           ((-.041,.481),(-1.037,.219),(-1.037,.178),(-.041,.44))],
          [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(3,2,1,0),(4,5,6,7)],'Steel')
    for s in (-1,1):
        panel(p,.294*s,-.5*(L+.917),.153,.052,L-.817,.067,'Carved stone')
        for k in range(3):
            y=.49*k
            p.vertical(s*.287,-.046-y,.484-.263*y,.665-.263*y,.016,'Steel',n=5)
        rail(p,s*.287,-.046,.664,s*.287,-1.026,.405,.017,'Steel')
    p.vertical(-.267,-1.486,.217,.903,.024,'Steel',n=5)
    life_ring(p,-.267,-1.527,.692,.141)
    for j in range(round(L/.192)-5):
        y=-1.081-.192*j
        patch(p,0,y,.216,.531,.012,'Teak')
    n=max(2,round(L/3.391))
    for j in range(n):
        y=-1.313-(L-1.573)*j/(n-1)
        for s in (-1,1):
            p.vertical(.296*s,y,-.146,.442,.061,'Rubber',n=7)
            p.vertical(.296*s,y,.411,.49,.064,'Marina white',n=7)
        if j%2==0 or j==n-1:
            panel(p,0,y,.187,.114,.134,.273,'Marina white')
            panel(p,0,y,.46,.132,.157,.065,'Lantern')
            panel(p,0,y,.516,.137,.161,.024,'Lead')
            jetty_lights.append(site(u,y-.127,.541-quay))
    draw(p,'Puerto • pantalán',u,0,-quay)


def yacht(u,v,length,angle,paint,*,sail=True,trim='Ultramarine',detail=True):
    p=city_parts()
    # Transom to stem, with a narrowing waterline and a raised sheer.
    sections=[(-1.54,.357,.287),(-1.021,.468,.273),(-.211,.506,.253),
              (.546,.437,.271),(1.176,.236,.304),(1.593,.034,.382)]
    boot=trim if paint=='Marina white' else 'Marina white'
    coats=[(-.164,.671,'Ultramarine'),(.031,.866,'Ultramarine'),
           (.071,.899,boot),(.181,.969,paint),(.206,.984,boot),
           (.256,1.,paint),(.273,1.021,'Marina white'),(.27,.941,'Deck')]
    vs=[]
    for x,w,z in sections:
        for s in (-1,1):
            for j,(h,r,m) in enumerate(coats):
                X=x*(1.056 if x<0 and j<2 else .91+.09*min(j/4,1))
                vs.append((X,w*r*s,h+(z-.273)*min(1,j*.233)))
    n=len(coats)
    for i in range(len(sections)-1):
        start=i*n*2
        for s in range(2):
            for j,(_,_,m) in enumerate(coats[1:]):
                t=start+n*s+j
                a=[vs[k] for k in (t,t+2*n,t+2*n+1,t+1)]
                p.add(a if s==0 else a[::-1],[(0,1,2,3)],m)
        a=[vs[start+k] for k in (n-1,3*n-1,4*n-1,2*n-1)]
        p.add(a,[(0,1,2,3)],'Deck')
        p.add([vs[start+k] for k in (0,n,3*n,2*n)],[(0,1,2,3)],'Ultramarine')
    for side in (0,1):
        o=side*(len(sections)-1)*2*n
        for j in range(n-1):
            a=[vs[o+i] for i in (j,j+1,n+j+1,n+j)]
            p.add(a if side==0 else a[::-1],[(0,1,2,3)],coats[j+1][2])
    panel(p,-1.536,0,.081,.164,.623,.073,'Marina white')
    panel(p,-.944,0,.26,.631,.691,.047,'Marina white')
    panel(p,-.991,0,.303,.491,.521,.073,trim)
    cabin=.213 if sail else .354
    glass='honey' if trim=='Linen' or (trim=='Teal' or trim=='Signal red') and not sail else 'Steel glass'
    frieze(p,.041,0,[(.243,1.562,.731),(.336,1.473,.667),
           (.309+cabin*.39,1.46,.649)],'Marina white')
    frieze(p,.009,0,[(.311+cabin*.39,1.433,.627),(.311+cabin,1.279,.501)],glass)
    panel(p,.013,0,.309+cabin,1.353,.577,.049,'Marina white')
    panel(p,.416,0,.353+cabin,.223,.324,.029,'Steel glass')
    for s in (-1,1):
        for x in (-.378,-.069,.256):
            p.tube((x,.321*s,.311+cabin*.39),(x,.251*s,.312+cabin),.019,'Ivory',n=4)
        for x in (-.939,-.167,.611):
            y=(.479-.036*abs(x))*s
            p.vertical(x,y,.084,.237,.047,'Marina white',.052,n=6)
        if detail:
            prev=None
            for x,w,z in sections:
                q=(x,w*s,z+.121)
                rail(p,x,w*s,z-.024,*q,.012,'Steel',4)
                if prev:
                    p.tube(prev,q,.01,'Steel',n=4)
                prev=q
        if detail or not sail:
            for x in (-1.291,-.861):
                rail(p,x,.326*s,.237,x,.319*s,.594,.014,'Steel',4)
    if sail:
        p.vertical(.117,0,.46,3.811,.031,'Marina white',.013,n=6)
        p.vertical(.117,0,3.776,3.889,.017,'Steel',n=5)
        for z,w in [(1.931,.428),(2.817,.321)]:
            rail(p,.117,-w,z,.117,w,z,.017,'Marina white',5)
        rail(p,.117,0,3.747,1.497,0,.387,.009,'Cordage',4)
        rail(p,.117,0,3.687,-1.491,0,.394,.009,'Cordage',4)
        for s in (-1,1):
            a,b,c=(.117,s*.321,2.824),(.117,s*.428,1.932),(.117,s*.473,.297)
            for A,B in [((.117,0,3.677),a),(a,b),(b,c)]:
                p.tube(A,B,.008,'Steel',n=4)
        rail(p,.094,0,.713,-1.176,0,.756,.061,trim,6)
        rail(p,.083,0,.676,-1.214,0,.707,.023,'Marina white',5)
        rail(p,-1.174,0,.761,.117,0,2.228,.011,'Cordage',4)
        if detail:
            p.add([(.131,0,3.711),(-.183,-.021,3.613),(.131,0,3.566)],[(0,1,2)],'Signal red')
            for j in (-.836,-.471,-.16):
                rail(p,j,0,.718,j-.031,0,.724,.071,'Marina white',6)
    else:
        panel(p,-.973,0,.549,.644,.728,.079,trim)
        panel(p,-.111,0,.698,.671,.491,.097,'Marina white')
        p.vertical(-.163,0,.731,.983,.029,'Steel',n=6)
        p.vertical(-.163,0,.911,.998,.096,'Ivory',n=7)
    if detail and length>2.717:
        for s in (-1,1):
            life_ring(p,-1.096,s*.346,.487,.093)
    if detail:
        p.vertical(-1.382,0,.243,.677,.014,'Steel',n=5)
        p.add([(-1.382,0,.671),(-1.626,-.018,.641),(-1.617,-.021,.487),
               (-1.382,0,.527)],[(3,2,1,0)],'Signal red')
    ob=draw(p,'Puerto • velero' if sail else 'Puerto • lancha',u,v,-quay,angle)
    ob.scale=(length/3.133,)*3


# Leave a through channel between short rows of visitor berths. The
# transom ropes go back to the cleats, not through the boarding ramp.
skipper=Random(5178)
fleet=city_parts()
paintwork=['Marina white','Marina white','Ultramarine','Sea blue','Marina white']
canvas=['Ultramarine','Signal red','Teal','Sea blue']


def berth(x,v,s,L,paint,trim,sail,detail):
    u=x+s*(.431+.525*L)
    course=0 if s==1 else pi
    yacht(u,v,L,course,paint,sail=sail,trim=trim,detail=detail)
    for t in (-1,1):
        k=L/3.133
        rail(fleet,x+s*.227,v+.421*t,.259,
             u-s*1.477*k,v+.332*t*k,.242*k,.011,'Cordage',4)
        panel(fleet,x+.224*s,v+.422*t,.217,.051,.157,.063,'Steel')


for x,L,berths in [
        (-34.741,16.373,[(3.417,1),(7.493,-1),(10.227,1),(14.247,-1)]),
        (-20.441,19.118,[(3.323,1),(6.917,1),(9.413,-1),(12.643,1),(15.683,-1),(18.247,1)]),
        (-7.417,13.434,[(3.461,-1),(5.886,1),(8.314,-1),(9.861,1),(12.314,-1)]),
        (4.731,9.316,[(3.362,1),(5.343,-1),(7.041,1),(8.226,-1)]),
        (16.713,18.663,[(3.314,-1),(5.427,1),(8.947,-1),(11.111,-1),(14.398,1),(17.353,-1)]),
        (29.373,29.168,[(4.373,1),(8.713,-1),(13.627,1),(17.471,-1),(19.671,1),
                       (23.723,-1),(25.821,1),(27.478,-1)]),
        (42.617,16.367,[(3.182,-1),(7.471,1),(9.613,-1),(13.816,-1)])]:
    jetty(x,L)
    for j,(offset,side) in enumerate(berths):
        length=skipper.uniform(2.164,3.386)
        hull=skipper.choice(paintwork)
        trim=skipper.choice(canvas)
        main=(j+round(x))%4!=0
        if x==4.731:
            main=j in (1,2)
            length=(2.114,3.178,2.761,2.283)[j]
            hull=('Marina white','Ultramarine','Marina white','Sea blue')[j]
            trim=('Teal','Linen','Ultramarine','Signal red')[j]
        berth(x,-offset,side,length,hull,trim,main,abs(x)<24)
draw(fleet,'Puerto • amarras',0,0,-quay)



group('21  •  Pinar del Benacantil')
wood=Random(85766)
greens=['173420','2a4625','385326','58672e','607236','6d8633','839449','adac61',
        '41614b','597448','899964','bdc37b','687935','4b6228']
crowns=Batch([foliage('Wild olive '+str(i),m) for i,m in enumerate(greens)])
branches=city_parts()


def flush_grove():
    global branches
    branches.draw('Olive crowns • boughs',0,0,0)
    branches=city_parts()
    crowns.flush('Olive crowns')['breeze']=.359


def spray(bud,r,h,shade,detail):
    # Olive sprays have a silvery underside and long lanceolate tips.
    dark,green,tip=shade
    for j in range(16 if detail else 10):
        a=j*2.399+wood.uniform(-.162,.181)
        t=wood.uniform(-.866,.951)
        out=xyz(cos(a),sin(a),0)
        side=xyz(-sin(a),cos(a),0)
        axis=out*r*sqrt(1-t*t)+up*t*h
        mid=bud+axis*.621+up*h*.161
        body=wood.choice((green,green,tip) if t>.134 else (green,dark))
        crowns.face([bud,mid-side*r*.277,bud+axis,mid+side*r*.277],body)
        for k in range(6 if detail else 3):
            u=wood.uniform(.186,.998)
            foot=bud+axis*u
            sign=(-1 if k%2 else 1)
            end=foot+(out*.341+side*wood.uniform(.121,.419)*sign+
                      up*wood.uniform(-.137,.383))*r
            shoulder=foot.lerp(end,.57)+up*r*.037
            v=(foot-end).cross(up).normalized()*r*wood.uniform(.065,.129)
            crowns.face([foot,shoulder-v,end,shoulder+v],wood.choice((green,tip,body)))


def olive(x,d,z,h,spread=1,detail=False):
    r=h*.053
    base=Vector((x,d,z-.111))
    fork=base+Vector((wood.uniform(-.09,.078),-.03,.314))*h
    branches.tube(base,fork,r,'Oak',.629*r,n=6)
    shade=wood.choice([(2,9,10),(8,10,11),(1,4,6),(2,6,7),(0,4,10)])
    count=16 if detail else 10
    for j in range(count):
        t=j*2.399+wood.uniform(-.191,.197)
        f=(j+.5)/count
        k=spread*wood.uniform(.214,.333)*(1.144-.777*f*f)
        end=base+Vector((k*cos(t),k*sin(t),.511+.366*f))*h
        joint=fork.lerp(end,.531)-up*h*.077
        branches.tube(fork,joint,r*.372,'Oak',r*.249,n=5)
        branches.tube(joint,end,r*.251,'Oak',r*.093,n=4)
        rr=wood.uniform(.141,.216)*h
        spray(xyz(*end),rr*spread,.711*rr,shade,detail)


def cypress(x,d,z,h,spread=1):
    shade=wood.choice([(0,1,4),(0,2,4),(1,4,5),(0,1,8),(1,3,13)])
    r=wood.uniform(.066,.104)*h*spread
    branches.vertical(x,d,z-.127,z+.824*h,.214*r,'Oak',.071*r,n=5)
    lean=wood.uniform(-.373,.317)*r
    for i in range(93):
        t=(i+.31)/93
        a=i*2.399+wood.uniform(-.21,.195)
        k=(.6+.451*sin((t+.091)*pi))*(1-.876*t*t)*wood.uniform(.772,1.174)
        base=xyz(x+t*lean,d,z+(.119+t*.817)*h)
        out=xyz(cos(a),sin(a),0)
        side=xyz(-sin(a),cos(a),0)
        end=base+out*r*k+up*h*(.098-.031*t)
        v=side*r*k*.594
        mid=base.lerp(end,.744)-up*.037*h
        tone=wood.choice((shade[0],shade[1],shade[1],shade[2]))
        crowns.face([base,mid+v,end,mid-v],tone)
        for j in (-1,1):
            core=mid+j*v*.511
            tip=core+out*k*r*.341+up*wood.uniform(.047,.139)*h
            edge=v*.49
            crowns.face([core,core+edge+up*h*.047,tip,core-edge+up*h*.047],
                        wood.choice((tone,tone,shade[2])))



# The slopes are steep enough for a wide crown to hide its own
# planting point. Place every sapling on the actual outcrop below it.
def rooting(x,d):
    origin=Vector((x,d,11.06))
    hit=rock_surface.ray_cast(origin,-up,11.1)[0]
    z=max(terrain(x,d),hit.z if hit else 0)
    if z<.641 or z>7.914:
        return
    for wall in bastions:
        face=wall.ray_cast(origin,-up,11.1)[0]
        if face and face.z>z-.126:
            return
    return z


orchard=Random(6726)
for i in range(601):
    x=orchard.uniform(-12.47,19.26)
    d=orchard.uniform(11.171,24.916)
    if street(x,d)[1]<11.163:
        continue
    z=rooting(x,d)
    if not z:
        continue
    if -1.74<x<9.43 and d>14.26 and orchard.random()<.69:
        continue
    h=orchard.uniform(.27,.756)
    if orchard.random()<.17:
        cypress(x,d,z,h*1.314)
    else:
        olive(x,d,z,h,orchard.uniform(.921,1.34))
    if len(crowns.vs)>78000:
        flush_grove()
if crowns.vs:
    flush_grove()


for x,d,z,h in [(-10.14,21.911,3.353,.783),(-7.47,20.78,5.332,.811),
                (-6.171,22.116,5.332,.913),(-4.133,20.74,7.223,.642),
                (-2.883,19.118,7.223,.816),(-1.323,18.642,7.223,.636),
                (9.457,17.817,7.905,.641),(10.831,18.62,7.906,.747),
                (11.517,16.891,6.403,.817),(13.391,17.873,6.403,.641),
                (15.441,16.413,4.34,.793),(16.628,15.993,4.34,.893)]:
    olive(x,d,z,h,1.311,True)
flush_grove()


group('22  •  Llaüt de Tabarca')
# A traditional double-ended wooden launch on a swing mooring in
# the lower basin. The lateen sail is gathered along the oblique yard.
surface('Pine green','286950',.371,.194,('16402f',(.714,.627,.671),.009))
surface('Chestnut','9f562c',.539,texture=('4f2a1f',(.717,2.413,1.373),.016))
surface('Sailcloth','fff1d0',.787,texture=('d2b680',(.753,1.379,3.691),.011))
launch=(10.417,-26.144)
heading=.223
hull_size=.399
p=city_parts()
stations=[(-3.866,.071,.967),(-3.137,.769,.841),(-2.413,1.063,.769),
          (-1.376,1.223,.707),(-.083,1.291,.682),(1.241,1.234,.731),
          (2.379,1.014,.782),(3.466,.463,.957),(4.011,.043,1.147)]


def shell_row(r,h):
    return [(x*(.617+.383*r),s*w*r,z*h)
            for s,run in [(-1,stations),(1,stations[::-1])] for x,w,z in run]


sections=[(.693,-.641,'Pine green'),(.861,.11,'Pine green'),(.914,.318,'Signal red'),
          (.971,.654,'Linen'),(.986,.794,'Pine green'),(.997,.849,'Lime'),(1,.91,'Pine green'),
          (1.014,1.019,'Chestnut'),(.884,1.014,'Chestnut'),(.861,.783,'Deck')]
for (r,h,_),(R,H,m) in zip(sections,sections[1:]):
    rings(p,[shell_row(r,h),shell_row(R,H)],m,False)
p.add(shell_row(.861,.783),[tuple(range(18))],'Deck')
for x in (-2.317,-1.381,-.134,1.412,2.386):
    panel(p,x,0,.521,.211,1.763 if abs(x)>2 else 2.063,.163,'Chestnut')
panel(p,-.287,0,.623,1.764,1.348,.246,'Linen')
panel(p,-.287,0,.842,1.874,1.421,.087,'Chestnut')
panel(p,-.287,0,.919,1.336,1.011,.067,'Deck')
for s in (-1,1):
    for u in (-1.837,.263,1.817):
        rail(p,u,s*1.143,.791,u,s*1.247,.494,.023,'Cordage')
        oval(p,u,s*1.247,.372,.133,.137,.226,'Life orange',7)
    rail(p,-3.161,s*.654,.837,-3.051,s*.678,1.751,.033,'Steel')
    rail(p,-1.314,s*1.011,.711,-1.243,s*.963,1.778,.033,'Steel')
    rail(p,-3.052,s*.674,1.748,-1.241,s*.964,1.78,.034,'Steel')
    p.add([(-3.183,0,1.898),(-1.184,0,1.911),(-1.184,s,1.766),(-3.183,s*.771,1.764),
           (-3.183,s*.771,1.622),(-1.184,s,1.603)],[(0,1,2,3),(3,2,5,4)],'Pine green')
rail(p,-3.884,0,.216,-3.994,0,1.466,.094,'Chestnut')
rail(p,3.741,0,.178,4.216,0,1.769,.093,'Chestnut')
rail(p,.679,0,.614,.361,0,5.992,.084,'Chestnut',7)
rail(p,.584,0,2.666,.584,-.44,2.666,.027,'Chestnut')
p.vertical(.584,-.391,2.417,2.658,.114,'Lantern',.093,n=7)
p.vertical(.584,-.391,2.633,2.711,.161,'Dark bronze',.061,n=7)
p.vertical(.584,-.391,2.376,2.43,.123,'Dark bronze',n=7)
rail(p,-2.961,.071,6.733,3.941,.071,2.861,.061,'Chestnut',7)
rail(p,3.731,.071,2.96,3.768,0,.949,.026,'Cordage')
rail(p,-2.817,.071,6.627,-3.756,0,1.163,.024,'Cordage')
for s in (-1,1):
    rail(p,.389,0,5.416,-.677,s*1.163,.719,.019,'Cordage')
    rail(p,.389,0,5.416,2.091,s*.964,.819,.017,'Cordage')
for i in range(9):
    t=i/9
    X,Y=-2.753+6.314*t,6.611-3.542*t
    a=Vector((X,.05,Y-.119))
    b=Vector((X+.742,.05,Y-.526))
    p.tube(a,b,.141,'Sailcloth',n=7)
    p.tube(a,a.lerp(b,.051),.159,'Chestnut',n=6)
p.tube((4.144,0,1.317),(4.986,.068,.041),.026,'Cordage',n=5)
p.tube((4.986,.068,.041),(5.733,.167,.096),.026,'Cordage',n=5)
oval(p,5.833,.167,.079,.283,.281,.292,'Life orange',8)
p.vertical(5.833,.167,.231,.337,.198,'Lime',n=7)
ob=draw(p,'Nueva Tabarca • llaüt',*launch,-quay,heading)
ob.scale=(hull_size,)*3


group('23  •  Casas del barrio de Santa Cruz')
# Narrow whitewashed facades in staggered terraces between the blue
# dome of San Nicolás and the west wall. Parapets step up the hill.
boxes=[]
for i,(x,d,top,w,a,m) in enumerate([
        (-10.369,24.468,4.655,1.154,-.091,'Lime'),
        (-9.211,24.397,5.461,1.075,-.123,'Ivory'),
        (-8.082,24.748,5.817,1.116,.116,'Limestone'),
        (-6.951,24.91,6.061,1.083,.221,'Lime'),
        (-5.716,25.493,5.812,1.297,.217,'Lime'),
        (-4.475,25.811,6.378,1.119,.119,'Ivory'),
        (-10.123,23.024,4.222,1.201,-.342,'Limestone'),
        (-8.837,22.898,4.653,.974,-.136,'Lime'),
        (-9.981,18.913,3.427,1.013,-.191,'Ivory'),
        (-8.861,18.692,3.873,1.141,-.416,'Lime'),
        (-7.671,18.241,4.119,1.146,-.348,'Lime'),
        (-6.533,17.531,4.707,1.207,-.281,'Limestone'),
        (-5.337,17.117,4.893,1.211,-.214,'Ivory')]):
    p=city_parts()
    L=1.183 if i<6 else 1.004
    panel(p,0,L*.5,.46,w,L,top-.46,m)
    trim=('Teal','Sea blue','Red cloth','Old copper')[i%4]
    pane(p,0,-.007,top-1.241,w,.167,trim)
    for j in (-1,1):
        u=.238*w*j
        casement(p,u,0,top-.436,.161,.272,'Lime frame',False,trim)
        casement(p,u,0,top-.942,.161,.294,'Lime frame')
        if j==1:
            boxes.append((*move(x,d,a,u,-.136),top-.409,3*(i%3)))
            balcony(p,u,0,top-.443,.297,False,False)
    panel(p,0,L*.5,top-.052,w+.062,L+.067,.071,'Cornice')
    if i in (3,6,10,12):
        pitched(p,0,L*.5,top+.018,w+.067,L+.097,.217,'Pantile')
    else:
        panel(p,0,L*.5,top+.016,w,L,.029,'Pantile')
        for s in (-1,1):
            panel(p,0,L*(.5+s*.476),top+.019,w,.052,.121,'Ivory')
            panel(p,s*(w*.5-.026),L*.5,top+.019,.052,L,.121,'Ivory')
        panel(p,.147,.639,top+.04,.157,.167,.327,'Ivory')
        panel(p,.147,.639,top+.35,.193,.203,.076,'Ridge tile')
    p.draw('Santa Cruz • casa encalada',x,d,0,a)


for x,d,h in [(-10.743,23.817,3.847),(-11.376,25.673,4.877),
              (-10.043,23.957,2.81),(-6.127,24.414,2.133),
              (-10.973,19.567,3.293),(-9.19,19.264,3.073),
              (-7.838,19.886,2.327),(-6.221,18.961,2.421),
              (-4.524,25.167,1.499),(16.231,17.935,2.763),(17.072,18.333,2.997)]:
    z=max(.451,terrain(x,d))
    cypress(x,d,z,h,1.074)
    cypress(x+.391,d+.133,z,h*.873,1.217)
for x,d,h in [(-10.714,24.123,3.016),(-13.719,25.861,3.664),
              (-9.401,23.633,1.771),(-6.44,24.197,1.383),
              (-10.703,18.744,3.04),(-8.091,17.97,2.896),
              (-6.64,18.653,1.692),(-5.013,18.463,1.453),
              (-4.934,18.113,1.643),(-3.673,17.924,1.161),
              (17.673,17.719,2.561),(17.856,19.443,2.311)]:
    olive(x,d,max(.459,terrain(x,d)),h,1.083,True)
flush_grove()


group('24  •  Paseo del Puerto')
def cafe_table(p,x,y,paint,detail):
    p.vertical(x,y,0,.317,.036,'Wrought iron',n=5)
    p.vertical(x,y,.299,.342,.251,'Linen',n=9)
    p.vertical(x,y,.327,.479,.043,'Teal',.024,n=5)
    for s in (-1,1):
        X=x+s*.392
        p.block(X,y,.19,.252,.264,.042,paint)
        for u in (-1,1):
            Y=y+u*.113
            p.block(X+.112*s,Y,.223,.031,.034,.463,paint)
            p.block(X-.112*s,Y,.091,.031,.034,.184,paint)
        if detail:
            p.block(X+.107*s,y,.341,.043,.26,.061,paint)
        p.block(X+.109*s,y,.447,.039,.273,.058,paint)


def umbrella(p,x,y,z,r,m):
    p.vertical(x,y,0,z,.031,'Teak',n=6)
    p.vertical(x,y,z+.018,z+.111,.039,'Leaf gold',.027,n=5)
    for j in range(12):
        a=j*pi/6
        b=(j+1)*pi/6
        u,v=r*cos(a),r*sin(a)
        U,V=r*cos(b),r*sin(b)
        p.add([(x,y,z+.084),(x+u,y+v,z-.211),(x+U,y+V,z-.211),
               (x+U,y+V,z-.297),(x+u,y+v,z-.297)],
              [(0,1,2),(1,4,3,2)],m if j%2 else 'Linen')


def lamp_post(p,x,y,z,h,k=1,double=False):
    # One tapered shaft carries either a single lantern or a pair.
    lathe(p,x,y,[(z+t*h,w*k) for t,w in [(0,.096),(.122,.089),(.178,.037),
                                          (.689,.027),(.728,.063)]],'Wrought iron',5)
    if double:
        rail(p,x-.196*h,y,z+.731*h,x+.196*h,y,z+.731*h,.021*h,'Wrought iron')
    for s in (-1,1) if double else (0,):
        u=x+s*.182*h
        if double:
            rail(p,x,y,z+.589*h,u,y,z+.731*h,.011*h,'Wrought iron',4)
        p.vertical(u,y,z+.721*h,z+.887*h,.078*k,'Lantern',.122*k,n=6)
        p.vertical(u,y,z+.881*h,z+.958*h,.154*k,'Wrought iron',.034*k,n=6)
        p.vertical(u,y,z+.937*h,z+h,.037*k,'Leaf gold',.008*k,n=4)
        if not double:
            for i in (0,3):
                a=i*pi/3
                rail(p,u+.079*k*cos(a),y+.079*k*sin(a),z+.717*h,
                    u+.122*k*cos(a),y+.122*k*sin(a),z+.893*h,.012*k,'Wrought iron',4)


def terrace(u,v,n,shade,a=0):
    p=city_parts()
    for i in range(n):
        x=i*3.524
        umbrella(p,x,0,1.697,1.536,shade)
        for s in (-1,1):
            cafe_table(p,x+.063,s*.643,'Teak',True)
    ob=draw(p,'Explanada • mesas',u,v,.031,a)
    ob.scale=(.329,)*3


def seat(p,u,v):
    for i in (-1,0,1):
        panel(p,u,v+.051*i,.093,.484,.043,.023,'Teak')
    for i in (0,1):
        panel(p,u,v+.071,.173+.053*i,.483,.029,.041,'Teak')
    for sign in (-1,1):
        for s in (-1,1):
            panel(p,u+sign*.176,v+.057*s,.021,.026,.027,.241 if s>0 else .123,'Wrought iron')
        panel(p,u+sign*.176,v,.143,.026,.176,.019,'Wrought iron')


# An old horchatería with enamel panels, brass trim and a copper roof.
p=city_parts()
panel(p,0,0,.023,1.314,1.031,.071,'Carved stone')
for z,w,L,h,m in [(.071,1.113,.861,.169,'Teal'),(.21,1.154,.925,.036,'Leaf gold'),
                  (.24,1.126,.951,.181,'Gallery glass'),
                  (.398,1.147,.963,.057,'Lime'),(.441,1.134,.881,.248,'Warm glass'),
                  (.672,1.137,.923,.078,'Teal')]:
    panel(p,0,0,z,w,L,h,m)
for s in (-1,1):
    for i in range(5):
        u=(i-2)*.278
        panel(p,u,.458*s,.252,.036,.049,.431,'Old copper')
        panel(p,u,.467*s,.63,.063,.063,.059,'Leaf gold')
        panel(p,.553*s,.817*u,.246,.048,.044,.431,'Old copper')
    panel(p,0,.456*s,.459,1.146,.034,.024,'Lime')
    panel(p,.553*s,0,.451,.033,.927,.027,'Lime')
    p.vertical(s*.577,-.447,.413,.546,.038,'Lantern',.074,n=6)
panel(p,0,0,.716,1.299,1.056,.061,'Pale stone')
frieze(p,0,0,[(.751,1.343,1.079),(.92,.51,.378),(.968,.466,.347)],'Old copper')
panel(p,0,0,.964,.431,.379,.066,'Teal')
finial(p,0,0,1.012,.193)
awning(p,0,-.482,.715,1.246,'Sea green',11)
draw(p,'Explanada • horchatería',-3.867,4.674)
terrace(-7.417,4.287,3,'Sea green')
terrace(-17.311,5.111,2,'Mandarin')
terrace(-29.367,4.873,3,'Red cloth')
terrace(5.017,4.427,3,'Ochre')
terrace(12.617,5.126,3,'Red cloth')
terrace(21.141,4.61,4,'Teal')
terrace(32.167,4.919,3,'Lemon')


# Gaslights leave gaps at the heads of the pontoons. The right lane
# carries traffic towards the beach, the left back towards the market.
p=city_parts()
lamps=[]
piers=(-34.741,-20.441,-7.417,4.731,16.713,29.373,42.617)
for i in range(-11,11):
    u=.711+4.116*i
    if min(abs(u-v) for v in piers)<.423:
        u-=.799
    h=1.141 if i%3 else 1.358
    lamp_post(p,u,.156,.019,h,h*.699,i%3==0)
    lamps.append(site(u,.007,.82*h))
    if abs(u)<29:
        seat(p,u+.557,.916)
        seat(p,u+1.841,.912)
for i in range(-36,36):
    u=1.086*i-.197
    if min(abs(u-v) for v in piers)<.451:
        continue
    p.vertical(u,.039,.017,.14,.054,'Dark bronze',.046,n=6)
    p.vertical(u,.039,.121,.167,.069,'Wrought iron',n=6)
for i,u in enumerate([-34.51,-27.716,-22.217,-14.273,-8.461,-1.144,3.757,8.527,
                       15.837,20.168,24.621,31.274,37.718]):
    v=3.584 if u<0 else 3.329
    lamp_post(p,u,v,.031,1.107,.751,True)
    lamps.append(site(u,v-.146,.91))
    seat(p,u-.694,v+.071)
draw(p,'Marina • faroles y bancos')
for u,v,m,taxi in [(-35.671,1.421,'Teal',False),(-29.742,2.011,'Ultramarine',False),
                   (-24.713,1.421,'Sea green',False),(-16.148,2.011,'Lime',False),
                   (-10.271,1.421,'Signal red',False),(-4.119,2.011,'Ivory',True),
                   (3.063,1.421,'Ultramarine',False),(8.172,2.011,'Signal red',False),
                   (12.461,2.011,'Marina white',False),(19.314,1.421,'Teal',False),
                   (22.113,2.011,'Lime',True),(26.715,1.421,'Red cloth',False)]:
    saloon('Explanada • paseo',*site(u,v,.017),.919,axis+(pi if v>1.7 else 0),m,taxi=taxi)


clothes=['bc4b29','275975','30645b','fceec4','ad2648','eed7b5','8188ba','e6d7bf']
walks=[(*site(u,v,.024),n) for u,v,n in [
        (-8.727,5.344,2),(-11.32,5.13,3),(-2.417,4.693,1),(-6.113,5.513,2),
        (-13.734,4.567,2),(-18.117,4.463,1),(-14.817,4.228,2),(-21.417,4.13,2),
        (-10.041,4.841,1),(-8.761,4.866,2),(-19.248,4.676,1),(-26.771,4.321,3),
        (-1.973,5.116,2),(-2.113,5.814,2),(-6.711,5.147,1),(-5.14,5.383,3),
        (1.191,3.661,2),(2.543,4.316,2),(3.391,5.143,1),(4.336,3.917,2),
        (8.736,4.131,3),(10.783,5.212,2),(11.617,4.714,1),(12.171,4.33,2),
        (13.461,3.917,3),(15.177,4.834,2),(17.134,4.413,2),(22.137,4.11,1),
        (-14.314,.473,1),(-10.716,.437,2),(-7.286,.487,1),(-6.131,.536,2),
        (-3.76,.537,3),(-2.14,.617,1),(-.617,.484,1),(.314,.614,2),
        (2.612,.416,1),(5.127,.64,2),(7.137,.544,2),(11.437,.516,2),
        (15.128,.581,2),(17.831,.617,3),(23.173,.486,2)]]
strollers('Explanada • visitantes',6286,walks,clothes,.334)



group('25  •  Balcones en flor')
vine=Random(11719)
petals=Batch([foliage('Vine leaves '+h,h) for h in
              ('224522','416421','677b29','779335','adc64c')])
blossoms=Batch([surface('Bracts '+h,h,glow=.068) for h in
                ('a31552','da1d69','f46095','b02074','ed3a9d','ff96bd',
                 'aa3241','ec4c55','ff9982','954777','d4a5bd','fce3d6')])


def cluster(x,d,z,r,tone):
    # Small angular leaves under the bright paper-like bracts.
    bud=xyz(x,d,z)
    for j in range(26):
        a=j*2.399
        t=vine.uniform(-.777,.964)
        v=xyz(cos(a),sin(a),t)
        u=xyz(-sin(a),cos(a),0)
        endpoint=bud+r*v*vine.uniform(.683,1.179)
        shade=vine.choice((0,1,2,3) if t<.217 else (1,2,3,4))
        heart=bud.lerp(endpoint,.567)+up*.23*r
        petals.face([bud,heart-u*r*.279,endpoint,heart+u*r*.279],shade)
        for s in (-1,1):
            start=bud.lerp(endpoint,.68)
            end=start+r*(v*.449+s*u*.321)
            mid=start.lerp(end,.611)+up*.077*r
            side=(start-end).cross(up).normalized()*.157*r
            petals.face([start,mid-side,end,mid+side],vine.choice((1,2,3,4)))
        if tone is None or j%3==0: continue
        body=endpoint+up*r*.102
        for k in range(4):
            t=k*pi*.5+a
            w=vine.uniform(.23,.423)*r
            tip=body+xyz(cos(t)*w,sin(t)*w,(.267+.093*k)*r)
            blossoms.leaf(body,tip,w*.612,t+pi*.5,tone+vine.choice((0,1,1,2)),w*.337)


def planter(x,d,z,r,tone):
    p=city_parts()
    lathe(p,0,0,[(0,r*.586),(1.021*r,r*.837),(1.066*r,r),(1.241*r,r),
                 (1.241*r,r*.777),(1.063*r,r*.666)],'Pantile',7)
    p.vertical(0,0,r,1.069*r,r*.711,'Oak',n=7)
    p.draw('Explanada • terracotta',x,d,z)
    for j in range(5):
        t=j*2.399
        cluster(x+r*.679*cos(t),d+r*.679*sin(t),z+r*1.512,.981*r,tone)



for x,d,z,tone in boxes:
    cluster(x,d,z,.124,tone)
for i in (-5,-4,-2,-1,1,2,4,5):
    for j in (0,2):
        if (i+j*3)%4==0:
            continue
        x,d,z=site(house[0]+i*.631,house[1]-.154,.911+j*.594)
        cluster(x,d,z+.082,.121,3*((i+j)%3))
for j,u in enumerate((-28.172,-25.37,-21.97,-18.491,-14.017,-9.316,-8.238,
                      -3.316,-2.741,-1.387,4.613,7.937,12.07,14.27,19.33,24.943)):
    planter(*site(u,5.784,.021),.124,(j%4)*3)
for i in range(24):
    a=i*pi/12
    cluster(*site(1.376+1.483*cos(a),5.816+1.483*sin(a),.126),
            .123,3 if i%3==0 else 6)
petals.flush('Olive crowns • geraniums')['breeze']=.216
blossoms.flush('Trailing flowers')



group('26  •  Las luces del puerto')
def flood(label,p,power,size,tint,target=None):
    light=lamp(label,p,power,size,tint,target)
    for frame,phase in moments:
        if phase in ('night','dusk'):
            gain=1.634 if phase=='night' else 1.242
            key(light.data,'energy',power*gain*lighting[phase][-1],frame)



for pos in jetty_lights:
    flood('Puerto • amarre',xyz(*pos),1.716,.274,'ffe9b9')
for pos in lamps:
    flood('Puerto • farola',xyz(*pos),4.627,.343,'ffb861')
for u in range(-37,36,4):
    flood('Explanada • escaparates',xyz(*site(u,6.737,.517)),3.414,.418,'ffbd73')
for x,d,z,X,D,Z,w,col in [
        (-1.071,14.583,8.164,2.114,17.737,8.814,44,'ffe2a8'),
        (3.637,14.126,7.514,4.773,17.091,8.477,45,'ffbd69'),
        (7.778,13.914,8.367,6.714,17.914,8.714,47,'ffd999'),
        (-2.774,15.717,6.682,-3.773,18.127,6.617,26,'ffbc5f'),
        (-5.617,16.441,4.347,-6.243,19.317,5.37,33,'ffc979'),
        (9.316,14.314,6.873,9.741,17.963,7.371,41,'ffc86b'),
        (13.718,13.361,5.076,12.133,16.473,6.171,37,'ffb25f'),
        (16.417,11.317,4.673,14.773,15.879,4.171,28,'ffb267'),
        (-1.118,12.391,5.817,1.147,17.171,6.118,26,'fca955'),
        (6.171,11.167,4.46,5.441,16.681,4.881,28,'ff9144'),
        (4.837,15.441,10.71,3.414,18.741,10.061,17,'ffdc9b'),
        (-8.761,20.381,4.371,-9.416,24.341,4.653,14,'ffbf77'),
        (-15.781,18.714,4.441,-14.133,22.363,4.77,17,'ffcf83'),
        (-10.371,19.634,5.146,-12.576,22.471,5.411,27,'ffedbd')]:
    flood('Benacantil • luz',xyz(x,d,z),w,1.177,col,xyz(X,D,Z))
for u,v,z,U,V,Z,w,col in [
        (-11.427,4.663,2.116,-10.773,7.314,2.237,13,'ffd389'),
        (-8.137,4.116,1.416,-8.276,7.771,2.436,19,'fff0c5'),
        (-5.516,4.627,2.417,-5.816,7.414,2.116,16,'ffdc95'),
        (-2.713,6.241,2.147,-3.814,8.117,2.016,7,'ffd18b'),
        (-9.491,5.641,4.31,-10.121,7.314,4.763,6,'ffeebc'),
        (-7.137,5.314,4.117,-6.131,7.316,4.747,8,'ffde94'),
        (-1.311,7.314,1.764,-2.714,10.141,3.33,23,'ffbf61'),
        (.771,6.81,1.991,1.113,10.177,2.717,27,'ffca74')]:
    flood('Explanada • fachadas',xyz(*site(u,v,z)),w,.841,col,xyz(*site(U,V,Z)))
flood('Explanada • barra',xyz(*site(-3.621,4.141,.529)),2.871,.431,'ffae68')
flood('Puerta del Mar • fuente',xyz(*site(1.376,5.816,.431)),7.811,.761,'64eaff')
hook=move(*launch,heading,.584*hull_size,-.654*hull_size)
flood('Puerto • llaüt',xyz(*site(*hook,2.531*hull_size-quay)),3.71,.257,'ffbc73')

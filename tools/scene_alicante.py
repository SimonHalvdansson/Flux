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
aim_camera(eye,incline,sky_distance=480)
import backdrop as bd
lens=bd.Lens()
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
    # The city beyond brings its own streets.
    sink=ease((street(x,d)[1]-10.2)/.8)
    return xyz(x,d,quay-.17*sink-.083*max(0,d-28.81)**1.576)


def waves(i,j):
    x=(i/90-1)*(22+21*j/324)
    d=-119.714+j/324*(shore(x)+119.953)
    phase=.741*sin(.631*x+.281*d)+.649*cos(.671*x-1.412*d)
    h=.012*cos(.447*x+2.176*d+phase)+.009*sin(1.183*x-2.912*d+1.121*phase)
    h+=.006*sin(3.273*x+5.139*d+.713*sin(1.216*x))+.002*sin(9.61*d-2.11*x)
    return xyz(x,d,h)


grid_mesh('Bank',124,83,pavement,'Paving')
grid_mesh('Puerto • ripples',180,324,waves,'Fjord')
p=city_parts()
panel(p,0,.126,-.798,126,.392,.713,'Coursed stone')
panel(p,0,.031,-.114,126,.321,.126,'Cornice')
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


# From the back of the quay's cornice, which bakes black under a patch.
patch(p,0,.643,.007,116,.895,'Pale paving')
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
    if abs(x)>lens.reach(d)+.6:
        return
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
    slim=orchard.random()<.17
    spread=1 if slim else orchard.uniform(.921,1.34)
    # The upper wards hide the north slope from every angle of the camera.
    if d>21 and -3.2<x<13 and z+h<7.4:
        continue
    if slim:
        cypress(x,d,z,h*1.314)
    else:
        olive(x,d,z,h,spread)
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
    if abs(lens.see(*pos)[0])>21.5:
        continue
    flood('Puerto • amarre',xyz(*pos),1.716,.274,'ffe9b9')
for pos in lamps:
    if abs(lens.see(*pos)[0])>21.5:
        continue
    flood('Puerto • farola',xyz(*pos),4.627,.343,'ffb861')
for u in range(-31,27,5):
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


group('27  •  L’Alacantí')
bd.air(evening='ab98b6',day='94b4da')
ciutat=bd.City('Alacant',1248,start=-12.,near=32.,far=108.,top=.41,level=quay-.03,turn=axis,shrink=.4,
               cell=(9.7,7.79),storey=.54,pitch=.42,street=.62,haze=(.03,.4),paint=78.)
eixample=dict(walls=('f1e6d0','e6cc9f','dcae7c','f6f0e4','d99d78','e8d5b4','cf8f6c','efe2d2','e3bfa0'),
              roofs=('c9774f','d08c62','b9694a'))


def between(points,u):
    """Read a line drawn in the frame, from (u, top) points."""
    for (a,t),(b,s) in zip(points,points[1:]):
        if a<=u<b:
            return t+(s-t)*(u-a)/(b-a)
    return points[0][1] if u<points[0][0] else points[-1][1]


# What the castle hides, and where the streets end at the ridge and the beach.
crest=[(-7.6,.47),(-5.3,.444),(-3,.415),(-.2,.397),(5.2,.4),(6.9,.417),(8.9,.44),(10.9,.472)]
coast=[(13.4,.40),(13.6,.436),(14.6,.45),(18.2,.482),(20,.5),(22,.508),(26,.519)]


def serra(x,d):
    """Height of the Serra Grossa above the streets: a long bare back with a few gullies."""
    a=-.34
    u,v=cos(a)*(x-24.2)+sin(a)*(d-33.4),cos(a)*(d-33.4)-sin(a)*(x-24.2)
    p,q=u/10.2,(v+.5*sin(.5*u))/(5.6 if v>0 else 4.7)
    k=max(0,1-abs(p)**2.6)**.8*max(0,1-q*q)**1.25
    cut=.5+.5*noise(Vector((.62*u,.21*v,3.7)))-.35*abs(sin(1.13*u+.5*v+1.4*noise(Vector((.3*u,.3*v,8.1)))))
    return 3.5*k*(1+.09*sin(.9*u+.4))+.62*cut*(k*(1-k)*4)**.7


def streets(x,d):
    if street(x,d)[1]<12 or abs(x-3.4)<20 and d<34.5 and terrain(x,d)>.62:
        return False
    if any(serra(x+a,d+b)>.12 for a in (-2.4,0,2.4) for b in (-2,0,2)):
        return False
    z=ciutat.ground(x,d)
    u,top=lens.see(x,d,z)
    roof=lens.see(x,d,z+3*ciutat.size(d))[1]
    if all(roof>between(crest,u+o)+.006 for o in (-3.4,-1.7,0,1.7,3.4)):
        return False
    return top>between(coast,u)


def skyline(u,top,parts,angle=axis,ahead=5.,width=3.,**look):
    """Stand a landmark at a place in the frame and keep its view clear."""
    x,d=ciutat.spot(u,top)
    ciutat.reserve(x*(1-.004*ahead),d-.6*ahead,width,ahead,.05)
    ciutat.put(parts,x,d,angle,**look)
    return x,d


def gran_sol(h=7.2):
    """The hotel on the Rambla, with its mural on the narrow walls."""
    p,w,L=city_parts(),1.4,1.2
    wall=bd.facade('eee4d2',.2,.21,pane=(.72,.5),frame='fbf4e6',glass=('2b3a48','8ba5b8'),lit=.36)
    corner=[(-w/2,-L/2),(w/2,-L/2),(w/2,L/2),(-w/2,L/2)]
    for k,(a,b) in enumerate(zip(corner,corner[1:]+corner[:1])):
        p.face([(*a,0),(*b,0),(*b,h),(*a,h)],wall if k%2==0 else 'eee4d2')
    p.face([(*q,h) for q in corner],'d9c9b2')
    p.block(0,0,h+.13,.66*w,.7*L,.26,'e6d8c2')
    p.vertical(0,0,h+.26,h+.8,.022,'c8503c',n=5)
    paint=Random(97)
    tones=('d9482f','f0a72c','2f6fa8','f6d15a','1f8a8c','c43a63','f3e6cf','28405f')
    for s in (-1,1):
        z=.7
        while z<h-.3:
            tall=paint.uniform(.24,.52)
            cut=paint.uniform(-.16,.16)*L
            for a,b in ((-.42*L,cut),(cut,.42*L)):
                ring=[(s*(w/2+.012),y,q) for y,q in ((a,z),(b,z+paint.uniform(-.06,.06)),(b,z+tall),(a,z+tall))]
                p.face(ring if s>0 else ring[::-1],paint.choice(tones))
            z+=tall
    p.lattice=.2,.21,6,3
    return p


def plaza_de_toros(r):
    """The bullring: arcades outside, rows of seats below a tiled gallery and the ochre sand."""
    p,n=city_parts(),28
    h=.34*r
    lathe(p,0,0,[(-1.6*h,r),(1.3*h,r)],'d99c5c',n,caps=False)
    lathe(p,0,0,[(1.28*h,1.05*r),(1.5*h,.96*r),(1.32*h,.86*r)],'c9774f',n,caps=False)
    lathe(p,0,0,[(1.4*h,.95*r),(.9*h,.95*r)],'f3ddb8',n,caps=False)
    steps=6
    for i in range(steps):
        R,q=(.95-.45*i/steps)*r,(.95-.45*(i+1)/steps)*r
        z,Z=(.9-.72*i/steps)*h,(.9-.72*(i+1)/steps)*h
        lathe(p,0,0,[(z,R),(z,q)],'f3dcb2' if i%2 else 'e6c592',n,caps=False)
        lathe(p,0,0,[(z,q),(Z,q)],'a8734b',n,caps=False)
    lathe(p,0,0,[(.18*h,.5*r),(.3*h,.5*r),(.3*h,.47*r),(.05*h,.47*r)],'b0432f',n,caps=False)
    p.face([(.47*r*cos(k*2*pi/n),.47*r*sin(k*2*pi/n),.06*h) for k in range(n)],'e2a44c')
    for k in range(n):
        a=(k+.5)*2*pi/n
        c,s=cos(a),sin(a)
        for z,q in ((.12*h,.4*h),(.72*h,.4*h)):
            p.face([(1.004*r*c-e*s,1.004*r*s+e*c,z+v) for e,v in ((-.05*r,0),(.05*r,0),(.05*r,q),(-.05*r,q))],'7a4a35')
        # The gallery opens towards the ring.
        p.face([(.935*r*c-e*s,.935*r*s+e*c,z) for e,z in ((.065*r,.96*h),(-.065*r,.96*h),(-.065*r,1.26*h),(.065*r,1.26*h))],'7a4a35')
    return p


def ciutat_nova():
    rng=Random(2207)
    # The Tossal with San Fernando above the pines, west of the old town.
    x,d=ciutat.spot(-9.2,.434)
    ciutat.hill(x,d,5.4,3.,5.)
    fort=bd.castle(1.55,3.3,style='fort',wall='e6bb82',keep=False)
    lathe(fort,0,0,[(-2.,3.9),(-.8,2.9),(-.14,2.25),(.03,2.16)],'bf9a6c',22)
    bd.put(fort,'Castell de Sant Ferran',x,d,ciutat.ground(x,d)-.06,.3,haze=.1,flood=.26,sky=.1)
    ciutat.reserve(x,d,4.6,4.2)
    for _ in range(330):
        a,r=rng.uniform(0,6.283),rng.uniform(.3,1.)
        X,D=x+6.6*r*cos(a),d-1.+6.4*r*sin(a)
        if ciutat.plots.fits(X,D,.4,.4):
            ciutat.tree(X,D,rng.uniform(.24,.44))
    ciutat.reserve(x+.4,d-4.,10.5,14.)
    skyline(-15.1,.436,bd.skyscraper(5.5,1.35,1.,style='slab',tone='efe3cd',pitch=.18,storey=.2,crown='steps'),axis,6.,3.,
            name='Estudiotel Riscal',haze=.1)
    skyline(-11.6,.4735,gran_sol(),axis+.12,2.,2.6,name='Gran Sol',haze=.04)
    x,d=ciutat.spot(-5.1,.4275)
    # It stands level with the highest ground around it, on the slope of the Tossal.
    z=max(ciutat.ground(x+2.7*cos(a),d+2.7*sin(a)) for a in (0,.8,1.6,2.4,3.1,3.9,4.7,5.5))
    ciutat.reserve(x,d,6.2,6.2)
    bd.put(plaza_de_toros(2.7),'Plaça de Bous',x,d,z-.12,haze=.1,flood=.3,paint=True,sky=ciutat.sky)
    for _ in range(70):
        X,D=x*(1.02-.0045*rng.uniform(4,22))+rng.uniform(-3,3),d-rng.uniform(3.6,22.)
        if ciutat.plots.fits(X,D,.4,.4):
            ciutat.tree(X,D,rng.uniform(.2,.34))
    ciutat.reserve(x*.95,d-12.5,6.8,20.)
    skyline(-10.,.4555,bd.domed(2.5,2.3,wall='ecd0a2',cap='d9a25e',wings=1.7,portico=False,drum=.16),axis,3.,4.,
            name='Mercat Central',haze=.08,flood=.25)
    for u,top,h,w,tone in ((-19.8,.43,2.3,1.7,'dcb48a'),(-17.6,.424,2.1,1.7,'e9d8bd'),(-6.9,.4195,1.9,1.6,'e2c8a2'),
                           (-3.2,.4185,1.8,1.5,'e9d5b6')):
        skyline(u,top,bd.skyscraper(h,w,.62*w,style='slab',tone=tone,pitch=.17,storey=.2),axis,3.,2.4,name='Torres')
    # Palm avenues run inland from the harbour.
    ciutat.avenue([(-19.,28.),(-21.,46.),(-25.,70.),(-30.,100.)],1.5)

    def kinds(x,d):
        u=lens.see(x,d,0)[0]
        if u>4:
            return rng.choice(('quarter','villas','old','villas') if d>34 else ('quarter','old','quarter','quarter'))
        if d<44:
            return rng.choice(('quarter','quarter','old','quarter','square'))
        return rng.choice(('estate','quarter','old','quarter','estate','park') if d<82 else ('estate','villas','quarter','villas','copse'))
    ciutat.fill(kinds=kinds,where=streets,rise=.17,roof=('flat','flat','flat','hip'),old=('flat','hip','flat'),
                floors=(3,4,4,5,5,6),slabs=(6,7,8,10),lit=.34,lamps=4,glow=.7,leafy=.75,cypress=.1,pines=.3,
                trees=('56703c','41602f','71843f','5b7a45'),crops=('b99f62','a08f55','c7ad72'),lawn='8f8f52',
                paving='c4ae96',apron=.5,**eixample)
    ciutat.stats()


def serra_grossa():
    """The bare ridge between the old town and the beaches, with pines along its foot."""
    def slope(i,j):
        x,d=11.+i*.313,24.+j*.42
        h=serra(x,d)
        # Its flat margin sinks below the streets and the sea.
        return xyz(x,d,ciutat.ground(x,d)-.3+h-1.6*(1-ease(h/.16)))
    grid_mesh('Castle hill',84,44,slope,'Caliche')  # counts as land by this name
    rng=Random(418)
    for _ in range(420):
        x,d=rng.uniform(12.,36.),rng.uniform(25.,42.)
        h=serra(x,d)
        if .1<h<rng.choice((.8,1.3,2.2,3.4)) and not ciutat.plots.fits(x,d,.1,.1) is None:
            ciutat.trees.append((x,d,ciutat.ground(x,d)-.34+h,rng.uniform(.2,.42)*(1.1-.14*h)))


def mar():
    """The coast from the Serra Grossa to the towers of Benidorm."""
    sea=bd.water('Mediterrani',near=12.,far=170.,level=-.05,top=.4105,left=12.,deep='1f6d96',haze=(.0,.2),sky=.12,glitter=0)
    depth=lambda top: sea.spot(18.,top)[1]
    scrub=('8d8455','b09a69')
    bd.hills('Cap de l’Horta',[(-31,-.8),(7,.4),(9,.8),(13,1.),(16,.75),(18.4,.52),(20,.72),(21.4,.5),(22.4,.1),(22.9,-.4),(31,-.8)],
             d=depth(.4475)+4.,foot=.4475,haze=.14,woods=scrub,seed=8,detail=.65,extent=25.5,lights=(110,9.,21.3))
    bd.hills('Costa del Campello',[(-31,-.8),(7,.3),(9,.5),(13,.55),(16,.42),(18,.3),(19.6,.16),(20.4,-.4),(31,-.8)],
             d=depth(.4245)+5.,foot=.4245,haze=.25,woods=scrub,seed=3,detail=.6,extent=25.5,lights=(70,9.,19.))
    bd.hills('Serra Gelada',[(-31,-.6),(15,.1),(17.9,.16),(18.7,.42),(19.4,.72),(20.1,.55),(20.8,.68),(21.7,.3),(22.2,-.3),(31,-.6)],
             d=164.,foot=.4118,haze=.36,woods=('8b7f62','9d8670'),seed=6,rugged=.5,soft=False,detail=.65,extent=25.5)

    def at(u,top,lift=0.):
        d=depth(top)
        return u/lens.scale(d,sea.ground(0,d)),d,sea.ground(0,d)+lift
    # The long sands of San Juan and the short ones below the castle.
    p,sable=city_parts(),bd._lantern('e9cf9c',.0)
    for sand in ([(11.6,.4262,.4235),(13.4,.4292,.4238),(15.4,.4296,.4238),(17.2,.4275,.424),(18.9,.4244,.4236)],
                 [(18.2,.4935,.4885),(19.4,.4995,.4925),(20.8,.5075,.498),(22.6,.516,.506),(26,.53,.519)]):
        for (u,a,b),(U,A,B) in zip(sand,sand[1:]):
            p.face([at(u,a,.04),at(U,A,.04),at(U,B,.08),at(u,b,.08)],sable)
    bd.put(p,'Platges',0,0,0,haze=.12,paint=True)
    rng=Random(733)
    p=city_parts()
    faces=[bd.facade(t,.26,.24,pane=(.62,.5),lit=.42,frame='f6efe2',glass=('2c3f50','90aabb')) for t in ('f2e6d2','e8cfae','f7f2e8')]

    def tower(u,top,w,h):
        x,d,z=at(u,top)
        k,wall=lens.scale(d,z),rng.choice(faces)
        a,l,h=.5*w/k,.35*w/k,h/k
        for (q,r),(s,t) in (((-a,-l),(a,-l)),((a,-l),(a,l)),((-a,l),(-a,-l))):
            p.face([(x+q,d+r,z-.2),(x+s,d+t,z-.2),(x+s,d+t,z+h),(x+q,d+r,z+h)],wall)
        p.face([(x-a,d-l,z+h),(x+a,d-l,z+h),(x+a,d+l,z+h),(x-a,d+l,z+h)],'d9cbb4')
    for k in range(25):
        tower(11.9+.27*k+rng.uniform(-.06,.06),.4236-.0004*abs(k-12)/12,rng.uniform(.14,.24),rng.choice((.22,.3,.34,.42,.5)))
    for u,h in ((18.7,.8),(19.2,.55),(19.6,.62),(17.9,.5),(20.4,.4)):
        tower(u,.4465,.2,h)                                      # Albufereta, El Barco the tallest
    bd.put(p,'Sant Joan i l’Albufereta',0,0,0,haze=.16,paint=True)
    p=city_parts()
    for k in range(30):
        t=rng.gauss(0,.6)
        tower(17.2+t,.4119,rng.uniform(.05,.085),rng.uniform(.26,.6)*exp(-(t/.95)**2)+.08)
    tower(17.02,.4119,.07,.86)
    tower(17.34,.4119,.09,.8)
    bd.put(p,'Benidorm',0,0,0,haze=.26,flood=.2,paint=True)
    return sea


def serres():
    """Bare limestone from the Cid to the notch of Puig Campana, looking north."""
    bare=dict(rock=('c08f70','7b6680'),cover=('7f7c55','98875f'))
    bd.mountains('Peu de serra',[(-31,.9),(-24,.75),(-20,1.),(-17,.8),(-14.5,.6),(-11.5,.45),(-8,.62),(-4.5,.5),(-1.5,.3),(3,.25),
                 (6.4,.42),(8.6,.62),(10.6,.8),(12.6,.55),(14.6,.4),(16.2,.2),(17.2,-.4),(31,-.8)],d=128.,foot=.4092,haze=.24,
                 sky=.05,rugged=.4,soft=True,treeline=.7,seed=12,detail=.6,lights=(70,-20.,14.),**bare)
    bd.mountains('Maigmó i Cabeçó d’Or',[(-31,.5),(-22,.6),(-15,.5),(-12.4,.9),(-10.8,1.3),(-9.6,1.62),(-8.8,1.45),(-7.8,2.),(-7.1,2.3),
                 (-6.4,1.95),(-5.5,1.3),(-4.7,1.2),(-3.8,1.62),(-3.2,1.68),(-2.6,1.15),(-1.6,.62),(-.4,.42),(2.4,.36),(4.2,.5),
                 (5.2,.95),(5.9,1.5),(6.5,1.72),(7.1,2.2),(7.8,2.36),(8.4,2.1),(9.2,1.98),(9.9,1.5),(10.7,1.05),(11.8,.6),(13.4,.3),
                 (16.4,.1),(17.4,-.5),(31,-.8)],d=176.,foot=.409,haze=.32,sky=.07,rugged=1.05,treeline=.3,seed=4,detail=.92,**bare)
    far=bd.mountains('Aitana i Puig Campana',[(-31,1.),(-21.6,.8),(-20.4,1.),(-19.4,1.62),(-18.9,1.66),(-18.3,1.38),(-17.6,1.38),(-17.1,1.7),
                 (-16.6,1.52),(-15.6,.95),(-13,.7),(-9,.8),(-5,.7),(0,.5),(4,.5),(7,.9),(8.8,1.38),(9.8,1.5),(11.1,1.52),(12.,1.3),(12.7,.95),
                 (13.4,1.5),(13.75,1.86),(13.95,1.86),(14.,1.5),(14.24,1.5),(14.3,1.9),(14.5,1.72),(14.8,1.62),(15.4,2.24),(15.8,1.95),(16.4,1.25),
                 (17.,.65),(17.7,.2),(18.2,-.5),(31,-.8)],d=206.,foot=.4088,haze=.42,sky=.12,rugged=.75,treeline=.25,seed=9,detail=.92,**bare)
    return far


serra_grossa()
ciutat_nova()
mar()
serres()


group('28  •  Regata')
def vela(u,top,a,L,paint,colour=None):
    """A sloop under way, heeling a little. A coloured sail is a gennaker."""
    x,d=u,-110.
    while lens.see(0,d,0)[1]>top:
        d+=.1
    x=u/lens.scale(d)
    p=city_parts()
    plan=[(-.5,.1),(-.28,.145),(0,.16),(.24,.12),(.4,.06),(.5,.006)]
    rings(p,[[(t*L*r,w*L*r,z*L) for t,w in plan]+[(t*L*r,-w*L*r,z*L) for t,w in plan[::-1]]
             for z,r in ((-.03,.8),(.02,.93),(.06,.985))][::1],'Marina white')
    rings(p,[[(t*L*r,w*L*r,z*L) for t,w in plan]+[(t*L*r,-w*L*r,z*L) for t,w in plan[::-1]]
             for z,r in ((.06,.985),(.095,1.),(.1,.96))],paint)
    p.face([(t*L*.97,-w*L*.97,.098*L) for t,w in plan]+[(t*L*.97,w*L*.97,.098*L) for t,w in plan[::-1]],'Teak')
    p.block(.04*L,0,.12*L,.3*L,.13*L,.06*L,'Marina white')
    mast,peak,boom=.1*L,1.42*L,.2*L
    p.vertical(mast,0,.09*L,peak+.02*L,.011*L,'Lead',.006*L,n=5)
    p.tube((mast,0,boom),(-.42*L,.07*L,boom),.008*L,'Lead',n=5)

    def sheet(tack,clew,head,belly,m):
        n=6
        def at(i,j):
            r,t=i/n,j/n
            b=[a+(c-a)*t for a,c in zip(tack,clew)]
            q=[a+(c-a)*r for a,c in zip(b,head)]
            q[1]+=belly*L*sin(pi*t)*sin(pi*min(1,r*.85+.15))*(1-r)**.4
            return q
        for i in range(n):
            for j in range(n):
                p.face([at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)],m if isinstance(m,str) else m[(i//2)%len(m)])
    sheet((mast-.01*L,0,boom+.02*L),(-.41*L,.07*L,boom+.02*L),(mast-.015*L,0,peak),.09,'Linen')
    if colour:
        sheet((.56*L,.02*L,.14*L),(-.06*L,.24*L,.26*L),(mast+.02*L,.02*L,peak*.97),.3,colour)
    else:
        sheet((.48*L,0,.12*L),(.0,.09*L,.16*L),(mast+.02*L,0,peak*.86),.08,'Ivory')
    lean=.17
    p.vs=[(X,Y*cos(lean)+Z*sin(lean),Z*cos(lean)-Y*sin(lean)) for X,Y,Z in p.vs]
    p.draw('Regata • veler',x,d,0,a)


for args in [(-16.6,.662,.12,2.2,'Ultramarine'),(-12.3,.637,.2,2.1,'Signal red'),(-8.1,.7,.05,2.2,'Teal',('Red cloth','Linen')),
             (-17.4,.775,.16,2.2,'Lead'),(14.2,.757,-.1,2.2,'Ultramarine',('Ultramarine','Linen','Lemon')),
             (18.2,.715,.1,2.1,'Signal red'),(4.4,.80,.14,2.2,'Teal'),(-5.8,.862,.08,2.3,'Signal red')]:
    vela(*args)


group('29  •  La bocana')
# The harbour mouth in front of the marina: the end of the breakwater with its green light, the
# ferry to the island, fishermen, a sailing school and bathers. Boats and people are written in
# real metres. A random stream of their own leaves the city as it was.
import bmesh
from mathutils import Matrix
brisa=Random(1490)
for label,tone,rough,metal,grain,share in (
        ('Espuma','e6f2f0',.5,0,None,.3),
        ('Espuma clara','a5ccd6',.5,0,None,.3),
        ('Espuma fina','6ca5bc',.5,0,None,.3),
        ('Escollera clara','f0e3ca',.82,0,('c4ae88',(1.9,2.3,2.7),.06),1.),
        ('Escollera rubia','dcc49c',.82,0,('a98e66',(2.1,1.8,2.5),.06),1.),
        ('Escollera gris','bdb19c',.84,0,('8b7f6b',(1.7,2.4,2.2),.06),1.),
        ('Escollera mojada','8d7f66',.55,0,('5f5644',(2.3,2.1,2.9),.04),.7),
        ('Verdín','57663f',.6,0,('39482d',(2.9,2.6,3.1),.04),.6),
        ('Sombra de piedra','74674f',.9,0,None,.4),
        ('Hormigón','ddd3c2',.8,0,('b8aa95',(1.1,1.3,2.),.018),1.),
        ('Hormigón viejo','c4b8a5',.82,0,('998b77',(1.4,1.1,2.),.02),.8),
        ('Verde faro','1e9561',.42,.05,None,1.),
        ('Patente','a5402f',.5,.05,None,.5),
        ('Patente azul','20507c',.5,.05,None,.5),
        ('Cubierta azul','7d9fb4',.6,0,None,.6),
        ('Barniz','b06a2f',.34,.05,('7d4420',(1.4,1.8,7.),.004),.8),
        ('Turquesa','3aa9b4',.42,.05,None,.6),
        ('Red de pesca','b8663a',.9,0,('7d4127',(3.1,2.7,3.3),.05),.6),
        ('Red verde','4c7f74',.9,0,('2f554d',(3.1,2.7,3.3),.05),.6),
        ('Amarillo','f3c23c',.5,.03,None,.5),
        ('Neopreno','2c3640',.6,0,None,.5)):
    surface(label,tone,rough,metal,grain)['bake_density']=share


def fanal(name,glass,light,**levels):
    """Glass with its own colour by day, lit from inside after sunset."""
    m=surface(name,light,.3,.1,glow=1.)
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=color(glass)
    for frame,phase in moments:
        key(bs.inputs['Emission Strength'],'default_value',levels[phase],frame)
    m['bake_density']=.6


fanal('Camarote','22384a','ffad55',day=0.,evening=.05,dusk=1.,night=1.18,dawn=.06)
fanal('Bombilla','fff0cf','ffd898',day=.35,evening=2.2,dusk=5.4,night=6.2,dawn=1.8)
fanal('Luz verde','37a873','66ffb4',day=.3,evening=1.7,dusk=5.2,night=6.4,dawn=1.4)
fanal('Luz roja','c23a2c','ff5a3c',day=.2,evening=1.2,dusk=4.2,night=5.,dawn=1.)
shirts=('fbf6ea','d2452f','2f6aa3','f0b63c','3f8f80','e58c6c','e3d3b0','5b86ad','c65878','fbf6ea')
slacks=('2c3a4d','e4d8c0','5a4a40','8f9fae','3d5d84','c9b48e')
swimwear=('d2452f','23599b','f0b63c','1f3247','d95a80','2f9488','f08a3c','fbf8f0')
tans=('e3a980','d49461','c27f56','a5663f','e9b890','85563c')
locks=('3a2a24','2a2320','6b4731','a77c4e','8f8982','4a352b')
wind=radians(40)                                       # from the sea, over the left shoulder


def metro(d):
    """Scale of a real metre: that of the marina at the marina, half as much again at the breakwater."""
    return .33+.17*min(1.,max(0.,(-14.-d)/70.))


def ripple(x,d):
    """Height of the water, the same waves as above."""
    phase=.741*sin(.631*x+.281*d)+.649*cos(.671*x-1.412*d)
    return .012*cos(.447*x+2.176*d+phase)+.009*sin(1.183*x-2.912*d+1.121*phase)+.006*sin(3.273*x+5.139*d+.713*sin(1.216*x))


class Parts(city_parts):
    """A batch with strips, turned profiles and bent pipes."""
    def strip(self,rows,m,closed=False):
        n=len(rows[0])
        self.add([v for row in rows for v in row],
                 [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                  for j in range(len(rows)-1) for i in range(n if closed else n-1)],m)

    def lathe(self,x,y,profile,m,n=8):
        self.strip([[(x+r*cos(2*pi*j/n),y+r*sin(2*pi*j/n),z) for j in range(n)] for z,r in profile],m,True)

    def pipe(self,path,r,m,n=4):
        for u,v in zip(path,path[1:]):
            self.tube(u,v,r,m,n=n)

    def ring(self,x,y,z,r,m='Marina white',band='Life orange',axis=0,n=8):
        """A lifebuoy that hangs on a wall across x, or across y with axis 1."""
        rim=[(x+(r*cos(2*pi*i/n) if axis else 0),y+(0 if axis else r*cos(2*pi*i/n)),z+r*sin(2*pi*i/n)) for i in range(n+1)]
        for i,(u,v) in enumerate(zip(rim,rim[1:])):
            self.tube(u,v,.24*r,band if i%2 else m,n=5)

    def loft(self,low,high,m,top=None):
        """Walls between two outlines of (u, v) at heights w. top closes them."""
        (a,z),(b,h)=low,high
        self.strip([[(*p,z) for p in a],[(*p,h) for p in b]],m,True)
        if top:
            self.face([(*p,h) for p in b],top)


class Spot(Parts):
    """Axes of a boat or a deck inside a shared batch: u ahead, v to port, w up, at scale k.
    pitch lifts the bow, heel the port side."""
    def __init__(self,into,x=0.,y=0.,z=0.,turn=0.,k=1.,pitch=0.,heel=0.):
        super().__init__()
        self.into,self.at=into,(x,y,z)
        c,s,a,b,e,f=cos(turn),sin(turn),cos(heel),sin(heel),cos(pitch),sin(pitch)
        self.axes=[(k*(c*i-s*j),k*(s*i+c*j),k*h) for i,j,h in ((e,0,f),(-b*f,a,b*e),(-a*f,-b,a*e))]
        self.scale=k*(into.scale if isinstance(into,Spot) else 1.)

    def local(self,u,v,w=0.):
        return tuple(o+u*i+v*j+w*h for o,i,j,h in zip(self.at,*self.axes))

    def add(self,vs,fs,m):
        self.into.add([self.local(*v) for v in vs],fs,m)

    def where(self,u,v,w=0.):
        """The same point in camera-axis metres."""
        p=self.local(u,v,w)
        return self.into.where(*p) if isinstance(self.into,Spot) else p


def rounds(q,rows,m,n=5):
    """An upright round body through rings of (u, v, w, radius along u, radius along v)."""
    disc=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    bd.rings(q,[[(u+a*c,v+b*s,w) for c,s in disc] for u,v,w,a,b in rows],m)


def spindle(q,rows,m,n=6):
    """A round body that lies along u, through rings of (u, v, w, half width, half height)."""
    disc=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    bd.rings(q,[[(u,v+a*c,w+b*s) for c,s in disc] for u,v,w,a,b in rows],m)


# --- People ---

def folk(q,u,v,w,turn=0.,pose='stand',tall=None,coat=None,legs=None,hat=None,hands=None,swim=None,brim=False,lean=0.,r=brisa):
    """Somebody who stands at height w, sits on a seat of that height or on the ground, and looks along turn.
    swim is the colour of what a bather wears."""
    f=Spot(q,u,v,w,turn,tall or r.uniform(1.6,1.84),-lean)
    skin=r.choice(tans)
    if swim:
        coat,legs=swim if r.random()<.45 else skin,skin
    coat,legs=coat or r.choice(shirts),legs or r.choice(slacks)
    z=0. if pose=='stand' else -.42
    if pose=='stand':
        step=r.uniform(-.09,.09)
        for s in (-1,1):
            f.tube((s*step,s*.055,0),(0,s*.05,.48),.037,legs,.056,5)
    else:
        for s in (-1,1):
            f.tube((0,s*.055,.045),(.25,s*.07,.055),.053,legs,.044,5)
            f.tube((.25,s*.07,.065),(.47,s*.09,.035) if pose=='ground' else (.28,s*.065,-.2),.042,legs,.031,5)
    rounds(f,[(0,0,z+.44,.075,.098),(0,0,z+.58,.067,.087),(.006,0,z+.76,.071,.122),(0,0,z+.835,.034,.05)],coat)
    if swim and coat==skin:
        rounds(f,[(0,0,z+.41,.083,.106),(0,0,z+.55,.079,.1)],swim)
    for i,s in enumerate((-1,1)):
        x,y,h=hands[i] if hands else (r.uniform(.02,.17),s*.15,.51)
        f.tube((0,s*.12,z+.79),(x,y,z+h),.032,skin if swim or r.random()<.5 else coat,.024,4)
    rounds(f,[(.012,0,z+.82,.03,.032),(.02,0,z+.89,.056,.051),(.016,0,z+.96,.043,.04)],skin)
    rounds(f,[(-.013,0,z+.88,.058,.059),(-.004,0,z+.955,.061,.059),(0,0,z+1.005,.028,.028)],hat or r.choice(locks))
    if brim:
        rounds(f,[(0,0,z+.93,.13,.125),(0,0,z+.952,.12,.115)],hat or 'e8d9b0',7)
    return f


def basker(q,u,v,w,turn,swim=None,prone=False,r=brisa):
    """Somebody stretched out in the sun, head at +u."""
    f=Spot(q,u,v,w,turn,r.uniform(1.62,1.8))
    skin,swim=r.choice(tans),swim or r.choice(swimwear)
    for s in (-1,1):
        f.tube((-.5,s*.06,.035),(-.05,s*.05,.055),.03,skin,.05,5)
        f.tube((.32,s*.12,.05),(.5 if prone else .12,s*.18,.04),.03,skin,.022,4)
    spindle(f,[(-.1,0,.06,.09,.055),(.08,0,.06,.085,.055),(.1,0,.06,.09,.056)],swim)
    spindle(f,[(.1,0,.06,.088,.055),(.3,0,.065,.12,.06),(.4,0,.06,.05,.04)],skin if r.random()<.6 else swim)
    spindle(f,[(.41,0,.06,.045,.045),(.48,0,.07,.055,.058),(.55,0,.065,.03,.035)],r.choice(locks))


def bather(b,x,d,turn,cap,k=None,r=brisa):
    """Head, shoulders and arms at the surface."""
    f=Spot(b,x,d,ripple(x,d)+.006,turn,1.7*(k or metro(d)))
    skin=r.choice(tans)
    spindle(f,[(-.34,0,-.05,.06,.04),(-.12,0,0,.13,.07),(.04,0,.01,.14,.075),(.12,0,0,.05,.05)],skin)
    rounds(f,[(.17,0,.03,.045,.045),(.19,0,.1,.06,.055),(.18,0,.16,.045,.042)],skin,6)
    rounds(f,[(.165,0,.11,.066,.06),(.165,0,.165,.058,.053),(.17,0,.2,.024,.022)],cap,6)
    f.tube((.02,-.15,.03),(.34,-.24,.03),.034,skin,.025,4)
    f.tube((.02,.15,.03),(.2,.33,.02),.034,skin,.025,4)


def angler(q,u,v,w,turn,coat,pose='stand',tall=1.76,hat='e8d9b0',brim=True):
    """An angler with the long rod of the breakwaters."""
    f=folk(q,u,v,w,turn,pose,tall,coat,hat=hat,brim=brim,hands=((.24,-.05,.58),(.33,.05,.64)))
    z=0. if pose=='stand' else -.42
    f.pipe([(.12,0,z+.5),(.95,0,z+1.02),(1.75,0,z+1.45),(2.35,0,z+1.66)],.0115,'Neopreno',3)
    spark(f,2.36,0,z+1.7,.03,'Luz verde')
    return f


# --- Hulls, lines and wakes ---

def hull(q,plan,lines,sole,deck,rake=lambda u,w:0.):
    """A hull with its bow at +u. plan lists (u, half beam) from the stern, lines run up from the keel as
    (share of the beam, height, paint of the strake above)."""
    sides=[[[(u+rake(u,z(u)),s*k*b,z(u)) for u,b in plan] for s in (-1,1)] for k,z,_ in lines]
    for low,top,(_,_,m) in zip(sides,sides[1:],lines):
        q.strip([low[0],top[0]],m)
        q.strip([top[1],low[1]],m)
        for i in (0,-1):
            q.face([low[0][i],top[0][i],top[1][i],low[1][i]],m)
    k=lines[-1][0]
    q.strip([[(u+rake(u,sole(u)),s*k*b,sole(u)) for u,b in plan] for s in (-1,1)],deck)


def sharp(L,B,full=2.6,fine=.76):
    """Half beams of a boat that is pointed at both ends."""
    return [(t*L,B/2*max(.03,1-abs(2*t)**full)**fine) for t in (-.5,-.485,-.45,-.38,-.26,-.1,.1,.26,.38,.45,.485,.5)]


def moor(q,a,b,sag=.3,r=.028):
    """A line that sags between two points."""
    a,b=Vector(a),Vector(b)
    q.pipe([a.lerp(b,i/5)-Vector((0,0,sag*sin(pi*i/5))) for i in range(6)],r,'Cordage',3)


def foam(b,x,d,l,w,a,tone):
    """One sliver of white water that rides on the ripples."""
    c,s=cos(a),sin(a)
    rim=[(x-l*c,d-l*s),(x+w*s,d-w*c),(x+l*c,d+l*s),(x-w*s,d+w*c)]
    z=max(ripple(x,d),sum(ripple(*p) for p in rim)/4)+.012+.0005*(17*len(b.fs)%37)
    b.face([(*p,z) for p in rim],('Espuma','Espuma clara','Espuma fina')[min(2,max(0,int(3*tone)))])


def wake(name,x,d,turn,L,B,n=50,k=None,wide=1.,bow=1.,trail=1.25,bend=0.,gap=0.,churn=3.,reach=1.9):
    """White water at the bow, two waves that open out and a churned trail. gap parts the hulls of a catamaran,
    bend turns the course astern, in radians a length."""
    b,r,k=Parts(),Random(round(100*L+n)),k or metro(d)
    def sliver(u,v,t,l,w,a):
        s=max(0.,-u)
        g=bend*s/L
        if bend and s:
            u,h=-sin(g)*L/bend,-(1-cos(g))*L/bend
            u,v=u-v*sin(g),h+v*cos(g)
        foam(b,*move(x,d,turn,k*u,k*v),k*l,k*w,turn+a+g,t)
    for s in (-1,1):
        for i in range(n):
            t=(i+.8*r.random())/n
            e=(1-.4*t)*r.uniform(.6,1.3)*wide
            sliver((.47-reach*t)*L,s*(gap+B*(.24+1.6*t**.85)*bow)+r.uniform(-.1,.1)*(.3+t)*B,1.15*t+r.uniform(-.05,.15),.95*e,(.05+.045*t)*e,pi-s*atan2(1.6*B*bow,reach*L)+r.uniform(-.06,.06))
    for i in range(round(churn*n)):
        t=r.random()**1.45
        e=(1-.45*t)*r.uniform(.5,1.25)*wide
        sliver(-.49*L-trail*L*t,(gap+.36*B)*r.uniform(-1,1)*(1+.5*t),1.2*t+r.uniform(-.12,.3),.7*e,.07*e,r.uniform(-.13,.13))
    ob=b.draw(name,0,0,0)
    ob.visible_shadow=ob.visible_glossy=False


def banner(name,x,d,z,l,h,tones,turn=wind,n=6,across=False):
    """A flag with its hoist at (x, d) and its top at z, blown out along turn."""
    b,c,s=Parts(),cos(turn),sin(turn)
    def at(i,j):
        t=i/n
        fold=.075*l*t*sin(6.6*t+.8*j/n)
        return x+c*l*t-s*fold,d+s*l*t+c*fold,z-h*j/n-.12*l*t*t
    for i in range(n):
        for j in range(n):
            b.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],tones[(i if across else j)*len(tones)//n])
    b.draw(name,0,0,0)['breeze']=1.


def cloth(q,tack,clew,peak,throat,belly,paint,n=5,m=4):
    """A sail between four corners that fills along belly."""
    t,c,p,h,belly=(Vector(e) for e in (tack,clew,peak,throat,belly))
    def at(i,j):
        a,b=i/n,j/m
        return t.lerp(c,b).lerp(h.lerp(p,b),a)+belly*sin(pi*b**.8)*min(1.,.35+1.6*a)*(1-.35*a)
    for i in range(n):
        for j in range(m):
            q.face([at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)],paint(i,j))


def set_of_sail(turn):
    """The side to which a sail fills on this course, and the angle of its boom."""
    lee=1. if sin(wind-turn)>0 else -1.
    beta=abs(atan2(sin(wind+pi-turn),cos(wind+pi-turn)))
    return lee,min(1.25,max(.2,.5*beta-.12))


def gull(b,x,d,z,turn,k=.6):
    """A gull on stretched wings."""
    q=Spot(b,x,d,z,turn,k)
    spindle(q,[(-.3,0,.02,.02,.02),(-.1,0,0,.08,.07),(.14,0,.02,.07,.07),(.26,0,.04,.04,.04)],'Marina white')
    q.tube((.26,0,.04),(.36,0,.02),.02,'Amarillo',.006,4)
    for s in (-1,1):
        for (u0,v0,w0),(u1,v1,w1),b0,b1,m in (((.1,.05,.04),(.14,.36,.16),.2,.18,'Marina white'),((.14,.36,.16),(-.1,.78,.1),.18,.04,'b4bcc4')):
            q.face([(u0,s*v0,w0),(u0-b0,s*v0,w0),(u1-b1,s*v1,w1),(u1,s*v1,w1)][::s],m)


def perched(q,u,v,w,turn,k=1.):
    """A gull at rest."""
    f=Spot(q,u,v,w,turn,k)
    spindle(f,[(-.34,0,.2,.02,.02),(-.12,0,.22,.1,.09),(.1,0,.25,.09,.1),(.2,0,.3,.04,.04)],'Marina white')
    spindle(f,[(-.4,0,.24,.02,.02),(-.1,0,.3,.105,.05),(.06,0,.32,.06,.03)],'9aa5ae')
    f.tube((.14,0,.28),(.2,0,.44),.055,'Marina white',.05,5)
    f.tube((.22,0,.44),(.34,0,.42),.022,'Amarillo',.01,4)


def shade_of(q,u,v,w,r,h,tones,n=8):
    """A parasol."""
    q.vertical(u,v,w-.05,w+h,.04,'Marina white',n=5)
    for i in range(n):
        a,c=i*2*pi/n+.2,(i+1)*2*pi/n+.2
        e,f=((u+r*cos(t),v+r*sin(t)) for t in (a,c))
        m=tones[i%len(tones)]
        q.face([(*e,w+.8*h),(*f,w+.8*h),(u,v,w+1.02*h)],m)
        q.face([(*e,w+.71*h),(*f,w+.71*h),(*f,w+.8*h),(*e,w+.8*h)],m)


def spark(q,u,v,w,r,m='Bombilla'):
    """A small light, hanging from w."""
    q.add([(u,v,w),(u,v,w-2*r),*((u+.9*r*cos(t*pi/2),v+.9*r*sin(t*pi/2),w-r) for t in range(4))],
          [(0,2+t,2+(t+1)%4) for t in range(4)]+[(1,2+(t+1)%4,2+t) for t in range(4)],m)


def garland(q,a,b,sag,n,r=.085):
    """Bulbs on a wire between two points."""
    a,b=Vector(a),Vector(b)
    at=lambda t:a.lerp(b,t)-Vector((0,0,4*sag*t*(1-t)))
    q.pipe([tuple(at(i/6)) for i in range(7)],.012,'Neopreno',3)
    for i in range(n):
        spark(q,*at((i+.5)/n),r)


# --- The breakwater ---

mole=(8.3,-73.1,radians(-49.5))                         # the middle of its head, u runs towards the land
crown,foot,top=1.9,4.25,1.5


def boulder(q,u,v,w,r,rnd=brisa,tone=None):
    """A quarried block, the hull of a few points, wet and green at the foot."""
    bm,at=bmesh.new(),Vector((u,v,w))
    a,b,c=r*rnd.uniform(.95,1.35),r*rnd.uniform(.75,1.05),r*rnd.uniform(.58,.85)
    tilt=Matrix.Rotation(rnd.uniform(0,2*pi),3,'Z')@Matrix.Rotation(rnd.uniform(-.5,.5),3,'X')@Matrix.Rotation(rnd.uniform(-.4,.4),3,'Y')
    for i in range(8):
        bm.verts.new(at+tilt@Vector([e*(1 if i>>n&1 else -1)*rnd.uniform(.62,1.) for n,e in enumerate((a,b,c))]))
    for i in range(5):
        t=Vector([rnd.gauss(0,1) for _ in range(3)]).normalized()
        bm.verts.new(at+tilt@Vector((a*t.x,b*t.y,c*t.z))*1.04)
    bmesh.ops.convex_hull(bm,input=bm.verts[:])
    tone=tone or rnd.choice(('Escollera clara','Escollera clara','Escollera clara','Escollera rubia','Escollera rubia','Escollera gris'))
    wet=.16+rnd.uniform(-.03,.05)
    def cut(ps,h):
        low,high=[],[]
        for i,j in zip(ps,ps[1:]+ps[:1]):
            (low if i.z<h else high).append(i)
            if (i.z<h)!=(j.z<h):
                k=i.lerp(j,(h-i.z)/(j.z-i.z))
                low.append(k)
                high.append(k)
        return low,high
    for f in bm.faces:
        ps=[p.co.copy() for p in f.verts]
        middle=sum(ps,Vector())/len(ps)
        if (ps[1]-ps[0]).cross(ps[2]-ps[0]).dot(middle-at)<0:
            ps.reverse()
        under,ps=cut(ps,-.09)
        damp,ps=cut(ps,wet) if ps else ([],[])
        green,damp=cut(damp,.4*wet) if damp else ([],[])
        for part,m in ((green,'Verdín'),(damp,'Escollera mojada'),(ps,tone)):
            if len(part)>2:
                q.face([tuple(p) for p in part],m)
    bm.free()


def breakwater():
    p=Parts()
    q=Spot(p,mole[0],mole[1],0.,mole[2])
    long=35.
    # The core, the crown in cast lengths and the round head.
    q.strip([[(u,v,w) for u in (0.,long)] for v,w in ((-foot+.25,-.6),(-crown,1.1),(crown,1.1),(foot-.25,-.6))][::-1],'Sombra de piedra')
    q.lathe(0,0,[(-.6,foot-.25),(1.1,crown)],'Sombra de piedra',20)
    n=12
    for i in range(n):
        a,b=1.2+i*(long-1.2)/n,1.2+(i+1)*(long-1.2)/n
        q.block((a+b)/2,0,top-.21-.006*(i*i%3),b-a-.035,2*crown-.1,.42,('Hormigón','Hormigón viejo','Hormigón')[(i*i+i//3)%3])
        for j in range(2):                             # a kerb to sit on, towards the open sea
            u=a+(b-a)*(j+.5)/2
            q.block(u,-crown+.2,top+.085,(b-a)/2-.12,.27,.21,'Hormigón viejo' if (i+j)%3 else 'Hormigón')
    q.lathe(0,0,[(1.02,crown+.02),(top+.1,crown),(top+.12,crown-.03)],'Hormigón viejo',24)
    q.face([((crown-.03)*cos(pi*i/12),(crown-.03)*sin(pi*i/12),top+.12) for i in range(24)],'Hormigón')
    p.draw('Escollera • coronación',0,0,0)

    # Quarried blocks on the slopes, larger and wetter towards the foot.
    p,rnd=Parts(),Random(815)
    q=Spot(p,mole[0],mole[1],0.,mole[2])
    slope=lambda s:top-.12-(s-crown)*(top+.3)/(foot-crown)
    for row,s in enumerate((2.12,2.66,3.24,3.82,4.3)):
        step=.86+.05*row
        r=(.43,.5,.54,.57,.52)[row]
        for side in (-1,1):
            if side>0 and row in (1,3):
                continue
            for i in range(round(long/step)):
                u=(i+.5*(row%2)+rnd.uniform(-.2,.2))*step
                e=s+rnd.uniform(-.13,.13)
                boulder(q,u,side*e,slope(e)-.06+rnd.uniform(-.07,.1),r*rnd.uniform(.85,1.2),rnd)
        m=round(pi*s/step)
        for i in range(m):                             # round the head
            t=pi/2+pi*(i+.5+rnd.uniform(-.2,.2))/m
            e=s+rnd.uniform(-.13,.13)
            boulder(q,e*cos(t),e*sin(t),slope(e)-.06+rnd.uniform(-.07,.1),r*rnd.uniform(.85,1.2),rnd)
    for u,v,w in ((-5.1,-1.3,-.1),(-4.9,1.7,-.14),(2.2,-5.,-.12),(7.7,-5.05,-.1),(15.4,-5.1,-.12),(-3.3,-4.1,-.06)):
        boulder(q,u,v,w,rnd.uniform(.4,.55),rnd)
    # Two cast cubes with flat tops where anglers stand close to the water.
    for u,v,w,a in ((4.55,-3.35,.32,.2),(-3.05,-1.95,.36,.5)):
        Spot(q,u,v,w,a).block(0,0,0,1.15,1.05,.95,'Hormigón')
    stones=BVHTree.FromPolygons([tuple(v) for v in p.vs],[tuple(f) for f in p.fs])
    p.draw('Escollera • bloques',0,0,0)

    b,rnd=Parts(),Random(77)
    for i in range(190):                               # broken water at the foot, drawn out by the swell
        if i%2:
            t=pi/2+pi*rnd.random()
            e=foot+rnd.uniform(.2,.6)
            u,v=e*cos(t),e*sin(t)
        else:
            u,v=rnd.uniform(0,long),-foot-rnd.uniform(.2,.6)
        x,d=move(*mole,u,v)
        foam(b,x,d,rnd.uniform(.08,.24),rnd.uniform(.007,.016),rnd.uniform(-.35,.25),rnd.random())
    ob=b.draw('Escollera • espuma',0,0,0)
    ob.visible_shadow=ob.visible_glossy=False
    return stones


def green_light():
    """The light at the end of the breakwater, green for those who come in from the sea."""
    p=Parts()
    q=Spot(p,mole[0],mole[1],top+.11,mole[2]+.35,metro(mole[1]))
    q.lathe(0,0,[(0,1.62),(.5,1.55),(.55,1.4)],'Lime',16)
    q.lathe(0,0,[(.55,1.4),(.56,1.)],'Hormigón',16)
    body=lambda w:1.06-.056*w
    for a,b,m in ((.5,2.55,'Verde faro'),(2.55,3.75,'Lime'),(3.75,5.35,'Verde faro')):
        q.lathe(0,0,[(a,body(a)),(b,body(b))],m,16)
    q.lathe(0,0,[(5.2,body(5.2)),(5.4,1.24),(5.55,1.28),(5.56,.5)],'Lime',16)
    for i in range(12):                                # gallery rail
        a,b=i*pi/6,(i+1)*pi/6
        q.vertical(1.2*cos(a),1.2*sin(a),5.5,6.45,.026,'Marina white',n=3)
        for w in (6.,6.45):
            q.tube((1.2*cos(a),1.2*sin(a),w),(1.2*cos(b),1.2*sin(b),w),.026,'Marina white',n=3)
    q.lathe(0,0,[(5.55,.62),(5.95,.62)],'Verde faro',12)
    q.lathe(0,0,[(5.95,.55),(6.85,.55)],'Luz verde',10)
    for i in range(5):
        a=i*2*pi/5
        q.vertical(.58*cos(a),.58*sin(a),5.95,6.85,.035,'Verde faro',n=4)
    q.lathe(0,0,[(6.83,.74),(6.92,.76),(7.2,.52),(7.42,.14)],'Verde faro',12)
    rounds(q,[(0,0,7.4,.1,.1),(0,0,7.52,.14,.14),(0,0,7.66,.08,.08)],'Lime',7)
    q.vertical(0,0,7.6,8.7,.022,'Steel',n=4)
    # A door towards the quay, two small windows and the ladder.
    f=Spot(q,0,0,0,-2.05)
    f.block(1.,0,1.5,.16,.78,1.85,'Lime')
    f.block(1.05,0,1.46,.12,.6,1.7,'Teak')
    f.block(.86,0,4.35,.2,.34,.5,'Camarote')
    f.block(1.35,0,.42,.6,.9,.2,'Hormigón')
    p.draw('Faro verde',0,0,0)
    flood('Faro verde • linterna',xyz(*q.where(0,-1.,6.4)),12.,.3,'74ffbe')


def ashore(q,u,v,turn=0.):
    """Real metres on the crown of the breakwater."""
    x,d=move(*mole,u,v)
    return Spot(q,u,v,top+.004,turn,metro(d))


def cat(q,u,v,w,turn,coat):
    f=Spot(q,u,v,w,turn)
    spindle(f,[(-.2,0,.12,.07,.09),(-.08,0,.15,.1,.14),(.08,0,.2,.07,.1),(.16,0,.28,.04,.05)],coat)
    spindle(f,[(.1,0,.36,.05,.05),(.17,0,.36,.065,.06),(.24,0,.35,.035,.035)],coat,5)
    for s in (-1,1):
        f.tube((.15,s*.04,.4),(.15,s*.05,.48),.02,coat,.004,3)
        f.tube((.1,s*.045,.16),(.13,s*.045,0),.022,coat,n=3)
    f.pipe([(-.22,0,.08),(-.36,.1,.05),(-.42,.24,.05)],.022,coat,3)


def bicycle(q,u,v,w,turn,paint,lean=.12):
    """A bicycle on its stand."""
    f=Spot(q,u,v,w,turn)
    p=lambda x,z,y=0.:(x,y+lean*z,z)
    for c in (-.53,.53):
        f.strip([[p(c+a*cos(i*pi/5),.345+a*sin(i*pi/5),y) for i in range(10)] for a,y in ((.3,-.02),(.345,-.02),(.345,.02),(.3,.02))],'Neopreno',True)
    for a,b,r in (((-.53,.345),(-.06,.3),.018),((-.06,.3),(-.2,.88),.022),((-.06,.3),(.36,.78),.024),((-.12,.55),(.34,.86),.02),((-.53,.345),(-.15,.7),.016),((.53,.345),(.32,1.05),.022)):
        f.tube(p(*a),p(*b),r,paint,n=4)
    f.tube(p(.27,1.08,-.27),p(.27,1.08,.27),.02,'Neopreno',n=4)
    f.block(*p(-.22,.93),.27,.16,.07,'Teak')
    f.block(*p(.5,.9),.3,.36,.24,'c49a63')


def rod_rest(q,u,v,w,turn):
    """Two rods left to fish for themselves."""
    f=Spot(q,u,v,w,turn)
    for s in (-.35,.35):
        spark(f,2.52,s,3.6,.045,'Luz verde')
        f.tube((0,s,0),(.12,s*.7,.95),.02,'Steel',n=3)
        f.pipe([(-.35,s*.8,.1),(.12,s*.72,.98),(1.7,s*.9,2.9),(2.5,s,3.55)],.02,'Neopreno',3)
    f.tube((.12,-.42,.9),(.12,.42,.9),.02,'Steel',n=3)


def folding_chair(q,u,v,w,turn,m):
    f=Spot(q,u,v,w,turn)
    f.block(0,0,.4,.46,.5,.04,m)
    f.face([(-.22,-.25,.42),(-.22,.25,.42),(-.36,.25,.92),(-.36,-.25,.92)][::-1],m)
    f.face([(-.23,-.25,.42),(-.23,.25,.42),(-.37,.25,.92),(-.37,-.25,.92)],m)
    for s in (-1,1):
        f.tube((-.24,s*.24,0),(.22,s*.24,.4),.018,'Steel',n=3)
        f.tube((.22,s*.24,0),(-.24,s*.24,.4),.018,'Steel',n=3)


def on_the_breakwater(stones):
    """Anglers, walkers and cats between the light and the land."""
    def height(u,v):
        """The top of the stones at a place beside the crown."""
        x,d=move(*mole,u,v)
        hit=stones.ray_cast(Vector((x,d,4.)),Vector((0,0,-1)))[0]
        return hit.z if hit else 0.
    p=Parts()
    m=Spot(p,mole[0],mole[1],0.,mole[2])
    for u in (4.4,11.6,18.8,26.):                      # lanterns along the harbour side
        lamp_post(m,u,crown-.28,top,2.5,.95)
    for u in (2.6,8.2,14.9,21.5,28.):                  # bollards
        m.lathe(u,crown-.24,[(top,.12),(top+.17,.085),(top+.2,.13),(top+.27,.12),(top+.29,.0)],'Wrought iron',8)
    q=ashore(m,2.05,1.35)
    q.block(0,0,.6,.1,.1,1.2,'Marina white')
    q.ring(-.09,0,1.05,.32)
    # The camp of two old friends: parasol, chairs, a cool box and rods at rest.
    q=ashore(m,3.35,-.55)
    shade_of(q,0,0,0,1.45,2.35,('Linen','Sea blue'))
    folding_chair(q,.55,-.5,0,-pi/2-.1,'Turquesa')
    folding_chair(q,-.75,-.45,0,-pi/2+.2,'Red cloth')
    folk(q,.55,-.5,.43,-pi/2-.1,'sit',coat='fbf6ea',hat='e8d9b0',brim=True)
    q.block(-.1,.25,.2,.62,.4,.4,'Marina white')
    q.block(-.1,.25,.43,.64,.42,.08,'Sea blue')
    q.vertical(-.2,.25,.47,.72,.085,'Bombilla',.06,6)
    q.lathe(1.25,-.9,[(0,.13),(.3,.17)],'Amarillo',8)
    rod_rest(q,.2,-1.75,.0,-pi/2)
    angler(q,-1.55,-1.65,.0,-pi/2-.2,'2f6aa3')
    # Anglers on the kerb and on the cast blocks by the water.
    angler(ashore(m,7.2,-crown+.22),0,0,.44,-pi/2+.25,'d2452f','sit')
    folk(ashore(m,7.75,-crown+.22),0,0,.44,-pi/2-.1,'sit',tall=1.3,coat='f0b63c')
    q=ashore(m,8.3,-1.1)
    q.lathe(0,0,[(0,.13),(.3,.17)],'2f6aa3',8)
    angler(Spot(m,4.6,-3.45,.8,-pi/2-.35,metro(mole[1])),0,0,0,0.,'3f8f80')
    f=Spot(m,-3.15,-2.05,.84,pi+.55,metro(mole[1]))
    angler(f,.15,0,0,0.,'e58c6c')
    f.lathe(-.5,.55,[(0,.13),(.3,.17)],'d2452f',8)
    angler(ashore(m,13.4,-crown+.22),0,0,.44,-pi/2-.2,'5b86ad','sit',hat='2f6aa3')
    angler(ashore(m,17.6,-1.25),0,0,0,-pi/2+.3,'fbf6ea')
    q=ashore(m,16.7,-1.05)
    q.block(0,0,.17,.5,.34,.34,'Turquesa')
    q.block(0,0,.36,.52,.36,.05,'Marina white')
    # An evening walk to the light and back.
    for u,v,t,coat,tall in ((6.1,.75,pi,'c65878',1.64),(6.05,.35,pi+.05,'fbf6ea',1.78),(10.3,.5,.1,'3f8f80',1.7),(10.55,-.05,.0,'f0b63c',1.18),
                            (10.4,.95,-.1,'2f6aa3',1.8),(14.7,.3,pi-.1,'e3d3b0',1.74),(20.1,.55,0.,'d2452f',1.72),(20.2,-.1,.1,'fbf6ea',1.66),(24.3,.2,pi,'5b86ad',1.78)):
        folk(ashore(m,u,v),0,0,0,t,coat=coat,tall=tall)
    q=ashore(m,12.4,1.25)                              # a bench that looks out to sea
    q.block(0,0,.45,1.9,.42,.06,'Teak')
    q.block(0,.24,.78,1.9,.05,.32,'Teak')
    for s in (-.75,.75):
        q.block(s,.02,.21,.08,.4,.42,'Wrought iron')
        q.block(s,.25,.62,.06,.06,.4,'Wrought iron')
    folk(q,-.4,-.02,.48,-pi/2+.15,'sit',coat='e3d3b0',hat='8f8982')
    folk(q,.25,-.02,.48,-pi/2+.05,'sit',coat='c65878',hat='d8d2c8')
    bicycle(ashore(m,4.75,crown-.55),0,0,0,.15,'Turquesa')
    bicycle(ashore(m,16.1,crown-.45),0,0,0,2.95,'Signal red')
    bicycle(ashore(m,16.5,crown-.75),0,0,0,3.1,'2c3a4d')
    q=ashore(m,9.1,crown-.6)                           # a net and pots left to dry
    nets(q,0,0,0,.95,.7,.42,'Red verde',8)
    for u,v,w in ((1.5,.1,0),(2.15,.2,0),(1.8,.14,.42)):
        q.lathe(u,v,[(w,.3),(w+.38,.3),(w+.4,.0)],'Cordage',8)
        q.lathe(u,v,[(w+.15,.31),(w+.2,.31)],'Red de pesca',8)
    angler(ashore(m,21.1,-crown+.22),0,0,.44,-pi/2+.3,'c65878','sit')
    cat(ashore(m,1.75,-1.2),0,0,.25,2.4,'d98a42')
    cat(ashore(m,9.35,.4),0,0,0,-1.9,'3a332e')
    cat(Spot(m,6.35,-2.75,height(6.35,-2.75)-.015,-1.2,.47),0,0,0,0.,'8f8a80')
    for u,v,t in ((-4.1,.7,2.7),(-3.2,1.9,1.4),(9.9,-3.5,-2.2),(12.2,-4.1,-1.5),(17.3,-3.9,.6)):
        perched(m,u,v,height(u,v)-.05,t,.62)
    p.draw('Escollera • pescadores y paseantes',0,0,0)
    flood('Escollera • farola',xyz(*m.where(11.5,crown-.55,top+2.)),46.,.34,'ffb765')


# --- The ferry to the island ---

def outline(low,high,t):
    return [(a+(c-a)*t,b+(d-b)*t) for (a,b),(c,d) in zip(low,high)]


def catamaran(q,r=brisa):
    """Two slender hulls, a saloon behind a band of windows, a wheelhouse and a sun deck with benches and an awning."""
    plan=[(-12.3,.98),(-9.5,1.06),(-4.,1.1),(1.5,1.08),(5.5,.93),(8.5,.64),(10.6,.34),(11.8,.13),(12.3,.03)]
    sheer=lambda u:1.95+.45*max(0.,u/12.3)**2
    rake=lambda u,w:.42*max(0.,w)*max(0.,u/12.3)**5
    for s in (-1,1):
        h=Spot(q,0,s*3.2)
        hull(h,plan,[(.5,lambda u:-.75,'Patente azul'),(.86,lambda u:.05,'Patente azul'),(.89,lambda u:.24,'Marina white'),(.955,lambda u:.5*sheer(u),'Sea blue'),
                     (.975,lambda u:.5*sheer(u)+.36,'Turquesa'),(.98,lambda u:.5*sheer(u)+.46,'Marina white'),(1.,sheer,'')],sheer,'Cubierta azul',rake)
        h.pipe([(u+rake(u,1.8),1.02*b*s,sheer(u)-.12) for u,b in plan[:-1]],.06,'Neopreno',4)
        h.block(7.6,0,sheer(7.6)+.05,.9,.62,.1,'Sea blue')
        h.pipe([(9.4,-.2,sheer(9.4)),(9.4,-.2,sheer(9.4)+.3),(9.4,.2,sheer(9.4)+.3),(9.4,.2,sheer(9.4))],.05,'Steel',4)
        rail=[(u+rake(u,2.),.86*b*s,sheer(u)) for u,b in plan if u>5.]
        for a,b in zip(rail,rail[1:]):
            h.tube((a[0],a[1],a[2]),(a[0],a[1],a[2]+.95),.03,'Steel',n=4)
            h.tube((a[0],a[1],a[2]+.95),(b[0],b[1],b[2]+.95),.032,'Steel',n=4)
            h.tube((a[0],a[1],a[2]+.5),(b[0],b[1],b[2]+.5),.022,'Steel',n=3)
    # The bridge deck between the hulls.
    q.loft(([(-11.9,-2.35),(8.1,-2.35),(8.1,2.35),(-11.9,2.35)],1.12),([(-11.9,-2.35),(9.3,-2.35),(9.3,2.35),(-11.9,2.35)],1.9),'Marina white','Cubierta azul')
    q.face([(-11.9,-2.35,1.12),(-11.9,2.35,1.12),(8.1,2.35,1.12),(8.1,-2.35,1.12)],'Marina white')
    q.tube((9.2,-2.3,2.75),(9.2,2.3,2.75),.032,'Steel',n=4)
    for v in (-1.5,0,1.5):
        q.vertical(9.2,v,1.9,2.75,.03,'Steel',n=4)
    # The saloon.
    low=[(-8.6,-4.05),(3.9,-4.05),(6.7,-2.5),(6.7,2.5),(3.9,4.05),(-8.6,4.05)]
    high=[(-8.6,-3.92),(2.8,-3.92),(4.8,-2.3),(4.8,2.3),(2.8,3.92),(-8.6,3.92)]
    level=lambda w,e=0.:[(u*(1+e*(u>0)*.02),v*(1+e*.006)) for u,v in outline(low,high,(w-1.9)/2.6)]
    q.loft((level(1.9),1.9),(level(2.72),2.72),'Marina white')
    q.loft((level(2.72,-1),2.72),(level(3.95,-1),3.95),'Camarote')
    q.loft((level(3.95),3.95),(level(4.5),4.5),'Marina white')
    for w,o in ((2.74,1),(3.93,1)):
        a=[(*p,w) for p in level(w)]
        q.pipe(a[:-1]+[a[-1]],.05,'Marina white',4)
    for i,m in ((0,7),(1,2),(2,3),(3,2),(4,7)):        # mullions
        a,b,c,d=level(2.72)[i],level(2.72)[i+1],level(3.95)[i],level(3.95)[i+1]
        for j in range(m+(i==4)):
            t=j/m
            e=lambda p,s:tuple(o+(n-o)*t for o,n in zip(p,s))
            q.tube((*e(a,b),2.72),(*e(c,d),3.95),.065,'Marina white',n=4)
    for s in (-1,1):                                   # two waves of paint along the side
        for ring,m in (([(-8.5,2.02),(3.3,2.2),(3.75,2.36),(-8.5,2.42)],'Sea blue'),([(-8.5,2.47),(1.6,2.44),(2.,2.5),(-8.5,2.66)],'Turquesa')):
            q.face([(u,s*4.085,w) for u,w in ring][::-s],m)
    q.block(-8.62,1.2,2.95,.06,.95,1.95,'Gallery glass')
    # The sun deck on its posts, the rail with the passengers' elbows on it.
    deck=[(-11.7,-4.2),(3.1,-4.2),(5.2,-2.45),(5.2,2.45),(3.1,4.2),(-11.7,4.2)]
    q.loft((deck,4.44),(deck,4.6),'Marina white','Cubierta azul')
    q.face([(*p,4.44) for p in deck[::-1]],'Marina white')
    for s in (-1,1):
        for u in (-11.4,-10.):
            q.vertical(u,s*3.95,1.9,4.44,.06,'Marina white',n=5)
    way=[(5.1,-2.4),(3.05,-4.1),(-11.6,-4.1),(-11.6,4.1),(3.05,4.1),(5.1,2.4),(5.1,-2.4)]
    for a,b in zip(way,way[1:]):
        n=max(1,round(hypot(b[0]-a[0],b[1]-a[1])/1.5))
        for j in range(n):
            t=j/n
            q.vertical(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,4.6,5.65,.03,'Marina white',n=4)
        for w,e in ((5.65,.04),(5.3,.022),(4.95,.022)):
            q.tube((*a,w),(*b,w),e,'Marina white',n=4)
    for u in (-2.2,-9.2):
        for s in (-1,1):
            q.ring(u,s*4.17,5.15,.36,axis=1)
    for u in (-6.6,-5.2,-3.8):                         # life rafts in their drums
        for s in (-1,1):
            q.tube((u-.55,s*4.4,4.86),(u+.55,s*4.4,4.86),.27,'Marina white',n=8)
            q.block(u,s*4.4,4.86,.1,.58,.58,'Sea blue')
    # The wheelhouse, its roof, the radar mast.
    low=[(.3,-1.95),(3.,-1.95),(4.3,-1.25),(4.3,1.25),(3.,1.95),(.3,1.95)]
    high=[(.3,-1.75),(2.5,-1.75),(3.4,-1.05),(3.4,1.05),(2.5,1.75),(.3,1.75)]
    level=lambda w:outline(low,high,(w-4.6)/2.4)
    q.loft((level(4.6),4.6),(level(5.62),5.62),'Marina white')
    q.loft((level(5.62),5.62),(level(6.62),6.62),'Camarote')
    q.loft((level(6.62),6.62),(level(7.),7.),'Marina white')
    for i,m in ((0,2),(1,1),(2,3),(3,1),(4,2)):
        a,b,c,d=level(5.62)[i],level(5.62)[i+1],level(6.62)[i],level(6.62)[i+1]
        for j in range(m+(i==4)):
            t=j/m
            q.tube((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,5.62),(c[0]+(d[0]-c[0])*t,c[1]+(d[1]-c[1])*t,6.62),.06,'Marina white',n=4)
    lid=[(-.2,-2.1),(2.8,-2.1),(3.95,-1.3),(3.95,1.3),(2.8,2.1),(-.2,2.1)]
    q.loft((lid,6.98),(lid,7.14),'Sea blue','Marina white')
    q.block(1.1,0,7.3,1.1,1.5,.3,'Marina white')
    for s in (-1,1):
        q.tube((.75,s*.62,7.4),(.35,s*.42,9.1),.055,'Marina white',n=5)
        q.block(1.4,s*2.12,7.24,.3,.1,.2,'Luz roja' if s>0 else 'Luz verde')
    q.tube((.35,-.75,9.1),(.35,.75,9.1),.05,'Marina white',n=5)
    q.tube((.6,-.95,8.4),(.6,.95,8.4),.085,'Marina white',n=5)
    q.vertical(.35,0,9.1,10.1,.03,'Marina white',n=4)
    q.vertical(.35,0,10.1,10.3,.085,'Bombilla',n=6)
    q.vertical(.35,.7,9.1,11.2,.014,'Marina white',n=3)
    rounds(q,[(1.3,-.5,7.45,.2,.2),(1.3,-.5,7.75,.3,.3),(1.3,-.5,8.,.12,.12)],'Marina white',8)
    # The awning.
    span=[-3.55+7.1*i/6 for i in range(7)]
    lift=lambda v:7.12-.28*(v/3.55)**2
    for i in range(6):
        u0,u1=-6.1+i*1.,-5.1+i*1.
        m='Linen' if 0<i<5 else 'Sea blue'
        q.strip([[(u0,v,lift(v)) for v in span],[(u1,v,lift(v)) for v in span]][::-1],m)
        for s in (-1,1):
            q.face([(u0,s*3.56,6.84),(u1,s*3.56,6.84),(u1,s*3.56,6.58),(u0,s*3.56,6.58)][::s],'Sea blue' if i%2 else 'Linen')
    for u in (-6.,-3.1,-.25):
        for s in (-1,1):
            q.vertical(u,s*3.5,4.6,6.84,.04,'Marina white',n=5)
        q.pipe([(u,v,lift(v)-.03) for v in span],.03,'Marina white',3)
        q.vertical(u+.2,0,6.86,7.04,.09,'Bombilla',n=6)
    q.tube((-11.6,0,4.6),(-12.1,0,8.1),.04,'Marina white',n=5)
    for s in (-1,1):
        garland(q,(-6.,s*3.62,6.55),(-.25,s*3.62,6.55),.05,8,.08)
    # Benches and passengers.
    for i,u in enumerate((-10.7,-9.2,-7.7,-5.1,-3.6,-2.1)):
        for s in (-1,1):
            q.block(u,s*2.1,4.99,.46,2.9,.07,'Turquesa')
            q.block(u-.26,s*2.1,5.3,.06,2.9,.5,'Turquesa')
            for e in (-1.2,1.2):
                q.block(u-.05,s*2.1+e,4.8,.3,.06,.36,'Marina white')
            for j in range(4):
                if r.random()<.66:
                    folk(q,u+.02,s*(.95+.76*j)+r.uniform(-.06,.06),5.04,r.uniform(-.45,.45),'sit',tall=r.choice((None,None,None,1.3)),brim=r.random()<.25)
    for u,t in ((-11.2,1.4),(-8.4,1.7),(-6.4,1.5),(-5.9,1.8),(-.9,1.5),(1.6,1.3)):
        folk(q,u,3.78,4.6,t,hands=((.24,-.13,.62),(.24,.13,.62)))
    folk(q,3.9,2.2,4.6,.5,hands=((.05,-.2,1.02),(.24,.13,.62)))
    folk(q,3.95,-.6,4.6,.1,tall=1.3)
    folk(q,7.8,.9,1.9,.6,coat='fbf6ea',legs='2c3a4d',hands=((.25,-.05,.55),(.25,.08,.5)))
    folk(q,-10.8,3.2,1.95,1.6,coat='fbf6ea',legs='2c3a4d')
    folk(q,-9.7,2.9,1.95,1.9)


# --- Boats of the coast ---

def nets(q,u,v,w,a,b,h,m='Red de pesca',corks=9,r=brisa):
    """A net thrown down in folds, with its corks."""
    n=9
    bd.rings(q,[[(u+a*k*r.uniform(.85,1.1)*cos(2*pi*i/n),v+b*k*r.uniform(.85,1.1)*sin(2*pi*i/n),w+h*(t+r.uniform(-.08,.08)*(0<t<1)))
                 for i in range(n)] for t,k in ((-.1,1.),(.36,.95),(.7,.72),(.95,.36),(1.,.08))],m)
    for i in range(corks):
        c=i*2.399
        k=.35+.6*i/corks
        rounds(q,[(u+a*k*cos(c),v+b*k*sin(c),w+h*(1.12-k*k*.8)+z,e,e) for z,e in ((-.06,.02),(0,.075),(.06,.02))],'Amarillo' if i%3 else 'Linen')


def fishing_boat(q,r=brisa):
    """A wooden boat of the coast, sharp at both ends: nets forward, the wheelhouse amidships, a striped awning over the stern."""
    L,B=10.4,3.5
    plan=sharp(L,B,2.7,.74)
    rim=lambda u:1.02+.66*abs(2*u/L)**2.3+.22*max(0.,2*u/L)**2
    rake=lambda u,w:.2*w*(2*u/L)**5
    hull(q,plan,[(.52,lambda u:-.5,'Patente'),(.85,lambda u:.04,'Patente'),(.88,lambda u:.17,'Marina white'),(.965,lambda u:rim(u)-.5,'Marina white'),(.985,lambda u:rim(u)-.42,'Sea blue'),
                 (1.,lambda u:rim(u)-.13,'Amarillo'),(1.045,lambda u:rim(u)-.09,'Barniz'),(1.045,lambda u:rim(u)+.05,'Barniz'),(.93,lambda u:rim(u)+.05,'Marina white'),(.9,lambda u:.5,'')],
         lambda u:.5,'Planking',rake)
    q.pipe([(.462*L,0,-.4),(.5*L,0,.55),(.5*L+.36,0,1.75),(.5*L+.42,0,2.2)],.085,'Marina white',6)
    rounds(q,[(.5*L+.42,0,2.14,.1,.1),(.5*L+.43,0,2.24,.15,.13),(.5*L+.44,0,2.42,.11,.1)],'Signal red',6)
    q.pipe([(-.462*L,0,-.4),(-.5*L,0,.55),(-.5*L-.3,0,1.68)],.08,'Marina white',6)
    fore=[(u,b) for u,b in plan if u>.2*L]
    q.strip([[(u+rake(u,rim(u)),s*.9*b,rim(u)-.08) for u,b in fore] for s in (-1,1)],'Planking')
    # The wheelhouse.
    u,l,b,z=.55,2.3,1.95,.5
    q.block(u,0,z+.6,l,b,1.2,'Marina white')
    q.block(u,0,z+1.52,l-.06,b-.06,.66,'Camarote')
    q.block(u,0,z+1.9,l+.02,b+.02,.14,'Marina white')
    for s in (-1,1):
        for i in range(4):
            q.block(u+l*(i/3-.5)*.985,s*(b/2-.012),z+1.52,.12,.06,.68,'Marina white')
        for i in (-1,0,1):
            q.block(u+s*(l/2-.012),i*(b/2-.06),z+1.52,.06,.11,.68,'Marina white')
        q.block(u,s*(b/2+.02),z+.42,l+.05,.05,.3,'Sea blue')
    q.block(u,0,z+2.03,l+.5,b+.4,.12,'Sea blue')
    q.block(u,0,z+2.11,l+.3,b+.2,.06,'Marina white')
    q.ring(u-.2,-b/2-.08,z+.86,.27,axis=1)
    q.ring(u-.2,b/2+.08,z+.86,.27,axis=1)
    q.block(u+.5,.3,z+2.26,.7,.5,.26,'Life orange')
    # Mast and derrick with the working lamps.
    m=u+l/2+.55
    q.vertical(m,0,.5,6.4,.085,'Barniz',.05,7)
    q.tube((m,0,2.4),(m+2.3,.25,4.3),.05,'Barniz',.035,6)
    q.tube((m+2.3,.25,4.3),(m,0,6.1),.014,'Rubber',n=3)
    for e in ((5.,0,1.8),(-1.2,1.55,1.),(-1.2,-1.55,1.)):
        q.tube((m,0,6.1),e,.014,'Rubber',n=3)
    q.tube((m,-.6,5.3),(m,.6,5.3),.03,'Barniz',n=4)
    for s in (-.55,.55):
        q.vertical(m,s,5.05,5.25,.09,'Bombilla',.05,6)
    q.vertical(m,0,6.4,6.58,.07,'Bombilla',n=6)
    # The striped awning over the after deck.
    half=lambda u:1.5-.5*((-1.-u)/3.9)**2
    lift=lambda u,t:2.52-.06*(-1.-u)-.34*t*t
    n=7
    for i in range(n):
        u0,u1=-.75-4.05*i/n,-.75-4.05*(i+1)/n
        rows=[[(e,half(e)*t,lift(e,t)) for t in (-1,-.7,-.35,0,.35,.7,1)] for e in (u1,u0)]
        q.strip(rows[::-1],'Sea blue' if i%2 else 'Linen')
        for s in (-1,1):
            e=[(u1,s*half(u1),lift(u1,1)),(u0,s*half(u0),lift(u0,1)),(u0,s*half(u0),lift(u0,1)-.24),(u1,s*half(u1),lift(u1,1)-.24)]
            q.face(e[::s],'Sea blue' if i%2 else 'Linen')
    for e in (-.9,-2.7,-4.7):
        for s in (-1,1):
            q.tube((e,s*min(half(e),1.42 if e>-3 else .8),.95),(e,s*half(e)*.99,lift(e,1)),.032,'Steel',n=4)
    q.vertical(-2.6,0,2.2,2.42,.085,'Bombilla',n=6)
    # Winch, crates, nets, fenders and the crew.
    q.tube((3.05,-.62,1.5),(3.05,.62,1.5),.2,'Steel',n=8)
    for s in (-.62,.62):
        q.tube((3.05,s-.05,1.5),(3.05,s+.05,1.5),.31,'Pine green',n=9)
    nets(q,3.95,.1,rim(3.95)-.1,.72,.6,.62)
    nets(q,-1.35,-.75,.5,.62,.5,.6,'Red verde',7)
    for x,y,h,c in ((-2.5,.85,.66,'2f6aa3'),(-2.5,.85,.95,'fbf6ea'),(-3.2,.75,.66,'f08a3c'),(1.95,-1.05,.66,'fbf6ea')):
        q.block(x,y,h,.62,.42,.27,c)
    for x in (-2.2,.6,2.9):
        y=-(B/2*max(.03,1-abs(2*x/L)**2.7)**.74+.13)
        q.tube((x-.02,y,.78),(x-.02,y+.02,rim(x)+.03),.016,'Cordage',n=3)
        q.ring(x,y,.62,.26,'Rubber','Rubber',1)
    folk(q,-4.05,.05,.5,.1,coat='2f6aa3',hat='2c3a4d',hands=((.1,-.16,.5),(-.18,.05,.46)))
    folk(q,2.35,-.75,.5,.6,coat='f0b63c',legs='f0b63c')
    folk(q,3.95,-.72,rim(3.9)-.08,1.2,'ground',coat='fbf6ea',hat='e8d9b0',brim=True)
    folk(q,-2.7,-.6,.5,-.9,coat='d2452f')


def lateen_boat(q,turn,r=brisa):
    """A small llaüt with her lateen sail set, a man at the tiller and two at the rail."""
    L,B=7.4,2.5
    plan=sharp(L,B,2.5,.78)
    rim=lambda u:.66+.46*abs(2*u/L)**2.2+.1*u/L
    rake=lambda u,w:.26*(2*u/L)**3*(w-.2)
    hull(q,plan,[(.4,lambda u:-.42,'Patente'),(.8,lambda u:.06,'Patente'),(.84,lambda u:.15,'Marina white'),(.97,lambda u:rim(u)-.3,'Sea green'),(1.,lambda u:rim(u)-.08,'Barniz'),
                 (1.05,lambda u:rim(u)-.04,'Barniz'),(1.05,lambda u:rim(u)+.05,'Barniz'),(.92,lambda u:rim(u)+.05,'Barniz'),(.84,lambda u:.24,'')],lambda u:.24,'Planking',rake)
    for part in ([(u,b) for u,b in plan if u>.18*L],[(u,b) for u,b in plan if u<-.22*L]):
        q.strip([[(u+rake(u,rim(u)),s*.92*b,rim(u)-.05) for u,b in part] for s in (-1,1)],'Planking')
    q.pipe([(.46*L,0,-.4),(.5*L,0,.45),(.5*L+.34,0,1.62)],.075,'Marina white',6)
    rounds(q,[(.5*L+.35,0,1.58,.09,.09),(.5*L+.36,0,1.66,.14,.12),(.5*L+.37,0,1.82,.1,.09)],'Sea green',6)
    q.pipe([(-.46*L,0,-.4),(-.5*L,0,.45),(-.5*L-.24,0,1.35)],.07,'Marina white',6)
    q.block(-.5*L-.3,0,.35,.36,.07,1.3,'Sea green')
    q.vertical(-.5*L-.24,0,1.36,1.62,.08,'Bombilla',.05,6)
    q.tube((-.5*L-.28,0,1.12),(-2.5,.1,1.2),.032,'Barniz',n=4)
    for u in (-1.5,.3,1.25):
        q.block(u,0,.6,.28,2.05-.1*abs(u),.06,'Barniz')
    lee,_=set_of_sail(turn)
    q.tube((.6,0,.2),(.95,0,4.),.075,'Barniz',.05,6)
    low,high,clew=Vector((3.75,.12*lee,1.2)),Vector((-2.4,.75*lee,8.3)),Vector((-2.9,1.7*lee,1.5))
    yard=lambda t:low.lerp(high,t)+Vector((.14*sin(t*pi),0,.2*sin(t*pi)))
    q.pipe([tuple(yard(t/7)) for t in range(8)],.055,'Barniz',5)
    n,m=10,7
    def at(i,j):
        s,t=.01+.985*i/n,j/m
        p=yard(s).lerp(clew,t)
        return p+Vector((0,lee*5.2*t*(1-t)*(1-s)*(.25+s)*1.2,0))
    for i in range(n):
        for j in range(m-1):
            q.face([at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)],'Linen' if i in (3,4) else 'Sailcloth')
        q.face([at(i,m-1),at(i+1,m-1),tuple(clew)],'Linen' if i in (3,4) else 'Sailcloth')
    q.tube(tuple(clew),(-2.6,.6*lee,.95),.02,'Cordage',n=3)
    for s in (-1,1):
        q.tube((.95,0,3.85),(-.3,s*1.14,.8),.018,'Cordage',n=3)
    folk(q,-2.75,-.15*lee,.95,.1,'sit',coat='2f6aa3',hat='e8d9b0',brim=True,hands=((.1,-.2,.55),(-.1,.2,.55)))
    folk(q,-.9,-.85*lee,.84,lee*pi/2,'sit',coat='fbf6ea')
    folk(q,-.1,-.88*lee,.84,lee*pi/2+.2,'sit',coat='d2452f')


# --- The sailing school ---

def optimist(q,turn,paint,sail,two=False):
    """A pram with a spritsail and one or two children in life vests. q has the size of the boat, 1.3 to the metre."""
    plan=[(-1.15,.44),(-.55,.55),(.1,.565),(.7,.49),(1.12,.33)]
    rim=lambda u:.36+.05*abs(u)
    hull(q,plan,[(.6,lambda u:-.12+.16*max(0.,u)**2,'Marina white'),(.88,lambda u:.08+.05*max(0.,u),'Marina white'),(.96,lambda u:rim(u)-.17,paint),(1.,lambda u:rim(u)-.05,'Marina white'),
                 (1.07,rim,'Marina white'),(.84,rim,'Linen'),(.8,lambda u:.13,'')],lambda u:.13,'Linen')
    q.block(.72,0,.34,.1,.92,.05,'Barniz')
    q.block(-.05,0,.29,.07,.9,.05,'Barniz')
    lee,boom=set_of_sail(turn)
    aft=lambda l,w,o=0.:(.74-l*cos(boom),lee*(l*sin(boom)+o),w)
    q.tube((.74,0,.1),(.72,0,2.72),.03,'Steel',.022,5)
    q.tube((.74,0,.62),aft(2.05,.66),.022,'Steel',n=4)
    q.tube((.73,0,1.05),aft(1.42,3.18,-.1),.016,'Steel',n=4)
    cloth(q,(.72,0,.72),aft(2.,.76),aft(1.4,3.14,-.1),(.72,0,2.6),(.3*lee*sin(boom),.3*lee*cos(boom),0),lambda i,j:sail if i==4 or (i==3 and j>1) else 'Linen')
    folk(q,-.4,-lee*.42,.4,lee*pi/2,'sit',tall=1.08,coat='Life orange',legs='2c3a4d',lean=-.18)
    if two:
        folk(q,.12,-lee*.4,.4,lee*pi/2-.15,'sit',tall=1.02,coat='Amarillo',legs='2c3a4d',lean=-.12)
    q.tube((-1.12,0,.36),(-.42,-lee*.12,.52),.02,'Barniz',n=3)
    q.block(-1.2,0,.12,.05,.22,.62,'Barniz')


def rowing_crew(q,paint):
    """The long fixed-seat boat of the coast: four benches, eight oars at the catch and a coxswain."""
    L,B=9.6,2.2
    plan=sharp(L,B,2.3,.86)
    rim=lambda u:.6+.42*abs(2*u/L)**2.4
    rake=lambda u,w:.3*w*(2*u/L)**3
    hull(q,plan,[(.45,lambda u:-.2,'Patente'),(.76,lambda u:.06,'Marina white'),(.95,lambda u:rim(u)-.24,paint),(1.,lambda u:rim(u)-.05,'Marina white'),(1.04,rim,'Barniz'),(.94,rim,'Linen'),(.72,lambda u:.14+.3*abs(2*u/L)**4,'')],
         lambda u:.14+.3*abs(2*u/L)**4,'Planking',rake)
    for e in (-1,1):
        q.pipe([(e*.45*L,0,-.15),(e*.5*L,0,.4),(e*(.5*L+.4),0,1.24)],.05,paint,5)
    for i,u in enumerate((2.35,1.05,-.25,-1.55)):
        q.block(u,0,.46,.26,2.0-.12*abs(u),.05,'Barniz')
        for s in (-1,1):
            folk(q,u,s*.42,.48,pi,'sit',coat='Signal red' if paint=='Signal red' else 'fbf6ea',legs='2c3a4d',lean=.34,hands=((.36,-.07,.6),(.36,.07,.6)))
            hand,lock=Vector((u-.95,s*.4,.98)),Vector((u-.52,s*1.08,.74))
            at=lambda t:hand.lerp(lock,t)
            q.tube(tuple(at(-.25)),tuple(at(3.6)),.032,'Linen',.026,4)
            tip,end=at(3.55),at(4.3)
            q.face([(tip.x-.07,tip.y,tip.z+.02),(tip.x+.07,tip.y,tip.z+.02),(end.x+.09,end.y,end.z),(end.x-.09,end.y,end.z)][::-s],paint)
    folk(q,-3.35,0,.7,0.,'sit',coat='2c3a4d',hat='fbf6ea',lean=.1,hands=((.1,-.14,.5),(-.16,.1,.5)))
    q.vertical(-.5*L-.36,0,1.26,1.46,.07,'Bombilla',.05,6)


def skiff(q,paint,cover=None,oars=True):
    """A small open boat at its mooring."""
    L=4.8
    plan=[(-2.4,.7),(-1.4,.84),(-.3,.875),(.7,.78),(1.5,.55),(2.05,.28),(2.4,.04)]
    rim=lambda u:.56+.32*max(0.,u/2.4)**2
    rake=lambda u,w:.3*w*max(0.,u/2.4)**4
    hull(q,plan,[(.55,lambda u:-.22,'Patente'),(.86,lambda u:.07,'Marina white'),(.96,lambda u:rim(u)-.22,paint),(1.,lambda u:rim(u)-.05,'Barniz'),(1.05,rim,'Barniz'),(.9,rim,'Linen'),(.8,lambda u:.18,'')],lambda u:.18,'Planking',rake)
    for u in (-1.1,.35):
        q.block(u,0,.42,.3,1.46,.05,'Barniz')
    if cover:
        a=[(-2.2,.0),(-1.9,.42),(.9,.5),(1.7,.1)]
        for s in (-1,1):
            rows=[[(u,s*.92*(.84 if u<.5 else .72 if u<1. else .47),rim(u)+.03) for u,_ in a],[(u,0,rim(u)+.03+h) for u,h in a]]
            q.strip(rows if s<0 else rows[::-1],cover)
    elif oars:
        for s in (-1,1):
            q.tube((-1.7,s*.3,.5),(.9,s*.42,.52),.028,'Linen',n=4)
            q.block(1.2,s*.43,.525,.62,.12,.025,paint)
    q.block(-2.58,0,.72,.32,.3,.46,'Rubber')
    q.block(-2.62,0,.2,.12,.12,.66,'Rubber')
    moor(q,(2.55,0,.84),(5.1,.5,.2),.22,.018)
    rounds(q,[(5.1,.5,-.3,.14,.14),(5.1,.5,-.05,.3,.3),(5.1,.5,.16,.3,.3),(5.1,.5,.34,.1,.1)],'Life orange',8)


def inflatable(q):
    """The instructor's boat."""
    for s in (-1,1):
        q.pipe([(-2.3,s*.84,.34),(1.1,s*.84,.36),(2.05,s*.54,.45),(2.5,0,.54)],.26,'Life orange',7)
        q.tube((-2.7,s*.84,.33),(-2.3,s*.84,.34),.1,'Life orange',.26,7)
        q.tube((-2.2,s*1.09,.4),(1.1,s*1.09,.42),.05,'Linen',n=4)
    q.block(-.35,0,.22,4.1,1.3,.12,'8d979d')
    q.block(.35,0,.66,.5,.62,.85,'Marina white')
    q.face([(.6,-.3,1.08),(.6,.3,1.08),(.42,.28,1.45),(.42,-.28,1.45)],'Steel glass')
    q.block(-.62,0,.5,.55,.6,.5,'Ultramarine')
    q.block(-2.42,0,.74,.42,.36,.62,'Rubber')
    q.block(-2.46,0,.2,.22,.18,.8,'Rubber')
    q.pipe([(-1.95,-.72,.5),(-2.,-.68,1.75),(-2.,.68,1.75),(-1.95,.72,.5)],.035,'Steel',4)
    q.vertical(-2.,0,1.78,1.96,.07,'Bombilla',.05,6)
    folk(q,-.22,0,.27,.12,coat='d2452f',legs='2c3a4d',hat='fbf6ea',hands=((.26,-.1,.6),(.05,.2,1.02)))
    folk(q,1.35,.1,.5,2.6,'sit',tall=1.36,coat='Life orange',legs='2c3a4d')


# --- Bathers and paddlers ---

def pedal_boat(q,paint,r=brisa):
    """Two floats, two pairs of seats and a slide into the sea."""
    for s in (-1,1):
        spindle(q,[(-1.85,s*.68,.1,.12,.16),(-1.55,s*.68,.08,.28,.26),(1.15,s*.68,.08,.28,.26),(1.7,s*.68,.14,.2,.2),(1.95,s*.68,.22,.05,.05)],paint,7)
    q.block(-.05,0,.38,3.,1.72,.1,'Marina white')
    for u in (.25,-.75):
        for s in (-1,1):
            q.block(u,s*.42,.58,.5,.54,.3,'Marina white')
            back=[(u-.24,s*.42-.26,.72),(u-.24,s*.42+.26,.72),(u-.42,s*.42+.25,1.28),(u-.42,s*.42-.25,1.28)]
            q.face(back[::-1],'Marina white')
            q.face([(x-.03,y,z) for x,y,z in back],paint)
    for s in (-1,1):
        q.block(1.02,s*.42,.6,.2,.3,.3,paint)
    # The slide stands over the stern.
    path=[(-1.2,2.02),(-1.55,1.92),(-2.,1.38),(-2.45,.72),(-2.9,.42)]
    for s in (-1,1):
        q.tube((-1.05,s*.24,.42),(-1.22,s*.24,2.),.03,'Steel',n=4)
        q.tube((-1.75,s*.24,.42),(-1.7,s*.24,1.72),.03,'Steel',n=4)
        side=[[(u,s*.29,w) for u,w in path],[(u,s*.29,w+.17) for u,w in path]]
        q.strip(side if s<0 else side[::-1],'Sea blue')
        q.strip([[(u,s*.33,w-.03) for u,w in path],[(u,s*.33,w+.17) for u,w in path]][::-s],'Sea blue')
    q.strip([[(u,s*.29,w) for u,w in path] for s in (1,-1)],'Turquesa')
    for w in (.8,1.2,1.6):
        q.tube((-1.09,-.24,w),(-1.09,.24,w),.022,'Steel',n=3)
    for s,c in ((-1,'d2452f'),(1,'2f9488')):
        folk(q,.27,s*.42,.76,.05*s,'sit',swim=c,hat='e8d9b0' if s>0 else None,brim=s>0)
    folk(q,-.73,.42,.76,.3,'sit',swim='f0b63c',tall=1.32)
    folk(q,-1.33,0,2.06,pi,'sit',swim='23599b',tall=1.25,hands=((.1,-.3,.95),(.1,.3,.95)))


def kayak(q,paint,coat,side=1,r=brisa):
    """A sea kayak with its paddler, one blade in the water."""
    spindle(q,[(u*2.4,0,.1+.18*u*u,.33*max(.05,1-u*u)**.7,.19*max(.15,1-u*u)**.5) for u in (-1.,-.8,-.5,-.15,.2,.55,.82,1.)],paint,7)
    rounds(q,[(-.1,0,.24,.34,.26),(-.1,0,.33,.32,.24)],'Neopreno',8)
    f=Spot(q,-.15,0,-.44,0.,1.76)
    skin=r.choice(tans)
    rounds(f,[(0,0,.42,.074,.1),(.01,0,.6,.066,.09),(.02,0,.77,.07,.122),(.015,0,.835,.034,.05)],coat)
    rounds(f,[(.03,0,.82,.03,.032),(.035,0,.89,.055,.05),(.03,0,.96,.043,.04)],skin)
    rounds(f,[(0,0,.88,.06,.06),(.01,0,.955,.063,.06),(.015,0,1.01,.03,.03)],r.choice(locks+('fbf6ea',)))
    a,b=(.45,-1.05*side,1.05),(.5,1.05*side,.12)
    q.tube(a,b,.024,'Neopreno',n=4)
    for p,g in ((a,.12),(b,-.12)):
        q.face([(p[0]-.1,p[1],p[2]),(p[0]+.1,p[1],p[2]),(p[0]+.08,p[1]*1.32,p[2]+g*1.1),(p[0]-.08,p[1]*1.32,p[2]+g*1.1)],'Amarillo')
    for t in (-1,1):
        f.tube((.02,t*.12,.79),(.3,t*.3,.62-.1*t*side),.03,skin,.022,4)


def swimming_raft(q,r=brisa):
    """A bathing platform on blue floats, with a ladder, a parasol and a flag."""
    for v in (-1.9,0.,1.9):
        q.tube((-3.4,v,.1),(3.4,v,.1),.38,'Sea blue',n=8)
    q.block(0,0,.5,7.4,5.,.14,'Planking')
    for i in range(15):
        u=-3.44+.4914*i
        q.block(u,0,.6-.004*(i*i%3),.45,5.1,.07,('Deck','Planking','Deck','Teak')[(i*i+i//2)%4] if i%7 else 'Planking')
    for e in (-1,1):
        q.block(0,e*2.6,.5,7.5,.09,.2,'Marina white')
        q.block(e*3.78,0,.5,.09,5.2,.2,'Marina white')
    for v in (-.95,-.35):                              # ladder
        q.pipe([(3.3,v,.62),(3.3,v,1.55),(3.95,v,1.55),(4.,v,-.6)],.04,'Steel',5)
    for w in (.05,.35):
        q.tube((4.,-.95,w),(4.,-.35,w),.03,'Steel',n=4)
    q.vertical(-3.3,2.2,.62,4.1,.045,'Marina white',.03,6)
    q.vertical(3.35,2.25,.62,2.75,.045,'Marina white',n=5)
    q.vertical(3.35,2.25,2.75,2.98,.09,'Bombilla',n=6)
    garland(q,(-3.3,2.2,3.35),(3.35,2.25,2.7),.32,9)
    q.ring(3.35,2.16,1.2,.3,axis=1)
    shade_of(q,-1.9,.75,.63,1.55,2.3,('Amarillo','Linen'))
    for u,v,a,c,e in ((-1.75,-.75,1.85,'d2452f',False),(.35,.95,1.45,'23599b',True),(1.25,1.,1.6,'f0b63c',False)):
        q.block(u-.02*cos(a),v,.645,.78,1.95,.025,('Turquesa','Linen','d95a80')[int(abs(10*u))%3])
        basker(q,u,v-.05,.66,a,c,e)
    for u,a,c,h in ((-1.05,-pi/2-.1,'2f9488',1.3),(-.35,-pi/2+.15,'f08a3c',1.38),(2.2,-pi/2,'d95a80',None),(-2.9,-pi/2+.2,'1f3247',None)):
        folk(q,u,-2.48,.66,a,'sit',swim=c,tall=h)
    folk(q,.75,-1.35,.635,-2.,swim='23599b')
    folk(q,2.45,-.65,.635,.05,swim='d2452f',hands=((.22,-.12,.62),(.22,.12,.62)))
    folk(q,-.3,.35,.635,.4,'ground',swim='fbf8f0',hat='e8d9b0',brim=True)


def buoy(b,x,d,k,m='Amarillo'):
    rounds(Spot(b,x,d,ripple(x,d),0.,k),[(0,0,-.3,.14,.14),(0,0,-.05,.3,.3),(0,0,.16,.3,.3),(0,0,.34,.1,.1)],m,8)


def afloat(name,x,d,turn,build,k=None,pitch=0.,heel=0.):
    """Put one boat on the water. turn is in degrees."""
    p=Parts()
    q=Spot(p,x,d,0.,radians(turn),k or metro(d),pitch,heel)
    build(q)
    p.draw(name,0,0,0)
    return q


def at_sea():
    # The ferry leaves the marina for the island and turns past the light.
    x,d,turn=-.2,-42.,214
    q=afloat('Catamarán de la isla',x,d,turn,catamaran)
    wake('Estela • catamarán',x,d,radians(turn),24.6,2.2,90,None,1.25,1.5,.8,.62,3.2,4.6,1.55)
    banner('Catamarán • bandera',*q.where(-12.1,0,8.05),.72,.46,('Red cloth','Lemon','Lemon','Red cloth'),wind)
    flood('Catamarán • cubierta',xyz(*q.where(-3.4,2.6,6.4)),6.4,.32,'ffcf92')
    # Fishermen on their way home, with the gulls behind them.
    x,d,turn=-15.1,-45.3,16
    q=afloat('Barca de pesca',x,d,turn,fishing_boat,pitch=.01)
    wake('Estela • barca de pesca',x,d,radians(turn),10.4,3.5,44,None,.8,.85)
    x,d,turn=19.2,-65.,14
    afloat('Vela llatina',x,d,turn,lambda q:lateen_boat(q,radians(turn)),heel=-.09)
    wake('Estela • vela llatina',x,d,radians(turn),7.4,2.5,24,None,.6,.85)
    # A crew at the oars, and two small boats on their buoys off the breakwater.
    x,d,turn=-25.7,-36.8,9
    afloat('Remo • falucho',x,d,turn,lambda q:rowing_crew(q,'Signal red'),k=1.08*metro(d))
    wake('Estela • falucho',x,d,radians(turn),9.6,2.2,24,None,.55,.9)
    p=Parts()
    for x,d,turn,paint,cover in ((25.,-56.4,214,'Turquesa',None),(22.6,-72.6,226,'Pine green','Sea blue')):
        skiff(Spot(p,x,d,0.,radians(turn),metro(d)),paint,cover)
    p.draw('Botes a la boya',0,0,0)

    # The sailing school with its instructor.
    p=Parts()
    for x,d,turn,paint,sail,two in ((-17.0,-62.6,118,'Signal red','Red cloth',True),(-13.5,-61.3,152,'Sea blue','Sea blue',False),(-10.4,-68.5,22,'Pine green','Lemon',True),(-15.,-71.2,164,'Amarillo','Mandarin',False),
                                    (-18.8,-72.3,30,'Turquesa','Turquesa',True),(-11.4,-77.1,104,'Signal red','Red cloth',False),(-22.8,-65.7,138,'Sea blue','Lemon',False)):
        lee,_=set_of_sail(radians(turn))
        optimist(Spot(p,x,d,0.,radians(turn),1.3*metro(d),.02,-.11*lee),radians(turn),paint,sail,two)
    p.draw('Escuela de vela • flota',0,0,0)
    x,d,turn=-14.2,-83.2,52
    afloat('Escuela de vela • monitor',x,d,turn,inflatable,k=1.1*metro(d),pitch=.03)
    wake('Estela • monitor',x,d,radians(turn),5.,1.9,26,None,.5)
    p=Parts()
    x,d=-18.6,-79.4
    rounds(Spot(p,x,d,ripple(x,d),0.,metro(d)),[(0,0,-.3,.5,.5),(0,0,.1,.62,.62),(0,0,1.,.5,.5),(0,0,1.7,.16,.16)],'Mandarin',9)

    # The bathing platform inside its yellow buoys.
    x,d,turn=-1.9,-78.,-7
    k=metro(d)
    q=Spot(p,x,d,0.,radians(turn),k)
    swimming_raft(q)
    for u,v in ((-6.2,-5.6),(-2.9,-6.7),(.6,-7.1),(4.2,-6.8),(7.6,-5.7),(-7.4,-2.8)):
        buoy(p,*q.where(u,v)[:2],.95*k)
    for u,v,t,c in ((5.4,-1.5,2.9,'Signal red'),(-1.4,-4.2,.4,'Amarillo'),(1.9,-4.6,2.1,'Linen'),(4.9,1.5,3.6,'Sea blue'),(-5.6,.2,.2,'Mandarin'),(-4.4,-3.6,1.,'Linen')):
        X,D=q.where(u,v)[:2]
        bather(p,X,D,t,c,k)
    f=Spot(p,*q.where(3.4,-5.2)[:2],.03,.5,k)          # an air bed
    f.block(0,0,.08,2.,.8,.14,'d95a80')
    f.block(.86,0,.17,.3,.74,.1,'Linen')
    basker(f,-.05,0,.15,0.,'fbf8f0')
    p.draw('Plataforma de baño',0,0,0)
    banner('Plataforma de baño • bandera',*q.where(-3.3,2.2,4.05),.62,.4,('Sea blue','Linen'),wind,across=True)
    p=Parts()
    x,d,turn=2.4,-76.6,196
    pedal_boat(Spot(p,x,d,0.,radians(turn),metro(d)),'Amarillo')
    for x,d,turn,paint,coat,side in ((.9,-59.9,37,'Mandarin','2f6aa3',1),(2.9,-62.6,44,'Turquesa','fbf6ea',-1),(-5.6,-11.9,196,'Signal red','f0b63c',1),(-3.4,-10.9,204,'Amarillo','2f9488',-1)):
        kayak(Spot(p,x,d,0.,radians(turn),metro(d)),paint,coat,side)
    p.draw('Kayaks y patín',0,0,0)
    for x,d,turn in ((.9,-59.9,37),(2.9,-62.6,44)):
        wake('Estela • kayak',x,d,radians(turn),4.8,.7,10,None,.4)
    p=Parts()
    for x,d,z,t in ((-18.3,-46.6,2.7,15),(-19.9,-45.2,3.3,30),(-17.2,-44.4,3.9,-10),(-21.2,-47.4,2.2,20),(5.6,-69.,3.6,150),(14.9,-74.,4.3,35),(17.6,-82.,3.3,200)):
        gull(p,x,d,z,radians(t))
    p.draw('Gavines',0,0,0)


stones=breakwater()
green_light()
on_the_breakwater(stones)
at_sea()

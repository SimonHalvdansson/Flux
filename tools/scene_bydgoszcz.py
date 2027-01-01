"""Bydgoszcz • the granaries and the Brda from the north embankment.

Local u runs along Grodzka towards Mostowa. v is positive across the
quayside into the old town. Both banks, hulls and piers use the same
waterline, with metre-scale miniatures throughout the river corridor.
"""
from math import radians
from random import Random
from city_districts import District
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from hillside import aim_camera, color, foliage, key, lighting, moments

incline=11.713
distance=225.617
eye=xyz(0,-distance*cos(radians(incline)),3.716+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=400)
import backdrop as bd  # reads the camera
granaries=(-1.164,-.314)
axis=radians(-21.33)
quay=1.243
south=-3.173
north=-28.317
bridge=17.731


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(u,v,z=0):
    return *move(*granaries,axis,u,v),z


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


def bond(name,light,dark,w,h,stone=False):
    m=city_bond(surface(name,light,.742,texture=(dark,(2.212,2.023,2.416),.021)),stone)
    tex=next(n for n in m.node_tree.nodes if n.type=='TEX_BRICK')
    tex.inputs['Brick Width'].default_value=w
    tex.inputs['Row Height'].default_value=h
    return m


def patch(p,x,y,z,w,L,m):
    p.add([(x+s*.5*w,y+t*.5*L,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],m)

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
surface('Warm glass','ffb444',.34,.194,('a55524',(.782,1.743,.415),.012),glow=1.217)
surface('Gallery glass','35465a',.461,.193,('1e2232',(.423,.673,1.171),.008))
surface('Marigold','ffdd99',.739,texture=('daa05d',(.817,.693,.621),.018))
surface('Stair yellow','ffe9b2',.748,texture=('e1ab71',(.821,.613,.614),.019))
surface('Limestone','ffe6bd',.699,texture=('dac19c',(2.179,2.881,1.737),.015))
surface('Rose granite','cc9776',.689,texture=('915845',(1.731,1.727,1.156),.022))
surface('Smalt','35587d',.481,.293,('163655',(1.391,.891,.965),.009))
surface('Turret copper','719c7b',.454,.492,('325f59',(.227,.718,.164),.026))
surface('Sheet copper','487669',.397,.574,('224346',(.513,.822,.217),.011))
surface('Ashlar','b5a494',.781,texture=('917564',(.429,.718,.891),.022))
surface('Bookstall','ffc674',.311,.179,('994327',(4.561,2.497,.814),.014),glow=1.648)
surface('Restaurant','ffcf87',.298,.161,('a76a35',(3.415,2.122,1.727),.007),glow=1.259)
surface('Enamel','27242c',.486,.284,('17131d',(.641,.959,1.841),.009))
surface('Zinc','718496',.437,.546,('324361',(.866,1.977,.941),.011))
surface('Copper seam','375a53',.517,.431,('1c393e',(.842,.946,.434),.012))
surface('Fresh copper','7fb39e',.514,.476,('448373',(.671,.743,.143),.021))
surface('Bone white','fffbef',.673,texture=('e3d1ae',(.934,1.312,.694),.018))
surface('Ivory','feefc9',.687,texture=('dfc081',(1.416,1.617,.719),.017))
surface('Putty','c6ac8a',.76,texture=('9c774e',(.921,.714,.825),.024))
surface('Basalt','756e68',.742,texture=('413c42',(.864,.771,1.841),.027))
surface('Limewash','f3e6d0',.714,texture=('cac0aa',(.837,.721,1.691),.016))
surface('Chestnut','713d2a',.671,texture=('421d19',(2.831,.641,.316),.013))
surface('Ochre red','cf653d',.742,texture=('963f27',(.727,.866,.581),.022))
surface('Brick trim','e88245',.738,texture=('ad4c25',(2.113,2.441,1.891),.018))
surface('Dark vermilion','ad452e',.712,texture=('71302c',(.717,1.381,.616),.013))
surface('Brick cap','bd4928',.768,texture=('8f3929',(.713,1.407,1.613),.021))
surface('Recess','341f24',.884,texture=('191722',(.717,.371,.884),.013))
surface('Amber glass','d57933',.337,.116,('7b3524',(.881,1.137,.566),.011),glow=.941)
surface('Setts','c7baa8',.731,texture=('827c7b',(6.241,6.353,.783),.019))
surface('Square','e4d4bb',.684,texture=('bda283',(3.167,3.467,.317),.023))
surface('Grass','98ac51',.822,texture=('537528',(2.133,3.113,.271),.019))
bond('Gate brick','d4764e','9c5238',.236,.114)
bond('Portal brick','c77551','8d4c32',.217,.107)
bond('Amber tile','e6724a','af4525',.271,.129)
bond('Cherry tile','b64c33','893122',.301,.153)
bond('Sienna tile','d0522d','843623',.251,.137)
bond('Lime masonry','f6ecd1','c4ab84',.483,.233,True)


glass=['Gallery glass','cool','smoke','curtain','Amber glass','Warm glass','honey']
panes=Random(1379)


def shutter(p,x,y,z,w,h,lit=False):
    tint=panes.choice(glass[4:] if lit else glass[:4])
    arch(p,x,y-.017,z,w,h,w*.381,tint,7)
    archivolt(p,x,y-.051,z+h-w*.381,w*.5,w*.381,.041,.091,'Chestnut',7)
    for s in (-1,0,1):
        panel(p,x+w*.5*s,y-.041,z,.029,.046,h-w*abs(s)*.381,'Chestnut')
    for t in (.361,.681):
        panel(p,x,y-.037,z+h*t,w,.033,.034,'Chestnut')
    panel(p,x,y-.056,z-.044,w+.131,.163,.049,'Pale stone')

surface('Dusty rose','edab87',.726,texture=('ba6355',(.681,.734,1.616),.017))
surface('Sage','b7d3ac',.711,texture=('679984',(.376,.731,1.513),.021))
surface('Eggshell blue','a7d3e2',.724,texture=('567c9b',(.763,.861,1.671),.017))
surface('Ochre','f2bc6f',.691,texture=('c5773d',(.611,.716,1.517),.018))
surface('Brick pink','d68370',.723,texture=('9a413b',(.744,.621,1.821),.021))
surface('Madder','cc4434',.671,texture=('8f262a',(.817,1.741,.431),.012))
surface('Linen','fffbf3',.696,texture=('e4c697',(.649,1.134,1.321),.013))
surface('Pine green','30614e',.696,texture=('132e31',(.694,1.453,.431),.019))
surface('Aegean','488bb4',.724,texture=('215175',(.614,1.617,.416),.017))
surface('Rosewood','944942',.712,texture=('6b2e2a',(.781,1.713,.321),.014))
surface('Glazing','41546f',.331,.423,('1b1d2d',(.973,.619,1.211),.011))


surface('Scantling','4e3329',.664,texture=('201c21',(1.971,2.713,.219),.019))
surface('Walnut','60372a',.749,texture=('2a2424',(.463,2.135,2.971),.027))
surface('Mullion','a26838',.671,texture=('582d1e',(2.147,2.412,.344),.018))
surface('Apricot','f2d6b8',.754,texture=('d4ae8e',(1.213,1.216,1.146),.017))
surface('Plaster','fff8e6',.769,texture=('d9cdb4',(1.841,.867,1.341),.023))
surface('Window','93b5c2',.341,.394,('182638',(.681,.471,.971),.007))
surface('Wall lamp','ffd681',.345,.134,glow=3.123)
surface('Shutters','794c3b',.731,texture=('361d1a',(3.417,.717,.417),.016))
surface('Pitch','433734',.461,.218,('18232c',(.641,2.417,.563),.019))
surface('Railing','4d6460',.381,.431,('193031',(.917,.876,.571),.015))
surface('Cobblestone','cfbda5',.714,texture=('866957',(4.341,4.117,1.391),.018))
bond('Blockwork','d9b689','897560',.561,.231,True)
bond('Old brick','d28d69','8c4839',.214,.103)
bond('Ridge tile','c36741','993f2e',.234,.137)

def flood(label,p,power,size,tint,target=None):
    light=lamp(label,p,power,size,tint,target)
    for frame,phase in moments:
        if phase in ('night','dusk'):
            gain=1.634 if phase=='night' else 1.242
            key(light.data,'energy',power*gain*lighting[phase][-1],frame)


group('09  •  Brda')
nt=material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value=.019
water_shader=nt.nodes['Principled BSDF']
water_shader.inputs['Roughness'].default_value=.118
ramp=water_shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color=color('16495f')
ramp.elements[1].color=color('397376')


def water(i,j):
    x=(i-184)*.291
    y=j*.241-29.621
    phase=.777*sin(.643*x+.431*y)+.564*cos(.637*x-1.732*y)
    h=.011*cos(.439*x+2.843*y+phase)+.007*sin(1.447*x-3.74*y+1.144*phase)
    h+=.004*sin(4.237*x+5.134*y+.673*sin(1.134*x))+.002*sin(8.746*y-2.733*x)
    return xyz(*site(x,y,h))


# The old stone edges run under the surface. Both embankments are
# continuous, even underneath the bridge deck and the mooring stairs.
def terraces(i,j):
    u=i*.914-60.117
    if j<98:
        v=north-(97-j)*.953
    elif j<101:
        v=(north+.173,north+1.011,south-.183)[j-98]
    else:
        v=south+(j-101)*.473
    z=quay if j<98 or j>=101 else -.734
    x,d=site(u,v)[:2]
    return xyz(x,d,z)


grid_mesh('Towpath',166,137,terraces,'Cobblestone')
grid_mesh('Brda • nurt',368,114,water,'Fjord')
p=city_parts()
for y,s in [(south,-1),(north,1)]:
    for i in range(-10,12):
        x=i*4.957
        panel(p,x,y,-.471,4.957,.654,1.629,'Blockwork')
        panel(p,x,y+.116*s,-.213,4.957,.613,.447,'Basalt')
        panel(p,x,y+.019*s,quay-.147,4.953,.841,.171,'Limestone')
        panel(p,x,y+.547*s,.161,.227,.496,.916,'Carved stone')
        panel(p,x,y+.561*s,.327,.149,.413,.741,'Teak')
        panel(p,x,y+.561*s,.971,.157,.421,.081,'Railing')
        for k in (-1,0,1):
            panel(p,x+k*1.644,y+.321*s,quay-.144,.034,.256,.163,'Ashlar')
draw(p,'Brda • nabrzeża')

p=city_parts()
patch(p,0,south+1.613,quay+.019,93.117,2.613,'Setts')
patch(p,0,north-2.187,quay+.017,95.514,3.647,'Paving')
for x in (-2.47,2.47):
    patch(p,bridge+x,-.127,quay+.033,.111,8.471,'Pale stone')
for y in (-.533,-2.341,north-1.773,north-3.991):
    patch(p,0,y,quay+.031,97.774,.093,'Rose granite')
for i in range(-18,19):
    patch(p,i*2.471,-1.616,quay+.027,.066,2.647,'Ashlar')
    patch(p,i*2.471,north-2.116,quay+.027,.057,3.647,'Ashlar')
draw(p,'Ground cover • bulwary')


group('10  •  Spichrze przy Grodzkiej')
# The two eastern storehouses have three and four storeys respectively.
# The lower Dutch granary has a pointed, curved roof and rows of vents.
timber=Random(30319)


def brace(p,x,z,X,Z,w,wood='Scantling',face=-.089):
    # Squared-off struts tenoned into the same posts as the transoms.
    a=X-x
    b=Z-z
    t=w*.5/sqrt(a*a+b*b)
    polygon(p,[(x-b*t,z+a*t),(x+b*t,z-a*t),
               (X+b*t,Z-a*t),(X-b*t,Z+a*t)],face,.121,wood)


def casement(p,x,z,w,h,style=0):
    # Raised sash and hardwood frame in front of a recessed shutter.
    tint=timber.choice(['Honey glass','Amber glass','Warm glass'] if
                       style==1 else ['cool','Window','Gallery glass','smoke'])
    panel(p,x,-.046,z-.054,w+.107,.121,h+.104,'Scantling')
    panel(p,x,-.117,z-.023,w+.037,.049,h+.049,'Mullion')
    pane(p,x,-.151,z,w,h,tint)
    panel(p,x,-.163,z,.029,.041,h,'Chestnut')
    panel(p,x,-.166,z+h*.519,w,.039,.031,'Chestnut')
    if style!=2:
        panel(p,x,-.137,z-.051,w+.114,.144,.056,'Walnut')
    if style==3:
        # A few open pairs of shutters, one against each post.
        for s in (-1,1):
            X=x+s*(w*.694+.047)
            panel(p,X,-.107,z,.317*w,.053,h,'Shutters')
            for t in (.214,.844):
                panel(p,X,-.137,z+h*t,.343*w,.034,.027,'Pitch')


def hatch(p,x,z,w,h,opened=False):
    panel(p,x,-.051,z,w+.167,.187,h+.063,'Scantling')
    m=timber.choice(['Chestnut','Shutters'])
    panel(p,x,-.161,z,w,.046,h,m)
    for i in range(1,8):
        if not (opened and i<4):
            panel(p,x+w*(i/8-.5),-.194,z,.013,.027,h,'Oak')
    for s in (-1,1):
        X=x+w*.25*s
        if not opened or s==1:
            for t in (.183,.817):
                panel(p,X,-.211,z+h*t,w*.411,.041,.045,'Enamel')
            brace(p,X-w*.191*s,z+.178*h,X+w*.191*s,z+.813*h,
                  .039,'Mullion',-.228)
    if opened:
        pane(p,x-w*.25,-.221,z,w*.487,h,'Warm glass')
        for i in (1,2):
            panel(p,x-w*i/6,-.237,z,.027,.038,h,'Scantling')
        panel(p,x-w*.25,-.237,z+h*.514,w*.49,.039,.034,'Scantling')
    panel(p,x,-.101,z+h,w+.221,.291,.074,'Scantling')


surface('Honey glass','ffd490',.411,.189,('b15427',(2.319,3.317,.341),.011),glow=1.267)
def framework(p,w,n,bays,story,door=0,side=False,vent=False):
    step=w/bays
    eave=.151+n*story
    for i in range(bays+1):
        x=-w*.5+i*step
        panel(p,x,-.017,.073,.109,.163,eave+.013,
              'Walnut' if i%3 else 'Scantling')
    for j in range(n+1):
        z=.151+j*story
        panel(p,0,-.019,z-.073,w+.142,.174,.139 if j else .163,'Scantling')
        if j>=n:
            continue
        panel(p,0,-.027,z+.681*story,w,.126,.077,'Walnut')
        for i in range(bays):
            x=-w*.5+(i+.5)*step
            mid=i-bays//2
            if mid==0 and door and (j==0 or door==2):
                hatch(p,x,z+.047,step*.814,story*.856,j==0)
            elif (i in (0,bays-1) and j%2==0) or (side and (i+j)%5==2):
                s=1 if i<bays*.5 else -1
                brace(p,x-s*step*.479,z+.023,x+s*step*.488,z+story-.027,.094)
            elif (i+j+door)%3!=0 or j==0 or vent:
                m=1 if (2*j+i)%5 in (1,4) else (3 if i%3 and j==0 else 0)
                casement(p,x,z+.233*story,.511*step,.449*story,m)
            elif j>0:
                panel(p,x,-.016,z+.013,.071,.107,story,'Walnut')
    return eave


def profile(t,curved):
    return 1-t*(.233+.767*t) if curved else 1-t


def gable(p,w,eave,rise,n,curved):
    steps=12 if curved else 1
    a=w/2
    # The main roof and the timber at its end share this same outline.
    outline=[(s*a*profile(j/steps,curved),eave+rise*j/steps)
             for s in (1,-1) for j in (range(steps) if s>0 else range(steps,-1,-1))]
    polygon(p,outline,-.021,.184,'Plaster' if not curved else 'Ivory')
    for j in range(n):
        z=eave+j*rise/n
        span=a*profile((j+1)/n,curved)
        panel(p,0,-.043,z-.051,w*profile(j/n,curved)+.116,.147,.109,'Walnut')
        if j+1==n:
            brace(p,0,z,0,z+rise/n,.091)
            continue
        count=max(1,round(span/.99))
        step=span/(count+.511)
        for i in range(-count,count+1):
            x=i*step
            if j==0 and i==0 and not curved:
                hatch(p,0,z+.023,step*.821,rise/n*.871)
            elif i%2==0 or j==0:
                casement(p,x,z+.259*rise/n,.464*step,.444*rise/n,
                         1 if (i+j)%4==1 else 2)
            for k in (-1,1) if i==-count else (1,):
                panel(p,x+step*.5*k,-.026,z,.091,.137,rise/n,'Scantling')
        for s in (-1,1):
            brace(p,s*(a*profile(j/n,curved)-.097),z,
                  s*((count+.5)*step-.134),z+rise/n,.093)
    for (x,z),(X,Z) in zip(outline,outline[1:]):
        brace(p,x,z,X,Z,.114,'Scantling',-.137)
        brace(p,x,z-.111,X,Z-.111,.049,'Walnut',-.151)


def pitch(p,w,L,eave,rise,tile,curved):
    steps=12 if curved else 1
    shape=[(eave+rise*j/steps,.5*w*profile(j/steps,curved)+.071)
           for j in range(steps+1)]
    for s in (-1,1):
        # Run one fascia up each side. Separate slabs used to share a
        # narrow triangle at the end of every course on the curved roof.
        points=[(s*shape[0][1],eave-.124)]
        points.extend((s*(x+.104-.067*j/steps),z+.031+.038*j/steps)
                      for j,(z,x) in enumerate(shape))
        points.extend((s*x,z-.104) for z,x in reversed(shape[1:]))
        polygon(p,points if s>0 else points[::-1],-.173,L+.317,tile)
        # Eaves with a continuous fascia, iron gutter and a downpipe.
        a=s*(w*.5+.117)
        panel(p,a, L*.5,eave-.166,.107,L+.353,.184,'Walnut')
        rail(p,a+.067*s,-.177,eave-.056,a+.067*s,L+.136,eave-.056,.051,'Zinc',6)
        if s==1:
            rail(p,a+.051,.271,eave-.071,a+.051,.271,.116,.046,'Pitch',7)
        if s==1 or curved:
            # Low timber dormers follow the convex pantile surface.
            for j in range(3 if curved else 1):
                t=.193+j*.207
                z=eave+rise*t
                x=w*.5*profile(t,curved)
                count=(6-j) if curved else 3
                for i in range(count):
                    y=(i+.5)*L/count
                    h=.313 if curved else .674
                    b=.391 if curved else .731
                    panel(p,s*(x-.131),y,z-.074,.611,b,h,'Mullion')
                    panel(p,s*(x+.191),y,z,.031,b*.741,h*.679,
                          'Warm glass' if timber.random()<.184 else 'Gallery glass')
                    panel(p,s*(x+.217),y,z,.047,.031,h*.693,'Scantling')
                    frieze(p,s*(x-.143),y,[(z+h-.081,.833,b+.124),
                           (z+h+.214,.711,.086)],tile)
    z=eave+rise
    rail(p,0,-.217,z+.051,0,L+.241,z+.051,.107,'Ridge tile',9)


for number,u,v,w,L,n,b,story,rise,wall,tile in [
        (11,-6.536,.173,5.931,9.134,3,5,1.381,3.373,'Apricot','Cherry tile'),
        (9,0,0,6.771,10.269,4,7,1.347,3.477,'Plaster','Amber tile'),
        (7,6.331,-.073,5.311,9.491,1,5,1.671,4.781,'Ivory','Sienna tile')]:
    curved=number==7
    p=city_parts()
    eave=framework(p,w,n,b,story,2 if number==9 else 1,vent=curved)
    panel(p,0,L/2,-.113,w,L,eave+.111,wall)
    panel(p,0,L/2,-.057,w+.104,L+.097,.166,'Blockwork')
    gable(p,w,eave,rise,4 if curved else 3,curved)
    pitch(p,w,L,eave,rise,tile,curved)
    if number==9:
        # Under the apex a short hoisting arm reaches over the shutters.
        z=eave+1.366
        panel(p,0,-.571,z,.167,1.171,.174,'Scantling')
        p.tube((0,-.151,z-.566),(0,-.877,z),.084,'Walnut',n=4)
        rail(p,-.093,-1.074,z-.151,.093,-1.074,z-.151,.114,'Wrought iron',8)
        rail(p,0,-1.097,z-.214,0,-1.097,z-1.096,.016,'Oak',5)
        oval(p,0,-1.097,z-1.111,.084,.093,.124,'Wrought iron',7)
    draw(p,'Grodzka • spichrz '+str(number),u,v,quay)
    for s in (-1,1):
        p=city_parts()
        framework(p,L,n,9,story,1 if curved else 0,True,curved)
        draw(p,'Grodzka • szachulec',u+s*w*.5,v+L*.5,quay,s*pi/2)
    p=city_parts()
    gable(p,w,eave,rise,4 if curved else 3,curved)
    draw(p,'Grodzka • szczyt',u,v+L,quay,pi)
    for x in (-.36*w,.34*w):
        flood('Spichrze • ściany',xyz(*site(u+x,v-1.714,quay+.541)),32.714,
              .671,'ffbd71',xyz(*site(u+x*.667,v,quay+3.514)))
    flood('Spichrze • poddasza',xyz(*site(u+.147,v-2.61,quay+eave+1.641)),
          18.717,.814,'ffd7a1',xyz(*site(u,v,quay+eave+1.317)))


group('11  •  Barka Lemara')
# The 43 × 4.87 m riveted steel lighter, tied alongside the Rybi Rynek.
# The covered hold occupies most of the length between the two cabins.
surface('Keel','a73422',.521,.191,('641c1b',(.719,1.117,2.177),.021))
surface('Hull black','33323b',.419,.423,('101724',(.781,1.477,2.133),.011))
surface('Deck paint','249465',.464,.237,('115343',(.617,1.257,.671),.013))
surface('Boat white','fff8df',.429,.074,('e1d2ad',(.941,.971,.761),.014))
surface('Lifebelt','ff5421',.432,texture=('de261c',(1.613,.781,1.671),.014))
surface('Rigging','efd487',.637,texture=('ad782b',(1.831,.731,.841),.019))
surface('Steel cover','9b9d94',.413,.547,('6f7373',(.641,1.744,.741),.016))
surface('Hold','4b4e57',.624,.217,('252832',(.611,.821,.936),.019))
lemara=(-2.441,-4.876)
length=13.733
beam=length*.5*4.87/43
stem=length*.5


def hull(z,r,w,h,curve=.113):
    # Counter-clockwise waterplanes, radiused ends and a rising sheer.
    shell=[]
    for i,j,A in [(1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)]:
        for k in range(5):
            a=(A+k*.25)*pi/2
            x=i*(r-w)+cos(a)*w
            y=j*(h-.716*w)+sin(a)*.716*w
            shell.append((x,y,z+curve*(abs(x)/r)**9))
    return shell


def buoy(p,x,y,z,r):
    for i in range(16):
        a=i*pi/8
        b=(i+1)*pi/8
        rail(p,x+sin(a)*r,y,z+cos(a)*r,x+sin(b)*r,y,z+cos(b)*r,
             r*.243,'Boat white' if (i+1)%4==0 else 'Lifebelt',6)


def script(p,x,y,z,h):
    # Block letters on the forward nameboard.
    letters={'L':[(0,1,0,0),(0,0,.6,0)],
             'E':[(0,1,0,0),(0,0,.6,0),(0,1,.6,1),(0,.5,.45,.5)],
             'M':[(0,1,0,0),(0,1,.3,.411),(.3,.411,.6,1),(.6,1,.6,0)],
             'A':[(0,0,.3,1),(.3,1,.6,0),(.12,.411,.48,.411)],
             'R':[(0,1,0,0),(0,1,.51,1),(.51,1,.51,.49),
                  (.51,.49,0,.49),(.22,.49,.66,0)]}
    for j,c in enumerate('LEMARA'):
        u=x+(j-2.831)*.936*h
        for i,v,I,V in letters[c]:
            rail(p,u+i*h,y,z+h*v,u+I*h,y,z+h*V,.069*h,'Boat white',4)


p=city_parts()
for z,Z,s,t,m in [(-.284,.121,.969,.993,'Keel'),(.116,.571,.993,1.,'Hull black'),
                  (.561,.641,1.,1.,'Boat white'),(.631,.694,1.,1.003,'Pitch'),
                  (.681,.716,1.,.997,'Deck paint')]:
    rings(p,[hull(z,stem*s,.871,beam*s),hull(Z,stem*t,.871,beam*t)],m)
for s in (-1,1):
    for z in (.119,.227,.543):
        panel(p,0,s*beam,z,11.914,.039,.034,'Pitch')
    for i in range(13):
        x=i*.917-5.417
        panel(p,x,s*beam,.141,.049,.059,.404,'Wrought iron')
        if i%3==1 and i!=10:
            rail(p,x,s*beam*1.057,.241,x,s*beam*1.071,.644,.074,'Hull black',7)
    y=s*(beam-.047)
    for i in range(27):
        x=-6.314+.481*i
        p.vertical(x,y,.707,1.003,.017,'Boat white',n=5)
    for z in (.849,.994):
        rail(p,-6.314,y,z,6.191,y,z,.017,'Boat white',5)
    for x in (-4.763,2.617,5.641):
        buoy(p,x,s*(beam+.037),.914,.137)
    for i in range(4):
        x=4.487+i*.316
        rail(p,x,.674*s,.916,x,.717*s,.916,.061,'Boat white',9)
        rail(p,x,.696*s,.916,x,.734*s,.916,.043,'Pitch',9)

for x in (-5.83,5.416):
    panel(p,x,0,.701,1.327,1.369,.341,'Deck paint')
    panel(p,x,0,1.011,1.378,1.393,.054,'Boat white')
    for k in (-1,1):
        p.vertical(x+k*.26,0,1.039,1.217,.073,'Wrought iron',n=7)
        p.vertical(x+k*.26,0,1.203,1.244,.104,'Zinc',n=7)
        p.vertical(x,k*.421,1.071,1.116,.149,'Rigging',n=10)
        p.vertical(x,k*.421,1.114,1.119,.093,'Deck paint',n=9)
panel(p,-.417,0,.691,8.637,1.331,.397,'Shutters')
for j in range(24):
    x=-4.74+j*.359
    for s in (-1,1):
        p.add([(u,s*v,z) for u,v,z in [(x,.677,1.093),(x+.361,.677,1.093),
               (x+.361,0,1.256),(x,0,1.256)]],
              [(0,1,2,3) if s<0 else (3,2,1,0)],'Steel cover' if j%3 else 'Hold')
        rail(p,x,s*.679,1.084,x,0,1.254,.019,'Zinc',4)
        panel(p,x,s*.673,.721,.037,.027,.363,'Walnut')
for x,s in [(-4.737,-1),(3.877,1)]:
    p.add([(x,-.677,1.074),(x,.677,1.074),(x,0,1.256)],
          [(0,1,2) if s>0 else (2,1,0)],'Hold')
# Wheelhouse, radio aerial and two stacks of folded hatch shutters.
panel(p,4.344,0,.691,1.014,1.337,.391,'Boat white')
panel(p,4.344,0,1.071,1.017,1.351,.417,'Window')
panel(p,4.344,0,1.487,1.143,1.464,.066,'Boat white')
for s in (-1,1):
    for i in (-1,0,1):
        panel(p,4.344+i*.491,s*.691,1.031,.041,.053,.471,'Mullion')
        panel(p,4.344+s*.514,i*.619,1.031,.033,.046,.471,'Mullion')
    panel(p,4.344,s*.694,1.411,1.067,.043,.071,'Mullion')
    for j in range(3):
        panel(p,3.641,.363*s,1.217+j*.046,.273,.543,.037,'Zinc')
p.vertical(4.017,.197,1.547,2.147,.019,'Wrought iron',n=5)
p.vertical(4.117,-.197,1.547,1.891,.066,'Boat white',n=7)
p.vertical(4.117,-.197,1.861,1.914,.073,'Madder',n=7)
panel(p,4.947,-beam-.041,.251,1.279,.047,.261,'Hull black')
script(p,4.947,-beam-.076,.301,.143)

# Mooring lines lead back to pairs of iron cleats on the quay.
for s in (-1,1):
    x=s*6.114
    X=x+1.974*s
    y=south-lemara[1]+.069
    rail(p,x,.431,.797,X,y,quay+.177,.034,'Rigging',6)
    rail(p,x,.543,.849,X-.121*s,y,quay+.147,.029,'Rigging',5)
    p.vertical(X,y,quay,quay+.207,.099,'Pitch',n=7)
    p.vertical(X,y,quay+.19,quay+.241,.131,'Railing',n=7)
# A raised gangway crosses the last strip of water.
for i in range(8):
    y=.794+.144*i
    z=.733+i*.077
    panel(p,-2.883,y,z,.717,.147,.076,'Teak')
    for s in (-1,1):
        p.vertical(-2.883+s*.364,y,z,z+.443,.019,'Boat white',n=5)
for s in (-1,1):
    rail(p,-2.883+s*.364,.723,1.149,-2.883+s*.364,1.887,1.736,.023,'Boat white')

p.vertical(-5.041,0,.816,2.614,.034,'Boat white',.017,n=6)
p.vertical(-5.041,0,2.584,2.688,.058,'Leaf gold',n=6)
p.vertical(6.314,0,.791,1.843,.028,'Boat white',n=6)
flags=['Madder','Marigold','Aegean','Linen','Lifebelt','Pine green']
for i in range(23):
    row=[]
    for j in (0,.586,1):
        t=(i+j)/23
        row.append((-5.041+11.354*t,-.103*sin(t*pi),
                    2.173-.381*t-.431*sin(pi*t)))
    A,B,C=row
    rail(p,*A,*C,.011,'Rigging',4)
    p.add([A,B,(B[0]+.043,B[1]-.034,B[2]-.213)],[(0,2,1)],flags[i%6])
draw(p,'Rybi Rynek • Lemara',*lemara)
tricolour('Lemara • bandera',*site(lemara[0]-5.041,lemara[1],2.571),
          .746,['Boat white','Madder'],axis+pi)
for x in (-5.167,4.687):
    flood('Lemara • pomost',xyz(*site(lemara[0]+x,lemara[1]-1.347,1.317)),
          4.737,.417,'ffbd71',xyz(*site(lemara[0]+x,lemara[1],.571)))


group('12  •  Most Staromiejski')
# A single span between stone abutments. The restored lamps at the four
# corners stand on stone pedestals. The inner pairs have smaller heads.
surface('Granite','bfae93',.738,texture=('8e7463',(3.117,2.317,.631),.024))
surface('Parapet','849b88',.491,.361,('3a5a4f',(1.317,.713,.217),.017))
surface('Kerb','dfcaa8',.743,texture=('998771',(1.331,.781,.311),.023))
surface('Bridge strip','ffc579',.476,glow=1.674)
span=south-north
width=6.174


def deck(y):
    t=(y-north)/span
    return quay+.033+3.876*t*(1-t)


def lamp_head(p,u,v,z,h):
    lathe(p,u,v,[(z+k*h,r*h) for k,r in ((0,.048),(.051,.109),
          (.143,.126),(.261,.081))],'Wall lamp',7)
    for i in (0,2,4,6):
        a=i*2*pi/7
        rail(p,u+.083*h*sin(a),v+.083*h*cos(a),z+.041*h,
             u+.104*h*sin(a),v+.104*h*cos(a),z+.261*h,.0117*h,'Wrought iron',4)
    lathe(p,u,v,[(z+k*h,r*h) for k,r in ((.241,.096),(.276,.137),
          (.307,.097),(.373,.041),(.423,.008))],'Wrought iron',7)


def post(p,x,y,z,h=1.617,arms=0):
    lathe(p,x,y,[(z+h*u,w*h) for u,w in [(0,.087),(.147,.061),(.223,.031),
          (.711,.017),(.747,.047),(.791,.027),(.837,.047)]],'Wrought iron',7)
    lamp_head(p,x,y,z+.823*h,.747*h)
    for j in range(arms):
        a=2*pi*j/arms
        X=x+h*.237*cos(a)
        Y=y+h*.237*sin(a)
        rail(p,x,y,z+h*.551,X,Y,z+h*.694,h*.017,'Wrought iron',5)
        rail(p,x,y,z+h*.714,X,Y,z+h*.694,h*.013,'Wrought iron',5)
        lamp_head(p,X,Y,z+.687*h,h*.674)
    flood('Latarnie • bulwary',xyz(*site(x,y,z+h*.899)),
          14.471 if arms else 7.167,.573,'ffc477')


p=city_parts()
steps=42
for j in range(steps):
    v=north+span*j/steps
    V=north+span*(j+1)/steps
    z=deck(v)
    Z=deck(V)
    def strip(x,w,h,H,m):
        rings(p,[[(bridge+u,t,r+k) for u,t,r in [
               (x-w*.5,v,z),(x+w*.5,v,z),(x+w*.5,V,Z),(x-w*.5,V,Z)]]
               for k in (h,H)],m)
    strip(0,width,-.413,0,'Granite')
    strip(0,2.631,-.017,.024,'Setts')
    for s in (-1,1):
        strip(2.146*s,1.671,-.037,.053,'Kerb')
        strip(1.436*s,.054,.047,.059,'Rose granite')
        strip(2.911*s,.374,.017,.117,'Limestone')
        strip(2.971*s,.413,-.211,-.063,'Pale stone')
        strip(3.087*s,.147,-.264,-.213,'Bridge strip')
        x=bridge+s*2.964
        for h in (.163,.518):
            rail(p,x,v,z+h,x,V,Z+h,.024,'Railing',5)
        p.vertical(x,v,z+.111,z+.581,.031,'Railing',n=5)
        if j%2==0:
            p.vertical(x,v,z+.511,z+.594,.053,'Leaf gold',.027,n=6)
        # Cast-iron posts and alternating open diamonds.
        mid=(v+V)*.5
        level=(z+Z)*.5
        for t,r in [(v,z),(V,Z)]:
            for h in (.181,.514):
                rail(p,x,t,r+.343,x,mid,level+h,.016,'Railing',4)
        if j%7==1 and s>0:
            flood('Most • iluminacja',xyz(*site(x,v,z-.433)),2.917,.487,'ffa561')
for s in (-1,1):
    for i in (0,14,28,42):
        y=north+(i+.49*(1 if i==0 else -1 if i==42 else 0))*span/steps
        x=bridge+s*2.963
        z=deck(y)
        if i in (0,42):
            frieze(p,x,y,[(z-.126,.611,.611),(z+.136,.637,.614),
                   (z+.637,.553,.553),(z+.697,.743,.743),
                   (z+.803,.643,.647)],'Blockwork')
            post(p,x,y,z+.793,1.671,3)
        else:
            post(p,x,y,z+.071,1.743,2)
        if i!=42:
            p.vertical(x,y,z+.077,z+.197,.113,'Railing',n=7)
for y,s in [(north,1),(south,-1)]:
    panel(p,bridge,y+s*.171,-.411,width+.817,.861,1.403,'Blockwork')
    panel(p,bridge,y+s*.231,.314,width+.741,.977,.117,'Ashlar')
    panel(p,bridge,y+s*.197,.771,width+.814,1.113,.231,'Pale stone')
draw(p,'Staromiejski • przeprawa')

visitors=['93272d','ca4835','266268','ffdc85','25468e','674642','516583',
          'f19549','773b6f','4f6e52','ffd6a9','f1f2e2','c86666','344055']
strollers('Mostowa • spacer',31371,[(*site(bridge+x,y,deck(y)+.053),n) for x,y,n in [
          (-2.117,-6.417,2),(-1.831,-8.611,2),(1.941,-9.413,3),(.611,-13.413,2),
          (-2.447,-14.617,2),(2.314,-17.614,3),(-.77,-18.713,1),(1.116,-19.671,1),
          (-2.116,-21.641,2),(1.374,-23.617,3),(-1.314,-26.641,2)]],visitors,scale=.528)


group('13  •  Przechodzący przez rzekę')
surface('River bronze','a47749',.417,.507,('372b26',(.874,.713,1.671),.021))
surface('Walking bronze','6b5844',.483,.521,('2e2b26',(1.174,.713,1.771),.021))
surface('Balance','705f41',.413,.461,('352f26',(.917,1.271,1.417),.017))
wire=10.676
middle=(south+north)*.5
stays=span*.5+1.674


def cable(t):
    return wire,middle+t*stays,2.447+1.331*t*t


p=city_parts()
for i in range(24):
    rail(p,*cable(i/12-1),*cable((i+1)/12-1),.023,'Balance',5)
for s in (-1,1):
    x,y,z=cable(s)
    lathe(p,x,y,[(quay,.167),(quay+.314,.117),(z-.314,.051),(z,.061)],'Pitch',7)
    oval(p,x,y,z,.077,.077,.107,'Leaf gold',8)
    rail(p,x,y,z,x+.341,y+s*1.371,quay+.074,.023,'Wrought iron')
draw(p,'Brda • lina')

# Small bronze balancing figure. The feet sit astride the same
# parabola as the wire and the shoulders counter the splayed knees.
p=city_parts()
bronze='River bronze'
shadow='Walking bronze'
for s in (-1,1):
    foot=(0,.181*s,.041)
    hip=(s*.061,0,.547)
    knee=(s*.037,s*.131-.049,.311 if s>0 else .296)
    p.tube(hip,knee,.073,bronze,.041,n=8)
    p.tube(knee,foot,.053,bronze,.026,n=7)
    oval(p,*knee,.043,.044,.044,bronze,7)
    oval(p,0,.181*s-.036,.036,.039,.086,.039,shadow,7)
lathe(p,0,0,[(.491,.074),(.553,.116),(.624,.091),(.679,.082),
      (.794,.133),(.844,.144),(.889,.064),(.964,.043)],bronze,10,stretch=.699)
oval(p,-.019,-.051,1.013,.077,.076,.108,bronze)
oval(p,-.017,-.037,1.076,.079,.076,.064,shadow)
p.tube((-.034,-.097,1.031),(-.046,-.149,.997),.024,bronze,.013,n=6)
for s in (-1,1):
    elbow=(s*.251,-.077,.693-.033*s)
    hand=(s*.281,-.211,.631-.041*s)
    p.tube((s*.114,0,.841),elbow,.047,bronze,.031,n=8)
    p.tube(elbow,hand,.034,bronze,.021,n=7)
    oval(p,*hand,.034,.026,.043,bronze,7)
rail(p,-1.541,-.211,.856,1.541,-.211,.406,.017,'Leaf gold',6)
p.tube((1.514,-.211,.413),(1.694,-.211,.384),.059,'Leaf gold',.004,n=4)
for s in (-1,1):
    p.add([(-1.504,-.211,.856),(-1.584,-.211,.856+s*.086),
           (-1.414,-.211,.841+s*.069),(-1.351,-.211,.829)],[(0,1,2,3)],bronze)
draw(p,'Brda • krok nad wodą',*cable(-.051)).scale=(1.19,)*3
flood('Brda • figura',xyz(*site(wire-.911,middle-2.114,3.113)),12.671,.541,
      'ffb766',xyz(*site(wire,middle-.691,3.153)))

# The companion swallow on the high side of the rope.
p=city_parts()
oval(p,0,0,.097,.059,.133,.057,'Pitch',8)
oval(p,0,.119,.131,.047,.054,.053,'Pitch',7)
for s in (-1,1):
    p.add([(0,.081,.093),(s*.111,-.041,.151),(s*.161,-.211,.197),
           (s*.047,-.144,.103),(0,-.081,.113)],[(0,1,2,3,4)],'Pitch')
    p.tube((0,-.061,.117),(s*.073,-.284,.077),.027,'Pitch',.003,n=4)
draw(p,'Brda • jaskółka',*cable(.173))


group('14  •  Rybi Rynek')
houses=Random(10751)
finishes=['Dusty rose','Eggshell blue','Marigold','Limewash','Sage','Stair yellow',
          'Brick pink','Pale stone','Ochre','Ivory','Bone white']
pitches=['Amber tile','Cherry tile','Zinc','Sienna tile','Amber tile']
canopies=['Rosewood','Pine green','Aegean','Madder','Smalt']
shop_lights=[]


def sash(p,x,y,z,w,h,trim,detail=1):
    pane(p,x,y-.021,z-.046,1.22*w,h+.107,trim)
    pane(p,x,y-.034,z,w,h,houses.choice(glass))
    panel(p,x,y-.071,z-.044,1.367*w,.151,.067,trim)
    panel(p,x,y-.047,z,.036,.043,h,'Chestnut')
    panel(p,x,y-.047,z+h*.673,w,.043,.031,'Chestnut')
    if not detail:
        return
    panel(p,x,y-.061,z+h,1.263*w,.161,.093,trim)
    for side in (-1,1):
        panel(p,x+side*.571*w,y-.046,z,.077,.081,h,trim)
    if detail==2:
        polygon(p,[(x-.764*w,z+h+.076),(x+.764*w,z+h+.076),
                   (x,z+h+.226)],y-.143,.199,trim)
        for s in (-1,1):
            rail(p,x,y-.144,z+h+.227,x+s*.761*w,y-.144,z+h+.097,.029,'Pale stone')
        panel(p,x,y-.037,z-.263,1.184*w,.051,.216,'Putty')
        pane(p,x,y-.071,z-.23,1.114*w,.136,trim)


def balcony(p,x,y,z,w):
    panel(p,x,y-.163,z-.091,w+.119,.475,.087,'Limestone')
    for i in range(3):
        d=i*.146+.087
        panel(p,x,y-.377,z+d,w,.037,.032,'Wrought iron')
        for s in (-1,1):
            panel(p,x+s*w*.484,y-.167,z+d,.037,.384,.033,'Wrought iron')
    count=max(3,round(w/.119))
    for j in range(count):
        u=x+(j/(count-1)-.5)*w
        p.vertical(u,y-.377,z,z+.406,.016,'Wrought iron',n=5)


def storefront(p,x,y,z,w,h,cloth,lit,shade=False):
    arch(p,x,y-.037,z+.094,w*.793,h-.217,w*.296,'Chestnut')
    arch(p,x,y-.061,z+.133,w*.699,h-.307,w*.261,
         houses.choice(['Bookstall','Restaurant']) if lit else 'Glazing')
    for s in (-1,0,1):
        panel(p,x+s*.231*w,y-.077,z+.106,.034,.043,h-.389,'Chestnut')
    panel(p,x,y-.081,z+h*.624,w*.757,.051,.043,'Chestnut')
    for s in (-1,1):
        panel(p,x+s*.441*w,y-.061,z,.117,.178,h-.384,'Limestone')
        panel(p,x+s*.441*w,y-.074,z+h-.431,.197,.233,.087,'Lime')
    if shade:
        for j in range(7):
            u=x+(j-3)*w*.139
            m=cloth if j%2==0 else 'Linen'
            p.add([(u+s*w*.071,y+v,z+h-Z)
                   for v,Z in [(-.774,.369),(-.051,.166)] for s in (-1,1)],
                  [(0,1,3,2)],m)
            panel(p,u,y-.741,z+h-.477,w*.141,.079,.117,m)
    else:
        archivolt(p,x,y-.119,z+h-.174-w*.296,w*.397,w*.296,.051,.114,'Lime',8)



def house(u,v,a,w,L,h,n,bays,wall,tile,style=0):
    p=city_parts()
    H=h/n
    step=w/bays
    trim='Pale stone' if style%2 else 'Lime'
    panel(p,0,L/2,-.131,w,L,h+.154,wall)
    for z,b,t,m in [(0,.091,.174,'Ashlar'),(H-.071,.214,.113,trim),
                    (H+.074,.121,.069,trim),(h-.243,.133,.123,trim),
                    (h-.061,.281,.124,trim)]:
        panel(p,0,L/2,z,w+b,L+b,t,m)
    for i in range(bays):
        x=(i+.5-bays*.5)*step
        storefront(p,x,0,0,step,H,canopies[style%5],(i+style)%4!=0,style%3==1)
        for j in range(1,n):
            z=j*H+.241
            sash(p,x,0,z,.446*step,.557*H,trim,2 if j==1 and style%2 else 1)
            if i==bays//2 and j==1 and style%3!=0:
                balcony(p,x,0,z-.067,step*1.137)
        panel(p,x,-.036,h-.329,.241,.126,.144,trim)
    for s in (-1,1):
        for j in range(round(h/.341)):
            panel(p,s*(w/2-.091),-.031,j*.341,.217+.114*(j%2),.191,.243,trim)
    r=.364*L
    frieze(p,0,L/2,[(h,w+.131,L+.247),(h+r,w-.476,.157)],tile)
    rail(p,-w*.473,L*.5,h+r,w*.473,L*.5,h+r,.083,'Lead' if tile=='Zinc' else 'Brick cap',6)
    for s in (-1,1):
        panel(p,w*.361*s,L*.43,h+.167,.363,.391,r+.017,'Old brick')
        panel(p,w*.361*s,L*.43,h+r+.133,.437,.469,.103,'Brick trim')
        if style%3==2:
            x=w*.261*s
            panel(p,x,.711,h-.013,.751,1.341,.677,wall)
            pane(p,x,-.031,h+.063,.461,.524,'Gallery glass')
            frieze(p,x,.61,[(h+.627,.883,1.676),(h+.974,.084,1.471)],tile)
    if style%3==0:
        # A pair of flattened volutes flank a high attic window.
        panel(p,0,.321,h,w*.631,.817,.463,wall)
        panel(p,0,.241,h,w*.371,.537,1.213,wall)
        panel(p,0,.211,h+1.141,w*.413,.641,.121,trim)
        shutter(p,0,-.071,h+.197,.561,.831,True)
        polygon(p,[(-w*.197,h+1.224),(w*.197,h+1.224),(0,h+1.784)],-.113,.491,trim)
        for s in (-1,1):
            oval(p,w*.261*s,.041,h+.673,.231,.121,.243,trim,8)
            panel(p,w*.169*s,-.091,h+.087,.176,.164,1.184,trim)
    draw(p,'Grodzka • kamienica',u,v,quay,a)
    for s in (-1,1):
        p=city_parts()
        for j in range(n):
            for i in (-1,0,1):
                sash(p,i*L*.317,0,j*H+.271,.491,.557*H,trim,0)
        draw(p,'Podwale • oficyna',*move(u,v,a,s*w/2,L/2),quay,a+s*pi/2)
    X,Y=move(u,v,a,0,-.713)
    flood('Grodzka • sklepy',xyz(*site(X,Y,quay+.673)),7.317,.711,'ffbb74')


for row in [(-15.736,4.647,0,4.375,4.157,4.127,3,3,'Brick pink','Zinc',3),
            (-11.627,4.413,0,3.671,4.743,3.827,3,3,'Stair yellow','Amber tile',7),
            (11.761,1.341,0,4.211,5.437,4.613,3,3,'Ivory','Cherry tile',1),
            (11.83,7.147,0,4.114,5.274,4.914,3,3,'Dusty rose','Zinc',5),
            (23.644,.311,0,4.831,5.176,4.743,3,4,'Limewash','Zinc',2),
            (28.447,.544,0,4.474,4.791,4.381,3,3,'Marigold','Sienna tile',3),
            (33.473,.139,0,5.211,5.116,5.147,4,4,'Sage','Amber tile',1),
            (37.983,.147,0,3.337,4.786,4.373,3,3,'Brick pink','Zinc',2),
            (-41.341,.361,0,4.141,4.931,4.671,3,3,'Sage','Cherry tile',4)]:
    house(*row)


group('15  •  Pałacyk Lloyda')
# Brick and pale stucco on the former shipping office, including its
# narrow turret and weathervane above the tall Northern Renaissance gable.
lloyd=(-21.411,.517)
p=city_parts()
panel(p,0,2.616,-.117,6.471,5.231,3.741,'Old brick')
panel(p,0,2.616,0,6.583,5.317,.543,'Lime masonry')
for z,w,t in [(.417,.134,.181),(1.777,.184,.157),(2.114,.077,.089),
              (3.41,.151,.113),(3.583,.314,.139)]:
    panel(p,0,2.616,z,6.471+w,5.231+w,t,'Lime')
frieze(p,0,2.617,[(3.711,6.711,5.543),(5.137,4.147,.143)],'Zinc')
for i in range(-2,3):
    x=i*1.231
    for j in (0,1):
        z=.577+j*1.64
        if j==0:
            shutter(p,x,-.173,z,.691,.979,i%2==0)
            archivolt(p,x,-.271,z+.721,.364,.264,.104,.163,'Pale stone',8)
        else:
            sash(p,x,-.137,z,.647,.973,'Lime',2)
for x in (-3.11,3.11):
    for j in range(11):
        panel(p,x,-.061,.321*j,.323+.14*(j%2),.247,.176,'Pale stone')
panel(p,0,-.057,1.873,2.174,.257,2.483,'Old brick')
panel(p,0,-.073,3.441,2.417,.386,.193,'Lime')
polygon(p,[(-1.14,4.167),(1.14,4.167),(0,5.714)],-.151,.819,'Old brick')
for s in (-1,1):
    for j in range(4):
        x=s*(1.012-.243*j)
        h=4.431+.421*j
        panel(p,x,.264,3.681,.311,.817,h-3.681,'Old brick')
        panel(p,x,.219,h,.391,.971,.101,'Pale stone')
        oval(p,x,-.127,h+.171,.086,.083,.119,'Pale stone',7)
    panel(p,s*.911,-.166,1.876,.147,.214,2.524,'Lime')
shutter(p,0,-.261,3.977,.663,1.119,True)
archivolt(p,0,-.321,4.839,.361,.281,.073,.187,'Lime',8)
oval(p,0,-.217,5.413,.147,.126,.163,'Pale stone',8)
# Quarter bays of the roof tower.
x,y=2.571,1.191
panel(p,x,y,2.857,1.511,1.511,1.626,'Old brick')
for h in (3.417,4.327):
    panel(p,x,y,h,1.676,1.676,.093,'Pale stone')
lathe(p,x,y,[(4.371,.983),(4.514,.714),(5.471,.661)],'Old brick',8,pi/8)
lathe(p,x,y,[(5.341,.683),(5.441,.774),(5.573,.831)],'Lime',8,pi/8)
lathe(p,x,y,[(5.561,.837),(5.817,.557),(6.417,.331),
             (6.613,.271),(7.411,.071)],'Sheet copper',8,pi/8)
p.vertical(x,y,7.311,7.937,.024,'Pitch',n=6)
oval(p,x,y,7.461,.098,.098,.121,'Leaf gold',7)
rail(p,x-.317,y,7.777,x+.421,y,7.777,.023,'Leaf gold')
polygon(p,[(x+.416,7.673),(x+.614,7.777),(x+.416,7.901)],y,.046,'Leaf gold')
draw(p,'Lloyd • biuro',*lloyd,quay)
for j in range(-2,4):
    a=j*pi/4
    p=city_parts()
    shutter(p,0,-.073,4.636,.267,.484,j%2==0)
    draw(p,'Lloyd • wieżyczka',*move(lloyd[0]+x,lloyd[1]+y,a,0,-.64),quay,a)
p=city_parts()
for i in range(-1,2):
    for j in (0,1):
        shutter(p,i*1.413,-.047,.556+j*1.713,.713,.991,i==j)
draw(p,'Lloyd • elewacja',lloyd[0]+3.241,lloyd[1]+2.617,quay,pi/2)
for i in (-1,1):
    flood('Lloyd • fasada',xyz(*site(lloyd[0]+i*1.641,-1.541,quay+.611)),
          29.714,.711,'ffd38a',xyz(*site(lloyd[0]+i*1.716,.517,quay+3.116)))


group('16  •  Szklane Spichrze')
# The two glass arches behind Rybi Rynek repeat the Dutch roof profile
# in reflective panels, framed by the brick walls of the banking halls.
for i,c in enumerate(('376678','688a94','8ca6ab','42576e','2b5665')):
    surface('Facade glass '+str(i),c,.221,.661,('142e44',(.743,1.713,.761),.014))
for j,u in enumerate((-28.17,-35.17)):
    v=.381+.477*j
    p=city_parts()
    L=9.681
    starts=2.113-.491*j
    rise=4.317+.317*j
    panel(p,0,L*.5,-.127,6.174,L,starts+.131,'Old brick')
    panel(p,0,L*.5,.036,6.247,L+.127,.224,'Pale stone')
    panel(p,0,L*.5,starts-.037,6.291,L+.173,.137,'Old copper')
    for x in (-1.931,-.643,.643,1.931):
        panel(p,x,0,.417,.974,.107,starts-.494,'Gallery glass')
        rail(p,x,-.073,.417,x,-.073,starts-.077,.041,'Parapet',4)
    N=10
    for i in range(N):
        t=i/N
        T=(i+1)/N
        w,W=3.117*profile(t,True),3.117*profile(T,True)
        z,Z=starts+t*rise,starts+T*rise
        m='Facade glass '+str((10-i)//3)
        for s in (-1,1):
            for k in range(7):
                a=k*L/7
                b=(k+1)*L/7
                p.add([(w*s,a,z),(w*s,b,z),(W*s,b,Z),(W*s,a,Z)],
                      [(0,1,2,3) if s>0 else (3,2,1,0)],
                      'Facade glass '+str((11-i+k%3)//3))
                rail(p,s*w,a,z,s*W,a,Z,.041,'Parapet',4)
            rail(p,s*w,0,z,s*w,L,z,.031,'Seams',5)
        p.add([(-w,0,z),(w,0,z),(W,0,Z),(-W,0,Z)],[(0,1,2,3)],m)
        rail(p,-w,-.013,z,w,-.013,z,.026,'Seams',4)
        for k in range(-3,4):
            x=k*.871
            if abs(x)>=w:
                continue
            r=min(1,(w-abs(x))/(w-W))
            rail(p,x,-.029,z,x,-.029,z+r*(Z-z),.029,'Zinc',4)
    draw(p,'Grodzka • nowe spichrze',u,v,quay)


group('17  •  Katedra św. Marcina i Mikołaja')
# The main nave extends west along the river. Above its eastern gable
# stands the small Baroque lantern, above the north chapel a copper dome.
fara=(23.641,10.684)

def lancet(p,x,y,z,w,h,m):
    polygon(p,[(x-w*.5,z),(x+w*.5,z),(x+w*.5,z+h-.714*w),
               (x+w*.351,z+h-.413*w),(x,z+h),
               (x-w*.351,z+h-.413*w),(x-w*.5,z+h-.714*w)],y,.081,m)


def bulb(p,x,y,z,profile,top,rib,r,h,n=16):
    rows=[(z+h*t,w*r) for t,w in profile]
    lathe(p,x,y,rows,top,n,pi/n)
    for i in range(n):
        a=pi*(2*i+1)/n
        u,v=cos(a),sin(a)
        for (Z,R),(H,W) in zip(rows,rows[1:]):
            rail(p,x+u*R,y+v*R,Z,x+u*W,y+v*W,H,.012*r,rib,4)



p=city_parts()
panel(p,0,0,-.147,6.671,5.734,5.271,'Gate brick')
panel(p,-4.717,0,-.147,3.773,4.143,4.611,'Portal brick')
for x,w,L,z in [(0,6.673,5.747,5.113),(-4.721,3.771,4.151,4.414)]:
    for t in (-.414,-.233,-.073):
        panel(p,x,0,z+t,w+.157,L+.161,.114,'Lime masonry' if t<-.311 else 'Ochre red')
    frieze(p,x,0,[(z,w+.216,L+.331),(z+L*.573,w+.169,.117)],'Cherry tile')
    rail(p,x-w*.5,0,z+L*.573,x+w*.5,0,z+L*.573,.093,'Brick cap',6)
    for s in (-1,1):
        panel(p,x+w*.5*s,-L*.5,.414,.397,.713,z-.63,'Gate brick')
        panel(p,x+w*.5*s,-L*.5,z-.247,.447,.773,.157,'Dark vermilion')
    for i in range(-1,2):
        X=x+i*w*.291
        y=-L/2
        z0=z-3.731
        lancet(p,X,y-.063,z0,w*.194,3.117,'Brick trim')
        lancet(p,X,y-.083,z0+.117,w*.174,2.83,'Recess')
        for j in (-1,0,1):
            u=X+j*w*.046
            lancet(p,u,y-.11,z0+.166,.043*w,2.413-.18*abs(j),
                   'Amber glass' if (i+j)%2 else 'Glazing')
        panel(p,X,y-.147,z0+.971,w*.179,.067,.047,'Old brick')
        panel(p,X,y-.077,z0-.041,w*.193,.174,.071,'Dark vermilion')
# The white blind arches in the western gable step down on either side.
draw(p,'Fara • korpus',*fara,quay)
for s in (-1,1):
    p=city_parts()
    for j in range(-5,6):
        z=8.441-.591*abs(j)
        x=j*.496
        panel(p,x,.017,4.841,.514,.241,z-4.841,'Gate brick')
        panel(p,x,-.017,z,.547,.386,.084,'Dark vermilion')
        panel(p,x-.213,-.074,4.947,.091,.211,z-4.713,'Portal brick')
        if abs(j)<5:
            lancet(p,x,-.114,5.121,.284,z-5.161,'Limewash')
            lancet(p,x,-.144,5.214,.197,z-5.316,'Ochre red')
    draw(p,'Fara • szczyty',fara[0]+s*3.337,fara[1],quay,s*pi/2)
p=city_parts()
x=-2.667
lathe(p,x,0,[(7.691,.741),(8.144,.617),(8.273,.661)],'Portal brick',8,pi/8)
bulb(p,x,0,8.214,[(0,.851),(.171,1),(.394,.971),(.79,.596),(1,.583)],
     'Turret copper','Copper seam',.716,.867,8)
for i in range(8):
    a=i*pi/4
    p.vertical(x+.343*cos(a),.343*sin(a),9.013,9.714,.063,'Sheet copper',n=6)
bulb(p,x,0,9.647,[(0,.846),(.084,1),(.324,.944),(.59,.337),(1,.078)],
     'Fresh copper','Copper seam',.551,1.013,8)
p.vertical(x,0,10.571,11.073,.021,'Dark bronze',n=6)
rail(p,x-.144,0,10.941,x+.144,0,10.941,.021,'Leaf gold')
oval(p,x,0,10.674,.077,.074,.079,'Leaf gold',7)
panel(p,.713,-3.117,.071,2.171,2.147,3.847,'Old brick')
panel(p,.713,-3.117,3.869,2.314,2.214,.147,'Lime')
bulb(p,.713,-3.117,3.969,[(0,1),(.271,.974),(.741,.686),(1,.174)],
     'Turret copper','Copper seam',1.131,1.186,12)
p.vertical(.713,-3.117,5.066,5.691,.199,'Fresh copper',.076,n=8)
lancet(p,.713,-4.211,1.517,.941,1.914,'Glazing')
draw(p,'Fara • sygnaturka',*fara,quay)
flood('Fara • sygnaturka',xyz(*site(fara[0]-4.117,6.043,7.341)),41.371,.871,
      'ffb677',xyz(*site(fara[0]-2.671,fara[1],9.141)))


group('18  •  Stare Miasto')
edge=District('Podwale',29247,.083,clear=(-4.,46.))
roofs=Random(83361)
roofs.getrandbits(32*4197)   # the rows on the near bank keep their shapes
brick='a94f36'


def street_row(city,x,X,d,s,h,z=quay-.193,turn=0,local=False,rich=False):
    while X-x>s*.447:
        w=min(X-x,s*roofs.uniform(.764,1.263))
        u=x+w*.5
        v=d+roofs.uniform(-.129,.094)
        a=turn+roofs.uniform(-.127,.091)
        if local:
            u,v,_=site(*move(0,0,turn,u,v))
            a+=axis
        H=h*roofs.uniform(.763,1.211)
        L=s*roofs.uniform(.654,.818)
        n=max(2,round(w/(s*.269)))
        floors=max(2,round(H/(s*.227)))
        shape=roofs.choice(['hip','gable','gable'])
        tile=roofs.choice(pitches)
        wall=roofs.choice(finishes)
        if rich:
            city_house(u,v,z,w,L,H,wall,shape,a,floors=floors,bays=n,roof_mat=tile,
                       roof_h=.317*L,dormers=n//2,detail=1,balconies=round(x)%3==0)
        else:
            city.house(u,v,z,w,L,H,floors,wall,tile,a,style=shape,rise=.34*L,
                       bays=n,dormers=city==edge,chimneys=1,trim='Pale stone')
        x+=w+roofs.uniform(.093,.317)


street_row(edge,9.714,16.716,9.911,4.211,3.447)
street_row(edge,26.417,46.374,10.113,4.711,3.771)
street_row(edge,30.173,47.371,5.671,4.667,3.814)
street_row(edge,32.431,46.691,.471,4.571,3.871)
street_row(edge,32.831,46.871,-4.671,4.911,4.417)


def inland(x,d):
    """Distance of a place from the fronts of the granaries."""
    return (d-granaries[1])*cos(axis)-(x-granaries[0])*sin(axis)


town=bd.City('Stare Miasto',1346,near=16.,far=76.,top=.4325,level=quay-.03,turn=-.43,shrink=.4,
             cell=(11.8,9.2),storey=.8,pitch=.47,street=.66,haze=(.03,.35),sky=.1,start=-12.)
lowland=town.base


def terrain(d):
    """The old town by the river, the wooded escarpment, then the plateau of Szwederowo."""
    t=min(1.,max(0.,(d-39.)/11.))
    return lowland(d)+2.35*t*t*(3-2*t)


town.base=terrain


def bobola():
    """St Andrew Bobola's tower: gables and pinnacles around the foot of a copper spire."""
    h,w=8.9,1.6
    y,z=-.36*h-.35*w,.5*h
    b=bd.church(h,1,wall=brick,roof='a4513b',head='needle',slim=w/.15/h,storeys=4,pointed=True)
    for k in range(4):
        foot=[(*bd._turned(0,y,k*pi/2,s*.44*w,.54*w),z) for s in (-1,1)]
        b.face([*foot,(*bd._turned(0,y,k*pi/2,0,.54*w),z+1.05*w)],brick)
        for u,t in ((-.17,.42),(0,.62),(.17,.42)):
            bd._pane(b,0,y,k*pi/2,.55*w,u*w,z+.1*w,.11*w,t*w,'e6cfa9',True)
    return b


def town_hall():
    """The former Jesuit college. Two bays step forward from its long front."""
    b=city_parts()
    wall=bd.facade('f6ebd3',.5,.88,pane=(.4,.6),lit=.42)
    for x,y,w,l in ((0,0,8.4,2.9),(-2.7,-.22,1.7,2.9),(2.7,-.22,1.7,2.9)):
        b.block(x,y,1.32,w,l,2.64,wall)
        b.block(x,y,2.71,w+.22,l+.22,.14,'ece4d4')
    frieze(b,0,0,[(2.78,8.7,3.2),(4.1,5.9,.16)],'b7604a')
    for i in range(5):
        x=(i-2)*1.22
        for y in (-.98,.98):
            b.block(x,y,3.2,.42,.72,.5,'f6ebd3')
            frieze(b,x,y,[(3.45,.54,.86),(3.7,.04,.7)],'b7604a')
    for x in (-1.83,1.83):
        b.block(x,.2,4.1,.3,.34,.7,'b77f63')
    return b


def water_tower():
    """Brick drum on the edge of the escarpment. The tank juts out below the platform and spire."""
    b=city_parts()
    lathe(b,0,0,[(0,.76),(.24,.68),(2.3,.62),(2.52,.82)],brick,24,pi/24)
    for k in range(8):
        bd._pane(b,0,0,k*pi/4,.67,0,.45,.21,1.5,'cool' if k%2 else 'e6cfa9',True)
    lathe(b,0,0,[(2.52,.88),(2.62,.88)],'dcbb93',24,pi/24)
    lathe(b,0,0,[(2.62,.81),(3.22,.81)],brick,24,pi/24)
    for k in range(12):
        bd._pane(b,0,0,k*pi/6,.82,0,2.72,.19,.38,'cool' if k%2 else 'e6cfa9',True)
        q=bd._turned(0,0,k*pi/6,0,.82)
        b.block(*q,3.27,.2,.2,.24,brick)
    lathe(b,0,0,[(3.2,.8),(3.72,.4)],'66706f',24,pi/24)
    lathe(b,0,0,[(3.72,.46),(3.8,.46)],'dcbb93',12)
    lathe(b,0,0,[(3.8,.27),(4.16,.27)],brick,6,pi/6)
    for k in range(6):
        bd._pane(b,0,0,k*pi/3,.25,0,3.86,.13,.24,'honey')
    lathe(b,0,0,[(4.14,.37),(4.36,.2),(5.1,.02)],'copper',6,pi/6)
    return b


def opera():
    """Opera Nova on Mill Island: pale drums that run into one another."""
    b=city_parts()
    for x,y,r,h,n in ((0,0,2.3,2.7,24),(3.3,.8,1.9,2.3,20),(1.7,3.,2.5,3.6,28)):
        lathe(b,x,y,[(0,r),(h,r),(h,r-.12),(h-.09,r-.14)],'f3eee4',n,pi/n,caps=False)
        lathe(b,x,y,[(h-.09,r-.14),(h-.06,.62*r),(h+.34,.6*r)],'9b9a97',n,pi/n)
        for k in range(n):
            if k%3:
                bd._pane(b,x,y,2*pi*k/n,r*cos(pi/n)+.012,0,.4,.22*r/2.5,h-.62,'cool' if k%4 else 'honey')
    return b


def groves(x,d):
    """True where trees stand on the escarpment. The meadows between them stay open."""
    return sin(.37*x+1.1*sin(.4*d))+.8*sin(.83*x-.5*d)>-.35


def districts(x,d):
    chance=Random(round(97*x+61*d)).random()
    if d<37:
        return 'square' if chance<.07 else 'old'
    if d<50.5:
        return 'field'
    return 'park' if chance<.1 else 'villas'


# Room for the houses along the quay and for the rows west of the cathedral.
town.reserve(*site(0,5.7)[:2],130.,15.4,axis)
town.reserve(37.3,2.9,23.6,19.4)
town.reserve(13.2,9.9,8.,4.)
for x,d,r,h in ((13.,51.,7.,.5),(-21.,50.,8.,.35),(-4.,50.,6.,-.3)):
    town.hill(x,d,r,h)
town.put(bobola(),*town.spot(-9.2,.4625),1.25,name='Kościół św. Andrzeja Boboli',haze=.08,flood=.3)
market=town.spot(11.9,.4545)
town.put(town_hall(),*market,-.8,name='Ratusz',haze=.08,flood=.35,scale=.88)
town.reserve(market[0]-5.6,market[1]-6.2,8.6,13.,-.8)   # Stary Rynek
town.put(water_tower(),*town.spot(7.2,.414),.2,name='Wieża ciśnień',haze=.1,flood=.4)
town.put(opera(),*town.spot(20.1,.4655),-.1,name='Opera Nova',haze=.05,flood=.25)
for u,top,h,w,a in ((-19.,.4085,1.7,2.4,-.4),(-17.6,.4088,1.7,2.4,-.4),(-13.4,.4082,1.7,2.4,-.3),(-12.,.4082,1.7,2.4,-.3),
                    (-5.9,.409,1.6,2.6,-.4),(-4.5,.4088,1.6,2.6,-.4),(-3.1,.4086,1.6,2.6,-.4),
                    (4.4,.4085,1.9,2.3,-.35),(5.6,.4083,1.9,2.3,-.35),(9.6,.4086,1.6,2.7,-.3),
                    (12.6,.4088,1.7,2.6,-.4),(14.,.4086,1.7,2.6,-.4),(19.4,.4085,1.8,2.4,-.4)):
    town.put(bd.skyscraper(h,w,.62,style='slab',pitch=.2,storey=.21),*town.spot(u,top),a,name='Szwederowo • blok')
town.avenue([(-17.,28.),(-13.,39.),(-9.5,49.),(-13.,64.),(-9.,75.)],1.7)
slope=Random(551)
for _ in range(1300):
    d=slope.uniform(36.5,50.5)
    x=slope.uniform(-1,1)*town.lens.reach(d)
    if groves(x,d):
        town.tree(x,d,town.size(d)*slope.uniform(.36,.68))
town.fill(districts,walls=('ead9bb','efe6d6','d9b48c','e3c79a','c98a6a','dfe0d0','a9614a'),
          roofs=('b4553d','a5503c','c26a48','8c4c3a','6d6a72'),old=('gabled','gable','gable'),
          floors=(3,3,4),lit=.32,lamps=0,leafy=.8,crops=('8a9a5a','7f9152','97a463'),apron=.5,
          where=lambda x,d: inland(x,d)>11.5)
town.stats()
forest=.4065
bd.hills('Puszcza Bydgoska',[(-24,.26),(-19,.18),(-14,.24),(-10,.42),(-6,.46),(-2,.6),(3,.56),(8,.7),(12,.56),
                             (16,.72),(20,.6),(24,.7)],d=104.,foot=forest,haze=.2,canopy=.12,lights=14,detail=.8)
bd.hills('Dolina Wisły',[(-24,.86),(-20,.72),(-15,.66),(-10,.8),(-6,.92),(0,.98),(8,1.04),(16,1.1),(24,1.02)],
         d=122.,foot=forest,haze=.55,detail=.7)


group('19  •  Plac Teatralny')
# A second street behind the river walk. The small square opposite the
# former shipping district stays open along the axis of the crossing.
p=city_parts()
patch(p,bridge,-70.614,quay+.011,6.417,84.173,'Setts')
patch(p,bridge,-40.611,quay+.017,96.431,6.374,'Granite')
for s in (-1,1):
    patch(p,bridge+s*2.117,-71.611,quay+.027,.121,84.711,'Kerb')
    patch(p,bridge,-40.611+s*1.941,quay+.029,93.717,.103,'Pale stone')
for x,w in [(-11.641,18.374),(6.136,10.371),(29.167,14.611),(48.321,17.311)]:
    patch(p,x,-34.713,quay+.017,w,4.177,'Square')
    for s in (-1,1):
        patch(p,x,-34.713+s*1.811,quay+.026,w*.961,.114,'Ashlar')
        patch(p,x+s*w*.241,-34.413,quay+.031,w*.43,2.767,'Grass')
for x,y,w,L in [(1.771,-49.774,7.814,6.734),(9.214,-47.647,4.414,5.173),
                (26.131,-46.441,8.114,3.673),(37.617,-51.147,4.817,11.331),
                (27.441,-63.174,8.347,4.171),(26.417,-78.371,14.177,7.417),
                (36.316,-83.914,4.616,8.411)]:
    patch(p,x,y,quay+.016,w+.643,L+.716,'Paving')
    patch(p,x,y,quay+.023,w,L,'Grass')
draw(p,'Ground cover • ogrody')

# A rounded corner, projecting bays and a low copper crown recall the
# broad corner of the former furniture merchant's house.
corner=(25.917,-52.497)
p=city_parts()
panel(p,2.313,1.083,-.126,6.881,5.117,5.517,'Ivory')
panel(p,2.317,1.081,-.147,7.016,5.33,1.571,'Lime masonry')
for i in range(5):
    x=-.347+i*1.313
    storefront(p,x,-1.577,0,1.237,1.491,'Pine green',i%2==0,True)
    for j in range(3):
        z=j*1.26+1.651
        sash(p,x,-1.476,z,.664,.814,'Lime',1)
        if i in (1,3):
            panel(p,x-.611,-1.546,z-.123,.117,.174,1.273,'Pale stone')
for z,t in [(1.437,.161),(4.921,.119),(5.227,.207)]:
    panel(p,2.313,1.083,z,7.163,5.417,t,'Pale stone')
frieze(p,2.314,1.073,[(5.397,7.094,5.411),(6.137,6.171,4.37),
        (6.487,4.217,1.373)],'Lead')
for j in range(4):
    x=.93+1.236*j
    panel(p,x,-1.091,5.374,.637,1.047,.681,'Limestone')
    pane(p,x,-1.641,5.444,.417,.481,'Window')
    frieze(p,x,-.993,[(6.007,.811,1.341),(6.291,.164,1.241)],'Old copper')
x=-.731
y=-.314
lathe(p,x,y,[(0,1.421),(5.314,1.421)],'Lime',16,pi/16)
for z in (1.391,2.614,3.914,5.247):
    lathe(p,x,y,[(z,1.441),(z+.111,1.551),(z+.164,1.537)],'Pale stone',16,pi/16)
bulb(p,x,y,5.379,[(0,1),(.291,.923),(.616,.781),(.917,.391),(1,.151)],
     'Turret copper','Copper seam',1.587,1.371,16)
oval(p,x,y,6.867,.187,.183,.193,'Leaf gold',7)
draw(p,'Plac Teatralny • narożnik',*corner,quay)
for j in range(-5,1):
    a=pi*j/8
    p=city_parts()
    for i in range(4):
        z=1.271*i+.281
        sash(p,0,-.041,z,.364,.774,'Lime',0)
    draw(p,'Plac Teatralny • okna',*move(corner[0]+x,corner[1]+y,a,0,-1.399),quay,a)
for u,v,w,L,h,b,n,m,t,k in [
        (7.661,-58.177,5.114,4.496,4.013,3,4,'Eggshell blue','Cherry tile',7),
        (12.14,-58.377,3.576,5.417,4.436,3,3,'Limewash','Zinc',2),
        (23.811,-59.711,5.194,4.941,4.113,3,3,'Stair yellow','Amber tile',4),
        (29.371,-59.811,5.581,4.411,4.477,3,4,'Dusty rose','Zinc',3),
        (34.481,-59.631,4.137,4.817,4.116,3,3,'Ivory','Cherry tile',8)]:
    house(u,v,0,w,L,h,b,n,m,t,k)

for y,a,b in [(-47.214,-32.441,-2.617),(-47.117,40.117,56.881),
              (-54.641,-27.416,-3.371),(-54.437,40.517,54.174),
              (-61.447,-22.171,4.453),(-61.614,38.621,54.173),
              (-68.641,-15.171,9.131),(-68.117,38.117,54.417),
              (-76.171,-6.131,14.071),(-76.117,39.417,53.411),
              (-84.941,.431,12.741),(-84.214,40.311,55.671),
              (-93.717,3.717,17.671),(-93.116,39.113,59.114)]:
    street_row(edge,a,b,y,5.817,4.747,local=True)
for y,a,b in [(-63.617,5.417,14.417),(-68.571,21.417,36.374),
              (-71.316,9.614,14.411),(-78.317,13.814,18.714),
              (-85.671,15.317,32.347),(-92.147,17.417,29.811),
              (-91.641,34.117,39.117),(-99.917,19.171,42.347),
              (-107.11,21.416,51.716),(-113.371,24.711,52.917)]:
    street_row(edge,a,b,y,6.317,5.333,local=True,rich=y>-103)


group('20  •  Lipy i wierzby')
surface('Auburn','aa572e',.718,texture=('693322',(2.76,2.484,.326),.016))
# A short, wide crown above a walking-height understory. Large figures
# of leaflets are reserved for the trees nearest the camera.
wood=Random(8197)
twigs=Random(19931)
greens=['182e24','365932','497139','668431','87a43b','a4ba43',
        '425c27','799732','9cbb4a','c5a838','db903d','30604f','94a751']
crowns=Batch([foliage('Linden leaf '+str(j),m) for j,m in enumerate(greens)])
branches=city_parts()


def spray(bud,r,h,shade,fine):
    dark,body,sun=shade
    # Groups of broad, palmate leaves at the end of a drooping
    # stem. The youngest leaves open above the older, darker pair.
    for j in range(21 if fine else 12):
        a=j*2.399+wood.uniform(-.339,.354)
        u=wood.uniform(-.91,1.02)
        side=xyz(-sin(a),cos(a),0)
        out=xyz(cos(a),sin(a),0)
        stem=out*r*sqrt(1-.831*u*u)+up*h*u
        base=bud+stem*.471+up*h*.121
        mid=base+stem*.218
        tip=bud+stem
        leaf=wood.choice((body,sun,body) if u>.224 else (dark,body))
        t=side*r*.286
        crowns.face([bud,mid-t,tip,mid+t],leaf)
        for k in range(4 if fine else 3):
            origin=base.lerp(tip,wood.uniform(.121,1.028))
            offset=wood.uniform(.142,.376)*(-1 if k%2 else 1)
            end=origin+(out*.253+side*offset+up*wood.uniform(-.23,.166))*r
            axis=(end-origin).cross(up).normalized()*r*wood.uniform(.086,.169)
            shoulder=origin.lerp(end,.632)+up*.041*r
            colour=wood.choice((leaf,body,sun) if u>-.163 else (dark,leaf))
            crowns.face([origin,shoulder-axis,end,shoulder+axis],colour)


def tree(x,d,z,h,spread=1,yellow=False):
    base=Vector((x,d,z-.071))
    fork=base+Vector((.021,-.008,.383))*h
    branches.tube(base,fork,.028*h,'Auburn',.017*h,n=7)
    shade=wood.choice([(2,7,5),(6,4,9),(3,9,10)]) if yellow else wood.choice([
        (0,1,7),(0,6,4),(1,2,4),(6,3,8),(1,6,2),(0,11,12)])
    fine=-98<d<6 and abs(x)<19
    n=15 if fine else 10
    for j in range(n):
        a=j*2.399+wood.uniform(-.19,.211)
        level=(j+.5)/n
        w=spread*(.477+sin((level+.1)*pi)*.47)*wood.uniform(.151,.231)
        tip=base+Vector((.026+w*cos(a),-.008+w*sin(a),.459+.429*level))*h
        joint=fork.lerp(tip,.462)+up*.034*h
        if j%2==0 or fine:
            branches.tube(fork,joint,h*.012,'Auburn',h*.007,n=5)
            branches.tube(joint,tip,h*.007,'Auburn',h*.003,n=5)
        r=wood.uniform(.134,.179)*h
        spray(xyz(*tip),spread*r,r*1.077,shade,fine)
        if d < -74 and abs(x)<17:
            # The crowns nearest the eye show a few small, curled tips.
            for i in range(12):
                t=i*2.399+a
                side=xyz(-sin(t),cos(t),0)
                axis=xyz(cos(t),sin(t),twigs.uniform(-.886,.866))
                bud=xyz(*tip)+r*axis*.681
                end=bud+r*(axis*.472+up*twigs.uniform(-.229,.177))
                edge=side*r*twigs.uniform(.079,.164)
                heart=bud.lerp(end,.497)+up*.081*r
                crowns.face([bud,heart-edge,end,heart+edge],twigs.choice(shade))


def leaves_flush():
    global branches
    branches.draw('Linden canopy • branches',0,0,0)
    branches=city_parts()
    crowns.flush('Linden canopy')['breeze']=.342



petals=Batch([foliage('Rose leaves '+h,h) for h in ('264d23','46712a','72913c','a1b441')])
blossoms=Batch([surface('Bloom '+h,h,glow=.083) for h in
                ('a63141','eb3a55','e67c39','ffd051','f8d393','ffe8c2')])
petal_rng=Random(471)


def flowerbed(x,d,z,r,tone,shrub=1):
    # Irregular clumps, deep shadows in the centre and a ring of flowers
    # standing a little above the foliage at the sunward edge.
    for j in range(round(34*r*r)):
        a=j*2.399
        f=petal_rng.random()**.5
        X,Y=r*f*cos(a),r*f*sin(a)
        p=xyz(x+X,d+Y,z+.057)
        height=shrub*(.112+.497*sqrt(1-f*f)*petal_rng.uniform(.636,1.123))
        spray=p+up*height
        for k in range(12):
            t=k*2.4+a
            width=petal_rng.uniform(.048,.091)
            tip=spray+xyz(cos(t)*width*2.61,sin(t)*width*2.61,petal_rng.uniform(-.076,.131))
            petals.leaf(p,tip,width,t+pi*.5,petal_rng.choice([0,1,1,2,2,3]),.096)
        if j%4 and f<.958:
            spray+=up*petal_rng.uniform(.094,.154)
            h=petal_rng.choice([tone,tone,tone+1])
            for k in range(9):
                t=k*2.4
                v=xyz(cos(t)*.075,sin(t)*.075,.039+.006*k)
                blossoms.leaf(spray,spray+v,.05,t+pi*.5,h if k%2 else tone+1,.035)




# On the Brda, fine sprays of pale leaves hang from long curved stems.
reeds=Random(24127)
sails=Batch([foliage('Willow '+h,h) for h in
             ('355b32','65823b','95ae45','b4bf4e','d6cc56')])


def willow(u,v,h,spread=1):
    x,d,z=site(u,v,quay)
    root=Vector((x,d,z-.073))
    fork=root+Vector((-.031,.017,.384))*h
    branches.tube(root,fork,h*.037,'Auburn',h*.024,n=8)
    for i in range(13):
        a=i*2.399
        r=(.221+.132*sin(i*2.457))*h*spread
        e=h*(.906-.311*(r/h)+reeds.uniform(-.071,.089))
        point=root+Vector((r*sin(a),r*cos(a),e))
        elbow=fork.lerp(point,.677)+up*h*.131
        branches.tube(fork,elbow,h*.017,'Auburn',h*.009,n=6)
        branches.tube(elbow,point,h*.011,'Auburn',h*.003,n=5)
        spray(xyz(*point),h*.111,h*.137,(1,7,8),False)
        for j in range(17):
            t=j*2.4
            X=reeds.uniform(.081,.131)*h
            head=xyz(*point)+xyz(X*sin(t),X*cos(t),h*reeds.uniform(-.068,.087))
            size=h*reeds.uniform(.294,.631)
            end=head+xyz(.184*X*sin(t),.184*X*cos(t),-size)
            k=2 if j%4 else 1
            side=xyz(-cos(t),sin(t),0)
            arc=xyz(sin(t),cos(t),0)
            sails.leaf(head,end,.013*h,t,k,.031*h)
            for n in range(15):
                step=(n+.123)*.061
                leaf=head.lerp(end,step)+arc*X*.113*sin(step*pi)
                tip=leaf+side*(.034*h*(-1 if n%2 else 1))+arc*h*.011-up*h*.087
                sails.leaf(leaf,tip,.011*h,t+pi*.5,reeds.choice([k-1,k,k,k+1,k+2]),.007*h)


def tub(u,v,h):
    p=city_parts()
    k=h/3.417
    frieze(p,0,0,[(0,.783*k,.783*k),(.514*k,1.041*k,1.041*k)],'Shutters')
    for z,w in [(.141,.893),(.456,1.041),(.504,1.116)]:
        panel(p,0,0,z*k,w*k,w*k,.041*k,'Railing')
    panel(p,0,0,.517*k,.927*k,.927*k,.076*k,'Oak')
    draw(p,'Grodzka • donice',u,v,quay+.017)
    tree(*site(u,v,quay+.541*k),h,.861)
    flowerbed(*site(u,v,quay+.484*k),.547*k,0,.371)


for u,v,h in [(-40.471,-1.311,3.873),(-31.671,-1.044,3.731),(-24.616,-1.347,3.174),
              (-15.474,.147,2.571),(-9.794,-1.143,2.616),(-3.461,-1.181,1.941),
              (3.647,-1.214,1.893),(9.377,-.763,2.574),(14.411,.917,2.717),
              (26.417,-1.031,2.477),(31.371,-1.247,2.771),(36.374,-1.611,3.137)]:
    tub(u,v,h)
for u,v,h in [(-17.977,-1.473,4.181),(21.411,-1.271,4.467),
              (40.417,-1.371,4.873),(-35.714,-1.493,3.866)]:
    willow(u,v,h)
leaves_flush()
sails.flush('Promenade leaves • wierzby')['breeze']=.414

garden=Random(4136)
for u,v,h in [(-16.671,10.677,4.117),(-13.413,11.433,4.414),(-9.411,11.31,4.741),
              (-7.471,11.417,3.741),(-3.116,11.417,4.171),(1.517,11.744,3.714),
              (6.431,10.717,4.117),(9.316,9.671,4.441),(14.484,4.711,3.641),
              (15.413,8.417,4.337),(18.671,5.447,3.811),(19.217,3.317,3.341),
              (15.713,11.431,4.617),(16.616,14.171,5.714),(19.714,15.417,6.231),
              (22.413,6.171,3.731),(26.614,6.514,4.411),(31.617,6.614,4.733),
              (33.416,8.617,5.171),(38.161,6.661,4.914)]:
    tree(*site(u,v,quay),h,garden.uniform(.851,1.147))
wood.getrandbits(32*130196)   # the planting on the near bank keeps its shape
garden.getrandbits(32*165)
leaves_flush()

for u,h in [(-12.471,4.131),(1.273,4.047),(13.117,2.547),(27.341,3.941),
            (39.413,4.471)]:
    willow(u,north-1.471,h,1.017)
for u in (-19.811,-16.471,-9.117,-4.271,3.411,6.114,9.417,11.477,23.411,
          30.617,34.411,37.317,43.117,46.771):
    h=garden.uniform(2.573,3.914)
    tree(*site(u,-34.317,quay),h,.971)
leaves_flush()
sails.flush('Promenade leaves • zieleń')['breeze']=.397

for x,y,n in [(2.117,-49.117,6),(9.174,-47.716,3),(25.741,-46.317,5),
              (37.747,-51.317,6),(27.417,-63.317,5),(26.417,-77.417,7),
              (36.371,-84.647,5)]:
    for j in range(n):
        t=j*2.4
        w=1.074+.416*j
        tree(*site(x+cos(t)*w,y+sin(t)*1.241,quay),garden.uniform(3.147,5.417),
             garden.uniform(.871,1.243),garden.random()<.123)
for u,v in [(-11.417,-51.717),(-5.617,-51.713),(-1.413,-55.714),(5.611,-53.171),
            (13.713,-53.114),(13.717,-66.941),(15.743,-75.411),(18.714,-87.313),
            (24.417,-80.913),(29.714,-81.111),(31.713,-88.411),(28.771,-96.317),
            (37.414,-96.417),(22.711,-95.317),(40.117,-87.611),(44.117,-79.817),
            (48.611,-72.417),(46.417,-64.711),(50.117,-52.173)]:
    tree(*site(u,v,quay),garden.uniform(3.616,5.617),garden.uniform(.813,1.163))
leaves_flush()


group('21  •  Bulwary')
market=Random(29631)


def cafe_table(p,x,y,paint,detail):
    p.vertical(x,y,0,.317,.036,'Wrought iron',n=5)
    p.vertical(x,y,.299,.342,.251,'Linen',n=9)
    p.vertical(x,y,.327,.479,.043,'Smalt',.024,n=5)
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
    p.vertical(x,y,0,z,.031,'Oak',n=6)
    p.vertical(x,y,z+.018,z+.111,.039,'Leaf gold',.027,n=5)
    for j in range(12):
        a=j*pi/6
        b=(j+1)*pi/6
        u,v=r*cos(a),r*sin(a)
        U,V=r*cos(b),r*sin(b)
        p.add([(x,y,z+.084),(x+u,y+v,z-.211),(x+U,y+V,z-.211),
               (x+U,y+V,z-.297),(x+u,y+v,z-.297)],
              [(0,1,2),(1,4,3,2)],m if j%2 else 'Linen')



def tables(label,x,y,n,direction,cloth):
    p=city_parts()
    for j in range(n):
        u=(j+.5-.5*n)*2.088
        paint=market.choice(['Auburn','Sheet copper','Oak'])
        for t in (-1,1):
            cafe_table(p,u,t*.642,paint,True)
        umbrella(p,u,0,market.uniform(1.091,1.213),market.uniform(.911,1.03),
                 market.choice(cloth))
    p.draw(label,*site(x,y,quay+.036),axis+direction)


def bench(p,x,y,z,sign):
    for t in (-1,1):
        for u in (-1,1):
            p.vertical(x+t*.479,y+u*.11,z,z+(.471 if u==sign else .187),
                       .023,'Wrought iron',n=5)
    for j in (-1,0,1):
        p.block(x,y+j*.116,z+.198,1.271,.099,.048,'Teak')
    for j in (.314,.432):
        p.block(x,y+.114*sign,z+j,1.217,.051,.093,'Teak')



def cycle(p,x,y,z,m):
    # A commuter bicycle, seen in profile or propped against a neighbour.
    for s in (-1,1):
        u=x+s*.274
        for i in range(12):
            a=i*pi/6
            t=(i+1)*pi/6
            rail(p,u+.184*sin(a),y,z+.184+.184*cos(a),
                 u+.184*sin(t),y,z+.184+.184*cos(t),.021,'Wrought iron',4)
        rail(p,u,y,z+.186,x,y,z+.14,.022,m,4)
        rail(p,u,y,z+.183,x+s*.162,y,z+.361,.016,m,4)
        rail(p,x+s*.165,y,z+.366,x+s*.123,y,z+.537,.014,'Zinc',4)
    rail(p,x-.138,y,z+.361,x+.146,y,z+.374,.019,m,4)
    rail(p,x-.135,y,z+.372,x,y,z+.151,.024,m,4)
    rail(p,x-.121,y-.091,z+.547,x-.121,y+.086,z+.556,.023,'Teak',5)
    panel(p,x+.147,y,z+.515,.144,.084,.05,'Teak')


# Shaded outdoor tables, bicycles and lamps, with a break for the barge
# gangway. On the other bank the rail turns into the bridge balustrade.
for x,y,n,a,cloth in [(-13.881,1.931,3,0,['Linen','Madder']),
                      (11.991,-1.061,1,0,['Linen','Pine green']),
                      (23.917,-1.283,2,0,['Smalt','Linen']),
                      (33.717,-1.214,2,0,['Madder','Linen']),
                      (6.341,-31.114,3,0,['Madder','Linen']),
                      (23.841,-31.417,2,0,['Linen','Smalt']),
                      (-5.417,-31.641,3,0,['Linen','Pine green']),
                      (14.171,-50.611,2,pi/2,['Marigold','Linen']),
                      (22.371,-50.334,2,pi/2,['Smalt','Linen'])]:
    tables('Rybi Rynek • ogródki',x,y,n,a,cloth)
    X,Y=move(x,y,a,0,.481)
    flood('Bulwary • parasole',xyz(*site(X,Y,quay+.811)),3.447*n,.271*sqrt(n),'ffb677')

p=city_parts()
for x,y,s in [(-36.713,-2.343,1),(-29.117,-2.614,1),(-20.437,-1.841,1),
              (-13.713,-2.214,1),(-8.611,-1.961,1),(-2.614,-1.91,1),
              (2.171,-1.971,1),(7.871,-1.774,1),(27.641,-2.217,1),
              (34.741,-2.147,1),(-13.413,-30.167,-1),(-8.117,-30.361,-1),
              (2.473,-31.414,-1),(9.211,-31.713,-1),(25.747,-31.671,-1),
              (32.617,-31.441,-1),(38.331,-30.114,-1),(12.317,-45.411,1),
              (25.417,-44.377,1),(30.341,-44.714,1)]:
    bench(p,x,y,quay+.026,s)
for j,(x,y) in enumerate([(-16.171,-.647),(-15.17,-.547),(-8.11,-1.314),
                          (4.711,-1.113),(5.711,-1.213),(22.647,-2.374),
                          (10.117,-30.711),(11.641,-30.811),(9.317,-30.747),
                          (30.611,-31.741),(31.741,-31.741)]):
    cycle(p,x,y,quay+.031,canopies[j%5])
for x in (-34.714,-27.873,-21.314,-14.474,-8.091,-2.331,3.171,
          8.411,13.171,22.073,28.371,35.477):
    post(p,x,south+.611,quay+.019,1.484)
for x in (-21.311,-14.417,-7.117,-.413,5.734,11.714,22.711,28.171,35.641,42.741):
    post(p,x,north-.537,quay+.023,1.617)
for x in (bridge-2.341,bridge+2.341):
    for y in (-37.617,-44.311,-53.417,-65.713,-72.713,3.174,10.121):
        post(p,x,y,quay+.023,1.791,2)
for y,intervals in [(north-.131,[(-31.117,14.417),(21.113,51.471)]),
                    (south+.173,[(-45.117,-18.411),(-11.371,-10.917),
                                 (6.371,14.414),(21.117,43.713)])]:
    for a,b in intervals:
        n=max(1,round((b-a)/.713))
        for i in range(n+1):
            x=a+(b-a)*i/n
            p.vertical(x,y,quay,quay+.543,.024,'Railing',n=5)
            if i%3==0:
                p.vertical(x,y,quay+.523,quay+.601,.046,'Leaf gold',.023,n=5)
        for z in (.114,.364,.514):
            rail(p,a,y,quay+z,b,y,quay+z,.017,'Railing',5)
draw(p,'Brda • ławki i latarnie')

p=city_parts()
for j,(x,y) in enumerate([(-13.411,.347),(-11.171,.317),(-6.417,-1.116),
                           (6.617,-1.231),(20.917,-2.113),(30.114,-2.31),
                           (7.417,-29.631),(2.671,-29.841),(-4.117,-30.114),
                           (24.417,-29.841),(32.713,-30.391),(28.747,-33.511)]):
    panel(p,x,y,quay+.031,1.537,.556,.207,'Shutters')
    panel(p,x,y,quay+.213,1.553,.591,.054,'Railing')
    for i in (-1,0,1):
        flowerbed(*site(x+.441*i,y,quay+.166),.309,(j%3)*2,.394)
for i,(x,y) in enumerate([(-14.611,-33.171),(-4.711,-33.171),(5.171,-33.241),
                          (12.114,-36.317),(26.311,-33.371),(31.411,-35.714),
                          (29.117,-45.631),(8.417,-46.314),(24.413,-65.411)]):
    for k in range(9):
        flowerbed(*site(x+.487*k-2,y,quay+.061),.397,2*(i%3),.716)
draw(p,'Bulwary • kwietniki')
petals.flush('Linden canopy • róże')['breeze']=.171
blossoms.flush('Trailing flowers')

paths=[(*site(x,y,quay+.034),n) for x,y,n in [
       (-27.73,-1.471,2),(-21.716,-1.311,3),(-18.671,-1.614,1),(-15.71,-1.716,2),
       (-12.341,-1.417,2),(-10.713,-.117,1),(-7.316,-1.713,3),(-5.271,-2.137,1),
       (-4.467,-1.014,2),(-3.671,-2.471,2),(-1.077,-1.714,2),(.413,-1.17,1),
       (1.714,-2.611,2),(2.513,-1.117,1),(4.873,-2.417,3),(7.416,-1.171,2),
       (8.937,-1.911,2),(11.94,-2.473,2),(14.431,-1.741,1),(17.317,-1.377,2),
       (18.371,2.417,3),(16.714,6.341,1),(21.713,-1.417,2),(26.113,-2.341,2),
       (29.131,-1.117,3),(34.711,-1.714,2),(-8.431,-31.711,2),(-.413,-29.771,2),
       (2.717,-30.317,2),(6.117,-29.717,3),(11.413,-31.774,1),(14.173,-32.611,2),
       (16.616,-31.314,2),(17.174,-35.713,3),(20.174,-33.117,1),(26.613,-30.417,2),
       (31.171,-29.717,3),(35.117,-32.117,1),(14.773,-40.717,2),(21.714,-41.141,2),
       (20.417,-49.371,2),(16.317,-48.713,3),(18.317,-54.171,1),(19.713,-60.113,2)]]
strollers('Nad Brdą • spacer',12173,paths,visitors,scale=.517)


group('22  •  Tramwaj wodny')
# Solar water tram leaving Rybi Rynek. Individual cells follow the
# slight camber of the roof of the glass passenger saloon.
surface('Solar cell','344372',.344,.736,('152036',(3.741,2.714,1.771),.011))
surface('Sunflowers','ffd257',.371,.231,('db8917',(1.173,3.471,.841),.017))
surface('Fenders','195391',.617,texture=('143674',(1.371,1.417,.931),.014))
saloon=surface('Saloon','6193ac',.327,.573,('163145',(.717,1.417,.371),.011))
window_light=saloon.node_tree.nodes['Principled BSDF']
window_light.inputs['Emission Color'].default_value=color('ffc66d')
for frame,phase in moments:
    key(window_light.inputs['Emission Strength'],'default_value',
        lighting[phase][-1]*dict(day=.0,evening=.36,night=1.42,dusk=1.19,dawn=.63)[phase],frame)
surface('Port lamp','ff5137',.273,glow=3.2)
surface('Starboard lamp','23d783',.273,glow=3.2)
tram_at=(3.121,-13.306,-.262)
p=city_parts()
for z,Z,l,L,w,W,m in [(-.214,.083,2.331,2.581,.634,.743,'Pitch'),
                      (.077,.337,2.581,2.741,.741,.771,'Boat white'),
                      (.331,.391,2.741,2.767,.773,.778,'Fenders'),
                      (.387,.441,2.767,2.791,.778,.781,'Boat white')]:
    rings(p,[hull(z,l,.571,w,.043),hull(Z,L,.577,W,.041)],m)
panel(p,0,0,.441,4.567,1.417,.083,'Aegean')
panel(p,0,0,.507,4.416,1.389,.461,'Saloon')
for s in (-1,1):
    p.add([(s*x,y,z) for x,y,z in [(2.467,-.691,.517),(2.467,.691,.517),
           (2.187,.691,.969),(2.187,-.691,.969)]],[(0,1,2,3) if s>0 else (3,2,1,0)],'Glazing')
    for t in (-1,0,1):
        rail(p,s*2.481,t*.699,.491,s*2.176,t*.699,.986,.031,'Boat white',4)
    for i in range(-4,5):
        x=i*.547
        panel(p,x,s*.691,.496,.049,.066,.524,'Boat white')
        if i%2==0:
            p.tube((x,s*.742,.509),(x,s*.829,.347),.021,'Rigging',n=4)
            p.tube((x,s*.829,.371),(x+.031,s*.862,.124),.089,'Fenders',.094,n=7)
            oval(p,x,s*.836,.37,.083,.081,.086,'Fenders',7)
            oval(p,x+.031,s*.862,.139,.086,.079,.083,'Fenders',7)
        if i<4 and i%3:
            shade=visitors[(i+4+3*s)%len(visitors)]
            oval(p,x+.262,s*.698,.547,.138,.037,.109,shade,7)
            oval(p,x+.276,s*.714,.706,.067,.043,.084,'cc8c65',7)
            oval(p,x+.265,s*.714,.758,.074,.047,.056,'Walnut' if i%2 else 'Pitch',7)
    panel(p,0,s*.714,.911,4.341,.083,.059,'Sunflowers')
    rail(p,-2.516,s*.714,.537,2.516,s*.714,.537,.027,'Boat white')
    buoy(p,s*1.393,-.767,.507,.133)
    panel(p,0,s*.746,.838,4.341,.026,.029,'Bridge strip')
    panel(p,.0,s*.769,.228,4.716,.031,.085,'Sunflowers')
    panel(p,1.977,s*.801,.989,.19,.091,.079,'Port lamp' if s>0 else 'Starboard lamp')
    rail(p,2.511,.611*s,.431,2.511,.611*s,.599,.023,'Railing')
    oval(p,2.511,.611*s,.618,.064,.064,.056,'Wall lamp',7)
panel(p,0,0,.954,4.943,1.577,.063,'Boat white')
for j in range(4):
    y=(j-1.5)*.373
    for i in range(10):
        x=(i-4.5)*.477
        z=1.037+.037*(1-abs(y))
        panel(p,x,y,1.017,.457,.354,z-1.017,'Solar cell')
        panel(p,x,y,z,.011,.357,.004,'Seams')
p.vertical(2.647,0,.384,.927,.017,'Wrought iron',n=6)
panel(p,-1.926,0,1.131,.286,.236,.074,'Boat white')
p.vertical(-1.926,0,1.083,1.513,.019,'Railing',n=5)
panel(p,-1.926,0,1.452,.056,.476,.047,'Boat white')
oval(p,-1.926,0,1.546,.043,.041,.051,'Wall lamp',6)
# Broken wakes, narrow and brightest where they peel off the bow. The
# outer ripples keep clear of the pair of mallards along the quay.
froth=Random(72)
for s in (-1,1):
    for i in range(107):
        t=froth.random()
        u=2.511-7.738*t
        v=s*(.777+t*.83+froth.uniform(-.12,.22)*(.31+1.43*t))
        a,b=froth.uniform(.087,.383),froth.uniform(.011,.065)
        p.face([(u-a,v+.109*a*s,.031),(u-.31*a,v-b,.038),(u+a,v-.11*a*s,.029),(u,v+b,.041)],
               froth.choice(('95c6c1','a3d6d4','6ba4a7','e3efdc') if t<.37 else ('7da9a7','589699','a4c7c6')))
        if i<32:
            x=froth.uniform(-5.117,-2.663)
            y=s*froth.uniform(.077,.66)
            p.face([(x-.253,y,.036),(x,y-.037,.027),(x+.187,y,.03),(x,y+.061,.04)],'7faeaa')
draw(p,'Brda • Słonecznik',*tram_at[:2],0,tram_at[2])
tricolour('Słonecznik • bandera',*site(*move(*tram_at,2.647,0),.919),
          .316,['Boat white','Madder'],axis+tram_at[2])
for u in (-1.816,1.921):
    flood('Słonecznik • pokład',xyz(*site(*move(*tram_at,u,-1.199),.73)),1.517,.223,'ffcd8c',
          xyz(*site(*move(*tram_at,u,-.647),.254)))


group('23  •  Kaczki')
for u,v,a,drake in [(26.311,-15.488,.641,True),(25.633,-15.843,.476,False),
                    (24.941,-15.587,.479,False),(-1.413,-15.843,-.741,True),
                    (-.911,-16.301,-.417,False)]:
    p=city_parts()
    body='f6eee1' if drake else 'c18a56'
    head='20523d' if drake else '614533'
    oval(p,0,0,.073,.219,.091,.106,body,9)
    for s in (-1,1):
        oval(p,-.047,s*.061,.087,.141,.037,.081,'7e6a60',7)
        oval(p,-.083,s*.091,.114,.054,.011,.026,'345676',6)
    p.tube((-.144,0,.093),(-.269,0,.179),.069,'392e27',.017,n=6)
    p.vertical(.129,0,.113,.204,.067,'eeeee1' if drake else body,n=8)
    oval(p,.139,0,.207,.076,.059,.073,head,8)
    oval(p,.226,0,.187,.061,.032,.022,'e79c24',7)
    draw(p,'Brda • krzyżówka',u,v,0,a).scale=(1.06,)*3

"""Frankfurt am Main • looking across the Eiserner Steg from Sachsenhausen.

The riverside follows the bend of the Main. Distances along the bridge
are measured from the northern landing, following the axis of the deck.
The cathedral uses its own west–east axis in full-size metres.
"""
from math import atan2, hypot, radians
from mathutils.noise import noise
from random import Random
from city_districts import District
from city_plots import Plots, fit_plot
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, aim_camera, color, foliage, key, moments

incline=9.65
distance=234
eye=xyz(0,-distance*cos(radians(incline)),4.768+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=308)
grade=.764
south=.832
minster=(5.729,11.433)
axis=radians(21.6)
scale=.111
landing=(1.623,1.741)
end=(30.296,-30.586)
span=hypot(end[0]-landing[0],end[1]-landing[1])
bearing=atan2(end[1]-landing[1],end[0]-landing[0])
ferry=(-5.231,-7.828)
course=radians(-11.4)
plots=Plots()


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def crossing(u,v,z):
    return *move(*landing,bearing,u,v),z


def site(u,v,h):
    return *move(*minster,axis,u*scale,v*scale),grade+h*scale


def church(p,label,u=0,v=0,z=0,a=0):
    ob=p.draw(label,*site(u,v,z),axis+a)
    ob.scale=(scale,)*3
    return ob


def pane(p,x,y,z,w,h,m):
    p.add([(x+u,y,z+v) for u,v in [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]],[(0,1,2,3)],m)


def rail(p,x,y,z,X,Y,Z,r,m,n=5):
    p.tube((x,y,z),(X,Y,Z),r,m,n=n)


def bond(name,light,dark,stone=False):
    return city_bond(surface(name,light,.694,texture=(dark,(2.2,1.61,1.31),.021)),stone)


group('09  •  Mainkai')
city_paving(surface('Pale setts','c5b397',.681,texture=('918475',(4,5,6),.022)),.326,.187)
surface('Kerb','d9c3a3',.719,texture=('a98563',(4,3,6),.018))
surface('Quay cap','d0bba2',.742,texture=('957961',(4,3,6),.013))
surface('Roadway','756a63',.739,texture=('414047',(3,2,1),.022))
surface('Walk','d5bea2',.769,texture=('aa927a',(2,4,2),.017))
surface('Verge','72994a',.92,texture=('354f22',(.582,.821,1.751),.046))
surface('Grass terrace','91a44c',.925,texture=('537033',(.473,.419,.672),.041))
surface('Water stain','5f6046',.622,texture=('383428',(6,4,.57),.026))
surface('Dry gravel','a38a72',.761,texture=('705b4b',(3,2,2),.025))
surface('Iron','333738',.447,.618,('161e29',(7,7,6),.012))
surface('Iron gold','f8ba53',.37,.635,('c8832d',(2,1,3),.013))
surface('Brass','cb9359',.394,.637,('734424',(3,3,4),.013))
surface('Pale oak','c88c52',.678,texture=('8b562c',(2,8,.36),.021))
surface('Walnut','7f4733',.637,texture=('4b261c',(6,8,.71),.019))
surface('Old glass','363a47',.269,.281,('1d202a',(1.76,1.74,.361),.004))
surface('Parchment','f7d7a9',.681,texture=('d7ad77',(1.19,.66,1.41),.015))
surface('Lantern glass','ffedb3',.247,.124,glow=4.483)
bond('Bund','906952','614739',True)
bond('Sandstone wall','ba8568','8d5743',True)
bond('Quarry stone','a89784','6c5e52',True)
near_side=[(-56,-26.666),(-36,-28.109),(-25,-31.067),(-5,-34.195),
           (7.424,-34.627),(19,-33.117),(28.714,-30.695),(39,-27.582),(56,-23.449)]
far_side=[(-56,15.107),(-41,9.684),(-28,5.863),(-17,3.989),(-9,2.587),
          (-2,2.207),(6,2.452),(12,2.931),(25,5.516),(41,9.674),(56,14.967)]


def bank(xs,x):
    for (u,h),(v,k) in zip(xs,xs[1:]):
        if x<=v:
            return h+(k-h)*(x-u)/(v-u)
    return xs[-1][1]


# The ripples are shorter under the embankments. Very low transverse
# waves on the centre line carry the reflection from the steel trusses.
river=material('Fjord').node_tree
shader=river.nodes['Principled BSDF']
tones=shader.inputs['Base Color'].links[0].from_node.color_ramp
tones.elements[0].color=color('1a3d4e')
tones.elements[1].color=color('478597')
river.nodes['Bump'].inputs['Distance'].default_value=.024
shader.inputs['Roughness'].default_value=.084
shader.inputs['Metallic'].default_value=.541


def wave(i,j):
    x=(i-235)*.218
    d=-37.71+j*.138
    deep=min(1,max(.214,(d-bank(near_side,x))*.251),max(.214,(bank(far_side,x)-d)*.259))
    u=x+.329*sin(.733*x-.477*d)+.496*cos(.682*d+.757*x)
    z=.017*cos(.37*u+1.739*d)+.009*sin(1.194*u-2.314*d)
    z+=.007*cos(.742*u+6.87*d)+.003*sin(2.116*u-11.591*d)
    return xyz(x,d,z*deep)


grid_mesh('Inlet',470,396,wave,'Fjord')


def square_ground(i,j):
    x=i*.5-56
    d=bank(far_side,x)
    return xyz(x,d+(37.211-d)*j/86,grade)


grid_mesh('Road bed',224,86,square_ground,'Pale setts')


def buttress(x,d,X,D,bays,high,front):
    # Build the retaining wall and coping courses on the actual bend.
    L=hypot(X-x,D-d)
    p=city_parts()
    p.block(0,front*.112,.414*high,L+.062,.229,1.171*high,'Bund')
    p.block(0,front*.051,.028,L+.084,.139,.244,'Water stain')
    p.block(0,0,high-.041,L+.119,.283,.128,'Quay cap')
    for i in range(bays):
        u=L*((i+.5)/bays-.5)
        p.block(u,0,.461*high,.251,.316,.844*high,'Sandstone wall')
        p.block(u,0,high-.172,.296,.353,.102,'Quay cap')
        if i%3!=1:
            lathe(p,u,front*.116,[(high,.087),(high+.037,.081),
                                   (high+.113,.059),(high+.152,.107)],'Iron',7)
        if i%3==1:
            for s in (-1,1):
                p.vertical(u+s*.162,-front*.17,.033,high+.086,.019,'Iron',n=6)
            for z in (.126,.273,.437,.593,.747):
                p.block(u,-front*.17,z,.347,.035,.038,'Iron')
    p.draw('Main • embankment',(x+X)/2,(d+D)/2,0,atan2(D-d,X-x))


for xs,h,sign in [(far_side,grade,1),(near_side,south,-1)]:
    for (x,d),(X,D) in zip(xs,xs[1:]):
        buttress(x,d,X,D,max(2,round(hypot(X-x,D-d)/2.422)),h,sign)

group('10  •  Kaiserdom St. Bartholomäus')
surface('Red sandstone','bd6746',.682,texture=('92412e',(.663,.451,1.042),.021))
surface('Upper sandstone','e28c5b',.702,texture=('b65436',(.714,.577,1.063),.019))
surface('Stone lace','e8ab78',.676,texture=('b45e45',(.789,.723,1.112),.012))
surface('Dark sandstone','854638',.754,texture=('5f2c2b',(.872,.916,.751),.027))
surface('Red granite','b27461',.739,texture=('814534',(.563,.812,.577),.021))
surface('Clock rim','ceb47a',.452,.523,('9f6435',(.771,.531,.844),.014))
surface('Clock face','3e463d',.44,.511,('122630',(3,1,2),.006))
surface('Clock hand','ffdd79',.294,.657,glow=.954)
city_bond(surface('Blue slate','495268',.581,.184,('202738',(.581,.716,1.17),.019)),course=.104)
surface('Lead','716773',.437,.667,('3f424d',(.818,.533,.178),.009))
surface('Arch shadow','3d2625',.816,texture=('251b21',(.581,.861,1.031),.012))
surface('Deep glass','333148',.283,.282,('161427',(.144,.312,.641),.007),.111)
surface('Amber glass','efb35c',.246,.239,('6d3526',(.438,.739,.821),.006),1.688)
surface('Rose window','b75d33',.258,.224,('5b293a',(.541,.723,.781),.006),1.113)
for name in ('Amber glass','Rose window'):
    tree=material(name).node_tree
    bs=tree.nodes['Principled BSDF']
    tree.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])


def archline(x,y,z,r,h,n):
    out=[]
    for i in range(n+1):
        u=1-i*2/n
        out.append((x+u*r,y,z+h*sqrt(max(0,4-(1+abs(u))**2)/3)))
    return out


def lancet(p,x,y,z,w,h,finish='Deep glass',tracery=True):
    # Two circular arcs meet at the point. Recess the light behind
    # stone mouldings, then set the tracery over the coloured glass.
    r=w*.5
    rise=r*1.62
    spring=z+h-rise
    for d,inset,stone in [(.046,0,'Arch shadow'),(.119,r*.183,finish)]:
        vs=[(x-r+inset,y-d,z+inset),(x+r-inset,y-d,z+inset)]
        vs+=archline(x,y-d,spring,r-inset,rise-inset,10)
        p.add(vs,[tuple(range(len(vs)))],stone)
    p.block(x,y-.268,z-r*.054,2.346*r,.666,.172*r,'Red granite')
    for s in (-1,1):
        p.block(x+s*r,y-.148,(z+spring)/2,.183*r,.417,spring-z,'Upper sandstone')
    outline=archline(x,y-.196,spring,r,rise,8)
    for a,b in zip(outline,outline[1:]):
        p.tube(a,b,.128*r,'Upper sandstone',n=5)
    if tracery:
        p.block(x,y-.201,(spring+z)/2,.094*r,.176,spring-z,'Stone lace')
        for j in range(1,5):
            p.block(x,y-.208,z+j*(spring-z)/5,1.644*r,.113,.047*r,'Lead')
        for s in (-1,1):
            archivolt(p,x+s*.389*r,y-.279,spring,.339*r,.568*r,.077*r,
                      .163,'Stone lace',6)
        p.tube((x,y-.132,spring+.729*r),(x,y-.317,spring+.729*r),
               r*.263,'Stone lace',n=10)
        p.tube((x,y-.299,spring+.729*r),(x,y-.332,spring+.729*r),
               r*.151,'Amber glass',n=9)


def fleuron(p,x,y,z,h):
    p.vertical(x,y,z,z+h*.27,h*.057,'Red sandstone',h*.139,n=7)
    p.vertical(x,y,z+h*.266,z+h*.484,h*.139,'Upper sandstone',h*.084,n=7)
    p.vertical(x,y,z+h*.412,z+h,h*.096,'Stone lace',h*.017,n=7)
    p.block(x,y,z+h*.602,.448*h,.119*h,.114*h,'Stone lace')
    p.block(x,y,z+h*.607,.119*h,.419*h,.104*h,'Upper sandstone')


def pinnacle(p,x,y,z,r,h):
    p.block(x,y,z+.177*h,1.731*r,1.731*r,h*.371,'Red sandstone')
    p.block(x,y,z+.366*h,2.123*r,2.123*r,.082*h,'Upper sandstone')
    frieze(p,x,y,[(z+.378*h,r*1.816,r*1.816),(z+.939*h,r*.173,r*.173)],'Red granite')
    for j in range(3):
        q=.447+.143*j
        p.block(x,y,z+h*q,r*(1.906-j*.439),r*(1.906-j*.439),h*.039,'Upper sandstone')
    fleuron(p,x,y,z+h*.861,h*.201)


def square(p,z,w,h,m):
    p.block(0,0,z+h/2,w,w,h,m)


def octagon(p,z,r,h,m,top=None):
    lathe(p,0,0,[(z,r),(z+h,top if top else r)],m,8,pi/8)


def dial(p,y,z,r):
    p.tube((0,y,z),(0,y-.261,z),r*1.143,'Red granite',n=24)
    p.tube((0,y-.253,z),(0,y-.472,z),r*1.077,'Clock rim',n=24)
    p.tube((0,y-.462,z),(0,y-.523,z),r,'Clock face',n=24)
    for i in range(12):
        a=i*pi/6
        rail(p,.737*r*cos(a),y-.548,z+.737*r*sin(a),
             .899*r*cos(a),y-.548,z+.899*r*sin(a),.059*r,'Clock hand',4)
    for a,t in [(2.521,.554),(.569,.83)]:
        rail(p,0,y-.594,z,t*r*cos(a),y-.597,z+t*r*sin(a),.073*r,'Clock hand')
    p.tube((0,y-.537,z),(0,y-.694,z),r*.116,'Clock hand',n=7)


# A square west tower and four corner stairs below the octagon.
p=city_parts()
square(p,0,15.411,2.171,'Dark sandstone')
square(p,2.051,14.213,38.113,'Red sandstone')
for z,w,h,m in [(1.728,15.729,.799,'Red granite'),(13.378,15.126,.491,'Upper sandstone'),
                (16.943,15.197,.641,'Upper sandstone'),(35.581,14.917,.463,'Stone lace'),
                (39.991,15.391,.698,'Red granite'),(40.631,15.624,.503,'Upper sandstone')]:
    square(p,z,w,h,m)
for i in (-1,1):
    for j in (-1,1):
        x,y=i*6.842,j*6.842
        p.block(x,y,19.882,3.032,3.159,39.914,'Red granite')
        for s in (-1,1):
            w,L=(3.462,1.832) if s==1 else (1.832,3.462)
            p.block(x+i*(.431 if s==1 else 0),y+j*(0 if s==1 else .431),
                    18.443,w,L,37.231,'Upper sandstone')
        for z in (2.089,13.348,17.117,26.267,35.366,39.112):
            p.block(x,y,z,3.994,3.991,.551,'Red granite')
        lathe(p,x,y,[(39.235,1.921),(41.542,1.437),(55.343,1.191)],
              'Red sandstone',8,pi/8)
        for h in (43.137,49.913,54.918):
            lathe(p,x,y,[(h,1.491),(h+.591,1.536)],'Upper sandstone',8,pi/8)
        rail(p,x,y,54.113,1.123*x,1.123*y,61.779,1.181,'Red granite',8)
        pinnacle(p,1.123*x,1.123*y,61.427,1.228,13.231)
        for z in (60.017,64.716):
            rail(p,x*1.123,y*1.123,z,x*.708,y*.708,z+7.71,.397,'Stone lace')
        pinnacle(p,x*.864,y*.864,64.016,.819,11.776)
        for t in (-1,1):
            pinnacle(p,x+t*.946,y+j*.911,41.361,.471,6.092)
church(p,'Kaiserdom • square base')
for i in range(4):
    p=city_parts()
    lancet(p,0,-7.116,2.364,6.284,10.326,'Walnut' if i==3 else 'Amber glass')
    lancet(p,0,-7.121,19.308,6.035,15.206,'Amber glass' if i%2==0 else 'Deep glass')
    for s in (-1,1):
        x=4.411*s
        p.block(x,-7.148,26.314,.787,1.04,16.631,'Red granite')
        pinnacle(p,x,-7.612,33.173,.557,6.882)
        rail(p,3.379*s,-7.548,31.521,0,-7.548,37.774,.293,'Stone lace')
        rail(p,4.685*s,-7.61,40.789,0,-7.611,47.831,.281,'Red sandstone')
    church(p,'Kaiserdom • tracery',a=i*pi/2)
p=city_parts()
octagon(p,40.992,7.238,24.939,'Red sandstone')
for z,r,h,k in [(41.243,7.412,.564,7.657),(45.991,7.518,.474,7.511),
                (55.962,7.414,.418,7.663),(64.083,7.633,.811,8.081),
                (64.842,8.143,.76,8.232),(65.491,8.479,.514,8.453)]:
    octagon(p,z,r,h,'Upper sandstone',k)
church(p,'Kaiserdom • eight-sided lantern')
for i in range(8):
    p=city_parts()
    for j in (-1,1):
        x=1.106*j
        lancet(p,x,-6.707,46.747,1.661,8.804,'Arch shadow',False)
        if i%2:
            lancet(p,x,-6.713,56.858,1.343,5.954,'Amber glass',False)
        for k in range(7):
            p.block(x,-6.877,47.478+.876*k,1.312,.277,.241,'Dark sandstone')
        p.block(j*2.348,-6.788,53.171,.432,.827,21.781,'Upper sandstone')
        pinnacle(p,j*2.421,-7.171,59.636,.446,5.136)
    if not i%2:
        dial(p,-6.721,59.383,2.481)
    for j in range(8):
        p.block((j-3.5)*.731,-7.542,66.493,.289,.461,1.372,'Upper sandstone')
    p.block(0,-7.542,67.144,6.651,.661,.328,'Stone lace')
    church(p,'Kaiserdom • clock and gallery',a=i*pi/4)

# The crown is a rib vault. Eight curved sandstone ribs, with smaller
# open flying ribs above the outer pinnacles, gather under the lantern.
p=city_parts()
profile=[(65.847,7.461),(67.391,7.372),(69.881,6.967),(72.347,6.371),
         (74.607,5.419),(76.324,4.528),(77.911,3.279),(78.453,2.811)]
lathe(p,0,0,profile,'Dark sandstone',8,pi/8)
for i in range(8):
    a=(i+.5)*pi/4
    X,Y=cos(a),sin(a)
    for j,((z,r),(t,s)) in enumerate(zip(profile,profile[1:])):
        R,S=r+.178,s+.178
        rail(p,X*R,Y*R,z,X*S,Y*S,t,.311,'Upper sandstone',6)
        if j%2:
            p.vertical(X*R,Y*R,z-.211,z+.919,.311,'Stone lace',.081,n=6)
    foot=7.602
    pinnacle(p,X*foot,Y*foot,62.378,.797,10.578)
    for z,k,t,r in [(66.78,7.838,73.291,7.01),(73.221,7.01,76.248,5.389),
                    (76.211,5.389,78.941,2.64)]:
        rail(p,k*X,k*Y,z,r*X,r*Y,t,.241,'Stone lace')
    # Heavy flying buttresses clear the windows of the octagon.
    if i%2==0:
        c,s=cos(a+pi/8),sin(a+pi/8)
        rail(p,9.691*c,9.691*s,47.471,6.684*c,6.684*s,53.801,.51,'Red granite',7)
        rail(p,9.621*c,9.621*s,54.981,6.684*c,6.684*s,61.312,.481,'Upper sandstone',7)
octagon(p,78.112,2.762,1.216,'Upper sandstone',3.067)
octagon(p,79.298,2.479,6.434,'Arch shadow',2.134)
octagon(p,85.61,2.717,.741,'Stone lace',2.532)
octagon(p,86.32,2.471,5.464,'Red granite',.491)
for i in range(8):
    a=(i+.5)*pi/4
    X,Y=cos(a),sin(a)
    rail(p,2.521*X,2.521*Y,79.277,2.386*X,2.386*Y,85.921,.281,'Upper sandstone')
    rail(p,2.411*X,2.411*Y,86.251,.511*X,.511*Y,91.877,.169,'Stone lace')
    pinnacle(p,2.327*X,2.327*Y,85.693,.283,2.863)
p.vertical(0,0,91.67,92.347,.567,'Upper sandstone',.391,n=8)
fleuron(p,0,0,92.228,2.572)
church(p,'Kaiserdom • imperial crown')


def nave_roof(p,x,y,z,w,L,rise,metal):
    # Long roof with a ridge along x and a closed gable at both ends.
    a,b=w/2+.364,L/2+.427
    roof=[(x+u,y+v,h) for u in (-a,a) for v,h in [(-b,z),(0,z+rise),(b,z)]]
    p.add(roof,[(0,3,4,1),(1,4,5,2)],metal)
    p.add(roof,[(0,1,2),(3,5,4)],'Red sandstone')
    p.tube(roof[1],roof[4],.241,'Lead',n=6)
    for k in (0,2):
        p.tube(roof[k],roof[k+3],.193,'Lead',n=6)
    for j in range(1,6):
        t=j/6
        p.block(x,y-b*(1-t),z+t*rise,w+.621,.136,.173,'Lead')


p=city_parts()
p.block(23.115,0,11.643,33.043,24.654,23.432,'Red sandstone')
p.block(23.115,0,22.641,34.013,25.316,.911,'Upper sandstone')
p.block(53.786,0,11.714,27.659,17.446,23.572,'Red sandstone')
p.block(53.786,0,22.891,28.172,18.148,.925,'Upper sandstone')
nave_roof(p,23.146,0,23.191,33.711,24.911,14.116,'Blue slate')
nave_roof(p,53.716,0,23.333,28.412,17.671,12.967,'Blue slate')
lathe(p,67.511,0,[(0,9.234),(23.611,9.234)],'Red sandstone',8,pi/8)
lathe(p,67.511,0,[(23.192,9.849),(36.238,1.116)],'Blue slate',8,pi/8)
p.block(40.149,0,11.868,18.927,52.615,23.936,'Red granite')
p.block(40.149,0,23.482,19.937,53.111,.902,'Upper sandstone')
church(p,'Kaiserdom • nave and choir')
p=city_parts()
nave_roof(p,0,0,23.863,52.859,19.292,13.558,'Blue slate')
church(p,'Kaiserdom • transept roof',40.149,a=pi/2)
for s in (1,-1):
    for k,(x,w,n,d) in enumerate([(19.226,22.453,4,12.334),(58.11,17.938,3,8.742)]):
        p=city_parts()
        bay=w/n
        for j in range(n+1):
            u=(j-n/2)*bay
            if j:
                lancet(p,u-bay/2,-d,6.367,3.212,14.449,'Amber glass' if (j+k)%3 else 'Rose window')
            p.block(u,-d-.497,8.616,.973,1.511,17.367,'Red sandstone')
            p.block(u,-d-.793,4.53,1.428,2.031,9.132,'Red granite')
            for z in (3.114,8.82,12.637,17.271):
                p.block(u,-d-.657,z,1.462,2.141,.42,'Upper sandstone')
            pinnacle(p,u,-d-.714,17.321,.628,5.659)
        church(p,'Kaiserdom • aisle',x,a=0 if s==1 else pi)
    p=city_parts()
    for j in (-1,1):
        lancet(p,j*2.796,-26.317,7.181,4.316,15.542,'Amber glass')
        p.block(8.378*j,-26.721,12.219,1.736,2.832,24.547,'Upper sandstone')
        pinnacle(p,8.378*j,-26.781,24.228,1.081,7.614)
        rail(p,9.771*j,-26.996,23.941,0,-26.996,37.516,.348,'Stone lace')
    for j in (-1,0,1):
        lancet(p,j*2.441,-26.826,25.621,1.651,5.177 if j else 8.121,'Arch shadow',False)
    fleuron(p,0,-26.946,37.322,2.167)
    church(p,'Kaiserdom • transept',40.149,a=0 if s==1 else pi)
    for v in (-18.739,18.739):
        p=city_parts()
        for j in (-1,1):
            lancet(p,j*2.794,-9.481,6.361,3.613,15.789,'Amber glass')
            p.block(j*5.533,-9.821,10.673,1.114,1.604,21.432,'Upper sandstone')
            pinnacle(p,j*5.533,-9.827,21.418,.583,5.732)
        church(p,'Kaiserdom • side chapel',40.149,v,a=-s*pi/2)
for i in (-1,0,1):
    p=city_parts()
    lancet(p,0,-8.549,5.819,4.187,15.566,'Amber glass')
    church(p,'Kaiserdom • apse',67.511,a=(i+2)*pi/4)
p=city_parts()
octagon(p,36.865,1.389,4.974,'Red granite')
octagon(p,41.748,1.939,.583,'Upper sandstone')
octagon(p,42.224,1.686,6.711,'Blue slate',.137)
fleuron(p,0,0,48.892,1.451)
church(p,'Kaiserdom • roof turret',40.149)

group('11  •  Bankenviertel')
# Slender mullions carry successive storeys of glass. Use a different
# reflected street on each facade. Facing panes near the top catch
# gold and pale sky, while low ones break into darker neighbouring roofs.
surface('Anodised','d6d9d8',.384,.618,('8d979f',(1.53,1.46,1.061),.013))
surface('Pale alloy','f0e8db',.382,.518,('b0b2bc',(.914,1.17,.814),.008))
surface('Blue alloy','62768a',.432,.544,('343f58',(.851,.771,.916),.011))
surface('Flashed gold','deac64',.377,.518,('b9722d',(.946,.661,.725),.009))
surface('Silver band','e4ddd6',.428,.511,('a39b83',(.713,.434,.913),.007))
surface('Spandrel','374452',.337,.553,('1c2639',(.617,.891,1.517),.011))
surface('Rose granite','c07b60',.642,texture=('864933',(3.344,1.827,2.63),.011))
surface('Copper granite','99533c',.639,texture=('6b3424',(2.417,1.466,1.342),.011))
surface('Signal red','ff4d23',.347,.186,glow=5.277)
surface('Mast red','b83c22',.575,.234)
surface('Amber bands','fcc34e',.291,.318,glow=1.856)
surface('Garden canopy','547438',.811,texture=('2f5235',(3,3,1),.014))
surface('Sky lobby','f3c279',.249,.311,('976443',(1.4,1.23,1.31),.006),1.131)
surface('Indigo lobby','9ab1d6',.263,.316,('5d6687',(1.63,1.32,1.851),.006),.616)
for j,(bright,dark) in enumerate([('40506b','324463'),('506682','314a64'),('657d9a','395773'),
                                  ('8099b5','537494'),('a1b8ce','798ba9'),('accada','7a9eb1'),
                                  ('b9cede','93adbe'),('e2c696','b7a48c')]):
    surface('Skyline '+str(j),bright,.278,.327,(dark,(2.1,1.464,.863),.007))
skyline=Random(2742)
glass=District('Frankfurt • Mainhattan',42,.104)
distance_blocks=District('Frankfurt • Westend',432,.237)


def facade(p,a,b,z,h,n,bays,turn,base=2,gardens=(),mode='flat'):
    # Walk the exterior anticlockwise. Omit individual panes on the
    # hidden faces, retaining the darker curtain wall underneath.
    x,y=a
    X,Y=b
    L=hypot(X-x,Y-y)
    u,v=(X-x)/L,(Y-y)/L
    nx,ny=v*cos(turn)+u*sin(turn),v*sin(turn)-u*cos(turn)
    if ny>.279:
        return
    s=h/n
    pitch=L/bays
    f=skyline.uniform(.021,7)
    exposure=1 if nx<-.29 else 0
    evening=-nx-.41*ny
    band=[skyline.choice([-1,0,0,0,1]) for _ in range(bays)]

    def dot(U,Z,out=.009):
        return x+u*U+v*out,y+v*U-u*out,z+Z

    for j in range(n):
        sky=j/n
        level=base+round(sky*2.121+exposure-.871)
        lobby=any(lo<=j<hi for lo,hi in gardens)
        if j%4==2 and mode!='brick':
            rail(p,*dot(0,s*(j+.988),.014),*dot(L,s*(j+.988),.014),
                 min(.014,s*.093),'Anodised' if base>1 else 'Blue alloy',4)
        for i in range(bays):
            # Dark, reflected profiles are wider and less regular than
            # the constant rhythm of the mullions and the office lights.
            shadow=.42+.169*cos(i*1.16+f)+.181*sin(i*.673+f*.66)
            tint=level+band[i]-(2 if shadow>sky else 0)
            if mode=='curve':
                tint+=round(1.34*sin(nx*6.671+f*.163))
            copper=evening>.891 and sky>.658 and skyline.random()<.314
            m='Skyline '+str(7 if copper else min(6,max(0,tint)))
            if lobby:
                m='Amber bands' if i in (0,bays-1) or j%3==1 else 'Sky lobby'
            elif skyline.random()<(.054 if j%8 else .143):
                m=skyline.choice(['Sky lobby','Indigo lobby','Sky lobby','Gallery light'])
            dx=.149 if mode=='brick' else .073
            sill=.177 if mode=='brick' else .112
            vs=[dot(pitch*(i+t),s*(j+k)) for t,k in
                [(dx,sill),(1-dx,sill),(1-dx,1-sill),(dx,1-sill)]]
            p.add(vs,[(0,1,2,3)],m)
    if mode!='curve':
        for j in range(0,bays+1,3):
            a,b=dot(pitch*j,0,.015),dot(pitch*j,h,.015)
            p.tube(a,b,.019 if mode=='brick' else .011,
                   'Copper granite' if mode=='brick' else 'Blue alloy' if base<2 else 'Anodised',n=4)


def rectangle(p,x,y,z,w,L,h,n,bays,a,base=2,m='Spandrel',mode='flat'):
    p.block(x,y,z+.5*h,w,L,h,m)
    corners=[(x+u*w*.5,y+v*L*.5) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for i,f in enumerate(corners):
        count=bays if not i%2 else max(3,round(bays*L/w))
        facade(p,f,corners[(i+1)%4],z,h,n,count,a,base,mode=mode)


def beacon(p,x,y,z,h,s=1.,striped=False):
    n=9 if striped else 1
    for j in range(n):
        p.vertical(x,y,z+h*j/n,z+h*(j+1)/n,s*(.035-.016*j/n),
                   'Mast red' if striped and not j%2 else 'Pale alloy',s*(.035-.016*(j+1)/n),n=7)
    p.vertical(x,y,z+h-.051*s,z+h,.042*s,'Signal red',n=7)


# The staggered corner cores and the nine winter gardens give the
# triangular Commerzbank tower its asymmetric silhouette.
surface('Gallery light','ffdc8a',.282,.371,glow=1.722)
p=city_parts()
rot=.237
triangle=[(-1.389,-.797),(1.389,-.797),(0,1.609)]
core_h=6.029
rings(p,[[(x,y,z) for x,y in triangle] for z in [0,core_h]],'Blue alloy')
for i,(x,y) in enumerate(triangle):
    X,Y=triangle[(i+1)%3]
    tier=[(6+4*i+13*j,10+4*i+13*j) for j in range(3)]
    facade(p,(x,y),(X,Y),0,core_h,48,15,rot,3,tier)
    h=(7.624,6.978,6.357)[i]
    p.block(x*.918,y*.918,h*.5,.377,.382,h,'Pale alloy')
    p.block(x*.963,y*.959,h*.5,.132,.415,h+.027,'Anodised')
    p.block(x*.911,y*.911,h+.034,.369,.406,.113,'Silver band')
    for j in range(0,3):
        z=core_h*tier[j][0]/48
        rail(p,x,y,z,X,Y,z,.036,'Pale alloy',4)
        for k in range(7):
            t=(k+1)/8
            u=x+(X-x)*t+.013*(Y-y)
            v=y+(Y-y)*t-.013*(X-x)
            r=skyline.uniform(.039,.097)
            p.vertical(u,v,z+.031,z+.139,r,'Garden canopy',r*.716,n=6)
    if i!=2:
        rail(p,x*.926,y*.926,h-.039,X*.926,Y*.926,h-.039,.098,'Flashed gold',4)
        rail(p,x*.926,y*.926,h-.061,X*.926,Y*.926,h-.061,.026,'Amber bands',5)
# The glazed screen steps down towards the full-height atrium.
p.block(-1.044,-.679,6.741,.614,.364,1.641,'Spandrel')
p.block(-1.049,-.882,6.997,.149,.057,1.223,'Flashed gold')
p.block(-.351,-.701,6.414,.927,.207,.811,'Skyline 3')
p.block(.501,-.708,6.176,.837,.211,.473,'Skyline 4')
p.block(1.221,-.711,7.222,.362,.389,.733,'Pale alloy')
p.block(0,1.494,6.673,.181,.208,.667,'Anodised')
p.block(1.332,-.921,7.294,.051,.023,.537,'Amber bands')
beacon(p,-1.206,-.699,7.579,.918)
glass.finish(p,-3.342,22.074,grade,rot)
plots.reserve(*move(-3.342,22.074,rot,0,.395),2.96,2.77,rot,fixed=True)

# Main Tower. The curved curtain wall is a full cylinder, intersected
# by the rectangular shoulder on its eastern side. The roof ring and
# the striped transmission mast stand free above the glazing.
p=city_parts()
r=.968
h=5.971
rot=.236
lathe(p,0,-.133,[(0,r),(h,r)],'Spandrel',32)
for j in range(32):
    a,b=j*pi/16,(j+1)*pi/16
    facade(p,(r*cos(a),-.133+r*sin(a)),(r*cos(b),-.133+r*sin(b)),0,h,44,1,rot,2,mode='curve')
for t in (5.689,5.919):
    p.vertical(0,-.133,t,t+.076,1.026,'Anodised',n=32)
p.vertical(0,-.133,5.949,6.084,.916,'Blue alloy',n=32)
rectangle(p,.532,.416,0,1.496,1.554,5.246,38,8,rot,2)
p.block(.561,.464,5.382,1.251,1.084,.284,'Anodised')
for i in (-1,1):
    p.vertical(.433*i,-.141,6.021,6.244,.098,'Pale alloy',n=8)
beacon(p,0,-.133,6.033,1.113,1.143,True)
glass.finish(p,-.043,20.016,grade,rot)
plots.reserve(.102,20.053,2.412,2.456,rot,fixed=True)

# Messeturm. A warm grid of stone, a set-back round crown and the
# four steep facets of the roof inspired the city's pencil nickname.
p=city_parts()
rot=-.433
rectangle(p,0,0,0,1.931,1.931,5.163,34,9,rot,2,'Rose granite','brick')
square(p,5.084,1.977,.212,'Copper granite')
lathe(p,0,0,[(5.179,.937),(5.738,.937)],'Rose granite',20)
for i in range(20):
    a=(i+.5)*pi/10
    x,y=.933*cos(a),.933*sin(a)
    p.vertical(x,y,5.278,5.716,.039,'Spandrel',n=5)
for z in (5.429,5.71):
    p.vertical(0,0,z,z+.056,.961,'Copper granite',n=20)
square(p,5.729,1.911,.093,'Rose granite')
frieze(p,0,0,[(5.794,1.817,1.817),(7.071,.021,.021)],'Copper granite')
for i in (-1,1):
    for j in (-1,1):
        rail(p,i*.91,j*.91,5.796,0,0,7.102,.031,'Rose granite')
beacon(p,0,0,7.062,.151,.61)
glass.finish(p,-11.473,23.739,grade,rot)
plots.reserve(-11.473,23.739,2.04,2.04,rot,fixed=True)

# Mid-rise offices form small groups with different heights, turns
# and reflections. Reserve a clear notch between the two main towers.
for x,d,w,L,h,a,base in [
        (-34.311,22.976,2.674,2.369,4.321,.361,3),(-32.011,19.417,2.912,2.117,3.49,-.191,2),
        (-29.313,24.711,2.166,1.951,4.364,-.214,1),(-26.892,25.116,1.755,1.893,4.372,-.212,1),
        (-24.519,19.471,2.629,2.412,3.931,-.377,2),(-21.118,23.834,2.317,2.819,4.183,.373,3),
        (-17.124,21.713,2.872,2.138,5.949,-.257,3),(-14.334,22.918,1.747,1.956,4.318,-.196,2),
        (-10.161,19.577,1.361,1.548,2.341,.374,3),(-8.591,22.782,1.854,1.916,5.163,.192,1),
        (-7.287,19.334,1.831,1.666,5.039,.192,1),(-6.308,23.694,1.521,2.271,3.579,.347,3),
        (-4.813,18.116,1.726,1.346,3.041,.311,2),(-2.539,16.172,1.543,1.725,3.591,-.13,4),
        (.833,24.372,2.182,2.394,4.464,-.378,3),(2.282,17.064,1.669,1.978,3.771,.272,2),
        (5.479,24.815,2.162,1.332,2.615,.191,2),(15.646,23.494,2.413,2.577,3.477,.192,1),
        (18.481,23.115,1.735,1.727,2.661,.012,3),(22.813,24.372,2.023,1.361,3.136,-.132,2),
        (28.622,23.539,2.369,1.731,4.133,.278,4),(32.514,22.639,1.881,2.191,3.062,-.271,3),
        (35.713,20.641,2.837,1.416,3.114,-.881,2)]:
    section=distance_blocks if d>24 or x>4 else glass
    p=city_parts()
    walls='Spandrel' if base<3 else 'Blue alloy'
    n=round(h/.177)
    rectangle(p,0,0,0,w,L,h,n,round(w/.233),a,base,walls)
    if n%2:
        p.block(0,0,h,w+.073,L+.064,.084,'Anodised')
        p.block(w*.112,0,h+.117,w*.541,L*.62,.239,walls)
    else:
        p.block(-w*.271,L*.221,h+.163,w*.368,L*.471,.348,'Blue alloy')
    if base>2:
        for s in (-1,1):
            p.block(s*w*.5,0,h/2,.071,L+.109,h+.032,'Silver band')
        p.block(-w*.5,-L*.507,h*.5,.093,.064,h,'Pale alloy')
        p.block(w*.148,-L*.511,h*.5,.133,.039,h,'Silver band')
    if n%3==1:
        beacon(p,-w*.296,.358*L,h+.162,.373,.674)
    section.finish(p,x,d,grade,a)
    plots.reserve(x,d,w+.139,L+.139,a,fixed=True)

group('12  •  Taunus')
# Dark foothills and the long, pale ridge leave a trace of country
# between the two groups of towers.
far=District('Wooded ridge • Taunus',3394,.592)
low=District('Wooded ridge • fringe',453,.446)
surface('High woods','587389',.899,texture=('2b4152',(.627,.619,2.117),.033))
surface('Low woods','537147',.889,texture=('274335',(.871,.453,1.07),.03))


def ridge(i,j,high):
    x=(i-348)*.163
    d=34.341+j*.367+high*5.147
    t=j-19
    level=.688+.317*sin(.184*x+high)+.173*cos(.387*x+high*1.211)
    level+=.08*noise((x*1.31,d*.72,4.118))
    level+=1.237*exp(-((x-19)/11.133)**2)
    level+=1.473*exp(-((x+35)/9.383)**2)
    level+=.426*noise((x*.294,d*.221,1.512))
    return xyz(x,d,level-1.721+high*.784-.013*t*t)


grid_mesh(far.name,696,29,lambda i,j: ridge(i,j,1),far.tone('High woods'))
grid_mesh(low.name,696,31,lambda i,j: ridge(i,j,0),low.tone('Low woods'))
for district in (far,low):
    for mat in district.mats.values():
        veil=mat.node_tree.nodes.get('Emission')
        if veil:
            hues=dict(dawn='b88f9d',day='94b1d1',evening='9d9fc1',dusk='766088',night='293b57')
            for f,k in moments:
                key(veil.inputs[0],'default_value',color(hues[k]),f)

# Reserve the cathedral's nave and the cross arm before fitting streets
# into the gaps between the quays, churches and towers.
plots.reserve(*move(*minster,axis,3.8,0),9.65,3.21,axis,fixed=True)
plots.reserve(*move(*minster,axis,4.144,0),2.36,6.214,axis,fixed=True)
surface('Peach','e8bd9a',.683,texture=('bf876e',(1.281,2.131,1.833),.013))
surface('Butter','ead599',.692,texture=('caae71',(.981,.581,.751),.021))
surface('Muted red','c26547',.711,texture=('824335',(1.13,1.641,.772),.022))
surface('Pale cornice','f2dfc4',.684,texture=('c8ab86',(1.431,1.22,1.56),.019))
surface('Zinc roof','76818d',.642,texture=('484b54',(4,8,3),.021))
city_bond(surface('Tile roof','b44b38',.711,texture=('7a382d',(4,6,2),.023)),course=.111)
city_bond(surface('Pan tiles','d9764f',.719,texture=('8c4031',(4,6,2),.019)),course=.111)
surface('Pigeon blue','92a3af',.69,texture=('647c8c',(.73,.621,1.311),.023))
plaster=['Peach','Butter','white','Pale cornice','cream','stone','Pigeon blue','Muted red']
tiles=['Pan tiles','Tile roof','Zinc roof','Blue slate','tile','Tile roof']
west=District('Frankfurt • rooftops',134,.311)
city=District('Frankfurt • city blocks',954,.137,spaced_dormers=True,roof_course=.113)
east=District('Frankfurt • Altstadt',124,.057,spaced_dormers=True,roof_course=.113)
town=Random(13555)


def street(section,lo,hi,d,H,L,span):
    x=lo
    while hi-x>1.931:
        w=min(town.uniform(2.619,4.144)*span,hi-x)
        h=H*town.uniform(.713,1.177)
        u,v=x+w/2,d+town.uniform(-.119,.116)
        wall,roof,a=town.choice(plaster),town.choice(tiles),town.uniform(-.119,.117)
        style=town.choice(['gable','hip','hip','front'])
        rise,count=town.uniform(.477,.911)*span,town.randint(1,2)
        W,B=fit_plot(w,L,a)
        if plots.reserve(u,v,W+.124,B+.124,a):
            section.house(u,v,grade-.047,W,B,h,3 if h<2.61 else 4,wall,roof,a,style=style,
                          rise=rise,bays=max(3,round(W/.713)),dormers=d<22,chimneys=count,
                          trim='Pale cornice',roof_detail=d<17,standing_seams=roof=='Zinc roof')
        x+=w+town.uniform(.126,.378)


group('14  •  The gables at the Fahrtor')
surface('Ivory lime','fff3d6',.767,texture=('e1c8a5',(3,4,5),.021))
surface('Lemon lime','f3d388',.74,texture=('d1a975',(4,6,3),.021))
surface('Rose lime','e9a176',.744,texture=('c46745',(3,5,4),.018))
surface('Oxblood','982b23',.643,texture=('5e1e1b',(5,5,.481),.014))
surface('Red oak','b4412c',.677,texture=('7c2817',(6,7,.543),.017))
surface('Bog oak','47322a',.682,texture=('281f20',(5,7,.471),.015))
surface('Green shutters','3d6c5a',.655,texture=('1b342c',(4,7,7),.018))
surface('Blue shutters','465779',.652,texture=('273755',(5,6,7),.012))
surface('Bottle glass','415855',.249,.272,('19302f',(1,1,.53),.007))
surface('Glass panes','704b37',.297,.235,('2d2226',(4,2,1),.007),.163)
surface('Roof ridge','384353',.494,.481,('1c2331',(.512,1,6),.013))
city_bond(surface('Gable slates','505568',.571,.176,('282b37',(6,4,8),.014)),course=.111)
surface('Café yellow','eab545',.731,texture=('a36427',(6,8,4),.007))
surface('Linen','f4e7c5',.787,texture=('ccae85',(6,8,4),.009))
surface('Canopy red','bd3a2a',.769,texture=('8a2b21',(6,8,4),.008))
heritage=Random(3495)


def bar(p,x,z,u,v,y,w,t,m):
    # Saw the braces on the diagonal, keeping their outer edge coplanar
    # with the stiles where they meet the overhanging upper storey.
    r=w*.5/hypot(u-x,v-z)
    a,b=(v-z)*r,(x-u)*r
    polygon(p,[(x+a,z+b),(u+a,v+b),(u-a,v-b),(x-a,z-b)],y,t,m)


def sash(p,x,y,z,w,h,tone,m):
    p.block(x,y-.016,z+h*.5,w+.066,.067,h+.052,tone)
    pane(p,x,y-.057,z,w,h,m)
    p.block(x,y-.066,z+h*.5,.019,.021,h,'Ivory lime')
    p.block(x,y-.069,z+h*.593,w,.018,.019,'Ivory lime')
    p.block(x,y-.038,z-.029,w+.105,.152,.036,'Pale cornice')


def shade(p,x,y,z,w,L,m):
    for j in range(7):
        tone=m if j%2 else 'Linen'
        a=x-w/2+j*w/7
        p.add([(a+t*w/7,y+v,z+h) for v,h in [(0,0),(-L,-.133),(-L,-.204)]
               for t in (0,1)],[(0,2,3,1),(2,4,5,3)],tone)
    for side in (-1,1):
        u=x+side*.468*w
        rail(p,u,y,z-.332,u,y-L,z-.141,.011,'Iron')


def pub(p,w,y,h,timber,cloth):
    pitch=w/3
    for j in (-1,0,1):
        x=j*pitch
        arch(p,x,y-.021,.047,pitch*.841,h-.163,.214,'Arch shadow',7)
        arch(p,x,y-.031,.093,pitch*.776,h-.252,.182,'amber' if j else 'Walnut',7)
        p.block(x,y-.048,h*.422,.033,.022,h*.649,timber)
        for k in (.241,.63):
            p.block(x,y-.047,h*k,pitch*.791,.023,.032,timber)
    for j in range(4):
        x=(j-1.5)*pitch
        p.block(x,y-.051,h*.491,.101,.183,h,timber)
        p.block(x,y-.067,.098,.158,.208,.191,'Quarry stone')
    p.block(0,y-.063,h-.064,w+.043,.154,.118,'Brass')
    p.block(0,y-.111,h-.068,w+.058,.082,.082,timber)
    if cloth:
        shade(p,0,y-.148,h-.108,w*.977,.419,cloth)


def half_timber(x,d,w,L,h,floors,rise,a,wall,timber,cloth,over):
    # Each projecting storey has its own lower sill, post-and-brace
    # frame and upper beam. The gable boards return along both pitches.
    p=city_parts()
    y=-L/2
    step=(h-.904)/floors
    p.block(0,0,.448,w-.097,L,.924,'Red granite')
    pub(p,w-.121,y,.936,timber,cloth)
    glass=['Old glass','Bottle glass','Gallery light','cool','smoke','honey','Glass panes']
    for j in range(floors):
        z=.914+j*step
        offset=(j+1)*over
        front=y-offset
        p.block(0,-offset*.5,z+step*.5,w,L+offset,step+.01,wall)
        p.block(0,-offset*.5,z,w+.074,L+offset+.092,.116,timber)
        p.block(0,front-.023,z+.093,w+.051,.077,.048,'Parchment')
        p.block(0,front-.014,z+step*.321,w+.032,.053,.047,timber)
        for i in range(5):
            u=(i-2)*w*.236
            p.block(u,front-.031,z+step*.5,.079,.101,step,timber)
            if i==4:
                break
            center=u+w*.118
            sash(p,center,front-.057,z+step*.356,.154*w,.465*step,timber,heritage.choice(glass))
            s=1 if i%2 else -1
            bar(p,center-s*.109*w,z+.114,center+s*.098*w,z+.321*step,
                front-.059,.046,.081,timber)
            if i in (0,3):
                bar(p,center+s*.108*w,z+.117,center-s*.097*w,z+.321*step,
                    front-.061,.042,.073,timber)
        for s in (-1,1):
            for b in (0,.51*L):
                p.block(s*w*.5,b-.174,z+.5*step,.061,.066,step,timber)
    a0=w/2
    y0=y-(floors+1)*over
    plots.reserve(x,d,w+.214,L+.621,a,fixed=True)
    polygon(p,[(-a0,h),(a0,h),(0,h+rise)],y0,L/2-y0,wall)
    for j,t in enumerate((0,.384,.671)):
        width=w*(1-t)
        z=h+rise*t
        p.block(0,y0-.041,z,width+.171,.137,.087,timber)
        if j==0:
            for s in (-1,1):
                sash(p,s*.153*w,y0-.039,z+.097,.257,.238,timber,heritage.choice(glass))
        elif j==1:
            sash(p,0,y0-.039,z+.051,.226,.182,timber,heritage.choice(glass))
    p.block(0,y0-.023,h+rise*.5,.077,.101,rise,timber)
    for s in (-1,1):
        bar(p,0,h+.079,s*w*.253,h+rise*.378,y0-.119,.083,.091,timber)
        bar(p,0,h+.414*rise,s*w*.177,h+rise*.667,y0-.084,.067,.069,timber)
        bar(p,s*(a0+.048),h-.112,0,h+rise+.074,y0-.113,.124,.116,timber)
    peak=h+rise+.043
    vs=[(u,v,z) for v in (y0-.148,L/2+.076) for u,z in [(-a0-.136,h-.103),(0,peak),(a0+.093,h-.103)]]
    p.add(vs,[(0,1,4,3),(1,2,5,4)],'Gable slates')
    p.tube(vs[1],vs[4],.046,'Roof ridge',n=5)
    for s in (-1,1):
        for j in range(1,8):
            t=j/8
            X=s*(a0+.093)*(1-t)
            p.block(X,(y0+L/2-.072)/2,h-.103+(peak-h+.103)*t,.021,L/2-y0+.224,.028,'Roof ridge')
    p.block(-.184*w,.192*L,peak-.147,.188,.238,.744,'Muted red')
    p.block(-.184*w,.192*L,peak+.226,.246,.311,.078,'Pale cornice')
    p.draw('Altstadt • timber gable',x,d,grade,a)
    lamp('Tavern lantern',xyz(*move(x,d,a,0,y-.315),grade+.628),4,.166,'ffbe6b')


for row in [
        (-12.951,7.691,2.128,3.079,2.862,3,1.283,-.101,'Butter','Bog oak',None,.039),
        (-10.329,7.366,2.603,3.171,3.194,3,1.471,-.099,'Ivory lime','Red oak','Café yellow',.041),
        (-7.656,7.167,2.206,3.144,2.913,3,1.292,-.084,'Ivory lime','Bog oak','Canopy red',.036),
        (-5.344,6.937,1.941,3.047,3.368,3,1.339,-.086,'Ivory lime','Oxblood',None,.049),
        (-3.007,6.819,2.226,3.129,2.841,3,1.279,-.079,'Lemon lime','Bog oak','Café yellow',.033)]:
    half_timber(*row)

group('15  •  Eiserner Steg')
surface('Bridge green','236056',.418,.447,('143b37',(4,3,4),.013))
surface('Rail face','46897a',.428,.491,('285947',(3,2,4),.011))
surface('Rail edge','8db29d',.402,.511,('547d69',(1,4,2),.009))
surface('Deck strip','eda84d',.431,.284,glow=.962)
surface('Underdeck','1d3332',.512,.413,('142924',(1,2,3),.017))
surface('Walk boards','9d836b',.684,texture=('594336',(2,6,3),.012))
surface('Wet brick','844637',.704,texture=('502621',(2,4,3),.026))
surface('Love locks','bc2e27',.436,.577,('7c2723',(2,2,1),.011))
bond('River piers','cf8863','804433',True)
base=1.896
apron=1.383
deck_width=1.364
girder=.711
pier_length=.241*span
ironwork=Random(63725)


def height(u):
    run=span-2*apron
    return base+.277*sin(pi*min(1,max(0,(u-apron)/run)))


def truss(u):
    # Each cantilever runs from the landing over the pier and into the
    # main span. Between their tips the drop-in centre truss is level.
    v=min(u,span-u)
    end=(span-6.211)/2
    if v<pier_length:
        rise=.476+1.677*(v/pier_length)**2.791
    elif v<end:
        rise=.446+1.707*((end-v)/(end-pier_length))**1.867
    else:
        rise=.446
    return height(u)+rise


def plinth(u,r):
    # The cutwaters run with the Main. The bearing shelf turns with
    # the bridge so each shoe meets one of the cambered lower chords.
    seat=height(u)-.259
    cap=seat-.286
    p=city_parts()
    for z,h,a,b,m in [(-.241,.614,1.291,1.251,'Wet brick'),(.348,.093,1.26,1.069,'Red granite'),
                      (.423,cap-.692,1.068,.967,'River piers'),(cap-.279,.174,1.033,1.203,'Upper sandstone'),
                      (cap-.113,.113,1.216,1.204,'Quay cap')]:
        lathe(p,0,0,[(z,a*r),(z+h,b*r)],m,16,pi/16,stretch=.634)
    p.draw('Eiserner Steg • piers',*crossing(u,0,0),-.046)
    p=city_parts()
    p.block(0,0,seat-.19,1.053,1.946,.22,'Bund')
    for side in (-1,1):
        p.block(0,side*girder,seat-.062,.588,.443,.045,'Iron')
        p.block(0,side*girder,seat-.01,.417,.311,.071,'Underdeck')
    p.draw('Eiserner Steg • bearings',*crossing(u,0,0),bearing)


for u in (pier_length,span-pier_length):
    plinth(u,1.438)
for sign in (-1,1):
    u=0 if sign<0 else span
    z=grade if sign<0 else south+.029
    p=city_parts()
    p.block(0,0,.811,2.761,2.134,1.771,'Bund')
    p.block(0,0,1.691,2.846,2.249,.243,'Quay cap')
    p.block(0,0,base-.081,2*apron,2.196,.156,'Walk')
    for side in (-1,1):
        p.block(.121*sign,side*1.047,2.097,2.63,.127,.481,'Sandstone wall')
        p.block(.121*sign,side*1.047,2.352,2.67,.176,.082,'Quay cap')
    for j in range(10):
        v=apron+.194*(j+.5)
        top=base-(j+1)*(base-z)/10
        p.block(sign*v,0,(top+z)*.5-.04,.198,1.924,top-z+.08,'Kerb')
    for side in (-1,1):
        rail(p,sign*1.372,side*.963,2.341,sign*3.421,side*.963,z+.471,.052,'Iron')
        for i in range(7):
            v=1.372+(3.421-1.372)*i/6
            p.vertical(sign*v,side*.963,z-.082,2.341+(z+.471-2.341)*i/6,.026,'Bridge green',n=6)
    p.draw('Eiserner Steg • stairs',*crossing(u,0,0),bearing)
    for side in (-1,1):
        city_lamp(*crossing(u,side*1.047,2.393),1.221,power=9,rot=bearing)


# A cambered deck with a continuous pair of lower girders. Count the
# six fields on the short truss suspended in the middle.
nodes=[0.]
for stop,count in [(pier_length,10),(.5*span-3.106,8),(.5*span+3.106,6),
                   (span-pier_length,8),(span,10)]:
    start=nodes[-1]
    nodes.extend(start+(stop-start)*(j+1)/count for j in range(count))
p=city_parts()
for i,(u,U) in enumerate(zip(nodes,nodes[1:])):
    z,Z=height(u),height(U)
    t=truss(u)
    T=truss(U)
    w=deck_width/2
    vs=[(x,y,z0+h) for x,z0 in [(u,z),(U,Z)] for h in (-.127,0) for y in (-w,w)]
    p.add(vs,[(2,6,7,3),(0,1,5,4),(0,4,6,2),(1,3,7,5),(0,2,3,1),(4,5,7,6)],'Walk boards')
    p.block(u,0,z-.143,.084,1.792,.087,'Underdeck')
    for side in (-1,1):
        v=girder*side
        for delta,width,m in [(-.173,.086,'Underdeck'),(-.092,.073,'Bridge green'),
                              (.061,.048,'Rail face'),(.394,.029,'Iron')]:
            rail(p,u,v,z+delta,U,v,Z+delta,width,m)
        if side<0 and 1<u<span-1:
            rail(p,u,v-.068,z-.084,U,v-.068,Z-.084,.026,'Deck strip')
        rail(p,u,v,t,U,v,T,.068,'Bridge green',7)
        rail(p,u,v,t+.059,U,v,T+.059,.029,'Rail face')
        p.vertical(u,v,z-.121,t,.055,'Bridge green',n=6)
        if (i<10 or i>=21 and i<32):
            rail(p,u,v,z-.031,U,v,T,.034,'Bridge green')
        else:
            rail(p,u,v,t,U,v,Z-.031,.034,'Bridge green')
        for j in range(6):
            x=u+(U-u)*(j+.5)/6
            h=height(x)
            p.vertical(x,v,h,h+.38,.012,'Bridge green',n=4)
            if side<0 and 1<x<span-1 and ironwork.random()<.73:
                # Love locks catch the light between the green bars.
                p.block(x,v-.027,h+ironwork.uniform(.114,.336),.069,.044,.073,
                        ironwork.choice(['Love locks','Brass','Iron gold','Iron','Clock rim']))
        for r in (-.072,.072):
            p.tube((u+r,v-.07,z-.051),(u+r,v-.099,z-.051),.031,'Rail edge',n=6)
    if i%4==1:
        p.block(u,0,z-.184,.181,1.511,.052,'Lantern glass')
        lamp('Bridge wash',xyz(*crossing(u,-.543,z-.276)),7,.341,'ffc790')
p.draw('Eiserner Steg • lattice',*landing,0,bearing)


def portal(u):
    p=city_parts()
    z=height(u)
    h=truss(u)+.067
    for s in (-1,1):
        v=s*girder
        p.block(0,v,(h+z)/2,.249,.191,h-z+.316,'Bridge green')
        for k in (-1,1):
            p.block(k*.119,v,(h+z)/2,.042,.252,h-z+.367,'Rail face')
            rail(p,k*1.266,v,z+.071,k*.021,v,h,.057,'Bridge green',6)
        p.block(0,v,h,.399,.341,.147,'Rail edge')
        lathe(p,0,v,[(h+.041,.181),(h+.164,.158),(h+.287,.076)],'Bridge green',8)
        p.vertical(0,v,h+.252,h+.372,.059,'Iron gold',n=8)
        lathe(p,0,v,[(h+.322,.031),(h+.388,.068),(h+.476,.031)],'Iron gold',8)
        rail(p,0,v,z+1.441,0,v*.38,h-.108,.038,'Rail face')
        p.block(0,v*1.28,h-.262,.152,.259,.122,'Brass')
        p.vertical(0,v*1.416,h-.559,h-.261,.073,'Lantern glass',.128,n=7)
        p.vertical(0,v*1.416,h-.278,h-.189,.146,'Iron',.047,n=7)
    p.block(0,0,h-.123,.247,1.612,.241,'Bridge green')
    p.block(0,0,h-.239,.262,1.648,.027,'Rail edge')
    for j in range(13):
        p.block(.129,(j-6)*.086,h-.133,.021,.038,.087,'Iron gold')
    p.draw('Eiserner Steg • portal',*crossing(u,0,0),bearing)
    lamp('Pylon lantern',xyz(*crossing(u,-1.003,h-.438)),11,.287,'ffbc64')


for u in (pier_length,span-pier_length):
    portal(u)
paths=[]
for i in range(32):
    u=.73+1.321*i+ironwork.uniform(-.223,.317)
    if abs(u-span/2)<1.431 or i%7==1:
        continue
    paths.append((*crossing(u,ironwork.uniform(-.363,.372),height(u)),ironwork.choice([1,2,2,3])))
coats=['334057','685447','bf4b25','ebbc57','e2d2ad','935174','4a6b62','dc8953']
strollers('Eiserner Steg • pedestrians',918,paths,coats,.427,
          ground=lambda x,d,z:height((x-landing[0])*cos(bearing)+(d-landing[1])*sin(bearing)))

group('16  •  Main excursion')
surface('River enamel','fcf4d7',.337,.191,('dbd9c8',(4,3,6),.009))
surface('Cabin blue','336783',.331,.313,('213d5b',(5,4,6),.009))
surface('Midnight blue','234059',.338,.242,('122b3d',(3,5,6),.011))
surface('Teak deck','c9995d',.613,texture=('855932',(.442,6,3),.012))
surface('Pilot glass','4e7383',.232,.424,('1d3244',(3,1,1),.009))
surface('Orange ring','e65624',.531,texture=('bf3c1b',(1,4,3),.014))
surface('Signal green','57cd8e',.293,.157,glow=3.144)
surface('Table lamp','ffb34b',.317,.166,glow=3.672)
surface('Chair blue','455f7b',.648,texture=('133356',(6,2,1),.017))


def on_board(u,v,h):
    return *move(*ferry,course,u,v),h


# The rubbing band and rail follow the rising sheer at the bow. Wrap
# each level into a closed ring so the stern is solid through the water.
stations=[(-4.631,.493,.449),(-4.486,.783,.447),(-3.874,.897,.429),(-2.811,.918,.419),
          (-1.418,.927,.417),(.037,.933,.416),(1.772,.909,.422),(2.79,.843,.451),
          (3.66,.677,.483),(4.368,.393,.536),(4.813,.036,.601)]
shape=[(u,-b,h) for u,b,h in stations]+[(u,b,h) for u,b,h in stations[::-1]]
p=city_parts()
plating=[(.867,.49,-.254),(.966,.815,-.021),(.974,.873,.064),(.991,.93,.137),
         (.993,.958,.211),(.999,.994,.349),(1,1.,.4),(1.006,1.014,.437)]
for i,m in enumerate(['Wet brick','Midnight blue','Midnight blue','River enamel',
                      'River enamel','Cabin blue','River enamel']):
    rows=[[(u*k,v*r,h*z/.437) for u,v,h in shape] for k,r,z in plating[i:i+2]]
    rings(p,rows,m,False)
for i,(x,y,h) in enumerate(shape):
    u,v,k=shape[(i+1)%len(shape)]
    p.tube((x,y,h),(u,v,k),.031,'Midnight blue',n=6)
    p.add([(x,y,h),(u,v,k),(0,0,.406)],[(0,1,2)],'Teak deck')
    if x< -3.336 or x>2.598 or u>2.697:
        for j in (.138,.253):
            rail(p,x,y,h+j,u,v,k+j,.014,'River enamel')
        p.vertical(x,y,h,h+.261,.018,'River enamel',n=5)
for s in (-1,1):
    for i in range(17):
        x=(i-8)*.381
        v=(.895-.049*abs(x/3)**3)*s
        p.tube((x,v*.928,.279),(x,v*1.034,.279),.033,'Midnight blue',n=7)
    for u in (-3.624,2.391):
        p.vertical(u,s*.708,.396,.562,.047,'Iron',n=8)
        p.vertical(u,s*.708,.544,.579,.072,'Iron',n=8)
# Glass saloon, a sheltered observation deck and two short boarding gates.
p.block(-.117,0,.447,7.252,1.748,.151,'River enamel')
p.block(-.236,0,.714,6.271,1.387,.441,'Midnight blue')
p.block(-.109,0,.953,7.189,1.736,.094,'River enamel')
p.block(-.109,0,1.006,7.138,1.699,.033,'Cabin blue')
p.block(-.106,0,1.029,7.117,1.641,.033,'Teak deck')
for side in (-1,1):
    for j in range(13):
        x=-3.117+j*.469
        m='Pilot glass' if j in (2,3,8,9) else ('Amber glass' if j%3 else 'Sky lobby')
        p.block(x,side*.718,.729,.428,.053,.341,m)
        p.block(x-.233,side*.76,.719,.049,.096,.402,'River enamel')
        p.block(x,side*.75,.646,.414,.021,.02,'Brass')
    p.block(2.844,side*.741,.702,.188,.087,.428,'River enamel')
    for j in range(18):
        x=-3.521+j*.398
        p.vertical(x,side*.79,1.031,1.284,.013,'River enamel',n=5)
    for k in (1.132,1.264):
        p.block(-.116,side*.791,k,6.873,.022,.028,'River enamel')
    for x in (-3.216,-2.443,-1.673,-.911,-.156,.599,1.321):
        p.vertical(x,side*.631,1.034,1.591,.024,'River enamel',n=6)
    p.block(-.943,side*.626,1.483,4.617,.023,.042,'Cabin blue')
    for i in range(4):
        u=-2.93+1.133*i
        for j in range(2):
            p.block(u+.321*j,side*.41,1.114,.24,.267,.173,'Chair blue')
            p.block(u+.321*j-.122,side*.41,1.231,.038,.267,.137,'Cabin blue')
p.block(-.957,0,1.563,5.149,1.467,.067,'River enamel')
p.block(-.957,0,1.604,5.171,1.517,.056,'Cabin blue')
p.block(-.957,0,1.639,5.138,1.471,.031,'River enamel')
for j in range(9):
    p.block(-3.194+.569*j,0,1.659,.03,1.418,.022,'Pale alloy')
# Wheelhouse, radar and navigation lamps.
p.block(2.349,0,1.116,1.208,1.168,.249,'River enamel')
frieze(p,2.349,0,[(1.196,1.138,1.194),(1.547,1.271,1.217)],'Pilot glass')
for i in (-1,1):
    for j in (-1,1):
        rail(p,2.349+i*.571,.591*j,1.193,2.349+i*.636,.612*j,1.552,.034,'River enamel')
    p.block(2.346,i*.613,1.371,.037,.038,.423,'River enamel')
    p.block(2.116,.619*i,1.531,.092,.093,.083,'Signal red' if i==1 else 'Signal green')
p.block(2.349,0,1.567,1.473,1.331,.117,'River enamel')
p.vertical(2.487,0,1.597,2.189,.028,'Midnight blue',.019,n=7)
p.vertical(2.487,0,2.183,2.259,.047,'Lantern glass',n=7)
p.block(2.481,0,1.939,.491,.049,.063,'River enamel')
p.vertical(-4.293,0,.431,1.723,.022,'Brass',.017,n=7)
for x,z,r in [(-3.132,.434,.139),(2.454,.533,.121),(.951,1.196,.102)]:
    for i in range(12):
        a=i*pi/6
        rail(p,x+r*cos(a),-.871,z+r*sin(a),x+r*cos(a+pi/6),-.871,z+r*sin(a+pi/6),
             .029,'Orange ring' if i%3 else 'River enamel')
p.draw('Main • passenger vessel',*ferry,0,course)
tricolour('German colours',*on_board(-4.293,0,1.717),.823,
          ['22232a','bc1c21','eeb936'],course+pi)
for x in (-2.724,-1.516,-.308,1.268):
    lamp('River saloon',xyz(*on_board(x,-.751,.723)),4,.187,'ffbd71')
    lamp('Sun deck',xyz(*on_board(x,-.017,1.438)),5,.223,'ffb154')
lamp('Navigation',xyz(*on_board(2.963,-.342,1.237)),4,.241,'ffdf96')
strollers('Ferry passengers',462,[(*on_board(x,v,1.0455),n) for x,v,n in
          [(1.491,-.386,2),(.221,.273,1),(-1.514,.081,2),(-3.401,-.423,1),(-2.511,-.216,1)]],
          coats,.339)

group('17  •  Along the Main')
# The promenade turns with the water. Make the fronts parallel to the
# local quay, leaving cobbled gaps between the old rows.
surface('Pale pink','eca690',.731,texture=('c27465',(2,3,4),.022))
surface('Honey wall','edb55e',.754,texture=('cf793e',(2,4,5),.021))
surface('Tower stone','c67452',.692,texture=('96472e',(2,4,6),.021))
surface('Weathered copper','679488',.482,.396,('2e6155',(3,7,4),.013))
surface('Copper seam','355b57',.449,.471,('1f3e39',(3,7,2),.011))
riverside=Random(221)
masonry=['Pale cornice','Honey wall','Peach','Pale pink','Butter','Pigeon blue','Ivory lime','Muted red']


def along(xs,x,u=0):
    d=bank(xs,x)
    a=atan2(bank(xs,x+.317)-bank(xs,x-.317),.634)
    X,D=move(x,d,a,0,u)
    return X,D,a


def quay_villas(lo,hi,k):
    x=lo
    while x<hi-1.987:
        w=riverside.uniform(2.842,4.331)
        if hi-x<w+1.981:
            w=hi-x
        width=w+.198
        u=x+w*.5
        L=riverside.uniform(2.173,2.883)
        h=riverside.uniform(2.714,3.524)
        x0,d,a=along(far_side,u,riverside.uniform(3.631,4.139))
        wall=masonry[(k+1)%len(masonry)]
        roof=['mansard','gable','hip','front','hip','gable','mansard'][k%7]
        finish='Gable slates' if k%4 in (0,1) else ('Tile roof' if k%4==2 else 'Zinc roof')
        # Inside a bend the back corners of two plots converge.
        while w>2 and not plots.fits(x0,d,w+.163,L+.379,a):
            w-=.064
        plots.reserve(x0,d,w+.163,L+.379,a,fixed=True)
        city_house(x0,d,grade-.019,w,L,h,wall,roof,a,floors=3 if h<2.817 else 4,
                   bays=max(3,round(w/.761)),shutters=k%4==1,balconies=k%5==2,
                   dormers=2,trim_mat='Pale cornice',roof_mat=finish,roof_h=L*.429,
                   detail=1 if abs(x0)<32 else 0,seed=274+k,slate_dormers=True)
        x+=width
        k+=1


quay_villas(-46.331,-15.102,4)
quay_villas(21.271,46.417,17)
quay_villas(14.869,20.921,26)
# The short customs tower and stepped gables close the old waterfront
# to the right. Give the steep slate roof tiny projecting dormers.
x,d,rot=along(far_side,12.933,3.612)
plots.reserve(x,d,2.245,2.245,rot,fixed=True)
p=city_parts()
p.block(0,0,1.933,1.831,1.912,3.96,'Tower stone')
frieze(p,0,0,[(3.964,2.154,2.193),(6.117,.111,.12)],'Gable slates')
for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]:
    p.block(.839*i,.901*j,2.237,.19,.211,4.521,'Red granite')
    p.vertical(.839*i,.901*j,4.441,5.074,.199,'Blue slate',.021,n=6)
    rail(p,1.047*i,1.07*j,3.942,.06*i,.066*j,6.147,.029,'Lead')
for z,w,h,m in [(.18,1.991,.211,'Dark sandstone'),(2.712,2.066,.096,'Upper sandstone'),
                (3.844,2.099,.147,'Upper sandstone'),(3.988,2.212,.069,'Lead')]:
    square(p,z,w,h,m)
beacon(p,0,0,6.102,.378,.546)
p.draw('Main • customs tower',x,d,grade,rot)
for i in range(4):
    p=city_parts()
    for z in (.553,1.79):
        for u in (-.347,.347):
            sash(p,u,-.973,z,.264,.67,'Parchment','Glass panes' if i%2 else 'honey')
    arch(p,0,-.972,2.94,.59,.73,.238,'Old glass')
    archivolt(p,0,-1.032,3.427,.301,.261,.062,.149,'Pale cornice',8)
    p.block(0,-.734,4.714,.36,.32,.521,'Pale cornice')
    p.block(0,-.924,4.733,.219,.063,.331,'Old glass')
    p.vertical(0,-.73,4.962,5.244,.349,'Blue slate',.031,n=4)
    p.draw('Main • customs tower windows',x,d,grade,rot+i*pi/2)
for j,(x,w,h) in enumerate([(9.681,2.741,2.913),(7.101,1.954,2.547)]):
    x0,d,a=along(far_side,x,3.693)
    plots.reserve(x0,d,w+.15,2.794,a,fixed=True)
    city_house(x0,d,grade-.026,w,2.392,h,'Pale pink' if not j else 'Peach','step',a,floors=3,
               bays=4 if not j else 3,roof_mat='Blue slate',roof_h=1.166,trim_mat='Parchment',
               detail=1,seed=772+j)
for x,d,a in [(-23.761,13.089,-.201),(30.71,14.792,.263)]:
    plots.reserve(x,d,5.51,4.139,a,fixed=True)
    p=city_parts()
    p.block(0,0,1.331,5.213,3.568,2.716,'Tower stone')
    frieze(p,0,0,[(2.651,5.416,3.711),(3.747,4.766,.18)],'Blue slate')
    for j in range(7):
        u=(j-3)*.732
        arch(p,u,-1.816,.693,.477,1.784,.293,'Amber glass' if j%3 else 'Deep glass')
        p.block(u+.351,-1.917,1.381,.112,.278,2.8,'Upper sandstone')
    p.block(-1.718,-.673,2.161,1.368,1.297,4.436,'Upper sandstone')
    lathe(p,-1.718,-.673,[(4.31,.921),(4.679,.487),(5.393,.49)],
          'Weathered copper',8,pi/8)
    for i in range(8):
        p.vertical(-1.718+.457*cos(i*pi/4),-.673+.457*sin(i*pi/4),4.734,5.317,
                   .094,'Arch shadow',n=6)
    lathe(p,-1.718,-.673,[(5.288,.573),(5.627,.521),(6.771,.064)],'Weathered copper',8)
    p.vertical(-1.718,-.673,6.728,7.089,.035,'Iron gold',n=6)
    p.block(-1.718,-.673,6.978,.24,.044,.047,'Iron gold')
    p.draw('Riverside chapel',x,d,grade,a)

group('13  •  Behind the Altstadt')
for d,h in [(34.319,1.036),(31.717,1.333),(29.06,1.596),(26.782,1.521)]:
    street(west,-49,49,d,h,1.994,.921)
for d,lo,hi,h in [(22.114,-49,-35,1.841),(22.114,7.642,14.161,2.139),
                  (22.114,36.917,49,2.061),(18.441,-49,-28.469,2.418),
                  (18.441,-25.49,-19.425,2.107),(18.441,4.177,49,2.126),
                  (14.7,-36,-5.877,2.541),(14.732,17.117,38,2.238),
                  (13.136,-5.191,3.836,2.413),(10.992,-20.1,-3.067,2.731),
                  (11.726,16.457,20.817,2.414)]:
    street(city if d>14 else east,lo,hi,d,h,2.513,1.021)

group('18  •  The south bank')
# The planted slope rises very gradually behind the promenade. Broad
# sweeps of gravel connect it to a winding walk up through the park.
def widening(x):
    # Flare the walk and the flat part of the bank at the skew landing.
    t=min(1,max(0,(4.36-abs(x-32.32))/2.76))
    return 2.172*t*t*(3-2*t)


def lawn(x,d):
    t=min(1.,max(0,(bank(near_side,x)-d-3.083-widening(x))*.103))
    h=.971+.411*sin(.274*x+.127*d)+.313*cos(.138*x-.229*d)
    h+=.193*cos(.342*x-.154*d)
    return south+h*t*t*(3-2*t)


def terrace(i,j):
    x=i*.5-56
    d=bank(near_side,x)+(j-252)*.472
    return xyz(x,d,lawn(x,d))


grid_mesh('Bank',224,252,terrace,'Grass terrace')


def promenade(i,j):
    x=i*.5-56
    t=j*.5
    return xyz(x,bank(near_side,x)+v+L*t-widening(x)*(a+(b-a)*t),south+h)


for v,L,h,a,b,m in [(-2.577,2.499,.029,1,0,'Pale setts'),(-2.581,.144,.068,1,1,'Kerb'),
                    (-.361,.117,.044,0,0,'Kerb')]:
    grid_mesh('Road bed',224,2,promenade,m)


def walk(d):
    return 4.911*sin(.196*(d+31))+.114*(d+67)+3.112*cos(.138*d)


def strand(i,j):
    d=-142+.421*j
    x=walk(d)+(i-3)*.361
    return xyz(x,d,lawn(x,d)+.043)


grid_mesh('Road bed',6,252,strand,'Walk')


def cross_walk(i,j):
    x=.421*i-52
    d=row+.462*j+1.668*sin(.169*x+row)+.071*x
    return xyz(x,d,lawn(x,d)+.033)


for row in (-50.193,-74.243,-102.231):
    grid_mesh('Road bed',247,4,cross_walk,'Dry gravel')

# Keep the plane trees off the tables and the awnings.
tables=[]
for i,x in enumerate([-13.212,-12.193,-10.749,-9.671,-8.352,-7.291,-5.718,-4.571,-3.238,-2.246]):
    u,d,a=along(far_side,x,1.482)
    tables.append((u,d,.463,['Linen','Café yellow','Canopy red','Canopy red','Linen'][i%5]))
for j,x in enumerate([-26.557,-25.441,-18.751,-17.643,6.817,7.876,15.431,16.661,23.581,24.814]):
    u,d,a=along(far_side,x,1.658)
    tables.append((u,d,.493,'Linen' if j%3 else 'Green shutters'))
for u,d,r,cloth in tables:
    plots.reserve(u,d,2*r,2*r,fixed=True)

group('19  •  Plane trees and lindens')
# Old planes have a short trunk and a broad crown. Mix in younger,
# smaller-leaved trees between the footpaths on the south bank.
wood=Random(1152)
twigs=Random(3704)
greens=['182e24','325237','527138','668431','8d9b32','aec143',
        '425c27','799732','9cbb4a','c5a838','d6752d','30604f','94a751']
crowns=Batch([foliage('Plane leaf '+str(j),m) for j,m in enumerate(greens)])
branches=city_parts()


def spray(bud,r,h,shade,fine):
    dark,body,sun=shade
    # Groups of broad, three-lobed leaves at the end of a drooping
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
    span = TreeSpan(x, d, z, crowns, branches)
    if d>0 and not plots.fits(x,d,.213*h,.213*h):
        return
    base=Vector((x,d,z-.103))
    fork=base+Vector((.021,-.008,.383))*h
    branches.tube(base,fork,.028*h,'Bark',.017*h,n=7)
    shade=wood.choice([(2,7,5),(6,4,9),(3,9,10)]) if yellow else wood.choice([
        (0,1,7),(0,6,4),(1,2,4),(6,3,8),(1,6,2),(0,11,12)])
    fine=-89<d<11 and abs(x)<23
    n=14 if fine else 10
    for j in range(n):
        a=j*2.399+wood.uniform(-.19,.211)
        level=(j+.5)/n
        w=spread*(.477+sin((level+.1)*pi)*.47)*wood.uniform(.145,.229)
        tip=base+Vector((.026+w*cos(a),-.008+w*sin(a),.459+.429*level))*h
        joint=fork.lerp(tip,.462)+up*.034*h
        if j%2==0 or fine:
            branches.tube(fork,joint,h*.012,'Bark',h*.007,n=5)
            branches.tube(joint,tip,h*.007,'Bark',h*.003,n=5)
        r=wood.uniform(.12,.167)*h
        spray(xyz(*tip),spread*r,r*1.077,shade,fine)
        if d< -62 and abs(x)<24:
            # The crowns nearest the eye show a few small, curled tips.
            for i in range(23):
                t=i*2.399+a
                side=xyz(-sin(t),cos(t),0)
                axis=xyz(cos(t),sin(t),twigs.uniform(-.886,.866))
                bud=xyz(*tip)+r*axis*.681
                end=bud+r*(axis*.472+up*twigs.uniform(-.229,.177))
                edge=side*r*twigs.uniform(.079,.164)
                heart=bud.lerp(end,.497)+up*.081*r
                crowns.face([bud,heart-edge,end,heart+edge],twigs.choice(shade))
    span.finish()


def leaves_flush():
    global branches
    branches.draw('Avenue of plane trees • branches',0,0,0)
    branches=city_parts()
    crowns.flush('Avenue of plane trees')['breeze']=.342


plant=Random(6522)
# Keep a clear view through the trees to the red gables, the west
# portal, the bridge stairs and the café awnings beneath the arcades.
for x,d,h,s in [(-14.081,4.664,2.607,1.061),(-11.341,4.427,1.921,.879),
                (-6.629,4.216,1.49,.879),(-1.732,4.517,1.727,.893),
                (-1.019,6.849,2.871,.972),(.334,8.716,3.417,1.041),
                (-2.147,9.562,3.461,1.076),(-4.073,9.447,3.408,1.11),
                (2.997,5.096,1.794,.873),(1.776,7.261,2.874,.912),
                (3.537,8.141,2.611,.928),(4.273,6.654,2.124,.861),
                (6.113,4.916,1.574,.968),(8.732,4.013,1.414,.853),
                (10.822,4.547,1.781,.841),(14.034,5.783,2.331,.939),
                (14.011,8.441,3.179,.938),(15.654,9.281,3.832,1.022),
                (14.931,11.711,4.344,1.072),(12.461,9.811,2.697,1.123),
                (6.673,9.876,1.893,.989),(2.817,12.829,3.292,1.081),
                (4.86,14.616,3.772,.976),(-.638,10.266,3.882,1.039)]:
    tree(x,d,grade,h,s,plant.random()<.26)
for start,stop in [(-44.766,-15.334),(15.316,44.513)]:
    x=start
    while x<stop:
        X,D,a=along(far_side,x,plant.uniform(.971,1.592))
        tree(X,D,grade,plant.uniform(1.717,2.771),plant.uniform(.892,1.187),plant.random()<.177)
        x+=plant.uniform(1.543,3.521)
for row in (12.223,17.982,21.379,25.773,30.621):
    x=-43
    while x<43:
        x+=plant.uniform(1.132,2.891)
        d=row+plant.uniform(-1.091,1.322)
        if row<15 and -24<x<15 or row<19 and -22<x<4 or row<24 and 3<x<13:
            continue
        h=plant.uniform(1.931,3.083) if row<22 else plant.uniform(.861,1.571)
        tree(x,d,grade,h,plant.uniform(.815,1.249),plant.random()<.141)
leaves_flush()
# Leave a long open stretch overlooking the excursion boat, framed
# by the scarlet and gold of the low orchard trees to either side.
for x,h,r,gold in [(-36.427,3.621,1.11,False),(-32.691,3.861,1.163,False),
                   (-29.231,2.913,1.188,True),(-26.868,3.933,1.116,False),
                   (-24.198,2.953,.936,False),(-20.262,3.761,.962,False),
                   (-17.826,3.173,1.134,True),(-14.727,3.392,1.219,False),
                   (-12.224,3.521,1.006,False),(-9.307,2.647,1.138,True),
                   (5.438,2.169,.99,False),(9.444,3.141,1.172,False),
                   (13.939,3.686,1.042,True),(16.498,2.893,1.242,False),
                   (19.991,2.461,.996,False),(22.617,2.851,1.041,False),
                   (25.964,2.616,1.072,True),(27.114,3.184,.978,False),
                   (34.772,3.551,1.094,False),(37.439,4.611,.863,False)]:
    X,D,a=along(near_side,x,-3.881)
    tree(X,D,lawn(X,D),h,r,gold)
for x,d,h,r in [(-10.641,-42.377,4.873,1.161),(-9.816,-45.427,4.447,1.229),
                (-6.171,-43.161,2.147,1.182),(-4.728,-42.112,1.619,.981),
                (1.383,-43.641,1.773,.891),(.934,-46.214,2.832,1.023),
                (11.633,-42.823,3.996,.943),(13.613,-43.973,4.341,1.121)]:
    tree(x,d,lawn(x,d),h,r,plant.random()<.189)
for row in range(18):
    d=-42.617-row*4.567
    w=42-.162*abs(d)
    x=-w
    while x<w:
        x+=plant.uniform(1.663,4.618)
        v=d+plant.uniform(-1.714,1.717)
        if abs(x-walk(v))<1.572 or v> -53 and abs(x)<14:
            continue
        if min(abs(v-t-.914-1.668*sin(.169*x+t)-.071*x) for t in (-50.193,-74.243,-102.231))<1.304:
            continue
        h=plant.uniform(2.614,5.711)
        if v> -46:
            h*=.73
        tree(x,v,lawn(x,v),h,plant.uniform(.791,1.279),plant.random()<.222)
    if row%4==1:
        leaves_flush()

group('20  •  Summer planting')
petals=Batch([foliage('Rose '+h,h) for h in ('264d23','46712a','72913c','a1b441')])
blossoms=Batch([surface('Bloom '+h,h,glow=.158) for h in
                ('b32042','ed4166','f98795','f8bbbf','f5bf82','ffe8c2')])
rose_rng=Random(471)


def flowerbed(x,d,z,r,tone,shrub=1):
    # Irregular clumps, deep shadows in the centre and a ring of roses
    # standing a little above the foliage at the sunward edge.
    for j in range(round(46*r*r)):
        a=j*2.399
        f=rose_rng.random()**.5
        X,Y=r*f*cos(a),r*f*sin(a)
        p=xyz(x+X,d+Y,z+.057)
        height=shrub*(.132+.481*sqrt(1-f*f)*rose_rng.uniform(.636,1.123))
        spray=p+up*height
        for k in range(12):
            t=k*2.4+a
            width=rose_rng.uniform(.048,.091)
            tip=spray+xyz(cos(t)*width*2.61,sin(t)*width*2.61,rose_rng.uniform(-.076,.131))
            petals.leaf(p,tip,width,t+pi*.5,rose_rng.choice([0,1,1,2,2,3]),.096)
        if j%4 and f<.958:
            spray+=up*rose_rng.uniform(.094,.154)
            h=rose_rng.choice([tone,tone,tone+1])
            for k in range(9):
                t=k*2.4
                v=xyz(cos(t)*.075,sin(t)*.075,.039+.006*k)
                blossoms.leaf(spray,spray+v,.05,t+pi*.5,h if k%2 else tone+1,.035)


# Loose banks of wild roses on the lawn side of the promenade.
for j,(x,d,r,tone) in enumerate([
        (-12.28,-39.47,1.119,2),(-11.871,-40.892,1.293,0),(-9.382,-41.733,.963,4),
        (-9.187,-40.642,.714,2),(-8.351,-41.314,1.149,0),(-7.443,-42.142,.61,2),
        (5.574,-39.848,.923,4),(6.437,-40.021,.881,0),(7.127,-40.679,.921,0),
        (8.141,-40.782,.793,2),(10.272,-41.863,1.313,0),(11.454,-41.479,.848,4),
        (16.764,-39.867,1.33,4),(-18.546,-38.991,1.271,2),(-4.709,-47.346,1.124,0),
        (-3.742,-46.881,1.451,2),(-2.381,-47.366,1.113,4),(2.917,-56.384,1.222,4),
        (2.493,-57.621,1.359,2),(.773,-57.541,1.481,0),(-2.613,-64.478,1.333,2),
        (-4.161,-65.168,1.472,4),(-1.164,-63.516,1.161,0),(-.864,-64.117,.977,0),
        (-1.134,-77.41,1.268,2),(5.636,-80.633,1.461,0),(4.795,-81.987,1.447,2),
        (4.716,-82.732,.981,4),(9.457,-93.376,1.431,4),(-5.684,-101.172,1.731,2),
        (8.146,-105.743,1.437,0),(-8.249,-108.191,1.412,4)]):
    if abs(x-walk(d))>1.111+r:
        flowerbed(x,d,lawn(x,d),r,tone,1.07+j%4*.119)
petals.flush('Avenue of plane trees • rose beds')['breeze']=.187
blossoms.flush('Trailing flowers')


def bench(x,d,z,a):
    p=city_parts()
    for j in range(4):
        p.block(0,-.061+j*.041,.133,.709,.036,.033,'Walnut')
    for j in range(3):
        p.block(0,.078+j*.01,.237+j*.041,.709,.034,.038,'Walnut')
    for j in (-1,1):
        u=.257*j
        p.block(u,0,.106,.044,.223,.043,'Iron')
        p.tube((u,-.087,-.054),(u,-.055,.127),.018,'Iron',n=5)
        p.tube((u,.057,-.044),(u,.129,.347),.017,'Iron',n=5)
    p.draw('Riverside bench',x,d,z,a)


def parasol(u,v,r,cloth):
    p=city_parts()
    p.vertical(0,0,-.021,1.012,.023,'Pale oak',n=5)
    p.vertical(0,0,.364,.413,.229,'Linen',n=10)
    for i in range(10):
        a,b=i*pi/5,(i+1)*pi/5
        vs=[(0,0,1.019)]+[(k*r*cos(t),k*r*sin(t),h) for k,h in
                           [(.643,.914),(1,.828),(1,.751)] for t in (a,b)]
        p.add(vs,[(0,1,2),(1,3,4,2),(3,5,6,4)],'Linen' if i%2 else cloth)
    for side in (-1,1):
        p.block(0,.316*side,.207,.193,.204,.071,'Pale oak')
        p.block(0,.411*side,.308,.197,.043,.208,'Green shutters')
        for x in (-.068,.068):
            p.block(x,.316*side,.084,.023,.146,.189,'Green shutters')
    x,d,z=u,v,grade
    p.draw('Café umbrellas',x,d,z,-.079)
    lamp('Café lights',xyz(x,d,z+.716),2,.143,'ffaf65')


for u,d,r,cloth in tables:
    parasol(u,d,r,cloth)
for xs,z,xs_bench,v in [(far_side,grade,(-30.722,-23.81,-20.644,-15.43,-1.828,4.681,
                                      11.94,13.667,19.726,21.811,26.378,30.44),.451),
                       (near_side,south+.029,(-24.227,-18.828,-12.33,-7.604,-3.948,
                                             2.474,5.137,8.36,13.731,22.781),-2.162)]:
    for x in xs_bench:
        u,d,a=along(xs,x,v)
        bench(u,d,z,a if v>0 else a+pi)
        if abs(x)<18:
            # Put the planter on the outside of the bridge approach.
            offset=-.831 if v>0 and -3<x<0 else .831
            city_planter(*move(u,d,a,offset,0),z,.641,.322,.184,'Red granite',a)

group('21  •  Mainkai and Schaumainkai')
# Continuous low rail along the near walk, with a gap at the bridge
# stairs. The short river ladders on the opposite bank stay accessible.
for (x,d),(X,D) in zip(near_side,near_side[1:]):
    if x==28.714:
        x=32.223
        d=bank(near_side,x)
    p=city_parts()
    L=hypot(X-x,D-d)
    n=round(L/.946)
    posts=n+1 if X in (28.714,56) else n
    for i in range(posts):
        t=i*L/n
        p.block(t,0,.217,.054,.058,.439,'Bridge green')
        p.vertical(t,0,.423,.469,.039,'Brass',.013,n=6)
    for i in range(n):
        t=i*L/n
        for j in range(1,6):
            p.block(t+j*L/(n*6),0,.216,.023,.023,.321,'Iron')
    for h,w in [(.084,.037),(.327,.029),(.397,.046)]:
        p.block(.5*L,0,h,L+.041,w,w,'Bridge green')
    p.draw('Riverside railing',x,d-.289,south+.031,atan2(D-d,X-x))

people=Random(21259)
paths=[]
for xs,z,n in [(far_side,grade,57),(near_side,south+.029,34)]:
    for i in range(n):
        x=-35.442+(i+people.uniform(.19,.854))*70/n
        if (xs==far_side and -.97<x<3.196) or (xs==near_side and 28.43<x<33.41):
            continue
        t=people.uniform(.801,.846) if xs==far_side else people.uniform(-1.731,-.618)
        u,d,a=along(xs,x,t)
        paths.append((u,d,z,people.choice((1,1,2,2,3))))
for x,d,n in [(-1.166,4.364,3),(.569,5.231,1),(1.29,5.397,2),(3.121,3.673,2),
              (4.182,4.871,2),(4.113,7.873,2),(5.073,8.662,2),(2.642,8.737,3)]:
    paths.append((x,d,grade,n))
for j in range(22):
    d=-37.244-j*3.476
    x=walk(d)+people.uniform(-.621,.564)
    paths.append((x,d,lawn(x,d)+.043,people.choice((1,2,2,3))))
strollers('Riverside walkers',4813,paths,coats,.411,
          ground=lambda x,d,z:lawn(x,d)+.043 if d< -37 else z)

# Lanterns on the riverside are tall, with a smaller pair beside
# the cathedral and in the narrow side streets behind the bridge.
for xs,z,n in [(far_side,grade,15),(near_side,south+.023,13)]:
    for i in range(n):
        x=-34.632+68.822*i/(n-1)
        if xs==near_side and 27.4<x<33.482 or xs==far_side and -1.017<x<3.617:
            continue
        u,d,a=along(xs,x,.224 if xs==far_side else -.556)
        city_lamp(u,d,z,1.367 if xs==far_side else 1.661,
                  'double' if xs==far_side and abs(x)<16 else 'classic',13 if xs==far_side else 23,a)
for x,d in [(-14.44,5.382),(-1.542,5.221),(1.911,5.122),(3.616,5.883),
            (5.254,7.233),(6.138,8.886),(9.023,8.327),(13.796,6.736)]:
    city_lamp(x,d,grade,1.279,power=12)
for i in range(14):
    d=-38.19-5.888*i
    x=walk(d)+1.273*(-1 if i%2 else 1)
    city_lamp(x,d,lawn(x,d)-.042,1.783,power=24)

group('22  •  Floodlit stone and glass')
for u,v,h,a,b,c,power,r,tint in [
        (-27,-16,6,-7,-2,21,41,1.193,'ffce8e'),(-23,-11,33,-7,-3,51,32,.975,'ffb962'),
        (-23,11,24,-7,2,43,47,1.697,'a9d3ff'),(-9,-26,7,-3,-7,26,34,1.177,'ffdd9e'),
        (7,-26,28,1,-7,49,49,1.171,'ffcf8e'),(17,-16,38,6,-5,54,27,1.113,'ffc27b'),
        (-19,-12,53,-6,-3,65,22,.917,'ffcb85'),(-14,-14,65,-5,-5,74,14,.93,'ffce8c'),
        (8,-18,62,2,-6,71,18,.934,'f1dabe'),(-5,-14,76,0,-1,83,16,1.031,'ffbf68'),
        (-9,-6,82,-2,-1,89,7,.717,'ffc382'),(23,-28,3,21,-13,18,29,.795,'ffc079'),
        (33,-44,3,34,-26,19,33,.993,'ffd397'),(48,-46,11,44,-26,27,54,.877,'ffc282'),
        (64,-31,4,61,-9,19,47,1.113,'ffd390')]:
    lamp('Cathedral light',xyz(*site(u,v,h)),power,r,tint,xyz(*site(a,b,c)))
for x,d,z,u,v,h,power,tint in [
        (-14.426,4.666,1.961,-12.611,5.934,4.484,17,'ffc475'),
        (-9.162,3.051,1.831,-9.016,5.483,4.397,27,'ffcd8c'),
        (-5.683,3.561,2.127,-5.536,5.114,4.324,21,'ffba67'),
        (-1.669,3.684,2.171,-3.266,4.978,4.482,18,'ffd197'),
        (9.058,3.617,1.971,9.323,5.391,3.863,21,'ffba6e'),
        (11.819,3.621,2.143,12.562,5.347,4.629,31,'ffbc6a'),
        (-8.511,17.226,3.916,-4.113,21.183,7.769,46,'a7d2ff'),
        (-2.467,17.781,4.426,-2.343,21.667,7.224,29,'ffd798'),
        (1.537,15.163,4.537,.348,18.382,6.761,31,'aacaff'),
        (-12.369,17.914,4.661,-11.073,21.531,6.817,51,'ffb867'),
        (-10.813,21.137,6.216,-11.473,23.739,7.359,23,'ffd089'),
        (-12.461,22.156,6.887,-11.473,23.739,7.635,11,'ffbf96'),
        (-2.691,18.429,7.413,-3.618,21.411,8.413,16,'ffe6b4')]:
    lamp('Frankfurt lights',xyz(x,d,z),power,1.234,tint,xyz(u,v,h))
for u in (pier_length,span-pier_length):
    for s in (-1,1):
        lamp('Eiserner Steg • pier wash',xyz(*crossing(u+1.518*s,-1.422,.311)),14,.697,
             'ffbc79',xyz(*crossing(u,-.091,1.436)))
        lamp('Eiserner Steg • steel',xyz(*crossing(u+s*1.183,-1.176,2.137)),12,.531,
             'ffce7b',xyz(*crossing(u,-.709,3.862)))
# Recessed uplights trace the deck at night. A dimmer cool wash
# picks out the enamel of the excursion boat against the river.
for j in range(13):
    u=1.913+j*(span-3.826)/12
    lamp('Eiserner Steg • handrails',xyz(*crossing(u,-1.796,1.238)),6,.974,
         'ffe5a8',xyz(*crossing(u,-.711,height(u)+.124)))
for u in (-3.031,-.884,1.379,3.292):
    lamp('Cabin light',xyz(*on_board(u,-1.391,.647)),2.633,.863,'f7ce90',
         xyz(*on_board(u,-.656,.773)))
lamp('Passenger vessel • bow',xyz(*on_board(5.027,-1.616,.933)),7,1.19,'cee1ff',
     xyz(*on_board(3.163,-.139,.723)))
lamp('Passenger vessel • canopy',xyz(*on_board(-.491,-2.615,3.922)),15,2.261,'afcaff',
     xyz(*on_board(-.411,-.319,1.581)))

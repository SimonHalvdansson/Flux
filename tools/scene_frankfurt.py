"""Frankfurt am Main • looking across the Eiserner Steg from Sachsenhausen.

The riverside follows the bend of the Main. Distances along the bridge
are measured from the northern landing, following the axis of the deck.
The cathedral uses its own west–east axis in full-size metres.

The near bank is the museum embankment of Sachsenhausen on a late summer
evening: a low quay, a broad meadow full of people, pollarded planes along
the upper path, the flea market on the road and a villa in its garden. Trees
stand in groups at the edges, so that the water and the skyline stay open.
"""
from math import atan2, hypot, radians, tau
from mathutils.noise import noise
from random import Random
from city_districts import District
from city_plots import Plots, fit_plot
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, aim_camera, color, foliage, key, moments

incline=12.4
distance=234
eye=xyz(0,-distance*cos(radians(incline)),6.95+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=500)
import backdrop as bd
grade=.764
south=.47
minster=(5.729,11.433)
axis=radians(21.6)
scale=.111
landing=(1.623,1.741)
end=(30.296,-30.586)
span=hypot(end[0]-landing[0],end[1]-landing[1])
bearing=atan2(end[1]-landing[1],end[0]-landing[0])
ferry=(-5.7,-4.4)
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
    x=(i-117)*.361
    d=-37.71+j*.138
    deep=min(1,max(.214,(d-bank(near_side,x))*.251),max(.214,(bank(far_side,x)-d)*.259))
    u=x+.329*sin(.733*x-.477*d)+.496*cos(.682*d+.757*x)
    z=.017*cos(.37*u+1.739*d)+.009*sin(1.194*u-2.314*d)
    z+=.007*cos(.742*u+6.87*d)+.003*sin(2.116*u-11.591*d)
    return xyz(x,d,z*deep)


# The sheet ends just behind the two quay walls.
nodes={}
cells=[[nodes.setdefault(n,len(nodes)) for n in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
       for i in range(234) for j in range(396)
       if bank(near_side,(i-116.5)*.361)-1.6<j*.138-37.64<bank(far_side,(i-116.5)*.361)+1.2]
mesh('Inlet',[wave(*n) for n in nodes],cells,'Fjord',True)


def square_ground(i,j):
    # The kit lays the streets behind the second row of houses.
    x=i*.5-56
    d=bank(far_side,x)
    return xyz(x,d+(max(20.6,d+2.4)-d)*j/40,grade)


grid_mesh('Road bed',224,40,square_ground,'Pale setts')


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
                if z<high:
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
# The tower blocks stand in the order in which they appear from the heights of
# Sachsenhausen. All heights follow the real ones, drawn at two fifths of the
# scale of the cathedral. A shader lays out the windows, so that floors, fins
# and crowns are free to take the shape of each building.
bd.air(evening='b9a4b4',day='a8c2de',night='243560')
stadt=bd.City('Frankfurt',2742,near=21,far=112,top=.4435,level=grade-.03,start=16.4,turn=-.31,
             cell=(9.6,8.1),storey=.57,pitch=.42,shrink=.4,haze=(.05,.5),sky=.08)
stadt.plots=plots
surface('Aluminium','dfe4e6',.36,.42,('b6bec4',(1.5,1.4,.6),.004))
surface('Mullion','9fb0bf',.4,.45,('75879a',(1.2,1.2,.7),.004))
surface('Pale alloy','f0e8db',.382,.518,('b0b2bc',(.914,1.17,.814),.008))
surface('Plant room','4d5762',.6,.3)
surface('Slate roof','565e70',.6,.1,('454b5c',(2.4,2.4,1.2),.012))
surface('Mast red','c23f24',.5,.2)
surface('Signal red','ff4d23',.347,.186,glow=5.277)
surface('Gallery light','ffdc8a',.282,.371,glow=1.722)
surface('Sky lobby','f3c279',.249,.311,('976443',(1.4,1.23,1.31),.006),1.131)
surface('Garden canopy','547438',.811,texture=('2f5235',(3,3,1),.014))
surface('Rose granite','b8705a',.6,texture=('97523e',(3.344,1.827,2.63),.008))
surface('Shell limestone','e2d6c0',.7,texture=('c9b897',(2.2,2.4,1.1),.008))


def crown_light(name,tone,glow,power):
    """Bright trim that hardly glows in the sun and draws the roofline at night."""
    m=surface(name,tone,.45)
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value=color(glow)
    for f,k in moments:
        key(bs.inputs['Emission Strength'],'default_value',
            power*dict(night=1.,dusk=.8,evening=.12,dawn=.3,day=0.)[k],f)


crown_light('Commerzbank gold','efc65e','ff9c08',.8)
crown_light('White crown','f4ead6','ffd9a0',1.05)
crown_light('Blue ring','b8d3ea','5fa8ff',1.5)
crown_light('Magenta ring','e77aa6','ff3d94',1.7)
crown_light('Garden light','6f96a0','a8d8a0',.55)


def curtain(tone,frame,dark,sky,pane=(.9,.78),lit=.2,storey=.235,pitch=.22,glow=1.15):
    return bd.facade(tone,pitch,storey,pane=pane,frame=frame,glass=(dark,sky),lit=lit,glow=glow)


def prism(p,plan,z,top,m,cap='Plant room'):
    """Walls over a counterclockwise plan. top is one height or a height per corner."""
    n=len(plan)
    h=top if isinstance(top,(list,tuple)) else [top]*n
    for i,((x,y),(X,Y)) in enumerate(zip(plan,plan[1:]+plan[:1])):
        p.face([(x,y,z),(X,Y,z),(X,Y,h[(i+1)%n]),(x,y,h[i])],m)
    p.face([(x,y,k) for (x,y),k in zip(plan,h)],cap)


def oblong(w,l,x=0,y=0,cut=0.):
    """A rectangle around (x,y), with its corners cut off or left square."""
    a,b=w/2,l/2
    if not cut:
        return [(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b)]
    return [(x-a+cut,y-b),(x+a-cut,y-b),(x+a,y-b+cut),(x+a,y+b-cut),
            (x+a-cut,y+b),(x-a+cut,y+b),(x-a,y+b-cut),(x-a,y-b+cut)]


def arc(r,start,stop,n,x=0,y=0,flat=1.):
    return [(x+r*cos(start+(stop-start)*i/n),y+flat*r*sin(start+(stop-start)*i/n)) for i in range(n+1)]


def swell(plan,k):
    """The same plan drawn a little larger about the origin, for slabs and cornices."""
    return [(x*k,y*k) for x,y in plan]


def beacon(p,x,y,z,h,s=1.,striped=False):
    n=9 if striped else 1
    for j in range(n):
        p.vertical(x,y,z+h*j/n,z+h*(j+1)/n,s*(.05-.03*j/n),
                   'Mast red' if striped and not j%2 else 'Pale alloy',s*(.05-.03*(j+1)/n),n=6)
    p.block(x,y,z+h,.09*s,.09*s,.09*s,'Signal red')


def commerzbank(h):
    """Three aluminium cores of different heights hold a triangle with four-storey gardens."""
    p=city_parts()
    w=.245*h
    corner=[(-.5*w,-.289*w),(.5*w,-.289*w),(0,.577*w)]
    glass=curtain('e4e8e8','f7f6f0','31506c','6d90ab',(1.1,.52),.29,.02*h)
    roof=.8*h
    prism(p,corner,0,roof,glass,'Aluminium')
    for k,((x,y),(X,Y)) in enumerate(zip(corner,corner[1:]+corner[:1])):
        u,v=(X-x)/w,(Y-y)/w
        nx,ny=v,-u
        def wall(a,z,out=.012):
            return x+u*a*w+nx*out*w,y+v*a*w+ny*out*w,z*h
        for j in range(3):
            low=.1+.075*k+.245*j
            high=low+.092
            if high>.8:
                continue
            # The winter gardens go up in a spiral, one face at a time.
            p.face([wall(.13,low),wall(.87,low),wall(.87,high),wall(.13,high)],'Garden light')
            for z in (low,high):
                p.tube(wall(.1,z,.02),wall(.9,z,.02),.006*h,'Aluminium',n=4)
            for i,(a,r,rise) in enumerate(((.21,.062,.036),(.36,.075,.05),(.5,.06,.034),(.65,.078,.053),(.79,.06,.037))):
                q=wall(a,low,.004)
                lathe(p,q[0],q[1],[(q[2],.6*r*w),(q[2]+.4*rise*h,r*w),(q[2]+.8*rise*h,.72*r*w),(q[2]+rise*h,.1*r*w)],
                      'Garden canopy',7)
            for i in range(1,4):
                a=.13+.185*i
                p.tube(wall(a,low,.045),wall(a,high,.045),.003*h,'Aluminium',n=4)
    for (x,y),t in zip(corner,(1.,.9,.945)):
        a=atan2(y,x)
        q=x*.86,y*.86
        p.vertical(*q,0,(t-.02)*h,.17*w,'Aluminium',n=10)
        p.vertical(*q,(t-.075)*h,(t-.012)*h,.176*w,'Commerzbank gold',n=10)
        p.vertical(*q,(t-.014)*h,t*h,.182*w,'Aluminium',n=10)
        p.block(q[0]+.08*w*cos(a),q[1]+.08*w*sin(a),.45*t*h,.2*w,.2*w,.9*t*h,'Aluminium')
    # Glass screens step down from the tallest core around the open roof.
    for i,j,low,t in ((0,1,.8,.905),(2,0,.8,.93),(1,2,.8,.875)):
        (x,y),(X,Y)=(swell(corner,.93)[k] for k in (i,j))
        for a,b,s in ((0,.5,t),(.5,1,t-.035)):
            q=[(x+(X-x)*k,y+(Y-y)*k) for k in (a,b)]
            p.face([(*q[0],low*h),(*q[1],low*h),(*q[1],s*h),(*q[0],s*h)],glass)
            p.face([(*q[1],low*h),(*q[0],low*h),(*q[0],s*h),(*q[1],s*h)],glass)
            p.tube((*q[0],s*h),(*q[1],s*h),.007*h,'Commerzbank gold',n=4)
    x,y=corner[0]
    beacon(p,.86*x,.86*y,h,.135*h,1.25)
    return p


def main_tower(h):
    """A round glass shaft against a square one, with an open ring and a striped mast."""
    p=city_parts()
    r=.1*h
    round_glass=curtain('6e93b4','9fbdd2','2b5d87','6399bf',(1.1,.74),.21,.0235*h)
    stone=curtain('d9d2c6','f1ece1','384e62','74909f',(.62,.64),.24,.0235*h,.2)
    prism(p,oblong(1.62*r,1.5*r,.92*r,.86*r),0,.865*h,stone,'Shell limestone')
    p.block(.92*r,.86*r,.885*h,.9*r,.9*r,.04*h,'Plant room')
    lathe(p,0,0,[(0,r),(.945*h,r)],round_glass,28)
    for i in range(14):
        a=i*pi/7+.11
        p.vertical(1.012*r*cos(a),1.012*r*sin(a),0,h,.035*r,'Mullion',n=4)
    lathe(p,0,0,[(.945*h,.8*r),(.985*h,.8*r)],'Gallery light',20)
    lathe(p,0,0,[(.985*h,1.03*r),(h,1.03*r)],'Aluminium',28)
    lathe(p,0,0,[(.972*h,1.045*r),(.985*h,1.045*r)],'Blue ring',28)
    beacon(p,0,0,h,.2*h,1.3,True)
    return p


def messeturm(h):
    """The pencil. Red granite, a glazed bow on each side, a cylinder and a pyramid."""
    p=city_parts()
    w=.185*h
    stone=curtain('b4644c','cf8a6d','2f2f3d','6c6d7c',(.5,.58),.21,.0245*h,.115*w)
    glass=curtain('6f8798','a9705c','33495e','6f8da0',(.92,.74),.25,.0245*h,.12*w)
    prism(p,oblong(w,w),0,.7*h,stone,'Rose granite')
    for k in range(4):
        a=k*pi/2
        bow=[(u*w,-w*(.5+.05*(1-(u/.2)**2))) for u in (-.2,-.1,0,.1,.2)]
        bow=[(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)) for x,y in bow]
        for (x,y),(X,Y) in zip(bow,bow[1:]):
            p.face([(x,y,.05*h),(X,Y,.05*h),(X,Y,.79*h),(x,y,.79*h)],glass)
    lathe(p,0,0,[(.69*h,.52*w),(.79*h,.52*w)],glass,24)
    for z,s in ((.695,1.05),(.79,1.07)):
        p.block(0,0,z*h,s*w,s*w,.012*h,'Rose granite')
    p.block(0,0,.803*h,.94*w,.94*w,.016*h,'White crown')
    for z,s,t,u in ((.811,.97,.866,.66),(.87,.66,.925,.35),(.929,.35,.985,.03)):
        frieze(p,0,0,[(z*h,s*w,s*w),(t*h,u*w,u*w)],'Pyramid')
    for z,s in ((.868,.68),(.927,.37)):
        p.block(0,0,z*h,s*w,s*w,.006*h,'White crown')
    beacon(p,0,0,.98*h,.03*h,.8)
    return p


def westend(h):
    """Westendstraße 1. Its half-round front carries a fan of steel ribs, the crown."""
    p=city_parts()
    w=.2*h
    fins=curtain('ece7dc','f8f4ea','3a5066','7590a3',(.56,1.1),.21,.022*h,.09*w)
    front=[(.5*w,.34*w),(-.5*w,.34*w)]+arc(.5*w,pi,2*pi,12,0,-.02*w,.9)
    prism(p,front,0,.955*h,fins,'Shell limestone')
    p.block(-.36*w,.2*w,.36*h,.6*w,.75*w,.72*h,fins)
    p.block(.5*w,.3*w,.3*h,.5*w,.6*w,.6*h,fins)
    lathe(p,0,.02*w,[(.955*h,.36*w),(1.*h,.36*w)],'Pale alloy',16)
    fan=[(cos(pi+i*pi/18),.95*sin(pi+i*pi/18)) for i in range(19)]
    for (x,y),(X,Y) in zip(fan,fan[1:]):
        for m,k in (('White crown',1),('Pale alloy',-1)):
            p.face([(.38*w*x,.38*w*y,.93*h),(.38*w*X,.38*w*Y,.93*h),
                    (.6*w*X,.6*w*Y,.985*h),(.6*w*x,.6*w*y,.985*h)][::k],m)
    for x,y in fan:
        p.tube((.38*w*x,.38*w*y,.93*h),(.76*w*x,.76*w*y,1.025*h),.024*w,'White crown',.03*w,n=4)
    return p


def twins(h):
    """Deutsche Bank. Two mirrored prisms, known as debit and credit."""
    p=city_parts()
    w=.235*h
    mirror=curtain('a9bccb','d3dfe7','5a82a2','9dbdd0',(.96,.88),.14,.024*h,.1*w)
    for s,y,t in ((-1,-.1,1.),(1,.28,.985)):
        x=s*.66*w
        plan=[(x+s*u*w,(y+v)*w) for u,v in
              ((-.5,-.2),(-.18,-.46),(.24,-.46),(.5,-.12),(.42,.32),(.1,.46),(-.34,.4))]
        plan=plan if s>0 else plan[::-1]
        n=len(plan)
        prism(p,plan,0,[t*h-(.05*h if i in (0,n-1) else 0) for i in range(n)],mirror,'Mullion')
        for x0,y0 in plan:
            p.vertical(x0,y0,0,t*h-.05*h,.018*w,'Aluminium',n=4)
    p.block(0,.1*w,.06*h,2.7*w,1.4*w,.12*h,mirror)
    return p


def omniturm(h):
    """A slim block that swings its hips: eight floors spiral out around the middle."""
    p=city_parts()
    w=.165*h
    glass=curtain('eef0ec','fbfaf5','375570','7497af',(1.1,.62),.25,.024*h)
    for z,t in ((0,.46),(.62,1.)):
        prism(p,oblong(w,.86*w),z*h,t*h,glass,'Aluminium')
    for k in range(8):
        a=.6+k*pi/4.4
        x,y=.17*w*cos(a),.17*w*sin(a)
        z=(.46+.02*k)*h
        p.block(x,y,z+.01*h,w,.86*w,.0135*h,glass)
        p.block(x,y,z+.0185*h,1.06*w,.92*w,.005*h,'Aluminium')
    p.block(0,0,.99*h,.9*w,.76*w,.03*h,'Aluminium')
    return p


def four(h,w,l,lean,m):
    """One of the Four: pale fins over dark glass, cut off at an angle at foot and top."""
    p=city_parts()
    plan=oblong(w,l)
    foot=[(x*1.16,y*1.16) for x,y in plan]
    rings(p,[[(x,y,z) for x,y in q] for q,z in ((foot,0),(foot,.1*h),(plan,.24*h),(plan,.62*h))],m,False)
    upper=[(x*.96+.02*w,y*.96) for x,y in plan]
    rings(p,[[(x,y,z) for x,y in q] for q,z in ((plan,.62*h),(upper,.66*h))],m,False)
    prism(p,upper,.66*h,[h*(1-lean*k) for k in (0,1,1,0)],m,'Pale alloy')
    p.tube((*upper[0],h),(*upper[1],h*(1-lean)),.012*w,'White crown',n=4)
    return p


def trianon(h):
    """Three granite corners with an inverted pyramid hung between them."""
    p=city_parts()
    w=.2*h
    stone=curtain('cfc0ae','e6dccd','344453','6b8090',(.55,1.1),.20,.024*h,.11*w)
    corner=[(-.5*w,-.29*w),(.5*w,-.29*w),(0,.58*w)]
    prism(p,corner,0,.9*h,stone,'Shell limestone')
    for x,y in corner:
        p.vertical(x*.9,y*.9,0,.985*h,.18*w,stone,n=6)
    top=[(x*1.02,y*1.02,h) for x,y in corner]
    for i in range(3):
        p.face([top[i],(0,0,.9*h),top[(i+1)%3]],'Mullion')
    p.face(top,'Aluminium')
    for i in range(3):
        p.tube(top[i],top[(i+1)%3],.02*w,'White crown',n=4)
    return p


def silver_tower(h):
    """Silberturm. Two offset slabs of aluminium with rounded corners."""
    p=city_parts()
    w=.2*h
    skin=curtain('c6ced3','dfe4e6','3a4a58','738a99',(.5,.5),.21,.025*h,.085*w)
    for x,y,t in ((-.22,-.1,1.),(.3,.2,.93)):
        prism(p,oblong(.66*w,.78*w,x*w,y*w,.13*w),0,t*h,skin,'Mullion')
        prism(p,oblong(.67*w,.79*w,x*w,y*w,.13*w),.93*t*h,.965*t*h,'Plant room','Mullion')
    return p


def skyper(h):
    """A quarter of a glass cylinder in front of a stone slab."""
    p=city_parts()
    w=.215*h
    glass=curtain('86a1b4','b7cad5','365d7c','7ca3bb',(1.1,.76),.22,.026*h)
    stone=curtain('dfd3c0','eee6d8','374753','72848f',(.5,.56),.21,.026*h,.1*w)
    prism(p,[(-.5*w,.3*w)]+arc(.95*w,-pi/2,0,9,-.5*w,.3*w)[0:],0,h,glass,'Aluminium')
    prism(p,oblong(1.02*w,.3*w,0,.44*w),0,.965*h,stone,'Shell limestone')
    return p


def plain_tower(h,w,l,m,cap,notch=0.,crown=None):
    """A straightforward block, with an optional cut corner at the top and a parapet."""
    p=city_parts()
    prism(p,oblong(w,l),0,h*(1-notch),m,cap)
    if notch:
        prism(p,oblong(.6*w,l,-.2*w),h*(1-notch),h,m,cap)
    p.block(-.05*w,.06*l,h*(1.-notch)+.012*h,.5*w,.5*l,.03*h,'Plant room')
    if crown:
        p.block(0,0,h*(1-notch)-.004*h,1.02*w,1.02*l,.009*h,crown)
    return p


def japan_center(h):
    p=city_parts()
    w=.27*h
    grid=curtain('a5523d','c0705a','2e2a35','625d69',(.66,.66),.24,.033*h,.2*w)
    prism(p,oblong(w,w),0,.86*h,grid,'Rose granite')
    p.block(0,0,.9*h,.74*w,.74*w,.08*h,'Gallery light')
    p.block(0,0,.965*h,1.3*w,1.3*w,.045*h,'Rose granite')
    p.block(0,0,h,1.1*w,1.1*w,.03*h,'Rose granite')
    return p


def tower185(h):
    """Two curved leaves of red stone hold a taller core of glass."""
    p=city_parts()
    w=.24*h
    stone=curtain('c59c88','e0c6b4','36434f','6d7f8b',(.52,.62),.21,.024*h,.09*w)
    glass=curtain('7f96a7','abc0cc','355670','7a9db3',(.94,.8),.25,.024*h,.1*w)
    prism(p,oblong(.3*w,.62*w),0,h,glass,'Aluminium')
    for s in (-1,1):
        leaf=[(s*.12*w,-.42*w),(s*.34*w,-.37*w),(s*.5*w,-.2*w),(s*.53*w,.05*w),(s*.45*w,.36*w),(s*.12*w,.4*w)]
        prism(p,leaf if s>0 else leaf[::-1],0,.945*h,stone,'Shell limestone')
    return p


def grand_tower(h):
    p=city_parts()
    w=.18*h
    flats=curtain('eceae4','fbf9f3','3a4b58','778d99',(1.1,.5),.24,.026*h)
    for z,t,x,s in ((0,.62,0,1.),(.62,.9,.05,.94),(.9,1.,.12,.72)):
        prism(p,oblong(s*w,.8*w,x*w,0,.16*w),z*h,t*h,flats,'Aluminium')
    p.block(0,0,.765*h,1.03*w,.83*w,.035*h,'Gallery light')
    return p


def lens_tower(h):
    p=city_parts()
    w=.19*h
    glass=curtain('7d9bb0','a8c2d0','325c7e','78a3bd',(1.1,.74),.22,.025*h)
    plan=arc(.72*w,-.72*pi,-.28*pi,7,0,.42*w)+arc(.72*w,.28*pi,.72*pi,7,0,-.42*w)
    prism(p,plan,0,h,glass,'Aluminium')
    return p


def european_central_bank(h):
    """Two warped glass towers lean across an atrium. The market hall lies at their feet."""
    p=city_parts()
    w=.19*h
    glass=curtain('7ba0ab','b5d0d3','326472','80b0b6',(.94,.84),.24,.022*h,.09*w)
    steel=curtain('9db4bd','d2e0e2','3f6674','bcd9dc',(.8,.9),.14,.05*h,.3*w)
    low=[[(-1.35,-.45),(-.42,-.6),(-.3,.42),(-1.2,.6)],[(.32,-.5),(1.25,-.3),(1.35,.55),(.4,.62)]]
    high=[[(-1.18,-.66),(-.2,-.42),(-.5,.58),(-1.4,.3)],[(.12,-.3),(1.1,-.55),(1.42,.3),(.52,.66)]]
    for a,b,tops in zip(low,high,((1.,.955,.975,1.02),(.9,.94,.965,.92))):
        rows=[[((x+(X-x)*t)*w,(y+(Y-y)*t)*w,k*t*h) for (x,y),(X,Y),k in zip(a,b,tops)]
              for t in (0,.2,.4,.6,.8,1.)]
        rings(p,rows,glass)
    for z,t,k in ((0,.62,.3),(.62,.8,.24)):
        p.block(0,.05*w,(z+t)/2*h,1.1*w,k*w,(t-z)*h,steel)
    for s in (-1,1):
        p.tube((-.4*w,-.4*w,(.45+.2*s)*h),(.35*w,-.4*w,(.45-.2*s)*h),.02*w,'Aluminium',n=4)
    return p


def market_hall(w):
    """Großmarkthalle. Brick, with a row of thin concrete vaults."""
    p=city_parts()
    h,l=.105*w,.2*w
    brick=curtain('a8674f','bf826a','2c2f3a','8b8f98',(.7,.76),.21,.06*w,.0333*w)
    prism(p,oblong(w,l),0,h,brick,'Shell limestone')
    for i in range(15):
        x=((i+.5)/15-.5)*w
        lathe_vault=[(x+.0333*w*cos(a),h+.028*w*sin(a)) for a in (0,.8,pi/2,pi-.8,pi)]
        for (a,z),(b,k) in zip(lathe_vault,lathe_vault[1:]):
            p.face([(a,-l/2,z),(a,l/2,z),(b,l/2,k),(b,-l/2,k)],'Shell limestone')
        p.face([(a,-l/2,z) for a,z in lathe_vault],'Shell limestone')
    for s in (-1,1):
        p.block(s*.55*w,0,.085*w,.1*w,.24*w,.17*w,brick)
    return p


def europaturm(h):
    """The television tower in Ginnheim. A funnel of six storeys on a slender shaft."""
    p=city_parts()
    lathe(p,0,0,[(0,.036*h),(.1*h,.026*h),(.3*h,.021*h),(.63*h,.016*h)],'Shell limestone',14)
    lathe(p,0,0,[(.62*h,.017*h),(.645*h,.042*h),(.672*h,.076*h)],'Shell limestone',20)
    lathe(p,0,0,[(.672*h,.078*h),(.684*h,.078*h)],'Magenta ring',20)
    lathe(p,0,0,[(.684*h,.08*h),(.7*h,.08*h),(.712*h,.062*h),(.722*h,.036*h),(.745*h,.032*h),(.745*h,.015*h)],'Pale alloy',20)
    for i in range(7):
        z=.745+.255*i/7
        p.vertical(0,0,z*h,(z+.0365)*h,(.013-.0014*i)*h,('Mast red','Pale alloy')[i%2],n=6)
    p.block(0,0,h,.012*h,.012*h,.012*h,'Signal red')
    return p


def westhafen_tower(h):
    """A glass cylinder wrapped in a net of triangles, known as the cider glass."""
    p=city_parts()
    r=.17*h
    glass=curtain('6fa0a2','93bcbb','2f6472','79b0b4',(1.1,.8),.21,.045*h,.1*h)
    lathe(p,0,0,[(0,r),(.96*h,r)],glass,20)
    lathe(p,0,0,[(.96*h,1.03*r),(h,1.03*r)],'Aluminium',20)
    for i in range(10):
        for s in (-1,1):
            for j in range(4):
                a,b=((i+s*k*.5)*pi/5 for k in (j,j+1))
                p.tube((1.015*r*cos(a),1.015*r*sin(a),.24*j*h),(1.015*r*cos(b),1.015*r*sin(b),.24*(j+1)*h),.011*h,'Aluminium',n=4)
    return p


def paulskirche(w):
    """An oval of red sandstone under a shallow roof, with its tower toward the river."""
    p=city_parts()
    h=.6*w
    wall=curtain('b5694c','d39a78','3c3a44','7c7780',(.36,.62),.34,.3*w,.196*w)
    oval=[(.5*w*cos(2*pi*i/24),.43*w*sin(2*pi*i/24)) for i in range(24)]
    prism(p,oval,0,h,wall,'Slate roof')
    rings(p,[[(x*k,y*k,z) for x,y in oval] for k,z in ((1.05,h-.02*w),(1.05,h+.02*w),(.55,h+.15*w),(.5,h+.16*w),(.02,h+.24*w))],
          'Slate roof',False)
    p.block(0,-.46*w,.47*w,.25*w,.25*w,.94*w,'Rose granite')
    for z in (.3,.6,.93):
        p.block(0,-.46*w,z*w,.275*w,.275*w,.02*w,'Shell limestone')
    for k in range(4):
        a=k*pi/2
        x,y=.128*w*cos(a),.128*w*sin(a)
        for q in (-.05*w,.05*w):
            p.block(x+(0 if k%2==0 else q),y-.46*w+(q if k%2==0 else 0),.77*w,
                    .012*w if k%2==0 else .045*w,.045*w if k%2==0 else .012*w,.19*w,'Belfry glass')
    lathe(p,0,-.46*w,[(.94*w,.1*w),(1.08*w,.1*w)],'Shell limestone',12)
    lathe(p,0,-.46*w,[(1.08*w,.12*w),(1.17*w,.07*w),(1.21*w,.01*w)],'Slate roof',12)
    return p


def ig_farben(w):
    """The Poelzig building. Six travertine wings on a gently curved spine."""
    p=city_parts()
    h=.155*w
    stone=curtain('dcc6a0','ecdcbc','3b4450','78828a',(1.1,.42),.21,.026*w,.03*w)
    spine=[((k/12-.5)*w,-.05*w*(1-(k/6-1)**2)) for k in range(13)]
    rings(p,[[(x,y-.03*w,z) for x,y in spine]+[(x,y+.03*w,z) for x,y in spine[::-1]] for z in (0,.94*h)],stone)
    for k in range(6):
        x=(k/5-.5)*.94*w
        y=-.05*w*(1-(2*x/w)**2)
        p.block(x,y-.035*w,h/2,.056*w,.17*w,h,stone)
        p.block(x,y-.035*w,1.01*h,.06*w,.175*w,.03*h,'Shell limestone')
    return p


def ground_at(u,d):
    x=stadt.lens.x+u/stadt.lens.scale(d,stadt.ground(0.,d))
    return x,stadt.ground(x,d)


def tower(name,build,u,d,top,turn,haze,*sizes,clear=.3,flood=0.):
    """Stand a tower at u and d. Its tip reaches `top`, a fraction of the frame from above."""
    x,z=ground_at(u,d)
    h=stadt.lens.at(u,top,d)[1]-z
    stadt.put(build(h,*(s*h for s in sizes[:2]),*sizes[2:]),x,d,turn,name=name,haze=haze,clear=clear,flood=flood)


surface('Belfry glass','5a5560',.4,.2,glow=.9)
surface('Pyramid','c98166',.4,.3,('9b5644',(1.2,1.2,.5),.006),.5)
dark_fins=curtain('d9cfbf','efe7d8','263343','55708a',(.62,1.1),.24,.24,.17)
bronze_fins=curtain('b9a68c','d3c3aa','272b35','5b636f',(.6,1.1),.24,.24,.17)
lime=curtain('e2d6c0','f2eada','34424f','6f818e',(.6,.64),.22,.225,.2)
sand=curtain('dccbae','efe3cc','36424d','717f88',(.48,.56),.21,.225,.2)
blue=curtain('7e97ab','a9bfcd','34556f','7397ae',(.92,.78),.24,.24,.24)
cool=curtain('b9c4ca','d6dde0','415362','7b909d',(1.1,.5),.21,.24)
brown=curtain('8d8580','aaa39d','2f333b','626c75',(1.1,.52),.24,.24)
# A name must not begin with "Sky", which the model layers keep for the painted sky.
for job in [
        ('Commerzbank',commerzbank,-2.55,25.4,.353,-.82,.05),
        ('Main Tower',main_tower,.92,24.2,.391,.3,.05),
        ('Messeturm',messeturm,-7.8,44.,.371,.42,.15),
        ('Westendstraße 1',westend,-5.95,36.,.387,-.42,.12),
        ('Deutsche Bank',twins,-4.98,30.,.4245,.2,.11),
        ('Omniturm',omniturm,-.5,30.5,.391,.36,.1),
        ('Four • T1',four,2.42,27.,.373,-.36,.08,.17,.15,.05,dark_fins),
        ('Four • T2',four,3.14,31.,.4035,-.36,.13,.19,.17,-.05,bronze_fins),
        ('Trianon',trianon,-4.2,38.,.395,.3,.17),
        ('Taunusturm',plain_tower,-1.33,37.,.402,.4,.16,.17,.17,lime,'Shell limestone',.09),
        ('Opernturm',plain_tower,1.62,44.,.404,.4,.2,.2,.15,sand,'Shell limestone',0.,'Shell limestone'),
        ('Silberturm',silver_tower,-7.02,27.,.418,.34,.08),
        ('Taunusanlage • Skyper',skyper,-6.12,25.,.441,-.3,.07),
        ('Eurotower',plain_tower,-3.9,23.,.4435,.3,.05,.27,.2,brown,'Plant room'),
        ('Japan Center',japan_center,.03,22.4,.4585,.32,.05),
        ('Tower 185',tower185,-11.3,41.,.396,.35,.18),
        ('Grand Tower',grand_tower,-14.7,38.,.403,-.3,.17),
        ('ONE',lens_tower,-13.05,46.,.401,.3,.21),
        ('Marriott',plain_tower,-9.5,46.,.413,.42,.22,.24,.16,brown,'Plant room'),
        ('Pollux',plain_tower,-10.25,38.,.427,.3,.18,.25,.22,blue,'Aluminium'),
        ('Kastor',plain_tower,-8.98,36.,.4395,.3,.17,.3,.26,blue,'Aluminium'),
        ('City-Haus',plain_tower,-6.62,41.,.414,-.2,.2,.2,.26,cool,'Aluminium'),
        ('Gallileo',plain_tower,-7.95,28.,.4435,.3,.1,.27,.2,blue,'Aluminium',.12),
        ('Parktower',plain_tower,.22,42.,.428,.4,.21,.26,.22,lime,'Shell limestone',.1),
        ('Nextower',plain_tower,7.9,29.,.4365,.5,.13,.26,.2,blue,'Aluminium',.1),
        ('Jumeirah',plain_tower,8.75,31.,.4475,.5,.15,.3,.24,sand,'Shell limestone',.12),
        ('Westhafen Tower',westhafen_tower,-17.3,24.5,.4385,.2,.06),
        ('Europäische Zentralbank',european_central_bank,15.9,27.5,.4,-.12,.09),
        ('Europaturm',europaturm,6.15,84.,.396,0.,.34)]:
    tower(*job)


def stand(name,parts,u,d,turn=0.,haze=None,**options):
    x,_=ground_at(u,d)
    stadt.put(parts,x,d,turn,name=name,haze=stadt.air(d) if haze is None else haze,**options)


# Churches, halls and works between the towers, each in its own quarter.
stand('Großmarkthalle',market_hall(7.6),16.2,24.,-.08,.07)
stand('Alte Nikolaikirche',bd.church(6.3,1,wall='cream',trim='sandstone',roof='slate',cap='slate',head='needle',nave=.5,slim=.9),
      -.62,15.6,.5,.02,flood=.3)
stand('Paulskirche',paulskirche(4.3),1.,20.4,.1,.04)
stand('Leonhardskirche',bd.church(5.4,2,wall='sandstone',trim='stone',roof='slate',cap='slate',head='needle',nave=.8,slim=.85),
      -10.9,14.2,.9,.03,flood=.3)
stand('Liebfrauenkirche',bd.church(5.2,1,wall='sandstone',trim='stone',roof='slate',cap='slate',head='spire',nave=.7),
      5.55,23.5,.9,.06,flood=.2)
stand('Hauptbahnhof',bd.hall(7.8,8.,2.9,naves=3),-12.5,30.5,-.2,.09)
stand('Festhalle',bd.domed(4.3,5.,portico=False),-9.75,42.,.3,.17)
stand('IG-Farben-Haus',ig_farben(6.8),6.9,56.,.12,.24)
stand('Bundesbank',bd.skyscraper(2.3,5.6,1.1,style='slab'),8.9,78.,.2,.33)
for name,u,d,h,n,wall,head in [('Luther',10.2,55.,4.6,1,'cream','spire'),('Bornheim',12.2,43.,4.8,1,'sandstone','tiers'),
                               ('Bernhard',13.4,62.,4.6,2,'stone','pyramid'),('Ostend',18.1,34.,4.6,1,'brick','spire'),
                               ('Gallus',-16.3,50.,4.4,1,'brick','pyramid'),('Bockenheim',-12.,66.,4.4,1,'stone','spire'),
                               ('Westend',4.75,47.,4.6,2,'sandstone','spire')]:
    stand('Church • '+name,bd.church(h,n,wall=wall,roof='slate',cap='slate',head=head),u,d,.9,flood=.15)
for u,h,steam in ((-19.6,8.4,2.4),(-19.,7.6,0.)):
    stand('Heizkraftwerk',bd.chimney(h,steam=steam),u,28.,0.,.08)
for u,h in ((19.6,4.3),(20.7,3.9)):
    stand('Osthafen crane',bd.crane(h,'harbour'),u,27.,.25,.08)

group('12  •  Taunus')
# From Staufen and Altkönig in the west to the Winterstein, twenty kilometres away.
far_ridge=bd.hills('Taunus',[(-34,1.),(-28,1.35),(-23.5,1.),(-19,1.5),(-15,1.25),(-11.8,1.75),(-9.6,1.6),(-7.9,2.15),
                   (-6.9,2.02),(-5.2,2.5),(-3.9,2.42),(-1.2,1.75),(1.4,1.6),(4.2,1.28),(7.5,1.3),(11,1.02),(14.6,1.1),
                   (19,.74),(24,.6),(34,.36)],d=196.,foot=.4425,haze=.55,sky=.14,rugged=.34,seed=6,spread=3.6)
near_ridge=bd.hills('Vordertaunus',[(-34,.7),(-27,.5),(-21,.92),(-16.5,.6),(-12.6,1.),(-8.6,.72),(-4.4,1.02),(-1,.66),
                    (3,.74),(8.5,.44),(13,.52),(18,.3),(25,.26),(34,.2)],
                    d=168.,foot=.4432,haze=.42,sky=.06,seed=8,lights=90,spread=2.6)
for u,h in ((-5.5,.95),(-4.8,.7),(-5.05,.55)):
    x,d,z=far_ridge.crest(u)
    bd.put(bd.tv_tower(h,pods=1,wide=1.2),'Feldberg',x,d,z-.06,haze=.5,paint=True)
for i,u in enumerate((12.1,12.9,13.6,17.4,18.5,19.3)):
    x,d,z=far_ridge.crest(u)
    bd.put(bd.turbine(1.15,angle=.5+.7*i),'Wetterau turbine',x,d,z-.05,.2,haze=.48,paint=True)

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
    if w>2.2:
        lamp('Tavern lantern',xyz(*move(x,d,a,0,y-.315),grade+.628),6,.166,'ffbe6b')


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
        city_lamp(*crossing(u,side*1.047,2.393),1.221,power=15 if side<0 else 0,rot=bearing)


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
        if i%8==1:
            lamp('Bridge wash',xyz(*crossing(u,-.543,z-.276)),12,.341,'ffc790')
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
for x in (-2.12,.48):
    lamp('River saloon',xyz(*on_board(x,-.751,.723)),8,.187,'ffbd71')
    lamp('Sun deck',xyz(*on_board(x,-.017,1.438)),10,.223,'ffb154')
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
for d,lo,hi,h in [(14.7,-36,-5.877,2.541),(14.732,17.117,38,2.238),
                  (13.136,-5.191,3.836,2.413),(10.992,-20.1,-3.067,2.731),
                  (11.726,16.457,20.817,2.414)]:
    street(city if d>14 else east,lo,hi,d,h,2.513,1.021)
blocks=Random(951)


def district(x,d):
    # The old ramparts are a ring of gardens in front of the towers. Beyond them lie the
    # villas and palms of Westend on the left, and Nordend's long terraces on the right.
    ring=19.+.0125*(x-13.)**2
    if x<20 and abs(d-ring)<2.6 or abs(x-3.+.35*(d-46))<4. and 44<d<58:
        return 'park'
    if d<30:
        return blocks.choice(('quarter','quarter','quarter','old','square'))
    if x<-4 and d<66:
        return blocks.choice(('quarter','villas','quarter','villas','park'))
    if d<72:
        return blocks.choice(('quarter','quarter','quarter','quarter','villas','park'))
    return blocks.choice(('quarter','estate','villas','villas','quarter','park','industry'))


# The Wallanlagen. Old planes and chestnuts close the street view under the bank towers.
planes=Random(77)
for i in range(64):
    u=-12.4+16.2*(i+planes.random())/64
    x,_=ground_at(u,22.)
    d=22.2+.012*(x-13.)**2*.5+planes.uniform(-1.1,1.1)
    r=planes.uniform(.78,1.24)
    if stadt.plots.fits(x,d,.9,.9):
        stadt.reserve(x,d,1.1,1.1)
        stadt.tree(x,d,r,stadt.ground(x,d)+.95)
stadt.fill(kinds=district,roof=('mansard','gable','mansard','hip'),leafy=.9,lamps=3,lit=.33,
          walls=('f0dcb8','e6cba6','efe6d6','d9a07c','cdb79a','d8d3c8','c98f74'),
          roofs=('5d626f','a65a41','74504a','8c4c3a','6b6670','b06a4d'))
stadt.stats()

group('18  •  The south bank')
# The quay on this side lies low over the water. Behind it a broad meadow
# rises gently to the upper path and to the road along the museums.
surface('Uferwiese','93ab4e',.918,texture=('587a31',(.407,.583,.661),.131))
surface('Blumenwiese','a3b45a',.93,texture=('6b8b3b',(2.21,3.07,2.03),.118))
surface('Kiesweg','dcc59a',.87,texture=('bb9f72',(3.1,2.7,4.),.034))
surface('Museumsufer','b0a08f',.84,texture=('8f8176',(2.7,2.1,1.),.021))
surface('Rasen • trocken','b3b866',.93,texture=('8a9a48',(1.3,1.7,1.2),.08))
surface('Rasen • satt','7f9c44',.93,texture=('557a30',(1.1,1.4,1.2),.09))
surface('Gehwegplatten','cdbfa9',.8,texture=('a99a85',(2.3,3.9,2.),.015))
surface('Spielsand','ecd4a4',.94,texture=('cfb07c',(2.7,3.4,2.2),.06))


def widening(x):
    # Flare the walk and the flat part of the bank at the skew landing.
    t=min(1,max(0,(4.36-abs(x-32.32))/2.76))
    return 2.172*t*t*(3-2*t)


def lawn(x,d):
    t=min(1.,max(0,(bank(near_side,x)-d-3.083-widening(x))/18.))
    return south+.86*t*t*(3-2*t)


oben=south+.86


def terrace(i,j):
    x=i-46
    d=bank(near_side,x)+j-74
    return xyz(x,d,lawn(x,d))


grid_mesh('Bank',92,74,terrace,'Uferwiese')


def promenade(i,j):
    x=i*.5-56
    t=j*.5
    return xyz(x,bank(near_side,x)+v+L*t-widening(x)*(a+(b-a)*t),south+h)


for v,L,h,a,b,m in [(-2.577,2.499,.029,1,0,'Pale setts'),(-2.581,.144,.068,1,1,'Kerb'),
                    (-.361,.117,.044,0,0,'Kerb')]:
    grid_mesh('Road bed',224,2,promenade,m)


def ufer(x,s=0.):
    """A point s metres behind the edge of the quay."""
    return x,bank(near_side,x)-s


def kai(x):
    return atan2(bank(near_side,x+.4)-bank(near_side,x-.4),.8)


def markt(u,v=0.):
    """Along the road from left to right, v towards the river."""
    a=atan2(-.47-.008*u,1)
    return u-sin(a)*v,-71.4-.47*u-.004*u*u+cos(a)*v


def markt_rot(u):
    return atan2(-.47-.008*u,1)


def streifen(name,lo,hi,h,m,u0=-31,n=62,rows=1):
    grid_mesh(name,n,rows,lambda i,j:xyz(*markt(u0+i,lo+(hi-lo)*j/rows),oben+h),m)


streifen('Road bed',-3.75,4.05,.024,'Museumsufer',rows=2)
streifen('Ground cover • Gehweg',-5.1,-3.63,.036,'Gehwegplatten')
streifen('Ground cover • Gehweg',3.93,7.25,.036,'Kiesweg')
for v in (-3.75,3.93):
    streifen('Ground cover • Bordstein',v,v+.12,.049,'Kerb')
belegt=[]                                                # trodden or built ground: x, d, radius


def frei(x,d,r):
    return all(hypot(x-u,d-v)>r+s for u,v,s in belegt)


def kurve(points,n=9):
    """A smooth line through the given points."""
    ps=[points[0],*points,points[-1]]
    out=[]
    for p,q,r,s in zip(ps,ps[1:],ps[2:],ps[3:]):
        for k in range(n):
            t=k/n
            out.append(tuple(.5*(2*q[i]+(r[i]-p[i])*t+(2*p[i]-5*q[i]+4*r[i]-s[i])*t*t
                                 +(3*q[i]-p[i]-3*r[i]+s[i])*t**3) for i in (0,1)))
    return out+[points[-1]]


def weg(points,w,h,m='Kiesweg'):
    """A path over the grass, and its line for the walkers."""
    line=kurve(points)
    def rand(i,j):
        (x,d),(X,D)=line[max(0,i-1)],line[min(len(line)-1,i+1)]
        a=atan2(D-d,X-x)
        u,v=move(*line[i],a,0,(j-1)*.5*w*(1+.06*sin(i*.9+j)))
        return xyz(u,v,lawn(u,v)+h)
    grid_mesh('Ground cover • Weg',len(line)-1,2,rand,m)
    belegt.extend((x,d,.5*w) for x,d in line)
    return line


def insel(x,d,a0,b0,turn,k,h,m,name='Ground cover • Rasen'):
    """An irregular patch that follows the ground. Returns its outline."""
    ring=[]
    for i in range(34):
        t=i*tau/34
        r=1+.13*sin(3*t+k)+.09*sin(5*t+2.1*k)
        ring.append(move(x,d,turn,a0*r*cos(t),b0*r*sin(t)))
    def punkt(i,j):
        p=ring[-i%34]
        u,v=x+(p[0]-x)*(.02+.98*j/4),d+(p[1]-d)*(.02+.98*j/4)
        return xyz(u,v,lawn(u,v)+h)
    grid_mesh(name,34,4,punkt,m)
    return ring


# Dry and lush places keep the meadow from lying there in one flat green.
for k,(x,d,a0,b0,turn) in enumerate(((-17.5,-39.2,3.4,1.1,-.1),(-3.4,-58.6,3.6,1.7,-.4),(8.3,-41.6,2.6,1.,.1),(11.,-63.6,3.2,1.5,-.5),(17.6,-40.6,3.3,.9,.2),
                                     (-9.2,-44.4,2.3,1.1,.1),(1.2,-52.2,2.3,1.6,.3),(19.8,-55.,2.6,1.7,.2),(-20.6,-54.,2.8,1.3,-.2),(-8.6,-56.4,2.2,1.1,-.3),
                                     (22.6,-75.,3.4,2.1,.1),(15.8,-69.4,2.,1.3,-.5),(-1.,-45.6,2.,.8,-.1),(-12.4,-85.6,4.,1.4,.1),(29.,-48.6,3.,1.4,.2),(28.4,-63.4,3.2,1.8,-.2))):
    insel(x,d,a0,b0,turn,k,.004+.0011*(k%3),'Rasen • satt' if k%2 else 'Rasen • trocken')

# The middle path leads from the market to the water, on the line to the cathedral.
domweg=weg([markt(1.1,7.1),(4.9,-61.6),(5.6,-54.2),(3.7,-46.4),(3.1,-40.9),(3.9,-37.)],1.18,.031)
stegweg=weg([(5.62,-54.8),(9.2,-48.2),(15.4,-44.),(22.,-39.8),(28.6,-37.2),(31.4,-35.4)],.96,.026)
westweg=weg([markt(-15.2,7.1),(-12.4,-53.),(-13.8,-44.6),(-11.6,-38.4),(-10.9,-35.9)],.94,.028)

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
# Old planes have a short trunk and a broad crown.
wood=Random(1152)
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
                (-1.019,6.849,1.871,.972),(.334,8.716,2.017,1.041),
                (-2.147,9.562,2.761,1.076),(-4.073,9.447,3.408,1.11),
                (2.997,5.096,1.794,.873),(1.776,7.261,2.874,.912),
                (3.537,8.141,2.611,.928),(4.273,6.654,2.124,.861),
                (6.113,4.916,1.574,.968),(8.732,4.013,1.414,.853),
                (10.822,4.547,1.781,.841),(14.034,5.783,2.331,.939),
                (14.011,8.441,3.179,.938),(15.654,9.281,3.832,1.022),
                (14.931,11.711,4.344,1.072),(12.461,9.811,2.697,1.123),
                (6.673,9.876,1.893,.989),(2.817,12.829,3.292,1.081),
                (4.86,14.616,3.772,.976),(-.638,10.266,2.182,1.039)]:
    tree(x,d,grade,h,s,plant.random()<.26)
for start,stop in [(-44.766,-15.334),(15.316,44.513)]:
    x=start
    while x<stop:
        X,D,a=along(far_side,x,plant.uniform(.971,1.592))
        tree(X,D,grade,plant.uniform(1.717,2.771),plant.uniform(.892,1.187),plant.random()<.177)
        x+=plant.uniform(1.543,3.521)
for row in (12.223,):
    x=-43
    while x<43:
        x+=plant.uniform(1.132,2.891)
        d=row+plant.uniform(-1.091,1.322)
        if row<15 and -24<x<15 or row<19 and -22<x<4 or row<24 and 3<x<13:
            continue
        h=plant.uniform(1.931,3.083) if row<22 else plant.uniform(.861,1.571)
        tree(x,d,grade,h,plant.uniform(.815,1.249),plant.random()<.141)
leaves_flush()
group('20  •  Summer planting')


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


def parasol(u,v,r,cloth,glow):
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
    if glow:
        lamp('Café lights',xyz(x,d,z+.716),5,.143,'ffaf65')


for j,(u,d,r,cloth) in enumerate(tables):
    # One light serves each pair of tables.
    parasol(u,d,r,cloth,j in (1,4,7) or j>9 and j%2)
for x in (-30.722,-23.81,-20.644,-15.43,-1.828,4.681,11.94,13.667,19.726,21.811,26.378,30.44):
    u,d,a=along(far_side,x,.451)
    bench(u,d,grade,a)
    if abs(x)<18:
        # Put the planter on the outside of the bridge approach.
        city_planter(*move(u,d,a,-.831 if -3<x<0 else .831,0),grade,.641,.322,.184,'Red granite',a)

group('21  •  Mainkai')
people=Random(21259)
paths=[]
for i in range(57):
    x=-35.442+(i+people.uniform(.19,.854))*70/57
    if -.97<x<3.196:
        continue
    u,d,a=along(far_side,x,people.uniform(.801,.846))
    paths.append((u,d,grade,people.choice((1,1,2,2,3))))
for x,d,n in [(-1.166,4.364,3),(.569,5.231,1),(1.29,5.397,2),(3.121,3.673,2),
              (4.182,4.871,2),(4.113,7.873,2),(5.073,8.662,2),(2.642,8.737,3)]:
    paths.append((x,d,grade,n))
strollers('Riverside walkers',4813,paths,coats,.411)

# Lanterns on the riverside are tall, with a smaller pair beside
# the cathedral and in the narrow side streets behind the bridge.
for i in range(15):
    x=-34.632+68.822*i/14
    if -1.017<x<3.617:
        continue
    u,d,a=along(far_side,x,.224)
    twin=abs(x)<16
    city_lamp(u,d,grade,1.367,'double' if twin else 'classic',0 if twin or abs(x)>24 else 15,a)
    if twin:
        lamp('Promenade lamp',xyz(u,d,grade+1.12),18,.168,'ffc57f')
for x,d,power in [(-14.44,5.382,0),(-1.542,5.221,15),(1.911,5.122,0),(3.616,5.883,17),
                  (5.254,7.233,15),(6.138,8.886,0),(9.023,8.327,0),(13.796,6.736,14)]:
    city_lamp(x,d,grade,1.279,power=power)

group('22  •  Floodlit stone and glass')
for u,v,h,a,b,c,power,r,tint in [
        (-27,-16,6,-7,-2,21,41,1.193,'ffce8e'),(-23,-11,33,-7,-3,51,32,.975,'ffb962'),
        (-23,11,24,-7,2,43,47,1.697,'a9d3ff'),(-9,-26,7,-3,-7,26,34,1.177,'ffdd9e'),
        (7,-26,28,1,-7,49,49,1.171,'ffcf8e'),(17,-16,38,6,-5,54,27,1.113,'ffc27b'),
        (-17,-13,58,-6,-4,69,33,.92,'ffcb85'),(8,-18,62,2,-6,71,18,.934,'f1dabe'),(-6,-12,78,0,-1,85,22,1.031,'ffbf68'),
        (23,-28,3,21,-13,18,29,.795,'ffc079'),
        (42,-46,8,40,-26,23,66,.9,'ffcb8c'),
        (64,-31,4,61,-9,19,47,1.113,'ffd390')]:
    lamp('Cathedral light',xyz(*site(u,v,h)),power,r,tint,xyz(*site(a,b,c)))
for x,d,z,u,v,h,power,tint in [
        (-14.426,4.666,1.961,-12.611,5.934,4.484,17,'ffc475'),
        (-9.162,3.051,1.831,-9.016,5.483,4.397,27,'ffcd8c'),
        (-5.683,3.561,2.127,-5.536,5.114,4.324,21,'ffba67'),
        (-1.669,3.684,2.171,-3.266,4.978,4.482,18,'ffd197'),
        (9.058,3.617,1.971,9.323,5.391,3.863,21,'ffba6e'),
        (11.819,3.621,2.143,12.562,5.347,4.629,31,'ffbc6a')]:
    lamp('Frankfurt lights',xyz(x,d,z),power,1.234,tint,xyz(u,v,h))
for u in (pier_length,span-pier_length):
    for s in (-1,1):
        lamp('Eiserner Steg • pier wash',xyz(*crossing(u+1.518*s,-1.422,.311)),14,.697,
             'ffbc79',xyz(*crossing(u,-.091,1.436)))
# Recessed uplights trace the deck at night. A dimmer cool wash
# picks out the enamel of the excursion boat against the river.
for j in range(6):
    u=2.9+j*(span-5.8)/5
    lamp('Eiserner Steg • handrails',xyz(*crossing(u,-1.796,1.238)),13,.974,
         'ffe5a8',xyz(*crossing(u,-.711,height(u)+.124)))
lamp('Passenger vessel • bow',xyz(*on_board(5.027,-1.616,.933)),7,1.19,'cee1ff',
     xyz(*on_board(3.163,-.139,.723)))
lamp('Passenger vessel • canopy',xyz(*on_board(-.491,-2.615,3.922)),15,2.261,'afcaff',
     xyz(*on_board(-.411,-.319,1.581)))

# People, boats and furniture of the near bank are drawn in their own axes:
# u to the right or ahead, v to the far side, w up.
group('23  •  Leben am Museumsufer')
leute=Random(5906)
HAUT=['a36643','c1845a','ebad87','875644','dca07a']
HAAR=['49342a','322a23','c9a279','6b4a30','8f8a84','a8542f']
OBEN=['b05526','fff4da','456981','9c1323','efbb68','6fa3a8','e9e4da','d2603f','3e7d68','f0d9a8','7d5a8c','e58a9a','2f3f5e']
HOSEN=['293445','443b3a','4a595f','594236','c9bda4','5b7a94','e4dccb']
DECKEN=[('c8402f','f4e6cf'),('3f7f96','f2ead6'),('e9b44c','fff3da'),('6a8f4f','f4ecd2'),('b65a7a','f6e2d8'),('41547c','e8dfcf')]
# Legs, trunk and arms in units of the body's height, looking along u.
HALTUNG={
    'steht':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.04,.165,.47)]),
    'geht':([(0,.04,.48),(.13,.045,0)],(0,.46,.01,.81),[(0,.13,.79),(.1,.16,.49)]),
    'zeigt':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.17,.12,.6)]),
    'sitzt':([(0,.06,.06),(.24,.08,.2),(.41,.08,.02)],(0,.02,-.06,.39),[(-.05,.13,.37),(.14,.13,.17)]),
    'stuhl':([(0,.06,.27),(.25,.07,.27),(.26,.07,0)],(0,.25,-.03,.62),[(-.02,.13,.6),(.16,.12,.33)]),
    'kante':([(0,.06,.06),(.25,.07,.06),(.29,.07,-.19)],(0,.02,-.04,.39),[(-.04,.13,.37),(-.15,.16,.02)]),
    'liegt':([(0,.05,.05),(.46,.06,.04)],(0,.05,-.36,.07),[(-.33,.13,.07),(-.08,.18,.04)]),
    'rudert':([(0,.05,.05),(.32,.05,.1)],(-.02,0,-.1,.36),[(-.08,.12,.34),(.2,.1,.24)]),
    'paddelt':([(0,.05,.05),(.24,.05,.12)],(0,.02,.13,.36),[(.12,.12,.34),(.3,.17,.22)]),
    'rollt':([(0,.05,.45),(.07,.06,.22),(-.02,.07,.03)],(0,.43,.07,.76),[(.05,.12,.74),(.02,.32,.62)]),
    'radelt':([(-.13,.05,.53),(.07,.06,.4),(-.02,.06,.13)],(-.14,.5,.04,.83),[(.02,.13,.8),(.21,.12,.57)])}


class Teil(city_parts):
    """Local axes inside a shared set of parts."""
    def __init__(self,into,x=0.,d=0.,z=0.,a=0.,k=1.):
        super().__init__()
        self.into,self.o,self.k=into,(x,d,z),k
        self.c,self.s=cos(a)*k,sin(a)*k

    def at(self,u,v,w=0.):
        x,d,z=self.o
        p=x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w
        return self.into.at(*p) if isinstance(self.into,Teil) else p

    def add(self,vs,fs,m):
        x,d,z=self.o
        self.into.add([(x+self.c*u-self.s*v,d+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def person(f,u,v,w=0.,a=0.,haltung='steht',h=.425,oben=None,hose=None):
    g=Teil(f,u,v,w,a,h*leute.uniform(.93,1.07))
    bein,(x0,z0,x1,z1),(p,q)=HALTUNG[haltung]
    oben,hose,haut=oben or leute.choice(OBEN),hose or leute.choice(HOSEN),leute.choice(HAUT)
    for s in (-1,1):
        k=s if haltung=='geht' else 1
        for i,j in zip(bein,bein[1:]):
            g.tube((i[0]*k,i[1]*s,i[2]),(j[0]*k,j[1]*s,j[2]),.044,hose,n=4)
        g.tube((p[0],p[1]*s,p[2]),(q[0]*(-k if haltung=='geht' else 1),q[1]*s,q[2]),.03,haut,n=3)
    t=Vector((x1-x0,0,z1-z0)).normalized()
    e=Vector((x1,0,z1))
    g.tube((x0,0,z0),e,.1,oben,.122,n=6)
    g.tube(e+t*.01,e+t*.15,.06,haut,.075,n=5)
    g.tube(e+t*.125,e+t*.2,.084,leute.choice(HAAR),.05,n=5)


def kind(f,u,v,w=0.,a=0.,haltung='steht'):
    person(f,u,v,w,a,haltung,leute.uniform(.24,.31))


def bembel(f,u,v,w,k=1.):
    """The grey and blue stoneware jug for cider, with two ribbed glasses."""
    lathe(f,u,v,[(w,.018*k),(w+.02*k,.031*k),(w+.045*k,.026*k),(w+.066*k,.015*k),(w+.075*k,.017*k)],'9aa3ad',6)
    f.vertical(u,v,w+.026*k,w+.034*k,.0325*k,'35528a',n=6)
    for s in (-1,1):
        f.vertical(u+.05*k,v+.03*s*k,w,w+.032*k,.011*k,'e6c46a',.013*k,n=5)


def picknick(f,u,v,w=0.,a=0.,count=3,kinder=0,k=1.08):
    """People on a rug in the grass, most of them looking at the river."""
    g=Teil(f,u,v,w,a,k)
    m,s=leute.choice(DECKEN)
    g.block(0,0,.012,.64,.52,.036,m)
    for i in (-1,0,1):
        g.block(.19*i,0,.031,.05,.5,.008,s)
    for i,(x,y) in enumerate([(-.19,.02),(.17,.08),(0,-.2),(-.4,-.24),(.44,-.14)][:count]):
        haltung='liegt' if i==1 and leute.random()<.42 else 'sitzt'
        person(g,x,y,.03,pi/2-a+leute.uniform(-.9,.9),haltung)
    for i in range(kinder):
        kind(g,.52+.2*i,.12-.3*i,0,leute.uniform(0,tau),leute.choice(['sitzt','steht']))
    if leute.random()<.5:
        g.block(.02,.13,.065,.1,.07,.07,'a9743f')
    else:
        bembel(g,.0,.1,.035,1.1)
    if leute.random()<.55:                               # a lantern for the time after sunset
        g.vertical(.24,-.15,.03,.1,.02,'Lantern glass',.024,n=5)


def hund(f,u,v,w=0.,a=0.,m='8a5a34',k=.18):
    g=Teil(f,u,v,w,a,k)
    g.tube((-.4,0,.5),(.35,0,.56),.16,m,.18,n=6)
    for x in (-.32,.27):
        for y in (-.09,.09):
            g.tube((x,y,.48),(x+.02,y,0),.055,m,.04,n=3)
    g.tube((.34,0,.68),(.72,0,.76),.14,m,.07,n=5)
    g.tube((-.42,0,.6),(-.72,0,.86),.045,m,.02,n=3)


def schirm(f,u,v,w,r,h,m,s=None,n=8):
    f.vertical(u,v,w,w+h,.013,'e9e2d2',n=5)
    ring=[(u+r*cos(k*tau/n),v+r*sin(k*tau/n)) for k in range(n+1)]
    for k in range(n):
        p,q=ring[k],ring[k+1]
        c=m if k%2 else s or m
        f.face([(*p,w+h-.3*r),(*q,w+h-.3*r),(u,v,w+h+.02)],c)
        f.face([(*p,w+h-.3*r-.045),(*q,w+h-.3*r-.045),(*q,w+h-.3*r),(*p,w+h-.3*r)],c)


def biertisch(f,u,v,w,a,count=6,l=.92,krug=True):
    """A folding table with two benches."""
    g=Teil(f,u,v,w,a)
    g.block(0,0,.171,l,.2,.014,'d9953f')
    for s in (-1,1):
        g.block(0,.2*s,.1,l,.075,.012,'d9953f')
        for x in (-.36,.36):
            g.block(x*l,.2*s,.047,.018,.06,.094,'3b5a49')
            g.tube((x*l,.07*s,0),(x*l,-.05*s,.165),.008,'3b5a49',n=3)
    for k in range(count):
        s=1 if k%2 else -1
        person(g,(k//2-(max(1,count//2)-1)/2)*.27+leute.uniform(-.03,.03),.205*s,0,-s*pi/2+leute.uniform(-.25,.25),'stuhl')
    if krug:
        bembel(g,leute.uniform(-.2,.2),0,.178)


def bank_mit(f,u,v,w,a,count=2,l=.7):
    """A park bench looking along +u."""
    g=Teil(f,u,v,w,a)
    g.block(0,0,.093,.13,l,.018,'8a5a35')
    g.block(-.075,0,.175,.018,l,.075,'80502f')
    for s in (-1,1):
        g.block(-.02,.4*l*s,.042,.12,.024,.084,'Iron')
    for k in range(count):
        person(g,-.01,(k-(count-1)/2)*.22+.03,0,leute.uniform(-.3,.3),'stuhl')


def fahrrad(f,u,v,w,a,m,fahrer=True,korb=False):
    g=Teil(f,u,v,w,a,.37)
    for x in (-.3,.3):
        archivolt(g,x,-.01,.2,.15,.15,.034,.02,'2b2d33',9,0,tau)
    for p,q in [((-.3,0,.2),(-.04,0,.18)),((-.04,0,.18),(-.14,0,.5)),((-.04,0,.18),(.23,0,.47)),
                ((-.13,0,.45),(.23,0,.47)),((.3,0,.2),(.2,0,.57)),((.2,-.12,.57),(.2,.12,.57))]:
        g.tube(p,q,.02,m,n=4)
    g.block(-.15,0,.51,.13,.07,.03,'2b2d33')
    if korb:
        g.block(.32,0,.52,.2,.24,.17,'b98a52')
    if fahrer:
        person(f,u,v,w,a,'radelt')


def lichter(f,p,q,count,sag):
    """A string of bulbs that glow at night."""
    last=p
    for k in range(1,count+1):
        t=k/count
        now=tuple(i+(j-i)*t for i,j in zip(p,q))
        now=(*now[:2],now[2]-4*sag*t*(1-t))
        f.tube(last,now,.006,'Iron',n=3)
        if k<count:
            lathe(f,now[0],now[1],[(now[2]-.055,.011),(now[2]-.029,.029),(now[2]-.005,.011)],'Lantern glass',5)
        last=now


def laterne(x,d,z,h=1.42,power=0.,a=0.):
    """A six-sided lantern on a slender post, light enough to stand here in numbers."""
    b=city_parts()
    lathe(b,0,0,[(0,.055*h),(.06*h,.05*h),(.07*h,.03*h),(.2*h,.024*h),(.22*h,.016*h),(.77*h,.013*h),(.785*h,.045*h),(.8*h,.045*h)],'Iron',6)
    lathe(b,0,0,[(.795*h,.044*h),(.925*h,.076*h)],'opal',6)
    lathe(b,0,0,[(.92*h,.09*h),(.935*h,.088*h),(.975*h,.026*h),(1.*h,.01*h)],'Iron',6)
    b.draw('Museumsufer • Laterne',x,d,z,a)
    if power:
        lamp('Promenade lamp',xyz(x,d,z+.84*h),power,h*.123,'ffc57f')


def umriss(l,w,bow=.3,stern=.8,n=5):
    """Half breadths of a hull from the stern to the stem and back."""
    side=[(-.5*l,.5*w*stern),(-.36*l,.5*w)]
    side+=[((.5-bow+bow*k/n)*l,.5*w*(1-(k/n)**2.1)) for k in range(n)]
    return [(x,-y) for x,y in side]+[(.5*l,0)]+[(x,y) for x,y in side[::-1]]


def rumpf(f,l,w,rows,bow=.3,stern=.8,sheer=0.):
    """Shells stacked along the height: rows of (height and size pairs, colour)."""
    shape=umriss(l,w,bow,stern)
    for profile,m in rows:
        rings(f,[[(x*k,y*k,z+sheer*max(0,x/l+.1)**2*(z>.05)) for x,y in shape] for z,k in profile],m)


def kielwasser(f,l,w,reach,power=1.):
    """Broken white water: two arms from the bow, a wash behind the stern. The bow is at +u."""
    count=[0]
    def flocke(x,y,a,long,wide):
        count[0]+=1                                      # neighbours never share a level
        c,s,z=cos(a),sin(a),.012+.03*(count[0]*.618034%1)
        f.face([(x+i*c-j*s,y+i*s+j*c,z) for i,j in
                [(-.5*long,0),(-.05*long,-.5*wide),(.5*long,0),(.05*long,.5*wide)]],'Gischt')
    for s in (-1,1):
        n=round(17*power*reach**.5)
        for k in range(n):
            t=((k+leute.random())/n)**1.35
            x=.47*l-t*reach
            y=s*(.5*w*min(1,.25+5*t)+.34*t*reach+leute.uniform(-.05,.05)*(1+4*t))
            flocke(x,y,s*-.36+leute.uniform(-.12,.12),(.62-.34*t)*leute.uniform(.6,1.2)*w**.4,.1*(1-.62*t)*leute.uniform(.6,1.3))
    n=round(30*power*reach**.5)
    for k in range(n):
        t=((k+leute.random())/n)**1.2
        flocke(-.5*l-t*reach,leute.gauss(0,.2*w*(1+1.1*t)),leute.uniform(-.16,.16),
               (.66-.3*t)*leute.uniform(.5,1.2)*w**.4,(.13-.07*t)*leute.uniform(.6,1.4))

# Trees of the near bank: a spray of small leaves at the end of every branch,
# the light ones on top. The last tints are blossoms.
LAUB=['44702f','618f3c','83ad48','a7c559','c6d574','5f8745','86aa55','acc264','ccd483','3f6833','5e8b3f','86aa4a','a9c25d','4c7534','dadb8a',
      'd8432f','f0a03a','f8efd8','8a6fc0','e98aa6','f4cf4e']


def blatt(tone):
    """Leaves of the near trees let more of the low sun through."""
    m=foliage('Ufer • '+tone,tone)
    for node in m.node_tree.nodes:
        if node.type=='MIX_SHADER':
            node.inputs[0].default_value=.47
    return m


kronen=Batch([blatt(h) for h in LAUB])
geaest,holz=city_parts(),Random(8137)
LINDE,WEIDE,PAPPEL,PLATANE,AHORN,KASTANIE=(0,1,2,3),(5,6,7,8),(9,10,11,12),(6,3,4,14),(1,2,3,12),(13,1,2,3)
surface('Platanenrinde','b9ab8c',.82,texture=('7f7a5c',(2.1,2.3,1.2),.03))


def zweig(p,w,h,tint,n,size=.27):
    """Leaves round the end of a branch, each about size metres long with two small ones beside it."""
    for j in range(n):
        a,u=2.4*j+holz.uniform(-.4,.4),holz.uniform(-.9,1.)
        out,side=xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        end=p+out*w*sqrt(1-.8*u*u)*holz.uniform(.72,1.08)+up*h*u
        way=(out*.8+side*holz.uniform(-.7,.7)+up*holz.uniform(-.55,.45)).normalized()*size*holz.uniform(.75,1.2)
        shade=tint[1:] if u>.02 else tint[:2]
        base,t=end-way,way.cross(up).normalized()*size*holz.uniform(.2,.28)
        mid=base.lerp(end,.5)+up*.07*size
        kronen.face([base,mid-t,end,mid+t],holz.choice(shade))
        for s in (-1,1):
            q=p.lerp(end,holz.uniform(.45,1.1))
            e=q+(out*.3+side*.5*s+up*holz.uniform(-.3,.3)).normalized()*size*.72
            t=(e-q).cross(up).normalized()*size*.17
            m=q.lerp(e,.55)+up*.05*size
            kronen.face([q,m-t,e,m+t],holz.choice(shade))


def schatten(x,d,z,h,wide,low,high,count,tint,size):
    """Broad leaves in the shade of the crown close the gaps between the sprays."""
    for j in range(count):
        a,t=2.4*j,(j+.5)/count
        w=wide*h*sin(pi*(.16+.74*t))*holz.uniform(.2,1.)
        p=xyz(x+w*cos(a),d+w*sin(a),z+h*(low+(high-low)*t))
        out,side=xyz(cos(a),sin(a),0)*size,xyz(-sin(a),cos(a),holz.uniform(-.5,.5))*.72*size
        kronen.face([p-out,p-side+up*.4*size,p+out-up*.4*size,p+side+up*.4*size],holz.choice(tint[:2]))


def baum(x,d,h,tint=LINDE,wide=1.,ends=86,n=12,z=None,rinde='Bark',low=.3):
    """A broad crown of separate clouds on a forked trunk."""
    z=lawn(x,d) if z is None else z
    row=TreeSpan(x,d,z,kronen,geaest)
    geaest.tube((x,d,z-.05),(x,d,z+.42*h),.027*h,rinde,.017*h,7)
    for j in range(ends):
        t,a=(j+.5)/ends,2.4*j+holz.uniform(-.2,.2)
        w=wide*h*.35*sin(pi*(.2+.72*t))*(1. if j%3 else .5)*holz.uniform(.9,1.1)
        c=x+w*cos(a),d+w*sin(a),z+h*(low+.05+(.84-low)*t)
        if j%3==1:
            geaest.tube((x,d,z+(low+.04)*h),c,.012*h,rinde,.003*h,4)
        zweig(xyz(*c),.125*h*wide**.5,.1*h,tint,n,(.045*h+.09)*(58/ends)**.4)
    schatten(x,d,z,h,.27*wide,low+.06,.84,round(1.4*ends),tint,.052*h)
    row.finish()
    belegt.append((x,d,.35))


def platane(x,d,h=2.4,r=.95):
    """A pollarded plane: knotty arms on a stout trunk and a round, light head."""
    z=lawn(x,d)
    row=TreeSpan(x,d,z,kronen,geaest)
    geaest.tube((x,d,z-.05),(x,d,z+.5*h),.07,'Platanenrinde',.058,8)
    for k in range(7):
        a=k*tau/7+holz.uniform(-.3,.3)
        w=r*holz.uniform(.52,.7)
        p,q=(x+.45*w*cos(a),d+.45*w*sin(a),z+.575*h),(x+w*cos(a),d+w*sin(a),z+holz.uniform(.62,.68)*h)
        geaest.tube((x,d,z+.47*h),p,.045,'Platanenrinde',.036,5)
        geaest.tube(p,q,.036,'Platanenrinde',.031,5)
        geaest.tube(q,(q[0],q[1],q[2]+.055),.052,'Platanenrinde',.036,5)     # the knot left by the yearly cut
    for j in range(56):                                  # leaves on the dome, a few hanging at its rim
        a,t=2.4*j,(j+.5)/56
        w=r*sqrt(t)
        zweig(xyz(x+w*cos(a),d+w*sin(a),z+h*(.92-.27*t**1.3)),.24,.15,PLATANE,8,.17)
    schatten(x,d,z,h,.35,.63,.92,74,PLATANE,.17)
    row.finish()
    belegt.append((x,d,.3))


def pappel(x,d,h,ends=76,n=9):
    """A slender Lombardy poplar."""
    z=lawn(x,d)
    row=TreeSpan(x,d,z,kronen,geaest)
    geaest.tube((x,d,z-.05),(x,d,z+.7*h),.0135*h,'Bark',.004*h,5)
    for j in range(ends):
        t,a=(j+.5)/ends,2.4*j+holz.uniform(-.3,.3)
        w=h*(.022+.085*sin(pi*min(1.,.14+.88*t)))*(1. if j%3 else .3)
        zweig(xyz(x+w*cos(a),d+w*sin(a),z+h*(.05+.89*t)),h*.058*(1.15-.55*t),h*.05,PAPPEL,n,.25)
    schatten(x,d,z,h,.062,.08,.86,120,PAPPEL,.03*h)
    row.finish()
    belegt.append((x,d,.4))


def weide(x,d,h,lean=0.):
    """A weeping willow whose strands hang almost to the ground."""
    z=lawn(x,d)
    row=TreeSpan(x,d,z,kronen,geaest)
    X,D=x+lean*h*.5,d-.04*h
    geaest.tube((x,d,z-.15),(X,D,z+.5*h),.042*h,'Bark',.024*h,7)
    for j in range(30):
        a,w=2.4*j,h*.34*sqrt((j+.5)/30)
        c=X+w*cos(a),D+w*sin(a),z+h*(.92-.9*(w/h)**1.6)
        geaest.tube((X,D,z+.48*h),c,.013*h,'Bark',.004*h,4)
        zweig(xyz(*c),.12*h,.09*h,WEIDE,11,.24)
    for j in range(150):
        a,w=2.4*j+holz.uniform(-.2,.2),h*holz.uniform(.1,.47)
        w*=1+.2*sin(2*a+.8)+.12*sin(5*a)                 # an old, uneven crown
        q=xyz(X+w*cos(a),D+w*sin(a),z+h*(.95-1.05*(w/h)**1.6+.05*sin(3*a+1.)))
        out,side=xyz(cos(a),sin(a),0),xyz(-sin(a),cos(a),0)
        tint=holz.choice(WEIDE)
        for i in range(holz.randint(6,13)):
            e=q-up*.056*h+out*holz.uniform(-.006,.012)*h+side*holz.uniform(-.01,.01)*h
            for s in (-1,1):
                t=e+side*s*.02*h-up*.03*h
                kronen.face([q,q.lerp(t,.5)-out*.006*h-side*.003*h,t,q.lerp(t,.5)+out*.006*h+side*.003*h],tint if i%3 else holz.choice(WEIDE))
            q=e
    row.finish()
    belegt.append((x,d,.6))


def busch(x,d,r,tint=KASTANIE,bloom=None):
    """A round shrub, in flower if bloom names a tint."""
    z=lawn(x,d)
    row=TreeSpan(x,d,z,kronen,geaest)
    for j in range(9):
        a,w=2.4*j,r*.66*sqrt((j+.3)/9)
        zweig(xyz(x+w*cos(a),d+w*sin(a),z+r*(.72-.5*(w/r)**2)),.44*r,.42*r,tint,12,.17)
    if bloom:
        for j in range(round(60*r)):
            a,e=2.4*j,holz.uniform(.1,1.35)
            p=xyz(x+r*1.02*cos(a)*cos(e),d+r*1.02*sin(a)*cos(e),z+r*(.3+.86*sin(e)))
            s,t=xyz(.05,0,0),xyz(0,.02,.045)
            kronen.face([p-s,p-t,p+s,p+t],bloom)
    row.finish()
    belegt.append((x,d,r))


def blume(p,h,bloom):
    """A garden flower: three blades and two heads turned to the walk."""
    for k in range(3):
        a=holz.uniform(0,pi)
        s=xyz(cos(a),sin(a),0)
        tip=p+up*h*holz.uniform(.7,1.)+s*h*holz.uniform(-.4,.4)
        kronen.face([p-s*.016,p.lerp(tip,.55)+s*.03,tip,p.lerp(tip,.55)-s*.03],holz.choice((1,2,3,11)))
    for k in range(2):
        q=p+up*h*holz.uniform(.8,1.12)+xyz(holz.uniform(-.06,.06),holz.uniform(-.05,.05),0)
        s,t=xyz(holz.uniform(.032,.05),0,0),xyz(0,.022,holz.uniform(.034,.05))
        kronen.face([q-s,q-t,q+s,q+t],bloom)

group('24  •  Auf dem Main')
surface('Gischt','b3c4c8',.31,.04)
surface('Lackholz','9a5c33',.36,texture=('6f3d20',(.9,6.,3.),.008))
surface('Bootssteg','b99467',.8,texture=('8f6d48',(3.1,.8,1.),.01))
weiss,honig='f4efe2','honey'


def ruderboot(f,l,w,m,crew,oben,riemen=False,cox=False):
    """A racing shell. The crew look aft, each with two sculls or one long sweep."""
    rumpf(f,l,w,[([(-.02,.86),(.045,1.),(.07,.88)],m)],.43,.08)
    step=.38
    for k in range(crew):
        x=(k-(crew-1)/2)*step-(.12 if cox else 0)
        person(f,x,0,.035,pi,'rudert',.37,oben,'2a3350')
        for s in ((1 if k%2 else -1,) if riemen else (-1,1)):
            reach=.86 if riemen else .6
            f.tube((x-.1,.03*s,.17),(x+.07,reach*s,.035),.009,'e8dcc0',n=3)
            f.block(x+.085,(reach+.05)*s,.03,.06,.15,.012,'e4572e' if riemen else 'e9b53a')
    if cox:
        person(f,-(crew-1)/2*step-.52,0,.035,0,'sitzt',.31,'f2c14e')
    for x in (-.47*l,.45*l):                             # lights for the evening outing
        f.vertical(x,0,.05,.13,.022,'Lantern glass',n=5)


def drachenboot(f,l=4.5,w=.46):
    """Ten benches with twenty paddlers, a drummer in the bow and a helmsman."""
    rumpf(f,l,w,[([(-.05,.82),(.1,1.)],'b3261f'),([(.095,1.01),(.135,1.03)],'f0bc3a'),([(.13,.93),(.137,.9)],'7a4a26')],.2,.5,.2)
    for k in range(17):                                  # painted scales
        for s in (-1,1):
            f.block(-.36*l+.0405*k*l,s*(.492*w),.055,.07,.02,.045,'f0bc3a' if k%2 else '2f8f6a')
    hals=[(.44*l,0,.12),(.505*l,0,.24),(.52*l,0,.4),(.575*l,0,.5)]
    for p,q,r in zip(hals,hals[1:],(.085,.07,.062)):
        f.tube(p,q,r,'2f8f6a',r-.008,n=7)
    f.tube((.565*l,0,.5),(.625*l,0,.47),.08,'d8372b',.045,n=6)                  # head, jaw, horns and mane
    f.tube((.565*l,0,.43),(.615*l,0,.4),.045,'f0bc3a',.02,n=5)
    for s in (-1,1):
        f.tube((.558*l,.045*s,.55),(.52*l,.09*s,.68),.02,'f7edd2',.006,n=4)
        f.tube((.59*l,.05*s,.53),(.596*l,.075*s,.545),.022,'fff8e4',.014,n=5)
    for k in range(5):
        f.tube((.5*l-.012*k*l,0,.5-.085*k),(.475*l-.012*k*l,0,.56-.085*k),.03,'f0bc3a',.006,n=4)
    for p,q,r in (((-.47*l,0,.12),(-.53*l,0,.3),.06),((-.53*l,0,.3),(-.51*l,0,.46),.045),((-.51*l,0,.46),(-.55*l,0,.55),.03)):
        f.tube(p,q,r,'2f8f6a',r*.7,n=5)
    for k in range(10):
        x=.275*l-.0645*k*l
        f.block(x-.02,0,.15,.06,.84*w,.018,'e8dcc0')
        for s in (-1,1):
            person(f,x,.115*s,.11,0,'paddelt',.37,'fff1cf' if k%2 else 'f2c14e','2a3350')
            f.tube((x+.1,.18*s,.3),(x+.17,.31*s,.02),.009,'e8dcc0',n=3)
            f.block(x+.178,.325*s,.0,.03,.05,.09,'d8372b')
    lathe(f,.345*l,0,[(.13,.07),(.17,.085),(.25,.085),(.29,.07)],'c8302a',8)
    f.vertical(.345*l,0,.288,.296,.066,'fff1d8',n=8)
    person(f,.395*l,0,.16,pi,'sitzt',.37,'d8372b')
    person(f,-.425*l,0,.13,0,'steht',.4,'d8372b')
    f.tube((-.4*l,.06,.36),(-.6*l,.17,.0),.011,'e8dcc0',n=4)
    for x,z in ((.545*l,.36),(-.545*l,.42)):             # paper lanterns under head and tail
        lathe(f,x,0,[(z-.07,.02),(z-.045,.045),(z-.015,.045),(z+.01,.02)],'Lantern glass',6)


def frachtschiff(f,l=13.6,w=1.66):
    """An inland freighter with containers in its open hold. The bow is at +u."""
    rumpf(f,l,w,[([(-.14,.97),(.05,.99)],'7a2d26'),([(.045,.992),(.27,1.),(.37,1.004)],'20405f'),
                 ([(.36,1.008),(.41,1.01)],weiss),([(.405,.985),(.418,.975)],'8b5a47')],.1,.9,.36)
    f.block(.02*l,0,.5,.73*l,.82*w,.21,'c9c3b4')
    f.block(.02*l,0,.608,.72*l,.76*w,.008,'3d3a3a')
    farben=[('b8402f','2f6d9a'),('d98a2f','8c9aa0'),('3e7d68','c9c0ac')],[('2f6d9a','d9b23c'),(None,'b8402f'),('b8402f',None)]
    for j,layer in enumerate(farben):
        for i,pair in enumerate(layer):
            for s,m in zip((-1,1),pair):
                if m:
                    x,z=.02*l+3.08*(i-1),.6+.55*j
                    f.block(x,.305*s,z+.275,2.92,.575,.54,m)
                    for e in (-1,1):
                        f.block(x+1.47*e,.305*s,z+.275,.03,.59,.555,'4a4846')
                    f.block(x+.5*s,.305*s-.29,z+.33,.9,.012,.16,'f4efe2')
    f.block(-.425*l,0,.6,1.55,.86*w,.4,weiss)            # deck house and wheelhouse
    f.block(-.425*l,0,.81,1.66,.92*w,.03,'20405f')
    for s in (-1,1):
        for k in range(4):
            f.block(-.425*l-.54+.36*k,.43*w*s,.62,.17,.02,.14,honig if k!=1 else 'Pilot glass')
    f.block(-.405*l,0,.93,.72,.66*w,.22,weiss)
    f.block(-.405*l,0,1.11,.74,.68*w,.15,'Pilot glass')
    f.block(-.405*l,0,1.205,.9,.78*w,.05,weiss)
    f.vertical(-.405*l,0,1.22,1.7,.018,weiss,n=5)
    f.block(-.405*l,0,1.56,.03,.42,.04,'2b2d33')
    f.block(-.46*l,-.24,.89,.44,.21,.09,'c8302a')        # the skipper's car
    f.block(-.462*l,-.24,.965,.25,.19,.07,'2d3a48')
    f.vertical(-.492*l,0,.4,1.05,.014,weiss,n=4)
    f.vertical(.44*l,0,.4,1.12,.016,weiss,n=5)
    for x,z in ((.44*l,1.12),(-.405*l,1.7),(-.492*l,1.05)):
        f.vertical(x,0,z,z+.07,.032,'Lantern glass',n=6)
    for s,m in ((-1,'Signal green'),(1,'Signal red')):
        f.block(-.38*l,.36*w*s,1.1,.07,.05,.06,m)
    f.block(.415*l,0,.52,.24,.44,.14,'20405f')
    for x,y,t,m in ((.36*l,-.68,0,'d9612e'),(-.33*l,-.71,.2,'24466c')):
        person(f,x+.6,y+.06,.43,t,'steht',.39,m)


def imbissboot(f,l=4.7,w=1.24):
    """An old wooden boat with a galley. Its hatch and awning face the quay at -v."""
    rumpf(f,l,w,[([(-.1,.86),(.05,.93)],'2f5b4a'),([(.045,.935),(.17,.975)],'7c4527'),([(.165,.98),(.36,1.02)],'Lackholz'),
                 ([(.355,1.03),(.395,1.03)],'efe0bf'),([(.39,.96),(.4,.95)],'Bootssteg')],.34,.74,.3)
    f.block(-.25,.37,.76,2.3,.03,.72,'Lackholz')         # open galley with light inside
    f.block(-.25,.35,.8,2.2,.012,.56,honig)
    for x in (-1.4,.9):
        f.block(x,0,.76,.04,.76,.72,'Lackholz')
        f.block(x,0,.84,.055,.5,.28,'Pilot glass')
    f.block(-.25,-.38,.53,2.34,.04,.28,'Lackholz')
    f.block(-.25,-.45,.69,1.9,.2,.028,'efe0bf')
    f.block(-.25,0,1.135,2.62,1.02,.05,'2f5b4a')
    f.block(-.25,0,1.17,2.5,.92,.024,'efe0bf')
    for k in range(9):                                   # striped awning over the counter
        x=-1.5+.2778*k
        m='cf3b2e' if k%2 else 'fff1dc'
        f.face([(x,-.98,.94),(x+.2778,-.98,.94),(x+.2778,-.5,1.115),(x,-.5,1.115)],m)
        f.face([(x,-.98,.87),(x+.2778,-.98,.87),(x+.2778,-.98,.94),(x,-.98,.94)],m)
    for x in (-1.5,1.):
        f.tube((x,-.97,.94),(x,-.5,.78),.01,'efe0bf',n=3)
    person(f,-.75,.05,.4,-pi/2,'zeigt',.42,'fff8ea')
    person(f,.15,.08,.4,-pi/2,'zeigt',.41,'c8302a')
    for x,m in ((-1.,'c8302a'),(-.93,'e9b44c'),(.45,'f4ead6'),(.52,'f4ead6'),(-.3,'d98a4a')):
        f.vertical(x,-.46,.7,.76,.02,m,.016,n=5)
    for x,y,m in ((-.9,-.2,'b5643c'),(-.45,.1,'b5643c'),(.1,-.1,'b5643c'),(.55,.2,'b5643c')):     # flowers on the roof
        f.block(x,y,1.22,.34,.12,.08,m)
        for i in range(7):
            f.vertical(x-.14+.047*i,y+.03*(-1)**i,1.25,1.33,.03,['d8432f','6f9a48','f0b6c4'][i%3],.018,n=5)
    f.vertical(1.45,0,.42,2.05,.024,'Lackholz',.014,n=6)
    f.vertical(-1.98,0,.4,1.25,.018,'Lackholz',n=5)
    lichter(f,(1.45,0,1.98),(-.25,0,1.24),9,.05)
    lichter(f,(-.25,0,1.24),(-1.98,0,1.24),7,.06)
    lichter(f,(1.45,0,1.98),(2.22,0,.72),6,.03)
    for x,y,t in ((-1.72,-.22,.6),(-1.95,.24,-.5),(1.22,-.3,1.8),(1.72,.12,3.2)):
        person(f,x,y,.4,t,'steht')
    f.vertical(-1.68,.14,.4,.64,.012,'2b2d33',n=4)
    f.vertical(-1.68,.14,.635,.65,.12,'efe0bf',n=8)
    archivolt(f,1.05,-.4,.62,.085,.085,.035,.03,'Orange ring',10,0,tau)
    for x in (-1.3,-.2,1.):
        f.vertical(x,-.64,.08,.34,.045,'2b2d33',n=6)


def brett(f,u,v,a,m,haltung='steht',oben=None):
    """A paddle board and its rider."""
    g=Teil(f,u,v,0,a)
    rumpf(g,.78,.22,[([(-.01,.9),(.02,1.),(.034,.95)],m)],.4,.55)
    person(g,-.02,0,.034,0,haltung,.38,oben)
    g.tube((.12,-.1,.02),(.05,-.05,.38),.009,'2b2d33',n=3)


def kajak(f,u,v,a,m,l=1.2,oben=None):
    g=Teil(f,u,v,0,a)
    rumpf(g,l,.17,[([(-.02,.8),(.05,1.),(.08,.7)],m)],.5,.05)
    person(g,-.04,0,.02,0,'sitzt',.36,oben)
    g.tube((.12,-.34,.12),(.15,.34,.26),.009,'2b2d33',n=3)
    for y,z in ((-.36,.115),(.36,.265)):
        g.block(.135,y,z,.05,.12,.012,'f4ead6')


def gans(f,u,v,w=0.,a=0.,k=1.2,steht=True):
    """An Egyptian goose: buff, with a dark patch round the eye and a white wing."""
    g=Teil(f,u,v,w,a,k)
    z=.075 if steht else -.012
    g.tube((-.1,0,z+.05),(.07,0,z+.065),.05,'a98a66',.052,n=6)
    g.tube((-.09,0,z+.06),(-.17,0,z+.078),.035,'4a3a30',.01,n=4)
    g.block(-.02,0,z+.064,.09,.108,.03,weiss)
    g.tube((.07,0,z+.08),(.105,0,z+.19),.022,'c9b79a',.018,n=5)
    g.tube((.098,0,z+.2),(.137,0,z+.195),.024,'b39a78',.018,n=5)
    g.tube((.137,0,z+.193),(.168,0,z+.185),.011,'c98a7c',.007,n=3)
    g.tube((.11,-.022,z+.203),(.11,.022,z+.203),.012,'5a3526',n=4)
    if steht:
        for s in (-1,1):
            g.tube((.0,.025*s,z+.02),(.01,.03*s,0),.008,'d08a80',n=3)


wasser=city_parts()
f=Teil(wasser,-19.4,.5,0,pi+.035)                         # downstream, past the excursion boat
frachtschiff(f)
kielwasser(f,13.6,1.66,3.4,.8)
tricolour('German colours',*f.at(-.492*13.6,0,1.03),.4,['22232a','bc1c21','eeb936'],pi)
f=Teil(wasser,-.9,-11.4,0,.17,1.12)
drachenboot(f)
kielwasser(f,4.5,.46,2.7,.6)
f=Teil(wasser,-17.2,-16.4,0,pi+.13,1.2)
ruderboot(f,4.9,.2,'f7f1e2',8,'c8302a',True,True)
kielwasser(f,4.9,.2,2.4,.45)
f=Teil(wasser,-12.9,-18.1,0,pi+.05)                        # the coach follows with his launch
rumpf(f,1.7,.62,[([(-.08,.86),(.06,.97)],'2a2f38'),([(.05,.98),(.22,1.02)],weiss),([(.21,.92),(.216,.9)],'b9a27c')],.42,.86,.12)
f.block(.12,0,.3,.1,.36,.16,'cfe0e4')
f.block(-.78,0,.28,.16,.18,.22,'2b2d33')
person(f,-.22,0,.2,0,'zeigt',.39,'f2c14e')
f.vertical(-.6,0,.2,.62,.012,weiss,n=4)
f.vertical(-.6,0,.61,.67,.026,'Lantern glass',n=6)
kielwasser(f,1.7,.62,2.2,.6)
f=Teil(wasser,9.4,-18.4,0,.3,1.25)
ruderboot(f,2.9,.19,'f2c14e',2,'f4f1e6')
kielwasser(f,2.9,.19,1.6,.35)
for u,v,a,m,o in ((1.7,-.6,2.9,'e4572e','2f3f5e'),(3.1,-1.5,2.7,'f2c14e','c8302a')):
    kajak(wasser,u,v,a,m,oben=o)
for u,v,a,m,h,o in ((2.7,-23.7,.5,'39a0a6','steht','d8432f'),(4.4,-24.9,.8,'f4efe2','steht','2f3f5e'),(3.2,-26.6,.35,'f2913d','sitzt','f0d9a8'),(5.8,-26.4,1.1,'e58a9a','steht','fff4da')):
    brett(wasser,u,v,a,m,h,o)
for u,v,a in ((-5.4,-29.6,.6),(-4.8,-30.2,.9),(-4.3,-29.3,.4),(12.4,-29.1,2.6),(12.9,-29.7,2.2)):
    gans(wasser,u,v,0,a,1.25,False)

# The boat that cooks lies at the near quay, with a queue under its lights.
xi=-9.7
f=Teil(wasser,*ufer(xi,-1.24),0,kai(xi),1.14)
imbissboot(f)
belegt.append((*ufer(xi,1.),2.4))
q=Teil(wasser,*ufer(xi),south+.029,kai(xi))
for k,(u,v) in enumerate(((-.55,-.3),(-.2,-.42),(.14,-.36),(.45,-.5),(.78,-.44),(1.1,-.56),(1.44,-.5),(1.75,-.62),(2.1,-.6),(2.42,-.72))):
    (kind if k in (4,8) else person)(q,u,v,0,pi/2 if k<1 else pi-.1+leute.uniform(-.3,.3))
for u in (-1.75,-2.75):                                  # high tables beside the queue
    q.vertical(u,-.72,0,.25,.014,'2b2d33',n=5)
    q.vertical(u,-.72,.245,.262,.13,'efe0bf',n=9)
    bembel(q,u,-.72,.262)
    for t in (.4,2.3,4.4):
        person(q,u+.27*cos(t),-.72+.27*sin(t),0,t+pi,'zeigt')
for u,b in ((1.95,2.9),(-1.95,-3.1)):                    # mooring lines
    wasser.tube(f.at(u,-.3,.42),(*ufer(xi+b,.1),south+.12),.012,'d8cbb0',n=4)

# The rowing club's landing stage, with shells on trestles and skiffs for its guests.
xr=18.9
s0=Teil(wasser,*ufer(xr,-3.25),0,kai(xr)-.03)
for x in (-2.4,0,2.4):
    s0.block(x,0,.02,.5,1.12,.22,'3f4a50')
s0.block(0,0,.16,6.1,1.26,.07,'Bootssteg')
for x,y,l,m in ((-.6,.36,3.6,'c8302a'),(-.9,.02,3.,'f2c14e'),(1.9,.3,2.2,'2f6d9a')):
    for e in (-.3,.3):
        s0.block(x+e*l,y,.27,.03,.24,.15,'8a5a35')
    t=Teil(s0,x,y,.35)
    rumpf(t,l,.18,[([(-.01,.88),(.03,1.),(.09,.6)],m)],.43,.08)
for k in range(7):                                       # oars laid out in a fan
    x=-2.75+.12*k
    s0.tube((x,-.5,.205),(x+.16,.16,.205),.009,'e8dcc0',n=3)
    s0.block(x+.172,.21,.205,.06,.12,.014,'e4572e')
for x,y,t,p in ((-1.7,-.38,.6,'steht'),(-1.35,-.3,2.9,'zeigt'),(.35,-.3,.4,'geht'),(.75,-.36,.4,'geht'),(1.35,-.42,1.4,'steht'),(2.6,-.2,2.6,'steht')):
    person(s0,x,y,.195,t,p,oben='c8302a' if x<1 else None,hose='2a3350' if x<1 else None)
s0.vertical(2.9,.5,.19,1.75,.02,weiss,n=5)
s0.add([(2.9,.5,1.72),(2.9,.5,1.42),(2.28,.46,1.57)],[(0,1,2),(0,2,1)],'c8302a')
ruderboot(Teil(s0,-.5,1.02,0,.0),3.2,.19,'f7f1e2',2,'c8302a')
for k,m in enumerate(('2f6d9a','f2c14e','3e7d68','c8402f')):
    t=Teil(s0,3.45+.02*k,-1.1+.68*k,0,.28+.05*k)
    rumpf(t,1.5,.5,[([(-.07,.84),(.07,.95),(.17,1.)],m),([(.165,1.02),(.195,1.02)],'efe0bf'),([(.1,.86),(.105,.85)],'Bootssteg')],.4,.7,.12)
    t.block(-.1,0,.16,.12,.44,.02,'Bootssteg')
    t.block(.28,0,.16,.12,.34,.02,'Bootssteg')
p0,p1=ufer(xr+1.6,.12),s0.at(.95,-.56)
t=Teil(wasser,*p0,0,atan2(p1[1]-p0[1],p1[0]-p0[0]))
L=hypot(p1[0]-p0[0],p1[1]-p0[1])
z0,z1=south+.03,.235
t.add([(0,-.27,z0),(0,.27,z0),(L,.27,z1),(L,-.27,z1),(0,-.27,z0-.04),(0,.27,z0-.04),(L,.27,z1-.04),(L,-.27,z1-.04)],
      [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(3,7,6,2)],'Bootssteg')
for e in (-1,1):
    t.tube((0,.27*e,z0+.2),(L,.27*e,z1+.2),.012,weiss,n=4)
    for k in range(6):
        t.tube((L*k/5,.27*e,z0+(z1-z0)*k/5),(L*k/5,.27*e,z0+.2+(z1-z0)*k/5),.01,weiss,n=3)
person(t,.5*L,.02,.5*(z0+z1),0,'geht',oben='c8302a')
wasser.draw('Main • Boote und Stege',0,0,0)
lamp('Imbissboot',xyz(*Teil(None,*ufer(xi,-1.24),0,kai(xi),1.14).at(-.3,-.8,.84)),9.,.2,'ffbe78')
lamp('Bootssteg',xyz(*s0.at(1.2,-.1,1.5)),12.,.3,'ffcf98')

# The flea market fills the road along the museums. Awnings stand on the river
# side, open tables and rugs in front of them, so that the crowd stays in view.
group('25  •  Flohmarkt am Museumsufer')
troedel=Random(4417)
BUNT=['b8402f','d98a2f','2f6d9a','3e7d68','e9c46a','8a5a34','c9b79a','5a4636','a83e62','efe4cc','6fa3a8','4a4f5c','c98a7c','7d5a8c']
PLANEN=[('c8402f','fff1dc'),('2f7a5c','fff1dc'),('2f6d9a','f7efe0'),('efb23e','fff6e2'),('f4ead6','e2d2b4'),('d9732e','fff1dc'),('8a3350','f6e2d8')]


def ware(f,u,v,w,l,b,n):
    """Bric-a-brac: books, crockery, frames, boxes of records, lamps and toys."""
    for k in range(n):
        x,y=u+l*((k+.5)/n-.5)+troedel.uniform(-.02,.02),v+troedel.uniform(-.5,.5)*b
        m,s=troedel.choice(BUNT),troedel.random()
        if s<.42:
            h=troedel.uniform(.025,.09)
            f.block(x,y,w+.5*h,troedel.uniform(.05,.12),troedel.uniform(.05,.11),h,m)
        elif s<.62:
            r=troedel.uniform(.022,.042)
            lathe(f,x,y,[(w,r*.6),(w+r*1.3,r),(w+r*2.6,r*.45),(w+r*3.1,r*.62)],m,6)
        elif s<.76:                                      # table lamp with a glowing shade
            f.vertical(x,y,w,w+.1,.012,'8a6a3c',n=4)
            f.vertical(x,y,w+.085,w+.165,.06,'Lantern glass' if troedel.random()<.5 else m,.03,n=7)
        elif s<.88:                                      # framed picture on its edge
            f.block(x,y,w+.085,.13,.02,.17,'a9803c')
            f.block(x,y-.013,w+.085,.1,.006,.135,m)
        else:
            for i in range(4):
                f.block(x-.045+.03*i,y,w+.045,.022,.1,.09-.012*(i%2),troedel.choice(BUNT))


def plane_stand(f,u,l=1.18):
    """A stall under a striped cloth, open towards the road at -v."""
    g=Teil(f,*markt(u,3.15),oben+.026,markt_rot(u)+troedel.uniform(-.04,.04))
    m,s=troedel.choice(PLANEN)
    for x in (-.5,.5):
        g.tube((x*l,-.42,0),(x*l,-.42,.52),.011,'8f979c',n=4)
        g.tube((x*l,.34,0),(x*l,.34,.66),.011,'8f979c',n=4)
    n=8
    for k in range(n):
        x,X=(-.54+1.08*k/n)*l,(-.54+1.08*(k+1)/n)*l
        c=s if k%2 else m
        g.face([(x,-.56,.5),(X,-.56,.5),(X,.36,.68),(x,.36,.68)],c)
        g.face([(x,-.56,.44),(X,-.56,.44),(X,-.56,.5),(x,-.56,.5)],c)
        g.face([(x,.36,.2),(x,.36,.68),(X,.36,.68),(X,.36,.2)],s)
    tuch=troedel.choice(['f4ead6','8a3350','35528a','3e6a54','c9b79a'])
    g.block(0,-.2,.09,.96*l,.36,.18,tuch)
    ware(g,0,-.2,.18,.9*l,.24,8)
    g.block(0,-.12,.53,.62*l,.03,.02,'Lantern glass')
    person(g,troedel.uniform(-.3,.3)*l,.13,0,-pi/2,'zeigt')


def tisch(f,u,v,l=1.05,back=1):
    """An open table with a cloth to the ground."""
    g=Teil(f,*markt(u,v),oben+.026,markt_rot(u)+troedel.uniform(-.08,.08))
    g.block(0,0,.088,l,.36,.176,troedel.choice(['f4ead6','8a3350','35528a','3e6a54','c9b79a','b8402f','e2c27c']))
    ware(g,0,0,.176,.92*l,.26,9)
    for k in range(troedel.choice([1,1,2])):
        person(g,troedel.uniform(-.35,.35)*l,.34*back,0,-back*pi/2,troedel.choice(['zeigt','stuhl','steht']))


def teppich(f,u,v,l=1.1):
    """A rug on the asphalt with things for sale."""
    g=Teil(f,*markt(u,v),oben+.026,markt_rot(u)+troedel.uniform(-.12,.12))
    m,s=troedel.choice([('8a3350','e2c27c'),('35528a','f4ead6'),('a83e2a','2f3f5e'),('3e6a54','efe4cc')])
    g.block(0,0,.004,l,.62,.012,m)
    g.block(0,0,.0115,l-.12,.5,.007,s)
    g.block(0,0,.0165,l-.18,.44,.007,m)
    ware(g,0,.02,.02,.84*l,.36,7)
    if troedel.random()<.8:
        kind(g,-.62*l,.1,0,.2,'sitzt')
        person(g,.05,.46,0,-pi/2,'sitzt')


def zelt(f,u,v,m):
    """A folding tent with a pointed roof over a table."""
    g=Teil(f,*markt(u,v),oben+.026,markt_rot(u))
    for x in (-.5,.5):
        for y in (-.4,.4):
            g.tube((x,y,0),(x,y,.6),.011,'8f979c',n=4)
    rings(g,[[(x*k,y*k,z) for x,y in ((-.56,-.46),(.56,-.46),(.56,.46),(-.56,.46))] for z,k in ((.54,1.),(.62,1.),(.86,.06))],m)


def staender(f,u,v):
    """A rail of second-hand clothes."""
    g=Teil(f,*markt(u,v),oben+.026,markt_rot(u)+troedel.uniform(-.5,.5))
    for x in (-.32,.32):
        g.tube((x,0,0),(x,0,.42),.01,'8f979c',n=4)
        g.block(x,0,.012,.02,.24,.018,'8f979c')
    g.tube((-.32,0,.42),(.32,0,.42),.01,'8f979c',n=4)
    for k in range(11):
        g.block(-.28+.056*k,0,.31-.012*(k%3),.032,.17,.2,troedel.choice(OBEN))


f=city_parts()
u=-14.6
k=0
while u<24:
    if abs(u-1.1)>.95:                                   # the middle path starts between two stalls
        plane_stand(f,u)
    u+=1.31+(.42 if k%4==3 else 0)
    k+=1
for k,u in enumerate((-13.3,-11.8,-10.4,-8.9,-7.5,-6.,-4.7,-3.2,-1.8,-.4,1.1,2.5,3.9,5.3,6.8,8.2,9.6,11.1,12.5,13.9,15.4,16.8,18.3,19.8,21.4)):
    if k%4==2:
        teppich(f,u,.45)
    elif k%7==5:
        staender(f,u,.4)
        staender(f,u+.55,.75)
    else:
        tisch(f,u,.4)
    if k%3==1:
        schirm(f,*markt(u,.55),oben+.02,.62,.74,*PLANEN[(3*k)%7])
    elif k%8==3:
        zelt(f,u,.55,PLANEN[(k//3)%7][0])
for k,u in enumerate((-11.4,-10.,-8.5,-7.1,-5.6,-4.2,-2.8,-1.3,.1,1.6,3.,4.5,5.9,7.4,8.8,10.3,11.7,13.2,14.6,16.1,17.5,19.)):
    if k%3==1:
        teppich(f,u,-2.85)
    elif k%6==2:
        staender(f,u,-3.)
    else:
        tisch(f,u,-2.85,back=-1)
    if k%4==3:
        schirm(f,*markt(u,-2.95),oben+.02,.6,.72,*PLANEN[(2*k+1)%7])
    elif k%7==4:
        zelt(f,u,-2.95,PLANEN[(k//2)%7][0])
for u,v,a,m in ((-7.9,-1.7,.3,'8a5a34'),(4.6,1.9,2.6,'5a4636')):                        # old armchairs and a cabinet
    g=Teil(f,*markt(u,v),oben+.026,a)
    g.block(0,0,.07,.3,.28,.12,m)
    g.block(-.12,0,.18,.07,.28,.18,m)
    for s in (-1,1):
        g.block(.02,.13*s,.15,.26,.05,.08,m)
# The crowd: a dense stream in both lanes, thinner towards the ends.
for k in range(230):
    u=troedel.gauss(2.5,9.)
    if not -15<u<23:
        continue
    lane=troedel.random()<.6
    v=troedel.uniform(1.05,2.35) if lane else troedel.uniform(-2.2,-.45)
    x,d=markt(u,v)
    a=markt_rot(u)+(0 if troedel.random()<.5 else pi)+troedel.uniform(-.3,.3)
    if troedel.random()<.42:                             # some stop at a table
        a=markt_rot(u)+(pi/2 if (v>1.65 if lane else v>-1.3) else -pi/2)
        person(f,x,d,oben+.026,a,'zeigt')
    else:
        person(f,x,d,oben+.026,a,'geht')
        if troedel.random()<.4:
            (kind if troedel.random()<.4 else person)(f,x+.02,d+.2,oben+.026,a+.1,'geht')
for u,v,m,b in ((-12.2,-2.,'3f7f96',False),(-3.6,-1.5,'c8402f',True),(9.4,-1.8,'2b2d33',True)):       # bicycles pushed or parked
    fahrrad(f,*markt(u,v),oben+.026,markt_rot(u)+.1,m,False,b)
for u,v,a,m in ((-5.1,1.6,.4,'2f2a28'),(6.2,-1.9,2.8,'d8c3a0')):
    hund(f,*markt(u,v),oben+.026,markt_rot(u)+a,m,.2)
# Bulbs on poles between the awnings and the open tables.
masten=[(u,1.05+.9*(-1)**k) for k,u in enumerate((-13.8,-9.4,-4.9,-.6,3.7,8.1,12.6,17.))]
for u,v in masten:
    f.vertical(*markt(u,v),oben+.02,oben+1.36,.018,'Iron',n=5)
for (u,v),(U,V) in zip(masten,masten[1:]):
    lichter(f,(*markt(u,v),oben+1.34),(*markt(U,V),oben+1.34),15,.09)
f.draw('Museumsufer • Flohmarkt',0,0,0)
for k,u in enumerate((-11.6,-7.6,-3.6,.4,4.4,8.4,12.4,16.4)):
    lamp('Flohmarkt',xyz(*markt(u,1.3 if k%2 else -.7),oben+1.35),44.,.34,'ffc284')
for k in range(24):                                      # the row of pollarded planes on the upper path
    u=-26.4+2.36*k
    if abs(u-1.1)>1.2:
        platane(*markt(u,5.75),holz.uniform(2.34,2.6),holz.uniform(.9,1.02))

# One of the museums: a pale villa of about 1800 in its small park.
group('26  •  Die Villa am Museumsufer')
surface('Villenputz','f5ead2',.8,texture=('efe2c8',(1.1,1.2,1.3),.004))
surface('Schiefer','6b7480',.55,.08,('4d5663',(5.,6.4,7.),.02))
surface('Hecke','56793a',.93,texture=('33541f',(9.,8.,8.),.05))
surface('Parkkies','e3d2ae',.88,texture=('c6ae82',(3.4,3.1,4.),.03))
vx,vd,vr=-16.1,-74.,-.27
city_house(vx,vd,oben-.02,5.3,4.3,2.62,'Villenputz','mansard',vr,floors=2,bays=5,roof_mat='Schiefer',
           roof_h=1.28,trim_mat='Pale cornice',dormers=3,chimney=2,detail=2,seed=133)
f=city_parts()
g=Teil(f,vx,vd,oben,vr)
for z,w,d in ((.05,1.9,.5),(.13,1.6,.36),(.21,1.3,.22)):                           # steps, pediment and a balcony on columns
    g.block(0,-2.15-.5*d,z,w,d,.09,'Pale cornice')
for x in (-.62,-.22,.22,.62):
    lathe(g,x,-2.36,[(.25,.062),(.3,.05),(1.22,.043),(1.27,.065)],'Pale cornice',8)
g.block(0,-2.32,1.31,1.56,.42,.08,'Pale cornice')
for k in range(12):
    g.vertical(-.71+.129*k,-2.5,1.35,1.55,.013,'Iron',n=4)
g.block(0,-2.5,1.565,1.5,.03,.03,'Iron')
polygon(g,[(-1.3,2.62),(1.3,2.62),(0,3.12)],-2.24,.16,'Villenputz')
for s in (-1,1):
    polygon(g,[(0,3.1),(1.42*s,2.56),(1.42*s,2.63),(0,3.18)][::s],-2.3,.24,'Pale cornice')
g.block(0,-2.255,2.78,.26,.03,.2,'d9b45a')
for s in (-1,1):
    g.block(1.02*s,-2.18,1.05,.09,.09,.17,'Lantern glass')
    lathe(g,2.2*s,-2.62,[(0,.14),(.03,.16),(.1,.09),(.2,.17),(.23,.18)],'d8c9ab',8)
f.draw('Museumsufer • Villa',0,0,0)
belegt.append((vx,vd,3.6))


def garten(u,v):
    """The garden in front of the villa, in the villa's own axes."""
    return Teil(None,vx,vd,oben,vr).at(u,v)[:2]


def rundeck(l,b,r,u=0.,v=0.,n=5):
    """A rectangle with round corners, anticlockwise, in the villa's axes."""
    return [garten(u+s*(l/2-r)+r*cos(w),v+e*(b/2-r)+r*sin(w)) for s,e,w0 in ((1,-1,-pi/2),(1,1,0),(-1,1,pi/2),(-1,-1,pi))
            for w in (w0+pi/2*k/n for k in range(n+1))]


# A gravel court before the steps and, beside it, a garden of four lawns
# edged with box. Its round bed holds a fountain.
px,pv=8.1,-1.75
f=city_parts()
f.face([(*p,oben+.018) for p in rundeck(7.4,5.4,2.2,0,-4.)],'Parkkies')
f.face([(*p,oben+.0205) for p in rundeck(7.6,5.5,.5,px,pv)],'Parkkies')
f.face([(*garten(u,v),oben+.0155) for u,v in ((2.9,-3.1),(4.9,-3.1),(4.9,-1.7),(2.9,-1.7))],'Parkkies')
for s in (-1,1):
    for e in (-1,1):
        f.face([(*p,oben+.031) for p in rundeck(2.75,1.75,.12,px+1.95*s,pv+1.4*e,2)],'Rasen • satt' if s*e>0 else 'Blumenwiese')
kx,kd=garten(px,pv)
lathe(f,kx,kd,[(oben-.05,1.16),(oben+.043,1.15)],'Parkkies',30)
lathe(f,kx,kd,[(oben+.01,.98),(oben+.062,.96)],'7d5a3c',24)
tx,tv=12.9,-.75
lathe(f,*garten(tx,tv),[(oben-.05,1.9),(oben+.026,1.89)],'Kiesweg',30)
f.draw('Ground cover • Villengarten',0,0,0)
f=city_parts()
lathe(f,kx,kd,[(oben+.05,.56),(oben+.2,.55),(oben+.24,.6),(oben+.26,.6)],'d8c9ab',18)
lathe(f,kx,kd,[(oben+.255,.52),(oben+.264,.51)],'8fb7c0',18)
lathe(f,kx,kd,[(oben+.2,.1),(oben+.5,.06),(oben+.56,.3),(oben+.61,.32),(oben+.62,.05),(oben+.8,.04),(oben+.84,.09),(oben+.9,.02)],'d8c9ab',12)


def hecke(points,h=.2,w=.15):
    for p,q in zip(points,points[1:]):
        L,a=hypot(q[0]-p[0],q[1]-p[1]),atan2(q[1]-p[1],q[0]-p[0])
        Teil(f,(p[0]+q[0])/2,(p[1]+q[1])/2,oben,a).block(0,0,.5*h,L-.02,w,h,'Hecke')


for s in (-1,1):
    for e in (-1,1):                                     # box round the four lawns, open towards the fountain
        u,v=px+1.95*s,pv+1.4*e
        hecke([garten(u-1.33*s,v+.83*e),garten(u+1.33*s,v+.83*e)])
        hecke([garten(u+1.33*s,v+.72*e),garten(u+1.33*s,v-.72*e)])
        lathe(f,*garten(u+1.3*s,v-.83*e),[(oben,.14),(oben+.3,.19),(oben+.45,.12),(oben+.5,.03)],'Hecke',9)
        lathe(f,*garten(u-.95*s,v+.4*e),[(oben,.2),(oben+.1,.26),(oben+.8,.03)],'Hecke',9)
for u,v in ((-3.2,-2.3),(3.3,-2.2),(-3.1,-5.9),(3.1,-5.9)):
    lathe(f,*garten(u,v),[(oben,.17),(oben+.24,.2),(oben+.27,.24),(oben+.3,.24)],'b5643c',10)              # laurels in tubs
    lathe(f,*garten(u,v),[(oben+.28,.03),(oben+.6,.03)],'5a3b28',5)
    lathe(f,*garten(u,v),[(oben+.55,.05),(oben+.62,.25),(oben+.78,.3),(oben+.95,.22),(oben+1.02,.05)],'Hecke',9)
for u,v,a,n in ((px,pv+2.3,-pi/2,2),(px-3.4,pv,0.,1),(px,pv-2.3,pi/2,2)):
    bank_mit(f,*garten(u,v),oben+.02,vr+a,n)
for u,v,a in ((1.6,-3.1,2.2),(1.9,-3.3,2.4),(.2,-3.6,1.4),(-1.5,-4.5,.3),(px+1.,pv-.1,-2.),(px-.9,pv+.25,.2),(px-1.1,pv+.4,.2),(px+.2,pv-1.2,1.4)):
    person(f,*garten(u,v),oben+.02,a,'geht')
for k,(u,v) in enumerate(((-1.15,.35),(-.35,-.6),(.55,.5),(1.1,-.55),(-.95,-1.1),(.2,1.25))):          # the garden café
    X,D=garten(tx+u,tv+v)
    f.vertical(X,D,oben,oben+.17,.016,'Iron',n=5)
    f.vertical(X,D,oben+.166,oben+.182,.15,'f7efdc',n=9)
    bembel(f,X,D,oben+.182,.8)
    for i in range((3,2,4,3,2,3)[k]):
        w=.4+i*pi/2+k
        g=Teil(f,X+.27*cos(w),D+.27*sin(w),oben+.02,w+pi)
        g.block(0,0,.1,.11,.12,.014,'3e6a54')
        g.block(-.062,0,.18,.012,.12,.08,'3e6a54')
        g.block(0,0,.048,.02,.1,.09,'3e6a54')
        person(g,-.01,0,.0,0,'stuhl')
    if k!=3:
        schirm(f,X,D,oben,.62,.84,'fff6e2','e6d8b8' if k%2 else 'fff6e2')
person(f,*garten(tx+.1,tv-.05),oben+.02,2.,'geht',oben='fff8ea',hose='2b2d33')
s0=Teil(f,*markt(3.4,-7.1),oben,.35)                      # red steel in the sculpture garden
s0.block(0,0,.03,1.3,.8,.06,'c9c3b4')
for p,q in (((-.45,-.1,.05),(-.15,.05,1.25)),((-.15,.05,1.25),(.5,.12,.85)),((.5,.12,.85),(.32,-.15,.05)),((-.33,0,.6),(.46,.05,.55))):
    s0.tube(p,q,.05,'c8321f',n=4)
f.draw('Museumsufer • Villengarten',0,0,0)
row=TreeSpan(kx,kd,oben,kronen)
for k in range(170):
    a,w=2.4*k,.62+.32*sqrt((k+.5)/170)
    blume(xyz(kx+w*cos(a),kd+w*sin(a),oben+.06),holz.uniform(.1,.19),[15,20,17,19][int(4*((a/tau*3)%1))])
row.finish()
for u in range(-9,24):                                   # a border in flower between the walk and the park
    row=TreeSpan(*markt(u+.5,-5.6),oben,kronen)
    for k in range(17):
        x,d=markt(u+holz.random(),-5.62+holz.uniform(-.4,.36))
        blume(xyz(x,d,oben),holz.uniform(.14,.28),[15,17,16,19,20,18][int(u*.55+holz.random()*1.3)%6])
    row.finish()
for u,v in ((-1.6,-3.),(1.5,-3.)):
    lamp('Villa',xyz(*garten(u,v-.9),oben+.2),15.,.35,'ffd9a4',xyz(*garten(u*.6,-2.1),oben+1.8))
baum(-21.6,-77.4,5.3,KASTANIE,1.05,100,12)
baum(-20.7,-69.3,4.8,LINDE,1.,92,12)
busch(*garten(-4.5,-3.6),.75,bloom=19)
busch(*garten(-4.7,-5.2),.6,bloom=17)
busch(*garten(3.7,1.5),.7)
busch(*garten(-3.6,1.),.8)
busch(*garten(4.4,.9),.5,bloom=18)
# The lawn below the garden runs on to the lower edge of the picture.
f=city_parts()
gartenplan=((-10.9,-82.6,.2,3,1),(-7.9,-83.4,-.3,2,0),(-4.9,-81.9,.1,4,1),(-1.9,-82.9,.3,3,0),(.9,-81.4,-.2,2,1),(-13.6,-83.8,.4,2,0),(3.6,-83.6,.1,3,1),(-17.4,-84.,.2,3,1))
for x,d,a,n,k in gartenplan:
    picknick(f,x,d,oben,a,n,k)
for x,d,a in ((-6.4,-82.,1.9),(-6.1,-82.3,2.2),(.1,-79.4,2.),(-9.3,-84.2,.4)):
    person(f,x,d,oben,a,'geht')
f.draw('Museumsufer • Gartengäste',0,0,0)
for k,(x,d,a0,b0,turn) in enumerate(((-8.4,-80.7,3.1,.75,-.08),(-1.1,-85.2,4.2,1.3,.05),(-15.2,-86.8,3.6,1.5,.1))):
    insel(x,d,a0,b0,turn,k+9,.012+.0009*k,'Blumenwiese','Ground cover • Blumenwiese')
    row=TreeSpan(x,d,oben,kronen)
    for i in range(round(52*a0*b0)):
        r,t=sqrt(holz.random())*1.02,holz.uniform(0,tau)
        u,v=a0*r*cos(t),b0*r*sin(t)
        blume(xyz(*move(x,d,turn,u,v),oben),holz.uniform(.13,.24),[15,17,18,20,16,17][int((sin(1.5*u+k)+sin(2.1*v+.8*u+2*k)+2)*1.45+k)%6])
    row.finish()
busch(-12.1,-81.7,.62,bloom=17)
busch(-11.4,-82.1,.5,bloom=19)
busch(-6.5,-80.2,.5)
busch(2.1,-79.9,.55,bloom=18)

group('27  •  Am Tiefkai')
stufe=south+.029                                         # level of the paved quay
f=city_parts()
# Three long steps between the quay and the grass, full of people on a fine evening.
for k in range(3):
    s0,s1=3.02+.4*k,3.02+.4*(k+1)
    rows=[]
    for i in range(29):
        x=5.1+.4*i
        for s in (s0,s1+.02):
            rows.append((*ufer(x,s),stufe+.075*(k+1)))
            rows.append((*ufer(x,s),south-.03))
    n=4
    fs=[]
    for i in range(28):
        a,b=n*i,n*(i+1)
        fs+=[(a+2,b+2,b,a),(a,b,b+1,a+1),(b+2,a+2,a+3,b+3)]
    fs+=[(0,1,3,2),(n*28,n*28+2,n*28+3,n*28+1)]
    f.add(rows,fs,['Quay cap','Pale cornice','Quay cap'][k])
for k in range(34):
    x=5.4+10.6*leute.random()
    i=leute.choice((0,1,1,2,2))
    person(f,*ufer(x,3.12+.4*i),stufe+.075*(i+1),pi/2+leute.uniform(-.5,.5),'kante' if i else 'sitzt')
for x in (6.3,9.6,13.4):
    bembel(f,*ufer(x,3.62),stufe+.15,1.2)
belegt.extend((*ufer(x,3.6),.9) for x in (5.6,7.4,9.2,11.,12.8,14.6,16.2))
# People on the edge of the quay, legs above the water, and two anglers.
for k in range(44):
    x=-23.+47*(k+leute.uniform(.05,.95))/44
    if abs(x-xi)<2.9 or abs(x-xr-1.6)<.8 or 28<x or sin(1.7*x+.6)<-.45:
        continue
    person(f,*ufer(x,.12),south+.026,kai(x)+pi/2+leute.uniform(-.3,.3),'kante')
for x in (-16.6,-5.3,-4.7):
    a=kai(x)+pi/2+.2
    person(f,*ufer(x,.32),stufe,a,'zeigt')
    g=Teil(f,*ufer(x,.32),stufe,a)
    g.tube((.1,.04,.19),(1.15,.12,.6),.009,'3b2f28',.003,n=3)
    g.block(-.05,.25,.05,.12,.09,.1,'3e7d68')
for x,n in ((-21.6,2),(-17.7,1),(-14.4,2),(-6.4,2),(-.9,1),(1.2,2),(7.6,2),(11.5,1),(16.,2),(21.6,2),(24.2,1)):
    bank_mit(f,*ufer(x,2.2),stufe,kai(x)+pi/2,n)
for k in range(46):                                      # walkers keep to the middle of the quay
    x=-27.+56*(k+leute.uniform(.1,.9))/46
    if abs(x-xi)<3.1:
        continue
    s,a=leute.uniform(.75,1.75),kai(x)+(0 if leute.random()<.5 else pi)
    for i in range(leute.choice([1,2,2,3])):
        (kind if i==2 else person)(f,*ufer(x+.05*i,s+.2*i),stufe,a+leute.uniform(-.1,.1),'geht')
for x,s,a,m,b in ((-24.6,1.2,0,'3f7f96',False),(-19.3,1.,pi,'c8402f',True),(-13.3,1.9,0,'f2c14e',False),(-2.3,1.,pi,'2b2d33',False),(-1.6,1.12,pi,'3e7d68',True),
                  (4.9,1.8,0,'d9612e',False),(9.7,1.,pi,'456981',False),(14.2,1.85,0,'9c1323',True),(20.3,1.,0,'e9e4da',False),(25.7,1.7,pi,'3f7f96',False)):
    fahrrad(f,*ufer(x,s),stufe,kai(x)+a,m,True,b)
for x,s,a,m in ((-7.6,2.5,pi,'2b2d33'),(-7.35,2.52,pi,'c8402f'),(-7.1,2.5,pi,'3f7f96'),(17.6,2.5,0,'e9b44c'),(17.85,2.52,0,'2b2d33')):
    fahrrad(f,*ufer(x,s),stufe,kai(x)+a+1.3,m,False)
for x,s,a,m in ((-20.4,1.75,pi,'e9b44c'),(-15.7,1.2,0,None),(.4,1.75,0,'4a4f5c'),(6.6,1.15,pi,None),(12.6,1.6,0,'c8402f'),(18.4,1.6,pi,None),(22.9,1.2,0,'3e7d68')):
    x0,d0=ufer(x,s)                                      # skaters on boards and on wheels
    person(f,x0,d0,stufe+(.03 if m else 0),kai(x)+a+(pi/2.4 if m else 0),'rollt')
    if m:
        Teil(f,x0,d0,stufe,kai(x)+a).block(0,0,.026,.34,.09,.014,m)
for x,s,a,m in ((-12.6,1.3,.3,'8a5a34'),(3.,1.5,2.9,'2f2a28'),(19.4,1.3,.1,'e3d2b4')):
    hund(f,*ufer(x,s),stufe,kai(x)+a,m,.2)

# A Wasserhäuschen, the drinks kiosk of the Frankfurters, at the foot of the
# middle path: a round-ended pavilion with a wide roof and tables on both sides.
hx,hd=-1.9,-40.9
hz=lawn(hx,hd)+.02
g=Teil(f,hx,hd,hz,-.1)
def oval(l,b,n=7):
    r=b/2
    return [(l/2-r+r*cos(a),r*sin(a)) for a in (-pi/2+pi*k/n for k in range(n+1))]+[(-l/2+r-r*cos(a),r*sin(a)) for a in (pi/2-pi*k/n for k in range(n+1))]
def mantel(l,b,rows,m):
    rings(g,[[(x*k,y*k,z) for x,y in oval(l,b)] for z,k in rows],m)
mantel(2.5,1.16,[(-.3,1.),(.06,1.)],'Quarry stone')
mantel(2.4,1.06,[(.05,1.),(.36,1.)],'f2e4c4')
mantel(2.4,1.06,[(.12,1.004),(.15,1.004)],'3e7d68')
mantel(2.32,.98,[(.35,1.),(.72,1.)],honig)
mantel(2.4,1.06,[(.715,1.),(.8,1.)],'3e7d68')
mantel(2.9,1.52,[(.795,1.),(.85,1.02),(.88,1.02)],'f7efdc')
mantel(2.78,1.4,[(.87,1.),(.892,1.)],'4f8f7c')
for x in (-.9,-.45,0,.45,.9):
    g.block(x,0,.9,.03,1.2,.012,'8fbfae')
g.vertical(.0,.02,.88,1.32,.02,'f7efdc',n=5)             # a cider apple turns above the roof
lathe(g,0,.02,[(1.28,.05),(1.32,.15),(1.42,.2),(1.52,.18),(1.58,.09),(1.565,.02)],'c8402f',11)
g.tube((0,.02,1.55),(.03,.02,1.68),.014,'5a3b28',n=4)
g.add([(.03,.02,1.64),(.12,.0,1.73),(.24,.02,1.72),(.13,.04,1.65)],[(0,1,2,3),(3,2,1,0)],'6b9a3f')
for x in (-1.02,-.68,.68,1.02):                          # glazing bars, shelves of bottles and papers
    for s in (-1,1):
        g.block(x,.505*s,.535,.03,.03,.37,'f2e4c4')
for k in range(9):
    g.vertical(-.95+.03*k*1.1,-.52,.37,.47,.013,['3e7d68','8a5a34','e6c46a'][k%3],.007,n=5)
    g.block(.68+.045*k*.8,-.56,.47,.03,.02,.16,troedel.choice(BUNT))
g.block(0,-.62,.4,1.24,.22,.028,'f7efdc')
g.block(0,-.5,.55,1.2,.02,.3,'4a2f22')
g.block(0,-.515,.55,1.14,.02,.26,honig)
person(g,.18,-.36,.14,-pi/2,'zeigt',.42,'f7efdc')
for x,y,t in ((0.,-.95,1.5),(.3,-1.25,1.7),(.05,-1.5,1.3),(-.3,-1.7,1.4),(-.75,-.98,1.)):
    person(g,x,y,.0,t,'steht')
tische=[(-3.1,-.9,.1,6),(-2.9,.35,-.05,4),(2.9,-1.1,.05,6),(3.1,.15,-.1,6),(-1.7,-2.1,.12,6),(2.1,-2.4,-.08,4),(-3.5,-2.3,0,4)]
for k,(x,y,a,n) in enumerate(tische):
    X,D=g.at(x,y)[:2]
    biertisch(f,X,D,lawn(X,D)+.02,a-.1,n)
    if k in (0,2,4,6):
        schirm(f,X,D,lawn(X,D)+.02,.66,.84,*(('3e7d68','fff1dc') if k%4 else ('fff1dc','e9b44c')))
pfosten=[(-4.3,-1.5),(4.2,-.5),(-.2,-3.2)]
for x,y in pfosten:
    X,D=g.at(x,y)[:2]
    f.vertical(X,D,lawn(X,D),hz+1.36,.02,'5d4433',n=5)
for x,y in pfosten:
    lichter(g,(x,y,1.33),(0,-.2,.95),13,.1)
f.draw('Tiefkai • Wasserhäuschen und Gäste',0,0,0)
b=city_parts()
ring=[]
for k in range(40):
    a=k*tau/40
    r=1+.05*sin(3*a+1)+.04*sin(5*a)
    ring.append(g.at(-.2+4.9*r*cos(a),-1.1+2.5*r*sin(a))[:2])
mid=g.at(-.2,-1.1)[:2]
def platz(i,j):
    x,d=(mid[t]+(ring[-i%40][t]-mid[t])*(.02+.98*j/6) for t in (0,1))
    return xyz(x,d,lawn(x,d)+.0215)
grid_mesh('Ground cover • Platz',40,6,platz,'Kiesweg')
belegt.append((*g.at(-.2,-1.1)[:2],4.6))
lamp('Wasserhäuschen',xyz(*g.at(.1,-1.5,1.)),16.,.3,'ffc284')

# Playground on the sand below the lindens, with table tennis next to it.
sx,sd=13.2,-54.6
f=city_parts()
lathe(f,sx,sd,[(lawn(sx,sd)-.05,3.2),(oben+.014,3.18)],'Spielsand',30,stretch=.66)
f.draw('Ground cover • Spielplatz',0,0,0)
belegt.append((sx,sd,3.3))
f=city_parts()
g=Teil(f,sx,sd,oben+.012,.1)
t=Teil(g,-1.5,.4,0,.3)                                   # tower with a slide
for x in (-.27,.27):
    for y in (-.27,.27):
        t.vertical(x,y,0,.98,.03,'b5773f',n=5)
t.block(0,0,.5,.64,.64,.04,'e9b44c')
rings(t,[[(-.42,-.42,.95),(.42,-.42,.95),(.42,.42,.95),(-.42,.42,.95)],[(-.03,-.03,1.36),(.03,-.03,1.36),(.03,.03,1.36),(-.03,.03,1.36)]],'3e7d68')
for z in (.62,.74):
    t.block(0,.27,z,.56,.02,.025,'d9432f')
    t.block(-.27,0,z,.02,.56,.025,'d9432f')
for y,w,z in ((0,.26,0),(-.14,.03,.05),(.14,.03,.05)):
    t.add([(.3,y-w/2,.52+z),(.3,y+w/2,.52+z),(1.25,y+w/2,.09+z),(1.25,y-w/2,.09+z),(.3,y-w/2,.48),(.3,y+w/2,.48),(1.25,y+w/2,.05),(1.25,y-w/2,.05)],
          [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(2,3,7,6)],'f2c14e')
kind(t,0,0,.52,0,'steht')
kind(t,.75,0,.34,0,'sitzt')
s=Teil(g,1.1,1.05,0,-.1)                                 # swings
for x in (-.95,.95):
    for y in (-.28,.28):
        s.tube((x,y,0),(x,0,.94),.028,'b5773f',n=5)
s.tube((-1.05,0,.94),(1.05,0,.94),.028,'b5773f',n=5)
for k,(x,y) in enumerate(((-.55,.1),(0,-.14),(.55,0))):
    for i in (-.08,.08):
        s.tube((x+i,0,.94),(x+i,y,.25),.007,'Iron',n=3)
    s.block(x,y,.245,.2,.09,.018,'2b2d33')
    if k<2:
        kind(s,x,y,.18,-pi/2,'stuhl')
c=Teil(g,.35,-.95)                                       # climbing net
c.vertical(0,0,0,1.3,.028,'d9612e',n=6)
rim=[(.84*cos(k*tau/6),.84*sin(k*tau/6)) for k in range(6)]
for k,(x,y) in enumerate(rim):
    c.tube((x,y,0),(0,0,1.24),.01,'2f6d9a',n=3)
    for h in (.28,.54,.8):
        i,j=rim[(k+1)%6]
        e=1-h/1.24
        c.tube((x*e,y*e,h),(i*e,j*e,h),.008,'2f6d9a',n=3)
kind(c,.42,-.2,.32,2.6,'steht')
kind(c,-.35,.12,.42,-.3,'steht')
e=Teil(g,-.5,1.35,0,.5)                                  # seesaw
e.tube((0,-.1,.0),(0,-.1,.16),.03,'2f6d9a',n=5)
e.tube((-.7,-.1,.07),(.7,-.1,.27),.026,'e9b44c',n=4)
kind(e,-.6,-.1,.05,0,'stuhl')
kind(e,.6,-.1,.21,pi,'stuhl')
for x,y,a in ((2.1,-.5,2.),(2.45,-.75,.3),(-1.3,-1.1,1.)):
    kind(g,x,y,0,a,'sitzt')
for x,y,a in ((-2.5,-1.4,1.2),(1.5,-1.8,1.7),(2.95,.5,2.8)):
    bank_mit(g,x,y,0,a,2)
for x,y,t in ((-.8,-.4,.3),(1.9,.35,2.),(-1.7,-1.4,1.)):
    person(g,x,y,0,t)
for x,d,a in ((8.7,-57.4,.5),(10.1,-58.8,.35)):           # table tennis
    g=Teil(f,x,d,lawn(x,d),a)
    g.block(0,0,.15,.58,.34,.026,'2f6d86')
    g.block(0,0,.166,.012,.33,.006,'fff8e8')
    g.block(0,0,.19,.012,.38,.045,'c9c3b4')
    for u in (-.2,.2):
        g.block(u,0,.068,.04,.26,.14,'a9a293')
    for s in (-1,1):
        person(g,.52*s,.07*s,0,pi if s>0 else 0,'zeigt')
    person(g,.1,-.62,0,1.4)
    belegt.append((x,d,1.2))
f.draw('Museumsufer • Spielplatz',0,0,0)
for x in (-24.6,-19.6,-14.5,-5.6,-.4,4.7,9.8,14.9,20.,25.2):   # lanterns along the quay
    laterne(*ufer(x,.42),stufe,1.5,26. if x in (-14.5,-.4,9.8,20.) else 0,kai(x))

# Trees stand in three groups at the edges, all of different kinds. They
# leave the meadow and the view of the cathedral open.
group('28  •  Uferwiese')
weide(*ufer(-18.8,4.),3.5,.12)
pappel(-23.4,-44.6,7.6)
baum(-21.4,-47.4,4.3,AHORN,1.05)
baum(-24.7,-48.2,3.6,LINDE,1.)
busch(-20.,-44.3,.7,bloom=19)
busch(-22.3,-42.6,.6)
baum(23.2,-43.4,4.3,LINDE,1.05)
baum(21.,-46.6,3.4,AHORN,1.)
baum(24.6,-47.8,4.9,KASTANIE,1.)
busch(19.6,-44.8,.62,bloom=17)
busch(21.9,-50.2,.8)
baum(19.8,-64.2,4.9,PLATANE,1.05,84,12,rinde='Platanenrinde',low=.34)
baum(17.2,-60.2,3.4,LINDE,1.)
baum(21.8,-69.4,5.2,KASTANIE,1.,92,12)
busch(18.4,-67.4,.7,bloom=18)
busch(15.6,-65.4,.6)
baum(28.6,-53.2,4.5,AHORN,1.05)
baum(31.2,-58.6,5.,LINDE,1.)
baum(27.2,-61.8,3.6,PLATANE,1.,rinde='Platanenrinde',low=.34)
busch(30.,-55.2,.7,bloom=17)
busch(25.6,-56.4,.6,bloom=20)
# Uncut patches in flower between the paths.
flecken=Random(911)
for k,(x,d,a0,b0,turn) in enumerate(((9.3,-52.2,2.4,1.1,-.45),(-6.4,-51.2,3.2,1.4,-.2),(16.6,-48.4,2.3,.9,.25),(-17.8,-50.6,2.3,1.1,-.1),(8.2,-65.,2.3,1.,-.45),(.4,-60.6,2.,.9,-.3),(26.8,-45.2,2.6,.9,.3))):
    insel(x,d,a0,b0,turn,k,.012+.0009*k,'Blumenwiese','Ground cover • Blumenwiese')
    row=TreeSpan(x,d,lawn(x,d),kronen)
    for i in range(round(46*a0*b0)):
        r,t=sqrt(flecken.random())*1.02,flecken.uniform(0,tau)
        u,v=a0*r*cos(t),b0*r*sin(t)
        X,D=move(x,d,turn,u,v)
        drift=sin(1.5*u+k)+sin(2.1*v+.8*u+2*k)
        blume(xyz(X,D,lawn(X,D)),flecken.uniform(.12,.22),[15,17,18,20,16,17][int((drift+2)*1.45+k)%6])
    row.finish()
    belegt.append((x,d,.8*a0))
# The city's living room: groups on rugs all over the slope, closest at the water.
f=city_parts()
def ruhe(x,d):
    """A place on the grass, clear of the paths and of the crowns of the planes."""
    return -25<x<33.5 and markt(x,0)[1]+10.6<d<ufer(x,3.3)[1]


def treffen(x,d,z,a,art):
    if art<.76:
        picknick(f,x,d,z,a,flecken.choice([2,2,3,3,4,5]),flecken.choice([0,0,0,1,2]))
        if flecken.random()<.24:
            fahrrad(f,x+.8,d-.32,z,flecken.uniform(.8,2.4),flecken.choice(BUNT),False)
    elif art<.85:
        for i in range(flecken.choice([1,2])):
            person(f,x+.32*i,d,z+.01,pi/2+flecken.uniform(-.6,.6),flecken.choice(['sitzt','liegt']))
    elif art<.94:
        for i in range(3):
            t=i*tau/3+a
            person(f,x+.29*cos(t),d+.29*sin(t),z,t+pi,'zeigt')
    else:
        person(f,x,d,z,a,'geht')
        hund(f,x+.45,d-.12,z,a,flecken.choice(['8a5a34','2f2a28','e3d2b4']),.2)


# Large rounds first, then friends who settle next to each other.
for x,d,n in ((-1.9,-46.6,9),(9.6,-43.6,8),(17.6,-51.6,8),(-9.8,-47.,7),(2.6,-57.4,9),(13.,-61.6,8)):
    if frei(x,d,.9):
        for i in range(n):
            t=i*tau/n+.2
            person(f,x+.62*cos(t),d+.62*sin(t),lawn(x,d),t+pi+flecken.uniform(-.2,.2),'sitzt')
        bembel(f,x+.05,d,lawn(x,d),1.5)
        g=Teil(f,x+.62,d,lawn(x,d),pi)                   # a guitar in the round
        g.tube((.12,-.06,.17),(.13,.05,.18),.05,'b5773f',.04,n=7)
        g.tube((.13,.05,.18),(.14,.22,.22),.012,'5a3b28',n=4)
        belegt.append((x,d,1.))
gruppen=0
for k in range(290):
    s=3.5+30*flecken.random()**1.15
    x,d=ufer(flecken.uniform(-24,33),s)
    for i in range(flecken.choice([1,2,3,4,5])):
        u,v=x+flecken.gauss(0,1.),d+flecken.gauss(0,.8)
        if ruhe(u,v) and frei(u,v,.6):
            treffen(u,v,lawn(u,v),flecken.uniform(-.5,.5),flecken.random())
            belegt.append((u,v,.56))
            gruppen+=1
print('GRUPPEN',gruppen)
for line,n in ((domweg,16),(stegweg,14),(westweg,8)):    # walkers on the paths keep to the right
    for k in range(n):
        i=min(len(line)-2,int((k+flecken.random())*(len(line)-1)/n))
        (x,d),(X,D)=line[i],line[i+1]
        a=atan2(D-d,X-x)+(pi if k%2 else 0)
        for j in range(flecken.choice([1,2,2,3])):
            u,v=move(x,d,a,.07*j,-.16-.19*j+.1)
            (kind if j==2 else person)(f,u,v,lawn(u,v)+.03,a+flecken.uniform(-.15,.15),'geht')
for k in range(15):                                      # and on the upper path, among the planes
    u=-24+2.36*(k*1.25+.5)
    a=markt_rot(u)+(0 if k%2 else pi)
    if k%4==1:
        fahrrad(f,*markt(u,6.5),oben+.036,a,flecken.choice(BUNT))
    else:
        for j in range(flecken.choice([1,2,2])):
            person(f,*markt(u+.05*j,6.35+.22*j),oben+.036,a,'geht')
for u,v,n in ((-17.8,7.45,2),(-10.6,7.45,1),(-3.4,7.45,2),(6.,7.45,2),(13.,7.45,2)):
    bank_mit(f,*markt(u,v),oben,markt_rot(u)+pi/2,n)
for x,d,a,k in ((-13.7,-39.4,.4,1.3),(-14.2,-39.9,2.2,1.35),(-14.9,-39.5,1.2,1.3),(-13.4,-40.3,-.4,1.3),(-14.6,-40.6,3.4,1.25),(-15.3,-40.2,.9,1.3),(-13.9,-41.,1.7,.8),(-13.7,-41.15,1.5,.75),(-14.05,-41.2,2.,.75)):
    gans(f,x,d,lawn(x,d),a,k)
f.draw('Uferwiese • Besucher',0,0,0)
for u in (-20.7,-8.8,4.2,15.6):                          # lanterns on the upper path
    laterne(*markt(u,7.0),oben,1.5,14. if u in (-8.8,) else 0,markt_rot(u))
for x,s in ((6.9,-55.4),(14.8,-43.),(-14.5,-45.4)):
    laterne(x,s,lawn(x,s),1.45)
geaest.draw('Crown clusters • Äste am Ufer',0,0,0)
kronen.flush('Crown clusters • Uferbäume')

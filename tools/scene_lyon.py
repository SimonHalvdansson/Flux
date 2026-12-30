"""Lyon • looking across the Saône towards Fourvière.

The steps of the courthouse, bridge, riverboats and the two quays use
one frame. The basilica on the hill has its own local coordinates. Its
apse faces the river and the green gardens of the Rosary.
"""
from math import atan2, dist, hypot, radians
from random import Random
from city_districts import District, ridge
from city_kit import roof_light, roof_trim
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import TreeSpan, aim_camera, color, foliage, key, lighting, moments

incline=8.47
distance=261.3
eye=xyz(0,-distance*cos(radians(incline)),4.374+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=370)
basilica=(.071,21.671)
axis=radians(38.23)
stone_scale=.114
plateau=4.633
west=(-.317,-.273)
turn=radians(28.113)
span=24.57
deck=1.386


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(u,v,z):
    return *move(*basilica,axis,u*stone_scale,v*stone_scale),plateau+z*stone_scale


def chapel(p,label,u=0,v=0,z=0,a=0):
    ob=p.draw(label,*site(u,v,z),axis+a)
    ob.scale=(stone_scale,)*3
    return ob


def river(u,v,z):
    return *move(*west,turn,u,v),z


def river_frame(x,d):
    return move(0,0,-turn,x-west[0],d-west[1])


def quay(p,label,u=0,v=0,z=0,a=0):
    return p.draw(label,*river(u,v,z),turn+a)



def ease(t):
    q=min(1,max(0,t))
    return q*q*(3-2*q)



def rail(p,x,y,z,X,Y,Z,r,m,n=5):
    p.tube((x,y,z),(X,Y,Z),r,m,n=n)


def pane(p,x,y,z,w,h,m):
    p.add([(x+u,y,z+v) for u,v in [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]],[(0,1,2,3)],m)


def bond(name,light,dark,w,h,stone=False):
    m=city_bond(surface(name,light,.742,texture=(dark,(2.212,2.023,2.416),.021)),stone)
    tex=next(n for n in m.node_tree.nodes if n.type=='TEX_BRICK')
    tex.inputs['Brick Width'].default_value=w
    tex.inputs['Row Height'].default_value=h
    return m


def panel(p,x,y,z,w,L,h,m):
    p.block(x,y,z+h*.5,w,L,h,m)


def oval(p,x,y,z,w,d,h,m,n=10):
    lathe(p,x,y,[(z+h*t,r*w) for t,r in [(-1,.133),(-.723,.671),
          (-.236,.965),(.329,.938),(.786,.634),(.98,.139)]],m,n,stretch=d/w)


surface('Fourvière','fff1d8',.752,texture=('dfc9a8',(2.732,1.178,2.328),.024))
surface('Limestone','f5dfba',.74,texture=('c5ae86',(1.413,.729,2.326),.018))
surface('Tracery','fffaf0',.729,texture=('e3d4bc',(1.821,3.447,.692),.022))
surface('Sandy molasse','ccb085',.794,texture=('928064',(.774,2.513,1.766),.026))
surface('Bell shadow','483632',.771,texture=('30282b',(1.812,1.194,.374),.013))
surface('Enamel','205478',.362,.241,('21324d',(1.69,1.863,1.614),.009),glow=.083)
surface('Ruby light','bc5842',.293,.173,('854232',(1.461,1.829,.631),.008),glow=.417)
surface('Stained glass','e9a84b',.276,.253,('57392a',(1.831,3.238,.634),.009),glow=.957)
surface('Prussian blue','425c68',.442,.421,('1f2e42',(.681,.473,.617),.011))
surface('Bronze green','567869',.439,.627,('24403a',(.928,.536,.471),.011))
surface('Smoky lead','8496a4',.371,.544,('475569',(1.141,1.613,.326),.012))
surface('Winged bronze','826a4b',.439,.611,('463635',(2.326,1.438,.471),.018))
surface('Leaf gold','ffcf51',.304,.671,('d4862b',(.462,1.161,.622),.009),glow=.216)
surface('Dove white','f5f2dc',.624,texture=('cbd0bf',(3.613,1.969,.768),.013))
surface('Wrought iron','39414d',.424,.637,('191e29',(.826,.744,.711),.021))
surface('Dusk brass','cd8b54',.424,.558,('94603a',(.476,1.328,1.117),.019))
surface('Pearl grey','b5aca1',.774,texture=('8c7f72',(.921,.736,2.167),.017))
surface('Rusted copper','b97849',.483,.273,('724938',(.481,1.421,.329),.011))
bond('Stone base','b29a7e','8a705c',.897,.381,True)
bond('Rose granite','d1b595','9a7967',.981,.416,True)
bond('Cut limestone','e1ca9e','b1a17e',.874,.337,True)
bond('Lyon stone','bfb5a8','897f74',1.617,1.243,True)
bond('Marble setts','b8a895','908073',.267,.236,True)
for name,sun,shade,course in [('Rhone slate','647685','3a485b',.077),
                               ('Penitents • slate','866660','654a42',.091),
                               ('Tuiles','d57447','963925',.107),
                               ('Rose tiles','c15e43','7a3932',.103),
                               ('Clay tiles','cb7c59','914833',.112)]:
    city_bond(surface(name,sun,.742,texture=(shade,(2.212,2.023,2.416),.021)),course=course)

group('09  •  Notre-Dame de Fourvière')
# Four octagonal towers flank the nave. Each upper gallery has an
# open arch between its stone piers and a much narrower inner stair.
def cross(p,x,y,z,h,paint='Leaf gold'):
    lathe(p,x,y,[(z,.131*h),(z+.181*h,.107*h),(z+.286*h,.061*h)],'Smoky lead',8)
    p.vertical(x,y,z+.149*h,z+h,.042*h,paint,.021*h,n=6)
    rail(p,x-.211*h,y,z+.774*h,x+.211*h,y,z+.774*h,.029*h,paint,6)
    for X,Z in [(x-.212*h,z+.774*h),(x+.212*h,z+.774*h),(x,z+h)]:
        oval(p,X,y,Z,.037*h,.037*h,.046*h,paint,5)


def lancet(p,x,y,z,w,h,m,trim='Tracery',bars=0):
    r=w*.5
    H=z+h-r
    arch(p,x,y-.031,z,w,h,r,m,9)
    archivolt(p,x,y-.217,H,r,r,w*.117,w*.138,trim,9)
    for s in (-1,1):
        panel(p,x+s*w*.551,y-.089,z,w*.106,w*.114,h-r,trim)
        panel(p,x+s*w*.542,y-.143,H-.276,w*.163,w*.217,.324,'Limestone')
    for j in range(bars):
        panel(p,x+w*((j+1)/(bars+1)-.5),y-.091,z,w*.067,w*.073,h-r*.384,'Sandy molasse')
    panel(p,x,y-.072,z-.211,w*1.338,w*.229,.261,'Tracery')


def tower(x,y,label):
    p=city_parts()
    lathe(p,0,0,[(-1.671,5.519),(.893,5.461),(1.184,5.157),
          (9.341,4.988),(11.167,4.613),(31.841,4.421),(33.731,4.793)],
          'Fourvière',8,pi/8)
    for z,r,h,m in [(2.671,5.321,.516,'Sandy molasse'),(9.671,5.213,.624,'Tracery'),
                    (10.241,5.037,.49,'Limestone'),(28.917,4.583,.417,'Tracery'),
                    (31.142,4.657,.543,'Limestone'),(32.971,4.987,.672,'Tracery'),
                    (33.678,5.164,.514,'Fourvière'),(40.819,5.131,.817,'Fourvière'),
                    (41.638,5.37,.419,'Limestone'),(42.076,5.476,.721,'Tracery')]:
        lathe(p,0,0,[(z,r),(z+h,r+.073)],m,8,pi/8)
    lathe(p,0,0,[(33.81,2.488),(41.114,2.316)],'Bell shadow',8,pi/8)
    lathe(p,0,0,[(42.741,4.69),(43.817,2.591),(44.374,.751)],'Prussian blue',8,pi/8)
    for j in range(8):
        a=(j+.5)*pi/4.
        X,Y=cos(a),sin(a)
        p.vertical(X*4.276,Y*4.276,33.719,41.06,.713,'Limestone',.672,n=6)
        for z,h,r in [(33.974,.673,.897),(39.119,.843,.903),(42.541,1.147,.417)]:
            p.vertical(X*4.379,Y*4.379,z,z+h,r,'Tracery',n=6)
        p.vertical(X*4.379,Y*4.379,43.368,44.427,.451,'Limestone',.061,n=6)
        rail(p,X*4.411,Y*4.411,42.919,X*.263,Y*.263,44.387,.116,'Smoky lead')
        p.vertical(X*4.513,Y*4.513,12.071,31.627,.187,'Limestone',n=5)
    lathe(p,0,0,[(44.178,1.164),(45.178,.571),(46.212,.361)],'Prussian blue',8)
    cross(p,0,0,45.312,4.716,'Winged bronze')
    chapel(p,label,x,y)
    for j in range(8):
        a=j*pi*.25
        q=city_parts()
        lancet(q,0,-4.731,4.327,1.49,4.04,'Bell shadow')
        for k in range(3):
            u=.173 if k%2 else -.173
            arch(q,u,-4.339,14.837+k*4.498,1.013,2.517,.506,'Bell shadow')
        for s in (-1,1):
            panel(q,s*1.364,-4.128,11.178,.271,.384,17.584,'Tracery')
            panel(q,s*1.337,-4.158,29.654,.567,.616,1.524,'Limestone')
            p0=s*1.413
            panel(q,p0,-4.314,34.074,.521,.897,6.148,'Tracery')
            panel(q,p0,-4.397,39.017,.758,.991,.483,'Limestone')
        archivolt(q,0,-4.611,39.212,1.181,1.191,.371,.713,'Tracery',8)
        panel(q,0,-4.328,40.524,3.647,.771,.617,'Fourvière')
        for t in (-1,0,1):
            panel(q,t*1.096,-4.746,42.413,.583,.486,.666,'Fourvière')
        chapel(q,label+' • bell chambers',x,y,0,a)


for x,y,label in [(-14.683,-25.665,'Tempérance'),(14.683,-25.665,'Prudence'),
                  (14.683,29.34,'Force'),(-14.683,29.34,'Justice')]:
    tower(x,y,'Fourvière • '+label)

p=city_parts()
panel(p,0,1.927,-1.372,28.71,56.176,31.478,'Fourvière')
panel(p,0,1.931,.451,30.78,56.841,10.17,'Limestone')
for z,w,h,m in [(2.279,31.134,.943,'Sandy molasse'),(9.918,31.81,.773,'Tracery'),
                (10.617,31.233,.662,'Fourvière'),(27.916,29.58,.617,'Limestone'),
                (29.115,30.43,.719,'Tracery'),(29.978,31.057,.466,'Fourvière')]:
    panel(p,0,1.931,z,w,56.337,h,m)
frieze(p,0,2.412,[(30.277,29.38,56.721),(35.884,8.18,43.437)],'Prussian blue')
for j in range(12):
    y=-18.481+3.809*j
    for s in (-1,1):
        rail(p,14.587*s,y,30.312,4.107*s,y,35.916,.109,'Smoky lead')
for y in (-14.348,2.387,19.112):
    lathe(p,0,y,[(34.853,5.117),(36.732,4.933)],'Limestone',12)
    lathe(p,0,y,[(36.149,5.412),(37.432,4.112),(38.126,2.481),
                 (38.617,.561)],'Smoky lead',12)
    p.vertical(0,y,38.39,39.723,.319,'Leaf gold',.136,n=6)
chapel(p,'Fourvière • nave and three bays')

for side in (-1,1):
    p=city_parts()
    for j in range(6):
        x=(j-2.5)*7.61
        lancet(p,x,-.971,3.014,3.74,5.357,'Stained glass','Fourvière',1)
        lancet(p,x,.011,12.253,4.146,13.762,'Bell shadow','Tracery',2)
        for k in range(4):
            panel(p,x,-.124,14.461+2.153*k,3.991,.138,.18,'Sandy molasse')
        for i in range(3):
            u=x+(i-1)*1.537
            panel(p,u,-.361,26.489,.661,.577,1.348,'Limestone')
        panel(p,x,-.624,28.113,7.11,1.347,.448,'Tracery')
        panel(p,x+3.717,-.271,11.173,.941,.966,17.271,'Fourvière')
        panel(p,x+3.716,-.661,11.721,.611,.631,14.416,'Limestone')
    chapel(p,'Fourvière • chapels',side*14.377,1.917,0,side*pi/2)

# Seven tall windows around the projecting eastern apse. The outside
# columns have a separate carved capital at every change of direction.
p=city_parts()
chevet=-26.114
R=13.327
lathe(p,0,0,[(-1.362,13.713),(9.981,13.614),(11.371,13.329),
             (29.811,13.317)],'Fourvière',14,0)
for z,w,h,m in [(1.037,14.231,1.896,'Limestone'),(9.521,14.163,.926,'Limestone'),
                (10.318,14.412,.618,'Tracery'),(27.449,13.813,.617,'Limestone'),
                (28.976,14.281,.691,'Tracery'),(29.696,14.481,.743,'Limestone')]:
    lathe(p,0,0,[(z,w),(z+h,w)],m,14)
lathe(p,0,0,[(30.06,13.847),(32.337,12.138),(34.171,8.181),
             (35.227,3.113),(35.57,.891)],'Smoky lead',14)
for j in range(8):
    a=j*pi/7
    u,v=-cos(a),-sin(a)
    lathe(p,u*R,v*R,[(.613,1.218),(11.237,1.317),(12.47,.895),
          (25.083,.692),(26.137,1.073),(29.162,.928)],'Limestone',7)
    lathe(p,u*R,v*R,[(28.836,1.116),(30.673,1.136),(32.277,.517),
          (33.371,.181)],'Tracery',7)
    for r,z,r2,Z in [(13.871,30.327,12.136,32.472),(12.136,32.472,8.186,34.259),
                      (8.186,34.259,3.117,35.416)]:
        rail(p,u*r,v*r,z,u*r2,v*r2,Z,.131,'Prussian blue')
chapel(p,'Fourvière • apse',0,chevet)
for j in range(7):
    p=city_parts()
    a=(j-3)*pi/7
    lancet(p,0,-13.346,3.732,3.144,4.967,'Enamel','Tracery',1)
    lancet(p,0,-13.041,12.231,3.342,13.593,
           'Enamel' if j%2 else 'Bell shadow','Tracery',1)
    for k in range(5):
        panel(p,0,-13.182,13.711+k*2.231,3.14,.171,.157,'Sandy molasse')
    for s in (-1,1):
        panel(p,s*2.181,-13.253,11.861,.397,.612,12.214,'Limestone')
        arch(p,s*1.119,-13.251,26.917,1.381,1.721,.618,'Sandy molasse',6)
    chapel(p,'Fourvière • stained glass',0,chevet,0,a)

def figure(p,x,y,z,h,paint,angel=False):
    lathe(p,x,y,[(z+t*h,r*h) for t,r in [(0,.19),(.083,.17),(.443,.118),
          (.573,.092),(.728,.161),(.783,.128),(.811,.063)]],paint,9)
    oval(p,x,y,z+.886*h,.087*h,.091*h,.107*h,paint,7)
    for s in (-1,1):
        pose=.951 if angel and s==1 else .572
        shoulder=(x+.112*h*s,y,z+.714*h)
        elbow=(x+.204*h*s,y-.048*h,z+.623*h)
        hand=(x+.341*h*s,y-.219*h,z+pose*h)
        p.tube(shoulder,elbow,.066*h,paint,.055*h,n=6)
        p.tube(elbow,hand,.056*h,paint,.041*h,n=6)
        if angel:
            shape=[(x+h*u*s,z+h*v) for u,v in
                   [(.031,.68),(.231,.941),(.747,1.169),(.654,.927),
                    (.441,.713),(.321,.617),(.168,.589)]]
            polygon(p,shape,y+.013,h*.069,'Bronze green')
            rail(p,x+.167*h*s,y+.058*h,z+.671*h,x+.695*h*s,y+.058*h,z+1.112*h,
                 .026*h,'Winged bronze')
    if angel:
        rail(p,x+h*.347,y-h*.211,z+h*.919,x+h*.121,y-h*.239,z+h*.151,.031*h,'Leaf gold')
    else:
        lathe(p,x,y,[(z+.946*h,.078*h),(z+.997*h,.114*h),
                     (z+1.079*h,.113*h)],'Leaf gold',8)


p=city_parts()
lathe(p,0,0,[(34.617,2.913),(35.981,2.219),(36.441,2.531)],'Limestone',12)
figure(p,0,0,36.324,6.847,'Winged bronze',True)
chapel(p,'Saint Michel • above the chevet',0,chevet-3.131)

# The gilded Virgin is carried by the smaller Saint-Thomas chapel
# alongside the basilica. Its belfry stands outside the four main towers.
marie=(-31.114,24.711)
p=city_parts()
panel(p,0,-11.281,-2.131,13.737,32.817,17.119,'Limestone')
panel(p,0,-11.281,14.876,14.717,33.612,1.117,'Tracery')
frieze(p,0,-11.281,[(15.779,14.712,33.514),(21.147,.671,23.183)],'Tuiles')
panel(p,0,0,-1.881,8.417,8.317,25.731,'Fourvière')
panel(p,0,0,23.318,9.137,9.166,1.241,'Limestone')
lathe(p,0,0,[(23.941,4.661),(25.138,4.368),(32.663,4.312),(33.46,4.711)],
      'Fourvière',8,pi/8)
lathe(p,0,0,[(33.183,4.866),(34.921,4.417),(36.671,2.293),
             (37.441,1.694)],'Prussian blue',12)
lathe(p,0,0,[(37.297,1.998),(38.487,1.461),(39.117,1.866)],'Leaf gold',9)
figure(p,0,0,39.013,6.671,'Leaf gold')
chapel(p,'Chapelle Saint-Thomas • Vierge dorée',*marie)
for j in range(8):
    a=j*pi/4
    p=city_parts()
    lancet(p,0,-4.087,25.817,1.837,5.784,'Bell shadow','Tracery')
    for s in (-1,1):
        panel(p,s*1.577,-4.019,25.031,.333,.431,7.629,'Limestone')
    chapel(p,'Chapelle Saint-Thomas • belfry',*marie,0,a)

for side in (-1,1):
    p=city_parts()
    for j in range(5):
        u=(j-2)*5.542
        lancet(p,u,0,6.213,2.687,6.917,'Stained glass','Tracery',1)
        panel(p,u+2.493,-.164,.877,.671,.831,13.917,'Fourvière')
    panel(p,0,0,3.747,32.743,.714,.532,'Sandy molasse')
    x,d=move(*marie,0,6.881*side,-11.281)
    chapel(p,'Saint-Thomas • Romanesque bays',x,d,0,side*pi/2)
p=city_parts()
for j in (-1,0,1):
    lancet(p,j*3.824,0,5.511,2.34,7.368,'Enamel','Tracery',1)
panel(p,0,0,4.474,14.213,.761,.613,'Sandy molasse')
panel(p,0,0,13.923,13.884,.717,.491,'Tracery')
chapel(p,'Saint-Thomas • east windows',marie[0],marie[1]-27.702)

group('10  •  Tour métallique')
surface('Lattice','725549',.452,.693,('392f32',(.573,1.217,.391),.017))
surface('Weathering','9c6748',.47,.612,('5f4c46',(.631,.847,1.218),.016))
surface('Transmission lamp','fd4c31',.317,glow=3.527)
mast=(8.413,23.887,3.942)
mast_angle=radians(17.417)
iron=.0713
p=city_parts()


def station(z,r,s,t):
    return (r*s,r*t,z)


levels=[(3.647,9.316),(8.996,8.44),(15.416,7.619),(21.563,6.617),
        (27.714,5.833),(33.217,5.139),(38.041,4.572),(42.914,4.098),
        (47.133,3.621),(51.071,3.208),(54.712,2.886),(58.614,2.771)]
panel(p,0,0,-2.171,22.317,20.814,6.927,'Stone base')
panel(p,0,0,4.212,23.641,21.421,.826,'Limestone')
for s in (-1,1):
    for t in (-1,1):
        panel(p,s*9.19,t*9.14,3.716,3.883,3.441,4.612,'Sandy molasse')
        rail(p,s*9.33,t*9.33,5.124,s*2.726,t*2.726,58.461,.633,'Lattice',6)
for i,(z,r) in enumerate(levels):
    for s in (-1,1):
        for j in (0,1):
            def end(t,Z=z,R=r):
                return station(Z,R,s,t) if j==0 else station(Z,R,t,s)
            p.tube(end(-1),end(1),.331,'Weathering',n=5)
            if i==len(levels)-1: continue
            Z,R=levels[i+1]
            for a in (-1,1):
                p.tube(end(a),end(-a,Z,R),.222,'Lattice',n=4)
                p.tube(end(a),end(a,Z,R),.464,'Weathering',n=4)
for z,w,h,m in [(13.186,19.141,1.448,'Lattice'),(31.716,12.638,1.218,'Weathering'),
                (47.432,9.177,1.416,'Lattice'),(57.326,10.174,2.036,'Lattice'),
                (60.217,11.182,.874,'Weathering'),(64.081,10.812,1.416,'Lattice')]:
    panel(p,0,0,z,w,w,h,m)
lathe(p,0,0,[(59.037,4.756),(63.617,4.581),(65.141,4.212),
             (68.441,1.941)],'Weathering',10)
p.vertical(0,0,3.233,81.813,1.036,'Lattice',.581,n=8)
for j in range(8):
    t=j*pi/4
    u,v=cos(t),sin(t)
    rail(p,u*4.874,v*4.874,60.812,u*4.868,v*4.868,64.281,.383,'Sandy molasse')
    rail(p,u*4.241,v*4.241,65.633,u*1.271,v*1.271,72.145,.249,'Lattice')
    if j%2==0:
        rail(p,u*3.611,v*3.611,68.831,u*3.611,v*3.611,74.671,.413,'Dove white')
p.vertical(0,0,75.861,85.792,.717,'Dove white',.394,n=6)
oval(p,0,0,85.956,.872,.872,.747,'Transmission lamp')
ob=p.draw('Fourvière • lattice tower',*mast,mast_angle)
ob.scale=(iron,)*3

group('11  •  The hill of Fourvière')
surface('Rosaire','64803f',.814,texture=('28432a',(2.736,3.417,.817),.021))
surface('Quai','cdbcaa',.762,texture=('907e74',(4.339,2.438,.341),.017))


def western_d(x):
    return west[1]+(x-west[0])*sin(turn)/cos(turn)


def hill(x,d):
    foot=western_d(x)
    base=9.542+.141*x+max(0,x-6.)*.281
    start=max(foot+6.961,base)
    front=max(start+5.13,15.927+x*.217)
    ridge=plateau-.691*ease((x-4.216)*.361)
    side=ease((abs(x)-9.721)*.068)
    ridge+=.381*side*cos(.347*x)+.771*side*sin(.41*x+.127*d)
    k=ease((d-start)/(front-start))
    rough=.467*sin(1.137*x+.484*d)+.319*cos(.571*x-.769*d)+.131*sin(2.36*x+1.019*d)
    cut=ease((d-27.343+.613*sin(.619*x))/12.671)
    return deck+(ridge-deck)*(k-.657*cut*k)+rough*(.149+.499*(1-k))*k*(1-k+.57*side)


def right_bank(i,j):
    x=(i-126)*.578
    front=western_d(x)
    d=front+j*(max(42.716,front+6.219)-front)/192
    return xyz(x,d,hill(x,d))


grid_mesh('Bank',252,192,right_bank,'Rosaire')
grid_mesh('Towpath',228,192,lambda i,j:xyz(*river((132-i)*.916,-span-j*.837,deck)),'Quai')
p=city_parts()
panel(p,0,0,-1.151,13.316,9.268,1.078,'Stone base')
panel(p,0,0,-.173,13.62,9.532,.181,'Lyon stone')
p.draw('Fourvière • parvis',-.114,22.441,plateau,.141)
p=city_parts()
panel(p,0,0,-1.476,3.573,3.667,1.314,'Stone base')
panel(p,0,0,-.226,3.814,3.817,.227,'Lyon stone')
p.draw('Fourvière • observatory',*mast,mast_angle)

group('12  •  The Saône')
nt=material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value=.026
water_shader=nt.nodes['Principled BSDF']
water_shader.inputs['Roughness'].default_value=.103
ramp=water_shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color=color('1c4451')
ramp.elements[1].color=color('587978')


def waves(i,j):
    u=(j-427)*.176
    v=-span*.5+(128-i)*.121
    t=sin(.884*u+.426*v)+.563*sin(.217*u-.735*v)
    h=.018*cos(.617*u+1.473*v+t)+.009*sin(1.378*u-3.187*v+t*.618)
    h+=.005*sin(6.852*v+1.736*u+.773*cos(.721*v))+.002*sin(12.83*v+1.218*u)
    return xyz(*river(u,v,h))


grid_mesh('Saône • current',256,854,waves,'Fjord')
for s in (-1,1):
    edge=-span if s<0 else 0
    p=city_parts()
    panel(p,0,edge+s*.141,-.479,147,.454,deck+.489,'Stone base')
    panel(p,0,edge+s*2.027,deck-.179,147,4.293,.204,'Lyon stone')
    panel(p,0,edge+s*.057,deck-.227,147,.537,.134,'Cut limestone')
    panel(p,0,edge-s*.067,.097,147,.251,.143,'Pearl grey')
    quay(p,'Saône • dressed quay')

group('13  •  Passerelle Pierre-Truche')
surface('Bridge red','d9492d',.411,.389,('a02721',(1.66,1.411,.866),.013))
surface('Garnet','8e2521',.392,.421,('541c1c',(.833,.479,.748),.011))
surface('Vermilion','f56538',.368,.347,('c73927',(.427,.218,.972),.014))
surface('Stay','cbc3b1',.471,.556,('9d8f80',(1.74,.617,2.117),.008))
surface('Steel grey','677177',.479,.478,('393947',(.381,1.141,.571),.017))
surface('Boardwalk','ac8260',.717,texture=('76513a',(2.415,5.241,1.324),.021))
surface('Marker','ffca63',.371,glow=3.477)
leg=-span*.867
width=.447


def level(v):
    t=-v/span
    return deck+.041+4*.431*t*(1-t)


p=city_parts()
for j in range(54):
    v=-span*j/54
    V=v-span/54
    high=level(v)
    low=level(V)
    # The balustrade follows the crown of the timber deck.
    for s in (-1,1):
        u=width*s
        panel(p,u,v,high-.111,.038,.044,.416,'Steel grey')
        rail(p,u,v,high+.274,u,V,low+.274,.031,'Stay')
        rail(p,u,v,high+.107,u,V,low+.107,.016,'Stay')
        rail(p,u,v,high+.217,u,V,low+.217,.016,'Stay')
        rail(p,u,v,high-.077,u,V,low-.077,.083,'Bridge red')
        A,B,C,D=(u,v,high),(u,V,low),(u,V,low-.217),(u,v,high-.217)
        p.add([A,B,C,D],[(0,1,2,3) if s==1 else (3,2,1,0)],'Bridge red')
        for k in (1,2):
            a=k/3
            H=high*(1-a)+low*a
            panel(p,u,v*(1-a)+V*a,H,.013,.017,.267,'Steel grey')
    p.add([(u,y,z) for u in (-width,width) for y,z in
           [(v,high),(V,low),(V,low-.214),(v,high-.214)]],
          [(0,1,5,4)],'Boardwalk')
    p.add([(u,y,z-.214) for y,z in [(v,high),(V,low)] for u in (-width,width)],
          [(0,1,3,2)],'Garnet')
    panel(p,0,v,high-.246,.996,.069,.118,'Garnet')
    if j%3==1:
        rail(p,-.461,v,high-.053,.461,v,high-.053,.021,'Marker')
quay(p,'Saône • steel and timber footway')
p=city_parts()
frieze(p,0,leg,[(-.497,2.63,1.734),(.296,2.49,1.647),(.917,2.11,1.42),
                 (1.052,2.11,1.42)],'Pearl grey')
panel(p,0,leg,1.026,2.357,1.628,.116,'Fourvière')
for s in (-1,1):
    panel(p,s*.813,leg,1.136,.431,.449,.181,'Garnet')
    p.tube((s*.821,leg,1.261),(s*.138,leg-.636,5.364),.166,'Bridge red',.108,n=8)
    heel=(s*.121,leg-.632,5.176)
    head=(s*.083,leg-1.062,7.737)
    p.tube(heel,head,.119,'Bridge red',.107,n=7)
    rail(p,s*.817,leg-.141,1.431,s*.137,leg-.753,5.388,.032,'Vermilion')
    rail(p,s*.137,leg-.753,5.388,s*.083,leg-1.172,7.663,.022,'Vermilion')
    rail(p,s*.417,leg-.376,3.711,0,leg-.581,4.764,.069,'Garnet')
    panel(p,s*.97,-span-.682,1.411,.981,1.614,.914,'Cut limestone')
    panel(p,s*.97,-span-.761,2.317,1.122,1.741,.094,'Tracery')
    for j in range(9):
        v=-2.146-2.061*j
        t=(.104+.201*j)/(head[2]-heel[2])
        start=tuple(a+t*(b-a) for a,b in zip(head,heel))
        tip=(s*width,v,level(v)-.074)
        rail(p,*start,*tip,.018,'Stay',5)
        rail(p,*start,s*1.047,-span-.143-j*.153,2.361,.021,'Stay',5)
        panel(p,s*.477,v,level(v)-.056,.139,.164,.147,'Vermilion')
        # A sleeve of constant length, coaxial with this stay.
        length=dist(tip,start)
        joint=tuple(a+.395*(b-a)/length for a,b in zip(tip,start))
        rail(p,*tip,*joint,.042,'Bridge red',5)
    panel(p,s*width,-span,level(-span)-.111,.038,.044,.416,'Steel grey')
    rail(p,s*.72,-span,deck,s*.72,-span,deck+.724,.087,'Steel grey')
    panel(p,s*.661,.237,deck,.381,.712,.247,'Cut limestone')
panel(p,0,leg-.983,7.614,.387,.271,.156,'Bridge red')
p.vertical(0,leg-1.074,7.746,7.811,.047,'Garnet',n=8)
oval(p,0,leg-1.074,7.824,.067,.062,.056,'Transmission lamp',6)
quay(p,'Pierre-Truche • single forked mast')

group('14  •  The twenty-four columns')
surface('Courthouse • piers','efe2ce',.767,texture=('b7a795',(1.413,1.137,.846),.017))
surface('Courthouse • wall','cfbca5',.772,texture=('978972',(1.311,.471,.923),.023))
surface('Courthouse • trim','f7e8d1',.763,texture=('cec2aa',(.861,1.276,.611),.013))
surface('Courthouse • door','78513b',.717,texture=('472921',(4.131,2.187,.416),.011))
surface('Courthouse • glass','f4c270',.327,.221,('895937',(1.617,1.338,.417),.011),glow=.933)
surface('Lantern','ffeca6',.338,glow=3.377)
palais=(-.141,4.12)
law=.123
shadows=Random(6825)


def court(p,label,u=0,v=0,z=0,a=0):
    ob=quay(p,label,palais[0]+u*law,palais[1]+v*law,deck+z*law,a)
    ob.scale=(law,)*3
    return ob


def pediment(p,x,y,z,w,m):
    polygon(p,[(x-w*.5,z),(x+w*.5,z),(x,z+w*.212)],y,w*.151,m)
    for s in (-1,1):
        rail(p,x+s*.581*w,y-.128,z,x,y-.128,z+w*.229,w*.047,'Courthouse • trim',4)
    panel(p,x,y-.031,z-.143,w*1.141,.411,.221,'Courthouse • trim')


p=city_parts()
panel(p,0,27.361,-.427,84.983,44.241,23.342,'Courthouse • wall')
panel(p,0,22.684,-.133,85.327,54.131,6.117,'Courthouse • piers')
for j in range(6):
    panel(p,0,-4.466,j*.856,85.387,.387,.547,'Courthouse • wall')
panel(p,0,22.681,5.433,85.617,54.711,.637,'Courthouse • trim')
for i in range(23):
    x=(i-11)*3.554
    if 4<i<18: continue
    arch(p,x,-4.711,.736,2.117,3.874,1.044,'Bell shadow',9)
    archivolt(p,x,-4.871,3.566,1.083,1.122,.173,.186,'Courthouse • trim',8)
for j in range(3):
    u=(j-1)*22.134
    arch(p,u,5.211,5.927,5.137,10.714,2.567,'Courthouse • door')
    archivolt(p,u,4.871,14.073,2.568,2.603,.396,.316,'Courthouse • trim')
    for s in (-1,1):
        panel(p,u+1.371*s,5.093,6.181,2.031,.216,7.691,'Courthouse • glass')
        for x in (u+s*6.17,u+s*9.047):
            pane(p,x,5.211,7.241,2.184,6.476,'Courthouse • glass')
            pediment(p,x,5.144,13.971,2.673,'Courthouse • wall')
for z,w,L,h,m in [(18.962,85.37,54.324,1.327,'Courthouse • piers'),
                  (20.251,86.171,54.617,.881,'Limestone'),
                  (21.117,86.811,55.741,.712,'Tracery'),
                  (21.748,85.437,54.137,1.981,'Courthouse • wall'),
                  (23.691,85.778,54.631,.443,'Courthouse • trim')]:
    panel(p,0,22.671,z,w,L,h,m)
for j in range(42):
    panel(p,(j-20.5)*1.961,-5.071,20.678,.814,.641,.864,'Limestone')
frieze(p,0,22.971,[(23.918,83.719,51.471),(27.916,63.173,17.419)],'Rhone slate')
for j in (-1,0,1):
    u=j*17.719
    lathe(p,u,22.736,[(27.646,7.314),(28.776,7.119),(30.137,4.417),(30.618,1.231)],
          'Smoky lead',12)
for k in range(3):
    for i in range(8):
        z=2.026*k+.253*i
        y=-19.963+5.313*k+i*.519
        panel(p,0,y,-.173,46.237-1.004*k,.661,z+.389,'Limestone')
        panel(p,0,y,z+.186,46.249-1.004*k,.747,.064,'Courthouse • trim')
    panel(p,0,-15.314+k*5.313,-.171,46.214-1.004*k,1.789,2.207+2.026*k,'Courthouse • trim')
    for s in (-1,1):
        panel(p,s*(23.063-.489*k),-17.509+5.313*k,0,.84,5.421,2.017+2.026*k,'Courthouse • piers')
court(p,'Palais de justice • steps and peristyle')

for i in range(24):
    p=city_parts()
    panel(p,0,0,5.921,2.323,2.319,.477,'Courthouse • piers')
    lathe(p,0,0,[(6.361,1.163),(6.728,1.163),(6.831,.979),(7.127,1.051),
          (7.316,.914),(11.12,.867),(17.33,.731),(17.497,.866),
          (17.616,.791),(18.12,.918),(18.69,1.094)],'Courthouse • piers',12)
    for j in range(8):
        a=j*pi/4
        u,v=cos(a),sin(a)
        rail(p,.772*u,.772*v,17.781,1.147*u,1.147*v,18.524,.193,'Courthouse • trim')
    panel(p,0,0,18.613,2.464,2.413,.447,'Courthouse • trim')
    court(p,'Palais de justice • Corinthian column',(i-11.5)*3.554,-2.366)
for s in (-1,1):
    p=city_parts()
    for j in range(11):
        u=(j-5)*3.833
        if j in (0,10):
            arch(p,u,-.317,.118,2.764,5.034,1.318,'Courthouse • door',8)
        else:
            pane(p,u,-.183,1.414,2.137,2.994,'Bell shadow')
        pane(p,u,-.067,7.183,2.19,6.724,shadows.choice(['cool','amber','smoke']))
        pane(p,u,-.067,15.843,2.021,2.173,shadows.choice(['curtain','smoke','smoke']))
        pediment(p,u,-.237,13.941,2.862,'Limestone')
    court(p,'Palais de justice • side windows',s*42.497,27.344,0,s*pi/2)

group('15  •  River shuttles')
surface('Teak','b66f3f',.647,texture=('704129',(1.284,4.127,3.127),.012))
surface('Mahogany','954127',.424,.172,('58241f',(.829,3.883,3.633),.014))
surface('Bow stripe','9a2b26',.421,.228,('602123',(.719,1.812,3.414),.011))
surface('Cabin roof','fff6df',.381,.461,('bec9cb',(2.281,1.631,.414),.013))
surface('Port glass','366574',.307,.451,('122232',(.634,2.416,2.671),.011))
surface('Reading light','c4965d',.314,.278,('492824',(.746,2.134,1.712),.013),glow=.612)
surface('Hull blue','16415b',.422,.237,('0b253b',(.491,2.194,1.137),.013))
surface('French blue','204590',.721,texture=('153067',(1.117,1.476,2.623),.012))
surface('French red','e94d41',.761,texture=('af2823',(2.346,2.137,.613),.011))


def flag(label,x,d,z,w,a):
    tricolour(label,x,d,z,w,['French blue','Dove white','French red'],a,vertical=True)


def shuttle(u,v,a,scale,hull,shade,terrace):
    # A planked stern, hard chine and a flaring bow. Keep the stem
    # below the surface wherever a short wave can pass beneath it.
    p=city_parts()
    angle=turn+a
    front=[(-9.63,1.337,.97),(-9.213,2.051,.947),(-7.463,2.246,.877),
           (3.336,2.241,.847),(5.241,2.131,.961),(7.343,1.688,1.183),
           (8.971,.847,1.493),(9.766,.123,1.746)]
    def outline(j,s,i):
        x,b,h=front[j]
        X,W,Z=[(.918,.622,-.771),(.956,.873,-.116),(.976,.968,.313),
               (.987,.994,.581),(1,1,h),(.988,.961,h+.117)][i]
        return x*X,s*b*W,Z
    for s in (-1,1):
        for j in range(len(front)-1):
            for i,m in enumerate(['Bow stripe',hull,hull,'Dove white','Mahogany']):
                points=[outline(j,s,i),outline(j+1,s,i),outline(j+1,s,i+1),outline(j,s,i+1)]
                p.add(points,[(0,1,2,3) if s<0 else (3,2,1,0)],m)
            A,B=outline(j,s,5),outline(j+1,s,5)
            rail(p,*A,*B,.083,'Teak')
            rail(p,*outline(j,s,2),*outline(j+1,s,2),.067,'Wrought iron')
            if j<2 or j>=4:
                n=3 if j else 1
                for i in range(n+1):
                    X,Y,H=(A[q]+i*(B[q]-A[q])/n for q in range(3))
                    p.vertical(X,Y,H-.041,H+.786,.047,'Stay',n=5)
                for z in (.316,.753):
                    rail(p,A[0],A[1],A[2]+z,B[0],B[1],B[2]+z,.048,'Stay')
        for x in (-6.896,3.117,5.743):
            b=2.413 if x<5 else 2.126
            p.vertical(x,s*b,.251,.973,.143,'Cabin roof',.134,n=6)
    for j in (0,7):
        p.add([outline(j,s,i) for s in (-1,1) for i in range(6)],
              [tuple(range(6))+tuple(range(11,5,-1))],hull)
    for j in range(len(front)-1):
        p.add([outline(i,s,5) for i in (j,j+1) for s in (-1,1)],[(0,2,3,1)],'Teak')
    panel(p,-.31,0,.911,12.076,3.718,.481,'Dove white')
    panel(p,-.31,0,1.343,11.993,3.643,1.614,'Port glass')
    for h,W,H,m in [(1.344,3.913,.162,'Mahogany'),(2.927,3.937,.136,'Teak'),
                    (3.046,4.136,.226,'Cabin roof')]:
        panel(p,-.331,0,h,12.741,W,H,m)
    for s in (-1,1):
        y=1.871*s
        for j in range(10):
            x=-6.249+j*1.324
            panel(p,x,y,1.37,.146,.186,1.663,'Mahogany' if j%3 else 'Cabin roof')
            if j<9:
                pane(p,x+.662,y+.027*s,1.497,1.14,1.426,
                     'Reading light' if (j+int(s))%4 else 'Port glass')
        for j in (-2,-1,0,1,2):
            panel(p,s*5.996-.31,.817*j,1.41,.169,.124,1.617,'Teak')
    for x in (-8.687,-7.711):
        panel(p,x,0,1.114,.447,3.318,.404,'Teak')
        panel(p,x-.181,0,1.486,.116,3.311,.489,shade)
    panel(p,4.976,0,3.266,2.333,2.948,.887,'Port glass')
    panel(p,4.972,0,4.136,2.69,3.298,.167,'Cabin roof')
    p.vertical(4.132,0,4.233,5.646,.067,'Wrought iron',n=6)
    p.vertical(4.132,0,5.614,5.777,.103,'Marker',n=5)
    panel(p,-2.317,.419,3.291,1.553,.687,.347,'Steel grey')
    for s in (-1,1):
        for j in range(7):
            x=-5.833+j*1.393
            p.vertical(x,s*1.826,3.187,4.011,.044,'Stay',n=4)
        rail(p,-5.833,s*1.826,4.017,2.613,s*1.826,4.017,.047,'Stay')
    if terrace:
        for x in (-5.083,-3.141,-1.176,.781):
            panel(p,x,0,3.347,.746,2.714,.391,shade)
            panel(p,x-.331,0,3.747,.146,2.721,.397,'Dove white')
        panel(p,-2.017,0,4.711,7.814,3.617,.116,shade)
        for x in (-5.896,1.811):
            for s in (-1,1):
                p.vertical(x,s*1.723,3.243,4.733,.048,'Stay',n=5)
    else:
        for j in range(6):
            panel(p,-5.383+j*1.387,-.431,3.261,1.117,1.318,.137,shade)
    p.vertical(-9.214,0,.911,3.237,.068,'Stay',n=5)
    ob=quay(p,'Saône • vaporetto',u,v,0,a)
    ob.scale=(scale,)*3
    X,D,Z=river(u,v,0)
    flag('Vaporetto • tricolour',*move(X,D,angle,-9.214*scale,0),3.213*scale,1.576*scale,angle+pi+.218)
    lamp('Cabin • amber',xyz(*move(X,D,angle,-2.613*scale,-6.483*scale),1.473*scale),
         6.87,.547,'ffb36b',xyz(X,D,.371))


shuttle(-9.463,-2.601,pi-.063,.239,'Hull blue','Teak',False)
shuttle(-5.242,-11.417,-.181,.227,'Bow stripe','Bow stripe',True)
shuttle(22.367,-5.242,pi+.146,.184,'Hull blue','Teak',False)

group('16  •  Quais Romain-Rolland and Fulchiron')
lime=[
    ('Apricot','f49a66','bf6751'),('Penitents • rose','de725c','9e483b'),
    ('Warm cream','ffe5ab','deb783'),('Milk white','fff2d9','d8c1a4'),
    ('Pale yellow','efd281','c59a53'),('Biscuit','d7bc9a','a78061'),
    ('Grey green','b9c7af','86957d'),('Peach','f2b299','bc8068'),
    ('Rose plaster','db8464','ac5445'),('Golden ochre','ffbf69','c7833f'),
    ('Powder','b2c0c5','767e85'),('Yellow stone','fbdaa6','d5a779'),
    ('Lyons • red','bb5b45','913e35'),('Blush','fab49b','bf8378')]
for name_,light,dark in lime:
    surface(name_,light,.761,texture=(dark,(2.174,1.959,1.381),.017))
surface('Lead trim','8c8a8f',.564,.389,('545563',(.431,1.267,1.437),.014))
surface('Jade shutter','486a63',.637,texture=('243b39',(.618,.831,3.187),.017))
surface('Bone shutter','b4ad9d',.749,texture=('7d7365',(.619,.427,3.727),.017))
surface('Bleached blue','82949f',.712,texture=('485362',(.911,.681,3.491),.019))
surface('Umber','734431',.757,texture=('38251e',(2.367,2.741,.632),.017))
surface('Colonnade • gold','d0ac78',.742,texture=('926338',(1.713,2.269,.813),.014))
surface('Warm shop','f2b765',.364,.211,('8b411f',(1.547,1.116,.471),.009),glow=1.384)
surface('Cafe linens','f4d59c',.734,texture=('c78851',(1.741,1.218,.748),.019))
surface('Red wine','a33635',.728,texture=('762224',(1.471,1.417,2.643),.019))
surface('Ivory','fff6df',.72,texture=('eadab7',(1.711,1.441,1.737),.018))
surface('Rose trim','b7624b',.762,texture=('863d32',(1.472,.681,1.342),.017))
surface('Iron glass','534b48',.357,.231,('1f2634',(.881,4.431,2.154),.012))
surface('Dawn glass','bd936e',.391,.184,('3a2823',(2.147,4.916,1.248),.008),glow=.318)
walls=[row[0] for row in lime]
tiles=['Rose tiles','Clay tiles','Tuiles','Tuiles','Rose tiles','Penitents • slate']
glazing=['Iron glass','Dawn glass','amber','curtain','smoke','smoke','cool','Iron glass']
homes=Random(57311)
flowerboxes=[]
lights=[]


def shutters(p,x,y,z,w,h,m,body,detail,closed=False):
    pane(p,x,y-.013,z-.021,w+.101,h+.061,m)
    pane(p,x,y-.021,z,w,h,body)
    panel(p,x,y-.031,z-.047,w+.114,.091,.059,'Limestone')
    if closed:
        for side in (-1,1):
            panel(p,x+w*.261*side,y-.037,z,w*.476,.051,h,m)
    elif detail:
        panel(p,x,y-.036,z+.021,.027,.051,h-.017,'Dove white')
        panel(p,x,y-.034,z+h*.657,w,.041,.029,m)
        for side in (-1,1):
            panel(p,x+w*.793*side,y-.041,z,w*.489,.071,h,m)
            for b in (.147,.781):
                panel(p,x+w*.793*side,y-.071,z+b*h,w*.467,.041,.029,'Lead trim')


def wrought(p,x,y,z,w):
    panel(p,x,y-.149,z,w+.163,.369,.087,'Limestone')
    n=max(7,round(10*w))
    for j in range(n):
        u=x+w*(j/(n-1)-.5)
        panel(p,u,y-.289,z+.067,.021,.022,.348,'Wrought iron')
    for h in (.192,.391):
        panel(p,x,y-.289,z+h,w+.037,.033,.038,'Wrought iron')
    for s in (-1,1):
        panel(p,x+s*w*.497,y-.124,z+.395,.037,.357,.031,'Wrought iron')


def awning(p,x,y,z,w,m):
    for i in range(11):
        u=x+w*(i/11-.5)
        U=u+w/11
        p.add([(u,y,z),(U,y,z),(U,y-.441,z-.167),(u,y-.441,z-.167),
               (u,y-.441,z-.258),(U,y-.441,z-.258)],
              [(0,3,2,1),(3,4,5,2)],m if i%2==0 else 'Ivory')


def lucarne(p,x,rows,wall,cover):
    # A gabled dormer. Each cheek and both valleys end where the
    # dormer meets the inclined plane of the main roof.
    (z,_,depth),(top,_,cap)=rows
    run=(depth-cap)*.5
    slope=(top-z)/run
    sill=z+.146*(top-z)
    eave=sill+min(.452,.57*(top-z))
    peak=eave+min(.194,.238*(top-z))
    front=-depth*.5+.146*run
    def back(h):
        return -depth*.5+(h-z)/slope
    a=.259
    polygon(p,[(x-a,sill-.022),(x+a,sill-.022),(x+a,eave-.012),(x,peak-.012),(x-a,eave-.012)],
            front,back(peak)-front,wall)
    # Extend the eaves past the gable, without protruding through the ridge.
    for side in (-1,1):
        u=x+side*(a+.046)
        h=eave-.046*(peak-eave)/a
        edge=[(x,front-.046,peak),(u,front-.046,h),(u,back(h),h),(x,back(peak),peak)]
        p.add(edge,[(0,1,2,3) if side>0 else (3,2,1,0)],cover)
        p.tube(edge[0],edge[1],.026,cover,n=5)
        p.tube(edge[2],edge[3],.019,'Lead trim',n=5)
    p.tube((x,front-.059,peak),(x,back(peak),peak),.027,cover,n=6)
    H=eave-sill
    pane(p,x,front-.014,sill+.122*H,.347,.814*H,'Iron glass')
    panel(p,x,front-.022,sill+.105*H,.026,.031,.855*H,'Dove white')
    panel(p,x,front-.037,sill+.023*H,.421,.107,.099*H,'Limestone')


def wing(u,v,w,L,h,m,roof,n,stories,i):
    p=city_parts()
    panel(p,0,0,-.183,w,L,h+.184,m)
    pitch=h/stories
    panel(p,0,0,.027,w+.091,L+.112,pitch,'Cut limestone' if i%2 else 'Limestone')
    panel(p,0,0,pitch-.021,w+.128,L+.149,.103,'Limestone')
    panel(p,0,0,h-.179,w+.123,L+.128,.097,'Courthouse • trim')
    panel(p,0,0,h-.09,w+.263,L+.281,.123,'Limestone')
    if i%4 in (0,3):
        panel(p,0,0,h-pitch+.019,w+.101,L+.114,.073,'Limestone')
    rise=homes.uniform(.183,.264)*L
    rows=[(h+.027,w+.217,L+.314),(h+rise,w*.718,.153)]
    frieze(p,0,0,rows,roof)
    roof_trim(p,rows,1,roof,metal=roof=='Rhone slate')
    for k in range(2 if i%3==0 else 1):
        x=(.293 if k==0 else -.314)*w
        y=homes.uniform(.263,.539)
        panel(p,x,y,h,.277,.414,rise+.322,'Rose trim')
        panel(p,x,y,h+rise+.261,.348,.457,.086,'Tracery')
        for s in (-1,1):
            p.vertical(x,y+s*.116,h+rise+.291,h+rise+.481,.073,'Tuiles',n=5)
    for j in range(2 if i%3==1 else 1):
        x=((j-.5)*.371*w) if i%3==1 else -.074*w
        lucarne(p,x,rows,m,roof)
    quay(p,'Saône • rendered frontage',u,v,deck)
    p=city_parts()
    y=-L/2
    b=w/n
    pane_colour=homes.choice(['Jade shutter','Bone shutter','Umber','Bleached blue','Limestone'])
    for j in range(n):
        x=(j-(n-1)*.5)*b
        opening=.689*b
        arch(p,x,y-.068,.059,opening,pitch*.843,opening*.489,'Warm shop' if j else 'Umber')
        archivolt(p,x,y-.144,pitch*.843+.059-opening*.489,opening/2,opening*.489,
                  .041,.087,'Colonnade • gold',7)
        for a in (-1,0,1):
            panel(p,x+a*.478*opening,y-.081,.041,.033,.069,pitch*.687,'Umber')
        if j and i%2==1:
            awning(p,x,y-.104,pitch-.081,b*.967,'Red wine' if i%4 else 'Jade shutter')
        for k in range(1,stories):
            balcony=k==1 and i%4 in (2,3)
            z=pitch*k+(.113 if balcony else .209*pitch)
            H=.827*pitch-(z-pitch*k)
            W=min(b*.447,.382*pitch)
            shutters(p,x,y,z,W,H,pane_colour,homes.choice(glazing),True,homes.random()<.094)
            if not balcony and (3*i+2*j+k)%7==0:
                panel(p,x,y-.114,z-.063,W+.095,.169,.093,'Rose trim')
                flowerboxes.append((*river(u+x,v+y-.117,deck+z+.028),i%4))
        if i%4 in (2,3) and j%2: wrought(p,x,y,pitch,.787*b)
    for s in (-1,1):
        panel(p,s*w*.471,y-.061,.173,.051,.121,h-.113,'Lead trim')
    quay(p,'Saône • balcony windows',u,v,deck)
    p=city_parts()
    n=max(3,round(L/.814))
    for j in range(n):
        x=(j-(n-1)*.5)*L/n
        for k in range(stories):
            shutters(p,x,0,pitch*(k+.218),.316,pitch*.611,pane_colour,
                     homes.choice(glazing),False)
    quay(p,'Saône • return windows',u+w/2,v,deck,pi/2)
    lights.append((u,v+y-.742,deck+.897))


for s in (-1,1):
    u=6.362 if s<0 else 5.812
    for i,(W,H,m,n,sill) in enumerate([
            (3.161,4.136,'Golden ochre',4,4),(3.937,5.117,'Apricot',5,5),
            (3.471,4.596,'Warm cream',4,4),(4.677,5.431,'Blush',5,5),
            (3.624,5.149,'Penitents • rose',4,5),(3.717,4.217,'Pale yellow',4,4),
            (4.812,5.173,'Milk white',6,5),(4.047,5.711,'Rose plaster',5,5),
            (5.176,5.793,'Powder',6,5),(4.711,5.318,'Apricot',5,5)]):
        depth=homes.uniform(3.117,4.793)
        if s>0:
            m=walls[(i*3+5)%len(walls)]
            H*=.673 if i<3 else .863
            if i<3: sill-=1
        X=s*(u+W/2)
        wing(X,3.573+depth/2+homes.uniform(-.124,.227),W-.173,depth,H,m,
             ('Rhone slate' if i==4 and s>0 else homes.choice(tiles)),n,sill,i+(1 if s>0 else 0))
        u+=W+(.847 if i in (2,5,9) else .131)

group('17  •  Lyonnais • rolling hills and terraces')
woods=['456448','6a8442','35513e','536743','8c994f','4b7345']
ridge('Monts du Lyonnais',59171,58.461,.491,.884,.461,woods,trees=670)
ridge('Saint-Just',49511,51.143,.911,1.273,.318,woods,trees=553)


def outside(x,d):
    return (hill(x,42.716)-.091-.198*(d-42.716)
            -.073*max(0,d-53)**2+.83*ease((abs(x)-7.4)*.091))


skyline=District('Far mansards • Sainte-Foy',583,.361)
# The same air as on the houses that stand on it. Without it the slope shows as a black line on the last tab.
grid_mesh('Wooded ridge • hillside streets',136,44,
          lambda i,j: xyz(i-68,40.727+j*.537,outside(i-68,40.727+j*.537)),skyline.tone('Rosaire'))
suburbs=District('Saint-Just • rooftops',313,.216)
streets=District('Vieux Lyon • traboules',1142,.122,spaced_dormers=True)
town=Random(54812)
belfries=[(-42.41,17.14,5.814,1.371),(-26.38,14.98,4.912,1.274),
          (-14.813,19.72,4.347,1.147),(22.073,28.116,4.119,.961),
          (32.419,36.174,4.312,1.462),(44.182,29.114,4.687,1.133)]


def rooftops(d,w,h,pitch):
    x=-56
    lane=skyline if d>42 else suburbs if d>21 else streets
    while x<55:
        W,L=w*town.uniform(.747,1.119),w*town.uniform(.681,.794)
        X=x+.5*W
        x+=W+town.uniform(.178,.644)
        D=d+town.uniform(-.237,.211)
        u,v=river_frame(X,D)
        if v<10.217: continue
        z=outside(X,D) if d>42 else hill(X,D)
        # The long wooded saddle behind the church drops away into
        # the city. The slopes east of the observatory are built up.
        if -8.232<X<12.543 and 8<D<37: continue
        lower=1-.392*ease((13.11-abs(X))*.223)
        H=h*town.uniform(.749,1.14)*lower
        tile=town.choice(tiles)
        m=town.choice(walls)
        a=town.uniform(-.113,.171)
        style=town.choice(['hip','hip','gable'])
        slope=town.uniform(.169,.248)
        stacks=town.randrange(1,3)
        # Leave space for the corners of a turned roof in its plot.
        c,t=cos(a),abs(sin(a))
        W=min(W,(W-L*t)/c)
        L=min(L,(pitch-2*abs(D-d)-.211-W*t)/c)
        if v<8.883+.5*(W*abs(sin(a-turn))+L*cos(a-turn)): continue
        if any(abs(X-u)<.5*(W*c+L*t)+.846*b and abs(D-y)<.5*(L*c+W*t)+.846*b
               for u,y,_,b in belfries): continue
        lane.house(X,D,z-.437,W,L,H+.437,3,m,tile,a,style=style,
                   rise=L*slope,bays=4,chimneys=stacks,
                   dormers=d<21 and int(x)%3==0,roof_detail=d<21)


terraces=[(52.37,2.134,1.619),(49.724,2.473,1.914),(46.817,2.896,1.843),
              (43.327,3.279,2.123),(40.176,3.487,2.186),(36.676,3.893,2.314),
              (32.717,3.824,2.17),(28.643,4.213,2.281),(24.419,4.347,2.389),
              (20.327,4.173,2.473),(16.114,4.646,2.519),(11.264,4.814,3.121),
              (6.614,4.873,3.557),(1.944,5.12,3.539),(-2.916,5.247,3.746),
              (-7.916,5.172,4.138),(-12.619,5.083,4.354),(-17.414,5.117,4.813)]
for d,w,h in terraces:
    rooftops(d,w,h,min(abs(d-y) for y,_,_ in terraces if y!=d))
for i,(x,d,H,W) in enumerate(belfries):
    suburbs.lantern(x,d,hill(x,d)-.343,H,W,'Warm cream','Bronze green',rot=.131,dome=i%3==0)

p=city_parts()
for s in (-1,1):
    panel(p,0,s*4.673,-.193,13.546,.141,.288,'Cut limestone')
    panel(p,0,s*4.663,.087,13.596,.172,.081,'Tracery')
    panel(p,6.737*s,0,-.181,.141,9.314,.277,'Cut limestone')
    panel(p,6.737*s,0,.092,.173,9.361,.081,'Tracery')
for j in range(19):
    u=(j-9)*.719
    panel(p,u,-4.738,-1.278,.159,.311,1.437,'Limestone')
p.draw('Fourvière • belvedere',-.114,22.441,plateau,.141)

group('18  •  Rosary gardens')
# A short, wide crown above a walking-height understory. Large figures
# of leaflets are reserved for the trees nearest the camera.
wood=Random(67125)
twigs=Random(42937)
greens=['182e24','365932','497139','668431','87a43b','a4ba43',
        '425c27','799732','9cbb4a','c5a838','db903d','30604f','94a751']
crowns=Batch([foliage('Lime leaf '+str(j),m) for j,m in enumerate(greens)])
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
    span = TreeSpan(x, d, z, crowns, branches)
    base=Vector((x,d,z-.071))
    fork=base+Vector((.021,-.008,.383))*h
    branches.tube(base,fork,.028*h,'Umber',.017*h,n=7)
    shade=wood.choice([(2,7,5),(6,4,9),(3,9,10)]) if yellow else wood.choice([
        (0,1,7),(0,6,4),(1,2,4),(6,3,8),(1,6,2),(0,11,12)])
    fine=-139<d<8 and abs(x)<22
    n=21 if d< -119 else 15 if fine else 10
    for j in range(n):
        a=j*2.399+wood.uniform(-.19,.211)
        level=(j+.5)/n
        w=spread*(.477+sin((level+.1)*pi)*.47)*wood.uniform(.151,.231)
        tip=base+Vector((.026+w*cos(a),-.008+w*sin(a),.459+.429*level))*h
        joint=fork.lerp(tip,.462)+up*.034*h
        if j%2==0 or fine:
            branches.tube(fork,joint,h*.012,'Umber',h*.007,n=5)
            branches.tube(joint,tip,h*.007,'Umber',h*.003,n=5)
        r=wood.uniform(.146,.191)*h*(.797 if d< -119 else 1)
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
    branches.draw('Crown clusters • branches',0,0,0)
    branches=city_parts()
    crowns.flush('Crown clusters')['breeze']=.342


gardener=Random(31932)
for row in range(9):
    for i in range(14):
        x=(i-6)*1.537+gardener.uniform(-.457,.487)+(row%2)*.763
        d=9.413+.231*x+1.244*row+gardener.uniform(-.484,.371)
        u,v=river_frame(x,d)
        if v<(10.242 if abs(u)<5.78 else 8.263): continue
        a,b=move(0,0,-.141,x+.114,d-22.441)
        if abs(a)<6.811 and abs(b)<5.212: continue
        if hypot(x-mast[0],d-mast[1])<2.261: continue
        z=hill(x,d)
        ceiling=5.711+gardener.uniform(-.314,.471)
        if x< -5.2 or x>10.314: ceiling+=1.724
        H=min(gardener.uniform(2.321,3.753),ceiling-z)
        tree(x,d,z-.197,H,1.313,gardener.random()<.227)
    if row in (3,8): leaves_flush()
for j in range(39):
    x=gardener.choice([-1,1])*gardener.uniform(10.283,24.74)
    d=gardener.uniform(7.271,21.814)+.243*x
    u,v=river_frame(x,d)
    if v<8.474: continue
    tree(x,d,hill(x,d)-.174,gardener.uniform(2.847,4.747),1.361,j%5==2)
leaves_flush()
for s in (-1,1):
    for j in range(13):
        u=s*(5.77+j*3.661+gardener.uniform(-.307,.431))
        H=gardener.uniform(2.143,3.243)
        tree(*river(u,1.216,deck),H,1.081,j%4==2)
leaves_flush()

group('19  •  The landing places')
surface('Linen','fff1d2',.752,texture=('f3d793',(2.1,2.944,1.12),.018))
surface('Mustard','f5b639',.726,texture=('cf7718',(2.395,2.183,3.388),.017))
surface('Green cloth','547c58',.738,texture=('245039',(3.582,2.416,1.678),.017))
surface('Auburn','a05631',.741,texture=('60422d',(5.461,3.674,.429),.019))
surface('Buttercream','e7c886',.736,texture=('b48d55',(1.17,.611,3.678),.019))
surface('Asphalt','8e857e',.782,texture=('595155',(3.411,3.161,.88),.013))
surface('Road paint','f5e5c5',.726,texture=('aa9f91',(2.358,1.191,.913),.018))
market=Random(47312)

def cafe_table(p,x,y,paint,detail):
    p.vertical(x,y,0,.317,.036,'Wrought iron',n=5)
    p.vertical(x,y,.299,.342,.251,'Linen',n=9)
    p.vertical(x,y,.327,.479,.043,'Enamel',.024,n=5)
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
    p.vertical(x,y,0,z,.031,'Umber',n=6)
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



def light(x,d,z,h=1.374,a=turn,twin=False):
    p=city_parts()
    lamp_post(p,0,0,.021,h,h*.524,twin)
    p.draw('Saône • gaslights',x,d,z,a)
    lamp('Saône • lantern glow',xyz(x,d,z+h*.796),8.94*h,.417,'ffba69')


def boulevard(x,d,z,a,w,L):
    p=city_parts()
    panel(p,0,0,-.097,L,w,.134,'Asphalt')
    for s in (-1,1):
        panel(p,0,s*(w*.5+.017),-.031,L,.127,.131,'Lyon stone')
        panel(p,0,s*(w*.5-.197),.034,L,.041,.011,'Road paint')
    for j in range(int(L/1.768)-1):
        if abs(j-int(L/3.536))<2: continue
        panel(p,(j+1)*1.768-L*.5,0,.036,.719,.041,.012,'Road paint')
    p.draw('Saône • roadway',x,d,z,a)


def landing(u,v,h,side):
    # A few steps above the little mooring ledge. The upper flight
    # is supported on the quay and the bottom step meets the landing.
    p=city_parts()
    panel(p,0,0,-.386,5.947,1.137,.677,'Stone base')
    panel(p,0,0,.247,6.084,1.236,.113,'Lyon stone')
    for j in range(16):
        x=-2.818+j*.177
        z=.357+(h-.319)*(1-j/16)
        panel(p,x,0,.347,.182,1.117,z-.316,'Cut limestone')
        panel(p,x,0,z,.193,1.151,.042,'Limestone')
        if j%3==0:
            panel(p,x,-.516,z,.044,.043,.347,'Steel grey')
    rail(p,-2.818,-.516,h+.369,-.163,-.516,.783,.031,'Wrought iron')
    for x in (.267,2.771):
        p.vertical(x,-.416,.361,.566,.081,'Wrought iron',n=6)
        p.vertical(x,-.416,.537,.579,.111,'Wrought iron',n=6)
    quay(p,'Saône • stone landing',u,v,0,0 if side>0 else pi)


landing(-18.764,-.621,deck,1)
landing(10.82,-.621,deck,1)
landing(-31.643,-span+.621,deck,-1)

for side in (-1,1):
    v=0 if side>0 else -span
    gaps=[(-2.033,2.033),(-30.717,-27.961)] if side<0 else [
          (-22.641,-20.934),(-.941,.941),(7.146,8.731)]
    p=city_parts()
    # Recess the iron rails just inside the line of the coping. On the
    # near side the gaps coincide with the landings and the bridge.
    h=.337 if side>0 else .247
    y=v+side*.117
    for j in range(86):
        x=(j-50)*1.141
        if any(a-.573<x<b+.573 for a,b in gaps): continue
        panel(p,x,y,deck+.011,.033,.034,h,'Wrought iron')
        for H in (.357*h,h):
            panel(p,x,y,deck+H,1.168,.027,.019,'Steel grey')
        if side>0 and abs(x)<29:
            panel(p,x,-.168,.117,.146,.099,deck-.273,'Umber')
            panel(p,x,-.179,.771,.157,.113,.071,'Wrought iron')
        if j%4==1:
            p.vertical(x,y,deck,deck+h+.047,.077,'Wrought iron',.044,n=6)
            p.vertical(x,y,deck+h,deck+h+.068,.066,'Dusk brass',n=5)
    quay(p,'Saône • ironwork')
    if side>0:
        points=[-43.717,-37.601,-31.417,-25.131,-19.734,-14.571,-9.336,-3.72,
                 2.767,7.182,12.541,17.773,23.343,28.372,33.772,39.138]
    else:
        points=[-46.742,-40.077,-34.413,-27.732,-22.579,-16.831,-8.743,-3.119,
                3.431,9.127,15.217,20.764,26.218]
    for x in points:
        light(*river(x,v+side*.474,deck),1.493 if side>0 else 1.13,
              turn,side>0 and abs(x)<9.817)
    for x in (-36.651,-24.814,-18.036,-13.817,-8.011,8.411,19.614,26.441):
        if -19<x< -4 and side<0: continue
        p=city_parts()
        for i in range(4):
            panel(p,0,(i-1.5)*.071,.177,1.016,.054,.027,'Teak')
            panel(p,0,.117,.267+i*.067,1.014,.034,.054,'Teak')
        for s in (-1,1):
            panel(p,s*.37,.119,.019,.051,.051,.443,'Wrought iron')
            panel(p,s*.37,-.099,.019,.047,.047,.183,'Wrought iron')
        quay(p,'Saône • bench',x,v+side*.541,deck,pi if side<0 else 0)

for u,k in [(-23.842,1),(-15.172,0),(-12.729,2),(-7.262,0),(7.832,2),(12.492,0),
            (15.937,1),(22.482,2),(24.682,2),(31.679,1)]:
    p=city_parts()
    cafe_table(p,0,0,'Teak',False)
    umbrella(p,0,.174,1.21,.814,['Cafe linens','Green cloth','Red wine'][k])
    ob=quay(p,'Saône • terrace',u,2.511,deck+.018)
    ob.scale=(.743,)*3

coats=['bd362b','754457','4d553d','364068','fcaf46','fff3da','689098','2d566a','bbe4c2']
visitors=[]
for v,u,n in [(-1.831,.193,1),(-3.781,-.06,2),(-6.811,-.077,2),(-8.511,.124,1),
              (-11.24,.021,2),(-13.842,.098,2),(-16.479,-.113,1),(-19.343,.026,2),
              (-21.142,.171,1),(-22.872,-.116,2),(-23.764,.081,1)]:
    visitors.append((*river(u,v,level(v)),n))
pots=[-21.113,-16.142,-8.832,-3.436,.957,3.029,9.512,11.667,14.661,18.246]
occupied=[]
for i in range(46):
    for v,b in [(market.uniform(.567,1.979),0),(market.uniform(.719,1.893),-span)]:
        u=market.uniform(-42 if b else -35,21 if b else 33)
        if abs(u)<2.866 and v>1.421: continue
        if b and u> -2.1: continue
        n=market.choice((1,2,2,3))
        if not b and any(abs(x-u)<.571 for x in pots): v=max(v,1.713)
        y=b-v if b else max(.964,v)
        if any(hypot(u-x,y-Y)<.372 for x,Y in occupied): continue
        occupied.append((u,y))
        visitors.append((*river(u,y,deck+.026),n))
strollers('Saône • the afternoon walk',481,visitors,coats,.316)



group('20  •  Window gardens')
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
            w=vine.uniform(.21,.398)*r
            tip=body+xyz(cos(t)*w,sin(t)*w,.056+.016*k)
            blossoms.leaf(body,tip,w*.612,t+pi*.5,tone+vine.choice((0,1,1,2)),w*.337)


def planter(x,d,z,r,tone):
    p=city_parts()
    lathe(p,0,0,[(0,r*.586),(1.021*r,r*.837),(1.066*r,r),(1.241*r,r),
                 (1.241*r,r*.777),(1.063*r,r*.666)],'Rose trim',7)
    p.vertical(0,0,r,1.069*r,r*.711,'Umber',n=7)
    p.draw('Lyon • terracotta',x,d,z)
    for j in range(5):
        t=j*2.399
        cluster(x+r*.679*cos(t),d+r*.679*sin(t),z+r*1.512,.981*r,tone)


for x,d,z,j in flowerboxes:
    for k in (-1,0,1):
        cluster(*move(x,d,turn,k*.131,0),z,.118,3*j)
for i,u in enumerate(pots):
    planter(*river(u,1.137,deck),.176,3*(i%4))
petals.flush('Crown clusters • geraniums')['breeze']=.228
blossoms.flush('Trailing flowers')

boulevard(*river(-9.376,-span-3.594,deck),turn,2.772,90.371)
p=city_parts()
for i in range(7):
    panel(p,-.614,-span-2.471-.374*i,deck+.061,1.413,.181,.017,'Road paint')
quay(p,'Saône • crossing')
for i,(x,s) in enumerate([(-39.874,1),(-37.717,1),(-28.813,-1),(-24.242,1),
                          (-18.248,-1),(-15.144,1),(-11.618,1),(-6.746,-1),
                          (2.717,1),(5.427,-1),(12.671,-1),(20.731,1),(21.941,1)]):
    saloon('Quai des Célestins • cars',*river(x,-span-3.594+s*.647,deck+.037),1.104,
           turn+pi if s>0 else turn,['Dove white','Vermilion','Steel grey','Prussian blue'][i%4])

group('21  •  Plan Lumière')
def flood(label,p,power,size,tint,target=None):
    light=lamp(label,p,power,size,tint,target)
    for frame,phase in moments:
        if phase in ('night','dusk'):
            gain=1.634 if phase=='night' else 1.242
            key(light.data,'energy',power*gain*lighting[phase][-1],frame)


# A pale wash at the summit and a warm pool at each stair keep
# the recesses of the windows dark after the sun has set.
for x,y,h,X,Y,Z,w,tint in [
        (-26.3,-26.8,4.,-14.7,-25.6,22.,26,'ffc575'),
        (-23.7,-9.4,3.,-14.1,-11.4,17.,19,'ffe3ab'),
        (-23.1,13.4,3.,-14.1,13.6,18.,23,'ffdd99'),
        (-27.3,31.6,8.,-14.7,29.4,27.,16,'ffd38a'),
        (-4.2,-49.3,3.,-2.3,-36.,17.,26,'ffd388'),
        (17.6,-38.4,5.,13.5,-25.7,25.,23,'ffbf68'),
        (-34.1,-12.7,3.,-31.1,3.4,12.,15,'ffdc88'),
        (-39.1,16.1,31.,-31.1,24.7,42.,12,'ffbf76'),
        (18.3,11.6,22.,14.6,27.8,31.,18,'fff0c7'),
        (-4.1,-56.3,49.,1.8,-21.,29.,37,'f5eddb')]:
    flood('Fourvière • gold and ivory',xyz(*site(x,y,h)),w,1.083,tint,xyz(*site(X,Y,Z)))
for x,y in [(-14.683,-25.665),(14.683,-25.665),(14.683,29.34),(-14.683,29.34)]:
    flood('Fourvière • upper gallery',xyz(*site(x,y-4.417,37.043)),3.1,.341,'ffae58')
for y,z,h in [(21.721,5.716,6.277),(22.413,8.337,8.121)]:
    flood('Tour métallique • uplight',xyz(8.14,y,z),37,.711,'ffae64',xyz(8.418,23.964,h))
for u in (-4.467,-2.391,-.321,1.716,3.871):
    flood('Palais de justice • portico',xyz(*river(u,1.714,deck+.341)),
          14,1.367,'ffd08b',xyz(*river(u,4.123,deck+2.182)))
    flood('Palais de justice • vestibule',xyz(*river(u,4.137,deck+1.183)),2.9,.423,'ffae59')
for u,v,z in lights:
    flood('Saône • shopfronts',xyz(*river(u,v,z)),7.8,.517,'ffb15e')
for s in (-1,1):
    flood('Pierre-Truche • mast',xyz(*river(s*1.342,leg-.381,1.761)),22,.538,
          'ff9861',xyz(*river(0,leg-.671,4.389)))
for v in (-2.631,-7.312,-12.138,-17.332,-21.711):
    flood('Pierre-Truche • reflection',xyz(*river(-.567,v,level(v)-.201)),11.6,.417,'ffbc79')

flood('Pierre-Truche • upper mast',xyz(*river(-1.426,leg-1.281,6.218)),18,.611,
      'ffb573',xyz(*river(0,leg-.771,6.783)))
for u in (-26.1,-20.9,-14.7,-9.3,-3.7,2.7,7.1,12.6,18.2,23.1):
    flood('Romain-Rolland • quay',xyz(*river(u,-1.811,1.762)),8.1,1.314,
          'ffbc74',xyz(*river(u,.183,.67)))

group('22  •  Place des Célestins')
# The theatre is a second walk down the Presqu’île. Its three balcony
# doors, curved roof and flight of steps sit below the sightline to
# the river even on the widest tilt.
theatre=(-1.932,-85.171)
angle=radians(-8.831)
stage=.271
surface('Célestins • stone','f2dbb2',.723,texture=('d2b07e',(2.541,.811,1.377),.021))
surface('Célestins • cornice','f9e9c7',.726,texture=('dbc99e',(1.371,.842,1.933),.017))
surface('Célestins • recess','b49266',.731,texture=('7c6347',(1.221,1.337,.537),.012))
surface('Célestins • crimson','ba3041',.709,texture=('811e31',(.476,1.287,2.483),.019))
surface('Célestins • green','30503f',.417,.181,('16291f',(2.271,3.317,.721),.013))
surface('Célestins • blush','ef8b72',.71,texture=('d75f56',(.722,1.994,1.933),.016))
surface('Célestins • zinc','657a8c',.441,.487,('425263',(1.827,.944,1.388),.013))
stone='Célestins • stone'
trim='Célestins • cornice'
recess='Célestins • recess'


def place(x,y,z=0):
    return *move(*theatre,angle,x*stage,y*stage),deck+z*stage


def stagecraft(p,label,x=0,y=0,z=0,a=0):
    ob=p.draw(label,*place(x,y,z),angle+a)
    ob.scale=(stage,)*3
    return ob


p=city_parts()
panel(p,0,18.117,-.201,39.411,31.327,20.382,stone)
panel(p,0,33.491,-.173,35.717,7.711,17.637,'Courthouse • wall')
frieze(p,0,28.474,[(19.274,38.373,17.967),(21.896,28.967,3.413)],'Rhone slate')
panel(p,0,4.117,0,36.381,9.471,18.686,stone)
# Recess the masonry behind the five entrance arches. At theatre scale
# the old reveal was thinner than a step of the packed model's depth.
panel(p,0,4.298,.321,32.378,12.273,5.171,trim)
for j in range(9):
    z=j*.17
    panel(p,0,-7.711+j*.56,-.021,36.413-j*.257,.64,z+.198,'Sandy molasse')
    panel(p,0,-7.731+j*.56,z+.129,36.51-j*.257,.691,.078,trim)
panel(p,0,-2.103,-.071,34.413,2.761,1.663,trim)
for z,w,h,m in [
        (1.442,40.371,.414,'Sandy molasse'),(5.971,40.786,.441,'Limestone'),
        (6.392,41.12,.631,trim),(7.063,40.724,.811,stone),(8.391,40.816,.241,trim),
        (16.946,40.117,.385,stone),(17.371,41.136,.549,trim),(17.941,40.947,.42,stone),
        (18.384,41.786,.321,trim),(18.711,42.611,.414,trim),
        (19.103,39.813,2.747,stone),(21.841,40.691,.331,trim)]:
    panel(p,0,15.331,z,w,28.761,h,m)
    panel(p,0,.613,z,w*.724,3.611,h,m)
for s in (-1,1):
    x=16.307*s
    panel(p,x,2.774,.167,7.264,5.842,18.578,stone)
    for i in range(7):
        panel(p,x,-.263,1.537+i*.642,7.417,.561,.529,trim)
    for h in (6.011,8.241,16.824,18.414,21.737):
        panel(p,x,2.441,h,7.713,6.177,.367,trim)
    panel(p,x,2.733,18.716,7.382,5.692,3.439,stone)
    panel(p,x,2.744,22.117,7.681,6.213,.413,trim)
    frieze(p,x,4.771,[(22.331,7.727,10.382),(23.111,7.073,9.427)],'Célestins • zinc')
    for k in (-1,1):
        panel(p,x+k*2.473,-.316,8.361,.841,.747,8.867,trim)
        for z in (8.738,16.223):
            panel(p,x+k*2.473,-.361,z,1.114,.944,.521,stone)
    panel(p,x,-.637,7.914,6.863,1.513,.516,trim)
    panel(p,x,-.419,9.026,3.813,.317,6.819,recess)
    pane(p,x,-.741,9.394,3.279,6.145,'Iron glass')
    for q in range(5):
        panel(p,x+(q-2)*.723,-.871,9.513,.087,.113,5.919,'Leaf gold')
    for z in (9.773,12.724,14.791):
        panel(p,x,-.856,z,3.299,.177,.119,'Dusk brass')
    pane(p,x,-1.431,7.711,3.883,9.214,'Célestins • crimson' if s<0 else 'Célestins • blush')
    # Printed panels rather than an invented production title.
    for k in range(6):
        panel(p,x-.526*s+.117*k,-1.481,9.613+k*.683,
              2.121-.083*k,.074,.157,'Ivory')
    for z in (7.911,16.891):
        panel(p,x,-1.37,z,4.173,.171,.147,'Wrought iron')
        for side in (-1,1):
            panel(p,x+side*1.811,-.991,z,.154,1.211,.107,'Wrought iron')
stagecraft(p,'Célestins • auditorium')

p=city_parts()
for j in range(5):
    x=6.414*(j-2)
    y=-1.97
    arch(p,x,y,1.537,3.814,4.614,1.731,'Célestins • green')
    archivolt(p,x,y-.214,4.437,1.941,1.767,.284,.417,trim,10)
    for s in (-1,1):
        pane(p,x+s*.844,y-.047,1.823,1.377,2.319,'Warm shop')
        panel(p,x+s*1.987,y-.167,1.583,.271,.349,2.847,trim)
        for k in (-1,0,1):
            panel(p,x+s*.837+.493*k,y-.121,1.768,.071,.171,2.514,'Célestins • green')
    for z in (2.114,3.317,4.217):
        panel(p,x,y-.117,z,3.519,.164,.078,'Célestins • green')
    panel(p,x,y-.223,5.638,.617,.431,.871,'Limestone')
for j in range(3):
    x=(j-1)*7.418
    panel(p,x,-.922,8.711,5.367,.731,7.861,recess)
    arch(p,x,-1.371,8.863,4.396,7.118,2.117,'Iron glass')
    archivolt(p,x,-1.672,13.864,2.214,2.137,.324,.541,trim,12)
    for s in (-1,1):
        pane(p,x+s*1.013,-1.453,8.991,1.713,4.647,'Dawn glass')
        panel(p,x+s*2.271,-1.483,8.877,.317,.441,5.121,trim)
        for k in (-1,0,1):
            panel(p,x+s*1.013+.691*k,-1.513,8.941,.107,.191,4.882,'Célestins • green')
    for z in (9.447,11.714,13.514,13.761):
        panel(p,x,-1.557,z,4.294,.243,.119,'Célestins • green')
    for k in range(7):
        a=pi*k/6
        rail(p,x,-1.527,13.786,x+2.214*cos(a),-1.527,13.844+2.121*sin(a),.06,'Dusk brass')
    # Each lintel has a small portrait bust set against a dark niche.
    oval(p,x,-1.84,15.014,.762,.551,.921,recess)
    oval(p,x,-2.169,15.119,.339,.371,.461,trim)
    oval(p,x,-2.147,14.663,.611,.411,.217,trim)
    panel(p,x,-1.902,14.174,2.214,1.637,.341,trim)

for j in range(4):
    x=(j-1.5)*7.419
    for s in (-1,1):
        u=x+s*.689
        panel(p,u,-1.847,7.113,1.191,1.361,1.886,stone)
        lathe(p,u,-1.881,[(8.897,.637),(9.184,.623),(9.283,.511),(9.423,.572),
                          (9.529,.469),(15.789,.378),(15.911,.439),(16.197,.392),
                          (16.791,.551)],trim,9)
        panel(p,u,-1.888,16.716,1.229,1.216,.269,trim)
        for side in (-1,1):
            rail(p,u+.23*side,-2.218,16.127,u+side*.42,-2.332,16.671,.093,stone)
for x in (-10.6,-6.823,-3.117,3.117,6.822,10.631):
    panel(p,x,-2.521,6.027,.764,1.711,.591,stone)
    p.tube((x,-1.372,5.611),(x,-3.14,6.773),.517,'Limestone',.247,n=6)
    oval(p,x,-3.082,6.364,.446,.342,.467,trim)
panel(p,0,-1.817,6.781,25.716,3.873,.419,trim)
for j in range(34):
    x=(j-16.5)*.743
    lathe(p,x,-3.133,[(7.137,.219),(7.381,.186),(7.614,.227),(7.991,.089),
                      (8.081,.164)],stone,5)
panel(p,0,-3.133,8.062,25.717,.591,.227,trim)
for s in (-1,1):
    panel(p,12.663*s,-3.117,7.113,.877,.897,1.377,stone)
    figure(p,12.657*s,-3.116,8.433,2.171,trim)
stagecraft(p,'Célestins • gallery')

p=city_parts()
# A zinc shell with radiating ribs turns down at the front of
# the auditorium. The small attic rises from the cornice.
profile=[(22.019,15.443),(22.831,14.362),(24.783,12.471),(26.281,9.917),
         (27.817,6.473),(28.491,2.474),(28.553,.31)]
lathe(p,0,13.847,profile,'Célestins • zinc',24,stretch=.854)
for j in range(24):
    a=j*pi/12
    for (z,r),(h,R) in zip(profile,profile[1:]):
        rail(p,r*cos(a),13.847+.854*r*sin(a),z,
             R*cos(a),13.847+.854*R*sin(a),h,.119,'Smoky lead',4)
lathe(p,0,13.847,[(28.431,2.573),(28.773,2.214),(29.177,1.232),
                  (29.283,.731)],'Wrought iron',12)
p.vertical(0,13.847,29.217,29.931,.144,'Leaf gold',n=7)
polygon(p,[(-14.816,21.467),(14.816,21.467),(12.216,22.813),
           (2.801,23.941),(0,24.547),(-2.811,23.941),(-12.356,22.814)],-.816,2.731,stone)
for s in (-1,1):
    rail(p,0,-1.117,24.671,14.841*s,-1.117,21.614,.264,trim,5)
    for k in range(4):
        x=s*(2.871+2.216*k)
        oval(p,x,-1.337,21.486-.076*k,.883,.387,.322,trim)
        rail(p,x-1.13,-1.327,21.832,x,-1.547,21.126,.127,trim)
        rail(p,x,-1.547,21.126,x+1.13,-1.327,21.832,.127,trim)
    figure(p,s*2.183,-1.527,21.143,2.089,trim)
oval(p,0,-1.414,22.832,1.337,.38,1.311,trim)
oval(p,0,-1.569,22.832,1.014,.433,1.049,'Célestins • crimson')
pane(p,0,-2.027,23.19,1.673,.342,'Enamel')
for x in (-.58,0,.58):
    oval(p,x,-2.073,23.374,.084,.063,.117,'Leaf gold',5)
oval(p,0,-2.087,22.663,.241,.063,.366,trim,7)
oval(p,-.126,-2.077,22.978,.236,.052,.182,trim,7)
for x,z,X,Z in [(-.141,22.849,-.61,23.037),(-.141,22.711,-.617,22.619),
                (-.137,22.471,-.349,22.093),(.073,22.452,.424,22.146),
                (.147,22.511,.521,22.816),(.527,22.809,.417,23.026)]:
    rail(p,x,-2.113,z,X,-2.113,Z,.069,trim)
for j in range(24):
    panel(p,(j-11.5)*1.083,-1.271,18.116,.597,.738,.616,stone)
for s in (-1,1):
    frieze(p,s*17.281,16.231,[(22.213,5.611,27.473),(22.817,1.447,24.627)],
           'Célestins • zinc')
    for y in (5.831,12.149,19.417,25.872):
        rail(p,s*15.617,y,22.312,s*17.261,y,22.847,.083,'Smoky lead')
    for k in range(5):
        x=6.411*(k-2)
        rail(p,x+s*2.411,-1.811,4.337,x+s*2.411,-2.966,4.971,.057,'Wrought iron')
        lathe(p,x+s*2.411,-2.741,[(4.441,.134),(4.771,.283),(4.873,.313)],
              'Lantern',6)
        lathe(p,x+s*2.411,-2.741,[(4.841,.344),(5.131,.081)],'Wrought iron',6)
stagecraft(p,'Célestins • attic and zinc roof')

for s in (-1,1):
    p=city_parts()
    for j in range(7):
        x=(j-3)*3.984
        for z in (2.441,10.313,14.176):
            pane(p,x,0,z,1.714,2.781,'Iron glass' if j%3 else 'Dawn glass')
            panel(p,x,-.041,z-.163,2.217,.371,.236,trim)
            panel(p,x,-.047,z, .093,.184,2.821,'Célestins • green')
        panel(p,x+1.934,-.147,7.817,.577,.479,9.174,trim)
    stagecraft(p,'Célestins • side galleries',s*19.719,16.963,0,s*pi/2)

for x,y,z,X,Y,Z,w in [(-19.742,-11.616,4.,-16.11,-.543,13.581,31),
                       (17.24,-13.411,6.,15.367,-1.172,13.472,34),
                       (-7.11,-8.761,4.717,-7.661,-1.17,11.317,17),
                       (8.187,-8.043,5.312,7.437,-1.723,10.193,16),
                       (-1.217,-14.627,18.431,.141,-1.291,20.811,22)]:
    flood('Célestins • steps',xyz(*place(x,y,z)),w,1.61,'ffda95',xyz(*place(X,Y,Z)))

group('23  •  Place des Célestins • balcony gardens')
surface('Walnut','b48e68',.727,texture=('846346',(.613,3.628,.616),.011))
surface('Cherry','bd9064',.727,texture=('936c4c',(.644,4.639,.676),.011))
surface('Iroko','dfa76d',.727,texture=('a17751',(.461,6.138,.753),.011))
surface('Box border','688732',.782,texture=('3f6527',(2.791,2.071,3.117),.021))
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



def bench(p,x,y,z,sign):
    for t in (-1,1):
        for u in (-1,1):
            p.vertical(x+t*.479,y+u*.11,z,z+(.471 if u==sign else .187),
                       .023,'Wrought iron',n=5)
    for j in (-1,0,1):
        p.block(x,y+j*.116,z+.198,1.271,.099,.048,'Walnut')
    for j in (.314,.432):
        p.block(x,y+.114*sign,z+j,1.217,.051,.093,'Walnut')



surface('Basin','558889',.293,.218,('337481',(1.271,2.617,2.717),.012))
surface('Moss','365e48',.338,.412,('1d4436',(.273,.931,.686),.012))
stalls=Random(14556)
p=city_parts()
panel(p,0,-41.48,-.207,63.71,61.24,.257,'Marble setts')
for s in (-1,1):
    for i in (11.31,15.131,21.211,28.711):
        panel(p,s*i,-41.481,.051,.194,61.243,.047,'Limestone')
    for y in (-14.134,-21.31,-31.847,-50.923,-61.831,-68.117):
        panel(p,s*22.314,y,.047,18.126,.314,.089,'Limestone')
stagecraft(p,'Marble tiles • Célestins')
p=city_parts()
panel(p,0,-41.48,.024,24.474,49.748,.237,'Umber')
for j in range(123):
    y=-66.102+j*.401
    c=stalls.choice(['Cherry','Walnut','Walnut','Iroko'])
    panel(p,0,y,.208,24.174,.384,.081,c)
for s in (-1,1):
    panel(p,s*12.103,-41.48,.174,.547,49.724,.191,'Walnut')
stagecraft(p,'Marble tiles • wooden deck')

p=city_parts()
for s in (-1,1):
    x=16.122*s
    panel(p,x,-41.48,.047,6.657,31.872,.412,'Courthouse • wall')
    panel(p,x,-41.48,.417,6.381,31.586,.093,'Basin')
    for t in (-1,1):
        panel(p,x+t*3.216,-41.48,.431,.281,31.927,.267,trim)
        panel(p,x,-41.48+t*15.829,.431,6.76,.297,.267,trim)
    for y in (-21.314,-41.47,-61.724):
        u=s*26.314
        panel(p,u,y,0,2.261,12.942,1.141,'Box border')
        for j in range(9):
            Y=y-5.723+j*1.431
            spray(xyz(*place(u,Y,1.118)),.421,.319,(0,1,3),True)
    for j in range(6):
        y=-16.113-j*10.276
        x=s*22.417
        p.vertical(x,y,0,.364,2.434,'Lyon stone',n=12)
        p.vertical(x,y,.357,.394,2.117,'Rosaire',n=12)
        tree(*place(x,y,.192),stalls.uniform(2.913,3.672),1.203,j==4)
        flowerbed(*place(x,y,.33),.592,2*((j+1)%3),.561)
        if j<5:
            b=city_parts()
            bench(b,0,0,.037,-s)
            b.draw('Célestins • bench',*place(x,y-5.127),angle+pi/2)
    for y in (-17.541,-65.314):
        light(*place(s*14.171,y,.083),1.643,angle,True)
    for y in (-31.478,-51.814):
        light(*place(s*24.391,y,.083),1.728,angle)
    for y in (-11.67,-71.891):
        for j in range(6):
            x=s*(2.964+j*4.481)
            p.vertical(x,y,0,.876,.132,'Wrought iron',.081,n=5)
            p.vertical(x,y,.834,.943,.131,'Dusk brass',.076,n=5)
stagecraft(p,'Célestins • basins and hedges')
leaves_flush()

# At the centre a small periscope looks down into the parking helix.
p=city_parts()
lathe(p,0,0,[(.127,1.214),(.341,1.214),(.421,.844),(.528,.734),
             (1.119,.726),(1.257,.917),(1.341,.917)],'Moss',16)
lathe(p,0,0,[(1.274,.936),(1.398,.866),(1.423,.637)],'Dusk brass',16)
p.vertical(0,0,1.403,1.431,.617,'Iron glass',n=16)
for j in range(5):
    a=j*pi*.4
    x=1.917*cos(a)
    y=1.917*sin(a)
    p.vertical(x,y,.177,1.162,.119,'Moss',n=6)
    p.vertical(x,y,1.141,1.297,.172,'Dusk brass',n=6)
stagecraft(p,'Célestins • periscope',0,-41.48)
visitors=[]
for x,y,n in [(-13.71,-8.641,2),(-6.811,-8.921,3),(-1.663,-2.973,2),
              (2.712,-9.21,1),(8.517,-13.43,2),(16.477,-14.316,1),
              (-8.42,-22.643,2),(2.75,-33.217,1),(3.312,-42.218,2),
              (-5.481,-49.351,1),(-8.256,-57.472,2),(7.482,-54.283,3),
              (9.372,-29.242,1),(7.247,-65.284,2),(-2.421,-69.317,2),
              (-17.234,-60.352,3),(16.18,-60.481,1),(-15.321,-22.961,2)]:
    z=.05 if y< -10.86 else 0
    if y> -5: z=1.592
    if abs(x)<12.182 and -66.35<y< -16.84: z=.289
    visitors.append((*place(x,y,z),n))
strollers('Célestins • spectators',7112,visitors,coats,.491)
petals.flush('Crown clusters • square')['breeze']=.218
blossoms.flush('Trailing flowers • magnolia beds')

group('24  •  The Presqu’île')
# The lower blocks on the long side of the square carry the shutters
# and iron balconies of the surrounding streets.
presquile=District('Presqu’île • rooftops',3913,.067,spaced_dormers=True,clear=(-46.,20.))
slates=['Rhone slate','Célestins • zinc','Penitents • slate']
ochres=['Golden ochre','Milk white','Rose plaster','Apricot','Warm cream',
        'Blush','Yellow stone','Pale yellow','Grey green','Powder']


def street_front(x,y,w,L,h,m,roof,n,a,j):
    p=city_parts()
    t=h/n
    panel(p,0,0,-.054,w,L,h+.054,m)
    panel(p,0,0,0,w+.093,L+.097,t+.137,'Limestone')
    for z in (t,2*t,h-t,h-.111):
        panel(p,0,0,z,w+.133,L+.176,.094,'Courthouse • trim')
    panel(p,0,0,h-.027,w+.217,L+.309,.112,'Limestone')
    rise=.241*L
    rows=[(h+.063,w+.294,L+.333),(h+rise,w*.727,.133)]
    frieze(p,0,0,rows,roof)
    roof_trim(p,rows,1.14,roof,metal=roof in ('Rhone slate','Célestins • zinc'))
    if j%2==0:
        for side in (-1,1):
            roof_light(p,side*.146*w,(-.5*rows[0][2],rows[0][0]),(-.0665,h+rise),
                       1.24,'Lead trim','Iron glass')
    for s in (-1,1):
        if s==-1 and j%3!=0: continue
        u=s*w*(.281+.062*sin(j*.741))
        v=.414+.132*cos(j*.317)
        panel(p,u,v,h,.381,.522,rise+.378,'Rose trim')
        panel(p,u,v,h+rise+.336,.47,.626,.088,'Limestone')
        for t0 in (-1,1):
            p.vertical(u,v+t0*.187,h+rise+.421,h+rise+.611,.099,'Tuiles',n=6)
    N=round(w/.944)
    b=w/N
    shade=stalls.choice(['Bone shutter','Jade shutter','Bleached blue','Umber','Warm cream'])
    v=-L*.5
    for k in range(N):
        u=(k+.5-.5*N)*b
        arch(p,u,v-.084,.051,.721*b,t-.093,.337*b,'Warm shop' if k else 'Umber',7)
        panel(p,u,v-.116,.051,.037,.069,t-.157,'Umber')
        if j%3:
            awning(p,u,v-.177,t-.054,.941*b,'Green cloth' if j%2 else 'Red wine')
        for i in range(1,n):
            W=b*.454
            H=t*(.746 if i<n-1 else .619)
            Z=t*i+.127
            pane(p,u,v-.021,Z-.014,W+.128,H+.093,'Tracery')
            pane(p,u,v-.043,Z,W,H,stalls.choice(glazing))
            panel(p,u,v-.077,Z-.074,W+.141,.166,.071,'Limestone')
            for s in (-1,1):
                pane(p,u+s*W*.808,v-.079,Z,.474*W,H,shade)
            if i==1 and k%2: wrought(p,u,v,Z-.122,.759*b)
            if i==n-1 and k%2 and j%2:
                lucarne(p,u,rows,m,roof)
    p.draw('Presqu’île • shutters',*place(x,y),a)
    X,D,Z=place(x,y)
    for s in (-1,1):
        # Only the exposed return needs another bay of windows.
        if s*sin(a)>-.04: continue
        p=city_parts()
        for i in range(1,n):
            for k in range(4):
                u=L*(k-1.5)*.227
                pane(p,u,-.061,i*t+.162,.411,t*.618,stalls.choice(glazing))
        q,r=move(X,D,a,s*w*.5,0)
        p.draw('Presqu’île • return windows',q,r,Z,a+s*pi*.5)
    lightpoint=move(X,D,a,0,v-1.127)
    flood('Presqu’île • café',xyz(*lightpoint,Z+.916),8.714,.631,'ffb168')


for s in (-1,1):
    for j,y in enumerate([28.41,8.414,-11.493,-31.613,-51.716,-71.882,-92.134]):
        a=angle+s*-pi/2
        H=stalls.uniform(4.337,6.227)
        street_front(s*45.53,y,4.991,3.54,H,ochres[(j*3+s)%len(ochres)],
                     stalls.choice(tiles+slates),5,a,j)
    # Terminate both lanes before the cross street at the far end of the square.
    start,end=-104.7,37.42
    boulevard(*place(s*30.72,(start+end)/2),angle+pi/2,1.55,(end-start)*stage)
    for j in range(8):
        y=start+9.3+j*17.92+stalls.uniform(-3.2,3.2)
        if j==2: continue
        saloon('Presqu’île • taxi',*place(s*32.15,y,.125),1.241,
               angle+s*pi*.5,stalls.choice(['Garnet','Dove white','Prussian blue','Steel grey']))
    for y in (-23.714,-51.183,-61.621):
        p=city_parts()
        for j in (-1,1):
            cafe_table(p,j*.743,0,'Teak',True)
        umbrella(p,0,.083,1.217,1.071,'Red wine' if s>0 else 'Green cloth')
        ob=p.draw('Célestins • café terrace',*place(s*36.293,y),angle-s*pi/2)
        ob.scale=(.563,)*3

for j in range(5):
    x=20.43*(j-2)
    street_front(x,-116.2,5.079,4.611,stalls.uniform(3.41,4.417),
                 ochres[(3*j+1)%len(ochres)],stalls.choice(tiles+slates),
                 4,angle,j)


def outlying(u,v,w,L,H,j,r,k):
    x,d,z=place(u,v)
    _,near=river_frame(x,d)
    if near> -span-8.712 or d< -124.731: return
    # At the waterfront leave space for the lower gardens and street.
    border=ease((abs(x)-11.314)*.147)
    cap=.186*(-d-34.121)+2.297*border
    closing=ease((8.743-abs(x))*.214)
    H=min(cap-L*.273-.287-.843*closing,H)
    if H<2.281: return
    if r<3 and abs(x)>21.847: return
    garden=(r in (5,8,11) and k in (3,4,5,11,12,13)) or (r in (7,9,10) and k==12)
    if garden or (r in (12,13) and k in (7,8,9)):
        for i in range(3):
            X,D=move(x,d,angle,(i-1)*1.617,.617 if i==1 else -.718)
            tree(X,D,deck,min(H+.481,stalls.uniform(3.217,5.787)),1.412,(i+j)%4==0)
        return
    m=stalls.choice(ochres)
    roof=stalls.choice(tiles+slates)
    a=angle+stalls.uniform(-.079,.092)
    if r==1:
        street_front(u,v,w-.247,L,H,m,roof,5,a,k+3)
        return
    style=stalls.choice(['hip','hip','gable'])
    presquile.house(x,d,z-.112,w,L,H,round(H/1.379)+1,m,roof,a,
                    style=style,rise=L*stalls.uniform(.167,.292),bays=5,
                    dormers=j%5==1,chimneys=stalls.randrange(1,3),roof_detail=True,
                    standing_seams=roof in ('Rhone slate','Célestins • zinc'))
    p=city_parts()
    panel(p,0,0,H-.319,w+.171,L+.176,.116,'Limestone')
    for i in range(5):
        X=w*(i-2)*.2
        T=H/(round(H/1.379)+1)
        panel(p,X,-L*.516,H-.837*T,.511,.137,.071,'Limestone')
    p.draw('Presqu’île • cornices',x,d,z,a)


for j in range(18):
    v=-158+j*18.661
    for k in range(17):
        u=(k-8)*21.721
        if abs(u)<54.217 and -123<v<46: continue
        if abs(u)<47.813 and v>114: continue
        outlying(u,v,stalls.uniform(4.873,5.491),stalls.uniform(3.814,4.461),
                 stalls.uniform(4.107,6.727),j+2*k,j,k)
leaves_flush()

# Broad screens of plane trees between the two streets, then smaller
# crowns as the ground falls to the Saône.
for j in range(6):
    for k in range(19):
        x=-29.371+k*3.628+gardener.uniform(-.413,.427)
        d=-36.774-j*3.197+gardener.uniform(-.783,.471)
        u,v=river_frame(x,d)
        if v> -span-6.416 or (x< -13.1 and j>=3): continue
        cap=.181*(-d-31.717)+ease((abs(x)-8.861)*.147)*2.773
        H=min(gardener.uniform(2.116,4.117),cap)
        if H<1.217: continue
        tree(x,d,deck,H,1.347,(j+k)%7==1)
    if j in (2,5): leaves_flush()
for s in (-1,1):
    for j in range(14):
        if 4<=j<=7: continue
        tree(*place(s*25.161,-75.743-6.446*j),gardener.uniform(2.657,3.614),
             1.177,j%4==1)
    for k in range(9):
        tree(*place(s*(2.64+k*2.541),-93.711),gardener.uniform(2.259,3.473),
             1.176,k%5==1)
    for j in range(8):
        tree(*place(s*55.321,34.863-11.171*j),gardener.uniform(3.619,5.711),
             1.371,j%6==2)
    leaves_flush()

for u in (5.871,9.311,12.713,16.741,20.717,24.13):
    x,d,z=river(u,-span-6.731,deck)
    tree(x,d,z,2.163+(.511 if u>12 else 0),1.139,u in (9.311,16.741))
for x in range(-23,25,3):
    tree(x,-130.741+.117*x,deck,gardener.uniform(3.376,5.946),1.216,x%5==1)
leaves_flush()

"""Vilnius • the west portico and the view up to Gediminas’ Tower.

The Cathedral and the detached campanile share one set of plan axes in
metres, with local y along the nave to the east. The upper citadel and
the streets of the Old Town have their own reduced district scales.

The camera stands over Gediminas Avenue and looks east, at a bearing of
about 100 degrees. The hills of the Three Crosses and of Antakalnis lie
straight ahead, the Neris on the left, St Anne and Užupis on the right.
The landmarks at the sides are drawn closer to the middle than they are:
St Peter and Paul, the bridge and the Palace of Sports from further left,
the churches of the old town from further right.
"""
from math import atan2, hypot, radians
from mathutils.noise import noise
from random import Random
from city_details import ground_patch
from city_districts import District
from city_plots import fit_plot
from city_kit import roof_light, roof_trim
from civic import arch, archivolt, frieze, lathe, polygon, rings, saloon, strollers, tricolour
from hillside import aim_camera, color, foliage, key, moments

incline=10.
distance=257.6
eye=xyz(0,-distance*cos(radians(incline)),4.941+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=480)
import backdrop as bd
square=.219
cathedral=(-1.132,3.587)
axis=radians(11.413)
scale=.207
summit=(-8.121,23.593)
plateau=6.271
castle_turn=radians(16.611)


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(x,y,z):
    return *move(*cathedral,axis,x*scale,y*scale),square+z*scale


def basilica(p,label,x=0,y=0,z=0,a=0):
    ob=p.draw(label,*site(x,y,z),axis+a)
    ob.scale=(scale,)*3
    return ob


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


surface('Limewash','fff5e1',.715,texture=('dfccad',(.637,.993,.538),.024))
surface('Lithuanian plaster','f0e3cf',.747,texture=('ceb999',(.316,.438,.491),.027))
surface('Plaster shadow','dcceb5',.761,texture=('a69278',(.571,.271,.334),.034))
surface('White marble','fffae9',.592,texture=('ddcdb8',(.363,.373,.581),.017))
surface('Mouldings','ebd7b6',.691,texture=('c8a88d',(.681,.366,.351),.019))
surface('Dressed stone','ccb39a',.748,texture=('978476',(.524,.672,.361),.028))
surface('Weathered lead','687683',.437,.522,('313e46',(1.342,.646,.409),.013))
surface('Oxide','568477',.391,.584,('264742',(.648,.428,.779),.011))
surface('Sheet zinc','738799',.462,.488,('415160',(.692,1.211,.568),.019))
surface('Old gold','f6bf63',.365,.698,('ac682d',(2.91,1.76,1.13),.014))
surface('Copper gold','db933b',.413,.624,('8b4420',(2.118,1.31,1.417),.013))
surface('Old oak','865235',.733,texture=('4f2c1c',(4.76,5.13,.441),.026))
surface('Chestnut','603932',.712,texture=('361f20',(2.32,6.68,.535),.019))
surface('Dark iron','35404d',.426,.543,('182024',(6,4,3),.017))
surface('Gilt dial','132433',.391,.463,('0a141e',(2.62,1.47,.61),.013))
surface('Recess','352a26',.721,texture=('1b1716',(1.17,.828,.326),.019))
surface('Church glass','fbd08b',.271,.196,('894429',(3,3,.571),.004),glow=1.471)
surface('Lantern glass','ffda90',.331,.119,glow=4.943)
bond('Pale granite','b9ab9a','817264',1.318,.514,True)
bond('Castle brick','c45d40','913928',.241,.109)
bond('Gothic brick','a34a32','733020',.226,.107)
bond('Castle stone','998579','625550',.432,.197,True)

group('09  •  Cathedral of St Stanislaus and St Ladislaus')


def statue(p,x,y,z,h,kind=0):
    # Folded robes with a bent elbow, a small nimbus or a mitre.
    m='White marble'
    attire='Limewash' if kind%2 else 'Mouldings'
    side=1 if kind%2 else -1
    rows=[]
    for a,w,u,tilt in [(.012,.194,0,0),(.087,.162,-.021,-.023),
                       (.347,.119,.029,.024),(.531,.104,.022,.038),
                       (.692,.128,-.021,.063),(.741,.143,-.016,.026),(.794,.083,0,.012)]:
        row=[]
        for j in range(12):
            t=j*pi/6+tilt
            r=w*(1 if j%2 else .774)
            row.append((x+h*(u*side+r*cos(t)),y+h*(.711*r*sin(t)+tilt*.413),z+a*h))
        rows.append(row)
    rings(p,rows,attire)
    lathe(p,x,y-.026*h,[(z+t*h,r*h) for t,r in
          [(.768,.039),(.819,.064),(.899,.069),(.933,.044),(.942,.016)]],m,8)
    if kind==1:
        lathe(p,x,y,[(z+.911*h,.071*h),(z+.97*h,.079*h),(z+1.058*h,.013*h)],m,6)
    if kind==2:
        lathe(p,x,y,[(z+.897*h,.087*h),(z+.937*h,.083*h),(z+.969*h,.053*h)],m,7)
    for s in (-1,1):
        joint=(x+s*.174*h,y-.048*h,z+h*(.62 if s==side else .567))
        hand=(x+(s*.241 if s==side else 0)*h,y-.134*h,z+h*(.744 if s==side else .578))
        p.tube((x+s*.091*h,y,z+.714*h),joint,.067*h,m,.059*h,n=6)
        p.tube(joint,hand,.057*h,m,.039*h,n=6)
    p.block(x,y-.021*h,z+.013*h,.357*h,.253*h,.068*h,m)


def cross(p,x,y,z,h,m='Old gold'):
    rail(p,x,y,z,x,y,z+h,.039*h,m,6)
    rail(p,x-.257*h,y,z+.68*h,x+.257*h,y,z+.68*h,.039*h,m,6)


def portal(p,x,y,z,w,h,open_light):
    panel(p,x,y,z,w+.796,.223,h+.746,'Mouldings')
    panel(p,x,y-.139,z,w+.181,.162,h+.397,'Recess')
    panel(p,x,y-.213,z,w,.147,h,'Old oak')
    for i in (-1,1):
        u=x+i*w*.231
        for j in range(3):
            m='Church glass' if j==2 and open_light else 'Chestnut'
            panel(p,u,y-.322,z+(.063+.291*j)*h,w*.394,.12,h*.248,m)
            if m=='Church glass':
                panel(p,u,y-.396,z+.642*h,.082,.083,h*.251,'Old oak')
        panel(p,x+i*w*.578,y-.211,z,.32,.474,h+.231,'Limewash')
    panel(p,x,y-.192,z+h+.242,w+1.341,.663,.376,'White marble')


def doric(p,x,y,z,h,r):
    # Smooth Tuscan shafts in the recessed side galleries, with a
    # larger order and a deeper capital at the west entrance.
    panel(p,x,y,z,2.529*r,2.529*r,.032*h,'Dressed stone')
    lathe(p,x,y,[(z+h*t,w*r) for t,w in [(.022,1.231),(.047,1.211),(.06,1),
              (.896,.817),(.907,.913),(.922,.871),(.957,1.144)]],'Limewash',14)
    panel(p,x,y,z+.952*h,2.48*r,2.48*r,h*.048,'White marble')


p=city_parts()
# Longer nave between projecting west chapels and two domed east bays.
panel(p,0,0,-.29,33.412,65.761,16.619,'Limewash')
for side in (-1,1):
    panel(p,side*18.941,-24.816,-.183,10.696,15.811,14.969,'Lithuanian plaster')
    panel(p,side*16.781,24.776,-.176,15.624,16.168,16.172,'Lithuanian plaster')
    for z,h,L,m in [(.079,1.141,11.079,'Dressed stone'),(11.934,.382,11.109,'Mouldings'),
                    (13.169,.322,11.342,'White marble'),(14.251,.713,11.489,'Limewash'),
                    (14.894,.242,11.613,'Weathered lead')]:
        panel(p,side*18.941,-24.816,z,L,15.992+L-10.922,h,m)
    for j in range(9):
        doric(p,side*22.019,-16.211+j*4.101,.583,10.748,.779)
    panel(p,side*19.433,.16,-.248,6.987,34.342,.856,'Dressed stone')
    for z,h,w,m in [(11.309,.463,7.238,'Limewash'),(11.739,1.322,6.962,'Lithuanian plaster'),
                    (13.041,.522,7.557,'White marble'),(13.553,.221,7.734,'Weathered lead')]:
        panel(p,side*19.523,.166,z,w,34.684,h,m)
panel(p,0,0,15.211,33.788,66.317,.511,'Mouldings')
panel(p,0,0,15.698,34.169,66.538,.633,'White marble')
frieze(p,0,.316,[(16.283,34.741,67.097),(20.513,.387,54.741)],'Sheet zinc')
for s in (-1,1):
    for j in range(32):
        y=(j-15.5)*1.969
        rail(p,s*17.342,y,16.314,s*.231,y*.826,20.557,.056,'Weathered lead')
rail(p,0,-27.173,20.546,0,27.813,20.546,.167,'Weathered lead',6)
basilica(p,'Cathedral • nave and colonnades')
for side in (-1,1):
    p=city_parts()
    for j in range(5):
        u=(j-2)*6.261
        arch(p,u,-16.733,8.141,2.861,5.633,1.431,'Recess',8)
        arch(p,u,-16.781,8.354,2.461,5.157,1.223,'Church glass',8)
        panel(p,u,-16.83,8.31,.177,.173,5.113,'Dark iron')
        panel(p,u,-16.84,11.369,2.697,.157,.194,'Dark iron')
        panel(p,u,-16.778,.911,1.831,1.661,1.648,'Mouldings')
        statue(p,u,-17.01,2.581,3.681,j%3)
    for u in (-29.134,-20.701):
        arch(p,u*side,-24.341,3.246,2.734,6.321,1.371,'Recess',7)
        arch(p,u*side,-24.414,3.381,2.433,5.97,1.214,'Church glass',7)
        panel(p,u*side,-24.437,3.322,.189,.167,6.061,'Dark iron')
    basilica(p,'Cathedral • side niches',a=side*pi*.5)

group('10  •  The six-column portico')
p=city_parts()
for j in range(6):
    panel(p,0,-33.016,.122*j,31.19-j*.327,15.827-j*.592,.127,
          'Dressed stone' if j%2==0 else 'Mouldings')
for j in range(6):
    x=(j-2.5)*4.922
    doric(p,x,-36.248,.729,13.172,1.098)
    panel(p,x,-32.988,.719,1.933,.429,13.172,'White marble')
for z,H,w,L,m in [(13.898,1.28,26.911,6.138,'Limewash'),
                  (15.169,.267,27.126,6.333,'Mouldings'),
                  (15.414,1.197,27.056,6.187,'Lithuanian plaster'),
                  (16.581,.498,27.851,6.924,'White marble'),
                  (17.01,.246,28.756,7.344,'Mouldings')]:
    panel(p,0,-34.681,z,w,L,H,m)
for i in range(11):
    x=2.461*(i-5)
    panel(p,x,-37.814,15.511,.954,.293,.973,'Mouldings')
    for s in (-1,0,1):
        panel(p,x+.327*s,-37.963,15.548,.169,.144,.954,'White marble')
polygon(p,[(-14.369,17.21),(14.369,17.21),(0,21.728)],-37.461,12.354,'Lithuanian plaster')
for s in (-1,1):
    a=14.496*s
    for y,z,w,m in [(-37.827,17.293,.131,'Mouldings'),(-38.113,17.467,.24,'Limewash'),
                    (-38.186,17.768,.076,'Weathered lead')]:
        rail(p,a,y,z,0,y,z+4.513,w,m,5)
    p.add([(0,-38.196,22.31),(a,-38.196,17.768),(a,-26.611,17.768),(0,-26.611,22.31)],
          [(0,1,2,3) if s==1 else (0,3,2,1)],'Weathered lead')
    panel(p,s*14.486,-32.972,.571,3.139,.547,13.38,'Limewash')
    panel(p,s*19.617,-32.768,1.372,5.839,.32,10.503,'Mouldings')
    arch(p,s*19.617,-32.987,2.312,3.64,8.122,1.82,'Plaster shadow',10)
    panel(p,s*19.617,-33.321,1.957,4.263,1.351,.874,'White marble')
    statue(p,s*19.617,-33.301,2.842,5.127,1 if s==1 else 2)
    portal(p,9.736*s,-32.904,.717,2.827,5.263,True)
    for k in (-1,1):
        u=s*(5.229+1.064*k)
        arch(p,u,-32.96,3.193,1.927,5.262,.962,'Plaster shadow',7)
        panel(p,u,-33.11,2.752,2.061,.813,.596,'Mouldings')
        statue(p,u,-33.161,3.379,3.772,int(k>0))
portal(p,0,-32.91,.719,4.872,7.516,True)
panel(p,0,-33.144,9.127,6.37,.606,2.642,'Plaster shadow')
for j in range(8):
    panel(p,(j-3.5)*.691,-33.492,9.213,.316,.157,1.963,'Mouldings')

# The relief in the tympanum. Groups of small carved figures and the
# altar are shallow enough to catch just a sliver of raking light.
for i in (-1,1):
    for j in range(5):
        x=i*(2.411+1.73*j)
        statue(p,x,-37.64,17.316,3.233-.559*j,0)
frieze(p,0,-37.669,[(17.304,2.561,1.117),(18.812,2.061,.981),(19.034,2.851,1.214)],'Mouldings')
for i in range(-4,5):
    x=.304*i
    rail(p,x,-37.711,19.071,x*.61,-37.634,20.966-.411*abs(i),.192,'White marble',5)
for i in (-1,0,1):
    z=22.069 if i==0 else 17.911
    x=12.236*i
    panel(p,x,-36.918,z-.287,2.668,2.361,1.09,'Limewash')
    statue(p,x,-36.994,z+.796,5.324 if i==0 else 4.786,0 if i==0 else 1 if i<0 else 2)
    if i==0:
        cross(p,-1.373,-37.563,z+1.374,7.417)
    elif i<0:
        cross(p,x+1.277,-37.541,z+.693,5.167,'White marble')
basilica(p,'Cathedral • west pediment and saints')

group('11  •  St Casimir and the sacristy')
for s in (-1,1):
    u=s*16.781
    v=24.776
    p=city_parts()
    for z,w,h,m in [(0,15.936,.978,'Dressed stone'),(12.129,16.449,.607,'Mouldings'),
                    (14.942,16.27,.407,'Limewash'),(15.343,16.753,.67,'White marble')]:
        panel(p,0,0,z,w,w+.529,h,m)
    frieze(p,0,0,[(15.921,17.242,17.714),(18.673,10.026,10.493)],'Weathered lead')
    lathe(p,0,0,[(17.816,5.274),(18.771,5.274),(19.115,4.926),
                 (23.122,4.926),(23.672,5.527)],'Lithuanian plaster',16,pi/16)
    profile=[(23.589,5.681),(24.127,5.629),(25.651,5.177),(27.393,3.817),
             (28.412,2.052),(28.757,1.54)]
    lathe(p,0,0,profile,'Weathered lead',16)
    for j in range(8):
        a=j*pi/4
        for (z,r),(Z,R) in zip(profile,profile[1:]):
            rail(p,r*cos(a),r*sin(a),z,R*cos(a),R*sin(a),Z,.094,'Sheet zinc')
        p.vertical(1.211*cos(a),1.211*sin(a),28.446,30.598,.178,'Limewash',n=6)
        q=city_parts()
        arch(q,0,-4.881,19.51,1.487,3.109,.744,'Recess',7)
        arch(q,0,-4.961,19.648,1.214,2.847,.602,'Church glass',7)
        panel(q,0,-5.011,19.631,.136,.121,2.793,'Dark iron')
        panel(q,1.833,-4.693,19.113,.381,.354,4.218,'White marble')
        if j%2==0:
            for x in (-4.53,0,4.53):
                arch(q,x,-8.124,4.752,2.716,6.235,1.361,'Plaster shadow',8)
                arch(q,x,-8.198,4.941,2.415,5.961,1.205,'Church glass',7)
                panel(q,x,-8.233,4.896,.171,.194,5.927,'Dark iron')
        basilica(q,'Cathedral • drum and clerestory',u,v,0,a)
    p.vertical(0,0,28.592,30.641,1.045,'Church glass',n=8)
    lathe(p,0,0,[(30.459,1.69),(30.837,1.707),(31.144,1.213),(31.952,.981),
                 (32.782,.318)],'Weathered lead',12)
    lathe(p,0,0,[(32.511,.189),(32.841,.418),(33.181,.141)],'Old gold',8)
    cross(p,0,0,33.044,1.936)
    basilica(p,'Cathedral • royal chapel' if s==1 else 'Cathedral • vestry',u,v)

group('12  •  The belfry')
bell=(25.813,-70.312)
def vault(p,x,y,z,rx,rz,w,ceiling,length,m,n=12):
    # A masonry spandrel with a continuous soffit. The opening stays
    # empty all the way to the back wall of the arcade.
    row=[(x+w*.5,z),(x+rx,z)]
    row.extend((x+rx*cos(i*pi/n),z+rz*sin(i*pi/n)) for i in range(1,n+1))
    row.append((x-w*.5,z))
    vs=[]
    faces=[]
    for j,(u,h) in enumerate(row):
        k=len(vs)
        vs.extend([(u,y,h),(u,y,ceiling),(u,y+length,ceiling),(u,y+length,h)])
        if j:
            for a in range(4):
                faces.append((k-4+a,k-4+(a+1)%4,k+(a+1)%4,k+a))
    faces.extend(((3,2,1,0),(k,k+1,k+2,k+3)))
    p.add(vs,faces,m)



def dial(p,x,y,z):
    # The historic clock has a single hand. Each marker is gilded.
    for D,R,m in [(.154,1.669,'Mouldings'),(.227,1.528,'Old gold'),(.282,1.401,'Gilt dial')]:
        rail(p,x,y,z,x,y-D,z,R,m,24)
    for i in range(12):
        a=i*pi/6
        for v in (-.061,.061) if i%3==0 else (0,):
            rail(p,x+1.004*sin(a)+v,y-.312,z+1.004*cos(a),
                 x+1.323*sin(a)+v,y-.312,z+1.323*cos(a),.052,'Old gold',4)
    rail(p,x-.171,y-.367,z-.116,x+.861,y-.367,z+.59,.071,'Old gold')
    rail(p,x,y-.312,z,x,y-.413,z,.14,'Copper gold',8)


p=city_parts()
lathe(p,0,0,[(-.913,7.204),(.553,7.211),(.793,6.997),(5.612,6.789),(11.319,6.214),
             (14.831,5.898),(15.417,6.037)],'Lithuanian plaster',32,pi/32)
for z,r,h,m in [(0,7.243,.518,'Dressed stone'),(14.792,6.082,.381,'Mouldings'),
                (15.079,6.224,.264,'Limewash'),(15.3,6.417,.26,'Weathered lead')]:
    p.vertical(0,0,z,z+h,r,m,n=32)
for z,r in [(15.556,6.231),(25.968,6.041),(35.637,5.826),(41.674,5.611)]:
    lathe(p,0,0,[(z-.811,r-.337),(z-.287,r+.144),(z-.047,r+.162),
                 (z+.191,r+.063),(z+.402,r-.261)],'White marble',8,pi/8)
    p.vertical(0,0,z-.017,z+.077,r+.21,'Weathered lead',n=8)
for t in (18.837,29.177):
    for r in (-1,1):
        p.block(0,r*1.546,t+1.794,7.428,.329,.33,'Chestnut')
    lathe(p,0,0,[(t-.948,1.743),(t-.724,1.796),(t-.41,1.421),(t+.846,1.017),
                 (t+1.391,.47)],'bronze',16)
    p.vertical(0,0,t-1.342,t+2.116,.184,'Dark iron',n=6)
p.vertical(0,0,35.744,41.319,5.214,'Limewash',n=8)
# The small welt at the foot of the spire changes from round to
# octagonal above the clock faces.
cap=[(41.71,5.813),(42.222,5.664),(43.191,4.683),(44.682,3.979),
     (45.321,3.344),(46.363,1.694),(46.716,1.212),(47.154,1.17),
     (48.71,.544),(51.967,.128)]
lathe(p,0,0,cap,'Weathered lead',16,pi/8)
for j in range(8):
    a=j*pi/4
    for (z,r),(Z,R) in zip(cap,cap[1:]):
        rail(p,r*cos(a),r*sin(a),z,R*cos(a),R*sin(a),Z,.079,'Sheet zinc')
lathe(p,0,0,[(51.71,.11),(51.93,.462),(52.348,.441),(52.631,.131)],'Old gold',9)
cross(p,0,0,52.331,4.675)
basilica(p,'Belfry • lower tower and crown',*bell)
for j in range(8):
    a=j*pi/4
    p=city_parts()
    for z,h,r,w in [(15.688,9.741,5.296,1.098),(26.11,8.933,5.121,1.136)]:
        k=.414214*r
        q=z+h-2.319
        vault(p,0,-r,q,w,w,k*2,z+h,1.187,'Lithuanian plaster',10)
        for s in (-1,1):
            x=s*(k+w)*.5
            panel(p,x,-r+.501,z,k-w+.047,1.061,q-z+.031,'Lithuanian plaster')
            panel(p,s*(k-.352),-r-.066,z+.431,.524,.274,h-.882,'White marble')
            panel(p,s*(k-.352),-r-.119,z+h-1.126,.734,.396,.371,'Mouldings')
        archivolt(p,0,-r-.151,q,w,w,.147,.241,'White marble',10)
        panel(p,0,-r+.339,z,2*k,.998,1.123,'Lithuanian plaster')
        panel(p,0,-r+.319,z+1.023,2*k+.127,1.314,.233,'White marble')
        for i in range(8):
            p.vertical((i-3.5)*.281,-r+.176,z+1.137,z+2.117,.039,'Dark iron',n=4)
        rail(p,-1.17,-r+.176,z+2.117,1.17,-r+.176,z+2.117,.071,'Dark iron',5)
    panel(p,0,-4.526,35.447,4.011,.719,5.78,'Lithuanian plaster')
    if j%2==0:
        dial(p,0,-4.911,38.117)
    else:
        arch(p,0,-4.927,36.536,.751,2.883,.377,'Recess',7)
    if j==0:
        arch(p,0,-7.111,.164,2.34,4.873,1.172,'Chestnut',8)
        archivolt(p,0,-7.137,3.864,1.171,1.171,.391,.368,'Mouldings',8)
    for s in (-1,1):
        for z,r in [(5.87,6.791),(10.647,6.343)]:
            arch(p,s*1.136,-r,z,.512,1.841,.261,'Recess',5)
    basilica(p,'Belfry • open galleries',*bell,0,a)

group('13  •  Gediminas Hill')
surface('Castle lawn','94ac4a',.943,texture=('596a2c',(.483,.519,.812),.057))
surface('Long grass','819641',.928,texture=('3c561e',(.664,.583,1.141),.048))
surface('Hill trail','cdb692',.757,texture=('9c7654',(3.12,3.21,4.34),.032))
surface('Square flags','d9cbb5',.739,texture=('aa9683',(3.51,3.18,4.31),.018))
surface('Rose paving','d2a887',.713,texture=('af7a5d',(4.26,3.77,4.26),.021))
surface('Basalt band','968372',.747,texture=('60555a',(3.742,2.776,3.174),.023))
surface('City asphalt','645956',.797,texture=('393941',(3.974,4.862,3.951),.031))

# The Upper Castle stands above the western end of an oval crown.
# The hill drops steeply towards the walls of the Lower Castle.
def hill(x,d):
    u=x+2.292
    v=d-24.366-.144*u
    t=hypot(.669*u,v)
    t+=.491*sin(.633*x-.149*d)+.174*cos(.452*d+.714*x)
    k=max(0,min(1,(t-4.571)/6.669))
    h=(1-k)*(1+.237*k)*plateau
    h+=k*(1-k)*(.624*sin(.92*d)+.376*cos(1.781*x+.427*d))
    return max(square-.118,h)


def bluff(i,j):
    x=(i-103)*.247
    d=9.117+j*.221
    return xyz(x,d,hill(x,d)-.146*max(0,d-37)**2)


grid_mesh('Castle hill',206,145,bluff,'Castle lawn')


def court(i,j):
    return xyz(2*i-62,2*j-163,square)


grid_mesh('Bank',62,91,court,'Square flags')

p=city_parts()
# The rubble plinth and three red-brick storeys are octagonal. Slightly
# proud brick bands mark the positions of the timber floors.
lathe(p,0,0,[(-1.131,2.146),(.382,2.127),(.697,2.038)],'Castle stone',8,pi/8)
lathe(p,0,0,[(.589,2.078),(1.414,2.056),(1.461,2.027),(2.61,2.027),
             (2.664,1.982),(3.688,1.982)],'Castle brick',8,pi/8)
for z,r,w,m in [(.717,2.102,.05,'Gothic brick'),(1.436,2.071,.064,'Castle brick'),
                (2.637,2.061,.057,'Gothic brick'),(3.641,2.024,.086,'Gothic brick'),
                (3.726,2.057,.066,'Castle brick'),(3.782,2.061,.042,'Weathered lead')]:
    lathe(p,0,0,[(z,r),(z+w,r)],m,8,pi/8)
for i in range(8):
    a=(i+.5)*pi/4
    q=city_parts()
    for j,(u,z,h,w) in enumerate([(0,.863,.452,.168),(0,1.792,.526,.284),
                                  (-.322,2.939,.398,.151),(.322,2.939,.398,.151)]):
        r=[1.921,1.886,1.842,1.842][j]
        arch(q,u,-r,z,w+.099,h+.084,w*.5+.041,'Gothic brick',8)
        arch(q,u,-r-.013,z+.019,w,h,w*.5,'Recess',8)
        arch(q,u,-r-.029,z+.047,w*.722,h*.782,w*.361,
             'Church glass' if i in (0,1,7) and j in (1,2) else 'Dark iron',7)
        panel(q,u,-r-.041,z-.014,w+.122,.084,.042,'Gothic brick')
    q.draw('Upper Castle • deep reveals',*summit,plateau,castle_turn+i*pi/4)
    p.vertical(1.973*cos(a),1.973*sin(a),3.778,3.959,.012,'Dark iron',n=4)
    b=a+pi/4
    rail(p,1.973*cos(a),1.973*sin(a),3.946,1.973*cos(b),1.973*sin(b),3.946,.013,'Dark iron',4)
p.vertical(0,0,3.814,5.078,.027,'Dark iron',.018,n=6)
p.vertical(0,0,5.064,5.124,.031,'Old gold',n=6)
p.draw('Gediminas • western tower',*summit,plateau,castle_turn)
tricolour('Gediminas • tricolour',*summit,plateau+5.058,1.193,
          ['ffce29','006c49','c32f39'],.17)

group('14  •  The Upper Castle')
mason=Random(71384)
surface('Pink granite','b0856e',.748,texture=('826756',(4.71,4.2,2.6),.021))
surface('Grey granite','978679',.773,texture=('6d6460',(4.1,3.64,2.17),.024))
surface('Glacial stone','b8aa99',.781,texture=('7e6a60',(4.83,4.37,3.11),.021))
surface('Timber rail','b2855c',.739,texture=('785137',(1.018,5.228,4.7),.021))
outline=[(-10.421,23.377),(-9.961,21.489),(-8.367,20.248),(-6.461,19.548),
         (-5.697,19.837),(-3.698,20.314),(-2.819,20.382),(-1.112,20.109),
         (1.079,20.393),(3.399,22.109),(4.786,23.766),(4.981,26.352),
         (3.201,28.062),(1.628,28.631),(-4.871,28.921),(-8.436,26.701),
         (-9.786,25.152)]
for i,(x,d) in enumerate(outline):
    if i==5: continue
    X,D=outline[(i+1)%len(outline)]
    a=atan2(D-d,X-x)
    L=hypot(X-x,D-d)
    z=plateau+mason.uniform(.321,.503)
    p=city_parts()
    p.block(0,0,z-1.123,L+.223,.421,2.233,'Castle stone')
    p.block(0,0,z,L+.194,.514,.087,'Dressed stone')
    if i<=10 or i>=15:
        for j in range(round(L*9.48)):
            u=mason.uniform(-.5,.5)*L
            k=mason.uniform(-1.113,-.066)
            r=mason.uniform(.044,.107)
            p.tube((u,-.141,z+k),(u,-.248,z+k),r,
                   mason.choice(['Grey granite','Pink granite','Glacial stone']),r*.816,n=6)
    p.draw('Upper Castle • curtain wall',(x+X)/2,(d+D)/2,0,a)

# The south tower survives as a broken octagonal footing, in front
# of the remains of the Gothic palace on the east end of the hill.
p=city_parts()
lathe(p,0,0,[(-1.393,1.259),(.194,1.143),(.427,1.084)],'Castle stone',8,.292)
lathe(p,0,0,[(.414,1.114),(.561,1.114),(.605,1.098)],'Gothic brick',8,.292)
p.draw('Upper Castle • southern foundation',-5.84,20.217,plateau)
p=city_parts()
for s in (-1,1):
    for j,top in enumerate([1.317,1.638,1.737,2.148,2.071]):
        y=(j-2)*.692
        z=top-.407
        for q in (-1,1):
            p.block(s*1.284,y+q*.262,.5*z,.338,.174,z,'Castle stone')
        q=city_parts()
        vault(q,0,-.173,z,.173,.207,.694,top,.344,'Castle stone',6)
        archivolt(q,0,-.194,z,.173,.207,.039,.047,'Castle brick',6)
        u,v=move(3.243,24.533,.117,s*1.284,y)
        q.draw('Upper Castle • window return',u,v,plateau,s*pi*.5+.117)
    for j in range(4):
        x=(j-1.5)*.619
        h=1.562+.091*j
        p.block(x,s*1.719,.5*h,.621,.282,h,'Castle stone')
        arch(p,x,s*1.868,.496,.242,.619,.119,'Recess',7)
        p.block(x,s*1.719,h,.622,.317,.083,'Gothic brick')
p.draw('Upper Castle • palace remains',3.243,24.533,plateau,.117)


def shoulder(a,t):
    r=t
    for _ in range(5):
        u=r*cos(a)/.669
        x=u-2.292
        d=24.366+.144*u+r*sin(a)
        r=t-.491*sin(.633*x-.149*d)-.174*cos(.452*d+.714*x)
    return x,d,hill(x,d)


# A footpath wrapped around the hill, changing direction halfway up.
# The treads follow the local slope at each bend, with low timber rails.
walks=[(-1.73,-.413,4.314,7.343),(-.413,-2.586,7.343,11.219)]
for j,(a,b,t0,t1) in enumerate(walks):
    count=67+41*j
    points=[]
    for i in range(count+1):
        t=i/count
        edge=[]
        for k in (-1,1):
            x,d,z=shoulder(a+(b-a)*t,t0+(t1-t0)*t+k*.231)
            edge.append((x,d,z+.049))
        points.append(edge)
    p=city_parts()
    for i,(a0,a1) in enumerate(points[:-1]):
        b0,b1=points[i+1]
        p.add([a0,a1,b1,b0],[(0,1,2,3) if j==0 else (0,3,2,1)],'Hill trail')
        if i%4==0:
            X,D,Z=a1
            p.vertical(X,D,Z-.167,Z+.274,.023,'Timber rail',n=4)
            if i:
                rail(p,U,V,H+.228,X,D,Z+.228,.023,'Timber rail',4)
            U,V,H=X,D,Z
    p.draw('Upper Castle • path',0,0,0)

group('15  •  Palace of the Grand Dukes')
surface('Ducal white','f9e8cb',.698,texture=('d3bda2',(2.851,1.786,2.538),.017))
surface('Rose tile','c66947',.731,texture=('8c3927',(6.142,4.562,3.822),.032))
surface('Orange tile','d75f36',.744,texture=('9c3825',(6.312,4.57,3.86),.033))
surface('Ducal trim','eac89b',.712,texture=('c99e79',(2.31,2.48,1.63),.022))
palace=(11.742,8.316)
palace_yaw=.179
palace_glass=['cool','smoke','amber','curtain','cool','smoke','smoke','honey']


def casement(p,x,y,z,w,h,tint,detail=False):
    panel(p,x,y,z,w+.103,.097,h+.079,'Ducal trim')
    pane(p,x,y-.056,z+.041,w,h-.026,tint)
    panel(p,x,y-.049,z-.029,w+.169,.177,.067,'Ducal white')
    if detail:
        panel(p,x,y-.064,z+.031,.036,.043,h,'Ducal white')
        panel(p,x,y-.062,z+h*.624,w,.041,.032,'Ducal white')
        panel(p,x,y-.037,z+h+.077,w+.161,.161,.083,'Mouldings')


def wing(u,v,w,L,H,bays,gate=False):
    p=city_parts()
    p.block(0,0,H*.5,w,L,H,'Ducal white')
    for z,h,k,m in [(0,.171,.119,'Dressed stone'),(1.072,.106,.161,'Ducal trim'),
                    (2.658,.057,.104,'Ducal trim'),(H-.182,.12,.173,'White marble'),
                    (H-.062,.111,.274,'Ducal trim')]:
        panel(p,0,0,z,w+k,L+k,h,m)
    frieze(p,0,0,[(H+.037,w+.364,L+.326),(H+1.391,max(.136,w-L),max(.117,L-w))],
           'Rose tile')
    for i in range(bays):
        x=(i+.5)*w/bays-.5*w
        for j,z in enumerate([.191,1.357,2.834]):
            if i==bays//2 and gate and j==0:
                arch(p,x,-.5*L-.091,0,.971,1.212,.486,'Recess',9)
                arch(p,x,-.5*L-.108,0,.811,1.102,.403,'Chestnut',8)
                archivolt(p,x,-.5*L-.183,.722,.479,.486,.13,.177,'Mouldings',9)
                for s in (-1,1):
                    panel(p,x+s*.548,-.5*L-.074,0,.126,.16,.728,'Mouldings')
            else:
                casement(p,x,-L*.5-.014,z,.396,.616 if j==0 else .966,
                         mason.choice(palace_glass),j>0)
        if i%3==1:
            panel(p,x,.029,H+.4,.304,.417,1.247,'Ducal white')
            panel(p,x,.027,H+1.611,.38,.498,.106,'Ducal trim')
    for s in (-1,1):
        q=city_parts()
        for i in range(max(3,round(L/1.112))):
            t=(i+.5)*L/max(3,round(L/1.112))-L*.5
            for j,z in enumerate([.171,1.357,2.862]):
                casement(q,t,-w*.5-.024,z,.393,.614 if j==0 else .937,
                         mason.choice(palace_glass))
        q.draw('Lower Castle • windows',*move(*palace,palace_yaw,u,v),square,palace_yaw+s*pi*.5)
    p.draw('Lower Castle • palace wing',*move(*palace,palace_yaw,u,v),square,palace_yaw)


wing(0,0,14.682,3.447,4.116,13,True)
wing(-5.428,5.161,3.51,7.143,4.036,3)
wing(5.339,5.393,3.977,7.348,4.138,3)
wing(0,8.938,9.886,2.816,3.991,9)
p=city_parts()
for x,y in [(-6.516,-1.543),(.022,-1.771),(6.362,-1.519)]:
    tall=abs(x)<1
    h=6.123 if tall else 4.835
    w=1.446 if tall else 1.212
    panel(p,x,y,1.431,w,w,h-1.431,'Ducal white')
    for j in range(3):
        casement(p,x,y-w*.5-.017,1.638+j*1.237,.378,.763,mason.choice(palace_glass))
    for z in (2.592,h-.319,h-.079):
        panel(p,x,y,z,w+.103,w+.101,.129,'Ducal trim')
    cap=[(h,.772),(h+.119,.93),(h+.464,.645),(h+.778,.381),
         (h+1.176,.511),(h+1.413,.478),(h+1.883,.067)] if tall else [
         (h,.873),(h+.129,.764),(h+1.26,.045)]
    lathe(p,x,y,cap,'Oxide' if tall else 'Orange tile',8 if tall else 4,pi/4)
    p.vertical(x,y,cap[-1][0]-.081,cap[-1][0]+.361,.021,'Old gold',n=5)
    if tall:
        p.tube((x,y-.679,h-.696),(x,y-.842,h-.696),.336,'Old gold',n=16)
        p.tube((x,y-.837,h-.696),(x,y-.864,h-.696),.293,'Gilt dial',n=16)
        rail(p,x-.011,y-.896,h-.696,x+.008,y-.896,h-.436,.021,'Old gold')
p.draw('Lower Castle • stair turrets',*palace,square,palace_yaw)

group('16  •  The Grand Duke')
surface('Green bronze','607269',.452,.633,('263833',(4,6,2),.021))
surface('Black bronze','394740',.472,.596,('18211e',(5,3,4),.017))
surface('Red granite','a16a5b',.619,texture=('603c37',(7.46,6.92,8.18),.021))
duke=(10.913,-4.219)
bronze='Green bronze'


def oval(p,x,y,z,w,L,h,m,n=8):
    lathe(p,x,y,[(z+h*t,r*w) for t,r in [(-1,.138),(-.591,.837),(.023,1),
                                           (.714,.751),(1,.163)]],m,n,stretch=L/w)


p=city_parts()
for z,w,L,h,m in [(0,3.857,2.041,.113,'Dressed stone'),(.113,3.541,1.879,.106,'Red granite'),
                  (.218,3.381,1.736,.987,'Red granite'),(1.199,3.541,1.86,.091,'Black bronze')]:
    panel(p,0,0,z,w,L,h,m)
for j in (-1,0,1):
    panel(p,.111*j,-.871,.743,.039,.046,.192 if j==0 else .334,'Old gold')
panel(p,0,-.871,.707,.265,.046,.042,'Old gold')
panel(p,0,-.871,.925,.265,.046,.042,'Old gold')
p.draw('Cathedral Square • granite plinth',*duke,square,-.161)
# Gediminas stands beside his horse. The sword is carried low in
# his left hand, while his right reaches towards the old city.
p=city_parts()
for side in (-1,1):
    leg=(side*.112,side*.071,.413)
    foot=(side*.157,-.128+.216*side,.104)
    p.tube(foot,leg,.049,bronze,.074,n=7)
    p.tube(leg,(side*.097,0,.732),.077,bronze,.094,n=7)
    oval(p,*foot[:2],.054,.068,.153,.058,'Black bronze')
lathe(p,0,0,[(.489,.257),(.721,.213),(.826,.163),(1.172,.241),
             (1.246,.174)],bronze,9,stretch=.677)
p.vertical(0,0,.793,.873,.198,'Black bronze',n=8)
frieze(p,0,.143,[(.181,.641,.149),(.56,.579,.216),(1.16,.443,.259)],'Black bronze')
oval(p,0,-.064,1.363,.111,.124,.143,bronze)
lathe(p,0,-.021,[(1.401,.147),(1.466,.151),(1.574,.031)],'Black bronze',8)
p.tube((-.174,0,1.151),(-.274,-.329,1.165),.09,bronze,.078,n=7)
p.tube((-.274,-.329,1.165),(-.337,-.643,1.177),.082,bronze,.039,n=7)
p.tube((.174,0,1.154),(.311,-.097,.933),.088,bronze,.083,n=7)
p.tube((.311,-.097,.933),(.273,-.311,.812),.078,bronze,.057,n=7)
p.tube((.242,-.406,.924),(.48,.137,.183),.036,'Black bronze',.009,n=4)
rail(p,.167,-.303,.743,.397,-.233,.771,.019,'Old gold')
X,D=move(*duke,-.161,-.712,-.303)
p.draw('Gediminas • outstretched hand',X,D,square+1.278,-.588)
p=city_parts()
oval(p,.229,0,.841,.682,.213,.289,bronze,12)
for s in (-1,1):
    x=.221+.437*s
    oval(p,x,0,.769,.207,.198,.303,bronze)
    for side in (-1,1):
        y=side*.129
        knee=(x+.086*s,y,.436)
        fetlock=(x+side*.146+.029*s,y,.112)
        p.tube((x,y,.741),knee,.089,bronze,.049,n=6)
        p.tube(knee,fetlock,.049,bronze,.028,n=6)
        p.vertical(fetlock[0],y,0,.121,.059,'Black bronze',.031,n=6)
p.tube((-.198,0,.869),(-.499,0,1.358),.217,bronze,.111,n=9)
oval(p,-.578,0,1.346,.169,.128,.163,bronze)
p.tube((-.596,0,1.358),(-.856,0,1.184),.123,bronze,.079,n=7)
for s in (-1,1):
    p.vertical(-.511,.057*s,1.428,1.589,.037,bronze,.004,n=5)
p.tube((.746,0,.966),(.981,0,.471),.11,'Black bronze',.084,n=7)
p.tube((.981,0,.481),(1.087,0,.126),.084,'Black bronze',.019,n=7)
p.draw('Gediminas • horse',*move(*duke,-.161,.338,.264),square+1.274,-.217)

surface('Old rose','ee9e7f',.748,texture=('b75f4c',(2,3,1),.021))
surface('Pale peach','ffd2a6',.713,texture=('cf885e',(2,3,1),.021))
surface('Honey','f9d592',.774,texture=('c28a50',(2,3,1),.026))
surface('Pastel blue','b3ccd2',.731,texture=('788c9c',(2,3,1),.018))
surface('Mint','c1d4ae',.733,texture=('819779',(2,3,1),.021))
surface('Clay pantiles','d66c3f',.739,texture=('923826',(4.612,5.928,5.528),.024))
for cover in ('Rose tile','Orange tile','Clay pantiles','tile','redtile'):
    city_bond(city_material(cover),course=.136)
murals=['Limewash','Ducal white','Honey','Old rose','Pale peach','Lithuanian plaster',
        'Limewash','Honey','Limewash','Mint','Pastel blue']
pitches=['Rose tile','Orange tile','Clay pantiles','tile','redtile','Orange tile','Weathered lead']
view=Random(6182)
oldtown=District('Old Town • beyond the square',6231,.159)
square_side=District('Old Town • parish',6143,.084)


def townhouses(lo,b,d,s,h,city):
    x=lo
    while x<b-s*.473:
        w=min(b-x,s*view.uniform(.826,1.19))
        L=s*view.uniform(.613,.829)
        H=h*view.uniform(.763,1.194)
        y=d+view.uniform(-.193,.229)
        wall=view.choice(murals)
        cover=view.choice(pitches)
        # A slight variation in frontage, within each lot's side clearance.
        a=view.uniform(-.171,.167)*(.36 if d<14. else 1)
        width,L=fit_plot(w,L,a,overhang=.087 if d<3 else .038)
        roof=view.choice(['hip','hip','gable'])
        if d<3 and abs(x+.5*w)<42:
            city_house(x+w*.5,y,square,width,L,H,wall,roof,a,floors=max(2,round(H/1.526)),
                       bays=4,roof_mat=cover,roof_h=.282*L,dormers=2,detail=1,
                       balconies=d< -16 and x>0,trim_mat='Ducal white')
        else:
            city.house(x+w*.5,y,.019,width,L,H,max(2,round(H/(.259*s))),wall,cover,a,style=roof,
                       rise=.276*L,bays=max(3,round(w/(.263*s))),chimneys=int(round(d))%2)
        x+=w+view.uniform(.114,.533)


for d,s,h,left,right in [(13.327,5.314,4.311,-60,22),(7.216,5.863,4.278,-16,22),
                         (1.143,5.761,4.873,-19,21),(-5.247,6.211,5.052,-24,22),
                         (-11.367,6.327,5.741,-24,23),(-18.077,6.576,5.531,-27,24)]:
    band=oldtown if d>12 else square_side
    townhouses(-55,left,d,s,h,band)
    townhouses(right,55,d,s,h,band)
# Slender baroque lanterns rise through the terracotta roofscape.
for x,d,h,w,wall,dome in [(-36.12,8.34,8.528,1.372,'Pale peach',True),(31.412,4.318,7.421,1.436,'Pale peach',False),
                          (33.648,4.482,7.294,1.373,'Ducal white',False)]:
    oldtown.lantern(x,d,1.017,h,w,wall,'Oxide',dome=dome,rot=.168)

# Towers beyond the castle, drawn in metres of the real building and scaled down where they stand.


def spirelet(p,x,y,z,r,shaft,tip,m,cap,n=8):
    """A slender turret with openings on every side and a pointed cap."""
    lathe(p,x,y,[(z,r),(z+shaft,.92*r),(z+shaft,1.16*r),(z+shaft+.05*tip,1.1*r),(z+shaft+tip,.05*r)],m,n,pi/n)
    lathe(p,x,y,[(z+shaft+.05*tip,1.12*r),(z+shaft+tip,.06*r)],cap,n,pi/n)
    for j in range(n):
        bd._pane(p,x,y,j*2*pi/n,.955*r*cos(pi/n),0,z+.16*shaft,.42*r,.7*shaft,'Recess',True)


def gabled(p,x,y,w,L,eave,ridge,wall,roof):
    p.block(x,y,eave/2,w,L,eave,wall)
    for s in (-1,1):
        p.face([(x-w/2,y+s*L/2,eave),(x+w/2,y+s*L/2,eave),(x,y+s*L/2,ridge)][::-s],wall)
        p.face([(x+s*.54*w,y-.51*L,eave-.6),(x+s*.54*w,y+.51*L,eave-.6),(x,y+.51*L,ridge),(x,y-.51*L,ridge)][::s],roof)


def onos():
    """St Anne: three spires over ogee arches, every part of it in brick."""
    p=city_parts()
    brick,edge,cap='bd4c33','d9795a','5d3a35'
    gabled(p,0,3,10.4,24,15,25,brick,'a24634')
    for s in (-1,1):
        for j in range(4):
            bd._pane(p,0,3,s*pi/2,5.22,(j-1.5)*5.6,2.6,1.7,10,'Church glass' if j%2 else 'smoke',True)
            p.block(s*5.6,-7.6+5.6*j,6.4,1.1,1.1,12.8,edge)
    p.block(0,-9.7,8.6,12.2,2.,17.2,brick)
    p.face([(-4,-10.8,17),(4,-10.8,17),(1.5,-10.8,22.4),(0,-10.8,28),(-1.5,-10.8,22.4)],brick)
    for x,z,w,h in ((0,5.2,2.6,10.6),(-3.6,6.4,1.3,8.2),(3.6,6.4,1.3,8.2),(0,17.4,1.5,5.2)):
        bd._pane(p,0,0,0,10.86,x,z,w,h,'smoke' if z>7 else 'Church glass',True)
    for s in (-1,1):
        # The ogee arch that ties the front together.
        for (u,z),(v,h) in zip(((5.4,9.5),(5.,14.),(2.8,17.6),(.9,20.4)),((5.,14.),(2.8,17.6),(.9,20.4),(0,25.5))):
            p.tube((s*u,-10.95,z),(s*v,-10.95,h),.34,edge,n=4)
        lathe(p,s*5.1,-9.7,[(0,2.5),(18.5,2.35),(18.5,2.6),(19.1,2.6)],brick,4,pi/4)
        spirelet(p,s*5.1,-9.7,19,1.62,8.2,12.,brick,cap)
        for u,v in ((-1.7,-1.7),(1.7,-1.7),(1.7,1.7),(-1.7,1.7)):
            lathe(p,s*5.1+u,-9.7+v,[(17,.42),(21,.36),(24.6,.03)],edge,4,pi/4)
        for z in (5.,12.6):
            p.block(s*5.1,-9.7,z,3.7,3.7,.5,edge)
    spirelet(p,0,-9.7,23,1.42,8.,11.,brick,cap)
    return p


def bernardinai():
    """The Bernardine church behind St Anne: a high front between two octagonal turrets."""
    p=city_parts()
    brick,edge='ad4a35','d08463'
    gabled(p,0,0,20,46,20,35,brick,'a04a36')
    p.block(0,34,9,12,23,18,brick)
    frieze(p,0,34,[(18,12.8,24),(27,.4,15)],'a04a36')
    for s in (-1,1):
        for j in range(6):
            bd._pane(p,0,0,s*pi/2,10.04,(j-2.5)*7.4,4,2.4,12.4,'Church glass' if j%3==1 else 'smoke',True)
            p.block(s*10.8,-22+7.4*j,8.4,1.6,1.4,16.8,edge)
        lathe(p,s*10.4,-23.4,[(0,2.9),(30,2.6),(30,3.),(31,3.)],brick,8,pi/8)
        lathe(p,s*10.4,-23.4,[(31,2.7),(33.4,2.1),(37,.1)],'7b7f80',8,pi/8)
        for z in (9.,16.,23.):
            lathe(p,s*10.4,-23.4,[(z,2.98),(z+.6,2.98)],edge,8,pi/8)
    # The tall pale gable with its painting was added after a fire.
    p.face([(-9,-23.6,20),(9,-23.6,20),(8.4,-23.6,25),(5.2,-23.6,29),(4.6,-23.6,33),(0,-23.6,37.6),(-4.6,-23.6,33),
            (-5.2,-23.6,29),(-8.4,-23.6,25)],'ecd9bb')
    p.block(0,-23.5,19.7,20,1.2,1.,edge)
    for x in (-5.4,0,5.4):
        bd._pane(p,0,0,0,23.1,x,3.4,2.5,14.4,'Church glass',True)
    lathe(p,8.6,24,[(0,3.3),(39,2.8),(39,3.2),(40,3.2)],brick,8,pi/8)
    lathe(p,8.6,24,[(40,3.),(43,2.2),(44,1.3),(51,.1)],'6b8478',8,pi/8)
    for z in (27.,33.):
        for j in range(8):
            bd._pane(p,8.6,24,j*pi/4,2.78,0,z,1.,4.2,'Recess',True)
    # The bell tower between the two churches.
    lathe(p,-17.5,-19,[(0,4.4),(19,4.1),(19,4.6),(20,4.6)],brick,4,pi/4)
    lathe(p,-17.5,-19,[(20,4.3),(29,.1)],'9b4533',4,pi/4)
    for j in range(4):
        bd._pane(p,-17.5,-19,j*pi/2,2.98,0,12.4,2.2,5.4,'Recess',True)
    return p


def petras():
    """St Peter and St Paul: a white front between two low towers, and a dome over the crossing."""
    p=city_parts()
    white,trim,cap='fbf5e8','ead9bd','56646c'
    p.block(0,3,4.6,29,38,9.2,white)
    frieze(p,0,3,[(9.2,30,39),(12.4,17,34)],'b05a41')
    gabled(p,0,3,17,42,17,23.6,white,'b05a41')
    p.block(0,7,8.6,31,12,17.2,white)
    frieze(p,0,7,[(17.2,32,13),(23,28,.4)],'b05a41')
    lathe(p,0,7,[(19,6.8),(27.6,6.6),(27.6,7.2),(28.5,7.2)],white,16)
    lathe(p,0,7,[(28.5,6.8),(31,6.3),(33.5,5.),(35.4,3.),(36,1.7)],cap,16)
    lathe(p,0,7,[(36,1.6),(39.4,1.5)],white,8)
    lathe(p,0,7,[(39.4,1.9),(41,1.3),(43.4,.1)],cap,8)
    for j in range(8):
        bd._pane(p,0,7,j*pi/4,6.66,0,21,2.,5.2,'smoke')
    for s in (-1,1):
        lathe(p,s*11.4,-19.6,[(0,4.7),(15.6,4.5),(15.6,5.),(16.6,5.)],white,16)
        lathe(p,s*11.4,-19.6,[(16.6,3.9),(26,3.7),(26,4.3),(27,4.3)],white,8,pi/8)
        lathe(p,s*11.4,-19.6,[(27,4.),(29,3.5),(31,2.),(32.4,1.6),(34,1.9),(35.4,1.2),(39,.08)],cap,8,pi/8)
        for j in range(8):
            bd._pane(p,s*11.4,-19.6,j*pi/4,3.46,0,18.4,1.6,6.,'Recess')
        for z in (3.,9.4):
            bd._pane(p,s*11.4,-19.6,0,4.62,0,z,1.8,4.2,'smoke')
        p.block(s*4.7,-18.4,8.6,1.,1.,17.2,trim)
    p.block(0,-18.2,8.8,17,1.2,17.6,white)
    p.block(0,-18.5,17.9,18.6,1.6,.9,trim)
    p.block(0,-18.5,9.7,13.4,2.4,.8,trim)
    polygon(p,[(-8.4,18.4),(8.4,18.4),(5.6,22),(0,25.6),(-5.6,22)],-18.9,1.2,white)
    bd._pane(p,0,0,0,19.0,0,.4,3.6,7.6,'Old oak')
    bd._pane(p,0,0,0,19.0,0,11.,3.6,5.4,'Church glass')
    return p


def skaisciausioji():
    """The Orthodox cathedral of the Mother of God, a cube with one broad dome and four corner towers."""
    p=city_parts()
    wall,trim,cap='f0dfc2','d6bd95','7d8f88'
    p.block(0,0,9,30,34,18,wall)
    frieze(p,0,0,[(18,31.4,35.4),(23,14,16)],cap)
    lathe(p,0,0,[(18,9.),(33,8.6),(33,9.4),(34,9.4)],wall,16)
    lathe(p,0,0,[(34,9.),(36.6,8.2),(39.6,6.),(42.4,3.),(44,.9),(47,.8)],cap,16)
    lathe(p,0,0,[(47,.5),(48,1.),(49,.1)],'Old gold',8)
    for j in range(16):
        bd._pane(p,0,0,j*pi/8,8.72,0,21.6,1.5,8.6,'Church glass' if j%4==1 else 'smoke')
    for i in (-1,1):
        for j in (-1,1):
            x,y=i*13.4,j*15.4
            p.block(x,y,13,7,7,26,wall)
            p.block(x,y,26.2,7.8,7.8,.8,trim)
            lathe(p,x,y,[(26.6,4.),(33,.2)],cap,8,pi/8)
            for k in range(4):
                bd._pane(p,x,y,k*pi/2,3.54,0,17.4,2.4,6.4,'Recess')
    for k in range(4):
        for u in (-5,0,5):
            bd._pane(p,0,0,k*pi/2,15.06 if k%2 else 17.06,u,4,2.,9.4,'Church glass' if u else 'smoke')
    return p


def misionieriai():
    """The Missionaries' church, two thin rococo towers high above Užupis."""
    p=city_parts()
    wall,trim,cap='f8ecd4','e2c79f','5f7f74'
    gabled(p,0,0,16,38,17,26,wall,'ad5740')
    for s in (-1,1):
        for z,h,r in ((0,17,3.9),(17,11,3.3),(28,8.6,2.7)):
            lathe(p,s*7.8,-19.6,[(z,r),(z+h,.97*r),(z+h,1.12*r),(z+h+.7,1.12*r)],wall if z else trim,4,pi/4)
            for k in range(4):
                bd._pane(p,s*7.8,-19.6,k*pi/2,.7*r,0,z+.24*h,.52*r,.58*h,'Recess' if z else 'smoke')
        lathe(p,s*7.8,-19.6,[(37.3,2.6),(39,2.4),(41,1.2),(42,1.),(43.6,1.3),(44.8,.8),(49,.06)],cap,8,pi/8)
    polygon(p,[(-5.4,17),(5.4,17),(3.6,24),(0,29),(-3.6,24)],-19.2,1.2,wall)
    bd._pane(p,0,0,0,19.3,0,8,3.,6.,'Church glass')
    return p


def rumai():
    """The Palace of Sports: raking concrete ribs under a roof like a wave."""
    p=city_parts()
    wave=lambda u: 17+7*cos(2.9*u+.35)*(.55+.45*u)
    curve=[(i/10-1,wave(i/10-1)) for i in range(21)]
    for (u,z),(v,h) in zip(curve,curve[1:]):
        p.face([(46*u,-26,z),(46*v,-26,h),(46*v,26,h),(46*u,26,z)],'b9b7b2')
        for y,k in ((-26,1),(26,-1)):
            p.face([(46*u,y,z-3),(46*v,y,h-3),(46*v,y,h),(46*u,y,z)][::k],'dcd8cf')
            p.face([(42*u,.86*y,2),(42*v,.86*y,2),(44*v,.93*y,h-3),(44*u,.93*y,z-3)][::k],'amber' if k>0 else 'smoke')
    for i in range(15):
        u=(i-7)/7.4
        p.tube((42*u,-19,0),(45*u,-26.4,wave(u)-1.4),1.1,'cfcac0',n=4)
    for s in (-1,1):
        z = curve[-1 if s>0 else 0][1]
        p.face([(s*42,-22,0),(s*42,22,0),(s*46,26,z),(s*46,-26,z)][::s],'c4c0b8')
    p.block(0,0,1,96,58,2,'b0aba2')
    return p


def kryziai():
    """The Three Crosses. The shafts taper and the middle one stands forward."""
    p=city_parts()
    white,shade='fffaf0','d5cbbb'
    for x,y,h in ((-3.6,.9,9.6),(3.6,.9,9.6),(0,-.9,12.2)):
        lathe(p,x,y,[(-1.5,1.9),(.9,1.5),(1.8,.95)],shade,4,pi/4)
        lathe(p,x,y,[(1.6,.88),(h,.66)],white,4,pi/4)
        p.block(x,y,.76*h,5.4,1.,1.1,white)
        p.block(x,y+.12,.76*h-.7,5.2,.7,.35,shade)
    return p


def laivas():
    """A white excursion boat with a glazed cabin, the bow towards +x."""
    p=city_parts()
    plan=((-.5,-.4),(.26,-.5),(.43,-.26),(.5,0),(.43,.26),(.26,.5),(-.5,.4))
    rings(p,[[(26*x*r,5.4*y*r,z) for x,y in plan] for z,r in ((-.5,.92),(1.7,1.))],'f7f3ea')
    p.block(-2,0,2.8,16,4,2.2,'cool')
    p.block(-2,0,4.05,17.4,4.5,.3,'f7f3ea')
    p.block(8,0,3.1,2.6,2.8,3.4,'d3c7b2')
    return p


group('17  •  Neris, Antakalnis and Užupis')
# The town steps back to the hills and its houses shrink on the way. On the left the Neris
# comes down from Antakalnis, passes the foot of the castle and turns west under the bridge.
town=bd.City('Senamiestis',1323,start=17.,near=24.,far=112.,level=.17,top=.422,turn=.31,shrink=.36,
             cell=(13.,11.),storey=.86,pitch=.62,street=.8,haze=(.02,.38))
neris=[(-96,29),(-66,38.5),(-46,44.5),(-32,49.5),(-22.4,55),(-17.4,61.5),(-17.4,68),(-21.5,76),(-29,87),(-38,98),(-50,114)]
vilnia=[(15.,37.5),(20.6,42.),(23.6,49.),(25.,58.),(28.4,67.),(36.,73.),(50.,75.5),(70.,74.)]
bald=(11.2,58.)
for x,d,r,h,l in ((*bald,8.6,3.7,7.4),(-1.,62.,11.,1.9,7.),(43.,61.,9.,1.2,7.),(46.,97.,20.,2.2,13.)):
    town.hill(x,d,r,h,l)
town.river(neris,10.4,drop=.5,trees=False)
town.river(vilnia,1.9,drop=.4,trees=False)


def sight(u,top,model,turn,name,haze,**options):
    town.put(model,*town.spot(u,top),turn,name=name,haze=haze,**options)


sight(8.,.4667,onos(),.5,'Šv. Onos bažnyčia',.03,scale=.142,flood=.42)
sight(10.35,.4605,bernardinai(),.56,'Bernardinų bažnyčia',.05,scale=.12,flood=.3)
sight(-7.3,.4352,petras(),.16,'Šv. Petro ir Povilo bažnyčia',.07,scale=.145,flood=.5)
sight(14.7,.453,skaisciausioji(),.3,'Skaisčiausiosios Dievo Motinos katedra',.1,scale=.104,flood=.36)
sight(17.9,.437,misionieriai(),.3,'Misionierių bažnyčia',.12,scale=.1,flood=.36)
sight(19.8,.437,bd.domed(3.9,wall='f3e6cf',cap='8d4a3b',portico=False),.3,'Vizičių bažnyčia',.13,flood=.3)
sight(-15.6,.4475,rumai(),-.15,'Koncertų ir sporto rūmai',.1,scale=.074)
town.put(bd.bridge(14.4,2.4,'arch',tone='f4f3ef',width=1.2,deck=.42),-20.2,57.6,-.4,name='Mindaugo tiltas',haze=.07,sink=.45)
town.put(laivas(),-31.6,49.6,.47,name='Neris • laivas',haze=.05,sink=.3,scale=.15)
town.put(kryziai(),*bald,.1,name='Trys kryžiai',haze=.02,flood=.7,scale=.26)
course=bd._walk(neris,1.9)


def bank(x,d):
    """Distance from the middle of the Neris, positive on the north bank."""
    a,b,u,v=min(course,key=lambda p: hypot(x-p[0],d-p[1]))
    return u*(d-b)-v*(x-a)


def park(x,d):
    """The wooded hills between the castle and Užupis."""
    return d<76 and town.ground(x,d)-town.base(d)>.5


def kind(x,d):
    r=town.rng.random()
    if 5<x<19 and d<46:
        return 'park'
    if d<72 and bd._apart(vilnia,x,d)[0]<5.4 or 19<x<31 and d<47 or 25<x<34.5 and 46<d<59:
        # Bernardine Garden and the open slope below the Orthodox cathedral.
        return 'field'
    if bank(x,d)>0:
        if d<72:
            return 'field'
        return 'estate' if r<.62 else 'park' if r<.86 else 'quarter'
    if x<0:
        return 'field' if d<62 else 'villas' if r<.42 else 'quarter' if r<.6 else 'copse'
    if d<74:
        return 'old' if r<.86 else 'park'
    return 'old' if r<.36 else 'villas' if r<.72 else 'copse'


def room(x,d):
    return not (hypot((x+2.3)*.62,d-24.4)<15.5 or -17<x<25 and d<27 or park(x,d))


# Both rivers keep the green of deep water below the reflected sky.
river=material('Fjord').copy()
river.name='Neris • migla'
body=river.node_tree.nodes['Principled BSDF']
body.inputs['Metallic'].default_value=.12
body.inputs['IOR'].default_value=1.21
bd._fade(river,town.haze,town.sky)


def flow(way,half,drop):
    rows=[[xyz(x-v*half*k/3,d+u*half*k/3,town.base(d)-drop*town.size(d)) for k in range(-3,4)]
          for x,d,u,v in way if town.near<=d<=town.far]
    grid_mesh('Neris ir Vilnia',len(rows)-1,6,lambda i,j: rows[i][j],river)


town._water=flow
trees=Random(1989)
for i in range(900):
    x,d,r=trees.uniform(-22,44),trees.uniform(46,76),trees.uniform(.42,.78)
    # The top of the hill is bare around the crosses.
    if park(x,d) and hypot(x-bald[0],1.3*(d-bald[1]+1.2))>2.9:
        town.tree(x,d,r*town.size(d)/town.size(56.))
for x,d,u,v in course:
    # Limes along the embankments, where they leave the water in view.
    for s in (-1,1):
        if town.near<d<town.far-4 and (s>0 or d>64) and trees.random()<.8:
            k=town.size(d)
            o=s*(5.9+.6*k)
            town.tree(x-v*o,d+u*o,.66*k*trees.uniform(.8,1.2))

town.fill(kind,where=room,lit=.34,lamps=5,apron=.5,slabs=(4,5,5,9),roof=('gable','hip','mansard'),
          walls=('f6ead2','eccb93','f3dcc0','e3b59a','d9dccb','efe3d2','d8a58a'),
          roofs=('b5523a','a0452f','c4694a','8d4a38','7f8587'),crops=('83a052','78964c','8ba85a'))
town.stats()
# Keep the foot of Castle Hill continuous where it dives beneath the lawn.
ground_patch('Castle lawn',(-21.,-11.),(31.,43.),lambda x,d: min(.1,town.base(d)),
             cells=(5,8),below=.16)
for low,high in ((9.6,21.),(-17.,-9.6)):
    # Lawns on both sides of the Neris, behind the promenade.
    town._strip(course,low,high,.05,bd._matter('7f9d50',town.haze,town.sky,shade=.72,grain=.9))


def slopes(name,x,d,nx,nd,step):
    """Grass on the hills, up to the foot where the streets begin."""
    vs=[xyz(x+i*step,d+j*step,town.ground(x+i*step,d+j*step)-.05) for j in range(nd) for i in range(nx)]
    fs=[(j*nx+i,j*nx+i+1,j*nx+nx+i+1,j*nx+nx+i) for j in range(nd-1) for i in range(nx-1)
        if park(x+(i+.5)*step,d+(j+.5)*step)]
    mesh(name,vs,fs,bd._matter('71904a',town.haze,town.sky,shade=.7,grain=.9),True)


slopes('Kalnų parkas • šlaitai',-14.,46.,82,38,.8)

# Pine woods on the moraine hills east of the town. A saddle keeps the sky behind Gediminas' Tower.
bd.hills('Pavilniai',[(-34,1.9),(-27,1.6),(-22.5,2.1),(-18,1.6),(-14,1.9),(-10.5,1.35),(-7,1.),(-4.6,.62),(-2,.9),(.6,1.5),(3.4,1.9),(6.4,2.05),
                      (9.4,1.6),(12.5,1.5),(16,2.1),(20,1.8),(24,2.2),(34,1.9)],d=168.,foot=.4215,haze=.5,seed=3)
bd.hills('Sapieginė',[(-34,1.2),(-27,1.5),(-23,1.1),(-19.5,1.5),(-15.5,1.1),(-12.5,1.45),(-9,.9),(-5,.3),(-2,.5),(1,.9),(4,1.45),(6.6,1.5),(9.5,.9),
                      (12.4,1.2),(15,1.),(18.4,1.6),(22,1.2),(27,1.6),(34,1.3)],d=148.,foot=.4217,haze=.34,seed=5,canopy=.1)
rim=bd.hills('Antakalnis',[(-34,.8),(-26,.9),(-21.5,.5),(-17,.95),(-13.6,.5),(-10,1.05),(-7.6,.8),(-5,.15),(-1,.3),(2,.7),(5,.95),(8,.5),
                           (11,.75),(14,.4),(17,1.),(20.4,.6),(24,1.1),(34,.8)],d=128.,foot=.4219,haze=.2,seed=8,canopy=.12)
estates=Random(1974)
for u,count in ((-22.3,3),(-18.6,2),(-12.7,3),(-9.6,2),(9.9,3),(13.1,2),(16.6,2),(20.9,3)):
    # Tower blocks of the seventies stand in groups on the first line of hills.
    for i in range(count):
        h,w=estates.choice(((.9,1.5),(1.45,.6),(1.6,.6),(1.2,1.1)))
        x,d,z=rim.crest(u+i*.78+estates.uniform(-.12,.12))
        bd.put(bd.skyscraper(h,w,.5,style='slab',pitch=.19,storey=.19,tone=estates.choice(('efe9df','dfd9cf','e9d8c4'))),
               'Antakalnis • namai',x,d,z-.14,estates.choice((.3,.3,-.5)),haze=.2,paint=True)

group('18  •  Balloons over the valley')
# The nearer pair crosses the saddle above the palace. Their baskets sit
# below the top of the flag, leaving the tower isolated against the hills.
# The fabric panels run continuously from the mouth to the parachute.
aerial=District('Vilnius • balloon',112,.144)


def balloon(x,d,z,r,colours,burner=False):
    p=city_parts()
    profile=[(.486,.214),(.782,.373),(1.227,.702),(1.687,.943),(2.069,1.),
             (2.394,.931),(2.709,.716),(2.947,.399),(3.019,.126)]
    for i in range(16):
        ring=[]
        faces=[]
        for j,(h,w) in enumerate(profile):
            for k in (0,.5,1):
                a=(i+k)*pi/8
                R=(1.021 if k==.5 else .974)*w*r
                ring.append((R*cos(a),R*sin(a),r*h))
            if j:
                for k in range(2):
                    t=3*(j-1)+k
                    faces.append((t,t+1,t+4,t+3))
        cloth=colours[i%len(colours)]
        if burner:
            # The burner lights the skirt first. Fade continuously up the gores.
            name='Šviesa • '+cloth
            if name not in lit_panels:
                tree=surface(name,cloth,.78).node_tree
                add,link=tree.nodes.new,tree.links.new
                shader=tree.nodes['Principled BSDF']
                shader.inputs['Emission Color'].default_value=color(cloth)
                split=add('ShaderNodeSeparateXYZ')
                link(add('ShaderNodeNewGeometry').outputs['Position'],split.inputs[0])
                falloff=add('ShaderNodeMapRange')
                falloff.interpolation_type='SMOOTHSTEP'
                link(split.outputs['Z'],falloff.inputs[0])
                falloff.inputs[1].default_value=z+.58*r
                falloff.inputs[2].default_value=z+2.83*r
                for frame,moment in moments:
                    energy=dict(day=.014,evening=.41,dusk=.98,night=1.48,dawn=.74)[moment]
                    key(falloff.inputs[3],'default_value',energy,frame)
                    key(falloff.inputs[4],'default_value',.035*energy,frame)
                link(falloff.outputs[0],shader.inputs['Emission Strength'])
                lit_panels.add(name)
            cloth=name
        p.add(ring,faces,cloth)
    p.vertical(0,0,3.016*r,3.038*r,.127*r,colours[0],n=16)
    p.block(0,0,.104*r,.272*r,.261*r,.211*r,'Old oak')
    for i in (-1,1):
        for j in (-1,1):
            rail(p,i*r*.137,j*r*.127,.185*r,i*r*.149,j*r*.147,.546*r,.011*r,'Dark iron',4)
    p.vertical(0,0,.329*r,.577*r,.048*r,'Lantern glass',n=6)
    aerial.finish(p,x,d,z)


lit_panels=set()
balloon(-2.24,33.17,7.38,.967,['a02034','ee5137','ffa94f','fff1cd','ee5137','a02034','6e2437','fff1cd'],True)
balloon(1.72,36.12,7.57,.657,['186069','459997','f5eaca','e5ac3a'])
balloon(-28.678,47.234,10.622,.961,['8f2e39','c14230','fff2d7','ec9448'])
balloon(-34.743,51.279,8.633,.684,['355375','3c7991','fff6d8','fff6d8'])

group('19  •  Katedros aikštė')
surface('Buff flags','e8dac2',.747,texture=('bca68c',(5.58,6.12,3.42),.014))
surface('Granite setts','bba894',.717,texture=('8e8076',(5.13,4.69,1.83),.013))
surface('Paving joint','a2998e',.792,texture=('6a655f',(5.42,7.49,5.11),.011))
surface('Lawn','81a342',.921,texture=('416344',(.811,1.673,1.411),.028))
surface('Road marking','e9ddbe',.738,texture=('b6b19d',(4.92,6.19,3.42),.014))
surface('Bus red','d4392d',.344,.213,('932522',(4.49,3.17,3.16),.017))
surface('Bus ivory','f1ead7',.411,.263,('ccbca2',(4.32,4.02,1.58),.016))
surface('Tyres','232632',.793,texture=('171822',(6,6,6),.014))
surface('Bus windows','3a5268',.168,.393,('142a34',(1.14,.687,.157),.004))
surface('Amber lights','ffb34c',.217,.113,glow=3.741)
surface('Red lights','d02b1d',.261,.068,glow=1.917)

# The dark inlaid bands mark the alignment of the earlier castle,
# with a pair of circles enclosing the foot of the cathedral belfry.
p=city_parts()
for i in range(42):
    x=(i-21)*1.231
    p.block(x,-9,.004,.019,25.875,.004,'Paving joint')
for i in range(22):
    y=-21.913+i*1.189
    p.block(0,y,.004,51.702,.019,.004,'Paving joint')
for t in (-18.133,-14.718,-10.713,-7.347):
    p.block(0,t,.009,34.664,.109,.004,'Granite setts')
for t in (-14.372,-10.268,-3.629,3.893,9.761,14.621):
    p.block(t,-7.978,.01,.14,21.861,.007,'Rose paving')
p.draw('Marble tiles • inlay',0,0,square,axis)

X,D,Z=site(*bell,0)
p=city_parts()
for r,w,m in [(2.261,.107,'Basalt band'),(2.517,.067,'Rose paving'),
              (2.613,.057,'Basalt band'),(3.687,.083,'Granite setts')]:
    vs=[(k*cos(i*pi/36),k*sin(i*pi/36),.021) for i in range(73) for k in (r,r+w)]
    p.add(vs,[(i,i+1,i+3,i+2) for i in range(0,144,2)],m)
p.draw('Marble tiles • tower rings',X,D,square)
p=city_parts()
p.block(0,0,.015,.511,.511,.013,'Red granite')
p.vertical(0,0,.017,.031,.186,'Old gold',n=12)
p.vertical(0,0,.031,.038,.141,'Red granite',n=12)
p.draw('Marble tiles • Stebuklas',*site(12.874,-53.641,0),axis)

# The avenue approaches the square from the west. Local coordinates
# follow its centre line through the junction with the cross street.
junction=(-4.741,-27.461)
avenue=.117


def ave(u,v,h=0):
    return *move(*junction,avenue,u,v),square+h


p=city_parts()
p.block(0,0,.007,117.613,4.986,.011,'City asphalt')
p.block(0,-60.634,.004,4.313,118.337,.011,'City asphalt')
for s in (-1,1):
    p.block(s*3.694,-62.811,.021,3.106,119.67,.027,'Buff flags')
    for t in (-1,1):
        p.block(s*29.671,t*4.782,.019,54.923,4.624,.014,'Buff flags')
for j in range(-33,34):
    u=1.587*j
    if abs(j)<4: continue
    p.block(u,0,.021,.85,.076,.007,'Road marking')
for j in range(65):
    p.block(0,-6.917-j*1.822,.022,.059,1.026,.008,'Road marking')
for s in (-1,1):
    for j in range(9):
        p.block(3.471*s,(j-4)*.509,.028,1.226,.242,.007,'Road marking')
        p.block(19.847*s,(j-4)*.509,.028,1.226,.242,.007,'Road marking')
for v in (-4.016,-26.182,-47.613,-69.126,-96.421):
    for j in range(8):
        p.block((j-3.5)*.509,v,.031,.237,1.333,.011,'Road marking')
p.draw('Marble tiles • road markings',*ave(0,0),avenue)
p=city_parts()
for s in (-1,1):
    for j in range(13):
        u=s*(4.553+j*4.274)
        p.block(u,-2.514,.014,4.264,.139,.102,'Dressed stone')
        p.block(u,2.514,.014,4.264,.139,.102,'Dressed stone')
    for j in range(23):
        p.block(s*2.202,-5.013-j*5,.026,.138,4.991,.103,'Dressed stone')
p.block(0,2.514,.017,4.851,.136,.122,'Dressed stone')
p.draw('Gedimino pr. • kerbs',*ave(0,0),avenue)

walks=Random(977)
coats=['517492','9e4134','466749','386478','fbce67','cf4c3c','faf3e3','844733','6c6b7e']
visitors=[(*site(x,y,.093),n) for x,y,n in [
    (-41,-43,2),(-28,-37,1),(-23,-51,2),(-16,-62,2),(-7,-43,1),(-2,-50,3),
    (3,-45,2),(8,-63,2),(13,-55,1),(17,-45,2),(17,-71,1),(24,-54,2),
    (32,-62,3),(36,-57,1),(39,-41,2),(51,-42,1),(47,-8,2),(58,-16,3),
    (-38,-21,2),(-52,-36,2),(-34,-7,2),(-27,5,3),(-7,-73,1),(-38,-61,1)]]
centre=(-1.04,-12.12)
visitors=[v for v in visitors if hypot(v[0]-centre[0],v[1]-centre[1])>2.94]
for i in range(19):
    a=.35+1.5*pi*i/18
    radius=3.11+.13*sin(17*a)
    visitors.append((*move(*centre,a,radius,0),square+.018,1+i%3))
strollers('Cathedral Square • visitors',4117,visitors,coats,.402)


def ratelis(p,n,r,turn,step):
    """The two circles turn opposite ways. Each hand meets the next one."""
    linen='fcf4d9'
    for i in range(n):
        a=turn+2*pi*i/n
        u,d=move(*centre,a,r,0.)
        foot=square+.016
        cloth=('bd3838','315575','ca7925','447256','822642','346858')[i%6]
        for side in (-1,1):
            x,y=move(u,d,a,side*.037,side*step*.076)
            rail(p,x,y,foot,u,d,foot+.224,.021,'4a3733',4)
            x,y=move(u,d,a,0.,side*.05)
            # Half a chord either side of the body, slightly lifted.
            b=a+side*pi/n
            X,Y=move(*centre,b,r*cos(pi/n),0)
            rail(p,x,y,foot+.342,X,Y,foot+.314+.06*cos(3*b),.02,linen,4)
        if i%2==0:
            lathe(p,u,d,[(foot+z,w) for z,w in ((.079,.121),(.127,.113),(.244,.048))],cloth,8)
            p.vertical(u,d,foot+.093,foot+.109,.123,linen,.119,n=8)
            # A linen apron hangs on the inward side of the skirt.
            p.face([(*move(u,d,a,x,y),foot+z) for x,y,z in
                    ((-.12,-.058,.102),(-.055,-.035,.247),(-.055,.035,.247),(-.12,.058,.102))],linen)
        p.vertical(u,d,foot+.211,foot+.365,.051,cloth,.068,n=6)
        p.vertical(u,d,foot+.212,foot+.236,.056,'e5ab38',.057,n=6)
        p.vertical(u,d,foot+.359,foot+.442,.031,'d99a74',.045,n=6)
        p.vertical(u,d,foot+.424,foot+.469,.05,'4a3224',.04,n=6)
        if i%2==0:
            p.vertical(u,d,foot+.443,foot+.466,.061,'e7ad3c',n=8)
        else:
            lathe(p,u,d,[(foot+z,w) for z,w in ((.44,.068),(.451,.067),(.459,.042),(.498,.037))],'413436',7)


p=city_parts()
ratelis(p,28,1.95,.17,1)
ratelis(p,14,.968,-.05,-1)
p.draw('Skamba skamba kankliai • rateliai',0,0,0)
for dx in (-2.6,2.6):
    lamp('Šokiai • aikštė',xyz(centre[0]+dx,centre[1]-2.48,2.29),27.,1.15,'ffd99b',
         xyz(centre[0]+.4*dx,centre[1],.42))

group('20  •  Chestnuts and lindens')
# A short, wide crown above a walking-height understory. Large figures
# of leaflets are reserved for the trees nearest the camera.
wood=Random(1439)
twigs=Random(5173)
greens=['182e24','365932','497139','668431','87a43b','a4ba43',
        '425c27','799732','9cbb4a','c5a838','db903d','30604f','94a751']
crowns=Batch([foliage('Chestnut leaf '+str(j),m) for j,m in enumerate(greens)])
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
    branches.tube(base,fork,.028*h,'Bark',.017*h,n=7)
    shade=wood.choice([(2,7,5),(6,4,9),(3,9,10)]) if yellow else wood.choice([
        (0,1,7),(0,6,4),(1,2,4),(6,3,8),(1,6,2),(0,11,12)])
    fine=-109<d<13 and abs(x)<21
    n=15 if fine else 10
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


def leaves_flush():
    global branches
    branches.draw('Chestnut canopy • branches',0,0,0)
    branches=city_parts()
    crowns.flush('Chestnut canopy')['breeze']=.342



parks=Random(1584)
# Keep the face of the hill open, planting heavily at its foot.
for i in range(114):
    a=parks.uniform(-pi,.26)
    t=parks.uniform(9.732,13.114) if -2.326<a< -1.04 else parks.uniform(7.229,13.536)
    x,d,z=shoulder(a,t)
    if (x> -8.63 and d<13.949) or (x>3 and d<18.673) or abs(x)>20: continue
    h=parks.uniform(1.211,3.613)
    if 6.44<x<10.67 and z>3.141: h*=.397
    tree(x,d,max(square,z),h,parks.uniform(.729,1.122),i%9==0)
leaves_flush()

p=city_parts()
for x,d,w,L in [(-11.252,5.041,6.427,13.421),(-15.271,-3.996,6.212,11.492),
                (16.772,-6.942,3.343,15.631),(-19.673,-13.917,5.717,8.541)]:
    p.block(x,d,.042,w+.319,L+.298,.101,'Dressed stone')
    p.block(x,d,.067,w,L,.11,'Lawn')
    for i in range(6):
        u=x+(.251 if i%2==0 else -.251)*w
        v=d+(i//2-1)*.337*L
        tree(u,v,square+.113,parks.uniform(3.416,5.341),1.022,i%5==2)
        for j in range(9):
            t=j*2.399
            spray(xyz(u+.531*cos(t),v+.577*sin(t),square+.28),.381,.417,
                  parks.choice([(0,2,4),(1,6,7),(6,7,5)]),True)
p.draw('Cathedral Square • garden walls',0,0,square)
leaves_flush()

for j in range(3):
    d=12.971-j*5.18
    for s in (-1,1) if j else (1,):
        for i in range(7):
            x=s*(22.219+i*3.693+parks.uniform(-.973,.612))
            y=d+parks.uniform(-.724,.618)
            tree(x,y,square,parks.uniform(3.238,5.991),parks.uniform(.89,1.146),i%5==4)
leaves_flush()
for x,d,h in [(-21.211,-7.274,4.177),(-20.634,-2.716,5.414),(-10.361,-4.661,4.692),
              (-9.078,-.733,3.818),(14.121,1.217,3.441),(18.842,3.47,4.297),
              (19.662,-.33,4.583),(20.176,-5.014,4.185),(20.369,-9.314,4.69),
              (-13.217,-12.617,4.513),(-11.771,-16.451,4.171),(-17.106,-17.818,5.38)]:
    tree(x,d,square,h,1.81 if x>16 else 1.184)
leaves_flush()

# Cast iron grilles interrupt the paving in the same rhythm as the
# trees and their lanterns. Leave an opening in front of the portico.
def grate(p,u,v):
    p.vertical(u,v,.024,.058,.511,'Dark iron',n=10)
    p.vertical(u,v,.053,.061,.382,'Chestnut',n=10)


p=city_parts()
for j in range(23):
    u=(j-11)*3.854
    if -5<u<18: continue
    if abs(u)>24 and u>0: continue
    v=6.459
    grate(p,u,v)
    tree(*ave(u,v,.071),parks.uniform(3.681,4.874),1.163,j%4==1)
for j in range(22):
    u=(j-11)*4.427
    if -5<u<5: continue
    v=-4.223
    grate(p,u,v)
    tree(*ave(u,v,.068),parks.uniform(3.132,4.587),1.19,j%7==1)
p.draw('Gedimino pr. • grilles',*ave(0,0),avenue)
leaves_flush()

group('21  •  Evening lights')
for x in (-19.624,-12.334,-7.494,-2.433,2.433,7.494,12.334,19.624):
    y=-43.411 if abs(x)<16 else -39.124
    lamp('Cathedral • warm stone',xyz(*site(x,y,1.339)),12,1.014,'ffc583',
         xyz(*site(x,y+6.833,9.34)))
for x in (-9.778,0,9.778):
    lamp('Cathedral • portico lantern',xyz(*site(x,-34.11,7.664)),4,.431,'ffbd62')
for s in (-1,1):
    lamp('Cathedral • dome wash',xyz(*site(s*29,11.427,26.673)),41,1.84,
         'ffdb9d',xyz(*site(s*16.781,24.776,24.943)))
for x,d,h,X,D,H,power,tint in [
        (-12.212,-3.99,6.591,-5.763,2.818,3.829,68,'ffe0a7'),
        (.638,-8.931,7.971,.521,-3.557,4.637,56,'ffdb9d'),
        (3.881,-12.711,2.913,6.842,-9.816,4.611,52,'ffce86'),
        (10.942,-11.617,7.642,6.815,-9.614,6.721,56,'ffde9a'),
        (6.427,-12.911,11.256,6.961,-9.523,9.637,33,'ffc978'),
        (9.032,-7.068,3.017,10.817,-4.292,1.937,17,'ffd98d'),
        (-12.744,21.082,8.311,-8.427,23.713,9.121,64,'ffad72'),
        (-4.024,18.384,8.383,-7.941,23.741,8.638,98,'ffa35c'),
        (4.917,21.336,6.947,3.374,24.926,7.438,26,'ffc572'),
        (-8.313,14.204,6.163,-7.442,20.512,6.541,45,'ffcf9b'),
        (6.309,1.481,2.237,8.652,6.616,3.114,52,'ffbd7f'),
        (12.688,3.114,4.214,11.416,7.814,3.178,45,'ffd79d'),
        (18.63,4.272,2.526,16.988,7.017,3.521,34,'ffca82')]:
    lamp('Cathedral Square • floodlights',xyz(x,d,h),power,1.839,tint,xyz(X,D,H))

for h in (20.414,31.169):
    lamp('Belfry • chimes',xyz(*site(*bell,h)),7,.334,'ffbb67')

group('22  •  The trolleybus')
# A red and ivory trolleybus at the crossing. Its twin shoes sit on
# the contact wires. The return direction has a separate pair.
bus=(6.269,1.246)
p=city_parts()
for z,w,L,h,m in [(.146,3.452,.721,.214,'Bus red'),(.36,3.484,.714,.082,'Bus ivory'),
                  (.442,3.413,.697,.356,'Bus windows'),(.798,3.47,.727,.069,'Bus red'),
                  (.867,3.422,.696,.052,'Bus ivory'),(.927,1.383,.509,.123,'Dark iron')]:
    panel(p,0,0,z,w,L,h,m)
for s in (-1,1):
    for t in (-1,1):
        x=t*1.053+.081
        rail(p,x,s*.269,.169,x,s*.368,.169,.166,'Tyres',10)
        rail(p,x,s*.367,.169,x,s*.388,.169,.098,'Dressed stone',9)
        rail(p,x,s*.384,.169,x,s*.404,.169,.047,'Dark iron',8)
    for j in range(9):
        u=(j-4)*.411
        panel(p,u,s*.349,.429,.043,.057,.38,'Bus ivory')
        if j<8:
            pane(p,u+.205,s*.357,.468,.342,.292,'Bus windows' if j%3 else 'cool')
    panel(p,1.713*s,0,.14,.036,.703,.063,'Dark iron')
    panel(p,1.701*s,0,.431,.053,.039,.374,'Bus ivory')
    for v in (-1,1):
        panel(p,1.733*s,.261*v,.256,.029,.114,.06,
              'Red lights' if s>0 else 'Lantern glass')
        panel(p,1.653*s,.34*v,.418,.094,.057,.394,'Bus ivory')
        rail(p,-1.523,.341*v,.761,-1.802,.427*v,.764,.013,'Dark iron')
        panel(p,-1.791,v*.437,.658,.044,.061,.141,'Dark iron')
    rail(p,.151,.141*s,1.041,2.361,.161*s,1.884,.017,'Dark iron')
    panel(p,2.36,.161*s,1.868,.166,.063,.037,'Dark iron')
for x in (-1.459,-.129,1.433):
    panel(p,x,.349,.161,.353,.051,.614,'Dark iron')
    for s in (-1,1):
        pane(p,x+s*.087,.379,.389,.133,.341,'Bus windows')
        panel(p,x+s*.087,.383,.181,.134,.021,.207,'Bus red')
panel(p,-1.744,0,.713,.027,.344,.078,'Recess')
for j in range(5):
    panel(p,-1.763,.047*(j-2),.731,.017,.024,.048,'Amber lights')
p.draw('Arkikatedra • waiting trolleybus',*ave(*bus,.011),avenue)

p=city_parts()
for i in range(8):
    u=-44.822+i*13.271
    for s in (-1,1):
        p.vertical(u,s*2.802,0,2.368,.039,'Dark iron',.024,n=6)
    rail(p,u,-2.804,2.216,u,2.804,2.216,.014,'Dark iron',4)
    for s in (-1,1):
        for v in (-1,1):
            y=1.246*s+.161*v
            rail(p,u,y,1.884,u,y,2.216,.012,'Dark iron',4)
            if i<7:
                rail(p,u,y,1.884,u+13.271,y,1.884,.012,'Dark iron',4)
p.draw('Arkikatedra • copper conductors',*ave(0,0,.011),avenue)
for u,v,paint,taxi in [(-19.621,-1.294,'6b8a93',False),(-10.141,-1.231,'efd06f',True),
                       (13.163,1.241,'315067',False),(24.367,-1.214,'eadcbc',False),
                       (31.186,1.244,'b44831',False),(-28.678,1.247,'f1e6c4',False)]:
    saloon('Arkikatedra • cars',*ave(u,v,.009),1.337,avenue+(pi if v>0 else 0),
           paint,taxi=taxi)

group('23  •  Gediminas Avenue')
surface('Dove stone','ded0be',.731,texture=('a28e81',(2,3,4),.029))
surface('Confectioner','9bbeb5',.677,texture=('537c72',(2.66,3.81,2.62),.023))
surface('Ochre plaster','eac28b',.716,texture=('ba764a',(3.47,2.87,3.51),.033))
surface('Chalk','fff2d7',.725,texture=('e4c098',(2.42,3.1,2.771),.026))
surface('Wine red','933845',.729,texture=('621924',(2.57,3.73,6.14),.017))
surface('Pine green','2a5948',.671,texture=('183329',(3.74,4.12,2.62),.022))
surface('Gold cloth','eab644',.717,texture=('b97a2b',(3.21,2.67,6.52),.021))
surface('Pale cloth','fff4d9',.766,texture=('cdbca3',(2.51,4.12,2.14),.017))
surface('Shop window','fac494',.254,.09,('99562e',(2.91,5.63,.683),.019),glow=1.59)
fronts=Random(268)
finishes=['Dove stone','Old rose','Pale peach','Ducal white','Confectioner',
          'Ochre plaster','Lithuanian plaster','Mint']


def storefront(p,w,h,n,levels,trim,detail,shade):
    step=w/n
    H=h/levels
    for j in range(levels):
        for i in range(n):
            x=(i+.5)*step-w*.5
            if j==0:
                arch(p,x,-.024,.109,step*.772,H*.847,step*.321,'Chestnut',7)
                arch(p,x,-.051,.166,step*.667,H*.764,step*.289,
                     fronts.choice(['Shop window','cool','curtain','smoke','amber']),7)
                panel(p,x,-.064,.142,.047,.069,H*.733,'Chestnut')
                panel(p,x,-.062,H*.613,step*.711,.078,.054,'Chestnut')
            else:
                z=j*H+H*.192
                W=step*.449
                casement(p,x,0,z,W,H*.562,fronts.choice(palace_glass),detail)
                if detail and j==1:
                    polygon(p,[(x-W*.739,z+H*.648),(x+W*.739,z+H*.648),
                               (x,z+H*.789)],-.146,.171,trim)
    for s in (-1,1):
        panel(p,s*(w*.5-.109),-.031,0,.152,.174,h-.093,trim)
    if detail:
        for j in range(8):
            v=-w*.5+j*w/8
            m=shade if j%2 else 'Pale cloth'
            p.add([(v,0,H*.869),(v+w/8,0,H*.869),(v+w/8,-.661,H*.691),
                   (v,-.661,H*.691),(v,-.661,H*.629),(v+w/8,-.661,H*.629)],
                  [(0,3,2,1),(3,4,5,2)],m)


def turret(p,x,y,z,r):
    p.vertical(x,y,.171,z+.474,r,'Ducal white',n=10)
    for h in [1.316,2.96,z-.173,z+.491]:
        p.vertical(x,y,h,h+.103,r*1.093,'Mouldings',n=10)
    profile=[(z+.545,1.176*r),(z+.649,1.184*r),(z+.821,.891*r),
             (z+1.237,.766*r),(z+1.817,.671*r),(z+2.261,.497*r),(z+2.781,.069*r)]
    lathe(p,x,y,profile,'Oxide',10)
    for i in range(10):
        a=i*pi/5
        for (h,w),(H,W) in zip(profile[1:],profile[2:]):
            rail(p,x+w*cos(a),y+w*sin(a),h,x+W*cos(a),y+W*sin(a),H,.022,'Weathered lead',4)
        for j in range(3):
            u,v=x+cos(a)*r,y+sin(a)*r
            X,Y=u-.137*sin(a),v+.137*cos(a)
            U,V=u+.137*sin(a),v-.137*cos(a)
            h=.614+j*(z-.664)/3
            p.add([(U,V,h),(X,Y,h),(X,Y,h+.641),(U,V,h+.641)],[(0,1,2,3)],
                  fronts.choice(palace_glass))
    p.vertical(x,y,z+2.691,z+3.253,.024,'Old gold',.012,n=5)


def masonry(p,w,L,h,levels,material):
    # Divide the continuous walls at floor slabs so that blind lower
    # storeys behind the next roof do not need a full-height light map.
    for i in range(4):
        span,depth=(w,L) if i%2==0 else (L,w)
        for j in range(levels):
            low=j*h/levels if j else -.082
            high=(j+1)*h/levels
            a=i*pi*.5
            p.add([(*move(0,0,a,u,-depth*.5),z) for u,z in
                   [(-span*.5,low),(span*.5,low),(span*.5,high),(-span*.5,high)]],
                  [(0,1,2,3)],material)


def cornice(p,w,L,z,H,t):
    for s in (-1,1):
        panel(p,0,s*L*.5,z,w+t,t,H,'Chalk')
        panel(p,s*w*.5,0,z,t,L-t,H,'Chalk')


def avenue_house(s,v,w,L,h,levels,material,index):
    u=s*(5.212+w*.5)
    k=h/levels
    yaw0=avenue
    p=city_parts()
    masonry(p,w,L,h,levels,material)
    for z,H,t in [(0,.137,.091),(k-.097,.122,.112),(h-.221,.093,.123),
                  (h-.093,.145,.31)]:
        cornice(p,w,L,z,H,t)
    m=fronts.choice(pitches)
    cap=fronts.uniform(1.12,1.757)
    if index in (0,4,6,10):
        roof=[(h+.035,w+.416,L+.447),(h+.871,w-.812,L-.763),
              (h+cap,w-2.184,L-2.146)]
        frieze(p,0,0,roof,'Sheet zinc')
        roof_trim(p,roof,k,'Weathered lead',metal=True)
        # The flat crown carries a low glazed light over the stairwell.
        n=round((w-2.184)/(.464*k))
        for i in range(1,n):
            seam=(i/n-.5)*(w-2.184)
            panel(p,seam,0,h+cap-.009,.048,L-2.146,.047,'Weathered lead')
        side=1 if index in (0,6) else -1
        x=side*.128*w
        panel(p,x,-.189,h+cap,1.379,1.121,.154,'Weathered lead')
        for i in (-1,0,1):
            panel(p,x+i*.427,-.189,h+cap+.148,.379,.939,.027,'cool')
        for j in range(4):
            x=(j-1.5)*w*.237
            panel(p,x,-L*.5+.096,h+.099,.653,.624,.642,'Ducal trim')
            panel(p,x,-L*.5-.243,h+.179,.402,.067,.397,fronts.choice(palace_glass))
            panel(p,x,-L*.5+.063,h+.741,.783,.803,.101,'Weathered lead')
    else:
        roof=[(h+.023,w+.352,L+.396),(h+cap,w-3.951,.328)]
        frieze(p,0,0,roof,m)
        roof_trim(p,roof,k,m,metal=m=='Weathered lead')
        if (index+s)%3:
            for side in (-1,1):
                roof_light(p,side*w*.172,(-.5*roof[0][2],h+.023),(-.164,h+cap),k,
                           'Weathered lead','smoke' if index%2 else 'cool')
    for j in (-1,1):
        panel(p,j*w*.283,.413,h+.411,.392,.327,cap,'Ducal trim')
        panel(p,j*w*.283,.413,h+.361+cap,.516,.447,.113,'Rose tile')
        for t in (-1,1):
            p.vertical(j*w*.283+t*.099,.413,h+cap+.46,h+cap+.616,.077,'Dark iron',n=6)
    if (s<0 and index in (1,7)) or (s>0 and index==5):
        turret(p,-s*(w*.5-.092),-L*.5+.123,h,.872)
    p.draw('Gedimino pr. • eaves',*ave(u,v),yaw0)
    shade=fronts.choice(['Wine red','Pine green','Gold cloth'])
    for side in (0,-s):
        q=city_parts()
        span,depth=(w,L) if not side else (L,w)
        storefront(q,span,h,max(4,round(span/1.431)),levels,'Chalk',
                   index%3==0 or side==0,shade)
        X,D=move(u,v,side*pi*.5,0,-depth*.5)
        q.draw('Gedimino pr. • shopfronts',*ave(X,D),yaw0+side*pi*.5)


# Keep the blocks nearest the square low. Beyond the first junction,
# the taller rooflines and occasional copper turret frame the walk.
for s in (-1,1):
    v=-27.781 if s<0 else -30.116
    for j in range(11):
        w=fronts.uniform(6.139,8.796)
        L=fronts.uniform(6.871,8.734)
        storeys=3 if j in (0,2,4,7) else 4
        h=fronts.uniform(1.433,1.693)*storeys
        if j==0: h=4.318
        avenue_house(s,v-L*.5,w,L,h,storeys,fronts.choice(finishes),j)
        # Clear the projecting dormers and zinc flashing of the next house.
        v-=L+(.613 if j%3 else 1.764)
terraces=District('Old Town • red roofs',171,.034,spaced_dormers=True,roof_course=.136)
for j in range(15):
    v=-11.281-j*7.531
    for side in (-1,1):
        u=17.418 if v> -29 else 15.214
        # The wings of the wide crop end sooner than the avenue.
        # Below that line only the roofs near its left edge can appear.
        end=44.722+.112*v if j<12 else (24 if side<0 else 0)
        while u<end:
            w=fronts.uniform(5.114,7.726)
            l=fronts.uniform(4.362,5.951)
            h=fronts.uniform(4.786,6.916)
            X,D,Z=ave(side*(u+w*.5),v)
            offset=fronts.uniform(-.134,.138)
            a=offset+avenue
            width,l=fit_plot(w+.375,l+.253,offset,overhang=.179 if j<4 else .086)
            width=min(w,width)
            if j<4:
                city_house(X,D,Z,width,l,h,fronts.choice(finishes),'hip',a,floors=3,bays=4,
                           roof_mat=fronts.choice(pitches),roof_h=.346*l,detail=1,dormers=3)
            else:
                finish,roof=fronts.choice(finishes),fronts.choice(pitches)
                terraces.house(X,D,Z,width,l,h,4,finish,roof,a,style='hip',rise=.352*l,bays=4,
                               roof_detail=True,standing_seams=roof=='Weathered lead',
                               dormers=(j+round(u))%3==0)
            u+=w+fronts.uniform(.493,1.799)

group('24  •  The avenue gardens')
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
                       .023,'Dark iron',n=5)
    for j in (-1,0,1):
        p.block(x,y+j*.116,z+.198,1.271,.099,.048,'Old oak')
    for j in (.314,.432):
        p.block(x,y+.114*sign,z+j,1.217,.051,.093,'Old oak')


p=city_parts()
for s in (-1,1):
    for v in (-11.629,-21.187):
        u=s*10.741
        p.block(u,v,.054,10.542,7.234,.108,'Dove stone')
        p.block(u,v,.083,10.289,6.963,.121,'Lawn')
        for t in (-1,1):
            for j in range(5):
                a=u+1.893*(j-2)
                b=v+t*2.777
                flowerbed(*ave(a,b,.137),.876,2*((j+int(v))%3),.693)
        for q in (-2.141,2.141):
            a=u+q
            tree(*ave(a,v,.141),parks.uniform(2.816,3.662),1.162,v<-16 and q>1)
            for j in range(18):
                t=2*pi*j/18
                spray(xyz(*ave(a+cos(t)*1.263,v+sin(t)*1.263,.436)),
                      .454,.419,(1,2,4),True)
        for t in (-1,1):
            bench(p,u+t*2.617,v+4.081,.007,-1)
for side in (-1,1):
    for j in range(17):
        v=-9.174-j*6.089
        if min(abs(v+k) for k in (26.182,47.613,69.126,96.421))<1.513: continue
        u=side*3.421
        grate(p,u,v)
        h=parks.uniform(3.271,4.462) if j>2 else 2.921
        if j==0 and side>0: h=1.686
        tree(*ave(u,v,.052),h,parks.uniform(.867,1.109),j%6==2)
        if j%2==1:
            flowerbed(*ave(u,v+.231,.063),.611,j%3*2,.879)
    for j in range(9):
        u=side*14.377
        v=-27.216-j*8.957
        tree(*ave(u,v),parks.uniform(4.533,6.727),1.161,j%4==0)
    leaves_flush()
for s in (-1,1):
    for i in range(5):
        u=s*(8.021+i*5.612)
        bench(p,u,4.748,.037,1)
p.draw('Gedimino pr. • planters and benches',*ave(0,0),avenue)

for j,(x,d) in enumerate([(-8.172,-7.142),(-7.232,-12.863),(-14.713,-16.14),
                          (13.418,-6.832),(13.742,-11.984),(13.819,-17.13),
                          (18.688,-15.263),(-5.736,-18.663),(6.159,-18.624)]):
    p=city_parts()
    lathe(p,0,0,[(0,.419),(.169,.383),(.356,.556),(.432,.572)],'Dove stone',9)
    p.draw('Square • stone planters',x,d,square)
    flowerbed(x,d,square+.377,.59,(j%3)*2,.856)
petals.flush('Chestnut canopy • roses')['breeze']=.183
blossoms.flush('Trailing flowers')

group('25  •  Lights along the boulevard')
def streetlight(x,d,z,h=2.242,rot=avenue):
    p=city_parts()
    lathe(p,0,0,[(0,.109),(.214*h,.091),(.26*h,.038),(.762*h,.034),
                 (.771*h,.094)],'Dark iron',6)
    for s in (-1,1):
        u=s*.201
        rail(p,0,0,h*.684,u,0,h*.797,.037,'Dark iron',5)
        p.vertical(u,0,h*.781,h*.91,.087,'Lantern glass',.131,n=5)
        p.vertical(u,0,h*.909,h*.974,.154,'Dark iron',.033,n=5)
        p.vertical(u,0,h*.964,h,.033,'Old gold',.013,n=5)
    p.draw('Avenue • twin lanterns',x,d,z,rot)
    lamp('Avenue • glow',xyz(x,d,z+.846*h),13,.336,'ffc176')


for u in [-36.818,-25.723,-17.172,-9.611,-3.128,9.649,15.823,22.346,31.716]:
    streetlight(*ave(u,3.452,.031),1.869)
for u in [-27.141,-14.394,-6.768,3.116,15.567,23.616]:
    streetlight(*ave(u,-3.794,.037),2.067)
for x,d in [(-7.681,-5.243),(-10.138,-11.431),(5.049,-7.519),
            (8.716,-7.112),(14.692,-8.116),(14.141,.176),(-11.974,.619)]:
    streetlight(x,d,square+.033,1.533,axis)

p=city_parts()
crowd=[]
for s in (-1,1):
    for j in range(11):
        v=-11.747-j*9.248
        streetlight(*ave(s*2.514,v,.047),2.376)
        if j%2==1:
            bench(p,s*4.021,v+.681,.036,s)
        if j>2 and j%3!=1:
            lamp('Shopfront • warm wash',xyz(*ave(4.687*s,v,1.319)),9,.556,'ffbf65')
        # Alternate groups between the shop fronts and the kerb. Leave
        # the bench bay free and pass the tree grates on the open side.
        for i in (-1,0,1):
            b=v+i*2.761+walks.uniform(-.571,.471)
            u=walks.uniform(4.327,4.681) if i else walks.uniform(2.723,2.961)
            if not i and any(abs(b+9.174+k*6.089)<1.17 for k in range(17)):
                b-=1.354
            crowd.append((*ave(s*u,b,.036),walks.choice([1,1,2,2,3])))
    for j in range(13):
        u=-25.5+3.983*j+walks.uniform(-1.063,1.132)
        crowd.append((*ave(u,s*3.316,.031),walks.choice([1,2])))
p.draw('Avenue • street benches',*ave(0,0),avenue)
for u,v,n in [(3.646,.063,2),(-3.328,-1.173,1),(1.213,-4.17,2),
              (-.689,-47.679,1),(.331,-26.063,2),(.652,-69.276,3),(-1.412,-96.37,2)]:
    crowd.append((*ave(u,v,.038),n))
strollers('Boulevard • pedestrians',12914,crowd,coats,.561)

for v,u,m,taxi in [(-10.317,-1.221,'b2ccd6',False),(-17.871,1.348,'b63e32',False),
                   (-22.436,-1.212,'4b545c',False),(-31.878,-1.067,'e3ac32',True),
                   (-37.136,1.171,'37657e',False),(-42.126,1.184,'e7dacf',False),
                   (-52.128,-1.218,'394458',False),(-58.317,1.171,'c34734',False),
                   (-63.179,-1.109,'f3d37c',True),(-73.354,-1.212,'a63332',False),
                   (-76.431,1.146,'d9cdc3',False),(-84.853,1.169,'406655',False),
                   (-90.417,-1.211,'b9babc',False),(-98.763,1.263,'da982c',True)]:
    saloon('Avenue • cars',*ave(u,v,.006),1.472,avenue+pi*.5*(1 if u>0 else -1),m,taxi=taxi)

"""Gdańsk • the Żuraw above the Motława.

The gate, ship and quays share one coordinate system. The street runs
towards +u, the inner city is +v, the channel is -v. The three parts
of the gate preserve the street passage and the stepped overhang of
the wooden hoist on the river side.
"""
from math import atan2, hypot, radians
from random import Random
from city_districts import District
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from hillside import aim_camera, color, foliage, key, lighting, moments

incline=9.4
distance=234.27
eye=xyz(0,-distance*cos(radians(incline)),4.231+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=480)
import backdrop as bd
gate=(1.914,5.762)
axis=radians(35.739)
scale=.331
quay=.914
bank=-12.81
island=-104.11


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(u,v,z=0):
    return *move(*gate,axis,u*scale,v*scale),quay+z*scale


def street(x,d):
    u,v=move(0,0,-axis,x-gate[0],d-gate[1])
    return u/scale,v/scale


def draw(p,label,u=0,v=0,z=0,a=0):
    ob=p.draw(label,*site(u,v,z),axis+a)
    ob.scale=(scale,)*3
    return ob


def panel(p,x,y,z,w,L,h,m):
    p.block(x,y,z+h*.5,w,L,h,m)


def rail(p,x,y,z,X,Y,Z,r,m,n=5):
    p.tube((x,y,z),(X,Y,Z),r,m,n=n)


def pane(p,x,y,z,w,h,m):
    p.add([(x+u,y,z+v) for u,v in [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]],[(0,1,2,3)],m)


def oval(p,x,y,z,w,d,h,m,n=10):
    lathe(p,x,y,[(z+h*t,r*w) for t,r in [(-1,.137),(-.726,.671),
          (-.284,.965),(.347,.946),(.772,.631),(.976,.144)]],m,n,stretch=d/w)


def ease(t):
    s=min(1,max(0,t))
    return s*s*(3-2*s)


def bond(name,light,dark,w,h,stone=False,radius=None):
    m=city_bond(surface(name,light,.754,texture=(dark,(1.726,1.712,2.718),.018)),stone)
    nt=m.node_tree
    brick=next(n for n in nt.nodes if n.type=='TEX_BRICK')
    for k,v in [('Brick Width',w),('Row Height',h),('Mortar Size',.043*h)]:
        brick.inputs[k].default_value=v
    if radius:
        # A plane projection loses the bond on the diagonals of a round
        # tower. Wrap the courses by the arc length about its local origin.
        uv=brick.inputs['Vector'].links[0].from_node
        xy=uv.inputs['Z'] if uv.inputs['Z'].is_linked else uv.inputs['Y']
        split=xy.links[0].from_node
        def operation(op,source,gain):
            a=nt.nodes.new('ShaderNodeMath')
            a.operation=op
            nt.links.new(source,a.inputs[0])
            if isinstance(gain,(int,float)):
                a.inputs[1].default_value=gain
            else:
                nt.links.new(gain,a.inputs[1])
            return a.outputs[0]
        south=operation('MULTIPLY',split.outputs['Y'],-1)
        angle=operation('ARCTAN2',split.outputs['X'],south)
        nt.links.new(operation('MULTIPLY',angle,radius),uv.inputs['X'])
    return m


surface('Mortar','e4ccac',.761,texture=('ad937b',(.614,.813,2.636),.024))
surface('Embrasure','4a3527',.753,texture=('231e23',(.774,2.411,.629),.011))
surface('Dark oak','493026',.738,texture=('231b1d',(3.917,4.286,.244),.016))
surface('Oak heart','744636',.729,texture=('452c24',(2.743,3.173,.371),.017))
surface('Walnut','9a6246',.724,texture=('543128',(3.167,4.446,.233),.017))
surface('Pine','b17344',.744,texture=('7b4325',(3.741,3.616,.471),.019))
surface('Lift • frame','674331',.757,texture=('3c261f',(6.428,6.493,.713),.019))
surface('Lift • light','895333',.724,texture=('4b2f23',(5.782,6.634,.684),.017))
surface('Lift • knot','634333',.756,texture=('38241f',(5.272,6.686,.947),.019))
surface('Lift • planks','7d503b',.719,texture=('42291e',(5.886,6.763,.841),.021))
surface('Hemp','c3a16a',.719,texture=('806547',(1.741,2.136,3.782),.017))
surface('Wrought iron','474449',.392,.636,('1e2123',(.747,.826,.382),.009))
surface('Iron straps','424043',.482,.674,('171b1f',(1.376,.863,.828),.01))
surface('Leaf gold','ffd367',.321,.617,('c47e29',(.593,1.628,1.343),.011),glow=.239)
surface('Brass','d18d44',.421,.572,('884c23',(.947,1.713,.48),.01))
surface('Oxide','478573',.479,.471,('245047',(1.241,.847,1.133),.011))
surface('Old copper','96bca2',.459,.416,('426e61',(1.381,.736,1.683),.008))
surface('Sun dial','fff1c9',.678,texture=('dfc08b',(.661,.436,2.183),.017))
surface('Polish white','fff8e9',.746,texture=('e3ddde',(3.164,.683,.819),.012))
surface('Polish red','ef2342',.717,texture=('be1738',(2.917,.689,.781),.014))
surface('Lantern','ffdb8e',.347,glow=3.413)
surface('Warm glass','e59946',.337,.227,('894321',(1.61,.49,1.738),.01),glow=1.477)
surface('Gate glass','43332b',.341,.143,('27212a',(.867,1.912,1.713),.008),glow=.097)
surface('Red tile','d65b32',.716,texture=('9d3520',(2.867,.914,3.767),.02))
surface('Clay ridge','eb7341',.718,texture=('ba4727',(1.874,1.416,3.618),.014))
surface('Kiln red','ad3b27',.743,texture=('732518',(2.467,2.341,.716),.018))
surface('Clinker','823724',.731,texture=('492621',(3.641,1.247,2.818),.02))
surface('Cinnamon','ce6946',.744,texture=('8c3e2a',(2.781,1.931,2.846),.022))
bond('Hanse brick','cd6746','9d452d',.497,.223)
bond('Szeroka • brick','b45337','8c3827',.488,.216)
bond('Tower brick','d56442','9c402e',.492,.219,radius=4.884)
bond('Tower base','aa4934','793227',.491,.219,radius=5.141)
bond('Tower stone','a89482','766457',.976,.47,True,5.181)
bond('Stone blocks','baa186','897465',.938,.484,True)
bond('Sandstone','e2c395','b39b7e',.977,.474,True)
bond('Gate tiles','da5d30','a2341d',.334,.277)
bond('Orange tiles','ed7842','b44328',.313,.269)
bond('Ochre tiles','c65a2f','943823',.334,.257)
bond('Rust tiles','ac482e','742421',.329,.277)
bond('Blue slate','607793','394a63',.457,.28)

group('09  •  Brama Żuraw')
brickwork=Random(14823)
bases=(-9.071,9.071)
rad=4.917
openings=22


def bastion(r,z):
    front=[(r*sin(i*pi/openings),-r*cos(i*pi/openings),z)
           for i in range(-openings//2,openings//2+1)]
    return [(-r,5.18,z),*front,(r,5.18,z)]


def courses(p,z,Z,r,R,m):
    rings(p,[bastion(r,z),bastion(R,Z)],m)


def slit(p,x,y,z,w,h,lit):
    rise=w*.231
    arch(p,x,y,z-.023,w+.241,h+.184,rise+.072,'Embrasure',7)
    arch(p,x,y-.031,z,w,h,rise,'Warm glass' if lit else 'Gate glass',7)
    panel(p,x,y-.075,z-.137,w+.469,.296,.184,'Mortar')
    panel(p,x,y-.061,z,.052,.091,h,'Oak heart')
    panel(p,x,y-.054,z+.641*h,w,.068,.054,'Oak heart')
    for s in (-1,1):
        panel(p,x+s*(w+.221)*.5,y-.049,z-.064,.136,.17,h-rise+.073,'Clinker')
    archivolt(p,x,y-.149,z+h-rise,w*.5+.029,rise+.081,.163,.241,'Cinnamon',8)
    for j in range(9):
        a=j*pi/8
        A=x+(w*.5+.039)*cos(a)
        B=z+h-rise+(rise+.068)*sin(a)
        rail(p,A,y-.157,B,A+.183*cos(a),y-.157,B+.193*sin(a),.016,'Mortar',4)


for side,x in zip((-1,1),bases):
    p=city_parts()
    courses(p,-.211,1.071,5.147,5.144,'Tower stone')
    courses(p,1.061,1.467,5.143,5.014,'Tower base')
    courses(p,1.436,5.833,5.014,4.951,'Tower base')
    courses(p,5.817,6.119,4.978,4.943,'Cinnamon')
    courses(p,6.106,14.39,4.937,4.907,'Tower brick')
    courses(p,14.37,14.496,4.976,5.004,'Clinker')
    courses(p,14.493,14.716,5.021,5.061,'Tower brick')
    courses(p,14.712,15.031,5.061,5.076,'Cinnamon')
    courses(p,15.028,15.347,5.116,5.173,'Tower brick')
    courses(p,15.34,15.497,5.181,5.261,'Dark oak')
    draw(p,'Żuraw • rounded brick bastion',x)
    for j in range(-10,11):
        a=j*pi/openings
        if side*j< -6: continue
        p=city_parts()
        if j%3==0 and abs(j)<10:
            slit(p,0,-5.029,2.103,.69,1.41,(j+side)%4==2)
        else:
            panel(p,0,-5.015,3.361,.21,.054,.18,'Clinker')
        if j in (-8,-4,0,4,8):
            slit(p,0,-4.971,6.732,.644,1.674,(j-4*side)%12==0)
        elif j%2==0:
            pane(p,0,-4.957,7.273,.149,.73,'Embrasure')
        if j in (-9,-5,-1,3,7) and not (side<0 and j==-9):
            slit(p,0,-4.947,10.776,.733,2.11,(j+side)%4==2)
        for i in range(2):
            panel(p,(i-.5)*.359,-5.088,14.749,.136,.131,.267,
                  'Clinker' if (i+j)%4 else 'Mortar')
        for h in (5.351,9.626,13.67):
            if (j+side+round(h))%3==0:
                panel(p,0,-(5.043 if h<6 else 4.949),h,.183,.103,.18,'Embrasure')
        draw(p,'Żuraw • embrasures',x,0,0,a)
    p=city_parts()
    for j in range(4):
        for z in (2.116,6.817,10.981):
            if j%2: slit(p,1.178*j-1.741,0,z,.511,1.698,j==1 and z>10)
    draw(p,'Żuraw • return wall',x+side*4.977,2.617,0,side*pi/2)

# The sundial is mounted above the windows on the southern tower.
p=city_parts()
panel(p,0,0,0,2.374,.296,2.46,'Mortar')
pane(p,0,-.162,.117,2.136,2.221,'Sun dial')
for x in (-1.079,1.079):
    panel(p,x,-.184,.101,.037,.046,2.262,'Oak heart')
for z in (.13,2.347):
    panel(p,0,-.184,z,2.187,.046,.039,'Oak heart')
for j in range(-5,6):
    a=j*.228
    w=min(1.318,.883/max(abs(sin(a)),.01))
    rail(p,0,-.189,1.756,w*sin(a),-.189,1.756-w*cos(a),.018,'Oak heart',4)
    oval(p,w*sin(a)*1.074,-.204,1.756-w*1.061*cos(a),.041,.02,.071,'Oak heart',5)
rail(p,0,-.183,1.761,.214,-.98,1.132,.041,'Wrought iron')
rail(p,.214,-.98,1.132,.071,-.187,.914,.027,'Wrought iron')
a=-1.183
draw(p,'Żuraw • sundial',bases[0]+4.997*sin(a),-4.997*cos(a),11.582,a)

# Three roof planes turn the corner around each tower. The transverse
# roof of the lifting gear interrupts their common ridge.
p=city_parts()
for s,x in zip((-1,1),bases):
    A=(x-4.131*s,-5.448,15.411)
    top=(x,.041,22.413)
    corners=[A,(x+2.681*s,-5.383,15.411),(x+5.547*s,-2.361,15.411),
             (x+5.548*s,5.613,15.411),(x-5.127*s,5.611,15.411)]
    for i,(u,v) in enumerate(zip(corners,corners[1:])):
        r,q=u,v
        p.add([r,q,top],[(0,1,2) if s>0 else (2,1,0)],'Gate tiles' if i!=1 else 'Orange tiles')
        rail(p,*r,*q,.126,'Clay ridge')
        rail(p,*r,*top,.151,'Clay ridge',6)
        m=round(hypot(q[0]-r[0],q[1]-r[1])/.369)
        for j in range(1,m):
            t=j/m
            X=r[0]+(q[0]-r[0])*t
            Y=r[1]+(q[1]-r[1])*t
            rail(p,X,Y,15.491,x+.097*(X-x),.041+.097*(Y-.041),21.823,
                 .043,brickwork.choice(['Red tile','Red tile','Clay ridge']),4)
    rail(p,*corners[-1],*top,.137,'Clay ridge')
draw(p,'Żuraw • tiled tower roofs')

# The street is open under the crane. Its rear elevation terminates
# in a pointed arch and small Gothic blind arcades.
p=city_parts()
for s in (-1,1):
    panel(p,s*3.539,1.026,-.187,2.482,8.241,8.661,'Hanse brick')
    panel(p,s*3.493,1.021,.11,2.417,8.314,.697,'Stone blocks')
    panel(p,s*2.427,1.294,.27,.47,8.651,3.386,'Clinker')
    points=[(2.266*s,3.347),(2.133*s,3.941),(1.747*s,4.761),(.931*s,5.718),
            (0,6.348),(0,7.837),(2.376*s,7.837)]
    polygon(p,points if s<0 else list(reversed(points)),-3.164,8.283,'Hanse brick')
    for a,b in zip(points[:4],points[1:5]):
        rail(p,a[0],-3.243,a[1],b[0],-3.243,b[1],.168,'Cinnamon')
        rail(p,a[0],5.223,a[1],b[0],5.223,b[1],.184,'Clinker')
panel(p,0,1.119,7.76,8.716,8.158,7.92,'Szeroka • brick')
for k in range(-4,5):
    x=k*2.938
    y=5.261
    wall=8.211 if k==0 else 2.636
    spring=12.914
    pane(p,x,y,wall,1.964,spring-wall,'Mortar')
    polygon(p,[(x-.986,spring),(x+.986,spring),(x,spring+1.287)],y,.076,'Mortar')
    for s in (-1,1):
        panel(p,x+s*1.121,y,wall,.147,.344,spring-wall,'Clinker')
        rail(p,x+s*1.121,y,spring,x,y,spring+1.431,.116,'Cinnamon')
    for z in (3.211,7.873,11.427):
        if z>wall: pane(p,x,y+.087,z,.857,1.642,'Gate glass')
draw(p,'Brama Szeroka • street passage')

group('10  •  The hoist')
grain=Random(17314)
planks=['Lift • light','Lift • planks','Oak heart','Lift • knot','Lift • planks']


def cladding(p,x,y,z,w,h,n,return_wall=False,sign=1):
    step=w/n
    for j in range(n):
        u=(j+.5)*step-w*.5
        H=h+grain.uniform(-.043,.064)
        m=grain.choice(planks)
        if return_wall:
            panel(p,x,y+u,z,.147,step-.024,H,m)
            panel(p,x+.061*sign,y+u-step*.5,z,.104,.053,H,'Lift • frame')
        else:
            panel(p,x+u,y,z,step-.024,.148,H,m)
            panel(p,x+u-step*.5,y-.086,z,.046,.094,H,'Lift • frame')


def pulley(p,x,y,z,r):
    for s in (-1,1):
        rail(p,x+s*.611*r,y,z,x+s*.481*r,y,z,1.086*r,'Dark oak',10)
    rail(p,x-.497*r,y,z,x+.497*r,y,z,r,'Pine',10)
    for s in (-1,1):
        rail(p,x+s*.793*r,y,z,x+s*.311*r,y,z,.259*r,'Wrought iron',7)


p=city_parts()
for s in (-1,1):
    x=3.371*s
    frieze(p,x,-7.616,[(-.149,1.183,1.272),(.432,1.036,1.164),
                       (.588,1.136,1.253)],'Stone blocks')
    panel(p,x,-7.616,.551,.713,.737,6.917,'Dark oak')
    panel(p,x,-7.993,.711,.517,.077,6.114,'Lift • light')
    for z in (.669,1.137,4.414,5.116):
        panel(p,x,-7.616,z,.747,.786,.119,'Wrought iron')
        for t in (-1,1):
            rail(p,x+s*.141,-8.036,z+.076,x+s*.141,-7.981,z+.076,.046,'Brass')
    for h,X,Y in [(4.61,s*1.613,-7.617),(4.437,s*4.187,-7.614),
                  (3.347,x,-9.683),(3.558,x,-4.516)]:
        rail(p,x,-7.616,h,X,Y,6.517,.317,'Oak heart',4)
    panel(p,x,-6.211,6.349,.941,6.941,.579,'Dark oak')
panel(p,0,-7.646,6.177,8.817,.817,.511,'Dark oak')
for j in range(17):
    panel(p,(j-8)*.476,-6.151,6.72,.447,5.681,.231,grain.choice(planks))
panel(p,0,-5.706,6.914,8.871,5.947,14.715,'Lift • frame')
panel(p,0,-1.741,15.114,9.322,13.917,9.222,'Lift • frame')
for s in (-1,1):
    cladding(p,s*4.444,-5.842,6.77,5.577,8.747,15,True,s)
    cladding(p,s*4.687,-1.941,15.217,13.481,9.118,35,True,s)
    rail(p,s*4.537,-8.832,6.384,s*4.537,-8.832,23.917,.213,'Dark oak')
    rail(p,s*4.326,-9.051,7.19,s*4.326,-9.051,23.468,.163,'Walnut')
    # Sloping skirt protects the two supports and the lower opening.
    p.add([(s*2.713,-10.216,9.884),(s*4.861,-10.217,7.133),
           (s*4.876,-3.238,7.133),(s*2.723,-3.238,9.884)],
          [(0,1,2,3) if s>0 else (3,2,1,0)],'Gate tiles')
    rail(p,s*4.866,-10.251,7.126,s*4.866,-3.211,7.137,.163,'Clay ridge')
    rail(p,s*2.72,-10.233,9.88,s*4.883,-10.242,7.141,.162,'Clay ridge')
    for j in range(19):
        y=-10.134+j*.36
        rail(p,s*2.738,y,9.911,s*4.887,y,7.18,.044,'Red tile',4)
    polygon(p,[(s*2.753,6.891),(s*4.791,6.891),(s*2.753,9.781)],
            -10.083,1.591,'Lift • frame')
cladding(p,0,-8.744,6.928,8.931,16.949,23)
cladding(p,0,-9.991,6.849,5.422,16.715,14)
for s in (-1,1):
    cladding(p,s*2.672,-9.433,6.879,1.174,16.688,4,True,s)
    panel(p,s*2.62,-10.096,6.871,.233,.327,16.843,'Dark oak')
    panel(p,s*2.375,-10.194,7.111,.111,.137,16.711,'Walnut')
    for z in (6.872,11.471,15.83,20.317,23.071):
        panel(p,s*2.437,-10.267,z,.823,.094,.091,'Wrought iron')
        panel(p,s*2.681,-9.458,z,.193,1.481,.117,'Wrought iron')
for j,z in enumerate((7.138,11.754,16.127,20.643)):
    h=2.841 if j else 3.387
    pane(p,0,-10.173,z,2.438,h,'Embrasure')
    pane(p,0,-10.214,z+.077,2.182,h-.237,'Gate glass')
    for s in (-1,1):
        panel(p,s*1.166,-10.233,z,.187,.241,h,'Dark oak')
        panel(p,s*.871,-10.267,z+.127,.071,.237,h-.321,'Lift • light')
    panel(p,0,-10.347,z-.119,2.712,.643,.164,'Oak heart')
    panel(p,0,-10.249,z+h-.123,2.671,.481,.221,'Walnut')
    if j>0:
        panel(p,0,-10.261,z+.313,.107,.137,h-.411,'Wrought iron')
        panel(p,0,-10.287,z+.457*h,2.211,.163,.113,'Lift • frame')
    else:
        pulley(p,0,-10.572,9.351,.619)
        for s in (-1,1):
            rail(p,s*.513,-10.544,9.493,s*.513,-9.961,10.624,.103,'Iron straps')
for s in (-1,1):
    # A second pair of projecting timbers carries the upper pulley.
    for x in (.814,2.693,4.114):
        rail(p,s*x,-8.934,19.978,s*x,-13.307,23.624,.273,'Dark oak',4)
        rail(p,s*x,-8.739,23.237,s*x,-14.637,23.237,.331,'Oak heart',4)
    for j in range(10):
        x=s*(.61+j*.382)
        panel(p,x,-12.032,23.551,.36,4.981,.139,grain.choice(planks))
    panel(p,s*3.142,-13.834,23.31,2.019,1.418,.517,'Lift • frame')
    cladding(p,s*4.541,-11.513,23.461,5.211,1.236,13,True,s)
    panel(p,s*4.223,-14.248,23.611,.323,.447,1.532,'Dark oak')
    rail(p,s*4.251,-10.477,22.717,s*4.251,-13.867,23.614,.119,'Lift • light',4)
pulley(p,0,-14.343,23.387,.586)
rail(p,0,-14.939,23.571,0,-14.911,21.73,.059,'Hemp')
for j in range(8):
    a=j*.48
    b=(j+1)*.48
    rail(p,.214*sin(a),-14.911,21.514+.214*cos(a),
         .214*sin(b),-14.911,21.514+.214*cos(b),.061,'Wrought iron')
draw(p,'Żuraw • timber lift and braces')

p=city_parts()
panel(p,0,-4.873,23.641,8.991,18.916,1.187,'Lift • frame')
polygon(p,[(-4.761,24.094),(4.761,24.094),(2.971,27.388),(-2.971,27.388)],
        -14.463,.983,'Lift • frame')
for j in range(23):
    x=(j-11)*.381
    H=min(27.376,24.131+(4.63-abs(x))*1.257)
    panel(p,x,-14.497,23.836,.37,.197,H-23.846,grain.choice(planks))
pane(p,0,-14.658,24.179,2.13,2.783,'Embrasure')
for s in (-1,1):
    panel(p,s*1.128,-14.712,24.213,.153,.229,2.947,'Oak heart')
    panel(p,s*1.872,-14.711,24.69,1.077,.217,2.114,'Walnut')
    for z in (24.978,26.397):
        panel(p,s*1.683,-14.849,z,1.437,.076,.101,'Wrought iron')
panel(p,0,-14.877,24.116,2.73,.667,.184,'Lift • light')
panel(p,0,-14.814,26.933,2.541,.427,.173,'Pine')
for s in (-1,1):
    A=(s*5.311,-15.146,24.084)
    B=(s*5.311,5.714,24.084)
    C=(0,2.686,30.271)
    D=(0,-12.384,30.271)
    E=(s*2.691,-15.149,27.153)
    p.add([A,B,C,D,E],[(0,1,2,3,4) if s>0 else (4,3,2,1,0)],'Gate tiles')
    rail(p,*A,*B,.171,'Dark oak')
    rail(p,*A,*E,.181,'Clay ridge')
    rail(p,*E,*D,.194,'Clay ridge')
    rail(p,*B,*C,.173,'Clay ridge')
    for j in range(56):
        y=-15.064+.372*j
        y2=min(2.686,max(-12.384,y))
        x2=0 if y>=-12.384 else 2.691*(-12.384-y)/2.765
        if y>2.686: x2=5.311*(y-2.686)/(5.714-2.686)
        if x2>5.037: continue
        z2=30.342-x2*1.165
        rail(p,s*5.311,y,24.148,s*x2,y,z2,.056,
             grain.choice(['Red tile','Red tile','Clay ridge']),5)
p.add([(-2.691,-15.149,27.153),(2.691,-15.149,27.153),D],[(0,1,2)],'Orange tiles')
p.add([(-5.311,5.714,24.084),(5.311,5.714,24.084),C],[(0,2,1)],'Gate tiles')
rail(p,-2.692,-15.187,27.147,2.692,-15.187,27.147,.161,'Clay ridge')
rail(p,0,-12.472,30.311,0,2.797,30.311,.213,'Clay ridge',8)
draw(p,'Żuraw • clipped tile roof')

# A copper crane with a tiny red crown, turning on a brass pivot.
p=city_parts()
lathe(p,0,0,[(30.243,.147),(30.761,.181),(30.879,.088),(31.294,.086)],'Brass',8)
oval(p,0,0,30.938,.197,.197,.197,'Leaf gold',7)
for s in (-1,1):
    rail(p,s*.107,0,31.163,s*.216,0,31.761,.034,'Brass')
oval(p,.042,0,31.87,.691,.217,.267,'Oxide')
for s in (-1,1):
    polygon(p,[(.539,31.896),(-.218,32.197),(-.983,32.118),(-.772,31.836),
               (-.923,31.741),(-.151,31.711)],s*.124,.047,'Old copper')
rail(p,.541,0,31.886,.769,0,32.151,.081,'Oxide')
rail(p,.769,0,32.151,.694,0,32.619,.073,'Oxide')
oval(p,.772,0,32.652,.174,.116,.123,'Oxide')
oval(p,.681,0,32.741,.113,.078,.067,'Polish red',7)
p.tube((.893,0,32.664),(1.391,0,32.678),.071,'Brass',.011,n=6)
draw(p,'Żuraw • crane vane',0,-10.411,0,-.337)

group('11  •  Motława')
surface('Quay paving','d6c8b6',.728,texture=('96887a',(3.671,2.173,.631),.017))
surface('Towpath paving','c2b2a1',.741,texture=('8e7c72',(4.417,3.627,.813),.018))
bond('River stone','ad9a89','746455',1.741,.761,True)
bond('Granite coping','c8b9a3','97887b',1.147,.471,True)
nt=material('Fjord').node_tree
nt.nodes['Bump'].inputs['Distance'].default_value=.022
water_shader=nt.nodes['Principled BSDF']
water_shader.inputs['Roughness'].default_value=.097
ramp=water_shader.inputs['Base Color'].links[0].from_node.color_ramp
ramp.elements[0].color=color('153447')
ramp.elements[1].color=color('426777')


def bank_top(x,v):
    return gate[1]+((x-gate[0])*sin(axis)+v*scale)/cos(axis)


def pavement(i,j):
    x=(i-109)*.589
    start=bank_top(x,bank)
    return xyz(x,start+j/76*(bank_top(x,30.417)-start),quay)


def embankment(i,j):
    x=(i-107)*.561
    start=bank_top(x,island)
    return xyz(x,start+j/192*(-149-start),quay)


def waves(i,j):
    u=(j-447)*.481
    v=bank+2.847-i*.367
    x,d,_=site(u,v)
    phase=.817*sin(.862*x+.437*d)+.492*cos(.671*x-1.437*d)
    h=.011*cos(.497*x+2.227*d+phase)+.007*sin(1.13*x-2.97*d+1.13*phase)
    h+=.004*sin(2.773*x+5.766*d+.717*sin(1.211*x))+.002*sin(9.3*d-2.11*x)
    return xyz(x,d,h)


grid_mesh('Bank',218,76,pavement,'Quay paving')
grid_mesh('Towpath',214,192,lambda i,j:embankment(214-i,j),'Towpath paving')
grid_mesh('Motława • ripples',260,817,waves,'Fjord')
for s,v in ((1,bank),(-1,island)):
    p=city_parts()
    panel(p,0,v+.542*s,-4.411,416,1.273,4.382,'River stone')
    panel(p,0,v+.073*s,-.561,416,.881,.577,'Granite coping')
    panel(p,0,v-.073*s,-2.871,416,.463,.338,'Stone blocks')
    draw(p,'Motława • embankment',-21)

group('12  •  A Baltic galleon')
surface('Pitch','292734',.418,.278,('131322',(.471,5.811,3.371),.016))
surface('Elm planking','673122',.617,texture=('381c1b',(.637,4.278,4.117),.019))
surface('Galley red','b72f28',.433,.171,('6b201f',(.631,3.941,4.381),.017))
surface('Oiled teak','b6662f',.474,.151,('68371d',(.826,3.741,4.672),.016))
surface('Transom blue','29516a',.414,.217,('132234',(.613,.667,1.173),.009))
surface('Gunwale gold','f7b343',.383,.413,('b16a22',(.714,3.217,3.221),.011),glow=.136)
surface('Gunport','231b1b',.573,texture=('131019',(2.119,3.817,1.167),.008))
surface('Cabin gold','ffb349',.317,.184,('c86723',(3.672,4.441,1.773),.008),glow=1.918)
surface('Marline','574330',.747,texture=('30231a',(1.229,.412,4.716),.007))
surface('Furled linen','efd49d',.747,texture=('bc8e5c',(2.278,5.926,.661),.021))
ship=site(-41.024,-20.585)[:2]
course=radians(29.263)
keel=.191


def aboard(x,y,z):
    return *move(*ship,course,x*keel,y*keel),z*keel


def outfit(p,label,x=0,y=0,z=0,a=0):
    ob=p.draw(label,*aboard(x,y,z),course+a)
    ob.scale=(keel,)*3
    return ob


# Each transverse section flares at the waterline, pinches in again at
# the rail, then meets the rising foredeck or the high stern gallery.
frames=[(-17.63,3.362,4.516),(-16.46,3.784,4.243),(-14.24,4.121,3.967),
        (-11.261,4.357,3.796),(-7.13,4.416,3.487),(-3.413,4.431,3.239),
        (.833,4.414,3.163),(4.451,4.351,3.218),(8.617,4.127,3.572),
        (11.722,3.672,3.881),(14.123,2.841,4.133),(15.886,1.718,4.481),
        (16.813,.207,4.963)]
coats=[(-2.107,.783,.317,'Elm planking'),(-.633,.857,.781,'Pitch'),
       (.147,.913,.954,'Galley red'),(.249,.931,.963,'Gunwale gold'),
       (.851,.946,.996,'Pitch'),(.922,.954,1.007,'Gunwale gold'),
       (1.391,.963,1.012,'Elm planking'),(2.437,.983,1,'Oiled teak'),
       (2.547,.986,1.011,'Gunwale gold'),(2.871,.99,.988,'Pitch'),
       (3.071,.996,.983,'Galley red'),(3.191,1,.979,'Gunwale gold')]


def hull(i,s,j):
    x,b,H=frames[i]
    h,k,r,_=coats[j]
    z=h+(H-3.191)*min(1,max(0,h/3.191))**1.37
    return x*k,b*r*s,z


def interpolate(x):
    for i,(u,w,h) in enumerate(frames[:-1]):
        X,W,H=frames[i+1]
        if u<=x<=X:
            t=(x-u)/(X-u)
            return w+(W-w)*t,h+(H-h)*t
    return frames[-1][1:]


p=city_parts()
for s in (-1,1):
    for i in range(len(frames)-1):
        for j in range(len(coats)-1):
            a=hull(i,s,j)
            b=hull(i+1,s,j)
            c=hull(i+1,s,j+1)
            d=hull(i,s,j+1)
            p.add([a,b,c,d],[(0,1,2,3) if s<0 else (3,2,1,0)],coats[j+1][3])
            if j in (3,5,8,10):
                rail(p,*a,*b,.057,'Gunwale gold' if j!=5 else 'Pitch',4)
        a=hull(i,s,-1)
        b=hull(i+1,s,-1)
        rail(p,*a,*b,.137,'Gunwale gold')
        for k in range(5):
            A,B,Z=[a[q]+(b[q]-a[q])*k/5 for q in range(3)]
            p.vertical(A,B,Z,Z+.613,.054,'Brass',n=4)
        rail(p,a[0],a[1],a[2]+.59,b[0],b[1],b[2]+.59,.087,'Walnut')
        rail(p,a[0],a[1],a[2]+.661,b[0],b[1],b[2]+.661,.061,'Gunwale gold')
    for j in range(12):
        x=-13.418+j*2.184
        w,h=interpolate(x)
        z=1.739+.43*(h-3.183)
        panel(p,x,w*s,z-.414,.983,.397,.914,'Brass')
        panel(p,x,(w+.145)*s,z-.334,.796,.316,.723,'Gunport')
        rail(p,x,w*s,z,x,s*(w+.494),z,.166,'Iron straps',8)
        rail(p,x,(w+.464)*s,z,x,s*(w+.561),z,.189,'Pitch',8)
        panel(p,x,(w+.326)*s,z+.522,1.118,.576,.097,'Galley red')
for i in range(len(frames)-1):
    p.add([hull(j,s,-1) for j in (i,i+1) for s in (-1,1)],[(0,2,3,1)],'Oiled teak')
    p.add([hull(j,s,0) for j in (i,i+1) for s in (-1,1)],[(0,1,3,2)],'Pitch')
    for k in range(-4,5):
        x,b,h=frames[i]
        X,B,H=frames[i+1]
        rail(p,x,k*b/5,h+.019,X,k*B/5,H+.019,.022,'Walnut',4)
for i in (0,len(frames)-1):
    for j in range(len(coats)-1):
        p.add([hull(i,s,k) for k in (j,j+1) for s in (-1,1)],
              [(0,2,3,1) if i==0 else (0,1,3,2)],coats[j+1][3])
outfit(p,'Galeon • planked hull')

# The raised poop has a glazed transom, a narrow gallery and a second
# cornice returning along both quarters.
p=city_parts()
panel(p,-13.378,0,3.564,9.166,7.36,2.657,'Pitch')
for h,w,L,t,m in [(4.213,9.473,7.647,.268,'Gunwale gold'),
                   (4.437,9.647,7.671,.316,'Galley red'),
                   (6.283,9.816,7.917,.213,'Gunwale gold'),
                   (6.46,9.681,7.843,.471,'Transom blue'),
                   (6.874,9.916,8.061,.117,'Gunwale gold'),
                   (6.983,9.664,7.931,.168,'Oiled teak')]:
    panel(p,-13.414,0,h,w,L,t,m)
panel(p,-15.871,0,7.086,4.711,7.341,1.02,'Galley red')
panel(p,-15.917,0,8.027,4.971,7.691,.171,'Gunwale gold')
for j in range(7):
    u=(j-3)*.991
    panel(p,-18.134,u,4.761,.213,.863,1.473,'Walnut')
    panel(p,-18.274,u,4.849,.131,.676,1.279,'Cabin gold')
    for z in (5.24,5.691):
        panel(p,-18.379,u,z,.066,.68,.077,'Brass')
    panel(p,-18.379,u,4.874,.066,.066,1.261,'Walnut')
for j in range(13):
    y=(j-6)*.607
    p.vertical(-18.911,y,4.447,5.311,.061,'Brass',n=5)
panel(p,-18.876,0,4.312,1.344,7.818,.174,'Oiled teak')
panel(p,-18.921,0,5.214,.214,7.718,.131,'Gunwale gold')
for s in (-1,1):
    for j in range(8):
        x=-17.313+j*1.113
        panel(p,x,s*3.742,4.694,.799,.217,1.528,'Walnut')
        panel(p,x,s*3.873,4.817,.644,.117,1.281,'Cabin gold')
        panel(p,x,s*3.961,5.361,.712,.093,.087,'Brass')
        panel(p,x,s*3.994,4.793,.061,.041,1.289,'Brass')
        panel(p,x,s*3.974,6.471,.311,.092,.286,'Leaf gold')
    for j in range(4):
        x=-17.644+j*1.116
        panel(p,x,3.676*s,7.223,.867,.184,.654,'Transom blue')
        oval(p,x,3.787*s,7.484,.214,.146,.211,'Leaf gold',6)
    for j in range(14):
        x=-18.237+j*.684
        h=8.164 if j<7 else 7.079
        p.vertical(x,s*3.673,h,h+.618,.059,'Brass',n=4)
    for X,U,h in [(-18.236,-13.594,8.783),(-13.594,-8.963,7.666)]:
        rail(p,X,s*3.665,h,U,s*3.665,h,.094,'Gunwale gold')
    rail(p,-13.594,s*3.665,8.781,-13.594,s*3.665,7.699,.106,'Brass')
    for y,H in [(s*3.293,9.374),(s*2.887,9.218)]:
        x=-18.231 if H>9.32 else -13.817
        p.vertical(x,y,8.077,H,.089,'Brass',n=5)
        lathe(p,x,y,[(H-.686,.163),(H-.164,.263),(H-.073,.224)],'Lantern',6)
        lathe(p,x,y,[(H-.141,.292),(H+.099,.081)],'Brass',6)
    # Open stairways, one on each side of the quarterdeck.
    for i in range(9):
        panel(p,-5.847-i*.336,s*2.384,3.617+i*.357,1.14,.971,.157,'Pine')
    rail(p,-5.417,s*2.881,4.627,-8.941,s*2.881,7.762,.087,'Brass')
    rail(p,-5.417,s*2.881,3.426,-8.941,s*2.881,6.761,.137,'Oak heart')
    for i in range(4):
        p.vertical(-5.617-i*1.04,s*2.883,3.617+i,4.841+i,.066,'Brass',n=5)

# A small cabin and the benches of the passenger deck.
panel(p,-9.174,0,7.036,2.479,3.716,1.811,'Pitch')
for s in (-1,1):
    for j in (-1,0,1):
        panel(p,-9.173+j*.723,1.871*s,7.611,.571,.083,.994,'Gate glass')
    rail(p,-10.478,1.899*s,7.574,-7.931,1.899*s,7.574,.066,'Gunwale gold')
panel(p,-9.217,0,8.831,2.913,4.121,.214,'Oiled teak')
for j in range(9):
    x=-5.371+j*1.826
    w,h=interpolate(x)
    for s in (-1,1):
        panel(p,x,s*2.176,h,.536,2.292,.441,'Oiled teak')
        panel(p,x-.247,s*2.176,h+.431,.094,2.313,.422,'Galley red')
        panel(p,x-.227,s*2.176,h+.793,.137,2.347,.063,'Pine')

# Curving head rails flank the carved lion below the bowsprit.
for s in (-1,1):
    for j in range(3):
        rail(p,12.413,s*3.34,3.116+j*.473,16.842,s*.786,3.276+j*.477,
             .117,'Gunwale gold')
        rail(p,16.842,s*.786,3.276+j*.477,18.914,s*.456,4.617+j*.463,
             .103,'Gunwale gold')
    rail(p,17.741,.183*s,4.916,18.314,.516*s,4.131,.166,'Leaf gold')
    rail(p,18.314,.516*s,4.131,18.916,.477*s,4.517,.137,'Leaf gold')
oval(p,18.147,0,4.761,1.122,.531,.463,'Leaf gold')
oval(p,18.793,0,5.214,.446,.473,.487,'Brass')
oval(p,19.187,0,5.247,.328,.339,.371,'Leaf gold')
p.tube((13.132,0,4.263),(25.917,0,9.118),.271,'Oak heart',.104,n=7)
for i in range(5):
    k=.387+i*.124
    x=13.132+12.785*k
    h=4.263+4.855*k
    rail(p,x,0,h,x+.173,0,h+.066,.268-.126*k,'Gunwale gold',6)
outfit(p,'Galeon • passenger deck and quarter galleries')

group('13  •  Standing and running rigging')
p=city_parts()


def cord(p,A,B,r=.04,m='Marline'):
    rail(p,*A,*B,r,m,4)


def spar(x,h,L,a,top):
    # Canvas is gathered in shallow scallops beneath the yard.
    def point(t,z=0):
        return x+.326+sin(a)*L*t,cos(a)*L*t,h+.197*t+z
    p.tube(point(-.5),point(.5),.126,'Oak heart',n=6)
    for s in (-1,1):
        cord(p,point(s*.49),point(s*.388),.137,'Gunwale gold')
        cord(p,(x,0,top),point(s*.443))
        cord(p,point(s*.44),(-.87+x,s*3.773,4.83),.032,'Hemp')
    for j in range(22):
        a0=(j/22-.5)*.84
        b0=a0+.84/22
        A=point(a0,-.173-.131*sin(j*pi*.25)**2)
        B=point(b0,-.173-.131*sin((j+1)*pi*.25)**2)
        p.tube(A,B,.197 if j%4 else .104,'Furled linen',.119 if j%4==3 else .209,n=6)
        if j%4==0:
            p.tube(point(a0,-.141),point(a0+.007,-.141),.228,'Hemp',n=5)


def shrouds(x,h,deck_x,extent,k):
    for s in (-1,1):
        def ratline(u,t):
            X=deck_x+u*extent
            w,H=interpolate(X)
            z=H+.431 if k!=0 else 7.277
            y=s*(w+.161) if k!=0 else s*3.713
            return X*(1-t)+(x+u*.871)*t,y*(1-t)+s*.813*t,z*(1-t)+h*t
        for i in range(5):
            coord=i*.25-.5
            cord(p,ratline(coord,0),ratline(coord,1),.046)
            X,Y,Z=ratline(coord,0)
            p.vertical(X,Y,Z-.711,Z+.251,.107,'Gunwale gold',n=5)
        for i in range(16):
            t=i/17
            cord(p,ratline(-.5,t),ratline(.5,t),.031)
        cord(p,(x,s*.089,h+5.269),ratline(.41,1))


rig=[(-12.571,20.316,14.191),(-2.314,30.483,18.761),(8.743,24.436,16.187)]
for k,(x,H,h) in enumerate(rig):
    p.vertical(x,0,3.419,H,.3,'Oiled teak',.083,n=9)
    p.vertical(x,0,4.06,h-.27,.337,'Pitch',.237,n=7)
    for j in range(8):
        z=5.837+j*(H-6.311)/8
        r=.368-.042*j if z<h else .211-.013*(j-4)
        p.vertical(x,0,z,z+.213,r,'Gunwale gold',n=7)
    lathe(p,x,0,[(h-1.617,.311),(h-.223,1.314),(h+.278,1.312),
                 (h+.347,1.434)],'Oiled teak',12)
    for z in (h-.267,h+.264,h+.773):
        p.vertical(x,0,z,z+.108,1.471,'Gunwale gold',n=12)
    for i in range(12):
        a=i*pi/6
        p.vertical(x+1.329*cos(a),1.329*sin(a),h+.327,h+.813,.052,'Brass',n=4)
    shrouds(x,h+.29,x-1.537,4.421 if k==1 else 3.431,k)
    if k:
        spar(x,h-3.213,12.337 if k==1 else 10.734,.071,h+.383)
        spar(x,H-4.873,8.437 if k==1 else 6.821,.123,H-.873)
    else:
        p.tube((x-6.731,0,16.81),(x+2.618,0,11.194),.172,'Oak heart',n=6)
        cord(p,(x-5.361,0,15.77),(x+1.814,0,11.432),.192,'Furled linen')
        cord(p,(x-6.731,0,16.81),(x,0,H-.877))
        cord(p,(x-6.731,0,16.81),(x-5.47,-2.337,8.611))
    oval(p,x,0,H,.141,.141,.193,'Leaf gold',6)
    if k==1:
        tricolour('Galeon • national flag',*aboard(x,0,H-.047),4.311*keel,
                  ['Polish white','Polish red'],course+pi-.081)
    if k:
        X,Z,B=rig[k-1]
        for t in (0,1):
            cord(p,(X,0,Z-1.341-t*2.9),(x,0,h+.351-t*1.247),.047)
        for s in (-1,1):
            cord(p,(X+.137,s*.328,B+.417),(x-.637,s*3.632,4.171))
for j in range(3):
    cord(p,(8.743,0,23.471-j*3.471),(25.877-j*2.451,0,8.991-j*.911),.043)
for s in (-1,1):
    cord(p,(25.786,0,9.123),(14.392,2.716*s,3.913))
    cord(p,(25.776,0,9.133),(17.331,0,2.447),.053)
    cord(p,(-2.311,0,27.118),(-16.117,s*3.632,8.717),.047)
rail(p,-17.721,0,7.916,-19.41,0,13.171,.117,'Pine')
tricolour('Galeon • ensign',*aboard(-19.414,0,13.166),3.743*keel,
          ['Polish white','Polish red'],course+pi-.263)
outfit(p,'Galeon • yards and rigging')
lamp('Galeon • stern',xyz(*aboard(-15.471,-6.871,5.641)),8.4,.744,'ff9b52')
lamp('Galeon • foredeck',xyz(*aboard(9.011,-2.118,5.166)),4.6,.537,'ffa85c')
lamp('Galeon • gilding',xyz(*aboard(-2.621,-9.541,3.637)),7,.891,
     'ffc471',xyz(*aboard(1.419,-3.913,1.271)))

group('14  •  Długie Pobrzeże')
plaster=[('Gingerbread','e78d63','b36349'),('Custard','efc66d','c48e3a'),
         ('Sea glass','80b7b1','4c7f7c'),('Pale ochre','f2c678','b08248'),
         ('Crème','feeccc','d5b698'),('Limestone','efe8d3','b8b1a6'),
         ('Moss green','bac498','808853'),('Blue wash','97b6cd','67869c'),
         ('Terra','cb6041','984330'),('Salmon','f79880','b66254'),
         ('Rose madder','cc514c','983635'),('Apricot','efac76','bf754e')]
for m,a,b in plaster:
    surface(m,a,.728,texture=(b,(1.74,1.642,1.983),.018))
surface('Fretwork','fcf5e6',.747,texture=('dcccb3',(1.811,.861,2.731),.014))
surface('Carved stone','e2caa8',.763,texture=('b59b79',(1.719,.832,2.139),.021))
surface('Blue shutters','427581',.617,texture=('274852',(.617,.642,3.173),.017))
surface('Green shutters','426751',.654,texture=('1f3936',(.711,1.387,3.486),.014))
surface('Casement','efebd8',.68,texture=('c0b396',(.631,.924,2.178),.012))
surface('Dove grey','707a88',.47,.373,('464e58',(.811,1.47,.817),.01))
surface('Gallery glass','3e5d6d',.281,.362,('1d303c',(.781,3.611,.517),.009))
surface('Museum glass','8badaa',.297,.376,('455e69',(.697,1.742,1.228),.011))
surface('Reflection','9a704b',.343,.23,('312836',(1.337,2.816,3.474),.01),glow=.267)
surface('Red cloth','bc4432',.766,texture=('8b241f',(1.712,.657,2.417),.023))
surface('Linen','f3e4c3',.717,texture=('d1b997',(1.172,.886,2.843),.019))
surface('Maritime blue','1e5369',.636,texture=('14273e',(.776,1.713,.672),.013))
walls=[m for m,a,b in plaster]+['Hanse brick','Szeroka • brick','Hanse brick']
tiles=['Orange tiles','Gate tiles','Ochre tiles','Rust tiles','Gate tiles','Blue slate']
glazing=['Reflection','Gate glass','smoke','cool','smoke','amber','curtain','cool']
bars=['Dark oak','Casement','Casement','Carved stone']
homes=Random(6154)
lights=[]
boxes=[]


def window(p,x,y,z,w,h,glass,mat,trim,full):
    pane(p,x,y-.033,z-.083,w+.317,h+.217,trim)
    pane(p,x,y-.077,z,w,h,glass)
    panel(p,x,y-.103,z-.141,w+.517,.277,.144,trim)
    if not full: return
    panel(p,x,y-.116,z,.067,.093,h,mat)
    panel(p,x,y-.123,z+h*.641,w,.093,.079,mat)
    for s in (-1,1):
        panel(p,x+s*w*.491,y-.117,z,.079,.093,h,mat)
        panel(p,x,y-.119,z+h*(.5+.491*s),w,.094,.087,mat)


def shell(p,x,y,w,h,n):
    for j in range(n):
        u=x+w*(j/n-.5)
        v=u+w/n
        p.add([(u,y,h),(v,y,h),(v,y-1.461,h-.491),(u,y-1.461,h-.491),
               (u,y-1.461,h-.753),(v,y-1.461,h-.753)],
              [(0,3,2,1),(3,4,5,2)],'Linen' if j%2 else 'Red cloth')


def crest(p,x,y,z,w,h,m,trim,kind):
    if kind==0:
        profile=[(1,.041),(.839,.041),(.839,.206),(.691,.206),(.691,.387),
                 (.529,.387),(.529,.591),(.353,.591),(.353,.772),(.18,.772),(.18,1)]
    elif kind==1:
        profile=[(1,.037),(.841,.093),(.723,.189),(.622,.332),(.59,.467),
                 (.557,.614),(.472,.697),(.301,.726),(.264,.889),(.156,.978),(0,1)]
    elif kind==2:
        profile=[(1,.091),(.937,.146),(.797,.147),(.761,.327),(.587,.361),
                 (.487,.486),(.473,.723),(.361,.751),(.233,.762),(.213,.903),(0,1)]
    else:
        profile=[(1,.037),(.174,.883),(0,1)]
    pts=[(x-.5*w,z-.776),(x+.5*w,z-.776)]
    pts.extend((x+w*.5*u,z+v*h) for u,v in profile)
    pts.extend((x-w*.5*u,z+v*h) for u,v in reversed(profile) if u)
    polygon(p,pts,y,.34,m)
    for s in (-1,1):
        for a,b in zip(profile,profile[1:]):
            rail(p,x+s*w*.5*a[0],y-.094,z+a[1]*h,
                 x+s*w*.5*b[0],y-.094,z+b[1]*h,.119,trim,4)
        if kind==0:
            for u,v in profile[2::4]:
                panel(p,x+s*w*.49*u,y-.031,z+v*h,.267,.403,.556,trim)
        if kind in (1,2):
            for u,v in ((.728,.192),(.42,.69)):
                X,Z=x+w*.5*s*u,z+h*v
                rail(p,X,y-.143,Z,X,y-.198,Z,.341,trim,8)
                rail(p,X,y-.19,Z,X,y-.233,Z,.171,'Carved stone',7)
    if kind==0:
        panel(p,x,y,z+h-.116,w*.207,.584,.231,trim)
    for s in (-1,1):
        window(p,x+w*.139*s,y,z+.497,w*.131,h*.241,homes.choice(glazing),
               'Dark oak',trim,False)
    panel(p,x,y-.047,z+h*.419,w*(.693 if kind!=3 else .581),.317,.143,trim)
    window(p,x,y,z+h*.49,w*.133,h*.187,homes.choice(glazing),'Dark oak',trim,False)
    if kind!=3:
        p.vertical(x,y,z+h-.093,z+h+.442,.141,trim,n=5)
        oval(p,x,y,z+h+.547,.204,.204,.224,'Leaf gold',6)


def merchant(u,v,w,L,H,n,bays,m,roof,kind,detail=True):
    p=city_parts()
    y=-L/2
    h=H/n
    rise=w*homes.uniform(.597,.74)
    trim='Fretwork' if kind in (1,2) else 'Carved stone'
    frame=homes.choice(bars)
    panel(p,0,0,-.311,w,L,H+.341,m)
    panel(p,0,0,.093,w+.073,L+.129,h,'Sandstone' if kind!=1 else 'Carved stone')
    panel(p,0,0,h,w+.211,L+.243,.263,trim)
    panel(p,0,0,H-.236,w+.317,L+.243,.296,trim)
    frieze(p,0,0,[(H,w+.26,L+.123),(H+rise,.081,L-.14)],roof)
    panel(p,w*.215,.211,H+rise*.413,.733,1.074,rise*.611+.983,'Hanse brick')
    panel(p,w*.215,.211,H+rise+.869,.919,1.381,.184,trim)
    rail(p,0,y,H+rise,0,-y,H+rise,.114,'Clay ridge')
    for j in range(1 if kind!=3 else 2):
        x=-w*.296
        d=-.286*L+.42*L*j
        panel(p,x,d,H,1.72,1.643,rise*.564,m)
        frieze(p,x,d,[(H+rise*.551,1.874,1.773),(H+rise*.694,1.834,.159)],roof)
        panel(p,x-.886,d,H+rise*.369,.079,.917,rise*.146,'Gate glass')
    crest(p,0,y-.183,H,w,rise+.737,m,trim,kind)
    for i in range(1,n):
        if i==n-1 or kind==2:
            panel(p,0,y-.121,h*i,w+.116,.271,.197,trim)
    for s in (-1,1):
        X=s*w*.477
        panel(p,X,y-.154,h,.317,.279,H-h,trim)
        if kind==1:
            for j in range(7):
                panel(p,X,y-.231,h+(H-h)*j/7,.477,.317,.496,trim)
    for j in range(bays):
        b=w/bays
        x=b*(j+.5-bays*.5)
        W=min(b*.617,1.646)
        arch(p,x,y-.143,.121,W*1.187,h-.466,W*.574,
             'Warm glass' if j else 'Oak heart',8)
        archivolt(p,x,y-.337,h-.341-W*.574,W*.599,W*.574,.14,.278,
                  'Carved stone' if j else trim,6)
        for s in (-1,1):
            panel(p,x+s*.477*W,y-.171,.149,.137,.179,h-1.236,frame)
        if j and kind%2: shell(p,x,y-.183,h-.397,b*.961,7)
        for i in range(1,n):
            Z=(i+.233)*h
            wh=h*.619
            window(p,x,y,Z,W,wh,homes.choice(glazing),frame,trim,detail)
            if detail and (i+2*j+kind)%6==0:
                panel(p,x,y-.289,Z-.123,W+.276,.431,.273,'Oak heart')
                boxes.append((*site(u+x,v+y-.394,Z+.273),kind))
            if kind==1 and i==1:
                polygon(p,[(x-W*.682,Z+wh+.147),(x+W*.682,Z+wh+.147),
                           (x,Z+wh+.593)],y-.147,.217,trim)
    draw(p,'Motława • merchant house',u,v)
    p=city_parts()
    for j in range(5):
        for i in range(1,n):
            x=L*(j-2)*.187
            window(p,x,0,(i+.23)*h,1.317,h*.593,homes.choice(glazing),frame,m,False)
    draw(p,'Motława • side windows',u-w/2,v,0,-pi/2)
    lights.append((u,v+y-2.073,2.417))


u=-14.921
for i,(w,h,m,k) in enumerate([(8.483,12.981,'Custard',1),(9.047,14.219,'Gingerbread',2),
                            (7.61,13.671,'Crème',1),(8.763,14.316,'Terra',0),
                            (8.14,12.316,'Sea glass',3)]):
    merchant(u-w/2,8.439+.263*sin(i*1.77),w,18.463,h,4,3,m,tiles[i],k)
    u-=w+.134

# The Maritime Culture Centre takes up the next four gables beyond
# the crane. Two façades are glazed, the others have slender slots left
# in the brickwork in front of the windows.
for i in range(4):
    x=20.436+8.821*i
    h=10.728+i*.274
    w=8.647
    p=city_parts()
    m='Hanse brick' if i in (0,3) else 'Gallery glass'
    panel(p,0,0,-.121,w,21.671,h+.154,m)
    frieze(p,0,0,[(h,w+.17,21.771),(h+5.211,.137,21.783)],'Blue slate')
    polygon(p,[(-w/2,h),(w/2,h),(0,h+5.308)],-11.117,.397,
            'Museum glass' if i in (1,2) else 'Gallery glass')
    for j in range(6):
        u=(j-2.5)*1.332
        for k in range(4):
            z=k*h*.25
            if i in (0,3):
                pane(p,u,-10.881,z+.096,.473,h*.25-.179,homes.choice(['Gallery glass','Reflection']))
            else:
                panel(p,u,-10.914,z,.064,.177,h*.25+.071,'Dove grey')
                if (k+2*j)%5==3: pane(p,u+.593,-10.891,z+.168,1.108,h*.25-.234,'Museum glass')
        panel(p,u,-11.168,h,.063,.114,5.261-abs(u)*1.177,'Dove grey')
    for s in (-1,1):
        rail(p,s*w/2,-11.144,h,0,-11.144,h+5.311,.121,'Dove grey')
    for k in range(5):
        panel(p,0,-10.96,k*h*.25,w+.071,.347,.163,'Carved stone')
    for j in (-1,0,1):
        pane(p,j*2.613,-11.017,.143,2.399,2.611,'Warm glass' if i==1 else 'Gallery glass')
    for u in (-3.741,-2.173,0,2.174,3.736):
        panel(p,u,-11.16,.198,.089,.153,2.414,'Dark oak')
    panel(p,0,-11.227,2.774,8.731,1.447,.233,'Dove grey')
    for j in range(3):
        panel(p,(j-1)*2.631,-11.893,2.191,1.971,.097,.247,'Oak heart')
    if i in (0,3):
        for j in (-1,0,1):
            x0=j*2.647
            panel(p,x0,-10.996,2.691,.093,.714,h-2.743,'Szeroka • brick')
    else:
        for j in range(5):
            panel(p,(j-2)*1.671,-11.007,2.611,.117,.137,h-2.711,'Dove grey')
    draw(p,'Ośrodek Kultury Morskiej • gable',x,11.431)
    lights.append((x,-1.517,2.196))

group('15  •  Mariacka')
# A true barrel-vaulted passage offset to the south, under ten bays
# of paired niches and a ridge parallel to the long quay.
portal=-73.317
p=city_parts()
panel(p,-9.214,0,-.191,8.714,11.87,14.188,'Szeroka • brick')
panel(p,6.526,0,-.194,14.131,11.87,14.193,'Szeroka • brick')
# Meet the two piers at their inner edges above the vault.
panel(p,-2.69825,0,6.581,4.3175,11.87,7.411,'Szeroka • brick')
for s in (-1,1):
    points=[(2.321*s,3.661),(2.087*s,4.576),(1.411*s,5.417),
            (0,6.314),(0,6.914),(2.366*s,6.914)]
    polygon(p,[(x-2.647,z) for x,z in (points if s<0 else reversed(points))],
            -5.933,11.867,'Szeroka • brick')
    for j in range(3):
        x,z=points[j]
        X,Z=points[j+1]
        rail(p,x-2.647,-6.057,z,X-2.647,-6.057,Z,.211,'Cinnamon')
        rail(p,x-2.647,-5.994,z+.413,X-2.647,-5.994,Z+.413,.129,'Clinker')
for j in range(10):
    x=(j-4.5)*2.43
    foot=8.313 if j in (3,4) else 1.846
    for s in (-1,1):
        arch(p,x+s*.491,-5.987,foot,.946,13.316-foot,.531,'Cinnamon',6)
        archivolt(p,x+s*.491,-6.14,12.784,.48,.531,.131,.141,'Hanse brick',6)
        panel(p,x+s*1.061,-5.937,foot,.137,.287,12.947-foot,'Hanse brick')
    for z in (2.174,5.079,8.291,11.174):
        if z+.016<foot: continue
        pane(p,x,-6.117,z,1.116,1.676,homes.choice(glazing))
        panel(p,x,-6.147,z-.114,1.418,.18,.124,'Mortar')
        panel(p,x,-6.167,z,.083,.124,1.693,'Dark oak')
for z,w,L,h,m in [(13.414,27.319,11.918,.381,'Cinnamon'),
                  (13.772,27.634,12.137,.214,'Clinker'),
                  (13.974,27.814,12.414,.386,'Hanse brick')]:
    panel(p,0,0,z,w,L,h,m)
frieze(p,0,0,[(14.296,28.074,12.91),(22.114,27.378,.096)],'Gate tiles')
for s in (-1,1):
    x=13.437*s
    y=-5.73
    lathe(p,x,y,[(-.133,1.719),(1.368,1.684),(1.41,1.536),
                 (15.847,1.536)],'Szeroka • brick',8,pi/8)
    for z in (4.147,7.719,11.413,15.497):
        p.vertical(x,y,z,z+.273,1.697,'Cinnamon',n=8)
        pane(p,x,y-1.451,z-1.847,.239,1.073,'Embrasure')
    lathe(p,x,y,[(15.791,1.891),(18.521,.173)],'Orange tiles',8,pi*.125)
    p.vertical(x,y,18.513,19.473,.074,'Brass',.023,n=5)
for k in range(9):
    x=(k-4)*2.93
    for j in range(2 if k%2 else 1):
        z=15.186+j*3.37
        y=-6.232+2.767*j
        panel(p,x,y+.731,z,1.166,1.578,1.114,'Oak heart')
        pane(p,x,y-.097,z+.136,.749,.737,'Gate glass')
        frieze(p,x,y+.716,[(z+1.071,1.46,2.11),(z+1.869,.059,1.817)],'Rust tiles')
for i in (-1,0,1):
    x=-2.648+1.194*i
    z=7.031
    panel(p,x,-6.164,z,1.139,.271,1.217,'Carved stone')
    polygon(p,[(x-.411,z+.441),(x,z+.136),(x+.411,z+.441),
               (x+.411,z+1.081),(x-.411,z+1.081)],-6.347,.069,
            'Polish white' if i<0 else 'Polish red')
    if i==1:
        for h in (.484,.884):
            panel(p,x,-6.447,z+h-.18,.084,.056,.341,'Polish white')
            panel(p,x,-6.447,z+h,.39,.056,.069,'Polish white')
    else:
        oval(p,x,-6.454,z+.723,.306,.045,.31,'Wrought iron' if i<0 else 'Polish white',6)
draw(p,'Brama Mariacka • brickwork',portal,3.147)
lights.extend([(portal-2.631,-4.682,2.471),(portal+9.435,-3.491,4.35)])
lamp('Mariacka • vaulted passage',xyz(*site(portal-2.661,3.041,3.974)),6.784,.717,'ffae6b')

p=city_parts()
# The projecting glazed bays and octagonal upper stair of the Naturalists’ House.
panel(p,0,0,-.236,24.276,15.914,18.113,'Hanse brick')
for j in range(5):
    panel(p,0,0,3.413*j+.611,24.471,16.137,.227,'Carved stone')
panel(p,0,0,17.761,24.571,16.434,.491,'Carved stone')
frieze(p,0,0,[(18.227,24.616,16.874),(24.741,23.817,.17)],'Oxide')
for j in range(8):
    x=(j-3.5)*2.814
    y=-7.971
    if j in (2,3,4,5):
        panel(p,x,-8.417,.081,2.871,2.147,18.484,'Hanse brick')
        y=-9.561
    for i in range(5):
        z=1.117+i*3.401
        window(p,x,y,z,1.416,2.261,homes.choice(glazing),'Oak heart','Carved stone',True)
        panel(p,x,y-.061,z-.341,2.874,.33,.181,'Carved stone')
    for s in (-1,1):
        panel(p,x+s*1.337,y-.073,.174,.131,.247,17.969,'Carved stone')
    if j%2: continue
    panel(p,x,-5.914,18.334,1.717,4.137,2.136,'Hanse brick')
    pane(p,x,-8.016,18.861,.953,1.298,'Gate glass')
    frieze(p,x,-6.137,[(20.473,2.013,4.663),(21.41,.113,3.881)],'Oxide')
for s in (-1,1):
    crest(p,s*2.811,-9.762,18.347,5.61,4.742,'Hanse brick','Carved stone',1)
x,y=10.871,-4.831
panel(p,x,y,0,4.381,4.516,21.341,'Hanse brick')
for k in range(6):
    panel(p,x,y,2.673+3.664*k,4.581,4.716,.271,'Carved stone')
    window(p,x,y-2.34,.71+3.676*k,1.216,1.719,'Gate glass','Dark oak','Carved stone',False)
lathe(p,x,y,[(20.576,2.411),(21.671,2.137),(25.394,2.119),(25.673,2.397)],
      'Hanse brick',8,pi/8)
for j in range(8):
    a=j*pi/4
    u,v=cos(a)*2.04,sin(a)*2.04
    p.vertical(x+u,y+v,22.1,24.984,.34,'Wrought iron',n=6)
lathe(p,x,y,[(25.581,2.571),(26.343,2.473),(27.661,1.824),(28.396,.637),
             (28.671,.711),(28.88,.471),(30.817,.111)],'Oxide',12)
oval(p,x,y,30.771,.367,.367,.381,'Leaf gold',7)
p.vertical(x,y,30.617,32.661,.084,'Brass',.033,n=5)
pane(p,x+.817,y,31.514,1.631,.671,'Leaf gold')
draw(p,'Dom Przyrodników • stair tower',-101.176,6.472)
lights.append((-101.176,-6.327,3.417))

for i in range(5):
    u=-119.242-i*9.973
    merchant(u,9.173,9.614,19.83,homes.uniform(13.211,17.381),4,4,
             walls[(i*3+1)%len(walls)],tiles[i],(2+i)%4,False)
for i in range(11):
    u=56.114+i*9.441
    h=homes.uniform(10.719,12.715)-max(0,i-4)*.591
    merchant(u,9.113,9.267,18.12,h,4 if i<=6 else 3,4,walls[(i*5+7)%len(walls)],
             homes.choice(tiles),(i+1)%4,i<3)

group('16  •  Główne Miasto')
# Looking north-west over the Main Town, whose streets all end at the river. The shipyard and
# the bay close the view to the right, the wooded moraine of Oliwa to the left.
town=bd.City('Główne Miasto',5173,start=-26.,near=14.,far=104.,top=.42,level=quay-.03,turn=axis,
             cell=(11.2,9.),storey=.82,pitch=.49,shrink=.36,haze=(.04,.5))


def quarters(x,d):
    u,v=street(x,d)
    if d>56 and x>3+.1*(d-56): return 'industry'
    if abs(v-121)<9: return 'park'
    if v<121: return 'old'
    return town.rng.choice(('quarter','quarter','old','park') if d<87 else ('estate','quarter','copse'))


def ashore(x,d):
    return street(x,d)[1]>28.7 and (d<84 or x<7.5-.3*(d-84))


# The three parallel ridges of St Mary’s. A wide square western tower
# and slim green turrets rise above the brick parapets of the transept.
mary=(-6.5,28.)
church_axis=radians(32.817)
brick_scale=.124
p=city_parts()
for j in (-1,0,1):
    x=j*13.116
    panel(p,x,-4.484,-.821,13.116,92.14,32.914,'Szeroka • brick')
    frieze(p,x,-4.716,[(31.616,13.683,92.437),(44.917,.241,91.942)],'Gate tiles')
    polygon(p,[(x-6.811,31.084),(x+6.811,31.084),(x,45.947)],-51.217,1.341,'Hanse brick')
    for k in range(-2,3):
        u=x+2.731*k
        panel(p,u,-51.41,31.714,.611,.671,14.327-5.041*abs(k),'Cinnamon')
    for s in (-1,0,1):
        arch(p,x+3.814*s,-50.637,6.214,2.744,22.712,2.191,'Embrasure',6)
for j in (-1,0,1):
    y=j*11.136-7.214
    panel(p,0,y,-.176,65.443,11.297,32.216,'Hanse brick')
    frieze(p,0,y,[(31.823,65.713,11.378),(44.411,65.739,.261)],'Orange tiles')
    for s in (-1,1):
        x=s*32.791
        for k in (-1,0,1):
            panel(p,x,y+3.113*k,11.324,.264,2.117,17.447,'Embrasure')
for s in (-1,1):
    for j in range(11):
        y=-48.83+8.363*j
        x=s*19.787
        panel(p,x,y,2.347,.494,5.716,25.671,'Embrasure')
        panel(p,x+s*.344,y,3.146,.227,.981,22.847,'Szeroka • brick')
        panel(p,x,y+3.616,0,2.411,.848,32.681,'Hanse brick')
    for x,y in [(s*32.746,-23.937),(s*32.717,9.484),(s*19.721,-50.64)]:
        p.vertical(x,y,0,39.713,1.791,'Szeroka • brick',n=8)
        lathe(p,x,y,[(37.841,2.226),(38.771,2.331),(41.181,1.313),
              (57.471,.167)],'Oxide',8)
        oval(p,x,y,57.691,.517,.517,.621,'Leaf gold',6)
panel(p,0,43.13,.137,25.921,22.981,66.438,'Szeroka • brick')
panel(p,0,43.13,64.433,26.741,23.717,1.418,'Hanse brick')
panel(p,0,43.13,63.912,26.287,23.314,.671,'Carved stone')
panel(p,0,43.13,48.371,26.341,23.247,.714,'Hanse brick')
frieze(p,0,43.13,[(66.341,26.771,24.197),(75.719,4.366,.752)],'Gate tiles')
for s in (-1,1):
    for j in (-3,-2,-1,0,1,2,3):
        x=3.673*j
        y=3.119*j+43.13
        arch(p,x,31.47 if s<0 else 54.741,37.421,2.317,24.627,2.717,'Clinker',5)
        panel(p,s*12.986,y,37.676,.264,2.113,23.941,'Clinker')
        if j%2==0:
            if s<0:
                arch(p,x,31.321,50.114,1.961,10.943,1.931,'Embrasure',5)
            panel(p,s*13.131,y,51.113,.117,1.447,9.343,'Embrasure')
    for y in (31.786,54.483):
        panel(p,s*12.432,y,5.476,2.613,2.237,60.893,'Hanse brick')
        p.vertical(s*12.432,y,66.341,69.711,1.676,'Gate tiles',.17,n=6)
for j in range(14):
    x=(j-6.5)*1.847
    panel(p,x,31.111,63.117,.853,1.414,1.174,'Clinker')
for x in (-2.31,2.317):
    p.vertical(x,43.13,75.414,77.631,.241,'Brass',.106,n=5)
    oval(p,x,43.13,77.817,.443,.443,.476,'Leaf gold',6)
town.reserve(*mary,67*brick_scale,112*brick_scale,church_axis)
ob=bd.put(p,'Bazylika Mariacka',*mary,town.ground(*mary),church_axis,haze=.08,flood=.24)
ob.scale=(brick_scale,)*3

# Main Town Hall. The dial and gilt finial are picked up by the sun.
p=city_parts()
panel(p,0,0,0,2.031,2.071,5.517,'Szeroka • brick')
for s in (-1,1):
    for t in (-1,1):
        x=s*.94
        y=t*.938
        panel(p,x,y,.141,.211,.221,5.861,'Hanse brick')
        lathe(p,x,y,[(5.961,.214),(6.141,.143),(6.337,.212),
                     (6.913,.031)],'Oxide',7)
for z,r in ((4.011,2.141),(5.326,2.216),(5.584,2.381)):
    panel(p,0,0,z,r,r,.121,'Carved stone')
rail(p,0,-1.131,4.747,0,-1.146,4.747,.517,'Leaf gold',16)
rail(p,0,-1.147,4.747,0,-1.166,4.747,.453,'Pitch',16)
for j in range(12):
    t=j*pi/6
    rail(p,.382*cos(t),-1.186,4.747+.382*sin(t),
         .433*cos(t),-1.186,4.747+.433*sin(t),.026,'Leaf gold')
rail(p,-.273,-1.211,4.883,0,-1.211,4.747,.031,'Leaf gold')
rail(p,.233,-1.211,5.011,0,-1.211,4.747,.028,'Leaf gold')
lathe(p,0,0,[(5.713,1.336),(6.231,.727),(6.616,.642),(6.771,.454)],'Oxide',8,pi/8)
for j in range(8):
    t=j*pi/4
    p.vertical(.391*cos(t),.391*sin(t),6.681,7.373,.063,'Old copper',n=5)
p.vertical(0,0,6.748,7.451,.241,'Warm glass',n=8)
lathe(p,0,0,[(7.38,.471),(7.527,.539),(7.891,.263),(8.113,.267),
             (9.113,.051)],'Oxide',8)
oval(p,0,0,9.116,.124,.124,.141,'Leaf gold',6)
p.vertical(0,0,9.16,9.631,.068,'Leaf gold',.031,n=5)
hall=(-12.75,24.)
town.put(p,*hall,.331,name='Ratusz Głównego Miasta',flood=.24,scale=1.12)


def horizon():
    """Churches, shipyard, towers, moraine and bay, from near to far."""
    town.put(bd.church(11.,1,wall='b2583f',roof='c05a3c',head='helm'),*town.spot(-1.75,.459),axis+.2,
             name='Kościół św. Katarzyny',flood=.3)
    town.put(bd.church(5.8,1,wall='a9503a',roof='c4603f',head='pyramid',cap='b64a33'),*town.spot(5.1,.468),axis+.1,
             name='Kościół św. Jana',haze=.13,flood=.2)
    for u,top,h,tone,turn in ((5.9,.438,6.6,'2f7455',.5),(7.7,.44,7.4,'d9a12e',-.4),(9.,.436,6.4,'2f7455',2.7),
                              (11.6,.436,6.2,'d9a12e',.3),(14.6,.434,5.8,'2f7455',2.9)):
        town.put(bd.crane(h,'slewing',tone=tone),*town.spot(u,top),turn,name='Stocznia Gdańska • żuraw',haze=.2,flood=.2)
    town.put(bd.stadium(6.2,5.2,1.7,tone='c98a34',roof='e0b469',masts=0),*town.spot(12.9,.426),.4,name='Stadion Letnica')
    for u,top,h,w,crown in ((4.6,.4235,5.2,1.2,'slope'),(3.8,.4245,2.1,1.5,'flat'),(5.35,.4235,2.6,1.4,'notch')):
        town.put(bd.skyscraper(h,w,style='glass',crown=crown),*town.spot(u,top),.5,name='Olivia Centre')
    town.put(bd.skyscraper(3.8,2.,1.,style='slab',tone='7f9a86'),*town.spot(-10.4,.44),axis,name='Zieleniak')
    town.hill(-23.,82.,9.,2.6,6.)
    town.fill(quarters,walls=('b4553d','c98a6a','e6cfa6','d9b08c','b9c5b1','ead9c4','a9503a'),
              roofs=('c9583a','b64a33','d0693f','9c4531','6d6a72'),old=('gabled','gabled','gable'),
              rise=.6,lit=.36,where=ashore,lamps=5,apron=.5)
    town.stats()
    bay=bd.water('Zatoka Gdańska',near=80.,far=170.,level=town.base(80.)-.3,top=.3955,left=2.,haze=(.16,.46),glitter=3.5)
    for u,top,ship,turn in ((10.2,.4015,bd.ship(6.4,'ferry'),.2),(6.7,.3985,bd.ship(1.7,'sail'),.4),
                            (8.35,.403,bd.ship(1.9,'sail'),-.3),(13.3,.3985,bd.ship(8.,'container'),-.1),
                            (18.,.401,bd.ship(6.,'cargo'),.1)):
        bay.put(ship,*bay.spot(u,top),turn,name='Zatoka Gdańska • statek')
    bd.hills('Mierzeja Helska',[(4,.02),(9,.07),(13,.05),(17,.11),(24,.08)],d=176.,foot=.3957,haze=.62)
    bd.hills('Lasy Oliwskie',[(-24,2.3),(-19,2.7),(-14,2.1),(-9,2.4),(-5,1.9),(-1.5,1.6),(1.5,1.3),(4,1.55),(6,1.),
                              (7.6,.5),(9,.1),(10,0),(24,0)],d=136.,foot=.419,haze=.47,lights=20)
    bd.hills('Wzgórza Morenowe',[(-24,1.5),(-20,1.1),(-16,1.85),(-12,1.25),(-7,1.7),(-3,1.),(0,.7),(3,.95),(5,.6),
                                 (6.4,.2),(7.4,0),(24,0)],d=118.,foot=.4195,haze=.26,canopy=.1,lights=50)


horizon()

group('17  •  Museum ship Sołdek')
surface('Black hull','222733',.447,.441,('121920',(.74,3.483,2.116),.01))
surface('Copper bottom','bd512c',.463,.317,('752d21',(.387,1.739,3.617),.014))
surface('Ship white','fff6d4',.417,.273,('dfdac9',(1.817,2.118,.79),.009))
surface('Derrick yellow','f1b23f',.457,.417,('bb742d',(.881,1.719,.736),.008))
surface('Ship deck','986846',.719,texture=('6d3e2b',(.74,5.117,1.617),.017))
surface('Life orange','f78336',.431,.274,('c23921',(.911,2.141,.771),.017))
berth=site(6.731,island+9.923)[:2]
tonnage=.203
heading=axis+pi


def cargo(x,y,z):
    return *move(*berth,heading,tonnage*x,tonnage*y),tonnage*(z+.861)


p=city_parts()
# 87 by 12.2 metres. Two cargo holds ahead of the bridge and two
# behind it, with steam winches and derricks on each cargo mast.
stations=[(-43.5,.347,4.341),(-42.17,3.873,4.217),(-39.617,5.14,4.031),
          (-34.782,5.816,3.847),(-28.744,6.054,3.711),(-17.471,6.1,3.489),
          (12.114,6.1,3.221),(23.471,6.032,3.541),(30.441,5.731,3.869),
          (36.344,4.352,4.114),(40.713,2.326,4.472),(43.5,.094,4.786)]


def section(i,s,j):
    x,b,z=stations[i]
    k,r,h=[(.832,.637,-3.862),(.963,.961,.471),(.979,.986,1.013),
           (1.,1.,z-.29),(1.,1.,z),(1.,.983,z+.566)][j]
    return x*k,s*b*r,h


for s in (-1,1):
    for i in range(len(stations)-1):
        for j,m in enumerate(['Copper bottom','Copper bottom','Black hull','Ship white','Black hull']):
            p.add([section(i,s,j),section(i+1,s,j),section(i+1,s,j+1),section(i,s,j+1)],
                  [(0,1,2,3) if s<0 else (3,2,1,0)],m)
        A,B=section(i,s,5),section(i+1,s,5)
        rail(p,*A,*B,.094,'Ship white')
        rail(p,A[0],A[1],A[2]+.507,B[0],B[1],B[2]+.507,.071,'Ship white')
        for j in range(5):
            X,Y,H=[a+(b-a)*j/5 for a,b in zip(A,B)]
            p.vertical(X,Y,H,H+.532,.059,'Ship white',n=4)
    for x in range(-34,31,3):
        y=6.113 if -29<x<27 else 5.921
        rail(p,x,s*(y-.381),2.569,x,s*(y+.091),2.569,.216,'Black hull',6)
for i in range(len(stations)-1):
    p.add([section(j,s,4) for j in (i,i+1) for s in (-1,1)],[(0,2,3,1)],'Ship deck')
for i in (0,len(stations)-1):
    p.add([section(i,s,j) for s in (-1,1) for j in range(6)],
          [tuple(range(6))+tuple(range(11,5,-1))],'Black hull')

for x in (-20.461,-9.413,10.947,23.821):
    panel(p,x,0,3.116,9.727,8.14,1.331,'Black hull')
    panel(p,x,0,4.371,9.913,8.227,.391,'Dove grey')
    for j in range(4):
        panel(p,x+(j-1.5)*2.517,0,4.719,.116,8.383,.131,'Black hull')
for x in (-14.913,17.313):
    p.vertical(x,0,3.419,19.776,.381,'Derrick yellow',.219,n=7)
    p.vertical(x,0,19.676,21.686,.164,'Black hull',.083,n=6)
    p.vertical(x,0,15.513,15.981,1.116,'Derrick yellow',n=9)
    rail(p,x,-3.613,18.774,x,3.613,18.774,.167,'Derrick yellow')
    for s in (-1,1):
        for t in (-1,1):
            X=x+t*9.87
            Y=s*3.941
            rail(p,x,s*1.117,5.881,X,Y,13.397,.174,'Derrick yellow',6)
            rail(p,x,0,18.778,X,Y,13.391,.049,'Marline',4)
            rail(p,X,Y,13.391,X,Y,8.413,.043,'Marline',4)
            rail(p,x,0,17.631,X+s*1.916,Y,4.081,.047,'Marline',4)
        panel(p,x,s*3.118,4.347,1.663,1.837,1.213,'Derrick yellow')
        rail(p,x,0,20.734,x+12.136,s*3.347,5.13,.053,'Marline',4)

for x,w,l,H in [(-33.378,13.238,10.661,6.287),(-33.341,11.531,8.421,8.783),
                (1.346,9.143,10.731,6.671),(1.314,8.471,9.341,9.117),
                (2.187,5.156,10.117,11.717)]:
    panel(p,x,0,H-3.817,w,l,3.737,'Ship white')
    panel(p,x,0,H-.213,w+.626,l+.637,.343,'Black hull')
    panel(p,x,0,H+.061,w+.714,l+.713,.114,'Ship white')
    for s in (-1,1):
        for j in range(6):
            u=x+w*(j-2.5)*.151
            v=l*(j-2.5)*.151
            panel(p,u,s*l*.503,H-1.686,w*.096,.114,1.137,'Warm glass' if j==3 and s>0 else 'Gallery glass')
            panel(p,x+s*w*.501,v,H-1.721,.137,l*.11,1.091,'Warm glass' if j in (2,5) and s>0 else 'Gallery glass')
        rail(p,x-w/2,s*l*.511,H+.981,x+w/2,s*l*.511,H+.981,.083,'Ship white')
        for j in (-1,0,1):
            p.vertical(x+j*w*.491,s*l*.511,H+.173,H+1.046,.077,'Ship white',n=5)
for s in (-1,1):
    oval(p,-34.671,4.747*s,8.814,3.716,1.131,.746,'Life orange',9)
    for t in (-1,1):
        rail(p,-34.671+2.946*t,s*3.67,7.814,-34.671+2.946*t,
             s*5.417,10.412,.167,'Ship white')
lathe(p,-31.137,0,[(8.671,1.681),(13.616,1.687)],'Derrick yellow',12)
lathe(p,-31.137,0,[(13.612,1.691),(14.781,1.737)],'Polish red',12)
lathe(p,-31.137,0,[(14.774,1.72),(15.417,1.74),(15.558,1.791)],'Black hull',12)
p.vertical(-41.717,0,4.114,10.783,.114,'Ship white',n=6)
ob=p.draw('Sołdek • collier and derricks',*cargo(0,0,0),heading)
ob.scale=(tonnage,)*3
tricolour('Sołdek • ensign',*cargo(-41.717,0,10.678),4.681*tonnage,
          ['Polish white','Polish red'],axis+.161)
lamp('Sołdek • bridge',xyz(*cargo(3.731,6.774,12.114)),13.187,.628,'ffba6b')
lamp('Sołdek • winches',xyz(*cargo(19.247,4.373,8.446)),5.871,.551,'ffad67')

p=city_parts()
for a,b in [((-31.474,5.281,4.27),(-38.146,17.121,4.337)),
            ((36.142,4.147,4.414),(46.813,17.121,4.337))]:
    rail(p,*a,*b,.129,'Hemp')
for j in range(11):
    y=6.093+j*1.103
    z=6.511-.286*j
    panel(p,0,y,z,2.319,1.331,.191,'Dove grey')
    for s in (-1,1):
        p.vertical(s*1.116,y,z+.171,z+1.313,.071,'Ship white',n=5)
for s in (-1,1):
    rail(p,s*1.113,6.094,7.831,s*1.113,17.124,4.963,.071,'Ship white')
ob=p.draw('Sołdek • gangway',*cargo(0,0,0),heading)
ob.scale=(tonnage,)*3


group('18  •  Waterside trees')
# A short, wide crown above a walking-height understory. Large figures
# of leaflets are reserved for the trees nearest the camera.
wood=Random(24661)
twigs=Random(39176)
greens=['182e24','3f622b','497139','668431','87a43b','a4ba43',
        '425c27','799732','9bba4a','c5a838','e99234','30604f','94a751']
crowns=Batch([foliage('Lime leaf '+str(j),m) for j,m in enumerate(greens)])
branches=city_parts()


def spray(bud,r,h,shade,fine):
    dark,body,sun=shade
    # Groups of broad, palmate leaves at the end of a drooping
    # stem. The youngest leaves open above the older, darker pair.
    for j in range(18 if fine else 12):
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
    branches.tube(base,fork,.028*h,'Oak heart',.017*h,n=7)
    shade=wood.choice([(2,7,5),(6,4,9),(3,9,10)]) if yellow else wood.choice([
        (0,1,7),(0,6,4),(1,2,4),(6,3,8),(1,6,2),(0,11,12)])
    fine=-139<d<8 and abs(x)<22
    n=21 if d< -101 else 15 if fine else 10
    for j in range(n):
        a=j*2.399+wood.uniform(-.19,.211)
        level=(j+.5)/n
        w=spread*(.477+sin((level+.1)*pi)*.47)*wood.uniform(.151,.231)
        tip=base+Vector((.026+w*cos(a),-.008+w*sin(a),.459+.429*level))*h
        joint=fork.lerp(tip,.462)+up*.034*h
        if j%2==0 or fine:
            branches.tube(fork,joint,h*.012,'Oak heart',h*.007,n=5)
            branches.tube(joint,tip,h*.007,'Oak heart',h*.003,n=5)
        r=wood.uniform(.146,.191)*h*(.797 if d< -101 else 1)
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
    branches.draw('Crown clusters • branches',0,0,0)
    branches=city_parts()
    crowns.flush('Crown clusters')['breeze']=.342



avenue=Random(1953)
for u,v,h in [(-162,-5.17,3.814),(-148,-5.5,3.673),(-122,-5.4,2.855),(-109,-6.4,3.342),
              (-91,-6.41,2.802),(-60,-5.7,3.26),(-56,-6.1,2.383),(-16.4,-5.37,2.423),
              (16.13,-4.67,2.667),(31.154,-3.738,2.214),(51,-4.117,3.132),
              (65.8,-5.132,2.747),(81.4,-3.717,2.551),(109.1,-4.612,3.311),
              (121.1,-4.614,2.721),(126.4,-4.687,3.831),(143.9,-3.673,3.341)]:
    tree(*site(u,v),h,1.073,u in (-91,31.154,109.1))
leaves_flush()

group('19  •  Długie Pobrzeże • summer terraces')
surface('Teal','225664',.743,texture=('123848',(.417,.841,2.741),.02))
surface('Green cloth','547c58',.738,texture=('245039',(3.582,2.416,1.678),.017))
surface('Buttercream','e7c886',.736,texture=('b48d55',(1.17,.611,3.678),.019))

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
    p.vertical(x,y,0,z,.031,'Walnut',n=6)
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



def light(x,d,z,h=1.374,a=axis,twin=False,power=1.):
    p=city_parts()
    lamp_post(p,0,0,.021,h,h*.524,twin)
    p.draw('Mariacka • gaslights',x,d,z,a)
    # Keep the lantern glass in the reflections, without a second white
    # spot from the much larger pool of light used to illuminate the quay.
    if power and abs(x)<25.:
        lamp('Mariacka • lantern glow',xyz(x,d,z+h*.796),power*8.94*h,.417,'ffba69').visible_glossy=False



for i,u in enumerate((-151,-133,-119,-105,-93,-81,-67,-53,-39,-24,-11,10,24,
                      39,53,67,81,95,109,123,137,151)):
    light(*site(u,bank+1.623),1.59,axis,abs(u)<18 or u in (-81,-67),1.55 if i%2 else 0.)
for u in range(-181,-24,15):
    light(*site(u,island-2.314),1.324,axis,u in (-91,-76,-61),1.6 if u%2 else 0.)
for j,u in enumerate((-138,-130,-118,-51.612,-44.131,-28.881,-21.674,
                      21.184,26.969,58.179,73.817,90.1,103.447,113.951)):
    p=city_parts()
    cafe_table(p,0,0,'Walnut' if j%2 else 'Green cloth',True)
    umbrella(p,0,.184,1.11,.734,['Red cloth','Red cloth','Buttercream','Teal'][j%4])
    p.draw('Długie Pobrzeże • café',*site(u,-4.81),axis)
coats=['a7392d','496477','7c5889','f8bb31','2d6153','f6edce','1b4a71']
walk=[]
for j in range(55):
    u=-146+j*5.332+avenue.uniform(-1.072,1.891)
    if abs(u)<5.7: continue
    walk.append((*site(u,avenue.uniform(-9.938,-7.681),.011),avenue.choice((1,1,2,2,3))))
walk.extend([(*site(u,v),n) for u,v,n in [(-72.93,-3.43,2),(-.314,-3.134,2),
             (-6.969,-6.174,1),(14.312,-1.816,2),(39.88,-1.661,3)]])
strollers('Długie Pobrzeże • visitors',10771,walk,coats,.467)

group('20  •  Balcony flowers')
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
                 (1.241*r,r*.777),(1.063*r,r*.666)],'Cinnamon',7)
    p.vertical(0,0,r,1.069*r,r*.711,'Oak heart',n=7)
    p.draw('Mariacka • terracotta',x,d,z)
    for j in range(5):
        t=j*2.399
        cluster(x+r*.679*cos(t),d+r*.679*sin(t),z+r*1.512,.981*r,tone)



for x,d,z,j in boxes:
    for k in (-1,0,1):
        cluster(*move(x,d,axis,k*.134,0),z,.134,3*j)
for j,u in enumerate((-112,-85,-69,-48,-38,-33,-18,12,18,34,54,69,85,112,131)):
    planter(*site(u,-5.761),.217,(j%4)*3)
petals.flush('Crown clusters • geraniums')['breeze']=.228
blossoms.flush('Trailing flowers')

group('21  •  Lanterns')
def flood(label,p,power,size,tint,target=None):
    light=lamp(label,p,power,size,tint,target)
    for frame,phase in moments:
        if phase in ('night','dusk'):
            gain=1.634 if phase=='night' else 1.242
            key(light.data,'energy',power*gain*lighting[phase][-1],frame)



# Adjacent shopfronts share an amber wash. The windows themselves are
# emissive, so the light can span several narrow facades.
lit=[]
for u,v,h in lights:
    x,d,z=site(u,v,h)
    if abs(x)>24.: continue
    for i,(a,b,c,n) in enumerate(lit):
        if hypot(a-x,b-d)<2.98 and abs(z-c)<.7:
            lit[i]=((n*a+x)/(n+1),(n*b+d)/(n+1),(n*c+z)/(n+1),n+1)
            break
    else:
        lit.append((x,d,z,1))
for x,d,z,n in lit:
    flood('Długie Pobrzeże • shopfronts',xyz(x,d,z),8.7*n,.52+.19*n,'ffba6e')
for u,v,h,x,y,z,w,col in [
        (-15.741,-7.71,2.477,-12.41,-4.117,11.471,21,'ffd699'),
        (-19.861,-5.117,12.33,-13.713,-1.88,13.716,17,'ffdfa4'),
        (8.314,-10.71,2.114,9.647,-3.917,10.413,25,'ffb35d'),
        (11.171,-9.81,12.71,8.716,-4.117,15.117,17,'ffe1b6'),
        (-6.239,-13.741,7.613,-1.331,-9.711,16.117,24,'ffcc78'),
        (3.713,-14.681,8.61,2.311,-9.643,16.417,17,'ffb769'),
        (-9.118,-9.213,18.11,-4.117,-6.781,19.13,31,'ffd689'),
        (1.417,-20.417,21.77,.3,-15.11,26.412,24,'ffcd75'),
        (-7.781,-17.44,29.721,-2.664,-11.711,26.431,28,'ffb459'),
        (-5.184,-14.213,35.811,-1.117,-9.11,31.31,14,'ffcd69'),
        (-80.317,-7.67,2.713,-78.711,-2.441,11.911,26,'ffbe72'),
        (-66.617,-8.43,3.681,-67.31,-2.741,12.417,32,'ffd99b')]:
    flood('Motława • uplights',xyz(*site(u,v,h)),w,1.076,col,xyz(*site(x,y,z)))
flood('Żuraw • passage',xyz(*site(-.317,-1.619,3.461)),9.6,.582,'ffa349')
flood('Żuraw • timbers',xyz(*site(-.118,-7.716,4.311)),6.1,.579,'ffbe79')
x,d=mary[0]-43.13*brick_scale*sin(church_axis),mary[1]+43.13*brick_scale*cos(church_axis)
flood('Mariacka • west tower',xyz(x-1.4,d-5.2,8.1),34,1.161,'ffce9e',xyz(x,d,8.6))
flood('Ratusz • spire',xyz(hall[0]-1.17,hall[1]-2.68,9.4),21,.819,'f4efe2',xyz(*hall,9.8))
for u in range(-78,62,28):
    flood('Motława • washes',xyz(*site(u,bank-3.17,-1.254)),9.2,1.48,
          'ffbc71',xyz(*site(u,bank+.127,-.391)))

for u,v,h,x,y,z,w in [(-1.41,-19.11,9.17,1.,-10.013,13.811,32),
                      (-12.411,-17.313,4.614,-7.171,-4.117,3.341,26),
                      (5.617,-20.617,17.613,1.017,-9.716,19.61,31),
                      (-11.637,-16.771,13.472,-3.713,-8.116,15.213,19),
                      (37.817,-8.611,5.311,35.113,.163,8.113,26)]:
    flood('Żuraw • front',xyz(*site(u,v,h)),w,1.183,'ffd492',xyz(*site(x,y,z)))
for u,v,h,x,y,z,w in [(-13.77,-9.317,7.11,-9.71,-2.117,5.183,6),
                      (-4.211,-8.813,13.,-3.61,-1.131,16.113,9),
                      (-8.711,-5.417,21.11,-5.981,-1.113,18.311,5),
                      (7.716,-7.631,7.413,6.711,-4.041,4.711,7)]:
    flood('Galeon • rig',xyz(*aboard(u,v,h)),w,.719,'ffc775',xyz(*aboard(x,y,z)))
flood('Galeon • deckhouse',xyz(*aboard(-7.746,-1.185,6.716)),4.66,.713,'ffa94a')

for u,v,z in [(-31.147,10.314,10.341),(-10.331,11.913,7.413),(18.317,9.361,6.431)]:
    flood('Sołdek • deck light',xyz(*cargo(u,v,z)),7.417,.586,'ffb966')

def motlawa():
    """The old double-ended museum ferry crossing to Ołowianka. Dimensions in metres."""
    p=city_parts()
    x,d=move(*gate,axis,-15.4,-17.3)
    yaw=axis-pi/2
    k=.394
    def station(u,v,z):
        return *move(x,d,yaw,k*u,k*v),k*z

    def section(r,z):
        return [(r*u,r*v,z) for u,v in ((-6,-1.18),(-5.32,-2.18),(-4,-2.3),(4,-2.3),
            (5.32,-2.18),(6,-1.18),(6,1.18),(5.32,2.18),(4,2.3),(-4,2.3),(-5.32,2.18),(-6,1.18))]
    rings(p,[section(.85,-.49),section(.97,.12),section(1.,.72)],'Transom blue',False)
    rings(p,[section(1.,.72),section(1.01,.89)],'Ship white',False)
    rings(p,[section(1.01,.89),section(1.01,.99),section(.97,1.)],'Black hull',False)
    p.face(section(.97,1.),'Ship deck')
    panel(p,0,0,1.,4.34,2.8,1.15,'Ship white')
    panel(p,0,0,2.14,4.27,2.73,1.05,'Gate glass')
    panel(p,0,0,3.175,4.83,3.3,.162,'Galley red')
    panel(p,0,0,3.337,4.64,3.11,.047,'Ship white')
    panel(p,0,0,3.38,1.31,1.3,.25,'Transom blue')
    rail(p,0,0,3.5,0,0,5.1,.064,'Ship white')
    rail(p,0,-.6,4.37,0,.6,4.37,.043,'Ship white')
    p.vertical(0,0,5.01,5.22,.116,'Lantern',n=6)
    rng=Random(1987)
    for s in (-1,1):
        for i in range(5):
            panel(p,(i-2)*1.055,s*1.36,2.14,.078,.141,1.055,'Ship white')
        for i in (-1,0,1):
            panel(p,s*2.146,i*.69,2.14,.146,.082,1.062,'Ship white')
        panel(p,s*2.15,0,2.18,.032,.61,.94,'Warm glass')
        for i in (-1.5,-.5,.5,1.5):
            panel(p,i*1.055,s*1.37,2.19,.938,.038,.932,'Warm glass' if i!=.5 else 'Dove grey')
        panel(p,0,s*1.414,1.47,4.27,.052,.246,'Galley red')
        # Open platforms either side of the wheelhouse.
        for side in (-1,1):
            for u in (2.32,3.61,4.9):
                p.vertical(s*u,side*2.115,.97,1.97,.045,'Ship white',n=5)
            for z in (1.46,1.95):
                rail(p,s*2.32,side*2.115,z,s*4.9,side*2.115,z,.037,'Ship white')
                rail(p,s*4.9,side*2.115,z,s*5.83,side*1.1,z,.037,'Ship white')
            p.vertical(s*5.83,side*1.1,.966,2.,.052,'Ship white',n=5)
            for u in (1.31,4.39):
                lathe(p,s*u,side*2.315,[(.22,.079),(.36,.154),(1.03,.142),(1.13,.067)],'Black hull',7)
            for i in range(12):
                a,b=pi*i/6,pi*(i+1)/6
                rail(p,s*3.62+.358*cos(a),side*2.211,1.67+.358*sin(a),
                     s*3.62+.358*cos(b),side*2.211,1.67+.358*sin(b),.083,'Life orange' if i%3 else 'Ship white')
        for i in range(3):
            for j in range(5):
                if rng.random()<.39: continue
                u,v=s*(2.77+.821*i),.73*(j-2)+rng.uniform(-.116,.116)
                h=rng.uniform(1.4,1.83)
                for a in (-.12,.12):
                    rail(p,u,v+a,1.,u,v+.69*a,1.+.48*h,.081,'Pitch',4)
                p.vertical(u,v,1.+.42*h,1.+.826*h,.204,rng.choice(coats),.257,n=6)
                oval(p,u,v,1.+.901*h,.141,.151,.174,'deab84',6)
                p.vertical(u,v,1.+.924*h,1.+1.01*h,.167,rng.choice(('Marline','Pitch','Buttercream')),.12,n=6)
        lamp('Motława • cabin',xyz(*station(s*2.76,.08,2.63)),4.1,.23,'ffc984').visible_glossy=False
        for u in (-3.4,3.4):
            panel(p,u,s*2.14,1.91,.211,.21,.143,'Lantern')
        for i in range(46):                   # ripples from the screws and narrow bow wash
            t=rng.random()
            u,v=5.65-17.*t,s*(2.4+.047*t+max(0.,t-.34)*2.85+rng.uniform(-.13,.13))
            oval(p,u,v,.061,.104+rng.random()*.237,.091,.045,'Linen',5)
    rail(p,-5.22,-1.61,1.,-5.22,-1.61,3.31,.052,'Ship white')
    tricolour('Motława • ensign',*station(-5.22,-1.61,3.29),1.34*k,['Polish white','Polish red'],axis+.161)
    ob=p.draw('Motława • museum ferry',x,d,0.,yaw)
    ob.scale=(k,)*3


motlawa()


group('22  •  Moorings')
# The landing sites have a break in the handrail for gangways and lines.
p=city_parts()
for s,v,spans in [(1,bank,[(-157,-61),(-24,-6),(6,51),(63,147)]),
                  (-1,island,[(-188,-111),(-105,-69),(-61,-25),(37,86)])]:
    for start,end in spans:
        n=round((end-start)/3.087)
        y=v+s*.461
        for z in (.412,.952):
            rail(p,start,y,z,end,y,z,.064 if z>.5 else .043,'Wrought iron')
        for j in range(n+1):
            x=start+(end-start)*j/n
            p.vertical(x,y,0,1.034,.074,'Wrought iron',n=5)
            p.vertical(x,y,.981,1.116,.093,'Brass',.082,n=6)
    for u in range(-161,151,7):
        if s<0 and u>44: continue
        y=v-s*.631
        panel(p,u,y,-3.127,.437,.621,3.313,'Oak heart')
        panel(p,u,y,.036,.471,.657,.164,'Dark oak')
        panel(p,u,y,-.483,.459,.657,.198,'Iron straps')
        if s>0:
            rail(p,u,y,-.376,u,y-.411,-.376,.1,'Brass')
    for u in (-115,-61,1,52,114) if s>0 else (-107,-67):
        y=v-.738*s
        for j in (-1,1):
            a=u+j*.431
            p.vertical(a,y,-2.831,.614,.079,'Dove grey',n=5)
            rail(p,a,y,.567,a,v+.417*s,.561,.079,'Dove grey')
            p.vertical(a,v+.417*s,.03,.59,.079,'Dove grey',n=5)
        for j in range(7):
            H=-2.416+j*.381
            rail(p,u-.418,y,H,u+.431,y,H,.064,'Dove grey')
draw(p,'Motława • ladders and hardwood fenders')

p=city_parts()
for a,b in [((-15.617,3.471,4.416),(-55.741,bank+1.014,.462)),
            ((13.418,3.117,4.311),(-27.816,bank+.84,.472))]:
    p.tube(aboard(*a),site(*b),.019,'Hemp',n=4)
for x,d,z in [site(-55.741,bank+1.014),site(-27.816,bank+.84),
              cargo(-38.146,17.121,3.67),cargo(46.813,17.121,3.67)]:
    p.vertical(x,d,z-.031,z+.164,.078,'Wrought iron',n=7)
    p.vertical(x,d,z+.139,z+.206,.117,'Wrought iron',n=8)
p.draw('Motława • mooring lines',0,0,0)

group('23  •  Ołowianka')
# Curb bands, benches and an avenue of limes on the lower of the
# two shores. The gap at the right is the museum ship's berth.
riverbank=Random(7911)
p=city_parts()
for s,v,start,end in [(1,bank,-178,135),(-1,island,-206,51)]:
    for y,w,m in [(1.221,.21,'Mortar'),(3.721,.179,'Carved stone'),
                  (8.043,.237,'Mortar'),(8.518,.293,'Stone blocks')]:
        panel(p,(start+end)/2,v+s*y,.011,end-start,w,.026,m)
for y,w,m in [(11.11,4.911,'Stone blocks'),(13.733,.391,'Mortar'),
              (14.446,.316,'Carved stone'),(25.713,.418,'Mortar')]:
    panel(p,-81.1,island-y,.01,253.117,w,.033,m)
draw(p,'Marble tiles • promenades')

p=city_parts()
for i,u in enumerate(range(-186,-27,13)):
    for j in range(4):
        panel(p,u,island-7.617+.191*j,.647,5.346,.166,.173,'Pine')
    for j in range(3):
        panel(p,u,island-7.684,.983+j*.271,5.346,.133,.211,'Walnut')
    for j in (-1,1):
        x=u+j*2.043
        panel(p,x,island-7.727,0,.147,.136,1.682,'Wrought iron')
        panel(p,x,island-7.011,0,.151,.176,.763,'Wrought iron')
        panel(p,x,island-7.363,.534,.212,.976,.189,'Wrought iron')
    if i%3!=1: planter(*site(u+3.653,island-7.131),.235,(i%4)*3)
draw(p,'Ołowianka • benches')
for i in range(13):
    u=-199.347+i*11.712
    if i in (7,8,9,10,11): continue
    x,d,z=site(u,island-18.614)
    tree(x,d,z,riverbank.uniform(2.216,3.118),1.113,i in (4,11))
    if i%3==1: light(*site(u+4.332,island-15.463),1.417,axis)
for j,u in enumerate((-114.73,-107.67,-100.63,-84.43,-77.32,-70.31)):
    cloth='Red cloth' if j<3 else 'Green cloth'
    p=city_parts()
    for k in (-1,1):
        cafe_table(p,0,k*.562,'Oak heart',True)
    umbrella(p,.11,0,1.219,.963,cloth)
    p.draw('Ołowianka • terrace',*site(u,island-19.342),axis)
    if j%3!=1:
        light(*site(u+2.423,island-15.813),1.547,axis)
        planter(*site(u+2.881,island-18.214),.247,(j%4)*3)
petals.flush('Crown clusters • along the promenade')['breeze']=.26
blossoms.flush('Trailing flowers')
leaves_flush()
paths=[]
for j in range(36):
    u=-159.381+j*5.513+riverbank.uniform(-1.091,1.711)
    if u> -21: v=island-riverbank.uniform(4.014,8.012)
    else: v=island-riverbank.choice((4.611,10.787,12.338,5.617))
    paths.append((*site(u,v,.041),riverbank.choice((1,1,2,2,3))))
strollers('Ołowianka • museum visitors',27719,paths,coats,.513)

group('24  •  The maritime museum')
warehouse=(.376,-78.914)
bearing=radians(17.14)
model=.278


def square(x,y,z=0):
    return *move(*warehouse,bearing,x*model,y*model),quay+z*model


def shed(p,label,x,y,z=0,a=0):
    ob=p.draw(label,*square(x,y,z),bearing+a)
    ob.scale=(model,)*3
    return ob


# Brick, half-timber and plaster, individually roofed. The three
# preserved granaries have small openings in deep, load-bearing walls.
bond('Granary brick','cd6841','983c2c',.474,.223)
bond('Granary ochre','f8d183','d4a968',.461,.221)
for j,x in enumerate((-14.344,0.,14.731)):
    w=(13.963,14.271,14.774)[j]
    L=(32.714,31.827,33.628)[j]
    H=(13.182,14.413,12.618)[j]
    rise=(8.417,7.681,9.131)[j]
    roof=['Ochre tiles','Rust tiles','Gate tiles'][j]
    m=['Granary brick','Crème','Granary ochre'][j]
    frame=['Sandstone','Dark oak','Carved stone'][j]
    p=city_parts()
    panel(p,0,0,-.413,w,L,H+.465,m)
    for z,h in [(.073,.729),(H-.362,.415)]:
        panel(p,0,0,z,w+.112,L+.157,h,'Stone blocks' if z<1 else frame)
    frieze(p,0,0,[(H,w+.431,L+.117),(H+rise,.132,L+.228)],roof)
    rail(p,0,-L*.51,H+rise,0,L*.51,H+rise,.117,'Clay ridge')
    for t in (-1,1):
        y=t*L*.5
        polygon(p,[(-w*.5,H-.612),(w*.5,H-.612),(0,H+rise+.11)],y-.18,.361,m)
        for s in (-1,1):
            rail(p,0,y+t*.181,H+rise+.187,s*w*.508,y+t*.181,
                 H+.061,.186,'Clay ridge')
        for k in range(4):
            panel(p,-w*.489,y*.643-k*3.673,H-.911,.731,.223,.573,frame)
    for k in range(5):
        u=w*(k-2)*.181
        for i in range(6):
            if i==0 and k==2: continue
            z=.361+H*(i+.286)/4
            if i==5 and k!=2 or i==4 and k in (0,4): continue
            arch(p,u,-L*.5-.217,z,1.253,1.814,.557,frame,6)
            arch(p,u,-L*.5-.274,z+.114,1.031,1.533,.513,
                 'Warm glass' if (k+3*i+j)%8==2 else 'Embrasure',6)
            panel(p,u,-L*.5-.321,z-.11,1.541,.421,.196,frame)
            if k==2 or not j:
                panel(p,u,-L*.5-.331,z+.143,.073,.112,1.432,'Oak heart')
    y=-L*.5
    arch(p,0,y-.347,.041,2.634,3.543,1.317,frame,8)
    arch(p,0,y-.394,.061,2.217,3.227,1.11,'Oak heart',8)
    for k in (-1,1):
        for z in (.483,1.883):
            panel(p,k*.711,y-.471,z,.693,.143,.143,'Wrought iron')
    panel(p,0,y-.483,3.631,2.471,.419,.563,'Carved stone')
    if j==1:
        for i in range(6):
            z=H*i*.25
            span=w if i<5 else w*(1-H*.25/rise)
            panel(p,0,y-.287,z,span,.346,.267,frame)
            for t in (-1,1):
                panel(p,t*span*.363,y-.278,z, .243,.344,H*.246,frame)
                if i<4:
                    rail(p,t*w*.49,y-.297,z+.172,t*w*.357,y-.297,z+H*.25-.114,
                         .133,frame,4)
        for k in (-.2715,-.09,.09,.2715):
            panel(p,k*w,y-.314,0,.247,.346,H+rise*(1-abs(k)*2),frame)
        for s in (-1,1):
            rail(p,s*w*.491,y-.323,H,0,y-.323,H+rise,.173,frame)
    for i in range(5):
        v=(i-2)*L*.184
        panel(p,-w*.296,v,H+.217,1.813,1.837,rise*.531,m)
        frieze(p,-w*.296,v,[(H+rise*.537,2.141,2.373),(H+rise*.693,2.134,.193)],roof)
        panel(p,-w*.364,v,H+rise*.402,.084,.919,rise*.114,'Embrasure')
    shed(p,'Ołowianka • granary',x,0)
    flood('Ołowianka • lights',xyz(*square(x,-L*.5-4.761,2.714)),14,.681,
          'ffd287',xyz(*square(x,-L*.5,8.441)))
p=city_parts()
for j in range(8):
    for i in range(4):
        y=32.714*(j-3.5)*.117
        arch(p,y,-.124,1.073+3.113*i,1.147,1.716,.466,'Embrasure',6)
        panel(p,y,-.189,.891+3.113*i,1.476,.411,.153,'Carved stone')
shed(p,'Ołowianka • side windows',-21.344,0,0,-pi/2)

# A ship's anchor on a small stone plinth in the court between
# the gables and the flagstones. Its flukes curl towards the stock.
p=city_parts()
panel(p,0,0,-.083,6.547,3.417,.711,'Stone blocks')
panel(p,0,0,.582,6.776,3.716,.316,'Mortar')
panel(p,0,0,.831,5.437,2.731,.647,'Sandstone')
rail(p,0,0,1.287,0,.371,8.011,.316,'Pitch',8)
rail(p,-2.697,.311,6.67,2.614,.311,6.67,.297,'Wrought iron',8)
for s in (-1,1):
    arc=[(0,1.641),(.673,1.818),(1.441,2.183),(2.194,2.849),(2.671,3.847)]
    for (x,z),(X,Z) in zip(arc,arc[1:]):
        rail(p,s*x,0,z,s*X,0,Z,.241,'Pitch')
    polygon(p,[(s*1.917,3.513),(s*2.834,4.729),(s*3.284,3.173)],0,.437,'Pitch')
    oval(p,s*2.687,.317,6.667,.411,.511,.436,'Pitch',6)
for i in range(12):
    a,b=i*pi/6,(i+1)*pi/6
    rail(p,.727*cos(a),.361,8.54+.727*sin(a),.727*cos(b),.361,8.54+.727*sin(b),
         .137,'Wrought iron')
shed(p,'Ołowianka • anchor',.317,-32.813)
for j,x in enumerate((-23.818,-27.617,-31.415)):
    p=city_parts()
    p.vertical(0,0,0,12.873,.137,'Dove grey',.073,n=5)
    oval(p,0,0,12.891,.216,.214,.217,'Leaf gold',6)
    shed(p,'Ołowianka • mast',x,-18.247)
    tricolour('Ołowianka • banner',*square(x,-18.247,12.717),1.037,
              [['Polish white','Polish red'],['Maritime blue','Linen'],
               ['Warm glass','Polish red']][j],bearing+pi+.271)
for s in (-1,1):
    for i in range(4):
        tree(*square(s*24.213,-31.614-i*11.284),riverbank.uniform(2.717,4.211),1.281,i==2)
        light(*square(s*19.413,-27.883-i*11.284),1.813,bearing,power=1.6 if i%2==0 else 0.)
    for j in range(4):
        planter(*square(s*(5.716+j*3.277),-37.614),.347,j*3)
    for j in range(4):
        tree(*square(s*(4.627+j*4.713),-73.761),riverbank.uniform(2.647,3.467),1.163,j==1)
    for x in (3.471,12.417):
        p=city_parts()
        for k in (-1,1):
            cafe_table(p,.764*k,0,'Oak heart',True)
        umbrella(p,0,.311,1.371,1.143,'Teal' if x<9 else 'Red cloth')
        p.draw('Ołowianka • court',*square(s*x,-56.347),bearing)
    leaves_flush()
petals.flush('Crown clusters • anchor court')['breeze']=.273
blossoms.flush('Trailing flowers')
paths=[(*square(x,y),n) for x,y,n in [(3,-27,2),(-6,-21,1),(17,-31,2),
       (-9,-32,2),(-21,-24,1),(-14,-47,3),(5,-63,2),(10,-64,2),(-17,-52,2)]]
strollers('Ołowianka • visitors',31791,paths,coats,.521)

group('25  •  Island streets')
# A staggered orchard beyond the edge of the promenade keeps the
# two shores distinct when viewed across the length of the water.
for i in range(6):
    for j in range(25):
        u=-211.473+j*9.166+riverbank.uniform(-.71,1.31)
        v=island-32.641-i*8.637+riverbank.uniform(-.913,1.17)
        x,d,z=site(u,v)
        X,Y=move(0,0,-bearing,x-warehouse[0],d-warehouse[1])
        if abs(X)<7.526 and Y<6.812 or Y<1.737: continue
        H=min(.127*(-d-36.847)+2.241,riverbank.uniform(2.467,4.711))
        if H<1.717 or abs(x+.13)<7.834 and i<4: continue
        H*=.687 if i<4 else .809
        tree(x,d,z,H,1.172,(i+j)%6==1)
    if i%2: leaves_flush()

district=District('Ołowianka • alleys',31842,.083,clear=(-64.,24.))
for i in range(13):
    for j in range(15):
        x,y=(j-7)*22.471,42.843-i*17.817
        X,D,Z=square(x,y)
        if abs(x)<30 and y> -107 or abs(x)<43 and y> -41: continue
        if abs(x)<63 and -105<y< -39 and (i+2*j)%5==3:
            for k in (-1,1):
                tree(*square(x+4.681*k,y+1.481*k),3.911,1.213,i%3==1)
            continue
        u,v=street(X,D)
        if v>island-92.7 or D< -136 or abs(X)>36.: continue
        cap=.168*(-D-42.243)+2.217*ease((abs(X)-11.137)*.153)
        if (i+2*j)%8==1 or j%6==1 and i%5==3 or D< -101 and j%3==0:
            for k in (-1,1):
                tree(*square(x+k*5.317,y-2.713*k),
                     min(cap,riverbank.uniform(3.831,5.743)),1.277,i%5==0)
            continue
        w=riverbank.uniform(4.237,5.813)
        L=riverbank.uniform(3.531,4.231)
        rise=L*riverbank.uniform(.327,.467)
        H=min(riverbank.uniform(3.681,5.371),cap-rise-.731)
        if H<1.741: continue
        m=riverbank.choice(walls)
        style=riverbank.choice(['gable','front','front','hip'])
        a=bearing+riverbank.uniform(-.063,.039)
        district.house(X,D,Z-.119,w,L,H,round(H/1.213),m,
                       riverbank.choice(tiles),a,style=style,rise=rise,
                       bays=4,dormers=(i+j)%3==1,chimneys=riverbank.randrange(1,3))
        p=city_parts()
        pitch=H/round(H/1.213)
        panel(p,0,0,H-.261,w+.14*pitch,L+.157,.126,'Carved stone')
        roofline=H-.119+.008*pitch
        if style=='front':
            for k in (-1,1):
                rail(p,0,-L*.5-.06,roofline+rise+.017,k*(w*.5+.043*pitch),
                     -L*.5-.06,roofline+.023,.049,'Clay ridge',4)
            rail(p,0,-L*.51,roofline+rise,0,L*.511,roofline+rise,.071,'Kiln red')
        else:
            edge=w*.5-(L*.398 if style=='hip' else 0)
            rail(p,-edge,0,roofline+rise,edge,0,roofline+rise,.064,'Clay ridge')
        for k in range(4):
            Q=w*(k-1.5)/4
            V=H-.119-.77*pitch
            panel(p,Q,-L*.5-.047,V-.07,.613,.139,.081,'Carved stone')
            pane(p,Q,-L*.5-.024,V,.043,.529*pitch,'Casement')
            if j%3==0:
                for s in (-1,1):
                    pane(p,Q+s*.344,-L*.5-.041,V,.158,.539*pitch,'Blue shutters')
        p.draw('Ołowianka • cornices',X,D,Z,a)
        if i%3==0 and j%2:
            light(*square(x,y-9.181),1.637,bearing,power=1.5 if j%4==1 else 0.)
leaves_flush()

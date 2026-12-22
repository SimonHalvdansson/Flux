"""Kalemegdan • the upper town above the confluence.

The stone curtains sit on three distinct levels. Their actual footings,
stairs and parapets follow the bastions, leaving the river and the bend of
the western shore visible from both sides of the camera's travel.
"""
from math import atan2, hypot, radians
from random import Random
from city_districts import District
from city_plots import Plots, fit_plot
from civic import lathe
from hillside import TreeSpan, aim_camera, color, foliage, key, moments

incline=12.1
distance=261.5
aim_camera(xyz(0,-distance*cos(radians(incline)),8.06+distance*sin(radians(incline))),incline)
upper,middle,apron=7.17,4.656,2.088
garden=Random(204)
mason=Random(584)


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def panel(p,shape,y,depth,m,side=False):
    """Extrude a profile along the depth axis, or across the building."""
    n=len(shape)
    if (sum(x*shape[(i+1)%n][1]-z*shape[(i+1)%n][0] for i,(x,z) in enumerate(shape))<0)!=side:
        shape=shape[::-1]
    vs=[(d,x,z) if side else (x,d,z) for d in (y-depth/2,y+depth/2) for x,z in shape]
    fs=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
    p.add(vs,fs+[(i,i+n,n+(i+1)%n,(i+1)%n) for i in range(n)],m)


def bar(p,x,z,X,Z,y,w,t,m,side=False):
    k=.5*w/hypot(X-x,Z-z)
    a,b=k*(Z-z),k*(x-X)
    panel(p,[(x+a,z+b),(X+a,Z+b),(X-a,Z-b),(x-a,z-b)],y,t,m,side)


def cap(p,x,y,z,w,d,h,top,depth,m):
    vs=[(x+a*u/2,y+b*v/2,H) for u,v,H in [(w,d,z),(top,depth,z+h)] for b in (-1,1) for a in (-1,1)]
    p.add(vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)


def course(p,x,d,z,r,h,R,m,n=8):
    vs=[(x+k*sin((2*i+1)*pi/n),d-k*cos((2*i+1)*pi/n),v) for k,v in ((r,z),(R,z+h)) for i in range(n)]
    fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    p.add(vs,fs+[tuple(reversed(range(n))),tuple(range(n,n*2))],m)


def ellipsoid(p,x,d,z,w,l,h,m,n=8):
    shape=[(-1,.217),(-.624,.784),(.041,1),(.676,.741),(1,.217)]
    vs=[(x+w*k*sin(i*2*pi/n),d+l*k*cos(i*2*pi/n),z+h*v) for v,k in shape for i in range(n)]
    fs=[(i,i+n,(i+1)%n+(i//n+1)*n,(i+1)%n+i//n*n) for i in range((len(shape)-1)*n)]
    p.add(vs,fs+[tuple(range(n)),tuple(reversed(range(len(vs)-n,len(vs))))],m)


def smooth(u):
    u=min(1,max(0,u))
    return u*u*(3-2*u)


def interpolate(controls,t):
    """Cubic Hermite interpolation with the local spacing of the survey points."""
    def slope(i):
        a,b=controls[max(0,i-1)],controls[min(len(controls)-1,i+1)]
        return (b[1]-a[1])/(b[0]-a[0])
    if t<=controls[0][0]:
        return controls[0][1]
    for i,((u,x),(v,y)) in enumerate(zip(controls,controls[1:])):
        if t<=v:
            f=(t-u)/(v-u)
            return x+(y-x)*smooth(f)+f*(1-f)*(v-u)*((1-f)*slope(i)-f*slope(i+1))
    return controls[-1][1]


group('09  •  Sava and Danube')
surface('Park lawn','849746',.826,texture=('4c6d33',(.374,.361,.567),.013))
surface('Fresh grass','98ad48',.862,texture=('667738',(.861,.367,.22),.014))
surface('Woodland floor','4b622c',.89,texture=('2b461d',(.39,.431,.94),.016))
surface('To the river','988969',.711,texture=('625740',(2,2,.643),.023))
surface('Gravel walk','ceae88',.813,texture=('a38a64',(8,7,3),.019))
surface('Terrace stones','e7d0b4',.78,texture=('c3b29a',(3,4,1),.014))
surface('Old joints','826f5a',.748,texture=('51483c',(1,1,2),.014))
surface('Foundation','886f58',.723,texture=('453e34',(2,2,3),.016))
surface('Bastion trim','e1c9a5',.717,texture=('a48d6f',(3,4,2),.013))
surface('Aged brick','a45837',.771,texture=('613524',(3,3,5),.017))
surface('Moulding','e4bd87',.639,texture=('b0855e',(7,5,2),.011))
surface('Lintel','bcb09e',.723,texture=('746758',(1,2,4),.017))
surface('Embrasure','201c1d')
surface('Tile roof','cb5934',.64,texture=('912c20',(4,5,8),.021))
surface('Pantile','e8783c',.63,texture=('a84c2d',(2,3,4),.017))
surface('Wrought iron','2a2b32',.316,.629,('151418',(3,5,4),.012))
surface('Oiled oak','81472b',.573,texture=('402516',(6,7,.74),.012))
surface('Candlelight','ffe3a8',.24,.119,glow=5.513)
surface('Spring plaster','ffedc5',.719,texture=('ddc39c',(2,3,3),.011))
surface('Lime plaster','f5deaa',.736,texture=('a57d5c',(1,2,3),.019))
surface('Pale marble','fff6e3',.496,texture=('ddcdb3',(3,3,.51),.006))
surface('Carved marble','d8c4a7',.556,texture=('ab9679',(2,4,.74),.008))
surface('Bronze','4b7664',.447,.539,('1e3634',(2,3,7),.007))
surface('Dark bronze','344d46',.419,.611,('1b2825',(2,4,3),.006))
surface('Gilt','febe4e',.248,.731)
surface('Old copper','3f695d',.493,.434,('263d37',(3,4,3),.011))
surface('Verdigris','5c977f',.426,.348,('316254',(3,2,5),.007))
surface('Slate roof','515563',.413,.47,('252838',(2,2,7),.014))
ashlar=[]
for i,(shade,body) in enumerate([('827161','b49c7c'),('88725d','c3a383'),('9b7c64','d2b38f'),
                                ('937b5e','c4a97e'),('a18165','d7b088'),('8b7c70','bcac9d'),
                                ('8f6d59','c68f65'),('785949','946551')]):
    ashlar.append(surface('Kalemegdan stone '+str(i),body,.743,texture=(shade,(2,3,2),.021)))

tree=material('Fjord').node_tree
water_shader=tree.nodes['Principled BSDF']
tree.nodes['Bump'].inputs['Distance'].default_value=.024
water_shader.inputs['Roughness'].default_value=.103
water_shader.inputs['Metallic'].default_value=.493
tones=water_shader.inputs['Base Color'].links[0].from_node.color_ramp
tones.elements[0].color=color('1d4054')
tones.elements[1].color=color('547c87')


def danube(i,j):
    d=j*.173-119
    x=(i-161)*.292*(1+d/distance)
    wind=.659*cos(d*.518+x*.727)+.591*sin(.71*x-.33*d)
    z=.016*sin(.619*x+1.778*d+wind)+.009*cos(1.46*x-2.82*d+.713*wind)
    z+=.006*sin(6.93*d+1.45*x+wind)+.0024*cos(13.21*d+2.618*x)
    return xyz(x,d,z)


# End the water inside the opposite bank, beyond even its deepest inlet.
# Carrying it over the back slope leaves a second waterline in the skyline.
grid_mesh('Confluence',322,950,danube,'Fjord')
curve=[(-124,-43),(-77,-38.75),(-47,-28.5),(-29,-17.1),(-21,-13.1),
       (-12,-9.21),(-6,-7.516),(1,-7.21),(9,-6.724),(14,-6.37),
       (18,-4.04),(22,-1.72),(26,3.852),(30,13.42),(36,41.689),(39,57.14)]


def edge(d):
    return interpolate(curve,d)+.164*cos(1.182*d)+.112*sin(2.34*d)


def lawn(x,d):
    # At the gate the walk is level with the threshold. Further down the
    # slope it follows the contours of a wooded knoll above the river.
    e=x-edge(d)
    h=.497*sin(.22*x+.117*d)+.378*sin(.28*d-.082*x)+.072*sin(.794*d-.617*x)
    variation=smooth((-d-10)/11)+smooth((x-11)/8)*smooth((d+10)/6)
    z=apron+variation*h+.34*smooth((-d-23)/19)
    z+=2.371*smooth((x-16)/12)*smooth((d+11)/14)*smooth((35-d)/11)
    z-=.718*smooth((d-12)/12)*smooth((9-x)/11)
    return -.644+(z+.644)*smooth((e+.421)/3.84)


def meadow(i,j):
    d=-114+j*.5
    u=i/280
    x0=edge(d)-.638
    x=x0+(68-x0)*(.161*u+.839*u**1.56)
    return xyz(x,d,lawn(x,d))


grid_mesh('Bank',280,306,meadow,'Park lawn')


def across(x):
    return 34.93+5.11*sin(.036*x)+1.749*cos(.141*x)+.233*sin(.92*x)


def north(x,d):
    return -.476+smooth((d-across(x)+.481)/3.117)*(1.511+.126*sin(x*.688))-2.814*smooth((d-50)/9)


def opposite(i,j):
    x=i*.5-68
    d=across(x)-.663+j*.306
    return xyz(x,d,north(x,d))


grid_mesh('Bank',272,92,opposite,'Woodland floor')


def island_edge(d):
    return interpolate([(-114,-52),(-61,-41),(-33,-34),(-14,-34.35),(-5,-27.84),
                        (3,-21.83),(9,-15.24),(14,-13.21),(19,-13.91),
                        (23,-15.86),(26,-21.21),(28,-34.432),(29,-55)],d)+.153*sin(d*1.34)


def island_z(x,d):
    u=(island_edge(d)-x+.71)/3.131
    return -.48+smooth(u)*(1.376+.312*cos(.21*x+.689*d)+.088*sin(d*2+x))


def island(i,j):
    d=-114+j*.5
    x0=island_edge(d)+.82
    x=x0-(x0+68)*(1-i/140)**1.26
    return xyz(x,d,island_z(x,d))


grid_mesh('Shore',140,286,island,'Woodland floor')

group('10  •  Kalemegdan • curtains and bastions')
city_bond(material('Aged brick'))
city_bond(material('Foundation'),True)
city_bond(material('Bastion trim'),True)
# The south curtain has a notch for the vaulted gate passage.
gate=2.124
face=-6.876
bastion=[(-6.244,1.319),(-5.012,-2.99),(-5.912,-8.73),(-2.931,-9.616),(-.354,face),
         (.708,face),(.708,-3.42),(3.54,-3.42),(3.54,face),(4.97,face),(7.341,-7.146),
         (11.897,-6.286),(13.233,-4.31),(16.99,3.9),(15.21,15.13),(6.31,19.2),
         (-2.086,18.893),(-4.431,14.236)]
citadel=[(-4.585,3.7),(-3.9,2.35),(-2.1,1.17),(.11,.449),(3.731,.875),(6.411,.54),
         (7.05,2.891),(10.771,2.697),(13.226,4.717),(12.802,10.176),(4.421,15.641),
         (2.627,17.519),(-2.766,16.24),(-3.351,11.453),(-4.856,9.433)]


def margins(points):
    """Unit offsets of the corners, so the tapered masonry meets cleanly."""
    normals=[]
    for i,(x,d) in enumerate(points):
        X,D=points[(i+1)%len(points)]
        h=hypot(X-x,D-d)
        normals.append(((D-d)/h,(x-X)/h))
    vectors=[]
    for i,(u,v) in enumerate(normals):
        a,b=normals[i-1]
        k=1/(1+a*u+b*v)
        vectors.append(((a+u)*k,(b+v)*k))
    return vectors


def fill(p,points,z0,z1,m):
    n=len(points)
    vs=[(x,d,z) for z in (z0,z1) for x,d in points]
    fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    p.add(vs,fs+[tuple(reversed(range(n))),tuple(range(n,2*n))],m)


def curtain(plan,foot,height,batter,gatehouse=False):
    p=city_parts()
    n=len(plan)
    spread=margins(plan)
    if gatehouse:
        spread[4:10]=[(0,0)]*6
    else:
        spread[4:6]=[(0,0)]*2

    def corner(i,z,offset):
        dx,dd=spread[i%n]
        x,d=plan[i%n]
        r=batter*max(0,height-z)+offset
        return x+r*dx,d+r*dd,z

    vs=[corner(i,h,0) for h in (foot,height) for i in range(n)]
    p.add(vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+
          [tuple(reversed(range(n)))],'Foundation')
    p.add(vs[n:],[tuple(range(n))],'Fresh grass')

    for i,(x,d) in enumerate(plan):
        X,D=plan[(i+1)%n]
        length=hypot(X-x,D-d)
        omitted=(gatehouse and i in (5,6,7)) or (not gatehouse and i==4)
        if omitted:
            continue

        def slab(z0,z1,outer,inner,m,t0=0,t1=1):
            vs=[]
            for z in (z0,z1):
                for offset in (outer,inner):
                    a,b,_=corner(i,z,offset)
                    U,V,_=corner(i+1,z,offset)
                    for t in (t0,t1):
                        vs.append((a+(U-a)*t,b+(V-b)*t,z))
            p.add(vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m)

        slab(height-.241,height-.14,.12,-.176,'Lintel')
        slab(height-.15,height+.035,.195,-.416,'Bastion trim')
        iron=(not gatehouse and i in (0,1,2,3,4,13,14)) or (gatehouse and i in (0,1,2,3,10))
        if iron:
            # Rails run right through the gate posts. Use solid stone at
            # the overlooks and black iron between, above the grass.
            count=max(1,round(length/.984))
            for j in range(count+1):
                t=j/count
                if j in (0,count):
                    a,b=x+(X-x)*t,d+(D-d)*t
                    p.block(a,b,height+.387,.347,.347,.71,'Bastion trim')
                    p.block(a,b,height+.769,.413,.413,.091,'Moulding')
                else:
                    slab(height,height+.676,.027,-.042,'Wrought iron',t-.029/length,t+.029/length)
            for j in range(1,5*count):
                if j%5:
                    t=j/(5*count)
                    slab(height+.107,height+.627,.011,-.016,'Wrought iron',t-.012/length,t+.012/length)
            for h in (.123,.599,.666):
                slab(height+h-.013,height+h+.017,.038,-.038,'Wrought iron')
        else:
            slab(height,height+.449,.044,-.357,'Bastion trim')
            slab(height+.447,height+.539,.091,-.41,'Moulding')
        # Keep the back curtains quiet. Every visible face is laid in
        # uneven courses with varied stone widths and slight relief.
        if (gatehouse and 14<=i<=16) or (not gatehouse and 9<=i<=12):
            continue
        z0=max(foot,.483 if gatehouse and i in (0,1,2,17) else apron-.264 if gatehouse else foot)
        count=max(1,round((height-.221-z0)/.262))
        H=(height-.221-z0)/count
        for j in range(count):
            low=z0+j*H+.009
            t0=0
            while t0<1:
                width=mason.uniform(.332,.772)
                if not t0 and j%2:
                    width*=.599
                t1=t0+width/length
                if t1>1-.17/length:
                    t1=1
                m=mason.choice(ashlar[:7]+ashlar[:4])
                slab(low,low+H-.015,mason.uniform(.037,.078),-.044,m,
                     t0+(.009/length if t0 else 0),t1-(.007/length if t1<1 else 0))
                t0=t1
    p.draw('Lower town' if gatehouse else 'Upper town',0,0,0)


curtain(bastion,-.183,middle,.202,True)
curtain(citadel,middle-.116,upper,.274)
# Open flight between the projecting bastions. The upper curtain at this
# notch is straight, and each step reaches down to the lower walk.
p=city_parts()
for i in range(15):
    y=.074-(i+.5)*.246
    h=upper-i*(upper-middle)/15
    p.block(0,y,(middle+h)/2-.062,1.765,.258,h-middle+.124,'Terrace stones')
    for s in (-1,1):
        p.block(s*.947,y,(middle+h)/2+.042,.232,.254,h-middle+.21,'Bastion trim')
p.draw('Stair • inner walk',5.074,.707,0,-.125)


def arch(p,x,z,r,h,y,t,m,steps=16):
    loop=[(x-r,z-h),(x+r,z-h)]+[(x+r*cos(i*pi/steps),z+r*sin(i*pi/steps)) for i in range(steps+1)]
    panel(p,loop,y,t,m)


def archway():
    p=city_parts()
    w,H,r=1.686,3.11,.897
    spring=1.483
    outer=1.19
    depth=3.378
    for s in (-1,1):
        p.block(s*(r+w)/2,(depth-.209)/2,H/2,w-r,depth+.209,H,'Aged brick')
        p.block(s*(outer+r)/2,-.197,spring/2,outer-r,.238,spring,'Lintel')
        for j in range(6):
            p.block(s*1.059,-.306,(j+.5)*spring/6,.337,.116,spring/6-.011,ashlar[(j+1)%4])
        p.block(s*1.064,-.287,spring,.397,.285,.099,'Bastion trim')
        p.block(s*1.438,-.226,H*.5,.273,.21,H,'redbrick')
        p.block(s*1.438,-.283,.149,.448,.36,.298,'Lintel')
        p.block(s*1.438,-.271,H-.267,.411,.278,.137,'Bastion trim')
        p.block(s*1.436,-.394,1.614,.077,.43,.082,'iron')
        p.block(s*1.436,-.575,1.62,.149,.157,.357,'Candlelight')
        for z in (1.426,1.801):
            p.block(s*1.436,-.575,z,.211,.209,.061,'Wrought iron')
        lamp('Gate lamp',xyz(gate+s*1.439,face-.825,apron+1.599),21,.327,'ffac4a')

    for i in range(19):
        a=i*pi/19
        b=(i+1)*pi/19
        u,v=r*cos(a),r*cos(b)
        z,Z=spring+r*sin(a),spring+r*sin(b)
        panel(p,[(u,z),(u,H),(v,H),(v,Z)],(depth-.21)/2,depth+.21,'Aged brick')
        R=outer+(.089 if i==9 else 0)
        loop=[(c*cos(t),spring+c*sin(t)) for c,t in [(r,a),(R,a),(R,b-.011),(r,b-.011)]]
        panel(p,loop,-.271,.259 if i==9 else .188,ashlar[(i+3)%5])
    p.block(0,depth*.5,-.026,2*r,depth+.291,.14,'Terrace stones')
    arch(p,0,spring,r,spring,depth-.14,.176,'Embrasure')
    for i in range(13):
        x=(i-6)*.127
        H0=spring+sqrt(.836**2-x*x)
        p.block(x,depth-.242,H0*.5,.119,.118,H0,'Oiled oak')
    for z in (.433,1.21,1.739):
        p.block(0,depth-.363,z,1.549,.113,.077,'Wrought iron')
    for j,(z,h,m) in enumerate([(H-.103,.16,'Lintel'),(H+.046,.127,'Moulding'),(H+.164,.112,'Bastion trim')]):
        p.block(0,.654,z,3.672+j*.057,2.163+j*.037,h,m)
    p.block(0,-.383,2.799,.771,.09,.324,'Bastion trim')
    p.block(0,-.459,2.814,.263,.089,.217,'Moulding')
    p.vertical(0,1.411,2.107,2.436,.034,'Wrought iron')
    p.vertical(0,1.411,1.907,2.19,.134,'Candlelight',.082,n=6)
    p.draw('Vault • the stone gate',gate,face,apron)
    lamp('In the tunnel',xyz(gate,face+.924,apron+1.693),28,.448,'ffa443')


archway()

group('11  •  Walls of the old town')
def octagon(x,d,z):
    p=city_parts()
    body=city_bond(surface('Tower stone','cbaf86',.748,texture=('846c58',(2,2,3),.021)),True)
    for low,r,r2,h,m in [(-.511,1.978,1.896,.724,'Foundation'),(.211,1.889,1.564,2.904,body),
                         (3.097,1.638,1.608,.136,'Moulding'),(3.231,1.55,1.524,1.247,body),
                         (4.457,1.621,1.713,.186,'Lintel'),(4.641,1.67,1.67,.827,'Aged brick'),
                         (5.453,1.713,1.771,.122,'Moulding'),(5.564,1.829,1.827,.095,'Oiled oak'),
                         (5.655,1.869,.172,.937,'Tile roof'),(6.572,.214,.099,.133,'Pantile')]:
        course(p,0,0,low,r,h,r2,m)
    for j in range(8):
        a=j*pi/4
        q=city_parts()
        for k in (-1,1):
            q.block(.341*k,-1.424,4.376,.18,.297,.254,'Bastion trim')
            q.block(.341*k,-1.469,4.484,.26,.33,.083,'Moulding')
        for y,h,r,v in [(-1.604,1.323,.099,.619),(-1.424,3.856,.213,.491),(-1.552,5.018,.38,.292)]:
            q.block(0,y,h,r,.095,v,'Embrasure')
            q.block(.019,y-.046,h-.137*v,r*.588,.029,v*.629,'honey' if j in (7,2) else 'smoke')
            for s in (-1,1):
                q.block(0,y-.038,h+s*(v*.5+.046),r+.173,.14,.099,'Lintel')
        for level in range(1,6):
            u=level/6
            r=1.869+(.169-1.869)*u
            q.block(0,-r*cos(pi/8),5.647+u*.937,2*r*sin(pi/8),.046,.026,'Pantile')
        p.tube((1.869*sin(a+pi/8),-1.869*cos(a+pi/8),5.655),(0,0,6.693),.042,'Pantile',.027)
        q.draw('Bastion • cannon slits',x,d,z,a)
    p.vertical(0,0,6.588,6.867,.041,'Old copper',n=7)
    p.draw('Octagonal tower',x,d,z)
    lamp('Clay roof',xyz(x+1.319,d-3.482,z+7.389),91,1.654,'ffd19a',xyz(x,d,z+5.811))
    lamp('Stone flood',xyz(x-2.31,d-3.758,z+.358),227,2.22,'ffbb78',xyz(x,d-1.031,z+3.141))


def clock(x,d):
    p=city_parts()
    # Stepped plaster octagon with one clock on each of the four
    # cardinal faces and a pierced gallery beneath the baroque roof.
    layers=[(-.092,.938,.894,.376,'Bastion trim'),(.271,.881,.852,2.121,'Spring plaster'),
            (2.381,.931,.912,.133,'Moulding'),(2.502,.892,.892,1.258,'Spring plaster'),
            (3.74,.942,.973,.192,'Moulding'),(3.922,.912,.812,.132,'Slate roof'),
            (4.05,.761,.714,.818,'Lime plaster'),(4.85,.853,.909,.142,'Spring plaster'),
            (4.98,.943,.642,.236,'Slate roof'),(5.21,.642,.401,.483,'Slate roof'),
            (5.69,.402,.213,.213,'Slate roof'),(5.89,.213,.072,.299,'Old copper')]
    for low,r,R,h,m in layers:
        course(p,0,0,low,r,h,R,m)
    for j in range(8):
        q=city_parts()
        a=j*pi/4
        for s in (-1,1):
            q.block(.279*s,-.717,1.349,.102,.19,2.082,'Moulding')
            q.block(.218*s,-.643,4.462,.084,.087,.795,'Spring plaster')
        arch(q,0,1.537,.133,.687,-.797,.112,'Embrasure',7)
        arch(q,0,4.605,.137,.388,-.677,.081,'Embrasure',7)
        for j1 in range(3):
            q.block(0,-.853,1.067+j1*.138,.197,.044,.072,'honey')
        if j%2==0:
            q.tube((0,-.768,3.135),(0,-.888,3.135),.386,'Moulding',n=24)
            q.tube((0,-.878,3.135),(0,-.916,3.135),.334,'Slate roof',n=24)
            q.tube((0,-.902,3.135),(0,-.941,3.135),.299,'Spring plaster',n=24)
            for i in range(12):
                X,Z=sin(i*pi/6),cos(i*pi/6)
                bar(q,.206*X,3.135+.206*Z,.286*X,3.135+.286*Z,-.95,.042,.037,'iron')
            for t,r in [(10.5*pi/6,.183),(pi,.249)]:
                bar(q,0,3.135,r*sin(t),3.135+r*cos(t),-.965,.044,.041,'Wrought iron')
            q.tube((0,-.965,3.135),(0,-1.005,3.135),.046,'Gilt',n=8)
        q.draw('Sahat • gallery',x,d,upper,a-.217)
        for h,r,R,H,m in layers[-4:]:
            p.tube((r*sin(a+pi/8),-r*cos(a+pi/8),h),(R*sin(a+pi/8),-R*cos(a+pi/8),h+H),
                   .022,'Old copper',.019,n=5)
    p.vertical(0,0,6.144,6.62,.051,'Old copper',.023,n=7)
    ellipsoid(p,0,0,6.303,.134,.134,.146,'Gilt')
    p.draw('Sahat tower',x,d,upper,-.217)
    lamp('Clock flood',xyz(x+1.157,d-2.711,upper+1.721),96,1.418,'ffdb99',xyz(x,d,upper+3.01))


octagon(7.857,-5.572,apron)
clock(10.281,7.746)
city_house(7.478,6.532,upper,3.019,3.083,1.81,'Lime plaster','hip',-.176,
           floors=1,bays=3,roof_h=1.202,roof_mat='Tile roof',detail=1,slate_dormers=True)
city_house(9.531,10.641,upper,5.487,2.13,2.47,'Spring plaster','hip',-.391,
           floors=2,bays=4,roof_h=1.071,roof_mat='tile',detail=1,slate_dormers=True)


group('12  •  Pobednik')
base_x,base_d=-2.219,4.391
p=city_parts()
# Broad diorite plinth, dressed marble base, tapering Doric shaft.
for z,w,h,m in [(.021,3.21,.14,'Carved marble'),(.159,2.939,.14,'Terrace stones'),
                (.298,2.678,.138,'Carved marble'),(.43,1.699,.161,'Pale marble'),
                (.576,1.543,.264,'Carved marble'),(.831,1.484,.377,'Pale marble'),
                (1.199,1.612,.118,'Carved marble'),(1.316,1.347,.152,'Pale marble')]:
    p.block(0,0,z+.5*h,w,w,h,m)
for j in range(16):
    t=j*pi/8
    r=.462
    P=(r*cos(t),r*sin(t),1.631)
    Q=(.338*cos(t),.338*sin(t),5.168)
    p.tube(P,Q,.048,'Pale marble',.032,n=7)
for z,h,r,R,m in [(1.453,.109,.612,.596,'Carved marble'),(1.553,.067,.553,.56,'Pale marble'),
                  (1.617,.069,.554,.476,'Carved marble'),(1.681,3.486,.468,.353,'Pale marble'),
                  (5.157,.097,.392,.418,'Carved marble'),(5.236,.123,.407,.557,'Pale marble')]:
    p.vertical(0,0,z,z+h,r,m,R,n=24)
p.block(0,0,5.407,1.176,1.176,.151,'Pale marble')
p.block(0,0,5.553,.878,.878,.151,'Carved marble')
p.block(0,0,5.667,.767,.732,.092,'Dark bronze')
p.draw('The Victor • Doric column',base_x,base_d,upper,-.293)
lamp('Overlook',xyz(-4.143,2.88,upper+1.079),136,1.213,'ffd890',xyz(base_x,base_d,upper+4.351))
lamp('Bronze light',xyz(-1.683,2.947,upper+4.197),139,1.223,'ffc772',xyz(base_x,base_d,upper+6.214))

# Cast the figure, sword and falcon in patinated bronze. In profile, the
# bird rests on the outstretched left arm, well clear of the face.
p=city_parts()
for s in (-1,1):
    foot=(s*.168,s*.084,.057)
    knee=(s*.127,s*.043-.022,.451)
    hip=(s*.096,0,.883)
    ellipsoid(p,foot[0]-.043,foot[1],.059,.148,.082,.053,'Dark bronze')
    p.tube(foot,knee,.046,'Bronze',.082)
    p.tube(knee,hip,.082,'Bronze',.128)
    ellipsoid(p,*knee,.086,.084,.087,'Bronze',7)
ellipsoid(p,0,0,.937,.206,.162,.176,'Dark bronze')
for z,h,r,R in [(.943,.168,.149,.146),(1.081,.277,.138,.232),(1.338,.093,.222,.146)]:
    p.vertical(0,0,z,z+h,r,'Bronze',R,n=9)
p.tube((0,0,1.351),(-.037,-.008,1.538),.102,'Bronze',.075)
ellipsoid(p,-.067,-.008,1.608,.112,.106,.149,'Bronze',9)
ellipsoid(p,-.036,.001,1.667,.127,.118,.104,'Dark bronze')
p.tube((-.137,-.028,1.607),(-.203,-.052,1.588),.044,'Bronze',.02)
for s,elbow,hand in [(-1,(-.321,-.183,1.171),(-.588,-.136,1.393)),
                     (1,(.269,.069,1.102),(.266,-.022,.896))]:
    arm=(.167*s,.091*s,1.334)
    ellipsoid(p,*arm,.113,.089,.11,'Bronze')
    p.tube(arm,elbow,.091,'Bronze',.069)
    p.tube(elbow,hand,.07,'Bronze',.046)
    ellipsoid(p,*hand,.07,.061,.073,'Bronze')
p.tube((.266,-.022,1.03),(.326,-.028,.089),.036,'Dark bronze',.022)
p.block(.278,-.028,.803,.216,.041,.039,'Bronze')
p.tube((-.594,-.121,1.42),(-.608,-.121,1.532),.033,'Bronze',.047)
p.tube((-.467,-.114,1.392),(-.653,-.122,1.656),.037,'Dark bronze',.078)
ellipsoid(p,-.619,-.12,1.593,.113,.067,.128,'Bronze')
ellipsoid(p,-.699,-.119,1.692,.061,.058,.058,'Bronze')
p.tube((-.716,-.121,1.693),(-.798,-.121,1.675),.03,'Dark bronze',.014)
p.draw('The Victor • falcon and sword',base_x,base_d,upper+5.696,.172).scale=(1.054,1.054,1.054)

group('13  •  The church on Vračar')
def cross(p,x,d,z,h):
    p.vertical(x,d,z,z+h,.033*h+.013,'Gilt',n=6)
    p.block(x,d,z+.71*h,.644*h,.062*h+.02,.083*h+.019,'Gilt')


def dome(p,x,d,z,r,central=False):
    # Copper shells are rings of gradually shallower pitch. Seam ribs
    # follow the same rings and end under a real gilt cupola finial.
    n=32 if central else 16
    rings=[(-.107,1.054),(0,1.057),(.048,1.013),(.248,.973),(.507,.854),
           (.679,.696),(.818,.488),(.922,.204),(.937,.093)]
    course(p,x,d,z-.107*r,r*1.054,.107*r,r*1.057,'Old copper',n)
    # Loft a single shell so the patina shades continuously over each rib.
    first=len(p.fs)
    lathe(p,x,d,[(z+v*r,u*r) for v,u in rings[1:]],'Verdigris',n,pi/n-pi/2)
    p.shells.extend(range(first,len(p.fs)-2))
    if central:
        for i in range(0,n,2):
            a=(2*i+1)*pi/n
            X,Y=sin(a)*r,-cos(a)*r
            for (v,u),(V,U) in zip(rings[1:],rings[2:]):
                p.tube((x+X*(u+.006),d+Y*(u+.006),z+r*v),
                       (x+X*(U+.006),d+Y*(U+.006),z+r*V),r*.014,'Old copper',n=5)
    p.vertical(x,d,z+.905*r,z+1.016*r,r*.123,'Gilt',r*.061,n=8)
    cross(p,x,d,z+1.01*r,.936 if central else .349)


def church(x,d):
    p=city_parts()
    p.shells=[]
    s=-.196
    z=.686
    for dz,w,l,h,m in [(-1.46,8.12,7.621,1.721,'Carved marble'),(.232,7.783,7.132,.151,'Pale marble'),
                       (.383,6.937,4.248,2.153,'Spring plaster'),(2.504,7.073,4.363,.136,'Carved marble'),
                       (2.631,7.266,4.637,.156,'Old copper'),(.373,4.183,6.667,2.581,'Pale marble'),
                       (2.946,4.371,6.832,.186,'Carved marble'),(3.082,4.46,6.936,.112,'Verdigris'),
                       (2.757,4.451,4.311,1.114,'Pale marble')]:
        p.block(0,0,dz+.5*h,w,l,h,m)
    # Four tunnel vaults meet beneath the central drum. Accent the
    # semicircular west window with radial marble voussoirs.
    for s1 in (-1,1):
        arch(p,0,2.77,1.836,1.151,s1*2.517,1.521,'Pale marble')
        for i in range(13):
            a=i*pi/13
            b=(i+1)*pi/13
            loop=[(r*cos(t),2.77+r*sin(t)) for r,t in [(1.799,a),(1.891,a),(1.891,b),(1.799,b)]]
            panel(p,loop,s1*2.58,1.596,'Verdigris')
            panel(p,loop,s1*2.567,1.613,'Verdigris',True)
        for s2 in (-1,1):
            u,v=s1*2.593,s2*2.143
            for low,r,h,R,m in [(.347,.874,2.773,.874,'Pale marble'),(3.118,.94,.149,.933,'Carved marble'),
                                (3.262,.739,.677,.738,'Pale marble'),(3.929,.775,.137,.746,'Spring plaster')]:
                course(p,u,v,low,r,h,R,m)
            for j in range(8):
                a=j*pi/4
                q=city_parts()
                for h,m in [(1.056,'cool'),(2.436,'curtain'),(3.536,'amber')]:
                    arch(q,0,h+.152,.115,.337,-.664 if h>3 else -.806,.083,m,6)
                q.draw('Sava • bell towers',*move(x,d,s,u,v),z,s+a)
            dome(p,u,v,4.113,.771)
    for low,r,h,R,m in [(3.679,2.221,.214,2.265,'Carved marble'),(3.877,2.171,.467,2.171,'Spring plaster'),
                        (4.321,2.087,.132,2.143,'Carved marble'),(4.438,1.857,.691,1.856,'Pale marble'),
                        (5.11,1.937,.154,1.981,'Carved marble')]:
        course(p,0,0,low,r,h,R,m,16)
    for i in range(16):
        q=city_parts()
        arch(q,0,4.907,.179,.404,-1.841,.148,'amber' if i%3 else 'curtain',8)
        q.block(.314,-1.829,4.819,.097,.151,.714,'Carved marble')
        q.block(0,-1.929,4.718,.046,.047,.487,'bronze')
        q.draw('Sava • drum',x,d,z,s+i*pi/8)
    dome(p,0,0,5.248,1.857,True)
    for dx in (-1.726,1.726):
        p.block(dx,-3.329,1.753,.223,.277,2.719,'Carved marble')
    for j in range(-2,3):
        u=.512*j
        arch(p,u,1.446,.21,1.177,-3.381,.146,'amber' if j in (-1,1) else 'smoke',8)
        arch(p,u,3.81-.168*j*j,.164,1.451-.168*j*j,-3.312,.106,'cool',8)
        p.block(u,-3.376,2.858,.049,.054,.937,'Spring plaster')
    for j in range(15):
        a=j*pi/15
        b=(j+1)*pi/15
        loop=[(r*cos(t),2.612+r*sin(t)) for r,t in [(1.418,a),(1.626,a),(1.626,b-.014),(1.418,b-.014)]]
        panel(p,loop,-3.352,.108,'Carved marble')
    p.block(0,-3.327,1.947,3.717,.492,.159,'Carved marble')
    p.block(0,-3.372,2.094,3.899,.563,.142,'Old copper')
    temple=p.draw('Saint Sava',x,d,z,s)
    for i in p.shells:
        temple.data.polygons[i].use_smooth=True
    lamp('Cupola',xyz(x+1.246,d-3.496,8.961),114,1.873,'ffe3ba',xyz(x,d,6.938))
    lamp('Dome wash',xyz(x-2.317,d-4.621,4.677),271,2.122,'fff0ce',xyz(x,d-1.611,6.177))
    for sign in (-1,1):
        lamp('White stone',xyz(x+sign*2.311,d-5.019,1.251),113,1.688,'ffe1b3',xyz(x,d-2.67,3.338))


church(5.013,41.621)

group('14  •  Over the confluence')
# Warm haze on the skyline. The last hills are soft and blue, the town
# steps down to taller, sharper roofs among the trees along the river.
haze_rng=Random(7812)
roof_rng=Random(71337)


def haze(tone,k):
    m=surface('Distant '+tone,tone,.86)
    tree=m.node_tree
    base=tree.nodes['Principled BSDF']
    base.inputs['Specular IOR Level'].default_value=.116
    tint=tree.nodes.new('ShaderNodeEmission')
    tones=dict(dawn='bba0a5',day='a7bfdb',evening='b49d92',dusk='926d7b',night='394568')
    for frame,phase in moments:
        key(tint.inputs[0],'default_value',color(tones[phase]),frame)
    mix=tree.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=k
    tree.links.new(base.outputs[0],mix.inputs[1])
    tree.links.new(tint.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    return m


sand=[haze(t,.507) for t in ('f3e0b0','b7b8bc','c6a788','c68369','d4c3a6','a59994','efd0af')]
lead=[haze(t,.468) for t in ('4b5c65','715449','585b5d','ae5636','d67345','bd4724')]
trees=[haze(t,.441) for t in ('45552d','52692f','647338','334a35','94903c')]
dust=[haze(t,.693) for t in ('927e76','716768','566274','836b62')]
for j,(d0,z0,col) in enumerate([(74,-1.717,haze('526978',.773)),(65,-.31,haze('455958',.64))]):
    noise=[haze_rng.uniform(-.097,.162) for i in range(1121)]

    def hill(i,k):
        x=(i-560)*.128
        d=d0+(k-6)*.91
        h=z0+.522*sin(.186*x+j)+.691*cos(.124*x+1.72*j)+.273*cos(.408*x)+noise[i]
        h+=2.04*exp(-((x-28)/13)**2)+1.26*exp(-((x+36)/10)**2)
        return xyz(x,d,h-.261*(k-6)**2)

    grid_mesh('Wooded ridge • blue hills',1120,10,hill,col)

city=city_parts()
for j,depth in enumerate((59.732,55.334,51.115,47.718)):
    x=-60
    while x<60:
        w=haze_rng.uniform(.627+.227*j,1.432+.347*j)
        x+=w/2
        l=haze_rng.uniform(.874+j*.19,1.731+j*.291)
        d=depth+haze_rng.uniform(-.481,.525)
        top=1.354+.796*j+.387*cos(.82*x)+.486*sin(.211*x+1.498*j)+haze_rng.uniform(-.113,.641)
        top-=1.743*exp(-((x+1.912)/6.927)**2)
        top+=.892*exp(-((x+21.08)/4.431)**2)
        if j>0 and (x< -9.441 or x>14.186) and haze_rng.random()<.049:
            top+=haze_rng.uniform(1.12,2.041)
        wall=haze_rng.choice(sand if j>0 else dust)
        roof=haze_rng.choice(lead if j>0 else dust)
        floor=min(-.31,north(x,d)-.6,top-.831)
        city.block(x,d,(top+floor)*.5,w,l,top-floor,wall)
        if haze_rng.random()<.649:
            cap(city,x,d,top,w+.082,l+.074,.378+j*.077,.644*w,.037,roof)
            city.block(x+.338*w,d,top+.257,.113,.169,.997,roof)
        else:
            city.block(x,d,top+.043,w+.052,l+.056,.104,roof)
            city.block(x-w*.171,d,top+.149,.431*w,.733*l,.258,wall)
        if j>0:
            count=max(2,round(w/.428))
            for u in range(count):
                for v in range(2 if j==1 else 4):
                    X=x+((u+.5)/count-.5)*w
                    glass=haze_rng.choice([lead[0],lead[0],lead[2],dust[1],dust[2],'curtain','smoke','honey'])
                    city.block(X,d-l/2,top-.341-.561*v,.172,.052,.257,glass)
        # Widths vary along each row. Advance between outside walls.
        x+=w/2+haze_rng.uniform(.101,.611)
for i in range(1224):
    x=haze_rng.uniform(-59,59)
    d=haze_rng.uniform(44.87,55.48)
    h=1.715+.361*cos(x*.442)+haze_rng.uniform(.111,1.113)
    h-=.41*exp(-((x+1.582)/3.218)**2)
    r=haze_rng.uniform(.436,.691)
    ellipsoid(city,x,d,h,r,r,r*haze_rng.uniform(1.012,1.677),haze_rng.choice(trees),6)
city.draw('Wooded ridge • distant streets',0,0,0)


distant=District('River district',611,.239,roof_course=.124)
lots=Plots()
lots.reserve(5.013,41.621,8.39,7.94,-.196)


def townhouse(x,d,z,w,L,h,angle,detail=0):
    finish=roof_rng.choice(['rose','ochre','sandstone','white','cream','sage','cream','Lime plaster','stone'])
    roof=roof_rng.choice(['hip','gable','hip','mansard','flat','hip'])
    tiles=roof_rng.choice(['redtile','Tile roof','tile','Slate roof','terracotta']) if roof!='flat' else 'zinc'
    r=(.261 if roof=='flat' else .936 if roof=='mansard' else .576)*min(1.57,L*.452)
    floors=max(2,round(h/1.325))
    bays=max(3,round(w/.973))
    # The riverfront lots are narrow. Turn the houses within their street
    # frontage, leaving room for the line of linden trees and the cornices.
    angle*=.69
    w,L=fit_plot(w+.136,L+.113,angle,.059 if d>29 else .125)
    if not lots.reserve(x,d,w+.163,L+.163,angle): return
    if d>29:
        distant.house(x,d,z,w,L,h,floors,finish,tiles,angle,style=roof,rise=r,bays=bays,
                      roof_detail=d<37)
    else:
        city_house(x,d,z-.431,w,L,h+.431,finish,roof,angle,floors=floors,bays=bays,
                   roof_h=r,roof_mat=tiles,detail=detail,slate_dormers=True)


for row in (0,1):
    x=-56
    while x<55:
        w=roof_rng.uniform(1.46,2.587)
        a=x+w/2
        d=across(a)+4.412+3.614*row+roof_rng.uniform(-.314,.461)
        if not (-.14<a<10.63 and d>36 or d>45):
            h=roof_rng.uniform(1.09,2.142)+row*.47
            if -6.69<a<4.329:
                h*=.734
            townhouse(a,d,.766,w,roof_rng.uniform(2.088,2.683),h,roof_rng.uniform(-.118,.171))
        x+=w+roof_rng.uniform(.236,1.102)
for d,x0,x1 in [(-13.88,28,43),(-5.11,22,44),(1.343,20,45),(8.214,19,46),
                (15.138,17.119,44),(21.766,7.331,49),(26.93,13.73,44)]:
    x=x0
    while x<x1:
        w=roof_rng.uniform(3.429,5.911)
        a=x+w*.5
        h=roof_rng.uniform(2.353,4.341)+1.129*smooth((a-23)/11)
        townhouse(a,d,lawn(a,d)-1.04,w,roof_rng.uniform(3.712,4.648),
                  h+.833,roof_rng.uniform(-.294,.121),int(a<27 and d<11))
        x+=w+roof_rng.uniform(.386,1.311)

group('15  •  The park')
# Paths are inlaid in the lawn. The raised terrace walks, outlooks,
# benches and wrought iron carry their own depth in the mobile model.
walk=[(-114,13),(-98,6.146),(-83,-8.972),(-67,-6.343),(-52,2.426),(-42,9.891),
      (-37,8.039),(-31,-1.875),(-26,-5.166),(-20,-5.169),(-16,-2.197),
      (-11,1.684),(-9,gate),(-6.65,gate)]
avenue=[(-4.633,-18.79),(1.34,-20.66),(8.743,-17.877),(13.6,-15.103),
        (18.308,-14.813),(23.951,-17.334),(37.713,-19.733),(51.339,-23.557)]


def parkway(i,j):
    d=-112+j*.206
    x=interpolate(walk,d)+(i/16-1)*1.41
    return xyz(x,d,lawn(x,d)+.047)


def branch(i,j):
    x=-4.627+j*.199
    d=interpolate(avenue,x)-(i/9-1)*1.146
    return xyz(x,d,lawn(x,d)+.039)


grid_mesh('Ground cover • path',32,511,parkway,'Gravel walk')
grid_mesh('Ground cover • avenue',18,280,branch,'Gravel walk')
p=city_parts()
fill(p,[(-4.51,4.28),(-3.697,2.523),(-1.956,1.421),(.183,.711),(3.726,1.136),
        (6.15,.798),(6.825,3.183),(10.67,2.98),(12.85,4.827),(11.669,5.993),
        (4.91,5.919),(3.624,4.731),(.684,4.317),(-1.035,6.713),(-4.29,6.996)],
     upper-.048,upper+.037,'Terrace stones')
fill(p,[(-5.407,-8.474),(-2.994,-9.21),(-.614,-6.664),(.468,-6.342),(.498,-3.127),
        (3.819,-3.089),(3.822,-6.642),(8.644,-6.56),(8.47,-3.119),(6.287,-2.047),
        (5.131,-2.391),(4.017,-2.428),(3.521,-1.31),(-1.542,-1.919),(-3.702,-3.984)],
     middle-.081,middle+.041,'Gravel walk')
# A ledge above the vaulted door and stairs to the old wall walk.
p.block(gate,-4.856,middle+.371,3.355,1.664,.899,'Bastion trim')
for j in range(5):
    w=.208+.197*j
    p.block(gate,-3.12-j*.237,middle+w*.409,2.628,.269,w*.818,'Terrace stones')
p.draw('Outlooks',0,0,0)
city_rail(gate-1.679,face-.277,gate+1.679,face-.277,apron+3.329,h=.617,style='picket')

# A low fieldstone wall running along the south edge of the lower walk.
def parapet(a,b):
    m=round((b-a)/.476)
    for i in range(m):
        d=a+(i+.5)*(b-a)/m
        x=interpolate(walk,d)-1.656
        tilt=atan2(.1,interpolate(walk,d+.05)-interpolate(walk,d-.05))
        L=(b-a)/m/sin(tilt)
        h=lawn(x,d)
        q=city_parts()
        q.block(0,0,.228,L+.046,.562,1.162,'Bastion trim')
        q.block(0,0,.839,L+.029,.701,.112,'Lintel')
        q.block(0,0,.923,L-.019,.671,.098,'Moulding')
        if i%8==0:
            q.block(0,0,.61,.738,.804,1.474,'Bastion trim')
            q.block(0,0,1.403,.851,.904,.122,'Lintel')
        q.draw('Promenade wall',x,d,h,tilt)


parapet(-30.572,-12.171)
parapet(-55.131,-41.31)
for x,d,z,h,power in [(-3.39,2.462,upper,1.926,13),(1.089,1.271,upper,1.879,17),
                       (5.971,1.22,upper,2.032,21),(8.135,3.617,upper,1.956,14),
                       (-4.825,-7.785,middle,1.991,17),(-.313,-6.224,middle,1.897,8),
                       (5.671,-5.557,middle,1.869,19),(10.617,-5.07,middle,2.078,16)]:
    city_lamp(x,d,z+.019,h,power=power)
for x,d in [(interpolate(walk,d)+1.647,d) for d in (-10.348,-15.443,-23.587,-30.401,-37.48,
                                                     -45.26,-52.87,-62.52,-69.7,-77.641,-86.22,-94.39)]:
    city_lamp(x,d,lawn(x,d)-.019,2.463,power=64 if d> -62 else 38)
for x in (2.131,8.49,14.336,19.82,25.37,31.45):
    d=interpolate(avenue,x)+1.298
    city_lamp(x,d,lawn(x,d)-.063,2.493,power=43)
for x,d,z,u,v,t in [(-4.388,-12.35,2.628,-4.679,-9.353,3.664),
                    (6.521,-10.87,2.483,5.599,-6.657,4.121),
                    (-1.721,-2.819,5.217,-1.987,1.13,6.652),
                    (10.749,-.914,5.632,10.819,2.79,6.981)]:
    lamp('Evening stone',xyz(x,d,z),143,2.42,'ffca86',xyz(u,v,t))

lamp('East gallery',xyz(6.377,-2.789,8.935),173,1.811,'ffd183',xyz(5.321,2.041,6.588))
lamp('On the terrace',xyz(2.983,-2.883,10.721),131,1.629,'ffd396',xyz(.981,1.849,7.61))
lamp('Ivy walk',xyz(-6.119,-4.054,5.871),96,1.491,'ffbf78',xyz(-4.233,-.568,6.313))
for d in (1.33,7.53,14.316,19.481):
    x=island_edge(d)-1.089
    city_lamp(x,d,island_z(x,d)-.078,2.078,power=57)
for x in (-32.744,-26.247,-20.136,-14.149,-8.082,-2.135):
    d=across(x)+1.938
    city_lamp(x,d,north(x,d)-.041,1.89,power=38)

surface('Flag red','c6383a')
surface('Flag blue','173763')
surface('Flag white','fffdf0')


def ensign(x,d,z,span,rot):
    p=city_parts()
    for j,m in enumerate(('Flag red','Flag blue','Flag white')):
        for i in range(11):
            def corner(u,v):
                f=u/11
                wave=.091*sin(.819*u+.131*v)*f
                return (-span*f,span*wave,-span*(.211*v+.096*f-.061*f*sin(.733*u+v*.467)))
            p.add([corner(i,j),corner(i+1,j),corner(i+1,j+1),corner(i,j+1)],[(0,1,2,3)],m)
    p.draw('Flag • Serbian tricolour',x,d,z,rot)['breeze']=1.


p=city_parts()
p.vertical(0,0,0,3.395,.046,'Wrought iron',.031)
p.vertical(0,0,0,.497,.086,'Lintel',.068)
ellipsoid(p,0,0,3.383,.067,.067,.081,'Gilt')
p.draw('Flagstaff',-4.194,7.732,upper)
ensign(-4.194,7.732,upper+3.299,1.422,-.257)
surface('Apron','28384e')
surface('Jacket','577772')
surface('Raincoat','dc8b24')
surface('Coral','af4134')
surface('Copper hair','813a22')
surface('Nut brown','41271d')
surface('Skin','d79973')
surface('Linen','f4e6cd')
surface('Boots','32282a')


def roundel(p,x,y,z,r,h,m):
    p.vertical(x,y,z,h*.218+z,r*.58,m,r,n=7)
    p.vertical(x,y,h*.218+z,h*.743+z,r,m,r*.943,n=7)
    p.vertical(x,y,h*.743+z,h+z,r*.943,m,r*.377,n=7)


def visitor(x,d,z,orientation,coat,seated=False,ground=None):
    p=city_parts()
    waist=.448 if seated else .621
    p.vertical(0,0,waist-.027,waist+.314,.133,coat,.151,n=8)
    p.vertical(0,0,waist+.298,waist+.371,.163,coat,.078,n=8)
    roundel(p,0,.028,waist+.372,.094,.199,'Skin')
    roundel(p,0,-.021,waist+.453,.1,.136,'Nut brown' if coat!='Jacket' else 'Copper hair')
    for s in (-1,1):
        a=s*.074
        joint=(a,.279 if seated else s*.044+.044,.419 if seated else .288)
        u,v=a*1.12,.316 if seated else s*.133
        ankle=toe=.041
        if ground is not None:
            def level(offset):
                X,D=move(x,d,orientation,u*.759,offset*.759)
                return (ground(X,D)-z)/.759+.041
            ankle,toe=level(v),level(v+.117)
        foot=(u,v,ankle)
        p.tube((a,0,waist),joint,.064,'Apron',.051,6)
        p.tube(joint,foot,.048,'Apron',.036,6)
        p.tube(foot,(u,v+.117,toe),.039,'Boots',n=6)
        elbow=(a*2.126,.087,waist+.116)
        hand=(a*1.844,.309 if seated else .112-s*.077,waist+(.118 if seated else -.074))
        p.tube((a*1.563,0,waist+.298),elbow,.054,coat,.042,6)
        p.tube(elbow,hand,.043,coat,.032,6)
        roundel(p,*hand,.036,.068,'Skin')
    p.draw('Kalemegdan visitors',x,d,z,orientation).scale=(.759,.759,.759)


def bench(x,d,z,rot):
    p=city_parts()
    for j in range(4):
        p.block(0,-.132+.088*j,.308,1.47,.075,.063,'Oiled oak')
    for j in range(3):
        p.block(0,.159+.016*j,.483+j*.089,1.451,.062,.073,'Oiled oak')
    for sign in (-1,1):
        x0=.538*sign
        p.block(x0,0,.243,.068,.397,.073,'Wrought iron')
        for j in (-1,1):
            p.tube((x0,.167*j,-.089),(x0,.121*j,.29),.03,'Wrought iron',n=6)
        p.tube((x0,.127,.264),(x0,.231,.699),.033,'Wrought iron',n=6)
    p.draw('Bench',x,d,z,rot)


for x,d,z,a in [(2.56,2.873,upper+.037,-.169),(-1.639,-3.862,middle+.041,.294),
                (7.529,-16.834,lawn(7.529,-16.834),.557),(16.069,-13.157,lawn(16.069,-13.157),-.233)]:
    bench(x,d,z,a)
for spec in [(*move(base_x,base_d,-.293,-1.099,-.864),upper+.436,1.273,'Apron'),
             (.276,1.226,upper+.037,2.348,'Coral'),(.572,1.571,upper+.037,2.816,'Linen'),
             (*move(2.56,2.873,-.169,.227,-.044),upper+.037,pi-.169,'Raincoat',True),
             (5.361,2.734,upper+.037,.772,'Jacket'),(-3.715,-7.715,middle+.041,1.644,'Jacket'),
             (-2.22,-7.471,middle+.041,-1.616,'Linen'),(4.646,-5.845,middle+.041,3.726,'Raincoat')]:
    visitor(*spec)


def path_level(u,v):
    rise=.047 if abs(u-interpolate(walk,v))<1.41 else .039
    return lawn(u,v)+rise


for x,d,a,coat in [(2.594,-8.939,2.667,'Jacket'),(1.751,-10.362,3.13,'Linen'),
                   (.097,-12.693,-.576,'Coral'),(.629,-12.921,-.592,'Apron'),
                   (-4.684,-18.785,-.305,'Jacket'),(-4.669,-22.26,-3.151,'Raincoat'),
                   (-2.461,-29.723,1.953,'Linen'),(-1.763,-30.661,2.153,'Coral'),
                   (3.447,-19.749,-2.156,'Linen'),(12.437,-16.311,-1.161,'Jacket'),
                   (15.246,-15.53,1.846,'Raincoat'),(9.771,-41.817,.036,'Coral')]:
    visitor(x,d,path_level(x,d),a,coat,ground=path_level)

group('16  •  Plane trees and linden groves')
# Layers of overlapping leaf sprays, dark inside and pale in the high
# sunlight. Their branches are carried with the same projected crown.
greens=['334a26','436227','658037','939b37','b6bd49','959f37','dba334','4f6f2e','7b9848','375435']
crowns=Batch([foliage('Riverside '+str(k),h) for k,h in enumerate(greens)])
boughs=city_parts()


def spray(p,r,stretch,kind,close):
    def spot(a,u,z):
        return p+xyz(cos(a)*u,sin(a)*u,z*stretch)*r
    dark,body,pale=kind
    # Leafy twigs grow from a shaded bud. The tips turn out in pairs
    # before the stem curls down under its own weight.
    for j in range(28 if close else 15):
        a=j*2.399+garden.uniform(-.34,.34)
        z=garden.uniform(-.916,1.008)
        radius=sqrt(1-z*z*.775)
        core=spot(a,.03,.047)
        mid=spot(a,radius*.627,z*.559)
        stem=spot(a,radius*garden.uniform(.888,1.129),z*.993)
        tangent=xyz(-sin(a),cos(a),0)
        axis=xyz(cos(a),sin(a),0)
        shade=garden.choice([dark,body,dark,body]) if z<0 else garden.choice([body,pale,body])
        side=tangent*r*.233+up*r*.037
        crowns.face([core,mid-side,stem,mid+side],shade)
        for i in range(5 if close else 3):
            t=(i+.97)*.205 if close else .32*(i+1)
            bud=mid.lerp(stem,t)
            tip=bud+axis*r*garden.uniform(.16,.288)
            tip+=tangent*r*garden.uniform(.144,.417)*(1 if i%2 else -1)
            tip+=up*r*garden.uniform(-.264,.174)
            k=bud.lerp(tip,.54)+up*r*.068
            side=(tip-bud).cross(up).normalized()*r*garden.uniform(.069,.138)
            index=garden.choice((shade,body,pale)) if z>.14 else garden.choice((shade,body,dark))
            crowns.face([bud,k-side,tip,k+side],index)


def linden(x,d,z,h,spread=1,autumn=False):
    span = TreeSpan(x, d, z, crowns, boughs)
    if not lots.fits(x,d,.09*h,.09*h): return
    close=-64<d<20 and abs(x)<22.72
    # A bent, tapering trunk. The leader and branches reach the centres
    # of the sprays, including the little shade crowns below the fork.
    base=Vector((x,d,z-.091))
    fork=base+Vector((.024,-.01,.36))*h
    boughs.tube(base,fork,.026*h,'Bark',.016*h,n=8 if close else 6)
    count=14 if close else 9
    shade=garden.choice([(1,3,6),(1,2,4)]) if autumn else garden.choice([(0,1,5),(1,2,3),(0,7,3),(9,7,8)])
    for i in range(count):
        a=i*2.4+garden.uniform(-.234,.231)
        high=.448+.444*(i+.5)/count
        u=.014+sin((high-.308)*5.26)*garden.uniform(.113,.239)*spread
        end=base+Vector((.032+cos(a)*u,sin(a)*u,high))*h
        joint=fork.lerp(end,.412)+up*(.018*h)
        if i%2==0 or close:
            boughs.tube(fork,joint,.011*h,'Bark',.008*h,n=5)
            boughs.tube(joint,end,.008*h,'Bark',.003*h,n=5)
        r=h*garden.uniform(.121,.161)*(1 if close else 1.097)
        spray(xyz(*end),r*spread,1.079/spread,shade,close)
    span.finish()


def flush():
    boughs.draw('Riverside avenue • boughs',0,0,0)
    crowns.flush('Riverside avenue')['breeze']=.358


def bush(x,d,z,r,stretch=1.,gold=False):
    shade=garden.choice([(2,3,6),(1,3,4)]) if gold else garden.choice([(0,1,2),(0,1,5),(0,7,3),(1,2,3),(9,7,8)])
    for j in range(4):
        a=j*2.399
        u=.371*r if j else 0
        spray(xyz(x+u*sin(a),d+u*cos(a),z+(.621 if not j else .282)*r*stretch),
              r*(.757 if j else .838),stretch,shade,d> -32 and d<19 and abs(x)<17)


# Upper and lower promenades. Keep the bronze figure and west portal
# of the great dome open against the sky.
for x,d,z,h,width,gold in [(-2.871,9.751,upper,2.597,.922,False),
                           (-.311,8.479,upper,3.346,1.021,True),
                           (1.886,6.343,upper,3.209,.957,False),
                           (2.317,10.638,upper,2.264,1.134,False),
                           (5.068,9.262,upper,2.191,1.111,False),
                           (6.071,4.389,upper,2.889,.64,False),
                           (10.799,4.071,upper,2.411,.71,True),
                           (11.948,6.17,upper,3.824,.836,False),
                           (-3.729,-.111,middle,3.492,1.018,False),
                           (-4.011,-4.974,middle,2.281,.839,True),
                           (2.709,-.876,middle,3.723,.873,False),
                           (6.497,-.256,middle,2.937,.753,True),
                           (10.161,-2.807,middle,3.417,.966,False),
                           (11.931,-1.013,middle,4.969,.89,True),
                           (14.657,4.243,middle,5.107,.98,False),
                           (13.673,8.016,middle,4.424,1.118,False),
                           (12.519,13.414,middle,5.188,1.178,False)]:
    linden(x,d,z,h,width,gold)
for x,d,z,r,stretch in [(-3.979,6.991,upper,.529,.842),(-.551,6.952,upper,.747,.833),
                        (-1.934,6.927,upper,.814,1.03),(4.245,6.384,upper,.516,2.331),
                        (4.388,7.899,upper,.56,2.827),(5.811,4.014,upper,.491,1.378),
                        (11.471,4.143,upper,.471,1.827),(10.682,4.024,upper,.473,2.41),
                        (-4.513,-.768,middle,.564,1.093),(-3.134,-.336,middle,.887,1),
                        (-1.884,-.103,middle,.612,.741),(1.088,-.837,middle,.711,.912),
                        (2.934,-1.348,middle,.518,1.09),(7.53,1.77,middle,.831,1.18),
                        (9.624,-4.027,middle,.558,.711),(11.433,-3.43,middle,.734,1.106)]:
    bush(x,d,z,r,stretch)
# Small planes around the old town side streets.
for x,d,h in [(16.393,12.132,6.244),(17.891,8.592,5.423),(17.284,3.247,5.715),
              (18.343,-.104,6.343),(15.937,-3.421,5.828),(19.963,-3.892,4.122),
              (15.378,-8.314,4.393),(12.344,-9.013,3.672),(9.34,-11.046,3.117),
              (6.214,-11.212,2.148),(4.827,-15.107,3.926),(9.289,-14.118,4.427),
              (-6.131,-12.184,1.539),(-7.132,-16.159,1.367),(-9.633,-16.732,1.789),
              (-9.385,-20.973,2.11),(-1.677,-22.031,1.287),(1.438,-24.742,2.915),
              (9.278,-21.729,4.395),(6.851,-23.676,3.316),(13.431,-22.339,6.092),
              (2.889,-27.891,3.086),(-8.514,-26.01,3.03),(-9.94,-22.441,3.21),
              (-12.799,-24.684,4.112),(-6.219,-30.821,2.751),(.543,-28.53,3.046),
              (4.461,-29.138,3.897),(6.428,-31.711,4.073),(-9.323,-31.278,5.231)]:
    linden(x,d,lawn(x,d),h,garden.uniform(.861,1.191),garden.random()<.227)
for i in range(82):
    d=garden.uniform(-34,14.664)
    x=garden.uniform(18,42)
    if abs(d-interpolate(avenue,x))<1.624 or (d> -7 and not 2.42<d%6.41<3.848):
        continue
    # Centre the trunks in the gaps between rows, clear of the eaves.
    if d> -7:
        d+=1.738
    elif x>27 and d> -16.842:
        d=-9.618+.513*sin(x)
    linden(x,d,lawn(x,d),garden.uniform(3.821,6.315),garden.uniform(.869,1.197),garden.random()<.278)
flush()

# Willow and alder trace the shore. Preserve the opening for the landing
# below the wooded island and a flash of the river beyond the bend.
boughs=city_parts()
for i in range(113):
    d=garden.uniform(-8.316,25.511)
    x=island_edge(d)-garden.uniform(1.39,21.442)
    if x< -45 or (-18.544<x and 6.561<d<11.813):
        continue
    h=garden.uniform(2.233,4.45)
    linden(x,d,island_z(x,d),h,garden.uniform(.811,1.202),garden.random()<.128)
for i in range(94):
    d=-8.047+i*.364
    x=island_edge(d)-garden.uniform(.674,1.616)
    if x< -46 or 8.89<d<11.028:
        continue
    bush(x,d,island_z(x,d)-.229,garden.uniform(.489,1.167),garden.uniform(.898,1.796),i%15==4)
for i in range(67):
    d=-33+i*.842
    x=edge(d)+garden.uniform(.249,1.062)
    if x< -25 or -18<d<9 and i%3:
        continue
    bush(x,d,lawn(x,d)-.211,garden.uniform(.48,1.041),garden.uniform(.928,1.34),i%14==8)
for i in range(13):
    d=12.7+i*.944
    x=edge(d)+garden.uniform(.436,1.121)
    linden(x,d,lawn(x,d),garden.uniform(2.77,4.479),garden.uniform(.719,1.106),i%5==0)
for i in range(13):
    x=-6.022+.143*i
    d=1.492+.792*i
    bush(x,d,middle-.19,garden.uniform(.468,.941),garden.uniform(1.011,2.517),i%4==2)
for i in range(5):
    d=-8.03+i*.89
    x=-5.407+.112*i
    bush(x,d,middle-.172,garden.uniform(.43,.726),garden.uniform(.916,1.376))
# Distant riverside tree avenues and the irregular shore behind them.
# Keep the treetops at the back of the built bank in front of the
# painted suburbs, even when the eye passes above the cathedral.
grove=Random(5291)
greenbelt=city_parts()
for i in range(178):
    x=-53.71+i*.612+grove.uniform(-.17,.17)
    d=46.147+grove.uniform(-.31,.29)
    if not lots.fits(x,d,.44,.44): continue
    z=north(x,d)
    h=grove.uniform(1.47,2.798)+.253*sin(.748*x)
    r=grove.uniform(.415,.749)
    for sign in (-1,1):
        ellipsoid(greenbelt,x+sign*r*.471,d,z+h*.406,r,r*.973,
                  h*grove.uniform(.417,.648),grove.choice(trees),7)
for face in greenbelt.draw('Riverside avenue • poplars',0,0,0).data.polygons:
    face.use_smooth=True

for side in range(2):
    x=-58
    while x<51:
        x+=garden.uniform(1.402,3.011)
        d=across(x)+2.137+side*8.673+garden.uniform(-.336,.419)
        if side and (-.751<x<9.631 or d>44.597):
            continue
        h=garden.uniform(1.574,2.891)+side*.812
        linden(x,d,north(x,d),h,garden.uniform(.839,1.264),garden.random()<.222)
for i in range(92):
    x=i*1.113-52
    d=across(x)+garden.uniform(.667,1.456)
    bush(x,d,north(x,d)-.197,garden.uniform(.624,1.009),garden.uniform(.941,1.147))
flush()

# The foreground opens into an English landscape garden, with glades
# framing the avenue as it descends from the fortress towards the city.
boughs=city_parts()
for i in range(242):
    d=garden.uniform(-106.24,-35.653)
    x=garden.uniform(-1,1)*(43+min(d,0)*.152)
    if x<edge(d)+2.249 or abs(x-interpolate(walk,d))<2.95:
        continue
    h=garden.uniform(3.723,6.082)
    linden(x,d,lawn(x,d),h,garden.uniform(.813,1.169),garden.random()<.191)
for i in range(105):
    d=garden.uniform(-94.489,-14.219)
    x=garden.uniform(-24,26)
    if x<edge(d)+1.059 or abs(x-interpolate(walk,d))<2.238:
        continue
    if d> -30.781 and abs(d-interpolate(avenue,x))<2.263:
        continue
    bush(x,d,lawn(x,d),garden.uniform(.519,1.291),garden.uniform(.711,1.464))
flush()

group('17  •  River landing')
surface('Cutter blue','184566',.281,.241,('0b2d4a',(1,3,2),.007))
surface('Launch white','fff7e3',.389,.16,('edddc7',(2,4,2),.004))
surface('Teak','b46e3a',.518,texture=('935632',(1,7,11),.014))
surface('Fender red','b54925',.274,.164)
surface('Ring','f9721a',.496)
surface('Hemp','ad9c74',.819)
surface('River glass','326176',.163,.477,('183447',(3,2,1),.003))


def landing(x,d,angle):
    p=city_parts()
    # A T-shaped timber landing, with the walkway carried on piles over
    # the shallow margin. The last planks run into the island turf.
    for u in (-2.531,-1.06,.621,2.176):
        for v in (1.042,2.021):
            p.vertical(u,v,-.74,.644,.081,'Oiled oak',n=7)
            p.vertical(u,v,.632,.711,.091,'Launch white',n=7)
        p.block(u,1.54,.279,.137,1.382,.168,'Oiled oak')
    for sign in (-1,1):
        p.block(-.176,1.544+.417*sign,.317,5.756,.104,.144,'Oiled oak')
        p.block(-1.669+.357*sign,3.994,.311,.092,4.293,.128,'Oiled oak')
        for v in (3.558,5.267):
            p.vertical(-1.669+.41*sign,v,-.663,.553,.073,'Oiled oak',n=7)
    for i in range(34):
        p.block((i-16.5)*.168-.17,1.539,.407,.154,.991,.083,'Teak')
    for i in range(23):
        p.block(-1.669,2.134+i*.18,.409,1.019,.167,.081,'Teak')
    p.draw('River landing',x,d,0,angle)
    city_lamp(*move(x,d,angle,-2.799,1.769),.448,1.612,power=26)
    visitor(*move(x,d,angle,1.037,1.559),.4485,angle+pi,'Coral')


def launch(x,d,angle):
    p=city_parts()
    # Stations from the full stern to a fine curved bow. The copper-red
    # boot-top line, steel rubbing strip and the cap rails all follow it.
    stations=[(-2.676,.374,.453),(-2.43,.617,.439),(-1.856,.731,.419),
              (-.129,.749,.404),(.908,.684,.447),(1.849,.567,.483),
              (2.502,.31,.526),(2.968,.016,.672)]

    def station(i,j,s):
        u,v,h=stations[i]
        k,b,z=[(.853,.143,-.214),(.891,.666,-.05),(.933,.814,.093),
               (.962,.939,.211),(.997,.988,h-.076),(1,1,h)][j]
        return u*k,v*b*s,z

    for i in range(len(stations)-1):
        for s in (-1,1):
            for j,m in enumerate(['Fender red','Fender red','Cutter blue','Launch white','Cutter blue']):
                p.add([station(i,j,s),station(i+1,j,s),station(i+1,j+1,s),station(i,j+1,s)],
                      [(0,1,2,3) if s<0 else (0,3,2,1)],m)
            a,b=station(i,5,s),station(i+1,5,s)
            p.tube(a,b,.04,'Teak',n=6)
            if i in (0,1,5,6):
                u,v,h=a
                U,V,H=b
                if i in (0,5):
                    p.vertical(u,v,h,h+.282,.018,'Launch white',n=5)
                p.vertical(U,V,H,H+.282,.018,'Launch white',n=5)
                p.tube((u,v,h+.282),(U,V,H+.282),.019,'Launch white',n=5)
        p.add([station(i,5,-1),station(i+1,5,-1),station(i+1,5,1),station(i,5,1)],
              [(0,1,2,3)],'Teak')
    for i in (0,len(stations)-1):
        for j in range(5):
            p.add([station(i,j,-1),station(i,j,1),station(i,j+1,1),station(i,j+1,-1)],
                  [(0,1,2,3) if i else (3,2,1,0)],'Launch white')
    for i,v in [(1,-2.531),(5,2.176)]:
        # Both cleats sit inboard of the gunwale. Lay each line over the
        # cap rail and wrap it around a pile just below the white tip.
        u,beam,h=station(i,5,1)
        p.vertical(u,beam-.124,h-.038,h+.106,.043,'iron',n=6)
        p.tube((u-.084,beam-.124,h+.094),(u+.084,beam-.124,h+.094),.024,'iron',n=6)
        rope=[(u,beam-.124,h+.077),(u,beam,h+.073),
              ((u+v)*.5,(beam+1.042)*.5,h+.059),(v,1.042,.59)]
        for start,end in zip(rope,rope[1:]):
            p.tube(start,end,.017,'Hemp',n=6)
        p.vertical(v,1.042,.559,.623,.086,'Hemp',n=8)
    p.block(-.106,0,.53,3.522,1.287,.292,'Launch white')
    for s in (-1,1):
        for i in range(6):
            u=i*.422-1.612
            p.block(u,s*.591,.883,.371,.042,.434,'River glass' if i not in (2,5) else 'honey')
            p.block(u-.211,s*.602,.883,.041,.042,.434,'Launch white')
        p.block(-.519,s*.646,.699,2.717,.056,.051,'Cutter blue')
        p.block(-.447,s*.62,1.111,2.802,.074,.074,'Launch white')
    p.block(-.497,0,1.164,2.837,1.398,.143,'Launch white')
    p.block(-.461,0,1.251,2.83,1.387,.064,'Teak')
    cap(p,1.262,0,.658,.984,1.191,.737,.756,1.062,'River glass')
    for s in (-1,1):
        for j in (-1,1):
            p.tube((1.262+.491*j,.591*s,.607),(1.262+.352*j,.509*s,1.429),.037,'Launch white',n=6)
    p.block(1.248,0,1.412,1.118,1.283,.092,'Launch white')
    p.vertical(1.621,0,1.381,1.822,.023,'Cutter blue',n=7)
    p.vertical(1.621,0,1.814,1.908,.054,'Candlelight',n=7)
    p.vertical(-2.489,0,.447,1.53,.021,'Teak',n=6)
    ensign(*move(x,d,angle,-2.489,0),1.495,.534,angle)
    for i in range(14):
        def buoy(j):
            return (1.231+.169*cos(j*pi/7),-.636,.768+.169*sin(j*pi/7))
        p.tube(buoy(i),buoy(i+1),.051,'Ring' if i%4 else 'Launch white',n=6)
    p.draw('River launch',x,d,0,angle)
    lamp('At the pier',xyz(x-.615,d-2.711,1.308),29,1.476,'ffce85',xyz(x-.767,d,.709))
    lamp('Running light',xyz(*move(x,d,angle,1.631,-.377),1.446),15,.289,'ffca7e')


landing(-11.219,8.162,.729)
launch(-11.219,8.162,.729)

group('18  •  Ivy and meadow flowers')
# Trace the face of each sloping wall, so sprays of ivy still hug
# the masonry in the more oblique views.
ivy=Batch([foliage('Ivy '+h,h) for h in ('283f25','405a22','5f822d','869b36','a4ac43')])
gardener=Random(90143)


def trail(plan,i,center,w,z0,h,slope):
    a,b=plan[i],plan[i+1]
    u=atan2(b[1]-a[1],b[0]-a[0])
    L=hypot(b[0]-a[0],b[1]-a[1])
    for j in range(round(32*w)):
        t=gardener.uniform(-.5,.5)
        x=center*L+w*t
        if x<.057 or x>L-.057:
            continue
        length=h*(1-(abs(t)*1.79)**1.6)*gardener.uniform(.613,1.114)
        shade=gardener.choice([0,1,1,2])

        def point(k,q):
            s=x+.054*cos(9*k+j)+q
            f=.177+slope*k*length+gardener.uniform(-.029,.069)
            return xyz(*move(*a,u,s,-f),z0+.181-k*length)

        for n in range(17):
            k=n/16
            root=point(k,0)
            offset=(-1 if n%2 else 1)*gardener.uniform(.039,.139)
            tip=point(k,offset)-up*gardener.uniform(.059,.177)
            rib=(tip-root).cross(xyz(sin(u),-cos(u),0)).normalized()*gardener.uniform(.043,.102)
            mid=root.lerp(tip,.53)+xyz(sin(u),-cos(u),0)*.057
            col=gardener.choice([shade,shade+1,shade+2])
            ivy.face([root,mid-rib,tip,mid+rib],col)


for i,center,w,h in [(0,.41,.838,1.853),(2,.889,.893,1.259),(3,.581,.714,1.866),
                      (3,.732,.428,1.224),(6,.567,.935,1.324),(8,.431,.861,1.758)]:
    trail(citadel,i,center,w,upper,h,.274)
for i,center,w,h in [(2,.237,.876,1.721),(3,.198,.422,1.225),(4,.443,.516,1.417),
                      (9,.356,.831,1.844),(10,.722,1.05,1.819),(11,.646,.72,1.408)]:
    trail(bastion,i,center,w,middle,h,.202 if i not in (4,9) else .041)
ivy.flush('Crown clusters • ivy')['breeze']=.167
for x,d,z,w,a in [(1.977,1.121,upper+.036,1.291,.118),(-.918,1.074,upper+.036,1.009,-.294),
                  (4.289,-6.067,middle+.037,1.17,.071),(-3.45,-8.879,middle+.037,1.397,-.251)]:
    city_planter(x,d,z,w,.341,.251,'Bastion trim',a)
for i in range(1028):
    d=gardener.uniform(-93,-10)
    x=gardener.uniform(max(edge(d)+.69,-31),32)
    if abs(x-interpolate(walk,d))<1.589 or abs(d-interpolate(avenue,x))<1.358:
        continue
    r=gardener.uniform(.177,.593)
    tuft(xyz(x,d,lawn(x,d)-.058),gardener.uniform(.156,.417),r,gardener.randrange(11,32),
         gardener.choice([0,0,0,1,2]))
for i in range(398):
    d=gardener.uniform(-24,20)
    x=edge(d)+gardener.uniform(.217,1.739)
    upper_bank=lawn(x,d)
    if upper_bank>.069:
        tuft(xyz(x,d,upper_bank-.053),gardener.uniform(.271,.671),gardener.uniform(.193,.476),25,1)
for i in range(279):
    d=gardener.uniform(-14,25)
    x=island_edge(d)-gardener.uniform(.533,2.073)
    z=island_z(x,d)
    if z>.049 and not (9.21<d<11.304):
        tuft(xyz(x,d,z-.087),gardener.uniform(.312,.671),gardener.uniform(.164,.572),18,i%3)

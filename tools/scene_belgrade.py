"""Kalemegdan • the upper town above the confluence.

The stone curtains sit on three distinct levels. Their actual footings,
stairs and parapets follow the bastions, leaving the river and the bend of
the western shore visible from both sides of the camera's travel.

The camera looks west-north-west, about 290 degrees. The Sava runs away on
the left below its three bridges, New Belgrade fills the middle and Zemun
climbs its hill beyond the Danube on the right, in front of Fruška Gora.

In front lies the park of the fortress on a spring evening. A wide gravel walk
winds between souvenir stalls to the gate. Families gather at the carousel, the
giant chessboard and the bandstand, where a brass band plays for a kolo. People
sit on the grass wall above the river beside a row of old guns, and tennis and
basketball are played in the dry moat below the outer wall. A river cruiser,
floating restaurants and rowing boats share the Sava. The courts in the moat,
the souvenir stalls, the chess players and the guns belong to the real park.
Their places, the round tower, the brick gate, the carousel and the bandstand
are drawn from memory or invented.
"""
from math import atan2, hypot, radians, tau
from random import Random
from city_plots import Plots, fit_plot
from civic import archivolt, lathe, polygon, rings
from hillside import Batch, TreeSpan, aim_camera, color, foliage

incline=14.
distance=280.
aim_camera(xyz(0,-distance*cos(radians(incline)),7.52+distance*sin(radians(incline))),incline)
import backdrop as bd

town=bd.City('Novi Beograd',1948,near=33.,far=104.,level=.9,top=.388,turn=.37,cell=(11.2,8.4),
             storey=.31,pitch=.27,haze=(.03,.4),paint=92.)
upper,middle,apron=7.17,4.656,2.088
garden=Random(204)
mason=Random(584)


def seen(x,d,z):
    """Whether a point enters the frame, with room for the tabs and the tilt."""
    u,top=town.lens.see(x,d,z)
    return abs(u)<27 and top<1.06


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
surface('Park lawn','96b34f',.826,texture=('729841',(.374,.361,.567),.013))
surface('Fresh grass','9ab650',.862,texture=('76933c',(.861,.367,.22),.014))
surface('Woodland floor','7f9a48',.89,texture=('5b7a36',(.39,.431,.94),.016))
surface('To the river','988969',.711,texture=('625740',(2,2,.643),.023))
surface('Gravel walk','dcc29b',.813,texture=('b99f77',(8,7,3),.019))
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


curve=[(-124,-43),(-77,-38.75),(-47,-28.5),(-29,-17.1),(-21,-13.1),
       (-12,-9.21),(-6,-7.516),(1,-7.21),(9,-6.724),(14,-6.37),
       (18,-4.04),(22,-1.72),(26,3.852),(30,13.42),(36,41.689),(39,57.14)]


def edge(d):
    return interpolate(curve,d)+.164*cos(1.182*d)+.112*sin(2.34*d)


def island_edge(d):
    return interpolate([(-114,-52),(-61,-41),(-33,-34),(-14,-34.35),(-5,-27.84),
                        (3,-21.83),(9,-15.24),(14,-13.21),(19,-13.91),
                        (23,-15.86),(26,-21.21),(28,-34.432),(29,-55)],d)+.153*sin(d*1.34)


def swell(x,d):
    wind=.659*cos(d*.518+x*.727)+.591*sin(.71*x-.33*d)
    z=.016*sin(.619*x+1.778*d+wind)+.009*cos(1.46*x-2.82*d+.713*wind)
    # Still at the joint with the far water, so that both edges are level.
    return (z+.007*sin(5.13*d+1.45*x+wind))*smooth(abs(d-37.1)/3)


# The near water reaches under both banks. Beyond d=37.1 the rivers follow the
# receding ground of the city.
def confluence(i,j):
    d=37.1-104.1*(1-j/406)
    x=island_edge(d)-1.3
    x+=(edge(d)+1.3-x)*i/72
    return xyz(x,d,swell(x,d))


grid_mesh('Confluence',72,406,confluence,'Fjord')


# Level places in the park: middle, radius and height.
carousel,music,chess=(-7.6,-47.4),(5.7,-78.3),(-1.9,-70.2)
roses,playground=(-19.4,-81.5),(19.6,-86.4)
places=[(*carousel,2.8,2.5),(*music,4.9,2.56),(*chess,2.6,2.5),(*roses,4.2,2.5),(*playground,3.4,2.5)]
# The dry moat has axes of its own. s runs along the foot of the outer wall
# towards the lower right, t from the wall across the courts.
moat_x,moat_d,moat_turn,moat_floor=18.4,-31.,-.7,1.25


def trench(x,d):
    u,v=x-moat_x,d-moat_d
    return u*cos(moat_turn)+v*sin(moat_turn),u*sin(moat_turn)-v*cos(moat_turn)


def lawn(x,d):
    # At the gate the walk is level with the threshold. Further down the
    # slope it follows the contours of a gentle knoll above the river.
    e=x-edge(d)
    h=.497*sin(.22*x+.117*d)+.378*sin(.28*d-.082*x)+.072*sin(.794*d-.617*x)
    variation=smooth((-d-10)/11)+smooth((x-11)/8)*smooth((d+10)/6)
    z=apron+variation*h+.34*smooth((-d-23)/19)
    z+=2.371*smooth((x-16)/12)*smooth((d+11)/14)*smooth((35-d)/11)
    z-=.718*smooth((d-12)/12)*smooth((9-x)/11)
    for a,b,r,level in places:
        z+=(level-z)*smooth((r+2.6-hypot(x-a,d-b))/2.6)
    s,t=trench(x,d)
    z+=(moat_floor-z)*smooth((t+1.25)/1.25)*smooth((12.8-t)/5.1)*smooth((s+1)/2)
    # The grass wall above the river.
    z+=.85*smooth((e-1.9)/1.5)*smooth((7.4-e)/2.8)*smooth((d+54)/4)*smooth((-14-d)/4)
    return -.644+(z+.644)*smooth((e+.421)/3.84)


def meadow(i,j):
    d=-114+j*.75
    u=i/130
    x0=edge(d)-.638
    x=x0+(town.lens.reach(d)+14-x0)*(.161*u+.839*u**1.56)
    return xyz(x,d,lawn(x,d))


grid_mesh('Bank',130,204,meadow,'Park lawn')


def island_z(x,d):
    u=(island_edge(d)-x+.71)/3.131
    return -.48+smooth(u)*(1.376+.312*cos(.21*x+.689*d)+.088*sin(d*2+x))


def island(i,j):
    d=-52+j*.54
    x0=island_edge(d)+.82
    x=x0-(x0+68)*(1-i/76)**1.26
    return xyz(x,d,island_z(x,d))


grid_mesh('Shore',76,150,island,'Woodland floor')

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

        # The gate and stair have vertical jambs. At *each* straight end
        # stand the stones off the wall normally. Applying this only when
        # both ends were straight pinched the last stone in a course to
        # zero thickness, leaving a black seam above the inner walk.
        def edge(j,z,offset):
            u,v,_=corner(j,z,offset)
            if spread[j%n]==(0,0):
                u+=offset*(D-d)/length
                v+=offset*(x-X)/length
            return u,v

        def slab(z0,z1,outer,inner,m,t0=0,t1=1):
            vs=[]
            for z in (z0,z1):
                for offset in (outer,inner):
                    a,b=edge(i,z,offset)
                    U,V=edge(i+1,z,offset)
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
                if j==count and (i+1)%n in ((0,1,2,3,10) if gatehouse else (0,1,2,3,13,14)):
                    continue                             # the next railing starts with this post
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
    h=upper-i*(upper-middle)/15+(.014 if i==0 else 0)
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
# Bright enough to stand out from the lit windows across the river.
lamp('Bronze light',xyz(-3.3,1.6,upper+5.6),540,1.1,'ffdca6',xyz(base_x,base_d,upper+6.9))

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

group('14  •  The town on the right')
roof_rng=Random(71337)
lots=Plots()


def townhouse(x,d,z,w,L,h,angle,detail=0):
    finish=roof_rng.choice(['rose','ochre','sandstone','white','cream','sage','cream','Lime plaster','stone'])
    roof=roof_rng.choice(['hip','gable','hip','mansard','flat','hip'])
    tiles=roof_rng.choice(['redtile','Tile roof','tile','Slate roof','terracotta']) if roof!='flat' else 'zinc'
    r=(.261 if roof=='flat' else .936 if roof=='mansard' else .576)*min(1.57,L*.452)
    # The riverfront lots are narrow. Turn the houses within their street
    # frontage, leaving room for the line of linden trees and the cornices.
    angle*=.69
    w,L=fit_plot(w+.136,L+.113,angle,.125)
    if lots.reserve(x,d,w+.163,L+.163,angle):
        city_house(x,d,z-.431,w,L,h+.431,finish,roof,angle,floors=max(2,round(h/1.325)),bays=max(3,round(w/.973)),
                   roof_h=r,roof_mat=tiles,detail=detail,slate_dormers=True)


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

group('15  •  Novi Beograd and Zemun')


def along(u,d):
    return u/town.lens.scale(d,town.base(d)),d


def skyline(u,d,parts,turn=0.,**look):
    town.put(parts,*along(u,d),turn,**look)


# Shorelines as x at depth d: both quays of the Sava, and the Danube below Zemun.
west=[(33,-17.6),(42,-16.4),(52,-15.6),(64,-16.1),(76,-18.6),(85,-24.5),(91,-32)]
east=[(33,-7.6),(40,-7.9),(52,-8.8),(64,-10.9),(76,-14.2),(85,-19.5),(91,-26)]
danube=[(33,10.6),(50,11.6),(61,12.6),(65.5,14.6),(68,18.5),(70,27),(72.5,42),(76,60),(79,76)]


def quay(points,reach):
    """A stone embankment with the land on its left. The blocks of the city are cut along it,
    and lamps and houses keep out of the water for the given distance."""
    stone,paving=(bd._matter(t,town.haze,town.sky) for t in ('a3967f','b8ab98'))
    way=bd._walk(points,1.)
    for i,(p,q) in enumerate(zip(way,way[1:])):
        x,d,a,b=p
        k,z=town.size(d),town.ground(x,d)
        foot,top,back=[[(X+n*B*k,D-n*A*k,town.ground(X,D)+h*k) for X,D,A,B in (p,q)]
                       for n,h in ((0,-1.2),(0,.06),(-1.1,.04))]
        batch=town.batch(d,'quays')
        batch.face([*foot,*top[::-1]],stone)
        batch.face([*top,*back[::-1]],paving)
        if i%3==0 and town.plots.fits(x,d,.3,.3):
            town.trees.append((x-.75*b*k,d+.75*a*k,z,.46*k))
        if i%4==2:
            town.spark(x-.25*b*k,d+.25*a*k,2.)
        if i%3==0 and d>33.1:
            r=reach(d)
            X,D=x+r*b,d-r*a
            town.rivers.append(([(X-1.7*a,D-1.7*b),(X+1.7*a,D+1.7*b)],2*r,1.,False))
            town.reserve(X,D,3.4,2*r-.2,atan2(b,a))


def rivers():
    """The kit draws rivers of one width. These run between the quays above."""
    water=material('Fjord').copy()
    water.name='Sava • haze'
    bd._fade(water,(37.1,0.,town.far,town.haze[3]),town.sky)
    for label,left,right,stop,n,m in (('Sava',west,east,91,14,150),('Dunav',danube,[(0,76),(90,76)],79,40,110)):
        def at(i,j):
            d=37.1+(stop-37.1)*j/m
            x=interpolate(left,d)-.4
            x+=(interpolate(right,d)+.4-x)*i/n
            level=(town.base(d)-.915*town.size(d))*smooth((d-37.1)/8)
            return xyz(x,d,level+swell(x,d)*town.size(d))
        grid_mesh(label,n,m,at,water)


def girder(b,profile,w,tone,road='77747a'):
    """A box girder along the x axis. The profile lists x, underside and roadway."""
    for (x,low,high),(X,Low,High) in zip(profile,profile[1:]):
        for s in (-1,1):
            side=[(x,s*w/2,low),(X,s*w/2,Low),(X,s*w/2,High),(x,s*w/2,high)]
            b.face(side[::-s],tone)
        b.face([(x,-w/2,high),(X,-w/2,High),(X,w/2,High),(x,w/2,high)],road)
        b.face([(x,w/2,low),(X,w/2,Low),(X,-w/2,Low),(x,-w/2,low)],tone)


def lanterns(b,L,z,w,step):
    glow=bd._spark('ffc27a',7.)
    n=round(L/step)
    for i in range(n+1):
        for y in (-w/2,w/2):
            x=(i/n-.5)*L
            b.vertical(x,y,z,z+.42,.016,'iron',n=3)
            b.block(x,y,z+.44,.075,.075,.075,glow)


def branko():
    """Steel girders with haunches over the stone piers of the old chain bridge."""
    b=city_parts()
    def deck(x):
        high=2.1+.2*(1-(x/10)**2)
        return x,high-.17-.5*exp(-((abs(x)-4.)/1.7)**2),high
    girder(b,[deck(i*.5-10) for i in range(41)],1.35,'d8cbae')
    for s in (-1,1):
        b.block(s*4.,0,.7,.62,1.7,1.5,'c9b799')
        b.block(s*4.,0,1.48,.74,1.84,.12,'e0d0b2')
        b.block(s*9.6,0,1.,.8,1.6,2.,'c9b799')
    lanterns(b,19.,2.2,1.3,1.5)
    return b


def gazela():
    """A flat deck on raking legs, like a leaping gazelle."""
    b=city_parts()
    def deck(x):
        return x,1.62-.24*exp(-((abs(x)-2.3)/1.1)**2),1.8
    girder(b,[deck(i*.5-7.5) for i in range(31)],1.3,'93a5ac')
    for s in (-1,1):
        for y in (-.42,.42):
            b.tube((s*4.3,y,-.2),(s*2.3,y,1.5),.16,'93a5ac',.12,n=6)
        b.block(s*7.1,0,.8,.7,1.4,1.7,'c4b8a4')
    lanterns(b,14.,1.8,1.2,1.4)
    return b


def ada(h):
    """The needle of the Ada bridge. Its two legs meet above the roadway."""
    b=city_parts()
    white='eef0ee'
    for y in (-1,1):
        b.tube((0,y*.052*h,-.05*h),(0,y*.012*h,.5*h),.021*h,white,.017*h,n=8)
    b.vertical(0,0,.47*h,h,.027*h,white,.004*h,n=10)
    girder(b,[(-1.2*h,.09*h,.125*h),(1.75*h,.09*h,.125*h)],.15*h,'d3d8da')
    for k in range(9):
        z=(.55+.045*k)*h
        for foot in (-.13*(k+1)*h,.17*(k+1)*h):
            for y in (-.05*h,.05*h):
                b.tube((0,0,z),(foot,y,.125*h),.0042*h,'e9ecec',n=3)
    for x in (-1.15,-.75,.95,1.4,1.7):
        b.block(x*h,0,.03*h,.035*h,.11*h,.13*h,'c9cac6')
    lanterns(b,2.8*h,.125*h,.14*h,.21*h)
    for y in (-1,1):
        b.block(.275*h,.078*y*h,.117*h,2.95*h,.007*h,.009*h,bd._spark('6a93ff',6.))
    b.block(0,0,h,.022*h,.022*h,.022*h,bd._spark('ff4a30',9.))
    return b


def genex(h):
    """The Western City Gate: two slabs between round stair towers, joined below the roof. The
    restaurant that turned sits on the shaft in the gap."""
    b=city_parts()
    walls=bd.facade('b9ab98',.155,.17,pane=(.8,.56),frame='d3c7b4',lit=.4)
    concrete='b3a48c'
    k=.76*h
    for x,w,top in ((-.193,.19,.71),(.182,.185,.65)):
        b.block(x*k,0,top*h/2,w*k,.13*h,top*h,walls)
        b.block(x*k,0,(top+.008)*h,w*k,.13*h,.016*h,concrete)
    for x,r,top in ((-.308,.021,.73),(-.068,.025,.73),(.065,.025,.75),(.303,.025,.69)):
        b.vertical(x*k,0,0,top*h,r*h,concrete,n=12)
    b.block(0,0,.667*h,.11*k,.07*h,.068*h,walls)
    x=.065*k
    for z,top,r,R,m in ((.74,.775,.042,.042,concrete),(.775,.8,.05,.068,concrete),(.8,.822,.07,.07,'honey'),
                        (.822,.84,.074,.07,concrete),(.84,.88,.031,.031,concrete),(.88,1.,.007,.003,'e4e0d8')):
        b.vertical(x,0,z*h,top*h,r*h,m,R*h,n=16)
    b.block(x,0,h,.014*h,.014*h,.014*h,bd._spark('ff4a30',9.))
    return b


def gardos(h):
    """The Millennium Tower: a square brick keep with loggias, four domed turrets and a round lookout."""
    b=city_parts()
    brick,stone,roof='b5654a','e8dfcc','40352f'
    for z,top,w,m in ((0,.1,.44,stone),(.1,.3,.41,brick),(.295,.345,.43,stone),(.345,.5,.39,brick),(.49,.535,.4,stone)):
        b.block(0,0,(z+top)/2*h,w*h,w*h,(top-z)*h,m)
    for a in (-1,1):
        b.block(0,a*.2*h,.42*h,.21*h,.03*h,.15*h,stone)
        b.block(0,a*.212*h,.425*h,.11*h,.012*h,.1*h,'honey')
        b.block(a*.2*h,0,.42*h,.03*h,.21*h,.15*h,stone)
        b.block(a*.212*h,0,.425*h,.012*h,.11*h,.1*h,'honey')
        for c in (-1,1):
            for z,top,r,R,m in ((.53,.615,.052,.052,brick),(.615,.66,.061,.061,stone),(.66,.695,.054,.036,roof),
                                (.695,.715,.036,.006,roof),(.71,.77,.006,.004,'iron')):
                b.vertical(a*.135*h,c*.135*h,z*h,top*h,r*h,m,R*h,n=8)
    for z,top,r,R,m in ((.5,.78,.108,.108,brick),(.665,.68,.112,.112,stone),(.775,.855,.11,.121,stone),
                        (.855,1.,.088,.003,roof),(.98,1.05,.005,.003,'iron')):
        b.vertical(0,0,z*h,top*h,r*h,m,R*h,n=12)
    for i in range(8):
        a=(i+.5)*pi/4
        b.block(.1*h*sin(a),-.1*h*cos(a),.725*h,.036*h,.036*h,.075*h,'honey')
    return b


# Bridges first, so that no tree or house of the quays stands on their decks.
for label,parts,x,d,turn,length,glow in (('Brankov most',branko(),-12.2,43.4,.05,21.,.6),
                                         ('Gazela',gazela(),-12.9,58.5,-.09,16.,.3),
                                         ('Most na Adi',ada(5.9),-16.9,73.5,.13,18.,.4)):
    town.reserve(x,d,length,2.2,turn)
    bd.put(parts,label,x,d,town.base(d)-.9*town.size(d),turn,haze=town.air(d),flood=glow)
town.reserve(5.013,41.621,9.,9.,-.196)
town.reserve(5.,35.5,10.,5.)
town.hill(17.2,78.5,8.5,1.7,5.)
# The kit would draw every piece of the cut as a river with quays of its own.
town._river=lambda *_: None

bank=lambda d: .3*(interpolate(east,d)-interpolate(west,d))
quay([(-64,33),(-19,33)]+[(interpolate(west,d),d) for d in range(37,92,4)],bank)
quay([(interpolate(east,d),d) for d in range(91,36,-4)]+[(-6.6,33),(1,33)],bank)
quay([(1,33),(9,33)]+[(x,d) for d,x in danube[1:]],lambda d: 4.6)
rivers()

glass=dict(style='glass',pitch=.16,storey=.18)
town.reserve(*along(-3.3,46.5),4.6,7.,.1)
skyline(-3.95,50.,bd.skyscraper(4.75,1.7,1.1,tone='3c5674',**glass),.1,name='Kula Ušće 2',haze=.07)
skyline(-2.62,53.5,bd.skyscraper(5.9,1.7,1.1,crown='mast',tone='3f7c80',**glass),.1,name='Kula Ušće 1',haze=.09)
town.reserve(*along(-.1,56.),4.4,9.,.1)
skyline(-.17,62.5,genex(6.3),.05,name='Zapadna kapija',flood=.35,haze=.12)
skyline(8.05,78.5,gardos(3.4),.2,name='Gardoš',flood=.55,haze=.16)
# The new towers of Savamala, left of the bridges.
for u,d,h,w,l,crown in ((-9.95,60.,6.6,1.3,1.,'slope'),(-10.7,55.,3.5,1.1,.9,'flat'),(-11.7,57.,3.9,1.1,.9,'flat'),
                        (-12.6,54.,3.2,1.2,.9,'steps'),(-13.6,57.,3.6,1.,.9,'flat')):
    skyline(u,d,bd.skyscraper(h,w,l,tone='7f99ad' if h>5 else 'b4bcbd',crown=crown,**glass),.1,name='Beograd na vodi')
skyline(-13.4,43.,bd.church(4.4,1,wall='f0dfb6',trim='fff6e2',roof='8f4a3a',cap='5b7f72',head='onion',slim=.9),
        -.35,name='Saborna crkva',flood=.5)
skyline(7.05,71.5,bd.church(3.1,1,wall='f1e2bd',trim='fff6e2',roof='9a4f3c',cap='66877a',head='onion',slim=.9),
        -.4,name='Bogorodičina crkva',flood=.5)
skyline(10.3,73.,bd.church(3.5,1,wall='ecd08f',trim='fff1cf',roof='9a4f3c',cap='4f7466',head='helm',slim=.9),
        -.4,name='Nikolajevska crkva',flood=.5)

# The numbered blocks of New Belgrade, long slabs square to the streets.
for u,d,h,w,side in ((-4.1,62.,3.,5.6,0),(-5.2,71.,3.4,5.4,1),(-3.6,69.,3.1,7.,0),(-1.9,66.,2.8,5.6,1),
                     (-4.4,79.,3.3,8.4,0),(-2.4,77.,3.6,7.,1),(-.7,75.,3.,8.6,0),(1.1,71.,3.,7.,1),
                     (1.6,81.,3.4,9.,0),(3.7,75.,3.1,7.6,0),(5.1,69.,3.,5.8,1),(4.9,83.,3.4,8.6,0),
                     (-6.,87.,3.5,8.,1),(-3.3,88.,3.4,9.,0),(.3,88.,3.3,9.,0)):
    k=town.size(d)
    skyline(u,d,bd.skyscraper(h*k,w*k,1.2*k,style='slab',tone=('d5c8b2','c6b8a6','dccba9')[round(d)%3],
                              pitch=.29*k,storey=.31*k),town.turn+side*pi/2,name='Blokovi')

wood=Random(1521)
# The wooded park at the confluence hides the feet of the towers.
stand=[]
for _ in range(420):
    d=wood.uniform(34.6,49.)
    x=wood.uniform(interpolate(east,d)+1.3,1.5)
    if abs(d-43.4-.05*(x+12.2))>1.5 and all(hypot(x-a,d-c)>.95 for a,c in stand):
        stand.append((x,d))
        town.trees.append((x,d,town.ground(x,d),town.size(d)*wood.uniform(.4,.66)))

# Great War Island, wild woods with a sandy beach at the tip.
x,d=25.,62.2
k,z=town.size(d),town.base(d)-.9*town.size(d)
shape=[(cos(i*pi/14),sin(i*pi/14)) for i in range(28)]
b=city_parts()
for r,R,h,H,m in ((1.,.93,-.1,.1,'d9c49a'),(.93,.86,.1,.2,'6f7f49')):
    for (a,c),(e,f) in zip(shape,shape[1:]+shape[:1]):
        b.face([(9.6*r*a,2.1*r*c,h),(9.6*r*e,2.1*r*f,h),(9.6*R*e,2.1*R*f,H),(9.6*R*a,2.1*R*c,H)],m)
b.face([(8.2*a,1.8*c,.2) for a,c in shape],'6f7f49')
bd.put(b,'Veliko ratno ostrvo',x,d,z,.06,haze=town.air(d))
for _ in range(110):
    a,r=wood.uniform(0,2*pi),sqrt(wood.random())*.84
    u,v=move(x,d,.06,9.6*r*cos(a),2.1*r*sin(a))
    town.trees.append((u,v,z+.15,k*wood.uniform(.42,.8)))

for u,d,parts,turn in ((-7.75,46.5,bd.ship(3.6,'cruise',hull='2f4a66'),1.5),(7.9,58.,bd.ship(3.4,'cargo'),.1),
                       (-6.1,67.,bd.ship(1.6,'tug'),1.8)):
    bd.put(parts,'Brod',*along(u,d),town.base(d)-.9*town.size(d),turn,haze=town.air(d),flood=.2)

blocks=Random(1961)


def kinds(x,d):
    if x<interpolate(west,d):
        return blocks.choice(('old','quarter','quarter','quarter','park') if d<66 else ('villas','villas','park','industry'))
    if d<43.5:
        return 'park'
    if x>11 and d>66:
        return blocks.choice(('old','old','old','villas')) if d<86 else blocks.choice(('villas','field','villas','copse'))
    # Long slabs on wide lawns.
    return blocks.choice(('estate','estate','estate','estate','park') if d<92 else ('estate','villas','park','industry'))


def land(x,d):
    k=town.size(d)
    return x-4*k<interpolate(danube,d+3*k)


town.fill(kinds=kinds,where=land,walls=('d2c6b2','c4b7a3','e3cfa8','b5ab9d','d9bd94','c9ad8c','aeb0ae'),
          roofs=('9c5341','a86550','84493d','8d6457'),floors=(3,3,4),roof=('gable','hip'),rise=.34,
          slabs=(4,5,6,8),lit=.38,glow=.8,lamps=5,leafy=1.4)
town.stats()

bd.plain('Srem',1716,near=104.,far=150.,level=town.base(104.),top=.3735,haze=(.4,.62),sky=.16,leafy=.55)
fruska=bd.hills('Fruška gora',[(-34,.05),(-8,.06),(-3,.11),(0,.21),(2,.36),(4,.53),(5.6,.65),(6.8,.68),(8.2,.64),(10.5,.59),
                        (13,.53),(16,.42),(19,.32),(23,.2),(34,.1)],d=190.,foot=.3748,haze=.58,sky=.2,seed=4,detail=.7)
bd.put(bd.tv_tower(1.7,wide=.8),'Iriški venac',*fruska.crest(4.6),haze=.5,paint=True)
bd.hills('Košutnjak',[(-34,1.1),(-24,1.25),(-19,1.1),(-15.5,.8),(-12.5,.42),(-10,.16),(-8,.04),(34,.03)],
         d=120.,foot=.389,haze=.42,seed=9,lights=40,detail=.7)

group('16  •  The park')
# Paths are inlaid in the lawn. The raised terrace walks, outlooks,
# benches and wrought iron carry their own depth in the mobile model.
walk=[(-114,13),(-98,6.146),(-83,-8.972),(-67,-6.343),(-52,1.6),(-43,6.6),
      (-37,5.4),(-31,-1.2),(-26,-4.9),(-20,-5.),(-16,-2.197),
      (-11,1.684),(-9,gate),(-6.65,gate)]
avenue=[(-4.633,-18.79),(1.34,-20.66),(8.743,-17.877),(13.6,-15.103),
        (18.308,-14.813),(23.951,-17.334),(37.713,-19.733),(51.339,-23.557)]


def heading(d):
    """The direction of the walk, on its way to the gate."""
    return atan2(.1,interpolate(walk,d+.05)-interpolate(walk,d-.05))


def by(o,d):
    """A point o metres to the right of the middle of the walk."""
    a=heading(d)
    return interpolate(walk,d)+o*sin(a),d-o*cos(a)


def breadth(d):
    """Half the width of the walk."""
    return 1.41+.75*smooth((-12-d)/50)


def parkway(i,j):
    d=-106+j*.35
    x,d=by((i/6-1)*breadth(d),d)
    return xyz(x,d,lawn(x,d)+.047)


def branch(i,j):
    x=-4.627+j*.4
    d=interpolate(avenue,x)-(i/5-1)*1.146
    return xyz(x,d,lawn(x,d)+.039)


def footpath(name,line,half,lift=.034,m='Gravel walk'):
    """A narrow path along a smooth curve through the given points."""
    middle_line=[]
    ends=[line[0],*line,line[-1]]
    for a,b,c,e in zip(ends,ends[1:],ends[2:],ends[3:]):
        n=max(2,round(hypot(c[0]-b[0],c[1]-b[1])/.5))
        for k in range(n):
            t=k/n
            middle_line.append([.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,e)])
    middle_line.append(line[-1])

    def at(i,j):
        (x,d),(a,b),(c,e)=middle_line[j],middle_line[max(0,j-1)],middle_line[min(len(middle_line)-1,j+1)]
        o,h=(i/4-1)*half,hypot(c-a,e-b)
        x,d=x+o*(e-b)/h,d-o*(c-a)/h
        return xyz(x,d,lawn(x,d)+lift)
    grid_mesh(name,8,len(middle_line)-1,at,m)


def plaza(name,x,d,r,lift=.041,m='Gravel walk',r0=0.):
    """A round place that follows the ground."""
    def at(i,j):
        q=r0+(r-r0)*j/6
        X,D=x+q*cos(i*tau/48),d+q*sin(i*tau/48)
        return xyz(X,D,lawn(X,D)+lift)
    grid_mesh(name,48,6,at,m)


grid_mesh('Ground cover • path',12,283,parkway,'Gravel walk')
grid_mesh('Ground cover • avenue',10,139,branch,'Gravel walk')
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
        tilt=heading(d)
        L=(b-a)/m/sin(tilt)
        x,d=by(-breadth(d)-.28,d)
        h=lawn(x,d)
        q=city_parts()
        q.block(0,0,.228,L+.046,.562,1.162,'Bastion trim')
        q.block(0,0,.839,L+.029,.701,.112,'Lintel')
        q.block(0,0,.923,L-.019,.671,.098,'Moulding')
        if i%8==0:
            q.block(0,0,.61,.738,.804,1.474,'Bastion trim')
            q.block(0,0,1.403,.851,.904,.122,'Lintel')
        q.draw('Promenade wall',x,d,h,tilt).scale=(1.,1.,.56)


parapet(-24.6,-12.171)
for x,d,z,h,power in [(-3.39,2.462,upper,1.926,13),(1.089,1.271,upper,1.879,17),
                       (5.971,1.22,upper,2.032,21),(8.135,3.617,upper,1.956,14),
                       (-4.825,-7.785,middle,1.991,17),(-.313,-6.224,middle,1.897,8),
                       (5.671,-5.557,middle,1.869,19),(10.617,-5.07,middle,2.078,16)]:
    city_lamp(x,d,z+.019,h,power=power)
for k,d in enumerate((-10.348,-15.443,-22.4,-28.4,-36.2,-43.4,-50.4,-58.2,-66.,-74.4,-83.5,-94.4)):
    x,d=by((-1 if k%2 else 1)*(breadth(d)+.24),d)
    city_lamp(x,d,lawn(x,d)-.019,2.02,power=115)
for x in (2.131,8.49,14.336,19.82,25.37,31.45):
    d=interpolate(avenue,x)+1.298
    city_lamp(x,d,lawn(x,d)-.063,2.02,power=70)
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


def visitor(x,d,z,orientation,coat,seated=False):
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
        foot=(u,v,.041)
        p.tube((a,0,waist),joint,.064,'Apron',.051,6)
        p.tube(joint,foot,.048,'Apron',.036,6)
        p.tube(foot,(u,v+.117,.041),.039,'Boots',n=6)
        elbow=(a*2.126,.087,waist+.116)
        hand=(a*1.844,.309 if seated else .112-s*.077,waist+(.118 if seated else -.074))
        p.tube((a*1.563,0,waist+.298),elbow,.054,coat,.042,6)
        p.tube(elbow,hand,.043,coat,.032,6)
        roundel(p,*hand,.036,.068,'Skin')
    p.draw('Kalemegdan visitors',x,d,z,orientation).scale=(.53,.53,.53)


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
    p.draw('Bench',x,d,z,rot).scale=(.76,.76,.76)


for x,d,z,a in [(2.56,2.873,upper+.037,-.169),(-1.639,-3.862,middle+.041,.294),
                (7.529,-16.834,lawn(7.529,-16.834),.557),(16.069,-13.157,lawn(16.069,-13.157),-.233)]:
    bench(x,d,z,a)
for spec in [(*move(base_x,base_d,-.293,-1.099,-.864),upper+.436,1.273,'Apron'),
             (.276,1.226,upper+.037,2.348,'Coral'),(.572,1.571,upper+.037,2.816,'Linen'),
             (*move(2.56,2.873,-.169,.227,-.044),upper+.037,pi-.169,'Raincoat',True),
             (5.361,2.734,upper+.037,.772,'Jacket'),(-3.715,-7.715,middle+.041,1.644,'Jacket'),
             (-2.22,-7.471,middle+.041,-1.616,'Linen'),(4.646,-5.845,middle+.041,3.726,'Raincoat')]:
    visitor(*spec)


group('17  •  Plane trees and linden groves')
# Layers of overlapping leaf sprays, dark inside and pale in the high
# sunlight. Their branches are carried with the same projected crown.
greens=['466a34','5a8038','7fa048','a3b54a','c3cf62','a8b84c','d3c95c','64893c','92b35a','4a7044']
crowns=Batch([foliage('Riverside '+str(k),h) for k,h in enumerate(greens)])
boughs=city_parts()


def detail(x,d):
    """Sprays on a tree, twigs on a spray and leaves on a twig."""
    if d>-9.5 and (abs(x)>15.5 or d>15):
        return 8,12,2
    return (9,15,3) if d<-64 or abs(x)>15.5 else (12,17,3)


def spray(p,r,stretch,kind,twigs,leaves):
    def spot(a,u,z):
        return p+xyz(cos(a)*u,sin(a)*u,z*stretch)*r
    dark,body,pale=kind
    # Leafy twigs grow from a shaded bud. The tips turn out in pairs
    # before the stem curls down under its own weight.
    for j in range(twigs):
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
        for i in range(leaves):
            bud=mid.lerp(stem,.97*(i+1)/leaves)
            tip=bud+axis*r*garden.uniform(.16,.288)
            tip+=tangent*r*garden.uniform(.144,.417)*(1 if i%2 else -1)
            tip+=up*r*garden.uniform(-.264,.174)
            k=bud.lerp(tip,.54)+up*r*.068
            side=(tip-bud).cross(up).normalized()*r*garden.uniform(.069,.138)
            index=garden.choice((shade,body,pale)) if z>.14 else garden.choice((shade,body,dark))
            crowns.face([bud,k-side,tip,k+side],index)


def linden(x,d,z,h,spread=1,autumn=False):
    if not lots.fits(x,d,.09*h,.09*h) or not seen(x,d,z+h): return
    span=TreeSpan(x,d,z,crowns,boughs)
    count,twigs,leaves=detail(x,d)
    # A bent, tapering trunk. The leader and branches reach the centres
    # of the sprays, including the little shade crowns below the fork.
    base=Vector((x,d,z-.091))
    fork=base+Vector((.024,-.01,.36))*h
    boughs.tube(base,fork,.026*h,'Bark',.016*h,n=8 if leaves>2 else 5)
    shade=garden.choice([(1,3,6),(1,2,4)]) if autumn else garden.choice([(0,1,5),(1,2,3),(0,7,3),(9,7,8)])
    for i in range(count):
        a=i*2.4+garden.uniform(-.234,.231)
        high=.448+.444*(i+.5)/count
        u=.014+sin((high-.308)*5.26)*garden.uniform(.113,.239)*spread
        end=base+Vector((.032+cos(a)*u,sin(a)*u,high))*h
        joint=fork.lerp(end,.412)+up*(.018*h)
        if i%2==0 or count>9:
            boughs.tube(fork,joint,.011*h,'Bark',.008*h,n=3)
            boughs.tube(joint,end,.008*h,'Bark',.003*h,n=3)
        r=h*garden.uniform(.121,.161)*(1.03 if count>9 else 1.1)
        spray(xyz(*end),r*spread,1.079/spread,shade,twigs,leaves)
    span.finish()


def flush():
    boughs.draw('Riverside avenue • boughs',0,0,0)
    crowns.flush('Riverside avenue')['breeze']=.358


def bush(x,d,z,r,stretch=1.,gold=False):
    if not seen(x,d,z+r): return
    shade=garden.choice([(2,3,6),(1,3,4)]) if gold else garden.choice([(0,1,2),(0,1,5),(0,7,3),(1,2,3),(9,7,8)])
    for j in range(4):
        a=j*2.399
        u=.371*r if j else 0
        spray(xyz(x+u*sin(a),d+u*cos(a),z+(.621 if not j else .282)*r*stretch),
              r*(.757 if j else .838),stretch,shade,*detail(x,d)[1:])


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
              (18.343,-.104,6.343),(15.937,-3.421,5.828),(19.963,-3.892,4.122)]:
    linden(x,d,lawn(x,d),h,garden.uniform(.861,1.191),garden.random()<.227)
for i in range(52):
    d=garden.uniform(-7,14.664)
    x=garden.uniform(18,42)
    if not 2.42<d%6.41<3.848:
        continue
    # Centre the trunks in the gaps between rows, clear of the eaves.
    d+=1.738
    linden(x,d,lawn(x,d),garden.uniform(3.4,5.4),garden.uniform(.869,1.197),garden.random()<.278)
flush()

# Willow and alder trace the shore. Preserve the opening for the landing
# below the wooded island and a flash of the river beyond the bend.
boughs=city_parts()
for i in range(84):
    d=garden.uniform(-8.316,25.511)
    x=island_edge(d)-garden.uniform(3.2,21.442)
    if x< -45 or (-18.544<x and 6.561<d<11.813):
        continue
    h=garden.uniform(2.233,4.45)
    linden(x,d,island_z(x,d),h,garden.uniform(.811,1.202),garden.random()<.128)
for i in range(46):
    d=-8.047+i*.744
    x=island_edge(d)-garden.uniform(.674,1.616)
    if x< -46 or 8.89<d<11.028:
        continue
    bush(x,d,island_z(x,d)-.229,garden.uniform(.489,1.167),garden.uniform(.898,1.796),i%15==4)
for i in range(67):
    d=-33+i*.842
    x=edge(d)+garden.uniform(.249,1.062)
    if x< -25 or d<9 and i%4:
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
flush()

group('18  •  River landing')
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

group('19  •  Ivy and meadow flowers')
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
for i in range(430):
    d=gardener.uniform(-100,-10)
    x=gardener.uniform(max(edge(d)+.69,-31),32)
    s,t=trench(x,d)
    if (abs(x-interpolate(walk,d))<3.3 or abs(d-interpolate(avenue,x))<1.358 or s>-2.4 and -3.4<t<9.5
            or any(hypot(x-a,d-b)<r+1.4 for a,b,r,_ in places)):
        continue
    r=gardener.uniform(.177,.593)
    if seen(x,d,2):
        tuft(xyz(x,d,lawn(x,d)-.058),gardener.uniform(.156,.417),r,gardener.randrange(8,19),
             gardener.choice([0,1,1,2,2]))
for i in range(230):
    d=gardener.uniform(-24,20)
    x=edge(d)+gardener.uniform(.217,1.739)
    upper_bank=lawn(x,d)
    if upper_bank>.069:
        tuft(xyz(x,d,upper_bank-.053),gardener.uniform(.271,.671),gardener.uniform(.193,.476),15,1)
for i in range(170):
    d=gardener.uniform(-14,25)
    x=island_edge(d)-gardener.uniform(.533,2.073)
    z=island_z(x,d)
    if z>.049 and not (9.21<d<11.304):
        tuft(xyz(x,d,z-.087),gardener.uniform(.312,.671),gardener.uniform(.164,.572),12,i%3)

group('20  •  Evening in the park')
# People and furniture. An adult stands .6 m tall, like the visitors on the walls.
crowd=Random(1867)
SKIN=['a36643','c1845a','ebad87','875644','dca07a']
HAIR=['49342a','322a23','c9a279','6b4a30','8f8a84']
TOPS=['f4efe2','e9e4da','d3dfe6','8fb0c6','456981','b3383a','e58a9a','efbb68','f0d9a8','7d5a8c','3e7d68','d2603f','6fa3a8','9c1323']
TROUSERS=['293445','443b3a','4a595f','594236','c9bda4','5b7a94','e4dccb']
RUGS=[('c8402f','f4e6cf'),('3f7f96','f2ead6'),('e9b44c','fff3da'),('6a8f4f','f4ecd2'),('b65a7a','f6e2d8')]
# Legs, trunk and arms in units of the body's height, looking along x.
POSES={
    'stand':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.04,.165,.47)]),
    'walk':([(0,.04,.48),(.13,.045,0)],(0,.46,.01,.81),[(0,.13,.79),(.1,.16,.49)]),
    'point':([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.2,.14,.72)]),
    'sit':([(0,.06,.06),(.24,.08,.2),(.41,.08,.02)],(0,.02,-.06,.39),[(-.05,.13,.37),(.14,.13,.17)]),
    'chair':([(0,.06,.27),(.25,.07,.27),(.26,.07,0)],(0,.25,-.03,.62),[(-.02,.13,.6),(.16,.12,.33)]),
    'play':([(0,.06,.27),(.25,.09,.27),(.26,.1,0)],(0,.25,.01,.62),[(.01,.13,.6),(.2,.12,.5)]),
    'lie':([(0,.05,.05),(.46,.06,.04)],(0,.05,-.36,.07),[(-.33,.13,.07),(-.08,.18,.04)]),
    'ride':([(-.13,.05,.53),(.07,.06,.4),(-.02,.06,.13)],(-.14,.5,.04,.83),[(.02,.13,.8),(.21,.12,.57)])}


class Corner(city_parts):
    """Local axes inside a shared set of parts."""
    def __init__(self,into,x=0.,y=0.,z=0.,a=0.,k=1.):
        super().__init__()
        self.into, self.o, self.k=into, (x,y,z), k
        self.c, self.s=cos(a)*k, sin(a)*k
        self.size=k*getattr(into,'size',1.)

    def at(self,u,v,w=0.):
        x,y,z=self.o
        p=x+self.c*u-self.s*v, y+self.s*u+self.c*v, z+self.k*w
        return self.into.at(*p) if isinstance(self.into,Corner) else p

    def add(self,vs,fs,m):
        x,y,z=self.o
        self.into.add([(x+self.c*u-self.s*v,y+self.s*u+self.c*v,z+self.k*w) for u,v,w in vs],fs,m)


def near(f,u,v,w=0.,a=0.):
    """A frame for furniture, which is drawn for people .375 m tall."""
    return Corner(f,u,v,w,a,1.6)


def spot(f,u,v,w=0.):
    """The place in the scene of a point in a frame."""
    return xyz(*(f.at(u,v,w) if isinstance(f,Corner) else (u,v,w)))


def person(f,u,v,w=0.,a=0.,pose='stand',h=.6,top=None,legs=None,limbs=True):
    g=Corner(f,u,v,w,a,h*crowd.uniform(.93,1.07)/getattr(f,'size',1.))
    leg,(x0,z0,x1,z1),(p,q)=POSES[pose]
    top,legs,skin=top or crowd.choice(TOPS), legs or crowd.choice(TROUSERS), crowd.choice(SKIN)
    for s in (-1,1) if limbs else ():
        k=s if pose=='walk' else 1
        for i,j in zip(leg,leg[1:]):
            g.tube((i[0]*k,i[1]*s,i[2]),(j[0]*k,j[1]*s,j[2]),.044,legs,n=4)
        g.tube((p[0],p[1]*s,p[2]),(q[0]*(-k if pose=='walk' else 1),q[1]*s,q[2]),.03,skin,n=3)
    t, e=Vector((x1-x0,0,z1-z0)).normalized(), Vector((x1,0,z1))
    g.tube((x0,0,z0),e,.1,top,.122,n=6)
    g.tube(e+t*.01,e+t*.15,.06,skin,.075,n=5)
    g.tube(e+t*.125,e+t*.2,.084,crowd.choice(HAIR),.05,n=5)


def child(f,u,v,w=0.,a=0.,pose='stand'):
    person(f,u,v,w,a,pose,crowd.uniform(.34,.43))


def group_of(f,u,v,w,a,count,spread=.27):
    """A few people walking side by side, a child among them now and then."""
    for i in range(count):
        t=(i-(count-1)/2)*spread
        (child if i==2 else person)(f,u-t*sin(a)+crowd.uniform(-.06,.06),v+t*cos(a)+crowd.uniform(-.06,.06),w,
                                      a+crowd.uniform(-.2,.2),'walk')


def chat(f,u,v,w,count,r=.27):
    """People standing in a ring."""
    a=crowd.uniform(0,tau)
    for i in range(count):
        t=a+i*tau/count+crowd.uniform(-.3,.3)
        person(f,u+r*cos(t),v+r*sin(t),w,t+pi,crowd.choice(('stand','stand','point')))


def blanket(f,u,v,w=0.,a=0.,count=3,kids=0):
    """People on a rug in the grass."""
    g=near(f,u,v,w,a)
    m,s=crowd.choice(RUGS)
    g.block(0,0,.007,.62,.5,.014,m)
    for k in (-1,0,1):
        g.block(.19*k,0,.0165,.05,.48,.005,s)
    for k,(i,j) in enumerate([(-.19,.02),(.17,.08),(0,-.2),(-.36,-.24),(.4,-.14)][:count]):
        person(g,i,j,.02,pi/2-a+crowd.uniform(-1.2,1.2),'lie' if k==1 and crowd.random()<.45 else 'sit')
    for k in range(kids):
        child(g,.5+.2*k,.12-.3*k,0,crowd.uniform(0,tau),crowd.choice(['sit','stand']))
    g.block(.02,.13,.05,.1,.07,.07,'a9743f')


def dog(f,u,v,w=0.,a=0.,m='8a5a34',k=.28):
    g=Corner(f,u,v,w,a,k)
    g.tube((-.4,0,.5),(.35,0,.56),.16,m,.18,n=6)
    for x in (-.32,.27):
        for y in (-.09,.09):
            g.tube((x,y,.48),(x+.02,y,0),.055,m,.04,n=3)
    g.tube((.34,0,.68),(.72,0,.76),.14,m,.07,n=5)
    g.tube((-.42,0,.6),(-.72,0,.86),.045,m,.02,n=3)


def parasol(f,u,v,w,r,h,m,s=None):
    f.vertical(u,v,w,w+h,.013,'e9e2d2',n=5)
    ring=[(u+r*cos(k*tau/8),v+r*sin(k*tau/8)) for k in range(9)]
    for k in range(8):
        p,q,c=ring[k],ring[k+1],m if k%2 else s or m
        f.face([(*p,w+h-.3*r),(*q,w+h-.3*r),(u,v,w+h+.02)],c)
        f.face([(*p,w+h-.3*r-.045),(*q,w+h-.3*r-.045),(*q,w+h-.3*r),(*p,w+h-.3*r)],c)


def table(f,u,v,w,count=3,cloth='fbf3e2',a=0.):
    """A small round table with four chairs and a candle."""
    f.vertical(u,v,w,w+.15,.016,'iron',n=5)
    f.vertical(u,v,w+.145,w+.158,.13,cloth,n=9)
    f.vertical(u+.03,v-.03,w+.158,w+.2,.016,'Lantern bulb',.02,n=5)
    for k in range(4):
        t=a+k*pi/2
        g=Corner(f,u+.235*cos(t),v+.235*sin(t),w,t+pi)
        g.block(-.01,0,.082,.1,.11,.012,'7c5233')
        g.block(-.062,0,.15,.012,.11,.07,'7c5233')
        for j in (-.05,.05):
            g.block(-.01,j,.038,.09,.008,.076,'iron')
        if k<count:
            person(g,-.02,0,0,0,'chair')


def seat(f,u,v,w,a,count=2,l=.66):
    """A park bench looking along x."""
    g=near(f,u,v,w,a)
    g.block(0,0,.084,.13,l,.018,'8a5a35')
    g.block(-.075,0,.165,.018,l,.075,'80502f')
    for s in (-1,1):
        g.block(-.02,.4*l*s,.038,.12,.024,.074,'iron')
    for k in range(count):
        person(g,-.01,(k-(count-1)/2)*.21+.03,0,crowd.uniform(-.3,.3),'chair')


def bicycle(f,u,v,w,a,m,rider=True):
    g=Corner(f,u,v,w,a,.57)
    for x in (-.3,.3):
        archivolt(g,x,-.01,.2,.15,.15,.034,.02,'2b2d33',9,0,tau)
    for p,q in [((-.3,0,.2),(-.04,0,.18)),((-.04,0,.18),(-.14,0,.5)),((-.04,0,.18),(.23,0,.47)),
                ((-.13,0,.45),(.23,0,.47)),((.3,0,.2),(.2,0,.57)),((.2,-.12,.57),(.2,.12,.57))]:
        g.tube(p,q,.02,m,n=4)
    g.block(-.15,0,.51,.13,.07,.03,'2b2d33')
    if rider:
        person(f,u,v,w,a,'ride')


surface('Lantern bulb','ffe2ae',.3,glow=3.6)


def bulbs(f,p,q,count,sag,r=.036):
    """A string of bulbs that glow at night."""
    last=p
    for k in range(1,count+1):
        t=k/count
        now=tuple(i+(j-i)*t for i,j in zip(p,q))
        now=(*now[:2],now[2]-4*sag*t*(1-t))
        f.tube(last,now,.007,'iron',n=3)
        if k<count:
            lathe(f,now[0],now[1],[(now[2]-1.9*r,.4*r),(now[2]-r,r),(now[2]-.2*r,.4*r)],'Lantern bulb',5)
        last=now


# Limes, planes, chestnuts and lilac: a spray of small leaves at the end of every branch,
# the light ones on top. The last tints are blossoms.
TINTS=['5f9240','86b44e','abcc62','cfe482','7fa565','a1c278','c0d892','e2edbe','4f8242','6ea553','92c068','b8d67e',
         'fbf4e6','f2c9d2','d8323c','f08a3a','f6cf52','a88ad2','e8779e']
LIME,PLANE,CHESTNUT=(0,1,2,3),(4,5,6,7),(8,9,10,11)


def leaf_tone(tone):
    """Leaves of the near trees let more of the low sun through."""
    m=foliage('Park • '+tone,tone)
    for node in m.node_tree.nodes:
        if node.type=='MIX_SHADER':
            node.inputs[0].default_value=.47
    return m


leafage=Batch([leaf_tone(h) for h in TINTS])
twigs,wood=city_parts(),Random(5038)


def leafy(p,w,h,tint,n,size=.27):
    """Leaves round the end of a branch, each about size metres long with two small ones beside it."""
    for j in range(n):
        a,u=2.4*j+wood.uniform(-.4,.4), wood.uniform(-.9,1.)
        out,side=xyz(cos(a),sin(a),0), xyz(-sin(a),cos(a),0)
        end=p+out*w*sqrt(1-.8*u*u)*wood.uniform(.72,1.08)+up*h*u
        way=(out*.8+side*wood.uniform(-.7,.7)+up*wood.uniform(-.55,.45)).normalized()*size*wood.uniform(.75,1.2)
        shade=tint[1:] if u>.02 else tint[:2]
        root,t=end-way, way.cross(up).normalized()*size*wood.uniform(.2,.28)
        mid=root.lerp(end,.5)+up*.07*size
        leafage.face([root,mid-t,end,mid+t],wood.choice(shade))
        for s in (-1,1):
            q=p.lerp(end,wood.uniform(.45,1.1))
            e=q+(out*.3+side*.5*s+up*wood.uniform(-.3,.3)).normalized()*size*.72
            t=(e-q).cross(up).normalized()*size*.17
            m=q.lerp(e,.55)+up*.05*size
            leafage.face([q,m-t,e,m+t],wood.choice(shade))


def inner(x,d,z,h,wide,low,high,count,tint,size):
    """Broad leaves in the shade of the crown close the gaps between the sprays."""
    for j in range(count):
        a,t=2.4*j, (j+.5)/count
        w=wide*h*sin(pi*(.16+.74*t))*wood.uniform(.2,1.)
        p=xyz(x+w*cos(a),d+w*sin(a),z+h*(low+(high-low)*t))
        out,side=xyz(cos(a),sin(a),0)*size, xyz(-sin(a),cos(a),wood.uniform(-.5,.5))*.72*size
        leafage.face([p-out,p-side+up*.4*size,p+out-up*.4*size,p+side+up*.4*size],wood.choice(tint[:2]))


def broad(x,d,h,tint=LIME,wide=1.,ends=58,n=11,low=.34,bloom=None):
    """A broad crown of separate clouds on a forked trunk. Chestnuts carry candles of the colour bloom."""
    z=lawn(x,d)
    row=TreeSpan(x,d,z,leafage,twigs)
    twigs.tube((x,d,z-.05),(x,d,z+.45*h),.024*h,'Bark',.015*h,7)
    for j in range(ends):
        t,a=(j+.5)/ends, 2.4*j+wood.uniform(-.2,.2)
        w=wide*h*.32*sin(pi*(.24+.7*t))*(1. if j%3 else .5)*wood.uniform(.9,1.1)
        c=x+w*cos(a),d+w*sin(a),z+h*(low+.04+(.88-low)*t)
        if j%3==1:
            twigs.tube((x,d,z+(low+.05)*h),c,.011*h,'Bark',.003*h,4)
        leafy(xyz(*c),.12*h*wide**.5,.095*h,tint,n,.058*h+.09)
        if bloom and j%3 and t>.2:
            p=xyz(*c)+xyz(cos(a),sin(a),0)*.07*h+up*.07*h
            for i in range(2):
                q=p+xyz(cos(a+1.6*i),sin(a+1.6*i),0)*.05*h*i-up*.03*h*i
                for k in range(2):
                    s,e=xyz(cos(k*pi/2+a),sin(k*pi/2+a),0)*.034, up*(.032*h+.04)
                    leafage.face([q-e*.5,q-s,q+e,q+s],bloom)
    inner(x,d,z,h,.25*wide,low+.06,.86,80,tint,.089*h)
    row.finish()


def shrub(x,d,r,bloom=None,z=None,tint=CHESTNUT):
    """A round shrub, in flower if bloom names a tint."""
    z=lawn(x,d) if z is None else z
    row=TreeSpan(x,d,z,leafage)
    for j in range(9):
        a,w=2.4*j, r*.66*sqrt((j+.3)/9)
        leafy(xyz(x+w*cos(a),d+w*sin(a),z+r*(.72-.5*(w/r)**2)),.44*r,.42*r,tint,9,.1+.14*r)
    if bloom:
        for j in range(round(70*r)):
            a,e=2.4*j, wood.uniform(.1,1.35)
            p=xyz(x+r*1.02*cos(a)*cos(e),d+r*1.02*sin(a)*cos(e),z+r*(.3+.86*sin(e)))
            s,t=xyz(.055,0,0),xyz(0,.022,.05)
            leafage.face([p-s,p-t,p+s,p+t],bloom)
    row.finish()


def blossom(p,h,bloom):
    """A garden flower: three blades and two heads turned to the walk."""
    for k in range(3):
        a=wood.uniform(0,pi)
        s=xyz(cos(a),sin(a),0)
        tip=p+up*h*wood.uniform(.7,1.)+s*h*wood.uniform(-.4,.4)
        leafage.face([p-s*.02,p.lerp(tip,.55)+s*.036,tip,p.lerp(tip,.55)-s*.036],wood.choice((1,2,5,10)))
    for k in range(2):
        q=p+up*h*wood.uniform(.8,1.12)+xyz(wood.uniform(-.07,.07),wood.uniform(-.06,.06),0)
        s,t=xyz(wood.uniform(.042,.062),0,0), xyz(0,.026,wood.uniform(.042,.06))
        leafage.face([q-s,q-t,q+s,q+t],bloom)


group('21  •  The dry moat')
f=city_parts()
wall=Corner(f,moat_x,moat_d,0.,moat_turn)                # along the wall, then back into it
moat=Corner(f,moat_x,moat_d,moat_floor,moat_turn)
stone=Random(1717)
foot,top,reach=moat_floor-.4,4.2,29.
batter=lambda z: -.09*(top-z)                            # the face leans back


def masonry(g,u0,u1,z0,z1,face,rows,keep=lambda u,z: True):
    """Uneven courses of ashlar with a little relief."""
    h=(z1-z0)/rows
    for j in range(rows):
        z,u=z0+(j+.5)*h,u0
        while u<u1:
            w=min(stone.uniform(.46,1.12),u1-u)
            if keep(u+w/2,z):
                m='Aged brick' if stone.random()<.05 else stone.choice(ashlar[:7]+ashlar[:4])
                g.block(u+w/2,face(z)+.05-stone.uniform(0,.045),z,w-.022,.16,h-.02,m)
            u+=w


panel(wall,[(batter(foot),foot),(2.9,foot),(2.9,top),(0,top)],.5*reach,reach,'Foundation',True)
wall.block(.5*reach,1.62,top+.02,reach,2.5,.07,'Fresh grass')
masonry(wall,1.2,reach,moat_floor-.1,top-.06,batter,10,lambda u,z: abs(u-13.4)>1.7)
for k in range(20):
    wall.block(1.5+1.45*k,.12,top+.05,1.43,.5,.14,'Lintel' if k%4==2 else 'Bastion trim')
merlons=[2.9+2.35*k for k in range(12)]
for u in merlons:
    wall.block(u,.16,top+.3,1.72,.36,.4,'Bastion trim')
    wall.block(u,.16,top+.52,1.8,.44,.07,'Moulding')
for u in (4.3,8.6,18.3,23.2):                            # gun ports under arches of brick
    y=batter(2.75)-.09
    archivolt(wall,u,y-.05,2.75,.3,.3,.17,.12,'Aged brick',9)
    for s in (-1,1):
        wall.block(u+.385*s,y+.01,2.53,.17,.12,.44,'Aged brick')
    wall.block(u,y+.01,2.27,.98,.15,.09,'Lintel')
    polygon(wall,[(u-.3,2.32),(u+.3,2.32)]+[(u+.3*cos(k*pi/8),2.75+.3*sin(k*pi/8)) for k in range(9)],y-.02,.08,'Embrasure')

# The brick gate between the two courts, in the manner of the baroque gates of the fortress.
g=Corner(moat,13.4,-.42,0.)
W,H,r,spring=1.62,3.35,.64,1.02
for s in (-1,1):
    g.block(s*(r+W)/2,0,.5*H-.2,W-r,1.25,H+.4,'Aged brick')
    for k in range(6):
        g.block(s*(r+.1),-.66,(k+.5)*spring/6,.24+.07*(k%2),.1,spring/6-.012,ashlar[(k+1)%4])
    for x in (1.03,1.45):
        g.block(s*x,-.68,.5*H,.21,.14,H,'Bastion trim')
        g.block(s*x,-.69,.12,.29,.2,.24,'Lintel')
        g.block(s*x,-.69,H-.17,.29,.2,.12,'Moulding')
    g.block(s*1.24,-.79,1.62,.1,.12,.2,'Candlelight')
    g.block(s*1.24,-.79,1.75,.14,.16,.05,'Wrought iron')
for k in range(12):
    a,b=k*pi/12,(k+1)*pi/12
    u,v,z,Z=r*cos(a),r*cos(b),spring+r*sin(a),spring+r*sin(b)
    panel(g,[(u,z),(u,H),(v,H),(v,Z)],0,1.25,'Aged brick')
    R=r+(.32 if k%2 else .26)
    panel(g,[(c*cos(t),spring+c*sin(t)) for c,t in ((r,a),(R,a),(R,b-.015),(r,b-.015))],-.67,.12,ashlar[(k+3)%5])
arch(g,0,spring,r,spring,.35,.12,'Embrasure')
for s in (-1,1):                                         # both leaves of the door stand open
    g.block(s*(r-.05),-.1,.62,.06,.7,1.24,'Oiled oak')
for z,w,y,h,m in ((H+.05,3.5,1.42,.14,'Lintel'),(H+.16,3.62,1.5,.09,'Moulding')):
    g.block(0,-.02,z,w,y,h,m)
polygon(g,[(-1.72,H+.2),(1.72,H+.2),(0,H+.86)],-.7,.5,'Bastion trim')
polygon(g,[(-1.2,H+.29),(1.2,H+.29),(0,H+.74)],-.73,.1,'Aged brick')
for x,z in ((-1.62,H+.24),(1.62,H+.24),(0,H+.84)):
    lathe(g,x,-.45,[(z,.1),(z+.08,.07),(z+.12,.12),(z+.24,.15),(z+.36,.1),(z+.41,.02)],'Moulding',8)

# The round tower at the end of the wall.
q=Corner(f,moat_x,moat_d,0.,-pi/2)
lathe(q,0,0,[(foot,2.02),(5.3,1.72)],'Foundation',24)
for j in range(15):
    z=moat_floor-.05+(j+.5)*.27
    r=2.02-.3*(z-foot)/(5.3-foot)
    for k in range(17):
        a=(k+.5*(j%2))*tau/17
        if cos(a)>-.35:
            c=Corner(q,(r-.03+stone.uniform(0,.05))*cos(a),(r-.03+stone.uniform(0,.05))*sin(a),z,a)
            c.block(0,0,0,.12,tau*r/17-.025,.25,'Aged brick' if j in (5,11) else stone.choice(ashlar[:7]+ashlar[:4]))
lathe(q,0,0,[(5.24,1.74),(5.36,1.98),(5.5,2.02)],'Bastion trim',24)
for k in range(24):
    c=Corner(q,0,0,0,k*tau/24)
    c.block(1.82,0,5.18,.24,.15,.24,'Lintel')
lathe(q,0,0,[(5.5,1.88),(6.22,1.88)],'Aged brick',24)
for k in range(12):
    c=Corner(q,0,0,0,(k+.5)*tau/12)
    if cos(k*tau/12+.26)>-.3:
        c.block(1.88,0,5.88,.06,.34,.38,'honey' if k%3 else 'Embrasure')
        c.block(1.9,0,5.66,.1,.46,.06,'Bastion trim')
        c.block(1.9,0,6.1,.1,.46,.06,'Bastion trim')
lathe(q,0,0,[(6.2,2.1),(6.3,2.16),(6.75,1.52),(7.35,.72),(7.95,.06)],'Tile roof',24)
for k in range(24):
    a=k*tau/24
    q.tube((2.14*cos(a),2.14*sin(a),6.34),(.74*cos(a),.74*sin(a),7.36),.035,'Pantile',.02,n=4)
lathe(q,0,0,[(7.9,.1),(8.02,.05),(8.1,.1),(8.2,.1),(8.28,.02),(8.6,.012)],'Gilt',8)
for a,z in ((.5,2.6),(-.55,3.4),(.05,4.35)):             # arrow slits
    r=2.02-.3*(z-foot)/(5.3-foot)
    c=Corner(q,r*cos(a),r*sin(a),z,a)
    c.block(.02,0,0,.16,.36,.72,'Bastion trim')
    c.block(.06,0,0,.13,.13,.5,'Embrasure')
f.draw('Outer wall • tower and gate',0,0,0)

# A clay tennis court and a basketball court fill the bottom of the moat.
surface('Clay court','c7683f',.86,texture=('b4552f',(3,3,1),.004))
surface('Clay run-off','d98c62',.86,texture=('c9774c',(3,3,1),.004))
surface('Court blue','4a8fb4',.7)
surface('Court rim','8fc0c4',.72)
surface('Court key','e8874a',.7)
f=city_parts()
floor=Corner(f,moat_x,moat_d,moat_floor,moat_turn)


def sheet(u0,v0,u1,v1,z,m):
    floor.face([(u0,-v1,z),(u1,-v1,z),(u1,-v0,z),(u0,-v0,z)],m)


def lines(u0,v0,u1,v1,z=.041,w=.055):
    """The white frame of a court."""
    for a,b,c,e in ((u0,v0,u1,v0+w),(u0,v1-w,u1,v1),(u0,v0,u0+w,v1),(u1-w,v0,u1,v1)):
        sheet(a,b,c,e,z,'Flag white')


def ring(u,v,r,z=.041,w=.055,a0=0.,a1=tau,n=24):
    for k in range(n):
        a,b=a0+(a1-a0)*k/n,a0+(a1-a0)*(k+1)/n
        floor.face([(u+c*cos(t),-v+c*sin(t),z) for c,t in ((r-w,a),(r,a),(r,b),(r-w,b))],'Flag white')


tu,tv=7.,4.35                                            # the middle of the tennis court
sheet(tu-5.2,tv-2.75,tu+5.2,tv+2.75,.026,'Clay run-off')
sheet(tu-3.7,tv-1.75,tu+3.7,tv+1.75,.034,'Clay court')
lines(tu-3.7,tv-1.75,tu+3.7,tv+1.75)
for v in (tv-1.3,tv+1.25):
    sheet(tu-3.7,v,tu+3.7,v+.05,.044,'Flag white')
for u in (tu-2.,tu+1.95):
    sheet(u,tv-1.3,u+.05,tv+1.3,.047,'Flag white')
sheet(tu-2.,tv-.025,tu+2.,tv+.025,.05,'Flag white')
bu,bv=19.6,4.3                                           # and of the basketball court
sheet(bu-4.6,bv-2.7,bu+4.6,bv+2.7,.026,'Court rim')
sheet(bu-4.,bv-2.15,bu+4.,bv+2.15,.034,'Court blue')
for s in (-1,1):
    a,b=sorted((bu+s*4.,bu+s*2.3))
    sheet(a,bv-.7,b,bv+.7,.038,'Court key')
    lines(a,bv-.7,b,bv+.7,.044)
    ring(bu+s*3.5,bv,1.95,.047,.05,pi/2 if s>0 else -pi/2,3*pi/2 if s>0 else pi/2,16)
    ring(bu+s*2.3,bv,.7,.05,.05,pi/2 if s>0 else -pi/2,3*pi/2 if s>0 else pi/2,10)
lines(bu-4.,bv-2.15,bu+4.,bv+2.15,.041)
sheet(bu-.025,bv-2.15,bu+.025,bv+2.15,.047,'Flag white')
ring(bu,bv,.7,.053)
f.draw('Ground cover • courts',0,0,0)
footpath('Ground cover • path to the courts',[(moat_x+s*cos(moat_turn)+t*sin(moat_turn),moat_d+s*sin(moat_turn)-t*cos(moat_turn))
                                              for s,t in ((13.4,.9),(13.4,3.),(13.3,6.),(12.6,8.6),(10.6,11.4),(7.4,13.4))]+[(10.6,-51.6),by(1.6,-52.4)],.72,.03)
group('22  •  The promenade')
POSES['reach']=([(0,.05,.48),(0,.07,0)],(0,.46,.02,.81),[(0,.13,.79),(.12,.12,1.08)])
POSES['kolo']=([(0,.045,.48),(.09,.05,.25),(.02,.05,.04)],(0,.46,.01,.81),[(0,.13,.79),(.03,.44,.55)])
POSES['blow']=([(0,.045,.48),(0,.055,0)],(0,.46,0,.81),[(0,.13,.79),(.17,.07,.83)])
CLOTHS=[('c23b3a','f8ecd6'),('2f5f9a','f4ead8'),('2f6b52','f6efdc'),('e2a53a','fff3d8'),('8d4f86','f6e6ee'),('e1713a','fbefd9')]
gold,white,black='e2b24a','f7f3ea','23252c'


def on(x,d,lift=.03):
    """The height of the ground, with the gravel or the grass on it."""
    return lawn(x,d)+lift


surface('Mirror glass','8fb5c0',.27,.52,('284654',(4.,2.,3.),.009))
surface('Carved enamel','145061',.361,.22,('133348',(6.,4.,2.),.014))


def cameo(f,x,y,z,a,w,h,m):
    """Raised oval enamel panels on the drum and on the scalloped fascia."""
    g=Corner(f,x,y,z,a)
    for factor,depth,tint in ((1.,.009,'Gilt'),(.796,.021,m)):
        g.face([(depth,w*factor*cos(i*tau/10),h*factor*sin(i*tau/10)) for i in range(10)],tint)


def merry(f,x,d,z,r,h):
    """The old carousel: a striped tent over two rings of horses."""
    g=Corner(f,x,d,z,.13)
    lathe(g,0,0,[(-.5,1.16*r),(.075,1.16*r),(.075,1.09*r),(.12,1.09*r)],'a4472f',30)
    lathe(g,0,0,[(.121,1.05*r),(.14,1.05*r)],'dcb074',30)
    low,eave,n=.14,.58*h,24
    for i in range(12):                                  # the drum with its mirrors
        a,b=i*tau/12,(i+1)*tau/12
        p,q=[(.3*r*cos(t),.3*r*sin(t)) for t in (a,b)]
        g.face([(*p,low),(*q,low),(*q,eave),(*p,eave)],('Carved enamel','a13331')[i%2])
        g.vertical(*p,low,eave,.033,'Gilt',n=5)
        cameo(g,(p[0]+q[0])/2,(p[1]+q[1])/2,1.06,(a+b)*.5,.139,.641,'Mirror glass')
        lathe(g,*p,[(.24,.054),(.31,.076),(.43,.029)],'Gilt',6)
        g.vertical(*p,1.672,1.787,.067,'Lantern bulb',.048,n=6)
    e,m=1.13*r,.42*r
    for i in range(n):
        a,b,c=i*tau/n,(i+1)*tau/n,(i+.5)*tau/n
        p,q,o=((cos(t),sin(t)) for t in (a,b,c))
        tone=('c8362f','fff4de')[i%2]
        rim,neck=eave+.07*h,eave+.27*h
        g.face([(e*p[0],e*p[1],rim),(e*q[0],e*q[1],rim),(m*q[0],m*q[1],neck),(m*p[0],m*p[1],neck)],tone)
        g.face([(m*p[0],m*p[1],neck),(m*q[0],m*q[1],neck),(0,0,.95*h)],tone)
        g.face([(e*p[0],e*p[1],eave-.02*h),(e*o[0],e*o[1],eave-.065*h),(e*q[0],e*q[1],eave-.02*h),
                (e*q[0],e*q[1],rim),(e*p[0],e*p[1],rim)],'Carved enamel')
        low_rim=eave-.02*h
        peak=(e*o[0],e*o[1],eave-.065*h)
        for t in (p,q):
            g.tube((e*t[0],e*t[1],low_rim),peak,.022,'Gilt',n=5)
        g.tube((e*p[0],e*p[1],rim),(e*q[0],e*q[1],rim),.029,'Gilt',n=5)
        g.tube((e*p[0],e*p[1],rim),(m*p[0],m*p[1],neck),.014,gold,n=4)
        cameo(g,e*o[0],e*o[1],eave+.011,c,.171,.157,('b82928','fff0c9')[i%2])
        g.tube(peak,(peak[0],peak[1],peak[2]-.122),.047,'Lantern bulb',.018,6)
        g.face([(.3*r*q[0],.3*r*q[1],eave),(.3*r*p[0],.3*r*p[1],eave),(e*p[0],e*p[1],eave-.01),(e*q[0],e*q[1],eave-.01)],'f3dca4')
        lathe(g,e*p[0]*1.02,e*p[1]*1.02,[(rim-.02,.02),(rim+.03,.055),(rim+.08,.02)],'Lantern bulb',5)
        if i%2:
            lathe(g,.72*r*p[0],.72*r*p[1],[(eave-.09,.015),(eave-.05,.045),(eave-.01,.015)],'Lantern bulb',5)
    lathe(g,0,0,[(.94*h,.12),(.965*h,.05),(.98*h,.09),(1.01*h,.09),(1.03*h,.02),(1.12*h,.008)],'Gilt',8)
    g.face([(0,0,1.12*h),(.243,-.04,1.121*h),(.581,.083,1.094*h),
            (.401,.01,1.071*h),(.58,.082,1.036*h),(.246,-.041,1.053*h),(0,0,1.055*h)],'b82928')
    for i in range(18):
        k,s=(.88,1.) if i%2 else (.62,.86)
        a=i*tau/18+.1
        u,v,w=k*r*cos(a),k*r*sin(a),low+.13+.1*(1+sin(2.3*i))
        g.tube((u,v,low),(u,v,eave),.025,'Gilt',n=6)
        steed(g,u,v,w,a+pi/2,('fbf6ea','6b4028','fbf6ea','2b2a2e','c98f57')[i%5],('c8362f','2f5f9a','e2a53a')[i%3],s)
        if i%3:
            child(g,u,v,w+.247*s,a+pi/2,'sit')


def steed(f,u,v,w,a,m,saddle,k=1.):
    """A carved horse in full stride."""
    g=Corner(f,u,v,w,a,.728*k)
    g.tube((-.26,0,.24),(.24,0,.27),.1,m,.1,n=8)
    g.tube((.2,0,.28),(.38,0,.52),.08,m,.048,n=6)
    g.tube((.35,0,.53),(.52,0,.42),.052,m,.034,n=6)
    g.tube((.448,0,.487),(.503,0,.449),.063,saddle,.048,n=6)
    g.tube((.17,0,.38),(.34,0,.58),.026,gold,.02,n=4)
    g.tube((-.25,0,.3),(-.439,0,.147),.042,gold,.072,n=5)
    g.tube((-.439,0,.147),(-.54,0,.126),.072,gold,.019,n=5)
    for s in (-1,1):
        g.tube((.341,.026*s,.536),(.301,.044*s,.643),.034,m,.007,n=5)
        g.tube((.411,.049*s,.513),(.053,.09*s,.374),.012,saddle,n=4)
        g.block(-.052,.099*s,.262,.23,.024,.146,saddle)
        for (x,z),(X,Z) in (((.2,.2),(.38,.12)),((.38,.12),(.36,-.04)),((-.22,.2),(-.36,.08)),((-.36,.08),(-.46,-.05))):
            g.tube((x,.05*s,z),(X,.055*s,Z),.036,m,.024,n=4)
    g.block(-.02,0,.35,.2,.21,.04,saddle)


f=city_parts()
merry(f,*carousel,2.5,2.15,3.5)
for k in range(78):                                      # families round the carousel
    a=crowd.uniform(-pi,pi)
    q=crowd.uniform(2.95,4.5)
    x,d=carousel[0]+q*cos(a),carousel[1]+q*sin(a)
    if -2.2<a<-.9 and q<3.7 or hypot(x-carousel[0]-3.7,d-carousel[1]+1.)<1.1:
        continue
    (child if k%3==1 else person)(f,x,d,on(x,d),a+pi+crowd.uniform(-.5,.5),crowd.choice(('stand','stand','point','walk')))
g=Corner(f,carousel[0]+3.7,carousel[1]-1.,2.53,.5,1.15)  # the ticket booth
g.block(0,0,.5,.62,.62,1.,'2f5f9a')
g.block(0,-.33,.66,.4,.02,.4,'honey')
g.block(0,-.36,.44,.52,.12,.04,white)
for s in (-1,1):
    g.vertical(.287*s,-.318,.055,1.012,.036,'Gilt',n=6)
g.block(0,-.346,.911,.52,.082,.11,'Carved enamel')
for i in range(5):
    g.block((i-2)*.096,-.396,.915,.045,.022,.068,'Lantern bulb')
lathe(g,0,0,[(.906,.446),(.995,.488)],'Gilt',4,pi/4)
lathe(g,0,0,[(1.,.5),(1.05,.54),(1.42,.05),(1.5,.03)],'c8362f',4,pi/4)
f.draw('Carousel',0,0,0)
plaza('Ground cover • carousel',*carousel,4.6,.043,r0=2.42)


def bandstand(f,x,d,z,r):
    """An iron bandstand with a swept roof."""
    lathe(f,x,d,[(z-.5,r+.2),(z+.1,r+.2),(z+.1,r+.08),(z+.42,r+.08)],'Bastion trim',8,pi/8)
    lathe(f,x,d,[(z+.42,r+.14),(z+.48,r+.14)],'Moulding',8,pi/8)
    lathe(f,x,d,[(z+.481,r+.06),(z+.5,r+.06)],'c79c6a',8,pi/8)
    h=z+2.35
    corner=lambda i,e=r: (x+e*cos(pi/8+tau*i/8),d+e*sin(pi/8+tau*i/8))
    for i in range(8):
        f.vertical(*corner(i),z+.5,h,.05,white,.04,8)
        f.vertical(*corner(i),z+.5,z+.72,.085,white,.075,8)
        f.vertical(*corner(i),h-.2,h-.1,.05,gold,.1,8)
        p,q=corner(i,r+.01),corner(i+1,r+.01)
        if i!=5:                                         # the steps lead up on our side
            for t in (.62,.92):
                f.tube((*p,z+t),(*q,z+t),.022,white,n=4)
            for k in range(1,8):
                u,v=(a+(b-a)*k/8 for a,b in zip(p,q))
                f.vertical(u,v,z+.5,z+.92,.013,white,n=4)
        for k in range(6):                               # a lace of iron below the eaves
            a,b=[tuple(m+(n-m)*t/6 for m,n in zip(p,q)) for t in (k,k+1)]
            m=((a[0]+b[0])/2,(a[1]+b[1])/2)
            f.face([(*a,h),(*a,h-.12),(*m,h-.26),(*b,h-.12),(*b,h)],white)
            lathe(f,*m,[(h-.36,.014),(h-.31,.046),(h-.26,.014)],'Lantern bulb',5)
    roof=[(h-.02,r+.24),(h+.06,r+.27),(h+.24,.86*r),(h+.52,.42*r),(h+.68,.33*r),(h+.9,.31*r)]
    lathe(f,x,d,roof,'5f8fb0',8,pi/8)
    for i in range(8):
        for (a,s),(b,t) in zip(roof[1:],roof[2:]):
            f.tube((*corner(i,s),a),(*corner(i,t),b),.032,white,n=4)
    lathe(f,x,d,[(h+.9,.4*r),(h+.95,.42*r),(h+1.12,.24*r),(h+1.42,.03)],'5f8fb0',8,pi/8)
    lathe(f,x,d,[(h+1.38,.05),(h+1.46,.1),(h+1.56,.1),(h+1.62,.03),(h+1.95,.012)],'Gilt',8)
    a=pi/8+tau*5.5/8
    for i in range(3):
        c=Corner(f,x+(.93*r+.3+.2*(2-i))*cos(a),d+(.93*r+.3+.2*(2-i))*sin(a),z-.1,a)
        c.block(0,0,.5*(.24+.14*i),.22,1.1,.24+.14*i,'Bastion trim')


def brass(f,x,d,w,a,part):
    g=Corner(f,x,d,w,a,.6/getattr(f,'size',1.))
    person(f,x,d,w,a,'blow' if part!='drum' else 'stand',.6,white,black)
    g.block(0,0,.64,.21,.27,.3,'a3262b')                 # embroidered waistcoats
    if part=='horn':
        g.tube((.13,0,.87),(.34,0,.86),.018,gold,n=5)
        g.tube((.33,0,.86),(.52,0,.86),.022,gold,.11,n=8)
        g.tube((.18,0,.82),(.34,0,.8),.03,gold,n=5)
    elif part=='tuba':
        g.tube((.12,.1,.55),(.15,.2,.95),.12,gold,.1,n=8)
        g.tube((.15,.2,.95),(.17,.24,1.3),.1,gold,.23,n=9)
    else:
        g.tube((.24,-.16,.52),(.24,.16,.52),.27,'c8362f',n=14)
        for s in (-1,1):
            g.tube((.24,.165*s,.52),(.24,.18*s,.52),.25,'fff6e4',n=14)


def dancer(f,x,d,w,a,woman,m):
    """One link of the kolo, hands joined with the neighbours."""
    person(f,x,d,w,a,'kolo',.6,white,'f2ece0' if woman else black)
    g=Corner(f,x,d,w,a,.6/getattr(f,'size',1.))
    if woman:
        lathe(g,.01,0,[(.12,.23),(.3,.19),(.5,.11)],m,9)
        g.face([(.2,-.1,.17),(.2,.1,.17),(.13,.07,.5),(.13,-.07,.5)],'fbf3e2')
    else:
        g.vertical(0,0,.95,1.03,.09,'3a4a3a',.1,n=7)
    g.vertical(0,0,.52,.78,.125,'a3262b',.14,n=8)


f=city_parts()
mx,md=music
mz=lawn(mx,md)+.04
bandstand(f,mx,md,mz,1.95)
for k,(u,v,part) in enumerate(((-1.1,-.3,'horn'),(-.55,-.75,'horn'),(.1,-.95,'horn'),(.75,-.7,'horn'),(1.2,-.2,'horn'),
                               (-.8,.55,'tuba'),(.05,.35,'drum'),(.9,.6,'tuba'),(-.35,1.05,'horn'),(.5,1.15,'horn'))):
    brass(f,mx+u,md+v,mz+.5,-pi/2+.25*u,part)
for k in range(19):                                      # the kolo winds round the front of the stand
    a=-2.93+.142*k
    q=3.5+.45*smooth((k-12)/6)
    dancer(f,mx+q*cos(a),md+q*sin(a)*.94,mz,a+pi,k%3!=0,('c8362f','2f5f9a','2f6b52','a3262b')[k%4])
for k in range(30):                                      # listeners stand in small groups
    a=crowd.uniform(-.35,3.5)
    q=crowd.uniform(3.1,4.7)
    x,d=mx+q*cos(a),md+q*sin(a)
    (child if k%5==3 else person)(f,x,d,on(x,d,.04),a+pi+crowd.uniform(-.3,.3),crowd.choice(('stand','stand','stand','point')))
f.draw('Bandstand • trumpeters and kolo',0,0,0)
plaza('Ground cover • bandstand',*music,5.2,.043)

# The giant chessboard, and players at stone tables under a lime.
surface('Chess light','f3e6cc',.6)
surface('Chess dark','6b4a3c',.6)
f,g=city_parts(),city_parts()
cx,cd=chess
cz=lawn(cx,cd)
board=Corner(f,cx,cd,cz,.2)
paint=Corner(g,cx,cd,cz,.2)
cell=.44
paint.face([(u*2.05,v*2.05,.036) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],'Bastion trim')
for i in range(8):
    for j in range(8):
        u,v=(i-3.5)*cell,(j-3.5)*cell
        paint.face([(u+a*cell/2,v+b*cell/2,.044) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],'Chess dark' if (i+j)%2==0 else 'Chess light')


def piece(i,j,kind,m):
    u,v=(i-3.5)*cell,(j-3.5)*cell
    tall={'P':.3,'R':.36,'N':.4,'B':.44,'Q':.52,'K':.58}[kind]
    rows=[(.045,.15),(.09,.15),(.12,.09),(.62*tall,.055),(.7*tall,.1),(.74*tall,.06)]
    rows+={'P':[(.8*tall,.085),(.94*tall,.08),(tall,.02)],'R':[(.76*tall,.1),(tall,.105)]}.get(kind,[(.78*tall,.09),(.92*tall,.05),(tall,.02)])
    lathe(board,u,v,rows,m,7)
    if kind=='K':
        board.block(u,v,tall+.05,.025,.025,.12,m)
        board.block(u,v,tall+.06,.08,.025,.025,m)
    elif kind=='N':
        board.tube((u,v,.7*tall),(u+(.12 if m=='fbf4e4' else -.12),v,.95*tall),.07,m,.045,n=5)


for m,rows in (('fbf4e4',((0,'R',0),(2,'B',0),(3,'Q',2),(4,'K',0),(6,'N',0),(7,'R',0),(0,'P',1),(1,'P',1),(2,'P',2),(4,'P',3),(5,'P',1),(6,'P',2),(2,'B',3))),
               ('33262a',((0,'R',7),(2,'B',7),(3,'Q',7),(4,'K',7),(5,'B',5),(7,'R',7),(0,'P',6),(1,'P',5),(3,'P',5),(4,'P',4),(6,'P',6),(7,'P',6),(5,'N',4)))):
    for i,kind,j in rows:
        piece(i,j,kind,m)
person(board,-.35,-2.05,.04,pi/2,'point')
person(board,.5,1.5,.045,-pi/2+.2,'stand')
for k in range(24):
    a=crowd.uniform(-pi,pi)
    u,v=crowd.uniform(2.35,2.95)*cos(a),crowd.uniform(2.35,2.95)*sin(a)
    if v<-1.9 and abs(u)<1.3:
        continue
    (child if k%5==2 else person)(board,u,v,.03,a+pi+crowd.uniform(-.3,.3),crowd.choice(('stand','stand','point')))


def chess_table(f,x,d,a,watchers):
    """Two old friends over a board on a stone table."""
    g=near(f,x,d,on(x,d,.02),a)
    g.vertical(0,0,0,.14,.05,'Lintel',n=8)
    g.block(0,0,.155,.27,.27,.03,'Bastion trim')
    for i in range(4):
        for j in range(4):
            if (i+j)%2:
                g.block(-.09+.06*i,-.09+.06*j,.1715,.06,.06,.003,'Chess dark')
    for k in range(7):
        g.vertical(crowd.uniform(-.1,.1),crowd.uniform(-.1,.1),.171,crowd.uniform(.2,.225),.013,('fbf4e4','33262a')[k%2],n=5)
    for s in (-1,1):
        g.block(.29*s,0,.045,.13,.3,.09,'Lintel')
        person(g,.3*s,0,0,pi if s>0 else 0,'play')
    for k in range(watchers):
        t=(1.1,2.0,-1.2,1.6,-2.)[k]+crowd.uniform(-.2,.2)
        person(g,.36*cos(t),.38*sin(t),0,t+pi,'stand')


for x,d,a,n in ((1.7,-67.1,.3,3),(3.7,-66.,-.4,2),(1.2,-64.5,1.2,3),(3.3,-63.4,.2,2),(5.8,-67.2,.8,4),(5.5,-64.4,-.2,1)):
    chess_table(f,x,d,a,n)
f.draw('Chess players',0,0,0)
g.draw('Ground cover • giant chessboard',0,0,0)
def stall(f,x,d,a,cloth,kind):
    """A souvenir stall. Its customers stand on the side of -y."""
    g=Corner(f,x,d,on(x,d),a,1.16)
    for u in (-.72,.72):
        for y,h in ((-.36,1.02),(.36,1.18)):
            g.vertical(u,y,-.1,h,.02,white,n=5)
    n=9
    for i in range(n):
        x0,x1=-.84+1.68*i/n,-.84+1.68*(i+1)/n
        g.face([(x0,-.66,.94),(x1,-.66,.94),(x1,.46,1.24),(x0,.46,1.24)],cloth[i%2])
        g.face([(x0,-.66,.83),(x1,-.66,.83),(x1,-.66,.94),(x0,-.66,.94)],cloth[i%2])
    for u in (-.5,.5):                                   # a paper lantern at either end
        lathe(g,u,-.6,[(.64,.02),(.68,.055),(.75,.055),(.79,.02)],'Lantern bulb',6)
    g.block(0,-.12,.18,1.46,.56,.36,('8a5f3c','5d7a5c','7c3b36')[len(kind)%3])
    g.block(0,-.12,.375,1.54,.64,.03,'f3e6cf')
    g.block(0,.4,.66,1.44,.03,.62,'d9c39c')
    if kind=='socks':                                    # knitted socks, slippers and scarves
        for k in range(8):
            g.block(-.62+.177*k,-.42,.74,.11,.012,.24,crowd.choice(('c8362f','f6cf52','2f5f9a','fbf4e6','3e7d68','8d4f86')))
        for k in range(14):
            g.block(-.62+.206*(k%7),-.26+.2*(k//7),.41,.13,.11,.05,crowd.choice(('c8362f','e58a9a','2f5f9a','fbf4e6','e2a53a')))
    elif kind=='icons':
        for k in range(12):
            g.block(-.58+.232*(k%6),.375,.56+.24*(k//6),.16,.02,.19,crowd.choice(('c9962e','a5642c','8c2f33','2f4a6b')))
        for k in range(8):
            g.block(-.6+.172*k,-.2+.1*(k%2),.43,.1,.09,.09,crowd.choice(('c9962e','e2b24a','8c2f33','fbf4e6')))
    elif kind=='hats':                                   # felt caps and straw hats
        for k in range(12):
            u,v=-.6+.24*(k%6),-.26+.24*(k//6)
            if k%3:
                g.block(u,v,.42,.13,.1,.06,('6b7358','8f8a78','4d5a3f')[k%3])
            else:
                lathe(g,u,v,[(.392,.1),(.405,.1),(.41,.055),(.46,.05)],'ecd08f',8)
        for k in range(5):
            lathe(g,-.56+.28*k,.35,[(.6,.02),(.62,.09),(.68,.06)],('ecd08f','6b7358')[k%2],7)
    elif kind=='toys':                                   # whistles, tops and wooden horses
        for k in range(16):
            u,v=-.62+.177*(k%8),-.26+.24*(k//8)
            lathe(g,u,v,[(.39,.02),(.43,.05),(.47,.02),(.5,.012)],crowd.choice(('c8362f','f6cf52','2f5f9a','3e7d68','e1713a')),6)
        for k in range(6):
            g.block(-.55+.22*k,.375,.68,.15,.02,.4,('2f5f9a','fbf4e6','c8362f')[k%3])
    else:                                                # honey, brandy and jam
        for k in range(18):
            u,v=-.62+.155*(k%9),-.24+.24*(k//9)
            g.vertical(u,v,.39,.49+.05*(k%2),.035,('e2a53a','8c2f33','c9d2a0','e1713a')[k%4],.028,6)
        for k in range(7):
            g.vertical(-.54+.18*k,.33,.54,.68,.04,('e2a53a','f6cf52')[k%2],n=6)
        g.block(0,.32,.525,1.36,.12,.02,'8a5f3c')
    person(g,crowd.uniform(-.3,.3),.24,0,-pi/2,'stand')
    for u in (-.45,.02,.48)[:crowd.choice((2,3,3))]:
        person(g,u,-.88+crowd.uniform(-.14,.05),0,pi/2+crowd.uniform(-.3,.3),crowd.choice(('stand','point')))


f=city_parts()
wares=('socks','icons','hats','toys','jam')
for k,d in enumerate((-36.8,-39.9,-43.,-46.1)):          # round the outside of the bend, facing the walk
    stall(f,*by(3.05,d),heading(d)+pi,CLOTHS[(0,1,3,2)[k]],wares[(k+1)%5])
for k,d in enumerate((-53.6,-56.6,-59.7,-62.8)):         # on the far side, open towards us
    stall(f,*by(-3.05,d),heading(d),CLOTHS[(1,0,4,5)[k]],wares[k])
for k,(x,d,a) in enumerate(((5.7,-13.9,.1),(8.,-13.1,.18),(10.3,-11.9,.24),(12.6,-11.1,.1))):    # and below the old wall
    stall(f,x,d,a,CLOTHS[(0,2,3,1)[k]],wares[(2*k+4)%5])


def cart(f,x,d,a,m,cloth,queue=3):
    """A barrow with a parasol: popcorn, ice cream or roast corn."""
    g=near(f,x,d,on(x,d),a)
    g.block(0,0,.2,.62,.34,.22,m)
    g.block(0,0,.32,.7,.42,.025,white)
    for u in (-.2,.2):
        for s in (-1,1):
            g.tube((u,.185*s-.012,.09),(u,.185*s+.012,.09),.09,black,n=10)
    for u in (-.2,-.05,.1):
        g.vertical(u,.04,.333,.42,.03,('f2c14e','fff1cf','cfe3c8')[round(u*7)%3],.038,7)
    parasol(g,.05,.05,.32,.55,.62,*cloth)
    person(g,-.05,.42,0,-pi/2,'stand',top=white)
    for k in range(queue):
        (child if k==1 else person)(g,-.05+.1*k,-.42-.24*k,0,pi/2+crowd.uniform(-.3,.3))


def balloons(f,x,d,a):
    """A seller with a bunch of balloons."""
    z=on(x,d,.04)
    person(f,x,d,z,a,'point')
    for k in range(11):
        t,q=2.4*k,.11*sqrt(k)
        u,v,w=x+q*cos(t),d+q*sin(t)*.8,z+1.34-.05*k+.2*(k%3)
        f.tube((x+.1*cos(a),d+.1*sin(a),z+.44),(u,v,w),.004,white,n=3)
        lathe(f,u,v,[(w,.02),(w+.06,.095),(w+.14,.115),(w+.22,.085),(w+.27,.02)],
              ('c8362f','f6cf52','2f7fb4','e8779e','fbf4e6','3e9a6a')[k%6],8)


def musician(f,x,d,a,part):
    """A street musician with an accordion or a fiddle, and a hat for the coins."""
    z=on(x,d,.04)
    person(f,x,d,z,a,'reach' if part=='fiddle' else 'point',top=black)
    g=Corner(f,x,d,z,a)
    if part=='fiddle':
        g.tube((.05,.05,.47),(.24,.12,.46),.036,'8a4522',.014,n=5)
        g.tube((.14,-.1,.44),(.17,.16,.51),.007,'e8d3a8',n=3)
    else:
        for k in range(5):
            g.block(.13,-.1+.05*k,.36,.1,.04,.2,('c23b3a',white)[k%2])
    lathe(g,.42,0,[(.0,.09),(.02,.09),(.05,.055),(.055,.05)],'4a3a30',8)


cart(f,-3.1,-43.8,.4,'c23b3a',CLOTHS[0],4)
cart(f,-.6,-81.6,.2,'2f7f9a',CLOTHS[1],3)
cart(f,*by(3.,-24.6),heading(-24.6)+pi,'e2a53a',CLOTHS[3],3)
balloons(f,*by(1.4,-49.2),-1.9)
balloons(f,2.6,-83.6,-1.2)
musician(f,*by(-1.5,-34.4),-1.2,'accordion')
musician(f,*by(1.6,-68.6),2.6,'fiddle')


# Strollers keep to the right. Cyclists, dogs and prams share the walk with them.
taken=[(*by(1.4,-49.2),.7),(*by(-1.5,-34.4),.8),(*by(1.6,-68.6),.8)]


def free(x,d,r):
    if any(hypot(x-a,d-b)<r+c for a,b,c in taken):
        return False
    taken.append((x,d,r))
    return True


for k in range(96):
    d=-9.4-93.*(k+crowd.random())/96
    side=crowd.choice((-1,1))
    o=side*crowd.uniform(.25,breadth(d)-.25)
    x,y=by(o,d)
    if not free(x,y,.5):
        continue
    z,a=on(x,y,.05),heading(d)+(0 if side>0 else pi)
    kind=crowd.random()
    if kind<.62:
        group_of(f,x,y,z,a,crowd.choice((1,2,2,2,3)))
    elif kind<.74:
        bicycle(f,x,y,z,a+crowd.uniform(-.12,.12),crowd.choice(('3f7f96','c8362f','2b2d33','e2a53a','3e7d68')))
    elif kind<.84:
        person(f,x,y,z,a,'walk')
        dog(f,x+.34*cos(a+.7),y+.34*sin(a+.7),z,a,crowd.choice(('8a5a34','e3d2b4','2f2a28')))
    elif kind<.92:
        chat(f,x,y,z,3)
    else:                                                # a pram
        person(f,x,y,z,a,'point')
        g=near(f,x+.33*cos(a),y+.33*sin(a),z,a)
        m=crowd.choice(('2f5f9a','c23b3a','3e7d68'))
        cap(g,0,0,.11,.15,.1,.08,.21,.13,m)
        cap(g,.06,0,.19,.1,.13,.07,.05,.1,m)
        for u in (-.08,.08):
            for s in (-1,1):
                g.tube((u,.055*s-.005,.03),(u,.055*s+.005,.03),.03,black,n=8)
                g.tube((u,.055*s,.04),(-.5*u,.045*s,.12),.006,'b9bfc4',n=3)
        for s in (-1,1):
            g.tube((-.1,.05*s,.18),(-.19,.05*s,.26),.007,'b9bfc4',n=3)
for k in range(26):                                      # and people on the avenue below the houses
    x=-1.+36.*(k+crowd.random())/26
    d=interpolate(avenue,x)+crowd.uniform(-.7,.7)
    if free(x,d,.5):
        group_of(f,x,d,on(x,d,.05),crowd.choice((0,pi)),crowd.choice((1,2,2,3)))
for k,(o,d) in enumerate(((-2.7,-46.8),(-2.6,-43.6),(2.6,-51.8),(2.75,-55.4),(2.75,-61.8),(-2.8,-70.2),(-2.85,-73.6),(-2.85,-83.2),(2.8,-77.6),(2.9,-89.6),(-2.8,-90.2),(-2.8,-95.4))):
    x,y=by(o,d)
    seat(f,x,y,on(x,y,.02),heading(d)+(pi/2 if o>0 else -pi/2),crowd.choice((1,2,2)))
f.draw('Promenade • stalls and strollers',0,0,0)
for (x,d),power in ((by(-1.6,-57.6),42),(by(1.2,-41.4),38),((9.,-14.6),44)):
    lamp('Stall lanterns',xyz(x,d,on(x,d,1.7)),power,.4,'ffca8c')
for i in range(5):
    a=i*tau/5-.32
    lamp('Carousel lights',xyz(carousel[0]+1.52*cos(a),carousel[1]+1.52*sin(a),4.255),
         12.2,.34,'ffca82')
lamp('Bandstand lights',xyz(mx,md-.3,mz+2.05),80,.35,'ffd098')
lamp('Old wall',xyz(*moat.at(12.4,-3.6,1.1)[:2],3.2),130,.5,'ffc27e',xyz(*moat.at(12.6,0,0)[:2],2.6))


# Tennis for four, basketball for eight, and their friends on the grass of the slope.
f=city_parts()
m=Corner(f,moat_x,moat_d,moat_floor+.04,moat_turn)


def racket(g,x,y,z,a):
    c=Corner(g,x,y,z,a)
    c.tube((0,0,0),(.13,0,.07),.01,'2b2d33',n=4)
    archivolt(c,.2,-.008,.11,.05,.05,.014,.016,('e2a53a','c23b3a')[round(x*7)%2],9,0,tau)


for u in (-1.,1.):
    m.tube((tu,-tv+2.*u,0),(tu,-tv+2.*u,.4),.025,'Wrought iron',n=6)
m.block(tu,-tv,.37,.02,4.,.05,white)
for k in range(33):
    m.block(tu,-tv-1.92+.12*k,.185,.008,.012,.33,'39424c')
for k in range(4):
    m.block(tu,-tv,.07+.075*k,.008,4.,.012,'39424c')
for u,v,a,pose in ((-2.9,-.8,.2,'point'),(-1.1,.9,-.1,'reach'),(2.7,.7,3.0,'point'),(1.3,-.9,3.3,'point')):
    person(m,tu+u,-tv+v,0,a,pose,top='fbf8f0',legs='f1efe8')
    racket(m,tu+u+.13*cos(a)+.08*sin(a),-tv+v+.13*sin(a)-.08*cos(a),.44 if pose=='point' else .64,a)
g=Corner(m,tu,-tv+2.35,0,-pi/2)                         # the umpire's high chair
for x in (-.12,.12):
    for y in (-.12,.12):
        g.tube((x*1.4,y*1.4,0),(x,y,.62),.016,white,n=4)
g.block(0,0,.63,.26,.26,.03,white)
g.block(-.12,0,.78,.02,.26,.28,white)
person(g,-.02,0,.5,0,'chair',top='2f5f9a')
for s in (-1,1):                                         # baskets, their boards and nets
    u=bu+s*4.25
    m.tube((u,-bv,0),(u-s*.12,-bv,1.15),.035,'39424c',n=7)
    m.tube((u-s*.12,-bv,1.15),(u-s*.42,-bv,1.3),.028,'39424c',n=6)
    m.block(u-s*.45,-bv,1.36,.03,.66,.44,white)
    m.block(u-s*.47,-bv,1.3,.012,.24,.18,'c23b3a')
    lathe(m,u-s*.62,-bv,[(1.17,.11),(1.19,.125),(1.2,.125),(1.2,.105)],'e1713a',10,caps=False)
    lathe(m,u-s*.62,-bv,[(1.,.07),(1.18,.108)],'fbf4e4',7,caps=False)
reds,blues='c23b3a','2f5f9a'
for k,(u,v,a,pose) in enumerate(((-2.6,.2,3.1,'reach'),(-2.2,-.7,2.8,'walk'),(-1.5,.9,3.4,'walk'),(-.6,-.1,3.1,'point'),
                                 (-3.1,-.3,-.2,'reach'),(-2.9,.8,-.4,'reach'),(-1.7,.1,-.1,'reach'),(1.2,.6,3.,'walk'))):
    person(m,bu+u,-bv+v,0,a,pose,.63,(reds,blues)[k>3],('8c2f33','24466c')[k>3])
b=m.at(bu-.8,-bv-.02,.42)                                # the ball is still in the captain's hands
lathe(f,b[0],b[1],[(b[2]-.075,.02),(b[2]-.04,.065),(b[2],.077),(b[2]+.04,.065),(b[2]+.075,.02)],'e1713a',8)
for u0,v0,v1 in ((1.45,-1.6,-7.2),(24.6,-1.6,-7.)):      # high wire behind the base lines
    for k in range(6):
        v=v0+(v1-v0)*k/5
        m.tube((u0,v,0),(u0,v,1.35),.02,'Wrought iron',n=5)
    for z in (.45,.9,1.34):
        m.tube((u0,v0,z),(u0,v1,z),.01,'Wrought iron',n=4)
for k in range(5):
    seat(m,3.2+1.75*k,-7.75,0,pi/2,crowd.choice((1,2,2)))
for k in range(38):                                      # the slope is the grandstand
    s,t=crowd.uniform(2.4,24.),crowd.uniform(8.5,11.6)
    if abs(s-12.9)<1.1:
        continue
    x=moat_x+s*cos(moat_turn)+t*sin(moat_turn)
    d=moat_d+s*sin(moat_turn)-t*cos(moat_turn)
    if free(x,d,.26):
        person(f,x,d,on(x,d),moat_turn+pi/2+crowd.uniform(-.3,.3),'sit' if k%6 else 'stand')
for u,v in ((1.2,-7.7),(12.3,-7.5)):                     # floodlight masts
    m.vertical(u,v,0,3.1,.045,'39424c',.028,7)
    m.block(u,v,3.12,.62,.08,.05,'39424c')
    for x in (-.2,0,.2):
        m.block(u+x,v+.06,3.2,.15,.09,.12,'Lantern bulb')
crest=Corner(f,moat_x,moat_d,top+.06,moat_turn)
for k in range(26):                                      # on top of the wall
    u=crowd.uniform(2.2,27.)
    if abs(u-13.4)<1.9:
        continue
    if k%3:
        person(crest,u,crowd.uniform(.55,.8),0,-pi/2+crowd.uniform(-.4,.4))
    else:
        group_of(crest,u,crowd.uniform(1.2,2.),0,crowd.choice((0,pi)),2)
for u,v,a in ((13.3,-1.6,-1.6),(13.6,-3.6,1.5),(13.1,-5.4,-1.5)):
    group_of(m,u,v,.0,a,2)
f.draw('Courts in the moat • players and friends',0,0,0)
group('23  •  The grass wall above the river')


def shore(d):
    """The direction of the river bank, away from us."""
    return atan2(.4,edge(d+.2)-edge(d-.2))


f=city_parts()
last=None
for k in range(46):                                      # a low coping along the edge of the wall
    d=-15.6-.78*k
    x=edge(d)+3.35
    if last:
        X,D=(x+last[0])/2,(d+last[1])/2
        L,a=hypot(x-last[0],d-last[1]),atan2(last[1]-d,last[0]-x)
        g=Corner(f,X,D,lawn(X,D),a)
        if k%6!=3:
            g.block(0,0,.08,L-.02,.4,.42,'Bastion trim' if k%3 else 'Lintel')
            g.block(0,0,.31,L+.02,.48,.06,'Moulding')
    last=x,d


def gun(f,x,d,a):
    """An old field gun on its oak carriage."""
    g=Corner(f,x,d,on(x,d,.0),a,1.45)
    for p,q,r,t in (((-.52,0,.4),(-.44,0,.4),.045,.05),((-.44,0,.4),(.2,0,.445),.115,.095),((.2,0,.445),(.8,0,.49),.09,.07),
                    ((.76,0,.487),(.84,0,.493),.088,.088),((-.14,0,.42),(-.08,0,.424),.122,.122)):
        g.tube(p,q,r,'Dark bronze',t,n=10)
    for s in (-1,1):
        g.tube((-.78,.09*s,.06),(.14,.13*s,.36),.052,'Oiled oak',n=4)
        archivolt(g,0,.27*s-.025,.29,.235,.235,.05,.05,'Oiled oak',14,0,tau)
        for k in range(4):
            t=k*pi/4
            g.tube((-.25*cos(t),.27*s,.29-.25*sin(t)),(.25*cos(t),.27*s,.29+.25*sin(t)),.016,'Oiled oak',n=4)
    g.tube((0,-.33,.29),(0,.33,.29),.035,'Wrought iron',n=6)
    for u,v,w in ((-.35,-.62,.05),(-.23,-.62,.05),(-.29,-.52,.05),(-.29,-.58,.14)):
        lathe(g,u,v,[(w-.05,.015),(w-.03,.05),(w,.062),(w+.03,.05),(w+.05,.015)],'Wrought iron',7)


for k in range(7):
    d=-19.4-4.7*k
    gun(f,edge(d)+4.75,d,shore(d)+pi/2-.16)
for k in range(74):                                      # they came for the sunset
    d=-16.5-33.5*(k+crowd.random())/74
    x=edge(d)+3.35
    if k%9 in (4,):
        continue
    look=1.95+crowd.uniform(-.45,.45)
    if k%4!=3:
        person(f,x,d,lawn(x,d)+.34,look,'sit')
    else:
        person(f,x+.75,d,on(x+.75,d),look,crowd.choice(('stand','point')))
for k in range(20):
    d=-18.-32.*(k+crowd.random())/20
    x=edge(d)+crowd.uniform(6.6,8.6)
    if abs(x-interpolate(walk,d))<3.1:
        continue
    if k%3==0:
        blanket(f,x,d,on(x,d,.02),crowd.uniform(-.4,.4),crowd.choice((2,3)),k%2)
    else:
        group_of(f,x,d,on(x,d),shore(d)+crowd.choice((0,pi)),crowd.choice((1,2,2,3)))

# A kite in the spring wind, with a boy at the end of its string.
kite,boy=(-14.6,-25.,10.4),(-11.6,-37.6)
hand=(boy[0]-.02,boy[1]+.05,on(*boy)+.42)
person(f,boy[0]+.5,boy[1]-.35,on(boy[0]+.5,boy[1]-.35),1.8,'point')
child(f,*boy,on(*boy),1.8,'reach')
line=[tuple(a+(b-a)*t-(3*t*(1-t) if k==2 else 0) for k,(a,b) in enumerate(zip(hand,kite))) for t in [i/12 for i in range(13)]]
for a,b in zip(line,line[1:]):
    f.tube(a,b,.006,white,n=3)
f.draw('Grass wall • old guns and sunset',0,0,0)
f=city_parts()
g=Corner(f,*kite,.35,1.25)
for (a,b),m in ((((-.5,0),(0,.62)),'c8362f'),(((0,.62),(.5,0)),'f6cf52'),(((.5,0),(0,-.95)),'2f7fb4'),(((0,-.95),(-.5,0)),'fbf4e6')):
    g.face([(0,.05,0),(a[0],-.04,a[1]),(b[0],-.04,b[1])],m)
last=(0,0,-.95)
for k in range(1,12):
    now=(.09*sin(1.1*k)-.05*k,0,-.95-.17*k)
    g.tube(last,now,.012,white,n=3)
    if k%2:
        g.face([(now[0]-.1,0,now[2]+.05),(now[0]-.1,0,now[2]-.05),(now[0]+.1,0,now[2]+.05),(now[0]+.1,0,now[2]-.05)],('c8362f','f6cf52','2f7fb4')[k//2%3])
    last=now
f.draw('Kite',0,0,0)


group('24  •  On the Sava')
surface('Broken water','c6d6d8',.31,.04)
surface('Deck boards','c39a66',.78,texture=('9c7547',(3.4,.9,1.),.01))
surface('Club violet','b58cff',.3,glow=2.4)
surface('Club rose','ff8fb0',.3,glow=2.2)
surface('Club amber','ffc56b',.3,glow=2.4)
foam,deck=Random(610),'Deck boards'
cabin=['River glass','River glass','39506a','e9d2a0','honey','honey']


def hull(f,l,w,rows,bow=.3,stern=.8,sheer=0.,n=5):
    """Shells stacked along the height: rows of (height and size pairs, colour). The bow is at +u."""
    side=[(-.5*l,.5*w*stern),(-.36*l,.5*w)]
    side+=[((.5-bow+bow*k/n)*l,.5*w*(1-(k/n)**2.1)) for k in range(n)]
    shape=[(x,-y) for x,y in side]+[(.5*l,0)]+[(x,y) for x,y in side[::-1]]
    for profile,m in rows:
        rings(f,[[(x*k,y*k,z+sheer*max(0,x/l+.1)**2*(z>.05)) for x,y in shape] for z,k in profile],m)


def wake(f,l,w,reach,power=1.):
    """Two arms of broken water from the bow and a wash behind the stern."""
    count=[0]

    def fleck(x,y,a,long,wide):
        count[0]+=1                                      # neighbours never share a level
        c,s,z=cos(a),sin(a),.012+.03*(count[0]*.618034%1)
        f.face([(x+i*c-j*s,y+i*s+j*c,z) for i,j in
                ((-.5*long,0),(-.05*long,-.5*wide),(.5*long,0),(.05*long,.5*wide))],'Broken water')
    n=round(17*power*reach**.5)
    for s in (-1,1):
        for k in range(n):
            t=((k+foam.random())/n)**1.35
            y=s*(.5*w*min(1,.25+5*t)+.34*t*reach+foam.uniform(-.05,.05)*(1+4*t))
            fleck(.47*l-t*reach,y,s*-.36+foam.uniform(-.12,.12),(.62-.34*t)*foam.uniform(.6,1.2)*w**.4,.1*(1-.62*t)*foam.uniform(.6,1.3))
    n=round(30*power*reach**.5)
    for k in range(n):
        t=((k+foam.random())/n)**1.2
        fleck(-.5*l-t*reach,foam.gauss(0,.2*w*(1+1.1*t)),foam.uniform(-.16,.16),
              (.66-.3*t)*foam.uniform(.5,1.2)*w**.4,(.13-.07*t)*foam.uniform(.6,1.4))


def river_ship(f,l=12.,w=1.86):
    """A white river cruiser: two rows of cabins below a sun deck."""
    hull(f,l,w,[([(-.14,.975),(.07,.99)],'23466e'),([(.06,.992),(.115,.997)],'c23b3a'),
                ([(.105,.99),(.36,1.),(.5,1.004)],white),([(.455,1.007),(.485,1.007)],'23466e')],.15,.84)

    def house(x0,x1,y,z0,z1,m,rake=0.):
        rings(f,[[(x0,-y,z),(x1-.34-r,-y,z),(x1-r,-.55*y,z),(x1-r,.55*y,z),(x1-.34-r,y,z),(x0,y,z)]
                 for z,r in ((z0,0),(z1,rake))],m)
    house(-.482*l,.392*l,.465*w,.49,.93,white)
    house(-.488*l,.4*l,.488*w,.925,.965,'e7e2d6')
    house(-.482*l,.372*l,.462*w,.96,1.37,white,.05)
    house(-.49*l,.378*l,.492*w,1.365,1.41,'23466e')
    house(-.485*l,.372*l,.474*w,1.4,1.418,deck)
    for s in (-1,1):
        for z,h,step,wide,out in ((.72,.27,.455,.3,.466),(1.17,.27,.455,.33,.462),(.3,.1,.62,.17,.502)):
            n=round(.82*l/step)
            for k in range(n):
                f.block(-.462*l+.012+(k+.5)*step,s*(out*w+.004),z,wide,.022,h,foam.choice(cabin))
        for z in (1.5,1.6):
            f.block(-.057*l,s*.47*w,z,.84*l,.016,.016,white)
        for k in range(20):
            f.block(-.475*l+.0437*k*l,s*.47*w,1.5,.018,.018,.18,white)
    for z in (.72,1.17):
        for y in (-.3,.03,.32):
            f.block(.392*l-(.02 if z<1 else .285),y*w,z,.03,.24*w,.2,foam.choice(cabin))
    for x in (-1.9,-.6,.7,2.):
        for y in (-.4,.4):
            f.vertical(x,y*w,1.41,1.92,.018,white,n=4)
    for k in range(4):
        f.block(-1.9+1.3*k+(-.31 if k else 0),0,1.935+.004*k,1.28,.9*w,.03,'f3ead6' if k%2 else 'cfe0ea')
    f.block(.262*l,0,1.52,.95,.62*w,.22,white)
    f.block(.262*l,0,1.7,.97,.63*w,.15,'River glass')
    f.block(.262*l,0,1.8,1.12,.72*w,.05,'23466e')
    f.vertical(.25*l,.1,1.82,2.3,.018,white,n=4)
    f.block(.25*l,.1,2.32,.06,.06,.06,'Lantern bulb')
    f.vertical(-.485*l,0,1.42,1.95,.014,white,n=4)
    for k,m in enumerate(('Flag red','Flag blue','Flag white')):
        f.block(-.485*l-.17,0,1.9-.075*k,.32,.012,.075,m)
    for k in range(26):
        x,y=foam.uniform(-.45,.2)*l,foam.uniform(-.38,.38)*w
        if k%5==0:
            g=Corner(f,x,y,1.42,foam.uniform(-2.,-1.))
            g.block(.05,0,.05,.34,.15,.02,'e1713a' if k%2 else 'e9dfc8')
            person(g,-.02,0,.05,0,'lie',.46)
        else:
            person(f,x,y,1.42,foam.uniform(0,tau),'stand',.46)
    for k in range(6):
        g=Corner(f,-.44*l+k*.115*l,-.476*w,1.27)
        archivolt(g,0,-.012,.2,.05,.05,.022,.02,'e1713a',8,0,tau)


def splav(f,l,w,kind):
    """A floating restaurant on steel floats. The shore lies on the side of +y."""
    for y in (-.36,0,.36):
        f.tube((-.5*l,y*w,.05),(.5*l,y*w,.05),.17,'4a545c',n=8)
    f.block(0,0,.27,l+.16,w+.16,.12,deck)
    f.block(0,-.5*w-.09,.27,l+.2,.05,.16,{'white':'2f5f9a','club':'Club violet','oak':'8a5f3c'}[kind])
    if kind=='white':                                    # a white pavilion under red tiles
        f.block(.16*l,.14*w,.72,.56*l,.6*w,.8,white)
        for s in (-1,1):
            for k in range(6):
                f.block(.16*l+(k-2.5)*.092*l,.14*w+s*(.3*w+.01),.72,.066*l,.02,.42,'honey')
        cap(f,.16*l,.14*w,1.12,.64*l,.76*w,.44,.4*l,.1*w,'Tile roof')
        parasols=[(-.4,-.25),(-.4,.2),(-.24,-.3),(-.05,-.33),(.12,-.35),(.3,-.35),(.45,-.33),(-.22,.24)]
        cloth=CLOTHS[0]
    elif kind=='club':                                   # a dark glass box with a dance floor on its roof
        f.block(.05*l,.08*w,.75,.72*l,.7*w,.86,'2c3040')
        for s in (-1,1):
            for k in range(8):
                f.block(.05*l+(k-3.5)*.088*l,.08*w+s*(.35*w+.01),.72,.07*l,.02,.56,('Club violet','Club rose','Club amber','River glass')[(k*3+s)%4])
        f.block(.05*l,.08*w,1.2,.78*l,.78*w,.06,white)
        for u in (-.33,-.12,.1,.31,.43):
            for v in (-.29,.45):
                f.vertical(u*l,v*w,1.22,1.5,.016,white,n=4)
        for v in (-.29,.45):
            f.block(.05*l,v*w,1.5,.77*l,.02,.03,'Club rose')
        for k in range(20):
            person(f,foam.uniform(-.3,.4)*l,foam.uniform(-.22,.4)*w,1.23,foam.uniform(0,tau),foam.choice(('stand','reach','point')),.54)
        parasols=[(-.43,-.2),(-.43,.25)]
        cloth=CLOTHS[4]
    else:                                                # an old raft house of oak
        f.block(-.1*l,.12*w,.7,.62*l,.62*w,.76,'8a5a34')
        for s in (-1,1):
            for k in range(6):
                f.block(-.1*l+(k-2.5)*.1*l,.12*w+s*(.31*w+.01),.74,.056*l,.02,.36,'honey')
        cap(f,-.1*l,.12*w,1.08,.72*l,.86*w,.5,.66*l,.05*w,'b98a4e')
        parasols=[(.28,-.25),(.42,-.25),(.3,.2),(.44,.18),(-.35,-.36),(-.15,-.36),(.06,-.36)]
        cloth=CLOTHS[2]
    for u,v in parasols:
        g=near(f,u*l,v*w,.33,foam.uniform(0,1.5))
        table(g,0,0,0,foam.choice((2,3,4)))
        parasol(g,.02,.02,0,.42,.7,*cloth)
    for k in range(12):
        t=-.48+.96*k/11
        f.vertical(t*l,-.5*w,.33,.62,.014,white,n=4)
    f.block(0,-.5*w,.62,l,.025,.025,white)
    masts=[(u*l,v*w) for u,v in ((-.49,-.47),(-.17,-.49),(.17,-.49),(.49,-.47),(.49,.45),(-.49,.45))]
    for x,y in masts:
        f.vertical(x,y,.3,1.95,.022,white,n=5)
    for (x,y),(u,v) in zip(masts,masts[1:]+masts[:1]):
        bulbs(f,(x,y,1.93),(u,v,1.93),max(6,round(hypot(u-x,v-y)/.26)),.13,.034)
    for s in (-1,1):                                     # mooring lines to the bank
        f.tube((.46*l*s,.5*w,.36),(.62*l*s,.5*w+1.3,.75),.018,'Hemp',n=4)
    f.block(.3*l,.5*w+.75,.42,.5,1.5,.05,deck)           # and the gangway


def barge_train(f):
    """Two open barges and the pusher behind them. The bow is at +u."""
    for x,m,load in ((2.75,'7a2d26','d9b878'),(-.55,'2f4a5f','4a4442')):
        g=Corner(f,x,0,0)
        hull(g,3.2,1.2,[([(-.1,.97),(.26,1.)],m),([(.25,1.02),(.31,1.02)],'e7e2d6')],.12,.94)
        g.block(-.05,0,.33,2.6,.92,.06,'39424c')
        for k in range(5):
            lathe(g,-1.05+.5*k,0,[(.34,.42),(.5,.24),(.6,.03)],load,8)
    g=Corner(f,-3.05,0,0)
    hull(g,1.7,1.05,[([(-.1,.96),(.08,1.)],'8c2b22'),([(.07,1.),(.36,1.02)],'20405f'),([(.35,1.04),(.4,1.04)],white)],.1,.92)
    g.block(-.1,0,.62,1.05,.78,.44,white)
    g.block(.08,0,.98,.62,.66,.3,'River glass')
    g.block(.08,0,1.16,.76,.8,.06,'c23b3a')
    g.vertical(-.5,0,.8,1.3,.09,'20405f',.08,8)
    g.vertical(.05,0,1.16,1.65,.016,white,n=4)
    g.block(.05,0,1.67,.06,.06,.06,'Lantern bulb')
    for s in (-1,1):
        for k in range(3):
            g.block(-.4+.3*k,s*.4,.66,.16,.02,.18,'honey')


POSES['row']=([(0,.06,.08),(.2,.08,.2),(.36,.08,.06)],(0,.04,-.05,.42),[(-.03,.13,.4),(.2,.08,.26)])


def shell(f,l,w,m,crew,top,cox=True):
    """A racing shell. Its crew look aft."""
    hull(f,l,w,[([(-.02,.86),(.05,1.),(.08,.88)],m)],.43,.08)
    for k in range(crew):
        x=(k-(crew-1)/2)*.6-(.18 if cox else 0)
        person(f,x,0,.04,pi,'row',.56,top,'2a3350')
        s=1 if k%2 else -1
        f.tube((x-.15,.05*s,.24),(x+.1,1.15*s,.04),.014,'e8dcc0',n=3)
        f.block(x+.12,1.22*s,.035,.09,.22,.016,'e2a53a')
    if cox:
        person(f,-(crew-1)/2*.6-.85,0,.04,0,'sit',.48,'f6cf52')


def rowboat(f,m,top,riders=1):
    hull(f,1.75,.62,[([(-.06,.8),(.12,.98),(.17,1.)],m),([(.165,1.02),(.19,1.02)],white),([(.18,.88),(.186,.86)],deck)],.42,.62,.12)
    person(f,-.05,0,.16,pi,'row',.56,top)
    for s in (-1,1):
        f.tube((-.2,.1*s,.36),(-.05,.95*s,.05),.014,'e8dcc0',n=3)
        f.block(-.03,1.*s,.04,.08,.2,.014,'e8dcc0')
    for k in range(riders):
        person(f,-.62+1.15*k,0,.18,0 if k==0 else pi,'sit',.54)


def sail(f,tack,clew,peak,belly,m,n=6):
    """A triangular sail that swells to the side of belly."""
    a,b,c=Vector(tack),Vector(clew),Vector(peak)
    rows=[]
    for i in range(n+1):
        t=i/n
        p,q=a.lerp(c,t),b.lerp(c,t)
        rows.append([tuple(p.lerp(q,s)+Vector((0,belly*sin(pi*s)*(1-t)**.6*sin(pi*(.25+.6*t)),0))) for s in (0,.25,.5,.75,1)])
    for i,(low,high) in enumerate(zip(rows,rows[1:])):
        for k in range(4):
            f.face([low[k],low[k+1],high[k+1],high[k]],'c23b3a' if i==3 and m=='main' else 'fffaf0')


def dinghy(f,l=2.7):
    hull(f,l,.32*l,[([(-.1,.84),(.05,.96)],'2f5f9a'),([(.045,.97),(.24,1.02)],white),([(.23,.9),(.246,.88)],deck)],.5,.72,.2)
    f.vertical(.3,0,.24,3.6,.026,white,.014,n=5)
    f.tube((.3,0,.6),(-1.,.3,.58),.022,white,n=4)
    sail(f,(.27,0,.66),(-.98,.3,.64),(.29,0,3.5),.24,'main')
    sail(f,(1.24,0,.38),(.22,.34,.54),(.32,0,3.1),.18,'fore',5)
    person(f,-.75,-.22,.24,1.2,'sit',.54,'c23b3a')
    person(f,-.35,-.26,.24,1.5,'sit',.54,'f4efe2')


def afloat(name,draw,x,d,a,k=1.,trail=None,*args):
    """Put a boat on the river, with its wake if it is under way."""
    f=city_parts()
    g=Corner(f,x,d,0,a,k)
    draw(g,*args)
    if trail:
        wake(g,*trail)
    f.draw(name,0,0,0)


afloat('River cruiser',river_ship,-23.8,-20.2,.7,1.28,(12.,1.86,7.))
afloat('Splav • red roof',splav,-12.1,-6.8,1.36+pi,.9,None,4.6,2.5,'white')
afloat('Splav • glass box',splav,-26.2,-4.6,.98,1.,None,5.4,2.6,'club')
afloat('Splav • oak house',splav,-19.4,3.3,.86,.95,None,5.,2.5,'oak')
afloat('Barge train',barge_train,-9.6,25.4,1.42,1.05,(8.8,1.2,3.5,.6))
afloat('Four with cox',shell,-25.2,-33.4,1.02,1.,(4.6,.3,1.6,.4),4.6,.34,'f4e6cf',4,'c23b3a')
afloat('Four with cox',shell,-29.4,-40.2,.98,1.,(4.6,.3,1.6,.4),4.6,.34,'e2a53a',4,'2f5f9a')
afloat('Rowing boat',rowboat,-18.4,-25.4,2.5,1.,None,'c23b3a','f4efe2',1)
afloat('Rowing boat',rowboat,-30.8,-46.8,.5,1.,None,'2f6b52','8fb0c6',2)
f=city_parts()
for x,d,a in ((-20.6,-33.6,.6),(-21.3,-34.4,.9),(-20.4,-34.9,.3),(-26.6,-45.6,2.4),(-27.3,-46.4,2.),(-17.,-22.,2.2)):
    g=Corner(f,x,d,0,a,.95)                              # swans
    hull(g,.42,.2,[([(-.02,.7),(.05,1.),(.12,.8),(.16,.4)],'fbf8f0')],.4,.3)
    g.tube((.15,0,.1),(.2,0,.27),.035,'fbf8f0',.024,n=5)
    g.tube((.2,0,.27),(.27,0,.25),.028,'fbf8f0',.014,n=5)
    g.tube((.27,0,.25),(.32,0,.235),.013,'e1713a',.006,n=3)
f.draw('Swans',0,0,0)
afloat('Sailing dinghy',dinghy,-31.2,-31.4,.35,1.1,(2.7,.86,2.2,.5))
group('25  •  Roses, lilac and spring leaves')
WHITE,PALE,RED,ORANGE,YELLOW,VIOLET,PINK=range(12,19)
surface('Rose earth','8a6146',.9)


def bed(name,ring,z,tones,height,step=.21):
    """A flower bed along a line of (x, d, half width): earth, and rows of flowers in one colour each."""
    n=len(ring)
    for a,b in zip(ring,ring[1:]):
        L=hypot(b[0]-a[0],b[1]-a[1])
        t=atan2(b[1]-a[1],b[0]-a[0])
        row=TreeSpan((a[0]+b[0])/2,(a[1]+b[1])/2,on((a[0]+b[0])/2,(a[1]+b[1])/2,0),leafage)
        for i in range(max(1,round(L/step))):
            for j,tone in enumerate(tones):
                s=(i+wood.random())/max(1,round(L/step))
                o=((j+.5)/len(tones)-.5)*2*a[2]+wood.uniform(-.05,.05)
                x,d=a[0]+(b[0]-a[0])*s-o*sin(t),a[1]+(b[1]-a[1])*s+o*cos(t)
                blossom(xyz(x,d,lawn(x,d)+z),height*wood.uniform(.8,1.15),tone)
        row.finish()


def arc(x,d,r,a0,a1,half,n=8):
    return [(x+r*cos(a0+(a1-a0)*k/n),d+r*sin(a0+(a1-a0)*k/n),half) for k in range(n+1)]


def lilac(x,d,r,bloom=VIOLET):
    """A tall lilac with its cones of flowers."""
    z=lawn(x,d)
    row=TreeSpan(x,d,z,leafage,twigs)
    for k in range(3):
        a=k*tau/3+.4
        twigs.tube((x+.08*r*cos(a),d+.08*r*sin(a),z-.05),(x+.5*r*cos(a),d+.5*r*sin(a),z+1.3*r),.05*r,'Bark',.03*r,5)
    for j in range(34):
        t,a=(j+.5)/34,2.4*j+wood.uniform(-.2,.2)
        w=r*(.86 if j%3 else .4)*sin(pi*(.26+.64*t))
        c=xyz(x+w*cos(a),d+w*sin(a),z+r*(.3+1.5*t))
        leafy(c,.4*r,.34*r,CHESTNUT,10,.16+.1*r)
        for i in range(3):                               # two crossed blades make a small cone
            b=a+wood.uniform(-.7,.7)
            p=c+(xyz(cos(b),sin(b),0)*wood.uniform(.2,.42)+up*wood.uniform(.08,.36))*r
            h=wood.uniform(.13,.2)*r**.5
            for k in range(2):
                s=xyz(cos(k*pi/2+b),sin(k*pi/2+b),0)*h*.42
                leafage.face([p-up*.6*h,p-s-up*.1*h,p+up*h,p+s-up*.1*h],bloom)
    row.finish()


# The rose garden round the fisherman's fountain.
f=city_parts()
rx,rd=roses
rz=lawn(rx,rd)
lathe(f,rx,rd,[(rz-.4,1.38),(rz+.24,1.38),(rz+.24,1.45),(rz+.33,1.45),(rz+.33,1.18)],'Bastion trim',20,caps=False)
basin=material('Fjord').copy()
basin.name='Fountain water'
f.vertical(rx,rd,rz+.1,rz+.235,1.2,basin,n=20)
for k in range(9):                                       # rocks, the fisherman and his catch in bronze
    a=k*2.4
    q=.13*sqrt(k)
    lathe(f,rx+q*cos(a),rd+q*sin(a),[(rz+.1,.24),(rz+.42-.035*k,.2),(rz+.62-.045*k,.09)],('bcb09e','a59a8a')[k%2],6,a)
for p,q,r,t in (((-.1,0,.62),(-.06,0,.95),.07,.06),((.1,.05,.58),(.06,.02,.95),.07,.06),((0,0,.93),(.06,0,1.32),.12,.14),
                ((.08,0,1.34),(.1,0,1.52),.08,.075),((-.06,-.08,1.28),(.22,-.2,1.12),.045,.035),((.12,.1,1.28),(.3,.12,1.42),.045,.035)):
    f.tube((rx+p[0],rd+p[1],rz+p[2]),(rx+q[0],rd+q[1],rz+q[2]),r,'Dark bronze',t,n=7)
loop=[(.3,.12,1.42),(.42,0,1.2),(.24,-.2,1.12),(.02,-.24,.98),(-.2,-.12,.8),(-.26,.06,.62)]
for p,q in zip(loop,loop[1:]):
    f.tube((rx+p[0],rd+p[1],rz+p[2]),(rx+q[0],rd+q[1],rz+q[2]),.05,'Bronze',.045,n=6)
surface('Water jet','dcebef',.2,.02)
for k in range(8):
    a=k*tau/8
    path=[(rx+r*cos(a),rd+r*sin(a),rz+z) for r,z in ((1.12,.3),(.9,.62),(.66,.66),(.42,.36))]
    for p,q in zip(path,path[1:]):
        f.tube(p,q,.018,'Water jet',n=4)
for k in range(8):
    a=k*tau/8+tau/16
    if k%2:
        x,d=rx+2.*cos(a),rd+2.*sin(a)
        seat(f,x,d,rz+.04,a+pi,2)
for k in range(34):
    a,q=crowd.uniform(-pi,pi),crowd.choice((1.75,2.1,4.75,5.1))+crowd.uniform(-.15,.15)
    x,d=rx+q*cos(a),rd+q*sin(a)
    if q<3 or abs((a%(tau/4))-tau/8)>.2:
        (child if k%4==1 else person)(f,x,d,on(x,d,.04),a+(pi if q<3 else pi/2)+crowd.uniform(-.4,.4),crowd.choice(('stand','walk','point')))
f.draw("Fountain of the fisherman",0,0,0)
plaza('Ground cover • rose garden',rx,rd,2.55,.043)
for k in range(4):
    footpath('Ground cover • rose garden',[(rx+q*cos(k*tau/4+tau/8),rd+q*sin(k*tau/4+tau/8)) for q in (2.3,3.4,4.5)],.42,.03)
    a0,a1=k*tau/4+tau/8+.24,(k+1)*tau/4+tau/8-.24
    bed('roses',arc(rx,rd,3.05,a0,a1,.36),.02,(RED,RED,PINK) if k%2 else (PINK,PALE,PINK),.34)
    bed('roses',arc(rx,rd,3.98,a0+.02,a1-.02,.3),.02,(WHITE,YELLOW) if k%2 else (WHITE,RED),.3)
plaza('Ground cover • rose garden',rx,rd,5.35,.036,r0=4.55)
for line,half in (([by(-1.6,-79.),(-13.,-79.6),(rx+5.,rd+1.)],.85),([(rx-4.8,rd-1.6),(-28.,-86.),(-36.,-89.)],.8),
                  ([(rx-1.,rd+4.9),(-21.6,-70.),(-22.,-60.),(-17.4,-50.),(-12.,-47.5)],.7),
                  ([by(1.7,-86.),(-1.2,-83.6),(1.2,-81.2)],.8),([(10.4,-76.6),(13.6,-73.4),(16.,-70.6)],.8),
                  ([(20.5,-66.4),(26.,-62.8),(36.,-60.)],.8),([by(1.7,-69.4),(-3.4,-70.3)],.8),
                  ([by(-1.6,-49.),(-2.8,-47.8)],.8)):
    footpath('Ground cover • park paths',line,half)

# A terrace café beside the bandstand.
f=city_parts()
tx,td=18.2,-68.4
plaza('Ground cover • café terrace',tx,td,4.3,.043,'Terrace stones')
g=Corner(f,tx+1.6,td+2.6,lawn(tx+1.6,td+2.6),-.2,1.1)
g.block(0,0,.72,3.1,1.5,1.5,'f3e2c0')
g.block(0,0,1.52,3.5,1.9,.1,white)
cap(g,0,0,1.57,3.4,1.8,.5,1.7,.3,'5f8fb0')
for k in range(5):
    g.block(-1.2+.6*k,-.76,.78,.42,.03,.92,'honey')
    g.block(-1.2+.6*k,-.79,1.2,.46,.03,.05,'2f6b52')
for k in range(10):
    u,v=-1.6+.32*k,-1.36
    g.face([(u,v,1.12),(u+.32,v,1.12),(u+.32,-.8,1.42),(u,-.8,1.42)],CLOTHS[2][k%2])
    g.face([(u,v,1.03),(u+.32,v,1.03),(u+.32,v,1.12),(u,v,1.12)],CLOTHS[2][k%2])
for k,(u,v) in enumerate(((-3.1,-.6),(-1.6,-.2),(-.1,-.1),(1.5,-.2),(3.,-.6),(-2.6,-2.1),(-1.,-1.8),(.6,-1.7),(2.2,-2.),(-1.6,-3.4),(0.,-3.3),(1.6,-3.4))):
    x,d=tx+u+crowd.uniform(-.15,.15),td+v+crowd.uniform(-.15,.15)
    h=near(f,x,d,on(x,d,.045),crowd.uniform(0,1.5))
    table(h,0,0,0,crowd.choice((2,3,4,4)))
    parasol(h,.02,.02,0,.5,.8,*(CLOTHS[2] if k%2 else ('fbf3e0','ecd9ae')))
for x,d,a in ((tx-.7,td-1.1,2.),(tx+1.2,td-2.7,-1.)):
    person(f,x,d,on(x,d,.045),a,'point',top=white,legs=black)
f.draw('Café terrace',0,0,0)
lamp('Rose garden',xyz(rx-1.2,rd-2.6,rz+2.2),48,.4,'ffd09a',xyz(rx,rd,rz+.6))
lamp('Café lanterns',xyz(tx-.4,td-1.6,lawn(tx,td)+2.),34,.4,'ffca8c')

# Families on rugs, children at play and dogs.
f=city_parts()
for x,d,n,k in ((-14.6,-55.2,3,1),(-18.4,-61.2,2,0),(-11.6,-65.4,3,1),(-15.8,-67.2,4,1),(-21.4,-53.4,2,1),(-25.6,-61.4,3,0),(-24.8,-68.4,2,1),
                (-13.6,-91.4,3,1),(-17.4,-94.6,2,0),(-8.8,-93.4,3,1),(-22.6,-93.8,3,1),(11.8,-50.2,3,1),(7.4,-55.6,2,0),(13.4,-54.4,3,1),
                (10.6,-65.2,2,1),(9.4,-89.4,3,1),(5.4,-90.6,2,0),(12.4,-87.4,4,1),(14.6,-97.,2,1),(9.8,-24.6,3,1),(6.2,-27.4,2,0),(11.4,-29.4,2,1),
                (1.6,-25.6,3,0),(-4.4,-92.6,3,1),(-1.2,-96.8,2,0),(-6.4,-97.6,3,1),(7.6,-97.4,3,1),(18.6,-93.6,2,1),(21.6,-79.6,3,1),(-24.6,-89.4,2,0),(-14.8,-98.6,3,1),(24.4,-57.2,3,1),(21.2,-59.6,2,0),(28.2,-66.4,3,1),(25.4,-72.6,2,1),(17.6,-58.2,3,1),(2.2,-94.6,3,1),(21.4,-27.4,2,0)):
    x,d=x+crowd.uniform(-.3,.3),d+crowd.uniform(-.3,.3)
    if free(x,d,.8):
        blanket(f,x,d,on(x,d,.015),crowd.uniform(-.5,.5),n,k)
for x,d,a,m in ((-14.2,-58.6,.4,'8a5a34'),(-22.8,-64.6,2.2,'e3d2b4'),(10.4,-53.2,-.5,'2f2a28'),(7.6,-88.2,2.6,'b98a52'),(-11.2,-90.2,.2,'8a5a34'),(23.4,-60.6,1.4,'e3d2b4')):
    dog(f,x,d,on(x,d),a,m)
    person(f,x+.7,d-.4,on(x+.7,d-.4),a+2.6,crowd.choice(('point','stand')))
for x,d,n in ((-15.4,-61.2,8),(11.6,-26.6,7),(6.6,-93.6,8)):     # children dance in a ring
    for k in range(n):
        a=k*tau/n
        X,D=x+.72*cos(a),d+.72*sin(a)
        child(f,X,D,on(X,D),a+pi/2,'walk')
for k in range(60):                                      # and everybody else on the grass and the paths
    x,d=crowd.uniform(-24,27),crowd.uniform(-99,-24)
    if x<edge(d)+9 or trench(x,d)[1]<13.5 and x>8 or abs(x-interpolate(walk,d))<4.4 or not free(x,d,1.):
        continue
    kind=k%4
    if kind==3:
        chat(f,x,d,on(x,d),3)
    else:
        group_of(f,x,d,on(x,d),crowd.uniform(0,tau),crowd.choice((1,2,2,3)))
for line in ([(-13.,-79.6),(-10.2,-79.4)],[(-21.9,-66.),(-21.7,-71.),(-22.,-59.)],[(13.6,-73.4),(12.,-75.)],[(24.,-64.1),(28.,-62.1),(31.,-61.3)]):
    for x,d in line:
        group_of(f,x,d,on(x,d,.04),crowd.uniform(-.3,.3)+crowd.choice((0,pi)),2)

# The playground in the corner: a slide, swings, a climbing net and a seesaw.
sx,sd=playground
sz=lawn(sx,sd)+.05
surface('Play sand','ecd9ad',.9)
plaza('Ground cover • playground',sx,sd,3.7,.043,'Play sand')
g=Corner(f,sx-1.3,sd+1.1,sz,-.5,1.3)
for u in (-.3,.3):
    for v in (-.3,.3):
        g.vertical(u,v,-.1,1.35,.035,'c8362f',n=6)
g.block(0,0,.66,.7,.7,.05,'e2a53a')
cap(g,0,0,1.33,.86,.86,.42,.04,.04,'2f7fb4')
for s in (-1,1):
    g.block(0,.33*s,.84,.6,.03,.26,('f6cf52','3e9a6a')[s>0])
    g.tube((.34,.17*s,.72),(1.5,.17*s,.09),.028,'f6cf52',n=4)
g.face([(.34,-.17,.68),(1.5,-.17,.05),(1.5,.17,.05),(.34,.17,.68)],'d8e2e6')
for k in range(5):
    g.tube((-.34-.07*k,-.16,.58-.13*k),(-.34-.07*k,.16,.58-.13*k),.02,'c8362f',n=4)
child(g,.72,0,.5,0,'sit')
child(g,-.05,.05,.69,0,'stand')
g=Corner(f,sx+1.5,sd+.9,sz,.5,1.3)
for s in (-1,1):
    for t in (-1,1):
        g.tube((.85*s,.32*t,-.05),(.75*s,0,1.),.03,'2f7fb4',n=5)
g.tube((-.75,0,1.),(.75,0,1.),.03,'2f7fb4',n=5)
for u,sway in ((-.4,.0),(.0,.12),(.4,-.1)):
    for v in (-.09,.09):
        g.tube((u+v,0,1.),(u+v,sway,.24),.007,'39424c',n=3)
    g.block(u,sway,.23,.24,.11,.02,'c8362f')
    if sway or u<0:
        child(g,u,sway,.24,pi/2,'chair')
g=Corner(f,sx+.3,sd-1.4,sz,.2,1.3)
g.vertical(0,0,-.05,1.55,.04,'39424c',.03,7)
ring8=[(1.05*cos(k*tau/8),1.05*sin(k*tau/8)) for k in range(8)]
for k,(u,v) in enumerate(ring8):
    U,V=ring8[(k+1)%8]
    g.tube((u,v,0),(0,0,1.5),.014,'c8362f',n=3)
    for t in (.25,.5,.75):
        g.tube((u*(1-t),v*(1-t),1.5*t),(U*(1-t),V*(1-t),1.5*t),.01,'c8362f',n=3)
for u,v,w in ((-.5,-.35,.5),(.42,-.42,.42),(.1,-.36,.85)):
    child(g,u,v,w,pi/2,'reach')
g=Corner(f,sx-2.,sd-1.2,sz,-.35,1.3)
g.block(0,0,.13,.14,.2,.26,'2f7fb4')
g.tube((-.75,0,.17),(.75,0,.38),.035,'f6cf52',n=5)
child(g,-.62,0,.2,0,'sit')
child(g,.62,0,.38,pi,'sit')
for k in range(26):
    a,q=crowd.uniform(-pi,pi),crowd.uniform(2.,4.4)
    x,d=sx+q*cos(a),sd+q*sin(a)
    (person if q>3.3 else child)(f,x,d,on(x,d,.04),a+pi+crowd.uniform(-.6,.6),crowd.choice(('stand','walk','point','stand')))
for a in (.4,1.6,2.8,-2.6):
    x,d=sx+3.95*cos(a),sd+3.95*sin(a)
    seat(f,x,d,on(x,d,.02),a+pi,2)
f.draw('Families, dogs and the playground',0,0,0)

# Borders in full flower along the walk, tulips first and roses round the music.
def border(side,d0,d1,tones,off=.75,half=.3,height=.3):
    n=max(2,round(abs(d1-d0)/1.1))
    bed('border',[(*by(side*(breadth(d0+(d1-d0)*k/n)+off),d0+(d1-d0)*k/n),half) for k in range(n+1)],.01,tones,height)


border(1,-63.2,-67.4,(RED,YELLOW,RED))
border(1,-72.4,-79.6,(PINK,WHITE,PINK))
border(-1,-64.8,-69.2,(YELLOW,ORANGE,RED))
border(-1,-74.6,-77.6,(WHITE,VIOLET,WHITE))
border(-1,-26.8,-33.,(RED,YELLOW,ORANGE))
border(1,-26.6,-33.4,(PINK,WHITE,VIOLET))
border(-1,-36.,-42.4,(WHITE,PINK,RED))
border(1,-87.6,-96.,(YELLOW,RED,ORANGE))
border(-1,-86.6,-94.,(VIOLET,WHITE,PINK))
for a0,a1,tones in ((-2.75,-1.95,(RED,WHITE,RED)),(-1.2,-.35,(RED,WHITE,RED)),(.2,1.1,(PINK,YELLOW)),(1.9,2.6,(PINK,YELLOW))):
    bed('music',arc(*music,5.65,a0,a1,.32),.01,tones,.32)
bed('carousel',arc(*carousel,5.05,.9,2.7,.32,10),.01,(YELLOW,RED,WHITE),.3)
bed('carousel',arc(*carousel,5.05,3.4,4.2,.32,5),.01,(YELLOW,RED,WHITE),.3)
bed('café',arc(tx,td,4.75,-2.5,-.9,.3,10),.01,(PINK,WHITE),.32)
for x0,x1 in ((3.6,7.2),(15.2,20.4),(25.6,30.4)):        # tulips below the avenue
    n=round((x1-x0)/1.1)
    bed('avenue',[(x0+(x1-x0)*k/n,interpolate(avenue,x0+(x1-x0)*k/n)-1.75,.28) for k in range(n+1)],.01,(RED,YELLOW),.28)
for x,d,r,bloom in ((-19.6,-37.2,1.,VIOLET),(-21.4,-39.6,.85,WHITE),(-24.6,-46.4,1.05,VIOLET),(-26.2,-49.2,.9,VIOLET),(-14.6,-28.8,.8,VIOLET),
                    (-25.2,-77.8,1.1,VIOLET),(-26.2,-81.4,1.,WHITE),(-24.2,-87.4,1.1,VIOLET),(-15.2,-87.2,.95,VIOLET),(-13.6,-75.4,.85,WHITE),(-19.,-74.8,.9,VIOLET),
                    (13.2,-64.2,.95,VIOLET),(23.2,-70.2,1.05,VIOLET),(23.8,-67.4,.85,WHITE),(14.6,-81.4,.95,VIOLET),(24.8,-81.,1.05,VIOLET),(15.2,-91.4,1.,WHITE),
                    (13.6,-34.8,.9,VIOLET),(11.8,-33.6,.75,WHITE),(29.4,-57.4,1.,VIOLET)):
    lilac(x,d,r,bloom)

# Drifts of daisies, dandelions and speedwell in the grass.
drift=Random(414)
for k in range(150):
    x,d=drift.uniform(-30,33),drift.uniform(-106,-20)
    if (x<edge(d)+3.6 or abs(x-interpolate(walk,d))<4.6 or trench(x,d)[1]<11 and trench(x,d)[0]>-4
            or any(hypot(x-a,d-b)<r+3.2 for a,b,r,_ in places) or hypot(x-tx,d-td)<5.6):
        continue
    row=TreeSpan(x,d,lawn(x,d),leafage)
    tone=drift.choice((WHITE,WHITE,YELLOW,YELLOW,PALE,VIOLET))
    for i in range(drift.randint(14,34)):
        X,D=x+drift.gauss(0,1.15),d+drift.gauss(0,.8)
        q=xyz(X,D,lawn(X,D)+.05)
        s,t=xyz(drift.uniform(.032,.052),0,0),xyz(0,.03,.035)
        leafage.face([q-s,q-t,q+s,q+t],tone)
    row.finish()

# Trees stand in loose groups at the sides, in the light greens of April.
for x,d,h,tint,wide,bloom in (
        # left corner and the edge of the meadow
        (-27.4,-66.4,4.6,LIME,1.,None),(-29.2,-73.4,5.4,PLANE,1.05,None),(-27.4,-91.6,5.8,LIME,1.,None),(-22.4,-98.6,5.2,CHESTNUT,1.05,WHITE),
        (-16.4,-101.4,4.6,PLANE,1.,None),(-29.,-98.6,6.,PLANE,1.05,None),(-17.9,-58.,4.4,CHESTNUT,1.05,WHITE),(-9.4,-100.6,4.8,LIME,1.,None),
        (-12.8,-61.,3.6,LIME,.95,None),(-23.6,-57.2,3.7,LIME,1.,None),
        # right corner, round the playground and the café
        (25.8,-88.6,5.6,PLANE,1.05,None),(24.6,-95.6,5.4,LIME,1.,None),(16.6,-98.8,5.,CHESTNUT,1.05,PINK),(27.4,-101.,6.,LIME,1.,None),(10.6,-101.4,4.6,PLANE,1.,None),
        (25.2,-76.2,4.8,CHESTNUT,1.05,WHITE),(13.2,-71.4,3.9,LIME,.95,None),(23.4,-63.4,4.4,LIME,1.,None),(27.6,-70.6,4.8,PLANE,1.05,None),(14.2,-84.8,4.,PLANE,1.,None),
        # on the lawns beside the walk
        (8.4,-61.2,4.,LIME,1.,None),(11.6,-57.6,4.6,CHESTNUT,1.05,PINK),(16.4,-61.6,4.,PLANE,1.,None),
        # between the wall and the houses
        (12.6,-28.6,3.5,LIME,1.,None),(15.4,-25.4,3.9,PLANE,1.,None),(23.4,-23.6,4.,CHESTNUT,1.05,WHITE),(29.6,-26.4,4.3,LIME,1.,None),(34.4,-29.4,4.4,PLANE,1.,None),
        (18.,-11.6,3.1,LIME,.9,None),(23.6,-13.,3.2,CHESTNUT,.95,None),(29.2,-14.6,3.2,LIME,.9,None),(35.4,-16.2,3.4,PLANE,.95,None),(14.6,-9.8,2.9,LIME,.9,None)):
    broad(x,d,h,tint,wide,bloom=bloom)
twigs.draw('Crown clusters • park twigs',0,0,0)
leafage.flush('Crown clusters • park')

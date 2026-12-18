"""Athens • from the tiled roofs of the old quarter to the Acropolis.

A compressed cityscape looking across the south-west corner of the Rock.
The Parthenon uses its own east/north axes in full-size metres. Its roof
is open, with an interrupted south colonnade and a repaired west pediment.
The lower city and the relief beyond the walls are at district scale.
"""
from math import atan2, hypot, radians
from mathutils.noise import noise
from mathutils.bvhtree import BVHTree
from random import Random
from city_districts import District
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import aim_camera, color, foliage, key, lighting, moments

incline=9.37
distance=251
eye=xyz(0,-distance*cos(radians(incline)),5.382+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=393)
centre=(1.349,8.731)
axis=radians(60.2)
scale=.221
summit=8.481
odeon=(-5.143,-17.386)
slope=radians(29.7)


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(u,v,h):
    return *move(*centre,axis,u*scale,v*scale),summit+h*scale


def temple(p,label,u=0,v=0,h=0,a=0):
    ob=p.draw(label,*site(u,v,h),axis+a)
    ob.scale=(scale,)*3
    return ob


def rail(p,x,y,z,X,Y,Z,r,m,n=5):
    p.tube((x,y,z),(X,Y,Z),r,m,n=n)


def pane(p,x,y,z,w,h,m):
    p.add([(x+u,y,z+v) for u,v in [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]],[(0,1,2,3)],m)


def limestone(name,light,dark,w,h):
    m=city_bond(surface(name,light,.709,texture=(dark,(2.11,1.58,2.774),.031)),True)
    brick=next(n for n in m.node_tree.nodes if n.type=='TEX_BRICK')
    brick.inputs['Brick Width'].default_value=w
    brick.inputs['Row Height'].default_value=h
    return m


surface('Pentelic marble','f2dcbd',.611,texture=('cc9b6b',(.69,.591,.334),.043))
surface('Old marble','e7c59a',.643,texture=('b2886a',(.562,.771,.347),.061))
surface('Pale repair','fff1da',.623,texture=('e8ccae',(.613,.816,.36),.013))
surface('Chipped marble','fae3c6',.682,texture=('bb9470',(1.611,2.269,1.058),.068))
surface('Calcite','d2b697',.671,texture=('987556',(.633,.671,.393),.051))
surface('Dust','dcc29f',.742,texture=('9f795b',(2.673,3.539,4.731),.044))
surface('Cut limestone','e2c09d',.781,texture=('a47755',(3.281,2.374,4.139),.038))
surface('Acropolis breccia','b59681',.746,texture=('705855',(1.327,1.831,1.626),.07))
surface('Schist','ac9687',.758,texture=('685451',(1.248,1.397,1.687),.063))
surface('Strata','c6b8aa',.781,texture=('7a6f6d',(.932,1.172,2.048),.052))
surface('Heathered slope','92934e',.926,texture=('54552b',(.604,.423,.895),.061))
surface('Myrtle','729037',.911,texture=('384615',(.948,.937,1.172),.046))
surface('Sunlit path','e0c59e',.722,texture=('ac8567',(4.06,3.74,3.651),.047))
surface('Traditional cobbles','cabead',.714,texture=('907c6d',(4.31,4.16,4.91),.029))
limestone('Naos','e6cca4','bc8f65',1.81,.748)
limestone('Acropolis wall','c59d7b','9c7358',.446,.211)
limestone('Poros','e9c8a2','ad885d',.511,.243)
limestone('Ashlar','dfbf9c','9f785b',.234,.116)
limestone('Old mortar','b09073','7a6451',.296,.143)

group('09  •  Parthenon')
blocks=Random(1383)
patina=['Pentelic marble']*4+['Old marble']*2+['Pale repair','Chipped marble']


def spacing(n):
    # Doric corner contraction. Both end bays are narrower.
    edge=(n-3)*2.148+3.683
    return [-edge]+[(i-(n-3)*.5)*4.296 for i in range(n-2)]+[edge]


def column(p,x,y,z,h,r,m,*,flutes=False,part=1):
    # The shaft swells very slightly above the foot, then narrows.
    n=40 if flutes else 12
    def drum(t):
        row=[]
        for i in range(n):
            a=(i+.5)*2*pi/n
            k=r*(1-.233*t+.045*sin(pi*t))
            if flutes and i%2:
                k*=.916
            row.append((x+k*cos(a),y+k*sin(a),z+t*h))
        return row
    ts=[0]+[t for t in (.219,.59) if t<part and flutes]+[min(.922,part)]
    for i,(a,b) in enumerate(zip(ts,ts[1:])):
        material=blocks.choice(patina) if flutes and i==1 else m
        rings(p,[drum(a),drum(b)],material,caps=part<1 and i==len(ts)-2)
    if part<1: return
    lathe(p,x,y,[(z+.921*h,.776*r),(z+.936*h,.872*r),
                 (z+.962*h,1.101*r),(z+.969*h,1.122*r)],m,12,caps=False)
    p.block(x,y,z+.982*h,2.201*r,2.201*r,.038*h,m)


p=city_parts()
for j in range(3):
    w=32.268-.697*j
    L=70.894-.697*j
    p.block(0,0,.158+j*.354,L,w,.374,'Old marble' if j==0 else 'Pentelic marble')
p.block(0,0,-.322,71.241,32.746,.77,'Naos')
temple(p,'Parthenon • crepidoma')
long=spacing(17)
short=spacing(8)
floor=1.053
beam=floor+10.431
p=city_parts()
# Broken southern bays are open through to the rebuilt north side.
drums={6:.304,7:.121,8:.617,9:.115,10:.042,11:.384}
for i,x in enumerate(long):
    for j,y in enumerate(short):
        if i not in (0,16) and j not in (0,7):
            continue
        m=blocks.choice(patina[:6])
        if j==7 and i in (4,5,8,10): m='Pale repair'
        column(p,x,y,floor,10.431,.974 if i in (0,16) and j in (0,7) else .953,m,
               flutes=j==0 or i==0,part=drums.get(i,1) if j==0 else 1)
temple(p,'Parthenon • peristyle')


def lintel(p,row,detail):
    for i,(u,v) in enumerate(zip(row,row[1:])):
        w=v-u
        x=(u+v)*.5
        for dh,t,L,m in [(0,1.326,1.931,blocks.choice(patina)),(1.309,.152,2.147,'Pentelic marble'),
                         (1.441,1.302,1.838,blocks.choice(patina)),(2.702,.316,2.241,'Chipped marble'),
                         (2.991,.257,2.624,'Pentelic marble')]:
            p.block(x,0,beam+dh+t*.5,w+.005,L,t,m)
        if detail:
            for y in (u,x):
                p.block(y,-.897,beam+2.081,.852,.301,1.241,'Old marble')
                for k in (-1,0,1):
                    p.block(y+k*.286,-1.063,beam+2.091,.126,.151,1.163,'Pentelic marble')
                p.block(y,-1.026,beam+1.321,1.049,.226,.163,'Chipped marble')
            if i%4!=1:
                p.block(x,-1.072,beam+3.338,w-.113,.437,.264,blocks.choice(patina))


for front,row in [(True,long[:6]),(True,long[12:]),(False,long)]:
    p=city_parts()
    lintel(p,row,front)
    temple(p,'Parthenon • Doric entablature',0,short[0] if front else short[-1])


def pediment(west):
    p=city_parts()
    lintel(p,short,west)
    z=beam+3.201
    for s in (-1,1):
        for a,b in [(0,2.518),(2.518,5.714),(5.714,8.599),(8.599,11.211),(11.211,14.411)]:
            if not west and a<8: continue
            # Restored lighter tympanum blocks between the old slabs.
            x,X=sorted([a*s,b*s])
            y,Y=3.338-.206*abs(x),3.338-.206*abs(X)
            m='Pale repair' if west and a==0 else blocks.choice(patina[:6])
            polygon(p,[(x,z),(X,z),(X,z+Y),(x,z+y)],-.091,.674,m)
            if a>8 or west and (b>5.714 or s==-1):
                polygon(p,[(x,z+y-.113),(X,z+Y-.113),(X,z+Y+.312),(x,z+y+.312)],
                        -.971,1.691,'Chipped marble')
            if a>8 and west:
                p.block((x+X)*.5,-.671,z+.222,X-x,.824,.514,'Old marble')
        p.block(15.181*s,0,z-1.594,1.577,2.027,2.821,'Pentelic marble')
        p.block(15.163*s,-.154,z-.281,1.751,2.264,.633,'Chipped marble')
        p.block(15.423*s,-.212,z+.282,.698,1.303,.604,'Old marble')
    temple(p,'Parthenon • '+('west pediment' if west else 'east pediment'),
           long[0 if west else -1],0,0,-pi/2 if west else pi/2)


pediment(True)
pediment(False)

# Marble-lined cella, open pronaos and the surviving west porch.
p=city_parts()
p.block(0,0,floor+.207,60.429,22.417,.424,'Pentelic marble')
for side in (-1,1):
    for i in range(11):
        x=(i-5)*4.781
        h=[10.424,9.456,6.236,2.697,2.519,2.438,2.822,2.201,3.732,5.168,8.72][i]
        if side==1: h=min(10.671,h+blocks.uniform(1.7,3.3))
        p.block(x,10.411*side,floor+h*.5,4.794,1.263,h,'Naos')
    for j in range(6):
        column(p,28.677*side,(j-2.5)*3.818,floor+.414,10.228,.843,
               blocks.choice(patina),part=[1,1,.667,.231,.148,1][j] if side==1 else 1)
    for s in (-1,1):
        p.block(24.517*side,s*6.341,6.416,1.224,8.442,10.551,'Naos')
p.block(-28.677,0,12.549,1.896,20.914,2.103,'Pentelic marble')
p.block(-24.517,0,11.714,1.351,5.843,2.251,'Old marble')
p.block(-20.468,0,1.637,6.834,19.841,.399,'Chipped marble')
temple(p,'Parthenon • naos')

group('10  •  The Rock')
# The south curtain turns at the tower foundations. Below it the rock
# flares out along inclined joints, with open pockets of scree.
crest=[(-16.4,-4.562),(-14.8,-7.369),(-11.617,-8.282),(-8.631,-6.635),
       (-6.349,-7.132),(-3.811,-6.801),(.019,-3.813),(3.046,.626),
       (6.131,5.781),(10.631,12.674),(11.557,16.823),(7.362,21.911),
       (3.286,22.617),(-5.817,18.354),(-11.916,14.362),(-14.793,7.764),
       (-16.379,.892)]
quarry=Random(4866)
nwall=len(crest)
normals=[]
for i,(x,d) in enumerate(crest):
    X,D=crest[(i+1)%nwall]
    L=hypot(X-x,D-d)
    normals.append(((D-d)/L,(x-X)/L))
corners=[]
for i,(u,v) in enumerate(normals):
    a,b=normals[i-1]
    k=1/(1+a*u+b*v)
    corners.append(((a+u)*k,(b+v)*k))


def flank(i,s,t):
    (x,d),(a,b)=crest[i%nwall],corners[i%nwall]
    (X,D),(A,B)=crest[(i+1)%nwall],corners[(i+1)%nwall]
    return (x+(X-x)*s+t*(a+(A-a)*s),d+(D-d)*s+t*(b+(B-b)*s))


p=city_parts()
rings(p,[[(*flank(i,0,t),z) for i in range(nwall)]
         for t,z in [(.414,3.477),(.004,summit-.187),(-.032,summit)]],'Acropolis wall')
p.add([(*flank(i,0,0),summit+.007) for i in range(nwall)],[tuple(range(nwall))],'Dust')
for i,(x,d) in enumerate(crest):
    X,D=crest[(i+1)%nwall]
    L=hypot(X-x,D-d)
    # Bonded buttresses, interruption by repaired stretches of the wall.
    def slab(u,v,z,Z,t,T,m):
        rings(p,[[(*flank(i,s,a+(summit-h)*.083),h)
                  for s,a in [(u,w),(v,w),(v,-.174),(u,-.174)]] for h,w in [(z,t),(Z,T)]],m)
    if i<=10 or i>=15:
        slab(0,1,summit-.182,summit+.129,.078,.051,'Poros')
        if i in (0,2,4,5,8,9,16):
            slab(.013,.926,5.143,summit-.483,.036,.053,'Poros' if i in (5,8,16) else 'Old mortar')
        for j in range(round(L*2.07)):
            u=j/round(L*2.07)
            v=min(1,u+quarry.uniform(.306,.71)/L)
            top=summit+quarry.uniform(.132,.211)
            slab(u,v,summit-.066,top,.047,.055,quarry.choice(['Cut limestone','Ashlar','Poros']))
        for t in ([.039,.743] if L>6 else [.071]):
            slab(t,t+min(.683/L,.153),4.352,summit-.084,.602,.169,'Acropolis wall')
        for j in range(round(L)):
            u=quarry.uniform(.08,.751)
            z=quarry.uniform(5.691,7.831)
            slab(u,min(.949,u+quarry.uniform(.39,1.55)/L),z,z+quarry.uniform(.116,.407),
                 .096,.096,quarry.choice(['Poros','Old mortar','Ashlar']))
p.draw('Acropolis • south curtain',0,0,0)

# A closed skirt of stratified stone follows the entire circuit, including
# the rear face. Buttresses are set into it rather than stopping in air.
course=[]
for i,(x,d) in enumerate(crest):
    X,D=crest[(i+1)%nwall]
    count=max(3,round(hypot(X-x,D-d)*2.132))
    for j in range(count):
        u=j/count
        X,D=flank(i,u,0)
        length=hypot(X+2.146,D-5.789)
        course.append((X,D,(X+2.146)/length,(D-5.789)/length))
vs=[]
fs=[]
ids=[]
steps=8
for i,(x,d,u,v) in enumerate(course):
    phase=x*.682+d*.591
    edge=5.998+.471*sin(x*.838-d*.638)+.327*cos(phase)
    width=5.304+.834*sin(phase*1.041)+.685*sin(x*2.973-d*2.132)
    for j in range(steps+1):
        t=j/steps
        k=sin(t*pi)
        h=edge*(1-t)-.561*t+.877*k+quarry.uniform(-.233,.261)
        r=-.42+t*width+k*(.371*cos(x*3.21-d*1.194+t)+quarry.uniform(-.346,.264))
        vs.append(xyz(x+u*r+.57*k,d+v*r,h))
        if j:
            m=i*(steps+1)+j
            n=((i+1)%len(course))*(steps+1)+j
            fs.extend(((m-1,m,n),(m-1,n,n-1)))
            ids.extend([quarry.choice([0,0,0,1,2] if j<6 else [1,3,3,3])]*2)
bluff_index=BVHTree.FromPolygons(vs,fs,all_triangles=True)
mesh('Castle hill',vs,fs,['Strata','Acropolis breccia','Schist','Heathered slope'],indices=ids)


def ledge(p,x,d,z,w,L,h,a,m):
    # Faceted blocks at two scales. Their sheared heads all dip downhill.
    count=quarry.choice([6,7,8])
    outline=[(cos(i*2*pi/count)*w*quarry.uniform(.76,1.167),
              sin(i*2*pi/count)*L*quarry.uniform(.861,1.217)) for i in range(count)]
    lean=quarry.uniform(.216,.611)
    rows=[]
    for r,t in [(.98,-.872),(.942,.213),(.446,.742)]:
        row=[]
        for u,v in outline:
            k=r*quarry.uniform(.855,1.118)
            row.append((*move(x,d,a,u*k+lean*t*w,v*k+t*L*.196),
                        z+(t+.139*v/L+quarry.uniform(-.117,.102))*h))
        rows.append(row)
    rings(p,rows,m)


p=city_parts()
for j,(x,d,u,v) in enumerate(course):
    if not (-17.7<x<14 and d<17.911) or j%2==1: continue
    a=atan2(-u,v)
    for i in range(2):
        k=quarry.uniform(.824,2.11)+i*2.013
        w=quarry.uniform(.565,1.619)
        h=quarry.uniform(.791,2.017)
        z=5.324-.933*k+.617*cos(.684*x+.779*d)
        ledge(p,x+u*k,d+v*k,z,w,quarry.uniform(.82,1.663),h,a,
              quarry.choice(['Acropolis breccia','Strata','Strata','Schist']))
p.draw('Acropolis • limestone outcrops',0,0,0)
ledge_index=BVHTree.FromPolygons([xyz(*v) for v in p.vs],p.fs)


def shelf(x,d):
    p=xyz(x,d,summit+.783)
    hits=(b.ray_cast(p,-up,14.)[0] for b in (bluff_index,ledge_index))
    return max([0]+[q.z for q in hits if q is not None])


def grade(d):
    return min(0,(d+23)*.037)


def city_floor(i,j):
    x=i*.5-62
    d=-153+j*.5
    edge=38.573+.473*sin(.171*x)+.341*cos(.527*x)
    return xyz(x,d,grade(d)-.132*max(0,d-edge)**2)


# The live terrain rolls down just beyond the last solid district.
# Continue under the skyline in the same distant pass as its houses.
grid_mesh('Bank',248,394,city_floor,'Heathered slope')
grid_mesh('Wooded ridge • basin floor',128,34,
          lambda i,j: xyz(i-64,32+j,-.239-.02*max(0,j-23)**2),'Heathered slope')

group('11  •  The western approach')
# Erechtheion. The two porches are at different levels. The slender
# Ionic columns and the smaller maidens sit on their own plinths.
def ionic(p,x,y,h,r,m):
    k=r/.411
    p.block(x,y,.107*k,1.286*k,1.284*k,.216*k,m)
    lathe(p,x,y,[(.134*k,.65*k),(.314*k,.531*k),(.473*k,r),
                 (h-.664*k,.834*r),(h-.471*k,.467*k)],m,12)
    p.block(x,y,h-.281*k,1.355*k,1.008*k,.347*k,m)
    p.block(x,y,h-.074*k,1.47*k,1.133*k,.151*k,'Pentelic marble')
    for s in (-1,1):
        rail(p,x+s*.586*k,y-.514*k,h-.378*k,x+s*.586*k,y+.517*k,h-.378*k,.224*k,m,8)


p=city_parts()
p.block(0,0,.086,23.51,12.117,.354,'Pentelic marble')
for side in (-1,1):
    p.block(-1.863,side*5.011,3.237,18.049,.859,6.124,'Naos')
    p.block(-1.863,side*5.011,6.549,18.198,1.052,.525,'Chipped marble')
    p.block(-10.45,side*2.639,1.588,1.126,5.048,2.754,'Naos')
    for j in range(3):
        ionic(p,-10.461,side*(1.039+1.939*j),6.77,.357,'Old marble')
    p.block(6.428,side*3.11,3.479,.976,3.812,6.636,'Naos')
for j in range(6):
    ionic(p,10.685,(j-2.5)*1.969,6.76,.411,'Pentelic marble')
for i in (6.362,10.719,-10.497):
    p.block(i,0,7.18,1.132,11.039,.877,'Pentelic marble')
    p.block(i,0,7.632,1.489,11.161,.177,'Pale repair')
for x in (-9.67,-6.829,-3.957,-1.124):
    ionic(p,x,11.846,7.741,.486,'Old marble')
p.block(-5.388,11.776,8.04,10.561,1.378,.639,'Pentelic marble')
p.block(-5.388,8.793,7.861,10.904,6.934,.474,'Old marble')
p.block(-6.317,-7.491,.668,6.531,4.624,1.438,'Naos')
p.block(-6.317,-7.491,1.447,6.705,4.741,.218,'Pentelic marble')
for x,y in [(-3.611,-9.442),(-5.418,-9.442),(-7.216,-9.442),(-9.023,-9.442),
            (-3.611,-6.996),(-9.023,-6.996)]:
    lathe(p,x,y,[(1.542,.418),(1.698,.358),(2.714,.291),(3.007,.232),(3.278,.337),
                 (3.351,.258),(3.463,.137),(3.557,.191),(3.801,.178),(3.938,.379)],
          blocks.choice(patina),8)
    p.block(x,y,3.992,.819,.799,.139,'Pentelic marble')
for z,w,L,h,m in [(4.227,6.843,4.811,.431,'Old marble'),(4.486,7.053,5.031,.203,'Pale repair'),
                  (4.869,6.762,4.668,.607,'Naos'),(5.236,7.084,5.191,.247,'Pentelic marble')]:
    p.block(-6.317,-7.584,z,w,L,h,m)
temple(p,'Erechtheion • porch of the Caryatids',-36.11,29.216)

# West entrance and the little temple of Athena Nike above its bastion.
p=city_parts()
p.block(0,0,.097,8.312,5.897,.398,'Chipped marble')
p.block(0,0,1.926,4.144,4.618,3.446,'Naos')
for s in (-1,1):
    for j in range(4):
        ionic(p,3.642*s,(j-1.5)*1.557,4.134,.266,'Pentelic marble')
p.block(0,0,4.479,8.041,5.443,.688,'Pentelic marble')
p.block(0,0,4.879,8.398,5.689,.176,'Pale repair')
temple(p,'Athena Nike',-86.714,22.398,.021)
p=city_parts()
for j in range(4):
    p.block(0,0,j*.247,20.81-.542*j,21.816-.435*j,.289,'Old marble')
for j in range(6):
    for s in (-1,1):
        y=(j-2.5)*3.379+(.674 if j>=3 else -.674)
        column(p,8.719*s,y,.837,8.653,.758,blocks.choice(patina))
for s in (-1,1):
    p.block(s*8.719,0,10.278,1.672,20.189,1.652,'Pentelic marble')
    p.block(s*8.719,0,11.309,2.083,20.544,.448,'Chipped marble')
    p.block(0,9.483*s,5.294,16.503,1.131,8.971,'Naos')
    p.block(0,s*4.684,5.317,1.147,4.964,9.109,'Naos')
    for x in (-4.693,3.617):
        ionic(p,x,2.414*s,9.674,.533,'Pentelic marble')
p.block(0,0,9.711,1.647,18.519,1.297,'Pentelic marble')
p.block(0,0,10.806,4.697,20.674,.947,'Old marble')
temple(p,'Propylaia • central portico',-67.897,35.414)

# Salvaged marble pieces in the precinct, sorted by size.
p=city_parts()
for i in range(159):
    u=quarry.uniform(-59.232,30.721)
    v=quarry.uniform(17.787,27.918)
    if u< -36: v=quarry.uniform(-10.644,14.338)
    elif i%3: v=-quarry.uniform(17.123,20.111)
    if -55<u< -41 and v<10.923 or i%7==1: continue
    if i%6==0:
        p.vertical(u,v,0,quarry.uniform(.337,1.297),quarry.uniform(.557,.89),
                   quarry.choice(patina),n=8)
    else:
        p.block(u,v,.143,quarry.uniform(.628,1.611),quarry.uniform(.482,1.163),
                quarry.uniform(.326,.808),quarry.choice(patina))
temple(p,'Acropolis • marble fragments')

group('12  •  Odeon of Herodes Atticus')

plaza=.811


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



def amphitheatre(u,v,h):
    return *move(*odeon,slope,u,v),plaza+h


# Cavea, aisle, orchestra and two stone seating banks. The seating backs
# continue all the way around behind the triple arcade of the proscenium.
p=city_parts()
stage=.562
p.vertical(0,0,-.179,stage,1.622,'Pentelic marble',n=32)
p.block(0,-.716,stage-.117,12.116,1.443,.641,'Ashlar')
p.block(0,-.927,.069,12.281,1.912,.482,'Old mortar')
profile=[(1.522,-.041),(1.522,stage)]
r=1.522
for j in range(32):
    z=stage+(j+1)*.093
    profile.append((r,z))
    r+=.142 if j!=17 else .339
    profile.append((r,z))
profile.extend([(r+.163,z),(r+.163,-.061)])
ring_size=len(profile)
vs=[]
fs=[]
for j in range(37):
    a=j*pi/36
    offset=len(vs)
    vs.extend((r*cos(a),r*sin(a),h) for r,h in profile)
    if j:
        for i in range(ring_size-1):
            k=offset+i
            fs.append((k-ring_size,k-ring_size+1,k+1,k))
fs.extend((tuple(reversed(range(ring_size))),tuple(range(len(vs)-ring_size,len(vs)))))
p.add(vs,fs,'Chipped marble')
for j in range(9):
    a=(j+.5)*pi/9
    rail(p,1.573*cos(a),1.573*sin(a),stage+.061,
         r*cos(a),r*sin(a),z+.009,.073,'Cut limestone',4)
p.draw('Odeon • marble cavea',*odeon,plaza,slope)

for j in range(19):
    a=(j+.5)*pi/19
    x,d=amphitheatre((r+.086)*cos(a),(r+.086)*sin(a),0)[:2]
    p=city_parts()
    p.block(0,0,z*.5,1.204,.417,z+.214,'Acropolis wall')
    if j in (0,1,2,16,17,18):
        p.block(0,0,z+.248,1.187,.389,.317,'Ashlar')
    p.draw('Odeon • parapet',x,d,plaza,slope+a-pi/2)

p=city_parts()
for s in (-1,1):
    p.block(s*5.966,-.318,1.51,.412,2.641,3.173,'Poros')
    p.block(s*6.011,-1.178,1.719,.657,.626,3.611,'Ashlar')
    p.block(s*5.491,-1.017,1.727,.307,.388,3.578,'Acropolis wall')
    p.block(s*5.432,-1.132,1.416,1.061,.874,2.866,'Poros')
    for j in range(3):
        p.block(s*(5.017+.382*j),-1.068,3.437,.391,.817,
                1.527-j*.359,'Acropolis wall')
tiers=[-1,0,0,1,2,2,1,1,1,1,1,2,2,1,0,0,-1]
pitch=.637
for i,level in enumerate(tiers):
    u=(i-8)*pitch
    top=0
    for j in range(max(1,level+1)):
        base=[.071,1.483,2.942][j]
        top=[1.493,2.957,4.013][j]
        y=-1.497+j*.064
        limit=base+(.864 if j==0 else .842 if j==1 else .524)
        radius=.214 if j<2 else .196
        depth=.761-j*.097
        if j==0 and i%4==0:
            p.block(u,y+.368,(base+top)*.5,pitch+.005,.763,top-base,'Acropolis wall')
            continue
        for s in (-1,1):
            p.block(u+s*(pitch/2+radius)*.5,y+depth*.5,(base+limit)*.5,
                    pitch*.5-radius+.003,depth,limit-base+.028,'Poros')
        vault(p,u,y,limit,radius,radius,pitch+.003,top,depth,'Poros',7)
        if j>0 or i%3==0:
            archivolt(p,u,y-.022,limit,radius,radius,.049,.061,'Cut limestone',7)
        if j==0 and i%2==1:
            p.block(u,y+depth*.934,base+.514,pitch-.138,.24,1.119,'Old mortar')
    if level<0:
        p.block(u,-1.163,1.588,pitch,.677,.332,'Ashlar')
    if level==0 and i%2==0:
        p.block(u,-1.136,1.853,pitch,.661,.763,'Ashlar')
    for j in range(3):
        h=quarry.uniform(.067,.241)
        p.block(u+(j-1)*.208,-1.082,top+h*.5,.221,.525,h,'Ashlar')
p.draw('Odeon • stage arcade',*odeon,plaza,slope)

p=city_parts()
p.block(0,-2.481,-.104,13.215,3.55,.483,'Poros')
for j in range(3):
    p.block(0,-3.622-j*.179,.121-j*.059,11.732,.369,.093,'Chipped marble')
p.draw('Odeon • orchestra approach',*odeon,plaza,slope)

p=city_parts()
frieze(p,0,.863,[(-.18,14.716,12.379),(plaza-.027,14.137,11.866)],'Old mortar')
p.block(0,.863,plaza-.037,14.202,11.933,.074,'Cut limestone')
for j in range(10):
    p.block(0,-5.172-j*.188,plaza-j*.083-.068,9.712,.198,.121,'Chipped marble')
for s in (-1,1):
    p.block(s*4.927,-5.991,plaza*.552,.159,2.361,plaza*1.214,'Ashlar')
p.draw('Odeon • south terrace',*odeon,0,slope)

group('13  •  Attica')
# A long limestone ridge, and a lower, warmer spur fading into the basin.
# The dip at centre separates the ruined eastern cornice from the horizon.
def haze(tone,opacity):
    m=surface('Attic light '+tone,tone,.86)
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
for j,(d0,z0,m) in enumerate([(75.412,1.521,haze('576882',.612)),(67.471,1.116,haze('51596a',.469))]):
    jitter=[hills.uniform(-.051,.057) for i in range(961)]

    def ridge(i,k):
        x=(i-480)*.169
        d=d0+(k-11)*.483
        a=x+.174*(k-11)*cos(.367*x+.115*k)
        h=z0+.503*cos(.381*a+1.613*j)+.289*sin(.236*a+.734*j)
        h+=.273*sin(.727*a+j)+.143*cos(1.473*a+3.141*j)+jitter[i]*exp(-.261*(k-11)**2)
        h+=1.941*exp(-((x+18.113)/10.263)**2)+1.212*exp(-((x-26.611)/11.711)**2)
        h-=1.143*exp(-((x-2.123)/8.419)**2)
        h+=.726*noise(Vector((.392*a,.477*d,.862)))+.294*noise(Vector((.996*a,.598*d,6.748)))
        return xyz(x,d,h-.053*(k-11)**2)

    grid_mesh('Wooded ridge • Hymettus',960,15,ridge,m)

surface('Whitewash','fff6e7',.739,texture=('e5c9a7',(2.19,1.697,1.049),.028))
surface('Lemon stucco','ffe097',.761,texture=('ce9c61',(2.61,2.252,1.36),.032))
surface('Apricot','f7bc84',.71,texture=('d8855a',(1.49,2.669,1.514),.033))
surface('Blue stucco','add6dd',.768,texture=('6e939e',(2.374,1.553,.732),.034))
surface('Dusty pink','fab8a6',.711,texture=('c06f57',(1.736,1.862,.729),.038))
surface('Clay tile','c9683e',.717,texture=('8c3928',(6.72,4.18,4.959),.024))
surface('Sun tile','e97f49',.722,texture=('ad4223',(4.381,5.06,4.017),.031))
surface('Old tile','b55435',.761,texture=('793926',(4.71,5.941,5.07),.033))
town=Random(23871)
walls=['Whitewash']*6+['Lemon stucco','Apricot','Dusty pink','Blue stucco']
roofs=['Clay tile','Sun tile','Old tile','tile','Clay tile']
mist=District('Wooded ridge • Pagrati',441,.411)
farther=District('Far mansards • across the basin',443,.349)
distant=District('Athens • Ilisia',449,.298)
nearby=District('Athens • Koukaki',458,.144)
# The distant polykatoikies have pale horizontal balconies, projecting
# penthouse terraces and occasional small terracotta roofs.
for j,d in enumerate([60.271,57.912,55.413,52.641,49.733,46.533]):
    p=city_parts()
    x=-65
    while x<65:
        w=town.uniform(.624+.143*j,1.652+.216*j)
        L=town.uniform(1.481,2.127)
        v=d+town.uniform(-.184,.318)
        h=1.917+.237*j+town.uniform(-.415,.604)
        h+=.408*sin(x*.741+j)+.373*cos(x*.286-j)+.562*sin(x*.194)
        h-=1.38*exp(-((x-2.147)/8.781)**2)
        h=max(.403,h)
        X=x+w*.5
        m=town.choice(walls)
        p.block(X,v,h*.5-.27,w,L,h+.611,m)
        p.block(X+w*.097,v,h+.146,w*.613,L*.641,.343,town.choice(walls))
        for k in range(max(1,round(h/.513))):
            z=h-k*.513
            p.block(X,v-L*.5,z-.196,w*.726,.062,.209,town.choice(['smoke','cool','honey']))
            p.block(X,v-L*.5,z-.312,w*.926,.197,.057,'Whitewash')
        x+=w+town.uniform(.022,.207)
    mist.finish(p,0,0,0)


def roofs_on(a,b,d,w0,H,belt):
    x=a
    while x<b-w0*.781:
        w=min(b-x,w0*town.uniform(.793,1.217))
        L=w0*town.uniform(.694,.903)
        h=H*town.uniform(.743,1.294)
        style=town.choice(['hip','flat','hip','gable','flat'])
        belt.house(x+w*.5,d+town.uniform(-.267,.249),-.05,w,L,h,round(h/(w0*.281)),
                   town.choice(walls),'Whitewash' if style=='flat' else town.choice(roofs),
                   town.uniform(-.182,.281),style=style,rise=.179*w0,
                   bays=max(2,round(w/.823)),chimneys=0)
        x+=w+town.uniform(.312,.733)


for d,H,w in [(42.892,3.611,2.677),(39.296,3.386,3.013),(35.671,3.861,3.213),
              (31.818,3.69,3.312),(27.813,3.893,3.511)]:
    roofs_on(-61,59,d,w,H,farther if d>38 else distant)
for d,a,b,H in [(23.367,-8,13,3.723),(18.524,-16,16,4.257),(13.836,-21,17,4.189),
                (8.823,-23,18,4.613),(3.547,-24,16,4.3),(-2.122,-24,17,3.75),
                (-7.456,-25,16,4.344),(-13.232,-25,15,4.113),(-19.151,-24,15,4.777)]:
    roofs_on(-55,a,d,4.313,H,nearby)
    roofs_on(b,55,d,4.316,H,nearby)

group('14  •  The sacred olive and the southern grove')
wood=Random(85766)
greens=['173420','2a4625','385326','58672e','607236','6d8633','839449','adac61',
        '41614b','597448','899964','bdc37b','687935','4b6228']
crowns=Batch([foliage('Athenian leaf '+str(i),m) for i,m in enumerate(greens)])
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
    branches.tube(base,fork,r,'Bark',.629*r,n=6)
    shade=wood.choice([(2,9,10),(8,10,11),(1,4,6),(2,6,7),(0,4,10)])
    count=16 if detail else 10
    for j in range(count):
        t=j*2.399+wood.uniform(-.191,.197)
        f=(j+.5)/count
        k=spread*wood.uniform(.214,.333)*(1.144-.777*f*f)
        end=base+Vector((k*cos(t),k*sin(t),.511+.366*f))*h
        joint=fork.lerp(end,.531)-up*h*.077
        branches.tube(fork,joint,r*.372,'Bark',r*.249,n=5)
        branches.tube(joint,end,r*.251,'Bark',r*.093,n=4)
        rr=wood.uniform(.141,.216)*h
        spray(xyz(*end),rr*spread,.711*rr,shade,detail)


def cypress(x,d,z,h,spread=1):
    shade=wood.choice([(0,1,4),(0,2,4),(1,4,5),(0,1,8),(1,3,13)])
    r=wood.uniform(.066,.104)*h*spread
    branches.vertical(x,d,z-.127,z+.824*h,.214*r,'Bark',.071*r,n=5)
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


# The sacred olive is west of the Erechtheion. Narrow cypresses frame
# the corner of the plateau, preserving the temple's open silhouette.
olive(*site(-51.284,27.443,.013),1.512,1.144,True)
for x,d,h in [(-9.711,-4.244,1.848),(-9.03,-4.176,2.193),(-7.958,-3.615,1.284),
              (8.437,13.461,1.427),(9.359,14.887,1.946),(9.224,15.834,1.264)]:
    cypress(x,d,summit,h)
for x,d,h in [(-22.43,6.647,5.23),(-21.332,1.338,4.242),(-22.398,-4.225,5.664),
              (-20.041,-7.742,6.022),(-19.019,-9.151,4.963),(-18.461,-10.625,6.163),
              (-17.322,-11.617,5.014),(-13.182,-12.891,5.127),(-11.466,-14.321,4.486),
              (2.614,-11.083,4.414),(3.623,-10.913,3.306),(4.131,-9.928,5.623),
              (5.114,-8.72,4.009),(7.024,-6.004,5.413),(7.549,-5.451,3.86),
              (11.271,.984,4.616),(12.004,1.216,5.482),(12.845,3.424,4.061),
              (13.768,7.281,5.518),(14.324,7.613,3.846),(15.512,14.216,4.283)]:
    cypress(x,d,0,h)
for i,(x,d,u,v) in enumerate(course):
    if d>16 or i%2==1: continue
    # Scrub clings to the cracks, alternating with exposed shelves.
    if wood.random()<.753:
        t=wood.uniform(1.183,4.117)
        for j in range(4):
            X=x+u*t+wood.uniform(-.353,.395)
            D=d+v*t+wood.uniform(-.423,.389)
            h=shelf(X,D)
            spray(xyz(X,D,h+.071),wood.uniform(.296,.672),.514,(0,3,6),False)
    if not (-11.623<x<.332 and d<0) and i%4==0:
        x+=u*wood.uniform(5.112,6.407)
        d+=v*wood.uniform(5.147,6.289)
        olive(x,d,0,wood.uniform(1.887,3.425),1.154)
flush_grove()

group('15  •  The viewpoint')
surface('Aegean','1462b2',.692,texture=('154789',(2,3,1),.014))
surface('Linen','f6f1df',.714,texture=('e8dfd7',(2,1,3),.014))
surface('Brass','d8933e',.412,.578,('8e5633',(4,2,3),.013))
surface('Dark iron','343745',.461,.633,('1d1d2a',(4,4,3),.016))
surface('Warm lantern','ffdda3',.281,.118,glow=4.978)
flag=(10.532,15.721,summit+2.703)
p=city_parts()
p.vertical(0,0,-2.718,.071,.027,'Linen',.018,n=7)
p.vertical(0,0,.043,.154,.042,'Brass',.017,n=6)
p.vertical(0,0,-2.737,-2.364,.142,'Poros',n=8)
p.draw('Acropolis • flagstaff',*flag)
p=city_parts()
# Nine stripes and a cross in a square canton. Vertices start on the
# pole so the hoist stays fixed as the free edge catches the wind.
for i in range(27):
    for j in range(18):
        def flag_corner(a,b):
            u,v=a/27,b/18
            bend=sin(8.324*u+.667*v)+.226*sin(15.224*u-1.121*v)
            return u*1.327,.132*u*bend,-(v*.885+u*(.087+.064*bend))
        white=(i//2==2 or j//2==2) if i<10 and j<10 else j//2%2
        p.add([flag_corner(i+u,j+v) for u,v in [(0,0),(0,1),(1,1),(1,0)]],
              [(0,1,2,3)],'Linen' if white else 'Aegean')
p.draw('Acropolis • flag',*flag,.078)['breeze']=1.

palette=['304173','524b46','bc5446','ecad31','726856','fff0d3','d8534e','5486af']
walk=[(*site(u,v,.062),n) for u,v,n in [(-38.341,-12.911,2),(-42.78,1.535,1),
      (-38.7,8.313,3),(-18.529,-18.682,1),(11.524,-18.693,2),(33.415,-18.821,3),
      (-53.711,16.358,3),(-51.147,-10.314,1),(-70.717,2.191,2),(-62.135,-6.751,3)]]
strollers('Visitors • upper terrace',7822,walk,palette,.379)
walk=[(*amphitheatre(x,y,.148),n) for x,y,n in [(-4.432,-2.488,2),(-1.811,-3.132,1),
      (.159,-2.772,2),(2.131,-2.623,2),(5.13,-3.182,3)]]
strollers('Visitors • Odeon',7828,walk,palette,.372)


def flood(label,p,power,size,tint,target=None):
    light=lamp(label,p,power,size,tint,target)
    for frame,phase in moments:
        if phase in ('night','dusk'):
            gain=1.793 if phase=='night' else 1.311
            key(light.data,'energy',power*gain*lighting[phase][-1],frame)


# Flush light grazes the fluting. The softer reflection from the pale
# precinct reaches inside the shadowed western colonnade at sunset.
for u,v,z,X,Y,Z,w,tint in [
        (-41.388,-12,2,-34,-9,8,16,'ffc183'),(-42.118,1.021,2,-34,0,8,23,'ffce87'),
        (-41.178,11.22,2,-34,10,8,18,'ffd692'),(-25,-20,2,-24,-14,7,15,'ffbe78'),
        (-7,-21,2,1,-8,7,19,'ffba79'),(23,-21,2,23,-14,8,21,'ffce83'),
        (-42,11,3,-36,21,5,13,'ffbe83'),(-75,17,3,-67,24,7,18,'ffd18b')]:
    flood('Acropolis • night flood',xyz(*site(u,v,z)),w,1.166,tint,xyz(*site(X,Y,Z)))
for x,d,z,X,D,Z,w,tint in [
        (-15.78,-7.641,9.692,-12.977,-2.117,9.727,63,'ffd59f'),
        (-6.274,-2.623,12.892,-2.387,1.631,10.336,102,'ffe1ae'),
        (2.731,-5.72,11.628,-1.966,2.811,10.112,62,'ffcf89'),
        (-9.413,-3.441,12.837,-12.131,-1.5,9.411,31,'ffce92'),
        (-1.393,2.349,15.529,1.342,8.135,9.731,81,'f8e5ca'),
        (2.171,14.111,9.753,2.569,11.31,10.445,24,'ffddae'),
        (8.311,3.243,11.971,4.557,6.819,10.274,79,'ffd593'),
        (10.333,7.613,13.414,9.211,14.879,10.147,41,'ffda98')]:
    flood('Acropolis • marble wash',xyz(x,d,z),w,2.693,tint,xyz(X,D,Z))
for i in [0,2,4,5,6,7,8,9,10]:
    x,d=flank(i,.44,3.637)
    X,D=flank(i,.53,0)
    flood('Acropolis • southern curtain',xyz(x,d,5.7),32,2.616,'ffbd7a',xyz(X,D,7.421))
for u in [-5,-3.121,-.83,1.71,4.117]:
    flood('Odeon arcade',xyz(*amphitheatre(u,-3.412,.319)),16,1.164,
         'ffbb68',xyz(*amphitheatre(u,-1.363,2.361)))
    flood('Odeon • ground uplight',xyz(*amphitheatre(u,.118,1.494)),11,.408,'ff9b44')

for u in (-4.816,-.641,3.816):
    flood('Odeon • façade wash',xyz(*amphitheatre(u,-4.116,4.037)),26,2.137,
          'ffd492',xyz(*amphitheatre(u,-1.268,2.513)))

group('16  •  The old quarter')
surface('Pistachio shutters','3d8066',.617,texture=('154337',(7,.743,7),.027))
surface('Blue shutters','23668a',.598,texture=('143955',(8,.841,7),.026))
surface('Deep green','274b4b',.563,texture=('102929',(8,1.169,8),.023))
surface('Ochre shutters','b96f42',.604,texture=('794230',(8,.861,7),.021))
surface('Café oak','895436',.717,texture=('613423',(9,6,.652),.017))
surface('Umber','684432',.679,texture=('43281b',(8,1.112,5),.024))
surface('Plaster','f9e3bd',.692,texture=('ccae83',(2.52,2.18,3.693),.013))
surface('Red clay','ca5d35',.732,texture=('94391f',(6.69,4.19,2.831),.021))
surface('Dark glass','293142',.381,.167,('1e2232',(3,2,.495),.004))
surface('Taverna window','ffd694',.298,.11,('b16430',(2,.713,1.7),.003),glow=1.281)
surface('Madder','ac3a35',.764,texture=('852320',(8,1,5),.013))
surface('Aubergine','694660',.741,texture=('4b263e',(7,3,5),.014))
surface('Canary','fdc346',.751,texture=('e59e33',(6,3,4),.012))

shutters=['Deep green','Pistachio shutters','Pistachio shutters','Blue shutters',
          'Blue shutters','Ochre shutters','Deep green']
glass=['Dark glass','smoke','amber','Dark glass','curtain','honey','cool','Dark glass']
lane=Random(72183)


def street(d):
    return .487+2.723*sin(.0911*(d+12))+.628*sin(.184*d+.732)


def corner(d):
    return -atan2(street(d+1)-street(d-1),2.)


def facade(p,w,h,n,levels,wooden,detail,door,balcony):
    pitch=w/n
    H=h/levels
    for j in range(levels):
        for i in range(n):
            x=(i-(n-1)*.5)*pitch
            is_door=j==0 and i==n//2 and door
            french=balcony and j==1 and i in (n//2,n//2-1)
            sill=.013 if is_door or french else H*.219
            y=sill+H*j
            W=min(pitch*.449,H*.391)*(1.147 if is_door else 1)
            height=H*.821-sill
            p.block(x,-.012,y+height*.5,W+.084,.064,height+.092,'Plaster')
            m=lane.choice(glass) if not is_door else wooden
            pane(p,x,-.049,y,W,height,m)
            if detail:
                p.block(x,-.068,y+height+.063,W+.193,.132,.079,'Whitewash')
                p.block(x,-.066,y-.032,W+.166,.148,.074,'Plaster')
                p.block(x,-.062,y+.5*height,.033,.042,height,'Plaster')
                p.block(x,-.058,y+.687*height,W,.04,.034,'Plaster')
            if is_door:
                pane(p,x,-.072,y+height*.641,W*.742,height*.262,'Taverna window')
                continue
            if pitch>1.837*W and h>1.44:
                for s in (-1,1):
                    u=x+W*.741*s
                    p.block(u,-.053,y+height*.515,W*.397,.059,height*1.038,wooden)
                    if detail:
                        for k in (.148,.825):
                            p.block(u,-.086,y+k*height,W*.367,.026,.031,wooden)
    if balcony:
        x=-pitch*.5 if n%2 else 0
        z=H
        w2=pitch*1.778
        p.block(x,-.314,z-.065,w2,.666,.119,'Plaster')
        for s in (-1,1):
            X=x+s*(w2*.5-.04)
            rail(p,X,0,z+.449,X,-.596,z+.449,.021,'Dark iron')
            rail(p,X,-.081,z-.453,X,-.49,z-.072,.037,'Dark iron',4)
        for j in range(14):
            u=x+(w2-.08)*(j/13-.5)
            p.vertical(u,-.586,z-.017,z+.439,.016,'Dark iron',n=4)
        for k in (.078,.438):
            p.block(x,-.591,z+k,w2,.043,.043,'Dark iron')


def tiles(p,w,L,h,r,m,detail):
    # Shallow pantiles. A roll of clay along each hip and a broken
    # cadence of pan ridges keep the terracotta roofs distinct.
    a=w*.5+.132
    b=L*.5+.132
    c=max(.117,a-.818*b)
    p.add([(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h),(-c,0,h+r),(c,0,h+r)],
          [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],m)
    p.block(0,0,h-.049,2*a,2*b,.113,'Red clay')
    for s in (-1,1):
        for j in (-1,1):
            rail(p,s*a,j*b,h,s*c,0,h+r,.058,'Sun tile',6)
    rail(p,-c,0,h+r,c,0,h+r,.067,'Sun tile',6)
    if not detail: return
    for i in range(round(a*9)):
        x=(i+.5)*2*a/round(a*9)-a
        t=min(1,(a-abs(x))/(a-c))
        rail(p,x,-b,h+.016,x,b*(t-1),h+r*t+.012,.021,
             lane.choice([m,m,'Red clay','Sun tile']),4)
    for s in (-1,1):
        for i in range(round(b*7)):
            y=(i+.5)*2*b/round(b*7)-b
            t=1-abs(y)/b
            rail(p,s*a,y,h+.014,s*(a-(a-c)*t),y,h+r*t+.014,.023,m,4)


def villa(x,d,w,L,h,a,paint=None,detail=False,levels=2,balcony=False):
    m=paint or lane.choice(walls)
    wood=lane.choice(shutters)
    r=lane.uniform(.114,.203)*L
    z=grade(d)+.082
    p=city_parts()
    p.block(0,0,h*.5-.177,w,L,h+.354,m)
    for k,extra,t in [(0,.082,.136),(h-.141,.098,.071),(h-.057,.143,.086)]:
        p.block(0,0,k,w+extra,L+extra,t,'Plaster')
    if detail and levels>1:
        p.block(0,0,h/levels,w+.071,L+.071,.067,'Whitewash')
    tiles(p,w,L,h,r,lane.choice(roofs),detail)
    if detail or lane.random()<.433:
        u=w*lane.choice([-.302,.323])
        v=L*.106
        p.block(u,v,h+.533*r,.266,.309,1.711*r,'Plaster')
        p.block(u,v,h+1.341*r,.314,.346,.092,'Red clay')
        p.vertical(u,v,h+1.353*r,h+1.601*r,.096,'Red clay',n=7)
    p.draw('Plaka • tiled house',x,d,z,a)
    for side in [0,1 if sin(a)<0 else -1]:
        w1,L1=(w,L) if side==0 else (L,w)
        t=a+side*pi*.5
        X,D=move(x,d,t,0,-L1*.5)
        p=city_parts()
        facade(p,w1,h,max(2,round(w1/1.491)),levels,wood,detail and side==0,
               side==0,balcony and side==0)
        p.draw('Plaka • shutters and balconies',X,D,z,t)
    return z+h

# A lane that winds down the hill between the roof ridges. The narrow
# stone steps stop for landings at each of the small cross streets.
def roadway(i,j):
    d=-141+j*.4
    u=(i/12-1)*(6.774+.559*cos(.48*d))
    return xyz(street(d)+u,d,grade(d)+.044)


grid_mesh('Road bed',24,300,roadway,'Traditional cobbles')
for i in range(61):
    d=-23.841-i*1.812
    a=corner(d)
    x=street(d)
    Z=grade(d)+.091
    p=city_parts()
    p.block(0,0,.009,3.017,1.883,.09,'Plaster')
    for s in (-1,1):
        p.block(s*1.537,0,.04,.153,1.916,.121,'Cut limestone')
    for j in range(3):
        p.block(0,(1-j)*.586,.032-j*.021,2.941,.59,.139,'Traditional cobbles')
    p.draw('Plaka • stairway',x,d,Z,a)

for x,d,w,L,h,a,m in [
        (5.417,-14.426,4.726,3.432,3.277,-.376,'Lemon stucco'),
        (7.481,-19.622,4.112,3.643,3.969,.296,'Whitewash'),
        (12.463,-20.174,4.187,3.343,3.128,.179,'Apricot'),
        (3.744,-23.778,4.428,3.691,2.881,.176,'Whitewash'),
        (10.463,-24.946,4.862,3.472,3.546,-.163,'Lemon stucco'),
        (-17.047,-18.252,4.993,4.115,3.183,-.184,'Whitewash'),
        (-20.627,-23.103,4.314,3.391,3.783,.271,'Dusty pink'),
        (-13.916,-23.403,4.403,3.478,3.426,-.203,'Lemon stucco')]:
    villa(x,d,w,L,h,a,m,True,balcony=True)

# Irregular pairs of villas flank the central walk. A lower storey
# opens towards the restaurant terraces in the bends of the staircase.
blocks=District('Plaka • neighbouring blocks',781,.052)
rows=[-30.861-i*7.396 for i in range(14)]
frontages=[]
for j,d in enumerate(rows):
    for s in (-1,1):
        entry=d+lane.uniform(-.639,.716)
        a=corner(entry)
        w=lane.uniform(4.579,6.078)
        L=lane.uniform(3.937,5.151)
        X=street(entry)
        edge=lane.uniform(4.295,5.019) if (j+s)%4 else lane.uniform(5.861,6.615)
        x=X+s*(edge+w*.5)
        h=lane.uniform(2.767,4.117)
        if j%4==0 and s==-1:
            h=lane.uniform(1.817,2.153)
        t=a+lane.uniform(-.111,.122)
        frontages.append((x,entry,w,L,h,t,s))
        villa(x,entry,w,L,h,t,detail=True,levels=1 if h<2.21 else 2,
              balcony=h>2.21 and lane.random()<.679)
        if (j+s)%3==0:
            cypress(x+s*w*.672,entry+.831,grade(entry),lane.uniform(3.761,5.643))
        else:
            olive(x+s*w*.641,entry+1.201,grade(entry),lane.uniform(3.641,4.672),1.106)
        end=x+s*(w*.5+1.744)
        width=44+d*.114
        i=0
        while abs(end)<width-2.719:
            W=lane.uniform(4.461,6.349)
            depth=lane.uniform(3.182,4.429)
            e=d+lane.uniform(-.617,.84)
            X=end+s*W*.5
            h1=lane.uniform(2.481,5.294)
            rot=lane.uniform(-.296,.314)
            if i==0 and abs(X)<17.841:
                villa(X,e,W,depth,h1,rot,detail=j%4==2,balcony=j%3==1)
            else:
                blocks.house(X,e,grade(e)-.215,W,depth,h1,round(h1/1.583),
                             lane.choice(walls),lane.choice(roofs),rot,
                             style='hip',bays=round(W/1.473),rise=depth*.168,
                             chimneys=1 if lane.random()<.561 else 0)
            if i%2==0:
                olive(X,e-3.188,grade(e-3.188),lane.uniform(2.693,4.821),1.121)
            elif lane.random()<.388:
                cypress(X+W*.36,e-3.051,grade(e-3.051),lane.uniform(4.199,6.846))
            end+=s*(W+lane.uniform(.733,2.077))
            i+=1
    if j%4==3:
        flush_grove()
flush_grove()

group('17  •  A chapel in the old quarter')
limestone('Athenian brick','c28762','8a573d',.19,.091)
limestone('Cloisonné','ead2a5','bc8d67',.317,.147)
chapel=(10.587,-11.163)
chapel_turn=radians(-17.63)
p=city_parts()
p.block(0,0,.967,4.137,4.723,2.026,'Cloisonné')
p.block(0,0,1.89,4.312,4.932,.188,'Athenian brick')
tiles(p,4.186,4.786,2.042,.611,'Clay tile',True)
for a in (0,pi/2,pi,-pi/2):
    q=city_parts()
    L=2.836 if a in (0,pi) else 2.363
    q.block(0,-L*.447,2.116,1.867,L*1.12,1.146,'Cloisonné')
    for k in range(2):
        x=(k-.5)*.861
        for j in range(7):
            t=j/6
            u=(k*2-1)*(.951*t)
            z=2.969+.481*sqrt(1-.867*t*t)
            if j:
                q.add([(v,y,h) for v,h,y in [(X,Z,-L-.046),(u,z,-L-.046),(u,z,.063),(X,Z,.063)]],
                      [(0,1,2,3) if k else (0,3,2,1)],'Sun tile')
                rail(q,X,-L-.046,Z,u,-L-.046,z,.052,'Old tile',6)
            X,Z=u,z
        rail(q,x,-L-.113,2.309,x,-L-.148,2.841,.063,'Poros')
    q.block(0,-L-.041,2.402,1.988,.171,.138,'Athenian brick')
    polygon(q,[(-.947,2.281),(.947,2.281),(.947,3.151),(.519,3.327),
               (0,3.424),(-.519,3.327),(-.947,3.151)],-L,.264,'Cloisonné')
    for j in (-1,0,1):
        v=.364*j
        arch(q,v,-L-.029,2.519,.233,.647-abs(j)*.157,.117,'Dark glass',5)
        archivolt(q,v,-L-.061,3.049-abs(j)*.157,.117,.117,.057,.081,'Athenian brick',6)
    q.draw('Plaka • vaulted nave',*chapel,0,chapel_turn+a)
p.vertical(0,0,2.484,3.722,1.136,'Cloisonné',n=8)
p.vertical(0,0,3.219,3.385,1.217,'Athenian brick',n=8)
p.vertical(0,0,3.333,4.532,.914,'Cloisonné',n=8)
p.vertical(0,0,4.441,4.663,.981,'Athenian brick',n=8)
for j in range(8):
    a=(j+.5)*pi/4
    t=chapel_turn+a
    X,D=move(*chapel,t,0,-.856)
    q=city_parts()
    arch(q,0,-.031,3.649,.297,.659,.149,'Dark glass',7)
    archivolt(q,0,-.037,4.159,.149,.149,.081,.068,'Athenian brick',7)
    q.block(0,-.071,3.97,.041,.053,.671,'Plaster')
    q.vertical(.347,-.018,3.422,4.551,.064,'Poros',n=6)
    q.draw('Plaka • lantern lights',X,D,0,t)
lathe(p,0,0,[(4.633,1.047),(4.862,.971),(5.053,.823),(5.234,.592),
             (5.334,.344),(5.379,.072)],'Clay tile',16)
for j in range(8):
    a=j*pi/4
    for (r,u),(R,U) in [((1.061,4.616),(.857,5.06)),((.857,5.06),(.537,5.296)),
                         ((.537,5.296),(.039,5.412))]:
        rail(p,r*cos(a),r*sin(a),u,R*cos(a),R*sin(a),U,.033,'Sun tile',5)
p.vertical(0,0,5.346,5.988,.027,'Brass',n=6)
p.block(0,0,5.774,.398,.043,.052,'Brass')
p.block(0,-2.641,1.022,1.887,.561,2.262,'Cloisonné')
arch(p,0,-2.933,.014,.861,1.719,.433,'Umber',7)
archivolt(p,0,-2.974,1.283,.44,.44,.142,.117,'Athenian brick',8)
for s in (-1,1):
    p.block(s*.509,-2.938,.671,.119,.172,1.34,'Athenian brick')
    arch(p,s*1.443,-2.387,.739,.35,.716,.175,'Taverna window')
    for j in (-1,1):
        p.vertical(s*1.796,j*2.116,0,2.013,.325,'Cloisonné',n=8)
p.draw('Plaka • tiled chapel',*chapel,0,chapel_turn)
lamp('Plaka • chapel door',xyz(9.493,-15.836,.826),16,1.931,'ffbc67',xyz(10,-12,1.371))
lamp('Plaka • tiled dome',xyz(8.638,-13.842,5.991),27,1.673,'ffd29e',xyz(*chapel,4.371))

group('18  •  Orchards and thyme')
# The exposed marble is broken into scarps. Anchor each chip, cypress
# and clump of thyme to the uppermost face of the weathered limestone.
p=city_parts()
for i,(x,d,u,v) in enumerate(course):
    if d>17.716 or x< -19.138: continue
    t=quarry.uniform(.683,4.717)
    X=x+t*u
    D=d+t*v
    H=shelf(X,D)
    if H<.617: continue
    a=atan2(-u,v)
    if i%3==0:
        for j in range(4):
            U=X+quarry.uniform(-.499,.521)
            V=D+quarry.uniform(-.426,.518)
            w=quarry.uniform(.151,.617)
            ledge(p,U,V,shelf(U,V)-.084,w,w*.731,w*.987,a,quarry.choice([
                'Schist','Strata','Strata','Acropolis breccia']))
    if i%7==1:
        cypress(X,D,H-.083,wood.uniform(1.346,2.478))
    for j in range(4):
        a=j*2.393
        U=X+.276*cos(a)
        V=D+.331*sin(a)
        h=shelf(U,V)
        if h>.39:
            tuft(xyz(U,V,h-.019),wood.uniform(.172,.471),.234,16,j==2)
p.draw('Acropolis • limestone fragments',0,0,0)
flush_grove()

# Broken lines of trees on both sides of the outcrop. A few older ones
# stand above the eaves, while lower olives shade the stairs.
for j,(a,b,d) in enumerate([(-46,44,25.616),(-43,43,20.871),(-44,44,16.28),
                           (-43,44,10.937),(-42,44,5.813),(-43,44,.644),
                           (-43,44,-4.631),(-42,44,-10.248),(-42,44,-15.941),
                           (-41,42,-21.942),(-41,42,-26.764)]):
    x=a+wood.uniform(0,2.431)
    while x<b:
        if abs(x)>23 or d>18 or x>17 and d>1 or d< -25 and abs(x)>14:
            D=d+wood.uniform(-.455,.347)
            if wood.random()<.327:
                cypress(x,D,grade(D),wood.uniform(4.183,6.944))
            else:
                olive(x,D,grade(D),wood.uniform(3.519,5.821),wood.uniform(.746,1.239))
        x+=wood.uniform(2.215,5.413)
    if j%3==2:
        flush_grove()
for x,d,h in [(14.226,-3.367,3.979),(14.114,-8.631,4.163),(13.872,-11.74,4.581),
              (8.373,-6.941,3.319),(7.416,-9.93,3.349),(7.631,-12.227,3.171),
              (-14.237,-15.136,4.137),(-12.847,-18.615,3.413),(-15.637,-21.631,3.361),
              (-11.844,-25.831,3.292),(-19.984,-13.176,4.691),(-20.631,-18.321,4.241),
              (2.545,-16.712,2.831),(4.641,-19.146,3.23),(1.439,-21.771,3.119),
              (-8.716,-27.423,2.116),(-4.779,-27.344,2.384),(8.894,-27.733,3.751)]:
    olive(x,d,grade(d),h,1.111,True)
for x,d,h in [(-16.661,-15.814,4.923),(-12.831,-16.292,5.066),
              (-12.731,-20.663,5.84),(-11.831,-22.641,4.494),
              (-9.967,-26.632,3.721),(-7.574,-26.486,2.653),
              (14.671,-12.812,4.467),(13.884,-16.616,4.311),
              (6.733,-10.931,5.019),(1.372,-17.314,3.669)]:
    cypress(x,d,grade(d),h)
flush_grove()

group('19  •  Bougainvillea')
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


def trellis(x,d,z,a,w,h,tone):
    p=city_parts()
    for s in (-1,1):
        p.vertical(s*w*.5,0,-.071,h,.039,'Umber',.021,n=5)
        for j in range(5):
            u=s*(w*.5-.161*sin(.719*j*pi))
            v=.063*cos(.642*j*pi)
            if j:
                rail(p,X,D,Z,u,v,j*h*.25,.057,'Umber')
            X,D,Z=u,v,j*h*.25
            cluster(*move(x,d,a,u,v),z+Z,.276 if j==0 else .421,tone if j>=2 else None)
    rail(p,-w*.5,0,h,w*.5,0,h,.058,'Umber')
    for j in range(round(5*w)):
        t=vine.random()
        u=w*(t-.5)
        k=vine.uniform(-.257,.291)
        drop=vine.uniform(-.23,.259)-.467*(.5+.5*sin(3.611*u))**3
        cluster(*move(x,d,a,u,k),z+h+drop,vine.uniform(.264,.573),tone)
    p.draw('Plaka • climbing vine',x,d,z,a)


def planter(x,d,z,r,tone):
    p=city_parts()
    lathe(p,0,0,[(0,r*.586),(1.021*r,r*.837),(1.066*r,r),(1.241*r,r),
                 (1.241*r,r*.777),(1.063*r,r*.666)],'Red clay',7)
    p.vertical(0,0,r,1.069*r,r*.711,'Umber',n=7)
    p.draw('Plaka • terracotta',x,d,z)
    for j in range(5):
        t=j*2.399
        cluster(x+r*.679*cos(t),d+r*.679*sin(t),z+r*1.512,.981*r,tone)


for x,d,z,t,w,h,m in [
        (3.695,-15.826,.028,-.376,2.219,3.188,3),
        (6.524,-21.662,.017,.296,3.126,3.719,0),
        (2.624,-26.102,-.031,.176,2.361,2.471,3),
        (13.247,-22.163,.016,.179,1.717,2.663,6),
        (-14.394,-25.076,-.068,-.203,3.141,2.776,0),
        (-11.318,-24.386,.043,.484,1.313,2.084,9),
        (-15.612,-20.712,.042,-.184,2.221,3.129,3)]:
    trellis(x,d,z,t,w,h,m)
for i,(x,d,w,L,h,t,s) in enumerate(frontages):
    if i%5 in (2,4): continue
    u=w*.252*-s
    X,D=move(x,d,t,u,-L*.5-.327)
    trellis(X,D,grade(D)+.054,t,w*.518,h*vine.uniform(.816,1.079),vine.choice([0,0,3,3,6,9]))

group('20  •  Tables on the steps')
bistro=Random(25162)


def cafe_table(p,x,y,paint,detail):
    p.vertical(x,y,0,.317,.036,'Dark iron',n=5)
    p.vertical(x,y,.299,.342,.251,'Linen',n=9)
    p.vertical(x,y,.327,.479,.043,'Blue shutters',.024,n=5)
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
    p.vertical(x,y,z+.018,z+.111,.039,'Brass',.027,n=5)
    for j in range(12):
        a=j*pi/6
        b=(j+1)*pi/6
        u,v=r*cos(a),r*sin(a)
        U,V=r*cos(b),r*sin(b)
        p.add([(x,y,z+.084),(x+u,y+v,z-.211),(x+U,y+V,z-.211),
               (x+U,y+V,z-.297),(x+u,y+v,z-.297)],
              [(0,1,2),(1,4,3,2)],m if j%2 else 'Linen')


def terrace(d,s,level,layout):
    a=corner(d)
    X=street(d)
    x=X+s*2.883
    z=grade(d)+.177
    p=city_parts()
    p.block(0,0,-.181,2.229,4.922,.361,'Old mortar')
    p.block(0,0,-.031,2.271,4.973,.087,'Plaster')
    paint=bistro.choice(('Blue shutters','Deep green','Pistachio shutters','Madder'))
    for j in (-1,0,1):
        cafe_table(p,.04,j*1.417,paint,d< -55)
    if layout==0:
        for t in (-1,1):
            umbrella(p,0,t*1.109,1.302,1.026,bistro.choice(('Linen','Canary','Madder')))
    elif layout==1:
        for t in (-1,1):
            for j in (-1,1):
                p.block(.948*j,2.042*t,.757,.076,.079,1.587,paint)
            p.block(.951*t,0,1.506,.124,4.371,.131,paint)
        for j in range(9):
            v=(j-4)*.543
            p.block(0,v,1.597,2.263,.087,.111,'Café oak')
            for k in range(6):
                u=bistro.uniform(-1.037,1.116)
                Y=v+bistro.uniform(-.151,.126)
                cluster(*move(x,d,a,u,Y),z+bistro.uniform(1.521,1.881),
                        bistro.uniform(.229,.469),None if k%2 else level)
        for j in range(4):
            t=(j-1.5)*1.211
            cluster(*move(x,d,a,-s*.961,t),z+1.535,.417,level)
        p.block(0,0,1.248,.117,.125,.219,'Warm lantern')
        p.vertical(0,0,1.346,1.521,.014,'Dark iron',n=4)
    p.draw('Plaka • taverna',x,d,z,a)
    lamp('Taverna • lantern',xyz(x,d,z+1.142),10,.643,'ffc177')
    for k in (-1,1):
        u,v=move(x,d,a,-s*.877,k*2.224)
        planter(u,v,z+.011,.231,level)


for d,s,tone,layout in [
        (-30.646,-1,3,2),(-37.88,1,6,0),(-45.177,-1,0,1),(-47.456,1,3,2),
        (-54.171,1,3,1),(-60.373,-1,6,0),(-67.125,1,9,2),(-74.626,-1,0,1),
        (-82.247,1,3,1),(-89.926,-1,6,2),(-96.647,1,0,1),(-100.417,-1,3,0),
        (-106.327,1,9,1),(-113.123,-1,0,1),(-119.367,1,3,2)]:
    terrace(d,s,tone,layout)

for j,(x,d,w,L,h,t,s) in enumerate(frontages):
    D=d+3.431
    X=street(D)+s*bistro.uniform(3.091,4.611)
    if j%7==0 or j%5==0:
        cypress(X,D,grade(D),bistro.uniform(3.061,4.077))
    elif j%4!=1:
        olive(X,D,grade(D),bistro.uniform(2.491,3.589),.966,True)
    tone=bistro.choice([0,3,3,6,9])
    u=street(d)+s*bistro.uniform(2.188,3.115)
    if j not in [0,3,4,5,7,8,11,12,15,16,18,19,21,22,25]:
        planter(u,d,grade(d)+.047,.272,tone)
flush_grove()

petals.flush('Olive crowns • Plaka vines')['breeze']=.258
blossoms.flush('Trailing flowers')

group('21  •  The evening walk')
people=[]
for i in range(28):
    d=bistro.uniform(-115,-25)
    x=street(d)+bistro.uniform(-1.196,1.197)
    u=grade(d)+.171
    people.append((x,d,u,bistro.choice([1,2,2,3])))
strollers('Plaka • evening walk',6682,people,palette,.563)


def lantern(x,d,h=1.738):
    p=city_parts()
    lathe(p,0,0,[(-.081,.061),(.146*h,.057),(.176*h,.028),(.782*h,.021),
                 (.811*h,.067)],'Dark iron',6)
    p.vertical(0,0,h*.791,h*.924,.074,'Warm lantern',.137,n=6)
    p.vertical(0,0,h*.917,h*.981,.153,'Dark iron',.031,n=6)
    p.vertical(0,0,h*.976,h*1.021,.023,'Brass',.017,n=5)
    p.draw('Plaka • lantern',x,d,grade(d)+.054)
    lamp('Evening walk',xyz(x,d,grade(d)+h*.881),11,.179,'ffc773')


for i in range(14):
    d=-26.604-i*7.396
    x=street(d)
    if i%5==0:
        lantern(x+1.811,d)
        lantern(x-1.791,d)
    else:
        lantern(x+(-1)**i*1.739,d)
for x,d in [(13.715,-17.147),(-11.148,-24.218),(1.193,-24.414),(-13.127,-21.411),
            (-17.771,-14.117),(7.447,-17.139),(12.771,-26.634),(-2.716,-24.61)]:
    lantern(x,d,1.484)

for i,(x,d,w,L,h,t,s) in enumerate(frontages):
    if i%3==0: continue
    lamp('Plaka • house light',xyz(x-s*w*.311,d-L*.5-.81,grade(d)+1.039),7,.453,'ffbd6b')
for x,d,h in [(-11.789,-15.44,3.71),(1.91,-13.44,4.389),(5.416,-6.831,4.381),
                (-14.341,-16.141,5.212),(10.62,-16.742,5.639)]:
    lamp('Plaka • street wash',xyz(x,d-3,h),19,2.189,'ffca85',xyz(x,d,h*.516))

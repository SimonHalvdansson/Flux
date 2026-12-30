"""Bologna • le Due Torri, San Petronio and the hills of San Luca.

The camera hangs over Via Zamboni, north-east of the towers, and looks south-west (bearing 232°).
The Garisenda therefore stands on the right of the Asinelli. San Petronio and Piazza Maggiore lie
beyond them, then the colli with San Michele, Villa Aldini and San Luca, then the Apennines.
Survey dimensions around Piazza di Porta Ravegnana are in metres, x east and y north.
The roofscape and hills beyond are compressed into the miniature.
"""
from math import atan2, hypot, radians
from random import Random
from city_districts import District
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from hillside import aim_camera, foliage, key, lighting, moments

incline=9.413
distance=248.33
eye=xyz(0,-distance*cos(radians(incline)),6.53+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=480)
import backdrop as bd

piazza=(-1.5,4.9)
axis=radians(232)       # the bearing of the view
scale=.145
level=.317


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def site(x,y,z=0):
    return *move(*piazza,axis,x*scale,y*scale),level+z*scale


def draw(p,label,x=0,y=0,z=0,a=0):
    ob=p.draw(label,*site(x,y,z),axis+a)
    ob.scale=(scale,)*3
    return ob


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
surface('Tile ridge','e68243',.716,texture=('b75024',(1.817,.973,2.357),.018))
surface('Barrel tiles','bc5031',.697,texture=('853625',(.743,.323,.214),.017))
surface('Old tiles','cb734c',.741,texture=('954529',(.674,.267,.451),.018))
surface('Peach','ffbb81',.697,texture=('cb6d47',(.172,.133,.138),.019))
surface('Arcade','f2986c',.731,texture=('b24c31',(.237,.221,.149),.016))
surface('Oxide','cf633f',.763,texture=('96322b',(.217,.341,.216),.019))
surface('Albicocca','ffd283',.718,texture=('d88a3a',(.091,.207,.182),.019))
surface('Crema','ffe2b7',.731,texture=('d5956c',(.374,.339,.173),.017))
surface('Rose','eb8e6a',.747,texture=('b33f31',(.307,.117,.244),.018))
surface('Rust','db7042',.759,texture=('963b25',(.422,.494,.227),.022))
bond('Asinelli','de8651','974526',.608,.248,False)
bond('Garisenda','c66b44','823a24',.646,.239,False)
bond('Terracotta','e79459','9c4c2a',.554,.234,False)
bond('Rosso','c6623e','84311f',.577,.212,False)
bond('Selenite','ebcaa1','9b7f65',1.433,.742)
bond('Piazza','d1b7a0','927461',1.16,.557)
bond('Lastricato','a1938f','645b5f',.774,.468)


group('09  •  Le Due Torri')
# Each course follows a measured cross section. The scaffold sockets,
# embrasures and corbels are tied to the sloping outer faces as well.
corners=[(-1,-1),(1,-1),(1,1),(-1,1)]


def shaft(tall):
    sockets=Random(9527 if tall else 5905)
    name='Asinelli' if tall else 'Garisenda'
    u,v=(0,0) if tall else (-8.4,17.5)
    p=city_parts()

    def centre(z):
        if tall:
            return -.0271*min(z,60)-.02027*max(0,z-60),0
        return .06842*z,-.01161*z

    def half(z):
        if tall:
            if z<34.2:
                return 4.35-.50*z/34.2
            return 3.85-.60*min(1,(z-34.2)/47.05)
        return 3.7-.355*z/48.16

    def wall(z0,z1,m,out=0,end=None):
        end=out if end is None else end
        rows=[]
        for z,t in [(z0,out),(z1,end)]:
            x,y=centre(z)
            r=half(z)+t
            rows.append([(x+a*r,y+b*r,z) for a,b in corners])
        rings(p,rows,m)

    def point(i,x,z,r=0):
        return *move(*centre(z),i*pi/2,x,-half(z)-r),z

    def patch(i,x,z,w,h,m,out=.023):
        p.add([point(i,x+a*w,z+b*h,out) for a,b in
              [(-.5,0),(.5,0),(.5,1),(-.5,1)]],[(0,1,2,3)],m)

    def stone(i,x,z,w,h,start,end,m):
        rows=[[point(i,x+a*w,l,r) for a,r in
              [(-.5,end),(.5,end),(.5,start),(-.5,start)]] for l in (z,z+h)]
        rings(p,rows,m)

    def loop(i,x,z,w,h,glow):
        r=w*.5
        a=w*.317
        vs=[point(i,x-r,z,.079),point(i,x+r,z,.079)]
        vs.extend(point(i,x+r*cos(j*pi/7),z+h-a+a*sin(j*pi/7),.079) for j in range(8))
        p.add(vs,[tuple(range(len(vs)))],'Warm glass' if glow else 'Embrasure')
        stone(i,x,z-.173,w+.418,.183,-.041,.171,'Selenite')
        if h>1:
            patch(i,x,z,.11,h,'Wrought iron',.094)
            patch(i,x,z+h*.694,w,.09,'Dark bronze',.093)

    def arcades(z,count,width,reach):
        for i in range(4):
            for j in range(count):
                x=(j-(count-1)*.5)*width
                stone(i,x,z,.347,1.129,-.026,.31,'Garisenda')
                stone(i,x,z+.791,.41,.721,-.051,.57,'Rosso')
                stone(i,x,z+1.427,.485,.48,-.016,reach,'Terracotta')
                if j:
                    patch(i,x-.5*width,z+.467,width-.247,1.297,'Embrasure')
        wall(z+1.923,z+2.366,name,reach+.034)
        wall(z+2.331,z+2.584,'Terracotta',reach+.104)

    wall(-.34,3.1,'Selenite',.953 if tall else .654,.938 if tall else .486)
    wall(3.1,3.58,'Carved stone',.938 if tall else .522,.083)
    top=97.2 if tall else 48.16
    stations=[3.58,9.1,18.2,25.3,34.2,58.47,60.,81.25,90.29,95.7] if tall else [
        3.58,6.44,14.29,23.6,31.5,34.8,41.9,47.96]
    for j,(z,Z) in enumerate(zip(stations,stations[1:])):
        wall(z,Z,'Terracotta' if tall and j in (1,5) else 'Rosso' if j==2 else name)
    # The largest openings run between the lines of timber pockets.
    for i in range(4):
        for j in range(44 if tall else 22):
            z=4.646+j*2.05+sockets.uniform(-.18,.19)
            r=half(z)
            for k in (-.763,-.359,.317,.736):
                if sockets.random()>.177:
                    x=(k+sockets.uniform(-.063,.072))*r
                    w=sockets.uniform(.208,.392)
                    patch(i,x,z,w,w*1.22,'Embrasure',.032)
                    if sockets.random()<.311:
                        patch(i,x,z-.117,w+.066,.117,'Carved stone',.032)
        for j in range(48 if tall else 24):
            z=sockets.uniform(3.86,top-2.11)
            w=sockets.uniform(.417,1.478)
            x=sockets.uniform(-1,1)*(half(z)-.5*w)
            patch(i,x,z,w,sockets.uniform(.178,.419),sockets.choice(['Terracotta','Rosso']),.018)
        for j,z in enumerate(([11.43,21.13,35.11,41.43,51.36,62.86,73.33,84.87]
                               if tall else [9.71,19.27,28.31,42.67])):
            if (i+j)%3!=1:
                loop(i,.27*(-1)**j,z+.377*i,.783,2.244,(i+2*j)%7==4)
        if not tall:
            patch(i,0,4.261,1.111,2.261,'Rosso')
            stone(i,0,6.521,1.771,.346,-.011,.121,'Selenite')

    if tall:
        arcades(29.51,10,.823,.784)
        arcades(91.317,9,.803,.864)
        for i in range(4):
            for x in (-3.56,-2.18,-.744,.744,2.18,3.56):
                stone(i,x,32.08,.736,.957,.316,.757,name)
            for x in (-2.47,-.83,.83,2.47):
                loop(i,x,89.31,.936,2.173,i==1 and x<1)
            for j in range(5):
                x=(j-2)*1.803
                stone(i,x,93.877,.921,2.119,-.091,.791,name)
                stone(i,x,95.837,1.051,.318,.014,.884,'Terracotta')
            stone(i,0,96.11,8.277,.537,-.011,.91,'Asinelli')
            stone(i,0,96.647,8.179,.533,.183,.858,'Terracotta')
        x,y=centre(96.78)
        for a,b in corners:
            rail(p,x+3.79*a,y+3.79*b,97,x+3.79*a,y+3.79*b,98.613,.057,'Wrought iron')
        rail(p,x,y,95.3,x,y,101.01,.122,'Wrought iron',7)
        oval(p,x,y,100.377,.39,.39,.382,'Leaf gold')
        rail(p,x-.787,y,101.137,x+.817,y,101.137,.076,'Wrought iron')
        rail(p,x,y,100.318,x,y,102.16,.072,'Wrought iron')
    else:
        wall(47.96,48.16,'Carved stone',.137)
        wall(48.16,48.29,'Terracotta',.191)
        x,y=centre(48.16)
        panel(p,x,y,48.283,6.538,6.538,.098,'Lead')
    draw(p,'Torre • '+name,u,v)


shaft(False)
shaft(True)


# The masonry Rocchetta around the Asinelli. Four little loggias,
# open round the corners with a protected walkway behind each.
for i in range(4):
    p=city_parts()
    s=4.573
    L=3*s
    for j in range(3):
        x=(j-1)*s
        vault(p,x,-7.22,2.657,1.971,1.719,s,5.51,.73,'Terracotta',10)
        archivolt(p,x,-7.407,2.657,1.972,1.718,.183,.273,'Rosso',10)
        if j==1:
            arch(p,x,-5.317,.093,2.276,2.821,.851,'honey' if i==1 else 'Oak')
            pane(p,0,-5.328,.071,.137,2.383,'Oak')
        for k in (-1,1):
            a=x+k*1.271
            pane(p,a,-7.294,4.67,.212,.237,'Embrasure')
        x-=s*.5
        lathe(p,x,-6.86,[(0,.515),(.276,.515),(.547,.399),(.614,.32),
              (2.171,.31),(2.324,.421),(2.497,.481)],'Carved stone',10)
        panel(p,x,-6.86,2.42,1.067,1.073,.276,'Pale stone')
    panel(p,0,-7.01,5.481,14.712,.823,.317,'Terracotta')
    panel(p,0,-6.947,5.806,14.47,.623,.673,'Rosso')
    panel(p,0,-7.016,6.439,14.759,.842,.258,'Terracotta')
    for j in range(17):
        panel(p,(j-8)*.875,-7.317,4.777,.293,.308,.641,'Rosso')
    for j in range(9):
        x=(j-4.5)*1.547
        panel(p,x,-6.938,6.657,.951,.616,.917,'Asinelli')
        panel(p,x,-6.938,7.566,1.052,.727,.284,'Terracotta')
    draw(p,'Rocchetta • portico',a=i*pi/2)
p=city_parts()
panel(p,0,0,5.377,14.027,14.027,.437,'Paving')
draw(p,'Rocchetta • roof')


group('10  •  Piazza di Porta Ravegnana')
def statue(p,x,y,z,h):
    # The bishop's crozier rests in the left hand.
    m='Lime'
    attire='Pale stone'
    rows=[]
    for a,w,u,tilt in [(.012,.194,0,0),(.087,.162,-.021,-.023),
                       (.347,.119,.029,.024),(.531,.104,.022,.038),
                       (.692,.128,-.021,.063),(.741,.143,-.016,.026),(.794,.083,0,.012)]:
        row=[]
        for j in range(12):
            t=j*pi/6+tilt
            r=w*(1 if j%2 else .774)
            row.append((x+h*(u+r*cos(t)),y+h*(.711*r*sin(t)+tilt*.413),z+a*h))
        rows.append(row)
    rings(p,rows,attire)
    lathe(p,x,y-.026*h,[(z+t*h,r*h) for t,r in
          [(.768,.039),(.819,.064),(.899,.069),(.933,.044),(.942,.016)]],m,8)
    lathe(p,x,y,[(z+.911*h,.071*h),(z+.97*h,.079*h),(z+1.058*h,.013*h)],m,6)
    for s in (-1,1):
        joint=(x+s*.174*h,y-.048*h,z+h*(.62 if s==1 else .567))
        hand=(x+.241*h,y-.134*h,z+.744*h) if s==1 else (x-.259*h,y-.111*h,z+.578*h)
        p.tube((x+s*.091*h,y,z+.714*h),joint,.067*h,m,.059*h,n=6)
        p.tube(joint,hand,.057*h,m,.039*h,n=6)
    p.block(x,y-.021*h,z+.013*h,.357*h,.253*h,.068*h,m)


p=city_parts()
frieze(p,0,0,[(-.1,4.3,4.3),(.407,4.3,4.3),(.57,3.893,3.893),(.741,3.893,3.893),
       (1.117,2.57,2.57),(1.67,2.521,2.521),(1.913,2.294,2.294),(3.716,2.294,2.294),
       (3.837,2.638,2.638),(4.116,2.687,2.687)],'Carved stone')
panel(p,0,-1.163,2.108,1.56,.114,1.411,'Lime')
statue(p,0,0,4.091,3.927)
rail(p,-1.206,-.413,4.02,-.866,-.453,8.22,.079,'Dark bronze',7)
archivolt(p,-.628,-.529,8.216,.211,.217,.073,.13,'Leaf gold',9)
draw(p,'San Petronio • statue',4.4,15.7,a=-axis+.317)


# The square flows into the five streets that meet the towers.
def ground(i,j):
    return xyz((i-28)*1.964,-133+j*3.045,level)


grid_mesh('Road bed',56,48,ground,'Paving')



group('12  •  Madonna di San Luca')
# The sanctuary is one batch on a base at z=0. The last section sets it on its hill.
surface('Evergreen','56793b',.782,texture=('283526',(1.721,1.417,.722),.059))
basilica=city_parts()


def join(p,q,x=0,y=0,z=0,a=0):
    k=len(p.vs)
    p.vs.extend((*move(x,y,a,u,v),z+h) for u,v,h in q.vs)
    p.fs.extend(tuple(k+i for i in f) for f in q.fs)
    names=list(q.slots)
    p.ids.extend(p.slots.setdefault(names[i],len(p.slots)) for i in q.ids)
    return p


def sanctuary(p,x=0,y=0,a=0):
    join(basilica,p,x,y,0,a)


def cupola(p,x,y,z,r,h,m,trim,count=12):
    rows=[(z+h*sin(j*pi/15),r*cos(j*pi/15)) for j in range(8)]
    lathe(p,x,y,rows,m,count*2)
    lathe(p,x,y,[(z-h*.054,r*1.011),(z+h*.079,r*1.027)],trim,count*2)
    for j in range(count):
        a=j*2*pi/count
        for (Z,R),(H,Q) in zip(rows,rows[1:]):
            rail(p,x+R*cos(a),y+R*sin(a),Z,x+Q*cos(a),y+Q*sin(a),H,.012*r,trim,4)


def croce(p,x,y,z,h):
    rail(p,x,y,z,x,y,z+h,.046*h,'Dark bronze')
    rail(p,x-.263*h,y,z+.662*h,x+.263*h,y,z+.662*h,.037*h,'Dark bronze')


p=city_parts()
lathe(p,0,-.844,[(-1.05,3.44),(-.061,3.54),(.021,3.552)],'Terracotta',32,stretch=.725)
lathe(p,0,-.844,[(.021,3.57),(.078,3.57)],'Carved stone',32,stretch=.725)
lathe(p,0,0,[(.074,1.852),(.197,1.852),(.323,1.75),(1.183,1.75),
      (1.333,1.873)],'Arcade',32,stretch=1.1)
lathe(p,0,0,[(1.311,1.911),(1.376,1.918),(1.68,1.391)],'Barrel tiles',32,stretch=1.077)
for i in range(4):
    x,y=move(0,0,i*pi/2,0,1.363)
    p.vertical(x,y,.076,1.57,.798,'Rust',n=16)
    lathe(p,x,y,[(1.53,.827),(1.598,.859),(1.773,.643)],'Old tiles',16)
p.vertical(0,0,1.573,2.583,1.418,'Rust',n=24)
p.vertical(0,0,1.65,1.72,1.44,'Crema',n=24)
p.vertical(0,0,2.47,2.535,1.493,'Peach',n=24)
p.vertical(0,0,2.535,2.619,1.516,'Crema',n=24)
for i in range(24):
    a=i*pi/12
    x,y=move(0,0,a,0,-1.437)
    if i%2:
        p.vertical(x,y,1.705,2.472,.072,'Terracotta',n=7)
    else:
        p.vertical(x,y,1.83,2.324,.124,'honey' if i in (2,6,18,22) else 'smoke',n=8)
        p.vertical(x,y,2.304,2.381,.163,'Peach',n=8)
cupola(p,0,0,2.621,1.442,1.173,'Lead','Seams')
p.vertical(0,0,3.714,4.139,.282,'Rust',n=12)
for i in range(8):
    a=i*pi/4
    p.vertical(.279*cos(a),.279*sin(a),3.805,4.137,.044,'Crema',n=6)
p.vertical(0,0,4.136,4.221,.352,'Peach',n=12)
cupola(p,0,0,4.22,.317,.276,'Old copper','Seams',6)
croce(p,0,0,4.467,.463)
sanctuary(p)
# A triple-arched pronaos between the curved wings of the forecourt.
p=city_parts()
panel(p,0,-1.929,.83,1.87,.62,.825,'Arcade')
polygon(p,[(-.983,1.639),(.983,1.639),(0,2.121)],-2.26,.664,'Rust')
for s in (-1,1):
    rail(p,0,-2.272,2.141,.992*s,-2.272,1.647,.052,'Peach',5)
    for j in (0,1):
        x=(.277+j*.597)*s
        p.vertical(x,-2.211,.071,1.561,.096,'Crema',n=7)
        p.vertical(x,-2.211,1.536,1.621,.137,'Peach',n=7)
for j in (-1,0,1):
    x=j*.586
    arch(p,x,-2.171,.061,.434,.937,.261,'Embrasure' if j else 'Warm glass',7)
    vault(p,x,-2.271,.631,.229,.252,.588,.979,.157,'Terracotta',7)
panel(p,0,-2.227,1.617,1.994,.168,.117,'Crema')
sanctuary(p)
for s in (-1,1):
    for j in range(5):
        k=(j+.5)/5
        x=s*(.895+2.151*k)
        y=-2.067-.614*k*k
        a=-s*atan2(1.228*k,2.151)
        p=city_parts()
        vault(p,0,0,.423,.169,.175,.489,.67,.338,'Arcade',6)
        p.vertical(.206*s,.136,.062,.427,.063,'Peach',n=6)
        panel(p,0,.16,.664,.538,.427,.071,'Crema')
        panel(p,0,.16,.727,.53,.425,.071,'Old tiles')
        sanctuary(p,x,y,a)
    p=city_parts()
    panel(p,0,0,-.081,.583,.594,1.123,'Rust')
    panel(p,0,0,.981,.632,.662,.091,'Pale stone')
    arch(p,0,-.304,.128,.409,.757,.197,'Embrasure',6)
    p.vertical(0,0,1.063,1.368,.396,'Barrel tiles',.161,n=8)
    oval(p,0,0,1.397,.111,.111,.133,'Pale stone',6)
    sanctuary(p,3.033*s,-2.481)


landscape=Random(9156)


def cypress(p,x,d,z,h,m):
    r=h*landscape.uniform(.069,.113)
    lathe(p,x,d,[(z-.136,r*.347),(z+h*.261,r),(z+h*.678,r*.803),
          (z+h*.896,r*.491),(z+h,r*.104)],m,5,landscape.random())


group('13  •  I portici di Bologna')
bond('Red pantile','d77143','953b21',.211,.067,False)
bond('Sienna pantile','dc8358','a94725',.187,.059,False)
bond('Brown pantile','b75c37','833a28',.231,.071,False)
bond('Masonry','c76341','873a25',.153,.063,False)
surface('Rosso scuro','b74e37',.737,texture=('752629',(.643,.732,.319),.021))
surface('Green shutters','436445',.741,texture=('223d38',(.777,2.437,.419),.022))
surface('Bottle green','365151',.728,texture=('172b2c',(.673,1.627,.354),.018))
surface('Linen','fff3db',.712,texture=('dfcea4',(.611,.637,.912),.021))
sunny=['Albicocca','Crema','Arcade','Rust','Rose','Peach','Oxide']
tiles=['Red pantile','Sienna pantile','Brown pantile']
patterns=Random(24631)


def pitched(p,x,d,z,w,L,h,m,detail=0):
    a=w*.5
    b=L*.5
    t=a-min(a*.841,b*.78)
    p.add([(x+u,d+v,z+r) for u,v,r in
          [(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-t,0,h),(t,0,h)]],
          [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)],m)
    if detail:
        p.block(x,d,z+h,2*t+.071,.071,.048,'Tile ridge')
        for j,k in corners:
            rail(p,x+j*a,d+k*b,z,x+j*t,d,z+h,.029,'Tile ridge',4)
    if detail==2:
        # Curved caps standing proud of the pan on the longer pitches.
        n=round(w/.112)
        for i in range(1,n):
            X=i*w/n-a
            k=min(1,(a-abs(X))/(a-t))
            Y=(k-1)*b
            p.add([(x+X+u,d+y,z+r) for u,y,r in
                  [(-.024,-b,0),(.021,-b,0),(.019,Y,k*h),(-.019,Y,k*h),
                   (0,-b,.017),(0,Y,k*h+.019)]],
                  [(0,4,5,3),(4,1,2,5),(0,1,4)],'Tile ridge')


def chimney(p,x,y,z,m,w=.264,h=.617,dark=False):
    # End the shaft at the lip. A buried upper edge can make the entire
    # wall look occluded when the bottom corners are inside the roof.
    panel(p,x,y,z,w,w*.87,h-.057,m)
    panel(p,x,y,z+h-.057,w*1.276,w*1.166,.068,'Rosso scuro')
    panel(p,x,y,z+h,w*.73,w*.678,.119,'Embrasure')
    panel(p,x,y,z+h+.114,w*1.291,w*1.189,.061,'Old tiles' if dark else 'Pale stone')


def shutter(p,x,y,z,w,h,m,lit,arched=False):
    if arched:
        arch(p,x,y-.022,z-.028,w+.088,h+.081,.167,'Pale stone',6)
        arch(p,x,y-.031,z,w,h,.137,lit,6)
        pane(p,x,y-.036,z+h-.143,w,.027,'Teak')
    else:
        pane(p,x,y-.027,z-.037,w+.081,h+.089,'Carved stone')
        pane(p,x,y-.036,z,w,h,lit)
        if patterns.random()<.437:
            pane(p,x,y-.042,z,w*.088,h,'Lime frame')
        if m:
            for s in (-1,1):
                X=x+s*(w*.769+.029)
                pane(p,X,y-.033,z,w*.491,h,m)
                if patterns.random()<.317:
                    pane(p,X,y-.036,z+h*.213,w*.438,.023,'Dark bronze')
    panel(p,x,y-.041,z-.038,w+.139,.113,.057,'Pale stone')


def post(p,x,m):
    panel(p,x,.063,0,.194,.197,.139,'Carved stone')
    p.vertical(x,.068,.139,.565,.083,m,.068,n=7)
    panel(p,x,.072,.542,.187,.201,.093,'Pale stone')


def portico(x,d,a,w,L,stories,m,n,*,variant=0,side=0,detail=1):
    # The arcade is open, with a separate shop wall in the shade behind it.
    # The first floor bridges the walk and carries the mass of the palazzo.
    pitch=w/n
    r=pitch*.424
    step=patterns.uniform(.648,.796)
    eaves=1.176+stories*step
    p=city_parts()
    wall='Terracotta' if variant==2 else m
    tint='Carved stone' if variant==0 else 'Rosso scuro' if variant==2 else 'Peach'
    style=patterns.choice(['Green shutters','Bottle green','Oak',None]) if variant!=2 else None
    roof=patterns.choice(tiles)
    panel(p,0,L*.5+.449,-.012,w,L-.898,.969,'Rosso scuro' if m=='Oxide' else 'Oak')
    panel(p,0,L*.5,.956,w,L,eaves-.961,m)
    panel(p,0,L*.5,.947,w+.014,L+.051,.058,tint)
    panel(p,0,L*.5,1.086,w+.041,L+.087,.071,'Carved stone')
    panel(p,0,L*.5,eaves-.122,w+.046,L+.097,.082,wall)
    panel(p,0,L*.5,eaves-.047,w+.123,L+.17,.089,'Teak')
    pitched(p,0,L*.5,eaves+.038,w+.182,L+.237,min(.581,L*.167),roof,detail)
    for k in range(2 if w>3.86 else 1):
        chimney(p,(.286 if k else -.312)*w,L*patterns.uniform(.391,.476),eaves+.17,
                'Masonry' if k else m,.226,patterns.uniform(.429,.667),k)
    glass=('cool','cool','smoke','honey','Gallery glass','smoke','amber','curtain')
    for i in range(n):
        u=(i+.5)*pitch-w*.5
        vault(p,u,-.005,.619,r,.311,pitch,.964,.163,wall,7)
        if detail and variant!=0:
            archivolt(p,u,-.036,.617,r,.307,.051,.044,tint,7)
        if variant==2:
            panel(p,u-pitch*.5+.052 if i==0 else u-pitch*.5,.073,.006,.124,.174,.613,'Masonry')
        else:
            post(p,u-.5*pitch+(.064 if i==0 else 0),tint)
        lit=patterns.choice(['honey','curtain','Warm glass','amber','smoke'])
        pane(p,u,.892,.056,pitch*.772,.616,lit)
        pane(p,u,.884,.063,.041,.642,'Oak')
        panel(p,u,.841,.729,pitch*.883,.179,.147,'Old copper' if variant else 'Rosso scuro')
        if detail:
            panel(p,u,.793,.725,pitch*.817,.071,.023,'Lantern')
            panel(p,u,-.061,.877,.067,.091,.113,'Carved stone')
            p.vertical(u,.277,.696,.809,.057,'Lantern',n=6)
            p.vertical(u,.277,.797,.947,.019,'Dark bronze',n=5)
        for j in range(stories):
            h=.579*step if j<stories-1 else .467*step
            z=1.178+j*step+.104
            shutter(p,u,0,z,.313*pitch,h,style,patterns.choice(glass),variant==2 and j==0)
    if variant==2:
        panel(p,.5*w-.058,.073,.006,.124,.174,.613,'Masonry')
    else:
        post(p,w*.5-.064,tint)
    p.draw('Portici • '+m,x,d,level,a)
    if side:
        q=city_parts()
        for j in range(stories):
            for i in range(4):
                u=((i+.5)/4-.5)*L
                shutter(q,u,0,1.273+j*step,pitch*.319,.503*step,style,patterns.choice(glass))
        X,D=move(x,d,a,side*w*.5,L*.5)
        q.draw('Portici • return',X,D,level,a+side*pi/2)


def arcade(x,d,a,L,bays):
    u=0
    for w,stories,m,n,kind,side in bays:
        if m:
            portico(*move(x,d,a,u+.5*w,0),a,w,L,stories,m,n,
                    variant=kind,side=side,detail=2 if abs(d)<11 and n>4 else 1)
        u+=w


group('14  •  The five roads')
street=(4.673,-.519)
run=-.286


def avenue(x,y):
    return move(*street,run,x,y)


def route(p,points,w,z,m):
    # Mitred junctions between adjacent runs of paving stones.
    sides=[]
    for i,(x,d) in enumerate(points):
        u,v=points[max(0,i-1)]
        U,V=points[min(len(points)-1,i+1)]
        t=atan2(V-v,U-u)
        sides.extend([(*move(x,d,t,0,s*w*.5),z) for s in (-1,1)])
    p.add(sides,[(i,i+2,i+3,i+1) for i in range(0,len(sides)-2,2)],m)


p=city_parts()
road=[avenue(0,k) for k in (-55,-39,-28,-18,-12,-5,0)]
road.extend([(4.736,.821),(4.314,2.673),(3.478,4.686),(3.191,6.621),
             (3.693,8.731),(4.939,10.913),(6.217,12.873)])
branch=[(-23,-.617),(-13,-.334),(-7.23,.037),(-2.691,.621),
        (.62,.496),(4.695,.231),(8.471,-1.43),(17.114,-8.319)]
p.add([(x,d,level+.007) for x,d in [(-7.116,-3.738),(4.916,-3.872),
       (5.474,7.057),(-5.938,7.536)]],[(0,1,2,3)],'Piazza')
for i,pts in enumerate([road,branch]):
    route(p,pts,3.326,level+.011+.001*i,'Carved stone')
    route(p,pts,3.113,level+.014+.001*i,'Lastricato')
# Inlaid pale paving lines follow the traffic lanes into the square.
for u in (-1.387,1.387):
    route(p,[avenue(u,k) for k in (-31,-2)],.055,level+.022,'Pale stone')
for k in range(14):
    route(p,[avenue(0,-4.611-1.814*k),avenue(0,-5.413-1.814*k)],
          .046,level+.023,'Pale stone')
for y in (-2.264,-14.511):
    for i in range(-4,5):
        route(p,[avenue(i*.326,y+j) for j in (-.247,.247)],.148,level+.026,'Lime')
p.draw('Marble tiles • lastre e corsie',0,0,0)


arcade(-22.391,5.793,-.138,3.561,[
    (4.241,3,'Rust',5,1,0),(4.714,2,'Peach',5,2,-1),
    (5.37,3,'Albicocca',6,0,1)])
arcade(-3.787,8.17,.107,3.941,[(3.617,2,'Oxide',4,2,1)])
arcade(4.876,6.613,-.599,4.171,[
    (5.073,2,'Albicocca',6,0,-1),(3.412,2,'Arcade',4,1,0),
    (4.157,2,'Rust',5,2,0),(4.691,3,'Crema',5,1,0)])
arcade(*avenue(3.319,-6.421),run-pi*.5,3.17,[
    (4.326,3,'Peach',5,2,-1),(3.88,1,'Oxide',5,1,1),
    (3.15,0,None,0,0,0),(4.914,2,'Albicocca',6,0,-1)])
arcade(*avenue(-2.33,-33.57),run+pi*.5,3.693,[
    (4.126,3,'Arcade',5,0,-1),(3.952,2,'Peach',5,2,0),
    (3.878,3,'Rust',5,1,0),(3.39,2,'Crema',4,0,1)])


group('15  •  Loggia della Mercanzia')
# Red Gothic loggia. A white herald's pulpit projects from the pier
# between the two arches facing the marketplace.
def pointed(p,x,y,z,r,h,border,m,opening=False):
    def points(b):
        return [(x+s*(r+b)*(1-t*t),z+(h+b)*(t*.674+t*t*.326))
                for s in (1,-1) for i in (range(7) if s==1 else range(5,-1,-1)) for t in (i/6,)]
    inner=points(0)
    outer=points(border)
    vs=[]
    fs=[]
    for i,((u,v),(X,Z)) in enumerate(zip(inner,outer)):
        k=len(vs)
        vs.extend([(u,y,v),(X,y,Z),(X,y+.09,Z),(u,y+.09,v)])
        if i:
            fs.extend((k-4+j,k-4+(j+1)%4,k+(j+1)%4,k+j) for j in range(4))
    p.add(vs,fs,m)
    if opening:
        for i in range(len(outer)-1):
            (u,v),(X,Z)=outer[i:i+2]
            p.add([(u,y+.054,v),(u,y+.054,2.061),(X,y+.054,2.061),
                   (X,y+.054,Z)],[(0,1,2,3)],'Masonry')


p=city_parts()
panel(p,0,1.853,0,3.821,2.371,2.041,'Rust')
panel(p,0,1.483,1.992,3.837,3.158,1.781,'Masonry')
pitched(p,0,1.561,3.726,3.741,3.117,.571,'Red pantile',1)
for s in (-1,1):
    x=s*.869
    pointed(p,x,-.176,.813,.758,.943,.116,'Terracotta',True)
    pointed(p,x,-.121,.813,.686,.856,.072,'Rosso scuro')
    arch(p,x,.66,.08,1.167,1.378,.41,'honey' if s==1 else 'Oak')
    panel(p,x,.621,.082,.071,.082,1.111,'Teak')
    arch(p,x,-.116,2.312,.707,.991,.422,'Embrasure',8)
    pointed(p,x,-.158,2.907,.381,.512,.061,'Terracotta')
    p.vertical(x,-.133,2.312,2.971,.041,'Pale stone',n=6)
    for k in (-1,1):
        arch(p,x+k*.191,-.12,2.319,.269,.584,.206,'honey' if k*s==1 else 'smoke',5)
    for t in (-1,1):
        panel(p,x+t*.407,-.096,2.292,.096,.124,.717,'Terracotta')
    panel(p,x,-.122,2.273,.984,.122,.084,'Carved stone')
for i in (-1,0,1):
    x=i*1.749
    p.vertical(x,0,0,.794,.149,'Masonry',n=8)
    p.vertical(x,0,0,.164,.186,'Carved stone',n=8)
    p.vertical(x,0,.702,.823,.188,'Terracotta',n=8)
    panel(p,x,0,.813,.28,.345,1.267,'Masonry')
    oval(p,x,-.163,1.55,.166,.056,.166,'Pale stone',8)
    oval(p,x,-.212,1.55,.096,.013,.121,'Carved stone',7)
for z in (1.91,1.994,3.461,3.701):
    panel(p,0,0,z,3.95,.463,.097,'Terracotta')
for i in range(19):
    panel(p,(i-9)*.203,-.161,3.521,.092,.171,.194,'Rosso scuro')
for i in range(10):
    x=(i-4.5)*.391
    polygon(p,[(x-.137,3.778),(x+.137,3.778),(x+.137,4.106),
               (x,4.011),(x-.137,4.106)],-.187,.287,'Masonry')
frieze(p,0,-.247,[(1.897,.201,.112),(2.214,.526,.424),(2.302,.594,.431),
       (2.416,.538,.377),(2.614,.538,.377),(2.663,.606,.469)],'Pale stone')
for s in (-1,1):
    p.vertical(s*.188,-.412,2.597,3.172,.028,'Lime',n=5)
    p.vertical(s*.257,-.283,3.143,3.793,.062,'Pale stone',.014,n=5)
pointed(p,0,-.446,3.006,.191,.265,.059,'Lime')
p.vertical(0,-.267,3.161,3.924,.337,'Pale stone',.028,n=8)
oval(p,0,-.267,3.89,.069,.069,.118,'Lime')
p.draw('Mercanzia • palazzo e balcone',-5.99,6.894,level,.214)


group('16  •  La Rossa')
# Windows and chimney caps thin out on the rooftops nearest the lower frame.
town=Random(7812)
centre=District('Centro storico • tetti',7616,.03)
near=District('Centro storico • cortili',7617,.024)
patios=[]
gardens=[]
roofs=Random(4128)


def block(x,d,a,w,L,h,district,detail=False):
    # Keep the lower rows just beyond every portrait and wide orbit.
    if d< -129 or abs(x)>(24 if d< -106 else 34 if d< -53 else 41 if d< -7 else 53):
        return
    if cos(a)<0:
        a+=pi
    if d< -8 and roofs.random()<.231:
        w,L=L,w
        a+=pi/2 if sin(a)<0 else -pi/2
    p=city_parts()
    m=town.choice(sunny+['Peach','Crema','Rose','Rust'])
    tile=town.choice(tiles)
    floors=max(2,min(5,round(h/.746)))
    e=h/floors
    b=.5*L
    panel(p,0,0,-.117,w,L,h+.117,m)
    p.block(0,0,h,w+.071,L+.074,.073,'Teak' if detail else 'Carved stone')
    rise=min(L*.172,h*.265,town.uniform(.393,.728))
    if roofs.random()<.371:
        p.add([(u,v,z) for u in (-w*.5,w*.5) for v,z in
               [(-b,h),(0,h+rise),(b,h)]],[(0,2,1),(5,3,4)],m)
        p.add([(u,v,z) for u in (-w*.5-.087,w*.5+.087) for v,z in
               [(-b-.121,h+.039),(0,h+rise+.041),(b+.121,h+.039)]],
              [(0,3,4,1),(1,4,5,2)],tile)
        p.block(0,0,h+rise+.057,w+.131,.119,.079,'Tile ridge')
    else:
        pitched(p,0,0,h+.033,w+.151,L+.154,rise,tile,1 if detail else 0)
    if detail and roofs.random()<.541:
        chimney(p,-.137*w,-.326*L,h+.046,'Masonry',.313,rise*.561+.397)
        chimney(p,-.219*w,-.313*L,h+.046,'Selenite',.171,rise*.477+.317)
    if detail and roofs.random()<.262:
        width=.257*w
        panel(p,.213*w,-.328*L,h+.046,width,.306,rise*.428+.121,'Arcade')
        pane(p,.213*w,-.328*L-.157,h+.197,width*.517,rise*.317,'smoke')
        panel(p,.213*w,-.328*L,h+.157+rise*.428,width+.117,.37,.052,'Tile ridge')
    if town.random()<.861:
        chimney(p,town.uniform(-.324,.321)*w,town.uniform(-.174,.193)*L,
                h,m,town.uniform(.194,.283),rise*.998+.251,True)
    n=max(2,round(w/.881))
    for i in range(n):
        u=((i+.5)/n-.5)*w
        for j in range(floors):
            mat=town.choice(['Gallery glass','smoke','Embrasure','smoke','cool','curtain','honey','amber'])
            z=(j+.192)*e
            width=min(.37*e,.42*w/n)
            if j==0 and detail:
                arch(p,u,-b-.023,0,.72*w/n,.824*e,.317*e,mat,5)
            else:
                pane(p,u,-b-.026,z,width,.556*e,mat)
                if detail and j==floors-1:
                    pane(p,u,-b-.019,z-.039,width+.073,.633*e,'Crema')
    if detail or abs(sin(a))>.217:
        s=-1 if sin(a)>0 else 1
        count=max(2,round(L/.976))
        X=s*(w*.5+.014)
        for i in range(count):
            y=((i+.5)/count-.5)*L
            for j in range(floors):
                z=(j+.209)*e
                pane_w=town.uniform(.281,.386)*e
                p.add([(X,y+s*t*pane_w,z+k*e) for t,k in
                      [(-.5,0),(.5,0),(.5,.57),(-.5,.57)]],[(0,1,2,3)],
                      town.choice(['cool','smoke','Embrasure','cool','curtain','honey']))
    district.finish(p,x,d,level,a)


def quartier(x,d,a,length,depth,avg,h,district,detail=False,skip=None):
    # Bound each terrace by its end party walls, leaving small alleys
    # between some of the plots. A few courtyards have shade trees.
    n=max(1,round(length/avg))
    widths=[town.uniform(.783,1.291) for _ in range(n)]
    start=0
    for v in widths:
        span=v*length/sum(widths)
        w=span-town.uniform(.034,.091)
        if length>17 and town.random()<.153:
            w-=min(.36*w,town.uniform(.633,1.341))
        D=town.uniform(.831,1)*depth
        X,Y=move(x,d,a,start+.5*w,D*.5+.18*(depth-D))
        H=h*town.uniform(.643,1.297)
        if not skip or not skip(X,Y,w,D):
            chance=.167 if Y>13 else .244 if Y< -45 else .131
            if roofs.random()<chance:
                if -123<Y<37 and abs(X)<40 and not (7<X<17 and Y>18):
                    gardens.append((X,Y,w,D))
            else:
                block(X,Y,a,w,D,H,district,detail)
            if detail and span-w>.961 and -47<Y<9 and abs(X)<27:
                patios.append(move(x,d,a,start+w+(span-w)*.551,.791))
        start+=span


def resume(r,seed,words):
    # Go on from a fixed place in the sequence. The foreground then stays as it is
    # whenever something changes farther away.
    r.seed(seed)
    r.getrandbits(32*words)


for x,d,a,length,L in [(-46,7.317,.009,24.31,4.33),(-22.571,9.557,-.047,13.214,2.946),
                       (23.1,7.2,-.063,22.8,4.91),(17.946,.951,.063,28.34,5.97),
                       (-45.131,1.546,.041,21.557,5.161),(21.677,-6.173,.079,22.5,4.716)]:
    quartier(x,d,a,length,L,4.382,3.217,centre,True)
resume(town,7812,13224)
resume(roofs,4128,1232)
foreground=len(gardens)
for side,segments in [(-1,[(2.33,-54.93,-34.241,4.151),(6.977,-53.21,-13.761,4.387),
                           (12.073,-51.67,-32.716,4.592),(12.073,-17.171,-10.441,4.592),
                           (17.437,-49.477,-34.71,5.874),(17.437,-17.913,-13.03,5.874),
                           (24.737,-58.13,-16.07,5.917),(31.74,-57.27,-17.13,6.032),
                           (38.89,-57.51,-15.46,5.531)]),
                      (1,[(2.31,-54.81,-23.216,4.224),(7.211,-56.764,-6.347,4.346),
                          (12.895,-56.437,-33.34,5.714),(12.895,-17.231,-7.223,5.714),
                          (19.531,-55.91,-36.174,5.683),(19.531,-9.653,-7.621,5.683),
                          (26.27,-55.13,-31.61,6.079),(33.187,-55.63,1.261,5.843),
                          (40.353,-55.331,1.254,5.621),(47.31,-54.192,.638,5.617)])]:
    for x,y,Y,D in segments:
        start=Y if side==1 else y
        X,V=avenue(side*x,start)
        quartier(X,V,run-side*pi/2,Y-y,D,4.727 if x<19 else 5.37,
                 3.337 if x<18 else 3.851,near,x<19)
for i in range(12):
    y=-59.447-i*6.233
    x=-41+min(i*2.61,30)
    for j in range(4):
        a=run+.054*cos(i+j*3.611)
        quartier(*avenue(x+j*23.5,y),a,22.49,5.077,5.632,3.73,near,True)
for x,y,Y,D in [(12.895,-33.34,-17.231,5.714),(19.531,-36.174,-9.653,5.683),
                (26.27,-31.61,-6.9,6.079)]:
    quartier(*avenue(x,Y),run-pi*.5,Y-y,D,4.727,3.337,near,True)


group('17  •  Piazza Maggiore')
# San Petronio. The white and pink marble stops abruptly at the old
# brickwork, and each of the side chapels has its own buttress.
# The front looks north over Piazza Maggiore, so its left flank faces the towers.
petronio=(11.5,17.6)
church=.62
grand=.88
surface('Rosa di Verona','d28f7a',.693,texture=('994735',(1.72,2.44,.397),.017))
p=city_parts()
for w,h,Y,L in [(9.22,3.773,.183,14.616),(6.714,4.916,.171,15.24),
                (3.983,6.14,-.017,15.79)]:
    panel(p,0,Y+L*.5,0,w,L,h,'Masonry')
    r=.837 if w<4 else w*.129
    if w>4:
        panel(p,0,.061 if w>9 else .052,3.13,w,.244,h-3.124,'Masonry')
    polygon(p,[(-w*.5,h-.061),(w*.5,h-.061),(0,h+r)],Y-.051,L+.052,'Masonry')
    p.add([(x,y,H) for y in (Y-.154,Y+L+.081)
           for x,H in [(-w*.5-.131,h-.017),(0,h+r+.079),(w*.5+.131,h-.017)]],
          [(0,1,4,3),(1,2,5,4)],'Red pantile')
    for s in (-1,1):
        rail(p,0,Y-.142,h+r+.081,s*(w*.5+.132),Y-.142,h,.053,'Tile ridge')
    rail(p,0,Y-.142,h+r+.079,0,Y+L+.113,h+r+.079,.062,'Tile ridge',6)
croce(p,0,-.121,7.031,.737)
for s in (-1,1):
    for u in (2.294,2.768,3.213,3.711,4.138,4.442):
        for j in range(5 if u<3.32 else 2):
            pane(p,s*u,-.079,3.377+j*.298,.084,.084,'Embrasure')
    for u in (1.847,3.355,4.526):
        panel(p,s*u,-.011,3.112,.147,.183,2.964 if u<2 else 1.768 if u<4 else .713,'Masonry')
panel(p,0,-.027,0,9.321,.212,3.119,'Pale stone')
for i in range(6):
    panel(p,0,-.117,.31+i*.546,9.331,.064,.061,'Rosa di Verona')
for x in (-4.518,-3.821,-1.964,-1.371,1.371,1.964,3.821,4.518):
    panel(p,x,-.158,.146,.178,.198,2.971,'Lime')
    panel(p,x,-.161,2.961,.317,.241,.146,'Carved stone')
    panel(p,x,-.161,.058,.296,.254,.213,'Carved stone')
for x in (-2.923,0,2.923):
    k=.761 if x else 1
    pane(p,x,-.168,.237,1.164*k,1.691*k,'Oak')
    pane(p,x,-.184,.242,.071,1.727*k,'Dark bronze')
    arch(p,x,-.171,.229+1.547*k,1.168*k,.669*k,.518*k,'Carved stone',8)
    for s in (-1,1):
        for i in range(3):
            p.vertical(x+s*(.596+.111*i)*k,-.183-.017*(i==1),.051,.221+1.673*k,.082,
                       'Rosa di Verona' if i==1 else 'Lime',n=6)
        rail(p,x,-.221,.326+2.614*k,x+s*.999*k,-.221,.272+1.776*k,
             .054,'Rosa di Verona',5)
    for i in range(3):
        archivolt(p,x,-.261-.017*(i==1),.211+1.667*k,(.554+.107*i)*k,(.557+.097*i)*k,
                  .122*k,.142,'Lime' if i!=1 else 'Rosa di Verona',8)
    panel(p,x,-.222,.166+1.679*k,1.636*k,.149,.132,'Lime')
    for i in range(3):
        panel(p,x,-.437+i*.089,i*.076,1.916*k-.074*i,.516,.077,'Pale stone')
for i in range(7):
    for j in range(9):
        x=(i-3)*.539
        z=3.343+j*.337
        if abs(x)>.49 or z<3.75 or z>5.821:
            pane(p,x,-.079,z,.081,.082,'Embrasure')
arch(p,0,-.096,3.754,.996,2.037,.746,'Embrasure',9)
for x in (-.257,0,.257):
    pane(p,x,-.11,3.751,.039,1.771,'Lead')
for z in (4.116,4.552,4.988):
    pane(p,0,-.11,z,.973,.028,'Lead')
pointed(p,0,-.166,5.011,.516,.737,.093,'Terracotta')
bd.put(p,'Basilica • Porta Magna',*petronio,level,church,haze=.05,scale=grand)
for x,L,h,n in [(4.616,14.616,3.773,11),(3.358,15.24,4.916,6),(1.996,15.79,6.14,6)]:
    p=city_parts()
    pitch=L/n
    for i in range(n):
        u=(i+.5)*pitch
        panel(p,u-.5*pitch,0,h-2.311,.164,.317,2.394,'Masonry')
        if x>4:
            panel(p,u-.5*pitch,-.07,0,.216,.391,h-1.467,'Masonry')
        bottom=h-(2.273 if x>4 else .821)
        arch(p,u,-.031,bottom,.61,h-.264-bottom,.397,'Gallery glass' if i%3 else 'honey',7)
        pane(p,u,-.046,bottom,.048,h-.271-bottom,'Terracotta')
        panel(p,u,-.071,bottom-.094,.791,.162,.091,'Carved stone')
    bd.put(p,'Basilica • cappelle',*move(*petronio,church,-x*grand,L*grand),level,church-pi/2,haze=.05,scale=grand)


group('18  •  Campanili')
# Domes, slender campanili and the square family towers punctuate the
# roofs. Each landmark starts below the eaves of the adjoining palazzo.
def basilica_dome(x,d,k,name,metal):
    p=city_parts()
    panel(p,0,0,0,5.191,5.837,3.211,'Crema')
    pitched(p,0,0,3.198,5.316,5.913,.813,'Red pantile')
    p.vertical(0,0,3.31,5.564,1.867,'Masonry',n=16)
    for z in (3.637,4.104,5.397):
        p.vertical(0,0,z,z+.154,1.983,'Crema',n=16)
    for i in range(16):
        a=i*pi/8
        m='smoke' if i%3 else 'amber'
        p.vertical(1.831*cos(a),1.831*sin(a),4.417,5.113,.184,m,n=8)
        a+=pi/16
        p.vertical(1.792*cos(a),1.792*sin(a),4.225,5.432,.096,'Albicocca',n=6)
    cupola(p,0,0,5.61,1.983,2.191,metal,'Seams',12)
    p.vertical(0,0,7.762,8.443,.358,'Crema',n=12)
    for j in range(6):
        a=j*pi/3
        p.vertical(.349*cos(a),.349*sin(a),7.837,8.297,.091,'Teak',n=6)
    p.vertical(0,0,8.378,8.497,.446,'Carved stone',n=10)
    cupola(p,0,0,8.501,.413,.427,metal,'Seams',6)
    croce(p,0,0,8.884,.617)
    ob=centre.finish(p,x,d,level,-.291)
    ob.name=name
    ob.scale=(k,)*3


def belfry(x,d,h,a,m,kind):
    p=city_parts()
    panel(p,0,0,0,1.463,1.47,6.113,m)
    for u,v in corners:
        panel(p,u*.706,v*.704,.02,.131,.141,6.132,'Terracotta')
    for z in (2.518,4.066,5.778,6.088):
        panel(p,0,0,z,1.643,1.639,.103,'Terracotta' if z<4 else 'Peach')
    for s in (-1,1):
        pane(p,s*.317,-.746,4.376,.127,.626,'Embrasure')
    if kind=='torre':
        for j in range(4):
            for t in (-.584,-.173,.198,.553):
                u,v=move(0,0,j*pi/2,t,-.794)
                panel(p,u,v,5.41,.137,.127,.513,'Rosso scuro')
                panel(p,u,v,6.146,.244,.229,.32,m)
        panel(p,0,0,6.03,1.81,1.807,.156,'Rust')
        pitched(p,0,0,6.221,1.561,1.561,.598,'Brown pantile',1)
        coef=h/6.821
    else:
        for u,v in corners:
            p.vertical(.604*u,.604*v,6.14,7.391,.163,m,n=6)
            p.vertical(.604*u,.604*v,7.187,7.397,.188,'Pale stone',n=6)
        p.vertical(0,0,7.021,7.527,.074,'Wrought iron',n=6)
        lathe(p,0,0,[(6.592,.346),(6.661,.322),(6.821,.219),(7.084,.187)],'Dark bronze',9)
        panel(p,0,0,7.343,1.562,1.562,.269,m)
        panel(p,0,0,7.59,1.676,1.676,.106,'Crema')
        if kind=='spire':
            p.vertical(0,0,7.691,9.653,.861,'Old copper',.061,n=8)
            croce(p,0,0,9.619,.577)
            coef=h/10.196
        else:
            pitched(p,0,0,7.691,1.771,1.771,.721,'Red pantile',1)
            croce(p,0,0,8.382,.586)
            coef=h/8.968
    ob=(centre if d>7 else near).finish(p,x,d,level,a)
    ob.name='Campanile • '+kind
    ob.scale=(coef,)*3


basilica_dome(-11.6,13.9,.8,'San Bartolomeo • cupola','Old copper')
basilica_dome(22.4,16.4,.9,'Santa Maria della Vita • cupola','Old copper')
for x,d,h,a,m,kind in [(-22.378,3.126,7.224,.163,'Masonry','torre'),
                       (26.14,-3.53,7.726,.247,'Masonry','tetto')]:
    belfry(x,d,h,a,m,kind)


group('19  •  Orti e cortili')
orchard=Random(16376)
planted=city_parts()
garden_trees=[]
dark_leaf=['243a2d','3b4824','2d533b','38533e']
tree_leaf=['638336','768f36','88a33d','4b702c','63793c','6f993f','a5a845']


def court_tree(p,x,d,h):
    # Broad canopies and slender cypresses in roof-gardens.
    if orchard.random()<.392:
        cypress(p,x,d,level-.01,h,orchard.choice(dark_leaf))
        return
    if -113<d<30 and abs(x)<32:
        garden_trees.append((x,d,h))
        return
    # Keep a broken silhouette on the trees seen between steeples.
    h*=.897
    p.vertical(x,d,level-.047,level+h*.644,h*.024,'Oak',n=5)
    tone=orchard.choice(tree_leaf)
    for j in range(4):
        a=j*2.399+x+d
        r=h*orchard.uniform(.129,.201)
        X,D=move(x,d,a,h*.138,0)
        z=level+h*(.666+.067*j)
        leaf=tone if j%2 else orchard.choice(tree_leaf)
        lathe(p,X,D,[(z-r,r*.231),(z-r*.339,r),(z+r*.538,r*.836),
              (z+r,r*.189)],leaf,7,a)
        for k in (0,1):
            U,V=move(X,D,a+.879-k*1.679,r*.639,0)
            b=z+r*(.102+.49*k)
            lathe(p,U,V,[(b-r*.67,r*.15),(b,r*.571),(b+r*.491,r*.271),
                  (b+r*.613,r*.077)],tree_leaf[(j+3*k)%7] if k else leaf,5,a)


for i,(x,d,w,L) in enumerate(gardens):
    if i==foreground:
        resume(orchard,16376,1220)
        resume(landscape,9156,9687)
        foreground_trees=len(garden_trees)
    n=orchard.randint(2,5)
    for i in range(n):
        u=x+orchard.uniform(-.31,.31)*w
        v=d+orchard.uniform(-.31,.31)*L
        h=orchard.uniform(2.114,4.882)*(.839 if d>14 else 1)
        if abs(u)<4 and -18<v<7:
            h*=.571
        court_tree(planted,u,v,h)
for u,v in patios:
    court_tree(planted,u,v,orchard.uniform(2.861,4.417))
near.finish(planted,0,0,0)


group('20  •  A little red minibus')
surface('TPER red','d62f29',.434,.177,('8d171e',(.913,1.604,1.331),.008))
surface('Coach glass','345064',.269,.491,('101725',(1.246,3.714,.678),.004))
surface('Tyres','262332',.831,texture=('13171a',(2.7,3.81,1.16),.012))
surface('Brake light','fe492b',.317,.211,glow=1.684)


def minibus(x,d,a,k):
    p=city_parts()
    outline=[(-.943,-.224),(-.876,-.283),(.873,-.283),(.947,-.196),
             (.947,.196),(.873,.283),(-.876,.283),(-.943,.224)]
    for z,Z,m,b,t in [(.074,.101,'Tyres',.971,1),(.101,.324,'TPER red',1,1),
                      (.324,.602,'Coach glass',1,.969),(.602,.645,'TPER red',.969,.93),
                      (.645,.69,'Lime',.93,.871)]:
        rings(p,[[(u*f,v*f,H) for u,v in outline] for H,f in ((z,b),(Z,t))],m)
    panel(p,-.164,0,.68,.818,.401,.043,'Seams')
    panel(p,-.259,0,.72,.532,.377,.022,'Lime')
    for s in (-1,1):
        for u in (-.676,-.337,.021,.359,.638):
            panel(p,u,.276*s,.303,.041,.019,.312,'Tyres')
        panel(p,.547,.273*s,.293,.623,.041,.035,'Seams')
        for t in (-1,1):
            u=t*.537-.034
            rail(p,u,.23*s,.116,u,.302*s,.116,.114,'Tyres',12)
            rail(p,u,.301*s,.116,u,.309*s,.116,.063,'Seams',9)
            panel(p,t*.948,.151*s,.159,.027,.097,.061,'Lantern' if t==1 else 'Brake light')
        panel(p,.824,s*.313,.461,.067,.043,.13,'Wrought iron')
        rail(p,.732,.257*s,.589,.816,.317*s,.531,.014,'Wrought iron')
    panel(p,.934,0,.536,.024,.417,.047,'Warm glass')
    panel(p,.948,0,.229,.016,.184,.029,'Pale stone')
    panel(p,.914,0,.438,.011,.022,.241,'Tyres')
    panel(p,-.947,0,.254,.027,.399,.043,'Wrought iron')
    panel(p,.178,-.286,.11,.297,.025,.483,'Coach glass')
    for dx in (-.137,0,.137):
        panel(p,.178+dx,-.293,.11,.024,.027,.463,'Tyres')
    ob=p.draw('Rizzoli • minibus',x,d,level+.024,a)
    ob.scale=(k,)*3


minibus(3.647,1.721,-1.286,1.176)
minibus(-7.178,.694,.094,1.09)
minibus(*avenue(.817,-21.478),run+pi/2,1.16)


group('21  •  Via Rizzoli')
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


def light(x,d,z,h=1.034,a=.037,twin=False):
    p=city_parts()
    lamp_post(p,0,0,.021,h,h*.524,twin)
    p.draw('Bologna • gaslights',x,d,z,a)
    lamp('Bologna • lantern glow',xyz(x,d,z+h*.796),4.37*h,.417,'ffba69')


def cafe(x,d,a,n,tone):
    p=city_parts()
    for i in range(n):
        u=i*3.571
        umbrella(p,u,0,1.612,1.596,tone)
        for j in (-1,1):
            cafe_table(p,u+.071,j*.66,'Teak',True)
    ob=p.draw('Bar • ombrelloni',x,d,level+.012,a)
    ob.scale=(.431,)*3


cafe(-14.717,2.851,-.122,4,'Rosso scuro')
cafe(-6.947,3.057,-.264,2,'Buttercream')
cafe(-4.116,-2.244,.056,3,'Green cloth')
cafe(6.824,3.791,-.614,4,'Buttercream')
for i,(x,d,twin) in enumerate([
        (-21.417,2.643,0),(-15.837,2.127,0),(-9.219,2.647,0),
        (-5.806,5.247,1),(-3.391,2.117,1),(-.827,2.013,0),
        (1.786,2.386,0),(5.883,3.643,1),(10.714,.517,0),
        (15.448,-2.717,0),(-5.17,-2.226,1),(-.158,-2.034,0)]):
    light(x,d,level,1.177 if twin else .961,twin=twin)
for s in (-1,1):
    for v in (-3.031,-9.153,-15.167,-21.17,-27.541,-34.61,-41.03):
        light(*avenue(1.79*s,v),level,.937,run+pi/2,twin=v== -21.17)


# The tricolore at the chamber of commerce and outside the civic arcade.
for x,d,h,a in [(-7.438,6.081,3.18,-2.867),(10.721,1.691,2.942,.317)]:
    p=city_parts()
    p.vertical(0,0,-.046,h,.026,'Wrought iron',.013,n=6)
    p.vertical(0,0,-.043,.281,.084,'Carved stone',.052,n=6)
    p.vertical(0,0,h,h+.09,.034,'Leaf gold',.02,n=6)
    p.draw('Municipio • bandiera',x,d,level)
    tricolour('Bologna • Italia',x,d,level+h-.027,.973,
              ('127350','fff6dc','bc1e2e'),a,vertical=True)


clothes=['e98a36','414761','27665f','e8e1be','a32b31','c24222','6588aa','f7ebda']
faces=Random(1104)
walks=[(x,d,level+.023,n) for x,d,n in [
    (-12.117,2.431,2),(-14.371,3.713,1),(-9.511,3.112,2),(-16.692,3.312,3),
    (-6.421,5.414,2),(-8.124,2.914,2),(-4.771,2.347,1),(-3.111,3.386,3),
    (-2.438,3.547,1),(-1.641,2.437,1),(-.937,2.647,2),(.418,2.767,3),
    (.793,3.19,2),(-4.114,4.591,1),(1.792,6.109,2),(2.144,3.663,1),
    (-3.161,-1.831,1),(-4.248,-3.341,2),(-1.413,-3.547,2),(.681,-2.617,1),
    (2.626,-2.841,2),(6.063,4.174,2),(7.432,4.486,1),(10.314,2.517,3),
    (11.171,.861,2),(-17.713,2.143,2),(-20.784,1.928,2)]]
for i in range(17):
    v=-3.412-i*1.417
    walks.append((*avenue(faces.choice((-1,1))*faces.uniform(1.827,2.129),v),
                  level+.023,faces.choice((1,1,2,2,3))))
strollers('Rizzoli • passeggiata',2614,walks,clothes,.336)


group('22  •  Giardini')
woods=Random(37814)
branches=city_parts()
greens=['1d4329','32612c','49792e','779534','96ae36','bdd149','536e26',
        '748045','6c987a','92b78e','adb04a','376b52','b2b88c','9d9136',
        'd5ac3b','487341','849d39','dbb744']
leaves=Batch([foliage('Plane leaves '+t,t) for t in greens])
shades=[(0,1,2),(1,2,3),(0,11,15),(6,2,4),(0,7,8),(1,15,16),
        (2,16,5),(6,3,10),(1,7,9),(1,2,16),(6,13,14)]


def flush():
    global branches
    branches.draw('Forest canopy • trunks',0,0,0)
    branches=city_parts()
    if leaves.vs:
        leaves.flush('Forest canopy')['breeze']=.342


def crownlet(c,r,h,shade,detail):
    shadow,green,lit=shade
    # An asymmetric heart, with a broken fringe of small leaf sprays.
    rim=[]
    for i in range(7):
        a=2*pi*i/7
        rim.append(c+xyz(r*.539*cos(a),r*.539*sin(a),h*woods.uniform(-.133,.151)))
    bottom=c-up*h*.516
    top=c+up*h*.49
    for i,v in enumerate(rim):
        u=rim[(i+1)%7]
        leaves.face([bottom,u,v],woods.choice((shadow,shadow,green)))
        leaves.face([v,u,top],woods.choice((shadow,green,green,lit)))
    N=31 if detail else 19
    for i in range(N):
        a=i*2.399+woods.uniform(-.213,.241)
        t=woods.uniform(-.717,1.)
        edge=xyz(-sin(a),cos(a),0)
        side=xyz(cos(a),sin(a),0)
        reach=side*r*sqrt(1-t*t)+up*h*t
        bud=c+reach*.416
        point=c+reach*woods.uniform(.897,1.246)
        mid=bud.lerp(point,.547)+up*h*.134
        v=edge*r*woods.uniform(.179,.329)
        tone=woods.choice((green,lit,green) if t>.129 else (green,shadow))
        leaves.face([bud,mid+v,point,mid-v],tone)
        if detail or i%2:
            for s in (-1,1):
                stem=mid+v*s*.394
                tip=point+s*v*woods.uniform(.591,1.114)+up*h*woods.uniform(-.111,.091)
                body=stem.lerp(tip,.416)+up*h*.083
                b=v*woods.uniform(.231,.537)
                leaves.face([stem,body+b,tip,body-b],woods.choice((green,tone,lit)))


def tree(x,d,z,h,spread=1,pine=False,tone=None,fine=False):
    base=Vector((x,d,z-.121))
    fork=base+Vector((woods.uniform(-.037,.049),-.017,.507 if pine else .29))*h
    branches.tube(base,fork,.042*h,'Oak',.023*h,n=5)
    shade=shade_pine if pine else (tone or woods.choice(shades))
    count=(12 if fine else 8) if not pine else (10 if fine else 7)
    for i in range(count):
        t=i*2.399+woods.uniform(-.312,.264)
        k=(i+.5)/count
        radial=spread*woods.uniform(.727,1.167)*(.297 if pine else .226)
        radial*=1.14-.927*k*k
        elevation=(.746+.163*k if pine else .414+.417*k)
        tip=base+Vector((radial*cos(t),radial*sin(t),elevation))*h
        joint=fork.lerp(tip,.474)-up*h*(.037 if pine else .014)
        if i%2 or pine or fine:
            branches.tube(fork,joint,h*.016,'Oak',h*.009,n=4)
            branches.tube(joint,tip,h*.009,'Oak',h*.004,n=4)
        r=h*woods.uniform(.173,.249)
        crownlet(xyz(*tip),r*spread,(.519 if pine else .967)*r,shade,fine)


shade_pine=(0,6,2)


for i,(x,d,h) in enumerate(garden_trees):
    if i==foreground_trees:
        resume(woods,37814,118196)
    tree(x,d,level,h,.83,pine=woods.random()<.207)
    if len(leaves.vs)>81000:
        flush()
if leaves.vs:
    flush()


# A pair of small gardens opposite the portici, linked by an avenue
# of planes. The sand paths divide four raised lawns.
def garden(x,d,a,w,L):
    p=city_parts()
    for s,t in corners:
        panel(p,s*w*.253,t*L*.253,.014,w*.429,L*.451,.023,'Carved stone')
        panel(p,s*w*.253,t*L*.253,.037,w*.409,L*.413,.026,'Evergreen')
        for j in range(3):
            u,v=move(x,d,a,s*(.134+.109*j)*w,t*(.167+.178*(j%2))*L)
            tree(u,v,level+.066,woods.uniform(2.416,4.16),1.073,j==2,fine=True)
    p.draw('Ground cover • giardino',x,d,level,a)


garden(*avenue(-18.147,-24.893),run,9.841,12.714)
garden(-21.174,-7.015,.081,6.274,7.316)
for x,d,h in [(-18.537,-1.861,2.715),(-15.048,-2.412,3.148),
              (-11.817,-2.03,2.741),(-9.819,-3.619,2.418),
              (-5.361,-5.47,2.658),(-3.682,-6.141,1.738),(-1.819,-8.617,1.671),
              (-.72,-8.761,1.52),(-10.781,2.338,2.173),(-15.632,2.138,2.826),
              (14.739,-3.474,2.762),(12.134,-1.226,2.519),
              (8.374,1.096,2.181),(6.711,-2.694,1.923),(6.041,-5.701,2.197)]:
    tree(x,d,level,h,1.067,fine=True)
for i in range(9):
    tree(*avenue(-1.814,-11.031-3.988*i),level,woods.uniform(1.923,2.61),.88)
flush()


group('23  •  Luminaria')
def flood(label,p,power,size,tint,target=None):
    light=lamp(label,p,power,size,tint,target)
    for frame,phase in moments:
        if phase in ('night','dusk'):
            gain=1.634 if phase=='night' else 1.242
            key(light.data,'energy',power*gain*lighting[phase][-1],frame)


# Grazing light under the two rings of corbels and soft amber pools
# on the selenite, from the north-east where the camera is.
for u,v,z,x,y,h,w,tint in [
        (12.473,8.31,1.512,6.311,6,5.613,12,'ffca89'),
        (9.583,1.641,3.741,7,0,7.083,8,'ffd179'),
        (14.476,5.014,11.214,0,0,18.411,23,'ffbc63'),
        (12.677,10.014,25.418,0,0,31.328,14,'ffac54'),
        (11.347,9.731,34.747,-1,0,49.771,27,'ffca8a'),
        (10.737,8.447,57.169,-2,0,68.473,22,'ffc780'),
        (10.388,8.471,76.931,-2,0,88.617,21,'ffbf71'),
        (8.311,9.726,90.851,-2,0,93.311,14,'ffd38e'),
        (3.482,14.516,45.174,-2,0,65.218,14,'ffd99e'),
        (-1.627,27.143,1.217,-8,18,7.157,14,'ffcf89'),
        (-2.474,28.937,15.226,-7,18,23.316,18,'ffba6d'),
        (-2.671,24.438,32.167,-6,17,39.647,21,'ffd899'),
        (8.348,18.418,2.471,4,15,6.741,7,'ffde9a')]:
    flood('Due torri • pilastri',xyz(*site(u,v,z)),w,1.271,tint,xyz(*site(x,y,h)))


for x,d,z,X,D,Z,w,tint in [
        (3.587,.297,1.887,3.723,2.131,.511,5,'ffc987'),
        (-4.064,2.677,13.187,-1.309,4.574,14.108,16,'ffdf9f'),
        (-11.72,9.921,5.281,-11.59,13.072,6.479,24,'ffd280'),
        (-7.364,3.438,.997,-6.133,6.461,2.314,35,'ffd788'),
        (-4.721,4.571,1.43,-5.219,7.019,2.631,21,'ffb548'),
        (-11.713,2.118,.944,-10.341,4.748,2.557,29,'ffbc68'),
        (5.693,2.417,.677,6.314,5.217,2.761,19,'ffa956'),
        (9.613,.577,.718,10.474,2.584,1.976,17,'ffd084'),
        (-.874,5.719,.794,-.157,8.117,2.27,19,'ffb968'),
        (15.617,12.336,1.925,12.931,17.114,3.716,86,'ffd48e'),
        (18.133,13.736,2.437,14.241,17.013,4.427,52,'ffc878'),
        (3.216,17.713,3.834,6.711,22.447,3.731,46,'ffca84'),
        (-19.336,-3.141,2.71,-21.971,2.718,6.16,73,'ffd19d'),
        (-13.731,-3.117,1.914,-15.187,-1.631,.27,12,'ffc171')]:
    flood('Portici • stone wash',xyz(x,d,z),w,1.942,tint,xyz(X,D,Z))
for x,d in [(-15.014,5.132),(-10.928,4.531),(-5.699,7.463),
            (-.469,8.872),(6.511,6.086),(10.263,3.496)]:
    flood('Portici • galleries',xyz(x,d,level+.426),5.14,.451,'ffa942')


group('24  •  Dal centro ai colli')
# Bearings from the towers: San Domenico 197°, Villa Aldini 222°, San Petronio 243°, San Luca 247°,
# Palazzo d'Accursio 270°, San Francesco 274°. The miniature squeezes them into the frame in this order.
bd.air(evening='b3a2ba',day='a2bfe0')
centro=bd.City('Bologna',1088,start=12.7,near=24,far=104,top=.434,level=level-.03,turn=.66,shrink=.4,
               cell=(12.6,10.2),storey=.8,pitch=.64,street=.52,warp=.2,haze=(.02,.27),sky=.07)
guardia=(11.6,84.)
osservanza=(-12.5,82.)
bosco=(-30.,75.)
for x,d,r,h,l in [(*guardia,9.5,3.3,7.5),(guardia[0]+11.5,guardia[1]-7,9.,1.2,7.),(guardia[0]-15,guardia[1]+9,12.,.9,8.),
                  (*osservanza,8.5,1.7,7.),(osservanza[0]+2,osservanza[1]+13,18.,.8,8.),(*bosco,10.,2.1,7.),
                  (bosco[0]-10,bosco[1]+15,18.,1.2,9.),(48.,92.,15.,.8,9.)]:
    centro.hill(x,d,r,h,l)


def lift(x,d):
    return centro.ground(x,d)-centro.base(d)


def stand(name,parts,x,d,turn=0.,**look):
    centro.put(parts,x,d,turn,name=name,**look)


def at(u,top):
    return centro.spot(u,top)


def torre(h,w,setback=False):
    """A family tower of the twelfth century: selenite foot, bare brick, a few loopholes."""
    p=city_parts()
    k=.86*h if setback else h
    frieze(p,0,0,[(0,w*1.14,w*1.14),(.07*h,w*1.1,w*1.1)],'Selenite')
    frieze(p,0,0,[(.07*h,w,w),(k,w*.92,w*.92)],'Masonry')
    if setback:
        frieze(p,0,0,[(k,w*.7,w*.7),(h,w*.68,w*.68)],'Masonry')
    for i in range(4):
        for j in range(9):
            for u in (-.3,.28):
                bd._pane(p,0,0,i*pi/2,(.507-.04*j/9)*w,u*w,(.12+.08*j)*h,.07*w,.07*w,'Embrasure')
        bd._pane(p,0,0,i*pi/2,.5*w,-.05*w,(.31+.12*i)*h,.16*w,.065*h,'Embrasure',True)
    return p


def merlons(p,x,y,z,w,l,size,m):
    for i in range(4):
        span,out=(w,l/2) if i%2==0 else (l,w/2)
        n=max(2,round(span/size/2))
        for j in range(n):
            u,v=move(x,y,i*pi/2,((j+.5)/n-.5)*span,-out+.3*size)
            p.block(u,v,z+.6*size,size,size,1.2*size,m)


def palazzo(w,l,h,tower,wide,clock):
    """A fortified brick palace with its bell or clock tower on the front."""
    p=city_parts()
    p.block(0,0,h/2,w,l,h,'Masonry')
    p.block(0,0,h*.99,w*1.03,l*1.05,.1*h,'Rosso scuro')
    merlons(p,0,0,h*1.03,w*1.03,l*1.05,.17,'Masonry')
    frieze(p,0,.05*l,[(h,w*.9,l*.8),(h*1.2,w*.55,.05)],'Red pantile')
    for k,(span,out) in enumerate([(w,l/2),(l,w/2),(w,l/2),(l,w/2)]):
        n=round(span/.62)
        for i in range(n):
            bd._pane(p,0,0,k*pi/2,out+.012,((i+.5)/n-.5)*span,.52*h,.26,.34*h,'honey' if (i+k)%3==1 else 'smoke',True)
            bd._pane(p,0,0,k*pi/2,out+.012,((i+.5)/n-.5)*span,0,.36,.34*h,'Embrasure',True)
    q=bd.tower(tower,wide,wall='Masonry',trim='Terracotta',head='dome' if clock else 'pyramid',
               cap='zinc' if clock else 'Red pantile',share=.8 if clock else .9,clock=clock)
    return join(p,q,-.2*w,-.5*l+.45*wide)


def san_francesco():
    """Gothic choir with its flying buttresses towards the viewer, two campanili beside it."""
    p=city_parts()
    p.block(0,3.6,1.45,2.3,7.2,2.9,'Masonry')
    p.block(0,3.6,.85,4.5,7.2,1.7,'Masonry')
    for w,z,h in [(2.4,2.9,1.),(4.6,1.7,.5)]:
        frieze(p,0,3.6,[(z,w*1.04,7.3),(z+h,.04 if w<4 else 2.2,7.2)],'Red pantile')
    lathe(p,0,0,[(0,2.35),(1.45,2.35)],'Masonry',14)
    lathe(p,0,0,[(1.45,2.45),(1.95,1.25)],'Red pantile',14)
    lathe(p,0,0,[(0,1.2),(2.9,1.2)],'Masonry',14)
    lathe(p,0,0,[(2.9,1.28),(3.8,.04)],'Red pantile',14)
    for i in range(9):
        a=pi+(i+.5)*pi/9
        u,v=cos(a),sin(a)
        p.tube((2.4*u,2.4*v,1.5),(1.24*u,1.24*v,2.65),.085,'Pale stone',n=4)
        p.vertical(2.44*u,2.44*v,0,1.9,.14,'Pale stone',.1,n=4)
        a+=pi/18
        u,v=cos(a),sin(a)
        if i<8:
            lathe(p,2.35*u,2.35*v,[(0,.42),(.95,.42),(1.25,.03)],'Masonry',7)
            bd._pane(p,0,0,a+pi/2,1.21,0,1.95,.24,.75,'Warm glass' if i%2 else 'smoke',True)
    for x,y,h,w in [(2.,2.6,6.6,.92),(2.1,1.2,4.6,.66)]:
        join(p,bd.tower(h,w,wall='Masonry',trim='Terracotta',head='pyramid',cap='Red pantile',share=.86,clock=False),x,y)
    return p


def convento(w,church_at,bell):
    """San Michele in Bosco: long pale wings, a white church front and a slim campanile."""
    p=city_parts()
    p.block(0,0,.75,w,1.7,1.5,'Crema')
    frieze(p,0,0,[(1.5,w*1.02,1.8),(1.95,w*.86,.05)],'Red pantile')
    for j in (0,1):
        for i in range(round(w/.5)):
            bd._pane(p,0,0,0,.862,((i+.5)/round(w/.5)-.5)*w,.22+.68*j,.2,.36,'honey' if (3*i+j)%5==0 else 'smoke')
    p.block(church_at,-.5,1.,1.9,3.4,2.,'Peach')
    polygon(p,[(church_at-1.,2.),(church_at+1.,2.),(church_at,2.65)],-2.24,.16,'Lime')
    p.block(church_at,-2.22,1.,2.,.08,2.,'Lime')
    bd._pane(p,church_at,0,0,2.27,0,0,.42,.9,'Oak',True)
    p.add([(church_at+u,y,z) for y in (-2.2,1.2) for u,z in [(-1.02,2.),(0,2.64),(1.02,2.)]],[(0,1,4,3),(1,2,5,4)],'Red pantile')
    return join(p,bd.tower(bell,.72,wall='Terracotta',trim='Pale stone',head='pyramid',cap='Old copper',share=.78,clock=False),church_at+1.5,.6)


def villa_aldini():
    """Napoleonic villa on the Osservanza hill, eight Ionic columns under a pediment."""
    p=city_parts()
    for w,l,h,y,m in [(6.8,1.7,1.25,.3,'Albicocca'),(3.1,2.4,1.75,0,'Albicocca')]:
        p.block(0,y,h/2,w,l,h,m)
        p.block(0,y,h,w*1.03,l*1.06,.1,'Lime')
        frieze(p,0,y,[(h+.05,w,l),(h+.36,w*.6,.05)],'Red pantile')
    for s in (-1,1):
        for i in range(3):
            for z in (.16,.74):
                bd._pane(p,0,0,0,.56,s*(1.85+.56*i),z,.2,.36,'smoke' if i%2 else 'honey')
    p.block(0,-1.5,.1,3.,.9,.2,'Pale stone')
    for i in range(8):
        p.vertical((i-3.5)*.38,-1.72,.2,1.5,.07,'Lime',n=6)
        if i%2:
            bd._pane(p,0,0,0,1.21,(i-4)*.38,.24,.22,.8,'Warm glass')
    p.block(0,-1.5,1.57,3.05,.9,.16,'Lime')
    polygon(p,[(-1.55,1.65),(1.55,1.65),(0,2.2)],-1.93,.95,'Lime')
    return p


def rotonda():
    """Santo Sepolcro among the seven churches of Santo Stefano: a brick octagon and its neighbours."""
    p=city_parts()
    lathe(p,0,0,[(0,1.7),(1.5,1.7)],'Masonry',8,pi/8)
    lathe(p,0,0,[(1.5,1.8),(2.1,.8)],'Red pantile',8,pi/8)
    lathe(p,0,0,[(2.05,.78),(2.6,.78)],'Masonry',8,pi/8)
    lathe(p,0,0,[(2.6,.86),(3.1,.04)],'Red pantile',8,pi/8)
    join(p,bd.church(4.4,spires=0,wall='Masonry',trim='Terracotta',roof='Red pantile',nave=.9),2.7,.6)
    return join(p,bd.tower(4.6,.8,wall='Masonry',trim='Terracotta',head='pyramid',cap='Red pantile',share=.86,clock=False),1.6,2.2)


def chiesa(h,bell=None,*,wall='Masonry',nave=.95,**look):
    """A brick church without towers in front, its campanile beside the choir."""
    p=bd.church(h,spires=0,wall=wall,trim='Terracotta',roof='Red pantile',nave=nave,pointed=False,**look)
    if bell:
        join(p,bd.tower(bell,.15*bell,wall=wall,trim='Terracotta',head='pyramid',cap='Red pantile',share=.84,clock=False),.24*h,.36*h)
    return p


# The great church and its square, the two domes near the towers. San Petronio's
# campanile stands behind the nave, on the far flank near the choir.
p=city_parts()
p.block(13.4,19.4,level-.1,23.,13.,.1,'Piazza')
p.draw('Piazza Maggiore • crescentone',0,0,0)
centro.reserve(*move(*petronio,church,0,7.2),10.4,18.,church)
centro.reserve(-11.6,13.9,5.,5.6,-.291)
centro.reserve(22.4,16.4,5.4,6.,-.291)
stand('San Petronio • campanile',bd.tower(8.5,1.12,wall='Masonry',trim='Terracotta',head='dome',cap='Lead',share=.86,clock=False),
      *move(*petronio,church,4.5*grand,12.9*grand),church,haze=.05,flood=.3)
stand('Palazzo Re Enzo',palazzo(6.4,4.6,2.3,6.4,1.05,False),20.2,12.2,.62,haze=.02,flood=.25)
stand("Palazzo d'Accursio",palazzo(8.6,5.2,2.7,7.4,1.3,True),22.4,27.,-.7,haze=.05,flood=.3)
stand('Torre Prendiparte',torre(8.6,1.3,True),24.6,11.6,.5,haze=.02,flood=.3)
stand('Torre Azzoguidi',torre(8.8,1.1),28.4,14.2,.4,haze=.02,flood=.3)
stand('San Pietro',chiesa(7.6,10.2),31.6,20.,-.5,haze=.04,flood=.3)
stand('Torre Galluzzi',torre(4.7,1.1),*at(-4.7,.5),.5,haze=.08,flood=.3)
stand('Santo Stefano',rotonda(),-27.4,17.4,.3,haze=.03,flood=.35,scale=1.45)
stand('San Giovanni in Monte',chiesa(6.6,6.4,crossing='dome',cap='zinc'),*at(-19.4,.503),.6,haze=.08,flood=.3)
stand('San Domenico',chiesa(7.2,7.6,nave=1.15),*at(-7.2,.492),.9,haze=.1,flood=.35)
stand('San Procolo',chiesa(4.6,4.6),*at(-14.6,.478),.4,flood=.25)
stand('San Paolo',chiesa(5.,None,crossing='dome',cap='Red pantile'),*at(-2.6,.472),.5,flood=.25)
stand('San Francesco',san_francesco(),*at(16.4,.486),-.66,haze=.1,flood=.35,scale=.9)
stand('San Salvatore',chiesa(5.2,4.4),*at(8.6,.471),-.4,flood=.25)
stand('Stadio Dall’Ara',bd.stadium(8.,6.2,1.1,masts=0,tone='c4805e',roof='e6d3bb'),*at(18.6,.4545),.3)
stand('Torre di Maratona',bd.tower(4.4,.62,wall='Masonry',trim='Terracotta',head='merlons',share=.94,clock=False),*at(16.9,.452),.3,flood=.3)
stand('San Michele in Bosco',convento(8.6,1.4,4.6),*bosco,.12,haze=.14,flood=.35,scale=.8,sink=.2)
stand('Villa Aldini',villa_aldini(),*osservanza,.1,haze=.12,flood=.4,scale=.9,sink=.2)
centro.reserve(bosco[0],bosco[1]-4.4,8.,5.)      # lawns below, so that both fronts look over the city
centro.reserve(osservanza[0],osservanza[1]-5.,7.4,6.6)
stand('Osservanza',chiesa(3.,3.4,wall='Crema'),osservanza[0]+7.6,osservanza[1]+5,.6,haze=.2,flood=.25)
stand('San Luca',basilica,*guardia,-.2,haze=.13,flood=.45,scale=.9,clear=.6,sink=.25)

# The portico of San Luca climbs from the Meloncello arch, on the right, up to the forecourt.
def porticato(points,bay=.62):
    p=city_parts()
    way=bd._walk(points,bay)
    for (x,d,*_),(X,D,*_) in zip(way,way[1:]):
        a,L=atan2(D-d,X-x),hypot(X-x,D-d)
        z,Z=centro.ground(x,d),centro.ground(X,D)
        u,v=-sin(a)*.17,cos(a)*.17
        def wall(s,h0,h1,m):
            p.face([(x+s*u,d+s*v,z+h0),(X+s*u,D+s*v,Z+h0),(X+s*u,D+s*v,Z+h1),(x+s*u,d+s*v,z+h1)][::-s],m)
        wall(-1,-.5,.62,'Peach')
        wall(1,-.5,.62,'Peach')
        p.face([(x+1.35*u,d+1.35*v,z+.56),(x,d,z+.76),(X,D,Z+.76),(X+1.35*u,D+1.35*v,Z+.56)],'Old tiles')
        p.face([(x-1.35*u,d-1.35*v,z+.56),(X-1.35*u,D-1.35*v,Z+.56),(X,D,Z+.76),(x,d,z+.76)],'Old tiles')
        # The dark opening of the arch, towards the viewer.
        s=-1 if v>0 else 1
        arc=[(.2,.04),(.8,.04),(.8,.3),(.68,.44),(.5,.49),(.32,.44),(.2,.3)]
        p.face([(x+(X-x)*t+1.08*s*u,d+(D-d)*t+1.08*s*v,z+(Z-z)*t+h) for t,h in arc][::-s],'Embrasure')
    bd.put(p,'Portico di San Luca',0,0,0,haze=.13)


salita=[(guardia[0]+1.9,guardia[1]-2.4),(guardia[0]+4.3,guardia[1]-3.2),(guardia[0]+6.2,guardia[1]-6.8),
        (guardia[0]+9.6,guardia[1]-7.6),(guardia[0]+12.4,guardia[1]-11.6),(guardia[0]+16.,guardia[1]-13.)]
for (x,d),(X,D) in zip(salita,salita[1:]):
    centro.reserve((x+X)/2,(d+D)/2-1.,hypot(X-x,D-d)+1.4,3.4,atan2(D-d,X-x))
porticato(salita)


def vigna(quad,m,look):
    """Rows of vines that follow the slope."""
    p=centro.batch(sum(q[1] for q in quad)/4)
    leaf=centro.rng.choice(vines)
    n=9
    for i in range(n):
        t=(i+.5)/n
        a,b=[tuple(quad[j][k]+(quad[l][k]-quad[j][k])*t for k in (0,1)) for j,l in ((0,1),(3,2))]
        row=[(a[0]+(b[0]-a[0])*j/4,a[1]+(b[1]-a[1])*j/4) for j in range(5)]
        for (x,d),(X,D) in zip(row,row[1:]):
            z,Z=centro.ground(x,d),centro.ground(X,D)
            w=.1
            p.face([(x-w,d,z),(x,d,z+.24),(X,D,Z+.24),(X-w,D,Z)],leaf)
            p.face([(x+w,d,z),(X+w,D,Z),(X,D,Z+.24),(x,d,z+.24)],leaf)


vines=[bd._matter(t,centro.haze,centro.sky,shade=.8,grain=2.) for t in ('6d8a3c','536f35')]
centro._field=vigna
centro.avenue([(-6.4,17.),(-8.4,30.),(-10.6,46.),(-11.6,60.),(-12.2,72.)],1.7)          # Via d'Azeglio, San Mamolo
centro.avenue([(15.4,30.),(17.8,44.),(19.4,58.),(guardia[0]+15.,guardia[1]-14.5)],1.6)  # Via Saragozza
centro.avenue([(-60.,55.),(-30.,60.),(0.,63.),(30.,60.),(60.,54.)],2.2,lamps=False)     # the ring of viali
mosaic=Random(47)


def quartieri(x,d):
    if hypot(x-9,d-22)<11:
        return 'old'
    if lift(x,d)>.42:
        near_top=min(hypot((x-a)/1.3,d-b) for a,b in (guardia,osservanza,bosco))
        if near_top<4.6:
            return 'copse'
        return mosaic.choice(('copse','copse','villas','field','field'))
    if d<56:
        return mosaic.choice(('quarter','quarter','old'))
    return 'villas' if d>66 else 'quarter'


centro.fill(kinds=quartieri,where=lambda x,d: not (8<x<24 and d<17),
            walls=('d98a5f','c8643f','e6b26e','efcf9a','b9573c','e5a07a','d7b48a'),
            roofs=('b4603f','a2523a','c47650','8f4a36','bd6b49'),floors=(3,3,4),
            rise=.17,roof=('hip','hip','gable'),old=('hip','gable','hip'),lamps=6,lit=.34,cypress=.14,pines=.06,
            crops=('8c9a55','a2a660','7d9150'),lawn='74884e',leafy=.8)
centro.stats()


def plane(name,tops,d,foot,make=bd.hills,**look):
    """A plane of hills from (u, top) points of its skyline."""
    return make(name,[(u,(foot-t)*centro.lens.rise) for u,t in tops],d=d,foot=foot,**look)


plane('Paderno',[(-31,.409),(-23,.408),(-18.5,.4045),(-15.5,.411),(-13,.4125),(-9.6,.4085),(-6.5,.4135),(-3.5,.416),(-.5,.413),(2.6,.4155),(6.6,.4085),(10.4,.4095),(12.6,.4165),
      (15,.4235),(17.4,.4165),(20,.4125),(31,.408)],114,.4365,haze=.13,seed=3,lights=60,woods=('466340','7f8d4c'))
plane('Monte Adone',[(-31,.4),(-24,.396),(-21.4,.3895),(-20.2,.3885),(-19.4,.397),(-16,.403),(-12.4,.3985),(-9,.4055),(-5.6,.4025),(-2.6,.4075),(1.4,.4065),(4.4,.401),(8.4,.3985),(11.4,.404),
      (14,.4125),(16.6,.409),(19.2,.3995),(22.6,.403),(31,.398)],134,.432,haze=.25,seed=5,rugged=.42,soft=False,woods=('48664c','7a8a5a'),lights=24)
plane('Monte Sole',[(-31,.39),(-22,.392),(-18.4,.3855),(-16.6,.3895),(-14.4,.3895),(-12.7,.3795),(-11.9,.381),(-11.1,.3775),(-9.6,.387),(-7,.3935),(-3,.397),(1,.3955),(4.6,.3915),(8,.3945),
      (11.4,.3875),(13.4,.392),(16.4,.3935),(19.4,.387),(23,.391),(31,.388)],156,.427,make=bd.mountains,haze=.36,seed=8,rugged=.55,treeline=.95)
plane('Corno alle Scale',[(-31,.386),(-20,.386),(-14,.3855),(-8.8,.3815),(-7,.3745),(-5.7,.3685),(-4.7,.372),(-3.2,.3795),(-1.2,.3845),(.2,.3815),(1.2,.3755),(2.6,.3655),(3.3,.3675),(4.8,.377),
      (7.4,.384),(12,.3845),(14.6,.38),(16.2,.3745),(17.4,.38),(20.4,.385),(31,.386)],186,.421,make=bd.mountains,haze=.3,sky=.1,snow=2.15,rugged=.85,treeline=.5,rock=('7c8297','565c74'),seed=11)

"""Lublin • the western approach to the Old Town.

Local u follows the old line of the walls towards the cathedral.
v goes from Plac Łokietka between the two gates and up Bramowa.
"""
from math import hypot, radians
from random import Random
from city_districts import District
from city_kit import city_paving, roof_trim
from city_plots import Plots, fit_plot
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers, tricolour
from hillside import TreeSpan, aim_camera, foliage, key, lighting, moments

incline=10.71
distance=219.457
eye=xyz(0,-distance*cos(radians(incline)),4.286+distance*sin(radians(incline)))
aim_camera(eye,incline,sky_distance=480)
import backdrop as bd

gate=(-.381,.423)
axis=radians(-16.33)
plots=Plots()


def move(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v,d+sin(a)*u+cos(a)*v


def skip(rng,n):
    """Pass over the numbers of houses and trees that have gone, so that the rest stay as they are."""
    rng.getrandbits(32*n)


def site(u,v,z=0):
    return *move(*gate,axis,u,v),z


def draw(p,name,u=0,v=0,z=0,a=0):
    ob=p.draw(name,*site(u,v,z),axis+a)
    for i in getattr(p,'copper_caps',()):
        ob.data.polygons[i].use_smooth=True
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


def bond(name,light,dark,w,h,stone=False):
    m=city_bond(surface(name,light,.742,texture=(dark,(2.212,2.023,2.416),.021)),
                stone,course=h if name.endswith(' tile') else None)
    tex=next(n for n in m.node_tree.nodes if n.type=='TEX_BRICK')
    tex.inputs['Brick Width'].default_value=w
    tex.inputs['Row Height'].default_value=h
    return m


pavement=.046
def patch(p,x,y,offset,w,L,m):
    # Inlaid stripes and stone borders sit a fraction above the paving.
    z=pavement+.052*offset
    p.add([(x+s*.5*w,y+t*.5*L,z) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],m)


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
surface('Lantern','ffe291',.337,glow=3.418)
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
surface('Dial','fffde6',.477,.046,('e1ddb8',(.931,.838,.834),.007),glow=.891)
surface('Enamel','27242c',.486,.284,('17131d',(.641,.959,1.841),.009))
surface('Zinc','718496',.437,.546,('324361',(.866,1.977,.941),.011))
surface('Copper seam','375a53',.517,.431,('1c393e',(.842,.946,.434),.012))
surface('Fresh copper','7fb39e',.514,.476,('448373',(.671,.743,.143),.021))
surface('Bone white','fffbef',.673,texture=('e3d1ae',(.934,1.312,.694),.018))
surface('Ivory','feefc9',.687,texture=('dfc081',(1.416,1.617,.719),.017))
surface('Putty','c6ac8a',.76,texture=('9c774e',(.921,.714,.825),.024))
surface('Basalt','756e68',.742,texture=('413c42',(.864,.771,1.841),.027))
surface('Limewash','f3e6d0',.714,texture=('cac0aa',(.837,.721,1.691),.016))
surface('Charcoal','854535',.646,texture=('623131',(.834,1.771,3.133),.013))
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
bond('Fieldstone','b69b83','856759',.474,.193,True)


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


def bulb(p,x,y,z,profile,top,rib,r,h,n=16):
    rows=[(z+h*t,w*r) for t,w in profile]
    first=len(p.fs)
    lathe(p,x,y,rows,top,n*2,pi/n)
    if not hasattr(p,'copper_caps'):
        p.copper_caps=[]
    p.copper_caps.extend(range(first,len(p.fs)-2))
    for i in range(n):
        a=pi*(2*i+1)/n
        u,v=cos(a),sin(a)
        for (Z,R),(H,W) in zip(rows,rows[1:]):
            rail(p,x+u*(R+.006*r),y+v*(R+.006*r),Z,
                 x+u*(W+.006*r),y+v*(W+.006*r),H,.014*r,rib,5)


group('09  •  Przedbramie')
def ground(i,j):
    # The setts end behind the houses along the walls, where the lanes of the far city begin.
    x=(i-70)*.83
    end=13.3-.293*min(x,30)+.7*max(0,x-30)
    return xyz(x,-123+(123+end)*j/150,0)


grid_mesh('Grouted joints',140,150,ground,'Setts')


def arcade(p,x,y,r,z,w,h,L,m):
    vault(p,x,y,z,r,r,w,h,L,m,18)
    for side in (-1,1):
        panel(p,x+side*(r*.5+w*.25),y+L/2,-.081,w*.5-r,L,z+.081,m)
    archivolt(p,x,y-.071,z,r,r,.167,.116,'Brick trim',18)
    for i in range(17):
        t=(i+.5)*pi/17
        rail(p,x+r*cos(t),y-.079,z+r*sin(t),
             x+(r+.166)*cos(t),y-.079,z+(r+.166)*sin(t),.013,'Dark vermilion',4)
    for s in (-1,1):
        panel(p,x+s*(r+.077),y-.051,0,.147,.053,z,'Ochre red')
        panel(p,x+s*(r+.124),y-.043,z-.071,.231,.137,.071,'Limestone')


def loophole(p,x,y,z,w=.107,h=.347):
    pane(p,x,y-.017,z,w,h,'Recess')
    panel(p,x,y-.027,z-.043,w+.087,.113,.051,'Brick trim')


p=city_parts()
# Two open arches. There is sky over the short neck between the outer
# barbican and the brick gatehouse, and a clear line of sight to the lane.
outer=-4.741
arcade(p,.146,outer,.807,1.084,4.157,3.366,.641,'Portal brick')
panel(p,-2.057,outer+.321,-.079,.307,.642,3.447,'Portal brick')
for s in (-1,1):
    panel(p,s*1.884,-3.034,-.091,.527,2.144,3.451,'Portal brick')
    panel(p,s*1.844,-3.413,3.257,.711,2.776,.173,'Gate brick')
    panel(p,s*1.859,-3.378,.031,.621,2.667,.317,'Fieldstone')
    for j in range(4):
        v=-4.117+.537*j
        panel(p,s*1.941,v,3.319,.396,.339,.356,'Gate brick')
        panel(p,s*1.943,v,3.629,.426,.384,.063,'Brick cap')
    # Battered buttresses under the projecting half-round turrets.
    x=s*1.961
    rings(p,[[(x+u*w,outer-.153+v*L,z)
              for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
             for z,w,L in [(-.116,.431,.517),(.591,.381,.497),(2.961,.261,.143)]],
          'Gate brick')
    panel(p,x,outer-.164,-.074,.887,1.121,.386,'Fieldstone')
    panel(p,x,outer-.167,.281,.933,1.161,.093,'Pale stone')
    for j in (0,1):
        loophole(p,s*1.333,outer,1.046+j*.844,.082,.246)
panel(p,0,outer+.024,3.229,4.467,.569,.204,'Gate brick')
for j in range(-4,5):
    u=.487*j
    panel(p,u,outer+.081,3.327,.296,.461,.349,'Portal brick')
    panel(p,u,outer+.081,3.644,.363,.519,.069,'Brick cap')
for j in (-1,0,1):
    x=j*1.959
    r=.387 if j else .481
    lathe(p,x,outer,[(2.816,r*.371),(2.911,r*.631),(3.144,r*.789),
          (3.319,r),(3.827,r)],'Gate brick',14)
    p.vertical(x,outer,3.797,3.914,r+.046,'Brick trim',n=14)
    p.vertical(x,outer,3.91,4.033,r+.079,'Dark vermilion',.087,n=14)
    loophole(p,x,outer-r,3.371,.096,.304)
    for t in (-1,1):
        X=x+t*r*.757
        Y=outer-r*.654
        p.vertical(X,Y,3.369,3.693,.047,'Recess',n=5)
draw(p,'Brama • przedbramie')

# Small devotional painting beneath a pitched copper canopy.
p=city_parts()
panel(p,0,0,2.147,.717,.159,.884,'Chestnut')
pane(p,0,-.083,2.22,.611,.734,'Smalt')
for s in (-1,1):
    panel(p,s*.317,-.084,2.169,.027,.027,.837,'Leaf gold')
    panel(p,0,-.084,2.581+.391*s,.661,.029,.033,'Leaf gold')
rail(p,0,-.091,2.734,0,-.112,2.734,.131,'Leaf gold',14)
polygon(p,[(-.181,2.289),(.161,2.289),(.101,2.637),(0,2.733),(-.113,2.604)],
        -.123,.06,'Bone white')
oval(p,0,-.134,2.731,.061,.041,.081,'Putty',7)
for s in (-1,1):
    rail(p,0,-.131,2.971,s*.431,-.131,2.841,.047,'Turret copper')
draw(p,'Brama • kapliczka',0,outer-.164)

group('10  •  Brama Krakowska')
p=city_parts()
arcade(p,0,-2.143,.843,1.143,4.307,2.561,4.286,'Gate brick')
panel(p,0,0,2.517,4.303,4.279,4.014,'Gate brick')
for z,w,h,m in [(3.239,4.376,.124,'Brick trim'),(3.381,4.334,.093,'Amber tile'),
                 (6.239,4.387,.112,'Brick trim'),(6.34,4.531,.129,'Gate brick'),
                 (6.461,4.649,.101,'Ochre red')]:
    panel(p,0,0,z,w,w,h,m)
frieze(p,0,0,[(6.513,4.786,4.786),(6.876,3.716,3.716)],'Sienna tile')
for u in (-1,1):
    for v in (-1,1):
        rail(p,u*2.379,v*2.379,6.533,u*1.861,v*1.861,6.876,.042,'Brick cap')
# Soot-darkened headers form a net of diagonal diamonds in the upper wall.
for j in range(22):
    z=3.537+.117*j
    for i in range(-9,10):
        x=i*.219+(j%2)*.109
        if (2*i+j+j%2)%10==0 or (2*i-j+j%2)%10==0:
            pane(p,x,-2.143,z,.113,.09,'Charcoal')
for s in (-1,1):
    x=s*.816
    for i in range(2):
        z=4.033+1.214*i
        archivolt(p,x,-2.223,z+.522,.189,.147,.079,.089,'Ochre red',7)
        shutter(p,x,-2.143,z,.364,.661,i==0 and s>0)
    panel(p,x,-2.147,1.777,.093,.141,.357,'Gate brick')
for j in (-1,0,1):
    loophole(p,1.774*j,-2.147,4.346,.081,.369)
draw(p,'Brama • mur z zendrówki')

for s in (-1,1):
    p=city_parts()
    for x,z in [(-1.23,2.744),(-.331,4.416),(.948,3.311),(1.173,5.639)]:
        loophole(p,x,0,z,.093,.417)
    shutter(p,-.641,0,5.274,.371,.674)
    draw(p,'Brama • strzelnice',s*2.157,0,0,s*pi/2)

group('11  •  Zegar i hełm')
def dial(p,z):
    for r,d,m in [(.613,.073,'Pale stone'),(.559,.109,'Enamel'),
                  (.514,.136,'Dial'),(.359,.144,'Enamel'),(.337,.151,'Dial')]:
        rail(p,0,-.018,z,0,-d,z,r,m,32)
    # Black Roman hours between the two concentric iron rings.
    for j,numeral in enumerate(['XII','I','II','III','IV','V','VI','VII',
                                 'VIII','IX','X','XI']):
        a=j*pi/6
        for i,c in enumerate(numeral):
            x=(i-(len(numeral)-1)*.5)*.061
            for t in ((0,) if c=='I' else (-1,1)):
                offset=x+(.029*t if c=='X' else 0)
                top=x-.029*t
                rail(p,.37*sin(a)+offset*cos(a),-.156,z+.37*cos(a)-offset*sin(a),
                     .49*sin(a)+top*cos(a),-.156,z+.49*cos(a)-top*sin(a),.011,'Enamel',4)
    # Minute hand at ten past, with the hour hand one sixth of the way to XI.
    for a,length in ((-11*pi/36,.271),(pi/3,.404)):
        rail(p,-.083*sin(a),-.177,z-.083*cos(a),
             length*sin(a),-.177,z+length*cos(a),.023,'Enamel',5)
    rail(p,0,-.151,z,0,-.206,z,.043,'Leaf gold',9)


p=city_parts()
lathe(p,0,0,[(6.681,2.213),(6.944,2.047),(9.304,2.047)],'Limewash',8,pi/8)
for z,r,h,m in [(6.841,2.219,.111,'Lime'),(6.944,2.084,.091,'Pale stone'),
                (9.21,2.117,.109,'Pale stone'),(9.287,2.204,.113,'Lime'),
                (9.4,2.267,.101,'Bone white')]:
    lathe(p,0,0,[(z,r),(z+h,r)],m,8,pi/8)
# Patinated copper ribs run uninterrupted from the square eaves to the
# lantern. A lower skirt rolls up into the convex cap.
bulb(p,0,0,9.453,[(0,.977),(.104,1.016),(.211,.961),(.327,.774),
     (.557,.51),(.773,.364),(.943,.297),(1,.317)],
     'Turret copper','Copper seam',2.141,1.113,16)
p.vertical(0,0,10.484,10.642,.677,'Sheet copper',n=12)
p.vertical(0,0,10.611,10.707,.59,'Pale stone',n=12)
p.vertical(0,0,10.691,11.297,.261,'Recess',n=8)
for i in range(8):
    a=(i+.5)*pi/4
    x=.484*cos(a)
    y=.484*sin(a)
    p.vertical(x,y,10.674,11.307,.073,'Old copper',n=6)
    p.vertical(x,y,11.179,11.29,.103,'Fresh copper',n=6)
p.vertical(0,0,11.253,11.364,.604,'Sheet copper',n=12)
bulb(p,0,0,11.331,[(0,1),(.171,.867),(.444,.731),(.683,.514),
     (.943,.167),(1,.143)],'Fresh copper','Sheet copper',.571,.526,10)
p.vertical(0,0,11.783,12.259,.027,'Wrought iron',n=6)
oval(p,0,0,11.913,.124,.124,.137,'Leaf gold',8)
for i in (-1,1):
    rail(p,0,0,12.236,.167*i,0,12.106,.017,'Leaf gold')
    rail(p,.167*i,0,12.103,.119*i,0,12.227,.019,'Leaf gold')
draw(p,'Brama • miedziany hełm')
for i in (0,1,2,3,4,6,7):
    a=i*pi/4
    p=city_parts()
    shutter(p,0,0,7.227,.526,.926,i in (0,1,3))
    archivolt(p,0,-.106,7.953,.312,.257,.073,.129,'Pale stone',8)
    if i in (0,4):
        dial(p,8.726)
        panel(p,0,-.227,7.026,1.474,.649,.146,'Limestone')
        for j in range(-5,6):
            p.vertical(j*.129,-.517,7.124,7.627,.019,'Wrought iron',n=5)
        for h in (7.231,7.539,7.617):
            panel(p,0,-.521,h,1.377,.054,.034,'Wrought iron')
            for s in (-1,1):
                panel(p,s*.641,-.253,h,.046,.519,.036,'Wrought iron')
    draw(p,'Brama • balkon zegarowy',*move(0,0,a,0,-1.893),0,a)

group('12  •  Kamienice')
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

houses=Random(1514)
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


def balcony(p,x,y,z,w,spacing=.119):
    panel(p,x,y-.163,z-.091,w+.119,.475,.087,'Limestone')
    for i in range(3):
        d=i*.146+.087
        panel(p,x,y-.377,z+d,w,.037,.032,'Wrought iron')
        for s in (-1,1):
            panel(p,x+s*(w/2-.015),y-.17,z+d,.036,.373,.033,'Wrought iron')
    count=max(3,round(w/spacing))
    for j in range(count):
        u=x+(j/(count-1)-.5)*(w-.03)
        p.vertical(u,y-.377,z-.012,z+.409,.016,'Wrought iron',n=5)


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
            p.add([(u+s*w*.0695,y+v,z+h-Z)
                   for v,Z in [(-.774,.369),(-.051,.166)] for s in (-1,1)],
                  [(0,1,3,2)],m)
            panel(p,u,y-.741,z+h-.477,w*.139,.079,.117,m)
    else:
        archivolt(p,x,y-.119,z+h-.174-w*.296,w*.397,w*.296,.051,.114,'Lime',8)


def townhouse(u,v,a,w,L,h,n,bays,wall,m,style):
    p=city_parts()
    trim='Lime' if style%3 else 'Pale stone'
    step=w/bays
    H=(h-.241)/n
    cloth=canopies[style%len(canopies)]
    centre=move(u,v,a,0,(L-.617)/2)
    plots.reserve(*site(*centre)[:2],w+.084,L+1.013,axis+a,fixed=True)
    panel(p,0,L*.5,-.146,w,L,h+.146,wall)
    panel(p,0,L*.5,.031,w,L+.081,.156,'Ashlar')
    for z,b,k in [(H-.067,.091,.109),(H+.047,.071,.079),
                  (h-.274,.131,.121),(h-.147,.271,.087),(h-.077,.343,.163)]:
        # Project the courses beyond the return wall. In end views
        # the trim would otherwise lie on the same plane as the stucco.
        panel(p,0,L*.5,z,w+b*.16,L+b,k,trim)
    for i in range(bays):
        x=(i+.5)*step-.5*w
        shade=style in (1,3,4,7,8)
        storefront(p,x,0,0,step,H,cloth,(i+style)%3!=2,shade)
        for j in range(1,n):
            z=H*j+.279
            sash(p,x,0,z,.461*step,.568*H,trim,2 if j==1 else 1)
            if j==1 and i==bays//2 and style%2==1:
                balcony(p,x,0,z-.099,step*1.021)
            elif style in (1,4,6) and j==2:
                # Contrasting geometric sgraffito just beneath the windows.
                for s in (-1,0,1):
                    U=x+step*s*.21
                    polygon(p,[(U-.091,z-.181),(U,z-.271),(U+.091,z-.181),(U,z-.091)],
                            -.037,.044,trim)
    for s in (-1,1):
        if style%2:
            for j in range(round(h/.293)):
                panel(p,s*(w/2-.203),-.021,j*.293,.281+.119*(j%2),.124,.257,trim)
        else:
            panel(p,s*(w*.5-.117),-.031,H,.213,.191,h-H,trim)
    if style in (1,4,7):
        panel(p,0,.197,h+.062,w-.084,.477,.249,wall)
        for i in range(bays+1):
            x=(i/bays-.5)*(w-.254)
            panel(p,x,.117,h-.047,.221,.331,.651,trim)
            oval(p,x,.117,h+.677,.103,.103,.144,trim,7)
            if i<bays:
                X=x+(w-.254)/bays*.5
                archivolt(p,X,-.113,h+.131,(w-.221)/bays*.451,.314,.093,.167,trim,7)
        for s in (-1,1):
            panel(p,s*.169*w,.129,h,.171,.246,.861,trim)
    else:
        for x in (-w*.24,w*.24):
            panel(p,x,.547,h-.037,.574,1.174,.557,'Limewash')
            pane(p,x,-.053,h+.076,.373,.373,houses.choice(glass))
            frieze(p,x,.496,[(h+.49,.694,1.347),(h+.773,.081,1.346)],m)
    r=.307*L
    roof=city_parts()
    profile=[(h+.021,w-.062,L+.257),(h+r,w-.273,.111)]
    frieze(roof,0,0,profile,m)
    roof_trim(roof,profile,.841,'Lead' if m=='Zinc' else 'Brick cap',metal=m=='Zinc')
    draw(roof,'Stare Miasto • kalenice',*move(u,v,a,0,L/2),0,a)
    for s in (-1,1):
        x=w*.376*s
        y=L*(.371 if s>0 else .581)
        panel(p,x,y,h+.231,.347,.276,r-.094,'Lime masonry')
        panel(p,x,y,h+r+.071,.427,.387,.114,'Brick trim')
        for j in (-1,1):
            p.vertical(x+j*.101,y,h+r+.177,h+r+.343,.081,'Brick cap',n=6)
    draw(p,'Stare Miasto • kamienica',u,v,0,a)
    for s in (-1,1):
        p=city_parts()
        for j in range(1,n):
            for i in (-1,0,1):
                sash(p,i*L*.297,0,j*H+.281,.417,.556*H,trim,0)
        draw(p,'Stare Miasto • oficyna',*move(u,v,a,s*w/2,L/2),0,a+s*pi/2)
    shop_lights.append(site(*move(u,v,a,.079,-1.217),.667))


for x,y,w,h,n,b,m,r,k in [
        (-4.326,-2.581,4.337,3.917,3,3,'Marigold','Amber tile',3),
        (-9.153,-2.46,5.276,4.567,3,4,'Dusty rose','Cherry tile',1),
        (-13.737,-2.441,3.876,4.193,3,3,'Sage','Zinc',5),
        (-17.969,-2.583,4.527,4.811,3,3,'Eggshell blue','Sienna tile',4),
        (5.619,-.563,5.671,4.263,3,4,'Stair yellow','Cherry tile',7),
        (10.533,-.751,4.087,4.113,3,3,'Brick pink','Zinc',6),
        (15.267,-.343,5.311,4.616,3,4,'Pale stone','Amber tile',3),
        (20.211,-.471,4.493,4.247,3,3,'Sage','Cherry tile',2)]:
    townhouse(x-(.42 if x<0 else 0),y,0,w-.048,4.417,h,n,b,m,r,k)
group('13  •  Wieża Trynitarska')
# The brick shaft opens out to an octagonal belvedere above the roofs.
ty=(1.236,14.881)
p=city_parts()
panel(p,0,0,-.127,2.587,2.477,5.811,'Portal brick')
for z,w,h,m in [(3.383,2.651,.139,'Limestone'),(4.193,2.713,.107,'Pale stone'),
                 (5.547,2.733,.137,'Lime'),(5.663,2.981,.114,'Limewash')]:
    panel(p,0,0,z,w,w,h,m)
for s in (-1,1):
    for t in (-1,1):
        panel(p,s*1.244,t*1.179,2.671,.173,.219,3.394,'Ivory')
        p.vertical(s*1.244,t*1.179,5.941,6.247,.196,'Lime',.021,n=4)
    for j in range(-5,6):
        panel(p,j*.234,s*1.311,5.723,.169,.227,.363,'Pale stone')
        panel(p,s*1.311,j*.234,5.723,.227,.169,.363,'Pale stone')
lathe(p,0,0,[(5.764,1.231),(7.669,1.231),(7.729,1.347),
              (7.826,1.341)],'Gate brick',8,pi/8)
for j in range(8):
    a=(j+.5)*pi/4
    p.vertical(1.217*sin(a),1.217*cos(a),5.841,7.787,.074,'Brick trim',n=5)
lathe(p,0,0,[(7.791,1.413),(7.981,1.134),(9.241,.069)],'Zinc',8,pi/8)
for j in range(8):
    a=(j+.5)*pi/4
    rail(p,1.193*cos(a),1.193*sin(a),7.951,0,0,9.287,.017,'Seams')
p.vertical(0,0,9.177,9.577,.026,'Dark bronze',n=6)
# The gold cockerel and its little spray of tail feathers.
oval(p,0,0,9.571,.124,.071,.087,'Leaf gold',8)
oval(p,.114,0,9.661,.063,.044,.074,'Leaf gold',6)
rail(p,.097,0,9.679,.211,0,9.661,.033,'Leaf gold')
for j in range(3):
    rail(p,-.079,0,9.573,-.147-.043*j,0,9.751-.061*j,.034,'Leaf gold')
draw(p,'Trynitarska • kogucik',*ty)


def lancet(p,x,y,z,w,h,m):
    polygon(p,[(x-w*.5,z),(x+w*.5,z),(x+w*.5,z+h-.714*w),
               (x+w*.351,z+h-.413*w),(x,z+h),
               (x-w*.351,z+h-.413*w),(x-w*.5,z+h-.714*w)],y,.081,m)


for j in (0,1,2,7,6):
    a=j*pi/4
    p=city_parts()
    lancet(p,0,-.087,6.317,.616,1.169,'Ochre red')
    lancet(p,0,-.126,6.367,.481,1.074,'Recess')
    panel(p,0,-.137,6.334,.031,.057,.887,'Brick trim')
    panel(p,0,-.091,6.273,.677,.163,.094,'Limestone')
    draw(p,'Trynitarska • latarnia',*move(*ty,a,0,-1.133),0,a)
    if j%2==0:
        p=city_parts()
        for x in (-.533,.533):
            lancet(p,x,-.064,4.371,.667,1.137,'Limestone')
            lancet(p,x,-.076,4.391,.559,1.029,'Recess')
        draw(p,'Trynitarska • ostrołuki',*move(*ty,a,0,-1.301),0,a)

group('14  •  Archikatedra')
cathedral=(6.941,10.571)
inclination=.174
p=city_parts()
panel(p,0,4.473,-.116,5.796,8.943,3.244,'Lime masonry')
panel(p,0,5.021,2.514,3.847,8.271,2.447,'Ivory')
frieze(p,0,5.021,[(4.917,4.216,8.531),(6.427,.146,7.837)],'Turret copper')
for j in range(8):
    for s in (-1,1):
        v=1.421+j*1.046
        rail(p,2.103*s,v,4.926,.071*s,v+.171,6.447,.027,'Sheet copper')
for s in (-1,1):
    frieze(p,s*2.446,4.711,[(3.087,1.313,8.967),(3.814,.056,8.693)],'Sheet copper')
    for i in range(5):
        panel(p,s*2.846,1.347+i*1.616,.097,.313,.246,3.117,'Lime')
# Six-column portico and pediment stretching between the towers.
panel(p,0,.489,2.743,4.731,1.517,2.151,'Ivory')
for i in range(6):
    x=(i-2.5)*.681
    p.vertical(x,-.524,.253,3.637,.119,'Bone white',.093,n=8)
    panel(p,x,-.524,3.516,.289,.311,.153,'Lime')
panel(p,0,-.31,3.616,3.964,.897,.386,'Pale stone')
panel(p,0,-.344,3.977,4.16,.977,.079,'Lime')
polygon(p,[(-2.073,4.04),(2.073,4.04),(0,5.141)],-.813,1.019,'Ivory')
for s in (-1,1):
    rail(p,2.14*s,-.829,4.011,0,-.829,5.189,.081,'Lime',5)
    rail(p,1.917*s,-.847,4.114,0,-.847,5.111,.039,'Pale stone',5)
rail(p,0,-.841,4.477,0,-.911,4.477,.241,'Carved stone',12)
for s in (-1,1):
    x=s*2.221
    panel(p,x,.307,2.434,1.343,1.476,4.079,'Ivory')
    for z,w,h in [(3.577,1.441,.123),(3.969,1.551,.113),
                  (5.183,1.397,.123),(6.237,1.437,.141),(6.376,1.554,.117)]:
        panel(p,x,.307,z,w,w,h,'Bone white')
    for t in (-1,1):
        panel(p,x+.579*t,-.396,4.089,.141,.216,2.316,'Lime')
        panel(p,x+.583*t,-.414,6.143,.181,.287,.129,'Pale stone')
    shutter(p,x,-.436,5.416,.46,.764)
    shutter(p,x,-.436,4.314,.411,.664)
    bulb(p,x,.307,6.467,[(0,1.131),(.161,.801),(.363,.633),(.546,.541),
         (.697,.377),(1,.294)],'Turret copper','Sheet copper',.771,.751,8)
    p.vertical(x,.307,7.164,7.576,.193,'Recess',n=8)
    for i in range(4):
        p.vertical(x+.186*cos(i*pi/2),.307+.186*sin(i*pi/2),7.18,7.577,
                   .039,'Fresh copper',n=5)
    bulb(p,x,.307,7.521,[(0,1.027),(.647,.769),(1,.076)],
         'Sheet copper','Turret copper',.277,.331,8)
    rail(p,x,.307,7.771,x,.307,8.207,.023,'Leaf gold',5)
    rail(p,x-.11,.307,8.093,x+.11,.307,8.093,.019,'Leaf gold',5)
draw(p,'Archikatedra • św. Jana',*cathedral,0,inclination)
for s in (-1,1):
    p=city_parts()
    for i in range(5):
        shutter(p,i*1.416,0,3.883,.581,.771)
    draw(p,'Archikatedra • nawa',*move(*cathedral,inclination,s*1.913,5.053-s*2.924),
         0,inclination+s*pi/2)
group('15  •  Królewska')
surface('Road','777887',.781,texture=('505361',(3.141,4.073,.811),.016))
surface('Travertine','e3d4b7',.737,texture=('998e7b',(4.441,3.341,.737),.014))
surface('Wet setts','8a8082',.653,texture=('58515d',(3.641,4.721,.417),.016))
surface('Bus red','de302c',.341,.176,('a81420',(.413,.763,.614),.011))
surface('Bus cream','fff3ce',.388,.114,('dabc85',(.839,.736,.545),.012))
surface('Tyres','28282c',.779,texture=('121315',(.617,.477,1.617),.013))
surface('Reflector','ffb13b',.311,.21,glow=1.416)
road=-11.221
grade=.021
city_paving(material('Square'),.633,.391,axis-yaw)
city_paving(material('Paving'),.819,.516,axis-yaw)
p=city_parts()
panel(p,0,road,-.047,104.17,3.537,grade+.047,'Road')
for lo,hi in [(road+1.7685,5.417),(-108.751,road-1.7685)]:
    panel(p,0,(lo+hi)/2,-.067,108.941,hi-lo,pavement+.067,'Square')
draw(p,'Królewska • chodnik')
p=city_parts()
patch(p,0,-2.641,.007,103.416,1.661,'Travertine')
patch(p,0,-.671,.009,2.119,12.431,'Wet setts')
for s in (-1,1):
    panel(p,0,road+s*1.777,grade,105,.171,pavement-grade+.001,'Limestone')
    panel(p,0,road+s*1.37,grade,105,.094,.001,'Wet setts')
    patch(p,s*1.167,-1.147,.019,.129,13.027,'Pale stone')
for j in range(-21,22):
    patch(p,j*2.471,-6.216,.017,.063,6.646,'Ashlar')
    if abs(j-2)>1:
        panel(p,j*2.471,road,grade,.861,.049,.001,'Limewash')
for v in (-3.391,-5.657,-7.431,-9.173):
    patch(p,0,v,.019,104.117,.073,'Ashlar')
for x in (-10.071,4.447,21.611):
    for i in range(-4,5):
        panel(p,x,road+i*.361,grade,1.367,.154,.002,'Limewash')
draw(p,'Ground cover • plac Łokietka')

# A cream and scarlet trolleybus recalls the vehicles that met from
# three directions in this square. Its two poles end on separate wires.
bus=(-4.247,road+.717)
bus_z=grade+.174-.176
contact=bus_z+1.794
p=city_parts()
hull=[]
for z,w,r,cut in [(.153,1.653,.364,.074),(.237,1.723,.394,.076),(.539,1.741,.394,.06)]:
    hull.append([(x,y,z) for x,y in [(-w+cut,-r),(w-cut,-r),(w,-r+cut),(w,r-cut),
                 (w-cut,r),(-w+cut,r),(-w,r-cut),(-w,-r+cut)]])
rings(p,hull,'Bus red')
for z,w,r,cut in [(.889,1.724,.381,.047),(.957,1.676,.351,.083),(.991,1.553,.283,.096)]:
    hull.append([(x,y,z) for x,y in [(-w+cut,-r),(w-cut,-r),(w,-r+cut),(w,r-cut),
                 (w-cut,r),(-w+cut,r),(-w,r-cut),(-w,-r+cut)]])
rings(p,hull[2:],'Bus cream')
panel(p,0,0,.524,3.443,.798,.049,'Bus cream')
panel(p,0,0,.194,3.491,.783,.063,'Wrought iron')
panel(p,0,0,.084,2.673,.534,.154,'Tyres')
for s in (-1,1):
    y=s*.397
    panel(p,0,y,.431,3.337,.019,.03,'Bus cream')
    for i in range(9):
        x=(i-4)*.369
        doorway=s<0 and i in (0,4,8)
        if doorway:
            panel(p,x,y,.211,.291,.023,.677,'Bus cream')
            for j in (-1,1):
                panel(p,x+j*.067,y-.018,.266,.111,.017,.534,'Glazing')
        else:
            panel(p,x,y,.584,.339,.017,.271,'Glazing' if i%5 else 'Amber glass')
            panel(p,x,y,.791,.344,.023,.013,'Wrought iron')
    for x in (-.916,1.027):
        rail(p,x,y*.537,.176,x,y*1.031,.176,.174,'Tyres',16)
        rail(p,x,y,.176,x,y*1.073,.176,.099,'Pale stone',12)
        rail(p,x,y,.176,x,y*1.109,.176,.039,'Bus red',9)
    for x in (-1.733,1.733):
        panel(p,x,.171*s,.571,.037,.294,.267,'Glazing')
        panel(p,x,s*.241,.353,.073,.087,.077,'Lantern' if x>0 else 'Reflector')
    rail(p,1.481,y,.827,1.639,1.314*y,.829,.014,'Wrought iron')
    panel(p,1.641,1.331*y,.759,.037,.039,.107,'Dark bronze')
    panel(p,-.661,s*.141,.983,.836,.093,.077,'Wrought iron')
    rail(p,-.516,s*.146,1.031,-2.341,s*.147,1.794,.017,'Wrought iron')
    panel(p,-2.341,.147*s,1.767,.116,.063,.041,'Dark bronze')
panel(p,1.691,0,.859,.076,.311,.074,'Enamel')
panel(p,1.733,0,.879,.013,.193,.037,'Reflector')
panel(p,.674,0,.961,.576,.311,.116,'Bus cream')
for i in range(6):
    panel(p,.537+i*.053,0,1.076,.023,.291,.014,'Seams')
draw(p,'Trolejbus • Ziutek',*bus,bus_z)

p=city_parts()
for v in (road-.717,road+.717):
    for s in (-1,1):
        rail(p,-43,v+.147*s,contact,43,v+.147*s,contact,.012,'Dark bronze',5)
for i in range(-3,4):
    u=i*12.37+.947
    s=1 if i%2 else -1
    v=road+2.124*s
    if i==0:
        u=-.681
    p.vertical(u,v,pavement,2.437,.041,'Dark bronze',.026,n=6)
    rail(p,u,v,2.074,u,road-1.034*s,2.074,.017,'Dark bronze',4)
    rail(p,u,v,2.387,u,road-.673*s,2.074,.009,'Dark bronze',4)
    for j in (-1,1):
        for k in (-1,1):
            p.vertical(u,road+j*.717+k*.147,contact-.003,2.081,.012,'Dark bronze',n=5)
draw(p,'Królewska • sieć')
group('16  •  Wzgórze Zamkowe')
# The low neo-Gothic range and the Romanesque keep on Castle Hill. The Old Town falls away
# in front of it towards the meadows of the Bystrzyca.
town=bd.City('Stare Miasto',1317,start=-2.,near=26.,far=82.,level=.02,top=.437,turn=axis,
             cell=(10.6,8.8),storey=.74,pitch=.5,shrink=.4,haze=(.05,.44))
castle=(-9.8,38.)
castle_axis=.124


def castle_hill(x,d):
    r=hypot((x-castle[0])/8.8,(d-castle[1])/7.1)
    t=min(1.,max(0.,(r-.52)/.48))
    return town.base(d)+.03+1.7*(1-t*t*(3-2*t))


p=city_parts()
slope=[(castle[0]+8.8*r*cos(j*pi/18),castle[1]+7.1*r*sin(j*pi/18)) for r in (.5,.62,.74,.87,1.) for j in range(36)]
p.add([(x,d,castle_hill(x,d)) for x,d in slope],
      [tuple(range(36))]+[(36*i+j,36*i+36+j,36*i+36+(j+1)%36,36*i+(j+1)%36) for i in range(4) for j in range(36)],'Grass')
bd.veil(p,.1).draw('Wzgórze Zamkowe • stoki',0,0,0)
p=city_parts()
panel(p,0,0,-.131,10.073,2.583,4.873,'Lime masonry')
panel(p,0,0,3.341,10.131,2.731,1.746,'Limewash')
panel(p,0,0,4.957,10.277,2.817,.131,'Lime')
panel(p,0,0,3.217,10.171,2.787,.121,'Pale stone')
panel(p,0,-.711,.341,2.611,2.114,5.537,'Bone white')
panel(p,0,-.681,5.711,2.731,2.291,.163,'Lime')
for i in range(-16,17):
    panel(p,i*.311,-1.247,5.067,.174,.231,.257,'Limewash')
for s in (-1,1):
    for i in range(5):
        x=s*(1.774+.641*i)
        lancet(p,x,-1.514,3.617,.261,1.147,'Amber glass' if i==2 else 'Gallery glass')
        lancet(p,x,-1.374,2.217,.297,.731,'Gallery glass' if i%2 else 'cool')
    for x,y,h in [(s*1.247,-1.771,6.713),(s*4.999,-1.371,5.583)]:
        p.vertical(x,y,1.614,h-.317,.143,'Lime',n=8)
        p.vertical(x,y,h-.383,h-.211,.184,'Pale stone',n=8)
        p.vertical(x,y,h-.241,h,.131,'Lead',.036,n=6)
    rail(p,s*.474,-1.811,5.131,s*.474,-1.863,5.131,.361,'Putty',18)
    rail(p,s*.474,-1.831,5.131,s*.474,-1.894,5.131,.284,'Gallery glass',18)
    panel(p,s*.867,-1.813,2.417,.127,.143,3.313,'Pale stone')
    for j in range(8):
        a=j*pi/4
        x=s*.474
        rail(p,x,-1.916,5.131,x+.283*cos(a),-1.916,5.131+.283*sin(a),.027,'Lime')
    for x in (2.541,3.913):
        panel(p,s*x,-1.413,2.574,.106,.174,2.611,'Bone white')
        panel(p,s*x,-1.438,5.151,.141,.213,.14,'Pale stone')
for i in range(-3,4):
    x=i*.311
    polygon(p,[(x-.139,5.853),(x+.139,5.853),(x,6.176)],-1.754,.164,'Bone white')
lancet(p,0,-1.817,1.713,.917,2.793,'Ashlar')
lancet(p,0,-1.876,1.747,.763,2.603,'Amber glass')
for x in (-.183,.183):
    panel(p,x,-1.896,2.146,.031,.067,1.937,'Oak')
panel(p,0,-1.887,3.631,.721,.037,.071,'Chestnut')
for s in (-1,1):
    panel(p,s*4.311,2.517,.047,1.416,3.591,5.017,'Lime masonry')
x,y=1.981,2.731
p.vertical(x,y,.117,4.261,.939,'Fieldstone',n=18)
p.vertical(x,y,4.13,6.431,.911,'Gate brick',n=18)
p.vertical(x,y,6.387,6.514,1.037,'Pale stone',n=18)
for j in range(18):
    a=j*pi/9
    X,Y=move(x,y,a,0,-.916)
    p.vertical(X,Y,6.451,6.734,.111,'Lime',n=4)
    if j%3==0:
        p.vertical(X,Y,5.773,6.091,.061,'Recess',n=5)
p.vertical(x,y,6.417,6.981,.28,'Lime masonry',n=8)
p.vertical(x,y,6.947,7.184,.393,'Zinc',.031,n=8)
bd.put(p,'Zamek • donżon',*castle,castle_hill(*castle)-1.13,castle_axis,haze=.09,flood=.3,scale=.74)
# Broad stairs climb the slope to the portal.
p=city_parts()
for i in range(12):
    for w,h,m in ((1.77,.07,'Pale stone' if i%2 else 'Travertine'),(2.13,.03,'Limestone')):
        steps=[move(*castle,castle_axis,s*w/2,-1.31-.46*(i+t)) for s,t in ((-1,1),(1,1),(1,0),(-1,0))]
        p.face([(x,d,castle_hill(x,d)+h) for x,d in steps],m)
bd.veil(p,.09).draw('Wzgórze Zamkowe • schody',0,0,0)

group('17  •  Światła')
def flood(label,p,power,size,tint,target=None):
    light=lamp(label,p,power,size,tint,target)
    for frame,phase in moments:
        if phase in ('night','dusk'):
            gain=1.634 if phase=='night' else 1.242
            key(light.data,'energy',power*gain*lighting[phase][-1],frame)


for pt in shop_lights:
    flood('Kamienice • witryny',xyz(*pt),6.447,.761,'ffcd87')
for u,v,z,U,V,Z,w,c in [(-2.371,-6.747,.743,-1.337,-4.747,2.11,31,'ffca83'),
                         (2.677,-6.531,.886,1.347,-4.847,2.317,27,'ffd999'),
                         (.671,-6.641,3.721,.041,-4.717,2.577,11,'ffdd97'),
                         (-2.134,-4.113,4.133,-.976,-2.141,5.713,31,'ffddb1'),
                         (1.914,-4.781,4.171,.841,-2.111,5.713,32,'ffd289'),
                         (-1.774,-4.647,6.981,-.411,-2.037,8.714,17,'ffedbd'),
                         (2.134,-3.941,6.781,.997,-1.711,8.476,17,'ffe4ad'),
                         (1.417,-3.873,9.713,.417,-1.413,10.117,14,'ffe6b3'),
                         (2.816,12.476,5.661,1.517,14.671,6.713,28,'ffc883'),
                         (6.447,6.171,4.834,6.417,10.571,6.747,49,'ffe2a9')]:
    flood('Brama • elewacja',xyz(*site(u,v,z)),w,.736,c,xyz(*site(U,V,Z)))
for v in (-3.611,-1.116,1.411):
    flood('Przejazd • lampy',xyz(*site(.411,v,1.439)),3.414,.227,'ffab53')
# A warm wash from the streetlamp catches the red enamel after dusk.
flood('Królewska • latarnia',xyz(*site(bus[0]-.321,bus[1]-1.631,1.592)),
      9.513,.763,'ffce8d',xyz(*site(bus[0],bus[1],.377)))
flood('Ziutek • reflektory',xyz(*site(bus[0]+1.827,bus[1],.437)),
      1.842,.281,'ffe3a6',xyz(*site(bus[0]+2.934,bus[1],.026)))

group('18  •  Nowy Ratusz')
hall=(-12.387,-19.541)
hall_axis=pi/2
p=city_parts()
panel(p,0,3.911,-.144,9.711,7.814,5.41,'Ivory')
panel(p,0,3.911,-.093,9.767,7.914,1.934,'Lime masonry')
for z,w,h in [(.067,.181,.217),(1.871,.19,.114),(3.623,.311,.169),
              (4.971,.317,.117),(5.147,.454,.151)]:
    panel(p,0,3.911,z,9.694+w,7.814+w,h,'Lime')
for i in range(-3,4):
    x=i*1.381
    shutter(p,x,-.074,.343,.673,.974,True)
    panel(p,x,-.076,1.449,.541,.071,.291,'Glazing')
    for z in (2.137,3.994):
        sash(p,x,0,z,.537,.974 if z<3 else .763,'Lime',1)
for i in (-1.5,-.5,.5,1.5):
    x=i*1.491
    lathe(p,x,-1.316,[(.169,.269),(.269,.263),(.334,.174),(3.146,.143),
                      (3.257,.227),(3.341,.264)],'Bone white',12)
    panel(p,x,-1.316,3.317,.523,.524,.164,'Pale stone')
for i in range(4):
    panel(p,0,-.971,.047*i,6.167-.223*i,2.511-.161*i,.07,'Limestone')
panel(p,0,-.831,3.444,5.331,1.931,.331,'Ivory')
panel(p,0,-.811,3.743,5.617,2.031,.107,'Lime')
# A wider rhythm of uprights keeps the two exposed iron railings open in the small atlas.
balcony(p,0,-1.397,3.86,5.431,.283)
frieze(p,0,3.911,[(5.266,10.113,8.314),(6.214,5.681,1.964)],'Zinc')
for s in (-1,1):
    for i in (-1,0,1):
        panel(p,i*2.19,3.911+s*2.716,5.373,.661,1.133,.471,'Pale stone')
        panel(p,i*2.19,3.911+s*3.274,5.441,.414,.047,.331,'Gallery glass')
        panel(p,i*2.19,3.911+s*2.811,5.833,.776,1.146,.096,'Lead')
panel(p,0,.879,5.29,2.117,1.991,1.991,'Bone white')
for h,w in [(6.341,2.231),(7.123,2.296),(7.223,2.441)]:
    panel(p,0,.881,h,w,w,.114,'Pale stone')
for i in (-1,0,1):
    shutter(p,i*.597,-.134,5.611,.347,.629)
for j in range(-6,7):
    p.vertical(j*.167,-.371,6.441,6.841,.027,'Lime',n=5)
balcony(p,0,-.061,6.447,2.171,.267)
for s in (-1,1):
    for j in (-1,0,1):
        panel(p,s*1.141,j*.671+.887,6.431,.081,.083,.394,'Lime')
frieze(p,0,.883,[(7.317,2.517,2.441),(7.856,.363,.361)],'Sheet copper')
p.vertical(0,.883,7.717,8.773,.021,'Wrought iron',n=6)
oval(p,0,.883,7.867,.164,.164,.163,'Leaf gold',8)
draw(p,'Ratusz • portyk',*hall,0,hall_axis)
p=city_parts()
for i in range(-2,3):
    x=i*1.537
    for j in range(3):
        sash(p,x,0,(.437,2.174,3.991)[j],.631,.851,'Lime',1)
draw(p,'Ratusz • oficyna',*move(*hall,hall_axis,-4.89,3.881))
tricolour('Ratusz • biało-czerwona',*site(*move(*hall,hall_axis,0,.883),8.771),
          1.117,['Linen','Madder'],.144)
for x in (-3.811,0,3.811):
    flood('Ratusz • kolumny',xyz(*site(*move(*hall,hall_axis,x,-3.023),1.044)),
          29.167,.781,'ffca81',xyz(*site(*move(*hall,hall_axis,x,0),2.916)))
group('19  •  Dachy i wzgórza')
# Corners and shopfronts are fixed before infilling the back streets.
# Each townhouse starts at its shop window and extends into the block.
for u,v,a,w,L,h,n,b,m,r,k in [
        (-11.023,-27.614,pi/2,5.664,5.117,4.417,3,4,'Dusty rose','Cherry tile',5),
        (-10.734,-33.067,pi/2,5.062,5.417,4.147,3,4,'Ivory','Zinc',2),
        (-10.734,-38.571,pi/2,5.781,5.117,4.917,4,4,'Eggshell blue','Sienna tile',7),
        (20.024,-17.713,-pi/2,4.899,6.111,4.441,3,4,'Dusty rose','Sienna tile',1),
        (20.024,-22.964,-pi/2,5.341,6.111,4.214,3,4,'Sage','Zinc',3),
        (20.024,-28.519,-pi/2,5.517,6.111,4.317,3,4,'Marigold','Amber tile',1),
        (20.024,-33.936,-pi/2,5.113,6.111,4.416,3,4,'Dusty rose','Cherry tile',8),
        (16.267,-33.964,-pi/2,5.147,2.677,4.071,3,3,'Eggshell blue','Cherry tile',4),
        (16.267,-39.127,-pi/2,4.623,3.813,4.293,3,3,'Marigold','Zinc',2)]:
    townhouse(u,v,a,w,L,h,n,b,m,r,k)
for pt in shop_lights[8:]:
    flood('Lokale • witryny',xyz(*pt),6.436,.531,'ffc786')

plots.reserve(*site(0,-1.521)[:2],4.94,8.17,axis,fixed=True)
plots.reserve(*site(*ty)[:2],3.08,3.08,axis,fixed=True)
plots.reserve(*site(*move(*cathedral,inclination,0,4.19))[:2],6.26,10.31,axis+inclination,fixed=True)
plots.reserve(*site(*move(*hall,hall_axis,0,2.921))[:2],10.211,10.47,axis+hall_axis,fixed=True)

edge=District('Królewskie domy',1639,.069,spaced_dormers=True)
roofs=Random(8034)


def street_row(city,x,X,d,s,h,z=-.181,turn=0,local=False,rich=False):
    while X-x>s*.447:
        w=min(X-x,s*roofs.uniform(.764,1.263))
        u=x+w*.5
        v=d+roofs.uniform(-.129,.094)
        tilt=roofs.uniform(-.083,.076)
        a=turn+tilt
        if local:
            u,v,_=site(*move(0,0,turn,u,v))
            a+=axis
        H=h*roofs.uniform(.763,1.211)
        width,L=fit_plot(w,s*roofs.uniform(.654,.818),tilt,.112 if rich else .079)
        n=max(2,round(width/(s*.269)))
        floors=max(2,round(H/(s*.227)))
        shape=roofs.choice(['hip','gable','gable'])
        tile=roofs.choice(pitches)
        wall=roofs.choice(finishes)
        allowance=.234 if rich else .176
        if plots.reserve(u,v,width+allowance,L+(.951 if rich else .177),a):
            if rich:
                city_house(u,v,z,width,L,H,wall,shape,a,floors=floors,bays=n,roof_mat=tile,
                           roof_h=.317*L,dormers=n//2,detail=1,balconies=round(x)%3==0,
                           slate_dormers=True)
            else:
                city.house(u,v,z,width,L,H,floors,wall,tile,a,style=shape,rise=.34*L,
                           bays=n,dormers=city==edge,chimneys=1,trim='Pale stone',
                           roof_detail=city==edge,standing_seams=tile=='Zinc')
        x+=w+roofs.uniform(.093,.317)


# The far city has taken the place of the rows behind the walls.
skip(roofs,4954)
street_row(edge,-7.476,-2.343,5.411,4.279,3.817,local=True)
street_row(edge,11.117,36.614,6.077,4.679,3.843,local=True)
skip(roofs,91)
street_row(edge,22.971,49.314,1.611,4.317,4.082,local=True)
# The short pedestrian approach west of the Kraków Gate.
street_row(edge,-43.341,-23.374,-17.961,5.271,4.741,local=True)
street_row(edge,-44.411,-24.447,-24.514,5.347,4.114,local=True)
street_row(edge,26.541,52.11,-17.413,4.513,4.117,local=True)
street_row(edge,26.344,49.532,-24.914,4.716,4.843,local=True)
group('20  •  Krakowskie Przedmieście')
# Contrasting paving fields run along the pedestrian street, interrupted
# by a ring of pale stone and the little bronze model on its granite table.
surface('Pink setts','d6ada5',.754,texture=('a17a6d',(5.376,5.713,.718),.026))
surface('Warm setts','cebeab',.677,texture=('9b7f73',(5.214,4.719,.416),.026))
surface('Stone border','b9ae9a',.72,texture=('8e7d6e',(5.213,6.143,.436),.017))
city_paving(material('Warm setts'),.614,.417,axis-yaw)
p=city_parts()
patch(p,4.271,-21.941,.013,47.761,15.811,'Square')
patch(p,4.671,-68.714,.017,18.441,79.971,'Warm setts')
for u in (-7.864,17.171):
    patch(p,u,-60.117,.011,7.431,61.417,'Paving')
for i in range(18):
    v=-16.417-i*4.884
    for u in (.671,8.641):
        patch(p,u,v,.026,7.677,4.601,'Travertine' if i%2 else 'Pink setts')
        patch(p,u,v,.034,7.351,4.31,'Warm setts')
for x in (-4.613,4.673,13.711):
    patch(p,x,-58.971,.041,.157,89.614,'Ashlar')
    for s in (-1,1):
        patch(p,x+.126*s,-58.971,.043,.074,89.614,'Pale stone')
for y in (-14.216,-16.171,-22.317,-26.171):
    patch(p,4.137,y,.047,39.333,.116,'Stone border')
for u in (-7.117,16.371):
    for i in range(7):
        patch(p,u,-17.417-3.714*i,.049,2.417,.113,'Rose granite')
# Quarried paving stones lead from the arch to the crossing.
for j in range(24):
    r=j*pi/12
    t=(j+1)*pi/12
    p.add([(1.174+R*cos(a),-7.146+R*sin(a),pavement+.003)
           for R,a in [(1.512,r),(1.636,r),(1.636,t),(1.512,t)]],
          [(0,1,2,3)],'Rose granite')
draw(p,'Ground cover • pasy i kręgi')

# A tiny old town on the plan table by the gate.
p=city_parts()
frieze(p,0,0,[(0,1.123,.903),(.117,1.067,.841),(.321,.874,.711),
              (.357,1.121,.913)],'Basalt')
panel(p,0,0,.354,1.133,.933,.047,'Dark bronze')
for i in range(-3,4):
    for j in range(-2,3):
        if (abs(i)==3 and abs(j)==2) or (i,j)==(1,1):
            continue
        x=i*.147
        y=j*.147
        h=.04+.026*sin(i*4.73+j*2.1)
        panel(p,x,y,.391,.104,.091,h,'Old copper')
p.vertical(-.197,.217,.4,.583,.039,'Old copper',n=6)
p.vertical(-.197,.217,.567,.617,.046,'Leaf gold',.013,n=6)
draw(p,'Plac • makieta Starego Miasta',-4.813,-16.716,pavement,-.121)
group('21  •  Lipy')
surface('Auburn','aa572e',.718,texture=('693322',(2.76,2.484,.326),.016))
# A short, wide crown above a walking-height understory. Large figures
# of leaflets are reserved for the trees nearest the camera.
wood=Random(12573)
skip(wood,121858)
twigs=Random(19317)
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
    span = TreeSpan(x, d, z, crowns, branches)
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
        if d < -61 and abs(x)<17:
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




def linden(x,d,h,fall=False,rot=axis):
    # Portable tubs of oak and black iron set along the walking lanes.
    p=city_parts()
    k=min(h/3.591,1.35)
    frieze(p,0,0,[(0,.837*k,.833*k),(.547*k,1.093*k,1.093*k)],'Auburn')
    for z,w in [(.121,.944),(.428,1.077),(.534,1.123)]:
        panel(p,0,0,z*k,w*k,w*k,.041*k,'Wrought iron')
    panel(p,0,0,.557*k,.984*k,.978*k,.035*k,'Oak')
    for j in (-.312,-.165,0,.163,.311):
        rail(p,j*k,-.417*k,.021*k,j*k*1.25,-.541*k,.497*k,.009,'Oak',4)
    p.draw('Plac • donice',x,d,pavement,rot)
    tree(x,d,pavement+.515*k,h,.978,fall)
    flowerbed(x,d,pavement+.488*k,.56*k,0,.372)


def grove(x,d,z,h,spread=1,yellow=False):
    # Keep the trunks in the courtyards even where the grids turn.
    for r in (0.,.577,1.121):
        for i in range(8 if r else 1):
            u,v=x+r*cos(i*pi/4),d+r*sin(i*pi/4)
            if plots.reserve(u,v,.149*h,.149*h):
                tree(u,v,z,h,spread,yellow)
                return


plant=Random(8023)
skip(plant,142)
# Keep a clear sightline to the clock, the gateway and the trolley.
for u,v,h,autumn in [(-17.616,-6.471,3.714,False),(-12.671,-6.341,2.861,False),
                     (-8.377,-6.713,2.516,True),(-3.641,-5.417,2.157,False),
                     (3.611,-4.741,2.461,False),(7.617,-5.141,2.184,False),
                     (12.137,-4.411,2.361,True),(16.477,-5.17,2.714,False),
                     (20.387,-5.377,2.847,True)]:
    linden(*site(u,v)[:2],h,autumn)
for side in (-1,1):
    for j in range(5):
        grove(*site(side*(23.711+3.932*j),-5.276),plant.uniform(3.133,4.021),.847)
leaves_flush()

for i,(u,v,h) in enumerate([(-8.611,-15.881,3.417),(-8.316,-22.916,3.111),
                              (15.417,-16.711,3.473),(15.917,-21.341,3.271),
                              (15.37,-26.441,2.861),(15.413,-30.114,2.261)]):
    linden(*site(u,v)[:2],h,i==4)
for y in (-26.641,-30.417,-34.613,-38.713,-42.611):
    linden(*site(-6.64,y)[:2],plant.uniform(2.416,3.347),False)
leaves_flush()
p=city_parts()
for j,(u,v) in enumerate([(-14.341,-7.713),(-6.117,-7.714),
                          (-3.334,-7.773),(3.886,-6.111),(9.471,-6.471),
                          (16.137,-6.431),(-4.677,-21.171),(-4.361,-28.314),
                          (12.541,-21.471),(12.131,-28.347)]):
    panel(p,u,v,pavement,1.317,.576,.157,'Teak')
    panel(p,u,v,pavement+.131,1.341,.59,.044,'Wrought iron')
    for i in (-1,0,1):
        flowerbed(*site(u+i*.374,v,pavement+.119),.266,2*(j%3),.337)
draw(p,'Krakowskie • kwietniki')
petals.flush('Linden canopy • róże')['breeze']=.137
blossoms.flush('Trailing flowers')
group('22  •  Kawiarnie')
market=Random(57631)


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
    p.draw(label,*site(x,y,pavement),axis+direction)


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
        archivolt(p,u,y-.014,z+.186,.164,.164,.022,.028,'Wrought iron',16,0,2*pi)
        for i in range(6):
            a=i*pi/6
            rail(p,u+.171*sin(a),y,z+.186+.171*cos(a),
                 u-.171*sin(a),y,z+.186-.171*cos(a),.007,'Zinc',4)
        rail(p,u,y,z+.186,x,y,z+.14,.022,m,4)
        rail(p,u,y,z+.183,x+s*.162,y,z+.361,.016,m,4)
        rail(p,x+s*.165,y,z+.366,x+s*.123,y,z+.537,.014,'Zinc',4)
    rail(p,x-.138,y,z+.361,x+.146,y,z+.374,.019,m,4)
    rail(p,x-.135,y,z+.372,x,y,z+.151,.024,m,4)
    rail(p,x,y,z+.149,x-.111,y+.136,z+.004,.014,'Wrought iron',5)
    rail(p,x-.121,y-.091,z+.547,x-.121,y+.086,z+.556,.023,'Teak',5)
    panel(p,x+.147,y,z+.515,.144,.084,.05,'Teak')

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


for u,v,n,a,m in [
        (-15.413,-4.737,3,0,['Linen','Madder']),(-10.117,-4.717,2,0,['Linen']),
        (6.171,-3.317,2,0,['Linen','Marigold']),(13.517,-3.137,3,0,['Madder','Linen']),
        (19.413,-3.171,2,0,['Pine green','Linen']),(-4.673,-24.871,2,pi/2,['Linen','Smalt']),
        (-4.617,-33.121,3,pi/2,['Linen','Madder']),(12.071,-17.413,2,-pi/2,['Linen','Madder']),
        (13.573,-24.117,2,-pi/2,['Linen','Pine green']),(12.717,-32.737,3,-pi/2,['Linen']),
        (18.017,-21.691,2,-pi/2,['Madder']),(18.017,-27.114,2,-pi/2,['Linen','Aegean'])]:
    tables('Kawiarnia • parasole',u,v,n,a,m)
    # One lamp for each terrace.
    X,Y=move(u,v,a,0,.457)
    flood('Kawiarnia • stoliki',xyz(*site(X,Y,.947)),2.711*n,.417,'ffa552')
p=city_parts()
for i,(x,y) in enumerate([(-12.171,-8.147),(-7.713,-8.341),(6.174,-7.917),
                          (11.141,-7.714),(14.411,-7.871),(-5.237,-19.416),
                          (7.621,-16.711),(-2.741,-30.711),(10.171,-26.373)]):
    bench(p,x,y,pavement,1 if i%2 else -1)
for i,(x,y) in enumerate([(-11.677,-8.941),(-10.117,-8.941),
                          (8.413,-7.661),(9.517,-7.734),(12.317,-27.732),
                          (11.716,-28.416)]):
    cycle(p,x,y,pavement,canopies[i%5])
for i,(u,v) in enumerate([(-18.07,-8.916),(-9.414,-8.911),(-2.617,-8.481),
                          (4.411,-8.476),(12.937,-8.631),(20.616,-8.841),
                          (-9.67,-14.777),(-5.884,-15.616),(9.371,-15.146),
                          (17.771,-16.137),(-9.416,-24.641),(-1.331,-26.117),
                          (10.371,-28.417),(-3.617,-36.317),(12.313,-36.614)]):
    h=1.741 if v>-12 else 2.141
    lamp_post(p,u,v,pavement,h,.814,i%3==1)
    flood('Plac • latarnie',xyz(*site(u,v,h*.821)),7.716,.386,'ffca81')
draw(p,'Plac • lampy i ławki')


def carnaval(x,y):
    """A street act in Plac Łokietka. Keep the square open on both
    sides and the tops of the masts below the brick gate."""
    group('22b  •  Carnaval Sztukmistrzów')
    p=city_parts()
    ruby,linen,ink,yellow='c82f35','Linen','1e334f','ffba36'
    # A circular mat with a canvas border, pegged below the line.
    lathe(p,0,0,[(.003,1.803),(.041,1.803)],ink,40)
    for i in range(32):
        def ring(r,j,z=.044):
            a=(i+j)*pi/16
            return r*cos(a),r*sin(a),z
        p.face([ring(.013,0),ring(1.719,0),ring(1.719,1),ring(.013,1)],
               ruby if i%2 else 'a42539')
        p.face([ring(1.189,0,.05),ring(1.665,.5,.05),ring(1.189,1,.05)],yellow)
    lathe(p,0,0,[(.043,1.191),(.053,1.191)],linen,32)
    lathe(p,0,0,[(.049,1.123),(.061,1.123)],ink,32)
    for s in (-1,1):
        u=s*2.711
        p.block(u,0,.091,.461,.951,.177,ink)
        for i in range(8):
            p.vertical(u,0,.164+i*.262,.428+i*.262,.049,ruby if i%2 else linen,n=8)
        for k in (-1,1):
            rail(p,u,0.,1.561,u,.415*k,.171,.024,'Wrought iron',n=5)
        p.vertical(u,0,2.24,2.377,.067,'Leaf gold',n=8)
        oval(p,u,0,2.398,.081,.081,.089,'Lantern')
        p.face([(u,0,2.252),(u,0,1.932),(u-.37,.074,1.995),(u-.37,.074,2.28)],'Reflector')
        p.face([(u-.37,.074,2.28),(u-.37,.074,1.995),(u-.795,-.012,2.088)],ruby)
        # Warm footlights point back towards the performer.
        p.block(s*1.71,-.897,.167,.334,.248,.296,ink)
        p.vertical(s*1.71,-.897,.313,.358,.093,'Lantern',n=8)
        flood('Carnaval • reflektor',xyz(*site(x+s*1.71,y-.897,.491)),16.7,.197,'ffc881',
              xyz(*site(x,y,1.912)))

    def rope(u):
        return 1.374+.351*(u/2.711)**2
    for i in range(32):
        a,b=(i-16)*2.711/16,(i-15)*2.711/16
        rail(p,a,0,rope(a),b,0,rope(b),.019,'Wrought iron')
    # One foot bears the weight, the trailing knee bends and the
    # parasol balances the extended left arm.
    z=rope(.047)+.016
    p.block(.072,0,z,.125,.063,.034,ruby)
    rail(p,.047,0,z,.021,-.038,z+.31,.028,linen)
    rail(p,-.037,.021,z+.303,-.174,.037,z+.22,.032,linen)
    rail(p,-.174,.037,z+.22,-.364,.026,z+.233,.027,linen)
    p.block(-.372,.024,z+.242,.094,.056,.036,ruby)
    lathe(p,0,0,[(z+.223,.202),(z+.258,.159),(z+.344,.067),(z+.447,.096)],ruby,12)
    lathe(p,0,0,[(z+.219,.206),(z+.242,.192)],yellow,12,caps=False)
    oval(p,.029,0,z+.509,.052,.056,.067,'e9a36f',8)
    oval(p,.007,.012,z+.551,.062,.063,.052,ink,8)
    oval(p,-.039,.021,z+.593,.038,.038,.036,ink,7)
    for s in (-1,1):
        rail(p,s*.062,0,z+.433,s*.183,-.041,z+.434+s*.077,.025,ruby)
        rail(p,s*.183,-.041,z+.434+s*.077,s*.288,-.097,z+.481+s*.112,.021,'efb18e')
    rail(p,.277,-.097,z+.551,.384,-.06,z+.907,.013,'Oak')
    for i in range(12):
        a,b=i*pi/6,(i+1)*pi/6
        p.face([(.384,-.06,z+.906)]+[(.384+.417*cos(t),-.06+.418*sin(t),z+.737-.102*cos(t))
                                      for t in (a,b)],'Reflector' if i%2 else linen)
    flood('Carnaval • światło nad liną',xyz(*site(x,y-1.78,3.473)),27.1,.361,'ffddb3',
          xyz(*site(x,y,1.875)))
    # The first row of the crowd leaves a clear entrance towards the cafés.
    r=Random(486)
    stands=[]
    for i in range(27):
        if i in (1,5,14,15,19,24): continue
        a=(i+.16)*pi/13.5
        if abs(sin(a))<.243: continue
        u,v=2.503*cos(a),2.177*sin(a)
        stands.append((*site(x+u,y+v,pavement+.005),r.choice((1,2,2,3))))
    strollers('Carnaval • widzowie',1844,stands,palette,.533)
    draw(p,'Carnaval • linoskoczka',x,y,pavement+.006)

    # A touring wagon parked just beyond the ring. Lanterns under
    # the curved roof pick out the ticket window after dark.
    p=city_parts()
    gold='Leaf gold'
    for u in (-.674,.674):
        rail(p,u,-.517,.225,u,.517,.225,.034,ink)
        for v in (-.48,.48):
            def wheel(i,r):
                a=i*pi/7
                return u+r*cos(a),v,.226+r*sin(a)
            for i in range(14):
                rail(p,*wheel(i,.203),*wheel(i+1,.203),.024,ink)
                rail(p,*wheel(i,.026),*wheel(i,.198),.012,gold,4)
            rail(p,u,v-.053,.226,u,v+.053,.226,.048,ruby,8)
    panel(p,0,0,.246,1.948,.861,.127,'Oak')
    panel(p,0,0,.367,1.869,.863,.931,'981c37')
    for z in (.394,.699,1.187,1.271):
        panel(p,0,0,z,1.907,.892,.033,gold)
    for u in (-.909,-.451,.451,.909):
        panel(p,u,-.444,.388,.049,.042,.892,gold)
    for s in (-1,1):
        u=.687*s
        panel(p,u,-.442,.741,.311,.029,.416,ruby)
        for j in range(8):
            def star(k):
                a=k*pi/4
                r=.151 if k%2==0 else .045
                return u+r*cos(a),-.464,.946+r*sin(a)
            p.face([(u,-.464,.946),star(j),star(j+1)],gold)
    panel(p,0,-.437,.733,.783,.047,.429,'Lantern')
    for u in (-.381,0,.381):
        panel(p,u,-.466,.731,.031,.039,.437,'Oak')
    panel(p,0,-.532,.694,.959,.247,.042,gold)
    for i in range(3):
        panel(p,-1.251+i*.104,0,.061+i*.101,.182,.681,.094,'Oak')
    panel(p,-.944,0,.382,.039,.541,.805,ink)
    panel(p,-.968,0,.73,.021,.346,.37,'Reflector')
    for i in range(12):
        def roof(j,u):
            t=(j-6)*pi/24
            return u,.788*sin(t),.743+.789*cos(t)
        for s in (-1,1):
            p.face([roof(i,s*.974),roof(i+1,s*.974),(s*.974,0,1.251)],ruby)
            rail(p,*roof(i,s*1.034),*roof(i+1,s*1.034),.028,gold)
        for j in range(13):
            a,b=(j-6.5)*.159,(j-5.5)*.159
            p.face([roof(i,a),roof(i,b),roof(i+1,b),roof(i+1,a)],ruby if j%2==0 else linen)
    for j in range(-6,7):
        oval(p,.159*j,-.556,1.227,.029,.029,.036,'Lantern',6)
    u,v,a=8.47,-18.262,.246
    draw(p,'Carnaval • wóz cyrkowy',u,v,pavement,a)
    flood('Carnaval • kasa',xyz(*site(u,v-.821,1.057)),4.16,.227,'ffb466')


palette=['982223','195e69','ffbc4a','336985','914621','487144','c9412b','244b7c',
         'e6d2ac','d7ba7f','d5d686','c07872','efe1ce','734a3f']
paths=[(*site(u,v,.047),n) for u,v,n in [
       (-14.417,-6.341,2),(-11.171,-6.944,2),(-7.713,-5.613,1),(-6.471,-5.817,2),
       (-4.617,-6.743,2),(-1.447,-6.147,2),(.473,-5.647,2),(.316,-4.133,1),
       (-.431,-2.616,1),(.741,-7.762,1),(2.311,-7.414,3),(4.348,-6.737,2),
       (4.411,-11.171,3),(7.334,-4.497,1),(9.437,-4.813,2),(11.117,-6.414,3),
       (13.241,-5.117,2),(15.147,-5.271,1),(16.617,-7.118,2),(21.017,-6.413,2),
       (10.316,-19.061,2),(-6.471,-17.317,3),(-3.917,-16.717,1),(3.381,-18.317,2),
       (6.941,-21.083,2),(11.417,-21.341,1),(1.614,-24.631,2),(-1.417,-23.671,3),
       (-6.471,-25.116,2),(7.817,-27.171,3),(3.781,-30.616,2),(10.716,-31.174,1),
       (-2.413,-20.133,2),(.341,-19.317,2),(5.991,-13.377,3),(8.047,-19.382,1),
       (3.372,-26.347,2),(1.141,-27.814,1),(-1.131,-33.117,1),(4.411,-37.711,2),
       (-3.141,-30.137,2),(-3.714,-37.317,1),(6.673,-39.114,2)]]
strollers('Plac Łokietka • spacer',31847,paths,palette,scale=.524)
carnaval(3.462,-22.31)

group('23  •  Oficyny i skwery')
# The approach opens out at a second square. Roofs step down around
# the gardens, leaving a diagonal sightline along the walking street.
for v,a,b in [(-31.647,-35.411,-16.171),(-38.617,-34.711,-16.117),
              (-31.271,26.811,51.711),(-38.174,26.811,49.441),
              (-44.714,-31.447,-8.141),(-43.974,21.371,50.471),
              (-53.611,-25.417,-2.711),(-53.316,30.411,47.314),
              (-62.274,-21.314,2.411),(-62.714,32.317,48.317),
              (-70.117,-14.311,5.317),(-69.341,34.171,49.317),
              (-79.541,-10.716,6.711),(-79.414,34.371,52.617),
              (-88.717,-5.471,9.411),(-88.317,37.481,57.117)]:
    street_row(edge,a,b,v,5.614,4.741,local=True)
for v,a,b in [(-48.113,16.173,27.713),(-55.417,19.371,30.313),
              (-63.171,27.614,32.171),(-68.641,27.617,33.813),
              (-74.911,6.441,15.317),(-75.117,28.947,37.317),
              (-82.117,9.316,24.171),(-82.167,30.473,41.447),
              (-90.631,10.713,22.671),(-90.737,29.173,37.441),
              (-97.111,5.671,33.647),(-97.171,37.413,58.614),
              (-106.714,8.163,47.171),(-113.171,12.717,44.411)]:
    street_row(edge,a,b,v,6.479,5.717,local=True,rich=v<-70 or b<32)

# A pair of planted islands frame the old street. Limestone paths and
# flower borders lead past the trees to the small jets in the paving.
p=city_parts()
for u,v,w,L in [(17.773,-65.941,5.376,12.611),(23.714,-66.414,3.441,10.714),
                (9.014,-67.117,6.311,4.771),(-.611,-47.711,7.411,3.317),
                (8.471,-71.271,4.117,1.941),(30.816,-85.711,11.917,2.914)]:
    patch(p,u,v,.052,w+.516,L+.571,'Pale stone')
    patch(p,u,v,.061,w,L,'Grass')
draw(p,'Ground cover • skwery')
for j,(u,v,h) in enumerate([(-2.716,-47.617,4.217),(1.616,-47.617,3.463),
                             (16.731,-61.114,3.617),(18.241,-64.171,5.411),
                             (16.371,-67.147,5.117),(18.731,-70.314,4.411),
                             (23.817,-62.137,4.711),(23.941,-65.773,4.317),
                             (23.617,-69.711,4.414),(6.413,-67.347,5.113),
                             (10.741,-67.111,4.611),(8.747,-71.271,3.347),
                             (27.114,-85.447,4.611),(31.171,-85.717,5.471),
                             (35.171,-85.617,5.317)]):
    tree(*site(u,v,.043),h,1.113,j%7==0)
for i,(u,v) in enumerate([(14.371,-40.671),(13.717,-46.317),(13.714,-50.811),
                          (13.716,-55.371),(3.471,-54.114),(14.236,-78.173),
                          (18.473,-79.374),(26.617,-79.141),(24.411,-91.171)]):
    linden(*site(u,v)[:2],plant.uniform(2.937,4.414),i%4==3)

for i,(a,b,v) in enumerate([(-23,-6,-47.871),(23,46,-51.17),(-9,1,-59.113),
                            (27,43,-58.974),(-7,5,-70.937),(29,47,-72.127),
                            (13,23,-86.833),(16,30,-101.169),(28,48,-101.47)]):
    for j in range(5):
        u=a+(b-a)*plant.uniform(.037,.967)
        grove(*site(u,v+plant.uniform(-.663,.633)),plant.uniform(3.173,5.317),
              plant.uniform(.841,1.316),plant.random()<.173)
leaves_flush()
for u,v in [(14.813,-61.113),(14.813,-69.767),(20.611,-62.414),
            (21.917,-63.411),(21.916,-69.171),(24.917,-69.817),
            (19.711,-71.711),(10.171,-65.417),(11.137,-68.33)]:
    for i in range(4):
        flowerbed(*site(u,v+.42*i,.041),.326,2*(i%2),.771)
petals.flush('Linden canopy • skwery')['breeze']=.184
blossoms.flush('Trailing flowers')


group('24  •  Fontanny')
# Seven short runs of recessed nozzles along Krakowskie Przedmieście.
# These are much shallower than the nearby display basin.
surface('Jet','dffbff',.219,.327,('88b9c7',(6.713,3.414,1.371),.021),glow=.518)
surface('Wet granite','70939c',.331,.387,('486576',(2.983,1.871,.313),.014))
p=city_parts()
for j in range(7):
    v=-34.647-j*3.711
    u=7.917
    panel(p,u,v,.043,.714,2.717,.034,'Basalt')
    panel(p,u,v,.069,.613,2.61,.021,'Wet granite')
    for i in range(7):
        y=v+(i-3)*.347
        h=.574+.276*sin(i*.681-j*.698)
        p.vertical(u,y,.091,.103,.127,'Zinc',n=7)
        p.vertical(u,y,.101,.114,.094,'Dial',n=7)
        lathe(p,u,y,[(.111,.047),(.221,.029),(.171+h*.731,.034),
                     (.144+h,.057),(.211+h,.026)],'Jet',5)
        for s in (-1,1):
            rail(p,u+.011*s,y,.168+h,u+.135*s,y+.047,.111,.009,'Jet',4)
    if j%3==0:
        flood('Fontanny • dysze',xyz(*site(u,v,.217)),2.131,.747,'8ecaf9')
    for U in (-1.217,11.341):
        if j<5:
            lamp_post(p,U,v-.738,pavement,1.811,.914,j==3)
            flood('Plac • zieleń',xyz(*site(U,v-.738,1.573)),6.117,.417,'ffbd71')
        if j%2:
            bench(p,U-.222,v-1.346,pavement,-1)
for i,(x,y) in enumerate([(15.171,-58.316),(21.671,-58.414),(21.117,-65.414),
                          (9.47,-61.417),(28.417,-80.347),(20.317,-77.114)]):
    lamp_post(p,x,y,pavement,2.477,.994,i%2==0)
    flood('Litewski • park',xyz(*site(x,y,2.117)),11.317,.613,'ffd39a')
    bench(p,x+1.117,y+.211,pavement,1)
for x,y,m in [(4.171,-44.177,'Madder'),(5.317,-44.297,'Teak'),(9.673,-62.417,'Zinc'),
              (15.941,-74.117,'Aegean'),(16.917,-74.117,'Madder')]:
    cycle(p,x,y,pavement,m)
draw(p,'Plac Litewski • fontanny')
for u,v,n,k,m in [(17.291,-52.117,2,0,['Madder','Smalt']),
                  (13.316,-37.817,2,pi/2,['Pine green','Linen']),
                  (23.171,-75.627,3,0,['Linen','Aegean'])]:
    tables('Kawiarnia • deptak',u,v,n,k,m)
    flood('Deptak • herbaciarnia',xyz(*site(u,v,.797)),7.721,.713,'ffb676')
strollers('Deptak • przechodnie',137749,[(*site(u,v,.047),n) for u,v,n in [
           (5.231,-40.171,2),(9.477,-45.713,3),(2.611,-43.214,1),
           (9.377,-51.634,2),(11.364,-55.611,1),(14.417,-58.141,3),
           (18.441,-58.411,1),(13.47,-67.711,3),(18.357,-73.744,2),
           (24.617,-74.117,2),(28.673,-79.417,1)]],palette,scale=.547)

group('25  •  Dolina Bystrzycy')
# Two rows close the block between the walls and the lanes of the far city.
street_row(edge,-42.119,-18.7,-.216,4.574,4.016,local=True)
street_row(edge,-44.317,-19.1,5.411,4.279,3.817,local=True)
# The camera looks east. Behind the roofs of the Old Town the castle stands over the valley of the
# Bystrzyca. The estates of Kalinowszczyzna, Tatary and Bronowice climb the far bank to the striped
# fields of the loess upland. The avenues and towers of the modern centre are behind the viewer.
see=town.lens


def dominicans():
    """The long nave of the Dominicans with its Renaissance gable and domed chapels."""
    p=city_parts()
    panel(p,0,3.9,-.4,2.3,7.8,2.9,'Limewash')
    p.add([(-1.29,.04,2.41),(1.29,.04,2.41),(0,.04,3.67),(-1.29,7.91,2.41),(1.29,7.91,2.41),(0,7.91,3.67)],
          [(0,3,5,2),(4,1,2,5)],'Cherry tile')
    outline=[(1.23,2.31),(1.23,2.63),(.99,2.67),(.87,2.96),(.63,3.13),(.56,3.44),(.31,3.61),(.19,3.89),(0,4.07)]
    polygon(p,[(-1.23,2.31)]+outline+[(-x,z) for x,z in outline[-2:0:-1]],-.07,.17,'Bone white')
    for z,w in ((2.27,2.53),(3.07,1.51),(3.53,.91)):
        panel(p,0,-.09,z,w,.23,.09,'Pale stone')
    for x in (-1.06,-.41,.41,1.06):
        panel(p,x,-.05,0,.17,.13,2.29,'Pale stone')
    lancet(p,0,-.11,1.17,.37,.93,'Gallery glass')
    lancet(p,0,-.11,0,.53,.87,'Oak')
    for s in (-1,1):
        panel(p,1.47*s,3.7,-.4,.67,6.9,1.71,'Limewash')
        roof=[(1.87*s,.19,1.27),(1.87*s,7.21,1.27),(1.13*s,7.21,1.93),(1.13*s,.19,1.93)]
        p.face(roof if s>0 else roof[::-1],'Sienna tile')
    for i in range(6):
        y=.83+1.19*i
        panel(p,1.17,y,1.97,.06,.31,.37,'Gallery glass')
        if i not in (1,4):
            panel(p,1.82,y,.31,.06,.29,.71,'Gallery glass')
        panel(p,1.85,y+.59,-.4,.17,.17,1.53,'Pale stone')
    for y in (2.03,5.57):
        panel(p,2.11,y,-.4,1.23,1.27,1.87,'Bone white')
        panel(p,2.11,y,1.45,1.37,1.41,.11,'Pale stone')
        lathe(p,2.11,y,[(1.5,.55),(1.97,.55)],'Bone white',8,pi/8)
        lathe(p,2.11,y,[(1.95,.64),(2.19,.57),(2.41,.36),(2.51,.13)],'Turret copper',12)
        lathe(p,2.11,y,[(2.47,.11),(2.71,.11),(2.74,.16),(2.97,.01)],'Turret copper',8)
        lancet(p,2.11,y-.7,.29,.37,.79,'Gallery glass')
    lathe(p,0,4.3,[(3.5,.17),(3.99,.17),(4.03,.23),(4.27,.11),(4.71,.01)],'Turret copper',8)
    return p


def sight(u,top,parts,turn=axis,**look):
    return town.put(parts,*town.spot(u,top),turn,**look)


town.reserve(*site(*ty)[:2],3.2,3.2,axis)
town.reserve(*site(*move(*cathedral,inclination,0,4.6))[:2],6.7,11.3,axis+inclination)
town.reserve(*castle,16.6,13.2)
town.reserve(-10.4,25.7,9.4,9.8,axis)
town.put(dominicans(),-4.85,25.2,-.5,name='Dominikanie • bazylika',scale=.93,haze=.06,flood=.34)
# Trees on the slopes of Castle Hill and around the square at its foot.
for j in range(26):
    a,r=2.399*j,.71+.29*((j*.618)%1)
    x,d=castle[0]+8.8*r*cos(a),castle[1]+7.1*r*sin(a)
    if d>castle[1]+1 or x<castle[0]-3.6 and j%2:
        town.tree(x,d,.37+.21*((j*.382)%1),castle_hill(x,d)-.05)
for j in range(12):
    x,d=move(-11.2,25.9,axis,(j%6-2.5)*1.39,4.1-3.7*(j//6)+.4*sin(2.4*j))
    town.tree(x,d,.39+.13*((j*.618)%1))
# The avenue under Castle Hill and the road to Zamość. The river stays hidden by the roofs.
town.avenue([(-52,45.),(-24,44.2),(-9,47.2),(4,46.4),(20,44.4),(52,46.)],2.1)
town.avenue([(3.05,46.6),(3.15,58.),(3.35,70.),(3.65,81.6)],1.7)

# Czwartek with the white church of St Nicholas, and the Orthodox cathedral below it.
town.hill(-24.4,42.,6.4,1.5,5.4)
town.put(bd.church(3.7,0,wall='white',roof='redtile',crossing='turret'),-24.4,42.,-.7,name='Święty Mikołaj',flood=.3)
for j in range(15):
    a=2.399*j
    town.tree(-24.4+4.4*cos(a),42.+3.7*sin(a),.41+.21*((j*.618)%1))
sight(-11.1,.4605,bd.church(4.1,2,wall='cream',roof='copper',cap='copper',head='onion',nave=.6),-.6,
      name='Cerkiew Przemienienia Pańskiego',flood=.3)
sight(-9.3,.4465,bd.church(3.1,0,wall='white',roof='redtile',crossing='turret'),-.8,name='Święta Agnieszka',flood=.3)
# Tatary: the stacks of the truck factory.
for u,h in ((-3.24,4.7),(-2.66,4.4)):
    sight(u,.4392,bd.chimney(h,steam=2.7),name='Tatary • komin')
sight(2.03,.4411,bd.church(4.1,1,wall='cream',roof='redtile',cap='copper',head='pyramid',nave=.8),-.5,
      name='Święty Michał',flood=.36)
# The brick mill by the river in Bronowice.
sight(11.4,.4535,bd.skyscraper(2.7,4.4,1.7,style='slab',tone='a8543c',podium=False,pitch=.27,storey=.41),
      name='Młyn Krauzego')
sight(12.9,.4527,bd.chimney(4.1,tone='a65b45',bands=None),name='Młyn Krauzego • komin')
estates=Random(1968)
for i in range(21):
    u=-21.3+2.13*i+estates.uniform(-.5,.5)
    if min(abs(u+2.95),abs(u-1.75))<1.1:
        continue
    sight(u,estates.choice((.4383,.4397,.4415)),
          bd.skyscraper(estates.uniform(.95,1.6),estates.choice((1.,1.7,2.4)),.6,style='slab',podium=False,
                        pitch=.16,storey=.17,tone=estates.choice(('efe7da','e9dcc6','f3ede2','e2c6ae','d7dde0'))),
          axis+estates.choice((0.,0.,.5,-.4)),name=f'Bronowice {i+1}')
quarters=Random(1317)


def kinds(x,d):
    u=x*see.scale(d)
    if hypot((x-castle[0])/9.,(d-castle[1]+4.)/12.)<1:
        return 'park'
    if d<32:
        return quarters.choice(('old','old','old','old','quarter'))
    if d<46:
        return quarters.choice(('quarter','old','quarter','villas','park'))
    if d<60:
        # Meadows and tall trees along the Bystrzyca.
        return quarters.choice(('field','park','field','park','villas'))
    if u>7:
        return quarters.choice(('estate','villas','quarter','industry','industry','copse'))
    return quarters.choice(('estate','villas','villas','quarter','villas','copse'))


def behind(x,d):
    # Everything up to the back walls of the houses along the old line of the walls is in place.
    return cos(axis)*(d-gate[1])-sin(axis)*(x-gate[0])>8.6


town.fill(kinds=kinds,where=behind,leafy=.6,lit=.36,lamps=4,apron=.5,floors=(2,3,3,4),slabs=(4,5,5,7),
          roof=('gable','hip','gable'),rise=.4,crops=('93ab5c','86a055','a5b56a','7d984f'),
          walls=('efdfc0','e4c08f','dca88a','cfd3c4','e9d6b0','d8a08c','f0e8d8'),
          roofs=('b35a40','a24b36','bd6a4b','8d4a3b','8b8f93','a9533a'))
town.stats()

# Long strips of wheat, rape and loess, with ravines full of trees between them.
fields=bd.plain('Płaskowyż Świdnicki',1569,near=81.6,far=128.,level=town.base(81.6),top=.4045,turn=.15,shrink=.42,
                cell=(2.7,17.),haze=(.24,.44),paint=60.,fill=False)
for x,d,r,h,l in ((-41,106,14,.8,10),(-17,113,13,.6,9),(5,101,11,.5,8),(24,111,14,.9,10),(47,104,12,.7,9)):
    fields.hill(x,d,r,h,l)
gully=Random(1944)
for a,b in (((-36,87),(-24,121)),((-21,88),(-27,106)),((-9,86),(-1,118)),((2.4,90),(12,112)),((15,86),(24,119)),
            ((29,88),(22,104)),((38,87),(47,120))):
    for i in range(38):
        t=i/37
        x=a[0]+(b[0]-a[0])*t+1.3*sin(9*t+a[0])+gully.uniform(-.3,.3)
        d=a[1]+(b[1]-a[1])*t+gully.uniform(-.3,.3)
        fields.tree(x,d,gully.uniform(.3,.56)*(1-.4*t))
# Two villages with white churches among the fields.
for u,top in ((6.15,.4153),(-9.9,.4128),(14.6,.4162)):
    x,d=fields.spot(u,top)
    k=fields.size(d)
    fields.put(bd.church(3.3*k,1,wall='white',head='helm',cap='copper',storeys=2),x,d,-.8,name='Wieś • kościół',flood=.34)
    p=city_parts()
    for j in range(13):
        a=2.399*j
        r=(.9+.31*j)*k
        X,Y=x+1.9*r*cos(a),d+1.1*r*sin(a)
        w,L,h,z=.97*k,.71*k,.43*k,fields.ground(X,Y)
        panel(p,X,Y,z-.2,w,L,h+.2,'Limewash')
        p.add([(X-.55*w,Y-.6*L,z+h),(X+.55*w,Y-.6*L,z+h),(X+.55*w,Y,z+1.9*h),(X-.55*w,Y,z+1.9*h),
               (X+.55*w,Y+.6*L,z+h),(X-.55*w,Y+.6*L,z+h)],[(0,1,2,3),(3,2,4,5)],'Sienna tile' if j%3 else 'Cherry tile')
        for e in (-.24,.24):
            pane(p,X+e*w,Y-L/2-.02,z+.3*h,.2*w,.45*h,'honey' if (j+(e>0))%3 else 'smoke')
        fields.reserve(X,Y,w,L)
        fields.tree(X+.9*w,Y+.4*L,.34*k)
    bd.veil(p,fields.air(d)).draw('Valley • Wsie na wyżynie',0,0,0)
fields.fill(kinds=lambda x,d: gully.choices(('field','copse'),(.974,.026))[0],paving='93905a',lamps=0,glow=.12,
            roofs=('a65a41','8c4c3a','74504a'),walls=('efe6d6','e6d3b0','d9b48e'),
            crops=('eecb6c','d6a35a','93b25c','5f8646','f2dfa4','b07a50','cfc56e','6f9450'))
bd.hills('Lasy pod Świdnikiem',[(-34,.35),(-25,.6),(-18,.32),(-11,.12),(-6,.19),(-1,.36),(4,.2),(9,.42),(15,.74),(21,.5),(27,.3),(34,.5)],
         d=150.,foot=.4049,haze=.4,sky=.1,rugged=.2,seed=4,canopy=.1,lights=45)

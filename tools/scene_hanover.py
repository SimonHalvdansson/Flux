"""Hannover • looking north across the Maschteich.

The south front of the Neues Rathaus has three tall council windows.
A walk in the Maschpark approaches the terrace obliquely over the
curving footbridge. All the masonry is in the local axes of the building.
"""
from math import radians, sqrt, tau, atan2, hypot, exp
from random import Random

from city_kit import city_bond, city_paving
from city_plots import Plots
from civic import arch, archivolt, frieze, lathe, polygon, rings, strollers
from hillside import aim_camera, color

distance, pitch, focus = 253.687,10.,4.386
aim_camera(xyz(0,-distance*cos(radians(pitch)),focus+distance*sin(radians(pitch))),
           pitch,480)
import backdrop as bd
lens=bd.Lens()
sc['orbit_target']=tuple(xyz(0,0,focus))
park=Random(1913)
random,uniform,choose=park.random,park.uniform,park.choice
angle=-.161
ox,od=-.118,.719


def transform(x,d,a,u,v):
    return x+cos(a)*u-sin(a)*v, d+sin(a)*u+cos(a)*v


def hall(u,v):
    return transform(ox,od,angle,u,v)


def place(b,label,u=0,v=0,z=0,a=0):
    return b.draw(label,*hall(u,v),z,a+angle)


group('11  •  Sandstein und Kupfer')
for name,hi,lo,rough,met,shine in [
        ('Deister','ddc7ab','af8760',.778,0,.008),
        ('Buntsandstein','e2ca9f','bc8f64',.822,0,.031),
        ('Gewände','fff0cd','debc90',.793,0,.038),
        ('Laibung','b99577','886448',.789,0,.0),
        ('Wappen','dcc4a7','c69c7c',.711,0,.014),
        ('Klinker','af462a','692723',.813,0,.0),
        ('Pfanne','e06635','a7321c',.696,.019,.0),
        ('First','e27940','ac4124',.681,.056,.009),
        ('Patina','659690','306c63',.436,.453,.032),
        ('Schindeln','7aa599','40665e',.515,.448,.018),
        ('Fries','97ba9d','559688',.445,.424,.039),
        ('Schiefer','44675c','1d3935',.475,.41,.0),
        ('Gold','ffcf5b','bb761c',.351,.651,.156),
        ('Messing','a97533','614222',.372,.542,.031),
        ('Moor','47372b','211922',.433,.364,.0),
        ('Sprosse','ffe3bf','be9e73',.576,.019,.046),
        ('Grün','38604e','112928',.364,.451,.025),
        ('Fenster','496578','19242c',.219,.394,.041),
        ('Bernstein','d88940','563024',.224,.331,.364),
        ('Ratssaal','ffd98a','973e1b',.221,.239,1.132),
        ('Saalglas','926346','29303a',.422,.284,.533),
        ('Abendglas','b88245','604336',.396,.339,.711),
        ('Festsaal','ffe0a1','cf6a21',.236,.192,1.672),
        ('Treppen','beae9e','836f5c',.703,.013,.0),
        ('Stufen','decab0','a38972',.801,.035,.018)]:
    surface(name,hi,rough,met,(lo,(6.42,5.113,3.248),.016),shine)

stone,ochre,ivory,brown,crest='Deister','Buntsandstein','Gewände','Laibung','Wappen'
brick,tile,terracotta='Klinker','Pfanne','First'
patina,sheet,verdigris,slate='Patina','Schindeln','Fries','Schiefer'
gilt,bronze,iron,ash,cedar='Gold','Messing','Moor','Sprosse','Grün'
glass,honey,amber,light='Fenster','Bernstein','Ratssaal','Festsaal'
grey,pale='Treppen','Stufen'
panes=[glass,glass,glass,glass,honey,honey,amber]
party=[honey,amber,light,amber,honey]
plinth=.844
city_bond(material(tile),course=.097)
city_bond(material(brick))
city_bond(material(stone),True)
city_paving(material(pale),.576,.358)


def disk(b,x,y,z,r,tint,depth=.047,n=14):
    b.tube((x,y,z),(x,y-depth,z),r,tint,n=n)


def sashes(b,x,y,z,w,h,m,half=True):
    b.block(x,y,z,w+.115,.091,h+.097,brown)
    b.block(x,y-.061,z,w,.054,h,m)
    b.block(x,y-.099,z+h*.185,w,.024,.027,ash)
    b.block(x,y-.098,z,.026,.031,h,ash)
    for s in [-1,1]:
        b.block(x+s*(w+.063)*.5,y-.073,z,.057,.113,h+.099,ivory)
    b.block(x,y-.078,z-h*.5-.086,w+.221,.207,.094,ochre)
    if half:
        b.block(x,y-.073,z+h*.5+.069,w+.242,.211,.091,ivory)


def arched(b,x,y,z,w,h,m,ornate=False):
    r=w*.5
    high=z+h-r
    n=14 if ornate else 8
    arch(b,x,y-.047,z,w,h,r,m,n)
    # The large garden windows have fanlights above a carved stone transom.
    b.block(x,y-.106,z+r*.176,w+.201,.225,.113,ivory)
    b.block(x,y-.096,high,w+.112,.137,.083,ash)
    for s in [-1,1]:
        b.block(x+s*(r+.043),y-.12,(z+high)*.5,.141,.18,high-z,ochre)
        b.block(x+s*(r+.048),y-.219,(z+high)*.5,.048,.053,high-z,ivory)
        b.block(x+s*(r+.063),y-.139,high,.213,.246,.092,ivory)
    archivolt(b,x,y-.178,high,r,r,.113,.157,ochre,n)
    if ornate:
        b.block(x,y-.109,(high+z)/2,w,.081,.042,ash)
        for s in [-1,0,1]:
            u=x+r*.511*s
            b.block(u,y-.138,(z+high)*.5,.051,.123,high-z,ash)
        archivolt(b,x,y-.221,high,r+.064,r+.064,.052,.071,ivory,n)
        archivolt(b,x,y-.089,high,r*.474,r*.474,.039,.034,ash,n)
        for i in range(1,8):
            a=pi*i/8
            b.tube((x,y-.126,high),(x+cos(a)*r,y-.126,high+sin(a)*r),.019,ash,n=4)
        for i in (2,4,6):
            a=pi*i/8
            k=cos(a)*(r+.114)
            t=sin(a)*(r+.114)
            disk(b,x+k,y-.202,high+t,.079,ivory,.096,8)
        b.block(x,y-.253,high+r+.061,.137,.182,.226,ivory)
    else:
        b.block(x,y-.076,(high+z)*.5,.031,.051,high-z,ash)


def column(b,x,y,z,h,r,bands=True):
    for y0,y1,w,m in [(0,.062,1.538,brown),(.061,.113,1.468,ivory),(.113,.954,1.,ochre),
                      (.873,.916,1.272,brown),(.911,.967,1.317,ivory),(.949,1.,1.524,crest)]:
        b.vertical(x,y,z+y0*h,z+y1*h,w*r,m,n=8)
    if bands:
        for j in range(3):
            v=z+h*(.372+.082*j)
            b.vertical(x,y,v,v+.047,r*1.131,ivory,n=8)


def finial(b,x,y,z,r,tint=ivory):
    lathe(b,x,y,[(z,r),(z+.72*r,r*.933),(z+.96*r,r*1.154),(z+1.18*r,r),
                 (z+r*1.871,r*.682),(z+2.913*r,.376*r),(z+4.557*r,.073*r)],tint,6)


def truss(b,x,y,z,r,h):
    """Raking gable with a pair of scrolls either side of the collar."""
    polygon(b,[(x-r,z),(x+r,z),(x+r*.366,z+h*.716),
            (x+.202*r,z+.912*h),(x,z+h),(x-.202*r,z+.912*h),(x-.366*r,z+h*.716)],y,.301,ochre)
    for s in [-1,1]:
        def line(u,k,v,t,radius):
            b.tube((x+s*r*u,y-.074,z+h*k),(x+s*r*v,y-.074,z+h*t),
                   radius,ivory,n=6)
        line(.996,.015,.358,.719,.055)
        line(.363,.716,.047,1.,.063)
        line(.523,.276,.194,.276,.073)
        disk(b,x+s*r*.742,y,z+.178*h,.123,crest,.118)
        disk(b,x+s*r*.725,y-.122,z+.183*h,.058,brown,.023,8)
        finial(b,x+s*r*.953,y-.055,z,.099)
    b.block(x,y-.114,z+h*.617,.753*r,.151,.078,ivory)
    disk(b,x,y,z+.729*h,r*.189,ivory,.116,12)
    disk(b,x,y-.112,z+.729*h,r*.103,slate,.059,12)
    arched(b,x,y-.028,z+.116,.468*r,.491*h,glass)
    finial(b,x,y,z+h-.087,.112)


group('12  •  Gartensaal')
foyer=city_parts()
foyer.block(0,5.341,1.873,16.828,8.296,3.003,stone)
foyer.block(0,1.332,2.237,6.674,2.552,3.467,ochre)
for z,h,w,d,y,m in [(.418,.291,18.541,10.443,4.484,brown),(.617,.183,18.341,10.291,4.52,stone),
                     (.796,.171,18.299,10.024,4.472,ivory),(.887,.164,17.726,9.947,4.506,brown),
                     (1.959,.107,16.951,8.472,5.335,ivory),(2.081,.084,16.918,8.447,5.326,brown),
                     (3.512,.393,16.941,8.527,5.337,ochre),(3.743,.091,17.12,8.712,5.338,ivory),
                     (3.82,.063,17.31,8.773,5.335,brown)]:
    foyer.block(0,y,z,w,d,h,m)
for z,h,t,m in [(1.733,.123,.102,ivory),(1.883,.148,.206,stone),(2.02,.113,.281,ivory),
                (2.166,.131,.143,brown),(3.803,.147,.113,brown),(3.934,.107,.279,ivory),
                (4.033,.117,.319,ochre)]:
    foyer.block(0,1.569-t*.5,z,6.863+t,3.116+t,h,m)
for j in range(9):
    x=(j-4)*.711
    arched(foyer,x,.021,.953,.439,.761,choose([glass,honey,'Saalglas']))
    if j<8:
        foyer.block(x+.355,-.061,1.348,.144,.316,.872,stone)
for j in [-1,0,1]:
    x=j*2.128
    arched(foyer,x,.021,2.163,1.498,1.611,'Saalglas' if j else 'Abendglas',True)
    for k in range(-3,4):
        theta=k*pi/8
        if k in [-3,3]:
            disk(foyer,x+.916*sin(theta),-.043,3.035+.853*cos(theta),.111,gilt,.158,9)
    truss(foyer,x,.077,4.029,1.069,1.714+.207*(j==0))
for j in range(4):
    u=(j-1.5)*2.131
    for side in [-1,1]:
        column(foyer,u+side*.098,-.266,2.012,1.888,.091,True)
        finial(foyer,u+side*.07,-.231,4.057,.122)
    foyer.block(u,-.132,3.979,.381,.379,.169,ivory)
    disk(foyer,u,-.158,3.666,.121,crest,.306,8)
    foyer.block(u,-.176,1.979,.262,.454,.254,ivory)

for sign in [-1,1]:
    for j in range(4):
        x=sign*(3.842+j*.862)
        arched(foyer,x,1.161,.974,.469,.821,choose(panes))
        arched(foyer,x,1.164,2.201,.521,1.21,choose(panes))
        foyer.block(x,1.097,2.199,.726,.338,.114,ivory)
        if j<3:
            u=x+sign*.431
            foyer.block(u,1.153,2.245,.164,.252,2.633,ochre)
            foyer.block(u,1.017,3.433,.233,.209,.144,ivory)
    for j in range(8):
        x=sign*(3.719+j*.447)
        foyer.block(x,1.109,3.621,.193,.114,.128,brown)
    side=city_parts()
    for j in range(5):
        u=(j-2)*1.034
        sashes(side,u,-.011,1.392,.522,.711,choose(panes))
        arched(side,u,-.02,2.126,.618,1.293,choose(panes))
    place(side,'Rathaus • Seitenfenster',sign*8.421,5.923,0,sign*pi/2)
place(foyer,'Gartensaal und Ratssaal')

group('13  •  Ziegel')
roof=city_parts()
frieze(roof,0,5.333,[(3.851,17.497,8.998),(5.636,13.914,5.223)],tile)
frieze(roof,0,2.216,[(4.038,6.731,4.481),(5.913,6.171,.082)],tile)
for j in [-1,0,1]:
    x=j*2.128
    h=5.723+.207*(j==0)
    frieze(roof,x,1.133,[(4.072,2.109,2.257),(h,.061,2.248)],brick)
    for s in [-1,1]:
        roof.tube((x,0,h),(x+s*1.066,0,4.057),.037,terracotta,n=6)
    roof.tube((x,0,h),(x,2.176,h),.048,terracotta,n=6)
for s in [-1,1]:
    # The long roofs carry three individual gabled attic windows.
    for j in range(3):
        x=s*(3.883+j*1.171)
        # Set the sill above the tile slope and run the short ridge
        # back into it, with a matching valley on each side.
        roof.block(x,1.582,4.168,.576,1.042,.778,stone)
        sashes(roof,x,1.026,4.287,.233,.345,glass,False)
        frieze(roof,x,1.527,[(4.534,.747,1.129),(4.957,.041,1.041)],slate)
        finial(roof,x,1.069,4.883,.065,verdigris)
    for j in range(16):
        t=j/16
        x=3.91+t*3.724
        if min(abs(x-3.883-j*1.171) for j in range(3))>.35:
            roof.tube((s*x,.834,3.858),(s*min(x,6.943),2.721,5.643),.019,
                      terracotta,n=4)
    for j in range(3):
        x=s*(4.196+j*1.726)
        roof.block(x,6.67,5.536,.326,.511,1.054,brick)
        roof.block(x,6.67,6.037,.468,.656,.109,ivory)
        roof.block(x,6.67,6.181,.379,.479,.173,brown)
place(roof,'Hannoversche Pfannen')


def bartizan(x,y,h,r,k):
    b=city_parts()
    lathe(b,0,0,[(.82,r),(.96,r),(1.093,.897*r),(h*.452,.846*r),
                  (h*.486,.99*r),(h*.536,.96*r),(h*.562,.782*r),(h*.678,.782*r)],stone,8,pi/8)
    for z,profile,m in [
            (h*.531,[(0,1.),(.081,1.077),(.14,1.059)],ivory),
            (h*.685,[(0,.836),(.103,.967),(.124,.928)],ochre)]:
        lathe(b,0,0,[(z+dz,r*w) for dz,w in profile],m,8,pi/8)
    for i in range(8):
        p=city_parts()
        y1=-.742*r
        arch(p,0,y1,.552*h,r*.31,h*.109,r*.155,choose(panes))
        archivolt(p,0,y1-.031,h*.661-r*.155,r*.155,r*.152,.046,.073,ivory,5)
        if i%2==0:
            sashes(p,0,-.829*r,h*.384,.317,.59,choose(panes),False)
            sashes(p,0,-.88*r,h*.209,.268,.519,choose(panes),False)
            finial(p,0,-.726*r,h*.697,.126)
        place(p,'Rathausturm • Nischen',x,y,0,i*pi/4)
        a=i*pi/4+pi/8
        u,v=cos(a)*r,sin(a)*r
        b.vertical(u*.846,v*.846,h*.511,h*.671,.082,ivory,n=6)
        finial(b,u*.822,v*.822,h*.667,.093,crest)
    lathe(b,0,0,[(h*.685,r*1.06),(h*.721,r*.843),(h*.782,r*.511),
                 (h*.829,r*.391)],patina,8,pi/8)
    lathe(b,0,0,[(h*.828,r*.492),(h*.846,r*.462),(h*.892,r*.308)],slate,8,pi/8)
    for i in range(8):
        a=i*pi/4+pi/8
        b.vertical(r*.343*cos(a),r*.343*sin(a),h*.83,h*.903,.044,verdigris,n=5)
    lathe(b,0,0,[(h*.898,r*.473),(h*.927,r*.241),(h*.976,r*.041)],patina,8,pi/8)
    b.vertical(0,0,h*.957,h,.019,bronze,n=5)
    b.vertical(0,0,h-.088,h,.062,gilt,.051,n=8)
    place(b,'Rathausturm • '+k,x,y)


for s in [-1,1]:
    bartizan(s*7.983,1.072,7.714,.934,'Süden')
    bartizan(s*8.128,8.662,6.987,.832,'Norden')


group('14  •  Rathausturm')
drum=city_parts()
hatch=4.967
lathe(drum,0,0,[(4.971,2.337),(6.25,2.341),(6.47,2.178),(7.781,2.184)],stone,12,pi/12)
for z,r,w,h,m in [(5.616,2.405,2.414,.131,ivory),(5.939,2.324,2.439,.081,brown),
                  (6.064,2.422,2.364,.113,ochre),(6.113,2.41,2.413,.097,ivory),
                  (7.601,2.284,2.343,.087,brown),(7.735,2.355,2.396,.133,ochre),
                  (7.867,2.422,2.432,.054,ivory)]:
    lathe(drum,0,0,[(z,r),(z+h,w)],m,12,pi/12)
# High windows opening onto the vestibule. Narrow ribs continue up
# through a pair of cornices and turn the corners of the tambour.
for i in range(12):
    a=i*tau/12
    b=city_parts()
    arched(b,0,-2.137,6.248,.739,1.197,choose([glass,honey,'Saalglas']))
    b.block(0,-2.267,6.276,.887,.273,.113,ivory)
    b.block(0,-2.251,7.53,1.01,.247,.052,brown)
    for side in [-1,1]:
        column(b,side*.489,-2.16,6.176,1.467,.081,False)
    if i%3==0:
        polygon(b,[(-.817,7.517),(.817,7.517),(0,8.493)],-2.303,.657,ochre)
        for s in [-1,1]:
            b.tube((s*.781,-2.36,7.586),(0,-2.36,8.497),.069,ivory,n=6)
            finial(b,s*.671,-2.289,7.672,.081)
        disk(b,0,-2.289,7.927,.319,ivory,.111,16)
        disk(b,0,-2.398,7.927,.266,slate,.027,16)
        disk(b,0,-2.426,7.927,.211,gilt,.036,12)
        finial(b,0,-2.277,8.436,.081)
    place(b,'Rathausturm • Bogenfenster',0,hatch,0,a)
place(drum,'Rathausturm • Tambour',0,hatch)

cupola=city_parts()
profile=[(7.856,2.368),(8.026,2.327),(8.732,2.233),(9.336,2.024),
         (9.838,1.686),(10.279,1.237),(10.561,.727)]
lathe(cupola,0,0,profile,patina,48,pi/12)
shell_faces=len(cupola.fs)-2
for i in range(12):
    a=i*tau/12+pi/12
    def rib(z,r):
        return cos(a)*(r+.022),sin(a)*(r+.022),z
    for v,w in zip(profile,profile[1:]):
        cupola.tube(rib(*v),rib(*w),.046,verdigris,n=5)
    for k,(z,r) in enumerate(profile[2:5]):
        cupola.vertical((r+.062)*cos(a),(r+.062)*sin(a),z-.05,z+.05,
                        .052,sheet,n=5)
    if not i%3:
        u,v=cos(a+pi/6)*2.26,sin(a+pi/6)*2.26
        lathe(cupola,u,v,[(5.936,.286),(7.575,.321),(7.664,.428),(7.793,.456),
                           (7.887,.33),(8.494,.289)],ochre,8)
        lathe(cupola,u,v,[(8.421,.379),(8.61,.251),(8.999,.131),(9.329,.026)],slate,8)
        cupola.vertical(u,v,9.246,9.481,.021,bronze,n=5)
        cupola.vertical(u,v,9.376,9.477,.061,gilt,.053,n=6)
        for j in range(6):
            t=j*pi/3
            cupola.vertical(u+.283*cos(t),v+.283*sin(t),7.93,8.276,.063,glass,n=5)
lathe(cupola,0,0,[(10.497,.748),(10.607,.776),(10.696,.867),
                  (10.781,.714),(10.879,.539)],sheet,12)
lathe(cupola,0,0,[(10.789,.511),(11.359,.461)],slate,12)
for i in range(12):
    a=i*tau/12
    u,v=cos(a),sin(a)
    cupola.vertical(u*.579,v*.579,10.714,11.453,.058,verdigris,n=6)
    cupola.vertical(u*.723,v*.723,10.634,10.993,.026,bronze,n=5)
    cupola.tube((u*.721,v*.721,10.984),(.721*cos(a+pi/6),.721*sin(a+pi/6),10.984),.025,
                bronze,n=4)
    if i%2:
        cupola.vertical(.547*cos(a+.253),.547*sin(a+.253),10.938,11.334,.076,amber,n=5)
lathe(cupola,0,0,[(11.361,.588),(11.444,.764),(11.517,.684),
                  (11.622,.429),(11.988,.271),(12.076,.134)],patina,12)
cupola.vertical(0,0,12.058,12.761,.029,bronze,n=6)
lathe(cupola,0,0,[(12.097,.1),(12.224,.162),(12.368,.106),(12.459,.032)],gilt,8)
polygon(cupola,[(-.017,12.531),(.484,12.619),(.256,12.711),(.433,12.822),
                 (0,12.791)],-.031,.042,gilt)
shell=place(cupola,'Kuppel • Aussicht',0,hatch)
for i in range(shell_faces):
    shell.data.polygons[i].use_smooth=True

group('15  •  Terrasse')
court=city_parts()
court.block(0,4.326,.223,19.129,12.311,.734,grey)
court.block(0,4.327,.62,19.236,12.439,.116,stone)
court.block(0,4.316,.703,19.308,12.533,.091,ivory)
court.block(0,4.324,.782,19.373,12.477,.091,pale)
for s in [-1,1]:
    court.block(s*6.196,-1.761,.914,6.965,.263,.168,brown)
    court.block(s*6.196,-1.761,1.246,7.017,.246,.094,ivory)
    for j in range(24):
        u=s*(2.817+j*.287)
        court.vertical(u,-1.758,.987,1.213,.044,stone,.076,n=6)
        if not j%6:
            court.block(u,-1.751,1.053,.257,.319,.456,stone)
            court.block(u,-1.751,1.307,.331,.367,.092,ivory)
    for j in range(2):
        x=s*(3.144+5.416*j)
        court.block(x,-2.07,.654,.479,.511,1.166,brown)
        court.block(x,-2.076,1.216,.546,.586,.135,ivory)
        city_lamp(*hall(x,-2.08),1.2835,.989,'globe',power=1.367)
    for j in range(3):
        x=s*(4.181+j*1.578)
        city_planter(*hall(x,-1.372),.829,1.086,.411,.236,mat=stone,rot=angle)
for i in range(7):
    top=.8275-(i+1)*(.8275-.284)/7
    court.block(0,-1.988-i*.189,(top+.188)/2,5.417,.19,top-.208,grey)
    court.block(0,-1.998-i*.189,top-.018,5.433,.206,.036,pale)
place(court,'Gartensaal • Freitreppe')

group('16  •  Maschteich')
def lip(x):
    # Leave room between the east end of the oblique terrace and the
    # lake for a continuous path past the lamp plinths and dahlias.
    return (-6.971+1.534*sin(x*.129-.127)+.72*sin(.436*x-.317)+.345*cos(.696*x)
            -2.189*exp(-((x-8.67)/5.921)**2))


def height(x,d):
    return min(.249,.203*(d-lip(x))+.021)


def lawn(i,j):
    # The park ends on Friedrichswall, the first street of the city behind it.
    x=(i-96)*.827
    d=lip(x)+(15.1-lip(x))*j/34
    return xyz(x,d,height(x,d))


surface('Wiese','919e44',.866,texture=('516a39',(2.043,2.16,1.262),.042))
grid_mesh('Road bed',192,34,lawn,'Wiese')
nt=material('Fjord').node_tree
a,b=nt.nodes['Color Ramp'].color_ramp.elements
a.color=color('22636b')
b.color=color('75a499')
nt.nodes['Bump'].inputs['Distance'].default_value=.0043
nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.083
nt.nodes['Principled BSDF'].inputs['Metallic'].default_value=.436


def breadth(d):
    """Half the width of the picture at this depth, with room for the swing between the tabs."""
    return lens.reach(d)+.1*max(0,-d)


def ripple(i,j):
    # End behind the southernmost bend. Water below the lawn never
    # reaches the camera, but its projection would fill a third of a map.
    d=-99.92+j*.528
    x=(i/75-1)*breadth(d)
    wave=sin(3.624*d-.58*x+.452*cos(x+.919*d))+.328*cos(4.481*d+x)
    return xyz(x,d,wave*.0066)


grid_mesh('Inlet',150,206,ripple,'Fjord')


group('17  •  Maschpark')
from hillside import Batch, foliage
from mathutils import Vector
surface('Leineweg','dec791',.779,texture=('ae9267',(3.624,3.515,4),.021))
surface('Rasen','8aa239',.850,texture=('536438',(6.4,4.719,2.99),.018))
surface('Ufer','9d8b58',.842,texture=('65532f',(4.5,5.716,3.316),.042))


def footpath(label,fn,w,tint='Leineweg',group='Ground cover',n=36):
    b=city_parts()
    pts=[fn(j/n) for j in range(n+1)]
    left,right=[],[]
    for j,(x,y,z) in enumerate(pts):
        a=pts[max(0,j-1)]
        c=pts[min(j+1,n)]
        s=atan2(c[1]-a[1],c[0]-a[0])
        left.append((x-w*.5*sin(s),y+w*.5*cos(s),z))
        right.append((x+w*.5*sin(s),y-w*.5*cos(s),z))
    for j in range(n):
        b.add([right[j],right[j+1],left[j+1],left[j]],[(0,1,2,3)],tint)
    b.draw(group+' • '+label,0,0,0)


def walk(t):
    x=t*83-41.5
    return x,lip(x)+2.233+.373*sin(x*.287),.277


footpath('Maschteich',walk,1.242,n=122)
# Splay the foot of the stairs to meet the meander. Each strip ends
# on the path centreline so the far corner cannot jut over the lake.
apron=city_parts()
for i in range(16):
    a,b=-2.472+i*.309,-2.472+(i+1)*.309
    front=[(*hall(u,-3.116),.28) for u in (a,b)]
    back=[(*walk(.5+(u-1.159)/83)[:2],.28) for u in (a,b)]
    apron.add(front+back,[(0,2,3,1)],'Leineweg')
apron.draw('Ground cover • Freitreppe',0,0,0)
for s in [-1,1]:
    reach=20.53 if s<0 else 16.74
    footpath('Terrasse',lambda t:(*hall(s*(9.361+t*1.751),-1.429-.327*t),.27),1.37,n=10)
    footpath('Rathaus',lambda t:(*hall(s*(10.813+.675*sin(t*pi)),12.137-reach*t),.283),
             1.857,n=18)
flowerbed=city_parts()
for side in [-1,1]:
    for k in range(13):
        u=side*(3.16+.469*k)
        x,y=hall(u,-2.433)
        flowerbed.block(u,-2.417,.378,.516,.537,.256,'50642b')
        for i in range(3):
            h=uniform(.491,.633)
            flowerbed.vertical(u-.157+i*.153,-2.541,.406,h,.113,
                               choose(['ed7441','d14730','fab535','eab1b0']),n=5)
    for x in [3.732,6.105,8.333]:
        city_lamp(*hall(x*side,-3.042),.249,1.022,'classic',power=1.146)
        city_planter(*hall((x+.581)*side,-3.021),.249,.662,.353,.207,mat=grey,rot=angle)
place(flowerbed,'Ground cover • Dahlien')
crowd=[(*hall(x,y),z,n) for x,y,z,n in [
    (-2.6,-1.281,.8275,2),(1.487,-1.373,.8275,2),(4.282,-1.018,.8275,1),
    (6.372,-1.041,.8275,3),(-6.581,-.947,.8275,2),(-4.738,-1.059,.8275,1),
    (-.374,-3.573,.284,3),(-.503,-3.861,.284,2),(1.576,-3.591,.284,1)]]
for x in [-15.478,-10.996,-4.862,-2.145,.553,5.513,6.179,9.372,12.135]:
    crowd.append((*walk(.5+x/83),choose([1,2,2,3])))
strollers('Spaziergang',1913,crowd,['383a38','892829','f6ece3','cc822e','525064','83818c'],.271)


def seat(x,y,z,a):
    b=city_parts()
    for i in [-1,0,1]:
        b.block(0,i*.062,.136,.759,.057,.033,'80452b')
    for i in range(2):
        b.block(0,.081,.253+i*.051,.764,.027,.046,'904c30')
    for i in [-1,1]:
        for j in [-1,1]:
            b.vertical(.292*i,.072*j,0,.143,.017,iron,n=5)
        b.vertical(.29*i,.081,.132,.321,.017,iron,n=5)
    b.draw('Parkbank',x,y,z,a)


for x in [-26.1,-23.8,-17.432,-8.736,5.071,7.412,13.331,16.539,25.627]:
    u,v,z=walk(.5+x/83)
    a=atan2(walk(.5+(x+.3)/83)[1]-walk(.5+(x-.3)/83)[1],.6)
    seat(*transform(u,v,a,0,.814),.249,a)
    city_lamp(*transform(u,v,a,-.772,.763),.249,1.21,'classic',power=.96)

# Four uneven curving banks break the reflection by the bridge and give
# the swans a clear route through the centre of the Maschteich.
turns=[(-24.77,-16.11,15.773,16.217,.087),
       (21.109,-13.517,10.289,22.013,-.136),
       (15.583,-52.997,14.966,12.851,-.174),
       (-19.711,-69.915,15.615,12.242,.727)]


def island(i,t,r,z=None):
    x,y,w,d,a=turns[i]
    q=(1+.065*cos(4*t+i)+.037*sin(7*t+i*.716))*r
    if z is None:
        z=min(.516,(1.-r)*3.529)+.026
    u,v=transform(x,y,a,q*w*cos(t),q*d*sin(t))
    # Round off the two northern peninsulas where they meet the lawn.
    # The return paths and their trees must stay this side of the shore.
    if i<2 and v>y:
        v=y+(v-y)*(.632,.397)[i]
    return u,v,z


for i in range(len(turns)):
    grid_mesh('Road bed',96,8,lambda a,b:xyz(*island(i,-pi*a/48,.003+b*.124625)),'Rasen')
    footpath('Promenade',lambda t:island(i,t*tau,.721,.569),1.054,n=93)

# Join the raised loops to the lakeside path across the neck of each
# peninsula. Use a solid bank and a short level landing at both ends.
for i,t in [(0,1.116),(1,1.712)]:
    x,y,_=island(i,t,.721)
    end=walk(.5+x/83)[1]
    link=city_parts()
    def row(k):
        z=.57-.29*max(0,min(1,(k-.257)/.642))
        d=y+(end-y)*k
        return [(x+u,d,h) for u,h in ((-.676,.034),(-.512,z),(.512,z),(.676,.034))]
    rings(link,[row(k) for k in (0,.257,.899,1)],'Leineweg')
    link.draw('Ground cover • Promenadensteg',0,0,0)

def edge(x):
    return -90.031-3.797*sin(x*.171)+1.447*sin(.498*x)


grid_mesh('Road bed',68,14,lambda a,b:xyz((34-a)*1.236,edge((34-a)*1.236)-2.51*b,
                                       min(1.1,b*.55)+.037),'Wiese')
footpath('Südufer',lambda t:((t-.5)*78,edge((t-.5)*78)-9.372,1.177),1.803,n=73)


def shown(x,d,h,r=1.):
    """Whether a plant of this height and radius can enter the picture, with room for the tilt."""
    return abs(x)-r<breadth(d) and lens.see(x,d,h)[1]<1.08


group('18  •  Maschparkbrücke')
# The rail follows an elliptical rise. Two webs and their cross ties
# are modelled separately so the water shows between the arches.
ax,ay,_=island(2,2.541,.721)
bx,by,_=island(1,3.96,.721)
run=hypot(bx-ax,by-ay)
heading=atan2(by-ay,bx-ax)


def arch_height(t):
    return .581+1.866*(1-(2*t-1)**2)**1.543


def girder(t):
    return -.103+2.148*sin(pi*t)**.94


def crossing(t,w=0,z=0):
    return *transform(ax,ay,heading,t*run,w),arch_height(t)+z


def bridge_level(x,d,z):
    # Fit the walker to the straight piece of deck under their feet.
    k=36*((x-ax)*cos(heading)+(d-ay)*sin(heading))/run
    i=int(k)
    return arch_height(i/36)*(1+i-k)+arch_height((i+1)/36)*(k-i)


bridge=city_parts()
for s in [-1,1]:
    for i in range(36):
        t,u=i/36,(i+1)/36
        x,y=t*run,u*run
        a,b=arch_height(t),arch_height(u)
        k=.483*s
        p,q=girder(t),girder(u)
        bridge.add([(x,0,a),(y,0,b),(y,k,b),(x,k,a)],[(0,1,2,3) if s>0 else (0,3,2,1)],pale)
        for w,z0,z1,r,m in [
                (k,a-.036,b-.036,.058,cedar),(k,a+.096,b+.096,.024,cedar),
                (k,a+.417,b+.417,.031,cedar),(k,a+.454,b+.454,.024,bronze),
                (k*.883,p,q,.077,slate),(k*.883,p+.142,q+.142,.044,patina)]:
            bridge.tube((x,w,z0),(y,w,z1),r,m,n=6)
        bridge.vertical(x,k,a-.083,a+.434,.026,cedar,n=6)
        bridge.tube((x,k,a+.106),(y,k,b+.404),.015,cedar,n=4)
        bridge.tube((x,k,a+.411),(y,k,b+.118),.015,cedar,n=4)
        bridge.tube((x,k*.883,p),(x,k*.883,a),.038,iron,n=4)
        if s>0 and i%2==0:
            bridge.tube((x,-.479,a-.081),(x,.479,a-.081),.056,iron,n=4)
        if i%6==0:
            bridge.vertical(x,k,a+.421,a+.517,.047,bronze,.024,n=6)
    bridge.vertical(run,k,b-.083,b+.434,.026,cedar,n=6)
    bridge.vertical(run,k,b+.421,b+.517,.047,bronze,.024,n=6)
    for u in (5/36,31/36):
        seat_height=girder(u)-.048
        bridge.block(run*u,.386*s,(seat_height-.26)/2,.929,.459,seat_height+.26,grey)
        bridge.block(run*u,.386*s,seat_height,.704,.498,.102,stone)
        x,y,z=crossing(u,.61*s)
        bridge.block(run*u,.526*s,z-.063,.246,.377,.126,cedar)
        city_lamp(x,y,z,.951,'globe',power=1.028)
    for t in [.215,.287,.359,.641,.713,.785]:
        bridge.tube((run*t,k*.883,girder(t)),(run*(t+.044),k*.883,arch_height(t+.044)),
                    .031,slate,n=4)
bridge.draw('Maschpark • Brücke',ax,ay,0,heading)
strollers('Über den Teich',1914,[(*crossing(t,w),n) for t,w,n in
                                 [(.21,.232,1),(.468,-.234,2),(.573,.16,3),(.856,-.071,2)]],
          ['324b63','fadaaf','b34626','393141'],.298,ground=bridge_level)

group('19  •  Innenstadt')
# North of the town hall: the old town round the Market Church, the rebuilt centre, the station
# with its television tower, then Linden, Herrenhausen and the plain that runs up to the heath.
lots=Plots()
lots.reserve(*hall(0,4.324),19.43,12.58,angle)
for side in (-1,1):
    lots.reserve(*hall(side*11.15,5.51),2.763,14.21,angle,fixed=True)
town=bd.City('Hannover',1241,near=15.,far=126.,start=13.4,top=.42,level=.215,turn=-.19,shrink=.36,
             cell=(9.8,8.6),storey=.64,pitch=.46,street=.62,haze=(.03,.54),paint=81.)
scale_at=town.lens.scale
copper,copper_dark='6fa793','4f8877'


def spot(u,d):
    """The place at depth d that appears u metres right of the middle of the frame."""
    return u/scale_at(d,town.ground(0,d)),d


def cube(p,x,y,z0,z1,w,l,a,wall,lid):
    """A turned box with windows on its walls and a plain roof."""
    c,s=cos(a),sin(a)
    ring=[(x+u*c-v*s,y+u*s+v*c) for u,v in ((-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2))]
    for k in range(4):
        q,r=ring[k],ring[(k+1)%4]
        p.face([(*q,z0),(*r,z0),(*r,z1),(*q,z1)],wall)
    p.face([(*q,z1) for q in ring],lid)


def market_church():
    """St George and St James: a brick hall under one steep roof, and a tower that ends in four gables."""
    p=city_parts()
    red,dark,tiles='a4502f','7a3a26',bd._matter('a24a31',shade=.8,grain=2.6)
    p.block(2.95,0,.95,4.3,2.9,1.9,red)
    p.add([(x,y,z) for x in (.7,5.1) for y,z in ((-1.56,1.82),(1.56,1.82),(0,4.3))],[(0,3,5,2),(4,1,2,5)],tiles)
    lathe(p,5.1,0,[(0,1.4),(1.9,1.4)],red,10)
    lathe(p,5.1,0,[(1.82,1.55),(4.3,.03)],tiles,10)
    for i in range(5):
        bd._pane(p,1.38+.8*i,0,0,1.462,0,.38,.36,1.32,'cool',True)
        p.block(.98+.8*i,-1.52,.92,.17,.24,1.84,dark)
    for i,z in ((0,2.5),(1,2.5),(2,2.5),(3,2.5),(.5,3.2),(1.5,3.2),(2.5,3.2)):
        # Hatches in the tiles, each as large as a house front.
        p.block(1.6+.86*i,.03-1.56*(4.3-z)/2.48,z+.05,.17,.2,.2,dark)
    p.block(2.9,0,4.3,4.4,.09,.09,dark)
    w=1.86
    bd._square(p,0,0,[(0,w*1.05),(1.9,w*1.05),(1.9,w),(6.1,w)],red)
    for z in (1.9,3.1,4.35,6.04):
        p.block(0,0,z,w*1.06,w*1.06,.1,dark)
    for k in range(4):
        a=k*pi/2
        for u in (-.42,.42):
            bd._pane(p,0,0,a,w/2+.012,u,4.52,.42,1.36,'cool',True)
            bd._pane(p,0,0,a,w/2+.012,u,3.24,.3,.94,dark,True)
        face=[bd._turned(0,0,a,.36*cos(i*pi/6),w/2+.03) for i in range(12)]
        p.face([(*q,2.52+.36*sin(i*pi/6)) for i,q in enumerate(face)],'f0dfae')
    # Four gables carry two crossing roofs, with a slim spire where they meet.
    c,z,g=.96,6.09,1.62
    tips=[bd._turned(0,0,k*pi/2,0,c) for k in range(4)]
    corner=[bd._turned(0,0,k*pi/2,c,c) for k in range(4)]
    for k in range(4):
        p.face([(*corner[k-1],z),(*corner[k],z),(*tips[k],z+g)],red)
        p.face([(*corner[k],z),(*tips[(k+1)%4],z+g),(0,0,z+g)],copper_dark)
        p.face([(*corner[k],z),(0,0,z+g),(*tips[k],z+g)],copper_dark)
        for u,h in ((-.34,.62),(0,1.06),(.34,.62)):
            bd._pane(p,0,0,k*pi/2,c+.01,u,z+.1,.2,h,'e6cfae',True)
    lathe(p,0,0,[(z+.7*g,.36),(z+g+.42,.36)],copper,8)
    lathe(p,0,0,[(z+g+.38,.45),(z+g+.72,.2),(9.5,.012)],copper,8)
    return p


def old_town_hall():
    """Brick Gothic beside the church, with stepped gables at both ends and two more along the front."""
    p=city_parts()
    red,trim='9c4a30','d9b48c'
    p.block(0,0,.8,4.4,1.5,1.6,red)
    p.add([(x,y,z) for x in (-2.2,2.2) for y,z in ((-.8,1.55),(.8,1.55),(0,2.7))],[(0,3,5,2),(4,1,2,5)],'8f3b2b')
    for x,y,w,h,turned in ((-1.05,-.72,1.3,1.2,0),(1.05,-.72,1.3,1.2,0),(-2.2,0,1.6,1.4,1),(2.2,0,1.6,1.4,1)):
        for i in range(5):
            k,z=w*(1-.2*i),1.55+h*(i+.5)/5
            p.block(x,y,z,*((.16,k) if turned else (k,.16)),h/5+.02,red)
            p.block(x,y,z+h/10,*((.22,k+.04) if turned else (k+.04,.22)),.045,trim)
    for i in range(8):
        bd._pane(p,-1.86+.53*i,0,0,.757,0,.78,.26,.6,'honey' if i%3 else 'cool',True)
        bd._pane(p,-1.86+.53*i,0,0,.757,0,.12,.28,.46,'cool',True)
    for x in (-1.05,1.05):
        for u in (-.3,0,.3):
            bd._pane(p,x,0,0,.81,u,1.66,.17,.62 if u else .92,'e6cfae',True)
    return p


def palace():
    """The Leineschloss, seat of the state parliament: a long pale front with a columned porch."""
    p=city_parts()
    tone,trim='e3d3b5','f3e7cf'
    p.block(0,0,.9,7.4,1.9,1.8,tone)
    p.block(0,0,1.82,7.56,2.06,.1,trim)
    frieze(p,0,0,[(1.87,7.5,2.),(2.3,6.,.3)],'7b8087')
    for i in range(15):
        for z,h in ((.18,.42),(.78,.5),(1.4,.26)):
            if abs(i-7)>2:
                bd._pane(p,(i-7)*.49,0,0,.962,0,z,.2,h,'honey' if (3*i+round(7*z))%4==0 else 'cool')
    p.block(0,-1.2,.21,2.6,.7,.42,trim)
    for i in range(6):
        p.vertical((i-2.5)*.44,-1.42,.42,1.74,.075,trim,n=7)
    p.block(0,-1.2,1.82,2.6,.72,.18,trim)
    polygon(p,[(-1.36,1.9),(1.36,1.9),(0,2.46)],-1.52,.7,trim)
    return p


def anzeiger():
    """The newspaper tower of 1928: dark clinker in upright folds, touched with gold, under a green dome."""
    p=city_parts()
    wall=bd.facade('8d4530',.25,.35,pane=(.5,.74),frame='7a3a28',lit=.5)
    cube(p,0,0,0,4.2,2.5,2.5,0,wall,'8d4530')
    for k in range(4):
        for i in range(10):
            x,y=bd._turned(0,0,k*pi/2,(i-5)*.25,1.26)
            p.block(x,y,2.16,.07,.07,4.32,'a9573a' if i%2 else 'c48a45')
    lathe(p,0,0,[(4.2,1.12),(4.62,1.12),(4.62,1.2),(4.72,1.2)],'9a4d35',16)
    lathe(p,0,0,[(4.72,1.12),(5.02,1.08),(5.4,.87),(5.68,.54),(5.8,.17)],copper,24)
    lathe(p,0,0,[(5.78,.18),(6.02,.16),(6.14,.01)],copper_dark,8)
    return p


def telemoritz(h):
    """The first television tower, a concrete shaft behind the station with a stack of open platforms."""
    p=city_parts()
    lathe(p,0,0,[(0,.04*h),(.1*h,.03*h),(.47*h,.023*h)],'d9d3c8',12)
    lathe(p,0,0,[(.47*h,.04*h),(.62*h,.04*h),(.66*h,.018*h)],'e8e3da',12)
    for z,r in ((.47,.066),(.505,.076),(.54,.076),(.575,.076),(.61,.066)):
        lathe(p,0,0,[(z*h-.007*h,.6*r*h),(z*h,r*h),(z*h+.006*h,r*h)],'cdc6ba',14)
    for i in range(6):
        a,b=(.66+.34*k/6 for k in (i,i+1))
        p.vertical(0,0,a*h,b*h,(.0135-.0017*i)*h,('c8503c','f1ece2')[i%2],(.0118-.0017*i)*h,n=6)
    for z in (.47,.66,1.):
        p.block(0,-.03*h if z<.5 else 0,z*h,*([.012*h]*3),bd._spark('ff4a30',9.))
    return p


def telemax(h):
    """282 m on a square shaft: seven aerial platforms and a cube that hangs off to one side."""
    p=city_parts()
    pale='dcd8d0'
    p.block(0,0,.33*h,.042*h,.042*h,.66*h,pale)
    p.block(-.026*h,-.014*h,.435*h,.076*h,.076*h,.074*h,'e9e6df')
    p.block(-.026*h,-.053*h,.437*h,.07*h,.004*h,.02*h,'honey')
    for i in range(7):
        p.block(0,0,(.482+.026*i)*h,.082*h,.082*h,.007*h,'c9c4ba')
    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
        p.tube((.017*h*i,.017*h*j,.66*h),(.008*h*i,.008*h*j,.86*h),.004*h,'c8503c',n=4)
    for i in range(5):
        p.block(0,0,(.68+.04*i)*h,(.034-.0038*i)*h,(.034-.0038*i)*h,.006*h,'f1ece2')
    p.vertical(0,0,.86*h,h,.011*h,'c8503c',.009*h,n=8)
    for z in (.48,.86,1.):
        p.block(0,-.044*h if z<.5 else 0,z*h,*([.012*h]*3),bd._spark('ff4a30',9.))
    return p


def linden(h):
    """The three warm brothers of Linden: boiler houses with shoulders, each under its own stack."""
    p=city_parts()
    p.block(0,.24*h,.11*h,2.3*h,.5*h,.22*h,'b7b0a5')
    for i in (-1,0,1):
        x=.68*i*h
        p.block(x,0,.29*h,.36*h,.4*h,.58*h,'ded9d0')
        p.block(x,0,.635*h,.24*h,.26*h,.13*h,'c9c3b9')
        lathe(p,x,0,[(.7*h,.066*h),(h,.052*h)],'e6e2da',10)
        lathe(p,x,0,[(.93*h,.058*h),(.96*h,.057*h)],'c2503a',10)
        for s in (-1,1):
            p.block(x+.13*s*h,-.204*h,.31*h,.03*h,.012*h,.5*h,bd._spark(('d8407e','ff5a3c')[i%2],2.4))
        p.block(x,0,1.005*h,*([.022*h]*3),bd._spark('ff4a30',9.))
    return p


def nordlb():
    """The bank by the Aegi: a glass court, and above it boxes stacked at odd angles."""
    p=city_parts()
    glass=bd.facade('8ca3b0',.2,.3,pane=(.92,.8),frame='c8d3d8',glass=('47667a','a4c1cd'),lit=.46)
    for x,y,z0,z1,w,l,a in ((0,-1.5,0,1.7,5.4,.8,0),(-2.3,.5,0,1.7,.8,3.2,0),(2.3,.5,0,1.7,.8,3.2,0),
                            (.1,.5,0,2.7,2.3,1.9,.1),(.1,.4,2.7,3.6,2.9,2.,-.32),(.0,.45,3.6,4.8,2.2,2.1,.34),
                            (.25,.35,4.8,5.7,2.8,1.8,-.12),(-.1,.4,5.7,6.6,1.9,1.8,.3)):
        cube(p,x,y,z0,z1,w,l,a,glass,'aebcc2')
    return p


def opera():
    """Laves's court theatre: a columned porch before a sandstone block with a green roof."""
    p=city_parts()
    tone,trim='ead9b8','f6ead0'
    p.block(0,0,.62,5.,2.5,1.24,tone)
    p.block(0,.1,1.4,2.7,2.4,.42,tone)
    p.block(0,0,1.25,5.12,2.6,.08,trim)
    frieze(p,0,.1,[(1.61,2.86,2.56),(2.06,1.3,.3)],copper)
    for s in (-1,1):
        frieze(p,1.95*s,0,[(1.29,1.2,2.5),(1.46,.7,1.8)],copper)
    for i in range(11):
        bd._pane(p,0,0,0,1.262,(i-5)*.45,.66,.2,.42,'honey')
    for i in range(8):
        p.vertical((i-3.5)*.37,-1.72,0,1.06,.055,trim,n=6)
    p.block(0,-1.6,1.12,2.9,.76,.12,trim)
    return p


def aegidien():
    """St Giles lost its roof in 1943 and stays open to the sky as a memorial."""
    p=city_parts()
    tone,trim='c7b498','dccbb0'
    bd._shaft(p,-2.35,0,0,3.3,1.15,tone,trim,3,pointed=True)
    frieze(p,-2.35,0,[(3.3,1.25,1.25),(3.44,1.15,1.15),(3.7,.4,.4)],copper_dark)
    p.block(.8,0,.03,4.6,1.7,.06,'7b8c55')
    for y in (-.95,.8):
        for i,top in enumerate((1.95,1.8,2.,1.66,1.86)):
            # Empty pointed windows in what is left of the nave.
            x=-1.45+.84*i
            polygon(p,[(x+u,z) for u,z in ((0,0),(.2,0),(.2,1.02),(.42,1.42),(.64,1.02),(.64,0),
                                           (.84,0),(.84,top),(0,top))],y,.15,tone)
            p.block(x+.42,y+.075,.24,.5,.13,.48,tone)
            p.block(x,y+.075,.98,.13,.3,1.96,trim)
    for a in (-.9,0,.9):
        p.block(2.86+.55*cos(a),.75*sin(a),.8,.2,.26,1.6,tone)
    return p


def along(way):
    return [spot(u,d) for u,d in way]


town.put(market_church(),*spot(-6.95,31.),-.1,name='Marktkirche',haze=.04,flood=.34)
town.put(old_town_hall(),*spot(-7.4,19.3),-.12,name='Altes Rathaus',haze=.03,flood=.24)
town.reserve(*spot(-7.3,16.9),6.2,1.5)
town.put(anzeiger(),*spot(-8.55,45.),.2,name='Anzeiger-Hochhaus',haze=.1,flood=.2)
town.put(bd.church(5.4,wall='c9b79a',cap=copper,head='needle'),*spot(-10.6,37.),.8,name='Kreuzkirche',flood=.3)
town.put(palace(),*spot(-12.4,19.8),-.06,name='Leineschloss',haze=.03,flood=.3)
town.put(bd.church(4.6,wall='a4502f',roof='7c4a40',cap=copper,head='spire'),*spot(-13.2,53.),.6,
         name='Christuskirche',flood=.3)
town.put(bd.skyscraper(4.3,2.,.9,style='stone',tone='e6dcc8',podium=False),*spot(-15.,58.),.3,
         name='Conti-Hochhaus',haze=.15)
town.put(linden(4.4),*spot(-18.3,72.),.12,name='Heizkraftwerk Linden',haze=.18)
town.put(telemoritz(7.),*spot(5.2,58.),name='Telemoritz',haze=.14)
town.put(bd.skyscraper(3.2,1.9,1.3,style='ribbon',tone='d9d3c7',podium=False),*spot(8.3,60.),.25,
         name='Hochhaus am Raschplatz',haze=.16)
town.put(bd.skyscraper(4.1,2.3,1.,style='slab',tone='e3ddd2',podium=False),*spot(11.3,63.),-.2,
         name='Hochhaus Lister Tor',haze=.17)
town.put(aegidien(),*spot(10.3,19.),-.1,name='Aegidienkirche',haze=.03,flood=.4,clear=.6)
town.put(opera(),*spot(9.6,39.5),.1,name='Opernhaus',haze=.07,flood=.42)
town.put(nordlb(),*spot(14.2,24.),.24,name='NORD/LB',haze=.05)
town.put(telemax(9.8),*spot(18.7,84.),.5,name='Telemax',haze=.22)
town.avenue([(-62,23.5),(-20,16.6),(16,15.6),(64,15.6)],1.9,trees=False)
# Berliner Allee and Vahrenwalder Straße run north past the station, dead straight into the heath.
town.avenue(along([(7.75,15.4),(7.6,24),(7.4,34),(7.1,44),(6.8,54),(6.55,64),(6.4,74),(6.3,84)]),2.7)
town.river([(-84,20),(-52,21.5),(-38,25),(-31.5,33),(-31,44),(-34,55),(-42,64),(-60,70),(-90,73)],5.,trees=False)
town.reserve(-46,19,38,8)
bank=Random(1946)
for _ in range(52):
    town.tree(bank.uniform(-46,-26.5),bank.uniform(16.2,23),bank.uniform(.3,.6))
# The front of the city meets the park without a hedge of its own.
street_tree=town._street_tree
town._street_tree=lambda x,d,m: street_tree(x,d,m) if d>22 else None
# The lime avenue to the gardens of Herrenhausen.
limes=along([(-13.6,64),(-14.7,83)])
town.avenue(limes,2.6)


def district(x,d):
    u=x*scale_at(d,town.ground(0,d))
    if abs(u)<3 and d<36:
        return None
    if u<-14.5 and d<27:
        return 'park'
    if 8<u<12.4 and 21<d<36:
        return 'square'
    if d<50:
        return 'old' if -13.5<u<-3 and d<42 else 'quarter'
    if -16.8<u<-11.6 and d>62 or u>12.2+.16*(74-d) and 50<d<79:
        return 'copse'
    if d<74:
        return town.rng.choice(('quarter','quarter','quarter','villas','park'))
    return town.rng.choice(('villas','park','quarter') if -7<u<4.5 else ('villas','estate','park'))


town.fill(district,where=lambda x,d: d<82,floors=(3,4,4,5),roof=('gable','hip','flat','hip','flat'),
          lit=.42,glow=.65,lamps=6,apron=.5,
          walls=('f0e2ca','e6cfa8','d9a67c','b9674a','efe9de','d8c4a4','c98a66'),
          roofs=('a9523b','8f4a3c','b9644a','6d6166','7f5a4e','a04c38'),crops=('5f7a42',),slabs=(4,5,5,7))
town.stats()

# Fields, woods and wind turbines up to a low, wooded skyline.
land=bd.City('Norddeutsche Tiefebene',1866,near=79.,far=126.,level=0.,top=.42,turn=.16,shrink=.5,
             cell=(6.4,8.),storey=.34,pitch=.27,street=.08,warp=.2,haze=(.26,.5),paint=79.)
land.base=town.base
land.spark=lambda *place: None  # no street lamps between the fields
mesh('Valley • Tiefebene',[xyz(x,d,town.ground(0,d)-.1) for d in range(78,130,4) for x in (-90,90)],
     [(2*i,2*i+1,2*i+3,2*i+2) for i in range(12)],bd._matter('86915a',land.haze,land.sky))
draw=Random(1714)
land.fill(lambda x,d: draw.choices(('field','copse','villas'),(.68,.26,.06))[0],
          crops=('8f9c55','c9b36a','7a9350','b5a45e','a3a659'),paving='8d9160',lawn='7f8f55',
          walls=('efe6d6','c98a66'),roofs=('a65a41','8c4c3a'),floors=(1,2,2),leafy=.7,lamps=0,glow=.05)
for u,d,h in ((-13.4,108.,2.9),(-12.2,112.,2.8),(-10.9,106.,3.),(2.9,110.,2.7),
              (4.,106.,2.9),(11.9,108.,2.9),(13.1,113.,2.7),(14.4,107.,3.)):
    bd.put(bd.turbine(h,angle=draw.uniform(0,2),tone='eceae6'),'Tiefebene • Windrad',*spot(u,d),
           town.ground(0,d),draw.uniform(-.4,.4),haze=.16,paint=True)
bd.hills('Brelinger Berg',[(-34,.14),(-20,.2),(-13,.3),(-9,.46),(-6,.26),(0,.16),(6,.2),(11,.14),(18,.2),(34,.14)],
         d=165.,foot=.4193,haze=.48,lights=16,seed=5)
# The white heap of a potash mine. Its range dives below the fields on both sides.
bd.mountains('Kalihalde',[(-34,-2),(14.5,-2),(14.7,0),(15.5,.56),(15.7,.62),(17.1,.78),(17.3,.74),
                          (18.1,0),(18.3,-2),(34,-2)],
             d=150.,foot=.4196,haze=.16,rugged=.34,treeline=0.,rock=('d3cbc8','8c8690'),seed=8,detail=.6)
park.seed(1928)


group('20  •  Am Wasser')
# The old willows reach down and almost touch the lake. Clumps at
# different distances are kept apart so the hanging strands can overlap.
import numpy as np
from hillside import TreeSpan


def visible(quads,ray):
    """Draw a plant into a depth buffer along the ray. Returns the visible share of each leaf."""
    away=ray/np.linalg.norm(ray)
    side=np.cross((0.,0.,1.),away)
    side/=np.linalg.norm(side)
    axes=np.stack((side,np.cross(away,side)),1)
    u,v=(np.array(q)[:,None] for q in zip(*((a,b) for a in (.12,.37,.63,.88) for b in (.12,.37,.63,.88))))
    p=np.einsum('kc,ncj->nkj',np.concatenate(((1-u)*(1-v),u*(1-v),u*v,(1-u)*v),1),quads)
    near=p@away
    size=.146*np.median(np.linalg.norm(quads[:,2]-quads[:,0],axis=1))
    cell=np.floor(p@axes/size).astype(int)
    cell-=cell.min((0,1))
    cell=cell[...,0]*(cell[...,1].max()+1)+cell[...,1]
    front=np.full(cell.max()+1,-1e9)
    np.maximum.at(front,cell,near)
    return (near>front[cell]-.6*size).mean(1)


def thin(batch,ahead=.2,beside=.45):
    """Drop the leaves that others in the same plant hide, also when the camera moves to the side."""
    vs,fs,ids,spans=[],[],[],[]
    points=np.array([tuple(v) for v in batch.vs])
    eye=np.array(xyz(lens.x,lens.d,lens.z))
    for first,stop,root in batch.crown_faces:
        faces=batch.fs[first:stop]
        quads=points[[(*f,f[-1])[:4] for f in faces]]
        x,y,z=eye-np.array(root)
        left,front,right=(visible(quads,np.array((x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z))) for a in (-.1,0,.1))
        start=len(fs)
        for face,tone,keep in zip(faces,batch.ids[first:stop],(front>ahead)|(np.maximum(left,right)>beside)):
            if keep:
                fs.append(tuple(range(len(vs),len(vs)+len(face))))
                vs.extend(batch.vs[k] for k in face)
                ids.append(tone)
        spans.append((start,len(fs),root))
    batch.vs,batch.fs,batch.ids,batch.crown_faces=vs,fs,ids,spans


silk=Batch([foliage('Salix • '+tone,tone) for tone in
            ['445b20','647b29','90a244','92a83c','a3af3c','6b8a3e','41562f']])
wood=city_parts()


def willow(x,y,z,h,spread):
    # Rising trunks divide into arching boughs. Irregular curtains of
    # foliage on the outer branches hang under their own weight.
    if not shown(x,y,z+h,.4*h):
        return
    span=TreeSpan(x,y,z,silk)
    phase=uniform(0,tau)
    wood.tube((x,y,z),(x+.042*h,y,.326*h+z),h*.036,'493826',h*.025,n=8)
    for i in range(9):
        a=i*2.397+phase
        r=uniform(.163,.335)*h*spread
        level=z+h*(.901-i*.031)
        u,v=x+r*cos(a),y+r*sin(a)
        source=(x+.041*h,y,z+.306*h)
        fork=(x+.392*r*cos(a)+h*.041,y+.513*r*sin(a),level-.181*h)
        wood.tube(source,fork,.021*h,'4d3d28',.014*h,n=6)
        wood.tube(fork,(u,v,level),.014*h,'61512d',.003*h,n=5)
        for j in range(19):
            t=a+j*2.411
            s=h*spread*uniform(.025,.129)
            x0,y0=u+s*cos(t),v+s*sin(t)
            x1,y1=x0+h*.059*cos(t),y0+h*.059*sin(t)
            top=level+uniform(-.063,.063)*h
            base=max(z+.122*h,top-h*uniform(.193,.531))
            tone=choose([0,1,1,2,5,5,6])
            for k in range(3):
                q=uniform(-.03,.03)*h
                mid=xyz(x1+q,y1+q,top-.054*h)
                tip=xyz(x1+.073*q,y1+q*.117,base+uniform(-.087,.067)*h)
                silk.arch(xyz(u,v,level-.042*h),mid,tip,
                          xyz(-sin(t),cos(t),0)*h*.021,tone)
                for n in range(9):
                    p=mid.lerp(tip,(n+.3)/9.)
                    t2=t+1.91*n
                    w=xyz(cos(t2),sin(t2),-.881)
                    stem=p+uniform(.023,.052)*h*w
                    silk.leaf(p,stem,h*.019,t2+1.57,choose([tone,2,3,4,5]),.014*h)
                    silk.leaf(stem,stem+xyz(.001,.003,-h*.066),.011*h,t2,tone,.008*h)
        for j in range(66):
            t=a+j*2.379
            s=h*spread*uniform(.018,.123)
            start=xyz(u+s*cos(t),v+s*sin(t),level+uniform(-.026,.044)*h)
            tip=start+xyz(.431*cos(t),.485*sin(t),uniform(-.487,.239))*h*.146
            silk.leaf(start,tip,h*.031,t+1.52,choose([2,4,4,3]),h*.03)
    span.finish()


trunks=Plots()


def tree(x,d,z,h,width,blocks=None):
    if shown(x,d,z+h,.3*h):
        city_tree(x,d,z,h,width,twigs=False,blocks=blocks)


def avenue(x,d,h,width):
    # Keep a root circle free beside the Rathaus and its paths.
    for dx,dy in ((0,0),(.71,0),(-.71,0),(0,-.728),(0,.728)):
        if lots.fits(x+dx,d+dy,h*.222,h*.222) and trunks.reserve(x+dx,d+dy,h*.222,h*.222):
            tree(x+dx,d+dy,height(x+dx,d+dy)-.034,h,width,lots)
            break


for x in [-37.4,-31.1,-24.8,-17.081,-13.411,12.322,16.217,22.17,27.493,32.148]:
    avenue(x,lip(x)+3.786,uniform(2.892,4.2),1.338)
# Low enough that the roofs of the city rise behind them.
for s in (-1,1):
    for j in range(3):
        for i in range(7):
            x=s*(13.1+3.6*i+1.2*(j%2)+uniform(-.771,.62))
            avenue(x,uniform(.178,1.676)+j*4.4,uniform(2.4,3.5)-.25*j,uniform(1.217,1.475))
    for j in range(4 if s>0 else 2):
        avenue(*hall(s*12.614,3.8+3*j+uniform(-.6,.6)),uniform(2.3,3.1),1.157)

for i,t,r,h in [(0,5.916,.837,4.312),(0,.211,.594,3.797),(0,4.952,.874,5.189),
                (1,3.428,.805,4.39),(1,4.817,.851,4.161),(2,3.34,.556,3.438),
                (2,.591,.861,4.341),(3,-.421,.816,3.872),(3,1.174,.843,3.154)]:
    willow(*island(i,t,r),h,1.18)
for x in [-18.471,-12.683,12.747,35.1]:
    willow(x,lip(x)+1.012,.176,uniform(3.841,5.471),1.235)
for i in range(4):
    for j in range(14):
        a=(j+.183*i)*tau/14
        if (i==1 and 3.5<a<4.6) or (i==2 and 1.98<a<3.75):
            continue
        x,y,z=island(i,a,uniform(.377,.548))
        if i==2 and x<11:
            continue
        tree(x,y,z-.03,uniform(1.945,4.383),uniform(1.091,1.261))
        if j%3==1:
            x,y,z=island(i,a,.631)
            city_lamp(x,y,z,1.262,'classic',power=1.178)
            seat(*island(i,a+.073,.644),a+pi/2)
    for t in [1.207,4.012,5.338]:
        if not (i==1 and t>3.9):
            p=island(i,t,.721,.569)
            strollers('Spaziergänger',int(711*t+i),[(*p,2)],
                      ['9a4328','174044','b8a896','8e2937'],.287)

for x in [-17.812,-10.12,8.918,15.67]:
    willow(x,edge(x)-5.217,1.054,uniform(3.063,4.237),1.255)
for x in range(-42,43,3):
    y=edge(x)
    if abs(x)>9 or random()<.4:
        u=x+uniform(-.821,.621)
        tree(u,edge(u)-5.877,1.112,uniform(2.31,4.227),1.185)
    if x%2==0:
        a=atan2(edge(x+.3)-edge(x-.3),.6)
        city_lamp(*transform(x,y-9.372,a,-.436,.66),1.177,1.217,'globe',power=1.713)
        seat(*transform(x,y-9.372,a,.347,.67),1.177,a+pi)
    if abs(x)<23:
        u=x+uniform(-1.847,1.861)
        tree(u,edge(u)-13.241+uniform(-1.43,1.511),1.112,uniform(3.148,4.943),1.057)
wood.draw('Maschpark • Äste',0,0,0)
thin(silk)
silk.flush('Crown clusters • Trauerweiden')


group('21  •  Schwertlilien')
for i in range(16):
    x=uniform(-31,31)
    tree(x,edge(x)-uniform(13.044,21.),1.121,uniform(2.428,4.8),uniform(1.028,1.449))
thin(leaves,.22,.5)
fringe=Batch([foliage('Schilf • '+h,h) for h in
              ['696d32','4d703a','7e993b','a7984d','58492d','344c27','819545','f4b944']])
garden=Batch([foliage('Rhododendron • '+h,h) for h in
              ['467436','29411e','6f8239','364823','59743e','215342','234427',
               'f48079','e22e63','db5c8b','f6bca3','ebddce','e35729','fed549','ab91c9']])
roots=city_parts()


def reeds(x,y,z=.051,size=1.):
    h=uniform(.224,.717)*size
    if not shown(x,y,h):
        return
    span=TreeSpan(x,y,z,fringe)
    for i in range(23):
        a=tau*random()
        w=uniform(.078,.314)*size
        u,v=cos(a)*w,sin(a)*w
        start=xyz(x+u,y+v,z-.121)
        end=xyz(x+1.811*u,y+1.811*v,z+h*uniform(.608,1.076))
        crown=xyz(x+1.561*u,y+1.561*v,z+h*uniform(.991,1.146))
        side=xyz(-sin(a),cos(a),0)*uniform(.014,.033)*size
        fringe.arch(start,crown,end,side,choose([0,1,2,2,3,5,6]))
        if not i%9:
            t=xyz(x+u*1.263,y+v*1.263,z+h*1.193)
            fringe.face([start-side*.221,start+side*.221,t],1)
            fringe.leaf(t,t+xyz(.006,.006,.097)*size,.029*size,a,4)
    if h>.667 and random()>.716:
        for j in range(3):
            t=xyz(x+uniform(-.164,.166),y+uniform(-.077,.077),z+h*.832)
            for i in range(6):
                a=tau*i/6
                fringe.leaf(t,t+xyz(.094*cos(a),.094*sin(a),.044),.043,a,7,.027)
    span.finish()


def shrub(x,y,z,r,tone=None):
    # Keep a dense, shaded core attached to the bank beneath the moving
    # sprays. The low waterside bushes stand on a particularly steep lip.
    if not shown(x,y,z+r):
        return
    span=TreeSpan(x,y,z,garden)
    lathe(roots,x,y,[(z-r*.33,r*.29),(z+r*.269,r*.468),(z+r*.653,r*.283)],
          '29411e',7)
    hues=choose([[7,8,9,10],[12,10,13],[11,14,10],[12,8,7],[9,14,11]]) if tone is None else tone
    for j in range(9):
        a=j*2.388
        root=xyz(x+.249*r*cos(a),y+.249*r*sin(a),z)
        top=xyz(x+.654*r*cos(a),y+.654*r*sin(a),z+r*(1.336-.088*j))
        for k in range(28):
            t=k*2.389+j*.863
            mid=root.lerp(top,.555+.422*k/28)
            tip=mid+xyz(cos(t),sin(t),uniform(-.447,.654))*r*.528
            garden.leaf(mid-xyz(.013,.02,.316)*r,tip,.193*r,t+1.495,choose([1,2,3,4,5,6]),.079*r)
        if not hues or random()>.821:
            continue
        for k in range(9):
            t=k*2.388+.617*j
            c=top+xyz(cos(t),sin(t),uniform(-.231,.574))*r*uniform(.147,.295)
            for m in range(4):
                b=.394+m*pi/2
                p=c+xyz(cos(b)*.127,sin(b)*.127,.054)*r
                garden.leaf(c,p,r*.089,b+pi/2,choose(hues),r*.035)
    span.finish()


for i in range(4):
    for j in range(46):
        t=j*tau/46+uniform(-.026,.026)
        x,y,z=island(i,t,uniform(.989,1.029))
        if abs(x)>36:
            continue
        if i==0 and t>.77 and t<4.491:
            continue
        for k in range(choose([2,3,4])):
            reeds(x+uniform(-.583,.451),y+uniform(-.727,.462),size=uniform(.61,1.04))
        if not j%2:
            u,v,h=island(i,t,uniform(.831,.876))
            if i==2 and abs(t-2.541)<.124:
                u,v,h=island(i,t-.139,.853)
            shrub(u,v,h-.147,uniform(.236,.778),[] if j%6 else None)
    for k in range(19):
        x,y,z=island(i,k*2.397,uniform(.024,.492))
        shrub(x,y,z-.268,uniform(.496,.936),[] if k%3 else None)
    for k in range(16):
        u,v,h=island(i,tau*k/16,.529 if i<2 else .597)
        shrub(u,v,h-.071,uniform(.301,.613))

for i in range(80):
    x=(i-40)*.819
    if abs(x)>4.473 or i%4:
        reeds(x,lip(x)-.113,size=.529 if abs(x)<6 else .878)
    if i%5==0 and abs(x)>4.133:
        shrub(x,lip(x)+(1.431 if 23<x<26 else .843),.163,.409)
    if abs(x)<21.46:
        y=edge(x)
        for j in range(3):
            u=x+uniform(-.473,.473)
            if i%6!=1:
                reeds(u,edge(u)-uniform(-.217,.277),size=uniform(.671,1.336))
        if abs(x)>4 or random()>.838:
            shrub(x,y-uniform(3.178,5.144),.573,uniform(.568,1.143))
        if i%2==0:
            shrub(x,y-7.028,1.157,uniform(.377,.663),[10,11,12])
for i in range(84):
    x=uniform(-29.5,29.5)
    y=edge(x)-uniform(11.48,19.8)
    shrub(x,y,1.011,uniform(.397,1.131),None if i%3 else [])
thin(fringe)
fringe.flush('Crown clusters • Schilf')
thin(garden,.27,.5)
garden.flush('Crown clusters • Rhododendron')
roots.draw('Maschpark • Wurzelstöcke',0,0,0)

group('22  •  Seerosen')
pads=Batch([foliage('Seerosen • '+h,h) for h in
            ['82924d','698548','577035','3d6729','92a544','eeefe0','f9c151','eba1b0']])
for cx,cy,radius in [(-5.73,-18.142,1.337),(11.166,-26.481,2.319),
                     (-9.514,-43.717,2.054),(1.832,-47.901,1.751),
                     (2.181,-61.118,2.426),(-5.94,-79.31,1.971),
                     (6.606,-81.233,2.413),(1.394,-86.191,1.197)]:
    for i in range(46):
        a=i*2.391
        q=radius*(i/46)**.529
        x,y=cx+cos(a)*q,cy+sin(a)*q
        z=uniform(.021,.05)
        p=xyz(x,y,z)
        w=uniform(.093,.217)
        tint=choose([0,1,2,3,4])
        def leaf_tip(k):
            t=a+k*.715
            return xyz(x+w*cos(t),y+w*sin(t),z+cos(t+.22)*.017)
        pads.face([p]+[leaf_tip(k) for k in range(9)],tint)
        if i%9==3:
            for j in range(11):
                t=j*2.394
                u=xyz(x+.131*cos(t),y+.131*sin(t),z+.079+.073*(j%2))
                pads.leaf(p,u,.051,t+pi/2,5 if i%2 else 7,.014)
                pads.leaf(p,p.lerp(u,.527),.024,t+pi/2,6,.061)
pads.flush('Crown clusters • Teichrosen')


def swan(x,d,a,scale):
    b=city_parts()
    # Horizontal sections of hull, shoulder, folded wings and neck.
    lathe(b,0,0,[(-.064,.233),(.06,.321),(.129,.279),(.197,.153)],'f8f5e9',14,stretch=.511)
    for s in [-1,1]:
        for k in range(3):
            b.tube((.136,.088*s,.135),(-.299-k*.018,.065*s,.214-.036*k),
                   .078,'f4f1e9',.013,n=7)
    neck=[(.2,0,.136),(.291,0,.216),(.255,0,.311),(.231,0,.392),(.243,0,.493),(.309,0,.551)]
    for u,v in zip(neck,neck[1:]):
        b.tube(u,v,.044,'fffcef',n=8)
    b.tube((.279,0,.556),(.387,0,.534),.058,'fffcef',.045,n=8)
    b.tube((.367,0,.529),(.398,0,.523),.049,iron,.035,n=8)
    b.tube((.388,0,.51),(.464,0,.448),.036,'dc641e',.011,n=6)
    b.vs=[(u*scale,v*scale,z*scale) for u,v,z in b.vs]
    b.draw('Höckerschwan',x,d,.002,a)


swan(-3.621,-32.07,-.179,1.211)
swan(-1.813,-36.288,.317,1.184)
swan(5.123,-78.24,2.781,.971)

group('23  •  Abendlicht')
for side in [-1,1]:
    for x,d,z,u,v,h,p,w,t in [
            (2.091,-1.557,.992,1.827,.037,2.973,15.749,.917,'ffcf85'),
            (5.378,-.103,1.212,5.177,1.662,2.631,9.272,.756,'ffb675'),
            (8.553,-.576,1.041,7.986,1.171,3.434,15.691,.795,'ffd698'),
            (9.418,.011,4.313,7.997,1.246,5.861,13.882,.657,'ffe4c8'),
            (8.165,8.441,4.884,8.166,8.648,6.867,5.618,.433,'ffcd81'),
            (2.221,-.332,4.416,2.133,.079,5.012,4.434,.514,'ffcd81'),
            (1.611,1.623,5.922,1.04,2.871,7.23,12.357,.78,'ffd798'),
            (3.453,3.596,7.633,1.768,3.922,9.166,19.679,1.231,'b3e1f9'),
            (.847,3.317,10.576,.479,4.879,11.482,6.864,.752,'ffda9c')]:
        lamp('Rathaus • Beleuchtung',xyz(*hall(side*x,d),z),p,w,t,xyz(*hall(side*u,v),h))
for s in [-1,1]:
    for j in range(2):
        x,y=hall(7.731*s,3.171+4.316*j)
        lamp('Seitenlicht',xyz(x+1.913*s,y,1.861),9.141,.537,'ffd8a5',xyz(x,y,2.193))
    x,y,z=crossing(.5,s*.91,-1.273)
    lamp('Brücke',xyz(x,y,z),4.411,.534,'ffd685',xyz(*crossing(.5,s*.413,-.37)))

